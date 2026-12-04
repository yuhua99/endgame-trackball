# Shapes manifold3d has no call for

- Lines and arcs: sample the arcs into points (0.2 mm or 2 degree steps) and build one `CrossSection` polygon.
- Rounded vertical edges of an extrusion: `CrossSection.offset(-r, Round).offset(r, Round)` (convex) or
  `.offset(r, Round).offset(-r, Round)` (concave) before `extrude`.
- A fillet or round anywhere else: on a crop around the edges, `minkowski_sum(sphere r)` then
  `minkowski_difference(sphere r)` rounds concave edges, the reverse rounds convex ones; put the crop back.
- Chamfer or round along one straight edge: subtract a mask (box minus a cylinder, or a prism) laid on the edge.
- A freeform surface (a skin, a blend): `Manifold.level_set(f, bounds, edgeLength)` with `f` positive inside
  (pass minus a signed distance function), or `refine_to_length` a block and `warp` its vertices onto the surface.
- Sweep or loft: sample each section as a ring of the same point count, join the rings into a
  `manifold3d.Mesh64` and close the ends with `manifold3d.triangulate` of the end sections.
- Split by a surface: make it a solid (the surface thickened, or everything above it) and use `^` and `-`.
