from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import JobProfileCreate
from app.services.mapper import normalize_skill_list
from app.services.workshop import recommend_workshops_for_job
from app.services.notification import get_notification_service
from app.routers.upload import STUDENTS_DB
from app.services.database import get_database
from app.routers.auth import get_current_user
from typing import Dict, Any
import uuid

router = APIRouter()

# In-memory stores
JOB_PROFILES = {}  # job_id -> jobprofile
WORKSHOP_CATALOG = []  # loaded from models/workshops.json on startup (we'll load lazily)

@router.post("/job_profile")
async def create_job_profile(payload: JobProfileCreate):
    # Normalize skills
    normalized = normalize_skill_list(payload.required_skills)
    job_id = str(uuid.uuid4())
    JOB_PROFILES[job_id] = {
        "id": job_id,
        "title": payload.title,
        "required_skills": normalized,
        "weights": payload.weights or {}
    }
    return JOB_PROFILES[job_id]

@router.get("/job/{job_id}/gap_analysis")
async def gap_analysis(job_id: str):
    job = JOB_PROFILES.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    results = []
    for s in STUDENTS_DB.values():
        student_skills = {c['skill'] for c in s['canonical']}
        matched = list(student_skills.intersection(set(job['required_skills'])))
        missing = list(set(job['required_skills']) - student_skills)
        # compute match score simple
        match_score = round(100 * len(matched) / max(1, len(job['required_skills'])))
        results.append({
            "student_id": s['id'],
            "name": s['name'],
            "matched": matched,
            "missing": missing,
            "match_score": match_score
        })
    # aggregate missing frequency
    freq = {}
    for r in results:
        for m in r['missing']:
            freq[m] = freq.get(m, 0) + 1
    return {"details": results, "missing_frequency": freq}

@router.post("/job/{job_id}/recommend_workshops")
async def recommend_workshops(job_id: str, top_k: int = 3):
    job = JOB_PROFILES.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return recommend_workshops_for_job(job['required_skills'], top_k=top_k)

@router.post("/job/{job_id}/send_notifications")
async def send_targeted_notifications(job_id: str, workshop_id: str = None):
    """Send targeted notifications to students based on skill gaps"""
    job = JOB_PROFILES.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    notification_service = get_notification_service()
    
    # Get all students
    students = list(STUDENTS_DB.values())
    
    if workshop_id:
        # Send workshop-specific notifications
        # In a real system, you'd fetch workshop details from database
        workshop = {
            "name": "Recommended Workshop",
            "skills": job['required_skills'][:3],  # Top 3 required skills
            "duration_hours": 8,
            "cost": 100
        }
        
        notifications = notification_service.send_workshop_notifications(workshop, students)
    else:
        # Send general skill gap notifications
        notifications = notification_service.send_skill_gap_notifications(job, students)
    
    return {
        "message": f"Sent {len(notifications)} notifications",
        "notifications": notifications
    }

# Receive student profile data sent from Student Dashboard and persist to DB
@router.post("/receive_profile")
async def receive_profile(payload: Dict[str, Any], current_user: Dict[str, Any] = Depends(get_current_user)):
    """Persist a student's shared profile snapshot to MongoDB and mark as shared_with_admin.
    Only students may call this. The admin will later see these in the Students section.
    """
    if current_user.get("role") != "student":
        raise HTTPException(status_code=403, detail="Only students can send profiles")

    db = await get_database()
    email = current_user.get("sub") or current_user.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Missing user email")

    # Upsert student document by email
    existing = await db.database.students.find_one({"email": email})

    resume_snapshot = {
        "name": payload.get("name"),
        "canonical": payload.get("canonical", []),
        "extracted": payload.get("skillsExtracted") or payload.get("extracted", []),
        "ats": payload.get("otherExtractedData", {}).get("ats") or payload.get("ats"),
        "recommendations": payload.get("otherExtractedData", {}).get("recommendations") or payload.get("recommendations"),
        "raw_text": payload.get("otherExtractedData", {}).get("raw_text") or payload.get("raw_text")
    }

    if existing:
        await db.database.students.update_one(
            {"_id": existing["_id"]},
            {
                "$set": {
                    "name": payload.get("name") or existing.get("name"),
                    "email": email,
                    "shared_with_admin": True
                },
                "$push": {"resumes": resume_snapshot}
            }
        )
        student_id = str(existing["_id"])
    else:
        insert_res = await db.database.students.insert_one({
            "user_id": current_user.get("user_id"),
            "email": email,
            "name": payload.get("name") or email.split("@")[0],
            "resumes": [resume_snapshot],
            "skills": [c.get("skill") for c in (resume_snapshot.get("canonical") or [])],
            "analytics": {},
            "shared_with_admin": True
        })
        student_id = str(insert_res.inserted_id)

    return {"message": "Profile stored and shared with admin", "student_id": student_id}

@router.get("/analytics/skill_distribution")
async def get_skill_distribution():
    """Get analytics on skill distribution across all students"""
    all_skills = []
    skill_categories = {"TECHNICAL": 0, "SOFT": 0, "PROJECT": 0}
    
    for student in STUDENTS_DB.values():
        for skill in student.get("extracted", []):
            all_skills.append(skill["text"])
            category = skill.get("category", "TECHNICAL")
            if category in skill_categories:
                skill_categories[category] += 1
    
    # Count skill frequency
    from collections import Counter
    skill_frequency = Counter(all_skills)
    
    return {
        "total_students": len(STUDENTS_DB),
        "total_skills": len(all_skills),
        "skill_categories": skill_categories,
        "top_skills": skill_frequency.most_common(10),
        "unique_skills": len(set(all_skills))
    }

@router.get("/analytics/ats_scores")
async def get_ats_analytics():
    """Get analytics on ATS scores across all students"""
    scores = []
    for student in STUDENTS_DB.values():
        if "ats" in student:
            scores.append(student["ats"]["score"])
    
    if not scores:
        return {"message": "No ATS scores available"}
    
    return {
        "average_score": round(sum(scores) / len(scores), 2),
        "min_score": min(scores),
        "max_score": max(scores),
        "score_distribution": {
            "excellent": len([s for s in scores if s >= 80]),
            "good": len([s for s in scores if 60 <= s < 80]),
            "fair": len([s for s in scores if 40 <= s < 60]),
            "poor": len([s for s in scores if s < 40])
        }
    }