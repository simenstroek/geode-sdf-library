"""Japanese garden: tsukubai, taiko bridge span, stepping-stone block.
    python tools/designs/basin_tsukubai.py   -> writes candidates c01 for all three"""
import json, math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from hand_batch4 import cube, rod, layer
from med_lib import group
from render import ROOT

ST, ST2, ST3, GRAVEL, PEB = "#a7a397", "#b6b2a4", "#99958a", "#cdc8ba", "#8f928e"
BAM, BAM2 = "#c2b06c", "#a8955a"
WOOD, WOOD2, WOOD3, BRONZE = "#a87550", "#95673f", "#bb8a60", "#8f9b7c"


def sharp(o):
    """Geode defaults to blend 0.02 and round 0.1."""
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def rock(n, at, sx, sy, sz, c, seed, sides=7, yaw=None):
    """A faceted stone, local origin at its base centre: polygon prism with tilted planar cuts."""
    r = random.Random(seed)
    kids = [{"name": n + "p", "brush": "polygon", "points": sides, "at": [0, sy / 2, 0], "size": [sx, sy, sz], "color": c, "round": 0.02}]
    for i in range(5):  # each facet is an intersect box whose top face slants off one side
        a = i * 72 + r.uniform(-20, 20)
        t = r.uniform(16, 32)
        rad = 0.5 * min(sx, sz)
        nx, nz, ny = math.sin(math.radians(a)) * math.sin(math.radians(t)), math.cos(math.radians(a)) * math.sin(math.radians(t)), math.cos(math.radians(t))
        # plane through the point near the top edge in direction a
        p = [sx / 2 * r.uniform(0.62, 0.8) * math.sin(math.radians(a)), sy * r.uniform(0.9, 1.0), sz / 2 * r.uniform(0.62, 0.8) * math.cos(math.radians(a))]
        d = 4
        kids.append(cube(f"{n}f{i}", [round(p[0] - nx * d / 2, 4), round(p[1] - ny * d / 2, 4), round(p[2] - nz * d / 2, 4)],
                         [d * 2, d, d * 2], c, rotate=[t, a, 0], mode="intersect", round=0))
    return group(n, kids, at=at, rotate=[0, r.uniform(0, 360) if yaw is None else yaw, 0])


# ---- tsukubai -------------------------------------------------------------
def tsukubai():
    s, w = [], []
    # ground slab with a sunken sea (umi) edged by stones
    s.append(group("bed", [{"name": "slab", "brush": "polygon", "points": 9, "at": [0, 0.05, 0], "size": [1.3, 0.1, 1.2], "color": ST3},
                           {"name": "sea", "brush": "polygon", "points": 8, "at": [0, 0.1, 0.08], "size": [0.8, 0.1, 0.62], "color": GRAVEL, "mode": "sub"}]))
    r = random.Random(3)
    for i in range(42):
        x, z = r.uniform(-0.3, 0.3), r.uniform(-0.14, 0.3)
        if (x / 0.33) ** 2 + ((z - 0.08) / 0.25) ** 2 < 1:
            s.append({"name": f"peb{i}", "brush": "sphere", "at": [round(x, 3), 0.055, round(z, 3)],
                      "size": [r.uniform(.07, .11), r.uniform(.035, .05), r.uniform(.055, .09)], "rotate": [0, r.uniform(0, 180), 0], "color": PEB if i % 3 else ST2})
    for i, a in enumerate(range(0, 360, 40)):  # curb stones round the sea
        x, z = 0.47 * math.sin(math.radians(a)), 0.08 + 0.38 * math.cos(math.radians(a))
        if a in (0, 160, 200):
            continue
        s.append(rock(f"curb{i}", [round(x, 3), 0.07, round(z, 3)], 0.2, 0.11 + 0.02 * (i % 3), 0.17, ST if i % 2 else ST2, 20 + i))
    # basin: drum with coin-shaped mouth (round water face, square mouth)
    bz = -0.16
    s.append(group("basin", [
        {"name": "body", "brush": "lathe", "at": [0, 0.24, 0], "color": ST2,
         "profile": [[0.19, -0.19], [0.235, -0.13], [0.25, 0.0], [0.24, 0.12], [0.225, 0.19]]},
        rod("dish", [0, 0.405, 0], [0, 0.5, 0], 0.185, ST, mode="sub"),
        cube("mouth", [0, 0.39, 0], [0.17, 0.22, 0.17], ST3, mode="sub", round=0),
    ], at=[0, 0, bz]))
    for i, (dx, dz) in enumerate(((0, 0.213), (0, -0.213), (0.213, 0), (-0.213, 0))):  # carved characters' panels round the rim
        s[-1]["children"].append(cube(f"carve{i}", [dx, 0.43, dz], [0.085 if dz else 0.05, 0.06, 0.05 if dz else 0.085], ST3, mode="sub", round=0))
    # front stone (maeishi) and the two side stones
    s.append(rock("maeishi", [0.02, 0.03, 0.47], 0.48, 0.14, 0.32, ST, 5, 8, 8))
    s.append(rock("teshoku", [0.46, 0.03, 0.12], 0.26, 0.29, 0.24, ST3, 9, 6))
    s.append(rock("yuoke", [-0.45, 0.03, 0.18], 0.3, 0.19, 0.27, ST, 11, 7))
    # spout post behind and to the left, bamboo kakei reaching over the mouth
    px, pz = -0.4, -0.34
    w.append(rod("post", [px, 0.05, pz], [px, 0.63, pz], 0.072, BAM2))
    w.append(rod("postnode", [px, 0.3, pz], [px, 0.325, pz], 0.083, BAM))
    w.append(rod("postcap", [px, 0.61, pz], [px, 0.64, pz], 0.083, BAM))
    a, b = (px - 0.09, 0.59, pz - 0.035), (-0.035, 0.52, bz - 0.015)
    at = lambda t: [round(a[i] + (b[i] - a[i]) * t, 4) for i in range(3)]
    pipe = [rod("tube", at(0), at(1), 0.043, BAM)]
    for i, t in enumerate((0.04, 0.4, 0.76)):
        pipe.append(rod(f"node{i}", at(t), at(t + 0.035), 0.052, BAM2))
    pipe.append(rod("bore", at(0.82), at(1.2), 0.028, "#8a7a48", mode="sub"))
    pipe.append(cube("bevel", [at(1)[0] + 0.02, at(1)[1] + 0.085, at(1)[2] + 0.01], [0.16, 0.14, 0.2], "#d6c78a", rotate=[0, -25, 40], mode="sub", round=0))
    w.append(group("kakei", pipe))
    return {"layers": [layer("Stone", [sharp(o) for o in s], 0.9), layer("Wood", [sharp(o) for o in w], 0.5)]}


