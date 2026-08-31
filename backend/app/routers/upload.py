from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import JSONResponse
from app.services.extractor import extract_text_from_file, extract_skills_from_text
from app.services.mapper import map_skills_bulk
from app.services.ats import compute_ats_score
from app.services.recommender import recommend_resources_for_student
from app.services.profile_parser import build_structured_profile
from app.services.career_readiness import compute_from_student
from app.services.rag.vector_store import index_student_documents
from app.services.database import get_database
from app.utils.storage import save_uploaded_file
from app.config import UPLOAD_DIR
from app.dependencies import get_current_user
from typing import Dict, Any, Optional
from datetime import datetime
import os

router = APIRouter()
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze_resume")
async def analyze_resume(
    file: UploadFile = File(...),
    career_goal: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Stateless resume analysis endpoint for Home page.
    Analyzes the uploaded resume and returns results WITHOUT
    modifying the user's stored General Resume profile.
    """
    if file.content_type not in (
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ):
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF/DOCX/DOC.")

    filepath = save_uploaded_file(file, UPLOAD_DIR)
    text = extract_text_from_file(filepath)
    extracted = extract_skills_from_text(text)
    canonical = map_skills_bulk([e["text"] for e in extracted])
    ats = compute_ats_score(text, canonical)
    structured = build_structured_profile(text, extracted, canonical)

    if career_goal:
        structured["career_goals"] = structured.get("career_goals", []) + [career_goal]

    student_skills = [c["skill"] for c in canonical]
    target_skills = ["Python", "JavaScript", "SQL", "AWS", "React", "Docker"]
    recommendations = recommend_resources_for_student(student_skills, target_skills)

    resume_data = {
        "filename": file.filename,
        "extracted": extracted,
        "canonical": canonical,
        "ats": ats,
        "recommendations": recommendations,
        "structured_profile": structured,
        "career_goal": career_goal,
        "career_readiness": {},
    }

    readiness = compute_from_student(resume_data)
    resume_data["career_readiness"] = readiness

    # Return analysis results directly — NO database writes, NO profile changes
    return JSONResponse(content={
        "filename": file.filename,
        "has_resume": True,
        "extracted": extracted,
        "canonical": canonical,
        "ats": ats,
        "recommendations": recommendations,
        "structured_profile": structured,
        "career_readiness": readiness,
        "career_goal": career_goal,
    })

@router.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...),
    career_goal: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    if file.content_type not in (
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ):
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF/DOCX/DOC.")

    filepath = save_uploaded_file(file, UPLOAD_DIR)
    text = extract_text_from_file(filepath)
    extracted = extract_skills_from_text(text)
    canonical = map_skills_bulk([e["text"] for e in extracted])
    ats = compute_ats_score(text, canonical)
    structured = build_structured_profile(text, extracted, canonical)
    
    if career_goal:
        structured["career_goals"] = structured.get("career_goals", []) + [career_goal]

    student_skills = [c["skill"] for c in canonical]
    
    target_skills = ["Python", "JavaScript", "SQL", "AWS", "React", "Docker"]
    recommendations = recommend_resources_for_student(student_skills, target_skills)

    db = await get_database()
    user_id = current_user["id"]
    
    resume_data = {
        "filename": file.filename,
        "raw_text": text,
        "extracted": extracted,
        "canonical": canonical,
        "ats": ats,
        "recommendations": recommendations,
        "structured_profile": structured,
        "career_goal": career_goal,
        "career_readiness": {},
        "github_analysis": None,
        "learning_progress": {},
        "interview_stats": {},
        "updated_at": datetime.utcnow()
    }
    
    # Compute readiness score
    readiness = compute_from_student(resume_data)
    resume_data["career_readiness"] = readiness
    
    # Upsert the student_profiles collection for this user
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "resume": resume_data,
                "profile_completion": 100, # Mocked for now, can be calculated later
                "updated_at": datetime.utcnow()
            },
            "$setOnInsert": {
                "created_at": datetime.utcnow()
            }
        },
        upsert=True
    )
    
    # RAG index using user_id instead of resume_id to isolate data
    index_student_documents(user_id, text, structured)
    
    # Mark profile setup as completed
    from bson import ObjectId
    await db.database.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"profile_setup_completed": True}}
    )

    profile = {
        "id": user_id,
        "name": structured.get("name", current_user["name"]),
        "has_resume": True,
        "extracted": extracted,
        "canonical": canonical,
        "ats": ats,
        "recommendations": recommendations,
        "structured_profile": structured,
        "career_readiness": readiness,
        "career_goal": career_goal
    }
    return JSONResponse(content=profile)


@router.get("/student/me")
async def get_my_profile(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    user_id = current_user["id"]
    
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    
    if not profile or "resume" not in profile:
        return {"has_resume": False, "user": current_user}

    resume = profile["resume"]
    return {
        "id": user_id,
        "name": profile.get("full_name", current_user["name"]),
        "college": profile.get("college"),
        "graduation_year": profile.get("graduation_year"),
        "github_url": profile.get("github_url"),
        "leetcode_url": profile.get("leetcode_url"),
        "portfolio_url": profile.get("portfolio_url"),
        "has_resume": True,
        "extracted": resume.get("extracted", []),
        "canonical": resume.get("canonical", []),
        "ats": resume.get("ats", {}),
        "recommendations": resume.get("recommendations", {}),
        "structured_profile": resume.get("structured_profile", {}),
        "raw_text": resume.get("raw_text", ""),
        "career_readiness": resume.get("career_readiness", {}),
        "career_goal": resume.get("career_goal"),
        "github_analysis": resume.get("github_analysis"),
        "learning_progress": resume.get("learning_progress", {}),
        "interview_stats": resume.get("interview_stats", {})
    }

@router.post("/student/profile")
async def update_my_profile(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    
    update_data = {
        "full_name": data.get("full_name"),
        "college": data.get("college"),
        "graduation_year": data.get("graduation_year"),
        "github_url": data.get("github_url"),
        "leetcode_url": data.get("leetcode_url"),
        "portfolio_url": data.get("portfolio_url"),
        "updated_at": datetime.utcnow()
    }
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": update_data, "$setOnInsert": {"created_at": datetime.utcnow()}},
        upsert=True
    )
    
    return {"message": "Profile updated successfully"}

