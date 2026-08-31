import re
from typing import Dict, List, Any


def extract_education(text: str) -> List[Dict[str, str]]:
    education = []
    patterns = [
        r"(?:B\.?Tech|M\.?Tech|B\.?E|M\.?E|B\.?Sc|M\.?Sc|MBA|BCA|MCA|Ph\.?D)[^.;\n]*(?:\d{4})?",
        r"(?:Bachelor|Master|Doctor)[^.;\n]*(?:\d{4})?",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entry = match.group(0).strip()
            if len(entry) > 5 and entry not in [e.get("text", "") for e in education]:
                education.append({"text": entry, "type": "degree"})
    return education[:5]


def extract_internships(text: str) -> List[Dict[str, str]]:
    internships = []
    pattern = r"(?:intern(?:ship)?|trainee)[^.;\n]{10,120}"
    for match in re.finditer(pattern, text, re.IGNORECASE):
        internships.append({"text": match.group(0).strip()})
    return internships[:5]


def extract_certifications(text: str) -> List[str]:
    certs = []
    patterns = [
        r"(?:certified|certification|certificate)\s+(?:in|for)?\s*[^.\n]{5,80}",
        r"(?:AWS|Azure|GCP|Google Cloud|Oracle|Cisco|CompTIA|PMP|Scrum)[^.\n]{0,60}(?:certified|certification|certificate)?",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            cert = match.group(0).strip()
            if cert not in certs:
                certs.append(cert)
    return certs[:8]


def extract_achievements(text: str) -> List[str]:
    achievements = []
    pattern = r"(?:achieved|awarded|won|ranked|published|presented|recognized)[^.;\n]{10,120}"
    for match in re.finditer(pattern, text, re.IGNORECASE):
        achievements.append(match.group(0).strip())
    return achievements[:6]


def extract_links(text: str) -> Dict[str, str]:
    links = {}
    github = re.search(r"(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_-]+)", text, re.IGNORECASE)
    linkedin = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/([A-Za-z0-9_-]+)", text, re.IGNORECASE)
    if github:
        links["github"] = f"https://github.com/{github.group(1)}"
        links["github_username"] = github.group(1)
    if linkedin:
        links["linkedin"] = f"https://linkedin.com/in/{linkedin.group(1)}"
    return links


def extract_career_goals(text: str) -> List[str]:
    goals = []
    patterns = [
        r"(?:objective|career goal|aspir(?:e|ing)|seeking|looking for)[^.;\n]{10,120}",
        r"(?:software engineer|data scientist|devops|full.?stack|backend|frontend|ml engineer|cloud engineer)[^.;\n]{0,60}",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            goal = match.group(0).strip()
            if goal not in goals:
                goals.append(goal)
    return goals[:4]


def extract_projects_detailed(text: str) -> List[Dict[str, Any]]:
    projects = []
    sections = re.split(r"\n(?=[A-Z][^\n]{0,30}(?:project|portfolio))", text, flags=re.IGNORECASE)
    for section in sections[:3]:
        title_match = re.search(r"^([^\n]{5,60})", section.strip())
        techs = re.findall(
            r"\b(Python|Java|React|Node\.?js|AWS|Docker|SQL|MongoDB|TensorFlow|FastAPI|Django|Flask|Kubernetes|TypeScript|JavaScript)\b",
            section,
            re.IGNORECASE,
        )
        if title_match:
            projects.append({
                "title": title_match.group(1).strip(),
                "technologies": list({t.title() for t in techs}),
                "description": section[:300].strip(),
            })
    if not projects:
        for match in re.finditer(
            r"(?:developed|built|created|designed|implemented)\s+([^.;\n]{15,100})",
            text,
            re.IGNORECASE,
        ):
            projects.append({"title": match.group(1).strip(), "technologies": [], "description": match.group(0).strip()})
    return projects[:6]


def build_structured_profile(text: str, extracted_skills: List[Dict], canonical: List[Dict]) -> Dict[str, Any]:
    links = extract_links(text)
    return {
        "education": extract_education(text),
        "internships": extract_internships(text),
        "certifications": extract_certifications(text),
        "achievements": extract_achievements(text),
        "projects": extract_projects_detailed(text),
        "links": links,
        "career_goals": extract_career_goals(text),
        "technical_skills": [s["text"] for s in extracted_skills if s.get("category") == "TECHNICAL"],
        "soft_skills": [s["text"] for s in extracted_skills if s.get("category") == "SOFT"],
        "canonical_skills": [c["skill"] for c in canonical],
        "github_username": links.get("github_username"),
        "linkedin_url": links.get("linkedin"),
    }
