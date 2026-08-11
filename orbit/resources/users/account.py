"""Account resource -- deactivation, deletion, reactivation, and data export."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ...http.client import HTTPClient


class AccountResource:
    """Resource for account lifecycle operations.

    Accessed via ``client.users.account``.

    Handles account deactivation (with reason), deletion (with reason),
    simple deactivation, reactivation, permanent deletion, and LGPD/GDPR
    data export requests.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def deactivate_with_reason(self, reason: str) -> dict[str, Any]:
        """Deactivate the account temporarily, providing a reason.

        Submits a ``"deactivation"`` closure reason to the server.

        Args:
            reason: Reason for deactivation.

        Returns:
            API response payload.
        """
        return await self._http.closure_reason("deactivation", reason)

    async def delete_with_reason(self, reason: str) -> dict[str, Any]:
        """Permanently delete the account, providing a reason.

        Submits a ``"deletion"`` closure reason to the server.

        Args:
            reason: Reason for deletion.

        Returns:
            API response payload.
        """
        return await self._http.closure_reason("deletion", reason)

    async def deactivate(self) -> dict[str, Any]:
        """Deactivate the current account (simple variant, no reason).

        Returns:
            API response payload.
        """
        return await self._http.deactivate_account()

    async def reactivate(self) -> dict[str, Any]:
        """Reactivate a previously deactivated account.

        Returns:
            API response payload.
        """
        return await self._http.reactivate_account()

    async def delete_me(self) -> dict[str, Any]:
        """Permanently delete the current account (no reason required).

        Returns:
            API response payload.
        """
        return await self._http.delete_me()

    async def export_data(self) -> dict[str, Any]:
        """Request a data export (LGPD/GDPR compliance).

        Returns:
            API response payload.
        """
        return await self._http.export_data()
