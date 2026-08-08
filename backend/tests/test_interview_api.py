import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.interview import InterviewResponse, InterviewFeedback
from app.memory.session_store import session_store

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_store():
    # Clear the session store before each test to ensure isolation
    session_store.clear_sessions()
    yield

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "API is running successfully"}

def test_start_interview():
    response = client.post(
        "/api/interview",
        json={
            "sessionId": "session-new",
            "candidate": {"member": {"name": "Test Candidate"}}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Welcome. Let's begin your interview."
    assert data["done"] is False
    assert "feedback" not in data or data["feedback"] is None
    
    assert session_store.session_exists("session-new")

def test_start_duplicate_session():
    client.post(
        "/api/interview",
        json={"sessionId": "session-dup", "candidate": {}}
    )
    response = client.post(
        "/api/interview",
        json={"sessionId": "session-dup", "candidate": {}}
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]

def test_continue_interview():
    client.post(
        "/api/interview",
        json={"sessionId": "session-cont", "candidate": {}}
    )
    
    response = client.post(
        "/api/interview",
        json={
            "sessionId": "session-cont",
            "message": "Here is my answer to the question."
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Response received. Interview logic will be connected in the next step."
    
    state = session_store.get_session("session-cont")
    assert len(state.conversation_history) == 1
    assert state.conversation_history[0].content == "Here is my answer to the question."

def test_continue_unknown_session():
    response = client.post(
        "/api/interview",
        json={
            "sessionId": "session-unknown",
            "message": "Hello?"
        }
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_missing_session_id():
    response = client.post(
        "/api/interview",
        json={
            "message": "Here is my answer to the question."
        }
    )
    assert response.status_code == 422 # FastAPI validation error for missing required field

def test_invalid_request_no_message_or_candidate():
    response = client.post(
        "/api/interview",
        json={
            "sessionId": "session-invalid"
        }
    )
    assert response.status_code == 422 # Pydantic model validator error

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
