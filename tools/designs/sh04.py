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
            for u in np.linspace(0, 1, 4):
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
        a = math.radians(rng.uniform(10, 120) if i % 3 else rng.uniform(60, 170)); l = rng.uniform(.2, .55)*min(length, 1.6); x = rng.uniform(-(length-l)/2, (length-l)/2)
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


# ================================================================ PART 2
def peg(n, x, y, z, d=.05, c=PALE_D): return grp(n, [cyl("p", [x, y, z], d/2, .03, c, axis="z", round=.3), ball("c", [x, y, z+.014], [d*.62, d*.62, .022], c)])


def beam(n, at, size, c, rng, along="x", nc=3, face="z", rot=(0, 0, 0), bev=.014, both=True):
    """A hewn timber with long splits on its front (and back) face, running along its length."""
    sx, sy, sz = size; kids = [box("b", [0, 0, 0], [sx, sy, sz], c, bevel=bev)]
    ln, wd = (sx, sy) if along == "x" else (sy, sx)
    for f in ((1, -1) if both else (1,)):
        for i in range(nc):
            l = rng.uniform(.18, .42)*ln; u = rng.uniform(-(ln-l)/2, (ln-l)/2); v = rng.uniform(-wd*.3, wd*.3)
            at_ = [u, v, f*sz/2] if along == "x" else [v, u, f*sz/2]
            kids.append(box(f"split{i}{f}", R(at_), R([l, .009, .026] if along == "x" else [.009, l, .026]), G, mode="sub", rotate=[0, 0, r4(rng.uniform(-3, 3))]))
    return grp(n, kids, at=R(at), rotate=list(rot))


@design("architecture/brackets/brace_post")
def brace_post():
    rng = random.Random(31)
    x0 = -.50                                               # post centre
    post = beam("post", [x0, .74, 0], (.17, 1.48, .16), W, rng, along="y")
    top = beam("beam", [x0+.47, 1.52, 0], (1.34, .17, .18), "#94603a", rng, both=True, nc=4)
    A_, B_ = np.array([x0+.05, .20]), np.array([x0+1.10, 1.45]); ch = B_-A_; ln = float(np.linalg.norm(ch)); sag = .21
    Rr = ln*ln/(8*sag)+sag/2; nv = np.array([ch[1], -ch[0]])/ln; C = (A_+B_)/2+nv*(Rr-sag)
    brace = grp("brace", [cyl("o", R([C[0], C[1], 0]), r4(Rr+.09), .12, WL, axis="z", round=.03), cyl("i", R([C[0], C[1], 0]), r4(Rr-.09), .3, WL, axis="z", mode="sub"),
                          box("quad", R([x0+.06+.51, .77, 0]), [1.02, 1.37, .3], WL, mode="intersect")])
    for i, (d, t0, t1) in enumerate(((.045, .08, .55), (-.035, .35, .85), (.0, .6, .95))):
        a0, a1 = (math.atan2(q[1]-C[1], q[0]-C[0]) % (2*math.pi) for q in (A_, B_))
        ts = [a0+(a1-a0)*(t0+(t1-t0)*k/5) for k in range(6)]
        pt = [(C[0]+(Rr+d)*math.cos(t), C[1]+(Rr+d)*math.sin(t), .062) for t in ts]
        brace["children"] += [rod(f"g{i}{k}", pt[k], pt[k+1], .0055, G, mode="sub") for k in range(5)]
    end = box("end_cut", [x0+1.14, 1.42, 0], [.12, .12, .4], W, mode="sub", rotate=[0, 0, 45])
    top = grp("topg", [top, end])
    pegs = [peg("p1", x0, 1.50, .092), peg("p2", x0+.82, 1.52, .092), peg("p3", x0+.95, 1.52, .092), peg("p4", x0+.02, .40, .082)]
    return ("Mass: an upright post carrying a jutting beam, with a curved knee brace between them. Cut: long hewn splits, a chamfered beam end. Added: round peg heads.",
            tags("bracket", ["curved brace", "post and brace", "knee brace", "timber bracket", "corbel post"], "wall", {"Wood": OAK()}, setting=NS), [L("Wood", [post, top, brace, *pegs], .78)])


