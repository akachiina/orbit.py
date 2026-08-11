from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any
from datetime import datetime


@dataclass
class User:
    uid: str
    username: str
    name: str
    email: str
    photo_url: Optional[str]
    bio: Optional[str]
    is_premium: bool
    is_verified: bool
    is_banned: bool
    is_bot: bool
    role: str
    friend_count: int
    posts_count: int
    balance_comets: int
    member_number: int
    created_at: str
    online_status: str
    phone: Optional[str] = ""
    provider: Optional[str] = ""
    cover_url: Optional[str] = None
    gender: Optional[str] = None
    birthdate: Optional[str] = None
    is_moderator: bool = False
    is_influencer: bool = False
    is_business: bool = False
    is_public: bool = False
    profile_visibility: str = "public"
    rating_fan: int = 0
    rating_trusty: int = 0
    rating_cool: int = 0
    rating_sexy: int = 0
    equipped_frame: Optional[str] = None
    equipped_badge: Optional[str] = None
    equipped_frame_url: Optional[str] = None
    equipped_badge_url: Optional[str] = None
    profile_music: Optional[str] = None
    profile_music_title: Optional[str] = None
    profile_music_artist: Optional[str] = None
    profile_music_cover: Optional[str] = None
    warning_count: int = 0
    suspended_until: Optional[str] = None
    is_deactivated: bool = False
    is_age_verified: bool = False
    premium_tier: int = 0
    premium_until: Optional[str] = None
    two_factor_enabled: bool = False
    updated_at: Optional[str] = None
    who_can_message: str = "everyone"
    who_can_add_to_groups: str = "everyone"
    chat_bubble_radius: int = 20
    chat_bubble_glass_mode: bool = False
    chat_bubble_gradient: bool = False
    chat_bubble_style: str = "standard"
    chat_bubble_effect: str = "none"
    match_preferred_gender: str = "both"
    match_preferred_age_min: int = 18
    match_preferred_age_max: int = 50
    entrance_effect: str = "none"
    current_state_emoji: Optional[str] = None
    bio_font: Optional[str] = None
    profile_theme_color: Optional[str] = None
    avatar_glow_effect: Optional[str] = None
    steam_id: Optional[str] = None
    lastfm_username: Optional[str] = None

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> User:
        return cls(
            uid=data["uid"],
            username=data.get("username", ""),
            name=data["name"],
            email=data.get("email", ""),
            photo_url=data.get("photo_url"),
            bio=data.get("bio"),
            is_premium=bool(data.get("is_premium", False)),
            is_verified=bool(data.get("is_verified", False)),
            is_banned=bool(data.get("is_banned", False)),
            is_bot=bool(data.get("is_bot", False)),
            role=data.get("role", "user"),
            friend_count=int(data.get("friend_count", 0)),
            posts_count=int(data.get("posts_count", 0)),
            balance_comets=int(data.get("balance_comets", 0)),
            member_number=int(data.get("member_number", 0)),
            created_at=data.get("created_at", ""),
            online_status=data.get("online_status", "offline"),
            phone=data.get("phone", ""),
            provider=data.get("provider", ""),
            cover_url=data.get("cover_url"),
            gender=data.get("gender"),
            birthdate=data.get("birthdate"),
            is_moderator=bool(data.get("is_moderator", False)),
            is_influencer=bool(data.get("is_influencer", False)),
            is_business=bool(data.get("is_business", False)),
            is_public=bool(data.get("is_public", False)),
            profile_visibility=data.get("profile_visibility", "public"),
            rating_fan=int(data.get("rating_fan", 0)),
            rating_trusty=int(data.get("rating_trusty", 0)),
            rating_cool=int(data.get("rating_cool", 0)),
            rating_sexy=int(data.get("rating_sexy", 0)),
            equipped_frame=data.get("equipped_frame"),
            equipped_badge=data.get("equipped_badge"),
            equipped_frame_url=data.get("equipped_frame_url"),
            equipped_badge_url=data.get("equipped_badge_url"),
            profile_music=data.get("profile_music"),
            profile_music_title=data.get("profile_music_title"),
            profile_music_artist=data.get("profile_music_artist"),
            profile_music_cover=data.get("profile_music_cover"),
            warning_count=int(data.get("warning_count", 0)),
            suspended_until=data.get("suspended_until"),
            is_deactivated=bool(data.get("is_deactivated", False)),
            is_age_verified=bool(data.get("is_age_verified", False)),
            premium_tier=int(data.get("premium_tier", 0)),
            premium_until=data.get("premium_until"),
            two_factor_enabled=bool(data.get("two_factor_enabled", False)),
            updated_at=data.get("updated_at"),
            who_can_message=data.get("who_can_message", "everyone"),
            who_can_add_to_groups=data.get("who_can_add_to_groups", "everyone"),
            chat_bubble_radius=int(data.get("chat_bubble_radius", 20)),
            chat_bubble_glass_mode=bool(data.get("chat_bubble_glass_mode", False)),
            chat_bubble_gradient=bool(data.get("chat_bubble_gradient", False)),
            chat_bubble_style=data.get("chat_bubble_style", "standard"),
            chat_bubble_effect=data.get("chat_bubble_effect", "none"),
            match_preferred_gender=data.get("match_preferred_gender", "both"),
            match_preferred_age_min=int(data.get("match_preferred_age_min", 18)),
            match_preferred_age_max=int(data.get("match_preferred_age_max", 50)),
            entrance_effect=data.get("entrance_effect", "none"),
            current_state_emoji=data.get("current_state_emoji"),
            bio_font=data.get("bio_font"),
            profile_theme_color=data.get("profile_theme_color"),
            avatar_glow_effect=data.get("avatar_glow_effect"),
            steam_id=data.get("steam_id"),
            lastfm_username=data.get("lastfm_username"),
        )

    def __repr__(self) -> str:
        return f"<User uid={self.uid!r} username={self.username!r}>"
