"""Exception hierarchy for the Orbit API wrapper."""


class OrbitException(Exception):
    """Base exception for all Orbit API errors."""

    pass


class HTTPException(OrbitException):
    """Raised when the API returns a non-success HTTP status code.

    Attributes:
        status: The HTTP status code.
        message: The error message from the API.
    """

    def __init__(self, status: int, message: str = "") -> None:
        self.status = status
        self.message = message
        super().__init__(f"HTTP {status}: {message}")


class Unauthorized(HTTPException):
    """Raised on 401 - invalid or missing authentication token."""

    pass


class Forbidden(HTTPException):
    """Raised on 403 - insufficient permissions for the requested resource."""

    pass


class NotFound(HTTPException):
    """Raised on 404 - the requested resource was not found."""

    pass


class RateLimited(HTTPException):
    """Raised on 429 - rate limit exceeded after max retries."""

    pass


class AuthError(OrbitException):
    """Raised when Firebase or Google authentication fails.

    Attributes:
        code: Firebase error code (e.g. 'EMAIL_NOT_FOUND', 'INVALID_PASSWORD').
        message: Human-readable error description.
    """

    def __init__(self, code: str = "", message: str = "") -> None:
        self.code = code
        self.message = message
        super().__init__(f"Auth error ({code}): {message}" if code else message)
