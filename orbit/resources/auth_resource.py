from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class AuthResource:
    """Resource for authentication operations (logout, PIN, etc.).

    Accessed via ``client.auth``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def logout(self) -> dict[str, Any]:
        """Log out the current session."""
        return await self._http.logout()

    async def set_pin(self, pin: str) -> dict[str, Any]:
        """Set a PIN for the account.

        Args:
            pin: The PIN to set.
        """
        return await self._http.set_pin(pin)

    async def verify_pin(self, pin: str) -> dict[str, Any]:
        """Verify the account PIN.

        Args:
            pin: The PIN to verify.
        """
        return await self._http.verify_pin(pin)

    async def generate_custom_token(self) -> dict[str, Any]:
        """Generate a custom authentication token."""
        return await self._http.generate_custom_token()
