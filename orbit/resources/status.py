from __future__ import annotations

from typing import TYPE_CHECKING, Any, Union

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.status import Status

from ..enums import StatusMediaType


class StatusResource:
    """Resource for status/story operations.

    Accessed via ``client.status``. Statuses are called "Echo" in the app.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def list(self, refresh: bool = True) -> list[Status]:
        """Get the status list.

        Args:
            refresh: Whether to force a refresh from the server.
        """
        from ..models.status import Status
        raw = await self._http.get_statuses(refresh=refresh)
        items = raw.get("data", raw) if isinstance(raw, dict) else raw
        return [Status.from_data(s) for s in items]

    async def create(
        self,
        content: str = "",
        *,
        media_type: Union[StatusMediaType, str],
        media_url: str,
    ) -> dict[str, Any]:
        """Create a new status/story (called "Echo" in the app).

        The API rejects text-only statuses; media is always required.

        Args:
            content: Optional caption.
            media_type: Content type (image, video or audio).
            media_url: CDN URL of the uploaded media.
        """
        mt = media_type.value if isinstance(media_type, StatusMediaType) else media_type
        return await self._http.create_status(
            content, media_type=mt, media_url=media_url
        )

    async def delete(self, status_id: str) -> dict[str, Any]:
        """Delete a status.

        Args:
            status_id: The status ID.
        """
        return await self._http.delete_status(status_id)

    async def mark_viewed(self, status_id: str) -> dict[str, Any]:
        """Mark a status as viewed.

        Args:
            status_id: The status ID.
        """
        return await self._http.mark_status_viewed(status_id)

    async def get_viewers(self, status_id: str) -> list[dict[str, Any]]:
        """Get viewers of a status.

        Args:
            status_id: The status ID.
        """
        return await self._http.get_status_viewers(status_id)

    async def report(self, status_id: str, reason: str) -> dict[str, Any]:
        """Report a status.

        Args:
            status_id: The status ID.
            reason: Report reason.
        """
        return await self._http.report_status(status_id, reason)

    async def toggle_reaction(
        self, status_id: str, emoji: str
    ) -> dict[str, Any]:
        """Toggle a reaction on a status.

        Args:
            status_id: The status ID.
            emoji: The emoji reaction.
        """
        return await self._http.toggle_status_reaction(status_id, emoji)

    async def get_reactions(self, status_id: str) -> list[dict[str, Any]]:
        """Get reactions on a status.

        Args:
            status_id: The status ID.
        """
        return await self._http.get_status_reactions(status_id)

    async def add_comment(
        self, status_id: str, content: str
    ) -> dict[str, Any]:
        """Add a comment to a status.

        Args:
            status_id: The status ID.
            content: Comment text.
        """
        return await self._http.add_status_comment(status_id, content)

    async def delete_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a status comment.

        Args:
            comment_id: The comment ID.
        """
        return await self._http.delete_status_comment(comment_id)

    async def get_comments(self, status_id: str) -> list[dict[str, Any]]:
        """Get comments on a status.

        Args:
            status_id: The status ID.
        """
        return await self._http.get_status_comments(status_id)
