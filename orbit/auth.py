"""Firebase Authentication helpers for obtaining Firebase ID tokens.

Provides email/password sign-in, email/password sign-up, and a local
Google Sign-In flow using a minimal HTTP server + Firebase JS SDK popup.

All functions return a dict with at least ``idToken`` and ``localId``
(keys from the Firebase REST API), ready to be passed to
:meth:`Client.login_with_firebase`.
"""

from __future__ import annotations

import asyncio
import json
import logging
import threading
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Any

import aiohttp

from .errors import AuthError

logger = logging.getLogger("orbit.auth")

# ── Firebase config (extracted from APK google-services.json) ──────────────

FIREBASE_API_KEY = "AIzaSyC00Wc5yE7jXLZX9Yi65f-TO-IAdBXKLoo"
FIREBASE_PROJECT_ID = "social-2a172"
FIREBASE_AUTH_DOMAIN = "social-2a172.firebaseapp.com"

_FIREBASE_REST = "https://identitytoolkit.googleapis.com/v1"

# ── Firebase REST API: email / password ────────────────────────────────────


async def firebase_sign_in_email(email: str, password: str) -> dict[str, Any]:
    """Sign in with email and password via the Firebase REST API.

    Args:
        email: Firebase account email.
        password: Firebase account password.

    Returns:
        Dict with ``idToken``, ``localId``, ``email``, ``displayName``,
        ``refreshToken``, etc.

    Raises:
        AuthError: If authentication fails (wrong password, user not found, etc.).
    """
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{_FIREBASE_REST}/accounts:signInWithPassword",
            params={"key": FIREBASE_API_KEY},
            json={
                "email": email,
                "password": password,
                "returnSecureToken": True,
            },
        ) as resp:
            data = await resp.json()
            if resp.status != 200:
                error = data.get("error", {})
                raise AuthError(
                    code=error.get("message", "UNKNOWN"),
                    message=_friendly_error(error.get("message", "Login failed")),
                )
            return data


async def firebase_sign_up(
    email: str, password: str, name: str
) -> dict[str, Any]:
    """Create a new Firebase account with email/password.

    After creating the account, sets the display name via
    ``accounts:update``.

    Args:
        email: Email for the new account.
        password: Password for the new account.
        name: Display name to set on the account.

    Returns:
        Dict with ``idToken``, ``localId``, ``email``, etc.

    Raises:
        AuthError: If registration fails (email already in use, weak password, etc.).
    """
    async with aiohttp.ClientSession() as session:
        # 1. Create account
        async with session.post(
            f"{_FIREBASE_REST}/accounts:signUp",
            params={"key": FIREBASE_API_KEY},
            json={
                "email": email,
                "password": password,
                "returnSecureToken": True,
            },
        ) as resp:
            data = await resp.json()
            if resp.status != 200:
                error = data.get("error", {})
                raise AuthError(
                    code=error.get("message", "UNKNOWN"),
                    message=_friendly_error(error.get("message", "Registration failed")),
                )

        id_token = data["idToken"]

        # 2. Set display name
        async with session.post(
            f"{_FIREBASE_REST}/accounts:update",
            params={"key": FIREBASE_API_KEY},
            json={
                "idToken": id_token,
                "displayName": name,
                "returnSecureToken": True,
            },
        ) as resp:
            if resp.status == 200:
                update_data = await resp.json()
                data["displayName"] = update_data.get("displayName", name)
            else:
                # Non-critical continue without display name
                data["displayName"] = name

    return data


# ── Google Sign-In via local popup ─────────────────────────────────────────

