"""Japanese: temple bracket set, temple column, frog-leg strut.
    python tools/designs/bracket_cluster.py bracket_cluster|column_temple|frog_leg_strut   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from render import ROOT
from hand_batch4 import cube, rod, layer
from hand_batch11 import ring

W, W2, W3, CUT = "#a98760", "#bd9a70", "#b38f66", "#a07c56"
ST, ST2, ST3 = "#99968d", "#aaa79d", "#b5b2a8"
MET = "#a88c50"


def sharp(shapes):
    for s in shapes:
        if "children" in s:
            sharp(s["children"])
        else:
            s.setdefault("blend", 0)
            s.setdefault("round", 0.008)
    return shapes


def box(n, x0, x1, y0, y1, z0, z1, c, **k):
    return cube(n, [round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), round((z0 + z1) / 2, 4)],
                [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)], c, round=k.pop("round", 0.008), **k)


def masu(n, x, y0, z, w, h, slot, depth=0.05, c=W2, cross=False):
    """Bearing block: coved lower half, a shadow line, and a slot in the top that the arm drops into."""
    a, cv = w / 2, h * 0.42
    s = [box("body", -a, a, 0, h, -a, a, c),
         rod("cx", [-w, 0, a], [w, 0, a], cv, CUT, mode="sub", mirror="z"),
         rod("cz", [a, 0, -w], [a, 0, w], cv, CUT, mode="sub", mirror="x"),
         box("lx", -w, w, cv + 0.008, cv + 0.022, a - 0.01, a + 0.02, CUT, mode="sub", mirror="z"),
         box("lz", a - 0.01, a + 0.02, cv + 0.008, cv + 0.022, -w, w, CUT, mode="sub", mirror="x"),
         box("slot", -w, w, h - depth, h + 0.05, -slot / 2, slot / 2, CUT, mode="sub")]
    if cross:
        s.append(box("slot2", -slot / 2, slot / 2, h - depth, h + 0.05, -w, w, CUT, mode="sub"))
    return {"name": n, "at": [x, round(y0, 4), z], "children": s}


def arm_end(n, axis, end, y0, t, r, mirror):
    """Cut that turns a square arm end into a convex curve rising from the underside."""
    def p(u, v, y):
        return [u, y, v] if axis == "x" else [v, y, u]
    lo, hi = [end - r, y0 - 0.05, -t], [end + 0.05, y0 + r, t]
    a, b = p(lo[0], lo[2], lo[1]), p(hi[0], hi[2], hi[1])
    return {"name": n, "mode": "sub", "mirror": mirror, "children": [
        box("corner", a[0], b[0], a[1], b[1], a[2], b[2], CUT),
        rod("curve", p(end - r, -t - 0.05, y0 + r), p(end - r, t + 0.05, y0 + r), r, CUT, mode="sub")]}


def arm(n, axis, length, y0, h, t, c=W):
    e, a = length / 2, t / 2
    body = box("bar", -e, e, y0, y0 + h, -a, a, c) if axis == "x" else box("bar", -a, a, y0, y0 + h, -e, e, c)
    return {"name": n, "children": [body, arm_end("end", axis, e, y0, t, h * 0.72, axis)]}


def bracket_cluster():
    s = [rod("stub", [0, 0, 0], [0, 0.56, 0], 0.235, W3, round=0.02),
         ring("stub_groove", 0.42, 0.445, 0.3, 0.22, CUT, mode="sub"),
         masu("daito", 0, 0.55, 0, 0.56, 0.32, 0.15, 0.08, cross=True)]
    y1 = 0.55 + 0.32 - 0.085                      # tier 1 sits in the daito slots
    s += [arm("a1x", "x", 1.14, y1, 0.19, 0.15), arm("a1z", "z", 1.14, y1, 0.19, 0.15)]
    m1 = y1 + 0.18
    s.append(masu("m1c", 0, m1, 0, 0.27, 0.18, 0.15, cross=True))
    for k in (-1, 1):
        s += [masu(f"m1x{k + 1}", k * 0.43, m1, 0, 0.25, 0.18, 0.15),
              masu(f"m1z{k + 1}", 0, m1, k * 0.43, 0.25, 0.18, 0.15, cross=True)]
    y2 = m1 + 0.18 - 0.055
    s += [arm("a2x", "x", 1.62, y2, 0.19, 0.15), arm("a2z", "z", 1.36, y2, 0.19, 0.15)]
    m2 = y2 + 0.18
    for k in (-1, 0, 1):
        s.append(masu(f"m2x{k + 1}", k * 0.66, m2, 0, 0.26, 0.18, 0.18))
    for k in (-1, 1):
        s.append(masu(f"m2z{k + 1}", 0, m2, k * 0.54, 0.24, 0.18, 0.15))
    y3 = m2 + 0.18 - 0.055
    s += [box("keta", -0.9, 0.9, y3, y3 + 0.24, -0.09, 0.09, W3),
          box("keta_line", -1, 1, y3 + 0.16, y3 + 0.178, 0.078, 0.12, CUT, mode="sub", mirror="z"),
          box("keta_end", 0.885, 0.95, y3 + 0.045, y3 + 0.195, -0.05, 0.05, CUT, mode="sub", mirror="x")]
    for k in (-1, 1):       # outer purlins carried by the stepped-out blocks
        z = k * 0.54
        s += [box(f"purlin{k + 1}", -0.5, 0.5, y3, y3 + 0.2, z - 0.075, z + 0.075, W3),
              box(f"purlin_end{k + 1}", 0.485, 0.55, y3 + 0.04, y3 + 0.16, z - 0.04, z + 0.04, CUT, mode="sub", mirror="x")]
    return {"layers": [layer("Wood", sharp(s), 0.75)]}


def column_temple():
    stone = [box("plinth", -0.48, 0.48, 0, 0.15, -0.48, 0.48, ST, round=0.02),
             box("joint_x", -0.5, 0.5, 0.11, 0.125, 0.455, 0.5, ST, mode="sub", mirror="z"),
             box("joint_z", 0.455, 0.5, 0.11, 0.125, -0.5, 0.5, ST, mode="sub", mirror="x"),
             {"name": "seat", "brush": "lathe", "at": [0, 0.29, 0], "color": ST2,
              "profile": [[0.43, -0.15], [0.365, -0.1], [0.32, -0.02], [0.305, 0.08], [0.3, 0.13]]},
             ring("torus", 0.385, 0.45, 0.33, 0.001, ST3)]
    wood = [{"name": "shaft", "brush": "lathe", "at": [0, 2.03, 0], "color": W,
             "profile": [[0.222, -1.6], [0.236, -0.9], [0.238, -0.45], [0.23, 0.3], [0.216, 1.0], [0.202, 1.6]]}]
    for i, (y, ln) in enumerate(((1.0, 1.14), (3.02, 1.3))):     # nuki through-beams, curved ends, wedges
        e = ln / 2
        wood += [box(f"nuki{i}", -e, e, y, y + 0.2, -0.065, 0.065, W2),
                 arm_end(f"nend{i}", "x", e, y, 0.13, 0.13, "x"),
                 box(f"wedge{i}", 0.19, 0.33, y + 0.16, y + 0.27, -0.095, 0.095, W3, mirror="x")]
    wood += [ring("collar", 3.42, 3.5, 0.235, 0.001, W3),
             masu("daito", 0, 3.6, 0, 0.66, 0.4, 0.17, 0.09, cross=True)]
    metal = [ring("band", 0.445, 0.6, 0.256, 0.21, MET),
             ring("lip_lo", 0.445, 0.475, 0.272, 0.22, MET), ring("lip_hi", 0.575, 0.61, 0.268, 0.22, MET)]
    for i, (x, z) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        metal.append({"name": f"nail{i}", "brush": "sphere", "at": [x * 0.254, 0.525, z * 0.254],
                      "size": [0.055, 0.055, 0.055], "color": MET})
    return {"layers": [layer("Stone", sharp(stone), 0.9), layer("Wood", sharp(wood), 0.75),
                       dict(layer("Metal", sharp(metal), 0.45), metallic=0.9)]}


def frog_leg_strut():
    def disc(n, x, y, r, c, d=0.3, **k):
        return rod(n, [x, y, -d / 2], [x, y, d / 2], r, c, **k)

    def groove(n, x, y, r, clip):
        return {"name": n, "mode": "sub", "mirror": "xz", "children": [
            rod("o", [x, y, 0.058], [x, y, 0.12], r + 0.009, CUT), rod("i", [x, y, 0], [x, y, 0.2], r - 0.009, CUT, mode="sub"),
            box("clip", *clip, 0, 0.2, CUT, mode="intersect")]}

    legs = [box("plate", -0.66, 0.66, 0.155, 0.505, -0.075, 0.075, W2),
            disc("scoop", 0.57, 0.63, 0.39, CUT, mode="sub", mirror="x"),
            box("outer", 0.55, 0.8, 0.29, 0.6, -0.2, 0.2, CUT, mode="sub", mirror="x"),
            disc("arch", 0, 0.14, 0.265, CUT, mode="sub"),
            disc("arch_side", 0.235, 0.15, 0.14, CUT, mode="sub", mirror="x"),
            disc("toe", 0.64, 0.232, 0.078, W2, 0.17, mirror="x"),
            disc("eye_o", 0.64, 0.232, 0.045, CUT, 0.3, mode="sub", mirror="x"),
            disc("eye_i", 0.64, 0.232, 0.024, W3, 0.17, mirror="x"),
            groove("g_in", 0, 0.14, 0.298, (0.05, 0.4, 0.17, 0.6)),
            groove("g_out", 0.57, 0.63, 0.425, (0.13, 0.55, 0.17, 0.5))]

    carve = [box("stem", -0.028, 0.028, 0.15, 0.43, -0.04, 0.04, W),
             disc("flower", 0, 0.285, 0.08, W3, 0.1),
             disc("flower_cut", 0, 0.285, 0.046, CUT, 0.3, mode="sub"),
             disc("heart", 0, 0.285, 0.03, W3, 0.12),
             box("spoke", -0.008, 0.008, 0.23, 0.34, -0.035, 0.035, W3)]
    for i in range(6):      # round petals
        a = math.radians(60 * i)
        carve.append(disc(f"petal{i}", round(0.074 * math.sin(a), 4), round(0.285 + 0.074 * math.cos(a), 4), 0.032, W2, 0.09))
    for k in (-1, 1):       # pierced leaf scrolls on the beam, and a bud above each
        carve += [{"name": f"scroll{k + 1}", "children": [disc("o", k * 0.155, 0.232, 0.088, W, 0.085),
                                                          disc("i", k * 0.175, 0.232, 0.042, CUT, 0.3, mode="sub")]},
                  disc(f"curl{k + 1}", k * 0.162, 0.232, 0.022, W3, 0.085),
                  disc(f"bud{k + 1}", k * 0.115, 0.34, 0.042, W, 0.075)]

    beam = [box("beam", -0.76, 0.76, 0, 0.16, -0.12, 0.12, W3, round=0.012),
            box("beam_line", -0.9, 0.9, 0.05, 0.068, 0.106, 0.16, CUT, mode="sub", mirror="z"),
            box("beam_end", 0.745, 0.8, 0.035, 0.125, -0.07, 0.07, CUT, mode="sub", mirror="x")]
    s = beam + [{"name": "legs", "children": legs}] + carve + [masu("masu", 0, 0.49, 0, 0.34, 0.19, 0.15, 0.055)]
    return {"layers": [layer("Wood", sharp(s), 0.75)]}


if __name__ == "__main__":
    t = sys.argv[1]
    out = ROOT / "japanese" / "architecture" / "columns" / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