@design("architecture/roofs/truss_king_post")
def truss():
    rng = random.Random(33)
    post = beam("king", [0, .95, 0], (.25, 1.90, .20), W, rng, along="y", nc=4)
    ties = [beam(f"tie{i}", [0, .56, z], (2.02, .20, .11), ["#94603a", WD][i], rng, nc=4) for i, z in enumerate((.145, -.145))]
    def strut(n, s):
        a, b = np.array([s*.80, .60]), np.array([s*.04, 1.45]); d = b-a; ln = float(np.linalg.norm(d)); m = (a+b)/2
        return beam(n, [m[0], m[1], 0], (ln, .17, .14), WL, rng, nc=2, rot=(0, 0, r4(math.degrees(math.atan2(d[1], d[0])) if s < 0 else math.degrees(math.atan2(d[1], d[0]))-180)))
    pegs = [peg(f"p{i}", x, y, z, .058) for i, (x, y, z) in enumerate(((-.79, .56, .205), (-.07, .56, .205), (.07, .56, .205), (.83, .56, .205), (-.06, 1.34, .104), (.06, 1.43, .104)))]
    return ("Mass: a king post clasped by a pair of tie beams, two struts from the beams up into the post. Cut: hewn splits. Added: round trenails through every joint.",
            tags("truss", ["king post truss", "roof truss", "roof beam", "timber joint", "rafter frame"], "roof", {"Wood": OAK()}, setting=NS), [L("Wood", [post, *ties, strut("sl", -1), strut("sr", 1), *pegs], .78)])


@design("architecture/walls/wall_plank")
def wall_plank():
    rng = random.Random(41)
    COL = [W, "#7f5133", "#96613a", W, "#8a5a36", WD]
    kids = [box("core", [0, 1.18, 0], [3.0, 2.36, .30], WD)]
    for f, fn in ((1, "front"), (-1, "back")):
        ws = [rng.uniform(.8, 1.2) for _ in range(11)]; k = 3.0/sum(ws); x = -1.5; boards = []
        for i, w in enumerate(ws):
            w *= k; top = 2.40-(0 if i in (0, 10) else rng.uniform(0, .035)); bot = rng.uniform(0, .02) if i % 3 else 0
            t = rng.uniform(.065, .085); zc = .197-t/2-rng.uniform(0, .012); gap = .014
            x0_, x1_ = x+(0 if i == 0 else gap/2), x+w-(0 if i == 10 else gap/2); xc = (x0_+x1_)/2; ww = x1_-x0_
            p = [box("b", R([xc, (top+bot)/2, f*zc]), R([ww, top-bot, t]), COL[(i*5+(f > 0)) % 6], bevel=.012)]
            fz = f*(zc+t/2)
            for j in range(3):
                l = rng.uniform(.25, .85); y = rng.uniform(bot+l/2, top-l/2) if j else bot+l/2-.03
                p.append(box(f"split{j}", R([xc+rng.uniform(-ww*.3, ww*.3), y, fz]), R([.009, l, .024]), G, mode="sub", rotate=[0, 0, r4(rng.uniform(-2, 2))]))
            p.append(box("chip", R([xc+rng.uniform(-.07, .07), top, fz]), [.04, .06, .05], G, mode="sub", rotate=[0, 0, 40]))
            if i % 3 == 1: p.append(ball("knot", R([xc+rng.uniform(-.05, .05), rng.uniform(.5, 1.9), fz]), [.055, .095, .03], G, mode="sub"))
            boards.append(grp(f"b{i}", p)); x += w
        nails = [stud(f"n{i}{j}", (-1.5+3.0*(i+.5)/11, y, f*.195), .042, IR_D) for i in range(11) for j, y in enumerate((.30, 2.08))]
        kids += [grp(fn, boards)]
    metal = [stud(f"n{i}{j}{f}", (-1.5+3.0*(i+.5)/11, y+rng.uniform(-.015, .015), f*.19), .045, IR_D) for i in range(11) for j, y in enumerate((.30, 2.08)) for f in (1, -1)]
    return ("Mass: a wall of broad upright boards of uneven width on both faces of a dark core. Cut: long splits, knot holes, chipped tops. Added: two rows of iron nail heads. Ends flat and square.",
            tags("wall", ["plank wall", "wooden wall", "board wall", "longhouse wall", "timber wall"], "ground", {"Wood": OAK(), "Metal": M("iron")}, setting=NS, sockets=walls2()),
            [L("Wood", kids, .8), L("Metal", metal, .5, .8)])


