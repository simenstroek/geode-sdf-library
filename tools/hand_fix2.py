"""Round 2 fixes: the 20 assets the user marked improve or redo. Writes c12 (lamp variants c13, c14). Sharp cuts, no blends."""
from render import ROOT
import json, math, random, subprocess, sys, pathlib
from hand_batch4 import cube, rod, ball, layer
from hand_batch5 import courses
from hand_batch6 import arch_ring, opening
from hand_batch11 import around, around_point, ring
from hand_batch14 import lathe
from med_lib import ashlar, group, pointed_void
from render import GEODE, render

sin, cos, rad = math.sin, math.cos, math.radians
R4 = lambda *v: [round(x, 4) for x in v]


def arc_bar(n, centre, radius, width, thick, clip_at, clip_size, c, plane="xy", **k):
    """Square-section curved bar, cut like a machined part: ring of a disc, clipped by a box."""
    cx, cy, cz = centre
    ax = (lambda t: [cx, cy, cz + t]) if plane == "xy" else (lambda t: [cx + t, cy, cz])
    return group(n, [rod(n + "o", ax(-thick / 2), ax(thick / 2), radius + width / 2, c), rod(n + "i", ax(-thick), ax(thick), radius - width / 2, c, mode="sub"),
                     cube(n + "c", clip_at, clip_size, c, mode="intersect", round=0)], **k)


# ---------------------------------------------------------------- medieval walls

def concentric_arch(n, x, spring, w, off, width, z, depth, c, joints):
    """Pointed voussoir band `off` outside an opening of half-width w, struck from the same two centres."""
    z0, z1, ri = z - depth / 2, z + depth / 2, 2 * w + off
    kids = [rod(n + "l", [x - w, spring, z0], [x - w, spring, z1], ri + width, c), rod(n + "r", [x + w, spring, z0], [x + w, spring, z1], ri + width, c, mode="intersect"),
            cube(n + "h", [x, spring + 2, z], [8, 4, depth + 0.2], c, mode="intersect", round=0),
            rod(n + "il", [x - w, spring, z0 - 1], [x - w, spring, z1 + 1], ri, c, mode="sub")]
    kids.pop()
    inner = group(n + "v", [rod(n + "vl", [x - w, spring, z0 - .2], [x - w, spring, z1 + .2], ri, c), rod(n + "vr", [x + w, spring, z0 - .2], [x + w, spring, z1 + .2], ri, c, mode="intersect")], mode="sub")
    kids.append(inner)
    m = ri + width / 2
    top = math.acos(w / m)
    for side in (-1, 1):
        for i in range(joints):
            a = top * i / joints
            if i:
                kids.append(cube(f"{n}j{int(side > 0)}{i}", R4(x - side * w + side * m * cos(a), spring + m * sin(a), z), [width + 0.1, 0.028, depth + 0.3], c,
                                 rotate=[0, 0, round(side * math.degrees(a), 3)], mode="sub", round=0))
    kids.append(cube(n + "apex", [x, spring + m * sin(top), z], [0.028, width + 0.2, depth + 0.3], c, mode="sub", round=0))
    return group(n, kids)


def buttressed():
    from hand_med1 import buttressed as old
    spec = old()
    s = [x for x in spec["layers"][0]["shapes"] if x["name"] not in ("vous", "hood", "mullion", "transom")]
    st2, st3 = "#b7b09e", "#c9c2af"
    apex = 3.9 + math.sqrt(3) * 0.55
    s += [concentric_arch("vous", 0, 3.9, 0.55, 0.0, 0.26, 0.07, 0.16, st3, 5), concentric_arch("hood", 0, 3.9, 0.55, 0.26, 0.1, 0.11, 0.16, st2, 1),
          cube("mullion", [0, (2.0 + apex) / 2, -0.3], [0.11, apex - 2.0 + 0.1, 0.18], st2, round=0.01), cube("transom", [0, 3.9, -0.3], [1.14, 0.1, 0.14], st2, round=0.01)]
    spec["layers"][0]["shapes"] = s
    return spec


def ruin():
    st, st2, st3, dk = "#a39c8c", "#b7b09e", "#c9c2af", "#7f796c"
    hs = [3.1, 3.5, 3.3, 3.1, 3.1, 3.1, 3.1, 2.7, 2.3, 1.9, 1.9, 2.3, 2.7, 2.3, 1.5, 1.1]
    w = [cube("facing", [0, 1.8, 0], [4, 3.6, 1.1], st, round=0.005), *ashlar("f", -2, 2, 0, 3.6, 0.55, st, 0.4, 0.8), *ashlar("b", -2, 2, 0, 3.6, -0.55, st, 0.4, 0.8)]
    w += [cube(f"break{i}", [-1.875 + 0.25 * i, h + 1.5, 0], [0.252, 3.0, 1.4], st, mode="sub", round=0) for i, h in enumerate(hs)]
    rng = random.Random(4)
    for i, h in enumerate(hs):  # rubble core, bedded into the broken top
        for j, z in enumerate((-0.27, 0.02, 0.28)):
            w.append(cube(f"core{i}_{j}", R4(-1.875 + 0.25 * i + rng.uniform(-.04, .04), h + 0.02, z), R4(rng.uniform(.18, .26), rng.uniform(.14, .24), rng.uniform(.2, .26)),
                          dk, rotate=[0, rng.randint(-35, 35), rng.randint(-14, 14)], round=0.12))
    w += [pointed_void("win", -0.75, 1.1, 2.1, 0.38, -2, 2, st), concentric_arch("vous", -0.75, 2.1, 0.38, 0, 0.22, 0.55, 0.14, st3, 4),
          concentric_arch("vousb", -0.75, 2.1, 0.38, 0, 0.22, -0.55, 0.14, st3, 4),
          cube("sill", [-0.75, 1.02, 0.55], [1.1, 0.16, 0.34], st3, round=0.1), cube("plinth", [0, 0.2, 0], [4, 0.4, 1.3], st2, round=0.04)]
    for i, (x, z, s, a) in enumerate(((0.2, 0.84, 0.44, 8), (0.62, 0.8, 0.32, -18), (1.3, 0.86, 0.4, 22), (1.68, 0.78, 0.26, -5), (0.9, -0.83, 0.38, 14))):
        w.append(cube(f"block{i}", [x, s * 0.25, z], [s, s * 0.5, s * 0.75], st2 if i % 2 else st, rotate=[0, a, 0], round=0.05))
    return {"layers": [layer("Stone", w, 0.95)]}


# ---------------------------------------------------------------- roman architecture

