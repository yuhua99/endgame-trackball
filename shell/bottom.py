"""Build the bottom shell per sensor: uv run --project .agents/skills/am shell/bottom.py [paw3395 | pmw3610 ...]."""
import sys
from pathlib import Path

import am
import numpy as np
from am import CrossSection as Section, Manifold

from top_blank import AX, AY, FRONT, FRONT_R, HALF, REAR_R, SPLIT, WALL, box, cylinder, outline, pair, rect
from assembly import ENCODERS

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("wheel", "btu", "sensor")]
from wheel import HUB_R, R_OUT, Z0
from board import BOARDS, LENGTH, PCB_TOP, body, edge_cuts, pose
from ku_b8 import BALL_Y, BALL_Z, BTU_ANGLES, BTU_RIM, BTU_TILT, on_btu_axis

FLOOR = -.2
BASE = FLOOR - 2.5
BOTTOM_ROUND = 1.2
SPLIT_BEVEL = .6
FIT = .205
LIP = .8
LIP_HEIGHT = 1.5
WALL_THICKNESS = WALL + FIT + LIP

FRONT_SCREW = (38.75, 39.8)
REAR_SCREW = (16.91, -48.9)
FRONT_SEAT_R = 3.2
SEAT_FILLET = 1.5
REAR_POST_R = 3.5
WINDOW_Z = 2.9
WINDOW_RUN = 5.9552
WINDOW_ROUND = 1.5
WINDOW_BEVEL = .4
WHEEL_CLEAR = 13.7

OPENING_R, OPENING_BEVEL = 14, .8
CHANNEL_R = 1.5
CHANNEL_CHAMFER = .3
BTU_FLOOR, BTU_END = 38.05, 40.8
BTU_BORE, BTU_OUTER = 6.41, 7.75
BTU_EDGE, BTU_CORNER = .4, .6
FRONT_GROOVE = (32, 32)
REAR_GROOVE = (30, -40.2)
GROOVE_R, GROOVE_WIDTH = 6.3, .6
BATTERY_DEPTH = 1.4
BATTERY_HALF_RUN, BATTERY_RUN = 23.5, 21.6
BATTERY_REAR, BATTERY_ROUND = 21.7328, 1.8

MB_SEAT = 11.6
MB_HOLES = ((-28.9313, 38.7031), (-23.737, 15.9828), (23.4795, 16.0428), (2.7679, -39.313))
MB_POST_R = 3.75
MB_CORNER = (-MB_HOLES[0][0], MB_HOLES[0][1])
SEAT_CHAMFER = .3
PILOT_DEPTH = 3
MB_HALF, MB_INNER = 32.5, 26.1
RAIL_WIDTH, RAIL_CHAMFER = 3, .5
LOCATOR_GAP, LOCATOR_Y, LOCATOR_TOP = .1, (-8, 10), 13.958
GUARD_Y = (-5, 4)
FOOT_CHAMFER = 1

SENSOR_CLEAR = .3
SENSOR_SLOT_CLEAR = .6
SENSOR_SLOT_ROUND = .5
SENSOR_PILOT = 3.5
SENSOR_SEAT_R, SENSOR_SEAT_FPC_R, SENSOR_SEAT_CHAMFER = (2.5, 1.9), 2.1, .3
SENSOR_SEAT_RUN, SENSOR_SEAT_FOOT, SENSOR_SEAT_FOOT_CHAMFER = SENSOR_PILOT+.5, 1.85, .5
POCKET_BOTTOM, POCKET_ROUND = -1.9, 1

ENCODER_FILE = Path(__file__).resolve().parents[1] / "ref/encoders_upgrade_3d.3mf"
EC05E_AXIS = (14.638201, 3.698389)
BOARD_HOLES = ((3.73, 2.57), (20.9, 6.15))
BEARING_CLEAR, THRUST_R, THRUST_STEP = .1, 4.6, .3
BRIDGE_HALF, SKIRT_CLEAR, ENCODER_CLEAR = 3.8, .3, .3
BOARD_GAP, RIM_WIDTH, RIM_BLEND = .2, 1, 1
EDGE_CHAMFER, BAND_ROUND = .3, .5


