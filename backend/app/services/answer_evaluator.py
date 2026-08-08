import json
import logging
from typing import Any, Dict, Optional
from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
from app.core.llm import LLMService, LLMServiceError
from app.services.curriculum_service import CurriculumService

logger = logging.getLogger(__name__)

class AnswerEvaluationError(Exception):
    """Exception raised when answer evaluation fails."""
    pass

class AnswerEvaluator:
    """
    Evaluates a candidate's answer to an interview question against the curriculum objective.
    """

    def __init__(self, curriculum_service: CurriculumService, llm_service: LLMService):
        self.curriculum_service = curriculum_service
        self.llm_service = llm_service

    def _get_curriculum_context(self, day_number: int) -> Dict[str, Any]:
        """Fetches and structures the curriculum context for a given day."""
        day_data = self.curriculum_service.get_day(day_number)
        return {
            "day": day_data.get("day"),
            "title": day_data.get("title", ""),
            "objectives": day_data.get("objectives", []),
        }

    def _build_prompt(
        self,
        question: InterviewQuestion,
        candidate_answer: str,
        curriculum_context: Dict[str, Any],
    ) -> str:
        """Builds the LLM prompt for evaluating a candidate's answer."""
        
        rubric = """
0-2: Incorrect answer or almost no understanding.
3-4: Limited/basic understanding with significant gaps.
5-6: Partially correct understanding with noticeable gaps.
7-8: Good technical understanding with minor omissions.
9: Very strong answer with accurate reasoning and good depth.
10: Excellent answer demonstrating deep understanding, accurate reasoning, strong technical depth, and appropriate examples where relevant.
        """

        prompt = f"""You are a fair but rigorous senior technical interviewer evaluating a candidate's answer.

Interview Question:
{question.question}

Curriculum Topic:
{question.topic} (Day {question.curriculum_day}: {curriculum_context.get("title", "")})

Primary Learning Objective being assessed:
{question.learning_objective}

Candidate's Answer:
{candidate_answer}

Evaluation Rubric:
{rubric}

Instructions:
- Evaluate the technical correctness, conceptual understanding, reasoning, and completeness of the candidate's answer against the learning objective.
- Do NOT evaluate based only on keywords. Accept alternative correct explanations.
- Do not assume facts or experience the candidate did not provide.
- Do not invent missing information.
- Distinguish missing detail from genuine incorrect information.
- Identify only genuine technical misconceptions. If none exist, return an empty list for misconceptions.
- 'strengths' should be concrete things the candidate did correctly, not generic praise.
- 'weaknesses' should be meaningful gaps related to the learning objective.
- Set 'needs_follow_up' to true ONLY if the answer contains incomplete understanding, an important misconception, weak reasoning, a critical missing concept, or ambiguous explanations requiring clarification. Set it to false if the answer is sufficiently complete and accurate.

Respond in valid JSON matching exactly this schema:
{{
  "score": <int between 0 and 10>,
  "understanding": "<poor|basic|good|strong>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "weaknesses": ["<weakness 1>"],
  "misconceptions": ["<misconception 1>"],
  "needs_follow_up": <boolean>
}}

Return ONLY the JSON object. No markdown, no explanation, no extra text.
"""
        return prompt

    async def evaluate_answer(
        self,
        question: InterviewQuestion,
        candidate_answer: str,
    ) -> AnswerEvaluation:
        """
        Evaluates a candidate's answer using the LLM.
        """
        try:
            curriculum_context = self._get_curriculum_context(question.curriculum_day)
        except Exception as e:
            raise AnswerEvaluationError(f"Failed to load curriculum context: {e}")

        prompt = self._build_prompt(question, candidate_answer, curriculum_context)

        try:
            raw_response = await self.llm_service.generate(prompt)
        except LLMServiceError as e:
            raise AnswerEvaluationError(f"LLM failed to evaluate answer: {e}")

        try:
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()

            parsed = json.loads(cleaned)
            return AnswerEvaluation(**parsed)
        except (json.JSONDecodeError, ValueError, TypeError) as e:
            raise AnswerEvaluationError(
                f"LLM returned malformed output that could not be parsed: {e}"
            )