_FIREBASE_JS_APP = f"""\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Orbit Login</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      display: flex; justify-content: center; align-items: center;
      min-height: 100vh; margin: 0;
      background: #0a0a0a; color: #e0e0e0;
    }}
    .card {{
      background: #1a1a2e; border-radius: 16px; padding: 40px;
      text-align: center; box-shadow: 0 8px 32px rgba(0,0,0,0.4);
      max-width: 360px;
    }}
    h1 {{ font-size: 24px; margin-bottom: 8px; color: #fff; }}
    p {{ color: #999; margin: 16px 0 0; font-size: 14px; }}
    .spinner {{
      width: 32px; height: 32px; border: 3px solid #333;
      border-top-color: #7c5cfc; border-radius: 50%;
      animation: spin 0.8s linear infinite; margin: 24px auto;
    }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    .ok {{ color: #4caf50; }}
    .err {{ color: #f44336; }}
  </style>
</head>
<body>
  <div class="card">
    <h1 id="title">Orbit</h1>
    <div id="spinner" class="spinner"></div>
    <p id="msg">Waiting for Google login...</p>
  </div>

  <script type="module">
    import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/10.12.0/firebase-app.js";
    import {{ getAuth, signInWithPopup, GoogleAuthProvider }} from "https://www.gstatic.com/firebasejs/10.12.0/firebase-auth.js";

    const firebaseConfig = {{
      apiKey: "{FIREBASE_API_KEY}",
      authDomain: "{FIREBASE_AUTH_DOMAIN}",
      projectId: "{FIREBASE_PROJECT_ID}"
    }};

    const app = initializeApp(firebaseConfig);
    const auth = getAuth(app);

    function done(ok, msg) {{
      document.getElementById("spinner").style.display = "none";
      document.getElementById("msg").textContent = msg;
      document.getElementById("msg").className = ok ? "ok" : "err";
      document.getElementById("title").textContent = ok ? "\\u2714 Orbit" : "Orbit";
    }}

    try {{
      const result = await signInWithPopup(auth, new GoogleAuthProvider());
      const user = result.user;
      const idToken = await user.getIdToken();

      const resp = await fetch("/__orbit_callback", {{
        method: "POST",
        headers: {{"Content-Type": "application/json"}},
        body: JSON.stringify({{
          idToken,
          uid: user.uid,
          email: user.email,
          displayName: user.displayName,
          photoURL: user.photoURL
        }})
      }});

      if (resp.ok) {{
        done(true, "Login successful! You can close this tab.");
      }} else {{
        done(false, "Failed to send token to local server.");
      }}
    }} catch (e) {{
      // Send error back too so the Python side unblocks
      fetch("/__orbit_callback", {{
        method: "POST",
        headers: {{"Content-Type": "application/json"}},
        body: JSON.stringify({{error: e.message || String(e)}})
      }});
      done(false, "Error: " + (e.message || e));
    }}
  </script>
</body>
</html>
"""


class _LocalAuthHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler for the local Google auth popup flow."""

    callback_data: dict[str, Any] | None = None

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(_FIREBASE_JS_APP.encode())

    def do_POST(self) -> None:
        if self.path == "/__orbit_callback":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                _LocalAuthHandler.callback_data = json.loads(body)
            except json.JSONDecodeError:
                _LocalAuthHandler.callback_data = {"error": "Invalid JSON"}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{{"ok":true}}')
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        pass  # suppress noisy request logs


async def local_google_auth(*, port: int = 0, timeout: float = 120.0) -> dict[str, Any]:
    """Open a browser popup for Google Sign-In via Firebase Auth.

    Starts a local HTTP server, opens the default browser, and waits for
    the Firebase JS SDK to complete the Google popup flow and POST the
    resulting ID token back.

    Args:
        port: Local port to bind. ``0`` (default) lets the OS pick one.
        timeout: Maximum seconds to wait for the login popup.

    Returns:
        Dict with ``idToken``, ``uid``, ``email``, ``displayName``, ``photoURL``.

    Raises:
        AuthError: If authentication fails, is cancelled, or times out.
    """
    _LocalAuthHandler.callback_data = None

    server = HTTPServer(("127.0.0.1", port), _LocalAuthHandler)
    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}"

    # Run the server in a daemon thread so it dies with the process
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    logger.info("Opening browser for Google login at %s", url)
    webbrowser.open(url)

    # Poll for the callback data with a timeout
    deadline = asyncio.get_running_loop().time() + timeout
    while _LocalAuthHandler.callback_data is None:
        if asyncio.get_running_loop().time() > deadline:
            server.shutdown()
            raise AuthError(code="TIMEOUT", message="Google login timed out")
        await asyncio.sleep(0.2)

    server.shutdown()
    result = _LocalAuthHandler.callback_data

    if "error" in result:
        raise AuthError(code="GOOGLE_AUTH", message=result["error"])

    return result


# ── Helpers ────────────────────────────────────────────────────────────────

_FIREBASE_ERROR_MESSAGES: dict[str, str] = {
    "EMAIL_NOT_FOUND": "No account found with this email.",
    "INVALID_PASSWORD": "Incorrect password.",
    "USER_DISABLED": "This account has been disabled.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Try again later.",
    "EMAIL_EXISTS": "This email is already in use.",
    "WEAK_PASSWORD": "Password must be at least 6 characters.",
    "OPERATION_NOT_ALLOWED": "This sign-in method is not enabled. Try email/password login.",
    "INVALID_EMAIL": "Invalid email address.",
}


def _friendly_error(code: str) -> str:
    """Map a Firebase error code to a human-readable message."""
    return _FIREBASE_ERROR_MESSAGES.get(code, code)
