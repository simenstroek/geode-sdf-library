"""SH04: twenty Norse kit pieces from the reference sheets (roofs, doors, windows, columns, walls, fences, hardware, stairs).
Usage: python tools/designs/sh04.py [type ...]   (writes the next free candidate, remembered in _scratch/sh04/numbers.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from ce04 import seg

W, WL, WD, G = "#8a5836", "#b57d49", "#6e4429", "#40281a"
PALE, PALE_D = "#c49a66", "#86603a"
IR, IR_D, IR_L = "#565a5f", "#383b3f", "#777c82"
ST, ST_L, ST_D = "#8f8d84", "#a5a398", "#6f6e68"
NS = ["home", "town"]
TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = ("norse/" + path, fn); return fn
    return f
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def M(m, **k): return {"material": m, **k}
def OAK(*f): return {"material": "oak", **({"finish": list(f)} if f else {})}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def torus(n, at, major, minor, c, axis="z", **k): return {"name": n, "preset": "torus", "at": R(at), "major": major, "minor": minor, "axis": axis, "color": c, "blend": 0, **k}
def walls2(x=1.5): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def stud(n, at, d, c=IR_L, **k): return ball(n, R(at), [d, d, d*.7], c, **k)


def cracks(n, rng, k, x0, x1, y0, y1, z, ln=(.15, .45), w=.008, dep=.024, axis="y", c=G):
    """k long thin splits cut into a face at z (facing +z), running along `axis` with a slight lean."""
    out = []
    for i in range(k):
        l = rng.uniform(*ln); lean = rng.uniform(-4, 4)
        if axis == "y":
            x = rng.uniform(x0, x1); y = rng.uniform(y0+l/2, max(y0+l/2, y1-l/2))
            out.append(box(f"{n}{i}", R([x, y, z]), R([w, l, dep]), c, mode="sub", rotate=[0, 0, r4(lean)]))
        else:
            y = rng.uniform(y0, y1); x = rng.uniform(x0+l/2, max(x0+l/2, x1-l/2))
            out.append(box(f"{n}{i}", R([x, y, z]), R([l, w, dep]), c, mode="sub", rotate=[0, 0, r4(lean*.6)]))
    return out


def plait(n, NI, NJ, d, cx, cy, zf, dark=G, light=WL, wd=None):
    """A plait of broad flat ribbons on a field whose face is z = zf, NI x NJ half-cells of size d, centred on (cx, cy).
    Every ribbon is unbroken and passes over and under in turn (the construction of ce04's panel_interlace)."""
    x0, y0 = cx-NI*d/2, cy-NJ*d/2
    seen, loops = set(), []
    for si in range(1, NI, 2):
        if (si, 0) in seen: continue
        i, j, di, dj, path = si, 0, 1, 1, []
        while True:
            path.append((i, j)); seen.add((i, j))
            if (i == 0 and di < 0) or (i == NI and di > 0): di = -di
            if (j == 0 and dj < 0) or (j == NJ and dj > 0): dj = -dj
            i, j = i+di, j+dj
            if (i, j) == (si, 0) and len(path) > 2: break
        loops.append(path)
    s = d/.144; wd = wd or d*.53; th = max(.016, .030*s); face = wd-d*.17
    hi, lo, mid = zf+.030*s, zf+.006*s, zf+.018*s
    pos = lambda i, j: np.array([x0+i*d, y0+j*d])
    out = []
    for li, path in enumerate(loops):
        m_ = len(path); pts = []
        edge = lambda i, j: i in (0, NI) or j in (0, NJ)
        def level(k):
            i, j = path[k % m_]; pi, pj = path[(k-1) % m_]
            return hi if ((i-pi)*(j-pj) > 0) == (i % 2 == 0) else lo
        for k in range(m_):
            i, j = path[k]
            if not edge(i, j): pts.append((*pos(i, j), level(k))); continue
            a, b, m = pos(*path[k-1]), pos(*path[(k+1) % m_]), pos(i, j)
            za = level(k-1) if not edge(*path[k-1]) else mid
            zb = level(k+1) if not edge(*path[(k+1) % m_]) else mid
            p0, p1 = (a+m)/2, (b+m)/2
            for u in np.linspace(0, 1, 5):
                p = (1-u)**2*p0+2*u*(1-u)*(m+(m-(p0+p1)/2)*.25)+u*u*p1
                pts.append((*p, (za+zb)/2))
        for k, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
            if np.linalg.norm(np.array(p[:2])-q[:2]) < 1e-4: continue
            out.append(seg(f"r{li}_{k}", p, q, r4(wd), r4(th), dark, over=r4(wd*.27)))
            out.append(seg(f"f{li}_{k}", np.add(p, (0, 0, .004)), np.add(q, (0, 0, .004)), r4(face), r4(th), light, over=r4(wd*.30)))
    return grp(n, out)


def log(n, at, length, r, c, rng, rot=(0, 0, 0), ends=(1, 1), ncr=3, end_c=PALE):
    """A round log along local x: split lines on the upper and front side, pale end grain with growth rings and a radial check."""
    kids = [cyl("trunk", [0, 0, 0], r, length, c, axis="x", round=.06)]
    for i in range(ncr):
        a = math.radians(rng.uniform(10, 120)); l = rng.uniform(.2, .55)*min(length, 1.6); x = rng.uniform(-(length-l)/2, (length-l)/2)
        kids.append(box(f"split{i}", R([x, r*math.sin(a), r*math.cos(a)]), R([l, .011, .045]), G, mode="sub", rotate=[r4(-math.degrees(a)+rng.uniform(-4, 4)), 0, 0]))
    out = [grp("body", kids)]
    for s, on in zip((-1, 1), ends):
        if not on: continue
        x = s*(length/2-.002)
        ring = lambda nm, ro, ri: grp(nm, [cyl("o", [x+s*.008, 0, 0], ro, .012, PALE_D, axis="x"), cyl("i", [x+s*.008, 0, 0], ri, .05, PALE_D, axis="x", mode="sub")], mode="sub")
        a = rng.uniform(0, 360)
        out.append(grp(f"end{s}", [cyl("grain", R([x, 0, 0]), r4(r*.87), .016, end_c, axis="x"), ring("ring1", r*.62, r*.53), ring("ring2", r*.30, r*.22),
                                   box("check", R([x+s*.008, .45*r*math.sin(math.radians(a)), .45*r*math.cos(math.radians(a))]), R([.014, .01, r*.95]), PALE_D, mode="sub", rotate=[r4(-a), 0, 0])]))
    return grp(n, out, at=R(at), rotate=list(rot))


# ================================================================ PART 1
@design("architecture/roofs/roof_boards")
def roof_boards():
    rng = random.Random(3)
    A, LN = 36.0, 2.30
    sa, ca = math.sin(math.radians(A)), math.cos(math.radians(A))
    def board(n, x, y, w, c, z0, z1):
        t = .052; cz = (z0+z1)/2
        kids = [box("b", R([0, 0, cz]), R([w, t, z1-z0]), c, bevel=.012)]
        for i in range(3):
            l = rng.uniform(.25, .8); z = rng.uniform(z0+l/2, z1-l/2) if i else z1-l/2+.02
            kids.append(box(f"split{i}", R([rng.uniform(-w*.32, w*.32), t/2, z]), R([.010, .030, l]), G, mode="sub", rotate=[0, r4(rng.uniform(-2.5, 2.5)), 0]))
        kids.append(box("nick", R([rng.choice((-1, 1))*w/2, 0, rng.uniform(z0+.3, z1-.3)]), [.035, .2, .09], c, mode="sub", rotate=[0, 40, 0]))
        kids.append(box("broken", R([rng.uniform(-w*.3, w*.3), 0, z1]), R([w*.4, .2, .09]), c, mode="sub", rotate=[0, r4(rng.uniform(25, 50)), 0]))
        return grp(n, kids, at=R([x, y, 0]), rotate=[0, r4(rng.uniform(-.5, .5)), 0])
    boards, pegs = [], []
    xs = [-.98, -.49, 0, .49, .98]
    for i, x in enumerate(xs):
        boards.append(board(f"under{i}", x, 0, .33+rng.uniform(-.02, .015), [W, WD, W, "#7d5031", W][i], -LN/2+rng.uniform(0, .06), LN/2-rng.uniform(0, .09)))
    for i, x in enumerate((-.735, -.245, .245, .735)):
        boards.append(board(f"over{i}", x, .045, .30+rng.uniform(-.015, .015), [WL, "#9c693f", "#a8723f", WL][i], -LN/2+rng.uniform(.02, .1), LN/2-rng.uniform(.02, .14)))
        for j, z in enumerate((-.62, .55)):
            px = x+rng.uniform(-.05, .05); pz = z+rng.uniform(-.04, .04)
            pegs += [cyl(f"peg{i}{j}", R([px, .072, pz]), .030, .028, G, round=.3), cyl(f"pin{i}{j}", R([px, .089, pz]), .014, .014, PALE_D, round=.4)]
    poles = [log(f"pole{i}", [0, -.108, z], 2.72, .088, WD, rng, ncr=2) for i, z in enumerate((-.62, .55))]
    h = LN/2*sa+.075
    roof = grp("slope", boards+pegs+poles, at=[0, r4(h), 0], rotate=[A, 0, 0])
    return ("Mass: one roof slope of nine boards running down it, five below and four lapping the gaps, on two round poles whose end grain shows at both sides. Cut: long splits, broken ends, nicks. Added: wooden pegs over the poles.",
            tags("roof", ["board roof", "plank roof", "wooden roof", "roof section", "lean-to roof"], "roof", {"Wood": OAK()}, setting=NS), [L("Wood", [roof], .8)])


@design("architecture/roofs/roof_thatch_ridge")
def roof_thatch():
    rng = random.Random(7)
    A = 45.0; SL = 1.72; WX = 2.6
    H = SL*math.sin(math.radians(A))+.16
    TH = ["#b4955a", "#c2a468", "#aa8b52", "#bb9c60"]
    TD = "#7c6238"
    courses = []
    for k in range(4):                                   # 0 = eave course
        z1 = SL-k*.40; z0 = max(0, z1-.62); c = TH[k]; y = .035+k*.024
        kids = [box("mat", R([0, 0, (z0+z1-.10)/2]), R([WX, .10, z1-.10-z0]), c, round=.15), box("shade", R([0, -.040, z1-.075]), R([WX-.03, .045, .11]), TD)]
        for t, (p, ln, wd) in enumerate(((.105, .19, .085), (.163, .25, .060), (.237, .15, .075))):
            n = int((WX-.08)/p)
            kids.append({**box(f"fringe{t}", R([(t-1)*.023, -.004*t, z1-.11+ln/2-.012]), [wd, ln, r4(.085-t*.012)], TH[(k+t) % 4], cone=.93), "rotate": [90, 0, 0], "repeat": lin(n, 1, 1, p, 0, 0)})
        for t, (p, dx) in enumerate(((.119, 0), (.197, .05))):
            kids.append(box(f"straw{t}", R([dx, .06, (z0+z1)/2+.05]), [.011, .05, .75], TD, mode="sub", repeat=lin(int((WX-.1)/p), 1, 1, p, 0, 0)))
        courses.append(grp(f"course{k}", [grp("lift", kids, at=R([0, 0, -z1]))], at=R([0, y, z1]), rotate=[-2.5, 0, 0]))
    thatch = grp("thatch", [grp("turn", courses, at=[0, r4(H), 0], rotate=[A, 0, 0])], mirror="z")
    ridge = [cyl("ridge_roll", [0, r4(H+.03), 0], .125, WX-.04, TH[1], axis="x", round=.25),
             box("ridge_ties", [0, r4(H+.03), 0], [.03, .4, .4], TD, mode="seam", blend=.02, repeat=lin(9, 1, 1, .29, 0, 0))]
    cross = [rod(f"cross{i}", (x+.11, .215, -.46), (x-.17, .215, .80), .048, W, round=.2) for i, x in enumerate((-.78, 0, .78))]
    wood = [rod("rail_hi", (-1.12, .135, .17), (1.12, .135, .17), .036, WD, round=.2), rod("rail_lo", (-1.12, .135, .56), (1.12, .135, .56), .036, WD, round=.2)]
    under = [box("sheath", [0, -.055, SL/2-.08], [WX-.14, .05, SL-.16], G),
             box("rafter", [r4(WX/2-.07), -.11, SL/2], [.11, .11, SL-.04], W, mirror="x"),
             box("barge", [r4(WX/2-.015), -.01, SL/2-.08], [.07, .12, SL-.14], WD, mirror="x")]
    frame = grp("frame", [grp("turn", under+wood, at=[0, r4(H), 0], rotate=[A, 0, 0])], mirror="z")
    z_eave = (SL-.08)*math.cos(math.radians(A))
    poles = [grp("front", [grp("turn", cross, at=[0, r4(H), 0], rotate=[A, 0, 0])]), grp("rear", [grp("turn", cross, at=[0, r4(H), 0], rotate=[A, 0, 0])], rotate=[0, 180, 0])]
    ties = grp("ties", [box("tie", [r4(WX/2-.07), .17, 0], [.11, .12, r4(2*z_eave-.1)], W, round=.06),
                        box("king", [r4(WX/2-.07), r4((H+.1)/2), 0], [.10, r4(H-.2), .11], WD)], mirror="x")
    return ("Mass: a two-slope thatched roof on rafters. Repeats: four lapped courses of thatch with ragged fringes and straw grooves, a bound ridge roll. Added: three pairs of crossed ridge poles lashed over the top with two rails, bargeboards and tie beams at the gables.",
            tags("roof", ["thatched roof", "thatch roof", "straw roof", "longhouse roof", "roof section"], "roof", {"Thatch": M("thatch"), "Wood": OAK()}, setting=NS),
            [L("Thatch", [thatch, *ridge], .95), L("Wood", [frame, ties, *poles], .8)])


@design("architecture/doors/lintel_interlace")
def lintel():
    rng = random.Random(11)
    Y0, H, D = .30, .52, .28
    cy = Y0+H/2
    beam = grp("beam", [box("b", [0, cy, 0], [1.80, H, D], W, bevel=.016),
                        box("field", [0, cy, D/2], [1.64, .37, .07], G, mode="sub", mirror="z"),
                        *cracks("top", rng, 3, -.8, .8, Y0+H-.03, Y0+H-.02, D/2, ln=(.3, .7), dep=.03, axis="x"),
                        box("check", [.9, cy+.05, 0], [.05, .012, .14], G, mode="sub")])
    knot = grp("knot", [plait("p", 18, 4, .086, 0, cy, D/2-.035, wd=.046)], mirror="z")
    stubs = grp("stubs", [box("stub", [.72, .17, 0], [.24, .34, .25], WD, bevel=.012),
                          box("s1", [.69, .08, .125], [.008, .19, .03], G, mode="sub", rotate=[0, 0, 3]),
                          box("s2", [.77, .13, .125], [.008, .15, .03], G, mode="sub", rotate=[0, 0, -2]),
                          cyl("peg", [.72, .25, .12], .026, .04, PALE_D, axis="z", round=.3)], mirror="x")
    return ("Mass: a heavy oak lintel on the two stubs of its jambs. Cut: a long sunk field on each face, splits. Carved: a four-strand plait of flat ribbons crossing over and under. Added: pegs.",
            tags("lintel", ["carved lintel", "door lintel", "carved beam", "interlace beam", "door head"], "wall", {"Wood": OAK("carved")}, setting=NS),
            [L("Wood", [beam, knot, stubs], .75)])


@design("architecture/doors/door_plank_strap")
def door_plank():
    rng = random.Random(5)
    frame = [grp("jambs", [box("j", [.56, 1.085, 0], [.13, 2.17, .42], WD, bevel=.012)]+cracks("c", rng, 3, .52, .60, .1, 2.0, .21, ln=(.3, .8)), mirror="x"),
             grp("head", [box("h", [0, 2.11, 0], [1.29, .14, .44], W, bevel=.014)]+cracks("c", rng, 2, -.55, .55, 2.08, 2.14, .22, axis="x")),
             box("sill", [0, .022, 0], [1.0, .044, .42], WD),
             grp("pegs", [cyl("p", [.56, 2.11, .22], .028, .03, PALE_D, axis="z", round=.3)], mirror="x")]
    LZ, T = .12, .07; fz = LZ+T/2
    leaf = []
    w = .992/5
    for i in range(5):
        x = -.496+w*(i+.5); top = 2.045-rng.uniform(0, .012); c = [W, WL, "#97623a", W, "#a06d42"][i]
        kids = [box("b", R([x, (top+.04)/2, LZ]), R([w-.008, top-.04, T]), c, bevel=.011)]
        kids += cracks("c", rng, 2, x-w*.28, x+w*.28, .06, 2.0, fz, ln=(.2, .7))
        kids += [box("chip", R([x+rng.uniform(-.06, .06), .04, fz]), [.045, .09, .05], G, mode="sub", rotate=[0, 0, r4(rng.uniform(-30, 30))])]
        leaf.append(grp(f"board{i}", kids))
    leaf.append(box("back", [0, 1.04, LZ-.022], [.97, 1.98, .02], G))
    leaf += [box(f"ledge{i}", [0, y, LZ-.055], [.93, .13, .05], WD, bevel=.008) for i, y in enumerate((.35, 1.04, 1.75))]
    leaf += [rod(f"brace{i}", (-.40, a, LZ-.052), (.40, b, LZ-.052), .045, WD) for i, (a, b) in enumerate(((.40, .99), (1.09, 1.70)))]
    metal = []
    xs = [-.496+w*(i+.5) for i in range(5)]
    for k, y in enumerate((.44, 1.62)):
        metal += [box(f"strap{k}", [-.014, y, fz+.008], [.98, .10, .022], IR, bevel=.004),
                  cyl(f"knuckle{k}", [-.505, y, fz+.01], .031, .17, IR_D, round=.2), cyl(f"pin{k}", [-.505, y, fz+.01], .017, .205, IR_L, round=.4),
                  grp(f"bolts{k}", [stud(f"b{i}", (x, y, fz+.022), .050) for i, x in enumerate(xs)])]
    for k, y in enumerate((.20, .63, 1.40, 1.86)):
        metal.append(grp(f"nails{k}", [stud(f"n{i}", (x, y, fz+.002), .040, IR_D) for i, x in enumerate(xs)]))
    metal += [box("plate", [.36, 1.10, fz+.006], [.085, .085, .018], IR_D, rotate=[0, 0, 45]), stud("boss", (.36, 1.10, fz+.02), .05),
              torus("ring", (.36, 1.015, fz+.036), .078, .016, IR, axis="z"), torus("eye", (.36, 1.095, fz+.03), .022, .010, IR_D, axis="x")]
    return ("Mass: a door of five thick upright planks in a plain timber frame. Cut: splits and chipped feet, gaps between the boards. Added: two iron straps on knuckle hinges with domed bolts, four rows of nail heads, a ring pull on a plate, pegs in the frame.",
            tags("door", ["plank door", "wooden door", "iron bound door", "longhouse door", "studded door"], "opening",
                 {"Wood": OAK(), "Wood_leaf": M("oak"), "Metal_leaf": M("iron")}, setting=NS, cut={"shape": "rect", "at": [0, 0, 0], "size": [1.11, 2.11]},
                 parts={"door": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-.505, 1.0, r4(fz+.01)], "axis": [0, 1, 0]}}),
            [L("Wood", frame, .75), L("Wood_leaf", leaf, .75), L("Metal_leaf", metal, .45, .8)])


