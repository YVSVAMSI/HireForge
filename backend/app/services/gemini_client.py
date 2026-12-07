import logging
import os
import re
from typing import Dict, List, Optional, Tuple
import httpx
from app.config import (
    GEMINI_API_KEY,
    GEMINI_API_URL,
    GEMINI_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    LLM_API_KEY,
    LLM_API_URL,
    LLM_MODEL,
    LLM_PROVIDER,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)

logger = logging.getLogger(__name__)

# Cached runtime model spec prefixed with provider (e.g. "groq:llama-3.3-70b-versatile")
_DISCOVERED_MODEL: Optional[str] = None

_PROVIDER_CONFIG: Dict[str, Dict] = {
    "groq": {
        "label": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "models": [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "meta-llama/llama-4-scout-17b-16e-instruct",
            "qwen/qwen3-32b",
        ],
    },
    "openai": {
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "models": ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4o", "gpt-3.5-turbo"],
    },
    "openrouter": {
        "label": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "models": [
            "meta-llama/llama-3.3-70b-instruct:free",
            "openai/gpt-4o-mini",
            "google/gemini-2.0-flash-exp:free",
        ],
    },
    "together": {
        "label": "Together AI",
        "base_url": "https://api.together.xyz/v1",
        "models": [
            "meta-llama/Llama-3.3-70B-Instruct-Turbo",
            "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
        ],
    },
    "mistral": {
        "label": "Mistral",
        "base_url": "https://api.mistral.ai/v1",
        "models": ["mistral-small-latest", "mistral-large-latest"],
    },
    "deepseek": {
        "label": "DeepSeek",
        "base_url": "https://api.deepseek.com/v1",
        "models": ["deepseek-chat", "deepseek-reasoner"],
    },
    "fireworks": {
        "label": "Fireworks AI",
        "base_url": "https://api.fireworks.ai/inference/v1",
        "models": ["accounts/fireworks/models/llama-v3p3-70b-instruct"],
    },
    "cerebras": {
        "label": "Cerebras",
        "base_url": "https://api.cerebras.ai/v1",
        "models": ["llama-3.3-70b", "llama3.1-8b"],
    },
    "xai": {
        "label": "xAI",
        "base_url": "https://api.x.ai/v1",
        "models": ["grok-3-mini", "grok-2-latest"],
    },
    "perplexity": {
        "label": "Perplexity",
        "base_url": "https://api.perplexity.ai",
        "models": ["sonar", "sonar-pro"],
    },
    "huggingface": {
        "label": "Hugging Face",
        "base_url": "https://router.huggingface.co/v1",
        "models": ["meta-llama/Llama-3.3-70B-Instruct", "Qwen/Qwen2.5-72B-Instruct"],
    },
    "anthropic": {
        "label": "Anthropic",
        "base_url": "https://api.anthropic.com/v1",
        "models": ["claude-3-5-haiku-latest", "claude-3-5-sonnet-latest", "claude-sonnet-4-0"],
    },
    "gemini": {
        "label": "Gemini",
        "base_url": "https://generativelanguage.googleapis.com",
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite",
            "gemini-2.0-flash",
            "gemini-2.0-flash-lite",
            "gemini-flash-latest",
            "gemini-1.5-flash-latest",
            "gemini-1.5-flash",
        ],
    },
}

_GEMINI_URL_ENV_HINT = "GEMINI_API_URL"


class GeminiError(Exception):
    """Base error raised by the AI mentor client with an HTTP status code."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class GeminiConfigError(GeminiError):
    """Raised when no valid API key/endpoint is configured or authentication fails."""

    def __init__(self, message: str):
        super().__init__(message, status_code=503)


class GeminiRateLimitError(GeminiError):
    """Raised when the upstream AI provider throttles requests (HTTP 429)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=429)


def _read_setting(env_name: str, fallback: str = "") -> str:
    return (os.getenv(env_name, fallback) or "").strip()


