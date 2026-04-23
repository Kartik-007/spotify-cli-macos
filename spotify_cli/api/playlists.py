"""Playlist API operations."""

from spotify_cli.api.client import SpotifyClient


def get_my_playlists(client: SpotifyClient) -> list[dict]:
    return client.paginate("/me/playlists")


def get_playlist(client: SpotifyClient, playlist_id: str) -> dict:
    return client.get(f"/playlists/{playlist_id}")


def get_playlist_items(client: SpotifyClient, playlist_id: str) -> list[dict]:
    return client.paginate(f"/playlists/{playlist_id}/items")


def create_playlist(client: SpotifyClient, user_id: str, name: str, public: bool = False, description: str = "") -> dict:
    return client.post(
        "/me/playlists",
        json={"name": name, "public": public, "description": description},
    )


def update_playlist(client: SpotifyClient, playlist_id: str, name: str | None = None, description: str | None = None) -> None:
    body = {}
    if name is not None:
        body["name"] = name
    if description is not None:
        body["description"] = description
    if body:
        client.put(f"/playlists/{playlist_id}", json=body)


def add_items(client: SpotifyClient, playlist_id: str, uris: list[str], position: int | None = None) -> None:
    # API accepts max 100 URIs per request
    for i in range(0, len(uris), 100):
        body: dict = {"uris": uris[i : i + 100]}
        if position is not None:
            body["position"] = position + i
        client.post(f"/playlists/{playlist_id}/items", json=body)


def remove_items(client: SpotifyClient, playlist_id: str, uris: list[str]) -> None:
    # API accepts max 100 tracks per request
    for i in range(0, len(uris), 100):
        client.delete(
            f"/playlists/{playlist_id}/items",
            json={"tracks": [{"uri": u} for u in uris[i : i + 100]]},
        )


def reorder_items(client: SpotifyClient, playlist_id: str, range_start: int, insert_before: int, range_length: int = 1) -> None:
    client.put(
        f"/playlists/{playlist_id}/items",
        json={
            "range_start": range_start,
            "insert_before": insert_before,
            "range_length": range_length,
        },
    )


def replace_items(client: SpotifyClient, playlist_id: str, uris: list[str]) -> None:
    """Replace all playlist items (used for full reorder/dedup operations)."""
    # First call clears the playlist; subsequent calls add tracks in batches
    client.put(f"/playlists/{playlist_id}/items", json={"uris": uris[:100]})
    if len(uris) > 100:
        add_items(client, playlist_id, uris[100:])
