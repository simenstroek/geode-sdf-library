"""Hand-made c11 candidates for batch 9: arcade bay, vomitorium, caldarium apse."""
from render import ROOT
import json, math, subprocess
from PIL import Image
from hand_batch4 import R, cube, rod, ball, layer
from hand_batch5 import courses
from hand_batch6 import arch_ring, opening
from render import GEODE, render


def arcade():
    s, t, u, v = "#cdbf9f", "#d9ccae", "#e6dcc2", "#b9ab8c"
    w = [cube("wall", [0, 2.2, 0], [8, 4.4, 2.5], s, round=0.005), *courses(8, 4.4, 1.25, s, step=0.55, brick=1.2)]
    w += opening("arch", 0, -0.2, 0.95, 3.25, s)
    for side, z in (("f", 1.25), ("b", -1.25)):
        w += arch_ring("ring" + side, 0, 0.95, z, 3.25, 0.3, 0.14, 17, t, u)
    w += [cube("impost", [3.42, 0.95, 0], [0.5, 0.24, 2.72], u, mirror="x", round=0.1),
          cube("impost2", [3.42, 0.78, 0], [0.42, 0.12, 2.62], t, mirror="x", round=0.3)]
    for side, z in (("f", 1.3), ("b", -1.3)):
        k = lambda n: n + side
        w += [cube(k("ped"), [3.65, 0.45, z], [0.7, 0.9, 0.55], t, mirror="x", round=0.04),
              cube(k("ped_base"), [3.65, 0.1, z], [0.7, 0.2, 0.75], u, mirror="x", round=0.2),
              cube(k("ped_cap"), [3.65, 0.93, z], [0.7, 0.14, 0.72], u, mirror="x", round=0.3),
              cube(k("ped_panel"), [3.65, 0.48, z + math.copysign(0.3, z)], [0.4, 0.5, 0.1], t, mode="sub", mirror="x", round=0.1),
              rod(k("torus"), [3.65, 1.0, z], [3.65, 1.14, z], 0.3, u, mirror="x", round=0.7),
              rod(k("shaft"), [3.65, 1.12, z], [3.65, 4.1, z], 0.24, t, mirror="x", round=0.02),
              rod(k("neck"), [3.65, 3.98, z], [3.65, 4.05, z], 0.28, u, mirror="x", round=0.6),
              rod(k("echinus"), [3.65, 4.1, z], [3.65, 4.26, z], 0.32, u, mirror="x", round=0.6),
              cube(k("abacus"), [3.65, 4.33, z], [0.68, 0.14, 0.7], t, mirror="x", round=0.1),
              cube(k("roundel_cut"), [2.6, 3.7, z - math.copysign(0.05, z)], [0.01, 0.01, 0.01], s, mirror="x"),
              rod(k("roundel"), [2.75, 3.75, z - math.copysign(0.1, z)], [2.75, 3.75, z - math.copysign(0.0, z) + math.copysign(0.02, z)], 0.33, t, mirror="x", round=0.2),
              rod(k("roundel_dish"), [2.75, 3.75, z - math.copysign(0.05, z)], [2.75, 3.75, z + math.copysign(0.3, z)], 0.23, s, mode="sub", mirror="x"),
              ball(k("boss"), [2.75, 3.75, z - math.copysign(0.06, z)], [0.18, 0.18, 0.14], u, mirror="x")]
    w += [cube("architrave", [0, 4.5, 0], [8, 0.2, 2.9], t, round=0.05), cube("taenia", [0, 4.6, 0], [8, 0.06, 3.0], u, round=0.3),
          cube("frieze", [0, 4.71, 0], [8, 0.18, 2.82], s, round=0.01), cube("bed", [0, 4.82, 0], [8, 0.07, 3.04], u, round=0.3),
          cube("corona", [0, 4.95, 0], [8, 0.2, 3.3], t, round=0.15), cube("sima", [0, 5.08, 0], [8, 0.08, 3.18], u, round=0.4)]
    for i in range(20):
        w.append(cube(f"dentil{i}", [round(-3.8 + 0.4 * i, 2), 4.8, 1.5], [0.2, 0.14, 0.24], t, mirror="z", round=0.1))
    return {"layers": [layer("Stone", w, 0.8)]}


