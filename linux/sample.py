from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import threading
import time


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/health" else 404)
        self.end_headers()


with HTTPServer(("127.0.0.1", 8766), Handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    while True:
        Path("/var/lib/shm-sample/heartbeat").touch()
        time.sleep(5)
