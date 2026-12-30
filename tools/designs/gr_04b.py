"""Grow list sheet 4 rows 3-4: potions, magic things, swords."""
import ast, sys, pathlib, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import euler
import numpy as np

# ---- faceted solids: a section (x, z corner points) lofted along y, every side a true plane
def loft(n, y0, s0, y1, s1, c, **k):
    six = lambda q: [q[0], q[1], q[1], q[2], q[3], q[3]]
    if len(s0) != len(s1): s0, s1 = (six(s0), s1) if len(s0) == 4 else (s0, six(s1))
    pts = [np.array((x, y0, z)) for x, z in s0] + [np.array((x, y1, z)) for x, z in s1]
    m = sum(pts)/len(pts); lo, hi = np.min(pts, 0), np.max(pts, 0); B = 2.5*float(np.linalg.norm(hi-lo)); N = len(s0)
    kids = [bx("stock", lo[0], hi[0], y0-.0006, y1, lo[2]-.0005, hi[2]+.0005, c)]
    for i in range(N):
        a, b, d, e = pts[i], pts[(i+1) % N], pts[N+i], pts[N+(i+1) % N]
        lead, lead1, other = (a, d, b) if abs(a[2]) <= abs(b[2]) else (b, e, a)
        if np.linalg.norm(other-lead) < 1e-7: other = e if lead is a else d
        p, v = lead, np.cross(other-lead, lead1-lead)
        if np.linalg.norm(v) < 1e-12: continue
        v = v/np.linalg.norm(v)
        if np.dot(v, p-m) < 0: v = -v
        u = np.cross(v, (0, 0, 1) if abs(v[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u)   # u stays flat: euler() breaks when u is along z
        ctr = m - v*np.dot(m-p, v) - v*B/2
        kids.append(box(f"f{i}", P(*ctr), P(B, B, B), c, rotate=euler(np.column_stack([u, np.cross(v, u), v])), mode="intersect"))
    return grp(n, kids, **k)
def wide(st, f): return [(y, [(x*f, z) for x, z in q]) for y, q in st]
def stack(n, st, c, **k):
    """Lofts through stations [(y, section), ...]."""
    return grp(n, [loft(f"{n}{i}", a[0], a[1], b[0], b[1], c) for i, (a, b) in enumerate(zip(st, st[1:]))], **k)
def dia(w, t, x=0): return [(x+w/2, 0), (x, t/2), (x-w/2, 0), (x, -t/2)]
def hx(w, t, x=0, f=.55): return [(x+w/2, 0), (x+w*f/2, t/2), (x-w*f/2, t/2), (x-w/2, 0), (x-w*f/2, -t/2), (x+w*f/2, -t/2)]
def ngon(r, n=6, x=0, z=0, a=0): return [(x+r*cs(a+i*360/n), z+r*sn(a+i*360/n)) for i in range(n)]
def tube(n, pts, r, c, **k):
    """Spline at any size: built ten times larger."""
    rs = r if isinstance(r, (list, tuple)) else [r]*len(pts)
    return fine(n, [spl(n+"_s", [(*p, q) for p, q in zip(pts, rs)], c)], 10) | k

def arm(n, side, y, L, c, h, t, tilt=0, flare=1.0):
    """Quillon: faceted bar with a flared, pointed end, running out from the middle."""
    st = [(0, hx(h, t)), (L*.62, hx(h*.55, t*.7)), (L*.82, dia(h*flare, t*.75)), (L, dia(.004, .006))]
    return grp(n, [stack(n+"l", st, c)], at=[0, y, 0], rotate=[0, 0, -side*(90-tilt)])
def wraps(n, y0, y1, r, t, c, count):
    return [torus(f"{n}{i}", [0, y0+(y1-y0)*(i+.5)/count, 0], r, t, c) for i in range(count)]
def bipyr(n, y0, ym, y1, r, c, sides=4):
    return stack(n, [(y0, ngon(.003, sides)), (ym, ngon(r, sides)), (y1, ngon(r*.45, sides))], c)

# ================================================================ potions
def prof_r(pr, y): return float(np.interp(y, [h for r, h in pr], [r for r, h in pr]))
def cork(y0, y1, r, c="#b98752"):
    return [lathe("plug", [0, 0, 0], [[r*.8, y0], [r*.95, y1-.02], [r*1.18, y1-.019], [r*1.3, y1]], c)]

@piece("health_potion")
def health_potion():
    # round flask 18 cm high, 12.6 cm across
    G, Au = "#c4303a", "#c9a05a"
    pr = [[.031, 0], [.037, .004], [.033, .009], [.051, .021], [.061, .040], [.063, .058], [.057, .082], [.040, .101], [.021, .113], [.0165, .122], [.016, .142], [.022, .145], [.022, .153], [.018, .155]]
    glass = shell("flask", pr, .0032, G, floor=.008)
    def on(th, y, s=0): r = prof_r(pr, y)+.0012; a = th+s/r; return (r*math.sin(a), y, r*math.cos(a))
    gold = []
    for q in range(4):
        th = q*math.pi/2
        for k, sg in enumerate((1, -1)):
            gold.append(tube(f"heart{q}{k}", [on(th, y, sg*s) for s, y in ((0, .029), (.012, .043), (.017, .058), (.010, .067), (.002, .062), (0, .052))], .0028, Au))
            gold.append(tube(f"curl{q}{k}", [on(th, y, sg*s) for s, y in ((.001, .030), (.020, .024), (.035, .032), (.038, .047), (.028, .053), (.023, .044))], .0026, Au))
    gold += [torus("foot_band", [0, .006, 0], .035, .0028, Au), torus("low_band", [0, .024, 0], .0535, .0024, Au)]
    return ("Health potion: round red glass flask with flared lip, gold heart scrollwork round its belly, cork",
            [layer("Glass", "clear_glass", [glass]), layer("Brass", "brass", gold), layer("Cork", "cork", cork(.134, .180, .0145))],
            {"mount": "surface", "sockets": {"drink": {"for": "potion", "at": [0, .084, 0], "size": .100}}, "parts": {"cork": part(["Cork"], "loose")}})

HEART = [((0, .014, .007), (.020, .040, .026), (.028, .072, .034), (.018, .088, .028))]
def heart_shape(n, grow, c, **k):
    return grp(n, [tube(f"{n}{i}", [(s*x, y, 0) for x, y, r in HEART[0]], [r+grow for x, y, r in HEART[0]], c, blend=.006) for i, s in enumerate((1, -1))], blend=k.pop("blend", 0), **k)
def heart_z(x, y):
    best = 0
    st = HEART[0]
    for a, b in zip(st, st[1:]):
        for t in np.linspace(0, 1, 30):
            cx, cy, r = (a[i]+(b[i]-a[i])*t for i in range(3))
            for s in (1, -1):
                q = r*r-(x-s*cx)**2-(y-cy)**2
                if q > best: best = q
    return math.sqrt(best)

@piece("love_potion")
def love_potion():
    # heart-shaped bottle 17 cm high, 12 cm wide
    G, Au, Pk, Rope = "#d9559a", "#d5ac5e", "#ff9fc6", "#b08a55"
    body = grp("bottle", [heart_shape("outer", 0, G), cyl("neck", [0, .122, 0], .0165, .056, G, blend=.008, round=.1),
                          cyl("foot", [0, .005, 0], .022, .010, G, blend=.008, round=.3), torus("lip", [0, .147, 0], .0175, .0048, G),
                          heart_shape("hollow", -.0034, G, mode="sub"), cyl("bore", [0, .125, 0], .0125, .07, G, mode="sub"),
                          bx("floor", -.1, .1, -.05, 0, -.1, .1, G, mode="sub")])
    def outline(k, cy, sg):
        out = []
        for t in np.linspace(0, math.pi, 8):
            x = sg*k*16*math.sin(t)**3; y = cy+k*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))
            out.append((float(x), float(y), heart_z(float(x), float(y))+.0012))
        return out
    trim = [tube(f"rim{sg}", outline(.0018, .062, sg), .0027, Au) for sg in (1, -1)]
    mid = lambda n, **k: grp(n, [poly("v", [(-.0262, .066), (0, .0345), (.0262, .066), (0, .076)], 0, .08, Pk), cyl("lobe", [.0137, .0745, .04], .0145, .08, Pk, axis="z", mirror="x")], **k)
    inner = [grp("raised", [heart_shape("skin", .0022, Pk), mid("cut", mode="intersect"), heart_shape("core", -.001, Pk, mode="sub")])]
    tie = [torus("tie1", [0, .116, 0], .0175, .0028, Rope), torus("tie2", [0, .122, 0], .0172, .0028, Rope),
           tube("loop", [(.017, .119, .002), (.034, .132, .004), (.044, .124, .004), (.032, .115, .004), (.017, .119, .002)], .0024, Rope),
           tube("end", [(.017, .119, .004), (.032, .112, .008), (.042, .103, .008)], .0024, Rope)]
    return ("Love potion: heart-shaped pink glass bottle, raised gold-rimmed heart, twine tie with a loop, cork",
            [layer("Glass", "clear_glass", [body]), layer("Glass_heart", "clear_glass", inner), layer("Brass", "brass", trim), layer("Rope", "rope", tie), layer("Cork", "cork", cork(.132, .172, .0135))],
            {"mount": "surface", "sockets": {"drink": {"for": "potion", "at": [0, .088, 0], "size": .046}}, "parts": {"cork": part(["Cork"], "loose")}})

