from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Message:
    """Represents a chat message.

    Fields mapped from the ``POST /messages/get`` endpoint.
    """

    id: str
    conversation_id: Optional[str]
    text: Optional[str]
    image_url: Optional[str]
    audio_url: Optional[str]
    audio_duration: Optional[float]
    gif_url: Optional[str]
    document_url: Optional[str]
    document_file_name: Optional[str]
    video_url: Optional[str]
    transcription: Optional[str]
    sender_id: str
    timestamp: str
    is_edited: bool
    expires_at: Optional[str]
    sender_name: Optional[str]
    sender_avatar: Optional[str]
    sender_bubble_radius: int
    sender_bubble_glass_mode: bool
    sender_bubble_gradient: bool
    sender_bubble_style: str
    sender_bubble_effect: str
    frame_url: Optional[str]
    sender_frame: Optional[str]
    is_read: bool
    reply_to_message_id: Optional[str]
    reply_to_message_text: Optional[str]
    reply_to_sender_name: Optional[str]
    message_type: str
    forwarded_post_id: Optional[str]
    forwarded_post_caption: Optional[str]
    forwarded_post_image_url: Optional[str]
    forwarded_post_author_name: Optional[str]
    forwarded_post_author_username: Optional[str]
    forwarded_post_author_avatar: Optional[str]
    forwarded_media: Optional[Any]
    is_starred: bool
    reactions: dict[str, str]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Message:
        """Create a Message from raw API response data.

        Args:
            data: Dictionary from the ``/messages/get`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            conversation_id=data.get("conversationId"),
            text=data.get("text"),
            image_url=data.get("image_url"),
            audio_url=data.get("audio_url"),
            audio_duration=float(data["audio_duration"]) if data.get("audio_duration") is not None else None,
            gif_url=data.get("gif_url"),
            document_url=data.get("document_url"),
            document_file_name=data.get("document_file_name"),
            video_url=data.get("video_url"),
            transcription=data.get("transcription"),
            sender_id=data.get("sender_id", ""),
            timestamp=data.get("timestamp", ""),
            is_edited=bool(data.get("is_edited", False)),
            expires_at=data.get("expires_at"),
            sender_name=data.get("senderName"),
            sender_avatar=data.get("senderAvatar"),
            sender_bubble_radius=int(data.get("sender_bubble_radius", 20)),
            sender_bubble_glass_mode=bool(data.get("sender_bubble_glass_mode", False)),
            sender_bubble_gradient=bool(data.get("sender_bubble_gradient", False)),
            sender_bubble_style=data.get("sender_bubble_style", "standard"),
            sender_bubble_effect=data.get("sender_bubble_effect", "none"),
            frame_url=data.get("frameUrl"),
            sender_frame=data.get("senderFrame"),
            is_read=bool(data.get("is_read", False)),
            reply_to_message_id=data.get("reply_to_message_id"),
            reply_to_message_text=data.get("reply_to_message_text"),
            reply_to_sender_name=data.get("reply_to_sender_name"),
            message_type=data.get("message_type", "text"),
            forwarded_post_id=data.get("forwarded_post_id"),
            forwarded_post_caption=data.get("forwarded_post_caption"),
            forwarded_post_image_url=data.get("forwarded_post_image_url"),
            forwarded_post_author_name=data.get("forwarded_post_author_name"),
            forwarded_post_author_username=data.get("forwarded_post_author_username"),
            forwarded_post_author_avatar=data.get("forwarded_post_author_avatar"),
            forwarded_media=data.get("forwarded_media"),
            is_starred=bool(data.get("is_starred", False)),
            reactions=data.get("reactions") or {},
        )

    def __repr__(self) -> str:
        return f"<Message id={self.id!r} type={self.message_type!r} sender={self.sender_name!r}>"
