from typing import List, Dict, Tuple
import numpy as np

_model = None
_embeddings_cache: Dict[str, np.ndarray] = {}


def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            from app.config import SENTENCE_TRANSFORMER_MODEL
            _model = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)
        except Exception:
            _model = False
    return _model if _model is not False else None


def _encode(texts: List[str]) -> np.ndarray:
    model = _get_model()
    if model is None:
        return np.zeros((len(texts), 384))
    return model.encode(texts, show_progress_bar=False)


def semantic_similarity(text_a: str, text_b: str) -> float:
    model = _get_model()
    if model is None:
        a, b = text_a.lower().strip(), text_b.lower().strip()
        if a == b:
            return 1.0
        if a in b or b in a:
            return 0.85
        words_a, words_b = set(a.split()), set(b.split())
        if not words_a or not words_b:
            return 0.0
        return len(words_a & words_b) / max(len(words_a), len(words_b))
    from sklearn.metrics.pairwise import cosine_similarity
    emb = _encode([text_a, text_b])
    return float(cosine_similarity([emb[0]], [emb[1]])[0][0])


def match_skills_semantic(student_skills: List[str], required_skills: List[str], threshold: float = 0.55) -> Dict:
    if not required_skills:
        return {
            "match_score": 100.0,
            "matched_skills": [],
            "missing_skills": [],
            "semantic_matches": [],
            "match_details": [],
        }

    matched = []
    missing = []
    semantic_matches = []
    match_details = []

    for req in required_skills:
        best_score = 0.0
        best_skill = None
        for stu in student_skills:
            score = semantic_similarity(req, stu)
            if score > best_score:
                best_score = score
                best_skill = stu
        if best_score >= threshold:
            matched.append(req)
            if best_skill and best_skill.lower() != req.lower():
                semantic_matches.append({"required": req, "matched_with": best_skill, "score": round(best_score, 3)})
            match_details.append({"required": req, "best_match": best_skill, "score": round(best_score, 3), "status": "matched"})
        else:
            missing.append(req)
            match_details.append({"required": req, "best_match": best_skill, "score": round(best_score, 3), "status": "missing"})

    match_score = round((len(matched) / len(required_skills)) * 100, 2)
    return {
        "match_score": match_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "semantic_matches": semantic_matches,
        "match_details": match_details,
    }


def extract_job_requirements(text: str) -> Dict[str, List[str]]:
    import re
    skills = re.findall(
        r"\b(Python|Java|JavaScript|TypeScript|React|Node\.?js|SQL|AWS|Docker|Kubernetes|"
        r"Machine Learning|Deep Learning|TensorFlow|PyTorch|FastAPI|Django|REST API|"
        r"MongoDB|PostgreSQL|Redis|Git|CI/CD|Linux|Agile|Scrum|Communication|Leadership|"
        r"Problem Solving|Data Structures|Algorithms|Microservices|GraphQL|Spring Boot|"
        r"C\+\+|Go|Rust|Azure|GCP|Terraform|Jenkins|Kafka|Spark|Hadoop|Tableau|Power BI)\b",
        text,
        re.IGNORECASE,
    )
    unique = list(dict.fromkeys(s.title() if s.lower() not in ("c++", "ci/cd") else s for s in skills))
    responsibilities = []
    for line in text.split("\n"):
        line = line.strip()
        if re.match(r"^(?:•|-|\d+\.)", line) and len(line) > 20:
            responsibilities.append(re.sub(r"^(?:•|-|\d+\.)\s*", "", line))
    return {"required_skills": unique[:20], "responsibilities": responsibilities[:10]}
