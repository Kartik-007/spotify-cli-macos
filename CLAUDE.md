# CLAUDE.md

## Project overview

A scriptable, AI-native Spotify CLI built in Python. Two entry points:
- `spotify` — Typer-based CLI for terminal use
- `spotify-mcp` — MCP server that exposes the same operations as tools for Claude Desktop

The project is designed so anyone can use it with their own free Spotify developer app (each user registers their own `client_id`).

## Package manager

Always use `uv`. Never use `pip` directly.

```bash
uv add <package>        # add dependency
uv run <command>        # run in venv
uv sync                 # sync venv after pyproject changes
uv run ruff check .     # lint
uv run ruff check --fix .  # auto-fix lint
uv run pytest           # run tests
```

## Project structure

```
spotify_cli/
  main.py              # CLI entry point — wires all command groups
  mcp_server.py        # MCP server entry point — 16 FastMCP tools
  api/
    client.py          # httpx-based SpotifyClient with auto token refresh + paginate()
    playlists.py       # playlist CRUD endpoints
    search.py          # search (max 10 results — Feb 2026 API limit)
    playback.py        # playback controls (requires Spotify Premium)
    library.py         # saved tracks/albums, followed artists, top items
  auth/
    flow.py            # OAuth 2.0 PKCE flow with local callback server
    token.py           # macOS Keychain token storage via keyring
  commands/            # Typer command handlers (one file per command group)
  output/
    formatters.py      # Rich-based display helpers (tables, panels, etc.)
tests/
```

## Auth architecture

- OAuth 2.0 Authorization Code + PKCE (no client secret)
- Redirect URI must be `http://127.0.0.1:8888/callback` — Spotify banned `localhost` in April 2025
- Tokens stored in macOS Keychain via `keyring`
- Access tokens auto-refresh in `SpotifyClient` before each request (60s buffer)
- `client_id` accepted via: `--client-id` flag → `SPOTIFY_CLIENT_ID` env var → Keychain

## Spotify API: February 2026 breaking changes

These changes are already handled everywhere in the codebase — do not revert them:

1. **Playlist item field renamed**: inside playlist item responses, the track object moved from `track` key to `item` key. Always access with: `item.get("item") or item.get("track")` for backwards compat.
2. **Playlist track count field renamed**: in simplified playlist objects, the count moved from `tracks.total` to `items.total`. Access with: `(pl.get("items") or pl.get("tracks") or {}).get("total", "?")`.
3. **Search limit**: max 10 results per page (down from 50). Enforced in `api/search.py`.

## Key conventions

- All CLI commands accept `--json` for pipe-friendly raw output
- Playlist IDs accept both bare IDs and full URIs (`spotify:playlist:xxx`) — strip with `.split(":")[-1]`
- Track URIs normalised from bare IDs with: `u if u.startswith("spotify:") else f"spotify:track:{u}"`
- `SpotifyClient` is a context manager — always use `with _client() as c:`
- `AuthError` is the only exception type commands need to handle; wrap with `print_error` + `raise typer.Exit(1)`
- MCP tools wrap `AuthError` via `_auth_wrap` decorator and raise `RuntimeError` with a human-readable message

## MCP server

The MCP server (`spotify_cli/mcp_server.py`) uses `FastMCP` from the `mcp` package. Tools mirror the CLI commands but return JSON strings instead of Rich output.

To connect to Claude Desktop, add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "spotify": {
      "command": "/opt/homebrew/bin/uv",
      "args": ["run", "--directory", "/Users/kartikmehra/Developer/spotify-cli-macos", "spotify-mcp"]
    }
  }
}
```

## Lint

Ruff with `line-length = 130`. Rules: E, F, I (errors, pyflakes, isort). Run before committing:

```bash
uv run ruff check --fix .
```

## Testing

No tests written yet. Test files go in `tests/`. Use `pytest` + `pytest-httpx` for mocking HTTP calls.
