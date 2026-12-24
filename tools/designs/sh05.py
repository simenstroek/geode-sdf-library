"""SH05: the Korean kitchen house and nineteen Norse buildings and kit pieces from the reference sheets.
Usage: python tools/designs/sh05.py [type ...]   (writes the next free candidate, remembered in _scratch/sh05/numbers.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he12 import poly
from sh04 import plait, seg

W, WL, WD, G = "#8a5836", "#a8713f", "#6e4429", "#3a2417"
T1, T2 = "#7d6450", "#6a5243"
IR, IR_D = "#565a5f", "#383b3f"
ST, ST_L, ST_D = "#8f8d84", "#a5a398", "#6f6e68"
TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def M(m, **k): return {"material": m, **k}
def OAK(): return {"material": "oak", "hollow": True}
def SHN(): return {"material": "lumber", "condition": ["weathered"], "hollow": True}
def STONE(): return {"material": "granite"}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def beam(n, a, b, w, c, **k):
    """Square timber from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); y = d/l
    x = np.cross(y, [0, 0, 1.] if abs(y[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x)
    from he01 import euler
    return box(n, R((a+b)/2), R([w, l, w]), c, rotate=R(euler(np.column_stack([x, y, np.cross(x, y)]))), **k)
def turn(n, shapes, ang=-90, at=(0, 0, 0), **k): return grp(n, shapes, at=list(at), rotate=[0, ang, 0], **k)


# ---------------------------------------------------------------- shared parts
def slope(n, ln, hw, H, ey, p=.3, w=.24, t=.06):
    """One shingled slope facing +z, ridge along x at (y = ey+H, z = 0), eave at z = hw: courses of boards with cut joints."""
    a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); m = max(2, round(sl/p)); p = sl/m; nx = max(2, int(ln/w)); w = ln/nx
    kids = [box("under", [0, -.05, sl/2], R([ln-.02, .09, sl]), WD)]
    for i in range(m):
        z = sl-p*(i+.5)
        kids.append(grp(f"c{i}", [box("boards", [0, r4(t*.45), r4(z)], R([ln, t*.8, p*1.28]), T1 if i % 2 else T2, rotate=[r4(-math.degrees(math.atan2(t*.7, p))), 0, 0]),
                                  box("gap", [r4(w/4 if i % 2 else -w/4), r4(t), r4(z+p*.2)], R([.022, t*3.4, p]), G, mode="sub", repeat=lin(nx, 1, 1, w))]))
    return grp(n, kids, at=[0, r4(ey+H), 0], rotate=[r4(a), 0, 0])
def roof(n, ln, hw, H, ey, barge=True, cross=.4, p=.3, ridge=True):
    """Gabled roof, ridge along x. Returns (shingles, wood). cross: how far the barge boards run past the apex."""
    a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); top = ey+H
    sh = [grp(n+"_slopes", [slope("front", ln, hw, H, ey, p)], mirror="z")]
    wd = []
    if ridge: wd.append(box(n+"_ridge", [0, r4(top+.07), 0], R([ln+.06, .15, .18]), W, round=.2))
    if barge:
        brd = [box("board", [r4(ln/2+.02), .0, r4((sl-cross)/2)], R([.11, .2, sl+cross+.06]), W, round=.1),
               box("cap", [r4(ln/2+.02), .11, r4((sl-cross)/2)], R([.15, .06, sl+cross+.06]), WL, round=.2)]
        wd.append(grp(n+"_barge", [grp("tilt", brd, at=[0, r4(top), 0], rotate=[r4(a), 0, 0])], mirror="xz"))
    return sh, wd
def gable(n, hw, H, y0, x, c=W, t=.12, pitch=.22):
    """Triangular boarded gable in the plane x = +-x."""
    return grp(n, [turn("g", [grp("tri", [poly("t", [(-hw, 0), (hw, 0), (0, H)], t, c, soft=.01),
                                          box("boards", [0, H/2, 0], [.014, r4(H+.2), 1], G, mode="seam", blend=.022, repeat=lin(int(2*hw/pitch), 1, 1, pitch))])], 90, at=[r4(x), r4(y0), 0])], mirror="x")
def planks(n, lx, wz, y0, y1, c=W, pitch=.24, extra=()):
    """Body of upright boards: a block with grooves on all four faces."""
    h = y1-y0; yc = (y0+y1)/2
    return grp(n, [box("body", [0, r4(yc), 0], R([lx, h, wz]), c), box("vx", [0, r4(yc), 0], R([.014, h+.1, wz+.1]), G, mode="seam", blend=.022, repeat=lin(int(lx/pitch), 1, 1, pitch)),
                   box("vz", [0, r4(yc), 0], R([lx+.1, h+.1, .014]), G, mode="seam", blend=.022, repeat=lin(1, 1, int(wz/pitch), 0, 0, pitch)), *extra])
def logs(n, lx, wz, y0, y1, r=.13, over=.2, c=W):
    """Notched log walls: round logs, the ends crossing at the corners, side logs half a log higher."""
    m = max(2, round((y1-y0)/(1.75*r))); s = (y1-y0)/m
    def lg(nm, ax, at, ln, col, k, y):
        size = [r4(ln), 2*r, 2*r] if ax == "x" else [2*r, 2*r, r4(ln)]
        return box(nm, R([at[0], y, at[1]]), R(size), col, round=.85, repeat=lin(1, k, 1, 0, r4(s), 0))
    out = [box(n+"_core", [0, r4((y0+y1)/2), 0], R([lx-r, y1-y0, wz-r]), WD)]
    for sz in (-1, 1): out.append(lg(f"{n}_long{sz}", "x", (0, sz*(wz/2-r*.55)), lx+2*over, c, m, (y0+y1)/2))
    for sx in (-1, 1): out.append(lg(f"{n}_end{sx}", "z", (sx*(lx/2-r*.55), 0), wz+2*over, WL, m-1, (y0+y1)/2))
    return out
def stones(n, x0, x1, z, y0, rows, h, rng, depth=.2, w=(.28, .5), face="z", skip=()):
    """Courses of uneven rounded stones along a face. face "z": along x at depth z; "x": along z at x = z."""
    out = []
    for j in range(rows):
        u = x0; i = 0
        while u < x1-.02:
            l = rng.uniform(*w)
            if x1-u-l < w[0]*.7: l = x1-u
            c = rng.choice((ST, ST, ST_L, ST_D)); at = [u+l/2, y0+h*(j+.5)+rng.uniform(-.012, .012), z+rng.uniform(-.015, .015)]; size = [l*.97, h*rng.uniform(.9, 1.02), depth*rng.uniform(.85, 1.1)]
            u += l; i += 1
            if any(a < at[0] < b and at[1] < top for a, b, top in skip): continue
            rot = [rng.uniform(-4, 4), rng.uniform(-4, 4), rng.uniform(-4, 4)]
            if face == "x": at = [at[2], at[1], at[0]]; size = size[::-1]
            out.append(box(f"{n}{j}_{i}", R(at), R(size), c, round=.3, rotate=R(rot)))
    return out
def footing(n, lx, wz, h, rng, rows=1):
    """A ring of stones under walls lx by wz, its core filled."""
    s = [box(n+"_core", [0, r4(h*rows/2-.01), 0], R([lx-.1, h*rows-.02, wz-.1]), ST_D)]
    for k in (-1, 1):
        s += stones(f"{n}f{k}", -lx/2-.08, lx/2+.08, k*(wz/2-.02), 0, rows, h, rng) + stones(f"{n}s{k}", -wz/2+.08, wz/2-.08, k*(lx/2-.02), 0, rows, h, rng, face="x")
    return s
def door(w, h, y0, z, layers, parts, mats, tag="door", side=-1, x=0.0):
    """A boarded leaf facing +z with ledges, a brace and a ring pull, hinged on the `side` edge."""
    wood = [box("boards", [x, r4(y0+h/2), z], R([w, h, .08]), WD), box("joints", [x, r4(y0+h/2), z], R([.012, h+.1, .4]), G, mode="seam", blend=.016, repeat=lin(int(w/.2), 1, 1, w/int(w/.2))),
            box("ledge_lo", [x, r4(y0+h*.18), r4(z+.05)], R([w-.08, .09, .035]), WL), box("ledge_hi", [x, r4(y0+h*.82), r4(z+.05)], R([w-.08, .09, .035]), WL),
            beam("brace", [x-w/2+.08, y0+h*.21, z+.047], [x+w/2-.08, y0+h*.79, z+.047], .07, W)]
    ix = x-side*(w/2-.13)
    iron = [grp("ring", [cyl("o", [0, 0, 0], .075, .032, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .045, .3, IR, axis="z", mode="sub")], at=R([ix, y0+h*.5, z+.075])),
            ball("boss", R([ix, y0+h*.5+.07, z+.055]), .065, IR)]
    layers += [L(f"Wood_{tag}", wood, .75), L(f"Metal_{tag}", iron, .5, 1)]
    mats.update({f"Wood_{tag}": M("oak"), f"Metal_{tag}": M("iron")})
    parts[tag] = {"layers": [f"Wood_{tag}", f"Metal_{tag}"], "joint": "hinge", "pivot": R([x+side*w/2, y0, z]), "axis": [0, 1, 0]}
def case(n, w, h, y0, z, x=0.0, d=.2, c=WL):
    """Door posts and lintel round an opening w by h."""
    return grp(n, [box("jamb_l", R([x-w/2-.07, y0+h/2, z]), R([.15, h, d]), c, round=.08), box("jamb_r", R([x+w/2+.07, y0+h/2, z]), R([.15, h, d]), c, round=.08),
                   box("lintel", R([x, y0+h+.07, z]), R([w+.42, .17, d+.03]), c, round=.08)])


