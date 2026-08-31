import pytest
from app.services.semantic_matcher import (
    semantic_similarity,
    match_skills_semantic,
    extract_job_requirements
)

def test_semantic_similarity_fallback():
    # Test identical string similarity
    assert semantic_similarity("REST API Development", "REST API Development") == pytest.approx(1.0)
    
    # Test substring overlap
    assert semantic_similarity("Backend API Development", "API Development") >= 0.8
    
    # Test completely disjoint words
    assert semantic_similarity("AWS Cloud", "React Frontend") < 0.15

def test_match_skills_semantic():
    student_skills = ["Python", "FastAPI", "React", "Docker", "SQL"]
    required_skills = ["Python", "REST API", "Database", "Kubernetes"]
    
    result = match_skills_semantic(student_skills, required_skills, threshold=0.55)
    
    assert "match_score" in result
    assert "matched_skills" in result
    assert "missing_skills" in result
    assert "Python" in result["matched_skills"]
    assert "Kubernetes" in result["missing_skills"]

def test_extract_job_requirements():
    jd_text = """
    We are looking for a Software Engineer with the following:
    - Python programming experience
    - Docker container experience
    - PostgreSQL database management
    Responsibilities:
    • Design microservices architectures.
    • Collaborate with team members.
    """
    extracted = extract_job_requirements(jd_text)
    assert "required_skills" in extracted
    assert "responsibilities" in extracted
    assert "Python" in extracted["required_skills"]
    assert "Docker" in extracted["required_skills"]
    assert any("microservices" in r.lower() for r in extracted["responsibilities"])
