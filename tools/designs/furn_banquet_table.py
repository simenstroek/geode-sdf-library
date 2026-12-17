"""Space opera: banquet table, cantina bar, cantina stool.
python tools/designs/furn_banquet_table.py [furn_banquet_table street_cantina_bar street_cantina_stool]"""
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


def ring(n, x, y0, y1, z, ro, ri, col):
    return grp(n, [0, 0, 0], [rod("o", [x, y0, z], [x, y1, z], ro, col), rod("i", [x, y0 - 0.02, z], [x, y1 + 0.02, z], ri, col, mode="sub")])


def lathe(n, at, prof, col):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0}


# ============================================================ banquet table: X long 3.5, Z 1.0, top at 0.9
def table():
    P, M, B, A, G = [], [], [], [], []
    for s in (1, -1):
        x = s * 1.2
        P += [c(f"f1{s}", [x, 0.04, 0], [0.56, 0.08, 0.94], PEARL), c(f"f2{s}", [x, 0.12, 0], [0.46, 0.08, 0.84], PEARL),
              c(f"bd{s}", [x, 0.43, 0], [0.34, 0.54, 0.72], PEARL), c(f"cp{s}", [x, 0.73, 0], [0.46, 0.06, 0.9], PEARL)]
        M += [c(f"tb{s}", [x, 0.165, 0], [0.48, 0.015, 0.86], CHROME, round=0.003), c(f"cb{s}", [x, 0.705, 0], [0.48, 0.015, 0.92], CHROME, round=0.003)]
        B += [c(f"bc{s}", [x, 0.185, 0], [0.37, 0.03, 0.75], BRASS, round=0.003), c(f"bc2{s}", [x, 0.69, 0], [0.37, 0.03, 0.75], BRASS, round=0.003)]
        for sz in (1, -1):                                      # corner knuckles on the foot
            P.append(c(f"kn{s}{sz}", [x + s * 0.27, 0.05, sz * 0.4], [0.1, 0.1, 0.14], PEARL))
        for ox in (s,):                                         # big faces (+-X): recess with vents, glow line, accent
            fx = x + ox * 0.17
            P.append(c(f"rc{s}", [fx, 0.43, 0], [0.06, 0.4, 0.5], DK, mode="sub", round=0))
            for k in range(5):
                P.append(c(f"vt{s}{k}", [fx - ox * 0.02, 0.28 + 0.045 * k, 0], [0.1, 0.02, 0.4], DK, mode="sub", round=0))
            P.append(c(f"vw{s}", [fx - ox * 0.02, 0.58, 0], [0.1, 0.08, 0.4], DK, mode="sub", round=0))
            A.append(c(f"ac{s}", [fx - ox * 0.015, 0.575, 0], [0.04, 0.05, 0.36], BLUE if s > 0 else CRIM, round=0.002))
            G.append(c(f"gl{s}", [fx - ox * 0.012, 0.58, 0], [0.03, 0.012, 0.3], GLOW, round=0.001))
            B.append(c(f"bar{s}", [fx + ox * 0.0, 0.69 - 0.0, 0], [0.04, 0.02, 0.5], BRASS, round=0.002))
        for sz in (1, -1):                                      # narrow faces (+-Z): vertical slots + brass pilaster
            P.append(c(f"sv{s}{sz}", [x, 0.43, sz * 0.36], [0.14, 0.36, 0.06], DK, mode="sub", round=0))
            G.append(c(f"sg{s}{sz}", [x, 0.43, sz * 0.352], [0.04, 0.28, 0.03], GLOW, round=0.001))
            B.append(c(f"sb{s}{sz}", [x + 0.12, 0.43, sz * 0.375], [0.03, 0.4, 0.035], BRASS, round=0.002))
            B.append(c(f"sb2{s}{sz}", [x - 0.12, 0.43, sz * 0.375], [0.03, 0.4, 0.035], BRASS, round=0.002))
    # apron beam between the pedestals, with chrome rail, slots and brass studs
    P += [c("apr", [0, 0.67, 0], [2.4, 0.12, 0.5], PEARL), c("aprc", [0, 0.6, 0], [2.4, 0.05, 0.3], PEARL)]
    M.append(c("rl1", [0, 0.64, 0.255], [2.4, 0.02, 0.012], CHROME, round=0.003))
    M.append(c("rl2", [0, 0.64, -0.255], [2.4, 0.02, 0.012], CHROME, round=0.003))
    for k in range(9):
        for sz in (1, -1):
            P.append(c(f"as{k}{sz}", [-0.88 + 0.22 * k, 0.69, sz * 0.25], [0.12, 0.04, 0.05], DK, mode="sub", round=0))
        G.append(c(f"ag{k}", [-0.88 + 0.22 * k, 0.569, 0], [0.1, 0.012, 0.2], GLOW, round=0.001))
    # top: slab, chrome edge, inlaid step
    P += [c("top", [0, 0.82, 0], [3.5, 0.1, 1.0], PEARL, round=0.012), c("top2", [0, 0.89, 0], [3.3, 0.04, 0.84], PEARL),
          c("under", [0, 0.755, 0], [3.3, 0.03, 0.9], PEARL)]
    M += [c("edge", [0, 0.8, 0], [3.54, 0.03, 1.04], CHROME, round=0.004), c("edge2", [0, 0.865, 0], [3.34, 0.012, 0.88], CHROME, round=0.003)]
    B += [c("lip", [0, 0.775, 0], [3.52, 0.012, 1.02], BRASS, round=0.002)]
    P.append(c("rec", [0, 0.9, 0], [2.7, 0.04, 0.24], DK, mode="sub", round=0))             # inlaid recess strip
    for k in range(4):
        P.append(c(f"rcs{k}", [-1.0 + 0.66 * k + 0.0, 0.9, 0], [0.04, 0.04, 0.4], DK, mode="sub", round=0, ))
    A.append(c("inb", [0, 0.884, 0], [2.64, 0.01, 0.2], BLUE, round=0.002))
    for k in range(5):
        A.append(c(f"inr{k}", [-1.2 + 0.6 * k, 0.89, 0], [0.18, 0.012, 0.2], CRIM, round=0.001)) if k % 2 == 0 else None
    G += [c("gl1", [0, 0.894, 0.08], [2.5, 0.008, 0.012], GLOW, round=0.001), c("gl2", [0, 0.894, -0.08], [2.5, 0.008, 0.012], GLOW, round=0.001)]
    B += [c("bf1", [0, 0.892, 0.115], [2.66, 0.012, 0.012], BRASS, round=0.001), c("bf2", [0, 0.892, -0.115], [2.66, 0.012, 0.012], BRASS, round=0.001)]
    for k in range(3):
        x = -0.9 + 0.9 * k
        B.append(rod(f"cc{k}", [x, 0.884, 0], [x, 0.9, 0], 0.07, BRASS))
        M.append(lathe(f"cd{k}", [x, 0.945, 0], [[0.0, -0.045], [0.065, -0.04], [0.065, -0.025], [0.05, 0.0], [0.03, 0.03], [0.0, 0.045]], CHROME))
        G.append(rod(f"cg{k}", [x, 0.9, 0], [x, 0.906, 0], 0.075, GLOW))
    # end faces of the slab: slots, brass band, accent
    for s in (1, -1):
        P.append(c(f"es{s}", [s * 1.75, 0.82, 0], [0.06, 0.05, 0.6], DK, mode="sub", round=0))
        for k in (-1, 0, 1):
            P.append(c(f"ev{s}{k}", [s * 1.75, 0.82, 0.3 * k + (0 if k == 0 else -0.0)], [0.1, 0.07, 0.03], DK, mode="sub", round=0))
        A.append(c(f"ea{s}", [s * 1.735, 0.82, 0], [0.04, 0.03, 0.48], CRIM if s < 0 else BLUE, round=0.002))
        G.append(c(f"eg{s}", [s * 1.752, 0.82, 0], [0.012, 0.012, 0.4], GLOW, round=0.001))
        B.append(c(f"eb{s}", [s * 1.775, 0.87, 0], [0.012, 0.03, 0.9], BRASS, round=0.002))
        M.append(c(f"ec{s}", [s * 1.66, 0.89, 0.0], [0.1, 0.03, 0.9], CHROME, round=0.003))
        for sz in (1, -1):
            B.append(rod(f"nb{s}{sz}", [s * 1.75, 0.74, sz * 0.4], [s * 1.75, 0.78, sz * 0.4], 0.04, BRASS))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)])


