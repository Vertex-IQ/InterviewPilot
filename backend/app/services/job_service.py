import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone
import uuid

from app.models.job import Job, JobCreate

class JobService:
    def __init__(self, file_path: Optional[str] = None):
        if file_path:
            self.file_path = Path(file_path)
        else:
            base_dir = Path(__file__).resolve().parent.parent.parent.parent
            self.file_path = base_dir / "data" / "jobs.json"
            
        self._ensure_file()

    def _ensure_file(self):
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump({"jobs": []}, f)

    def _load_data(self) -> dict:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {"jobs": []}

    def _save_data(self, data: dict):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create_job(self, job_in: JobCreate, user_id: str = "") -> Job:
        data = self._load_data()
        job = Job(
            id=f"JOB-{uuid.uuid4().hex[:8].upper()}", 
            **job_in.model_dump(exclude={'created_by'}), 
            created_by=user_id,
            created_at=datetime.utcnow().isoformat()
        )
        data["jobs"].append(job.model_dump())
        self._save_data(data)
        return job

    def get_jobs(self) -> List[Job]:
        data = self._load_data()
        return [Job(**j) for j in data.get("jobs", [])]

    def get_jobs_by_creator(self, user_id: str) -> List[Job]:
        return [job for job in self.get_jobs() if job.created_by == user_id]

    def get_job(self, job_id: str) -> Optional[Job]:
        for job in self.get_jobs():
            if job.id == job_id:
                return job
        return None

    def update_job(self, job_id: str, job_in: JobCreate | None = None, status: str | None = None) -> Optional[Job]:
        data = self._load_data()
        for index, raw_job in enumerate(data.get("jobs", [])):
            if raw_job["id"] != job_id:
                continue
            if job_in:
                raw_job.update(job_in.model_dump())
            if status:
                raw_job["status"] = status
            job = Job(**raw_job)
            data["jobs"][index] = job.model_dump()
            self._save_data(data)
            return job
        return None
