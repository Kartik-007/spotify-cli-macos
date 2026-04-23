"""spotify playback commands (requires Spotify Premium)."""

import typer

from spotify_cli.api import playback as pb
from spotify_cli.api.client import AuthError, SpotifyClient
from spotify_cli.output.formatters import (
    console,
    now_playing_panel,
    print_error,
    print_json,
    print_success,
)

app = typer.Typer(help="Control Spotify playback (requires Premium).")


def _client() -> SpotifyClient:
    return SpotifyClient()


@app.command()
def status(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Show what's currently playing."""
    try:
        with _client() as c:
            state = pb.get_playback_state(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if not state:
        console.print("[dim]No active playback session.[/]")
        return

    if json:
        print_json(state)
        return

    now_playing_panel(state)


@app.command()
def play(
    uri: str = typer.Argument(None, help="Spotify URI to play (track, album, playlist, artist)."),
    device: str = typer.Option(None, "--device", "-d", help="Device ID to play on."),
):
    """Resume playback or play a specific URI."""
    try:
        with _client() as c:
            if uri and uri.startswith("spotify:track:"):
                pb.play(c, uris=[uri], device_id=device)
            elif uri:
                pb.play(c, context_uri=uri, device_id=device)
            else:
                pb.play(c, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success("Playing.")


@app.command()
def pause(
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Pause playback."""
    try:
        with _client() as c:
            pb.pause(c, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success("Paused.")


@app.command()
def next(
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Skip to next track."""
    try:
        with _client() as c:
            pb.next_track(c, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success("Skipped to next.")


@app.command()
def prev(
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Go to previous track."""
    try:
        with _client() as c:
            pb.previous_track(c, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success("Went to previous.")


@app.command()
def volume(
    level: int = typer.Argument(..., min=0, max=100, help="Volume level (0–100)."),
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Set playback volume."""
    try:
        with _client() as c:
            pb.set_volume(c, level, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Volume set to {level}%.")


@app.command()
def shuffle(
    state: str = typer.Argument(..., help="'on' or 'off'."),
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Toggle shuffle."""
    if state not in ("on", "off"):
        print_error("State must be 'on' or 'off'.")
        raise typer.Exit(1)
    try:
        with _client() as c:
            pb.set_shuffle(c, state == "on", device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Shuffle {state}.")


@app.command()
def repeat(
    state: str = typer.Argument(..., help="'track', 'context', or 'off'."),
    device: str = typer.Option(None, "--device", "-d", help="Device ID."),
):
    """Set repeat mode."""
    try:
        with _client() as c:
            pb.set_repeat(c, state, device_id=device)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)
    print_success(f"Repeat set to '{state}'.")


@app.command()
def queue(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """Show the current playback queue."""
    try:
        with _client() as c:
            data = pb.get_queue(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(data)
        return

    current = data.get("currently_playing")
    queued = data.get("queue", [])

    if current:
        artists = ", ".join(a["name"] for a in current.get("artists", []))
        console.print(f"[bold cyan]Now playing:[/] {current['name']} — {artists}")

    console.print(f"\n[bold cyan]Up next ({len(queued)}):[/]")
    for i, track in enumerate(queued[:20], 1):
        artists = ", ".join(a["name"] for a in track.get("artists", []))
        console.print(f"  {i:>2}.  {track['name']} — [dim]{artists}[/]")


@app.command()
def devices(
    json: bool = typer.Option(False, "--json", help="Output raw JSON."),
):
    """List available playback devices."""
    try:
        with _client() as c:
            devs = pb.get_devices(c)
    except AuthError as e:
        print_error(str(e))
        raise typer.Exit(1)

    if json:
        print_json(devs)
        return

    if not devs:
        console.print("[dim]No active devices found. Open Spotify on a device first.[/]")
        return

    for d in devs:
        active = "[green]●[/]" if d.get("is_active") else "[dim]○[/]"
        console.print(f"  {active}  [bold]{d['name']}[/]  [dim]{d['type']}  {d['id']}[/]")
