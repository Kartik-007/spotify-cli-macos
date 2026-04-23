"""spotify search commands."""

import typer

from spotify_cli.api.client import AuthError, SpotifyClient
from spotify_cli.api.search import search
from spotify_cli.output.formatters import (
    albums_table,
    artists_table,
    console,
    playlists_table,
    print_error,
    print_json,
    search_tracks_table,
)

app = typer.Typer(help="Search Spotify.")


def _client() -> SpotifyClient:
    return SpotifyClient()


@app.command()
def tracks(
    query: str = typer.Argument(..., help="Search query."),
    limit: int = typer.Option(10, "--limit", "-n", max=10, help="Number of results (max 10)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Search for tracks."""
    try:
        with _client() as c:
            data = search(c, query, ["track"], limit=limit)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    items = data.get("tracks", {}).get("items", [])
    if json:
        print_json(items)
        return
    if not items:
        console.print("[dim]No results.[/]")
        return
    console.print(search_tracks_table(items))


@app.command()
def albums(
    query: str = typer.Argument(..., help="Search query."),
    limit: int = typer.Option(10, "--limit", "-n", max=10, help="Number of results (max 10)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Search for albums."""
    try:
        with _client() as c:
            data = search(c, query, ["album"], limit=limit)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    items = data.get("albums", {}).get("items", [])
    if json:
        print_json(items)
        return
    if not items:
        console.print("[dim]No results.[/]")
        return
    console.print(albums_table(items))


@app.command()
def artists(
    query: str = typer.Argument(..., help="Search query."),
    limit: int = typer.Option(10, "--limit", "-n", max=10, help="Number of results (max 10)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Search for artists."""
    try:
        with _client() as c:
            data = search(c, query, ["artist"], limit=limit)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    items = data.get("artists", {}).get("items", [])
    if json:
        print_json(items)
        return
    if not items:
        console.print("[dim]No results.[/]")
        return
    console.print(artists_table(items))


@app.command()
def playlists(
    query: str = typer.Argument(..., help="Search query."),
    limit: int = typer.Option(10, "--limit", "-n", max=10, help="Number of results (max 10)."),
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Search for playlists."""
    try:
        with _client() as c:
            data = search(c, query, ["playlist"], limit=limit)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    items = data.get("playlists", {}).get("items", [])
    if json:
        print_json(items)
        return
    if not items:
        console.print("[dim]No results.[/]")
        return
    console.print(playlists_table(items))
