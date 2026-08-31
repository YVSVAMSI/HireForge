import httpx
from typing import Dict, List, Optional
from app.config import GITHUB_TOKEN


async def analyze_github_profile(username: str, resume_skills: List[str] = None) -> Dict:
    if not username:
        return {"error": "No GitHub username provided", "portfolio_score": 0}
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    base = "https://api.github.com"
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            user_resp = await client.get(f"{base}/users/{username}", headers=headers)
            if user_resp.status_code != 200:
                return {"error": f"GitHub user not found: {username}", "portfolio_score": 0}
            user = user_resp.json()
            repos_resp = await client.get(
                f"{base}/users/{username}/repos?sort=updated&per_page=10",
                headers=headers,
            )
            repos = repos_resp.json() if repos_resp.status_code == 200 else []
        except Exception as e:
            return {"error": str(e), "portfolio_score": 0}

    languages: Dict[str, int] = {}
    repo_details = []
    readme_scores = []
    for repo in repos[:10]:
        lang = repo.get("language") or "Unknown"
        languages[lang] = languages.get(lang, 0) + 1
        has_readme = bool(repo.get("description")) or repo.get("size", 0) > 10
        readme_scores.append(1 if has_readme else 0)
        repo_details.append({
            "name": repo.get("name"),
            "language": lang,
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "description": repo.get("description") or "",
            "url": repo.get("html_url"),
            "updated_at": repo.get("updated_at"),
        })

    github_skills = list(languages.keys())
    resume_skills = resume_skills or []
    matched = [s for s in resume_skills if any(s.lower() in g.lower() or g.lower() in s.lower() for g in github_skills)]
    missing_on_github = [s for s in resume_skills if s not in matched][:5]
    missing_on_resume = [g for g in github_skills if g != "Unknown" and not any(g.lower() in s.lower() for s in resume_skills)][:5]

    repo_count = user.get("public_repos", 0)
    followers = user.get("followers", 0)
    readme_quality = (sum(readme_scores) / max(len(readme_scores), 1)) * 100
    activity_score = min(100, repo_count * 8 + followers * 2)
    consistency = min(100, len(languages) * 15)
    portfolio_score = round((activity_score * 0.4 + readme_quality * 0.3 + consistency * 0.3), 1)

    suggestions = []
    if repo_count < 3:
        suggestions.append("Add more public repositories to showcase your skills")
    if readme_quality < 70:
        suggestions.append("Improve README files with project descriptions, setup instructions, and screenshots")
    if missing_on_github:
        suggestions.append(f"Build projects demonstrating: {', '.join(missing_on_github[:3])}")
    if missing_on_resume:
        suggestions.append(f"Add these GitHub technologies to your resume: {', '.join(missing_on_resume[:3])}")

    return {
        "username": username,
        "profile_url": user.get("html_url"),
        "bio": user.get("bio"),
        "public_repos": repo_count,
        "followers": followers,
        "languages": languages,
        "repositories": repo_details,
        "github_skills": github_skills,
        "resume_github_match": matched,
        "missing_on_github": missing_on_github,
        "missing_on_resume": missing_on_resume,
        "readme_quality_score": round(readme_quality, 1),
        "portfolio_score": portfolio_score,
        "suggestions": suggestions,
    }
