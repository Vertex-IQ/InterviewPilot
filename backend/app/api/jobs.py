from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.job import Job, JobCreate
from app.models.user import Role
from app.services.job_service import JobService
from app.models.user import UserInDB
from app.api.dependencies import get_current_user, get_current_recruiter

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

def get_job_service() -> JobService:
    return JobService()

@router.post("", response_model=Job)
def create_job(job_in: JobCreate, service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_recruiter)):
    return service.create_job(job_in, user_id=current_user.id)

@router.get("", response_model=List[Job])
def list_jobs(service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_user)):
    jobs = service.get_jobs()
    if current_user.role == Role.RECRUITER:
        return [job for job in jobs if job.created_by == current_user.id]
    return [job for job in jobs if job.status == "ACTIVE"]

@router.get("/mine", response_model=List[Job])
def list_my_jobs(service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_recruiter)):
    return service.get_jobs_by_creator(current_user.id)

@router.get("/{job_id}", response_model=Job)
def get_job(job_id: str, service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_user)):
    job = service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if current_user.role == Role.RECRUITER and job.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if current_user.role == Role.CANDIDATE and job.status != "ACTIVE":
        raise HTTPException(status_code=404, detail="Job not found")
    return job

def get_owned_job(job_id: str, service: JobService, current_user: UserInDB) -> Job:
    job = service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return job

@router.put("/{job_id}", response_model=Job)
def update_job(job_id: str, job_in: JobCreate, service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_recruiter)):
    get_owned_job(job_id, service, current_user)
    return service.update_job(job_id, job_in=job_in)

@router.post("/{job_id}/publish", response_model=Job)
def publish_job(job_id: str, service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_recruiter)):
    job = get_owned_job(job_id, service, current_user)
    if job.status != "DRAFT":
        raise HTTPException(status_code=400, detail="Only draft jobs can be published")
    return service.update_job(job_id, status="ACTIVE")

@router.post("/{job_id}/close", response_model=Job)
def close_job(job_id: str, service: JobService = Depends(get_job_service), current_user: UserInDB = Depends(get_current_recruiter)):
    job = get_owned_job(job_id, service, current_user)
    if job.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Only active jobs can be closed")
    return service.update_job(job_id, status="CLOSED")
