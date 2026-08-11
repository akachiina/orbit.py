from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class CallsResource:
    """Resource for voice/video call operations.

    Accessed via ``client.calls``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def create_session(self, conversation_id: str) -> dict[str, Any]:
        """Start a new call session.

        Args:
            conversation_id: The conversation to call.
        """
        return await self._http.create_call_session(conversation_id)

    async def get_active(self, conversation_id: str) -> dict[str, Any]:
        """Check for an active call in a conversation.

        Args:
            conversation_id: The conversation ID.
        """
        return await self._http.get_active_call(conversation_id)

    async def renegotiate(self, session_id: str) -> dict[str, Any]:
        """Renegotiate a call session.

        Args:
            session_id: The call session ID.
        """
        return await self._http.renegotiate_call(session_id)

    async def add_track(self, session_id: str, track: str) -> dict[str, Any]:
        """Add a media track to a call.

        Args:
            session_id: The call session ID.
            track: Track data/ID.
        """
        return await self._http.add_call_track(session_id, track)

    async def close_track(self, session_id: str, track_id: str) -> dict[str, Any]:
        """Close a media track in a call.

        Args:
            session_id: The call session ID.
            track_id: The track ID to close.
        """
        return await self._http.close_call_track(session_id, track_id)

    async def notify(self, conversation_id: str, user_id: str) -> dict[str, Any]:
        """Notify a user about an incoming call.

        Args:
            conversation_id: The conversation ID.
            user_id: The user to notify.
        """
        return await self._http.notify_call(conversation_id, user_id)
