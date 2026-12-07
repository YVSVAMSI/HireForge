from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime
from typing import Dict, Any, List
from pymongo.errors import DuplicateKeyError

from app.dependencies import get_current_user
from app.models.schemas import ApplicationCreate, DEFAULT_PLACEMENT_ROUNDS
from app.services.database import get_database
from app.services.eligibility import evaluate_student_eligibility
from app.services.semantic_matcher import match_skills_semantic, extract_job_requirements
from app.services.ats import compute_ats_score

router = APIRouter()


def _serialize_application(app: Dict[str, Any]) -> Dict[str, Any]:
    created_at = app.get("created_at")
    updated_at = app.get("updated_at")
    return {
        "id": str(app["_id"]),
        "job_id": str(app.get("job_id", "")),
        "user_id": app.get("user_id"),
        "company": app.get("company", ""),
        "title": app.get("title", ""),
        "resume_mode": app.get("resume_mode", "general"),
        "ats_score": app.get("ats_score", 0),
        "match_score": app.get("match_score", 0),
        "matched_skills": app.get("matched_skills", []),
        "missing_skills": app.get("missing_skills", []),
        "tailored_filename": app.get("tailored_filename"),
        "rounds": app.get("rounds", []),
        "current_round": app.get("current_round"),
        "status": app.get("status", "In Progress"),
        "rejected_round": app.get("rejected_round"),
        "feedback": app.get("feedback"),
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
        "updated_at": updated_at.isoformat() if hasattr(updated_at, "isoformat") else updated_at,
    }


def _build_initial_rounds(raw_rounds: List[str]) -> List[Dict[str, str]]:
    names = [r for r in raw_rounds if r] if raw_rounds else list(DEFAULT_PLACEMENT_ROUNDS)
    if names[0].lower() != "applied":
        names = ["Applied"] + names

    rounds = []
    for idx, name in enumerate(names):
        if idx == 0:
            status = "cleared"
        elif idx == 1:
            status = "pending"
        else:
            status = "upcoming"
        rounds.append({"name": name, "status": status})
    return rounds


@router.post("/applications")
async def submit_application(
    payload: ApplicationCreate,
    current_user: dict = Depends(get_current_user),
):
    """Submit an eligibility-gated application to a placement drive."""
    if current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts cannot submit student applications.")
    db = await get_database()
    user_id = current_user["id"]

    try:
        job_oid = ObjectId(payload.job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    job = await db.database.job_profiles.find_one({"_id": job_oid}, {"jd_file_b64": 0})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    elig = evaluate_student_eligibility(student_profile, job)
    if not elig["eligible"]:
        raise HTTPException(
            status_code=403,
            detail={
                "message": "You do not meet the eligibility criteria for this drive.",
                "reasons": elig["reasons"],
            },
        )

    existing = await db.database.applications.find_one({"user_id": user_id, "job_id": payload.job_id})
    if existing:
        raise HTTPException(status_code=409, detail="You have already applied to this drive.")

    ats_score = payload.ats_score
    match_score = payload.match_score
    matched_skills = payload.matched_skills
    missing_skills = payload.missing_skills

    if payload.resume_mode == "general":
        resume = (student_profile or {}).get("resume") or {}
        jd_text = (job.get("jd_text") or job.get("description") or "").strip()
        req_skills = list(job.get("required_skills") or [])
        if not req_skills and jd_text:
            req_skills = extract_job_requirements(jd_text).get("required_skills", [])
        ats_eval = compute_ats_score(
            resume.get("raw_text", ""),
            resume.get("canonical", []),
            jd_text=jd_text,
            required_skills=req_skills,
            preferred_skills=job.get("preferred_skills", []),
            jd_provided=True,
        )
        if ats_score is None:
            ats_score = ats_eval.get("score", 0)
        if match_score is None or matched_skills is None or missing_skills is None:
            student_skills = [s["skill"] for s in resume.get("canonical", []) if "skill" in s]
            if req_skills:
                sem = match_skills_semantic(student_skills, req_skills)
            else:
                sem = {
                    "match_score": ats_eval.get("jd_similarity_pct", 0.0),
                    "matched_skills": [],
                    "missing_skills": [],
                }
            if match_score is None:
                match_score = sem["match_score"]
            if matched_skills is None:
                matched_skills = sem["matched_skills"]
            if missing_skills is None:
                missing_skills = sem["missing_skills"]

    rounds = _build_initial_rounds(job.get("rounds") or list(DEFAULT_PLACEMENT_ROUNDS))
    current_round = rounds[1]["name"] if len(rounds) > 1 else rounds[0]["name"]
    now = datetime.utcnow()

    app_doc = {
        "user_id": user_id,
        "job_id": payload.job_id,
        "company": job.get("company", ""),
        "title": job.get("title", ""),
        "resume_mode": payload.resume_mode,
        "ats_score": round(float(ats_score or 0), 2),
        "match_score": round(float(match_score or 0), 2),
        "matched_skills": matched_skills or [],
        "missing_skills": missing_skills or [],
        "tailored_filename": payload.tailored_filename,
        "rounds": rounds,
        "current_round": current_round,
        "status": "In Progress",
        "rejected_round": None,
        "feedback": None,
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = await db.database.applications.insert_one(app_doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="You have already applied to this drive.")

    app_doc["_id"] = result.inserted_id
    return _serialize_application(app_doc)


@router.get("/applications/me")
async def get_my_applications(current_user: dict = Depends(get_current_user)):
    """Return all placement applications for the authenticated student sorted newest-first."""
    db = await get_database()
    user_id = current_user["id"]

    apps = []
    async for doc in db.database.applications.find({"user_id": user_id}).sort("created_at", -1):
        apps.append(_serialize_application(doc))
    return apps
