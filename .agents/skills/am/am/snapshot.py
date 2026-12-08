from functools import cache
from pathlib import Path

import numpy as np
from manifold3d import Manifold

from am.mesh import triangles

VIEWS = {
    "iso": ((1, -1, 1), (0, 0, 1)),
    "top": ((0, 0, 1), (0, 1, 0)),
    "bottom": ((0, 0, -1), (0, 1, 0)),
    "front": ((0, -1, 0), (0, 0, 1)),
    "back": ((0, 1, 0), (0, 0, 1)),
    "left": ((-1, 0, 0), (0, 0, 1)),
    "right": ((1, 0, 0), (0, 0, 1)),
}
COLORS = [(74, 111, 165), (230, 126, 34), (46, 139, 87), (192, 57, 43), (142, 68, 173), (127, 140, 141), (212, 172, 13), (22, 160, 133)]
BACKGROUND = (240, 243, 246)


def snapshot(parts, path, view="iso", at=None, size=None, px=(1200, 900), crease=30):
    """Draw a Manifold or {label: Manifold} into a PNG, orthographic, with a depth buffer.

    view: a name in VIEWS or a direction (x, y, z) from the model to the eye. at (x, y, z) with size (mm)
    zooms to a window size mm tall around at; whatever lies between it and the eye still hides it, so trim first.
    Silhouettes and edges sharper than crease degrees are drawn; the corner has the label colours and a scale bar.
    """
    from PIL import Image, ImageDraw, ImageFont

    if isinstance(parts, Manifold):
        parts = {"part": parts}
    if not all(str(label).isascii() for label in parts):
        raise ValueError(f"labels {list(parts)}: the snapshot font draws ASCII only")
    if (at is None) != (size is None):
        raise ValueError("give at and size together")
    eye, up = VIEWS[view] if isinstance(view, str) else (view, (0, 0, 1))
    d = _unit(eye)
    up = np.array([0.0, 1.0, 0.0]) if abs(np.dot(_unit(up), d)) > 0.99 else np.asarray(up, float)
    right = _unit(np.cross(up, d))
    upv = np.cross(d, right)
    light = _unit(d + 0.5 * upv - 0.3 * right)

    tris, fill, edges = [], [], []
    for k, part in enumerate(parts.values()):
        v, t, n, _ = triangles(part)
        if not len(t):
            continue
        p = v[t]
        front = n @ d > 0
        flag = _feature_edges(t, n, front, np.cos(np.radians(crease)))
        shade = 0.35 + 0.65 * np.clip(n @ light, 0, 1)
        tris.append(np.stack([p[front] @ right, p[front] @ upv, p[front] @ d], axis=-1))
        fill.append((shade[front, None] * np.array(COLORS[k % len(COLORS)], float)).astype(np.uint8))
        edges.append(flag[front])
    if not tris:
        raise ValueError("nothing to draw: every part is empty")
    tris, fill, edges = (np.concatenate(a) for a in (tris, fill, edges))

    w, h = px
    if at is None:
        lo, hi = tris[..., :2].reshape(-1, 2).min(axis=0), tris[..., :2].reshape(-1, 2).max(axis=0)
        centre, height = (lo + hi) / 2, max(hi[1] - lo[1], (hi[0] - lo[0]) * h / w) * 1.1
    else:
        centre, height = np.array([np.dot(at, right), np.dot(at, upv)]), size
    s = 2
    W, H, scale = w * s, h * s, h * s / height
    xyz = tris.copy()
    xyz[..., 0] = (tris[..., 0] - centre[0]) * scale + W / 2
    xyz[..., 1] = H / 2 - (tris[..., 1] - centre[1]) * scale

    image = Image.fromarray(_render(xyz, fill, edges, W, H, 3 / scale)).resize((w, h), Image.LANCZOS)

    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=16)
    for k, label in enumerate(parts):
        draw.rectangle([10, 10 + 22 * k, 26, 26 + 22 * k], fill=COLORS[k % len(COLORS)])
        draw.text((32, 9 + 22 * k), str(label), fill=(0, 0, 0), font=font)
    bar = 10 ** np.floor(np.log10(height / 4))
    bar *= next(f for f in (5, 2, 1) if f * bar <= height / 4)
    length = bar * h / height
    draw.rectangle([10, h - 22, 10 + length, h - 16], fill=(0, 0, 0))
    draw.text((16 + length, h - 30), f"{bar:g} mm   view {view}", fill=(0, 0, 0), font=font)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def _render(xyz, fill, edges, W, H, tolerance):
    """RGB rows top first: the triangles filled with a depth buffer, then their flagged edges, drawn where they lie
    within tolerance mm of the nearest surface, 3 px wide."""
    import moderngl

    ctx, program = _gl()
    tri, j = np.nonzero(edges)
    lines = np.stack([xyz[tri, j], xyz[tri, (j + 1) % 3]], axis=1).reshape(-1, 3)
    z = xyz[..., 2]
    program["size"] = (W, H)
    program["depth"] = (z.min() - tolerance, 2 / (z.max() - z.min() + 3 * tolerance))
    fbo = ctx.framebuffer([ctx.renderbuffer((W, H))], ctx.depth_renderbuffer((W, H)))
    fbo.use()
    fbo.clear(*(c / 255 for c in BACKGROUND), 1.0)
    ctx.enable(moderngl.DEPTH_TEST)
    ctx.depth_func = "<"
    meshes = [(xyz.reshape(-1, 3), np.repeat(fill / 255, 3, axis=0), moderngl.TRIANGLES, 0.0, [(0, 0)])]
    if len(lines):
        meshes.append((lines, np.full((len(lines), 3), 25 / 255), moderngl.LINES, tolerance, [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]))
    for points, colour, mode, bias, shifts in meshes:
        vbo = ctx.buffer(np.hstack([points, colour]).astype("f4"))
        vao = ctx.vertex_array(program, [(vbo, "3f 3f", "pos", "colour")])
        program["bias"] = bias
        for shift in shifts:
            program["shift"] = shift
            vao.render(mode)
        vao.release()
        vbo.release()
    rgb = np.frombuffer(fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1]
    for o in (fbo, *fbo.color_attachments, fbo.depth_attachment):
        o.release()
    return rgb