# ============================================================ cantina bar: X 3.0, customer side +Z, counter top 1.1, back unit 1.2
def bar():
    P, M, B, A, G, GL = [], [], [], [], [], []
    P += [c("pl", [0, 0.06, 0.05], [3.0, 0.12, 1.0], PEARL), c("pl2", [0, 0.14, 0.05], [2.9, 0.04, 0.92], PEARL)]
    M.append(c("toe", [0, 0.05, 0.56], [2.7, 0.05, 0.02], CHROME, round=0.003))
    P.append(c("body", [0, 0.58, 0.05], [2.7, 0.84, 0.64], PEARL))
    # plank front: grooves, bolted plates, studs
    for k in range(13):
        P.append(c(f"pg{k}", [-1.2 + 0.2 * k, 0.55, 0.37], [0.012, 0.76, 0.04], DK, mode="sub", round=0))
    P.append(c("pgt", [0, 0.97, 0.37], [2.6, 0.012, 0.04], DK, mode="sub", round=0))
    P.append(c("pgb", [0, 0.17, 0.37], [2.6, 0.012, 0.04], DK, mode="sub", round=0))
    for k, (x, w, y, h) in enumerate(((-0.9, 0.5, 0.62, 0.4), (0.2, 0.36, 0.42, 0.34), (0.95, 0.5, 0.64, 0.36))):
        P.append(c(f"pp{k}", [x, y, 0.37], [w + 0.04, h + 0.04, 0.04], DK, mode="sub", round=0))
        M.append(c(f"pl{k}", [x, y, 0.36], [w, h, 0.03], CHROME, round=0.004))
        A.append(c(f"pa{k}", [x, y, 0.378], [w - 0.12, h - 0.14, 0.01], BLUE if k != 1 else CRIM, round=0.002))
        for sx in (1, -1):
            for sy in (1, -1):
                B.append(rod(f"bt{k}{sx}{sy}", [x + sx * (w / 2 - 0.04), y + sy * (h / 2 - 0.04), 0.375], [x + sx * (w / 2 - 0.04), y + sy * (h / 2 - 0.04), 0.4], 0.016, BRASS))
    # footrail with brackets
    M.append(rod("frail", [-1.2, 0.2, 0.46], [1.2, 0.2, 0.46], 0.025, CHROME))
    for k in range(5):
        M.append(c(f"fb{k}", [-1.2 + 0.6 * k, 0.2, 0.42], [0.05, 0.05, 0.1], CHROME, round=0.004))
    # counter top: slab, chrome nosing, stepped lip, glow under the edge
    P += [c("top", [0, 1.04, 0.05], [3.0, 0.1, 0.92], PEARL, round=0.012), c("top2", [0, 1.1, -0.0], [2.7, 0.03, 0.6], PEARL)]
    M += [c("nose", [0, 1.03, 0.51], [3.0, 0.07, 0.04], CHROME, round=0.006), c("trim", [0, 1.118, 0.27], [2.74, 0.012, 0.03], CHROME, round=0.002)]
    B.append(c("topb", [0, 0.985, 0.45], [2.96, 0.014, 0.1], BRASS, round=0.002))
    G.append(c("lipg", [0, 0.975, 0.5], [2.8, 0.014, 0.012], GLOW, round=0.001))
    P.append(c("tslot", [0, 1.1, 0.05], [1.8, 0.04, 0.1], DK, mode="sub", round=0))
    for k in range(5):
        A.append(c(f"ts{k}", [-0.6 + 0.3 * k, 1.085, 0.05], [0.2, 0.012, 0.09], BLUE if k % 2 else CRIM, round=0.001))
    # back unit: shelf bays with bottles
    P.append(c("bu", [0, 0.68, -0.47], [3.0, 1.1, 0.26], PEARL))
    P.append(c("bu2", [0, 0.2, -0.47], [2.9, 0.1, 0.3], PEARL))
    M += [c("bcap", [0, 1.185, -0.47], [3.04, 0.03, 0.3], CHROME, round=0.004), c("bst", [0, 0.14, -0.47], [2.92, 0.02, 0.28], CHROME, round=0.003)]
    for r, y in enumerate((0.55, 0.9)):
        for k in range(5):
            x = -1.15 + 0.575 * k
            P.append(c(f"by{r}{k}", [x, y, -0.55], [0.5, 0.3, 0.2], DK, mode="sub", round=0))
            B.append(c(f"shf{r}{k}", [x, y - 0.155, -0.475], [0.5, 0.02, 0.17], BRASS, round=0.002))
            G.append(c(f"bg{r}{k}", [x, y + 0.14, -0.47], [0.4, 0.012, 0.012], GLOW if (r + k) % 2 else AMB, round=0.001))
            for j in (-1, 0, 1):
                gx = x + 0.14 * j
                h = 0.2 + 0.03 * ((k + j + r) % 3)
                GL.append(lathe(f"bo{r}{k}{j}", [gx, y - 0.145 + h / 2, -0.5],
                                [[0.036, -h / 2], [0.038, -h / 2 + 0.01], [0.036, 0.0 - 0.0 + 0.02], [0.02, h / 2 - 0.05], [0.014, h / 2 - 0.03], [0.014, h / 2]], [GLASS, GLASS, GLASS][0]))
    for k in range(6):
        B.append(c(f"bp{k}", [-1.44 + 0.576 * k, 0.68, -0.335], [0.04, 1.0, 0.03], BRASS, round=0.003)) if k in (0, 5) else None
    for k in range(5):
        P.append(c(f"vn{k}", [-1.0 + 0.5 * k, 0.2, -0.33], [0.3, 0.05, 0.06], DK, mode="sub", round=0))
    # end posts: stout, stepped, banded, with finials; end faces carry slots and a port
    for s in (1, -1):
        x = s * 1.5
        P += [c(f"ep{s}", [x, 0.64, 0.0], [0.2, 1.08, 1.1], PEARL), c(f"epc{s}", [x, 1.19, 0.0], [0.26, 0.04, 1.16], PEARL)]
        M += [c(f"epb{s}", [x, 0.19, 0.0], [0.24, 0.03, 1.14], CHROME, round=0.003), c(f"epb2{s}", [x, 1.15, 0.0], [0.24, 0.02, 1.14], CHROME, round=0.003)]
        B += [c(f"epr{s}", [x, 0.66, 0.0], [0.23, 0.03, 1.13], BRASS, round=0.003)]
        P.append(c(f"epr1{s}", [s * 1.6, 0.9, 0.0], [0.06, 0.34, 0.7], DK, mode="sub", round=0))
        for k in range(4):
            P.append(c(f"epv{s}{k}", [s * 1.6, 0.25 + 0.09 * k, 0.0], [0.1, 0.03, 0.7], DK, mode="sub", round=0))
        A.append(c(f"epa{s}", [s * 1.585, 0.9, 0.0], [0.04, 0.24, 0.56], BLUE if s > 0 else CRIM, round=0.002))
        M.append(rod(f"epp{s}", [s * 1.58, 0.45, 0.0], [s * 1.61, 0.45, 0.0], 0.1, CHROME))
        G.append(rod(f"epg{s}", [s * 1.605, 0.45, 0.0], [s * 1.62, 0.45, 0.0], 0.05, GLOW))
        for sz in (1, -1):
            P.append(c(f"epf{s}{sz}", [x, 0.64, sz * 0.555], [0.14, 0.7, 0.04], DK, mode="sub", round=0))
            G.append(c(f"epfg{s}{sz}", [x, 0.64, sz * 0.545], [0.04, 0.5, 0.012], GLOW, round=0.001))
        B.append(rod(f"fc{s}", [x, 1.23, 0.0], [x, 1.25, 0.0], 0.1, BRASS))
        M.append(lathe(f"fn{s}", [x, 1.3, 0.0], [[0.0, -0.05], [0.09, -0.045], [0.09, -0.02], [0.065, 0.01], [0.035, 0.04], [0.0, 0.055]], CHROME))
    return module([("Pearl", 0.4, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G), ("Glass", 0.1, 0, GL)])


