"""spotify — a scriptable, AI-native Spotify CLI."""

import typer

from spotify_cli.commands import auth, library, playback, playlists, search

app = typer.Typer(
    name="spotify",
    help="A scriptable, AI-native Spotify CLI for library management and automation.",
    no_args_is_help=True,
)

app.add_typer(auth.app, name="auth")
app.add_typer(playlists.app, name="playlists")
app.add_typer(search.app, name="search")
app.add_typer(playback.app, name="playback")
app.add_typer(library.app, name="library")

if __name__ == "__main__":
    app()
