from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..http.client import HTTPClient
    from ..models.pet import Pet


class PetResource:
    """Resource for pet operations.

    Accessed via ``client.pets``.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def list(self) -> list[Pet]:
        """Get the user's pets.

        Returns:
            List of :class:`~orbit.models.pet.Pet` objects.
        """
        from ..models.pet import Pet
        data = await self._http.get_pets()
        return [Pet.from_data(p) for p in data]

    async def get(self, pet_id: str) -> Pet:
        """Get a pet by ID.

        Args:
            pet_id: The pet ID.

        Returns:
            A :class:`~orbit.models.pet.Pet` object.
        """
        from ..models.pet import Pet
        data = await self._http.get_pet(pet_id)
        return Pet.from_data(data)

    async def create(self, name: str, species: str) -> dict[str, Any]:
        """Create a new pet.

        Args:
            name: Pet name.
            species: One of terrinha, luninha, martinho, jupito,
                saturnito or solzinho.
        """
        return await self._http.create_pet(name, species)

    async def delete(self, pet_id: str) -> dict[str, Any]:
        """Delete a pet.

        Args:
            pet_id: The pet ID.
        """
        return await self._http.delete_pet(pet_id)

    async def update(self, pet_id: str, name: str) -> dict[str, Any]:
        """Update a pet's name.

        Args:
            pet_id: The pet ID.
            name: New name.
        """
        return await self._http.update_pet(pet_id, name)

    async def interact(self, pet_id: str, action: str) -> dict[str, Any]:
        """Interact with a pet.

        Args:
            pet_id: The pet ID.
            action: Interaction action.
        """
        return await self._http.interact_pet(pet_id, action)

    async def buy_accessory(
        self, pet_id: str, accessory_id: str
    ) -> dict[str, Any]:
        """Buy an accessory for a pet.

        Args:
            pet_id: The pet ID.
            accessory_id: The accessory item ID.
        """
        return await self._http.buy_pet_accessory(pet_id, accessory_id)

    async def invite(self, pet_id: str, user_id: str) -> dict[str, Any]:
        """Invite a user to care for a pet.

        Args:
            pet_id: The pet ID.
            user_id: The user ID to invite.
        """
        return await self._http.invite_pet_caregiver(pet_id, user_id)

    async def get_invites(self) -> list[dict[str, Any]]:
        """Get pending pet care invitations."""
        return await self._http.get_pet_invites()

    async def respond_invite(
        self, invite_id: str, accept: bool
    ) -> dict[str, Any]:
        """Respond to a pet care invitation.

        Args:
            invite_id: The invitation ID.
            accept: Whether to accept.
        """
        return await self._http.respond_pet_invite(invite_id, accept)

    async def remove_caregiver(
        self, pet_id: str, user_id: str
    ) -> dict[str, Any]:
        """Remove a caregiver from a pet.

        Args:
            pet_id: The pet ID.
            user_id: The caregiver user ID.
        """
        return await self._http.remove_pet_caregiver(pet_id, user_id)
