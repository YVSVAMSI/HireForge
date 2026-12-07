from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.services.database import get_database
from app.services.career_readiness import compute_from_student
from app.services.rag.assistant import chat, get_conversation
from app.services.rag.vector_store import index_platform_resources
from app.dependencies import get_current_user

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

@router.get("/dashboard")
async def get_career_dashboard(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    user_id = current_user["id"]
    
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found. Please complete profile setup.")

    resume = profile["resume"]
    readiness = compute_from_student(resume)
    
    job_analyses = []
    async for doc in db.database.analytics.find({"type": "skill_gap_analysis", "user_id": user_id}):
        job_analyses.append(doc.get("analysis", {}))

    notifications_count = await db.database.notifications.count_documents({"user_id": user_id, "read": False})

    return {
        "name": profile.get("full_name", current_user["name"]),
        "email": current_user["email"],
        "career_goal": resume.get("career_goal"),
        "ats_score": resume.get("ats", {}).get("score", 0),
        "career_readiness": readiness,
        "structured_profile": resume.get("structured_profile", {}),
        "skills_count": len(resume.get("canonical", [])),
        "github_analysis": resume.get("github_analysis"),
        "learning_progress": resume.get("learning_progress", {"completion_pct": 0}),
        "interview_stats": resume.get("interview_stats", {"average_score": 0, "sessions_completed": 0}),
        "job_analyses": job_analyses[:5],
        "notifications_count": notifications_count
    }

@router.post("/assistant/chat")
async def assistant_chat(body: ChatRequest, current_user: dict = Depends(get_current_user)):
    db = await get_database()
    user_id = current_user["id"]
    
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    resume = profile.get("resume") if profile else None

    context = None
    if resume:
        sp = resume.get("structured_profile", {})
        context = f"Skills: {sp.get('skills', [])}, ATS: {resume.get('ats', {}).get('score', 0)}, Goal: {resume.get('career_goal', 'N/A')}"
        
    return await chat(user_id, body.message, context)

@router.get("/assistant/history")
async def assistant_history(current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    messages = await get_conversation(user_id)
    return {"messages": messages}

@router.post("/assistant/index-resources")
async def index_resources():
    index_platform_resources()
    return {"message": "Platform resources indexed successfully"}

