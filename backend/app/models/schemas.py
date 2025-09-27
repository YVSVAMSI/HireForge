from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

class JobProfileCreate(BaseModel):
    title: str
    required_skills: List[str]
    weights: Optional[dict] = None

class UserRegistration(BaseModel):
    email: EmailStr
    password: str
    name: str
    branch: str
    section: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: Dict[str, Any]

class StudentProfile(BaseModel):
    id: str
    email: str
    name: str
    resumes: List[Dict[str, Any]] = []
    skills: List[str] = []
    analytics: Dict[str, Any] = {}

class JobProfile(BaseModel):
    id: str
    title: str
    company: str
    required_skills: List[str]
    preferred_skills: List[str] = []
    experience_level: str
    salary_range: str
    location: str
    description: str

class Company(BaseModel):
    id: str
    name: str
    industry: str
    size: str
    location: str
    description: str

class SkillGapAnalysis(BaseModel):
    student_id: str
    job_id: str
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    recommendations: List[str]
    priority_skills: List[str]

class Analytics(BaseModel):
    total_students: int
    total_jobs: int
    skill_distribution: Dict[str, int]
    ats_scores: Dict[str, Any]
    top_skills: List[Dict[str, Any]]
    gap_analysis: List[Dict[str, Any]]