"""Utility helpers for timestamp parsing and media URL construction."""

from datetime import datetime, timezone


def parse_timestamp(timestamp: str | float | int) -> datetime:
    """Parse an Orbit timestamp to a datetime object.

    Orbit uses ISO 8601 strings or Unix timestamps (seconds or milliseconds).

    Args:
        timestamp: ISO 8601 string, Unix seconds, or Unix milliseconds.

    Returns:
        A timezone-aware datetime in UTC.

    Raises:
        ValueError: If the timestamp cannot be parsed.
    """
    if isinstance(timestamp, (int, float)):
        # If timestamp is in milliseconds, convert to seconds
        if timestamp > 1e12:
            timestamp = timestamp / 1000
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)

    if isinstance(timestamp, str):
        # ISO 8601 format
        clean = timestamp.replace("Z", "+00:00")
        try:
            return datetime.fromisoformat(clean)
        except ValueError:
            pass

        # Unix timestamp as string
        try:
            ts = float(timestamp)
            if ts > 1e12:
                ts = ts / 1000
            return datetime.fromtimestamp(ts, tz=timezone.utc)
        except ValueError:
            pass

    raise ValueError(f"Cannot parse timestamp: {timestamp!r}")


def format_timestamp(dt: datetime) -> str:
    """Format a datetime to ISO 8601 string.

    Args:
        dt: The datetime to format.

    Returns:
        ISO 8601 formatted string.
    """
    return dt.isoformat()


def get_media_url(media_id: str | None, *, cdn_base: str = "https://cdn.redeorbit.com") -> str | None:
    """Build a CDN URL for a media asset.

    If ``media_id`` is already a full URL, it is returned as-is.

    Args:
        media_id: The media identifier or full URL.
        cdn_base: CDN base URL (default: https://cdn.redeorbit.com).

    Returns:
        The full CDN URL, or None if media_id is None or empty.
    """
    if not media_id:
        return None
    # If it's already a full URL, return as-is
    if media_id.startswith("http"):
        return media_id
    return f"{cdn_base}/{media_id}"


def decode_jwt_payload(token: str) -> dict[str, Any]:
    """Decode a JWT payload without verifying the signature.

    The signature is not checked here; tokens must already have been
    validated by a trusted flow.

    Args:
        token: Compact JWT string (header.payload.signature).

    Returns:
        Decoded payload dictionary.

    Raises:
        ValueError: If the token is not a valid 3-part JWT.
    """
    import base64
    import json

    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format")

    payload_b64 = parts[1]
    padding = 4 - len(payload_b64) % 4
    if padding != 4:
        payload_b64 += "=" * padding

    return json.loads(base64.urlsafe_b64decode(payload_b64))
