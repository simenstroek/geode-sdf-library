"""Hand-made c11 candidates for batch 8: plunge pool and seating wedge, designed against _brief/JUDGING.md."""
from render import ROOT
import json, math, subprocess
from PIL import Image
from hand_batch4 import R, cube, rod, ball, layer
from render import GEODE, render


def pool():
    s, t, u, m, n = "#b4a993", "#cabfa8", "#dbd2be", "#e2ded4", "#cfcabd"
    hole = lambda name, c: cube(name, [0, 1.3, 0], [4.0, 2.0, 3.0], c, mode="sub", round=0.01)  # floor at y 0.3
    w = [cube("body", [0, 0.85, 0], [4.8, 1.7, 3.8], s, round=0.01),
         cube("plinth", [0, 0.14, 0], [5.3, 0.28, 4.3], t, round=0.08), cube("plinth2", [0, 0.34, 0], [5.06, 0.16, 4.06], u, round=0.45),
         cube("neck", [0, 1.52, 0], [4.94, 0.1, 3.94], u, round=0.4), cube("coping", [0, 1.72, 0], [5.2, 0.2, 4.2], t, round=0.35)]
    for side in ("front", "back"):
        z = 1.9 if side == "front" else -1.9
        for i, x in enumerate((-1.25, 0, 1.25)):
            w.append(cube(f"{side}_panel{i}", [x, 0.95, z], [1.0, 0.82, 0.14], s, mode="sub", round=0.05))
            w.append(cube(f"{side}_field{i}", [x, 0.95, z - math.copysign(0.07, z)], [0.76, 0.58, 0.07], t, round=0.15))
    w.append(cube("end_panel", [2.4, 0.95, 0], [0.14, 0.82, 2.6], s, mode="sub", round=0.05))
    w.append(cube("end_field", [2.33, 0.95, 0], [0.07, 0.58, 2.3], t, round=0.15))
    w.append(hole("basin_cut", s))
    for x in (-2.45, 2.45):
        for z in (-1.95, 1.95):
            k = f"{int(x > 0)}{int(z > 0)}"
            w += [cube("pier" + k, [x, 0.92, z], [0.55, 1.6, 0.55], t, round=0.04),
                  cube("pier_base" + k, [x, 0.2, z], [0.72, 0.4, 0.72], u, round=0.1),
                  cube("pier_cap" + k, [x, 1.83, z], [0.72, 0.18, 0.72], u, round=0.3),
                  cube("pier_top" + k, [x, 1.99, z], [0.5, 0.18, 0.5], t, round=0.5),
                  cube("pier_slot" + k, [x, 0.95, z + math.copysign(0.29, z)], [0.2, 0.9, 0.1], s, mode="sub", round=0.4)]
    for i, (h, x) in enumerate(((0.55, -3.0), (1.1, -2.68))):  # outside steps up to the rim
        w.append(cube(f"entry{i}", [x, h / 2, 0], [0.34 if i == 0 else 0.5, h, 1.5], t, round=0.06))
    lining = [cube("shell", [0, 0.99, 0], [4.04, 1.42, 3.04], m, round=0.01),
              cube("shell_cut", [0, 1.35, 0], [3.86, 1.98, 2.86], m, mode="sub", round=0.03),
              cube("lip", [0, 1.83, 0], [4.24, 0.07, 3.24], m, round=0.4), cube("lip_cut", [0, 1.83, 0], [3.86, 0.4, 2.86], m, mode="sub", round=0.02)]
    for i in range(4):  # steps down from the -x end
        h = 1.2 - 0.3 * i
        lining.append(cube(f"step{i}", [-1.77 + 0.33 * i, 0.3 + h / 2, 0], [0.36, h, 2.9], m if i % 2 else n, round=0.08))
    lining += [cube("seat", [0.55, 0.55, -1.2], [2.8, 0.5, 0.5], n, round=0.1),
               cube("seat_lip", [0.55, 0.82, -1.18], [2.86, 0.07, 0.56], m, round=0.45),
               rod("drain", [1.6, 0.27, 0.6], [1.6, 0.34, 0.6], 0.2, n), rod("drain_hole", [1.6, 0.31, 0.6], [1.6, 0.5, 0.6], 0.1, n, mode="sub")]
    return {"layers": [layer("Stone", w, 0.85), layer("Marble", lining, 0.3)]}


