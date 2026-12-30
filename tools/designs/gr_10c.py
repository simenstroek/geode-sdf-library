"""Clothes, sheet 10 rows 5-6: wetsuit to knee socks. Decimetres (bow tie: centimetres)."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from gr_10b import *
OUT.clear()

W_ = "#f8f4ea"


def body_top(C, S, rows, **k):
    """A Top whose trunk has its own rows (y, half width, half depth, z): the hem can stand at any height."""
    T = Top(C, S=S, **k)
    T.torso[:3] = ovals("body", rows, C, .45)
    T.base = [*T.torso, *T.sleeves]; T.F = Cloth(T.base)
    return T


def cut_at(c, y, above=False):
    return cutbox("edge_top" if above else "edge_low", c, None if above else y, y if above else None, blend=.03)


def along_sleeve(T, q, c, w=.1, us=(.02, .3, .55, .78, .97), lift=-.02):
    """A stripe down the outside of a sleeve."""
    t, sg = T.TU[q], 1 if q == "L" else -1
    a = max(range(0, 360, 15), key=lambda a: sg*t.on(.5, a)[0][0])
    return spl("stripe"+q, [(*[float(v) for v in t.on(u, a, lift)[0]], w) for u in us], c, .02)


def side_line(L_, sg, c, w, y0=9.3, y1=.3):
    return L_.F.line(f"stripe{sg}", L_.side(sg), [(-.05, y0), (0, 7), (0, 4), (0, y1)], w, c, .01, .01, 2)


def ribbed(n, on, y0, y1, c, rise, num, step=.22):
    return over_(n, on, [box("b", [0, (y0+y1)/2, 0], [9, y1-y0, 9], c)], rise, c, .02,
                 [grp("ribs", [box("rib", [0, (y0+y1)/2, 0], [.07, y1-y0+.2, 9], shade(c, .75), repeat=lin(num, 1, 1, step, 0, 0))], mode="sub", blend=.03)])


THIN = [(8.2, .86, -.03, .92), (6.8, .93, .0, .76), (4.9, .96, .06, .50), (3.9, .99, -.02, .55), (2.6, 1.04, -.04, .46), (.8, 1.14, .02, .32), (-.4, 1.17, .03, .32)]


@piece("wetsuit")
def wetsuit():
    # full wetsuit 1.5 m, one skin: navy with turquoise shoulders, sleeves and shins, orange piping, zip down the back
    C, A, O = "#263553", "#17a2a8", "#f5872c"
    T = body_top(C, 14.4, [(8.6, 1.86, 1.08, -.05), (10.6, 1.50, .82, 0), (12.7, 1.82, .84, .02), (13.65, 1.68, .70, -.04)], cw=1.82, d=.80, r=(.48, .30), end=8.4, out=2.9, wall_=.11)
    L_ = Legs(C, [q for q in THIN if q[0] != 6.8], hip=.93)
    base = [*T.torso, *T.sleeves, *L_.hip, *L_.legs, *L_.seat]
    F = Cloth(base)
    yoke = over_("yoke", T.base, [poly("v", [(0, 12.3), (5, 14.0), (5, 17), (-5, 17), (-5, 14.0)], -4, 4, A)], .03, A, .02)
    shins = over_("shins", L_.legs, [box("h", [0, .9, 0], [9, 2.6, 9], A)], .035, A, .02)
    pads = [ball(f"pad{sg}", [sg*1.0, 3.75, .40], [.78, 1.35, .42], "#55657f", blend=0) for sg in (1, -1)]
    pipe = [F.line(f"pipe{sg}", Cloth.fr, [(sg*.55, 14.1), (sg*1.35, 13.0), (sg*1.12, 11.0), (sg*1.05, 9.6), (sg*1.35, 8.0)], .08, O, .02, .01, 2) for sg in (1, -1)]
    seam = [F.line("zip", Cloth.bk, [(0, 14.3), (0, 12.5), (0, 10.5), (0, 9.3)], .09, O, .03, .01, 2)]
    pull = box("pull", [0, 13.2, float(F.at(Cloth.bk, [(0, 13.2)])[0][0, 2])-.12], [.16, .7, .12], O, round=.4)
    rim, neck = T.neck(.60, 14.05, 14.3)
    collar = spl("collar", [(x, y+.14, z, .20) for x, y, z in [*rim, rim[0]]], A, .02)
    CI = shade(C, .75)
    body = grp("body", [grp("cloth", base, blend=.12), yoke, shins, *pads, *pipe, *seam, wall(base, .11, CI), *T.ends(CI), neck(CI), cut_at(C, .0)], blend=.02)
    return "Full wetsuit 1.5 m: navy neoprene with turquoise yoke and shins, orange piping, knee pads, high collar and a zip down the back", cloth("Rubber", "rubber", [body, collar, pull]), WARM


@piece("rash_guard")
def rash_guard():
    # long sleeved swim top 70 cm: close fit, turquoise body, navy raglan sleeves, coral flat seams, mock collar
    C, N, O = "#19b3b8", "#24406b", "#ff7a5c"
    T = Top(C, S=6.6, hw=1.62, ww=1.45, cw=1.80, d=.72, r=(.47, .29), end=.7, out=2.85, wall_=.1)
    regs = [poly("r", [(.42, 7.8), (1.55, 4.7), (6, 4.7), (6, 7.8)], -4, 4, N), poly("l", [(-6, 4.7), (-1.55, 4.7), (-.42, 7.8), (-6, 7.8)], -4, 4, N),
            box("armr", [3.9, 2.3, 0], [4.2, 4.9, 9], N), box("arml", [-3.9, 2.3, 0], [4.2, 4.9, 9], N)]
    rag = over_("raglan", T.base, regs, .03, N, .02)
    seams = [T.F.line(f"rag{sg}{n}", v, [(sg*.55, 6.68), (sg*.95, 5.85), (sg*1.52, 4.6)], .075, O, .045, .01, 2) for sg in (1, -1) for v, n in ((T.fr, "f"), (T.bk, "b"))]
    seams += [T.F.line(f"side{sg}{n}", v, [(sg*1.2, 4.2), (sg*.98, 2.4), (sg*1.15, .2)], .065, O, .02, .01, 2) for sg in (1, -1) for v, n in ((T.fr, "f"), (T.bk, "b"))]
    rim, neck = T.neck(.66, 6.35, 6.6)
    col = [spl("mock", [(x, y+.1, z, .19) for x, y, z in [*rim, rim[0]]], N, .03)]
    body = T.done([rag, *seams, T.band("hem", 0, .3, N, .035)], [], col, neck)
    return "Rash guard 70 cm: close fitting swim top, turquoise with navy raglan sleeves, coral flat seams and a low mock collar", cloth("Synthetic", "synthetic", [*body, grp("cuffs", [*T.cuffs(O, .25, .03), *T.ends(shade(N, .7))])]), WARM


@piece("underwear")
def underwear():
    # briefs 27 cm high, 35 cm wide: broad navy waistband, high bound leg openings, Y front seams
    C, N, I = "#9fd0f0", "#2c4b7c", "#7fa9c8"
    hip = ovals("hip", [(.56, .85, .55, .04), (1.0, 1.42, .82, -.02), (2.0, 1.76, .92, -.04), (2.9, 1.68, .86, 0)], C, .4)
    holes = lambda c, g, **k: [cyz(f"leg{sg}", sg*2.05, -.05, 2*(1.45+g), 2*(1.75+g), c, **k) for sg in (1, -1)]
    bind = grp("bind", [grp("where", holes(N, .17)), {**grp("skin", bigger(hip, .04, N)), "mode": "intersect", "blend": .02}])
    band = over_("waistband", hip, [box("b", [0, 2.45, 0], [9, .65, 9], N)], .07, N, .03)
    F = Cloth(hip)
    fly_ = [F.line(n, Cloth.fr, p, .06, "#5d8fb8", .012, .01, 2) for n, p in (("yl", [(-.62, 2.1), (-.32, 1.2), (0, .72)]), ("yr", [(.62, 2.1), (.32, 1.2), (0, .72)]), ("ys", [(0, .72), (0, .4), (0, .15)]))]
    br = grp("briefs", [grp("cloth", hip, blend=.03), bind, band, *fly_, wall(hip, .11, I), box("top", [0, 12.75, 0], [20, 20, 20], I, mode="sub", blend=.03),
                        *holes(I, 0, mode="sub", blend=.04)], blend=.02)
    return "Briefs 27 cm: sky blue with a broad navy waistband, bound high leg openings and Y-front seams", cloth("Cotton", "cotton", [br]), WARM


@piece("boxer_shorts")
def boxer_shorts():
    # boxers 44 cm: loose legs, cream with red stripes, gathered red waistband, buttoned fly
    C, R_ = "#f6ecd8", "#d5453f"
    hip, legs, F, done = shorty(C)
    stripes = [F.line(f"s{n}{x}", v, [(x, y) for y in (3.75, 2.6, 1.5, .15)], .085, R_, -.02, .01, 2) for v, n, xs in ((Cloth.fr, "f", (-1.65, -1.0, -.5, .5, 1.0, 1.65)), (Cloth.bk, "b", (-1.65, -1.0, -.4, .4, 1.0, 1.65)), (Cloth.rt, "r", (-.55, .35)), (Cloth.lt, "l", (-.55, .35))) for x in xs]
    band = ribbed("waistband", hip, 3.82, 4.45, R_, .09, 15)
    plk = over_("placket", hip, [box("p", [0, 2.95, 2], [.5, 1.75, 4], C)], .07, C, .02)
    bt = [ball(f"b{i}", [0, y, float(Cloth(bigger(hip, .07)).at(Cloth.fr, [(0, y)])[0][0, 2])+.04], [.24, .24, .14], R_) for i, y in enumerate((3.4, 2.65))]
    return "Boxer shorts 44 cm: loose wide legs, cream with bold red stripes, gathered red waistband and a buttoned fly", cloth("Cotton", "cotton", [done([*stripes, band, plk]), *bt]), WARM


@piece("bra")
def bra():
    # bra 36 cm wide, hangs as worn: two moulded cups, underwire, band closing at the back, straps over the shoulders
    C, D, I = "#e86f91", "#b84a6b", "#c95c7c"
    cups = []
    for sg in (1, -1):
        x = sg*.84
        pts = [(.05, 0), (1.9, 0), (1.9, 1.0), (1.28, 1.74), (.05, .9)]
        cups.append(grp(f"cup{sg}", [ball("o", [x, .86, .48], [1.66, 1.52, 1.4], C), ball("i", [x, .88, .42], [1.46, 1.32, 1.18], I, mode="sub"), box("behind", [x, 1, -1.52], [3, 4, 4], I, mode="sub"),
                                     {**poly("edge", pts if sg > 0 else [(-a, b) for a, b in reversed(pts)], -2, 2, C), "mode": "intersect", "blend": .05}]))
    wire = [spl(f"wire{sg}", [(sg*a, b, .52, .095) for a, b in ((.1, .86), (.3, .34), (.84, .11), (1.4, .32), (1.66, .84))], D, .02) for sg in (1, -1)]
    band = grp("band", [S("cylinder", "o", [0, .42, -.3], [3.8, .46, 1.66], C), S("cylinder", "i", [0, .42, -.3], [3.56, 2, 1.42], C, mode="sub"),
                        box("open", [0, .42, 1.3], [1.2, 2, 2.2], C, mode="sub")])
    bridge = spl("bridge", [(-.3, .34, .5, .11), (0, .62, .5, .09), (.3, .34, .5, .11)], C, .02)
    straps = [spl(f"strap{sg}", [(sg*1.27, 1.36, .50, .085), (sg*1.2, 1.9, .48, .085), (sg*1.16, 2.55, .22, .085), (sg*1.06, 2.95, -.3, .085), (sg*.98, 2.3, -.82, .085), (sg*.9, .45, -1.06, .085)], D, .03) for sg in (1, -1)]
    rings = [box(f"slide{sg}", [sg*1.19, 2.42, .29], [.3, .2, .22], "#f5d98a", round=.4) for sg in (1, -1)]
    hook = box("hooks", [0, .42, -1.12], [.5, .42, .2], D, round=.35)
    return "Bra 36 cm: two moulded rose cups with underwire, centre bridge, band closed at the back with hooks, two adjustable straps", cloth("Synthetic", "synthetic", [*cups, *wire, band, bridge, *straps, hook], [metal("Gold_sliders", "gold", rings)]), WARM


@piece("undershirt")
def undershirt():
    # ribbed undershirt 76 cm: pure white, long and straight, deep round neck, narrow straps, vertical ribs
    C = "#fdfdfb"; T = Top(C, S=7.4, slv=None, hw=1.55, ww=1.48, cw=1.66, d=.72)
    holes = [S("cylinder", f"armhole{sg}", [sg*2.45, 6.3, 0], [2*1.42, 8, 2*2.0], C, axis="z", mode="sub", blend=.03) for sg in (1, -1)]
    rim, neck = T.neck(.72, 5.7, 6.6)
    edge_c = "#cfd6dd"
    wide = [S("cylinder", f"a{sg}", [sg*2.45, 6.3, 0], [2*1.56, 8, 2*2.14], edge_c, axis="z") for sg in (1, -1)]
    nk = neck(edge_c, .14)
    bind = lambda n, where: grp(n, [grp("where", where), {**grp("skin", bigger(T.torso, .04, edge_c)), "mode": "intersect", "blend": .02}])
    ribs = [T.F.line(f"rib{i}{n}", v, [(x, .25), (x, 2.4), (x, 4.2)], .075, "#dfe4ea", .012, .02, 2, mode="sub") for i, x in enumerate((-1.04, -.62, -.21, .21, .62, 1.04)) for v, n in ((T.fr, "f"), (T.bk, "b"))]
    body = T.done([bind("bind_arms", wide), bind("bind_neck", [{**x, "mode": "add"} for x in nk["children"]]), *ribs, T.hline("hem_f", 0, .25, 4, "#dfe4ea"), T.hline("hem_b", 0, .25, 4, "#dfe4ea", True)], [], neck=neck, hem=holes)
    return "Undershirt 76 cm: white ribbed cotton, long straight body, narrow straps, deep round neck with bound edges", cloth("Cotton", "cotton", body), WARM


@piece("slip_dress")
def slip_dress():
    # satin slip dress 90 cm: thin straps, V top edge, narrow skirt flaring a little to the knee, lace edges
    C, L_ = "#b9a0e0", "#efe6fb"
    sk = ovals("skirt", [(5.6, 1.18, .68, 0), (3.8, 1.60, .90, -.05), (2.0, 1.74, .96, -.02), (-.5, 2.15, 1.12, 0)], C, .45)
    T = Dress(C, 8.9, 5.7, sk, cw=1.52, ww=1.14)
    vee = {**poly("v", [(-.05, 6.6), (.05, 6.6), (.75, 7.5), (-.75, 7.5)], 0, 4, C), "mode": "sub", "blend": .03}
    lace = [T.band("hem_lace", 0, .45, L_, .04, on=sk), *[T.F.line(f"trim{sg}", T.fr, [(sg*.03, 6.55), (sg*.62, 7.25), (sg*1.1, 7.3)], .1, L_, .01, .01, 2) for sg in (1, -1)],
            T.F.line("trim_b", T.bk, [(-1.1, 7.3), (0, 7.3), (1.1, 7.3)], .1, L_, .01, .01, 2)]
    folds_ = [T.F.line(f"fold{i}", v, p, .17, C, -.1, .12, 2, fade=True) for i, (v, p) in enumerate(((T.fr, [(-.5, 4.6), (-.85, 2.6), (-1.1, .6)]), (T.fr, [(.6, 4.3), (.75, 2.5), (.65, .7)]), (T.bk, [(0, 4.5), (.2, 2.5), (.15, .7)])))]
    body = T.done([*lace, *folds_], [], vee=[vee], hem=[cut_at(C, 7.35, True)])
    F = Cloth(T.torso); straps = []
    for sg in (1, -1):
        zf = float(F.at(Cloth.fr, [(sg*.78, 7.2)])[0][0, 2]); zb = float(F.at(Cloth.bk, [(sg*.78, 7.2)])[0][0, 2])
        straps.append(spl(f"strap{sg}", [(sg*.78, 7.2, zf-.04, .075), (sg*.84, 8.4, .48, .075), (sg*.85, 9.15, -.05, .075), (sg*.82, 8.3, zb-.08, .075), (sg*.78, 7.2, zb+.04, .075)], C, .03))
    return "Lilac satin slip dress 90 cm: thin straps, V neckline with lace edge, narrow skirt flaring slightly, lace hem", cloth("Silk", "silk", [*body, *straps]), WARM


@piece("long_underwear")
def long_underwear():
    # thermal set: red long sleeved top beside long johns 1 m, cream ribbed cuffs, waistband and buttons
    C, K = "#cf3f3a", "#f4ead6"
    L_ = Legs(C, THIN, hip=.93)
    ribs = [ribbed("waist", L_.hip, 9.2, 9.9, K, .07, 17), ribbed("ankles", L_.legs, 0, .7, K, .05, 17)]
    pants = L_.done([*ribs, L_.line("fly", [(0, 9.1), (0, 8.2), (0, 7.5)])])
    T = Top(C, S=6.4, hw=1.66, ww=1.56, cw=1.78, d=.76, r=(.48, .32), end=.8, out=2.75, wall_=.1)
    rim, neck = T.neck(.70, 5.95)
    col = [spl("roll", [(*p, .13) for p in [*rim, rim[0]]], K, .02)]
    body = T.done([*T.seams(), T.vline("plk", .2, 4.0, 5.9), T.hline("hemline", 0, .28, 4)], [], col, neck)
    bt = [T.button(f"b{i}", 0, y, K, .12, .05) for i, y in enumerate((5.45, 4.9, 4.35))]
    top = grp("top", [*body, *bt, grp("cuffs", [*T.cuffs(K, .4, .045), *T.ends(shade(C, .65))])], at=[-1.45, 3.9, .15])
    return "Long underwear set: red long sleeved thermal top with three buttons, and long johns 1 m with cream ribbed waist and ankle cuffs", cloth("Cotton", "cotton", [grp("pants", [pants], at=[1.75, 0, -.35]), top]), WARM


@piece("pajama_pants")
def pajama_pants():
    # flannel pyjama trousers 1 m: wide straight legs, green tartan, drawstring bow
    C, D, K = "#3f9a63", "#235c43", "#f4ead6"
    L_ = Legs(C, [(8.2, .98, -.03, 1.02), (6.6, 1.12, .02, .95), (4.6, 1.22, .06, .86), (2.6, 1.30, .05, .84), (.8, 1.36, .06, .83), (-.6, 1.38, .06, .83)])
    dark = over_("check", L_.base, [box("h", [0, 4.9, 0], [9, .46, 9], D, repeat=lin(1, 7, 1, 0, 1.35, 0)), box("v", [0, 4.9, 0], [.42, 10, 9], D, repeat=lin(5, 1, 1, 1.02, 0, 0))], .022, D, .006)
    pale = over_("thread", L_.base, [box("h", [0, 5.57, 0], [9, .09, 9], K, repeat=lin(1, 7, 1, 0, 1.35, 0)), box("v", [.51, 4.9, 0], [.09, 10, 9], K, repeat=lin(5, 1, 1, 1.02, 0, 0))], .034, K, .006)
    band = ribbed("waist", L_.hip, 9.2, 9.9, D, .08, 17)
    body = L_.done([dark, pale, band])
    return "Pyjama trousers 1 m: wide straight legs in green tartan flannel, gathered waist with a tied cream drawstring", cloth("Cotton", "cotton", [body, *bow(Cloth(bigger(L_.hip, .1)), 9.45, K)]), WARM


def star(n, T, v, x, y, r, c):
    o, e = T.F.frame(v, (x, y), .015)
    return grp(n, [grp(f"ray{i}", [rod("a", [0, 0, 0], [0, r*.5, 0], r*.24, c, round_=1), rod("b", [0, r*.4, 0], [0, r*1.05, 0], r*.09, c, round_=1)], blend=r*.2, rotate=[0, 0, 72*i]) for i in range(5)]+[ball("m", [0, 0, 0], [r, r, r*.35], c)], at=o, rotate=e)


@piece("christmas_sweater")
def christmas_sweater():
    # knitted jumper 72 cm: red, a broad cream band with green trees front and back, a green stripe, white stars, ribbed edges
    C, K, G = "#c8323a", "#f4ead6", "#1f7a4a"
    T = Top(C, S=6.6, hw=1.88, ww=1.82, cw=1.98, d=.84, r=(.60, .38), end=.9, wall_=.13)
    band = over_("snow", T.base, [box("b", [0, 3.15, 0], [12, 2.0, 9], K)], .035, K, .02)
    trees = []
    for x in (-1.05, 0, 1.05):
        trees += [poly(f"t{x}", [(x-.44, 2.55), (x+.44, 2.55), (x, 3.45)], -4, 4, G), poly(f"u{x}", [(x-.33, 3.15), (x+.33, 3.15), (x, 3.98)], -4, 4, G), box(f"k{x}", [x, 2.4, 0], [.2, .34, 8], G)]
    tr = over_("trees", T.torso[:3], trees, .08, G, .02)
    stars = [star(f"star{n}{i}", T, v, x, 5.35, .24, K) for v, n in ((T.fr, "f"),) for i, x in enumerate((-1.0, 1.0))]
    green = over_("stripes_hem", T.torso[:3], [box(f"s{i}", [0, y, 0], [12, h, 9], G) for i, (y, h) in enumerate(((.3, .6), (1.65, .28)))], .06, G, .02)
    rim, neck = T.neck(.74, 6.15)
    col = [spl("roll", [(*p, .17) for p in [*rim, rim[0]]], G, .02)]
    body = T.done([band, green, tr, *stars], [], col, neck)
    return "Christmas sweater 72 cm: red knit with a cream band of green fir trees, a green stripe, white stars and ribbed green edges", cloth("Wool", "wool", [*body, grp("cuffs", [*T.cuffs(G, .55, .05), *T.ends(shade(C, .65))])]), WARM


@piece("football_jersey")
def football_jersey():
    # jersey 74 cm: royal blue, wide shoulders, short sleeves with two white bands, white V collar, a gold star
    C, K, G = "#2458c4", "#f8f6ee", "#ffc83a"
    T = Top(C, S=6.8, hw=1.95, ww=1.90, cw=2.15, d=.84, slv="short", end=4.1, r=(.66, .5), wall_=.11)
    rim, neck = T.neck(.70, 6.5)
    v_ = vee_cut(T, 5.35, .62)
    trim = [T.F.line(f"v{sg}", T.fr, [(sg*.02, 5.22), (sg*.37, 5.9), (sg*.74, 6.65)], .11, K, -.025, .01, 2) for sg in (1, -1)]
    back = spl("neck_back", [(*p, .13) for p in rim[len(rim)//2:]], K, .02)
    at = lambda a, q: (q*sn(a), 3.6+q*cs(a))
    emblem = T.patch("emblem", [poly(f"ray{i}", [at(72*i, .75), at(72*i-50, .28), at(72*i+50, .28)], .02, 4, G) for i in range(5)]+[box("mid", [0, 3.6, 2], [.36, .36, 4], G)], G, .04, edge=.008)
    body = T.done([*trim, emblem], [], neck=neck, vee=[v_])
    cf = grp("cuffs", [*T.cuffs(K, .42, .03), *T.cuffs(C, .25, .05), *T.ends(shade(C, .65))])
    return "Football jersey 74 cm: royal blue with white V collar, banded short sleeves and a gold star", cloth("Synthetic", "synthetic", [*body, back, cf]), WARM


def jacket_top(C, S, hem, d_hem, **k):
    return body_top(C, S, [(hem-.5, 2.02, d_hem, -.05), (10.5, 1.76, 1.02, 0), (S-1.7, 1.96, .90, .02), (S-.75, 1.82, .74, -.04)], cw=1.96, d=.82, end=8.9, out=3.0, wall_=.12, **k)


@piece("tracksuit")
def tracksuit():
    # tracksuit 1.45 m as worn: zipped jacket with a stand collar over slim trousers, white stripes down arms and legs
    C, K, D = "#8b3fc0", "#f8f6ee", "#5c2784"
    L_ = Legs(C, [(8.2, .98, -.03, .96), (6.6, 1.08, .02, .86), (4.6, 1.16, .08, .70), (2.6, 1.24, .05, .62), (1.3, 1.28, .06, .52), (.5, 1.28, .06, .42), (-.5, 1.28, .06, .42)])
    pants = L_.done([*[S("cylinder", f"ankle{sg}", [sg*1.28, .35, .06], [.96, .7, .96], D) for sg in (1, -1)], *[side_line(L_, sg, K, .14, 8.6, .8) for sg in (1, -1)]])
    T = jacket_top(C, 14.2, 8.6, 1.30, r=(.60, .36))
    rim, neck = T.neck(.66, 13.7, 14.1)
    col = [spl("stand", [(x, y+.22, z, .24) for x, y, z in [*rim, rim[0]]], D, .03)]
    z = [T.F.line("zip", T.fr, [(0, 8.7), (0, 10.5), (0, 12.3), (0, 13.7)], .085, K, .025, .01, 2)]
    arms = [along_sleeve(T, q, K, .13) for q in "LR"]
    body = T.done([*z, over_("hem", T.torso[:3], [box("h", [0, 8.95, 0], [9, .7, 9], D)], .07, D, .02), *T.seams()], [], col, neck, hem=[cut_at(C, 8.6)])
    cf = grp("cuffs", [*T.cuffs(D, .45, .045), *T.ends(shade(C, .65))])
    return "Tracksuit 1.45 m: purple zip jacket with stand collar and ribbed hem over slim trousers, white stripes down sleeves and legs", cloth("Synthetic", "synthetic", [pants, *body, *arms, cf]), WARM


@piece("suit")
def suit():
    # business suit 1.45 m as worn: navy jacket with notched lapels and two buttons, white shirt, red tie, creased trousers
    C, L2, D, BT, R_ = "#31497a", "#46619a", "#1f2f52", "#1a2238", "#c8323a"
    L_ = Legs(C, [(8.2, .92, -.03, .96), (6.6, 1.00, .02, .82), (4.6, 1.08, .06, .64), (2.6, 1.14, .05, .58), (.8, 1.22, .06, .52), (-.6, 1.24, .06, .52)], hip=.93)
    crease = [L_.F.line(f"crease{n}{sg}", v, [(sg*x, y) for x, y in ((.98, 7.4), (1.08, 4.6), (1.16, 2.6), (1.23, .2))], .07, L2, .0, .01, 2) for sg in (1, -1) for v, n in ((Cloth.fr, "f"),)]
    pants = L_.done(crease)
    S_ = 14.2
    T = jacket_top(C, S_, 7.8, 1.34, r=(.58, .36))
    y0 = 11.0
    lap = lapels(T, L2, y0, w=1.2, rise=.09, top_w=1.05)
    front = [T.vline("front", -.12, 0, y0, D, w=.05), T.vline("vent", .02, 7.8, 9.6, D, True, w=.07)]
    front += [T.F.line(f"flap{sg}", T.fr, [(sg*.65, 9.35), (sg*1.15, 9.37), (sg*1.65, 9.4)], .14, L2, -.02, .01, 2) for sg in (1, -1)]
    front.append(T.F.line("welt", T.fr, [(.75, 12.55), (1.4, 12.68)], .09, D, .11, .01, 2))
    body = T.done([*front, *T.seams(D)], [], lap, T.neck(.62, 13.65)[1], vee=[vee_cut(T, y0, .68, D)], hem=[cut_at(C, 7.8), {**poly("open", [(-.6, 7.6), (.45, 7.6), (-.08, 10.0)], 0, 4, D), "mode": "sub", "blend": .03}], inside=D)
    bt = [T.button(f"b{i}", .02, y, BT, .15, .06) for i, y in enumerate((10.75, 9.9))]
    for q, t in T.TU.items():
        for i, u in enumerate((.91, .945)):
            p, n = t.on(u, 75 if q == "L" else -75, .0); bt.append(ball(f"cb{q}{i}", [float(v) for v in p], [.16, .16, .16], BT))
    shirt = grp("shirt", [grp("where", [box("w", [0, 12.4, 2.02], [1.7, 3.4, 4], W_)]), {**grp("skin", bigger(T.torso, -.04, W_)), "mode": "intersect", "blend": .02},
                          box("behind", [0, 12, -2.6], [6, 8, 6], W_, mode="sub"), T.neck(.55, 13.95)[1](W_)])
    F = Cloth(bigger(T.torso, -.04))
    z = lambda x, y: float(F.at(Cloth.fr, [(x, y)])[0][0, 2])
    collar = [grp(f"collar{sg}", [spl("point", [(sg*.62, 14.2, z(.55, 13.9)-.12, .12), (sg*.4, 13.9, z(.4, 13.8)+.06, .16), (sg*.3, 13.4, z(.3, 13.4)+.1, .07)], W_, .02)]) for sg in (1, -1)]
    tie = [F.line("blade", Cloth.fr, [(0, 13.4), (0, 12.6), (0, 11.75), (0, 11.15)], .2, R_, -.04, .02, 3), ball("knot", [0, 13.55, z(0, 13.5)+.05], [.5, .42, .3], R_, blend=0)]
    return "Business suit 1.45 m: navy jacket with notched lapels, two buttons, flap pockets and breast welt, white shirt, red tie, creased trousers", [
        layer("Wool", "wool", U("Suit", [pants, *body]), hollow=True), layer("Cotton", "cotton", U("Shirt", [shirt, *collar]), hollow=True),
        layer("Silk_tie", "silk", U("Tie", tie)), metal("Plastic_buttons", "plastic", bt)], WARM


@piece("bow_tie")
def bow_tie():
    # bow tie 12.4 cm wide, 6.4 cm high: two folded wings, wrapped knot, neck band with a clasp behind
    C, D = "#cf2f3c", "#9c1f2c"
    wings = []
    for sg in (1, -1):
        pts = [(.6, 2.0), (6.1, .05), (6.1, 6.35), (.6, 4.4)]
        w = poly("sheet", pts if sg > 0 else [(-x, y) for x, y in reversed(pts)], -.2, 1.5, C, soft=.55)
        folds_ = [spl(f"fold{i}", [(sg*.9, 3.2+d*.45, 1.62, .34), (sg*3.0, 3.2+d*1.0, 1.66, .34), (sg*5.0, 3.2+d*1.35, 1.75, .12)], D, .5, mode="sub") for i, d in enumerate((1, -1))]
        wings.append(grp(f"wing{sg}", [*w["children"], ball("dome", [0, 3.2, .65], [13.4, 10.5, 3.0], C, mode="intersect", blend=.5), *folds_]))
    knot = grp("knot", [box("wrap", [0, 3.2, .75], [2.3, 3.0, 2.3], C, round=.55), *[spl(f"crease{i}", [(x, 4.9, 1.95, .16), (x*.7, 3.2, 2.0, .16), (x, 1.5, 1.95, .16)], D, .2, mode="sub") for i, x in enumerate((-.45, .45))]])
    band = grp("band", [S("cylinder", "o", [0, 3.2, -2.7], [11.2, 1.9, 7.0], D), S("cylinder", "i", [0, 3.2, -2.7], [10.3, 4, 6.1], D, mode="sub")])
    clasp = grp("clasp", [box("frame", [0, 3.2, -6.15], [1.6, 2.5, .7], "#cdd2d8", round=.3), box("hole", [0, 3.2, -6.15], [.7, 1.5, 2], "#cdd2d8", mode="sub")])
    s = lambda n, k: [grp(n, k, size=.01)]
    return "Red bow tie 12 cm: two folded wings, a wrapped centre knot and a neck band with a clasp behind", [layer("Silk", "silk", s("Bow", [*wings, knot, band])), layer("Steel", "steel", s("Clasp", [clasp]))], {"mount": "surface", "setting": ["home", "shop"]}


def one_sock(rows, C, K, stripes, ribs_top):
    """One sock standing on its sole: rows (y, z offset, radius) down the leg; the foot is that of redo43's sock."""
    ax, t, top = -.60, .075, rows[0][0]-.28
    leg = [spl(f"leg{i}", [(x, y, ax+dz, r) for y, dz, r in rows], C, .30 if i else 0) for i, x in enumerate((-.045, .045))]
    foot = [ball("heel", [0, .42, -.69], [.84, .84, .90], C, blend=.25), box("sole", [0, .33, .05], [.76, .64, 1.70], C, round=.85, blend=.20), spl("instep", [(0, 1.02, -.42, .36), (0, .74, -.02, .385), (0, .52, .42, .40), (0, .44, .88, .385)], C, .25),
            ball("ball", [.02, .37, .78], [.98, .72, 1.10], C, blend=.22), ball("toe", [.03, .36, 1.14], [.88, .68, .82], C, blend=.18)]
    base = [*leg, *foot]
    heel = over_("Heel", base, [grp("pocket", [S("cylinder", "c", [0, .20, -1.02], [1.62, 3, 1.42], K, axis="x"), box("behind", [0, 0, -1.32], [3, 3, 1.9], K, mode="intersect", blend=.10)])], .034, K, .012)
    toe = over_("Toe", foot, [box("t", [0, .4, 1.78], [3, 3, 1.70], K, rotate=[-6, 0, 0])], .034, K, .012)
    bands = [over_(f"stripes{i}", leg, [box(f"s{j}", [0, y, 0], [3, h, 3], c) for j, (y, h) in enumerate(ys)], .025, c, .012) for i, (c, ys) in enumerate(stripes)]
    cuff = grp("Cuff", [*bigger(leg, .06, ribs_top), box("strip", [0, top-.27, ax], [3, .62, 3], ribs_top, mode="intersect", blend=.05),
                        grp("ribs", [box("rib", [0, 0, 0], [.055, .56, .22], shade(ribs_top, .8), repeat=rad(22, rows[0][2]+.12))], at=[0, top-.27, ax], mode="sub", blend=.035)])
    inner = {**grp("hollow", [*bigger(base, -t, shade(C, .8))]), "mode": "sub"}
    return grp("Sock", [*base, *bands, heel, toe, cuff, inner, cutbox("top_cut", C, None, top, blend=.045), cutbox("floor", C, .03, blend=.14)])


