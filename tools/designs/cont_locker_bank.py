"""Classic futurism containers: locker bank, oxygen tank, trunk.
python tools/designs/cont_locker_bank.py [id ...] -> writes next free candidates/cNN.json"""
import json, pathlib, sys, math
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, layer
from render import ROOT
W, CH, TU, CO, YE = "#fbfbf6", "#e3e9f0", "#1fbdb4", "#ff6f5e", "#ffd23c"
PT, PC, PY = "#c4efea", "#ffddd6", "#fff2b8"
R = lambda v: round(v, 4)


def c(n, at, size, col, **k):
    k.setdefault("round", 0.008)
    return _cube(n, [R(v) for v in at], [R(v) for v in size], col, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0)
    return _rod(n, [R(a_) for a_ in a], [R(b_) for b_ in b], R(r), col, **k)


def lathe(n, at, prof, col, **k):
    return {"name": n, "brush": "lathe", "at": [R(v) for v in at], "profile": prof, "color": col, "round": 0, **k}


def sharp(o):
    o["blend"] = 0
    for ch in o.get("children", []):
        sharp(ch)
    return o


def module(P, M, A):
    out = []
    for name, rough, met, shapes in (("Plastic", 0.3, 0, P), ("Metal", 0.15, 1, M), ("Accent", 0.4, 0, A)):
        if shapes:
            d = layer(name, [sharp(s) for s in shapes], rough)
            d["metallic"] = met
            out.append(d)
    return {"layers": out}


def locker():
    P, M, A = [], [], []
    # stepped kick plate and cap
    M.append(c("kick", [0, 0.05, 0], [2.3, 0.1, 0.5], CH, round=0.01))
    M.append(c("kick2", [0, 0.13, 0], [2.4, 0.06, 0.58], CH, round=0.01))
    A.append(c("kickst", [0, 0.05, 0.255], [2.0, 0.035, 0.012], YE, round=0.002))
    M.append(c("cap", [0, 1.88, 0], [2.46, 0.05, 0.64], CH, round=0.01))
    M.append(c("cap2", [0, 1.935, 0], [2.3, 0.06, 0.5], CH, round=0.012))
    A.append(c("capband", [0, 1.85, 0.306], [2.4, 0.03, 0.012], CO, round=0.002))
    P.append(c("body", [0, 1.02, 0], [2.4, 1.72, 0.6], W, round=0.01))
    for s in (-1, 1):
        M.append(c(f"stile{s}", [s * 1.2, 1.02, 0.3], [0.06, 1.72, 0.06], CH, round=0.012))
        M.append(c(f"stileb{s}", [s * 1.2, 1.02, -0.3], [0.06, 1.72, 0.06], CH, round=0.012))
    # dividers and mid rail
    for x in (-0.4, 0.4):
        M.append(c(f"div{x}", [x, 1.02, 0.31], [0.1, 1.64, 0.03], CH, round=0.01))
    M.append(c("midrail", [0, 1.02, 0.31], [2.3, 0.1, 0.03], CH, round=0.01))
    cols = [[PT, W, PC], [W, PY, PT]]
    for r, (y0, h) in enumerate(((0.54, 0.76), (1.5, 0.76))):
        yc = 0.19 + h / 2 if r == 0 else 1.07 + h / 2
        for i, x in enumerate((-0.8, 0.0, 0.8)):
            col = cols[r][i]
            P.append(c(f"door{r}{i}", [x, yc, 0.3], [0.7, h, 0.05], col, round=0.015))
            P.append(c(f"pan{r}{i}", [x, yc, 0.325], [0.56, h - 0.14, 0.03], col, round=0.01))
            if r == 1:
                for k in range(4):
                    P.append(c(f"lv{r}{i}{k}", [x - 0.1, yc + 0.2 - 0.07 * k, 0.335], [0.36, 0.028, 0.05], TU if i != 2 else CO, mode="sub", round=0))
            else:
                A.append(c(f"kp{i}", [x - 0.1, yc + 0.18, 0.343], [0.3, 0.16, 0.012], [TU, YE, CO][i], round=0.004))
            hx = x + 0.23
            M.append(c(f"pull{r}{i}", [hx, yc + (-0.12 if r == 1 else 0.0), 0.37], [0.05, 0.22, 0.05], CH, round=0.018))
            M.append(c(f"pst{r}{i}", [hx, yc + (-0.12 if r == 1 else 0.0) + 0.07, 0.345], [0.04, 0.04, 0.03], CH, round=0.004))
            M.append(c(f"pst2{r}{i}", [hx, yc + (-0.12 if r == 1 else 0.0) - 0.07, 0.345], [0.04, 0.04, 0.03], CH, round=0.004))
            A.append(rod(f"num{r}{i}", [x - 0.2, yc - 0.22, 0.345], [x - 0.2, yc - 0.22, 0.362], 0.05, [CO, TU, YE, YE, CO, TU][r * 3 + i]))
    # sides: recessed panels with insets
    for s in (-1, 1):
        for k, yy in enumerate((0.64, 1.38)):
            P.append(c(f"srec{s}{k}", [s * 1.2, yy, 0], [0.08, 0.62, 0.42], W, mode="sub", round=0))
            A.append(c(f"sin{s}{k}", [s * 1.175, yy, 0], [0.03, 0.56, 0.36], [TU, YE][k], round=0.004))
        M.append(c(f"srail{s}", [s * 1.205, 1.01, 0], [0.02, 0.06, 0.5], CH, round=0.004))
    # back panels
    for i, x in enumerate((-0.8, 0.0, 0.8)):
        P.append(c(f"brec{i}", [x, 1.02, -0.3], [0.62, 1.4, 0.08], W, mode="sub", round=0))
        A.append(c(f"bin{i}", [x, 1.02, -0.275], [0.56, 1.34, 0.03], [CO, TU, YE][i], round=0.004))
        for k in range(3):
            M.append(c(f"bribs{i}{k}", [x, 0.6 + 0.4 * k, -0.292], [0.5, 0.04, 0.02], CH, round=0.004))
    # cap domes
    for i, x in enumerate((-0.8, 0.0, 0.8)):
        M.append(rod(f"collar{i}", [x, 1.965, 0], [x, 2.0, 0], 0.14, CH, round=0.1))
        A.append(lathe(f"dome{i}", [x, 2.0, 0], [[0.115, 0], [0.11, 0.03], [0.085, 0.07], [0.045, 0.1], [0, 0.11]], [TU, CO, YE][i]))
    return module(P, M, A)


