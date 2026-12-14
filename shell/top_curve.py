"""New C frame and eight loose keys. Run with uv run --project .agents/skills/am --with shapely shell/top_curve.py."""
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, JoinType, Manifold
from manifold3d import Mesh64
from shapely.affinity import scale
from shapely.geometry import Point, Polygon, box

from top_blank import (
    AX, AY, FRONT, FRONT_R, HALF, REAR_R, SPLIT, THICKNESS, TOP, WALL,
    cylinder, outline, pair, plungers, rear_lip_clearance, rect, reset, screw_seats,
    usb_opening, wheel_opening,
)
from assembly import CURVE_SHAFT_R

BALL_Y = -6.9
CROWN = TOP + 1.5
GAP = 0.5
HALF_DIVIDER = 0.75 + GAP
KEY_RADIUS = 28.966  # Before corner smoothing; the finished ring is narrower.
TIP_SUM = 40.25 - 49.6


def bezier(points, count=101):
    t = np.linspace(0, 1, count)[:, None]
    u, v, w, z = points
    return (1-t)**3*u + 3*(1-t)**2*t*v + 3*(1-t)*t*t*w + t**3*z


def smoothstep(t):
    s = np.clip(t, 0, 1)
    return s**3 * (10 - 15*s + 6*s*s)


def soften(shape, width):
    ring = shape.exterior
    n = int(np.ceil(ring.length / .055))
    points = np.array([ring.interpolate(j/n, normalized=True).coords[0] for j in range(n)])
    count = round(n * width / ring.length)
    kernel = np.hanning(2*count + 1)
    padded = np.pad(points, ((count, count), (0, 0)), mode="wrap")
    return Polygon(np.stack([np.convolve(line, kernel/kernel.sum(), mode="valid") for line in padded.T], axis=1))


def key_outline():
    top = bezier([[30.15, 40.25], [38.4, 40.25], [42.15, 37.2], [42.15, 29.5]], 141)
    lower = top[::-1]*[1, -1] + [0, TIP_SUM]
    right = Polygon([(0, 40.25), *top, *lower, (0, -49.6)])
    ring = Point(0, BALL_Y).buffer(KEY_RADIUS, 96)
    return (right - ring).intersection(box(HALF_DIVIDER, -55, 45, 45))


def key_regions():
    upper = bezier([[18.5, 10], [26, 17], [31.6, 32], [31.6, 43]])
    lower = bezier([[13, -22], [24.5, -31], [31.6, -39], [31.6, -49.6]])
    y = np.linspace(-22, -52, 241)
    weight = smoothstep((-y-31)/13)
    x = np.interp(-y, -lower[:, 1], lower[:, 0]) * (1-weight)
    x += np.interp(TIP_SUM-y, upper[:, 1], upper[:, 0]) * weight
    front = Polygon([(0, 10), *upper, (0, 43)])
    rear = Polygon([(0, -22), *np.c_[x, y], (0, -52)])
    return [front, box(0, BALL_Y, 55, 55)-front, box(0, -60, 55, BALL_Y)-rear, rear]


def keys():
    band = key_outline()
    sections = []
    for region in key_regions():
        shape = soften(band.intersection(region.buffer(-HALF_DIVIDER)), 5.2).simplify(.001)
        for part in (shape, scale(shape, xfact=-1, origin=(0, 0))):
            points = np.asarray(part.exterior.coords[:-1])
            sections.append(Section([points if part.exterior.is_ccw else points[::-1].copy()]))
    return Section.batch_boolean(sections, am.OpType.Add)


def boundary(dx, dy, offset):
    """Distance from the ball axis to the inset rounded shell along each ray."""
    lo, hi = np.full_like(dx, 25.), np.full_like(dx, 85.)
    for _ in range(36):
        t = (lo+hi)/2
        x, y = np.abs(t*dx), t*dy + BALL_Y
        a = x - np.where(y > 0, HALF-FRONT_R, AX)
        b = np.where(y > 0, y-(FRONT-FRONT_R), AY-y)
        outside = np.hypot(a.clip(0), b.clip(0)) > np.where(y > 0, FRONT_R, REAR_R) - offset
        lo, hi = np.where(outside, lo, t), np.where(outside, t, hi)
    return (lo+hi)/2


