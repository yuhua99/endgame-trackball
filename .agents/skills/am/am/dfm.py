"""Printing check for MJF PA12 on meshes: general-practice limits, not a print shop's own."""
import numpy as np
from manifold3d import Manifold

from am.mesh import triangles
from am.probe import dist

WALL, WALL_FREE = 0.7, 1.0
GAP, GAP_DEFECT = 0.508, 0.05
CLEARANCE = 0.9
ESCAPE = 3.5
BUILD = (380, 380, 285)
WARP = 177.8
KNIFE = 45.0
MESH_ERROR = 0.02
SOURCES = {
    "wall": "hubs.com/knowledge-base/dfm-tips-for-3d-printed-parts-with-thin-walls",
    "gap": "protolabs.com/resources/design-for-3d-printing-toolkit",
    "clearance": "hubs.com/knowledge-base/how-to-design-parts-for-mjf",
    "powder": "hubs.com/knowledge-base/how-design-parts-sls-3d-printing (SLS value applied to MJF)",
    "build volume": "hubs.com/knowledge-base/3d-printing-geometry-restrictions",
    "warp": "protolabs.com/resources/design-tips/7-mistakes-to-avoid-when-designing-3d-printed-parts",
}


def dfm(parts, samples=20000, pitch=None):
    """Check a Manifold or {label: Manifold} for MJF PA12 printing; print each finding and OK or FAILED.

    A dict is parts printed together where they stand: their clearances are checked too, so check parts printed
    apart in separate calls. Walls and gaps are measured by rays from samples random surface points per label, an
    error within 0.02 mm of its limit is reported as a warning; powder pockets on a voxel grid of pitch mm (default:
    longest side / 400, coarser for bulky parts to stay near 8 million voxels). Pins are judged as walls; embossed
    details and V grooves are not measured. Returns the findings: dicts with severity, label, rule, value, limit and at (worst first).
    """
    if isinstance(parts, Manifold):
        parts = {"part": parts}
    findings = []
    for label, part in parts.items():
        found = []
        if part.is_empty():
            found.append(_finding("error", "empty", None, None, [], "the part is empty"))
        else:
            found += _walls_and_gaps(part, samples)
            found += _knife_edges(part)
            found += _powder(part, pitch)
            found += _size(part)
        for f in found:
            f["label"] = label
        findings += found
    labels = list(parts)
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            findings += _clearance(a, parts[a], b, parts[b])
    for f in findings:
        at = ", ".join(f"({x:.2f}, {y:.2f}, {z:.2f})" for x, y, z in f["at"][:5])
        more = f" +{len(f['at']) - 5} more" if len(f["at"]) > 5 else ""
        print(f"{f['severity']}: {f['label']}: {f['rule']}: {f['message']}" + (f" at {at}{more}" if at else ""), flush=True)
    print("info: general-practice limits, not the print shop's; pins are judged as walls; embossed details and V grooves are not measured: say so in the hand-off", flush=True)
    print("FAILED" if any(f["severity"] == "error" for f in findings) else "OK", flush=True)
    return findings


def _finding(severity, rule, value, limit, at, message):
    return {"severity": severity, "rule": rule, "value": value, "limit": limit, "at": at, "message": message}


def _surface(part, samples):
    """samples random surface points by area: (points, outward normals, triangle index, welded triangles)."""
    v, t, n, area = triangles(part)
    p = v[t]
    rng = np.random.default_rng(0)
    tri = rng.choice(len(p), samples, p=area / area.sum())
    r1, r2 = np.sqrt(rng.random(samples)), rng.random(samples)
    point = (1 - r1)[:, None] * p[tri, 0] + (r1 * (1 - r2))[:, None] * p[tri, 1] + (r1 * r2)[:, None] * p[tri, 2]
    return point, n[tri], tri, t


