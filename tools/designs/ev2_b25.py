"""EV2 b25: sport and play things, real size, in metres.
Usage: python tools/designs/ev2_b25.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

TOYS = ROOT / "everyday/props/toys"
r5 = lambda v: [round(float(q), 5) for q in v]
sin, cos, rd = math.sin, math.cos, math.radians


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r5(a), "to": r5(b), "radius": round(r, 5), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def spl(n, pts, c, **k):
    return {"name": n, "points": [r5(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def up(x, f):
    if isinstance(x, list): return [up(q, f) for q in x]
    y = dict(x); m = lambda v: r5([q * f for q in v])
    for k in ("at", "from", "to"):
        if k in y: y[k] = m(y[k])
    if isinstance(y.get("size"), list): y["size"] = m(y["size"])
    for k in ("radius", "blend", "major", "minor"):
        if k in y: y[k] = round(y[k] * f, 5)
    for k in ("points", "profile"):
        if k in y: y[k] = [m(p) for p in y[k]]
    if "repeat" in y:
        r = dict(y["repeat"])
        if "steps" in r: r["steps"] = m(r["steps"])
        if "radius" in r: r["radius"] = round(r["radius"] * f, 5)
        y["repeat"] = r
    if "children" in y: y["children"] = up(y["children"], f)
    return y


def fine(n, shapes, f=5, **k):
    """Shapes given in real metres, built f times larger inside a group scaled down (for thin splines)."""
    at = k.pop("at", (0, 0, 0))
    return grp(n, up(shapes, f), at=at, size=round(1 / f, 6), **k)


def torus(n, at, major, minor, c, axis="y", **k):
    return {"preset": "torus", "name": n, "at": r5(at), "major": round(major, 5), "minor": round(minor, 5), "axis": axis, "color": c, **k}


def rbox(n, at, size, c, r=.004, **k):
    return box(n, r5(at), r5(size), c, round=round(min(1, 2 * r / min(size)), 3), **k)


def rrect(n, at, w, h, t, R, c, plane="xz", e=0, **k):
    """Rounded rectangle prism: w along x, h along the plane's other axis, thickness t; corner radius R, edge radius e."""
    R = min(R, w / 2, h / 2)
    if plane == "xy": k["rotate"] = [90, 0, 0]
    return box(n, r5(at), r5([w, t, h]), c, bevel=round(min(1, 2 * R / min(w, h)), 3), round=round(min(1, 2 * e / min(w, h, t)), 3) if e else 0, **k)


def ell(n, at, size, c, **k): return ball(n, r5(at), r5(size), c, **k)


def slab(n, x0, x1, y0, y1, z0, z1, c, **k):
    return box(n, r5([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), r5([x1-x0, y1-y0, z1-z0]), c, **k)


def tags(is_, aka, mats, mount="surface", setting=("home",), hollow=(), parts=None, sockets=None, depicts=None):
    lay = {n: ({"material": m} if isinstance(m, str) else dict(m)) for n, m in mats.items()}
    for n in hollow: lay[n]["hollow"] = True
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": list(setting), "layers": lay}
    if depicts: t["depicts"] = depicts
    if parts: t["parts"] = parts
    if sockets: t["sockets"] = sockets
    return t


def write(name, about, tg, layers, cand="c01"):
    p = TOYS / name / "candidates"; p.mkdir(parents=True, exist_ok=True)
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p / f"{cand}.json", "w"), indent=1)
    print(name, cand, "written")


def loose(*layers): return {"layers": list(layers), "joint": "loose"}
def spin(pivot, axis, *layers): return {"layers": list(layers), "joint": "spin", "pivot": pivot, "axis": axis}
def painted(m): return {"material": m, "finish": ["painted"]}


# ------------------------------------------------------------------ tennis ball
def tennis_ball():
    R = .0335; a, b = .7, .3
    pts = []
    for i in range(21):
        t = 2 * math.pi * i / 20
        v = (a*cos(t) + b*cos(3*t), 2*math.sqrt(a*b)*sin(2*t), a*sin(t) - b*sin(3*t))
        l = math.sqrt(sum(q*q for q in v))
        pts.append([v[0]/l*(R-.0007), v[1]/l*(R-.0007), v[2]/l*(R-.0007), .0014])
    FELT, LINE = "#d6ee36", "#f6f7ea"
    body = [ball("ball", [0, 0, 0], 2*R, FELT), spl("seam", pts, LINE)]
    layer = fine("Ball", body, 10, at=[0, R+.0002, 0], rotate=[20, 25, 40])
    layers = [L("Felt", [layer], .95)]
    return "Tennis ball: yellow-green felt with the one curved white seam running round it.", tags("tennis_ball", ["ball", "tennis"], {"Felt": "felt"}), layers


