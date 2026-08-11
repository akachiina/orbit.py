from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class GameResource:
    """Resource for game and mission operations.

    Accessed via ``client.games``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def list(self) -> list[dict[str, Any]]:
        """Get available games."""
        return await self._http.get_games()

    async def get_ranking(self) -> list[dict[str, Any]]:
        """Get global game ranking."""
        return await self._http.get_game_ranking()

    async def submit_score(
        self, game_id: str, score: int
    ) -> dict[str, Any]:
        """Submit a game score.

        Args:
            game_id: The game ID.
            score: The score to submit.
        """
        return await self._http.submit_game_score(game_id, score)

    async def get_missions(self) -> list[dict[str, Any]]:
        """Get available missions."""
        return await self._http.get_missions()

    async def claim_mission(self, mission_id: str) -> dict[str, Any]:
        """Claim a mission reward.

        Args:
            mission_id: The mission ID.
        """
        return await self._http.claim_mission(mission_id)
