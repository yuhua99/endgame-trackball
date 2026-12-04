"""Convert a STEP file into a mesh file am can load, one closed mesh per solid, labelled <stem>_<index>.

Usage: uv run --project .agents/skills/am --with cadquery-ocp-novtk .agents/skills/am/scripts/step2mesh.py IN.step OUT.3mf [TOLERANCE]
OCCT meshes every face to TOLERANCE mm (default 0.01); seam gaps narrower than that are closed,
wider ones are reported with their location: fix the STEP there.
"""
import sys
from pathlib import Path

import numpy as np
from manifold3d import Manifold, Mesh64

import am


def main(src, dst, tolerance=0.01):
    stem = Path(src).stem
    solids = _tessellate(src, float(tolerance))
    am.export({f"{stem}_{i}": solid for i, solid in enumerate(solids)}, dst)
    print(f"{dst}: {len(solids)} solids", flush=True)


def _close(points, tris, tolerance):
    """Weld the faces' meshes, drop triangles the weld collapsed, fill seam gaps narrower than tolerance."""
    mesh = Mesh64(points, tris)
    mesh.merge()
    weld = np.arange(len(points))
    weld[np.asarray(mesh.merge_from_vert, dtype=np.int64)] = np.asarray(mesh.merge_to_vert, dtype=np.int64)
    tris = weld[tris.astype(np.int64)]
    tris = tris[(tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 2] != tris[:, 0])]
    edges = {(a, b) for a, b in np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]).tolist()}
    nxt = {}
    for a, b in edges:
        if (b, a) not in edges:
            if a in nxt:
                raise ValueError(f"gaps meet at {np.round(points[a], 2).tolist()}")
            nxt[a] = b
    fill = []
    while nxt:
        loop = [next(iter(nxt))]
        while (v := nxt.pop(loop[-1])) != loop[0]:
            loop.append(v)
        fan = [(loop[0], loop[i + 1], loop[i]) for i in range(1, len(loop) - 1)]
        p = points[loop]
        area = sum(np.linalg.norm(np.cross(points[b] - points[a], points[c] - points[a])) / 2 for a, b, c in fan)
        perimeter = np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1).sum()
        if (width := 2 * area / perimeter) > tolerance:
            raise ValueError(f"a {width:.3f} mm wide, {perimeter:.3f} mm long gap around {np.round(p.mean(axis=0), 2).tolist()}")
        fill += fan
    return points, np.concatenate([tris, np.array(fill, dtype=np.int64).reshape(-1, 3)]).astype(np.uint64)


def _tessellate(path, tolerance):
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRepTools import BRepTools
    from OCP.IFSelect import IFSelect_ReturnStatus
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS

    def solids():
        result = []
        for n, solid in enumerate(_each(shape, TopAbs_SOLID)):
            points, tris, base = [], [], 0
            for face in _each(solid, TopAbs_FACE):
                loc = TopLoc_Location()
                tri = BRep_Tool.Triangulation_s(TopoDS.Face(face), loc)
                if tri is None:
                    raise ValueError(f"solid {n} has a face that cannot be meshed")
                trsf = loc.Transformation()
                for i in range(1, tri.NbNodes() + 1):
                    p = tri.Node(i).Transformed(trsf)
                    points.append((p.X(), p.Y(), p.Z()))
                flip = face.Orientation() == TopAbs_REVERSED
                for i in range(1, tri.NbTriangles() + 1):
                    a, b, c = tri.Triangle(i).Get()
                    tris.append((base + a - 1, base + c - 1, base + b - 1) if flip else (base + a - 1, base + b - 1, base + c - 1))
                base += tri.NbNodes()
            points, tris = _close(np.array(points), np.array(tris, dtype=np.uint64), tolerance)
            part = Manifold(Mesh64(points, tris))
            if part.is_empty():
                raise ValueError(f"solid {n} is not a closed mesh")
            result.append(part)
        return result

    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_ReturnStatus.IFSelect_RetDone:
        raise ValueError(f"{path}: cannot read STEP")
    reader.TransferRoots()
    shape = reader.OneShape()
    if next(_each(shape, TopAbs_SOLID), None) is None:
        raise ValueError(f"{path}: no solid")
    errors = []
    for a in (0.5, 1.0):
        BRepTools.Clean_s(shape)
        BRepMesh_IncrementalMesh(shape, tolerance, False, a, True)
        try:
            return solids()
        except ValueError as e:
            errors.append(f"angle {a}: {e}")
    raise ValueError(f"{path}: no closed mesh at tolerance {tolerance} ({'; '.join(errors)}); fix the STEP there")


def _each(shape, kind):
    from OCP.TopExp import TopExp_Explorer

    explorer = TopExp_Explorer(shape, kind)
    while explorer.More():
        yield explorer.Current()
        explorer.Next()


if __name__ == "__main__":
    main(*sys.argv[1:4])
