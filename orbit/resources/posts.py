from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.post import Post
    from ..models.comment import Comment
    from ..models.reaction import Reaction


class PostResource:
    """Resource for post, comment, and reaction operations.

    Accessed via ``client.posts``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def fetch_global(self, limit: int = 50, offset: int = 0) -> list[Post]:
        """Fetch the global post feed.

        Args:
            limit: Maximum number of posts to return.
            offset: Number of posts to skip for pagination.

        Returns:
            List of :class:`~orbit.models.post.Post` objects.
        """
        from ..models.post import Post
        data = await self._http.get_global_feed(limit=limit, offset=offset)
        return [Post.from_data(p) for p in data]

    async def get(self, post_id: int | str) -> Post:
        """Get a single post by ID.

        Args:
            post_id: The post ID.

        Returns:
            A :class:`~orbit.models.post.Post` object.
        """
        from ..models.post import Post
        data = await self._http.get_post(post_id)
        return Post.from_data(data)

    async def create(
        self,
        caption: str,
        *,
        visibility: str = "public",
        image_url: Optional[str] = None,
        community_id: Optional[str] = None,
    ) -> Post:
        """Create a new post.

        Args:
            caption: The post text content.
            visibility: Post visibility ('public', 'private', 'friends').
            image_url: Optional image URL to attach.
            community_id: Optional community to post in.

        Returns:
            The created :class:`~orbit.models.post.Post`.
        """
        from ..models.post import Post
        payload: dict[str, Any] = {"caption": caption, "visibility": visibility}
        if image_url:
            payload["image"] = image_url
        if community_id:
            payload["community_id"] = community_id
        data = await self._http.create_post(payload)
        if isinstance(data, dict) and "post" in data:
            data = data["post"]
        return Post.from_data(data)

    async def delete(self, post_id: int | str) -> dict[str, Any]:
        """Delete a post.

        Args:
            post_id: The post ID to delete.
        """
        return await self._http.delete_post(post_id)

    async def repost(self, post_id: int | str, caption: str = "") -> Post:
        """Repost an existing post.

        Args:
            post_id: The original post ID.
            caption: Optional caption for the repost.

        Returns:
            The reposted :class:`~orbit.models.post.Post`.
        """
        from ..models.post import Post
        data = await self._http.repost(post_id, caption=caption)
        return Post.from_data(data)

    async def bookmark(self, post_id: int | str) -> dict[str, Any]:
        """Bookmark/save a post.

        Args:
            post_id: The post ID to bookmark.
        """
        return await self._http.bookmark_post(post_id)

    async def get_comments(self, post_id: int | str) -> list[Comment]:
        """Get comments for a post.

        Args:
            post_id: The post ID.

        Returns:
            List of :class:`~orbit.models.comment.Comment` objects.
        """
        from ..models.comment import Comment
        data = await self._http.get_comments(post_id)
        return [Comment.from_data(c) for c in data]

    async def create_comment(
        self, post_id: int | str, content: str, *, parent_id: Optional[str] = None
    ) -> dict[str, Any]:
        """Create a comment on a post.

        Args:
            post_id: The post ID to comment on.
            content: The comment text.
            parent_id: Optional parent comment ID for threaded replies.
        """
        return await self._http.create_comment(post_id, content, parent_id=parent_id)

    async def delete_comment(self, comment_id: str) -> dict[str, Any]:
        """Delete a comment.

        Args:
            comment_id: The comment ID to delete.
        """
        return await self._http.delete_comment(comment_id)

    async def edit_comment(self, comment_id: str, content: str) -> dict[str, Any]:
        """Edit a comment.

        Args:
            comment_id: The comment ID to edit.
            content: New comment content.
        """
        return await self._http.edit_comment(comment_id, content)

    async def pin_comment(self, comment_id: str) -> dict[str, Any]:
        """Pin a comment on a post.

        Args:
            comment_id: The comment ID to pin.
        """
        return await self._http.pin_comment(comment_id)

    async def get_reactions(
        self, entity_id: int | str, entity_type: str = "post"
    ) -> list[Reaction]:
        """Get reactions for a post or comment.

        Args:
            entity_id: The post or comment ID.
            entity_type: Either 'post' or 'comment'.

        Returns:
            List of :class:`~orbit.models.reaction.Reaction` objects.
        """
        from ..models.reaction import Reaction
        data = await self._http.get_reactions(entity_id, entity_type=entity_type)
        return [Reaction.from_data(r) for r in data]

    async def add_reaction(
        self, entity_id: int | str, reaction_type: str, entity_type: str = "post"
    ) -> dict[str, Any]:
        """Add a reaction to a post or comment.

        Args:
            entity_id: The post or comment ID.
            reaction_type: Reaction type (e.g. 'love', 'like', 'haha').
            entity_type: Either 'post' or 'comment'.
        """
        return await self._http.add_reaction(entity_id, reaction_type, entity_type)

    async def remove_reaction(
        self, entity_id: int | str, entity_type: str = "post"
    ) -> dict[str, Any]:
        """Remove a reaction from a post or comment.

        Args:
            entity_id: The post or comment ID.
            entity_type: Either 'post' or 'comment'.
        """
        return await self._http.remove_reaction(entity_id, entity_type)

    # --- Extended ---

    async def edit(
        self, post_id: int | str, *, content: str = "", caption: str = ""
    ) -> dict[str, Any]:
        """Edit a post.

        Args:
            post_id: The post ID to edit.
            content: New content.
            caption: New caption.
        """
        return await self._http.edit_post(post_id, content=content, caption=caption)

    async def create_poll(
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
        return await self._http.create_poll_post(
            content, options, expires_at=expires_at
        )

    async def vote_poll(self, poll_id: str, option_id: str) -> dict[str, Any]:
        """Vote on a poll.

        Args:
            poll_id: The poll ID.
            option_id: The option ID to vote for.
        """
        return await self._http.vote_poll(poll_id, option_id)

    async def pin(self, post_id: int | str) -> dict[str, Any]:
        """Pin a post to profile.

        Args:
            post_id: The post ID to pin.
        """
        return await self._http.pin_post(post_id)

    async def toggle_favorite(self, post_id: int | str) -> dict[str, Any]:
        """Toggle a post as favorite (save/unsave).

        Args:
            post_id: The post ID.
        """
        return await self._http.toggle_favorite(post_id)

    async def get_favorites(self) -> list[Post]:
        """Get favorited/saved posts.

        Returns:
            List of :class:`~orbit.models.post.Post` objects.
        """
        from ..models.post import Post
        data = await self._http.get_favorites()
        return [Post.from_data(p) for p in data]

    async def report(
        self, post_id: int | str, reason: str, description: str = ""
    ) -> dict[str, Any]:
        """Report a post.

        Args:
            post_id: The post ID to report.
            reason: Report reason.
            description: Optional detailed description.
        """
        return await self._http.report_post(post_id, reason, description)

    async def get_user_posts(self, user_id: str) -> list[Post]:
        """Get posts by a specific user.

        Args:
            user_id: The user ID.

        Returns:
            List of :class:`~orbit.models.post.Post` objects.
        """
        from ..models.post import Post
        data = await self._http.get_user_posts(user_id)
        return [Post.from_data(p) for p in data]

    async def get_poll_voters(self, poll_id: str) -> list[Any]:
        """Fetch voters of a poll.

        Args:
            poll_id: The poll ID.
        """
        return await self._http.get_poll_voters(poll_id)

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
        return await self._http.toggle_reaction(entity_id, reaction_type, entity_type)

    async def get_feed(self, page: int = 1) -> list[Any]:
        """Fetch the main feed.

        Args:
            page: Page number (1-indexed).
        """
        return await self._http.get_feed(page=page)
