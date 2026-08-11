from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.dimension import Dimension


class DimensionResource:
    """Resource for dimension (collaborative creative space) operations.

    Accessed via ``client.dimensions``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def list(self) -> list[Dimension]:
        """Get all dimensions.

        Returns:
            List of :class:`~orbit.models.dimension.Dimension` objects.
        """
        from ..models.dimension import Dimension
        data = await self._http.get_dimensions()
        return [Dimension.from_data(d) for d in data]

    async def create(self, **kwargs: Any) -> dict[str, Any]:
        """Create a new dimension."""
        return await self._http.create_dimension(**kwargs)

    async def report(
        self, dimension_id: str, reason: str
    ) -> dict[str, Any]:
        """Report a dimension.

        Args:
            dimension_id: The dimension ID.
            reason: Report reason.
        """
        return await self._http.report_dimension(dimension_id, reason)

    async def list_paginated(self, offset: int = 0) -> list[Dimension]:
        """Get dimensions with pagination.

        Args:
            offset: Number of items to skip.

        Returns:
            List of :class:`~orbit.models.dimension.Dimension` objects.
        """
        from ..models.dimension import Dimension
        data = await self._http.get_dimensions_paginated(offset)
        return [Dimension.from_data(d) for d in data]