def skin():
    levels = [(BOTTOM_ROUND*(1-np.sin(a)), BASE+BOTTOM_ROUND*(1-np.cos(a)))
              for a in np.linspace(0, np.pi/2, 25)]
    levels.extend([(0, SPLIT-SPLIT_BEVEL), (SPLIT_BEVEL, SPLIT)])
    rings = []
    for inset, z in levels:
        edge = outline(inset).to_polygons()[0]
        rings.append(np.c_[edge, np.full(len(edge), z)])
    return Manifold.hull_points(np.vstack(rings))


def seats(center, radius):
    x, y = center
    circle = Section.circle(radius, 180)
    return circle.translate([x, y]) + circle.translate([-x, y])


def front_profile(inset):
    corner = np.array([HALF-FRONT_R, FRONT-FRONT_R])
    fillet = SEAT_FILLET
    radius = FRONT_R-WALL-FIT
    seat = FRONT_SEAT_R+FIT
    delta = FRONT_SCREW-corner
    distance = np.linalg.norm(delta)
    a, b = radius-fillet, seat+fillet
    turn = np.arccos((a*a+distance*distance-b*b)/(2*a*distance))
    lo, hi = np.arctan2(delta[1], delta[0]) + np.array([-turn, turn])
    centers = corner + a*np.column_stack([np.cos([lo, hi]), np.sin([lo, hi])])
    dx, dy = (centers-FRONT_SCREW).T
    start, end = np.arctan2(dy, dx)

    def arc(center, r, first, last):
        steps = int(np.ceil(abs(last-first)/np.radians(1)))
        angles = np.linspace(first, last, steps+1)
        return center + r*np.column_stack([np.cos(angles), np.sin(angles)])

    edge = np.vstack([
        [HALF-WALL-FIT-inset, 0],
        arc(corner, radius-inset, 0, lo),
        arc(centers[0], fillet-inset, lo, start+np.pi)[1:],
        arc(FRONT_SCREW, seat+inset, start, end-2*np.pi)[1:],
        arc(centers[1], fillet-inset, end-np.pi, hi)[1:],
        arc(corner, radius-inset, hi, np.pi/2)[1:],
    ])
    return Section([np.vstack([edge, edge[::-1]*[-1, 1]])])


def wall_profiles():
    front = front_profile(LIP)
    front_lip = front_profile(0) - front

    rear = AY-REAR_R
    lower = rect(-HALF, rear, 2*HALF, -rear)
    inside = outline(WALL_THICKNESS)
    cavity = inside - seats(REAR_SCREW, REAR_POST_R)
    cavity = cavity.offset(-.8).offset(.8) ^ lower

    sides = rect(-HALF, AY+9.85, 2*HALF, 2*HALF)
    x, y = REAR_SCREW
    edge = rear+WALL+FIT
    half_run = x-np.sqrt((REAR_POST_R+FIT+SEAT_FILLET)**2-(edge+SEAT_FILLET-y)**2)
    back = rect(-half_run, rear, 2*half_run, WALL_THICKNESS+1)
    lip = (outline(WALL+FIT) - inside) ^ (sides + back)
    end_round = LIP/2-.01
    lip = lip.offset(-end_round).offset(end_round) ^ lower
    return front + cavity, front_lip + lip


def screw_holes():
    shoulder = SPLIT-2
    counterbores = seats(FRONT_SCREW, 2.2) + seats(REAR_SCREW, 2.2)
    through = seats(FRONT_SCREW, 1.15) + seats(REAR_SCREW, 1.15)
    return (counterbores.extrude(shoulder-BASE+.01).translate([0, 0, BASE-.01])
            + through.extrude(SPLIT-shoulder+.01).translate([0, 0, shoulder]))