# ---- taiko bridge (span along x) ------------------------------------------
L2, H = 1.9, 0.72
R = (L2 * L2 + H * H) / (2 * H)
CY = 0.2 + H - R          # arc centre; deck underside runs from y 0.2 up to 0.2 + H
TH = math.degrees(math.asin(L2 / R))


def pt(r, deg, z=0):
    return [round(r * math.sin(math.radians(deg)), 4), round(CY + r * math.cos(math.radians(deg)), 4), z]


def arc(n, r0, r1, z, depth, c, half=L2, extra=()):
    z0, z1 = z - depth / 2, z + depth / 2
    return group(n, [rod(n + "o", [0, CY, z0], [0, CY, z1], r1, c), rod(n + "i", [0, CY, z0 - 0.2], [0, CY, z1 + 0.2], r0, c, mode="sub"),
                     cube(n + "c", [0, 2, z], [2 * half, 3.9, depth + 0.4], c, mode="intersect", round=0), *extra])


def radial(n, r, deg, size, c, z=0, **k):
    return cube(n, pt(r, deg, z), size, c, rotate=[0, 0, -round(deg, 3)], **k)


def bridge():
    w, m, s = [], [], []
    deck_r = R + 0.09
    n = 22
    joints = [radial(f"gap{i}", R + 0.09, -TH + 2 * TH * i / n, [0.022, 0.07, 2], "#80603f", mode="sub", round=0) for i in range(1, n)]
    # plank grooves cut the top face only
    for i, j in enumerate(joints):
        j["at"] = pt(deck_r, -TH + 2 * TH * (i + 1) / n)
    w.append(arc("deck", R, deck_r, 0, 1.44, WOOD3, extra=joints))
    for i in range(1, n, 2):  # cross battens (footholds)
        deg = -TH + 2 * TH * (i + 0.5) / n
        w.append(radial(f"batten{i}", deck_r + 0.012, deg, [0.075, 0.05, 1.32], WOOD2))
    for side in (1, -1):
        k = "f" if side > 0 else "b"
        z = side * 0.72
        w.append(arc("keta" + k, R - 0.21, R + 0.115, z, 0.16, WOOD,
                     extra=[rod(k + "go", [0, CY, z - 1], [0, CY, z + 1], R - 0.04, "#80603f", mode="paint")] if False else []))
        w.append(arc("lip" + k, R - 0.215, R - 0.15, z + side * 0.012, 0.165, WOOD2))
        w.append(arc("rail" + k, R + 0.70, R + 0.80, z, 0.11, WOOD2, half=1.86))
        w.append(arc("mid" + k, R + 0.40, R + 0.47, z, 0.06, WOOD, half=1.8))
        angs = [-TH * 0.93, -TH * 0.47, 0, TH * 0.47, TH * 0.93]
        for i, deg in enumerate(angs):
            end = i in (0, 4)
            x, y = pt(R, deg)[0], pt(R, deg)[1]
            top = pt(R + 0.75, deg)[1] + (0.24 if end else 0.0)
            if end:
                x = round(math.copysign(1.82, x), 3)
                y = CY + math.sqrt(R * R - x * x)
                top = y + 0.98
            half = 0.075 if end else 0.05
            w.append(cube(f"post{k}{i}", [x, round((y - 0.1 + top) / 2, 4), z], [2 * half, round(top - y + 0.1, 4), 2 * half], WOOD, round=0.02))
            if end:
                m.append(rod(f"collar{k}{i}", [x, top - 0.015, z], [x, top + 0.04, z], 0.092, BRONZE))
                m.append({"name": f"gibo{k}{i}", "brush": "lathe", "at": [x, round(top + 0.14, 4), z], "color": BRONZE,
                          "profile": [[0.062, -0.11], [0.062, -0.075], [0.098, -0.04], [0.102, 0.0], [0.072, 0.048], [0.028, 0.075], [0.014, 0.1], [0.0, 0.12]]})
                m.append(rod(f"band{k}{i}", [x, y + 0.1, z], [x, y + 0.16, z], 0.108, BRONZE))
            else:  # nail cover where the keta carries the post
                zo = z + side * 0.08
                p = pt(R - 0.05, deg)
                m.append(rod(f"nail{k}{i}", [p[0], p[1], zo - 0.02], [p[0], p[1], zo + 0.018], 0.035, BRONZE))
    for sx in (1, -1):  # abutments: two dressed courses the span bears on
        k = "r" if sx > 0 else "l"
        s.append(group("abut" + k, [
            cube("base" + k, [sx * 2.02, 0.11, 0], [0.62, 0.22, 1.84], ST),
            cube("cap" + k, [sx * 2.05, 0.28, 0], [0.5, 0.14, 1.74], ST2),
            cube("j1" + k, [sx * 2.02, 0.11, 0.3], [0.8, 0.3, 0.022], ST, mode="sub", round=0),
            cube("j2" + k, [sx * 2.02, 0.11, -0.3], [0.8, 0.3, 0.022], ST, mode="sub", round=0),
            cube("j3" + k, [sx * 2.05, 0.3, 0.02], [0.7, 0.2, 0.022], ST2, mode="sub", round=0),
        ]))
    return {"layers": [layer("Wood", [sharp(o) for o in w], 0.6), layer("Metal", [sharp(o) for o in m], 0.45), layer("Stone", [sharp(o) for o in s], 0.9)]}