# ================================================================ Korean kitchen house
@design("korean/architecture/buildings/kitchen_house")
def kitchen_house():
    import sh03 as k3
    rng = random.Random(5)
    fy, wh, bz, bx = .34, 2.15, 1.25, 2.1; xs = (-2.0, -.67, .67, 2.0)
    d = k3.hanok_house(None)
    wood, plaster, stone, tile = d["Wood"], d["Plaster"], d["Stone"], d["Tile"]
    PL, W_, W_D, DK = k3.PL, k3.W, k3.W_D, k3.DARK
    dx, dado = -1.335, 1.0
    plaster.append(grp("walls", [box("body", [0, r4(fy+wh/2), 0], [4.14, wh, 2.42], PL), box("door", [dx, r4(fy+.9), 1.2], [1.04, 1.84, .34], PL, mode="sub")]))
    skip = ((dx-.64, dx+.64, 9),)
    for s, sk in ((1, skip), (-1, ())):
        stone += stones(f"fs{s}", -2.12, 2.12, s*(bz-.02), fy, 3, dado/3, rng, depth=.17, w=(.52, .74), skip=sk)
        stone += stones(f"ss{s}", -1.2, 1.2, s*(bx-.02), fy, 3, dado/3, rng, depth=.17, w=(.52, .74), face="x")
    # one rail all round on top of the stones, broken only by the door
    wood += [box("rail_b", [0, r4(fy+dado+.06), -bz], [4.2, .13, .2], W_), box("rail_f", [.665, r4(fy+dado+.06), bz], [2.87, .13, .2], W_), box("rail_fl", [-2.0, r4(fy+dado+.06), bz], [.3, .13, .2], W_),
             box("rail_s", [bx, r4(fy+dado+.06), 0], [.2, .125, 2.4], W_, mirror="x"), box("stud_b", [0, r4(fy+wh/2), -bz], [.13, wh, .15], W_, repeat=lin(2, 1, 1, 1.34)), box("stud_s", [bx, r4(fy+wh/2), -.02], [.15, wh, .13], W_, mirror="x")]
    for n, x in (("w1", 0.0), ("w2", 1.335)):
        y = fy+1.60
        wood.append(grp(n, [box("back", R([x, y, bz-.02]), [.70, .50, .06], DK), box("bar", R([x, y, bz+.03]), [.05, .52, .06], W_D, repeat=lin(4, 1, 1, .14)),
                            box("t", R([x, y+.29, bz+.03]), [.86, .09, .13], W_), box("b", R([x, y-.29, bz+.03]), [.86, .09, .13], W_),
                            box("j", R([x+.39, y, bz+.03]), [.08, .58, .12], W_), box("j2", R([x-.39, y, bz+.03]), [.08, .58, .12], W_)]))
    wood.append(grp("case", [box("jamb", [.54, r4(fy+.93), bz], [.12, 1.86, .24], W_), box("jamb2", [-.54, r4(fy+.93), bz], [.12, 1.86, .24], W_), box("lintel", [0, r4(fy+1.91), bz], [1.2, .14, .25], W_),
                             box("dark", [0, r4(fy+.92), r4(bz-.2)], [.98, 1.84, .05], DK)], at=[dx, 0, 0]))
    stone.append(box("step", [dx, .12, r4(bz+.62)], [1.2, .24, .36], ST_D, round=.15))
    layers, parts, mats = [], {}, {}
    k3.leaf("door", dx, fy+.02, bz+.04, .94, 1.82, -1, layers, parts, mats)
    cx, cz = 2.5, .2
    stone += [grp("chimney", [box("foot", [cx, .6, cz], [.9, 1.2, .95], ST, cone=.14), box("shaft", [cx, 2.55, cz], [.6, 3.1, .64], ST),
                              box("bore", [cx, 4.2, cz], [.28, .7, .28], DK, mode="sub"), *k3.joints("chj", .6, .64, 1.2, 4.1, .2, .3, c=ST_D, e=.035, cx=cx, cz=cz, pad=.14), *k3.joints("chf", .86, .9, 0, 1.2, .24, .34, c=ST_D, e=.035, cx=cx, cz=cz, pad=.1)]),
              box("lip", [cx, 4.14, cz], [.76, .12, .8], ST_L, round=.1),
              grp("vent", [box("o", [cx, 4.32, cz], [.52, .26, .54], ST_D), box("a", [cx, 4.32, cz], [.24, .2, 1], DK, mode="sub"), box("b", [cx, 4.32, cz], [1, .2, .24], DK, mode="sub")])]
    tile += [box("chim_cap", [cx, 4.52, cz], [.82, .14, .84], k3.T, cone=.35, round=.08), box("chim_knob", [cx, 4.66, cz], [.30, .14, .30], k3.T_L, round=.3)]
    ls = [L(n, d[n], .92 if n in ("Plaster", "Stone") else .75) for n in ("Stone", "Wood", "Plaster", "Tile")]+layers
    mm = {l["name"]: mats.get(l["name"]) or k3.BM[l["name"]] for l in ls}
    return ("Mass: a timber-framed house under a sweeping tiled gable roof: white plaster above one rail, an even wall of uneven fieldstones below it, on a stone platform. A tapered coursed-stone chimney stands against the gable. "
            "Added: a plank door in its own layers, two barred windows. Smoke socket on the chimney.",
            tags("house", ["kitchen house", "hanok kitchen", "cookhouse", "korean house", "cottage with chimney"], "ground", mm, setting=["home", "town", "farm"], parts=parts,
                 sockets={"smoke": {"for": "smoke", "at": [cx, 4.45, cz], "size": .25}}), ls)


# ================================================================ PART 1
@design("norse/architecture/fences/railing_interlace")
def railing_interlace():
    X = .93
    def post(n, x): return [box(n, [x, .6, 0], [.19, 1.2, .19], W, bevel=.1), box(n+"_cap", [x, 1.215, 0], [.16, .07, .16], WL, bevel=.3),
                            box(n+"_split", [x+.03, .6, .1], [.012, .7, .04], G, mode="sub")]
    wood = [grp("posts", post("l", -X)+post("r", X)), box("top", [0, 1.04, 0], [2*X, .11, .13], WL, bevel=.15), box("under_top", [0, .97, 0], [2*X, .06, .09], WD), box("bottom", [0, .2, 0], [2*X, .12, .12], W, bevel=.1)]
    for i, x in enumerate((-.585, -.195, .195, .585)):
        for k, ph in enumerate((0, math.pi)):
            pts = [(r4(x+.072*math.sin(u+ph)), r4(.28+.64*u/(3*math.pi)), r4(.024*math.cos(u+ph)*math.cos(u)), .026) for u in np.linspace(0, 3*math.pi, 25)]
            wood.append({"name": f"strand{i}_{k}", "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": WL if k else W, "blend": 0})
        wood += [box(f"foot{i}", [x, .285, 0], [.21, .08, .075], W), box(f"head{i}", [x, .915, 0], [.21, .08, .075], W)]
    return ("Mass: two square posts with bevelled caps, a top and a foot rail, four pierced uprights each a two-strand plait of flat ribbons between small blocks. Repeats along x.",
            tags("railing", ["viking railing", "balustrade", "carved fence", "banister", "wooden rail"], "ground", {"Wood": M("oak", finish=["carved"])}, setting=NS), [L("Wood", wood, .75)])
NS = ["home", "town"]


@design("norse/architecture/floors/platform_low")
def platform_low():
    wood = []
    for x in (-.72, .72):
        for z in (-.5, .5):
            wood.append(grp(f"leg{int(x*10)}_{int(z*10)}", [cyl("log", [x, .31, z], .105, .62, W, round=.08), box("crack", [x+.02, .25, z+.1], [.012, .35, .05], G, mode="sub")]))
    wood += [box("girt", [0, .50, s*.5], [1.62, .13, .11], WD, bevel=.1) for s in (-1, 1)]
    wood += [box(f"joist{i}", [x, .67, 0], [.13, .14, 1.32], W, bevel=.12) for i, x in enumerate((-.72, 0, .72))]
    rng = random.Random(3)
    for i in range(5):
        z = -.48+.24*i
        wood.append(box(f"plank{i}", R([rng.uniform(-.02, .02), .775, z]), R([1.82+rng.uniform(-.03, .03), .08, .218]), (WL, W, WL, W, WL)[i], bevel=.12, rotate=R([0, rng.uniform(-.5, .5), 0])))
    return ("Mass: five thick planks on three joists whose ends stick out, carried by two girts between four round legs.",
            tags("platform", ["plank platform", "wooden deck", "low stage", "dais", "staging"], "ground", {"Wood": M("oak")}, setting=["town", "farm", "harbour"]), [L("Wood", wood, .8)])


@design("norse/architecture/roofs/gutter_log")
def gutter_log():
    Rr, Ri = .23, .165
    body = grp("trough", [cyl("log", [0, Rr, 0], Rr, 1.6, W, axis="x", round=.04), cyl("bore", [0, Rr+.02, 0], Ri, 1.8, WD, axis="x", mode="sub"),
                          box("open", [0, r4(Rr+.27), 0], [2, .5, 1], WL, mode="sub"), box("low", [.05, r4(Rr+.04), 0], [1.0, .16, 1], WL, mode="sub", round=.2),
                          box("split", [-.3, .012, .0], [.7, .09, .012], G, mode="sub")])
    wood = [body]
    for s in (-1, 1):
        def on(x, th, o=.004): return (r4(x), r4(Rr-(Rr+o)*math.sin(th)), r4(s*(Rr+o)*math.cos(th)), .017)
        for ph in (0, math.pi):
            pts = [on(x, math.radians(27)+math.radians(13)*math.sin(x*26+ph), .006 if (math.cos(x*26+ph) > 0) == (ph == 0) else -.004) for x in np.linspace(-.68, .68, 41)]
            wood.append({"name": f"knot{s}{int(ph)}", "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": WL, "blend": 0})
        for i, th in enumerate((8, 47)):
            wood.append({"name": f"edge{s}{i}", "points": [on(x, math.radians(th), -.004) for x in (-.74, 0, .74)], "curvature": 0, "color": WL, "blend": 0})
    return ("Mass: half a log hollowed into a U trough; the middle of both walls is cut lower so the ends stand up as lips. Carving: a two-strand twist between two beads along each side.",
            tags("gutter", ["log gutter", "wooden trough", "water channel", "eaves trough", "chute"], "surface", {"Wood": M("oak", finish=["carved"])}, setting=["home", "town", "farm"],
                 sockets={"water": {"for": "water", "at": [.8, r4(Rr-Ri+.04), 0], "dir": [1, 0, 0], "size": .2}}), [L("Wood", wood, .75)])


@design("norse/architecture/buildings/belfry_wood")
def belfry_wood():
    rng = random.Random(8); B = 1.25
    stone = [box("core", [0, .42, 0], [2*B-.2, .84, 2*B-.2], ST_D)]
    for k in (-1, 1):
        stone += stones(f"f{k}", -B, B, k*(B-.1), 0, 3, .28, rng, depth=.24) + stones(f"s{k}", -B+.2, B-.2, k*(B-.1), 0, 3, .28, rng, depth=.24, face="x")
    stone.append(box("cap", [0, .88, 0], [2*B+.06, .12, 2*B+.06], ST_L, round=.15))
    y0, y1 = .9, 4.75; a, b = .95, .58
    P = lambda y: a+(b-a)*(y-y0)/(y1-y0)
    wood = []
    for sx in (-1, 1):
        for sz in (-1, 1): wood.append(beam(f"post{sx}{sz}", (sx*a, y0, sz*a), (sx*b, y1+.3, sz*b*1.0), .2, W))
    for y in (1.02, 2.75, 4.45):
        p = P(y)
        for s in (-1, 1):
            wood += [box(f"girt{int(y*10)}{s}", [0, y, r4(s*p)], [r4(2*p+.28), .15, .14], WL), box(f"girs{int(y*10)}{s}", [r4(s*p), y-.02, 0], [.14, .15, r4(2*p+.28)], WD)]
    for i, (lo, hi) in enumerate(((1.02, 2.75), (2.75, 4.45))):
        p, q = P(lo), P(hi)
        for s in (-1, 1):
            for t in (-1, 1):
                wood += [beam(f"bf{i}{s}{t}", (t*p, lo, s*p), (-t*q, hi, s*q), .11, W if t > 0 else WD), beam(f"bs{i}{s}{t}", (s*p, lo, t*p), (s*q, hi, -t*q), .11, W if t > 0 else WD)]
    wood += [box("bell_beam", [0, 4.6, 0], [.18, .2, r4(2*b+.3)], WD)]
    sh, rw = roof("roof", 1.9, 1.15, 1.15, 4.65, cross=.35, p=.28)
    wood += rw+[gable("gab", .72, .72, 4.62, .7), box("plate", [0, 4.66, r4(b+.02)], [1.8, .13, .14], WL, mirror="z")]
    return ("Mass: an open tower of four leaning posts with two tiers of crossed braces on a square foot of uneven fieldstones, under a steep shingled gable roof with crossed barge ends. A bare beam for the bell.",
            tags("belfry", ["bell tower", "wooden bell tower", "campanile", "bell frame", "church tower"], "ground", {"Wood": M("oak"), "Stone": STONE(), "Shingle": SHN()}, setting=["church", "town"]),
            [L("Stone", stone, .9), L("Wood", turn_l(wood), .75), L("Shingle", turn_l(sh), .85)])
