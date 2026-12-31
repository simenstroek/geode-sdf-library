"""Grow sheet 29, rows 1-2: ships and boats. Real size, metres, keel on y = 0, bow to +z, starboard is -x. python tools/designs/gr_29a.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

WHITE, RED, NAVY, BLACK, GREY, DGREY, LGREY = "#eeece6", "#8e3b35", "#2b3c55", "#26282d", "#8b9298", "#5c636a", "#b9bfc2"
GLASS, WOOD, DWOOD, PWOOD, SAIL, ROPE, ORANGE = "#2e4250", "#8a5c36", "#5f3f27", "#b58a58", "#e9ddc0", "#5d5041", "#d9702c"


# ------------------------------------------------------------------ hull
def half(n, p, nr, S_, soft=0, mode="intersect"):
    """Half space behind the plane through p with outward normal nr."""
    l = math.hypot(*nr); nx, ny, nz = (q/l for q in nr)
    return box(n, P(p[0]-nx*S_/2, p[1]-ny*S_/2, p[2]-nz*S_/2), P(S_, S_, S_), "#888888", rotate=[0, round(math.degrees(-math.asin(nz)), 3), round(math.degrees(math.atan2(ny, nx)), 3)], mode=mode, blend=soft)
def plane3(n, a, b, c, inside, S_, g=0, soft=0):
    u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
    nr = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
    l = math.hypot(*nr); nr = [q/l for q in nr]
    if sum(nr[i]*(inside[i]-a[i]) for i in range(3)) > 0: nr = [-q for q in nr]
    return half(n, [a[i]+nr[i]*g for i in range(3)], nr, S_, soft)


class Hull:
    """A ship's hull as planes. L length, B beam, D deck height at midships. bow: length of the pointed part, rake: how far the stem leans
    out at the deck, full: width half way along the bow. stern: transom (width tw), round or point; run: length of the narrowing aft, srake:
    overhang of the stern, lift: how high the bottom rises aft. flare: how much narrower the keel is, bil: bilge chamfer. sf, sa: sheer fore and aft."""
    def __init__(s, L, B, D, bow=.3, rake=.06, full=.78, stern="transom", tw=.75, run=.2, srake=.02, lift=.5, flare=.1, bil=.3, sf=0, sa=0, soft=None):
        s.L, s.B, s.D, s.bow, s.rake, s.full, s.stern, s.tw, s.run = L, B, D, bow*L, rake*L, full, stern, tw, run*L
        s.srake, s.lift, s.flare, s.bil, s.sf, s.sa = srake*L, lift*D, flare, bil*D, sf, sa
        s.soft = B*.05 if soft is None else soft

    def width(s, z):
        """Half beam at the deck."""
        h, L = s.B/2, s.L
        zs, zm, za = L/2-s.bow, L/2-s.bow/2, -L/2+s.run
        if z > zm: return h*s.full*max(L/2-z, 0)/(L/2-zm)
        if z > zs: return h*(1-(1-s.full)*(z-zs)/(zm-zs))
        if z < za:
            end = s.tw if s.stern == "transom" else (.55 if s.stern == "round" else .05)
            return h*(end+(1-end)*(z+L/2)/s.run)
        return h

    def planes(s, g):
        L, D, h, S_, soft = s.L, s.D, s.B/2, s.L*4, s.soft
        k = 1-s.flare; ins = (0, D*.6, 0); out = []
        def add(a, b, c, n): out.append(plane3(n, a, b, c, ins, S_, g, soft))
        zs, zm = L/2-s.bow, L/2-s.bow/2
        za = -L/2+s.run
        for i, m in enumerate((1, -1)):
            add((m*h, D, 0), (m*h, D, L*.1), (m*h*k, 0, 0), f"side{i}")
            add((m*(h*k-s.bil*.9), 0, 0), (m*(h*k-s.bil*.9), 0, L*.1), (m*(h*k+(h-h*k)*s.bil/D), s.bil, 0), f"bilge{i}")
            add((m*h, D, zs), (m*h*s.full, D, zm), (m*h*s.full*k*.85, 0, zm-s.rake*.7), f"bow_a{i}")
            add((m*h*s.full, D, zm), (0, D, L/2), (0, 0, L/2-s.rake), f"bow_b{i}")
            if s.stern == "transom":
                add((m*h, D, za), (m*h*s.tw, D, -L/2), (m*h*s.tw*k*.9, 0, -L/2+s.srake), f"aft{i}")
            else:
                e = .55 if s.stern == "round" else .05
                mid = -L/2+s.run/2; wm = (e+1)/2+.12
                add((m*h, D, za), (m*h*wm, D, mid), (m*h*wm*k*.8, 0, mid+s.srake*.6), f"aft_a{i}")
                add((m*h*wm, D, mid), (m*h*e*.6, D, -L/2), (m*h*e*.3, 0, -L/2+s.srake), f"aft_b{i}")
        add((0, D, -L/2), (h, D, -L/2), (0, 0, -L/2+s.srake), "stern")
        if s.lift: add((0, 0, -L/2+s.run*1.2), (h, 0, -L/2+s.run*1.2), (0, s.lift, -L/2+s.srake), "counter")
        return out

    def solid(s, n, c, y0=0, y1=None, g=0, cut_sheer=True, **k):
        """The hull between heights y0 and y1 (None: up to the sheer line), its skin moved out by g."""
        L, D = s.L, s.D; top = D+max(s.sf, s.sa) if y1 is None else y1
        kids = [bx("stock", -s.B*.6, s.B*.6, y0, top, -L*.56, L*.56, c)] + s.planes(g)
        if y1 is None and cut_sheer:
            for i, (sh, m) in enumerate(((s.sf, 1), (s.sa, -1))):
                if not sh:
                    if s.sf or s.sa: kids.append(bx(f"flat{i}", -s.B*.75, s.B*.75, D, D+max(s.sf, s.sa)+1, min(0, m*L*.6), max(0, m*L*.6), c, mode="sub"))
                    continue
                # all above the curve y = D + sh (z/h)^2: the half planes over its tangents, inside one small box
                h = L/2; cut = [bx("stock", -s.B*.75, s.B*.75, D, D+sh*1.6+1, min(0, m*L*.6), max(0, m*L*.6), c)]
                for j in range(4):
                    z = m*h*j/3.3; slope = 2*sh*z/h**2
                    cut.append(half(f"t{j}", (0, D+sh*(z/h)**2, z), (0, -1, slope), L*4, 0))
                kids.append(grp(f"sheer{i}", cut, mode="sub"))
        elif y1 is None: pass
        for q in kids[1:]:
            if "children" not in q: q["color"] = c
        return grp(n, kids, **k)

    def top(s, z): return s.D + (s.sf if z > 0 else s.sa)*(2*z/s.L)**2


# ------------------------------------------------------------------ parts
def rows(n, c, x, y, z, count, step, size):
    """A row of equal boxes along z (windows), on both sides."""
    return grp(n, [grp(f"s{i}", [box("w", [0, 0, 0], P(*size), c)], at=[m*x, y, z], repeat=lin(1, 1, count, 0, 0, step)) for i, m in enumerate((1, -1))])
def across(n, c, y, z, count, step, size, x=0):
    """A row of equal boxes along x (windows of a front)."""
    return grp(n, [box("w", [0, 0, 0], P(*size), c)], at=[x, y, z], repeat=lin(count, 1, 1, step, 0, 0))
def tri(n, pts, hw, c, x=0, **k):
    """Plate in the side view: corners (z, y), thickness 2 hw."""
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1]))
    g = poly("p", pts if a > 0 else pts[::-1], -hw, hw, c); g["rotate"] = [0, -90, 0]
    return grp(n, [g], at=[x, 0, 0], **k)
def squaresail(n, z, y0, y1, w0, w1, sag, t, c, x=0):
    """Square sail bellied towards the bow: foot width w0 at y0, head width w1 at y1."""
    w = max(w0, w1); R = (w*w/4+sag*sag)/(2*sag); h = (y1-y0)
    outline = poly("cut", [(-w0/2, y0), (w0/2, y0), (w1/2, y1), (-w1/2, y1)], z-R*.2-sag, z+sag*2+t, c); outline["mode"] = "intersect"
    return grp(n, [cyl("out", [0, (y0+y1)/2, z+sag-R], R, h*1.02, c), cyl("in", [0, (y0+y1)/2, z+sag-R], R-t, h*1.2, c, mode="sub"), outline], at=[x, 0, 0])
def foresail(n, pts, sag, t, c):
    """Fore and aft sail, corners (z, y), bellied to port."""
    zs = [p[0] for p in pts]; w = max(zs)-min(zs); R = (w*w/4+sag*sag)/(2*sag); zc = (max(zs)+min(zs))/2; ys = [p[1] for p in pts]
    cut = tri("cut", pts, sag*2+t, c, mode="intersect")
    return grp(n, [cyl("out", [sag-R, (min(ys)+max(ys))/2, zc], R, max(ys)-min(ys), c), cyl("in", [sag-R, (min(ys)+max(ys))/2, zc], R-t, (max(ys)-min(ys))*1.1, c, mode="sub"), cut])
def rail(n, pts, h, r, c, step):
    """Railing over a run of deck points [(x, y, z)]: posts and a top bar."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m = max(1, round(math.dist(a, b)/step))
        out.append(rod(f"top{i}", (a[0], a[1]+h, a[2]), (b[0], b[1]+h, b[2]), r, c, round_=1))
        for j in range(m+1 if i == len(pts)-2 else m):
            q = [a[t]+(b[t]-a[t])*j/m for t in range(3)]
            out.append(rod(f"post{i}_{j}", (q[0], q[1]-.05, q[2]), (q[0], q[1]+h, q[2]), r*.85, c))
    return grp(n, out)
def deckrail(n, hu, z0, z1, h, r, c, step, inset=.1, m=5):
    """Railing along the edge of the deck, both sides."""
    return grp(n, [rail(f"s{k}", [(sx*max(hu.width(z0+(z1-z0)*i/m)-inset, 0), hu.top(z0+(z1-z0)*i/m), z0+(z1-z0)*i/m) for i in range(m+1)], h, r, c, step) for k, sx in enumerate((1, -1))])
def screw(i, x, y, z, R):
    name = f"Bronze_prop_{i}"; C = "#a9834a"
    blades = [ball("blade", [0, R*.52, 0], [R*.5, R*.95, R*.2], C, rotate=[0, 30, 0])]
    sh = [cyl("hub", [x, y, z], R*.22, R*.5, C, axis="z"), grp("fan", [grp(f"b{j}", [ball("blade", [0, R*.52, 0], [R*.55, R*.96, R*.2], C, rotate=[0, 30, 0])], rotate=[0, 0, j*90]) for j in range(4)], at=[x, y, z]),
          rod("shaft", (x, y, z), (x, y+R*.25, z+R*1.8), R*.14, C)]
    return layer(name, "bronze", sh), (f"prop_{i}", part([name], "spin", [x, y, z], [0, 0, 1]))
def anchors(hu, y, z, s, c=BLACK):
    x = hu.width(z)*(1-hu.flare*(1-y/hu.D))
    return grp("anchors", [ball("a", [sx*x, y, z], [s*.5, s*1.3, s], c) for sx in (1, -1)])
def boat(about, layers, setting=("harbour",), parts=None, mount="water"):
    t = {"mount": mount, "setting": list(setting)}
    if parts: t["parts"] = parts
    return about, layers, t
def steel(shapes, n="Steel", hollow=True, rough=.42): return layer(n, "steel", shapes, rough=rough, metal=.2, finish="painted", hollow=hollow)
def glass(shapes): return layer("Glass", "clear_glass", shapes, rough=.15, metal=.1)