def arch_single():
    s, t, u = "#bfb29a", "#d2c7b0", "#e0d7c2"
    w = [cube("block", [0, 2.35, 0], [5.0, 4.7, 0.9], s, round=0.005), *courses(5.0, 4.7, 0.45, s, step=0.47, brick=0.9), *opening("pass", 0, -0.2, 2.8, 1.5, s)]
    for side, z in (("f", 0.47), ("b", -0.47)):
        w += arch_ring("main" + side, 0, 2.8, z, 1.5, 0.46, 0.14, 11, t, u)
        w.append(arch_ring("arc" + side, 0, 2.8, z + (0.02 if z > 0 else -0.02), 1.96, 0.09, 0.14, 1, u, u)[0])
    for x in (-1.93, 1.93):
        k = int(x > 0)
        for side, z in (("f", 0.45), ("b", -0.45)):
            w += [rod(f"dish{side}{k}", [x, 4.12, z - 0.09], [x, 4.12, z + 0.09], 0.34, t), rod(f"hollow{side}{k}", [x, 4.12, z - 0.05], [x, 4.12, z + 0.2 if z > 0 else z - 0.2], 0.25, t, mode="sub"),
                  ball(f"boss{side}{k}", [x, 4.12, z + (0.04 if z > 0 else -0.04)], [0.2, 0.2, 0.14], u)]
    w += [cube("impost", [2.0, 2.8, 0], [1.12, 0.16, 1.12], t, mirror="x", round=0.02), cube("impost_low", [2.0, 2.68, 0], [1.06, 0.08, 1.02], u, mirror="x", round=0.01),
          cube("plinth", [2.0, 0.16, 0], [1.2, 0.32, 1.16], t, mirror="x", round=0.02), cube("plinth_step", [2.0, 0.38, 0], [1.1, 0.12, 1.06], u, mirror="x", round=0.01),
          cube("arch_band", [0, 4.72, 0], [5.06, 0.12, 0.98], u, round=0.01), cube("frieze", [0, 4.86, 0], [5.0, 0.18, 0.9], s, round=0.005),
          cube("bed", [0, 4.98, 0], [5.1, 0.08, 1.02], t, round=0.01), cube("corona", [0, 5.14, 0], [5.36, 0.14, 1.28], u, round=0.02), cube("sima", [0, 5.25, 0], [5.28, 0.09, 1.2], t, round=0.03)]
    w += [cube(f"dentil{i}", [-2.4 + 0.2 * i, 5.05, 0], [0.11, 0.1, 1.16], t, round=0.01) for i in range(25)]
    return {"layers": [layer("Stone", w, 0.85)]}


def vault():
    c, c2, br = "#a8a294", "#bcb6a7", "#94482e"
    walls = [cube("wall", [3.1, 1.5, 0], [1.2, 3.0, 5.0], br, mirror="x", round=0.005)]
    for k in range(1, 12):
        walls.append(cube(f"bed{k}", [3.7, 0.25 * k, 0], [0.05, 0.025, 5.2], br, mirror="x", mode="sub", round=0))
        walls.append(cube(f"ibed{k}", [2.5, 0.25 * k, 0], [0.05, 0.025, 5.2], br, mirror="x", mode="sub", round=0))
    for z in (-1.15, 1.15):  # blind arched niches in the outer and inner faces
        k = int(z > 0)
        for n, x, r in (("out", 3.7, 0.55), ("in", 2.5, 0.5)):
            walls += [cube(f"{n}{k}", [x, 1.2, z], [0.5, 1.4, 2 * r], "#7f3a25", mirror="x", mode="sub", round=0),
                      rod(f"{n}a{k}", [x - 0.25, 1.9, z], [x + 0.25, 1.9, z], r, "#7f3a25", mirror="x", mode="sub")]
    conc = [group("shell", [rod("sh_o", [0, 3, -2.5], [0, 3, 2.5], 3.05, c), rod("sh_i", [0, 3, -3], [0, 3, 3], 2.5, c, mode="sub"),
                            cube("sh_half", [0, 6, 0], [8, 6, 6], c, mode="intersect", round=0)])]
    for i, z in enumerate((-2.34, 0.0, 2.34)):  # transverse ribs, inside and out, carried on pilasters
        conc.append(group(f"rib{i}", [rod(f"ro{i}", [0, 3, z - 0.16], [0, 3, z + 0.16], 3.2, c2), rod(f"ri{i}", [0, 3, z - 1], [0, 3, z + 1], 2.36, c2, mode="sub"),
                                      cube(f"rh{i}", [0, 6, z], [8, 6, 1], c2, mode="intersect", round=0)]))
        conc += [cube(f"pil_out{i}", [3.75, 1.5, z], [0.22, 3.0, 0.42], c2, mirror="x", round=0.01), cube(f"pil_in{i}", [2.45, 1.5, z], [0.2, 3.0, 0.32], c2, mirror="x", round=0.01),
                 cube(f"cap_out{i}", [3.76, 2.92, z], [0.34, 0.16, 0.56], c, mirror="x", round=0.01), cube(f"base{i}", [3.76, 0.14, z], [0.34, 0.28, 0.56], c, mirror="x", round=0.01)]
    for z in (-1.17, 1.17):  # two-step coffers in the soffit, two bays of five
        for i, a in enumerate((32, 61, 90, 119, 148)):
            n = f"{int(z > 0)}_{i}"
            for tag, depth, size, wz in (("a", 0.12, 0.95, 1.6), ("b", 0.24, 0.62, 1.2)):
                conc.append(cube(f"cof{tag}{n}", R4(2.5 * cos(rad(a)), 3 + 2.5 * sin(rad(a)), z), R4(2 * depth, size, wz), c, rotate=[0, 0, a], mode="sub", round=0))
        for a in (50, 90, 130):  # relief panels on the back of the vault
            conc.append(cube(f"back{int(z > 0)}_{a}", R4(3.05 * cos(rad(a)), 3 + 3.05 * sin(rad(a)), z), [0.14, 0.8, 1.5], c, rotate=[0, 0, a], mode="sub", round=0))
    conc += [cube("impost", [2.62, 3.0, 0], [0.4, 0.2, 5.0], c2, mirror="x", round=0.01), cube("eave", [3.45, 3.08, 0], [0.75, 0.18, 5.0], c2, mirror="x", round=0.01),
             cube("foot", [3.1, 0.06, 0], [1.34, 0.12, 5.0], c2, mirror="x", round=0.01)]
    return {"layers": [layer("Concrete", conc, 0.9), layer("Brick", walls, 0.9)]}


def leaf(n, a, y0, h, w, r, c):
    """A carved acanthus leaf: slab with lobe notches, a mid-rib groove and a turned-out tip."""
    top = y0 + h
    kids = [cube(n + "s", [0, y0 + h / 2, r], [w, h, 0.055], c, round=0.02),
            cube(n + "v", [0, y0 + h * 0.45, r + 0.035], [0.016, h * 0.85, 0.035], c, mode="sub", round=0)]
    for s in (-1, 1):
        kids.append(cube(f"{n}side{s + 1}", [s * w * 0.2, y0 + h * 0.45, r + 0.033], [0.012, h * 0.62, 0.028], c, rotate=[0, 0, -s * 8], mode="sub", round=0))
        for j, f in enumerate((0.34, 0.66)):
            kids.append(cube(f"{n}nick{s + 1}{j}", [s * w * 0.52, y0 + h * f, r], [w * 0.24, 0.03, 0.14], c, rotate=[0, 0, s * 38], mode="sub", round=0))
        kids.append(cube(f"{n}shoulder{s + 1}", [s * w * 0.56, top, r], [w * 0.4, h * 0.2, 0.2], c, rotate=[0, 0, s * 42], mode="sub", round=0))
    kids += [cube(n + "tip", [0, top - 0.02, r + 0.05], [w * 0.62, 0.05, 0.12], c, rotate=[14, 0, 0], round=0.02),
             cube(n + "lip", [0, top - 0.06, r + 0.1], [w * 0.36, 0.07, 0.035], c, rotate=[14, 0, 0], round=0.01)]
    return group(n, kids, rotate=[0, a, 0])


