"""Search API — respects the Feb 2026 limit change (max 10 per page)."""

from spotify_cli.api.client import SpotifyClient

_VALID_TYPES = {"track", "album", "artist", "playlist", "show", "episode"}


def search(client: SpotifyClient, query: str, types: list[str], limit: int = 10) -> dict:
    for t in types:
        if t not in _VALID_TYPES:
            raise ValueError(f"Invalid search type '{t}'. Must be one of: {_VALID_TYPES}")

    limit = min(limit, 10)  # API max as of Feb 2026
    return client.get(
        "/search",
        params={"q": query, "type": ",".join(types), "limit": limit},
    )
