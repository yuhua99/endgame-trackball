import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from manifold3d import Manifold

from am.mesh import triangles
from am.snapshot import COLORS


def view(parts, port=0):
    """Serve a Manifold or {label: Manifold} at http://localhost:port (0: a free one, printed) until interrupted.

    The page turns the model (mm, Z up, am's coordinates); a click on a part pins a note there, and its buttons
    copy the notes as text (label, point, normal, view direction) or the view as a PNG for the person to paste back.
    """
    if isinstance(parts, Manifold):
        parts = {"part": parts}
    meshes, index = [], []
    for k, (label, part) in enumerate(parts.items()):
        v, t, _, _ = triangles(part)
        meshes.append(v.astype("<f4").tobytes() + t.astype("<u4").tobytes())
        index.append({"label": str(label), "color": "#%02x%02x%02x" % COLORS[k % len(COLORS)], "verts": len(v), "tris": len(t)})
    routes = {"/parts.json": json.dumps(index).encode(), **{f"/mesh/{k}": m for k, m in enumerate(meshes)}}

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path not in routes:
                return super().do_GET()
            self.send_response(200)
            self.send_header("Content-Length", str(len(routes[self.path])))
            self.end_headers()
            self.wfile.write(routes[self.path])

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=Path(__file__).parent / "viewer"))
    print(f"view: http://localhost:{server.server_address[1]}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
