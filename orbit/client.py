from __future__ import annotations

import json
import base64
import logging
import webbrowser
from typing import Any, Optional
from urllib.parse import urlencode, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler

import aiohttp
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .events import EventDispatcher
from .http import HTTPClient
from .http.route import DEFAULT_BASE_URL
from .ws import WebSocketClient
from .errors import AuthError
from .models.user import User
from .resources import (
    NotificationResource,
    PostResource,
    UserResource,
    ChatResource,
    SearchResource,
    CommunityResource,
    ShortsResource,
    MediaResource,
    StatusResource,
    StoreResource,
    TestimonialResource,
    CinemaResource,
    PetResource,
    GameResource,
    DimensionResource,
    AdminResource,
    CallsResource,
    MatchResource,
    KeysResource,
    SessionsResource,
    ConfigResource,
    AuthResource,
)

logger = logging.getLogger("orbit")

# Google Web Client ID from Firebase (extracted from APK)
GOOGLE_WEB_CLIENT_ID = "851902004339-eutb3qjna953mb1jo6jm4dtrfeqv6k0v.apps.googleusercontent.com"
GOOGLE_REDIRECT_URI = "http://localhost:8765/callback"
GOOGLE_SCOPES = "openid email profile"


def generate_keypair() -> tuple[Ed25519PrivateKey, str]:
    """Generate an Ed25519 keypair for Orbit authentication.

    Returns:
        Tuple of (private_key, public_key_base64). The public key
        is base64-encoded and ready to send to the Orbit API.
    """
    private_key = Ed25519PrivateKey.generate()
    public_key_bytes = private_key.public_key().public_bytes_raw()
    public_key_b64 = base64.b64encode(public_key_bytes).decode()
    return private_key, public_key_b64


def private_key_to_bytes(key: Ed25519PrivateKey) -> bytes:
    """Serialize a private key to raw bytes (32 bytes) for saving to disk.

    Args:
        key: The Ed25519 private key.

    Returns:
        32-byte raw key data.
    """
    return key.private_bytes_raw()


def private_key_from_bytes(data: bytes) -> Ed25519PrivateKey:
    """Load a private key from raw bytes.

    Args:
        data: 32-byte raw key data from :func:`private_key_to_bytes`.

    Returns:
        The reconstructed Ed25519 private key.
    """
    return Ed25519PrivateKey.from_private_bytes(data)


def _parse_firebase_token(token: str) -> dict[str, Any]:
    """Decode a Firebase/Google ID token (JWT) and return the payload.

    This only decodes the payload, it does not verify the signature.
    The token should have been obtained through a trusted Firebase
    auth flow (sign-in/sign-up) which validates it server-side.

    Args:
        token: A compact JWT string (header.payload.signature).

    Returns:
        Decoded payload dictionary.

    Raises:
        ValueError: If the token is not a valid 3-part JWT.
    """
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format")

    payload_b64 = parts[1]
    padding = 4 - len(payload_b64) % 4
    if padding != 4:
        payload_b64 += "=" * padding

    payload_bytes = base64.urlsafe_b64decode(payload_b64)
    return json.loads(payload_bytes)


