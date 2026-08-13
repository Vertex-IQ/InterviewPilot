"""Security utilities (hashing, token verification)."""
import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext
from app.core.config import settings

SECRET_KEY = getattr(settings, "JWT_SECRET_KEY", "interview_pilot_super_secret_key_123!")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # 1 week

# bcrypt 5.x is incompatible with the installed passlib version. Use PBKDF2 for
# newly created accounts while retaining bcrypt support for existing password
# hashes so users can still sign in after the change.
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
