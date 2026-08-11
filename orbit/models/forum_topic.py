from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class ForumTopic:
    """Represents a forum topic in a community.

    Fields mapped from the ``GET /communities/{id}/forum-topics`` endpoint.
    """

    id: str
    title: str
    created_at: str
    last_reply_at: Optional[str]
    post_count: int
    author_name: str
    last_reply_user_name: Optional[str]
    is_author: bool

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> ForumTopic:
        """Create a ForumTopic from raw API response data.

        Args:
            data: Dictionary from the ``/communities/{id}/forum-topics`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            title=data.get("title", ""),
            created_at=data.get("created_at", ""),
            last_reply_at=data.get("last_reply_at"),
            post_count=int(data.get("post_count", 0)),
            author_name=data.get("author_name", ""),
            last_reply_user_name=data.get("last_reply_user_name"),
            is_author=bool(data.get("is_author", False)),
        )

    def __repr__(self) -> str:
        return f"<ForumTopic id={self.id!r} title={self.title!r}>"