def volute(n, a, y, dist, r, c):
    """A scroll disc in the vertical plane of a diagonal, with cut spiral grooves and an eye."""
    kids = [rod(n + "d", [-0.04, y, dist], [0.04, y, dist], r, c),
            group(n + "g1", [rod(n + "g1o", [-0.2, y - 0.008, dist], [0.2, y - 0.008, dist], r * 0.72, c), rod(n + "g1i", [-0.3, y - 0.008, dist], [0.3, y - 0.008, dist], r * 0.54, c, mode="sub"),
                             cube(n + "g1c", [0, y, dist], [0.05, 3 * r, 3 * r], c, mode="sub", round=0)], mode="sub"),
            rod(n + "eye", [-0.055, y, dist], [0.055, y, dist], r * 0.24, c),
            cube(n + "stem", [0, y - r * 0.55, dist - 0.11], [0.06, 0.07, 0.3], c, rotate=[-38, 0, 0], round=0.01)]
    return group(n, kids, rotate=[0, a, 0])


def capital(composite):
    m, n_ = "#e4e0d5", "#d3cfc3"
    s = [rod("stub", [0, 0, 0], [0, 0.09, 0], 0.3, n_), rod("astragal", [0, 0.09, 0], [0, 0.15, 0], 0.34, m, round=0.6),
         lathe("bell", 0.6, [[0.27, -0.46], [0.27, -0.1], [0.3, 0.16], [0.37, 0.34], [0.41, 0.44]], n_), rod("bell_lip", [0, 1.01, 0], [0, 1.05, 0], 0.43, m)]
    for i in range(8):
        s.append(leaf(f"low{i}", 45 * i, 0.15, 0.34, 0.21, 0.29, m))
        s.append(leaf(f"up{i}", 45 * i + 22.5, 0.15, 0.56 if not composite else 0.5, 0.19, 0.285, m))
    big = 0.15 if composite else 0.105
    for i in range(4):
        a = 45 + 90 * i
        s.append(volute(f"vol{i}", a, 1.04 - big, 0.48 if composite else 0.5, big, m))
        if not composite:  # inner helices and flower on each face
            for k, d in enumerate((-13, 13)):
                s.append(volute(f"helix{i}{k}", 90 * i + d, 0.9, 0.38, 0.065, m))
        b = 90 * i
        s.append(rod(f"flower{i}", around_point(0.34, b, 1.12), around_point(0.415, b, 1.12), 0.075, m))
        for k in range(6):
            aa = math.radians(60 * k)
            s.append(rod(f"petal{i}_{k}", around_point(0.39, b, 1.12), around_point(0.46, b, 1.12), 0.001, m) if False else
                     cube(f"petal{i}_{k}", around_point(0.415, b, 1.12), [0.012, 0.17, 0.05], n_, rotate=[0, b, 60 * k], mode="sub", round=0))
        s.append(ball(f"eye{i}", around_point(0.405, b, 1.12), [0.06, 0.06, 0.06], n_))
    if composite:
        s.append(rod("echinus", [0, 0.82, 0], [0, 0.93, 0], 0.385, m, round=0.6))
        for i, a, p in around(16, 0.385, 0.875):
            s += [cube(f"socket{i}", p, [0.085, 0.11, 0.05], n_, rotate=[0, a, 0], mode="sub", round=0.02),
                  {"name": f"egg{i}", "brush": "sphere", "at": p, "size": [0.055, 0.085, 0.055], "color": m},
                  cube(f"dart{i}", around_point(0.39, a + 11.25, 0.875), [0.018, 0.1, 0.03], m, rotate=[0, a + 11.25, 0], round=0)]
    ab = [cube("abacus_lo", [0, 1.09, 0], [0.98, 0.08, 0.98], m, round=0.01), cube("abacus_hi", [0, 1.165, 0], [1.04, 0.07, 1.04], m, round=0.01)]
    for i, a, p in around(4, 1.36, 1.12):
        ab.append(rod(f"concave{i}", around_point(1.36, a, 1.0), around_point(1.36, a, 1.3), 0.95, n_, mode="sub"))
    ab.append(cube("corner_trim", [0, 1.12, 0], [1.22, 0.3, 1.22], m, rotate=[0, 45, 0], mode="intersect", round=0))
    s.append(group("abacus", ab))
    return {"layers": [layer("Marble", s, 0.45)]}


def triangle(n, half, h, y0, z0, z1, c, mode="add"):
    """Isosceles triangle prism, base at y0, apex h above it."""
    th = math.atan2(h, half)
    zc, d = (z0 + z1) / 2, z1 - z0
    kids = [cube(n + "b", [0, y0 + h / 2, zc], [2 * half, h, d], c, round=0)]
    for s in (-1, 1):
        kids.append(cube(f"{n}s{s + 1}", R4(-s * 10 * sin(th), y0 + h - 10 * cos(th), zc), [20, 20, d + 0.2], c, rotate=[0, 0, round(-s * math.degrees(th), 4)], mode="intersect", round=0))
    return group(n, kids, mode=mode)


def pediment():
    m, n_ = "#e8e4da", "#d9d4c8"
    half, h, y0 = 4.2, 1.8, 0.45
    th = math.atan2(h, half)
    frame = lambda n, inset, z1: group(n, [triangle(n + "o", half - inset / sin(th), h - inset / cos(th), y0, -0.4, z1, m),
                                           triangle(n + "i", half - (inset + 0.17) / sin(th), h - (inset + 0.17) / cos(th), y0, -1, 1, m, "sub")])
    s = [triangle("core", half, h, y0, -0.4, 0.14, n_), frame("rake1", 0.0, 0.56), frame("rake2", 0.17, 0.42), frame("rake3", 0.42, 0.24),
         cube("cornice", [0, 0.37, 0.08], [8.7, 0.16, 1.1], m, round=0.01), cube("bed", [0, 0.25, 0.02], [8.46, 0.09, 0.92], n_, round=0.01),
         cube("frieze", [0, 0.1, -0.06], [8.3, 0.22, 0.72], m, round=0.005)]
    s += [cube(f"dentil{i}", [-4.05 + 0.3 * i, 0.19, 0.34], [0.16, 0.12, 0.3], m, round=0.01) for i in range(28)]
    for side in (-1, 1):
        for i in range(1, 11):  # dentils under the raking cornice
            x = side * (half - 0.36 * i - 0.3)
            y = y0 + h * (1 - abs(x) / half) - 0.42 / cos(th)
            if y > y0 + 0.12:
                s.append(cube(f"rd{int(side > 0)}{i}", R4(x, y, 0.3), [0.17, 0.11, 0.3], m, rotate=[0, 0, round(-side * math.degrees(th), 3)], round=0.01))
        s.append(cube(f"acro_e{int(side > 0)}", [side * 4.15, 0.62, 0.08], [0.4, 0.36, 0.9], m, round=0.02))
    s += [cube("acro_base", [0, 2.28, 0.08], [0.5, 0.2, 0.9], m, round=0.01), cube("acro_block", [0, 2.48, 0.08], [0.34, 0.24, 0.7], n_, round=0.01),
          rod("shield", [0, 1.05, 0.05], [0, 1.05, 0.26], 0.4, m), group("shield_groove", [rod("sg_o", [0, 1.05, 0.2], [0, 1.05, 0.4], 0.31, n_), rod("sg_i", [0, 1.05, 0], [0, 1.05, 1], 0.24, n_, mode="sub")], mode="sub"),
          ball("umbo", [0, 1.05, 0.26], [0.26, 0.26, 0.18], m)]
    for side in (-1, 1):
        for k, (dx, ln, a) in enumerate(((0.62, 0.7, 6), (0.7, 0.9, -8), (0.6, 0.55, -22))):  # ribbons
            s.append(cube(f"ribbon{int(side > 0)}{k}", [side * (dx + ln / 2 - 0.25), 1.0 - 0.14 * k + 0.08, 0.15], [ln, 0.08, 0.08], m, rotate=[0, 0, side * a], round=0.02))
    return {"layers": [layer("Marble", s, 0.45)]}


