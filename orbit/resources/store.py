from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.store import StoreItem


class StoreResource:
    """Resource for store/shop operations.

    Accessed via ``client.store``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get_items(self) -> list[StoreItem]:
        """Get all store items.

        Returns:
            List of :class:`~orbit.models.store.StoreItem` objects.
        """
        from ..models.store import StoreItem
        data = await self._http.get_store_items()
        return [StoreItem.from_data(i) for i in data]

    async def get_categories(self) -> list[dict[str, Any]]:
        """Get store categories."""
        return await self._http.get_store_categories()

    async def get_inventory(self) -> list[StoreItem]:
        """Get the user's inventory.

        Returns:
            List of :class:`~orbit.models.store.StoreItem` objects.
        """
        from ..models.store import StoreItem
        data = await self._http.get_store_inventory()
        return [StoreItem.from_data(i) for i in data]

    async def buy(self, item_id: str) -> dict[str, Any]:
        """Buy a store item.

        Args:
            item_id: The item ID to buy.
        """
        return await self._http.buy_store_item(item_id)

    async def gift(self, item_id: str, user_id: str) -> dict[str, Any]:
        """Gift a store item to a user.

        Args:
            item_id: The item ID to gift.
            user_id: The recipient's user ID.
        """
        return await self._http.gift_store_item(item_id, user_id)

    async def buy_collection(self, collection_id: str) -> dict[str, Any]:
        """Buy a store collection.

        Args:
            collection_id: The collection ID.
        """
        return await self._http.buy_collection(collection_id)

    async def buy_comets(self) -> dict[str, Any]:
        """Initiate purchase of in-app currency (comets)."""
        return await self._http.buy_comets()

    async def gift_iap(self, item_id: str, user_id: str) -> dict[str, Any]:
        """Gift an item via in-app purchase.

        Args:
            item_id: The item ID.
            user_id: The recipient's user ID.
        """
        return await self._http.gift_iap(item_id, user_id)
