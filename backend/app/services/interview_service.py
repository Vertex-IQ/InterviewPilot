import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from app.core.config import settings
from app.memory.session_store import session_store, InterviewState, Message
from app.models.interview_plan import InterviewPlan
from app.models.interview_question import InterviewQuestion
from app.services.candidate_service import CandidateService
from app.services.curriculum_service import CurriculumService
from app.services.interview_planner import InterviewPlanner
from app.services.question_generator import QuestionGenerator
from app.services.answer_evaluator import AnswerEvaluator
from app.services.follow_up_generator import FollowUpGenerator
from app.memory.breeth_memory import BreethMemoryService

logger = logging.getLogger(__name__)

class InterviewOrchestrationError(Exception):
    pass

class InterviewOrchestrator:
    """
    Coordinates the entire multi-turn technical interview lifecycle.
    """
    def __init__(
        self,
        candidate_service: CandidateService,
        curriculum_service: CurriculumService,
        interview_planner: InterviewPlanner,
        question_generator: QuestionGenerator,
        answer_evaluator: AnswerEvaluator,
        follow_up_generator: FollowUpGenerator,
        breeth_service: BreethMemoryService,
    ):
        self.candidate_service = candidate_service
        self.curriculum_service = curriculum_service
        self.interview_planner = interview_planner
        self.question_generator = question_generator
        self.answer_evaluator = answer_evaluator
        self.follow_up_generator = follow_up_generator
        self.breeth_service = breeth_service

    async def start_interview(self, session_id: str, candidate_id: str) -> str:
        """
        Initializes an interview session, generates the plan, and returns the first question.
        """
        if session_store.session_exists(session_id):
            raise InterviewOrchestrationError(f"Session {session_id} already exists.")

        try:
            candidate = self.candidate_service.get_candidate(candidate_id)
        except Exception as e:
            raise InterviewOrchestrationError(f"Failed to load candidate: {e}")

        # 1. Generate Interview Plan
        try:
            plan = self.interview_planner.generate_plan(candidate_id)
        except Exception as e:
            raise InterviewOrchestrationError(f"Failed to generate interview plan: {e}")

        if not plan.planned_questions:
            raise InterviewOrchestrationError("Generated plan has no questions.")

        # 2. Create Session State
        state = session_store.create_session(session_id, candidate_id, candidate)
        state.interview_plan = plan

        # 2b. Retrieve long-term Breeth memories for candidate context
        if self.breeth_service.enabled:
            try:
                topics = [pq.topic for pq in plan.planned_questions[:4]]
                query = f"candidate performance strengths weaknesses {' '.join(topics)}"
                memories = await self.breeth_service.retrieve_memories(
                    candidate_id=candidate_id,
                    query=query,
                    limit=5,
                )
                if memories:
                    state.candidate_memory = [
                        mem.get("content", "") for mem in memories if mem.get("content")
                    ]
                    logger.info("Candidate memory retrieved for %s (%d items)", candidate_id, len(state.candidate_memory))
                else:
                    logger.info("No prior candidate memory found for %s", candidate_id)
            except Exception as e:
                logger.warning("Breeth memory retrieval failed for %s, continuing without memory: %s", candidate_id, e)

        # 3. Generate first question
        first_planned = plan.planned_questions[0]
        try:
            first_question = await self.question_generator.generate_question(
                planned=first_planned,
                candidate_info=candidate
            )
        except Exception as e:
            raise InterviewOrchestrationError(f"Failed to generate first question: {e}")

        # 4. Update state
        state.current_question = first_question.question
        state.current_question_context = first_question.model_dump()
        state.questions_asked.append(first_question.question)
        state.question_count = 1
        state.conversation_history.append(Message(role="assistant", content=first_question.question))
        
        session_store.update_session(state)
        
        return first_question.question

    async def process_answer(self, session_id: str, answer_text: str) -> dict:
        """
        Processes a candidate's answer, evaluates it, and generates the next question or follow-up.
        Returns a dict: {"reply": str, "done": bool}
        """
        state = session_store.get_session(session_id)
        if not state:
            raise InterviewOrchestrationError(f"Session {session_id} not found.")

        if state.status != "active":
            raise InterviewOrchestrationError(f"Session {session_id} is not active. Status: {state.status}")

        if not state.current_question_context:
            raise InterviewOrchestrationError("No active question context found.")

        # Record answer
        state.answers.append(answer_text)
        state.conversation_history.append(Message(role="user", content=answer_text))

        # Reconstruct the question context (it could be an InterviewQuestion or FollowUpQuestion)
        ctx = state.current_question_context
        question_obj = InterviewQuestion(
            question_number=ctx.get("question_number", 0),
            curriculum_day=ctx.get("curriculum_day", 0),
            topic=ctx.get("topic", ""),
            difficulty=ctx.get("difficulty", ""),
            question=ctx.get("question", ""),
            learning_objective=ctx.get("learning_objective", ""),
            question_type=ctx.get("question_type", "")
        )

        # 1. Evaluate the answer
        try:
            evaluation = await self.answer_evaluator.evaluate_answer(question_obj, answer_text)
        except Exception as e:
            raise InterviewOrchestrationError(f"Failed to evaluate answer: {e}")

        state.evaluations.append(evaluation.model_dump())

        # 2. Write insights to Breeth memory
        if self.breeth_service.enabled:
            try:
                for strength in evaluation.strengths:
                    await self.breeth_service.store_strength(
                        state.candidate_id, session_id, strength, topic=question_obj.topic
                    )
                for weakness in evaluation.weaknesses:
                    await self.breeth_service.store_weakness(
                        state.candidate_id, session_id, weakness, topic=question_obj.topic
                    )
                for misconception in evaluation.misconceptions:
                    await self.breeth_service.store_misconception(
                        state.candidate_id, session_id, misconception, topic=question_obj.topic
                    )
            except Exception as e:
                logger.warning(f"Breeth storage failed, continuing interview: {e}")

        # 3. Determine Adaptive Flow (Follow-Up)
        next_question_text = None
        
        if evaluation.needs_follow_up and state.follow_up_count < settings.MAX_FOLLOWUPS_PER_QUESTION:
            try:
                follow_up = await self.follow_up_generator.generate_follow_up(
                    original_question=question_obj,
                    candidate_answer=answer_text,
                    evaluation=evaluation,
                    candidate_info=state.candidate
                )
                if follow_up.should_follow_up and follow_up.question:
                    next_question_text = follow_up.question
                    state.follow_up_count += 1
                    
                    # Create a pseudo InterviewQuestion context for the follow-up
                    state.current_question_context = InterviewQuestion(
                        question_number=question_obj.question_number,
                        curriculum_day=question_obj.curriculum_day,
                        topic=question_obj.topic,
                        difficulty=follow_up.difficulty or question_obj.difficulty,
                        question=follow_up.question,
                        learning_objective=question_obj.learning_objective,
                        question_type="follow-up"
                    ).model_dump()
            except Exception as e:
                raise InterviewOrchestrationError(f"Failed to generate follow-up: {e}")

        # 4. Advance to Next Planned Question (if no follow-up generated)
        if not next_question_text:
            state.follow_up_count = 0
            state.current_planned_index += 1
            
            # Check for interview completion
            plan = state.interview_plan
            if not plan or state.current_planned_index >= len(plan.planned_questions):
                state.status = "completed"
                state.done_status = True
                state.completed_at = datetime.now(timezone.utc).isoformat()

                # Store concise final summary to Breeth long-term memory
                if self.breeth_service.enabled:
                    try:
                        all_strengths = []
                        all_weaknesses = []
                        for ev in state.evaluations:
                            all_strengths.extend(ev.get("strengths", []))
                            all_weaknesses.extend(ev.get("weaknesses", []))
                        summary_parts = []
                        if all_strengths:
                            summary_parts.append("Strengths: " + "; ".join(all_strengths[:5]))
                        if all_weaknesses:
                            summary_parts.append("Areas for improvement: " + "; ".join(all_weaknesses[:5]))
                        summary_parts.append(f"Questions answered: {len(state.answers)}")
                        summary_content = ". ".join(summary_parts)
                        await self.breeth_service.store_memory(
                            candidate_id=state.candidate_id,
                            session_id=session_id,
                            memory_type="interview_summary",
                            content=summary_content,
                        )
                        logger.info("Final interview summary stored to Breeth for %s", state.candidate_id)
                    except Exception as e:
                        logger.warning("Failed to store final interview summary to Breeth: %s", e)

                session_store.update_session(state)
                return {"reply": "Thank you, this concludes our technical interview.", "done": True}

            # Generate next planned question
            next_planned = plan.planned_questions[state.current_planned_index]
            try:
                next_q_obj = await self.question_generator.generate_question(
                    planned=next_planned,
                    candidate_info=state.candidate
                )
                next_question_text = next_q_obj.question
                state.current_question_context = next_q_obj.model_dump()
            except Exception as e:
                raise InterviewOrchestrationError(f"Failed to generate next planned question: {e}")

        # Update state with the new question
        state.current_question = next_question_text
        state.questions_asked.append(next_question_text)
        state.question_count += 1
        state.conversation_history.append(Message(role="assistant", content=next_question_text))
        
        session_store.update_session(state)
        
        return {"reply": next_question_text, "done": False}

# Singleton initialization is usually handled closer to the API layer,
# but we can provide a factory pattern or instantiate when needed.
