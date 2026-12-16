"""Japanese walls: itabei board fence, degoshi lattice front, mushiko slit window.
    python tools/designs/wall_board_fence.py   -> writes candidates/c01.json for all three"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1]), str(here.parent)]
from hand_batch4 import cube, rod
from render import ROOT
from wall_shinkabe import group, module


def board_fence():
    W, BOARD, BOARD2, FRAME, TRIM, ST = 1.82, "#6e6056", "#7d6e62", "#8a7460", "#9f8670", "#9d9a90"
    x = W / 2
    w = [cube("post", [x, 1.08, -0.005], [0.14, 2.0, 0.14], FRAME, round=0.05, mirror="x")]
    for i, y in enumerate((0.42, 1.62)):
        w.append(cube(f"nuki{i}", [0, y, -0.025], [1.9, 0.11, 0.05], TRIM))
        w.append(cube(f"key{i}", [x - 0.1, y, -0.062], [0.045, 0.15, 0.035], TRIM, mirror="x"))  # wedge pin beside the post
    # yamato-bari: nine boards, alternately back and front, lapped at the edges
    for i in range(9):
        bx = round(-0.756 + 0.189 * i, 3)
        w.append(cube(f"board{i}", [bx, 1.01, 0.033 if i % 2 else 0.011], [0.21, 1.91, 0.024], BOARD2 if i % 2 else BOARD, round=0.03))
    for i, y in enumerate((0.42, 1.04, 1.62)):  # oshibuchi battens with nail heads
        w.append(cube(f"batten{i}", [0, y, 0.058], [1.9, 0.065, 0.034], TRIM, round=0.05))
        for j in range(9):
            w.append(cube(f"nail{i}_{j}", [round(-0.756 + 0.189 * j, 3), y, 0.078], [0.028, 0.028, 0.016], "#8d8a84", round=0.1))
    w += [cube("kasagi_beam", [0, 2.02, 0], [1.9, 0.09, 0.15], FRAME, round=0.03),
          cube("arm", [x - 0.035, 2.075, 0], [0.08, 0.07, 0.4], TRIM, mirror="x"),
          cube("arm_mid", [0, 2.075, 0], [0.08, 0.07, 0.4], TRIM)]
    # plank cap: two boards a side, the upper lapping the lower, under a ridge piece
    for s in (1, -1):
        k = int(s > 0)
        w += [cube(f"cap_lo{k}", [0, 2.125, s * 0.165], [1.9, 0.04, 0.2], BOARD, rotate=[s * 18, 0, 0]),
              cube(f"cap_hi{k}", [0, 2.19, s * 0.07], [1.9, 0.04, 0.17], BOARD2, rotate=[s * 24, 0, 0])]
    w += [cube("ridge_fill", [0, 2.15, 0], [1.9, 0.12, 0.09], FRAME),
          cube("ridge", [0, 2.24, 0], [1.9, 0.06, 0.09], TRIM, round=0.08)]
    for i, gx in enumerate((-0.455, 0.455)):  # butt joints and cover strips on the cap
        for s in (1, -1):
            w.append(cube(f"strip{i}{int(s > 0)}", [gx, 2.15, s * 0.165], [0.05, 0.04, 0.21], TRIM, rotate=[s * 18, 0, 0]))
    st = [cube("soseki", [x, 0.08, 0], [0.34, 0.16, 0.3], ST, round=0.1, mirror="x"),
          cube("socket", [x, 0.175, -0.005], [0.14, 0.06, 0.14], ST, mode="sub", mirror="x"),
          cube("jiban", [0, 0.035, 0], [1.9, 0.07, 0.2], "#8b887f", round=0.08),
          cube("joint", [-0.3, 0.04, 0], [0.015, 0.1, 0.3], "#77746c", mode="sub"),
          cube("joint2", [0.34, 0.04, 0], [0.015, 0.1, 0.3], "#77746c", mode="sub")]
    return module(W, [("Wood", 0.75, FRAME, w), ("Stone", 0.9, ST, st)])


def koshi():
    W, FRAME, BAR, TRIM, BACK, ST = 2.7, "#855839", "#96643f", "#a87a50", "#c9aa7c", "#a19d93"
    x = W / 2
    w = [cube("post", [x, 1.4, -0.06], [0.18, 2.56, 0.18], FRAME, round=0.04, mirror="x"),
         cube("backing", [0, 1.45, -0.135], [2.75, 2.2, 0.05], BACK)]
    for i in range(1, 12):  # board joints on the inner face
        w.append(cube(f"bj{i}", [round(-x + i * W / 12, 3), 1.45, -0.165], [0.016, 2.3, 0.02], BAR, mode="sub"))
    for i, y in enumerate((0.75, 1.5, 2.15)):
        w.append(cube(f"back_rail{i}", [0, y, -0.155], [2.75, 0.09, 0.04], TRIM))
    # koshi-ita: recessed plank skirting with cover battens
    w.append(cube("skirt", [0, 0.39, -0.01], [2.75, 0.46, 0.06], FRAME))
    for i in range(7):
        bx = round(-1.08 + 0.36 * i, 3)
        w.append(cube(f"sasara{i}", [bx, 0.39, 0.03], [0.065, 0.44, 0.035], TRIM))
    w += [cube("skirt_foot", [0, 0.21, 0.035], [2.75, 0.08, 0.06], TRIM)]
    # degoshi box: sill shelf on brackets, head rail, side cheeks, board hood
    for i, bx in enumerate((-1.19, -0.4, 0.4, 1.19)):
        w.append(group(f"bracket{i}", [cube("b", [bx, 0.51, 0.06], [0.09, 0.16, 0.16], FRAME),
                                       cube("cut", [bx, 0.40, 0.15], [0.12, 0.14, 0.2], FRAME, mode="sub", rotate=[-38, 0, 0])]))
    w += [cube("sill_board", [0, 0.62, 0.035], [2.75, 0.09, 0.28], TRIM, round=0.05),
          cube("head_rail", [0, 2.17, 0.03], [2.75, 0.11, 0.25], TRIM, round=0.05),
          cube("cheek", [1.22, 1.39, 0.045], [0.08, 1.52, 0.21], FRAME, mirror="x"),
          cube("cheek_slot", [1.22, 1.39, 0.06], [0.1, 1.3, 0.045], FRAME, mode="sub", mirror="x")]
    # bars: 19 full and short alternating (oya-ko), pitch 0.12
    for i in range(19):
        bx = round(-1.08 + 0.12 * i, 3)
        y0 = 0.64 if i % 3 == 0 or i % 3 == 1 else 1.66
        w.append(cube(f"bar{i}", [bx, (y0 + 2.14) / 2, 0.115], [0.056, 2.14 - y0, 0.065], BAR))
    for i, y in enumerate((0.72, 1.1, 1.7, 2.06)):
        w.append(cube(f"nuki{i}", [0, y, 0.093], [2.4, 0.045, 0.03], FRAME))
    w.append(cube("hood", [0, 2.27, 0.07], [2.75, 0.04, 0.23], FRAME, rotate=[20, 0, 0]))
    for i in range(10):
        w.append(cube(f"hood_batten{i}", [round(-1.215 + 0.27 * i, 3), 2.292, 0.07], [0.05, 0.035, 0.23], TRIM, rotate=[20, 0, 0]))
    # sashigamoi lintel, short struts, top plate
    w += [cube("lintel", [0, 2.45, -0.045], [2.75, 0.24, 0.22], FRAME, round=0.04),
          cube("lintel_groove", [0, 2.375, 0.065], [2.75, 0.022, 0.03], BAR, mode="sub"),
          cube("panel", [0, 2.64, -0.11], [2.75, 0.18, 0.05], BACK),
          cube("strut", [0.45, 2.64, -0.07], [0.09, 0.18, 0.1], TRIM, mirror="x"),
          cube("plate", [0, 2.745, -0.05], [2.75, 0.11, 0.2], TRIM, round=0.04)]
    for px in (x - 0.05,):
        w.append(cube("peg", [px, 2.45, 0.075], [0.045, 0.045, 0.03], TRIM, mirror="x"))
    st = [cube("sill", [0, 0.09, 0], [2.75, 0.18, 0.35], ST, round=0.06)]
    for i, jx in enumerate((-0.6, 0.55)):
        st.append(cube(f"joint{i}", [jx, 0.09, 0], [0.018, 0.25, 0.4], "#7c7971", mode="sub"))
    return module(W, [("Wood", 0.75, FRAME, w), ("Stone", 0.9, ST, st)])


def rrect(n, cy, w, h, r, c, mode="sub"):
    """Rounded rectangle in the wall plane, cut through, with sharp reveal edges."""
    kids = [cube("h", [0, cy, 0], [w, h - 2 * r, 1], c), cube("v", [0, cy, 0], [w - 2 * r, h, 1], c)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = [sx * (w / 2 - r), cy + sy * (h / 2 - r)]
            kids.append(rod(f"c{sx}{sy}", p + [-0.5], p + [0.5], r, c))
    return group(n, kids, mode=mode)


def slab(n, cy, w, h, r, z0, z1, c, mode="add"):
    g = rrect(n, cy, w, h, r, c, mode)
    g["children"].append(cube("z", [0, cy, (z0 + z1) / 2], [w + 1, h + 1, z1 - z0], c, mode="intersect"))
    return g


def mushikomado():
    W, PL, PL2, PL3, WOOD, WOOD2 = 2.7, "#d6cab0", "#e3d9c2", "#c4b598", "#80583a", "#9a704a"
    cy, ww, wh = 0.93, 1.9, 0.74
    p = [cube("wall", [0, 0.92, 0], [2.8, 1.5, 0.26], PL),
         slab("frame", cy, ww + 0.36, wh + 0.36, 0.34, -0.15, 0.15, PL2),
         slab("step", cy, ww + 0.16, wh + 0.16, 0.25, 0.095, 0.3, PL3, "sub"),
         slab("step_back", cy, ww + 0.16, wh + 0.16, 0.25, -0.3, -0.095, PL3, "sub"),
         rrect("opening", cy, ww, wh, 0.2, PL3)]
    for i in range(9):  # plastered bars, gap about one bar wide
        p.append(cube(f"bar{i}", [round(-0.76 + 0.19 * i, 3), cy, 0.02], [0.09, wh + 0.02, 0.11], PL2))
    p += [cube("cornice", [0, 1.565, 0], [2.8, 0.07, 0.31], PL2),
          cube("cornice2", [0, 1.625, 0], [2.8, 0.06, 0.36], PL2)]
    w = [cube("base_beam", [0, 0.1, 0], [2.8, 0.2, 0.32], WOOD, round=0.04),
         cube("base_groove", [0, 0.075, 0.16], [2.8, 0.022, 0.03], WOOD2, mode="sub"),
         cube("drip", [0, 0.215, 0], [2.8, 0.035, 0.34], WOOD2),
         cube("keta", [0, 1.73, 0], [2.8, 0.15, 0.24], WOOD, round=0.05)]
    for i in range(6):
        ax = -1.125 + 0.45 * i
        w.append(cube(f"arm{i}", [ax, 1.69, 0], [0.1, 0.08, 0.44], WOOD2))
    return module(W, [("Plaster", 0.9, PL, p), ("Wood", 0.75, WOOD, w)])


if __name__ == "__main__":
    for name, make in (("wall_board_fence", board_fence), ("wall_koshi", koshi), ("wall_mushikomado", mushikomado)):
        (ROOT / "japanese/architecture/walls" / name / "candidates/c01.json").write_text(json.dumps(make(), indent=1))
