from __future__ import annotations

DEFAULT_BASE_URL = "https://api.redeorbit.com" 
DEV_BASE_URL = "https://orbit-server-test.hendrilmendes2015.workers.dev"

class Route:
    """Represents an API route with method, path, and resolved URL.

    Args:
        method: HTTP method (GET, POST, DELETE).
        path: URL path template with ``{param}`` placeholders.
        base_url: Base URL for the API server.
        **params: Values to interpolate into the path template.
    """

    def __init__(
        self, method: str, path: str, *, base_url: str = DEFAULT_BASE_URL, **params: str
    ) -> None:
        self.method = method
        self.path = path.format_map(params)
        self.url = base_url + "/v1" + self.path
