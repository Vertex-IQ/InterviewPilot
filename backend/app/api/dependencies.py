from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from pydantic import ValidationError
from app.core.config import settings
from app.models.user import UserInDB, Role
from app.services.user_service import user_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

SECRET_KEY = getattr(settings, "JWT_SECRET_KEY", "interview_pilot_super_secret_key_123!")
ALGORITHM = "HS256"

async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserInDB:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

async def get_current_recruiter(current_user: UserInDB = Depends(get_current_user)) -> UserInDB:
    if current_user.role != Role.RECRUITER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied. Requires RECRUITER role.")
    return current_user

async def get_current_candidate(current_user: UserInDB = Depends(get_current_user)) -> UserInDB:
    if current_user.role != Role.CANDIDATE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied. Requires CANDIDATE role.")
    return current_user
