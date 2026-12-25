"""REDO38: what burnt or blown-apart animals leave behind: steak and chops, raw meat and venison, roast venison (part 1: the chops and raw meat).
Usage: python tools/designs/redo38.py [name ...]   (writes the candidate; no name: all)
Designed in cm inside one group of size .01 per layer. Colour areas are inlaid skins (the body's own surface a hair proud).
Part 2: roast venison, the two birds, the grilled fish and the sashimi."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, grp
from he01 import R, euler
from people import unit, V
from redo15 import Field, el, sub, tube, inlay, lay

CAND = {}
OUT = {}
def piece(f): OUT[f.__name__] = f; return f
def tags(n):
    t = json.loads((ROOT / "food/props/food" / n / "meta.json").read_text(encoding="utf-8"))["tags"]; t.pop("scale", None); return t

def top(F, x, z):
    """Height of the upper surface above (x, z), or None."""
    y = 16.0
    while y > -1:
        e = F(V(x, y, z))
        if e < .005: return y
        y -= max(e*.7, .005)
    return None

def plan(circles, T, c, k=1.3):
    """Blended discs (x, z, r): the outline seen from above."""
    return [cyl(f"cut{i}", [x, T/2, z], r, T+4, c, blend=k if i else 0) for i, (x, z, r) in enumerate(circles)]

def slab(circles, notches, T, c, dome=None, soft=.6, k=1.3):
    """A thick cut: outline, flat underside, softly rounded edge; dome = (x, z, width, depth, crown) swells the top."""
    kids = plan(circles, T, c, k)+[sub(el(f"notch{i}", (x, T/2, z), (w, 14, d), c), blend=1.3) for i, (x, z, w, d) in enumerate(notches)]
    kids.append(box("faces", [0, T/2, 0], [34, T, 34], c, mode="intersect", blend=soft))
    if dome:
        x, z, w, d, crown = dome
        kids.append(el("dome", (x, 0, z), (w, 2*crown, d), c, mode="intersect", blend=soft*1.2))
    return [grp("slab", kids)]

def muscle(circles, c, T):
    return [cyl(f"m{i}", [x, T/2, z], r, 14, c) for i, (x, z, r) in enumerate(circles)]

def vein(n, pts, y, c):
    return tube(n, [(x, y, z, r) for x, z, r in pts], c)

def flecks(rng, inside, y, n, c):
    """Small slivers of fat, only well inside the muscle discs."""
    out = []; i = 0
    while i < n:
        x, z, r = inside[rng.randrange(len(inside))]
        a, q = rng.uniform(0, 6.28), math.sqrt(rng.random())*r*.82
        x, z = x+q*math.cos(a), z+q*math.sin(a)
        a = rng.uniform(-.6, .6); l = rng.uniform(.2, .55)
        out.append(tube(f"fleck{i}", [(x, y, z, .025), (x+l*math.cos(a)/2, y, z+l*math.sin(a)/2, rng.uniform(.06, .1)), (x+l*math.cos(a), y, z+l*math.sin(a)+.08, .02)], c))
        i += 1
    return out

def stripes(n, angle, xs, wide, T, c, centre=(0, 0)):
    """Grill bars: thin upright walls in plan, only through the top of the cut."""
    kids = [box(f"bar{i}", [x, T*.7+3, 0], [wide, 6, 30], c, round=.4) for i, x in enumerate(xs)]
    return grp(n, kids, at=[centre[0], 0, centre[1]], rotate=[0, angle, 0])

# ================================================================ steak and raw twin outline
STEAK = ((-4.2, 1.0, 4.85), (.6, .4, 5.25), (4.6, 1.6, 3.75), (-6.3, 2.3, 2.75), (2.8, 2.6, 3.7), (-2.2, -1.2, 4.4), (2.6, -1.5, 4.0))
STEAK_IN = ((-4.3, 1.9, 4.5), (.3, 1.35, 4.6), (4.7, 2.3, 3.05), (-6.6, 3.0, 2.4), (2.6, 3.5, 3.6), (-2.2, -.3, 3.7), (2.6, -.6, 3.3))

@piece
def steak():
    MEAT, FAT, SEAR, BONE, MARROW = "#94461f", "#c99452", "#35180a", "#dcc08c", "#9a5c36"
    T = 3.8
    body = slab(STEAK, [(-2.2, 6.9, 4.2, 3.0)], T, FAT, dome=(-.3, .5, 30, 20, 3.9), soft=1.0)
    F = Field(body)
    # fat rim a little inside, the muscle drawn over everything but the back edge
    inner = muscle([(x, z-.35, r-.1) for x, z, r in STEAK_IN], MEAT, T)
    red = inlay("muscle", body, inner, MEAT, .1, .9)
    bars = [grp("cross", [stripes("one", 45, [-5.2, -2.6, 0, 2.6, 5.2, 7.8], .6, T, SEAR),
                          stripes("two", -45, [-5.2, -2.6, 0, 2.6, 5.2, 7.8], .6, T, SEAR)]),
            grp("only", muscle([(x, z-.5, r-.55) for x, z, r in STEAK_IN], SEAR, T), mode="intersect")]
    grill = grp("grill", [grp("spots", bars), *[s for s in inlay("g", body, [bars[0]], SEAR, .22, 0)["children"][1:]]])
    meat = body+[red, grill]
    def bone_pts(path, r_up=.2):
        return [(x, (top(F, x, z) or T-.5)-r+r_up, z, r) for x, z, r in path]
    bar = [(-5.9, -.9, .62), (-3.6, -2.75, .6), (-.2, -3.4, .64), (2.8, -3.2, .62), (4.7, -2.0, .75)]
    stem = [(-.2, -3.3, .72), (-.5, -1.0, .56), (-.8, 1.0, .46), (-1.2, 2.8, .28)]
    bone = [tube("bar", bone_pts(bar, .28), BONE), tube("stem", bone_pts(stem, .26), BONE, .3),
            tube("bar_low", [(x, 1.0, z, r*.8) for x, z, r in bar], BONE),
            tube("marrow", [(x, y+r*.82, z, r*.3) for x, y, z, r in bone_pts(bar[1:4], .28)], MARROW)]
    about = "Mass: one thick grilled T-bone, twin of the raw steak: the same outline with its notch, a swollen top, a browned fat rim along the back, crossed grill bars lying in the surface and a flush T of bone."
    return about, tags("steak"), [lay("Beef", meat, .42), lay("Bone", bone, .5)]

# ================================================================ pork chops
PORK = ((-3.4, .5, 4.5), (-.7, .2, 4.7), (1.5, -.2, 3.4), (-4.9, -.6, 3.2), (-2.6, 1.3, 4.1), (1.2, -2.2, 2.4), (3.3, -2.6, 1.6), (2.7, 2.7, 1.7))
PORK_NOTCH = [(5.4, .8, 4.2, 2.6)]
PORK_EYE = ((-3.4, .3, 3.5), (-1.2, .1, 3.6), (-4.4, -.7, 2.5), (-2.4, 1.2, 3.1))
RIB = [(-4.0, -3.1, .55), (-1.0, -4.0, .75), (2.2, -3.8, .85), (5.0, -3.0, .82), (7.2, -1.5, .78), (8.4, .4, .8)]

def chop_pork(raw):
    MEAT, FAT, BONE = ("#d9737a", "#f4ddd0", "#ead6b4") if raw else ("#a9621f", "#d69a48", "#e2c48c")
    DARK, PALE, SEAR = "#c4565f", "#f7e6dc", "#6a320e"
    T = 2.8
    body = slab(PORK, PORK_NOTCH, T, FAT, dome=None if raw else (-1.4, 0, 24, 18, 3.3), soft=.6 if raw else .9)
    # the meat round the rib, thinning toward the free end of the bone
    body.append(tube("sheath", [(-.5, 1.3, -3.7, 1.3), (2.2, 1.35, -3.6, 1.3), (4.6, 1.45, -3.0, 1.2), (6.2, 1.55, -2.2, .85)], FAT, .7))
    F = Field(body)
    inner = muscle([(-3.2, .1, 4.0), (-1.0, -.2, 4.1), (1.6, -.5, 2.7), (-4.3, -1.0, 2.8), (-2.3, .7, 3.6), (1.4, -2.3, 1.9), (3.4, -2.7, 1.1), (2.6, 2.4, 1.2)], MEAT, T)
    meat = body+[inlay("muscle", body, inner, MEAT, .1, .7)]
    if raw:
        meat.append(inlay("eye", body, muscle(PORK_EYE, "#e58d90", T), "#e58d90", .14, .9))
        ring = [vein("seam_a", ((-6.6, -1.6, .06), (-5.0, -2.5, .2), (-2.6, -2.5, .22), (-.4, -2.0, .2), (1.4, -.8, .27), (2.0, .9, .2), (1.5, 2.6, .18), (.2, 3.6, .06)), T, PALE),
                vein("seam_b", ((2.0, .9, .14), (3.0, .2, .16), (3.6, -.9, .1), (4.4, -1.6, .03)), T, PALE),
                vein("seam_c", ((-.4, -2.0, .12), (.8, -2.6, .1), (2.4, -2.5, .04)), T, PALE),
                el("fat_eye", (2.9, T, -.9), (1.2, .8, .8), PALE, rotate=[0, 35, 0]),
                el("fat_eye2", (1.3, T, 1.9), (.55, .8, 1.0), PALE)]
        ring += flecks(random.Random(3), PORK_EYE, T, 22, PALE)
        meat.append(inlay("marbling", body, ring, PALE, .2, 0))
    else:
        bars = [stripes("bars", 38, [-6.6, -4.4, -2.2, 0, 2.2], .7, T, SEAR, (-1.2, 0)),
                grp("only", muscle(PORK_EYE, SEAR, T), mode="intersect")]
        g = inlay("g", body, [bars[0]], SEAR, .24, 0)["children"]
        meat.append(grp("grill", [grp("spots", bars), *g[1:]]))
        seam = [vein("seam", ((-5.6, -2.3, .05), (-3.0, -2.7, .2), (-.4, -2.1, .2), (1.4, -.8, .24), (1.9, 1.0, .18), (1.0, 2.9, .04)), T, "#e0a850")]
        seam[0]["points"] = [[x, round((top(F, x, z) or T), 3), z, r] for x, y, z, r in seam[0]["points"]]
        meat.append(inlay("fat_seam", body, seam, "#e0a850", .3, 0))
    rib = [(x, 1.75+.04*x if x < 4 else 1.85, z, r) for x, z, r in RIB]
    rib = [((x, (top(F, x, z) or y)-r+.14, z, r) if x < 3 else (x, y, z, r)) for x, y, z, r in rib]
    bone = [tube("rib", rib, BONE),
            tube("rib_low", [(x, 1.0, z, r*.85) for x, z, r in RIB[:4]], BONE, .4),
            sub(tube("groove", [(3.4, 2.95, -3.2, .12), (5.6, 2.8, -2.25, .2), (7.2, 2.85, -.95, .12)], "#b89468"), blend=.25),
            el("marrow", (8.75, rib[-1][1], .95), (.75, .8, .6), "#a9664a", rotate=[0, 30, 0])]
    return body, meat, bone

@piece
def pork_chop():
    _, meat, bone = chop_pork(False)
    about = "Mass: a browned pork chop, twin of the raw one: broad kidney cut with a fat rim round the front, a curved rib along the back that runs out past the meat, a notch under it and soft slanting grill bars."
    return about, tags("pork_chop"), [lay("Pork", meat, .42), lay("Bone", bone, .5)]

@piece
def raw_pork_chop():
    _, meat, bone = chop_pork(True)
    about = "Mass: a raw pork chop: broad kidney cut with a pale fat rim, pink meat with a paler eye, a curving fat seam and fine marbling, a curved rib along the back running out past the meat."
    return about, tags("raw_pork_chop"), [lay("Pork", meat, .42), lay("Bone", bone, .5)]

# ================================================================ lamb chops
EYE = ((-.55, 3.9, 2.85), (-.3, 3.0, 2.6), (.3, 4.4, 2.4))

def chop_lamb(raw):
    MEAT, FAT, BONE = ("#b82c42", "#f3dfd0", "#efdcbc") if raw else ("#8c4020", "#c99250", "#ddc08a")
    PALE, SEAR = "#f6e3da", "#33170a"
    T = 2.9
    body = slab(((-.55, 3.9, 3.25), (-.2, 2.6, 2.9), (.6, 4.6, 2.5), (1.1, 1.0, 1.5), (1.35, -.1, 1.0)), [(-3.4, -.1, 3.0, 3.6)], T, FAT,
                dome=None if raw else (-.3, 3.4, 13, 17, 3.4), soft=.7 if raw else 1.0)
    body.append(tube("sheath", [(1.5, 1.35, 2.4, 1.2), (1.3, 1.45, .2, 1.15), (1.2, 1.55, -1.4, .85), (1.2, 1.6, -2.2, .6)], FAT, .7))
    F = Field(body)
    inner = muscle([(x+.6, z+.45, r-.1) for x, z, r in EYE]+[(1.3, 1.2, 1.15)], MEAT, T)
    meat = body+[inlay("muscle", body, inner, MEAT, .1, .6)]
    if raw:
        marks = [vein("crescent", ((-2.3, 2.1, .04), (-.9, 2.3, .2), (.4, 3.1, .2), (.9, 4.5, .16), (.4, 5.8, .04)), T, PALE),
                 vein("branch", ((.4, 3.1, .12), (1.4, 3.0, .1), (2.3, 3.5, .03)), T, PALE),
                 vein("tail", ((1.0, 1.9, .03), (1.4, .9, .14), (1.6, -.2, .05)), T, PALE)]
        marks += flecks(random.Random(11), EYE, T, 18, PALE)
        meat.append(inlay("marbling", body, marks, PALE, .2, 0))
        meat.append(inlay("strip", body, [vein("bone_meat", ((1.2, .4, .3), (1.2, -1.0, .36), (1.2, -2.0, .2)), 2.4, MEAT)], MEAT, .18, 0))
    else:
        bars = [grp("cross", [stripes("bars", 50, [-2.1, 0, 2.1, 4.2], .55, T, SEAR, (-.4, 3.6)), stripes("bars2", -50, [-2.1, 0, 2.1, 4.2], .55, T, SEAR, (-.4, 3.6))]),
                grp("only", muscle([(x, z+.2, r-.35) for x, z, r in EYE], SEAR, T), mode="intersect")]
        g = inlay("g", body, [bars[0]], SEAR, .22, 0)["children"]
        meat.append(grp("grill", [grp("spots", bars), *g[1:]]))
        meat.append(inlay("strip", body, [vein("bone_meat", ((1.3, 1.6, .25), (1.2, -.2, .4), (1.2, -2.2, .25)), 2.4, MEAT)], MEAT, .16, 0))
    y = lambda x, z, r: (top(F, x, z) or T)-r+.14
    path = [(.9, 5.6, .3), (2.0, 4.3, .5), (2.1, 2.4, .62), (1.55, .4, .64), (1.25, -1.6, .6)]
    bare = [(1.25, 1.6, -1.6, .6), (1.15, 1.8, -3.4, .55), (1.25, 2.05, -5.2, .52), (1.6, 2.35, -6.5, .58)]
    pts = [(x, y(x, z, r), z, r) for x, z, r in path[:-1]]
    bone = [tube("rib", pts+bare, BONE),
            el("knob", (1.66, 2.37, -6.55), (1.3, 1.05, 1.0), BONE, blend=.35, rotate=[0, -20, 0]),
            tube("rib_low", [(x, 1.0, z, r*.75) for x, z, r in path[1:]], BONE, .3),
            sub(tube("groove", [(1.3, 2.4, -2.0, .08), (1.18, 2.45, -3.6, .2), (1.3, 2.68, -5.4, .08)], "#c4a272"), blend=.2)]
    return meat, bone

@piece
def lamb_chop():
    meat, bone = chop_lamb(False)
    about = "Mass: a grilled lamb chop, twin of the raw one: a small round eye of meat with a browned fat cap and crossed grill bars, a long clean rib reaching back and rising to a small knob."
    return about, tags("lamb_chop"), [lay("Lamb", meat, .42), lay("Bone", bone, .45)]

@piece
def raw_lamb_chop():
    meat, bone = chop_lamb(True)
    about = "Mass: a raw lamb chop: a small round eye of red meat with a pale fat cap, a curved fat seam and fine marbling, a long clean rib reaching back and rising to a small knob."
    return about, tags("raw_lamb_chop"), [lay("Lamb", meat, .42), lay("Bone", bone, .45)]

# ================================================================ lumps
def facet(n, at, nrm, c, blend=.5):
    """A knife cut: everything beyond the plane through `at` with normal `nrm` goes."""
    nn = unit(V(*nrm)); u = unit(__import__("numpy").cross(nn, V(0, 0, 1) if abs(nn[2]) < .9 else V(1, 0, 0))); v = __import__("numpy").cross(u, nn)
    M = __import__("numpy").column_stack([u, nn, v])
    return box(n, R(V(*at)+nn*10), [30, 20, 30], c, rotate=euler(M), mode="sub", blend=blend)

def surface_line(F, pts, lift=0.0):
    """Points (x, z, r) laid on the top of a lump."""
    out = []
    for x, z, r in pts:
        y = top(F, x, z)
        if y is not None: out.append((x, round(y+lift, 3), z, r))
    return out

def round_line(F, n, cx, pts, c):
    """A line round a lump lying along x: points (x, angle from top toward +z, r), cast inward onto the surface."""
    out = []
    for x, a, r in pts:
        a = math.radians(a); d = V(0, math.cos(a), math.sin(a)); o = V(x, cx, 0)+d*14
        try: p, _ = F.hit(o, -d)
        except ValueError: continue
        out.append((*[round(float(v), 3) for v in p], r))
    return tube(n, out, c)

@piece
def raw_meat():
    RED, FAT, GRAIN = "#b92c3e", "#f1dac8", "#d96874"
    body = [el("main", (-.6, 3.0, 0), (11.6, 7.6, 8.8), RED),
            el("lobe", (3.6, 2.4, 1.0), (7.6, 6.0, 7.4), RED, blend=1.2),
            el("knob", (-4.2, 3.2, -1.2), (5.8, 7.4, 6.4), RED, blend=.6),
            el("heel", (1.0, 2.0, -2.6), (7.0, 4.6, 5.0), RED, blend=1.0),
            facet("cut_under", (0, .15, 0), (0, -1, 0), RED, .5),
            facet("cut_top", (1.0, 5.7, 0), (.2, 1, .12), RED, .7),
            el("swell", (3.4, 4.3, -.6), (4.6, 3.6, 4.4), RED, blend=.6),
            facet("cut_end", (5.6, 3, 1.0), (1, .42, .3), RED, .4),
            facet("cut_front", (0, 3, 3.9), (-.1, .5, 1), RED, .45),
            facet("cut_back", (-1, 4.2, -3.3), (-.3, .6, -1), RED, .4),
            facet("cut_left", (-6.2, 3, -.5), (-1, .2, -.25), RED, .4),
            sub(tube("cleft", [(-1.4, 6.6, -4.4, .2), (-.6, 5.9, -1.8, 1.15), (-1.7, 5.7, .8, .9), (-2.0, 5.0, 4.6, .15)], RED), blend=1.0)]
    F = Field(body)
    seam = [tube("seam", surface_line(F, [(5.0, -2.2, .1), (4.1, -1.4, .24), (2.9, -1.7, .2), (2.0, -.9, .36), (1.2, -.2, .3), (1.3, .9, .22), (.4, 1.7, .34), (-.6, 1.8, .2), (-1.2, 2.8, .3), (-2.3, 2.9, .2), (-2.6, 4.2, .1)]), FAT),
            tube("seam_fork", surface_line(F, [(1.4, -.2, .2), (-.2, -1.4, .14), (-1.0, -2.8, .06)]), FAT),
            round_line(F, "seam_down", 3.0, [(5.0, -30, .2), (4.6, 0, .2), (4.1, 40, .24), (3.6, 75, .34), (3.4, 110, .18)], FAT),
            round_line(F, "seam_side", 3.0, [(-2.6, 55, .2), (-3.0, 80, .3), (-2.4, 105, .14)], FAT)]
    cap = [tube("cap", [(-5.6, 1.5, -3.2, .3), (-3.4, 2.6, -3.7, 1.0), (-1.2, 1.9, -4.0, .75), (1.0, 2.6, -3.9, 1.25), (3.0, 2.0, -3.3, .8), (4.6, 3.0, -2.6, .9), (5.4, 4.0, -1.4, .3)], FAT)]
    rng = random.Random(9)
    grain = []
    for i, x0 in enumerate((-5.2, -3.9, -1.9, -.4, 2.2, 3.4, 4.6)):
        z0 = rng.uniform(-2.8, -.4) if i % 2 else rng.uniform(-.6, 1.6)
        p = surface_line(F, [(x0+.62*t, z0+t, r) for t, r in ((0, .03), (.7, .13), (1.5, .1), (2.3, .025))])
        if len(p) > 2: grain.append(tube(f"grain{i}", p, GRAIN))
    for i, (x, a) in enumerate(((-3.8, 70), (-.8, 82), (1.4, 68), (-1.8, -78), (2.0, -72), (-4.4, -62))):
        grain.append(round_line(F, f"side{i}", 3.0, [(x-.7, a-22, .03), (x, a, .13), (x+.5, a+22, .08), (x+.9, a+34, .025)], GRAIN))
    grain = [g for g in grain if len(g["points"]) > 1]; seam = [g for g in seam if len(g["points"]) > 1]
    meat = body+[inlay("fat_cap", body, cap, FAT, .08, .3), inlay("grain", body, grain, GRAIN, .12, 0), inlay("fat", body, seam, FAT, .24, .1)]
    about = "Mass: a rough thick chunk of raw meat: unequal rounded lobes with flat knife cuts and a cleft between two muscles, a forked fat seam over the top and down the sides, a fat cap at the back and fine grain lines."
    return about, tags("raw_meat"), [lay("Meat", meat, .4)]

@piece
def raw_venison():
    RED, SKIN, GRAIN = "#80162a", "#d3a0a0", "#9c2c3e"
    body = [el("butt", (-4.4, 2.9, -.2), (11.0, 7.2, 10.4), RED),
            el("belly", (-.8, 2.8, .5), (11.0, 6.6, 8.6), RED, blend=1.6),
            el("waist", (3.4, 2.3, .2), (9.4, 5.4, 6.4), RED, blend=1.4),
            el("nose", (7.6, 1.9, -.4), (6.0, 4.0, 4.6), RED, blend=1.2),
            facet("cut_under", (0, .15, 0), (0, -1, 0), RED, .7),
            facet("cut_butt", (-8.8, 3, 0), (-1, .35, .2), RED, .5),
            facet("cut_nose", (9.9, 2, 0), (1, .3, -.2), RED, .4),
            facet("cut_shoulder", (-4, 5.6, 2.4), (-.3, 1, .6), RED, 1.0),
            sub(tube("cleft", [(-9.4, 3.6, 1.6, .2), (-5.6, 6.9, 1.0, .55), (-1.4, 6.6, -.9, .5), (2.4, 5.2, -1.5, .35), (5.6, 4.3, -1.0, .05)], RED), blend=.9)]
    F = Field(body)
    lines = [tube("skin1", surface_line(F, [(-7.6, -1.2, .03), (-5.0, -.3, .16), (-2.6, -.9, .12), (-.2, .5, .17), (2.8, .7, .1), (5.6, -.1, .02)]), SKIN),
             tube("skin2", surface_line(F, [(-5.0, -.3, .1), (-4.2, -2.2, .09), (-2.4, -3.4, .02)]), SKIN),
             tube("skin3", surface_line(F, [(-.2, .5, .12), (.6, 2.2, .09), (2.4, 2.8, .02)]), SKIN),
             tube("skin4", surface_line(F, [(-6.8, 2.8, .02), (-4.8, 2.7, .11), (-2.6, 3.2, .02)]), SKIN),
             round_line(F, "side1", 2.6, [(-6.2, 45, .03), (-4.0, 74, .14), (-1.4, 68, .09), (.6, 88, .02)], SKIN),
             round_line(F, "side2", 2.6, [(1.8, -45, .02), (3.6, -68, .12), (6.0, -74, .02)], SKIN)]
    grain = []
    for i, (x, a) in enumerate(((-6.4, -30), (-3.4, -62), (-.6, -48), (2.0, 34), (-2.4, 48), (4.4, 60), (.2, 72), (-5.0, 96))):
        grain.append(round_line(F, f"grain{i}", 2.6, [(x-.9, a-20, .03), (x, a, .16), (x+1.1, a+18, .025)], GRAIN))
    grain = [g for g in grain if len(g["points"]) > 1]; lines = [g for g in lines if len(g["points"]) > 1]
    print([(g["name"], len(g["points"])) for g in grain+lines])
    meat = body+[inlay("grain", body, grain, GRAIN, .1, 0), inlay("silverskin", body, lines, SKIN, .2, .08)]
    about = "Mass: a lean dark haunch cut of venison: one long pear shape, broad and high at one end and drawn to a blunt nose, a soft cleft between its two muscles and a few thin pale sinews."
    return about, tags("raw_venison"), [lay("Venison", meat, .38)]

@piece
def roast_venison():
    CRUST, DARK, STRING, FACE, PINK, GROOVE = "#6e2c15", "#431606", "#c9a870", "#a45a48", "#d0606a", "#3a1406"
    body = [el("loin", (-.6, 4.8, 0), (18.6, 9.8, 10.8), CRUST),
            el("butt", (-5.8, 4.8, -.3), (10.6, 10.2, 11.6), CRUST, blend=1.0),
            el("front", (4.6, 4.3, .3), (12.0, 8.8, 9.6), CRUST, blend=1.0),
            facet("under", (0, .25, 0), (0, -1, 0), CRUST, .9),
            facet("carve", (8.4, 4, 0), (1, .2, .3), FACE, .35)]
    F0 = Field(body)
    ties = (-6.9, -3.1, .7, 4.5)
    def ring_pts(F, x, lift, r, a0=-128, a1=128, n=11):
        out = []
        for j in range(n):
            a = math.radians(a0+(a1-a0)*j/(n-1)); d = V(0, math.cos(a), math.sin(a)); o = V(x, 4.4, 0)+d*14
            p, nn = F.hit(o, -d); p = p+nn*lift; out.append((*[round(float(v), 3) for v in p], r))
        return out
    cuts = [sub(tube(f"bite{i}", ring_pts(F0, x, .28, .55), GROOVE), blend=1.1) for i, x in enumerate(ties)]
    body += cuts
    F = Field(body)
    string = [tube(f"string{i}", ring_pts(F, x, .1, .19, n=15), STRING) for i, x in enumerate(ties)]
    # one length along the top, knotted where it crosses the rings
    along = []
    for x in (-10.0, -8.6, -6.9, -5.0, -3.1, -1.2, .7, 2.6, 4.5, 5.8):
        y = top(F, x, .2)
        if y is not None: along.append((x, round(y+.14, 3), .2, .2))
    string.append(tube("string_along", along, STRING))
    for i, x in enumerate(ties):
        y = top(F, x, .2)
        string.append(el(f"knot{i}", (x, y+.22, .2), (.75, .55, .75), STRING))
    k = top(F, .7, .2)
    for i, s in enumerate((1, -1)):
        string.append(tube(f"end{i}", [(.7, k+.3, .2, .2), (.7+s*.5, k+.45, .2+s*.9, .18), (.7+s*1.3, (top(F, .7+s*1.3, .2+s*1.7) or k)+.15, .2+s*1.7, .14)], STRING))
    dark = [el("cap_a", (-5.4, 11.2, -.6), (7.4, 6, 7.4), DARK), el("cap_b", (-.8, 11.3, .8), (8.6, 6, 6.4), DARK), el("cap_c", (3.8, 10.4, -.8), (6.6, 6, 6.6), DARK),
            el("butt_end", (-11, 6.2, 0), (3.6, 5.5, 7), DARK)]
    # the carved end: crust round a browned ring and a pink heart, on the flat face only
    import numpy as np
    nn = unit(V(1, .2, .3)); u = unit(np.cross(nn, V(0, 1, 0))); v = np.cross(u, nn); M = np.column_stack([u, nn, v])
    c0 = V(8.4, 4, 0); c0 = c0+nn*float((V(7.6, 4.5, -.2)-c0)@nn)*0
    mid = V(7.9, 4.5, -.1); mid = mid+nn*float((c0-mid)@nn)
    face = lambda nm, ra, rb, col, rise: cyl(nm, R(mid+nn*(rise-.3)), 1, .6, col, rotate=euler(M)) | {"size": [2*ra, .6, 2*rb]}
    meat = body+[inlay("seared", body, dark, DARK, .1, .5), face("browned", 3.9, 3.7, FACE, .08), face("heart", 2.9, 2.7, PINK, .16)]+string
    about = "Mass: a dark tied roast of venison: a long haunch pinched into swells by four turns of string and one along the top, knotted with two loose ends, a seared dark top and one end carved to show a pink heart."
    return about, tags("roast_venison"), [lay("Venison", meat, .45)]


# ================================================================ birds
def chicken(raw):
    SKIN, TONE, FOLD, BONE, STRING = ("#eec5b0", "#e3a596", "#d99a8c", "#eadcc4", "#d9cfae") if raw else ("#d28420", "#b4620f", "#b8680f", "#ecd9ac", "#e2cf9c")
    body = [el("main", (0, 6.4, -2.6), (14.6, 12.6, 17.0), SKIN),
            el("breast", (2.4, 8.2, -3.8), (9.0, 9.6, 13.6), SKIN, blend=1.0, mirror="x"),
            el("rump", (0, 4.8, 4.6), (10.0, 8.0, 9.0), SKIN, blend=1.4),
            el("front", (0, 5.6, -9.4), (9.6, 8.2, 6.6), SKIN, blend=1.4),
            tube("neck", [(0, 5.0, -10.6, 2.4), (0, 4.0, -12.4, 1.7), (0, 3.4, -13.2, 1.35)], SKIN, .7),
            tube("tail", [(0, 4.4, 7.8, 2.3), (0, 4.0, 9.8, 1.5), (0, 4.8, 11.2, .7)], SKIN, .7),
            facet("under", (0, .15, 0), (0, -1, 0), SKIN, .8),
            sub(tube("keel", [(0, 13.6, -9.0, .1), (0, 13.45, -5.0, .42), (0, 13.3, -.4, .42), (0, 12.2, 3.4, .1)], TONE), blend=.9),
            sub(tube("neck_hole", [(0, 3.4, -14.2, .75), (0, 3.55, -13.1, .6)], FOLD), blend=.2)]
    # wings folded along the flanks: upper arm back to the elbow, forearm forward again, a pointed tip standing out
    body += [tube("wing_arm", [(5.4, 8.0, -8.2, 2.3), (8.0, 6.8, -4.8, 2.1), (9.2, 4.9, -1.4, 1.6)], SKIN, .3, mirror="x"),
             tube("wing_fore", [(9.2, 4.9, -1.4, 1.6), (9.7, 3.0, -4.6, 1.4), (9.0, 2.5, -8.0, 1.15)], SKIN, .2, mirror="x"),
             tube("wing_tip", [(9.0, 2.5, -8.0, 1.1), (9.4, 3.2, -9.0, 1.0), (9.5, 4.3, -9.2, .55)], SKIN, .2, mirror="x"),
             sub(tube("wing_crease", [(7.2, 6.4, -9.8, .1), (9.2, 4.7, -6.6, .5), (10.0, 4.2, -3.6, .1)], FOLD), blend=.3, mirror="x")]
    # legs: plump thighs, club-shaped drumsticks rising behind the body and crossed over each other
    for n, sx, hi in (("r", 1, .75), ("l", -1, -.75)):
        leg = [tube(f"thigh_{n}", [(sx*5.2, 4.8, -1.2, 2.5), (sx*7.0, 5.4, 2.4, 3.3), (sx*6.8, 6.4, 5.6, 2.7)], SKIN),
               tube(f"drum_{n}", [(sx*6.7, 6.4, 5.4, 2.3), (sx*5.8, 8.6+hi*.3, 8.2, 2.75), (sx*3.7, 10.6+hi*.6, 10.6, 2.0), (sx*1.2, 12.2+hi, 12.4, .95), (-sx*1.1, 12.9+hi, 13.6, .85)], SKIN, .5),
               el(f"ankle_{n}", (-sx*1.25, 12.95+hi, 13.7), (2.0, 1.8, 1.9), SKIN, blend=.35)]
        body.append(grp(f"leg_{n}", leg, blend=.25))
        body.append(sub(tube(f"leg_crease_{n}", [(sx*4.0, 9.8, -1.8, .06), (sx*5.8, 9.1, 1.8, .27), (sx*4.8, 8.2, 5.0, .25), (sx*3.0, 7.0, 7.4, .05)], FOLD), blend=.6))
    if raw:
        body += [sub(tube("fold_side", [(5.4, 2.0, 7.6, .06), (7.6, 2.8, 4.6, .25), (8.2, 2.4, 1.6, .06)], FOLD), blend=.3, mirror="x"),
                 sub(tube("fold_tail", [(-2.4, 6.6, 9.8, .08), (0, 6.6, 9.6, .25), (2.4, 6.6, 9.8, .08)], FOLD), blend=.3),
                 sub(tube("fold_neck", [(-2.6, 7.4, -11.4, .08), (0, 8.6, -11.6, .28), (2.6, 7.4, -11.4, .08)], FOLD), blend=.35)]
    spots = [el("tip_w", (9.5, 4.3, -9.2), (2.0, 1.8, 2.0), TONE, mirror="x")]
    if not raw:
        spots += [el("crown", (0, 14.4, -4.0), (10.5, 5.0, 14.0), TONE),
                  el("ankles", (0, 13.2, 13.2), (6.0, 4.6, 3.6), TONE)]
    else:
        spots += [el("ankles", (0, 12.95, 13.7), (5.4, 3.6, 2.6), TONE)]
    meat = body+[inlay("toasted" if not raw else "rosy", body, spots, TONE, .12, .5)]
    # string round the crossed ankles
    for i, z in enumerate((12.55, 13.15)):
        pts = []
        for j in range(13):
            a = 2*math.pi*j/12
            pts.append((2.35*math.cos(a), 12.75+1.85*math.sin(a), z+.25*math.sin(2*a), .24))
        meat.append(tube(f"string{i}", pts, STRING))
    meat += [el("knot", (0, 14.65, 12.85), (.9, .7, 1.0), STRING),
             tube("string_end", [(0, 14.65, 12.9, .22), (.9, 14.8, 12.4, .2), (1.8, 14.2, 11.9, .17)], STRING),
             tube("string_end2", [(0, 14.65, 12.9, .22), (-.8, 15.0, 13.3, .2), (-1.7, 14.5, 13.6, .17)], STRING)]
    bone = []
    for n, sx, hi in (("r", 1, .75), ("l", -1, -.75)):
        y = 12.9+hi
        bone += [tube(f"shaft_{n}", [(-sx*1.0, y, 13.4, .62), (-sx*2.1, y+.15, 14.6, .55), (-sx*2.6, y+.25, 15.2, .6)], BONE),
                 el(f"condyle_{n}a", (-sx*3.0, y+.6, 15.35), (1.35, 1.25, 1.35), BONE, blend=.3),
                 el(f"condyle_{n}b", (-sx*2.55, y-.15, 15.75), (1.35, 1.25, 1.35), BONE, blend=.3)]
    return meat, bone

def bird(name, raw, about):
    meat, bone = chicken(raw)
    layers = [lay("Poultry", meat, .55 if raw else .35), lay("Bone_drumsticks", bone, .5)]
    for l in layers: l["shapes"][0]["size"] = .009   # the bird is drawn a tenth large
    return about, tags(name), layers

@piece
def roast_chicken():
    return bird("roast_chicken", False, "Mass: a whole roast chicken on its back: two breast swells with the keel between, wings folded along the flanks with pointed tips out, plump thighs and drumsticks raised, crossed and tied, bone knuckles showing, a tail and neck stump; golden with a deeper brown on top.")

@piece
def raw_chicken():
    return bird("raw_chicken", True, "Mass: the uncooked twin of the roast chicken: pale skin with soft folds at the legs, tail and neck, rosier wing tips and joints, drumsticks crossed and tied with their bone knuckles showing.")

# ================================================================ grilled fish
@piece
def grilled_fish():
    from redo10 import poly
    SKIN, BACK, FIN, SEAR, FLESH, EYE_W, BLACK = "#c6913f", "#8c6730", "#80521f", "#48280f", "#dcb472", "#efe2b0", "#1c1209"
    body = [el("trunk", (.05, 1.9, 2.2), (8.2, 3.9, 16.4), SKIN),
            el("shoulder", (-.3, 1.95, 5.4), (8.0, 4.0, 11.4), SKIN, blend=1.0),
            el("rear", (-.1, 1.7, -3.4), (5.6, 3.2, 11.4), SKIN, blend=1.0),
            el("wrist", (0, 1.45, -8.4), (2.3, 2.2, 7.2), SKIN, blend=.8),
            el("head", (.1, 1.8, 9.8), (6.2, 3.5, 7.4), SKIN, blend=.8),
            el("snout", (.35, 1.5, 12.7), (2.5, 2.2, 3.4), SKIN, blend=.7),
            facet("under", (0, .1, 0), (0, -1, 0), SKIN, .5)]
    F = Field(body)
    def on(pts, lift=0.0):
        return [(x, round((top(F, x, z) or 1.5)+lift, 3), z, r) for x, z, r in pts]
    cuts = [sub(tube(f"score{i}", on([(-2.5, z-1.7, .08), (-1.1, z-.75, .42), (.4, z+.2, .5), (1.9, z+1.3, .1)], .1), FLESH), blend=.25) for i, z in enumerate((-3.4, .1, 3.6))]
    face = [sub(tube("gill", on([(-2.7, 8.9, .08), (-1.4, 7.9, .26), (.3, 7.5, .3), (1.8, 8.0, .26), (2.7, 9.1, .08)], .05), SEAR), blend=.2),
            sub(tube("mouth", [(1.75, 1.7, 11.7, .1), (1.45, 1.7, 13.2, .25), (.5, 1.6, 14.6, .22)], SEAR), blend=.15)]
    skin = body+cuts+face
    bars = [box(f"bar{i}", [-.1, 4.2, z], [9.5, 4.0, .45], SEAR, rotate=[0, -34, 0], round=.4) for i, z in enumerate((-5.2, -1.65, 1.85, 5.35))]
    back = [tube("back_band", [(-4.0, 2.6, -9.5, .8), (-3.9, 2.8, -3, 1.9), (-4.0, 3.0, 3, 2.1), (-3.8, 3.0, 8, 1.9), (-1.6, 3.6, 12.5, 1.1)], BACK)]
    meat = skin+[inlay("back", skin, back, BACK, .08, .4), inlay("grill", skin, bars, SEAR, .16, 0)]
    def fin(n, pts, y, t, c=FIN, **k):
        """A flat fin, outline (x, z) seen from above."""
        return grp(n, [poly("web", pts, -t/2, t/2, c)], at=[0, y, 0], rotate=[90, 0, 0], **k)
    tail = [grp("tail_fin", [el("lobe", (1.75, 1.35, -12.1), (2.1, 1.0, 5.6), FIN, rotate=[0, -40, 0], mirror="x"),
                             el("web", (0, 1.35, -11.2), (2.6, .9, 2.8), FIN, blend=.5)])]
    for i, (x, z) in enumerate(((2.7, -13.2), (1.6, -12.6), (-1.6, -12.6), (-2.7, -13.2))):
        tail.append(sub(tube(f"ray{i}", [(x*.2, 1.95, -10.8, .1), (x, 1.9, z, .17)], SEAR), blend=.08))
    meat += tail
    meat += [fin("dorsal", [(-3.0, 6.4), (-6.0, 3.8), (-5.6, .2), (-2.2, -4.4), (-1.8, 1.0)], 1.5, .7),
             fin("anal", [(1.5, -3.2), (3.9, -5.4), (3.0, -6.8), (.9, -7.4)], 1.2, .7),
             fin("pelvic", [(2.2, 6.2), (4.3, 3.6), (3.0, 3.2), (1.8, 4.2)], .8, .7)]
    pec = on([(.8, 7.2, .2), (1.3, 5.6, .55), (2.0, 3.8, .12)], .12)
    meat.append(tube("pectoral", pec, FIN, .1))
    ex, ez = -.45, 11.3; ey = top(F, ex, ez)
    meat += [el("eye_ring", (ex, ey-.15, ez), (2.0, .85, 2.0), EYE_W),
             el("pupil", (ex, ey+.17, ez+.05), (1.05, .55, 1.05), BLACK)]
    about = "Mass: a whole grilled fish lying on its side, head forward: tapered body with a darker back, three scored cuts showing pale flesh, dark grill bars, gill cover, mouth, eye, forked tail and dorsal, anal, pelvic and side fins."
    return about, tags("grilled_fish"), [lay("Fish", meat, .4)]

# ================================================================ sashimi
@piece
def sashimi():
    FISH, FAT = "#f2763c", "#ffbe94"
    def one(n, at, tilt, yaw, phase):
        halves = [box("left", [-.85, -.08, 0], [2.75, 1.15, 5.0], FISH, round=.75, rotate=[0, 0, 7]),
                  box("right", [.85, -.08, 0], [2.75, 1.15, 5.0], FISH, round=.75, rotate=[0, 0, -7], blend=.5),
                  S("cylinder", "plan", [0, 0, 0], [4.7, 4, 5.7], FISH, mode="intersect", blend=.35)]
        body = [grp("cut", halves)]
        rings = []
        for i in range(5):
            r = 2.3+i*.9+phase*.6
            rings.append(grp(f"arc{i}", [cyl("o", [-4.0, 0, -.9], r+.08+.025*(i % 2), 8, FAT), cyl("i", [-4.0, 0, -.9], r-.07, 9, FAT, mode="sub")]))
        lines = grp("fat_lines", [grp("spots", rings), *inlay("l", body, [], FAT, .14)["children"][1:]])
        return grp(n, body+[lines], at=list(at), rotate=[0, yaw, tilt])
    meat = [one("slice_a", (-2.25, 1.22, .05), 19, 3, 0), one("slice_b", (0, 1.34, -.1), 23, -2, .4), one("slice_c", (2.2, 1.42, .1), 24, 4, .15)]
    about = "Mass: three slices of raw salmon leaning one on the next, each softly arched with rounded ends, pale fat lines running across in arcs flush with the surface."
    return about, tags("sashimi"), [lay("Fish", meat, .3)]


if __name__ == "__main__":
    for name in sys.argv[1:] or list(OUT):
        about, tg, layers = OUT[name]()
        d = ROOT / "food/props/food" / name / "candidates"
        path = d / (CAND.get(name, "c02")+".json")
        path.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float), encoding="utf-8")
        print(name, path.stem, path.stat().st_size//1024, "KB")
