"""Medieval: clustered gothic pier, carved corbel, iron-bound plank door.
    python tools/designs/column_cluster.py column_cluster|corbel_carved|door_plank   -> writes candidates/c01.json
"""
import json, math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1])]
from med_lib import ST, ST2, ST3, DK, OAK, OAK2, OAK3, ROOT_M, ashlar, group
from hand_batch4 import cube, rod, ball, layer
from arch_pointed import arch, void, band, radial, lathe

IRON, IRON2 = "#3a3c40", "#55585e"


def octo(n, y0, y1, w, c, **k):
    return {"name": n, "brush": "polygon", "points": 8, "at": [0, (y0 + y1) / 2, 0], "size": [w, y1 - y0, w], "color": c,
            "rotate": [0, 22.5, 0], "round": 0.02, **k}


# ---------------------------------------------------------------- clustered pier
def column_cluster():
    members = [("core", 0, 0, 0.34)] + [(f"c{i}", x * 0.4, z * 0.4, 0.15) for i, (x, z) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0)))]

    def each(n, y0, y1, grow, c, **k):
        return [rod(f"{n}{m}", [x, y0, z], [x, y1, z], round(r + grow, 3), c, **k) for m, x, z, r in members]

    w = [octo("plinth", 0, 0.3, 1.42, ST2), octo("plinth_cut", 0.27, 0.33, 1.3, ST, mode="sub"),
         octo("plinth2", 0.24, 0.48, 1.26, ST)]
    w += each("torus", 0.47, 0.59, 0.085, ST3, round=0.7) + each("hollow", 0.58, 0.66, 0.025, ST2)
    w += each("roll", 0.65, 0.73, 0.055, ST3, round=0.8) + each("shaft", 0.7, 3.34, 0, ST, round=0)
    for i, y in enumerate((1.36, 2.72)):  # bed joints following the compound outline
        w.append(group(f"joint{i}", [rod(f"jd{i}", [0, y - 0.01, 0], [0, y + 0.01, 0], 0.8, ST)] + each(f"jk{i}_", y - 0.1, y + 0.1, -0.022, ST, mode="sub"), mode="sub"))
    w += each("band", 1.99, 2.11, 0.03, ST2, round=0.15) + each("bandroll", 2.02, 2.08, 0.055, ST3, round=0.8)
    w += each("neck", 3.3, 3.38, 0.045, ST3, round=0.8)
    for m, x, z, r in members:
        w.append(lathe(f"bell{m}", [x, 3.55, z], [[r - 0.01, -0.21], [r, -0.1], [r + 0.035, 0.03], [r + 0.1, 0.15], [r + 0.11, 0.19]], ST2))
    w += each("lip", 3.72, 3.78, 0.125, ST3, round=0.6)
    w += [octo("abacus_low", 3.76, 3.86, 1.28, ST), octo("abacus_neck", 3.84, 3.9, 1.24, DK), octo("abacus", 3.88, 4.0, 1.42, ST3)]
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- carved corbel
def corbel_carved():
    D = "#8d8778"
    w = [cube("abacus", [0, 0.565, 0.06], [0.52, 0.11, 0.52], ST2, round=0.02),
         cube("chan_f", [0, 0.562, 0.32], [0.54, 0.056, 0.044], D, mode="sub", round=0),
         cube("chan_s", [0.26, 0.562, 0.06], [0.044, 0.056, 0.54], D, mode="sub", mirror="x", round=0)]
    # dogtooth in the channel of the slab, front and both sides
    w += [cube(f"tooth{i}", [round(-0.2 + 0.08 * i, 3), 0.562, 0.3], [0.04, 0.04, 0.034], ST3, rotate=[0, 0, 45], round=0) for i in range(6)]
    w += [cube(f"toothS{i}", [0.24, 0.562, round(-0.14 + 0.08 * i, 3)], [0.034, 0.04, 0.04], ST3, rotate=[45, 0, 0], round=0, mirror="x") for i in range(6)]
    w.append(cube("neck", [0, 0.495, 0.035], [0.42, 0.035, 0.47], D, round=0))
    rolls = ((0.42, 0.21), (0.295, 0.11), (0.17, 0.01))  # (y, z) of each roll, stepping back into the wall
    for i, (y, z) in enumerate(rolls):
        w += [cube(f"step{i}", [0, y + 0.005, (z - 0.2) / 2], [0.36, 0.125, z + 0.2], ST, round=0),
              rod(f"roll{i}", [-0.22, y, z], [0.22, y, z], 0.066, ST3, round=0.08)]
    for i, (y, z) in enumerate(rolls):  # deep hollow under each roll, then a scroll cut in both roll ends
        w.append(rod(f"hollow{i}", [-0.3, y - 0.066, z + 0.022], [0.3, y - 0.066, z + 0.022], 0.028, D, mode="sub"))
        w.append(group(f"scroll{i}", [rod(f"so{i}", [0.19, y, z], [0.26, y, z], 0.047, D),
                                      rod(f"si{i}", [0.1, y, z], [0.3, y, z], 0.024, D, mode="sub")], mode="sub", mirror="x"))
    # sunk trefoil on each side face
    w += [rod(f"foil{i}", [0.15, y, z], [0.25, y, z], 0.04, D, mode="sub", mirror="x")
          for i, (y, z) in enumerate(((0.425, -0.085), (0.365, -0.12), (0.365, -0.05)))]
    w += [cube("foot", [0, 0.085, -0.13], [0.3, 0.09, 0.14], ST, round=0),
          cube("footcut", [0, 0.02, -0.02], [0.4, 0.09, 0.14], D, rotate=[-40, 0, 0], mode="sub", round=0),
          cube("stop", [0, 0.07, -0.062], [0.085, 0.085, 0.05], ST3, rotate=[0, 0, 45], round=0.05)]
    return {"layers": [layer("Stone", w, 0.9)]}


