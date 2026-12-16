"""Hand-made c11 candidates for the batch 5 types whose Haiku designs were too weak, plus a brazier fix."""
import json, math, sys
from hand_batch4 import R, cube, rod, ball, layer
from render import GEODE, render
import subprocess

P = lambda r, a, y: [round(r * math.cos(a), 4), round(y, 4), round(r * math.sin(a), 4)]


def spline(n, pts, c, **k):
    return {"name": n, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, **k}


def courses(width, height, face, c, step=0.2, brick=0.5):
    """Mortar grooves on both faces: bed joints, and staggered head joints in alternating rows."""
    out = []
    for k in range(1, int(height / step - 0.01) + 1):
        y = round(k * step, 3)
        out.append(cube(f"bed{k}", [0, y, face], [width + 0.2, 0.025, 0.045], c, mode="sub", mirror="z", round=0))
    for k in range(int(height / step + 0.99)):
        x = -width / 2 + (brick / 2 if k % 2 else brick)
        j = 0
        while x < width / 2 - 0.05:
            out.append(cube(f"head{k}_{j}", [round(x, 3), round(k * step + step / 2, 3), face], [0.025, step, 0.045], c, mode="sub", mirror="z", round=0))
            x += brick
            j += 1
    return out


def window():
    br, st = "#9a4a2f", "#c2b79f"
    spring, steps = 1.65, ((0.35, 0.25, 0.04), (0.42, 0.06, -0.10), (0.49, -0.08, -0.30))
    wall = [cube("wall", [0, 1.5, 0], [3, 3, 0.5], br, round=0.01), *courses(3, 3, 0.25, br)]
    for i, (hw, z1, z0) in enumerate(steps):  # reveal widening towards the back, in three orders
        z, d = (z0 + z1) / 2, z1 - z0 + 0.02
        sill = 0.9 - 0.03 * i
        wall += [cube(f"open{i}", [0, (sill + spring) / 2, z], [2 * hw, spring - sill, d], br, mode="sub", round=0),
                 rod(f"head_cut{i}", [0, spring, z - d / 2], [0, spring, z + d / 2], hw, br, mode="sub")]
    wall.append(cube("plinth", [0, 0.15, 0], [3, 0.3, 0.6], "#8a4128", round=0.04))
    # voussoir ring on both faces: a half annulus cut by radial joints, keystone on top
    stone = []
    for side, z, r_in in (("f", 0.2, 0.36), ("b", -0.2, 0.50)):
        ring = [rod(f"ring{side}", [0, 0, -0.07], [0, 0, 0.07], r_in + 0.23, st),
                rod(f"bore{side}", [0, 0, -0.2], [0, 0, 0.2], r_in, st, mode="sub")]
        for i in range(10):
            am = math.radians(20 * i)
            ring.append(cube(f"joint{side}{i}", [round((r_in + 0.12) * math.cos(am), 4), round((r_in + 0.12) * math.sin(am), 4), 0], [0.3, 0.018, 0.3], st, mode="sub", rotate=[0, 0, 20 * i], round=0))
        ring.append(cube(f"upper{side}", [0, 0.5, 0], [2, 1, 0.3], st, mode="intersect", round=0))
        stone.append({"name": f"arch{side}", "at": [0, spring, z], "children": ring})
        stone.append(cube(f"key{side}", [0, round(spring + r_in + 0.14, 4), z], [0.17, 0.3, 0.17], "#d0c6ae", round=0.08))
        stone.append(cube(f"impost{side}", [r_in + 0.115, spring - 0.04, z], [0.27, 0.09, 0.15], st, mirror="x", round=0.1))
    stone += [cube("sill", [0, 0.85, 0.2], [1.0, 0.12, 0.18], st, round=0.12),
              cube("sill_in", [0, 0.8, -0.2], [1.2, 0.12, 0.18], st, round=0.12)]
    return {"layers": [layer("Brick", wall, 0.9), layer("Stone", stone, 0.7)]}


