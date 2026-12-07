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
from app.services.semantic_matcher import match_skills_semantic, extract_job_requirements
from app.models.schemas import StudentProfileUpdate
from app.utils.storage import save_uploaded_file
from app.config import UPLOAD_DIR
from app.dependencies import get_current_user
from bson import ObjectId
from typing import Dict, Any, Optional
from datetime import datetime
import os

router = APIRouter()
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze_resume")
async def analyze_resume(
    file: UploadFile = File(...),
    career_goal: Optional[str] = Form(None),
    job_id: Optional[str] = Form(None),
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
    skill_phrases = [e["text"] for e in extracted if e.get("category") in ("TECHNICAL", "SOFT")]
    raw_canonical = map_skills_bulk(skill_phrases)
    canonical_map = {}
    for item in raw_canonical:
        name = item["skill"]
        if name not in canonical_map or item.get("score", 0) > canonical_map[name].get("score", 0):
            canonical_map[name] = item
    canonical = list(canonical_map.values())
    structured = build_structured_profile(text, extracted, canonical)

    if career_goal:
        structured["career_goals"] = structured.get("career_goals", []) + [career_goal]

    student_skills = [c["skill"] for c in canonical]
    target_skills = ["Python", "JavaScript", "SQL", "AWS", "React", "Docker"]
    recommendations = recommend_resources_for_student(student_skills, target_skills)

    job_doc = None
    job_match = None
    if job_id:
        db = await get_database()
        try:
            job_oid = ObjectId(job_id)
        except Exception:
            raise HTTPException(status_code=404, detail="Job not found")
        job_doc = await db.database.job_profiles.find_one({"_id": job_oid}, {"jd_file_b64": 0})
        if not job_doc:
            raise HTTPException(status_code=404, detail="Job not found")

        jd_str = (job_doc.get("jd_text") or job_doc.get("description") or "").strip()
        req_skills = list(job_doc.get("required_skills") or [])
        if not req_skills and jd_str:
            req_skills = extract_job_requirements(jd_str).get("required_skills", [])

        ats = compute_ats_score(
            text,
            canonical,
            jd_text=jd_str,
            required_skills=req_skills,
            preferred_skills=job_doc.get("preferred_skills", []),
            jd_provided=True,
        )
        if req_skills:
            semantic_result = match_skills_semantic(student_skills, req_skills)
        else:
            semantic_result = {
                "match_score": ats.get("jd_similarity_pct", 0.0),
                "matched_skills": [],
                "missing_skills": [],
                "semantic_matches": [],
                "match_details": [],
            }
        job_match = {
            **semantic_result,
            "job_id": job_id,
            "job_title": job_doc.get("title"),
            "company": job_doc.get("company"),
        }
    else:
        ats = compute_ats_score(text, canonical)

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
        "job_match": job_match,
    })

@router.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...),
    career_goal: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts do not have student resumes.")
    if file.content_type not in (
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ):
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF/DOCX/DOC.")

    filepath = save_uploaded_file(file, UPLOAD_DIR)
    text = extract_text_from_file(filepath)
    extracted = extract_skills_from_text(text)
    skill_phrases = [e["text"] for e in extracted if e.get("category") in ("TECHNICAL", "SOFT")]
    raw_canonical = map_skills_bulk(skill_phrases)
    canonical_map = {}
    for item in raw_canonical:
        name = item["skill"]
        if name not in canonical_map or item.get("score", 0) > canonical_map[name].get("score", 0):
            canonical_map[name] = item
    canonical = list(canonical_map.values())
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
    if current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts do not have student profiles.")
    db = await get_database()
    user_id = current_user["id"]
    
    profile = await db.database.student_profiles.find_one({"user_id": user_id})

    academic_fields = {
        "college": profile.get("college") if profile else None,
        "graduation_year": profile.get("graduation_year") if profile else None,
        "github_url": profile.get("github_url") if profile else None,
        "leetcode_url": profile.get("leetcode_url") if profile else None,
        "portfolio_url": profile.get("portfolio_url") if profile else None,
        "cgpa": profile.get("cgpa") if profile else None,
        "tenth_pct": profile.get("tenth_pct") if profile else None,
        "twelfth_pct": profile.get("twelfth_pct") if profile else None,
        "branch": profile.get("branch") if profile else None,
        "active_backlogs": profile.get("active_backlogs", 0) if profile else 0,
    }
    
    if not profile or "resume" not in profile:
        return {"has_resume": False, "user": current_user, **academic_fields}

    resume = profile["resume"]
    return {
        "id": user_id,
        "name": profile.get("full_name") or current_user["name"],
        **academic_fields,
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
    data: StudentProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts do not have student profiles.")
    db = await get_database()
    user_id = current_user["id"]

    payload = data.model_dump(exclude_unset=True)
    if "branch" in payload and payload["branch"] is not None:
        payload["branch"] = payload["branch"].strip() or None
    if "active_backlogs" in payload and payload["active_backlogs"] is None:
        payload["active_backlogs"] = 0

    update_data = {
        **payload,
        "updated_at": datetime.utcnow()
    }
    set_on_insert = {"created_at": datetime.utcnow()}
    if "active_backlogs" not in update_data:
        set_on_insert["active_backlogs"] = 0

    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": update_data, "$setOnInsert": set_on_insert},
        upsert=True
    )
    
    return {"message": "Profile updated successfully"}

