import re
from pathlib import Path

import numpy as np
from manifold3d import Manifold, Mesh64


def load(path):
    """{label: Manifold} of every object in a .3mf or .glb, or {file stem: Manifold} of an .stl, labels in natural order."""
    import trimesh

    scene = trimesh.load(path, force="scene")
    parts = {}
    for node in scene.graph.nodes_geometry:
        transform, name = scene.graph[node]
        mesh = scene.geometry[name]
        faces = np.asarray(mesh.faces, dtype=np.uint64)
        if np.linalg.det(transform[:3, :3]) < 0:
            faces = faces[:, ::-1]
        mesh64 = Mesh64(trimesh.transform_points(mesh.vertices, transform), faces)
        mesh64.merge()
        part = Manifold(mesh64)
        if part.is_empty():
            raise ValueError(f"{path}: {node} is not a closed mesh ({part.status().name})")
        parts[Path(path).stem if Path(path).suffix.lower() == ".stl" else node] = part
    return dict(sorted(parts.items(), key=lambda kv: [int(s) if s.isdigit() else s for s in re.split(r"(\d+)", kv[0])]))


def export(parts, path):
    """Write a Manifold or {label: Manifold} to .stl, .3mf or .glb; .3mf and .glb keep one object per label."""
    import trimesh

    if isinstance(parts, Manifold):
        parts = {Path(path).stem: parts}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    scene = trimesh.Scene()
    for label, part in parts.items():
        mesh = part.to_mesh64()
        scene.add_geometry(
            trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False),
            geom_name=label,
            node_name=label,
        )
    scene.export(path)