def wheel_window():
    r, c = WINDOW_ROUND, WINDOW_BEVEL
    profile = rect(-r, WINDOW_Z+r, WINDOW_RUN, SPLIT-WINDOW_Z).offset(r)
    layers = []
    for depth in (-.1, c):
        edge = profile.offset(c-depth).to_polygons()[0]
        layers.append(np.c_[np.full(len(edge), REAR_R-depth), edge])
    chamfer = Manifold.hull_points(np.vstack(layers))
    side = profile.extrude(WALL_THICKNESS+1).rotate([90, 0, 90])
    side = side.translate([REAR_R-WALL_THICKNESS-1, 0, 0]) + chamfer
    corner = Section([[(0, WINDOW_Z), (REAR_R-c, WINDOW_Z),
                       (REAR_R+1, WINDOW_Z-c-1), (REAR_R+1, SPLIT+1),
                       (0, SPLIT+1)]]).revolve(circular_segments=360, revolve_degrees=90)
    slot = side + side.mirror([1, 1, 0]) + corner.rotate([0, 0, -90])
    clearance = cylinder(0, 0, WHEEL_CLEAR, WINDOW_Z, SPLIT+1)
    return (slot + clearance).translate([AX, AY, 0])


def floor_openings():
    r, c = OPENING_R, OPENING_BEVEL
    opening = Section([[(0, BASE-.01), (r+c+.01, BASE-.01), (r, BASE+c),
                        (r, FLOOR+.01), (0, FLOOR+.01)]]).revolve(360)
    return opening.translate([0, BALL_Y, 0]) + btu_cuts()


def btu_cuts():
    tilt = np.radians(BTU_TILT)
    reach = CHANNEL_R*np.sin(tilt)+.01
    floor, rim = BTU_FLOOR, BTU_RIM
    e, k, h = BTU_EDGE, BTU_CORNER, CHANNEL_CHAMFER
    channel = cylinder(0, 0, CHANNEL_R, (BASE-BALL_Z-reach)/np.cos(tilt), -floor)
    cup = Section([[(0, -floor-h), (CHANNEL_R, -floor-h), (CHANNEL_R+h, -floor),
                    (BTU_BORE-k, -floor), (BTU_BORE, -floor+k), (BTU_BORE, -rim-e),
                    (BTU_BORE+e+.01, -rim+.01), (0, -rim+.01)]]).revolve(360)
    return Manifold.batch_boolean([on_btu_axis(channel + cup, angle) for angle in BTU_ANGLES], am.OpType.Add)


def btu_seats(name):
    e = BTU_EDGE
    seats = []
    rim, end = BTU_RIM, BTU_END
    body = Section([[(0, -end), (BTU_OUTER, -end), (BTU_OUTER, -rim-e),
                     (BTU_OUTER-e, -rim), (0, -rim)]]).revolve(360)
    for angle in BTU_ANGLES:
        points = on_btu_axis(body, angle).to_mesh().vert_properties[:, :3]
        shadow = points.copy()
        shadow[:, 2] = BASE
        seats.append(Manifold.hull_points(np.vstack([points, shadow])))
    seats[2] -= pcb_slots(name)
    inside = outline(0).extrude(MB_SEAT-BASE).translate([0, 0, BASE])
    return (Manifold.batch_boolean(seats, am.OpType.Add) ^ inside) - battery_rim()


def pcb_slots(name):
    c, r = SENSOR_SLOT_CLEAR, SENSOR_SLOT_ROUND
    end = rect(-c, -PCB_TOP-c, LENGTH+2*c, BOARDS[name]["thickness"]+2*c)
    end = end.offset(-r, am.JoinType.Round).offset(r, am.JoinType.Round)
    slot = end.extrude(2*HALF).translate([0, 0, -HALF]).rotate([90, 0, 90])
    return Manifold.batch_boolean([slot.transform(pose(name, side)) for side in "LR"], am.OpType.Add)


