"""Japanese interior: engawa section, fusuma bay, shoji bay.
    python tools/designs/floor_engawa.py   -> writes candidates c01/c02 for all three"""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube, rod, layer
from render import ROOT

W = 1.82


def sharp(o):
    """Geode defaults to blend 0.02 and round 0.1."""
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    for k in o.get("children", []):
        sharp(k)
    return o


def module(layers):
    """Clip every layer flush to the module width so copies tile."""
    out = []
    for name, rough, color, shapes in layers:
        shapes = shapes + [cube("clip", [0, 2, 0], [W, 8, 4], color, mode="intersect")]
        out.append(layer(name, [sharp(s) for s in shapes], rough))
    return {"layers": out}


def engawa(cross=False):
    """cross=False: kure-en (boards along the house); True: kirime-en (short boards across)."""
    BOARD, BEAM, POST, DARK, ST = "#ad7d4f", "#90653f", "#9c7550", "#80603f", "#a19d93"
    w, s = [], []
    for z in (0.375, -0.375):
        k = "f" if z > 0 else "b"
        # engamachi (front) and the matching ledger at the house side
        w.append(cube(f"beam{k}", [0, 0.53, z + (0.015 if z > 0 else -0.015)], [2, 0.14, 0.12], BEAM, round=0.02))
        w.append(cube(f"nuki{k}", [0, 0.27, z], [2, 0.075, 0.045], BEAM))
        for i, x in enumerate((-0.455, 0.455)):
            w.append(cube(f"post{k}{i}", [x, 0.29, z], [0.11, 0.36, 0.11], POST, round=0.02))
            w.append(cube(f"wedge{k}{i}", [x + 0.08, 0.315, z], [0.06, 0.03, 0.035], DARK))
            s.append({"name": f"stone{k}{i}", "brush": "lathe", "at": [x, 0.065, z], "color": ST,
                      "profile": [[0.135, -0.065], [0.15, -0.025], [0.125, 0.035], [0.095, 0.06], [0.0, 0.065]]})
    # front beam shows the post tenons pinned through it
    for i, x in enumerate((-0.455, 0.455)):
        w.append(rod(f"peg{i}", [x, 0.52, 0.44], [x, 0.52, 0.458], 0.025, DARK))
    for i, x in enumerate((-0.455, 0.455)):
        w.append(cube(f"neda{i}", [x, 0.505, 0], [0.09, 0.09, 0.8], DARK))
    if cross:
        n, gap = 9, 0.014
        pitch = W / n
        for i in range(n):
            w.append(cube(f"board{i}", [-W / 2 + pitch * (i + 0.5), 0.575, 0], [pitch - gap, 0.055, 0.65], BOARD if i % 2 else "#b88a5a", round=0.02))
    else:
        n, gap = 4, 0.016
        pitch = 0.66 / n
        for i in range(n):
            w.append(cube(f"board{i}", [0, 0.575, -0.33 + pitch * (i + 0.5)], [2, 0.055, pitch - gap], BOARD if i % 2 else "#b88a5a", round=0.02))
    return module([("Wood", 0.45, BOARD, w), ("Stone", 0.9, ST, s)])


# bay: sill (shikii) 0..0.075, two tracks, head (kamoi) 1.84..1.94, wall strip to 2.2
TRACK, IN = 0.024, 0.85          # track offset in z, clear half opening
PW = (2 * IN + 0.055) / 2        # panel width: the meeting stiles overlap
BOT, TOP = 0.0565, 1.857         # panel ends, both inside the grooves


def carpentry(wood, wood2):
    w = [cube("post", [W / 2, 1.1, 0], [0.12, 2.2, 0.14], wood, mirror="x", round=0.02),
         cube("shikii", [0, 0.0375, 0], [2, 0.075, 0.134], wood2),
         cube("kamoi", [0, 1.89, 0], [2, 0.1, 0.134], wood2),
         cube("top", [0, 2.17, 0], [2, 0.06, 0.134], wood2)]
    for i, z in enumerate((TRACK, -TRACK)):  # posts stay whole: grooves stop at their faces
        w.append(cube(f"groove_s{i}", [0, 0.075, z], [2 * IN, 0.034, 0.042], "#76563a", mode="sub"))
        w.append(cube(f"groove_k{i}", [0, 1.84, z], [2 * IN, 0.052, 0.042], "#76563a", mode="sub"))
    return w


def panels():
    """(name, centre x, z, side of the post) : the right panel runs in the front track."""
    return (("r", IN - PW / 2, TRACK, 1), ("l", -IN + PW / 2, -TRACK, -1))


