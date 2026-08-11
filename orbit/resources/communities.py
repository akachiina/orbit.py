from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.community import Community
    from ..models.community_post import CommunityPost
    from ..models.forum_topic import ForumTopic


class CommunityResource:
    """Resource for community operations.

    Accessed via ``client.communities``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def fetch(self, filter: str = "mine") -> list[Community]:
        """Get communities.

        Args:
            filter: Filter type (e.g. 'mine', 'all').

        Returns:
            List of :class:`~orbit.models.community.Community` objects.
        """
        from ..models.community import Community
        data = await self._http.get_communities(filter=filter)
        return [Community.from_data(c) for c in data]

    async def get(self, community_id: str) -> Community:
        """Get a single community by ID.

        Args:
            community_id: The community ID.

        Returns:
            A :class:`~orbit.models.community.Community` object.
        """
        from ..models.community import Community
        data = await self._http.get_community(community_id)
        return Community.from_data(data)

    async def create(self, name: str, **kwargs: Any) -> dict[str, Any]:
        """Create a new community.

        Args:
            name: Community name.
            **kwargs: Additional community fields (description, icon, etc.).
        """
        return await self._http.create_community(name, **kwargs)

    async def join(self, community_id: str) -> dict[str, Any]:
        """Join a community.

        Args:
            community_id: The community ID to join.
        """
        return await self._http.join_community(community_id)

    async def leave(self, community_id: str) -> dict[str, Any]:
        """Leave a community.

        Args:
            community_id: The community ID to leave.
        """
        return await self._http.leave_community(community_id)

    async def read(self, community_id: str) -> dict[str, Any]:
        """Mark a community as read.

        Args:
            community_id: The community ID.
        """
        return await self._http.read_community(community_id)

    async def get_feed(
        self, community_id: str, *, page: int = 1
    ) -> list[CommunityPost]:
        """Get the post feed for a community.

        Args:
            community_id: The community ID.
            page: Page number (1-indexed).

        Returns:
            List of :class:`~orbit.models.community_post.CommunityPost` objects.
        """
        from ..models.community_post import CommunityPost
        data = await self._http.get_community_feed(community_id, page=page)
        return [CommunityPost.from_data(p) for p in data]

    async def get_forum_topics(
        self, community_id: str, *, page: int = 1
    ) -> dict[str, Any]:
        """Get forum topics for a community.

        Returns a dict with ``topics`` (list of :class:`~orbit.models.forum_topic.ForumTopic`)
        and ``pagination`` info.

        Args:
            community_id: The community ID.
            page: Page number (1-indexed).
        """
        from ..models.forum_topic import ForumTopic
        data = await self._http.get_community_forum_topics(community_id, page=page)
        topics = [ForumTopic.from_data(t) for t in data.get("topics", [])]
        return {"topics": topics, "pagination": data.get("pagination", {})}

    async def get_polls(self, community_id: str) -> list[dict[str, Any]]:
        """Get active polls for a community.

        Args:
            community_id: The community ID.
        """
        return await self._http.get_community_polls(community_id)

    async def get_events(self, community_id: str) -> list[dict[str, Any]]:
        """Get events for a community.

        Args:
            community_id: The community ID.
        """
        return await self._http.get_community_events(community_id)

    async def get_members(self, community_id: str) -> list[dict[str, Any]]:
        """Get members of a community.

        Args:
            community_id: The community ID.

        Returns:
            List of member dictionaries.
        """
        return await self._http.get_community_members(community_id)

    async def report(self, community_id: str, reason: str) -> dict[str, Any]:
        """Report a community.

        Args:
            community_id: The community ID.
            reason: Report reason.
        """
        return await self._http.report_community(community_id, reason)

    # --- Community Posts ---

    async def get_posts(self, community_id: str) -> list[dict[str, Any]]:
        """Fetch posts from a community.

        Args:
            community_id: The community ID.
        """
        return await self._http.get_community_posts(community_id)

    async def get_post_comments(self, post_id: str) -> list[dict[str, Any]]:
        """Fetch comments on a community post.

        Args:
            post_id: The community post ID.
        """
        return await self._http.get_community_post_comments(post_id)

    async def report_post(self, post_id: str, reason: str) -> dict[str, Any]:
        """Report a community post.

        Args:
            post_id: The community post ID.
            reason: Report reason.
        """
        return await self._http.report_community_post(post_id, reason)

    # --- Community Channels ---

    async def get_channels(self, community_id: str) -> list[dict[str, Any]]:
        """Fetch channels of a community.

        Args:
            community_id: The community ID.
        """
        return await self._http.get_community_channels(community_id)

    async def vote_channel(self, channel_id: str, option_id: str) -> dict[str, Any]:
        """Vote on a channel poll.

        Args:
            channel_id: The channel ID.
            option_id: The option ID to vote for.
        """
        return await self._http.vote_channel(channel_id, option_id)

    async def get_channel_poll_voters(
        self, channel_id: str, poll_id: str
    ) -> list[dict[str, Any]]:
        """Fetch voters of a channel poll.

        Args:
            channel_id: The channel ID.
            poll_id: The poll ID.
        """
        return await self._http.get_channel_poll_voters(channel_id, poll_id)

    # --- Forum Topics ---

    async def get_global_forum_topics(
        self, page: int = 1
    ) -> dict[str, Any]:
        """Fetch forum topics globally.

        Args:
            page: Page number (1-indexed).
        """
        return await self._http.get_global_forum_topics(page=page)
