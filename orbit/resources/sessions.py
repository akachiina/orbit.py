from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class SessionsResource:
    """Resource for session management operations.

    Accessed via ``client.sessions``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_all(self) -> list[dict[str, Any]]:
        """Fetch active sessions."""
        return await self._http.get_sessions()

    async def revoke(self, session_id: str) -> dict[str, Any]:
        """Revoke a session.

        Args:
            session_id: The session ID to revoke.
        """
        return await self._http.revoke_session(session_id)

    async def revoke_all_other(self) -> dict[str, Any]:
        """Revoke all other sessions."""
        return await self._http.revoke_all_other_sessions()
