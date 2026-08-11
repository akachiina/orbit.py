"""User profile resource -- fetching, searching, and updating user profiles."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from ...http.client import HTTPClient
    from ...models.user import User


class ProfileResource:
    """Resource for user profile operations.

    Accessed via ``client.users.profile``.

    Provides methods to fetch, search, and update user profiles.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_me(self) -> User:
        """Get the current user's profile.

        Returns:
            The authenticated :class:`~orbit.models.user.User`.
        """
        from ...models.user import User
        data = await self._http.get_me()
        return User.from_data(data)

    async def get(self, uid: str) -> User:
        """Get a user profile by UID (query param).

        Args:
            uid: The user's unique identifier.

        Returns:
            A :class:`~orbit.models.user.User` object.
        """
        from ...models.user import User
        data = await self._http.get_user(uid)
        return User.from_data(data)

    async def get_by_path(self, uid: str) -> User:
        """Get a user profile by UID (path parameter variant).

        Args:
            uid: The user's unique identifier.

        Returns:
            A :class:`~orbit.models.user.User` object.
        """
        from ...models.user import User
        data = await self._http.get_user_by_path(uid)
        return User.from_data(data)

    async def update(self, **fields: Any) -> dict[str, Any]:
        """Update the current user's profile.

        Args:
            **fields: Fields to update (e.g. ``name``, ``bio``, ``photo_url``,
                ``cover_url``, ``gender``, ``birthdate``).

        Returns:
            API response payload.
        """
        return await self._http.update_user(fields)

    async def search(self, query: str) -> list[User]:
        """Search for users by free-text query.

        Args:
            query: The search query string.

        Returns:
            List of matching :class:`~orbit.models.user.User` objects.
        """
        from ...models.user import User
        data = await self._http.search_users(query)
        return [User.from_data(u) for u in data]

    async def search_by_username(self, username: str) -> dict[str, Any]:
        """Fetch a user profile by their username.

        Uses the ``GET /search/user-profile`` endpoint to find a
        specific user profile.

        Args:
            username: The username to search for.

        Returns:
            Raw API response dict with user profile data.
        """
        return await self._http.search_user(username)

    async def check_username(self, username: str) -> dict[str, Any]:
        """Check if a username is available.

        Args:
            username: The username to check for availability.

        Returns:
            API response indicating whether the username is available.
        """
        return await self._http.check_username(username)

    async def get_all(self) -> list[User]:
        """Get all non-anonymous users.

        Returns:
            List of :class:`~orbit.models.user.User` objects.
        """
        from ...models.user import User
        data = await self._http.get_all_users()
        return [User.from_data(u) for u in data]
