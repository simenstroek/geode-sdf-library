"""Clothes, sheet 10 rows 3-4: trousers, skirts, dresses, swimwear, baby clothes; fur coat and winter jacket again. Decimetres."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from gr_10a import *
OUT.clear()   # importing gr_10a registered its pieces; only these are built here

U01 = lambda n, k: U(n, k)


def cloth(name, material, shapes, extra=()):
    return [layer(name, material, U(name, shapes), hollow=True), *extra]


def cyz(n, x, y, w, h, c, z=0, l=8, **k):
    """Elliptic cylinder along z, w by h."""
    return S("cylinder", n, [x, y, z], [w, l, h], c, axis="z", **k)


def stitch(F, n, pts, c, v=None, w=.045, lift=.012):
    return F.line(n, v or Cloth.fr, pts, w, c, lift, .008, 3)


def groove(F, n, pts, c, v=None, w=.05):
    return F.line(n, v or Cloth.fr, pts, w, c, .004, .015, 3, mode="sub")


def stud(F, n, x, y, c, r=.14, lift=.04, v=None):
    o, e = F.frame(v or Cloth.fr, (x, y), lift)
    return grp(n, [lathe("d", [0, 0, 0], [[r*.9, -.07], [r, .03], [r*.55, .08]], c, rotate=[90, 0, 0])], at=o, rotate=e)


# ================================================================ trousers
@piece("khakis")
def khakis():
    # chinos 1.02 m: tan, slim straight legs, pressed creases, belt loops, slant pockets
    C = "#cfa765"
    L_ = Legs(C, [(8.2, .90, -.03, .96), (6.6, 1.00, .02, .80), (4.6, 1.08, .06, .62), (2.6, 1.16, .05, .55), (.8, 1.24, .06, .50), (-.6, 1.26, .06, .50)], hip=.93)
    ext = [L_.band("waistband", 9.35, 9.9, shade(C, 1.08), .065), *fly(L_)]
    for sg in (1, -1):
        ext += [L_.line(f"slant{sg}", [(sg*1.05, 9.3), (sg*1.38, 8.55), (sg*1.74, 7.9)], shade(C, .6), .09), L_.line(f"back{sg}", [(sg*.45, 8.6), (sg*.9, 8.6), (sg*1.35, 8.6)], shade(C, .6), .08, L_.F.bk)]
    crease = [L_.F.line(f"crease{sg}{n}", v, [(sg*.98, 7.2), (sg*1.06, 4.8), (sg*1.16, 2.6), (sg*1.24, .25)], .07, shade(C, 1.1), -.03, .03, 3) for sg in (1, -1) for v, n in ((Cloth.fr, "f"), (Cloth.bk, "b"))]
    body = L_.done([*ext, *L_.inseams(), L_.line("seat", [(0, 9.3), (0, 8.2), (0, 7.4)], v=L_.F.bk), *crease], L_.soft())
    bt = [stud(Cloth(bigger(L_.hip, .07)), "button", .05, 9.62, "#6b4a2c")]
    return "Khaki chinos 1 m: straight slim legs with pressed creases, waistband with belt loops, fly, slant pockets", cloth("Cotton", "cotton", [body, *loops(L_, shade(C, 1.08), 9.62)], [metal("Plastic_buttons", "plastic", bt)]), WARM


@piece("chaps")
def chaps():
    # leather chaps 1.0 m: two legs on a belt, crotch and seat cut away, fringe down the outer side
    C, D, FR = "#9a5a2e", "#633518", "#b9783f"
    L_ = Legs(C, [(8.2, .98, -.03, 1.0), (6.6, 1.10, .02, .88), (4.6, 1.18, .08, .72), (2.6, 1.24, .05, .66), (.8, 1.30, .06, .66), (-.6, 1.31, .06, .66)])
    cuts = [cyz("front_cut", 0, 8.0, 2.3, 4.4, D, mode="sub", blend=.05), cyz("seat_cut", 0, 7.9, 3.3, 4.6, D, z=-2.6, l=5, mode="sub", blend=.05)]
    edge = [L_.line(f"yoke{sg}", [(sg*1.55, 9.2), (sg*1.45, 6.6), (sg*1.5, 3.4), (sg*1.62, .2)], shade(C, .6), .09) for sg in (1, -1)]
    body = L_.done([*edge, *cuts], [])
    belt = over_("belt", L_.hip, [box("b", [0, 9.55, 0], [9, .62, 9], D)], .10, D, .03)
    hol = {**grp("belt_in", bigger(L_.hip, -.02, D)), "mode": "sub"}
    z = float(Cloth(bigger(L_.hip, .1)).at(Cloth.fr, [(0, 9.55)])[0][0, 2])
    buckle = grp("buckle", [box("frame", [0, 9.55, z], [.95, .82, .22], "#d9b25a", round=.3), box("hole", [0, 9.55, z], [.58, .46, .6], "#d9b25a", mode="sub"), box("pin", [0, 9.55, z+.02], [.14, .7, .16], "#d9b25a")])
    fr = []
    for sg, q in ((1, "L"), (-1, "R")):
        for i in range(17):
            y = 7.7-i*.45
            P_, N = L_.F.at(L_.side(sg), [(.05, max(y, .25))]); x = float(P_[0][0]); zz = float(P_[0][2])
            fr.append(rod(f"f{q}{i}", (x-sg*.08, y+.05, zz), (x+sg*.34, y-.55, zz), .075, FR, round_=.5))
    return "Leather chaps 1 m: two legs hung from a belt with a big buckle, open crotch and seat, long fringe down both sides", cloth("Leather", "leather", [body, grp("belt_ring", [belt, hol, box("top", [0, 14.9, 0], [20, 10, 20], D, mode="sub")]), grp("fringe", fr)], [metal("Brass_buckle", "brass", [buckle])]), WARM


def jeans_hip(C, rows, top, t=.11):
    hip = ovals("hip", rows, C, .45)
    return hip, lambda extra: grp("body", [grp("cloth", [*hip], blend=.03), *extra, wall(hip, t, shade(C, .7)), box("top", [0, top+5, 0], [20, 10, 20], shade(C, .7), mode="sub", blend=.03), cutbox("low", C, 0, blend=.02)], blend=.02)


@piece("mini_skirt")
def mini_skirt():
    # denim mini skirt 42 cm: waistband, loops, button, fly, front pockets, ochre stitching, raw blue
    C, L_, TH = "#4a78ad", "#6894c4", "#e8a94c"
    hip, done = jeans_hip(C, [(-.5, 2.28, 1.22, 0), (2.4, 1.97, 1.12, -.02), (4.6, 1.56, .92, 0)], 4.3)
    F = Cloth(hip)
    ext = [over_("bands", hip, [grp("w", [box("b", [0, 4.0, 0], [9, .62, 9], L_), box("h", [0, .12, 0], [9, .34, 9], L_)])], .06, L_, .02),
           groove(F, "front_seam", [(0, 3.6), (0, 1.8), (0, .3)], shade(C, .6), w=.07), stitch(F, "fly", [(.38, 3.6), (.36, 2.7), (.04, 2.2)], TH, w=.06)]
    for sg in (1, -1):
        ext += [groove(F, f"mouth{sg}", [(sg*.80, 3.62), (sg*1.05, 2.95), (sg*1.72, 2.72)], shade(C, .55), w=.08), stitch(F, f"mouth_th{sg}", [(sg*.62, 3.6), (sg*.90, 2.80), (sg*1.72, 2.52)], TH),
                stitch(F, f"back_pocket{sg}", [(sg*.4, 3.2), (sg*.45, 2.0), (sg*.95, 1.7), (sg*1.45, 2.0), (sg*1.5, 3.2)], TH, Cloth.bk), stitch(F, f"side{sg}", [(-.05, 3.6), (-.05, 2.0), (0, .3)], TH, F.rt if sg > 0 else F.lt)]
    Bn = Cloth(bigger(hip, .065)); lo = []
    for i, a in enumerate((30, -30, 90, -90, 180)):
        o, e = Bn.frame(Bn.az((0, 0)), (a, 4.0), .02); e = [0, e[1] if abs(e[0]) < 90 else 180-e[1], 0]; lo.append(box(f"loop{i}", o, [.2, .7, .18], L_, rotate=e, round=.3))
    return "Denim mini skirt 42 cm: waistband with loops and brass button, fly, two curved pockets, back pockets, ochre stitching", cloth("Cotton", "cotton", [done(ext), *lo], [metal("Brass_button", "brass", [stud(Bn, "button", .02, 4.0, "#d9ae55", .18)])]), WARM


@piece("tutu")
def tutu():
    # ballet tutu 72 cm across, 30 cm high: three ruffled tulle layers on a satin waistband
    layers_ = []
    for k, (C, y0, rin, rout, low, n) in enumerate((("#f08fb2", 2.75, 1.1, 3.55, .55, 26), ("#f8b4cb", 2.95, 1.1, 3.0, 1.15, 23), ("#fdd6e2", 3.15, 1.08, 2.35, 1.8, 19))):
        flutes = []
        for i in range(n):
            a = 360*i/n+7*k; f = 1.06 if i % 2 else .97
            flutes.append(spl(f"f{k}_{i}", [(rin*sn(a), y0, rin*cs(a), .1), (rout*f*sn(a), low-(f-1)*1.5, rout*f*cs(a), .3)], C, .42))
        rr = lambda y: rin+(y0-y)*(rout-rin)/(y0-low)
        inner = lathe("in", [0, 0, 0], [[rr(low-.7)-.3, low-.7], [rr(y0+.3)-.3, y0+.3]], C, mode="sub")
        layers_.append(grp(f"layer{k}", [lathe("cone", [0, 0, 0], [[rout*.94, low], [rin, y0+.05]], C), *flutes, inner]))
    band = [shell("yoke", [[1.28, 2.45], [1.18, 3.05], [1.08, 3.3]], .14, "#fdd6e2", floor=-1), ring("band", 3.2, 3.82, 1.16, .98, "#d9628c", round=.2)]
    return "Ballet tutu 72 cm across: three flared layers of ruffled pink tulle under a satin waistband", cloth("Cloth", "cloth", [*layers_, *band]), WARM


@piece("plaid_skirt")
def plaid_skirt():
    # pleated school skirt 40 cm: 18 knife pleats, red tartan bands built into each pleat (metres)
    C, D, G, W, N = "#b8333d", "#5a1c2c", "#2f6b55", "#f2e3c2", 18
    r0, r1, H = .128, .235, .37; tilt = math.degrees(math.atan2(r1-r0, H)); l = math.hypot(r1-r0, H)
    w0, w1 = 1.24*math.pi*r0/N, 1.24*math.pi*r1/N
    wd = lambda y: w1+(w0-w1)*(y+l/2)/l
    bar = lambda n, y, h, c, t: box(n, [0, y, 0], [2*wd(y+h/2), h, 2*t], c)
    strips = [bar("g1", -.085, .042, G, .0058), bar("g2", .075, .042, G, .0058), bar("w1", -.135, .011, W, .0064), bar("w2", .025, .011, W, .0064),
              box("v", [-.019, -.005, 0], [.011, l*.95, .0122], D), box("v2", [-.006, 0, 0], [.004, l*.98, .0128], W)]
    panel = grp("panel", [grp("yaw", [poly("cloth", [(-w1, -l/2), (w1, -l/2), (w0, l/2), (-w0, l/2)], -.0048, .0048, C), *strips], rotate=[0, 13, 0])], rotate=[-tilt, 0, 0])
    pleats = grp("pleats", [panel], at=[0, H/2+.001, 0], repeat=rad(N, (r0+r1)/2-.003), blend=.0012)
    band = [ring("band", H-.012, H+.035, .139, .122, C, round=.15), ring("stripe", H+.006, H+.016, .1405, .130, W), cyl("button", [.05, H+.012, .131], .009, .008, "#e8c56a", axis="z", round=.3)]
    return "Pleated plaid skirt 40 cm: eighteen knife pleats in red tartan with green and cream bands, fitted waistband", [layer("Wool", "wool", [pleats, *band], hollow=True)], WARM


# ================================================================ dresses
def short_ends(T):
    """Cutters that open short sleeves without biting into the body (Top.ends is made for long ones)."""
    def cut(c):
        out = []
        for q, t in T.TU.items():
            e, d, rr = t.at(1)[:3], t.dir(1), float(t.at(1)[3])
            out.append(rod("open"+q, e-d*.12, e+d*(rr+.2), rr+(.19 if t.len < 2.2 and e[1] > 7 else .11), c, mode="sub", blend=.02))
        return out
    return cut


def gores(C, rows, n, blend=.13, phase=0, arc=True):
    """A skirt of deep folds: rows (y, half width, half depth, z, fold radius), waist first."""
    core = ovals("skirt", [(y, a-r*.6, b-r*.6, z) for y, a, b, z, r in rows], C, .4)
    out = []
    deg = np.linspace(0, 360, 721); a1, b1 = rows[-1][1], rows[-1][2]
    ln = np.r_[0, np.cumsum(np.hypot(np.diff(a1*np.sin(np.radians(deg))), np.diff(b1*np.cos(np.radians(deg)))))]
    for k in range(n):
        t = (float(np.interp((k+.5)/n*ln[-1], ln, deg)) if arc else 360*(k+.5)/n)+phase+(3 if arc else 7)*sn(k*137); f = 1+.18*sn(k*83)
        out.append(spl(f"gore{k}", [((a-r*.62)*sn(t), y, z+(b-r*.62)*cs(t), max(.12, r*f)) for y, a, b, z, r in rows], C, blend))
    return [*core, *out]


class Dress(Top):
    def __init__(s, C, S, W, skirt, cw=1.55, ww=1.15, d=.72, slv=None, t=.11):
        s.C, s.S, s.d, s.t, s.cw = C, S, d, t, cw
        s.torso = [*ovals("body", [(W-.4, ww+.08, d*.85, 0), (W+.1, ww, d*.80, 0), (S-1.75, cw, d, .02), (S-.8, cw-.14, d*.84, -.03)], C, .45),
                   spl("shoulder", [(.3, S+.02, -.08, .34), (cw*.55, S-.14, -.07, .34), (cw-.28, S-.42, -.05, .36)], C, .30, **m_),
                   ball("bust", [cw*.45, S-1.95, d*.52], [cw*.75, 1.25, d*1.1], C, blend=.3, **m_)]
        s.roll, s.TU, s.sleeves = [], {}, []
        if slv:
            end = dict(cap=(cw+.22, S-.95, .44, .42), short=(cw+.55, S-1.95, .46, .40))[slv]
            for q, sg in (("L", 1), ("R", -1)):
                s.TU[q] = Tube([(sg*(cw-.4), S-.45, -.05, .40), (sg*(cw-.02), S-.7, -.03, end[2]), (sg*end[0], end[1], 0, end[3])]); s.sleeves.append(s.TU[q].shape("sleeve"+q, C, .10))
        s.base = [*s.torso, *skirt, *s.sleeves]
        if slv: s.ends = short_ends(s)
        s.F = Cloth(s.base); s.fr, s.bk = Cloth.fr, Cloth.bk

    def holes(s, x=None, w=1.2, h=1.75, y=None):
        x = x or s.cw+.55
        return [cyz(f"armhole{sg}", sg*x, y or s.S-.6, 2*w, 2*h, s.C, mode="sub", blend=.03) for sg in (1, -1)]

    def sash(s, y, h, c, rise=.07):
        return s.band("sash", y-h/2, y+h/2, c, rise)


@piece("sundress")
def sundress():
    # summer dress 92 cm: wide straps, scoop neck, gathered waist with a tie, short flared skirt; yellow with daisies
    C = "#f4bf2e"
    sk = gores(C, [(5.7, 1.22, .66, 0, .2), (3.0, 1.85, 1.15, 0, .44), (-.4, 2.55, 1.6, 0, .6)], 12, .13)
    T = Dress(C, 8.9, 5.7, sk)
    gathers = [T.F.line(f"g{i}", v, [(x, 6.0), (x*1.05, 6.55), (x*1.1, 7.0)], .1, C, -.05, .08, 2, fade=True) for i, (v, x) in enumerate([(v, x) for v in (T.fr, T.bk) for x in (-.7, -.25, .25, .7)])]
    dais = []
    for i, (x, y, b) in enumerate(((-1.0, 2.4, 0), (.55, 3.6, 0), (1.35, 1.0, 0), (-.3, .9, 0), (-.6, 4.4, 0), (.7, 7.2, 0), (-.7, 6.6, 0), (.9, 2.6, 1), (-.8, 1.4, 1), (.2, 4.2, 1))):
        o, e = T.F.frame(T.bk if b else T.fr, (x, y), -.01)
        dais.append(grp(f"daisy{i}", [*[ball(f"p{j}", [.13*cs(72*j+i*20), .13*sn(72*j+i*20), 0], [.19, .19, .1], "#fff8e6") for j in range(5)], ball("eye", [0, 0, .04], [.14, .14, .1], "#e2703a")], at=o, rotate=e))
    body = T.done([T.sash(5.75, .4, "#fff8e6"), *dais, *gathers], [], neck=T.neck(.72, 7.75, 8.2)[1], hem=T.holes(w=1.18))
    kz = float(Cloth(bigger(T.torso, .08)).at(Cloth.fr, [(0, 5.75)])[0][0, 2])
    tie = [spl(f"tie{sg}", [(0, 5.75, kz, .1), (sg*.3, 5.0, kz+.25, .1), (sg*.45, 4.1, kz+.42, .09)], "#fff8e6", .02) for sg in (1, -1)]+[ball("knot", [0, 5.75, kz+.03], [.34, .3, .24], "#fff8e6")]
    return "Yellow summer dress 92 cm: shoulder straps, scoop neck, gathered waist with a tied sash, short flared skirt with daisies", cloth("Cotton", "cotton", [*body, *tie]), WARM


@piece("evening_gown")
def evening_gown():
    # floor length gown 1.48 m: deep V, ruched diagonal drape to one hip, slim to the knee, then flaring into a short train
    C = "#14806a"
    sk = gores(C, [(10.3, 1.18, .68, 0, .14), (8.8, 1.70, .98, -.05, .18), (4.6, 1.16, .80, -.02, .22), (2.2, 1.55, 1.15, -.15, .36), (-.4, 3.0, 2.45, -.6, .7)], 8, .3, arc=False)
    T = Dress(C, 14.5, 10.6, sk)
    drape = [T.F.line(f"drape{i}", T.fr, [(1.15-.1*i, y0+.45), (.1, y0-.35), (-1.3 if y1 < 9.6 else -.95, y1)], .14, shade(C, 1.12), -.04, .08, 2, fade=True) for i, (y0, y1) in enumerate(((12.3, 10.8), (11.5, 10.1), (10.8, 9.4), (10.0, 8.7)))]
    cross = [T.F.line("wrap1", T.fr, [(-1.0, 13.9), (-.25, 12.9), (.9, 12.0)], .16, shade(C, 1.12), -.03, .05, 2), T.F.line("wrap2", T.fr, [(1.0, 13.9), (.55, 13.2), (.2, 12.9)], .16, shade(C, 1.12), -.03, .05, 2)]
    body = T.done([*drape, *cross], [], vee=[vee_cut(T, 12.9, .62)], neck=T.neck(.6, 13.6, 13.0)[1], hem=T.holes(w=1.2, h=1.9))
    o, e = T.F.frame(T.fr, (-1.15, 9.5), .1)
    brooch = grp("brooch", [ball("m", [0, 0, 0], [.55, .55, .25], "#f1d27a"), *[ball(f"p{j}", [.34*cs(60*j), .34*sn(60*j), 0], [.24, .24, .16], "#f1d27a") for j in range(6)]], at=o, rotate=e)
    return "Emerald evening gown 1.48 m: deep V neck with wide straps, gathered diagonal drape to one hip with a brooch, slim to the knee, flaring into a short train", cloth("Silk", "silk", body, [metal("Gold_brooch", "gold", [brooch])]), WARM


@piece("wedding_dress")
def wedding_dress():
    # white wedding gown 1.45 m: cap sleeves, sweetheart seam, very wide ball skirt with a train, flower lace at hem and waist
    C, A, SA = "#f3f0ea", "#ffffff", "#d9cbb4"
    sk = gores(C, [(9.8, 1.25, .75, 0, .2), (5.6, 3.3, 2.7, -.25, .72), (-.4, 5.8, 5.0, -.9, 1.1)], 12, .15)
    T = Dress(C, 13.9, 10.0, sk, slv="cap")
    lace = []
    def flower(n, v, x, y, r):
        o, e = T.F.frame(v, (x, y), -.02)
        lace.append(grp(n, [ball(f"p{j}", [r*cs(72*j), r*sn(72*j), 0], [r*1.25, r*1.25, r*.6], A) for j in range(5)], at=o, rotate=e))
    hf = Cloth([x for x in T.base])
    for i in range(13):
        a = 360*i/13+8
        o, e = hf.frame(hf.az((0, -.6)), (a, .75 if i % 2 else 1.35), -.03)
        lace.append(grp(f"hem{i}", [ball(f"p{j}", [.3*cs(72*j), .3*sn(72*j), 0], [.38, .38, .2], A) for j in range(5)], at=o, rotate=e))
    for i, (x, y) in enumerate(((-.55, 11.4), (.5, 12.0), (.3, 10.8))): flower(f"bod{i}", T.fr, x, y, .17)
    heart = [T.F.line(f"heart{sg}", T.fr, [(0, 12.45), (sg*.4, 12.85), (sg*.85, 12.8), (sg*1.3, 12.4)], .11, SA, .0, .03, 3) for sg in (1, -1)]
    body = T.done([T.sash(10.05, .5, SA), *heart, *lace, *T.seams(SA)], [], neck=T.neck(.66, 13.25, 12.8)[1])
    return "White wedding dress 1.45 m: cap sleeves, sweetheart bodice with lace flowers, satin sash, very wide ball skirt with a train and a flowered hem", cloth("Silk", "silk", body), WARM


@piece("prom_dress")
def prom_dress():
    # ankle length prom dress 1.2 m: thin straps, sweetheart top, fitted bodice, full satin A skirt; coral pink
    C = "#e8487a"
    sk = gores(C, [(7.9, 1.17, .68, 0, .16), (6.0, 2.0, 1.45, 0, .42), (-.4, 3.75, 3.0, 0, .85)], 11, .13)
    T = Dress(C, 11.6, 8.1, sk)
    top = [grp("sweetheart", [box("above", [0, 15.35, 0], [8, 10, 8], shade(C, .75)), *[cyz(f"hump{sg}", sg*.68, 10.35, 1.5, 1.0, shade(C, .75), mode="sub") for sg in (1, -1)]], mode="sub", blend=.03)]
    seams = [T.line(f"prin{sg}", [(sg*.65, 10.0), (sg*.6, 9.2), (sg*.5, 8.3)]) for sg in (1, -1)]
    body = T.done([*seams, T.sash(8.15, .55, shade(C, .82))], [], hem=top)
    F = Cloth(T.torso); straps = []
    for sg in (1, -1):
        zf = float(F.at(Cloth.fr, [(sg*.8, 10.3)])[0][0, 2]); zb = float(F.at(Cloth.bk, [(sg*.8, 10.3)])[0][0, 2])
        straps.append(spl(f"strap{sg}", [(sg*.8, 10.3, zf-.05, .12), (sg*.85, 11.3, .45, .12), (sg*.85, 11.9, -.05, .12), (sg*.82, 11.2, zb-.05, .12), (sg*.8, 10.2, zb+.05, .12)], C, .03))
    return "Coral prom dress 1.2 m: thin straps, sweetheart top, fitted bodice with a waistband, full satin skirt with deep folds to the ankle", cloth("Silk", "silk", [*body, *straps]), WARM


@piece("little_black_dress")
def lbd():
    # short sheath 94 cm: cap sleeves, round neck, darts, straight to above the knee
    C = "#4d4b59"
    sk = ovals("sheath", [(5.8, 1.14, .66, 0), (4.0, 1.68, .96, -.06), (2.4, 1.52, .86, -.02), (-.5, 1.34, .78, 0)], C, .45)
    T = Dress(C, 9.2, 5.9, sk, slv="cap")
    darts = [T.line(f"dart{sg}", [(sg*.62, 6.9), (sg*.6, 5.9), (sg*.75, 4.6)], "#6b6a78", .07) for sg in (1, -1)]+[T.line(f"bdart{sg}", [(sg*.55, 7.0), (sg*.55, 5.9), (sg*.65, 4.7)], "#6b6a78", .07, T.bk) for sg in (1, -1)]
    body = T.done([*darts, *T.seams("#6b6a78"), T.hline("waist", 0, 5.9, 4, "#5c5b68", w=.05), T.hline("hemline", 0, .35, 4, "#6b6a78", w=.05), T.vline("zip", 0, 3.5, 8.9, "#6b6a78", back=True, w=.05)], [], neck=T.neck(.75, 8.45, 8.7)[1])
    rim = T.neck(.75, 8.45, 8.7)[0]
    return "Little black dress 94 cm: fitted sheath to above the knee, round neck, cap sleeves, darts and waist seam", cloth("Cotton", "cotton", [*body, spl("neck_band", [(*p, .1) for p in [*rim, rim[0]]], "#56545f", .02)]), WARM


@piece("maternity_dress")
def maternity():
    # calf length dress 1.1 m: crossed V top, high band under the bust, round belly, soft folds, short sleeves; lilac
    C, D = "#8d73c4", "#6a5299"
    sk = [*gores(C, [(7.5, 1.28, .72, 0, .18), (5.0, 1.85, 1.15, .1, .34), (-.4, 2.5, 1.55, 0, .46)], 14, .13),
          ball("belly", [0, 6.0, .62], [2.3, 3.0, 2.2], C, blend=.55)]
    T = Dress(C, 10.9, 7.9, sk, cw=1.62, ww=1.28, slv="short")
    cross = [T.F.line("wrapR", T.fr, [(-.72, 10.8), (-.25, 9.7), (.45, 8.8), (1.1, 8.2)], .14, D, .0, .03, 3), T.F.line("wrapL", T.fr, [(.72, 10.8), (.42, 9.9), (.05, 9.35)], .14, D, .0, .03, 3)]
    body = T.done([T.sash(7.95, .6, D), *cross, *T.seams(D)], [], vee=[vee_cut(T, 9.4, .62)], neck=T.neck(.66, 10.3, 10.6)[1])
    return "Lilac maternity dress 1.1 m: crossed V neck, short sleeves, high band under the bust, rounded belly and a soft folded skirt to the calf", cloth("Cotton", "cotton", [*body, grp("cuffs", [*T.cuffs(D, .28, .03), *T.ends(shade(C, .7))])]), WARM


# ================================================================ one-pieces, baby, swim
def shorty(C, t=.11):
    """Hips and two short wide legs, hem on 0, open at the top 4.42 (the measures of redo18's shorts)."""
    hip = ovals("hip", [(5.2, 1.74, 1.02, -.02), (4.3, 1.76, 1.04, -.02), (3.6, 1.92, 1.12, -.05), (2.75, 2.02, 1.18, -.05)], C, .45)
    legs = [spl("leg"+q, [(sg*1.00, 2.75, -.02, 1.04), (sg*1.14, 1.60, .02+dz*.4, 1.0), (sg*1.24, .50, .05+dz, .98), (sg*1.28, -.5, .06+dz, .98)], C, .22) for q, sg, dz in (("L", 1, .05), ("R", -1, -.05))]
    base = [*hip, *legs, ball("seat", [.82, 2.95, -.62], [1.55, 1.7, 1.25], C, blend=.3, **m_)]
    def done(extra):
        CI = shade(C, .72)
        return grp("shorts", [grp("cloth", base, blend=.03), *extra, wall(base, t, CI), box("top", [0, 9.42, 0], [20, 10, 20], CI, mode="sub", blend=.04), cutbox("low", C, 0, blend=.03)], blend=.02)
    return hip, legs, Cloth(base), done


def bow(F, y, c, r=.085, n="cord"):
    """A drawstring tied in front at height y."""
    z = float(F.at(Cloth.fr, [(0, y)])[0][0, 2])+.06
    z2 = float(F.at(Cloth.fr, [(.25, y-1.3)])[0][0, 2])+.09
    out = [ball(n+"knot", [0, y, z+.04], [.34, .28, .24], c)]
    for sg in (1, -1):
        out += [spl(f"{n}loop{sg}", [(0, y, z, r), (sg*.45, y+.18, z+.1, r), (sg*.62, y-.15, z+.07, r), (0, y-.04, z+.05, r)], c, .02),
                spl(f"{n}end{sg}", [(0, y, z+.02, r), (sg*.18, y-.6, max(z, z2)+.04, r), (sg*.3, y-1.25-.2*(sg > 0), z2+.02, r*1.25)], c, .02)]
    return out


@piece("romper")
def romper():
    # short sleeved playsuit 86 cm: camp collar, buttons, two flap pockets, drawstring waist, cuffed shorts; sage green
    C, D, B_ = "#6fae8f", "#4d8a6d", "#f3e2b8"
    hip, legs, F, done = shorty(C)
    W = 4.0
    low = done([over_("waist", hip, [box("b", [0, W, 0], [9, .6, 9], D)], .14, D, .04), over_("hems", legs, [box("h", [0, .2, 0], [9, .5, 9], D)], .06, "#8cc3a7", .025), groove(F, "fly", [(0, 3.7), (0, 3.0), (0, 2.3)], D),
                *[groove(F, f"pk{sg}", [(sg*.95, 3.8), (sg*1.3, 3.0), (sg*1.75, 2.7)], shade(C, .55), w=.08) for sg in (1, -1)]])
    T = Top(C, S=5.0, hw=1.78, ww=1.55, cw=1.85, d=.95, slv="short", end=2.5, r=(.55, .4))
    col, neck = point_collar(T, "#8cc3a7", w=.66, drop=.65, reach=1.25, rise=.08)
    pk = [*[T.strap(f"flap{sg}", [(sg*.5, 3.05), (sg*1.45, 3.05)], .17, "#8cc3a7") for sg in (1, -1)], *[x for sg in (1, -1) for x in T.outline(f"pk{sg}", sg*.98, 1.95, 2.9, 1.0, D)]]
    T.roll = []
    body = T.done([T.vline("plk", .2, 0, 4.2, D), *pk, *T.seams(D)], [], col, neck, vee=[vee_cut(T, 4.1, .55)])
    bt = [T.button(f"b{i}", 0, y, B_, .13, .06) for i, y in enumerate((3.8, 2.85, 1.9, .95))]+[T.button(f"p{sg}", sg*.98, 3.05, B_, .1, .14) for sg in (1, -1)]
    cord = bow(Cloth(bigger(hip, .16)), W, B_)
    return "Sage green romper 85 cm: pointed collar, short sleeves, buttoned front with two flap pockets, drawstring waist, turned up shorts", cloth("Cotton", "cotton", [low, grp("top", [*body, grp("cuffs", [*T.cuffs("#8cc3a7", .35, .03), *T.ends(shade(C, .7))])], at=[0, 3.95, 0]), *cord], [metal("Plastic_buttons", "plastic", [grp("bt", bt, at=[0, 3.95, 0])])]), WARM


@piece("onesie")
def onesie():
    # baby bodysuit 46 cm: wide neck with envelope shoulders, short sleeves, high leg openings, three snaps; mint with bound edges
    C, D = "#8fd3c4", "#f6f1e4"
    T = Top(C, S=4.3, hw=1.55, ww=1.45, cw=1.55, d=.66, slv="long", end=2.8, out=2.25, r=(.55, .45), wall_=.1)
    T.torso[:3] = ovals("body", [(.68, 1.36, .66, .02), (1.35, 1.45, .64, .02), (2.6, 1.55, .70, .02), (3.55, 1.41, .59, -.04)], C, .45)
    T.base = [*T.torso, *T.sleeves]; T.F = Cloth(T.base); T.ends = short_ends(T)
    rim, neck = T.neck(.85, 3.55, 4.1)
    holes = lambda c, g: [cyz(f"leg{sg}", sg*1.75, -.1, 2*(1.2+g), 2*(1.75+g), c) for sg in (1, -1)]
    bind = grp("bind", [grp("where", holes(D, .2)), {**grp("skin", bigger(T.torso, .045, D)), "mode": "intersect", "blend": .02}])
    env = [T.F.line(f"env{sg}{n}", v, [(sg*.45, 3.75), (sg*.95, 3.8), (sg*1.6, 3.35)], .12, D, .0, .03, 3) for sg in (1, -1) for v, n in ((T.fr, "f"), (T.bk, "b"))]
    o_ = []
    st = []
    for i in range(5):
        st.append(ball(f"star{i}", [0, 0, 0], [.18, .5, .12], "#f2a43a", rotate=[0, 0, 72*i]))
    o, e = T.F.frame(T.fr, (0, 2.2), -.01)
    star = grp("star", [grp(f"ray{i}", [ball("r", [0, .24, 0], [.24, .52, .14], "#f2a43a")], rotate=[0, 0, 72*i]) for i in range(5)]+[ball("m", [0, 0, 0], [.42, .42, .15], "#f2a43a")], at=o, rotate=e)
    body = T.done([bind, *env, star, *T.seams()], [], neck=neck, hem=[{**h, "mode": "sub", "blend": .03} for h in holes(shade(C, .7), 0)])
    roll = spl("collar", [(*p, .12) for p in [*rim, rim[0]]], D, .02)
    sn_ = [T.button(f"snap{i}", x, .38, "#c9ced6", .13, .07) for i, x in enumerate((-.34, 0, .34))]
    return "Baby onesie 46 cm: envelope neck, short sleeves, high bound leg openings, snaps between the legs, a star on the front", cloth("Cotton", "cotton", [*body, roll, grp("cuffs", [*T.cuffs(D, .25, .03), *T.ends(shade(C, .7))])], [metal("Steel_snaps", "steel", sn_)]), WARM


@piece("baby_clothes")
def baby_clothes():
    # baby set 62 cm: buttoned jacket with round collar and two patch pockets over soft trousers with ankle cuffs
    C, D, B_, TR, TD = "#86bde8", "#f6f1e4", "#d99a4e", "#5a6f9e", "#43557d"
    hip = ovals("hip", [(3.5, 1.25, .66, 0), (2.7, 1.38, .76, -.04), (2.1, 1.40, .76, -.04)], TR, .35)
    legs = [spl("leg"+q, [(sg*.70, 2.3, 0, .72), (sg*.84, 1.3, .03, .62), (sg*.90, .5, .02, .50), (sg*.90, -.4, .02, .46)], TR, .15) for q, sg in (("L", 1), ("R", -1))]
    base = [*hip, *legs]; F = Cloth(base)
    pants = grp("pants", [grp("cloth", base, blend=.03), over_("cuffs", legs, [box("h", [0, .2, 0], [9, .55, 9], TD)], .06, TD, .03), groove(F, "seat", [(0, 2.9), (0, 2.3), (0, 1.8)], TD),
                          wall(base, .1, TD), box("top", [0, 8.5, 0], [20, 10, 20], TD, mode="sub"), cutbox("low", TR, 0, blend=.02)], blend=.02)
    T = Top(C, S=3.3, hw=1.62, ww=1.56, cw=1.58, d=.82, slv="long", r=(.55, .42), end=.75, out=2.65, wall_=.1)
    rim, neck = T.neck(.66, 2.75, 3.3)
    collar = []
    for sg in (1, -1):
        o, e = T.F.frame(T.fr, (sg*.52, 2.83), .03); collar.append(grp(f"leaf{sg}", [ball("c", [0, 0, 0], [.95, .62, .22], D)], at=o, rotate=[e[0], e[1], e[2]]))
    pk = [box(f"pocket{sg}", [sg*.88, 1.0, float(T.F.at(T.fr, [(sg*.88, 1.0)])[0][0, 2])+.0], [.95, .95, .15], "#a9d2f2", round=.3, rotate=[0, sg*14, 0]) for sg in (1, -1)]
    body = T.done([T.band("hem", 0, .42, "#a9d2f2", .05), *pk, T.vline("front", .17, 0, 3.0, "#5f94bd"), *T.seams("#5f94bd")], [], collar, neck)
    bt = [T.button(f"b{i}", 0, y, B_, .14, .09) for i, y in enumerate((2.3, 1.65, 1.0, .35))]
    at = [0, 3.0, 0]
    return "Baby outfit 62 cm: blue buttoned jacket with a round collar, patch pockets and ribbed cuffs over navy trousers with ankle cuffs", cloth("Cotton", "cotton", [pants, grp("jacket", [*body, grp("cuffs", [*T.cuffs("#a9d2f2", .42, .05), *T.ends("#5f94bd")])], at=at)], [metal("Wood_buttons", "lumber", [grp("bt", bt, at=at)])]), WARM


@piece("swim_trunks")
def swim_trunks():
    # swim shorts 44 cm: gathered waist with a white drawstring, wide legs, bright blue with orange side stripes
    C, D, O, W = "#1f86c9", "#14608f", "#f58a2a", "#fbf6ea"
    hip, legs, F, done = shorty(C)
    side = [over_(f"stripe{sg}", [*hip, legs[0 if sg > 0 else 1]], [box("a", [sg*2.6, 1.9, 0], [2.6, 3.8, .75], O)], .035, O, .02) for sg in (1, -1)]
    band = over_("waistband", hip, [box("b", [0, 4.12, 0], [9, .62, 9], D)], .08, D, .03, [grp("gathers", [box("g", [0, 4.12, 0], [.09, .7, 9], shade(D, .7), repeat=lin(13, 1, 1, .26, 0, 0))], mode="sub", blend=.04)])
    ex = [*side, band, over_("hems", legs, [box("h", [0, .14, 0], [9, .34, 9], D)], .04, D, .025), groove(F, "fly", [(0, 3.7), (0, 3.0), (0, 2.3)], D)]
    cord = bow(Cloth(bigger(hip, .12)), 4.05, W)
    return "Swim trunks 44 cm: gathered waistband with a tied white drawstring, wide legs, blue with orange side stripes", cloth("Synthetic", "synthetic", [done(ex), *cord]), WARM


@piece("bikini")
def bikini():
    # bikini set 62 cm as hung: two triangle cups on a tie band with halter straps, tie sided briefs below; coral with cream ties
    C, I, W = "#f2545b", "#c23b48", "#fbeed5"
    cups = []
    for sg in (1, -1):
        x = sg*.82
        cups.append(grp(f"cup{sg}", [ball("o", [x, 4.35, 0], [1.75, 2.3, 1.2], C), ball("i", [x, 4.35, -.05], [1.53, 2.08, .98], I, mode="sub"), box("back", [x, 4.35, -1.5], [3, 3, 3], I, mode="sub"),
                                     {**poly("tri", [(x-.78, 3.75), (x+.78, 3.75), (x+sg*.05+.06, 5.45), (x+sg*.05-.06, 5.45)], -1, 1, C), "mode": "intersect", "blend": .04}]))
    z = .25
    band = [spl("band", [(-2.0, 3.7, -.5, .09), (-1.55, 3.76, .15, .09), (-.82, 3.76, .56, .09), (0, 3.78, .25, .09), (.82, 3.76, .56, .09), (1.55, 3.76, .15, .09), (2.0, 3.7, -.5, .09)], W, .02)]
    halter = [spl(f"halter{sg}", [(sg*.86, 5.38, .24, .08), (sg*.55, 6.0, .0, .08), (0, 6.35, -.15, .08)], W, .02) for sg in (1, -1)]
    halter += [spl(f"neck_end{sg}", [(0, 6.35, -.15, .08), (sg*.42, 6.55, -.15, .08), (sg*.5, 6.2, -.15, .08), (0, 6.32, -.15, .08)], W, .02) for sg in (1, -1)]+[ball("neck_knot", [0, 6.35, -.15], [.3, .26, .24], W)]
    ties = [spl(f"long{sg}", [(sg*2.0, 3.15, -.5, .08), (sg*2.12, 2.5, -.2, .08), (sg*1.75, 1.62, .02, .08)], W, .02) for sg in (1, -1)]
    upper = grp("upper", [*cups, *band, *halter], at=[0, -.55, 0])
    hip = ovals("hip", [(.72, 1.25, .7, 0), (1.1, 1.52, .82, -.04), (1.65, 1.74, .9, -.04), (2.2, 1.70, .86, 0)], C, .4)
    br = grp("briefs", [grp("cloth", hip, blend=.03), wall(hip, .11, I), box("top", [0, 6.65, 0], [20, 10, 20], I, mode="sub", blend=.03),
                        *[cyz(f"leg{sg}", sg*1.9, -.25, 3.0, 2.9, I, mode="sub", blend=.04) for sg in (1, -1)], cutbox("low", C, -.0, blend=.02)])
    F = Cloth(hip)
    wb = over_("edge", hip, [box("b", [0, 1.60, 0], [9, .2, 9], W)], .045, W, .02)
    wbr = grp("edge_ring", [wb, {**grp("in", bigger(hip, -.05, W)), "mode": "sub"}])
    for sg in (1, -1):
        ties += [spl(f"bow{sg}{j}", [(sg*1.74, 1.62, .02, .08), (sg*(2.25), 1.62+dy, .1, .08), (sg*2.2, 1.3+dy, .1, .08), (sg*1.76, 1.6, .02, .08)], W, .02) for j, dy in ((0, .25),)]
        ties += [spl(f"drop{sg}{j}", [(sg*1.74, 1.6, .02, .08), (sg*(1.95+j*.22), 1.0, .12, .08), (sg*(1.98+j*.35), .45+j*.15, .12, .09)], W, .02) for j in (0, 1)]
    return "Coral bikini: two triangle cups on a tie band with halter straps, and briefs tied at both hips", cloth("Synthetic", "synthetic", [upper, *ties, br, wbr]), WARM


# ================================================================ sent back: fur coat and winter jacket
@piece("fur_coat")
def fur_coat():
    # fur coat 85 cm: rows of broad pointed tufts over body and sleeves, so the outline is furry; big fur collar
    C, D, L_ = "#a87447", "#98663c", "#d2aa7c"; T = Top(C, S=8.0, hw=2.15, ww=1.95, cw=2.05, d=.98, r=(.68, .52), end=2.6, out=3.2, wall_=.18)
    y0 = 4.6
    def tuft(n, p, nn, c, k=1.0):
        p, nn = np.array(p, float), np.array(nn, float); down = np.array((0, -1.0, 0))
        a = p-nn*.36*k+np.array((0, .15, 0))*k; b = p+nn*.24*k+down*.95*k
        return spl(n, [(*[float(q) for q in a], .58*k), (*[float(q) for q in b], .10)], c, .04)
    Fb = Cloth(T.torso); tufts = []
    for j, y in enumerate((.85, 1.85, 2.85, 3.85, 4.9, 5.9, 6.9)):
        angs = [a+(14 if j % 2 else -3) for a in (-160, -122, -80, -46, -14, 18, 50, 84, 126, 164)]
        for i, a in enumerate(angs):
            if y > 2.5 and 62 < abs((a+180) % 360-180) < 112: continue
            if y > 6.5 and abs(a) < 60: continue
            if j in (5, 6) and abs((a+180) % 360-180) > 145 or (j == 4 and abs(a) > 160): continue
            P_, N = Fb.at(Fb.az((0, 0)), [(a, y)])
            tufts.append(tuft(f"t{j}_{i}", P_[0], N[0], (C, D)[(j+i//2) % 2]))
    for q, t in T.TU.items():
        sg = 1 if q == "L" else -1
        for j, u in enumerate((.2, .42, .64, .86)):
            for i, az in enumerate((15, 100, 185) if j % 2 else (55, 140, -35)):
                p, n = t.on(u, sg*az); tufts.append(tuft(f"a{q}{j}_{i}", p, n, (C, D)[(j+i) % 2], .85))
    F = T.F; z = lambda x, y: float(F.at(T.fr, [(x, y)])[0][0, 2])
    collar = []
    pts = [(.30, 4.9, .05, .42), (.65, 5.7, .15, .66), (.98, 6.55, .2, .86), (1.15, 7.45, .12, .95), (.90, 8.15, -.35, .9)]
    for sg in (1, -1):
        for i, (x, y, dz, w) in enumerate(pts):
            collar.append(ball(f"col{sg}{i}", [sg*x, y, z(sg*x, y)+dz], [w*1.25, w*1.5, w*.7], L_, blend=.35, rotate=[0, sg*14, -sg*(22+i*4)]))
    collar += [ball(f"colb{i}", [x, 8.35, -.75-.1*(i == 1)], [1.0, .85, .85], L_, blend=.2) for i, x in enumerate((-.6, 0, .6))]
    cuffs = [t.ring("cuff"+q, .95, .34, L_, 0, 360, lift=-.06, m=7, blend=.1) for q, t in T.TU.items()]
    for sg in (1, -1):
        for i in range(7):
            u = i/6*(len(pts)-1); k = min(int(u), len(pts)-2); x, y, dz, w = [pts[k][m]+(pts[k+1][m]-pts[k][m])*(u-k) for m in range(4)]
            collar.append(ball(f"edge{sg}{i}", [sg*(x+w*.62), y-.12, z(sg*x, y)+dz-.02], [.42, .7, .38], L_, rotate=[0, 0, sg*48], blend=.16))
    for q, t in T.TU.items():
        for i in range(6):
            p, n = t.on(.96, 60*i+20, .24); collar.append(ball(f"cf{q}{i}", [float(v) for v in p-n*.12], [.48, .48, .48], L_, blend=.16))
    front = [T.line("front", [(0, y0), (0, 2.4), (0, .2)], "#5a3a22", .16)]
    body = T.done([grp("tufts", tufts, blend=.03), *front], [], vee=[vee_cut(T, y0, .65, "#5a3a22")], neck=T.neck(.66, 7.6)[1], inside="#5a3a22")
    bt = [T.button(f"b{i}", .25, y, "#4a2c18", .2, .42) for i, y in enumerate((4.2, 3.0))]
    return "Fur coat 85 cm: rows of broad pointed tufts in two browns over body and sleeves, big pale fur collar and cuffs", cloth("Fur", "fur", [*body, grp("collar_fur", collar), grp("cuffs", cuffs)], [metal("Wood_buttons", "lumber", bt)]), WARM


@piece("winter_jacket")
def winter_jacket():
    # puffer parka 82 cm: fat padded tubes bulging between seams on body and sleeves, roomy hood with a fur rim, two big patch pockets
    C, D, K, F_, F2, ST = "#d8532f", "#a83a1e", "#33363d", "#cfae82", "#b8936a", "#d5d9de"
    S_ = 7.2
    core = [*ovals("body", [(-.5, 2.0, .9, 0), (2.5, 1.95, .9, 0), (5.3, 2.05, .95, 0), (6.5, 1.7, .72, -.04)], C, .45), spl("shoulder", [(.35, S_, -.1, .45), (1.1, S_-.2, -.09, .47), (1.8, S_-.55, -.07, .5)], C, .3, **m_)]
    tubes = [box(f"tube{i}", [0, y, 0], [2*a, h, 2*b], C, round=.85, blend=.03) for i, (y, h, a, b) in enumerate(((.55, 1.15, 2.22, 1.12), (1.7, 1.2, 2.26, 1.20), (2.9, 1.24, 2.20, 1.18), (4.12, 1.24, 2.22, 1.18), (5.34, 1.24, 2.30, 1.18), (6.45, 1.1, 2.05, .98)))]
    TU = {q: Tube([(sg*1.75, 6.6, -.05, .66), (sg*2.45, 5.4, 0, .66), (sg*2.85, 3.5, .15, .58), (sg*3.05, 1.9, .35, .5)]) for q, sg in (("L", 1), ("R", -1))}
    arms, ends, cuffs = [], [], []
    for q, t in TU.items():
        arms.append(t.shape("core"+q, C, .1))
        for i, u in enumerate((.09, .26, .43, .60, .76, .91)):
            r = float(t.at(u)[3])+.17
            arms.append(box(f"arm{q}{i}", [float(v) for v in t.at(u)[:3]], [2*r, t.len*.185, 2*r], C, round=.9, rotate=euler(basis_y(t.dir(u))), blend=.03))
        e, d = t.at(1)[:3], t.dir(1)
        cuffs.append(rod("cuff"+q, e-d*.1, e+d*.5, .46, K, round_=.25))
        ends.append(rod("bore"+q, e-d*.2, e+d*.8, .34, "#1f2226", mode="sub"))
    base = [*core, *tubes, *arms]
    hc = S_+1.25
    hood_ = [ball("crown", [0, hc, -.45], [3.1, 3.2, 2.7], C), spl("nape", [(0, S_-.3, -.6, .85), (0, S_+.7, -.65, 1.15)], C, .25),
             ball("hollow", [0, hc-.05, -.3], [2.65, 2.8, 2.3], D, mode="sub"), cyz("face", 0, hc-.1, 2.35, 2.65, D, z=1.2, l=2.4, mode="sub", blend=.05)]
    hood = grp("hood", hood_)
    Fh = Cloth(hood_[:2])
    fur = []
    for i in range(26):
        a = 360*i/26
        x, y = 1.27*sn(a), hc-.1+1.42*cs(a)
        if y < S_+.15: continue
        zf = -.45+1.35*math.sqrt(max(.05, 1-(x/1.55)**2-((y-hc)/1.6)**2))
        fur.append(spl(f"fur{i}", [(x, y, zf-.05, .30), (x*1.22, hc-.1+(y-hc+.1)*1.2-.14, zf+.14, .09)], (F_, F2)[i % 2], .06))
        fur.append(ball(f"rim{i}", [x, y, zf-.02], [.52, .52, .5], F_, blend=.1))
    CI = "#7a2c17"
    hollow = {**grp("hollow", [*bigger(core, -.02, CI), cyz("neck", 0, S_+.2, 1.3, 1.6, CI, z=0, l=1.2)]), "mode": "sub"}
    body = grp("body", [grp("cloth", base, blend=.03), hollow, *ends, cutbox("low", C, .0, blend=.04)])
    collar = spl("collar", [(1.1*sn(a), S_+.15+.22*(1-cs(a))*.5, -.15+.85*cs(a), .36) for a in range(20, 341, 40)], C, .1)
    zip_ = [box("placket", [0, 3.3, 1.13], [.42, 5.9, .2], D, round=.3), box("zip", [0, 3.3, 1.23], [.1, 5.7, .1], ST)]
    pk, bt = [], []
    for sg in (1, -1):
        pk += [box(f"pocket{sg}", [sg*1.18, 1.55, 1.15], [1.55, 1.7, .55], "#e26b45", round=.25, rotate=[0, sg*7, 0]), box(f"flap{sg}", [sg*1.18, 2.45, 1.22], [1.65, .55, .60], D, round=.25, rotate=[0, sg*7, 0])]
        bt.append(cyl(f"snap{sg}", [sg*1.18, 2.38, 1.55], .28, .14, ST, axis="z", round=.3))
    bt += [cyl(f"s{i}", [.0, y, 1.28], .26, .12, ST, axis="z", round=.3) for i, y in enumerate((5.9, 4.3))]+[box("pull", [0, 6.0, 1.24], [.2, .5, .12], ST, round=.3)]
    return "Puffer winter jacket 1 m with hood up: fat padded tubes between seams on body and sleeves, roomy hood with a fur rim, two big patch pockets with flaps, snaps and knit cuffs", [layer("Synthetic", "synthetic", U("Jacket", [body, collar, hood, *zip_, *pk, *cuffs]), hollow=True), layer("Fur_hood", "fur", U("Fur", fur)), metal("Steel_snaps", "steel", bt)], WARM


def shrink(i, f):   # drawn at grown-up size; a baby's clothes are this much smaller
    made = OUT[i]
    def small():
        about, layers, *more = made()
        for l in layers: l["shapes"] = [grp("size", l["shapes"], size=f)]
        return (about, layers, *more)
    OUT[i] = small
shrink("onesie", .60); shrink("baby_clothes", .62)
run(__file__)
