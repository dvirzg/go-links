"""Local HTTP server: redirects for /<name>, manager UI at / and /settings, API at /api/links."""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote

from golinks.manager_html import MANAGER_HTML
from golinks.store import delete_link, get, list_links, set_link


def _path_segments(path: str) -> list[str]:
    return [p for p in path.split("?")[0].strip("/").split("/") if p]


def _redirect_handler(port: int) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            segs = _path_segments(self.path)
            first = segs[0] if segs else ""
            if first in ("", "settings"):
                self._send_html(MANAGER_HTML)
                return
            if first == "api" and len(segs) >= 2 and segs[1] == "links":
                if len(segs) == 2:
                    self._send_json(list_links())
                    return
                self.send_response(404)
                self.end_headers()
                return
            url = get(first)
            if url:
                self.send_response(302)
                self.send_header("Location", url)
                self.end_headers()
            else:
                self.send_response(404)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"not found")

        def do_POST(self):
            segs = _path_segments(self.path)
            if segs == ["api", "links"]:
                length = self.headers.get("Content-Length")
                body = self.rfile.read(int(length)) if length else b""
                try:
                    data = json.loads(body)
                    name = (data.get("name") or "").strip()
                    url = (data.get("url") or "").strip()
                    if not name or not url:
                        self._api_error(400, "name and url required")
                        return
                    set_link(name, url)
                    self.send_response(201)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(list_links()).encode())
                except json.JSONDecodeError:
                    self._api_error(400, "invalid json")
                return
            self.send_response(404)
            self.end_headers()

        def do_DELETE(self):
            segs = _path_segments(self.path)
            if len(segs) == 3 and segs[0] == "api" and segs[1] == "links":
                name = unquote(segs[2])
                if delete_link(name):
                    self.send_response(204)
                    self.end_headers()
                else:
                    self._api_error(404, "not found")
                return
            self.send_response(404)
            self.end_headers()

        def _send_html(self, html: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))

        def _send_json(self, data: dict) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())

        def _api_error(self, code: int, message: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": message}).encode())

        def log_message(self, format, *args):
            print(f"[{self.log_date_time_string()}] {format % args}")

    return Handler


def run(host: str = "127.0.0.1", port: int = 8080) -> None:
    handler = _redirect_handler(port)
    with HTTPServer((host, port), handler) as httpd:
        print(f"golinks at http://{host}:{port}  (go/ = manager, go/settings = settings, go/<name> = redirect)")
        httpd.serve_forever()