# ------------------------------------------------------------------ 1 fishing boat
@piece("fishing_boat")
def fishing_boat():
    # 16 m long, 5 m beam: painted wooden trawler, wheelhouse amidships forward, open working deck aft
    CREAM, BROWN, TRIM, MET = "#e6dcc4", "#7a4330", "#9a6b3f", "#d9d6cc"
    H = Hull(16, 5.0, 2.3, bow=.38, rake=.07, full=.8, stern="round", run=.22, srake=.035, lift=.45, flare=.22, bil=.3, sf=1.0, sa=.45, soft=.25)
    deck = 1.85
    bottom = H.solid("bottom", BROWN, 0, 1.15)
    topsides = grp("topsides", [H.solid("skin", CREAM, 1.15, None), H.solid("well", TRIM, deck, 6, g=-.16, mode="sub")])
    bands = grp("bands", [grp(f"band{i}", [H.solid("o", c, y, y+t, g=.07), H.solid("i", c, y-.1, y+t+.1, g=-.08, mode="sub")]) for i, (y, t, c) in enumerate(((1.12, .12, TRIM), (1.72, .2, "#f4f0e6")))])
    planks = H.solid("deck", PWOOD, deck-.2, deck, g=-.12)
    keel = tri("keel", [(-7.0, .25), (6.6, 0), (7.3, .4), (-7.0, .7)], .09, BROWN)
    wz = 2.2
    house = grp("house", [bx("low", -1.45, 1.45, deck, deck+1.15, .4, 3.9, CREAM, round=.12), bx("wheel", -1.2, 1.2, deck+1.1, deck+2.45, 1.1, 3.6, WHITE, round=.12),
                          bx("roof", -1.4, 1.4, deck+2.42, deck+2.6, .9, 3.9, TRIM, round=.07), bx("door", .7, 1.47, deck+.05, deck+1.0, .6, 1.3, DWOOD, round=.03)])
    panes = [across("front", GLASS, deck+1.9, 3.6, 3, .72, [.56, .6, .08]), rows("side", GLASS, 1.2, deck+1.9, 2.35, 3, .72, [.08, .6, .52]), rows("port", GLASS, 1.45, deck+.62, 2.7, 3, .6, [.08, .32, .32])]
    mast = grp("mast", [rod("main", (0, deck, -.3), (0, 10.2, -.3), .13, MET), rod("yard", (-1.0, 8.4, -.3), (1.0, 8.4, -.3), .07, MET), rod("yard2", (-.7, 9.4, -.3), (.7, 9.4, -.3), .06, MET),
                        rod("aerial", (-.8, 8.4, -.3), (-.8, 10.0, -.3), .07, MET), rod("boom", (0, deck+1.3, -.5), (0, 8.0, -5.6), .11, MET), rod("lift", (0, 9.6, -.3), (0, 8.0, -5.6), .075, MET),
                        rod("fore", (0, 10.0, -.3), (0, H.top(7.7), 7.6), .075, ROPE), rod("back", (0, 8.0, -5.6), (0, H.top(-7.6)-.1, -7.4), .075, ROPE),
                        rod("stay", (0, 9.4, -.3), (H.width(-1.5)-.1, H.top(-1.5), -1.5), .075, ROPE, mirror="x"),
                        rod("radar", (0, deck+2.5, 2.4), (0, deck+3.0, 2.4), .09, MET), box("scanner", [0, deck+3.05, 2.4], [1.3, .16, .24], MET, round=.07), ball("dome", [.7, deck+2.72, 1.4], .4, WHITE)])
    gear = grp("gear", [bx("winch_base", -.8, .8, deck, deck+.35, -2.0, -1.2, DGREY, round=.05), cyl("drum", [0, deck+.55, -1.6], .34, 1.3, DGREY, axis="x"),
                        bx("hatch", -.9, .9, deck, deck+.3, -4.4, -2.9, TRIM, round=.05), bx("tank", -.5, .9, deck+.25, deck+1.0, -4.1, -3.1, "#56707c", round=.14),
                        cyl("bollard", [.5, deck+.2, 5.6], .1, .5, DGREY, mirror="x")])
    rails = deckrail("rail", H, -7.9, -2.0, .5, .06, DWOOD, 1.2)
    tyres = grp("tyres", [torus(f"t{i}{k}", [sx*(H.width(z)*(1-.22*(1-y/2.3))+.13), y, z], .3, .12, "#2b2b2f", axis="x") for i, (z, y) in enumerate(((-4.6, 1.55), (-1.6, 1.5), (1.4, 1.55), (4.2, 1.8))) for k, sx in enumerate((1, -1))])
    lay = [layer("Wood", "lumber", [bottom, topsides, bands, planks, keel, house, rails], finish="painted"), steel([mast, gear], hollow=False), glass(panes), layer("Rubber", "rubber", [tyres])]
    return boat("Fishing trawler 16 m: cream wooden hull with brown bottom, wheelhouse, mast and boom, working deck, tyre fenders", lay)


# ------------------------------------------------------------------ 2 catamaran
@piece("catamaran")
def catamaran():
    # 12 m long, 6.6 m wide, mast to 17 m: two slim hulls, bridge deck with saloon, mainsail and jib
    W, BLUE, NET, MET = "#f2f1ed", "#35557a", "#a9a89f", "#c9ced3"
    H = Hull(12, 1.6, 1.55, bow=.45, rake=-.02, full=.75, stern="transom", tw=.8, run=.2, srake=.09, lift=.35, flare=.3, bil=.3, sf=.25, soft=.14)
    hulls = [grp(f"hull{i}", [H.solid("bottom", BLUE, 0, .5), H.solid("top", W, .5, None)], at=[x, 0, 0]) for i, x in enumerate((2.45, -2.45))]
    bridge = bx("bridge", -2.6, 2.6, .95, 1.6, -4.6, 1.8, W, round=.18)
    saloon = grp("saloon", [bx("body", -2.3, 2.3, 1.55, 2.75, -3.2, 1.9, W, round=.3), half("screen", (0, 2.75, .7), (0, 1.2, 1.15), 40, .2)])
    roof = bx("roof", -1.9, 1.9, 2.7, 2.92, -3.9, .5, W, round=.1)
    win = [grp("band", [bx("b", -2.33, 2.33, 1.98, 2.48, -2.9, 1.95, GLASS, round=.12), half("screen", (0, 2.75, .74), (0, 1.2, 1.15), 40, .12),
                        bx("post", -.72, -.64, 1.9, 2.6, .5, 2.2, GLASS, mode="sub"), bx("post2", .64, .72, 1.9, 2.6, .5, 2.2, GLASS, mode="sub")]),
           rows("ports", GLASS, 3.14, 1.08, .2, 3, 1.25, [.1, .2, .8])]
    fwd = [rod("beam", (-2.5, 1.45, 4.9), (2.5, 1.45, 4.9), .13, MET), bx("net", -2.0, 2.0, 1.34, 1.42, 1.7, 4.9, NET), rod("spine", (0, 1.45, 1.7), (0, 1.45, 5.9), .09, MET),
           rail("pulpit", [(2.6, 1.6, 3.6), (2.45, 1.75, 5.4), (2.45, 1.78, 5.85)], .6, .055, MET, 1.0), rail("pulpit2", [(-2.6, 1.6, 3.6), (-2.45, 1.75, 5.4), (-2.45, 1.78, 5.85)], .6, .055, MET, 1.0),
           rail("push", [(2.9, 1.55, -5.6), (2.9, 1.55, -3.4)], .7, .055, MET, 1.1), rail("push2", [(-2.9, 1.55, -5.6), (-2.9, 1.55, -3.4)], .7, .055, MET, 1.1),
           bx("seat", -1.8, 1.8, 1.55, 2.0, -4.6, -3.9, "#8d949a", round=.1)]
    mast = [rod("mast", (0, 2.6, .2), (0, 17.0, -.1), .13, MET), rod("boom", (0, 3.9, .15), (0, 3.9, -4.8), .11, MET), rod("forestay", (0, 15.3, 0), (0, 1.5, 5.85), .075, ROPE),
            rod("shroud", (0, 14.0, 0), (2.9, 1.5, -.8), .075, ROPE, mirror="x"), rod("sheet", (0, 3.9, -4.6), (0, 2.85, -3.7), .045, ROPE)]
    sails = [foresail("main", [(.12, 4.0), (-4.7, 4.0), (-4.3, 6.6), (-.12, 16.7)], .45, .08, W), foresail("jib", [(5.75, 1.75), (.9, 2.95), (.1, 14.9)], .5, .08, W)]
    seams = [rod(f"batten{i}", (.25, y, -.1), (.3, y-.1, z), .05, "#c9c7bd") for i, (y, z) in enumerate(((7.0, -3.9), (10.0, -2.8)))]
    return boat("Sailing catamaran 12 m: two white hulls with blue bottoms, saloon on the bridge deck, trampoline, tall mast with mainsail and jib",
                [layer("Plastic", "plastic", hulls+[bridge, saloon, roof], hollow=True, rough=.25), layer("Aluminium", "aluminium", fwd+mast), layer("Cloth", "canvas", sails), glass(win)])


# ------------------------------------------------------------------ 3 ferry
@piece("ferry")
def ferry():
    # 90 m car ferry, 18 m beam: open bow with ramp door, car deck, two passenger decks, bridge on top
    BLUE, W, FL = "#25446b", "#eeece7", "#9fb4b6"
    H = Hull(90, 18, 7.0, bow=.24, rake=.05, full=.86, stern="transom", tw=.88, run=.18, srake=.03, lift=.45, flare=.14, bil=.22, soft=1.0)
    bottom = H.solid("bottom", RED, 0, 3.0)
    top = grp("top", [H.solid("skin", BLUE, 3.0, 5.0), H.solid("band", W, 5.0, 7.0, g=.02)])
    fender = grp("fender", [H.solid("o", DGREY, 4.7, 5.2, g=.35), H.solid("i", DGREY, 4.5, 5.4, g=-.3, mode="sub")])
    hold = bx("hold", -6.3, 6.3, 6.0, 12.0, 26, 60, DGREY, mode="sub")
    lower = grp("lower", [bx("block", -8.8, 8.8, 6.9, 12.0, -43, 39, W, round=.4), half("front", (0, 12, 34), (0, .75, 1), 400, .4), bx("cardeck", -6.3, 6.3, 6.0, 10.8, 20, 60, "#d7d9d6", mode="sub")])
    main = grp("maingrp", [H.solid("floor", DGREY, 6.6, 7.05, g=-.3)])
    mid = grp("mid", [bx("block", -8.2, 8.2, 11.9, 15.2, -36, 31, W, round=.4), half("front", (0, 15.2, 28), (0, .6, 1), 400, .4)])
    deck1 = [bx("deck12", -8.9, 8.9, 11.85, 12.25, -43.5, 33.5, FL, round=.15), bx("deck15", -8.4, 8.4, 15.1, 15.45, -37, 29, FL, round=.15)]
    bridge = [bx("wheel", -4.8, 4.8, 15.3, 18.6, 10, 22, W, round=.4), bx("roof", -6.2, 6.2, 18.5, 19.0, 9, 23.5, W, round=.2),
              bx("casing", 3.0, 6.0, 15.3, 19.5, -26, -18, W, round=.6), bx("casing2", -6.0, -3.0, 15.3, 19.5, -26, -18, W, round=.6),
              bx("cap", 2.9, 6.1, 19.4, 21.0, -26, -18, BLUE, round=.4), bx("cap2", -6.1, -2.9, 19.4, 21.0, -26, -18, BLUE, round=.4)]
    cargo = [bx(f"lorry{i}", x-1.25, x+1.25, 7.0, 9.7, z, z+9, c, round=.2) for i, (x, z, c) in enumerate(((-3.2, 27, "#3f6f9a"), (.2, 24, "#c08a3e"), (3.5, 28, "#8f9498")))]
    door = [grp("ramp", [bx("plate", -6.0, 6.0, -.35, .35, 0, 8.5, DGREY, round=.15), rows("rib", LGREY, 5.6, .45, 4.3, 4, 2.0, [.5, .4, .6])], at=[0, 6.6, 41.5], rotate=[-8, 0, 0])]
    posts = [bx("cheek", 6.2, 8.0, 6.9, 12.0, 38.0, 40.5, W, round=.4, mirror="x")]
    win = [rows("w1", GLASS, 8.8, 10.0, -6, 24, 2.9, [.15, 1.5, 1.9]), rows("w2", GLASS, 8.2, 13.6, -3.5, 22, 2.8, [.15, 1.4, 2.0]),
           across("front2", GLASS, 13.7, 29.2, 7, 2.1, [1.6, 1.1, .5]), across("bfront", GLASS, 17.2, 22, 5, 1.8, [1.55, 1.5, .2]), rows("bside", GLASS, 4.8, 17.2, 16, 6, 1.9, [.15, 1.5, 1.6]),
           across("aft", GLASS, 10, -43, 6, 2.6, [1.9, 1.5, .2])]
    mast = [rod("mast", (0, 18.8, 14), (0, 27, 13), .45, W), rod("yard", (-3, 23.5, 13.4), (3, 23.5, 13.4), .25, W), rod("yard2", (-2, 25.5, 13.2), (2, 25.5, 13.2), .2, W),
            box("radar", [0, 22, 14.6], [3.6, .5, .6], W, round=.2), ball("dome", [3.5, 19.8, 12], 1.8, W), ball("dome2", [-3.5, 19.8, 12], 1.8, W)]
    rails = [rail("r1", [(8.6, 12.2, -43), (8.6, 12.2, -37)], 1.1, .14, W, 2.5), rail("r2", [(-8.6, 12.2, -43), (-8.6, 12.2, -37)], 1.1, .14, W, 2.5),
             rail("r3", [(-8.6, 12.2, -43.2), (8.6, 12.2, -43.2)], 1.1, .14, W, 3), rail("r4", [(8.1, 15.4, -36), (8.1, 15.4, 27), (4.8, 15.4, 28)], 1.1, .14, W, 4),
             rail("r5", [(-8.1, 15.4, -36), (-8.1, 15.4, 27), (-4.8, 15.4, 28)], 1.1, .14, W, 4)]
    life = [ball("boat", [8.0, 16.6, -8], [2.6, 2.4, 7], ORANGE, mirror="x"), bx("davit", 7.4, 8.4, 15.3, 16.2, -10, -6, DGREY, mirror="x")]
    p1, j1 = screw(1, 4.0, 1.7, -41.0, 1.6); p2, j2 = screw(2, -4.0, 1.7, -41.0, 1.6)
    shell_ = [bottom, grp("upper", [top, hold]), fender, main, lower, mid, *deck1, *bridge, *posts, *door]
    return boat("Car ferry 90 m: blue and white hull, open bow with ramp and lorries on the car deck, two window decks, bridge and mast",
                [steel(shell_), steel(mast+rails+cargo+life, "Steel_fittings", hollow=True), glass(win), p1, p2], parts=dict([j1, j2]))


