"""Regenerate the shell and hinges: uv run --project .agents/skills/am --with shapely shell/top_case.py"""
import json
from pathlib import Path

import am
import numpy as np
import shapely as sh
from am import Manifold
from am.mesh import triangles
from manifold3d import Mesh64
from scipy.spatial import Delaunay, cKDTree

SHELL = Path(__file__).parent
Z, WIDTH, THICKNESS, RADIUS = 16.95, 1.0, 0.7, 1.0

# Each pair: common direction, then (frame end, signed direction multiplier) twice.
PAIRS = {
    "top": [
        ((0.135, 1), ((4.4, 19.45), 17.75), ((13.5, 45.4), -21.75)),
        ((0.18, 1), ((17.1025, 13.625), 18.625), ((25.5, 45.4), -21.54)),
    ],
    "side_up": [
        ((6, 17), ((31.7, -8), 0.9), ((42.6, 15.15), -1.1)),
        ((1, 0.5), ((22.6, 20.6), 15.6), ((43, 21.4), -15)),
    ],
    "side_low": [
        ((7.5, -16), ((30, -8), 0.92), ((42.7, -28), -1.025)),
        ((1, -0.3125), ((20, -24.6), 16), ((43, -35), -16.32)),
    ],
    "bottom": [
        ((0.9, 1), ((0.8, -49), 12), ((15, -29.5), -13.1)),
        ((1, -3.4), ((16.3, -28.25), 4.35), ((25.05, -49), -4.25)),
    ],
}


def flatten_sides(frame):
    mesh = frame.to_mesh64()
    vertices = mesh.vert_properties[:, :3].copy()
    faces = mesh.tri_verts.copy()
    for i in np.flatnonzero(abs(vertices[:, 0]) > 45.15001):
        target = vertices[i].copy()
        target[0] = np.sign(target[0]) * 45.15
        j = np.argmin(np.linalg.norm(vertices - target, axis=1))
        assert np.linalg.norm(vertices[j] - target) < 1e-5
        faces[faces == i] = j
    faces = faces[(faces != np.roll(faces, 1, axis=1)).all(1)]
    return Manifold(Mesh64(vertices, faces))


def cutter(xy, z):
    """Solid above a sampled cutting surface, closed along its convex hull."""
    mesh = Delaunay(xy)
    tri = mesh.simplices
    n = len(xy)
    a, b = mesh.convex_hull.T
    dx, dy = (xy[b] - xy[a]).T
    cx, cy = (xy.mean(0) - xy[a]).T
    reverse = dx * cy < dy * cx
    a, b = np.where(reverse, b, a), np.where(reverse, a, b)
    faces = np.vstack([tri[:, ::-1], tri + n, np.c_[a, b, b+n], np.c_[a, b+n, a+n]])
    vertices = np.vstack([np.c_[xy, z], np.c_[xy, np.full(n, 35.)]])
    solid = Manifold(Mesh64(vertices, faces.astype(np.uint64)))
    assert solid.status().name == "NoError"
    return solid


def chamfer(button):
    rim = max(map(sh.Polygon, button.project().to_polygons()), key=lambda p: p.area).simplify(.003)
    offsets = (-.06, .025, .25, .5, .6, .95)
    rings = [sh.get_coordinates(rim.buffer(-r).exterior.segmentize(.17)) for r in offsets]
    xy = np.unique(np.round(np.vstack(rings), 5), axis=0)
    points = sh.points(xy)
    distance = sh.distance(points, rim.exterior) * np.where(sh.contains(rim, points), 1, -1)
    inside = distance > 0
    inner = xy[inside]
    z = np.empty(len(xy))
    z[inside] = [am.line(button, x=x, y=y)[-1][1] for x, y in inner]
    z[~inside] = z[inside][cKDTree(inner).query(xy[~inside])[1]]
    cap = z + distance - .5
    cap[distance > .8] = 30
    return button - cutter(xy, cap)


def lower_frame(frame):
    top = frame.bounding_box()[5] - 2
    grid = np.arange(-49, 50, .26)
    xy = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)
    radius = np.linalg.norm(xy - [0, -7.5], axis=1)
    cap = top - .004 * np.maximum(0, radius - 30)**2
    cap += .04 * np.maximum(0, radius - 39)**2
    cap[radius > 46] = 30

    # Blend into the ribs using a local estimate of the original upper surface.
    vertices, tri, normals, _ = triangles(frame)
    upper = (normals[:, 2] > .78) & (vertices[tri, 2].max(1) > 19.7)
    centers = vertices[tri[upper]].mean(1)
    slopes = -normals[upper, :2] / normals[upper, 2:]
    blend = (radius > 29) & (radius < 46)
    points = xy[blend]
    distances, idx = cKDTree(centers[:, :2]).query(points, 12)
    z = centers[idx, 2] + ((points[:, None] - centers[idx, :2]) * slopes[idx]).sum(2)
    weights = 1 / (.15 + distances**2)**2
    diff = (z * weights).sum(1) / weights.sum(1) - cap[blend]
    width = .52
    u = np.clip((-diff - width) / .6, 0, 1)
    cap[blend] -= np.where(diff >= -width, np.maximum(0, width - diff)**2 / (4 * width),
                           -diff * (1 - u*u*(3 - 2*u)))
    return frame - cutter(xy, cap)


