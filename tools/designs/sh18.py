"""SH18: Maori brace, bracket, log retaining wall, steps, houses, rack, deck stairs, memorial; First Nations plank house parts.
Usage: python tools/designs/sh18.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar05 import tags, M, walls, POST, CED, CD, CL_, GAP, ROPE_, BLK, RED, BG, CRM, TOWN
from sh16 import R, r4, bx, rod, sin, cos, tint, count, big_double, flat
from sh09 import shag
from he01 import spl
from he02 import W, WD, WM
from he04 import ovoid
from he05 import WL, coil, ridge, boss, TAG_EYE
from he18 import CARVED, small_face

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
MA, MP, FA = "maori/architecture/", "maori/props/", "first_nations/architecture/"
LOGC = ("#8d6b4c", "#7c5c40", "#9a7858", "#856446")
END = "#bd9a70"
EARTH, EARTH_D, EARTH_L, GRASS, GRASS_L = "#8a6b48", "#6a4f36", "#9c7d56", "#71843a", "#8b9b48"
STONE = ("#8f8d84", "#7f7d75", "#a09e94", "#74736c")
THPAL = {"#c6a45f": "#b69a66", "#b48f4c": "#9f8354", "#d5b976": "#cbb282", "#8f7240": "#7c6540", "#a8874a": "#967a4d", "#9c7c42": "#8a7048", "#b3924f": "#a2865a"}
RP = M("rope")


def lashing(n, at, r, ax="x", w=.11, c=ROPE_):
    """Three turns of cord round a pole lying along ax."""
    return grp(n, [cyl("turn", [0, 0, 0], r, w/3.3, c, axis=ax, round=.5, repeat=lin(3 if ax == "x" else 1, 3 if ax == "y" else 1, 3 if ax == "z" else 1, *[w/3 if a == ax else 0 for a in "xyz"]))], at=R(at))
def tuft(n, at, s, c=GRASS):
    r = random.Random(int(abs(at[0]*97+at[2]*31)*10)+1)
    k = [ball("mound", [0, 0, 0], [s*1.6, s*.5, s*1.3], c)]
    for i in range(7):
        a = i*51+r.uniform(-12, 12); d = s*r.uniform(.15, .55); h = s*r.uniform(.8, 1.25)
        k.append(spl(f"b{i}", [(d*cos(a)*.6, 0, d*sin(a)*.6, .036), (d*cos(a), h*.6, d*sin(a), .028), (d*cos(a)*1.6, h, d*sin(a)*1.6, .022)], [GRASS_L, c][i % 2]))
    return grp(n, k, at=R(at))


# ================================================================ PART 1: Maori
@design(MA+"roofs/rafter_foot")
def rafter_foot():
    D = .18
    ax, ay, bx_, by = 0.0, .80, .88, 1.54
    ang = math.degrees(math.atan2(by-ay, bx_-ax)); k = (by-ay)/(bx_-ax)
    top = lambda x: ay+k*(x-ax)
    cx, cy, rr = 1.075, .14, .975
    def half(n, c):   # everything below the straight back of the brace
        x = .45; return box(n, R([x+1.0*sin(ang), top(x)-1.0*cos(ang), 0]), [4, 2.0, 1], c, rotate=[0, 0, r4(ang)], mode="intersect")
    brace = grp("brace", [bx("stock", .02, .96, .20, 1.62, -D/2, D/2, W), half("back", W), cyl("belly", [cx, cy, 0], rr, 1, W, axis="z", mode="sub"),
                          # the step below the head
                          bx("step", .66, .87, 1.475, 1.8, -.2, .2, W, mode="sub")])
    wood = [brace,
            bx("plate", -.15, .07, 0, .72, -.115, .115, W, .06), bx("plate_cap", -.13, .08, .68, .82, -.095, .095, W, .6),
            bx("plate_step", -.2, -.11, .14, .56, -.2, .2, W, 0, mode="sub"),
            bx("head", .84, 1.14, 1.29, 1.60, -.12, .12, W, .09), bx("neck_cut", .822, .845, 1.2, 1.8, -.2, .2, WD, mode="sub"),
            bx("head_cap", .95, 1.155, 1.33, 1.56, -.10, .10, "#a9643c", .2),
            spl("belly_bead", [(*(cx+(rr+.035)*cos(a), cy+(rr+.035)*sin(a)), D/2, .0155) for a in range(112, 178, 8)], WD, mode="sub", mirror="z")]
    # scroll panel along the back, near the head
    u = (cos(ang), sin(ang)); nn = (-sin(ang), cos(ang))
    mx = .58; my = top(mx)
    pc = (mx+nn[0]*-.115, my+nn[1]*-.115)
    P = lambda a, b: (pc[0]+u[0]*a+nn[0]*b, pc[1]+u[1]*a+nn[1]*b)
    z = D/2+.004
    rel = [box("sunk", R([*pc, D/2]), [.56, .165, .05], WD, rotate=[0, 0, r4(ang)], round=.5, mode="sub")]
    zz = D/2-.022
    s1 = [P(a, b) for a, b in coil_pts(.145, .0, .068, .016, 1.35, 90, -1)]
    s2 = [P(a, b) for a, b in coil_pts(-.085, -.008, .058, .014, 1.3, 270, -1)]
    path = s1[::-1]+[P(.045, .045), P(.0, -.02)]+s2
    scroll = [spl("s", [(x, y, zz, .019) for x, y in path], "#c58a55"), spl("tail", [(*P(a, b), zz, t) for a, b, t in ((-.26, .03, .011), (-.21, -.01, .015), (-.16, -.04, .016), (-.085, -.066, .019))], "#c58a55")]
    wood += [grp("panel", rel, mode="sub", mirror="z") if False else grp("sunk_f", [box("c", R([*pc, D/2]), [.57, .17, .05], WD, rotate=[0, 0, r4(ang)], round=.6)], mode="sub", mirror="z"),
             grp("scrolls", scroll, mirror="z")]
    body = [grp("Foot", wood, at=[-.48, 0, 0])]
    about = ("Mass: a short wall plate with a rounded head, a stout brace with a straight back and a hollow curved belly, and a square block head. Cut: the belly from the brace, a step under the head, a neck groove, a bead along the belly, "
             "a sunk panel near the head. Added: a raised S scroll in the panel, both faces (mirror z).")
    return about, tags("rafter", ["rafter foot", "curved rafter", "roof bracket", "brace", "eave support"], "roof", {"Wood": CARVED}, setting=["town"]), [L("Wood", body, .62)]


def coil_pts(cx, cy, r0, r1, turns, a0, hand):
    n = 14
    return [(cx+(r0+(r1-r0)*i/n)*cos(a0+hand*360*turns*i/n), cy+(r0+(r1-r0)*i/n)*sin(a0+hand*360*turns*i/n)) for i in range(n+1)]


@design(MA+"brackets/bracket_carved_m")
def bracket_carved_m():
    WB, WBD, WBL, END_, FLD = "#855a38", "#3f2514", "#cf9d68", "#c49668", "#4c2e1a"
    wall = [bx("back", -.07, .07, 0, 1.00, 0, .10, WB, .08), bx("arm", -.07, .07, .82, .97, .08, .80, WB, .08), bx("arm_end", -.062, .062, .828, .962, .775, .82, END_, .1),
            bx("back_line", -.006, .006, .02, .09, .085, .14, WBD, mode="sub")]
    # web drawn in x (out from the wall) and y, one clean concave under-curve; turned so x runs along +z
    ccx, ccy, cr = .86, .04, .72
    web = [bx("web", .08, .72, .10, .835, -.058, .058, WB), cyl("hollow", [ccx, ccy, 0], cr, .4, WB, axis="z", mode="sub"),
           cyl("tip_nick", [.715, .775, 0], .03, .4, WB, axis="z", mode="sub")]
    field = grp("field", [grp("f", [bx("b", .112, .63, .19, .80, .036, .09, FLD), cyl("in", [ccx, ccy, 0], cr+.034, .4, FLD, axis="z", mode="sub")])], mode="sub", mirror="z")
    z = .046
    def s_(n, pts, r=.019): return spl(n, [(x, y, z, r) for x, y in pts], WBL)
    big = coil_pts(.285, .655, .128, .022, 2.0, -60, -1)
    small = coil_pts(.178, .385, .078, .016, 1.6, 100, -1)
    relief = [s_("big", big), s_("small", small, .017), s_("link", [big[0], (.29, .50), (.215, .475), small[0]]),
              s_("to_tip", [(.36, .76), (.47, .752), (.56, .775), (.63, .79)], .017), s_("to_foot", [(.135, .32), (.125, .26), (.13, .215)], .016),
              ball("knob", [.425, .66, z-.006], [.075, .075, .05], WBL), ball("knob2", [.14, .52, z-.006], [.05, .065, .045], WBL)]
    web += [field, grp("relief", relief, mirror="z")]
    body = wall+[grp("turned", web, rotate=[0, -90, 0])]
    about = ("Mass: an upright wall board and a square arm with a sawn pale end; under the arm one solid web with a single clean concave underside. Cut: the curve, a small nick at its tip, a sunk field on both faces. "
             "Added: a large and a small raised spiral with linking stems on both faces.")
    return about, tags("bracket", ["carved bracket", "wall bracket", "corbel", "shelf bracket", "eave bracket"], "wall", {"Wood": CARVED}, setting=["town"]), [L("Wood", body, .7)]


@design(MA+"fences/retaining_logs")
def retaining_logs():
    r = random.Random(3)
    wood, earth, grass = [], [], []
    def course(n, y, z, rr, i):
        c = LOGC[i % 4]
        return grp(n, [cyl("log", [0, y, z], rr, 3.0, c, axis="x", round=.04), cyl("ring", [1.5, y, z], rr*.68, .02, END, axis="x", mirror="x"),
                       box("check", [r4(r.uniform(-1, 1)), y, r4(z+rr)], [r4(r.uniform(.25, .6)), .012, .035], "#5a412c", mode="sub")])
    for i in range(3): wood.append(course(f"low{i}", r4(.105+i*.20), .62, .108, i))
    for i in range(6): wood.append(course(f"up{i}", r4(.62+i*.19), -.20, .102, i+1))
    for j, x in enumerate((-1.0, 0.0, 1.0)):
        for n, z, h in (("pl", .775, .80), ("pu", -.05, 1.90)):
            hh = h+r.uniform(-.04, .05); y0 = 0 if n == "pl" else .50
            wood += [cyl(f"{n}{j}", [x, r4((y0+hh)/2), z], .09, r4(hh-y0), LOGC[(j+2) % 4], round=.12), cyl(f"{n}top{j}", [x, r4(hh), z], .064, .016, END, round=.2)]
    ends = lambda c: box("ends", [0, 1.5, 0], [3.0, 5, 4], c, mode="intersect")
    earth = [bx("lower", -1.5, 1.5, 0, .54, -.3, .56, EARTH, .02), bx("upper", -1.5, 1.5, 0, 1.66, -.92, -.27, EARTH, .02)]
    for i in range(16):
        x = -1.35+2.7*i/15
        earth.append(ball(f"clod{i}", [r4(x+r.uniform(-.08, .08)), r4(1.63+r.uniform(-.01, .02)), r4(r.uniform(-.8, -.4))], [r4(r.uniform(.3, .5)), .13, r4(r.uniform(.25, .42))], (EARTH_L, EARTH)[i % 2]))
        if i % 2 == 0: earth.append(ball(f"clod_l{i}", [x, .52, r4(r.uniform(-.0, .42))], [.34, .09, .30], EARTH_D))
    for i in range(9):
        y = r.uniform(.15, 1.45); x = r.uniform(-1.2, 1.2)
        earth.append(ball(f"stone{i}", [r4(x), r4(y), -.92], [r4(r.uniform(.2, .45)), r4(r.uniform(.14, .3)), .12], EARTH_D))
    earth.append(ends(EARTH))
    for i, (x, y, z, s) in enumerate(((-1.15, 1.68, -.45, .17), (-.45, 1.68, -.72, .15), (.55, 1.68, -.5, .19), (1.2, 1.68, -.68, .14), (-.62, .54, .25, .15), (.45, .54, .15, .12), (1.22, .54, .35, .13))):
        grass.append(tuft(f"t{i}", [x, y, z], s))
    about = ("Mass: a two-step earth bank held by round logs laid level, 3 m long. Cut: drying checks, flat square log ends showing pale end grain. Repeats: three logs on the low step and six on the high one, three upright posts to each at 1 m pitch. "
             "Added: earth clods and grass tufts. Ends flat, so copies set end to end continue; sockets at the ends.")
    return about, tags("retaining_wall", ["log retaining wall", "terrace wall", "log wall", "earth bank", "terrace"], "ground", {"Wood": M("log"), "Earth": M("earth"), "Grass": M("grass")}, sockets=walls(), setting=["farm", "town"]), \
        [L("Wood", wood, .85), L("Earth", earth, .97), L("Grass", grass, .95)]


@design(MA+"stairs/steps_earth_log")
def steps_earth_log():
    r = random.Random(8)
    n, rise, run = 8, .18, .28; y0, z0 = .24, 1.40; H = y0+n*rise; zt = z0-n*run
    ang = math.degrees(math.atan2(rise, run))
    def above(nm, c, off=0.0):   # everything above the slope line
        z = 0; y = y0+(z0-z)*rise/run+off
        return box(nm, R([0, y+1.5*cos(ang), z+1.5*sin(ang)]), [5, 3.0, 7], c, rotate=[r4(ang), 0, 0], mode="sub")
    mound = grp("mound", [bx("block", -1.6, 1.6, 0, H, -1.75, 1.75, EARTH, .02), above("slope", EARTH_L),
                          box("flank", [2.2, .9, 0], [1, 3.6, 5], EARTH_D, rotate=[0, 0, 20], mode="sub", mirror="x")])
    earth = [mound]
    wood = []
    for i in range(n):
        zf = z0-i*run; yt = y0+(i+1)*rise
        earth.append(bx(f"step{i}", -.66, .66, 0 if i == 0 else y0+(i-1)*rise, yt-.045, zf-run-.02, zf-.04, EARTH_D if i % 2 else EARTH, .05))
        x = r.uniform(-.03, .03)
        wood += [cyl(f"log{i}", R([x, yt-.07, zf-.07]), .085, 1.52, LOGC[i % 4], axis="x", round=.08),
                 cyl(f"end{i}", R([x+.76, yt-.07, zf-.07]), .058, .02, END, axis="x", round=.2), cyl(f"endb{i}", R([x-.76, yt-.07, zf-.07]), .058, .02, END, axis="x", round=.2)]
    for i in (0, 3, 6):
        zf = z0-i*run; yt = y0+(i+1)*rise
        wood.append(cyl(f"peg{i}", [.70, r4(yt-.08), r4(zf+.055)], .05, .30, LOGC[1], round=.2, mirror="x"))
    for i in range(22):
        side = 1 if i % 2 else -1
        z = r.uniform(-1.55, 1.2); y = min(H, y0+(z0-z)*rise/run); x = side*r.uniform(.92, 1.3)
        earth.append(ball(f"clod{i}", R([x, y-.07, z]), R([r.uniform(.3, .55), .2, r.uniform(.3, .5)]), (EARTH, EARTH_L, EARTH_D)[i % 3]))
    for i in range(10):
        side = 1 if i % 2 else -1
        y = r.uniform(.12, .9); z = r.uniform(-1.5, max(-1.2, z0-(y-y0)*run/rise-.4))
        x = side*(1.69-y*.36)
        earth.append(ball(f"rock{i}", R([x, y, z]), R([.22, r.uniform(.2, .34), r.uniform(.3, .55)]), EARTH_D))
    earth.append(bx("floor", -3, 3, -1, 0, -3, 3, EARTH, mode="sub"))
    grass = []
    for i, (x, z, s) in enumerate(((-1.05, -1.45, .17), (.95, -1.55, .15), (.9, -.35, .19), (-.92, .25, .16), (1.12, .75, .13), (-1.15, -.8, .14), (.35, -1.6, .12))):
        y = min(H, y0+(z0-z)*rise/run)
        grass.append(tuft(f"t{i}", [x, y+.02, z], s))
    about = ("Mass: an earth bank with a flat top, one long slope to the front and slanted sides. Cut: the slope and flanks. Repeats: eight earth steps, each nosed with a round log that sticks out at both ends. "
             "Added: holding pegs, clods, rocks in the flanks and grass tufts.")
    return about, tags("stairs", ["log steps", "earth steps", "hill steps", "path steps", "terraced steps", "steps"], "ground", {"Wood": M("log"), "Earth": M("earth"), "Grass": M("grass")}, setting=["farm", "forest"] if False else ["farm", "camp"]), \
        [L("Earth", earth, .97), L("Wood", wood, .85), L("Grass", grass, .95)]


# ---------------------------------------------------------------- houses
def quick(x):
    """A repeat on a group copies it for every step (slow): move an x repeat onto its one shape, dropping the small yaw so that it stays in line."""
    if "children" not in x: return x
    x["children"] = [quick(q) for q in x["children"]]
    rp = x.get("repeat", {})
    if len(x["children"]) == 1 and "linear" in rp and rp["linear"][2] == 1 and "children" not in x["children"][0] and "rotate" not in x and "axis" not in x["children"][0]:
        c = dict(x["children"][0]); rt = c.get("rotate", [0, 0, 0])
        if rt[2] == 0:
            if "rotate" in c: c["rotate"] = [rt[0], 0, 0]
            c["at"] = [r4(a+b) for a, b in zip(x.get("at", [0, 0, 0]), c["at"])]
            c["repeat"] = rp
            for k in ("mode", "mirror"):
                if k in x: c[k] = x[k]
            return c
    return x


def thatch_roof(H, A, sl, half):
    """Two slopes of ragged tiers, ridge along x at height H."""
    tiers = ((sl-.78, sl, .02), (sl-1.28, sl-.56, .07), (sl-1.78, sl-1.06, .12), (sl-2.26, sl-1.56, .17), (.05, max(.6, sl-2.04), .22))
    tiers = [t for t in tiers if t[1]-max(.05, t[0]) > .3]
    out = []
    for s in (1, -1):
        kids = [shag(f"t{i}", half, max(.05, a), b, y, i) for i, (a, b, y) in enumerate(tiers)]
        out.append(grp("front" if s > 0 else "back", kids if s > 0 else [grp("turned", kids, rotate=[0, 180, 0])], at=[0, H, 0], rotate=[s*A, 0, 0]))
    out = [tint(o, THPAL) for o in out]
    return out+[cyl("ridge", [0, H+.19, 0], .16, 2*half-.06, "#9f8354", axis="x", round=.45)]
def ridge_sticks(H, half, n=5):
    out = [cyl("ridge_pole", [0, H+.36, .10], .035, 2*half-.3, W, axis="x", mirror="z")]
    for i in range(n):
        x = -half+.3+(2*half-.6)*i/(n-1)
        out += [rod(f"xa{i}", (x, H+.05, .36), (x+.02, H+.56, -.17), .036, WD), rod(f"xb{i}", (x, H+.05, -.36), (x-.02, H+.56, .17), .036, WD)]
    return out
def gable_clip(H, A, c, half_w, drop):
    """Cutters that trim an upright wall in x-y to the roof line."""
    out = []
    for s in (1, -1):
        out.append(box(f"roofline{s}", R([s*1.6*sin(A), H-drop+1.6*cos(A), 0]), [9, 3.2, 3], c, rotate=[0, 0, r4(-s*A)], mode="sub"))
    return out


@design(MA+"buildings/house_sleeping")
def house_sleeping():
    r = random.Random(12)
    hx, hz, A, H = 1.65, 2.0, 40.0, 2.90
    sl = (hx+.50)/cos(A); tn = math.tan(math.radians(A))
    drop = .02
    DK = "#2a1a10"
    PL = ("#8e6a49", "#7c5a3d", "#99754f", "#83603f")
    wood = []
    # plank walls: front and back gables, two low sides
    for s, nm in ((1, "front"), (-1, "back")):
        kids = []
        w = 2*hx/15
        for i in range(15):
            x = -hx+w*(i+.5)
            top = H-abs(x)*tn
            kids.append(bx(f"p{i}", x-w/2+.008, x+w/2-.008, 0, top, -.05, .05+r.uniform(-.008, .012), PL[i % 4], .08))
        kids.append(bx("backing", -hx, hx, 0, 1.45, *((-.06, .0) if s > 0 else (.0, .06)), "#5d422c"))
        if s > 0:
            kids += [bx("door_hole", -.72, .03, .08, 1.30, -.3, .3, DK, mode="sub"), bx("win_hole", .62, 1.16, .82, 1.27, -.3, .3, DK, mode="sub")]
        kids += gable_clip(H, A, "#5d422c", hx, drop)
        wood.append(grp(nm, kids, at=[0, 0, s*(hz-.06)]))
    for s in (1, -1):
        kids = [bx(f"p{i}", -.05, .05+r.uniform(-.008, .012), 0, 1.48, -hz+.05+i*(2*hz-.1)/16+.008, -hz+.05+(i+1)*(2*hz-.1)/16-.008, PL[(i+1) % 4], .08) for i in range(16)]
        kids.append(bx("backing", -.06, .0, 0, 1.44, -hz+.05, hz-.05, "#5d422c"))
        wood.append(grp(f"side{s}", kids if s > 0 else [grp("turned", kids, rotate=[0, 180, 0])], at=[s*(hx-.06), 0, 0]))
    # rails, posts
    for y in (.52, 1.22):
        wood += [bx(f"rail_side{y}", hx-.02, hx+.045, y-.035, y+.035, -hz, hz, "#6a4a30", .2, mirror="x"), bx(f"rail_back{y}", -hx, hx, y-.035, y+.035, -hz-.045, -hz+.02, "#6a4a30", .2)]
        wood += [bx(f"rf_l{y}", -hx, -.74, y-.035, y+.035, hz-.02, hz+.045, "#6a4a30", .2)]
    wood += [bx("rf_r_low", .05, hx, .485, .555, hz-.02, hz+.045, "#6a4a30", .2), bx("rf_r_hi", .05, .56, 1.185, 1.255, hz-.02, hz+.045, "#6a4a30", .2), bx("rf_r_hi2", 1.22, hx, 1.185, 1.255, hz-.02, hz+.045, "#6a4a30", .2)]
    for x in (-hx, hx):
        for z in (-hz, hz): wood.append(cyl(f"post{x}{z}", [x, .78, z], .09, 1.56, W, round=.1))
    JM = "#8a4a2c"
    wood += [bx("jamb_l", -.82, -.70, .0, 1.34, hz-.06, hz+.09, JM, .1), bx("jamb_r", .01, .13, 0, 1.34, hz-.06, hz+.09, JM, .1), bx("lintel", -.94, .25, 1.29, 1.45, hz-.06, hz+.11, JM, .1),
             bx("sill", -.78, .09, .02, .11, hz-.05, hz+.20, JM, .15),
             bx("win_top", .50, 1.28, 1.26, 1.36, hz-.05, hz+.09, JM, .1), bx("win_bot", .54, 1.24, .76, .84, hz-.05, hz+.10, JM, .1),
             bx("win_l", .57, .64, .82, 1.28, hz-.05, hz+.07, JM, .1), bx("win_r", 1.14, 1.21, .82, 1.28, hz-.05, hz+.07, JM, .1), bx("win_bar", .865, .915, .82, 1.28, hz-.06, hz+.0, JM, .1),
             bx("floor", -hx, hx, 0, .08, -hz, hz, "#5d422c"), bx("dark", -.80, .11, .06, 1.34, hz-.34, hz-.28, "#1c120a")]
    # carved barge boards and the head at the apex
    for s in (1, -1):
        wood.append(box(f"barge{s}", R([s*(sl*cos(A)/2), H-sl*sin(A)/2+.02, hz+.24]), [r4(sl), .15, .08], W, rotate=[0, 0, r4(-s*A)], round=.15))
        wood.append(box(f"barge_b{s}", R([s*(sl*cos(A)/2), H-sl*sin(A)/2+.02, -hz-.24]), [r4(sl), .15, .08], W, rotate=[0, 0, r4(-s*A)], round=.15))
    fw, fe = small_face("Head", .50, [0, H-.28, hz+.36])
    wood += [bx("head_back", -.17, .17, H-.30, H+.22, hz+.22, hz+.37, W, .2), fw, ball("topknot", [0, H+.30, hz+.30], [.17, .24, .15], WL)]
    hf = hx+.02
    wood_th = [grp("roof", thatch_roof(H, A, sl, hz+.34), rotate=[0, 90, 0])]
    wood += [grp("sticks", ridge_sticks(H, hz+.30, 5), rotate=[0, 90, 0])]
    stones = []
    def stone(x, z, i): stones.append(ball(f"s{i}", R([x+r.uniform(-.03, .03), .10, z+r.uniform(-.03, .03)]), R([r.uniform(.24, .34), r.uniform(.20, .28), r.uniform(.24, .34)]), STONE[i % 4], rotate=[0, r.randrange(180), 0]))
    i = 0
    X, Z = hx+.24, hz+.24
    for k in range(13):
        x = -X+2*X*k/12
        stone(x, -Z, i); i += 1
        if not -.85 < x < .2: stone(x, Z, i); i += 1
    for k in range(1, 14):
        z = -Z+2*Z*k/14
        stone(-X, z, i); i += 1; stone(X, z, i); i += 1
    stones.append(bx("step", -.74, .04, 0, .07, hz+.05, hz+.48, "#8a6b48", .4))
    about = ("Low sleeping house. Mass: a shallow rectangle of upright planks under a steep thatch gable roof that overhangs well down the sides, gable end to the front. Cut: a low door and a small window in the front, the roof line across the gable boards. "
             "Repeats: planks, thatch tiers, ridge crossings, kerb stones. Added: rails, corner posts, door and window frames, barge boards with a carved head at the apex, a river-stone kerb.")
    return about, tags("house", ["sleeping house", "whare", "thatched hut", "maori house", "cottage", "hut"], "ground", {"Wood": M("lumber", hollow=True), "Thatch": M("thatch", hollow=True), "Stone": M("granite"), "Shell": TAG_EYE}, setting=["home", "town"]), \
        [L("Wood", wood, .75), L("Thatch", wood_th, .95), L("Stone", stones, .95), L("Shell", [fe], .25)]


@design(MA+"buildings/house_reed")
def house_reed():
    r = random.Random(21)
    hx, hz, A, H = 2.05, 1.45, 43.0, 3.08
    sl = (hz+.34)/cos(A); tn = math.tan(math.radians(A))
    RE = ("#c6a873", "#a98c5a", "#d3b985", "#94774a")
    DK = "#2a1a10"
    def reeds(n, half, top, gable=False, door=None):
        """A wall of raupo bundles in local x-y, outside +z."""
        p = .105
        m = int(2*half/p); p = 2*half/m
        kids = [bx("core", -half+.02, half-.02, .12, top, -.07, -.01, RE[3])]
        for k in range(3):
            c = len(range(k, m, 3))
            y1 = top
            kids.append(grp(f"set{k}", [cyl("reed", [0, (.10+(k*.03)+y1)/2, k*.008], p*.56, y1-.10-k*.03, RE[k], round=.3)], at=[r4(-half+p*(k+.5+3*(c-1)/2)), 0, 0], repeat=lin(c, 1, 1, 3*p, 0, 0)))
            kids.append(grp(f"skirt{k}", [box("tip", [0, .11+k*.012, k*.01], [p*.6, .26, p*.6], RE[(k+1) % 3], cone=.6, rotate=[180, 0, 0])], at=[r4(-half+p*(k+.5+3*(c-1)/2)), 0, .012], repeat=lin(c, 1, 1, 3*p, 0, 0)))
        if door:
            kids.append(bx("door_hole", door[0], door[1], 0, door[2], -.3, .3, DK, mode="sub"))
        if gable:
            for s in (1, -1):
                kids.append(box(f"roofline{s}", R([s*1.6*sin(tA), H-.0+1.6*cos(tA), 0]), [9, 3.2, 1], RE[3], rotate=[0, 0, r4(-s*tA)], mode="sub"))
        return grp(n, kids)
    tA = A
    D0, D1, DH = .10, .90, 1.46
    reed = [grp("front", [reeds("f", hx, 1.80, door=(D0, D1, DH))], at=[0, 0, hz]), grp("back", [grp("t", [reeds("b", hx, 1.80)], rotate=[0, 180, 0])], at=[0, 0, -hz])]
    for s in (1, -1):
        # gable ends: clipped under the two roof slopes
        g = reeds(f"g{s}", hz, H, gable=True)
        reed.append(grp(f"side{s}", [grp("t", [g], rotate=[0, 90*s, 0])], at=[s*hx, 0, 0]))
    wood = []
    RA, JM = "#b79a62", "#83593a"
    for y in (.50, 1.02, 1.56):
        wood += [bx(f"rl{y}", -hx-.02, D0-.06, y-.028, y+.028, hz+.05, hz+.10, RA, .5), bx(f"rb{y}", -hx-.02, hx+.02, y-.028, y+.028, -hz-.10, -hz-.05, RA, .5),
                 bx(f"rs{y}", hx+.05, hx+.10, y-.028, y+.028, -hz, hz, RA, .5, mirror="x")]
        wood.append(bx(f"rr{y}", D1+.06, hx+.02, y-.028, y+.028, hz+.05, hz+.10, RA, .5))
    for x in (-hx-.03, hx+.03):
        for z in (-hz-.03, hz+.03): wood.append(cyl(f"post{x}{z}", [x, .92, z], .075, 1.84, JM, round=.1))
    wood += [bx("jl", D0-.10, D0+.02, 0, DH+.02, hz-.08, hz+.14, JM, .2), bx("jr", D1-.02, D1+.10, 0, DH+.02, hz-.08, hz+.14, JM, .2), bx("lintel", D0-.14, D1+.14, DH-.02, DH+.11, hz-.08, hz+.16, JM, .2),
             bx("sill", D0, D1, 0, .14, hz-.02, hz+.14, JM, .2), bx("half_door", D0+.04, D1-.04, .10, .42, hz-.12, hz-.06, "#6a4a30"),
             bx("floor", -hx, hx, 0, .09, -hz, hz, "#6a4a30"), bx("dark", D0-.06, D1+.06, 0, DH+.04, hz-.32, hz-.26, "#21140c")]
    for x in (-hx-.02, hx+.02):
        for s in (1, -1):
            wood.append(box(f"verge{x}{s}", R([x+(.22 if x > 0 else -.22), H-sl*sin(A)/2+.04, s*sl*cos(A)/2]), [.09, .10, r4(sl)], JM, rotate=[r4(s*A), 0, 0], round=.2))
    roof = thatch_roof(H, A, sl, hx+.29)
    under = lambda c: bx("ground", -5, 5, -1, 0, -5, 5, c, mode="sub")
    reed = [grp("walls", reed+[under(RE[3])])]
    roof = [grp("roof", roof+[ball("crumb", [1.75, 1.33, 1.88], .12, "#8a7048", mode="sub")])]
    wood += ridge_sticks(H, hx+.30, 6)
    rope = [grp(f"tie{y}", [box("a", [0, 0, 0], [.035, .15, .03], ROPE_, rotate=[0, 0, 38], round=.4), box("b", [0, 0, .006], [.035, .15, .03], ROPE_, rotate=[0, 0, -38], round=.4)],
                at=[-1.02, y, hz+.10], repeat=lin(4, 1, 1, .55, 0, 0)) for y in (.50, 1.02, 1.56)]
    about = ("Reed house. Mass: a long low box of upright raupo bundles with ragged feet under a steep shaggy gable roof, ridge across the front. Cut: the low doorway, the gable ends trimmed to the roof. Repeats: reed bundles, thatch tiers, ridge crossings, lashings. "
             "Added: split-cane rails, corner posts, door frame and low board, verge boards.")
    return about, tags("house", ["reed house", "raupo house", "thatched house", "whare", "reed hut", "hut"], "ground", {"Reed": M("reed", hollow=True), "Wood": M("lumber"), "Thatch": M("thatch", hollow=True), "Rope": RP}, setting=["home", "town"]), \
        [L("Reed", reed, .92), L("Wood", wood, .7), L("Thatch", roof, .95), L("Rope", rope, .9)]


@design(MA+"buildings/rack_drying")
def rack_drying():
    r = random.Random(7)
    X, Z, Y = 1.35, 1.0, 2.0
    PC = ("#8a684a", "#7a5a3e", "#967355")
    wood, rope = [], []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        h = Y+.66+r.uniform(-.05, .08); x, z = sx*X, sz*Z
        wood += [spl(f"post{i}", [(x+sx*.03, 0, z+sz*.02, .10), (x-.02, h*.45, z+.015, .088), (x+.012, h*.75, z-.012, .086), (x, h-.02, z, .074)], PC[i % 3]),
                 cyl(f"cap{i}", [x, h+.045, z], .06, .02, END, round=.2), cyl(f"collar{i}", [x, h-.03, z], .08, .13, PC[i % 3], round=.15),
                 bx(f"ground{i}", x-.2, x+.2, -1, 0, z-.2, z+.2, PC[0], mode="sub")]
    for sz in (1, -1):
        z = sz*(Z+.10)
        wood.append(cyl(f"bearer{sz}", [0, Y-.10, z], .07, 2*X+.62, PC[2], axis="x", round=.2))
        wood.append(cyl(f"bend{sz}", [X+.315, Y-.10, z], .048, .016, END, axis="x", mirror="x"))
    for sx in (1, -1):
        wood.append(cyl(f"cross{sx}", [sx*(X-.10), Y-.015, 0], .06, 2*Z+.66, PC[1], axis="z", round=.2))
    for sz in (1, -1):
        wood.append(cyl(f"stringer{sz}", [0, Y+.055, sz*(Z-.28)], .05, 2*X+.30, PC[2], axis="x", round=.2))
    n = 15; st = (2*X-.1)/(n-1)
    for i in range(n):
        x = -X+.05+st*i; l = 2*Z+.42+r.uniform(-.08, .14)
        wood.append(cyl(f"slat{i}", R([x+r.uniform(-.012, .012), Y+.11, r.uniform(-.04, .04)]), .042, r4(l), ("#a78660", "#957451", "#b4946b")[i % 3], axis="z", round=.25))
    for sx in (1, -1):
        for sz in (1, -1):
            x, z = sx*X, sz*Z
            rope += [lashing(f"post_l{sx}{sz}", [x, Y-.10, z], .122, "y", .17), lashing(f"b_l{sx}{sz}", [sx*(X-.19), Y-.10, sz*(Z+.10)], .092, "x", .11)]
    for sz in (1, -1):
        rope.append(grp(f"slat_tie{sz}", [box("t", [0, 0, 0], [.055, .08, .12], ROPE_, round=.6)], at=[0, Y+.125, sz*(Z-.28)], repeat=lin(7, 1, 1, st*2, 0, 0)))
    about = ("Bare drying platform. Mass: four tall round posts carrying two bearers and two cross poles, and a deck of fifteen round slats with open gaps. Cut: feet flat on the ground. Repeats: slats and ties. Added: cord lashings at every post; the posts stand above the deck.")
    return about, tags("rack", ["drying platform", "drying rack", "fish rack", "food platform", "raised platform", "whata"], "ground", {"Wood": M("log"), "Rope": RP}, setting=["camp", "farm"]), \
        [L("Wood", wood, .8), L("Rope", rope, .9)]


@design(MA+"stairs/steps_deck")
def steps_deck():
    r = random.Random(4)
    hz = .72
    PC, BD = ("#7c5b3f", "#8a684a", "#70513a"), ("#a5825c", "#94724f", "#b29068", "#9c7a55")
    HY, LY = 1.45, .45
    wood, rope = [], []
    def deck(n, x0, x1, y):
        m = 7; w = 2*hz/m
        for i in range(m):
            wood.append(bx(f"{n}b{i}", x0-.04+r.uniform(-.04, .02), x1+.04+r.uniform(-.02, .04), y-.07, y, -hz+w*i+.012, -hz+w*(i+1)-.012, BD[i % 4], .12))
        for x in (x0+.08, x1-.08): wood.append(cyl(f"{n}j{x}", [x, y-.13, 0], .065, 2*hz+.30, PC[0], axis="z", round=.2))
        wood.append(cyl(f"{n}beam", [(x0+x1)/2, y-.23, hz-.05], .055, x1-x0+.24, PC[2], axis="x", round=.2, mirror="z"))
    XT0, XT1, XL0, XL1 = -1.75, -.60, .75, 1.75
    deck("hi", XT0, XT1, HY); deck("lo", XL0, XL1, LY)
    posts = {XT0+.04: HY+.78, XT1: HY+.82, XL0+.02: LY+.80, XL1-.04: LY+.72}
    for i, (x, h) in enumerate(posts.items()):
        wood += [cyl(f"post{i}", [x, h/2, hz+.02], .085, h, PC[i % 3], round=.08, mirror="z"), cyl(f"cap{i}", [x, h, hz+.02], .06, .018, END, round=.2, mirror="z")]
        for y in ((HY-.13,) if x < 0 else (LY-.13,)):
            rope.append(grp(f"lash{i}", [lashing("l", [x, y, hz+.02], .103, "y", .14)], mirror="z"))
    n = 5; run = (XL0-XT1)/n; rise = (HY-LY)/(n+1)
    for i in range(n):
        x = XT1+run*(i+.5); y = HY-rise*(i+1)
        wood.append(bx(f"tread{i}", x-run*.55, x+run*.55, y-.075, y, -hz+.03, hz-.03, BD[(i+1) % 4], .15))
    a = math.degrees(math.atan2(HY-LY, XL0-XT1)); ln = math.hypot(HY-LY, XL0-XT1)
    wood.append(box("stringer", [r4((XT1+XL0)/2), r4((HY+LY)/2-.17), hz-.09], [r4(ln+.16), .17, .09], PC[1], rotate=[0, 0, r4(-a)], round=.2, mirror="z"))
    wood += [rod("hand", (XT1, HY+.68, hz+.02), (XL0+.02, LY+.68, hz+.02), .05, BD[2], round=.2, mirror="z"),
             rod("rail_top_side", (XT0+.04, HY+.66, hz+.02), (XT1, HY+.70, hz+.02), .045, BD[0], round=.2, mirror="z"),
             cyl("rail_top_back", [XT0+.04, HY+.60, 0], .045, 2*hz, BD[1], axis="z", round=.2),
             ]
    for x, y in ((XT1, HY+.69), (XL0+.02, LY+.69), (XT0+.04, HY+.64)):
        rope.append(grp(f"rl{x}", [lashing("l", [x, y, hz+.02], .10, "y", .11)], mirror="z"))
    about = ("Deck stairs. Mass: a high plank deck and a low one on round posts, joined by a flight of five thick open treads on two sloping stringers. Repeats: boards, treads. Added: joists and beams with their ends showing, pole handrails down both sides of the flight and round the head, cord lashings.")
    return about, tags("stairs", ["deck stairs", "wooden stairs", "stairs with rails", "landing", "boardwalk steps", "steps"], "ground", {"Wood": M("log"), "Rope": RP}, setting=["town", "harbour"]), \
        [L("Wood", wood, .75), L("Rope", rope, .9)]


@design(MP+"monuments/memorial_carved")
def memorial_carved():
    r = random.Random(9)
    G, G2, G3, GD = "#9a988e", "#86847b", "#a9a79c", "#5f5d56"
    half = 1.60
    stone = [bx("base", -half, half, 0, .20, -half, half, G2, .03), bx("base_line", -.012, .012, -1, 1, half-.035, half+.1, GD, mode="sub"),
             grp("joints", [box("j", [0, .1, half], [.022, .3, .08], GD, repeat=lin(4, 1, 1, .8, 0, 0))], mode="sub"),
             grp("joints_x", [box("j", [half, .1, 0], [.08, .3, .022], GD, repeat=lin(1, 1, 4, 0, 0, .8), mirror="x")], mode="sub"),
             bx("plinth", -.52, .52, .18, .40, -.46, .46, G, .08), bx("plinth2", -.40, .40, .38, .56, -.34, .34, G3, .08)]
    zf = .17
    pillar = grp("pillar", [bx("shaft", -.27, .27, .54, 2.95, -.17, zf, G, .05),
                            box("shoulder", [.33, 2.95, 0], [.36, .30, .6], G, rotate=[0, 0, 45], mode="sub", mirror="x"),
                            bx("panel", -.20, .20, .68, 2.62, zf-.035, zf+.2, G2, mode="sub"),
                            box("chip", [.28, .9, .17], [.09, .3, .09], G2, rotate=[0, 45, 12], mode="sub")])
    zz = zf-.022
    rel = []
    rel += [spl("sp_top", [(x, y, zz, .030) for x, y in coil_pts(0, 2.36, .165, .03, 2.0, -90, 1)], G3)]
    rel += [spl("sp_midl", [(x, y, zz, .025) for x, y in coil_pts(-.075, 1.86, .095, .02, 1.5, 0, 1)], G3), spl("sp_midr", [(x, y, zz, .025) for x, y in coil_pts(.075, 1.68, .095, .02, 1.5, 180, 1)], G3)]
    rel += [spl("link", [(x, y, zz, .026) for x, y in ((0, 2.20), (.04, 2.08), (-.02, 1.98), (.02, 1.86))], G3), bx("bar", -.20, .20, 2.03, 2.09, zz-.02, zz+.025, G3, .5) if False else bx("bar", -.18, .18, 1.49, 1.55, zz-.02, zz+.025, G3, .5)]
    for i, y in enumerate((1.34, 1.14, .94)):
        rel.append(spl(f"chev{i}", [(-.14, y-.06, zz, .026), (0, y+.06, zz, .028), (.14, y-.06, zz, .026)], G3))
    rel.append(boss("dot", 0, .80, zz, .06, .06))
    rel[-1] = cyl("dot", [0, .80, zz], .055, .06, G3, axis="z", round=.3)
    stone += [pillar, *rel]
    # fence: eight stone posts, wooden palings between them
    E = 1.38
    spots = [(-E, -E), (0, -E), (E, -E), (-E, 0), (E, 0), (-E, E), (-.48, E), (.48, E), (E, E)]
    for i, (x, z) in enumerate(spots):
        stone += [bx(f"fp{i}", x-.10, x+.10, .18, 1.0, z-.10, z+.10, (G, G3, G2)[i % 3], .08), bx(f"fc{i}", x-.12, x+.12, .94, 1.08, z-.12, z+.12, G3, .3)]
    wood = []
    def panel(n, a, b):
        (x0, z0), (x1, z1) = a, b
        along = x1 != x0
        u0, u1 = (x0, x1) if along else (z0, z1)
        u0 += .08; u1 -= .08; m = max(3, int((u1-u0)/.17)); st = (u1-u0)/m
        pos = lambda u, y: [u, y, z0] if along else [x0, y, u]
        sz = lambda l, h, d: [l, h, d] if along else [d, h, l]
        for k, y in enumerate((.38, .76)):
            wood.append(box(f"{n}r{k}", R(pos((u0+u1)/2, y)), R(sz(u1-u0+.06, .075, .075)), "#7d5c40", round=.2))
        for k in range(m):
            wood.append(box(f"{n}p{k}", R(pos(u0+st*(k+.5), .56+r.uniform(-.012, .012))), R(sz(.072, .66, .045)), ("#9a7754", "#86654a", "#a9855f")[k % 3], round=.2))
    for i, (a, b) in enumerate((((-E, -E), (0, -E)), ((0, -E), (E, -E)), ((-E, -E), (-E, 0)), ((-E, 0), (-E, E)), ((E, -E), (E, 0)), ((E, 0), (E, E)), ((-E, E), (-.48, E)), ((.48, E), (E, E)))):
        panel(f"f{i}", a, b)
    about = ("Fenced memorial. Mass: a square stone slab, a two-step plinth and a tall upright stone with a pointed head. Cut: slab joints, the sunk face of the stone, its bevelled shoulders. Added: raised spirals, a bar and chevrons on the face; "
             "nine capped stone posts with wooden paling panels between them, open in front.")
    return about, tags("memorial", ["memorial stone", "carved monument", "fenced grave", "standing stone", "obelisk", "shrine"], "ground", {"Stone": M("granite", finish=["carved"]), "Wood": M("lumber")}, setting=["town", "graveyard"]), \
        [L("Stone", stone, .9), L("Wood", wood, .8)]


# ================================================================ PART 2: First Nations
FNW = M("cedar", finish=["carved"])


@design(FA+"posts/post_notched")
def post_notched():
    r = random.Random(2); w = .37; C, C2_, CDK = "#9d6840", "#8a5532", "#3f2413"
    body = [bx("shaft", -w, w, 0, 2.90, -w, w, C, .03),
            bx("mort_z", -.21, .05, 2.02, 2.42, -1, 1, CDK, mode="sub"), bx("mort_x", -1, 1, 2.02, 2.42, -.19, .07, CDK, mode="sub"),
            bx("notch_a", .05, .6, 2.50, 3.5, .05, .6, C2_, mode="sub"), bx("notch_b", -.6, -.15, 2.58, 3.5, .05, .6, C2_, mode="sub"),
            bx("notch_c", .12, .6, 2.66, 3.5, -.6, -.08, C2_, mode="sub"), bx("notch_d", -.6, -.17, 2.74, 3.5, -.6, -.12, C2_, mode="sub")]
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        for j in range(3):
            y = .2+j*.6+r.uniform(-.12, .12)
            body.append(box(f"wane{i}{j}", R([sx*(w+.035), y, sz*(w+.035)]), [.16, r4(r.uniform(.4, .75)), .16], C2_, rotate=[r4(r.uniform(-5, 5)), 45, r4(r.uniform(-5, 5))], mode="sub"))
    for side in range(4):
        cuts = [ball(f"adze{k}", R([x, y+r.uniform(-.08, .08), w+.025]), R([r.uniform(.24, .34), r.uniform(.6, .85), .085]), (C2_, "#935e39")[k % 2], rotate=[0, 0, r4(r.uniform(-5, 5))])
                for k, (x, y) in enumerate(((-.18, .55), (.17, .9), (-.12, 1.35), (.19, 1.7), (-.2, 1.85)))]
        cuts += [box(f"split{k}", R([x, y, w]), R([.028-.008*k, l, .11]), CDK, rotate=[0, 0, r4(r.uniform(-4, 4))]) for k, (x, y, l) in enumerate(((r.uniform(-.15, .15), .3, r.uniform(.6, .9)), (r.uniform(-.2, .2), 1.4, r.uniform(.5, 1.0))))]
        body.append(grp(f"face{side}", [grp("c", cuts)], rotate=[0, 90*side, 0], mode="sub"))
    about = ("Notched post. Mass: one square split cedar timber. Cut: two through mortises crossing for the beams, a head stepped down in four different notches, waney corners, adze scoops and foot splits on all four faces.")
    return about, tags("post", ["notched post", "cedar post", "house post", "beam post", "pillar", "timber post"], "ground", {"Wood": FNW}, sockets=POST, **TOWN), [L("Wood", body, .8)]


@design(FA+"roofs/roof_frame")
def roof_frame():
    r = random.Random(6); C = ("#a9714a", "#9a623d", "#b98258")
    A = 32.0; Lz = 2.1
    ax = [-.95, -.32, .32, .95]
    frame, rope = [], []
    # purlins (heavy, under), rafters, thin battens (over)
    for i, z in enumerate((.62, -.72)):
        frame.append(cyl(f"purlin{i}", [r4(r.uniform(-.04, .04)), 0, z], .10, 2.75, C[i % 3], axis="x", round=.15))
    for i, x in enumerate(ax):
        frame.append(cyl(f"rafter{i}", [x, .17, r4(r.uniform(-.05, .05))], .078, r4(Lz+r.uniform(-.08, .1)), C[(i+1) % 3], axis="z", round=.15))
        for z in (.62, -.72): rope.append(lashing(f"pl{i}{z}", [x, .09, z], .128, "x", .12))
    for i, z in enumerate((.30, -.10, -.48)):
        frame.append(cyl(f"batten{i}", [r4(r.uniform(-.06, .06)), .285, z], .047, r4(2.42+r.uniform(-.1, .1)), C[(i+2) % 3], axis="x", round=.2))
        for j, x in enumerate(ax):
            rope.append(grp(f"cross{i}{j}", [box("a", [0, 0, 0], [.04, .035, .20], ROPE_, rotate=[0, 42, 0], round=.6), box("b", [0, .008, 0], [.04, .035, .20], ROPE_, rotate=[0, -42, 0], round=.6)], at=[x, .335, z]))
    ca, sa = cos(A), sin(A)
    low = (Lz/2+.06)*sa; y0 = r4(low+.05*ca)
    g = lambda nm, kids: grp(nm, [grp("tilt", kids, rotate=[A, 0, 0])], at=[0, y0, 0])
    z = -.72; py, pz = y0-z*sa-.06, z*ca
    wood = [g("Frame", frame)]
    for x in (-1.20, 1.20):
        wood.append(rod(f"prop{x}", (x*1.02, 0, pz-.45), (x, py+.02, pz), .07, C[1], round=.1))
    wood.append(bx("ground", -3, 3, -1, 0, -3, 3, C[1], mode="sub"))
    about = ("Lashed roof frame. Mass: a sloping lattice of two heavy purlins, four rafters over them and three thin battens on top, propped at the back by two poles. Repeats: cord lashings at every crossing, round the rafter and crossed over the batten. Cut: feet flat on the ground.")
    return about, tags("roof", ["roof frame", "rafters", "roof lattice", "pole frame", "roof section", "trellis roof"], "roof", {"Wood": M("cedar"), "Rope": RP}, **TOWN), \
        [L("Wood", wood, .8), L("Rope", [g("Ties", rope)], .95)]


@design(FA+"doors/door_ring_carved")
def door_ring_carved():
    cy, OW, OH, IW, IH = 1.06, 1.66, 2.12, .98, 1.46
    WOOD_, WOODD = "#ab7144", "#5a341c"
    def ell(n, w, h, c, d, **k): return S("cylinder", n, [0, cy, 0], [w, d, h], c, rotate=[90, 0, 0], **k)
    ring = [ell("outer", OW, OH, WOOD_, .30, round=.06), ell("inner", IW, IH, WOODD, 1.0, mode="sub"),
            grp("lips", [grp("g", [ell("o", OW-.09, OH-.09, WOODD, .05), ell("i", OW-.14, OH-.14, WOODD, .2, mode="sub")], at=[0, 0, .15])], mode="sub", mirror="z"),
            grp("lips_in", [grp("g", [ell("o", IW+.15, IH+.15, WOODD, .05), ell("i", IW+.09, IH+.09, WOODD, .2, mode="sub")], at=[0, 0, .15])], mode="sub", mirror="z"),
            bx("foot", -.40, .40, 0, .09, -.16, .16, WOOD_, .25)]
    a, b = (OW+IW)/4, (OH+IH)/4
    z0 = .15
    def on(t): return (a*cos(t), cy+b*sin(t))
    def tang(t): return math.degrees(math.atan2(b*cos(t), -a*sin(t)))
    layers = {"black": [], "cream": [], "red": [], "dark": []}
    def ov(key, c, t, w, h, d, off=0.0):
        x, y = on(t); tg = tang(t)+180          # bowed top toward the outside of the ring
        nx, ny = cos(t)/a, sin(t)/b; nl = math.hypot(nx, ny)
        layers[key].append(ovoid(f"{key}{len(layers[key])}", [x+nx/nl*off, y+ny/nl*off, z0+d-.1], w, h, c, .2, (0, 0, tg)))
    for t in (58, 122):            # the two great eyes at the top
        ov("black", BLK, t, .46, .25, .012); ov("cream", CRM, t, .36, .165, .022); ov("red", BG, t, .24, .105, .030); ov("dark", BLK, t, .13, .07, .038)
    for t in (4, 176, -48, -132):  # ovoid joints down the sides
        ov("black", BLK, t, .33, .235, .012); ov("cream", CRM, t, .23, .15, .022); ov("dark", BLK, t, .12, .085, .030)
    for t in (30, 150, -22, -158):  # red U forms between them
        ov("red", RED, t, .24, .15, .018, .02); ov("cream", WOOD_, t, .14, .08, .024, -.02)
    for t in (90,):
        ov("red", RED, t, .17, .13, .016, .03); ov("dark", BLK, t, .07, .06, .028, .03)
    for s in (-1, 1):
        for i, t0 in enumerate((38, 140)):
            pass
    layers["black"] += [spl("brow", [(*on(t), z0, .030) for t in range(42, 140, 8)], BLK) if False else spl("brow", [(x*1.14, cy+(y-cy)*1.13, z0-.006, .028) for x, y in [on(t) for t in range(48, 133, 7)]], BLK),
                        spl("chin", [(x, y, z0-.008, .030) for x, y in [(-.34, .16), (-.17, .20), (-.08, .12), (0, .22), (.08, .12), (.17, .20), (.34, .16)]], BLK)]
    layers["red"].append(spl("mouth", [(x, y, z0-.004, .028) for x, y in [(-.24, .285), (-.1, .255), (0, .30), (.1, .255), (.24, .285)]], RED))
    paint = [grp(f"paint_{k}", v) for k, v in layers.items() if v]
    body = ring+[grp("paint", paint, mirror="z")]
    about = ("Oval entrance ring. Mass: a thick upright oval of cedar on a small flat foot. Cut: the oval doorway and a groove round each edge, both faces. Added: crest-style forms of our own design in raised paint: two great ovoid eyes at the top, ovoid joints and red U forms down the sides, a brow and a mouth. Both faces alike.")
    return about, tags("door", ["oval doorway", "carved door ring", "entrance ring", "longhouse entrance", "portal", "doorway"], "opening", {"Wood": M("cedar", finish=["carved", "painted"])},
                       cut={"shape": "circle", "at": [0, r4(cy-.78), 0], "size": [1.56, 1.56]}, **TOWN), [L("Wood", body, .7)]


@design(FA+"doors/door_plank_bar")
def door_plank_bar():
    r = random.Random(8)
    ow, oh = 1.06, 1.66
    IRON, IRONL = "#3e4245", "#5c6164"
    frame = [bx("jamb", ow/2, ow/2+.14, 0, oh+.06, -.17, .17, "#7c4728", .08, mirror="x"), bx("lintel", -ow/2-.22, ow/2+.22, oh+.02, oh+.19, -.19, .19, "#8a5130", .1),
             bx("sill", -ow/2-.14, ow/2+.14, 0, .08, -.19, .19, CD, .15),
             bx("jamb_line", ow/2+.06, ow/2+.075, .1, oh, -.5, .5, GAP, mode="sub", mirror="x") if False else grp("lines", [box("l", [ow/2+.07, .84, .17], [.022, 1.5, .03], GAP, mirror="x")], mode="sub"),
             grp("pegs", [cyl("peg", [ow/2+.07, oh+.105, .19], .028, .03, CL_, axis="z", round=.3)], mirror="x")]
    z = .045
    boards = []
    x = -ow/2+.008
    ws = [r.uniform(.85, 1.15) for _ in range(6)]; k = (ow-.016)/sum(ws)
    for i, w in enumerate(ws):
        w *= k
        boards.append(bx(f"b{i}", x+.005, x+w-.005, .085+r.uniform(0, .02), oh+.015-r.uniform(0, .022), z-.045, z+.038+r.uniform(-.004, .006), CED[i % 4], .06))
        x += w
    leaf = [bx("back", -ow/2+.02, ow/2-.02, .12, oh-.03, z-.04, z-.01, GAP), *boards]
    for y in (.36, 1.38):
        leaf += [bx(f"batten{y}", -ow/2+.02, ow/2-.02, y-.065, y+.065, z+.02, z+.092, CL_, .15), grp(f"pg{y}", [cyl("p", [0, y, z+.092], .022, .025, CD, axis="z", round=.3)], at=[.17, 0, 0], repeat=lin(3, 1, 1, .15, 0, 0))]
    metal = []
    for y in (.36, 1.38):
        metal += [cyl(f"knuckle{y}", [-ow/2+.022, y, z+.08], .034, .17, IRON, round=.2),
                  spl(f"strap{y}", [(-ow/2+.02, y, z+.098, .030), (-.33, y, z+.098, .025), (-.18, y+.004, z+.098, .033), (-.07, y, z+.098, .012)], IRON),
                  grp(f"rivets{y}", [ball("r", [0, y, z+.125], .032, IRONL)], at=[-.33, 0, 0], repeat=lin(3, 1, 1, .12, 0, 0))]
    # the wooden bar in two keepers
    by = .94
    keep = [bx("keeper", .30, .39, by-.14, by+.14, z+.03, z+.15, "#c89a68", .3), bx("slot", .2, .5, by-.045, by+.045, z+.05, z+.125, CD, mode="sub"),
            bx("guide", -.02, .06, by-.085, by+.085, z+.03, z+.14, "#c89a68", .3), bx("slot2", -.1, .14, by-.045, by+.045, z+.05, z+.125, CD, mode="sub")]
    leaf += keep
    bar = [cyl("bar", [.21, by, z+.088], .043, .56, "#d2a976", axis="x", round=.25), cyl("knob", [-.08, by, z+.088], .062, .07, "#d2a976", axis="x", round=.4),
           cyl("handle", [.16, by, z+.14], .028, .09, "#c89a68", axis="z", round=.4)]
    about = ("Plank door with a bar. Mass: a surround of two jambs, a lintel and a sill; a leaf of six uneven split boards with two battens. Cut: board joints, keeper slots, frame grooves. Added: iron strap hinges with rivets (hung on the left), two wooden keepers and a sliding wooden bar. The leaf swings, the bar slides.")
    return about, tags("door", ["plank door", "wooden door", "barred door", "cedar door", "bolted door"], "opening",
                       {"Wood": FNW, "Wood_door": FNW, "Metal_door": M("iron"), "Wood_bar": M("cedar")},
                       parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": [r4(-ow/2+.022), 0, r4(z+.08)], "axis": [0, 1, 0]},
                              "bar": {"layers": ["Wood_bar"], "joint": "slide", "pivot": [.21, by, r4(z+.088)], "axis": [1, 0, 0], "on": "door"}},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [r4(ow+.14), r4(oh+.10)]}, **TOWN), \
        [L("Wood", frame, .8), L("Wood_door", leaf, .75), L("Metal_door", metal, .5, .7), L("Wood_bar", bar, .6)]


@design(FA+"windows/window_round_carved")
def window_round_carved():
    half, cy, hole = .70, .70, .33
    WP = ("#a46a41", "#96603a", "#b07649", "#9d653e")
    FD, LT = "#5b351d", "#c08a58"
    panel = []
    w = 2*half/6
    for i in range(6):
        panel.append(bx(f"b{i}", -half+w*i+(.005 if i else 0), -half+w*(i+1)-(.005 if i < 5 else 0), 0, 2*half, -.09, .09, WP[i % 4], .04))
    panel.append(bx("back", -half+.02, half-.02, .02, 2*half-.02, -.05, .05, FD))
    def disc(n, r, c, d=.6, **k): return cyl(n, [0, cy, 0], r, d, c, axis="z", **k)
    panel += [disc("hole", hole, FD, mode="sub"),
              grp("field", [grp("g", [disc("o", .655, FD, .07), disc("i", .405, FD, .2, mode="sub")], at=[0, 0, .09])], mode="sub", mirror="z")]
    def ringz(n, ro, ri, z0, z1, c): return grp(n, [cyl("o", [0, cy, (z0+z1)/2], ro, z1-z0, c, axis="z", round=.1), cyl("i", [0, cy, (z0+z1)/2], ri, z1-z0+.2, c, axis="z", mode="sub")])
    carve = [ringz("rim_in", .405, hole, .04, .125, LT), ringz("rim_out", .692, .655, .04, .112, LT)]
    R0 = .53
    def pos(t, rr): return (rr*cos(t), cy+rr*sin(t))
    def ov(n, t, rr, ww, hh, c, z1, tl=-90):
        x, y = pos(t, rr); return ovoid(n, [x, y, z1-.05], ww, hh, c, .1, (0, 0, t+tl))
    eyes = []
    for i in range(6):
        t = 90+60*i
        carve += [grp(f"ov{i}", [ov("o", t, R0, .225, .185, LT, .112), ov("in", t, R0-.005, .155, .115, FD, .15) | {"mode": "sub"}]),
                  ov(f"pupil{i}", t, R0-.004, .085, .066, LT, .108)]
        for s in (-1, 1):
            a = t+s*19
            carve.append(spl(f"u{i}{s}", [(*pos(a, .625), .082, .012), (*pos(a+s*7, .59), .082, .023), (*pos(a+s*8.5, .525), .082, .025), (*pos(a+s*5, .465), .082, .022), (*pos(a-s*4, .438), .082, .012)], LT))
        carve.append(ov(f"tri{i}", t+30, .56, .085, .07, LT, .108, 90))
    panel.append(grp("carving", carve, mirror="z"))
    panel.append(disc("clear", hole, FD, mode="sub"))
    about = ("Round carved window. Mass: a square panel of six upright cedar boards. Cut: the round hole, a sunk ring field on both faces, board joints. Added: raised rims round the field and in it six ovoids with pupils, U forms and small joints of our own design, turning round the hole. Both faces alike.")
    return about, tags("window", ["round window", "carved window", "porthole", "cedar window", "circle window"], "opening", {"Wood": M("cedar", finish=["carved"])},
                       cut={"shape": "circle", "at": [0, r4(cy-.50), 0], "size": [1.0, 1.0]}, **TOWN), [L("Wood", panel, .7)]


def ends_x(c, y=1.6): return box("ends", [0, y, 0], [3.0, 6, 2], c, mode="intersect")


@design(FA+"walls/wall_adzed_level")
def wall_adzed_level():
    r = random.Random(5)
    PC = ("#b4764a", "#a96b42", "#bb8053", "#ae7047"); SC = ("#a2663e", "#98603a", "#aa7048", "#9e633d")
    wood = [bx("core", -1.5, 1.5, .04, 3.14, -.09, .09, GAP)]
    hs = (1.08, 1.03, 1.09); y = 0
    for i, h in enumerate(hs):
        t = .19+(.01 if i % 2 else 0)
        kids = [bx("plank", -1.5, 1.5, y+(.022 if i else 0), y+h-(.022 if i < 2 else 0), -t, t, PC[i], .0)]
        for s in (1, -1):
            for j in range(5):
                yy = y+h*(j+.5)/5+r.uniform(-.045, .045); off = r.uniform(-.2, .2); pitch = r.uniform(.50, .62); m = int(2.9/pitch)
                kids.append(grp(f"row{s}{j}", [ball("adze", [0, 0, 0], [r4(pitch*r.uniform(1.12, 1.3)), r4(h/5*1.25), .07], SC[(i+j) % 4])], at=R([off*.5, yy, s*(t+.02)]), rotate=[0, 0, r4(r.uniform(-4.5, 4.5))], mode="sub",
                                repeat=lin(m, 1, 1, pitch, 0, 0)))
        if i < 2:
            kids += [box(f"bev{s}", R([r.uniform(-.8, .8), y+h-.012, s*t]), [r4(r.uniform(.5, 1.0)), .05, .05], SC[i], rotate=[45, 0, 0], mode="sub") for s in (1, -1)]
        kids.append(ends_x(PC[i]))
        wood.append(grp(f"p{i}", kids)); y += h
    about = ("Level plank wall. Mass: three thick split cedar planks laid on edge one above another, 3 m long, 3.2 high. Cut: rows of broad adze scoops all over both faces, open joints, worn arrises. Ends flat and square, sockets at the ends.")
    return about, tags("wall", ["plank wall", "adzed wall", "cedar wall", "wooden wall", "longhouse wall", "timber wall"], "ground", {"Wood": FNW}, sockets=walls(), **TOWN), [L("Wood", wood, .8)]


@design(FA+"walls/wall_board_silver")
def wall_board_silver():
    r = random.Random(15)
    PC = ("#948b80", "#a79e92", "#82796f", "#9b8b7b", "#8d857c"); DK = "#4b443d"; LT = "#bab2a6"
    wood = [bx("back", -1.5, 1.5, 0, 3.12, -.07, .07, DK)]
    for y in (.16, 2.78): wood.append(bx(f"rail{y}", -1.5, 1.5, y-.09, y+.09, -.19, .19, "#776d62", .02))
    ws = [r.uniform(.85, 1.18) for _ in range(8)]; k = 3.0/sum(ws); x = -1.5
    for i, w in enumerate(ws):
        w *= k; top = 3.2-r.uniform(0, .09) if i % 3 else 3.2; t = .135+r.uniform(-.012, .018)
        x0, x1 = x+(.010 if i else 0), x+w-(.010 if i < 7 else 0)
        kids = [bx("board", x0, x1, r.uniform(0, .03) if i % 3 else 0, top, -t, t, PC[(i*2) % 5], .03)]
        for j in range(3):
            xx = r.uniform(x0+.06, x1-.06); yy = r.uniform(.45, 2.6); l = r.uniform(.4, 1.3)
            kids.append(box(f"check{j}", R([xx, yy, t]), R([.014, l, .045]), DK, mode="sub", rotate=[0, 0, r4(r.uniform(-2, 2))], mirror="z"))
        kids.append(box("groove", R([(x0+x1)/2+r.uniform(-.06, .06), 1.6, t+.008]), [.075, 4, .03], PC[(i*2+1) % 5], mode="sub", mirror="z", round=.6))
        kids.append(box("streak", R([x0+w*.3, r.uniform(.9, 2.2), t-.004]), R([w*.22, r.uniform(.8, 1.6), .014]), (LT, "#877262")[i % 2], round=.9, mirror="z"))
        kids.append(grp("nails", [cyl("peg", [(x0+x1)/2, y, t+.004], .030, .022, DK, axis="z", round=.3, mirror="z") for y in (.16, 2.78)]))
        wood.append(grp(f"b{i}", kids)); x += w
    about = ("Weathered board wall. Mass: eight upright split boards of uneven width and length pegged to a head and foot rail. Cut: open joints, long weather checks and a shallow hollow down each board. Added: bleached and brown streaks, pegs. Silver grey. Ends flat, sockets at the ends.")
    return about, tags("wall", ["weathered wall", "grey board wall", "plank wall", "old wooden wall", "driftwood wall", "cedar wall"], "ground", {"Wood": M("cedar", condition=["weathered"])}, sockets=walls(), **TOWN), [L("Wood", wood, .9)]


@design(FA+"walls/wall_mat_cedar")
def wall_mat_cedar():
    NI, NJ = 10, 10; pw, ph = 3.0/NI, 3.2/NJ
    H_, V_ = ("#c39058", "#b6834d"), ("#a87442", "#9c6a3b")
    DK = "#5a3a1e"
    body = [bx("core", -1.5, 1.5, .02, 3.18, -.045, .045, DK)]
    faces = []
    for a in (0, 1):
        for b in (0, 1):
            horiz = (a+b) % 2 == 0
            c = (H_ if horiz else V_)[a]
            at = [r4(-1.5+pw*(a+.5)+2*pw*(NI/2-1)/2), r4(ph*(b+.5)+2*ph*(NJ/2-1)/2), .065]
            size = [pw*1.04, ph*.95, .085] if horiz else [pw*.95, ph*1.04, .085]
            cell = [box("strip", [0, 0, 0], R(size), c, round=.5)]
            for q in (-1, 1):
                cell.append(box(f"slit{q}", R([0, q*ph*.16, .05] if horiz else [q*pw*.16, 0, .05]), R([pw*1.2, .022, .05] if horiz else [.022, ph*1.2, .05]), DK, mode="sub"))
            # one strand repeated: its slits are cut with it
            strands = []
            for q in (-1, 0, 1):
                sz = [pw*1.05, ph*.29, .075] if horiz else [pw*.29, ph*1.05, .075]
                p = [0, q*ph*.32, 0] if horiz else [q*pw*.32, 0, 0]
                strands.append(box(f"st{q}", R(p), R(sz), c if q else (H_ if horiz else V_)[1-a], round=.55, repeat=lin(int(NI/2), int(NJ/2), 1, 2*pw, 2*ph, 0)))
            faces.append(grp(f"w{a}{b}", strands, at=at))
    face = grp("weave", faces+[ends_x(DK)])
    body.append(grp("both", [face], mirror="z"))
    frays = []
    for y in (3.185, .03):
        frays.append(grp(f"fray{y}", [box("end", [0, y, 0], [.05, .09 if y > 1 else .06, .11], "#b6834d", round=.4)], at=[0, 0, 0], repeat=lin(27, 1, 1, .11, 0, 0)))
    body += frays
    about = ("Cedar mat wall. Mass: a thin dark backing. Repeats: broad strips of bark woven over and under, in blocks of three that lie level and upright in turn like a chequer, rounded so each dives under its neighbour, on both faces. Added: cut strip ends along top and bottom. Ends flat, sockets at the ends.")
    return about, tags("wall", ["mat wall", "woven wall", "cedar mat", "bark mat wall", "woven screen", "matting"], "ground", {"Mat": M("cedar")}, sockets=walls(), **TOWN), [L("Mat", body, .9)]


@design(FA+"walls/wall_sewn_planks")
def wall_sewn_planks():
    r = random.Random(17)
    PC = ("#b0713f", "#a56838", "#bb7d49"); GR = "#8a5530"
    WITHE = "#77603a"
    wood, rope = [], []
    hs = (1.02, 1.0, 1.0); y = .02
    joints = []
    for i, h in enumerate(hs):
        y0, y1 = y, y+h; t = .135+.012*(i % 2)
        kids = [bx("plank", -1.5, 1.5, y0, y1-.035, -t, t, PC[i], .0)]
        for k, yy in enumerate((y0, y1-.035)):
            for j in range(4):
                x = -1.15+j*.76+r.uniform(-.18, .18)
                kids.append(ball(f"wane{k}{j}", R([x, yy, 0]), R([r.uniform(.35, .8), r.uniform(.035, .065), 1.0]), GR, mode="sub"))
        for s in (1, -1):
            for j in range(6):
                yy = y0+.1+(h-.2)*j/5+r.uniform(-.03, .03)
                kids.append(spl(f"grain{s}{j}", [(x, yy+r.uniform(-.035, .035), s*(t+.006), .017) for x in (-1.6+r.uniform(0, .5), -.6, .25, .9, 1.6-r.uniform(0, .5))], GR, mode="sub"))
            kids.append(ball(f"knot{s}", R([r.uniform(-.7, .7), r.uniform(y0+.25, y1-.3), s*t]), [.16, .09, .03], "#6e4224", mode="sub"))
        kids.append(ends_x(PC[i]))
        wood.append(grp(f"p{i}", kids)); y = y1
        joints.append(y1-.018)
    wood.append(bx("tongue", -1.48, 1.48, .1, 2.9, -.05, .05, GAP))
    # withe stitches over each joint and over the top, with a peg head
    for x in (-1.05, 1.05):
        for k, jy in enumerate(joints):
            top = k == 2
            for s in (1, -1):
                xx = x+(.04 if k % 2 else -.04)
                hi = jy+(.14 if top else .17); lo = jy-.17
                rope.append(spl(f"w{x}{k}{s}", [(xx, hi, s*.11, .036), (xx+.004, hi-.035, s*.170, .040), (xx, jy, s*.182, .042), (xx-.004, lo+.035, s*.170, .040), (xx, lo, s*.11, .036)], WITHE))
                for yy in ((lo,) if top else (lo, hi)):
                    wood.append(box(f"hole{x}{k}{s}{yy}", R([xx, yy, s*.145]), [.13, .075, .07], "#3a2212", round=.5, mode="sub"))
            if top: rope.append(cyl(f"over{x}", R([x-.04, 3.11, 0]), .04, .34, WITHE, axis="z", round=.6))
    about = ("Sewn plank wall. Mass: three wide split cedar planks on edge. Cut: waney edges, long grain hollows, knots, stitch holes, open joints. Added: thick withe stitches through the holes over every joint and over the top plank, both faces. Ends flat, sockets at the ends.")
    return about, tags("wall", ["sewn plank wall", "stitched wall", "lashed wall", "plank wall", "cedar wall", "wooden wall"], "ground", {"Wood": FNW, "Rope": RP}, sockets=walls(), **TOWN), \
        [L("Wood", wood, .8), L("Rope", rope, .95)]


@design(FA+"roofs/roof_shakes")
def roof_shakes():
    r = random.Random(10); C = ("#a9734c", "#98643f", "#b88258", "#8e5d3a", "#a36c45")
    A = 34.0; half = 1.25; sl = 2.25
    shakes = [bx("deck", -half+.08, half-.08, -.075, -.02, -sl/2+.1, sl/2-.06, "#5b3a22")]
    n = 5; ex = (sl-.08)/n
    for j in range(n):      # from the top (-z) to the eave (+z)
        z0 = -sl/2+ex*j; ln = ex+(.14 if j else .06)
        m = 9 if j % 2 else 8
        ws = [r.uniform(.8, 1.22) for _ in range(m)]; k = 2*half/sum(ws); x = -half
        for i, w in enumerate(ws):
            w *= k; l = ln+r.uniform(-.035, .06)
            zz = z0-(.14 if j else .0)+l/2+(.0)
            shakes.append(box(f"s{j}{i}", R([x+w/2, .035+r.uniform(-.006, .008), zz]), R([w-.022, .068, l]), C[r.randrange(5)], rotate=[3.6, r4(r.uniform(-1.2, 1.2)), 0], round=.06))
            x += w
    under = []
    for z in (-sl/2+.22, .0, sl/2-.3): under.append(cyl(f"batten{z}", [0, -.11, z], .055, 2*half+.1, "#8a5a38", axis="x", round=.15))
    for x in (-half+.28, 0, half-.28): under.append(bx(f"rafter{x}", x-.06, x+.06, -.27, -.14, -sl/2+.04, sl/2-.10, "#7c4e30", .1))
    ca, sa = cos(A), sin(A)
    y0 = r4((sl/2)*sa+.24*ca)
    zp = -.55; py = y0-zp*sa-.27*ca
    wood = [grp("Slope", [grp("tilt", under+shakes, rotate=[A, 0, 0])], at=[0, y0, 0])]
    pz = zp*ca-.27*sa
    for x in (-half+.28, half-.28):
        wood.append(cyl(f"post{x}", [x, r4(py/2), r4(pz)], .075, r4(py+.06), "#7c4e30", round=.1))
    wood.append(bx("ground", -3, 3, -1, 0, -3, 3, "#7c4e30", mode="sub"))
    about = ("Cedar shake roof section. Mass: a sloping deck on three rafters and three battens, propped at the back by two posts. Repeats: five overlapping courses of split shakes of uneven width, length and tone, joints staggered. Cut: the foot flat on the ground.")
    return about, tags("roof", ["shake roof", "shingle roof", "cedar roof", "roof section", "wooden roof", "shingles"], "roof", {"Wood": M("cedar")}, **TOWN), [L("Wood", wood, .85)]


@design(FA+"windows/shutter_propped")
def shutter_propped():
    r = random.Random(3)
    FR, FR2 = "#86502e", "#764527"
    ow = .92; y0, y1 = .22, 1.20
    frame = [bx("jamb", ow/2, ow/2+.13, .14, 1.26, -.15, .15, FR2, .08, mirror="x"),
             bx("lintel", -.71, .71, y1+.0, y1+.18, -.17, .18, FR, .08), bx("sill", -.68, .68, .05, .23, -.17, .20, FR, .08),
             grp("pegs", [cyl("peg", [ow/2+.065, y, .185], .03, .04, GAP, axis="z", round=.3, mirror="x") for y in (.14, y1+.09)]),
             grp("checks", [box("c", [-.3, y1+.09, .18], [.5, .012, .05], GAP), box("c2", [.28, .13, .20], [.45, .012, .05], GAP)], mode="sub")]
    hy, hz, ang = y1-.005, .175, 24.0
    H = y1-y0-.015
    leaf = [bx("back", -ow/2+.04, ow/2-.04, -H+.02, -.03, -.015, .0, CD)]
    m = 5; w = (ow-.02)/m
    for i in range(m):
        leaf.append(bx(f"b{i}", -ow/2+.01+w*i+.006, -ow/2+.01+w*(i+1)-.006, -H+r.uniform(0, .02), -.01, -.03, .03+r.uniform(-.005, .007), CED[i % 4], .08))
    for y in (-.19, -H+.19):
        leaf += [bx(f"batten{y}", -ow/2+.04, ow/2-.04, y-.055, y+.055, .02, .072, CL_, .15), grp(f"pg{y}", [cyl("p", [0, y, .072], .022, .025, GAP, axis="z", round=.3)], repeat=lin(5, 1, 1, w, 0, 0))]
    shutter = [grp("leaf", leaf, at=[0, hy, hz], rotate=[-ang, 0, 0])]
    wooden_pins = [cyl("hinge", [ow*.33, hy, hz], .04, .14, FR2, axis="x", round=.3, mirror="x")]
    # the prop: from the sill's outer edge up to the shutter's lower batten
    d = .19
    top = (-.14, hy-d*cos(ang)+.09*sin(ang), hz+d*sin(ang)+.09*cos(ang))
    foot = (.56, .035, .90)
    prop = [rod("prop", foot, top, .032, "#d0a46e", round=.2)]
    about = ("Propped shutter. Mass: a heavy frame of two jambs, a long lintel and sill with their ends standing out; a shutter of five split boards with two battens, hung at the top and swung out. Added: wooden hinge pins, pegs, and a loose stick standing on the ground that holds the shutter open.")
    return about, tags("window", ["propped shutter", "shutter", "wooden window", "plank shutter", "hatch window"], "opening",
                       {"Wood": FNW, "Wood_shutter": FNW, "Wood_prop": M("cedar")},
                       parts={"shutter": {"layers": ["Wood_shutter"], "joint": "hinge", "pivot": [0, r4(hy), r4(hz)], "axis": [1, 0, 0]},
                              "prop": {"layers": ["Wood_prop"], "joint": "loose"}},
                       cut={"shape": "rect", "at": [0, .14, 0], "size": [r4(ow+.13), 1.12]}, **TOWN), \
        [L("Wood", frame+wooden_pins, .8), L("Wood_shutter", shutter, .75), L("Wood_prop", prop, .7)]


def main(args):
    nf = ROOT / "_scratch/sh18/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t]; c = d / "candidates"; c.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (c / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"; nf.write_text(json.dumps(nums))
        if "house" in t:
            for l in layers: l["shapes"] = [quick(x) for x in l["shapes"]]
        out = json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float); f = c / f"{nums[t]}.json"
        if not f.exists() or f.read_text() != out: f.write_text(out)
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))


if __name__ == "__main__":
    main(sys.argv[1:])