# ============================================================ cantina stool: 0.5 dia, 0.8 high
def stool():
    P, M, B, A, G = [], [], [], [], []
    P += [rod("f1", [0, 0, 0], [0, 0.04, 0], 0.25, PEARL), rod("f2", [0, 0.04, 0], [0, 0.085, 0], 0.2, PEARL)]
    P.append(rod("fcut", [0, 0.05, 0], [0, 0.09, 0], 0.16, DK, mode="sub"))
    P.append(grp("fring", [0, 0, 0], [rod("a", [0, 0.04, 0], [0, 0.075, 0], 0.205, PEARL), rod("b", [0, 0.03, 0], [0, 0.08, 0], 0.15, PEARL, mode="sub")])) if False else None
    M.append(ring("frm", 0, 0.04, 0.052, 0, 0.215, 0.17, CHROME))
    for k in range(8):                                          # bolts, with sunk collars
        a = math.pi / 4 * k + math.pi / 8
        x, z = 0.19 * math.cos(a), 0.19 * math.sin(a)
        M.append(rod(f"bh{k}", [x, 0.05, z], [x, 0.068, z], 0.02, CHROME))
        B.append(rod(f"bc{k}", [x, 0.052, z], [x, 0.058, z], 0.028, BRASS))
        P.append(c(f"nt{k}", [0.235 * math.cos(a + math.pi / 8), 0.02, 0.235 * math.sin(a + math.pi / 8)], [0.06, 0.02, 0.05], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a + math.pi / 8)), 0]))
    P.append(lathe("ped", [0, 0.38, 0], [[0.13, -0.29], [0.13, -0.25], [0.08, -0.2], [0.07, -0.1], [0.07, 0.05], [0.08, 0.15], [0.125, 0.25], [0.125, 0.3]], PEARL))
    B += [rod("pc1", [0, 0.2, 0], [0, 0.23, 0], 0.095, BRASS), rod("pc2", [0, 0.58, 0], [0, 0.61, 0], 0.1, BRASS)]
    M.append(ring("frail", 0, 0.34, 0.37, 0, 0.21, 0.185, CHROME))
    for k in range(4):                                          # spokes: pedestal to footrest ring
        a = math.pi / 2 * k + math.pi / 4
        x, z = 0.14 * math.cos(a), 0.14 * math.sin(a)
        M.append(c(f"sp{k}", [x, 0.355, z], [0.14, 0.03, 0.04], CHROME, round=0.004, rotate=[0, R(-math.degrees(a)), 0]))
    P.append(rod("seat", [0, 0.64, 0], [0, 0.74, 0], 0.245, PEARL))
    P.append(rod("seat2", [0, 0.62, 0], [0, 0.65, 0], 0.17, PEARL))
    for k in range(8):                                          # slots in the seat skirt
        a = math.pi / 4 * k
        P.append(c(f"sl{k}", [0.25 * math.cos(a), 0.69, 0.25 * math.sin(a)], [0.06, 0.04, 0.09], DK, mode="sub", round=0, rotate=[0, R(-math.degrees(a)), 0]))
        G.append(c(f"sg{k}", [0.236 * math.cos(a), 0.69, 0.236 * math.sin(a)], [0.02, 0.02, 0.06], GLOW, round=0.001, rotate=[0, R(-math.degrees(a)), 0]))
    M.append(ring("rim", 0, 0.725, 0.755, 0, 0.26, 0.2, CHROME))
    B.append(ring("rimb", 0, 0.66, 0.672, 0, 0.252, 0.238, BRASS))
    A.append(lathe("cush", [0, 0.77, 0], [[0.0, -0.025], [0.2, -0.02], [0.215, -0.005], [0.2, 0.015], [0.12, 0.028], [0.0, 0.032]], BLUE))
    G.append(ring("cg", 0, 0.745, 0.752, 0, 0.205, 0.195, GLOW))
    return module([("Pearl", 0.35, 0, P), ("Chrome", 0.15, 1, M), ("Brass", 0.3, 0.9, B), ("Accent", 0.5, 0.1, A), ("Glow", 0.3, 0, G)])


T_ = {("props", "furniture", "furn_banquet_table"): table, ("props", "street", "street_cantina_bar"): bar, ("props", "street", "street_cantina_stool"): stool}
if __name__ == "__main__":
    for (a, b, name), fn in T_.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        d = ROOT / "space_opera" / a / b / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
