"""Medieval batch 2: curtain wall, timber-framed wall, jettied storey."""
import math
from med_lib import *

PL, GL = "#d8cfb8", "#5f7a80"


def curtain():
    w = [cube("wall", [0, 2.0, 0], [4.0, 4.0, 1.1], ST, round=0.005), *ashlar("f", -2, 2, 1.1, 3.75, 0.55, ST, 0.4, 0.9), *ashlar("b", -2, 2, 0, 3.75, -0.55, ST, 0.4, 0.9),
         cube("batter", [0, 0.45, 0.62], [4.0, 1.25, 0.5], ST2, rotate=[-14, 0, 0], round=0.01), cube("batter_fill", [0, 0.45, 0.5], [4.0, 0.9, 0.3], ST, round=0.01),
         cube("under", [0, -0.5, 0], [4.4, 1.0, 3], ST, mode="sub", round=0),
         cube("batter_cope", [0, 1.07, 0.6], [4.0, 0.14, 0.3], ST3, round=0.45), cube("foot", [0, 0.09, 0.86], [4.0, 0.18, 0.34], ST2, round=0.15)]
    for y in (0.4, 0.75):
        w.append(cube(f"bj{int(y * 100)}", [0, y, 0.62 + (0.6 - y) * 0.25], [4.2, 0.028, 0.14], ST2, mode="sub", round=0))
    for i in range(8):
        x = -1.75 + 0.5 * i
        w += [cube(f"clo{i}", [x, 3.62, 0.62], [0.2, 0.28, 0.24], DK, round=0.3), cube(f"chi{i}", [x, 3.88, 0.72], [0.22, 0.28, 0.44], ST2, round=0.25)]
    w += [cube("course", [0, 4.1, 0.72], [4.0, 0.18, 0.56], ST3, round=0.2), cube("walk", [0, 4.08, -0.05], [4.0, 0.16, 1.2], ST, round=0.05),
          cube("breast", [0, 4.5, 0.72], [4.0, 0.7, 0.42], ST, round=0.01), cube("kerb_back", [0, 4.24, -0.55], [4.0, 0.2, 0.18], ST2, round=0.2)]
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        w += [cube(f"merlon{i}", [x, 5.15, 0.72], [0.68, 0.65, 0.42], ST, round=0.01), cube(f"cope{i}", [x, 5.52, 0.72], [0.78, 0.16, 0.56], ST3, round=0.4),
              cube(f"slit{i}", [x, 5.12, 0.72], [0.09, 0.42, 0.8], "#3a362f", mode="sub", round=0), cube(f"slit_c{i}", [x, 5.18, 0.72], [0.24, 0.09, 0.8], "#3a362f", mode="sub", round=0)]
    for x in (-1.0, 0.0, 1.0):
        w.append(cube(f"sillc{int(x * 10)}", [x, 4.87, 0.72], [0.36, 0.1, 0.52], ST3, round=0.4))
    for x in (-1.0, 1.0):
        k = int(x > 0)
        w += [cube(f"put{k}", [x, 2.55, 0.6], [0.2, 0.2, 0.2], "#3a362f", mode="sub", round=0.02)]
    wood = [cube(f"plank{i}", [round(-1.75 + 0.5 * i, 2), 4.18, -0.12], [0.47, 0.07, 0.86], OAK if i % 2 else OAK2, round=0.2) for i in range(8)]
    return {"layers": [layer("Stone", w, 0.9), layer("Wood", wood, 0.7)]}


def timber_bay(prefix, y0, z, h=3.0, window=True):
    """Posts, rails, braces and pegs of one 3 m bay whose face is at z; returns (wood, plaster)."""
    wood, pl = [], []
    mid = y0 + h * 0.5
    for x in (-1.39, 0.0, 1.39):
        k = int(x * 10) + 20
        wood.append(cube(f"{prefix}post{k}", [x, y0 + h / 2, z - 0.13], [0.22 if x else 0.18, h, 0.28], OAK, round=0.12))
    for j, (y, t) in enumerate(((y0 + 0.11, 0.22), (mid, 0.16), (y0 + h - 0.11, 0.22))):
        wood.append(cube(f"{prefix}rail{j}", [0, y, z - 0.12], [3.0, t, 0.27], OAK2, round=0.12))
    for x in (-1.39, 0.0, 1.39):
        for y in (y0 + 0.11, mid, y0 + h - 0.11):
            wood.append(rod(f"{prefix}peg{int(x * 10) + 20}_{int(y * 100)}", [x, y, z - 0.05], [x, y, z + 0.045], 0.035, OAK3, round=0.4))
    for side in (-1, 1):
        k = int(side > 0)
        # curved braces in the lower panels
        wood.append(spline(f"{prefix}brace{k}", [[side * 1.3, y0 + 0.85, z - 0.09, 0.075], [side * 0.85, y0 + 0.66, z - 0.09, 0.085], [side * 0.45, y0 + 0.4, z - 0.09, 0.085], [side * 0.26, y0 + 0.18, z - 0.09, 0.075]], OAK, blend=0.02))
        if not window:
            wood.append(spline(f"{prefix}up{k}", [[side * 0.08, mid + 0.6, z - 0.09, 0.075], [side * 0.5, mid + 0.85, z - 0.09, 0.085], [side * 0.9, mid + 1.1, z - 0.09, 0.085], [side * 1.02, mid + 1.36, z - 0.09, 0.075]], OAK, blend=0.02))
        pl.append(cube(f"{prefix}pl_lo{k}", [side * 0.69, y0 + h * 0.27, z - 0.16], [1.24, h * 0.46, 0.18], PL, round=0.02))
        pl.append(cube(f"{prefix}pl_hi{k}", [side * 0.69, y0 + h * 0.73, z - 0.16], [1.24, h * 0.46, 0.18], PL, round=0.02))
    return wood, pl