@design("architecture/windows/shutters_plank")
def shutters():
    rng = random.Random(8)
    frame = [grp("jambs", [box("j", [.505, .535, 0], [.08, .99, .40], W, bevel=.01)], mirror="x"),
             box("sill", [0, .04, .01], [1.20, .08, .46], WD, bevel=.014), box("head", [0, 1.03, .01], [1.20, .09, .46], WD, bevel=.014),
             grp("pegs", [cyl("p", [.505, y, .20], .018, .02, G, axis="z", round=.3) for y in (.14, .93)], mirror="x")]
    LZ, T = .175, .055; fz = LZ+T/2
    layers = {}
    for side, s in (("left", -1), ("right", 1)):
        wood = []
        w = .462/3
        for i in range(3):
            x = s*(.003+w*(i+.5)); top = .985+rng.uniform(-.008, .026); bot = .075-rng.uniform(-.008, .024); c = [W, WL, "#98643b"][(i+(s > 0)) % 3]
            kids = [box("b", R([x, (top+bot)/2, LZ]), R([w-.007, top-bot, T]), c, bevel=.012)]
            kids += cracks("c", rng, 2, x-w*.25, x+w*.25, bot, top, fz, ln=(.14, .45))
            kids += [box("end", R([x+rng.uniform(-.05, .05), bot, fz]), [.018, .11, .06], G, mode="sub", rotate=[0, 0, r4(rng.uniform(-12, 12))]),
                     box("notch", R([x+rng.uniform(-.05, .05), top, fz]), [.04, .045, .09], G, mode="sub", rotate=[0, 0, 40])]
            wood.append(grp(f"board{i}", kids))
        wood.append(box("batten", R([s*.234, .53, LZ-.03]), [.42, .10, .03], WD))
        metal = []
        for k, y in enumerate((.27, .77)):
            metal += [box(f"strap{k}", R([s*.345, y, fz+.007]), [.30, .056, .020], IR, bevel=.004),
                      box(f"tip{k}", R([s*.19, y, fz+.007]), [.075, .075, .020], IR, rotate=[0, 0, 45]),
                      box(f"point{k}", R([s*.132, y, fz+.007]), [.034, .034, .020], IR, rotate=[0, 0, 45]),
                      cyl(f"knuckle{k}", R([s*.492, y, fz+.012]), .027, .12, IR_D, round=.2), cyl(f"pin{k}", R([s*.492, y, fz+.012]), .014, .15, IR_L, round=.4),
                      stud(f"bolt{k}a", (s*.19, y, fz+.019), .038), stud(f"bolt{k}b", (s*.31, y, fz+.019), .032), stud(f"bolt{k}c", (s*.43, y, fz+.019), .038)]
        layers["Wood_"+side] = L("Wood_"+side, wood, .75); layers["Metal_"+side] = L("Metal_"+side, metal, .45, .8)
    return ("Mass: a pair of plank shutters, closed in a slim timber frame, three uneven boards each on a batten. Cut: splits, ragged ends. Added: four iron strap hinges with diamond tips, knuckles and bolts.",
            tags("shutters", ["plank shutters", "window shutters", "wooden shutters", "shuttered window", "viking window"], "opening",
                 {"Wood": OAK(), "Wood_left": M("oak"), "Metal_left": M("iron"), "Wood_right": M("oak"), "Metal_right": M("iron")}, setting=NS,
                 cut={"shape": "rect", "at": [0, .04, 0], "size": [1.02, .98]},
                 parts={"left": {"layers": ["Wood_left", "Metal_left"], "joint": "hinge", "pivot": [-.492, .53, r4(fz+.012)], "axis": [0, 1, 0]},
                        "right": {"layers": ["Wood_right", "Metal_right"], "joint": "hinge", "pivot": [.492, .53, r4(fz+.012)], "axis": [0, 1, 0]}}),
            [L("Wood", frame, .75), *layers.values()])


