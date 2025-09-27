import json, os
from typing import List, Dict

BASE = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))  # goes to project root
workshops_path = os.path.join(BASE, "models", "workshops.json")
if not os.path.exists(workshops_path):
    # Fallback to relative path from backend directory
    workshops_path = os.path.join(os.path.dirname(BASE), "models", "workshops.json")

with open(workshops_path, "r", encoding="utf-8") as f:
    WORKSHOP_CATALOG = json.load(f)

# missing_skill_counts: aggregate across students, but here we accept a job required list and compute coverage
def recommend_workshops_for_job(required_skills: List[str], top_k: int = 3):
    # build missing_skill_counts mock (equal weight for prototype)
    missing_skill_counts = {s: 1 for s in required_skills}
    selected = []
    covered = set()
    for _ in range(top_k):
        best = None
        best_score = 0
        for w in WORKSHOP_CATALOG:
            new = set(w['skills']) - covered
            score = sum(missing_skill_counts.get(s, 0) for s in new) / max(1, w.get('duration_hours', 1))
            if score > best_score:
                best_score = score
                best = w
        if not best:
            break
        selected.append(best)
        covered |= set(best['skills'])
    return {"recommended": selected, "covered_skills": list(covered)}