def ruined():
    br, co, co2 = "#94482e", "#8d877a", "#7f796d"
    heights = [2.2, 2.4, 2.2, 1.8, 1.8, 1.4, 1.2, 1.4, 1.8, 2.0, 1.6, 1.4, 1.0, 0.8, 0.8, 0.6]
    wall = [cube("facing", [0, 1.2, 0], [4, 2.4, 0.6], br, round=0.01), *courses(4, 2.4, 0.3, br)]
    core = []
    for i, h in enumerate(heights):
        x = round(-1.875 + 0.25 * i, 3)
        wall.append(cube(f"break{i}", [x, h + 1.0, 0], [0.252, 2.0, 0.9], br, mode="sub", round=0))
        top = h + (0.14, 0.04, 0.2, 0.1)[i % 4]
        core.append(cube(f"core{i}", [round(x * 0.98, 3), top / 2, 0], [0.32, top, 0.48], co, round=0.25, blend=0.05))
        core.append(ball(f"lump{i}", [round(x * 0.98 + 0.05, 3), round(top - 0.04, 3), (0.07, -0.08, 0.0)[i % 3]], [0.2, 0.15, 0.22], co2 if i % 2 else co, blend=0.03))
    for i, (x, y, w, h, z) in enumerate(((-1.2, 0.9, 0.5, 0.4, 0.3), (-0.95, 0.6, 0.5, 0.2, 0.3), (0.75, 1.3, 0.75, 0.4, 0.3), (1.0, 1.0, 0.5, 0.2, 0.3), (0.0, 0.5, 0.5, 0.2, -0.3), (-1.5, 1.5, 0.5, 0.4, -0.3))):
        wall.append(cube(f"patch{i}", [x, y, z], [w, h, 0.15], br, mode="sub", round=0))
    rubble_c, rubble_b = [], []
    for i, (x, z, s, a) in enumerate(((1.2, 0.42, 0.3, 20), (1.65, 0.4, 0.22, -35), (0.8, 0.38, 0.18, 50), (-0.4, -0.4, 0.24, 10))):
        rubble_c.append(ball(f"rubble{i}", [x, s * 0.3, z], [s * 1.2, s * 0.75, s], co2))
        rubble_b.append(cube(f"fallen{i}", [x - 0.24, 0.05, round(z * 1.05, 3)], [0.3, 0.1, 0.18], br, rotate=[0, a, 0], round=0.06))
    lean = lambda n, shapes: {"name": n, "at": [0, 0, 0], "rotate": [2, 0, 0], "children": shapes}
    return {"layers": [layer("Brick", [lean("lean_brick", wall), *rubble_b], 0.9), layer("Concrete", [lean("lean_core", core), *rubble_c], 0.95)]}


def shaft():
    c = "#dcd8cd"
    s = [{"name": "drum", "brush": "lathe", "at": [0, 2.8, 0], "color": c, "profile": [[0.4, -2.8], [0.3833, -0.933], [0.3667, 0.933], [0.35, 2.8]]}]
    for i in range(20):
        a = math.radians(18 * i)
        s.append(rod(f"flute{i}", P(0.417, a, 0.22), P(0.365, a, 5.28), 0.048, "#cfcabe", mode="sub", round=1))
    s += [rod("foot", [0, 0, 0], [0, 0.07, 0], 0.43, c, round=0.3), rod("fillet", [0, 0.07, 0], [0, 0.11, 0], 0.41, c, round=0.2),
          rod("neck_fillet", [0, 5.45, 0], [0, 5.49, 0], 0.372, c, round=0.2), rod("astragal", [0, 5.49, 0], [0, 5.57, 0], 0.395, c, round=0.6),
          rod("top", [0, 5.55, 0], [0, 5.6, 0], 0.36, c, round=0.1)]
    return {"layers": [layer("Marble", s, 0.4)]}


