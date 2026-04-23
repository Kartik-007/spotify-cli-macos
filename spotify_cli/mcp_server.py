"""MCP server — exposes Spotify tools for Claude Desktop."""

import json

from mcp.server.fastmcp import FastMCP

from spotify_cli.api import library as lib_api
from spotify_cli.api import playback as pb_api
from spotify_cli.api import search as search_api
from spotify_cli.api.client import AuthError, SpotifyClient
from spotify_cli.api.playlists import (
    add_items,
    get_my_playlists,
    get_playlist,
    get_playlist_items,
    remove_items,
    replace_items,
    update_playlist,
)
from spotify_cli.api.playlists import (
    create_playlist as api_create_playlist,
)

mcp = FastMCP("Spotify")


def _client() -> SpotifyClient:
    return SpotifyClient()


def _auth_wrap(fn):
    """Re-raise AuthError as a plain RuntimeError so MCP returns a readable error string."""
    import functools

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except AuthError as e:
            raise RuntimeError(f"Spotify auth error: {e}. Run `spotify auth login` to re-authenticate.")

    return wrapper


# ── Playlists ──────────────────────────────────────────────────────────────────

@mcp.tool()
@_auth_wrap
def list_playlists() -> str:
    """List all your Spotify playlists with their IDs, names, and track counts."""
    with _client() as c:
        playlists = get_my_playlists(c)
    return json.dumps([
        {
            "id": p["id"],
            "name": p["name"],
            "track_count": (p.get("items") or p.get("tracks") or {}).get("total", 0),
            "public": p.get("public", False),
            "owner": p.get("owner", {}).get("display_name", ""),
        }
        for p in playlists
    ])


@mcp.tool()
@_auth_wrap
def get_playlist_tracks(playlist_id: str) -> str:
    """Get all tracks in a playlist.

    Args:
        playlist_id: Spotify playlist ID or full URI (spotify:playlist:...)
    """
    playlist_id = playlist_id.split(":")[-1]
    with _client() as c:
        info = get_playlist(c, playlist_id)
        items = get_playlist_items(c, playlist_id)

    tracks = []
    for item in items:
        track = item.get("item") or item.get("track")
        if not track or track.get("type") == "episode":
            continue
        tracks.append({
            "uri": track.get("uri", ""),
            "name": track.get("name", ""),
            "artists": [a["name"] for a in track.get("artists", [])],
            "album": track.get("album", {}).get("name", ""),
            "duration_ms": track.get("duration_ms", 0),
        })

    return json.dumps({
        "id": info["id"],
        "name": info["name"],
        "description": info.get("description", ""),
        "tracks": tracks,
    })


@mcp.tool()
@_auth_wrap
def create_playlist(name: str, description: str = "", public: bool = False) -> str:
    """Create a new Spotify playlist.

    Args:
        name: Name for the new playlist
        description: Optional description
        public: Whether to make it public (default: private)
    """
    with _client() as c:
        me = c.get("/me")
        pl = api_create_playlist(c, me["id"], name, public=public, description=description)
    return json.dumps({"id": pl["id"], "name": pl["name"], "uri": pl.get("uri", "")})


@mcp.tool()
@_auth_wrap
def add_tracks_to_playlist(playlist_id: str, track_uris: list[str]) -> str:
    """Add tracks to a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        track_uris: List of Spotify track URIs (spotify:track:...) or bare track IDs
    """
    playlist_id = playlist_id.split(":")[-1]
    uris = [u if u.startswith("spotify:") else f"spotify:track:{u}" for u in track_uris]
    with _client() as c:
        add_items(c, playlist_id, uris)
    return json.dumps({"added": len(uris)})


@mcp.tool()
@_auth_wrap
def remove_tracks_from_playlist(playlist_id: str, track_uris: list[str]) -> str:
    """Remove tracks from a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        track_uris: List of Spotify track URIs or bare track IDs to remove
    """
    playlist_id = playlist_id.split(":")[-1]
    uris = [u if u.startswith("spotify:") else f"spotify:track:{u}" for u in track_uris]
    with _client() as c:
        remove_items(c, playlist_id, uris)
    return json.dumps({"removed": len(uris)})


