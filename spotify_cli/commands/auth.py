"""spotify auth commands."""

import time

import typer

from spotify_cli.auth.flow import run_auth_flow
from spotify_cli.auth.token import (
    clear_client_id,
    clear_tokens,
    load_client_id,
    load_tokens,
    save_client_id,
)
from spotify_cli.output.formatters import console, print_error, print_success

app = typer.Typer(help="Manage Spotify authentication.")


@app.command()
def login(
    client_id: str = typer.Option(
        None,
        "--client-id",
        "-c",
        envvar="SPOTIFY_CLIENT_ID",
        help="Your Spotify app client ID (from developer.spotify.com).",
    ),
):
    """Authenticate with Spotify via browser (PKCE flow)."""
    if not client_id:
        client_id = load_client_id()

    if not client_id:
        console.print(
            "\n[bold]No client ID found.[/]\n"
            "Create a free Spotify app at [link]https://developer.spotify.com/dashboard[/link]\n"
            "then run:\n\n"
            "  [cyan]spotify auth login --client-id <your-client-id>[/]\n"
            "\nOr set the [cyan]SPOTIFY_CLIENT_ID[/] environment variable.\n"
        )
        raise typer.Exit(1)

    save_client_id(client_id)
    console.print("\n[bold]Opening browser for Spotify authorization...[/]")
    console.print("[dim]Waiting for callback on localhost:8888 (timeout: 2 min)[/]\n")

    try:
        run_auth_flow(client_id)
        print_success("Authenticated successfully. Tokens saved to macOS Keychain.")
    except Exception as e:
        print_error(str(e))
        raise typer.Exit(1)


@app.command()
def logout():
    """Remove stored tokens and client ID from keychain."""
    clear_tokens()
    clear_client_id()
    print_success("Logged out. All stored credentials cleared.")


@app.command()
def status():
    """Show current authentication status."""
    client_id = load_client_id()
    tokens = load_tokens()

    if not client_id:
        console.print("[red]Not configured.[/] Run [cyan]spotify auth login[/] to set up.")
        return

    console.print(f"[dim]Client ID:[/] {client_id}")

    if not tokens:
        console.print("[red]Not logged in.[/] Run [cyan]spotify auth login[/].")
        return

    if tokens.is_expired():
        console.print("[yellow]Token expired[/] — will auto-refresh on next command.")
    else:
        remaining = int(tokens.expires_at - time.time())
        console.print(f"[green]Logged in.[/] Token expires in [bold]{remaining}s[/].")
