import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone
import uuid

from app.models.application import Application, ApplicationCreate, CandidateProfile, ScreeningResult

class ApplicationService:
    def __init__(self, file_path: Optional[str] = None):
        if file_path:
            self.file_path = Path(file_path)
        else:
            base_dir = Path(__file__).resolve().parent.parent.parent.parent
            self.file_path = base_dir / "data" / "applications.json"
            
        self._ensure_file()

    def _ensure_file(self):
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump({"applications": []}, f)

    def _load_data(self) -> dict:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {"applications": []}

    def _save_data(self, data: dict):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create_application(self, app_create: ApplicationCreate, user_id: str = "", resume_path: Optional[str] = None) -> Application:
        data = self._load_data()
        app_id = f"APP-{uuid.uuid4().hex[:8].upper()}"
        app = Application(
            id=app_id,
            job_id=app_create.job_id,
            user_id=user_id,
            status="APPLIED",
            created_at=datetime.now(timezone.utc).isoformat(),
            updated_at=datetime.now(timezone.utc).isoformat(),
            resume_path=resume_path
        )
        
        # We also create a basic candidate profile from the application form
        # This can be enriched later by the resume parser
        app.candidate_profile = CandidateProfile(
            name=app_create.name,
            email=app_create.email,
            phone=app_create.phone,
            experience_years=app_create.experience_years,
            education=app_create.education,
        )
        
        data["applications"].append(app.model_dump())
        self._save_data(data)
        return app

    def update_application(self, application: Application):
        application.updated_at = datetime.now(timezone.utc).isoformat()
        data = self._load_data()
        for i, app_data in enumerate(data.get("applications", [])):
            if app_data["id"] == application.id:
                data["applications"][i] = application.model_dump()
                self._save_data(data)
                return
        raise ValueError(f"Application {application.id} not found")

    def get_applications(self) -> List[Application]:
        data = self._load_data()
        return [Application(**a) for a in data.get("applications", [])]

    def get_application(self, app_id: str) -> Optional[Application]:
        for app in self.get_applications():
            if app.id == app_id:
                return app
        return None
        
    def update_status(self, app_id: str, new_status: str):
        app = self.get_application(app_id)
        if app:
            app.status = new_status
            self.update_application(app)
            return app
        raise ValueError(f"Application {app_id} not found")
