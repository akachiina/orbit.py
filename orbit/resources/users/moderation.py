"""Moderation resource -- blocking, unblocking, and reporting users."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient
    from ...models.user import User


class ModerationResource:
    """Resource for user moderation operations.

    Accessed via ``client.users.moderation``.

    Handles blocking, unblocking, listing blocked users, and reporting.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def block(self, user_id: str) -> dict[str, Any]:
        """Block a user.

        Args:
            user_id: The user ID to block.

        Returns:
            API response payload.
        """
        return await self._http.block_user(user_id)

    async def unblock(self, user_id: str) -> dict[str, Any]:
        """Unblock a user.

        Args:
            user_id: The user ID to unblock.

        Returns:
            API response payload.
        """
        return await self._http.unblock_user(user_id)

    async def get_blocked(self) -> list[User]:
        """Get blocked users.

        Returns:
            List of :class:`~orbit.models.user.User` objects.
        """
        from ...models.user import User
        data = await self._http.get_blocked_users()
        return [User.from_data(u) for u in data]

    async def report(
        self, user_id: str, reason: str, description: str = ""
    ) -> dict[str, Any]:
        """Report a user.

        Args:
            user_id: The user ID to report.
            reason: Report reason (e.g. ``"spam"``, ``"harassment"``).
            description: Optional detailed description of the issue.

        Returns:
            API response payload.
        """
        return await self._http.report_user(user_id, reason, description)
