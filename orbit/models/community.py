from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Community:
    """Represents an Orbit community.

    Fields mapped from the ``GET /communities/{id}`` endpoint.
    """

    id: str
    name: str
    description: Optional[str]
    image_url: Optional[str]
    background_url: Optional[str]
    members: int
    views: int
    active_polls: int
    events: int
    user_role: Optional[str]
    is_member: bool
    has_channels: bool
    has_public_chat: bool
    chat_unread_count: int

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Community:
        """Create a Community from raw API response data.

        Args:
            data: Dictionary from the ``/communities/{id}`` endpoint.
        """
        stats = data.get("stats", {})
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            description=data.get("description"),
            image_url=data.get("image_url"),
            background_url=data.get("background_url"),
            members=int(stats.get("members", 0)),
            views=int(stats.get("views", 0)),
            active_polls=int(stats.get("active_polls", 0)),
            events=int(stats.get("events", 0)),
            user_role=data.get("user_role"),
            is_member=bool(data.get("is_member", False)),
            has_channels=bool(data.get("has_channels", False)),
            has_public_chat=bool(data.get("has_public_chat", False)),
            chat_unread_count=int(data.get("chat_unread_count", 0)),
        )

    def __repr__(self) -> str:
        return f"<Community id={self.id!r} name={self.name!r} members={self.members}>"
