"""User library API — uses unified /me/library/items endpoints (post Feb 2026)."""

from spotify_cli.api.client import SpotifyClient

_VALID_TYPES = {"track", "album", "artist", "playlist", "show", "episode", "audiobook"}


def get_saved_tracks(client: SpotifyClient) -> list[dict]:
    return client.paginate("/me/tracks")


def get_saved_albums(client: SpotifyClient) -> list[dict]:
    return client.paginate("/me/albums")


def get_followed_artists(client: SpotifyClient) -> list[dict]:
    results = []
    params: dict = {"type": "artist", "limit": 50}
    url: str | None = "/me/following"

    while url:
        if url.startswith("http"):
            resp_data = client.get(url)
        else:
            resp_data = client.get(url, params=params)
            params = {}

        artists_page = resp_data.get("artists", {})
        results.extend(artists_page.get("items", []))
        url = artists_page.get("next")

    return results


def save_items(client: SpotifyClient, ids: list[str], item_type: str) -> None:
    if item_type not in _VALID_TYPES:
        raise ValueError(f"Invalid type '{item_type}'. Must be one of: {_VALID_TYPES}")
    # Batch in groups of 50
    for i in range(0, len(ids), 50):
        client.put(f"/me/{item_type}s", json={"ids": ids[i : i + 50]})


def remove_items(client: SpotifyClient, ids: list[str], item_type: str) -> None:
    if item_type not in _VALID_TYPES:
        raise ValueError(f"Invalid type '{item_type}'. Must be one of: {_VALID_TYPES}")
    for i in range(0, len(ids), 50):
        client.delete(f"/me/{item_type}s", json={"ids": ids[i : i + 50]})


def check_saved(client: SpotifyClient, ids: list[str], item_type: str) -> list[bool]:
    if item_type not in _VALID_TYPES:
        raise ValueError(f"Invalid type '{item_type}'. Must be one of: {_VALID_TYPES}")
    results = []
    for i in range(0, len(ids), 50):
        batch = ids[i : i + 50]
        data = client.get(f"/me/{item_type}s/contains", params={"ids": ",".join(batch)})
        results.extend(data)
    return results


def get_top_items(client: SpotifyClient, item_type: str, time_range: str = "medium_term") -> list[dict]:
    if item_type not in ("tracks", "artists"):
        raise ValueError("item_type must be 'tracks' or 'artists'")
    if time_range not in ("short_term", "medium_term", "long_term"):
        raise ValueError("time_range must be 'short_term', 'medium_term', or 'long_term'")
    return client.paginate(f"/me/top/{item_type}", params={"time_range": time_range})
