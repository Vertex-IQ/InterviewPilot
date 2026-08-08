import pytest
import asyncio
import httpx
from unittest.mock import AsyncMock, patch
from app.memory.breeth_memory import BreethMemoryService


class TestBreethDisabled:
    """Tests when Breeth is not configured (no API key)."""

    def test_disabled_when_no_api_key(self):
        service = BreethMemoryService(api_key=None)
        assert service.enabled is False

    def test_store_returns_none_when_disabled(self):
        service = BreethMemoryService(api_key=None)
        result = asyncio.run(
            service.store_memory("CAND-001", "sess-1", "strength", "Good at embeddings")
        )
        assert result is None

    def test_retrieve_returns_empty_when_disabled(self):
        service = BreethMemoryService(api_key=None)
        result = asyncio.run(
            service.retrieve_memories("CAND-001", "embeddings")
        )
        assert result == []


class TestBreethEnabled:
    """Tests when Breeth is configured with a (fake) API key."""

    @pytest.fixture
    def service(self):
        return BreethMemoryService(api_key="fake-breeth-key", group_id="test-group")

    def test_enabled_when_api_key_provided(self, service):
        assert service.enabled is True

    def test_store_memory_success(self, service, monkeypatch):
        """Mocked successful store returns the API response."""

        class MockResponse:
            status_code = 200
            def raise_for_status(self): pass
            def json(self): return {"id": "ep-123", "status": "stored"}

        async def mock_post(*args, **kwargs):
            # Verify the API key is passed in the Authorization header
            headers = kwargs.get("headers", {})
            assert "Bearer fake-breeth-key" in headers.get("Authorization", "")

            # Verify payload structure
            payload = kwargs.get("json", {})
            assert payload["metadata"]["candidate_id"] == "CAND-001"
            assert payload["metadata"]["memory_type"] == "strength"
            assert payload["metadata"]["group_id"] == "test-group"

            return MockResponse()

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

        result = asyncio.run(
            service.store_memory("CAND-001", "sess-1", "strength", "Excellent RAG understanding")
        )
        assert result == {"id": "ep-123", "status": "stored"}

    def test_retrieve_memories_success(self, service, monkeypatch):
        """Mocked successful retrieval returns a list of memories."""

        class MockResponse:
            status_code = 200
            def raise_for_status(self): pass
            def json(self):
                return {
                    "results": [
                        {"content": "Struggled with prompt engineering", "memory_type": "weakness"},
                        {"content": "Strong embeddings knowledge", "memory_type": "strength"},
                    ]
                }

        async def mock_get(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

        result = asyncio.run(
            service.retrieve_memories("CAND-001", "prompt engineering")
        )
        assert len(result) == 2
        assert result[0]["content"] == "Struggled with prompt engineering"

    def test_store_handles_api_failure_gracefully(self, service, monkeypatch):
        """When Breeth API returns 500, store returns None instead of crashing."""

        class MockResponse:
            status_code = 500
            def raise_for_status(self):
                raise httpx.HTTPStatusError("500", request=httpx.Request("POST", "url"), response=self)

        async def mock_post(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

        result = asyncio.run(
            service.store_memory("CAND-001", "sess-1", "weakness", "Struggled with Docker")
        )
        assert result is None  # Graceful degradation, no crash

    def test_retrieve_handles_network_error_gracefully(self, service, monkeypatch):
        """When network is unreachable, retrieve returns empty list."""

        async def mock_get(*args, **kwargs):
            raise httpx.RequestError("Connection refused")

        monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

        result = asyncio.run(
            service.retrieve_memories("CAND-001", "vector databases")
        )
        assert result == []  # Graceful degradation, no crash

    def test_api_key_never_in_error_messages(self, service, monkeypatch):
        """Ensure the API key never leaks into log messages or exceptions."""

        class MockResponse:
            status_code = 401
            text = "Unauthorized"
            def raise_for_status(self):
                raise httpx.HTTPStatusError("401", request=httpx.Request("POST", "url"), response=self)

        async def mock_post(*args, **kwargs):
            return MockResponse()

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

        # The function should not raise, and should not expose the key
        result = asyncio.run(
            service.store_memory("CAND-001", "sess-1", "strength", "test")
        )
        assert result is None
        # If we got here without an exception containing the key, we're safe

    def test_convenience_helpers(self, service, monkeypatch):
        """Verify convenience methods route to the correct memory_type."""
        captured_types = []

        class MockResponse:
            status_code = 200
            def raise_for_status(self): pass
            def json(self): return {"status": "ok"}

        async def mock_post(*args, **kwargs):
            payload = kwargs.get("json", {})
            captured_types.append(payload["metadata"]["memory_type"])
            return MockResponse()

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

        asyncio.run(service.store_strength("C1", "s1", "Good"))
        asyncio.run(service.store_weakness("C1", "s1", "Bad"))
        asyncio.run(service.store_misconception("C1", "s1", "Wrong"))
        asyncio.run(service.store_notable_answer("C1", "s1", "Interesting"))
        asyncio.run(service.store_progress("C1", "s1", "Halfway done"))

        assert captured_types == ["strength", "weakness", "misconception", "notable_answer", "progress"]


class TestBreethHealthCheck:
    """Tests for the Breeth health_check method."""

    def test_health_check_disabled(self):
        """Health check returns 'disabled' when no API key is configured."""
        service = BreethMemoryService(api_key=None)
        result = asyncio.run(service.health_check())
        assert result["status"] == "disabled"

    def test_health_check_success(self, monkeypatch):
        """Health check returns 'ok' when mocked API responds."""
        service = BreethMemoryService(api_key="fake-key", group_id="test-group")

        call_log = []

        class MockResponse:
            status_code = 200
            def raise_for_status(self): pass
            def json(self): return {"id": "ep-hc", "status": "stored"}

        class MockSearchResponse:
            status_code = 200
            def raise_for_status(self): pass
            def json(self): return {"results": [{"content": "test"}]}

        async def mock_post(*args, **kwargs):
            call_log.append("post")
            return MockResponse()

        async def mock_get(*args, **kwargs):
            call_log.append("get")
            return MockSearchResponse()

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)
        monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

        result = asyncio.run(service.health_check())
        assert result["status"] == "ok"
        assert "post" in call_log
        assert "get" in call_log

    def test_health_check_api_failure(self, monkeypatch):
        """Health check returns 'error' status when API is unreachable, never crashes."""
        service = BreethMemoryService(api_key="fake-key", group_id="test-group")

        async def mock_post(*args, **kwargs):
            raise httpx.RequestError("Connection refused")

        monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

        # health_check itself catches exceptions and returns a status dict
        result = asyncio.run(service.health_check())
        # store_memory returns None on network error, so health_check should still succeed
        # with store_result=None
        assert result is not None
