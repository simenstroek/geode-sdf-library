"""Clothes: shirt, coat and sheet 10 rows 1-2. One upper-body base and one trouser base, drawn in decimetres (a skin of cloth round an empty form)."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import numpy as np
from redo18 import Cloth, over_, ovals
from redo43 import U, wall, cutbox
from redo50 import neckline
from people import Tube, bigger, basis
from he01 import R, euler
from redo10 import poly

m_ = dict(mirror="x")
WARM = {"setting": ["home", "shop"]}


def shade(c, f):
    return "#" + "".join(f"{max(0, min(255, int(int(c[i:i+2], 16)*f))):02x}" for i in (1, 3, 5))


# ================================================================ upper body
class Top:
    """Torso, sloping shoulders, two slanting sleeves. S is the height of the shoulders, the hem stands on 0."""
    def __init__(s, C, S=6.6, hw=1.85, ww=1.72, cw=1.95, d=.80, slv="long", r=(.55, .36), end=.9, out=3.05, wall_=.11):
        s.C, s.S, s.d, s.t, s.cw = C, S, d, wall_, cw
        rows = [(-.7, hw, d, .02), ((S-1.6)*.5, ww, d*.96, .02), (S-1.7, cw, d*1.06, .02), (S-.75, cw-.14, d*.90, -.04)]
        s.torso = [*ovals("body", rows, C, .45), spl("shoulder", [(.35, S+.02, -.10, .40), (1.05, S-.16, -.09, .42), (1.66, S-.45, -.07, .45)], C, .30, **m_)]
        s.TU, s.sleeves = {}, []
        if slv:
            for q, sg in (("L", 1), ("R", -1)):
                if slv == "short":
                    p = [(1.55, S-.70, -.04, .56), (2.10, S-1.20, -.02, .60), (2.55, S-1.75, .0, .57), (2.90, end, .03, .55)]
                else:
                    a, b, h = S-.70, end, out
                    p = [(1.60, a, -.05, r[0]*.98), (2.14, a-(a-b)*.17, -.04, r[0]), (2.14+(h-2.14)*.55, a-(a-b)*.58, .0, (r[0]+r[1])/2), (h, b, .10, r[1])]
                s.TU[q] = Tube([(sg*x, y, z, rr) for x, y, z, rr in p]); s.sleeves.append(s.TU[q].shape("sleeve"+q, C, .10))
        s.base = [*s.torso, *s.sleeves]
        s.F = Cloth(s.base); s.fr, s.bk = Cloth.fr, Cloth.bk

    def line(s, n, pts, c=None, w=.05, v=None, lift=.0, m=2, **k):
        """A groove (sewn seam) along the surface."""
        return s.F.line(n, v or s.fr, pts, w, c or shade(s.C, .66), lift, .015, m, mode="sub", **k)

    def seams(s, c=None):
        """Armholes, so that the sleeves read as sleeves."""
        S, out = s.S, []
        if not s.sleeves: return out
        for sg in (1, -1):
            for v, n in ((s.fr, "f"),):
                out.append(s.line(f"arm{n}{sg}", [(sg*1.35, S-.15), (sg*1.66, S-.9), (sg*(s.cw-.22), S-2.05)], c, .055, v))
        return out

    def folds(s, rows):
        """Soft raised folds: (view 'f' or 'b', points, width)."""
        return [s.F.line(f"fold{i}", s.fr if v == "f" else s.bk, p, w, s.C, -w*.76, w*.9, 2, fade=True) for i, (v, p, w) in enumerate(rows)]

    def soft(s):
        S = s.S
        return s.folds([("f", [(-1.6, S-2.1), (-1.0, S-2.9), (-.55, S-3.7)], .15), ("f", [(1.55, 1.9), (.95, 1.5), (.35, 1.45)], .15),
                        ("b", [(1.5, S-2.0), (1.0, S-3.0), (.8, S-4.0)], .16), ("b", [(-1.5, 1.7), (-.7, 1.35), (.1, 1.55)], .16)])

    def band(s, n, y0, y1, c, rise=.045, on=None, x=9, edge=.02, cuts=()):
        return over_(n, on or s.torso, [box("b", [0, (y0+y1)/2, 4.5 if x < 1 else 0], [x*2, y1-y0, 9], c)], rise, c, edge, cuts)

    def patch(s, n, regions, c, rise=.045, on=None, edge=.025):
        return over_(n, on or s.torso, regions, rise, c, edge)

    def plate(s, n, pts, c, rise, back=False, on=None):
        """A convex piece of cloth on the front (or back): corners (x, y) counter-clockwise."""
        z = (-4, -.02) if back else (.02, 4)
        return over_(n, on or s.torso, [poly("p", pts, *z, c)], rise, c, .025)

    def cuffs(s, c, l=.55, grow=.045):
        out = []
        for q, T_ in s.TU.items():
            u = 1-l/T_.len; e = T_.at(1)[:3]; d = T_.dir(1)
            out.append(grp("cuff"+q, [bigger([T_.shape("a", c)], grow, c)[0], rod("keep", e-d*l, e+d*.6, 1.2, c, mode="intersect", blend=.02)]))
        return out

    def ends(s, c):
        return [rod("open"+q, T_.at(1)[:3]-T_.dir(1)*.12, T_.at(1)[:3]+T_.dir(1)*1.4, 1.1, c, mode="sub", blend=.02) for q, T_ in s.TU.items()]

    def outline(s, n, x, y0, y1, w, c=None, v=None):
        """A sewn on pocket as a groove round it."""
        a, b = x-w/2, x+w/2
        return [s.line(n+"s", [(a, y1), (a, (y0+y1)/2), (a, y0)], c, .045, v), s.line(n+"b", [(a, y0), (x, y0-.05), (b, y0)], c, .045, v), s.line(n+"t", [(b, y0), (b, (y0+y1)/2), (b, y1)], c, .045, v)]

    def strap(s, n, pts, w, c, v=None):
        """A strap lying on the cloth."""
        return s.F.line(n, v or s.fr, pts, w, c, .03, .01, 2)

    def button(s, n, x, y, c, ro=.13, lift=.05, back=False):
        o, e = s.F.frame(s.bk if back else s.fr, (x, y), lift)
        return grp(n, [lathe("disc", [0, 0, 0], [[ro*.9, -.06], [ro, .02], [ro*.7, .07]], c, rotate=[90, 0, 0]), ball("eye", [0, 0, .07], [ro*.6, ro*.6, .06], shade(c, .6), mode="sub")], at=o, rotate=e)

    def neck(s, w=.72, front=None, back=None):
        """(points round the neck hole, the cutter)"""
        S = s.S
        rim, cut = neckline(Cloth(s.torso), w, S+.40, S-.55 if front is None else front, S+.05 if back is None else back, -.02, m=5)
        return rim, cut

    def done(s, extra=(), cloth=(), collar=(), neck=None, vee=(), inside=None, hem=(), hollow_neck=True):
        """The garment: cloth with its additions, hollowed and cut; the collar is cut by the same hole."""
        CI = inside or shade(s.C, .72)
        hollow = wall(s.base, s.t, CI)
        cuts = [neck(CI)] if neck else []
        return [grp("body", [grp("cloth", [*s.base, *cloth], blend=.03), *extra, *collar, hollow, *s.ends(CI), *vee, *cuts, *hem, cutbox("hem_cut", s.C, 0, blend=.03)], blend=.02)]


def vee_cut(T, y0, w, c=None, name="vee"):
    """A V opening from (0, y0) to half width w at the shoulders."""
    y1 = T.S+.55
    return {**poly(name, [(-.04, y0), (.04, y0), (w, y1), (-w, y1)], .0, 4, c or shade(T.C, .72)), "mode": "sub", "blend": .02}


def point_collar(T, c, w=.62, front=None, drop=.75, reach=1.22, rise=.075):
    """Turned down collar with two points, and its band round the neck."""
    S = T.S; rim, neck = T.neck(w, front)
    f = S-.45 if front is None else front
    leaf = [(.07, f+.02), (.80, f-drop), (reach-.05, f+.50), (.98, S+.75), (.40, S+.75)]
    shapes = [T.patch("leaves", [poly("r", leaf, .02, 4, c), poly("l", [(-x, y) for x, y in reversed(leaf)], .02, 4, c),
                                 poly("b", [(-1.0, S-.25), (1.0, S-.25), (1.0, S+.8), (-1.0, S+.8)], -4, -.02, c)], c, rise)]
    return shapes, neck


def lapels(T, c, y0, w=1.25, rise=.09, collar_c=None, top_w=1.05):
    """Notched lapels: the lower leaf and, above a notch, the collar."""
    S = T.S; cc = collar_c or c; low_, high_ = [], []
    for sg in (1, -1):
        low = [(.02, y0), (.14, y0), (w, S-.95), (w*.62, S-.55), (.45, S-.55)]
        high = [(.45, S-.40), (top_w, S-.62), (top_w*.95, S+.7), (.45, S+.7)]
        for out, p, col in ((low_, low, c), (high_, high, cc)):
            out.append(poly(f"p{sg}", p if sg > 0 else [(-x, y) for x, y in reversed(p)], .02, 4, col))
    high_.append(poly("back", [(-.95, S-.35), (.95, S-.35), (.95, S+.8), (-.95, S+.8)], -4, -.02, cc))
    return [T.patch("lapels", low_, c, rise), T.patch("fall", high_, cc, rise+.02)]


def flap(T, n, x, y, w, c, rise=.07, tilt=0, h=.34):
    return T.patch(n, [box("f", [x, y, 1.5], [w, h, 3], c, round=.0, rotate=[0, 0, tilt])], c, rise)


def pair(T, n, x, y, w, h, c, rise, tilt=0):
    """The same patch left and right, in one skin."""
    return T.patch(n, [box(f"f{sg}", [sg*x, y, 1.5], [w, h, 3], c, rotate=[0, 0, sg*tilt]) for sg in (1, -1)], c, rise)


def pocket(T, n, x, y0, y1, w, c, rise=.055):
    return T.patch(n, [box("f", [x, (y0+y1)/2, 1.5], [w, y1-y0, 3], c)], c, rise)


def zipper(T, pts, c, w=.085, v=None, lift=.02, n="zip"):
    return T.F.line(n, v or T.fr, pts, w, c, lift, .01, 2)


def layers(name, material, shapes, extra=()):
    return [layer(name, material, U(name, shapes), hollow=True), *extra]


def metal(name, material, shapes, finish=None):
    return layer(name, material, U(name, shapes), finish=finish)


# ================================================================ shirts
@piece("shirt")
def shirt():
    # dress shirt 72 cm long: collar with points, buttoned placket, cuffs, curved tail
    C = "#eef4fa"; T = Top(C, end=.95, hw=1.78, ww=1.66)
    col, neck = point_collar(T, shade(C, 1.06))
    tail = [S("cylinder", f"tail{sg}", [sg*2.0, -.2, 0], [2.3, 9, 1.3], C, axis="z", mode="sub", blend=.03) for sg in (1, -1)]
    seams = [*T.seams(), *[T.line(f"plk{sg}", [(sg*.19, T.S-1.0), (sg*.19, 3.0), (sg*.19, .1)], w=.05) for sg in (1, -1)], *T.outline("pocket", 1.0, 3.55, 4.75, .95)]
    body = T.done(seams, T.soft(), col, neck, hem=tail)
    bt = [T.button(f"b{i}", 0, y, "#8fa2b8", .11, .055) for i, y in enumerate((5.15, 4.2, 3.25, 2.3, 1.35, .45))]
    return "Dress shirt 72 cm: turned collar with points, buttoned placket, breast pocket, long sleeves with cuffs, curved tail", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(C, 1.05), .6), *T.ends(shade(C, .72))])], [metal("Plastic_buttons", "plastic", bt)]), WARM


@piece("long_sleeve_shirt")
def long_sleeve_shirt():
    # long sleeved tee 72 cm: crew band, ribbed cuffs, straight hem, no closure
    C = "#3f8a6b"; T = Top(C, end=.75, r=(.55, .33))
    rim, neck = T.neck(.80, T.S-.55)
    col = [spl("roll", [(*p, .14) for p in [*rim, rim[0]]], shade(C, .78), .02)]
    body = T.done([*T.seams(), T.line("hemline", [(-1.6, .3), (0, .3), (1.6, .3)]), T.line("hemline_b", [(-1.6, .3), (0, .3), (1.6, .3)], v=T.bk)], T.soft(), col, neck)
    return "Long sleeved T-shirt 72 cm: ribbed crew neck, ribbed cuffs, plain body", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(C, .78), .45), *T.ends(shade(C, .65))])]), WARM


@piece("polo_shirt")
def polo_shirt():
    # polo 72 cm: soft flat collar, two button placket, short banded sleeves
    C = "#3d6db5"; T = Top(C, slv="short", end=3.9)
    col, neck = point_collar(T, shade(C, .80), w=.64, drop=.55, reach=1.20, rise=.08)
    seams = [*T.seams(), *[T.line(f"plk{sg}", [(sg*.22, T.S-.9), (sg*.22, T.S-1.5), (sg*.22, T.S-2.0)], w=.04) for sg in (1, -1)]]
    body = T.done([*seams, T.line("plk_end", [(-.22, T.S-2.0), (0, T.S-2.02), (.22, T.S-2.0)], w=.05)], T.soft(), col, neck)
    bt = [T.button(f"b{i}", 0, y, "#eee9dc", .11, .055) for i, y in enumerate((T.S-.95, T.S-1.6))]
    return "Polo shirt 72 cm: flat knitted collar, short two-button placket, short sleeves with ribbed bands", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(C, .80), .34), *T.ends(shade(C, .65))])], [metal("Plastic_buttons", "plastic", bt)]), WARM


@piece("tank_top")
def tank_top():
    # tank top 68 cm: narrow straps, deep scoop neck and armholes, bound edges
    C = "#e8e4da"; S_ = 6.6; T = Top(C, slv=None, hw=1.72, ww=1.50, cw=1.72, d=.74)
    holes = [S("cylinder", f"armhole{sg}", [sg*2.45, 5.75, 0], [2*1.25, 8, 2*1.75], C, axis="z", mode="sub", blend=.03) for sg in (1, -1)]
    rim, neck = T.neck(.88, 4.85, 5.5)
    # bindings: the same holes a little wider, cut from a raised skin
    def bind(n, hole): return grp(n, [grp("where", hole), {**grp("skin", bigger(T.torso, .045, shade(C, .86))), "mode": "intersect", "blend": .02}])
    wide = [S("cylinder", f"a{sg}", [sg*2.45, 5.75, 0], [2*1.42, 8, 2*1.92], shade(C, .86), axis="z") for sg in (1, -1)]
    nk = neck(shade(C, .86), .17)
    edge = [bind("bind_arms", wide), bind("bind_neck", [{**x, "mode": "add"} for x in nk["children"]])]
    ribs = T.folds([("f", [(-1.2, 2.2), (-.5, 1.75), (.6, 1.8)], .14), ("f", [(1.2, 1.5), (.6, 1.05), (-.4, 1.1)], .14), ("b", [(-1.2, 1.9), (0, 1.4), (1.2, 1.8)], .14)])
    body = T.done(edge, ribs, neck=neck, hem=holes)
    return "Tank top 68 cm: two shoulder straps, deep scoop neck and armholes with bound edges, soft gathers at the waist", layers("Cotton", "cotton", body), WARM


@piece("hawaiian_shirt")
def hawaiian_shirt():
    # camp shirt 72 cm: open collar, wide short sleeves, big flowers and leaves
    C, FL, LF = "#1f8f98", "#f0705a", "#f4d77a"; T = Top(C, slv="short", end=3.75, hw=1.98, ww=1.9, cw=2.02)
    rim, neck = T.neck(.66)
    col = [*lapels(T, shade(C, 1.18), T.S-1.85, w=1.15, rise=.07, top_w=1.05)]
    petals, hearts, leaves = [], [], []
    for i, (x, y, b) in enumerate(((-1.15, 4.5, 0), (1.05, 2.9, 0), (-.85, 1.35, 0), (1.2, .7, 0), (.9, 4.4, 1), (-1.0, 2.7, 1), (.6, 1.2, 1))):
        petals += [S("cylinder", f"p{i}_{j}", [x+.27*cs(72*j+i*25), y+.27*sn(72*j+i*25), -1.5 if b else 1.5], [.36, 3, .36], FL, axis="z") for j in range(5)]
        hearts.append(S("cylinder", f"h{i}", [x, y, -1.5 if b else 1.5], [.22, 3, .22], LF, axis="z"))
    for i, (x, y, a, b) in enumerate(((-.55, 3.55, 35, 0), (.6, 4.1, -40, 0), (1.35, 1.75, 30, 0), (-1.45, 2.4, -25, 0), (-.15, .6, 70, 0), (0, 4.0, 40, 1), (-1.1, 4.6, -30, 1), (1.1, 2.6, 25, 1), (-.6, .8, -50, 1))):
        leaves.append(box(f"leaf{i}", [x, y, -1.5 if b else 1.5], [.85, .28, 3], "#a6d37c", rotate=[0, 0, a]))
    prints = [T.patch("leaves", leaves, "#a6d37c", .022), T.patch("petals", petals, FL, .035), T.patch("hearts", hearts, LF, .06)]
    pl = T.line("front", [(.16, T.S-1.85), (.16, 2.0), (.16, .1)])
    body = T.done([*prints, pl, *T.seams()], T.soft()[1:3], col, neck, vee=[vee_cut(T, T.S-1.75, .62)])
    bt = [T.button(f"b{i}", 0, y, "#f3e9d2", .12, .05) for i, y in enumerate((4.3, 3.1, 1.9, .75))]
    return "Hawaiian shirt 72 cm: open camp collar, short wide sleeves, buttons, big flowers and leaves", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(C, 1.12), .22, .03), *T.ends(shade(C, .7))])], [metal("Plastic_buttons", "plastic", bt)]), WARM


@piece("flannel_shirt")
def flannel_shirt():
    # flannel shirt 74 cm: red and dark check, two flap pockets
    C, D, L_ = "#b3433b", "#53282c", "#ecd9b4"; T = Top(C, end=.95, r=(.58, .39), hw=1.85, ww=1.75)
    col, neck = point_collar(T, shade(C, .9), drop=.6)
    bands = [box("h", [0, 3.0, 0], [9, .46, 9], D, repeat=lin(1, 5, 1, 0, 1.15, 0)), box("v", [0, 3.6, 0], [.46, 9, 9], D, repeat=lin(4, 1, 1, 1.15, 0, 0))]
    thin = [box("h", [0, 3.55, 0], [9, .08, 9], L_, repeat=lin(1, 5, 1, 0, 1.15, 0)), box("v", [0, 3.6, 0], [.08, 9, 9], L_, repeat=lin(3, 1, 1, 1.15, 0, 0))]
    rings = [put_(f"r{q}{i}", t.at(u)[:3], t.dir(u), .42, D) for q, t in T.TU.items() for i, u in enumerate((.35, .6, .82))]
    stripes = [over_("check", T.base, [*bands, *rings], .02, D, .006), over_("lines", T.torso, thin, .034, L_, .006)]
    pk = [pair(T, "flaps", .98, 4.72, 1.03, .34, shade(D, 1.1), .08), *T.outline("pocketR", .98, 3.55, 4.75, .95, L_), *T.outline("pocketL", -.98, 3.55, 4.75, .95, L_)]
    pl = T.line("front", [(.18, T.S-1.0), (.18, 3.0), (.18, .1)], D, .06)
    tail = [S("cylinder", f"tail{sg}", [sg*2.0, -.25, 0], [2.3, 9, 1.2], C, axis="z", mode="sub", blend=.03) for sg in (1, -1)]
    body = T.done([*stripes, pl, *pk, *T.seams(D)], T.soft(), col, neck, hem=tail)
    bt = [T.button(f"b{i}", 0, y, "#efe6d0", .11, .065) for i, y in enumerate((5.15, 4.2, 3.25, 2.3, 1.35, .45))]
    bt += [T.button(f"p{sg}", sg*.98, 4.66, "#efe6d0", .10, .09) for sg in (1, -1)]
    return "Flannel shirt 74 cm: red check, pointed collar, buttoned front, two chest pockets with flaps", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(D, 1.15), .55), *T.ends(shade(C, .65))])], [metal("Plastic_buttons", "plastic", bt)]), WARM


def put_(n, at, d, w, c):
    """A flat slice square to direction d, for a band round a sleeve."""
    return box(n, [float(v) for v in at], [2.4, w, 2.4], c, rotate=euler(basis_y(d)))


def basis_y(d):
    d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1)); x /= np.linalg.norm(x)
    return np.column_stack([x, d, np.cross(x, d)])


# ================================================================ cardigan, jackets, coats
@piece("cardigan")
def cardigan():
    # cardigan 70 cm: deep V with a thick button band, ribbed hem and cuffs, two patch pockets
    C = "#d09a3c"; T = Top(C, end=1.0, r=(.63, .40), hw=1.95, ww=1.95, cw=2.05, d=.82, wall_=.14)
    y0 = 3.2
    band = [spl("band_"+n, [(sg*x, y, float(T.F.at(T.fr, [(sg*x, y)])[0][0, 2])+.02, .17) for x, y in pts], shade(C, .84), .04) for sg, n in ((1, "R"), (-1, "L")) for pts in [[(.06, y0), (.30, 4.3), (.55, 5.4), (.72, 6.3), (.72, 6.85)]]]
    band.append(spl("band_neck", [(.72, 6.85, .0, .16), (.55, 6.95, -.55, .16), (0, 6.95, -.70, .16), (-.55, 6.95, -.55, .16), (-.72, 6.85, .0, .16)], shade(C, .84), .04))
    pl = T.band("placket", 0, y0+.1, shade(C, .84), .06, x=.20)
    def ribbed(n, y0_, y1_): return T.band(n, y0_, y1_, shade(C, .84), .05, cuts=[grp("ribs", [box("rib", [0, (y0_+y1_)/2, 0], [.07, y1_-y0_+.1, 9], shade(C, .7), repeat=lin(17, 1, 1, .24, 0, 0))], mode="sub", blend=.03)])
    pk = [pair(T, "pockets", 1.05, 1.6, 1.15, 1.3, shade(C, .97), .07), T.strap("weltR", [(.5, 2.22), (1.05, 2.22), (1.6, 2.22)], .13, shade(C, .8)), T.strap("weltL", [(-.5, 2.22), (-1.05, 2.22), (-1.6, 2.22)], .13, shade(C, .8))]
    # knit: a few bold ribs down the front and back
    knit = [T.F.line(f"knit{sg}{x}{n}", v, [(sg*x, .8), (sg*x, 2.8), (sg*x, 4.2 if x < 1 else 5.4)], .09, shade(C, .86), .012, .02, 3, mode="sub") for v, n in ((T.fr, "f"), (T.bk, "b")) for x in (1.0,) for sg in (1, -1)]
    body = T.done([ribbed("hem_rib", 0, .65), *knit, *pk, pl, *T.seams()], T.folds([("b", [(-1.5, 2.0), (0, 1.5), (1.4, 2.1)], .16)]), vee=[vee_cut(T, y0, .72)], neck=T.neck(.72)[1])
    bt = [T.button(f"b{i}", 0, y, "#6b4a2c", .16, .075) for i, y in enumerate((2.9, 2.1, 1.3, .45))]
    return "Knitted cardigan 70 cm: deep V with thick button band, ribbed hem and cuffs, two patch pockets", layers("Wool", "wool", [*body, grp("bands", band), grp("cuffs", [*T.cuffs(shade(C, .84), .7, .05), *T.ends(shade(C, .65))])], [metal("Wood_buttons", "lumber", bt)]), WARM


@piece("coat")
def coat():
    # wool overcoat 1.02 m: notched lapels, three buttons, flap pockets, knee length
    C = "#8d6842"; T = Top(C, S=9.7, hw=2.12, ww=1.80, cw=2.05, d=.90, r=(.63, .45), end=3.7, out=3.05, wall_=.15)
    y0 = 6.2
    col = lapels(T, shade(C, 1.13), y0, w=1.35, rise=.10, top_w=1.12)
    pk = [pair(T, "flaps", 1.22, 3.75, 1.20, .42, shade(C, 1.10), .09)]
    welt = flap(T, "welt", 1.05, 7.45, .85, shade(C, 1.12), .06, tilt=8, h=.2)
    front = [T.line("front", [(-.22, y0), (-.22, 3.0), (-.22, .1)], w=.07), T.line("vent", [(0, 2.6), (0, 1.3), (0, .1)], v=T.bk, w=.07), T.line("back", [(0, 8.9), (0, 6.0), (0, 2.8)], v=T.bk)]
    soft = T.folds([("f", [(-1.2, 2.9), (-1.35, 1.7), (-1.55, .4)], .17), ("f", [(1.1, 2.9), (1.25, 1.7), (1.4, .4)], .17)])
    body = T.done([*pk, welt, *front, *T.seams()], soft, col, T.neck(.68, 9.2)[1], vee=[vee_cut(T, y0, .68, "#5c432b")], inside="#5c432b")
    bt = [T.button(f"b{i}", .05, y, "#3a2a1c", .17, .05) for i, y in enumerate((5.9, 4.75, 3.6))]
    cbt = []
    for q, t in T.TU.items():
        sg = 1 if q == "L" else -1
        for i, u in enumerate((.90, .94)):
            p, n = t.on(u, sg*75, .0); cbt.append(ball(f"cb{q}{i}", [float(v) for v in p], [.17, .17, .17], "#3a2a1c"))
    return "Wool overcoat 1 m: notched lapels, three buttons, two flap pockets, breast welt, long sleeves, back vent", layers("Wool", "wool", body, [metal("Plastic_buttons", "plastic", [*bt, *cbt])]), WARM


@piece("trench_coat")
def trench_coat():
    # trench coat 1.05 m: double breasted, belt and buckle, epaulettes, storm flap, flared skirt
    C = "#c59c5e"; T = Top(C, S=9.9, hw=2.55, ww=1.55, cw=2.02, d=.88, r=(.60, .42), end=3.9, out=3.15, wall_=.15)
    y0 = 7.0
    col = lapels(T, shade(C, 1.08), y0, w=1.65, rise=.11, top_w=1.35)
    storm = [T.line("storm", [(-1.85, 7.9), (-1.2, 7.45), (-.55, 8.1)], w=.07), T.line("cape", [(-1.8, 8.0), (0, 7.5), (1.8, 8.0)], w=.07, v=T.bk)]
    belt = T.band("belt", 4.55, 5.15, shade(C, .80), .13)
    ep = [T.strap(f"epaulette{sg}", [(sg*.9, 9.95), (sg*1.35, 9.75), (sg*1.75, 9.5)], .24, shade(C, .78)) for sg in (1, -1)]
    pk = [T.line(f"pocket{sg}", [(sg*1.15, 3.7), (sg*1.45, 3.1), (sg*1.7, 2.55)], w=.14) for sg in (1, -1)]
    pleats = [T.line(f"pleat{x}{n}", [(x*.55, 4.4), (x*.82, 2.4), (x, .15)], w=.09, v=v) for n, v, xs in (("f", T.fr, (-.35,)), ("b", T.bk, (0,))) for x in xs]
    z = float(T.F.at(T.fr, [(0, 4.85)])[0][0, 2])+.15
    buckle = grp("buckle", [box("frame", [0, 4.85, z], [.95, .85, .2], "#5a3d28", round=.3), box("hole", [0, 4.85, z], [.6, .52, .6], "#5a3d28", mode="sub")])
    tail = spl("belt_end", [(.3, 4.8, z-.02, .14), (.62, 4.2, z+.08, .14), (.82, 3.35, z+.02, .14)], shade(C, .80), .02)
    body = T.done([*storm, *pk, *pleats, belt, *ep, *T.seams()], T.folds([("f", [(1.0, 3.9), (1.3, 2.3), (1.7, .5)], .18)]), col, T.neck(.68, 9.4)[1], vee=[vee_cut(T, y0, .66, "#8a6a40")], inside="#8a6a40")
    bt = [T.button(f"b{sg}{i}", sg*.62, y, "#3f2c1d", .18, .15 if y == 4.85 else .06) for sg in (1, -1) for i, y in enumerate((6.6, 5.75, 3.9))]
    straps = [grp("strap"+q, [bigger([t.shape("a", C)], .11, shade(C, .80))[0], rod("keep", t.at(.87)[:3], t.at(.87)[:3]+t.dir(.87)*.38, 1.2, C, mode="intersect", blend=.02)]) for q, t in T.TU.items()]
    return "Trench coat 1.05 m: double breasted with wide lapels, storm flap, epaulettes, belt with buckle, sleeve straps, flared skirt", layers("Cotton", "cotton", [*body, grp("straps", [*straps, *T.ends("#8a6a40")]), tail], [metal("Plastic_buttons", "plastic", [*bt, buckle])]), WARM


@piece("fur_coat")
def fur_coat():
    # fur coat 85 cm: bulky soft body, tufts at collar, cuffs and hem
    C, L_, D = "#a5784f", "#cfa97e", "#6e4a30"; T = Top(C, S=8.0, hw=2.35, ww=2.15, cw=2.25, d=1.10, r=(.82, .68), end=2.6, out=3.35, wall_=.18)
    y0 = 4.6
    tuft = lambda n, x, y, z, d, c: ball(n, [x, y, z], [d*1.15, d*1.3, d*.8], c, blend=.22)
    collar = [tuft(f"col{sg}{i}", sg*x, y, float(T.F.at(T.fr, [(sg*x, y)])[0][0, 2])+.02, d, L_) for sg in (1, -1) for i, (x, y, d) in enumerate(((.25, 5.0, .5), (.55, 5.7, .75), (.85, 6.5, .95), (1.05, 7.35, 1.0), (.85, 8.1, .9)))]
    collar += [tuft(f"nape{i}", x, 8.35, -.7, .95, L_) for i, x in enumerate((-.55, 0, .55))]
    hem = [tuft(f"hem{i}", 2.02*sn(a), .42, .98*cs(a), .80, shade(C, 1.15)) for i, a in enumerate(range(0, 360, 30))]
    cuffs = [grp("cuff"+q, [tuft(f"c{i}", float(e[0])+.55*sn(a), float(e[1])+.15, float(e[2])+.55*cs(a), .66, L_) for i, a in enumerate(range(0, 360, 60))]) for q, e in ((q, t.at(.95)[:3]) for q, t in T.TU.items())]
    front = [T.line("front", [(0, y0), (0, 2.4), (0, .5)], D, .14)]
    body = T.done(front, [], vee=[vee_cut(T, y0, .7, D)], neck=T.neck(.68, 7.6)[1], inside=D)
    return "Fur coat 85 cm: thick soft body, big tufted collar, tufted cuffs and hem", layers("Fur", "fur", [*body, grp("tufts", [grp("collar_fur", collar), grp("hem_fur", hem), *cuffs])]), WARM


@piece("leather_jacket")
def leather_jacket():
    # biker jacket 64 cm: wide lapels, slanting zip, zip pockets, epaulettes, belted hem
    C, ST = "#34302f", "#cfd3d8"; T = Top(C, S=6.2, hw=1.80, ww=1.70, cw=2.02, d=.86, r=(.62, .38), end=.55, out=3.05, wall_=.12)
    y0 = 3.0
    col = lapels(T, shade(C, 1.45), y0, w=1.62, rise=.11, top_w=1.35)
    belt = T.band("belt", .05, .75, shade(C, 1.3), .08)
    ep = [T.strap(f"epaulette{sg}", [(sg*.95, 6.45), (sg*1.3, 6.3), (sg*1.65, 6.08)], .2, shade(C, 1.6)) for sg in (1, -1)]
    fl = T.strap("coin_flap", [(.6, 2.15), (1.0, 2.15), (1.4, 2.15)], .15, shade(C, 1.5))
    z = [zipper(T, [(.05, y0+.1), (-.22, 2.0), (-.40, 1.0), (-.45, .15)], ST, .085, n="main"),
         zipper(T, [(.55, 3.2), (1.1, 3.65), (1.65, 4.1)], ST, .07, n="chest"), zipper(T, [(-1.0, 2.6), (-1.18, 1.95), (-1.35, 1.3)], ST, .07, n="sideL"), zipper(T, [(1.25, 1.55), (1.4, 1.2), (1.55, .95)], ST, .07, n="sideR")]
    zb = [T.button(f"snap{i}", x, y, ST, .11, .13) for i, (x, y) in enumerate(((-.95, 4.75), (.95, 4.75), (1.0, 1.9)))]
    zz = float(T.F.at(T.fr, [(-.45, .4)])[0][0, 2])+.10
    zb.append(grp("buckle", [box("frame", [-.45, .40, zz], [.62, .55, .18], ST, round=.3), box("hole", [-.45, .40, zz], [.36, .30, .6], ST, mode="sub")]))
    zb.append(box("pull", [.62, 3.02, float(T.F.at(T.fr, [(.55, 3.15)])[0][0, 2])+.05], [.16, .42, .10], ST, rotate=[0, 0, 40], round=.3))
    creases = T.folds([("f", [(-1.6, 3.9), (-1.1, 3.5), (-.6, 3.55)], .13)])
    body = T.done([belt, *ep, fl, *T.seams(shade(C, 2.0))], creases, col, T.neck(.68)[1], vee=[vee_cut(T, y0+.3, .62, "#201c1b")], inside="#201c1b")
    return "Black leather biker jacket 64 cm: wide notched lapels with snaps, slanting zip, zipped pockets, epaulettes, belted hem", layers("Leather", "leather", [*body, grp("cuffs", [*T.cuffs(shade(C, 1.3), .5), *T.ends("#201c1b")])], [metal("Steel_zip", "steel", [*z, *zb])]), WARM


@piece("denim_jacket")
def denim_jacket():
    # denim jacket 63 cm: point collar, yoke, two flap chest pockets, V seams, waistband, brass buttons
    C, TH = "#4f7bb0", "#e0a552"; T = Top(C, S=6.1, hw=1.82, ww=1.80, cw=2.0, d=.84, r=(.60, .38), end=.55, out=3.0, wall_=.12)
    col, neck = point_collar(T, shade(C, 1.15), w=.68, drop=.8, reach=1.4, rise=.09)
    belt = T.band("waistband", .0, .68, shade(C, 1.14), .07)
    pk = [T.patch("flaps", [s_ for sg in (1, -1) for s_ in (box(f"f{sg}", [sg*1.08, 4.05, 1.5], [1.05, .34, 3], shade(C, 1.18)), poly(f"p{sg}", [(sg*1.08-.52, 3.9), (sg*1.08, 3.6), (sg*1.08+.52, 3.9)], .02, 3, shade(C, 1.18)))], shade(C, 1.18), .09)]
    st = []
    g = lambda n, p, v=None: T.F.line(n, v or T.fr, p, .065, TH, .048, .006, 2)
    for sg in (1, -1):
        st += [g(f"plk{sg}", [(sg*.20, 5.1), (sg*.20, 3.0), (sg*.20, .75)]), g(f"yoke{sg}", [(sg*.24, 4.45), (sg*1.0, 4.45), (sg*1.75, 4.5)]), g(f"v_out{sg}", [(sg*1.58, 3.75), (sg*1.42, 2.3), (sg*1.30, .75)]), g(f"v_in{sg}", [(sg*.60, 3.55), (sg*.72, 2.3), (sg*.82, .75)]),
               g(f"yoke_b{sg}", [(0, 4.6), (sg*.9, 4.6), (sg*1.75, 4.65)], T.bk), ]
    body = T.done([belt, *pk, *st, *T.seams(shade(C, .6))], [], col, neck)
    bt = [T.button(f"b{i}", 0, y, "#c99a4a", .14, .075) for i, y in enumerate((4.95, 4.0, 3.05, 2.1, 1.2, .35))]
    bt += [T.button(f"p{sg}", sg*1.08, 3.85, "#c99a4a", .12, .11) for sg in (1, -1)]
    return "Denim jacket 63 cm: pointed collar, yoke seams, two chest pockets with pointed flaps, waistband, brass buttons, ochre stitching", layers("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(shade(C, 1.14), .5), *T.ends(shade(C, .65))])], [metal("Brass_buttons", "brass", bt)]), WARM


def hood(S_, c, inside, up=True):
    """A hood standing up behind the face opening."""
    cy = S_+1.05
    return grp("hood", [ball("crown", [0, cy, -.35], [2.15, 2.35, 2.05], c, blend=0), spl("nape", [(0, S_-.1, -.55, .72), (0, S_+.6, -.55, .85)], c, .25),
                        ball("hollow", [0, cy-.05, -.22], [1.75, 1.95, 1.75], inside, mode="sub"), S("cylinder", "face", [0, cy-.12, .9], [1.62, 2.0, 1.95], inside, axis="z", mode="sub", blend=.04),
                        S("cylinder", "neck_in", [0, S_+.1, -.15], [1.25, 1.2, 1.1], inside, mode="sub")])


def hood_edge(S_, c, r):
    cy = S_+1.05
    pts = [(.84*math.sin(a), cy-.12+1.0*math.cos(a), .50+.12*math.cos(a), r) for a in np.radians(np.linspace(-140, 140, 9))]
    return spl("hood_edge", pts, c, .05)


@piece("winter_jacket")
def winter_jacket():
    # quilted parka 80 cm with a fur edged hood: wide quilted bands, big flap pockets, storm placket
    C, F_, ST = "#4c6356", "#c8ab82", "#c6c9cd"; T = Top(C, S=7.4, hw=2.10, ww=2.02, cw=2.20, d=1.05, r=(.78, .56), end=1.6, out=3.2, wall_=.16)
    ys = (1.15, 2.35, 3.55, 4.75, 5.9)
    quilt = [box(f"q{i}", [0, y, 0], [9, .10, 9], shade(C, .62), mode="seam", blend=.14) for i, y in enumerate(ys)]
    for q, t in T.TU.items():
        quilt += [grp(f"aq{q}{i}", [box("cut", [float(v) for v in t.at(u)[:3]], [1.9, .08, 2.4], shade(C, .62), rotate=euler(basis_y(t.dir(u))))], mode="seam", blend=.13) for i, u in enumerate((.3, .5, .7, .87))]
    pl = T.band("placket", .1, T.S-.35, shade(C, .86), .12, x=.26)
    pk = [pair(T, "pockets", 1.22, 1.52, 1.25, 1.85, shade(C, 1.10), .14), pair(T, "flaps", 1.22, 2.55, 1.35, .42, shade(C, 1.22), .20)]
    body = T.done([*quilt, pl, *pk], [], neck=T.neck(.70)[1])
    hd = [hood(T.S, C, "#35453c"), hood_edge(T.S, F_, .27)]
    cf = grp("cuffs", [*T.cuffs("#2e3a34", .4, .02), *T.ends("#2e3a34")])
    bt = [T.button(f"s{i}", .02, y, ST, .12, .13) for i, y in enumerate((6.3, 4.9, 3.5, 2.1, .7))] + [T.button(f"p{sg}", sg*1.22, 2.5, ST, .11, .22) for sg in (1, -1)]
    return "Quilted winter jacket 85 cm: hood with fur edge, wide padded bands, two big flap pockets, snap placket, knit cuffs", [layer("Synthetic", "synthetic", U("Jacket", [*body, hd[0], cf]), hollow=True), layer("Fur_hood", "fur", U("Fur", [hd[1]])), metal("Steel_snaps", "steel", bt)], WARM


@piece("windbreaker")
def windbreaker():
    # thin shell jacket 70 cm: two colours, hood lying back, full zip, gathered cuffs and hem
    C, N, ST = "#e2603a", "#28486b", "#e8ebee"; T = Top(C, S=6.7, hw=1.90, ww=1.92, cw=2.04, d=.82, r=(.66, .38), end=.85, out=3.05, wall_=.11)
    yoke = over_("yoke", T.base, [poly("v", [(0, 4.1), (4, 5.2), (4, 9), (-4, 9), (-4, 5.2)], -4, 4, N)], .03, N, .012)
    hem = T.band("hem_band", .0, .55, N, .02)
    z = [zipper(T, [(0, .1), (0, 2.5), (0, 4.5), (0, 6.2)], ST, .09, lift=.05)]
    z += [zipper(T, [(sg*.95, 1.35), (sg*1.15, 2.0), (sg*1.35, 2.65)], ST, .065, lift=.03, n=f"side{sg}") for sg in (1, -1)]
    z.append(box("pull", [0, 5.95, float(T.F.at(T.fr, [(0, 5.95)])[0][0, 2])+.14], [.18, .45, .10], ST, round=.3))
    soft = T.folds([("f", [(-1.6, 3.4), (-1.0, 2.9), (-.35, 3.0)], .11)])
    body = T.done([yoke, hem, *T.seams()], soft, neck=T.neck(.66)[1])
    stand = spl("stand", [(.08, 6.45, .62, .17), (.66, 6.75, .34, .19), (.72, 7.0, -.25, .2), (0, 7.1, -.62, .2), (-.72, 7.0, -.25, .2), (-.66, 6.75, .34, .19), (-.08, 6.45, .62, .17)], N, .05)
    hd = [grp("hood_down", [spl("fold", [(-1.05, 6.9, -.55, .28), (-.75, 6.4, -1.0, .45), (0, 5.9, -1.15, .62), (.75, 6.4, -1.0, .45), (1.05, 6.9, -.55, .28)], C, .15), spl("lip", [(-.95, 7.12, -.62, .14), (0, 6.75, -1.45, .16), (.95, 7.12, -.62, .14)], N, .06)], blend=.06), stand]
    cf = grp("cuffs", [*T.cuffs(N, .42, .02), *T.ends(shade(N, .6))])
    return "Windbreaker 70 cm: thin two colour shell, stand collar with the hood lying on the back, full zip, zipped pockets, gathered cuffs and hem", [layer("Synthetic", "synthetic", U("Jacket", [*body, *hd, cf]), hollow=True), metal("Plastic_zip", "plastic", z)], WARM


# ================================================================ trousers
class Legs:
    """Hips, seat and two legs, standing on y = 0. rows: (y, x, z, r) down one leg from the crotch."""
    def __init__(s, C, rows, top=9.9, hip=1.0, wall_=.12):
        s.C, s.top, s.t = C, top, wall_
        h = [(10.6, 1.55*hip, .92, .02), (9.7, 1.60*hip, .96, .0), (8.9, 1.84*hip, 1.08, -.04), (8.1, 1.92*hip, 1.12, -.06)]
        s.P = {"L": [(x, y, z+(.05 if y < 5 else 0), r) for y, x, z, r in rows], "R": [(-x, y, z-(.05 if y < 5 else 0), r) for y, x, z, r in rows]}
        s.hip = ovals("hip", h, C, .45); s.legs = [spl("leg"+q, s.P[q], C, .18) for q in "LR"]; s.seat = [ball("seat", [.80*hip, 8.35, -.58], [1.55*hip, 1.85, 1.30], C, blend=.35, **m_)]
        s.base = [*s.hip, *s.legs, *s.seat]; s.F = Cloth(s.base); s.TU = {q: Tube(p) for q, p in s.P.items()}

    def line(s, n, pts, c=None, w=.055, v=None, **k):
        return s.F.line(n, v or s.F.fr, pts, w, c or shade(s.C, .66), .004, .015, 2, mode="sub", **k)

    def side(s, sg): return s.F.rt if sg > 0 else s.F.lt

    def inseams(s):
        return [s.line(f"side{sg}", [(-.05, 9.4), (0, 6.5), (0, .7)], v=s.side(sg), w=.05) for sg in (1, -1)]

    def folds(s, rows):
        return [s.F.line(f"fold{i}", s.F.fr if v == "f" else s.F.bk, p, w, s.C, -w*.68, w, 2, fade=True) for i, (v, p, w) in enumerate(rows)]

    def soft(s):
        return s.folds([("f", [(.15, 7.55), (.75, 7.95), (1.45, 8.1)], .13), ("f", [(-.18, 7.45), (-.8, 7.8), (-1.45, 7.85)], .13)])

    def band(s, n, y0, y1, c, rise, on=None, cuts=(), edge=.025):
        return over_(n, on or s.hip, [box("b", [0, (y0+y1)/2, 0], [9, y1-y0, 9], c)], rise, c, edge, cuts)

    def done(s, extra=(), cloth=(), hem=.0, inside=None):
        CI = inside or shade(s.C, .72)
        return grp("body", [grp("cloth", [*s.base, *cloth], blend=.03), *extra, wall(s.base, s.t, CI),
                            box("top_cut", [0, s.top+5, 0], [20, 10, 20], CI, mode="sub", blend=.035), cutbox("hem_cut", s.C, hem, blend=.03)], blend=.02)


def fly(L_, c=None):
    return [L_.line("fly", [(0, 9.3), (0, 8.4), (0, 7.55)], c, .06), L_.line("fly_j", [(.42, 9.3), (.40, 8.4), (.05, 7.95)], c, .045)]


def loops(L_, c, y):
    out = []
    for i, a in enumerate((35, -35, 100, -100, 180)):
        o, e = Cloth(bigger(L_.hip, .06)).frame(Cloth.az((0, 0)), (a, y), .02); e = [0, e[1] if abs(e[0]) < 90 else 180-e[1], 0]
        out.append(box(f"loop{i}", o, [.22, .62, .18], c, rotate=e, round=.3))
    return out


@piece("sweatpants")
def sweatpants():
    # grey jogging trousers 1 m: drawstring, gathered waist, wide thighs tapering into ribbed ankle cuffs
    C, CD, CO = "#b9bfc9", "#969daa", "#f7f3e8"
    L_ = Legs(C, [(8.2, .98, -.03, 1.0), (6.6, 1.10, .02, .92), (4.6, 1.20, .08, .80), (2.6, 1.28, .05, .76), (1.35, 1.32, .06, .68), (.55, 1.32, .06, .50), (-.5, 1.32, .06, .48)])
    rib = lambda n, on, y0, y1, rise, num: L_.band(n, y0, y1, CD, rise, on, cuts=[grp("ribs", [box("rib", [0, (y0+y1)/2, 0], [.07, y1-y0+.2, 9], shade(CD, .8), repeat=lin(num, 1, 1, .2, 0, 0))], mode="sub", blend=.03)])
    ext = [rib("waist", L_.hip, 9.2, 9.9, .07, 19), rib("ankles", L_.legs, 0, .85, .06, 17)]
    pk = [L_.line(f"pocket{sg}", [(sg*1.02, 9.2), (sg*1.40, 8.5), (sg*1.72, 7.75)], CD, .09) for sg in (1, -1)]
    fold = L_.soft() + L_.folds([("f", [(.75, 1.75), (1.25, 1.50), (1.85, 1.72)], .16), ("f", [(-.7, 1.85), (-1.3, 1.55), (-1.9, 1.7)], .16)])
    body = L_.done([*ext, *pk, *L_.inseams(), L_.line("seat", [(0, 9.1), (0, 8.2), (0, 7.4)], v=L_.F.bk)], fold)
    kz = float(Cloth(bigger(L_.hip, .07)).at(Cloth.fr, [(0, 9.45)])[0][0, 2])
    cord = [spl(f"cord{sg}", [(sg*.20, 9.5, kz-.02, .09), (sg*.02, 9.35, kz+.10, .09), (sg*.26, 8.6, kz+.16, .09), (sg*.30, 7.7+.25*(sg > 0), kz+.18, .09)], CO, .02) for sg in (1, -1)]
    cord += [ball("knot", [0, 9.36, kz+.10], [.32, .24, .22], CO)] + [ball(f"tip{sg}", [sg*.30, 7.62+.25*(sg > 0), kz+.18], [.22, .34, .22], CO) for sg in (1, -1)]
    return "Grey sweatpants 1 m: ribbed waist with a tied drawstring, side pockets, legs tapering into ribbed ankle cuffs", layers("Cotton", "cotton", [body, *cord]), WARM


@piece("leggings")
def leggings():
    # leggings 92 cm: skin tight from a wide waistband to the ankle
    C = "#6a3f78"
    L_ = Legs(C, [(8.2, .86, -.03, .90), (6.8, .93, .0, .76), (4.9, .96, .06, .48), (3.9, .99, -.02, .54), (2.6, 1.04, -.04, .44), (.8, 1.14, .02, .28), (-.3, 1.17, .03, .28)], hip=.90, wall_=.10)
    band = L_.band("waistband", 8.9, 9.9, shade(C, .82), .055)
    seams = [L_.line("front", [(0, 8.8), (0, 8.1), (0, 7.5)]), L_.line("seat", [(0, 8.8), (0, 8.1), (0, 7.4)], v=L_.F.bk)]
    seams += [L_.line(f"panel{sg}", [(sg*1.7, 8.4), (sg*1.45, 6.2), (sg*1.35, 4.2)], shade(C, 1.5), .07) for sg in (1, -1)]
    body = L_.done([band, *seams, L_.line("band_line", [(-1.5, 8.9), (0, 8.75), (1.5, 8.9)], w=.07), L_.line("band_line_b", [(-1.5, 8.9), (0, 8.75), (1.5, 8.9)], v=L_.F.bk, w=.07)], [])
    return "Leggings 92 cm: skin tight stretch cloth, wide smooth waistband, shaped to thigh, knee, calf and ankle", layers("Synthetic", "synthetic", [body]), WARM


@piece("cargo_pants")
def cargo_pants():
    # cargo trousers 1.02 m: straight wide legs with big bellows pockets on the thighs, belt loops
    C = "#77784a"
    L_ = Legs(C, [(8.2, .98, -.03, 1.02), (6.6, 1.10, .02, .95), (4.6, 1.18, .08, .84), (2.6, 1.24, .05, .80), (.8, 1.30, .06, .76), (-.6, 1.31, .06, .76)])
    band = L_.band("waistband", 9.35, 9.9, shade(C, 1.10), .07)
    hems = L_.band("hems", 0, .42, shade(C, 1.08), .045, L_.legs)
    ext, bt = [band, hems, *fly(L_)], []
    for i, sg in enumerate((1, -1)):
        leg = [L_.legs[i]]
        reg = lambda y0, y1, d, c: [box("r", [sg*2.3, (y0+y1)/2, .10], [2.2, y1-y0, d], c, round=.06)]
        ext += [over_(f"bellows{sg}", leg, reg(3.55, 5.55, 1.45, C), .22, shade(C, .93), .07), over_(f"pflap{sg}", leg, reg(5.3, 5.95, 1.58, C), .30, shade(C, 1.14), .05)]
        ext += [L_.line(f"slant{sg}", [(sg*1.0, 9.3), (sg*1.35, 8.6), (sg*1.78, 8.15)], shade(C, .6), .09), L_.line(f"knee{sg}", [(sg*.55, 3.05), (sg*1.3, 2.9), (sg*1.95, 3.05)], w=.07)]
        o, e = Cloth(bigger(leg, .30)).frame(L_.side(sg), (.10, 5.55), .03); bt.append(grp(f"snap{sg}", [lathe("d", [0, 0, 0], [[.14, -.06], [.16, .03], [.08, .09]], "#c9a24f", rotate=[90, 0, 0])], at=o, rotate=e))
    o, e = Cloth(bigger(L_.hip, .07)).frame(Cloth.fr, (.05, 9.62), .02); bt.append(grp("waist_button", [lathe("d", [0, 0, 0], [[.15, -.07], [.17, .03], [.09, .09]], "#c9a24f", rotate=[90, 0, 0])], at=o, rotate=e))
    body = L_.done([*ext, *L_.inseams()], L_.soft())
    return "Cargo trousers 1.02 m: straight legs, bellows pockets with flaps and snaps on the thighs, belt loops, fly, slant pockets", layers("Cotton", "cotton", [body, *loops(L_, shade(C, 1.14), 9.6)], [metal("Brass_buttons", "brass", bt)]), WARM


@piece("bell_bottoms")
def bell_bottoms():
    # flared jeans 1.05 m: tight thighs, wide bells from the knee down
    C, TH = "#5b8ac4", "#e0a552"
    L_ = Legs(C, [(8.2, .92, -.03, .98), (6.6, 1.00, .0, .80), (4.8, 1.05, .05, .60), (3.6, 1.10, .04, .60), (2.2, 1.27, .03, .82), (.9, 1.45, .05, 1.08), (-.7, 1.66, .06, 1.34)], hip=.94)
    band = L_.band("waistband", 9.4, 9.9, shade(C, 1.15), .065)
    hems = L_.band("hems", 0, .40, shade(C, 1.15), .04, L_.legs)
    st = []
    g = lambda n, p, v=None, on=None: (on or L_.F).line(n, v or Cloth.fr, p, .06, TH, .02, .006, 3)
    for sg in (1, -1):
        st += [g(f"pocket{sg}", [(sg*.60, 9.35), (sg*.95, 8.65), (sg*1.70, 8.55)]), g(f"yoke{sg}", [(sg*.03, 8.75), (sg*.85, 9.0), (sg*1.6, 9.2)], Cloth.bk),
               g(f"bp{sg}", [(sg*.40, 8.55), (sg*.45, 7.75), (sg*.92, 7.50), (sg*1.40, 7.75), (sg*1.45, 8.70)], Cloth.bk),
               L_.line(f"side{sg}", [(-.05, 9.3), (0, 6.0), (0, 3.6), (0, .5)], shade(C, .55), .06, L_.side(sg))]
    st += [g("fly", [(.40, 9.3), (.38, 8.35), (.04, 7.9)])]
    body = L_.done([band, hems, *st, L_.line("fly_seam", [(0, 9.3), (0, 8.4), (0, 7.55)]), L_.line("seat", [(0, 9.3), (0, 8.2), (0, 7.4)], v=Cloth.bk)],
                   L_.soft())
    o, e = Cloth(bigger(L_.hip, .065)).frame(Cloth.fr, (.05, 9.65), .02); bt = [grp("button", [lathe("d", [0, 0, 0], [[.15, -.07], [.17, .03], [.09, .09]], "#c9a24f", rotate=[90, 0, 0])], at=o, rotate=e)]
    return "Bell bottom jeans 1.05 m: fitted hips and thighs, legs that flare wide from the knee, ochre stitching, brass button", layers("Cotton", "cotton", [body, *loops(L_, shade(C, 1.15), 9.65)], [metal("Brass_buttons", "brass", bt)]), WARM


run(__file__)
