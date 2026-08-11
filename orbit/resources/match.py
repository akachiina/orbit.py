from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class MatchResource:
    """Resource for matchmaking/dating operations.

    Accessed via ``client.match``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def enter_queue(self) -> dict[str, Any]:
        """Enter the matchmaking queue."""
        return await self._http.enter_match_queue()

    async def leave_queue(self) -> dict[str, Any]:
        """Leave the matchmaking queue."""
        return await self._http.leave_match_queue()
