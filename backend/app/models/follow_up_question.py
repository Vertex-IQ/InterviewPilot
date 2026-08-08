from typing import Optional
from pydantic import BaseModel, Field

class FollowUpQuestion(BaseModel):
    should_follow_up: bool = Field(..., description="True if a follow-up question is generated.")
    question: Optional[str] = Field(None, description="The follow-up question text if should_follow_up is True.")
    reason: Optional[str] = Field(None, description="The reason for generating this follow-up.")
    curriculum_day: Optional[int] = Field(None, description="The curriculum day this follows up on.")
    topic: Optional[str] = Field(None, description="The curriculum topic this follows up on.")
    difficulty: Optional[str] = Field(None, description="The difficulty of the follow-up question.")
