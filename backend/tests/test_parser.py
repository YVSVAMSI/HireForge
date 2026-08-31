import pytest
from app.services.profile_parser import (
    extract_education,
    extract_internships,
    extract_certifications,
    extract_achievements,
    extract_links,
    extract_career_goals,
    extract_projects_detailed,
    build_structured_profile
)

def test_extract_links():
    text = "Find my code on https://github.com/johnsmith or check my profile at linkedin.com/in/john-smith-dev"
    links = extract_links(text)
    assert links["github"] == "https://github.com/johnsmith"
    assert links["github_username"] == "johnsmith"
    assert links["linkedin"] == "https://linkedin.com/in/john-smith-dev"

def test_extract_education():
    text = "Completed B.Tech in Computer Science and Engineering in 2024. Currently pursuing MCA."
    education = extract_education(text)
    assert len(education) > 0
    assert any("B.Tech" in e["text"] for e in education)

def test_extract_certifications():
    text = "Earned AWS Certified Solutions Architect and GCP Cloud Engineer certification."
    certs = extract_certifications(text)
    assert len(certs) > 0
    assert any("AWS" in c or "Certified" in c for c in certs)

def test_extract_achievements():
    text = "Won first prize in National Hackathon 2023. Ranked 1st in competitive programming competition."
    achievements = extract_achievements(text)
    assert len(achievements) > 0
    assert any("won" in a.lower() or "ranked" in a.lower() for a in achievements)

def test_extract_career_goals():
    text = "Objective: Aspiring Backend Engineer looking to join a dynamic development team."
    goals = extract_career_goals(text)
    assert len(goals) > 0
    assert any("backend" in g.lower() or "aspiring" in g.lower() for g in goals)

def test_extract_projects_detailed():
    text = "Developed a Real-time Weather App using React and Node.js. Integrated AWS for hosting."
    projects = extract_projects_detailed(text)
    assert len(projects) > 0
    assert any("React" in p["technologies"] for p in projects if "technologies" in p)
