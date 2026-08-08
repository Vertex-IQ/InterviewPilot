import json
from typing import Any, Dict, Optional
from app.models.interview_plan import PlannedQuestion
from app.models.interview_question import InterviewQuestion
from app.services.curriculum_service import CurriculumService
from app.core.llm import LLMService, LLMServiceError
from app.memory.breeth_memory import BreethMemoryService
import logging

logger = logging.getLogger(__name__)

class QuestionGenerationError(Exception):
    """Exception raised when question generation fails."""
    pass

class QuestionGenerator:
    """
    Generates a single interview question for a given planned question slot.
    
    Responsibilities:
    - Fetches curriculum context for the planned topic.
    - Builds a detailed prompt for the LLM.
    - Parses the LLM response into a structured InterviewQuestion.
    
    Does NOT decide which topics to cover — that is the InterviewPlanner's job.
    """

    def __init__(
        self, 
        curriculum_service: CurriculumService, 
        llm_service: LLMService,
        breeth_service: Optional[BreethMemoryService] = None
    ):
        self.curriculum_service = curriculum_service
        self.llm_service = llm_service
        self.breeth_service = breeth_service

    def _get_curriculum_context(self, day_number: int) -> Dict[str, Any]:
        """Fetches and structures the curriculum context for a given day."""
        day_data = self.curriculum_service.get_day(day_number)

        # Find which module this day belongs to
        module_title = "Unknown Module"
        for module in self.curriculum_service.get_all_modules():
            days_range = module.get("days", [])
            if len(days_range) == 2 and days_range[0] <= day_number <= days_range[1]:
                module_title = module.get("title", "Unknown Module")
                break

        return {
            "day": day_data.get("day"),
            "title": day_data.get("title", ""),
            "type": day_data.get("type", ""),
            "module": module_title,
            "tools": day_data.get("tools", []),
            "objectives": day_data.get("objectives", []),
        }

    def _build_prompt(
        self,
        planned: PlannedQuestion,
        curriculum_context: Dict[str, Any],
        candidate_info: Optional[Dict[str, Any]] = None,
        memory_context: str = "",
    ) -> str:
        """Builds the LLM prompt for generating a single interview question."""

        objectives_text = "\n".join(
            f"  - {obj}" for obj in curriculum_context.get("objectives", [])
        )
        tools_text = ", ".join(curriculum_context.get("tools", []))

        # Build optional candidate context from real data only
        candidate_section = ""
        if candidate_info:
            member = candidate_info.get("member", {})
            name = member.get("name", "the candidate")
            role = member.get("jobRole", "")
            experience = member.get("yearsExperience", "")
            if role or experience:
                candidate_section = (
                    f"\nCandidate context (use only to adjust wording, do NOT invent experience):\n"
                    f"  - Name: {name}\n"
                )
                if role:
                    candidate_section += f"  - Current role: {role}\n"
                if experience:
                    candidate_section += f"  - Years of experience: {experience}\n"

        # Difficulty-specific guidance
        if planned.difficulty == "hard":
            style_guidance = (
                "Ask a scenario-based or system-design question that requires the candidate "
                "to apply knowledge to a realistic situation. Expect detailed reasoning."
            )
        elif planned.difficulty == "medium/hard":
            style_guidance = (
                "Ask a question that tests applied understanding. The candidate should explain "
                "how or why something works, not just what it is."
            )
        else:
            style_guidance = (
                "Ask a conceptual question that assesses whether the candidate understands "
                "the fundamental ideas. Encourage them to explain their thinking."
            )

        prompt = f"""You are a senior technical interviewer conducting a realistic AI engineering interview.

Generate exactly ONE interview question for the following topic.

Topic: {planned.topic}
Module: {curriculum_context.get("module", "")}
Day type: {curriculum_context.get("type", "")}
Difficulty: {planned.difficulty}
Tools covered: {tools_text}

Learning objectives for this topic:
{objectives_text}
{candidate_section}
{memory_context}
Question style guidance:
{style_guidance}

Rules:
- The question MUST assess the topic and its learning objectives.
- The question must require reasoning, not simple memorization.
- Do NOT give the answer inside the question.
- Do NOT mention internal planning details like "question number" or "difficulty level".
- Do NOT ask about topics outside the provided curriculum context.
- Keep the question clear and concise (2-4 sentences maximum).
- Do NOT ask multi-part questions with numbered sub-questions.

Respond in valid JSON with exactly these fields:
{{
  "question": "Your interview question here",
  "learning_objective": "The primary learning objective being assessed",
  "question_type": "conceptual OR scenario-based OR design OR applied"
}}

Return ONLY the JSON object. No markdown, no explanation, no extra text."""

        return prompt

    async def generate_question(
        self,
        planned: PlannedQuestion,
        candidate_info: Optional[Dict[str, Any]] = None,
    ) -> InterviewQuestion:
        """
        Generates a single structured interview question for the given planned question slot.
        
        Args:
            planned: The planned question from InterviewPlan (determines topic, day, difficulty).
            candidate_info: Optional candidate profile dict for personalizing wording.
            
        Returns:
            An InterviewQuestion with the LLM-generated question text.
            
        Raises:
            QuestionGenerationError: If the LLM returns malformed output or fails.
        """
        # 1. Get curriculum context from the real data
        try:
            curriculum_context = self._get_curriculum_context(planned.curriculum_day)
        except Exception as e:
            raise QuestionGenerationError(
                f"Failed to load curriculum context for day {planned.curriculum_day}: {e}"
            )

        # 2. Fetch Breeth memory if available
        memory_context = ""
        if self.breeth_service and candidate_info:
            candidate_id = candidate_info.get("member", {}).get("id")
            if candidate_id:
                try:
                    # Query for memories related to the topic or general weaknesses
                    memories = await self.breeth_service.retrieve_memories(
                        candidate_id=candidate_id,
                        query=f"candidate performance weakness misconception {planned.topic}",
                        limit=3
                    )
                    if memories:
                        memory_context = (
                            "\nRelevant past interview memory for this candidate (use to personalize the question but DO NOT override curriculum):\n"
                        )
                        for mem in memories:
                            content = mem.get("content", "")
                            if content:
                                memory_context += f"  - {content}\n"
                except Exception as e:
                    logger.warning("Failed to retrieve Breeth memories, proceeding without memory context: %s", e)

        # 3. Build the prompt
        prompt = self._build_prompt(planned, curriculum_context, candidate_info, memory_context)

        # 4. Call the LLM
        try:
            raw_response = await self.llm_service.generate(prompt)
        except LLMServiceError as e:
            raise QuestionGenerationError(f"LLM failed to generate question: {e}")

        # 5. Parse the structured JSON response
        try:
            # Strip markdown code fences if the LLM wraps the JSON
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                # Remove opening fence (e.g. ```json)
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()

            parsed = json.loads(cleaned)
        except (json.JSONDecodeError, IndexError) as e:
            raise QuestionGenerationError(
                f"LLM returned malformed output that could not be parsed as JSON."
            )

        # 6. Validate required fields
        question_text = parsed.get("question")
        if not question_text or not isinstance(question_text, str):
            raise QuestionGenerationError(
                "LLM response is missing a valid 'question' field."
            )

        # 7. Build the structured InterviewQuestion, preserving plan metadata
        return InterviewQuestion(
            question_number=planned.question_number,
            curriculum_day=planned.curriculum_day,
            topic=planned.topic,
            difficulty=planned.difficulty,
            question=question_text,
            learning_objective=parsed.get("learning_objective"),
            question_type=parsed.get("question_type"),
        )
