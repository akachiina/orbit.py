from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Post:
    id: int
    user_id: str
    author: str
    username: str
    avatar: Optional[str]
    caption: Optional[str]
    created_at: str
    visibility: str
    is_poll: bool
    community_id: Optional[str]
    comments_count: int
    reactions_count: int
    shares_count: int
    image: Optional[str]
    audio_url: Optional[str]
    video_url: Optional[str]
    images: list[str]
    reposted_post_id: Optional[int]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Post:
        return cls(
            id=int(data["id"]),
            user_id=data["user_id"],
            author=data["author"],
            username=data["username"],
            avatar=data.get("avatar"),
            caption=data.get("caption"),
            created_at=data["created_at"],
            visibility=data.get("visibility", "public"),
            is_poll=bool(data.get("is_poll", False)),
            community_id=data.get("community_id"),
            comments_count=int(data.get("comments_count", 0)),
            reactions_count=int(data.get("reactions_count", 0)),
            shares_count=int(data.get("shares_count", 0)),
            image=data.get("image"),
            audio_url=data.get("audio_url"),
            video_url=data.get("video_url"),
            images=data.get("images") or [],
            reposted_post_id=data.get("reposted_post_id"),
        )

    def __repr__(self) -> str:
        return f"<Post id={self.id} author={self.username!r}>"
