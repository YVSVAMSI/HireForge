from datetime import datetime
from typing import Any, Dict, List, Optional
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.dependencies import get_current_user
from app.models.schemas import DEFAULT_PLACEMENT_ROUNDS
from app.services.ats import compute_ats_score
from app.services.database import get_database
from app.services.eligibility import evaluate_student_eligibility
from app.services.gemini_client import GeminiError, generate_chat_reply
from app.services.recommender import get_recommender
from app.services.semantic_matcher import extract_job_requirements, match_skills_semantic

router = APIRouter()


class ProgressUpdateRequest(BaseModel):
    topic_id: str
    completed: bool = True


class PreparationChatRequest(BaseModel):
    message: str


def _ensure_student(current_user: dict):
    if current_user.get("role") == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts do not have student preparation sessions.")


def _serialize_job_summary(job: Dict[str, Any], elig: Dict[str, Any], already_applied: bool = False) -> Dict[str, Any]:
    return {
        "id": str(job["_id"]),
        "title": job.get("title", ""),
        "company": job.get("company", ""),
        "location": job.get("location", ""),
        "salary_range": job.get("salary_range", ""),
        "deadline": job.get("deadline"),
        "description": job.get("description", ""),
        "jd_text": job.get("jd_text") or job.get("description", ""),
        "jd_filename": job.get("jd_filename"),
        "has_jd_file": bool(job.get("has_jd_file") or job.get("jd_file_b64") or job.get("jd_filepath") or job.get("jd_filename")),
        "required_skills": job.get("required_skills", []),
        "preferred_skills": job.get("preferred_skills", []),
        "rounds": job.get("rounds") or DEFAULT_PLACEMENT_ROUNDS,
        "eligibility_criteria": job.get("eligibility_criteria") or {},
        "eligibility": elig,
        "already_applied": already_applied,
    }


