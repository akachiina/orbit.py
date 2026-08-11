from enum import Enum


class ReactionType(str, Enum):
    """Reaction types available on posts and comments."""
    LOVE = "love"
    LIKE = "like"
    HAHA = "haha"
    WOW = "wow"
    SAD = "sad"
    ANGRY = "angry"
    NEUTRAL = "neutral"


class NotificationType(str, Enum):
    """Notification types received by the user."""
    FRIEND_POSTED_POST = "friend_posted_post"
    FRIEND_POSTED_MOMENT = "friend_posted_moment"
    POST_REACTION = "post_reaction"
    POST_COMMENT = "post_comment"
    COMMENT_REACTION = "comment_reaction"
    COMMENT_REPLY = "comment_reply"
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPTED = "friend_accepted"
    MENTION = "mention"
    TESTIMONIAL = "testimonial"
    REPOST = "repost"
    PROFILE_VISIT = "profile_visit"
    SHORT_REACTION = "short_reaction"
    SHORT_COMMENT = "short_comment"
    CHANNEL_MESSAGE = "channel_message"
    COMMUNITY_POST = "community_post"


class PostVisibility(str, Enum):
    """Post visibility options."""
    PUBLIC = "public"
    PRIVATE = "private"
    FRIENDS = "friends"
    FOLLOWERS = "followers"


class OnlineStatus(str, Enum):
    """User online status."""
    ONLINE = "online"
    OFFLINE = "offline"
    AWAY = "away"
    DO_NOT_DISTURB = "do_not_disturb"


class Gender(str, Enum):
    """User gender."""
    MAN = "man"
    WOMAN = "woman"
    OTHER = "other"


class NotificationFilter(str, Enum):
    """Filters for notification listing."""
    ALL = "all"
    SOCIAL = "social"
    MENTIONS = "mentions"
    REACTIONS = "reactions"


class ReputationType(str, Enum):
    """Reputation/voting types on profiles."""
    COOL = "cool"
    FAN = "fan"
    TRUSTY = "trusty"
    SEXY = "sexy"


class MessageAction(str, Enum):
    """Possible actions on chat messages."""
    SEND = "send"
    DELETE = "delete"
    EDIT = "edit"
    REPLY = "reply"


class StatusMediaType(str, Enum):
    """Media types for a status (called "Echo" in the app)."""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"


class UploadType(str, Enum):
    """Media types for the ``/upload/*`` endpoints."""
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    SHORT = "short"
    FRAME = "frame"
    DOCUMENT = "document"
    COMMUNITY_IMAGE = "community-image"
    CINEMA_COVER = "cinema-cover"
    WIKI_IMAGE = "wiki-image"