def roof():
    angles = np.arange(720)*np.pi/360
    dx, dy = np.cos(angles), np.sin(angles)
    outer = boundary(dx, dy, 0)
    fillet = .42 + .78*(1-np.clip((dy-.85)/.14, 0, 1))**2
    edge = boundary(dx, dy, fillet)
    blend = smoothstep((np.abs(edge*dx)-9.4)/(24-9.4))
    drop = np.where(dy > 0, 1.5+(2-dy)*blend, 3.5-dy)
    rings = []

    def height(r):
        return CROWN - drop*np.maximum(0, (r-27.65)/(edge-27.65))**2

    def ring(r, z):
        rings.append(np.c_[r*dx, r*dy + BALL_Y, np.broadcast_to(z, dx.shape)])

    ring(24, CROWN)
    for t in np.linspace(0, 1, 73):
        r = 27.65 + (edge-27.65)*t
        ring(r, height(r))
    for a in np.linspace(0, np.pi/2, 19)[1:]:
        r = edge + (outer-edge)*np.sin(a)
        ring(r, height(r)-fillet*(1-np.cos(a)))
    ring(outer, SPLIT+.6)
    ring(boundary(dx, dy, .6), SPLIT)

    vertices = np.vstack(rings)
    n = len(angles)
    k = len(vertices)-n
    i = np.arange(k)
    j = np.where(i%n == n-1, i+1-n, i+1)
    a = np.arange(n)
    b = (a+1)%n
    faces = np.vstack([
        np.c_[i, i+n, j+n], np.c_[i, j+n, j],
        np.c_[a, b, np.full(n, len(vertices))], np.c_[a+k, np.full(n, len(vertices)+1), b+k],
    ])
    vertices = np.vstack([vertices, [0, BALL_Y, CROWN], [0, BALL_Y, SPLIT]])
    return Manifold(Mesh64(vertices, faces.astype(np.uint64)))


def bearings():
    bore = CURVE_SHAFT_R + .1
    radius = bore + 1.2
    hub = Section.circle(radius, 180)
    width, fillet = 2.6, 1.8
    inner_r = REAR_R - WALL
    corner = rect(-20, 0, 20, 20).offset(inner_r, JoinType.Round, 360)
    arm = rect(0, -width/2, REAR_R, width)
    ribs = hub
    for angle in (-112.5, -45, 22.5):
        ribs += arm.rotate(angle)
    openings = corner.offset(.005, JoinType.Round) - ribs
    openings = openings.offset(-fillet, JoinType.Round, 180).offset(fillet, JoinType.Round, 180)
    # Carry the full fillets into the wall rather than ending them at its inner face.
    stock = ribs.offset(2*fillet, JoinType.Round) ^ corner.offset(.55, JoinType.Round)
    web = stock - openings
    support = web.extrude(2.4).translate([0, 0, 12.05])
    seat = cylinder(0, 0, radius, 11.4, 16.55) + support - cylinder(0, 0, bore, 11, 17)
    return pair(seat.translate([AX, AY, 0]))


def components():
    top = roof()
    inner = top.translate([0, 0, -THICKNESS])
    bore = Section([[(0, 12), (25.2, 12), (26.065, 16.8), (26.91, TOP),
                     (27.3, 22.3), (0, 22.3)]]).revolve(480).translate([0, BALL_Y, 0])
    upper = top - (inner ^ outline(WALL).extrude(24))
    upper -= rear_lip_clearance()
    frame = reset(upper - usb_opening() - pair(wheel_opening())) - bore
    pads = keys()
    openings = pads.offset(GAP, JoinType.Round).extrude(12).translate([0, 0, 13])
    buttons = (top - inner - bore) ^ pads.extrude(12).translate([0, 0, 13])
    return {"Frame": frame - openings, "Keys": buttons, "Bearing": bearings(),
            "Pins": plungers(CROWN-THICKNESS+.5), "M2": screw_seats(13, 13)}


def model():
    parts = components()
    return {"Frame": parts["Frame"] + parts["Bearing"] + parts["M2"],
            "Keys": parts["Keys"] + parts["Pins"]}


if __name__ == "__main__":
    parts = model()
    for label, count in (("Frame", 1), ("Keys", 8)):
        assert parts[label].status().name == "NoError" and len(parts[label].decompose()) == count
    am.export(parts, Path(__file__).with_suffix(".3mf"))