# ------------------------------------------------------------------ trophy
def trophy():
    G, GD, W, W2 = "#f7cd55", "#dba936", "#4a2018", "#5e2a1e"
    wood = [rbox("foot", [0, .014, 0], [.158, .028, .128], W, .004),
            rbox("block", [0, .062, 0], [.132, .072, .104], W2, .003),
            rbox("cap", [0, .102, 0], [.144, .012, .116], W, .004)]
    plaque = [rbox("plate", [0, .062, .0525], [.096, .042, .005], "#d8b45a", .0012),
              cyl("pin", [.04, .062, .0555], .0028, .002, GD, axis="z", mirror="x")]
    bowl = lathe("bowl", [0, .3, 0], [[0, -.068], [.04, -.064], [.062, -.045], [.072, -.01], [.078, .045], [.084, .09], [.090, .098], [.086, .102]], G)
    inside = lathe("inside", [0, .3, 0], [[0, -.056], [.035, -.053], [.056, -.036], [.065, -.005], [.072, .05], [.081, .095], [.085, .115]], "#b98a25", mode="sub")
    stem = [lathe("stem", [0, .17, 0], [[.062, -.063], [.064, -.055], [.052, -.049], [.028, -.040], [.015, -.015], [.014, .010], [.026, .022], [.014, .032], [.013, .045], [.022, .055], [.040, .068]], G),
            torus("foot_ring", [0, .11, 0], .060, .005, GD), torus("knot_ring", [0, .192, 0], .024, .004, GD),
            torus("band", [0, .366, 0], .0815, .0028, GD), torus("lip", [0, .3995, 0], .0875, .0038, G)]
    handle = [spl("arm", [[x, y, 0, r] for x, y, r in ((.074, .371, .0058), (.096, .377, .0055), (.103, .398, .0055), (.126, .403, .0058), (.141, .377, .0062),
                                                        (.124, .318, .0062), (.088, .270, .0058), (.070, .250, .0055), (.080, .240, .005), (.090, .249, .0045))], G),
              torus("scroll", [.097, .387, 0], .0075, .0038, G, axis="z")]
    layers = [L("Wood", wood, .35), L("Brass", plaque, .35, .8),
              L("Gold", [bowl, inside] + stem + [fine("Handles", handle, 4, mirror="x")], .25, .75)]
    return "Trophy cup: gilt two-handled cup, open and empty, on a knopped stem and a dark wood plinth with a blank brass plate.", tags("trophy", ["trophy cup", "cup", "award", "prize"], {"Wood": {"material": "mahogany", "finish": ["lacquered"]}, "Brass": "brass", "Gold": {"material": "brass", "finish": ["gilded"]}}, setting=("home", "school")), layers


# ------------------------------------------------------------------ spinning top
def spinning_top():
    TAN, RED, GRN, WD = "#e2bd74", "#c2352b", "#1f8268", "#b9793f"
    prof = [(0.0045, .010), (.0125, .0155), (.022, .021), (.0335, .028), (.041, .0345), (.0435, .0395), (.0425, .0435), (.0365, .048), (.029, .053), (.021, .058), (.014, .0625)]
    def rat(h):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            if h0 <= h <= h1: return r0 + (r1-r0)*(h-h0)/(h1-h0)
        return prof[-1][0]
    bands = [(.010, TAN), (.0155, RED), (.0185, TAN), (.0225, GRN), (.0255, TAN), (.0290, RED), (.0320, TAN), (.0365, RED), (.0400, TAN), (.0425, TAN), (.0445, RED), (.0475, TAN), (.0500, GRN), (.0525, TAN), (.0555, RED), (.0580, TAN), (.0600, GRN), (.0625, None)]
    body = []
    for i, ((h0, c), (h1, _)) in enumerate(zip(bands, bands[1:])):
        hs = [h0] + [h for _, h in prof if h0 + 1e-4 < h < h1 - 1e-4] + [h1]
        mid = (h0+h1)/2
        body.append(lathe(f"band{i}", [0, mid, 0], [r5([rat(h), h-mid]) for h in hs], c))
    body += [lathe("tip", [0, .006, 0], [[0, -.006], [.0028, -.0045], [.0052, .0052]], RED),
             lathe("neck", [0, .0675, 0], [[.0145, -.0055], [.012, -.001], [.0095, .0022], [.0095, .0055]], RED),
             torus("collar", [0, .0715, 0], .0092, .0016, "#8e241d")]
    knob = [lathe("peg", [0, .089, 0], [[.0055, -.017], [.0062, -.009], [.0082, .005], [.0092, .011], [.008, .0154], [.005, .0176], [0, .0182]], WD)]
    layers = [L("Wood", body, .3), L("Wood_peg", knob, .35)]
    return "Wooden spinning top upright on its red point: turned body in tan, red and green rings, red neck and a plain wooden peg.", tags("spinning_top", ["top", "toy top", "wooden top", "spinner"], {"Wood": painted("lumber"), "Wood_peg": "lumber"}), layers


