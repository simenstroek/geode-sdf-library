"""Classic futurism walls: boomerang panel, starburst breeze-block wall, porthole panel.
    python tools/designs/wall_boomerang_panel.py -> writes the next candidates/cNN.json for each"""
import json, math, pathlib, sys
here = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(here.parents[1])]
from hand_batch4 import cube as _cube, rod as _rod, ball as _ball, layer
from render import ROOT
BASE = ROOT / "classic_futurism/architecture/walls"
WHITE, CHROME, TURQ, CORAL, SUN, GLASS = "#f3f1ea", "#cfd6de", "#2bc4b8", "#ff7f68", "#ffd23a", "#bfeaf2"


def c(n, at, size, col, **k):
    k.setdefault("round", 0.01)
    return _cube(n, at, size, col, **k)


def sub(n, at, size, **k):
    return c(n, at, size, "#222222", mode="sub", round=0, **k)


def rod(n, a, b, r, col, **k):
    k.setdefault("round", 0.0)
    return _rod(n, a, b, r, col, **k)


def sharp(o):
    o["blend"] = 0
    if "brush" in o:
        o["round"] = min(o.get("round", 0), 0.02)
    return o


def module(W, H, layers):
    """layers: (name, rough, metallic, shapes). Adds then cuts; a clip keeps the ends flush at x = +-W/2."""
    out = []
    for name, rough, met, shapes in layers:
        if not shapes:
            continue
        shapes = shapes + [c("clip", [0, H / 2, 0], [W, H, 4], "#888888", mode="intersect", round=0)]
        base = next(s["color"] for s in shapes if s.get("mode") != "sub")
        for s in shapes:
            if s.get("mode") == "sub":
                s["color"] = s.pop("paint", base)
        d = layer(name, [sharp(s) for s in shapes], rough)
        d["metallic"] = met
        out.append(d)
    return {"layers": out}


def adds_first(L):
    return [s for s in L if s.get("mode") != "sub"] + [s for s in L if s.get("mode") == "sub"]


# ---------------------------------------------------------------- boomerang panel
def boomerang():
    W, H, D = 3.0, 3.5, 0.4
    h = D / 2
    P, M, A = [], [], []
    # stepped plinth and cornice, full width so the ends stay flush
    P += [c("body", [0, 1.75, 0], [W, H, D], WHITE, round=0),
          c("pl1", [0, 0.1, 0], [W, 0.2, 0.52], WHITE), c("pl2", [0, 0.28, 0], [W, 0.16, 0.46], WHITE),
          c("co1", [0, 3.3, 0], [W, 0.2, 0.52], WHITE), c("co2", [0, 3.46, 0], [W, 0.12, 0.44], WHITE)]
    for s in (1, -1):
        # recessed ribbon bands (turquoise inlay below the face)
        for y in (0.62, 2.95):
            P.append(sub(f"band{s}{y}", [0, y, s * 0.2], [W + 1, 0.14, 0.16]))
            A.append(c(f"inl{s}{y}", [0, y, s * 0.15], [W, 0.11, 0.07], TURQ, round=0.003))
        # dentils on the cornice
        for i in range(-7, 8):
            P.append(sub(f"den{s}{i}", [i * 0.2, 3.3, s * 0.26], [0.08, 0.1, 0.06]))
        # boomerang relief: crescent = disc minus offset disc, raised 0.11
        P.append(rod(f"boom{s}", [0, 2.2, s * 0.1], [0, 2.2, s * 0.31], 1.4, WHITE))
        # step down to the edge and a coral crescent inlay on top
        A.append(rod(f"cor{s}", [0, 2.2, s * 0.2], [0, 2.2, s * 0.325], 1.15, CORAL))
        # chrome edge strips at both ends (proud 3 cm of the face), horizontal chrome lines on the steps
        M += [c(f"es{s}", [s * 1.45, 1.75, 0], [0.1, H, 0.46], CHROME, round=0.004),
              c(f"hl{s}", [0, 0.36, 0], [W, 0.035, 0.48], CHROME, round=0.004),
              c(f"hu{s}", [0, 3.205, 0], [W, 0.035, 0.54], CHROME, round=0.004),
              c(f"hc{s}", [0, 3.525, 0], [W, 0.035, 0.46], CHROME, round=0.004)]
    # crescent bites
    for s in (1, -1):
        P.append(rod(f"bite{s}", [0.45, 3.3, s * 0.2], [0.45, 3.3, s * 0.45], 1.75, WHITE, mode="sub"))
        A.append(rod(f"biteA{s}", [0.45, 3.3, s * 0.1], [0.45, 3.3, s * 0.45], 1.85, CORAL, mode="sub"))
        # sunshine studs along the sweep
        for k, (x, y) in enumerate(tuple((x, 2.2 - math.sqrt(1.275**2 - x * x)) for x in (-1.0, -0.5, 0.0, 0.5, 1.0))):
            M.append(rod(f"st{s}{k}", [x, y, s * 0.29], [x, y, s * 0.345], 0.07, SUN, round=0.003))
    return module(W, H, [("Concrete", 0.45, 0, adds_first(P)), ("Metal", 0.2, 1, M), ("Accent", 0.4, 0, adds_first(A))])