def _build_job_analysis_and_roadmap(
    profile: Optional[Dict[str, Any]],
    job: Dict[str, Any],
    completed_topics: List[str],
) -> Dict[str, Any]:
    resume = (profile or {}).get("resume") or {}
    student_skills = [s["skill"] for s in resume.get("canonical", []) if "skill" in s]
    structured_skills = (resume.get("structured_profile") or {}).get("skills") or []
    all_student_skills = list(dict.fromkeys(student_skills + [s for s in structured_skills if isinstance(s, str)]))

    jd_text = (job.get("jd_text") or job.get("description") or "").strip()
    required_skills = list(job.get("required_skills") or [])
    if not required_skills and jd_text:
        required_skills = extract_job_requirements(jd_text).get("required_skills", [])
    preferred_skills = list(job.get("preferred_skills") or [])

    if required_skills:
        req_match = match_skills_semantic(all_student_skills, required_skills)
    else:
        req_match = {"matched_skills": [], "missing_skills": [], "match_details": [], "semantic_matches": [], "match_score": 0.0}

    pref_match = match_skills_semantic(all_student_skills, preferred_skills) if preferred_skills else {"matched_skills": [], "missing_skills": []}

    ats_eval = compute_ats_score(
        resume.get("raw_text", ""),
        resume.get("canonical", []),
        jd_text=jd_text,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        jd_provided=True,
    )

    matching_skills = req_match["matched_skills"]
    missing_skills = req_match["missing_skills"]
    # Skills partially matched (semantic match 0.55..0.85) or missing preferred skills
    skills_to_improve = [
        m["required"] for m in req_match.get("semantic_matches", []) if m.get("score", 1.0) < 0.85
    ] + [s for s in pref_match["missing_skills"][:4] if s not in missing_skills]

    recommender = get_recommender()
    resources = recommender.recommend_resources_for_skills(missing_skills or required_skills, all_student_skills)

    recommendations = []
    for skill in missing_skills:
        recommendations.append(
            f"Learn {skill} fundamentals and build a small applied project or feature using {skill} to close this required gap for {job.get('company')}."
        )
    for skill in skills_to_improve:
        recommendations.append(
            f"Deepen hands-on experience with {skill} and add measurable impact bullets to your resume."
        )
    for tip in ats_eval.get("suggestions", [])[:3]:
        if tip not in recommendations:
            recommendations.append(tip)

    # Prioritized job-specific roadmap topics
    completed_set = set(completed_topics)
    roadmap_topics = []
    company = job.get("company", "Target Company")
    title = job.get("title", "Target Role")

    for idx, skill in enumerate(missing_skills):
        topic_id = f"critical_{skill.lower().replace(' ', '_')}"
        matched_res = [r for r in resources if any(skill.lower() in rs.lower() for rs in r.get("skills", []))][:2]
        roadmap_topics.append({
            "id": topic_id,
            "priority": "Critical Gap",
            "priority_rank": 1,
            "topic": skill,
            "why_required": f"Explicitly listed as a required skill for {title} at {company}, not yet evidenced in your resume.",
            "concepts": [f"Core syntax & mental model of {skill}", f"Production patterns & debugging in {skill}"],
            "exercises": [f"Build a focused mini-project or module using {skill} and document metrics."],
            "example_questions": [f"Explain a real problem you solved using {skill} and trade-offs you made."],
            "expected_outcome": f"Able to implement and explain {skill} confidently in {company}'s rounds.",
            "resources": matched_res,
            "completed": topic_id in completed_set,
        })

    for skill in skills_to_improve:
        topic_id = f"improve_{skill.lower().replace(' ', '_')}"
        roadmap_topics.append({
            "id": topic_id,
            "priority": "Important Concept",
            "priority_rank": 2,
            "topic": f"Strengthen {skill}",
            "why_required": f"Listed in {company}'s required/preferred stack; needs stronger hands-on evidence.",
            "concepts": [f"Advanced use cases and performance tuning in {skill}"],
            "exercises": [f"Refactor an existing project to incorporate {skill} best practices."],
            "example_questions": [f"What are common bottlenecks when scaling {skill}?"],
            "expected_outcome": f"Demonstrable depth in {skill} aligned with {title}.",
            "resources": [],
            "completed": topic_id in completed_set,
        })

    rounds = job.get("rounds") or DEFAULT_PLACEMENT_ROUNDS
    for r in rounds:
        if r.lower() in ("applied", "offer"):
            continue
        topic_id = f"round_{r.lower().replace(' ', '_')}"
        roadmap_topics.append({
            "id": topic_id,
            "priority": "Round Preparation",
            "priority_rank": 3,
            "topic": f"{r} Readiness",
            "why_required": f"Official selection stage for {company} ({title}).",
            "concepts": [f"Core problem-solving & role fundamentals for {r}"],
            "exercises": [f"Use the AI Mentor below to practice {r} questions tailored to {title}."],
            "example_questions": [f"Ask AI Mentor: 'Give me a practice question for {company}'s {r}'"],
            "expected_outcome": f"Prepared for {r} format and expectations.",
            "resources": [],
            "completed": topic_id in completed_set,
        })

    total_topics = len(roadmap_topics)
    done_topics = sum(1 for t in roadmap_topics if t["completed"])
    completion_pct = round((done_topics / total_topics) * 100, 1) if total_topics else 0.0

    return {
        "has_resume": bool(resume),
        "student_skills": all_student_skills,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "skills_to_improve": skills_to_improve,
        "ats_score": ats_eval.get("score", 0),
        "ats_mode": ats_eval.get("mode"),
        "ats_breakdown": ats_eval.get("breakdown", {}),
        "recommendations": recommendations,
        "resources": resources[:5],
        "roadmap": roadmap_topics,
        "progress": {
            "completed_topics": [t["id"] for t in roadmap_topics if t["completed"]],
            "completed_count": done_topics,
            "total_count": total_topics,
            "completion_pct": completion_pct,
        },
    }


