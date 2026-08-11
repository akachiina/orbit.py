from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Conversation:
    """Represents a chat conversation.

    Fields mapped from the ``POST /conversations/get`` endpoint.
    """

    id: str
    name: Optional[str]
    type: str
    photo_url: Optional[str]
    last_message: Optional[str]
    last_message_at: Optional[str]
    last_message_sender_id: Optional[str]
    unread_count: int
    member_count: int
    is_pinned: bool
    is_muted: bool

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Conversation:
        """Create a Conversation from raw API response data.

        Args:
            data: Dictionary from the ``/conversations/get`` endpoint.
        """
        return cls(
            id=data.get("id", data.get("conversationId", "")),
            name=data.get("name"),
            type=data.get("type", "direct"),
            photo_url=data.get("photo_url") or data.get("photoUrl"),
            last_message=data.get("last_message") or data.get("lastMessage"),
            last_message_at=data.get("last_message_at") or data.get("lastMessageAt"),
            last_message_sender_id=data.get("last_message_sender_id"),
            unread_count=int(data.get("unread_count", data.get("unreadCount", 0))),
            member_count=int(data.get("member_count", 0)),
            is_pinned=bool(data.get("is_pinned", False)),
            is_muted=bool(data.get("is_muted", False)),
        )

    def __repr__(self) -> str:
        return f"<Conversation id={self.id!r} name={self.name!r}>"