@mcp.tool()
@_auth_wrap
def rename_playlist(playlist_id: str, name: str) -> str:
    """Rename a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        name: New name for the playlist
    """
    playlist_id = playlist_id.split(":")[-1]
    with _client() as c:
        update_playlist(c, playlist_id, name=name)
    return json.dumps({"renamed_to": name})


@mcp.tool()
@_auth_wrap
def update_playlist_description(playlist_id: str, description: str) -> str:
    """Update the description of a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        description: New description text
    """
    playlist_id = playlist_id.split(":")[-1]
    with _client() as c:
        update_playlist(c, playlist_id, description=description)
    return json.dumps({"updated": True})


@mcp.tool()
@_auth_wrap
def dedupe_playlist(playlist_id: str) -> str:
    """Remove duplicate tracks from a playlist, keeping the first occurrence.

    Args:
        playlist_id: Spotify playlist ID or URI
    """
    playlist_id = playlist_id.split(":")[-1]
    with _client() as c:
        items = get_playlist_items(c, playlist_id)
        seen: set[str] = set()
        kept: list[str] = []
        dupes: list[str] = []

        for item in items:
            track = item.get("item") or item.get("track")
            if not track:
                continue
            uri = track.get("uri", "")
            if uri in seen:
                dupes.append(track.get("name", uri))
            else:
                seen.add(uri)
                kept.append(uri)

        if dupes:
            replace_items(c, playlist_id, kept)

    return json.dumps({
        "duplicates_removed": len(dupes),
        "tracks_kept": len(kept),
        "duplicate_names": dupes,
    })


@mcp.tool()
@_auth_wrap
def merge_playlists(source_id: str, target_id: str, skip_duplicates: bool = True) -> str:
    """Merge all tracks from one playlist into another.

    Args:
        source_id: Source playlist ID or URI (tracks to copy from)
        target_id: Target playlist ID or URI (playlist to add tracks into)
        skip_duplicates: If True, skip tracks already present in target (default: True)
    """
    source_id = source_id.split(":")[-1]
    target_id = target_id.split(":")[-1]
    with _client() as c:
        source_items = get_playlist_items(c, source_id)
        source_info = get_playlist(c, source_id)
        target_info = get_playlist(c, target_id)

        source_uris = [
            t["uri"]
            for item in source_items
            if (t := item.get("item") or item.get("track")) and t.get("uri")
        ]

        if skip_duplicates:
            target_items = get_playlist_items(c, target_id)
            existing = {
                t["uri"]
                for item in target_items
                if (t := item.get("item") or item.get("track")) and t.get("uri")
            }
            to_add = [u for u in source_uris if u not in existing]
            skipped = len(source_uris) - len(to_add)
        else:
            to_add = source_uris
            skipped = 0

        if to_add:
            add_items(c, target_id, to_add)

    return json.dumps({
        "source": source_info["name"],
        "target": target_info["name"],
        "added": len(to_add),
        "skipped_duplicates": skipped,
    })


# ── Search ─────────────────────────────────────────────────────────────────────

@mcp.tool()
@_auth_wrap
def search_tracks(query: str, limit: int = 10) -> str:
    """Search for tracks on Spotify.

    Args:
        query: Search query — track name, artist, or both (e.g. "Blinding Lights The Weeknd")
        limit: Number of results to return (max 10)
    """
    with _client() as c:
        results = search_api.search(c, query, types=["track"], limit=min(limit, 10))
    tracks = results.get("tracks", {}).get("items", [])
    return json.dumps([
        {
            "uri": t.get("uri", ""),
            "name": t.get("name", ""),
            "artists": [a["name"] for a in t.get("artists", [])],
            "album": t.get("album", {}).get("name", ""),
            "duration_ms": t.get("duration_ms", 0),
        }
        for t in tracks
    ])


