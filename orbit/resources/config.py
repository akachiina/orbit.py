from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class ConfigResource:
    """Resource for app configuration, feed, stickers, announcements, ads, and support.

    Accessed via ``client.config``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_app_config(self) -> dict[str, Any]:
        """Fetch the app configuration (maintenance mode, force update, etc.)."""
        return await self._http.get_app_config()

    async def get_sticker_packs(self) -> dict[str, Any]:
        """Fetch available sticker packs."""
        return await self._http.get_sticker_packs()

    async def get_latest_announcements(self) -> list[Any]:
        """Fetch the latest announcements."""
        return await self._http.get_latest_announcements()

    async def get_feed(self, page: int = 1) -> list[Any]:
        """Fetch the main feed."""
        return await self._http.get_feed(page=page)

    # --- Ads ---

    async def get_ad_status(self) -> dict[str, Any]:
        """Check ad availability/status."""
        return await self._http.get_ad_status()

    async def claim_ad_reward(self) -> dict[str, Any]:
        """Claim a reward for watching an ad."""
        return await self._http.claim_ad_reward()

    # --- Support ---


    async def get_moderation_keywords(self) -> dict[str, Any]:
        """Fetch the platform moderation keyword blocklist."""
        return await self._http.get_moderation_keywords()

    async def report_bug(self, description: str) -> dict[str, Any]:
        """Report a bug."""
        return await self._http.report_bug(description)
