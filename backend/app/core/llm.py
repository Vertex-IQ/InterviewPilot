from abc import ABC, abstractmethod
from typing import Optional
import httpx
from app.core.config import settings

class LLMServiceError(Exception):
    """Base exception for LLM service errors."""
    pass

class LLMProviderError(LLMServiceError):
    """Exception raised when the LLM provider returns an API or network error."""
    pass

class BaseLLMProvider(ABC):
    """Abstract base class to define the contract for LLM providers."""
    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """Generates a text response from the LLM."""
        pass

class OpenAICompatibleProvider(BaseLLMProvider):
    """A provider that communicates with OpenAI-compatible REST APIs."""
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

    async def generate(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.base_url, headers=headers, json=payload, timeout=30.0)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            # We explicitly raise a new exception to avoid leaking the raw Request object 
            # (which contains the API key in its headers) into the traceback.
            raise LLMProviderError(f"LLM Provider API returned an error: {e.response.status_code}") from None
        except httpx.RequestError as e:
            raise LLMProviderError("Network error occurred while contacting the LLM provider.") from None
        except Exception as e:
            raise LLMServiceError("An unexpected error occurred during LLM generation.") from None

class LLMService:
    """High-level service to handle LLM interactions, isolated from specific providers."""
    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        self._provider = provider

    def _get_provider(self) -> BaseLLMProvider:
        if self._provider:
            return self._provider
            
        # Default fallback to config-based provider
        api_key = settings.LLM_API_KEY
        model = settings.LLM_MODEL
        
        if not api_key:
            raise LLMServiceError("LLM_API_KEY is not configured.")
        if not model:
            raise LLMServiceError("LLM_MODEL is not configured.")
            
        return OpenAICompatibleProvider(api_key=api_key, model=model)

    async def generate(self, prompt: str) -> str:
        """
        Generates a response from the LLM based on the prompt.
        Validates configuration safely at runtime.
        """
        provider = self._get_provider()
        return await provider.generate(prompt)

    async def health_check(self) -> dict:
        """
        Sends a minimal, inexpensive request to verify the LLM connection.
        Returns a dict with 'status' and 'response' on success.
        Raises LLMServiceError on failure.
        """
        try:
            response = await self.generate(
                "Respond with exactly: InterviewPilot connection successful"
            )
            return {"status": "ok", "response": response.strip()}
        except LLMServiceError:
            raise
        except Exception:
            raise LLMServiceError("LLM health check failed unexpectedly.") from None

llm_service = LLMService()
