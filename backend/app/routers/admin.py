from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.datastructures import UploadFile as StarletteUploadFile
from bson import ObjectId
from datetime import datetime
from typing import List, Optional, Dict, Any
import base64
import json
import os

from app.dependencies import require_admin
from app.models.schemas import (
    AdminJobCreate,
    AdminJobUpdate,
    EligibilityCriteria,
    ApplicationStageUpdate,
    DEFAULT_PLACEMENT_ROUNDS,
)
from app.services.database import get_database
from app.services.notification import dispatch_job_notifications, create_notification
from app.services.extractor import extract_text_from_file
from app.services.semantic_matcher import extract_job_requirements
from app.utils.storage import save_uploaded_file
from app.config import UPLOAD_DIR

router = APIRouter(dependencies=[Depends(require_admin)])


def _parse_list_field(val: Any) -> List[str]:
    if not val:
        return []
    if isinstance(val, list):
        return [str(v).strip() for v in val if str(v).strip()]
    if isinstance(val, str):
        text = val.strip()
        if not text:
            return []
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return [str(v).strip() for v in parsed if str(v).strip()]
            except Exception:
                pass
        return [s.strip() for s in text.split(",") if s.strip()]
    return []


def _parse_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    return float(val)


def _parse_int(val: Any) -> Optional[int]:
    if val is None or val == "":
        return None
    return int(val)


def _normalize_rounds(raw_rounds: Optional[List[str]]) -> List[str]:
    if not raw_rounds:
        return list(DEFAULT_PLACEMENT_ROUNDS)
    cleaned: List[str] = []
    seen = set()
    for r in raw_rounds:
        name = str(r).strip()
        if name and name.lower() not in seen:
            cleaned.append(name)
            seen.add(name.lower())
    if not cleaned:
        return list(DEFAULT_PLACEMENT_ROUNDS)
    if cleaned[0].lower() != "applied":
        cleaned = ["Applied"] + cleaned
    if cleaned[-1].lower() != "offer":
        cleaned = cleaned + ["Offer"]
    return cleaned


def _serialize_job(job: Dict[str, Any], applicant_count: Optional[int] = None) -> Dict[str, Any]:
    created_at = job.get("created_at")
    out = {
        "id": str(job["_id"]),
        "title": job.get("title", ""),
        "company": job.get("company", ""),
        "location": job.get("location", ""),
        "description": job.get("description", ""),
        "jd_text": job.get("jd_text") or job.get("description", ""),
        "jd_filename": job.get("jd_filename"),
        "jd_content_type": job.get("jd_content_type"),
        "has_jd_file": bool(job.get("has_jd_file") or job.get("jd_file_b64") or job.get("jd_filepath") or job.get("jd_filename")),
        "required_skills": job.get("required_skills", []),
        "preferred_skills": job.get("preferred_skills", []),
        "experience_level": job.get("experience_level", ""),
        "salary_range": job.get("salary_range", ""),
        "deadline": job.get("deadline"),
        "rounds": job.get("rounds") or DEFAULT_PLACEMENT_ROUNDS,
        "eligibility_criteria": job.get("eligibility_criteria") or {},
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
    }
    if applicant_count is not None:
        out["applicant_count"] = applicant_count
    return out


