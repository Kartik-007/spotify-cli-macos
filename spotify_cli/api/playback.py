"""Playback control API (requires Spotify Premium)."""

from spotify_cli.api.client import SpotifyClient


def get_playback_state(client: SpotifyClient) -> dict | None:
    try:
        return client.get("/me/player")
    except Exception:
        return None


def get_currently_playing(client: SpotifyClient) -> dict | None:
    try:
        return client.get("/me/player/currently-playing")
    except Exception:
        return None


def play(
    client: SpotifyClient,
    context_uri: str | None = None,
    uris: list[str] | None = None,
    device_id: str | None = None,
) -> None:
    body = {}
    if context_uri:
        body["context_uri"] = context_uri
    if uris:
        body["uris"] = uris
    params = {"device_id": device_id} if device_id else {}
    client.put("/me/player/play", json=body, params=params)


def pause(client: SpotifyClient, device_id: str | None = None) -> None:
    params = {"device_id": device_id} if device_id else {}
    client.put("/me/player/pause", params=params)


def next_track(client: SpotifyClient, device_id: str | None = None) -> None:
    params = {"device_id": device_id} if device_id else {}
    client.post("/me/player/next", params=params)


def previous_track(client: SpotifyClient, device_id: str | None = None) -> None:
    params = {"device_id": device_id} if device_id else {}
    client.post("/me/player/previous", params=params)


def set_volume(client: SpotifyClient, volume_percent: int, device_id: str | None = None) -> None:
    if not 0 <= volume_percent <= 100:
        raise ValueError("Volume must be between 0 and 100")
    params: dict = {"volume_percent": volume_percent}
    if device_id:
        params["device_id"] = device_id
    client.put("/me/player/volume", params=params)


def set_shuffle(client: SpotifyClient, state: bool, device_id: str | None = None) -> None:
    params: dict = {"state": str(state).lower()}
    if device_id:
        params["device_id"] = device_id
    client.put("/me/player/shuffle", params=params)


def set_repeat(client: SpotifyClient, state: str, device_id: str | None = None) -> None:
    if state not in ("track", "context", "off"):
        raise ValueError("Repeat state must be 'track', 'context', or 'off'")
    params: dict = {"state": state}
    if device_id:
        params["device_id"] = device_id
    client.put("/me/player/repeat", params=params)


def get_queue(client: SpotifyClient) -> dict:
    return client.get("/me/player/queue")


def get_devices(client: SpotifyClient) -> list[dict]:
    return client.get("/me/player/devices").get("devices", [])


def transfer_playback(client: SpotifyClient, device_id: str, play: bool = False) -> None:
    client.put("/me/player", json={"device_ids": [device_id], "play": play})
