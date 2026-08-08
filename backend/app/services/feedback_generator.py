import json
import logging
from typing import Any, Dict, List
from collections import defaultdict

from app.models.interview_feedback import InterviewFeedback
from app.memory.session_store import InterviewState
from app.services.curriculum_service import CurriculumService
from app.core.llm import LLMService, LLMServiceError
from app.memory.breeth_memory import BreethMemoryService

logger = logging.getLogger(__name__)

class FeedbackGenerationError(Exception):
    pass

class FeedbackGenerator:
    """
    Generates a structured final interview feedback report based on actual interview evidence.
    """
    def __init__(
        self,
        curriculum_service: CurriculumService,
        llm_service: LLMService,
        breeth_service: BreethMemoryService
    ):
        self.curriculum_service = curriculum_service
        self.llm_service = llm_service
        self.breeth_service = breeth_service

    def _calculate_deterministic_score(self, state: InterviewState) -> int:
        """
        Calculates a deterministic 0-100 overall score based on the underlying evaluations.
        Each evaluation is 0-10.
        """
        evals = state.evaluations
        if not evals:
            return 0
        
        # Calculate raw average of 0-10 scores, multiply by 10
        total_score = sum(ev.get("score", 0) for ev in evals)
        avg_score = total_score / len(evals)
        return int(round(avg_score * 10))

    def _get_topic_scores(self, state: InterviewState) -> Dict[str, Any]:
        """
        Groups evaluations by curriculum day to calculate deterministic topic scores.
        We have to reconstruct which day an evaluation belongs to by looking at the plan.
        Because follow-ups don't have a plan entry but inherit the topic, we just align them
        by index assuming they were sequential. Wait, it's safer to extract from current_question_context if it existed.
        Since current_question_context was ephemeral in the orchestrator, we can use the plan's 
        questions to map roughly. But since we need to be accurate, we'll pass the list of topics 
        and the average score directly to the LLM to format.
        """
        # We will build a structured prompt payload representing the interview.
        pass

    def _build_prompt(self, state: InterviewState, overall_score: int) -> str:
        # Extract evidence
        evidence_text = []
        for i, (q, a, ev) in enumerate(zip(state.questions_asked, state.answers, state.evaluations)):
            evidence_text.append(
                f"Q{i+1}: {q}\\n"
                f"Candidate Answer: {a}\\n"
                f"Evaluation - Score: {ev.get('score')}/10, Understanding: {ev.get('understanding')}\\n"
                f"Strengths: {ev.get('strengths')}\\n"
                f"Weaknesses: {ev.get('weaknesses')}\\n"
                f"Misconceptions: {ev.get('misconceptions')}\\n"
            )
        
        evidence_compiled = "\\n".join(evidence_text)

        # Retrieve curriculum day mapping from plan
        topics_assessed = set()
        if state.interview_plan:
            for pq in state.interview_plan.planned_questions:
                topics_assessed.add(f"Day {pq.curriculum_day}: {pq.topic}")

        prompt = f"""You are a senior technical interviewer generating a final structured feedback report for a candidate who just completed a technical interview.

IMPORTANT RULES:
1. Remain strictly evidence-based. Do NOT invent candidate skills, experience, or technologies not mentioned in the transcript.
2. The overall interview score has already been deterministically calculated as {overall_score}/100. Do NOT invent or alter this score.
3. Identify strengths and areas for improvement based ONLY on recurring evidence in the actual evaluations.
4. For 'curriculum_performance', you must map their performance strictly to these assessed topics: {list(topics_assessed)}. Calculate an approximate 0-100 score for each topic based on the relevant evaluations.
5. Provide specific, actionable recommendations based on their weaknesses. Do not use generic advice like 'practice more'.

INTERVIEW EVIDENCE:
{evidence_compiled}

Respond in valid JSON matching exactly this schema:
{{
  "overall_score": {overall_score},
  "summary": "<concise summary of overall performance>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "areas_for_improvement": ["<weakness 1>"],
  "curriculum_performance": [
    {{
      "curriculum_day": <int>,
      "topic": "<topic title>",
      "score": <int 0-100>,
      "brief_assessment": "<short assessment>"
    }}
  ],
  "recommendations": ["<actionable recommendation 1>"]
}}

Return ONLY the JSON object. No markdown, no explanation, no extra text.
"""
        return prompt

    async def generate_feedback(self, session_id: str) -> InterviewFeedback:
        # We need session_store access, but passing the state is cleaner if orchestrator calls this, 
        # but the prompt requires fetching it from session_store.
        from app.memory.session_store import session_store
        
        state = session_store.get_session(session_id)
        if not state:
            raise FeedbackGenerationError(f"Session {session_id} not found.")

        if state.status != "completed":
            raise FeedbackGenerationError(f"Cannot generate feedback for an active or failed session. Status: {state.status}")

        if not state.evaluations:
            raise FeedbackGenerationError("Cannot generate feedback: no evaluations found.")

        overall_score = self._calculate_deterministic_score(state)
        prompt = self._build_prompt(state, overall_score)

        try:
            raw_response = await self.llm_service.generate(prompt)
        except LLMServiceError as e:
            raise FeedbackGenerationError(f"LLM failed to generate feedback: {e}")

        try:
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\\n", 1)[1] if "\\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()
            parsed = json.loads(cleaned)
            
            # Enforce the deterministic score
            parsed["overall_score"] = overall_score
            
            feedback = InterviewFeedback(**parsed)
        except (json.JSONDecodeError, ValueError, TypeError) as e:
            raise FeedbackGenerationError(f"LLM returned malformed feedback output: {e}")

        # Optionally store a concise summary in Breeth
        if self.breeth_service.enabled and state.candidate_id:
            try:
                # We can store a summary of their performance
                summary_insight = f"Candidate scored {overall_score}/100. Summary: {feedback.summary}"
                await self.breeth_service.store_memory(
                    candidate_id=state.candidate_id,
                    session_id=session_id,
                    memory_type="summary",
                    content=summary_insight,
                    metadata={"topic": "Final Feedback"}
                )
            except Exception as e:
                logger.warning(f"Failed to store final feedback insight to Breeth: {e}")

        return feedback