@router.post("/jobs")
async def create_placement_drive(
    request: Request,
    current_user: dict = Depends(require_admin),
):
    """
    Create a new placement drive (accepts JSON or multipart/form-data with optional JD PDF/DOCX).
    Immediately dispatches targeted notifications to eligible students only.
    """
    content_type = request.headers.get("content-type", "")
    extracted_text = ""
    jd_filename = None
    jd_filepath = None
    jd_file_b64 = None
    jd_content_type = None
    jd_warning = None

    if "multipart/form-data" in content_type:
        form = await request.form()
        uploaded = form.get("file")
        if uploaded is not None and isinstance(uploaded, StarletteUploadFile) and uploaded.filename:
            ext = os.path.splitext(uploaded.filename)[1].lower()
            allowed_mimes = {
                "application/pdf",
                "application/msword",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "text/plain",
                "text/markdown",
            }
            if uploaded.content_type not in allowed_mimes and ext not in (".pdf", ".doc", ".docx", ".txt", ".md"):
                raise HTTPException(status_code=400, detail="Unsupported JD file type. Upload PDF, DOCX, DOC, or TXT.")
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            jd_filepath = save_uploaded_file(uploaded, UPLOAD_DIR)
            jd_filename = uploaded.filename
            if ext == ".pdf":
                jd_content_type = "application/pdf"
            elif ext == ".docx":
                jd_content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            elif ext == ".doc":
                jd_content_type = "application/msword"
            elif ext in (".txt", ".md"):
                jd_content_type = "text/plain"
            else:
                jd_content_type = uploaded.content_type or "application/pdf"
            with open(jd_filepath, "rb") as f:
                raw_bytes = f.read()
            if len(raw_bytes) <= 8 * 1024 * 1024:
                jd_file_b64 = base64.b64encode(raw_bytes).decode("ascii")
            try:
                extracted_text = extract_text_from_file(jd_filepath)
            except Exception:
                extracted_text = ""
            if len((extracted_text or "").strip()) < 15:
                jd_warning = (
                    "Uploaded file had little or no selectable text (likely a scanned/image PDF). "
                    "Students can view/download the PDF, and ATS will rely on your Description and Required Skills."
                )

        raw_elig = form.get("eligibility_criteria")
        if raw_elig and isinstance(raw_elig, str):
            try:
                elig_dict = json.loads(raw_elig)
            except Exception:
                elig_dict = {}
        else:
            elig_dict = {
                "min_cgpa": _parse_float(form.get("min_cgpa")),
                "min_tenth_pct": _parse_float(form.get("min_tenth_pct")),
                "min_twelfth_pct": _parse_float(form.get("min_twelfth_pct")),
                "allowed_branches": _parse_list_field(form.get("allowed_branches")) or None,
                "max_backlogs": _parse_int(form.get("max_backlogs")),
            }

        req_skills = _parse_list_field(form.get("required_skills"))
        if not req_skills and extracted_text:
            req_skills = extract_job_requirements(extracted_text).get("required_skills", [])

        description = (form.get("description") or "").strip()
        if not description and extracted_text:
            description = extracted_text[:5000]

        jd_text_val = (form.get("jd_text") or "").strip() or extracted_text or description
        rounds_list = _parse_list_field(form.get("rounds")) or None

        payload = AdminJobCreate(
            title=str(form.get("title") or "").strip(),
            company=str(form.get("company") or "").strip(),
            location=str(form.get("location") or "").strip(),
            description=description,
            jd_text=jd_text_val,
            required_skills=req_skills,
            preferred_skills=_parse_list_field(form.get("preferred_skills")),
            experience_level=str(form.get("experience_level") or "Entry-level").strip(),
            salary_range=str(form.get("salary_range") or "").strip(),
            deadline=(str(form.get("deadline")).strip() if form.get("deadline") else None),
            rounds=rounds_list,
            eligibility_criteria=EligibilityCriteria(**elig_dict),
        )
    else:
        try:
            body = await request.json()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON payload")
        payload = AdminJobCreate(**body)

    if not payload.title or not payload.company:
        raise HTTPException(status_code=422, detail="title and company are required")

    elig_clean = (
        payload.eligibility_criteria.model_dump(exclude_none=True)
        if payload.eligibility_criteria
        else {}
    )
    rounds = _normalize_rounds(payload.rounds)
    final_jd_text = (payload.jd_text or "").strip() or payload.description

    job_doc = {
        "title": payload.title,
        "company": payload.company,
        "location": payload.location,
        "description": payload.description,
        "jd_text": final_jd_text,
        "jd_filename": jd_filename,
        "jd_filepath": jd_filepath,
        "jd_file_b64": jd_file_b64,
        "jd_content_type": jd_content_type,
        "has_jd_file": bool(jd_file_b64 or jd_filepath),
        "required_skills": payload.required_skills,
        "preferred_skills": payload.preferred_skills,
        "experience_level": payload.experience_level,
        "salary_range": payload.salary_range,
        "deadline": payload.deadline,
        "rounds": rounds,
        "eligibility_criteria": elig_clean,
        "created_by": current_user["id"],
        "created_at": datetime.utcnow(),
    }

    db = await get_database()
    result = await db.database.job_profiles.insert_one(job_doc)
    job_doc["_id"] = result.inserted_id

    notified_count = await dispatch_job_notifications(db, job_doc)

    return {
        **_serialize_job(job_doc, applicant_count=0),
        "notified_count": notified_count,
        "eligible_student_count": notified_count,
        "jd_warning": jd_warning,
    }