def trim_ring(frame):
    floor, rib = 16.8, 15.2754
    ring = Manifold.cylinder(floor, 28.6, circular_segments=360).translate([0, -6.9, 0])
    u = np.linspace(0, 1, 51)
    curve = np.column_stack([28.6 + 5*u, floor - (floor - rib)*u**2*(3 - 2*u)])
    profile = np.vstack([[28, 14], [33.6, 14], curve[::-1], [28, floor]])
    blend = am.CrossSection([profile - [0, floor]]).extrude(4)
    blend = blend.rotate([90, 0, 0]).translate([0, -5.5, floor])
    # Snap the end of the sampled blend to the rib after CrossSection rounding.
    blend = blend.warp(lambda p: (p[0], p[1], rib if abs(p[2] - rib) < 1e-6 else p[2]))
    return frame - (ring + (blend + blend.mirror([1, 0, 0])))


def overtravel_stops(frame):
    outer = Manifold.cube([3, 2.5, 1.2]).translate([0, -1.25, 16.8])
    outer = outer.rotate([0, 0, -20]).translate([24.02963, 20.310135, 0])
    raised = (frame ^ outer).translate([0, 0, .4])

    profile = [(-2.6, 17), (2.6, 17), (2.6, 17.8), (2, 18.4), (-2, 18.4), (-2.6, 17.8)]
    block = am.CrossSection([profile]).extrude(2.35).translate([0, 0, -1.175]).rotate([90, 0, 0])
    side = block.rotate([0, 0, 90]).translate([37.8, -8.0483, 0])
    stem = Manifold.cube([1.9, 2.35, 1.9], True).translate([0, 0, 17.95])
    center = (block + stem).translate([0, -38.53, 0])
    return [raised, raised.mirror([1, 0, 0]), side, side.mirror([1, 0, 0]), center]


def leaf(frame, base, root, delta):
    length = np.linalg.norm(delta)
    axis = delta / length
    angle = np.degrees(np.arctan2(*delta[::-1]))
    beam = Manifold.cube([length, WIDTH, THICKNESS]).translate([0, -WIDTH / 2, Z])
    beam = beam.rotate([0, 0, angle]).translate([*root, 0])
    if root[0] > 42 and abs(axis[0]) < 0.5:
        # Close the acute slot at the side wall up to a 0.6 mm opening.
        normal = np.array([abs(axis[1]), -axis[0] * np.sign(axis[1])])
        depth = (root[0] + normal[0] * WIDTH / 2 - 41.4) / -axis[0]
        corner = root + depth * axis
        outer = corner + normal * ((42.1 - corner[0]) / normal[0])
        beam += Manifold.hull_points([[*xy, z] for xy in (root, corner, outer)
                                      for z in (Z, Z + THICKNESS)])
    tip = root + delta
    top = am.line(base, x=tip[0], y=tip[1])[-1][1] - 0.8
    post = Manifold.cylinder(top - Z, RADIUS).translate([*tip, Z])
    joint = beam ^ frame
    assert len(joint.decompose()) == 1 and (post ^ base).volume() > 0 and (post ^ frame).is_empty()
    depth = joint.translate([-root[0], -root[1], 0]).rotate([0, 0, -angle]).bounding_box()[3]
    eb = tip - RADIUS * axis
    ef = root + depth * axis
    free = length - RADIUS - depth
    assert free >= 12
    return beam + post, eb, ef, free


def main():
    base = am.load(SHELL / "top_case_base.3mf")["top_case_0"]
    frame, *buttons = sorted(base.decompose(), key=lambda m: -m.volume())
    hinges, plan = {}, []
    for name, pairs in PAIRS.items():
        for direction, first, second in pairs:
            for root, scale in (first, second):
                delta = np.array(direction) * scale
                shape, eb, ef, free = leaf(frame, base, root, delta)
                for side, sign in (("R", 1), ("L", -1)):
                    hinges[f"hinge_{len(plan)}"] = shape if sign == 1 else shape.mirror([1, 0, 0])
                    plan.append(dict(btn=name + side, eb=(eb * [sign, 1]).tolist(),
                                     ef=(ef * [sign, 1]).tolist(), free=free))
    stops = overtravel_stops(frame)
    frame = trim_ring(lower_frame(flatten_sides(frame)))
    buttons = [chamfer(b) for b in buttons]
    case = Manifold.batch_boolean([frame, *buttons, *hinges.values(), *stops], am.OpType.Add)
    assert case.status().name == "NoError" and len(case.decompose()) == 1
    am.export({"top_case_0": case}, SHELL / "top_case.3mf")
    am.export(hinges, SHELL / "flexures/hinges.3mf")
    (SHELL / "flexures/plan.json").write_text(json.dumps(plan, indent=1) + "\n")


if __name__ == "__main__":
    main()
