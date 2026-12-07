import re
from typing import Dict, List, Any

_TECH_REGEX = re.compile(
    r"\b(Python|Java|C\+\+|C|React(?:\.js)?|Node\.?js|Express(?:\.js)?|AWS|Docker|"
    r"SQL|MySQL|PostgreSQL|MongoDB|Redis|TensorFlow|PyTorch|FastAPI|Django|Flask|"
    r"Kubernetes|TypeScript|JavaScript|HTML5?|CSS3?|Tailwind(?:\s+CSS)?|Bootstrap|"
    r"Git|GitHub|JWT|Mapbox|WebSockets|REST\s*APIs?|Linux|Terraform)\b",
    re.IGNORECASE,
)

_SECTION_STOP_RE = re.compile(
    r"^(?:Technical\s+Skills(?:\s+And\s+Interests)?|Skills|Education|Academic\s+Details|"
    r"Experience|Work\s+Experience|Internships?|Achievements?|Awards?|Certificates?|"
    r"Certifications?|Publications?|Summary|Objective|Coursework)\b",
    re.IGNORECASE,
)


def extract_education(text: str) -> List[Dict[str, str]]:
    education: List[Dict[str, str]] = []
    seen = set()

    # 1. Case-sensitive patterns for short abbreviations (B.E / M.E) and standard degree tokens
    degree_patterns = [
        re.compile(r"\b(?:B\.E\.?|M\.E\.?|B\.Tech|M\.Tech|B\.Sc|M\.Sc|B\.Com|M\.Com|MBA|BCA|MCA|Ph\.?D)\b[^;\n]{0,90}"),
        re.compile(
            r"\b(?:Bachelor|Master|Doctor)\s+(?:of|in)\s+(?:Technology|Engineering|Science|Arts|Commerce|Computer\s+Applications|Business\s+Administration)[^;\n]{0,70}",
            re.IGNORECASE,
        ),
        re.compile(r"\b(?:B\.?Tech|M\.?Tech|B\.?Sc|M\.?Sc|MBA|BCA|MCA|Ph\.?D)\b[^;\n]{0,90}", re.IGNORECASE),
    ]

    for pattern in degree_patterns:
        for match in pattern.finditer(text):
            entry = re.sub(r"\s+", " ", match.group(0)).strip(" .,-•")
            if len(entry) > 5 and entry.lower() not in seen:
                seen.add(entry.lower())
                education.append({"text": entry, "type": "degree"})

    # 2. Also inspect lines directly under an explicit "Education" heading
    lines = [ln.strip() for ln in text.splitlines()]
    in_edu = False
    for ln in lines:
        if not ln:
            continue
        if re.match(r"^(?:Education|Academic\s+Background|Academic\s+Qualifications)\s*:?$", ln, re.IGNORECASE):
            in_edu = True
            continue
        if in_edu:
            if _SECTION_STOP_RE.match(ln) and not re.match(r"^Education\b", ln, re.IGNORECASE):
                break
            clean = ln.lstrip("•-– ").strip()
            if (
                len(clean) > 8
                and not clean.lower().startswith("relevant coursework")
                and any(k in clean.lower() for k in ("university", "college", "institute", "school", "cgpa", "gpa", "b.e", "b.tech", "m.tech", "bachelor", "master"))
                and clean.lower() not in seen
            ):
                seen.add(clean.lower())
                education.append({"text": clean, "type": "education"})

    return education[:5]


def extract_internships(text: str) -> List[Dict[str, str]]:
    internships: List[Dict[str, str]] = []
    seen = set()

    # Check explicit Experience / Internships section first
    lines = [ln.strip() for ln in text.splitlines()]
    in_exp = False
    for ln in lines:
        if not ln:
            continue
        if re.match(r"^(?:Work\s+Experience|Professional\s+Experience|Experience|Internships?)\s*:?$", ln, re.IGNORECASE):
            in_exp = True
            continue
        if in_exp:
            if _SECTION_STOP_RE.match(ln) and not re.match(r"^(?:Work\s+Experience|Professional\s+Experience|Experience|Internships?)\b", ln, re.IGNORECASE):
                break
            clean = ln.lstrip("•-– ").strip()
            if len(clean) > 10 and clean.lower() not in seen:
                seen.add(clean.lower())
                internships.append({"text": clean})

    # Fallback keyword match for inline internship mentions
    if not internships:
        pattern = r"\b(?:intern(?:ship)?|trainee)\b[^.;\n]{5,120}"
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entry = match.group(0).strip()
            if entry.lower() not in seen:
                seen.add(entry.lower())
                internships.append({"text": entry})

    return internships[:5]