@router.get("/jobs")
async def list_admin_jobs():
    """List all placement drives with applicant counts."""
    db = await get_database()
    counts: Dict[str, int] = {}
    async for app in db.database.applications.find({}, {"job_id": 1}):
        jid = str(app.get("job_id", ""))
        counts[jid] = counts.get(jid, 0) + 1

    jobs = []
    async for job in db.database.job_profiles.find({}, {"jd_file_b64": 0}).sort("created_at", -1):
        jid = str(job["_id"])
        jobs.append(_serialize_job(job, applicant_count=counts.get(jid, 0)))
    return jobs


@router.patch("/jobs/{job_id}")
async def update_placement_drive(job_id: str, payload: AdminJobUpdate):
    """Update an existing placement drive."""
    db = await get_database()
    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    update_fields = payload.model_dump(exclude_unset=True)
    if "rounds" in update_fields and update_fields["rounds"] is not None:
        update_fields["rounds"] = _normalize_rounds(update_fields["rounds"])
    if "eligibility_criteria" in update_fields and update_fields["eligibility_criteria"] is not None:
        if isinstance(payload.eligibility_criteria, EligibilityCriteria):
            update_fields["eligibility_criteria"] = payload.eligibility_criteria.model_dump(exclude_none=True)

    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    update_fields["updated_at"] = datetime.utcnow()
    result = await db.database.job_profiles.update_one({"_id": oid}, {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Job not found")

    updated = await db.database.job_profiles.find_one({"_id": oid}, {"jd_file_b64": 0})
    applicant_count = await db.database.applications.count_documents({"job_id": job_id})
    return _serialize_job(updated, applicant_count=applicant_count)


@router.delete("/jobs/{job_id}")
async def delete_placement_drive(job_id: str):
    """Delete a placement drive."""
    db = await get_database()
    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    result = await db.database.job_profiles.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Job not found")

    return {"status": "success", "id": job_id}


@router.get("/jobs/{job_id}/applicants")
async def list_job_applicants(job_id: str):
    """List all applicants for a placement drive with academic metrics and scores."""
    db = await get_database()
    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Job not found")

    job = await db.database.job_profiles.find_one({"_id": oid}, {"_id": 1})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    applicants = []
    async for app in db.database.applications.find({"job_id": job_id}).sort("created_at", -1):
        uid = app.get("user_id")
        profile = await db.database.student_profiles.find_one({"user_id": uid})
        user_doc = None
        try:
            user_doc = await db.database.users.find_one({"_id": ObjectId(uid)})
        except Exception:
            pass

        created_at = app.get("created_at")
        updated_at = app.get("updated_at")
        applicants.append({
            "id": str(app["_id"]),
            "job_id": app.get("job_id"),
            "user_id": uid,
            "student_name": (profile or {}).get("full_name") or (user_doc or {}).get("name", "Student"),
            "student_email": (user_doc or {}).get("email", ""),
            "cgpa": (profile or {}).get("cgpa"),
            "tenth_pct": (profile or {}).get("tenth_pct"),
            "twelfth_pct": (profile or {}).get("twelfth_pct"),
            "branch": (profile or {}).get("branch"),
            "active_backlogs": (profile or {}).get("active_backlogs", 0),
            "resume_mode": app.get("resume_mode", "general"),
            "ats_score": app.get("ats_score", 0),
            "match_score": app.get("match_score", 0),
            "matched_skills": app.get("matched_skills", []),
            "missing_skills": app.get("missing_skills", []),
            "tailored_filename": app.get("tailored_filename"),
            "current_round": app.get("current_round"),
            "status": app.get("status", "In Progress"),
            "rounds": app.get("rounds", []),
            "rejected_round": app.get("rejected_round"),
            "feedback": app.get("feedback"),
            "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
            "updated_at": updated_at.isoformat() if hasattr(updated_at, "isoformat") else updated_at,
        })

    return applicants


@router.patch("/applications/{application_id}/stage")
async def update_application_stage(
    application_id: str,
    payload: ApplicationStageUpdate,
):
    """Advance or reject an applicant on their current round and notify the student."""
    db = await get_database()
    try:
        oid = ObjectId(application_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Application not found")

    app = await db.database.applications.find_one({"_id": oid})
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    if app.get("status") in ("Rejected", "Offer"):
        raise HTTPException(status_code=400, detail=f"Application is already finalized ({app.get('status')})")

    rounds = [dict(r) for r in (app.get("rounds") or [])]
    pending_idx = next((i for i, r in enumerate(rounds) if r.get("status") == "pending"), None)
    if pending_idx is None:
        raise HTTPException(status_code=400, detail="No pending round found for this application")

    current_round_name = rounds[pending_idx]["name"]
    company = app.get("company", "Company")
    title = app.get("title", "Role")
    now = datetime.utcnow()

    update_fields: Dict[str, Any] = {"updated_at": now}

    if payload.action == "cleared":
        rounds[pending_idx]["status"] = "cleared"
        next_idx = pending_idx + 1
        if next_idx < len(rounds):
            next_name = rounds[next_idx]["name"]
            if next_name.lower() == "offer" and next_idx == len(rounds) - 1:
                rounds[next_idx]["status"] = "cleared"
                update_fields["current_round"] = "Offer"
                update_fields["status"] = "Offer"
            else:
                rounds[next_idx]["status"] = "pending"
                update_fields["current_round"] = next_name
                update_fields["status"] = "In Progress"
        else:
            update_fields["current_round"] = "Offer"
            update_fields["status"] = "Offer"

        if payload.feedback:
            update_fields["feedback"] = payload.feedback

        notif_title = (
            f"Offer Received: {company} — {title}"
            if update_fields["status"] == "Offer"
            else f"Round Cleared: {company} — {current_round_name}"
        )
        notif_msg = (
            f"Congratulations! You cleared {current_round_name} and received an Offer from {company} for {title}."
            if update_fields["status"] == "Offer"
            else f"You cleared {current_round_name} for {title} at {company}. Next stage: {update_fields['current_round']}."
        )
    else:
        rounds[pending_idx]["status"] = "rejected"
        update_fields["status"] = "Rejected"
        update_fields["rejected_round"] = current_round_name
        if payload.feedback:
            update_fields["feedback"] = payload.feedback

        notif_title = f"Application Update: {company} — {title}"
        notif_msg = f"Your application for {title} at {company} was not shortlisted after {current_round_name}."
        if payload.feedback:
            notif_msg += f" Feedback: {payload.feedback}"

    update_fields["rounds"] = rounds
    await db.database.applications.update_one({"_id": oid}, {"$set": update_fields})

    await create_notification(
        db,
        user_id=app["user_id"],
        notif_type="round_update",
        title=notif_title,
        message=notif_msg,
        metadata={
            "application_id": application_id,
            "job_id": app.get("job_id"),
            "company": company,
            "title": title,
            "action": payload.action,
            "stage": current_round_name,
            "status": update_fields["status"],
        },
    )

    updated = await db.database.applications.find_one({"_id": oid})
    return {
        "id": str(updated["_id"]),
        "job_id": updated.get("job_id"),
        "user_id": updated.get("user_id"),
        "company": company,
        "title": title,
        "current_round": updated.get("current_round"),
        "status": updated.get("status"),
        "rejected_round": updated.get("rejected_round"),
        "feedback": updated.get("feedback"),
        "rounds": updated.get("rounds", []),
    }