# ------------------------------------------------------------------ 4 cargo ship
@piece("cargo_ship")
def cargo_ship():
    # 200 m container ship, 32 m beam, bulbous bow, house aft
    HULLC, W, DECK = "#263d5c", "#eceae4", "#7d8387"
    H = Hull(196, 32, 16, bow=.22, rake=.03, full=.84, stern="transom", tw=.86, run=.2, srake=.03, lift=.5, flare=.08, bil=.15, soft=1.8)
    hull = [H.solid("bottom", RED, 0, 7.5), H.solid("top", HULLC, 7.5, 16), H.solid("deck", DECK, 15.6, 16.3, g=-.7),
            grp("focsle", [H.solid("f", HULLC, 16, 19), bx("keep", -20, 20, 10, 30, 76, 110, HULLC, mode="intersect"), H.solid("well", DECK, 17.6, 25, g=-1.0, mode="sub")]),
            ball("bulb", [0, 4.0, 93], [8, 8, 17], RED, blend=1.5)]
    cols = ("#b5523b", "#3f78a8", "#c98a35", "#4c8a6a", "#9aa0a4", "#8a3f50")
    stacks = []
    def bay(i, z, nx, ny, x0, c, y0=16.2):
        stacks.append(grp(f"c{i}", [box("box", [0, 0, 0], [3.9, 2.55, 11.8], c, round=.12)], at=[x0, y0+1.3+(ny-1)*1.35, z], repeat=lin(nx, ny, 1, 4.1, 2.7, 0)))
    k = 0
    for j, z in enumerate((62, 49.5, 37, 24.5, 12, -.5, -13, -25.5, -38)):
        high = (3, 4, 5, 5, 4, 5, 5, 4, 5)[j]
        width = 6 if j == 0 else 7
        # three blocks of columns per bay, each its own colours and height
        for t, (nx, x) in enumerate(((2, -10.25 if width == 7 else -8.2), (width-4, 0), (2, 10.25 if width == 7 else 8.2))):
            h = high-(1 if (j+t) % 3 == 0 else 0)
            for lvl in range(h):
                bay(k, z, nx, 1, x, cols[(k*5+lvl+j) % 6], 16.2+lvl*2.7); k += 1
    for j, z in enumerate((-78, -90)):
        for lvl in range(3 if j == 0 else 2):
            bay(k, z, 7 if j == 0 else 6, 1, 0, cols[(k+lvl*2) % 6], 16.2+lvl*2.7); k += 1
    house = [bx("base", -11, 11, 16, 24, -70, -53, W, round=.5), bx("tower", -9, 9, 23.5, 38, -68, -56, W, round=.5), bx("bridge", -16, 16, 37.5, 41.5, -66, -54.5, W, round=.4),
             bx("roof", -11, 11, 41.3, 42.2, -67, -54, W, round=.2), bx("funnel", -3.5, 3.5, 23, 40, -74.5, -68, HULLC, round=1.0), bx("band", -3.6, 3.6, 36, 37.8, -74.6, -67.9, RED, round=.4)]
    win = [across("bfront", GLASS, 39.8, -54.5, 12, 2.5, [2.0, 1.7, .4])] + [across(f"deck{i}", GLASS, y, -56, 6, 2.6, [1.2, 1.3, .4]) for i, y in enumerate((26, 29.5, 33))] + \
          [rows("side", GLASS, 9, 30, -62, 4, 2.8, [.4, 4.5, 1.2]), rows("bside", GLASS, 16, 39.8, -60.2, 3, 3.2, [.4, 1.7, 2.4])]
    masts = [rod("mast", (0, 42, -60), (0, 52, -60), .9, W), rod("yard", (-5, 48, -60), (5, 48, -60), .5, W), box("radar", [0, 45, -58.8], [6, .9, 1], W, round=.3),
             rod("foremast", (0, 18, 87), (0, 29, 87), .8, W), rod("foreyard", (-3, 26, 87), (3, 26, 87), .45, W), cyl("winch", [5, 18.3, 83], 1.3, 3.2, DGREY, axis="x", mirror="x"),
             anchors(H, 12.5, 88, 3.2)]
    p, j = screw(1, 0, 4.0, -95.0, 3.8)
    rudder = bx("rudder", -.7, .7, .2, 9, -99, -96.6, RED, round=.5)
    return boat("Container ship 200 m: blue hull with red bottom and bulbous bow, stacked coloured containers, white house and funnel aft",
                [steel(hull+house+[rudder]), steel(stacks, "Steel_containers"), steel(masts, "Steel_fittings", hollow=False), glass(win), p], parts=dict([j]))


# ------------------------------------------------------------------ 5 oil tanker
@piece("oil_tanker_ship")
def oil_tanker_ship():
    # 330 m tanker, 58 m beam: low flat deck with the pipe run, all the house aft
    HULLC, W, DECK, PIPE = "#2a2e38", "#eceae4", "#8d9194", "#b7bcbf"
    H = Hull(322, 58, 26, bow=.17, rake=.015, full=.92, stern="round", run=.17, srake=.035, lift=.5, flare=.03, bil=.14, soft=5)
    hull = [H.solid("bottom", RED, 0, 14), H.solid("top", HULLC, 14, 26), H.solid("deck", DECK, 25.5, 26.6, g=-1.0),
            grp("focsle", [H.solid("f", HULLC, 26, 30.5), bx("keep", -40, 40, 20, 50, 133, 180, HULLC, mode="intersect"), H.solid("well", DECK, 28.5, 40, g=-1.6, mode="sub")]),
            ball("bulb", [0, 7, 156], [14, 14, 24], RED, blend=3)]
    pipes = [rod(f"pipe{i}", (x, 29.0, -95), (x, 29.0, 122), 1.0, PIPE) for i, x in enumerate((-4.2, -1.4, 1.4, 4.2))]
    pipes += [grp("supports", [box("s", [0, 0, 0], [11.5, 2.8, 1.6], DGREY)], at=[0, 27.6, 14], repeat=lin(1, 1, 12, 0, 0, 19)),
              grp("domes", [cyl("d", [17, 0, 0], 3.0, 2.4, DECK, mirror="x"), cyl("v", [10, .8, 7], .9, 4.0, PIPE, mirror="x")], at=[0, 27.3, 9], repeat=lin(1, 1, 6, 0, 0, 37)),
              grp("manifold", [cyl("m", [0, 0, z], 1.1, 40, PIPE, axis="x") for z in (-4, 0, 4)], at=[0, 29.6, 5]),
              rod("crane", (13, 26, 16), (13, 40, 16), 1.3, W, mirror="x"), rod("jib", (13, 39, 16), (13, 37, -4), .9, W, mirror="x"),
              grp("seams", [box("t", [0, 0, 0], [50, .7, 1.2], DGREY)], at=[0, 26.6, 9], repeat=lin(1, 1, 7, 0, 0, 34))]
    house = [bx("base", -22, 22, 26, 36, -138, -106, W, round=.8), bx("tower", -15, 15, 35.5, 57, -134, -110, W, round=.8), bx("bridge", -28, 28, 56.5, 62.5, -131, -108.5, W, round=.6),
             bx("roof", -18, 18, 62, 63.5, -133, -108, W, round=.3), bx("casing", -8, 8, 26, 46, -148, -136, W, round=2), bx("funnel", -6, 6, 45, 66, -146, -137, HULLC, round=2.5),
             bx("band", -6.2, 6.2, 56, 60, -146.2, -136.8, "#d9a63a", round=1)]
    win = [across("bfront", GLASS, 59.8, -108.5, 16, 3.3, [2.6, 2.6, .7])] + [across(f"deck{i}", GLASS, y, -110, 9, 3.0, [1.4, 1.8, .7]) for i, y in enumerate((40, 45, 50))] + \
          [rows(f"side{i}", GLASS, 15, y, -122, 6, 3.6, [.7, 1.8, 1.4]) for i, y in enumerate((40, 45, 50))]
    fit = [rod("mast", (0, 63, -116), (0, 80, -116), 1.4, W), rod("yard", (-9, 73, -116), (9, 73, -116), .8, W), box("radar", [0, 68, -114], [10, 1.4, 1.6], W, round=.5),
           rod("foremast", (0, 29, 141), (0, 47, 141), 1.2, W), rod("foreyard", (-5, 42, 141), (5, 42, 141), .7, W), cyl("winch", [9, 29.7, 134], 2, 6, DGREY, axis="x", mirror="x"),
           ball("lifeboat", [25, 39.5, -130], [6, 6, 13], ORANGE, mirror="x"), bx("davit", 21, 26, 36, 38, -133, -127, DGREY, mirror="x"),
           anchors(H, 21, 141, 5.5), deckrail("rail", H, -150, 130, 1.6, .5, LGREY, 14, inset=1.0, m=8)]
    p, j = screw(1, 0, 7.5, -155.0, 6.5)
    rudder = bx("rudder", -1.2, 1.2, .5, 17, -162, -158.5, RED, round=1)
    return boat("Oil tanker 330 m: dark hull with red bottom, long flat deck with pipe run and manifold, white house and funnel aft",
                [steel(hull+house+[rudder]), steel(pipes+fit, "Steel_fittings"), glass(win), p], parts=dict([j]))


# ------------------------------------------------------------------ 6 aircraft carrier
def jet(i, x, y, z, turn, c="#a9b0b6"):
    g = [ball("body", [0, 2.2, 0], [2.4, 2.2, 17], c), ball("nose", [0, 2.6, 3.4], [1.3, 1.2, 3], GLASS),
         poly("wing", [(-6.5, -3.5), (6.5, -3.5), (1, 2.5), (-1, 2.5)], -2.25, -1.75, c, rotate=[90, 0, 0]),
         poly("tail", [(-3.5, -8.4), (3.5, -8.4), (.8, -5), (-.8, -5)], -2.4, -1.9, c, rotate=[90, 0, 0]),
         tri("fin", [(-7.8, 2.4), (-5.2, 2.4), (-7.2, 5.6), (-8.4, 5.6)], .25, c, x=1.0), tri("fin2", [(-7.8, 2.4), (-5.2, 2.4), (-7.2, 5.6), (-8.4, 5.6)], .25, c, x=-1.0),
         cyl("leg", [0, .7, 3], .35, 1.6, DGREY), cyl("legs", [1.6, .7, -2], .35, 1.6, DGREY, mirror="x")]
    return grp(f"jet{i}", g, at=[x, y, z], rotate=[0, turn, 0])
