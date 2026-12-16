"""Hand-made candidates for the three batch 4 types whose Haiku designs were too weak."""
from render import ROOT
import json, math, pathlib, subprocess
from render import GEODE, render

R = ROOT / "roman"


def cube(n, at, size, c, **k):
    return {"name": n, "brush": "cube", "at": at, "size": size, "color": c, "round": k.pop("round", 0.03), **k}


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": a, "to": b, "radius": r, "color": c, **k}


def ball(n, at, d, c, **k):
    return {"name": n, "brush": "sphere", "at": at, "size": d, "color": c, **k}


def layer(n, shapes, rough=0.8):
    return {"name": n, "roughness": rough, "shapes": shapes}


def table():
    c, d = "#d8d3c6", "#cbc5b6"
    s = [rod("top", [0, 0.745, 0], [0, 0.8, 0], 0.47, c, round=0.15), rod("rim", [0, 0.762, 0], [0, 0.787, 0], 0.485, d, round=0.05),
         rod("apron", [0, 0.705, 0], [0, 0.745, 0], 0.33, d, round=0.3)]
    for i in range(3):
        a = math.radians(90 + 120 * i)
        p = lambda r, y: [round(r * math.cos(a), 4), y, round(r * math.sin(a), 4)]
        leg = [(0.25, 0.72, 0.05), (0.31, 0.62, 0.052), (0.27, 0.48, 0.036), (0.21, 0.32, 0.03), (0.22, 0.16, 0.03), (0.29, 0.05, 0.036)]
        s.append({"name": f"leg{i}", "points": [p(r, y) + [t] for r, y, t in leg], "curvature": 1, "spline_behavior": "smooth", "color": c})
        s.append(ball(f"knee{i}", p(0.315, 0.63), [0.12, 0.14, 0.12], c, blend=0.03))
        s.append(ball(f"paw{i}", p(0.31, 0.032), [0.11, 0.064, 0.11], c))
        for k in (-1, 1):
            b = a + k * 0.11
            s.append(ball(f"toe{i}{k + 1}", [round(0.355 * math.cos(b), 4), 0.022, round(0.355 * math.sin(b), 4)], 0.038, c))
        s.append(rod(f"brace{i}", [0, 0.36, 0], p(0.22, 0.36), 0.018, d, round=0.5))
    s += [ball("boss", [0, 0.36, 0], [0.11, 0.08, 0.11], d), ball("knob", [0, 0.41, 0], 0.045, d)]
    return {"layers": [layer("Marble", s, 0.5)]}


def battlement():
    c, d, e = "#c4b9a3", "#b0a590", "#d8cfbb"
    s = [cube("wall", [0, 1.4, 0], [4, 2.8, 0.9], c), cube("plinth", [0, 0.2, 0], [4, 0.4, 1.1], d)]
    for k, y in enumerate((0.75, 1.15, 1.55, 1.95, 2.35)):
        s.append(cube(f"course{k}", [0, y, 0.45], [4.2, 0.035, 0.05], c, mode="sub", mirror="z", round=0))
        for j in range(6):
            x = -1.75 + 0.7 * j + (0.35 if k % 2 else 0)
            if abs(x) < 1.95:
                s.append(cube(f"joint{k}_{j}", [round(x, 3), y - 0.2, 0.45], [0.035, 0.4, 0.05], c, mode="sub", mirror="z", round=0))
    s += [cube("string", [0, 2.85, 0], [4, 0.14, 1.12], e), cube("walk", [0, 2.98, -0.12], [4, 0.12, 0.7], d)]
    for j, x in enumerate((-1.56, -0.52, 0.52, 1.56)):
        s.append(cube(f"merlon{j}", [x, 3.3, 0.3], [0.66, 0.8, 0.42], c))
        s.append(cube(f"cap{j}", [x, 3.76, 0.3], [0.76, 0.12, 0.54], e))
    s += [cube("slit", [0.52, 3.32, 0.3], [0.09, 0.42, 0.8], c, mode="sub", round=0.2, mirror="x")]
    return {"layers": [layer("Stone", s)]}


def vault():
    brick, conc, stone = "#a84e33", "#a9a294", "#cdc3ae"
    arch = [rod("outer", [0, 1.6, -1.5], [0, 1.6, 1.5], 2.0, conc),
            cube("upper", [0, 2.7, 0], [4.4, 2.2, 3.2], conc, mode="intersect", round=0),
            rod("inner", [0, 1.6, -2], [0, 1.6, 2], 1.6, conc, mode="sub")]
    for k in range(1, 12):
        a = math.radians(15 * k)
        p = lambda r, z: [round(r * math.cos(a), 4), round(1.6 + r * math.sin(a), 4), z]
        arch.append(rod(f"joint{k}", p(1.58, 1.5), p(2.02, 1.5), 0.022, conc, mode="sub", mirror="z"))
    walls = [cube("wall", [1.8, 0.8, 0], [0.4, 1.6, 3], brick, mirror="x", round=0.02)]
    trim = [cube("plinth", [1.8, 0.14, 0], [0.56, 0.28, 3.12], stone, mirror="x"),
            cube("impost", [1.74, 1.6, 0], [0.62, 0.16, 3.12], stone, mirror="x")]
    for k, y in enumerate((0.55, 0.85, 1.15)):
        trim.append(cube(f"tile{k}", [1.8, y, 0], [0.43, 0.06, 3.03], "#c2603c", mirror="x", round=0.01))
    return {"layers": [layer("Concrete", [{"name": "vault", "children": arch}]), layer("Brick", walls), layer("Stone", trim)]}


if __name__ == "__main__":
    for d, make in (("props/furniture/table_mensa", table), ("architecture/walls/wall_battlement", battlement),
                    ("architecture/arches/vault_barrel", vault)):
        d = R / d
        (d / "candidates/c11.json").write_text(json.dumps(make(), indent=1))
        (d / "build").mkdir(exist_ok=True)
        r = subprocess.run([str(GEODE), "--build", str(d / "candidates/c11.json"), str(d / "build/c11.sdf")], capture_output=True, text=True)
        print(d.name, r.returncode, [l for l in (r.stdout + r.stderr).splitlines() if "warn" in l or "rror" in l])
        render(d / "build/c11.sdf", d / "img")
    from PIL import Image
    g = Image.new("RGB", (1536, 3 * 768), (24, 28, 36))
    for i, d in enumerate(("props/furniture/table_mensa", "architecture/walls/wall_battlement", "architecture/arches/vault_barrel")):
        g.paste(Image.open(R / d / "img/c11_color.png").crop((0, 0, 1536, 768)), (0, i * 768))
    g.resize((1024, 1536)).save(str(ROOT / "_scratch/hand4.png"))
