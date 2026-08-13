from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import List, Optional
import os
import shutil
import uuid
from app.models.application import Application, ApplicationCreate, ScreeningResult
from app.services.application_service import ApplicationService
from app.services.job_service import JobService
from app.services.resume_parser import ResumeParserService, ResumeParserError
from app.services.screening_service import ScreeningService, ScreeningServiceError
from app.core.llm import llm_service
from app.api.dependencies import get_current_user, get_current_candidate, get_current_recruiter
from app.models.user import UserInDB, Role

router = APIRouter(prefix="/api/applications", tags=["Applications"])

def get_app_service() -> ApplicationService:
    return ApplicationService()

def get_job_service() -> JobService:
    return JobService()

def get_resume_parser() -> ResumeParserService:
    return ResumeParserService(llm_service)

def get_screening_service() -> ScreeningService:
    return ScreeningService(llm_service)

def get_owned_recruiter_application(app_id: str, app_service: ApplicationService, job_service: JobService, current_user: UserInDB) -> Application:
    app = app_service.get_application(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    job = job_service.get_job(app.job_id)
    if not job or job.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return app

@router.post("", response_model=Application)
async def submit_application(
    name: str = Form(...),
    email: str = Form(...),
    phone: Optional[str] = Form(None),
    experience_years: Optional[int] = Form(None),
    education: Optional[str] = Form(None),
    job_id: str = Form(...),
    resume: UploadFile = File(...),
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    resume_parser: ResumeParserService = Depends(get_resume_parser),
    current_user: UserInDB = Depends(get_current_candidate)
):
    job = job_service.get_job(job_id)
    if not job or job.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="This job is not accepting applications.")
    if any(app.user_id == current_user.id and app.job_id == job_id for app in app_service.get_applications()):
        raise HTTPException(status_code=409, detail="You have already applied for this job.")
    # Validate PDF
    if not resume.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    contents = await resume.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The resume file is empty.")
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Resume files must be 10MB or smaller.")
        
    # Save PDF temporarily
    temp_dir = os.path.join(os.path.dirname(__file__), "../../../data/resumes")
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, f"{uuid.uuid4()}_{resume.filename}")
    
    try:
        with open(temp_path, "wb") as buffer:
            buffer.write(contents)
            
        # Extract text
        try:
            resume_text = resume_parser.extract_text_from_pdf(temp_path)
        except ResumeParserError as e:
            raise HTTPException(status_code=400, detail=str(e))
            
        # Create application record
        app_create = ApplicationCreate(name=name, email=email, phone=phone, job_id=job_id, experience_years=experience_years, education=education)
        application = app_service.create_application(app_create, user_id=current_user.id, resume_path=temp_path)
        
        # Extract profile 
        profile = await resume_parser.extract_profile(resume_text, application.candidate_profile)
        application.candidate_profile = profile
        app_service.update_application(application)
        
        return application
    except Exception as e:
        # cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Failed to process application: {e}")

@router.get("", response_model=List[Application])
def list_applications(
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    current_user: UserInDB = Depends(get_current_user)
):
    apps = app_service.get_applications()
    if current_user.role == Role.CANDIDATE:
        return [app for app in apps if app.user_id == current_user.id]
    
    # Recruiter: only see apps for their jobs
    jobs = job_service.get_jobs()
    my_job_ids = {job.id for job in jobs if job.created_by == current_user.id}
    return [app for app in apps if app.job_id in my_job_ids]

@router.get("/{app_id}", response_model=Application)
def get_application(
    app_id: str, 
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    current_user: UserInDB = Depends(get_current_user)
):
    app = app_service.get_application(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Ownership check
    if current_user.role == Role.CANDIDATE and app.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == Role.RECRUITER:
        job = job_service.get_job(app.job_id)
        if not job or job.created_by != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
    return app

@router.post("/{app_id}/screen", response_model=Application)
async def screen_application(
    app_id: str, 
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    screening_service: ScreeningService = Depends(get_screening_service),
    current_user: UserInDB = Depends(get_current_recruiter)
):
    app = get_owned_recruiter_application(app_id, app_service, job_service, current_user)
    job = job_service.get_job(app.job_id)
        
    if not app.candidate_profile:
        raise HTTPException(status_code=400, detail="Candidate profile has not been extracted yet.")
        
    # This is an actual state transition; scores are supplied only by the screening service.
    app_service.update_status(app_id, "UNDER_REVIEW")
    
    try:
        result = await screening_service.screen_candidate(job, app.candidate_profile)
        app.screening_result = result
        app_service.update_application(app)
        return app
    except ScreeningServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{app_id}/shortlist", response_model=Application)
def shortlist_application(
    app_id: str, 
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    current_user: UserInDB = Depends(get_current_recruiter)
):
    get_owned_recruiter_application(app_id, app_service, job_service, current_user)
    return app_service.update_status(app_id, "SHORTLISTED")

@router.post("/{app_id}/reject", response_model=Application)
def reject_application(
    app_id: str, 
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    current_user: UserInDB = Depends(get_current_recruiter)
):
    get_owned_recruiter_application(app_id, app_service, job_service, current_user)
    return app_service.update_status(app_id, "REJECTED")

@router.get("/{app_id}/resume")
def get_resume(
    app_id: str,
    app_service: ApplicationService = Depends(get_app_service),
    job_service: JobService = Depends(get_job_service),
    current_user: UserInDB = Depends(get_current_user),
):
    app = app_service.get_application(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if current_user.role == Role.CANDIDATE and app.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == Role.RECRUITER:
        app = get_owned_recruiter_application(app_id, app_service, job_service, current_user)
    if not app.resume_path or not os.path.isfile(app.resume_path):
        raise HTTPException(status_code=404, detail="Resume is not available")
    return FileResponse(app.resume_path, media_type="application/pdf", filename=os.path.basename(app.resume_path))
