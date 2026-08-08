import pytest
from app.services.candidate_service import CandidateService, CandidateNotFoundError
from app.services.curriculum_service import CurriculumService
from app.services.interview_planner import InterviewPlanner, InsufficientTopicsError
from app.models.interview_plan import InterviewPlan

@pytest.fixture
def planner():
    return InterviewPlanner(CandidateService(), CurriculumService())

def test_plan_creation_valid_candidate(planner):
    # CAND-001 has 9 completed missions (days 7, 8, 10, 12, 16, 22, 23, 28, 31)
    plan = planner.generate_plan("CAND-001")
    
    assert isinstance(plan, InterviewPlan)
    assert plan.candidate_id == "CAND-001"
    assert plan.total_questions == 8
    assert len(plan.planned_questions) == 8
    assert len(plan.covered_days) >= 4

def test_skipped_topics_not_selected(planner):
    # CAND-001 skipped day 29, it should never appear in the plan
    plan = planner.generate_plan("CAND-001")
    for q in plan.planned_questions:
        assert q.curriculum_day != 29

def test_difficulty_assignment(planner):
    plan = planner.generate_plan("CAND-001")
    # In actual candidates.json for CAND-001:
    # day 12 has 4 attempts -> hard
    # day 10 has 2 attempts -> medium/hard
    # day 7 has 1 attempt -> medium
    for q in plan.planned_questions:
        if q.curriculum_day == 12:
            assert q.difficulty == "hard"
        elif q.curriculum_day == 10:
            assert q.difficulty == "medium/hard"
        elif q.curriculum_day == 7:
            assert q.difficulty == "medium"

def test_unknown_candidate(planner):
    with pytest.raises(CandidateNotFoundError):
        planner.generate_plan("UNKNOWN-123")

def test_insufficient_topics(monkeypatch, planner):
    # Mock candidate service to return only 2 completed missions
    def mock_get_completed(*args, **kwargs):
        return [
            {"day": 7, "passed": True, "attempts": 1},
            {"day": 8, "passed": True, "attempts": 1}
        ]
        
    monkeypatch.setattr(planner.candidate_service, "get_completed_missions", mock_get_completed)
    
    # We still need the candidate to exist for the initial fetch
    def mock_get_candidate(*args, **kwargs):
        return {"member": {"id": "CAND-MOCK"}}
        
    monkeypatch.setattr(planner.candidate_service, "get_candidate", mock_get_candidate)

    # With only 2 unique days, the planner should enforce the minimum 4 unique days rule
    with pytest.raises(InsufficientTopicsError, match="at least 4 are required"):
        planner.generate_plan("CAND-MOCK")