def the_skull():
    """The skull of gr_02a (20 cm), its bone and teeth shapes."""
    src = (pathlib.Path(__file__).parent / "gr_02a.py").read_text(encoding="utf-8")
    fn = next(f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name == "skull"); fn.decorator_list = []
    ns = dict(globals()); exec(compile(ast.Module([fn], []), "skull", "exec"), ns)
    lay = ns["skull"]()[1]; return lay[0]["shapes"] + lay[1]["shapes"]
def recolour(s, a):
    s = dict(s); s["color"] = a.get(s.get("color"), s.get("color"))
    if "children" in s: s["children"] = [recolour(q, a) for q in s["children"]]
    return {k: v for k, v in s.items() if v is not None}
def skull_at(n, k, at):
    A = {"#e8dcc0": "#c2a878", "#d9caa8": "#b39868", "#5d4a36": "#33281a", "#f3ecd8": "#d8c495"}
    return grp(n, [fine(n+"_f", up([recolour(s, A) for s in the_skull()], k), 10)], at=at)

@piece("poison_bottle")
def poison_bottle():
    # apothecary bottle 18 cm plus skull stopper: 22 cm
    G, Br, Bn = "#2f6b33", "#a98c55", "#c2a878"
    pr = [[.036, 0], [.0405, .005], [.0405, .112], [.037, .124], [.028, .133], [.0165, .140], [.015, .163], [.021, .167], [.021, .175], [.017, .177]]
    glass = shell("bottle", pr, .0032, G, floor=.009)
    emblem = grp("emblem", [skull_at("face", .27, [0, .058, .027]), bx("front", -.05, .05, .04, .14, .038, .09, Bn, mode="intersect")])
    def on(x, y): a = x/.0413; return (.0413*math.sin(a), y, .0413*math.cos(a))
    bones = []
    for i, sg in enumerate((1, -1)):
        a, m, b = on(-.026*sg, .022), on(0, .037), on(.026*sg, .052)
        bones.append(tube(f"bone{i}", [a, m, b], .0033, Br))
        for j, (x, y) in enumerate(((-.026*sg, .022), (.026*sg, .052))):
            bones += [ball(f"knob{i}{j}{q}", P(*on(x+dx, y+dy)), .0085, Br) for q, (dx, dy) in enumerate(((.002*sg, -.003), (-.002*sg, .003)))]
    stopper = [lathe("plug", [0, 0, 0], [[.0115, .156], [.0135, .175], [.019, .177], [.017, .183]], Br), skull_at("top", .23, [0, .178, .001])]
    return ("Poison bottle: green glass apothecary bottle, skull and crossed bones on the front, skull stopper",
            [layer("Glass", "clear_glass", [glass]), layer("Bronze", "bronze", [emblem]+bones), layer("Bronze_stopper", "bronze", stopper)],
            {"mount": "surface", "sockets": {"drink": {"for": "potion", "at": [0, .10, 0], "size": .074}}, "parts": {"stopper": part(["Bronze_stopper"], "loose")}})