# ------------------------------------------------------------------ dumbbell
def dumbbell():
    BK, CH = "#404349", "#d6d9dc"
    R = .0815; y = R*.866
    def hexa(n, x, t, d, c, **k): return S("polygon", n, [x, 0, 0], [d, t, d], c, points=6, axis="x", **k)
    def head(sx):
        n = "l" if sx < 0 else "r"
        cap = lambda nm, turn: grp(nm, [hexa("cap", .023+.011, .022, 2*R, BK, cone=.22)], rotate=[0, turn, 0])
        return [grp(n+"_head", [hexa("mid", 0, .05, 2*R, BK, round=.02), cap("out", 0), cap("in", 180), hexa("out_face", .046, .004, 1.5*R, "#45484e"), hexa("in_face", -.046, .004, 1.5*R, "#45484e")],
                    at=[sx*.122, y, 0])]
    bar = [cyl("shaft", [0, y, 0], .0165, .17, CH, axis="x"),
           cyl("grip", [0, y, 0], .0185, .07, "#b9bdc1", axis="x", round=.15),
           ell("swell", [0, y, 0], [.1, .042, .042], "#b9bdc1"),
           torus("knurl", [0, y, 0], .0208, .0012, "#8d9196", axis="x", mode="sub", repeat=lin(5, 1, 1, .012, 0, 0)),
           cyl("collar", [.073, y, 0], .024, .012, CH, axis="x", round=.25, mirror="x")]
    layers = [L("Rubber", head(-1) + head(1), .75), L("Steel", bar, .25, .9)]
    return "Hex dumbbell: two black rubber-coated six-sided heads lying on a flat, chrome handle with a ribbed grip and collars.", tags("dumbbell", ["weight", "hand weight", "gym weight"], {"Rubber": "rubber", "Steel": "steel"}, mount="ground", setting=("home",)), layers


# ------------------------------------------------------------------ playing cards
def pip(n, suit, x, z, s, y, c):
    """Flat suit mark of height about s, top toward -z."""
    t = .0012
    d = lambda nm, px, pz, dia: cyl(nm, [x+px*s, y, z+pz*s], dia*s/2, t, c)
    stem = lambda: S("prism", "stem", [x, y, z+.34*s], [.34*s, t, .34*s], c, rotate=[0, 180, 0])
    if suit in "HS":
        q = 1 if suit == "H" else -1
        kids = [d("a", -.215, -.14*q, .52), d("b", .215, -.14*q, .52),
                S("prism", "point", [x, y, z+.20*s*q], [.93*s, t, .5*s], c, rotate=[0, 0 if q < 0 else 180, 0])]
        if suit == "S": kids.append(stem())
    elif suit == "D":
        kids = [S("polygon", "diamond", [x, y, z], [.72*s, t, s], c, points=4)]
    else:
        kids = [d("top", 0, -.25, .45), d("left", -.24, .09, .45), d("right", .24, .09, .45), d("mid", 0, 0, .25), stem()]
    return grp(n, kids)