def frame_wall():
    wood, pl = timber_bay("g", 0.45, 0.15, 2.65, window=False)
    st = [cube("foot", [0, 0.22, 0], [3.0, 0.45, 0.44], ST, round=0.04), cube("foot_cap", [0, 0.44, 0], [3.0, 0.09, 0.5], ST3, round=0.45),
          *ashlar("f", -1.5, 1.5, 0.0, 0.4, 0.22, ST, 0.2, 0.55)]
    wood += [cube("plate", [0, 3.16, 0.02], [3.0, 0.14, 0.4], OAK2, round=0.2)]
    for i in range(6):
        wood.append(cube(f"joist{i}", [round(-1.25 + 0.5 * i, 2), 3.17, 0.22], [0.16, 0.14, 0.14], OAK3, round=0.2))
    return {"layers": [layer("Wood", wood, 0.75), layer("Plaster", pl, 0.95), layer("Stone", st, 0.9)]}


def jettied():
    wood, pl = timber_bay("u", 0.95, 0.5, 2.5, window=True)
    for w_ in pl:
        pass
    win_w, win_h, y = 1.7, 0.92, 2.6
    cut = cube("win_cut", [0, y, 0.35], [win_w, win_h, 1.0], PL, mode="sub", round=0)
    pl.append(cut)
    wood += [cube("win_cut_w", [0, y, 0.5], [win_w - 0.02, win_h - 0.02, 0.5], OAK, mode="sub", round=0),
             cube("win_head", [0, y + win_h / 2 + 0.03, 0.45], [win_w + 0.2, 0.12, 0.28], OAK3, round=0.2),
             cube("win_sill", [0, y - win_h / 2 - 0.03, 0.47], [win_w + 0.26, 0.12, 0.34], OAK2, round=0.25)]
    for x in (-0.85, -0.28, 0.28, 0.85):
        wood.append(cube(f"mull{int(x * 100)}", [x, y, 0.43], [0.09, win_h, 0.16], OAK2, round=0.2))
    wood.append(cube("transom", [0, y + 0.16, 0.42], [win_w, 0.07, 0.11], OAK2, round=0.2))
    wood += [cube("bressummer", [0, 0.88, 0.4], [3.04, 0.22, 0.3], OAK3, round=0.15), cube("bress_mould", [0, 0.76, 0.42], [3.0, 0.07, 0.26], OAK2, round=0.45),
             cube("lower_plate", [0, 0.6, -0.12], [3.0, 0.2, 0.3], OAK, round=0.1), cube("top_plate", [0, 3.52, 0.34], [3.1, 0.16, 0.5], OAK3, round=0.2)]
    for i in range(7):
        x = round(-1.32 + 0.44 * i, 2)
        wood.append(cube(f"joist{i}", [x, 0.72, 0.2], [0.14, 0.16, 0.72], OAK, round=0.2))
    for x in (-1.39, 0.0, 1.39):  # posts below with curved brackets carrying the jetty
        k = int(x * 10) + 20
        wood += [cube(f"lpost{k}", [x, 0.1, -0.12], [0.22, 1.3, 0.3], OAK, round=0.12),
                 spline(f"bracket{k}", [[x, -0.35, 0.02, 0.085], [x, 0.0, 0.1, 0.1], [x, 0.35, 0.22, 0.095], [x, 0.62, 0.45, 0.085]], OAK2, blend=0.03),
                 cube(f"bcap{k}", [x, 0.66, 0.42], [0.24, 0.1, 0.22], OAK3, round=0.3), ball(f"drop{k}", [x, -0.42, 0.04], [0.16, 0.16, 0.14], OAK3)]
    pl.append(cube("lower_fill", [0, 0.1, -0.18], [2.8, 1.2, 0.12], PL, round=0.02))
    glass = [cube("pane", [0, y, 0.37], [win_w, win_h, 0.06], GL, round=0.02)]
    for i in range(-5, 6):
        for d in (-1, 1):
            glass.append(cube(f"lead{i}_{d}", [round(i * 0.17, 3), y, 0.405], [0.014, 1.5, 0.02], "#2f3436", rotate=[0, 0, 40 * d], round=0))
    glass.append(cube("lead_clip", [0, y, 0.4], [win_w, win_h, 0.2], "#2f3436", mode="intersect", round=0))
    return {"layers": [layer("Wood", wood, 0.75), layer("Plaster", pl, 0.95), layer("Glass", [group("leaded", glass)], 0.2)]}


if __name__ == "__main__":
    run({"architecture/walls/wall_ashlar": curtain, "architecture/walls/wall_timber_frame": frame_wall, "architecture/walls/wall_jettied": jettied})
