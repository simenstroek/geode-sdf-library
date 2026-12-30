"""EV2 b25: sport and play things, real size, in metres.
Usage: python tools/designs/ev2_b25.py [type ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, horn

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
    for i in range(31):
        t = 2 * math.pi * i / 28
        v = (a*cos(t) + b*cos(3*t), 2*math.sqrt(a*b)*sin(2*t), a*sin(t) - b*sin(3*t))
        l = math.sqrt(sum(q*q for q in v))
        pts.append([v[0]/l*(R-.00035), v[1]/l*(R-.00035), v[2]/l*(R-.00035), .0014])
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
    BK, CH = "#4d5058", "#dde0e3"
    R = .0815; y = R*.866
    def hexa(n, x, t, d, c, **k): return S("polygon", n, [x, 0, 0], [d, t, d], c, points=6, axis="x", **k)
    def head(sx):
        n = "l" if sx < 0 else "r"
        h = .046; e = 1.0*R
        chamfer = lathe("chamfer", [0, 0, 0], [[.8*R, -h], [1.06*R, -h+.024], [1.06*R, h-.024], [.8*R, h]], BK, rotate=[0, 0, 90], mode="intersect")
        return [grp(n+"_head", [hexa("hex", 0, 2*h, 2*R, BK, round=.02), chamfer, hexa("out_face", h, .004, 1.3*R, "#5a5e66"), hexa("in_face", -h, .004, 1.3*R, "#5a5e66")], at=[sx*.122, y, 0])]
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
    tri = lambda nm, zc, w, h, turn: S("polygon", nm, [x, y, z+zc*s], [w*s/.866, t, h*s], c, points=3, rotate=[0, turn, 0])
    stem = lambda: tri("stem", .333, .4, .667, 180)
    if suit in "HS":
        q = 1 if suit == "H" else -1
        kids = [d("a", -.215, -.14*q, .52), d("b", .215, -.14*q, .52), tri("point", .147*q, .93, .707, 0 if q > 0 else 180)]
        if suit == "S": kids.append(tri("stem", .41, .42, .6, 180))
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
    BK, BK2, ST = "#494b52", "#303136", "#cfd4d8"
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
        straps.append(grp(f"strap{i}", [rbox("web", [0, .975, r+.003], [.066, .2, .014], BK2, .005),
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


# ------------------------------------------------------------------ hockey stick
def hockey_stick():
    BK, WH, TAPE = "#4c4f57", "#f4f5f6", "#2a2b31"
    ang = 50; ux, uy = cos(rd(ang)), sin(rd(ang))
    Ro = .16; xc = -.43; hx, hy, L_ = xc + Ro*cos(rd(320)) - .023*.766, Ro + Ro*sin(rd(320)) + .023*.643, 1.40
    at = lambda d, off=0.0, z=0.0: r5([hx + ux*d - uy*off, hy + uy*d + ux*off, z])
    def bar(n, d0, d1, w, t, c, off=0.0, **k):
        return box(n, at((d0+d1)/2, off), [d1-d0, w, t], c, rotate=[0, 0, ang], **k)
    stick = [bar("shaft", -.006, L_, .046, .032, BK, round=.15)]
    stripes = grp("graphic", [box(f"stripe{i}", at(d), [w, .085, .0332], WH, rotate=[0, 0, ang - 46]) for i, (d, w) in enumerate([(.76, .006), (.80, .012), (.86, .03), (.915, .01), (.975, .04), (1.035, .012), (1.075, .028), (1.115, .01)])]
                  + [bar("keep", .03, L_, .0465, .0335, WH, round=.15, mode="intersect")])
    stick.append(stripes)
    heel = [horn("heel_bend", [xc, Ro, 0], Ro, .08, .046, 270, 320, .03, BK, round=.1)]
    blade = [rrect("blade", [xc - .12, .04, 0], .25, .08, .024, .016, BK, plane="xy", e=.006),
             box("toe_rise", [xc - .235, .052, 0], [.07, .076, .024], BK, rotate=[0, 0, -20], round=.3),
             cyl("toe", [xc - .256, .059, 0], .043, .024, BK, axis="z", round=.2),
             box("tape", [xc - .14, .045, 0], [.005, .13, .032], "#56595f", mode="seam", blend=.0026, rotate=[0, 0, -14], repeat=lin(9, 1, 1, .021, 0, 0))]
    grip = [bar("wrap", L_ - .19, L_, .052, .04, TAPE, round=.45), bar("knob", L_ - .012, L_ + .016, .06, .048, TAPE, round=.5),
            box("turns", at(L_ - .1), [.004, .07, .045], "#3a3c40", rotate=[0, 0, ang - 20], mode="seam", blend=.0018, repeat=lin(7, 1, 1, .022, 0, 0))]
    pz = .05
    puck = [cyl("puck", [xc - .08, .016, pz + .006], .046, .032, "#484b52", round=.18),
            torus("edge_top", [xc - .08, .024, pz + .006], .046, .0016, "#111214", mode="sub"), torus("edge_low", [xc - .08, .008, pz + .006], .046, .0016, "#111214", mode="sub")]
    layers = [L("Wood", stick + heel + blade, .4), L("Cloth", grip, .85), L("Rubber_puck", puck, .7)]
    tg = tags("hockey_stick", ["ice hockey stick", "puck", "hockey puck", "stick"], {"Wood": painted("plywood"), "Cloth": "cloth", "Rubber_puck": "rubber"}, mount="ground",
              parts={"puck": loose("Rubber_puck")})
    return "Ice hockey stick resting on its blade, shaft rising to the right: black shaft with white stripes, taped grip and butt knob, curved blade with tape turns, puck against the blade.", tg, layers


# ------------------------------------------------------------------ ice skate
def ice_skate():
    BK, BK2, WH, ST, TAN = "#36373c", "#47484f", "#eef0ee", "#c9ced3", "#8a6a45"
    boot = [ell("heel", [0, .128, -.082], [.098, .125, .112], BK),
            ell("instep", [0, .108, -.012], [.097, .092, .17], BK, blend=.022),
            ell("toe", [0, .1, .08], [.094, .076, .16], BK, blend=.02),
            box("ankle", [0, .19, -.074], [.09, .17, .108], BK, bevel=.9, round=.25, blend=.022, rotate=[5, 0, 0]),
            slab("sole_cut", -.1, .1, .076, .4, -.17, .17, BK, mode="intersect"),
            box("throat", [0, .275, -.012], [.056, .12, .07], TAN, round=.4, rotate=[20, 0, 0], mode="sub"),
            ell("opening", [0, .292, -.07], [.064, .12, .08], TAN, mode="sub"),
            slab("top_cut", -.1, .1, .278, .4, -.17, .17, BK, mode="sub"),
            box("toe_seam", [0, .1, .088], [.2, .2, .0001], "#18181b", mode="seam", blend=.0022, rotate=[-22, 0, 0]),
            ell("ankle_seam", [0, .12, -.13], [.14, .17, .11], "#111114", mode="seam", blend=.0022)]
    sole = [rbox("sole", [0, .079, -.082], [.078, .012, .11], "#161618", .004), rbox("sole_front", [0, .079, .048], [.078, .012, .14], "#161618", .004)]
    P = [(.262, -.022), (.172, .032), (.132, .108)]   # (y, z) of the lacing line: steep at the ankle, flatter to the toe
    seg = [math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P, P[1:])]
    def frame_at(t):
        d = t * sum(seg); i = 0
        while i < len(seg)-1 and d > seg[i]: d -= seg[i]; i += 1
        a, b = P[i], P[i+1]; uy, uz = (b[0]-a[0])/seg[i], (b[1]-a[1])/seg[i]
        return a[0]+uy*d, a[1]+uz*d, uz, -uy
    def on(t, off):
        y, z, ny, nz = frame_at(t)
        return y+ny*off, z+nz*off
    for j, (a, b) in enumerate(zip(P, P[1:])):
        dy, dz = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dy, dz); ny, nz = dz/ln, -dy/ln
        tilt = math.degrees(math.atan2(-dy, dz)); my_, mz = (a[0]+b[0])/2, (a[1]+b[1])/2
        def strip(n, x, off, w, h, c, **k):
            return rbox(n, [x, my_+ny*off, mz+nz*off], [w, h, ln+.012], c, .004, rotate=[tilt, 0, 0], **k)
        boot += [strip(f"facing{j}", .027, -.006, .022, .02, BK2, mirror="x"), strip(f"lace_bed{j}", 0, -.012, .045, .022, BK),
                 box(f"fill{j}", [0, my_-ny*.035, mz-nz*.035], [.07, .055, ln+.02], BK, rotate=[tilt, 0, 0], bevel=.5, round=.3, blend=.014)]
    boot += [slab("sole_trim", -.1, .1, .076, .4, -.17, .17, BK, mode="intersect")]
    boot += [box("pull_tab", [0, .278, -.122], [.03, .075, .012], TAN, round=.8, bevel=.6, rotate=[-7, 0, 0]),
             box("tongue_front", [0, .262, -.008], [.054, .09, .014], BK2, round=.6, bevel=.5, rotate=[14, 0, 0])]
    tongue = [box("felt", [0, .264, -.02], [.068, .105, .018], WH, round=.8, bevel=.7, rotate=[14, 0, 0])]
    laces = []
    n = 6
    for i in range(n):
        y0, z0 = on(.04 + i*.165, .006); y1, z1 = on(.04 + (i+1)*.165, .006) if i < n-1 else on(1.0, .002)
        laces += [rod(f"cross{i}a", (-.028, y0, z0), (.028, y1, z1), .0038, WH), rod(f"cross{i}b", (.028, y0, z0), (-.028, y1, z1), .0038, WH),
                  ball(f"eye{i}", [.029, y0-.001, z0-.001], .011, "#b7bcc1", mirror="x")]
    yb, zb = on(0.0, .012)
    laces += [rod("loop_a", (.002, yb, zb+.004), (.033, yb+.012, zb+.003), .0036, WH, mirror="x"), rod("loop_b", (.033, yb+.012, zb+.003), (.028, yb-.004, zb+.008), .0036, WH, mirror="x"), rod("loop_c", (.028, yb-.004, zb+.008), (.002, yb, zb+.004), .0036, WH, mirror="x"),
              rod("tail", (.004, yb, zb), (.036, yb-.045, zb+.028), .0036, WH, mirror="x"), ball("knot", [0, yb, zb+.002], .012, WH)]
    holder = [rbox("plate_back", [0, .067, -.085], [.052, .016, .1], WH, .006), rbox("plate_front", [0, .067, .055], [.052, .016, .13], WH, .006)]
    body = grp("frame", [box("web", [0, .045, 0], [.03, .056, .274], WH, round=.1),
                         box("back_taper", [0, .03, -.165], [.05, .1, .05], WH, rotate=[24, 0, 0], mode="sub"),
                         box("front_taper", [0, .03, .168], [.05, .1, .05], WH, rotate=[-30, 0, 0], mode="sub"),
                         ell("hole_mid", [0, .056, -.008], [.08, .05, .1], WH, mode="sub"),
                         ell("hole_back", [0, .037, -.086], [.08, .019, .052], WH, mode="sub"),
                         ell("hole_front", [0, .037, .078], [.08, .019, .068], WH, mode="sub")])
    holder += [body, cyl("rivet", [.02, .075, -.115], .005, .004, "#9aa0a6", mirror="x"), cyl("rivet2", [.02, .075, .105], .005, .004, "#9aa0a6", mirror="x")]
    blade = [grp("runner", [box("steel", [0, .013, 0], [.007, .026, .29], ST, round=.2),
                            box("heel_round", [0, .026, -.145], [.02, .03, .03], ST, rotate=[45, 0, 0], mode="sub"),
                            box("toe_round", [0, -.002, .15], [.02, .024, .03], ST, rotate=[-35, 0, 0], mode="sub")])]
    layers = [L("Leather", boot + sole, .4), L("Cloth_tongue", tongue, .9), L("Cloth_laces", laces, .8), L("Plastic", holder, .35), L("Steel", blade, .25, .9)]
    tg = tags("ice_skate", ["ice skates", "skate", "hockey skate", "figure skate"], {"Leather": "leather", "Cloth_tongue": "felt", "Cloth_laces": "cloth", "Plastic": "plastic", "Steel": "steel"}, mount="surface", setting=("home",))
    return "Ice hockey skate: black boot with padded white tongue and crossed white laces, white holder with openings, steel blade, toe toward +Z.", tg, layers


# ------------------------------------------------------------------ jump rope
def jump_rope():
    RED, BK, BK2 = "#e0403a", "#3a3b41", "#55575f"
    cx, cz, R = .02, -.11, .15; r = .0068
    rope = [torus("coil_a", [cx, r, cz], R, r, RED), torus("coil_b", [cx+.008, r+.0085, cz+.006], R-.006, r, "#c92f2b"),
            torus("coil_c", [cx-.006, r+.004, cz-.008], R-.016, r, RED), torus("coil_d", [cx+.003, r+.0145, cz-.001], R-.013, r, RED)]
    handles, ends = [], []
    for i, (px, pz, yaw) in enumerate([(-.11, .165, -12), (.075, .2, 6)]):
        # handle along its own +z (towards the rope), turned about y so +z points back right
        yw = 180 + yaw
        dx, dz = sin(rd(yw)), cos(rd(yw))
        kids = [cyl("grip", [0, .022, -.012], .0205, .10, BK, axis="z", round=.15),
                torus("rib", [0, .022, -.02], .0208, .0022, "#17181b", axis="z", mode="sub", repeat=lin(1, 1, 6, 0, 0, .011)),
                cyl("butt", [0, .022, -.07], .022, .022, BK2, axis="z", round=.35),
                cyl("butt_hole", [0, .022, -.083], .012, .012, "#101013", axis="z", mode="sub"),
                cyl("waist", [0, .022, .048], .0145, .022, BK2, axis="z"),
                S("cylinder", "flare_a", [0, .022, .064], [.034, .012, .034], BK2, axis="z", round=.2),
                S("cylinder", "flare_b", [0, .022, .074], [.040, .012, .040], BK2, axis="z", round=.2)]
        handles.append(grp(f"handle{i}", kids, at=r5([px, 0, pz]), rotate=[0, yw, 0]))
        ends.append((px + dx*.076, pz + dz*.076, dx, dz))
    (x0, z0, ax, az), (x1, z1, bx, bz) = ends
    leads = [spl("lead_a", [[x0-ax*.01, .022, z0-az*.01, r], [x0+ax*.04, .010, z0+az*.04, r], [cx-R+.012, r+.006, cz+.045, r], [cx-R+.004, r+.008, cz-.03, r]], RED),
             spl("lead_b", [[x1-bx*.01, .022, z1-bz*.01, r], [x1+bx*.04, .009, z1+bz*.04, r], [cx+R-.012, r+.004, cz+.05, r], [cx+R-.004, r+.006, cz-.02, r]], RED)]
    rope.append(fine("leads", leads, 2))
    layers = [L("Plastic", rope, .35), L("Rubber_handles", handles, .65)]
    tg = tags("jump_rope", ["skipping rope", "rope", "skip rope"], {"Plastic": "plastic", "Rubber_handles": "rubber"}, mount="ground")
    return "Jump rope lying on the floor: red cord in a loose coil, two black ribbed handles with flared collars side by side in front.", tg, layers


# ------------------------------------------------------------------ football helmet
def football_helmet():
    WH, GR, TAN, DK = "#eef0ee", "#aab0b8", "#c9b48f", "#3b3d42"
    cy = .143
    def opening(c, grow=0.0):
        return cyl("face", [0, .068, .155], .098 + grow, .4, c, axis="x", mode="sub")
    base = lambda c: slab("base", -.2, .2, .012, .4, -.2, .2, c, mode="intersect")
    shell = [ell("outer", [0, cy, -.004], [.252, .262, .296], WH),
             ell("inner", [0, cy, -.004], [.232, .242, .276], "#55575c", mode="sub"),
             base(WH), opening(WH),
             cyl("neck", [0, -.02, -.175], .10, .4, WH, axis="x", mode="sub"),
             cyl("ear", [0, .093, -.018], .022, .34, DK, axis="x", mode="sub"),
             box("ear_slot", [0, .06, -.035], [.34, .034, .017], DK, rotate=[35, 0, 0], round=.6, mode="sub"),
             grp("vents", [box("vent", [.045, .26, .03], [.018, .08, .045], DK, round=1, mirror="x")], mode="sub"),
             box("vent_back", [.035, .2, -.14], [.016, .05, .08], DK, round=1, rotate=[35, 0, 0], mirror="x", mode="sub"),
             box("ridge", [.022, .24, 0], [.004, .14, .36], "#c6c9c8", mirror="x", mode="seam", blend=.0022)]
    pads = [ell("o", [0, cy, -.004], [.234, .244, .278], TAN), ell("i", [0, cy, -.004], [.196, .206, .236], "#a8916c", mode="sub"),
            base(TAN), opening(TAN, .012), cyl("neck", [0, -.02, -.175], .112, .4, TAN, axis="x", mode="sub"),
            cyl("ear", [0, .093, -.018], .025, .34, TAN, axis="x", mode="sub"),
            grp("gaps", [box("gap", [0, .2, 0], [.3, .012, .34], "#6d5d45")], mode="sub"),
            box("mid_gap", [0, .23, 0], [.014, .14, .34], "#6d5d45", mode="sub"),
            ell("jaw_pad", [.09, .05, .0], [.035, .06, .075], TAN, mirror="x")]
    r = .0056
    def bar(n, pts): return spl(n, [[*p, r] for p in pts], GR)
    def cross(n, y, xe, ze, zf, dyf=0.0):
        return bar(n, [(-xe, y, ze), (-xe*.82, y+dyf*.6, zf-.055), (0, y+dyf, zf), (xe*.82, y+dyf*.6, zf-.055), (xe, y, ze)])
    bars = [cross("brow", .138, .117, .048, .168, .006), cross("mid", .09, .114, .042, .198, 0),
            cross("low", .052, .101, .042, .196, -.004), cross("chin", .031, .084, .052, .162, -.012)]
    cage = [fine("bars", bars + [bar("nose", [(.032, .145, .164), (.032, .09, .193), (.032, .05, .19)]), bar("nose_l", [(-.032, .145, .164), (-.032, .09, .193), (-.032, .05, .19)]),
                                 bar("side", [(.09, .14, .12), (.094, .075, .152), (.082, .022, .11)]), bar("side_l", [(-.09, .14, .12), (-.094, .075, .152), (-.082, .022, .11)])], 3),
            rbox("clip_top", [0, .175, .138], [.085, .016, .016], GR, .005),
            rod("post", (.03, .175, .138), (.032, .141, .163), .0055, GR, mirror="x"),
            cyl("clip_side", [.116, .09, .046], .019, .016, "#c3c7cc", axis="x", mirror="x", round=.3),
            cyl("screw", [.126, .09, .046], .007, .006, "#70757c", axis="x", mirror="x")]
    strap = [rod("upper", (.115, .1, -.005), (.108, .055, .045), .007, WH, mirror="x"),
             rod("lower", (.108, .055, .045), (.062, .014, .078), .007, WH, mirror="x"),
             rod("tab", (.11, .04, -.05), (.106, .055, .045), .006, WH, mirror="x"),
             rbox("cup", [0, .012, .095], [.075, .024, .045], WH, .011),
             rod("chin_band", (-.064, .014, .08), (.064, .014, .08), .0068, WH),
             rbox("buckle", [.119, .072, .022], [.012, .02, .022], GR, .003, rotate=[-45, 0, 0], mirror="x")]
    layers = [L("Plastic", shell, .2), L("Foam", pads, .9), L("Steel", cage, .4, .5), L("Plastic_strap", strap, .5)]
    tg = tags("football_helmet", ["helmet", "american football helmet", "gridiron helmet", "sports helmet"], {"Plastic": painted("plastic"), "Foam": "foam", "Steel": painted("steel"), "Plastic_strap": "plastic"},
              setting=("home",), sockets={"worn": {"fits": "head", "at": [0, .15, -.004], "size": .2}})
    return "American football helmet: white shell with face opening, ear holes and vents, tan padding inside, grey bar face mask and white chin strap.", tg, layers


# ------------------------------------------------------------------ skis
def skis():
    RED, BK, SV, ALU = "#d93a35", "#232427", "#c6cbd0", "#c9ced4"
    T = .022; y = T/2
    def ski(n, x):
        sc = 19.0
        body = [box("deck", [0, y, -.08], [.104, T, 1.54], RED),
                cyl("waist", [sc + .034, y, -.12], sc, .1, RED, mirror="x", mode="sub"),
                box("tail_cut", [.062, y, -.85], [.03, .05, .06], RED, rotate=[0, 45, 0], mirror="x", mode="sub")]
        tip = [rbox("rise1", [0, y+.008, .726], [.101, T, .085], RED, .002, rotate=[-11, 0, 0]),
               box("rise2", [0, y+.0265, .80], [.096, T, .08], RED, rotate=[-22, 0, 0]),
               cyl("nose", [0, y+.0415, .837], .048, T, RED, rotate=[-22, 0, 0])]
        def mark(nm, z0, z1, w):
            a = math.atan2(-w/2, z1-z0); B = .2
            nx, nz = abs(cos(a)), -sin(a) * (1 if cos(a) > 0 else -1)
            return grp(nm, [box("field", [0, T, (z0+z1)/2], [w, .003, abs(z1-z0)], BK),
                            box("side", [w/4 + nx*B/2, T, (z0+z1)/2 + nz*B/2], [B, .03, 1.2], BK, rotate=[0, math.degrees(a), 0], mirror="x", mode="sub")])
        art = [mark("tail_arrow", -.79, -.34, .084), mark("tail_arrow2", -.02, -.34, .05), mark("mid_arrow", .12, .60, .07),
               box("tail_tip", [0, T+.0002, -.815], [.074, .0024, .05], BK), box("nose_cap", [0, y+.049, .858], [.05, .0028, .035], BK, rotate=[-22, 0, 0])]
        return grp(n, body + tip + art, at=[x, 0, 0])
    def binding(x):
        kids = [rbox("rail", [0, T+.006, -.10], [.05, .014, .36], "#3b3d42", .004),
                rbox("toe_base", [0, T+.02, .035], [.064, .026, .085], BK, .008),
                rbox("toe_cup", [0, T+.042, .062], [.072, .028, .034], BK, .01),
                rbox("toe_wing", [.028, T+.038, .035], [.018, .022, .05], BK, .007, mirror="x"),
                rbox("heel_base", [0, T+.022, -.235], [.064, .03, .11], BK, .008),
                rbox("heel_tower", [0, T+.048, -.25], [.058, .034, .05], BK, .012),
                rbox("heel_lever", [0, T+.064, -.30], [.038, .014, .072], BK, .006, rotate=[-14, 0, 0]),
                rod("brake", (.038, T+.016, -.155), (.058, .007, -.20), .006, BK, mirror="x"),
                rod("brake_bar", (-.04, T+.016, -.155), (.04, T+.016, -.155), .006, BK)]
        return grp("binding", kids, at=[x, 0, 0])
    def caps(x):
        return grp("caps", [cyl("toe_dial", [0, T+.057, .062], .02, .007, SV, round=.3), cyl("toe_dot", [0, T+.061, .062], .009, .004, RED),
                            cyl("heel_dial", [0, T+.066, -.25], .017, .007, SV, round=.3),
                            rbox("toe_plate", [0, T+.014, -.04], [.036, .008, .035], SV, .002), rbox("heel_plate", [0, T+.014, -.165], [.036, .008, .03], SV, .002)], at=[x, 0, 0])
    X = .058
    planks = [ski("ski_left", -X), ski("ski_right", X)]
    tie = [rbox("strap", [0, T/2, -.845], [.05, T+.008, .02], BK, .004)]
    poles, grips = [], []
    for i, (xa, za, xb, zb) in enumerate([(.15, -.82, .17, .36), (.215, -.80, .235, .38)]):
        dx, dz = xb-xa, zb-za; l = math.hypot(dx, dz); ux, uz = dx/l, dz/l; h = .016
        p = lambda d: (xa+ux*d, h, za+uz*d)
        poles += [rod(f"shaft{i}", p(.05), p(l), .009, ALU), rod(f"tip{i}", p(0), p(.06), .006, "#8c9298")]
        grips += [rod(f"grip{i}", p(l-.02), p(l+.13), .0155, BK, round=.6), ball(f"knob{i}", list(p(l+.13)), [.036, .032, .036], BK),
                  rod(f"basket{i}", p(.093), p(.107), .034, BK),
                  torus(f"loop{i}", [p(l+.15)[0]+.012, .007, p(l+.15)[2]+.022], .032, .0065, BK)]
    link = [rod("basket_tie", (.10, .012, -.72), (.232, .016, -.72), .008, BK)]
    layers = [L("Plastic", planks, .25), L("Plastic_bindings", [binding(-X), binding(X)] + tie, .5), L("Steel", [caps(-X), caps(X)], .3, .8),
              L("Aluminium", poles, .3, .85), L("Rubber", grips + link, .6)]
    tg = tags("skis", ["ski", "pair of skis", "ski poles", "alpine skis"], {"Plastic": painted("plastic"), "Plastic_bindings": "plastic", "Steel": "steel", "Aluminium": "aluminium", "Rubber": "rubber"}, mount="ground")
    return "Pair of alpine skis lying side by side with upturned tips to the front, red with black arrow graphics, toe and heel bindings, and two poles with grips, straps and baskets beside them.", tg, layers


# ------------------------------------------------------------------ snorkel and mask
def snorkel():
    NV, SIL, SIL2, LENS = "#26365a", "#dde4e8", "#c4ced4", "#8fa6b4"
    my = .192
    def lens(n, sx, grow, depth, c, z=0.0, **k):
        mode = k.pop("mode", "add")
        nx, ny = -sx*.6, -.8
        px, py = sx*.024 + nx*grow, my-.022 + ny*grow
        return grp(n, [box("glass", [sx*.043, my, z], [.078 + 2*grow, depth, .07 + 2*grow], c, rotate=[90, 0, 0], bevel=.75),
                       box("nose_cut", [px + nx*.04, py + ny*.04, z], [.08, .08, depth+.01], c, rotate=[0, 0, math.degrees(math.atan2(ny, nx))], mode="sub")], mode=mode)
    frame = [lens("o", -1, .008, .03, NV), lens("o2", 1, .008, .03, NV),
             box("bridge", [0, my+.014, 0], [.03, .022, .03], NV),
             lens("i", -1, -.001, .1, NV, mode="sub"), lens("i2", 1, -.001, .1, NV, mode="sub")]
    buckles = [rbox("buckle", [.092, my+.002, -.012], [.016, .044, .026], NV, .005, mirror="x"),
               rbox("bar", [.102, my+.002, -.012], [.008, .03, .016], "#3c4f78", .002, mirror="x"),
               rbox("clip", [.114, my+.002, -.012], [.026, .03, .022], NV, .005)]
    glass = [lens("glass_l", -1, .001, .005, LENS, .002), lens("glass_r", 1, .001, .005, LENS, .002)]
    skirt = [lens("s", -1, .012, .04, SIL, -.028), lens("s2", 1, .012, .04, SIL, -.028), box("mid", [0, my+.004, -.028], [.06, .074, .04], SIL, round=.3),
             ell("brow", [0, my+.026, -.033], [.17, .066, .042], SIL), ell("cheek", [0, my-.028, -.033], [.11, .07, .042], SIL),
             lens("h", -1, -.004, .1, SIL2, -.03, mode="sub"), lens("h2", 1, -.004, .1, SIL2, -.03, mode="sub"),
             grp("nose", [ell("bulb", [0, my-.043, -.004], [.046, .04, .046], SIL),
                          box("ridge", [0, my-.018, -.004], [.02, .062, .026], SIL, round=.8, rotate=[-18, 0, 0], blend=.014)]),
             grp("strap", [cyl("o", [0, my, -.045], .098, .03, SIL2), cyl("i", [0, my, -.045], .09, .05, SIL2, mode="sub"),
                           slab("back_half", -.2, .2, 0, .4, -.3, -.04, SIL2, mode="intersect")])]
    tx, tz, r = .132, -.012, .0125
    tube = [spl("upper", [[.11, .372, tz, .0115], [.128, .33, tz, r], [tx+.002, .28, tz, r], [tx, .21, tz, r], [tx, .155, tz, r]], NV),
            rod("band", (tx, .175, tz), (tx, .207, tz), .0155, NV)]
    cap = [rod("cap", (.1005, .392, tz), (.114, .364, tz), .015, SIL, round=.5),
           torus("cap_ring", [.1145, .362, tz], .0125, .0035, SIL2)]
    path = [(tx, .157), (tx-.001, .138), (tx-.005, .12), (tx-.012, .103), (tx-.022, .087), (tx-.034, .074), (tx-.047, .062)]
    flex = []
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(path, path[1:])):
        mx, myy = (x0+x1)/2, (y0+y1)/2; dx, dy = x1-x0, y1-y0; l = math.hypot(dx, dy); ux, uy = dx/l, dy/l
        flex += [rod(f"core{i}", (x0, y0, tz), (x1, y1, tz), .0118, SIL2, round=.5),
                 rod(f"rib{i}", (mx-ux*.005, myy-uy*.005, tz), (mx+ux*.005, myy+uy*.005, tz), .0158, SIL, round=.4)]
    elbow = [spl("elbow", [[.086, .063, tz, .014], [.06, .042, tz, .0145], [.034, .027, tz, .0145], [.012, .022, tz, .0145]], NV),
             rod("collar", (.089, .066, tz), (.072, .051, tz), .018, NV),
             rod("purge", (.022, .022, tz), (-.004, .019, tz), .019, NV, round=.45),
             rod("neck", (.026, .03, tz), (.02, .05, tz), .012, NV)]
    mouth = [rod("stem", (.021, .046, tz), (.017, .064, tz), .0115, SIL),
             ell("tray", [.016, .07, tz], [.046, .016, .03], SIL),
             rod("bite", (.002, .072, tz), (-.008, .093, tz), .0065, SIL, round=.8),
             rod("bite2", (.03, .072, tz), (.04, .093, tz), .0065, SIL, round=.8)]
    layers = [L("Plastic", frame + buckles + tube + elbow, .3), L("Glass", glass, .08, .3), L("Rubber", skirt + flex + cap + mouth, .25)]
    tg = tags("snorkel", ["diving mask", "snorkel and mask", "dive mask", "goggles"], {"Plastic": "plastic", "Glass": "clear_glass", "Rubber": "rubber"}, setting=("home",))
    return "Diving mask standing upright with a snorkel at its right side: navy frame with two lenses, clear silicone skirt, nose pocket and strap, corrugated lower tube and mouthpiece.", tg, layers


# ------------------------------------------------------------------ stuffed bunny
def stuffed_bunny():
    TAN, CREAM, PINK, EYE, ST = "#d9bb98", "#f2e4cc", "#d79386", "#1b1512", "#7a5a44"
    body = [ell("belly", [0, .088, -.008], [.142, .15, .122], TAN),
            ell("chest", [0, .138, -.002], [.11, .11, .095], TAN, blend=.03),
            box("belly_seam", [0, .08, .06], [.0001, .14, .08], "#a98766", mode="seam", blend=.0022)]
    leg = [spl("leg", [[.045, .046, -.005, .042], [.074, .04, .05, .033], [.094, .048, .1, .036]], TAN, blend=.008),
           ell("heel", [.096, .05, .108], [.074, .086, .05], TAN, blend=.012)]
    arm = [spl("arm", [[.043, .165, .0, .027], [.078, .128, .016, .026], [.088, .09, .04, .024], [.084, .07, .058, .025]], TAN)]
    head = [ell("skull", [0, .248, .004], [.142, .124, .12], TAN),
            ell("cheek", [.028, .228, .028], [.076, .064, .07], TAN, blend=.02, mirror="x"),
            ell("muzzle", [0, .226, .052], [.05, .036, .032], TAN, blend=.012)]
    def ear_shape(n, c, dz, k):
        return [ell("top", [.062, .29, -.004+dz], [.074*k, .042*k, .03], c, rotate=[0, 0, -38]),
                ell("flap", [.101, .245, -.004+dz], [.062*k, .132*k, .03], c, blend=.022, rotate=[0, 0, 22]),
                ell("tip", [.123, .208, -.004+dz], [.052*k, .07*k, .028], c, blend=.018, rotate=[0, 0, 12])]
    ears = grp("ear", ear_shape("outer", TAN, 0, 1.0), mirror="x")
    nose = [ell("nose", [0, .236, .0695], [.019, .013, .012], PINK),
            rod("mouth_v", (0, .231, .072), (0, .218, .068), .0017, ST),
            rod("mouth_s", (0, .2185, .068), (.012, .212, .064), .0017, ST, mirror="x")]
    main = [grp("Body", body), grp("Legs", leg, mirror="x"), grp("Arms", arm, mirror="x"), grp("Head", head), ears] + nose
    cream = [grp("inner_ear", [ell("flap_in", [.105, .238, .0075], [.036, .098, .014], CREAM, rotate=[0, 0, 22]),
                               ell("tip_in", [.123, .214, .0072], [.03, .05, .012], CREAM, blend=.012, rotate=[0, 0, 12])], mirror="x"),
             ell("pad", [.096, .05, .135], [.052, .064, .011], CREAM, mirror="x"),
             ell("tail", [0, .055, -.07], [.052, .05, .042], CREAM)]
    eyes = [ell("eye", [.032, .262, .0585], [.0155, .017, .012], EYE, mirror="x"),
            ball("glint", [.0345, .266, .0642], .0042, "#f4f4f0", mirror="x")]
    layers = [L("Cloth", main, .95), L("Cloth_cream", cream, .95), L("Plastic", eyes, .12)]
    tg = tags("stuffed_bunny", ["bunny toy", "plush bunny", "stuffed rabbit", "soft toy", "plushie"], {"Cloth": "cloth", "Cloth_cream": "cloth", "Plastic": "plastic"},
              setting=("home",), depicts="rabbit", sockets={"head": {"takes": "head", "at": [0, .29, .004], "size": .115}})
    return "Plush toy bunny sitting with its legs out: smooth tan body and round head, long lop ears with cream insides, cream foot pads and tail, bead eyes, pink nose.", tg, layers


# ------------------------------------------------------------------ pinata
def pinata():
    PI, BL, YE, PU, OR, WH, BK, BR = "#ee5c9f", "#2fb3d8", "#f6c22d", "#9457b4", "#f48a28", "#f6f3ea", "#1c1a1c", "#8a5530"
    def bands(n, centre, size, levels, cols, drops=14, tilt=0.0, d=.02, hang=True):
        """Horizontal paper frill bands on an ellipsoid: each band a slice, with tufts hanging from its lower edge."""
        out = []
        cx, cy, cz = centre; a, b, c = size[0]/2, size[1]/2, size[2]/2
        for i, (y0, y1) in enumerate(zip(levels, levels[1:])):
            col = cols[i % len(cols)]; g = .0032 if i % 2 == 0 else 0
            out.append(grp(f"{n}{i}", [ell("e", centre, [size[0]+2*g, size[1]+2*g, size[2]+2*g], col),
                                       slab("s", cx-.3, cx+.3, y0, y1+.0015, cz-.3, cz+.3, col, mode="intersect")]))
            if not hang or not drops: continue
            yy = y0 + .001; q = 1 - ((yy-cy)/b)**2
            if q <= .08: continue
            q = math.sqrt(q)
            m = max(6, round(drops*q))
            for j in range(m):
                t = 2*math.pi*(j + .5*(i % 2))/m
                out.append(ell(f"{n}{i}_t{j}", [cx + (a*q+g-.003)*sin(t), yy-.004, cz + (c*q+g-.003)*cos(t)], [d*.8, d*1.75, d*.8], col))
        return out
    paper = []
    # body
    paper += bands("body", (0, .228, -.035), (.15, .15, .27), [.152, .177, .201, .225, .249, .273, .304], [YE, YE, PI, PI, BL, PI], drops=26, d=.022)
    # neck and head
    paper += bands("neck", (0, .305, .072), (.098, .16, .092), [.23, .262, .294, .326, .358, .39], [PI, BL, PU, PI, YE], drops=12, d=.019)
    paper += bands("head", (0, .392, .11), (.108, .108, .122), [.337, .364, .391, .418, .447], [YE, YE, YE, BL], drops=11, d=.015)
    # legs
    for i, (x, z) in enumerate([(.044, .05), (-.044, .05), (.044, -.12), (-.044, -.12)]):
        for j, col in enumerate([PU, BL, YE, PI]):
            y0 = j*.043; r = .031
            paper.append(lathe(f"leg{i}_{j}", [x, y0+.024, z], [[0, -.024], [r*.9, -.023], [r*1.16, -.016], [r*.82, .014], [r*.8, .025], [0, .026]], col))
        paper.append(cyl(f"hip{i}", [x*.92, .175, z*.97], .028, .03, BL if z < 0 else YE))
    # ears
    for sx in (-1, 1):
        n = "l" if sx < 0 else "r"
        paper.append(grp("ear_"+n, [grp("base", [ell("e", [0, .045, 0], [.046, .12, .028], YE), slab("s", -.1, .1, -.05, .05, -.1, .1, YE, mode="intersect")]),
                                   grp("tip", [ell("e", [0, .045, 0], [.046, .12, .028], PI), slab("s", -.1, .1, .05, .15, -.1, .1, PI, mode="intersect")]),
                                   ell("tuft", [0, .05, 0], [.052, .02, .033], PI)],
                        at=[sx*.033, .428, .088], rotate=[-8, 0, -sx*13]))
    # saddle
    paper += [rbox("saddle", [0, .301, -.045], [.098, .02, .092], BL, .009),
              rbox("saddle_flap", [.066, .278, -.045], [.016, .055, .076], BL, .007, rotate=[0, 0, 24], mirror="x"),
              ell("saddle_tuft", [.077, .252, -.045], [.016, .026, .018], WH, mirror="x", repeat=lin(1, 1, 3, 0, 0, .024)),
              rbox("saddle_top", [0, .312, -.045], [.06, .008, .052], PI, .003)]
    # muzzle, eyes, nostrils
    paper += [ell("muzzle", [0, .372, .174], [.074, .062, .075], OR),
              ell("muzzle_end", [0, .37, .204], [.058, .048, .022], "#f79b3f"),
              ell("nostril", [.014, .378, .2142], [.011, .015, .006], "#6b3411", mirror="x"),
              ell("eye_white", [.0505, .405, .133], [.014, .04, .036], WH, mirror="x"),
              ell("pupil", [.0568, .404, .137], [.007, .026, .023], BK, mirror="x"),
              ball("glint", [.0604, .41, .141], .0055, WH, mirror="x"),
              grp("bridle", [ell("o", [0, .372, .174], [.079, .067, .08], BR), slab("band", -.1, .1, .3, .45, .163, .175, BR, mode="intersect")]),
              rod("cheek_strap", (.035, .37, .169), (.052, .392, .10), .0055, BR, mirror="x")]
    # tail strands
    for i, (col, dx) in enumerate(zip([OR, BL, PI, YE, PU, "#4fbf78"], [-.028, -.017, -.006, .006, .017, .028])):
        a = (dx*.3, .262, -.162); m = (dx*.8, .245 - abs(dx)*.3, -.197 - (i % 2)*.006); b = (dx*1.5, .15 + (i % 3)*.015, -.208 - (i % 2)*.008)
        paper += [rod(f"tail{i}a", a, m, .0058, col, round=.8), rod(f"tail{i}b", m, b, .0052, col, round=.8)]
    cord = [torus("base", [0, .318, -.008], .009, .004, "#c8a46e", axis="x")]
    loop = [spl("loop", [[0, .318, -.006, .0046], [0, .40, -.028, .0046], [0, .50, -.028, .0046], [0, .545, -.008, .0046], [0, .50, .012, .0046], [0, .40, .01, .0046], [0, .318, -.006, .0046]], "#c8a46e")]
    cord.append(fine("cord", loop, 3))
    layers = [L("Paper", paper, .9), L("Rope", cord, .9)]
    tg = tags("pinata", ["donkey pinata", "party pinata", "candy pinata"], {"Paper": "paper", "Rope": "cloth"}, mount="ceiling", setting=("home",), hollow=("Paper",),
              depicts="donkey", sockets={"head": {"takes": "head", "at": [0, .436, .11], "size": .09}})
    return "Donkey pinata: body, neck and head in bands of coloured paper frills, frilled legs, striped ears, orange muzzle with bridle, blue saddle, rainbow tail and a hanging cord.", tg, layers


# ------------------------------------------------------------------ swim fins
def swim_fins():
    BK, BK2, BLUE, NV = "#4b4e56", "#62666f", "#2f8be0", "#1f2733"
    z0, z1, w0, w1 = -.05, .29, .052, .108
    def side_cut(n, a, b, c, B=.3):
        """Cuts away what lies outside the line a -> b (x, z) on the +x side, both sides."""
        dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); nx, nz = dz/l, -dx/l
        if nx < 0: nx, nz = -nx, -nz
        return box(n, [(a[0]+b[0])/2 + nx*B/2, .012, (a[1]+b[1])/2 + nz*B/2], [B, .1, .6], c, rotate=[0, math.degrees(math.atan2(dx, dz)), 0], mirror="x", mode="sub")
    def plate(n, pts_w0, pts_w1, a, b, y, t, c, *extra):
        return grp(n, [slab("field", -pts_w1, pts_w1, y-t/2, y+t/2, a, b, c), side_cut("side", (pts_w0, a), (pts_w1, b), c), *extra])
    blade = [plate("blade", w0, w1, z0, z1, .011, .014, BLUE,
                   box("notch", [0, .011, z1+.03], [.075, .05, .075], BLUE, rotate=[0, 45, 0], mode="sub"),
                   box("corner", [w1, .011, z1], [.035, .05, .035], BLUE, rotate=[0, 45, 0], mirror="x", mode="sub"))]
    trim = []
    trim += [rod("rail", (w0-.002, .012, z0), (w1-.008, .012, z1-.022), .0095, BK, round=.8, mirror="x"),
             rod("slit", (.028, .0175, z0+.11), (.062, .0175, z1-.045), .0048, BK, round=1, mirror="x"),
             grp("centre", [plate("panel", .006, .05, z0+.14, z1-.035, .0176, .004, BK), cyl("head", [0, .0176, z0+.14], .007, .004, BK)]),
             plate("throat", .045, .02, z0-.01, z0+.075, .019, .006, BK)]
    shell = [ell("hull", [0, .026, -.145], [.108, .098, .24], BK),
             ell("neck", [0, .016, -.055], [.11, .05, .11], BK, blend=.02),
             slab("floor", -.1, .1, .0, .2, -.262, .02, BK, mode="intersect"),
             ell("mouth", [0, .075, -.205], [.072, .084, .11], NV, mode="sub"),
             ell("toe_hole", [0, .042, -.045], [.062, .03, .06], NV, mode="sub")]
    lip = [grp("lip", [ell("o", [0, .026, -.145], [.113, .103, .245], BK2), ell("i", [0, .026, -.145], [.09, .08, .22], BK2, mode="sub"),
                       slab("band", -.1, .1, .045, .2, -.2, .0, BK2, mode="intersect"), ell("mouth", [0, .075, -.205], [.076, .088, .114], NV, mode="sub"),
                       slab("front", -.1, .1, 0, .2, -.14, .1, BK2, mode="sub")])]
    X = .083
    def fin(layer_kids, n): return grp(n, [grp("turned", layer_kids, at=[X, 0, 0], rotate=[0, 6, 0])], mirror="x")
    layers = [L("Rubber", [fin([grp("pocket", shell)] + lip + trim, "pockets")], .6), L("Plastic", [fin(blade, "blades")], .3)]
    tg = tags("swim_fins", ["flippers", "swimming fins", "diving fins", "flipper"], {"Rubber": "rubber", "Plastic": "plastic"}, mount="ground")
    return "Pair of swim fins lying flat: black rubber foot pockets, blue blades widening to a notched tip with black side rails and channels, toes splayed outward.", tg, layers


# ------------------------------------------------------------------ treadmill
def treadmill():
    FR, DK, DK2, BLT, BK, SV = "#9aa0a8", "#474a51", "#5f646c", "#232427", "#26272b", "#c9ced3"
    z0, z1 = -.50, .82
    deck = [rbox("rail", [.34, .12, (z0+z1)/2], [.1, .11, z1-z0], DK, .018, mirror="x"),
            rbox("trim", [.345, .178, (z0+z1)/2+.02], [.066, .012, z1-z0-.08], FR, .004, mirror="x"),
            slab("bed", -.3, .3, .07, .145, z0, z1-.05, BK),
            rbox("tail", [.34, .112, z1-.01], [.11, .12, .1], DK2, .03, mirror="x"),
            cyl("foot", [.34, .035, z1-.06], .035, .07, BK, mirror="x", round=.2),
            rbox("foot_front", [.34, .033, z0+.04], [.09, .066, .12], BK, .012, mirror="x"),
            slab("cross", -.3, .3, .05, .09, .3, .36, BK)]
    belt = [rrect("belt", [0, .152, (z0+z1)/2-.02], .556, z1-z0-.04, .026, .004, BLT),
            box("splice", [0, .165, .28], [.6, .004, .012], "#34363b")]
    roller = [cyl("roller", [0, .115, z1-.02], .046, .574, SV, axis="x"), cyl("cap", [.29, .115, z1-.02], .025, .012, DK2, axis="x", mirror="x")]
    hood = [grp("hood", [rbox("shell", [0, .175, -.66], [.8, .2, .36], DK, .06),
                         box("slope", [0, .33, -.47], [1, .14, .24], DK2, rotate=[28, 0, 0], mode="sub")]),
            rbox("lid_line", [0, .268, -.68], [.56, .02, .2], DK2, .008),
            rbox("plate", [0, .28, -.68], [.18, .008, .035], SV, .003),
            rbox("base_end", [.34, .045, -.79], [.09, .09, .1], BK, .015, mirror="x")]
    posts = [rod("post", (.355, .16, -.53), (.355, 1.14, -.71), .036, FR, round=.2, mirror="x"),
             rbox("shoe", [.36, .2, -.54], [.1, .14, .16], DK, .02, mirror="x"),
             rod("brace", (-.355, 1.02, -.688), (.355, 1.02, -.688), .022, DK2)]
    rails = [spl("grip", [[.355, 1.12, -.715, .033], [.36, 1.20, -.66, .032], [.36, 1.17, -.50, .03], [.35, 1.12, -.34, .029], [.34, 1.095, -.28, .029]], BK, mirror="x"),
             rod("front_bar", (-.36, 1.17, -.68), (.36, 1.17, -.68), .028, BK),
             spl("short", [[.358, 1.04, -.69, .024], [.34, 1.05, -.60, .023], [.24, 1.055, -.58, .023]], BK, mirror="x")]
    tilt = 38
    def on(x, v, h):  # panel coordinates: v up the panel, h out of it
        c_, s_ = cos(rd(tilt)), sin(rd(tilt))
        return [x, 1.30 + v*c_ + h*s_, -.71 - v*s_ + h*c_]
    def pb(n, x, v, h, w, t, ht, c, r=.012): return rbox(n, on(x, v, h), [w, ht, t], c, r, rotate=[-tilt, 0, 0])
    console = [pb("body", 0, 0, 0, .46, .075, .29, BK, .025), pb("face", 0, .0, .034, .42, .012, .25, DK, .006),
               pb("bezel", 0, .022, .042, .29, .012, .17, BK, .008),
               pb("tray", 0, -.155, .045, .42, .08, .03, DK2, .01),
               rbox("neck", [0, 1.185, -.69], [.24, .09, .07], DK, .02),
               pb("speaker_l", -.175, .02, .04, .035, .008, .11, BK), pb("speaker_r", .175, .02, .04, .035, .008, .11, BK)]
    for i, x in enumerate((-.12, -.08, -.04, .04, .08, .12)):
        console.append(pb(f"key{i}", x, -.088, .043, .028, .008, .026, SV if i % 3 else "#e0872f", .003))
    console.append(pb("stop", 0, -.156, .088, .06, .012, .022, "#cf3a32", .004))
    screen = [pb("screen", 0, .022, .0485, .25, .004, .13, "#3f82c4", .001),
              pb("graph", -.03, .0, .0512, .14, .002, .012, "#a9d4f2", .0005), pb("graph2", -.055, .045, .0512, .09, .002, .022, "#a9d4f2", .0005),
              pb("graph3", .07, .035, .0512, .06, .002, .045, "#8cc3ee", .0005)]
    layers = [L("Steel", posts + [grp("deck_frame", deck)], .45, .5), L("Plastic", hood + console, .45), L("Rubber_grips", rails, .7),
              L("Rubber_belt", belt, .85), L("Steel_roller", roller, .3, .8), L("Glass", screen, .1)]
    tg = tags("treadmill", ["running machine", "exercise machine", "gym machine", "jogging machine"],
              {"Steel": painted("steel"), "Plastic": "plastic", "Rubber_grips": "rubber", "Rubber_belt": "rubber", "Steel_roller": "steel", "Glass": "clear_glass"}, mount="ground",
              parts={"roller": spin([0, .115, z1-.02], [1, 0, 0], "Steel_roller")})
    return "Treadmill: running belt between two side rails, motor hood at the front, two leaning uprights with curved handrails and a tilted console with a blue screen.", tg, layers


ALL = {f.__name__: f for f in (snorkel, stuffed_bunny, pinata, swim_fins, treadmill, tennis_ball, trophy, spinning_top, dumbbell, playing_cards, punching_bag, hockey_stick, ice_skate, jump_rope, football_helmet, skis)}