def corinthian():
    c, d, e = "#dcd8cd", "#d2cdc0", "#e4e0d6"
    s = [rod("stub", [0, 0, 0], [0, 0.14, 0], 0.33, d, round=0.05), rod("astragal", [0, 0.11, 0], [0, 0.18, 0], 0.37, c, round=0.6),
         {"name": "bell", "brush": "lathe", "at": [0, 0.61, 0], "color": d, "profile": [[0.31, -0.46], [0.305, -0.1], [0.33, 0.2], [0.42, 0.45]]}]
    bell = lambda y: 0.31 if y < 0.6 else 0.31 + 0.11 * ((y - 0.6) / 0.46) ** 2
    for tier, (top, phase, n) in enumerate(((0.52, 0.0, 8), (0.78, 22.5, 8))):
        for i in range(n):
            a = math.radians(phase + 45 * i)
            for k, (off, scale, rad) in enumerate(((0.0, 1.0, 0.062), (-0.16, 0.8, 0.05), (0.16, 0.8, 0.05))):
                h = 0.17 + (top - 0.17) * scale
                pts = [P(bell(0.17) + 0.015, a + off, 0.18) + [rad], P(bell(h * 0.6) + 0.035, a + off * 1.15, h * 0.62) + [rad],
                       P(bell(h) + 0.045, a + off, h - 0.03) + [rad * 0.9], P(bell(h) + 0.11, a + off * 0.8, h + 0.005) + [rad * 0.75],
                       P(bell(h) + 0.135, a + off * 0.75, h - 0.065) + [rad * 0.5]]
                s.append(spline(f"leaf{tier}_{i}_{k}", pts, c if k == 0 else e, blend=0.022))
    for i in range(4):
        for side in (-1, 1):
            a = math.radians(45 + 90 * i + side * 6)
            stem = [P(bell(0.6) + 0.02, a + side * 0.28, 0.6) + [0.03], P(0.44, a + side * 0.12, 0.88) + [0.034], P(0.54, a, 1.01) + [0.034]]
            curl = [P(0.555 + r * math.cos(t), a, 0.955 + r * math.sin(t)) + [w] for t, r, w in ((0.9, 0.075, 0.034), (0.0, 0.07, 0.032), (-1.57, 0.062, 0.03), (-3.14, 0.045, 0.028), (-4.71, 0.028, 0.026), (-6.28, 0.01, 0.025))]
            s.append(spline(f"volute{i}{side + 1}", stem + curl, e))
    ab = [cube("slab", [0, 1.125, 0], [1.0, 0.15, 1.0], c, round=0.05), cube("lip", [0, 1.19, 0], [1.05, 0.04, 1.05], e, round=0.1)]
    for i, (x, z) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        ab.append(rod(f"concave{i}", [x * 1.1, 0.9, z * 1.1], [x * 1.1, 1.4, z * 1.1], 0.7, c, mode="sub"))
    s.append({"name": "abacus", "at": [0, 0, 0], "children": ab})
    for i, (x, z) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        s.append(ball(f"rosette{i}", [x * 0.41, 1.11, z * 0.41], [0.1, 0.12, 0.1], e))
    return {"layers": [layer("Marble", s, 0.4)]}


def brazier():
    spec = json.load(open(R / "props/lighting/brazier/candidates/c02.json"))
    for sh in spec["layers"][0]["shapes"]:  # leg tops poked through the bowl floor
        if sh.get("name", "").startswith("leg"):
            sh["points"][0][1] = 0.645
    return spec


TYPES = {"architecture/walls/wall_window": window, "architecture/walls/wall_ruined": ruined, "architecture/orders/column_shaft_fluted": shaft,
         "architecture/orders/corinthian_capital": corinthian, "props/lighting/brazier": brazier}

if __name__ == "__main__":
    for t, f in TYPES.items():
        if len(sys.argv) > 1 and t.split("/")[-1] not in sys.argv[1:]:
            continue
        d = R / t
        spec = d / "candidates" / "c11.json"
        json.dump(f(), open(spec, "w"), indent=1)
        sdf = d / "build" / "c11.sdf"
        b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        print(t, b.returncode, (b.stderr or "")[:300], (v.stdout + v.stderr)[-400:])
        if b.returncode == 0:
            render(sdf, d / "img")
