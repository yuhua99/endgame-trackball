import json
import sqlite3
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ASSETS = Path(__file__).with_name("viewer")


class Handler(SimpleHTTPRequestHandler):
    server_version = "am-view/1"

    def __init__(self, *args):
        super().__init__(*args, directory=ASSETS)

    def respond(self, data):
        self.send_response(200)
        kind = "application/json" if isinstance(data, str) else "application/octet-stream"
        self.send_header("Content-Type", kind)
        if isinstance(data, str):
            data = data.encode()
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/tabs.json":
            with sqlite3.connect(DB) as db:
                rows = db.execute("SELECT name, id FROM tabs ORDER BY rowid").fetchall()
            return self.respond(json.dumps(rows))
        if path.startswith("/model/"):
            with sqlite3.connect(DB) as db:
                row = db.execute("SELECT content FROM files WHERE path=?", (path,)).fetchone()
            if row is None:
                return self.send_error(404)
            return self.respond(row[0])
        super().do_GET()

    def do_DELETE(self):
        if not self.path.startswith("/model/") or self.headers.get("X-Am-View") != "close":
            return self.send_error(403)
        with sqlite3.connect(DB) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("DELETE FROM tabs WHERE id=?", (self.path.removeprefix("/model/"),))
        self.respond("null")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    DB = sys.argv[1]
    server = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), Handler)
    print(server.server_port, flush=True)
    server.serve_forever()
