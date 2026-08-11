from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Short:
    """Represents an Orbit short video (called "Vaps" in the app).

    Fields are inferred from API response patterns. Fields not present
    in the response default to safe values.
    """

    id: str
    user_id: str
    username: str
    author_name: str
    video_url: str
    thumbnail_url: Optional[str]
    caption: Optional[str]
    likes_count: int
    comments_count: int
    views_count: int
    created_at: str

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Short:
        """Create a Short from raw API response data.

        Args:
            data: Dictionary from the ``/shorts`` endpoints.
        """
        return cls(
            id=str(data.get("id", "")),
            user_id=data.get("user_id", ""),
            username=data.get("username", ""),
            author_name=data.get("author_name", ""),
            video_url=data.get("video_url", ""),
            thumbnail_url=data.get("thumbnail_url"),
            caption=data.get("caption"),
            likes_count=int(data.get("likes_count", 0)),
            comments_count=int(data.get("comments_count", 0)),
            views_count=int(data.get("views_count", 0)),
            created_at=data.get("created_at", ""),
        )

    def __repr__(self) -> str:
        return f"<Short id={self.id!r} username={self.username!r}>"
