from typing import List, Optional
from pydantic import BaseModel, Field

class CurriculumPerformance(BaseModel):
    curriculum_day: int = Field(..., description="The day of the curriculum.")
    topic: str = Field(..., description="The official topic title from the curriculum.")
    score: int = Field(..., ge=0, le=100, description="The computed score for this topic (0-100).")
    brief_assessment: str = Field(..., description="A short evaluation of the candidate's performance on this topic.")

class InterviewFeedback(BaseModel):
    overall_score: int = Field(..., ge=0, le=100, description="Deterministic overall interview score (0-100).")
    summary: str = Field(..., description="A concise summary of overall performance, reasoning, and major gaps.")
    strengths: List[str] = Field(..., description="Recurring technical strengths demonstrated in the interview.")
    areas_for_improvement: List[str] = Field(..., description="Recurring weaknesses, missing concepts, or misconceptions.")
    curriculum_performance: List[CurriculumPerformance] = Field(..., description="Topic-by-topic breakdown.")
    recommendations: List[str] = Field(..., description="Actionable recommendations for improvement.")
