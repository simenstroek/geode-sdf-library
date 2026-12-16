"""Hand-made c11 candidates for batch 6: city gate, bridge arch, oculus dome (Haiku designs too plain)."""
from render import ROOT
import json, math, subprocess, sys
from PIL import Image
from hand_batch4 import R, cube, rod, ball, layer
from hand_batch5 import courses
from render import GEODE, render


def arch_ring(n, x, spring, z, r_in, width, depth, stones, c, key_c):
    """Voussoir ring in the x-y plane with radial joints, plus a larger keystone."""
    ring = [rod(n + "_o", [0, 0, -depth / 2], [0, 0, depth / 2], r_in + width, c),
            rod(n + "_i", [0, 0, -depth], [0, 0, depth], r_in, c, mode="sub")]
    step = 180 / stones
    for i in range(stones + 1):
        a = i * step
        m = r_in + width / 2
        ring.append(cube(f"{n}_j{i}", [round(m * math.cos(math.radians(a)), 4), round(m * math.sin(math.radians(a)), 4), 0], [width + 0.1, 0.035, depth + 0.2], c, mode="sub", rotate=[0, 0, round(a, 2)], round=0))
    ring.append(cube(n + "_half", [0, 2 * r_in + width, 0], [4 * (r_in + width), 4 * r_in + 2 * width, depth + 0.4], c, mode="intersect", round=0))
    return [{"name": n, "at": [x, spring, z], "children": ring},
            cube(n + "_key", [x, spring + r_in + width * 0.6, z], [width * 0.75, width * 1.35, depth + 0.06], key_c, round=0.06)]


def opening(n, x, base, spring, r, c, depth=8):
    return [cube(n + "_r", [x, (base + spring) / 2, 0], [2 * r, spring - base, depth], c, mode="sub", round=0),
            rod(n + "_a", [x, spring, -depth / 2], [x, spring, depth / 2], r, c, mode="sub")]


def gate():
    s, t, u = "#bfb29a", "#d2c7b0", "#dcd2bc"
    w = [cube("block", [0, 4.5, 0], [9, 9, 3], s, round=0.005), *courses(9, 9, 1.5, s, step=0.6, brick=1.3)]
    w += opening("pass", 0, -0.2, 4, 2, s)
    w += opening("upper", 0, 6.85, 7.7, 0.55, s) + opening("upper_l", -2.3, 6.85, 7.7, 0.55, s) + opening("upper_r", 2.3, 6.85, 7.7, 0.55, s)
    for side, z in (("f", 1.5), ("b", -1.5)):
        w += arch_ring("main" + side, 0, 4, z, 2.0, 0.6, 0.16, 11, t, u)
        for x in (-2.3, 0, 2.3):
            w += arch_ring(f"win{side}{int(x * 10)}", x, 7.7, z, 0.55, 0.24, 0.14, 7, t, u)
    for x in (3.55, 4.35):
        for side, z in (("f", 1.55), ("b", -1.55)):
            k = f"{side}{int(x * 100)}"
            w.append(cube("pil" + k, [x, 3.15, z], [0.42, 5.7, 0.2], t, mirror="x", round=0.05))
            w.append(cube("cap" + k, [x, 6.1, z], [0.58, 0.24, 0.3], u, mirror="x", round=0.1))
            w.append(cube("upil" + k, [x, 7.55, z], [0.32, 2.1, 0.16], t, mirror="x", round=0.05))
    w += [cube("plinth", [3.25, 0.3, 0], [2.6, 0.6, 3.5], t, mirror="x", round=0.03),
          cube("impost", [2.3, 4.0, 0], [0.7, 0.28, 3.3], u, mirror="x", round=0.08),
          cube("string", [0, 6.45, 0], [9.3, 0.3, 3.3], u, round=0.08),
          cube("sill", [0, 6.8, 0], [8.6, 0.14, 3.15], t, round=0.1),
          cube("frieze", [0, 8.82, 0], [9.2, 0.36, 3.2], t, round=0.04),
          cube("cornice", [0, 9.13, 0], [9.7, 0.28, 3.7], u, round=0.1),
          cube("corona", [0, 9.36, 0], [9.5, 0.2, 3.5], t, round=0.05),
          cube("parapet", [0, 9.75, 0], [9, 0.6, 3], s, round=0.01), cube("coping", [0, 10.11, 0], [9.2, 0.14, 3.2], u, round=0.1)]
    for i in range(23):
        w.append(cube(f"dentil{i}", [round(-4.4 + 0.4 * i, 2), 8.95, 1.72], [0.18, 0.16, 0.24], t, mirror="z", round=0.1))
    return {"layers": [layer("Stone", w)]}


