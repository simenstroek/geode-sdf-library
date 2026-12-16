"""Hand-made c11 candidates for batch 7: wide stairs and basilica apse (Haiku designs faced the wrong way or were closed)."""
from render import ROOT
import json, math, subprocess
from PIL import Image
from hand_batch4 import R, cube, rod, ball, layer
from hand_batch6 import arch_ring
from render import GEODE, render


def steps():
    s, t, u = "#b9ae97", "#cdc3ad", "#dbd2be"
    w = [cube("landing", [0, 0.87, -1.9], [6, 1.74, 2.2], s, round=0.01),
         cube("landing_top", [0, 1.77, -1.9], [6, 0.06, 2.2], t, round=0.1)]
    for k in range(1, 11):  # step k is k risers high; its nose is at z = front
        front, top = 2.8 - 0.4 * (k - 1), 0.18 * k
        w.append(cube(f"body{k}", [0, round((top - 0.05) / 2, 3), round((front - 0.05 - 2.8) / 2, 3)], [6, round(top - 0.05, 3), round(front - 0.05 + 2.8, 3)], s, round=0.005))
        w.append(cube(f"tread{k}", [0, round(top - 0.035, 3), round(front - 0.21, 3)], [6, 0.07, 0.42], t if k % 2 else u, round=0.45))
    slope = math.degrees(math.atan(0.45))
    cheek = [cube("cheek_box", [3.3, 1.3, 0.1], [0.6, 2.6, 6.0], s),
             cube("cheek_slope", [3.3, round(2.3 - 5 * math.cos(math.radians(slope)), 4), round(-0.8 - 5 * math.sin(math.radians(slope)), 4)], [1, 10, 20], s, mode="intersect", rotate=[round(slope, 3), 0, 0], round=0)]
    for n, y in enumerate((0.45, 0.9, 1.35, 1.8)):
        cheek.append(cube(f"course{n}", [3.6, y, 0.1], [0.06, 0.03, 7], s, mode="sub", round=0))
    w.append({"name": "cheek", "at": [0, 0, 0], "mirror": "x", "children": cheek})
    w.append(cube("coping", [3.3, 1.32, 1.0], [0.74, 0.16, 4.0], u, rotate=[round(slope, 3), 0, 0], mirror="x", round=0.2))
    w += [cube("top_coping", [3.3, 2.3, -1.85], [0.74, 0.16, 2.15], u, mirror="x", round=0.2),
          cube("newel", [3.3, 0.42, 3.05], [0.8, 0.84, 0.6], s, mirror="x"),
          cube("newel_cap", [3.3, 0.9, 3.05], [0.9, 0.14, 0.72], u, mirror="x", round=0.25),
          cube("pedestal", [3.3, 2.62, -2.55], [0.7, 0.5, 0.7], t, mirror="x"),
          cube("pedestal_cap", [3.3, 2.93, -2.55], [0.86, 0.14, 0.86], u, mirror="x", round=0.25),
          cube("plinth", [3.33, 0.12, 0.1], [0.74, 0.24, 6.1], t, mirror="x", round=0.1)]
    return {"layers": [layer("Stone", w)]}


