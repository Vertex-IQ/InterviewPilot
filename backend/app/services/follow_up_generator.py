import json
import logging
from typing import Any, Dict, Optional

from app.models.interview_question import InterviewQuestion
from app.models.answer_evaluation import AnswerEvaluation
from app.models.follow_up_question import FollowUpQuestion
from app.services.curriculum_service import CurriculumService
from app.core.llm import LLMService, LLMServiceError
from app.memory.breeth_memory import BreethMemoryService

logger = logging.getLogger(__name__)

class FollowUpGenerationError(Exception):
    pass

class FollowUpGenerator:
    """
    Generates an adaptive follow-up question based on the candidate's answer and evaluation.
    """
    def __init__(
        self,
        curriculum_service: CurriculumService,
        llm_service: LLMService,
        breeth_service: Optional[BreethMemoryService] = None,
    ):
        self.curriculum_service = curriculum_service
        self.llm_service = llm_service
        self.breeth_service = breeth_service

    def _get_curriculum_context(self, day_number: int) -> Dict[str, Any]:
        day_data = self.curriculum_service.get_day(day_number)
        return {
            "day": day_data.get("day"),
            "title": day_data.get("title", ""),
            "objectives": day_data.get("objectives", []),
        }

    def _build_prompt(
        self,
        original_question: InterviewQuestion,
        candidate_answer: str,
        evaluation: AnswerEvaluation,
        curriculum_context: Dict[str, Any],
        memory_context: str = "",
    ) -> str:
        objectives_text = "\\n".join(
            f"  - {obj}" for obj in curriculum_context.get("objectives", [])
        )

        prompt = f"""You are a senior technical interviewer conducting a realistic AI engineering interview.

The candidate just answered a question. Based on the evaluation of their answer, determine if a follow-up question is necessary, and if so, generate exactly ONE follow-up question.

Original Question:
{original_question.question}
(Topic: {original_question.topic}, Difficulty: {original_question.difficulty})

Curriculum Learning Objectives:
{objectives_text}

Candidate's Answer:
{candidate_answer}

Evaluator's Feedback:
Score: {evaluation.score}/10
Understanding: {evaluation.understanding}
Strengths: {evaluation.strengths}
Weaknesses: {evaluation.weaknesses}
Misconceptions: {evaluation.misconceptions}
Needs Follow-Up: {evaluation.needs_follow_up}
{memory_context}

Rules for the Follow-Up:
1. If Needs Follow-Up is False, do NOT generate a question (set should_follow_up to false).
2. If Needs Follow-Up is True, identify the most important gap (weakness or misconception) and generate exactly ONE targeted follow-up question to probe it.
3. The follow-up must remain within the curriculum topic and learning objectives. Do not introduce unrelated technologies.
4. Do not simply repeat the original question. Ask them to clarify, extend, or correct their reasoning.
5. Sound like a natural interviewer (e.g., "You mentioned X. How would you handle...").
6. The difficulty should generally match the original question, unless they are struggling significantly, in which case simplify the reasoning to diagnose the misunderstanding.

Respond in valid JSON with exactly these fields:
{{
  "should_follow_up": <boolean>,
  "question": "<The follow-up question string, or null if should_follow_up is false>",
  "reason": "<Brief explanation of why this follow-up was chosen, or why no follow-up is needed>",
  "difficulty": "<The difficulty level of the follow-up question, e.g. medium, hard>"
}}

Return ONLY the JSON object. No markdown, no explanation, no extra text.
"""
        return prompt

    async def generate_follow_up(
        self,
        original_question: InterviewQuestion,
        candidate_answer: str,
        evaluation: AnswerEvaluation,
        candidate_info: Optional[Dict[str, Any]] = None,
    ) -> FollowUpQuestion:
        
        # Fast exit if evaluator explicitly determined no follow-up is needed
        if not evaluation.needs_follow_up:
            return FollowUpQuestion(
                should_follow_up=False,
                reason="Evaluator determined no follow-up is needed based on a sufficiently complete answer."
            )

        try:
            curriculum_context = self._get_curriculum_context(original_question.curriculum_day)
        except Exception as e:
            raise FollowUpGenerationError(f"Failed to load curriculum context: {e}")

        # Fetch Breeth memory if available
        memory_context = ""
        if self.breeth_service and candidate_info:
            candidate_id = candidate_info.get("member", {}).get("id")
            if candidate_id:
                try:
                    memories = await self.breeth_service.retrieve_memories(
                        candidate_id=candidate_id,
                        query=f"candidate performance weakness misconception {original_question.topic}",
                        limit=3
                    )
                    if memories:
                        memory_context = (
                            "\\nRelevant past interview memory for this candidate:\\n"
                        )
                        for mem in memories:
                            content = mem.get("content", "")
                            if content:
                                memory_context += f"  - {content}\\n"
                except Exception as e:
                    logger.warning("Failed to retrieve Breeth memories: %s", e)

        prompt = self._build_prompt(
            original_question, candidate_answer, evaluation, curriculum_context, memory_context
        )

        try:
            raw_response = await self.llm_service.generate(prompt)
        except LLMServiceError as e:
            raise FollowUpGenerationError(f"LLM failed to generate follow-up: {e}")

        try:
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\\n", 1)[1] if "\\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()
            parsed = json.loads(cleaned)
        except (json.JSONDecodeError, ValueError) as e:
            raise FollowUpGenerationError(f"LLM returned malformed output: {e}")

        should_follow_up = parsed.get("should_follow_up", False)
        question_text = parsed.get("question") if should_follow_up else None

        return FollowUpQuestion(
            should_follow_up=should_follow_up,
            question=question_text,
            reason=parsed.get("reason"),
            curriculum_day=original_question.curriculum_day,
            topic=original_question.topic,
            difficulty=parsed.get("difficulty") or original_question.difficulty
        )