def tank():
    P, M, A = [], [], []
    # ring foot with scallops
    M.append(rod("foot", [0, 0, 0], [0, 0.1, 0], 0.32, CH, round=0.01))
    M.append(rod("foot2", [0, 0.1, 0], [0, 0.14, 0], 0.285, CH, round=0.02))
    for k in range(8):
        t = math.radians(22.5 + 45 * k)
        M.append(c(f"sc{k}", [0.32 * math.cos(t), 0.05, -0.32 * math.sin(t)], [0.07, 0.06, 0.1], TU, mode="sub", round=0, rotate=[0, R(math.degrees(t)), 0]))
    # body and shoulder
    P.append(lathe("body", [0, 0.8, 0], [[0.29, -0.66], [0.3, -0.5], [0.3, 0.3], [0.285, 0.42], [0.24, 0.5], [0.18, 0.56], [0.12, 0.6], [0.09, 0.62]], W))
    A.append(rod("band1", [0, 0.42, 0], [0, 0.5, 0], 0.31, CO, round=0.1))
    A.append(rod("band2", [0, 0.6, 0], [0, 0.68, 0], 0.31, CO, round=0.1))
    M.append(rod("bandc", [0, 0.51, 0], [0, 0.59, 0], 0.305, CH, round=0.2))
    A.append(rod("tqs", [0, 1.0, 0], [0, 1.08, 0], 0.305, TU, round=0.1))
    M.append(rod("shc", [0, 1.1, 0], [0, 1.14, 0], 0.3, CH, round=0.1))
    # skirt flutes (front kept clear)
    for k in range(10):
        t = math.radians(60 + 36 * k)
        P.append(c(f"fl{k}", [0.3 * math.cos(t), 0.27, -0.3 * math.sin(t)], [0.04, 0.2, 0.06], W, mode="sub", round=0, rotate=[0, R(math.degrees(t)), 0]))
    # label plate front
    P.append(c("lrec", [0, 0.8, 0.3], [0.3, 0.3, 0.06], W, mode="sub", round=0))
    A.append(c("lpl", [0, 0.8, 0.285], [0.26, 0.26, 0.03], YE, round=0.006))
    A.append(rod("lrnd", [0, 0.8, 0.285], [0, 0.8, 0.3], 0.06, TU))
    # neck, valve block, handwheel, outlet, gauge
    M.append(rod("neck", [0, 1.4, 0], [0, 1.46, 0], 0.11, CH, round=0.1))
    M.append(c("vblk", [0, 1.47, 0], [0.24, 0.14, 0.2], CH, round=0.02))
    M.append(rod("outl", [0.1, 1.47, 0], [0.26, 1.47, 0], 0.045, CH))
    M.append(rod("outn", [0.26, 1.47, 0], [0.3, 1.47, 0], 0.06, CH, round=0.2))
    A.append(rod("outc", [0.3, 1.47, 0], [0.31, 1.47, 0], 0.035, CO))
    M.append(rod("stem", [0, 1.54, 0], [0, 1.56, 0], 0.04, CH))
    M.append(rod("whub", [0, 1.56, 0], [0, 1.62, 0], 0.05, CH, round=0.1))
    M.append(rod("wring", [0, 1.56, 0], [0, 1.6, 0], 0.13, CH, round=0.1))
    M.append(rod("wsub", [0, 1.54, 0], [0, 1.62, 0], 0.085, CH, mode="sub"))
    M.append(rod("whub2", [0, 1.56, 0], [0, 1.62, 0], 0.045, CH, round=0.1))
    for a in (0, 90):
        M.append(c(f"wsp{a}", [0, 1.58, 0], [0.22, 0.04, 0.05], CH, round=0.01, rotate=[0, a, 0]))
    A.append(rod("wcap", [0, 1.62, 0], [0, 1.64, 0], 0.03, CO))
    M.append(rod("gauge", [0, 1.46, 0.1], [0, 1.46, 0.15], 0.075, CH, round=0.1, axis=None) if False else rod("gauge", [0, 1.46, 0.1], [0, 1.46, 0.15], 0.075, CH, round=0.1))
    A.append(rod("gface", [0, 1.46, 0.15], [0, 1.46, 0.16], 0.055, YE))
    M.append(c("gnee", [0, 1.46, 0.165], [0.07, 0.012, 0.01], CH, round=0.002, rotate=[0, 0, 40]))
    # back: safety disc and bracket
    M.append(rod("sdisc", [0, 1.47, -0.1], [0, 1.47, -0.15], 0.07, CH, round=0.1))
    A.append(rod("sdisc2", [0, 1.47, -0.15], [0, 1.47, -0.16], 0.045, CO))
    M.append(c("strap", [0, 0.9, -0.3], [0.2, 0.5, 0.04], CH, round=0.01))
    for yy in (0.7, 1.1):
        M.append(rod(f"bolt{yy}", [0, yy, -0.32], [0, yy, -0.34], 0.03, CH))
    A.append(c("strapst", [0, 0.9, -0.322], [0.08, 0.5, 0.012], TU, round=0.002))
    # collar rib around valve neck
    M.append(rod("collr", [0, 1.14, 0], [0, 1.2, 0], 0.13, CH, round=0.2))
    M.append(rod("collr2", [0, 1.2, 0], [0, 1.4, 0], 0.095, CH, round=0.05))
    return module(P, M, A)


