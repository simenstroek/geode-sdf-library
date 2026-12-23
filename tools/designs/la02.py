"""LA02 Latin American: llama ocarina, rolled blanket, loom, spindle, poncho, coiled belt, chullo, wool skeins, panpipes, guitar, maracas, cajon.
Usage: python tools/designs/la02.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, frame, spl, euler, R

RED, DRED, CREAM, MUSTARD, ORANGE = "#a63a2b", "#6f241e", "#e2d6b8", "#c29034", "#c4662c"
TEAL, GREEN, PURPLE, GREY, INK = "#2f8380", "#3f6b45", "#6e3550", "#77706a", "#2b2320"


def tags(is_, aka, layers, mount="ground", **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def mat(m, **k): return {"material": m, **k}
def rod(n, p, q, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": R(p), "to": R(q), "radius": round(r, 4), "color": c, "blend": 0, "round": 0, **k}
def cord(n, pts, r, c):
    """Thin cord: rods with a ball at every bend (splines cannot be this thin)."""
    out = [rod(f"seg{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    out += [ball(f"knee{i}", R(p), 2*r, c) for i, p in enumerate(pts[1:-1])]
    return grp(n, out)
def strip(n, p, q, w, t, c, face=(0, 0, 1), over=0, **k):
    """Flat board from p to q, width w, thickness t, its broad face towards `face`."""
    p, q = np.array(p, float), np.array(q, float); y = q-p; l = np.linalg.norm(y); y /= l
    z = np.array(face, float); z -= y*(z@y); z /= np.linalg.norm(z); M = np.column_stack([np.cross(y, z), y, z])
    return box(n, R((p+q)/2), R([w, l+over, t]), c, rotate=euler(M), **k)
def tassel(n, at, r, h, c, c2):
    """Hanging tassel, its knot at `at`."""
    return grp(n, [lathe("skirt", [0, -h*.5, 0], [[r*.75, -h*.5], [r, -h*.36], [r*.72, -h*.05], [r*.42, h*.3], [r*.36, h*.46]], c),
                   box("slits", [0, -h*.82, 0], [r*.2, h*.6, r*3], c, mode="sub", repeat=rad(6, 0)),
                   ball("knot", [0, -h*.02, 0], r*1.15, c2), cyl("tie", [0, -h*.14, 0], r*.82, h*.1, c2, round=.5)], at=R(at))
def around(n, count, kids, at=(0, 0, 0), axis="y", start=0):
    """Copies of `kids` (placed on the +z side) at `count` angles about `axis`."""
    turn = {"y": [0, start, 0], "x": [start, 0, 0]}[axis]
    return grp(n, [grp("face", kids, rotate=turn)] if start else kids, at=list(at), repeat=rad(count, 0, axis))


# ---------------------------------------------------------------- llama ocarina (2x)
def ocarina_animal():
    C, D, K, M = "#a96f49", "#6a3b25", "#1f1612", "#b9825a"
    mass = [
        ball("body", [-.035, .155, 0], [.300, .190, .200], C),
        ball("chest", [.055, .160, 0], [.160, .185, .180], C, blend=.035),
        spl("neck", [(.070, .185, 0, .058), (.108, .250, 0, .044), (.122, .312, 0, .040)], C, .03),
        ball("head", [.130, .322, 0], [.104, .090, .092], C, blend=.015),
        spl("muzzle", [(.150, .315, 0, .036), (.190, .304, 0, .029), (.214, .300, 0, .025)], C, .018),
        spl("tail", [(-.155, .170, 0, .040), (-.200, .196, 0, .028), (-.232, .224, 0, .020)], C, .022),
    ]
    legs = [spl(f"leg{i}", [(x, .130, .048, .040), (x+dx, .060, .058, .032), (x+dx*1.4, .024, .060, .030)], C, .022, mirror="z")
            for i, (x, dx) in enumerate(((.072, .012), (-.112, -.012)))]
    mass += legs
    F = Field([m for m in mass])
    ears = [grp("ears", [lathe("ear", [0, .042, 0], [[.022, -.05], [.027, -.01], [.020, .022], [.007, .046], [0, .052]], C),
                         ball("inner", [0, .040, .022], [.022, .060, .020], D, mode="sub", blend=.004)],
                at=[.108, .350, .026], rotate=[14, 18, 10], mirror="z")]
    holes = []
    spots = [(-.010, .158, .025), (-.075, .185, .014), (-.118, .178, .012), (-.040, .205, .012), (.030, .198, .012), (-.090, .140, .011), (-.052, .128, .010), (-.135, .148, .010)]
    for i, (x, y, r) in enumerate(spots):
        for s in (1, -1):
            p, nn = F.hit(np.array([x, y, 2.*s]), np.array([0, 0, -float(s)]))
            holes.append(grp(f"hole{i}_{s}", [cyl("bore", [0, 0, -.012], r, .05, K, axis="z")], at=R(p), rotate=frame(nn, [0, 1, 0]), mode="sub", blend=.003))
    eyes = []
    p, nn = F.hit(np.array([.142, .336, 2.]), np.array([0, 0, -1.]))
    for s in (1, -1):
        q = p*np.array([1, 1, s]); m = nn*np.array([1, 1, s])
        eyes.append(grp(f"eye{s}", [cyl("lid", [0, 0, -.001], .019, .012, M, axis="z", round=.6), cyl("white", [0, 0, .002], .0135, .012, CREAM, axis="z", round=.5),
                                    ball("pupil", [.001, 0, .008], [.015, .015, .010], K)], at=R(q), rotate=frame(m, [0, 1, 0])))
    face = [box("mouth", [.212, .290, 0], [.060, .0065, .09], K, mode="sub", rotate=[0, 0, 6]),
            ball("nostril", [.231, .312, .012], [.012, .012, .012], K, mode="sub", mirror="z"),
            cyl("mouthpiece", [-.234, .226, 0], .017, .02, K, mode="sub", rotate=[0, 0, 42])]
    foot = box("floor", [0, -.05, 0], [1, .1, 1], D, mode="sub")
    return ("Mass: a llama blended from a loaf body, chest, tall neck, head, muzzle, raised tail and four stubby legs, one piece of clay, soles cut flat. Added: upright leaf ears with hollows, eyes in rings. "
            "Cut: eight finger holes through each flank (one large), mouth line, nostrils, mouthpiece in the tail. Twice life size.",
            tags("ocarina", ["llama whistle", "clay flute", "whistle", "llama", "clay animal"], {"Terracotta": mat("terracotta", finish=["polished"], hollow=True)},
                 mount="surface", scale=2, depicts="llama", setting=["home"]),
            [L("Terracotta", [grp("llama", mass+ears+eyes+holes+face+[foot])], .42)])


# ---------------------------------------------------------------- rolled blanket
def blanket_andean():
    Rr, W = .118, .56
    yc = Rr
    z0 = -.07
    core = [cyl("roll", [0, yc, z0], Rr, W, GREY, axis="x", round=.08)]
    def ring_(n, x, w, c, e=.0025): return cyl(n, [x, yc, z0], Rr+e, w, c, axis="x")
    stripes = [(-.250, .030, TEAL), (-.212, .030, RED), (-.176, .024, CREAM), (-.135, .050, DRED), (-.078, .050, PURPLE),
               (-.030, .028, ORANGE), (0, .020, CREAM), (.032, .030, RED), (.092, .074, DRED), (.150, .028, TEAL), (.185, .028, MUSTARD), (.232, .050, RED)]
    core += [ring_(f"stripe{i}", x, w, c) for i, (x, w, c) in enumerate(stripes)]
    for i, (x, c, n, s, e) in enumerate(((-.135, MUSTARD, 16, .030, .004), (.092, CREAM, 14, .040, .004), (.092, TEAL, 14, .018, .005), (-.078, CREAM, 18, .020, .004), (.232, MUSTARD, 18, .022, .004))):
        core.append(around(f"diamonds{i}", n, [box("d", [0, 0, Rr+e-.006], [s*.75, s*.75, .012], c, rotate=[0, 0, 45])], at=(x, yc, z0), axis="x", start=i*7))
    # the rolled layers seen at both ends
    for s in (1, -1):
        pts = []
        for i in range(22):
            t = i/21; a = 2*math.pi*2.3*t; r = Rr*(.90-.72*t)
            pts.append((s*(W/2+.001), yc+r*math.sin(a-1.6), z0+r*math.cos(a-1.6), .0105))
        core.append(spl(f"spiral{s}", pts, INK, 0, mode="sub"))
        core.append(cyl(f"eye{s}", [s*W/2, yc, z0], .020, .05, INK, axis="x", mode="sub"))
    # the loose end lying forward, striped the same way, then fringe
    t, z1 = .024, .155
    flap = [box("flap", [0, t/2, (z0+z1)/2], [W-.05, t, z1-z0], GREY, round=.2)]
    for i, (x, w, c) in enumerate(stripes[1:]):
        flap.append(box(f"fs{i}", [x*.90, t/2+.002, (z0+z1)/2], [w*.90, t, z1-z0-.004], c))
    flap.append(box("hem", [0, t/2+.003, z1-.028], [W-.05, t, .026], CREAM))
    flap.append(box("hem2", [0, t/2+.004, z1-.028], [W-.05, t, .009], RED))
    cols = [RED, MUSTARD, TEAL, DRED, CREAM, PURPLE]
    n = 24
    for i in range(n):
        x = -(W-.07)/2+i*(W-.07)/(n-1); c = cols[i % 6]; dx = .012*math.sin(i*2.3); l = .060+.012*math.cos(i*1.7)
        flap.append(rod(f"fringe{i}", (x, .0085, z1-.01), (x+dx, .0085, z1+l), .0085, c, round=.8))
    floor = box("floor", [0, -.1, 0], [2, .2, 2], GREY, mode="sub")
    return ("Mass: a thick roll (cylinder along x) with its loose end lying forward as a flat slab. Added: coloured stripes as thin rings, rows of small diamonds (one radial repeat each), matching stripes on the flap, a fringe of chunky yarns. Cut: the spiral of the rolled layers on both ends, flat underside.",
            tags("blanket", ["rolled blanket", "bedroll", "rug", "woven textile", "andean blanket"], {"Cloth": mat("wool")}, setting=["home", "camp", "market"]),
            [L("Cloth", [grp("blanket", [grp("roll", core), grp("flap", flap), floor])], .92)])


# ---------------------------------------------------------------- upright loom
def loom_upright():
    W1, W2, W3 = "#a4764a", "#8b5f3a", "#6d482c"
    a = 14
    post = [box("post", [.53, .80, 0], [.075, 1.56, .065], W1, round=.12),
            box("post_cap", [.53, 1.57, 0], [.092, .03, .082], W3, round=.2)]
    frame_ = [grp("posts", post, mirror="x"),
              box("beam_top", [0, 1.47, .045], [1.24, .075, .06], W1, round=.2),
              box("beam_two", [0, 1.21, .050], [1.20, .060, .050], W2, round=.2),
              cyl("shed_rod", [0, .66, .062], .026, 1.18, W2, axis="x", round=.2),
              box("heddle", [0, .55, .062], [1.16, .040, .040], W1, round=.2),
              box("beam_bottom", [0, .15, .030], [1.26, .085, .085], W1, round=.25),
              grp("pegs", [cyl("peg", [.53, y, .085], .018, .03, W3, axis="z", round=.3) for y in (1.47, 1.21, .15)], mirror="x")]
    def lean(n, kids): return grp(n, kids, at=[0, 0, .12], rotate=[-a, 0, 0])
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    on = lambda x, y, z=0: (x, y*ca+z*sa, .12-y*sa+z*ca)
    base = [box("sill", [.53, .035, -.14], [.095, .07, .70], W2, round=.15),
            box("toe", [.53, .085, .18], [.085, .05, .08], W3, round=.2),
            rod("strut", (.53, .05, -.44), on(.53, 1.12, -.02), .030, W1, round=.1)]
    wood = [lean("frame", frame_), grp("feet", base, mirror="x"),
            box("back_tie", [0, .06, -.42], [1.04, .05, .05], W2, round=.2),
            box("floor", [0, -.1, 0], [2, .2, 2], W3, mode="sub")]
    # warp: thick threads stretched between the beams, with turns round both of them
    warp_c, warp_d = "#ded0ae", "#b9a47e"
    n, sp = 15, .058
    warp = [box("thread", [0, .81, .072], [.022, 1.34, .022], warp_c, round=.9, repeat=lin(n, sx=sp)),
            grp("turn_top", [cyl("o", [0, 1.47, .045], .058, .030, warp_c, axis="x", round=.3)], repeat=lin(n, sx=sp)),
            grp("turn_low", [cyl("o", [0, .15, .030], .067, .034, warp_d, axis="x", round=.3)], repeat=lin(n, sx=sp))]
    cloth = [box("web", [0, .345, .074], [n*sp, .31, .030], CREAM, round=.1)]
    for i, (y, h, c) in enumerate(((.225, .030, DRED), (.265, .018, MUSTARD), (.345, .070, RED), (.425, .018, TEAL), (.462, .022, DRED))):
        cloth.append(box(f"band{i}", [0, y, .074], [n*sp+.004, h, .036], c))
    cloth.append(box("zig", [0, .345, .093], [.030, .030, .010], CREAM, rotate=[0, 0, 45], repeat=None) if False else
                 grp("zigs", [box("z", [0, 0, 0], [.031, .031, .012], CREAM, rotate=[0, 0, 45])], at=[0, .345, .090], repeat=lin(11, sx=.074)))
    cloth.append(box("shuttle", [.10, .515, .090], [.34, .030, .024], W3, round=.8))
    shuttle = cloth.pop()
    wood.insert(2, lean("shuttle", [shuttle]))
    return ("Mass: two upright posts carrying a top beam, a second beam, shed rod, heddle bar and breast beam, the whole frame leaning back. Added: floor sills with back struts and a tie (mirrored), pegs, fifteen thick warp threads (one repeat) wrapped round both beams, "
            "the woven web with coloured bands and diamonds, a shuttle. Cut: flat feet.",
            tags("loom", ["weaving loom", "upright loom", "weaving frame", "textile loom"], {"Wood": mat("lumber"), "Rope": mat("wool"), "Cloth": mat("wool")}, setting=["workshop", "home", "market"]),
            [L("Wood", wood, .75), L("Rope", [lean("warp", warp)], .92), L("Cloth", [lean("web", cloth)], .9)])


# ---------------------------------------------------------------- drop spindle with yarn
def spindle_wool():
    W, WD = "#8f5f37", "#5e3b22"
    Y, YD = "#ded2b4", "#a8987a"
    wood = [lathe("shaft", [0, 0, 0], [[0, 0], [.0045, .018], [.0085, .05], [.0095, .15], [.0085, .29], [.0080, .322], [.0125, .328], [.0125, .336], [.006, .342]], W),
            lathe("whorl", [0, 0, 0], [[.018, .048], [.050, .054], [.062, .064], [.062, .074], [.048, .082], [.018, .088]], W),
            grp("whorl_dots", [cyl("dot", [0, .069, .062], .0055, .008, WD, axis="z")], repeat=rad(16, 0)),
            grp("ring", [cyl("o", [0, .069, 0], .0635, .004, WD), cyl("i", [0, .069, 0], .055, .02, WD, mode="sub")]),
            grp("top_ring", [cyl("o", [0, .0835, 0], .038, .006, WD), cyl("i", [0, .0835, 0], .028, .02, WD, mode="sub")])]
    cop = [lathe("cop", [0, 0, 0], [[.020, .082], [.040, .094], [.054, .118], [.056, .142], [.049, .180], [.035, .222], [.021, .252], [.012, .264]], Y),
           grp("winds", [box("w", [0, 0, 0], [.2, .0028, .2], YD, repeat=lin(1, 13, 1, 0, .0135, 0))], at=[0, .170, 0], rotate=[0, 0, 17], mode="seam", blend=.0045),
           grp("cross", [box("w", [0, 0, 0], [.2, .0022, .2], YD, repeat=lin(1, 3, 1, 0, .050, 0))], at=[0, .160, 0], rotate=[0, 40, -24], mode="seam", blend=.0035)]
    pts = [(.040, .205, .012), (.030, .262, .012), (.009, .306, .004), (.000, .312, -.009), (-.010, .306, .000), (.006, .300, .010),
           (.042, .285, .012), (.082, .242, .012), (.096, .185, .012), (.084, .128, .012), (.090, .074, .012), (.114, .036, .012), (.140, .040, .012),
           (.148, .072, .012), (.134, .108, .012), (.108, .112, .012), (.090, .074, .012)]
    P = np.array([pts[0]]+pts+[pts[-1]]); sm = []
    for i in range(1, len(P)-2):
        a, b, c, d = P[i-1:i+3]
        sm += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (0, 1/3, 2/3)]
    thread = cord("thread", sm+[P[-2]], .0048, Y)
    return ("Mass: a turned shaft, pointed at the foot, with a knob to catch the thread. Added: a disc whorl with a dotted rim and rings, a spindle-shaped cop of wound yarn, the loose thread hitched at the top and falling in a loop. "
            "Seam: two sets of tilted winding lines on the cop. Stands upright.",
            tags("spindle", ["drop spindle", "spinning", "yarn", "wool spindle", "thread"], {"Wood": mat("wood", finish=["carved"]), "Rope": mat("wool")}, mount="held", setting=["workshop", "home"]),
            [L("Wood", wood, .6), L("Rope", [grp("cop", cop), thread], .93)])


# ---------------------------------------------------------------- poncho
def poncho():
    H = 1.02
    cols = [DRED, RED, RED, CREAM, RED, DRED, MUSTARD, RED, RED, TEAL, DRED, RED, CREAM, RED, MUSTARD, DRED]
    N = 33
    T, B = .30, .66
    strips = []
    for i in range(N):
        u = -1+2*i/(N-1); k = int(round(abs(u)*(N-1)/2))
        c = cols[k % len(cols)]
        wave = .032*math.cos(u*math.pi*3.2)
        p = (u*T, H, .009)
        q = (u*B, -.04, .070+wave)
        mid = (u*(T+B)/2*1.06, H*.56, .032+wave*.7)
        w = (T+B)/N*1.34
        strips += [strip(f"u{i}", p, mid, w*.85, .032, c, over=.03), strip(f"l{i}", mid, q, w*1.12, .032, c, over=.03)]
    front = grp("sheets", [grp("sheet", strips)], mirror="z")
    def cut(n, p0, p1, side):
        """Cuts everything on `side` of the line p0-p1 in the front view."""
        p0, p1 = np.array(p0, float), np.array(p1, float); d = p1-p0; l = np.linalg.norm(d); d /= l; nn = np.array([-d[1], d[0]])*side
        m = (p0+p1)/2+nn*.25
        return box(n, R([m[0], m[1], 0]), R([l+.12, .5, .6]), DRED, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(d[1], d[0])), 2)])
    cuts = []
    for s in (1, -1):
        cuts += [cut(f"shoulder{s}", (s*.17, 1.02), (s*.63, .44), s),
                 cut(f"side{s}", (s*.63, .44), (s*.36, -.0), s),
                 cut(f"hem{s}", (0, .15), (s*.36, .0), -s)]
    shoulders = box("shoulder_seam", [.145, .99, 0], [.085, .045, .030], DRED, mirror="x", round=.3)
    cuts.append(box("top", [0, 1.27, 0], [1.6, .5, .6], DRED, mode="sub"))
    neck = box("neck", [0, 1.02, .2], [.165, .165, .4], "#3d1512", rotate=[0, 0, 45], mode="sub")
    collar = [strip("collar", (.010, .893, .030), (.135, 1.018, .020), .034, .022, MUSTARD, mirror="x"),
              strip("placket", (0, .90, .032), (0, .60, .045), .030, .016, MUSTARD)]
    fringe = []
    for s in (1, -1):
        for i in range(10):
            f = (i+.5)/10; x = s*.36*f; y = .15-.15*f
            u = x/B
            w_ = .032*math.cos(u*math.pi*3.2); ym = H*.56; zm = .032+w_*.7; zb = .070+w_
            z = zb+(zm-zb)*(y+.04)/(ym+.04)
            fringe.append(rod(f"fringe{i}_{s}", (x, y+.015, z), (x+s*.004, y-.055, z), .012, [CREAM, RED, MUSTARD][i % 3], round=.7))
    fr = grp("fringes", [grp("front", fringe)], mirror="z")
    shapes = [front]+cuts+[neck, shoulders, fr]+collar
    lo = min(y for y in (-.055,)); shapes = [grp("poncho", shapes, at=[0, -lo, 0])]
    return ("Mass: two woven sheets (front and back) built of striped panels that fan from the shoulders and ripple into folds, meeting at the top. Cut: the outline (sloped shoulders, sides, pointed hem) and the V neck. Added: collar band, front placket, fringe on the hem. Stripes are the panels themselves.",
            tags("poncho", ["cape", "shawl", "cloak", "andean clothing", "serape"], {"Cloth": mat("wool")}, mount="wall", setting=["home", "market"]),
            [L("Cloth", shapes, .93)])


# ---------------------------------------------------------------- coiled belt (2x)
def belt_woven():
    Ro, Ri, h = .148, .045, .100
    BR, BRD = "#6e4a3a", "#3d2a22"
    coil = [cyl("disc", [0, h/2, 0], Ro, h, RED, round=.06), cyl("eye", [0, h/2, 0], Ri, h+.1, BRD, mode="sub")]
    # the edges of the turns, seen from above
    coil += [grp("top_cap", [cyl("o", [0, h, 0], Ro-.001, .006, BR), cyl("i", [0, h, 0], Ri+.001, .1, BR, mode="sub")])]
    pts = []
    n = 44
    for i in range(n):
        t = i/(n-1); a = 2*math.pi*4*t; r = Ri+.010+(Ro-.016-Ri)*t
        pts.append((r*math.cos(a), h+.006, -r*math.sin(a), .0100))
    for k in range(4):
        coil.append(spl(f"gap{k}", pts[k*11:k*11+12] if k < 3 else pts[33:], BRD, 0, mode="sub"))
    for n_, y in (("edge_top", h-.006), ("edge_low", .007)):
        coil.append(grp(n_, [cyl("o", [0, y, 0], Ro+.004, .013, GREEN), cyl("i", [0, y, 0], Ro-.012, .1, GREEN, mode="sub")]))
    for n_, y, hh, c in (("line_top", h-.020, .008, CREAM), ("line_low", .021, .008, CREAM)):
        coil.append(grp(n_, [cyl("o", [0, y, 0], Ro+.0025, hh, c), cyl("i", [0, y, 0], Ro-.012, .1, c, mode="sub")]))
    coil.append(around("diamonds", 14, [box("d", [0, 0, Ro-.001], [.031, .031, .008], CREAM, rotate=[0, 0, 45]),
                                        box("core", [0, 0, Ro+.002], [.013, .013, .008], DRED, rotate=[0, 0, 45]),
                                        box("tick", [.0335, 0, Ro-.001], [.010, .034, .007], CREAM)], at=(0, h/2, 0)))
    # the free end comes off the coil and runs forward, leaning back
    p = np.array([.146, .056, -.01]); m = np.array([.200, .026, .14]); q = np.array([.120, .016, .305])
    face = (.55, .75, .15); face2 = (.12, 1, .12)
    tail = []
    def seg(n_, a, b, fc):
        a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a); z = np.array(fc, float); z -= d*(z@d); z /= np.linalg.norm(z); x = np.cross(d, z)
        out = [strip(n_+"body", a, b, .100, .016, RED, face=fc, over=.012)]
        for s in (1, -1):
            out += [strip(f"{n_}edge{s}", a+x*.045*s, b+x*.045*s, .016, .020, GREEN, face=fc, over=.012),
                    strip(f"{n_}line{s}", a+x*.031*s+z*.001, b+x*.031*s+z*.001, .007, .018, CREAM, face=fc, over=.008)]
        l = np.linalg.norm(b-a); k = max(2, int(l/.040))
        for i in range(k):
            c = a+d*l*(i+.5)/k
            for nm, sz, lift, col in (("d", .029, .006, CREAM), ("e", .012, .009, DRED)):
                M = np.column_stack([x, d, z]) @ np.array([[.7071, -.7071, 0], [.7071, .7071, 0], [0, 0, 1]])
                out.append(box(f"{n_}{nm}{i}", R(c+z*lift), [sz, sz, .007], col, rotate=euler(M)))
        return out, d, x
    s1, _, _ = seg("a", p, m, face); s2, d, x = seg("b", m, q, face2)
    tail = s1+s2+[ball("bend", R(m), [.02, .02, .02], RED)]
    cols = [CREAM, RED, TEAL, MUSTARD, DRED, GREEN, CREAM, RED]
    for i, c in enumerate(cols):
        o = x*(-.043+.086*i/7); a = q+o-d*.004; b = q+o*1.25+d*(.072+.008*math.sin(i*2.1)); b[1] = .0085
        tail.append(rod(f"fringe{i}", a, b, .0085, c, round=.7))
    tail.append(strip("binding", q-d*.012, q+d*.006, .106, .024, MUSTARD, face=face2))
    floor = box("floor", [0, -.1, 0], [2, .2, 2], BR, mode="sub")
    return ("Mass: the rolled belt as a flat drum with an open centre, its free end running forward in two straight lengths to the floor. Cut: the spiral gaps between the turns. Added: green selvedges and cream lines, a band of woven diamonds (one radial repeat), fringe and its binding. Twice life size.",
            tags("belt", ["woven belt", "sash", "chumpi", "coiled strap", "textile"], {"Cloth": mat("wool")}, mount="surface", scale=2, setting=["home", "market"]),
            [L("Cloth", [grp("belt", [grp("coil", coil), grp("tail", tail), floor])], .93)])


# ---------------------------------------------------------------- chullo
def hat_chullo():
    y0 = .235                                    # brim over the brow
    outer = [[.104, -.130], [.110, -.085], [.114, -.02], [.117, .03], [.114, .075], [.102, .115], [.080, .148], [.052, .170], [.022, .182], [0, .186]]
    def shell(n, c, e, lo=-.2, hi=.2):
        return lathe(n, [0, y0, 0], [[r+e, y] for r, y in outer], c)
    def band(n, y, h, c, e=.0025):
        clip = box("clip", [0, y0+y, 0], [.4, h, .4], c, mode="intersect")
        return grp(n, [shell("s", c, e), clip])
    body = [shell("dome", RED, 0),
            band("b1", -.040, .016, TEAL), band("b2", .000, .066, CREAM), band("b3", .050, .018, TEAL),
            band("b4", .090, .046, MUSTARD), band("b5", .124, .012, CREAM),
            around("motif", 14, [box("d", [0, y0+.000, .116], [.032, .032, .014], RED, rotate=[0, 0, 45]), box("c", [0, y0+.000, .122], [.012, .012, .008], CREAM, rotate=[0, 0, 45])]),
            around("teeth", 12, [box("d", [0, y0+.090, .112], [.026, .026, .016], DRED, rotate=[0, 0, 45])], start=15),
            grp("flap_mark", [box("d", [.110, y0-.070, 0], [.008, .034, .034], CREAM, rotate=[45, 0, 0]), box("c", [.114, y0-.070, 0], [.006, .014, .014], TEAL, rotate=[45, 0, 0])], mirror="x"),
            around("dots", 14, [box("d", [0, y0-.050, .1175], [.014, .014, .008], CREAM, rotate=[0, 0, 45])], start=13)]
    hollow = lathe("inside", [0, y0, 0], [[.093, -.16], [.099, -.085], [.103, -.02], [.105, .03], [.101, .075], [.088, .112], [.064, .142], [.030, .162], [0, .168]], DRED, mode="sub")
    front = S("cylinder", "face", [0, y0-.090, .13], [.140, .27, .210], DRED, axis="z", mode="sub")
    back = S("cylinder", "nape", [0, y0-.100, -.13], [.150, .24, .140], DRED, axis="z", mode="sub")
    low = []
    for s in (1, -1):                        # the flaps come to a point: cut below two sloping lines
        p0, p1 = np.array([0, -.128]), np.array([s*.105, -.035]); d = (p1-p0)/np.linalg.norm(p1-p0); nn = np.array([d[1], -d[0]])*s
        mid = (p0+p1)/2+nn*.10; a = math.degrees(math.atan2(d[1], d[0]*1))
        low.append(box(f"taper{s}", R([0, y0+mid[1], mid[0]]), [.5, .2, .40], DRED, rotate=[round(-math.degrees(math.atan(d[1]/d[0])), 2), 0, 0], mode="sub"))
    cap = grp("cap", body+[hollow, front, back]+low)
    # the long crown falling to one side, ringed in colours
    tip_pts = [(.000, y0+.145, 0, .046), (.045, y0+.195, 0, .036), (.098, y0+.192, 0, .028), (.134, y0+.150, 0, .022), (.146, y0+.098, 0, .017)]
    tip = [spl("tail", tip_pts, RED, .006)]
    for i, (pt, d, c) in enumerate((((.045, .195), (1, .55), CREAM), ((.098, .192), (1, -.4), MUSTARD), ((.134, .150), (.5, -1), TEAL))):
        r = [.0375, .0298, .0238][i]; a = math.degrees(math.atan2(d[1], d[0]))
        tip.append(cyl(f"ring{i}", [pt[0], y0+pt[1], 0], r, .016, c, rotate=[0, 0, round(a-90, 1)], round=.3))
    tip.append(tassel("tip_tassel", (.146, y0+.092, 0), .031, .082, RED, MUSTARD))
    # ear flap cords, plaits and tassels
    cords = []
    for s in (1, -1):
        a = (s*.104, y0-.112, 0); b = (s*.112, .082, .002)
        cords += [cord(f"cord{s}", [a, (s*.110, .100, .002), b], .0085, CREAM),
                  grp(f"plait{s}", [ball("bead", [0, 0, 0], .024, RED)], at=[s*.109, .100, .002], repeat=lin(1, 2, 1, 0, .024, 0)),
                  tassel(f"tassel{s}", (s*.112, .082, .002), .027, .080, RED, MUSTARD)]
    flaps = []
    for s in (1, -1):
        flaps.append(spl(f"trim{s}", [(s*.098, y0-.046, .082, .010), (s*.106, y0-.084, .042, .010), (s*.104, y0-.120, 0, .010), (s*.106, y0-.084, -.042, .010), (s*.098, y0-.046, -.082, .010)], CREAM, 0))
    return ("Mass: a knitted dome as a hollow lathe that runs down into two ear flaps. Cut: the face opening and the nape, leaving the flaps. Added: colour bands with diamond rows (radial repeats), cream edging on the flaps, the long crown curling to one side with its tassel, a plaited cord and tassel under each flap.",
            tags("hat", ["chullo", "knit cap", "beanie", "earflap hat", "andean hat"], {"Cloth": mat("wool")}, mount="surface", setting=["mountain", "home"]),
            [L("Cloth", [grp("turned", [cap]+flaps+tip+cords, rotate=[0, -32, 0])], .93)])


# ---------------------------------------------------------------- skeins of wool
def skein(n, centre, yaw, length, fat, c, groove, turns=1.7, phase=0):
    """A twisted hank: two thick plies wound round each other, each scored with the yarn it is made of."""
    out = []; m = 15
    env = lambda t: max(.10, math.sin(math.pi*(.13+.74*t)))**.35
    for k in (0, 1):
        pts = []
        for i in range(m):
            t = i/(m-1); a = 2*math.pi*turns*t+phase+math.pi*k; e = env(t)
            pts.append((length*(t-.5), fat*.47*e*math.sin(a), fat*.47*e*math.cos(a), fat*.55*e))
        out.append(spl(f"ply{k}", pts, c, 0))
    for k in range(6):                      # yarns lying on each ply, proud of it
        pts = []
        for i in range(m):
            t = .03+.94*i/(m-1); a = 2*math.pi*turns*t+phase+math.pi*(k % 2); e = env(t)
            b = a+(k//2-1)*.95; rr = fat*.55*e-.0065
            y = fat*.47*e*math.sin(a)+rr*math.sin(b); z = fat*.47*e*math.cos(a)+rr*math.cos(b)
            pts.append((length*(t-.5), y, z, .0101))
        out.append(spl(f"yarn{k}", pts, groove, .004))
    return grp(n, out, at=list(centre), rotate=list(yaw))


def wool_skeins():
    f = .064
    s = [skein("red", (-.100, .056, -.062), (0, 52, 0), .33, f, "#a4503f", "#b25e4b", phase=.6),
         skein("brown", (.120, .056, -.066), (0, -58, 0), .32, f, "#7d4f33", "#8e5e3e", phase=2.0),
         skein("mustard", (.020, .058, .055), (0, 13, 3), .40, f*1.06, "#c08c34", "#d09d45", phase=1.0),
         skein("cream", (-.020, .146, -.006), (0, -14, 8), .38, f*1.03, "#e2d7bb", "#ede4cc", phase=.2)]
    s.append(box("floor", [0, -.1, 0], [2, .2, 2], "#8e621f", mode="sub"))
    return ("Mass: four hanks piled three below and one on top. Each is two thick plies twisted round each other (splines), scored with winding grooves for the yarns. Flat where they rest on the table.",
            tags("yarn", ["wool", "skeins", "hanks of yarn", "thread", "knitting wool"], {"Wool": mat("wool")}, mount="surface", setting=["workshop", "market", "home"]),
            [L("Wool", s, .95)])


# ---------------------------------------------------------------- panpipes
def panpipes():
    B1, B2, NODE, HOLE = "#d2ad64", "#c39b54", "#8f6c34", "#4a3418"
    n, sp, r, top = 9, .037, .0192, .450
    pipes = []
    lens = [.450, .405, .362, .322, .284, .250, .220, .194, .172]
    xs = [(i-(n-1)/2)*sp for i in range(n)]
    for i, (x, l) in enumerate(zip(xs, lens)):
        c = B1 if i % 2 == 0 else B2
        pipes.append(grp(f"pipe{i}", [cyl("tube", [0, top-l/2, 0], r, l, c, round=.08), cyl("node", [0, top-l+.035, 0], r+.0022, .007, NODE, round=.3),
                                      cyl("bore", [0, top, 0], r*.64, .09, HOLE, mode="sub")], at=[x, 0, 0]))
    W = n*sp
    laths = [grp("lath", [cyl("bar", [0, .398, .022], .0125, W+.022, B2, axis="x", round=.2),
                          grp("knots", [ball("knot", [0, .398, .030], [.018, .022, .016], NODE)], repeat=lin(n, sx=sp))], mirror="z")]
    wraps = []
    for i, (y, c, a, h) in enumerate(((.368, DRED, 0, .016), (.352, RED, -3, .016), (.338, MUSTARD, 2, .010), (.327, PURPLE, -2, .015), (.311, RED, 4, .017), (.295, DRED, -4, .015), (.320, CREAM, 9, .009), (.340, TEAL, -10, .009))):
        e = .0018*(i % 3)
        wraps.append(box(f"wrap{i}", [0, y, 0], [W+.016+e*2, h, .046+e*2], c, rotate=[0, 0, a*.6], round=.85))
    for s in (1, -1):
        x = s*(W/2+.012)
        wraps += [cord(f"tie{s}", [(s*(W/2), .330, .004), (x+s*.012, .300, .006), (x+s*.016, .262, .006)], .0065, RED),
                  tassel(f"tassel{s}a", (x+s*.016, .262, .006), .019, .085, DRED, MUSTARD),
                  cord(f"tie2{s}", [(s*(W/2), .345, -.004), (x+s*.028, .318, -.002), (x+s*.040, .292, 0)], .0060, MUSTARD),
                  tassel(f"tassel{s}b", (x+s*.040, .292, 0), .016, .070, RED, TEAL)]
    return ("Mass: nine cane pipes side by side, tops level, each shorter than the last. Cut: the bores. Added: a node ring near each foot, two cane laths with knots front and back, a binding of coloured cords wrapped round all the pipes, two tassels hanging at each side. Stands on its longest pipe.",
            tags("panpipes", ["pan flute", "siku", "zampona", "andean flute", "pipes"], {"Bamboo": mat("bamboo"), "Rope": mat("wool")}, mount="held", setting=["mountain", "home"]),
            [L("Bamboo", pipes+laths, .45), L("Rope", wraps, .92)])


# ---------------------------------------------------------------- guitar
def guitar():
    TOP, SIDE, NECK, DARK, TRIM, BONE = "#e2b470", "#7a4524", "#8d5730", "#3a2216", "#4a2a18", "#e6dcc0"
    def outline(n, c, e, z, d):
        return grp(n, [grp("bouts", [cyl("lower", [0, .185, 0], .185+e, d, c, axis="z"), cyl("upper", [0, .415, 0], .138+e, d, c, axis="z"),
                                     box("mid", [0, .31, 0], [.21+2*e, .18, d], c)], blend=0),
                       cyl("waist", [.215, .320, 0], .100-e, d+.1, c, axis="z", mode="sub", mirror="x", blend=.035)], at=[0, 0, z])
    body = [outline("sides", SIDE, 0, 0, .100),
            outline("binding", CREAM, -.001, .0505, .006),
            outline("purfling", TRIM, -.009, .053, .006),
            outline("top", TOP, -.018, .055, .007),
            grp("rosette", [cyl("o", [0, .335, .058], .066, .006, TRIM, axis="z"), cyl("i", [0, .335, .058], .056, .05, TRIM, axis="z", mode="sub")]),
            grp("rosette2", [cyl("o", [0, .335, .0585], .052, .006, CREAM, axis="z"), cyl("i", [0, .335, .0585], .047, .05, CREAM, axis="z", mode="sub")]),
            cyl("soundhole", [0, .335, .06], .044, .06, "#1c100a", axis="z", mode="sub"),
            box("bridge", [0, .135, .064], [.150, .026, .018], DARK, round=.3),
            box("bridge_wings", [0, .135, .061], [.190, .012, .012], DARK, round=.4)]
    neck = [box("heel", [0, .545, -.005], [.066, .085, .085], NECK, round=.3),
            box("neck", [0, .68, .030], [.064, .32, .040], NECK, round=.35),
            box("fretboard", [0, .635, .054], [.066, .43, .018], DARK),
            strip("headstock", (0, .835, .040), (0, 1.010, .020), .105, .028, NECK, round=.12),
            box("crown", [0, 1.005, .020], [.075, .040, .028], NECK, round=.7),
            strip("veneer", (0, .850, .054), (0, .995, .037), .080, .008, SIDE)]
    slots = [strip(f"slot{s}", (s*.022, .865, .056), (s*.022, .975, .043), .018, .05, "#1c100a", mode="sub") for s in (1, -1)]
    frets = [box("fret", [0, 0, 0], [.066, .0055, .006], "#c9c4b4")]
    fy = [.832]
    for i in range(10): fy.append(fy[-1]-.0345*(.944**i))
    metal = [box(f"fret{i}", [0, y, .0645], [.064, .0055, .006], "#c9c4b4") for i, y in enumerate(fy[1:])]
    for s in (1, -1):
        for i, y in enumerate((.878, .922, .966)):
            z = .040-(y-.835)*.114
            metal += [rod(f"post{s}{i}", (s*.040, y, z), (s*.076, y, z), .0065, "#9a9fa5"),
                      ball(f"button{s}{i}", [s*.082, y, z], [.020, .032, .014], BONE)]
    strings = [strip(f"string{i}", (x*1.5, .135, .076), (x*.85, .838, .068), .0046, .0046, "#e8e4d6") for i, x in enumerate((-.019, -.0065, .0065, .019))]
    nut = [box("nut", [0, .836, .064], [.068, .012, .012], BONE), box("saddle", [0, .135, .074], [.11, .008, .008], BONE)]
    buttons = [m for m in metal if m["name"].startswith("button")]
    metal = [m for m in metal if not m["name"].startswith("button")]+strings
    wood = body+neck+slots
    for g in (wood, metal, buttons, nut): pass
    up = lambda n, k: grp(n, k, at=[0, 0, 0])
    return ("Mass: a waisted body (two discs and a waist cut) with a flat top, neck and slotted headstock, standing upright on the tail. Cut: sound hole, waist, headstock slots. Added: binding and rosette, fingerboard with frets, bridge, nut, four strings, six pegs with bone buttons.",
            tags("guitar", ["charango", "acoustic guitar", "lute", "string instrument", "spanish guitar"],
                 {"Wood": mat("lumber", finish=["varnished"], hollow=True), "Bone": mat("bone"), "Metal": mat("steel")}, mount="held", setting=["tavern", "home"]),
            [L("Wood", wood, .3), L("Bone", buttons+nut, .4), L("Metal", metal, .3, .8)])


# ---------------------------------------------------------------- maracas (2x)
def maracas():
    TAN, W, WD, GR, RD = "#d2a35c", "#b98550", "#7a4524", "#2f6b47", "#a93426"
    def one(n, x, z, a):
        # local: handle foot at the origin, head up
        hy, a_, b_ = .400, .092, .112
        def egg(k, e=0): return [[round((a_+e)*math.sin(t)*(1+.06*math.cos(t)), 4), round(-(b_+e)*math.cos(t), 4)] for t in [math.pi*i/k for i in range(k+1)]]
        def band(nm, y, h, c, e=.0022):
            return grp(nm, [lathe("s", [0, hy, 0], egg(18, e), c), box("clip", [0, hy+y, 0], [.4, h, .4], c, mode="intersect")])
        head = [lathe("egg", [0, hy, 0], egg(18), TAN),
                band("cap", .094, .056, RD), band("cap_line", .060, .010, CREAM, .003), band("cap_green", .048, .012, GR, .003),
                band("base", -.070, .070, GR), band("base_line", -.028, .012, CREAM, .003), band("base_red", -.015, .012, RD, .003)]
        petals = [box("mid", [0, hy+.020, .088], [.020, .052, .014], RD, round=.95),
                  box("left", [-.020, hy+.012, .087], [.014, .044, .014], GR, round=.95, rotate=[0, 0, 36]),
                  box("right", [.020, hy+.012, .087], [.014, .044, .014], GR, round=.95, rotate=[0, 0, -36]),
                  ball("seed", [0, hy-.008, .090], [.018, .018, .012], RD)]
        head += [around("flowers", 5, petals), around("dots", 10, [ball("d", [0, hy-.062, .086], [.014, .014, .012], MUSTARD)])]
        handle = [lathe("handle", [0, 0, 0], [[.020, 0], [.029, .012], [.030, .030], [.020, .058], [.019, .160], [.022, .250], [.028, .285], [.028, .300]], W),
                  cyl("collar", [0, .288, 0], .033, .020, WD, round=.4)]
        handle += [cyl(f"ring{i}", [0, y, 0], r, .010, c, round=.4) for i, (y, r, c) in enumerate(((.062, .0225, RD), (.078, .022, GR), (.094, .022, RD), (.262, .0258, RD)))]
        return grp(n, head+handle, at=[x, 0, z], rotate=[0, 0, a])
    lean = 27
    dx = .200*math.sin(math.radians(lean))
    pair = [one("left", dx, .020, lean), one("right", -dx, -.020, -lean)]
    g = grp("pair", pair, at=[0, .012, 0])
    floor = box("floor", [0, -.1, 0], [2, .2, 2], WD, mode="sub")
    return ("Mass: two rattles, an egg-shaped head on a turned handle, crossed. Added: painted bands (red crown, green base, thin rules), five stylised flowers and a ring of dots round each head, coloured rings and a collar on the handles. Feet cut flat. Twice life size.",
            tags("maracas", ["rattle", "shaker", "percussion", "maraca"], {"Wood": mat("wood", finish=["painted", "varnished"], hollow=True)}, mount="held", scale=2, setting=["tavern", "home"]),
            [L("Wood", [g, floor], .3)])


# ---------------------------------------------------------------- cajon
def cajon():
    W, WL, WD, INSIDE, SEAM = "#8c5a34", "#a26b3e", "#6b4128", "#24150c", "#4a2c19"
    w, h, d, y0 = .300, .470, .295, .018
    body = [box("shell", [0, y0+h/2, -.006], [w, h, d-.012], W, round=.03),
            box("tapa", [0, y0+h/2, d/2-.006], [w+.004, h+.002, .014], WL, round=.15),
            box("lid", [0, y0+h-.008, -.006], [w+.008, .018, d-.012], WL, round=.2),
            box("tapa_line", [0, y0+h/2, d/2-.014], [.6, h*2, .006], SEAM, mode="seam", blend=.004),
            box("back_line", [0, y0+h/2, -d/2+.02], [.6, h*2, .006], SEAM, mode="seam", blend=.004),
            box("room", [0, y0+h/2, -.01], [w-.04, h-.04, d-.05], INSIDE, mode="sub"),
            cyl("port", [w/2, y0+h*.50, -.01], .078, .10, INSIDE, axis="x", mode="sub"),
            grp("port_ring", [cyl("o", [w/2+.001, y0+h*.50, -.01], .092, .007, "#b98050", axis="x"), cyl("i", [w/2, y0+h*.50, -.01], .078, .1, "#b98050", axis="x", mode="sub")]),
            box("feet", [.108, .012, .105], [.048, .026, .048], INK, round=.3, mirror="xz")]
    def screw(n, at, axis="z"): return S("cylinder", n, at, [.015, .008, .015], "#b4a68a", axis=axis, round=.4)
    screws = [grp("front_sides", [screw("s", [.130, 0, d/2+.0015])], at=[0, y0+h/2, 0], mirror="x", repeat=None) if False else
              grp("col", [screw("s", [0, 0, 0])], at=[.130, y0+h/2, d/2+.0015], repeat=lin(1, 7, 1, 0, .070, 0)),
              grp("col2", [screw("s", [0, 0, 0])], at=[-.130, y0+h/2, d/2+.0015], repeat=lin(1, 7, 1, 0, .070, 0)),
              grp("row_top", [screw("s", [0, 0, 0])], at=[0, y0+h-.025, d/2+.0015], repeat=lin(3, sx=.065)),
              grp("row_low", [screw("s", [0, 0, 0])], at=[0, y0+.025, d/2+.0015], repeat=lin(3, sx=.065)),
              grp("side_col", [screw("s", [0, 0, 0], "x")], at=[w/2+.001, y0+h/2, .115], repeat=lin(1, 5, 1, 0, .105, 0)),
              grp("side_col2", [screw("s", [0, 0, 0], "x")], at=[-w/2-.001, y0+h/2, .115], repeat=lin(1, 5, 1, 0, .105, 0))]
    return ("Mass: a tall plywood box, hollow. Added: the striking face as its own thin board, a top board, four rubber feet, a ring round the sound port and rows of screws round the face. Cut: the inside, the round port in the side. Seam: the joint between face and shell.",
            tags("drum", ["cajon", "box drum", "percussion", "wooden box drum"], {"Wood": mat("plywood", finish=["varnished"]), "Metal": mat("brass")}, setting=["tavern", "home"]),
            [L("Wood", body, .35), L("Metal", screws, .35, .8)])


TYPES = {"ocarina_animal": "instruments", "blanket_andean": "household", "loom_upright": "workshop", "spindle_wool": "workshop", "poncho": "clothing",
         "belt_woven": "clothing", "hat_chullo": "clothing", "wool_skeins": "workshop", "panpipes": "instruments", "guitar": "instruments",
         "maracas": "instruments", "cajon": "instruments"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/la02/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "latin_american/props" / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