def bridge():
    s, t, u, g = "#b7ab93", "#cabfa8", "#d8cfba", "#8d8577"
    w = [cube("body", [0, 3.4, 0], [9, 6.8, 4], s, round=0.005), *courses(9, 6.8, 2.0, s, step=0.45, brick=1.0)]
    w += opening("span", 0, -0.2, 3.5, 2.5, s)
    for side, z in (("f", 2.0), ("b", -2.0)):
        w += arch_ring("vous" + side, 0, 3.5, z, 2.5, 0.65, 0.2, 15, t, u)
    for x in (-3.5, 3.5):
        k = "l" if x < 0 else "r"
        w.append(cube("cutwater" + k, [x, 1.75, 2.0], [1.55, 3.5, 1.55], t, rotate=[0, 45, 0], round=0.02))
        for i, size in enumerate((1.3, 1.0, 0.7, 0.4)):
            w.append(cube(f"cwcap{k}{i}", [x, 3.57 + 0.16 * i, 2.0], [size, 0.18, size], u if i % 2 == 0 else t, rotate=[0, 45, 0], round=0.05))
        w.append(cube("footing" + k, [x, 0.2, -0.05], [2.3, 0.4, 4.3], t, round=0.03))
        w += opening("relief" + k, x, 4.55, 5.2, 0.45, s)
        for side, z in (("f", 2.0), ("b", -2.0)):
            w += arch_ring(f"rel{k}{side}", x, 5.2, z, 0.45, 0.22, 0.12, 7, t, u)
    w += [cube("impost", [2.75, 3.45, 0], [0.55, 0.24, 4.3], u, mirror="x", round=0.08),
          cube("string", [0, 6.88, 0], [9, 0.24, 4.5], u, round=0.08),
          cube("parapet", [0, 7.4, 1.88], [9, 0.8, 0.34], s, mirror="z", round=0.03),
          cube("coping", [0, 7.85, 1.88], [9, 0.14, 0.48], u, mirror="z", round=0.15)]
    for i in range(6):
        w.append(cube(f"post{i}", [round(-4.3 + 1.72 * i, 2), 7.45, 1.88], [0.36, 0.95, 0.46], t, mirror="z", round=0.06))
    road = []
    for i in range(12):
        x = round(-4.125 + 0.75 * i, 3)
        for j, (z, d) in enumerate(((-1.14, 1.1), (0, 1.1), (1.14, 1.1)) if i % 2 else ((-1.35, 0.68), (-0.45, 1.04), (0.6, 0.98), (1.45, 0.48))):
            road.append(cube(f"slab{i}_{j}", [x, 7.03, z], [0.72, 0.12, d], g if (i + j) % 3 else "#847c6f", round=0.12))
    road.append(cube("bed", [0, 6.96, 0], [9, 0.08, 3.5], "#6f685c", round=0))
    return {"layers": [layer("Stone", w), layer("Ground", road, 0.95)]}