@design("architecture/windows/window_louvred")
def louvred():
    rng = random.Random(4)
    frame = [grp("jambs", [box("j", [.465, .57, 0], [.10, .98, .40], W, bevel=.01)], mirror="x"),
             grp("sill", [box("s", [0, .05, .01], [1.18, .10, .46], WD, bevel=.014)]+cracks("c", rng, 2, -.5, .5, .03, .07, .24, axis="x")),
             grp("lintel", [box("h", [0, 1.11, .01], [1.18, .11, .46], W, bevel=.014)]+cracks("c", rng, 3, -.5, .5, 1.08, 1.14, .24, axis="x")),
             box("mullion", [0, .575, .09], [.075, .97, .13], W, bevel=.008),
             grp("sash", [box("out", [.375, .575, .12], [.09, .97, .08], WL, bevel=.006), box("in", [.062, .575, .12], [.055, .97, .08], WL, bevel=.006),
                          box("top", [.22, 1.035, .12], [.36, .06, .08], WL), box("bot", [.22, .125, .12], [.36, .06, .08], WL)], mirror="x"),
             grp("pegs", [cyl("p", [.465, y, .202], .020, .02, G, axis="z", round=.3) for y in (.16, .99)], mirror="x")]
    slats = grp("louvres", [grp("s", [box("slat", [0, 0, 0], [.27, .026, .125], WL, rotate=[34, 0, 0], bevel=.004)], at=[.21, .575, .075], repeat=lin(1, 12, 1, 0, .072, 0))], mirror="x")
    back = box("back", [0, .575, -.015], [.85, .95, .03], G)
    return ("Mass: a deep timber window frame with a projecting head board and sill, split by a mullion into two louvred panels. Repeats: twelve angled slats a side. Cut: grooves and splits. Added: sash stiles, pegs, a dark backing board.",
            tags("window", ["louvred window", "shutter window", "slatted window", "wooden window", "vent window"], "opening", {"Wood": OAK()}, setting=NS,
                 cut={"shape": "rect", "at": [0, .05, 0], "size": [1.03, 1.06]}),
            [L("Wood", frame+[slats, back], .75)])