def _detect_provider(api_key: str, api_url: str, key_source: str, explicit_provider: str) -> str:
    """Detect the target LLM provider from explicit config, endpoint URL, key prefix, or env var."""
    if explicit_provider and explicit_provider != "auto":
        if explicit_provider in _PROVIDER_CONFIG:
            return explicit_provider
        return "openai"

    lower_url = api_url.lower()
    if lower_url:
        if "generativelanguage.googleapis.com" in lower_url or ":generatecontent" in lower_url:
            return "gemini"
        for name, domain in (
            ("groq", "groq.com"),
            ("openrouter", "openrouter.ai"),
            ("anthropic", "anthropic.com"),
            ("together", "together.xyz"),
            ("mistral", "mistral.ai"),
            ("deepseek", "deepseek.com"),
            ("fireworks", "fireworks.ai"),
            ("cerebras", "cerebras.ai"),
            ("xai", "api.x.ai"),
            ("perplexity", "perplexity.ai"),
            ("huggingface", "huggingface.co"),
            ("openai", "openai.com"),
        ):
            if domain in lower_url:
                return name
        return "openai"

    if api_key.startswith("gsk_"):
        return "groq"
    if api_key.startswith("sk-or-"):
        return "openrouter"
    if api_key.startswith("sk-ant-"):
        return "anthropic"
    if api_key.startswith("AIza"):
        return "gemini"
    if api_key.startswith("hf_"):
        return "huggingface"
    if api_key.startswith("xai-"):
        return "xai"
    if api_key.startswith("pplx-"):
        return "perplexity"
    if api_key.startswith("csk-"):
        return "cerebras"
    if api_key.startswith("fw_"):
        return "fireworks"
    if api_key.startswith("tgp_v1_"):
        return "together"
    if api_key.startswith("sk-"):
        return key_source if key_source in _PROVIDER_CONFIG else "openai"

    if key_source in ("groq", "openai", "gemini"):
        return key_source
    return "openai"


def _resolve_model(provider: str) -> str:
    """Resolve explicit user model override for the active provider without leaking Gemini defaults."""
    explicit_llm_model = _read_setting("LLM_MODEL", LLM_MODEL)
    if provider == "gemini":
        return explicit_llm_model or _read_setting("GEMINI_MODEL", GEMINI_MODEL) or "gemini-2.5-flash"
    if provider == "groq":
        candidate = explicit_llm_model or _read_setting("GROQ_MODEL", GROQ_MODEL)
        if candidate and not candidate.lower().startswith("gemini-"):
            return candidate
        return _PROVIDER_CONFIG["groq"]["models"][0]
    if provider == "openai":
        candidate = explicit_llm_model or _read_setting("OPENAI_MODEL", OPENAI_MODEL)
        if candidate and not candidate.lower().startswith("gemini-"):
            return candidate
        return _PROVIDER_CONFIG["openai"]["models"][0]

    if explicit_llm_model and not explicit_llm_model.lower().startswith("gemini-"):
        return explicit_llm_model
    return _PROVIDER_CONFIG[provider]["models"][0]


def _get_llm_credentials() -> Dict[str, str]:
    """Resolve active API key, endpoint URL, provider, and preferred model from environment/config."""
    key_candidates = (
        ("llm", _read_setting("LLM_API_KEY", LLM_API_KEY)),
        ("groq", _read_setting("GROQ_API_KEY", GROQ_API_KEY)),
        ("openai", _read_setting("OPENAI_API_KEY", OPENAI_API_KEY)),
        ("gemini", _read_setting("GEMINI_API_KEY", GEMINI_API_KEY)),
    )

    api_key = ""
    key_source = ""
    url_from_key = ""
    for source, value in key_candidates:
        if not value:
            continue
        if value.startswith(("http://", "https://")):
            if not url_from_key:
                url_from_key = value
                key_source = source
            continue
        api_key = value
        key_source = source
        break

    api_url = _read_setting("LLM_API_URL", LLM_API_URL) or url_from_key
    is_non_gemini_key = api_key.startswith(("gsk_", "sk-", "hf_", "xai-", "csk_", "fw_", "tgp_v1_", "pplx-"))
    if not api_url and (not api_key or (key_source == "gemini" and not is_non_gemini_key)):
        api_url = _read_setting(_GEMINI_URL_ENV_HINT, GEMINI_API_URL)
    explicit_provider = _read_setting("LLM_PROVIDER", LLM_PROVIDER).lower()
    provider = _detect_provider(api_key, api_url, key_source, explicit_provider)
    configured_model = _resolve_model(provider)

    return {
        "api_key": api_key,
        "api_url": api_url,
        "provider": provider,
        "model": configured_model,
    }


