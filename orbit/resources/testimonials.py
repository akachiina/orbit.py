from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.testimonial import Testimonial


class TestimonialResource:
    """Resource for testimonial/recommendation operations.

    Accessed via ``client.testimonials``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def create(
        self, content: str, user_id: str
    ) -> dict[str, Any]:
        """Create a testimonial for a user.

        Args:
            content: Testimonial text.
            user_id: The target user's ID.
        """
        return await self._http.create_testimonial(content, user_id)

    async def delete(self, testimonial_id: str) -> dict[str, Any]:
        """Delete a testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self._http.delete_testimonial(testimonial_id)

    async def get_for_user(self, user_id: str) -> list[Testimonial]:
        """Get testimonials for a specific user.

        Args:
            user_id: The target user's ID.

        Returns:
            List of :class:`~orbit.models.testimonial.Testimonial` objects.
        """
        from ..models.testimonial import Testimonial
        data = await self._http.get_user_testimonials(user_id)
        return [Testimonial.from_data(t) for t in data]

    async def get_received(self) -> list[Testimonial]:
        """Get testimonials received by the current user.

        Returns:
            List of :class:`~orbit.models.testimonial.Testimonial` objects.
        """
        from ..models.testimonial import Testimonial
        data = await self._http.get_received_testimonials()
        return [Testimonial.from_data(t) for t in data]

    async def get_sent(self) -> list[Testimonial]:
        """Get testimonials sent by the current user.

        Returns:
            List of :class:`~orbit.models.testimonial.Testimonial` objects.
        """
        from ..models.testimonial import Testimonial
        data = await self._http.get_sent_testimonials()
        return [Testimonial.from_data(t) for t in data]

    async def get_pending(self) -> list[Testimonial]:
        """Get pending testimonials awaiting approval.

        Returns:
            List of :class:`~orbit.models.testimonial.Testimonial` objects.
        """
        from ..models.testimonial import Testimonial
        data = await self._http.get_pending_testimonials()
        return [Testimonial.from_data(t) for t in data]

    async def approve(self, testimonial_id: str) -> dict[str, Any]:
        """Approve a pending testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self._http.approve_testimonial(testimonial_id)

    async def reject(self, testimonial_id: str) -> dict[str, Any]:
        """Reject a pending testimonial.

        Args:
            testimonial_id: The testimonial ID.
        """
        return await self._http.reject_testimonial(testimonial_id)

    async def search_users(self, query: str) -> list[dict[str, Any]]:
        """Search for users to write a testimonial for.

        Args:
            query: The search query.
        """
        return await self._http.search_testimonial_users(query)
