from fastapi import APIRouter, HTTPException
from app.models.interview import InterviewRequest, InterviewResponse
from app.memory.session_store import session_store, Message

router = APIRouter(prefix="/api/interview", tags=["Interview"])

@router.post("", response_model=InterviewResponse)
async def handle_interview(request: InterviewRequest):
    # START INTERVIEW
    if request.candidate is not None and request.message is None:
        if session_store.session_exists(request.sessionId):
            raise HTTPException(status_code=409, detail="Interview session already exists.")
        
        session_store.create_session(request.sessionId, request.candidate)
        
        return InterviewResponse(
            reply="Welcome. Let's begin your interview.",
            done=False
        )
    
    # CONTINUE INTERVIEW
    if request.message is not None:
        state = session_store.get_session(request.sessionId)
        if not state:
            raise HTTPException(status_code=404, detail="Interview session not found.")
        
        # Append candidate's message to the history
        state.conversation_history.append(Message(role="user", content=request.message))
        session_store.update_session(state)
        
        return InterviewResponse(
            reply="Response received. Interview logic will be connected in the next step.",
            done=False
        )

    raise HTTPException(status_code=400, detail="Invalid request")