def is_gemini_available() -> bool:
    """Return True when any supported AI provider key or custom endpoint URL is configured."""
    creds = _get_llm_credentials()
    return bool(creds["api_key"] or creds["api_url"])


def _extract_error_detail(resp: httpx.Response) -> str:
    try:
        err_json = resp.json()
        err = err_json.get("error")
        if isinstance(err, dict):
            return err.get("message") or resp.text[:300]
        if isinstance(err, str):
            return err
        return err_json.get("message") or resp.text[:300]
    except Exception:
        return resp.text[:300]


def _extract_gemini_reply_text(data: Dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        raise GeminiError("AI model returned no response candidates. Please rephrase your question.", status_code=502)
    parts = (candidates[0].get("content") or {}).get("parts") or []
    texts = [p.get("text", "") for p in parts if p.get("text")]
    reply = "\n".join(texts).strip()
    if not reply:
        raise GeminiError("AI model returned an empty response.", status_code=502)
    return reply


def _extract_openai_reply_text(data: Dict, provider_label: str) -> str:
    choices = data.get("choices") or []
    if not choices:
        raise GeminiError(f"{provider_label} returned no response choices. Please try again.", status_code=502)
    message = choices[0].get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        reply = "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("text")
        ).strip()
    else:
        reply = (content or "").strip()

    # Strip reasoning blocks if a reasoning model (e.g. qwen3) emits <think>...</think>
    if reply.startswith("<think>") and "</think>" in reply:
        cleaned = re.sub(r"<think>.*?</think>", "", reply, flags=re.DOTALL).strip()
        if cleaned:
            reply = cleaned

    if not reply:
        raise GeminiError(f"{provider_label} returned an empty response.", status_code=502)
    return reply


def _discover_gemini_models(api_key: str) -> List[str]:
    """Query Google AI ListModels to find models supporting generateContent for this key."""
    discovered: List[str] = []
    for version in ("v1beta", "v1"):
        try:
            resp = httpx.get(
                f"https://generativelanguage.googleapis.com/{version}/models",
                headers={"x-goog-api-key": api_key},
                timeout=15.0,
            )
            if resp.status_code != 200:
                continue
            models = resp.json().get("models") or []
            for m in models:
                methods = m.get("supportedGenerationMethods") or []
                name = (m.get("name") or "").replace("models/", "")
                if "generateContent" in methods and name and "gemini" in name.lower():
                    discovered.append(f"{version}:{name}")
            if discovered:
                break
        except Exception:
            continue
    discovered.sort(key=lambda item: (0 if "flash" in item else 1, item))
    return discovered


def _discover_openai_models(base_url: str, api_key: str) -> List[str]:
    """Query an OpenAI-compatible /models endpoint and prioritize strong chat/instruct models."""
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        resp = httpx.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=15.0)
        if resp.status_code != 200:
            return []
        models = resp.json().get("data") or []
    except Exception:
        return []

    skip_tokens = ("whisper", "guard", "tts", "audio", "embed", "moderation", "dall-e", "image", "sora")
    candidates = [
        m.get("id", "")
        for m in models
        if m.get("id") and not any(tok in m["id"].lower() for tok in skip_tokens)
    ]
    candidates.sort(key=lambda m: (0 if ("70b" in m.lower() or "4o-mini" in m.lower()) else 1, m))
    return candidates


def _is_model_unavailable_error(status_code: int, detail: str) -> bool:
    if status_code == 404:
        return True
    if status_code == 400:
        lowered = detail.lower()
        return any(
            token in lowered
            for token in (
                "model_not_found",
                "model_decommissioned",
                "decommissioned",
                "does not exist",
                "unknown model",
                "invalid model",
                "is not supported",
            )
        )
    return False


