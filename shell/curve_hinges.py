"""C-Hinge-17. Each pair shares a direction. A leaf gives its moving post, the signed run back to its frame
root, the start offset along the run and an optional root fillet radius."""
import am
import numpy as np
import shapely as sh

from top_blank import cylinder

BASE = 16.63
WIDTH = 1.0
THICK = .7
POST_R = 1.0
ROOT_R = .4
PAIRS = [
    ((.13, 1), (8.153, 38.05, 18.1, -.45), (10.551, 24.3, -17.3, -.45)),
    ((.046, 1), (21.6364, 33.34, 18.4, -1.56), (23.4336, 23.15, -18.4, -.45)),
    ((.52, 1), (38.206, 8.9, 15.3, 0), (34.266, -3.4, -16.7, -.45)),
    ((1, .8), (39.32, 27.656, 17.32, .92, ROOT_R), (25.85, 14.27, -17.1, -.45)),
    ((.52, -1), (34.995, -21.98, 14.58, 0), (24.0175, -24.9, -13.4, 0)),
    ((.142, 1), (37.7168, -31.75, -24.6, -.45), (38.0874, -14.63, 24.7, -1.35)),
    ((1, 0), (21.52, -35.96, 21.52, .25, ROOT_R), (6.64, -42.54, -23.46, -.45)),
    ((1, 0), (22.9, -44.55, 22.9, .25), (6.93, -46.57, -24.05, -.45)),
]


def outline(frame, root, axis, length, start, radius=0):
    """Leaf plan from its root along axis; a fillet turns the side facing +normal into the frame edge."""
    normal = np.array([-axis[1], axis[0]])
    low, high = root - normal*WIDTH/2, root + normal*WIDTH/2
    points = [low + start*axis, low + length*axis, high + length*axis]
    tangent = start
    if radius:
        path = sh.LineString([high + normal*radius + axis*t for t in (start, length)])
        clear = sh.get_parts(path.difference(frame.buffer(radius, quad_segs=64)))
        center = min((np.array(part.coords[0]) for part in clear), key=lambda p: p @ axis)
        contact = np.array(sh.shortest_line(sh.Point(center), frame).coords[-1])
        tangent = (center - root) @ axis
        v = contact - center
        end = np.arctan2(v @ normal, v @ axis) - 2*np.pi
        points.extend(center + radius*(np.cos(a)*axis + np.sin(a)*normal) for a in np.linspace(-np.pi/2, end, 121))
        points += [contact + .3*v, high + start*axis + .25*normal]
    points.append(high + start*axis)
    return am.CrossSection([np.array(points)]).extrude(THICK).translate([0, 0, BASE]), tangent


def hinges(frame, buttons):
    section = sh.symmetric_difference_all([sh.Polygon(p) for p in frame.slice(BASE + THICK/2).to_polygons()])
    leaves, plan = {}, {}
    for i, (direction, *pair) in enumerate(PAIRS):
        for j, (x, y, run, start, *radius) in enumerate(pair):
            tip = np.array([x, y])
            delta = np.array(direction) * run
            length = np.linalg.norm(delta)
            axis = delta / length
            root = tip - delta
            angle = np.degrees(np.arctan2(delta[1], delta[0]))
            beam, tangent = outline(section, root, axis, length, start, *radius)
            surface = am.line(buttons, x=x, y=y)[-1][1]
            post = cylinder(x, y, POST_R, BASE, surface - .85)
            joint = (beam ^ frame).translate([-root[0], -root[1], 0]).rotate([0, 0, -angle])
            assert joint.volume() > 0 and len(joint.decompose()) == 1
            assert (post ^ buttons).volume() > 0
            free = length - max(tangent, joint.bounding_box()[3]) - POST_R
            assert free >= 12
            leaf = beam + post
            for side, sign in (("R", 1), ("L", -1)):
                name = f"{2*i+j}{side}"
                leaves[name] = leaf if sign == 1 else leaf.mirror([1, 0, 0])
                plan[name] = {
                    "btn": f"{i//2}{side}",
                    "eb": ((tip - axis*POST_R)*[sign, 1]).tolist(),
                    "ef": ((tip - axis*(POST_R+free))*[sign, 1]).tolist(),
                    "free": free,
                }
    return leaves, plan
