import time

from manifold3d import Manifold

_last = time.perf_counter()


def lap(message):
    """Print the seconds since the previous lap (or the import of am) and the message."""
    global _last
    now = time.perf_counter()
    print(f"{now - _last:8.2f}s  {message}", flush=True)
    _last = now


def report(parts):
    """Print bounds, volume, triangle and body count of a Manifold or {label: Manifold}."""
    if isinstance(parts, Manifold):
        parts = {"model": parts}
    for label, part in parts.items():
        x0, y0, z0, x1, y1, z1 = part.bounding_box()
        print(
            f"{label}: {x1 - x0:.3f} x {y1 - y0:.3f} x {z1 - z0:.3f} mm"
            f" from ({x0:.3f}, {y0:.3f}, {z0:.3f})"
            f" · volume {part.volume():.3f} mm3 · {part.num_tri()} tris"
            f" · {len(part.decompose())} bodies · {part.status().name}",
            flush=True,
        )