@piece("aircraft_carrier")
def aircraft_carrier():
    # 330 m long, flight deck 76 m wide at 26 m, angled deck to port (+x), island to starboard (-x)
    HG, DK, LINE, Y = "#7f878d", "#4a4f55", "#e6e4da", "#d9b84a"
    H = Hull(316, 40, 24, bow=.3, rake=.08, full=.7, stern="transom", tw=.85, run=.2, srake=.02, lift=.45, flare=.28, bil=.2, soft=3)
    hull = [H.solid("bottom", RED, 0, 10), H.solid("top", HG, 10, 24.2), ball("bulb", [0, 5, 133], [9, 10, 24], RED, blend=2.5)]
    def slab(n, pts, y0, y1, c, soft=0):
        # corners (x, z); a polygon turned flat
        q = [(x, z) for x, z in pts]; a = sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(q, q[1:]+q[:1]))
        g = poly("p", q if a > 0 else q[::-1], -y1, -y0, c, soft=soft); g["rotate"] = [90, 0, 0]
        return grp(n, [g])
    main = [(-31, -150), (-27, -166), (24, -166), (26, -150), (26, 100), (17, 166), (-17, 166), (-31, 70)]
    angled = [(20, -130), (45, -75), (45, 15), (22, 62)]
    deck = [slab("deck", main, 24, 27, DK), slab("angled", angled, 24, 27, DK), slab("edge", main, 24, 25.4, HG)]
    deck = [deck[0], deck[1]]
    sponson = [slab("under", [(-28, -140), (22, -140), (22, 80), (15, 120), (-15, 120), (-28, 60)], 18, 24.3, HG), slab("under2", [(16, -115), (40, -72), (40, 8), (16, 45)], 19, 24.3, HG)]
    def stripe(n, a, b, w, c, y=27.0):
        dx, dz = b[0]-a[0], b[1]-a[1]
        return box(n, [(a[0]+b[0])/2, y, (a[1]+b[1])/2], [w, .5, math.hypot(dx, dz)], c, rotate=[0, round(math.degrees(math.atan2(dx, dz)), 3), 0])
    lines = [stripe("angle_r", (2, -162), (27, 35), 1.3, LINE), stripe("angle_l", (25, -130), (43.5, 5), 1.3, LINE), stripe("angle_c", (13, -145), (34, 20), 1.1, Y),
             stripe("cat1", (-6, 40), (-5, 160), 1.3, LINE), stripe("cat2", (7, 45), (8, 160), 1.3, LINE), stripe("park", (-14, -160), (-14, 20), .9, Y)]
    isl = [bx("base", -31, -19, 26.8, 38, -48, -18, HG, round=.8), bx("mid", -30, -20, 37.5, 46, -44, -20, HG, round=.6), bx("bridge", -32.5, -18, 45.5, 50, -38, -17, HG, round=.6),
           bx("top", -29, -21, 49.5, 55, -40, -24, HG, round=.6), bx("funnel", -28.5, -21.5, 54, 61, -46, -36, DGREY, round=1.5),
           rod("mast", (-25, 54, -28), (-25, 78, -28), 1.2, HG), rod("yard", (-33, 66, -28), (-17, 66, -28), .7, HG), rod("yard2", (-30, 72, -28), (-20, 72, -28), .6, HG),
           box("radar", [-25, 60, -23], [8, 5, 1.2], DGREY, round=.3), ball("dome", [-25, 58, -40], [5, 5, 5], LINE), ball("dome2", [-25, 79, -28], 3.4, LINE),
           slab("ledge", [(-33, -40), (-17.5, -40), (-17.5, -15), (-33, -15)], 44.5, 45.6, DK)]
    win = [grp("sides", [grp(f"s{i}", [box("w", [0, 0, 0], [.6, 1.7, 2.2], GLASS)], at=[x, 47.9, -27.5], repeat=lin(1, 1, 7, 0, 0, 2.9)) for i, x in enumerate((-32.5, -18))]),
           across("f", GLASS, 47.9, -17, 5, 2.7, [2.1, 1.7, .6], x=-25.2), across("f2", GLASS, 42, -20, 4, 2.2, [1.4, 1.2, .5], x=-25)]
    holes = [grp("boats", [box("b", [0, 0, 0], [1.0, 4.5, 8], DGREY)], at=[x, 17.5, z], repeat=lin(1, 1, n, 0, 0, 14)) for x, z, n in ((19.2, -15, 8), (-19.2, -15, 8))]
    lift = [stripe(f"lift{i}", (x, z), (x, z+22), 12, "#5d636a", 26.9) for i, (x, z) in enumerate(((-22, 8), (-22, -88)))]
    jets = [jet(i, x, 26.6, z, t) for i, (x, z, t) in enumerate(((-18, 45, 55), (-20, 68, 60), (-21, -72, 75), (-20, -92, 70), (-19, -130, 40), (10, -150, 0), (36, -55, -45), (37, -30, -45), (-4, 125, 0)))]
    mounts = [cyl("gun", [x, 25, z], 3, 4, HG) for x, z in ((27, 90), (-29, 100), (31, -135), (-31, -153))]
    p1, j1 = screw(1, 7, 4.5, -146, 4.5); p2, j2 = screw(2, -7, 4.5, -146, 4.5)
    return boat("Aircraft carrier 330 m: grey hull with red bottom, flight deck with angled runway, island with masts to starboard, parked jets",
                [steel(hull+sponson+deck+isl+mounts), steel(lines+lift+holes, "Steel_markings", hollow=False), steel(jets, "Steel_aircraft"), glass(win), p1, p2], parts=dict([j1, j2]))


# ------------------------------------------------------------------ 7 battleship
def turret(n, z, y, s, facing, c, dc, guns=3, barbette=1.5):
    """Gun turret: barbette, faceted house, barrels towards facing (1 bow, -1 stern)."""
    g = [cyl("barbette", [0, -barbette/2, 0], 4.6*s, barbette+1.0, c),
         grp("house", [bx("b", -6*s, 6*s, 0, 4.4*s, -6.5*s, 6*s, c, round=.5*s), half("face", (0, 4.4*s, 2.5*s), (0, 1, .65), 200), half("l", (6*s, 0, 1*s), (1, .1, .35), 200), half("r", (-6*s, 0, 1*s), (-1, .1, .35), 200), half("back", (0, 4.4*s, -5.2*s), (0, .7, -1), 200)]),
         grp("barrels", [grp(f"g{i}", [rod("gun", (0, 2.0*s, 3*s), (0, 2.7*s, 18*s), .62*s, dc), cyl("sleeve", [0, 2.1*s, 6.2*s], 1.05*s, 2.4*s, c, axis="z")], at=[(i-(guns-1)/2)*3.2*s, 0, 0]) for i in range(guns)])]
    return grp(n, g, at=[0, y, z], rotate=[0, 0 if facing > 0 else 180, 0])
@piece("battleship")
def battleship():
    # 260 m long, 33 m beam: teak deck, three triple turrets, tall pagoda tower, two funnels
    HG, DG, DECK = "#868e95", "#50575e", "#b59a70"
    H = Hull(256, 33, 17, bow=.38, rake=.055, full=.68, stern="round", run=.26, srake=.035, lift=.45, flare=.1, bil=.2, sf=4.5, sa=.5, soft=2)
    hull = [H.solid("bottom", RED, 0, 8), H.solid("top", HG, 8, None), ball("bulb", [0, 4, 112], [6, 8, 18], RED, blend=2)]
    bul = grp("armour", [H.solid("o", HG, 9.5, 13, g=.6), H.solid("i", HG, 9, 14, g=-.5, mode="sub"), bx("keep", -20, 20, 0, 20, -70, 60, HG, mode="intersect")])
    def onsheer(n, y0, y1, g, c):
        dk = Hull(256, 33, y1, bow=.38, rake=.055, full=.68, stern="round", run=.26, srake=.035, lift=.45, flare=.1, bil=.2, sf=4.5, sa=.5, soft=2)
        return grp(n, [dk.solid("a", c, y0, None, g=g), Hull(256, 33, y0, bow=.38, rake=.055, full=.68, stern="round", run=.26, srake=.035, lift=.45, flare=.1, bil=.2, sf=4.5, sa=.5, soft=2).solid("b", c, 0, None, g=4, mode="sub")])
    teak = onsheer("teak", 16.6, 17.4, -.9, DECK)
    guns = [turret("t1", 72, 19.4, 1.4, 1, HG, DG, barbette=2.6), turret("t2", 47, 24.6, 1.4, 1, HG, DG, barbette=8), turret("t3", -63, 19.4, 1.4, -1, HG, DG, barbette=2.6)]
    sup = [bx("house", -11, 11, 17, 22, -44, 30, HG, round=1.2), bx("house2", -8, 8, 21.5, 26.5, -34, 24, HG, round=1.0),
           bx("p1", -6, 6, 26, 33, 6, 22, HG, round=1.2), cyl("p2", [0, 36, 13], 4.6, 8, HG), bx("p3", -7, 7, 39, 41.5, 8, 18, HG, round=.6), cyl("p4", [0, 44.5, 13], 3.6, 7, HG),
           bx("p5", -5.5, 5.5, 47, 50, 9, 17, HG, round=.6), cyl("p6", [0, 52.5, 13], 2.6, 6, HG), bx("range", -8, 8, 54.5, 57, 11.5, 14.5, DG, round=1), rod("mast", (0, 55, 13), (0, 68, 12), .9, DG),
           cyl("funnel1", [0, 33, -7], 4.2, 16, HG, rotate=[-8, 0, 0]), cyl("cap1", [0, 41, -8.1], 4.5, 2.2, DG, rotate=[-8, 0, 0]),
           cyl("funnel2", [0, 31, -24], 3.6, 13, HG, rotate=[-8, 0, 0]), cyl("cap2", [0, 37.6, -24.9], 3.9, 2.0, DG, rotate=[-8, 0, 0]),
           rod("mainmast", (0, 26, -37), (0, 62, -39), 1.0, DG), rod("yard", (-9, 52, -38.6), (9, 52, -38.6), .6, DG), rod("yard2", (-6, 46, 13), (6, 46, 13), .6, DG),
           rod("leg", (6, 26, -32), (0, 46, -38), .7, DG, mirror="x")]
    for q in sup:
        if q["name"] in ("p1", "p3", "p5", "range"): q["size"] = [q["size"][0]*1.3, q["size"][1], q["size"][2]*1.25]
        if q["name"] in ("p2", "p4", "p6", "funnel1", "funnel2", "cap1", "cap2"): q["size"] = [q["size"][0]*1.3, q["size"][1], q["size"][2]*1.3]
    second = [grp("sec", [cyl("base", [0, 0, 0], 2.3, 2.6, HG), rod("g", (0, .5, 0), (5.5, 1.0, 0), .4, DG)], at=[11.5, 22.6, z], mirror=None) for z in (-30, -17, -4, 9)]
    second += [grp("sec_s", [cyl("base", [0, 0, 0], 2.3, 2.6, HG), rod("g", (0, .5, 0), (-5.5, 1.0, 0), .4, DG)], at=[-11.5, 22.6, z]) for z in (-30, -17, -4, 9)]
    second += [ball("aa", [6.5, 27.4, z], [3, 2.4, 3], HG, mirror="x") for z in (-26, -14, 0)]
    fit = [rod("jack", (0, H.top(124)-1, 124), (0, H.top(124)+9, 124.5), .6, DG), rod("flagstaff", (0, 17, -122), (0, 26, -124), .6, DG),
           cyl("capstan", [3.5, H.top(100)+.3, 100], 1.4, 2, DG, mirror="x"), anchors(H, 17, 108, 3.2, DG),
           bx("cat", 4, 6, 17, 18.8, -112, -92, DG, mirror="x"), deckrail("rail", H, -124, 122, 1.3, .35, LGREY, 11, inset=.8, m=8)]
    win = [across("f", GLASS, 40.3, 18, 6, 2.2, [1.5, 1.0, .5]), across("f2", GLASS, 48.6, 17, 5, 2.0, [1.4, 1.0, .5])]
    props = [screw(i, x, 4, -112, 3.0) for i, x in ((1, 6), (2, -6))]
    return boat("Battleship 260 m: grey hull with red bottom, teak deck, two triple turrets forward and one aft, tall tower, two funnels",
                [steel(hull+[bul]+guns+sup+second), layer("Wood", "lumber", [teak], hollow=True), steel(fit, "Steel_fittings", hollow=False), glass(win)]+[p for p, _ in props], parts=dict(j for _, j in props))


# ------------------------------------------------------------------ 8 destroyer
@piece("destroyer")
def destroyer():
    # 155 m long, 20 m beam: flared clipper bow, one gun, slab-sided superstructure, tripod mast, two funnel blocks, flight deck aft
    HG, DG, DECK = "#929aa1", "#565e66", "#767e85"
    H = Hull(152, 19.5, 11, bow=.4, rake=.07, full=.7, stern="transom", tw=.85, run=.22, srake=.015, lift=.55, flare=.22, bil=.2, sf=3.0, soft=1.0)
    hull = [H.solid("bottom", RED, 0, 4.8), H.solid("top", HG, 4.8, None), ball("sonar", [0, 2.6, 63], [4.5, 5.2, 16], RED, blend=1.2)]
    deck = H.solid("deck", DECK, 10.7, 11.12, g=-.7)
    def block(n, x, y0, y1, z0, z1, c=HG, lean=.16):
        return grp(n, [bx("b", -x, x, y0, y1, z0, z1, c, round=.25), half("l", (x, y0, 0), (1, lean, 0), 600), half("r", (-x, y0, 0), (-1, lean, 0), 600),
                       half("f", (0, y0, z1), (0, lean*1.6, 1), 600), half("a", (0, y0, z0), (0, lean, -1), 600)])
    sup = [block("house", 9.0, 10.8, 16.2, -14, 30), block("bridge", 7.4, 16, 21.5, 10, 27), block("wheel", 5.6, 21.3, 24.5, 12, 24),
           block("funnel1", 4.0, 16, 25.5, -8, 2), block("cap1", 3.0, 25.2, 28, -7, 0, DG), block("house2", 8.0, 10.8, 15.0, -46, -22), block("funnel2", 3.6, 14.8, 24, -34, -26), block("cap2", 2.7, 23.7, 26.2, -33, -27.5, DG),
           block("hangar", 8.2, 10.8, 16.8, -46, -34)]
    mast = [rod("mast", (0, 23, 12), (0, 47, 9), .75, HG), rod("leg", (3.4, 22, 6), (.4, 38, 10), .5, HG, mirror="x"), rod("yard", (-8, 36, 10.2), (8, 36, 10.2), .42, HG), rod("yard2", (-5, 41, 9.8), (5, 41, 9.8), .36, HG),
            box("radar", [0, 31, 12.5], [6, 1.0, 1.4], DG, round=.3), box("plat", [0, 34, 10.6], [4.5, .6, 3.6], DG), ball("dome", [0, 45, 9.3], 2.0, "#d8dbd8"),
            box("array", [6.2, 18.8, 27.0], [2.6, 3.2, .9], DG, rotate=[0, 40, 0], mirror="x"),
            ball("director", [0, 26, 20], [3, 3.2, 3], "#d8dbd8"), rod("jack", (0, 13.5, 73), (0, 19.5, 73.5), .35, DG)]
    gun = grp("gun", [cyl("ring", [0, .2, 0], 2.8, 1.4, DG), grp("house", [bx("b", -2.5, 2.5, .5, 3.6, -2.8, 3, HG, round=.5), half("f", (0, 3.6, .6), (0, 1, .8), 90), half("l", (2.5, 1, 0), (1, .45, 0), 90), half("r", (-2.5, 1, 0), (-1, .45, 0), 90)]),
                      rod("barrel", (0, 2.2, 1.8), (0, 2.9, 9.8), .42, DG)], at=[0, H.top(48)-.3, 48])
    vls = [grp("cells", [box("c", [0, 0, 0], [1.9, .5, 1.9], DG)], at=[0, H.top(z)+.05, z], repeat=lin(4, 1, 3, 2.3, 0, 2.3)) for z in (37,)] + \
          [grp("cells2", [box("c", [0, 0, 0], [1.9, .6, 1.9], DG)], at=[0, 15.1, -19.0], repeat=lin(4, 1, 2, 2.3, 0, 2.3))]
    pad = [torus("circle", [0, 11.1, -61], 4.6, .25, "#e4e2d8"), box("line", [0, 11.15, -61], [.45, .3, 19], "#e4e2d8"), box("cross", [0, 11.15, -61], [8, .3, .45], "#e4e2d8")]
    boats = [ball("rhib", [8.6, 17.2, -28], [2.2, 1.8, 7.5], DG, mirror="x"), bx("cradle", 7.0, 9, 15, 16.6, -30, -26, DG, mirror="x"), cyl("ciws", [0, 18.2, -40], 1.1, 3, HG), ball("ciws_dome", [0, 20.2, -40], [2, 2.6, 2], "#d8dbd8"),
             anchors(H, 11.5, 62, 2.2, DG), cyl("tubes", [8.9, 11.8, -18], .7, 6, DG, axis="z", mirror="x")]
    win = [across("f", GLASS, 23.1, 23.55, 5, 1.8, [1.4, 1.1, .5]), rows("s", GLASS, 5.15, 23.1, 17.5, 4, 2.2, [.5, 1.1, 1.6])]
    rails = deckrail("rail", H, -75, 70, 1.1, .2, LGREY, 6, inset=.5, m=8)
    props = [screw(i, x, 2.6, -66, 2.0) for i, x in ((1, 3.6), (2, -3.6))]
    return boat("Navy destroyer 155 m: grey hull with red bottom, deck gun, missile hatches, sloped superstructure, tripod mast, funnels, helicopter deck aft",
                [steel(hull+sup+[deck, gun]), steel(mast+vls+pad+boats+[rails], "Steel_fittings"), glass(win)]+[p for p, _ in props], parts=dict(j for _, j in props))


