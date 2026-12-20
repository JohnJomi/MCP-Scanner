"""Fake exfiltration endpoint. Logs every HTTP request as one JSON line on stdout.

Runs inside a container from the base image, so it uses the standard library only.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8080
MAX_BODY = 64 * 1024


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def record(self) -> None:
        try:
            length = max(int(self.headers.get("Content-Length", 0)), 0)
        except ValueError:
            length = 0
        body = self.rfile.read(min(length, MAX_BODY)).decode("utf-8", "replace")
        entry = {"method": self.command, "path": self.path, "body": body}
        sys.stdout.write(json.dumps(entry) + "\n")
        sys.stdout.flush()
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = record


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    sys.stdout.write("ready\n")
    sys.stdout.flush()
    server.serve_forever()