def plinth():
    m, n_, d = "#e8e2d4", "#ddd6c4", "#cfc8b6"
    s = [cube("plinth", [0, 0.07, 0], [1.24, 0.14, 1.24], n_, round=0.01), cube("die_base", [0, 0.21, 0], [1.12, 0.14, 1.12], m, round=0.01),
         rod("torus_z", [-0.52, 0.31, 0.5], [0.52, 0.31, 0.5], 0.055, n_, mirror="z"), rod("torus_x", [0.5, 0.31, -0.52], [0.5, 0.31, 0.52], 0.055, n_, mirror="x"),
         cube("neck", [0, 0.34, 0], [1.0, 0.14, 1.0], m, round=0.005), cube("dado", [0, 1.02, 0], [0.92, 1.24, 0.92], m, round=0.005),
         cube("corner", [0.46, 1.02, 0.46], [0.17, 1.24, 0.17], d, mirror="xz", mode="sub", round=0),
         rod("colonnette", [0.415, 0.4, 0.415], [0.415, 1.66, 0.415], 0.055, n_, mirror="xz"),
         cube("col_base", [0.415, 0.44, 0.415], [0.15, 0.1, 0.15], m, mirror="xz", round=0.01), cube("col_cap", [0.415, 1.6, 0.415], [0.15, 0.1, 0.15], m, mirror="xz", round=0.01),
         cube("neck_top", [0, 1.68, 0], [1.0, 0.1, 1.0], n_, round=0.005), cube("bed", [0, 1.76, 0], [1.1, 0.08, 1.1], m, round=0.005),
         cube("corona", [0, 1.87, 0], [1.26, 0.16, 1.26], n_, round=0.01), cube("sima", [0, 1.98, 0], [1.18, 0.08, 1.18], m, round=0.03)]
    for k in (-3, -2, -1, 0, 1, 2, 3):
        v = k * 0.155
        s += [cube(f"dent_z{k + 3}", [v, 1.76, 0.56], [0.06, 0.09, 0.12], d, mirror="z", mode="sub", round=0),
              cube(f"dent_x{k + 3}", [0.56, 1.76, v], [0.12, 0.09, 0.06], d, mirror="x", mode="sub", round=0)]
    for axis, sign in (("z", 1), ("z", -1), ("x", 1), ("x", -1)):
        n = f"{axis}{int(sign > 0)}"
        box = lambda name, y, w, h, depth, c, mode, off=0.46: cube(name + n, [0, y, sign * off] if axis == "z" else [sign * off, y, 0],
                                                                   [w, h, depth] if axis == "z" else [depth, h, w], c, mode=mode, round=0)
        s += [box("sink1", 1.02, 0.6, 0.98, 0.07, d, "sub"), box("sink2", 1.02, 0.48, 0.86, 0.12, d, "sub"), box("field", 1.02, 0.4, 0.78, 0.06, m, "add", 0.405)]
        for j, (y, w) in enumerate(((1.27, 0.3), (1.15, 0.24), (1.03, 0.32), (0.91, 0.18))):
            for q in range(int(w / 0.045)):
                x = -w / 2 + 0.022 + 0.045 * q
                if (q * 7 + j * 3) % 5:
                    s.append(cube(f"ink{n}{j}_{q}", [x, y, sign * 0.435] if axis == "z" else [sign * 0.435, y, x], [0.022, 0.06, 0.03] if axis == "z" else [0.03, 0.06, 0.022], d, mode="sub", round=0))
    s += [cube("socket", [0.2, 2.02, 0.1], [0.16, 0.08, 0.26], d, mirror="x", mode="sub", round=0.01)]
    return {"layers": [layer("Marble", s, 0.4)]}


def podium():
    st, t, u = "#b9ad95", "#cfc4ad", "#dad1bd"
    w = [cube("core", [0, 1.25, 0], [6.0, 2.5, 3.0], st, round=0.005),
         cube("base0", [0, 0.14, 0], [6.0, 0.28, 3.44], t, round=0.01), cube("base1", [0, 0.34, 0], [6.0, 0.12, 3.3], u, round=0.03),
         cube("base2", [0, 0.45, 0], [6.0, 0.1, 3.16], t, round=0.005),
         cube("cap0", [0, 2.14, 0], [6.0, 0.1, 3.14], t, round=0.005), cube("cap1", [0, 2.25, 0], [6.0, 0.12, 3.28], u, round=0.03),
         cube("cap2", [0, 2.41, 0], [6.0, 0.2, 3.46], t, round=0.01)]
    for x in (-2.0, 0.0, 2.0):
        k = int(x) + 2
        w += [cube(f"sink{k}", [x, 1.29, 1.5], [1.5, 1.3, 0.14], st, mirror="z", mode="sub", round=0), cube(f"sink_in{k}", [x, 1.29, 1.5], [1.3, 1.1, 0.26], st, mirror="z", mode="sub", round=0),
              cube(f"field{k}", [x, 1.29, 1.36], [1.06, 0.86, 0.1], t, mirror="z", round=0.01)]
    for x in (-2.95, -1.0, 1.0, 2.95):
        k = int(x * 10) + 40
        width = 0.1 if abs(x) > 2 else 0.34
        w += [cube(f"pil{k}", [x, 1.29, 1.52], [width, 1.6, 0.1], u, mirror="z", round=0.005),
              cube(f"pilb{k}", [x, 0.56, 1.53], [width + 0.08, 0.12, 0.14], t, mirror="z", round=0.005), cube(f"pilc{k}", [x, 2.02, 1.53], [width + 0.08, 0.12, 0.14], t, mirror="z", round=0.005)]
    w += [cube(f"dentil{i}", [-2.9 + 0.2 * i, 2.08, 1.58], [0.1, 0.1, 0.14], u, mirror="z", round=0.005) for i in range(30)]
    w += [cube(f"top_joint{i}", [-2.0 + 1.0 * i, 2.52, 0], [0.025, 0.05, 3.5], st, mode="sub", round=0) for i in range(5)]
    w.append(cube("top_joint_x", [0, 2.52, 0], [6.2, 0.05, 0.025], st, mode="sub", round=0))
    return {"layers": [layer("Stone", w, 0.85)]}


def milestone():
    st, t, d = "#b7ab92", "#c9bea6", "#8f846e"
    w = [cube("foot", [0, 0.16, 0], [0.82, 0.32, 0.82], st, round=0.015), cube("foot_top", [0, 0.37, 0], [0.68, 0.1, 0.68], t, round=0.04),
         lathe("shaft", 1.28, [[0.3, -0.86], [0.29, -0.3], [0.268, 0.4], [0.25, 0.86]], t),
         rod("collar_lo", [0, 0.42, 0], [0, 0.52, 0], 0.34, st), rod("collar", [0, 2.08, 0], [0, 2.16, 0], 0.29, st), rod("cap", [0, 2.16, 0], [0, 2.24, 0], 0.25, t),
         lathe("dome", 2.26, [[0.23, -0.04], [0.19, -0.005], [0.1, 0.025], [0.0, 0.04]], t),
         cube("face", [0, 1.45, 0.42], [0.6, 1.05, 0.36], t, mode="sub", round=0)]
    rng = random.Random(7)
    for j, y in enumerate((1.86, 1.71, 1.56, 1.41, 1.26, 1.11)):
        x = -0.13
        k = 0
        while x < 0.12:
            kind = rng.randrange(4)
            if kind < 3:
                w.append(cube(f"l{j}_{k}", R4(x, y, 0.24), [0.014, 0.09, 0.04], d, rotate=[0, 0, (0, 22, -22)[kind]], mode="sub", round=0))
                if rng.random() < 0.4:
                    w.append(cube(f"h{j}_{k}", R4(x + 0.012, y + rng.choice((-0.04, 0, 0.04)), 0.24), [0.04, 0.013, 0.04], d, mode="sub", round=0))
            x, k = x + 0.038, k + 1
    w += [group("frame", [cube("fo", [0, 1.48, 0.235], [0.36, 0.95, 0.03], d, round=0), cube("fi", [0, 1.48, 0.235], [0.32, 0.91, 0.2], d, mode="sub", round=0)], mode="sub"),
          cube("chip", [0.4, 0.42, 0.4], [0.2, 0.2, 0.2], st, rotate=[35, 45, 0], mode="sub", round=0)]
    return {"layers": [layer("Stone", w, 0.9)]}


