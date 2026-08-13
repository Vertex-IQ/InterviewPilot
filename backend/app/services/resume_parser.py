import fitz  # PyMuPDF
import json
from typing import Optional
import logging
from app.models.application import CandidateProfile
from app.core.llm import LLMService

logger = logging.getLogger(__name__)

class ResumeParserError(Exception):
    pass

class ResumeParserService:
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            if not text.strip():
                raise ResumeParserError("The PDF appears to be empty or contains only images.")
            return text
        except Exception as e:
            raise ResumeParserError(f"Failed to read PDF: {e}")

    async def extract_profile(self, resume_text: str, current_profile: CandidateProfile) -> CandidateProfile:
        prompt = f"""
You are an expert technical recruiter and resume parser.
Extract the structured profile information from the following resume text.

Current known information (use this if the resume is missing it, otherwise prefer resume):
Name: {current_profile.name}
Email: {current_profile.email}
Phone: {current_profile.phone}

RESUME TEXT:
{resume_text}

Respond in valid JSON matching this schema:
{{
  "name": "Full Name",
  "email": "Email address",
  "phone": "Phone number",
  "skills": ["Skill 1", "Skill 2"],
  "experience_years": 5,
  "education": "Highest degree",
  "projects": ["Project 1", "Project 2"],
  "location": "City, Country",
  "current_role": "Current or most recent role",
  "work_experience": [{"title": "Role", "company": "Company", "period": "2022 - Present", "highlights": ["Achievement"]}],
  "education_history": [{"degree": "Degree", "institution": "University", "period": "2017 - 2019"}],
  "project_details": [{"name": "Project", "description": "Description", "technologies": ["Python"]}],
  "certifications": ["Certification"]
}}

Only output the JSON object. Do not include markdown formatting or explanation.
"""
        try:
            raw_response = await self.llm_service.generate(prompt)
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()
            
            parsed = json.loads(cleaned)
            
            # Merge with current profile
            return CandidateProfile(
                name=parsed.get("name") or current_profile.name,
                email=parsed.get("email") or current_profile.email,
                phone=parsed.get("phone") or current_profile.phone,
                skills=parsed.get("skills", []),
                experience_years=parsed.get("experience_years"),
                education=parsed.get("education"),
                projects=parsed.get("projects", []),
                location=parsed.get("location"),
                current_role=parsed.get("current_role"),
                work_experience=parsed.get("work_experience", []),
                education_history=parsed.get("education_history", []),
                project_details=parsed.get("project_details", []),
                certifications=parsed.get("certifications", []),
                raw_text=resume_text
            )
        except Exception as e:
            logger.error(f"Failed to parse profile with LLM: {e}")
            raise ResumeParserError("Failed to extract structured profile from resume.")