# ================================================================ magic things
@piece("magic_mirror")
def magic_mirror():
    # hand mirror 32 cm: oval frame 15 x 19 cm, turned-and-carved handle
    M, D, Gl = "#a39482", "#877865", "#dce7ec"
    Y, a, b = .222, .072, .092
    oval = lambda n, a_, b_, d, z, c, **k: S("cylinder", n, [0, Y, z], [2*a_, d, 2*b_], c, axis="z", **k)
    frame = grp("frame", [oval("out", a, b, .018, 0, M, round=.3), oval("window", a-.013, b-.013, .05, 0, M, mode="sub"), oval("back", a-.012, b-.012, .008, -.004, M)])
    beads = [ball(f"bead{i}", [(a-.004)*cs(i*11.25), Y+(b-.004)*sn(i*11.25), .007], .009, D) for i in range(32)]
    lip = [tube(f"lip{s}", [((a-.014)*s*sn(t), Y-(b-.014)*cs(t), .008) for t in range(0, 181, 30)], .0028, M) for s in (1, -1)]
    crest = [ball("crest", [0, Y+b+.008, 0], [.026, .030, .014], M, blend=.004)]
    scroll = []
    for s in (1, -1):
        scroll += [tube(f"top{s}", [(s*x, y, 0) for x, y in ((.003, Y+b+.014), (.018, Y+b+.006), (.032, Y+b-.006), (.030, Y+b-.014))], [.0055, .006, .0055, .004], M, blend=.003),
                   tube(f"side{s}", [(s*x, y, 0) for x, y in ((a-.010, Y+.024), (a+.001, Y+.012), (a+.002, Y), (a+.001, Y-.012), (a-.010, Y-.024))], [.004, .0055, .0065, .0055, .004], M, blend=.003),
                   tube(f"neck{s}", [(s*x, y, 0) for x, y in ((.006, .112), (.016, .124), (.028, .136), (.040, .144))], [.006, .0058, .005, .0038], M, blend=.004)]
    handle = [stack("grip", [(0, hx(.006, .006)), (.016, hx(.034, .012)), (.042, hx(.046, .013)), (.066, hx(.022, .012)), (.096, hx(.020, .012)), (.118, hx(.028, .012)), (.138, hx(.052, .014))], M),
              torus("knop", [0, .068, 0], .0108, .0042, D)]
    rose = lambda n, y, r: [ball(n, [0, y, .0065], [r, r, .006], D, mirror="z")] + [ball(f"{n}p{i}", [r*.85*cs(i*72+90), y+r*.85*sn(i*72+90), .0055], [r*.8, r*.8, .006], D, mirror="z") for i in range(5)]
    return ("Magic mirror: silver-framed oval hand mirror, beaded rim, scrolled crest, carved flat handle",
            [layer("Silver", "silver", [frame, grp("h", handle+crest)]+beads+lip+scroll+rose("rose", .036, .010)+rose("rose_top", Y+b+.008, .008), rough=.45),
             layer("Glass", "mirror_glass", [oval("pane", a-.0125, b-.0125, .005, .0015, Gl)])], {"mount": "held"})

