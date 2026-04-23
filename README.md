<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/1/19/Spotify_logo_without_text.svg/168px-Spotify_logo_without_text.svg.png" width="90" alt="Spotify" />
</p>

<h1 align="center">spotify-cli</h1>

<p align="center">
  A scriptable, AI-native Spotify CLI — manage your library from the terminal<br/>or talk to your Spotify through Claude Desktop
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Typer-009688?style=flat-square&logo=typer&logoColor=white" />
  <img src="https://img.shields.io/badge/Rich-1DB954?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/MCP-D97757?style=flat-square&logo=anthropic&logoColor=white" />
  <img src="https://img.shields.io/badge/Claude-D97757?style=flat-square&logo=anthropic&logoColor=white" />
  <img src="https://img.shields.io/badge/Spotify_API-1DB954?style=flat-square&logo=spotify&logoColor=white" />
  <img src="https://img.shields.io/badge/macOS-000000?style=flat-square&logo=apple&logoColor=white" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" />
  <img src="https://img.shields.io/badge/python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/uv-package_manager-DE5FE9?style=flat-square" />
</p>

---

## What is this?

**spotify-cli** is a command-line tool and Claude Desktop integration for managing your Spotify library. Unlike other Spotify CLIs that focus on playback controls, this one is built for **library management and automation** — organizing playlists, deduplicating tracks, merging collections, and browsing your listening history.

It ships with two modes:

| Mode | How you use it | Best for |
|---|---|---|
| **CLI** | `spotify playlists list` in your terminal | Power users, scripting, automation |
| **MCP** | Chat in Claude Desktop: *"organize my playlists"* | Anyone who wants AI to do the work |

The MCP (Model Context Protocol) server exposes all the same operations as structured tools that Claude can call natively — no terminal knowledge needed.

---

## Features

**Playlists**
- List all your playlists with track counts
- View every track in a playlist
- Create, rename, and describe playlists
- Add and remove tracks
- Deduplicate a playlist (keeps first occurrence)
- Merge two playlists with duplicate detection
- Stats: top artists, breakdown by decade, total duration

**Search**
- Search tracks, artists, and albums

**Your Library**
- View saved (liked) tracks and albums
- See your top tracks and artists across different time windows
- Follow and unfollow artists

**Playback** *(requires Spotify Premium)*
- See what's currently playing
- Play, pause, skip, previous
- Set volume, shuffle, and repeat
- View queue and available devices
- Transfer playback between devices

---

## Prerequisites

Before you start, you need three things:

