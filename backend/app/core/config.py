from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "InterviewPilot API"
    
    # Allowed CORS origins
    CORS_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
    ]

    # LLM Configuration
    LLM_API_KEY: Optional[str] = None
    LLM_MODEL: str = "llama-3.1-8b-instant" # default Groq model

    # Breeth Memory Configuration
    BREETH_API_KEY: Optional[str] = None
    BREETH_GROUP_ID: str = "interview-pilot"

    # Orchestrator Configuration
    MAX_FOLLOWUPS_PER_QUESTION: int = 2

    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

settings = Settings()