@design("architecture/walls/wall_log")
def wall_log():
    rng = random.Random(43)
    r, P = .18, .34
    wood = [box("chink", [0, 1.2, 0], [2.98, 2.04, .17], G)]
    for i in range(7):
        g = log(f"log{i}", [0, r4(r+i*P), 0], 2.988, r, [W, "#7f5133", "#96613a", "#8a5a36", "#7a4c30", W, "#94603a"][i], rng, ncr=7)
        g["children"][0]["children"] += [ball(f"knot{k}", R([rng.uniform(-1.2, 1.2), r*math.sin(a), r*math.cos(a)]), [.10, .05, .05], G, mode="sub") for k, a in enumerate((rng.uniform(.2, 1.2),))]
        wood.append(g)
    return ("Mass: seven round logs laid one on another over dark chinking. Cut: long splits and knot holes, growth rings and checks in the flat sawn ends. Ends square at exactly 3 m.",
            tags("wall", ["log wall", "timber wall", "cabin wall", "log cabin wall", "wooden wall"], "ground", {"Wood": M("log")}, setting=NS, sockets=walls2()), [L("Wood", wood, .85)])


@design("architecture/walls/wall_clapboard")
def wall_clapboard():
    rng = random.Random(47)
    COL = ["#8f5c38", "#a06c42", "#855535", "#996540"]
    kids = [box("core", [0, 1.19, 0], [3.0, 2.38, .28], WD)]
    n, P = 8, .30
    for f in (1, -1):
        for i in range(n):
            y = i*P+.165; c = COL[(i+(f < 0)) % 4]
            p = [box("b", [0, 0, 0], [3.0, .335, .06], c, bevel=.010)]
            for j in range(4):
                l = rng.uniform(.3, .9); x = rng.uniform(-1.45+l/2, 1.45-l/2)
                p.append(box(f"split{j}", R([x, rng.uniform(-.11, .09), f*.03]), R([l, .009, .022]), G, mode="sub", rotate=[0, 0, r4(rng.uniform(-1.2, 1.2))]))
            for j in range(3):
                p.append(box(f"nick{j}", R([rng.uniform(-1.3, 1.3), -.17, f*.03]), [.07, .035, .05], G, mode="sub", rotate=[0, 0, r4(rng.uniform(-25, 25))]))
            if i % 3 == 1: p.append(box("butt", R([rng.uniform(-.7, .7), 0, f*.03]), [.012, .4, .05], G, mode="sub"))
            p.append(box("shadow", R([0, -.168, f*.004]), [3.0, .028, .058], G))
            p += [cyl(f"peg{k}", [x, -.085, f*.032], .022, .02, G, axis="z", round=.3) for k, x in enumerate((-1.125, -.375, .375, 1.125))]
            kids.append(grp(f"c{i}{f}", p, at=R([0, y, f*.158]), rotate=[r4(-9*f), 0, 0]))
    return ("Mass: a wall of level boards lapped like clapboard on both faces of a dark core, each board's lower edge standing out over the one below. Cut: splits, nicks, butt joints. Added: peg heads at even spacing. Ends flat.",
            tags("wall", ["clapboard wall", "weatherboard wall", "lap board wall", "wooden wall", "timber wall"], "ground", {"Wood": OAK()}, setting=NS, sockets=walls2()), [L("Wood", kids, .8)])


@design("architecture/fences/fence_wattle")
def fence_wattle():
    rng = random.Random(53)
    n, p = 6, 2.0/6
    xs = [-1.0+p*(i+.5) for i in range(n)]
    stakes = []
    for i, x in enumerate(xs):
        h = 1.50+rng.uniform(-.03, .05)
        stakes += [lathe(f"stake{i}", [r4(x), r4(h/2), 0], [[.026, r4(-h/2)], [.038, r4(-h/2+.08)], [.033, r4(h/2-.03)], [.022, r4(h/2)]], WD)]
    rods = []
    A, rr = .050, .024
    COL = ["#9a6e44", "#805634", "#8d6340"]
    nr = 16
    for j in range(nr):
        y = .14+j*.078; s = 1 if j % 2 else -1
        pts = []
        for k in range(-1, 2*n+2):
            x = -1.0+k*p/2
            z = s*A*math.cos(math.pi*(x-xs[0])/p)
            end = k <= 0 or k >= 2*n
            pts.append((x, y+(0 if end else rng.uniform(-.012, .012)), z, rr*(1 if end else rng.uniform(.9, 1.08))))
        rods.append({"name": f"rod{j}", "points": [R(q) for q in pts], "curvature": 1, "spline_behavior": "smooth", "color": COL[j % 3], "blend": 0})
    weave_ = grp("weave", rods+[box("ends", [0, 1, 0], [2.0, 3, 1], W, mode="intersect")])
    return ("Mass: a wattle hurdle, six upright stakes with seventeen thin rods woven in front of one and behind the next, alternate rows in opposite phase. The rods end flat at 2 m so that panels repeat.",
            tags("fence", ["wattle fence", "woven fence", "hurdle", "wicker fence", "garden fence"], "ground", {"Wood": M("willow")}, setting=NS), [L("Wood", stakes+[weave_], .85)])