@design("architecture/doors/step_carved_stone")
def step():
    rng = random.Random(21)
    H = .21
    cut = [box("field", [0, H, 0], [.80, .07, .43], ST_D, mode="sub"), box("endfield", [.585, H, 0], [.155, .07, .43], ST_D, mode="sub", mirror="x"),
           box("joint", [.465, H/2, 0], [.016, .5, .8], ST_D, mode="seam", blend=.016, mirror="x")]
    for i in range(15):                                   # worn, broken edges
        x = rng.uniform(-.68, .68); s = rng.choice((-1, 1)); top = rng.random() < .65
        cut.append(box(f"chip{i}", R([x, H if top else 0, s*.29]), R([rng.uniform(.07, .2), rng.uniform(.03, .07), rng.uniform(.03, .065)]), ST, mode="sub",
                       rotate=[45*s, r4(rng.uniform(-14, 14)), r4(rng.uniform(-10, 10))]))
    for i, (x, z) in enumerate(((-.71, .28), (.71, .29), (.70, -.28), (-.70, -.29))):
        cut.append(box(f"corner{i}", [x, H, z], [.09, .11, .09], ST, mode="sub", rotate=[35, 45, 20]))
    for i in range(5):
        cut.append(box(f"facet{i}", R([rng.uniform(-.6, .6), rng.uniform(.05, .13), .315]), [r4(rng.uniform(.15, .3)), .13, .07], ST, mode="sub", rotate=[r4(rng.uniform(-9, 9)), r4(rng.uniform(-9, 9)), r4(rng.uniform(-20, 20))]))
    slab = grp("slab", [box("b", [0, H/2, 0], [1.42, H, .56], ST, bevel=.022)]+cut)
    fy = H-.035
    carve = grp("carving", [plait("mid", 12, 6, .062, 0, 0, 0, dark=ST_D, light=ST_L, wd=.034),
                            grp("ends", [plait("end", 2, 8, .050, .585, 0, 0, dark=ST_D, light=ST_L, wd=.030)], mirror="x")], at=[0, fy, 0], rotate=[-90, 0, 0])
    return ("Mass: a long low stone slab in three lengths, a doorstep. Cut: two joints, sunk fields in the top, chipped edges and hewn front facets. Carved: a six-strand plait in the middle and a small one on each end, over and under.",
            tags("step", ["doorstep", "carved step", "stone step", "threshold", "carved stone"], "ground", {"Stone": M("stone", finish=["carved"])}, setting=NS),
            [L("Stone", [slab, carve], .9)])


