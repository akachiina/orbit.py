from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Status:
    """Represents a status/story.

    Fields inferred from the ``GET /status/list`` endpoint.
    """

    id: str
    user_id: str
    username: str
    content: Optional[str]
    media_url: Optional[str]
    media_type: Optional[str]
    created_at: str
    views_count: int
    reactions_count: int
    comments_count: int
    is_viewed: bool

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Status:
        """Create a Status from raw API response data.

        Args:
            data: Dictionary from the ``/status/list`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            user_id=data.get("user_id", data.get("userId", "")),
            username=data.get("username", ""),
            content=data.get("content"),
            media_url=data.get("media_url") or data.get("mediaUrl"),
            media_type=data.get("media_type") or data.get("mediaType"),
            created_at=data.get("created_at", ""),
            views_count=int(data.get("views_count", 0)),
            reactions_count=int(data.get("reactions_count", 0)),
            comments_count=int(data.get("comments_count", 0)),
            is_viewed=bool(data.get("is_viewed", False)),
        )

    def __repr__(self) -> str:
        return f"<Status id={self.id!r} user={self.username!r}>"