@mcp.tool()
@_auth_wrap
def search_artists(query: str, limit: int = 10) -> str:
    """Search for artists on Spotify.

    Args:
        query: Artist name to search for
        limit: Number of results to return (max 10)
    """
    with _client() as c:
        results = search_api.search(c, query, types=["artist"], limit=min(limit, 10))
    artists = results.get("artists", {}).get("items", [])
    return json.dumps([
        {
            "uri": a.get("uri", ""),
            "name": a.get("name", ""),
            "genres": a.get("genres", [])[:5],
        }
        for a in artists
    ])


# ── Library ────────────────────────────────────────────────────────────────────

@mcp.tool()
@_auth_wrap
def get_saved_tracks(limit: int = 50) -> str:
    """Get your saved (liked) tracks.

    Args:
        limit: Maximum number of tracks to return (fetches up to this many, starting from most recent)
    """
    with _client() as c:
        items = lib_api.get_saved_tracks(c)
    tracks = []
    for item in items[:limit]:
        track = item.get("track", {})
        tracks.append({
            "uri": track.get("uri", ""),
            "name": track.get("name", ""),
            "artists": [a["name"] for a in track.get("artists", [])],
            "album": track.get("album", {}).get("name", ""),
            "added_at": item.get("added_at", ""),
        })
    return json.dumps(tracks)


@mcp.tool()
@_auth_wrap
def get_top_tracks(time_range: str = "medium_term", limit: int = 20) -> str:
    """Get your most-played tracks.

    Args:
        time_range: 'short_term' (last 4 weeks), 'medium_term' (last 6 months), or 'long_term' (all time)
        limit: Number of tracks to return
    """
    if time_range not in ("short_term", "medium_term", "long_term"):
        time_range = "medium_term"
    with _client() as c:
        tracks = lib_api.get_top_items(c, "tracks", time_range=time_range)
    return json.dumps([
        {
            "uri": t.get("uri", ""),
            "name": t.get("name", ""),
            "artists": [a["name"] for a in t.get("artists", [])],
            "album": t.get("album", {}).get("name", ""),
        }
        for t in tracks[:limit]
    ])


@mcp.tool()
@_auth_wrap
def get_top_artists(time_range: str = "medium_term", limit: int = 20) -> str:
    """Get your most-played artists.

    Args:
        time_range: 'short_term' (last 4 weeks), 'medium_term' (last 6 months), or 'long_term' (all time)
        limit: Number of artists to return
    """
    if time_range not in ("short_term", "medium_term", "long_term"):
        time_range = "medium_term"
    with _client() as c:
        artists = lib_api.get_top_items(c, "artists", time_range=time_range)
    return json.dumps([
        {
            "uri": a.get("uri", ""),
            "name": a.get("name", ""),
            "genres": a.get("genres", [])[:5],
        }
        for a in artists[:limit]
    ])


# ── Playback ───────────────────────────────────────────────────────────────────

@mcp.tool()
@_auth_wrap
def get_now_playing() -> str:
    """Get the currently playing track and playback state."""
    with _client() as c:
        state = pb_api.get_playback_state(c)
    if not state or not state.get("item"):
        return json.dumps({"playing": False, "message": "Nothing currently playing."})
    item = state["item"]
    return json.dumps({
        "playing": state.get("is_playing", False),
        "name": item.get("name", ""),
        "artists": [a["name"] for a in item.get("artists", [])],
        "album": item.get("album", {}).get("name", ""),
        "uri": item.get("uri", ""),
        "progress_ms": state.get("progress_ms", 0),
        "duration_ms": item.get("duration_ms", 0),
        "shuffle": state.get("shuffle_state", False),
        "repeat": state.get("repeat_state", "off"),
        "device": state.get("device", {}).get("name", ""),
    })


@mcp.tool()
@_auth_wrap
def get_devices() -> str:
    """List available Spotify playback devices."""
    with _client() as c:
        devices = pb_api.get_devices(c)
    return json.dumps([
        {
            "id": d.get("id", ""),
            "name": d.get("name", ""),
            "type": d.get("type", ""),
            "is_active": d.get("is_active", False),
            "volume_percent": d.get("volume_percent"),
        }
        for d in devices
    ])


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
