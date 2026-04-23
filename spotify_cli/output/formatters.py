"""Rich-based display helpers shared across commands."""

import json

from rich.console import Console
from rich.table import Table

console = Console()
err_console = Console(stderr=True)


def print_error(message: str) -> None:
    err_console.print(f"[bold red]Error:[/] {message}")


def print_success(message: str) -> None:
    console.print(f"[bold green]✓[/] {message}")


def print_warning(message: str) -> None:
    console.print(f"[bold yellow]![/] {message}")


def print_json(data) -> None:
    console.print_json(json.dumps(data))


def ms_to_duration(ms: int) -> str:
    s = ms // 1000
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def playlists_table(playlists: list[dict]) -> Table:
    table = Table(show_header=True, header_style="bold cyan", expand=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Name", min_width=20)
    table.add_column("Tracks", justify="right", width=8)
    table.add_column("Owner", width=20)
    table.add_column("Public", width=7)
    table.add_column("ID", style="dim", width=24)

    for i, pl in enumerate(playlists, 1):
        table.add_row(
            str(i),
            pl.get("name", ""),
            str((pl.get("items") or pl.get("tracks") or {}).get("total", "?")),
            pl.get("owner", {}).get("display_name", ""),
            "yes" if pl.get("public") else "no",
            pl.get("id", ""),
        )
    return table


def tracks_table(items: list[dict]) -> Table:
    table = Table(show_header=True, header_style="bold cyan", expand=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Title", min_width=25)
    table.add_column("Artist", min_width=20)
    table.add_column("Album", min_width=20)
    table.add_column("Duration", justify="right", width=9)
    table.add_column("URI", style="dim", width=38)

    for i, item in enumerate(items, 1):
        track = item.get("item") or item.get("track") or item
        if not track or track.get("type") == "episode":
            continue
        artists = ", ".join(a["name"] for a in track.get("artists", []))
        table.add_row(
            str(i),
            track.get("name", ""),
            artists,
            track.get("album", {}).get("name", ""),
            ms_to_duration(track.get("duration_ms", 0)),
            track.get("uri", ""),
        )
    return table


def search_tracks_table(tracks: list[dict]) -> Table:
    table = Table(show_header=True, header_style="bold cyan", expand=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Title", min_width=25)
    table.add_column("Artist", min_width=20)
    table.add_column("Album", min_width=20)
    table.add_column("Duration", justify="right", width=9)
    table.add_column("URI", style="dim", width=38)

    for i, track in enumerate(tracks, 1):
        artists = ", ".join(a["name"] for a in track.get("artists", []))
        table.add_row(
            str(i),
            track.get("name", ""),
            artists,
            track.get("album", {}).get("name", ""),
            ms_to_duration(track.get("duration_ms", 0)),
            track.get("uri", ""),
        )
    return table


def artists_table(artists: list[dict]) -> Table:
    table = Table(show_header=True, header_style="bold cyan", expand=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Name", min_width=25)
    table.add_column("Genres", min_width=30)
    table.add_column("URI", style="dim", width=38)

    for i, artist in enumerate(artists, 1):
        genres = ", ".join(artist.get("genres", [])[:3])
        table.add_row(str(i), artist.get("name", ""), genres, artist.get("uri", ""))
    return table


def albums_table(albums: list[dict]) -> Table:
    table = Table(show_header=True, header_style="bold cyan", expand=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Album", min_width=25)
    table.add_column("Artist", min_width=20)
    table.add_column("Year", width=6)
    table.add_column("URI", style="dim", width=38)

    for i, item in enumerate(albums, 1):
        album = item.get("album") or item
        artists = ", ".join(a["name"] for a in album.get("artists", []))
        year = (album.get("release_date") or "")[:4]
        table.add_row(str(i), album.get("name", ""), artists, year, album.get("uri", ""))
    return table


def now_playing_panel(state: dict) -> None:
    item = state.get("item")
    if not item:
        console.print("[dim]Nothing currently playing.[/]")
        return

    is_playing = state.get("is_playing", False)
    status = "[green]▶ Playing[/]" if is_playing else "[yellow]⏸ Paused[/]"
    artists = ", ".join(a["name"] for a in item.get("artists", []))
    album = item.get("album", {}).get("name", "")
    progress_ms = state.get("progress_ms", 0)
    duration_ms = item.get("duration_ms", 1)
    bar_width = 30
    filled = int(bar_width * progress_ms / duration_ms)
    bar = "█" * filled + "░" * (bar_width - filled)
    shuffle = "on" if state.get("shuffle_state") else "off"
    repeat = state.get("repeat_state", "off")
    device = state.get("device", {}).get("name", "")

    console.print(f"\n  {status}  [bold]{item['name']}[/]")
    console.print(f"  [cyan]{artists}[/]  •  {album}")
    console.print(f"\n  {ms_to_duration(progress_ms)}  [{bar}]  {ms_to_duration(duration_ms)}")
    console.print(f"\n  [dim]shuffle:[/] {shuffle}  [dim]repeat:[/] {repeat}  [dim]device:[/] {device}\n")
