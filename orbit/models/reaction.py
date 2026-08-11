from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Reaction:
    """Represents a reaction on a post or comment.

    Fields mapped from the ``GET /reactions/get_for_post`` endpoint.
    """

    type: str
    created_at: str
    uid: str
    name: str
    username: str
    avatar: Optional[str]
    frame: Optional[str]
    author_bio_font: Optional[str]
    author_theme_color: Optional[str]
    author_glow_effect: Optional[str]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Reaction:
        """Create a Reaction from raw API response data.

        Args:
            data: Dictionary from the ``/reactions/get_for_post`` endpoint.
        """
        return cls(
            type=data.get("type", ""),
            created_at=data.get("created_at", ""),
            uid=data.get("uid", ""),
            name=data.get("name", ""),
            username=data.get("username", ""),
            avatar=data.get("avatar"),
            frame=data.get("frame"),
            author_bio_font=data.get("author_bio_font"),
            author_theme_color=data.get("author_theme_color"),
            author_glow_effect=data.get("author_glow_effect"),
        )

    def __repr__(self) -> str:
        return f"<Reaction type={self.type!r} user={self.username!r}>"
