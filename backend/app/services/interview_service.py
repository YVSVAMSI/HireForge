import random
from typing import List, Dict
from app.services.gemini_client import generate_text, evaluate_interview_answer


TECHNICAL_TEMPLATES = [
    "Explain the difference between {skill} and related technologies you've used.",
    "Describe a challenging project where you applied {skill}. What was your approach?",
    "How would you optimize a system that uses {skill} for better performance?",
    "What are common pitfalls when working with {skill} and how do you avoid them?",
    "Design a solution using {skill} for a real-world problem you've encountered.",
]

BEHAVIORAL_TEMPLATES = [
    "Tell me about a time you had a conflict with a team member. How did you resolve it?",
    "Describe a situation where you had to learn a new technology quickly.",
    "Give an example of when you took initiative beyond your assigned responsibilities.",
    "Tell me about a project that failed or didn't go as planned. What did you learn?",
    "Describe a time you had to meet a tight deadline. How did you prioritize?",
]

HR_TEMPLATES = [
    "Why are you interested in this role and our company?",
    "Where do you see yourself in 3-5 years?",
    "What are your greatest strengths and weaknesses?",
    "Why should we hire you over other candidates?",
    "What salary range are you expecting?",
]


def generate_questions(skills: List[str], role: str = "Software Engineer", count: int = 5) -> List[Dict]:
    questions = []
    skills = skills or ["Python", "Problem Solving"]
    for i in range(min(count, len(TECHNICAL_TEMPLATES))):
        skill = skills[i % len(skills)]
        questions.append({
            "id": f"tech_{i}",
            "type": "technical",
            "question": TECHNICAL_TEMPLATES[i].format(skill=skill),
            "skill": skill,
            "difficulty": "medium",
        })
    for i, tmpl in enumerate(BEHAVIORAL_TEMPLATES[:2]):
        questions.append({"id": f"beh_{i}", "type": "behavioral", "question": tmpl, "skill": "soft skills", "difficulty": "medium"})
    for i, tmpl in enumerate(HR_TEMPLATES[:2]):
        questions.append({"id": f"hr_{i}", "type": "hr", "question": tmpl, "skill": "general", "difficulty": "easy"})
    random.shuffle(questions)
    return questions[:count]


def evaluate_answer(question: str, answer: str, skill: str = "", qtype: str = "technical") -> Dict:
    return evaluate_interview_answer(question, answer, skill)


def compute_interview_readiness(sessions: List[Dict]) -> Dict:
    if not sessions:
        return {"interview_readiness_score": 0, "sessions_completed": 0, "average_score": 0}
    scores = [s.get("average_score", 0) for s in sessions if s.get("average_score") is not None]
    avg = sum(scores) / len(scores) if scores else 0
    return {
        "interview_readiness_score": round(min(100, avg * 0.7 + len(sessions) * 5), 1),
        "sessions_completed": len(sessions),
        "average_score": round(avg, 1),
    }