@piece("magic_staff")
def magic_staff():
    # wizard's staff 1.75 m: two twisted stems, a claw of three around a long crystal
    W, W2, C, Bl = "#8a5a37", "#70472b", "#dce6ff", "#4f86d6"
    def helix(ph, y0, y1, turns, R, n): return [(R*cs(ph+360*turns*i/(n-1)), y0+(y1-y0)*i/(n-1), R*sn(ph+360*turns*i/(n-1))) for i in range(n)]
    stems = [spl("stem_a", [(*p, .019) for p in helix(0, .05, 1.40, 3, .015, 19)], W), spl("stem_b", [(*p, .016) for p in helix(180, .05, 1.40, 3, .017, 19)], W2)]
    foot = [spl("foot", [(.0, .026, 0, .026), (.004, .05, 0, .022), (.0, .10, 0, .02)], W, blend=.012)]
    claws = []
    for i in range(3):
        a = i*120
        pts = [(.016, 1.38, a), (.055, 1.46, a+45), (.070, 1.55, a+105), (.052, 1.64, a+170), (.032, 1.685, a+215)]
        claws.append(spl(f"claw{i}", [(r*cs(t), y, r*sn(t), q) for (r, y, t), q in zip(pts, (.018, .015, .013, .011, .008))], W, blend=.008))
    crystal_ = stack("gem", [(1.385, ngon(.012)), (1.46, ngon(.050)), (1.66, ngon(.058)), (1.75, ngon(.004))], C)
    stones = [ball(f"stone{i}", [0, y, .030], [.030, .062, .022], Bl) for i, y in enumerate((1.14, 1.30))] + [ball("stone_back", [0, 1.23, -.030], [.030, .062, .022], Bl)]
    return ("Magic staff: two wooden stems twisted together, three claws holding a long faceted crystal, blue stones set between the stems",
            [layer("Wood", "lumber", stems+foot+claws), layer("Crystal", "crystal", [crystal_]), layer("Gemstone", "gemstone", stones)], {"mount": "held"})

@piece("magic_ring")
def magic_ring():
    # finger ring 26 mm across, 30 mm with its stone
    Au, Au2, St, Bl = "#d8ab4e", "#b98a35", "#b9a2f2", "#56a7e8"
    R = .0108; cy = .0128
    half = lambda s: [(s*R*sn(t), cy-R*cs(t), 0) for t in range(0, 181, 30)]
    rr = [.0016, .0017, .0019, .0022, .0028, .0031, .0030]
    band = [tube(f"band{s}", half(s), rr, Au) for s in (1, -1)]
    Y = cy+R
    bezel = [lathe("cup", [0, 0, 0], [[.0030, Y-.001], [.0058, Y+.0018], [.0068, Y+.0036], [.0062, Y+.0044]], Au, blend=.0012)]
    claws = [ball(f"claw{i}", [.0061*cs(i*60+30), Y+.0046, .0061*sn(i*60+30)], .0021, Au2) for i in range(6)]
    side, stones = [], []
    for k, t in enumerate((122, -122)):
        px, py = R*sn(t), cy-R*cs(t)
        for s in (1, -1):
            side.append(torus(f"set{s}{k}", [px, py, s*.0030], .0026, .0007, Au2, axis="z"))
        stones.append(ball(f"side{k}", [px, py, 0], [.0044, .0044, .0080], Bl))
    scrolls = []
    return ("Magic ring: gold band thickening to the shoulders, claw-set violet stone, blue side stones, filigree",
            [layer("Gold", "gold", band+bezel+claws+side+scrolls), layer("Gemstone", "gemstone", [ball("stone", [0, Y+.0046, 0], [.0112, .0088, .0112], St)]+stones)], {"mount": "surface"})

@piece("magic_beans")
def magic_beans():
    # drawstring pouch 14 cm lying on its side, beans 28 mm spilling from its mouth
    Cl, Rp = "#b7a58c", "#8d6a45"
    belly = lambda g, **k: [ball("belly", [.040, .043, 0], [.108+g, .094+g, .114+g], Cl, **k), ball("sag", [.078, .034, 0], [.062+g, .070+g, .096+g], Cl, **k | {"blend": .02})]
    neckp = [[.034, 0], [.024, .022], [.029, .032], [.041, .048], [.044, .054]]
    throat = lathe("throat", [-.002, .043, 0], neckp, Cl, rotate=[0, 0, 90], blend=.014)
    inner = grp("inside", [ball("in", [.040, .043, 0], [.098, .084, .104], "#8f7f69"), lathe("bore", [.004, .043, 0], [[.027, 0], [.019, .026], [.025, .040], [.037, .055], [.042, .070]], "#8f7f69", rotate=[0, 0, 90], blend=.006)], mode="sub")
    folds = [tube(f"fold{i}", [(-.012, .043+.025*sn(a), .025*cs(a)), (.006, .043+.043*sn(a+6), .043*cs(a+6)), (.040, .043+.046*sn(a+14), .054*cs(a+14))], [.0022, .0042, .001], Cl, blend=.008) for i, a in enumerate((15, 55, 95, 135, 175))]
    frill = [ball(f"frill{i}", [-.057, .043+.045*sn(i*45), .045*cs(i*45)], [.012, .016, .016], Cl, mode="sub", blend=.006) for i in range(8)]
    sackg = grp("pouch", [*belly(0), throat, *folds, inner, *frill, bx("ground", -.2, .2, -.1, 0, -.2, .2, Cl, mode="sub")])
    neck = -.022
    cord = [torus("cord1", [neck, .043, 0], .0265, .0028, Rp, axis="x"), torus("cord2", [neck+.006, .043, 0], .027, .0028, Rp, axis="x")]
    for s in (1, -1):
        cord += [tube(f"tail{s}", [(neck, .036, s*.025), (neck+.004, .012, s*.042), (neck+.020, .0035, s*.062), (neck+.040, .0035, s*.072)], .0028, Rp),
                 ball(f"knot{s}", [neck+.040, .0050, s*.072], .0100, Rp)]
    cols = ["#5fc4b4", "#9b7fd1", "#d9719c", "#d8d58a", "#6aa9d8"]
    spots = [(-.052, .010, .000, 20, 0), (-.070, .009, .018, -40, 1), (-.072, .009, -.012, 75, 4), (-.092, .009, .004, 10, 2), (-.093, .009, .027, 60, 0),
             (-.092, .009, -.025, -20, 1), (-.114, .009, .014, -55, 3), (-.113, .009, -.012, 35, 0), (-.070, .009, .042, 5, 3), (-.058, .022, .012, 70, 1), (-.052, .020, -.014, -30, 2)]
    beans = [[] for _ in cols]
    for k, (x, y, z, a, c) in enumerate(spots):
        u, v = (cs(a), sn(a)), (-sn(a), cs(a))
        pts = [(x+u[0]*l+v[0]*w, y, z+u[1]*l+v[1]*w) for l, w in ((-.0065, -.0015), (0, .0030), (.0065, -.0015))]
        beans[c].append(tube(f"bean{k}", pts, [.0082, .0074, .0082], cols[c]))
    turn = lambda shapes: [grp("turn", shapes, rotate=[0, 42, 0])]
    return ("Magic beans: cloth drawstring pouch lying open, a little heap of coloured kidney beans spilling out",
            [layer("Cloth", "cloth", turn([sackg]), hollow=True), layer("Rope", "rope", turn(cord))] + [layer(f"Vegetable_{i+1}", "vegetable", turn(b), rough=.3) for i, b in enumerate(beans)], {"mount": "surface"})

