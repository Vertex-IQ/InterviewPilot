import json
import logging
from app.models.job import Job
from app.models.application import CandidateProfile, ScreeningResult
from app.core.llm import LLMService

logger = logging.getLogger(__name__)

class ScreeningServiceError(Exception):
    pass

class ScreeningService:
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    async def screen_candidate(self, job: Job, profile: CandidateProfile) -> ScreeningResult:
        prompt = f"""
You are an expert technical recruiter screening a candidate against a job description.

JOB DETAILS:
Title: {job.title}
Required Skills: {job.required_skills}
Preferred Skills: {job.preferred_skills}
Min Experience: {job.min_experience}
Education: {job.education}
Description: {job.description}

CANDIDATE PROFILE:
Name: {profile.name}
Skills: {', '.join(profile.skills)}
Experience Years: {profile.experience_years}
Education: {profile.education}
Projects: {', '.join(profile.projects)}

Resume Text (if needed for context):
{profile.raw_text[:2000] if profile.raw_text else 'N/A'}...

Provide a structured screening result evaluating the candidate against the job.
The match_score MUST be an integer between 0 and 100 representing how well they fit.
Recommendation must be one of: SHORTLIST, REJECT, or REVIEW.

Respond in valid JSON matching this schema:
{{
  "match_score": 85,
  "skills_matched": ["Python", "SQL"],
  "skills_missing": ["Docker"],
  "experience_match": "Candidate has 5 years, meeting the requirement.",
  "education_match": "Candidate has an MS in CS, meeting the requirement.",
  "strengths": ["Strong Python", "Relevant projects"],
  "concerns": ["Missing Docker experience"],
  "recommendation": "SHORTLIST"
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
            return ScreeningResult(**parsed)
        except Exception as e:
            logger.error(f"Failed to screen candidate with LLM: {e}")
            raise ScreeningServiceError("Failed to perform AI resume screening.")
