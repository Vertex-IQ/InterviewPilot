"""User/Candidate entity."""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
import enum

class Role(str, enum.Enum):
    RECRUITER = "RECRUITER"
    CANDIDATE = "CANDIDATE"

class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: Role

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserInDB(UserBase):
    id: str
    password_hash: str
    created_at: str

class UserResponse(UserBase):
    id: str
    created_at: str

class Token(BaseModel):
    access_token: str
    token_type: str
