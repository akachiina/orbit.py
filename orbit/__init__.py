"""Orbit API wrapper an unofficial async Python client for the Orbit social network."""

from .client import Client, generate_keypair, private_key_to_bytes, private_key_from_bytes
from .events import EventDispatcher
from .ws import WebSocketClient
from .errors import OrbitException, HTTPException, Unauthorized, Forbidden, NotFound, RateLimited, AuthError
from .http.route import DEV_BASE_URL
from .models import (
    User, Post, Comment, Notification, Community,
    Short, Message, Reaction, ForumTopic, Conversation,
    CommunityPost, Status, StoreItem, Pet, Testimonial, Dimension,
)
from .enums import (
    ReactionType,
    NotificationType,
    PostVisibility,
    OnlineStatus,
    Gender,
    NotificationFilter,
    ReputationType,
    MessageAction,
    StatusMediaType,
    UploadType,
)

__version__ = "0.1.0"
__all__ = [
    # Client
    "Client",
    "generate_keypair",
    "private_key_to_bytes",
    "private_key_from_bytes",
    # Events
    "EventDispatcher",
    # WebSocket
    "WebSocketClient",
    # Server URLs
    "DEV_BASE_URL",
    # Errors
    "OrbitException",
    "HTTPException",
    "Unauthorized",
    "Forbidden",
    "NotFound",
    "RateLimited",
    "AuthError",
    # Models
    "User",
    "Post",
    "Comment",
    "Notification",
    "Community",
    "Short",
    "Message",
    "Reaction",
    "ForumTopic",
    "Conversation",
    "CommunityPost",
    "Status",
    "StoreItem",
    "Pet",
    "Testimonial",
    "Dimension",
    # Enums
    "ReactionType",
    "NotificationType",
    "PostVisibility",
    "OnlineStatus",
    "Gender",
    "NotificationFilter",
    "ReputationType",
    "MessageAction",
    "StatusMediaType",
    "UploadType",
]
