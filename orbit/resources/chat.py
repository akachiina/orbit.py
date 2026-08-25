from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.conversation import Conversation
    from ..models.message import Message


class ChatResource:
    """Resource for chat and messaging operations.

    Accessed via ``client.chat``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    # --- Conversations ---

    async def get_conversations(self) -> list[Conversation]:
        """Get the user's conversations.

        Returns:
            List of :class:`~orbit.models.conversation.Conversation` objects.
        """
        from ..models.conversation import Conversation
        data = await self._http.get_conversations()
        return [Conversation.from_data(c) for c in data]

    async def get_archived(self) -> list[dict[str, Any]]:
        """Get archived conversations."""
        return await self._http.get_archived_conversations()

    async def get_pinned(self, conversation_id: str) -> dict[str, Any]:
        """Get the pinned message in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.get_pinned_message(conversation_id)

    async def get_group_members(self, conversation_id: str) -> list[dict[str, Any]]:
        """Get members of a group/community conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.get_group_members(conversation_id)

    async def get_active_call(self, conversation_id: str) -> dict[str, Any]:
        """Check if there is an active call in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.get_active_call(conversation_id)

    async def create_group(
        self, name: str, members: list[str]
    ) -> dict[str, Any]:
        """Create a new group conversation.

        Args:
            name: Group name.
            members: List of user IDs to add.
        """
        return await self._http.create_group(name, members)

    async def join_group(self, conversation_id: str) -> dict[str, Any]:
        """Join a group conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.join_group(conversation_id)

    async def leave_group(self, conversation_id: str) -> dict[str, Any]:
        """Leave a group conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.leave_group(conversation_id)

    async def add_members(
        self, conversation_id: str, members: list[str]
    ) -> dict[str, Any]:
        """Add members to a group conversation.

        Args:
            conversation_id: The conversation ID.
            members: List of user IDs to add.
        """
        return await self._http.add_members(conversation_id, members)

    async def remove_member(
        self, conversation_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove a member from a group conversation.

        Args:
            conversation_id: The conversation ID.
            user_id: The user ID to remove.
        """
        return await self._http.remove_member(conversation_id, user_id)

    async def mute(self, conversation_id: str) -> dict[str, Any]:
        """Mute a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.mute_conversation(conversation_id)

    async def unmute(self, conversation_id: str) -> dict[str, Any]:
        """Unmute a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.unmute_conversation(conversation_id)

    async def pin(self, conversation_id: str) -> dict[str, Any]:
        """Pin a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.pin_conversation(conversation_id)

    async def unpin(self, conversation_id: str) -> dict[str, Any]:
        """Unpin a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.unpin_conversation(conversation_id)

    async def archive(self, conversation_id: str) -> dict[str, Any]:
        """Archive a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.archive_conversation(conversation_id)

    async def unarchive(self, conversation_id: str) -> dict[str, Any]:
        """Unarchive a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.unarchive_conversation(conversation_id)

    async def delete_conversation(self, conversation_id: str) -> dict[str, Any]:
        """Delete a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.delete_conversation(conversation_id)

    async def pin_message(
        self, conversation_id: str, message_id: str
    ) -> dict[str, Any]:
        """Pin a message in a conversation.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID to pin.
        """
        return await self._http.pin_message_in_conversation(
            conversation_id, message_id
        )

    async def unpin_message(self, conversation_id: str, message_id: str) -> dict[str, Any]:
        """Unpin a pinned message in a conversation.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID to unpin (required by the server).
        """
        return await self._http.unpin_message_in_conversation(
            conversation_id, message_id
        )

    # --- Messages ---

    async def get_lightweight_messages(
        self, conversation_id: str, limit: int = 50
    ) -> list[dict[str, Any]]:
        """Get messages in a conversation (lightweight format).

        Args:
            conversation_id: The conversation ID.
            limit: Maximum number of messages to return.
        """
        return await self._http.get_messages(conversation_id, limit=limit)

    async def get_messages(self, conversation_id: str) -> list[Message]:
        """Get full messages with rich detail (bubble styles, frames, reactions, etc.).

        Returns:
            List of :class:`~orbit.models.message.Message` objects.
        """
        from ..models.message import Message
        data = await self._http.get_conversation_messages(conversation_id)
        return [Message.from_data(m) for m in data]

    async def get_starred(self, conversation_id: str) -> list[Message]:
        """Get starred messages in a conversation.

        Returns:
            List of :class:`~orbit.models.message.Message` objects.
        """
        from ..models.message import Message
        data = await self._http.get_starred_messages(conversation_id)
        return [Message.from_data(m) for m in data]

    async def mark_read(self, conversation_id: str) -> dict[str, Any]:
        """Mark all messages in a conversation as read.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.mark_messages_read(conversation_id)

    async def mark_unread(
        self, conversation_id: str, message_id: str
    ) -> dict[str, Any]:
        """Mark a specific message as unread.

        Args:
            conversation_id: The conversation ID.
            message_id: The message ID.
        """
        return await self._http.mark_as_unread(conversation_id, message_id)

    async def send(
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
        return await self._http.send_message_to_conversation(
            conversation_id,
            content,
            message_type=message_type,
            reply_to_message_id=reply_to_message_id,
        )

    async def edit(self, message_id: str, content: str) -> dict[str, Any]:
        """Edit a message.

        Args:
            message_id: The message ID to edit.
            content: New message content.
        """
        return await self._http.edit_message(message_id, content)

    async def delete_message(self, message_id: str) -> dict[str, Any]:
        """Delete a message.

        Args:
            message_id: The message ID to delete.
        """
        return await self._http.delete_message(message_id)

    async def react(self, message_id: str, emoji: str) -> dict[str, Any]:
        """React to a message with an emoji.

        Args:
            message_id: The message ID.
            emoji: The emoji reaction.
        """
        return await self._http.react_to_message(message_id, emoji)

    async def star(self, message_id: str) -> dict[str, Any]:
        """Star/favorite a message.

        Args:
            message_id: The message ID.
        """
        return await self._http.star_message(message_id)

    async def unstar(self, message_id: str) -> dict[str, Any]:
        """Unstar/unfavorite a message.

        Args:
            message_id: The message ID.
        """
        return await self._http.unstar_message(message_id)

    async def typing(self, conversation_id: str) -> dict[str, Any]:
        """Send a typing indicator to a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.send_typing_message(conversation_id)

    async def get_secret(self) -> dict[str, Any]:
        """Get the E2E encryption secret for chats."""
        return await self._http.get_chat_secret()

    async def get_public(self) -> list[dict[str, Any]]:
        """Fetch public/DM conversations."""
        return await self._http.get_public_conversations()

    # --- Conversation Management ---

    async def update_group(
        self, conversation_id: str, name: str = "", photo: str = ""
    ) -> dict[str, Any]:
        """Update group conversation info.

        Args:
            conversation_id: The conversation ID.
            name: New group name.
            photo: New group photo URL.
        """
        return await self._http.update_group(conversation_id, name=name, photo=photo)

    async def update_expiration(
        self, conversation_id: str, expires_at: str
    ) -> dict[str, Any]:
        """Update message expiration for a conversation.

        Args:
            conversation_id: The conversation ID.
            expires_at: Expiration duration/value.
        """
        return await self._http.update_expiration(conversation_id, expires_at)

    async def update_screenshot_prohibition(
        self, conversation_id: str, enabled: bool
    ) -> dict[str, Any]:
        """Toggle screenshot prohibition for a conversation.

        Args:
            conversation_id: The conversation ID.
            enabled: Whether to prohibit screenshots.
        """
        return await self._http.update_screenshot_prohibition(conversation_id, enabled)

    async def generate_invite_link(self, conversation_id: str) -> dict[str, Any]:
        """Generate an invite link for a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.generate_invite_link(conversation_id)

    async def join_by_invite_link(self, link: str) -> dict[str, Any]:
        """Join a conversation via invite link.

        Args:
            link: The invite link.
        """
        return await self._http.join_by_invite_link(link)

    async def respond_to_invite(
        self, conversation_id: str, accept: bool
    ) -> dict[str, Any]:
        """Accept or reject a conversation invitation.

        Args:
            conversation_id: The conversation ID.
            accept: Whether to accept the invitation.
        """
        return await self._http.respond_to_invite(conversation_id, accept)

    async def reveal_match(self, conversation_id: str) -> dict[str, Any]:
        """Reveal match in a dating conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.reveal_match(conversation_id)

    async def set_member_role(
        self, conversation_id: str, user_id: str, role: str
    ) -> dict[str, Any]:
        """Set a member's role in a group conversation.

        Args:
            conversation_id: The conversation ID.
            user_id: The user ID.
            role: The role to assign.
        """
        return await self._http.set_member_role(conversation_id, user_id, role)

    async def get_invite_preview(self, link: str) -> dict[str, Any]:
        """Get a preview of a conversation invite link.

        Args:
            link: The invite link.
        """
        return await self._http.get_invite_preview(link)

    # --- Messages (additional) ---

    async def mark_view_once_opened(self, message_id: str) -> dict[str, Any]:
        """Mark a view-once message as opened.

        Args:
            message_id: The message ID.
        """
        return await self._http.mark_view_once_opened(message_id)

    async def update_transcription(
        self, message_id: str, transcription: str
    ) -> dict[str, Any]:
        """Update the transcription of an audio message.

        Args:
            message_id: The message ID.
            transcription: The transcription text.
        """
        return await self._http.update_transcription(message_id, transcription)