def _call_gemini(
    api_key: str,
    api_url: str,
    configured_model: str,
    messages: List[Dict[str, str]],
    system_instruction: Optional[str],
    temperature: float,
    max_output_tokens: int,
) -> str:
    """Call Google Gemini generateContent REST API with ListModels discovery fallback."""
    global _DISCOVERED_MODEL

    contents = []
    for msg in messages:
        role = "model" if msg.get("role") in ("assistant", "model") else "user"
        text = (msg.get("content") or "").strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})

    if not contents:
        raise GeminiError("Message cannot be empty.", status_code=400)

    def _build_payload(include_system_field: bool = True) -> Dict:
        payload: Dict = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_output_tokens,
            },
        }
        if system_instruction and system_instruction.strip():
            if include_system_field:
                payload["systemInstruction"] = {"parts": [{"text": system_instruction.strip()}]}
            else:
                patched = list(contents)
                patched[0] = {
                    "role": "user",
                    "parts": [{"text": f"[Context & Instructions]\n{system_instruction.strip()}\n\n[Question]\n{contents[0]['parts'][0]['text']}"}],
                }
                payload["contents"] = patched
        return payload

    def _dispatch(url: str, headers: Dict[str, str], include_system: bool = True) -> Tuple[Optional[str], Optional[str]]:
        try:
            resp = httpx.post(url, json=_build_payload(include_system), headers=headers, timeout=30.0)
        except httpx.TimeoutException:
            raise GeminiError("AI API request timed out. Please try again.", status_code=504)
        except httpx.RequestError as exc:
            raise GeminiError(f"Could not reach Gemini API: {exc}", status_code=502)

        if resp.status_code == 404:
            return None, _extract_error_detail(resp)
        if resp.status_code == 400 and include_system and "systemInstruction" in resp.text:
            return _dispatch(url, headers, include_system=False)
        if resp.status_code in (401, 403):
            raise GeminiConfigError(f"Invalid or unauthorized Gemini API key: {_extract_error_detail(resp)}")
        if resp.status_code == 429:
            raise GeminiRateLimitError("Gemini API rate limit reached. Please wait a few seconds and try again.")
        if resp.status_code >= 400:
            raise GeminiError(f"Gemini API error ({resp.status_code}): {_extract_error_detail(resp)}", status_code=502)

        return _extract_gemini_reply_text(resp.json()), None

    if api_url:
        headers = {"Content-Type": "application/json"}
        if api_key and "key=" not in api_url:
            headers["x-goog-api-key"] = api_key
        target_url = api_url
        if ":generateContent" not in target_url and not target_url.rstrip("/").endswith("generateContent"):
            base = target_url.rstrip("/")
            target_url = f"{base}/models/{configured_model}:generateContent" if "/models" not in base else f"{base}:generateContent"
        reply, err_404 = _dispatch(target_url, headers)
        if reply is None:
            raise GeminiError(f"Configured GEMINI_API_URL returned 404: {err_404}", status_code=502)
        return reply

    candidate_specs: List[str] = []
    if _DISCOVERED_MODEL and _DISCOVERED_MODEL.startswith("gemini:"):
        candidate_specs.append(_DISCOVERED_MODEL[len("gemini:") :])
    for m in [configured_model, *_PROVIDER_CONFIG["gemini"]["models"]]:
        spec = f"v1beta:{m}"
        if m and spec not in candidate_specs:
            candidate_specs.append(spec)

    last_404_msg = ""
    for spec in candidate_specs:
        version, model_name = spec.split(":", 1)
        url = f"https://generativelanguage.googleapis.com/{version}/models/{model_name}:generateContent"
        reply, err_404 = _dispatch(url, {"Content-Type": "application/json", "x-goog-api-key": api_key})
        if reply is not None:
            _DISCOVERED_MODEL = f"gemini:{spec}"
            return reply
        last_404_msg = err_404 or ""

    for spec in _discover_gemini_models(api_key):
        if spec in candidate_specs:
            continue
        version, model_name = spec.split(":", 1)
        url = f"https://generativelanguage.googleapis.com/{version}/models/{model_name}:generateContent"
        reply, err_404 = _dispatch(
            url,
            {"Content-Type": "application/json", "x-goog-api-key": api_key},
            include_system=(version == "v1beta"),
        )
        if reply is not None:
            _DISCOVERED_MODEL = f"gemini:{spec}"
            return reply
        last_404_msg = err_404 or last_404_msg

    raise GeminiError(
        f"No compatible Gemini model responded for your API key ({last_404_msg or '404 Not Found'}). "
        "Verify GEMINI_API_KEY or switch to GROQ_API_KEY in Render Environment Variables.",
        status_code=502,
    )


