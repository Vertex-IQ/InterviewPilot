import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock

from app.services.interview_service import InterviewOrchestrator, InterviewOrchestrationError
from app.memory.session_store import session_store
from app.models.interview_plan import InterviewPlan, PlannedQuestion
from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
from app.models.follow_up_question import FollowUpQuestion
from app.core.config import settings

@pytest.fixture(autouse=True)
def clear_sessions():
    session_store.clear_sessions()
    # Reset MAX_FOLLOWUPS_PER_QUESTION for test determinism
    settings.MAX_FOLLOWUPS_PER_QUESTION = 2

@pytest.fixture
def mocks():
    candidate_service = MagicMock()
    candidate_service.get_candidate.return_value = {"id": "CAND-123", "name": "Test"}
    
    curriculum_service = MagicMock()
    
    # Mock planner returning a tiny 2-question plan
    planner = MagicMock()
    plan = InterviewPlan(
        candidate_id="CAND-123",
        planned_questions=[
            PlannedQuestion(question_number=1, curriculum_day=1, topic="T1", difficulty="medium"),
            PlannedQuestion(question_number=2, curriculum_day=2, topic="T2", difficulty="hard"),
        ],
        total_questions=2,
        covered_days=[1, 2]
    )
    planner.generate_plan.return_value = plan
    
    question_gen = AsyncMock()
    question_gen.generate_question.return_value = InterviewQuestion(
        question_number=1, curriculum_day=1, topic="T1", difficulty="medium",
        question="What is T1?", learning_objective="L1", question_type="conceptual"
    )
    
    evaluator = AsyncMock()
    
    follow_up_gen = AsyncMock()
    
    breeth_service = AsyncMock()
    breeth_service.enabled = True
    
    return {
        "candidate": candidate_service,
        "curriculum": curriculum_service,
        "planner": planner,
        "question_gen": question_gen,
        "evaluator": evaluator,
        "follow_up_gen": follow_up_gen,
        "breeth": breeth_service
    }

@pytest.fixture
def orchestrator(mocks):
    return InterviewOrchestrator(
        candidate_service=mocks["candidate"],
        curriculum_service=mocks["curriculum"],
        interview_planner=mocks["planner"],
        question_generator=mocks["question_gen"],
        answer_evaluator=mocks["evaluator"],
        follow_up_generator=mocks["follow_up_gen"],
        breeth_service=mocks["breeth"]
    )

def test_start_interview_success(orchestrator):
    result = asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    assert result == "What is T1?"
    
    state = session_store.get_session("session-1")
    assert state is not None
    assert state.status == "active"
    assert state.question_count == 1
    assert state.current_question == "What is T1?"

def test_start_interview_duplicate_session(orchestrator):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    with pytest.raises(InterviewOrchestrationError, match="already exists"):
        asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))

def test_process_answer_no_follow_up_advances(orchestrator, mocks):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    
    # Mock strong evaluation (no follow-up)
    mocks["evaluator"].evaluate_answer.return_value = AnswerEvaluation(
        score=10, understanding="strong", strengths=[], weaknesses=[], misconceptions=[], needs_follow_up=False
    )
    
    # Mock the 2nd generated question
    mocks["question_gen"].generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="T2", difficulty="hard",
        question="What is T2?", learning_objective="L2", question_type="conceptual"
    )

    result = asyncio.run(orchestrator.process_answer("session-1", "A great answer"))
    assert result["reply"] == "What is T2?"
    assert result["done"] is False
    
    state = session_store.get_session("session-1")
    assert state.current_planned_index == 1
    assert state.follow_up_count == 0

def test_process_answer_needs_follow_up(orchestrator, mocks):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    
    # Mock weak evaluation
    mocks["evaluator"].evaluate_answer.return_value = AnswerEvaluation(
        score=4, understanding="basic", strengths=[], weaknesses=[], misconceptions=[], needs_follow_up=True
    )
    
    # Mock the follow-up question
    mocks["follow_up_gen"].generate_follow_up.return_value = FollowUpQuestion(
        should_follow_up=True, question="Can you clarify T1?", reason="weakness", difficulty="medium"
    )

    result = asyncio.run(orchestrator.process_answer("session-1", "A weak answer"))
    assert result["reply"] == "Can you clarify T1?"
    assert result["done"] is False
    
    state = session_store.get_session("session-1")
    assert state.current_planned_index == 0
    assert state.follow_up_count == 1

def test_process_answer_completion(orchestrator, mocks):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    
    # Answer Q1 (no follow-up)
    mocks["evaluator"].evaluate_answer.return_value = AnswerEvaluation(
        score=10, understanding="strong", strengths=[], weaknesses=[], misconceptions=[], needs_follow_up=False
    )
    mocks["question_gen"].generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="T2", difficulty="hard",
        question="What is T2?", learning_objective="L2", question_type="conceptual"
    )
    asyncio.run(orchestrator.process_answer("session-1", "Answer to Q1"))
    
    # Answer Q2 (no follow-up) -> Completes the interview since plan only has 2 questions
    result = asyncio.run(orchestrator.process_answer("session-1", "Answer to Q2"))
    assert result["done"] is True
    assert "concludes" in result["reply"]
    
    state = session_store.get_session("session-1")
    assert state.status == "completed"
    assert state.completed_at is not None

def test_max_follow_up_limit(orchestrator, mocks):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    
    # Always returning a weak evaluation needing follow-up
    mocks["evaluator"].evaluate_answer.return_value = AnswerEvaluation(
        score=2, understanding="poor", strengths=[], weaknesses=[], misconceptions=[], needs_follow_up=True
    )
    mocks["follow_up_gen"].generate_follow_up.return_value = FollowUpQuestion(
        should_follow_up=True, question="Follow up", reason="weakness", difficulty="medium"
    )
    mocks["question_gen"].generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="T2", difficulty="hard",
        question="What is T2?", learning_objective="L2", question_type="conceptual"
    )

    # 1st follow-up
    res1 = asyncio.run(orchestrator.process_answer("session-1", "bad"))
    assert res1["reply"] == "Follow up"
    
    # 2nd follow-up
    res2 = asyncio.run(orchestrator.process_answer("session-1", "still bad"))
    assert res2["reply"] == "Follow up"
    
    # 3rd time (Hits MAX=2) - should advance to Q2
    res3 = asyncio.run(orchestrator.process_answer("session-1", "still bad"))
    assert res3["reply"] == "What is T2?"
    
    state = session_store.get_session("session-1")
    assert state.current_planned_index == 1
    assert state.follow_up_count == 0

def test_breeth_graceful_failure(orchestrator, mocks):
    asyncio.run(orchestrator.start_interview("session-1", "CAND-123"))
    
    mocks["evaluator"].evaluate_answer.return_value = AnswerEvaluation(
        score=10, understanding="strong", strengths=["good thing"], weaknesses=[], misconceptions=[], needs_follow_up=False
    )
    mocks["question_gen"].generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="T2", difficulty="hard",
        question="What is T2?", learning_objective="L2", question_type="conceptual"
    )
    
    # Force Breeth to fail
    mocks["breeth"].store_strength.side_effect = Exception("Breeth down")
    
    # Should NOT raise error, just log and continue
    res = asyncio.run(orchestrator.process_answer("session-1", "Answer"))
    assert res["reply"] == "What is T2?"
