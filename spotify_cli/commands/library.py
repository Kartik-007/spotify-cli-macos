"""spotify library commands."""

import typer

from spotify_cli.api import library as lib
from spotify_cli.api.client import AuthError, SpotifyClient
from spotify_cli.output.formatters import (
    albums_table,
    artists_table,
    console,
    print_error,
    print_json,
    print_success,
    tracks_table,
)

app = typer.Typer(help="Browse and manage your Spotify library.")


def _client() -> SpotifyClient:
    return SpotifyClient()


@app.command()
def tracks(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """List your saved tracks."""
    try:
        with _client() as c:
            items = lib.get_saved_tracks(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(items)
        return

    if not items:
        console.print("[dim]No saved tracks.[/]")
        return

    console.print(tracks_table(items))
    console.print(f"\n[dim]{len(items)} saved track(s)[/]")


@app.command()
def albums(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """List your saved albums."""
    try:
        with _client() as c:
            items = lib.get_saved_albums(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(items)
        return

    if not items:
        console.print("[dim]No saved albums.[/]")
        return

    console.print(albums_table(items))
    console.print(f"\n[dim]{len(items)} saved album(s)[/]")


@app.command()
def artists(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """List artists you follow."""
    try:
        with _client() as c:
            items = lib.get_followed_artists(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(items)
        return

    if not items:
        console.print("[dim]No followed artists.[/]")
        return

    console.print(artists_table(items))
    console.print(f"\n[dim]{len(items)} followed artist(s)[/]")


@app.command()
def save(
    uris: list[str] = typer.Argument(..., help="Spotify URIs or IDs to save."),
    type: str = typer.Option("track", "--type", "-t", help="Item type: track, album, artist, playlist."),
):
    """Save items to your library."""
    ids = [u.split(":")[-1] for u in uris]
    try:
        with _client() as c:
            lib.save_items(c, ids, type)
    except (AuthError, ValueError) as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Saved {len(ids)} {type}(s) to library.")


@app.command()
def unsave(
    uris: list[str] = typer.Argument(..., help="Spotify URIs or IDs to remove."),
    type: str = typer.Option("track", "--type", "-t", help="Item type: track, album, artist, playlist."),
):
    """Remove items from your library."""
    ids = [u.split(":")[-1] for u in uris]
    try:
        with _client() as c:
            lib.remove_items(c, ids, type)
    except (AuthError, ValueError) as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Removed {len(ids)} {type}(s) from library.")


@app.command()
def top(
    type: str = typer.Argument("tracks", help="'tracks' or 'artists'."),
    range: str = typer.Option("medium_term", "--range", "-r", help="short_term (4wk), medium_term (6mo), long_term (all time)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Show your top tracks or artists."""
    try:
        with _client() as c:
            items = lib.get_top_items(c, type, time_range=range)
    except (AuthError, ValueError) as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(items)
        return

    range_label = {"short_term": "last 4 weeks", "medium_term": "last 6 months", "long_term": "all time"}.get(range, range)
    console.print(f"\n[bold]Your top {type}[/]  [dim]({range_label})[/]\n")

    if type == "tracks":
        # Wrap raw tracks into the format tracks_table expects
        console.print(tracks_table(items))
    else:
        console.print(artists_table(items))