# ---------------------------------------------------------------- plank door
def door_plank():
    c, sp, W = 0.35, 1.45, 0.56          # arc centres, spring line, rebate half-width
    leaf_w = W - 0.028                   # same centres, so the gap to the frame is even

    s = [cube("block", [0, 1.3, 0], [1.6, 2.6, 0.4], ST, round=0.004),
         *ashlar("f", -0.8, 0.8, 0, 2.52, 0.2, ST, 0.36, 0.5, 0.04), *ashlar("b", -0.8, 0.8, 0, 2.52, -0.2, ST, 0.36, 0.5, 0.04),
         band("ring", c, 0.48, 0.775, sp, -0.2, 0.2, ST),  # fills the joints back in over the voussoirs
         void("through", c, 0.49, sp - 0.03, -0.6, 0.6, DK),
         void("rebate", c, W, sp, -0.025, 0.6, "#4a463e"),
         void("order", c, 0.625, sp, 0.135, 0.6, ST3),
         *radial("vj", c, sp, 0.49, 0.74, 0, 0.8, 4),
         band("hood", c, 0.71, 0.775, sp, 0.18, 0.245, ST3), band("hoodb", c, 0.71, 0.775, sp, -0.245, -0.18, ST3),
         cube("label", [0.73, sp - 0.04, 0], [0.12, 0.1, 0.49], ST2, mirror="x", round=0.12),
         cube("threshold", [0, 0.03, 0.01], [1.6, 0.06, 0.5], ST2, round=0.05),
         cube("cope", [0, 2.56, 0], [1.6, 0.08, 0.48], ST2, round=0.1),
         cube("plinth", [0.71, 0.14, 0], [0.18, 0.22, 0.45], ST2, mirror="x", round=0.08)]

    leaf = void("leaf", c, leaf_w, sp, -0.015, 0.07, OAK, base=0.085)
    leaf["mode"] = "add"
    wood = [leaf]
    for i, x in enumerate((-0.318, -0.106, 0.106, 0.318)):  # plank seams, both faces
        for z in (0.07, -0.015):
            wood.append(cube(f"seam{i}{int(z > 0)}", [x, 1.3, z], [0.016, 2.6, 0.028], OAK3, mode="sub", round=0))
    for i, y in enumerate((0.34, 0.92, 1.47)):  # ledges on the back
        wood.append(cube(f"ledge{i}", [0, y, -0.03], [0.95, 0.15, 0.034], OAK2, round=0.08))

    wood.append(rod("keyhole_w", [0.33, 0.845, 0.0], [0.33, 0.845, 0.2], 0.018, "#111111", mode="sub"))
    wood.append(cube("keyslot_w", [0.33, 0.81, 0.09], [0.015, 0.06, 0.06], "#111111", mode="sub", round=0))

    m = []
    for k, y in enumerate((0.45, 1.47)):  # strap hinges on pintles let into the left jamb
        m += [cube(f"tang{k}", [-0.6, y - 0.075, 0.105], [0.11, 0.035, 0.035], IRON2, round=0.1),
              rod(f"pin{k}", [-0.552, y - 0.095, 0.105], [-0.552, y + 0.085, 0.105], 0.019, IRON2),
              rod(f"knuckle{k}", [-0.552, y - 0.045, 0.105], [-0.552, y + 0.05, 0.105], 0.036, IRON, round=0.15),
              cube(f"strap{k}", [-0.2, y, 0.078], [0.7, 0.075, 0.026], IRON, round=0.08),
              cube(f"tip{k}", [0.17, y, 0.077], [0.075, 0.075, 0.024], IRON, rotate=[0, 0, 45], round=0.05)]
        for side in (1, -1):  # forked curls: machined half rings
            yc = y + side * 0.064
            m.append(group(f"curl{k}{int(side > 0)}", [rod(f"co{k}{side}", [0.08, yc, 0.066], [0.08, yc, 0.089], 0.068, IRON),
                                                   rod(f"ci{k}{side}", [0.08, yc, 0.0], [0.08, yc, 0.2], 0.038, IRON, mode="sub"),
                                                   cube(f"ck{k}{side}", [0.015, yc, 0.078], [0.13, 0.2, 0.1], IRON, mode="sub", round=0)]))
        m += [ball(f"snail{k}{j}", [x, y, 0.091], [0.042, 0.042, 0.028], IRON2) for j, x in enumerate((-0.45, -0.28, -0.11, 0.06))]
    studs = [(x, y) for y in (0.2, 0.72, 0.98, 1.22, 1.7) for x in (-0.42, -0.212, 0, 0.212, 0.42)]
    studs += [(-0.212, 1.94), (0, 1.94), (0.212, 1.94)]
    for i, (x, y) in enumerate(studs):
        if not (x > 0.15 and 0.75 < y < 1.3):  # room for the handle
            m.append(ball(f"stud{i}", [x, y, 0.071], [0.044, 0.044, 0.032], IRON))
    for i, y in enumerate((0.34, 0.92, 1.47)):  # clenched nail ends on the back
        m += [ball(f"nail{i}{j}", [x, y, -0.047], [0.03, 0.03, 0.018], IRON) for j, x in enumerate((-0.42, -0.212, 0, 0.212, 0.42))]
    hx, hy = 0.33, 1.12
    m += [cube("rose", [hx, hy, 0.076], [0.12, 0.12, 0.022], IRON, rotate=[0, 0, 45], round=0.1),
          rod("roseboss", [hx, hy, 0.07], [hx, hy, 0.102], 0.042, IRON2, round=0.3),
          group("ring", [rod("ro", [hx, hy - 0.085, 0.086], [hx, hy - 0.085, 0.112], 0.1, IRON2, round=0.3),
                         rod("ri", [hx, hy - 0.085, 0.0], [hx, hy - 0.085, 0.2], 0.07, IRON2, mode="sub")]),
          rod("eye", [hx - 0.025, hy, 0.105], [hx + 0.025, hy, 0.105], 0.022, IRON),
          cube("lock", [hx, 0.82, 0.076], [0.1, 0.15, 0.022], IRON, round=0.12),
          rod("keyhole", [hx, 0.845, 0.0], [hx, 0.845, 0.2], 0.018, "#111111", mode="sub"),
          cube("keyslot", [hx, 0.81, 0.09], [0.015, 0.06, 0.06], "#111111", mode="sub", round=0)]
    return {"layers": [layer("Stone", s, 0.9), layer("Wood", wood, 0.75), dict(layer("Metal", m, 0.45), metallic=0.9)]}


if __name__ == "__main__":
    t = sys.argv[1]
    cat = "interior" if t == "door_plank" else "columns"
    out = ROOT_M / "architecture" / cat / t / "candidates" / "c01.json"
    json.dump(globals()[t](), open(out, "w"), indent=1)
    print(out)