@piece("crystal")
def crystal_():
    # cluster 20 cm high
    def shard(n, x, z, r, h, tz, tx, c, y=.012):
        return grp(n, [stack(n+"s", [(0, ngon(r*.85)), (h-r*1.7, ngon(r)), (h, ngon(.002))], c)], at=[x, y, z], rotate=[tx, 0, tz])
    a, b, c_, d = "#d8c8f4", "#aee4e2", "#f0c4e4", "#cfd8f6"
    main = [shard("main", .004, -.008, .033, .19, -3, -3, a), shard("left", -.038, .008, .022, .122, 20, 6, b), shard("right", .046, .004, .020, .110, -26, 2, c_)]
    small = [shard("front", .012, .034, .013, .070, -10, 24, d), shard("back", -.018, -.038, .018, .100, 12, -20, c_), shard("back2", .032, -.032, .014, .075, -30, -24, b)]
    rock = [shard(f"base{i}", x, z, r, h, tz, tx, "#cbc3d6", y=.004) for i, (x, z, r, h, tz, tx) in enumerate((
        (-.040, .030, .017, .048, 30, 30), (-.008, .040, .015, .040, 0, 35), (.036, .030, .017, .046, -35, 28), (.058, -.006, .014, .040, -55, 0), (-.058, -.004, .015, .044, 52, 0), (-.028, -.030, .018, .040, 30, -35), (.022, -.040, .016, .038, -20, -40)))]
    core = [lathe("bed", [0, 0, 0], [[.040, 0], [.046, .008], [.034, .020], [.010, .026]], "#b9b0c6")]
    g = grp("all", main+small+rock+core+[bx("ground", -.2, .2, -.1, 0, -.2, .2, a, mode="sub")])
    return "Crystal cluster: one tall six-sided point, leaning side points, a ring of stubby ones at the base", [layer("Crystal", "crystal", [g])], {"mount": "surface"}

