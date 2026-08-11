from __future__ import annotations

from typing import TYPE_CHECKING, Any, Union

if TYPE_CHECKING:
    from ..http.client import HTTPClient

from ..enums import UploadType


class MediaResource:
    """Resource for media upload operations.

    Accessed via ``client.media``.

    A single :meth:`upload` call maps to the matching ``/upload/{type}``
    endpoint via :class:`~orbit.enums.UploadType`.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    async def upload(
        self,
        file_path: str,
        media_type: Union[UploadType, str] = UploadType.IMAGE,
    ) -> dict[str, Any]:
        """Upload a media file to the matching ``/upload/{type}`` endpoint.

        Args:
            file_path: Path to the file on disk.
            media_type: Upload type (image, video, audio, short, frame,
                document, community-image, cinema-cover, wiki-image).

        Returns:
            API response payload (contains ``publicUrl`` on success).
        """
        mt = media_type.value if isinstance(media_type, UploadType) else media_type
        return await self._http.upload_file(file_path, mt)
