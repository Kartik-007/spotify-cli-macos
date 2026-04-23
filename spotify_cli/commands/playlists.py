"""spotify playlists commands."""

from collections import Counter

import typer

from spotify_cli.api.client import AuthError, SpotifyClient
from spotify_cli.api.playlists import (
    add_items,
    create_playlist,
    get_my_playlists,
    get_playlist,
    get_playlist_items,
    remove_items,
    replace_items,
    update_playlist,
)
from spotify_cli.output.formatters import (
    console,
    playlists_table,
    print_error,
    print_json,
    print_success,
    print_warning,
    tracks_table,
)

app = typer.Typer(help="Manage your Spotify playlists.")


def _client() -> SpotifyClient:
    return SpotifyClient()


def _handle_auth(fn):
    """Decorator-style error handler for auth errors."""
    import functools

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except AuthError as e:
            print_error(str(e))
            raise typer.Exit(1)

    return wrapper


@app.command("list")
def list_playlists(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """List all your playlists."""
    try:
        with _client() as c:
            playlists = get_my_playlists(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(playlists)
        return

    if not playlists:
        console.print("[dim]No playlists found.[/]")
        return

    console.print(playlists_table(playlists))
    console.print(f"\n[dim]{len(playlists)} playlist(s)[/]")


@app.command()
def show(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Show tracks in a playlist."""
    playlist_id = playlist_id.split(":")[-1]  # accept full URI or bare ID
    try:
        with _client() as c:
            info = get_playlist(c, playlist_id)
            items = get_playlist_items(c, playlist_id)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json({"playlist": info, "items": items})
        return

    console.print(f"\n[bold]{info['name']}[/]  [dim]{info.get('description', '')}[/]")
    console.print(f"[dim]{len(items)} track(s)  •  owner: {info['owner']['display_name']}[/]\n")
    console.print(tracks_table(items))


@app.command()
def create(
    name: str = typer.Argument(..., help="Name for the new playlist."),
    description: str = typer.Option("", "--description", "-d"),
    public: bool = typer.Option(False, "--public", help="Make playlist public (default: private)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Create a new playlist."""
    try:
        with _client() as c:
            me = c.get("/me")
            pl = create_playlist(c, me["id"], name, public=public, description=description)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(pl)
        return

    print_success(f"Created playlist [bold]{pl['name']}[/]  (ID: {pl['id']})")


@app.command()
def rename(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    name: str = typer.Argument(..., help="New name."),
):
    """Rename a playlist."""
    playlist_id = playlist_id.split(":")[-1]
    try:
        with _client() as c:
            update_playlist(c, playlist_id, name=name)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Renamed playlist to [bold]{name}[/]")


@app.command()
def describe(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    description: str = typer.Argument(..., help="New description."),
):
    """Update a playlist's description."""
    playlist_id = playlist_id.split(":")[-1]
    try:
        with _client() as c:
            update_playlist(c, playlist_id, description=description)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success("Description updated.")


@app.command()
def add(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    uris: list[str] = typer.Argument(..., help="Track/episode URIs or IDs to add."),
):
    """Add tracks to a playlist."""
    playlist_id = playlist_id.split(":")[-1]
    # Accept bare IDs by normalising to URIs
    uris = [u if u.startswith("spotify:") else f"spotify:track:{u}" for u in uris]
    try:
        with _client() as c:
            add_items(c, playlist_id, uris)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Added {len(uris)} track(s).")


@app.command()
def remove(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    uris: list[str] = typer.Argument(..., help="Track URIs or IDs to remove."),
):
    """Remove tracks from a playlist."""
    playlist_id = playlist_id.split(":")[-1]
    uris = [u if u.startswith("spotify:") else f"spotify:track:{u}" for u in uris]
    try:
        with _client() as c:
            remove_items(c, playlist_id, uris)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Removed {len(uris)} track(s).")


@app.command()
def dedupe(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be removed without changing anything."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON summary."),
):
    """Remove duplicate tracks from a playlist, keeping first occurrence."""
    playlist_id = playlist_id.split(":")[-1]
    try:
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

            if json:
                print_json({"duplicates_found": len(dupes), "duplicate_names": dupes, "dry_run": dry_run})
                return

            if not dupes:
                console.print("[green]No duplicates found.[/]")
                return

            console.print(f"Found [bold]{len(dupes)}[/] duplicate(s):")
            for name in dupes:
                console.print(f"  [dim]•[/] {name}")

            if dry_run:
                print_warning("Dry run — no changes made.")
                return

            replace_items(c, playlist_id, kept)
            print_success(f"Removed {len(dupes)} duplicate(s).")
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)


@app.command()
def stats(
    playlist_id: str = typer.Argument(..., help="Playlist ID or URI."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Show stats for a playlist: top artists, decades, total duration."""
    playlist_id = playlist_id.split(":")[-1]
    try:
        with _client() as c:
            info = get_playlist(c, playlist_id)
            items = get_playlist_items(c, playlist_id)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    tracks = [
        item.get("item") or item.get("track")
        for item in items
        if (item.get("item") or item.get("track"))
        and (item.get("item") or item.get("track", {})).get("type") != "episode"
    ]
    artist_counts: Counter = Counter()
    decade_counts: Counter = Counter()
    total_ms = 0

    for track in tracks:
        for artist in track.get("artists", []):
            artist_counts[artist["name"]] += 1
        release = track.get("album", {}).get("release_date", "")
        if release:
            decade = f"{release[:3]}0s"
            decade_counts[decade] += 1
        total_ms += track.get("duration_ms", 0)

    total_min = total_ms // 60000
    hours, mins = divmod(total_min, 60)
    duration_str = f"{hours}h {mins}m" if hours else f"{mins}m"

    if json:
        print_json({
            "name": info["name"],
            "track_count": len(tracks),
            "total_duration": duration_str,
            "top_artists": artist_counts.most_common(10),
            "by_decade": dict(sorted(decade_counts.items())),
        })
        return

    console.print(f"\n[bold]{info['name']}[/]")
    console.print(f"[dim]{len(tracks)} tracks  •  {duration_str}[/]\n")

    console.print("[bold cyan]Top Artists[/]")
    for artist, count in artist_counts.most_common(10):
        console.print(f"  {count:>3}  {artist}")

    console.print("\n[bold cyan]By Decade[/]")
    for decade, count in sorted(decade_counts.items()):
        bar = "█" * min(count, 40)
        console.print(f"  {decade}  {bar}  {count}")
    console.print()


@app.command()
def merge(
    source_id: str = typer.Argument(..., help="Source playlist ID or URI."),
    target_id: str = typer.Argument(..., help="Target playlist ID or URI."),
    dedupe: bool = typer.Option(True, "--dedupe/--no-dedupe", help="Skip tracks already in target."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be added without changing anything."),
):
    """Merge all tracks from SOURCE into TARGET playlist."""
    source_id = source_id.split(":")[-1]
    target_id = target_id.split(":")[-1]
    try:
        with _client() as c:
            source_items = get_playlist_items(c, source_id)
            source_info = get_playlist(c, source_id)
            target_info = get_playlist(c, target_id)

            source_uris = [
                t["uri"]
                for item in source_items
                if (t := item.get("item") or item.get("track")) and t.get("uri")
            ]

            if dedupe:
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

            console.print(
                f"Merging [bold]{source_info['name']}[/] → [bold]{target_info['name']}[/]\n"
                f"  Adding:   {len(to_add)}\n"
                f"  Skipped:  {skipped} (already in target)\n"
            )

            if dry_run:
                print_warning("Dry run — no changes made.")
                return

            if to_add:
                add_items(c, target_id, to_add)
                print_success(f"Added {len(to_add)} track(s) to [bold]{target_info['name']}[/].")
            else:
                console.print("[dim]Nothing to add.[/]")
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
