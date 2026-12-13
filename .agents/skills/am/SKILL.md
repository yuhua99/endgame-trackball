---
name: am
description: Mesh CSG modelling with the `am` package (manifold3d). Use when modelling, changing, measuring, viewing or print-checking a part, or converting a STEP into a mesh.
---

# Mesh modelling with am

A model is a plain Python script that `import am`, builds closed triangle meshes with manifold3d,
checks them and exports them. Run it from the repo root with `uv run --project .agents/skills/am model.py`.
Every part is a mesh: inputs are `.3mf`, `.glb` or `.stl`, outputs the same.

## Build and iterate

- Rebuild from primitives or a fixed base on every run. For an existing mesh, use a tracked copy at a separate
  path or `git show <pinned-commit>:<path>`. Using `HEAD` or the script's previous output as the base stacks edits.
- To revise a feature, edit the Python that builds it and rerun the script. If a boolean leaves slivers, fix that
  operation instead of adding cleanup cuts to the result.
- Convert a STEP once to a base mesh:
  `uv run --project .agents/skills/am --with cadquery-ocp-novtk .agents/skills/am/scripts/step2mesh.py IN.step OUT.3mf`
  (one label per solid, `<stem>_<index>`).

## API

`am` re-exports manifold3d's `Manifold`, `CrossSection`, `OpType` and `JoinType` and adds `load`, `export`,
`snapshot`, `view`, `dfm`, `report`, `lap` and the probes `sec`, `line`, `dist`, `travel`, `diff`, `sym`; `help(am.<name>)`
documents each. For lines and arcs, fillets, chamfers, freeform surfaces, sweeps, lofts or a split by a surface, read
[references/shapes.md](references/shapes.md).

## Accuracy and gotchas

- Numbers carry the mesh error, about 0.01 mm. A clearance or fit within 0.05 mm of its limit is undecided: rebuild
  with finer circles (`manifold3d.set_min_circular_edge_length`) or reconvert the STEP with a smaller tolerance, and measure again.
- `import am` sets circles to 2 degree or 0.2 mm segments (chord error under 0.01 mm for r 0.3 to 65); import it
  before making primitives.
- A section or probe line lying on a face plane, an edge or a vertex can return either side: offset it by 0.01 mm.
  Tools that end on a face of the part extend 0.01 mm past it.
- Operations are lazy: `lap` after `.volume()` or `.status()` times the operation itself.
- A result whose `status().name` is not `NoError`, an empty one, or one with more bodies than intended is a
  failed build: fix the operation that made it.
- A boolean of a part with its own translated copies (a dilation from 6 shifted copies, say) leaves zero-volume
  slivers where their faces coincide; `simplify` keeps them and they survive `export` and `load`. Build the change
  without the copies: replace part T inside a region h as `(T - h) + (h ^ S)`, S the part as it should be inside h.
- `warp` moves vertices only, so a kink in the displacement between two vertices is lost. For a displacement with
  kinks at band limits, cut the part into layers at the limits (`split_by_plane`), warp every layer with the same
  continuous displacement and union them. Each limit is a section: keep it 0.01 off a flat face (-0.79 beside a
  flat at -0.8).

## Example

```python
import am
from am import CrossSection

shell = am.load("shell.3mf")["shell_0"]
cut = CrossSection.square([12, 3], center=True).extrude(20).translate([10, -20, -5])
part = shell - cut
assert part.status().name == "NoError" and len(part.decompose()) == 1
am.export({"shell": part}, "out/shell.3mf")
result = am.load("out/shell.3mf")
am.snapshot(result, "out/shell.png", view="top")
am.snapshot(result, "out/cut.png", view="top", at=(10, -20, 5), size=20)
```

## Look and check

- After each change, reload the exported mesh with `am.load`, render it with `am.snapshot` and inspect the PNGs
  yourself. Check the whole part first, then each changed area with `at`/`size` from the sides that show it.
  Trim away anything blocking the view. Measure with probes, never from a picture.
- For interactive feedback, run `am.view(parts, tab="name")` or
  `uv run --project .agents/skills/am python -m am --tab name A.3mf ...` in the foreground. Give the person
  the printed URL. The shared viewer stays up after the command exits. Use distinct tab names for comparisons;
  reusing a name (including `default`) replaces that model. Switching or replacing tabs resets the view and pins.
  Inspect pinned spots with `am.snapshot` and probes before changing anything.
- Check every part you create or change for printing with `am.dfm(part)`; pass a dict only for parts printed together where they stand. Fix each error where it points,
  or report why the request needs it; fix a warning when that leaves the request intact, else report it.
