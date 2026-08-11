from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Testimonial:
    """Represents a testimonial/recommendation.

    Fields inferred from the ``GET /testimonials/list-received`` endpoint.
    """

    id: str
    content: str
    author_id: str
    author_name: str
    author_avatar: Optional[str]
    target_id: str
    created_at: str
    is_approved: bool

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Testimonial:
        """Create a Testimonial from raw API response data.

        Args:
            data: Dictionary from the ``/testimonials`` endpoints.
        """
        return cls(
            id=data.get("id", ""),
            content=data.get("content", ""),
            author_id=data.get("author_id", data.get("authorId", "")),
            author_name=data.get("author_name", data.get("authorName", "")),
            author_avatar=data.get("author_avatar") or data.get("authorAvatar"),
            target_id=data.get("target_id", data.get("targetId", "")),
            created_at=data.get("created_at", ""),
            is_approved=bool(data.get("is_approved", True)),
        )

    def __repr__(self) -> str:
        return f"<Testimonial id={self.id!r} author={self.author_name!r}>"