@design("architecture/walls/wall_stone_mossy")
def wall_stone():
    rng = random.Random(61)
    SC = [ST, "#9a988e", "#7f7e74", "#8a887c"]
    hs = [.40, .34, .37, .30, .36, .31, .32]
    stones = [box("core", [0, 1.17, 0], [3.0, 2.30, .27], "#4b4a42")]; moss = []
    y = 0; n = 0
    for j, h in enumerate(hs):
        cnt = [5, 6, 5, 7, 6, 6, 5][j]
        ws = [rng.uniform(.65, 1.4) for _ in range(cnt)]; k = 3.0/sum(ws); x = -1.5
        for i, w in enumerate(ws):
            w *= k; hh = h*rng.uniform(.93, 1.04); d = rng.uniform(.40, .48); dy = rng.uniform(-.015, .015)
            end = i in (0, cnt-1)
            c = SC[rng.randrange(4)]
            xc = x+w/2+(-.04 if i == 0 else .04 if i == cnt-1 else 0); ww = w+(.07 if end else .012)
            yc = y+hh/2+dy
            if j == 0: yc = hh/2
            if j == len(hs)-1: yc = 2.40-hh/2-rng.uniform(0, .03)
            st = [box("s", R([xc, yc, rng.uniform(-.008, .008)]), R([ww-.022, hh-.006, d]), c, round=r4(rng.uniform(.35, .5))),
                  ball("pillow", R([xc, yc, 0]), R([ww*1.32, hh*1.36, d*1.22]), c, mode="intersect")]
            for m, sz_ in enumerate((1, -1)):
                sx, sy, sz = rng.choice((-1, 1)), rng.choice((-1, 1)), sz_
                st.append(box(f"cut{m}", R([xc+sx*rng.uniform(0, ww*.42), yc+sy*rng.uniform(0, hh*.42), sz*(d/2+.062)]), R([ww*1.2, hh*1.1, .11]), c, mode="sub",
                              rotate=[r4(rng.uniform(8, 13)*sy*sz), r4(-rng.uniform(8, 13)*sx*sz), r4(rng.uniform(-30, 30))]))
            stones.append(grp(f"st{j}{i}", st)); x += w; n += 1
            if rng.random() < .62:
                for f in (1, -1):
                    mx = min(1.34, max(-1.34, xc+rng.uniform(-w*.4, w*.4))); my = y+rng.uniform(-.008, .016) if j else .045
                    col = ["#6b7a32", "#7a8636", "#5d6b2c"][rng.randrange(3)]
                    for q in range(3):
                        moss.append(ball(f"m{n}{f}{q}", R([mx+(q-1)*.06+rng.uniform(-.02, .02), my+rng.uniform(-.022, .022), f*rng.uniform(.163, .177)]),
                                         R([rng.uniform(.09, .15), rng.uniform(.05, .095), .10]), col))
        y += h
    for i in range(9):
        moss.append(ball(f"top{i}", R([-1.33+i*.33+rng.uniform(-.06, .06), 2.355+rng.uniform(-.02, .01), rng.uniform(-.09, .09)]), R([rng.uniform(.18, .34), .07, rng.uniform(.16, .28)]), "#6c7a30" if i % 2 else "#7d8836"))
    clip = lambda c: box("ends", [0, 2, 0], [3.0, 8, 8], c, mode="intersect")
    return ("Mass: a dry stone wall, seven courses of rounded irregular stones on a thin dark core. Cut: flat hewn faces on every stone, both sides. Added: cushions of moss in the joints and on top. Ends flat at 3 m.",
            tags("wall", ["stone wall", "mossy wall", "dry stone wall", "rubble wall", "boundary wall"], "ground", {"Stone": M("stone"), "Moss": M("moss")}, setting=NS, sockets=walls2()),
            [L("Stone", [grp("stones", stones+[clip(ST)])], .92), L("Moss", [grp("moss", moss+[clip("#6c7a30")])], .95)])


