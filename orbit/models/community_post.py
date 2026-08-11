from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class CommunityPost:
    """Represents a post in a community feed.

    Community posts have a different structure than global posts
    (e.g. ``content`` instead of ``caption``, ``user_name`` instead of ``author``).

    Fields mapped from the ``GET /communities/{id}/feed`` endpoint.
    """

    id: str
    content: str
    created_at: str
    likes_count: int
    comments_count: int
    user_id: str
    user_name: str
    photo_url: Optional[str]
    photo_frame: Optional[str]
    author_bio_font: Optional[str]
    author_theme_color: Optional[str]
    author_glow_effect: Optional[str]
    media_url: Optional[str]
    media_type: Optional[str]
    is_liked: bool
    is_author: bool
    is_poll: bool
    poll_question: Optional[str]
    poll_options: Optional[Any]
    background_style: Optional[str]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> CommunityPost:
        """Create a CommunityPost from raw API response data.

        Args:
            data: Dictionary from the ``/communities/{id}/feed`` endpoint.
        """
        return cls(
            id=str(data.get("id", "")),
            content=data.get("content", ""),
            created_at=data.get("created_at", ""),
            likes_count=int(data.get("likes_count", 0)),
            comments_count=int(data.get("comments_count", 0)),
            user_id=data.get("user_id", ""),
            user_name=data.get("user_name", ""),
            photo_url=data.get("photo_url"),
            photo_frame=data.get("photo_frame"),
            author_bio_font=data.get("author_bio_font"),
            author_theme_color=data.get("author_theme_color"),
            author_glow_effect=data.get("author_glow_effect"),
            media_url=data.get("media_url"),
            media_type=data.get("media_type"),
            is_liked=bool(data.get("is_liked", False)),
            is_author=bool(data.get("is_author", False)),
            is_poll=bool(data.get("is_poll", False)),
            poll_question=data.get("poll_question"),
            poll_options=data.get("poll_options"),
            background_style=data.get("background_style"),
        )

    def __repr__(self) -> str:
        return f"<CommunityPost id={self.id!r} user={self.user_name!r}>"
