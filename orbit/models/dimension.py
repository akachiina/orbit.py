from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Any


@dataclass
class Dimension:
    """Represents a dimension (collaborative creative space).

    Fields inferred from the ``GET /dimensions/`` endpoint.
    """

    id: str
    name: str
    description: Optional[str]
    owner_id: str
    member_count: int
    created_at: str

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> Dimension:
        """Create a Dimension from raw API response data.

        Args:
            data: Dictionary from the ``/dimensions/`` endpoint.
        """
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            description=data.get("description"),
            owner_id=data.get("owner_id", data.get("ownerId", "")),
            member_count=int(data.get("member_count", 0)),
            created_at=data.get("created_at", ""),
        )

    def __repr__(self) -> str:
        return f"<Dimension id={self.id!r} name={self.name!r}>"