@cache
def _gl():
    import moderngl

    try:
        ctx = moderngl.create_standalone_context(backend="egl")
    except Exception as e:
        raise RuntimeError(f"snapshot needs headless OpenGL through EGL ({e}); install Mesa EGL and GL, e.g. apt install libegl1 libgl1") from e
    program = ctx.program(
        vertex_shader="""#version 330
uniform vec2 size, shift, depth;
uniform float bias;
in vec3 pos, colour;
out vec3 c;
void main() {
    gl_Position = vec4(2 * (pos.x + shift.x) / size.x - 1, 1 - 2 * (pos.y + shift.y) / size.y, 1 - (pos.z + bias - depth.x) * depth.y, 1);
    c = colour;
}""",
        fragment_shader="""#version 330
in vec3 c;
out vec4 f;
void main() { f = vec4(c, 1); }""",
    )
    return ctx, program


def _feature_edges(t, n, front, cos_crease):
    """Per triangle corner j: whether edge j -> j+1 is a silhouette or sharper than the crease."""
    a, b = t.reshape(-1), np.roll(t, -1, axis=1).reshape(-1)
    order = np.argsort(np.minimum(a, b) * (t.max() + 1) + np.maximum(a, b), kind="stable")
    f0, f1 = order[0::2] // 3, order[1::2] // 3
    sharp = (np.einsum("ij,ij->i", n[f0], n[f1]) < cos_crease) | (front[f0] != front[f1])
    flag = np.zeros(len(a), bool)
    flag[order[0::2]] = flag[order[1::2]] = sharp
    return flag.reshape(-1, 3)


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)
