from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.short import Short


class ShortsResource:
    """Resource for shorts/vaps operations.

    Accessed via ``client.shorts``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_feed(
        self, limit: int = 20, offset: int = 0
    ) -> list[Short]:
        """Get the shorts feed.

        Args:
            limit: Maximum number of shorts.
            offset: Number to skip.
        """
        from ..models.short import Short
        data = await self._http.get_shorts_feed(limit=limit, offset=offset)
        return [Short.from_data(s) for s in data]

    async def get_user(self, user_id: str) -> list[Short]:
        """Get shorts for a specific user.

        Args:
            user_id: The user's ID.
        """
        from ..models.short import Short
        data = await self._http.get_user_shorts(user_id)
        return [Short.from_data(s) for s in data]

    async def get(self, short_id: str) -> Short:
        """Get a single short by ID.

        Args:
            short_id: The short ID.
        """
        from ..models.short import Short
        data = await self._http.get_short(short_id)
        return Short.from_data(data)

    async def like(self, short_id: str) -> dict[str, Any]:
        """Like a short.

        Args:
            short_id: The short ID to like.
        """
        return await self._http.like_short(short_id)

    async def unlike(self, short_id: str) -> dict[str, Any]:
        """Unlike a short.

        Args:
            short_id: The short ID.
        """
        return await self._http.unlike_short(short_id)

    async def favorite(self, short_id: str) -> dict[str, Any]:
        """Favorite a short.

        Args:
            short_id: The short ID.
        """
        return await self._http.favorite_short(short_id)

    async def view(self, short_id: str) -> dict[str, Any]:
        """Register a view on a short.

        Args:
            short_id: The short ID.
        """
        return await self._http.view_short(short_id)

    async def get_comments(self, short_id: str) -> list[dict[str, Any]]:
        """Get comments on a short.

        Args:
            short_id: The short ID.
        """
        return await self._http.get_short_comments(short_id)

    async def add_comment(
        self, short_id: str, content: str
    ) -> dict[str, Any]:
        """Add a comment to a short.

        Args:
            short_id: The short ID.
            content: Comment text.
        """
        return await self._http.add_short_comment(short_id, content)

    async def delete_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a short comment.

        Args:
            comment_id: The comment ID.
        """
        return await self._http.delete_short_comment(comment_id)

    async def get_favorites(
        self, limit: int = 20, offset: int = 0
    ) -> list[Short]:
        """Get favorited shorts.

        Args:
            limit: Maximum number of shorts.
            offset: Number to skip.
        """
        from ..models.short import Short
        data = await self._http.get_short_favorites(limit=limit, offset=offset)
        return [Short.from_data(s) for s in data]

    async def create(self, file_path: str, caption: str = "") -> dict[str, Any]:
        """Upload/create a new short video.

        Args:
            file_path: Path to the video file.
            caption: Optional caption.
        """
        return await self._http.create_short(file_path, caption=caption)

    async def delete(self, short_id: str) -> dict[str, Any]:
        """Delete a short.

        Args:
            short_id: The short ID to delete.
        """
        return await self._http.delete_short(short_id)

    async def report(self, short_id: str, reason: str) -> dict[str, Any]:
        """Report a short.

        Args:
            short_id: The short ID.
            reason: Report reason.
        """
        return await self._http.report_short(short_id, reason)

    async def get_user_likes(self, user_id: str) -> list[Short]:
        """Get shorts liked by a user.

        Args:
            user_id: The user's ID.

        Returns:
            List of :class:`~orbit.models.short.Short` objects.
        """
        from ..models.short import Short
        data = await self._http.get_short_user_likes(user_id)
        return [Short.from_data(s) for s in data]

    async def get_user_stats(self, user_id: str) -> dict[str, Any]:
        """Get short statistics for a user.

        Args:
            user_id: The user's ID.
        """
        return await self._http.get_short_user_stats(user_id)

    # --- Live Streams ---

    async def start_live(self) -> dict[str, Any]:
        """Start a live streaming session."""
        return await self._http.start_live()

    async def end_live(self) -> dict[str, Any]:
        """End the current live streaming session."""
        return await self._http.end_live()

    async def get_active_lives(self) -> list[dict[str, Any]]:
        """Fetch currently active live streams."""
        return await self._http.get_active_lives()

    async def join_live(self, live_id: str) -> dict[str, Any]:
        """Join a live stream.

        Args:
            live_id: The live session ID.
        """
        return await self._http.join_live(live_id)

    async def report_live(self, live_id: str, reason: str) -> dict[str, Any]:
        """Report a live stream.

        Args:
            live_id: The live session ID.
            reason: Report reason.
        """
        return await self._http.report_live(live_id, reason)