def playing_cards():
    W, H, T = .064, .09, .0028
    RED, BLK, CARD = "#c42f2c", "#1f1f22", "#f1eee6"
    cards = []
    pz = .10
    for i, (suit, ang) in enumerate([("H", 26), ("S", 9), ("D", -8), ("C", -25)]):
        c = RED if suit in "HD" else BLK
        y = T/2 + i*(T-.0003); top = y + T/2 + .0002
        a = rd(ang)
        cx, cz = -sin(a)*pz*1.02, pz - cos(a)*pz
        kids = [rrect("card", [0, y, 0], W, H, T, .006, CARD),
                pip("corner", suit, -W/2+.0095, -H/2+.0135, .0125, top, c),
                grp("corner_low", [pip("p", suit, 0, 0, .0125, 0, c)], at=[W/2-.0095, top, H/2-.0135], rotate=[0, 180, 0]),
                pip("big", suit, .002, .004, .030, top, c)]
        cards.append(grp(f"card_{suit}", kids, at=r5([cx, 0, cz]), rotate=[0, ang, 0]))
    layers = [L("Paper", cards, .55)]
    return "Fan of four playing cards lying on the table: heart, spade, diamond and club, each with a big mark and two corner marks; no letters.", tags("playing_cards", ["cards", "deck of cards", "card hand", "poker cards"], {"Paper": "cardboard"}), layers


# ------------------------------------------------------------------ punching bag
def punching_bag():
    BK, BK2, ST = "#3a3b40", "#292a2e", "#cfd4d8"
    r, y1 = .175, 1.06
    leather = [lathe("bag", [0, .53, 0], [[0, -.53], [.12, -.525], [.162, -.505], [.174, -.47], [.176, -.2], [.176, .46], [.170, .505], [.150, .525], [0, .53]], BK),
               torus("seam_low", [0, .095, 0], .176, .004, BK2, mode="sub"),
               torus("seam_high", [0, .93, 0], .176, .004, BK2, mode="sub"),
               torus("top_bead", [0, 1.042, 0], .158, .008, BK2),
               torus("foot_bead", [0, .045, 0], .162, .007, BK2),
               box("back_seam", [0, .51, -.176], [.007, .84, .012], BK2, mode="sub")]
    straps, steel = [], []
    top = 1.50
    for i, a in enumerate((45, 135, 225, 315)):
        ux, uz = sin(rd(a)), cos(rd(a))
        straps.append(grp(f"strap{i}", [rbox("web", [0, .985, r+.002], [.05, .17, .012], BK2, .005),
                                         rbox("fold", [0, 1.07, r-.004], [.05, .028, .026], BK2, .01),
                                         cyl("rivet_a", [0, .93, r+.008], .009, .006, ST, axis="z"),
                                         cyl("rivet_b", [0, .97, r+.008], .009, .006, ST, axis="z")], rotate=[0, a, 0]))
        steel.append(torus(f"dee{i}", [ux*(r-.006), 1.095, uz*(r-.006)], .022, .006, ST, axis="x" if False else "z") )
        a0 = (ux*(r-.006), 1.11, uz*(r-.006)); a1 = (0, top, 0)
        v = [q-p for p, q in zip(a0, a1)]; ln = math.sqrt(sum(q*q for q in v)); n = 12
        tilt = math.degrees(math.atan2(math.hypot(v[0], v[2]), v[1])); step = ln/n
        links = [torus(f"link{j}", [0, (j+.5)*step, 0], .021, .0055, ST, axis="z" if j % 2 else "x") for j in range(n)]
        steel.append(grp(f"chain{i}", links, at=r5(a0), rotate=r5([-tilt, a, 0])))
    steel += [torus("top_ring", [0, top+.022, 0], .030, .0085, ST, axis="z"),
              cyl("swivel", [0, top+.062, 0], .015, .028, ST, round=.3),
              torus("hang_ring", [0, top+.096, 0], .026, .0085, ST, axis="x")]
    layers = [L("Leather", leather + straps, .5), L("Steel", steel, .35, .85)]
    return "Heavy punching bag: black leather cylinder with stitched bands, four webbing straps, four chains meeting in a swivel and hanging ring.", tags("punching_bag", ["boxing bag", "heavy bag", "punch bag", "sandbag"], {"Leather": "leather", "Steel": "steel"}, mount="ceiling", setting=("home",)), layers


ALL = {f.__name__: f for f in (tennis_ball, trophy, spinning_top, dumbbell, playing_cards, punching_bag)}
