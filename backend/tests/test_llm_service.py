import pytest
import httpx
import asyncio
from app.core.config import settings
from app.core.llm import LLMService, OpenAICompatibleProvider, LLMServiceError, LLMProviderError

def test_missing_api_key(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", None)
    service = LLMService()
    
    async def run_test():
        with pytest.raises(LLMServiceError, match="LLM_API_KEY is not configured"):
            await service.generate("Hello")
            
    asyncio.run(run_test())

def test_llm_service_initializes_and_returns_mocked_response(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", "fake-key")
    monkeypatch.setattr(settings, "LLM_MODEL", "fake-model")
    
    class MockResponse:
        def __init__(self, status_code, json_data=None):
            self.status_code = status_code
            self._json_data = json_data or {}
        def raise_for_status(self):
            pass
        def json(self):
            return self._json_data

    async def mock_post(*args, **kwargs):
        # Verify the API key is passed correctly to the mocked client
        headers = kwargs.get("headers", {})
        assert headers.get("Authorization") == "Bearer fake-key"
        
        return MockResponse(200, {"choices": [{"message": {"content": "Mocked response!"}}]})
        
    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)
    
    service = LLMService()
    
    async def run_test():
        response = await service.generate("Hello")
        assert response == "Mocked response!"
        
    asyncio.run(run_test())

def test_provider_api_failure_handled_correctly(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", "fake-key-that-must-not-be-logged")
    monkeypatch.setattr(settings, "LLM_MODEL", "fake-model")
    
    class MockResponse:
        def __init__(self):
            self.status_code = 500
        def raise_for_status(self):
            raise httpx.HTTPStatusError("500 Server Error", request=httpx.Request("POST", "url"), response=self)

    async def mock_post_error(*args, **kwargs):
        return MockResponse()
        
    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post_error)
    
    service = LLMService()
    
    async def run_test():
        with pytest.raises(LLMProviderError) as exc_info:
            await service.generate("Hello")
            
        # Security validation: Ensure the API key is completely stripped from the resulting exception message
        assert "fake-key-that-must-not-be-logged" not in str(exc_info.value)
        assert "500" in str(exc_info.value)
        
    asyncio.run(run_test())

def test_llm_health_check_success(monkeypatch):
    """Health check returns ok when mocked LLM responds."""
    monkeypatch.setattr(settings, "LLM_API_KEY", "fake-key")
    monkeypatch.setattr(settings, "LLM_MODEL", "fake-model")

    class MockResponse:
        def raise_for_status(self): pass
        def json(self):
            return {"choices": [{"message": {"content": "InterviewPilot connection successful"}}]}

    async def mock_post(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    service = LLMService()

    async def run_test():
        result = await service.health_check()
        assert result["status"] == "ok"
        assert "InterviewPilot" in result["response"]

    asyncio.run(run_test())

def test_llm_health_check_failure(monkeypatch):
    """Health check propagates LLMServiceError when LLM is down."""
    monkeypatch.setattr(settings, "LLM_API_KEY", "fake-key")
    monkeypatch.setattr(settings, "LLM_MODEL", "fake-model")

    async def mock_post(*args, **kwargs):
        raise httpx.RequestError("Connection refused")

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    service = LLMService()

    async def run_test():
        with pytest.raises(LLMServiceError):
            await service.health_check()

    asyncio.run(run_test())
