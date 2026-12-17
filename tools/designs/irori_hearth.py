"""Irori hearth, Kasuga and yukimi stone lanterns.
    python tools/designs/irori_hearth.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from gate_torii_stone import group, sharp, spec, tube
from hand_batch4 import cube, rod, ball
from render import ROOT


def lathe(n, y, profile, c):
    return {"name": n, "brush": "lathe", "at": [0, y, 0], "color": c, "profile": profile}


def hexa(n, y0, y1, flat, c, **k):
    """Hex prism, `flat` across the flats, one face toward +Z."""
    d = round(flat / math.cos(math.pi / 6), 4)
    return {"name": n, "brush": "polygon", "points": 6, "at": [0, (y0 + y1) / 2, 0], "size": [d, y1 - y0, d], "color": c,
            "rotate": [0, 0, 0], "round": 0.02, **k}


def faces(n, make, angles=range(0, 360, 60), mode="sub"):
    """One copy of make(tag) per hex face; local +Z points out of the face."""
    return [group(f"{n}{a}", make(f"{n}{a}"), rotate=[0, a, 0], mode=mode) for a in angles]


def irori():
    W, W2, W3 = "#ab825a", "#bd956a", "#98744e"
    ASH, CLAY, COAL, EMB = "#c2bbae", "#a89478", "#77706a", "#b8683c"
    IR, IR2, BAM = "#77767a", "#8b898c", "#b39f62"
    wood, ground, metal = [], [], []
    H = 0.7
    # pit box under the floor frame: boards with recessed panels
    box = [cube("shell", [0, 0.11, 0], [1.3, 0.22, 1.3], W3, round=0),
           cube("hole", [0, 0.2, 0], [1.1, 0.3, 1.1], W3, mode="sub", round=0)]
    for a in range(0, 360, 90):
        box.append(group(f"pan{a}", [cube(f"p{a}{i}", [x, 0.11, H - 0.05], [0.5, 0.13, 0.05], W3, round=0) for i, x in enumerate((-0.29, 0.29))],
                         rotate=[0, a, 0], mode="sub"))
    wood.append(group("box", box))
    # robuchi: four mitred beams
    fr = [cube("f", [0, 0.27, 0], [1.4, 0.13, 1.4], W, round=0.02),
          cube("fh", [0, 0.27, 0], [1.04, 0.3, 1.04], W, mode="sub", round=0)]
    for a in (45, -45):
        fr.append(cube(f"mitre{a}", [0, 0.335, 0], [2.1, 0.03, 0.012], W3, rotate=[0, a, 0], mode="sub", round=0))
    # keep the mitre cuts out of the middle
    wood.append(group("frame", fr))
    for x in (-1, 1):
        for z in (-1, 1):
            wood.append(cube(f"peg{x}{z}", [x * 0.61, 0.337, z * 0.55], [0.05, 0.02, 0.05], W3))
    # ash bed, sunk below the frame, on a clay liner
    ground.append(group("liner", [cube("o", [0, 0.12, 0], [1.12, 0.2, 1.12], CLAY, round=0),
                                  cube("i", [0, 0.25, 0], [0.96, 0.2, 0.96], CLAY, mode="sub", round=0)]))
    ground.append(group("ash", [cube("bed", [0, 0.11, 0], [1.0, 0.16, 1.0], ASH, round=0),
                                ball("hollow", [0, 0.25, 0.02], [0.62, 0.16, 0.62], ASH, mode="sub")]))
    ground.append(ball("heap", [0, 0.14, 0.02], [0.3, 0.1, 0.3], ASH))
    for i, (x, z, a, l) in enumerate(((-0.09, 0.03, 25, 0.22), (0.08, -0.04, -40, 0.2), (0.04, 0.12, 80, 0.17), (-0.03, -0.1, 5, 0.15))):
        dx, dz = math.cos(math.radians(a)) * l / 2, math.sin(math.radians(a)) * l / 2
        ground.append(rod(f"coal{i}", [x - dx, 0.2, z - dz], [x + dx, 0.21, z + dz], 0.035, COAL, round=0.25))
    ground.append(ball("ember", [0.01, 0.2, 0.02], [0.1, 0.06, 0.1], EMB))
    # gotoku trivet: ring on three legs with inward prongs
    metal.append(tube("goring", [0, 0.33, 0], [0, 0.37, 0], 0.22, 0.18, IR))
    for i, a in enumerate((90, 210, 330)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = lambda r, y: [round(r * c, 4), y, round(r * s, 4)]
        metal += [rod(f"leg{i}", p(0.24, 0.14), p(0.2, 0.36), 0.022, IR),
                  rod(f"prong{i}", p(0.2, 0.355), p(0.12, 0.385), 0.02, IR2)]
    # gallows: two posts on the back beam, a tie beam, knee braces
    Z = 0
    for s in (-1, 1):
        k = int(s > 0)
        wood += [cube(f"post{k}", [s * 0.61, 1.11, Z], [0.11, 1.6, 0.11], W, round=0.02),
                 cube(f"foot{k}", [s * 0.61, 0.37, Z], [0.17, 0.09, 0.17], W2),
                 rod(f"knee{k}", [s * 0.58, 1.48, Z], [s * 0.3, 1.82, Z], 0.04, W3)]
    wood.append(cube("tie", [0, 1.85, Z], [1.44, 0.14, 0.13], W2, round=0.02))
    # jizaikagi: bamboo sleeve, iron rod, fish lever, hook
    wood += [rod("bamboo", [0, 1.21, 0], [0, 1.82, 0], 0.045, BAM),
             rod("node1", [0, 1.27, 0], [0, 1.3, 0], 0.055, W3),
             rod("node2", [0, 1.62, 0], [0, 1.65, 0], 0.055, W3)]
    fish = [ball("body", [0.03, 1.08, 0], [0.34, 0.13, 0.09], W2),
            cube("tail", [-0.185, 1.08, 0], [0.11, 0.15, 0.04], W2),
            cube("notch", [-0.25, 1.08, 0], [0.08, 0.08, 0.2], W2, rotate=[0, 0, 45], mode="sub", round=0),
            tube("gill", [0.09, 1.08, -0.1], [0.09, 1.08, 0.1], 0.075, 0.064, W3, mode="sub"),
            ball("eye", [0.14, 1.1, 0.04], [0.035, 0.035, 0.025], W3),
            cube("fin", [0.0, 1.145, 0], [0.11, 0.05, 0.03], W3)]
    wood.append(group("fish", fish))
    wood.append(rod("cord", [-0.2, 1.11, 0], [-0.02, 1.33, 0], 0.014, "#8d7550"))
    metal += [rod("irod", [0, 0.9, 0], [0, 1.25, 0], 0.022, IR),
              group("hook", [tube("h", [0, 0.86, -0.03], [0, 0.86, 0.03], 0.065, 0.03, IR2),
                             cube("clip", [-0.08, 0.9, 0], [0.16, 0.08, 0.2], IR2, mode="sub", round=0)])]
    # kettle hung by its bail
    metal.append(group("bail", [tube("b", [0, 0.67, -0.018], [0, 0.67, 0.018], 0.165, 0.13, IR),
                                cube("c", [0, 0.56, 0], [0.5, 0.22, 0.2], IR, mode="sub", round=0)]))
    metal.append(lathe("kettle", 0.57, [[0, -0.11], [0.11, -0.105], [0.17, -0.04], [0.172, 0.02], [0.13, 0.085], [0.08, 0.1], [0, 0.105]], IR))
    metal += [rod("flange", [0, 0.545, 0], [0, 0.57, 0], 0.19, IR2),
              rod("lid", [0, 0.665, 0], [0, 0.69, 0], 0.085, IR2),
              ball("knob", [0, 0.705, 0], [0.045, 0.045, 0.045], IR),
              rod("spout", [0.13, 0.58, 0], [0.25, 0.67, 0], 0.028, IR2)]
    return spec(("Wood", 0.75, wood), ("Ground", 0.95, ground), ("Metal", 0.45, metal))


def kasuga():
    S, S2, S3 = "#bdbab0", "#cbc8be", "#aaa79d"
    w = [hexa("plinth", 0, 0.14, 0.86, S3), hexa("kiso", 0.14, 0.3, 0.68, S)]
    # lotus petals turned down around the base
    for a in range(30, 390, 60):
        w.append(group(f"petal{a}", [ball("p", [0, 0.29, 0.21], [0.24, 0.13, 0.22], S2),
                                     ball("spine", [0, 0.31, 0.27], [0.045, 0.1, 0.16], S2),
                                     cube("base", [0, 0.2, 0.25], [0.4, 0.18, 0.3], S2, mode="sub", round=0)], rotate=[0, a - 30, 0]))
    w.append(lathe("sao", 0.73, [[0.19, -0.44], [0.155, -0.3], [0.135, 0], [0.15, 0.3], [0.175, 0.44]], S))
    for i, (y, r) in enumerate(((0.36, 0.215), (0.73, 0.168), (1.1, 0.19))):
        band = [rod("b", [0, y - 0.035, 0], [0, y + 0.035, 0], r, S2),
                tube("g", [0, y - 0.008, 0], [0, y + 0.008, 0], r + 0.1, r - 0.018, S3, mode="sub")]
        w.append(group(f"band{i}", band))
    # chudai: flares out under the fire box, petals cut into its underside
    mid = [lathe("m", 1.245, [[0.17, -0.105], [0.24, -0.06], [0.36, 0.0], [0.39, 0.04]], S)]
    for a in range(0, 360, 30):
        r = math.radians(a)
        mid.append(ball(f"cut{a}", [round(0.36 * math.sin(r), 4), 1.2, round(0.36 * math.cos(r), 4)], [0.12, 0.14, 0.12], S3, mode="sub"))
    w.append(group("chudai_under", mid))
    w.append(group("chudai", [hexa("s", 1.28, 1.38, 0.72, S2)] + faces("pnl", lambda t: [cube(t + "c", [0, 1.33, 0.36], [0.3, 0.05, 0.03], S3, round=0)])))
    # fire box: hollow hexagon, windows right through, sun and crescent on the last pair
    box = [hexa("body", 1.37, 1.79, 0.5, S), hexa("void", 1.41, 1.75, 0.36, S3, mode="sub")]
    for a in (0, 60):
        box.append(group(f"win{a}", [cube("w", [0, 1.58, 0], [0.17, 0.25, 0.7], S3, round=0)], rotate=[0, a, 0], mode="sub"))
        for d in (0, 180):
            box.append(group(f"rebate{a}{d}", [cube("w", [0, 1.58, 0.25], [0.22, 0.31, 0.04], S3, round=0)], rotate=[0, a + d, 0], mode="sub"))
    for d in (0, 180):
        box.append(group(f"moon{d}", [group("cres", [rod("o", [0, 1.58, 0.1], [0, 1.58, 0.4], 0.08, S3),
                                                     rod("i", [0.045, 1.61, 0.0], [0.045, 1.61, 0.5], 0.07, S3, mode="sub")])],
                         rotate=[0, 120 + d, 0], mode="sub"))
    w.append(group("hibukuro", box))
    w.append(hexa("neck", 1.77, 1.83, 0.62, S2))
    # kasa: hex roof, six sloping cuts, ribs on the hips, curls at the corners
    roof = [hexa("slab", 1.81, 2.04, 0.92, S2)]
    roof += faces("slope", lambda t: [cube(t + "c", [0, 2.055, 0.35], [1.4, 0.2, 0.8], S2, rotate=[24, 0, 0], round=0)])
    w.append(group("kasa", roof))
    R = 0.46 / math.cos(math.pi / 6)
    for a in range(30, 390, 60):
        w.append(group(f"hip{a}", [rod("rib", [0, 2.02, 0.1], [0, 1.865, R - 0.02], 0.03, S),
                                   group("curl", [rod("o", [-0.035, 1.915, R - 0.04], [0.035, 1.915, R - 0.04], 0.06, S)] +
                                         [rod(f"i{e}", [e * 0.022, 1.925, R - 0.035], [e * 0.08, 1.925, R - 0.035], 0.026, S3, mode="sub") for e in (-1, 1)])],
                       rotate=[0, a, 0]))
    w.append(lathe("ukebana", 2.06, [[0.09, -0.05], [0.08, -0.02], [0.14, 0.03], [0.15, 0.045]], S))
    w.append(lathe("hoju", 2.19, [[0.08, -0.1], [0.125, -0.04], [0.115, 0.01], [0.055, 0.06], [0, 0.11]], S2))
    return spec(("Stone", 0.9, w))


def yukimi():
    S, S2, S3 = "#b5b3a8", "#c3c0b4", "#a3a197"
    w = []
    for a in (45, 135, 225, 315):
        leg = [rod("o", [0.13, 0, -0.075], [0.13, 0, 0.075], 0.4, S),
               rod("i", [0.13, 0, -0.2], [0.13, 0, 0.2], 0.25, S, mode="sub"),
               cube("q", [0.37, 0.25, 0], [0.5, 0.5, 0.15], S, mode="intersect", round=0)]
        w += [group(f"leg{a}", leg, rotate=[0, a, 0]),
              group(f"toe{a}", [cube("t", [0.47, 0.035, 0], [0.19, 0.07, 0.19], S3, round=0.1)], rotate=[0, a, 0])]
    w.append(hexa("nakadai_lo", 0.34, 0.41, 0.54, S3))
    w.append(hexa("nakadai", 0.4, 0.47, 0.64, S2))
    box = [hexa("body", 0.46, 0.73, 0.46, S), hexa("void", 0.49, 0.7, 0.32, S3, mode="sub")]
    for a in (0, 60, 120):
        box.append(group(f"win{a}", [cube("w", [0, 0.595, 0], [0.17, 0.17, 0.7], S3, round=0.02)], rotate=[0, a, 0], mode="sub"))
    w.append(group("hibukuro", box))
    # kasa: very broad shallow umbrella, thick eave, six hip ribs, hollowed underneath
    w.append(group("kasa", [lathe("top", 0.82, [[0.58, -0.09], [0.6, -0.045], [0.5, -0.015], [0.33, 0.045], [0.16, 0.095], [0, 0.11]], S2),
                            tube("drip", [0, 0.71, 0], [0, 0.745, 0], 0.52, 0.34, S3, mode="sub")]))
    for a in range(30, 390, 60):
        w.append(group(f"rib{a}", [lathe("up", 0.834, [[0.58, -0.09], [0.6, -0.045], [0.5, -0.015], [0.33, 0.045], [0.16, 0.095], [0, 0.11]], S),
                                   cube("slab", [0, 0.85, 0.3], [0.04, 0.3, 0.55], S, mode="intersect", round=0)], rotate=[0, a, 0]))
    w.append(lathe("seat", 0.945, [[0.14, -0.035], [0.13, 0.0], [0.09, 0.02]], S3))
    w.append(lathe("knob", 1.02, [[0.07, -0.07], [0.115, -0.025], [0.1, 0.02], [0.04, 0.06], [0, 0.085]], S2))
    return spec(("Stone", 0.9, w))


if __name__ == "__main__":
    for name, make in (("interior/irori_hearth", irori), ("garden/lantern_kasuga", kasuga), ("garden/lantern_yukimi", yukimi)):
        (ROOT / "japanese/architecture" / name / "candidates/c01.json").write_text(json.dumps(make(), indent=1))
