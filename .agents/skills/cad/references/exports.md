# Exports

Read this file when the user asks for STEP, STL, 3MF, GLB or xbf files, a part on its own, a
project's standing deliverables, or a vendor STEP converted for use in a model.

## Contents

- [A file is an action](#a-file-is-an-action)
- [Model page or file page](#model-page-or-file-page)
- [Standing deliverables: `exports.py`](#standing-deliverables-exportspy)
- [Parts on their own](#parts-on-their-own)
- [The xbf is Save As](#the-xbf-is-save-as)
- [Formats](#formats)
- [Mesh tolerance](#mesh-tolerance)

## A file is an action

A file is written from the document the server holds, when asked, each destination by its suffix.
No code changes and nothing rebuilds. The person can export the same files from the viewer, as
downloads.

```bash
cad model export "$ID" STEP/bracket.step STL/bracket.stl GLB/bracket.glb 3MF/bracket.3mf
```

A file the server reads as a document (an `.xbf`, a `.step`) is a source by its own type, and a
mesh file (`.stl`, `.glb`, `.3mf`) converts to either of the other two mesh formats, keeping what
the target can hold:

```bash
cad step export vendor/motor.step vendor/motor.xbf   # a vendor STEP as an xbf, which xbf.read loads many times faster
cad xbf export share/arm.xbf GLB/arm.glb
cad stl export scan.stl scan.3mf
```

A mesh never becomes an `.xbf` or `.step`: it has no B-rep, so model it in build123d, with
`stl.read` for its numbers ([inputs](model-contract.md#inputs)).

- **The options** are a mesh file's `--tolerance` and `--angle` ([mesh tolerance](#mesh-tolerance))
  and `--json`. None picks a part: a different file is a different model
  ([parts on their own](#parts-on-their-own)).
- **A refused export writes nothing.** Every destination is checked before any is written
  (exit 2). One that fails only once it writes (a full
  disk, a folder it cannot make) exits 1, keeps the files it wrote before and names them in its
  error (`a.stl: ... (a.step was written before it; a.glb was not)`). Each file is written beside
  its target and moved over it, so a failed export leaves the old file whole.
- **`--json`** prints what was written as one object (`{"ok": true, "source", "files": [{"path",
  "kind", "bytes", "seconds", "written"}]}`: `written` false where the file already
  held those bytes), and a failure as one `{"ok": false,
  "error": ..., "reason": ...}` (`reason`: `usage`, `invalid_argument`, `wrong_type`, `not_found`).
- **A written file is a detached copy**, whatever wrote it: it changes only when it is written
  again, and a viewer page of it follows the file's bytes on disk, never the model. Give the
  person its path. A check of it as a mesh is a snapshot of that file
  ([mesh files](snapshot-review.md#mesh-files)).

## Model page or file page

The model's page is the default. A project can instead revolve around its exported files, where
the person asks to iterate on the file or the project already works that way (an `exports.py`, a
consumer reading the files, a 0.7-era layout). Each run then writes the file too, by a file
decorator in place of `@model` (`@step("../STEP/bracket.step")`, relative to the script; `@xbf`,
`@glb`, `@stl` and `@threemf` alike), by `exports.py` or by `cad <type> export` after the
run; the person looks at the file's page; and checks read the file (`cad <type> snapshot` or
`inspect` with its path, or `step.read` in a check).

| | Model page | File page |
| --- | --- | --- |
| Each run | The page updates; nothing is written. | The file is written too and the page re-reads it, a STEP parsed again. |
| A picked ref | `made_by` names the function, file and line. | No `made_by`, a file names no model: a Quick Edit has no way back into the code. |
| A failed run | The page says so. | The file keeps its last write and the page says nothing. |

## Standing deliverables: `exports.py`

A project whose files are delivered again after each change (a print set, a STEP for a
supplier) keeps one script beside its models that imports them and exports each; a one-off file
is a `cad <type> export`. `model.export(x, path, ...)` takes what a model call returns (the
document's handle, whose own `.export(path, ...)` is the same), a document id, or the model
function itself, called as the script's own call is, so an unchanged model is replayed. A file
exports through its own type (`xbf.export("share/arm.xbf", ...)`).

```python
# src/exports.py
from pathlib import Path

from cad import model

from assembly import assembly
from standoff import standoff_m3, standoff_m4

ROOT = Path(__file__).resolve().parent.parent      # the project's folder

if __name__ == "__main__":
    model.export(assembly(), ROOT / "STEP/assembly.step", ROOT / "GLB/assembly.glb")
    model.export(standoff_m3, ROOT / "STL/standoff_m3.stl", ROOT / "3MF/standoff_m3.3mf")
    model.export(standoff_m4, ROOT / "STL/standoff_m4.stl")
```

```bash
cad run src/exports.py
```

## Parts on their own

A part meant to ship on its own (a printable bracket) is a
`@model` returning that part where it should sit, which the assembly calls and places; export that
model.

## The xbf is Save As

The `.xbf` is text-to-cad's own document: the parts and placements, names, colours,
materials and element names, read back losslessly. Export one only to share a model
without its code, or to compose it in another project, where `xbf.read` reads it as an input. A
server restart needs none: the server keeps each document it built.

## Formats

- **STEP** (AP242): the assembly with its instance and product names, colours per part
  and per painted face, materials' names and densities, and the element names on every
  face, edge and vertex, so a STEP read back keeps them. It drops the rest of a
  material's look and physical fields, and a face's material (the face keeps its colour).
- **GLB**: glTF 2.0, Y up, in metres. One mesh per part and the assembly's tree as nodes: a
  node per sub-assembly with its components under it, each named by its path below the root
  (`arm/head/pin_1`) and placed in its parent's frame, so a program that reads it walks the tree
  for a part's place in the world. A PBR material per look, with the glTF extensions for IOR,
  transmission, clear coat, anisotropy and emission where a material has them. `asset.generator` is `cad`. A GLB exported from the
  model by its id, by `model.export(x, path)` or from an xbf the model exported is byte for byte
  the same file.
- **3MF**: an object per part, a build item per placement, in millimetres, with colours
  and materials through the materials extension.
- **STL**: binary, every placed triangle, in millimetres.
- **xbf**: of a model, or of a STEP (converting a vendor file).

STL and 3MF files are in millimetres and a GLB in metres. A transmissive material is written to a
GLB opaque with its transmission, and to a 3MF, which draws none, at its preview alpha
([colour and materials](build123d-modeling.md#colour-and-materials)).

Mesh exports and the viewer draw the same meshes, made at one tolerance (a chord deviation of
0.25% of the mean side of each part's bounding box, and 28.5 degrees), unless the export gives its
own. A face the mesher leaves without triangles is left out, so a mesh export has a hole there; a
snapshot names such faces in a warning. Repair the face in the model.

## Mesh tolerance

The viewer's mesh is coarse for a print with tight fits and for a close render: on an 85 mm part
its facets sit up to 0.2 mm inside a curved surface, as much as a typical clearance, and large
cylinders show their facets. `--tolerance MM` and `--angle DEG` mesh an STL, a 3MF or a GLB finer,
either alone:

```bash
cad model export "$ID" STL/hopper.stl 3MF/hopper.3mf --tolerance 0.02
cad model export "$ID" GLB/hero.glb --tolerance 0.05 --angle 5
```

- `--tolerance` is an absolute chord deviation in millimetres, at least 0.001. For a print with
  fits, clearances or large curved faces, give about a tenth of the smallest clearance the part
  is designed around (0.02 for a 0.2 mm fit; 0.01 to 0.05 covers most prints).
- `--angle` is a ceiling in degrees, from 1 to 28.5 (the viewer's): it draws small radii in more
  segments, where a tolerance does not reach them.
- From Python they are `model.export(x, path, tolerance=0.02, angle=5)`, and
  `@stl("hopper.stl", tolerance=0.02)`, `@threemf(...)` or `@glb(...)` on a model.

Each part is meshed again at the finer of the option and its own, for that file alone: a file is
never coarser than the viewer's mesh, and the viewer, snapshots and every other export keep
theirs. The file says what it was meshed to (the STL's header, the 3MF's description, the GLB's
`asset.extras.cad`). A mesh file's triangles are its own, so a conversion takes neither option,
and a STEP has no mesh: send a STEP where the person's slicer or shop takes one.

Finer costs triangles on the large curved parts: a tenth of the tolerance is about three times
the segments round a curve and ten times the triangles of a doubly curved face, so say the file's size when it is
large. If the export names faces left without triangles, try a slightly different tolerance or
repair the face.
