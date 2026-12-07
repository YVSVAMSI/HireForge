import logging
import os
from typing import Optional, Dict, List
import httpx
from app.config import GEMINI_API_KEY, GEMINI_API_URL, GEMINI_MODEL

logger = logging.getLogger(__name__)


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

    payload: Dict = {
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens,
        },
    }
    if system_instruction and system_instruction.strip():
        payload["systemInstruction"] = {"parts": [{"text": system_instruction.strip()}]}

    def _dispatch(url: str, headers: Dict[str, str]) -> Optional[str]:
        try:
            resp = httpx.post(url, json=payload, headers=headers, timeout=30.0)
        except httpx.TimeoutException:
            raise GeminiError("Gemini API request timed out. Please try again.", status_code=504)
        except httpx.RequestError as exc:
            raise GeminiError(f"Could not reach Gemini API: {exc}", status_code=502)

        if resp.status_code == 404:
            return None
        if resp.status_code in (401, 403):
            raise GeminiConfigError(f"Invalid or unauthorized Gemini API key: {_extract_error_detail(resp)}")
        if resp.status_code == 429:
            raise GeminiRateLimitError("Gemini API rate limit reached. Please wait a few seconds and try again.")
        if resp.status_code >= 400:
            raise GeminiError(f"Gemini API error ({resp.status_code}): {_extract_error_detail(resp)}", status_code=502)

        return _extract_reply_text(resp.json())

    if api_url:
        headers = {"Content-Type": "application/json"}
        if api_key and "key=" not in api_url:
            headers["x-goog-api-key"] = api_key
        reply = _dispatch(api_url, headers)
        if reply is None:
            raise GeminiError("Configured GEMINI_API_URL returned 404 (model or endpoint not found).", status_code=502)
        return reply

    models_to_try: List[str] = []
    for m in (configured_model, "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"):
        if m and m not in models_to_try:
            models_to_try.append(m)

    for model_name in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        reply = _dispatch(url, {"Content-Type": "application/json", "x-goog-api-key": api_key})
        if reply is not None:
            return reply

    raise GeminiError("No configured Gemini model was available on the API endpoint.", status_code=502)


def generate_text(prompt: str, context: str = "") -> str:
    """Single-turn convenience wrapper using the real Gemini REST API."""
    return generate_chat_reply(
        messages=[{"role": "user", "content": prompt}],
        system_instruction=context or None,
    )
