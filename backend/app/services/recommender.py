from typing import List, Dict, Tuple
import json
import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class ResourceRecommendationEngine:
    def __init__(self):
        # Load workshops data
        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        workshops_path = os.path.join(base, "models", "workshops.json")
        if not os.path.exists(workshops_path):
            workshops_path = os.path.join(os.path.dirname(base), "models", "workshops.json")
        
        with open(workshops_path, "r", encoding="utf-8") as f:
            self.workshops = json.load(f)
        
        # Try to initialize sentence transformer lazily; fall back to keyword matching
        self.sentence_model = None
        try:
            from sentence_transformers import SentenceTransformer
            self.sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            self.sentence_model = None
        
        # Precompute workshop embeddings if model available
        if self.sentence_model is not None:
            workshop_descriptions = [f"{w['name']} {' '.join(w['skills'])}" for w in self.workshops]
            self.workshop_embeddings = self.sentence_model.encode(workshop_descriptions)
        else:
            self.workshop_embeddings = None
        
        # Learning resources database
        self.learning_resources = [
            {
                "title": "Python for Data Science - Coursera",
                "type": "course",
                "skills": ["Python", "Pandas", "NumPy", "Data Analysis"],
                "difficulty": "beginner",
                "duration_hours": 40,
                "cost": 0,
                "platform": "Coursera",
                "url": "https://coursera.org/learn/python-data-science"
            },
            {
                "title": "AWS Cloud Practitioner Certification",
                "type": "certification",
                "skills": ["AWS", "Cloud Computing", "Infrastructure"],
                "difficulty": "beginner",
                "duration_hours": 20,
                "cost": 100,
                "platform": "AWS",
                "url": "https://aws.amazon.com/certification/certified-cloud-practitioner/"
            },
            {
                "title": "React Complete Guide - Udemy",
                "type": "course",
                "skills": ["React", "JavaScript", "HTML", "CSS"],
                "difficulty": "intermediate",
                "duration_hours": 50,
                "cost": 50,
                "platform": "Udemy",
                "url": "https://udemy.com/react-complete-guide"
            },
            {
                "title": "Machine Learning with Python - edX",
                "type": "course",
                "skills": ["Python", "Scikit-learn", "Machine Learning", "Statistics"],
                "difficulty": "intermediate",
                "duration_hours": 60,
                "cost": 0,
                "platform": "edX",
                "url": "https://edx.org/machine-learning-python"
            },
            {
                "title": "Docker and Kubernetes - Pluralsight",
                "type": "course",
                "skills": ["Docker", "Kubernetes", "DevOps", "Containers"],
                "difficulty": "intermediate",
                "duration_hours": 30,
                "cost": 30,
                "platform": "Pluralsight",
                "url": "https://pluralsight.com/docker-kubernetes"
            },
            {
                "title": "SQL Mastery - Codecademy",
                "type": "course",
                "skills": ["SQL", "Database", "PostgreSQL", "MySQL"],
                "difficulty": "beginner",
                "duration_hours": 25,
                "cost": 20,
                "platform": "Codecademy",
                "url": "https://codecademy.com/learn/sql"
            },
            {
                "title": "Git and GitHub - FreeCodeCamp",
                "type": "tutorial",
                "skills": ["Git", "GitHub", "Version Control"],
                "difficulty": "beginner",
                "duration_hours": 15,
                "cost": 0,
                "platform": "FreeCodeCamp",
                "url": "https://freecodecamp.org/git-github"
            },
            {
                "title": "System Design Interview Prep",
                "type": "book",
                "skills": ["System Design", "Architecture", "Scalability"],
                "difficulty": "advanced",
                "duration_hours": 40,
                "cost": 25,
                "platform": "Amazon",
                "url": "https://amazon.com/system-design-interview"
            }
        ]
        
        # Precompute resource embeddings
        if self.sentence_model is not None:
            resource_descriptions = [f"{r['title']} {' '.join(r['skills'])}" for r in self.learning_resources]
            self.resource_embeddings = self.sentence_model.encode(resource_descriptions)
        else:
            self.resource_embeddings = None
    
    def recommend_resources_for_skills(self, missing_skills: List[str], student_skills: List[str] = None) -> List[Dict]:
        """Recommend learning resources based on missing skills"""
        if not missing_skills:
            return []
        
        if self.sentence_model is not None and self.resource_embeddings is not None:
            # Semantic path
            skill_profile = " ".join(missing_skills)
            skill_embedding = self.sentence_model.encode([skill_profile])
            similarities = cosine_similarity(skill_embedding, self.resource_embeddings)[0]
            top_indices = np.argsort(similarities)[::-1][:5]
            recommendations = []
            for idx in top_indices:
                resource = self.learning_resources[idx].copy()
                resource["similarity_score"] = float(similarities[idx])
                resource["skill_match_count"] = len(set(missing_skills) & set(resource["skills"]))
                recommendations.append(resource)
            return recommendations
        # Fallback: rank by overlapping skills count
        scored = []
        for i, res in enumerate(self.learning_resources):
            match_count = len(set(missing_skills) & set(res["skills"]))
            if match_count > 0:
                item = res.copy()
                item["similarity_score"] = float(match_count)
                item["skill_match_count"] = match_count
                scored.append(item)
        scored.sort(key=lambda x: (x["skill_match_count"], x["similarity_score"]), reverse=True)
        return scored[:5]
    
    def recommend_workshops_for_skills(self, missing_skills: List[str]) -> List[Dict]:
        """Recommend workshops based on missing skills"""
        if not missing_skills:
            return []
        
        if self.sentence_model is not None and self.workshop_embeddings is not None:
            skill_profile = " ".join(missing_skills)
            skill_embedding = self.sentence_model.encode([skill_profile])
            similarities = cosine_similarity(skill_embedding, self.workshop_embeddings)[0]
            top_indices = np.argsort(similarities)[::-1][:3]
            recommendations = []
            for idx in top_indices:
                workshop = self.workshops[idx].copy()
                workshop["similarity_score"] = float(similarities[idx])
                workshop["skill_match_count"] = len(set(missing_skills) & set(workshop["skills"]))
                recommendations.append(workshop)
            return recommendations
        # Fallback: keyword overlap ranking
        scored = []
        for w in self.workshops:
            match_count = len(set(missing_skills) & set(w["skills"]))
            if match_count > 0:
                item = w.copy()
                item["similarity_score"] = float(match_count)
                item["skill_match_count"] = match_count
                scored.append(item)
        scored.sort(key=lambda x: (x["skill_match_count"], x["similarity_score"]), reverse=True)
        return scored[:3]
    
    def get_weekly_learning_plan(self, student_skills: List[str], target_skills: List[str], career_goal: str = "") -> Dict:
        """Generate structured weekly learning plan"""
        missing = list(set(target_skills) - set(student_skills))
        if not missing:
            return {"status": "complete", "weeks": [], "message": "All target skills acquired!"}

        resources = self.recommend_resources_for_skills(missing, student_skills)
        weeks = []
        skills_per_week = max(1, len(missing) // 4)
        for week_num in range(1, 5):
            week_skills = missing[(week_num - 1) * skills_per_week: week_num * skills_per_week]
            if not week_skills and week_num > 1:
                break
            week_resources = [r for r in resources if any(s in r.get("skills", []) for s in week_skills)][:2]
            weeks.append({
                "week": week_num,
                "objectives": [f"Learn {s}" for s in week_skills],
                "skills": week_skills,
                "resources": week_resources,
                "mini_project": f"Build a small project demonstrating {week_skills[0] if week_skills else 'core skills'}",
                "estimated_hours": sum(r.get("duration_hours", 10) for r in week_resources[:2]) or 10,
                "certification": week_resources[0].get("title") if week_resources and week_resources[0].get("type") == "certification" else None,
            })
        total_hours = sum(w["estimated_hours"] for w in weeks)
        return {
            "status": "active",
            "career_goal": career_goal or "Software Development",
            "missing_skills": missing,
            "weeks": weeks,
            "total_weeks": len(weeks),
            "total_hours": total_hours,
            "completion_pct": 0,
        }

    def get_personalized_learning_path(self, student_skills: List[str], target_skills: List[str]) -> Dict:
        """Generate a personalized learning path"""
        missing_skills = list(set(target_skills) - set(student_skills))
        
        if not missing_skills:
            return {
                "status": "complete",
                "message": "You already have all the required skills!",
                "recommendations": []
            }
        
        # Get recommendations
        resource_recommendations = self.recommend_resources_for_skills(missing_skills, student_skills)
        workshop_recommendations = self.recommend_workshops_for_skills(missing_skills)
        
        # Categorize by difficulty
        beginner_resources = [r for r in resource_recommendations if r["difficulty"] == "beginner"]
        intermediate_resources = [r for r in resource_recommendations if r["difficulty"] == "intermediate"]
        advanced_resources = [r for r in resource_recommendations if r["difficulty"] == "advanced"]
        
        return {
            "status": "learning_needed",
            "missing_skills": missing_skills,
            "learning_path": {
                "beginner": beginner_resources[:2],
                "intermediate": intermediate_resources[:2],
                "advanced": advanced_resources[:1]
            },
            "workshop_recommendations": workshop_recommendations,
            "estimated_time_hours": sum(r["duration_hours"] for r in resource_recommendations[:3]),
            "estimated_cost": sum(r["cost"] for r in resource_recommendations[:3])
        }

# Global recommender instance
_recommender = None

def get_recommender():
    global _recommender
    if _recommender is None:
        _recommender = ResourceRecommendationEngine()
    return _recommender

def recommend_resources_for_student(student_skills: List[str], target_skills: List[str]) -> Dict:
    """Main function to get recommendations for a student"""
    recommender = get_recommender()
    return recommender.get_personalized_learning_path(student_skills, target_skills)
