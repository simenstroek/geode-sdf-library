"""SH22: Native American buildings, lodges, tipis and gates from reference sheets.
Usage: python tools/designs/sh22.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "native_american/architecture/"+p; FUN[t] = fn; return fn
    return f
def M(m, **k): return {"material": m, **k}
H_ = lambda m, **k: M(m, hollow=True, **k)
def tags(is_, aka, layers, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def r4(v): return round(float(v), 4)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def sm(n, pts, c, blend=0, **k): return spl(n, [tuple(r4(v) for v in p) for p in pts], c, blend, **k)
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def ground(c="#806040"): return box("ground", [0, -2, 0], [30, 4, 30], c, mode="sub")
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, r4(a), 0], **k)

AD, AD2, ADR, ADD = "#c29670", "#b48861", "#a97f59", "#3a291d"
LOG, LOGD, LOGL = "#7d5636", "#553722", "#a07a52"
POLE = ["#8a6a4a", "#7b5b3e", "#98795a", "#85603f"]
ROPE, ROPE_D = "#c0a06a", "#8f7246"
SAND = ["#b69169", "#a5825d", "#c19d74", "#ad8a66"]
BARK = ["#b08d6c", "#8f6c50", "#c09c79", "#9b7f68", "#a98260"]


# ================================================================ PART 1
@design("doors/doorframe_carved")
def doorframe_carved():
    xi, xo, D = .52, .73, .68; y0, H = 1.96, 2.22; c, cl, dk = "#8a5f3e", "#a1754d", "#4e3321"
    wood = [bx("lintel", -.93, .93, y0, H, -D/2-.01, D/2+.01, "#94694a", .06), bx("cap_line", -.94, .94, H-.045, H, -D/2-.022, D/2+.022, cl, .1),
            bx("head", -xi-.02, xi+.02, y0-.07, y0+.01, -D/2+.09, D/2-.09, dk, .1)]
    for s in (-1, 1):
        a, b = sorted((s*xi, s*xo))
        wood += [bx(f"jamb{s}", a, b, 0, y0+.02, -D/2, D/2, c, .07), bx(f"foot{s}", a-.012, b+.012, 0, .10, -D/2-.012, D/2+.012, cl, .12)]
        for q in (-1, 1):
            z = q*D/2
            wood += [bx(f"cap{s}{q}", a-.012, b+.012, y0-.17, y0-.11, z-.03, z+.03, cl, .15), bx(f"cap2{s}{q}", a+.025, b-.025, y0-.30, y0-.21, z-.025, z+.025, cl, .15),
                     bx(f"cap3{s}{q}", a+.06, b-.06, y0-.37, y0-.31, z-.02, z+.02, cl, .15),
                     bx(f"groove{s}{q}", (a+b)/2-.018, (a+b)/2+.018, .18, y0-.45, z-.018, z+.018, dk, .3, mode="sub")]
        wood.append(bx(f"endcheck{s}", s*.93-.03, s*.93+.03, y0+.11, y0+.13, -D/2+.05, D/2-.05, dk, mode="sub"))
    mid = y0+.11
    for q in (-1, 1):
        z = q*(D/2+.01)
        wood.append(bx(f"panel{q}", -.66, .66, mid-.085, mid+.085, z-.028, z+.028, "#6e4a30", .1, mode="sub"))
        def sc(n, pts, rr=.019): return sm(n, [(x, y, z-q*.022, rr) for x, y in pts], "#b88a5e")
        for h in (-1, 1):
            wood += [sc(f"sA{q}{h}", [(h*.02, mid-.05), (h*.13, mid+.05), (h*.27, mid+.045), (h*.30, mid-.02), (h*.235, mid-.04), (h*.21, mid+.005)]),
                     sc(f"sB{q}{h}", [(h*.30, mid-.03), (h*.40, mid-.055), (h*.52, mid+.02), (h*.60, mid+.052), (h*.645, mid+.0), (h*.585, mid-.025), (h*.555, mid+.008)], .017),
                     sc(f"sC{q}{h}", [(h*.45, mid+.055), (h*.38, mid+.02), (h*.36, mid+.06)], .013)]
        wood.append(ball(f"bud{q}", [0, mid+.025, z-q*.02], [.085, .085, .05], "#b88a5e"))
    about = "Mass: a deep open timber doorway (.7, deeper than the adobe wall): two square jambs and a heavy overhanging lintel kept under the wall's roof beams. Carved: a sunk panel with a mirrored scroll on both faces, stepped blocks on each jamb, a long groove. No leaf."
    return about, tags("doorframe", ["carved doorway", "door frame", "wooden doorway", "entrance", "portal", "archway"], {"Wood": M("pine", finish=["carved"])}, "opening",
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [1.24, 2.08]}), [L("Wood", wood, .84)]


# ---------------------------------------------------------------- adobe
def adobe(n, x0, x1, z0, z1, h, seed, c=AD, lumps=6):
    """Soft battered block, slightly uneven."""
    rn = random.Random(seed); w, d = x1-x0, z1-z0; cx, cz = (x0+x1)/2, (z0+z1)/2
    k = [box("walls", R([cx, h/2-.2, cz]), R([w, h+.4, d]), c, round=.16, cone=.035)]
    for i in range(lumps):
        a = i % 4; u = rn.uniform(-.33, .33); y = rn.uniform(.25, h-.8)
        p = [cx+u*w, y, z1-.22] if a == 0 else [x1-.22, y, cz+u*d] if a == 1 else [cx+u*w, y, z0+.22] if a == 2 else [x0+.22, y, cz+u*d]
        s = [1.5, rn.uniform(.6, 1.1), .46] if a in (0, 2) else [.46, rn.uniform(.6, 1.1), 1.5]
        k.append(ball(f"lump{i}", R(p), R(s), c, blend=.2))
    return grp(n, k)
def roofcut(n, x0, x1, z0, z1, h, lip=.28, depth=.27): return bx(n, x0+lip, x1-lip, h-depth, h+1, z0+lip, z1-lip, ADR, .06, mode="sub", blend=.06)
def vigas(n, pts, axis, face, out, seed, r=.095):
    """Beam ends through a wall: pts = positions along the wall, face = the wall's coordinate, out = +-1."""
    rn = random.Random(seed); k = []
    for i, (u, y) in enumerate(pts):
        a, b = face-out*.35, face+out*(.36+rn.uniform(-.04, .08)); rr = r*rn.uniform(.86, 1.08)
        P = (lambda t: (u, y, t)) if axis == "z" else (lambda t: (t, y, u))
        k += [rod(f"log{i}", P(a), P(b), rr, LOG, .12), rod(f"end{i}", P(b-out*.03), P(b+out*.012), rr*.62, LOGL, 0), rod(f"core{i}", P(b-out*.03), P(b+out*.02), rr*.2, LOGD, 0)]
    return grp(n, k)
def window(n, u, y, face, out, axis="z", w=.56, h=.6):
    """-> (cutter, wood)."""
    def p(n2, du, y0, y1, o0, o1, wd, c, rd=.2, **k):
        a, b = sorted((face+out*o0, face+out*o1))
        return bx(n2, u+du-wd/2, u+du+wd/2, y0, y1, a, b, c, rd, **k) if axis == "z" else bx(n2, a, b, y0, y1, u+du-wd/2, u+du+wd/2, c, rd, **k)
    cut = p(n, 0, y, y+h, -.34, .3, w, ADD, .1, mode="sub", blend=.03)
    wood = [p(n+"lintel", 0, y+h-.01, y+h+.13, -.2, .07, w+.34, LOG), p(n+"sill", 0, y-.08, y+.015, -.2, .05, w+.12, LOGL),
            p(n+"bar", 0, y-.02, y+h+.02, -.27, -.19, .075, LOGL, .4), p(n+"rail", 0, y+h/2-.035, y+h/2+.035, -.27, -.2, w+.1, LOGL, .3)]
    return cut, wood