def turn_l(shapes): return [turn("turned", shapes)]


@design("norse/architecture/buildings/arcade_covered")
def arcade_covered():
    X, Z = 2.8, 1.05; n = 4; bay = 2*X/n; top = 2.55
    stone = [box("base", [0, .09, 0], [2*X+.6, .18, 2*Z+.55], ST), box("joint", [.1, .09, 0], [.018, .4, 4], ST_D, mode="seam", blend=.025, repeat=lin(9, 1, 1, .68)), box("joint_z", [0, .09, .2], [8, .4, .018], ST_D, mode="seam", blend=.025),
             box("pads", [0, .22, Z], [.34, .1, .34], ST_L, round=.15, mirror="z", repeat=lin(n+1, 1, 1, bay))]
    prof = [[.135, 0], [.14, .12], [.095, .17], [.11, .24], [.105, .62], [.14, .66], [.14, .76], [.10, .80], [.095, 1.38], [.13, 1.42], [.10, 1.50], [.16, 1.70], [.17, 1.78]]
    wood = [grp("posts", [lathe("post", [0, 0, 0], prof, W)], at=[0, .25, Z], mirror="z", repeat=lin(n+1, 1, 1, bay)),
            box("block", [0, 2.29, Z], [.3, .52, .24], WD, mirror="z", repeat=lin(n+1, 1, 1, bay))]
    sp = 1.75; r = bay/2-.12
    wood.append(grp("arches", [box("board", [0, r4((sp+top)/2), Z], [r4(2*X), r4(top-sp), .15], W),
                               cyl("open", [0, sp, Z], r4(r), .5, G, axis="z", mode="sub", repeat=lin(n, 1, 1, bay))], mirror="z"))
    wood.append(grp("rims", [grp("rim", [cyl("o", [0, sp, Z], r4(r+.09), .19, WL, axis="z"), cyl("i", [0, sp, Z], r4(r), .5, WL, axis="z", mode="sub"), box("half", [0, sp-1, Z], [3, 2, 1], WL, mode="sub")], repeat=lin(n, 1, 1, bay))], mirror="z"))
    wood += [box("plate", [0, top+.05, Z], [2*X+.4, .17, .2], WL, mirror="z"), box("tie", [0, top+.02, 0], [.16, .17, r4(2*Z+.3)], WD, repeat=lin(n+1, 1, 1, bay))]
    sh, rw = roof("roof", 2*X+.7, 1.55, 1.35, 2.5, cross=.25)
    wood += rw+[gable("gab", 1.1, .92, 2.6, X+.02)]
    return ("Mass: a long open walk on a stone floor: two rows of five turned and ringed posts joined by round arches, tie beams across, a steep shingled gable roof. Repeats by bay.",
            tags("arcade", ["covered walkway", "colonnade", "gallery", "cloister walk", "loggia"], "ground", {"Wood": OAK(), "Stone": STONE(), "Shingle": SHN()}, setting=["church", "town", "temple"]),
            [L("Stone", stone, .9), L("Wood", wood, .75), L("Shingle", sh, .85)])


def beast(n, s=1.0):
    """A flat carved beast head with open jaws, in the x-y plane, neck foot at 0, looking +x and up."""
    P = lambda pts: [(x*s, y*s) for x, y in pts]
    return [grp(n, [poly("neck", P([(-.10, 0), (.10, -.02), (.24, .36), (.06, .42)]), .12*s, W, soft=.02),
                    poly("skull", P([(.04, .34), (.26, .30), (.46, .46), (.34, .62), (.10, .58)]), .13*s, W, soft=.03),
                    poly("snout", P([(.30, .48), (.62, .55), (.66, .66), (.34, .63)]), .11*s, W, soft=.015),
                    poly("jaw", P([(.22, .28), (.52, .30), (.60, .40), (.38, .42)]), .11*s, W, soft=.015),
                    poly("crest", P([(.12, .55), (.24, .58), (.08, .80), (-.04, .76)]), .09*s, WL, soft=.01),
                    poly("crest2", P([(.04, .40), (.12, .50), (-.14, .62), (-.18, .54)]), .09*s, WL, soft=.01),
                    cyl("eye", R([.27*s, .50*s, 0]), r4(.04*s), 1, G, axis="z", mode="sub")])]


@design("norse/architecture/buildings/house_gable_cross")
def house_gable_cross():
    rng = random.Random(11); LX, WZ = 4.0, 3.4; y0, y1 = .3, 2.2; hw, H, ey = 2.3, 2.35, 1.75
    stone = footing("foot", LX+.15, WZ+.15, .3, rng)
    dw, dh = .9, 1.7
    wood = [planks("walls", LX, WZ, y0, y1, extra=[box("doorway", [LX/2, y0+dh/2, 0], [.3, dh, dw], G, mode="sub")])]
    wood += [box("sill_x", [0, y0+.08, WZ/2], [LX+.16, .17, .16], WD, mirror="z"), box("sill_z", [LX/2, y0+.075, 0], [.16, .165, WZ+.1], WD, mirror="x"),
             box("corner", [LX/2, (y0+y1)/2, WZ/2], [.2, y1-y0, .2], WL, mirror="xz"), box("mid_x", [0, 1.3, WZ/2+.02], [LX, .12, .1], WL, mirror="z")]
    for x in (-.65, .65): wood.append(box(f"stud{int(x*9)}", [x, (y0+y1)/2, WZ/2+.02], [.13, y1-y0, .12], WL, mirror="z"))
    for z in (-1, 1):
        for x in (-1, 1): wood.append(beam(f"br{x}{z}", (x*1.92, .42, z*(WZ/2+.03)), (x*.72, 1.26, z*(WZ/2+.03)), .1, WL))
    for e in (-1, 1):
        x = e*(LX/2+.03)
        wood += [box(f"gbeam{e}", [x, 2.0, 0], [.13, .16, WZ], WL), box(f"gstud{e}", [x, 1.15, .7], [.12, 1.7, .13], WL), box(f"gstud2{e}", [x, 1.15, -.7], [.12, 1.7, .13], WL),
                 beam(f"gbr{e}a", (x, .42, 1.6), (x, 1.9, .76), .1, WL), beam(f"gbr{e}b", (x, .42, -1.6), (x, 1.9, -.76), .1, WL)]
    wood += [gable("gab", 1.72, 1.74, 2.05, LX/2-.04), box("collar", [LX/2+.06, 2.85, 0], [.1, .12, 1.7], WL, mirror="x"), box("king", [LX/2+.07, 2.9, 0], [.09, 1.7, .12], WL, mirror="x")]
    sh, rw = roof("roof", LX+.55, hw, H, ey, cross=.12)
    wood += rw
    top = ey+H
    heads = grp("heads", [grp("both", [turn("yz", [grp("h", beast("beast", 1.3), at=[-.02, 0, 0])], -90)], at=[LX/2+.29, top-.12, 0])], mirror="x")
    # each head stands on the far end of its barge board and looks away from the ridge
    pair = []
    for k, e in enumerate((-1, 1)):
        x = .05*e
        pair += [beam(f"neck{k}", (x, -.3, -.32*e), (x, .34, .34*e), .14, W),
                 turn(f"h{k}", [grp("h", beast(f"beast{k}", 1.05))], -90*e, at=[x, .26, .30*e])]
    wood.append(grp("heads", [grp("pair", pair, at=[LX/2+.29, top, 0])], mirror="x"))
    layers, parts, mats = [], {}, {}
    wall_turn = [turn("turned", wood)]
    wall_turn += [case("case", dw, dh, y0, LX/2+.04)]
    door(dw-.02, dh-.03, y0+.02, LX/2-.06, layers, parts, mats)
    stone.append(box("step", [LX/2+.35, .1, 0], [.5, .2, 1.2], ST_D, round=.15))
    return ("Mass: a framed plank house under a tall steep shingled roof; on each gable the barge boards end in two carved beast heads that cross at the ridge. Added: braced frame, stone footing, a ledged door in its own layers.",
            tags("house", ["viking house", "norse house", "longhouse gable", "dragon house", "wooden house"], "ground", {"Stone": STONE(), "Wood": OAK(), "Shingle": SHN(), **mats}, style=["dragon"], setting=NS, parts=parts),
            [L("Stone", turn_l(stone), .9), L("Wood", wall_turn, .75), L("Shingle", turn_l(sh), .85)]+layers)