def dents(rng, k, pts, z, c):
    return [ball(f"dent{i}", R([x+rng.uniform(-.012, .012), y+rng.uniform(-.012, .012), z+.008]), [.022, .018, .020], c, mode="sub") for i, (x, y) in enumerate(pts)]


@design("props/hardware/bolt_door")
def bolt():
    rng = random.Random(71)
    yb, zb = .125, .040
    fix = []
    for i, x in enumerate((-.135, -.058, .125)):
        h = .17 if i < 2 else .165
        parts = [box("plate", [x, yb, .007], [.048, h, .014], IR, bevel=.003)]
        for s in (1, -1):
            parts += [box(f"tip{s}", [x, yb+s*h/2, .007], [.0336, .0336, .014], IR, rotate=[0, 0, 45]), stud(f"rivet{s}", (x, yb+s*.064, .016), .024)]
        parts += [box("seat", [x, yb, .022], [.040, .050, .030], IR, bevel=.006),
                  cyl("sleeve", [x, yb, zb], .033, .038, IR, axis="x", round=.15), cyl("bore", [x, yb, zb], .0185, .06, IR_D, axis="x", mode="sub")]
        fix.append(grp(f"keeper{i}", parts))
    bar = [cyl("bar", [0, yb, zb], .020, .385, IR_L, axis="x", round=.2), ball("knob_l", [-.192, yb, zb], [.038, .044, .044], IR_L), ball("knob_r", [.192, yb, zb], [.030, .044, .044], IR_L),
           cyl("collar", [.010, yb, zb], .026, .040, IR, axis="x", round=.15),
           grp("tongue", [box("strip", [.010, .072, zb+.022], [.044, .090, .012], IR, bevel=.003), box("point", [.010, .030, zb+.022], [.031, .031, .012], IR, rotate=[0, 0, 45]),
                          box("slot", [.010, .058, zb+.022], [.012, .052, .1], IR_D, mode="sub", round=.9)]),
           box("neck", [.010, .112, zb+.018], [.044, .030, .018], IR, bevel=.004)]
    lift = -min(yb-.085-.024, .030-.022)
    fix, bar = [grp("lift", fix, at=[0, r4(lift), 0])], [grp("lift", bar, at=[0, r4(lift), 0])]
    return ("Mass: three pointed wall plates with round keeper sleeves and a round bar with knob ends running through them, a slotted hasp tongue hanging from the bar. Cut: bores, the slot. Added: two domed rivets on each plate. The bar slides.",
            tags("bolt", ["door bolt", "slide bolt", "latch", "barrel bolt", "door lock"], "wall", {"Metal": M("wrought_iron"), "Metal_bar": M("wrought_iron")}, setting=["home"],
                 parts={"bar": {"layers": ["Metal_bar"], "joint": "slide", "pivot": [0, r4(yb+lift), zb], "axis": [1, 0, 0]}}), [L("Metal", fix, .45, .85), L("Metal_bar", bar, .38, .85)])


