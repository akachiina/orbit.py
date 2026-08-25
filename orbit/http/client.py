from __future__ import annotations

import base64
import json
import mimetypes
import time
import asyncio
from typing import Any, Optional

import aiohttp
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .route import Route, DEFAULT_BASE_URL
from ..errors import HTTPException, Unauthorized, Forbidden, NotFound, RateLimited

APP_SECRET = "c6d1e612d34ace9e24d346bb8d7e3a734a0229d9af89b3194798a80673096a1f"
USER_AGENT = "OrbitApp/1.0 (Android)"
CLIENT_TYPE = "android-app"


class HTTPClient:
    """Low-level HTTP client that handles Ed25519 signing, headers, and retries.

    This client is not meant to be used directly. Use :class:`orbit.Client` instead.

    Args:
        private_key: Ed25519 private key for request signing.
        base_url: API server base URL. Defaults to production
            (``https://api.redeorbit.com``); pass ``DEV_BASE_URL`` for the
            developer test server.
    """

    def __init__(
        self,
        private_key: Ed25519PrivateKey,
        *,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        self._private_key = private_key
        self._base_url = base_url
        self._token: Optional[str] = None
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create the aiohttp session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    def _route(self, method: str, path: str, **params: object) -> Route:
        """Create a Route with the configured base URL.

        Args:
            method: HTTP method.
            path: URL path template.
            **params: Path template parameters.
        """
        return Route(method, path, base_url=self._base_url, **params)

    def _build_signature(self, timestamp: int) -> str:
        """Sign the timestamp string with Ed25519.

        Args:
            timestamp: Unix epoch in milliseconds.

        Returns:
            Hex-encoded 64-byte signature.
        """
        message = str(timestamp).encode()
        sig_bytes = self._private_key.sign(message)
        return sig_bytes.hex()

    def _build_headers(self) -> dict[str, str]:
        """Build request headers with Ed25519 signature and auth token."""
        timestamp = int(time.time() * 1000)
        signature = self._build_signature(timestamp)

        headers: dict[str, str] = {
            "User-Agent": USER_AGENT,
            "X-Client-Type": CLIENT_TYPE,
            "X-App-Secret": APP_SECRET,
            "X-Timestamp": str(timestamp),
            "X-Signature": signature,
            "Content-Type": "application/json; charset=UTF-8",
            "Accept-Encoding": "gzip",
        }

        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        return headers

    async def request(
        self,
        route: Route,
        *,
        json: Any = None,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Execute an HTTP request with retries and error handling.

        Automatically retries up to 3 times on 429 (rate limit) responses,
        respecting the ``Retry-After`` header.

        Args:
            route: The :class:`Route` to request.
            json: JSON body payload.
            params: Query string parameters.

        Returns:
            Parsed JSON response.

        Raises:
            Unauthorized: 401 response.
            Forbidden: 403 response.
            NotFound: 404 response.
            RateLimited: Max retries exceeded on 429.
            HTTPException: Any other non-200 status.
        """
        session = await self._get_session()

        for attempt in range(3):
            headers = self._build_headers()
            async with session.request(
                route.method,
                route.url,
                headers=headers,
                json=json,
                params=params,
            ) as resp:
                data = None
                try:
                    data = await resp.json(content_type=None)
                except Exception:
                    data = await resp.text()

                if 200 <= resp.status < 300:
                    return data

                if resp.status == 429:
                    retry_after = float(resp.headers.get("Retry-After", 5))
                    await asyncio.sleep(retry_after)
                    continue

                if resp.status == 401:
                    msg = data.get("reason", "") if isinstance(data, dict) else str(data)
                    raise Unauthorized(resp.status, msg)

                if resp.status == 403:
                    msg = data.get("reason", "") if isinstance(data, dict) else str(data)
                    raise Forbidden(resp.status, msg)

                if resp.status == 404:
                    raise NotFound(resp.status, str(data))

                raise HTTPException(resp.status, str(data))

        raise RateLimited(429, "Max retries exceeded")

    async def close(self) -> None:
        """Close the underlying HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    # --- Auth ---

    async def register(
        self,
        firebase_token: str,
        uid: str,
        name: str,
        email: str,
        photo_url: str,
        provider: str,
        public_key_b64: str,
        birthdate: str | None = None,
    ) -> dict[str, Any]:
        """Register a new user via Firebase authentication.

        Args:
            firebase_token: Firebase ID token from Google OAuth.
            uid: User's unique ID.
            name: Display name.
            email: User email.
            photo_url: Profile photo URL.
            provider: Auth provider (e.g. 'google.com').
            public_key_b64: Base64-encoded Ed25519 public key.
            birthdate: Optional birthdate string.
        """
        route = self._route("POST", "/auth/register")
        payload = {
            "uid": uid,
            "name": name,
            "email": email,
            "photoUrl": photo_url,
            "provider": provider,
            "publicKey": public_key_b64,
        }
        if birthdate:
            payload["birthdate"] = birthdate
        return await self.request(route, json=payload)

    async def fetch_token(self, firebase_token: str, public_key_b64: str) -> str:
        """Exchange a Firebase ID token for an Orbit JWT.

        Args:
            firebase_token: Firebase ID token from Google OAuth.
            public_key_b64: Base64-encoded Ed25519 public key.

        Returns:
            The Orbit JWT string.
        """
        headers_with_firebase = self._build_headers()
        headers_with_firebase["Authorization"] = f"Bearer {firebase_token}"

        route = self._route("POST", "/auth/token")
        session = await self._get_session()

        async with session.post(
            route.url,
            headers=headers_with_firebase,
            json={"publicKey": public_key_b64},
        ) as resp:
            data = await resp.json(content_type=None)
            if resp.status != 200:
                raise HTTPException(resp.status, str(data))
            return data["token"]

    # --- Profile ---

    async def get_me(self) -> dict[str, Any]:
        """Fetch the current user's profile."""
        return await self.request(self._route("GET", "/profile/get-me"))

    async def get_user(self, uid: str) -> dict[str, Any]:
        """Fetch a user profile by UID.

        Args:
            uid: The user's unique identifier.
        """
        return await self.request(
            self._route("GET", "/users/get"),
            params={"uid": uid},
        )

    async def update_user(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Update the current user's profile fields.

        Args:
            payload: Dictionary of fields to update.
        """
        return await self.request(self._route("POST", "/users/update"), json=payload)

    async def closure_reason(self, closure_type: str, reason: str) -> dict[str, Any]:
        """Submit account closure or deletion reason.

        Args:
            closure_type: Either 'deactivation' or 'deletion'.
            reason: The reason for closing the account.
        """
        return await self.request(
            self._route("POST", "/users/closure-reason"),
            json={"type": closure_type, "reason": reason},
        )

    async def delete_me(self) -> dict[str, Any]:
        """Permanently delete the current account."""
        return await self.request(self._route("DELETE", "/users/delete-me"))

    # --- User Moderation ---

    async def block_user(self, user_id: str) -> dict[str, Any]:
        """Block a user.

        Args:
            user_id: The user ID to block.
        """
        return await self.request(
            self._route("POST", "/users/block"),
            json={"userId": user_id},
        )

    async def unblock_user(self, user_id: str) -> dict[str, Any]:
        """Unblock a user.

        Args:
            user_id: The user ID to unblock.
        """
        return await self.request(
            self._route("POST", "/users/unblock"),
            json={"userId": user_id},
        )

    async def get_blocked_users(self) -> list[Any]:
        """Fetch blocked users."""
        return await self.request(self._route("GET", "/users/blocked"))

    async def report_user(
        self, user_id: str, reason: str, description: str = ""
    ) -> dict[str, Any]:
        """Report a user.

        Args:
            user_id: The user ID to report.
            reason: Report reason.
            description: Optional detailed description.
        """
        return await self.request(
            self._route("POST", "/users/report"),
            json={
                "userId": user_id,
                "reason": reason,
                "description": description,
            },
        )

    async def check_username(self, username: str) -> dict[str, Any]:
        """Check if a username is available.

        Args:
            username: The username to check.
        """
        return await self.request(
            self._route("GET", "/users/check-username"),
            params={"username": username},
        )

    async def vote_reputation(
        self, user_id: str, reputation_type: str
    ) -> dict[str, Any]:
        """Vote on a user's reputation.

        Args:
            user_id: The user ID to vote on.
            reputation_type: Vote type (e.g. 'cool', 'fan', 'trusty', 'sexy').
        """
        return await self.request(
            self._route("POST", "/users/vote-reputation"),
            json={"userId": user_id, "type": reputation_type},
        )

    async def register_fcm_token(self, fcm_token: str) -> dict[str, Any]:
        """Register a Firebase Cloud Messaging token for push notifications.

        Args:
            fcm_token: The FCM token from the device.
        """
        return await self.request(
            self._route("POST", "/users/fcm-token"),
            json={"fcmToken": fcm_token},
        )

    async def set_frame(self, frame_id: str) -> dict[str, Any]:
        """Set the profile frame.

        Args:
            frame_id: The frame item ID.
        """
        return await self.request(
            self._route("POST", "/users/frame"),
            json={"frameId": frame_id},
        )

    # --- Friends (extended) ---

    async def get_user_friends(self, user_id: str) -> list[Any]:
        """Fetch friends of a specific user.

        Args:
            user_id: The user ID.
        """
        return await self.request(
            self._route("GET", "/friends/list_for_user"),
            params={"userId": user_id},
        )

    async def get_friend_requests(self) -> list[Any]:
        """Fetch pending friend requests."""
        return await self.request(self._route("GET", "/friends/requests/list"))

    async def accept_friend_request(self, user_id: str) -> dict[str, Any]:
        """Accept a friend request.

        Args:
            user_id: The user ID who sent the request.
        """
        return await self.request(
            self._route("POST", "/friends/accept"),
            json={"userId": user_id},
        )

    # --- Posts ---

    async def get_global_feed(self, limit: int = 50, offset: int = 0) -> list[Any]:
        """Fetch the global post feed.

        Args:
            limit: Maximum number of posts to return.
            offset: Number of posts to skip for pagination.
        """
        return await self.request(
            self._route("GET", "/posts/get-global"),
            params={"limit": limit, "offset": offset},
        )

    async def get_post(self, post_id: int | str) -> dict[str, Any]:
        """Fetch a single post by ID.

        Args:
            post_id: The post ID.
        """
        return await self.request(
            self._route("GET", "/posts/get-by-id"),
            params={"postId": str(post_id)},
        )

    async def create_post(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create a new post.

        Args:
            payload: Post data (caption, visibility, image, etc.).
        """
        return await self.request(self._route("POST", "/posts/create"), json=payload)

    async def delete_post(self, post_id: int | str) -> dict[str, Any]:
        """Delete a post.

        Args:
            post_id: The post ID to delete.
        """
        return await self.request(
            self._route("POST", "/posts/delete/{post_id}", post_id=str(post_id)),
            json={},
        )

    async def repost(self, post_id: int | str, caption: str = "") -> dict[str, Any]:
        """Repost an existing post.

        Args:
            post_id: The original post ID.
            caption: Optional caption for the repost.
        """
        return await self.request(
            self._route("POST", "/posts/repost"),
            json={"original_post_id": str(post_id), "caption": caption},
        )

    async def bookmark_post(self, post_id: int | str) -> dict[str, Any]:
        """Bookmark/save a post.

        Args:
            post_id: The post ID to bookmark.
        """
        return await self.request(
            self._route("POST", "/posts/toggle-favorite"),
            json={"postId": str(post_id)},
        )

    async def edit_post(
        self, post_id: int | str, *, content: str = "", caption: str = ""
    ) -> dict[str, Any]:
        """Edit a post.

        Args:
            post_id: The post ID to edit.
            content: New content.
            caption: New caption.
        """
        payload: dict[str, Any] = {"postId": str(post_id)}
        if content:
            payload["content"] = content
        if caption:
            payload["caption"] = caption
        return await self.request(
            self._route("POST", "/posts/edit"), json=payload
        )

    async def create_poll_post(
        self,
        content: str,
        options: list[str],
        *,
        expires_at: str | None = None,
    ) -> dict[str, Any]:
        """Create a post with a poll.

        Args:
            content: Post text content.
            options: List of poll option strings.
            expires_at: Optional expiration timestamp.
        """
        payload: dict[str, Any] = {"content": content, "options": options}
        if expires_at:
            payload["expiresAt"] = expires_at
        return await self.request(
            self._route("POST", "/posts/create-poll"), json=payload
        )

    async def vote_poll(
        self, poll_id: str, option_id: str
    ) -> dict[str, Any]:
        """Vote on a poll.

        Args:
            poll_id: The poll ID.
            option_id: The option ID to vote for.
        """
        return await self.request(
            self._route("POST", "/posts/vote-poll"),
            json={"pollId": poll_id, "optionId": option_id},
        )

    async def get_poll_voters(self, poll_id: str) -> list[Any]:
        """Fetch voters of a poll.

        Args:
            poll_id: The poll ID.
        """
        return await self.request(
            self._route("GET", "/posts/poll-voters"),
            params={"poll_id": poll_id},
        )

    async def pin_post(self, post_id: int | str) -> dict[str, Any]:
        """Pin a post to profile.

        Args:
            post_id: The post ID to pin.
        """
        return await self.request(
            self._route("POST", "/posts/pin"),
            json={"postId": str(post_id)},
        )

    async def toggle_favorite(self, post_id: int | str) -> dict[str, Any]:
        """Toggle a post as favorite (save/unsave).

        Args:
            post_id: The post ID.
        """
        return await self.request(
            self._route("POST", "/posts/toggle-favorite"),
            json={"postId": str(post_id)},
        )

    async def get_favorites(self) -> list[Any]:
        """Fetch favorited/saved posts."""
        return await self.request(self._route("GET", "/posts/get-favorites"))

    async def report_post(
        self, post_id: int | str, reason: str, description: str = ""
    ) -> dict[str, Any]:
        """Report a post.

        Args:
            post_id: The post ID to report.
            reason: Report reason.
            description: Optional detailed description.
        """
        return await self.request(
            self._route("POST", "/posts/report"),
            json={
                "postId": str(post_id),
                "reason": reason,
                "description": description,
            },
        )

    async def get_user_posts(self, user_id: str) -> list[Any]:
        """Fetch posts by a specific user.

        Args:
            user_id: The user ID.
        """
        return await self.request(
            self._route("GET", "/posts/get"),
            params={"userId": user_id},
        )

    # --- Comments ---

    async def get_comments(self, post_id: int | str) -> list[Any]:
        """Fetch comments for a post.

        Args:
            post_id: The post ID.
        """
        return await self.request(
            self._route("GET", "/comments/get"),
            params={"postId": str(post_id)},
        )

    async def create_comment(
        self,
        post_id: int | str,
        content: str,
        *,
        parent_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a comment on a post.

        Args:
            post_id: The post ID to comment on.
            content: The comment text.
            parent_id: Optional parent comment ID for replies.
        """
        payload: dict[str, Any] = {
            "postId": str(post_id),
            "content": content,
        }
        if parent_id:
            payload["parent_id"] = parent_id
        return await self.request(self._route("POST", "/comments/add"), json=payload)

    async def delete_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a comment.

        Args:
            comment_id: The comment ID to delete.
        """
        return await self.request(
            self._route("POST", "/comments/delete"),
            json={"commentId": comment_id},
        )

    # --- Reactions ---

    def _get_own_uid(self) -> str:
        """Extract the current user's uid from the stored JWT.

        Returns:
            The ``uid`` claim of the logged-in user, or an empty string
            if no token is set or it cannot be decoded.
        """
        if not self._token:
            return ""
        try:
            from ..utils.helpers import decode_jwt_payload

            return decode_jwt_payload(self._token).get("uid", "")
        except Exception:
            return ""

    async def get_reactions(
        self, entity_id: int | str, entity_type: str = "post"
    ) -> list[Any]:
        """Fetch reactions for a post or comment.

        Args:
            entity_id: The post or comment ID.
            entity_type: Either 'post' or 'comment'.
        """
        return await self.request(
            self._route("GET", "/reactions/get_for_post"),
            params={"entityId": str(entity_id), "entityType": entity_type},
        )

    async def add_reaction(
        self,
        entity_id: int | str,
        reaction_type: str,
        entity_type: str = "post",
    ) -> dict[str, Any]:
        """Add a reaction to a post or comment.

        The API only exposes ``POST /reactions/toggle`` (there is no
        dedicated add endpoint), so this checks the current reaction
        state first and toggles only if the reaction is not present.

        Args:
            entity_id: The post or comment ID.
            reaction_type: Reaction type (e.g. 'love', 'like', 'haha').
            entity_type: Either 'post' or 'comment'.
        """
        uid = self._get_own_uid()
        if uid:
            reactions = await self.get_reactions(entity_id, entity_type=entity_type)
            if any(
                r.get("type") == reaction_type and r.get("uid") == uid
                for r in reactions
            ):
                return {"success": True, "action": "already_added"}
        return await self.request(
            self._route("POST", "/reactions/toggle"),
            json={
                "entityId": str(entity_id),
                "entityType": entity_type,
                "reactionType": reaction_type,
            },
        )

    async def remove_reaction(
        self, entity_id: int | str, entity_type: str = "post"
    ) -> dict[str, Any]:
        """Remove the current user's reactions from a post or comment.

        The API only exposes ``POST /reactions/toggle`` (there is no
        dedicated remove endpoint), so every own reaction found is
        toggled off.

        Args:
            entity_id: The post or comment ID.
            entity_type: Either 'post' or 'comment'.
        """
        uid = self._get_own_uid()
        if not uid:
            return {"success": False, "action": "not_authenticated"}
        reactions = await self.get_reactions(entity_id, entity_type=entity_type)
        own_types = {r.get("type") for r in reactions if r.get("uid") == uid}
        for reaction_type in own_types:
            await self.request(
                self._route("POST", "/reactions/toggle"),
                json={
                    "entityId": str(entity_id),
                    "entityType": entity_type,
                    "reactionType": reaction_type,
                },
            )
        return {
            "success": True,
            "action": "removed" if own_types else "nothing_to_remove",
        }

    # --- Friends ---

    async def get_friends(self) -> list[Any]:
        """Fetch the current user's friends list."""
        return await self.request(self._route("GET", "/friends/list"))

    async def add_friend(self, user_id: str) -> dict[str, Any]:
        """Send a friend request to a user.

        Args:
            user_id: The target user's ID.
        """
        return await self.request(
            self._route("POST", "/friends/add"), json={"userId": user_id}
        )

    async def remove_friend(self, user_id: str) -> dict[str, Any]:
        """Remove a friend.

        Args:
            user_id: The friend's user ID.
        """
        return await self.request(
            self._route("POST", "/friends/remove"), json={"userId": user_id}
        )

    # --- Notifications ---

    async def get_notifications(
        self, limit: int = 100, page: int = 1, filter: str = "all"
    ) -> list[Any]:
        """Fetch notifications.

        Args:
            limit: Maximum notifications per page.
            page: Page number (1-indexed).
            filter: Filter type ('all', 'social', 'mentions', 'reactions').
        """
        return await self.request(
            self._route("POST", "/notifications/list"),
            json={"limit": limit, "page": page, "filter": filter},
        )

    async def mark_notifications_read(self, ids: list[str]) -> dict[str, Any]:
        """Mark specific notifications as read.

        Args:
            ids: List of notification IDs to mark as read.
        """
        return await self.request(
            self._route("POST", "/notifications/mark-read"), json={"ids": ids}
        )

    async def get_notification_settings(self) -> dict[str, Any]:
        """Fetch notification settings."""
        return await self.request(self._route("GET", "/notifications/get-settings"))

    async def update_notification_settings(
        self, settings: dict[str, bool]
    ) -> dict[str, Any]:
        """Update notification settings.

        Args:
            settings: Dictionary mapping setting names to enabled/disabled.
        """
        return await self.request(
            self._route("POST", "/notifications/update-settings"), json=settings
        )

    # --- Search ---

    async def search_general(self, query: str) -> dict[str, Any]:
        """Perform a general search across users and posts.

        Args:
            query: The search query string.
        """
        return await self.request(
            self._route("POST", "/search/general"), json={"query": query}
        )

    async def search_user(self, user_id: str) -> dict[str, Any]:
        """Fetch a user profile by ID via the search endpoint.

        Args:
            user_id: The user's unique identifier.
        """
        return await self.request(
            self._route("GET", "/search/user-profile"),
            params={"targetUserId": user_id},
        )

    async def trending_hashtags(self) -> list[Any]:
        """Fetch trending hashtags."""
        return await self.request(self._route("GET", "/search/trending-hashtags"))

    # --- Communities ---

    async def get_communities(self, filter: str = "mine") -> list[Any]:
        """Fetch communities.

        Args:
            filter: Filter type (e.g. 'mine', 'all').
        """
        return await self.request(
            self._route("GET", "/communities"), params={"filter": filter}
        )

    async def get_community(self, community_id: str) -> dict[str, Any]:
        """Fetch a single community by ID.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}", id=community_id)
        )

    async def create_community(self, name: str, **kwargs: Any) -> dict[str, Any]:
        """Create a new community.

        Args:
            name: Community name.
            **kwargs: Additional community fields.
        """
        payload = {"name": name, **kwargs}
        return await self.request(
            self._route("POST", "/communities/create"), json=payload
        )

    async def join_community(self, community_id: str) -> dict[str, Any]:
        """Join a community.

        Args:
            community_id: The community ID to join.
        """
        return await self.request(
            self._route("POST", "/communities/{id}/join", id=community_id),
            json={},
        )

    async def leave_community(self, community_id: str) -> dict[str, Any]:
        """Leave a community.

        Args:
            community_id: The community ID to leave.
        """
        return await self.request(
            self._route("DELETE", "/communities/{id}/leave", id=community_id),
        )

    async def read_community(self, community_id: str) -> dict[str, Any]:
        """Mark a community as read.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("POST", "/communities/{id}/read", id=community_id),
            json={},
        )

    async def get_community_feed(
        self, community_id: str, *, page: int = 1
    ) -> list[Any]:
        """Fetch the post feed for a community.

        Args:
            community_id: The community ID.
            page: Page number (1-indexed).
        """
        return await self.request(
            self._route("GET", "/communities/{id}/feed", id=community_id),
            params={"page": page},
        )

    async def get_community_forum_topics(
        self, community_id: str, *, page: int = 1
    ) -> dict[str, Any]:
        """Fetch forum topics for a community.

        Args:
            community_id: The community ID.
            page: Page number (1-indexed).
        """
        return await self.request(
            self._route("GET", "/communities/{id}/forum-topics", id=community_id),
            params={"page": page},
        )

    async def get_community_polls(self, community_id: str) -> list[Any]:
        """Fetch active polls for a community.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}/polls", id=community_id)
        )

    async def get_community_events(self, community_id: str) -> list[Any]:
        """Fetch events for a community.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}/events", id=community_id)
        )

    async def get_community_members(self, community_id: str) -> list[Any]:
        """Fetch members of a community.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}/members", id=community_id),
        )

    # --- Community Posts ---

    async def get_community_posts(self, community_id: str) -> list[Any]:
        """Fetch posts from a community.

        The ``/community-posts/`` endpoint was removed from the server;
        community posts are served via ``/communities/{id}/feed``.

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}/feed", id=community_id),
        )

    async def get_community_post_comments(self, post_id: str) -> list[Any]:
        """Fetch comments on a community post.

        Args:
            post_id: The community post ID.
        """
        return await self.request(
            self._route("GET", "/community-posts/comments/"),
            params={"postId": post_id},
        )

    async def report_community_post(
        self, post_id: str, reason: str
    ) -> dict[str, Any]:
        """Report a community post.

        Args:
            post_id: The community post ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/community-posts/report"),
            json={"postId": post_id, "reason": reason},
        )

    # --- Community Channels ---

    async def get_community_channels(self, community_id: str) -> list[Any]:
        """Fetch channels of a community.

        The legacy ``/community-channels/`` endpoint was removed from the
        server; channels are now under ``/communities/{id}/channels``
        (requires moderator/admin access).

        Args:
            community_id: The community ID.
        """
        return await self.request(
            self._route("GET", "/communities/{id}/channels", id=community_id),
        )

    # --- Reputation ---

    async def get_reputation_voters(
        self, reputation_type: str = "cool"
    ) -> dict[str, Any]:
        """Get users who voted for a specific reputation type on the current user's profile.

        Args:
            reputation_type: The reputation vote type (e.g. 'cool', 'fan', 'trusty', 'sexy').
        """
        return await self.request(
            self._route("GET", "/users/reputation/voters"),
            params={"type": reputation_type},
        )

    # --- Status (Stories) ---

    async def get_statuses(self, refresh: bool = True) -> dict[str, Any]:
        """Fetch status/story list.

        Args:
            refresh: Whether to force a refresh from the server.
        """
        return await self.request(
            self._route("GET", "/status/list"),
            params={"refresh": str(refresh).lower()},
        )

    async def create_status(
        self,
        content: str = "",
        *,
        media_type: str,
        media_url: str,
    ) -> dict[str, Any]:
        """Create a status/story with media (text-only is rejected by the API).

        Args:
            content: Optional caption for the status.
            media_type: One of image, audio or video.
            media_url: CDN URL of the uploaded media.
        """
        if media_type not in ("image", "audio", "video"):
            raise ValueError("media_type must be image, audio or video")
        payload: dict[str, Any] = {
            "media_type": media_type,
            "media_url": media_url,
        }
        if content:
            payload["content"] = content
        return await self.request(
            self._route("POST", "/status/create"), json=payload
        )

    async def delete_status(self, status_id: str) -> dict[str, Any]:
        """Delete a status.

        Args:
            status_id: The status ID.
        """
        return await self.request(
            self._route("POST", "/status/delete"),
            json={"statusId": status_id},
        )

    async def mark_status_viewed(self, status_id: str) -> dict[str, Any]:
        """Mark a status as viewed.

        Args:
            status_id: The status ID.
        """
        return await self.request(
            self._route("POST", "/status/mark-viewed"),
            json={"statusId": status_id},
        )

    async def get_status_viewers(self, status_id: str) -> list[Any]:
        """Get viewers of a status.

        Args:
            status_id: The status ID.
        """
        return await self.request(
            self._route("GET", "/status/get-viewers"),
            params={"statusId": status_id},
        )

    async def report_status(
        self, status_id: str, reason: str
    ) -> dict[str, Any]:
        """Report a status.

        Args:
            status_id: The status ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/status/report"),
            json={"statusId": status_id, "reason": reason},
        )

    async def toggle_status_reaction(
        self, status_id: str, reaction_type: str = "like"
    ) -> dict[str, Any]:
        """Toggle a reaction on a status.

        Args:
            status_id: The status ID.
            reaction_type: Reaction key sent as ``reactionType``
                (server rejects other field names).
        """
        return await self.request(
            self._route("POST", "/status/toggle-reaction"),
            json={"statusId": status_id, "reactionType": reaction_type},
        )

    async def get_status_reactions(self, status_id: str) -> list[Any]:
        """Get reactions on a status.

        Args:
            status_id: The status ID.
        """
        return await self.request(
            self._route("GET", "/status/get-reactions"),
            params={"statusId": status_id},
        )

    async def add_status_comment(
        self, status_id: str, content: str
    ) -> dict[str, Any]:
        """Add a comment to a status.

        Args:
            status_id: The status ID.
            content: Comment text.
        """
        return await self.request(
            self._route("POST", "/status/add-comment"),
            json={"statusId": status_id, "commentText": content},
        )

    async def get_status_replies(self, comment_id: str) -> list[Any]:
        """Get replies to a status comment.

        Args:
            comment_id: The parent comment ID.
        """
        return await self.request(
            self._route("GET", "/status/get-replies"),
            params={"commentId": comment_id},
        )

    async def get_moderation_keywords(self) -> dict[str, Any]:
        """Fetch the platform moderation keyword blocklist.

        This user-level endpoint works without admin permissions;
        ``admin_get_moderation_keywords`` targets the admin copy.
        """
        return await self.request(
            self._route("GET", "/moderation/keywords")
        )

    async def delete_status_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a status comment.

        Args:
            comment_id: The comment ID.
        """
        return await self.request(
            self._route("POST", "/status/delete-comment"),
            json={"commentId": comment_id},
        )

    async def get_status_comments(self, status_id: str) -> list[Any]:
        """Get comments on a status.

        Args:
            status_id: The status ID.
        """
        return await self.request(
            self._route("GET", "/status/get-comments"),
            params={"statusId": status_id},
        )

    # --- Visits ---

    async def get_visits(self) -> list[Any]:
        """Fetch profile visitors."""
        return await self.request(self._route("GET", "/visits/list"))

    async def register_visit(self, visited_user_id: str) -> dict[str, Any]:
        """Register a profile visit.

        Args:
            visited_user_id: The visited user's ID.
        """
        return await self.request(
            self._route("POST", "/visits/register"),
            json={"visitedId": visited_user_id},
        )

    async def clear_visits(self) -> dict[str, Any]:
        """Clear visit history."""
        return await self.request(self._route("POST", "/visits/clear"))

    # --- Testimonials ---

    async def create_testimonial(
        self, recipient_username: str, message: str
    ) -> dict[str, Any]:
        """Create a testimonial for a user.

        Args:
            recipient_username: Target user's username (the server
                resolves the profile from the username).
            message: Testimonial text.
        """
        return await self.request(
            self._route("POST", "/testimonials/create"),
            json={"recipientUsername": recipient_username, "message": message},
        )

    async def delete_testimonial(self, testimonial_id: str) -> dict[str, Any]:
        """Delete a testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self.request(
            self._route("POST", "/testimonials/delete"),
            json={"testimonialId": testimonial_id},
        )

    async def get_user_testimonials(self, user_id: str) -> list[Any]:
        """Get testimonials for a user.

        Args:
            user_id: The target user's ID.
        """
        return await self.request(
            self._route("GET", "/testimonials/get-for-user"),
            params={"profileUserId": user_id},
        )

    async def get_received_testimonials(self) -> list[Any]:
        """Get testimonials received by the current user."""
        return await self.request(self._route("GET", "/testimonials/list-received"))

    async def get_sent_testimonials(self) -> list[Any]:
        """Get testimonials sent by the current user."""
        return await self.request(self._route("GET", "/testimonials/list-sent"))

    async def get_pending_testimonials(self) -> list[Any]:
        """Get pending testimonials awaiting approval."""
        return await self.request(self._route("GET", "/testimonials/list-pending"))

    async def approve_testimonial(self, testimonial_id: str) -> dict[str, Any]:
        """Approve a pending testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self.request(
            self._route("POST", "/testimonials/approve"),
            json={"testimonialId": testimonial_id},
        )

    async def reject_testimonial(self, testimonial_id: str) -> dict[str, Any]:
        """Reject a pending testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self.request(
            self._route("POST", "/testimonials/reject"),
            json={"testimonialId": testimonial_id},
        )

    # --- Cinema ---

    async def get_cinema_rooms(self) -> list[Any]:
        """Fetch cinema rooms."""
        return await self.request(self._route("GET", "/cinema/list"))

    async def get_cinema_room(self, cinema_id: str) -> dict[str, Any]:
        """Fetch a cinema room by ID.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self.request(
            self._route("GET", "/cinema/get"),
            params={"id": cinema_id},
        )

    async def create_cinema_room(
        self, name: str, description: str = ""
    ) -> dict[str, Any]:
        """Create a cinema room.

        Args:
            name: Room name.
            description: Room description.
        """
        return await self.request(
            self._route("POST", "/cinema/create"),
            json={"name": name, "description": description},
        )

    async def delete_cinema_room(self, cinema_id: str) -> dict[str, Any]:
        """Delete a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self.request(
            self._route("POST", "/cinema/delete"),
            json={"roomId": cinema_id},
        )

    async def update_cinema_room(
        self, cinema_id: str, name: str, description: str = ""
    ) -> dict[str, Any]:
        """Update a cinema room.

        Args:
            cinema_id: The cinema room ID.
            name: New name (required by the server).
            description: New description.
        """
        payload: dict[str, Any] = {"roomId": cinema_id, "name": name}
        if description:
            payload["description"] = description
        return await self.request(
            self._route("POST", "/cinema/update"), json=payload
        )

    async def join_cinema(self, cinema_id: str) -> dict[str, Any]:
        """Join a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self.request(
            self._route("POST", "/cinema/join"),
            json={"roomId": cinema_id},
        )

    async def leave_cinema(self, cinema_id: str) -> dict[str, Any]:
        """Leave a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self.request(
            self._route("POST", "/cinema/leave"),
            json={"roomId": cinema_id},
        )

    async def report_cinema(
        self, cinema_id: str, reason: str
    ) -> dict[str, Any]:
        """Report a cinema room.

        Args:
            cinema_id: The cinema room ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/cinema/report"),
            json={"roomId": cinema_id, "reason": reason},
        )

    async def get_cinema_admins(self, cinema_id: str) -> list[Any]:
        """Get admins of a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self.request(
            self._route("POST", "/cinema/admins-info"),
            json={"roomId": cinema_id},
        )

    async def add_cinema_admin(
        self, cinema_id: str, user_id: str
    ) -> dict[str, Any]:
        """Add an admin to a cinema room.

        Args:
            cinema_id: The cinema room ID.
            user_id: The user ID to make admin.
        """
        return await self.request(
            self._route("POST", "/cinema/admin/add"),
            json={"roomId": cinema_id, "userId": user_id},
        )

    async def remove_cinema_admin(
        self, cinema_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove an admin from a cinema room.

        Args:
            cinema_id: The cinema room ID.
            user_id: The admin user ID to remove.
        """
        return await self.request(
            self._route("POST", "/cinema/admin/remove"),
            json={"roomId": cinema_id, "userId": user_id},
        )

    # --- Pets ---

    async def get_pets(self) -> list[Any]:
        """Fetch the user's pets."""
        return await self.request(self._route("GET", "/pets/list"))

    async def get_pet(self, pet_id: str) -> dict[str, Any]:
        """Fetch a pet by ID.

        Args:
            pet_id: The pet ID.
        """
        return await self.request(
            self._route("GET", "/pets/get/{pet_id}", pet_id=pet_id)
        )

    async def create_pet(self, name: str, species: str) -> dict[str, Any]:
        """Create a new pet.

        Args:
            name: Pet name.
            species: One of terrinha, luninha, martinho, jupito,
                saturnito or solzinho (validated by the server).
        """
        return await self.request(
            self._route("POST", "/pets/create"),
            json={"name": name, "species": species},
        )

    async def delete_pet(self, pet_id: str) -> dict[str, Any]:
        """Delete a pet.

        Args:
            pet_id: The pet ID.
        """
        return await self.request(
            self._route("POST", "/pets/delete/{pet_id}", pet_id=pet_id)
        )

    async def update_pet(self, pet_id: str, name: str) -> dict[str, Any]:
        """Update a pet's name.

        Args:
            pet_id: The pet ID.
            name: New name.
        """
        return await self.request(
            self._route("POST", "/pets/update/{pet_id}", pet_id=pet_id),
            json={"name": name},
        )

    async def interact_pet(
        self, pet_id: str, action: str
    ) -> dict[str, Any]:
        """Interact with a pet.

        Args:
            pet_id: The pet ID.
            action: Interaction action.
        """
        return await self.request(
            self._route("POST", "/pets/interact/{pet_id}", pet_id=pet_id),
            json={"action": action},
        )

    async def buy_pet_accessory(
        self, pet_id: str, accessory_id: str, price: float
    ) -> dict[str, Any]:
        """Buy an accessory for a pet.

        Args:
            pet_id: The pet ID.
            accessory_id: The accessory item ID.
            price: Item price (required by the server).
        """
        return await self.request(
            self._route("POST", "/pets/buy-accessory/{pet_id}", pet_id=pet_id),
            json={"accessoryId": accessory_id, "price": price},
        )

    async def invite_pet_caregiver(
        self, pet_id: str, user_id: str
    ) -> dict[str, Any]:
        """Invite a user to care for a pet.

        Args:
            pet_id: The pet ID.
            user_id: The user ID to invite.
        """
        return await self.request(
            self._route("POST", "/pets/invite/{pet_id}", pet_id=pet_id),
            json={"userId": user_id},
        )

    async def get_pet_invites(self) -> list[Any]:
        """Get pending pet care invitations."""
        return await self.request(self._route("GET", "/pets/invites"))

    async def respond_pet_invite(
        self, invite_id: str, accept: bool
    ) -> dict[str, Any]:
        """Respond to a pet care invitation.

        Args:
            invite_id: The invitation ID.
            accept: Whether to accept.
        """
        return await self.request(
            self._route("POST", "/pets/respond-invite"),
            json={"inviteId": invite_id, "accept": accept},
        )

    async def remove_pet_caregiver(
        self, pet_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove a caregiver from a pet.

        Args:
            pet_id: The pet ID.
            user_id: The caregiver user ID.
        """
        return await self.request(
            self._route("POST", "/pets/remove-caregiver"),
            json={"petId": pet_id, "caregiverId": user_id},
        )

    # --- Games ---

    async def get_games(self) -> list[Any]:
        """Fetch available games."""
        return await self.request(self._route("GET", "/games"))

    async def get_game_ranking(self) -> list[Any]:
        """Fetch global game ranking."""
        return await self.request(self._route("GET", "/games/ranking/global"))

    async def submit_game_score(
        self, game_id: str, score: int
    ) -> dict[str, Any]:
        """Submit a game score.

        Args:
            game_id: The game ID.
            score: The score to submit.
        """
        return await self.request(
            self._route("POST", "/games/score"),
            json={"gameId": game_id, "score": score},
        )

    async def get_missions(self) -> list[Any]:
        """Fetch available missions."""
        return await self.request(self._route("GET", "/missions/list"))

    async def claim_mission(self, mission_id: str) -> dict[str, Any]:
        """Claim a mission reward.

        Args:
            mission_id: The mission ID.
        """
        return await self.request(
            self._route("POST", "/missions/claim"),
            json={"missionId": mission_id},
        )

    # --- Dimensions ---

    async def get_dimensions(self) -> list[Any]:
        """Fetch dimensions."""
        return await self.request(self._route("GET", "/dimensions/list"))

    async def create_dimension(self, **kwargs: Any) -> dict[str, Any]:
        """Create a new dimension."""
        return await self.request(
            self._route("POST", "/dimensions/create"), json=kwargs
        )

    async def report_dimension(
        self, dimension_id: str, reason: str
    ) -> dict[str, Any]:
        """Report a dimension.

        Args:
            dimension_id: The dimension ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/dimensions/report"),
            json={"dimensionId": dimension_id, "reason": reason},
        )

    # --- Keys (E2E) ---

    async def get_keys(self) -> dict[str, Any]:
        """Fetch E2E encryption keys."""
        return await self.request(self._route("GET", "/keys/restore"))

    async def upload_key(
        self, public_key: str, encrypted_private_key: str, iv: str
    ) -> dict[str, Any]:
        """Upload an E2E key bundle.

        Args:
            public_key: Base64-encoded public key.
            encrypted_private_key: Private key encrypted client-side.
            iv: Initialization vector used for encryption.
        """
        return await self.request(
            self._route("POST", "/keys/upload"),
            json={
                "publicKey": public_key,
                "encryptedPrivateKey": encrypted_private_key,
                "iv": iv,
            },
        )

    async def restore_keys(self) -> dict[str, Any]:
        """Restore keys from server."""
        return await self.request(self._route("POST", "/keys/restore"))

    async def get_bulk_keys(self, user_ids: list[str]) -> dict[str, Any]:
        """Fetch encryption keys for multiple users.

        Args:
            user_ids: List of user IDs.
        """
        return await self.request(
            self._route("POST", "/keys/get-bulk"),
            json={"uids": user_ids},
        )

    # --- Sessions ---

    async def get_sessions(self) -> list[Any]:
        """Fetch active sessions."""
        return await self.request(self._route("GET", "/sessions/list"))

    async def revoke_session(self, session_id: str) -> dict[str, Any]:
        """Revoke a session.

        Args:
            session_id: The session ID.
        """
        return await self.request(
            self._route("POST", "/sessions/revoke"),
            json={"sessionId": session_id},
        )

    async def revoke_all_other_sessions(self) -> dict[str, Any]:
        """Revoke all other sessions."""
        return await self.request(self._route("POST", "/sessions/revoke-all-other"))

    # --- App Config ---

    async def get_app_config(self) -> dict[str, Any]:
        """Fetch the app configuration (maintenance mode, force update, etc.)."""
        return await self.request(self._route("GET", "/app/config"))

    # --- Shorts ---

    async def get_user_shorts(self, user_id: str) -> list[Any]:
        """Fetch shorts for a specific user.

        Args:
            user_id: The user's ID.
        """
        data = await self.request(
            self._route("GET", "/shorts/user"), params={"userId": user_id}
        )
        return data.get("data", data) if isinstance(data, dict) else data

    async def get_short(self, short_id: str) -> dict[str, Any]:
        """Fetch a single short by ID.

        Args:
            short_id: The short ID.
        """
        return await self.request(
            self._route("GET", "/shorts/get"), params={"shortId": short_id}
        )

    async def like_short(self, short_id: str) -> dict[str, Any]:
        """Like a short.

        Args:
            short_id: The short ID to like.
        """
        return await self.request(
            self._route("POST", "/shorts/like"), json={"shortId": short_id}
        )

    async def unlike_short(self, short_id: str) -> dict[str, Any]:
        """Unlike a short.

        The server has no dedicated ``/shorts/unlike`` endpoint; the
        ``/shorts/like`` endpoint toggles the like state, so unliking is
        performed with a second like call.

        Args:
            short_id: The short ID to unlike.
        """
        return await self.request(
            self._route("POST", "/shorts/like"), json={"shortId": short_id}
        )

    async def get_shorts_feed(
        self, limit: int = 20, offset: int = 0
    ) -> list[Any]:
        """Fetch the shorts feed.

        Args:
            limit: Maximum number of shorts.
            offset: Number to skip.
        """
        data = await self.request(
            self._route("GET", "/shorts/feed"),
            params={"limit": limit, "offset": offset},
        )
        return data.get("data", data) if isinstance(data, dict) else data

    async def favorite_short(self, short_id: str) -> dict[str, Any]:
        """Favorite a short.

        Args:
            short_id: The short ID.
        """
        return await self.request(
            self._route("POST", "/shorts/favorite"), json={"shortId": short_id}
        )

    async def view_short(self, short_id: str) -> dict[str, Any]:
        """Register a view on a short.

        Args:
            short_id: The short ID.
        """
        return await self.request(
            self._route("POST", "/shorts/view"), json={"shortId": short_id}
        )

    async def get_short_comments(self, short_id: str) -> list[Any]:
        """Get comments on a short.

        Args:
            short_id: The short ID.
        """
        return await self.request(
            self._route("GET", "/shorts/comments/get"),
            params={"shortId": short_id},
        )

    async def add_short_comment(
        self, short_id: str, content: str
    ) -> dict[str, Any]:
        """Add a comment to a short.

        Args:
            short_id: The short ID.
            content: Comment text.
        """
        return await self.request(
            self._route("POST", "/shorts/comments/add"),
            json={"shortId": short_id, "content": content},
        )

    async def delete_short_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a short comment.

        Args:
            comment_id: The comment ID.
        """
        return await self.request(
            self._route("POST", "/shorts/comments/delete"),
            json={"commentId": comment_id},
        )

    async def get_short_favorites(
        self, limit: int = 20, offset: int = 0
    ) -> list[Any]:
        """Get favorited shorts.

        Args:
            limit: Maximum number of shorts.
            offset: Number to skip.
        """
        return await self.request(
            self._route("GET", "/shorts/get-favorites"),
            params={"limit": limit, "offset": offset},
        )

    # --- Store ---

    async def get_store_items(self) -> list[Any]:
        """Fetch store items."""
        return await self.request(self._route("GET", "/store/items"))

    async def get_store_categories(self) -> list[Any]:
        """Fetch store categories."""
        return await self.request(self._route("GET", "/store/categories"))

    async def get_store_inventory(self) -> list[Any]:
        """Fetch the user's store inventory."""
        return await self.request(self._route("GET", "/store/inventory"))

    async def buy_store_item(self, item_id: str) -> dict[str, Any]:
        """Buy a store item.

        Args:
            item_id: The item ID.
        """
        return await self.request(
            self._route("POST", "/store/buy"), json={"itemId": item_id}
        )

    async def gift_store_item(
        self, item_id: str, user_id: str
    ) -> dict[str, Any]:
        """Gift a store item to a user.

        Args:
            item_id: The item ID.
            user_id: The recipient's user ID.
        """
        return await self.request(
            self._route("POST", "/store/gift"),
            json={"itemId": item_id, "recipientId": user_id},
        )

    # --- Chat ---

    async def get_conversations(self) -> list[Any]:
        """Fetch the user's conversations.

        .. warning:: Endpoint not yet confirmed via traffic capture.
           May need adjustment (``/conversations/get``, ``/messages/conversations``, etc.).
        """
        return await self.request(
            self._route("POST", "/conversations/get"), json={}
        )

    async def get_messages(
        self, conversation_id: str, limit: int = 50
    ) -> list[Any]:
        """Fetch messages in a conversation.

        Args:
            conversation_id: The conversation ID.
            limit: Maximum number of messages to return.
        """
        return await self.request(
            self._route("POST", "/messages/get"),
            json={"conversationId": conversation_id, "limit": limit},
        )

    async def get_chat_secret(self) -> dict[str, Any]:
        """Get the E2E encryption secret for chats."""
        return await self.request(self._route("POST", "/conversations/get-secret"), json={})

    async def get_archived_conversations(self) -> list[Any]:
        """Fetch archived conversations."""
        return await self.request(
            self._route("POST", "/conversations/get-archived"), json={}
        )

    # --- Conversation Management ---

    async def create_group(
        self, name: str, members: list[str]
    ) -> dict[str, Any]:
        """Create a new group conversation.

        Args:
            name: Group name.
            members: List of user IDs to add.
        """
        return await self.request(
            self._route("POST", "/conversations/create-group"),
            json={"name": name, "members": members},
        )

    async def join_group(self, conversation_id: str) -> dict[str, Any]:
        """Join a group conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/join-group"),
            json={"conversationId": conversation_id},
        )

    async def leave_group(self, conversation_id: str) -> dict[str, Any]:
        """Leave a group conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/leave-group"),
            json={"conversationId": conversation_id},
        )

    async def add_members(
        self, conversation_id: str, members: list[str]
    ) -> dict[str, Any]:
        """Add members to a group conversation.

        Args:
            conversation_id: The conversation ID.
            members: List of user IDs to add.
        """
        return await self.request(
            self._route("POST", "/conversations/add-members"),
            json={"conversationId": conversation_id, "members": members},
        )

    async def remove_member(
        self, conversation_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove a member from a group conversation.

        Args:
            conversation_id: The conversation ID.
            user_id: The user ID to remove.
        """
        return await self.request(
            self._route("POST", "/conversations/remove-member"),
            json={"conversationId": conversation_id, "userId": user_id},
        )

    async def mute_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Mute a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/mute"),
            json={"conversationId": conversation_id},
        )

    async def unmute_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Unmute a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/un-mute"),
            json={"conversationId": conversation_id},
        )

    async def pin_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Pin a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/pin"),
            json={"conversationId": conversation_id},
        )

    async def unpin_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Unpin a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/un-pin"),
            json={"conversationId": conversation_id},
        )

    async def archive_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Archive a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/archive"),
            json={"conversationId": conversation_id},
        )

    async def unarchive_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Unarchive a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/unarchive"),
            json={"conversationId": conversation_id},
        )

    async def delete_conversation(
        self, conversation_id: str, scope: str = "me"
    ) -> dict[str, Any]:
        """Delete a conversation.

        Args:
            conversation_id: The conversation ID.
            scope: Deletion scope sent alongside the ID ("me" deletes
                only for this account).
        """
        return await self.request(
            self._route("POST", "/conversations/delete"),
            json={"conversationId": conversation_id, "scope": scope},
        )

    async def pin_message_in_conversation(
        self, conversation_id: str, message_id: str
    ) -> dict[str, Any]:
        """Pin a message in a conversation.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID to pin.
        """
        return await self.request(
            self._route("POST", "/conversations/pin-message"),
            json={"conversationId": conversation_id, "messageId": message_id},
        )

    async def unpin_message_in_conversation(
        self, conversation_id: str, message_id: str
    ) -> dict[str, Any]:
        """Unpin a pinned message in a conversation.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID to unpin (required by the server).
        """
        return await self.request(
            self._route("POST", "/conversations/unpin-message"),
            json={"conversationId": conversation_id, "messageId": message_id},
        )

    async def get_public_conversations(self) -> list[Any]:
        """Fetch public/DM conversations.

        The ``/conversations/get-public`` endpoint was removed from the
        server; ``/conversations/get-secret`` is used as the working
        equivalent for listing conversations.
        """
        return await self.request(
            self._route("POST", "/conversations/get-secret"), json={}
        )

    async def get_pinned_message(self, conversation_id: str) -> dict[str, Any]:
        """Get the pinned message in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/get-pinned-message"),
            json={"conversationId": conversation_id},
        )

    async def get_group_members(self, conversation_id: str) -> list[Any]:
        """Get members of a group/community conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/get-group-members"),
            json={"conversationId": conversation_id},
        )

    async def get_active_call(self, conversation_id: str) -> dict[str, Any]:
        """Check if there is an active call in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("GET", "/call/session/active/{id}", id=conversation_id)
        )

    # --- Messages ---

    async def get_conversation_messages(
        self, conversation_id: str
    ) -> list[Any]:
        """Fetch full messages for a conversation (rich format).

        This endpoint returns messages with detailed fields including
        bubble styles, frames, reactions, reply context, and forwarded content.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/messages/get"),
            json={"conversationId": conversation_id},
        )

    async def mark_messages_read(self, conversation_id: str) -> dict[str, Any]:
        """Mark all messages in a conversation as read.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/messages/mark-as-read"),
            json={"conversationId": conversation_id},
        )

    async def get_starred_messages(self, conversation_id: str) -> list[Any]:
        """Fetch starred messages in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/messages/get-starred"),
            json={"conversationId": conversation_id},
        )

    async def send_message_to_conversation(
        self,
        conversation_id: str,
        content: str,
        *,
        message_type: str = "text",
        reply_to_message_id: str | None = None,
    ) -> dict[str, Any]:
        """Send a message to a conversation.

        Args:
            conversation_id: The conversation ID.
            content: Message content.
            message_type: Message type (default 'text').
            reply_to_message_id: Optional message ID to reply to.
        """
        payload: dict[str, Any] = {
            "conversationId": conversation_id,
            "text": content,
        }
        if message_type != "text":
            payload["type"] = message_type
        if reply_to_message_id:
            payload["replyToMessageId"] = reply_to_message_id
        return await self.request(
            self._route("POST", "/messages/send"), json=payload
        )

    async def edit_message(
        self, message_id: str, content: str
    ) -> dict[str, Any]:
        """Edit a message.

        Args:
            message_id: The message ID to edit.
            content: New message content.
        """
        return await self.request(
            self._route("POST", "/messages/edit"),
            json={"messageId": message_id, "newText": content},
        )

    async def delete_message(self, message_id: str) -> dict[str, Any]:
        """Delete a message.

        Args:
            message_id: The message ID to delete.
        """
        return await self.request(
            self._route("POST", "/messages/delete"),
            json={"messageId": message_id},
        )

    async def react_to_message(
        self, message_id: str, emoji: str
    ) -> dict[str, Any]:
        """React to a message with an emoji.

        Args:
            message_id: The message ID.
            emoji: The emoji reaction.
        """
        return await self.request(
            self._route("POST", "/messages/react"),
            json={"messageId": message_id, "emoji": emoji},
        )

    async def star_message(self, message_id: str) -> dict[str, Any]:
        """Star/favorite a message.

        Args:
            message_id: The message ID.
        """
        return await self.request(
            self._route("POST", "/messages/star"),
            json={"messageId": message_id},
        )

    async def unstar_message(self, message_id: str) -> dict[str, Any]:
        """Unstar/unfavorite a message.

        Args:
            message_id: The message ID.
        """
        return await self.request(
            self._route("POST", "/messages/unstar"),
            json={"messageId": message_id},
        )

    async def mark_as_unread(
        self, conversation_id: str, message_id: str
    ) -> dict[str, Any]:
        """Mark a message as unread.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID.
        """
        return await self.request(
            self._route("POST", "/messages/mark-as-unread"),
            json={"conversationId": conversation_id, "messageId": message_id},
        )

    async def send_typing_message(
        self, conversation_id: str
    ) -> dict[str, Any]:
        """Send a typing indicator via the messages endpoint.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/messages/typing"),
            json={"conversationId": conversation_id},
        )

    # --- Stickers ---

    async def get_sticker_packs(self) -> dict[str, Any]:
        """Fetch available sticker packs."""
        return await self.request(self._route("GET", "/stickers/packs"))

    # --- Media ---

    # ================================================================
    #  ADMIN
    #  All /admin/* endpoints require administrator permissions.
    # ================================================================

    # --- Admin Dashboard ---

    async def admin_get_config(self) -> dict[str, Any]:
        """Get app config (admin view).

        The server only accepts POST for this endpoint (GET returns 500
        because it tries to read the request body).
        """
        return await self.request(
            self._route("POST", "/admin/app/config"), json={}
        )

    async def admin_get_dashboard_stats(self) -> dict[str, Any]:
        """Get dashboard statistics."""
        return await self.request(self._route("GET", "/admin/dashboard-stats"))

    async def admin_get_recent_activity(self) -> list[Any]:
        """Get recent activity."""
        return await self.request(self._route("GET", "/admin/activity/recent"))

    async def admin_get_audit_logs(self) -> list[Any]:
        """Get audit logs."""
        return await self.request(self._route("GET", "/admin/audit-logs"))

    # --- Admins & Roles ---

    async def admin_list_admins(self) -> list[Any]:
        """List administrators."""
        return await self.request(self._route("GET", "/admin/admins/list"))

    async def admin_list_roles(self) -> list[Any]:
        """List available roles."""
        return await self.request(self._route("GET", "/admin/roles/list"))

    async def admin_set_role(self, user_id: str, role: str) -> dict[str, Any]:
        """Set a user's role.

        Args:
            user_id: The user ID.
            role: The role to assign.
        """
        return await self.request(
            self._route("POST", "/admin/roles/set"),
            json={"userId": user_id, "role": role},
        )

    # --- Admin Users ---

    async def admin_list_users(self, page: int = 1) -> dict[str, Any]:
        """List users (paginated).

        Args:
            page: Page number.
        """
        return await self.request(
            self._route("GET", "/admin/users/list"),
            params={"page": page},
        )

    async def admin_search_users(self, query: str) -> list[Any]:
        """Search users (admin).

        Args:
            query: Search query.
        """
        return await self.request(
            self._route("GET", "/admin/users/search"),
            params={"q": query},
        )

    async def admin_get_user(self, user_id: str) -> dict[str, Any]:
        """Get user details (admin).

        Args:
            user_id: The user ID.
        """
        return await self.request(
            self._route("GET", "/admin/users"),
            params={"userId": user_id},
        )

    async def admin_update_user(
        self, user_id: str, fields: dict[str, Any]
    ) -> dict[str, Any]:
        """Update a user (admin).

        Args:
            user_id: The user ID.
            fields: Fields to update.
        """
        return await self.request(
            self._route("POST", "/admin/users/update"),
            json={"userId": user_id, **fields},
        )

    async def admin_delete_user(self, user_id: str) -> dict[str, Any]:
        """Delete a user (admin).

        Args:
            user_id: The user ID.
        """
        return await self.request(
            self._route("POST", "/admin/users/delete"),
            json={"userId": user_id},
        )

    async def admin_adjust_balance(
        self, user_id: str, amount: int
    ) -> dict[str, Any]:
        """Adjust a user's comet balance.

        Args:
            user_id: The user ID.
            amount: Amount to add (positive) or subtract (negative).
        """
        return await self.request(
            self._route("POST", "/admin/users/balance"),
            json={"userId": user_id, "amount": amount},
        )

    async def admin_give_item(
        self, user_id: str, item_id: str
    ) -> dict[str, Any]:
        """Give an item to a user.

        Args:
            user_id: The user ID.
            item_id: The store item ID.
        """
        return await self.request(
            self._route("POST", "/admin/users/give-item"),
            json={"userId": user_id, "itemId": item_id},
        )

    async def admin_remove_item(
        self, user_id: str, item_id: str
    ) -> dict[str, Any]:
        """Remove an item from a user.

        Args:
            user_id: The user ID.
            item_id: The store item ID.
        """
        return await self.request(
            self._route("POST", "/admin/users/remove-item"),
            json={"userId": user_id, "itemId": item_id},
        )

    # --- Admin Reports ---

    async def admin_list_reports(self, status: str = "pending") -> list[Any]:
        """List reports.

        Args:
            status: Filter by status (pending, resolved, etc.).
        """
        return await self.request(
            self._route("GET", "/admin/reports/list"),
            params={"status": status},
        )

    async def admin_get_report_content(self, report_id: str) -> dict[str, Any]:
        """Get reported content details.

        Args:
            report_id: The report ID.
        """
        return await self.request(
            self._route("GET", "/admin/reports/content"),
            params={"reportId": report_id},
        )

    async def admin_action_report(
        self, report_id: str, action: str
    ) -> dict[str, Any]:
        """Take action on a report.

        Args:
            report_id: The report ID.
            action: Action to take (e.g. 'warn', 'ban', 'dismiss').
        """
        return await self.request(
            self._route("POST", "/admin/reports/action"),
            json={"reportId": report_id, "action": action},
        )

    async def admin_update_report_status(
        self, report_id: str, status: str
    ) -> dict[str, Any]:
        """Update a report's status.

        Args:
            report_id: The report ID.
            status: New status.
        """
        return await self.request(
            self._route("POST", "/admin/reports/update-status"),
            json={"reportId": report_id, "status": status},
        )

    async def admin_analyze_report_ai(self, report_id: str) -> dict[str, Any]:
        """Run AI analysis on reported content.

        Args:
            report_id: The report ID.
        """
        return await self.request(
            self._route("POST", "/admin/reports/analyze-ai"),
            json={"reportId": report_id},
        )

    # --- Admin Moderation ---

    async def admin_get_moderation_keywords(self) -> list[Any]:
        """Get moderation keywords."""
        return await self.request(self._route("GET", "/admin/moderation/keywords"))

    # --- Admin Bugs ---

    async def admin_list_bugs(self) -> list[Any]:
        """List reported bugs."""
        return await self.request(self._route("GET", "/admin/bugs/list"))

    async def admin_resolve_bug(self, bug_id: str) -> dict[str, Any]:
        """Resolve a bug report.

        Args:
            bug_id: The bug ID.
        """
        return await self.request(
            self._route("POST", "/admin/bugs/resolve"),
            json={"bugId": bug_id},
        )

    # --- Admin Closure Reasons ---

    async def admin_list_closure_reasons(self, page: int = 1) -> dict[str, Any]:
        """List account closure reasons.

        Args:
            page: Page number.
        """
        return await self.request(
            self._route("GET", "/admin/closure-reasons"),
            params={"page": page},
        )

    # --- Admin Stats ---

    async def admin_get_ban_stats(self) -> dict[str, Any]:
        """Get ban statistics."""
        return await self.request(self._route("GET", "/admin/stats/bans"))

    async def admin_get_interaction_stats(self, days: int = 30) -> dict[str, Any]:
        """Get interaction statistics.

        Args:
            days: Number of days to look back.
        """
        return await self.request(
            self._route("GET", "/admin/stats/interactions"),
            params={"days": days},
        )

    async def admin_get_weekly_signups(self) -> dict[str, Any]:
        """Get weekly signup statistics."""
        return await self.request(self._route("GET", "/admin/stats/weekly-signups"))

    # --- Admin Subscriptions ---

    async def admin_list_subscriptions(self, page: int = 1) -> dict[str, Any]:
        """List subscriptions.

        Args:
            page: Page number.
        """
        return await self.request(
            self._route("GET", "/admin/subscriptions"),
            params={"page": page},
        )

    # --- Admin Announcements ---

    async def admin_list_announcements(self) -> list[Any]:
        """List announcements (admin)."""
        return await self.request(self._route("GET", "/admin/announcements"))

    async def admin_create_announcement(self, **kwargs: Any) -> dict[str, Any]:
        """Create or update an announcement."""
        return await self.request(
            self._route("POST", "/admin/announcements"), json=kwargs
        )

    # --- Admin Redeem ---

    async def admin_get_redeem_info(self) -> dict[str, Any]:
        """Get redeem info."""
        return await self.request(self._route("GET", "/admin/redeem"))

    async def admin_process_redeem(self, **kwargs: Any) -> dict[str, Any]:
        """Process a redemption."""
        return await self.request(
            self._route("POST", "/admin/redeem"), json=kwargs
        )

    # --- Admin Warnings ---

    async def admin_issue_warning(
        self, user_id: str, reason: str
    ) -> dict[str, Any]:
        """Issue a warning to a user.

        Args:
            user_id: The user ID.
            reason: Warning reason.
        """
        return await self.request(
            self._route("POST", "/admin/warnings/issuer"),
            json={"userId": user_id, "reason": reason},
        )

    # --- Admin Sessions ---

    async def admin_revoke_session(self, session_id: str) -> dict[str, Any]:
        """Revoke a session (admin).

        Args:
            session_id: The session ID.
        """
        return await self.request(
            self._route("POST", "/admin/revoke-session"),
            json={"sessionId": session_id},
        )

    async def admin_revoke_user_sessions(self, user_id: str) -> dict[str, Any]:
        """Revoke all sessions of a user.

        Args:
            user_id: The user ID.
        """
        return await self.request(
            self._route("POST", "/admin/revoke-user-sessions"),
            json={"userId": user_id},
        )

    # --- Admin Store ---

    async def admin_create_store_item(self, **kwargs: Any) -> dict[str, Any]:
        """Create a store item."""
        return await self.request(
            self._route("POST", "/admin/store/create"), json=kwargs
        )

    async def admin_update_store_item(
        self, item_id: str, fields: dict[str, Any]
    ) -> dict[str, Any]:
        """Update a store item.

        Args:
            item_id: The item ID.
            fields: Fields to update.
        """
        return await self.request(
            self._route("POST", "/admin/store/update"),
            json={"itemId": item_id, **fields},
        )

    async def admin_delete_store_item(self, item_id: str) -> dict[str, Any]:
        """Delete a store item.

        Args:
            item_id: The item ID.
        """
        return await self.request(
            self._route("POST", "/admin/store/delete"),
            json={"itemId": item_id},
        )

    async def admin_set_global_discount(self, percentage: int) -> dict[str, Any]:
        """Set a global discount percentage.

        Args:
            percentage: Discount percentage (0-100).
        """
        return await self.request(
            self._route("POST", "/admin/store/global-discount"),
            json={"percentage": percentage},
        )

    # ================================================================
    #  NEW ENDPOINTS
    # ================================================================

    # --- Auth (extended) ---

    async def logout(self) -> dict[str, Any]:
        """Log out the current session."""
        return await self.request(self._route("POST", "/auth/logout"), json={})

    async def set_pin(self, pin: str) -> dict[str, Any]:
        """Set a PIN for the account."""
        return await self.request(self._route("POST", "/auth/set-pin"), json={"pin": pin})

    async def verify_pin(self, pin: str) -> dict[str, Any]:
        """Verify the account PIN."""
        return await self.request(self._route("POST", "/auth/verify-pin"), json={"pin": pin})

    async def generate_custom_token(self) -> dict[str, Any]:
        """Generate a custom authentication token."""
        return await self.request(self._route("POST", "/auth/generate-custom-token"), json={})

    # --- Users (extended) ---

    async def get_user_by_path(self, uid: str) -> dict[str, Any]:
        """Fetch a user profile by UID.

        Args:
            uid: The user's unique identifier.
        """
        return await self.request(
            self._route("GET", "/users/get"),
            params={"uid": uid},
        )

    async def deactivate_account(self) -> dict[str, Any]:
        """Deactivate the current account temporarily."""
        return await self.request(self._route("POST", "/users/deactivate"), json={})

    async def search_users(self, query: str) -> list[Any]:
        """Search for users.

        Args:
            query: The search query.
        """
        return await self.request(self._route("GET", "/users/search"), params={"q": query})

    async def get_all_users(self) -> list[Any]:
        """Fetch all users (non-anonymous)."""
        return await self.request(self._route("GET", "/users/all"), params={"isAnonymous": "false"})

    async def set_user_status(self, status: str) -> dict[str, Any]:
        """Set the user's online status.

        Args:
            status: The status string.
        """
        return await self.request(self._route("POST", "/users/status"), json={"status": status})

    async def upload_avatar(self, file_path: str) -> dict[str, Any]:
        """Upload a new avatar image.

        Args:
            file_path: Path to the image file.
        """
        return await self._upload_file(file_path, "/users/avatar")

    async def upload_cover(self, file_path: str) -> dict[str, Any]:
        """Upload a new cover image.

        Args:
            file_path: Path to the image file.
        """
        return await self._upload_file(file_path, "/users/cover")

    async def equip_badge(self, badge_id: str) -> dict[str, Any]:
        """Equip or remove a profile badge.

        Args:
            badge_id: The badge item ID. Pass empty string to remove.
        """
        return await self.request(self._route("POST", "/users/equip-badge"), json={"badgeId": badge_id})

    async def get_user_music(self) -> dict[str, Any]:
        """Get the user's profile music."""
        return await self.request(self._route("POST", "/users/music"), json={})

    async def sync_premium(self) -> dict[str, Any]:
        """Synchronize premium subscription status."""
        return await self.request(self._route("POST", "/users/sync-premium"), json={})

    async def update_global_expiration(self) -> dict[str, Any]:
        """Update global expiration date."""
        return await self.request(self._route("POST", "/users/update-global-expiration"), json={})

    async def export_data(self) -> dict[str, Any]:
        """Request data export (LGPD/GDPR)."""
        return await self.request(self._route("POST", "/users/export-data"), json={})

    async def reactivate_account(self) -> dict[str, Any]:
        """Reactivate a deactivated account."""
        return await self.request(self._route("POST", "/users/reactivate"), json={})

    async def verify_age_token(self, token: str) -> dict[str, Any]:
        """Verify an age verification token.

        Args:
            token: Age verification token issued by the web flow.
        """
        return await self.request(
            self._route("POST", "/users/verify/age-token"), json={"token": token}
        )

    # --- Comments (extended) ---

    async def edit_comment(self, comment_id: str, content: str) -> dict[str, Any]:
        """Edit a comment.

        Args:
            comment_id: The comment ID.
            content: New comment content.
        """
        return await self.request(
            self._route("POST", "/comments/edit"),
            json={"commentId": comment_id, "content": content},
        )

    async def pin_comment(self, comment_id: str) -> dict[str, Any]:
        """Pin a comment on a post.

        Args:
            comment_id: The comment ID to pin.
        """
        return await self.request(
            self._route("POST", "/comments/pin"),
            json={"commentId": comment_id},
        )

    # --- Reactions (extended) ---

    async def toggle_reaction(
        self,
        entity_id: int | str,
        reaction_type: str,
        entity_type: str = "post",
    ) -> dict[str, Any]:
        """Toggle a reaction (add if not present, remove if present).

        Args:
            entity_id: The post or comment ID.
            reaction_type: Reaction type (e.g. 'love', 'like', 'haha').
            entity_type: Either 'post' or 'comment'.
        """
        return await self.request(
            self._route("POST", "/reactions/toggle"),
            json={
                "entityId": str(entity_id),
                "entityType": entity_type,
                "reactionType": reaction_type,
            },
        )

    # --- Notifications (extended) ---

    async def clear_all_notifications(self) -> dict[str, Any]:
        """Clear all notifications."""
        return await self.request(self._route("POST", "/notifications/clear-all"), json={})

    # --- Search (extended) ---

    async def search_music(self, query: str) -> dict[str, Any]:
        """Search for music via iTunes.

        Args:
            query: The music search query.
        """
        return await self.request(
            self._route("GET", "/search/music"),
            params={"q": query},
        )

    # --- Shorts (extended) ---

    async def create_short(self, file_path: str, caption: str = "") -> dict[str, Any]:
        """Create a short from a video file.

        Uploads the file to ``/upload/video`` first and then registers the
        short with the resulting CDN URL (the create endpoint does not
        accept multipart data).

        Args:
            file_path: Path to the video file.
            caption: Optional caption.
        """
        uploaded = await self.upload_file(file_path, "video")
        video_url = (
            uploaded.get("publicUrl")
            if isinstance(uploaded, dict)
            else None
        )
        if not video_url:
            raise HTTPException(400, f"Video upload failed: {uploaded}")
        payload: dict[str, Any] = {"video_url": video_url}
        if caption:
            payload["caption"] = caption
        return await self.request(
            self._route("POST", "/shorts/create"), json=payload
        )

    async def delete_short(self, short_id: str) -> dict[str, Any]:
        """Delete a short.

        Args:
            short_id: The short ID to delete.
        """
        return await self.request(
            self._route("POST", "/shorts/delete"),
            json={"shortId": short_id},
        )

    async def report_short(self, short_id: str, reason: str) -> dict[str, Any]:
        """Report a short.

        Args:
            short_id: The short ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/shorts/report"),
            json={"shortId": short_id, "reason": reason},
        )

    async def get_short_user_likes(self, user_id: str) -> list[Any]:
        """Fetch shorts liked by a user.

        Args:
            user_id: The user's ID.
        """
        data = await self.request(
            self._route("GET", "/shorts/user/likes"),
            params={"userId": user_id},
        )
        return data.get("data", data) if isinstance(data, dict) else data

    async def get_short_user_stats(self, user_id: str) -> dict[str, Any]:
        """Fetch short statistics for a user.

        Args:
            user_id: The user's ID.
        """
        return await self.request(
            self._route("GET", "/shorts/user/stats"),
            params={"userId": user_id},
        )

    # --- Live Streams ---

    async def start_live(self) -> dict[str, Any]:
        """Start a live streaming session."""
        return await self.request(self._route("POST", "/shorts/lives/start"), json={})

    async def end_live(self) -> dict[str, Any]:
        """End the current live streaming session."""
        return await self.request(self._route("POST", "/shorts/lives/end"), json={})

    async def get_active_lives(self) -> list[Any]:
        """Fetch currently active live streams."""
        return await self.request(self._route("GET", "/shorts/lives/active"))

    async def join_live(self, live_id: str) -> dict[str, Any]:
        """Join a live stream.

        Args:
            live_id: The live session ID.
        """
        return await self.request(
            self._route("POST", "/shorts/lives/join"),
            json={"liveId": live_id},
        )

    async def report_live(self, live_id: str, reason: str) -> dict[str, Any]:
        """Report a live stream.

        Args:
            live_id: The live session ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/shorts/lives/report"),
            json={"liveId": live_id, "reason": reason},
        )

    # --- Communities (extended) ---

    async def report_community(self, community_id: str, reason: str) -> dict[str, Any]:
        """Report a community.

        Args:
            community_id: The community ID.
            reason: Report reason.
        """
        return await self.request(
            self._route("POST", "/communities/report"),
            json={"communityId": community_id, "reason": reason},
        )

    # --- Community Channels (extended) ---

    async def vote_channel(self, channel_id: str, option_id: str) -> dict[str, Any]:
        """Vote on a channel poll.

        Args:
            channel_id: The channel ID.
            option_id: The option ID to vote for.
        """
        return await self.request(
            self._route("POST", "/community-channels/vote"),
            json={"channelId": channel_id, "optionId": option_id},
        )

    async def get_channel_poll_voters(self, channel_id: str, poll_id: str) -> list[Any]:
        """Fetch voters of a channel poll.

        Args:
            channel_id: The channel ID.
            poll_id: The poll ID.
        """
        return await self.request(
            self._route("GET", "/community-channels/poll-voters"),
            params={"channelId": channel_id, "pollId": poll_id},
        )

    # --- Forum Topics ---

    async def get_global_forum_topics(self, page: int = 1) -> dict[str, Any]:
        """Fetch forum topics globally.

        The global ``/forum-topics`` endpoint was removed from the server;
        forum topics are now only available per community via
        ``/communities/{id}/forum-topics``. This uses the public main
        community as a fallback.

        Args:
            page: Page number (1-indexed).
        """
        main_community = "d9fd9c70-59ef-4e45-8706-aa0bd2ef56a0"
        return await self.request(
            self._route(
                "GET",
                "/communities/{id}/forum-topics",
                id=main_community,
            ),
            params={"page": page},
        )

    # --- Dimensions (extended) ---

    async def get_dimensions_paginated(self, offset: int = 0) -> list[Any]:
        """Fetch dimensions with pagination.

        Args:
            offset: Number of items to skip.
        """
        return await self.request(
            self._route("GET", "/dimensions/list"),
            params={"offset": offset},
        )

    # --- Store (extended) ---

    async def buy_collection(self, collection_id: str) -> dict[str, Any]:
        """Buy a store collection.

        Args:
            collection_id: The collection ID.
        """
        return await self.request(
            self._route("POST", "/store/buy-collection"),
            json={"collectionId": collection_id},
        )

    async def buy_comets(self) -> dict[str, Any]:
        """Initiate purchase of in-app currency (comets)."""
        return await self.request(self._route("POST", "/store/buy-comets"), json={})

    async def gift_iap(self, item_id: str, user_id: str) -> dict[str, Any]:
        """Gift an item via in-app purchase.

        Args:
            item_id: The item ID.
            user_id: The recipient's user ID.
        """
        return await self.request(
            self._route("POST", "/store/gift-iap"),
            json={"itemId": item_id, "userId": user_id},
        )

    # --- Keys (extended) ---

    async def upload_key_pair(
        self, public_key: str, encrypted_private_key: str, iv: str = ""
    ) -> dict[str, Any]:
        """Upload a pair of encryption keys.

        Args:
            public_key: Base64-encoded public key.
            encrypted_private_key: Private key encrypted client-side.
            iv: Initialization vector used for encryption.
        """
        return await self.request(
            self._route("POST", "/keys/upload-pair"),
            json={
                "publicKey": public_key,
                "encryptedPrivateKey": encrypted_private_key,
                "iv": iv,
            },
        )

    # --- Testimonials (extended) ---

    async def search_testimonial_users(self, query: str) -> list[Any]:
        """Search for users to write a testimonial for.

        Args:
            query: The search query.
        """
        return await self.request(
            self._route("GET", "/testimonials/search-users"),
            params={"q": query},
        )

    # --- Conversations (extended) ---

    async def update_group(
        self, conversation_id: str, name: str = "", photo: str = ""
    ) -> dict[str, Any]:
        """Update group conversation info.

        Args:
            conversation_id: The conversation ID.
            name: New group name.
            photo: New group photo URL.
        """
        payload: dict[str, Any] = {"conversationId": conversation_id}
        if name:
            payload["name"] = name
        if photo:
            payload["photo"] = photo
        return await self.request(
            self._route("POST", "/conversations/update-group"), json=payload
        )

    async def update_expiration(
        self, conversation_id: str, expires_at: str
    ) -> dict[str, Any]:
        """Update message expiration for a conversation.

        Args:
            conversation_id: The conversation ID.
            expires_at: Expiration duration/value.
        """
        return await self.request(
            self._route("POST", "/conversations/update-expiration"),
            json={"conversationId": conversation_id, "expiresAt": expires_at},
        )

    async def update_screenshot_prohibition(
        self, conversation_id: str, enabled: bool
    ) -> dict[str, Any]:
        """Toggle screenshot prohibition for a conversation.

        Args:
            conversation_id: The conversation ID.
            enabled: Whether to prohibit screenshots.
        """
        return await self.request(
            self._route("POST", "/conversations/update-screenshot-prohibition"),
            json={"conversationId": conversation_id, "enabled": enabled},
        )

    async def generate_invite_link(self, conversation_id: str) -> dict[str, Any]:
        """Generate an invite link for a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/generate-invite-link"),
            json={"conversationId": conversation_id},
        )

    async def join_by_invite_link(self, link: str) -> dict[str, Any]:
        """Join a conversation via invite link.

        Args:
            link: The invite link.
        """
        return await self.request(
            self._route("POST", "/conversations/join-by-invite-link"),
            json={"link": link},
        )

    async def respond_to_invite(
        self, conversation_id: str, accept: bool
    ) -> dict[str, Any]:
        """Accept or reject a conversation invitation.

        Args:
            conversation_id: The conversation ID.
            accept: Whether to accept the invitation.
        """
        return await self.request(
            self._route("POST", "/conversations/respond-to-invite"),
            json={"conversationId": conversation_id, "accept": accept},
        )

    async def reveal_match(self, conversation_id: str) -> dict[str, Any]:
        """Reveal match in a dating conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self.request(
            self._route("POST", "/conversations/reveal-match"),
            json={"conversationId": conversation_id},
        )

    async def set_member_role(
        self, conversation_id: str, user_id: str, role: str
    ) -> dict[str, Any]:
        """Set a member's role in a group conversation.

        Args:
            conversation_id: The conversation ID.
            user_id: The user ID.
            role: The role to assign.
        """
        return await self.request(
            self._route("POST", "/conversations/set-member-role"),
            json={"conversationId": conversation_id, "userId": user_id, "role": role},
        )

    async def get_invite_preview(self, link: str) -> dict[str, Any]:
        """Get a preview of a conversation invite link.

        Args:
            link: The invite link.
        """
        return await self.request(
            self._route("GET", "/conversations/get-invite-preview/{link}", link=link)
        )

    # --- Messages (extended) ---

    async def mark_view_once_opened(self, message_id: str) -> dict[str, Any]:
        """Mark a view-once message as opened.

        Args:
            message_id: The message ID.
        """
        return await self.request(
            self._route("POST", "/messages/mark-view-once-opened"),
            json={"messageId": message_id},
        )

    async def update_transcription(
        self, message_id: str, transcription: str
    ) -> dict[str, Any]:
        """Update the transcription of an audio message.

        Args:
            message_id: The message ID.
            transcription: The transcription text.
        """
        return await self.request(
            self._route("POST", "/messages/update-transcription"),
            json={"messageId": message_id, "transcription": transcription},
        )

    # --- Calls ---

    async def create_call_session(self, conversation_id: str) -> dict[str, Any]:
        """Start a new call session.

        Args:
            conversation_id: The conversation to call.
        """
        return await self.request(
            self._route("POST", "/call/session/new"),
            json={"conversationId": conversation_id},
        )

    async def renegotiate_call(self, session_id: str) -> dict[str, Any]:
        """Renegotiate a call session.

        Args:
            session_id: The call session ID.
        """
        return await self.request(
            self._route("POST", "/call/session/renegotiate"),
            json={"sessionId": session_id},
        )

    async def add_call_track(self, session_id: str, track: str) -> dict[str, Any]:
        """Add a media track to a call.

        Args:
            session_id: The call session ID.
            track: Track data/ID.
        """
        return await self.request(
            self._route("POST", "/call/session/tracks/new"),
            json={"sessionId": session_id, "track": track},
        )

    async def close_call_track(self, session_id: str, track_id: str) -> dict[str, Any]:
        """Close a media track in a call.

        Args:
            session_id: The call session ID.
            track_id: The track ID to close.
        """
        return await self.request(
            self._route("POST", "/call/session/tracks/close"),
            json={"sessionId": session_id, "trackId": track_id},
        )

    async def notify_call(self, conversation_id: str, user_id: str) -> dict[str, Any]:
        """Notify a user about an incoming call.

        Args:
            conversation_id: The conversation ID.
            user_id: The user to notify.
        """
        return await self.request(
            self._route("POST", "/call/notify"),
            json={"conversationId": conversation_id, "userId": user_id},
        )

    # --- Match ---

    async def enter_match_queue(self) -> dict[str, Any]:
        """Enter the matchmaking queue."""
        return await self.request(self._route("POST", "/match/enter-queue"), json={})

    async def leave_match_queue(self) -> dict[str, Any]:
        """Leave the matchmaking queue."""
        return await self.request(self._route("POST", "/match/leave-queue"), json={})

    # --- Upload (generic by type) ---

    async def _upload_file(
        self, file_path: str, endpoint: str, *, extra_fields: Optional[dict[str, str]] = None
    ) -> dict[str, Any]:
        """Internal helper to upload a file to a specific endpoint.

        Args:
            file_path: Path to the file on disk.
            endpoint: The upload API endpoint path.
            extra_fields: Optional extra form fields to include.
        """
        session = await self._get_session()
        headers = self._build_headers()
        del headers["Content-Type"]

        content_type = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        filename = file_path.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]

        with open(file_path, "rb") as f:
            data = aiohttp.FormData()
            if extra_fields:
                for key, value in extra_fields.items():
                    data.add_field(key, value)
            data.add_field("file", f, filename=filename, content_type=content_type)

            async with session.post(
                self._route("POST", endpoint).url,
                headers=headers,
                data=data,
            ) as resp:
                result = await resp.json(content_type=None)
                if not (200 <= resp.status < 300):
                    raise HTTPException(resp.status, str(result))
                return result

    async def upload_file(self, file_path: str, media_type: str) -> dict[str, Any]:
        """Upload a media file to the matching ``/upload/{media_type}`` endpoint.

        Args:
            file_path: Path to the file on disk.
            media_type: Upload type (image, video, audio, short, frame,
                document, community-image, cinema-cover, wiki-image).
        """
        return await self._upload_file(file_path, f"/upload/{media_type}")

    # --- Announcements ---

    async def get_latest_announcements(self) -> list[Any]:
        """Fetch the latest announcements."""
        return await self.request(self._route("GET", "/announcements/latest"))

    # --- Feed ---

    async def get_feed(self, page: int = 1) -> list[Any]:
        """Fetch the main feed.

        Args:
            page: Page number (1-indexed).
        """
        limit = 50
        offset = (page - 1) * limit
        return await self.request(
            self._route("GET", "/posts/get-global"),
            params={"limit": limit, "offset": offset},
        )

    # --- Ads ---

    async def get_ad_status(self) -> dict[str, Any]:
        """Check ad availability/status."""
        return await self.request(self._route("GET", "/ads/status"))

    async def claim_ad_reward(self) -> dict[str, Any]:
        """Claim a reward for watching an ad."""
        return await self.request(self._route("POST", "/ads/reward"), json={})

    # --- Support ---

    async def report_bug(self, description: str) -> dict[str, Any]:
        """Report a bug.

        Args:
            description: Bug description.
        """
        return await self.request(
            self._route("POST", "/support/report-bug"),
            json={"description": description},
        )
