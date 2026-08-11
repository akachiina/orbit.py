from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class StoreItem:
    """Represents an item in the store.

    Fields inferred from the ``GET /store/items`` endpoint.
    """

    id: str
    name: str
    description: Optional[str]
    price: int
    category: Optional[str]
    image_url: Optional[str]
    type: str
    is_limited: bool

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> StoreItem:
        """Create a StoreItem from raw API response data.

        Args:
            data: Dictionary from the ``/store/items`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            description=data.get("description"),
            price=int(data.get("price", 0)),
            category=data.get("category"),
            image_url=data.get("image_url") or data.get("imageUrl"),
            type=data.get("type", ""),
            is_limited=bool(data.get("is_limited", False)),
        )

    def __repr__(self) -> str:
        return f"<StoreItem id={self.id!r} name={self.name!r}>"
