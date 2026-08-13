from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class CandidateProfile(BaseModel):
    name: str = Field(..., description="Candidate name")
    email: str = Field(..., description="Candidate email")
    phone: Optional[str] = Field(None, description="Candidate phone number")
    skills: List[str] = Field(default_factory=list, description="Extracted skills")
    experience_years: Optional[int] = Field(None, description="Total years of experience")
    education: Optional[str] = Field(None, description="Highest education level")
    projects: List[str] = Field(default_factory=list, description="Notable projects")
    location: Optional[str] = None
    current_role: Optional[str] = None
    work_experience: List[Dict[str, Any]] = Field(default_factory=list)
    education_history: List[Dict[str, Any]] = Field(default_factory=list)
    project_details: List[Dict[str, Any]] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    raw_text: Optional[str] = Field(None, description="Raw extracted text from resume")

class ScreeningResult(BaseModel):
    match_score: int = Field(..., description="0-100 match score")
    skills_matched: List[str] = Field(default_factory=list)
    skills_missing: List[str] = Field(default_factory=list)
    experience_match: str = Field(..., description="Analysis of experience match")
    education_match: str = Field(..., description="Analysis of education match")
    strengths: List[str] = Field(default_factory=list)
    concerns: List[str] = Field(default_factory=list)
    recommendation: str = Field(..., description="SHORTLIST, REJECT, or REVIEW")

class ApplicationCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    job_id: str
    experience_years: Optional[int] = None
    education: Optional[str] = None

class Application(BaseModel):
    id: str
    job_id: str
    user_id: str = "" # Associated candidate
    status: str = "APPLIED" # APPLIED, UNDER_REVIEW, SHORTLISTED, REJECTED, INTERVIEW_SCHEDULED, INTERVIEW_IN_PROGRESS, INTERVIEW_COMPLETED
    created_at: str
    updated_at: Optional[str] = None
    candidate_profile: Optional[CandidateProfile] = None
    screening_result: Optional[ScreeningResult] = None
    resume_path: Optional[str] = None
