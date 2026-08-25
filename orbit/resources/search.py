from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class SearchResource:
    """Resource for search operations.

    Accessed via ``client.search``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def query(self, search_query: str) -> dict[str, Any]:
        """Perform a general search across users and posts."""
        return await self._http.search_general(search_query)

    async def user(self, user_id: str) -> dict[str, Any]:
        """Fetch a user profile by ID via the search endpoint."""
        return await self._http.search_user(user_id)

    async def trending_hashtags(self) -> list[Any]:
        """Get trending hashtags."""
        return await self._http.trending_hashtags()

    async def music(self, query: str) -> dict[str, Any]:
        """Search for music via iTunes."""
        return await self._http.search_music(query)

    async def get_global_forum_topics(
        self, page: int = 1
    ) -> dict[str, Any]:
        """Fetch forum topics globally."""
        return await self._http.get_global_forum_topics(page=page)
