"""Panel rework P05 (FORM RULE 17) on round bodies: every cutter is a sector round the body's own axis, so a line is either
a ring parallel to a rim or lies in a plane through the axis. Starts from each spec.json, writes the next free candidate.
Run: python tools/designs/sk_p05.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp, lin, rad
from scifi_kit import *
from panel_lines import follow

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"

def walk(shapes):
    for s in shapes:
        yield s
        yield from walk(s.get("children", []))
def get(d, name): return next(s for s in walk(d.get("children") or [x for l in d["layers"] for x in l["shapes"]]) if s.get("name") == name)
def colour(s): return next(x["color"] for x in walk([s]) if x.get("color"))
def drop(g, *names): g["children"] = [k for k in g["children"] if k["name"] not in names]

def sector(n, a, half, z0, z1, R, c, ri=0, corner=.03, rnd=0, **k):
    """Slice of the z axis: angle a (degrees from +y, towards -x) +- half, z0..z1, radius R (from ri)."""
    d, L, h = z1-z0, 2*R, math.radians(half)
    kids = [cyl("disc", [0, 0, 0], R, d, c, axis="z", round=rnd)]
    if ri: kids.append(cyl("core", [0, 0, 0], ri, d+1, c, axis="z", mode="sub"))
    kids += [box(f"side{s:+d}", [s*math.cos(h)*L, -math.sin(h)*L, 0], [2*L, 4*L, d+1], c, rotate=[0, 0, -s*half], mode="sub", blend=corner) for s in (1, -1)]
    return grp(n, kids, at=(0, 0, (z0+z1)/2), rotate=[0, 0, a], **k)
def below(n, z, R, c, depth=1.0, **k): return cyl(n, [0, 0, z-depth/2], R, depth, c, axis="z", **k)   # ring line at z
def seam(n, kids, d=.009, **k): return grp(n, kids, mode="seam", blend=d, **k)


def engine_plasma(d):
    drum = get(d, "rear_drum"); c = colour(get(drum, "covers")); hull = colour(get(drum, "o"))
    drop(drum, "covers")
    drum["children"] += [
        # right: margin panel whose narrow tail runs over the front rim and down the end face
        seam("panel_r", [sector("p", -60, 24, .17, .43, .7, c), sector("run", -60, 8, .3, .62, .7, c, blend=.04)]),
        sector("sunk", 60, 22, .19, .43, .7, hull, ri=.484, corner=.04, mode="sub"),
        seam("panel_b", [sector("p", 180, 30, .17, .43, .7, c)])]
    drop(get(d, "head"), "cap_line")                     # the clamps, notches and pipes already divide the head

def thruster_ball(d):
    sph = get(d, "sphere"); c = colour(get(sph, "split")); hull = colour(get(sph, "shell"))
    drop(sph, "split")
    pad = lambda n, a: grp(n, [{"name": "skin", "brush": "sphere", "at": [0, 0, .66], "size": [.828]*3, "color": hull, "blend": 0},
                               sector("cut", a, 21, .53, .77, .6, hull, corner=.05, mode="intersect")], blend=.004)
    sph["children"] += [pad("pad_a", -45), pad("pad_b", 135),
        seam("split", [below("aft", .50, .6, c), sector("run_a", 45, 17, .3, .77, .6, c, blend=.04),
                       sector("run_b", -135, 17, .3, .77, .6, c, blend=.04)])]

def engine_nozzle_petal(d):
    cast = get(d, "casting"); c = colour(get(cast, "cover_l")); hull = colour(get(cast, "rear_drum"))
    drop(cast, "cover_l", "cover_r")
    cast["children"] += [
        seam("cover_l", [sector("p", 42, 17, .17, .49, .66, c, ri=.5)]),
        # right: the panel's tail crosses onto the actuator ring and ends on its front face
        seam("cover_r", [sector("p", -42, 17, .17, .49, .66, c, ri=.5), sector("run", -42, 6, .3, .95, .85, c, ri=.5, blend=.04)])]
    for n, a in (("lid_l", 42), ("lid_r", -42)):
        g = get(d, n); lid = get(g, "lid")
        lid["children"] = [sector("plate", -.8, 11, .225, .415, .618, hull, ri=.56, corner=.02)]

def engine_rocket_piped(d):
    cast = get(d, "casting"); c = colour(get(cast, "cover_l")); hull = colour(get(cast, "drum"))
    drop(cast, "cover_l")
    # this part is at its primitive budget: single boxes, whose side faces cut a cylinder along the axis and whose ends cut rings
    b = lambda n, y, z0, z1, w, **k: box(n, [0, y, (z0+z1)/2], [w, .16, z1-z0], c, round=.2, **k)
    cast["children"] += [
        seam("cover_top", [b("p", .5, .27, .56, .39), b("run", .5, .12, .42, .14, blend=.04)], .008),
        seam("cover_low", [b("p", -.5, .27, .56, .39)], .008)]

def thrusters_quad(d):
    block = get(d, "block"); cans = get(block, "four"); c = colour(get(cans, "line"))
    drop(cans, "line")
    def cell(n, a0, kids):       # two opposite cans; inside the cell +y points away from the hub
        return seam(n, [grp("two", kids, repeat=rad(2, .5656854249492381, "z"))], .009, rotate=[0, 0, a0])   # the outermost group must be the seam
    panel = lambda: sector("p", 0, 30, .44, 1.06, .42, c)
    cans_grp = get(block, "cans")
    block["children"].insert(block["children"].index(cans_grp)+1,
                             cell("fwd", 45, [panel(), sector("run", 0, 9, .8, 1.3, .42, c, blend=.04)]))
    block["children"].insert(block["children"].index(cans_grp)+2,
                             cell("aft", 135, [panel(), sector("run", 0, 9, .2, .7, .42, c, blend=.04)]))
    lids = get(get(d, "lids"), "four")
    hull = colour(get(cans, "can"))
    lids["children"] = [sector("lid", 0, 14, .615, .865, .317, hull, ri=.27, corner=.02) if k["name"] == "lid" else k for k in lids["children"]]

def thrusters_six(d):
    cans = get(d, "cans"); cell = get(cans, "cell"); c = colour(get(cell, "joint")); hull = colour(get(cell, "can"))
    drop(cell, "joint")
    at_axis = lambda n, x, kids: seam(n, [grp("axis", kids, at=[x, .295, 0])], .008, mirror="y")
    panel = lambda: sector("p", 0, 32, .35, .72, .3, c)
    tail = lambda: sector("run", 0, 9, .14, .5, .3, c, blend=.035)
    cans["children"] += [at_axis("outer_l", -.54, [panel(), tail()]), at_axis("outer_r", .54, [panel(), tail()]), at_axis("middle", 0, [panel()])]
    h = get(d, "hatches")
    h["children"] = [grp("lid", [sector("plate", 0, 18, .43, .67, .248, hull, ri=.2, corner=.02)], at=[0, .295, 0]) if k["name"] == "lid" else k for k in h["children"]]

def fan_tiltrotor_pair(d):
    pod = get(get(d, "ducts"), "pod"); c = colour(get(pod, "cover")); hull = colour(get(pod, "skin"))
    lid = get(pod, "lid"); skin = get(pod, "skin")
    drop(pod, "joint", "cover", "lid")
    grown = dict(skin, name="grown", profile=[[r+.016, z] for r, z in skin["profile"]])
    pod["children"] += [        # pod frame: z is the duct axis (up), 180 is the front, -90 the outer side
        grp("hatch", [grown, sector("cut", -90, 13, -.03, .27, .75, hull, ri=.48, corner=.04, mode="intersect")], blend=.004),
        seam("girth", [below("low", -.12, .8, c)], .016),
        seam("front", [sector("p", 180, 27, -.04, .31, .7, c), sector("run", 180, 9, -.4, .1, .7, c, blend=.04)], .013)]
    br = get(d, "bridge"); front = get(br, "front"); fc = colour(front)
    face = [(-.21, -.28, .95), (.21, -.28, .95), (.33, -.16, .95), (.33, .16, .95), (.21, .28, .95), (-.21, .28, .95), (-.33, .16, .95), (-.33, -.16, .95)]
    front["children"] = [follow("face", face, margin=.06, corner=.035, c=fc),
                         box("over_top", [0, .26, .95], [.18, .34, .22], fc, round=.2, blend=.035)]

def exhaust_stack(d):
    cast = get(d, "casting"); course = get(cast, "course"); c = colour(course); hull = colour(get(cast, "body"))
    course["children"] = [cyl("above", [0, .875, 0], .4, .59, c)]
    up = dict(rotate=[-90, 0, 0])        # sector frame turned upright: angle = bearing from +z towards +x, minus 180
    cast["children"] += [
        seam("meridians", [sector("p", 70-180, 17, .58, .778, .36, c, corner=0)], .018, **up),   # exact planes through the axis: ring line to neck
        seam("meridians_b", [sector("p", -100-180, 22, .27, .47, .36, c)], .006, **up),
        grp("pad_side", [sector("plate", 95-180, 24, .275, .465, .253, hull, ri=.2, corner=.03)], **up)]

if __name__ == "__main__":
    fs = [engine_plasma, thruster_ball, engine_nozzle_petal, engine_rocket_piped, thrusters_quad, fan_tiltrotor_pair, thrusters_six, exhaust_stack]
    for f in fs:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        dirp = PARTS / ("vents" if f is exhaust_stack else "engines") / f.__name__
        d = json.loads((dirp/"spec.json").read_text())
        f(d)
        i = 1 + max(int(p.stem[1:]) for p in (dirp/"candidates").glob("c*.json"))
        (dirp/"candidates"/f"c{i:02}.json").write_text(json.dumps(d, indent=1))
        print(f.__name__, f"c{i:02}")