def _rays(part, surface, sign, reach):
    """Distance along sign * normal to the first hit (nan unless that face is within 25 degrees of facing back
    and shares no vertex with the start face: a wedge, judged as a knife edge, or a V groove, not judged)."""
    point, normal, tri, tris = surface
    out = np.full(len(point), np.nan)
    for k, (p, n, f) in enumerate(zip(point, normal, tri)):
        start = p + sign * n * 1e-4
        hits = part.ray_cast(start, start + sign * n * reach)
        if hits and np.dot(hits[0].normal, n) < -0.9 and not np.isin(tris[hits[0].face_id], tris[f]).any():
            out[k] = hits[0].distance * reach + 1e-4
    return out


def _walls_and_gaps(part, samples):
    part = part.as_original()
    surface = _surface(part, samples)
    point = surface[0]
    found = []
    wall = _rays(part, surface, -1, 2 * WALL_FREE)
    found += _below(wall, point, WALL, "error", "wall", f"thinner than {WALL} mm (walls held on two sides)")
    found += _below(wall, point, WALL_FREE, "warning", "wall", f"thinner than {WALL_FREE} mm: fine only if held on two sides", low=WALL)
    gap = _rays(part, surface, 1, 3.0)
    found += _below(gap, point, GAP_DEFECT, "warning", "gap", "faces touch or overlap: a mesh defect, not a slot")
    found += _below(gap, point, GAP, "error", "gap", f"narrower than {GAP} mm: powder fuses it shut", low=GAP_DEFECT)
    return found


def _below(value, point, limit, severity, rule, message, low=-np.inf):
    hit = (value < limit) & (value >= low)
    found = []
    if severity == "error":
        near = hit & (value >= limit - MESH_ERROR)
        found += _report(near, value, point, limit, "warning", rule, message + ", within the mesh error of the limit")
        hit &= ~near
    return found + _report(hit, value, point, limit, severity, rule, message)


def _report(mask, value, point, limit, severity, rule, message):
    if not mask.any():
        return []
    v, p = value[mask], point[mask]
    return [_finding(severity, rule, float(v.min()), limit, _clusters(p, v), f"{v.min():.3f} mm, {message} ({mask.sum()} samples)")]


def _clusters(point, value, cell=2.0):
    order = np.argsort(value)
    keys, first = np.unique(np.floor(point[order] / cell).astype(np.int64), axis=0, return_index=True)
    return [tuple(point[order][i]) for i in sorted(first)]


def _knife_edges(part):
    v, t, n, _ = triangles(part)
    a, b = t.reshape(-1), np.roll(t, -1, axis=1).reshape(-1)
    opposite = np.roll(t, 1, axis=1).reshape(-1)
    order = np.argsort(np.minimum(a, b) * (t.max() + 1) + np.maximum(a, b), kind="stable")
    e0, e1 = order[0::2], order[1::2]
    f0, f1 = e0 // 3, e1 // 3
    convex = np.einsum("ij,ij->i", n[f0], v[opposite[e1]] - v[a[e0]]) < 0
    angle = 180 - np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", n[f0], n[f1]), -1, 1)))
    knife = convex & (angle < KNIFE) & (angle > 2)
    if not knife.any():
        return []
    mid = (v[a[e0[knife]]] + v[b[e0[knife]]]) / 2
    length = np.linalg.norm(v[a[e0[knife]]] - v[b[e0[knife]]], axis=1).sum()
    at = _clusters(mid, angle[knife])
    return [_finding("warning", "knife edge", float(angle[knife].min()), KNIFE, at,
                     f"edges sharper than {KNIFE:g} degrees ({angle[knife].min():.1f} at the sharpest, {length:.2f} mm long): they print fragile and rounded")]


