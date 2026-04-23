"""Authorization Code + PKCE flow with local callback server."""

import base64
import hashlib
import secrets
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx

from spotify_cli.auth.token import save_tokens

_AUTH_URL = "https://accounts.spotify.com/authorize"
_TOKEN_URL = "https://accounts.spotify.com/api/token"
_REDIRECT_PORT = 8888
_REDIRECT_URI = f"http://127.0.0.1:{_REDIRECT_PORT}/callback"

_SCOPES = [
    "user-read-private",
    "user-read-email",
    "playlist-read-private",
    "playlist-read-collaborative",
    "playlist-modify-public",
    "playlist-modify-private",
    "user-library-read",
    "user-library-modify",
    "user-read-playback-state",
    "user-modify-playback-state",
    "user-read-currently-playing",
    "user-read-recently-played",
    "user-top-read",
    "user-follow-read",
    "user-follow-modify",
]


def _pkce_pair() -> tuple[str, str]:
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode()
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def _build_auth_url(client_id: str, state: str, challenge: str) -> str:
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": _REDIRECT_URI,
        "state": state,
        "scope": " ".join(_SCOPES),
        "code_challenge_method": "S256",
        "code_challenge": challenge,
    }
    return f"{_AUTH_URL}?{urllib.parse.urlencode(params)}"


def _exchange_code(client_id: str, code: str, verifier: str) -> dict:
    resp = httpx.post(
        _TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": _REDIRECT_URI,
            "client_id": client_id,
            "code_verifier": verifier,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    return resp.json()


def refresh_access_token(client_id: str, refresh_token: str) -> dict:
    resp = httpx.post(
        _TOKEN_URL,
        data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": client_id,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    return resp.json()


def run_auth_flow(client_id: str) -> None:
    """Open browser for PKCE auth, spin up local server to catch callback, save tokens."""
    verifier, challenge = _pkce_pair()
    state = secrets.token_urlsafe(16)
    auth_url = _build_auth_url(client_id, state, challenge)

    result: dict = {}
    server_error: list[str] = []

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return

            params = dict(urllib.parse.parse_qsl(parsed.query))

            if params.get("state") != state:
                server_error.append("State mismatch — possible CSRF.")
                self._respond("Error: state mismatch. Please try again.")
                return

            if "error" in params:
                server_error.append(params["error"])
                self._respond(f"Authorization failed: {params['error']}")
                return

            result["code"] = params["code"]
            self._respond("Authenticated! You can close this tab and return to the terminal.")

        def _respond(self, message: str):
            body = f"<html><body><p>{message}</p></body></html>".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass  # silence server logs

    server = HTTPServer(("127.0.0.1", _REDIRECT_PORT), _Handler)
    server.timeout = 120

    webbrowser.open(auth_url)

    # Handle exactly one request then shut down
    thread = threading.Thread(target=server.handle_request)
    thread.start()
    thread.join(timeout=130)
    server.server_close()

    if server_error:
        raise RuntimeError(server_error[0])

    if "code" not in result:
        raise RuntimeError("No authorization code received. Did you cancel the browser flow?")

    token_data = _exchange_code(client_id, result["code"], verifier)
    save_tokens(
        access_token=token_data["access_token"],
        refresh_token=token_data["refresh_token"],
        expires_in=token_data["expires_in"],
    )