def doorway(n, x, face, w=.98, h=1.92):
    """Front doorway facing +z: cutter, fixed timber, leaf (layer of its own), hinge."""
    cut = bx(n, x-w/2, x+w/2, -.3, h, face-.34, face+.4, ADD, .03, mode="sub", blend=.02)
    wood = [bx(n+"lintel", x-w/2-.2, x+w/2+.2, h-.01, h+.17, face-.24, face+.09, LOG, .2), bx(n+"j1", x-w/2-.02, x-w/2+.08, 0, h, face-.3, face-.02, LOGL, .15),
            bx(n+"j2", x+w/2-.08, x+w/2+.02, 0, h, face-.3, face-.02, LOGL, .15)]
    leaf = [bx(f"plank{i}", x-w/2+.07+i*(w-.14)/4+.006, x-w/2+.07+(i+1)*(w-.14)/4-.006, .02, h-.02, face-.25, face-.18+(.012 if i % 2 else 0), ["#7a5637", "#6c4a2f"][i % 2], .12) for i in range(4)]
    leaf += [bx("ledge1", x-w/2+.07, x+w/2-.07, .38, .50, face-.2, face-.14, LOGD, .2), bx("ledge2", x-w/2+.07, x+w/2-.07, 1.38, 1.50, face-.2, face-.14, LOGD, .2),
             ball("handle", [x+w/2-.2, .98, face-.14], [.09, .09, .1], "#3a2c22")]
    part = {"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([x-w/2+.07, 0, face-.2]), "axis": [0, 1, 0]}}
    return cut, wood, leaf, part


@design("buildings/house_adobe_flat")
def house_adobe_flat():
    X, Z, H = 3.1, 2.15, 3.3
    holes, wood = [], []
    for n, u, y, f, o, ax in (("wf", 1.9, 1.35, Z, 1, "z"), ("wl", .15, 1.3, -X, -1, "x"), ("wb", -1.2, 1.35, -Z, -1, "z"), ("wr", -.2, 1.3, X, 1, "x")):
        c, w = window(n, u, y, f, o, ax); holes.append(c); wood += w
    dc, dw, leaf, part = doorway("door", .45, Z); holes.append(dc); wood += dw
    wood.append(vigas("vf", [(x, 2.55+.03*(i % 2)) for i, x in enumerate((-2.55, -1.7, -.85, 0, .85, 1.7, 2.55))], "z", Z, 1, 3))
    wood.append(vigas("vb", [(x, 2.55) for x in (-2.2, -1.1, 0, 1.1, 2.2)], "z", -Z, -1, 4))
    wood.append(vigas("vl", [(z, 2.62-.06*(i % 2)) for i, z in enumerate((-1.45, -.5, .45, 1.4))], "x", -X, -1, 5))
    chim = grp("chimney", [bx("stack", 1.95, 2.55, 2.9, 4.0, -1.75, -1.2, AD, .25), bx("collar", 1.9, 2.6, 3.86, 4.04, -1.8, -1.15, AD, .4, blend=.04),
                           bx("flue", 2.12, 2.38, 3.5, 4.3, -1.6, -1.35, ADD, .2, mode="sub")])
    step = bx("step", -.3, 1.2, 0, .13, Z-.2, Z+.55, AD2, .3, blend=.04)
    mud = [grp("house", [adobe("block", -X, X, -Z, Z, H, 11), roofcut("roof", -X, X, -Z, Z, H), *holes, chim, ground()]), step]
    about = "Mass: one soft battered adobe block with thick rounded corners. Cut: roof sunk behind the parapet, door and three windows. Repeats: rows of viga ends. Added: chimney, step, log lintels, barred windows, plank door (its own layer). Bare: no sticks or boxes."
    return about, tags("house", ["adobe house", "pueblo house", "mud brick house", "desert house", "flat roofed house", "casita"], {"Adobe": H_("adobe"), "Wood": M("log"), "Wood_door": M("pine")},
                       parts=part, setting=["town"], sockets={"smoke": {"for": "smoke", "at": [2.25, 4.04, -1.48], "size": .24}}), [L("Adobe", mud, .95), L("Wood", wood, .82), L("Wood_door", leaf, .82)]


@design("buildings/house_adobe_l")
def house_adobe_l():
    H = 3.15
    A = (-3.5, .5, -2.5, .7); B = (.2, 3.5, -2.5, 2.5)
    holes, wood = [], []
    for n, u, y, f, o, ax in (("wl", -.9, 1.35, A[0], -1, "x"), ("wb", -1.6, 1.35, -2.5, -1, "z"), ("wb2", 1.9, 1.35, -2.5, -1, "z"), ("wr", -.3, 1.35, B[1], 1, "x")):
        c, w = window(n, u, y, f, o, ax); holes.append(c); wood += w
    dc, dw, leaf, part = doorway("door", 2.0, B[3]); holes.append(dc); wood += dw
    wood.append(vigas("vf", [(x, 2.38+.03*(i % 2)) for i, x in enumerate((-2.75, -1.95, -1.15, -.35))], "z", A[3], 1, 6))
    wood.append(vigas("vb", [(x, 2.45) for x in (-2.7, -1.6, -.5, .7, 1.8, 2.8)], "z", -2.5, -1, 7))
    bench = grp("bench", [bx("seat_a", -3.2, .3, -.1, .5, .55, 1.45, AD2, .15), bx("back_a", -3.2, .3, -.1, 1.02, .55, .92, AD, .25, blend=.05),
                          bx("seat_b", -.65, .25, -.1, .5, .7, 2.3, AD2, .15, blend=.03), bx("back_b", -.1, .3, -.1, 1.02, .7, 2.3, AD, .25, blend=.05)])
    step = bx("step", 1.3, 2.7, 0, .13, 2.3, 3.0, AD2, .3, blend=.04)
    mud = [grp("house", [adobe("low", *A, H, 21), adobe("high", *B, H+.25, 22), roofcut("roofa", *A, H), roofcut("roofb", *B, H+.25), bench, *holes, ground()]), step]
    about = "Mass: two soft adobe blocks in an L, the wing a little higher. Cut: both roofs sunk behind parapets, door and windows. Added: L-shaped bench with back along the inner corner, vigas, step, plank door. Not symmetric."
    return about, tags("house", ["l-shaped adobe house", "adobe house", "pueblo house", "mud brick house", "house with bench"], {"Adobe": H_("adobe"), "Wood": M("log"), "Wood_door": M("pine")},
                       parts=part, setting=["town"]), [L("Adobe", mud, .95), L("Wood", wood, .82), L("Wood_door", leaf, .82)]


def ladder(n, a, b, wdir, w=.6, rungs=9, c=LOGL, r=.065):
    """Ladder from foot a to top b; wdir = unit vector across it."""
    k = []
    for s in (-1, 1):
        k.append(rod(f"{n}rail{s}", [a[i]+s*w/2*wdir[i] for i in range(3)], [b[i]+s*w*.42*wdir[i] for i in range(3)], r, c, .4))
    for j in range(rungs):
        t = .08+.82*j/(rungs-1); p = [a[i]+(b[i]-a[i])*t for i in range(3)]
        k.append(rod(f"{n}rung{j}", [p[i]-(w/2+.07)*wdir[i] for i in range(3)], [p[i]+(w/2+.07)*wdir[i] for i in range(3)], r*.66, LOG, .4))
    return k


@design("buildings/kiva_square")
def kiva_square():
    rn = random.Random(5); A, T, rows, rh = 2.55, .56, 6, .27
    k = []
    def course(n, u0, u1, y, make, seed):
        r2 = random.Random(seed); m = max(1, round((u1-u0)/.66)); ws = [r2.uniform(.65, 1.35) for _ in range(m)]; q = (u1-u0)/sum(ws); u = u0
        for i, w in enumerate(ws):
            w *= q; k.append(make(f"{n}_{i}", u+.012, u+w-.012, y+.008, y+rh-.01+r2.uniform(-.015, .01), r2.uniform(-.03, .03), SAND[r2.randrange(4)])); u += w
    fz = lambda zc: (lambda n, a, b, y0, y1, j, c: bx(n, a, b, y0, y1, zc-T/2+j, zc+T/2+j, c, .16))
    fx = lambda xc: (lambda n, a, b, y0, y1, j, c: bx(n, xc-T/2+j, xc+T/2+j, y0, y1, a, b, c, .16))
    for j in range(rows):
        y = j*rh; o = j % 2
        course(f"back{j}", -A if o else -A+T, A if o else A-T, y, fz(-A+T/2), 10+j)
        course(f"left{j}", -A+T if o else -A, A-T if o else A, y, fx(-A+T/2), 30+j)
        course(f"right{j}", -A+T if o else -A, A-T if o else A, y, fx(A-T/2), 50+j)
        course(f"fa{j}", -A if o else -A+T, .35+(.1 if o else 0), y, fz(A-T/2), 70+j)
        course(f"fb{j}", 1.55-(.08 if o else 0), A if o else A-T, y, fz(A-T/2), 90+j)
    top = rows*rh
    core = []
    for n, a in (("cb", (-A+.1, A-.1, -A+.1, -A+T-.1)), ("cl", (-A+.1, -A+T-.1, -A+.1, A-.1)), ("cr", (A-T+.1, A-.1, -A+.1, A-.1)), ("cfa", (-A+.1, .28, A-T+.1, A-.1)), ("cfb", (1.62, A-.1, A-T+.1, A-.1))):
        core.append(bx(n, a[0], a[1], 0, top-.07, a[2], a[3], "#7c5f45"))
    floor = [bx("floor", -A+.3, A-.3, 0, .07, -A+.3, A-.3, "#8f6c4c", .02), bx("sipapu", -.45, .45, .03, .2, -.5, .3, "#4a3526", .2, mode="sub"),
             bx("sill_step", .3, 1.6, 0, .2, A-.6, A+.05, SAND[2], .2), bx("step_out", .25, 1.65, 0, .1, A-.1, A+.45, SAND[1], .25)]
    lad = ladder("lad", (.55, .05, -.55), (1.78, 3.25, -.55), (0, 0, 1), .66, 9, LOGL, .075)
    about = "Mass: a square open kiva of coursed sandstone, corners bonded course by course, a doorway gap in the front with two stone steps, earth floor with a small pit. Added: a ladder leaning from the floor over the right wall (loose)."
    return about, tags("kiva", ["square kiva", "ceremonial chamber", "stone pit house", "ruin", "pueblo kiva"], {"Sandstone": M("sandstone"), "Earth": M("earth"), "Wood_ladder": M("log")},
                       setting=["town"], parts={"ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}), [L("Sandstone", [grp("stones", k), grp("core", core)], .95), L("Earth", floor, .95), L("Wood_ladder", lad, .82)]


@design("buildings/earth_house_grass")
def earth_house_grass():
    rn = random.Random(8); SO, SO2 = "#80603f", "#6f5236"; a, b, c = 2.7, 2.05, 2.5
    def cuts(): return [bx("passage", -.66, .66, -.5, 1.42, .9, 4, "#33241a", .04, mode="sub"), bx("entry", -.95, .95, -.5, 1.75, 2.02, 4, SO2, .1, mode="sub")]
    def dome(n, d, col, extra=()):
        return [ball(n, [0, -.05, -.1], [2*(a+d), 2*(b+d), 2*(c+d)], col), *[ball(f"{n}bump{i}", R([x, y, z]), R([s*.86+2*d, s*.56+2*d, s*.86+2*d]), col, blend=.55) for i, (x, y, z, s) in enumerate(extra)]]
    bumps = [(-1.5, .7, 1.1, 1.5), (1.6, .6, .8, 1.6), (-1.2, 1.3, -.9, 1.6), (.9, 1.45, -1.0, 1.5), (.0, 1.75, .25, 1.4), (-1.85, .3, -.5, 1.5), (1.8, .3, -1.0, 1.4)]
    apron = ball("apron", [0, -.02, .35], [6.4, .34, 6.2], SO2, blend=.25)
    mound = [grp("mound", [*dome("dome", 0, SO, bumps), apron, *cuts(), ground()])]
    region = [ball("top", [-.1, 2.4, -.4], [6.0, 3.3, 5.6], "#6f7a35")]+[ball(f"r{i}", R([x, y, z]), R([s, s*.9, s]), "#6f7a35") for i, (x, y, z, s) in enumerate(
        ((-1.7, .7, .9, 1.5), (1.7, .8, -.2, 1.6), (.3, .8, -2.0, 1.7)))]
    turf = [grp("turf", [*dome("shell", .07, "#6e7038", bumps), grp("where", region, mode="intersect"), grp("holes", cuts()+[bx("face", -1.15, 1.15, -1, 2.0, 1.75, 4, SO, .1, mode="sub")], mode="sub"), ground()])]
    def surf(x, z):
        u = 1-(x/(a+.07))**2-((z+.1)/(c+.07))**2
        return -.05+(b+.07)*math.sqrt(u) if u > 0 else None
    tufts = []; i = 0
    for gx in range(-7, 8):
        for gz in range(-7, 7):
            x, z = gx*.36+rn.uniform(-.14, .14), gz*.36+rn.uniform(-.14, .14); y = surf(x, z)
            if y is None or y < 1.0 or (abs(x) < 1.25 and z > 1.3) or rn.random() < .65: continue
            for j in range(2):
                dx, dz = rn.uniform(-.12, .12), rn.uniform(-.12, .12)
                tufts.append(rod(f"t{i}_{j}", (x+dx*.3, y-.08, z+dz*.3), (x+dx+x*.04, y+rn.uniform(.2, .34), z+dz+z*.04), .055, ["#8a9440", "#737c30", "#9a9a4c"][i % 3], .6, cone=.6)); i += 1
    wood = []
    for s in (-1, 1):
        wood += [rod(f"postf{s}", (s*.72, -.05, 2.22), (s*.72, 1.5, 2.22), .12, LOG, .15), rod(f"posti{s}", (s*.56, -.05, 1.95), (s*.56, 1.4, 1.95), .09, LOGL, .15),
                 rod(f"postb{s}", (s*.9, -.05, 2.05), (s*.9, 1.55, 2.05), .1, LOGD, .15)]
    wood += [rod("lintel1", (-1.22, 1.52, 2.18), (1.22, 1.54, 2.18), .14, LOGL, .12), rod("lintel2", (-1.14, 1.76, 2.04), (1.14, 1.74, 2.04), .13, LOG, .12),
             rod("beam_in", (-.8, 1.38, 1.9), (.8, 1.38, 1.9), .09, LOG, .12), rod("roofl", (-.85, 1.9, 2.0), (-.85, 1.72, .9), .09, LOGD), rod("roofr", (.85, 1.9, 2.0), (.85, 1.72, .9), .09, LOGD)]
    wood += [bx(f"back{i}", -.64+i*.256, -.64+(i+1)*.256-.02, 0, 1.4, .95, 1.05, ["#4e3624", "#43301f"][i % 2], .1) for i in range(5)]
    stones = []
    for s in (-1, 1):
        for j in range(4):
            z = 2.2+j*.45
            for i in range(4-j):
                stones.append(bx(f"st{s}{j}{i}", s*.98-.2+rn.uniform(-.03, .03), s*.98+.2+rn.uniform(-.03, .03), i*.22, i*.22+.21, z+.01+(i % 2)*.07, z+.43+(i % 2)*.07, SAND[rn.randrange(4)], .22))
    about = "Mass: a low earth mound over a pit house with a flat apron of soil. Cut: a timbered passage and an open entry ramp. Turf: a shell over the upper part with tufts of grass. Added: doubled log posts and lintels, plank back, stepped stone retaining walls."
    return about, tags("house", ["pit house", "earth lodge", "earth house", "sod house", "dugout", "mound dwelling"], {"Earth": H_("earth"), "Turf": H_("turf"), "Grass": M("grass"), "Wood": M("log"), "Stone": M("sandstone")},
                       setting=["camp", "home"]), [L("Earth", mound, .97), L("Turf", turf, .97), L("Grass", tufts, .95), L("Wood", wood, .85), L("Stone", stones, .95)]


# ---------------------------------------------------------------- tipis and lodges
class Cone:
    """Cone with its virtual apex at Ha, radius R0 at the ground."""
    def __init__(s, R0, Ha): s.R0, s.Ha = R0, Ha; s.al = math.degrees(math.atan2(R0, Ha))
    def r(s, y): return s.R0*(1-y/s.Ha)
    def lathe(s, n, y0, y1, d, c): return lathe(n, [0, 0, 0], [[max(.005, r4(s.r(y0+(y1-y0)*i/5)+d)), r4(y0+(y1-y0)*i/5)] for i in range(6)], c)
    def face(s, n, yaw, kids, **k):
        """Children in (across, up the slope, out) on the surface facing yaw (0 = +z)."""
        return grp(n, [grp("lean", kids, at=[0, 0, r4(s.R0)], rotate=[r4(-s.al), 0, 0])], rotate=[0, r4(yaw), 0], **k)
    def pt(s, yaw, y, d=0): q = s.r(y)+d; return (q*sin(yaw), y, q*cos(yaw))
    def hoop(s, n, y, d, r, c, seed, wob=.025, gap=None):
        rn = random.Random(seed); pts = []
        a0, a1 = (gap, 360-gap) if gap else (0, 360)
        m = 20
        for q in range(m+1):
            a = a0+(a1-a0)*q/m; yy = y+rn.uniform(-wob, wob)
            if q == m and not gap: pts.append(pts[0]); break
            pts.append((*s.pt(a, yy, d), r))
        return sm(n, pts, c)


def tri(n, w, h, c, top=.07, depth=1.2, y0=0.0, **k):
    """Triangular opening or plate, base w at y0, narrowing to 2*top at h."""
    a = math.degrees(math.atan2(w/2-top, h)); mx = (w/2+top)/2
    return grp(n, [box("gap", [0, r4(y0+h/2), 0], [r4(w), r4(h), depth], c),
                   box("side", R([mx+.5*cos(a), y0+h/2+.5*sin(a), 0]), [1, r4(h*2.2), depth+.2], c, rotate=[0, 0, r4(a)], mode="sub", mirror="x")], **k)


def tipi_poles(cn, n, Yc, seed, over=(.7, 1.35), r=.055, inset=.03, bend=.035, twist=.14, start=0.0):
    rn = random.Random(seed); out = []
    for i in range(n):
        a = start+360/n*(i+.5)+rn.uniform(-4, 4); f = cn.pt(a, 0, -inset); t = (twist*cos(a), Yc+rn.uniform(-.05, .05), -twist*sin(a))
        d = [t[j]-f[j] for j in range(3)]; ln = math.sqrt(sum(v*v for v in d)); k = 1+rn.uniform(*over)/ln
        rr = r*rn.uniform(.8, 1.2); pts = []
        for q, u in enumerate((-.04, .25, .5, .75, 1.0, (1+k)/2, k)):
            w = math.sin(math.pi*min(1, max(0, u)))*rn.uniform(-bend, bend)+rn.uniform(-.008, .008)
            pts.append((f[0]+d[0]*u+w*cos(a), max(f[1]+d[1]*u, -.03), f[2]+d[2]*u-w*sin(a), rr*(1.12-.34*min(1, max(0, u/k)))))
        out.append(sm(f"pole{i}", pts, POLE[i % 4]))
    return out


def lash_crown(y, r, turns=4, seed=1):
    rn = random.Random(seed)
    return [cyl(f"turn{i}", [0, r4(y+i*.085), 0], r4(r-.014*abs(i-turns/2+.5)+rn.uniform(-.008, .008)), .095, ROPE if i % 2 == 0 else "#a98a58", round=.6) for i in range(turns)]


def bark_sheets(cn, rows, n, seed, inner=.07):
    """Courses (y0, y1) of overlapping curved sheets round the cone."""
    rn = random.Random(seed); out = []
    for j, (y0, y1) in enumerate(rows):
        m = n[j]; step = 360/m; a0 = rn.uniform(0, step)
        for i in range(m):
            a = a0+i*step+rn.uniform(-5, 5); d = .012*(len(rows)-j)*.3+(.055 if i % 2 else .008)
            lo = y0+(rn.uniform(-.09, .09) if j else 0); hi = y1+rn.uniform(.0, .08)
            w = 2*(cn.r(lo)+d)*math.sin(math.radians(step/2))*1.1
            mid = (lo+hi)/2; col = BARK[(i*2+j+rn.randrange(2)) % len(BARK)]
            wedge = turn("wedge", a, [box("w", R([0, mid, cn.r(mid)]), R([w, hi-lo, cn.R0*1.1]), col, round=.02, rotate=[0, 0, r4(rn.uniform(-5, 5))])], mode="intersect")
            out.append(grp(f"sheet{j}_{i}", [cn.lathe("out", lo-.15, hi+.15, d, col), grp("in", [cn.lathe("i", lo-.3, hi+.3, d-inner, col)], mode="sub"), wedge]))
    return out


@design("buildings/tipi_bark")
def tipi_bark():
    cn = Cone(2.2, 4.75); rn = random.Random(12); YT = 3.95
    door = lambda: cn.face("door", 18, [tri("hole", 1.25, 1.75, "#3a291d", .1, 1.0)], mode="sub")
    sheets = bark_sheets(cn, [(0, 1.28), (1.18, 2.38), (2.28, 3.2), (3.1, YT)], [9, 8, 6, 5], 4)
    under = grp("under", [cn.lathe("u", 0, YT-.05, -.03, "#5a3f2c"), cn.lathe("ui", -.2, YT+.2, -.13, "#3a291d") | {"mode": "sub"}])
    bark = [grp("cover", [under, *sheets, door(), ground()])]
    flap = cn.face("flap", 46, [grp("leaf", [tri("t", .8, 1.55, BARK[2], .08, .06), rod("hem", (-.36, .06, .0), (-.05, 1.5, 0), .03, "#6d4e37", .5)], at=[.12, .02, .2], rotate=[0, -28, -4])])
    wood = tipi_poles(cn, 12, 4.02, 5, (1.05, 1.6), .058, .13, twist=.17)
    battens = [cn.hoop("h1", 1.15, .10, .045, POLE[2], 1, .05), cn.hoop("h2", 2.3, .10, .042, POLE[0], 2, .05), cn.hoop("h3", 3.15, .09, .038, POLE[1], 3, .03)]
    for i, a in enumerate((-22, 75, 105, 138, 176, 214, 252, 290, 328)):
        a += rn.uniform(-5, 5); top = rn.uniform(1.35, 2.5)
        battens.append(rod(f"stay{i}", cn.pt(a-3, -.03, .2), cn.pt(a+rn.uniform(-4, 4), top, .09), .045, POLE[i % 4], .4))
    outer = [grp("battens", [*battens, door()]), *wood]
    ties = lash_crown(3.92, .25, 4)
    for j, y in enumerate((1.15, 2.3, 3.15)):
        for i, a in enumerate((-22, 62, 138, 214, 290)):
            ties.append(turn(f"tie{j}{i}", a+j*17, [box("x", [0, r4(y), r4(cn.r(y)+.12)], [.07, .2, .07], ROPE_D, rotate=[r4(-cn.al), 0, 40], round=.5),
                                                  box("y", [0, r4(y), r4(cn.r(y)+.12)], [.07, .2, .07], ROPE_D, rotate=[r4(-cn.al), 0, -40], round=.5)]))
    about = "Mass: a cone of broad overlapping bark sheets in four courses. Cut: hollow, triangular doorway. Added: poles crossing above, three lashed hoop battens and leaning outside stays, a bark door flap folded aside."
    return about, tags("tipi", ["bark tipi", "bark lodge", "teepee", "wigwam", "conical lodge"], {"Bark": H_("bark"), "Bark_door": M("bark"), "Wood": M("log"), "Rope": M("rope")},
                       setting=["camp"], parts={"flap": {"layers": ["Bark_door"], "joint": "hinge", "pivot": R(cn.pt(38, 1.55, .08)), "axis": [1, 0, 0]}},
                       sockets={"smoke": {"for": "smoke", "at": [0, 4.1, 0], "size": .35}}), [L("Bark", bark, .95), L("Bark_door", [flap], .95), L("Wood", outer, .85), L("Rope", ties, .95)]


@design("buildings/tipi_frame")
def tipi_frame():
    cn = Cone(2.25, 4.9)
    wood = tipi_poles(cn, 13, 4.15, 9, (1.0, 1.6), .06, 0, .06, .10)
    rope = lash_crown(3.98, .27, 5, 2)+[sm("tail", [(.2, 4.05, .15, .035), (.32, 3.75, .25, .032), (.28, 3.3, .24, .03), (.36, 2.95, .3, .028)], ROPE)]
    about = "Mass: thirteen long bending poles of uneven thickness set in a circle, crossing near the top where a rope lashing binds them, one rope end hanging. Nothing else: the bare frame."
    return about, tags("frame", ["tipi frame", "tipi poles", "teepee frame", "pole frame", "lodge poles"], {"Wood": M("pine"), "Rope": M("rope")}, setting=["camp"]), [L("Wood", wood, .8), L("Rope", rope, .95)]


@design("buildings/tipi_white")
def tipi_white():
    cn = Cone(2.3, 5.15); N = 12; half = 15; YT = 4.3
    C, C2, CD = "#e4ded0", "#cfc7b4", "#57493a"
    def body(d, c, n="cover"):
        return grp(n, [cn.lathe("cone", -.2, YT, d-.05, c), grp("ridges", [grp("ridge", [rod("pr", (0, -.2, .2*cn.R0/cn.Ha-.02), (0, YT, -cn.R0*YT/cn.Ha-.02), .045+d, c, 0)], repeat=rad(N, cn.R0-.03))], rotate=[0, half, 0], blend=.07)])
    inner = cn.lathe("inside", -.3, YT+.3, -.14, CD) | {"mode": "sub"}
    door = lambda: cn.face("door", 0, [tri("hole", .95, 1.55, CD, .06, 1.0)], mode="sub")
    vent = cn.face("vent", 0, [tri("v", .2, 1.4, CD, .0, 1.0)])
    vent = grp("ventg", [box("gap", R([0, 4.3, .55]), [.34, 1.3, 1.0], CD, rotate=[r4(-cn.al), 0, 0])], mode="sub")
    seams = [box(f"seam{i}", [0, r4(y+5), 0], [20, 10, 20], C2, mode="seam", blend=.022, rotate=[r4(t), 0, r4(t/2)]) for i, (y, t) in enumerate(((1.15, 2), (2.35, -2)))]
    cover = grp("Cover", [body(0, C), inner, vent, *seams, door(), ground()])
    hem = cn.face("hem", 0, [tri("h", 1.14, 1.68, C2, .11, .1), grp("in", [tri("t", .93, 1.54, CD, .055, .5)], mode="sub"), box("strip", [0, 2.45, .02], [.26, 1.5, .09], C2, round=.3)])
    # smoke flaps laced shut: two folded leaves meeting on the front
    zf = lambda y: cn.r(y)
    leaves = []
    for h in (1, -1):
        leaf = grp("leaf", [box("p", [r4(h*.36), .72, 0], [.72, 1.6, .065], C, round=.1),
                            box("cut", R([h*(.72*cos(24))*1.0, .0, 0]), [.9, 3.4, .5], C, rotate=[0, 0, r4(-h*24)], mode="sub") if False else
                            box("below", R([h*(.04+.5*cos(26)+.3*sin(26)), .6-.5*sin(26), 0]), [1.0, 3.4, .6], C, rotate=[0, 0, r4(-h*26)], mode="sub"),
                            rod("hemt", (h*.02, 1.47, .02), (h*.7, 1.53, .02), .035, C2, .5)], at=[r4(h*.015), 0, 0], rotate=[0, r4(h*24), 0])
        leaves.append(leaf)
    flaps = grp("flaps", leaves, at=R([0, 3.55, zf(3.55)+.06]), rotate=[-6, 0, 0])
    flaps = grp("flaps", [box("tongue", R([0, 3.6, zf(3.6)+.01]), [.3, .7, .09], C2, round=.5, rotate=[r4(-cn.al), 0, 0]), flaps])
    poles = tipi_poles(cn, N, 4.3, 3, (.85, 1.35), .05, .10, .03, .11, 0)
    ears = [rod(f"ear{h}", (h*1.35, -.03, -1.9), (h*.66, 5.15, zf(3.55)+.33), .038, POLE[(h+1) % 4], .4) for h in (-1, 1)]
    pins = [cn.face("pins", 0, [box("pin", [0, r4(y), .055], [.4, .06, .06], POLE[1], round=.6) for y in (1.9, 2.15, 2.4, 2.65, 2.9, 3.15)])]
    pegs = [grp("peg", [rod("peg", (0, -.15, -.05), (0, .22, .12), .04, POLE[3], .4)], repeat=rad(N, cn.R0+.04))]
    rope = lash_crown(4.24, .17, 3, 4)+[cn.hoop("band1", 2.9, .045, .032, ROPE, 1, .012, gap=14), cn.hoop("band2", 3.04, .045, .032, ROPE, 2, .012, gap=14)]
    about = "Mass: a tall white canvas cone faceted by its poles. Cut: hollow, triangular doorway, the slit under the smoke flaps, stitched seams. Added: two smoke flaps folded shut on the front, lacing pins, pale hem, pegs, rope bands, poles crossing above."
    return about, tags("tipi", ["white tipi", "teepee", "tent", "canvas tipi", "plains lodge"], {"Canvas": H_("canvas"), "Wood": M("pine"), "Rope": M("rope")}, setting=["camp"],
                       sockets={"smoke": {"for": "smoke", "at": [0, 4.6, 0], "size": .3}}), [L("Canvas", [cover, hem, flaps], .9), L("Wood", [*poles, *pins, *pegs], .8), L("Rope", rope, .95)]


@design("buildings/lodge_conical_poles")
def lodge_conical_poles():
    cn = Cone(2.25, 3.9); rn = random.Random(14); YT = 3.3
    def door(c="#2f2118"): return turn("door", 22, [box("stem", [0, .55, 2.0], [1.05, 1.1, 1.7], c), cyl("arch", [0, 1.1, 2.0], .525, 1.7, c, axis="z")], mode="sub")
    core = [cn.lathe("core", 0, YT, -.04, "#6b4c33"), cn.lathe("in", -.3, YT+.3, -.2, "#2f2118") | {"mode": "sub"}]
    mats = []
    for i in range(56):
        a = i*360/56+rn.uniform(-1.5, 1.5); top = rn.uniform(2.6, YT)
        mats.append(rod(f"reed{i}", cn.pt(a, -.03, rn.uniform(-.01, .03)), cn.pt(a, top, -.015), rn.uniform(.055, .085), ["#80603f", "#93714b", "#72553a", "#9a7a52"][i % 4], .3))
    cover = [grp("cover", [*core, *mats, door(), ground()])]
    poles = tipi_poles(cn, 17, 3.45, 21, (.35, .85), .06, -.085, .02, .06)
    hoops = [cn.hoop("h1", 1.3, .17, .055, POLE[2], 4, .04), cn.hoop("h2", 2.35, .15, .048, POLE[0], 5, .035)]
    frm = turn("doorframe", 22, [sm("arch", [(x, y, cn.r(y)+.12 if y < 1 else cn.r(y)+.1, .075) for x, y in ((-.6, -.03), (-.6, .55), (-.55, 1.15), (-.33, 1.56), (0, 1.72), (.33, 1.56), (.55, 1.15), (.6, .55), (.6, -.03))], LOGL)])
    wood = [grp("frame", [*poles, *hoops, door()]), frm]
    ties = lash_crown(3.32, .23, 3, 6)+[turn(f"t{j}{i}", i*360/9+j*19, [box("x", R([0, y, cn.r(y)+.2]), [.09, .17, .09], ROPE_D, round=.6, rotate=[r4(-cn.al), 0, 35])]) for j, y in enumerate((1.3, 2.35)) for i in range(9)]
    about = "Mass: a broad low cone thatched with upright bundles of uneven height. Cut: hollow, arched doorway. Added: long outside poles crossing at the top, two lashed hoops, a bent sapling round the door."
    return about, tags("lodge", ["pole lodge", "conical lodge", "wickiup", "brush lodge", "thatched tipi"], {"Thatch": H_("thatch"), "Wood": M("log"), "Rope": M("rope")}, setting=["camp"],
                       sockets={"smoke": {"for": "smoke", "at": [0, 3.55, 0], "size": .3}}), [L("Thatch", cover, .97), L("Wood", wood, .85), L("Rope", ties, .95)]


@design("buildings/lodge_hide_dome")
def lodge_hide_dome():
    rn = random.Random(17); A, B = 2.05, 2.25
    HC = ["#8a5f3e", "#9a6c46", "#7b5236", "#c2a27a", "#a98259", "#cdb593"]
    def shell(n, d, c): return ball(n, [0, 0, 0], [2*(A+d), 2*(B+d), 2*(A+d)], c)
    def door(c="#2c1e15"): return turn("door", 30, [box("stem", [0, .55, 1.9], [1.1, 1.1, 1.6], c), cyl("arch", [0, 1.1, 1.9], .55, 1.6, c, axis="z")], mode="sub")
    def patch(n, az, el, w, h, roll, d, col):
        cut = turn("aim", az, [grp("tilt", [grp("shape", [box("s", [0, 0, 2.2], [r4(w), r4(h), 2.2], col, round=.0),
                              box("c1", [r4(w*.62), r4(h*.55), 2.2], [r4(w*.5), r4(h*.5), 2.6], col, rotate=[0, 0, r4(rn.uniform(30, 60))], mode="sub"),
                              box("c2", [r4(-w*.6), r4(-h*.6), 2.2], [r4(w*.5), r4(h*.45), 2.6], col, rotate=[0, 0, r4(rn.uniform(30, 60))], mode="sub"),
                              box("c3", [r4(rn.uniform(-.3, .3)*w), r4(-h*.56), 2.2], [r4(w*.28), r4(h*.18), 2.6], col, rotate=[0, 0, 45], mode="sub")], rotate=[0, 0, r4(roll)])], rotate=[r4(-el), 0, 0])], mode="intersect")
        return grp(n, [shell("o", d, col), shell("i", -.06, col) | {"mode": "sub"}, cut])
    patches = []; i = 0
    for el, m, w, h, d in ((6, 13, 1.2, 1.15, .035), (30, 11, 1.25, 1.1, .06), (53, 8, 1.2, 1.0, .085), (72, 5, 1.15, .9, .11)):
        for j in range(m):
            patches.append(patch(f"p{i}", j*360/m+rn.uniform(-8, 8)+el, el+rn.uniform(-4, 4), w*rn.uniform(.85, 1.15), h*rn.uniform(.85, 1.1), rn.uniform(-14, 14), d+(j % 2)*.014, HC[(i*5+rn.randrange(3)) % 6])); i += 1
    base = [shell("base", 0, "#6e4a31"), shell("in", -.16, "#2c1e15") | {"mode": "sub"}]
    hole = cyl("smokehole", [0, B+.1, 0], .42, .9, "#2c1e15", mode="sub")
    cover = [grp("cover", [*base, *patches, door(), hole, ground()])]
    collar = grp("collar", [cyl("o", [0, B-.02, 0], .56, .14, "#5d3c27", round=.5), cyl("i", [0, B-.02, 0], .42, .6, "#2c1e15", mode="sub")])
    frm = turn("doorframe", 30, [sm("arch", [(x, y, math.sqrt(max(.1, 1-(x/A)**2-(y/B)**2))*A+.09, .07) for x, y in ((-.62, -.02), (-.62, .55), (-.57, 1.15), (-.35, 1.6), (0, 1.78), (.35, 1.6), (.57, 1.15), (.62, .55), (.62, -.02))], POLE[2])])
    sticks = [frm]
    for i, a in enumerate((2, 58, 84, 118, 150, 186, 222, 258, 294, 328)):
        x, z = sin(a), cos(a)
        sticks.append(rod(f"stake{i}", (x*(A+.2), -.03, z*(A+.2)), (x*(A-.0), .95+rn.uniform(-.2, .25), z*(A-.0)), .05, POLE[i % 4], .4))
    about = "Mass: a domed lodge shell covered in overlapping hide patches of several browns. Cut: hollow, arched doorway, smoke hole with a hide collar. Added: bent door pole and pegging sticks round the hem."
    return about, tags("lodge", ["hide lodge", "domed lodge", "wigwam", "hide hut", "dome tent"], {"Leather": H_("rawhide"), "Wood": M("willow")}, setting=["camp"],
                       sockets={"smoke": {"for": "smoke", "at": [0, r4(B+.05), 0], "size": .6}}), [L("Leather", [*cover, collar], .9), L("Wood", sticks, .85)]


# ================================================================ PART 2
W = ["#8d6a4e", "#7f5d43", "#99775a", "#866449", "#a07e60"]
END, GAP = "#bd9a72", "#3b2a1d"
WM = lambda m="log": M(m)
def mirx(q):
    q = dict(q)
    for k in ("at", "from", "to"):
        if k in q: q[k] = [-q[k][0], q[k][1], q[k][2]]
    if "points" in q: q["points"] = [[-p[0], *p[1:]] for p in q["points"]]
    if "rotate" in q: q["rotate"] = [q["rotate"][0], -q["rotate"][1], -q["rotate"][2]]
    if "children" in q: q["children"] = [mirx(c) for c in q["children"]]
    return q
def mirz(q):
    q = dict(q)
    for k in ("at", "from", "to"):
        if k in q: q[k] = [q[k][0], q[k][1], -q[k][2]]
    if "points" in q: q["points"] = [[p[0], p[1], -p[2], *p[3:]] for p in q["points"]]
    if "rotate" in q: q["rotate"] = [-q["rotate"][0], -q["rotate"][1], q["rotate"][2]]
    if "children" in q: q["children"] = [mirz(c) for c in q["children"]]
    return q
def walls2(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def pole(n, a, b, r, seed, ends=False, rd=.15):
    rn = random.Random(seed); c = W[rn.randrange(5)]; out = [rod(n, a, b, r, c, rd)]
    if ends:
        d = [b[i]-a[i] for i in range(3)]; l = math.sqrt(sum(v*v for v in d)); u = [v/l for v in d]
        for i, (q, sg) in enumerate(((a, -1), (b, 1))):
            out.append(rod(f"{n}e{i}", [q[k]-sg*u[k]*.03 for k in range(3)], [q[k]+sg*u[k]*.012 for k in range(3)], r*.75, END, 0))
    return out
def lashing(n, c, r, axis="y", m=3):
    i = "xyz".index(axis); out = []
    for k in range(m):
        q = list(c); q[i] += (k-(m-1)/2)*.075
        out.append(cyl(f"{n}{k}", R(q), r4(r+.035), .08, ROPE if k % 2 == 0 else ROPE_D, axis=axis, round=.6))
    return out
def sticks(n, u0, u1, at, top, seed, axis="x", w=.17, th=.11, holes=(), y0=0.0):
    """Wall of upright split sticks from u0 to u1; top(u) gives each one's height; holes = (u0, u1, y0, y1)."""
    rn = random.Random(seed); m = max(1, round((u1-u0)/w)); q = (u1-u0)/m; out = []
    def put(nm, ua, ub, ya, yb, d, c, rd=.3):
        out.append(bx(nm, ua, ub, ya, yb, at-d/2, at+d/2, c, rd) if axis == "x" else bx(nm, at-d/2, at+d/2, ya, yb, ua, ub, c, rd))
    for i in range(m):
        a, b = u0+i*q, u0+(i+1)*q; um = (a+b)/2
        segs = [(y0, top(um)+rn.uniform(-.03, .03))]
        for h0, h1, v0, v1 in holes:
            if h0-.02 < um < h1+.02:
                segs = [s for ya, yb in segs for s in ((ya, min(yb, v0)), (max(ya, v1), yb)) if s[1]-s[0] > .06]
        for j, (ya, yb) in enumerate(segs):
            put(f"{n}{i}_{j}", a+.004, b-.004, ya, yb, th*(1 if i % 2 else .78), W[(i*3+rn.randrange(2)) % 5])
    return out
def roof_slats(n, x0, x1, half, ye, yr, seed, pitch=.19, r=.075, purlins=(.18, .52, .86), crossing=.0, bed=True):
    """Gable roof, ridge along x: split poles down each slope, purlin poles lashed on top."""
    rn = random.Random(seed); out = []; m = round((x1-x0)/pitch); q = (x1-x0)/m
    A = math.degrees(math.atan2(yr-ye, half)); ln = math.hypot(half, yr-ye)
    for sg in (1, -1):
        def P(x, t, up=0.0): return (x, ye+(yr-ye)*t+up*cos(A), sg*(half*(1-t)+up*sin(A)))
        for i in range(m):
            x = x0+(i+.5)*q
            out.append(rod(f"{n}s{sg}{i}", P(x, rn.uniform(-.05, .02), (i % 2)*.025), P(x+rn.uniform(-.02, .02), 1.0+rn.uniform(.0, crossing), (i % 2)*.025), r*rn.uniform(.85, 1.15), W[(i*3+rn.randrange(2)) % 5], .15))
        for j, t in enumerate(purlins):
            out += pole(f"{n}p{sg}{j}", P(x0-.14, t, r+.06), P(x1+.14, t, r+.06), .065, seed*7+j, True)
        if bed:
            out.append(box(f"{n}bed{sg}", R([(x0+x1)/2, (ye+yr)/2-.05*cos(A), sg*(half/2-.05*sin(A))]), R([x1-x0-.1, .07, ln-.08]), "#5a4230", rotate=[r4(sg*A), 0, 0]))
    out += pole(n+"ridge", (x0-.2, yr+.09, 0), (x1+.2, yr+.09, 0), .085, seed+3, True)
    return out
def plank_leaf(n, x, z, w, h, y0=0.0, seed=1, axis="x"):
    rn = random.Random(seed); out = []; m = 5
    def B(nm, a, b, ya, yb, d0, d1, c): out.append(bx(nm, a, b, ya, yb, z+d0, z+d1, c, .15) if axis == "x" else bx(nm, z+d0, z+d1, ya, yb, a, b, c, .15))
    for i in range(m):
        B(f"{n}{i}", x-w/2+i*w/m+.006, x-w/2+(i+1)*w/m-.006, y0+.02, y0+h-.02, -.035, .03+(i % 2)*.012, ["#7a5a40", "#6b4b33", "#85654a"][i % 3])
    for j, y in enumerate((.22, .76)): B(f"{n}l{j}", x-w/2+.02, x+w/2-.02, y0+h*y, y0+h*y+.12, .02, .09, "#54392a")
    return out
def hinge(x, z, layers=("Wood_door",)): return {"door": {"layers": list(layers), "joint": "hinge", "pivot": R([x, 0, z]), "axis": [0, 1, 0]}}
def logbox(n, hx, hz, y0, rows, r, seed, holes=(), over=.24, ends=True):
    """Notched log walls; holes = (face, u0, u1, y0, y1) with face 'front','back','left','right'."""
    rn = random.Random(seed); out = []; step = r*1.82
    for face, axis, at, half in (("front", "x", hz, hx), ("back", "x", -hz, hx), ("left", "z", -hx, hz), ("right", "z", hx, hz)):
        for i in range(rows):
            y = y0+r+i*step+(0 if axis == "x" else step/2)
            if axis == "z" and i == rows-1: y = y0+r+i*step+step*.35
            segs = [(-half-over-rn.uniform(0, .06), half+over+rn.uniform(0, .06))]
            for hf, a, b, v0, v1 in holes:
                if hf == face and v0-r*.6 < y < v1+r*.6:
                    segs = [s for u0, u1 in segs for s in ((u0, min(u1, a)), (max(u0, b), u1)) if s[1]-s[0] > .05]
            for j, (u0, u1) in enumerate(segs):
                P = (lambda u: (u, y, at)) if axis == "x" else (lambda u: (at, y, u))
                nm = f"{n}{face}{i}_{j}"; rr = r*rn.uniform(.93, 1.07)
                out.append(rod(nm, P(u0), P(u1), rr, W[(i*2+rn.randrange(3)) % 5], .15))
                for k, (u, sg) in enumerate(((u0, -1), (u1, 1))):
                    if ends and abs(u) > half+.1: out.append(rod(f"{nm}e{k}", P(u-sg*.03), P(u+sg*.012), rr*.74, END, 0))
    return out
def gable_logs(n, x, hz, y0, yr, r, seed):
    out = []; y = y0+r; i = 0
    while y < yr-r*1.2:
        u = hz*(1-(y-y0)/(yr-y0))
        out.append(rod(f"{n}{i}", (x, y, -u), (x, y, u), r, W[(i*2) % 5], .2)); y += r*1.82; i += 1
    return out


@design("buildings/shelter_ramada")
def shelter_ramada():
    X, Z, hf, hb = 1.84, 1.2, 2.5, 2.05; rn = random.Random(31)
    ytop = lambda z: hb+(hf-hb)*(z+Z)/(2*Z)
    wood, rope = [], []
    for i, (x, z) in enumerate(((-X, -Z), (0, -Z), (X, -Z), (-X, Z), (X, Z))):
        h = ytop(z); wood += pole(f"post{i}", (x, -.02, z), (x+rn.uniform(-.02, .02), h+.14, z), .095, i)
        rope += lashing(f"lp{i}", (x, h-.04, z), .095)
    for i, z in enumerate((-Z, Z)): wood += pole(f"plate{i}", (-X-.35, ytop(z), z+.11), (X+.35, ytop(z), z+.11), .085, 40+i, True)
    for i, x in enumerate((-X, 0, X)):
        wood += pole(f"raft{i}", (x+.1, ytop(-Z-.3)+.12, -Z-.3), (x+.1, ytop(Z+.35)+.12, Z+.35), .075, 50+i, True)
    for i, x in enumerate((-X, X)):
        for j, z in enumerate((-Z, Z)):
            wood += pole(f"brace{i}{j}", (x, ytop(z)-.6, z), (x+(.55 if x < 0 else -.55), ytop(z)-.04, z), .055, 60+i*2+j)
    for i in range(10):
        z = -Z-.28+i*(2*Z+.6)/9
        a, b = -X-.35-rn.uniform(0, .2), X+.35+rn.uniform(0, .2)
        wood += pole(f"lat{i}", (a, ytop(z)+.22, z+rn.uniform(-.03, .03)), (b, ytop(z)+.22+rn.uniform(-.02, .02), z+rn.uniform(-.03, .03)), .055, 70+i, True)
    for i in range(14):
        x = -X-.2+i*(2*X+.4)/13
        wood.append(rod(f"top{i}", (x+rn.uniform(-.05, .05), ytop(-Z-.35)+.31, -Z-.35-rn.uniform(0, .1)), (x+rn.uniform(-.08, .08), ytop(Z+.4)+.31, Z+.4+rn.uniform(0, .12)), .05, W[i % 5], .2))
    back = sticks("back", -X+.08, .0, -Z, lambda u: hb-.1, 5) + sticks("back2", .08, X-.08, -Z, lambda u: hb-.1, 6)
    side = sticks("side", -Z+.08, Z-.08, -X, lambda z: ytop(z)-.1, 7, "z")
    for y in (.45, 1.45):
        wood += pole(f"rb{y}", (-X, y, -Z+.1), (X, y, -Z+.1), .06, int(y*10))+pole(f"rs{y}", (-X+.1, y, -Z), (-X+.1, y, Z), .06, int(y*10)+1)+pole(f"ro{y}", (-X-.1, y, -Z), (-X-.1, y, Z), .06, int(y*10)+2)
    wood += pole("rail", (X, .85, -Z-.15), (X, .85, Z+.2), .085, 90, True)
    wrapd = [rod("roll", (X, .85, -Z+.35), (X, .85, Z-.35), .13, "#a88660", .5), rod("sash1", (X, .85, -.45), (X, .85, -.35), .145, "#6f5136", .3), rod("sash2", (X, .85, .35), (X, .85, .45), .145, "#6f5136", .3)]
    for j, z in enumerate((-Z, Z)): rope += lashing(f"lr{j}", (X, .85, z), .11)
    about = "Mass: an open lean-to on five posts, roof falling to the back. Walls of split upright sticks at the back and one side with rails. Roof: rafters, cross poles and loose sticks laid over them. Added: lashings, braces, a rail on the open side with a rolled hide on it."
    return about, tags("shelter", ["ramada", "lean-to", "shade shelter", "arbor", "sun shade"], {"Wood": WM(), "Rope": M("rope"), "Leather": M("rawhide")}, setting=["camp"]), [L("Wood", [*wood, *back, *side], .86), L("Rope", rope, .95), L("Leather", wrapd, .9)]


@design("buildings/frame_longhouse")
def frame_longhouse():
    xs = [-3.0, -1.0, 1.0, 3.0]; Z, h, yr = 1.6, 2.2, 3.75; wood, rope = [], []
    for i, x in enumerate(xs):
        for s in (-1, 1):
            wood += pole(f"post{i}{s}", (x, -.02, s*Z), (x, h+.1, s*Z), .11, i*2+s+3)
            rope += lashing(f"l{i}{s}", (x, h-.12, s*Z), .11, "y", 4)
            d = .62   # rafters run past the ridge and cross
            top = (x-s*.09, h+.05+(yr-h-.05)*1.2, -s*Z*.2); foot = (x-s*.09, h+.05-(yr-h)*.14, s*Z*1.14)
            wood += pole(f"raft{i}{s}", foot, top, .085, 20+i*2+s, True)
            for k in (-1, 1): rope.append(rod(f"x{i}{s}{k}", (x-.14, h+.1-.17*k, s*(Z+.13)), (x+.14, h+.1+.17*k, s*(Z+.13)), .03, ROPE, .8))
        wood += pole(f"tie{i}", (x+.1, h-.08, -Z-.2), (x+.1, h-.08, Z+.2), .08, 60+i, True)
        rope += [cyl(f"rl{i}{k}", [x, r4(yr-.02+k*.08), 0], r4(.19-.01*k), .085, ROPE if k % 2 == 0 else ROPE_D, round=.6) for k in range(2)]
    for s in (-1, 1): wood += pole(f"plate{s}", (-3.45, h+.07, s*(Z+.04)), (3.45, h+.07, s*(Z+.04)), .095, 70+s, True)
    wood += pole("ridge", (-3.45, yr, 0), (3.45, yr, 0), .1, 80, True)
    for i, x in enumerate((-3.0, 3.0)):
        for s in (-1, 1): wood += pole(f"knee{i}{s}", (x, h-.75, s*Z), (x+(.7 if x < 0 else -.7), h+.02, s*Z), .06, 90+i+s)
    about = "Mass: the bare frame of a longhouse: two rows of four posts, wall plates and tie beams, four rafter pairs crossing above the ridge pole, corner braces, every joint lashed with cord."
    return about, tags("frame", ["longhouse frame", "timber frame", "house frame", "pole frame", "unfinished house"], {"Wood": WM(), "Rope": M("rope")}, setting=["home"]), [L("Wood", wood, .85), L("Rope", rope, .95)]


@design("buildings/house_bark_gabled")
def house_bark_gabled():
    X, Z, h, yr = 3.0, 1.85, 2.05, 3.45; wood = []
    door_h = (-.1, .95, 0, 1.75); win = (1.65, 2.3, 1.05, 1.6); gdoor = (-.55, .45, 0, 1.75)
    top_g = lambda u: h+(yr-h)*max(0, 1-abs(u)/(Z+.08))-.02
    wood += sticks("f", -X, X, Z, lambda u: h+.02, 1, holes=(door_h, win))
    wood += sticks("b", -X, X, -Z, lambda u: h+.02, 2)
    wood += sticks("l", -Z+.05, Z-.05, -X, top_g, 3, "z", holes=(gdoor,))
    wood += sticks("r", -Z+.05, Z-.05, X, top_g, 4, "z")
    for x in (-X, X):
        for z in (-Z, Z): wood += pole(f"corner{x}{z}", (x, -.02, z), (x, h+.08, z), .11, int(x+z*3)+20)
    for j, y in enumerate((.62, 1.78)):
        for z in (-Z, Z):
            zz = z+(.09 if z > 0 else -.09)
            if z > 0 and j == 0: wood += pole(f"r{j}a", (-X-.1, y, zz), (-.18, y, zz), .055, 30)+pole(f"r{j}b", (1.03, y, zz), (X+.1, y, zz), .055, 31)
            else: wood += pole(f"r{j}{z}", (-X-.1, y if j == 0 or z < 0 else 1.86, zz), (X+.1, y if j == 0 or z < 0 else 1.86, zz), .055, 32+j)
        wood += pole(f"sr{j}", (X+.09, y+.05, -Z-.1), (X+.09, y+.05, Z+.1), .055, 34+j)
        if j == 0: wood += pole("sla", (-X-.09, y, -Z-.1), (-X-.09, y, -.62), .055, 36)+pole("slb", (-X-.09, y, .52), (-X-.09, y, Z+.1), .055, 37)
        else: wood += pole("slt", (-X-.09, 1.87, -Z-.1), (-X-.09, 1.87, Z+.1), .055, 38)
    for i, x in enumerate((-1.5, .0, 1.2, 2.55)):
        if i != 1: wood += pole(f"stud{i}", (x-(.22 if i == 0 else 0), 0, Z+.09), (x-(.22 if i == 0 else 0), h, Z+.09), .055, 40+i)
    for n, (u0, u1) in (("g", (-.55, .45)),):
        for k, u in enumerate((u0-.04, u1+.04)): wood.append(rod(f"jamb{n}{k}", (-X-.04, 0, u), (-X-.04, 1.8, u), .075, "#6d4e37", .2))
        wood.append(rod("glintel", (-X-.04, 1.81, u0-.15), (-X-.04, 1.81, u1+.15), .085, "#6d4e37", .2))
    wood += [bx("wsill", 1.58, 2.37, .98, 1.08, Z-.06, Z+.12, "#6d4e37", .2), bx("wlintel", 1.58, 2.37, 1.58, 1.7, Z-.06, Z+.12, "#6d4e37", .2),
             bx("wj1", 1.6, 1.7, 1.05, 1.6, Z-.06, Z+.1, "#6d4e37", .2), bx("wj2", 2.25, 2.35, 1.05, 1.6, Z-.06, Z+.1, "#6d4e37", .2),
             bx("dlintel", -.22, 1.07, 1.74, 1.86, Z-.05, Z+.13, "#6d4e37", .2), bx("floor", -X+.1, X-.1, 0, .04, -Z+.1, Z-.1, "#3f2e21")]
    leaf = plank_leaf("leaf", .425, Z+.02, 1.05, 1.74, seed=3)
    roof = roof_slats("roof", -X-.25, X+.25, Z+.38, h-.12, yr, 9)
    about = "Mass: a long gabled house walled with upright split bark-slab sticks held by horizontal poles. Cut: open doorway in the gable end, side door and window. Roof: split poles down both slopes under lashed purlins and a ridge pole."
    return about, tags("house", ["bark house", "gabled house", "longhouse", "plank house", "lodge", "wooden house"], {"Wood": WM(), "Bark": M("bark"), "Wood_door": M("pine")}, parts=hinge(.1, Z+.02), setting=["home", "town"]), \
        [L("Wood", [mirx(q) for q in wood], .88), L("Bark", roof, .93), L("Wood_door", [mirx(q) for q in leaf], .85)]


@design("buildings/cabin_log")
def cabin_log():
    X, Z, r = 2.25, 1.7, .15; rows = 8; h = r+rows*r*1.82; yr = h+1.45
    holes = [("left", -.55, .5, 0, 1.85), ("front", .35, 1.15, 1.0, 1.62)]
    wood = logbox("log", X, Z, 0, rows, r, 4, holes)
    wood += gable_logs("gl", -X, Z-.05, h, yr-.05, .13, 1)+gable_logs("gr", X, Z-.05, h, yr-.05, .13, 2)
    def fr(n, face_x, u0, u1, y0, y1): return [bx(n+"l", face_x-.2, face_x+.2, y1, y1+.13, u0-.14, u1+.14, "#6d4e37", .2), bx(n+"j1", face_x-.19, face_x+.19, y0, y1, u0-.11, u0+.02, "#6d4e37", .2), bx(n+"j2", face_x-.19, face_x+.19, y0, y1, u1-.02, u1+.11, "#6d4e37", .2)]
    wood += fr("door", -X, -.55, .5, 0, 1.82)
    wood += [bx("wl", .23, 1.27, 1.6, 1.73, Z-.2, Z+.2, "#6d4e37", .2), bx("ws", .25, 1.25, .9, 1.02, Z-.2, Z+.21, "#6d4e37", .2), bx("wj1", .25, .38, 1.0, 1.62, Z-.19, Z+.19, "#6d4e37", .2),
             bx("wj2", 1.12, 1.25, 1.0, 1.62, Z-.19, Z+.19, "#6d4e37", .2), bx("wback", .3, 1.2, .98, 1.64, Z-.24, Z-.14, "#231910"), bx("floor", -X+.1, X-.1, 0, .05, -Z+.1, Z-.1, "#3f2e21")]
    leaf = plank_leaf("leaf", -.025, -X-.02, 1.02, 1.82, seed=5, axis="z")
    for q in leaf: q["at"][0] = r4(2*(-X-.02)-q["at"][0])   # ledges to the outside
    roof = roof_slats("roof", -X-.32, X+.32, Z+.42, h-.16, yr, 13, .2, .08, (.14, .42, .7), crossing=.1)
    about = "Mass: eight courses of notched logs with crossing ends at every corner, log gables. Cut: a door in one gable end and a window in the long wall, framed with squared timber. Roof: split poles under lashed purlins and ridge pole. Plank door on its own layer."
    return about, tags("cabin", ["log cabin", "log house", "hut", "lodge", "frontier cabin"], {"Wood": WM(), "Roof": M("lumber"), "Wood_door": M("pine")} if False else {"Wood": WM(), "Lumber": M("lumber"), "Wood_door": M("pine")},
                       parts=hinge(X+.02, -.55), setting=["home", "camp"]), [L("Wood", [mirx(q) for q in wood], .86), L("Lumber", roof, .9), L("Wood_door", [mirx(q) for q in leaf], .85)]


def raised(X, Z, floor, rows, r, seed, door, posts_x=None):
    """Posts, floor platform and log box; -> wood, wall top."""
    wood = []
    for i, x in enumerate((-X+.12, X-.12)):
        for j, z in enumerate((-Z+.12, Z-.12)):
            wood += pole(f"post{i}{j}", (x, -.02, z), (x, floor, z), .13, seed+i*2+j)
    for i, z in enumerate((-Z+.12, Z-.12)): wood += pole(f"sill{i}", (-X-.38, floor-.16, z), (X+.38, floor-.16, z), .11, seed+9+i, True)
    for i, x in enumerate((-X+.02, -.1, X-.02)): wood += pole(f"joist{i}", (x, floor-.02, -Z-.3), (x, floor-.02, Z+.34), .09, seed+12+i, True)
    wood.append(bx("floor", -X+.04, X-.04, floor, floor+.11, -Z+.04, Z+.2, "#7a5a40", .1))
    y0 = floor+.08; h = y0+r+rows*r*1.82
    wood += logbox("log", X, Z, y0, rows, r, seed+1, [("front", door[0], door[1], y0+door[2], y0+door[3])], over=.2)
    wood += [bx("dl", door[0]-.12, door[1]+.12, y0+door[3], y0+door[3]+.11, Z-.15, Z+.17, "#6d4e37", .2), bx("dj1", door[0]-.1, door[0]+.02, y0, y0+door[3], Z-.15, Z+.16, "#6d4e37", .2),
             bx("dj2", door[1]-.02, door[1]+.1, y0, y0+door[3], Z-.15, Z+.16, "#6d4e37", .2), bx("inner", -X+.08, X-.08, y0, h-.1, -Z+.08, Z-.2, "#2a1e14")]
    return wood, h
def ladder_part(a, b, w, n=6): return ladder("lad", a, b, (1, 0, 0), w, n, "#a07e60", .06), {"ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}


@design("buildings/cache_raised")
def cache_raised():
    X, Z, floor = 1.25, 1.0, 1.55
    wood, h = raised(X, Z, floor, 6, .12, 3, (-.1, .7, 0, 1.05))
    yr = h+.95
    for s, x in ((0, -X), (1, X)):
        wood += sticks(f"gab{s}", -Z+.05, Z-.05, x, lambda u: h+(yr-h)*max(0, 1-abs(u)/(Z+.06))-.04, 8+s, "z", .2, .09, y0=h-.1)
    roof = roof_slats("roof", -X-.32, X+.32, Z+.38, h-.14, yr, 6, .19, .08, (), bed=True)
    lad, part = ladder_part((.3, .02, Z+1.05), (.3, floor+.42, Z+.14), .58)
    about = "Mass: a small notched-log store on four posts over a floor on sills and joists, plank gables. Cut: a doorway in the long side. Roof: split planks on both slopes with a ridge pole. Added: a loose ladder up to the door."
    return about, tags("cache", ["food cache", "raised storehouse", "bear cache", "stilt hut", "log storehouse"], {"Wood": WM(), "Lumber": M("lumber"), "Wood_ladder": M("log")}, parts=part, setting=["camp"]), \
        [L("Wood", wood, .86), L("Lumber", roof, .9), L("Wood_ladder", lad, .82)]


@design("buildings/granary_thatched")
def granary_thatched():
    X, Z, floor = 1.45, 1.05, 1.3
    wood, h = raised(X, Z, floor, 6, .12, 23, (-.4, .42, 0, 1.15))
    yr = h+1.15; half, ye = Z+.55, h-.2
    for x in (-X+.3, -.55, .57, X-.3): wood += pole(f"stud{x}", (x, floor, Z+.14), (x, h, Z+.14), .07, int(x*9)+40)
    for s, x in ((0, -X), (1, X)):
        wood += sticks(f"gab{s}", -Z+.05, Z-.05, x, lambda u: h+(yr-h)*max(0, 1-abs(u)/(Z+.06))-.08, 28+s, "z", .2, .09, y0=h-.1)
    A = math.degrees(math.atan2(yr-ye, half)); ln = math.hypot(half, yr-ye); rn = random.Random(33)
    TH = ["#c3a266", "#b08f55", "#d0b274", "#a58549"]; x0, x1 = -X-.45, X+.45; straw = []
    for sg in (1, -1):
        def P(x, t, up): return (x, ye+(yr-ye)*t+up*cos(A), sg*(half*(1-t)+up*sin(A)))
        straw.append(box(f"slab{sg}", R([0, (ye+yr)/2+.02, sg*(half/2+.02)]), R([x1-x0-.06, .2, ln+.02]), TH[1], round=.7, rotate=[r4(sg*A), 0, 0]))
        for row, (t0, t1) in enumerate(((-.1, .36), (.24, .7), (.6, 1.02))):
            x = x0+.04; i = 0
            while x < x1:
                straw.append(rod(f"st{sg}{row}_{i}", P(x+rn.uniform(-.04, .04), t0+rn.uniform(-.07, .06), .13+row*.035), P(x+rn.uniform(-.05, .05), t1, .09+row*.035), rn.uniform(.045, .065), TH[rn.randrange(4)], .8))
                straw.append(rod(f"sh{sg}{row}_{i}", P(x+.04, t0+rn.uniform(-.16, -.02), .1+row*.035), P(x+rn.uniform(-.1, .1), t0+rn.uniform(.16, .26), .16+row*.035), .04, TH[rn.randrange(4)], .9))
                x += .28; i += 1
    ridge = [rod("cap", (x0-.02, yr+.14, 0), (x1+.02, yr+.14, 0), .17, TH[2], .6)]
    bind = []
    for sg in (1, -1):
        bind += pole(f"bind{sg}", (x0-.05, ye+(yr-ye)*.64+.28*cos(A), sg*(half*.36+.28*sin(A))), (x1+.05, ye+(yr-ye)*.64+.28*cos(A), sg*(half*.36+.28*sin(A))), .055, 66+sg, True)
    lad, part = ladder_part((.05, .02, Z+1.05), (.05, floor+.38, Z+.18), .6, 5)
    about = "Mass: a log-walled granary on four posts with upright poles. Cut: a wide doorway in the long side. Roof: a thick thatch with three ragged courses of straw, a rounded ridge and binding poles, plank gables below. Added: a loose ladder."
    return about, tags("granary", ["thatched granary", "raised granary", "storehouse", "corn crib", "stilt hut"], {"Wood": WM(), "Thatch": H_("thatch"), "Wood_ladder": M("log")}, parts=part, setting=["home", "camp"]), \
        [L("Wood", [*wood, *bind], .86), L("Thatch", [*straw, *ridge], .97), L("Wood_ladder", lad, .82)]


@design("buildings/house_adobe_cube")
def house_adobe_cube():
    X, Z, H = 2.0, 2.0, 3.0; holes, wood = [], []
    for n, u, y, f, o, ax in (("wl", -.2, 1.4, -X, -1, "x"), ("wb", .0, 1.4, -Z, -1, "z")):
        c, w = window(n, u, y, f, o, ax, .52, .56); holes.append(c); wood += w
    dc, dw, leaf, part = doorway("door", .3, Z, .96, 1.85); holes.append(dc); wood += dw
    wood.append(vigas("vf", [(x, 2.33+.02*(i % 2)) for i, x in enumerate((-1.4, -.7, 0, .7, 1.4))], "z", Z, 1, 41, .1))
    wood.append(vigas("vl", [(z, 2.33-.04*(i % 2)) for i, z in enumerate((-1.4, -.7, 0, .7, 1.4))], "x", -X, -1, 42, .1))
    wood.append(vigas("vb", [(x, 2.33) for x in (-1.1, 0, 1.1)], "z", -Z, -1, 43, .1))
    step = bx("step", -.35, .95, 0, .12, Z-.2, Z+.48, "#8d6a4e", .25)
    mud = [grp("house", [adobe("block", -X, X, -Z, Z, H, 51, lumps=4), roofcut("roof", -X, X, -Z, Z, H, .3, .32), *holes, box("foot", [0, .1, 0], [2*X+.1, .36, 2*Z+.1], AD2, round=.3, blend=.08), 
                          bx("footcut", -.2, .8, -.3, .5, Z-.3, Z+.5, AD2, 0, mode="sub"), ground()])]
    about = "Mass: a single cubic adobe room with soft rounded edges on a slightly thicker foot. Cut: flat roof sunk behind a parapet, doorway and two small windows. Added: viga ends on three sides, a plank door on its own layer, a wooden step."
    return about, tags("house", ["adobe house", "one room house", "pueblo room", "adobe hut", "cube house"], {"Adobe": H_("adobe"), "Wood": M("log"), "Wood_door": M("pine")}, parts=part, setting=["home", "town"]), \
        [L("Adobe", mud, .95), L("Wood", [*wood, step], .82), L("Wood_door", leaf, .82)]


@design("buildings/house_stone_small")
def house_stone_small():
    # built with the ridge along x and the door in the +x gable, then turned to face +z
    X, Z, h, yr, T = 1.8, 1.6, 2.1, 3.3, .34; rh = .3; rn = random.Random(61); st, core = [], []
    door = (-.52, .52, 0, 1.75); win = (-.3, .25, 1.05, 1.55)
    def wall(n, axis, at, u0, u1, hole=None, gab=False):
        j = 0; y = 0.0
        while y < (yr-.15 if gab else h-.05):
            a, b = u0, u1
            if y >= h-.01:
                half = Z*(1-(y+rh*.5-h)/(yr-h)); a, b = -half, half
            elif j % 2 and axis == "x": a, b = u0+T*.9, u1-T*.9
            segs = [(a, b)]
            if hole and hole[2] < y+rh*.6 and y+rh*.4 < hole[3]:
                segs = [s for p, q in segs for s in ((p, min(q, hole[0])), (max(p, hole[1]), q)) if s[1]-s[0] > .1]
            for k, (p, q) in enumerate(segs):
                m = max(1, round((q-p)/.82)); ws = [rn.uniform(.7, 1.3) for _ in range(m)]; f = (q-p)/sum(ws); u = p
                for i, w in enumerate(ws):
                    w *= f; d = rn.uniform(-.025, .025); c = SAND[rn.randrange(4)]
                    args = (u+.012, u+w-.012, y+.008, y+rh-.008+rn.uniform(-.015, .012), at-T/2+d, at+T/2+d)
                    st.append(bx(f"{n}{j}_{k}_{i}", *args, c, .18) if axis == "x" else bx(f"{n}{j}_{k}_{i}", args[4], args[5], args[2], args[3], args[0], args[1], c, .18))
                    u += w
            y += rh; j += 1
    wall("front", "x", Z-T/2, -X, X, win); wall("back", "x", -Z+T/2, -X, X)
    wall("gdoor", "z", X-T/2, -Z, Z, door, True); wall("gback", "z", -X+T/2, -Z, Z, None, True)
    core += [bx("cf", -X+.1, win[0]-.05, 0, h-.1, Z-T+.07, Z-.1, "#76593f"), bx("cf2", win[1]+.05, X-.1, 0, h-.1, Z-T+.07, Z-.1, "#76593f"), bx("cf3", win[0]-.1, win[1]+.1, 0, 1.0, Z-T+.07, Z-.1, "#76593f"),
             bx("cf4", win[0]-.1, win[1]+.1, 1.6, h-.1, Z-T+.07, Z-.1, "#76593f"), bx("cb", -X+.1, X-.1, 0, h-.1, -Z+.1, -Z+T-.07, "#76593f"),
             bx("cl", -X+.1, -X+T-.07, 0, h-.1, -Z+.1, Z-.1, "#76593f"), bx("cr1", X-T+.07, X-.1, 0, h-.1, -Z+.1, -.56, "#76593f"), bx("cr2", X-T+.07, X-.1, 0, h-.1, .56, Z-.1, "#76593f"),
             bx("cr3", X-T+.07, X-.1, 1.8, h-.1, -.6, .6, "#76593f"), bx("dirt", -X+.2, X-.05, 0, .05, -Z+.2, Z-.2, "#4a3527"),
             bx("dark", X-T-.28, X-T-.2, 0, 1.95, -Z+T-.1, Z-T+.1, "#24190f"), bx("darkw", -.45, .4, .95, 1.65, Z-T-.14, Z-T-.06, "#24190f")]
    for s, x in ((1, X-T/2), (-1, -X+T/2)):
        core.append(grp(f"gcore{s}", [bx("c", x-.07, x+.07, h-.1, yr-.1, -Z, Z, "#76593f"),
                                      grp("cut", [bx("k", x-.5, x+.5, 0, 3, -5, 0, "#76593f")], at=[0, 0, 0]) if False else box("k", R([x, h+1.0, 0]), [.6, .01, .01], "#76593f", mode="sub")]) if False else
                    grp(f"gcore{s}", [box("tri", R([x, h, 0]), R([.14, (yr-h)*1.25, (yr-h)*1.25]), "#76593f", rotate=[45, 0, 0]), box("low", R([x, h-1.2, 0]), [1, 2.2, 6], "#76593f", mode="sub")]))
    wood = [bx("lintel", X-T-.04, X+.1, 1.77, 1.97, -.82, .82, "#6d4e37", .2), bx("wlin", win[0]-.14, win[1]+.14, 1.55, 1.68, Z-T, Z+.05, "#6d4e37", .2), bx("wsill", win[0]-.08, win[1]+.08, .98, 1.08, Z-T, Z+.05, "#6d4e37", .2)]
    for s in (-1, 1): wood += pole(f"verge{s}", (X+.12, h-.12, s*(Z+.1)), (X+.12, yr+.0, 0), .07, 63+s)+pole(f"vergeb{s}", (-X-.12, h-.12, s*(Z+.1)), (-X-.12, yr+.0, 0), .07, 65+s)
    roof = roof_slats("roof", -X-.32, X+.32, Z+.4, h-.12, yr+.08, 62, .15, .06, (.3, .72), crossing=.1)
    turned = lambda kids: [grp("turned", kids, rotate=[0, -90, 0])]
    about = "Mass: a small gabled house of coursed, uneven stone blocks. Cut: door in one gable end under a timber lintel, small window in a long wall. Roof: split bark-covered poles under lashed cross poles, sticks standing past the ridge."
    return about, tags("house", ["stone house", "stone hut", "cottage", "small house", "cabin"], {"Sandstone": M("sandstone"), "Wood": WM(), "Bark": M("bark")}, setting=["home"]), \
        [L("Sandstone", turned([mirz(q) for q in [grp("stones", st), *core]]), .95), L("Wood", turned([mirz(q) for q in wood]), .85), L("Bark", turned(roof), .93)]


# ---------------------------------------------------------------- gates
def stake(n, x, h, r, seed, z=0.0):
    rn = random.Random(seed); c = W[rn.randrange(5)]; tip = r*2.3
    return [rod(n, (x, -.02, z), (x, h-tip, z), r, c, .08), lathe(n+"tip", R([x, h-tip/2, z]), [[r4(r*1.04), r4(-tip/2-.01)], [r4(r*.66), 0], [.012, r4(tip/2)]], "#a98964")]


@design("gates/gate_palisade_na")
def gate_palisade_na():
    X = 3.0; rn = random.Random(71); wood, leafs, rope = [], [[], []], []
    for s in (-1, 1):
        pitch = .245; x = 1.24
        for i in range(7):
            wood += stake(f"s{s}{i}", s*(x+i*pitch), rn.uniform(2.28, 2.55), .118, i*5+s+9, rn.uniform(-.015, .015))
        wood += stake(f"end{s}", s*(X-.13), 2.85, .13, 80+s)
        wood += stake(f"gp{s}", s*1.0, 3.35, .17, 90+s)
        for y in (.55, 1.75):
            for z in (-.16, .16):
                wood.append(bx(f"rail{s}{y}{z}", min(s*1.0, s*X), max(s*1.0, s*X), y-.07, y+.07, z-.06, z+.06, "#7a583e", .25))
            rope += lashing(f"l{s}{y}", (s*1.0, y, 0), .2, "y", 2)
    wood += pole("lintel", (-1.14, 2.78, 0), (1.14, 2.78, 0), .12, 95, False)
    rope += lashing("tl", (-1.0, 2.78, 0), .19, "y", 3)+lashing("tr", (1.0, 2.78, 0), .19, "y", 3)
    for k, s in enumerate((-1, 1)):
        g = leafs[k]; a, b = sorted((s*.02, s*.86))
        for i in range(5):
            x = a+(b-a)*(i+.5)/5; top = 2.18+.12*(1-abs(x)/.86)+rn.uniform(-.03, .03)
            g.append(bx(f"p{s}{i}", x-.078, x+.078, .14, top, -.055, .055, ["#8d6a4e", "#7f5d43", "#99775a"][i % 3], .25))
        for j, y in enumerate((.45, 1.85)): g.append(bx(f"r{s}{j}", a, b, y-.065, y+.065, .03, .14, "#6d4e37", .2))
        g.append(rod(f"d{s}", (a+.04, .48, .1), (b-.04, 1.82, .1), .055, "#6d4e37", .2))
        for j, y in enumerate((.45, 1.85)): g.append(bx(f"h{s}{j}", min(s*.8, s*.9), max(s*.8, s*.9), y-.04, y+.04, -.06, .06, "#54392a", .2))
    parts = {"left_leaf": {"layers": ["Wood_left"], "joint": "hinge", "pivot": [-.86, 0, 0], "axis": [0, 1, 0]}, "right_leaf": {"layers": ["Wood_right"], "joint": "hinge", "pivot": [.86, 0, 0], "axis": [0, 1, 0]}}
    about = "Mass: a stockade of sharpened logs with two rails on each face, two tall gate posts joined by a lashed lintel, a two-leaf braced plank gate. Ends stop square at x +-3 for the wall sockets."
    return about, tags("gate", ["palisade gate", "stockade gate", "fort gate", "wooden gate", "village gate"], {"Wood": WM(), "Rope": M("rope"), "Wood_left": WM("lumber"), "Wood_right": WM("lumber")}, parts=parts, sockets=walls2(X), setting=["camp", "town"]), \
        [L("Wood", wood, .86), L("Rope", rope, .95), L("Wood_left", leafs[0], .85), L("Wood_right", leafs[1], .85)]


@design("gates/gate_adobe")
def gate_adobe():
    X = 2.7
    def side(s):
        a, b = sorted((s*1.4, s*X))
        return [bx(f"wing{s}", a-.1 if s > 0 else a, b+.1 if s < 0 else b, -.2, 1.95, -.27, .27, "#cfa87a", .25), bx(f"plinth{s}", a, b, -.1, .34, -.3, .3, "#b08a5f", .4, blend=.08)]
    body = grp("body", [bx("portal", -1.5, 1.5, -.3, 3.45, -.36, .36, "#cfa87a", .28), *side(-1), *side(1),
                        ball("lump1", [-1.15, 1.2, .2], [.55, .9, .4], "#cfa87a", blend=.2), ball("lump2", [1.2, 2.5, -.2], [.55, .9, .4], "#cfa87a", blend=.2),
                        bx("open", -.85, .85, -.5, 2.55, -1, 1, "#8a6546", .04, mode="sub", blend=.05),
                        ground(), bx("ends", -X, X, -.1, 6, -2, 2, "#cfa87a", 0, mode="intersect")])
    timber = [bx("lintel", -1.22, 1.22, 2.53, 2.8, -.41, .41, "#7d5636", .15), bx("jamb1", -.9, -.76, 0, 2.54, -.2, .14, "#6d4e37", .2), bx("jamb2", .76, .9, 0, 2.54, -.2, .14, "#6d4e37", .2)]
    leaf = plank_leaf("leaf", .76-.74, -.1, 1.48, 2.4, seed=7)
    door = [grp("swing", [grp("in", leaf, at=[-.76, 0, .1])], at=[.76, 0, -.1], rotate=[0, -55, 0])]
    about = "Mass: an adobe portal higher than its two low wings, soft rounded edges. Cut: a square passage. Added: a heavy timber lintel, jambs, and one plank door leaf standing open. Wings end flat at x +-2.7 for the wall sockets."
    return about, tags("gate", ["adobe gateway", "pueblo gate", "courtyard gate", "mud brick gate", "entrance"], {"Adobe": M("adobe"), "Wood": M("log"), "Wood_door": M("pine")},
                       parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [.76, 0, -.1], "axis": [0, 1, 0]}}, sockets=walls2(X), setting=["town"]), \
        [L("Adobe", [body], .95), L("Wood", timber, .82), L("Wood_door", door, .84)]


def main(args):
    nf = ROOT / "_scratch/sh22/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
