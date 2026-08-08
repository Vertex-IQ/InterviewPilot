from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field

from app.models.interview_plan import InterviewPlan

class Message(BaseModel):
    role: str
    content: str

class InterviewState(BaseModel):
    session_id: str
    candidate_id: str
    candidate: Dict[str, Any]
    interview_plan: Optional[InterviewPlan] = None
    conversation_history: List[Message] = Field(default_factory=list)
    questions_asked: List[str] = Field(default_factory=list)
    answers: List[str] = Field(default_factory=list)
    evaluations: List[Dict[str, Any]] = Field(default_factory=list)
    covered_curriculum_days: List[int] = Field(default_factory=list)
    current_question: Optional[str] = None
    current_question_context: Optional[Dict[str, Any]] = None
    question_count: int = 0
    current_planned_index: int = 0
    follow_up_count: int = 0
    status: str = "active"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None
    candidate_memory: List[str] = Field(default_factory=list)
    done_status: bool = False

class SessionStore:
    def __init__(self):
        self._store: Dict[str, InterviewState] = {}

    def create_session(self, session_id: str, candidate_id: str, candidate: dict) -> InterviewState:
        if session_id in self._store:
            raise ValueError(f"Session {session_id} already exists.")
        state = InterviewState(session_id=session_id, candidate_id=candidate_id, candidate=candidate)
        self._store[session_id] = state
        return state

    def get_session(self, session_id: str) -> Optional[InterviewState]:
        return self._store.get(session_id)

    def update_session(self, state: InterviewState) -> None:
        if state.session_id not in self._store:
            raise KeyError(f"Session {state.session_id} does not exist.")
        self._store[state.session_id] = state

    def session_exists(self, session_id: str) -> bool:
        return session_id in self._store

    def delete_session(self, session_id: str) -> None:
        if session_id in self._store:
            del self._store[session_id]

    def clear_sessions(self) -> None:
        self._store.clear()

# Global singleton instance for the FastAPI application
session_store = SessionStore()