class Client(EventDispatcher):
    """Main client for the Orbit API wrapper.

    Inherits from :class:`~orbit.events.EventDispatcher` to provide
    the event decorator system. All events (lifecycle, WebSocket, and
    custom) are dispatched through this single object.

    Provides async context manager support and resource-based access
    to all API endpoints.

    Usage::

        client = Client()

        @client.event
        async def on_ready():
            print("Connected!")

        @client.event
        async def on_message(message):
            print(f"New message: {message}")

        @client.listen
        async def on_notification(notification):
            print(f"Notification: {notification}")

        async with client:
            await client.login(token)
            await client.start()  # connects WebSocket, dispatches events

    Using the production server::

        from orbit import Client
        from orbit.http.route import DEV_BASE_URL

        client = Client(base_url=DEV_BASE_URL)

    Args:
        private_key: Ed25519 private key. Auto-generated if not provided.
        base_url: API server URL. Defaults to the test server.
            Use :data:`orbit.http.route.DEV_BASE_URL` for production.
    """

    def __init__(
        self,
        private_key: Optional[Ed25519PrivateKey] = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        super().__init__()
        if private_key is None:
            private_key, _ = generate_keypair()
        self._http = HTTPClient(private_key, base_url=base_url)
        self._private_key = private_key
        self._public_key_b64 = base64.b64encode(
            private_key.public_key().public_bytes_raw()
        ).decode()
        self._me = None
        self.token: str | None = None
        self._ws: Optional[WebSocketClient] = None
        self._running = False

        # Resources
        self.notifications = NotificationResource(self._http)
        self.posts = PostResource(self._http)
        self.users = UserResource(self._http)
        self.chat = ChatResource(self._http)
        self.search = SearchResource(self._http)
        self.communities = CommunityResource(self._http)
        self.shorts = ShortsResource(self._http)
        self.media = MediaResource(self._http)
        self.status = StatusResource(self._http)
        self.store = StoreResource(self._http)
        self.testimonials = TestimonialResource(self._http)
        self.cinema = CinemaResource(self._http)
        self.pets = PetResource(self._http)
        self.games = GameResource(self._http)
        self.dimensions = DimensionResource(self._http)
        self.admin = AdminResource(self._http)
        self.calls = CallsResource(self._http)
        self.match = MatchResource(self._http)
        self.keys = KeysResource(self._http)
        self.sessions = SessionsResource(self._http)
        self.config = ConfigResource(self._http)
        self.auth = AuthResource(self._http)

    @classmethod
    def from_private_key_bytes(cls, data: bytes, *, base_url: str = DEFAULT_BASE_URL) -> Client:
        """Load a client from raw private key bytes (32 bytes).

        Args:
            data: 32-byte raw Ed25519 private key data.
            base_url: API server URL.
        """
        return cls(private_key_from_bytes(data), base_url=base_url)

    # --- Auth ---

    class _OAuthCallbackHandler(BaseHTTPRequestHandler):
        """Minimal HTTP handler to capture the Google OAuth callback."""

        auth_code: str | None = None

        def do_GET(self) -> None:
            if "/callback" in self.path:
                query = parse_qs(self.path.split("?", 1)[1] if "?" in self.path else "")
                if "code" in query:
                    Client._OAuthCallbackHandler.auth_code = query["code"][0]
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html")
                    self.end_headers()
                    self.wfile.write(b"<h1>Login successful!</h1><p>You can close this tab.</p>")
                else:
                    error = query.get("error", ["unknown"])[0]
                    self.send_response(400)
                    self.send_header("Content-Type", "text/html")
                    self.end_headers()
                    self.wfile.write(f"<h1>Error: {error}</h1>".encode())
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format: str, *args: Any) -> None:
            pass

    async def login(self, orbit_token: str) -> User:
        """Login using an existing Orbit JWT token.

        Sets the token, fetches the current user profile, and
        dispatches the ``on_login`` event.

        Args:
            orbit_token: A valid Orbit JWT token.

        Returns:
            The logged-in :class:`~orbit.models.user.User`.
        """
        self._http._token = orbit_token
        self.token = orbit_token
        data = await self._http.get_me()
        self._me = User.from_data(data)
        await self.dispatch("on_login", self._me)
        return self._me

    async def login_email(self, email: str, password: str) -> User:
        """Login using Firebase email/password authentication.

        Authenticates through Firebase's REST API using email/password
        credentials, then exchanges the resulting Firebase ID token for
        an Orbit JWT. No browser interaction required.

        This method does not work yet. Orbit's Firebase blocks all REST
        API key requests, with or without X-Android-Package/X-Android-Cert
        headers. The returned error is API_KEY_ANDROID_APP_BLOCKED.
        There is no way to work around this from the client side.

        Args:
            email: Firebase account email address.
            password: Firebase account password.

        Returns:
            The logged-in :class:`~orbit.models.user.User`.

        Raises:
            AuthError: If email/password authentication fails.
        """
        from .auth import firebase_sign_in_email

        result = await firebase_sign_in_email(email, password)
        return await self.login_with_firebase(
            result["idToken"],
            uid=result["localId"],
            name=result.get("displayName", email.split("@")[0]),
            email=result.get("email", email),
            photo_url=result.get("profilePicture", ""),
            provider="password",
        )

    async def register_email(
        self, email: str, password: str, name: str
    ) -> User:
        """Register a new account using email/password via Firebase Auth.

        Creates a Firebase account, registers on the Orbit backend,
        and returns a logged-in user.

        Args:
            email: Email for the new account.
            password: Password for the new account (min 6 chars).
            name: Display name.

        Returns:
            The logged-in :class:`~orbit.models.user.User`.

        Raises:
            AuthError: If registration fails (email in use, weak password, etc.).
        """
        from .auth import firebase_sign_up

        result = await firebase_sign_up(email, password, name)
        return await self.login_with_firebase(
            result["idToken"],
            uid=result["localId"],
            name=result.get("displayName", name),
            email=result.get("email", email),
            photo_url=result.get("profilePicture", ""),
            provider="password",
        )

    async def login_google(self) -> User:
        """Login via Google OAuth in the browser.

        Opens the default browser for Google authorization, then waits
        for the OAuth callback on localhost:8765.

        This method does not work yet. Orbit does not have a web version
        available, and the redirect URI (http://localhost:8765/callback) is
        a template placeholder not registered in the Google Cloud Console
        for this Client ID, which causes an error.

        Returns:
            The logged-in :class:`~orbit.models.user.User`.

        Raises:
            AuthError: If authentication fails or times out.
            NotImplementedError: Always. Google OAuth is not yet supported.
        """
        raise NotImplementedError(
            "Google OAuth login is not supported. The redirect URI is not "
            "registered in the Google Cloud Console for this Client ID."
        )
        params = {
            "client_id": GOOGLE_WEB_CLIENT_ID,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": GOOGLE_SCOPES,
            "access_type": "offline",
            "prompt": "consent",
        }
        auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params)
        logger.info("Opening browser for Google login...")
        webbrowser.open(auth_url)

        Client._OAuthCallbackHandler.auth_code = None
        server = HTTPServer(("localhost", 8765), Client._OAuthCallbackHandler)
        server.timeout = 120

        logger.info("Waiting for Google authorization...")
        while Client._OAuthCallbackHandler.auth_code is None:
            server.handle_request()

        auth_code = Client._OAuthCallbackHandler.auth_code
        server.server_close()

        if not auth_code:
            raise AuthError(code="GOOGLE_AUTH", message="Failed to get authorization code from Google")

        token_data = await self._exchange_code(auth_code)
        id_token = token_data.get("id_token", "")
        claims = _parse_firebase_token(id_token)

        return await self.login_with_firebase(
            id_token,
            uid=claims.get("sub", ""),
            name=claims.get("name", ""),
            email=claims.get("email", ""),
            photo_url=claims.get("picture", ""),
            provider="google.com",
        )

    async def login_with_firebase(
        self,
        firebase_token: str,
        *,
        uid: str,
        name: str,
        email: str,
        photo_url: str = "",
        provider: str = "google.com",
        birthdate: str | None = None,
    ) -> User:
        """Register/authenticate using a Firebase ID token.

        This performs the full registration + token exchange flow:
        1. Register the public key via ``/auth/register``
        2. Exchange for an Orbit JWT via ``/auth/token``
        3. Fetch the user profile

        Args:
            firebase_token: Firebase ID token from Google OAuth.
            uid: User's Firebase UID.
            name: Display name.
            email: User email.
            photo_url: Profile photo URL.
            provider: Auth provider (default 'google.com').
            birthdate: Optional birthdate string.

        Returns:
            The logged-in :class:`~orbit.models.user.User`.
        """
        await self._http.register(
            firebase_token,
            uid=uid,
            name=name,
            email=email,
            photo_url=photo_url,
            provider=provider,
            public_key_b64=self._public_key_b64,
            birthdate=birthdate,
        )

        token = await self._http.fetch_token(firebase_token, self._public_key_b64)
        self._http._token = token
        self.token = token

        data = await self._http.get_me()
        self._me = User.from_data(data)
        await self.dispatch("on_login", self._me)
        return self._me

    async def _exchange_code(self, code: str) -> dict[str, Any]:
        """Exchange an authorization code for Google tokens.

        Args:
            code: The OAuth authorization code.

        Returns:
            Token data including id_token and access_token.

        Raises:
            AuthError: If the exchange fails.
        """
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": GOOGLE_WEB_CLIENT_ID,
                    "client_secret": "",
                    "redirect_uri": GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
            ) as resp:
                if resp.status != 200:
                    error = await resp.text()
                    raise AuthError(code="TOKEN_EXCHANGE", message=f"Token exchange failed: {error}")
                return await resp.json()

    @property
    def user(self) -> Optional[User]:
        """Currently logged-in user, or None if not authenticated."""
        return self._me

    # --- WebSocket ---

    def _build_ws_url(self, url: str | None = None) -> str:
        """Build the WebSocket URL from the base URL.

        Args:
            url: Optional explicit WebSocket URL override.

        Returns:
            The WebSocket URL string.
        """
        if url is not None:
            return url

        base = self._http._base_url
        if base.startswith("https://"):
            return "wss://" + base[8:] + "/ws"
        elif base.startswith("http://"):
            return "ws://" + base[7:] + "/ws"
        else:
            return f"wss://{base}/ws"

    def _get_or_create_ws(
        self,
        *,
        url: str | None = None,
        reconnect: bool = True,
        reconnect_delay: float = 5.0,
    ) -> WebSocketClient:
        """Get the internal WebSocket client, creating it if needed.

        Registers event handlers that bridge WebSocket events to the
        Client's event dispatcher.

        Args:
            url: WebSocket URL override.
            reconnect: Whether to auto-reconnect.
            reconnect_delay: Seconds between reconnect attempts.

        Returns:
            The internal :class:`~orbit.ws.WebSocketClient` instance.
        """
        if self._ws is not None:
            return self._ws

        if not self.token:
            raise RuntimeError("Must be logged in before connecting to WebSocket")

        ws_url = self._build_ws_url(url)
        self._ws = WebSocketClient(
            ws_url,
            self.token,
            reconnect=reconnect,
            reconnect_delay=reconnect_delay,
        )

        # Bridge WebSocket events → Client event dispatcher
        self._ws.on("message", lambda data: self.dispatch("on_message", data))
        self._ws.on("notification", lambda data: self.dispatch("on_notification", data))
        self._ws.on("typing", lambda data: self.dispatch("on_typing", data))
        self._ws.on("presence", lambda data: self.dispatch("on_presence", data))
        self._ws.on("connect", lambda _: self.dispatch("on_ready"))
        self._ws.on("disconnect", lambda _: self.dispatch("on_close"))
        self._ws.on("error", lambda data: self.dispatch("on_error", data))

        return self._ws

    async def start(
        self,
        *,
        url: str | None = None,
        reconnect: bool = True,
        reconnect_delay: float = 5.0,
    ) -> None:
        """Connect the WebSocket and start dispatching events.

        This creates the internal WebSocket, connects it, and
        dispatches the ``on_ready`` event when connected. The
        method runs until the connection is closed.

        Must be called after :meth:`login`.

        Example::

            client = Client()

            @client.event
            async def on_ready():
                print("Connected!")

            async with client:
                await client.login(token)
                await client.start()

        Args:
            url: WebSocket URL override.
            reconnect: Whether to auto-reconnect on disconnect.
            reconnect_delay: Seconds between reconnect attempts.
        """
        ws = self._get_or_create_ws(
            url=url,
            reconnect=reconnect,
            reconnect_delay=reconnect_delay,
        )
        self._running = True
        await ws.connect()

    async def stop(self) -> None:
        """Stop the WebSocket connection and clean up."""
        self._running = False
        if self._ws is not None:
            await self._ws.close()
            self._ws = None

    async def close(self) -> None:
        """Close the WebSocket and HTTP session."""
        await self.stop()
        await self._http.close()

    # --- Context manager ---

    async def __aenter__(self) -> Client:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
