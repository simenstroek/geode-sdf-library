"""Grow sheet 28, rows 5 and 6: headgear. Every one is a real hollow shell with room for a head of 57 cm round."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

GOLD, BLACK = "#d9ad48", "#34353a"


def ell(n, at, size, c, **k): return ball(n, at, list(size), c, **k)
def yawed(n, kids, a, at=(0, 0, 0), tilt=0, **k): return grp(n, kids, at=P(*at), rotate=[tilt, a, 0], **k)
def around(a, r, y): return [r*sn(a), y, r*cs(a)]
def worn(y, w, x=0, z=0): return {"sockets": {"worn": {"fits": "head", "at": P(x, y, z), "size": w}}}
def tags(y, w, z=0, **k): return {"mount": "surface", **worn(y, w, z=z), **k}
def keep(n, x0, x1, y0, y1, z0, z1, c, **k): return bx(n, x0, x1, y0, y1, z0, z1, c, mode="intersect", **k)
def wedge(a0, a1, c):
    """Keep what lies between azimuths a0 and a1 (from +z toward +x, under 180 apart)."""
    return [box(f"half{i}", P(.5*cs(y), 0, -.5*sn(y)), [1, 1, 1], c, rotate=[0, y, 0], mode="intersect") for i, y in enumerate((a0, a1+180))]


def star(n, cx, cy, r, z0, z1, c, turn=0):
    def pt(a, q): return (cx+q*sn(a+turn), cy+q*cs(a+turn))
    rays = [poly(f"ray{i}", [pt(a, r), pt(a-36, r*.44), (cx, cy), pt(a+36, r*.44)], z0, z1, c) for i, a in enumerate(range(0, 360, 72))]
    return grp(n, rays)


@piece("wizard_hat")
def wizard_hat():
    # real size 38 cm brim, 31 cm high; opening 18 cm
    B, B2, Y = "#35519c", "#2c4587", "#e8c14c"
    outer = [[.105, 0], [.089, .05], [.066, .12], [.045, .19], [.029, .245]]
    brim = grp("brim", [lathe("disc", [0, 0, 0], [[.180, 0], [.190, .004], [.186, .008], [.100, .013]], B), cyl("bore", [0, 0, 0], .098, .1, B, mode="sub", round=0)])
    cone = grp("cone", [lathe("out", [0, 0, 0], outer, B), spl("tip", [[0, .232, 0, .031], [.008, .290, 0, .020], [.052, .303, 0, .012], [.092, .268, 0, .0042]], B, blend=.008),
                        lathe("in", [0, 0, 0], [[.099, -.01], [.083, .05], [.060, .12], [.038, .19], [.018, .236]], B, mode="sub")])
    band = grp("band", [lathe("o", [0, 0, 0], [[.107, .008], [.099, .034]], B2), lathe("i", [0, 0, 0], [[.100, .002], [.090, .042]], B2, mode="sub")])
    def on_cone(n, items):
        kids = [yawed(f"{n}{i}", [star("s", 0, h, r*1.18, .012, .2, Y, turn=t)], a) for i, (a, h, r, t) in enumerate(items)]
        kids += [lathe("skin", [0, 0, 0], [[q+.0022, h] for q, h in outer], Y, mode="intersect"),
                 lathe("core", [0, 0, 0], [[q-.003, h] for q, h in [[.105, -.01], *outer[1:], [.02, .27]]], Y, mode="sub")]
        return grp(n, kids)
    stars = [on_cone("cone_stars", [(0, .075, .022, 0), (44, .158, .022, 10), (-42, .150, .019, -12), (60, .062, .019, 14), (-62, .065, .020, 6), (4, .200, .015, 8),
                                    (112, .115, .020, 0), (-112, .120, .020, 0), (170, .070, .022, 8), (-160, .170, .017, 0), (135, .185, .014, 0)])]
    for i, a in enumerate((12, 62, -40, -92, 118, 170, -142)):
        stars.append(yawed(f"brim_star{i}", [grp("flat", [star("s", 0, 0, .017, .004, .0137, Y, turn=i*23)], at=P(0, 0, .150), rotate=[-90, 0, 0])], a))
    return ("Wizard hat: blue felt cone with a bent tip, wide brim, gold felt stars", [layer("Felt", "felt", [brim, cone, band], hollow=True), layer("Felt_stars", "felt", stars)], tags(.03, .18))


@piece("santa_hat")
def santa_hat():
    # real size about 34 cm across with the pompom, 20 cm high; opening 18 cm
    R, W = "#d8343a", "#f7f4ee"
    cap = grp("cap", [lathe("dome", [0, 0, 0], [[.100, .030], [.096, .075], [.080, .120], [.050, .155], [.012, .172]], R),
                      spl("tail", [[-.005, .135, 0, .052], [.060, .175, 0, .042], [.122, .160, .004, .027], [.150, .105, .008, .018], [.153, .065, .010, .014]], R, blend=.028),
                      lathe("in", [0, 0, 0], [[.090, -.01], [.086, .075], [.070, .115], [.040, .145], [.008, .158]], R, mode="sub")])
    roll = grp("roll", [lathe("band", [0, 0, 0], [[.092, 0], [.108, .003], [.118, .016], [.121, .034], [.117, .054], [.106, .067], [.090, .071]], W),
                        cyl("bore", [0, 0, 0], .088, .3, W, mode="sub", round=0)])
    return ("Santa hat: red cap flopping to one side, smooth white rolled trim and a pompom", [layer("Velvet", "velvet", [cap], rough=.85, hollow=True), layer("Fur", "fur", [roll, ball("pompom", [.157, .040, .012], .076, W)])], tags(.02, .178))


@piece("jester_hat")
def jester_hat():
    # real size 40 cm across the points, 23 cm high; opening 18 cm
    Y, V, G, R = "#e0ad2e", "#6c409e", "#2f8c50", "#c23b30"
    cols = {"yellow": Y, "purple": V, "green": G, "red": R}
    quads = {"yellow": (-90, 0), "purple": (0, 90), "red": (90, 180), "green": (-180, -90)}
    shapes = {k: [] for k in cols}
    for k, (a0, a1) in quads.items():
        c = cols[k]
        shapes[k].append(grp("panel", [lathe("crown", [0, 0, 0], [[.100, 0], [.099, .050], [.096, .075], [.078, .108], [.045, .128], [.008, .136]], c), *wedge(a0, a1, c),
                                       lathe("in", [0, 0, 0], [[.091, -.01], [.090, .050], [.084, .078], [.062, .104], [.030, .119]], c, mode="sub")]))
    horns = [("yellow", [(-68, .060, .075, .046), (-74, .125, .140, .033), (-78, .178, .124, .019), (-80, .190, .072, .008)]),
             ("purple", [(68, .060, .075, .046), (74, .125, .140, .033), (78, .178, .124, .019), (80, .190, .072, .008)]),
             ("green", [(-128, .055, .088, .040), (-122, .105, .175, .026), (-115, .160, .178, .014), (-108, .188, .140, .007)]),
             ("yellow", [(128, .055, .088, .040), (122, .105, .175, .026), (115, .160, .178, .014), (108, .188, .140, .007)])]
    bells = []
    for i, (k, pts) in enumerate(horns):
        q = [[*around(a, r, y), t] for a, r, y, t in pts]
        shapes[k].append(spl(f"horn{i}", q, cols[k], blend=.012))
        bells.append(q[-1][:3])
    back = [[0, .095, -.055, .040], [0, .180, -.062, .028], [.020, .222, -.045, .016], [.052, .205, -.030, .007]]
    shapes["red"].append(spl("horn_back", back, R, blend=.012)); bells.append(back[-1][:3])
    metal = []
    for i, p in enumerate(bells):
        x, y, z = p
        metal += [ball(f"bell{i}", [x, y-.017, z], .036, GOLD), ball(f"eye{i}", [x, y-.001, z], .012, GOLD)]
    order = {-75: "green", -45: "red", -15: "green", 15: "red", 45: "yellow", 75: "red", 105: "yellow", 135: "green", 165: "yellow", -165: "yellow", -135: "red", -105: "yellow"}
    for k, c in cols.items():
        teeth = [yawed(f"tooth{a}", [poly("t", [(-.027, .006), (.027, .006), (0, .056)], .05, .2, c)], a) for a, n in order.items() if n == k]
        shapes[k].append(grp("zigzag", teeth + [cyl("skin", [0, .03, 0], .1028, .07, c, mode="intersect", round=0), cyl("core", [0, .03, 0], .097, .2, c, mode="sub", round=0)]))
    hems = grp("hem", [torus("h", [0, .006, 0], .100, .006, R)])
    layers = [layer(f"Felt_{k}", "felt", v + ([hems] if k == "red" else []), hollow=True) for k, v in shapes.items()]
    return ("Jester hat: four coloured panels, five drooping points with brass bells, zigzag border", layers+[layer("Brass", "brass", metal)], tags(.025, .182))


@piece("graduation_cap")
def graduation_cap():
    # real size board 24 cm square, 11 cm high; cap opening 18 cm
    K, K2, T = "#4d4f58", "#5b5d67", "#3b3c44"
    skull = grp("skull", [lathe("out", [0, 0, 0], [[.092, 0], [.090, .012], [.094, .050], [.097, .085], [.090, .104]], K),
                          lathe("in", [0, 0, 0], [[.087, -.01], [.085, .012], [.089, .050], [.091, .084], [.084, .097]], K, mode="sub")])
    hem = grp("hem", [cyl("o", [0, .006, 0], .0945, .012, K2, round=.15), cyl("i", [0, .006, 0], .087, .1, K2, mode="sub", round=0)])
    board = bx("board", -.122, .122, .100, .111, -.122, .122, K2, round=.1)
    button = lathe("button", [0, .110, 0], [[.014, 0], [.013, .006], [.007, .010]], T)
    cord = bent("cord", [(0, .115, 0), (.060, .114, .036), (.125, .113, .070), (.132, .096, .073), (.133, .062, .073)], .0032, T, f=.012)
    strands = [rod(f"strand{i}", [.133, .052, .073], [.133+dx, .0032, .073+dz], .0032, T, round_=.8) for i, (dx, dz) in
               enumerate(((0, 0), (.014, .006), (-.010, .010), (.006, .018), (.018, -.008), (-.004, -.012), (.022, .012)))]
    head = lathe("head", [.133, 0, .073], [[.0085, .035], [.0075, .058], [.0045, .066]], T)
    band = cyl("clasp", [.133, .055, .073], .0095, .011, GOLD, round=.2)
    return ("Graduation cap: square board on a fitted cap, button, cord and tassel with a gold clasp", [layer("Cloth", "cloth", [skull, hem, board, button], hollow=True), layer("Silk_tassel", "silk", [cord, head, *strands], rough=.6), layer("Brass", "brass", [band])], tags(.02, .174))


@piece("crown_of_flowers")
def crown_of_flowers():
    # real size 26 cm across, 6 cm high; opening 17 cm
    L, L2, ST = "#5f7f3c", "#74934a", "#55693a"
    R = .102
    stem = [torus("ring", [0, .016, 0], R, .011, ST)]
    leaves, leaves2 = [], []
    for i in range(44):
        a = i*360/44; out = (i % 4 - 1.5)
        g = yawed(f"leaf{i}", [ell("blade", [.0, 0, 0], [.050, .008, .019], L if i % 2 else L2, rotate=[0, out*17, 8 if i % 3 else -8])], a, at=around(a, R+out*.010, .012+(i % 3)*.008))
        (leaves if i % 2 else leaves2).append(g)
    white, purple, yellow, eye = [], [], [], []
    for i in range(22):
        a = i*360/22+7
        leaves2.append(yawed(f"sprig{i}", [ell("blade", [0, .010, 0], [.012, .034, .007], L2, rotate=[0, 0, 22 if i % 2 else -22])], a, at=around(a, R+(.012 if i % 3 else -.012), .022), tilt=38 if i % 3 else -30))
    spots = [(2, "w", .023, .012), (30, "y", .014, .0), (52, "p", .019, .006), (84, "w", .018, -.008), (115, "p", .016, .010), (142, "y", .018, .004), (168, "w", .020, .006),
             (200, "p", .019, -.006), (226, "y", .015, .008), (252, "w", .020, .004), (283, "p", .019, .012), (312, "w", .022, .008), (336, "y", .015, -.008)]
    for i, (a, k, r, off) in enumerate(spots):
        r *= 1.14
        col = {"w": "#f3f0e6", "p": "#a98ac9", "y": "#eac143"}[k]
        petals = [yawed(f"petal{j}", [ell("p", [0, 0, r*.56], [r*.52, .0062, r*.98], col, rotate=[-10, 0, 0])], j*360/8+i*11) for j in range(8)]
        at = around(a, R+off+.004, .036)
        {"w": white, "p": purple, "y": yellow}[k].append(yawed(f"flower{i}", petals, a, at=at, tilt=32))
        eye.append(yawed(f"eye{i}", [ell("heart", [0, .0025, 0], [r*.62, r*.45, r*.62], "#d98a24" if k != "y" else "#b8701f")], a, at=at, tilt=32))
    for i, a in enumerate((16, 40, 70, 100, 130, 155, 185, 213, 240, 268, 298, 350)):
        yellow.append(ball(f"bud{i}", around(a, R+(.022 if i % 2 else -.016), .030), .013, "#eac143"))
    return ("Flower crown: ring of leaves set with white daisies, purple and yellow flowers",
            [layer("Leaf", "leaf", stem+leaves), layer("Leaf_light", "leaf", leaves2), layer("Flower_white", "flower", white), layer("Flower_purple", "flower", purple),
             layer("Flower_yellow", "flower", yellow), layer("Flower_heart", "flower", eye)], tags(.02, .175))


@piece("tiara")
def tiara():
    # real size 17 cm wide, 8 cm high; opening 16 cm
    S_, W, V = "#e6eaf0", "#ffffff", "#c3adea"
    R = .080
    def stand(n, a, kids, r=R): return yawed(n, kids, a, at=around(a, r, 0))
    band = grp("band", [torus("low", [0, .0045, 0], R, .0045, S_), torus("up", [0, .0135, 0], R, .0028, S_), keep("front", -.1, .1, 0, .03, -.034, .1, S_)])
    silver, gems = [band], []
    loops = [(0, .022, .034), (21, .0165, .028), (40, .0140, .025), (58, .0115, .022), (75, .0095, .020), (91, .0078, .0185), (105, .0065, .0165)]
    for i, (a, r, y) in enumerate(loops):
        for s in ((0,) if a == 0 else (-1, 1)):
            b = a*(s or 1)
            silver.append(stand(f"loop{i}{s}", b, [torus("ring", [0, y, 0], r, .0028, S_, axis="z"), rod("post", [0, .006, 0], [0, y-r, 0], .0028, S_)]))
            gems.append(stand(f"gem{i}{s}", b, [ball("g", [0, y+r+.002, 0], .0085 if a < 50 else .007, W)]))
    silver.append(stand("top_loop", 0, [torus("ring", [0, .065, 0], .0105, .0026, S_, axis="z"),
                                        rod("x1", [-.020, .010, .001], [.006, .042, .001], .0026, S_), rod("x2", [.020, .010, .001], [-.006, .042, .001], .0026, S_)]))
    for s in (-1, 1):
        silver.append(stand(f"web{s}", s*31, [rod("a", [-.016, .008, 0], [.010, .030, 0], .0024, S_), rod("b", [.016, .008, 0], [-.010, .030, 0], .0024, S_)]))
        silver.append(stand(f"web2{s}", s*66, [rod("a", [-.012, .008, 0], [.008, .022, 0], .0022, S_), rod("b", [.012, .008, 0], [-.008, .022, 0], .0022, S_)]))
    purple = [stand("big", 0, [ell("g", [0, .034, 0], [.018, .023, .011], V), ell("top", [0, .082, 0], [.014, .015, .010], V), ell("low", [0, .013, .002], [.009, .011, .009], V)])]
    gems += [stand(f"stud{a}", a, [ball("g", [0, .0048, .004], .0062, W)]) for a in range(-105, 106, 15)]
    return ("Tiara: silver band with loops rising to the middle, clear and lilac stones", [layer("Silver", "silver", silver, rough=.3, metal=.55), layer("Gemstone", "gemstone", gems), layer("Gemstone_lilac", "gemstone", purple)], tags(.012, .158))


@piece("turban")
def turban():
    # real size 24 cm wide, 16 cm high, 26 cm deep; opening 17 cm
    BASE, A, B, IN = "#e3d6bd", "#f6eeda", "#ece0c6", "#b09e82"
    cy, ha, hb, hc = .052, .110, .097, .121
    def floor(c): return keep("floor", -.2, .2, 0, .3, -.2, .2, c)
    def inside(c): return ell("in", [0, .046, .004], [.194, .164, .220], c, mode="sub")
    def notch(c): return poly("notch", [(-.058, -.012), (.058, -.012), (0, .046)], .04, .2, c, mode="sub")
    def fold(n, side, off, c, proud):
        t = 36*side
        nv = (-sn(t)*ha, cs(t)*hb, -.16*hc); l = math.hypot(*nv); u = [q/l for q in nv]; d = off/l
        if abs(d) >= .97: return None
        e1 = [u[1], -u[0], 0]; m = math.hypot(*e1); e1 = [q/m for q in e1]
        e2 = [u[1]*e1[2]-u[2]*e1[1], u[2]*e1[0]-u[0]*e1[2], u[0]*e1[1]-u[1]*e1[0]]
        rho = math.sqrt(1-d*d); n_ = 72; pts = []
        for i in range(n_):
            q = math.radians(i*360/n_)
            v = [u[j]*d+rho*(math.cos(q)*e1[j]+math.sin(q)*e2[j]) for j in range(3)]
            x, y, z = v[0]*ha, cy+v[1]*hb, v[2]*hc
            pts.append((x, y, z) if y > -.006 and x*side < .020 else None)
        start = next((i for i in range(n_) if pts[i] is None), 0); runs = [[]]
        for p in pts[start:]+pts[:start]:
            if p: runs[-1].append(p)
            elif runs[-1]: runs.append([])
        run_ = max(runs, key=len)
        if len(run_) < 6: return None
        k = min(8, max(4, len(run_)//6+2)); pick = [run_[round(i*(len(run_)-1)/(k-1))] for i in range(k)]
        out = []
        for i, (x, y, z) in enumerate(pick):
            r = .0100 if i in (0, k-1) else .0158
            g = (x/ha**2, (y-cy)/hb**2, z/hc**2); gl = math.hypot(*g)
            sink = r-proud if i not in (0, k-1) else r-.001
            out.append([x-g[0]/gl*sink, y-g[1]/gl*sink, z-g[2]/gl*sink, r])
        return spl(n, out, c, blend=.0015)
    sets = {0: [], 1: []}
    for side, shift, proud in ((1, 0, .0064), (-1, .002, .0086)):
        for i, off in enumerate((-.052, -.026, .000, .026, .052, .076)):
            f = fold(f"fold{side}{i}", side, off+shift, A if i % 2 else B, proud+(.0012 if i % 2 else 0))
            if f: sets[i % 2].append(f)
    base = ell("base", [0, cy, 0], [2*ha, 2*hb, 2*hc], BASE)
    one = grp("wound", [base, *sets[0], inside(BASE), notch(BASE), floor(BASE)])
    two = grp("wound_light", [*sets[1], inside(A), notch(A), floor(A)])
    cap = grp("under", [ell("o", [0, .046, .002], [.198, .168, .226], IN), ell("i", [0, .040, .004], [.180, .150, .206], IN, mode="sub"), floor(IN)])
    return ("Turban: cream cloth wound in broad overlapping folds that cross at the front", [layer("Cotton", "cotton", [one], hollow=True), layer("Cotton_light", "cotton", [two], hollow=True), layer("Cotton_shade", "cotton", [cap], hollow=True)], tags(.03, .172))


@piece("headband")
def headband():
    # real size 14 cm wide, 16 cm high, padded band 2.4 cm wide with a knot on top
    C, C2 = "#dcbfab", "#d0af9b"
    half = [[.050, .0065, 0, .0058], [.070, .055, 0, .0085], [.064, .118, 0, .0115], [.030, .150, 0, .0128], [-.002, .156, 0, .013]]
    arch = [spl("right", half, C, blend=.004), spl("left", [[-p[0], *p[1:]] for p in half], C, blend=.004)]
    for s in (-1, 1):
        arch.append(spl(f"fold{s}", [[s*.060, .022, .004, .0040], [s*.072, .062, .0065, .0048], [s*.060, .116, .0085, .0048], [s*.030, .146, .0095, .0042]], C2, blend=.002))
    knot = grp("knot", [ell("core", [0, .158, 0], [.034, .034, .040], C2),
                        ell("wrap_a", [-.008, .159, 0], [.018, .040, .045], C, rotate=[0, 0, -35], blend=.002),
                        ell("wrap_b", [.009, .158, 0], [.017, .038, .044], C, rotate=[0, 0, 40], blend=.002),
                        ell("end_a", [-.019, .172, .004], [.024, .012, .018], C2, rotate=[0, 0, 30], blend=.006),
                        ell("end_b", [.019, .171, -.004], [.024, .012, .018], C2, rotate=[0, 0, -30], blend=.006)])
    return ("Headband: padded velvet band with a knot on top, thin ends", [layer("Velvet", "velvet", [*arch, knot], rough=.85)], tags(.095, .13))


@piece("ear_muffs")
def ear_muffs():
    # real size 19 cm wide, 19 cm high; two furry cups 9.5 cm on a furry band
    F, F2, IN, K = "#f3eadb", "#e8ddcb", "#c9baa4", "#8d8174"
    cups = []
    for s in (-1, 1):
        inner = -s
        cups.append(grp(f"cup{s}", [ell("puff", [0, 0, 0], [.066, .098, .096], F), bx("flat", *sorted((inner*.020, inner*.08)), -.07, .07, -.07, .07, F, mode="sub"),
                                    torus("cushion", [inner*.019, -.002, 0], .026, .0105, F, axis="x"), ell("centre", [inner*.019, -.002, 0], [.012, .040, .038], IN)],
                        at=P(s*.072, .049, 0), rotate=[0, s*38, 0]))
    half = [[.080, .084, 0, .0115], [.083, .137, 0, .013], [.053, .177, 0, .0135], [-.002, .191, 0, .0135]]
    band = [spl("right", half, F2, blend=.003), spl("left", [[-p[0], *p[1:]] for p in half], F2, blend=.003)]
    hinge = [rod("collar", [.0792, .093, 0], [.0802, .108, 0], .0138, K, round_=.3, mirror="x")]
    return ("Ear muffs: two round furry cups on a padded furry band", [layer("Fur", "fur", cups), layer("Fur_band", "fur", band), layer("Plastic", "plastic", hinge)], tags(.07, .135))


@piece("propeller_hat")
def propeller_hat():
    # real size cap 19 cm wide, 26 cm long with the peak, 17 cm high; propeller 24 cm
    R, Y, B, G = "#cc3b34", "#e9b93a", "#3569bd", "#35884a"
    def panel(a0, a1, c, n):
        return grp(n, [ell("dome", [0, .020, 0], [.196, .220, .204], c), *wedge(a0, a1, c), keep("floor", -.2, .2, .016, .3, -.2, .2, c),
                       ell("in", [0, .018, 0], [.184, .206, .192], c, mode="sub")])
    pans = {R: [], Y: [], B: []}
    for i, c in enumerate((Y, B, R, Y, B, R)):
        a = -30+i*60
        pans[c].append(panel(a+.6, a+59.4, c, f"panel{i}"))
    peak = grp("peak", [ell("disc", [0, .020, .075], [.168, .016, .208], G, rotate=[8, 0, 0]), cyl("head", [0, 0, 0], .0955, .3, G, mode="sub", round=0),
                        keep("fwd", -.2, .2, -.1, .2, .05, .3, G)])
    sweat = grp("sweat", [cyl("o", [0, .020, 0], .0995, .012, G, round=.3), cyl("i", [0, .02, 0], .092, .1, G, mode="sub", round=0)])
    top = .130
    hub = [ball("button", [0, top, 0], .024, R), cyl("stem", [0, top+.020, 0], .0045, .036, Y), ball("collar", [0, top+.020, 0], .015, Y)]
    blades = [ell("blade", [.062, top+.038, 0], [.108, .0065, .030], B, rotate=[14, 0, 0]), ell("blade2", [-.062, top+.038, 0], [.108, .0065, .030], B, rotate=[-14, 0, 0]),
              cyl("boss", [0, top+.038, 0], .010, .012, B, round=.3)]
    cap = ball("cap_top", [0, top+.047, 0], .012, R)
    return ("Propeller beanie: cap of red, yellow and blue panels, green peak, two-bladed propeller on top",
            [layer("Cotton_red", "cotton", pans[R]+[hub[0]]), layer("Cotton_yellow", "cotton", pans[Y]), layer("Cotton_blue", "cotton", pans[B]), layer("Cotton_green", "cotton", [peak, sweat]),
             layer("Plastic_stem", "plastic", hub[1:]), layer("Plastic_propeller", "plastic", blades), layer("Plastic_nut", "plastic", [cap])],
            tags(.035, .182, parts={"propeller": part(["Plastic_propeller", "Plastic_nut"], "spin", [0, top+.038, 0], [0, 1, 0])}))


@piece("bike_helmet")
def bike_helmet():
    # real size 22 cm wide, 28 cm long, 25 cm high with the straps; 14 vents
    S_, K, ST, RED = "#bac0c8", "#4a4d55", "#45474f", "#cc3e34"
    def shellform(c):
        return [ell("out", [0, .168, 0], [.220, .174, .280], c), ell("in", [0, .160, .002], [.178, .138, .236], c, mode="sub")]
    def cuts(c):
        out = []
        for n, x, z, ln, w, yaw in (("a", .018, .048, .082, .021, 3), ("b", .018, -.056, .090, .021, -3), ("c", .054, .038, .086, .022, 10), ("d", .054, -.054, .088, .022, -11),
                                    ("e", .086, -.002, .080, .017, 0)):
            out.append(box(f"vent_{n}", P(x, .25, z), [w, .14, ln], c, rotate=[0, yaw, 0], mode="sub", round=.95, mirror="x"))
        out += [box(f"side{i}", [.11, .168, z], [.09, .020, .040], c, rotate=[t, 0, 0], mode="sub", round=.9, mirror="x") for i, (z, t) in enumerate(((.052, 22), (-.058, -24)))]
        out.append(box("brow", [0, .172, .145], [.050, .022, .09], c, mode="sub", round=.9))
        out.append(box("tail", [0, .185, -.14], [.044, .024, .08], c, mode="sub", round=.9))
        return out
    def under(c, y, mode): return box("cut", P(0, y-.3, 0), [.6, .6, .6], c, rotate=[-6, 0, 0], mode=mode)
    upper = grp("upper", shellform(S_)+cuts(S_)+[under(S_, .164, "sub")])
    lower = grp("lower", shellform(K)+cuts(K)+[under(K, .164, "intersect"), under(K, .130, "sub")])
    ribs = []
    peak = grp("peak", [ell("disc", [0, .166, .112], [.172, .012, .100], K, rotate=[14, 0, 0]), ell("head", [0, .165, 0], [.196, .15, .256], K, mode="sub")])
    straps = []
    for s in (-1, 1):
        j = (s*.074, .062, .040)
        straps += [bent(f"front{s}", [(s*.090, .150, .062), j], .0048, ST), bent(f"rear{s}", [(s*.092, .148, -.050), j], .0048, ST),
                   bent(f"chin{s}", [j, (s*.052, .022, .058), (s*.012, .0062, .066)], .0052, ST, f=.02),
                   box(f"slider{s}", P(*j), [.012, .022, .018], ST, round=.3)]
    buckle = [bx("buckle", -.020, .020, 0, .015, .056, .078, RED, round=.4)]
    clasp = [bx("male", -.006, .006, -.0005, .017, .054, .080, ST, round=.3)]
    return ("Bicycle helmet: silver shell with vents cut through, black lower rim and peak, straps with a red buckle",
            [layer("Plastic", "plastic", [upper]+ribs, finish="painted", hollow=True), layer("Plastic_rim", "plastic", [lower, peak], hollow=True), layer("Cloth_straps", "cloth", straps), layer("Plastic_buckle", "plastic", buckle)], tags(.16, .176))


def rrect(n, w, h, r, y, z0, z1, c, **k):
    """Rounded rectangle seen from the front, pushed along z."""
    kids = [bx("tall", -w/2+r, w/2-r, y-h/2, y+h/2, z0, z1, c), bx("wide", -w/2, w/2, y-h/2+r, y+h/2-r, z0, z1, c)]
    kids += [cyl(f"corner{i}", [sx*(w/2-r), y+sy*(h/2-r), (z0+z1)/2], r, z1-z0, c, axis="z", round=0) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    return grp(n, kids, **k)


@piece("motorcycle_helmet")
def motorcycle_helmet():
    # real size 26 cm wide, 30 cm long, 27 cm high; full face
    K, K2, FOAM, GL, RED = "#6a6f7a", "#44464d", "#80828a", "#9bb4c4", "#c23c34"
    def body(o, c, n="body", **k):
        return grp(n, [ell("main", [0, .150, -.006], [.262+2*o, .252+2*o, .300+2*o], c), ell("chin", [0, .078, .016], [.232+2*o, .166+2*o, .272+2*o], c, blend=.05)], **k)
    def hole(c, grow=0, mode="sub"): return rrect("window", .214+grow, .092+grow, .038+grow/2, .158, .030, .25, c, mode=mode)
    def neck(c): return cyl("neck", [0, 0, -.004], .088, .15, c, mode="sub", round=0)
    def floor(c): return keep("floor", -.2, .2, 0, .4, -.2, .2, c)
    def inner(o, c): return body(o, c, n="cavity", mode="sub")
    shell_ = grp("shell", [body(0, K), inner(-.016, K), neck(K), hole(K), floor(K),
                           bx("vent_slot", -.034, .034, .045, .058, .11, .2, K, mode="sub", round=.5)])
    frame = grp("frame", [body(.0035, K2), inner(-.010, K2), hole(K2, .022, "intersect"), hole(K2, 0)])
    visor = grp("visor", [body(-.001, GL), inner(-.006, GL), hole(GL, .004, "intersect")])
    liner = grp("liner", [body(-.014, FOAM), inner(-.028, FOAM), neck(FOAM), hole(FOAM, .004), floor(FOAM)])
    rim = grp("neckroll", [torus("roll", [0, .012, -.004], .096, .011, K2)])
    trim = [box(f"topvent{i}", [s*.040, .2655, .040], [.028, .012, .060], K2, rotate=[14, s*8, 0], round=.6) for i, s in enumerate((-1, 1))]
    trim += [box("crown_vent", [0, .2715, -.030], [.040, .012, .050], K2, round=.6)]
    trim += [bx("grille", -.036, .036, .048, .055, .128, .142, K2, round=.3)]
    trim += [box("spoiler", [0, .205, -.146], [.086, .016, .028], K2, rotate=[-55, 0, 0], round=.7)]
    trim += [box("cheek_vent", [.050, .070, .132], [.030, .012, .022], K2, rotate=[0, 24, 18], round=.5, mirror="x")]
    pivots = [cyl("pivot", [.124, .153, .048], .022, .016, K2, axis="x", round=.35, mirror="x"), cyl("screw", [.133, .153, .048], .009, .006, "#8b8e94", axis="x", round=.3, mirror="x")]
    tab = [bx("tab", -.018, .018, .014, .024, .118, .134, RED, round=.4)]
    return ("Full-face motorcycle helmet: dark shell with chin bar, clear visor over the face opening, padded inside",
            [layer("Plastic", "plastic", [shell_], finish="painted", hollow=True), layer("Plastic_trim", "plastic", [frame, *trim, *pivots]), layer("Clear_glass_visor", "clear_glass", [visor]),
             layer("Cloth", "cloth", [liner, rim]), layer("Plastic_tab", "plastic", tab)], tags(.155, .172))


@piece("ski_goggles")
def ski_goggles():
    # real size 21 cm wide, 9.5 cm high, 22 cm deep with the strap round the head
    K, GL, ST, FOAM, W = "#565a63", "#c98a44", "#7b7f87", "#383a40", "#e6e8eb"
    def arc(ro, ri, c): return [cyl("o", [0, .05, 0], ro, .2, c, round=0), cyl("i", [0, .05, 0], ri, .3, c, mode="sub", round=0)]
    def face(c, w, h, r, nose, mode="intersect"):
        g = grp("outline", [rrect("rr", w, h, r, .048, -.01, .2, c), cyl("nose", [0, -.008+(.095-h)/2, .1], nose, .25, c, axis="z", mode="sub", round=0)], mode=mode)
        return g
    frame = grp("frame", arc(.112, .096, K)+[face(K, .194, .096, .046, .025), keep("front", -.2, .2, -.1, .2, .035, .2, K), face(K, .164, .068, .033, .035, "sub")])
    lens = grp("lens", arc(.107, .1035, GL)+[face(GL, .168, .072, .034, .033), keep("front", -.2, .2, -.1, .2, .035, .2, GL)])
    foam = grp("foam", arc(.097, .090, FOAM)+[face(FOAM, .188, .090, .043, .027), keep("front", -.2, .2, -.1, .2, .04, .2, FOAM), face(FOAM, .160, .064, .031, .037, "sub")])
    strap = grp("strap", [cyl("o", [0, .052, 0], .107, .032, ST, round=.1), cyl("i", [0, .052, 0], .100, .2, ST, mode="sub", round=0), keep("back", -.2, .2, 0, .2, -.2, .052, ST)])
    stripe = grp("stripe", [cyl("o", [0, .052, 0], .1085, .006, W, round=0), cyl("i", [0, .052, 0], .105, .2, W, mode="sub", round=0), keep("back", -.2, .2, 0, .2, -.2, .030, W)])
    clips = [box("clip", [.098, .052, .045], [.016, .046, .022], K, rotate=[0, 65, 0], round=.4, mirror="x"), box("adjust", [-.076, .052, -.074], [.028, .040, .012], K, rotate=[0, 46, 0], round=.3)]
    return ("Ski goggles: dark frame with foam, curved amber lens, wide strap round the back",
            [layer("Plastic", "plastic", [frame, *clips]), layer("Clear_glass_lens", "clear_glass", [lens]), layer("Foam", "foam", [foam]), layer("Cloth_strap", "cloth", [strap]), layer("Cloth_stripe", "cloth", [stripe])], tags(.05, .178))


@piece("astronaut_helmet")
def astronaut_helmet():
    # real size 36 cm wide, 34 cm high; round bubble on a neck collar, gold visor
    W, W2, M, GL, K = "#ecece8", "#d2d4d5", "#a9aeb4", "#c79a3c", "#45474d"
    Y = .178
    def sph(d, c, **k): return ball(f"s{d}", [0, Y, 0], d, c, **k)
    def oval(w, h, c, mode="intersect"): return S("cylinder", "oval", [0, .188, .16], [w, .30, h], c, rotate=[90, 0, 0], mode=mode)
    def neck(c): return cyl("neck", [0, 0, 0], .092, .19, c, mode="sub", round=0)
    shell_ = grp("shell", [sph(.330, W), sph(.302, W, mode="sub"), oval(.262, .224, W, "sub"), neck(W), keep("floor", -.3, .3, .052, .5, -.3, .3, W)])
    rim = grp("rim", [sph(.342, W2), sph(.296, W2, mode="sub"), oval(.284, .248, W2), oval(.252, .214, W2, "sub")])
    lip = grp("lip", [sph(.336, M), sph(.298, M, mode="sub"), oval(.262, .224, M), oval(.244, .206, M, "sub")])
    visor = grp("visor", [sph(.316, GL), sph(.308, GL, mode="sub"), oval(.248, .210, GL)])
    collar = grp("collar", [lathe("rings", [0, 0, 0], [[.128, 0], [.140, .006], [.140, .020], [.127, .025], [.127, .031], [.142, .037], [.142, .054], [.126, .062], [.104, .068]], M),
                            cyl("bore", [0, 0, 0], .093, .3, M, mode="sub", round=0)])
    band = grp("band", [cyl("o", [0, .046, 0], .1445, .012, W2, round=.2), cyl("i", [0, .046, 0], .12, .1, W2, mode="sub", round=0)])
    ears = [cyl("housing", [.163, .165, -.012], .044, .030, W2, axis="x", round=.3, mirror="x"), cyl("cap", [.180, .165, -.012], .028, .014, M, axis="x", round=.3, mirror="x")]
    bits = [bx("latch", -.045, .045, .010, .040, .132, .152, W2, round=.3), bx("slot", -.028, .028, .020, .030, .148, .156, K, round=.3),
            cyl("knob", [.078, .028, .118], .012, .022, K, axis="z", round=.3, mirror="x")]
    return ("Space helmet: white round shell, gold visor in a metal rim, ringed neck collar and side housings",
            [layer("Plastic", "plastic", [shell_, rim, band, *ears, bits[0]], finish="painted", hollow=True), layer("Aluminium", "aluminium", [lip, collar]),
             layer("Clear_glass_visor", "clear_glass", [visor]), layer("Plastic_dark", "plastic", bits[1:])], tags(.17, .184))


@piece("viking_helmet")
def viking_helmet():
    # real size 39 cm across the horns, 25 cm high; iron bowl 23 cm
    I, I2, H, H2 = "#a6aab0", "#80848b", "#d8c294", "#7a664a"
    y0 = .042
    prof = [[.112, 0], [.111, .035], [.100, .080], [.074, .120], [.040, .143], [.006, .152]]
    def dome(o, c, n): return lathe(n, [0, y0, 0], [[r+o, h+(o if h > .1 else 0)] for r, h in prof], c)
    def cavity(c): return lathe("in", [0, y0, 0], [[.105, -.01], [.104, .035], [.093, .078], [.068, .114], [.035, .136], [.004, .143]], c, mode="sub")
    bowl = grp("bowl", [dome(0, I, "out"), cavity(I)])
    crest = grp("crest", [dome(.004, I2, "out"), keep("strip", -.014, .014, 0, .3, -.2, .2, I2), cavity(I2)])
    brow = grp("brow", [lathe("o", [0, y0, 0], [[.1165, 0], [.1155, .032]], I2), lathe("i", [0, y0, 0], [[.105, -.01], [.104, .045]], I2, mode="sub")])
    nasal = poly("nasal", [(-.008, 0), (.008, 0), (.016, y0+.012), (-.016, y0+.012)], .108, .119, I2)
    spike = lathe("spike", [0, y0+.146, 0], [[.018, 0], [.016, .010], [.008, .020], [.002, .058]], I2)
    horns, tips, sockets_ = [], [], []
    for s in (-1, 1):
        horns.append(spl(f"horn{s}", [[s*.092, .100, 0, .034], [s*.163, .105, 0, .032], [s*.206, .158, 0, .024], [s*.208, .198, 0, .0170]], H))
        tips.append(spl(f"tip{s}", [[s*.207, .182, 0, .0212], [s*.208, .230, 0, .0135], [s*.186, .290, 0, .0036]], H2))
        sockets_ += [rod(f"cup{s}", [s*.096, .100, 0], [s*.134, .102, 0], .035, I2, round_=.15), rod(f"cuprim{s}", [s*.128, .1017, 0], [s*.140, .1024, 0], .037, I, round_=.25)]
    rivets = [ball(f"rivet{a}", around(a, .1158, y0+.016), .012, "#bfc3c9") for a in range(0, 360, 30) if a not in (90, 270)]
    rivets += [ball(f"crest_rivet{i}{s}", [0, y0+h, s*(r+.004)], .012, "#bfc3c9") for i, (r, h) in enumerate(((.109, .050), (.096, .087), (.078, .115))) for s in (-1, 1)]
    rivets.append(ball("nose_rivet", [0, y0-.012, .118], .010, "#bfc3c9"))
    return ("Viking helmet: iron bowl with riveted bands, nose guard, top spike and two curved horns",
            [layer("Iron", "iron", [bowl], hollow=True), layer("Iron_bands", "iron", [crest, brow, nasal, spike, *sockets_], hollow=True), layer("Steel_rivets", "steel", rivets), layer("Horn", "horn", horns, rough=.5), layer("Horn_tips", "horn", tips, rough=.45)], tags(.07, .208))


@piece("gas_mask")
def gas_mask():
    # real size 22 cm wide with the filter, 25 cm high, 25 cm deep with the straps
    K, K2, OL, OL2, M, GL, ST = "#686d60", "#4c5047", "#7d8a52", "#667242", "#9da2a8", "#bcd3d8", "#54574d"
    def form(o, c, n, **k):
        return grp(n, [ell("head", [0, .130, -.012], [.168+o, .226+o, .166+o], c), ell("snout", [0, .078, .044], [.098+o, .100+o, .096+o], c, blend=.03)], **k)
    holes = [cyl(f"eyehole{s}", [s*.043, .155, .08], .027, .12, K, axis="z", mode="sub", round=0) for s in (-1, 1)]
    face = grp("face", [form(0, K, "out"), form(-.012, K, "in", mode="sub"), keep("front", -.2, .2, 0, .4, -.022, .2, K), *holes])
    seal = grp("seal", [form(.005, K2, "out"), form(-.016, K2, "in", mode="sub"), keep("edge", -.2, .2, 0, .4, -.028, -.010, K2)])
    eyes, lenses = [], []
    for s in (-1, 1):
        eyes.append(grp(f"eye{s}", [torus("ring", [0, 0, 0], .0315, .0072, M, axis="z"), grp("tube", [cyl("o", [0, 0, -.010], .033, .024, M, axis="z", round=0), cyl("i", [0, 0, -.01], .027, .1, M, axis="z", mode="sub", round=0)])],
                        at=P(s*.043, .155, .070), rotate=[-6, s*20, 0]))
        lenses.append(cyl("lens", [s*.043, .155, .068], .0295, .004, GL, axis="z", round=0))
    voice = [cyl("voice", [0, .082, .096], .031, .024, K2, axis="z", round=.25), torus("voice_rim", [0, .082, .108], .027, .0045, K2, axis="z")]
    grille = [bx(f"bar{i}", -w, w, y-.0025, y+.0025, .104, .112, M, round=.3) for i, (y, w) in enumerate(((.068, .016), (.077, .022), (.087, .022), (.096, .016)))]
    valve = [cyl("valve", [0, .040, .072], .024, .030, K2, axis="z", round=.25), torus("valve_rim", [0, .040, .087], .018, .0045, M, axis="z")]
    valve.append(rod("valve_neck", [0, .052, .060], [0, .040, .074], .018, K2))
    filt = grp("filter", [cyl("can", [0, 0, 0], .042, .050, OL, axis="z", round=.15), torus("rib_a", [0, 0, -.010], .042, .0042, OL2, axis="z"), torus("rib_b", [0, 0, .008], .042, .0042, OL2, axis="z"),
                          torus("face_rim", [0, 0, .025], .032, .0045, OL2, axis="z"), cyl("hub", [0, 0, .027], .012, .008, OL2, axis="z", round=.3)], at=[.092, .068, .070], rotate=[0, 38, 0])
    neck = [rod("neck", [.028, .078, .060], [.082, .070, .060], .023, K2, round_=.15)]
    straps, buckles = [], []
    for s in (-1, 1):
        straps += [bent(f"top{s}", [(s*.046, .228, -.004), (s*.042, .238, -.075), (s*.012, .190, -.128)], .0075, ST, f=.05),
                   bent(f"temple{s}", [(s*.078, .165, -.012), (s*.082, .165, -.085), (s*.012, .165, -.132)], .0075, ST, f=.05),
                   bent(f"cheek{s}", [(s*.066, .072, -.014), (s*.072, .100, -.085), (s*.012, .145, -.130)], .0075, ST, f=.05)]
        buckles += [box(f"buckle_top{s}", P(s*.046, .232, -.016), [.026, .014, .028], M, rotate=[-12, 0, 0], round=.3), box(f"buckle_side{s}", P(s*.082, .165, -.018), [.012, .028, .024], M, round=.3)]
    pad = [box("back_pad", [0, .168, -.131], [.060, .078, .014], ST, round=.5)]
    return ("Gas mask: rubber face piece with two round glazed eyepieces, speaker grille, valve, side filter canister and head straps",
            [layer("Rubber", "rubber", [face], rough=.6, hollow=True), layer("Rubber_trim", "rubber", [seal, *voice, valve[0], valve[2], *neck]), layer("Aluminium", "aluminium", eyes+grille+[valve[1]]+buckles),
             layer("Clear_glass_lens", "clear_glass", lenses), layer("Steel", "steel", [filt], finish="painted"), layer("Rubber_straps", "rubber", straps+pad)], tags(.13, .158))


run(__file__)