@design("norse/architecture/buildings/hall_trelleborg")
def hall_trelleborg():
    LX, WZ, BOW = 3.7, 1.95, .42; Rw = (LX**2+BOW**2)/(2*BOW); zw = lambda x, z=WZ: z-Rw+math.sqrt(Rw*Rw-x*x)
    YR, EZ, EY = 4.35, 2.3, 1.85; A = math.degrees(math.atan2(YR-EY, EZ)); ca, sa = math.cos(math.radians(A)), math.sin(math.radians(A))
    RX, DR = 3.95, .7; Rr = (RX**2+DR**2)/(2*DR)
    yr = lambda x, z, off=0: YR+(math.sqrt((Rr+off)**2-x*x)-Rr)/ca-z*sa/ca
    sl = math.hypot(EZ, YR-EY)+.3
    def slab(n, off, c, **k): return cyl(n, [0, r4(off-Rr), r4(sl/2)], r4(Rr), 16, c, axis="z", **k)
    def frame(n, kids): return grp(n, kids, at=[0, YR, 0], rotate=[r4(A), 0, 0])
    plan = lambda n, z, c, **k: cyl(n, [0, 2, r4(z-Rw)], r4(Rw), 14, c, **k)
    m = 9; p = (math.hypot(EZ, YR-EY))/m
    skin = [frame("sk", [slab("top", .0, T1)]), ]
    shell = grp("skin", [box("block", [0, 2.9, 1.4], [2*RX, 3.6, 2.8], T1), frame("t", [slab("top", 0, T1)]) | {"mode": "intersect"} if False else frame("top_clip", [slab("top", 0, T1)])], mirror="z")
    roofk = [box("block", [0, 3.0, 1.4], [2*RX, 3.8, 2.8], T1),
             grp("top", [slab("s", 0, T1)], at=[0, YR, 0], rotate=[r4(A), 0, 0], mode="intersect"),
             grp("bottom", [slab("s", -.2, WD)], at=[0, YR, 0], rotate=[r4(A), 0, 0], mode="sub"),
             plan("eave", EZ+.05, T1, mode="intersect")]
    seams = [box("course", [0, r4(-.3), r4(p*(i+1))], [10, 1.1, .03], G) for i in range(m-1)]
    roofk.append(grp("courses", seams, at=[0, YR, 0], rotate=[r4(A), 0, 0], mode="seam", blend=.05))
    nx = int(2*RX/.3)
    joints_ = [box(f"head{i}", [r4(.075 if i % 2 else -.075), -.3, r4(p*(i+.5))], [.022, 1.1, r4(p)], G, repeat=lin(nx, 1, 1, .3)) for i in range(m)]
    roofk.append(grp("heads", joints_, at=[0, YR, 0], rotate=[r4(A), 0, 0], mode="seam", blend=.04))
    sh = [grp("roof", roofk, mirror="z")]
    half = lambda n, y0, y1, z, lx, c, extra=(): grp(n, [box("block", [0, r4((y0+y1)/2), 1.5], R([2*lx, y1-y0, 3.0]), c), plan("bow", z, c, mode="intersect"), *extra], mirror="z")
    under = grp("under", [slab("s", -.14, W)], at=[0, YR, 0], rotate=[r4(A), 0, 0], mode="intersect")
    wood = [grp("house", [half("walls", .25, 4.6, WZ, LX, W, [under]), box("staves", [0, 1.5, 0], [.016, 9, 20], G, mode="seam", blend=.028, repeat=lin(int(2*LX/.27), 1, 1, .27)),
                          box("gstaves", [0, 1.5, 0], [20, 9, .016], G, mode="seam", blend=.028, repeat=lin(1, 1, int(2*WZ/.27), 0, 0, .27))]),
            half("sill", .25, .45, WZ+.07, LX+.07, WD)]
    # raking posts from the ground to under the eave
    for i, x in enumerate((.55, 1.65, 2.75, 3.55)):
        z = zw(x); ze = z+.62; wood.append(grp(f"rake{i}", [beam("post", (x, .0, ze), (x, yr(x, z, -.2)-.02, z+.02), .17, WL)], mirror="xz"))
    # gable ends: barge boards that cross, curved ridge board, door posts
    top = yr(RX, 0)
    cross = .42; brd = [box("board", [0, -.08, r4((sl-.3-cross)/2)], [.13, .24, r4(sl-.3+cross)], WL, round=.15)]
    wood.append(grp("barge", [grp("tilt", brd, at=[r4(RX-.02), r4(top), 0], rotate=[r4(A), 0, 0])], mirror="xz"))
    ridge = [(x, yr(x, 0)+.03, 0, .1) for x in np.linspace(-RX+.05, RX-.05, 11)]
    wood.append({"name": "ridge", "points": [R(q) for q in ridge], "curvature": 1, "spline_behavior": "smooth", "color": WL, "blend": 0})
    dw, dh, y0 = .95, 1.8, .25
    wood += [box("gable_beam", [LX+.02, 2.2, 0], [.14, .16, r4(2*zw(LX)-.02)], WL, mirror="x"), grp("doorway", [box("d", [LX, y0+dh/2, 0], [.3, dh, dw], G)], mode="sub"),
             beam("gb1", (LX+.03, .45, zw(LX)-.2), (LX+.03, 2.15, .75), .11, WL), beam("gb2", (LX+.03, .45, -zw(LX)+.2), (LX+.03, 2.15, -.75), .11, WL), case("case", dw, dh, y0, 0) | {"rotate": [0, 90, 0], "at": [LX+.02, 0, 0]}]
    rng = random.Random(6)
    stone = [half("footing", 0, .26, WZ+.12, LX+.12, ST, [box("j", [.13, .13, 0], [.022, .4, 20], ST_D, mode="seam", blend=.03, repeat=lin(13, 1, 1, .58))])]
    layers, parts, mats = [], {}, {}
    door(dw-.02, dh-.03, y0+.01, LX-.06, layers, parts, mats)
    for l in layers: l["shapes"] = [turn("end", l["shapes"], 90)]
    pv = parts["door"]["pivot"]; parts["door"]["pivot"] = [pv[2], pv[1], -pv[0]]
    return ("Mass: a bow-sided hall: walls of upright staves that swell outward, a shingled roof whose ridge arches like an upturned keel. Outside, raking posts brace the walls; barge boards cross at both gables. A ledged door in one gable.",
            tags("hall", ["viking hall", "trelleborg house", "longhouse", "feast hall", "norse hall"], "ground", {"Stone": STONE(), "Wood": OAK(), "Shingle": SHN(), **mats}, setting=["castle", "town", "home"], parts=parts),
            [L("Stone", stone, .9), L("Wood", wood, .75), L("Shingle", sh, .85)]+layers)


@design("norse/architecture/buildings/storehouse_stilts")
def storehouse_stilts():
    LX, WZ = 2.7, 2.6; y0, y1 = 1.05, 2.95; hw, H, ey = 1.9, 1.35, 2.75
    rng = random.Random(9)
    wood, stone = [], []
    for x in (-1.15, 1.15):
        for z in (-1.1, 1.1):
            wood.append(grp(f"stilt{int(x)}{int(z*9)}", [cyl("post", [x, .46, z], .17, .76, W, round=.1), cyl("collar", [x, .82, z], .23, .12, WD, round=.2)]))
            stone.append(box(f"pad{int(x)}{int(z*9)}", [x, .09, z], [.48, .2, .48], rng.choice((ST, ST_D, ST_L)), round=.3, rotate=R([0, rng.uniform(-15, 15), 0])))
    wood += [box("sleeper", [0, .95, s*1.1], [LX+.45, .2, .2], WD) for s in (-1, 1)]
    wood += [box("floor", [0, 1.07, 0], [LX+.3, .09, WZ+.25], WL)]
    walls = logs("log", LX, WZ, y0+.04, y1, r=.125, over=.17)
    dw, dh = .82, 1.45
    wood.append(grp("walls", walls+[box("doorway", [LX/2, y0+.07+dh/2, 0], [.55, dh, dw], G, mode="sub"), box("win", [LX/2, 2.0, .85], [.5, .3, .28], G, mode="sub")]))
    wood += [gable("gab", 1.3, .95, y1-.05, LX/2-.1, c=W, t=.14, pitch=30)]
    wood.append(grp("gable_logs", [cyl("log", [LX/2-.07, y1+.08, 0], .11, 2.2, W, axis="z"), cyl("log2", [LX/2-.07, y1+.29, 0], .11, 1.6, W, axis="z"), cyl("log3", [LX/2-.07, y1+.50, 0], .11, 1.0, W, axis="z"), cyl("log4", [LX/2-.07, y1+.70, 0], .1, .5, W, axis="z")], mirror="x"))
    wood.append(grp("winframe", [box("o", [LX/2-.01, 2.0, .85], [.1, .44, .42], WL), box("i", [LX/2, 2.0, .85], [.5, .28, .26], G, mode="sub")]))
    sh, rw = roof("roof", LX+.75, hw, H, ey, cross=.38, p=.27)
    wood += rw
    # stair at the front gable
    x0, x1, top = LX/2+.14, LX/2+1.35, y0+.08
    wood.append(grp("stair", [beam("string", (x1, .03, .5), (x0, top, .5), .13, W, mirror="z"),
                              *[box(f"tread{i}", [r4(x1+(x0-x1)*(i+.6)/6), r4(.03+(top-.03)*(i+.6)/6), 0], [.26, .07, 1.12], WL, round=.1) for i in range(6)]]))
    layers, parts, mats = [], {}, {}
    wall = [turn("turned", wood), case("case", dw, dh, y0+.08, LX/2+.04, d=.16)]
    door(dw-.02, dh-.04, y0+.09, LX/2-.06, layers, parts, mats)
    return ("Mass: a small log house lifted on four stout posts with collars, stones under them, a board stair up to the gable door, a shingled roof with crossed barge ends. Added: a little window, a ledged door in its own layers.",
            tags("storehouse", ["stabbur", "storehouse on stilts", "raised granary", "viking storehouse", "food store"], "ground", {"Wood": OAK(), "Stone": STONE(), "Shingle": SHN(), **mats}, setting=["farm", "town", "home"], parts=parts),
            [L("Wood", wall, .75), L("Stone", turn_l(stone), .9), L("Shingle", turn_l(sh), .85)]+layers)


@design("norse/architecture/buildings/loft_balcony")
def loft_balcony():
    LX = 4.6; zb, zf = -1.75, .45; WZ = zf-zb; zc = (zf+zb)/2; fy = 2.35
    rng = random.Random(2)
    stone = [grp("foot", footing("foot", LX+.15, WZ+.15, .32, rng), at=[0, 0, zc])]
    stone += [box(f"pad{i}", [x, .1, 1.55], [.42, .22, .42], rng.choice((ST, ST_L)), round=.3, rotate=R([0, rng.uniform(-12, 12), 0])) for i, x in enumerate((-2.2, -.73, .73, 2.2))]
    walls = logs("log", LX, WZ, .3, 4.15, r=.135, over=.18)
    body = grp("body", walls+[box("low_door", [-.9, 1.15, WZ/2], [.9, 1.75, .5], G, mode="sub"), box("up_door", [.55, fy+.82, WZ/2], [.85, 1.5, .5], G, mode="sub"), box("win", [LX/2, 3.0, .1], [.6, .42, .36], G, mode="sub")], at=[0, 0, zc])
    wood = [body]
    for x, y, w, h in ((-.9, .3, .9, 1.75), (.55, fy+.08, .85, 1.45)):
        wood.append(case(f"case{int(y)}", w, h, y, zf+.03, x=x, d=.16))
    wood.append(grp("winframe", [box("o", [LX/2, 3.0, zc+.1], [.12, .56, .52], WL), box("i", [LX/2, 3.0, zc+.1], [.6, .38, .34], G, mode="sub")]))
    wood += [box("gal_floor", [0, fy, 1.05], [LX+.35, .1, 1.3], WL), box("gal_joint", [0, fy+.06, 1.05], [.014, .05, 1.3], G, mode="sub", repeat=lin(18, 1, 1, .27)),
             box("gal_beam", [0, fy-.13, 1.6], [LX+.35, .2, .18], W), box("joist", [0, fy-.12, 1.1], [.16, .16, 1.4], WD, repeat=lin(4, 1, 1, 1.47))]
    for i, x in enumerate((-2.2, -.73, .73, 2.2)):
        wood.append(grp(f"pillar{i}", [box("low", [x, 1.2, 1.55], [.2, 2.05, .2], W, bevel=.12), box("up", [x, fy+.95, 1.6], [.17, 1.9, .17], W, bevel=.12),
                                       box("capl", [x, 2.02, 1.55], [.28, .14, .26], WD), beam("k1", (x, 3.7, 1.6), (x-.4, 4.1, 1.6), .1, WD), beam("k2", (x, 3.7, 1.6), (x+.4, 4.1, 1.6), .1, WD),
                                       beam("k3", (x, 1.6, 1.55), (x-.35, 2.0, 1.55), .1, WD), beam("k4", (x, 1.6, 1.55), (x+.35, 2.0, 1.55), .1, WD)]))
    wood += [box("rail", [0, fy+.95, 1.66], [LX+.15, .11, .14], WL, round=.2), box("rail_low", [0, fy+.18, 1.66], [LX+.1, .09, .1], W),
             box("baluster", [0, fy+.55, 1.66], [.085, .78, .07], WL, round=.3, repeat=lin(27, 1, 1, .167)),
             box("side_rail", [LX/2+.08, fy+.95, 1.05], [.14, .105, 1.3], WL, mirror="x"), box("side_low", [LX/2+.08, fy+.18, 1.05], [.1, .085, 1.3], W, mirror="x"),
             box("side_bal", [LX/2+.08, fy+.55, 1.1], [.07, .78, .085], WL, round=.3, mirror="x", repeat=lin(1, 1, 6, 0, 0, .19)),
             box("plate", [0, 4.18, 1.6], [LX+.35, .17, .2], W), box("end_plate", [LX/2, 4.17, .2], [.2, .165, 3.0], W, mirror="x")]
    hw, H, ey = 2.25, 1.65, 3.95; rz = -.05
    sh, rw = roof("roof", LX+.75, hw, H, ey, cross=.35)
    wood += [grp("roofwood", rw+[gable("gab", 1.75, 1.3, 4.2, LX/2-.05)], at=[0, 0, rz])]
    sh = [grp("roofsh", sh, at=[0, 0, rz])]
    layers, parts, mats = [], {}, {}
    door(.88, 1.72, .31, zf-.06, layers, parts, mats, "door", x=-.9)
    door(.83, 1.43, fy+.09, zf-.06, layers, parts, mats, "door_loft", x=.55)
    return ("Mass: a two-floor log loft house: the upper floor carries an open gallery with a turned-baluster rail on posts that leave the ground floor open below; a shingled roof with crossed barge ends covers both. Two doors in their own layers.",
            tags("house", ["loft house", "viking loft", "house with balcony", "gallery house", "two storey house"], "ground", {"Wood": OAK(), "Stone": STONE(), "Shingle": SHN(), **mats}, setting=NS, parts=parts),
            [L("Wood", wood, .75), L("Stone", stone, .9), L("Shingle", sh, .85)]+layers)