@design("architecture/columns/column_cushion")
def column():
    rng = random.Random(2)
    plinth = grp("plinth", [box("b", [0, .10, 0], [.86, .20, .86], WD, bevel=.018),
                            grp("c", cracks("c", rng, 3, -.35, .35, .05, .17, .43, ln=(.08, .15)), mode="sub")])
    base = lathe("base", [0, .34, 0], [[.40, -.145], [.425, -.11], [.425, -.065], [.39, -.035], [.33, -.02], [.33, .005], [.36, .03], [.37, .065], [.35, .095], [.29, .115], [.275, .145]], W)
    shaft = grp("shaft", [lathe("s", [0, 1.23, 0], [[.275, -.76], [.278, -.3], [.262, .2], [.245, .6], [.232, .77]], W)]+
                [box(f"split{i}", R([.262*math.sin(a), y, .262*math.cos(a)]), R([.012, l, .06]), G, mode="sub", rotate=[0, r4(math.degrees(a)), r4(rng.uniform(-2, 2))])
                 for i, (a, y, l) in enumerate(((.3, .95, .65), (-.7, 1.5, .5), (1.5, 1.2, .7), (2.6, .9, .55), (3.9, 1.55, .6), (5.0, 1.05, .45)))])
    neck = lathe("neck", [0, 2.06, 0], [[.232, -.08], [.30, -.06], [.315, -.025], [.30, .01], [.25, .02], [.25, .04], [.28, .06], [.27, .08]], WL)
    y0, hw, Yc, r0, r1 = 2.13, .39, 2.52, .26, .56
    prof = [[r4(r0+(r1-r0)*math.sin(t)), r4(y0+(Yc-y0)*(1-math.cos(t))-2.37)] for t in np.linspace(0, math.pi/2, 12)]
    prof.append([r1, r4(2.62-2.37)])
    cush = grp("cushion", [box("cube", [0, r4((y0+2.62)/2), 0], [2*hw, r4(2.62-y0), 2*hw], W), lathe("bowl", [0, 2.37, 0], prof, W, mode="intersect")])
    def width(y):
        t = math.acos(max(-1, min(1, 1-(y-y0)/(Yc-y0)))); r = r0+(r1-r0)*math.sin(t)
        return math.sqrt(max(0, r*r-hw*hw))
    ys = np.linspace(2.19, Yc, 7)
    outline = [(-(width(y)-.028), y) for y in ys[::-1]]+[(width(y)-.028, y) for y in ys]
    rim = [seg(f"rim{i}", (a[0], a[1], hw), (b[0], b[1], hw), .034, .034, WL, over=.014) for i, (a, b) in enumerate(zip(outline, outline[1:]+outline[:1]))]
    face = grp("face", rim+[plait("knot", 4, 4, .086, 0, 2.375, hw-.006, wd=.040)])
    faces = [grp(f"side{a}", [face], rotate=[0, a, 0]) for a in (0, 90, 180, 270)]
    abacus = grp("abacus", [box("low", [0, 2.645, 0], [.85, .05, .85], WD, bevel=.008), box("top", [0, 2.735, 0], [.92, .13, .92], W, bevel=.016),
                            box("split", [.1, 2.74, .46], [.4, .01, .04], G, mode="sub", rotate=[0, 0, 2])])
    return ("Mass: a stout turned oak column on a square plinth. Base of two ring mouldings, tapering shaft with long splits, ringed necking, a cushion capital (a cube rounded under by a bowl) with a shield on each face, a square two-part abacus. Carved: a plait in each shield.",
            tags("column", ["cushion capital column", "wooden column", "pillar", "carved column", "hall pillar"], "ground", {"Wood": OAK("carved")}, setting=NS),
            [L("Wood", [plinth, base, shaft, neck, cush, *faces, abacus], .72)])


