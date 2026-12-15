"""New C shell with integral flexures. Run with uv run --project .agents/skills/am --with shapely shell/top_curve.py."""
import json
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, JoinType, Manifold
from manifold3d import Mesh64
from shapely.affinity import scale
from shapely.geometry import Point, Polygon, box

from top_blank import (
    AX, AY, FRONT, FRONT_R, FRONT_SEAT, REAR_SEAT, HALF, REAR_R, SPLIT, THICKNESS, TOP, WALL,
    cylinder, outline, pair, plungers, rect, reset, screw_seats,
    usb_opening, wheel_opening,
)
from assembly import CURVE_SHAFT_R, merge
from curve_hinges import BASE, THICK, hinges

BORE_R = CURVE_SHAFT_R + .1

BALL_Y = -6.9
CROWN = TOP + 1.5
GAP = 0.5
HALF_DIVIDER = 0.75 + GAP
KEY_RADIUS = 28.966  # Before corner smoothing; the finished ring is narrower.
TIP_SUM = 40.25 - 49.6
SEAT_FILLET = 1.5 + .205  # The clean bottom lip's seat fillet plus its fit.
STOP_TRAVEL = .7
# Right-side key-edge points (x, y, outward normal) of the overtravel tabs, three around each plunger.
STOPS = [
    (24.31, 20.24, .89, -.46), (1.27, 25.33, -1, -.04), (18.19, 15.64, -.55, -.83),
    (27.76, 21.63, -.91, .41), (24.88, 7.81, -.86, -.51), (36.33, -5.65, 0, -1),
    (32.30, -8.17, -.04, 1), (22.68, -28.67, -.79, -.61), (31.95, -44.18, -.90, -.43),
    (27.02, -37.63, .85, .53), (20.34, -30.22, .54, .84), (1.32, -46.98, -.99, -.11),
]
# Tabs under the low outer key corners, with how far the cavity ceiling drops around them to carry them.
CORNER_STOPS = [((40.92, -44.53, .89, -.45), 1.05), ((38.33, 38.19, .57, .82), .6)]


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
    radius = BORE_R + 1.2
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
    seat = cylinder(0, 0, radius, 11.4, BASE+THICK) + support - cylinder(0, 0, BORE_R, 11, 18)
    return pair(seat.translate([AX, AY, 0]))


def cavity():
    x, y = np.meshgrid(np.linspace(-46, 46, 369), np.linspace(-55, 50, 421))
    a = np.abs(x)
    # Flush with the leaves except over the front switches, the front components and USB-C.
    switches = smoothstep((a-7)/2)*smoothstep((23-a)/2)*smoothstep((y-15.5)/2)*smoothstep((26-y)/2)
    front = smoothstep((y-25)/4)*smoothstep((40-y)/4)*smoothstep((38-a)/7)
    z = BASE + (16.86-BASE)*(switches+front)
    z += (18.48-BASE)*smoothstep((y-28)/13)*smoothstep((12-a)/5)
    z -= 1.42*smoothstep((-y-44)/9)
    for (cx, cy, *_), drop in CORNER_STOPS:
        z -= drop*smoothstep((3.5-np.hypot(a-cx, y-cy))/2)

    vertices = np.c_[x.ravel(), y.ravel(), z.ravel()]
    count, stride = len(vertices), x.shape[1]
    grid = np.arange(count).reshape(x.shape)
    edge = np.r_[grid[0, :-1], grid[:-1, -1], grid[-1, :0:-1], grid[:0:-1, 0]]
    nxt = np.roll(edge, -1)
    k = grid[:-1, :-1].ravel()
    ceiling = np.vstack([np.c_[k, k+1, k+1+stride], np.c_[k, k+1+stride, k+stride]])
    faces = np.vstack([ceiling, np.c_[edge, edge+count, nxt+count],
                       np.c_[edge, nxt+count, nxt], ceiling[:, ::-1]+count])
    mesh = Manifold(Mesh64(np.vstack([vertices, vertices*[1, 1, 0]]), faces.astype(np.uint64)))
    return mesh.simplify(.0005) ^ outline(WALL).extrude(23)


def underside(v):
    def soft(t):
        return (t + np.hypot(t, .12))*.5

    x, y, z = v.T
    lift = soft(18.2-z) - soft(17.2-z)
    mask = np.maximum(smoothstep((-y-39)/4), smoothstep((abs(x)-33)/5)*smoothstep((37-y)/6))
    mask = np.maximum(mask, smoothstep((5.6-np.hypot(abs(x)-AX, y-AY))/2))
    return np.c_[x, y, z+lift*mask]


def seat_fillets(top):
    """Screw seats closed into the wall with concave fillets, as the bearing webs join it."""
    rings = []
    for x, y, radius in (FRONT_SEAT, REAR_SEAT):
        seat = Section.circle(radius, 180).translate([x, y])
        solid = seat + (outline(WALL-.5) - outline(WALL))
        joined = solid.offset(SEAT_FILLET, JoinType.Round).offset(-SEAT_FILLET, JoinType.Round)
        rings.append(joined ^ seat.offset(2*SEAT_FILLET, JoinType.Round) - seat.offset(-1, JoinType.Round))
    return pair(Section.batch_boolean(rings, am.OpType.Add).extrude(top-SPLIT).translate([0, 0, SPLIT]))


def stops(inner, openings):
    """Frame tabs 1 mm under the key edges, STOP_TRAVEL below the key backs; beyond the key slots they rise
    into the frame."""
    tabs = [rect(-1, -1, 2, 2).rotate(np.degrees(np.arctan2(ny, nx))).translate([x, y])
            for x, y, nx, ny in STOPS + [stop for stop, _ in CORNER_STOPS]]
    prism = Section.batch_boolean(tabs, am.OpType.Add).extrude(12).translate([0, 0, 13])
    return pair(prism ^ (inner.translate([0, 0, -STOP_TRAVEL]) + (inner - openings)))


def components():
    top = roof()
    inner = top.translate([0, 0, -THICKNESS]).warp_batch(underside)
    bore = Section([[(0, 12), (25.2, 12), (26.065, 16.8), (26.91, TOP),
                     (27.3, 22.3), (0, 22.3)]]).revolve(480).translate([0, BALL_Y, 0])
    pads = keys()
    openings = pads.offset(GAP, JoinType.Round).extrude(12).translate([0, 0, 13])
    buttons = ((top - inner) ^ pads.extrude(12).translate([0, 0, 13])) + plungers(TOP)
    hollow = cavity()
    skin = reset(top - hollow - usb_opening() - pair(wheel_opening()))
    skin = skin - bore - openings + (stops(inner, openings) - hollow - bore)
    frame = skin - pair(cylinder(AX, AY, BORE_R, 15, 17.95)) + bearings() + screw_seats(13) + seat_fillets(13)
    return {"Frame": frame, "Keys": buttons}


if __name__ == "__main__":
    parts = components()
    for label, count in (("Frame", 1), ("Keys", 8)):
        assert parts[label].status().name == "NoError" and len(parts[label].decompose()) == count
    leaves, plan = hinges(parts["Frame"], parts["Keys"])
    shell = merge([*parts.values(), *leaves.values()])
    assert shell.status().name == "NoError" and len(shell.decompose()) == 1
    output = Path(__file__).with_name("curve_flexures")
    am.export(leaves, output / "hinges.3mf")
    (output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    am.export({"top_curve_0": shell}, Path(__file__).with_suffix(".3mf"))
