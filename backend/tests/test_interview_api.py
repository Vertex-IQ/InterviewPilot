import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
from app.models.interview import InterviewResponse, InterviewFeedback
from app.memory.session_store import session_store
from app.services.interview_service import InterviewOrchestrator
from app.api.dependencies import get_current_candidate
from app.models.user import UserInDB, Role

def override_get_current_candidate():
    return UserInDB(id="USR-123", name="Test Candidate", email="candidate@example.com", role=Role.CANDIDATE, password_hash="hash", created_at="2026-01-01T00:00:00Z")

app.dependency_overrides[get_current_candidate] = override_get_current_candidate

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_store():
    # Clear the session store before each test to ensure isolation
    session_store.clear_sessions()
    yield

# ─── Pydantic model tests (no backend dependencies) ───

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "API is running successfully"}

def test_missing_session_id():
    response = client.post(
        "/api/interview",
        json={
            "message": "Here is my answer to the question."
        }
    )
    assert response.status_code == 422  # FastAPI validation error for missing required field

def test_invalid_request_no_message_or_candidate():
    response = client.post(
        "/api/interview",
        json={
            "sessionId": "session-invalid"
        }
    )
    assert response.status_code == 422  # Pydantic model validator error

def test_response_structure_for_done():
    # Test the Pydantic model itself directly to ensure it validates the feedback structure
    response = InterviewResponse(
        reply="Interview completed.",
        done=True,
        feedback=InterviewFeedback(
            summary="Good job",
            strengths=["Python"],
            gaps=["Docker"],
            next=["Learn Docker"]
        )
    )
    assert response.done is True
    assert response.feedback.summary == "Good job"
    assert len(response.feedback.strengths) == 1

# ─── Integration tests with mocked orchestrator ───

def test_start_interview():
    with patch("app.api.interview.InterviewOrchestrator") as MockOrch:
        mock_orch = AsyncMock(spec=InterviewOrchestrator)
        mock_orch.start_interview.return_value = "What is embeddings?"
        MockOrch.return_value = mock_orch

        response = client.post(
            "/api/interview",
            json={
                "sessionId": "session-new",
                "candidate": {"id": "CAND-001", "member": {"name": "Test Candidate"}}
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["reply"] == "What is embeddings?"
        assert data["done"] is False

def test_start_duplicate_session():
    with patch("app.api.interview.InterviewOrchestrator") as MockOrch:
        mock_orch = AsyncMock(spec=InterviewOrchestrator)
        from app.services.interview_service import InterviewOrchestrationError
        mock_orch.start_interview.side_effect = InterviewOrchestrationError("Session session-dup already exists.")
        MockOrch.return_value = mock_orch

        response = client.post(
            "/api/interview",
            json={"sessionId": "session-dup", "candidate": {"id": "CAND-001"}}
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

def test_continue_interview():
    with patch("app.api.interview.InterviewOrchestrator") as MockOrch:
        mock_orch = AsyncMock(spec=InterviewOrchestrator)
        mock_orch.process_answer.return_value = {"reply": "Follow-up question", "done": False}
        MockOrch.return_value = mock_orch

        response = client.post(
            "/api/interview",
            json={
                "sessionId": "session-cont",
                "message": "Here is my answer to the question."
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["reply"] == "Follow-up question"
        assert data["done"] is False

def test_continue_unknown_session():
    with patch("app.api.interview.InterviewOrchestrator") as MockOrch:
        mock_orch = AsyncMock(spec=InterviewOrchestrator)
        from app.services.interview_service import InterviewOrchestrationError
        mock_orch.process_answer.side_effect = InterviewOrchestrationError("Session session-unknown not found.")
        MockOrch.return_value = mock_orch

        response = client.post(
            "/api/interview",
            json={
                "sessionId": "session-unknown",
                "message": "Hello?"
            }
        )
        assert response.status_code == 400
        assert "not found" in response.json()["detail"]
