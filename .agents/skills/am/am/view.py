import fcntl
import json
import sqlite3
import subprocess
import sys
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from manifold3d import Manifold

from am.mesh import triangles
from am.snapshot import COLORS


def server(root, port):
    with (root / "port").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0)
        saved = lock.read()
        if saved:
            conn = HTTPConnection("127.0.0.1", int(saved), timeout=2)
            try:
                conn.request("GET", "/tabs.json")
                response = conn.getresponse()
                if response.status == 200 and response.getheader("Server", "").startswith("am-view/"):
                    return int(saved)
            except (ConnectionRefusedError, ConnectionResetError):
                pass
            finally:
                conn.close()
        script = Path(__file__).with_name("view_server.py")
        process = subprocess.Popen(
            [sys.executable, str(script), str(root / "tabs.db"), str(port)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            start_new_session=True, text=True,
        )
        with process.stdout:
            ready = process.stdout.readline().strip()
        if not ready:
            raise RuntimeError(f"Could not start am viewer on port {port}")
        lock.truncate(0)
        lock.write(ready)
        return int(ready)


def view(parts, port=0, *, tab="default"):
    """Publish to a shared local viewer. Reusing a tab name replaces its model.

    Click a part to pin a note. Copy the view as PNG or feedback as text
    (tab, label, point, normal, view direction) to paste back into chat.
    """
    if isinstance(parts, Manifold):
        parts = {"part": parts}
    if not isinstance(tab, str) or not tab.strip():
        raise ValueError("tab must be a non-empty name")
    root = Path.home() / ".cache" / "am-view" / str(int(port))
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    version = uuid4().hex
    prefix = f"/model/{version}/"
    with sqlite3.connect(root / "tabs.db", timeout=30) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("CREATE TABLE IF NOT EXISTS tabs (name TEXT UNIQUE, id TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, id TEXT REFERENCES tabs ON DELETE CASCADE, content BLOB)")
        db.execute("INSERT OR REPLACE INTO tabs(rowid, name, id) VALUES "
                   "((SELECT rowid FROM tabs WHERE name=?), ?, ?)", (tab, tab, version))
        index = []
        for k, (label, part) in enumerate(parts.items()):
            v, t, _, _ = triangles(part)
            mesh = v.astype("<f4").tobytes() + t.astype("<u4").tobytes()
            db.execute("INSERT INTO files VALUES (?, ?, ?)", (prefix + str(k), version, mesh))
            index.append({"label": str(label), "color": "#%02x%02x%02x" % COLORS[k % len(COLORS)], "verts": len(v), "tris": len(t)})
        db.execute("INSERT INTO files VALUES (?, ?, ?)", (prefix + "parts.json", version, json.dumps(index)))
    url = f"http://localhost:{server(root, port)}/?tab={quote(tab, safe='')}"
    print(f"view: {url}", flush=True)
    return url
