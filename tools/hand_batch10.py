"""Hand-made c11 candidates for batch 10: engaged half-column and square pier."""
import json, math, subprocess, sys
from hand_batch4 import R, cube, rod, ball, layer
from render import GEODE, render


def run(types):
    for t, f in types.items():
        d = R / t
        spec, sdf = d / "candidates" / "c11.json", d / "build" / "c11.sdf"
        sdf.parent.mkdir(exist_ok=True)
        json.dump(f(), open(spec, "w"), indent=1)
        b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        print(t, b.returncode, (b.stderr or "")[:300], (v.stdout + v.stderr)[-400:])
        if b.returncode == 0:
            render(sdf, d / "img")


def pilaster():
    s, t, u, m, n = "#b4a993", "#c8bda6", "#d8cfbb", "#e0dcd0", "#d2ccbd"
    z = 0.0  # column axis sits on the wall face
    w = [cube("wall", [0, 2.5, -0.25], [1.2, 5.0, 0.5], s, round=0.005)]
    for k in range(1, 10):
        w.append(cube(f"bed{k}", [0, 0.5 * k, 0], [1.4, 0.025, 0.05], s, mode="sub", round=0))
        for x in ((-0.45, 0.45) if k % 2 else (-0.52, 0.52)):
            w.append(cube(f"head{k}_{int(x * 100)}", [x, 0.5 * k - 0.25, 0], [0.025, 0.5, 0.05], s, mode="sub", round=0))
    w += [cube("plinth", [0, 0.14, -0.22], [1.3, 0.28, 0.64], t, round=0.06),
          cube("cornice_bed", [0, 4.72, -0.23], [1.26, 0.1, 0.58], t, round=0.3),
          cube("cornice", [0, 4.87, -0.2], [1.36, 0.2, 0.68], u, round=0.15)]
    col = [{"name": "shaft", "brush": "lathe", "at": [0, 2.42, z], "color": m, "profile": [[0.35, -1.87], [0.34, -0.6], [0.32, 0.6], [0.3, 1.87]]}]
    for i, a in enumerate(range(-90, 91, 20)):
        d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        col.append(rod(f"flute{i}", [round(0.375 * d[0], 4), 0.75, round(0.375 * d[1], 4)], [round(0.325 * d[0], 4), 4.1, round(0.325 * d[1], 4)], 0.05, n, mode="sub", round=1))
    col += [cube("base_block", [0, 0.34, 0.06], [0.88, 0.14, 0.72], t, round=0.05),
            rod("torus_low", [0, 0.39, z], [0, 0.5, z], 0.43, m, round=0.75), rod("scotia", [0, 0.48, z], [0, 0.54, z], 0.37, n, round=0.1),
            rod("torus_up", [0, 0.53, z], [0, 0.61, z], 0.4, m, round=0.75),
            rod("necking", [0, 4.22, z], [0, 4.28, z], 0.34, m, round=0.7), rod("neck", [0, 4.25, z], [0, 4.42, z], 0.305, n, round=0.02),
            rod("annulet", [0, 4.38, z], [0, 4.43, z], 0.345, m, round=0.3),
            {"name": "echinus", "brush": "lathe", "at": [0, 4.49, z], "color": m, "profile": [[0.32, -0.07], [0.4, -0.02], [0.43, 0.03], [0.42, 0.07]]},
            cube("abacus", [0, 4.62, 0.02], [0.92, 0.12, 0.88], u, round=0.08)]
    col.append(cube("behind", [0, 2.5, -1.0], [3, 6, 2.0], m, mode="sub", round=0))
    return {"layers": [layer("Stone", w, 0.85), layer("Marble", col, 0.4)]}


def pier():
    s, t, u, v = "#b7ab93", "#c9bea6", "#d9cfba", "#a89c85"
    w = [cube("core", [0, 2.0, 0], [1.08, 3.6, 1.08], v, round=0.005)]
    for k in range(7):  # ashlar courses, proud of the core, long and short alternating at the corners
        y = 0.62 + 0.42 * k
        long_x = k % 2 == 0
        for sx in (-1, 1):
            for sz in (-1, 1):
                size = [0.76, 0.4, 0.42] if long_x else [0.42, 0.4, 0.76]
                w.append(cube(f"q{k}_{sx}{sz}", [round(sx * (0.6 - size[0] / 2), 3), y, round(sz * (0.6 - size[2] / 2), 3)], size, t if (k + (sx > 0)) % 2 else s, round=0.06))
    w += [cube("plinth", [0, 0.11, 0], [1.56, 0.22, 1.56], s, round=0.06), cube("torus", [0, 0.28, 0], [1.46, 0.14, 1.46], u, round=0.5),
          cube("fillet", [0, 0.38, 0], [1.3, 0.07, 1.3], t, round=0.15),
          cube("neck", [0, 3.48, 0], [1.3, 0.09, 1.3], u, round=0.45),
          cube("impost_bed", [0, 3.66, 0], [1.34, 0.14, 1.34], t, round=0.3),
          cube("impost", [0, 3.84, 0], [1.56, 0.24, 1.56], s, round=0.08),
          cube("cap", [0, 3.99, 0], [1.66, 0.1, 1.66], u, round=0.3)]
    for name, at, size in (("px", [0.78, 3.84, 0], [0.08, 0.12, 1.2]), ("nx", [-0.78, 3.84, 0], [0.08, 0.12, 1.2]), ("pz", [0, 3.84, 0.78], [1.2, 0.12, 0.08]), ("nz", [0, 3.84, -0.78], [1.2, 0.12, 0.08])):
        w.append(cube("panel_" + name, at, size, v, mode="sub", round=0.2))
    return {"layers": [layer("Stone", w, 0.85)]}


if __name__ == "__main__":
    run({"architecture/orders/pilaster": pilaster, "architecture/orders/column_pier": pier})
