from typing import Dict, List
from app.services.gemini_client import rewrite_resume_section


def optimize_resume_sections(raw_text: str, structured_profile: Dict, target_role: str = "") -> Dict:
    sections = _split_sections(raw_text)
    optimized = []
    for section in sections:
        if len(section.get("content", "")) < 30:
            continue
        improved = rewrite_resume_section(section["content"], target_role)
        optimized.append({
            "section": section["title"],
            "original": section["content"][:500],
            "optimized": improved,
            "improvements": _detect_improvements(section["content"], improved),
        })
    return {
        "target_role": target_role,
        "sections": optimized[:5],
        "tips": [
            "Start bullet points with strong action verbs (Developed, Implemented, Led)",
            "Quantify achievements with numbers and percentages",
            "Tailor skills section to match target job description",
            "Keep formatting ATS-friendly (no tables or graphics)",
        ],
    }


def _split_sections(text: str) -> List[Dict]:
    import re
    headers = re.split(r"\n(?=(?:EXPERIENCE|EDUCATION|SKILLS|PROJECTS|SUMMARY|OBJECTIVE|CERTIFICATIONS)[:\s])", text, flags=re.IGNORECASE)
    sections = []
    for block in headers:
        lines = block.strip().split("\n", 1)
        title = lines[0][:50] if lines else "Section"
        content = lines[1] if len(lines) > 1 else block
        sections.append({"title": title.strip(), "content": content.strip()})
    if not sections:
        sections = [{"title": "Experience", "content": text[:800]}]
    return sections


def _detect_improvements(original: str, improved: str) -> List[str]:
    improvements = []
    action_verbs = ["developed", "implemented", "led", "designed", "achieved", "optimized"]
    if any(v in improved.lower() for v in action_verbs) and not any(v in original.lower() for v in action_verbs):
        improvements.append("Added action verbs")
    import re
    if len(re.findall(r"\d+", improved)) > len(re.findall(r"\d+", original)):
        improvements.append("Added quantified metrics")
    if len(improved) > len(original) * 0.9:
        improvements.append("Enhanced detail and clarity")
    return improvements or ["Improved professional tone"]