@design("architecture/columns/pilaster_interlace")
def pilaster():
    rng = random.Random(6)
    D = .26
    def slab(n, y0, y1, w, d, c, bev=.012): return box(n, [0, r4((y0+y1)/2), 0], [w, r4(y1-y0), d], c, bevel=bev)
    base = [slab("plinth", 0, .15, .66, .42, WD, .016), slab("step", .15, .22, .60, .38, W), slab("ovolo", .22, .28, .54, .34, WL, .025), slab("fillet", .28, .33, .50, .31, WD, .006)]
    cap = [slab("neck", 2.10, 2.15, .50, .31, WD, .006), slab("cove", 2.15, 2.21, .54, .34, WL, .025), slab("ogee", 2.21, 2.28, .60, .38, W), slab("abacus", 2.28, 2.40, .66, .42, W, .016)]
    shaft = grp("shaft", [slab("s", .32, 2.11, .46, D, W), box("panel", [0, 1.215, D/2], [.34, 1.66, .08], G, mode="sub"),
                          box("sidepanel", [.23, 1.215, 0], [.04, 1.6, .13], G, mode="sub", mirror="x")]+cracks("c", rng, 4, -.22, -.19, .4, 2.0, D/2, ln=(.2, .6))+
                 cracks("d", rng, 3, .19, .215, .4, 2.0, D/2, ln=(.2, .6)))
    bead = [grp("beadv", [box("v", [.163, 1.215, D/2-.008], [.026, 1.66, .032], WL)], mirror="x"),
            box("beadt", [0, 2.035, D/2-.008], [.34, .026, .032], WL), box("beadb", [0, .395, D/2-.008], [.34, .026, .032], WL)]
    knot = plait("knot", 4, 20, .075, 0, 1.215, D/2-.040, wd=.045)
    return ("Mass: a flat oak pilaster, stepped plinth and base mouldings, stepped capital and abacus. Cut: a long sunk panel in the front, shallow ones in the sides, splits. Carved: a tall four-strand plait, over and under, inside a bead frame.",
            tags("pilaster", ["carved pilaster", "interlace pillar", "half column", "door pilaster", "carved post"], "wall", {"Wood": OAK("carved")}, setting=NS),
            [L("Wood", base+cap+[shaft, *bead, knot], .72)])