# ---------------------------------------------------------------- starburst breeze-block wall
def cyl_z(n, at, d, length, col, **k):
    return {"name": n, "brush": "cylinder", "at": at, "size": [d, length, d], "rotate": [90, 0, 0], "color": col, "round": 0, **k}


def starburst():
    W, H, D = 3.0, 3.0, 0.3
    P, M = [c("body", [0, 1.5, 0], [W, H, D], WHITE, round=0)], []
    xs = [-1.25 + 0.5 * i for i in range(6)]
    ys = [0.25 + 0.5 * j for j in range(6)]
    for s in (1, -1):
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                if (i + j) % 2 == 0:
                    P.append(c(f"tq{s}{i}{j}", [x, y, s * 0.15], [0.46, 0.46, 0.04], TURQ, round=0.004))
    for s in (1, -1):
        P.append(sub(f"jv{s}", [0, 1.5, s * 0.15], [0.025, H + 1, 0.06], repeat={"linear": [5, 1, 1], "steps": [0.5, 0, 0]}, paint=WHITE))
        P.append(sub(f"jh{s}", [0, 1.5, s * 0.15], [W + 1, 0.025, 0.06], repeat={"linear": [1, 5, 1], "steps": [0, 0.5, 0]}, paint=WHITE))
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                n = f"{s}{i}{j}"
                P.append({**cyl_z("ring" + n, [x, y, s * 0.16], 0.26, 0.12, SUN, mode="sub"), "paint": SUN})
                for a_ in (0, 45, 90, 135):
                    P.append(sub(f"sp{n}{a_}", [x, y, s * 0.16], [0.34, 0.065, 0.22], rotate=[0, 0, a_], paint=CORAL))
                M.append(_ball("dome" + n, [x, y, s * 0.1], [0.12, 0.12, 0.12], CHROME))
        M.append(_ball(f"riv{s}", [0, 1.5, s * 0.15], 0.07, CHROME, repeat={"linear": [5, 5, 1], "steps": [0.5, 0.5, 0]}))
    for sx in (-1, 1):
        M.append(c(f"es{sx}", [sx * 1.46, 1.5, 0], [0.08, H, 0.36], CHROME, round=0.004))
        M.append(sub(f"rb{sx}", [sx * 1.46, 1.5, 0], [0.12, 0.025, 0.5], repeat={"linear": [1, 11, 1], "steps": [0, 0.25, 0]}))
    M += [c("cap", [0, 3.055, 0], [W, 0.13, 0.36], CHROME, round=0.004), c("cap2", [0, 3.16, 0], [W, 0.09, 0.28], CHROME, round=0.004),
          c("foot", [0, 0.05, 0], [W, 0.1, 0.36], CHROME, round=0.004)]
    return module(W, 3.2, [("Concrete", 0.45, 0, adds_first(P)), ("Metal", 0.2, 1, adds_first(M))])