def grooves():
    def rings(center, depth):
        annulus = seats(center, GROOVE_R) - seats(center, GROOVE_R-GROOVE_WIDTH)
        return annulus.extrude(depth+.01).translate([0, 0, BASE-.01])

    return rings(FRONT_GROOVE, .2) + rings(REAR_GROOVE, .4)


def post(center, r):
    c = SEAT_CHAMFER
    profile = Section([[(0, FLOOR-.01), (r, FLOOR-.01), (r, MB_SEAT-c), (r-c, MB_SEAT), (0, MB_SEAT)]])
    return profile.revolve(360).translate([*center, 0])


def chamfered(plan, top, c):
    body = plan.extrude(top-c-FLOOR+.01).translate([0, 0, FLOOR-.01])
    return (body + plan.offset(-c, am.JoinType.Round).extrude(c).translate([0, 0, top-c])).hull()


def foot(plan):
    return chamfered(plan.offset(FOOT_CHAMFER, am.JoinType.Round), FLOOR+FOOT_CHAMFER, FOOT_CHAMFER)


def rail(x, y0, y1, top):
    r = RAIL_WIDTH/2
    plan = Section.batch_hull([Section.circle(r, 180).translate([x+r, y]) for y in (y0+r, y1-r)])
    return chamfered(plan, top, RAIL_CHAMFER) + foot(plan)


def battery_rim():
    grow = BATTERY_ROUND+BATTERY_DEPTH
    rim = rect(-BATTERY_HALF_RUN-grow, BATTERY_REAR-grow, 2*(BATTERY_HALF_RUN+grow), BATTERY_RUN+2*grow)
    return rim.extrude(MB_SEAT+1).translate([0, 0, FLOOR-.5])


def supports():
    posts = [post(center, MB_POST_R) for center in (*MB_HOLES, MB_CORNER)]
    posts += [foot(Section.circle(MB_POST_R, 180).translate(center)) for center in (MB_HOLES[0], MB_CORNER)]
    return Manifold.batch_boolean(posts, am.OpType.Add) - battery_rim() + rails()


def rails():
    return pair(rail(MB_HALF+LOCATOR_GAP, *LOCATOR_Y, LOCATOR_TOP) + rail(MB_INNER, *GUARD_Y, MB_SEAT))


def trilobe():
    lobe = Section.circle(.6, 180)
    hole = Section.circle(1.1, 180) - Section.batch_boolean([
        lobe.translate([1.3*np.cos(a), 1.3*np.sin(a)]) for a in np.radians([180, 60, -60])], am.OpType.Add)
    return hole.offset(-.35, am.JoinType.Round).offset(.35, am.JoinType.Round)


def pilots():
    bottom = MB_SEAT-PILOT_DEPTH
    bore = trilobe().extrude(PILOT_DEPTH+.01).translate([0, 0, bottom])
    chamfer = Section([[(0, 11.2), (1.3, 11.2), (1.71, MB_SEAT+.01), (0, MB_SEAT+.01)]]).revolve(360)
    return Manifold.batch_boolean([(bore+chamfer).translate([x, y, 0]) for x, y in MB_HOLES],
                                  am.OpType.Add)


def sensor_cuts(name):
    clear = Manifold.sphere(SENSOR_CLEAR, 24)
    thickness = BOARDS[name]["thickness"]
    slot = edge_cuts().offset(SENSOR_CLEAR, am.JoinType.Miter).extrude(thickness+2*SENSOR_CLEAR)
    pcb = box(-HALF, HALF, -2*HALF, 2*HALF, -PCB_TOP, thickness-PCB_TOP)
    parts = [part.hull().minkowski_sum(clear) for part in (body(name) - pcb).decompose()]
    return [slot.translate([0, 0, -PCB_TOP-SENSOR_CLEAR])] + parts


