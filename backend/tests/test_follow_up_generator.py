import pytest
import json
import asyncio
from unittest.mock import AsyncMock
from app.services.follow_up_generator import FollowUpGenerator, FollowUpGenerationError
from app.services.curriculum_service import CurriculumService
from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
from app.models.follow_up_question import FollowUpQuestion
from app.core.llm import LLMService, LLMServiceError

@pytest.fixture
def curriculum_service():
    return CurriculumService()

@pytest.fixture
def mock_llm_service():
    service = LLMService()
    service.generate = AsyncMock()
    return service

@pytest.fixture
def sample_question():
    return InterviewQuestion(
        question_number=1,
        curriculum_day=12,
        topic="Prompt Engineering Fundamentals",
        difficulty="hard",
        question="Explain chain-of-thought prompting.",
        learning_objective="Understand CoT.",
        question_type="conceptual"
    )

@pytest.fixture
def sample_eval_weak():
    return AnswerEvaluation(
        score=4,
        understanding="basic",
        strengths=["Knew it involved thinking"],
        weaknesses=["Failed to explain how to elicit it"],
        misconceptions=[],
        needs_follow_up=True
    )

@pytest.fixture
def sample_eval_strong():
    return AnswerEvaluation(
        score=10,
        understanding="strong",
        strengths=["Perfect explanation"],
        weaknesses=[],
        misconceptions=[],
        needs_follow_up=False
    )

def _make_follow_up_response(should_follow_up=True, question="How do you trigger CoT?", reason="Probing weakness", difficulty="hard"):
    return json.dumps({
        "should_follow_up": should_follow_up,
        "question": question if should_follow_up else None,
        "reason": reason,
        "difficulty": difficulty
    })

def test_needs_follow_up_false_fast_exit(curriculum_service, mock_llm_service, sample_question, sample_eval_strong):
    generator = FollowUpGenerator(curriculum_service, mock_llm_service)
    result = asyncio.run(generator.generate_follow_up(sample_question, "Perfect answer.", sample_eval_strong))
    
    assert result.should_follow_up is False
    assert result.question is None
    # Ensure we didn't call the LLM unnecessarily
    mock_llm_service.generate.assert_not_called()

def test_needs_follow_up_true_generates_question(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    mock_llm_service.generate.return_value = _make_follow_up_response()
    generator = FollowUpGenerator(curriculum_service, mock_llm_service)
    
    result = asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak))
    
    assert result.should_follow_up is True
    assert result.question == "How do you trigger CoT?"
    assert result.curriculum_day == sample_question.curriculum_day
    assert result.topic == sample_question.topic

def test_prompt_includes_context(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    mock_llm_service.generate.return_value = _make_follow_up_response()
    generator = FollowUpGenerator(curriculum_service, mock_llm_service)
    
    asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak))
    
    prompt = mock_llm_service.generate.call_args[0][0]
    assert sample_question.question in prompt
    assert "Weak answer." in prompt
    assert "Failed to explain how to elicit it" in prompt

def test_breeth_memory_used(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    from app.memory.breeth_memory import BreethMemoryService
    mock_breeth = AsyncMock(spec=BreethMemoryService)
    mock_breeth.retrieve_memories.return_value = [{"content": "Struggles with examples."}]
    mock_llm_service.generate.return_value = _make_follow_up_response()
    
    generator = FollowUpGenerator(curriculum_service, mock_llm_service, mock_breeth)
    candidate_info = {"member": {"id": "CAND-001"}}
    asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak, candidate_info=candidate_info))
    
    prompt = mock_llm_service.generate.call_args[0][0]
    assert "Struggles with examples." in prompt

def test_breeth_failure_handled_gracefully(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    from app.memory.breeth_memory import BreethMemoryService
    mock_breeth = AsyncMock(spec=BreethMemoryService)
    mock_breeth.retrieve_memories.side_effect = Exception("Breeth API down")
    mock_llm_service.generate.return_value = _make_follow_up_response()
    
    generator = FollowUpGenerator(curriculum_service, mock_llm_service, mock_breeth)
    candidate_info = {"member": {"id": "CAND-001"}}
    result = asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak, candidate_info=candidate_info))
    
    assert result.should_follow_up is True

def test_llm_failure_handled(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    mock_llm_service.generate.side_effect = LLMServiceError("API down")
    generator = FollowUpGenerator(curriculum_service, mock_llm_service)
    
    with pytest.raises(FollowUpGenerationError, match="LLM failed"):
        asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak))

def test_malformed_llm_output(curriculum_service, mock_llm_service, sample_question, sample_eval_weak):
    mock_llm_service.generate.return_value = "Not JSON"
    generator = FollowUpGenerator(curriculum_service, mock_llm_service)
    
    with pytest.raises(FollowUpGenerationError, match="malformed output"):
        asyncio.run(generator.generate_follow_up(sample_question, "Weak answer.", sample_eval_weak))
