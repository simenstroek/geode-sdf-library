"""Classic futurism: diner counter, diner booth, curved lounge sofa.
python tools/designs/furn_diner_counter.py [furn_diner_counter furn_diner_booth furn_lounge_sofa]"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
WH, CH, TQ, CO, YE, REC = "#fbfaf4", "#e6ecf2", "#2cc4c0", "#ff6f59", "#ffd23a", "#b9d8dc"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(v) for v in a], [R(v) for v in b], r, col, **k)


def cut(n, at, size, **k):
    return c(n, at, size, REC, mode="sub", round=0, **k)


def sharp(o):
    o["blend"] = 0
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(layers):
    out = []
    for name, rough, met, shapes in layers:
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def grp(n, children, **k):
    return {"name": n, "at": [0, 0, 0], "blend": 0, "children": children, **k}


def lathe(n, at, prof, col):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0}


# ---------------------------------------------------------------- counter
def counter():
    P, M, A = [], [], []
    X = 1.1                                   # half length of straight part; end caps r .33
    P += [c("deck1", [0, 0.02, 0.3], [3.0, 0.04, 1.5], WH), c("deck2", [0, 0.06, 0.3], [2.88, 0.04, 1.38], WH)]
    P += [c("body", [0, 0.51, 0], [2 * X, 0.9, 0.66], WH, round=0.01)]
    for s in (1, -1):
        P.append(rod(f"cap{s}", [s * X, 0.08, 0], [s * X, 0.96, 0], 0.33, WH))
        M += [rod(f"ring_lo{s}", [s * X, 0.2, 0], [s * X, 0.27, 0], 0.345, CH),
              rod(f"ring_hi{s}", [s * X, 0.86, 0], [s * X, 0.93, 0], 0.345, CH)]
        A.append(rod(f"band{s}", [s * X, 0.5, 0], [s * X, 0.58, 0], 0.34, CO))
    # back: flutes and a recessed panel
    P.append(cut("bkpanel", [0, 0.55, -0.33], [2.1, 0.5, 0.04]))
    for k in range(13):
        P.append(cut(f"bkfl{k}", [-1.08 + 0.18 * k, 0.55, -0.335], [0.05, 0.42, 0.05]))
    for k in range(2):
        P.append(cut(f"bkh{k}", [0, 0.2 + 0.7 * k, -0.33], [2.3, 0.03, 0.04]))
    A.append(c("bkinlay", [0, 0.55, -0.315], [1.9, 0.06, 0.02], CO))
    # thick top: white slab, chrome edging, yellow inset
    P += [c("top", [0, 1.02, 0.02], [2 * X, 0.12, 0.76], WH, round=0.01)]
    for s in (1, -1):
        P.append(rod(f"topcap{s}", [s * X, 0.96, 0], [s * X, 1.08, 0], 0.38, WH))
        A.append(rod(f"topin{s}", [s * X, 1.075, 0], [s * X, 1.095, 0], 0.27, YE))
    A.append(c("topinset", [0, 1.085, 0.0], [2 * X, 0.02, 0.54], YE, round=0.002))
    M += [c("edge_f", [0, 1.02, 0.4], [2 * X, 0.07, 0.025], CH, round=0.006), c("edge_b", [0, 1.02, -0.36], [2 * X, 0.07, 0.025], CH, round=0.006)]
    M.append(c("kick", [0, 0.17, 0.335], [2 * X, 0.1, 0.03], CH, round=0.006))
    # turquoise tiled front
    A.append(c("tiles", [0, 0.57, 0.345], [2 * X, 0.58, 0.03], TQ, round=0.002))
    for k in range(1, 20):
        A.append(cut(f"tv{k}", [-X + k * (2 * X / 20), 0.57, 0.355], [0.016, 0.56, 0.03]))
    for k in range(1, 5):
        A.append(cut(f"th{k}", [0, 0.28 + k * 0.1167, 0.355], [2 * X - 0.02, 0.016, 0.03]))
    # foot rail on posts
    M.append(rod("rail", [-1.3, 0.22, 0.52], [1.3, 0.22, 0.52], 0.04, CH))
    for i in range(-3, 3):
        M.append(rod(f"post{i}", [0.5 * i + 0.25, 0.08, 0.52], [0.5 * i + 0.25, 0.22, 0.52], 0.04, CH))
    # stools
    for i in range(5):
        x, col = -1.0 + 0.5 * i, (CO, TQ)[i % 2]
        M += [rod(f"sb{i}", [x, 0.08, 0.8], [x, 0.11, 0.8], 0.17, CH), rod(f"sp{i}", [x, 0.1, 0.8], [x, 0.5, 0.8], 0.05, CH),
              rod(f"sc{i}", [x, 0.44, 0.8], [x, 0.5, 0.8], 0.085, CH)]
        A.append(lathe(f"seat{i}", [x, 0.58, 0.8], [[0.12, -0.09], [0.2, -0.06], [0.22, -0.02], [0.21, 0.03], [0.15, 0.07], [0.0, 0.09]], col))
        P.append(rod(f"sr{i}", [x, 0.49, 0.8], [x, 0.51, 0.8], 0.18, WH))
    return module([("Plastic", 0.3, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.45, 0.1, A)])


# ---------------------------------------------------------------- booth
def booth():
    P, M, A = [], [], []
    P += [c("deck1", [0, 0.02, 0], [2.0, 0.04, 1.6], WH), c("deck2", [0, 0.06, 0], [1.9, 0.04, 1.5], WH)]
    for s in (-1, 1):
        xb = s * 0.9                                                           # backrest centre
        P.append(c(f"back{s}", [xb, 0.6, 0], [0.2, 1.04, 1.4], WH, round=0.012))
        M.append(rod(f"cap{s}", [xb, 1.1, -0.72], [xb, 1.1, 0.72], 0.1, CH))
        for z in (-0.72, 0.72):
            M.append(rod(f"capb{s}{z}", [xb, 1.1, z], [xb, 1.1, z + (0.03 if z > 0 else -0.03)], 0.115, CH))
        # outer face: flutes, recess with coral inlay, chrome band
        for k in range(9):
            P.append(cut(f"fl{s}{k}", [s * 1.0, 0.7, -0.6 + 0.15 * k], [0.05, 0.8, 0.05]))
        P.append(cut(f"rc{s}", [s * 0.995, 0.7, 0], [0.03, 0.2, 1.3]))
        A.append(c(f"inl{s}", [s * 0.985, 0.7, 0], [0.02, 0.12, 1.24], CO, round=0.003))
        M.append(c(f"bnd{s}", [s * 1.005, 0.4, 0], [0.02, 0.05, 1.36], CH, round=0.004))
        # upholstered inner back: turquoise panel with channels and yellow buttons
        A.append(c(f"pad{s}", [s * 0.795, 0.78, 0], [0.08, 0.5, 1.26], TQ, round=0.03))
        for k in range(1, 5):
            A.append(cut(f"ch{s}{k}", [s * 0.76, 0.78, -0.63 + 0.252 * k], [0.04, 0.5, 0.025]))
        for k in range(1, 3):
            A.append(cut(f"chh{s}{k}", [s * 0.76, 0.53 + 0.25 * k, 0], [0.04, 0.025, 1.26]))
        # seat: white base, turquoise cushion, coral piping
        xs = s * 0.55
        P.append(c(f"sb{s}", [xs, 0.2, 0], [0.5, 0.24, 1.4], WH, round=0.012))
        P.append(cut(f"sbp{s}", [s * 0.3, 0.2, 0], [0.04, 0.12, 1.1]))
        M.append(c(f"toe{s}", [s * 0.298, 0.2, 0], [0.02, 0.06, 1.0], CH, round=0.004))
        for z in (-1, 1):                                                      # end faces of the bench
            P.append(cut(f"sbe{s}{z}", [xs, 0.2, z * 0.7], [0.3, 0.1, 0.04]))
            M.append(c(f"sbm{s}{z}", [xs, 0.2, z * 0.713], [0.26, 0.04, 0.012], CH, round=0.003))
        A.append(c(f"cu{s}", [xs, 0.38, 0], [0.5, 0.16, 1.4], TQ, round=0.03))
        for k in range(1, 4):
            A.append(cut(f"cug{s}{k}", [xs + 0.0, 0.46, -0.7 + 0.35 * k], [0.52, 0.03, 0.025]))
        A.append(c(f"pipe{s}", [xs, 0.3, 0], [0.52, 0.025, 1.42], CO, round=0.004))
        for z in (-0.35, 0.35):
            M.append(c(f"bck{s}{z}", [s * 0.9, 0.05, z], [0.2, 0.02, 0.1], CH, round=0.003))
    # table: slab with chrome edge, yellow top, pedestal
    P.append(c("tab", [0, 0.74, 0], [0.56, 0.08, 1.1], WH, round=0.015))
    M += [c("te1", [0, 0.74, 0.56], [0.58, 0.07, 0.02], CH, round=0.004), c("te2", [0, 0.74, -0.56], [0.58, 0.07, 0.02], CH, round=0.004),
          c("te3", [0.285, 0.74, 0], [0.02, 0.07, 1.14], CH, round=0.004), c("te4", [-0.285, 0.74, 0], [0.02, 0.07, 1.14], CH, round=0.004)]
    A.append(c("tabtop", [0, 0.785, 0], [0.46, 0.02, 0.96], YE, round=0.004))
    P.append(cut("tabu", [0, 0.71, 0], [0.4, 0.03, 0.9]))
    M += [rod("ped", [0, 0.08, 0], [0, 0.7, 0], 0.07, CH), rod("pedb", [0, 0.08, 0], [0, 0.14, 0], 0.2, CH), rod("pedt", [0, 0.64, 0], [0, 0.7, 0], 0.11, CH)]
    A.append(rod("pedc", [0, 0.14, 0], [0, 0.17, 0], 0.15, CO))
    return module([("Plastic", 0.3, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.45, 0.1, A)])


# ---------------------------------------------------------------- sofa (arc about C = (0, ZC))
ZC, TE = 1.95, math.radians(38)


def Pa(r, th):
    return r * math.sin(th), ZC - r * math.cos(th)


def cT(n, r, th, y, tw, h, rd, col, off=0.0, **k):
    x, z = Pa(r, th)
    tx, tz = math.cos(th), math.sin(th)
    return c(n, [x + off * tx, y, z + off * tz], [tw, h, rd], col, rotate=[0, R(-math.degrees(th)), 0], **k)


def arc(n, r0, r1, y0, y1, col, a0=-TE, a1=TE):
    kids = [rod("o", [0, y0, ZC], [0, y1, ZC], r1, col), rod("i", [0, y0 - 0.05, ZC], [0, y1 + 0.05, ZC], r0, col, mode="sub")]
    for s, t in ((1, a1), (-1, a0)):
        tx, tz = math.cos(t), math.sin(t)
        kids.append(c("w", [-s * tx * 4, 1, ZC - s * tz * 4], [8, 4, 8], col, mode="intersect", round=0, rotate=[0, R(-math.degrees(t)), 0]))
    return grp(n, kids)


def sofa():
    P, M, A = [], [], []
    d = math.degrees
    P += [arc("base", 1.0, 1.66, 0.14, 0.36, WH), arc("back", 1.6, 1.9, 0.36, 0.86, WH)]
    M += [arc("skirt", 0.98, 1.68, 0.14, 0.19, CH), arc("rim", 1.58, 1.92, 0.34, 0.37, CH)]
    A += [arc("welt", 1.58, 1.93, 0.86, 0.9, TQ)]
    for i, (a0, a1) in enumerate(((-37, -13), (-12, 12), (13, 37))):               # three wide seat blocks
        A.append(arc(f"blk{i}", 1.05, 1.62, 0.36, 0.52, TQ, math.radians(a0), math.radians(a1)))
        A.append(arc(f"top{i}", 1.1, 1.57, 0.52, 0.545, CO if i == 1 else TQ, math.radians(a0 + 2), math.radians(a1 - 2)))
    x, z = Pa(1.5, math.radians(26))
    A.append(c("pillow", [x, 0.7, z], [0.42, 0.34, 0.17], YE, round=0.06, rotate=[0, R(-26), 0]))
    # grooves: tufted channels in the back (front and rear faces), flutes on the seat base
    for k in range(-5, 6):
        t = math.radians(7 * k)
        P.append(cT(f"cf{k}", 1.6, t, 0.69, 0.03, 0.3, 0.07, REC, mode="sub", round=0))
        P.append(cT(f"cb{k}", 1.9, t, 0.62, 0.03, 0.5, 0.07, REC, mode="sub", round=0))
    for k in range(-7, 8):
        P.append(cT(f"fl{k}", 1.62, math.radians(5 * k), 0.25, 0.035, 0.12, 0.07, REC, mode="sub", round=0))
        P.append(cT(f"fi{k}", 1.0, math.radians(5 * k), 0.25, 0.035, 0.12, 0.05, REC, mode="sub", round=0))
    A.append(arc("stripe", 1.89, 1.92, 0.5, 0.62, CO))
    # end faces: recessed panels with coral inlay and chrome edge
    for s in (1, -1):
        t = s * TE
        P.append(cT(f"ep{s}", 1.5, t, 0.55, 0.07, 0.4, 0.34, REC, mode="sub", round=0, off=s * 0.0))
        A.append(cT(f"ei{s}", 1.5, t, 0.55, 0.045, 0.3, 0.26, CO, round=0.004, off=-s * 0.0175))
    # chunky tapered chrome feet
    for r in (1.2, 1.55):
        for a in (-28, 0, 28):
            x, z = Pa(r, math.radians(a))
            M.append(lathe(f"ft{r}{a}", [x, 0.075, z], [[0.055, -0.075], [0.07, 0.0], [0.09, 0.075]], CH))
    return module([("Plastic", 0.3, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.5, 0.1, A)])


T_ = {"furn_diner_counter": counter, "furn_diner_booth": booth, "furn_lounge_sofa": sofa}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "classic_futurism" / "props" / "furniture" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
