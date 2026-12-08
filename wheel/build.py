"""Scroll wheel: M profile revolved about the wheel axis, with a printed hex shaft into the EC05E.

Writes wheel/wheel_hex<AF>.3mf (label wheel_hex<AF>) for each test across-flats in AFS, axis at the origin, the
hex corners on +x. Run from the repo root: uv run --project .agents/skills/am wheel/build.py
"""
import am
from am import CrossSection, Manifold

R = 13.2                # outer radius, flush with the R13.22 rear corner
RIM = 3.45              # rim radial width: the M profile's inner wall at R - RIM
ZB, ZT = 3.4, 11.2      # rim bottom (clear of the M2 screw heads), wheel top (motherboard underside z 11.6)
HUB_R, HUB_Z = 3.0, 4.4  # lower journal, in the shell bridge bore (r 3.1); its end 0.3 over the EC05E
WEB_Z = 6.6             # underside of the web: rests on the bridge top (thrust face), so the EC05E takes no axial load
SHAFT_R, SHAFT_Z = 2.5, 17.0  # upper journal, in the top-shell post (hole r 2.6, bottom z 17.2)
HEX_Z = 1.4             # hex shaft end: the EC05E underside (its hex hole runs through the 2.7 body)
HEX_CHAMFER = 0.15      # lead-in at the hex end
AFS = (1.60, 1.65, 1.70)  # spec.md: EC05E hole 1.73-1.78 at the entry, 1.70-1.75 at the far face


def hexagon(af):
    r = af / 3**0.5  # corner radius
    return CrossSection.circle(r, 6)


def wheel(af):
    body = Manifold.revolve(CrossSection([[(0, HUB_Z), (HUB_R, HUB_Z), (HUB_R, WEB_Z), (R - RIM, WEB_Z), (R - RIM, ZB),
                                           (R, ZB), (R, ZT), (SHAFT_R, ZT), (SHAFT_R, SHAFT_Z), (0, SHAFT_Z)]]), 720)
    h = hexagon(af)
    shaft = h.extrude(HUB_Z + 0.01 - HEX_Z - HEX_CHAMFER + 0.01).translate([0, 0, HEX_Z + HEX_CHAMFER - 0.01])
    k = af / (af - 2 * HEX_CHAMFER)
    tip = Manifold.extrude(hexagon(af - 2 * HEX_CHAMFER), HEX_CHAMFER, scale_top=(k, k)).translate([0, 0, HEX_Z])
    return body + shaft + tip


if __name__ == "__main__":
    for af in AFS:
        w = wheel(af)
        name = f"wheel_hex{af:.2f}"
        assert w.status().name == "NoError" and len(w.decompose()) == 1
        am.export({name: w}, f"wheel/{name}.3mf")
        r = am.load(f"wheel/{name}.3mf")[name]
        print(name, "volume", round(w.volume(), 3), "read back", round(r.volume(), 3), len(r.decompose()), r.status().name)
