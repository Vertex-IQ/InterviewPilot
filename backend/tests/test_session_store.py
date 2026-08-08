import pytest
from app.memory.session_store import SessionStore, InterviewState

def test_create_session():
    store = SessionStore()
    state = store.create_session("session-1", "CAND-001", {"name": "Test"})
    assert state.session_id == "session-1"
    assert store.session_exists("session-1")

def test_create_duplicate_session():
    store = SessionStore()
    store.create_session("session-1", "CAND-001", {"name": "Test"})
    with pytest.raises(ValueError):
        store.create_session("session-1", "CAND-001", {"name": "Test"})

def test_get_session():
    store = SessionStore()
    store.create_session("session-1", "CAND-001", {"name": "Test"})
    state = store.get_session("session-1")
    assert state is not None
    assert state.session_id == "session-1"
    
def test_get_missing_session():
    store = SessionStore()
    assert store.get_session("missing") is None

def test_update_session():
    store = SessionStore()
    state = store.create_session("session-1", "CAND-001", {"name": "Test"})
    state.done_status = True
    store.update_session(state)
    
    retrieved = store.get_session("session-1")
    assert retrieved.done_status is True

def test_update_missing_session():
    store = SessionStore()
    state = InterviewState(session_id="missing", candidate_id="CAND-MISSING", candidate={})
    with pytest.raises(KeyError):
        store.update_session(state)

def test_delete_session():
    store = SessionStore()
    store.create_session("session-1", "CAND-001", {"name": "Test"})
    store.delete_session("session-1")
    assert not store.session_exists("session-1")

def test_clear_sessions():
    store = SessionStore()
    store.create_session("session-1", "CAND-001", {"name": "Test"})
    store.create_session("session-2", "CAND-002", {"name": "Test"})
    store.clear_sessions()
    assert not store.session_exists("session-1")
    assert not store.session_exists("session-2")
