import pytest
import json
import asyncio
from unittest.mock import AsyncMock
from app.services.answer_evaluator import AnswerEvaluator, AnswerEvaluationError
from app.services.curriculum_service import CurriculumService
from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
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
        topic="Prompt Engineering",
        difficulty="medium",
        question="What is few-shot prompting?",
        learning_objective="Understand few-shot prompting.",
        question_type="conceptual"
    )

def _make_eval_response(score=8, understanding="good", strengths=None, weaknesses=None, misconceptions=None, needs_follow_up=False):
    return json.dumps({
        "score": score,
        "understanding": understanding,
        "strengths": strengths or ["Good explanation of giving examples."],
        "weaknesses": weaknesses or [],
        "misconceptions": misconceptions or [],
        "needs_follow_up": needs_follow_up
    })

def test_strong_answer(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response(score=10, understanding="strong")
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    result = asyncio.run(evaluator.evaluate_answer(sample_question, "Few-shot prompting is providing a few examples to the LLM to steer its output format and reasoning."))
    
    assert result.score == 10
    assert result.understanding == "strong"
    assert result.needs_follow_up is False

def test_partially_correct_answer(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response(
        score=5, understanding="basic", weaknesses=["Missed why it is useful"], needs_follow_up=True
    )
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    result = asyncio.run(evaluator.evaluate_answer(sample_question, "It means you prompt it a few times."))
    
    assert result.score == 5
    assert result.understanding == "basic"
    assert "Missed why it is useful" in result.weaknesses
    assert result.needs_follow_up is True

def test_incorrect_answer(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response(
        score=1, understanding="poor", misconceptions=["Thinks it means retraining the model"], needs_follow_up=True
    )
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    result = asyncio.run(evaluator.evaluate_answer(sample_question, "It is when you retrain the LLM with a few shots of data."))
    
    assert result.score == 1
    assert result.understanding == "poor"
    assert "Thinks it means retraining the model" in result.misconceptions
    assert result.needs_follow_up is True

def test_no_misconception_returns_empty_list(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response(misconceptions=[])
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    result = asyncio.run(evaluator.evaluate_answer(sample_question, "Valid answer."))
    
    assert result.misconceptions == []

def test_curriculum_objective_in_prompt(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response()
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    asyncio.run(evaluator.evaluate_answer(sample_question, "An answer"))
    
    prompt = mock_llm_service.generate.call_args[0][0]
    assert "Understand few-shot prompting." in prompt

def test_malformed_llm_output(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = "This is not valid json."
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    with pytest.raises(AnswerEvaluationError, match="malformed output"):
        asyncio.run(evaluator.evaluate_answer(sample_question, "An answer"))

def test_score_outside_range(curriculum_service, mock_llm_service, sample_question):
    # Testing that pydantic model catches out of range score
    mock_llm_service.generate.return_value = _make_eval_response(score=11)
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    with pytest.raises(AnswerEvaluationError):
        asyncio.run(evaluator.evaluate_answer(sample_question, "An answer"))

def test_llm_failure_handled(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.side_effect = LLMServiceError("API down")
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    with pytest.raises(AnswerEvaluationError, match="LLM failed"):
        asyncio.run(evaluator.evaluate_answer(sample_question, "An answer"))

def test_no_real_llm_call(curriculum_service, mock_llm_service, sample_question):
    mock_llm_service.generate.return_value = _make_eval_response()
    evaluator = AnswerEvaluator(curriculum_service, mock_llm_service)
    
    asyncio.run(evaluator.evaluate_answer(sample_question, "An answer"))
    mock_llm_service.generate.assert_called_once()