def fusuma(koshi=False):
    WOOD, WOOD2, LAC = "#96704a", "#a88258", "#8c4a35"
    PAPER, PAPER2, BRONZE = "#e3d9bf", "#8e9a93", "#a38f5c"
    w, p, m = carpentry(WOOD, WOOD2), [], []
    st, rail = 0.055, 0.06
    h = TOP - BOT
    for n, x, z, side in panels():
        for k in (-1, 1):
            w.append(cube(f"stile{n}{k + 1}", [x + k * (PW - st) / 2, BOT + h / 2, z], [st, h, 0.036], LAC, round=0.02))
        for j, y in enumerate((BOT + rail / 2, TOP - rail / 2)):
            w.append(cube(f"rail{n}{j}", [x, y, z], [PW - 2 * st + 0.004, rail, 0.0355], LAC))
        p.append(cube(f"paper{n}", [x, BOT + h / 2, z], [PW - 2 * st + 0.012, h - 2 * rail + 0.012, 0.018], PAPER))
        if koshi:  # koshibari: a second paper on the lower third, under a slim lacquered batten
            p.append(cube(f"skirt{n}", [x, 0.33, z], [PW - 2 * st + 0.012, 0.44, 0.022], PAPER2))
            w.append(cube(f"waist{n}", [x, 0.57, z], [PW - 2 * st + 0.004, 0.046, 0.028], LAC))
        hx, hy = x + side * (PW / 2 - st - 0.085), 0.84
        for f in (1, -1):
            zf = z + f * 0.009
            key = f"{n}{f + 1}"
            p.append(rod(f"socket{key}", [hx, hy, zf - 0.006], [hx, hy, zf + 0.006], 0.052, PAPER, mode="sub"))
            m.append({"name": f"pull{key}", "at": [0, 0, 0], "children": [
                rod(f"cup{key}", [hx, hy, zf - f * 0.008], [hx, hy, zf + f * 0.004], 0.056, BRONZE),
                rod(f"dish{key}", [hx, hy, zf - f * 0.003], [hx, hy, zf + f * 0.02], 0.034, "#7d6c45", mode="sub")]})
    p.append(cube("kokabe", [0, 2.04, 0], [1.72, 0.22, 0.07], "#d3c29c"))
    for z in (0.079, -0.079):  # nageshi across the post faces, with nail covers
        k = int(z > 0)
        w.append(cube(f"nageshi{k}", [0, 1.925, z], [2, 0.11, 0.028], WOOD))
        zo = z + (0.014 if z > 0 else -0.014)
        m.append(rod(f"cap{k}", [W / 2, 1.925, zo - 0.008], [W / 2, 1.925, zo + 0.008], 0.038, BRONZE, mirror="x"))
    return module([("Wood", 0.4, WOOD, w), ("Plaster", 0.85, PAPER, p), ("Metal", 0.45, BRONZE, m)])


def shoji(yoko=False):
    """yoko=False: square coarse lattice; True: yokoshige (close horizontals) over a tall skirt."""
    WOOD, WOOD2, FR = ("#8d6342", "#9c714c", "#a8794e") if yoko else ("#9b7850", "#ae8a60", "#bd9668")
    PAPER, BOARD = "#eee9da", "#97704a"
    w, p = carpentry(WOOD, WOOD2), []
    st, lo, hi, koshi = 0.055, 0.08, 0.055, (0.62 if yoko else 0.36)
    h = TOP - BOT
    for n, x, z, side in panels():
        iw = PW - 2 * st
        for k in (-1, 1):
            w.append(cube(f"stile{n}{k + 1}", [x + k * (PW - st) / 2, BOT + h / 2, z], [st, h, 0.036], FR, round=0.02))
        for j, (y, t) in enumerate(((BOT + lo / 2, lo), (koshi, 0.06), (TOP - hi / 2, hi))):
            w.append(cube(f"rail{n}{j}", [x, y, z], [iw + 0.004, t, 0.0355], FR))
        # koshi-ita: boards behind the rails, with a middle batten and a board seam each side of it
        y0, y1 = BOT + lo - 0.006, koshi - 0.024
        w.append(cube(f"board{n}", [x, (y0 + y1) / 2, z], [iw + 0.012, y1 - y0, 0.018], BOARD))
        for f in (1, -1):
            for k in (-1, 1):
                w.append(cube(f"seam{n}{f + 1}{k + 1}", [x + k * iw / 4, (y0 + y1) / 2, z + f * 0.009], [0.012, y1 - y0 - 0.01, 0.008], "#7c5a3b", mode="sub"))
        w.append(cube(f"batten{n}", [x, (y0 + y1) / 2, z], [0.045, y1 - y0 + 0.004, 0.034], FR))
        # paper on the outer (back) face, kumiko square to the room
        g0, g1 = koshi + 0.024, TOP - hi + 0.006
        p.append(cube(f"paper{n}", [x, (g0 + g1) / 2, z - 0.009], [iw + 0.012, g1 - g0, 0.01], PAPER))
        cols, rows = (2, 9) if yoko else (4, 6)
        bar = 0.045
        top = TOP - hi
        for i in range(1, cols):
            w.append(cube(f"tate{n}{i}", [x - iw / 2 + iw * i / cols, (g0 + top) / 2, z + 0.004], [bar, top - g0 + 0.012, 0.026], FR))
        for i in range(1, rows):
            w.append(cube(f"yoko{n}{i}", [x, koshi + 0.03 + (top - koshi - 0.03) * i / rows, z + 0.004], [iw + 0.006, bar, 0.026], FR))
        # finger pull cut into the lock stile
        for f in (1, -1):
            w.append(cube(f"hikite{n}{f + 1}", [x + side * (PW - st) / 2, 0.86, z + f * 0.018], [0.045, 0.13, 0.016], "#6f5136", mode="sub"))
    p.append(cube("kokabe", [0, 2.04, 0], [1.72, 0.22, 0.07], "#d3c29c"))
    w.append(cube("tsuka", [0, 2.04, 0], [0.09, 0.22, 0.1], WOOD))
    return module([("Wood", 0.65, FR, w), ("Plaster", 0.9, PAPER, p)])


if __name__ == "__main__":
    for name, make in (("floor_engawa", engawa), ("screen_fusuma", fusuma), ("screen_shoji", shoji)):
        d = ROOT / "japanese/architecture/interior" / name / "candidates"
        for n, spec in (("c01", make()), ("c02", make(True))):
            (d / f"{n}.json").write_text(json.dumps(spec, indent=1))
