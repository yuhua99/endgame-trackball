import math

import numpy as np
from manifold3d import Manifold

_PLANES = {
    "x": ([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], 1),
    "y": ([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], -1),
    "z": ([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], 1),
}


def sec(part, x=None, y=None, z=None):
    """Section at one of x=, y=, z=, as a CrossSection in plane coordinates (y, z), (x, z) or (x, y)."""
    ((axis, value),) = _given(x=x, y=y, z=z)
    matrix, sign = _PLANES[axis]
    return part.transform(matrix).slice(sign * value)


def line(part, x=None, y=None, z=None):
    """Solid intervals [(start, end), ...] along the axis left free by two of x=, y=, z=."""
    fixed = dict(_given(x=x, y=y, z=z))
    assert len(fixed) == 2, "give exactly two of x=, y=, z="
    free = next(i for i, a in enumerate("xyz") if a not in fixed)
    box = part.bounding_box()
    origin = [fixed.get(a, box[free] - 1) for a in "xyz"]
    end = [fixed.get(a, box[free + 3] + 1) for a in "xyz"]
    intervals, start = [], None
    for hit in part.ray_cast(origin, end):
        p, n = hit.position[free], hit.normal[free]
        if n < 0 and start is None:
            start = p
        elif n > 0 and start is not None:
            intervals.append((start, p))
            start = None
    return intervals


def dist(a, b, search=10.0):
    """(gap, overlap volume): gap is 0 when they overlap and inf when nothing is within search."""
    overlap = (a ^ b).volume()
    if overlap > 0:
        return 0.0, overlap
    gap = a.min_gap(b, search)
    return (gap if gap < search else math.inf), overlap


def travel(part, fixed, direction, max=3.0, step=0.01, eps=1e-6):
    """How far part moves along direction before it overlaps fixed by more than eps mm3, up to max.

    Moves by the gap while the gap exceeds step, then by step, then bisects to step/100.
    Touching counts as free; a wall thinner than step can be skipped. Sliding along a touching face runs one
    boolean per step: try a coarse step first.
    """
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)

    def overlaps(t):
        return (part.translate(t * d) ^ fixed).volume() > eps

    if overlaps(0.0):
        return 0.0
    t = 0.0
    while t < max:
        gap = part.translate(t * d).min_gap(fixed, max - t)
        nxt = min(t + (gap if gap > step else step), max)
        if overlaps(nxt):
            lo, hi = t, nxt
            while hi - lo > step / 100:
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if overlaps(mid) else (mid, hi)
            return lo
        t = nxt
    return max


def diff(new, old):
    """(added, removed) as Manifolds: new minus old, old minus new."""
    return new - old, old - new


def sym(part):
    """diff of part against its mirror about X=0: what one side has that the other lacks."""
    return diff(part, part.mirror([1, 0, 0]))


def _given(**axes):
    return [(a, v) for a, v in axes.items() if v is not None]