@router.get("/placements/eligible")
async def get_eligible_placements(current_user: dict = Depends(get_current_user)):
    """Return all placement drives posted by admins for which the authenticated student is eligible."""
    _ensure_student(current_user)
    db = await get_database()
    user_id = current_user["id"]

    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    applied_job_ids = set()
    async for app in db.database.applications.find({"user_id": user_id}, {"job_id": 1}):
        applied_job_ids.add(str(app["job_id"]))

    eligible_jobs = []
    async for job in db.database.job_profiles.find({}, {"jd_file_b64": 0}).sort("created_at", -1):
        elig = evaluate_student_eligibility(student_profile, job)
        if elig["eligible"]:
            eligible_jobs.append(_serialize_job_summary(job, elig, str(job["_id"]) in applied_job_ids))

    return eligible_jobs


@router.get("/preparation/{job_id}/context")
async def get_preparation_context(
    job_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Load unified preparation dashboard, skill gaps, persistent roadmap, and chat history for an eligible drive."""
    _ensure_student(current_user)
    db = await get_database()
    user_id = current_user["id"]

    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    job = await db.database.job_profiles.find_one({"_id": oid}, {"jd_file_b64": 0})
    if not job:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    elig = evaluate_student_eligibility(student_profile, job)
    if not elig["eligible"]:
        raise HTTPException(
            status_code=403,
            detail={"message": "You are not eligible for this placement drive.", "reasons": elig["reasons"]},
        )

    progress_doc = await db.database.preparation_progress.find_one({"user_id": user_id, "job_id": job_id})
    completed_topics = (progress_doc or {}).get("completed_topics", [])

    chat_doc = await db.database.preparation_chats.find_one({"user_id": user_id, "job_id": job_id})
    messages = (chat_doc or {}).get("messages", [])

    already_applied = bool(await db.database.applications.find_one({"user_id": user_id, "job_id": job_id}))
    analysis = _build_job_analysis_and_roadmap(student_profile, job, completed_topics)

    return {
        "job": _serialize_job_summary(job, elig, already_applied),
        **analysis,
        "messages": messages,
    }


@router.patch("/preparation/{job_id}/progress")
async def update_preparation_progress(
    job_id: str,
    body: ProgressUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Persist topic completion status for a student's job preparation session."""
    _ensure_student(current_user)
    db = await get_database()
    user_id = current_user["id"]

    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    job = await db.database.job_profiles.find_one({"_id": oid}, {"jd_file_b64": 0})
    if not job:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    elig = evaluate_student_eligibility(student_profile, job)
    if not elig["eligible"]:
        raise HTTPException(status_code=403, detail="You are not eligible for this placement drive.")

    progress_doc = await db.database.preparation_progress.find_one({"user_id": user_id, "job_id": job_id})
    completed_topics = list((progress_doc or {}).get("completed_topics", []))

    if body.completed and body.topic_id not in completed_topics:
        completed_topics.append(body.topic_id)
    elif not body.completed and body.topic_id in completed_topics:
        completed_topics = [t for t in completed_topics if t != body.topic_id]

    now = datetime.utcnow()
    await db.database.preparation_progress.update_one(
        {"user_id": user_id, "job_id": job_id},
        {
            "$set": {"completed_topics": completed_topics, "updated_at": now},
            "$setOnInsert": {"user_id": user_id, "job_id": job_id, "created_at": now},
        },
        upsert=True,
    )

    analysis = _build_job_analysis_and_roadmap(student_profile, job, completed_topics)
    return {"progress": analysis["progress"], "roadmap": analysis["roadmap"]}


@router.post("/preparation/{job_id}/chat")
async def preparation_chat(
    job_id: str,
    body: PreparationChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """Send a message to the real Gemini AI Preparation Mentor scoped to this student and placement drive."""
    _ensure_student(current_user)
    user_message = (body.message or "").strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    db = await get_database()
    user_id = current_user["id"]

    try:
        oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    job = await db.database.job_profiles.find_one({"_id": oid}, {"jd_file_b64": 0})
    if not job:
        raise HTTPException(status_code=404, detail="Placement drive not found")

    student_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    elig = evaluate_student_eligibility(student_profile, job)
    if not elig["eligible"]:
        raise HTTPException(status_code=403, detail="You are not eligible for this placement drive.")

    progress_doc = await db.database.preparation_progress.find_one({"user_id": user_id, "job_id": job_id})
    completed_topics = (progress_doc or {}).get("completed_topics", [])
    analysis = _build_job_analysis_and_roadmap(student_profile, job, completed_topics)

    resume = (student_profile or {}).get("resume") or {}
    resume_excerpt = (resume.get("raw_text") or "")[:2000]
    jd_excerpt = (job.get("jd_text") or job.get("description") or "")[:2500]

    system_instruction = (
        f"You are HireForge's AI Preparation Mentor helping {current_user.get('name', 'a student')} prepare for "
        f"the placement drive: {job.get('title')} at {job.get('company')}.\n\n"
        f"STUDENT PROFILE:\n"
        f"- Branch: {(student_profile or {}).get('branch') or 'N/A'}, CGPA: {(student_profile or {}).get('cgpa') or 'N/A'}\n"
        f"- Student Skills: {', '.join(analysis['student_skills']) or 'Not extracted yet'}\n"
        f"- Resume Excerpt:\n{resume_excerpt or 'No resume uploaded yet.'}\n\n"
        f"TARGET JOB DETAILS:\n"
        f"- Role: {job.get('title')} at {job.get('company')}\n"
        f"- Required Skills: {', '.join(analysis['required_skills']) or 'Not specified'}\n"
        f"- Preferred Skills: {', '.join(analysis['preferred_skills']) or 'None'}\n"
        f"- Selection Rounds: {' -> '.join(job.get('rounds') or DEFAULT_PLACEMENT_ROUNDS)}\n"
        f"- Job Description:\n{jd_excerpt or 'No detailed description provided.'}\n\n"
        f"SKILL GAP ANALYSIS:\n"
        f"- Matching Skills: {', '.join(analysis['matching_skills']) or 'None'}\n"
        f"- Missing Skills (Critical Gaps): {', '.join(analysis['missing_skills']) or 'None'}\n"
        f"- Roadmap Completion: {analysis['progress']['completed_count']}/{analysis['progress']['total_count']} topics\n\n"
        "INSTRUCTIONS:\n"
        "1. Answer clearly, accurately, and practically with concrete code, SQL, or architectural examples when relevant.\n"
        "2. Tailor advice to the student's actual resume skills and missing gaps for this specific role.\n"
        "3. Never fabricate company-specific interview questions or job requirements not present above; clearly distinguish verified JD facts from general technical prep.\n"
        "4. For coding practice, offer helpful hints or structured walkthroughs, and review code the student shares."
    )

    chat_doc = await db.database.preparation_chats.find_one({"user_id": user_id, "job_id": job_id})
    history = (chat_doc or {}).get("messages", [])
    recent_history = history[-12:]

    gemini_messages = [
        {"role": m.get("role", "user"), "content": m.get("content", "")}
        for m in recent_history
        if m.get("content")
    ]
    gemini_messages.append({"role": "user", "content": user_message})

    try:
        reply_text = generate_chat_reply(
            messages=gemini_messages,
            system_instruction=system_instruction,
        )
    except GeminiError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)

    now = datetime.utcnow().isoformat()
    new_entries = [
        {"role": "user", "content": user_message, "timestamp": now},
        {"role": "assistant", "content": reply_text, "timestamp": now},
    ]
    updated_messages = history + new_entries

    await db.database.preparation_chats.update_one(
        {"user_id": user_id, "job_id": job_id},
        {
            "$set": {"messages": updated_messages[-50:], "updated_at": datetime.utcnow()},
            "$setOnInsert": {"user_id": user_id, "job_id": job_id, "created_at": datetime.utcnow()},
        },
        upsert=True,
    )

    return {"reply": reply_text, "messages": updated_messages[-50:]}


@router.delete("/preparation/{job_id}/chat")
async def clear_preparation_chat(
    job_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Clear conversation history for this student and placement drive."""
    _ensure_student(current_user)
    db = await get_database()
    await db.database.preparation_chats.delete_one({"user_id": current_user["id"], "job_id": job_id})
    return {"status": "cleared"}