def vomitorium():
    co, co2, s, t, u = "#938d80", "#a7a092", "#b9ad95", "#cdc2aa", "#ddd4c0"
    cut = opening("pass", 0, -0.2, 2.25, 1.25, co)
    mass = [cube("front", [0, 2.2, 0.9], [5, 4.4, 1.2], co, round=0.005), cube("mid", [0, 2.45, -0.15], [5, 4.9, 0.9], co, round=0.005),
            cube("rear", [0, 2.7, -1.05], [5, 5.4, 0.9], co, round=0.005), *courses(5, 4.4, 1.5, co, step=0.55, brick=1.25), *cut]
    stone = []
    for i, (y, z, d) in enumerate(((4.4, 0.9, 1.3), (4.9, -0.15, 0.95), (5.4, -1.05, 0.95))):
        stone.append(cube(f"seat{i}", [0, y + 0.08, z + 0.04], [5, 0.16, d], t if i % 2 else u, round=0.45))
        stone.append(cube(f"seat_shadow{i}", [0, y - 0.04, z - 0.02], [5, 0.12, d - 0.1], s, round=0.05))
    ring = arch_ring("vous", 0, 2.25, 1.5, 1.25, 0.5, 0.3, 11, t, u)
    stone += ring
    for k in range(6):  # alternating long and short jamb stones
        w = 0.72 if k % 2 == 0 else 0.5
        stone.append(cube(f"jamb{k}", [round(1.25 + w / 2, 3), round(0.19 + 0.36 * k, 3), 1.5], [w, 0.345, 0.3], t if k % 2 else s, mirror="x", round=0.07))
    stone += [cube("impost", [1.55, 2.24, 1.55], [0.82, 0.2, 0.42], u, mirror="x", round=0.2),
              cube("cornice", [0, 4.16, 1.55], [5, 0.18, 0.36], u, round=0.2), cube("cornice_bed", [0, 4.01, 1.52], [5, 0.14, 0.24], t, round=0.3),
              cube("pier", [2.28, 1.9, 1.62], [0.44, 3.8, 0.34], s, mirror="x", round=0.04),
              cube("pier_base", [2.28, 0.2, 1.64], [0.56, 0.4, 0.46], u, mirror="x", round=0.1),
              cube("pier_cap", [2.28, 3.86, 1.64], [0.56, 0.2, 0.46], u, mirror="x", round=0.25),
              cube("pier_slot", [2.28, 2.0, 1.82], [0.18, 2.8, 0.12], s, mirror="x", mode="sub", round=0.4)]
    slope = math.degrees(math.atan(0.5 / 3.0))
    mass.append(cube("ramp", [0, 0.2, 0], [2.6, 0.2, 3.04], co2, rotate=[round(slope, 3), 0, 0], round=0.02))
    mass.append(cube("ramp_fill", [0, 0.05, -0.7], [2.6, 0.3, 1.6], co2, round=0.02))
    for i in range(5):
        mass.append(cube(f"tread{i}", [0, round(0.2 + 0.5 / 3 * (1.1 - 0.55 * i) * -1 + 0.11, 3), round(1.1 - 0.55 * i, 3)], [2.5, 0.05, 0.14], co, rotate=[round(slope, 3), 0, 0], round=0.3))
    return {"layers": [layer("Concrete", mass, 0.95), layer("Stone", stone, 0.8)]}