@design("architecture/walls/corner_log")
def corner_log():
    rng = random.Random(13)
    r, P = .155, .29
    CX = .35; ln = 1.42; end = CX
    wood = []
    for i in range(4):
        y = r+i*P; c = [W, "#7f5133", "#956039", W][i]
        e = end+rng.uniform(-.015, .025)
        wood.append(log(f"x{i}", [r4(e-ln/2), r4(y), CX-.35+.0], ln, r, c, rng))
        e = end+rng.uniform(-.015, .025)
        wood.append(log(f"z{i}", [0, r4(y+P/2), r4(e-ln/2)], ln, r, ["#8f5c38", W, "#7f5133", "#956039"][i], rng, rot=(0, -90, 0)))
    ox, oz = .35, .35
    all_ = grp("corner", wood, at=[r4((ln-CX-CX)/2), 0, r4((ln-CX-CX)/2)])
    o = (ln-2*CX)/2
    return ("Mass: the corner of a log house, four logs each way crossing and notched into one another, half a course apart, their ends running past the joint. Cut: long splits, growth rings and checks in the pale end grain.",
            tags("corner", ["log corner", "notched logs", "log cabin corner", "log joint", "timber corner"], "ground", {"Wood": M("log")}, setting=NS,
                 sockets={"left": {"joins": "wall", "at": [r4(o+CX-ln), 0, r4(o)], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [r4(o), 0, r4(o+CX-ln)], "dir": [0, 0, -1]}}),
            [L("Wood", [all_], .85)])


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


def main(args):
    nf = ROOT / "_scratch/sh04/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        path, fn = TYPES[t]; about, tg, layers = fn(); d = ROOT / path / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))


if __name__ == "__main__":
    main(sys.argv[1:])
