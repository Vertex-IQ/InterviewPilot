from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, model_validator

class InterviewRequest(BaseModel):
    sessionId: str = Field(..., description="Unique identifier for the interview session")
    candidate: Optional[Dict[str, Any]] = Field(None, description="Candidate profile data (required for start)")
    message: Optional[str] = Field(None, description="Candidate's message to the interviewer (required for continuation)")

    @model_validator(mode='after')
    def check_candidate_or_message(self) -> 'InterviewRequest':
        if self.candidate is None and self.message is None:
            raise ValueError("Either 'candidate' (to start) or 'message' (to continue) must be provided.")
        return self

class InterviewFeedback(BaseModel):
    summary: str = Field(..., description="Overall summary of the interview performance")
    strengths: List[str] = Field(..., description="List of candidate's strengths identified")
    gaps: List[str] = Field(..., description="List of knowledge gaps or areas for improvement")
    next: List[str] = Field(..., description="Recommended next steps or resources")

class InterviewResponse(BaseModel):
    reply: str = Field(..., description="The interviewer's response")
    done: bool = Field(..., description="Whether the interview is complete")
    feedback: Optional[InterviewFeedback] = Field(None, description="Final feedback (only provided when done is true)")
