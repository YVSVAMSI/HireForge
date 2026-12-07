from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional, Dict, Any, Literal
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
    deadline: Optional[str] = None
    rounds: Optional[List[str]] = None
    eligibility_criteria: Optional[Dict[str, Any]] = None
    jd_text: Optional[str] = None
    jd_filename: Optional[str] = None
    has_jd_file: Optional[bool] = None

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


def _empty_to_none(v):
    if v == "" or v is None:
        return None
    return v


class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    college: Optional[str] = None
    graduation_year: Optional[int] = None
    github_url: Optional[str] = None
    leetcode_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    cgpa: Optional[float] = Field(None, ge=0.0, le=10.0)
    tenth_pct: Optional[float] = Field(None, ge=0.0, le=100.0)
    twelfth_pct: Optional[float] = Field(None, ge=0.0, le=100.0)
    branch: Optional[str] = None
    active_backlogs: Optional[int] = Field(default=0, ge=0)

    @field_validator("graduation_year", "cgpa", "tenth_pct", "twelfth_pct", "active_backlogs", mode="before")
    @classmethod
    def coerce_empty_numeric(cls, v):
        return _empty_to_none(v)


class EligibilityCriteria(BaseModel):
    min_cgpa: Optional[float] = Field(None, ge=0.0, le=10.0)
    min_tenth_pct: Optional[float] = Field(None, ge=0.0, le=100.0)
    min_twelfth_pct: Optional[float] = Field(None, ge=0.0, le=100.0)
    allowed_branches: Optional[List[str]] = None
    max_backlogs: Optional[int] = Field(None, ge=0)

    @field_validator("min_cgpa", "min_tenth_pct", "min_twelfth_pct", "max_backlogs", mode="before")
    @classmethod
    def coerce_empty_criteria(cls, v):
        return _empty_to_none(v)


DEFAULT_PLACEMENT_ROUNDS = [
    "Applied",
    "Online Assessment",
    "Technical Round 1",
    "Technical Round 2",
    "HR",
    "Offer",
]


class AdminJobCreate(BaseModel):
    title: str
    company: str
    location: str = ""
    description: str = ""
    jd_text: Optional[str] = None
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    experience_level: str = "Entry-level"
    salary_range: str = ""
    deadline: Optional[str] = None
    rounds: Optional[List[str]] = None
    eligibility_criteria: Optional[EligibilityCriteria] = None


class AdminJobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    jd_text: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    experience_level: Optional[str] = None
    salary_range: Optional[str] = None
    deadline: Optional[str] = None
    rounds: Optional[List[str]] = None
    eligibility_criteria: Optional[EligibilityCriteria] = None


class ApplicationCreate(BaseModel):
    job_id: str
    resume_mode: Literal["general", "specific"] = "general"
    ats_score: Optional[float] = None
    match_score: Optional[float] = None
    matched_skills: Optional[List[str]] = None
    missing_skills: Optional[List[str]] = None
    tailored_filename: Optional[str] = None


class ApplicationStageUpdate(BaseModel):
    action: Literal["cleared", "rejected"]
    feedback: Optional[str] = None