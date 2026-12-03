"""Two-piece ryecat BTU for SLA resin (JLC3DP Black Resin, no sanding): every face the 1 mm balls touch prints without support.

Bottom prints upright, top prints upside down. The seam crosses the channel ceiling at z SEAM_Z, where
the ceiling is at 45 deg. A spigot centres the two pieces and a twist lock holds them: turn the top
clockwise (seen from above) to lock. Three lugs rise from the bottom's collar; each carries a 45 deg
hook pointing inward that slides over a lip on the top's skirt. Over the first part of the turn the lip's
clearance to the hook falls from RAMP to LOCK_C, which stays at the locked position. The ball load pulls
the bottom's hooks down onto the top's lip. The R0.5 fillet under the flange becomes a sharp corner, where
the outer seam runs.

Check: cad model dfm "$ID" --process printing --technology sla
"""
import math
from pathlib import Path

import build123d as bd
from cad import model, step

HERE = Path(__file__).resolve().parent

BODY_R, FLANGE_Z, FILLET_Z = 6.3, 5.52, 5.0
OUTSIDE_R, BELOW_Z = 10.0, -1.0
SEAM_Z = 5.03
SPIGOT_R, SPIGOT_C = 5.45, 0.05
COLLAR_GAP = 0.05

LUG_ANGLES = (90.0, 210.0, 330.0)
LUG_HALF, TURN, END_C = 10.0, 40.0, 1.0
LUG_OUT, LUG_TOP = 6.25, 6.42
HOOK_ROOT_Z, HOOK_TIP = 5.62, (5.05, 6.02)
CAV_C = 0.05
CAV_OUT, CAV_TOP = LUG_OUT + CAV_C, LUG_TOP + CAV_C
K_TOP = HOOK_TIP[0] - HOOK_TIP[1] - CAV_C * math.sqrt(2)
RAMP, LOCK_C, RAMP_STEP = 0.08, 0.03, 2.0


def revolve(profile, start, arc):
    face = bd.make_face(bd.Polyline(*[(r, 0, z) for r, z in profile], close=True))
    return bd.Rot(0, 0, start) * bd.revolve(face, bd.Axis.Z, arc)


def section(profile, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return bd.make_face(bd.Polyline(*[(r * c, r * s, z) for r, z in profile], close=True))


def lug_profile():
    tip_r, tip_z = HOOK_TIP
    top_r = tip_r + LUG_TOP - tip_z
    return [(SPIGOT_R, FLANGE_Z), (LUG_OUT, FLANGE_Z), (LUG_OUT, LUG_TOP), (top_r, LUG_TOP),
            (tip_r, tip_z), (SPIGOT_R, HOOK_ROOT_Z)]


def cavity(drop):
    inner, z0 = SPIGOT_R - SPIGOT_C, FLANGE_Z + COLLAR_GAP
    k_lip = SPIGOT_R + HOOK_ROOT_Z - drop
    return [(inner, z0), (CAV_OUT, z0), (CAV_OUT, CAV_TOP), (CAV_TOP + K_TOP, CAV_TOP),
            ((k_lip + K_TOP) / 2, (k_lip - K_TOP) / 2), (inner, k_lip - inner)]


def lug(theta):
    return revolve(lug_profile(), theta - LUG_HALF, 2 * LUG_HALF)


def lug_cavity(theta):
    inner = HOOK_TIP[0] - CAV_C
    slot = [(inner, SEAM_Z), (CAV_OUT, SEAM_Z), (CAV_OUT, CAV_TOP), (CAV_TOP + K_TOP, CAV_TOP), (inner, inner - K_TOP)]
    sweep0, sweep1 = theta - TURN - LUG_HALF - END_C, theta + LUG_HALF + END_C
    slot1, ramp1 = theta - TURN + LUG_HALF + END_C, theta - LUG_HALF
    n = math.ceil((ramp1 - slot1) / RAMP_STEP)
    sections = [section(cavity(LOCK_C + (RAMP - LOCK_C) * (1 - i / n)), slot1 + (ramp1 - slot1) * i / n)
                for i in range(n + 1)]
    return [
        revolve(slot, sweep0, slot1 - sweep0),
        bd.loft(sections, ruled=True),
        revolve(cavity(LOCK_C), ramp1, sweep1 - ramp1),
    ]


def keep_region():
    keep = revolve([(0, BELOW_Z), (OUTSIDE_R, BELOW_Z), (OUTSIDE_R, FILLET_Z), (BODY_R, FILLET_Z), (BODY_R, FLANGE_Z),
                    (SPIGOT_R, FLANGE_Z), (SPIGOT_R, SEAM_Z), (0, SEAM_Z)], 0, 360)
    return keep.fuse(*[lug(t) for t in LUG_ANGLES]).clean()


def cut_region():
    inner, top_z = SPIGOT_R - SPIGOT_C, FLANGE_Z + COLLAR_GAP
    cut = revolve([(0, BELOW_Z), (OUTSIDE_R, BELOW_Z), (OUTSIDE_R, FLANGE_Z), (BODY_R, FLANGE_Z), (BODY_R, top_z),
                   (inner, top_z), (inner, SEAM_Z), (0, SEAM_Z)], 0, 360)
    return cut.fuse(*[c for t in LUG_ANGLES for c in lug_cavity(t)]).clean()


def btu():
    return step.read(HERE / "ryecat_btu.step").solids()[0]


@model
def btu_bottom():
    part = btu() & keep_region()
    part.label, part.color = "btu_bottom", "#4a6fa5"
    return part


@model
def btu_top():
    part = btu() - cut_region()
    part.label, part.color = "btu_top", "#ff6d00"
    return part


if __name__ == "__main__":
    btu_bottom()
    btu_top()
