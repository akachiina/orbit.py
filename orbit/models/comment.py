from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Comment:
    id: str
    post_id: str
    user_id: str
    content: Optional[str]
    parent_id: Optional[str]
    created_at: str
    author_name: str
    author_username: str
    author_avatar: Optional[str]
    reply_count: int
    reaction_count: int
    gif_url: Optional[str]
    audio_url: Optional[str]
    sticker_url: Optional[str] = None
    audio_duration: Optional[float] = None
    is_pinned: bool = False
    author_frame: Optional[str] = None
    author_bio_font: Optional[str] = None
    author_theme_color: Optional[str] = None
    author_glow_effect: Optional[str] = None
    author_is_premium: bool = False
    author_premium_tier: int = 0
    my_reaction: Optional[str] = None

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Comment:
        return cls(
            id=data["id"],
            post_id=data["post_id"],
            user_id=data["user_id"],
            content=data.get("content"),
            parent_id=data.get("parent_id"),
            created_at=data["created_at"],
            author_name=data.get("author_name", ""),
            author_username=data.get("author_username", ""),
            author_avatar=data.get("author_avatar"),
            reply_count=int(data.get("reply_count", 0)),
            reaction_count=int(data.get("reaction_count", 0)),
            gif_url=data.get("gif_url"),
            audio_url=data.get("audio_url"),
            sticker_url=data.get("sticker_url"),
            audio_duration=float(data["audio_duration"]) if data.get("audio_duration") is not None else None,
            is_pinned=bool(data.get("is_pinned", False)),
            author_frame=data.get("author_frame"),
            author_bio_font=data.get("author_bio_font"),
            author_theme_color=data.get("author_theme_color"),
            author_glow_effect=data.get("author_glow_effect"),
            author_is_premium=bool(data.get("author_is_premium", False)),
            author_premium_tier=int(data.get("author_premium_tier", 0)),
            my_reaction=data.get("my_reaction"),
        )

    def __repr__(self) -> str:
        return f"<Comment id={self.id!r} author={self.author_username!r}>"
