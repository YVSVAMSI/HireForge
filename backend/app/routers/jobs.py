from fastapi import APIRouter, HTTPException, Depends, Response, Query
from fastapi.responses import FileResponse
from bson import ObjectId
import base64
import os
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
    async for job in db.database.job_profiles.find({}, {"jd_file_b64": 0}):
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
    async for job in db.database.job_profiles.find({}, {"jd_file_b64": 0}).sort("created_at", -1):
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
            "jd_text": job.get("jd_text") or job.get("description", ""),
            "jd_filename": job.get("jd_filename"),
            "jd_content_type": job.get("jd_content_type"),
            "has_jd_file": bool(job.get("has_jd_file") or job.get("jd_file_b64") or job.get("jd_filepath") or job.get("jd_filename")),
            "deadline": job.get("deadline"),
            "rounds": job.get("rounds") or DEFAULT_PLACEMENT_ROUNDS,
            "eligibility_criteria": job.get("eligibility_criteria") or {},
            "created_at": job.get("created_at").isoformat() if hasattr(job.get("created_at"), "isoformat") else job.get("created_at"),
            "eligibility": eligibility,
            "already_applied": job_id in applied_job_ids,
        })
    return feed


@router.get("/{job_id}/jd")
async def download_job_description(
    job_id: str,
    download: bool = Query(False),
    current_user: dict = Depends(get_current_user),
):
    """Allow authenticated students/admins to view inline or download the official JD sent by the admin."""
    db = await get_database()
    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    job = await db.database.job_profiles.find_one({"_id": oid})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    disposition = "attachment" if download else "inline"
    filename = job.get("jd_filename") or f"{job.get('company', 'Company')}_JD.pdf"

    jd_b64 = job.get("jd_file_b64")
    if jd_b64:
        raw_bytes = base64.b64decode(jd_b64)
        media_type = job.get("jd_content_type") or "application/pdf"
        return Response(
            content=raw_bytes,
            media_type=media_type,
            headers={"Content-Disposition": f'{disposition}; filename="{filename}"'},
        )

    jd_filepath = job.get("jd_filepath")
    if jd_filepath and os.path.exists(jd_filepath):
        return FileResponse(
            jd_filepath,
            media_type=job.get("jd_content_type") or "application/pdf",
            filename=filename if download else None,
            headers={"Content-Disposition": f'{disposition}; filename="{filename}"'},
        )

    jd_text = (job.get("jd_text") or job.get("description") or "").strip()
    if jd_text:
        safe_company = (job.get("company") or "Company").replace(" ", "_")
        safe_title = (job.get("title") or "Role").replace(" ", "_")
        return Response(
            content=jd_text,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'{disposition}; filename="{safe_company}_{safe_title}_JD.txt"'},
        )

    raise HTTPException(status_code=404, detail="No official job description attached for this drive.")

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
