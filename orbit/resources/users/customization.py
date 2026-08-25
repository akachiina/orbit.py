"""Customization resource -- avatar, cover, frames, badges, status, and more."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient


class CustomizationResource:
    """Resource for profile customization operations.

    Accessed via ``client.users.customization``.

    Handles avatar/cover uploads, profile frames, badges, online status,
    profile music, FCM tokens, premium sync, and age verification.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def upload_avatar(self, file_path: str) -> dict[str, Any]:
        """Upload a new avatar (profile picture) image.

        Args:
            file_path: Path to the image file on disk.

        Returns:
            API response payload.
        """
        return await self._http.upload_avatar(file_path)

    async def upload_cover(self, file_path: str) -> dict[str, Any]:
        """Upload a new cover image for the profile.

        Args:
            file_path: Path to the image file on disk.

        Returns:
            API response payload.
        """
        return await self._http.upload_cover(file_path)

    async def set_frame(self, frame_id: str) -> dict[str, Any]:
        """Set the profile frame.

        Args:
            frame_id: The frame item ID.

        Returns:
            API response payload.
        """
        return await self._http.set_frame(frame_id)

    async def equip_badge(self, badge_id: str) -> dict[str, Any]:
        """Equip or remove a profile badge.

        Args:
            badge_id: The badge item ID. Pass empty string to remove.

        Returns:
            API response payload.
        """
        return await self._http.equip_badge(badge_id)

    async def set_status(self, status: str) -> dict[str, Any]:
        """Set the user's online status.

        Args:
            status: The status string (e.g. ``"online"``).

        Returns:
            API response payload.
        """
        return await self._http.set_user_status(status)

    async def get_music(self) -> dict[str, Any]:
        """Get the user's profile music.

        Returns:
            Profile music data dict.
        """
        return await self._http.get_user_music()

    async def register_fcm_token(self, fcm_token: str) -> dict[str, Any]:
        """Register a Firebase Cloud Messaging token for push notifications.

        Args:
            fcm_token: The FCM token from the device.

        Returns:
            API response payload.
        """
        return await self._http.register_fcm_token(fcm_token)

    async def sync_premium(self) -> dict[str, Any]:
        """Synchronize premium subscription status.

        Returns:
            API response payload.
        """
        return await self._http.sync_premium()

    async def update_global_expiration(self) -> dict[str, Any]:
        """Update global expiration date.

        Returns:
            API response payload.
        """
        return await self._http.update_global_expiration()

    async def verify_age_token(self, token: str) -> dict[str, Any]:
        """Verify an age verification token.

        Args:
            token: Token issued by the age verification web flow.
        """
        return await self._http.verify_age_token(token)