# ================================================================ PART 2
TU, TU_L, TU_D = "#6a7a40", "#7f8d4a", "#54632f"
EA, EA_D, EA_L = "#6e5038", "#523a28", "#856448"
def TURF(): return M("turf", hollow=True)
def boulders(n, pts, rng):
    """Round field stones: (x, y, z, w, h, d)."""
    return [box(f"{n}{i}", R([x, y, z]), R([w, h, d]), rng.choice((ST, ST, ST_L, ST_D)), round=.75, rotate=R([rng.uniform(-9, 9), rng.uniform(-14, 14), rng.uniform(-9, 9)])) for i, (x, y, z, w, h, d) in enumerate(pts)]
def tufts(n, nx, nz, sx, sz, at, rng=None):
    """Grass: two staggered grids of small leaning blades over a face at y = at[1]."""
    out = []
    for k, (ox, oz, rz, c) in enumerate(((0, 0, 14, TU_L), (sx*.5, sz*.45, -17, TU))):
        out.append(box(f"{n}{k}", R([at[0]+ox-sx*.25, at[1], at[2]+oz-sz*.22]), [.1, .2, .07], c, cone=.85, repeat=lin(nx, 1, nz, r4(sx), 0, r4(sz))))
    return out
def blades(n, m, x0, x1, z0, z1, y, rng):
    """m grass blades leaning every way, scattered on a face at height y."""
    cols = max(1, round(math.sqrt(m*(x1-x0)/max(z1-z0, .1)))); rows = max(1, math.ceil(m/cols)); out = []
    for i in range(cols):
        for j in range(rows):
            at = [x0+(x1-x0)*(i+.5+rng.uniform(-.35, .35))/cols, y+rng.uniform(-.03, .02), z0+(z1-z0)*(j+.5+rng.uniform(-.35, .35))/rows]
            out.append(box(f"{n}{i}_{j}", R(at), R([.11, rng.uniform(.17, .28), .08]), rng.choice((TU_L, TU_L, TU)), cone=.6, rotate=R([rng.uniform(-24, 24), rng.uniform(0, 90), rng.uniform(-24, 24)])))
    return out