# ---- stepping stones -------------------------------------------------------
def stepping():
    g, s = [], []
    g.append(cube("bed", [0, 0.06, 0], [2, 0.12, 2], GRAVEL, round=0))
    for i in range(20):  # raked furrows, period 0.1 so copies tile
        z = -0.95 + 0.1 * i
        g.append(cube(f"rake{i}", [0, 0.12, round(z, 3)], [2.2, 0.026, 0.026], GRAVEL, rotate=[45, 0, 0], mode="sub", round=0))
    # a zigzag path along z: x, z, width, depth, seed, sides
    stones = [(-0.2, -0.66, 0.52, 0.44, 4, 7), (0.27, -0.33, 0.42, 0.38, 8, 6), (0.4, 0.6, 0.42, 0.44, 21, 7)]
    for i, (x, z, sx, sz, seed, sides) in enumerate(stones):
        s.append(rock(f"tobi{i}", [x, 0.07, z], sx, 0.125, sz, (ST, ST2, ST3)[i % 3], seed, sides))
    s.append(group("slab", [
        cube("cut", [0, 0.065, 0], [0.96, 0.13, 0.34], ST2, round=0.02),
        cube("c1", [0.5, 0.14, 0.18], [0.14, 0.14, 0.14], ST2, rotate=[0, 45, 0], mode="sub", round=0),
        cube("c2", [-0.5, 0.14, -0.18], [0.1, 0.1, 0.1], ST2, rotate=[0, 45, 0], mode="sub", round=0),
    ], at=[-0.09, 0.06, 0.35], rotate=[0, 84, 0]))
    return {"layers": [layer("Ground", [sharp(o) for o in g], 1.0), layer("Stone", [sharp(o) for o in s], 0.85)]}


if __name__ == "__main__":
    base = ROOT / "japanese/architecture/garden"
    for name, make in (("basin_tsukubai", tsukubai), ("bridge_taiko", bridge), ("stepping_stones", stepping)):
        (base / name / "candidates" / "c01.json").write_text(json.dumps(make(), indent=1))