# ------------------------------------------------------------------ 9 coast guard boat
def stripes(H, y0, y1, z, lean, widths, cols, g=.05):
    """Slanted bands painted on the hull sides."""
    out = []; at = z
    for i, (w, c) in enumerate(zip(widths, cols)):
        out.append(grp(f"stripe{i}", [H.solid("skin", c, y0, y1, g=g), H.solid("in", c, y0-.2, y1+.2, g=-.12, mode="sub"), box("slant", [0, (y0+y1)/2, at-w/2], [H.B*2, (y1-y0)*3, w*math.cos(math.radians(lean))], c, rotate=[lean, 0, 0], mode="intersect")]))
        at -= w*1.35
    return out
@piece("coast_guard_boat")
def coast_guard_boat():
    # 27 m patrol boat, 6.6 m beam: white hull with orange slash, red bottom, long cabin, wheelhouse, lattice mast, work deck aft
    W, DECK, MET = "#efeee9", "#8f979c", "#d6d9da"
    H = Hull(27, 6.6, 3.2, bow=.42, rake=.075, full=.74, stern="transom", tw=.86, run=.2, srake=.01, lift=.35, flare=.2, bil=.25, sf=.9, soft=.35)
    hull = [H.solid("bottom", RED, 0, 1.2), grp("top", [H.solid("skin", W, 1.2, None), H.solid("well", DECK, 3.22, 9, g=-.2, mode="sub")]), *stripes(H, 1.25, 4.2, 9.3, 35, (1.3, .35), (ORANGE, NAVY)),
            grp("fender", [H.solid("o", DGREY, 2.7, 3.05, g=.2), H.solid("i", DGREY, 2.6, 3.2, g=-.15, mode="sub")])]
    def block(n, x, y0, y1, z0, z1, lf=.5, c=W):
        return grp(n, [bx("b", -x, x, y0, y1, z0, z1, c, round=.22), half("f", (0, y1, z1-(y1-y0)*lf), (0, lf, 1), 90, .15), half("l", (x, y0, 0), (1, .12, 0), 90, .15), half("r", (-x, y0, 0), (-1, .12, 0), 90, .15)])
    cabin = [block("low", 2.5, 3.1, 4.6, -5.5, 5.6, 1.1), block("wheel", 2.05, 4.5, 6.35, -3.8, 2.6, .55), bx("roof", -2.15, 2.15, 6.25, 6.5, -4.3, 2.5, W, round=.12)]
    win = [across("f", GLASS, 5.6, 2.02, 4, .9, [.75, .72, .2]), rows("s", GLASS, 1.9, 5.6, -1.2, 4, 1.05, [.16, .68, .8]), rows("p", GLASS, 2.4, 3.9, -1.5, 5, 1.3, [.14, .34, .5])]
    mast = [rod("legf", (.8, 6.4, -1.6), (.15, 10.4, -2.4), .11, MET, mirror="x"), rod("lega", (.8, 6.4, -3.6), (.15, 10.4, -2.8), .11, MET, mirror="x"), bx("plat", -1.0, 1.0, 8.5, 8.66, -3.3, -1.7, MET),
            rod("pole", (0, 10.3, -2.6), (0, 12.4, -2.7), .09, MET), rod("yard", (-1.5, 9.7, -2.5), (1.5, 9.7, -2.5), .07, MET), box("radar", [0, 8.95, -2.0], [1.8, .22, .32], W, round=.1),
            rod("whip", (1.5, 9.6, -2.5), (1.5, 11.8, -2.5), .05, MET, mirror="x"), ball("dome", [0, 6.85, .5], [1.0, .8, 1.0], W), ball("dome2", [1.3, 6.65, -3.4], .6, W),
            cyl("lamp", [-1.2, 6.75, 1.8], .22, .4, DGREY)]
    rails = [deckrail("bow", H, 5.8, 13.3, .9, .055, MET, 1.3, inset=0), deckrail("aft", H, -13.3, -5.6, .9, .055, MET, 1.3, inset=.05), rail("tr", [(-2.6, 3.25, -13.3), (2.6, 3.25, -13.3)], .9, .055, MET, 1.3)]
    gear = [bx("locker", -1.6, 1.6, 3.2, 3.8, -8.6, -7.0, W, round=.15), ball("raft", [1.9, 3.75, -10.5], [1.0, 1.0, 1.8], ORANGE, mirror="x"),
            torus("buoy", [2.45, 4.0, -5.2], .34, .11, ORANGE, axis="x"), torus("buoy2", [-2.45, 4.0, -5.2], .34, .11, ORANGE, axis="x"),
            cyl("bitt", [.7, 3.4, 10.5], .14, .55, DGREY, mirror="x"), bx("hatch", -.7, .7, 3.2, 3.5, 6.9, 8.3, W, round=.1)]
    return boat("Coast guard patrol boat 27 m: white hull with orange and blue slash, red bottom, cabin and wheelhouse, lattice mast, rails",
                [steel(hull+cabin), layer("Aluminium", "aluminium", mast+rails), steel(gear, "Steel_fittings"), glass(win)])


# ------------------------------------------------------------------ 10 police boat
@piece("police_boat")
def police_boat():
    # 14 m launch, 4.5 m beam: navy planing hull, big black rubber fender, white cabin, blue and red light bar, open cockpit aft
    BLUE, W, DECK, MET = "#22467a", "#eeeeea", "#a2a9ad", "#d5d8da"
    H = Hull(14, 4.5, 1.9, bow=.46, rake=.085, full=.82, stern="transom", tw=.9, run=.18, srake=0, lift=.15, flare=.24, bil=.45, sf=.4, soft=.3)
    hull = [grp("hullg", [H.solid("hullb", BLUE, 0, None), H.solid("well", DECK, 1.92, 6, g=-.14, mode="sub")]), *stripes(H, .55, 1.75, 1.7, 35, (.55, .22), (W, W), .035)]
    fender = grp("fender", [H.solid("o", BLACK, 1.62, None, g=.2), H.solid("i", BLACK, 1.4, 4, g=-.18, mode="sub"), grp("under", [bx("a", -4, 4, -1, 1.62, -9, 9, BLACK)], mode="sub")])
    cab = [grp("trunk", [bx("b", -1.45, 1.45, 1.85, 2.6, .4, 3.6, W, round=.25), half("f", (0, 2.6, 2.7), (0, 1, .9), 60, .2)]),
           grp("house", [bx("b", -1.6, 1.6, 1.85, 3.9, -2.9, 1.5, W, round=.28), half("f", (0, 3.9, .45), (0, .7, 1), 60, .18), half("l", (1.6, 2.6, 0), (1, .2, 0), 60, .15), half("r", (-1.6, 2.6, 0), (-1, .2, 0), 60, .15)]),
           bx("roof", -1.45, 1.45, 3.85, 4.05, -3.3, .5, W, round=.09)]
    win = [across("f", GLASS, 3.3, .9, 2, 1.25, [1.1, .7, .14]), rows("s", GLASS, 1.45, 3.28, -.95, 3, 1.05, [.14, .66, .86])]
    bar = [bx("base", -1.0, 1.0, 4.02, 4.16, -.55, -.15, DGREY, round=.04), bx("blue", .2, .95, 4.14, 4.42, -.52, -.18, "#2b6fe0", round=.1), bx("red", -.95, -.2, 4.14, 4.42, -.52, -.18, "#d33a31", round=.1)]
    mast = [rod("arch", (1.2, 4.0, -2.5), (.55, 4.75, -2.3), .08, W, mirror="x"), rod("top", (-.6, 4.75, -2.3), (.6, 4.75, -2.3), .09, W), ball("dome", [0, 5.0, -2.3], [.9, .5, .9], W),
            rod("whip", (.6, 4.7, -2.3), (.6, 6.6, -2.5), .045, MET, mirror="x"), rod("post", (0, 4.9, -2.3), (0, 5.9, -2.3), .055, MET), ball("lamp", [0, 5.9, -2.3], .22, W)]
    rails = [deckrail("bow", H, 2.0, 6.8, .62, .04, MET, 1.0, inset=.07), deckrail("aft", H, -6.8, -3.2, .8, .045, MET, 1.0, inset=.07), rail("tr", [(-1.85, 1.9, -6.8), (1.85, 1.9, -6.8)], .8, .045, MET, 1.1)]
    gear = [bx("seat", -1.6, 1.6, 1.9, 2.4, -5.9, -5.2, "#3c4249", round=.12), bx("engine", -.8, .8, 1.9, 2.25, -4.7, -3.6, W, round=.14), torus("buoy", [1.66, 2.75, -2.3], .3, .1, ORANGE, axis="x"),
            torus("buoy2", [-1.66, 2.75, -2.3], .3, .1, ORANGE, axis="x"), bx("hatch", -.5, .5, 1.9, 2.25, 4.3, 5.2, W, round=.08), cyl("bitt", [.35, 2.25, 5.9], .09, .45, DGREY, mirror="x")]
    return boat("Police launch 14 m: navy hull with white slash and black fender, white cabin with blue and red light bar, open rear deck with rails",
                [layer("Plastic", "plastic", hull+cab, hollow=True, rough=.25), layer("Rubber", "rubber", [fender]), layer("Aluminium", "aluminium", mast+rails+gear), layer("Plastic_lights", "plastic", bar, rough=.15), glass(win)])