def sensor_keepout(cuts):
    return Manifold.batch_boolean(cuts, am.OpType.Add) ^ box(-HALF, HALF, -2*HALF, 2*HALF, POCKET_BOTTOM, 40)


def sensor_pocket(cuts, world):
    slab = box(-HALF, HALF, -2*HALF, 2*HALF, POCKET_BOTTOM, FLOOR+.01)
    dx, dy = np.cross([0, 0, 1], world[:, 2])[:2]
    angle = np.degrees(np.arctan2(dy, dx))
    r = POCKET_ROUND
    grow = r-r/np.sqrt(2)
    rects = []
    for cut in cuts:
        part = cut ^ slab
        if not part.is_empty():
            x0, y0, x1, y1 = part.project().rotate(-angle).bounds()
            rects.append(rect(x0-grow, y0-grow, x1-x0+2*grow, y1-y0+2*grow))
    plan = Section.batch_boolean(rects, am.OpType.Add)
    plan = plan.offset(r, am.JoinType.Round).offset(-2*r, am.JoinType.Round).offset(r, am.JoinType.Round)
    return plan.rotate(angle).extrude(FLOOR-POCKET_BOTTOM+.02).translate([0, 0, POCKET_BOTTOM])


def sensor_seats(name, world):
    c, top, bottom = SENSOR_SEAT_CHAMFER, -PCB_TOP, -PCB_TOP-SENSOR_SEAT_RUN
    end, k = SENSOR_SEAT_FOOT, SENSOR_SEAT_FOOT_CHAMFER
    seats = []
    for (x, y), r in zip(sorted(BOARDS[name]["holes"], key=lambda hole: -world[2, :2] @ hole), SENSOR_SEAT_R):
        r = min(r, SENSOR_SEAT_FPC_R) if y > LENGTH/2 else r
        boss = Section([[(0, bottom), (end-k, bottom), (end, bottom+k), (r, top-c),
                         (r-c, top), (0, top)]]).revolve(360)
        seat = boss.translate([x, y, 0]).transform(world)
        points = seat.to_mesh().vert_properties[:, :3]
        shadow = points.copy()
        shadow[:, 2] = BASE
        seats.append(Manifold.hull_points(np.vstack([points, shadow])))
    seats[0] += foot(seats[0].project())
    return Manifold.batch_boolean(seats, am.OpType.Add) ^ box(-HALF, HALF, -2*HALF, 2*HALF, BASE, MB_SEAT)


def sensor_pilots(name, world):
    bore = trilobe().extrude(SENSOR_PILOT+.01).translate([0, 0, -PCB_TOP-SENSOR_PILOT])
    bores = Manifold.batch_boolean([bore.translate([x, y, 0]) for x, y in BOARDS[name]["holes"]], am.OpType.Add)
    return bores.transform(world) ^ box(-HALF, HALF, -2*HALF, 2*HALF, POCKET_BOTTOM, MB_SEAT)


def sensor_mounts(case, name):
    local = sensor_cuts(name)
    for side in "LR":
        world = pose(name, side)
        cuts = [m.transform(world) for m in local]
        case = case - sensor_keepout(cuts) - sensor_pocket(cuts, world) + sensor_seats(name, world) - sensor_pilots(name, world)
    return case


def encoder_board():
    board, encoder, _ = am.load(ENCODER_FILE).values()
    return board.project().hull(), board.bounding_box()[5], encoder.bounding_box()[5]


def on_encoders(part):
    return Manifold.batch_boolean([part.rotate([0, 0, turn]).translate([x, y, 0])
                                   for (x, y), turn in ENCODERS.values()], am.OpType.Add)


