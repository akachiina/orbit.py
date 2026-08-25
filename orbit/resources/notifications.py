from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.notification import Notification


class NotificationResource:
    """Resource for notification operations.

    Accessed via ``client.notifications``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def fetch(
        self,
        limit: int = 100,
        page: int = 1,
        filter: str = "all",
    ) -> list[Notification]:
        """Fetch notifications.

        Args:
            limit: Maximum notifications per page.
            page: Page number (1-indexed).
            filter: Filter type ('all', 'social', 'mentions', 'reactions').

        Returns:
            List of :class:`~orbit.models.notification.Notification` objects.
        """
        from ..models.notification import Notification
        data = await self._http.get_notifications(limit=limit, page=page, filter=filter)
        return [Notification.from_data(n) for n in data]

    async def mark_read(self, ids: list[str]) -> dict[str, Any]:
        """Mark specific notifications as read.

        Args:
            ids: List of notification IDs to mark as read.
        """
        return await self._http.mark_notifications_read(ids)

    async def mark_all_read(self, max_pages: int = 20) -> dict[str, Any]:
        """Mark all unread notifications as read.

        Args:
            max_pages: Safety cap for the pagination loop.
        """
        from ..models.notification import Notification
        page = 1
        all_unread_ids: list[str] = []
        while page <= max_pages:
            data = await self._http.get_notifications(limit=100, page=page, filter="all")
            if not data:
                break
            unread = [Notification.from_data(n) for n in data if not n.get("is_read") and not n.get("isRead")]
            all_unread_ids.extend(n.id for n in unread)
            if len(data) < 100:
                break
            page += 1
        if all_unread_ids:
            return await self.mark_read(all_unread_ids)
        return {"success": True}

    async def get_settings(self) -> dict[str, Any]:
        """Get notification settings."""
        return await self._http.get_notification_settings()

    async def update_settings(self, settings: dict[str, bool]) -> dict[str, Any]:
        """Update notification settings.

        Args:
            settings: Dictionary mapping setting names to enabled/disabled.
        """
        return await self._http.update_notification_settings(settings)

    async def clear_all(self) -> dict[str, Any]:
        """Clear all notifications."""
        return await self._http.clear_all_notifications()