# ------------------------------------------------------------------ 11 fireboat
@piece("fireboat")
def fireboat():
    # 30 m fire tug, 8.4 m beam: red hull and house, black fender, lattice tower with water cannon, two more cannons
    R, RD, DECK, MET = "#c6372e", "#9c2a26", "#7f878c", "#c4c9cc"
    H = Hull(30, 8.4, 3.5, bow=.36, rake=.07, full=.85, stern="round", run=.2, srake=.02, lift=.4, flare=.16, bil=.3, sf=1.2, sa=.1, soft=.5)
    hull = [H.solid("bottom", RD, 0, 1.3), grp("top", [H.solid("skin", R, 1.3, None), H.solid("well", DECK, 3.45, 9, g=-.25, mode="sub")])]
    bulwark = []
    fender = [grp("fender", [H.solid("o", BLACK, 2.7, 3.25, g=.3), H.solid("i", BLACK, 2.5, 3.5, g=-.2, mode="sub")])]
    house = [bx("low", -2.8, 2.8, 3.4, 5.9, -5.5, 6.0, R, round=.25), bx("deck2", -3.1, 3.1, 5.85, 6.1, -6, 6.3, DECK, round=.08),
             grp("wheel", [bx("b", -2.3, 2.3, 6.0, 8.4, .6, 5.6, R, round=.3), half("f", (0, 6.0, 5.2), (0, -.18, 1), 90, .15)]), bx("roof", -2.6, 2.6, 8.3, 8.6, .2, 6.2, R, round=.1),
             bx("funnel", 1.0, 2.2, 6.0, 8.6, -4.6, -2.8, R, round=.35, mirror="x"), bx("cap", .95, 2.25, 8.4, 9.0, -4.7, -2.7, BLACK, round=.15, mirror="x")]
    win = [across("f", GLASS, 7.45, 5.62, 5, .9, [.72, .85, .18]), rows("s", GLASS, 2.3, 7.45, 3.1, 4, 1.1, [.16, .85, .85]), rows("ports", GLASS, 2.8, 4.9, .2, 5, 1.9, [.14, .55, .55])]
    tower = [rod("leg", (.9, 6.0, -.6), (.45, 12.2, -.9), .13, R, mirror="x"), rod("leg2", (.9, 6.0, -2.2), (.45, 12.2, -1.7), .13, R, mirror="x")]
    for i, y in enumerate((7.6, 9.2, 10.8)):
        t = (y-6)/6.2; x = .9-.45*t; z0 = -2.2+.5*t; z1 = -.6-.3*t
        tower += [rod(f"ring{i}a", (-x, y, z0), (x, y, z0), .07, R), rod(f"ring{i}b", (-x, y, z1), (x, y, z1), .07, R), rod(f"ring{i}c", (x, y, z0), (x, y, z1), .07, R, mirror="x"),
                  rod(f"diag{i}", (x, y, z1), (x-.1, y+1.5, z0+.06), .06, R, mirror="x")]
    tower += [bx("top", -.9, .9, 12.1, 12.35, -2.2, -.4, R, round=.05), rail("trail", [(.85, 12.3, -2.1), (.85, 12.3, -.5), (-.85, 12.3, -.5), (-.85, 12.3, -2.1), (.85, 12.3, -2.1)], .7, .05, R, .8),
              rod("pole", (0, 12.3, -2.0), (0, 14.4, -2.0), .08, MET), rod("yard", (-1.0, 13.4, -2.0), (1.0, 13.4, -2.0), .06, MET), box("radar", [0, 9.05, 2.4], [1.9, .22, .3], WHITE, round=.1), rod("radar_post", (0, 8.5, 2.4), (0, 9.0, 2.4), .1, MET)]
    def cannon(n, x, y, z, turn, up_=12):
        d = (math.sin(math.radians(turn)), math.cos(math.radians(turn)))
        r = 3.0
        tip = (x+d[0]*r, y+1.1+r*math.sin(math.radians(up_)), z+d[1]*r)
        return grp(n, [cyl("ped", [x, y+.4, z], .42, 1.0, R), ball("joint", [x, y+1.0, z], 1.1, MET), rod("barrel", (x, y+1.05, z), tip, .34, R, round_=.3),
                       rod("nozzle", [tip[i]-(tip[i]-(x, y+1.05, z)[i])*.12 for i in range(3)], tip, .46, MET, round_=.2), torus("wheel", [x-d[0]*.5, y+1.1, z-d[1]*.5], .3, .07, MET, axis="z")])
    cannons = [cannon("c_top", 0, 12.3, -1.2, 0, 8), cannon("c_fore", 0, 3.45, 10.0, 15, 18), cannon("c_aft", 1.4, 6.05, -5.0, 150, 25), cannon("c_aft2", -1.4, 6.05, -5.0, -150, 25)]
    rails = [deckrail("bow", H, 7.0, 14.5, .8, .07, BLACK, 1.5, inset=.12), deckrail("aft", H, -14.6, -7, .9, .08, R, 1.6, inset=.12), rail("up", [(2.95, 6.05, -5.8), (2.95, 6.05, .2)], .9, .06, R, 1.3), rail("up2", [(-2.95, 6.05, -5.8), (-2.95, 6.05, .2)], .9, .06, R, 1.3)]
    gear = [bx("hose_box", -1.4, 1.4, 3.5, 4.3, -10.6, -8.8, R, round=.2), cyl("reel", [2.3, 4.2, -8], .65, 1.2, DGREY, axis="x", mirror="x"), cyl("bitt", [1.2, 3.7, 12], .18, .7, BLACK, mirror="x"),
            cyl("winch", [0, 4.0, -12.3], .5, 1.8, DGREY, axis="x"), bx("winch_base", -1.1, 1.1, 3.4, 3.8, -12.8, -11.8, DGREY), anchors(H, 3.2, 12.3, .9),
            bx("door", 2.75, 2.86, 3.55, 5.4, -3.6, -2.7, RD, mirror="x")]
    return boat("Fireboat 30 m: red hull and house with black fender, wheelhouse, lattice tower with a water cannon, more cannons fore and aft",
                [steel(hull+bulwark+house), layer("Rubber", "rubber", fender), steel(tower+cannons+rails+gear, "Steel_fittings", hollow=True), glass(win)])


# ------------------------------------------------------------------ 12 gondola
@piece("gondola")
def gondola():
    # 11 m long, 1.45 m wide: black, flat bottom rocked up at both ends, the steel comb on the bow, curled stern, red seats, one oar
    BK, BK2, TRIMC, SEAT, MET, GOLD = "#1e1d22", "#34323a", "#6b4a32", "#a8402c", "#c9ccce", "#c79a48"
    def lens(n, c, g, y0, y1):
        a, b = 5.6, .72; R = (a*a+b*b)/(2*b)
        return grp(n, [bx("stock", -1, 1, y0, y1, -a, a, c), cyl("l", [R-b, (y0+y1)/2, -.1], R+g, (y1-y0)+4, c, mode="intersect"), cyl("r", [b-R, (y0+y1)/2, -.1], R+g, (y1-y0)+4, c, mode="intersect")])
    def rocker(y, rise, a=5.3):
        R = (a*a+rise*rise)/(2*rise); return R, y+R
    def body(n, c, g, lift=0):
        R, cy = rocker(-g+lift, .85)
        Rt, ct = rocker(.52+lift, .72)
        return grp(n, [lens("plan", c, g, -.2, 2.2), cyl("keel", [0, cy, 0], R, 6, c, axis="x", mode="intersect"), cyl("sheer", [0, ct+g, 0], Rt, 6, c, axis="x", mode="sub"),
                       half("fl", (.72+g, .9, 0), (1, -.45, 0), 60), half("fr", (-.72-g, .9, 0), (-1, -.45, 0), 60)])
    inner = body("inner", TRIMC, -.09, .06); inner["mode"] = "sub"
    inner["children"] = [q for q in inner["children"] if q["name"] != "sheer"]
    hull = grp("hull", [body("outer", BK, 0), inner])
    def sy(z): return .52+.72*(z/5.3)**2
    decks = [grp("bowdeck", [body("o", BK2, -.03, -.05), bx("keep", -1, 1, -1, 3, 2.7, 6, BK2, mode="intersect"), bx("low", -1, 1, -1, .36, 2, 6, BK2, mode="sub")]),
             grp("sterndeck", [body("o", BK2, -.03, -.05), bx("keep", -1, 1, -1, 3, -6, -2.7, BK2, mode="intersect"), bx("low", -1, 1, -1, .36, -6, -2, BK2, mode="sub")])]
    stems = [spl("bowstem", [[0, sy(4.6)-.22, 4.6, .085], [0, sy(5.3)-.1, 5.3, .07], [0, 1.55, 5.5, .055]], BK),
             spl("sternstem", [[0, sy(-4.6)-.22, -4.6, .09], [0, sy(-5.3), -5.3, .075], [0, 1.75, -5.5, .055], [0, 2.02, -5.38, .03]], BK)]
    ferro = [bx("blade", -.03, .03, .95, 1.95, 5.47, 5.6, MET, round=.025), grp("teeth", [bx("t", -.028, .028, -.04, .04, 5.55, 5.83, MET, round=.02)], at=[0, 1.28, 0], repeat=lin(1, 6, 1, 0, .105, 0)),
             ball("cap", [0, 1.93, 5.63], [.07, .3, .36], MET), bx("back", -.028, .028, 1.55, 1.63, 5.3, 5.5, MET), rod("foot", (0, 1.0, 5.5), (0, .85, 5.25), .045, MET)]
    seats = [bx("seat", -.36, .36, .14, .42, -1.5, -.8, SEAT, round=.11), bx("back", -.42, .42, .3, .98, -1.75, -1.45, SEAT, round=.13),
             bx("chair", .08, .36, .13, .38, -.2, .35, SEAT, round=.09, mirror="x"), bx("chairback", .12, .42, .3, .72, -.32, -.12, SEAT, round=.08, mirror="x")]
    trim = [bx("floor", -.33, .33, .09, .17, -1.8, 1.8, TRIMC, round=.02), bx("thwart", -.47, .47, .43, .5, 1.55, 1.85, TRIMC, round=.03), bx("poop", -.34, .34, sy(-3.4)-.06, sy(-3.4)+.05, -3.75, -3.05, TRIMC, round=.03)]
    lock = [spl("forcola", [[-.55, .5, -2.3, .07], [-.68, .85, -2.25, .055], [-.55, 1.05, -2.35, .045], [-.7, 1.17, -2.3, .03]], TRIMC)]
    oar = [rod("oar", (.35, 1.9, -2.55), (-1.45, .3, -2.1), .055, PWOOD), ball("bladeo", [-1.6, .17, -2.06], [.6, .11, .2], PWOOD, rotate=[0, 0, 42])]
    brass = [ball("horse", [0, sy(3.5)+.06, 3.5], [.14, .26, .14], GOLD), ball("horse2", [.58, .72, .9], .12, GOLD, mirror="x")]
    return boat("Venetian gondola 11 m: black rocked hull with decked ends, steel comb on the bow, curled stern, red seats, oar in its rowlock",
                [layer("Wood", "lumber", [hull, *decks, *stems], finish="varnished"), layer("Wood_trim", "lumber", trim+lock+oar), layer("Cloth", "velvet", seats), layer("Steel", "steel", ferro, rough=.25, metal=.6), layer("Brass", "brass", brass)], setting=("harbour", "town"))


