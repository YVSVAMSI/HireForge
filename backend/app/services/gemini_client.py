import os
from typing import Optional, Dict, List
import httpx
from app.config import GEMINI_API_KEY, GEMINI_API_URL, GEMINI_MODEL


def _get_gemini_credentials():
    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY).strip()
    api_url = os.getenv("GEMINI_API_URL", GEMINI_API_URL).strip()
    model = os.getenv("GEMINI_MODEL", GEMINI_MODEL).strip() or "gemini-2.5-flash"

    # Handle case where user pasted full Gemini URL into GEMINI_API_KEY
    if api_key.startswith("http://") or api_key.startswith("https://"):
        api_url = api_key
        api_key = ""

    return api_key, api_url, model


def is_gemini_available() -> bool:
    api_key, api_url, _ = _get_gemini_credentials()
    return bool(api_key or api_url)


def _call_gemini_rest(full_prompt: str) -> Optional[str]:
    api_key, api_url, configured_model = _get_gemini_credentials()
    if not api_key and not api_url:
        return None

    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 1024,
        },
    }

    if api_url:
        headers = {"Content-Type": "application/json"}
        if api_key and "key=" not in api_url:
            headers["x-goog-api-key"] = api_key
        resp = httpx.post(api_url, json=payload, headers=headers, timeout=25.0)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    models_to_try: List[str] = []
    for m in (configured_model, "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"):
        if m and m not in models_to_try:
            models_to_try.append(m)

    last_err = None
    for model_name in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            resp = httpx.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                timeout=25.0,
            )
            if resp.status_code == 404:
                continue
            resp.raise_for_status()
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            last_err = e
            continue

    if last_err:
        raise last_err
    return None


def generate_text(prompt: str, context: str = "") -> str:
    full_prompt = f"{context}\n\nUser: {prompt}" if context else prompt
    if is_gemini_available():
        try:
            result = _call_gemini_rest(full_prompt)
            if result:
                return result
        except Exception as e:
            return _fallback_response(prompt, context, error=str(e))
    return _fallback_response(prompt, context)


def evaluate_interview_answer(question: str, answer: str, skill: str = "") -> Dict:
    prompt = f"""Evaluate this interview answer.
Question: {question}
Skill area: {skill}
Answer: {answer}

Respond in this exact format:
SCORE: [0-100]
FEEDBACK: [2-3 sentences of constructive feedback]
STRENGTHS: [comma-separated strengths]
IMPROVEMENTS: [comma-separated areas to improve]"""
    raw = generate_text(prompt)
    return _parse_evaluation(raw, answer)


def rewrite_resume_section(section_text: str, target_role: str = "") -> str:
    prompt = f"""Rewrite this resume section using strong action verbs and quantified achievements.
Keep all facts accurate. Target role: {target_role or 'software engineering'}
Original:
{section_text}

Return only the improved text."""
    return generate_text(prompt)


def _parse_evaluation(raw: str, answer: str) -> Dict:
    score = 65
    feedback = raw
    strengths = []
    improvements = []
    for line in raw.split("\n"):
        upper = line.upper()
        if upper.startswith("SCORE:"):
            try:
                score = int("".join(c for c in line.split(":")[1] if c.isdigit())[:3] or "65")
            except ValueError:
                pass
        elif upper.startswith("FEEDBACK:"):
            feedback = line.split(":", 1)[1].strip()
        elif upper.startswith("STRENGTHS:"):
            strengths = [s.strip() for s in line.split(":", 1)[1].split(",") if s.strip()]
        elif upper.startswith("IMPROVEMENTS:"):
            improvements = [s.strip() for s in line.split(":", 1)[1].split(",") if s.strip()]
    if not answer.strip():
        score = 0
        feedback = "Please provide an answer to receive feedback."
    return {
        "score": min(100, max(0, score)),
        "feedback": feedback,
        "strengths": strengths or ["Attempted the question"],
        "improvements": improvements or ["Add more specific examples"],
    }


def _fallback_response(prompt: str, context: str = "", error: str = "") -> str:
    # Check if this is explicitly an interview answer grading prompt
    if "Evaluate this interview answer." in prompt and "Respond in this exact format:" in prompt:
        return (
            "SCORE: 70\n"
            "FEEDBACK: Good effort. Add specific examples and metrics to strengthen your answer.\n"
            "STRENGTHS: Clear communication\n"
            "IMPROVEMENTS: Use STAR method, quantify results"
        )
    if "Rewrite this resume section" in prompt:
        return context or "Enhanced with action verbs and measurable outcomes. (Set GEMINI_API_KEY / GEMINI_API_URL for AI-powered rewriting.)"

    # Extract only the student's question so system-prompt keywords don't trigger wrong templates
    question_part = prompt.split("Student question:")[-1].strip().lower()
    if "ats" in question_part:
        base = "Your ATS score measures JD skill alignment, contextual relevance, and Google XYZ impact bullets. Add missing JD keywords into your projects/experience and quantify outcomes (%, ms, scale)."
    elif "missing" in question_part or "skill" in question_part:
        base = "Focus on the missing skills listed on your target drives by building 1–2 small applied projects and adding them to your tailored resume."
    elif "roadmap" in question_part or "plan" in question_part or "week" in question_part:
        base = "Try a focused 4-week plan: Week 1 core CS/DSA fundamentals, Week 2 target role stack & missing skills, Week 3 quantified resume tailoring, Week 4 timed mock interviews."
    elif "prepare" in question_part or "assessment" in question_part or "interview" in question_part:
        base = "Review the company's official JD and required skills in Opportunities, practice timed coding/problem-solving for Online Assessments, and prepare 2–3 STAR/XYZ stories from your projects."
    else:
        base = "I can help with resume optimization, JD fit, interview preparation, and learning roadmaps."

    if error:
        base += f"\n\n(Gemini API call failed: {error[:120]})"
    elif not is_gemini_available():
        base += "\n\n(Offline fallback mode — set GEMINI_API_KEY or GEMINI_API_URL in backend environment variables to enable live Gemini responses.)"
    return base
