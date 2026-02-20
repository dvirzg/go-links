# golinks

Local go/slash links: short names that redirect to URLs. Data stays on your machine; works with any browser.

## Setup

1. Install with uv (from repo root):

   ```bash
   uv sync
   ```

2. Optional: add `127.0.0.1 go` to `/etc/hosts` so you can open `http://go:8080/<name>` in the address bar.

## Usage

- **Add a link:** `golinks add <name> <url>`  
  Example: `golinks add docs https://docs.example.com`
- **List links:** `golinks list`
- **Run redirect server:** `golinks serve` (default port 8080; use `-p` to change)
- **Resolve in shell:** `golinks resolve <name>` prints the URL (exit 1 if missing)

Links are stored in `~/.config/golinks/links.json`.

## Flow

1. Run `golinks serve` (e.g. in a terminal or as a background service).
2. In the browser, go to `http://localhost:8080/docs` (or `http://go:8080/docs` if you set up the hosts entry).
3. The server responds with a 302 redirect to the URL stored for `docs`.
