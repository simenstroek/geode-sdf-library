"""Cyberpunk: fire escape, spiral service stair, caged balcony. python tools/designs/stairs_fire_escape.py stairs_fire_escape stairs_spiral_tower balcony_slab_cage"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/stairs_balconies"
CREAM, TEAL, DTEAL, ORG, STEEL, DSTEEL, DK, CON = "#ece6d0", "#2f9a9c", "#1b5a5c", "#e8801e", "#b4bcc2", "#6c747a", "#101214", "#c4bfb0"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, at, size, col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [round(v, 4) for v in a], [round(v, 4) for v in b], r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.3)
    return o


def module(layers, clip=None):
    out = []
    for name, rough, met, shapes in layers:
        if clip:
            shapes = shapes + [c("clip", *clip, "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def bolt(n, p, d, col=STEEL, r=0.02, h=0.025):
    """bolt head at p, sticking out along unit vector d"""
    return rod(n, p, [p[i] + d[i] * h for i in range(3)], r, col)


# ------------------------------------------------------------------ fire escape
RISER, RUN, N = 0.1875, 0.2625, 8
SLOPE = RISER / RUN
ANG = math.degrees(math.atan(SLOPE))


def flight(tag, x, z0, d, y0, M, A):
    zp = lambda p: z0 + d * p
    yl = lambda p: y0 + RISER + p * SLOPE          # nosing line
    for i in range(N):
        yt = y0 + (i + 1) * RISER
        zc = zp((i + 0.5) * RUN)
        M += [c(f"{tag}t{i}", [x, yt - 0.02, zc], [1.12, 0.04, RUN + 0.004], STEEL, round=0.004),
              c(f"{tag}sl{i}", [x, yt - 0.02, zc], [0.04, 0.12, 0.14], DK, mode="sub", round=0, repeat={"linear": [10, 1, 1], "steps": [0.1, 0, 0]}),
              c(f"{tag}rc{i}", [x, yt, zp(i * RUN + 0.03)], [1.0, 0.03, 0.05], "#6c747a", mode="sub", round=0)]
        A.append(c(f"{tag}hz{i}", [x, yt - 0.01, zp(i * RUN + 0.03)], [0.1, 0.016, 0.044], ORG, round=0, repeat={"linear": [5, 1, 1], "steps": [0.2, 0, 0]}))
        # riser plate stiffener under tread
        M.append(c(f"{tag}ang{i}", [x, yt - 0.07, zp(i * RUN + 0.02)], [1.0, 0.06, 0.03], CREAM, round=0.004))
    rot = ANG * (1 if d < 0 else -1)
    L, pm = 2.6, 1.0
    for s in (-1, 1):
        xs = x + s * 0.57
        ym, zm = yl(pm) - 0.06, zp(pm)
        M += [c(f"{tag}str{s}", [xs, ym, zm], [0.06, 0.3, L], TEAL, rotate=[rot, 0, 0], round=0.004),
              c(f"{tag}grv{s}", [xs + s * 0.03, ym, zm], [0.03, 0.05, 2.2], DTEAL, mode="sub", rotate=[rot, 0, 0], round=0)]
        for k in (0, 2, 4, 6):
            p = k * RUN + 0.13
            M.append(bolt(f"{tag}bt{s}{k}", [xs + s * 0.012, yl(p) - 0.06, zp(p)], [s, 0, 0], STEEL, 0.02, 0.04))
        # rails: posts, cream top and mid rail, balusters
        for k in range(N):
            p = k * RUN
            if k in (0, 2, 4, 7):
                M.append(rod(f"{tag}po{s}{k}", [xs, yl(p) - 0.12, zp(p)], [xs, yl(p) + 0.95, zp(p)], 0.035, CREAM))
                M.append(c(f"{tag}pc{s}{k}", [xs, yl(p) + 0.97, zp(p)], [0.09, 0.04, 0.09], ORG if False else DSTEEL, round=0.01))
            else:
                M.append(rod(f"{tag}ba{s}{k}", [xs, yl(p), zp(p)], [xs, yl(p) + 0.93, zp(p)], 0.02, STEEL))
        for h, r, col in ((0.95, 0.03, CREAM), (0.5, 0.025, CREAM)):
            M.append(rod(f"{tag}rl{s}{h}", [xs, yl(0) + h, zp(0)], [xs, yl(7 * RUN) + h, zp(7 * RUN)], r, col))


def landing(tag, x0, x1, z0, z1, ytop, M, A, rails, slots, legs):
    w, dp = x1 - x0, z1 - z0
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    M += [c(f"{tag}pl", [xc, ytop - 0.025, zc], [w, 0.05, dp], STEEL, round=0.004),
          c(f"{tag}sl", [xc, ytop - 0.025, zc], [0.045, 0.12, 0.11], DK, mode="sub", round=0, repeat={"linear": [slots[0], 1, slots[1]], "steps": [slots[2], 0, slots[3]]})]
    # edge channels and joists
    for nm, e0, e1, zz in (("a", x0, x1, z0 + 0.025), ("b", x0, x1, z1 - 0.025)):
        if nm == "a" and tag == "t":
            continue
        M.append(c(f"{tag}ch{nm}", [xc, ytop - 0.07, zz], [w, 0.1, 0.05], CREAM, round=0.004))
    for nm, xx in (("l", x0 + 0.025), ("r", x1 - 0.025)):
        M.append(c(f"{tag}cs{nm}", [xx, ytop - 0.07, zc], [0.05, 0.1, dp], CREAM, round=0.004))
    for i, xx in enumerate((xc - w / 4, xc, xc + w / 4)):
        M.append(c(f"{tag}jo{i}", [xx, ytop - 0.11, zc], [0.06, 0.12, dp - 0.1], DSTEEL, round=0.004))
    # hazard recess on the three outer edges
    edges = [("b", [xc, ytop, z1 - 0.1], [w - 0.3, 0.03, 0.08], [(w - 0.3) / 0.2])]
    for nm, xx in (("l", x0 + 0.1), ("r", x1 - 0.1)):
        edges.append((nm, [xx, ytop, zc], [0.08, 0.03, dp - 0.3], None))
    for nm, at, sz, n in edges:
        M.append(c(f"{tag}hr{nm}", at, sz, DSTEEL, mode="sub", round=0))
    nb = int((w - 0.3) / 0.2)
    A.append(c(f"{tag}hzb", [xc, ytop - 0.01, z1 - 0.1], [0.1, 0.016, 0.074], ORG, round=0, repeat={"linear": [nb, 1, 1], "steps": [0.2, 0, 0]}))
    nz = int((dp - 0.3) / 0.2)
    for nm, xx in (("l", x0 + 0.1), ("r", x1 - 0.1)):
        A.append(c(f"{tag}hz{nm}", [xx, ytop - 0.01, zc], [0.074, 0.016, 0.1], ORG, round=0, repeat={"linear": [1, 1, nz], "steps": [0, 0, 0.2]}))
    # rails along listed edges: ("back"|"left"|"right"|"front")
    ry = ytop + 0.95
    for side in rails:
        if side in ("back", "front"):
            zz = z0 + 0.03 if side == "back" else z1 - 0.03
            pts = [(x0 + 0.03, zz), (x1 - 0.03, zz)]
            n = int(w / 0.65) + 1
            M += [rod(f"{tag}{side}{h}", [pts[0][0], ytop + h, zz], [pts[1][0], ytop + h, zz], r, CREAM) for h, r in ((0.95, 0.03), (0.5, 0.025))]
            for i in range(n + 1):
                xx = x0 + 0.03 + i * (w - 0.06) / n
                M.append(rod(f"{tag}{side}p{i}", [xx, ytop - 0.1, zz], [xx, ry, zz], 0.035, CREAM))
                if i < n:
                    for j in range(1, 4):
                        xb = xx + j * (w - 0.06) / n / 4
                        M.append(rod(f"{tag}{side}b{i}{j}", [xb, ytop, zz], [xb, ry - 0.02, zz], 0.02, STEEL))
        else:
            xx = x0 + 0.03 if side == "left" else x1 - 0.03
            M += [rod(f"{tag}{side}{h}", [xx, ytop + h, z0 + 0.03], [xx, ytop + h, z1 - 0.03], r, CREAM) for h, r in ((0.95, 0.03), (0.5, 0.025))]
            n = max(1, int(dp / 0.6))
            for i in range(n + 1):
                zz = z0 + 0.03 + i * (dp - 0.06) / n
                M.append(rod(f"{tag}{side}p{i}", [xx, ytop - 0.1, zz], [xx, ry, zz], 0.035, CREAM))
                if i < n:
                    for j in range(1, 4):
                        zb = zz + j * (dp - 0.06) / n / 4
                        M.append(rod(f"{tag}{side}b{i}{j}", [xx, ytop, zb], [xx, ry - 0.02, zb], 0.02, STEEL))
    # legs with feet and bolts
    for i, (lx, lz) in enumerate(legs):
        M += [c(f"{tag}lg{i}", [lx, (ytop - 0.05) / 2, lz], [0.12, ytop - 0.05, 0.12], TEAL, round=0.004),
              c(f"{tag}ft{i}", [lx, 0.015, lz], [0.32, 0.03, 0.32], DSTEEL, round=0.004),
              c(f"{tag}lc{i}", [lx, ytop - 0.075, lz], [0.17, 0.05, 0.17], DSTEEL, round=0.004)]
        for j, (dx, dz) in enumerate(((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12))):
            M.append(rod(f"{tag}fb{i}{j}", [lx + dx, 0.03, lz + dz], [lx + dx, 0.06, lz + dz], 0.02, STEEL))


def fire_escape():
    M, A = [], []
    flight("L", -0.66, 1.4, -1, 0.0, M, A)
    flight("U", 0.66, -0.7, 1, 1.5, M, A)
    # foot plate of the lower flight
    M += [c("foot", [-0.66, 0.02, 1.38], [1.3, 0.04, 0.4], DSTEEL, round=0.004)]
    M += [bolt(f"fbt{i}", [-0.66 + dx, 0.04, 1.38 + dz], [0, 1, 0], STEEL, 0.02, 0.03) for i, (dx, dz) in enumerate(((-0.5, -0.12), (0.5, -0.12), (-0.5, 0.12), (0.5, 0.12)))]
    landing("m", -1.34, 1.34, -1.7, -0.7, 1.5, M, A, ["back", "left", "right"], (21, 6, 0.11, 0.15),
            [(-1.27, -0.78), (1.27, -0.78), (-1.27, -1.64), (1.27, -1.64)])
    landing("t", 0.04, 1.30, 1.4, 2.1, 3.0, M, A, ["front", "left", "right"], (9, 4, 0.12, 0.16),
            [(0.1, 2.04), (1.24, 2.04), (1.24, 1.56)])
    # x-braces, mid landing back and sides; top landing front and side
    for sx in (-1.27, 1.27):
        M.append(rod(f"msb{sx}", [sx, 0.12, -1.64], [sx, 1.36, -0.78], 0.03, STEEL))
        M.append(rod(f"msc{sx}", [sx, 0.12, -0.78], [sx, 1.36, -1.64], 0.03, STEEL))
    M += [rod("mbb", [-1.27, 0.12, -1.64], [1.27, 1.36, -1.64], 0.03, STEEL), rod("mbc", [1.27, 0.12, -1.64], [-1.27, 1.36, -1.64], 0.03, STEEL),
          rod("tfb", [0.1, 0.12, 2.04], [1.24, 2.86, 2.04], 0.03, STEEL), rod("tfc", [1.24, 0.12, 2.04], [0.1, 2.86, 2.04], 0.03, STEEL),
          rod("tsb", [1.24, 0.12, 2.04], [1.24, 2.86, 1.56], 0.03, STEEL)]
    # wall brackets: plates with bolts and lugs on the back of the mid landing
    for sx in (-0.7, 0.7):
        M += [c(f"wp{sx}", [sx, 1.3, -1.715], [0.5, 0.42, 0.04], DSTEEL, round=0.006),
              c(f"wl{sx}", [sx, 1.45, -1.69], [0.2, 0.1, 0.08], TEAL, round=0.006)]
        M += [bolt(f"wb{sx}{i}", [sx + dx, 1.3 + dy, -1.735], [0, 0, -1], STEEL, 0.025, 0.03) for i, (dx, dy) in enumerate(((-0.18, -0.15), (0.18, -0.15), (-0.18, 0.15), (0.18, 0.15)))]
    return module([("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)], clip=([0, 3.0, 0], [10, 6, 10]))


# ------------------------------------------------------------------ spiral service stair
def pol(r, a, y):
    t = math.radians(a)
    return [r * math.cos(t), y, -r * math.sin(t)]


def spiral():
    M, A = [], []
    NT, RS = 13, 0.2
    STEP = 360 / NT
    a_of = lambda i: -90 + i * STEP
    # column, base, collars
    M += [rod("col", [0, 0, 0], [0, 3.45, 0], 0.16, TEAL),
          rod("base", [0, 0, 0], [0, 0.09, 0], 0.6, DSTEEL),
          rod("basehub", [0, 0.09, 0], [0, 0.14, 0], 0.26, CREAM),
          rod("cap", [0, 3.45, 0], [0, 3.52, 0], 0.23, DSTEEL),
          rod("capr", [0, 3.52, 0], [0, 3.55, 0], 0.16, CREAM),
          rod("basegr", [0, 0.08, 0], [0, 0.1, 0], 0.5, "#4a525a", mode="sub")]
    M[-1] = rod("basegr", [0, 0.07, 0], [0, 0.12, 0], 0.5, "#4a525a", mode="sub")
    for i in range(6):
        a = i * 60 + 30
        M.append(bolt(f"bb{i}", pol(0.43, a, 0.09), [0, 1, 0], STEEL, 0.03, 0.03))
    A += [rod("lamp", [0, 3.28, 0], [0, 3.38, 0], 0.19, ORG)]
    for i in range(NT):
        a, yt = a_of(i), (i + 1) * RS
        cen = lambda r, y: pol(r, a, y)
        M.append(c(f"t{i}", cen(0.7, yt - 0.025), [0.6, 0.05, 0.44], STEEL, rotate=[0, a, 0], round=0.004))
        for j in range(5):
            tt = (j - 2) * 0.08
            t = math.radians(a)
            p = pol(0.7, a, yt - 0.025)
            p = [p[0] + tt * math.sin(t), p[1], p[2] + tt * math.cos(t)]
            M.append(c(f"sl{i}{j}", p, [0.34, 0.1, 0.035], DK, mode="sub", rotate=[0, a, 0], round=0))
        # hazard recess near the outer edge: dashes across the tread
        M.append(c(f"hr{i}", cen(0.92, yt), [0.07, 0.03, 0.36], DSTEEL, mode="sub", rotate=[0, a, 0], round=0))
        t = math.radians(a)
        for j in range(3):
            tt = (j - 1) * 0.12
            p = pol(0.92, a, yt - 0.01)
            A.append(c(f"hz{i}{j}", [p[0] + tt * math.sin(t), p[1], p[2] + tt * math.cos(t)], [0.064, 0.016, 0.08], ORG, rotate=[0, a, 0], round=0))
        M += [c(f"nk{i}", cen(0.29, yt - 0.025), [0.34, 0.05, 0.17], STEEL, rotate=[0, a, 0], round=0.004),
              c(f"st{i}", cen(0.72, yt - 0.095), [0.52, 0.08, 0.04], CREAM, rotate=[0, a, 0], round=0.004),
              rod(f"cl{i}", [0, yt - 0.085, 0], [0, yt - 0.02, 0], 0.21, CREAM)]
        for s in (-1, 1):
            p = pol(0.3, a, yt)
            M.append(bolt(f"nb{i}{s}", [p[0] + s * 0.05 * math.sin(t), yt, p[2] + s * 0.05 * math.cos(t)], [0, 1, 0], STEEL, 0.02, 0.02))
        # outer post, kick panel with slots, rails
        pp = pol(0.975, a, 0)
        M.append(rod(f"po{i}", [pp[0], yt - 0.05, pp[2]], [pp[0], yt + 0.9, pp[2]], 0.035, CREAM))
        M.append(c(f"pn{i}", cen(0.99, yt + 0.2), [0.03, 0.4, 0.4], TEAL, rotate=[0, a, 0], round=0.004))
        for j in (0, 1):
            M.append(c(f"pns{i}{j}", cen(0.99, yt + 0.12 + 0.12 * j), [0.08, 0.04, 0.3], DK, mode="sub", rotate=[0, a, 0], round=0))
        if i:
            pq = pol(0.975, a_of(i - 1), 0)
            for h, r in ((0.9, 0.03), (0.6, 0.025)):
                M.append(rod(f"rl{i}{h}", [pq[0], i * RS + h, pq[2]], [pp[0], yt + h, pp[2]], r, CREAM))
    # top deck: half disc, slotted, with entry-edge hazard recess and arc rail
    phi = a_of(NT) + STEP - 13.8 + 90  # centre direction of the half disc
    phi = a_of(NT - 1) + STEP - 13.8 + 90
    yd = (NT + 1) * RS
    kids = [rod("dk", [0, yd - 0.06, 0], [0, yd, 0], 1.0, STEEL),
            c("dkcut", [-1.2 * math.cos(math.radians(phi)), yd - 0.03, 1.2 * math.sin(math.radians(phi))], [2.4, 0.5, 2.4], "#444444", mode="sub", rotate=[0, phi, 0], round=0)]
    ph = math.radians(phi)
    uv = lambda u, v, y: [u * math.cos(ph) + v * math.sin(ph), y, -u * math.sin(ph) + v * math.cos(ph)]
    for iu in range(6):
        for iv in range(-6, 7):
            u, v = 0.32 + iu * 0.115, iv * 0.12
            if u * u + v * v > 0.86 ** 2 or u * u + v * v < 0.3 ** 2:
                continue
            kids.append(c(f"ds{iu}{iv}", uv(u, v, yd - 0.03), [0.07, 0.1, 0.04], DK, mode="sub", rotate=[0, phi, 0], round=0))
    kids.append(c("dhr", uv(0.08, 0, yd), [0.07, 0.03, 1.5], DSTEEL, mode="sub", rotate=[0, phi, 0], round=0))
    M.append({"name": "deck", "at": [0, 0, 0], "children": kids})
    for k in range(7):
        A.append(c(f"dz{k}", uv(0.08, (k - 3) * 0.2, yd - 0.01), [0.064, 0.016, 0.1], ORG, rotate=[0, phi, 0], round=0))
    M += [c("dedge", uv(0.0, 0, yd - 0.11), [0.06, 0.1, 2.0 - 0.0], CREAM, rotate=[0, phi, 0], round=0.004)]
    M[-1] = c("dedge", uv(0.03, 0, yd - 0.1), [0.06, 0.1, 1.9], CREAM, rotate=[0, phi, 0], round=0.004)
    angs = [phi - 88 + k * 22 for k in range(9)]
    prev = None
    for k, a in enumerate(angs):
        pp = pol(0.96, a, 0)
        M.append(rod(f"dp{k}", [pp[0], yd - 0.05, pp[2]], [pp[0], yd + 0.8, pp[2]], 0.035, CREAM))
        M.append(c(f"dpc{k}", [pp[0], yd + 0.82, pp[2]], [0.09, 0.04, 0.09], DSTEEL, round=0.01))
        if prev:
            for h, r in ((0.8, 0.03), (0.4, 0.025)):
                M.append(rod(f"dr{k}{h}", [prev[0], yd + h, prev[2]], [pp[0], yd + h, pp[2]], r, CREAM))
            mid = [(prev[0] + pp[0]) / 2, 0, (prev[2] + pp[2]) / 2]
            M.append(rod(f"db{k}", [mid[0], yd, mid[2]], [mid[0], yd + 0.78, mid[2]], 0.02, STEEL))
        prev = pp
    return module([("Metal", 0.5, 0.85, M), ("Accent", 0.6, 0.1, A)], clip=([0, 3.0, 0], [10, 6, 10]))


# ------------------------------------------------------------------ caged balcony
def balcony():
    con, met, pla, acc = [], [], [], []
    top = 0.5
    con += [c("slab", [0, 0.4, 0], [3.0, 0.2, 1.5], CON, round=0.01),
            c("kf", [0, 0.55, 0.68], [3.0, 0.1, 0.14], "#d8d3c4", round=0.008),
            c("kl", [-1.43, 0.55, -0.0], [0.14, 0.1, 1.5 - 0.0], "#d8d3c4", round=0.008),
            c("kr", [1.43, 0.55, 0.0], [0.14, 0.1, 1.5], "#d8d3c4", round=0.008)]
    for x in (-1.1, -0.37, 0.37, 1.1):
        con += [c(f"cb{x}", [x, 0.15, -0.475], [0.32, 0.3, 0.55], CON, round=0.008),
                c(f"cs{x}", [x, 0.225, 0.075], [0.32, 0.15, 0.55], CON, round=0.008),
                c(f"cr{x}", [x, 0.075, -0.2], [0.18, 0.1, 0.03], "#8f8a7c", mode="sub", round=0),
                c(f"cq{x}", [x, 0.2, 0.35], [0.18, 0.08, 0.03], "#8f8a7c", mode="sub", round=0)]
    con += [c("drip", [0, 0.31, 0.7], [3.0, 0.03, 0.04], "#8f8a7c", mode="sub", round=0),
            c("dripl", [-1.48, 0.31, 0], [0.04, 0.03, 1.5], "#8f8a7c", mode="sub", round=0),
            c("dripr", [1.48, 0.31, 0], [0.04, 0.03, 1.5], "#8f8a7c", mode="sub", round=0)]
    con += [c(f"cj{x}", [x, 0.5, 0], [0.02, 0.03, 1.3], "#8f8a7c", mode="sub", round=0) for x in (-0.6, 0.6)]
    con += [c("cjz", [0, 0.5, -0.1], [2.8, 0.03, 0.02], "#8f8a7c", mode="sub", round=0)]
    # kerb hazard recess (dashes in Accent), scuppers
    con += [c("khr", [0, 0.6, 0.68], [2.8, 0.03, 0.05], "#8f8a7c", mode="sub", round=0)]
    acc += [c("khz", [0, 0.59, 0.68], [0.1, 0.016, 0.044], ORG, round=0, repeat={"linear": [14, 1, 1], "steps": [0.2, 0, 0]})]
    for x in (-0.9, 0.9):
        con.append(c(f"scu{x}", [x, 0.545, 0.68], [0.16, 0.08, 0.3], "#444444", mode="sub", round=0))
    # control joint on slab front, drain slot
    for x in (-0.9, 0.9):
        met += [rod(f"sp{x}", [x, 0.53, 0.58], [x, 0.53, 0.95], 0.05, STEEL),
                rod(f"spb{x}", [x, 0.53, 0.55], [x, 0.53, 0.97], 0.032, DK, mode="sub"),
                c(f"spf{x}", [x, 0.53, 0.77], [0.14, 0.14, 0.03], DSTEEL, round=0.01)]
        met.append(rod(f"spb2{x}", [x, 0.53, 0.77], [x, 0.53, 0.98], 0.032, DK, mode="sub"))
    # posts
    xs = [-1.43, -0.73, 0, 0.73, 1.43]
    zs = [-0.68, 0.0, 0.68]
    posts = [(x, 0.68) for x in xs] + [(x, z) for x in (-1.43, 1.43) for z in (-0.68, 0.0)] + [(x, -0.68) for x in (-0.73, 0.0, 0.73)]
    for i, (px, pz) in enumerate(posts):
        met += [c(f"pp{i}", [px, 1.45, pz], [0.07, 1.66, 0.07], TEAL, round=0.004),
                c(f"pb{i}", [px, 0.62, pz], [0.18, 0.025, 0.18], DSTEEL, round=0.004)]
        met += [bolt(f"pbt{i}{j}", [px + dx, 0.63, pz + dz], [0, 1, 0], STEEL, 0.02, 0.025) for j, (dx, dz) in enumerate(((-0.07, -0.07), (0.07, -0.07), (-0.07, 0.07), (0.07, 0.07)))]
    # top beams and rafters
    met += [c("bf", [0, 2.26, 0.68], [3.0, 0.08, 0.08], CREAM, round=0.006), c("bb", [0, 2.26, -0.68], [3.0, 0.08, 0.08], CREAM, round=0.006),
            c("bl", [-1.43, 2.26, 0], [0.08, 0.08, 1.46], CREAM, round=0.006), c("br", [1.43, 2.26, 0], [0.08, 0.08, 1.46], CREAM, round=0.006)]
    met += [c(f"rf{i}", [-1.0 + 0.5 * i, 2.29, 0], [0.06, 0.05, 1.4], DSTEEL, round=0.004) for i in range(5)]
    # mesh: verticals r 0.02 every 0.12 and horizontals every 0.3, front and both sides (gate bay at the right side front)
    def vert(tag, cx, cz, along_x):
        pass
    for i in range(1, 24):
        x = -1.43 + i * 0.124
        if any(abs(x - px) < 0.07 for px in xs):
            continue
        met.append(rod(f"vf{i}", [x, 0.62, 0.68], [x, 2.26, 0.68], 0.02, STEEL))
    for s in (-1, 1):
        for i in range(1, 12):
            z = -0.68 + i * 0.124
            if abs(z) < 0.07 or z > 0.62:
                continue
            if s == 1 and z > 0.0:
                continue
            met.append(rod(f"vs{s}{i}", [1.43 * s, 0.62, z], [1.43 * s, 2.26, z], 0.02, STEEL))
    for k, y in enumerate((0.9, 1.2, 1.5, 1.8, 2.1)):
        met += [rod(f"hf{k}", [-1.43, y, 0.7], [1.43, y, 0.7], 0.02, STEEL),
                rod(f"hl{k}", [-1.45, y, -0.68], [-1.45, y, 0.68], 0.02, STEEL),
                rod(f"hr{k}", [1.45, y, -0.68], [1.45, y, 0.0], 0.02, STEEL)]
    # gate in the right side, front bay (z 0..0.68): heavy frame, diagonal, hasp
    gx = 1.455
    met += [c("gtt", [gx, 2.12, 0.34], [0.05, 0.06, 0.6], CREAM, round=0.004), c("gtb", [gx, 0.75, 0.34], [0.05, 0.06, 0.6], CREAM, round=0.004),
            c("gtl", [gx, 1.435, 0.08], [0.05, 1.4, 0.05], CREAM, round=0.004), c("gtr", [gx, 1.435, 0.6], [0.05, 1.4, 0.05], CREAM, round=0.004),
            rod("gtd", [gx, 0.78, 0.1], [gx, 2.09, 0.58], 0.025, CREAM),
            c("hasp", [1.49, 1.4, 0.55], [0.03, 0.2, 0.12], DSTEEL, round=0.008),
            c("lock", [1.52, 1.3, 0.55], [0.04, 0.1, 0.08], ORG if False else DSTEEL, round=0.01)]
    met += [rod(f"hg{j}", [1.43, y, 0.0], [1.43, y + 0.0, 0.0], 0.02, STEEL) for j, y in enumerate(())]
    for j, y in enumerate((0.95, 1.9)):
        met.append(rod(f"hng{j}", [gx, y - 0.06, 0.04], [gx, y + 0.06, 0.04], 0.03, DSTEEL))
    for j, y in enumerate((1.2, 1.5, 1.8)):
        met.append(rod(f"gbar{j}", [gx, y, 0.1], [gx, y, 0.58], 0.02, STEEL))
    # wall ties on the back posts
    for i, x in enumerate((-1.43, 0.0, 1.43)):
        for y in (0.9, 2.1):
            met += [c(f"wt{i}{y}", [x, y, -0.73], [0.2, 0.2, 0.04], DSTEEL, round=0.006)]
            met += [bolt(f"wtb{i}{y}{j}", [x + dx, y + dy, -0.75], [0, 0, 1], STEEL, 0.02, 0.0) for j, (dx, dy) in enumerate(())]
    # roof sheet, corrugated
    pla += [c("roof", [0, 2.365, 0.0], [3.1, 0.07, 1.6], "#efe9d6", round=0.006),
            c("corr", [0, 2.4, 0.0], [0.05, 0.03, 1.7], "#a8a28e", mode="sub", round=0, repeat={"linear": [21, 1, 1], "steps": [0.146, 0, 0]})]
    # AC unit in the back right corner
    pla += [c("ac", [1.0, 0.89, -0.5], [0.85, 0.55, 0.4], "#efe9d6", round=0.02),
            rod("acf", [0.72, 0.89, -0.3], [0.72, 0.89, -0.25], 0.17, "#c9c3ae"),
            rod("acfh", [0.72, 0.89, -0.31], [0.72, 0.89, -0.1], 0.15, DK, mode="sub"),
            c("acs", [1.2, 0.89, -0.3], [0.2, 0.012, 0.03], "#8a8576", mode="sub", round=0, repeat={"linear": [1, 8, 1], "steps": [0, 0.04, 0]}),
            c("act", [1.0, 1.16, -0.5], [0.5, 0.01, 0.02], "#8a8576", mode="sub", round=0, repeat={"linear": [1, 1, 3], "steps": [0, 0, 0.08]})]
    met += [c(f"acs{x}", [x, 0.56, -0.5], [0.08, 0.1, 0.44], DSTEEL, round=0.006) for x in (0.65, 1.35)]
    met += [rod("afh", [0.72, 0.89, -0.4], [0.72, 0.89, -0.3], 0.035, STEEL)]
    met += [c(f"asp{i}", [0.72, 0.89, -0.31], [0.3, 0.012, 0.014], STEEL, rotate=[0, 0, a], round=0) for i, a in enumerate((0, 60, 120))]
    met += [rod("pip", [1.2, 0.95, -0.7], [1.2, 1.9, -0.7], 0.03, STEEL), rod("pip2", [1.28, 0.95, -0.7], [1.28, 1.9, -0.7], 0.03, CREAM)]
    acc += [rod("led", [1.3, 1.08, -0.29], [1.3, 1.08, -0.275], 0.015, ORG), c("ctl", [1.18, 1.08, -0.29], [0.2, 0.05, 0.012], ORG, round=0.1)]
    return module([("Concrete", 0.95, 0, con), ("Metal", 0.5, 0.85, met), ("Plastic", 0.7, 0, pla), ("Accent", 0.6, 0.1, acc)],
                  clip=None)


for name, fn in [t for t in (("stairs_fire_escape", fire_escape), ("stairs_spiral_tower", spiral), ("balcony_slab_cage", balcony)) if t[0] in sys.argv[1:]]:
    d = BASE / name / "candidates"
    d.mkdir(exist_ok=True)
    nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
    json.dump(fn(), open(d / nxt, "w"))
    print(name, nxt)
