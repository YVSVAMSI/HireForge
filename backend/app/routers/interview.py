from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from app.services.database import get_database
from app.services.interview_service import generate_questions, evaluate_answer, compute_interview_readiness
from app.dependencies import get_current_user
from datetime import datetime

router = APIRouter()

class EvaluateRequest(BaseModel):
    question_id: str
    question: str
    answer: str
    skill: str = ""
    qtype: str = "technical"

class SessionRequest(BaseModel):
    role: Optional[str] = "Software Engineer"
    count: int = 5

@router.post("/generate")
async def generate_interview_questions(
    body: SessionRequest,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    resume = profile.get("resume") if profile else None
    
    skills = []
    if resume:
        skills = [s["skill"] for s in resume.get("canonical", [])]
    questions = generate_questions(skills, body.role or (resume.get("career_goal") if resume else "Software Engineer"), body.count)
    return {"questions": questions, "role": body.role}


@router.post("/evaluate")
async def evaluate_interview_answer_endpoint(
    body: EvaluateRequest,
    current_user: dict = Depends(get_current_user)
):
    result = evaluate_answer(body.question, body.answer, body.skill, body.qtype)
    return result


@router.post("/session/complete")
async def complete_interview_session(
    scores: List[int],
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    avg = sum(scores) / len(scores) if scores else 0
    session = {
        "completed_at": datetime.utcnow().isoformat(),
        "questions_count": len(scores),
        "average_score": round(avg, 1),
        "scores": scores,
    }
    
    sessions = profile.get("interview_sessions", []) + [session]
    stats = compute_interview_readiness(sessions)
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"interview_sessions": sessions[-20:], "resume.interview_stats": stats}}
    )
    return {"session": session, "interview_stats": stats}


@router.get("/stats")
async def get_interview_stats(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    
    if not profile or "resume" not in profile:
        return {"interview_readiness_score": 0, "sessions_completed": 0}

    resume = profile["resume"]
    return resume.get("interview_stats", compute_interview_readiness([]))