1. **Python 3.12+** — [download here](https://www.python.org/downloads/)
2. **uv** — a fast Python package manager
3. **A free Spotify Developer App** — takes 5 minutes, explained below

### Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Step 1 — Create your Spotify Developer App

This is required because Spotify's API needs a registered app to issue access tokens. It's free and takes about 5 minutes.

1. Go to [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard) and log in with your Spotify account

2. Click **Create app**

3. Fill in the form:
   - **App name**: anything you like (e.g. `my-spotify-cli`)
   - **App description**: anything
   - **Redirect URI**: `http://127.0.0.1:8888/callback` ← this must be exact
   - Check the **Web API** checkbox

4. Click **Save**

5. On your app's dashboard page, click **Settings** and copy your **Client ID** — it looks like `c6799f2098a94395bd3da24e7c76f30d`

> **Note:** You only ever need to do this once. Your Client ID is not secret — it's safe to store it.

---

## Step 2 — Install the CLI

Clone the repo and install in editable mode:

```bash
git clone https://github.com/Kartik-007/spotify-cli-macos.git
cd spotify-cli-macos
uv sync
```

Verify the install:

```bash
uv run spotify --help
```

You should see the top-level help menu listing all command groups.

---

## Step 3 — Authenticate with Spotify

Run the login command with your Client ID from Step 1:

```bash
uv run spotify auth login --client-id YOUR_CLIENT_ID
```

This will:
1. Open your browser to Spotify's authorization page
2. Ask you to log in and grant permissions
3. Redirect back to the CLI automatically
4. Save your tokens securely in macOS Keychain

You only need to do this once. The CLI handles token refresh automatically.

**Verify it worked:**

```bash
uv run spotify auth status
```

```
✓ Authenticated as Your Name (your@email.com)
  Token expires in 3599s
```

---

## CLI Usage

All commands follow the pattern: `spotify <group> <command> [options]`

### Playlists

```bash
# List all your playlists
spotify playlists list

# Show all tracks in a playlist (use the playlist ID from the list)
spotify playlists show 4hB2raZ5FtGZv0ZBtQh3et

# Create a new private playlist
spotify playlists create "Road Trip 2026" --description "Summer bangers"

# Create a public playlist
spotify playlists create "Public Vibes" --public

# Rename a playlist
spotify playlists rename 4hB2raZ5FtGZv0ZBtQh3et "Better Name"

# Update a playlist's description
spotify playlists describe 4hB2raZ5FtGZv0ZBtQh3et "Updated description"

# Add tracks (bare IDs or full URIs both work)
spotify playlists add 4hB2raZ5FtGZv0ZBtQh3et 4cOdK2wGLETKBW3PvgPWqT spotify:track:1301WleyT98MSxVHPZCA6M

# Remove tracks
spotify playlists remove 4hB2raZ5FtGZv0ZBtQh3et 4cOdK2wGLETKBW3PvgPWqT

# Remove duplicate tracks (keeps first occurrence)
spotify playlists dedupe 4hB2raZ5FtGZv0ZBtQh3et

# Preview what dedupe would remove without changing anything
spotify playlists dedupe 4hB2raZ5FtGZv0ZBtQh3et --dry-run

# Show playlist stats (top artists, decades, total duration)
spotify playlists stats 4hB2raZ5FtGZv0ZBtQh3et

# Merge SOURCE playlist into TARGET
spotify playlists merge SOURCE_ID TARGET_ID

# Merge without skipping duplicates
spotify playlists merge SOURCE_ID TARGET_ID --no-dedupe
```

### Search

```bash
# Search for tracks
spotify search tracks "Blinding Lights"

# Search for artists
spotify search artists "The Weeknd"

# Search for albums
spotify search albums "After Hours"
```

### Your Library

```bash
# View your liked/saved tracks
spotify library tracks

# View your saved albums
spotify library albums

# View artists you follow
spotify library artists

# Your top tracks (last 6 months by default)
spotify library top-tracks

# Your top tracks over different time windows
spotify library top-tracks --range short_term   # last 4 weeks
spotify library top-tracks --range medium_term  # last 6 months
spotify library top-tracks --range long_term    # all time

# Your top artists
spotify library top-artists --range long_term
```

### Playback *(Spotify Premium required)*

```bash
# See what's playing now
spotify playback now

# Play / pause
spotify playback play
spotify playback pause

# Skip tracks
spotify playback next
spotify playback previous

# Set volume (0–100)
spotify playback volume 80

# Toggle shuffle
spotify playback shuffle on
spotify playback shuffle off

# Set repeat mode
spotify playback repeat track
spotify playback repeat context
spotify playback repeat off

# View your queue
spotify playback queue

# List available devices
spotify playback devices

# Transfer playback to a different device
spotify playback transfer DEVICE_ID
```

### Raw JSON output

Every command supports `--json` for pipe-friendly output — useful for scripting or passing data to other tools:

```bash
spotify playlists list --json | jq '.[].name'
spotify playlists show PLAYLIST_ID --json
spotify search tracks "Drake" --json
```

---

## MCP Setup — Chat with your Spotify via Claude Desktop

The MCP (Model Context Protocol) server lets you control your Spotify by talking to Claude in natural language. No terminal required after the one-time setup.

### What you can say to Claude

> *"List all my playlists"*
>
> *"Create a new private playlist called Late Night Drives"*
>
> *"Add Blinding Lights by The Weeknd to my workout playlist"*
>
> *"Deduplicate my Punjabi playlist"*
>
> *"Merge my two summer playlists into one, skip duplicates"*
>
> *"What are my top artists of all time?"*
>
> *"What's playing right now?"*

### Setup

**1. Make sure you've completed Steps 1–3 above** (app created, CLI installed, authenticated).

**2. Find or create the Claude Desktop config file:**

```bash
mkdir -p ~/Library/Application\ Support/Claude
```

**3. Open `~/Library/Application Support/Claude/claude_desktop_config.json`** in any text editor and add the following. If the file already exists with other MCP servers, just add the `"spotify"` block inside `"mcpServers"`.

```json
{
  "mcpServers": {
    "spotify": {
      "command": "/opt/homebrew/bin/uv",
      "args": [
        "run",
        "--directory",
        "/path/to/spotify-cli-macos",
        "spotify-mcp"
      ]
    }
  }
}
```

Replace `/path/to/spotify-cli-macos` with the actual path where you cloned the repo.

> **Tip:** Run `which uv` in your terminal to get the correct `uv` path for your machine.

**4. Restart Claude Desktop.**

You'll see a tools icon (🔧) appear in the chat input bar — that means Claude can now see and call your Spotify tools.

### Available MCP tools

| Tool | What it does |
|---|---|
| `list_playlists` | Returns all your playlists with IDs and track counts |
| `get_playlist_tracks` | Returns every track in a playlist |
| `create_playlist` | Creates a new playlist |
| `add_tracks_to_playlist` | Adds tracks to a playlist |
| `remove_tracks_from_playlist` | Removes tracks from a playlist |
| `rename_playlist` | Renames a playlist |
| `update_playlist_description` | Updates a playlist's description |
| `dedupe_playlist` | Removes duplicate tracks |
| `merge_playlists` | Merges one playlist into another |
| `search_tracks` | Searches for tracks |
| `search_artists` | Searches for artists |
| `get_saved_tracks` | Returns your liked songs |
| `get_top_tracks` | Returns your most-played tracks |
| `get_top_artists` | Returns your most-played artists |
| `get_now_playing` | Returns the currently playing track |
| `get_devices` | Lists available playback devices |

---

## Auth commands reference

```bash
# Log in (first-time setup)
spotify auth login --client-id YOUR_CLIENT_ID

# Check authentication status
spotify auth status

# Log out (removes tokens from Keychain)
spotify auth logout
```

---

## How it works

```
You
 │
 ├── Terminal  ──►  spotify CLI  ──┐
 │                                 ├──►  Spotify API
 └── Claude Desktop  ──►  MCP  ───┘
```

1. **Auth**: On first login, a browser window opens to Spotify's authorization page. After you approve, Spotify redirects back to a local server running on `127.0.0.1:8888`. The CLI catches the auth code, exchanges it for tokens, and stores them in your macOS Keychain. Your Spotify password is never stored — only short-lived access tokens and a refresh token.

2. **Auto-refresh**: Access tokens expire after 1 hour. The client checks the expiry before every request and silently refreshes using the stored refresh token — you never have to log in again.

3. **CLI mode**: Typer parses your commands, calls the appropriate API functions, and renders the output using Rich tables in your terminal.

4. **MCP mode**: `spotify-mcp` starts a stdio MCP server. Claude Desktop connects to it and can call any of the 16 registered tools directly when you ask it to do something Spotify-related. Claude handles all the reasoning — it figures out which tools to call, in what order, to fulfill your request.

---

## Project structure

```
spotify_cli/
├── main.py              # CLI entry point
├── mcp_server.py        # MCP server (16 FastMCP tools)
├── api/
│   ├── client.py        # httpx client with auto token refresh
│   ├── playlists.py     # playlist endpoints
│   ├── search.py        # search endpoints
│   ├── playback.py      # playback control endpoints
│   └── library.py       # saved items, top tracks/artists
├── auth/
│   ├── flow.py          # OAuth 2.0 PKCE flow
│   └── token.py         # macOS Keychain token storage
├── commands/            # Typer command handlers
└── output/
    └── formatters.py    # Rich tables and display helpers
```

---

## Contributing

PRs welcome. A few things to know:

- Python 3.12+ required
- Use `uv` for all package management — never `pip` directly
- Lint before submitting: `uv run ruff check --fix .`
- The Spotify API changed significantly in February 2026 — see `CLAUDE.md` for details on the breaking changes already handled in this codebase

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Built by <a href="https://github.com/Kartik-007">Kartik</a>
  &nbsp;·&nbsp;
  <a href="https://x.com/ContextLTD">
    <img src="https://img.shields.io/badge/X-000000?style=flat-square&logo=x&logoColor=white" />
  </a>
  &nbsp;·&nbsp;
  <a href="https://linkedin.com/in/kartik-mehra-464108224">
    <img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" />
  </a>
</p>
