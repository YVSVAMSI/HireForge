from typing import Dict, Any, Optional


def compute_career_readiness(
    ats_score: float = 0,
    interview_score: float = 0,
    learning_progress: float = 0,
    github_score: float = 0,
    job_match_avg: float = 0,
    project_quality: float = 0,
) -> Dict[str, Any]:
    weights = {
        "ats": 0.20,
        "interview": 0.20,
        "learning": 0.15,
        "github": 0.15,
        "job_match": 0.15,
        "projects": 0.15,
    }
    components = {
        "ats_score": min(100, ats_score),
        "interview_readiness": min(100, interview_score),
        "learning_progress": min(100, learning_progress),
        "github_activity": min(100, github_score),
        "job_match_avg": min(100, job_match_avg),
        "project_quality": min(100, project_quality),
    }
    overall = (
        components["ats_score"] * weights["ats"]
        + components["interview_readiness"] * weights["interview"]
        + components["learning_progress"] * weights["learning"]
        + components["github_activity"] * weights["github"]
        + components["job_match_avg"] * weights["job_match"]
        + components["project_quality"] * weights["projects"]
    )
    overall = round(min(100, overall), 1)
    if overall >= 80:
        level = "Placement Ready"
    elif overall >= 60:
        level = "Almost Ready"
    elif overall >= 40:
        level = "Developing"
    else:
        level = "Needs Focus"
    return {
        "career_readiness_score": overall,
        "level": level,
        "components": components,
        "weights": weights,
    }


def compute_from_student(student: Dict[str, Any]) -> Dict[str, Any]:
    latest = (student.get("resumes") or [])[-1] if student.get("resumes") else {}
    structured = latest.get("structured_profile") or student.get("structured_profile") or {}
    ats = latest.get("ats", {}).get("score", 0) if latest else 0
    interview_stats = student.get("interview_stats") or {}
    interview = interview_stats.get("average_score", 0)
    
    learning_progress = student.get("learning_progress") or {}
    learning = learning_progress.get("completion_pct", 0)
    
    github_analysis = student.get("github_analysis") or {}
    github = github_analysis.get("portfolio_score", 0)
    
    job_analyses = student.get("job_analyses") or []
    job_match_avg = 0
    if job_analyses:
        job_match_avg = sum(a.get("match_score", 0) for a in job_analyses) / len(job_analyses)
    projects = structured.get("projects") or []
    project_quality = min(100, len(projects) * 15 + sum(len(p.get("technologies", [])) * 5 for p in projects))
    return compute_career_readiness(
        ats_score=ats,
        interview_score=interview,
        learning_progress=learning,
        github_score=github,
        job_match_avg=job_match_avg,
        project_quality=project_quality,
    )