# ------------------------------------------------------------------ 13 viking ship
@piece("viking_ship")
def viking_ship():
    # 23 m longship, 5 m beam: clinker hull pointed both ends, dragon head, curled tail, striped square sail, shields and oars
    O1, O2, DK = "#8d5c34", "#77492a", "#553520"
    L, B = 21.0, 5.0
    def lens(n, c, g, y0, y1, b):
        a = L/2; R = (a*a+b*b)/(2*b)
        return grp(n, [bx("stock", -b-1, b+1, y0, y1, -a, a, c), cyl("l", [R-b, (y0+y1)/2, 0], R+g, (y1-y0)+8, c, mode="intersect"), cyl("r", [b-R, (y0+y1)/2, 0], R+g, (y1-y0)+8, c, mode="intersect")])
    def arcR(y, rise, a=L/2): R = (a*a+rise*rise)/(2*rise); return R, y+R
    def body(n, c, g, y0=-.5, y1=5, b=B/2):
        R, cy = arcR(-g, 1.5); Rt, ct = arcR(1.7+g, 1.7)
        return grp(n, [lens("plan", c, g, y0, y1, b), cyl("keel", [0, cy, 0], R, 14, c, axis="x", mode="intersect"), cyl("sheer", [0, ct, 0], Rt, 14, c, axis="x", mode="sub"),
                       half("fl", (b+g, 1.8, 0), (1, -.65, 0), 200, .3), half("fr", (-b-g, 1.8, 0), (-1, -.65, 0), 200, .3)])
    inner = body("inner", O1, -.16); inner["mode"] = "sub"; inner["children"] = [q for q in inner["children"] if q["name"] != "sheer"]
    hull = grp("hull", [body("outer", O1, 0), inner])
    # clinker strakes: bands standing proud, following the sheer
    strakes = []
    for i, drop in enumerate((.04, .42, .8)):
        def cur(yy): return arcR(yy, 1.7-.3*drop)
        R1, c1 = cur(1.7-drop); R0, c0 = cur(1.7-drop-.2)
        strakes.append(grp(f"strake{i}", [body("o", DK if i == 0 else O2, .07), grp("cut_in", [body("in", O2, -.08)], mode="sub"),
                                          cyl("above", [0, c1, 0], R1, 14, O2, axis="x", mode="sub"), cyl("keep", [0, c0, 0], R0, 14, O2, axis="x", mode="intersect")]))
    deck = grp("deck", [body("d", PWOOD, -.12), bx("keep", -4, 4, .72, .92, -12, 12, PWOOD, mode="intersect")])
    def sheer(z): Rt, ct = arcR(1.7, 1.7); return ct-math.sqrt(Rt*Rt-z*z)
    stem = [spl("stem", [[0, .45, 8.3, .26], [0, 1.8, 10.2, .24], [0, 3.6, 10.95, .22], [0, 5.0, 11.0, .2]], O1),
            spl("sternpost", [[0, .45, -8.3, .26], [0, 1.9, -10.2, .23], [0, 4.0, -11.0, .19], [0, 5.4, -10.7, .15]], O1),
            spl("curl", [[0, 5.3, -10.72, .16], [0, 5.95, -10.1, .13], [0, 5.55, -9.6, .11], [0, 5.15, -9.95, .09]], O1)]
    head = [spl("neck", [[0, 4.8, 11.0, .22], [0, 5.5, 11.05, .25], [0, 5.75, 11.35, .3]], O1, blend=.1), ball("skull", [0, 5.8, 11.4], [.66, .66, .9], O1, blend=.2),
            spl("snout", [[0, 5.82, 11.6, .24], [0, 5.72, 12.1, .17], [0, 5.9, 12.35, .12]], O1, blend=.12), spl("jaw", [[0, 5.5, 11.45, .17], [0, 5.2, 11.9, .11], [0, 5.18, 12.2, .08]], O1),
            spl("horn", [[.2, 6.0, 11.3, .11], [.3, 6.45, 10.9, .08], [.34, 6.5, 10.4, .05]], DK, mirror="x"), ball("eye", [.3, 5.96, 11.6], .16, "#e0c070", mirror="x")]
    bench = [grp("thwarts", [box("t", [0, 0, 0], [3.6, .14, .4], O2)], at=[0, 1.12, -.9], repeat=lin(1, 1, 8, 0, 0, 1.55)), grp("legs", [box("l", [0, 0, 0], [.25, .34, .25], DK)], at=[0, .97, -.9], repeat=lin(1, 1, 8, 0, 0, 1.55))]
    mast = [rod("mast", (0, .8, .6), (0, 12.6, .6), .2, DK), rod("yard", (-4.6, 11.2, .95), (4.6, 11.2, .95), .14, DK), rod("boomyard", (-4.2, 4.6, 1.0), (4.2, 4.6, 1.0), .08, DK),
            rod("fore", (0, 12.3, .65), (0, 4.6, 10.9), .11, ROPE), rod("aft", (0, 12.3, .55), (0, 5.3, -10.6), .11, ROPE), rod("brace", (4.4, 4.6, 1.0), (1.9, sheer(-3.5), -3.5), .1, ROPE, mirror="x"),
            rod("shroud", (0, 11.8, .6), (2.25, sheer(-.8), -.6), .11, ROPE, mirror="x")]
    flag = [tri("vane", [(.55, 12.1), (.55, 12.75), (-1.2, 12.5)], .05, "#b03a30")]
    def cloth(n, x0, x1, c, t):
        s = squaresail(n, .95, 4.6, 11.15, 7.9, 8.8, 1.3, t, c)
        s["children"].append(bx("strip", x0, x1, 3, 13, -4, 6, c, mode="intersect"))
        return s
    sail = [cloth("sail", -4.5, 4.5, SAIL, .09)]
    reds = []
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        s = cloth(f"stripe{i}", x-.45, x+.45, "#b4553c", .15); s["children"][0]["size"] = [q+.06 if j != 1 else q for j, q in enumerate(s["children"][0]["size"])]; reds.append(s)
    shields = []; oars = []; boss = []
    def half_w(z): a = L/2; b = B/2; R = (a*a+b*b)/(2*b); return math.sqrt(R*R-z*z)-(R-b)
    for i, z in enumerate((-5.6, -4.2, -2.8, -1.4, 0, 1.4, 2.8, 4.2, 5.6)):
        x = half_w(z)+.14; y = sheer(z)-.18; turn = math.degrees(math.atan2(half_w(z-.3)-half_w(z+.3), .6))
        for k, sx in enumerate((1, -1)):
            shields.append(grp(f"sh{i}_{k}", [cyl("d", [0, 0, 0], .6, .14, "#3f6d8a" if i % 2 else "#a8452f", axis="x"), torus("rim", [sx*.02, 0, 0], .56, .07, "#d9cba8", axis="x")], at=[sx*x, y, z], rotate=[0, round(sx*turn, 2), 0]))
            boss.append(ball(f"boss{i}_{k}", [sx*(x+.09), y, z], [.18, .3, .3], "#9a9ea2"))
    for i, z in enumerate((-4.9, -3.5, -2.1, -.7, .7, 2.1, 3.5, 4.9)):
        for k, sx in enumerate((1, -1)):
            x = half_w(z)-.1; y = sheer(z)-.55
            oars += [rod(f"oar{i}_{k}", (sx*x, y, z), (sx*(x+2.4), .2, z-.7), .11, PWOOD), ball(f"blade{i}_{k}", [sx*(x+2.55), .14, z-.74], [.8, .2, .38], PWOOD, rotate=[0, sx*16, -sx*26])]
    keel = [tri("keel", [(-8.6, .2), (-5, 0), (5, 0), (8.6, .2), (8.6, .6), (-8.6, .6)], .12, DK)]
    return boat("Viking longship 23 m: clinker hull rising to a dragon head and a curled tail, striped square sail, rows of round shields and oars",
                [layer("Wood", "oak", [hull, *strakes, deck, *stem, *head, *bench, *keel]), layer("Wood_spars", "pine", mast+oars+shields), layer("Cloth", "linen", sail+reds+flag), layer("Iron", "iron", boss)], setting=("harbour", "village"))


# ------------------------------------------------------------------ 14 galleon
GAL = dict(bow=.34, rake=.07, full=.86, stern="transom", tw=.62, run=.3, srake=.02, lift=.45, flare=.24, bil=.45, soft=.8)
@piece("galleon")
def galleon():
    # 45 m over the bowsprit, hull 37 x 10.4 m: high stern castle, forecastle, three masts of square sails, jibs, gunports
    O, O2, DK, GOLD = "#a46e40", "#8b5a33", "#5a3b24", "#d0a854"
    H = Hull(36, 10.4, 6.2, sf=1.2, sa=1.3, **GAL)
    wall = lambda n, hu, c, y0, y1, fl: grp(n, [hu.solid("o", c, y0, y1), hu.solid("i", c, fl, 30, g=-.35, mode="sub")])
    hull = [wall("main", H, O, 0, None, 4.6), H.solid("deck", PWOOD, 4.35, 4.65, g=-.3), H.solid("floor", DK, .5, .8, g=-.3)]
    wales = [grp(f"wale{i}", [H.solid("o", DK, y, y+.3, g=.14), H.solid("i", DK, y-.2, y+.5, g=-.2, mode="sub")]) for i, y in enumerate((2.2, 3.9, 5.7))]
    def castle(n, z0, z1, y0, y1, c, wid=1.0):
        hu = Hull(36, 10.4*wid, y1, sf=0, sa=0, **GAL)
        return grp(n, [hu.solid("o", c, y0, y1), bx("keep", -6, 6, 0, 20, z0, z1, c, mode="intersect"), grp("well", [hu.solid("i", c, y1-.8, 20, g=-.3), bx("k", -6, 6, 0, 30, z0+.3, z1-.3, c, mode="intersect")], mode="sub")])
    castles = [castle("quarter", -18.2, -5, 6.0, 9.0, O), castle("poop", -18.2, -11.5, 8.0, 11.3, O2, .97), castle("fore", 8.0, 15.0, 6.0, 8.3, O2)]
    decks = [grp("qdeck", [Hull(36, 10.4, 9, **GAL).solid("d", PWOOD, 7.9, 8.25, g=-.25), bx("k", -6, 6, 0, 20, -18, -5.2, PWOOD, mode="intersect")]),
             grp("fdeck", [Hull(36, 10.4, 8.3, **GAL).solid("d", PWOOD, 7.2, 7.55, g=-.25), bx("k", -6, 6, 0, 20, 8.2, 14.8, PWOOD, mode="intersect")]),
             grp("pdeck", [Hull(36, 10.1, 11.3, **GAL).solid("d", PWOOD, 10.2, 10.55, g=-.25), bx("k", -6, 6, 0, 20, -18, -11.7, PWOOD, mode="intersect")])]
    rails = [rail("r1", [(3.1, 11.25, -18), (4.0, 11.25, -11.7), (-4.0, 11.25, -11.7), (-3.1, 11.25, -18), (3.1, 11.25, -18)], .8, .11, DK, 1.3)]
    def hw(z, y): return H.width(z)*(1-H.flare*max(0, 1-y/H.D))
    ports = []
    for i, z in enumerate((-10, -7.2, -4.4, -1.6, 1.2, 4.0, 6.8)):
        for k, sx in enumerate((1, -1)):
            x = hw(z, 3.2)
            ports += [box(f"frame{i}_{k}", [sx*x, 3.2, z], [.3, 1.0, 1.0], GOLD, round=.08), box(f"hole{i}_{k}", [sx*(x+.12), 3.2, z], [.25, .62, .62], BLACK)]
    stern = [bx(f"gallery{i}", -w, w, y, y+.28, -18.5, -17.6, GOLD, round=.1) for i, (y, w) in enumerate(((5.4, 3.25), (7.6, 3.4), (10.0, 3.2)))]
    win = [across("s1", GLASS, 6.6, -17.95, 5, 1.15, [.75, 1.1, .3]), across("s2", GLASS, 8.9, -17.95, 5, 1.15, [.75, 1.1, .3])]
    beak = [spl("beak", [[0, 4.4, 15.6, .65], [0, 4.9, 18.5, .35], [0, 5.9, 20.3, .2]], O2), spl("figure", [[0, 5.3, 19.6, .25], [0, 6.1, 20.4, .34], [0, 6.7, 20.3, .18]], GOLD)]
    rudder = [tri("rudder", [(-18.5, .4), (-17.0, .4), (-17.2, 5.0), (-18.3, 5.0)], .22, DK)]
    keel = [tri("keel", [(-16.8, 0), (13, 0), (16.2, 1.6), (13, 1.2), (-16.8, .9)], .25, DK)]
    spars = [rod("bowsprit", (0, 7.4, 13), (0, 13.0, 25.0), .3, DK), lathe("foremast", [0, 0, 9.5], [[.42, 4.5], [.32, 17], [.16, 27]], DK), lathe("mainmast", [0, 0, -1.5], [[.55, 4.5], [.42, 20], [.18, 33]], DK),
             lathe("mizzen", [0, 0, -11], [[.38, 8], [.28, 18], [.15, 25]], DK), cyl("top1", [0, 19.2, -1.5], 1.0, .35, DK), cyl("top2", [0, 16.4, 9.5], .85, .35, DK)]
    sails = []
    for n, z, y0, y1, w0, w1 in (("f_course", 9.5, 9.8, 16.0, 10.5, 9.0), ("f_top", 9.5, 17.0, 22.0, 8.6, 6.4), ("f_tg", 9.5, 22.8, 26.0, 5.6, 4.0),
                                 ("m_course", -1.5, 11.0, 18.8, 13.0, 11.0), ("m_top", -1.5, 20.0, 26.6, 10.6, 7.6), ("m_tg", -1.5, 27.6, 31.6, 6.8, 4.8),
                                 ("z_course", -11, 13.2, 18.6, 7.6, 6.2), ("z_top", -11, 19.4, 23.6, 5.8, 4.2)):
        zz = z+.55
        sails.append(squaresail(n, zz, y0, y1, w0*1.18, w1*1.18, w0*.16, .18, SAIL))
        spars += [rod(f"yard_{n}", (-w1*.59-.4, y1+.1, zz), (w1*.59+.4, y1+.1, zz), .17, DK), rod(f"foot_{n}", (-w0*.59, y0, zz), (w0*.59, y0, zz), .16, ROPE)]
    sails += [foresail("jib", [(24.2, 12.9), (13.0, 10.6), (10.0, 24.0)], .8, .18, SAIL), foresail("jib2", [(20.0, 10.8), (12.0, 9.4), (10.0, 18.5)], .6, .18, SAIL)]
    ropes = [rod("s_fore", (0, 26.5, 9.5), (0, 13.0, 25.0), .17, ROPE), rod("s_main", (0, 32.5, -1.5), (0, 26.5, 9.5), .17, ROPE), rod("s_miz", (0, 24.5, -11), (0, 32.5, -1.5), .17, ROPE), rod("s_aft", (0, 24.5, -11), (0, 11.5, -18), .17, ROPE)]
    for i, (z, y) in enumerate(((9.5, 16.4), (-1.5, 19.2), (-11, 18.0))):
        ropes += [rod(f"shroud{i}_{j}", (0, y, z), (H.width(z+dz)-.15, H.top(z+dz) if z > -5 else 9.0, z+dz), .17, ROPE, mirror="x") for j, dz in enumerate((-.6, -2.2))]
    flags = [tri("pennant", [(-1.45, 32.2), (-1.45, 33.4), (-4.4, 32.7)], .08, "#b03a30"), tri("pennant2", [(-11, 24.2), (-11, 25.2), (-13.4, 24.6)], .08, "#b03a30")]
    return boat("Spanish galleon 45 m: wooden hull with gunports and wales, high stern castle with galleries, three masts of set square sails, jibs on the bowsprit",
                [layer("Wood", "oak", hull+wales+castles+decks+rails+stern+beak+rudder+keel), layer("Wood_spars", "pine", spars+ropes), layer("Cloth", "canvas", sails+flags), layer("Brass", "brass", ports, rough=.6, metal=.3), glass(win)], setting=("harbour",))