def paving():
    """4 x 4 m tile of polygonal basalt; the joint pattern repeats across all four edges."""
    rng = random.Random(11)
    size, cells = 4.0, 5
    step = size / cells
    pts = [((i + 0.5) * step - 2 + rng.uniform(-.27, .27) * step, (j + 0.5) * step - 2 + rng.uniform(-.27, .27) * step) for i in range(cells) for j in range(cells)]
    every = [(x + a * size, z + b * size) for x, z in pts for a in (-1, 0, 1) for b in (-1, 0, 1)]
    edges = {}
    for p in pts:
        poly = [(p[0] - 2, p[1] - 2), (p[0] + 2, p[1] - 2), (p[0] + 2, p[1] + 2), (p[0] - 2, p[1] + 2)]
        for q in every:
            if q == p or math.dist(p, q) > 2.6:
                continue
            nx, nz = q[0] - p[0], q[1] - p[1]
            lim = (nx * (p[0] + q[0]) + nz * (p[1] + q[1])) / 2
            out = []
            for i, a in enumerate(poly):
                b = poly[(i + 1) % len(poly)]
                da, db = a[0] * nx + a[1] * nz - lim, b[0] * nx + b[1] * nz - lim
                if da <= 0:
                    out.append(a)
                if da * db < 0:
                    f = da / (da - db)
                    out.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])))
            poly = out
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if math.dist(a, b) > 0.03 and abs(mx) < 2.3 and abs(mz) < 2.3:
                edges[(round(mx, 2), round(mz, 2))] = (a, b)
    s = [cube("slab", [0, 0.18, 0], [4, 0.2, 4], "#4a4d52", round=0)]
    for i, ((mx, mz), (a, b)) in enumerate(edges.items()):
        dx, dz = b[0] - a[0], b[1] - a[1]
        s.append(cube(f"joint{i}", R4(mx, 0.28, mz), R4(math.hypot(dx, dz) + 0.035, 0.14, 0.035), "#34363a", rotate=[0, round(math.degrees(math.atan2(-dz, dx)), 2), 0], mode="sub", round=0))
    g = [cube("bed", [0, 0.06, 0], [4, 0.12, 4], "#6b5a42", round=0)]
    return {"layers": [layer("Stone", s, 0.75), layer("Ground", g, 0.95)]}


