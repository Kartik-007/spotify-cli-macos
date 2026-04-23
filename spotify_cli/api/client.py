"""Spotify Web API HTTP client with automatic token refresh."""

import httpx

from spotify_cli.auth.flow import refresh_access_token
from spotify_cli.auth.token import load_client_id, load_tokens, save_tokens

_BASE_URL = "https://api.spotify.com/v1"


class AuthError(Exception):
    pass


class SpotifyClient:
    def __init__(self):
        self._client = httpx.Client(base_url=_BASE_URL, timeout=30)

    def _access_token(self) -> str:
        tokens = load_tokens()
        if tokens is None:
            raise AuthError("Not logged in. Run: spotify auth login")

        if tokens.is_expired():
            client_id = load_client_id()
            if not client_id:
                raise AuthError("Client ID missing. Run: spotify auth login")
            data = refresh_access_token(client_id, tokens.refresh_token)
            save_tokens(
                access_token=data["access_token"],
                refresh_token=data.get("refresh_token", tokens.refresh_token),
                expires_in=data["expires_in"],
            )
            return data["access_token"]

        return tokens.access_token

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._access_token()}"}

    def get(self, path: str, **kwargs) -> dict:
        resp = self._client.get(path, headers=self._headers(), **kwargs)
        resp.raise_for_status()
        return resp.json()

    def post(self, path: str, **kwargs) -> dict | None:
        resp = self._client.post(path, headers=self._headers(), **kwargs)
        resp.raise_for_status()
        return resp.json() if resp.content else None

    def put(self, path: str, **kwargs) -> None:
        resp = self._client.put(path, headers=self._headers(), **kwargs)
        resp.raise_for_status()

    def delete(self, path: str, **kwargs) -> None:
        resp = self._client.delete(path, headers=self._headers(), **kwargs)
        resp.raise_for_status()

    def paginate(self, path: str, params: dict | None = None) -> list[dict]:
        """Fetch all pages of a paginated endpoint, returning the combined items list."""
        results = []
        params = dict(params or {})
        params.setdefault("limit", 50)
        url: str | None = path

        while url:
            # For the first request use the path; subsequent pages use full URLs from 'next'
            if url.startswith("http"):
                resp = self._client.get(url, headers=self._headers())
            else:
                resp = self._client.get(url, headers=self._headers(), params=params)
                params = {}  # only send params on first request
            resp.raise_for_status()
            data = resp.json()
            results.extend(data.get("items", []))
            url = data.get("next")

        return results

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
