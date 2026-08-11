from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Notification:
    """Represents a user notification.

    Fields mapped from the ``POST /notifications/list`` endpoint.
    """

    id: str
    receiver_id: str
    sender_id: str
    type: str
    message: Optional[str]
    entity_id: Optional[str]
    community_id: Optional[str]
    community_name: Optional[str]
    channel_name: Optional[str]
    is_read: bool
    is_reply: bool
    created_at: str
    sender_name: Optional[str]
    sender_avatar_url: Optional[str]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Notification:
        """Create a Notification from raw API response data.

        Args:
            data: Dictionary from the ``/notifications/list`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            receiver_id=data.get("receiver_id", data.get("receiverId", "")),
            sender_id=data.get("sender_id", data.get("senderId", "")),
            type=data.get("type", ""),
            message=data.get("message"),
            entity_id=data.get("entity_id", data.get("entityId")),
            community_id=data.get("community_id", data.get("communityId")),
            community_name=data.get("communityName"),
            channel_name=data.get("channelName"),
            is_read=bool(data.get("is_read", data.get("isRead", False))),
            is_reply=bool(data.get("isReply", False)),
            created_at=data.get("created_at", ""),
            sender_name=data.get("sender_name"),
            sender_avatar_url=data.get("sender_avatar_url"),
        )

    def __repr__(self) -> str:
        return f"<Notification id={self.id!r} type={self.type!r}>"