@piece("wool_socks")
def wool_socks():
    # one thick wool sock 30 cm high: oatmeal with broad ribs, red heel, toe and two stripes
    C, K = "#ead9b4", "#c24a3a"
    s = one_sock([(3.3, 0, .52), (2.55, -.01, .51), (1.8, .01, .47), (1.15, .03, .44), (.62, .02, .44)], C, K, [(K, [(2.34, .22), (1.98, .11)])], "#dcc596")
    leg = Cloth(s["children"][:2])
    ribs = [leg.line(f"rib{i}", Cloth.az((0, -.6)), [(a, 1.75), (a, 1.3), (a, .95)], .055, "#cdb788", .01, .03, 2, mode="sub") for i, a in enumerate(range(0, 360, 45))]
    s["children"][-3:-3] = ribs
    return "Wool sock 30 cm: thick oatmeal knit with a ribbed cuff and leg, red heel, toe and stripes", cloth("Wool", "wool", [s]), {"mount": "surface", "setting": ["home"]}


@piece("knee_socks")
def knee_socks():
    # one knee high sock 52 cm: navy, slim with a calf, two white bands and a yellow one at the top
    C, K, Y = "#2f4f8f", "#f6f2e8", "#f3bd3c"
    s = one_sock([(5.6, 0, .50), (4.7, -.04, .47), (3.9, -.11, .52), (2.9, -.03, .40), (1.8, .02, .31), (1.15, .03, .31), (.62, .02, .39)], C, K, [(K, [(4.6, .2), (3.98, .2)]), (Y, [(4.29, .2)])], C)
    return "Knee high sock 52 cm: navy with calf shape, ribbed top, two white and one yellow band, white heel and toe", cloth("Cotton", "cotton", [s]), {"mount": "surface", "setting": ["home"]}


run(__file__)
