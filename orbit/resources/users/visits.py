"""Visits resource -- tracking and managing profile visits."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient


class VisitsResource:
    """Resource for profile visit operations.

    Accessed via ``client.users.visits``.

    Handles viewing who visited your profile, registering visits to
    other profiles, and clearing visit history.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_visitors(self) -> list[dict[str, Any]]:
        """Get profile visitors.

        Returns:
            List of visit records.
        """
        return await self._http.get_visits()

    async def register(self, visited_user_id: str) -> dict[str, Any]:
        """Register a profile visit.

        Args:
            visited_user_id: The ID of the user whose profile was visited.

        Returns:
            API response payload.
        """
        return await self._http.register_visit(visited_user_id)

    async def clear(self) -> dict[str, Any]:
        """Clear visit history.

        Returns:
            API response payload.
        """
        return await self._http.clear_visits()
