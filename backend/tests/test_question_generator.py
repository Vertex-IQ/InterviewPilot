import pytest
import json
import asyncio
from unittest.mock import AsyncMock
from app.services.question_generator import QuestionGenerator, QuestionGenerationError
from app.services.curriculum_service import CurriculumService
from app.models.interview_plan import PlannedQuestion
from app.models.interview_question import InterviewQuestion
from app.core.llm import LLMService, LLMServiceError


@pytest.fixture
def curriculum_service():
    return CurriculumService()


@pytest.fixture
def planned_question():
    """A valid planned question for Day 12 (Prompt Engineering Fundamentals)."""
    return PlannedQuestion(
        question_number=1,
        curriculum_day=12,
        topic="Prompt Engineering Fundamentals",
        difficulty="hard",
    )


@pytest.fixture
def mock_llm_service():
    """An LLMService with a mocked generate method — no real API calls."""
    service = LLMService()
    service.generate = AsyncMock()
    return service


def _make_valid_response(question="Explain how chain-of-thought prompting improves LLM reasoning."):
    return json.dumps({
        "question": question,
        "learning_objective": "Understand zero-shot, few-shot, and chain-of-thought prompting",
        "question_type": "conceptual",
    })


# ────────────────────────────────────────────
# 1. Valid planned question → structured InterviewQuestion
# ────────────────────────────────────────────
def test_valid_question_generation(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    result = asyncio.run(generator.generate_question(planned_question))

    assert isinstance(result, InterviewQuestion)
    assert result.question == "Explain how chain-of-thought prompting improves LLM reasoning."


# ────────────────────────────────────────────
# 2. Curriculum information is included in the LLM prompt
# ────────────────────────────────────────────
def test_curriculum_info_in_prompt(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    asyncio.run(generator.generate_question(planned_question))

    # Inspect the prompt that was sent to the LLM
    prompt_sent = mock_llm_service.generate.call_args[0][0]
    assert "Prompt Engineering Fundamentals" in prompt_sent
    assert "zero-shot" in prompt_sent  # from curriculum objectives
    assert "chain-of-thought" in prompt_sent  # from curriculum objectives


# ────────────────────────────────────────────
# 3. Curriculum day is preserved
# ────────────────────────────────────────────
def test_curriculum_day_preserved(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    result = asyncio.run(generator.generate_question(planned_question))
    assert result.curriculum_day == 12


# ────────────────────────────────────────────
# 4. Topic is preserved
# ────────────────────────────────────────────
def test_topic_preserved(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    result = asyncio.run(generator.generate_question(planned_question))
    assert result.topic == "Prompt Engineering Fundamentals"


# ────────────────────────────────────────────
# 5. Difficulty is preserved
# ────────────────────────────────────────────
def test_difficulty_preserved(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    result = asyncio.run(generator.generate_question(planned_question))
    assert result.difficulty == "hard"


# ────────────────────────────────────────────
# 6. Generated question text is returned correctly
# ────────────────────────────────────────────
def test_question_text_returned(curriculum_service, planned_question, mock_llm_service):
    custom_q = "If you needed to evaluate three different system prompts, what methodology would you use?"
    mock_llm_service.generate.return_value = _make_valid_response(custom_q)
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    result = asyncio.run(generator.generate_question(planned_question))
    assert result.question == custom_q


# ────────────────────────────────────────────
# 7. Malformed LLM output is handled correctly
# ────────────────────────────────────────────
def test_malformed_llm_output(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = "This is not JSON at all!"
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    with pytest.raises(QuestionGenerationError, match="malformed output"):
        asyncio.run(generator.generate_question(planned_question))


# ────────────────────────────────────────────
# 8. LLM provider failure is handled correctly
# ────────────────────────────────────────────
def test_llm_failure_handled(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.side_effect = LLMServiceError("Provider is down")
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    with pytest.raises(QuestionGenerationError, match="LLM failed"):
        asyncio.run(generator.generate_question(planned_question))


# ────────────────────────────────────────────
# 9. No real API call occurs during tests
# ────────────────────────────────────────────
def test_no_real_api_call(curriculum_service, planned_question, mock_llm_service):
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    asyncio.run(generator.generate_question(planned_question))

    # The mock was called exactly once — proving no real HTTP call happened
    mock_llm_service.generate.assert_called_once()


# ────────────────────────────────────────────
# 10. Generator does not invent curriculum information
# ────────────────────────────────────────────
def test_no_invented_curriculum(curriculum_service, mock_llm_service):
    """
    Use a different day (Day 8 — Vector Databases Overview) and verify
    that the prompt contains Day 8's real objectives, not Day 12's.
    """
    planned_day8 = PlannedQuestion(
        question_number=2,
        curriculum_day=8,
        topic="Vector Databases Overview",
        difficulty="medium",
    )
    mock_llm_service.generate.return_value = json.dumps({
        "question": "What factors would you consider when choosing between a local and managed vector database?",
        "learning_objective": "Compare local and managed vector database solutions",
        "question_type": "conceptual",
    })
    generator = QuestionGenerator(curriculum_service, mock_llm_service)

    asyncio.run(generator.generate_question(planned_day8))

    prompt_sent = mock_llm_service.generate.call_args[0][0]
    # Day 8 objectives should be in the prompt
    assert "ChromaDB" in prompt_sent
    assert "Pinecone" in prompt_sent
    # Day 12 objectives should NOT be in the prompt
    assert "chain-of-thought" not in prompt_sent


# ────────────────────────────────────────────
# 11. Breeth memory is incorporated when available
# ────────────────────────────────────────────
def test_breeth_memory_used(curriculum_service, planned_question, mock_llm_service):
    from app.memory.breeth_memory import BreethMemoryService
    mock_breeth = AsyncMock(spec=BreethMemoryService)
    mock_breeth.retrieve_memories.return_value = [{"content": "Candidate struggled with few-shot prompting previously."}]
    
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service, mock_breeth)

    candidate_info = {"member": {"id": "CAND-001", "name": "Test User"}}
    asyncio.run(generator.generate_question(planned_question, candidate_info=candidate_info))

    prompt_sent = mock_llm_service.generate.call_args[0][0]
    assert "Candidate struggled with few-shot prompting previously" in prompt_sent


# ────────────────────────────────────────────
# 12. Breeth failure does not break generation
# ────────────────────────────────────────────
def test_breeth_failure_handled_gracefully(curriculum_service, planned_question, mock_llm_service):
    from app.memory.breeth_memory import BreethMemoryService
    mock_breeth = AsyncMock(spec=BreethMemoryService)
    mock_breeth.retrieve_memories.side_effect = Exception("Breeth API down")
    
    mock_llm_service.generate.return_value = _make_valid_response()
    generator = QuestionGenerator(curriculum_service, mock_llm_service, mock_breeth)

    candidate_info = {"member": {"id": "CAND-001", "name": "Test User"}}
    result = asyncio.run(generator.generate_question(planned_question, candidate_info=candidate_info))

    # Should still succeed using just curriculum/candidate context
    assert result.question == "Explain how chain-of-thought prompting improves LLM reasoning."
