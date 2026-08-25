from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class CinemaResource:
    """Resource for cinema (shared watch rooms) operations.

    Accessed via ``client.cinema``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def list(self) -> list[dict[str, Any]]:
        """Get all cinema rooms."""
        return await self._http.get_cinema_rooms()

    async def get(self, cinema_id: str) -> dict[str, Any]:
        """Get a cinema room by ID.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self._http.get_cinema_room(cinema_id)

    async def create(
        self, name: str, description: str = ""
    ) -> dict[str, Any]:
        """Create a cinema room.

        Args:
            name: Room name.
            description: Room description.
        """
        return await self._http.create_cinema_room(name, description)

    async def delete(self, cinema_id: str) -> dict[str, Any]:
        """Delete a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self._http.delete_cinema_room(cinema_id)

    async def update(
        self, cinema_id: str, name: str, description: str = ""
    ) -> dict[str, Any]:
        """Update a cinema room.

        Args:
            cinema_id: The cinema room ID.
            name: New name (required by the server).
            description: New description.
        """
        return await self._http.update_cinema_room(cinema_id, name, description)

    async def join(self, cinema_id: str) -> dict[str, Any]:
        """Join a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self._http.join_cinema(cinema_id)

    async def leave(self, cinema_id: str) -> dict[str, Any]:
        """Leave a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self._http.leave_cinema(cinema_id)

    async def report(self, cinema_id: str, reason: str) -> dict[str, Any]:
        """Report a cinema room.

        Args:
            cinema_id: The cinema room ID.
            reason: Report reason.
        """
        return await self._http.report_cinema(cinema_id, reason)

    async def get_admins(self, cinema_id: str) -> list[dict[str, Any]]:
        """Get admins of a cinema room.

        Args:
            cinema_id: The cinema room ID.
        """
        return await self._http.get_cinema_admins(cinema_id)

    async def add_admin(
        self, cinema_id: str, user_id: str
    ) -> dict[str, Any]:
        """Add an admin to a cinema room.

        Args:
            cinema_id: The cinema room ID.
            user_id: The user ID to make admin.
        """
        return await self._http.add_cinema_admin(cinema_id, user_id)

    async def remove_admin(
        self, cinema_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove an admin from a cinema room.

        Args:
            cinema_id: The cinema room ID.
            user_id: The admin user ID to remove.
        """
        return await self._http.remove_cinema_admin(cinema_id, user_id)
