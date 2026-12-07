from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.services.database import get_database
from app.services.recommender import get_recommender
from app.services.extractor import extract_text_from_file
from app.services.semantic_matcher import extract_job_requirements, match_skills_semantic
from app.services.ats import compute_ats_score
from app.services.resume_optimizer import optimize_resume_sections
from app.utils.storage import save_uploaded_file
from app.config import UPLOAD_DIR
from app.dependencies import get_current_user
from datetime import datetime
from bson import ObjectId
import os

router = APIRouter()
os.makedirs(UPLOAD_DIR, exist_ok=True)

class RoadmapRequest(BaseModel):
    job_id: Optional[str] = None
    career_goal: Optional[str] = None

class OptimizeRequest(BaseModel):
    target_role: Optional[str] = None


@router.get("/roadmap")
async def get_learning_roadmap(
    job_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    student_skills = [s["skill"] for s in resume.get("canonical", [])]
    target_skills = ["Python", "JavaScript", "SQL", "AWS", "React"]

    if job_id:
        try:
            job = await db.database.job_profiles.find_one({"_id": ObjectId(job_id)})
            if job:
                target_skills = job.get("required_skills", []) + job.get("preferred_skills", [])
        except:
            pass

    recommender = get_recommender()
    path = recommender.get_personalized_learning_path(student_skills, target_skills)
    weekly = recommender.get_weekly_learning_plan(
        student_skills, target_skills, resume.get("career_goal", "")
    )

    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"resume.learning_progress": {"completion_pct": weekly.get("completion_pct", 0), "roadmap": weekly}}}
    )
    return {"learning_path": path, "weekly_plan": weekly}


@router.post("/roadmap/progress")
async def update_roadmap_progress(
    week: int,
    completed: bool = True,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    progress = resume.get("learning_progress", {})
    completed_weeks = progress.get("completed_weeks", [])
    if completed and week not in completed_weeks:
        completed_weeks.append(week)
    total = progress.get("roadmap", {}).get("total_weeks", 4)
    pct = round((len(completed_weeks) / max(total, 1)) * 100, 1)
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"resume.learning_progress": {**progress, "completed_weeks": completed_weeks, "completion_pct": pct}}}
    )
    return {"completion_pct": pct, "completed_weeks": completed_weeks}


@router.post("/jobs/upload")
async def upload_job_description(
    file: UploadFile = File(...),
    title: str = "Custom Job",
    company: str = "Company",
    current_user: dict = Depends(get_current_user)
):
    filepath = save_uploaded_file(file, UPLOAD_DIR)
    text = extract_text_from_file(filepath)
    extracted = extract_job_requirements(text)
    db = await get_database()
    job_doc = {
        "title": title,
        "company": company,
        "required_skills": extracted["required_skills"],
        "preferred_skills": [],
        "responsibilities": extracted["responsibilities"],
        "description": text[:5000],
        "uploaded_by": current_user["id"],
        "created_at": datetime.utcnow()
    }
    result = await db.database.job_profiles.insert_one(job_doc)
    return {"id": str(result.inserted_id), **job_doc}


@router.post("/jobs/{job_id}/match")
async def semantic_job_match(
    job_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    try:
        job = await db.database.job_profiles.find_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    student_skills = [s["skill"] for s in resume.get("canonical", [])]
    jd_text = (job.get("jd_text") or job.get("description") or "").strip()
    required = list(job.get("required_skills") or [])
    if not required and jd_text:
        required = extract_job_requirements(jd_text).get("required_skills", [])

    ats_for_role = compute_ats_score(
        resume.get("raw_text", ""),
        resume.get("canonical", []),
        jd_text=jd_text,
        required_skills=required,
        preferred_skills=job.get("preferred_skills", []),
        jd_provided=True,
    )
    if required:
        match_result = match_skills_semantic(student_skills, required)
    else:
        match_result = {
            "match_score": ats_for_role.get("jd_similarity_pct", 0.0),
            "matched_skills": [],
            "missing_skills": [],
            "semantic_matches": [],
            "match_details": [],
        }

    recommender = get_recommender()
    resources = recommender.recommend_resources_for_skills(match_result["missing_skills"], student_skills)

    analysis = {
        **match_result,
        "job_id": job_id,
        "job_title": job.get("title"),
        "company": job.get("company"),
        "ats_score_for_role": ats_for_role.get("score", resume.get("ats", {}).get("score", 0)),
        "ats_details": ats_for_role,
        "recommended_resources": resources[:5],
        "suggested_projects": [f"Build a project using {s}" for s in match_result["missing_skills"][:3]],
    }

    await db.database.analytics.update_one(
        {"type": "skill_gap_analysis", "user_id": user_id, "job_id": job_id},
        {"$set": {"analysis": analysis, "updated_at": datetime.utcnow()}},
        upsert=True
    )
    
    job_analyses = resume.get("job_analyses") or []
    job_analyses = [a for a in job_analyses if a.get("job_id") != job_id] + [analysis]
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"resume.job_analyses": job_analyses[-10:]}}
    )

    return analysis


@router.post("/resume/optimize")
async def optimize_resume(
    body: OptimizeRequest,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    return optimize_resume_sections(
        resume.get("raw_text", ""),
        resume.get("structured_profile", {}),
        body.target_role or resume.get("career_goal", "")
    )

