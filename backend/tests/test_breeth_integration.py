"""
Focused tests for Breeth memory integration within the interview orchestrator.
All tests mock the Breeth dependency — no real Breeth calls.
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock

from app.services.interview_service import InterviewOrchestrator, InterviewOrchestrationError
from app.memory.session_store import session_store
from app.models.interview_plan import InterviewPlan, PlannedQuestion
from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
from app.models.follow_up_question import FollowUpQuestion


@pytest.fixture(autouse=True)
def clear_sessions():
    session_store.clear_sessions()


def _build_orchestrator(breeth_enabled=True, breeth_memories=None, breeth_fail=False):
    """Factory to build an orchestrator with configurable Breeth behavior."""
    candidate_service = MagicMock()
    candidate_service.get_candidate.return_value = {"id": "CAND-001", "member": {"id": "CAND-001", "name": "Test"}}

    curriculum_service = MagicMock()

    planner = MagicMock()
    plan = InterviewPlan(
        candidate_id="CAND-001",
        planned_questions=[
            PlannedQuestion(question_number=1, curriculum_day=1, topic="Embeddings", difficulty="medium"),
            PlannedQuestion(question_number=2, curriculum_day=2, topic="RAG", difficulty="hard"),
        ],
        total_questions=2,
        covered_days=[1, 2],
    )
    planner.generate_plan.return_value = plan

    question_gen = AsyncMock()
    question_gen.generate_question.return_value = InterviewQuestion(
        question_number=1, curriculum_day=1, topic="Embeddings", difficulty="medium",
        question="What are embeddings?", learning_objective="Understand embeddings", question_type="conceptual",
    )

    evaluator = AsyncMock()

    follow_up_gen = AsyncMock()

    breeth_service = AsyncMock()
    breeth_service.enabled = breeth_enabled

    if breeth_fail:
        breeth_service.retrieve_memories.side_effect = Exception("Breeth is down")
        breeth_service.store_strength.side_effect = Exception("Breeth is down")
        breeth_service.store_weakness.side_effect = Exception("Breeth is down")
        breeth_service.store_misconception.side_effect = Exception("Breeth is down")
        breeth_service.store_memory.side_effect = Exception("Breeth is down")
    elif breeth_memories is not None:
        breeth_service.retrieve_memories.return_value = breeth_memories
    else:
        breeth_service.retrieve_memories.return_value = []

    orch = InterviewOrchestrator(
        candidate_service=candidate_service,
        curriculum_service=curriculum_service,
        interview_planner=planner,
        question_generator=question_gen,
        answer_evaluator=evaluator,
        follow_up_generator=follow_up_gen,
        breeth_service=breeth_service,
    )
    return orch, breeth_service


# ─── 1. Memory retrieval at interview start ───

def test_memory_retrieved_on_start():
    """Breeth memories are retrieved and stored on the session state at interview start."""
    memories = [
        {"content": "Previously struggled with cosine similarity."},
        {"content": "Strong understanding of word2vec."},
    ]
    orch, breeth = _build_orchestrator(breeth_memories=memories)

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    breeth.retrieve_memories.assert_called_once()
    state = session_store.get_session("s1")
    assert len(state.candidate_memory) == 2
    assert "cosine similarity" in state.candidate_memory[0]


def test_memory_empty_on_new_candidate():
    """Interview starts successfully even when no prior memories exist."""
    orch, breeth = _build_orchestrator(breeth_memories=[])

    result = asyncio.run(orch.start_interview("s1", "CAND-001"))

    assert result == "What are embeddings?"
    state = session_store.get_session("s1")
    assert state.candidate_memory == []


def test_memory_retrieval_failure_does_not_break_start():
    """If Breeth is down during retrieval, interview still starts."""
    orch, breeth = _build_orchestrator(breeth_fail=True)

    result = asyncio.run(orch.start_interview("s1", "CAND-001"))

    assert result == "What are embeddings?"
    state = session_store.get_session("s1")
    assert state.candidate_memory == []  # graceful fallback


def test_memory_not_retrieved_when_disabled():
    """When Breeth is disabled, no retrieval call is made."""
    orch, breeth = _build_orchestrator(breeth_enabled=False)

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    breeth.retrieve_memories.assert_not_called()


# ─── 2. Memory storage after evaluation ───

def test_insights_stored_after_evaluation():
    """Strengths, weaknesses, and misconceptions are stored to Breeth after evaluation."""
    orch, breeth = _build_orchestrator()

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    # Set up evaluation with meaningful insights
    orch.answer_evaluator.evaluate_answer.return_value = AnswerEvaluation(
        score=6, understanding="good",
        strengths=["Good grasp of embedding dimensions"],
        weaknesses=["Missed cosine vs dot product distinction"],
        misconceptions=["Confused L2 with cosine distance"],
        needs_follow_up=False,
    )
    orch.question_generator.generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="RAG", difficulty="hard",
        question="What is RAG?", learning_objective="Understand RAG", question_type="conceptual",
    )

    asyncio.run(orch.process_answer("s1", "Embeddings are vectors..."))

    breeth.store_strength.assert_called_once()
    breeth.store_weakness.assert_called_once()
    breeth.store_misconception.assert_called_once()


def test_storage_failure_does_not_break_evaluation():
    """If Breeth fails during storage, the answer is still processed."""
    orch, breeth = _build_orchestrator(breeth_fail=True)

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    orch.answer_evaluator.evaluate_answer.return_value = AnswerEvaluation(
        score=8, understanding="strong",
        strengths=["Good answer"],
        weaknesses=[],
        misconceptions=[],
        needs_follow_up=False,
    )
    orch.question_generator.generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="RAG", difficulty="hard",
        question="What is RAG?", learning_objective="Understand RAG", question_type="conceptual",
    )

    result = asyncio.run(orch.process_answer("s1", "Good answer"))
    assert result["reply"] == "What is RAG?"
    assert result["done"] is False


# ─── 3. Final summary storage on completion ───

def test_final_summary_stored_on_completion():
    """When the interview completes, a summary is stored to Breeth."""
    orch, breeth = _build_orchestrator()

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    # No follow-up evaluation
    orch.answer_evaluator.evaluate_answer.return_value = AnswerEvaluation(
        score=9, understanding="strong",
        strengths=["Excellent embedding knowledge"],
        weaknesses=[],
        misconceptions=[],
        needs_follow_up=False,
    )
    orch.question_generator.generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="RAG", difficulty="hard",
        question="What is RAG?", learning_objective="Understand RAG", question_type="conceptual",
    )

    # Answer Q1 → advance to Q2
    asyncio.run(orch.process_answer("s1", "Answer Q1"))

    # Answer Q2 → complete
    result = asyncio.run(orch.process_answer("s1", "Answer Q2"))

    assert result["done"] is True

    # Verify final summary was stored
    # store_memory should have been called for the interview_summary
    summary_calls = [
        call for call in breeth.store_memory.call_args_list
        if call.kwargs.get("memory_type") == "interview_summary"
    ]
    assert len(summary_calls) == 1
    assert "CAND-001" in str(summary_calls[0])


def test_final_summary_failure_does_not_crash():
    """If Breeth fails during final summary storage, interview still completes."""
    orch, breeth = _build_orchestrator(breeth_fail=True)

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    orch.answer_evaluator.evaluate_answer.return_value = AnswerEvaluation(
        score=10, understanding="strong",
        strengths=[], weaknesses=[], misconceptions=[],
        needs_follow_up=False,
    )
    orch.question_generator.generate_question.return_value = InterviewQuestion(
        question_number=2, curriculum_day=2, topic="RAG", difficulty="hard",
        question="What is RAG?", learning_objective="Understand RAG", question_type="conceptual",
    )

    asyncio.run(orch.process_answer("s1", "Answer Q1"))
    result = asyncio.run(orch.process_answer("s1", "Answer Q2"))

    assert result["done"] is True  # no crash


# ─── 4. Candidate memory is available in session state ───

def test_candidate_memory_on_state():
    """The candidate_memory field is populated and available on the session state."""
    memories = [{"content": "Previously excelled at NLP tasks."}]
    orch, _ = _build_orchestrator(breeth_memories=memories)

    asyncio.run(orch.start_interview("s1", "CAND-001"))

    state = session_store.get_session("s1")
    assert state.candidate_memory == ["Previously excelled at NLP tasks."]
    # Verify other state fields are still intact
    assert state.candidate_id == "CAND-001"
    assert state.status == "active"
    assert state.question_count == 1
