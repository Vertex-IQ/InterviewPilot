import json
import os
import uuid
from datetime import datetime
from typing import List, Optional
from app.models.user import UserInDB, UserCreate, Role
from app.core.security import get_password_hash

DATA_FILE = os.path.join(os.path.dirname(__file__), "../../../data/users.json")

class UserService:
    def __init__(self):
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w") as f:
                json.dump([], f)

    def _load_data(self) -> List[UserInDB]:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            return [UserInDB(**u) for u in data]

    def _save_data(self, users: List[UserInDB]):
        with open(DATA_FILE, "w") as f:
            json.dump([u.model_dump() for u in users], f, indent=2)

    def get_user_by_email(self, email: str) -> Optional[UserInDB]:
        users = self._load_data()
        for user in users:
            if user.email.lower() == email.lower():
                return user
        return None

    def get_user_by_id(self, user_id: str) -> Optional[UserInDB]:
        users = self._load_data()
        for user in users:
            if user.id == user_id:
                return user
        return None

    def create_user(self, user_in: UserCreate) -> UserInDB:
        users = self._load_data()
        
        # Check if email exists
        for user in users:
            if user.email.lower() == user_in.email.lower():
                raise ValueError("Email already registered")
                
        user_id = f"USR-{uuid.uuid4().hex[:8].upper()}"
        hashed_password = get_password_hash(user_in.password)
        
        new_user = UserInDB(
            id=user_id,
            name=user_in.name,
            email=user_in.email,
            role=user_in.role,
            password_hash=hashed_password,
            created_at=datetime.utcnow().isoformat()
        )
        
        users.append(new_user)
        self._save_data(users)
        return new_user

user_service = UserService()