def _call_anthropic(
    api_key: str,
    api_url: str,
    configured_model: str,
    messages: List[Dict[str, str]],
    system_instruction: Optional[str],
    temperature: float,
    max_output_tokens: int,
) -> str:
    """Call Anthropic Claude Messages API."""
    global _DISCOVERED_MODEL

    claude_messages = []
    for msg in messages:
        role = "assistant" if msg.get("role") in ("assistant", "model") else "user"
        text = (msg.get("content") or "").strip()
        if text:
            claude_messages.append({"role": role, "content": text})

    if not claude_messages:
        raise GeminiError("Message cannot be empty.", status_code=400)

    endpoint = api_url.rstrip("/") if api_url else f"{_PROVIDER_CONFIG['anthropic']['base_url']}/messages"
    if not endpoint.endswith("/messages"):
        endpoint = f"{endpoint}/messages"

    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }

    candidates: List[str] = []
    if _DISCOVERED_MODEL and _DISCOVERED_MODEL.startswith("anthropic:"):
        candidates.append(_DISCOVERED_MODEL[len("anthropic:") :])
    for m in [configured_model, *_PROVIDER_CONFIG["anthropic"]["models"]]:
        if m and m not in candidates:
            candidates.append(m)

    last_err = ""
    for model_name in candidates:
        payload: Dict = {
            "model": model_name,
            "messages": claude_messages,
            "temperature": temperature,
            "max_tokens": max_output_tokens,
        }
        if system_instruction and system_instruction.strip():
            payload["system"] = system_instruction.strip()

        try:
            resp = httpx.post(endpoint, json=payload, headers=headers, timeout=30.0)
        except httpx.TimeoutException:
            raise GeminiError("Anthropic API request timed out. Please try again.", status_code=504)
        except httpx.RequestError as exc:
            raise GeminiError(f"Could not reach Anthropic API: {exc}", status_code=502)

        detail = _extract_error_detail(resp) if resp.status_code >= 400 else ""
        if _is_model_unavailable_error(resp.status_code, detail):
            last_err = detail
            continue
        if resp.status_code in (401, 403):
            raise GeminiConfigError(f"Invalid or unauthorized Anthropic API key: {detail}")
        if resp.status_code == 429:
            raise GeminiRateLimitError("Anthropic API rate limit reached. Please wait a few seconds and try again.")
        if resp.status_code >= 400:
            raise GeminiError(f"Anthropic API error ({resp.status_code}): {detail}", status_code=502)

        blocks = resp.json().get("content") or []
        reply = "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("text")).strip()
        if not reply:
            raise GeminiError("Anthropic returned an empty response.", status_code=502)
        _DISCOVERED_MODEL = f"anthropic:{model_name}"
        return reply

    raise GeminiError(f"No compatible Anthropic model responded ({last_err or '404'}).", status_code=502)