def plank_slope(n, ln, hw, H, ey, w=.26):
    """A roof slope of long boards running down it, in two overlapping lengths."""
    a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); nx = int(ln/w); w = ln/nx
    kids = [box("under", [0, -.05, r4(sl/2)], R([ln-.04, .08, sl-.04]), WD)]
    for i, (z, l, y) in enumerate(((sl*.71, sl*.58, .02), (sl*.23, sl*.48, .065))):
        kids += [box(f"b{i}a", [0, r4(y), r4(z)], R([w*.9, .055, l]), T1, round=.15, repeat=lin((nx+1)//2, 1, 1, r4(2*w))),
                 box(f"b{i}b", [r4(w if nx % 2 == 0 else 0), r4(y-.008), r4(z+.03)], R([w*.9, .055, l]), T2, round=.15, repeat=lin(nx//2, 1, 1, r4(2*w)))]
    return grp(n, kids, at=[0, r4(ey+H), 0], rotate=[r4(a), 0, 0])
def plank_roof(n, ln, hw, H, ey, cross=.3):
    sh = [grp(n+"_slopes", [plank_slope("front", ln, hw, H, ey)], mirror="z")]
    _, wd = roof(n, ln, hw, H, ey, cross=cross)
    return sh, wd


@design("norse/architecture/buildings/root_cellar")
def root_cellar():
    rng = random.Random(21); zf = .95
    mound = [ball("dome", [0, -.1, -.45], [3.3, 3.2, 3.0], TU), cyl("barrel", [0, .05, .1], 1.56, 1.4, TU, axis="z", blend=.2), box("floor", [0, -2, 0], [8, 4, 8], TU, mode="sub"), box("front", [0, 1, zf+1.86], [8, 5, 4], TU_D, mode="sub")]
    for i in range(16):
        a, b = rng.uniform(0, 6.28), rng.uniform(.25, 1.2)
        x, y, z = 1.6*math.sin(b)*math.cos(a), -.1+1.5*math.cos(b), -.35+1.45*math.sin(b)*math.sin(a)
        if z < zf-.35 and y > .2: mound.append(ball(f"swell{i}", R([x*.94, y*.94, -.35+(z+.35)*.94]), R([.75, .34, .7]), rng.choice((TU, TU_L, TU_D)), blend=.14))
    for i in range(70):
        u = (i+.5)/70; b = math.acos(1-u*.8); a = i*2.39996
        x, y, z = 1.66*math.sin(b)*math.cos(a), -.1+1.56*math.cos(b), -.35+1.51*math.sin(b)*math.sin(a)
        if z < zf-.12 and y > .25: mound.append(box(f"blade{i}", R([x, y, z]), [.13, .3, .1], TU_L if i % 3 else TU, cone=.75, rotate=R([rng.uniform(-25, 25), 0, -x*22+rng.uniform(-15, 15)])))
    pts = []
    for s in (-1, 1):
        for j, (n_, y) in enumerate(((4, .15), (4, .42), (3, .68), (1, .92))):
            for i in range(n_):
                x = s*(.78+.36*i+(.14 if j % 2 else 0)); pts.append((x, y, zf+.06-.1*i*i*.4+rng.uniform(-.04, .04), .4, .31, .42))
        for i in range(6): pts.append((s*(1.72-.03*i+rng.uniform(-.05, .05)), .16+rng.uniform(-.02, .05), zf-.35-.34*i, .42, .34, .42))
    for i in range(7): pts.append((-1.2+.4*i, .15, -1.82+.1*abs(i-3), .44, .32, .4))
    stone = boulders("rock", pts, rng)
    face = grp("face", [cyl("disc", [0, .1, zf-.1], 1.46, .2, ST_D, axis="z"), box("floor", [0, -2, 0], [8, 4, 8], ST_D, mode="sub"), box("door_hole", [0, .72, zf], [.86, 1.42, .5], G, mode="sub")])
    stone.append(face)
    for j, (y, n_, step) in enumerate(((1.26, 6, .36), (1.54, 4, .34))):
        for i in range(n_):
            x = (i-(n_-1)/2)*step
            if j == 0 and abs(x) < .5: continue
            stone.append(box(f"top{j}{i}", R([x, y, zf]), [.34, .26, .2], (ST, ST_L)[i % 2], round=.6, rotate=R([0, 0, rng.uniform(-8, 8)])))
    for i, x in enumerate((-.3, .02, .33)): stone.append(box(f"over{i}", R([x, 1.62, zf]), [.3, .2, .2], (ST_L, ST, ST_D)[i], round=.6))
    arc = [(r4(1.55*math.sin(t)), r4(.1+1.55*math.cos(t)), zf+.02, .1) for t in np.linspace(-1.4, 1.4, 11)]
    wood = [{"name": "verge", "points": arc, "curvature": 1, "spline_behavior": "smooth", "color": W, "blend": 0}, case("case", .86, 1.4, .03, zf+.04, d=.22, c=W), box("sill", [0, .05, zf+.25], [1.1, .1, .5], WD, bevel=.2)]
    layers, parts, mats = [], {}, {}
    door(.84, 1.37, .08, zf-.05, layers, parts, mats)
    return ("Mass: a rounded turf mound over a small vault, its front a stone face with a plank door under a bent timber verge, dry walls of round field stones flanking it and running along the sides. Grass tufts on the sod.",
            tags("cellar", ["root cellar", "earth cellar", "turf hut", "storage mound", "underground store"], "ground", {"Turf": TURF(), "Stone": STONE(), "Wood": M("oak"), **mats}, setting=["farm", "home"], parts=parts),
            [L("Turf", mound, .95), L("Stone", stone, .9), L("Wood", wood, .75)]+layers)


@design("norse/architecture/buildings/shed_wood")
def shed_wood():
    X, Z = 1.65, 1.0; wood, stone = [], []
    for x in (-X, 0, X):
        for s in (-1, 1):
            z = s*Z; k = f"{int(x*3)}{s}"
            wood += [box("p"+k, [x, 1.12, z], [.19, 2.2, .19], W, bevel=.1), beam("bz"+k, (x, 1.62, z), (x, 2.2, z-s*.55), .1, WD)]
            for t in (-1, 1):
                if abs(x+t*.55) <= X+.05: wood.append(beam(f"bx{k}{t}", (x, 1.65, z), (x+t*.55, 2.2, z), .11, WD))
            stone.append(box("pad"+k, [x, .04, z], [.36, .1, .36], ST_D, round=.25))
        wood.append(box(f"tie{int(x*3)}", [x, 2.23, 0], [.17, .18, r4(2*Z+.4)], W))
    wood += [box("plate", [0, 2.26, Z], [r4(2*X+.45), .17, .19], WL, mirror="z")]
    sh, rw = plank_roof("roof", 2*X+.85, 1.6, 1.05, 2.02)
    wood += rw
    for x in (-X, X):
        wood += [box(f"king{int(x*3)}", [x, 2.66, 0], [.14, .8, .14], W), beam(f"s1{int(x*3)}", (x, 2.34, .55), (x, 2.8, 0), .1, WD), beam(f"s2{int(x*3)}", (x, 2.34, -.55), (x, 2.8, 0), .1, WD)]
    return ("Mass: an open shed on six square posts with knee braces, tie beams and a king-post truss at each end, under a gable roof of long boards in two laps. Bare.",
            tags("shed", ["woodshed", "open shed", "lean-to", "shelter", "firewood shed"], "ground", {"Wood": M("oak"), "Stone": STONE(), "Shingle": SHN()}, setting=["farm", "home", "town"]),
            [L("Wood", wood, .8), L("Stone", stone, .9), L("Shingle", sh, .85)])


def deck(n, x0, x1, z0, z1, y, rng, along="x", pw=.24):
    """Planks lying across the run (along x the planks run in z)."""
    out = []; a, b = (x0, x1) if along == "x" else (z0, z1); m = max(1, int((b-a)/pw)); w = (b-a)/m
    for i in range(m):
        u = a+w*(i+.5); j = rng.uniform(-.04, .04); c = rng.choice((WL, W, W))
        if along == "x": out.append(box(f"{n}{i}", R([u, y, (z0+z1)/2+j]), R([w-.022, .09, z1-z0]), c, bevel=.1))
        else: out.append(box(f"{n}{i}", R([(x0+x1)/2+j, y, u]), R([x1-x0, .09, w-.022]), c, bevel=.1))
    return out
def pile(n, x, z, h, r=.11): return grp(n, [cyl("log", [x, h/2, z], r, h, W, round=.08), cyl("band", [x, h-.12, z], r+.025, .07, WD, round=.2)])


@design("norse/architecture/docks/crane_dock")
def crane_dock():
    rng = random.Random(31); y = .95
    wood = deck("main", -2.3, 2.3, -1.1, .4, y, rng)+deck("arm", -2.3, -.6, .38, 1.7, y, rng, along="x")
    pts = [(-2.2, -1.0, 1.45), (-.7, -1.0, .98), (.8, -1.0, .98), (2.2, -1.0, 1.45), (-2.2, .32, 1.45), (-.7, .32, .98), (.8, .32, .98), (2.2, .32, 1.45), (-2.2, 1.6, 1.45), (-.7, 1.6, 1.45)]
    wood += [pile(f"pile{i}", x, z, h) for i, (x, z, h) in enumerate(pts)]
    wood += [box("girt_b", [0, .82, -1.0], [4.55, .18, .16], WD), box("girt_f", [0, .82, .32], [4.55, .18, .16], WD), box("girt_a", [-1.45, .8, 1.6], [1.65, .18, .16], WD),
             box("cross", [-2.2, .81, .3], [.15, .16, 2.7], W), box("cross2", [-.7, .81, .3], [.15, .16, 2.7], W), box("cross3", [.8, .81, -.34], [.15, .16, 1.4], W), box("cross4", [2.2, .81, -.34], [.15, .16, 1.4], W)]
    for i, (a, b) in enumerate((((-2.2, .15, .32), (-.7, .8, .32)), ((-.7, .15, .32), (.8, .8, .32)), ((2.2, .15, .32), (.8, .8, .32)), ((-2.2, .15, 1.6), (-.7, .8, 1.6)), ((-2.2, .15, -1.0), (-.7, .8, -1.0)), ((2.2, .15, -1.0), (.8, .8, -1.0)))):
        wood.append(beam(f"brace{i}", a, b, .09, W))
    cx, cz = 1.25, -.35
    wood += [box("foot_x", [cx, 1.05, cz], [.9, .14, .2], WD), box("foot_z", [cx, 1.055, cz], [.2, .14, .9], WD), cyl("mast", [cx, 2.1, cz], .13, 2.3, W, round=.05),
             beam("stay1", (cx+.42, 1.08, cz), (cx, 1.8, cz), .1, WD), beam("stay2", (cx, 1.08, cz-.42), (cx, 1.8, cz), .1, WD)]
    tip = (cx-1.45, cz+.25)
    jib = [cyl("collar", [cx, 3.2, cz], .18, .3, WD, round=.15), beam("arm", (cx+.35, 3.28, cz-.06), (tip[0]-.1, 3.28, tip[1]+.017), .16, W), beam("strut", (cx-.05, 2.35, cz+.01), (cx-.95, 3.25, cz+.165), .12, W),
           cyl("pivot_cap", [cx, 3.45, cz], .1, .22, WD, round=.3)]
    rope = [rod("fall", (tip[0], 3.24, tip[1]), (tip[0], 1.85, tip[1]), .035, "#b0905c"), cyl("wrap", [tip[0], 3.28, tip[1]], .12, .12, "#b0905c", axis="x", round=.4),
            rod("stayrope", (tip[0], 3.3, tip[1]), (cx, 3.55, cz), .032, "#b0905c")]
    iron = [cyl("eye", [tip[0], 1.83, tip[1]], .07, .1, IR, round=.3),
            grp("hook", [cyl("o", [0, 0, 0], .15, .055, IR, axis="z", round=.3), cyl("i", [0, 0, 0], .085, .3, IR, axis="z", mode="sub"), box("gap", [.13, .06, 0], [.2, .16, .3], IR, mode="sub")], at=R([tip[0], 1.68, tip[1]]))]
    jl = {"layers": ["Wood_jib", "Rope_jib", "Metal_jib"], "joint": "hinge", "pivot": [cx, 3.2, cz], "axis": [0, 1, 0]}
    return ("Mass: an L-shaped plank jetty on round piles with girts and braces, a timber crane standing on a cross foot: the jib with its strut turns on the mast, a rope and hook hanging from its end.",
            tags("crane", ["dock crane", "jetty with crane", "harbour crane", "pier", "loading dock"], "ground", {"Wood": M("oak"), "Wood_jib": M("oak"), "Rope_jib": M("rope"), "Metal_jib": M("iron")}, setting=["harbour"], parts={"jib": jl}),
            [L("Wood", wood, .8), L("Wood_jib", jib, .75), L("Rope_jib", rope, .9), L("Metal_jib", iron, .5, 1)])


@design("norse/architecture/docks/steps_harbour")
def steps_harbour():
    rng = random.Random(41); y = 1.15
    wood = deck("top", -1.75, .35, -1.0, 1.0, y, rng, along="z")
    pts = [(-1.68, -.92, 1.75), (-1.68, .92, 1.75), (.25, -.92, 1.75), (.25, .92, 1.75)]
    wood += [pile(f"pile{i}", x, z, h, .115) for i, (x, z, h) in enumerate(pts)]
    wood += [box("girt", [-.7, 1.0, .9], [2.1, .18, .16], WD, mirror="z"), box("girt_x", [-1.68, .99, 0], [.16, .17, 1.9], WD), box("girt_x2", [.25, .99, 0], [.16, .17, 1.9], WD)]
    for s in (-1, 1): wood += [beam(f"xa{s}", (-1.68, .2, s*.92), (.25, .95, s*.92), .1, W), beam(f"xb{s}", (.25, .2, s*.92), (-1.68, .95, s*.92), .1, W)]
    n = 5; g, r = .32, y/(n+0)
    for i in range(n):
        x = .35+g*(i+.5); h = y-r*(i+1)+.06
        wood.append(box(f"tread{i}", [r4(x), r4(h), 0], [.34, .09, 2.02+.02*(i % 2)], (WL, W)[i % 2], bevel=.12))
    for z in (-.8, 0, .8):
        wood.append(beam(f"string{int(z*10)}", (.25, y-.1, z), (.35+g*n-.05, .09, z), .15, WD))
        wood.append(box(f"foot{int(z*10)}", [r4(.35+g*(n-.6)), .08, z], [.2, .16, .17], WD))
    return ("Mass: a plank landing on four tall mooring piles with crossed braces, five broad board steps on three strings running down from it.",
            tags("stairs", ["harbour steps", "dock steps", "jetty stairs", "landing stage", "wooden steps"], "ground", {"Wood": M("oak")}, setting=["harbour"]), [L("Wood", wood, .8)])


@design("norse/architecture/buildings/tower_watch_stone")
def tower_watch_stone():
    rng = random.Random(51); B = 1.3; h = .34; rows = 5
    stone = [box("core", [0, .84, 0], [2*B-.3, 1.68, 2*B-.3], ST_D)]
    for j in range(rows):
        b = B-.045*j
        for k in (-1, 1):
            stone += stones(f"f{j}{k}", -b, b, k*(b-.09), j*h, 1, h, rng, depth=.28, w=(.34, .6)) + stones(f"s{j}{k}", -b+.22, b-.22, k*(b-.09), j*h, 1, h, rng, depth=.28, w=(.34, .6), face="x")
    wood = [box("sill", [0, 1.78, s*.85], [2.0, .17, .18], WD) for s in (-1, 1)]+[box("sillx", [s*.85, 1.775, 0], [.18, .165, 2.0], WD) for s in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1): wood.append(box(f"post{sx}{sz}", [sx*.85, 3.6, sz*.85], [.21, 3.8, .21], W, bevel=.1))
    for s in (-1, 1):
        for t in (-1, 1): wood += [beam(f"xf{s}{t}", (t*.85, 1.85, s*.85), (-t*.85, 3.25, s*.85), .11, W if t > 0 else WD), beam(f"xs{s}{t}", (s*.85, 1.85, t*.85), (s*.85, 3.25, -t*.85), .11, W if t > 0 else WD)]
    wood += [box("joist", [0, 3.32, s*.85], [2.45, .18, .18], WD) for s in (-1, 1)]+[box("floor", [0, 3.47, 0], [2.4, .12, 2.4], WL)]
    P = 1.17
    wood += [box("boards_f", [0, 3.95, P-.04], [.2, .85, .07], W, mirror="z", repeat=lin(10, 1, 1, .235)), box("boards_s", [P-.04, 3.95, 0], [.07, .85, .2], W, mirror="x", repeat=lin(1, 1, 10, 0, 0, .235)),
             box("rail_f", [0, 4.42, P-.04], [2.44, .12, .15], WL, mirror="z"), box("rail_s", [P-.04, 4.418, 0], [.15, .115, 2.4], WL, mirror="x"),
             box("cpost", [P-.04, 4.0, P-.04], [.17, 1.05, .17], WD, mirror="xz"),
             box("plate_f", [0, 5.45, .85], [2.2, .16, .17], W, mirror="z"), box("plate_s", [.85, 5.445, 0], [.17, .155, 2.2], W, mirror="x")]
    for s in (-1, 1):
        for t in (-1, 1): wood += [beam(f"kf{s}{t}", (t*.85, 4.95, s*.85), (t*.4, 5.42, s*.85), .09, WD), beam(f"ks{s}{t}", (s*.85, 4.95, t*.85), (s*.85, 5.42, t*.4), .09, WD)]
    sh = []; n = 8; R0, top0, H = 1.55, 5.48, 1.25
    for i in range(n):
        a = R0*(1-i/n)+.05; b = R0*(1-(i+1)/n)+.02; hh = H/n
        sh.append(box(f"course{i}", R([0, top0+hh*(i+.5), 0]), R([2*a, hh*1.06, 2*a]), T1 if i % 2 else T2, cone=r4(1-b/a)))
    sh.append(box("eaves", [0, top0-.02, 0], [3.16, .07, 3.16], WD))
    sh += [grp("cuts", [box("cx", [0, 6.1, 0], [.02, 1.4, 4], G, mode="seam", blend=.03, repeat=lin(11, 1, 1, .28))]), box("cz", [0, 6.1, 0], [4, 1.4, .02], G, mode="seam", blend=.03, repeat=lin(1, 1, 11, 0, 0, .28))]
    sh[-2] = sh[-2]["children"][0]
    for sx in (-1, 1):
        for sz in (-1, 1): wood.append(rod(f"hip{sx}{sz}", (sx*R0, top0+.03, sz*R0), (0, top0+H+.04, 0), .07, WL))
    wood.append(cyl("finial", [0, top0+H+.14, 0], .08, .3, WL, round=.4))
    return ("Mass: a watch post in three storeys: a battered base of uneven stones, an open braced timber frame, a boarded gallery under a pyramid roof of shingle courses.",
            tags("watchtower", ["lookout tower", "guard tower", "viking tower", "signal tower", "watch post"], "ground", {"Stone": STONE(), "Wood": M("oak"), "Shingle": SHN()}, setting=["castle", "town", "harbour"]),
            [L("Stone", stone, .9), L("Wood", wood, .75), L("Shingle", sh, .85)])


@design("norse/architecture/fences/rampart_earth")
def rampart_earth():
    rng = random.Random(61)
    def prism(n, pts, c, ln=3.0, **k): return turn(n, [poly("p", [(-z, y) for z, y in pts], ln, c, soft=.01)], 90, **k)
    earth = grp("bank", [prism("body", [(1.35, 0), (-1.25, 0), (-.72, 1.2), (.5, 1.2)], EA),
                         box("strata", [0, .25, 0], [3.4, .02, 3], EA_D, mode="seam", blend=.045, repeat=lin(1, 4, 1, 0, .24, 0)),
                         *[ball(f"clod{i}", R([-1.25+.42*i+rng.uniform(-.1, .1), .2+.3*rng.random(), 1.14-.3*rng.random()]), R([.42, .24, .3]), EA_L if i % 2 else EA_D, blend=.08) for i in range(7)],
                         box("ends", [0, 1, 0], [3.0, 3, 4], EA, mode="intersect")])
    turf = [grp("sod", [prism("cap", [(.56, 1.17), (-.76, 1.17), (-.7, 1.34), (.46, 1.34)], TU),
                        prism("slope", [(.5, 1.24), (.44, 1.14), (.82, .48), (.93, .55)], TU_D),
                        *blades("t", 33, -1.4, 1.4, -.45, .35, 1.355, rng), box("ends", [0, 1, 0], [3.0, 3, 4], TU, mode="intersect")])]
    zf = 1.08
    wood = [cyl(f"post{i}", [-1.35+.9*i, .75, zf], .075, 1.05, W, round=.2) for i in range(4)]
    wood += [box(f"rail{i}", [0, y, zf-.04], [3.0, .1, .08], (W, WL)[i % 2], bevel=.15) for i, y in enumerate((.5, .72, .94, 1.14))]
    for i in range(12):
        x = -1.375+.25*i; h = rng.uniform(.6, .82); lean = rng.uniform(-5, 5)
        wood.append(grp(f"stake{i}", [cyl("shaft", [0, h/2, 0], .065, h, W if i % 2 else WL), box("tip", [0, h+.1, 0], [.128, .22, .128], PALE, cone=.95, round=.2)], at=R([x, 1.18, -.6]), rotate=R([rng.uniform(-4, 4), 0, lean])))
    return ("Mass: a straight run of earth bank with battered faces, banded soil and clods, a grass cap; a post-and-rail revetment along the front and a row of sharpened stakes along the back. Ends flat and square at +-1.5 m, so that runs join.",
            tags("rampart", ["earthwork", "earth wall", "embankment", "fort bank", "palisade bank"], "ground", {"Earth": M("earth"), "Turf": TURF(), "Wood": M("oak")}, setting=["castle", "town"],
                 sockets={"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}),
            [L("Earth", [earth], .95), L("Turf", turf, .95), L("Wood", wood, .8)])
PALE = "#c49a66"


@design("norse/architecture/buildings/smithy_open")
def smithy_open():
    rng = random.Random(71); X, Z = 1.9, 1.25
    stone = [box("floor", [0, .06, 0], [4.3, .12, 3.0], ST_D), box("jx", [.1, .06, 0], [.022, .3, 4], G, mode="seam", blend=.03, repeat=lin(9, 1, 1, .48)), box("jz", [0, .06, .05], [6, .3, .022], G, mode="seam", blend=.03, repeat=lin(1, 1, 6, 0, 0, .48))]
    wood = []
    for i, (x, z) in enumerate(((-X, Z), (.25, Z), (X, Z), (-X, -Z), (.25, -Z), (X, -Z))):
        wood.append(box(f"post{i}", [x, 1.17, z], [.19, 2.15, .19], W, bevel=.1))
        for t in (-1, 1):
            if abs(x+t*.5) <= X+.05: wood.append(beam(f"br{i}{t}", (x, 1.72, z), (x+t*.5, 2.22, z), .1, WD))
    wood += [box("plate", [0, 2.27, Z], [4.25, .17, .19], WL, mirror="z"), box("tie", [X, 2.25, 0], [.17, .17, 2.9], W, mirror="x"),
             box("back_boards", [1.07, .72, -Z], [.19, 1.2, .08], W, repeat=lin(8, 1, 1, .21)), box("back_rail", [1.07, 1.33, -Z], [1.7, .11, .14], WL)]
    sh, rw = plank_roof("roof", 4.5, 1.7, 1.15, 2.02)
    wood += rw+[box("king", [X, 2.75, 0], [.14, .9, .14], W, mirror="x"), beam("s1", (X, 2.33, .6), (X, 2.85, 0), .1, WD, mirror="x"), beam("s2", (X, 2.33, -.6), (X, 2.85, 0), .1, WD, mirror="x")]
    # forge and chimney, at the left end in front of the roof's gable
    cx, cz = -1.55, .1
    def course(n, y, w, d, h): return stones(n+"f", cx-w/2, cx+w/2, cz+d/2-.1, y, 1, h, rng, depth=.2, w=(.24, .42))+stones(n+"b", cx-w/2, cx+w/2, cz-d/2+.1, y, 1, h, rng, depth=.2, w=(.24, .42))+stones(n+"l", cz-d/2+.18, cz+d/2-.18, cx-w/2+.1, y, 1, h, rng, depth=.2, w=(.24, .42), face="x")+stones(n+"r", cz-d/2+.18, cz+d/2-.18, cx+w/2-.1, y, 1, h, rng, depth=.2, w=(.24, .42), face="x")
    chim = [box("hearth_core", [cx, .65, cz], [.85, 1.1, 1.05], ST_D), box("mouth", [cx+.4, .62, cz], [.7, .55, .55], G, mode="sub"), box("stack_core", [cx, 2.7, cz], [.45, 3.2, .45], ST_D), box("bore", [cx, 4.35, cz], [.24, .5, .24], G, mode="sub")]
    for j in range(4): chim += [q for q in course(f"h{j}", .1+.28*j, 1.1, 1.3, .28) if not (j in (1, 2) and q["at"][0] > cx+.3 and abs(q["at"][2]-cz) < .32)]
    chim.append(box("shelf", [cx, 1.27, cz], [1.2, .14, 1.4], ST_L, round=.2))
    for j, (w, y) in enumerate(((.95, 1.33), (.82, 1.63), (.72, 1.93))): chim += course(f"n{j}", y, w, w*1.05, .3)
    stack = [box("shaft", [cx, 3.3, cz], [.62, 2.2, .62], ST), *joint_box("sj", cx, cz, .62, 2.2, 4.4, .22), box("lip", [cx, 4.45, cz], [.82, .14, .82], ST_L, round=.2), box("flue", [cx, 4.6, cz], [.3, .4, .3], G, mode="sub"),
             box("horns", [cx+.2, 4.6, cz+.2], [.18, .2, .18], ST_D, round=.3, repeat=lin(2, 1, 2, .0, 0, .0) if False else lin(1, 1, 1))]
    stack.pop(); stack += [box(f"pot{i}", [cx+a*.2, 4.58, cz+b*.2], [.17, .18, .17], ST_D, round=.3) for i, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    stone += chim+stack
    return ("Mass: an open timber workshop on six braced posts with a stone floor and a low boarded back, under a gable roof of long planks; at one end a forge of uneven stones whose chimney climbs past the ridge. Bare. Fire and smoke sockets.",
            tags("smithy", ["blacksmith shop", "forge", "workshop", "viking smithy", "open forge"], "ground", {"Stone": STONE(), "Wood": M("oak"), "Shingle": SHN()}, setting=["town", "farm"],
                 sockets={"fire": {"for": "fire", "at": [cx+.3, .36, cz], "size": .35}, "smoke": {"for": "smoke", "at": [cx, 4.55, cz], "size": .25}}),
            [L("Stone", stone, .9), L("Wood", wood, .75), L("Shingle", sh, .85)])
def joint_box(n, cx, cz, w, y0, y1, h):
    m = max(1, round((y1-y0)/h)); h = (y1-y0)/m
    return [box(n+"beds", R([cx, (y0+y1)/2, cz]), R([w+.2, .03, w+.2]), G, mode="seam", blend=.035, repeat=lin(1, m-1, 1, 0, r4(h), 0))]+[
            box(f"{n}h{i}", R([cx+(.11 if i % 2 else -.11), y0+h*(i+.5), cz+(-.09 if i % 2 else .09)*0]), R([.028, h, w+.2]), G, mode="seam", blend=.035) for i in range(m)]+[
            box(f"{n}v{i}", R([cx, y0+h*(i+.5), cz+(-.1 if i % 2 else .1)]), R([w+.2, h, .028]), G, mode="seam", blend=.035) for i in range(m)]


@design("norse/architecture/buildings/house_thatched")
def house_thatched():
    rng = random.Random(81); LX, WZ = 3.6, 2.7; y0, y1 = .16, 2.2; DB, DBD = "#d6c9ab", "#b7a685"; hw, H, ey = 1.9, 1.95, 1.65; ST_ = "#c2a261"; ST2 = "#a9894e"
    dw, dh, dx = .85, 1.65, .15
    daub = [grp("walls", [box("body", [0, (y0+y1)/2, 0], [LX, y1-y0, WZ], DB), box("doorway", [dx, y0+dh/2, WZ/2], [dw, dh, .45], G, mode="sub"), box("win", [1.2, 1.35, WZ/2], [.5, .42, .3], G, mode="sub")]),
            gable("gab", 1.45, 1.6, y1-.02, LX/2-.1, c=DB, pitch=30)]
    footn = footing("foot", LX+.1, WZ+.1, .18, rng)
    wood = [box("sill_x", [-1.08, .24, WZ/2], [1.55, .16, .15], WD), box("sill_x2", [1.2, .24, WZ/2], [1.25, .16, .15], WD), box("sill_b", [0, .24, -WZ/2], [LX+.14, .16, .15], WD), box("sill_z", [LX/2, .235, 0], [.15, .155, WZ], WD, mirror="x"),
            box("plate", [0, y1, WZ/2], [LX+.2, .16, .17], W, mirror="z"), box("corner", [LX/2, 1.17, WZ/2], [.18, 2.1, .18], W, mirror="xz"),
            box("mid_b", [0, 1.17, -WZ/2], [.13, 2.0, .12], W, repeat=lin(3, 1, 1, .9)), box("rail_b", [0, 1.15, -WZ/2-.01], [LX, .11, .1], W),
            box("stud_f", [-1.0, 1.17, WZ/2+.01], [.13, 2.0, .11], W), box("rail_f", [-1.05, 1.15, WZ/2+.01], [1.5, .11, .1], W),
            beam("brace_f", (-1.72, .3, WZ/2+.03), (-1.05, 1.12, WZ/2+.03), .1, W), box("stud_r", [.8, 1.17, WZ/2+.01], [.12, 2.0, .1], W),
            box("wt", [1.2, 1.6, WZ/2+.03], [.66, .09, .12], WL), box("wb", [1.2, 1.1, WZ/2+.03], [.66, .09, .14], WL), box("wj", [.91, 1.35, WZ/2+.02], [.09, .5, .1], WL), box("wj2", [1.49, 1.35, WZ/2+.02], [.09, .5, .1], WL), box("wm", [1.2, 1.35, WZ/2-.04], [.06, .45, .07], WL),
            case("case", dw, dh, y0, WZ/2+.02, x=dx)]
    for e in (-1, 1):
        x = e*(LX/2+.01)
        wood += [box(f"tie{e}", [x, y1-.03, 0], [.13, .15, WZ], W), box(f"g_mid{e}", [x, 1.2, 0], [.12, 2.0, .13], W), box(f"g_rail{e}", [x, 1.15, 0], [.1, .11, WZ], W),
                 box(f"g_king{e}", [e*(LX/2-.03), 2.9, 0], [.12, 1.4, .12], W), box(f"g_col{e}", [e*(LX/2-.03), 2.85, 0], [.11, .11, 1.5], W),
                 beam(f"ga{e}", (x, .3, 1.28), (x, 1.12, .6), .1, W), beam(f"gb{e}", (x, .3, -1.28), (x, 1.12, -.6), .1, W)]
    a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); ln = LX+.7
    def thatch(n):
        kids = [box("under", [0, .02, sl/2], R([ln-.06, .12, sl]), ST2)]
        m = 5; p = sl/m
        for i in range(m):
            z = sl-p*(i+.5)
            kids.append(grp(f"layer{i}", [box("mat", R([0, .14, z]), R([ln+(.05 if i % 2 else 0), .17, p*1.25]), ST_ if i % 2 else "#b79757", round=.45, rotate=[-7, 0, 0]),
                                          box("reeds", R([.04*(i % 2), .2, z]), R([.028, .3, p*1.6]), ST2, mode="seam", blend=.035, repeat=lin(int(ln/.14), 1, 1, .14)),
                                          box("ragged", R([.06*(i % 3), .14, z+p*.66]), [.06, .4, .17], ST2, mode="sub", rotate=[0, 45, 0], repeat=lin(1, 1, 1))]))
            kids[-1]["children"][2] = grp("ragged", [box("n", [0, 0, 0], [.09, .45, .09], ST2, rotate=[0, 45, 0])], at=R([.05*(i % 3), .14, z+p*.63]), mode="sub", repeat=lin(int(ln/.23), 1, 1, .23))
        return grp(n, kids, at=[0, r4(ey+H), 0], rotate=[r4(a), 0, 0])
    straw = [grp("slopes", [thatch("front")], mirror="z"), cyl("ridge", [0, ey+H+.13, 0], .2, ln+.06, "#b79757", axis="x", round=.5)]
    for i, x in enumerate(np.linspace(-1.85, 1.85, 6)):
        for s in (-1, 1): wood.append(beam(f"peg{i}{s}", (x+s*.04, ey+H-.22, s*.42), (x+s*.04, ey+H+.62, -s*.26), .085, WL))
    layers, parts, mats = [], {}, {}
    door(dw-.02, dh-.03, y0+.01, WZ/2-.07, layers, parts, mats, x=dx)
    return ("Mass: a small cottage of pale daub panels in a timber frame on a course of stones, under a thick roof of thatch laid in layers with a ragged edge and crossed pegs holding the ridge. A plank door in its own layers, a small window.",
            tags("house", ["cottage", "thatched house", "wattle and daub house", "peasant house", "hut"], "ground", {"Daub": M("clay", hollow=True), "Stone": STONE(), "Wood": M("oak"), "Thatch": M("thatch", hollow=True), **mats}, setting=["home", "farm", "town"], parts=parts),
            [L("Daub", daub, .95), L("Stone", footn, .9), L("Wood", wood, .75), L("Thatch", straw, .95)]+layers)


@design("norse/architecture/buildings/oven_shelter")
def oven_shelter():
    rng = random.Random(91); X, Z = 1.5, .95; CL, CLD = "#b9a78a", "#93826a"
    wood, stone = [], []
    stone.append(box("flags", [.0, .03, 0], [3.4, .06, 2.3], ST_D, round=.1))
    stone += [box("fj", [.1, .05, 0], [.022, .3, 3], G, mode="seam", blend=.025, repeat=lin(7, 1, 1, .5)), box("fk", [0, .05, .08], [4, .3, .022], G, mode="seam", blend=.025, repeat=lin(1, 1, 4, 0, 0, .55))]
    # posts: higher at the back, the roof falls forward
    for i, (x, z, h) in enumerate(((-X, Z, 2.05), (X, Z, 2.05), (-X, -Z, 2.45), (X, -Z, 2.45))):
        wood.append(box(f"post{i}", [x, h/2, z], [.18, h, .18], W, bevel=.1))
        wood.append(beam(f"brx{i}", (x, h-.55, z), (x-math.copysign(.55, x), h, z), .1, WD))
        wood.append(beam(f"brz{i}", (x, h-.55, z), (x, h-.02-.0, z-math.copysign(.5, z)), .1, WD))
        stone.append(box(f"pad{i}", [x, .04, z], [.34, .1, .34], ST_D, round=.25))
    tilt = math.degrees(math.atan2(.4, 2*Z))
    wood += [box("plate_f", [0, 2.08, Z], [3.55, .17, .19], W), box("plate_b", [0, 2.48, -Z], [3.55, .17, .19], W),
             grp("rafters", [box("r", [0, 0, 0], [.13, .13, 2.75], WL, bevel=.15, repeat=lin(7, 1, 1, .53))], at=[0, 2.39, 0], rotate=[r4(tilt), 0, 0])]
    sh = [grp("roof", [box("boards_a", [0, -.012, 0], [.47, .06, 2.7], T1, round=.15, repeat=lin(7, 1, 1, .52)), box("boards_b", [.26, -.02, .03], [.12, .05, 2.64], T2, round=.15, repeat=lin(6, 1, 1, .52))], at=[0, 2.49, 0], rotate=[r4(tilt), 0, 0])]
    ox, oz = .5, -.15
    stone += [box("core", [ox, .36, oz], [1.3, .72, 1.3], ST_D), box("ash", [ox, .3, oz+.7], [.5, .36, .7], G, mode="sub")]
    for j in range(3):
        for k in (-1, 1):
            stone += [q for q in stones(f"bf{j}{k}", ox-.75, ox+.75, oz+k*.66, .24*j, 1, .24, rng, depth=.22, w=(.26, .44)) if not (k > 0 and j < 2 and abs(q["at"][0]-ox) < .34)]
            stone += stones(f"bs{j}{k}", oz-.55, oz+.55, ox+k*.66, .24*j, 1, .24, rng, depth=.22, w=(.26, .44), face="x")
    stone.append(box("slab", [ox, .79, oz], [1.6, .14, 1.6], ST_L, round=.2))
    dome = [grp("dome", [ball("shell", [ox, .84, oz], [1.42, 1.5, 1.42], CL), box("flat", [ox, -.16, oz], [3, 2, 3], CL, mode="sub")]),
            grp("mouth_frame", [cyl("o", [ox, 1.06, oz+.66], .32, .26, CLD, axis="z", round=.15), box("o2", [ox, .95, oz+.66], [.64, .2, .26], CLD, round=.1)]),
            grp("mouth", [cyl("h", [ox, 1.05, oz+.6], .21, .7, G, axis="z"), box("h2", [ox, .96, oz+.6], [.42, .18, .7], G)], mode="sub"),
            cyl("vent", [ox, 1.6, oz-.15], .13, .26, CLD, round=.2), cyl("vent_hole", [ox, 1.72, oz-.15], .07, .3, G, mode="sub")]
    return ("Mass: a domed clay bake oven with an arched mouth on a block of uneven stones, under a mono-pitch board roof on four braced posts. Empty and unlit; fire and smoke sockets.",
            tags("oven", ["bake oven", "bread oven", "clay oven", "outdoor oven", "bakehouse"], "ground", {"Clay": M("clay", hollow=True), "Stone": STONE(), "Wood": M("oak"), "Shingle": SHN()}, setting=["farm", "town", "home"],
                 sockets={"fire": {"for": "fire", "at": [ox, .9, oz+.35], "size": .3}, "smoke": {"for": "smoke", "at": [ox, 1.75, oz-.15], "size": .14}}),
            [L("Clay", dome, .95), L("Stone", stone, .9), L("Wood", wood, .75), L("Shingle", sh, .85)])


@design("norse/architecture/buildings/cabin_sod")
def cabin_sod():
    rng = random.Random(101); LX, WZ = 3.9, 2.8; y0, y1 = .24, 2.15; hw, H, ey = 1.95, 1.3, 1.95
    stone = footing("foot", LX+.15, WZ+.15, .26, rng)
    walls = logs("log", LX, WZ, y0, y1, r=.13, over=.18)
    wins = (-1.2, 1.2)
    dw, dh = .85, 1.55
    holes = [box("doorway", [0, y0+dh/2, WZ/2], [dw, dh, .6], G, mode="sub")]+[box(f"win{i}", [x, 1.35, WZ/2], [.46, .46, .5], G, mode="sub") for i, x in enumerate(wins)]+[box("win_e", [LX/2, 1.35, .25*s], [.5, .46, .38], G, mode="sub") for s in (-1, 1)]
    wood = [grp("walls", walls+holes), case("case", dw, dh, y0, WZ/2+.04, d=.18)]
    def window(n, x): return grp(n, [box("t", [x, 1.62, WZ/2+.02], [.66, .1, .2], WL), box("b", [x, 1.08, WZ/2+.02], [.66, .1, .22], WL), box("l", [x-.27, 1.35, WZ/2+.02], [.1, .5, .18], WL), box("r", [x+.27, 1.35, WZ/2+.02], [.1, .5, .18], WL),
                                     box("v", [x, 1.35, WZ/2-.05], [.06, .5, .07], W), box("h", [x, 1.35, WZ/2-.05], [.5, .06, .065], W)])
    wood += [window(f"w{i}", x) for i, x in enumerate(wins)]
    wood += [grp(f"wend{s}", [box("o", [LX/2-.02, 1.35, .25*s], [.14, .58, .48], WL), box("i", [LX/2, 1.35, .25*s], [.6, .4, .32], G, mode="sub")]) for s in (-1, 1)]
    wood.append(gable("gab", 1.55, 1.08, y1-.03, LX/2-.1, t=.14, pitch=.24))
    a = math.degrees(math.atan2(H, hw)); sl = math.hypot(hw, H); ln = LX+.7
    def sod(n):
        lumps = [ball(f"lump{i}", R([rng.uniform(-ln/2+.4, ln/2-.4), .16, rng.uniform(.3, sl-.35)]), R([rng.uniform(.4, .9), .14, rng.uniform(.35, .65)]), rng.choice((TU_D, TU, TU_L)), blend=.08) for i in range(12)]
        return grp(n, [box("mat", [0, .1, r4(sl/2)], R([ln-.08, .2, sl]), TU, round=.3), *lumps, *blades("g", 48, -ln/2+.2, ln/2-.2, .18, sl-.18, .24, rng)], at=[0, r4(ey+H), 0], rotate=[r4(a), 0, 0])
    turf = [grp("slopes", [sod("front")], mirror="z"), cyl("ridge", [0, ey+H+.17, 0], .17, ln-.1, TU, axis="x", round=.5)]
    _, rw = roof("roof", ln, hw, H, ey, cross=.4, ridge=False)
    wood += rw+[box("eave_log", [0, ey+.05, hw+.02], [ln, .17, .17], W, round=.6, mirror="z"), box("roof_bed", [0, ey+H/2-.02, hw/2], [ln-.1, .09, sl], WD, rotate=[r4(a), 0, 0], mirror="z")]
    cx, cz = -1.15, -.35; top = ey+H*(1-abs(cz)/hw)
    stone += [box("chim", [cx, top+.45, cz], [.52, 1.15, .52], ST), *joint_box("cj", cx, cz, .52, top+.1, top+1.02, .23), box("lip", R([cx, top+1.07, cz]), [.66, .12, .66], ST_L, round=.2), box("flue", R([cx, top+1.15, cz]), [.26, .4, .26], G, mode="sub")]
    stone.append(box("step", [0, .09, WZ/2+.33], [1.15, .18, .42], ST_L, round=.2))
    layers, parts, mats = [], {}, {}
    door(dw-.02, dh-.03, y0+.01, WZ/2-.05, layers, parts, mats)
    return ("Mass: a long low cabin of notched round logs on a course of stones, under a thick grassy sod roof held by crossed barge boards, a stone chimney near one end. Door in its own layers, cross-barred windows, smoke socket.",
            tags("cabin", ["log cabin", "sod roof house", "turf roof cabin", "viking cabin", "hut"], "ground", {"Wood": M("pine", hollow=True), "Stone": STONE(), "Turf": TURF(), **mats}, setting=["home", "farm"], parts=parts,
                 sockets={"smoke": {"for": "smoke", "at": R([cx, top+1.14, cz]), "size": .22}}),
            [L("Wood", wood, .75), L("Stone", stone, .9), L("Turf", turf, .95)]+layers)


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


def main(args):
    nf = ROOT / "_scratch/sh05/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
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