# ---------------------------------------------------------------- porthole panel
def porthole():
    W, H, D = 3.0, 3.2, 0.5
    P, M, G, A = [], [], [], []
    P += [c("body", [0, 1.8, 0], [W, 2.4, D], WHITE, round=0),
          rod("cap", [-1.5, 2.95, 0], [1.5, 2.95, 0], 0.25, TURQ, round=0)]
    A += [c("sk1", [0, 0.225, 0], [W, 0.45, 0.62], CORAL), c("sk2", [0, 0.6, 0], [W, 0.32, 0.54], CORAL),
          c("band", [0, 0.8, 0], [W, 0.08, 0.57], SUN, round=0.004)]
    M += [c("line", [0, 2.72, 0], [W, 0.04, 0.54], CHROME, round=0.004), c("line2", [0, 0.86, 0], [W, 0.035, 0.58], CHROME, round=0.004)]
    for s in (1, -1):
        for y in (0.12, 0.3):
            A.append(sub(f"gr{s}{y}", [0, y, s * 0.31], [W + 1, 0.035, 0.06]))
        for x in (-1, 0, 1):
            A.append(sub(f"pk{s}{x}", [x, 0.3, s * 0.27], [0.56, 0.3, 0.1], paint=TURQ))
            M.append(c(f"pkb{s}{x}", [x, 0.3, s * 0.2], [0.36, 0.05, 0.05], CHROME, round=0.004))
        for x in (-0.5, 0.5):  # slim turquoise inlay between the windows
            P.append(sub(f"sl{s}{x}", [x, 1.85, s * 0.25], [0.16, 1.5, 0.1]))
            A.append(c(f"in{s}{x}", [x, 1.85, s * 0.215], [0.12, 1.4, 0.04], TURQ, round=0.003))
        for x in (-1, 0, 1):  # collar steps and a bolt circle
            M.append(rod(f"ra{s}{x}", [x, 1.85, s * 0.2], [x, 1.85, s * 0.285], 0.42, CHROME, round=0.004))
            M.append(rod(f"rb{s}{x}", [x, 1.85, s * 0.2], [x, 1.85, s * 0.33], 0.34, CHROME, round=0.004))
            for j in range(8):
                a = math.radians(22.5 + 45 * j)
                bx, by = x + 0.38 * math.cos(a), 1.85 + 0.38 * math.sin(a)
                M.append(rod(f"bo{s}{x}{j}", [bx, by, s * 0.28], [bx, by, s * 0.305], 0.032, CHROME, round=0.002))
    for x in (-1, 0, 1):
        P.append(rod(f"op{x}", [x, 1.85, -0.5], [x, 1.85, 0.5], 0.28, WHITE, mode="sub"))
        M.append(rod(f"mo{x}", [x, 1.85, -0.5], [x, 1.85, 0.5], 0.28, CHROME, mode="sub"))
        G.append(_ball(f"gl{x}", [x, 1.85, 0], [0.6, 0.6, 0.84], GLASS, blend=0))
    return module(W, H, [("Plastic", 0.25, 0, adds_first(P)), ("Metal", 0.15, 1, adds_first(M)), ("Glass", 0.03, 0, G), ("Accent", 0.4, 0, adds_first(A))])


if __name__ == "__main__":
    for name, fn in (("wall_boomerang_panel", boomerang), ("wall_starburst_screen", starburst), ("wall_porthole_panel", porthole)):
        d = BASE / name / "candidates"
        d.mkdir(exist_ok=True)
        nxt = "c%02d.json" % (len(list(d.glob("c*.json"))) + 1)
        json.dump(fn(), open(d / nxt, "w"))
        print(name, nxt)
