import logging
import os
from typing import Optional, Dict, List
import httpx
from app.config import GEMINI_API_KEY, GEMINI_API_URL, GEMINI_MODEL

logger = logging.getLogger(__name__)
_DISCOVERED_MODEL: Optional[str] = None


class GeminiError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class GeminiConfigError(GeminiError):
    def __init__(self, message: str):
        super().__init__(message, status_code=503)


class GeminiRateLimitError(GeminiError):
    def __init__(self, message: str):
        super().__init__(message, status_code=429)


def _get_gemini_credentials():
    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY).strip()
    api_url = os.getenv("GEMINI_API_URL", GEMINI_API_URL).strip()
    model = os.getenv("GEMINI_MODEL", GEMINI_MODEL).strip() or "gemini-2.5-flash"

    # Support pasting full Gemini URL into GEMINI_API_KEY
    if api_key.startswith("http://") or api_key.startswith("https://"):
        api_url = api_key
        api_key = ""

    return api_key, api_url, model


def is_gemini_available() -> bool:
    api_key, api_url, _ = _get_gemini_credentials()
    return bool(api_key or api_url)


def _extract_error_detail(resp: httpx.Response) -> str:
    try:
        err_json = resp.json()
        return err_json.get("error", {}).get("message") or resp.text[:300]
    except Exception:
        return resp.text[:300]


def _extract_reply_text(data: Dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        raise GeminiError("Gemini returned no response candidates. Please rephrase your question.", status_code=502)
    parts = (candidates[0].get("content") or {}).get("parts") or []
    texts = [p.get("text", "") for p in parts if p.get("text")]
    reply = "\n".join(texts).strip()
    if not reply:
        raise GeminiError("Gemini returned an empty response.", status_code=502)
    return reply


def _discover_available_models(api_key: str) -> List[str]:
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
    # Prefer flash models first for speed
    discovered.sort(key=lambda item: (0 if "flash" in item else 1, item))
    return discovered


def generate_chat_reply(
    messages: List[Dict[str, str]],
    system_instruction: Optional[str] = None,
    temperature: float = 0.4,
    max_output_tokens: int = 2048,
) -> str:
    """
    Call the official Google Gemini generateContent REST API using multi-turn conversation format.
    Raises GeminiError subclasses on missing configuration, invalid key, rate limits, or timeouts.
    """
    global _DISCOVERED_MODEL
    api_key, api_url, configured_model = _get_gemini_credentials()
    if not api_key and not api_url:
        raise GeminiConfigError(
            "GEMINI_API_KEY (or GEMINI_API_URL) is not configured on the backend server. "
            "Add your Google AI Studio API key in Render Environment Variables to use the AI Mentor."
        )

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
                # Fallback for v1 endpoints that don't support systemInstruction field
                patched = list(contents)
                patched[0] = {
                    "role": "user",
                    "parts": [{"text": f"[Context & Instructions]\n{system_instruction.strip()}\n\n[Question]\n{contents[0]['parts'][0]['text']}"}],
                }
                payload["contents"] = patched
        return payload

    def _dispatch(url: str, headers: Dict[str, str], include_system: bool = True) -> tuple[Optional[str], Optional[str]]:
        try:
            resp = httpx.post(url, json=_build_payload(include_system), headers=headers, timeout=30.0)
        except httpx.TimeoutException:
            raise GeminiError("Gemini API request timed out. Please try again.", status_code=504)
        except httpx.RequestError as exc:
            raise GeminiError(f"Could not reach Gemini API: {exc}", status_code=502)

        if resp.status_code == 404:
            return None, _extract_error_detail(resp)
        if resp.status_code == 400 and include_system and "systemInstruction" in resp.text:
            # Retry once without systemInstruction field (e.g. older v1 endpoint)
            return _dispatch(url, headers, include_system=False)
        if resp.status_code in (401, 403):
            raise GeminiConfigError(f"Invalid or unauthorized Gemini API key: {_extract_error_detail(resp)}")
        if resp.status_code == 429:
            raise GeminiRateLimitError("Gemini API rate limit reached. Please wait a few seconds and try again.")
        if resp.status_code >= 400:
            raise GeminiError(f"Gemini API error ({resp.status_code}): {_extract_error_detail(resp)}", status_code=502)

        return _extract_reply_text(resp.json()), None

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
    if _DISCOVERED_MODEL:
        candidate_specs.append(_DISCOVERED_MODEL)
    for m in (
        configured_model,
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
        "gemini-flash-latest",
        "gemini-1.5-flash-latest",
        "gemini-1.5-flash",
    ):
        spec = f"v1beta:{m}"
        if m and spec not in candidate_specs:
            candidate_specs.append(spec)

    last_404_msg = ""
    for spec in candidate_specs:
        version, model_name = spec.split(":", 1)
        url = f"https://generativelanguage.googleapis.com/{version}/models/{model_name}:generateContent"
        reply, err_404 = _dispatch(url, {"Content-Type": "application/json", "x-goog-api-key": api_key})
        if reply is not None:
            _DISCOVERED_MODEL = spec
            return reply
        last_404_msg = err_404 or ""

    # Dynamically discover models available to this API key via ListModels
    for spec in _discover_available_models(api_key):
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
            _DISCOVERED_MODEL = spec
            return reply
        last_404_msg = err_404 or last_404_msg

    raise GeminiError(
        f"No compatible Gemini model responded for your API key ({last_404_msg or '404 Not Found'}). "
        "Verify GEMINI_API_KEY in Render Environment Variables.",
        status_code=502,
    )


def generate_text(prompt: str, context: str = "") -> str:
    """Single-turn convenience wrapper using the real Gemini REST API."""
    return generate_chat_reply(
        messages=[{"role": "user", "content": prompt}],
        system_instruction=context or None,
    )
