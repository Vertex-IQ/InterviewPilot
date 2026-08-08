import logging
from typing import Any, Dict, List, Optional
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class BreethServiceError(Exception):
    """Base exception for Breeth memory service errors."""
    pass


class BreethMemoryService:
    """
    Long-term memory service backed by the Breeth REST API.

    Stores meaningful interview insights (not raw conversation dumps)
    and retrieves relevant memories to inform future questions.

    Designed to degrade gracefully — if Breeth is unavailable,
    the interview continues without long-term memory.
    """

    BASE_URL = "https://api.thebreeth.com/v1"

    _UNSET = object()  # sentinel to distinguish "not provided" from "explicitly None"

    def __init__(
        self,
        api_key: Optional[str] = _UNSET,
        group_id: Optional[str] = None,
    ):
        # If api_key was explicitly passed (including None), use it as-is.
        # If not passed at all (_UNSET), fall back to settings.
        if api_key is BreethMemoryService._UNSET:
            self._api_key = settings.BREETH_API_KEY
        else:
            self._api_key = api_key
        self._group_id = group_id or settings.BREETH_GROUP_ID
        self._enabled = bool(self._api_key)

    @property
    def enabled(self) -> bool:
        """Returns True if Breeth is configured and available."""
        return self._enabled

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    # ─── STORE ────────────────────────────────────────────────

    async def store_memory(
        self,
        candidate_id: str,
        session_id: str,
        memory_type: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Store a single meaningful fact about the interview.

        Args:
            candidate_id: The candidate this memory belongs to.
            session_id: The current interview session.
            memory_type: Category such as 'strength', 'weakness',
                         'misconception', 'progress', 'notable_answer'.
            content: The human-readable insight to remember.
            metadata: Optional extra context (e.g. curriculum_day, topic).

        Returns:
            The API response dict on success, or None if Breeth is unavailable.
        """
        if not self._enabled:
            logger.debug("Breeth memory is not configured — skipping store.")
            return None

        payload: Dict[str, Any] = {
            "content": content,
            "metadata": {
                "candidate_id": candidate_id,
                "session_id": session_id,
                "memory_type": memory_type,
                "group_id": self._group_id,
                **(metadata or {}),
            },
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/episodes",
                    headers=self._headers(),
                    json=payload,
                    timeout=15.0,
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            # Never log the raw request (contains the API key in headers)
            logger.warning(
                "Breeth API returned status %s while storing memory.",
                e.response.status_code,
            )
            return None
        except httpx.RequestError:
            logger.warning("Network error contacting Breeth — memory not stored.")
            return None
        except Exception:
            logger.warning("Unexpected error storing Breeth memory.")
            return None

    # ─── RETRIEVE ─────────────────────────────────────────────

    async def retrieve_memories(
        self,
        candidate_id: str,
        query: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Search Breeth for memories relevant to a candidate and query.

        Args:
            candidate_id: Filter memories to this candidate.
            query: Natural-language search query.
            limit: Maximum number of results.

        Returns:
            A list of memory dicts, or an empty list if Breeth is unavailable.
        """
        if not self._enabled:
            logger.debug("Breeth memory is not configured — skipping retrieval.")
            return []

        params: Dict[str, Any] = {
            "q": query,
            "limit": limit,
            "metadata.candidate_id": candidate_id,
            "metadata.group_id": self._group_id,
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    headers=self._headers(),
                    params=params,
                    timeout=15.0,
                )
                response.raise_for_status()
                data = response.json()
                # The API may return results under a 'results' key or as a list
                if isinstance(data, list):
                    return data
                return data.get("results", data.get("episodes", []))
        except httpx.HTTPStatusError as e:
            logger.warning(
                "Breeth API returned status %s during retrieval.",
                e.response.status_code,
            )
            return []
        except httpx.RequestError:
            logger.warning("Network error contacting Breeth — returning empty memories.")
            return []
        except Exception:
            logger.warning("Unexpected error retrieving Breeth memories.")
            return []

    # ─── CONVENIENCE HELPERS ──────────────────────────────────

    async def store_strength(
        self, candidate_id: str, session_id: str, content: str, **extra
    ) -> Optional[Dict[str, Any]]:
        return await self.store_memory(candidate_id, session_id, "strength", content, extra or None)

    async def store_weakness(
        self, candidate_id: str, session_id: str, content: str, **extra
    ) -> Optional[Dict[str, Any]]:
        return await self.store_memory(candidate_id, session_id, "weakness", content, extra or None)

    async def store_misconception(
        self, candidate_id: str, session_id: str, content: str, **extra
    ) -> Optional[Dict[str, Any]]:
        return await self.store_memory(candidate_id, session_id, "misconception", content, extra or None)

    async def store_notable_answer(
        self, candidate_id: str, session_id: str, content: str, **extra
    ) -> Optional[Dict[str, Any]]:
        return await self.store_memory(candidate_id, session_id, "notable_answer", content, extra or None)

    async def store_progress(
        self, candidate_id: str, session_id: str, content: str, **extra
    ) -> Optional[Dict[str, Any]]:
        return await self.store_memory(candidate_id, session_id, "progress", content, extra or None)

    # ─── HEALTH CHECK ─────────────────────────────────────────

    async def health_check(self) -> Dict[str, Any]:
        """
        Sends a minimal store + search to verify the Breeth connection.
        Returns a dict with 'status' and details on success.
        Returns a dict with 'status': 'disabled' if not configured.
        Returns a dict with 'status': 'error' on failure.
        """
        if not self._enabled:
            return {"status": "disabled", "message": "BREETH_API_KEY is not configured."}

        try:
            # 1. Write a harmless test memory
            store_result = await self.store_memory(
                candidate_id="health-check",
                session_id="health-check",
                memory_type="health_check",
                content="InterviewPilot Breeth connection test",
            )
            # 2. Search for it
            search_result = await self.retrieve_memories(
                candidate_id="health-check",
                query="InterviewPilot connection test",
                limit=1,
            )
            return {
                "status": "ok",
                "store_result": store_result,
                "search_results_count": len(search_result),
            }
        except Exception:
            return {"status": "error", "message": "Breeth health check failed."}


# Global singleton — gracefully disabled when API key is absent
breeth_service = BreethMemoryService()