def extract_certifications(text: str) -> List[str]:
    certs = []
    patterns = [
        r"(?:certified|certification|certificate)\s+(?:in|for)?\s*[^.\n]{5,80}",
        r"(?:AWS|Azure|GCP|Google Cloud|Oracle|Cisco|CompTIA|PMP|Scrum|NPTEL)[^.\n]{0,60}(?:certified|certification|certificate)?",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            cert = match.group(0).strip()
            if cert not in certs:
                certs.append(cert)
    return certs[:8]


def extract_achievements(text: str) -> List[str]:
    achievements = []
    pattern = r"(?:achieved|awarded|won|ranked|published|presented|recognized|solved\s+\d+)[^.;\n]{6,120}"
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
    """
    Extract project entries cleanly:
    1. Locate an explicit Projects section heading and parse bulleted/titled projects inside it
       (never treating the candidate's name header or section heading as a project).
    2. Fall back to action-verb sentence extraction only if no Projects section heading exists.
    """
    projects: List[Dict[str, Any]] = []
    lines = [ln.rstrip() for ln in text.splitlines()]

    proj_heading_re = re.compile(
        r"^(?:Personal\s+|Academic\s+|Key\s+|Selected\s+|Engineering\s+|Major\s+)?Projects?\s*:?$",
        re.IGNORECASE,
    )

    in_projects = False
    current: Dict[str, Any] = {}
    raw_blocks: List[List[str]] = []
    active_block: List[str] = []

    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            continue
        if proj_heading_re.match(stripped):
            in_projects = True
            continue
        if in_projects:
            if _SECTION_STOP_RE.match(stripped) and not proj_heading_re.match(stripped):
                break
            # Primary bullet (•) or numbered item starts a new project; sub-bullet (- / –) continues current
            is_top_bullet = bool(re.match(r"^(?:•|\*|\d+[.)])\s+", stripped))
            is_sub_bullet = bool(re.match(r"^(?:[-–—])\s+", stripped))

            if is_top_bullet:
                if active_block:
                    raw_blocks.append(active_block)
                active_block = [re.sub(r"^(?:•|\*|\d+[.)])\s+", "", stripped)]
            elif active_block:
                active_block.append(re.sub(r"^(?:[-–—])\s+", "", stripped) if is_sub_bullet else stripped)
            else:
                # First non-bullet line inside Projects section
                active_block = [stripped]

    if active_block:
        raw_blocks.append(active_block)

    for block in raw_blocks[:6]:
        full_block = "\n".join(block)
        raw_title = re.sub(r"\s*\[(?:GitHub|Live|Link|Demo)\]\s*", "", block[0], flags=re.IGNORECASE).strip()
        if not raw_title or proj_heading_re.match(raw_title):
            continue
        techs = list(dict.fromkeys(m.group(1) for m in _TECH_REGEX.finditer(full_block)))
        projects.append({
            "title": raw_title[:90],
            "technologies": techs,
            "description": full_block[:300],
        })

    if not projects:
        for match in re.finditer(
            r"(?:developed|built|created|designed|implemented)\s+([^.;\n]{15,100})",
            text,
            re.IGNORECASE,
        ):
            start = max(0, match.start() - 20)
            end = min(len(text), match.end() + 120)
            window = text[start:end]
            techs = list(dict.fromkeys(m.group(1) for m in _TECH_REGEX.finditer(window)))
            projects.append({
                "title": match.group(1).strip(),
                "technologies": techs,
                "description": match.group(0).strip(),
            })

    return projects[:6]


def build_structured_profile(text: str, extracted_skills: List[Dict], canonical: List[Dict]) -> Dict[str, Any]:
    links = extract_links(text)
    dedup_canonical = list(dict.fromkeys(c["skill"] for c in canonical if "skill" in c))
    return {
        "education": extract_education(text),
        "internships": extract_internships(text),
        "experience": extract_internships(text),
        "certifications": extract_certifications(text),
        "achievements": extract_achievements(text),
        "projects": extract_projects_detailed(text),
        "links": links,
        "career_goals": extract_career_goals(text),
        "technical_skills": [s["text"] for s in extracted_skills if s.get("category") == "TECHNICAL"],
        "soft_skills": [s["text"] for s in extracted_skills if s.get("category") == "SOFT"],
        "canonical_skills": dedup_canonical,
        "github_username": links.get("github_username"),
        "linkedin_url": links.get("linkedin"),
    }
