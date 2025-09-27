import json, os
from rapidfuzz import process, fuzz
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))  # goes to project root
models_path = os.path.join(BASE, "models", "canonical_skills.json")
if not os.path.exists(models_path):
    # Fallback to relative path from backend directory
    models_path = os.path.join(os.path.dirname(BASE), "models", "canonical_skills.json")

with open(models_path, "r", encoding="utf-8") as f:
    CANONICAL_SKILLS = json.load(f)

# Optional semantic model loaded lazily to avoid hard dependency at startup
EMBED_MODEL = None
CANON_EMBS = None

def _ensure_semantic_model():
    global EMBED_MODEL, CANON_EMBS
    if EMBED_MODEL is not None and CANON_EMBS is not None:
        return True
    try:
        from sentence_transformers import SentenceTransformer
        EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
        CANON_EMBS = EMBED_MODEL.encode(CANONICAL_SKILLS, convert_to_numpy=True)
        return True
    except Exception:
        EMBED_MODEL = None
        CANON_EMBS = None
        return False

def map_skill(phrase: str):
    # Fuzzy first
    best = process.extractOne(phrase, CANONICAL_SKILLS, scorer=fuzz.WRatio, score_cutoff=80)
    if best:
        return {"skill": best[0], "score": float(best[1]), "method": "fuzzy"}
    # Try semantic if available
    if _ensure_semantic_model():
        emb = EMBED_MODEL.encode([phrase], convert_to_numpy=True)
        sims = np.dot(CANON_EMBS, emb.T).squeeze()
        idx = int(np.argmax(sims))
        return {"skill": CANONICAL_SKILLS[idx], "score": float(sims[idx]), "method": "semantic"}
    # Fallback: minimal similarity by token overlap
    tokens = set(phrase.lower().split())
    scores = [len(tokens & set(s.lower().split())) for s in CANONICAL_SKILLS]
    idx = int(np.argmax(scores))
    return {"skill": CANONICAL_SKILLS[idx], "score": float(scores[idx]), "method": "overlap"}

def map_skills_bulk(phrases):
    result = []
    for p in phrases:
        result.append(map_skill(p))
    return result

def normalize_skill_list(skill_list):
    # map & return canonical names
    return [map_skill(s)['skill'] for s in skill_list]