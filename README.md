# golinks

Local go/slash links: short names that redirect to URLs. Data stays on your machine; works with any browser. Runs on Windows, macOS, and Linux (stdlib and pathlib only).

## Setup

1. Install with uv (from repo root):

   ```bash
   uv sync
   ```

2. Optional: add `127.0.0.1 go` to your hosts file so you can open `http://go:8080/<name>` in the address bar (on Windows: `C:\Windows\System32\drivers\etc\hosts`).

## Usage

- **Add a link:** `golinks add <name> <url>`  
  Example: `golinks add docs https://docs.example.com`
- **List links:** `golinks list`
- **Run server:** `golinks serve` (default port 8080; use `-p` to change)
- **Resolve in shell:** `golinks resolve <name>` prints the URL (exit 1 if missing)

Links are stored in `~/.config/golinks/links.json` (or `%USERPROFILE%\.config\golinks\links.json` on Windows).

## Web manager

With the server running, open in any browser:

- **go/** or **http://localhost:8080/** – home: list links, “Go” opens the redirect.
- **go/settings** or **http://localhost:8080/settings** – add links and delete existing ones.

No build step; single HTML page with vanilla JS.

## Flow

1. Run `golinks serve` (e.g. in a terminal or as a background service).
2. In the browser, go to `http://localhost:8080/` for the manager or `http://localhost:8080/docs` for a redirect (or `http://go:8080/...` if you set up the hosts entry).
3. Redirects respond with 302 to the stored URL.
