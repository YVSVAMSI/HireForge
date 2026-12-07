from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import JobProfile, Company, DEFAULT_PLACEMENT_ROUNDS
from app.services.database import get_database
from app.services.eligibility import evaluate_student_eligibility
from app.dependencies import get_current_user
from typing import List, Dict, Any

router = APIRouter()

@router.get("/companies", response_model=List[Company])
async def get_companies():
    """Get all companies"""
    db = await get_database()
    companies = []
    async for company in db.database.companies.find():
        companies.append(Company(
            id=str(company["_id"]),
            name=company["name"],
            industry=company.get("industry", ""),
            size=company.get("size", ""),
            location=company.get("location", ""),
            description=company.get("description", "")
        ))
    return companies

@router.get("/jobs", response_model=List[JobProfile])
async def get_job_profiles():
    """Get all job profiles"""
    db = await get_database()
    jobs = []
    async for job in db.database.job_profiles.find():
        jobs.append(JobProfile(
            id=str(job["_id"]),
            title=job["title"],
            company=job["company"],
            required_skills=job["required_skills"],
            preferred_skills=job.get("preferred_skills", []),
            experience_level=job.get("experience_level", ""),
            salary_range=job.get("salary_range", ""),
            location=job.get("location", ""),
            description=job.get("description", ""),
            deadline=job.get("deadline"),
            rounds=job.get("rounds"),
            eligibility_criteria=job.get("eligibility_criteria"),
        ))
    return jobs


@router.get("/feed")
async def get_job_feed(current_user: dict = Depends(get_current_user)):
    """Get all job profiles enriched with student eligibility and application status."""
    db = await get_database()
    user_id = current_user["id"]
    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})

    applied_job_ids = set()
    async for app in db.database.applications.find({"user_id": user_id}, {"job_id": 1}):
        applied_job_ids.add(str(app["job_id"]))

    feed = []
    async for job in db.database.job_profiles.find().sort("created_at", -1):
        job_id = str(job["_id"])
        eligibility = evaluate_student_eligibility(student_profile, job)
        feed.append({
            "id": job_id,
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "required_skills": job.get("required_skills", []),
            "preferred_skills": job.get("preferred_skills", []),
            "experience_level": job.get("experience_level", ""),
            "salary_range": job.get("salary_range", ""),
            "location": job.get("location", ""),
            "description": job.get("description", ""),
            "deadline": job.get("deadline"),
            "rounds": job.get("rounds") or DEFAULT_PLACEMENT_ROUNDS,
            "eligibility_criteria": job.get("eligibility_criteria") or {},
            "created_at": job.get("created_at").isoformat() if hasattr(job.get("created_at"), "isoformat") else job.get("created_at"),
            "eligibility": eligibility,
            "already_applied": job_id in applied_job_ids,
        })
    return feed

@router.delete("/students/me")
async def delete_my_resume_data(current_user: dict = Depends(get_current_user)):
    """Delete a resume by its ID to reset dashboard state"""
    db = await get_database()
    user_id = current_user["id"]
    try:
        await db.database.student_profiles.update_one(
            {"user_id": user_id},
            {"$unset": {"resume": 1, "profile_completion": 1}}
        )
        await db.database.analytics.delete_many({"user_id": user_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete: {str(e)}")
        
    return {"status": "success", "message": "Resume data cleared successfully"}