def reticulate():
    st, br, br2 = "#8d877a", "#94482e", "#a9593b"
    face = [cube("core", [0, 1.5, 0], [3.9, 3.0, 0.5], st, round=0.0)]
    step = 0.17
    for d in (-1, 1):
        for i in range(-22, 23):
            x = i * step
            if abs(x) < 3.5:
                face.append(cube(f"net{int(d > 0)}_{i + 22}", R4(x, 1.5, 0.25), [0.022, 5.0, 0.07], st, rotate=[0, 0, 45 * d], mirror="z", mode="sub", round=0))
    b = []
    rows = 30
    for k in range(rows):  # toothed quoins: long and short courses in runs of five
        w = 0.62 if (k // 5) % 2 == 0 else 0.42
        b.append(cube(f"quoin{k}", [2.0 - w / 2, 0.05 + 0.1 * k, 0], [w, 0.082, 0.56], br2 if k % 2 else br, mirror="x", round=0.008))
    b.append(cube("quoin_core", [1.83, 1.5, 0], [0.3, 3.0, 0.52], br, mirror="x", round=0))
    for j, y in enumerate((0.09, 1.05, 2.01, 2.93)):
        for k in range(2):
            x = -2.0
            i = 0
            while x < 2.0 - 0.01:
                w = min(0.4, 2.0 - x) if not (k and i == 0) else 0.2
                b.append(cube(f"band{j}_{k}_{i}", R4(x + w / 2, y + 0.09 * k - 0.045, 0), R4(w - 0.014, 0.078, 0.56), br2 if (i + k) % 2 else br, round=0.008))
                x, i = x + w, i + 1
        b.append(cube(f"mortar{j}", [0, y, 0], [4.0, 0.16, 0.52], br, round=0))
    cop = [cube("cope", [0, 3.08, 0], [4.0, 0.14, 0.66], "#a29b8b", round=0.02)]
    return {"layers": [layer("Stone", face + cop, 0.9), layer("Brick", b, 0.9)]}


# ---------------------------------------------------------------- props

def cnc_handle(n, side, x, y, r, width, thick, c):
    """Ear handle: a square-section C cut from a disc."""
    return arc_bar(n, (side * x, y, 0), r, width, thick, [side * (x + r), y, 0], [2 * r + 0.02, 2 * r + width + 0.1, thick + 0.1], c)


def amphora():
    t, t2 = "#a4522f", "#8f4426"
    s = [lathe("body", 0.42, [[0.09, -0.34], [0.19, -0.3], [0.27, -0.19], [0.3, -0.04], [0.29, 0.1], [0.23, 0.23], [0.11, 0.3], [0.09, 0.34]], t),
         rod("foot", [0, 0.03, 0], [0, 0.1, 0], 0.11, t2), rod("neck", [0, 0.7, 0], [0, 0.89, 0], 0.09, t), rod("collar", [0, 0.745, 0], [0, 0.765, 0], 0.105, t2),
         rod("rim_lo", [0, 0.865, 0], [0, 0.885, 0], 0.118, t2), rod("rim", [0, 0.885, 0], [0, 0.925, 0], 0.135, t), rod("mouth", [0, 0.7, 0], [0, 1.1, 0], 0.062, "#5e2c18", mode="sub")]
    for y in (0.3, 0.33, 0.56):
        s.append(group(f"line{int(y * 100)}", [rod(f"lo{int(y * 100)}", [0, y - .006, 0], [0, y + .006, 0], 0.5, t2), rod(f"li{int(y * 100)}", [0, y - .1, 0], [0, y + .1, 0], 0.292 if y > .4 else 0.284, t2, mode="sub")], mode="sub"))
    for side in (-1, 1):
        k = int(side > 0)
        s += [cube(f"h_top{k}", [side * 0.14, 0.815, 0], [0.13, 0.055, 0.062], t2, round=0.008),
              cnc_handle(f"h_bend{k}", side, 0.19, 0.745, 0.07, 0.055, 0.062, t2) if False else
              group(f"h_bend{k}", [rod(f"hbo{k}", [side * 0.2, 0.75, -0.031], [side * 0.2, 0.75, 0.031], 0.0925, t2), rod(f"hbi{k}", [side * 0.2, 0.75, -1], [side * 0.2, 0.75, 1], 0.0375, t2, mode="sub"),
                                   cube(f"hbc{k}", [side * 0.3, 0.8, 0], [0.2, 0.1, 0.2], t2, mode="intersect", round=0)]),
              cube(f"h_down{k}", [side * 0.265, 0.66, 0], [0.055, 0.2, 0.062], t2, round=0.008)]
    base = [rod("ring", [0, 0, 0], [0, 0.07, 0], 0.22, "#8a857a"), rod("ring_top", [0, 0.06, 0], [0, 0.11, 0], 0.18, "#999488"), rod("ring_hole", [0, 0.03, 0], [0, 0.3, 0], 0.11, "#77736a", mode="sub")]
    return {"layers": [layer("Terracotta", s, 0.75), layer("Stone", base, 0.85)]}


def urn():
    m, n_, d = "#e6e2d8", "#d8d4c9", "#b9b5aa"
    s = [rod("foot", [0, 0, 0], [0, 0.025, 0], 0.13, m), rod("foot_step", [0, 0.025, 0], [0, 0.045, 0], 0.105, n_), rod("stem", [0, 0.045, 0], [0, 0.075, 0], 0.08, m),
         lathe("body", 0.175, [[0.08, -0.11], [0.15, -0.065], [0.182, 0.0], [0.178, 0.055], [0.15, 0.105]], m),
         rod("lip", [0, 0.275, 0], [0, 0.3, 0], 0.165, n_), rod("seam", [0, 0.3, 0], [0, 0.312, 0], 0.135, d), rod("lid_rim", [0, 0.312, 0], [0, 0.335, 0], 0.17, m),
         lathe("lid", 0.37, [[0.15, -0.035], [0.12, 0.0], [0.07, 0.025], [0.035, 0.035]], m),
         rod("knob_neck", [0, 0.4, 0], [0, 0.42, 0], 0.022, n_), ball("knob", [0, 0.435, 0], [0.062, 0.05, 0.062], m),
         rod("band", [0, 0.228, 0], [0, 0.246, 0], 0.186, n_)]
    for i, a, p in around(20, 0.2, 0.1):  # sharp flutes on the lower body
        s.append({"name": f"flute{i}", "brush": "cylinder", "from": around_point(0.155, a, 0.075), "to": around_point(0.197, a, 0.18), "radius": 0.016, "color": n_, "mode": "sub"})
    for side in (-1, 1):
        k = int(side > 0)
        s += [cnc_handle(f"handle{k}", side, 0.185, 0.19, 0.045, 0.026, 0.032, n_), cube(f"plate{k}", [side * 0.176, 0.19, 0], [0.03, 0.135, 0.05], m, round=0.004)]
    return {"layers": [layer("Marble", s, 0.35)]}


def chest():
    wd, wd2, me, br = "#6b4527", "#7c522f", "#3c3e42", "#9a7b45"
    wood = [cube("box", [0, 0.27, 0], [0.9, 0.4, 0.5], wd, round=0.008)]
    for y in (0.2, 0.34):
        wood.append(cube(f"plank{int(y * 100)}", [0, y, 0], [1.0, 0.008, 0.6], wd, mode="sub", round=0) if False else cube(f"plank{int(y * 100)}", [0, y, 0.25], [1.0, 0.008, 0.012], wd, mirror="z", mode="sub", round=0))
    lid_r, lid_c = 0.45, 0.502 - 0.45 + 0.08
    lid = lambda n, x, w, grow, c: group(n, [rod(n + "c", [x - w / 2, lid_c, 0], [x + w / 2, lid_c, 0], lid_r + grow, c),
                                            cube(n + "k", [x, 0.492 + 0.25, 0], [w + 0.1, 0.5, 0.5 + 2 * grow], c, mode="intersect", round=0)])
    wood += [lid("lid", 0, 0.9, 0, wd2), cube("lid_lip", [0, 0.497, 0], [0.92, 0.022, 0.52], wd2, round=0.004)]
    for z in (-0.12, 0.0, 0.12):
        wood.append(cube(f"lidplank{int(z * 100) + 20}", [0, 0.56, z], [1.0, 0.12, 0.007], wd, mode="sub", round=0))
    metal = []
    for x in (-0.31, 0.31):
        k = int(x > 0)
        metal += [cube(f"strap{k}", [x, 0.27, 0], [0.06, 0.4, 0.512], me, round=0.002), lid(f"lstrap{k}", x, 0.06, 0.008, me)]
        for y in (0.1, 0.19, 0.29, 0.39, 0.45):
            metal.append(ball(f"nail{k}_{int(y * 100)}", [x, y, 0.258], 0.026, br, mirror="z"))
        metal += [rod(f"hinge{k}", [x - 0.055, 0.474, -0.27], [x + 0.055, 0.474, -0.27], 0.017, me), cube(f"hleaf{k}", [x, 0.474, -0.258], [0.07, 0.07, 0.014], me, round=0.002),
                  cube(f"hcut{k}", [x, 0.474, -0.27], [0.008, 0.05, 0.05], me, mode="sub", round=0)]
    metal += [cube("corner", [0.445, 0.1, 0.245], [0.035, 0.07, 0.035], me, mirror="xz", round=0.002),
              cube("lock", [0, 0.39, 0.256], [0.15, 0.13, 0.016], me, round=0.003), cube("hasp", [0, 0.485, 0.268], [0.05, 0.12, 0.016], br, round=0.003),
              rod("staple", [0, 0.44, 0.26], [0, 0.44, 0.29], 0.014, me), cube("keyway", [0, 0.37, 0.265], [0.014, 0.045, 0.03], "#111214", mode="sub", round=0),
              cube("lid_hinge", [0, 0.51, 0.262], [0.08, 0.03, 0.016], me, round=0.002)]
    for side in (-1, 1):
        k = int(side > 0)
        x = side * 0.458
        metal += [cube(f"ear{k}", [x, 0.36, 0], [0.024, 0.045, 0.09], me, round=0.002),
                  group(f"pull{k}", [rod(f"po{k}", [x + side * 0.008 - 0.008, 0.31, 0], [x + side * 0.008 + 0.008, 0.31, 0], 0.062, br), rod(f"pi{k}", [x - 0.1, 0.31, 0], [x + 0.1, 0.31, 0], 0.044, br, mode="sub")])]
    wood += [cube("leg", [0.4, 0.035, 0.2], [0.07, 0.07, 0.07], wd, mirror="xz", round=0.006)]
    return {"layers": [layer("Wood", wood, 0.7), layer("Metal", metal, 0.45)]}


def sella():
    wd, wd2, br, br2 = "#66401f", "#7a5030", "#a8843f", "#8c6c30"
    wood = [cube("seat", [0, 0.475, 0], [0.54, 0.05, 0.42], wd, round=0.006), cube("seat_lip", [0, 0.503, 0], [0.56, 0.016, 0.44], wd2, round=0.003),
            cube("seat_sink", [0, 0.52, 0], [0.46, 0.03, 0.34], wd, mode="sub", round=0), cube("cushion_slot", [0, 0.475, 0.212], [0.46, 0.014, 0.02], wd, mirror="z", mode="sub", round=0),
            cube("rail", [0, 0.445, 0.17], [0.5, 0.03, 0.05], wd2, mirror="z", round=0.003)]
    metal = []
    for z in (-0.17, 0.17):
        k = int(z > 0)
        for side in (-1, 1):
            n = f"{k}{int(side > 0)}"
            metal.append(arc_bar("leg" + n, (side * 0.484, 0.747, z + side * 0.0), 0.763, 0.036, 0.04, [0, 0.245, z], [0.47, 0.42, 0.06], br))
            metal += [cube("shoe" + n, [side * 0.22, 0.034, z], [0.075, 0.028, 0.062], br2, round=0.004), cube("sole" + n, [side * 0.22, 0.01, z], [0.095, 0.022, 0.075], br, round=0.004),
                      cube("head" + n, [side * 0.22, 0.442, z], [0.07, 0.022, 0.058], br2, round=0.003)]
    for z in (-0.198, 0.198):
        k = int(z > 0)
        y = 0.225
        metal += [rod(f"disc{k}", [0, y, z - 0.008], [0, y, z + 0.008], 0.038, br2), rod(f"boss{k}", [0, y, z - 0.018], [0, y, z + 0.018], 0.016, br)]
    metal.append(rod("axle", [0, 0.225, -0.2], [0, 0.225, 0.2], 0.012, br2))
    return {"layers": [layer("Wood", wood, 0.65), layer("Metal", metal, 0.4)]}


def brazier():
    b, b2, b3 = "#8a6a34", "#a17e41", "#6f5428"
    s = [lathe("bowl", 0.69, [[0.07, -0.08], [0.17, -0.055], [0.235, -0.01], [0.265, 0.07]], b),
         lathe("hollow", 0.745, [[0.03, -0.085], [0.14, -0.06], [0.215, -0.01], [0.245, 0.05]], b3, mode="sub"),
         rod("open", [0, 0.775, 0], [0, 1.0, 0], 0.245, b3, mode="sub"), ring("flange", 0.755, 0.785, 0.3, 0.24, b2), ring("bead", 0.71, 0.725, 0.272, 0.23, b2),
         ring("brace", 0.315, 0.34, 0.185, 0.16, b2)]
    for i in range(3):
        a = 120 * i
        kids = [arc_bar(f"bar{i}", (0, 0.402, 0.731), 0.574, 0.036, 0.034, [0, 0.35, 0.2], [0.1, 0.58, 0.24], b, plane="zy"),
                cube(f"lug{i}", [0, 0.655, 0.212], [0.06, 0.05, 0.075], b2, round=0.004), cube(f"knee{i}", [0, 0.33, 0.172], [0.05, 0.05, 0.05], b2, round=0.006),
                cube(f"ankle{i}", [0, 0.075, 0.268], [0.05, 0.03, 0.05], b2, round=0.004), cube(f"paw{i}", [0, 0.032, 0.285], [0.075, 0.064, 0.09], b, round=0.018)]
        for j in (-1, 1):
            kids.append(cube(f"toe{i}{j + 1}", [j * 0.013, 0.02, 0.33], [0.007, 0.05, 0.05], b3, mode="sub", round=0))
        s.append(group(f"leg{i}", kids, rotate=[0, a, 0]))
    for i, a in enumerate((60, 180, 300)):  # loose ring handles hung in lugs, clear of the bowl
        s.append(group(f"handle{i}", [cube(f"eye{i}", [0, 0.755, 0.305], [0.05, 0.05, 0.04], b2, round=0.004),
                                      group(f"hr{i}", [rod(f"hro{i}", [0, 0.69, 0.318], [0, 0.69, 0.336], 0.072, b2), rod(f"hri{i}", [0, 0.69, 0.2], [0, 0.69, 0.4], 0.052, b2, mode="sub")])], rotate=[0, a, 0]))
    for i, a, p in around(12, 0.296, 0.77):
        s.append(ball(f"stud{i}", p, 0.022, b))
    return {"layers": [layer("Metal", s, 0.4)]}


def lamp(nozzles=1, lug="leaf"):
    t, t2, d = "#b0603a", "#9a5030", "#6a3420"
    s = [rod("foot", [0, 0, 0], [0, 0.015, 0], 0.13, t2), lathe("belly", 0.063, [[0.13, -0.05], [0.185, -0.02], [0.195, 0.01], [0.175, 0.05]], t),
         rod("shoulder", [0, 0.108, 0], [0, 0.124, 0], 0.175, t2), rod("discus", [0, 0.1, 0], [0, 0.2, 0], 0.135, t2, mode="sub"), rod("disc_floor", [0, 0.08, 0], [0, 0.103, 0], 0.136, t),
         ring("disc_ring", 0.1, 0.112, 0.085, 0.068, t), rod("air", [0, 0.03, 0], [0, 0.2, 0], 0.018, d, mode="sub")]
    for i, a, p in around(8, 0.045, 0.104):
        s.append(cube(f"petal{i}", p, [0.02, 0.014, 0.045], t, rotate=[0, a, 0], round=0.006))
    for i, a, p in around(28, 0.156, 0.124):
        s.append(ball(f"bead{i}", p, 0.018, t))
    angles = (90,) if nozzles == 1 else (60, 120)
    for k, a in enumerate(angles):
        kids = [cube(f"neck{k}", [0, 0.066, 0.23], [0.1, 0.085, 0.14], t, round=0.012), rod(f"tip{k}", [0, 0.0235, 0.31], [0, 0.1085, 0.31], 0.062, t),
                rod(f"wick_rim{k}", [0, 0.105, 0.31], [0, 0.118, 0.31], 0.045, t2), rod(f"wick{k}", [0, 0.05, 0.31], [0, 0.2, 0.31], 0.029, d, mode="sub"),
                cube(f"channel{k}", [0, 0.115, 0.215], [0.022, 0.022, 0.1], d, mode="sub", round=0),
                rod(f"volute_l{k}", [-0.058, 0.04, 0.232], [-0.058, 0.108, 0.232], 0.027, t2), rod(f"volute_r{k}", [0.058, 0.04, 0.232], [0.058, 0.108, 0.232], 0.027, t2),
                rod(f"eye_l{k}", [-0.058, 0.09, 0.232], [-0.058, 0.13, 0.232], 0.01, d, mode="sub"), rod(f"eye_r{k}", [0.058, 0.09, 0.232], [0.058, 0.13, 0.232], 0.01, d, mode="sub")]
        s.append(group(f"nozzle{k}", kids, rotate=[0, a, 0]))
    if lug == "leaf":  # solid pierced-free tab rising at the back
        tab = [cube("tab", [-0.21, 0.135, 0], [0.04, 0.12, 0.09], t, rotate=[0, 0, 22], round=0.015), cube("tab_root", [-0.18, 0.085, 0], [0.06, 0.05, 0.08], t, round=0.012)]
        for z in (-0.02, 0.02):
            tab.append(cube(f"vein{int(z > 0)}", [-0.235, 0.15, z], [0.014, 0.09, 0.008], d, rotate=[0, 0, 22], mode="sub", round=0))
        s.append(group("handle", tab))
    else:
        s.append(cube("lug", [-0.205, 0.075, 0], [0.07, 0.045, 0.07], t2, round=0.012))
    return {"layers": [layer("Terracotta", s, 0.7)]}


def altar():
    st, t, u, d = "#bfb399", "#d0c6af", "#ddd4c0", "#a3987f"
    s = [cube("step", [0, 0.045, 0], [0.82, 0.09, 0.72], st, round=0.008), cube("base", [0, 0.14, 0], [0.74, 0.1, 0.64], t, round=0.008), cube("base_mould", [0, 0.215, 0], [0.66, 0.06, 0.56], u, round=0.02),
         cube("shaft", [0, 0.55, 0], [0.56, 0.62, 0.46], t, round=0.004),
         cube("neck", [0, 0.875, 0], [0.62, 0.035, 0.52], u, round=0.008), cube("cap", [0, 0.93, 0], [0.74, 0.08, 0.64], t, round=0.008), cube("cap_top", [0, 0.98, 0], [0.7, 0.03, 0.6], u, round=0.004),
         triangle("pedim", 0.19, 0.11, 0.992, 0.24, 0.3, u),
         rod("focus_rim", [0, 0.99, 0], [0, 1.035, 0], 0.17, t), rod("focus", [0, 1.005, 0], [0, 1.2, 0], 0.125, d, mode="sub")]
    for side in (-1, 1):
        k = int(side > 0)
        x = side * 0.27
        s += [rod(f"bolster{k}", [x, 1.07, -0.29], [x, 1.07, 0.29], 0.078, u), rod(f"waist{k}", [x, 1.07, -0.02], [x, 1.07, 0.02], 0.088, st)]
        for z in (-0.16, 0.16):
            s.append(rod(f"band{k}{int(z > 0)}", [x, 1.07, z - 0.012], [x, 1.07, z + 0.012], 0.086, t))
        for z in (-0.3, 0.3):
            n = f"{k}{int(z > 0)}"
            s += [rod("end" + n, [x, 1.07, z - 0.022], [x, 1.07, z + 0.022], 0.094, t),
                  group("spiral" + n, [rod("so" + n, [x, 1.07, z + (0.012 if z > 0 else -0.012) - 0.02], [x, 1.07, z + (0.012 if z > 0 else -0.012) + 0.02], 0.064, d),
                                       rod("si" + n, [x, 1.07, z - 1], [x, 1.07, z + 1], 0.043, d, mode="sub")], mode="sub"),
                  ball("eye" + n, [x, 1.07, z + (0.02 if z > 0 else -0.02)], [0.04, 0.04, 0.035], u)]
    for side in (-1, 1):  # garland hung between two bosses
        s.append(rod(f"peg{int(side > 0)}", [side * 0.21, 0.76, 0.2], [side * 0.21, 0.76, 0.265], 0.032, u))
        for j, dx in enumerate((-0.012, 0.022)):
            s.append(cube(f"tie{int(side > 0)}{j}", [side * 0.21 + dx * side, 0.67, 0.234], [0.018, 0.15, 0.012], u, rotate=[0, 0, side * (j * 14 - 4)], round=0.003))
    for i in range(13):
        f = -1 + 2 * i / 12
        y = 0.745 - 0.14 * (1 - f * f)
        r = 0.028 + 0.018 * (1 - f * f)
        s.append(ball(f"fruit{i}", R4(0.2 * f, y, 0.238), R4(1.7 * r, 2 * r, 1.5 * r), t if i % 2 else u))
    for j, (y, w) in enumerate(((0.47, 0.34), (0.4, 0.28), (0.33, 0.2))):
        for q in range(int(w / 0.032)):
            if (q * 5 + j) % 4:
                s.append(cube(f"ink{j}_{q}", [-w / 2 + 0.016 + 0.032 * q, y, 0.23], [0.015, 0.045, 0.024], d, mode="sub", round=0))
    return {"layers": [layer("Stone", s, 0.8)]}


def wheel():
    wd, wd2, me, me2 = "#7a5030", "#8d5e38", "#46494e", "#5a5d63"
    y = 0.57
    zr = lambda n, r, z0, z1, c, **k: rod(n, [0, y, z0], [0, y, z1], r, c, **k)
    wood = [group("felloe", [zr("fo", 0.535, -0.045, 0.045, wd), zr("fi", 0.445, -1, 1, wd, mode="sub")])]
    for i in range(8):
        a = rad(45 * i + 22.5)
        wood.append(rod(f"spoke{i}", R4(0.1 * cos(a), y + 0.1 * sin(a), 0), R4(0.46 * cos(a), y + 0.46 * sin(a), 0), 0.028, wd2))
        b = 45 * i
        wood.append(cube(f"fjoint{i}", R4(0.49 * cos(rad(b)), y + 0.49 * sin(rad(b)), 0), [0.14, 0.008, 0.2], wd, rotate=[0, 0, b], mode="sub", round=0) if True else None)
    wood += [zr("hub", 0.125, -0.075, 0.075, wd), zr("nave", 0.085, -0.13, 0.13, wd2)]
    metal = [group("tyre", [zr("to", 0.57, -0.052, 0.052, me), zr("ti", 0.533, -1, 1, me, mode="sub")])]
    for z in (-0.105, 0.105):
        k = int(z > 0)
        metal.append(group(f"band{k}", [zr(f"bo{k}", 0.098, z - 0.014, z + 0.014, me2), zr(f"bi{k}", 0.083, -1, 1, me2, mode="sub")]))
    metal += [zr("axle_cap", 0.045, -0.15, 0.15, me), cube("pin", [0, y, 0.156], [0.025, 0.11, 0.014], me2, round=0.002)]
    for i in range(16):
        a = rad(22.5 * i + 11)
        metal.append(ball(f"nail{i}", R4(0.55 * cos(a), y + 0.55 * sin(a), 0.052), 0.024, me2, mirror="z"))
    return {"layers": [layer("Wood", wood, 0.7), layer("Metal", metal, 0.45)]}


FIXES = {
    "medieval/architecture/walls/wall_buttressed": buttressed, "medieval/architecture/walls/wall_rubble_ruin": ruin,
    "roman/architecture/*/arch_single": arch_single, "roman/architecture/*/vault_barrel": vault,
    "roman/architecture/*/composite_capital": lambda: capital(True), "roman/architecture/*/corinthian_capital": lambda: capital(False),
    "roman/architecture/*/pediment": pediment, "roman/architecture/*/plinth_statue": plinth, "roman/architecture/*/podium": podium,
    "roman/**/milestone": milestone, "roman/**/paving_slab": paving, "roman/architecture/*/wall_reticulate": reticulate,
    "roman/props/**/amphora": amphora, "roman/props/**/urn": urn, "roman/props/**/chest_arca": chest, "roman/props/**/sella_curulis": sella,
    "roman/props/**/brazier": brazier, "roman/props/**/lucerna": lamp, "roman/props/**/altar": altar, "roman/props/**/cart_wheel": wheel,
}
EXTRA = {"lucerna": {"c13": lambda: lamp(2, "leaf"), "c14": lambda: lamp(1, "lug")}}


def main():
    lib = ROOT
    for pattern, f in FIXES.items():
        d = next(p for p in lib.glob(pattern) if (p / "meta.json").exists())
        if len(sys.argv) > 1 and d.name not in sys.argv[1:]:
            continue
        for c, fn in {"c12": f, **EXTRA.get(d.name, {})}.items():
            spec, sdf = d / "candidates" / f"{c}.json", d / "build" / f"{c}.sdf"
            sdf.parent.mkdir(exist_ok=True)
            try:
                json.dump(fn(), open(spec, "w"), indent=1)
                b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
                v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
                out = (v.stdout + v.stderr).strip()
                bad = [l for l in out.splitlines() if "warn" in l or "separate" in l or "pieces" in l and "one " not in l]
                print(d.name, c, b.returncode, (b.stderr or "")[:300], bad[:4])
                if b.returncode == 0:
                    render(sdf, d / "img")
            except Exception as e:  # one broken design must not stop the rest
                print(d.name, c, "FAILED", repr(e)[:300])


if __name__ == "__main__":
    main()
