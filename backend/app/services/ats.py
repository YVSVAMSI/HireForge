from typing import List, Dict, Optional
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.semantic_matcher import semantic_similarity, extract_job_requirements


class AdvancedATSAnalyzer:
    def __init__(self):
        # Google XYZ & high-signal engineering/leadership action verbs
        self.ats_keywords = {
            "action_verbs": [
                "developed", "implemented", "designed", "created", "built", "managed",
                "led", "coordinated", "optimized", "improved", "increased", "reduced",
                "analyzed", "researched", "collaborated", "mentored", "trained",
                "architected", "engineered", "launched", "scaled", "automated",
                "delivered", "migrated", "streamlined", "accelerated", "spearheaded",
            ],
            "quantifiers": [
                "increased", "decreased", "improved", "reduced", "achieved", "delivered",
                "managed", "led", "coordinated", "optimized", "streamlined", "scaled",
                "accelerated", "cut", "saved", "boosted",
            ],
            "technical_indicators": [
                "api", "database", "algorithm", "framework", "library", "tool",
                "platform", "system", "application", "software", "programming",
                "architecture", "microservice", "distributed", "pipeline", "cloud",
            ],
        }

        self.expected_sections = [
            "experience", "education", "skills", "projects", "achievements",
            "certifications", "publications", "awards",
        ]

    def analyze_keyword_density(self, text: str) -> Dict:
        """Analyze keyword density and distribution."""
        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)

        action_verb_count = sum(
            1 for verb in self.ats_keywords["action_verbs"] if re.search(r"\b" + verb + r"\b", text_lower)
        )
        quantifier_count = sum(
            1 for quant in self.ats_keywords["quantifiers"] if re.search(r"\b" + quant + r"\b", text_lower)
        )
        tech_count = sum(
            1 for tech in self.ats_keywords["technical_indicators"] if re.search(r"\b" + tech + r"\b", text_lower)
        )

        action_density = (action_verb_count / word_count * 100) if word_count > 0 else 0
        quantifier_density = (quantifier_count / word_count * 100) if word_count > 0 else 0
        tech_density = (tech_count / word_count * 100) if word_count > 0 else 0

        return {
            "action_verbs": action_verb_count,
            "quantifiers": quantifier_count,
            "technical_indicators": tech_count,
            "action_density": round(action_density, 2),
            "quantifier_density": round(quantifier_density, 2),
            "tech_density": round(tech_density, 2),
        }

    def analyze_sections(self, text: str) -> Dict:
        """Analyze resume sections and parseable contact metadata."""
        text_lower = text.lower()
        section_headers = [
            r"(?:work\s+)?experience", r"education", r"skills?", r"projects?",
            r"achievements?", r"certifications?", r"publications?", r"awards?",
            r"summary", r"objective", r"profile",
        ]

        found_sections = []
        for pattern in section_headers:
            if re.search(pattern, text_lower):
                found_sections.append(pattern.replace(r"(?:work\s+)?", "").replace(r"\s+", " "))

        has_email = bool(re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text))
        has_phone = bool(re.search(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", text))
        has_linkedin = "linkedin" in text_lower
        has_github = "github" in text_lower

        return {
            "sections_found": found_sections,
            "section_count": len(found_sections),
            "has_email": has_email,
            "has_phone": has_phone,
            "has_linkedin": has_linkedin,
            "has_github": has_github,
        }

    def analyze_metrics_and_achievements(self, text: str) -> Dict:
        """
        Google XYZ Impact detector:
        Looks for quantified metrics paired with action verbs ('Accomplished X as measured by Y, by doing Z'),
        while filtering out calendar years (1990-2039) and phone numbers.
        """
        cleaned = re.sub(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", " ", text)
        cleaned = re.sub(r"\b(?:19\d{2}|20[0-3]\d)\b", " ", cleaned)

        metric_pattern = re.compile(
            r"(?:\$\s?\d+(?:[.,]\d+)?[kmbKMB]?|\b\d+(?:\.\d+)?\s*(?:%|x|X|ms|s|sec|hrs|hours|days|k|K|M|B|GB|TB|MB|users|requests|rps|qps|clients|engineers|teams)\b|\bby\s+\d+(?:\.\d+)?%?)",
            re.IGNORECASE,
        )
        action_pattern = re.compile(
            r"\b(" + "|".join(self.ats_keywords["action_verbs"]) + r")\b",
            re.IGNORECASE,
        )

        lines = [ln.strip() for ln in re.split(r"[\n•]+", cleaned) if ln.strip()]
        xyz_bullets = 0
        for ln in lines:
            if action_pattern.search(ln) and metric_pattern.search(ln):
                xyz_bullets += 1

        all_metrics = metric_pattern.findall(cleaned)
        percentages = re.findall(r"\b\d+(?:\.\d+)?%", cleaned)

        return {
            "total_numbers": len(all_metrics),
            "percentages": len(percentages),
            "achievement_indicators": xyz_bullets,
            "xyz_bullets": xyz_bullets,
            "has_metrics": len(all_metrics) > 0 or xyz_bullets > 0,
        }

    def analyze_skills_presentation(self, canonical_mapped: List[dict]) -> Dict:
        """Analyze skill diversity and extraction confidence."""
        if not canonical_mapped:
            return {"skill_count": 0, "unique_skills": 0, "skill_diversity": 0, "confidence_avg": 0, "technical_skills": 0}

        skills = [item["skill"] for item in canonical_mapped]
        confidences = [item.get("score", 0.5) for item in canonical_mapped]
        technical_skills = [
            s for s in skills
            if s in ["Python", "Java", "C++", "JavaScript", "React", "Node.js", "SQL", "AWS", "Docker", "Kubernetes", "TypeScript"]
        ]

        return {
            "skill_count": len(skills),
            "unique_skills": len(set(skills)),
            "confidence_avg": round(sum(confidences) / len(confidences), 2),
            "technical_skills": len(technical_skills),
            "skill_diversity": len(set(skills)) / len(skills) if skills else 0,
        }


def _match_skill_list(student_skills: List[str], raw_text_lower: str, target_skills: List[str], threshold: float = 0.55):
    matched = []
    missing = []
    for req in target_skills:
        req_clean = str(req).strip()
        if not req_clean:
            continue
        if re.search(r"(?<!\w)" + re.escape(req_clean.lower()) + r"(?!\w)", raw_text_lower):
            matched.append(req_clean)
            continue
        best = 0.0
        for stu in student_skills:
            score = semantic_similarity(req_clean, stu)
            if score > best:
                best = score
        if best >= threshold:
            matched.append(req_clean)
        else:
            missing.append(req_clean)
    return matched, missing


def _compute_jd_tfidf_similarity(raw_text: str, jd_text: str) -> float:
    if not raw_text.strip() or not jd_text.strip():
        return 0.0
    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=3000)
        mat = vec.fit_transform([raw_text, jd_text])
        sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
        return max(0.0, min(1.0, sim))
    except Exception:
        words_a = set(re.findall(r"\b[a-zA-Z]{3,}\b", raw_text.lower()))
        words_b = set(re.findall(r"\b[a-zA-Z]{3,}\b", jd_text.lower()))
        if not words_b:
            return 0.0
        return len(words_a & words_b) / len(words_b)


def compute_ats_score(
    raw_text: str,
    canonical_mapped: List[dict],
    jd_text: Optional[str] = None,
    required_skills: Optional[List[str]] = None,
    preferred_skills: Optional[List[str]] = None,
    jd_provided: bool = False,
) -> dict:
    """
    Google-style ATS scoring engine.
    - When company JD (`jd_provided=True`, or `jd_text` / `required_skills` supplied) is evaluated:
      * Required & Preferred Skill Alignment (35 pts)
      * Contextual JD Relevance via TF-IDF n-gram Cosine Similarity (25 pts)
      * Google XYZ Quantified Impact Bullets (20 pts)
      * ATS Parseability & Section Completeness (10 pts)
      * Conciseness & Anti-Stuffing Readability (10 pts)
      * Relevance Gate: prevents unrelated JDs / certificates / mismatched resumes from inflating score via formatting points.
    - When no JD is supplied, performs general Google-rubric ATS analysis.
    """
    analyzer = AdvancedATSAnalyzer()
    raw_text = raw_text or ""
    raw_text_lower = raw_text.lower()
    word_count = len(raw_text.split())

    keyword_analysis = analyzer.analyze_keyword_density(raw_text)
    section_analysis = analyzer.analyze_sections(raw_text)
    metrics_analysis = analyzer.analyze_metrics_and_achievements(raw_text)
    skills_analysis = analyzer.analyze_skills_presentation(canonical_mapped)

    student_skills = list(dict.fromkeys([c["skill"] for c in canonical_mapped if "skill" in c]))
    req_list = [s for s in (required_skills or []) if str(s).strip()]
    pref_list = [s for s in (preferred_skills or []) if str(s).strip()]
    jd_clean = (jd_text or "").strip()

    has_jd_context = jd_provided or bool(jd_clean or req_list)

    if has_jd_context:
        if not req_list and jd_clean:
            req_list = extract_job_requirements(jd_clean).get("required_skills", [])

        # If neither readable JD text (>= 15 chars) nor required skills exist (e.g. image-only PDF), do not fabricate a score
        if len(jd_clean) < 15 and not req_list:
            return {
                "score": 0,
                "mode": "jd_unreadable",
                "jd_similarity_pct": 0.0,
                "xyz_bullets_count": metrics_analysis["xyz_bullets"],
                "matched_keywords": [],
                "missing_keywords": [],
                "breakdown": {
                    "required_skills_score": 0.0,
                    "jd_relevance_score": 0.0,
                    "xyz_impact_score": 0.0,
                    "structure_score": 0.0,
                    "readability_score": 0.0,
                    "word_count": word_count,
                },
                "analysis": {
                    "keyword_analysis": keyword_analysis,
                    "section_analysis": section_analysis,
                    "metrics_analysis": metrics_analysis,
                    "skills_analysis": skills_analysis,
                },
                "suggestions": [
                    "The attached Job Description has no extractable text (e.g., scanned/image PDF) and no required skills are listed. Ask the placement admin to add Required Skills or a text-based JD."
                ],
            }

        # 2. Full-JD Contextual Relevance via TF-IDF Cosine Similarity (0-25 pts)
        full_jd = " ".join([jd_clean, " ".join(req_list), " ".join(pref_list)]).strip()
        raw_sim = _compute_jd_tfidf_similarity(raw_text, full_jd)
        normalized_sim = min(1.0, raw_sim / 0.38) if raw_sim > 0 else 0.0
        jd_relevance_score = round(normalized_sim * 25.0, 1)

        # 1. Required & Preferred Skill Alignment (0-35 pts)
        if req_list:
            matched_req, missing_req = _match_skill_list(student_skills, raw_text_lower, req_list)
            matched_pref, missing_pref = _match_skill_list(student_skills, raw_text_lower, pref_list)
            req_ratio = len(matched_req) / len(req_list)
            pref_ratio = (len(matched_pref) / len(pref_list)) if pref_list else req_ratio
            skill_alignment_score = round(req_ratio * 28.0 + pref_ratio * 7.0, 1)
        else:
            # JD text had no canonical tech skills (e.g., non-tech/certificate text): do NOT award free skill points
            matched_req, missing_req, matched_pref = [], [], []
            skill_alignment_score = round(normalized_sim * 18.0, 1)

        # 3. Google XYZ Impact Bullets (0-20 pts)
        xyz_count = metrics_analysis["xyz_bullets"]
        total_metrics = metrics_analysis["total_numbers"]
        xyz_impact_score = round(min(20.0, xyz_count * 4.5 + min(4.0, total_metrics * 1.0)), 1)

        # 4. ATS Parseability & Section Completeness (0-10 pts)
        core_sections = sum(
            1 for p in [r"(?:work\s+)?experience", r"education", r"skills?", r"projects?"]
            if re.search(p, raw_text_lower)
        )
        structure_score = round(
            min(6.0, core_sections * 1.5)
            + (2.0 if section_analysis["has_email"] else 0.0)
            + (1.0 if section_analysis["has_phone"] else 0.0)
            + (1.0 if (section_analysis["has_linkedin"] or section_analysis["has_github"]) else 0.0),
            1,
        )

        # 5. Conciseness & Readability (0-10 pts)
        if 250 <= word_count <= 1050:
            readability_score = 10.0
        elif 120 <= word_count < 250 or 1050 < word_count <= 1450:
            readability_score = 7.0
        elif word_count > 40:
            readability_score = 4.0
        else:
            readability_score = 2.0

        # Relevance Gate: if resume does not match the JD, scale down formatting/XYZ points
        jd_fit_ratio = (skill_alignment_score / 35.0) * 0.6 + (jd_relevance_score / 25.0) * 0.4
        gate = min(1.0, jd_fit_ratio / 0.25) if jd_fit_ratio < 0.25 else 1.0
        gated_quality = (xyz_impact_score + structure_score + readability_score) * gate

        total_score = int(
            min(100, round(skill_alignment_score + jd_relevance_score + gated_quality))
        )

        suggestions = []
        if gate < 1.0:
            suggestions.append(
                "Very low overlap with the company's Job Description — check whether your resume matches this role's domain and required skills."
            )
        if missing_req:
            suggestions.append(
                f"Incorporate missing JD skills naturally into your experience/projects: {', '.join(missing_req[:5])}."
            )
        if xyz_count < 3:
            suggestions.append(
                "Use Google's XYZ formula ('Accomplished [X] as measured by [Y], by doing [Z]') with concrete metrics (%, ms, scale)."
            )
        if jd_relevance_score < 14:
            suggestions.append(
                "Mirror the job description's domain terminology and responsibilities more closely in your project/experience bullets."
            )
        if core_sections < 4:
            suggestions.append(
                "Include clear standard headings: Experience, Education, Skills, and Projects for clean ATS parsing."
            )
        if not section_analysis["has_email"]:
            suggestions.append("Include a valid email address in your resume header.")

        return {
            "score": total_score,
            "mode": "jd_evaluated",
            "jd_similarity_pct": round(normalized_sim * 100, 1),
            "xyz_bullets_count": xyz_count,
            "matched_keywords": matched_req + matched_pref,
            "missing_keywords": missing_req,
            "breakdown": {
                "required_skills_score": skill_alignment_score,
                "jd_relevance_score": jd_relevance_score,
                "xyz_impact_score": xyz_impact_score,
                "structure_score": structure_score,
                "readability_score": readability_score,
                "word_count": word_count,
            },
            "analysis": {
                "keyword_analysis": keyword_analysis,
                "section_analysis": section_analysis,
                "metrics_analysis": metrics_analysis,
                "skills_analysis": skills_analysis,
            },
            "suggestions": suggestions,
        }

    # General (non-JD) Google-rubric ATS scoring
    keyword_score = min(
        25,
        keyword_analysis["action_verbs"] * 2
        + keyword_analysis["quantifiers"] * 2
        + keyword_analysis["technical_indicators"] * 1,
    )
    section_score = min(15, section_analysis["section_count"] * 3)
    if section_analysis["has_email"]:
        section_score += 2
    if section_analysis["has_phone"]:
        section_score += 1
    if section_analysis["has_linkedin"] or section_analysis["has_github"]:
        section_score += 2

    metrics_score = min(
        25,
        metrics_analysis["xyz_bullets"] * 5 + min(5, metrics_analysis["total_numbers"]),
    )
    skills_score = min(
        20,
        skills_analysis["unique_skills"] * 2 + skills_analysis["technical_skills"] * 2,
    )

    if 250 <= word_count <= 1050:
        length_score = 15
    elif 120 <= word_count < 250 or 1050 < word_count <= 1450:
        length_score = 10
    else:
        length_score = 6

    total_score = int(min(100, keyword_score + section_score + metrics_score + skills_score + length_score))

    suggestions = []
    if keyword_analysis["action_verbs"] < 4:
        suggestions.append("Start bullet points with strong action verbs (e.g., 'architected', 'implemented', 'optimized').")
    if section_analysis["section_count"] < 4:
        suggestions.append("Include standard ATS sections: Experience, Education, Skills, and Projects.")
    if metrics_analysis["xyz_bullets"] < 2:
        suggestions.append("Quantify impact using Google's XYZ format: 'Accomplished X as measured by Y, by doing Z'.")
    if skills_analysis["unique_skills"] < 5:
        suggestions.append("List more relevant technical skills in a dedicated Skills section.")
    if not section_analysis["has_email"]:
        suggestions.append("Include your email address in the contact header.")
    if word_count < 200:
        suggestions.append("Expand your experience and project descriptions with technical depth.")
    elif word_count > 1200:
        suggestions.append("Condense your resume to 1–2 pages focused on highest-impact work.")

    return {
        "score": total_score,
        "mode": "general",
        "xyz_bullets_count": metrics_analysis["xyz_bullets"],
        "breakdown": {
            "keyword_score": round(keyword_score, 1),
            "section_score": round(section_score, 1),
            "metrics_score": round(metrics_score, 1),
            "skills_score": round(skills_score, 1),
            "length_score": round(length_score, 1),
            "word_count": word_count,
        },
        "analysis": {
            "keyword_analysis": keyword_analysis,
            "section_analysis": section_analysis,
            "metrics_analysis": metrics_analysis,
            "skills_analysis": skills_analysis,
        },
        "suggestions": suggestions,
    }
