"""Classic futurism doors: round hatch, sliding store door, boomerang entry. python tools/designs/door_round_hatch.py door_round_hatch ..."""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, ball as _ball, layer
from render import ROOT
BASE = ROOT / "classic_futurism/architecture/doors_windows"
WHITE, CHROME, TEAL, CORAL, SUN, GLASS, PALE = "#f4f1ea", "#d6dde2", "#2fbfb8", "#f2745f", "#ffd23c", "#a8e6ee", "#cfeee9"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, a, b, r, col, **k)


def ball(n, at, d, col, **k):
    return _ball(n, at, d, col, **k)


def grp(n, kids, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": kids}


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.15)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(W, H, D, layers):
    out = []
    for name, rough, met, shapes, *after in layers:
        shapes = shapes + [] if not shapes else shapes + [c("clip", [0, H / 2, 0], [W, H, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes + (after[0] if after else [])], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def ringz(n, x, y, z0, z1, ro, ri, col, **k):
    return grp(n, [rod(n + "o", [x, y, z0], [x, y, z1], ro, col, round=k.pop("round", 0)), rod(n + "i", [x, y, z0 - 1], [x, y, z1 + 1], ri, col, mode="sub")], **k)


def star(n, x, y, z, arm, th, col, d=0.03):
    d = abs(d)
    s = [c(f"{n}r{i}", [x, y, z], [arm, th, d], col, rotate=[0, 0, a], round=0.4) for i, a in enumerate((0, 45, 90, 135))]
    return s + [ball(n + "h", [x, y, z + d * 0.4], th * 1.8, col)]


# ------------------------------------------------------------------ round hatch
def hatch():
    W, H, D, cy, R = 2.4, 2.8, 0.5, 1.25, 1.05
    pl, me, ac, gl = [], [], [], []
    pl += [c("wall", [0, 1.4, -0.05], [W, H, 0.3], WHITE, round=0.02),
           rod("hole", [0, cy, -0.4], [0, cy, 0.4], R, "#c4ccd2", mode="sub")]
    for s, zf in ((1, 0.1), (-1, -0.2)):
        for k, y in enumerate((0.3, 0.4, 0.5)):
            for sx in (-1, 1):
                pl.append(c(f"gv{s}{k}{sx}", [sx * 1.03, y, zf], [0.26, 0.03, 0.08], "#c4ccd2", mode="sub", round=0))
        pl.append(c(f"cgv{s}", [0, 2.6, zf], [W, 0.02, 0.08], "#c4ccd2", mode="sub", round=0))
    pl.append(c("plsub", [0, 0.075, 0], [1.4, 0.15, 1], "#c4ccd2", mode="sub", round=0))
    # metal collars: stepped rings both faces, studs, threshold
    for s in (1, -1):
        zf = 0.1 if s > 0 else -0.2
        me += [ringz(f"c1{s}", 0, cy, *sorted((zf - 0.005 * s, zf + s * 0.07)), 1.2, R, CHROME, round=0.15),
               ringz(f"c2{s}", 0, cy, *sorted((zf + s * 0.06, zf + s * 0.15)), 1.12, R, CHROME, round=0.2)]
        if s > 0:
            me.append(ringz("c3", 0, cy, 0.24, 0.25, 1.13, 1.04, "#aeb8be"))
        for i in range(16):
            a = math.radians(i * 22.5 + 11.25)
            ac.append(ball(f"st{s}{i}", [1.16 * math.cos(a), cy + 1.16 * math.sin(a), zf + s * 0.075], 0.07, SUN))
    me += [c("thr", [0, 0.075, 0.05], [1.4, 0.15, 0.4], CHROME, round=0.15),
           c("thr2", [0, 0.04, 0.2], [1.1, 0.08, 0.1], "#aeb8be", round=0.2)]
    # wall accents: base, cap, starbursts
    ac += [c("base", [0, 0.075, -0.05], [W, 0.15, 0.4], CORAL, round=0.05),
           c("cap", [0, 2.66, -0.02], [W, 0.28, 0.36], TEAL, round=0.1),
           c("capb", [0, 2.66, -0.02], [W, 0.28, 0.36], TEAL, round=0.1)]
    for sx in (-1, 1):
        ac += star(f"sf{sx}", sx * 0.9, 2.66, 0.17, 0.5, 0.1, SUN)
        ac += star(f"sb{sx}", sx * 0.9, 2.66, -0.2, 0.5, 0.1, SUN, d=-0.03)
        ac += [rod(f"ped{sx}", [sx * 1.0, 0.3, 0.115], [sx * 1.0, 0.75, 0.115], 0.07, CORAL, round=0.1)] if False else []
    # leaf: turquoise disc, chrome rim, bubble porthole, spinner; swung ajar about the +x edge
    ang = 40
    H0 = [1.1, cy, 0.2]
    def leafkids(col):
        k = []
        for s in (1, -1):
            if col == "ac":
                k += [rod(f"ld{s}", [-1.0, 0, 0], [-1.0, 0, s * 0.07], 0.93, TEAL, round=0.1),
                      ringz(f"lr{s}", -1.0, 0, 0.0, s * 0.085, 0.76, 0.69, CORAL),
                      ringz(f"lq{s}", -1.0, 0, 0.0, s * 0.085, 0.5, 0.44, SUN),
                      rod(f"lk{s}", [-1.0, 0, 0], [-1.0, 0, s * 0.1], 0.4, TEAL, round=0.1)] if False else []
            elif col == "ac2":
                pass
        return k
    ac_k, me_k, gl_k = [], [], []
    for s in (1, -1):
        ac_k += [ringz(f"lr{s}", -1.0, 0, 0.0, s * 0.085, 0.8, 0.72, CORAL),
                 ringz(f"lq{s}", -1.0, 0, 0.0, s * 0.085, 0.6, 0.54, SUN)]
        ac_k += [c(f"sp{s}{i}", [-1.65, 0, s * 0.14], [0.36, 0.07, 0.05], CORAL, rotate=[0, 0, a], round=0.3) for i, a in enumerate((0, 60, 120))]
        ac_k += [ball(f"sk{s}{i}", [-1.65 + 0.18 * math.cos(math.radians(a)), 0.18 * math.sin(math.radians(a)), s * 0.14], 0.1, SUN) for i, a in enumerate((0, 60, 120, 180, 240, 300))]
        me_k += [ringz(f"pr{s}", -1.0, 0, 0.0, s * 0.11, 0.4, 0.31, CHROME, round=0.2),
                 ringz(f"pq{s}", -1.0, 0, 0.0, s * 0.14, 0.35, 0.31, "#aeb8be", round=0.2),
                 rod(f"sh{s}", [-1.65, 0, 0], [-1.65, 0, s * 0.13], 0.07, CHROME)]
    me_k += [ringz("rim", -1.0, 0, -0.085, 0.085, 0.95, 0.9, CHROME, round=0.15)]
    me_k += [rod(f"hg{i}", [0.0, y, 0.0], [0.0, y + 0.2, 0.0], 0.075, CHROME) for i, y in enumerate((-0.7, 0.5))]
    ac_k += [rod("ldk", [-1.0, 0, -0.07], [-1.0, 0, 0.07], 0.93, TEAL, round=0.1),
             rod("lhole", [-1.0, 0, -0.3], [-1.0, 0, 0.3], 0.31, "#c4ccd2", mode="sub")]
    gl_k = [ball("bub", [-1.0, 0, 0], [0.62, 0.62, 0.3], GLASS)]
    # hole must come after the disc and rings: reorder
    ac_k = [k for k in ac_k if k["name"] not in ("lhole",)] + [rod("lhole", [-1.0, 0, -0.3], [-1.0, 0, 0.3], 0.31, "#c4ccd2", mode="sub")]
    def leaf(n, kids):
        return grp(n, kids, at=H0, rotate=[0, ang, 0])
    me += [rod("pin", [1.1, cy - 0.9, 0.2], [1.1, cy + 0.9, 0.2], 0.09, CHROME)]
    gl += []
    return module(W, H, D, [("Plastic", 0.35, 0, pl), ("Metal", 0.2, 0.95, me, [leaf("leafM", me_k)]), ("Accent", 0.3, 0.1, ac, [leaf("leafA", ac_k)]),
                            ("Glass", 0.05, 0, gl, [leaf("leafG", gl_k)])]) | {}


def hatch_fix(spec):
    # chrome parts of the leaf go in the Metal layer (after the clip)
    return spec


# ------------------------------------------------------------------ sliding store door
def store():
    W, H, D = 3.0, 3.2, 0.4
    pl, me, ac, gl = [], [], [], []
    pl += [c("wall", [0, 1.4, -0.07], [W, 2.8, 0.2], WHITE, round=0.02),
           c("open", [0, 1.25, 0], [2.1, 2.6, 0.6], "#c4ccd2", mode="sub", round=0.05),
           c("canopy", [0, 2.99, 0], [W, 0.42, 0.36], WHITE, round=0.12),
           c("pplin", [0, 0.2, -0.07], [W, 0.4, 0.26], WHITE, round=0.02)]
    for s, zf in ((1, 0.03), (-1, -0.17)):
        for sx in (-1, 1):
            pl += [c(f"fl{s}{sx}{i}", [sx * (1.1 + 0.075 * (2 * i + 1)), 1.6, zf], [0.03, 2.1, 0.08], "#c4ccd2", mode="sub", round=0) for i in range(3)]
        pl += [c(f"cg{s}", [0, 3.08, s * 0.18], [W, 0.025, 0.05], "#c4ccd2", mode="sub", round=0),
               c(f"cg2{s}", [0, 2.92, s * 0.18], [W, 0.025, 0.05], "#c4ccd2", mode="sub", round=0)]
    # chrome track housing, rails, threshold
    me += [c("hous", [0, 2.62, 0.01], [W, 0.34, 0.4], CHROME, round=0.2),
           c("housb", [0, 2.62, 0.0], [W, 0.2, 0.42], CHROME, round=0.1),
           c("rail", [0, 2.42, 0.1], [W, 0.07, 0.1], "#aeb8be", round=0.3),
           c("thr", [0, 0.04, 0.0], [2.1, 0.08, 0.34], CHROME, round=0.2),
           c("thrg", [0, 0.09, 0.07], [2.1, 0.03, 0.04], "#c4ccd2", mode="sub", round=0, ) if False else c("thrr", [0, 0.085, 0.1], [2.1, 0.03, 0.05], "#aeb8be", round=0.3),
           c("sill", [0, 0.2, 0.12], [W, 0.0, 0.0], "#c4ccd2", mode="sub", round=0) if False else c("tr", [0, 0.4, 0.1], [W, 0.06, 0.08], CHROME, round=0.3)]
    for sx in (-1, 1):
        me += [c(f"gd{sx}", [sx * 1.13, 1.3, 0.035], [0.06, 2.6, 0.06], CHROME, round=0.3)]
        me += [ball(f"rv{sx}{i}", [sx * 1.28, y, 0.035], 0.06, CHROME) for i, y in enumerate((0.7, 1.3, 1.9, 2.3))]
    # sliding leaf: chrome frame, glass, coral kick, yellow pull; open halfway over the left pier
    lx0, lx1 = -1.5, -0.35
    lm = (lx0 + lx1) / 2
    lw = lx1 - lx0
    zl = 0.105
    me += [c("lt", [lm, 2.3, zl], [lw, 0.14, 0.07], CHROME, round=0.3),
           c("lb", [lm, 0.55, zl], [lw, 0.1, 0.07], CHROME, round=0.3),
           c("ls1", [lx0 + 0.07, 1.4, zl], [0.14, 1.9, 0.07], CHROME, round=0.3),
           c("ls2", [lx1 - 0.07, 1.4, zl], [0.14, 1.9, 0.07], CHROME, round=0.3),
           c("hang1", [lx0 + 0.25, 2.4, zl], [0.1, 0.2, 0.07], "#aeb8be", round=0.2),
           c("hang2", [lx1 - 0.25, 2.4, zl], [0.1, 0.2, 0.07], "#aeb8be", round=0.2),
           c("lmid", [lm, 1.4, zl], [0.07, 1.9, 0.06], CHROME, round=0.3)]
    gl += [c("g1", [lm - 0.28, 1.45, zl], [0.42, 1.78, 0.03], GLASS, round=0.05),
           c("g2", [lm + 0.28, 1.45, zl], [0.42, 1.78, 0.03], GLASS, round=0.05)]
    ac += [c("kick", [lm, 0.3, zl], [lw, 0.32, 0.08], CORAL, round=0.2),
           c("kickg", [lm, 0.3, zl + 0.04], [lw - 0.3, 0.1, 0.02], "#c4ccd2", mode="sub", round=0.3) if False else c("kk", [lm, 0.3, zl + 0.045], [0.5, 0.1, 0.02], SUN, round=0.5),
           rod("pull", [lx1 - 0.07, 1.1, zl + 0.04], [lx1 - 0.07, 1.7, zl + 0.04], 0.03, SUN),
           ]
    me += [rod("pl1", [lx1 - 0.07, 1.15, zl + 0.03], [lx1 - 0.07, 1.15, zl + 0.07], 0.02, CHROME), rod("pl2", [lx1 - 0.07, 1.65, zl + 0.03], [lx1 - 0.07, 1.65, zl + 0.07], 0.02, CHROME)]
    # piers: turquoise bubble-window panels, coral base, yellow dots; both faces
    for s, zf in ((1, 0.03), (-1, -0.17)):
        for sx in (-1, 1):
            ac += [c(f"pn{s}{sx}", [sx * 1.275, 1.45, zf + s * 0.015], [0.3, 1.5, 0.03], TEAL, round=0.4)]
            ac += [ball(f"dot{s}{sx}{i}", [sx * 1.275, 0.85 + 0.37 * i, zf + s * 0.04], 0.15, SUN) for i in range(3)]
    # canopy: coral stripe, turquoise edge, medallion with starburst
    ac += [c("stripe", [0, 3.0, 0.17], [W, 0.07, 0.03], CORAL, round=0.4),
           c("stripeb", [0, 3.0, -0.17], [W, 0.07, 0.03], CORAL, round=0.4),
           c("tealtop", [0, 3.17, 0.0], [W, 0.06, 0.4], TEAL, round=0.3),
           rod("med", [0.0, 2.99, 0.17], [0.0, 2.99, 0.19], 0.3, CORAL, round=0.1),
           rod("medb", [0.0, 2.99, -0.17], [0.0, 2.99, -0.19], 0.3, CORAL, round=0.1)]
    ac += star("sf", 0, 2.99, 0.185, 0.6, 0.1, SUN, 0.03) + star("sfb", 0, 2.99, -0.185, 0.6, 0.1, SUN, -0.03)
    return module(W, H, D, [("Plastic", 0.35, 0, pl), ("Metal", 0.2, 0.95, me), ("Glass", 0.05, 0, gl), ("Accent", 0.3, 0.1, ac)])


# ------------------------------------------------------------------ boomerang entry
def boomerang():
    W, H, D = 3.0, 3.5, 0.8
    co, gl, me, ac = [], [], [], []
    co += [c("jl", [-1.275, 1.5, 0], [0.45, 3.0, 0.74], WHITE, round=0.02),
           c("jr", [1.275, 1.5, 0], [0.45, 3.0, 0.74], WHITE, round=0.02),
           c("up", [0, 3.25, -0.185], [W, 0.5, 0.37], WHITE, round=0.02),
           c("floor", [0, 0.05, 0], [W, 0.1, 0.8], WHITE, round=0.02)]
    # boomerang canopy: two angled slabs meeting at a forward apex
    for sx, a in ((-1, -16), (1, 16)):
        co.append(c(f"can{sx}", [sx * 0.78, 3.12, 0.0], [1.7, 0.34, 0.4], WHITE, rotate=[0, a, 0], round=0.25))
    # canopy fix-up: inner flat reaches under the parapet
    co += [c("apx", [0, 3.12, 0.12], [0.5, 0.34, 0.5], WHITE, round=0.25)]
    for s in (1, -1):
        for sx in (-1, 1):
            co += [c(f"fl{s}{sx}{i}", [sx * (1.275 + (i - 1) * 0.12), 1.2, s * 0.37], [0.03, 2.0, 0.05], "#c4ccd2", mode="sub", round=0) for i in range(3)]
    # door opening is the gap between the jambs; recess ledges
    co += [c("dgrv", [0, 2.4, -0.1], [2.2, 0.025, 0.7], "#c4ccd2", mode="sub", round=0)] if False else []
    # chrome frames, mullion, transom, handles
    zd = -0.12
    me += [c("sillm", [0, 0.115, zd], [2.1, 0.03, 0.4], CHROME, round=0.2),
           c("tr", [0, 2.5, zd], [2.1, 0.12, 0.12], CHROME, round=0.2),
           c("tr2", [0, 2.95, zd], [2.1, 0.1, 0.12], CHROME, round=0.2),
           c("mull", [0, 1.35, zd], [0.1, 2.5, 0.14], CHROME, round=0.3),
           c("sj1", [-1.02, 1.5, zd], [0.1, 2.8, 0.14], CHROME, round=0.3),
           c("sj2", [1.02, 1.5, zd], [0.1, 2.8, 0.14], CHROME, round=0.3),
           c("rl1", [-0.5, 1.35, zd], [0.1, 2.3, 0.1], CHROME, round=0.3) if False else c("rl1", [-0.5, 0.55, zd], [0.9, 0.1, 0.1], CHROME, round=0.3),
           c("rl2", [0.5, 0.55, zd], [0.9, 0.1, 0.1], CHROME, round=0.3)]
    for s in (1, -1):
        for sx in (-1, 1):
            x = sx * 0.2
            me += [rod(f"hb{s}{sx}", [x, 0.85, zd + s * 0.19], [x, 1.85, zd + s * 0.19], 0.05, CHROME, round=0.3),
                   rod(f"ho{s}{sx}a", [x, 0.95, zd + s * 0.07], [x, 0.95, zd + s * 0.19], 0.03, CHROME),
                   rod(f"ho{s}{sx}b", [x, 1.75, zd + s * 0.07], [x, 1.75, zd + s * 0.19], 0.03, CHROME),
                   ball(f"hc{s}{sx}", [x, 1.85, zd + s * 0.19], 0.1, CHROME)]
        me += [c(f"cb{s}", [0, 2.62, zd + s * 0.12], [2.1, 0.08, 0.04], "#aeb8be", round=0.3),
               c(f"kp{s}", [0, 0.18, zd + s * 0.1], [2.0, 0.12, 0.06], "#aeb8be", round=0.3)]
        # canopy underside lip / front edge trim, chrome stand-offs on jambs
        me += [c(f"sj{s}", [0, 3.3, s * 0.0], [0.0, 0.0, 0.0], CHROME) for _ in ()]
    gl += [c(f"gl{i}", [x, 1.3, zd], [0.88, 2.28, 0.03], GLASS, round=0.05) for i, x in enumerate((-0.5, 0.5))]
    gl += [c(f"tg{i}", [x, 2.73, zd], [0.9, 0.3, 0.03], PALE, round=0.05) for i, x in enumerate((-0.5, 0.5))]
    gl += [c("tg3", [x, 2.73, zd], [0.9, 0.3, 0.03], PALE) for x in ()]
    # accents: coral jamb faces, canopy tip stripe, yellow bubble lights and starburst
    for s in (1, -1):
        for sx in (-1, 1):
            ac += [c(f"jf{s}{sx}", [sx * 1.275, 1.45, s * 0.385], [0.3, 2.5, 0.03], CORAL, round=0.4),
                   ]
            ac += [ball(f"bl{s}{sx}{i}", [sx * 1.275, 0.7 + 0.5 * i, s * 0.33], [0.17, 0.17, 0.14], SUN) for i in range(4)]
            ac += [c(f"ja{s}{sx}", [sx * 1.05, 1.45, zd + s * 0.0 + 0.0], [0.04, 2.8, 0.22], CORAL, round=0.2) if False else c(f"jin{s}{sx}", [sx * 1.04, 1.5, s * 0.3], [0.06, 2.9, 0.18], TEAL, round=0.25)]
    ac += [c("cstr", [0, 3.0, 0.0], [0.0, 0.0, 0.0], TEAL) for _ in ()]
    for sx, a in ((-1, -16), (1, 16)):
        ac += [c(f"ce{sx}", [sx * 0.78, 3.31, 0.0], [1.7, 0.05, 0.4], TEAL, rotate=[0, a, 0], round=0.4),
               c(f"cu{sx}", [sx * 0.78, 2.94, 0.0], [1.7, 0.05, 0.4], CORAL, rotate=[0, a, 0], round=0.4)]
    ac += [c("capx", [0, 3.31, 0.12], [0.5, 0.05, 0.5], TEAL, round=0.4), c("cupx", [0, 2.94, 0.12], [0.5, 0.05, 0.5], CORAL, round=0.4)]
    ac += [rod("med", [0.0, 3.25, -0.4], [0.0, 3.25, -0.43], 0.28, CORAL, round=0.1), rod("medb", [0.0, 3.25, -0.4], [0.0, 3.25, -0.43], 0.28, CORAL, round=0.1)] if False else []
    ac += [rod("med", [0.0, 3.3, -0.2], [0.0, 3.3, -0.0], 0.0, CORAL)] if False else []
    ac += star("sbk", 0, 3.28, -0.385, 0.6, 0.1, SUN, -0.03) + [rod("medr", [0, 3.28, -0.385], [0, 3.28, -0.37], 0.3, CORAL, round=0.1)]
    return module(W, H, D, [("Concrete", 0.5, 0, co), ("Metal", 0.2, 0.95, me), ("Glass", 0.05, 0, gl), ("Accent", 0.3, 0.1, ac)])


FN = {"door_round_hatch": hatch, "door_sliding_glass_pod": store, "door_boomerang_entry": boomerang}
for name in sys.argv[1:]:
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c01.json"
    json.dump(FN[name](), open(d / nxt, "w"))
    print(name, nxt)