def _powder(part, pitch):
    from scipy import ndimage

    found = []
    for void in part.decompose():
        if void.volume() < 0:
            lo, hi = np.array(void.bounding_box()[:3]), np.array(void.bounding_box()[3:])
            found.append(_finding("error", "powder", -void.volume(), None, [tuple((lo + hi) / 2)],
                                  f"closed void of {-void.volume():.3f} mm3 with no escape hole: its powder stays inside"))
    box = np.array(part.bounding_box())
    size = box[3:] - box[:3]
    pitch = pitch or max(size.max() / 400, float(np.prod(size + ESCAPE)) ** (1 / 3) / 8e6 ** (1 / 3))
    pad = int(np.ceil(ESCAPE / 2 / pitch)) + 2
    solid, origin = _voxels(part, box, pitch, pad)
    air = ~solid
    centre = ndimage.distance_transform_edt(air) * pitch >= ESCAPE / 2
    labels, count = ndimage.label(centre)
    outside = np.unique(np.concatenate([labels[[0, -1]].ravel(), labels[:, [0, -1]].ravel(), labels[:, :, [0, -1]].ravel()]))
    air_labels, _ = ndimage.label(air)
    open_air = np.unique(np.concatenate([air_labels[[0, -1]].ravel(), air_labels[:, [0, -1]].ravel(), air_labels[:, :, [0, -1]].ravel()]))
    cells = np.bincount(labels.ravel(), minlength=count + 1)
    _, first = np.unique(labels.ravel(), return_index=True)
    trapped = [k for k in range(1, count + 1) if k not in outside and cells[k] >= 5 and air_labels.ravel()[first[k]] in open_air]
    if trapped:
        core = np.isin(labels, trapped)
        pocket = air & (ndimage.distance_transform_edt(~core) * pitch <= ESCAPE / 2)
        regions, _ = ndimage.label(pocket)
        volume = np.bincount(regions.ravel())[1:] * pitch ** 3
        centres = ndimage.center_of_mass(centre, labels, trapped)
        found.append(_finding("warning", "powder", None, ESCAPE, [tuple(origin + (np.array(c) + 0.5) * pitch) for c in centres],
                              f"{len(trapped)} pocket(s) whose way out is narrower than {ESCAPE} mm, the largest about "
                              f"{volume.max():.1f} mm3: powder may stay inside"))
    return found


def _voxels(part, box, pitch, pad):
    from PIL import Image, ImageDraw

    origin = box[:3] - pad * pitch
    shape = np.ceil((box[3:] - box[:3]) / pitch).astype(int) + 2 * pad
    grid = np.zeros(shape, bool)
    for k in range(pad, shape[2] - pad):
        layer = np.zeros((shape[1], shape[0]), bool)
        for poly in part.slice(origin[2] + (k + 0.5) * pitch).to_polygons():
            image = Image.new("1", (shape[0], shape[1]))
            ImageDraw.Draw(image).polygon([tuple((q - origin[:2]) / pitch - 0.5) for q in poly], fill=1)
            layer ^= np.asarray(image, bool)
        grid[:, :, k] = layer.T
    return grid, origin


def _size(part):
    box = np.array(part.bounding_box())
    size = box[3:] - box[:3]
    found = []
    if (np.sort(size)[::-1] > np.sort(BUILD)[::-1]).any():
        found.append(_finding("error", "build volume", float(size.max()), BUILD, [], f"{size.round(1).tolist()} mm does not fit {BUILD} mm in any axis-aligned orientation"))
    if size.max() > WARP:
        found.append(_finding("warning", "warp", float(size.max()), WARP, [], f"{size.max():.1f} mm long: parts over {WARP} mm tend to warp"))
    return found


def _clearance(a, pa, b, pb):
    lo = np.maximum(pa.bounding_box()[:3], pb.bounding_box()[:3])
    hi = np.minimum(pa.bounding_box()[3:], pb.bounding_box()[3:]) + CLEARANCE
    if (lo > hi).any():
        return []
    gap, overlap = dist(pa, pb, CLEARANCE)
    if overlap > 1e-6:
        box = np.array((pa ^ pb).bounding_box())
        found = _finding("warning", "clearance", 0.0, CLEARANCE, [tuple((box[:3] + box[3:]) / 2)], f"{a} and {b} overlap by {overlap:.4f} mm3: they print fused")
    elif gap < CLEARANCE:
        found = _finding("warning", "clearance", gap, CLEARANCE, [], f"{a} and {b} are {gap:.3f} mm apart, under {CLEARANCE} mm: printed together they may fuse")
    else:
        return []
    found["label"] = f"{a}/{b}"
    return [found]
