from pydantic import BaseModel, Field
from typing import Literal

class JobCreate(BaseModel):
    title: str = Field(..., description="Job title")
    description: str = Field(..., description="Full job description")
    required_skills: str = Field(..., description="Comma separated required skills")
    preferred_skills: str = Field("", description="Comma separated preferred skills")
    min_experience: str = Field(..., description="Minimum experience required")
    education: str = Field(..., description="Education requirements")
    job_type: str = Field("", description="Employment type")
    location: str = Field("", description="Job location")

class Job(JobCreate):
    id: str = Field(..., description="Unique job ID")
    created_at: str = Field(..., description="ISO timestamp")
    created_by: str = Field(..., description="User ID of the creator")
    status: Literal["DRAFT", "ACTIVE", "CLOSED"] = "DRAFT"