# ================================================================ swords (point up, standing on the pommel)
@piece("crystal_sword")
def crystal_sword():
    # 1.05 m, broad six-sided blade with a long chisel point
    Bd, Mid, Gd, Gr = "#d3c6f2", "#a5e0e0", "#b9c4f0", "#c5d3e6"
    blade = [stack("blade", wide([(.255, hx(.096, .022, f=.45)), (.34, hx(.076, .022, f=.45)), (.91, hx(.070, .017, f=.45)), (1.05, dia(.003, .004))], 1.3), Bd)]
    mid = [stack("mid", [(.27, dia(.052, .038)), (.70, dia(.036, .032)), (.90, dia(.004, .012))], Mid)]
    guard = [arm("arm_r", 1, .242, .155, Gd, .046, .032, 14, 1.0), arm("arm_l", -1, .242, .155, Gd, .046, .032, 14, 1.0),
             stack("heart", [(.19, dia(.012, .016)), (.245, dia(.075, .044)), (.31, dia(.010, .018))], Gd)]
    grip = [lathe("core", [0, 0, 0], [[.015, .07], [.018, .14], [.016, .22]], Gr)] + wraps("w", .078, .205, .0165, .0042, "#aab9d2", 6)
    pom = [bipyr("pommel", 0, .040, .075, .034, Gd), cyl("neck", [0, .078, 0], .021, .012, Gd, round=.3)]
    return "Crystal sword 1.05 m: broad faceted blade with a pale green heart line, winged crystal guard, wrapped grip, pointed pommel", [
        layer("Crystal", "crystal", blade), layer("Crystal_heart", "crystal", mid), layer("Crystal_hilt", "crystal", guard+pom), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("ice_sword")
def ice_sword():
    # 1.15 m, long straight blade, forked frost guard
    Bd, Li, Gd, Gr, Gr2 = "#a9d8ec", "#dcf2fa", "#78b8da", "#4f8fb8", "#3b769e"
    blade = [stack("blade", wide([(.265, dia(.072, .022)), (.98, dia(.052, .015)), (1.15, dia(.003, .004))], 1.3), Bd)]
    collar = [stack("collar", [(.265, dia(.090, .028)), (.31, dia(.054, .028)), (.44, dia(.004, .022))], Li)]
    guard = []
    for s in (1, -1):
        guard += [arm(f"arm{s}", s, .250, .150, Gd, .036, .030, 0, .7),
                  grp(f"fork{s}", [stack(f"tine{s}", [(0, dia(.020, .018)), (.052, dia(.003, .006))], Gd)], at=[s*.095, .250, 0], rotate=[0, 0, -s*35]),
                  grp(f"fork2{s}", [stack(f"tine2{s}", [(0, dia(.020, .018)), (.052, dia(.003, .006))], Gd)], at=[s*.095, .250, 0], rotate=[0, 0, -s*145])]
    guard += [stack("heart", [(.205, dia(.014, .018)), (.252, dia(.062, .044)), (.305, dia(.012, .020))], Gd)]
    grip = [lathe("core", [0, 0, 0], [[.0145, .08], [.017, .15], [.0155, .235]], Gr)] + wraps("w", .09, .22, .016, .004, Gr2, 7)
    pom = [bipyr("pommel", 0, .052, .085, .028, Gd), torus("neck", [0, .087, 0], .017, .006, Li)]
    return "Ice sword 1.15 m: long pale blade with a frost point at its root, forked snowflake guard, blue grip, spiked pommel", [
        layer("Ice", "ice", blade), layer("Ice_collar", "ice", collar), layer("Ice_hilt", "ice", guard+pom), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("fire_sword")
def fire_sword():
    # 1.05 m, orange steel, brass cross with leaf ends
    Bd, Li, Br, Gr, Gr2, Or = "#d96a22", "#f7b04a", "#b99147", "#7a4326", "#4e2a18", "#c5732c"
    blade = [grp("wider", [stack("blade2", wide([(.255, hx(.084, .022, f=.3)), (.36, hx(.062, .021, f=.3)), (.72, hx(.072, .019, f=.3)), (.91, hx(.062, .016, f=.3)), (1.05, dia(.003, .004))], 1.3), Bd)])]
    mid = [stack("mid", [(.27, dia(.040, .038)), (.90, dia(.022, .028)), (1.0, dia(.003, .008))], Li)]
    guard = [arm("arm_r", 1, .242, .155, Br, .030, .026, -8, 1.7), arm("arm_l", -1, .242, .155, Br, .030, .026, -8, 1.7),
             stack("block", [(.205, dia(.030, .026)), (.245, dia(.078, .036)), (.295, dia(.022, .026))], Br),
             ball("jewel", [0, .247, .017], [.022, .030, .012], "#c23a20", mirror="z")]
    grip = [lathe("core", [0, 0, 0], [[.0145, .065], [.017, .14], [.0155, .215]], Gr)] + wraps("w", .072, .208, .016, .0042, Gr2, 6)
    pom = [bipyr("pommel", 0, .032, .066, .030, Or), cyl("neck", [0, .070, 0], .020, .012, Br, round=.3)]
    return "Sword with an orange blade 1.05 m: waisted blade with a bright midrib, brass guard with leaf ends and red jewel, leather grip, faceted pommel", [
        layer("Steel", "steel", blade), layer("Steel_ridge", "steel", mid), layer("Brass", "brass", guard), layer("Copper", "copper", pom), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("wooden_sword")
def wooden_sword():
    # child's practice sword 80 cm, sawn from a plank and whittled: thick, blunt edges
    W, D, L_ = "#b07c4c", "#8d5e37", "#6b4025"
    blade = grp("blade", [stack("b", [(.200, hx(.078, .024, f=.6)), (.68, hx(.070, .022, f=.6)), (.80, dia(.008, .010))], W),
                          grp("lines", [bx(f"g{i}", x, x+.0022, y0, y1, -.0126, -.0105, W, mirror="z") for i, (x, y0, y1) in enumerate(((-.006, .23, .66), (.010, .30, .50), (-.015, .44, .62)))], mode="sub"),
                          box("nick", [.0375, .47, 0], [.012, .012, .05], W, rotate=[0, 0, 45], mode="sub")])
    guard = [bx("cross", -.090, .090, .180, .208, -.018, .018, D, round=.2), bx("cap", .074, .096, .176, .212, -.020, .020, D, round=.3, mirror="x")]
    peg = [cyl("peg", [0, .194, 0], .007, .042, L_, axis="z")]
    grip = [lathe("core", [0, 0, 0], [[.015, .045], [.017, .12], [.016, .185]], D)]
    wr = wraps("w", .058, .170, .0165, .0046, L_, 6)
    pom = [stack("pommel", [(0, ngon(.017, 8)), (.012, ngon(.027, 8)), (.042, ngon(.027, 8)), (.055, ngon(.017, 8))], D)]
    return "Wooden sword 80 cm: whittled plank blade with a nick, square crossbar with a peg, cord-wound grip, knob pommel", [
        layer("Wood", "lumber", [blade]), layer("Wood_hilt", "lumber", guard+grip+pom+peg), layer("Leather", "leather", wr)], {"mount": "held"}

@piece("dagger")
def dagger():
    # quillon dagger 39 cm: double-edged diamond blade 23 cm
    St, I, G, G2 = "#d4d9de", "#9da3aa", "#6d4128", "#4f2d1b"
    blade = [stack("blade", [(.148, hx(.048, .012, f=.12)), (.29, dia(.038, .0095)), (.345, dia(.028, .008)), (.390, dia(.0025, .003))], St)]
    guard = [tube(f"quill{s}", [(0, .143, 0), (s*.028, .143, 0), (s*.048, .150, 0), (s*.056, .166, 0)], [.0085, .0068, .0058, .0062], I, blend=.003) for s in (1, -1)]
    guard += [bx("block", -.017, .017, .132, .155, -.010, .010, I, round=.3, blend=.003)]
    grip = [lathe("core", [0, 0, 0], [[.0115, .034], [.0145, .085], [.012, .134]], G)] + wraps("w", .044, .128, .0128, .0028, G2, 8)
    pom = [lathe("pommel", [0, 0, 0], [[.011, 0], [.019, .006], [.021, .020], [.017, .030], [.012, .036], [.010, .040]], I), torus("band", [0, .022, 0], .0205, .0022, I)]
    return "Dagger 39 cm: double-edged blade with a midrib, down-curled guard, leather-wound grip, domed pommel", [
        layer("Steel", "stainless_steel", blade), layer("Iron", "steel", guard+pom), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("rapier")
def rapier():
    # cup-hilt rapier 1.18 m
    St, I, G, G2 = "#d6dbe0", "#a9afb6", "#4b2b22", "#77706a"
    blade = [stack("blade", [(.165, hx(.026, .016, f=.8)), (.275, hx(.026, .016, f=.8)), (.29, dia(.025, .015)), (.90, dia(.017, .0125)), (1.18, dia(.003, .004))], St)]
    cup = grp("cup", [lathe("bowl", [0, 0, 0], [[.064, .168], [.062, .186], [.049, .204], [.028, .214], [.006, .217]], I),
                      lathe("inside", [0, 0, 0], [[.060, .14], [.0575, .184], [.045, .198], [.026, .207], [.010, .209]], I, mode="sub")])
    hilt = [cup, torus("rim", [0, .170, 0], .063, .0058, I), rod("quillons", [-.115, .158, 0], [.115, .158, 0], .0068, I, round_=.5),
            ball("end", [.116, .158, 0], .022, I, mirror="x"), cyl("socket", [0, .163, 0], .014, .026, I, round=.2),
            tube("bow", [(.066, .158, 0), (.070, .11, 0), (.056, .055, 0), (.030, .028, 0), (.008, .024, 0)], .0063, I),
            lathe("pommel", [0, 0, 0], [[.008, 0], [.012, .004], [.022, .018], [.022, .028], [.012, .040], [.012, .046]], I)]
    grip = [lathe("core", [0, 0, 0], [[.012, .042], [.015, .10], [.012, .155]], G)]
    wire = wraps("w", .05, .148, .0135, .0022, G2, 10)
    return "Rapier 1.18 m: slim diamond blade, fluted cup hilt, long quillons, knuckle bow, wire-bound grip, round pommel", [
        layer("Steel", "stainless_steel", blade), layer("Iron", "steel", hilt), layer("Leather", "leather", grip), layer("Iron_wire", "iron", wire)], {"mount": "held"}

@piece("cutlass")
def cutlass():
    # cutlass 82 cm: one edge toward +x, curving back, widening to a clipped point
    St, Br, G, G2 = "#cfd4d9", "#b9924a", "#6b3b26", "#3f2216"
    # y, edge x, back x, thickness
    st = [(.165, .022, -.018, .013), (.30, .023, -.022, .012), (.43, .017, -.033, .012), (.55, .004, -.052, .011), (.63, -.012, -.074, .010), (.69, -.033, -.096, .009), (.74, -.056, -.096, .0085), (.78, -.080, -.108, .007), (.825, -.122, -.126, .003)]
    st = [(y, (e+b)/2+(e-b)*f/2, (e+b)/2-(e-b)*f/2, t) for (y, e, b, t), f in zip(st, (1.15, 1.2, 1.3, 1.4, 1.5, 1.55, 1.6, 1.45, 1))]   # broad, as pictured
    sec = lambda e, b, t: [(e, 0), (e-(e-b)*.45, t/2), (b, t*.42), (b, -t*.42), (e-(e-b)*.45, -t/2)]
    blade = [stack("blade", [(y, sec(e, b, t)) for y, e, b, t in st], St)]
    for q in blade[0]["children"][1:]: q["blend"] = .0012
    fuller = [tube("fuller", [(-.008, .20, .0085), (-.014, .34, .0082), (-.027, .46, .0082), (-.048, .57, .008)], .004, St, mode="sub")]
    blade = [grp("b", blade+fuller+[grp("fb", [tube("fuller2", [(-.008, .20, -.0085), (-.014, .34, -.0082), (-.027, .46, -.0082), (-.048, .57, -.008)], .004, St)], mode="sub")])]
    guard = [tube("bow", [(.010, .162, 0), (.060, .150, 0), (.074, .095, 0), (.058, .038, 0), (.012, .020, 0)], [.009, .0085, .0085, .0075, .007], Br),
             S("cylinder", "shellplate", [.008, .162, 0], [.084, .014, .062], Br, round=.4),
             tube("curl", [(-.020, .162, 0), (-.052, .166, 0), (-.064, .186, 0), (-.050, .196, 0)], [.008, .0062, .0055, .007], Br),
             lathe("pommel", [0, 0, 0], [[.012, 0], [.021, .008], [.021, .026], [.017, .036]], Br)]
    grip = [lathe("core", [0, 0, 0], [[.0145, .032], [.018, .09], [.015, .160]], G)] + wraps("w", .046, .148, .0165, .0038, G2, 6)
    return "Cutlass 82 cm: broad curved blade with fuller and clipped point, brass knuckle bow and shell, ribbed leather grip", [
        layer("Steel", "steel", blade), layer("Brass", "brass", guard), layer("Leather", "leather", grip)], {"mount": "held"}

@piece("katana_display")
def katana_display():
    # katana 1.0 m and its scabbard on a two-step stand; edges down, ends curving up
    St, Au, Si, Di, Bk, Wd, Wd2 = "#d5dade", "#c29a4d", "#33292a", "#cdb27c", "#26242a", "#7a4a2c", "#5f3820"
    K = .14
    lay = lambda n, shapes: grp(n, shapes, rotate=[0, 0, -90])          # local y runs along world x, local -x is world up
    lx = lambda u, y0: -(y0+K*u*u)
    Y1, Y2, Z1, Z2 = .325, .185, -.022, .055
    us = [-.232, -.11, .03, .17, .31, .43]
    blade = [(u, [(lx(u, Y1)+w/2, Z1), (lx(u, Y1)+.002, Z1+t/2), (lx(u, Y1)-w/2, Z1+t*.4), (lx(u, Y1)-w/2, Z1-t*.4), (lx(u, Y1)+.002, Z1-t/2)])
             for u, w, t in [(u, .032-.008*(u+.232)/.66, .011) for u in us]]
    blade.append((.50, [(lx(.5, Y1)-.010+d, Z1+z) for d, z in ((.001, 0), (0, .002), (-.001, .0015), (-.001, -.0015), (0, -.002))]))
    steel = [lay("blade", [stack("bl", blade, St)])]
    oval = lambda u, y0, w, t, z: [(lx(u, y0)+a*w/2, z+b*t/2) for a, b in ((1, .4), (.55, 1), (-.55, 1), (-1, .4), (-1, -.4), (-.55, -1), (.55, -1), (1, -.4))]
    hu = [-.50, -.41, -.33, -.247]
    handle = [lay("tsuka", [stack("ts", [(u, oval(u, Y1, .033, .026, Z1)) for u in hu], Si)])]
    dm = [box(f"d{i}", [u, Y1+K*u*u, Z1+.0125], [.017, .017, .004], Di, rotate=[0, 0, 45]) for i, u in enumerate(np.linspace(-.47, -.275, 7))]
    dm += [d | {"name": d["name"]+"b", "at": [d["at"][0], d["at"][1], Z1-.0125]} for d in dm]
    fit = [S("cylinder", "tsuba", [-.24, Y1+K*.24**2, Z1], [.082, .012, .070], Au, axis="x", round=.3),
           lay("cap", [stack("cp", [(u, oval(u, Y1, .037, .030, Z1)) for u in (-.515, -.49)], Au), stack("habaki", [(u, oval(u, Y1, .037, .017, Z1)) for u in (-.236, -.200)], Au), stack("col", [(u, oval(u, Y1, .037, .030, Z1)) for u in (-.262, -.244)], Au)])]
    su = [-.39, -.26, -.13, 0, .13, .26, .385]
    saya = [lay("saya", [stack("sy", [(u, oval(u, Y2, .034, .027, Z2)) for u in su], Bk)])]
    bands = [lay("bands", [stack(f"bd{i}", [(u, oval(u, Y2, w, w*.8, Z2)) for u in (a, b)], Au) for i, (a, b, w) in enumerate(((-.408, -.378, .040), (-.21, -.19, .039), (-.16, -.14, .039), (.37, .40, .040)))])]
    stand = []
    for s, x in (("l", -.17), ("r", .19)):
        ys, yw = Y1+K*x*x-.015, Y2+K*x*x-.016
        stand += [grp(f"post_{s}", [bx("back", x-.016, x+.016, .03, ys+.018, -.045, .0, Wd, round=.15), bx("step", x-.016, x+.016, .03, yw+.018, -.01, .08, Wd, round=.15),
                                    cyl("n1", [x, ys+.017, Z1], .019, .06, Wd, axis="x", mode="sub"), cyl("n2", [x, yw+.018, Z2], .019, .06, Wd, axis="x", mode="sub")]),
                  bx(f"foot_{s}", x-.022, x+.022, 0, .036, -.095, .125, Wd2, round=.3)]
    stand += [bx("rail", -.17, .19, .05, .085, -.035, -.012, Wd2, round=.2), bx("rail2", -.17, .19, .05, .085, .045, .068, Wd2, round=.2)]
    return "Katana display: curved katana with wrapped handle and gold fittings above its black scabbard, on a two-step wooden stand", [
        layer("Steel", "steel", steel), layer("Silk", "silk", handle+dm), layer("Brass", "brass", fit), layer("Wood_saya", "lumber", saya, rough=.25, finish="varnished"),
        layer("Brass_saya", "brass", bands), layer("Wood", "lumber", stand)], {"mount": "surface", "parts": {"katana": part(["Steel", "Silk", "Brass"], "loose"), "scabbard": part(["Wood_saya", "Brass_saya"], "loose")}}

run(__file__)