def apse():
    br, br2, br3, co, co2 = "#94482e", "#a9593b", "#843f28", "#b7b1a3", "#cfc9ba"
    front = lambda c, n: cube(n, [0, 7, 10], [24, 24, 20], c, mode="sub", round=0)  # keeps z < 0

    def band(n, y0, y1, r_out, r_in, c, **k):
        return {"name": n, "at": [0, 0, 0], **k, "children": [rod(n + "_o", [0, y0, 0], [0, y1, 0], r_out, c), rod(n + "_i", [0, y0 - 1, 0], [0, y1 + 1, 0], r_in, c, mode="sub"), front(c, n + "_f")]}

    wall = [rod("wall_o", [0, 0, 0], [0, 8, 0], 4.6, br, round=0.005), rod("wall_i", [0, -1, 0], [0, 9, 0], 4.0, br, mode="sub")]
    for k in range(1, 26):
        y = 0.3 * k
        wall.append(band(f"joint_in{k}", y - 0.015, y + 0.015, 4.04, 3.9, br, mode="sub"))
        wall.append(band(f"joint_out{k}", y - 0.015, y + 0.015, 4.7, 4.56, br, mode="sub"))
    wall.append(front(br, "half"))
    niches = [(180, 1.2, 1.3, 4.6, 0.4), (128, 0.6, 1.5, 3.4, 0.35), (232, 0.6, 1.5, 3.4, 0.35)]
    for i, (a, r, base, spring, deep) in enumerate(niches):
        wall.append({"name": f"niche{i}", "at": [0, 0, 0], "rotate": [0, a - 180, 0], "mode": "sub", "children": [
            cube(f"nb{i}", [0, (base + spring) / 2, -4.0], [2 * r, spring - base, 2 * deep], br3, round=0),
            rod(f"na{i}", [0, spring, -4.0 - deep], [0, spring, -4.0 + deep], r, br3)]})
    brick = list(wall)
    for i, (a, r, base, spring, deep) in enumerate(niches):
        ring = arch_ring(f"frame{i}", 0, spring, -3.96, r, 0.32, 0.3, 9, co2, co2)
        sill = cube(f"sill{i}", [0, base - 0.1, -3.9], [2 * r + 0.7, 0.2, 0.45], co2, round=0.15)
        jamb = [cube(f"jamb{i}_{s}", [s * (r + 0.16), (base + spring) / 2, -3.92], [0.3, spring - base, 0.4], br2, round=0.08) for s in (-1, 1)]
        impost = [cube(f"imp{i}_{s}", [s * (r + 0.16), spring, -3.9], [0.46, 0.18, 0.46], co2, round=0.15) for s in (-1, 1)]
        brick.append({"name": f"aedicule{i}", "at": [0, 0, 0], "rotate": [0, a - 180, 0], "children": ring + [sill] + jamb + impost})
    brick += [band("plinth", 0, 0.45, 4.82, 3.82, br2), band("torus", 0.45, 0.6, 4.72, 3.9, br3),
              band("mid", 6.1, 6.28, 4.68, 3.9, br2), band("cornice1", 7.55, 7.72, 4.72, 3.86, br3), band("cornice2", 7.72, 8.02, 4.92, 3.72, br2)]
    for a in (98, 154, 206, 262):
        p = lambda rr, y: [round(rr * math.sin(math.radians(a)), 4), y, round(rr * math.cos(math.radians(a)), 4)]
        brick.append(cube(f"pil{a}", p(4.0, 4.0), [0.55, 7.2, 0.3], br2, rotate=[0, a, 0], round=0.05))
        brick.append(cube(f"cap{a}", p(3.97, 7.45), [0.75, 0.3, 0.42], co2, rotate=[0, a, 0], round=0.12))
        brick.append(cube(f"butt{a}", p(4.65, 3.8), [0.7, 7.6, 0.35], br2, rotate=[0, a, 0], round=0.03))

    ribs = [cube(f"meridian{i}", [0, 2.2, 0], [9.2, 4.6, 0.26], co2, rotate=[0, 22.5 * i, 0], round=0) for i in range(8)]
    for i, lat in enumerate((0, 24, 45, 62)):
        y = 4.0 * math.sin(math.radians(lat)) + (0.13 if i == 0 else 0)
        ribs.append(rod(f"lat{i}", [0, y - 0.11, 0], [0, y + 0.11, 0], 4.5, co2))
    ribs += [ball("rib_o", [0, 0, 0], 8.52, co2, mode="intersect"), ball("rib_i", [0, 0, 0], 8.0, co2, mode="sub")]
    shell = [ball("dome_o", [0, 0, 0], 9.2, co), ball("dome_i", [0, 0, 0], 8.5, co, mode="sub"),
             {"name": "lining", "at": [0, 0, 0], "children": ribs},
             cube("keep", [0, 3, -3], [12, 6, 6], co, mode="intersect", round=0)]
    conc = [{"name": "halfdome", "at": [0, 8, 0], "children": shell},
            {"name": "rim", "at": [0, 8, -0.18], "children": [rod("rim_o", [0, 0, -0.18], [0, 0, 0.18], 4.75, co2), rod("rim_i", [0, 0, -1], [0, 0, 1], 4.0, co2, mode="sub"), cube("rim_h", [0, 3, 0], [12, 6, 2], co2, mode="intersect", round=0)]}]
    return {"layers": [layer("Brick", brick, 0.9), layer("Concrete", conc, 0.9)]}


TYPES = {"steps_wide": steps, "basilica_apse": apse}

if __name__ == "__main__":
    tiles = []
    for t, f in TYPES.items():
        d = R / "architecture/temple" / t
        spec, sdf = d / "candidates" / "c11.json", d / "build" / "c11.sdf"
        json.dump(f(), open(spec, "w"), indent=1)
        b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        print(t, b.returncode, (b.stderr or "")[:300], (v.stdout + v.stderr)[-400:])
        if b.returncode == 0:
            render(sdf, d / "img")
            tiles.append(d / "img" / "c11_color.png")
    ims = [Image.open(p) for p in tiles]
    g = Image.new("RGB", (ims[0].width // 2, len(ims) * ims[0].height // 2))
    for i, im in enumerate(ims):
        g.paste(im.resize((im.width // 2, im.height // 2)), (0, i * im.height // 2))
    g.save(str(ROOT / "_scratch/hand7.png"))