@design("props/hardware/strap_corner")
def strap():
    rng = random.Random(73)
    w, t = .072, .020
    x0, y1 = -.20, .40                                   # outer corner: top left
    z = t/2
    def tip(n, at, ang):                                  # notched shoulder and a point, running along local +x
        return grp(n, [box("shoulder", [.006, 0, 0], [.022, w, t], IR), box("point", [.017, 0, 0], [.050, .050, t], IR, rotate=[0, 0, 45]),
                       box("nub", [.056, 0, 0], [.018, .018, t], IR, rotate=[0, 0, 45]),
                       cyl("notch", [.010, w/2+.004, 0], .013, .1, IR_D, axis="z", mode="sub"), cyl("notch2", [.010, -w/2-.004, 0], .013, .1, IR_D, axis="z", mode="sub")], at=R(at), rotate=[0, 0, ang])
    s = [box("top", [x0+.165, y1-w/2, z], [.33, w, t], IR, bevel=.004), box("side", [x0+w/2, y1-.165, z], [w, .33, t], IR, bevel=.004),
         tip("tip_r", [x0+.325, y1-w/2, z], 0), tip("tip_b", [x0+w/2, y1-.325, z], -90)]
    pts = [(x0+w/2, y1-w/2), (x0+.168, y1-w/2), (x0+.295, y1-w/2), (x0+w/2, y1-.168), (x0+w/2, y1-.295)]
    s += dents(rng, 8, [(x0+.10, y1-.012), (x0+.23, y1-.062), (x0+.012, y1-.10), (x0+.062, y1-.23)], t, IR)
    s += [stud(f"rivet{i}", (x, y, t+.002), .030, IR) for i, (x, y) in enumerate(pts)]
    lo = y1-.325-.064
    return ("Mass: one flat L-shaped iron strap for a corner of a door or chest, each leg ending in a barbed point. Cut: hammer dents. Added: five domed rivets. Symmetric about the diagonal only.",
            tags("corner_strap", ["corner bracket", "iron bracket", "corner plate", "chest fitting", "door hardware"], "wall", {"Metal": M("wrought_iron")}, setting=["home"]),
            [L("Metal", [grp("strap", s, at=[0, r4(-lo), 0])], .5, .85)])


@design("architecture/stairs/steps_wood")
def steps():
    rng = random.Random(81)
    rise, run = .245, .27
    wood = []
    for i in range(4):
        y = rise*(i+1); z = .405-run*i; wdt = 1.30+rng.uniform(-.02, .02); c = ["#96613a", W, "#8f5d38", "#94603a"][i]
        p = [box("b", [0, y-.045, z], [r4(wdt), .09, .30], c, bevel=.018)]
        for j in range(4):
            l = rng.uniform(.2, .6); x = rng.uniform(-wdt/2+l/2, wdt/2-l/2) if j else wdt/2-l/2+.03
            p.append(box(f"split{j}", R([x, y, z+rng.uniform(-.11, .11)]), R([l, .026, .009]), G, mode="sub", rotate=[0, r4(rng.uniform(-3, 3)), 0]))
        p.append(box("front_split", R([rng.uniform(-.4, .4), y-.05, z+.15]), R([rng.uniform(.3, .55), .009, .03]), G, mode="sub"))
        p.append(box("wear", R([rng.uniform(-.3, .3), y+.035, z+.17]), [.34, .08, .08], c, mode="sub", rotate=[45, 0, 0]))
        wood.append(grp(f"tread{i}", p))
        wood.append(grp(f"pegs{i}", [cyl("p", [.50, y, z], .024, .022, PALE_D, round=.3)], mirror="x"))
        wood.append(grp(f"leg{i}", [box("l", [.50, r4((y-.08)/2), r4(z-.03)], [.11, r4(y-.08), .11], WD, bevel=.012),
                                    box("s", [.50, r4((y-.08)*.45), r4(z+.025)], [.008, r4((y-.08)*.55), .02], G, mode="sub")], mirror="x"))
    ang = math.degrees(math.atan2(rise, run)); ln = math.hypot(3*run, 3*rise)+.10
    wood.append(grp("stringer", [box("s", [0, 0, 0], [.085, .14, r4(ln)], W, bevel=.012)], at=[.50, r4(2.5*rise-.175), r4(.405-run*1.5-.03)], rotate=[r4(ang), 0, 0]))
    wood[-1] = grp("stringers", [box("s", [.50, r4(2.5*rise-.175), r4(.405-run*1.5-.03)], [.085, .13, r4(ln)], W, bevel=.012, rotate=[r4(ang), 0, 0])], mirror="x")
    wood.append(box("back_rail", [0, .50, r4(.405-run*3-.03)], [1.0, .10, .06], WD, bevel=.01))
    return ("Mass: a short open wooden stair of four thick plank treads on square legs, a slanting stringer each side and a rail across the back. Cut: splits, worn nosings. Added: pegs through the treads.",
            tags("stairs", ["wooden steps", "wooden stairs", "porch steps", "step ladder stairs", "plank stairs"], "ground", {"Wood": OAK()}, setting=NS), [L("Wood", wood, .8)])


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