def _call_openai_compatible(
    provider: str,
    api_key: str,
    api_url: str,
    configured_model: str,
    messages: List[Dict[str, str]],
    system_instruction: Optional[str],
    temperature: float,
    max_output_tokens: int,
) -> str:
    """Call Groq or any OpenAI-compatible /chat/completions endpoint with model fallback."""
    global _DISCOVERED_MODEL

    meta = _PROVIDER_CONFIG.get(provider, _PROVIDER_CONFIG["openai"])
    provider_label = meta["label"]

    raw_url = (api_url or meta["base_url"]).rstrip("/")
    if raw_url.endswith("/chat/completions"):
        endpoint = raw_url
        base_url = raw_url[: -len("/chat/completions")]
    else:
        endpoint = f"{raw_url}/chat/completions"
        base_url = raw_url

    openai_messages: List[Dict[str, str]] = []
    if system_instruction and system_instruction.strip():
        openai_messages.append({"role": "system", "content": system_instruction.strip()})
    for msg in messages:
        role = "assistant" if msg.get("role") in ("assistant", "model") else "user"
        text = (msg.get("content") or "").strip()
        if text:
            openai_messages.append({"role": role, "content": text})

    if not any(m["role"] != "system" for m in openai_messages):
        raise GeminiError("Message cannot be empty.", status_code=400)

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    candidates: List[str] = []
    prefix = f"{provider}:"
    if _DISCOVERED_MODEL and _DISCOVERED_MODEL.startswith(prefix):
        candidates.append(_DISCOVERED_MODEL[len(prefix) :])
    for m in [configured_model, *meta["models"]]:
        if m and m not in candidates:
            candidates.append(m)

    def _try_model(model_name: str, use_max_completion_tokens: bool = False) -> Tuple[Optional[str], Optional[str]]:
        payload: Dict = {
            "model": model_name,
            "messages": openai_messages,
            "temperature": temperature,
        }
        token_key = "max_completion_tokens" if use_max_completion_tokens else "max_tokens"
        payload[token_key] = max_output_tokens

        try:
            resp = httpx.post(endpoint, json=payload, headers=headers, timeout=30.0)
        except httpx.TimeoutException:
            raise GeminiError(f"{provider_label} API request timed out. Please try again.", status_code=504)
        except httpx.RequestError as exc:
            raise GeminiError(f"Could not reach {provider_label} API: {exc}", status_code=502)

        detail = _extract_error_detail(resp) if resp.status_code >= 400 else ""
        if resp.status_code == 400 and not use_max_completion_tokens and "max_completion_tokens" in detail:
            return _try_model(model_name, use_max_completion_tokens=True)
        if _is_model_unavailable_error(resp.status_code, detail):
            return None, detail
        if resp.status_code in (401, 403):
            raise GeminiConfigError(f"Invalid or unauthorized {provider_label} API key: {detail}")
        if resp.status_code == 429:
            raise GeminiRateLimitError(f"{provider_label} API rate limit reached. Please wait a few seconds and try again.")
        if resp.status_code >= 400:
            raise GeminiError(f"{provider_label} API error ({resp.status_code}): {detail}", status_code=502)

        return _extract_openai_reply_text(resp.json(), provider_label), None

    last_err = ""
    for model_name in candidates:
        reply, err = _try_model(model_name)
        if reply is not None:
            _DISCOVERED_MODEL = f"{provider}:{model_name}"
            return reply
        last_err = err or ""

    # Discover active models dynamically if preset candidates failed
    for model_name in _discover_openai_models(base_url, api_key):
        if model_name in candidates:
            continue
        reply, err = _try_model(model_name)
        if reply is not None:
            _DISCOVERED_MODEL = f"{provider}:{model_name}"
            return reply
        last_err = err or last_err

    raise GeminiError(
        f"No compatible {provider_label} model responded ({last_err or '404 Not Found'}). "
        f"Verify your API key or set LLM_MODEL in Render Environment Variables.",
        status_code=502,
    )


def generate_chat_reply(
    messages: List[Dict[str, str]],
    system_instruction: Optional[str] = None,
    temperature: float = 0.4,
    max_output_tokens: int = 2048,
) -> str:
    """
    Generate a multi-turn AI mentor reply using whichever API key is configured
    (Groq, Gemini, OpenAI, OpenRouter, Anthropic, or custom OpenAI-compatible URL).
    """
    creds = _get_llm_credentials()
    api_key = creds["api_key"]
    api_url = creds["api_url"]
    provider = creds["provider"]
    configured_model = creds["model"]

    if not api_key and not api_url:
        raise GeminiConfigError(
            "No AI API key is configured on the backend server. "
            "Set GROQ_API_KEY, LLM_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY in Render Environment Variables to use the AI Mentor."
        )

    if provider == "gemini":
        return _call_gemini(
            api_key=api_key,
            api_url=api_url,
            configured_model=configured_model,
            messages=messages,
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

    if provider == "anthropic":
        return _call_anthropic(
            api_key=api_key,
            api_url=api_url,
            configured_model=configured_model,
            messages=messages,
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

    return _call_openai_compatible(
        provider=provider,
        api_key=api_key,
        api_url=api_url,
        configured_model=configured_model,
        messages=messages,
        system_instruction=system_instruction,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )


def generate_text(prompt: str, context: str = "") -> str:
    """Single-turn convenience wrapper using the configured AI provider REST API."""
    return generate_chat_reply(
        messages=[{"role": "user", "content": prompt}],
        system_instruction=context or None,
    )