def bridge(board, encoder_top):
    under = FLOOR+encoder_top+ENCODER_CLEAR
    reach = R_OUT-SKIRT_CLEAR
    bore, c = HUB_R+BEARING_CLEAR, EDGE_CHAMFER
    _, y0, _, y1 = board.bounds()
    band = rect(-BRIDGE_HALF, -reach, 2*BRIDGE_HALF, 2*reach) ^ Section.circle(reach, 360)
    band = band.offset(-BAND_ROUND, am.JoinType.Round).offset(BAND_ROUND, am.JoinType.Round)
    ring = Section([[(bore, under), (THRUST_R, under), (THRUST_R, Z0-c), (THRUST_R-c, Z0),
                     (bore+c, Z0), (bore, Z0-c)]]).revolve(360)
    channel = rect(-reach, y0-BOARD_GAP, 2*reach, y1-y0+2*BOARD_GAP)
    return (chamfered(band, Z0-THRUST_STEP, c) + ring
            - channel.extrude(under-FLOOR+.01).translate([0, 0, FLOOR-.01])
            - Section.circle(bore, 360).extrude(Z0-FLOOR+.02).translate([0, 0, FLOOR-.01]))


def rims(board, board_top, cavity):
    walls = rect(-2*HALF, -2*HALF, 4*HALF, 4*HALF) - cavity
    end = rect(0, -REAR_R, REAR_R, 2*REAR_R) ^ Section.circle(REAR_R-WALL_THICKNESS/2, 360)
    ring = board.offset(BOARD_GAP+RIM_WIDTH, am.JoinType.Round) ^ end
    plans = []
    for (x, y), turn in ENCODERS.values():
        place = lambda section: section.rotate(turn).translate([x, y])
        plan = (place(ring) + walls).offset(RIM_BLEND, am.JoinType.Round).offset(-RIM_BLEND, am.JoinType.Round)
        plans.append(plan ^ place(end) - place(board.offset(BOARD_GAP, am.JoinType.Round)))
    return Section.batch_boolean(plans, am.OpType.Add).extrude(board_top).translate([0, 0, FLOOR])


def board_holes():
    au, av = EC05E_AXIS
    hole = trilobe().extrude(FLOOR-BASE+.02).translate([0, 0, BASE-.01])
    return Manifold.batch_boolean([hole.translate([u-au, av-v, 0]) for u, v in BOARD_HOLES], am.OpType.Add)


def battery_pocket(cavity):
    bottom = FLOOR-BATTERY_DEPTH
    rings = []
    for rise in (0, BATTERY_DEPTH+.01):
        radius = BATTERY_ROUND+rise
        half = BATTERY_HALF_RUN+radius
        sides = rect(-half, BATTERY_REAR, 2*half, BATTERY_RUN+radius)
        rear = seats((BATTERY_HALF_RUN, BATTERY_REAR), radius)
        points = (sides+rear).to_polygons()[0]
        rings.append(np.c_[points, np.full(len(points), bottom+rise)])
    limit = cavity.extrude(BATTERY_DEPTH+.02).translate([0, 0, bottom-.01])
    return Manifold.hull_points(np.vstack(rings)) ^ limit


def shell(name):
    cavity, lip = wall_profiles()
    inside = cavity.extrude(SPLIT-FLOOR+.01).translate([0, 0, FLOOR])
    tongue = lip.extrude(LIP_HEIGHT).translate([0, 0, SPLIT])
    case = skin() - inside + tongue + supports() + btu_seats(name)
    case = case - screw_holes() - pair(wheel_window())
    case = case - floor_openings() - grooves() - battery_pocket(cavity) - pilots()
    case = sensor_mounts(case, name)
    board, board_top, encoder_top = encoder_board()
    case = case + on_encoders(bridge(board, encoder_top)) + rims(board, board_top, cavity)
    return case - on_encoders(board_holes())


if __name__ == "__main__":
    for name in sys.argv[1:] or BOARDS:
        case = shell(name)
        assert case.status().name == "NoError" and len(case.decompose()) == 1
        am.export({f"bottom_{name}": case}, Path(__file__).with_name(f"bottom_{name}.3mf"))
