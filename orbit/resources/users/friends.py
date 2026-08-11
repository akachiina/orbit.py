"""Friends resource -- managing friend lists, requests, and relationships."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient
    from ...models.user import User


class FriendsResource:
    """Resource for friend management operations.

    Accessed via ``client.users.friends``.

    Handles friend lists, friend requests, adding/removing friends.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_friends(self) -> list[User]:
        """Get the current user's friends list.

        Returns:
            List of :class:`~orbit.models.user.User` objects.
        """
        from ...models.user import User
        data = await self._http.get_friends()
        return [User.from_data(u) for u in data]

    async def get_user_friends(self, user_id: str) -> list[User]:
        """Get friends of a specific user.

        Args:
            user_id: The target user's ID.

        Returns:
            List of :class:`~orbit.models.user.User` objects.
        """
        from ...models.user import User
        data = await self._http.get_user_friends(user_id)
        return [User.from_data(u) for u in data]

    async def add_friend(self, user_id: str) -> dict[str, Any]:
        """Send a friend request to a user.

        Args:
            user_id: The target user's ID.

        Returns:
            API response payload.
        """
        return await self._http.add_friend(user_id)

    async def remove_friend(self, user_id: str) -> dict[str, Any]:
        """Remove a friend.

        Args:
            user_id: The friend's user ID.

        Returns:
            API response payload.
        """
        return await self._http.remove_friend(user_id)

    async def get_requests(self) -> list[dict[str, Any]]:
        """Get pending friend requests.

        Returns:
            List of pending friend request objects.
        """
        return await self._http.get_friend_requests()

    async def accept_request(self, user_id: str) -> dict[str, Any]:
        """Accept a friend request.

        Args:
            user_id: The user ID who sent the request.

        Returns:
            API response payload.
        """
        return await self._http.accept_friend_request(user_id)
