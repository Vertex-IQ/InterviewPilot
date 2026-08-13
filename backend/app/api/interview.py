from fastapi import APIRouter, HTTPException, Depends
from app.models.interview import InterviewRequest, InterviewResponse
from app.memory.session_store import session_store
from app.services.interview_service import InterviewOrchestrator, InterviewOrchestrationError
from app.services.candidate_service import CandidateService
from app.services.curriculum_service import CurriculumService
from app.services.interview_planner import InterviewPlanner
from app.services.question_generator import QuestionGenerator
from app.services.answer_evaluator import AnswerEvaluator
from app.services.follow_up_generator import FollowUpGenerator
from app.memory.breeth_memory import breeth_service
from app.core.llm import llm_service
from app.api.dependencies import get_current_candidate
from app.models.user import UserInDB
from app.services.application_service import ApplicationService

router = APIRouter(prefix="/api/interview", tags=["Interview"])

def get_orchestrator() -> InterviewOrchestrator:
    # Standard dependency injection pattern
    candidate_service = CandidateService()
    curriculum_service = CurriculumService()
    planner = InterviewPlanner(candidate_service, curriculum_service)
    question_gen = QuestionGenerator(curriculum_service, llm_service, breeth_service)
    evaluator = AnswerEvaluator(curriculum_service, llm_service)
    follow_up_gen = FollowUpGenerator(curriculum_service, llm_service, breeth_service)
    
    return InterviewOrchestrator(
        candidate_service,
        curriculum_service,
        planner,
        question_gen,
        evaluator,
        follow_up_gen,
        breeth_service
    )

@router.post("", response_model=InterviewResponse)
async def handle_interview(
    request: InterviewRequest,
    orchestrator: InterviewOrchestrator = Depends(get_orchestrator),
    current_user: UserInDB = Depends(get_current_candidate)
):
    # START INTERVIEW
    if request.candidate is not None and request.message is None:
        try:
            # We assume candidate contains an 'id'. The frontend needs to supply it.
            # But the schema dictates request.candidate is a dict. Let's extract id safely.
            candidate_id = request.candidate.get("id")
            if not candidate_id:
                # If they nested it in member: {id: ...}
                candidate_id = request.candidate.get("member", {}).get("id")
                
            if not candidate_id:
                raise HTTPException(status_code=400, detail="candidate_id could not be found in payload")
                
            if candidate_id.startswith("APP-"):
                app_service = ApplicationService()
                application = app_service.get_application(candidate_id)
                if not application or application.user_id != current_user.id:
                    raise HTTPException(status_code=403, detail="Not authorized to interview for this application")
                    
            first_question = await orchestrator.start_interview(request.sessionId, candidate_id)
            return InterviewResponse(
                reply=first_question,
                done=False
            )
        except InterviewOrchestrationError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail="Internal server error")
    
    # CONTINUE INTERVIEW
    if request.message is not None:
        try:
            result = await orchestrator.process_answer(request.sessionId, request.message)
            return InterviewResponse(
                reply=result["reply"],
                done=result["done"]
            )
        except InterviewOrchestrationError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail="Internal server error")

    raise HTTPException(status_code=400, detail="Invalid request")
