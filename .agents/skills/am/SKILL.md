---
name: am
description: Mesh CSG modelling in Python with the `am` package (manifold3d) - parts built and edited as closed meshes, sections, distances, free travel, diffs, snapshots, printing checks, STL/3MF/GLB output. Use for any part to model, change, measure, look at or check for printing, and to convert a STEP into a mesh.
---

# Mesh modelling with am

A model is a plain Python script that `import am`, builds closed triangle meshes with manifold3d,
checks them and exports them. Run it from the repo root with `uv run --project .agents/skills/am model.py`.
Every part is a mesh: inputs are `.3mf`, `.glb` or `.stl`, outputs the same.

## Inputs

- `am.load(path)` gives `{label: Manifold}` (an `.stl` is one label, its file stem).
- A STEP is converted once and the mesh becomes the part's source:
  `uv run --project .agents/skills/am --with cadquery-ocp-novtk .agents/skills/am/scripts/step2mesh.py IN.step OUT.3mf`
  (one label per solid, `<stem>_<index>`). A gap it reports is a fault in the STEP at that point.

## API

`am` re-exports manifold3d's `Manifold`, `CrossSection`, `OpType` and `JoinType` (`help(am.Manifold)`) and adds
`load`, `export`, `snapshot`, `dfm`, `report`, `lap` and the probes `sec`, `line`, `dist`, `travel`, `diff`,
`sym` (`help(am.sec)`). `export` to `.stl` merges all labels; `.3mf` and `.glb` keep one object per label.

## Shapes manifold3d has no call for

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

## Accuracy and gotchas

- Numbers carry the mesh error, about 0.01 mm. A clearance or fit within 0.05 mm of its limit is undecided: rebuild
  with finer circles (`manifold3d.set_min_circular_edge_length`) or reconvert the STEP with a smaller tolerance, and measure again.
- `import am` sets circles to 2 degree or 0.2 mm segments (chord error under 0.01 mm for r 0.3 to 65); import it
  before making primitives.
- A section or probe line lying on a face plane, an edge or a vertex can return either side: offset it by 0.01 mm.
  Tools that end on a face of the part extend 0.01 mm past it.
- Operations are lazy: `lap` after `.volume()` or `.status()` times the operation itself.
- `travel` sliding along a touching face runs one boolean per step; give it a coarse `step` first.
- A result whose `status().name` is not `NoError`, an empty one, or one with more bodies than intended is a
  failed build: fix the operation that made it.

## Example

```python
import am
from am import CrossSection, JoinType

shell = am.load("shell.3mf")["shell_0"]
am.lap("load")

slot = CrossSection.square([12, 3], center=True).offset(-0.5, JoinType.Round).offset(0.5, JoinType.Round)
cut = slot.extrude(20).translate([10, -20, -5])
part = shell - cut
assert part.status().name == "NoError" and len(part.decompose()) == 1
am.lap("cut")

added, removed = am.diff(part, shell)
print(f"removed {removed.volume():.3f} mm3")
am.report({"shell": part})
am.snapshot({"shell": part, "cut": cut}, "out/cut.png", view="top", at=(10, -20, 5), size=20)
am.export({"shell": part}, "out/shell.3mf")
```

## Look and check

- Look at every change with `am.snapshot` and read the PNG: the whole part first, then each changed area with
  `at`/`size`, from the sides that show it; trim away what stands between the area and the eye. A number comes
  from the probes, never from a picture.
- Check every part you create or change for printing with `am.dfm(part)` (MJF PA12, general-practice limits, not
  the print shop's); pass a dict only for parts printed together where they stand. The last line is OK or FAILED.
  Fix each error where it points, or report why the request needs it; fix a warning when that leaves the request
  intact, else report it. Embossed details and V grooves are not measured: say so in the hand-off.
