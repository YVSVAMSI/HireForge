import os
from typing import Optional, List, Dict
from app.config import GEMINI_API_KEY, GEMINI_MODEL


def is_gemini_available() -> bool:
    return bool(GEMINI_API_KEY)


def generate_text(prompt: str, context: str = "") -> str:
    if not GEMINI_API_KEY:
        return _fallback_response(prompt, context)
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        full_prompt = f"{context}\n\nUser: {prompt}" if context else prompt
        response = model.generate_content(full_prompt)
        return response.text.strip()
    except Exception as e:
        return _fallback_response(prompt, context, error=str(e))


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
    p = prompt.lower()
    if "interview" in p or "score" in p:
        return "SCORE: 70\nFEEDBACK: Good effort. Add specific examples and metrics to strengthen your answer.\nSTRENGTHS: Clear communication\nIMPROVEMENTS: Use STAR method, quantify results"
    if "rewrite" in p or "resume" in p:
        return context or "Enhanced with action verbs and measurable outcomes. (Configure GEMINI_API_KEY for AI-powered rewriting.)"
    if "ats" in p:
        return "Your ATS score reflects keyword density, section structure, and quantified achievements. Add action verbs, standard sections (Experience, Education, Skills), and metrics to improve."
    if "missing skill" in p or "skill" in p:
        return "Based on your profile, focus on building projects that demonstrate your target skills. Complete relevant certifications and contribute to open-source repositories."
    if "roadmap" in p or "learn" in p:
        return "Recommended 12-week plan: Week 1-4 fundamentals, Week 5-8 projects, Week 9-10 certifications, Week 11-12 interview prep. Configure GEMINI_API_KEY for personalized AI guidance."
    base = "I'm your AI Career Assistant. "
    if context:
        base += "Based on your documents: "
    base += "I can help with resume optimization, job matching, interview prep, and learning roadmaps. "
    if error:
        base += f"(Note: Using offline mode — {error[:80]})"
    else:
        base += "Set GEMINI_API_KEY in your environment for full AI capabilities."
    return base
