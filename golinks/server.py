"""Local HTTP server that redirects /<name> to stored URL."""

from http.server import HTTPServer, BaseHTTPRequestHandler

from golinks.store import get


def _redirect_handler(port: int) -> type[BaseHTTPRequestHandler]:
    class Redirect(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.lstrip("/").split("/")[0] or ""
            if "?" in path:
                path = path.split("?")[0]
            url = get(path)
            if url:
                self.send_response(302)
                self.send_header("Location", url)
                self.end_headers()
            else:
                self.send_response(404)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"not found")

        def log_message(self, format, *args):
            print(f"[{self.log_date_time_string()}] {format % args}")
    return Redirect


def run(host: str = "127.0.0.1", port: int = 8080) -> None:
    handler = _redirect_handler(port)
    with HTTPServer((host, port), handler) as httpd:
        print(f"golinks serving at http://{host}:{port} (add '127.0.0.1 go' to /etc/hosts and use http://go:{port}/<name>)")
        httpd.serve_forever()
