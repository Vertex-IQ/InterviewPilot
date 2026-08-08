from typing import List, Literal
from pydantic import BaseModel, Field

class AnswerEvaluation(BaseModel):
    score: int = Field(..., ge=0, le=10, description="Score from 0 to 10 based on the rubric.")
    understanding: Literal["poor", "basic", "good", "strong"] = Field(
        ..., description="Overall level of understanding."
    )
    strengths: List[str] = Field(
        default_factory=list, description="Concrete things the candidate did correctly."
    )
    weaknesses: List[str] = Field(
        default_factory=list, description="Meaningful gaps or omissions in the answer."
    )
    misconceptions: List[str] = Field(
        default_factory=list, description="Genuine technical misconceptions found in the answer."
    )
    needs_follow_up: bool = Field(
        ..., description="True if the answer contains incomplete understanding or requires clarification."
    )
