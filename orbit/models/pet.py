from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Pet:
    """Represents a user pet.

    Fields inferred from the ``GET /pets/list`` endpoint.
    """

    id: str
    name: str
    type: str
    owner_id: str
    level: int
    happiness: int
    image_url: Optional[str]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Pet:
        """Create a Pet from raw API response data.

        Args:
            data: Dictionary from the ``/pets/list`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            type=data.get("type", ""),
            owner_id=data.get("owner_id", data.get("ownerId", "")),
            level=int(data.get("level", 1)),
            happiness=int(data.get("happiness", 0)),
            image_url=data.get("image_url") or data.get("imageUrl"),
        )

    def __repr__(self) -> str:
        return f"<Pet id={self.id!r} name={self.name!r} type={self.type!r}>"
