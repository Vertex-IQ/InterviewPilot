import pytest
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.feedback_generator import FeedbackGenerator, FeedbackGenerationError
from app.models.interview_feedback import InterviewFeedback
from app.memory.session_store import InterviewState
from app.models.interview_plan import InterviewPlan, PlannedQuestion
from app.core.llm import LLMService, LLMServiceError

@pytest.fixture
def mocks():
    curriculum_service = MagicMock()
    
    llm_service = AsyncMock(spec=LLMService)
    
    breeth_service = AsyncMock()
    breeth_service.enabled = True
    
    return {
        "curriculum": curriculum_service,
        "llm": llm_service,
        "breeth": breeth_service
    }

@pytest.fixture
def completed_state():
    state = InterviewState(
        session_id="session-1",
        candidate_id="CAND-123",
        candidate={"name": "Alice"}
    )
    state.status = "completed"
    
    state.interview_plan = InterviewPlan(
        candidate_id="CAND-123",
        planned_questions=[
            PlannedQuestion(question_number=1, curriculum_day=1, topic="T1", difficulty="medium"),
            PlannedQuestion(question_number=2, curriculum_day=2, topic="T2", difficulty="hard"),
        ],
        total_questions=2,
        covered_days=[1, 2]
    )
    
    state.questions_asked = ["Q1", "Q2"]
    state.answers = ["A1", "A2"]
    state.evaluations = [
        {"score": 8, "understanding": "good", "strengths": ["S1"], "weaknesses": ["W1"], "misconceptions": []},
        {"score": 6, "understanding": "basic", "strengths": ["S2"], "weaknesses": ["W2"], "misconceptions": []},
    ]
    
    return state

@pytest.fixture
def active_state(completed_state):
    completed_state.status = "active"
    return completed_state

def _make_feedback_json(overall_score=70):
    return json.dumps({
        "overall_score": overall_score,
        "summary": "Good",
        "strengths": ["S1"],
        "areas_for_improvement": ["W1"],
        "curriculum_performance": [
            {"curriculum_day": 1, "topic": "T1", "score": 80, "brief_assessment": "good"},
            {"curriculum_day": 2, "topic": "T2", "score": 60, "brief_assessment": "basic"}
        ],
        "recommendations": ["Do more"]
    })

@patch("app.memory.session_store.session_store.get_session")
def test_successful_feedback(mock_get_session, mocks, completed_state):
    mock_get_session.return_value = completed_state
    
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    # LLM might return a hallucinated overall score (e.g., 99), but generator must override it with deterministic score.
    mocks["llm"].generate.return_value = _make_feedback_json(overall_score=99)
    
    feedback = asyncio.run(generator.generate_feedback("session-1"))
    
    # Deterministic calculation: (8+6)/2 = 7 -> 70
    assert feedback.overall_score == 70
    assert feedback.summary == "Good"
    assert len(feedback.curriculum_performance) == 2
    
    # Check Breeth was called
    mocks["breeth"].store_memory.assert_called_once()
    assert "Candidate scored 70/100" in mocks["breeth"].store_memory.call_args[1]["content"]

@patch("app.memory.session_store.session_store.get_session")
def test_active_session_rejected(mock_get_session, mocks, active_state):
    mock_get_session.return_value = active_state
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    with pytest.raises(FeedbackGenerationError, match="active"):
        asyncio.run(generator.generate_feedback("session-1"))

@patch("app.memory.session_store.session_store.get_session")
def test_missing_evaluations(mock_get_session, mocks, completed_state):
    completed_state.evaluations = []
    mock_get_session.return_value = completed_state
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    with pytest.raises(FeedbackGenerationError, match="no evaluations"):
        asyncio.run(generator.generate_feedback("session-1"))

@patch("app.memory.session_store.session_store.get_session")
def test_llm_failure(mock_get_session, mocks, completed_state):
    mock_get_session.return_value = completed_state
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    mocks["llm"].generate.side_effect = LLMServiceError("API down")
    
    with pytest.raises(FeedbackGenerationError, match="LLM failed"):
        asyncio.run(generator.generate_feedback("session-1"))

@patch("app.memory.session_store.session_store.get_session")
def test_malformed_llm_output(mock_get_session, mocks, completed_state):
    mock_get_session.return_value = completed_state
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    mocks["llm"].generate.return_value = "Not JSON"
    
    with pytest.raises(FeedbackGenerationError, match="malformed"):
        asyncio.run(generator.generate_feedback("session-1"))

@patch("app.memory.session_store.session_store.get_session")
def test_breeth_failure_does_not_break(mock_get_session, mocks, completed_state):
    mock_get_session.return_value = completed_state
    generator = FeedbackGenerator(mocks["curriculum"], mocks["llm"], mocks["breeth"])
    
    mocks["llm"].generate.return_value = _make_feedback_json()
    mocks["breeth"].store_memory.side_effect = Exception("Breeth down")
    
    # Should not raise exception
    feedback = asyncio.run(generator.generate_feedback("session-1"))
    assert feedback.overall_score == 70
