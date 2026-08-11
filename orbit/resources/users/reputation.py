"""Reputation resource -- voting on user reputations and retrieving voters."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient


class ReputationResource:
    """Resource for reputation voting operations.

    Accessed via ``client.users.reputation``.

    Handles casting reputation votes (cool, fan, trusty, sexy) and
    retrieving who voted for a given type.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def vote(self, user_id: str, reputation_type: str) -> dict[str, Any]:
        """Vote on a user's reputation.

        Args:
            user_id: The user ID to vote on.
            reputation_type: Vote type. Accepted values:
                ``"cool"``, ``"fan"``, ``"trusty"``, ``"sexy"``.

        Returns:
            API response payload.
        """
        return await self._http.vote_reputation(user_id, reputation_type)

    async def get_voters(
        self, reputation_type: str = "cool"
    ) -> dict[str, Any]:
        """Get users who voted for a specific reputation type.

        Returns voters for the current user's profile.

        Args:
            reputation_type: The reputation vote type to query.
                Defaults to ``"cool"``. Accepted values:
                ``"cool"``, ``"fan"``, ``"trusty"``, ``"sexy"``.

        Returns:
            API response containing voters data.
        """
        return await self._http.get_reputation_voters(reputation_type)