def trunk():
    P, M, A = [], [], []
    L = 0.52  # half length of body
    P.append(c("base", [0, 0.16, 0], [2 * L, 0.32, 0.6], W, round=0.012))
    P.append(rod("lid", [-L, 0.3, 0], [L, 0.3, 0], 0.3, W))
    # chrome seam band
    M.append(c("seam", [0, 0.3, 0], [2 * L + 0.02, 0.05, 0.62], CH, round=0.01))
    # end plates (full profile)
    for s in (-1, 1):
        x = s * (L + 0.01)
        M.append(c(f"epb{s}", [x, 0.15, 0], [0.02, 0.3, 0.6], CH, round=0.004))
        M.append(rod(f"epl{s}", [x - 0.0, 0.3, 0], [x + s * 0.002, 0.3, 0], 0.3, CH, axis="x") if False else {"name": f"epl{s}", "brush": "cylinder", "axis": "x", "at": [R(x), 0.3, 0], "size": [0.6, 0.02, 0.6], "color": CH, "round": 0})
        # end handle (chunky D)
        hx = s * (L + 0.04)
        M.append(c(f"ehb{s}", [hx, 0.4, 0], [0.04, 0.1, 0.34], CH, round=0.012))
        for z in (-1, 1):
            M.append(c(f"ehp{s}{z}", [s * (L + 0.04), 0.4, z * 0.15], [0.07, 0.1, 0.07], CH, round=0.015))
        A.append(c(f"ehy{s}", [s * (L + 0.068), 0.4, 0], [0.012, 0.05, 0.2], YE, round=0.003))
    # bottom corner guards and feet
    for s in (-1, 1):
        for z in (-1, 1):
            M.append(c(f"cg{s}{z}", [s * (L - 0.07), 0.07, z * 0.27], [0.18, 0.14, 0.08], CH, round=0.03))
            M.append(c(f"cgs{s}{z}", [s * (L + 0.0), 0.07, z * 0.23], [0.04, 0.14, 0.16], CH, round=0.02))
            M.append(c(f"ft{s}{z}", [s * (L - 0.1), 0.0, z * 0.22], [0.14, 0.03, 0.1], CH, round=0.01))
    # latches and recessed panel on front (+Z)
    for x in (-0.36, 0.36):
        M.append(c(f"lt{x}", [x, 0.3, 0.325], [0.2, 0.2, 0.05], CH, round=0.025))
        A.append(c(f"ltk{x}", [x, 0.25, 0.36], [0.1, 0.07, 0.04], CO, round=0.02))
        M.append(c(f"ltb{x}", [x, 0.34, 0.352], [0.12, 0.03, 0.02], CH, round=0.005))
    P.append(c("frec", [0, 0.15, 0.3], [0.38, 0.16, 0.06], W, mode="sub", round=0))
    A.append(c("fin", [0, 0.15, 0.285], [0.34, 0.12, 0.03], TU, round=0.004))
    # yellow stripe along the base front and a hoop over the lid
    A.append(c("stripe", [0, 0.065, 0.305], [0.84, 0.035, 0.012], YE, round=0.002))
    A.append(rod("hoopL", [-0.22, 0.3, 0], [-0.14, 0.3, 0], 0.306, YE))
    A.append(rod("hoopR", [0.14, 0.3, 0], [0.22, 0.3, 0], 0.306, YE))
    # top carry handle
    for x in (-0.16, 0.16):
        M.append(c(f"tp{x}", [x, 0.62, 0], [0.08, 0.1, 0.1], CH, round=0.02))
    M.append(c("tbar", [0, 0.68, 0], [0.4, 0.07, 0.1], CH, round=0.03))
    A.append(c("tgrip", [0, 0.68, 0.0], [0.24, 0.074, 0.104], CO, round=0.03))
    # back (-Z): hinges, recessed panels
    for x in (-0.36, 0.36):
        M.append(rod(f"hg{x}", [x - 0.1, 0.3, -0.325], [x + 0.1, 0.3, -0.325], 0.045, CH))
        M.append(c(f"hgp{x}", [x, 0.3, -0.31], [0.2, 0.12, 0.03], CH, round=0.01))
    for x in (-0.3, 0.3):
        P.append(c(f"brec{x}", [x, 0.14, -0.3], [0.42, 0.16, 0.06], W, mode="sub", round=0))
        A.append(c(f"bin{x}", [x, 0.14, -0.285], [0.38, 0.12, 0.03], CO if x < 0 else TU, round=0.004))
    A.append(c("bstripe", [0, 0.065, -0.305], [0.84, 0.035, 0.012], YE, round=0.002))
    # lid ribs on the curve
    for x in (-0.44, 0.44):
        A.append(rod(f"rib{x}", [x - 0.02, 0.3, 0], [x + 0.02, 0.3, 0], 0.304, TU))
    return module(P, M, A)


T_ = {"cont_locker_bank": locker, "cont_oxygen_tank": tank, "cont_trunk_luggage": trunk}
if __name__ == "__main__":
    for name in sys.argv[1:] or list(T_):
        d = ROOT / "classic_futurism" / "props" / "containers" / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(T_[name](), open(d / nxt, "w"))
        print(name, nxt)
