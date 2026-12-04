import numpy as np


def triangles(part):
    """(vertices, triangles with seam vertices welded, unit outward normals, areas) of a Manifold."""
    mesh = part.to_mesh64()
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts, dtype=np.int64)
    weld = np.arange(len(v))
    weld[np.asarray(mesh.merge_from_vert, dtype=np.int64)] = np.asarray(mesh.merge_to_vert, dtype=np.int64)
    t = weld[t]
    p = v[t]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(n, axis=1)
    return v, t, n / np.maximum(area, 1e-30)[:, None], area / 2