def caldarium():
    br, br2, br3, co, co2 = "#94482e", "#a9593b", "#7f3a25", "#aaa498", "#c4beb0"
    front = lambda c, n: cube(n, [0, 4, 6], [14, 14, 12], c, mode="sub", round=0)

    def band(n, y0, y1, r_out, r_in, c, **k):
        return {"name": n, "at": [0, 0, 0], **k, "children": [rod(n + "_o", [0, y0, 0], [0, y1, 0], r_out, c), rod(n + "_i", [0, y0 - 1, 0], [0, y1 + 1, 0], r_in, c, mode="sub"), front(c, n + "_f")]}

    wall = [rod("wall_o", [0, 0, 0], [0, 5, 0], 2.95, br, round=0.005), rod("wall_i", [0, -1, 0], [0, 6, 0], 2.5, br, mode="sub")]
    for k in range(1, 17):
        y = 0.3 * k
        wall.append(band(f"ji{k}", y - 0.012, y + 0.012, 2.53, 2.4, br, mode="sub"))
        wall.append(band(f"jo{k}", y - 0.012, y + 0.012, 3.0, 2.915, br, mode="sub"))
    wall.append(front(br, "half"))
    angles, r, base, spring = (132, 180, 228), 0.42, 2.4, 3.35
    for i, a in enumerate(angles):
        wall.append({"name": f"win{i}", "at": [0, 0, 0], "rotate": [0, a - 180, 0], "mode": "sub", "children": [
            cube(f"wb{i}", [0, (base + spring) / 2, -2.75], [2 * r, spring - base, 1.0], br3, round=0),
            rod(f"wa{i}", [0, spring, -3.25], [0, spring, -2.25], r, br3)]})
    brick = list(wall)
    for i, a in enumerate(angles):
        ring = arch_ring(f"fr{i}", 0, spring, -2.5, r, 0.24, 0.16, 7, br2, br2)
        ring_out = arch_ring(f"fo{i}", 0, spring, -2.92, r, 0.24, 0.16, 7, br2, br2)
        sill = [cube(f"sill{i}", [0, base - 0.08, -2.47], [2 * r + 0.56, 0.16, 0.3], br2, round=0.2), cube(f"sillo{i}", [0, base - 0.08, -2.95], [2 * r + 0.56, 0.16, 0.3], br2, round=0.2)]
        jamb = [cube(f"jamb{i}_{n}", [n * (r + 0.11), (base + spring) / 2, -2.5], [0.2, spring - base, 0.18], br2, round=0.1) for n in (-1, 1)]
        brick.append({"name": f"frame{i}", "at": [0, 0, 0], "rotate": [0, a - 180, 0], "children": ring + ring_out + sill + jamb})
    brick += [band("plinth", 0, 0.3, 3.15, 2.4, br3), band("floor_ledge", 0.95, 1.14, 3.05, 2.32, br2),
              band("cornice1", 4.62, 4.78, 3.06, 2.4, br3), band("cornice2", 4.78, 5.04, 3.2, 2.34, br2)]
    for a in (108, 156, 204, 252):
        p = lambda rr, y: [round(rr * math.sin(math.radians(a)), 4), y, round(rr * math.cos(math.radians(a)), 4)]
        brick.append(cube(f"butt{a}", p(3.0, 2.3), [0.5, 4.6, 0.34], br2, rotate=[0, a, 0], round=0.03))
        brick.append(cube(f"buttcap{a}", p(3.05, 4.5), [0.66, 0.2, 0.5], br3, rotate=[0, a, 0], round=0.25))
    pilae = []
    for ix, x in enumerate((-1.8, -1.08, -0.36, 0.36, 1.08, 1.8)):
        for iz, z in enumerate((-0.3, -1.02, -1.74)):
            if x * x + z * z < 2.35 ** 2:
                n = f"{ix}{iz}"
                pilae += [cube("pila" + n, [x, 0.55, z], [0.24, 0.8, 0.24], br2, round=0.05),
                          cube("pbase" + n, [x, 0.21, z], [0.36, 0.1, 0.36], br3, round=0.1), cube("pcap" + n, [x, 0.9, z], [0.4, 0.1, 0.4], br3, round=0.1)]
    brick += pilae + [band("hearth", 0, 0.18, 2.6, 0.0001, br3)]
    ribs = [cube(f"meridian{i}", [0, 1.4, 0], [5.8, 3.0, 0.18], co2, rotate=[0, 30 * i, 0], round=0) for i in range(6)]
    for i, lat in enumerate((0, 35, 62)):
        y = 2.5 * math.sin(math.radians(lat)) + (0.09 if i == 0 else 0)
        ribs.append(rod(f"lat{i}", [0, y - 0.08, 0], [0, y + 0.08, 0], 2.8, co2))
    ribs += [ball("rib_o", [0, 0, 0], 5.34, co2, mode="intersect"), ball("rib_i", [0, 0, 0], 5.0, co2, mode="sub")]
    shell = [ball("dome_o", [0, 0, 0], 5.9, co), ball("dome_i", [0, 0, 0], 5.32, co, mode="sub"), {"name": "lining", "at": [0, 0, 0], "children": ribs},
             cube("keep", [0, 2, -2], [8, 4, 4], co, mode="intersect", round=0)]
    conc = [{"name": "halfdome", "at": [0, 5, 0], "children": shell},
            {"name": "rim", "at": [0, 5, -0.12], "children": [rod("rim_o", [0, 0, -0.12], [0, 0, 0.12], 3.05, co2), rod("rim_i", [0, 0, -1], [0, 0, 1], 2.5, co2, mode="sub"), cube("rim_h", [0, 2, 0], [8, 4, 2], co2, mode="intersect", round=0)]},
            band("floor", 0.95, 1.12, 2.55, 0.0001, co), band("floor_skin", 1.12, 1.16, 2.45, 0.0001, co2)]
    for i, (rr, h) in enumerate(((3.12, 0.25), (3.0, 0.55))):
        conc.append(band(f"haunch{i}", 5.0, 5.0 + h, rr, 2.6, co2 if i == 0 else co))
    return {"layers": [layer("Brick", brick, 0.9), layer("Concrete", conc, 0.9)]}


TYPES = {"amphitheatre/arcade_bay": arcade, "amphitheatre/vomitorium": vomitorium, "baths/caldarium_apse": caldarium}

if __name__ == "__main__":
    tiles = []
    for t, f in TYPES.items():
        d = R / "architecture" / t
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
    g.save(str(ROOT / "_scratch/hand9.png"))
