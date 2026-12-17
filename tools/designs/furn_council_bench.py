"""Space opera: council bench, bridge console, crew bunk.
python tools/designs/furn_council_bench.py [furn_council_bench furn_bridge_console furn_crew_bunk]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
PEARL, CHROME, BRASS, BLUE, CRIM, GLOW, AMB, GLASS = "#f8f6ef", "#cfd6de", "#c9a24a", "#2f62c4", "#b8243a", "#bff4ff", "#ffd27a", "#9fd8e8"
DK, REC = "#101820", "#dcd8cc"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if o.get("mode") == "sub" and o.get("brush") == "cube" and sorted(o["size"])[1] >= 0.2:
        o["color"] = REC
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        if not shapes:
            continue
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def grp(n, at, children, **k):
    return {"name": n, "at": [R(v) for v in at], "blend": 0, "children": children, **k}


# ============================================================ council bench: arc coordinates about C=(0, ZC)
ZC, TE = 2.6, math.radians(30)


def Pa(r, th):
    return r * math.sin(th), ZC - r * math.cos(th)


def tv(th):
    return math.cos(th), math.sin(th)


def cT(n, r, th, y, tw, th_, rd, col, off=0.0, **k):
    """cube in the arc frame: tangent width tw, height th_, radial depth rd; centre at radius r, angle th, offset off along the tangent"""
    x, z = Pa(r, th)
    tx, tz = tv(th)
    return c(n, [x + off * tx, y, z + off * tz], [tw, th_, rd], col, rotate=[0, R(-math.degrees(th)), 0], **k)


def arc(n, r0, r1, y0, y1, col, extra=()):
    kids = [rod("o", [0, y0, ZC], [0, y1, ZC], r1, col, round=0), rod("i", [0, y0 - 0.05, ZC], [0, y1 + 0.05, ZC], r0, col, mode="sub")]
    for s in (1, -1):
        t = s * TE
        tx, tz = tv(t)
        big = 8
        kids.append(c("w", [-s * tx * big / 2, 1, ZC - s * tz * big / 2], [big, 4, big], col, mode="intersect", round=0,
                      rotate=[0, R(-math.degrees(t)), 0]))
    return grp(n, [0, 0, 0], kids + list(extra))


def bench():
    P, M, B, A, G = [], [], [], [], []
    th_b = [math.radians(a) for a in (-24, -12, 0, 12, 24)]
    th_s = [math.radians(a) for a in (-18, -6, 6, 18)]
    # pearl structure: stepped plinth, body, seat slab, back wall, desk
    cuts = []
    for k, t in enumerate(th_b):
        cuts.append(cT(f"bi{k}", 2.15 + 0.045, t, 0.31, 0.36, 0.12, 0.1, DK, mode="sub", round=0))     # recess in body front
        cuts.append(cT(f"bo{k}", 2.8 - 0.04, t, 0.31, 0.36, 0.12, 0.1, DK, mode="sub", round=0))
        for j in (-1, 0, 1):
            cuts.append(cT(f"bv{k}{j}", 2.8 - 0.07, t, 0.31, 0.04, 0.09, 0.1, DK, mode="sub", round=0, off=0.1 * j))
        cuts.append(cT(f"wi{k}", 2.55 + 0.03, t, 0.74, 0.38, 0.26, 0.08, DK, mode="sub", round=0))    # wall panel, front
        cuts.append(cT(f"wo{k}", 2.9 - 0.03, t, 0.74, 0.38, 0.26, 0.08, DK, mode="sub", round=0))     # wall panel, back
        for j in range(4):
            cuts.append(cT(f"wv{k}{j}", 2.9 - 0.08, t, 0.74 - 0.075 + 0.05 * j, 0.26, 0.025, 0.1, DK, mode="sub", round=0))
        cuts.append(cT(f"sl{k}", 2.0, t, 0.48, 0.3, 0.04, 0.06, DK, mode="sub", round=0))           # slot in seat edge
    seams = [cT(f"sm{k}", 2.69, t, 1.0, 0.012, 0.03, 0.6, DK, mode="sub", round=0) for k, t in enumerate(th_s)]
    P += [arc("pl1", 2.0, 2.95, 0.0, 0.1, PEARL), arc("pl2", 2.1, 2.85, 0.1, 0.2, PEARL),
          arc("body", 2.15, 2.8, 0.2, 0.42, PEARL), arc("seat", 1.98, 2.62, 0.42, 0.54, PEARL),
          arc("wall", 2.55, 2.9, 0.54, 0.93, PEARL), arc("desk", 2.42, 2.96, 0.93, 1.0, PEARL)]
    P += cuts + seams
    M += [arc("seatedge", 1.94, 2.0, 0.42, 0.54, CHROME), arc("rail", 2.36, 2.44, 0.92, 1.05, CHROME),
          arc("toe", 1.96, 2.02, 0.02, 0.09, CHROME), arc("rail2", 2.9, 2.98, 0.91, 1.03, CHROME)]
    for k, t in enumerate(th_b):                                                           # chrome slot grilles in body recesses
        for j in (-1, 0, 1):
            M.append(cT(f"gr{k}{j}", 2.15 + 0.095, t, 0.31, 0.03, 0.2, 0.025, CHROME, off=0.1 * j, round=0.003))
    B += [arc("inlay", 2.6, 2.65, 1.0, 1.012, BRASS), arc("inlay2", 2.18, 2.22, 0.2, 0.212, BRASS)]
    for k, t in enumerate(th_s):                                                           # brass pilasters on the wall
        B.append(cT(f"pil{k}", 2.54, t, 0.74, 0.07, 0.4, 0.1, BRASS, round=0.004))
        B.append(cT(f"pilc{k}", 2.51, t, 0.945, 0.1, 0.03, 0.06, BRASS, round=0.004))
    for k, t in enumerate(th_b):
        A.append(cT(f"ap{k}", 2.62, t, 0.74, 0.3, 0.2, 0.05, BLUE, round=0.004))             # blue panel on recess floor
        G.append(cT(f"gl{k}", 2.605, t, 0.69, 0.22, 0.02, 0.06, GLOW, round=0.002))
        A.append(cT(f"ab{k}", 2.15 + 0.1, t, 0.31, 0.3, 0.07, 0.02, CRIM if k == 2 else BLUE, round=0.002))
    G += [arc("gdesk", 2.44, 2.52, 0.915, 0.932, GLOW), arc("gseat", 2.0, 2.04, 0.5, 0.52, GLOW)]
    # chunky pylons, stepped, with end emblem and lathe dome
    for s in (1, -1):
        t = s * TE
        o = s * 0.15
        for nm, y, h, tw, rd, col, lay in (("a", 0.11, 0.22, 0.34, 1.12, PEARL, P), ("b", 0.62, 0.8, 0.3, 0.96, PEARL, P), ("c", 1.07, 0.1, 0.34, 1.02, PEARL, P)):
            lay.append(cT(f"py{nm}{s}", 2.48, t, y, tw, h, rd, col, off=o, round=0.008))
        for nm, y, h in (("m", 0.24, 0.025), ("n", 0.995, 0.03)):
            M.append(cT(f"pb{nm}{s}", 2.48, t, y, 0.35, h, 1.04, CHROME, off=o, round=0.003))
        B.append(cT(f"pcol{s}", 2.48, t, 1.18, 0.3, 0.03, 0.9, BRASS, off=o, round=0.004))
        P.append(cT(f"pcut{s}", 2.48, t, 0.62, 0.14, 0.5, 0.62, DK, mode="sub", round=0, off=s * 0.3))
        for j in (-1, 1):
            P.append(cT(f"pgr{s}{j}", 2.48, t, 0.62, 0.14, 0.62, 0.025, DK, mode="sub", round=0, off=s * 0.3 + 0, ))
        x0, z0 = Pa(2.48, t)
        tx, tz = tv(t)
        pt = lambda d: [x0 + (o + s * d) * tx, 0.62, z0 + (o + s * d) * tz]
        B.append(rod(f"emb{s}", pt(0.09), pt(0.14), 0.19, BRASS))
        M.append(rod(f"emc{s}", pt(0.13), pt(0.158), 0.13, CHROME))
        G.append(rod(f"emg{s}", pt(0.155), pt(0.168), 0.065, GLOW))
        M.append({"name": f"dome{s}", "brush": "lathe", "at": [R(x0 + o * tx), 1.26, R(z0 + o * tz)],
                  "profile": [[0.0, -0.09], [0.15, -0.085], [0.15, -0.05], [0.12, 0.0], [0.07, 0.05], [0.0, 0.09]], "color": CHROME, "round": 0})
        G.append(rod(f"dg{s}", [R(x0 + o * tx), 1.17, R(z0 + o * tz)], [R(x0 + o * tx), 1.185, R(z0 + o * tz)], 0.16, GLOW))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)])



# ============================================================ bridge console (operator side +Z)
def slope_pt(O, a, x, n, w):
    """world point from local (x, normal n, downslope w) on a panel tilted a degrees about x at origin O"""
    ra = math.radians(a)
    return [O[0] + x, O[1] + n * math.cos(ra) - w * math.sin(ra), O[2] + n * math.sin(ra) + w * math.cos(ra)]


def console():
    P, M, B, A, G, GL = [], [], [], [], [], []
    a = 24
    O = [0, 0.93, 0.05]                 # slope origin, centre of the panel plane
    def sp(n, x, nn, w, size, col, lay, **k):
        lay.append(c(n, slope_pt(O, a, x, nn, w), size, col, rotate=[a, 0, 0], **k))
    # plinth, stepped body
    P.append(c("pl1", [0, 0.06, 0.05], [2.4, 0.12, 1.1], PEARL))
    P.append(c("pl2", [0, 0.16, 0.05], [2.3, 0.08, 1.0], PEARL))
    M.append(c("toe", [0, 0.05, 0.6], [2.2, 0.06, 0.03], CHROME, round=0.003))
    P.append(c("body", [0, 0.5, 0.0], [2.2, 0.62, 0.9], PEARL))
    # wings stepped down at both ends
    for s in (1, -1):
        P.append(c(f"wing{s}", [s * 0.95, 0.5, 0.0], [0.7, 0.7, 0.92], PEARL))
    # sloped main panel (slab)
    P.append(c("slab", slope_pt(O, a, 0, 0, 0), [2.3, 0.16, 0.95], PEARL, rotate=[a, 0, 0], round=0.01))
    # knee bay and grilles on the front
    P.append(c("knee", [0, 0.45, 0.45], [1.1, 0.32, 0.2], DK, mode="sub", round=0))
    for k in range(7):
        M.append(c(f"kg{k}", [-0.45 + 0.15 * k, 0.45, 0.4], [0.04, 0.26, 0.04], CHROME, round=0.002))
    for s in (1, -1):
        P.append(c(f"wp{s}", [s * 0.95, 0.45, 0.455], [0.5, 0.3, 0.08], DK, mode="sub", round=0))
        for j in range(4):
            P.append(c(f"wv{s}{j}", [s * 0.95, 0.35 + 0.065 * j, 0.42], [0.4, 0.03, 0.1], DK, mode="sub", round=0))
        A.append(c(f"wa{s}", [s * 0.95, 0.66, 0.462], [0.46, 0.05, 0.02], BLUE if s > 0 else CRIM, round=0.002))
        P.append(c(f"we{s}", [s * 1.3, 0.5, 0.0], [0.04, 0.42, 0.5], DK, mode="sub", round=0))     # end panel recess
        for j in range(4):
            P.append(c(f"wev{s}{j}", [s * 1.3, 0.38 + 0.08 * j, 0.0], [0.1, 0.03, 0.38], DK, mode="sub", round=0))
        B.append(c(f"wband{s}", [s * 1.18, 0.42, 0.0], [0.05, 0.04, 0.94], BRASS, round=0.003))
    A.append(c("plstripe", [0, 0.1, 0.6], [2.0, 0.03, 0.02], BLUE, round=0.002))
    # screens in recessed bays on the slope (pearl cut, chrome bezel, glass, glow trace)
    bays = [(-0.85, 0.46, 0.3), (-0.3, 0.5, 0.3), (0.3, 0.5, 0.3), (0.85, 0.46, 0.3)]
    for k, (x, wd, hd) in enumerate(bays):
        w0 = -0.12
        P.append(c(f"sc{k}", slope_pt(O, a, x, 0.04, w0), [wd, 0.1, hd], DK, mode="sub", round=0, rotate=[a, 0, 0]))
        sp(f"bz{k}", x, 0.07, w0, [wd + 0.06, 0.02, hd + 0.06], CHROME, M, round=0.003)
        sp(f"bzc{k}", x, 0.07, w0, [wd + 0.02, 0.05, hd + 0.02], DK, M, mode="sub", round=0)
        sp(f"gl{k}", x, 0.03, w0, [wd, 0.03, hd], GLASS, GL, round=0.002)
        for j in range(4):
            sp(f"tr{k}{j}", x - wd * 0.3 + 0.1 * j, 0.05, w0 - 0.04 + 0.03 * (j % 2), [0.04, 0.012, 0.05 + 0.04 * (j % 3)], GLOW, G, round=0.002)
    # button bays on the lower lip: sunk pads with round buttons
    for k in range(9):
        x = -0.96 + 0.24 * k
        P.append(c(f"bb{k}", slope_pt(O, a, x, 0.04, 0.27), [0.18, 0.1, 0.14], DK, mode="sub", round=0, rotate=[a, 0, 0]))
        col = (BLUE, GLOW, CRIM, AMB)[k % 4]
        lay = A if k % 4 in (0, 2) else G
        sp(f"bt{k}", x, 0.03, 0.27, [0.12, 0.04, 0.08], col, lay, round=0.01)
    sp("lipr", 0, 0.085, 0.43, [2.3, 0.04, 0.04], CHROME, M, round=0.004)
    sp("lipb", 0, 0.09, 0.14, [2.2, 0.012, 0.02], BRASS, B, round=0.002)
    # rear riser tower with stepped shoulders, screen, lathe dome, collars
    P.append(c("ris", [0, 1.0, -0.33], [1.3, 0.6, 0.3], PEARL))
    P.append(c("ris2", [0, 1.24, -0.34], [0.9, 0.16, 0.26], PEARL))
    for s in (1, -1):
        P.append(c(f"shl{s}", [s * 0.5, 0.95, -0.2], [0.14, 0.34, 0.12], PEARL))
    P.append(c("rscr", [0, 1.02, -0.18], [0.9, 0.38, 0.1], DK, mode="sub", round=0))
    M.append(c("rbz", [0, 1.02, -0.172], [0.98, 0.46, 0.02], CHROME, round=0.003))
    M.append(c("rbzc", [0, 1.02, -0.172], [0.9, 0.38, 0.06], DK, mode="sub", round=0))
    GL.append(c("rgl", [0, 1.02, -0.215], [0.9, 0.38, 0.02], GLASS, round=0.002))
    for j in range(7):
        G.append(c(f"rb{j}", [-0.36 + 0.12 * j, 1.0 + 0.04 * ((j * 3) % 4), -0.195], [0.05, 0.06 + 0.06 * ((j * 3) % 4), 0.016], GLOW, round=0.002))
    B.append(c("rbr", [0, 1.325, -0.22], [0.95, 0.03, 0.05], BRASS, round=0.003))
    for s in (1, -1):
        B.append(rod(f"col{s}", [s * 0.62, 0.85, -0.2], [s * 0.62, 1.2, -0.2], 0.07, BRASS))
        M.append(rod(f"colc{s}", [s * 0.62, 1.2, -0.2], [s * 0.62, 1.24, -0.2], 0.085, CHROME))
    M.append({"name": "dome", "brush": "lathe", "at": [0, 1.37, -0.38], "profile": [[0.0, -0.05], [0.2, -0.04], [0.2, 0.0], [0.17, 0.04], [0.11, 0.09], [0.0, 0.12]], "color": CHROME, "round": 0})
    G.append(rod("domeg", [0, 1.335, -0.38], [0, 1.355, -0.38], 0.205, GLOW))
    # rear face: panels, vents, brass band
    P.append(c("rp", [0, 0.55, -0.45], [1.6, 0.42, 0.04], DK, mode="sub", round=0))
    for k in range(9):
        P.append(c(f"rv{k}", [-0.64 + 0.16 * k, 0.55, -0.46], [0.07, 0.3, 0.12], DK, mode="sub", round=0))
    B.append(c("rbrass", [0, 0.82, -0.465], [2.1, 0.04, 0.02], BRASS, round=0.002))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G), ("Glass", 0.1, 0, GL)])


# ============================================================ crew bunk (open sides face +Z, ladder at +X end)
def bunk():
    P, M, B, A, G = [], [], [], [], []
    P.append(c("pl1", [0, 0.07, 0], [2.2, 0.14, 1.2], PEARL))
    P.append(c("pl2", [0, 0.17, 0], [2.12, 0.06, 1.12], PEARL))
    M.append(c("toe", [0, 0.05, 0.605], [2.0, 0.06, 0.02], CHROME, round=0.003))
    P.append(c("shell", [0, 1.1, 0], [2.1, 1.8, 1.1], PEARL, round=0.012))
    P.append(c("roof", [0, 2.0, 0], [2.2, 0.08, 1.2], PEARL, round=0.01))
    M.append(c("roofe", [0, 2.045, 0], [2.24, 0.025, 1.24], CHROME, round=0.003))
    # two bays, open toward +Z (x -0.45 .. 0.7), floors at 0.3 and 1.2
    for nm, y0 in (("lo", 0.3), ("up", 1.2)):
        P.append(c(nm + "bay", [0.125, y0 + 0.4, 0.15], [1.15, 0.8, 0.9], DK, mode="sub", round=0))
        M.append(grp(nm + "fr", [0, 0, 0], [c(nm + "fo", [0.125, y0 + 0.4, 0.57], [1.29, 0.94, 0.04], CHROME, round=0.004),
                                            c(nm + "fi", [0.125, y0 + 0.4, 0.57], [1.15, 0.8, 0.2], DK, mode="sub", round=0)]))
        P.append(c(nm + "mat", [0.125, y0 + 0.07, 0.15], [1.1, 0.14, 0.86], PEARL, round=0.02))
        A.append(c(nm + "blk", [0.2, y0 + 0.155, 0.15], [0.8, 0.03, 0.84], BLUE, round=0.01))
        P.append(c(nm + "pil", [-0.3, y0 + 0.19, 0.12], [0.36, 0.1, 0.5], PEARL, round=0.035))
        G.append(c(nm + "lamp", [0.125, y0 + 0.77, 0.4], [0.9, 0.025, 0.04], GLOW, round=0.002))
        B.append(c(nm + "sw", [0.77, y0 + 0.55, 0.57], [0.05, 0.1, 0.03], BRASS, round=0.003))
        M.append(c(nm + "rl", [0.125, y0 + 0.28, 0.585], [1.15, 0.04, 0.025], CHROME, round=0.004)) if nm == "up" else None
    for s in (-1, 1):
        for xx in (-0.45, 0.7):
            if nm: pass
    # band between decks: vent slots, glow strip, brass trim
    for k in range(9):
        P.append(c(f"vs{k}", [-0.35 + 0.15 * k, 1.04 + 0.0, 0.56], [0.06, 0.07, 0.1], DK, mode="sub", round=0))
    P.append(c("vband", [0.125, 1.07, 0.56], [1.4, 0.03, 0.04], DK, mode="sub", round=0))
    B.append(c("bband", [0.125, 1.1, 0.565], [1.4, 0.03, 0.02], BRASS, round=0.002))
    # ladder recess at +X end of the front, chrome rungs, brass rails
    P.append(c("lrec", [0.9, 0.95, 0.4], [0.24, 1.4, 0.5], DK, mode="sub", round=0))
    for k in range(7):
        M.append(c(f"rung{k}", [0.9, 0.38 + 0.19 * k, 0.37], [0.2, 0.045, 0.05], CHROME, round=0.01))
    for s in (-1, 1):
        B.append(c(f"lrail{s}", [0.9 + s * 0.1, 0.95, 0.33], [0.025, 1.4, 0.04], BRASS, round=0.004))
    M.append(c("lcap", [0.9, 1.7, 0.57], [0.3, 0.04, 0.04], CHROME, round=0.004))
    # locker block at the -X end: two doors with grooves, handles, vents
    P.append(c("lock", [-0.8, 1.0, 0.0], [0.5, 1.8, 1.22], PEARL, round=0.01))
    for nm, y in (("a", 0.62), ("b", 1.5)):
        for dx in (-0.2, 0.2):
            P.append(c(f"lg{nm}{dx}", [-0.8 + dx * 0.55, y, 0.61], [0.012, 0.7 if nm == "a" else 0.62, 0.04], DK, mode="sub", round=0))
        P.append(c(f"lgt{nm}", [-0.8, y + (0.35 if nm == "a" else 0.31), 0.61], [0.42, 0.012, 0.04], DK, mode="sub", round=0))
        P.append(c(f"lgb{nm}", [-0.8, y - (0.35 if nm == "a" else 0.31), 0.61], [0.42, 0.012, 0.04], DK, mode="sub", round=0))
        B.append(c(f"lh{nm}", [-0.68, y, 0.625], [0.04, 0.2, 0.04], BRASS, round=0.006))
        G.append(c(f"ll{nm}", [-0.92, y + 0.22, 0.625], [0.06, 0.03, 0.015], GLOW if nm == "a" else AMB, round=0.002))
    for k in range(5):
        P.append(c(f"lv{k}", [-0.8, 0.9 + 0.035 * k, 0.6], [0.2, 0.016, 0.06], DK, mode="sub", round=0))
    M.append(c("lplate", [-0.8, 1.15, 0.625], [0.34, 0.08, 0.02], CHROME, round=0.002))
    A.append(c("lacc", [-0.8, 1.15, 0.64], [0.28, 0.03, 0.008], CRIM, round=0.001))
    # corner posts with brass collars
    for xx in (-1.06, 1.06):
        for zz in (-0.58, 0.58):
            P.append(c(f"post{xx}{zz}", [xx, 1.1, zz], [0.12, 1.84, 0.1], PEARL, round=0.006))
            for y in (0.4, 1.1, 1.8):
                B.append(c(f"col{xx}{zz}{y}", [xx, y, zz], [0.14, 0.04, 0.12], BRASS, round=0.003))
    # +X end: round window, panel; -X end: grille panels
    P.append(c("exr", [1.06, 1.6, 0.0], [0.04, 0.5, 0.7], DK, mode="sub", round=0))
    M.append({"name": "port", "brush": "cylinder", "from": [1.07, 1.6, 0.0], "to": [1.125, 1.6, 0.0], "radius": 0.2, "color": CHROME, "round": 0})
    A.append({"name": "portc", "brush": "cylinder", "from": [1.1, 1.6, 0.0], "to": [1.135, 1.6, 0.0], "radius": 0.13, "color": BLUE, "round": 0})
    G.append({"name": "portg", "brush": "cylinder", "from": [1.13, 1.6, 0.0], "to": [1.145, 1.6, 0.0], "radius": 0.06, "color": GLOW, "round": 0})
    P.append(c("exl", [-1.06, 1.0, 0.0], [0.04, 1.3, 0.7], DK, mode="sub", round=0))
    for k in range(8):
        P.append(c(f"exv{k}", [-1.06, 0.55 + 0.17 * k, 0.0], [0.1, 0.05, 0.5], DK, mode="sub", round=0))
    # rear: panels, vents, brass band, glow
    for x in (-0.5, 0.45):
        P.append(c(f"rp{x}", [x, 1.1, -0.57], [0.7, 1.2, 0.04], DK, mode="sub", round=0))
        for k in range(6):
            P.append(c(f"rv{x}{k}", [x, 0.8 + 0.1 * k, -0.58], [0.5, 0.03, 0.1], DK, mode="sub", round=0))
    B.append(c("rbr", [0, 1.55, -0.57], [2.0, 0.04, 0.02], BRASS, round=0.002))
    G.append(c("rgl", [0, 0.35, -0.575], [1.8, 0.025, 0.012], GLOW, round=0.002))
    # roof: stepped lathe domes with brass collars and glow rings
    for x in (-0.35, 0.45):
        B.append({"name": f"rc{x}", "brush": "cylinder", "from": [x, 2.06, 0], "to": [x, 2.1, 0], "radius": 0.2, "color": BRASS, "round": 0})
        M.append({"name": f"rd{x}", "brush": "lathe", "at": [x, 2.2, 0], "profile": [[0.0, -0.1], [0.17, -0.09], [0.17, -0.05], [0.13, 0.0], [0.07, 0.07], [0.0, 0.1]], "color": CHROME, "round": 0})
        G.append({"name": f"rg{x}", "brush": "cylinder", "from": [x, 2.095, 0], "to": [x, 2.11, 0], "radius": 0.175, "color": GLOW, "round": 0})
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)])


T_ = {"furn_council_bench": bench, "furn_bridge_console": console, "furn_crew_bunk": bunk}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "space_opera" / "props" / "furniture" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
