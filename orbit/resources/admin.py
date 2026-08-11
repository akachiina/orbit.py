from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient


class AdminResource:
    """Resource for admin operations.

    Accessed via ``client.admin``. All endpoints require admin permissions.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    # --- Dashboard ---

    async def get_config(self) -> dict[str, Any]:
        """Get app config (admin view)."""
        return await self._http.admin_get_config()

    async def get_dashboard_stats(self) -> dict[str, Any]:
        """Get dashboard statistics."""
        return await self._http.admin_get_dashboard_stats()

    async def get_recent_activity(self) -> list[dict[str, Any]]:
        """Get recent activity."""
        return await self._http.admin_get_recent_activity()

    async def get_audit_logs(self) -> list[dict[str, Any]]:
        """Get audit logs."""
        return await self._http.admin_get_audit_logs()

    # --- Admins & Roles ---

    async def list_admins(self) -> list[dict[str, Any]]:
        """List administrators."""
        return await self._http.admin_list_admins()

    async def list_roles(self) -> list[dict[str, Any]]:
        """List available roles."""
        return await self._http.admin_list_roles()

    async def set_role(self, user_id: str, role: str) -> dict[str, Any]:
        """Set a user's role.

        Args:
            user_id: The user ID.
            role: The role to assign.
        """
        return await self._http.admin_set_role(user_id, role)

    # --- Users ---

    async def list_users(self, page: int = 1) -> dict[str, Any]:
        """List users (paginated).

        Args:
            page: Page number.
        """
        return await self._http.admin_list_users(page)

    async def search_users(self, query: str) -> list[dict[str, Any]]:
        """Search users (admin).

        Args:
            query: Search query.
        """
        return await self._http.admin_search_users(query)

    async def get_user(self, user_id: str) -> dict[str, Any]:
        """Get user details (admin).

        Args:
            user_id: The user ID.
        """
        return await self._http.admin_get_user(user_id)

    async def update_user(
        self, user_id: str, **fields: Any
    ) -> dict[str, Any]:
        """Update a user (admin).

        Args:
            user_id: The user ID.
            **fields: Fields to update.
        """
        return await self._http.admin_update_user(user_id, fields)

    async def delete_user(self, user_id: str) -> dict[str, Any]:
        """Delete a user (admin).

        Args:
            user_id: The user ID.
        """
        return await self._http.admin_delete_user(user_id)

    async def adjust_balance(
        self, user_id: str, amount: int
    ) -> dict[str, Any]:
        """Adjust a user's comet balance.

        Args:
            user_id: The user ID.
            amount: Amount to add (positive) or subtract (negative).
        """
        return await self._http.admin_adjust_balance(user_id, amount)

    async def give_item(self, user_id: str, item_id: str) -> dict[str, Any]:
        """Give an item to a user.

        Args:
            user_id: The user ID.
            item_id: The store item ID.
        """
        return await self._http.admin_give_item(user_id, item_id)

    async def remove_item(self, user_id: str, item_id: str) -> dict[str, Any]:
        """Remove an item from a user.

        Args:
            user_id: The user ID.
            item_id: The store item ID.
        """
        return await self._http.admin_remove_item(user_id, item_id)

    # --- Reports ---

    async def list_reports(self, status: str = "pending") -> list[dict[str, Any]]:
        """List reports.

        Args:
            status: Filter by status (pending, resolved, etc.).
        """
        return await self._http.admin_list_reports(status)

    async def get_report_content(self, report_id: str) -> dict[str, Any]:
        """Get reported content details.

        Args:
            report_id: The report ID.
        """
        return await self._http.admin_get_report_content(report_id)

    async def action_report(
        self, report_id: str, action: str
    ) -> dict[str, Any]:
        """Take action on a report.

        Args:
            report_id: The report ID.
            action: Action to take (e.g. 'warn', 'ban', 'dismiss').
        """
        return await self._http.admin_action_report(report_id, action)

    async def update_report_status(
        self, report_id: str, status: str
    ) -> dict[str, Any]:
        """Update a report's status.

        Args:
            report_id: The report ID.
            status: New status.
        """
        return await self._http.admin_update_report_status(report_id, status)

    async def analyze_report_ai(self, report_id: str) -> dict[str, Any]:
        """Run AI analysis on reported content.

        Args:
            report_id: The report ID.
        """
        return await self._http.admin_analyze_report_ai(report_id)

    # --- Moderation ---

    async def get_moderation_keywords(self) -> list[dict[str, Any]]:
        """Get moderation keywords."""
        return await self._http.admin_get_moderation_keywords()

    # --- Bugs ---

    async def list_bugs(self) -> list[dict[str, Any]]:
        """List reported bugs."""
        return await self._http.admin_list_bugs()

    async def resolve_bug(self, bug_id: str) -> dict[str, Any]:
        """Resolve a bug report.

        Args:
            bug_id: The bug ID.
        """
        return await self._http.admin_resolve_bug(bug_id)

    # --- Closure Reasons ---

    async def list_closure_reasons(self, page: int = 1) -> dict[str, Any]:
        """List account closure reasons.

        Args:
            page: Page number.
        """
        return await self._http.admin_list_closure_reasons(page)

    # --- Stats ---

    async def get_ban_stats(self) -> dict[str, Any]:
        """Get ban statistics."""
        return await self._http.admin_get_ban_stats()

    async def get_interaction_stats(self, days: int = 30) -> dict[str, Any]:
        """Get interaction statistics.

        Args:
            days: Number of days to look back.
        """
        return await self._http.admin_get_interaction_stats(days)

    async def get_weekly_signups(self) -> dict[str, Any]:
        """Get weekly signup statistics."""
        return await self._http.admin_get_weekly_signups()

    # --- Subscriptions ---

    async def list_subscriptions(self, page: int = 1) -> dict[str, Any]:
        """List subscriptions.

        Args:
            page: Page number.
        """
        return await self._http.admin_list_subscriptions(page)

    # --- Announcements ---

    async def list_announcements(self) -> list[dict[str, Any]]:
        """List announcements (admin)."""
        return await self._http.admin_list_announcements()

    async def create_announcement(self, **kwargs: Any) -> dict[str, Any]:
        """Create or update an announcement."""
        return await self._http.admin_create_announcement(**kwargs)

    # --- Redeem ---

    async def get_redeem_info(self) -> dict[str, Any]:
        """Get redeem info."""
        return await self._http.admin_get_redeem_info()

    async def process_redeem(self, **kwargs: Any) -> dict[str, Any]:
        """Process a redemption."""
        return await self._http.admin_process_redeem(**kwargs)

    # --- Warnings ---

    async def issue_warning(
        self, user_id: str, reason: str
    ) -> dict[str, Any]:
        """Issue a warning to a user.

        Args:
            user_id: The user ID.
            reason: Warning reason.
        """
        return await self._http.admin_issue_warning(user_id, reason)

    # --- Sessions ---

    async def revoke_session(self, session_id: str) -> dict[str, Any]:
        """Revoke a session (admin).

        Args:
            session_id: The session ID.
        """
        return await self._http.admin_revoke_session(session_id)

    async def revoke_user_sessions(self, user_id: str) -> dict[str, Any]:
        """Revoke all sessions of a user.

        Args:
            user_id: The user ID.
        """
        return await self._http.admin_revoke_user_sessions(user_id)

    # --- Store ---

    async def create_store_item(self, **kwargs: Any) -> dict[str, Any]:
        """Create a store item."""
        return await self._http.admin_create_store_item(**kwargs)

    async def update_store_item(
        self, item_id: str, **fields: Any
    ) -> dict[str, Any]:
        """Update a store item.

        Args:
            item_id: The item ID.
            **fields: Fields to update.
        """
        return await self._http.admin_update_store_item(item_id, fields)

    async def delete_store_item(self, item_id: str) -> dict[str, Any]:
        """Delete a store item.

        Args:
            item_id: The item ID.
        """
        return await self._http.admin_delete_store_item(item_id)

    async def set_global_discount(self, percentage: int) -> dict[str, Any]:
        """Set a global discount percentage.

        Args:
            percentage: Discount percentage (0-100).
        """
        return await self._http.admin_set_global_discount(percentage)
