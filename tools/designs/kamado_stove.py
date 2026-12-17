"""Japanese kamado range, hibachi, usu mortar.
    python tools/designs/kamado_stove.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parent), str(here.parents[1])]
from gate_torii_stone import group, spec, tube
from hand_batch4 import cube, rod, ball
from render import ROOT


def lathe(n, y, profile, c, x=0, z=0, **k):
    return {"name": n, "brush": "lathe", "at": [x, y, z], "color": c, "profile": profile, **k}


def kamado():
    P, P2, P3 = "#c9b58f", "#d6c4a0", "#a8946e"
    S, S2, S3 = "#8f8c84", "#9d9a91", "#76736b"
    IR, IR2, IR3 = "#3e3d40", "#55545a", "#2b2a2d"
    W, W2 = "#8a6743", "#a07b52"
    plast, stone, metal, wood = [], [], [], []
    # stone plinth with bed and head joints on every face
    pl = [cube("plinth", [0, 0.1, 0], [1.96, 0.2, 0.96], S, round=0.01)]
    for sz, (hx, hz) in ((1, (0.98, 0.48)), (-1, (0.98, 0.48))):
        pl.append(cube(f"bedF{sz}", [0, 0.1, sz * 0.48], [2.0, 0.014, 0.04], S3, mode="sub", round=0))
        pl.append(cube(f"bedS{sz}", [sz * 0.98, 0.1, 0], [0.04, 0.014, 1.0], S3, mode="sub", round=0))
        for i, x in enumerate((-0.62, 0.05, 0.7)):
            pl.append(cube(f"hF{sz}{i}", [x + (0.17 if sz < 0 else 0), 0.05, sz * 0.48], [0.014, 0.1, 0.04], S3, mode="sub", round=0))
            pl.append(cube(f"hF2{sz}{i}", [x + (0.0 if sz < 0 else 0.17), 0.15, sz * 0.48], [0.014, 0.1, 0.04], S3, mode="sub", round=0))
        for i, z in enumerate((-0.2, 0.2)):
            pl.append(cube(f"hS{sz}{i}", [sz * 0.98, 0.05 if i else 0.15, z], [0.04, 0.1, 0.014], S3, mode="sub", round=0))
    stone.append(group("plinth", pl))
    # plaster body: rounded, banded, panelled on all sides
    H0, H1 = 0.2, 0.8
    body = [cube("body", [0, 0.5, 0], [1.8, 0.6, 0.8], P, round=0.06),
            cube("band", [0, 0.5, 0], [1.84, 0.03, 0.84], P2, round=0)]
    # fire mouths: arched, cut through the front into one chamber
    for s in (-1, 1):
        x = s * 0.5
        body += [cube(f"mouth{s}", [x, 0.37, 0.25], [0.3, 0.22, 0.5], P3, mode="sub", round=0),
                 rod(f"arch{s}", [x, 0.48, 0.0], [x, 0.48, 0.5], 0.15, P3, mode="sub"),
                 cube(f"cav{s}", [x, 0.4, 0.05], [0.5, 0.3, 0.5], P3, mode="sub", round=0)]
        # pot hole above
        body.append(rod(f"hole{s}", [x, 0.6, 0.05], [x, 0.9, 0.05], 0.27, P3, mode="sub"))
    # side and back panels
    for sx in (-1, 1):
        body.append(cube(f"sp{sx}", [sx * 0.91, 0.48, 0], [0.04, 0.28, 0.5], P3, mode="sub", round=0))
    for i, x in enumerate((-0.5, 0.5)):
        body.append(cube(f"bp{i}", [x, 0.48, -0.41], [0.55, 0.28, 0.04], P3, mode="sub", round=0))
    body.append(cube("fp", [0, 0.64, 0.41], [1.7, 0.07, 0.04], P3, mode="sub", round=0))
    plast.append(group("body", [b for b in body], at=[0, 0, 0]))
    # surround stones round the mouths
    for s in (-1, 1):
        x = s * 0.5
        stone.append(group(f"sur{s}", [cube("o", [x, 0.36, 0.405], [0.46, 0.34, 0.02], S2, round=0),
                                      cube("i", [x, 0.37, 0.4], [0.3, 0.22, 0.2], S, mode="sub", round=0),
                                      rod("a", [x, 0.48, 0.3], [x, 0.48, 0.5], 0.15, S, mode="sub"),
                                      cube("sill", [x, 0.2, 0.43], [0.34, 0.025, 0.1], S2, round=0)]))
    # chimney stub at the back, hollow, stone cap
    chim = [cube("c", [0, 1.0, -0.25], [0.3, 0.4, 0.3], P, round=0.04),
            cube("bore", [0, 1.1, -0.25], [0.16, 0.5, 0.16], P3, mode="sub", round=0),
            cube("band", [0, 0.9, -0.25], [0.34, 0.025, 0.34], P2, round=0)]
    plast.append(group("chimney", chim))
    stone.append(group("cap", [cube("cp", [0, 1.215, -0.25], [0.38, 0.05, 0.38], S2, round=0.01),
                              cube("bore", [0, 1.215, -0.25], [0.16, 0.2, 0.16], S3, mode="sub", round=0)]))
    # iron pots with thick flanges, wooden lids
    for s in (-1, 1):
        k = int(s > 0)
        x = s * 0.5
        metal.append(lathe(f"pot{k}", 0.72, [[0.0, -0.2], [0.17, -0.19], [0.25, -0.12], [0.27, -0.02], [0.27, 0.08], [0.25, 0.1]], IR, x=x, z=0.05))
        metal.append(group(f"fl{k}", [rod("f", [x, 0.8, 0.05], [x, 0.84, 0.05], 0.34, IR2),
                                      rod("fi", [x, 0.78, 0.05], [x, 0.86, 0.05], 0.255, IR2, mode="sub")]))
        metal.append(group(f"rim{k}", [rod("r", [x, 0.84, 0.05], [x, 0.865, 0.05], 0.3, IR3),
                                       rod("ri", [x, 0.83, 0.05], [x, 0.88, 0.05], 0.255, IR3, mode="sub")]))
        metal += [cube(f"lug{k}{e}", [x + e * 0.32, 0.79, 0.05], [0.07, 0.05, 0.1], IR3, round=0.0) for e in (-1, 1)]
        lid = [rod("lid", [x, 0.865, 0.05], [x, 0.9, 0.05], 0.26, W2),
               rod("top", [x, 0.9, 0.05], [x, 0.925, 0.05], 0.18, W),
               cube("handle", [x, 0.955, 0.05], [0.16, 0.04, 0.045], W2, round=0),
               cube("h1", [x - 0.06, 0.935, 0.05], [0.04, 0.03, 0.045], W2, round=0),
               cube("h2", [x + 0.06, 0.935, 0.05], [0.04, 0.03, 0.045], W2, round=0)]
        for a in range(0, 180, 60):
            lid.append(cube(f"seam{a}", [x, 0.9, 0.05], [0.54, 0.012, 0.02], W, mode="sub", round=0, rotate=[0, a, 0]))
        wood.append(group(f"lid{k}", lid))
    # small iron door on the right mouth (hinged, with pull ring), stoking tool rest on the left
    d = [cube("door", [0.5, 0.36, 0.435], [0.27, 0.2, 0.03], IR, round=0.0),
         cube("panel", [0.5, 0.36, 0.452], [0.2, 0.13, 0.01], IR3, mode="sub", round=0)]
    metal.append(group("door", d))
    for i, y in enumerate((0.31, 0.41)):
        metal.append(cube(f"hinge{i}", [0.39, y, 0.455], [0.1, 0.03, 0.01], IR3, round=0))
    metal.append(group("pull", [rod("p", [0.58, 0.36, 0.455], [0.58, 0.36, 0.475], 0.035, IR2),
                                rod("pi", [0.58, 0.36, 0.45], [0.58, 0.36, 0.49], 0.022, IR2, mode="sub")]))
    return spec(("Plaster", 0.9, plast), ("Stone", 0.9, stone), ("Metal", 0.5, metal), ("Wood", 0.75, wood))


def hibachi():
    PO, PO2, PO3 = "#e6e1d4", "#d3cdbb", "#2f5f8a"
    CU, CU2 = "#b4693a", "#c9824f"
    ASH, COAL, EMB = "#bdb7aa", "#3a3633", "#c0522a"
    IR, IR2 = "#44434a", "#5d5c63"
    por, ground, metal = [], [], []
    # porcelain bowl: lathe body, broad rim ring, cavity, three stub feet
    bowl = [lathe("b", 0.13, [[0.0, -0.09], [0.15, -0.088], [0.22, -0.07], [0.265, 0.0], [0.272, 0.06], [0.262, 0.095]], PO),
            rod("cav", [0, 0.07, 0], [0, 0.3, 0], 0.225, PO, mode="sub")]
    for y in (0.115, 0.045):
        bowl.append(tube(f"g{y}", [0, y, 0], [0, y + 0.012, 0], 0.3, 0.262 if y > 0.1 else 0.2, PO2, mode="sub"))
    por.append(group("bowl", bowl))
    # glazed blue bands as raised rings
    por.append(group("band", [rod("o", [0, 0.075, 0], [0, 0.1, 0], 0.276, PO3), rod("i", [0, 0.07, 0], [0, 0.11, 0], 0.255, PO3, mode="sub")]))
    por.append(group("rim", [rod("r", [0, 0.2, 0], [0, 0.235, 0], 0.31, PO2),
                             rod("h", [0, 0.19, 0], [0, 0.25, 0], 0.225, PO2, mode="sub"),
                             tube("groove", [0, 0.225, 0], [0, 0.245, 0], 0.285, 0.265, PO3, mode="sub")]))
    for i, a in enumerate((30, 150, 270)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        por.append(group(f"foot{i}", [rod("f", [0.2 * c, 0, 0.2 * s], [0.2 * c, 0.06, 0.2 * s], 0.05, PO2),
                                      rod("fc", [0.2 * c, -0.01, 0.2 * s], [0.2 * c, 0.012, 0.2 * s], 0.03, PO2, mode="sub")]))
    # copper liner
    metal.append(group("liner", [rod("w", [0, 0.07, 0], [0, 0.222, 0], 0.232, CU),
                                 rod("wi", [0, 0.09, 0], [0, 0.3, 0], 0.212, CU, mode="sub"),
                                 tube("bead", [0, 0.215, 0], [0, 0.229, 0], 0.26, 0.226, CU2)]))
    # ash bed, heap, charcoal
    ground.append(group("ash", [rod("a", [0, 0.09, 0], [0, 0.19, 0], 0.212, ASH),
                                ball("heap", [0, 0.19, 0], [0.32, 0.07, 0.32], ASH),
                                ball("dip", [0.0, 0.205, 0.0], [0.16, 0.04, 0.16], ASH, mode="sub")]))
    for i, (x, z, a, l) in enumerate(((-0.08, 0.05, 25, 0.16), (0.08, -0.04, -40, 0.15), (0.03, 0.11, 80, 0.14), (-0.04, -0.09, 5, 0.12), (0.12, 0.06, 130, 0.12))):
        dx, dz = math.cos(math.radians(a)) * l / 2, math.sin(math.radians(a)) * l / 2
        ground.append(cube(f"coal{i}", [x, 0.205, z], [l, 0.04, 0.04], COAL, round=0.2, rotate=[0, -a, 0]))
    ground.append(ball("ember", [0.0, 0.215, 0.0], [0.07, 0.03, 0.07], EMB))
    # trivet and kettle
    metal.append(tube("trivet", [0, 0.272, 0], [0, 0.29, 0], 0.15, 0.12, IR))
    for i, a in enumerate((90, 210, 330)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        metal.append(rod(f"leg{i}", [0.17 * c, 0.19, 0.17 * s], [0.14 * c, 0.28, 0.14 * s], 0.017, IR))
    metal.append(lathe("kettle", 0.4, [[0.0, -0.11], [0.1, -0.108], [0.15, -0.06], [0.165, 0.02], [0.13, 0.08], [0.075, 0.1], [0.0, 0.105]], IR))
    metal.append(group("kband", [rod("b", [0, 0.375, 0], [0, 0.395, 0], 0.17, IR2),
                                 tube("bc", [0, 0.382, 0], [0, 0.388, 0], 0.18, 0.15, IR, mode="sub")]))
    metal += [rod("lid", [0, 0.5, 0], [0, 0.52, 0], 0.085, IR2),
              ball("knob", [0, 0.535, 0], [0.05, 0.05, 0.05], IR),
              rod("spout", [0.14, 0.4, 0], [0.26, 0.5, 0], 0.03, IR2),
              rod("spoutend", [0.26, 0.5, 0], [0.275, 0.51, 0], 0.036, IR)]
    metal.append(group("bail", [tube("b", [0, 0.43, -0.016], [0, 0.43, 0.016], 0.17, 0.145, IR),
                                cube("c", [0, 0.33, 0], [0.5, 0.2, 0.2], IR, mode="sub", round=0)]))
    # tongs rest: a notched lug on the rim, with a pair of tongs lying in it
    metal.append(group("rest", [cube("lug", [0.07, 0.253, 0.30], [0.14, 0.06, 0.05], IR2, round=0),
                                cube("n1", [0.03, 0.272, 0.3], [0.03, 0.04, 0.2], IR, mode="sub", round=0),
                                cube("n2", [0.11, 0.272, 0.3], [0.03, 0.04, 0.2], IR, mode="sub", round=0)]))
    for x in (0.03, 0.11):
        metal.append(rod(f"tong{x}", [x, 0.2, 0.07], [x, 0.265, 0.5], 0.014, IR))
    metal.append(rod("tongjoin", [0.03, 0.262, 0.46], [0.11, 0.262, 0.46], 0.012, IR2))
    return spec(("Terracotta", 0.35, por), ("Ground", 0.95, ground), ("Metal", 0.45, metal))


def usu():
    W, W2, W3 = "#a8794a", "#bf905c", "#8b6038"
    w = []
    body = [lathe("trunk", 0.35, [[0.0, -0.35], [0.335, -0.348], [0.34, -0.22], [0.31, -0.1], [0.27, 0.02], [0.265, 0.1], [0.29, 0.2], [0.34, 0.3], [0.36, 0.35]], W),
            lathe("bowl", 0.35, [[0.0, -0.1], [0.1, -0.095], [0.16, -0.04], [0.19, 0.1], [0.22, 0.25], [0.25, 0.36], [0.25, 0.4]], W3, mode="sub")]
    # bark rings, rim groove, foot gouges all round
    body.append(tube("g1", [0, 0.09, 0], [0, 0.105, 0], 0.37, 0.328, W3, mode="sub"))
    body.append(tube("g2", [0, 0.58, 0], [0, 0.595, 0], 0.37, 0.298, W3, mode="sub"))
    body.append(tube("rimg", [0, 0.69, 0], [0, 0.71, 0], 0.315, 0.295, W3, mode="sub"))
    for a in range(0, 360, 30):
        body.append(group(f"gouge{a}", [cube("g", [0, 0.045, 0.345], [0.035, 0.07, 0.03], W3, mode="sub", round=0)], rotate=[0, a, 0], mode="sub"))
    # adze flats on the belly, offset rows
    for a in range(15, 375, 45):
        body.append(group(f"adze{a}", [cube("a", [0, 0.64, 0.355], [0.07, 0.09, 0.05], W3, mode="sub", round=0, rotate=[10, 0, 0])], rotate=[0, a, 0], mode="sub"))
    # rope lugs left standing at the waist, pierced
    for s in (-1, 1):
        body += [cube(f"lug{s}", [s * 0.3, 0.43, 0], [0.12, 0.14, 0.15], W2, round=0.0),
                 rod(f"hole{s}", [s * 0.32, 0.43, -0.1], [s * 0.32, 0.43, 0.1], 0.028, W3, mode="sub")]
    w.append(group("usu", body))
    # kine mallet lying across the rim, hourglass, rope-wrapped grip grooves
    kine = [lathe("k", 0.77, [[0.0, -0.5], [0.055, -0.49], [0.075, -0.46], [0.075, -0.36], [0.06, -0.28], [0.035, -0.18], [0.028, -0.05],
                             [0.028, 0.05], [0.035, 0.18], [0.06, 0.28], [0.075, 0.36], [0.075, 0.46], [0.055, 0.49], [0.0, 0.5]], W2, rotate=[0, 0, 90])]
    for sgn in (-1, 1):
        kine.append(tube(f"ring{sgn}", [sgn * 0.3, 0.77, 0], [sgn * 0.31, 0.77, 0], 0.09, 0.066, W3, mode="sub"))
        kine.append(tube(f"ring2{sgn}", [sgn * 0.44, 0.77, 0], [sgn * 0.45, 0.77, 0], 0.09, 0.069, W3, mode="sub"))
    for i in range(4):
        kine.append(tube(f"grip{i}", [-0.04 + i * 0.027, 0.77, 0], [-0.03 + i * 0.027, 0.77, 0], 0.04, 0.026, W3, mode="sub"))
    w.append(group("kine", [k for k in kine], at=[0, 0, 0]))
    return spec(("Wood", 0.8, w))


if __name__ == "__main__":
    for name, make in (("kitchen/kamado_stove", kamado), ("kitchen/hibachi_brazier", hibachi), ("workshop/usu_mortar", usu)):
        p = ROOT / "japanese/props" / name / "candidates/c01.json"
        p.write_text(json.dumps(make(), indent=1))