def dome():
    co, co2, br, br2 = "#a8a296", "#bcb6a9", "#94482e", "#a5583a"

    def lining(n, r_in, r_out, rib, c):
        ribs = [cube(f"{n}_m{i}", [0, r_out / 2, 0], [2 * r_out + 0.2, r_out + 0.2, rib], c, rotate=[0, 22.5 * i, 0], round=0) for i in range(8)]
        for i, lat in enumerate((0, 21, 40, 56)):
            y = r_in * math.sin(math.radians(lat)) + (rib / 2 if i == 0 else 0)
            ribs.append(rod(f"{n}_b{i}", [0, y - rib / 2, 0], [0, y + rib / 2, 0], r_out + 0.2, c))
        ribs.append(rod(f"{n}_top", [0, r_in * math.sin(math.radians(67)), 0], [0, r_out + 0.3, 0], r_out, c))
        ribs.append(ball(f"{n}_out", [0, 0, 0], 2 * r_out, c, mode="intersect"))
        ribs.append(ball(f"{n}_in", [0, 0, 0], 2 * r_in, c, mode="sub"))
        return {"name": n, "at": [0, 0, 0], "children": ribs}

    shell = [ball("outer", [0, 0, 0], 10, co), ball("hollow", [0, 0, 0], 8.56, co, mode="sub"),
             lining("rib_deep", 4.0, 4.3, 0.3, co2), lining("rib_step", 4.14, 4.3, 0.52, co),
             cube("upper", [0, 3, 0], [12, 6, 12], co, mode="intersect", round=0)]
    conc = [{"name": "dome", "at": [0, 3, 0], "children": shell}]
    for i, (r, h) in enumerate(((5.28, 0.45), (5.14, 0.95), (4.98, 1.45))):  # step rings around the haunch
        conc.append({"name": f"step{i}", "at": [0, 3, 0], "children": [
            rod(f"sr{i}", [0, 0, 0], [0, h, 0], r, co2 if i % 2 == 0 else co, round=0.02), rod(f"sh{i}", [0, -0.5, 0], [0, h + 0.5, 0], 4.3, co, mode="sub")]})
    conc.append(rod("eye_rim", [0, 7.82, 0], [0, 8.06, 0], 0.9, co2, round=0.3))
    conc.append(rod("eye", [0, 5.5, 0], [0, 9, 0], 0.6, co, mode="sub"))
    drum = [rod("drum", [0, 0, 0], [0, 3, 0], 4.95, br, round=0.01)]
    for k in range(1, 12):
        drum.append({"name": f"course{k}", "at": [0, round(0.25 * k, 3), 0], "mode": "sub", "children": [
            rod(f"co{k}", [0, -0.015, 0], [0, 0.015, 0], 5.2, br), rod(f"ci{k}", [0, -0.1, 0], [0, 0.1, 0], 4.91, br, mode="sub")]})
    drum += [rod("base", [0, 0, 0], [0, 0.35, 0], 5.12, br2, round=0.05), rod("mid", [0, 1.95, 0], [0, 2.13, 0], 5.07, br2, round=0.3),
             rod("cornice", [0, 2.78, 0], [0, 3.02, 0], 5.2, br2, round=0.3), rod("hollow", [0, -1, 0], [0, 4, 0], 4.0, br, mode="sub")]
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        p = lambda r, y: [round(r * math.sin(a), 4), y, round(r * math.cos(a), 4)]
        drum.append(cube(f"pil{i}", p(4.96, 1.15), [0.55, 1.6, 0.24], br2, rotate=[0, 22.5 + 45 * i, 0], round=0.05))
    for i in (0, 2, 4, 6):
        a = 45 * i
        drum.append(cube(f"niche{i}", [round(5 * math.sin(math.radians(a)), 4), 1.1, round(5 * math.cos(math.radians(a)), 4)], [1.3, 1.5, 0.9], "#7d3b25", rotate=[0, a, 0], mode="sub", round=0.02))
    return {"layers": [layer("Concrete", conc, 0.95), layer("Brick", drum, 0.9)]}


TYPES = {"arch_gate": gate, "arch_bridge": bridge, "dome_oculus": dome}

if __name__ == "__main__":
    tiles = []
    for t, f in TYPES.items():
        if len(sys.argv) > 1 and t not in sys.argv[1:]:
            continue
        d = R / "architecture/arches" / t
        spec, sdf = d / "candidates" / "c11.json", d / "build" / "c11.sdf"
        json.dump(f(), open(spec, "w"), indent=1)
        b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        print(t, b.returncode, (b.stderr or "")[:300], (v.stdout + v.stderr)[-400:])
        if b.returncode == 0:
            render(sdf, d / "img")
            tiles.append(d / "img" / "c11_color.png")
    if tiles:
        ims = [Image.open(p) for p in tiles]
        g = Image.new("RGB", (ims[0].width // 2, len(ims) * ims[0].height // 2))
        for i, im in enumerate(ims):
            g.paste(im.resize((im.width // 2, im.height // 2)), (0, i * im.height // 2))
        g.save(str(ROOT / "_scratch/hand6.png"))
