from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.services.database import get_database
from app.services.github_service import analyze_github_profile
from app.services.career_readiness import compute_from_student
from app.dependencies import get_current_user
from bson import ObjectId

router = APIRouter()

class GitHubConnectRequest(BaseModel):
    username: str

@router.post("/github/analyze")
async def analyze_github(
    body: GitHubConnectRequest,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    resume_skills = [s["skill"] for s in resume.get("canonical", [])]
    analysis = await analyze_github_profile(body.username, resume_skills)
    
    if "error" in analysis and analysis.get("portfolio_score", 0) == 0:
        raise HTTPException(status_code=400, detail=analysis["error"])

    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"github_url": f"https://github.com/{body.username}", "resume.github_analysis": analysis}}
    )
    
    # Reload and recompute readiness
    updated_profile = await db.database.student_profiles.find_one({"user_id": user_id})
    readiness = compute_from_student(updated_profile["resume"])
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"resume.career_readiness": readiness}}
    )

    return {"github_analysis": analysis, "career_readiness": readiness}


@router.get("/github/auto-detect")
async def auto_detect_github(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    user_id = current_user["id"]
    profile = await db.database.student_profiles.find_one({"user_id": user_id})
    if not profile or "resume" not in profile:
        raise HTTPException(status_code=404, detail="Resume profile not found")

    resume = profile["resume"]
    username = None
    sp = resume.get("structured_profile", {})
    
    # Look for username in links
    links = sp.get("links", {})
    if isinstance(links, dict):
        username = links.get("github_username")
    
    if not username and profile.get("github_url"):
        username = profile.get("github_url").split("/")[-1]
        
    if not username:
        return {"detected": False, "message": "No GitHub username found in resume or profile"}

    resume_skills = [s["skill"] for s in resume.get("canonical", [])]
    analysis = await analyze_github_profile(username, resume_skills)
    
    await db.database.student_profiles.update_one(
        {"user_id": user_id},
        {"$set": {"resume.github_analysis": analysis}}
    )
    return {"detected": True, "username": username, "github_analysis": analysis}

