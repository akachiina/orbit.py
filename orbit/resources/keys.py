from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class KeysResource:
    """Resource for E2E encryption key operations.

    Accessed via ``client.keys``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def get(self) -> dict[str, Any]:
        """Fetch E2E encryption keys."""
        return await self._http.get_keys()

    async def upload(
        self, public_key: str, encrypted_private_key: str, iv: str
    ) -> dict[str, Any]:
        """Upload an E2E key bundle.

        Args:
            public_key: Base64-encoded public key.
            encrypted_private_key: Private key encrypted client-side.
            iv: Initialization vector used for encryption.
        """
        return await self._http.upload_key(
            public_key, encrypted_private_key, iv
        )

    async def restore(self) -> dict[str, Any]:
        """Restore keys from server."""
        return await self._http.restore_keys()

    async def get_bulk(self, user_ids: list[str]) -> dict[str, Any]:
        """Fetch encryption keys for multiple users.

        Args:
            user_ids: List of user IDs.
        """
        return await self._http.get_bulk_keys(user_ids)

    async def upload_pair(
        self, public_key: str, encrypted_private_key: str, iv: str = ""
    ) -> dict[str, Any]:
        """Upload a pair of encryption keys.

        Args:
            public_key: Base64-encoded public key.
            encrypted_private_key: Private key encrypted client-side.
            iv: Initialization vector used for encryption.
        """
        return await self._http.upload_key_pair(
            public_key, encrypted_private_key, iv
        )