def wedge():
    s, t, u, co, co2 = "#b9ad95", "#cdc2aa", "#ddd4c0", "#8f897c", "#a29b8d"
    yaw, pitch = -math.degrees(math.atan(0.1)), math.degrees(math.atan(0.5))
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def trim(name, col, out=0.0):  # cuts both sides back to the radial line x = 2.4 - 0.1 z
        return cube(name, [round(2.4 + out + 5 * c, 4), 2, round(-5 * sn, 4)], [10, 16, 22], col, mode="sub", mirror="x", rotate=[0, round(yaw, 4), 0], round=0)

    seats, core = [], []
    for k in range(1, 11):
        front, top = 4.0 - 0.8 * (k - 1), 0.4 * k + 0.2
        seats.append(cube(f"seat{k}", [0, round(top - 0.09, 3), round(front - 0.45, 3)], [7, 0.18, 0.92], t if k % 2 else u, round=0.45))
        seats.append(cube(f"riser{k}", [0, round(top - 0.29, 3), round(front - 0.51, 3)], [7, 0.24, 0.78], s, round=0.02))
        core.append(cube(f"core{k}", [0, round((top - 0.38) / 2, 3), round(front - 0.45, 3)], [7, round(max(top - 0.38, 0.05), 3), 0.82], co, round=0))
    seats.append(trim("seat_trim", s))
    for k in range(1, 10):  # half steps make the central stair
        front, top = 4.0 - 0.8 * (k - 1), 0.4 * k + 0.2
        seats.append(cube(f"aisle{k}", [0, round(top + 0.1, 3), round(front - 0.6, 3)], [1.2, 0.2, 0.5], u, round=0.25))
    seats.append(cube("kerb", [0, 0.15, 4.15], [4.1, 0.3, 0.4], s, round=0.2))
    for i, z in enumerate((2.4, -0.4, -2.95)):  # relieving arches through the substructure sides
        r, spring = (0.28, 0.5, 0.75)[i], (0.25, 0.8, 1.5)[i]
        core += [cube(f"bay{i}", [0, spring / 2, z], [8, spring, 2 * r], co, mode="sub", round=0),
                 rod(f"bay_arch{i}", [-4, spring, z], [4, spring, z], r, co, mode="sub")]
    core += [cube("passage", [0, 0.75, -4.0], [1.6, 1.5, 3.0], co, mode="sub", round=0), rod("passage_arch", [0, 1.5, -5.5], [0, 1.5, -2.5], 0.8, co, mode="sub"),
             trim("core_trim", co, -0.12), cube("footing", [0, 0.08, -0.4], [4.3, 0.16, 8.0], co2, round=0.1)]
    slope = lambda y0: [round(y0 - 5 * math.cos(math.radians(pitch)), 4), round(-5 * math.sin(math.radians(pitch)), 4)]
    y, z = slope(3.05)
    wall = [cube("wall", [-0.2, 2.6, 0], [0.4, 5.2, 8.1], s),
            cube("wall_top", [-0.2, y, z], [1, 10, 24], s, mode="intersect", rotate=[round(pitch, 3), 0, 0], round=0),
            cube("wall_under", slope(1.6) and [-0.2, slope(1.6)[0], slope(1.6)[1]], [1, 10, 24], s, mode="sub", rotate=[round(pitch, 3), 0, 0], round=0),
            cube("wall_groove", [0.02, 2.55, 0], [0.1, 0.1, 14], s, mode="sub", rotate=[round(pitch, 3), 0, 0], round=0)]
    cap = [cube("coping", [-0.2, 3.07, 0], [0.54, 0.18, 9.0], u, rotate=[round(pitch, 3), 0, 0], round=0.35),
           cube("cap_keep", [-0.2, 3, 0], [2, 8, 8.1], u, mode="intersect", round=0),
           cube("foot_block", [-0.2, 0.62, 4.1], [0.62, 1.24, 0.55], s, round=0.06), cube("foot_cap", [-0.2, 1.3, 4.1], [0.74, 0.16, 0.68], u, round=0.35),
           cube("head_block", [-0.2, 2.6, -4.08], [0.62, 5.2, 0.55], s, round=0.04), cube("head_cap", [-0.2, 5.27, -4.08], [0.76, 0.18, 0.7], u, round=0.35)]
    place = {"at": [2.4, 0, 0], "rotate": [0, round(yaw, 4), 0], "mirror": "x"}
    seats += [{"name": "side_wall", **place, "children": wall}, {"name": "side_cap", **place, "children": cap}]
    return {"layers": [layer("Stone", seats, 0.85), layer("Concrete", core, 0.95)]}


TYPES = {"baths/plunge_pool": pool, "amphitheatre/seating_wedge": wedge}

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
    g.save(str(ROOT / "_scratch/hand8.png"))
