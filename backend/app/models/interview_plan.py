from pydantic import BaseModel, Field
from typing import List

class PlannedQuestion(BaseModel):
    question_number: int = Field(..., description="The sequence number of the question in the interview.")
    curriculum_day: int = Field(..., description="The curriculum day this question covers.")
    topic: str = Field(..., description="The topic title retrieved from the curriculum.")
    difficulty: str = Field(..., description="The planned difficulty level of the question based on attempt history.")

class InterviewPlan(BaseModel):
    candidate_id: str = Field(..., description="The ID of the candidate for whom this plan was created.")
    planned_questions: List[PlannedQuestion] = Field(..., description="The ordered list of planned questions.")
    total_questions: int = Field(..., description="Total number of questions planned (always at least 8).")
    covered_days: List[int] = Field(..., description="List of unique curriculum days covered by the plan (always at least 4).")
