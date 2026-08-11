"""Users resource package -- granular sub-resources for user operations.

The main :class:`UserResource` aggregates all sub-resources as attributes,
providing a clean namespace for every user-related API endpoint.

Usage::

    # Profile operations
    me = await client.users.profile.get_me()
    user = await client.users.profile.get("uid")
    await client.users.profile.update(name="New Name")

    # Friends
    friends = await client.users.friends.get_friends()
    await client.users.friends.add_friend("uid")
    requests = await client.users.friends.get_requests()
    await client.users.friends.accept_request("uid")

    # Moderation
    await client.users.moderation.block("uid")
    blocked = await client.users.moderation.get_blocked()
    await client.users.moderation.report("uid", "spam")

    # Reputation
    await client.users.reputation.vote("uid", "cool")
    voters = await client.users.reputation.get_voters("fan")

    # Account lifecycle
    await client.users.account.deactivate_with_reason("busy")
    await client.users.account.reactivate()
    await client.users.account.export_data()

    # Profile customization
    await client.users.customization.upload_avatar("photo.jpg")
    await client.users.customization.set_frame("frame_01")
    await client.users.customization.equip_badge("badge_01")

    # Visits
    visitors = await client.users.visits.get_visitors()
    await client.users.visits.register("uid")
    await client.users.visits.clear()
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .profile import ProfileResource
from .friends import FriendsResource
from .moderation import ModerationResource
from .reputation import ReputationResource
from .account import AccountResource
from .customization import CustomizationResource
from .visits import VisitsResource

if TYPE_CHECKING:
    from ...http.client import HTTPClient


class UserResource:
    """Resource for all user/profile operations.

    Aggregates granular sub-resources as attributes:

    - ``profile`` -- fetching, searching, updating profiles
    - ``friends`` -- friend lists, requests, adding/removing
    - ``moderation`` -- blocking, unblocking, reporting
    - ``reputation`` -- voting, retrieving voters
    - ``account`` -- deactivation, deletion, reactivation, data export
    - ``customization`` -- avatar, cover, frames, badges, status, music
    - ``visits`` -- profile visit tracking

    Accessed via ``client.users``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self.profile = ProfileResource(http)
        self.friends = FriendsResource(http)
        self.moderation = ModerationResource(http)
        self.reputation = ReputationResource(http)
        self.account = AccountResource(http)
        self.customization = CustomizationResource(http)
        self.visits = VisitsResource(http)


__all__ = [
    "UserResource",
    "ProfileResource",
    "FriendsResource",
    "ModerationResource",
    "ReputationResource",
    "AccountResource",
    "CustomizationResource",
    "VisitsResource",
]
