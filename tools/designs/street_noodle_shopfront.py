"""Cyberpunk street: noodle shop front, arcade entry, overpass pier. python tools/designs/street_noodle_shopfront.py [id ...]"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1]), str(here.parent)]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
BASE = ROOT / "cyberpunk/architecture/street"
CON, CON2, ST, ST2, TEAL, CREAM, PLY, ORG, DK = "#c4c1b6", "#a9a69b", "#a5b0b8", "#7f8a93", "#3f9d98", "#efe6cc", "#d6b27c", "#ee7b1d", "#16191c"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.006)
    return _cube(n, at, size, col, **k)


rod = _rod


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.1)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(W, H, D, layers):
    out = []
    for name, rough, met, shapes in layers:
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, D], "#888888", mode="intersect", round=0)]
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def rng(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def stripes(tag, x, y, z, s, w, h, metal, acc, depth=0.03):
    """orange plate in a recess of the metal (or any layer list), black hazard stripes cut into it"""
    zf = s * z
    metal.append(c(f"{tag}rec", [x, y, zf], [w, h, depth * 2], DK, mode="sub", round=0))
    acc.append(c(f"{tag}pl", [x, y, zf - s * (depth - 0.01)], [w - 0.004, h - 0.004, 0.02], ORG, round=0))
    n = int(w / 0.09)
    acc.append(c(f"{tag}st", [x - (n - 1) * 0.045, y, zf - s * (depth - 0.01) + s * 0.006], [0.04, h * 1.5, 0.02], DK, mode="sub", round=0,
                 rotate=[0, 0, 45], repeat={"linear": [n, 1, 1], "steps": [0.09, 0, 0]}))


def bolts(tag, xs, ys, z, s, col, r=0.016, h=0.02):
    return [rod(f"{tag}{i}_{j}", [x, y, s * z], [x, y, s * (z + h)], r, col, round=0) for i, x in enumerate(xs) for j, y in enumerate(ys)]


def noodle():
    W, H, D = 3.0, 3.2, 1.2
    con, met, ply, pla, acc = [], [], [], [], []
    # --- concrete: floor, rear wall, piers, lintel
    con += [c("floor", [0, 0.07, 0], [W, 0.14, D], CON2),
            c("back", [0, 1.6, -0.525], [W, 3.2, 0.15], CON),
            c("curb", [0, 0.2, -0.38], [W, 0.12, 0.2], CON2)]
    for s in (-1, 1):
        con.append(c(f"pier{s}", [s * 1.325, 1.5, -0.1], [0.35, 3.0, 1.0], CON, round=0.01))
    con.append(c("lintel", [0, 2.7, -0.1], [W, 0.5, 1.0], CON, round=0.01))
    # cuts (after the adds): panel recesses, weep slots, joints, flue bore, drain slots, nosing
    for s in (-1, 1):
        con += [c(f"pnl{s}", [s * 1.325, 1.3, 0.4], [0.2, 1.55, 0.06], CON, mode="sub", round=0),
                c(f"pnlb{s}", [s * 1.325, 1.3, -0.6], [0.2, 1.55, 0.06], CON, mode="sub", round=0)]
        for k, y in enumerate((0.45, 0.65)):
            con.append(c(f"weep{s}{k}", [s * 1.325, y, 0.4], [0.2, 0.035, 0.05], CON, mode="sub", round=0))
        for k, y in enumerate((2.1, 2.25)):
            con.append(c(f"slot{s}{k}", [s * 1.325, y, 0.4], [0.2, 0.03, 0.05], CON, mode="sub", round=0))
        con.append(c(f"inner{s}", [s * 1.15, 1.6, -0.1], [0.04, 1.8, 0.7], CON, mode="sub", round=0))
        con.append(c(f"slotfloor{s}", [s * 0.9, 0.14, 0.52], [0.5, 0.04, 0.035], CON, mode="sub", round=0))
    for k, y in enumerate((0.9, 1.4, 1.9, 2.4)):  # bed joints on the lintel/back face and pier fronts
        con.append(c(f"bed{k}", [0, 2.7 + (k - 1.5) * 0.11, 0.4], [W, 0.022, 0.05], CON, mode="sub", round=0))
    con += [c("lbore", [0.8, 2.7, -0.2], [0.36, 0.7, 0.36], CON, mode="sub", round=0),
            c("niche_a", [-0.7, 1.7, -0.6], [0.7, 0.9, 0.05], CON, mode="sub", round=0),
            c("niche_b", [0.1, 1.7, -0.6], [0.7, 0.9, 0.05], CON, mode="sub", round=0),
            c("nose", [0, 0.07, 0.6], [W, 0.025, 0.04], CON, mode="sub", round=0)]
    for i, x in enumerate(rng(-1.0, 1.0, 5)):
        con.append(c(f"drain{i}", [x, 0.14, 0.45], [0.26, 0.04, 0.035], CON, mode="sub", round=0))
    stripes("hz_floor", 0.0, 0.07, 0.6, 1, 2.2, 0.09, con, acc, 0.025)
    # --- metal: counter frame, hood, flue, sign frame, shutter box, stools
    for sx in (-1, 1):
        for z in (-0.05, 0.3):
            met.append(c(f"leg{sx}{z}", [sx * 1.08, 0.54, z], [0.07, 0.8, 0.07], ST, round=0.004))
    met += [c("rail_lo", [0, 0.2, 0.3], [2.23, 0.07, 0.07], ST, round=0.004),
            c("rail_hi", [0, 0.9, 0.3], [2.23, 0.07, 0.07], ST, round=0.004),
            c("rail_bk", [0, 0.9, -0.05], [2.23, 0.07, 0.07], ST, round=0.004),
            c("rail_bklo", [0, 0.2, -0.05], [2.23, 0.07, 0.07], ST, round=0.004),
            c("cross", [0, 0.55, -0.05], [2.2, 0.04, 0.04], ST2, round=0.004)]
    for x in (-0.55, 0.0, 0.55):
        met.append(c(f"mid{x}", [x, 0.55, 0.3], [0.05, 0.7, 0.05], ST2, round=0.004))
    # hood: open-bottom steel box with front louvre slots, sitting against the rear wall
    met += [c("hood", [0, 2.0, -0.12], [1.8, 0.5, 0.66], ST, round=0.01),
            c("hood_lip", [0, 1.745, 0.24], [1.8, 0.06, 0.06], ST2, round=0.004),
            c("duct", [0.8, 2.52, -0.2], [0.3, 0.6, 0.3], ST, round=0.01),
            rod("flue", [0.8, 2.6, -0.2], [0.8, 3.2, -0.2], 0.15, ST2, round=0.01),
            rod("flue_ring", [0.8, 3.0, -0.2], [0.8, 3.06, -0.2], 0.17, ST, round=0.004),
            rod("flue_ring2", [0.8, 3.14, -0.2], [0.8, 3.2, -0.2], 0.17, ST, round=0.004)]
    met += bolts("hbolt", rng(-0.8, 0.8, 5), [1.78, 2.2], 0.21, 1, ST2)
    # sign frame (thick), brackets
    fy, fh = 2.7, 0.44
    met += [c("fr_t", [0, fy + fh / 2 - 0.05, 0.48], [2.8, 0.1, 0.16], ST, round=0.006),
            c("fr_b", [0, fy - fh / 2 + 0.05, 0.48], [2.8, 0.1, 0.16], ST, round=0.006),
            c("fr_l", [-1.35, fy, 0.48], [0.1, fh, 0.16], ST, round=0.006),
            c("fr_r", [1.35, fy, 0.48], [0.1, fh, 0.16], ST, round=0.006),
            c("fr_m", [0.0, fy, 0.48], [0.07, fh - 0.1, 0.16], ST, round=0.006)]
    met += bolts("frb", [-1.35, 1.35], [fy - 0.15, fy + 0.15], 0.56, 1, ST2)
    met += bolts("frm", [-1.1, -0.4, 0.4, 1.1], [fy + 0.17, fy - 0.17], 0.56, 1, ST2)
    # shutter box on top, with louvres and a hazard recess
    met.append(c("box", [0, 3.075, -0.05], [W, 0.25, 1.1], ST, round=0.008))
    for i in range(9):
        met.append(c(f"louv{i}", [-1.2 + 0.3 * i, 3.075, 0.5], [0.2, 0.06, 0.05], ST, mode="sub", round=0))
    met += [c("boxjoint", [0, 3.075, 0.5], [W, 0.012, 0.05], ST, mode="sub", round=0),
            c("fbore", [0.8, 3.075, -0.2], [0.32, 0.4, 0.32], ST, mode="sub", round=0)]
    met += [rod("flue2", [0.8, 3.0, -0.2], [0.8, 3.2, -0.2], 0.15, ST2, round=0.01)]
    # hood interior and front cut after adds
    met += [c("hood_in", [0, 1.95, -0.06], [1.62, 0.42, 0.58], ST, mode="sub", round=0),
            c("hood_back_vent", [0, 2.0, -0.45], [1.0, 0.2, 0.05], ST, mode="sub", round=0)]
    for i in range(7):
        met.append(c(f"hvent{i}", [-0.6 + 0.2 * i, 2.02, 0.23], [0.1, 0.3, 0.05], ST, mode="sub", round=0))
    stripes("hz_box", -0.7, 3.075, 0.55, 1, 0.9, 0.12, met, acc, 0.03)
    stripes("hz_boxb", 0.0, 3.075, -0.6, -1, 1.4, 0.12, met, acc, 0.03)
    # stools: base disc, post, ring (metal)
    for i, x in enumerate((-0.6, 0.0, 0.6)):
        met += [rod(f"sbase{i}", [x, 0.14, 0.45], [x, 0.18, 0.45], 0.12, ST2, round=0),
                rod(f"spost{i}", [x, 0.18, 0.45], [x, 0.42, 0.45], 0.04, ST, round=0),
                rod(f"sring{i}", [x, 0.27, 0.45], [x, 0.3, 0.45], 0.075, ST2, round=0)]
        pla += [rod(f"seat{i}", [x, 0.42, 0.45], [x, 0.5, 0.45], 0.14, TEAL, round=0.02),
                rod(f"seatc{i}", [x, 0.5, 0.45], [x, 0.51, 0.45], 0.1, CREAM, round=0)]
        pla.append(rod(f"seatg{i}", [x, 0.505, 0.45], [x, 0.52, 0.45], 0.05, TEAL, mode="sub", round=0))
    for i, x in enumerate((-0.55, 0.15)):
        met += [rod(f"pot{i}", [x, 0.8, 0.1], [x, 1.06, 0.1], 0.155, ST2, round=0.004),
                rod(f"potin{i}", [x, 0.95, 0.1], [x, 1.08, 0.1], 0.125, ST2, mode="sub", round=0)]
    # --- wood: plywood counter top (recessed wells), shelves behind
    ply += [c("top", [0, 0.99, 0.15], [2.3, 0.06, 0.62], PLY, round=0.008),
            c("lip", [0, 0.99, 0.46], [2.3, 0.07, 0.03], "#b88f58", round=0.004),
            c("shelf1", [0, 1.35, -0.4], [2.3, 0.05, 0.22], PLY, round=0.006),
            c("shelf2", [0, 2.0, -0.42], [0.5, 0.05, 0.18], PLY, round=0.006)]
    for i, x in enumerate((-0.55, 0.15)):
        ply.append(rod(f"well{i}", [x, 0.96, 0.1], [x, 1.03, 0.1], 0.17, DK, mode="sub", round=0))
    for k in range(5):
        ply.append(c(f"plank{k}", [0, 0.99, -0.06 + 0.13 * k], [2.32, 0.02, 0.012], PLY, mode="sub", round=0))
    for sx in (-1, 1):
        ply.append(c(f"sup{sx}", [sx * 1.0, 1.15, -0.4], [0.05, 0.2, 0.2], "#b88f58", round=0.004))
    # --- plastic: cream sign panel with cut glyph bars, teal counter front panels
    pla += [c("sign", [-0.67, fy, 0.43], [1.2, fh - 0.1, 0.06], CREAM, round=0.004),
            c("sign2", [0.67, fy, 0.43], [1.2, fh - 0.1, 0.06], CREAM, round=0.004)]
    for i, x in enumerate((-1.05, -0.9, -0.7, -0.5, -0.3)):
        pla.append(c(f"gl{i}", [x, fy, 0.47], [0.05, 0.22 if i % 2 else 0.28, 0.04], TEAL, mode="sub", round=0))
    for i, x in enumerate((0.3, 0.5, 0.7, 0.9, 1.05)):
        pla.append(c(f"gr{i}", [x, fy, 0.47], [0.2 if i % 2 else 0.07, 0.07 if i % 2 else 0.24, 0.04], TEAL, mode="sub", round=0))
    for i, x in enumerate((-0.82, -0.28, 0.28, 0.82)):
        pla.append(c(f"cp{i}", [x, 0.55, 0.325], [0.5, 0.62, 0.03], TEAL, round=0.004))
    for i, x in enumerate((-0.82, -0.28, 0.28, 0.82)):
        for k in range(3):
            pla.append(c(f"cps{i}{k}", [x, 0.4 + 0.12 * k, 0.34], [0.34, 0.035, 0.04], TEAL, mode="sub", round=0))
    layers = [("Concrete", 0.9, 0.0, con), ("Metal", 0.45, 0.9, met), ("Wood", 0.75, 0.0, ply), ("Plastic", 0.4, 0.0, pla), ("Accent", 0.5, 0.0, acc)]
    return module(W, H, D, layers)


def arcade():
    W, H, D = 3.0, 3.5, 1.0
    con, met, pla, acc = [], [], [], []
    con += [c("floor", [0, 0.06, 0], [W, 0.12, D], CON2),
            c("wallL", [-1.15, 1.75, -0.06], [0.7, 3.5, 0.88], CON, round=0.01),
            c("wallR", [1.15, 1.75, -0.06], [0.7, 3.5, 0.88], CON, round=0.01),
            c("header", [0, 3.0, -0.06], [W, 1.0, 0.88], CON, round=0.01)]
    for s in (-1, 1):  # heavy ribs on the portal front, set into the pier corners
        con += [c(f"rib{s}", [s * 1.0, 1.6, 0.44], [0.2, 3.2, 0.12], CON2, round=0.008),
                c(f"ribo{s}", [s * 1.4, 1.6, 0.44], [0.2, 3.2, 0.12], CON2, round=0.008),
                c(f"ribf{s}", [s * 1.2, 0.15, 0.44], [0.6, 0.2, 0.12], CON2, round=0.008),
                c(f"ribt{s}", [s * 1.2, 2.48, 0.44], [0.6, 0.12, 0.12], CON2, round=0.008)]
    con += [c("beam", [0, 2.55, 0.44], [W, 0.18, 0.12], CON2, round=0.008), c("beam_t", [0, 3.46, 0.44], [W, 0.08, 0.12], CON2, round=0.008)]
    # opening (door recess at the back), sign recess, coffers, panel recesses
    con += [c("open", [0, 1.18, 0.0], [1.6, 2.12, 1.2], CON, mode="sub", round=0),
            c("sign_rec", [0, 3.0, 0.5], [2.4, 0.74, 0.14], CON, mode="sub", round=0),
            c("soffit1", [0, 2.24, 0.25], [1.7, 0.03, 0.4], CON, mode="sub", round=0)]
    for k in range(3):
        con.append(c(f"coffer{k}", [-0.55 + 0.55 * k, 2.23, 0.15], [0.36, 0.05, 0.4], CON, mode="sub", round=0))
        con.append(c(f"jointh{k}", [0, 0.9 + 0.7 * k, 0.5], [W, 0.02, 0.05], CON, mode="sub", round=0))
    for s in (-1, 1):
        for k, y in enumerate((0.55, 1.2, 1.85)):
            con.append(c(f"pnl{s}{k}", [s * 1.2, y, 0.5], [0.4, 0.45, 0.04], CON2, mode="sub", round=0))
        con += [c(f"pnlb{s}", [s * 1.2, 1.6, -0.5], [0.46, 2.2, 0.05], CON, mode="sub", round=0),
                c(f"slit{s}", [s * 1.0, 0.5, 0.5], [0.04, 0.4, 0.04], CON2, mode="sub", round=0)]
    stripes("hz_f", 0.0, 0.06, 0.5, 1, 1.6, 0.08, con, acc, 0.025)
    con += [c("nose", [0, 0.06, 0.5], [W, 0.02, 0.04], CON, mode="sub", round=0)]
    # metal: door frame and leaves in the recess, sign frame, bollards
    met += [c("df_t", [0, 2.14, -0.02], [1.7, 0.1, 0.5], ST, round=0.006),
            c("df_l", [-0.8, 1.1, -0.02], [0.1, 2.1, 0.5], ST, round=0.006),
            c("df_r", [0.8, 1.1, -0.02], [0.1, 2.1, 0.5], ST, round=0.006),
            c("thresh", [0, 0.14, 0.0], [1.5, 0.04, 0.5], ST2, round=0.004)]
    for s in (-1, 1):
        met += [c(f"leaf{s}", [s * 0.37, 1.1, -0.1], [0.72, 1.9, 0.1], ST, round=0.008),
                c(f"bar{s}", [s * 0.1, 1.05, -0.03], [0.04, 0.5, 0.04], ST2, round=0.004),
                c(f"kick{s}", [s * 0.37, 0.28, -0.03], [0.66, 0.2, 0.03], ST2, round=0.004)]
        met += bolts(f"lb{s}", [s * 0.37 - 0.27, s * 0.37 + 0.27], [0.4, 0.7, 1.7, 1.95], -0.05, 1, ST2, 0.014, 0.02)
        met += [c(f"lw{s}", [s * 0.37, 1.45, 0.0], [0.42, 0.55, 0.2], ST, mode="sub", round=0),
                c(f"lw2{s}", [s * 0.37, 0.95, -0.1], [0.5, 0.05, 0.2], ST, mode="sub", round=0)]
        pla.append(c(f"glass{s}", [s * 0.37, 1.45, -0.1], [0.46, 0.6, 0.04], TEAL, round=0.004))
    met += [c("sf_t", [0, 3.3, 0.45], [2.5, 0.1, 0.12], ST, round=0.006),
            c("sf_b", [0, 2.7, 0.45], [2.5, 0.1, 0.12], ST, round=0.006),
            c("sf_l", [-1.2, 3.0, 0.45], [0.1, 0.7, 0.12], ST, round=0.006),
            c("sf_r", [1.2, 3.0, 0.45], [0.1, 0.7, 0.12], ST, round=0.006),
            c("sf_m", [-0.4, 3.0, 0.45], [0.06, 0.5, 0.12], ST, round=0.006),
            c("sf_m2", [0.4, 3.0, 0.45], [0.06, 0.5, 0.12], ST, round=0.006)]
    met += bolts("sfb", [-1.2, 1.2], [2.7, 3.3], 0.51, 1, ST2)
    for s in (-1, 1):  # bollards: post with domed cap, cut band, base plate
        x = s * 0.55
        met += [rod(f"bol{s}", [x, 0.12, 0.38], [x, 0.9, 0.38], 0.09, ST, round=0.01),
                rod(f"bcap{s}", [x, 0.9, 0.38], [x, 0.94, 0.38], 0.1, ST2, round=0.02),
                rod(f"bbase{s}", [x, 0.12, 0.38], [x, 0.16, 0.38], 0.14, ST2, round=0.004)]
        met += [rod(f"bband{s}", [x, 0.55, 0.38], [x, 0.78, 0.38], 0.1, ST, mode="sub", round=0)]
        acc += [rod(f"bacc{s}", [x, 0.58, 0.38], [x, 0.75, 0.38], 0.094, ORG, round=0)]
        acc += [c(f"bst{s}{k}", [x, 0.665, 0.38], [0.05, 0.4, 0.4], DK, mode="sub", rotate=[0, 0, 0], round=0) for k in range(0)]
        for k in range(4):
            acc.append(rod(f"bsl{s}{k}", [x + 0.12 * (1 if k % 2 else -1) * 0, 0.6 + 0.04 * k, 0.38], [x, 0.62 + 0.04 * k, 0.38], 0.101, DK, mode="sub", round=0))
    # plastic: sign panel with cut glyph slots
    pla.append(c("sign", [0, 3.0, 0.44], [2.3, 0.64, 0.08], CREAM, round=0.004))
    for i, x in enumerate(rng(-0.95, 0.95, 8)):
        if abs(x) > 0.03 and abs(abs(x) - 0.4) > 0.05:
            pla.append(c(f"gl{i}", [x, 3.0, 0.48], [0.07, 0.2 + 0.1 * (i % 3 == 0), 0.04], TEAL, mode="sub", round=0))
    pla += [c("siding", [0, 3.0, 0.4], [2.3, 0.64, 0.02], TEAL, mode="sub", round=0)] if False else []
    layers = [("Concrete", 0.9, 0.0, con), ("Metal", 0.45, 0.9, met), ("Plastic", 0.4, 0.0, pla), ("Accent", 0.5, 0.0, acc)]
    return module(W, H, D, layers)


def pier():
    W, H, D = 3.0, 6.1, 1.5
    con, met, acc = [], [], []
    con += [c("foot", [0, 0.2, 0], [2.4, 0.4, 1.5], CON2, round=0.01),
            c("shaft", [0, 2.7, 0], [1.4, 4.6, 1.2], CON, round=0.01)]
    # flared capital: block with two big chamfer cuts, then a top slab
    cap = c("cap", [0, 5.2, 0], [3.0, 1.2, 1.46], CON, round=0.01)
    con.append(cap)
    con.append(c("slab", [0, 5.85, 0], [3.0, 0.3, 1.5], CON2, round=0.008))
    for s in (-1, 1):
        con.append(c(f"flare{s}", [s * 1.88, 4.35, 0], [1.4, 1.4, 2.0], CON, rotate=[0, 0, s * 45], mode="sub", round=0))
        con.append(c(f"ribs{s}", [s * 0.38, 2.7, 0.64], [0.2, 4.3, 0.12], CON2, round=0.006))
        con.append(c(f"ribb{s}", [s * 0.38, 2.7, -0.64], [0.2, 4.3, 0.12], CON2, round=0.006))
        con.append(c(f"ribcap{s}", [s * 0.38, 4.4, 0.64], [0.28, 0.12, 0.14], CON2, round=0.006))
    # cuts: formwork joints on every face, tie-hole rows, recessed panels, drip groove
    for k, y in enumerate((1.3, 2.4, 3.5)):
        con += [c(f"form{k}", [0, y, 0.0], [1.5, 0.025, 1.3], CON, mode="sub", round=0)]
    for k, y in enumerate((0.95, 1.85, 2.75, 3.65)):
        for sx in (-0.7, 0.7):
            con += [rod(f"tie{k}{sx}", [sx * 0.8, y, 0.55], [sx * 0.8, y, 0.65], 0.03, CON, mode="sub", round=0),
                    rod(f"tieb{k}{sx}", [sx * 0.8, y, -0.55], [sx * 0.8, y, -0.65], 0.03, CON, mode="sub", round=0)]
        con += [rod(f"tiex{k}", [0.65, y, -0.2], [0.75, y, -0.2], 0.03, CON, mode="sub", axis="x", round=0)] if False else []
    for s in (-1, 1):
        con += [c(f"panel{s}", [0.0, 1.9 + 0.2, s * 0.6], [0.44, 3.0, 0.06], CON, mode="sub", round=0),
                c(f"panelx{s}", [s * 0.7, 2.6, 0.0], [0.06, 3.2, 0.5], CON, mode="sub", round=0),
                c(f"drip{s}", [0, 4.45, s * 0.74], [1.5, 0.03, 0.05], CON, mode="sub", round=0)]
    for k, x in enumerate((-1.1, -0.55, 0, 0.55, 1.1)):
        con += [c(f"cutf{k}", [x, 5.2, 0.75], [0.05, 1.2, 0.05], CON, mode="sub", round=0),
                c(f"cutb{k}", [x, 5.2, -0.75], [0.05, 1.2, 0.05], CON, mode="sub", round=0)]
    for k, z in enumerate((-0.45, 0.0, 0.45)):
        con.append(c(f"slabj{k}", [0, 5.85, z], [3.0, 0.03, 0.03], CON, mode="sub", round=0))
    con += [c(f"anch{s}{z}", [s * 0.95, 0.4, z * 0.55], [0.14, 0.04, 0.14], CON, mode="sub", round=0) for s in (-1, 1) for z in (-1, 1)]
    # metal: bearing plates with bolts, plate pedestals, base plates, conduits with clamps and a junction box
    for s in (-1, 1):
        met += [c(f"bear{s}", [s * 0.8, 6.02, 0], [0.9, 0.08, 0.9], ST, round=0.004),
                c(f"bearb{s}", [s * 0.8, 5.998, 0], [1.0, 0.04, 1.0], ST2, round=0.004)]
        met += [rod(f"bb{s}{i}{j}", [s * 0.8 + dx, 6.06, dz], [s * 0.8 + dx, 6.1, dz], 0.04, ST2, round=0.006)
                for i, dx in enumerate((-0.32, 0.32)) for j, dz in enumerate((-0.32, 0.32))]
        met += [c(f"bpl{s}", [s * 0.95, 0.43, 0.0], [0.3, 0.06, 1.1], ST, round=0.004)]
        met += [rod(f"abolt{s}{z}", [s * 0.95, 0.43, z * 0.4], [s * 0.95, 0.5, z * 0.4], 0.035, ST2, round=0.004) for z in (-1, 1)]
        for z in (-1, 1):  # conduits up the front/back faces, clamps every metre
            x = s * 0.55
            met.append(rod(f"cond{s}{z}", [x, 0.4, z * 0.66], [x, 4.4, z * 0.66], 0.055, ST2, round=0.005))
            for k, y in enumerate((0.7, 1.7, 2.7, 3.7)):
                met.append(c(f"cl{s}{z}{k}", [x, y, z * 0.68], [0.16, 0.05, 0.12], ST, round=0.004))
    met += [c("jbox", [-0.55, 4.55, 0.7], [0.4, 0.34, 0.16], ST, round=0.006),
            c("jboxb", [0.55, 4.55, -0.7], [0.4, 0.34, 0.16], ST, round=0.006),
            rod("elbow_f", [0.0, 4.55, 0.7], [0.0, 4.55, 0.72], 0.01, ST, round=0)]
    met += [rod("chan", [-0.55, 4.4, 0.66], [-0.55, 4.45, 0.66], 0.1, ST, round=0)]
    met += [c(f"jv{k}", [-0.55 + (k - 1) * 0.1, 4.55, 0.79], [0.06, 0.2, 0.04], ST, mode="sub", round=0) for k in range(3)]
    met += [c("tray", [0, 4.2, 0.69], [0.8, 0.04, 0.1], ST, round=0.004)]
    # accent: rust-stained streaks under the plates (proud, with grooves), hazard on the foot
    for s in (-1, 1):
        for k, x in enumerate((-0.28, 0.0, 0.28)):
            acc.append(c(f"rust{s}{k}", [s * 0.8 + x, 5.55 - 0.1 * (k % 2), 0.742], [0.12, 0.7 - 0.2 * (k % 2), 0.018], "#a5532a", round=0.004))
            acc.append(c(f"rustb{s}{k}", [s * 0.8 + x, 5.55 - 0.1 * (k % 2), -0.742], [0.12, 0.7 - 0.2 * (k % 2), 0.018], "#a5532a", round=0.004))
    acc += [c(f"fz{k}", [0, 0.2, 0.0], [0.01, 0.01, 0.01], ORG, round=0) for k in range(0)]
    stripes("hz_foot", 0.0, 0.2, 0.75, 1, 1.8, 0.2, con, acc, 0.03)
    stripes("hz_footb", 0.0, 0.2, -0.75, -1, 1.8, 0.2, con, acc, 0.03)
    layers = [("Concrete", 0.9, 0.0, con), ("Metal", 0.5, 0.9, met), ("Accent", 0.7, 0.0, acc)]
    return module(W, H, D, layers)


if __name__ == "__main__":
    for i, f in (("street_noodle_shopfront", noodle), ("street_arcade_entry", arcade), ("street_overpass_pier", pier)):
        if len(sys.argv) > 1 and i not in sys.argv[1:]:
            continue
        d = BASE / i / "candidates"
        d.mkdir(exist_ok=True)
        (d / "c01.json").write_text(json.dumps(f(), indent=1))