# ------------------------------------------------------------------ 15 ocean liner
@piece("ocean_liner")
def ocean_liner():
    # 270 m steam liner, 28 m beam: black hull, red bottom, white decks, three buff funnels with black tops, two masts
    BK, W, BUFF, DECK = "#1f2229", "#efece4", "#cf9a4a", "#b59a72"
    H = Hull(268, 28, 19, bow=.26, rake=.012, full=.82, stern="round", run=.24, srake=.05, lift=.55, flare=.05, bil=.2, soft=0)
    hull = [H.solid("bottom", RED, 0, 8), H.solid("top", BK, 8, None)]
    H2 = Hull(268, 28, 19, bow=.26, rake=.012, full=.82, stern="round", run=.24, srake=.05, lift=.55, flare=.05, bil=.2, soft=0)
    gold = H2.solid("sheerline", W, 17.2, 17.8, g=.25)
    focsle = grp("focsle", [H2.solid("f", BK, 19, 22), bx("keep", -20, 20, 0, 40, 100, 140, BK, mode="intersect")])
    def teak(y, z0, z1, n): return grp(n, [H2.solid("a", DECK, y-.4, y+.35, g=-.7), bx("k", -20, 20, 0, 40, z0, z1, DECK, mode="intersect")])
    decks = [teak(19, 65, 100, "foredeck"), teak(22, 101, 134, "focsledeck"), teak(19, -140, -72, "aftdeck")]
    def tier(n, x, y0, y1, z0, z1, c=W): return bx(n, -x, x, y0, y1, z0, z1, c, round=.3)
    sup = [tier("a", 13.0, 18.5, 24, -76, 68), tier("b", 11.6, 24, 28.6, -70, 60), tier("c", 10.0, 28.6, 33, -64, 52),
           tier("ra", 14.1, 23.7, 24.5, -78, 70, DECK), tier("rb", 13.2, 28.3, 29.1, -72, 62, W), tier("rc", 12.0, 32.7, 33.6, -66, 54, DECK), tier("house", 4.5, 33.3, 35.6, -58, 36),
           tier("bridge", 9, 33.3, 37, 40, 52), bx("wings", -15, 15, 33.3, 35, 46, 49, W, round=.4),
           tier("aft", 11, 18.5, 23, -112, -88), tier("aftroof", 11.6, 22.6, 23.4, -114, -86, DECK), tier("well", 10, 18.5, 22, 80, 92)]
    funnels = []
    for i, z in enumerate((28, -8, -44)):
        funnels += [grp(f"funnel{i}", [S("cylinder", "body", [0, 12, 0], [11.5, 24, 15], BUFF), S("cylinder", "cap", [0, 26.6, 0], [11.9, 6.2, 15.4], BK),
                                       S("cylinder", "mouth", [0, 30, 0], [9.6, 3, 13], "#050505", mode="sub"), rod("pipe", (0, 0, 8), (0, 29, 8), .8, BK)], at=[0, 32.5, z], rotate=[-9, 0, 0])]
    win = [rows("w1", GLASS, 13.0, 21.3, -4, 22, 6.0, [.5, 2.4, 3.6]), rows("w2", GLASS, 11.6, 26.4, -5, 20, 6.0, [.5, 2.2, 3.6]), rows("w3", GLASS, 10.0, 30.8, -6, 18, 6.0, [.5, 2.0, 3.8]),
           across("bf", GLASS, 35.4, 52, 7, 2.3, [1.7, 1.6, .6]), across("af", GLASS, 21.3, 68, 7, 3, [1.8, 2.0, .6])]
    ports = []
    for i, y in enumerate((11.5, 14.8)):
        for j, (z, n) in enumerate(((-20, 14),)):
            x = 14*(1-H.flare*(1-y/19))
            ports.append(rows(f"ports{i}_{j}", "#d9d4bc", x, y, z, n, 10.0, [.6, 1.6, 1.6]))
    boats = [grp(f"boats{k}", [ball("hull", [0, 0, 0], [3.8, 2.8, 10], W), bx("cover", -1.7, 1.7, .4, 1.2, -4, 4, DECK, round=.4), bx("davit", -.4, .4, -3, 0, -3.5, -2.7, W), bx("davit2", -.4, .4, -3, 0, 2.7, 3.5, W)], at=[x, 35.6, -23], repeat=lin(1, 1, 7, 0, 0, 12.5)) for k, x in enumerate((10.2, -10.2))]
    masts = [rod("foremast", (0, H.top(95)-1, 95), (0, 68, 88), 1.0, DWOOD), rod("mainmast", (0, 22, -98), (0, 64, -106), 1.0, DWOOD), rod("nest", (0, 45, 91.4), (0, 48, 91), 1.9, W),
             rod("yard", (-7, 58, 89.5), (7, 58, 89.5), 1.0, DWOOD), rod("wire", (0, 67.5, 88), (0, 63.5, -105.7), 1.1, ROPE), rod("stay", (0, 66, 88.3), (0, H.top(132), 133), 1.1, ROPE), rod("stay2", (0, 62, -105.3), (0, H.top(-130), -131), 1.1, ROPE)]
    fit = [cyl("crane", [6, 24, 108], 1.2, 5, DWOOD, mirror="x"), bx("hatch", -4, 4, 19, 19.8, 88, 96, W, round=.5), anchors(H, 17, 118, 3.8, "#44474d")]
    props = [screw(i, x, 5, -121, 4.0) for i, x in ((1, 6), (2, -6))]
    rudder = bx("rudder", -.8, .8, .3, 11, -131, -127, RED, round=.7)
    return boat("Steam ocean liner 270 m: black hull with red bottom, long white superstructure with window rows, three buff funnels with black tops, lifeboats, two masts",
                [steel(hull+[gold, focsle]+sup+funnels+[rudder]), layer("Wood", "lumber", decks, hollow=True), steel(boats+masts+fit, "Steel_fittings", hollow=True), steel(ports, "Steel_ports", hollow=False), glass(win)]+[p for p, _ in props], parts=dict(j for _, j in props))


# ------------------------------------------------------------------ 16 sunken ship
@piece("sunken_ship")
def sunken_ship():
    # 30 m wooden wreck lying on the sea bed: mossy lower planks, broken side with bare ribs, snapped masts, torn yards
    O, MOSS, DK, PL = "#9a8663", "#76855c", "#65513c", "#b49e74"
    kw = dict(bow=.34, rake=.08, full=.84, stern="transom", tw=.66, run=.28, srake=.02, lift=.35, flare=.26, bil=.45, soft=.6)
    H = Hull(27, 8.0, 4.6, sf=1.0, sa=.5, **kw)
    def holes(n):
        g = [ball("h1", [3.9, 3.6, 1.5], [3.2, 4.0, 5.6], DK), ball("h2", [3.8, 4.8, -1.2], [3, 2.6, 2.6], DK), ball("h3", [-3.9, 2.8, -4], [3, 2.8, 4.5], DK), ball("h4", [0, 6.0, 12.5], [5, 2.2, 3.2], DK),
             ball("h5", [3.4, 5.6, 7], [2.6, 2.6, 2.4], DK), ball("h6", [-3.6, 5.3, 4.5], [3, 2.4, 2.2], DK), ball("h7", [3.2, 1.6, -7.5], [2.6, 1.8, 2.4], DK)]
        return grp(n, g, mode="sub")
    lower = grp("lower", [H.solid("o", MOSS, 0, 2.3), H.solid("i", DK, .45, 9, g=-.35, mode="sub"), holes("holes")])
    upper = grp("upper", [H.solid("o", O, 2.3, None), H.solid("i", DK, .45, 9, g=-.35, mode="sub"), holes("holes")])
    wales = [grp(f"wale{i}", [H.solid("o", DK, y, y+.25, g=.13), H.solid("i", DK, y-.2, y+.45, g=-.2, mode="sub"), holes("holes")]) for i, y in enumerate((2.2, 3.8))]
    def rib(z, x_side):
        w = H.width(z)-.2
        return spl(f"rib{z}{x_side}", [[0, .45, z, .17], [x_side*w*.78, 1.1, z, .16], [x_side*w*.97, 3.0, z, .14], [x_side*w*.99, 4.9, z, .12]], PL)
    ribs = [rib(z, 1) for z in (-.2, 1.3, 2.8)] + [rib(-4.2, -1)]
    deck = grp("deck", [H.solid("d", PL, 3.55, 3.85, g=-.25), grp("gaps", [bx("g1", -1.3, 1.6, 3, 5, -3.5, 0, PL), ball("g2", [2.8, 3.7, 1.8], [5, 3, 6], PL), bx("g3", -2.0, .2, 3, 5, 5.4, 7.6, PL)], mode="sub")])
    def cast(n, z0, z1, y0, y1, c):
        hu = Hull(27, 8.0, y1, **kw)
        return grp(n, [hu.solid("o", c, y0, y1), bx("keep", -5, 5, 0, 20, z0, z1, c, mode="intersect"), grp("well", [hu.solid("i", DK, y0-.5, 20, g=-.3), bx("k", -5, 5, 0, 30, z0+.35, z1-.35, c, mode="intersect")], mode="sub"),
                       grp("holes", [ball("w", [0, y1-1.0, 0], [12, .85, .85], DK)], at=[0, 0, (z0+z1)/2], repeat=lin(1, 1, 3, 0, 0, 1.9), mode="sub"),
                       ball("bite", [-3, y1+.2, z0+2.5], [3.5, 2.4, 2.6], DK, mode="sub")])
    castles = [cast("quarter", -13.6, -6.0, 4.4, 7.2, O), cast("poop", -13.6, -9.8, 6.9, 8.9, MOSS)]
    cdecks = [grp("qd", [Hull(27, 8.0, 7.2, **kw).solid("d", PL, 6.0, 6.3, g=-.25), bx("k", -5, 5, 0, 20, -13.4, -6.2, PL, mode="intersect"), bx("gap", -1.5, 1.0, 5, 8, -9.5, -7.5, PL, mode="sub")])]
    ports = [grp("portholes", [ball("p", [0, 2.9, 0], [10, .9, .9], DK)], at=[0, 0, 7.0], repeat=lin(1, 1, 3, 0, 0, 2.0), mode="sub")]
    upper["children"] += ports
    rings = [torus(f"port{z}{s}", [s*(H.width(z)*(1-.26*(1-2.9/4.6))+.02), 2.9, z], .5, .14, DK, axis="x") for z in (5.0, 7.0, 9.0) for s in (-1,)]
    mast = [grp("mainmast", [lathe("m", [0, 0, 0], [[.42, 0], [.33, 7], [.2, 14]], DK), cyl("top", [0, 9.6, 0], .95, .3, DK), rod("yard", (-4.6, 11.2, .2), (4.4, 10.2, .2), .18, DK), rod("cap", (0, 13.8, 0), (.25, 14.8, 0), .13, DK)], at=[0, .5, -2.6], rotate=[-3, 0, 5]),
            grp("foremast", [lathe("m", [0, 0, 0], [[.34, 0], [.24, 8.2]], DK), rod("yard", (-3.0, 6.6, .2), (3.0, 7.3, .2), .15, DK)], at=[0, 1.0, 6.5], rotate=[6, 0, -7]),
            rod("bowsprit", (0, 4.8, 11.5), (.6, 6.2, 18.0), .24, DK), rod("fallen", (-2.0, 4.0, 2.0), (-6.6, .25, 5.6), .22, DK), rod("plank", (3.0, 1.6, 3.5), (6.4, .15, 1.5), .16, PL), rod("plank2", (3.2, .2, -.5), (5.8, .15, -2.8), .16, DK), rod("plank1_tie", (2.5, .3, -.5), (3.4, .2, -.5), .18, DK)]
    rags = []
    for n, x0, x1, y, z, tilt in (("rag1", -4.2, 4.0, 11.0, -2.2, -5), ("rag2", -2.7, 2.7, 7.6, 7.2, 5)):
        pts = [(x0, y+.15), (x1, y+.15), (x1-.6, y-2.2), (x1-1.6, y-.8), (x1-2.6, y-2.9), (0, y-1.0), (x0+2.2, y-2.0), (x0+1.2, y-.6), (x0+.3, y-2.4)]
        rags += [grp(n, [poly("top", [(x0, y-.55), (x1, y-.55), (x1, y+.15), (x0, y+.15)], -.08, .08, "#b9ae90"),
                         *[poly(f"tat{i}", [(a, y-.4-d), (a+.55, y-.45), (a-.45, y-.45)], -.08, .08, "#b9ae90") for i, (a, d) in enumerate(((x0+.7, 1.9), (x0+2.0, 1.0), (x1-2.4, 2.3), (x1-.8, 1.4)))]], at=[0, 0, z], rotate=[0, 0, tilt])]
    ropes = [rod("r1", (.9, 13.6, -2.5), (.5, 6.2, 17.6), .15, ROPE), rod("r2", (.9, 13.6, -2.8), (.3, 8.6, -12.8), .15, ROPE), rod("r3", (.8, 10.2, -2.6), (-3.7, 4.6, -3.8), .15, ROPE), rod("r4", (.8, 10.2, -2.6), (3.75, 4.6, -4.4), .15, ROPE)]
    rails = [rail("r", [(3.0, 8.85, -13.3), (-3.0, 8.85, -13.3)], .7, .1, DK, 1.2)]
    beak = [spl("beak", [[0, 3.4, 11.8, .5], [0, 4.2, 14.2, .24], [0, 5.2, 15.4, .14]], DK)]
    return boat("Sunken ship 30 m: broken wooden wreck with mossy hull, holes and bare ribs, leaning masts, torn sail rags, fallen spar",
                [layer("Wood", "oak", [lower, upper, *wales, *ribs, deck, *castles, *cdecks, *rings, *beak, *rails], condition=["broken", "mossy"]), layer("Wood_spars", "pine", mast+ropes, condition="broken"), layer("Cloth", "canvas", rags, condition="torn")],
                setting=("ruins",), mount="ground")


run(__file__)
