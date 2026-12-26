"""HE51 Indian: curved-spire temple, gopuram, great arched portal, domed tomb, stupa, lion pillar.
Usage: python tools/designs/he51.py [type ...]   (writes the candidate number in NUM)

New here: spire() a curved square temple spire cut from four big cylinders, with projecting bands and course lines;
amalaka() a ribbed crown stone; four() the same shapes on all four sides; plan() a square course stepping out twice."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from sh29 import (RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS, CARVED, M, tags, bx, disc, turned, sq, octa, sin, cos, count, R, r4, pointed, cusped, arch_points)
from sh32 import spl, polar, bud, lotus_cap, post_col
from he41 import clean
X, Z, XZ = dict(mirror="x"), dict(mirror="z"), dict(mirror="xz")
C1, D1, E1, J1, V1 = "#c9a684", "#a5835f", "#d8bb98", "#8a6b4c", "#4a3728"      # buff stone, its shade, its light, joints, dark openings

# ---------------------------------------------------------------- shared
def four(n, shapes, **k):
    """Shapes drawn on the +z side, on all four sides (they must be mirror-symmetric in x)."""
    return [grp(n+"_fb", shapes, mirror="z", **k), grp(n+"_lr", [grp("t", shapes, rotate=[0, 90, 0])], mirror="x", **k)]
def plan(n, y0, y1, a, c, p=.45, w=(.70, .38), cone=0., rd=0.):
    """Square course of half size a that steps out twice, by p each, towards the middle of every side."""
    q = dict(cone=cone) if cone else {}; b = lambda m, x, z: box(m, R([0, (y0+y1)/2, 0]), R([2*x, y1-y0, 2*z]), c, round=rd, **q)
    return grp(n, [b("sq", a, a), b("x1", a+p, a*w[0]), b("z1", a*w[0], a+p), b("x2", a+2*p, a*w[1]), b("z2", a*w[1], a+2*p)])
def curve(a, b, h): return (h*h-a*a+b*b)/(2*(a-b))
def half_at(a, b, h, y): d = curve(a, b, h); return math.sqrt((a+d)**2-y*y)-d
def body(n, ax, az, k, h, c):
    """Curved four sided mass: half sizes ax, az at the foot (upright there), k times as much at height h."""
    out = [bx("block", -ax, ax, 0, h, -az, az, c, 0)]       # first, so that the bounds stay small
    for m, a, axis in (("x", ax, "z"), ("z", az, "x")):
        d = curve(a, a*k, h)
        for s in (-1, 1):
            out.append(cyl(f"{m}{s}", R([s*d if m == "x" else 0, 0, s*d if m == "z" else 0]), r4(a+d), r4(2*max(ax, az)+1), c, axis=axis, mode="intersect"))
    return grp(n, out)
def amalaka(n, y, r, h, c, cd, m=24):
    """Ribbed crown stone, middle at y: fat lobes round a core."""
    w = 2*math.pi*r*.80/m*1.12
    return grp(n, [cyl("core", R([0, y, 0]), r4(r*.86), r4(h*.80), cd, round=.2), S("sphere", "lobe", R([0, y, 0]), R([w, h, r*.52]), c, repeat=rad(m, r4(r*.74)))])
def spire(n, a, h, k=.36, p=.09, bands=2, course=0., c=C1, cl=E1, cj=J1, top=True, lobes=16, pot=True, at=(0, 0, 0), **kw):
    """Curved temple spire standing on y 0: half size a, h high, k: size of its top against its foot. Bands step out by p*a towards the middle."""
    sh = [body("b0", a, a, k, h, c)]
    if bands == "z": sh += [body("bz1", a*.55, a*(1+1.4*p), k, h*1.01, cl)]      # one band, on the front only
    elif bands: sh += [body("bx1", a*(1+p), a*.66, k, h, c), body("bz1", a*.66, a*(1+p), k, h, c), body("bx2", a*(1+2*p), a*.32, k, h*1.015, cl), body("bz2", a*.32, a*(1+2*p), k, h*1.015, cl)]
    if course:
        m = int(h*.96/(2*course)); sh.append(box("courses", R([0, h*.49, 0]), R([4*a, course, 4*a]), cj, mode="seam", blend=r4(.036+course*.05), repeat=lin(1, m, 1, 0, r4(2*course), 0)))
    if top:
        b = a*k; r = b*1.62; y = h
        cr = amalaka("crown", y+b*.55, r, b*.80, cl, cj, lobes)
        if lobes < 14: cr["children"][0] = turned("core", [(0, y-.02*h), (b*.95, y-.019*h), (r*.86, y+b*.30), (r*.86, y+b*.75), (0, y+b*.90)], cj)      # small one: neck and core in one
        else: sh.append(turned("neck", [(0, y-.02*h), (b*1.02, y-.019*h), (b*.92, y+b*.22), (0, y+b*.221)], D1))
        sh.append(cr)
        if pot: sh.append(turned("pot", [(0, y+b*.80), (b*.90, y+b*.81), (b*.80, y+b*1.05), (b*.32, y+b*1.22), (b*.28, y+b*1.32), (b*.48, y+b*1.52), (b*.46, y+b*1.72), (b*.18, y+b*1.92), (b*.10, y+b*2.25), (0, y+b*2.5)], c))
    return grp(n, sh, at=R(at), **kw)
def kalash(n, y, s, c=BRASS):
    """Brass pot finial, s high, standing on y."""
    pr = [(0, 0), (.21, .001), (.23, .035), (.13, .075), (.10, .10), (.17, .135), (.245, .19), (.26, .25), (.22, .31), (.13, .36), (.085, .385), (.15, .41), (.15, .44), (.075, .465), (.11, .52), (.115, .56), (.085, .63), (.05, .72), (.028, .84), (0, 1.0)]
    return turned(n, [(a*s, y+b*s) for a, b in pr], c)

def parch(n, a, y0, h, ybot, depth, c, x=0, z=0, **k):
    """sh29.pointed with three shapes: for arches whose straight sides are longer than the curved head."""
    if y0-ybot < h: return pointed(n, a, y0, h, ybot, depth, c, x=x, z=z, **k)
    d = (h*h-a*a)/(2*a); r = a+d
    return grp(n, [cyl("l", R([-d, y0, 0]), r4(r), depth, c, axis="z"), cyl("r", R([d, y0, 0]), r4(r), depth, c, axis="z", mode="intersect"), bx("legs", -a, a, ybot, y0, -depth/2, depth/2, c)], at=R([x, 0, z]), **k)

# ================================================================ PART 1
def temple_nagara():
    C, D, E, J, V = C1, D1, E1, J1, V1
    P = 1.70; H = 5.70; Y = 6.35           # plinth top, wall top, foot of the spire
    pl = lambda y0, y1, a, c, **k: plan(f"m{y0:.2f}", y0, y1, a, c, **k)
    sh = [pl(0, .40, 4.50, D), pl(.39, .72, 4.32, C, cone=.03), pl(.82, 1.10, 4.28, E, rd=.05), pl(1.24, P, 4.10, C, cone=.02),
          pl(.3, Y, 3.90, C), pl(3.72, 4.02, 4.04, D), pl(H-.28, H, 4.06, D), pl(H-.01, H+.16, 4.42, E), pl(H+.15, H+.42, 4.30, C, cone=.05)]
    # walls: niches with roofs on every projection, slim shafts between
    zc, z1, z0 = 4.80, 4.35, 3.90
    def niche(n, x, z, w, y, h, roof=True):
        q = [bx("sill", x-w*1.35, x+w*1.35, y-.14, y, z-.1, z+.20, E), bx("jamb", x-w*1.18, x+w*1.18, y-.01, y+h, z-.1, z+.13, C), bx("hood", x-w*1.45, x+w*1.45, y+h-.01, y+h+.12, z-.1, z+.24, E), bx("hole", x-w*.72, x+w*.72, y+.03, y+h-.12, z-.35, z+1, V, 0, mode="sub")]
        if roof: q[3:3] = [box("gable", R([x, y+h+.11+w*.50, z-.02]), R([w*2.2, w*1.05, .30]), C, cone=.55), ball("knob", R([x, y+h+w*1.18, z]), R([w*.5, w*.55, .28]), E)]
        return grp(n, q)
    up_ = lambda x, z, w: bx(f"up{x}", x-w, x+w, 4.34, 5.10, z-.22, z+1, V, 0)
    sides = [niche("mid_low", 0, zc, .62, 2.05, 1.35), grp("inner", [niche("low", 2.12, z1, .30, 2.15, 1.10)], mirror="x"), grp("outer", [niche("low", 3.32, z0, .27, 2.15, 1.10, False)], mirror="x"),
             bx("shaft", 1.24, 1.40, P, H-.2, zc-.1, zc+.12, E, mirror="x"), bx("shaft1", 2.52, 2.68, P, H-.2, z1-.1, z1+.12, E, mirror="x")]
    sh += four("wall_up", [up_(x, z, w) for x, z, w in ((0, zc, .46), (2.12, z1, .26), (-2.12, z1, .26), (3.32, z0, .22), (-3.32, z0, .22))], mode="sub")+four("wall", sides)
    # the spire and its cluster
    a, k, h = 3.72, .37, 11.6; ha = lambda y: half_at(a, a*k, h, y-Y)
    sh.append(spire("Main", a, h, k, .075, 2, .29, top=False, at=(0, Y, 0)))
    sh += [grp("cushions", [ball(f"c{i}", R([ha(y)-.14, y, ha(y)-.14]), R([.80-.04*i, .42, .80-.04*i]), E) for i, y in enumerate((12.6, 13.9, 15.1, 16.2, 17.15))], mirror="xz")]
    clus = [spire("U1", 2.05, 7.9, .36, .08, "z", .24, at=(0, Y, 2.82), lobes=20),
            bx("bay", -.98, .98, Y-.1, 8.05, 3.4, 4.78, C), bx("bay_foot", -1.10, 1.10, Y-.1, Y+.22, 3.4, 4.94, E), bx("bay_eave", -1.24, 1.24, 7.86, 8.04, 3.4, 5.08, E), bx("bay_eave2", -1.06, 1.06, 8.03, 8.25, 3.4, 4.88, D),
            bx("bay_post", .60, .80, Y+.2, 7.90, 4.6, 4.92, E, mirror="x"), bx("bay_hole", -.46, .46, 6.75, 7.72, 4.2, 6, V, 0, mode="sub"),
            spire("U2", .96, 3.9, .36, .09, "z", at=(0, 8.2, 4.02), lobes=16),
            grp("flank", [spire("f0", .80, 3.7, .38, 0, 0, at=(1.98, Y, 3.92), lobes=12), spire("f1", .66, 3.0, .38, 0, 0, at=(1.68, 9.75, 3.22), lobes=12)], mirror="x")]
    sh += four("cluster", clus)
    sh.append(grp("Corners", [spire("k0", .86, 3.5, .38, 0, 0, at=(3.62, Y, 3.62), lobes=12), spire("k1", .74, 3.1, .38, 0, 0, at=(3.20, 9.45, 3.20), lobes=12)], mirror="xz"))
    # crown
    T = Y+h; b = a*k
    sh += [turned("neck", [(0, T-.1), (1.32, T-.09), (1.32, T+.12), (1.12, T+.40), (1.20, T+.62), (0, T+.621)], D), amalaka("Crown", T+1.02, 1.98, .98, E, J, 32),
           turned("bell", [(0, T+1.40), (1.40, T+1.41), (1.44, T+1.52), (1.30, T+1.66), (1.02, T+1.84), (.72, T+1.98), (.52, T+2.06), (.50, T+2.14), (0, T+2.141)], C), amalaka("Crown2", T+2.26, .70, .32, E, J, 20)]
    # hall in front: moulded like the shrine, a stepped roof, then an open porch with a stair
    A, z0h, z1h, zp = 3.10, 4.2, 9.6, 12.0
    ms = [(0, .40, .60, D), (.39, .72, .42, C), (.1, P-.02, .10, C), (.82, 1.10, .38, E), (1.24, P, .20, C)]
    hall = [bx(f"h{i}", -A-g, A+g, y0, y1, z0h, z1h+g, c) for i, (y0, y1, g, c) in enumerate(ms)]+[bx(f"p{i}", -2.15-g, 2.15+g, y0, y1+.001, z1h, zp+g, c) for i, (y0, y1, g, c) in enumerate(ms)]
    hall += [bx("walls", -A, A, P, H-.3, z0h, z1h, C), bx("foot", -A-.08, A+.08, P, P+.22, z0h, z1h+.08, E), bx("band2", -A-.12, A+.12, 3.72, 4.02, z0h, z1h+.12, D),
             bx("arch", -A-.14, A+.14, H-.52, H-.28, z0h, z1h+.14, D), bx("eave", -A-.62, A+.62, H-.29, H-.12, z0h, z1h+.62, E), bx("eave2", -A-.36, A+.36, H-.13, H+.10, z0h, z1h+.36, C)]
    side = lambda x: grp("sidewall", [grp("t", [niche("n", -1.55, A, .42, 2.05, 1.25), niche("n2", 1.55, A, .42, 2.05, 1.25), box("shafts", R([0, (P+H-.4)/2, A]), R([.18, H-.4-P, .24]), E, repeat=lin(3, 1, 1, 2.3, 0, 0)),
                                          box("lozenge", R([0, 4.62, A]), [.40, .40, .16], E, rotate=[0, 0, 45]), box("lozenge2", R([1.5, 4.62, A]), [.40, .40, .16], E, rotate=[0, 0, 45], mirror="x")], at=[0, 0, 7.15], rotate=[0, 90, 0])], mirror="x")
    hall.append(side(0))
    n = 8; y = H+.08
    for i in range(n):
        t = i/n; g = (A+.22)*math.sqrt(1-(t*.93)**2)**1.15; hh = .52-.012*i
        hall += [box(f"rn{i}", R([0, y+.10, 7.0]), R([2*g-.44, .24, 2*g-.44]), D), box(f"rt{i}", R([0, y+.20+(hh-.18)/2, 7.0]), R([2*g, hh-.18, 2*g]), C if i % 2 else E, cone=.10+.05*t)]
        y += hh-.005
    hall = [grp("Hall", hall), grp("Hall_crown", [amalaka("c", y+.42, 1.05, .52, E, J, 24), turned("cn", [(0, y-.1), (.80, y-.09), (.70, y+.20), (0, y+.201)], D), turned("cb", [(0, y+.60), (.72, y+.61), (.70, y+.72), (.42, y+.86), (.30, y+.92), (0, y+.921)], C)], at=[0, 0, 7.0])]
    yh = y+.9
    # dormer over the porch: a big horseshoe gable on the hall roof
    def horseshoe(n, y, r, z, d, c): return [disc("d", 0, y, r, z-d, z, c), box("tip", R([0, y+r*.86, z-d/2]), R([r*.86, r*.86, d]), c, rotate=[0, 0, 45]), bx("low", -r*1.02, r*1.02, y-r*.95, y-r*.45, z-d, z, c)]
    zg = 11.55
    porch = [bx("roof_beam", -2.20, 2.20, 4.35, 4.75, z1h-.1, zp-.10, D), bx("roof_eave", -2.78, 2.78, 4.74, 4.92, z1h-.1, zp+.45, E), bx("roof1", -2.45, 2.45, 4.91, 5.20, z1h-.1, zp+.12, C), bx("roof2", -2.10, 2.10, 5.19, 5.42, z1h-.1, zp-.12, D), box("roof3", [0, 5.65, 10.7], [4.5, .50, 2.6], E, cone=.12),
             grp("Gable", [*horseshoe("g", 6.55, 1.05, zg, 2.6, C), grp("rim", [*horseshoe("o", 6.55, 1.05, zg+.14, .3, E), disc("i", 0, 6.55, .80, zg-1, zg+1, E, mode="sub")]), disc("sunk", 0, 6.55, .62, zg-.10, zg+1, J, mode="sub"), S("sphere", "petal", R([0, 6.55, zg-.08]), [.26, .46, .20], E, repeat=rad(8, .32, "z")), ball("eye", [0, 6.55, zg-.06], [.30, .30, .26], C)]),
             grp("pillars", [grp("pf", [bx("b", -.27, .27, P, P+.42, -.27, .27, E), S("polygon", "s", [0, P+1.35, 0], [.44, 1.95, .44], C, points=8), bx("m", -.24, .24, P+.98, P+1.22, -.24, .24, E), cyl("r", [0, P+2.12, 0], .27, .16, E, round=.4), bx("cap", -.34, .34, P+2.30, P+2.70, -.34, .34, C), bx("cap2", -.52, .52, P+2.46, P+2.70, -.24, .24, E)], at=[x, 0, z]) for x, z in ((1.75, 11.62), (.95, 11.62), (1.75, 9.95))], mirror="x"),
             bx("bench", 1.52, 2.10, P-.01, P+.55, 9.6, 11.35, C, mirror="x"), bx("bench_top", 1.46, 2.16, P+.54, P+.66, 9.6, 11.40, E, mirror="x")]
    # doorway in the hall's front, room, shrine door
    door = [bx("fr", -1.08, 1.08, P, 4.36, z1h-.1, z1h+.16, E), bx("fr1", -.86, .86, P, 4.05, z1h-.1, z1h+.24, D), bx("fr2", -.98, .98, 4.04, 4.24, z1h-.1, z1h+.30, E)]
    steps = [bx(f"s{i}", -1.35, 1.35, 0, P-.189*i-.02, zp-.6, zp+.40+.34*i, C if i % 2 else E) for i in range(9)]+[grp("cheek", [bx("c", 1.34, 1.80, 0, .85, zp, zp+1.9, C), bx("ct", 1.28, 1.86, .84, 1.0, zp, zp+2.0, E), bx("c2", 1.34, 1.80, 0, .45, zp, zp+3.2, C), bx("c2t", 1.28, 1.86, .44, .58, zp, zp+3.3, E)], mirror="x")]
    sh += hall+[grp("Porch", porch), grp("Door", door), grp("Stair", steps),
                bx("way", -.66, .66, P, 3.86, 8.0, 10.2, V, 0, mode="sub"), bx("room", -2.4, 2.4, P, 4.4, 4.95, 9.0, V, 0, mode="sub"), bx("shrine_door", -.62, .62, P, 3.80, 2.8, 5.2, V, 0, mode="sub"), bx("shrine", -1.7, 1.7, P, 4.6, -1.6, 3.0, V, 0, mode="sub")]
    dz = -4.6
    brass = [kalash("k0", T+2.38, 2.05), grp("k1", [kalash("k", yh, 1.35)], at=[0, 0, 7.0])]
    about = ("Curved-spire temple of buff sandstone, 11 m wide, 21 m long and 22 m high. Mass: a moulded plinth and walls whose plan steps out twice towards the middle of each side; a tall spire whose four faces are cut from big cylinders, with projecting bands and course lines. Added: a cluster of smaller copies of the spire on every side and corner, each with its ribbed crown stone; on top a big ribbed crown stone, a bell and a brass pot. In front (+z) a hall with an eight-tier stepped roof, an open pillared porch under a horseshoe gable, and a stair. Cut: wall niches, windows, the doorway, the hall room and the shrine cell behind it. Empty.")
    return about, tags("temple", ["hindu temple", "shikhara temple", "curved spire temple", "nagara temple", "indian temple", "stone temple"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), "Brass": M("brass", hollow=True)}, setting=["temple"]), \
        [L("Stone", [grp("Temple", sh, at=[0, 0, dz])], .8), L("Brass", [grp("Pots", brass, at=[0, 0, dz])], .25, 1)]

def shala(n, w, d, h, c, cl, cd, at=(0, 0, 0), ends=True, **k):
    """Small shrine with a barrel roof along x, standing on y 0: w wide, d deep, h high; a horseshoe gable on its front."""
    r = d*.56; yb = h*.50
    sh = [box("cell", R([0, h*.21, 0]), R([w*.90, h*.42, d*.86]), cd), box("posts", R([0, h*.21, 0]), R([w*.13, h*.42, d*.96]), c, repeat=lin(4, 1, 1, r4(w*.27), 0, 0)), box("eave", R([0, h*.44, 0]), R([w*1.06, h*.10, d*1.10]), cl, round=.2),
          S("cylinder", "barrel", R([0, yb+h*.06, 0]), R([2*r*.92, w*.92, h*.74]), c, axis="x"),
          disc("gable", 0, yb+h*.13, h*.29, 0, d*.66, cl), disc("gable_eye", 0, yb+h*.13, h*.17, d*.4, d*.70, cd)]
    if ends: sh.append(S("sphere", "knobs", R([0, h*.98, 0]), R([h*.11, h*.22, h*.11]), cl, repeat=lin(3, 1, 1, r4(w*.27), 0, 0)))
    return grp(n, sh, at=R(at), **k)
def kuta(n, w, h, c, cl, cd, at=(0, 0, 0), **k):
    """Small square shrine with a domed roof."""
    return grp(n, [box("cell", R([0, h*.21, 0]), R([w*.88, h*.42, w*.88]), c), box("eave", R([0, h*.44, 0]), R([w*1.08, h*.10, w*1.08]), cl, round=.2),
                   turned("dome", [(0, h*.46), (w*.40, h*.461), (w*.38, h*.52), (w*.49, h*.60), (w*.48, h*.68), (w*.36, h*.78), (w*.18, h*.84), (w*.09, h*.87), (w*.13, h*.92), (w*.05, h*.98), (0, h*1.05)], c)], at=R(at), **k)
def gopuram():
    C, D, E, J, V = "#c6a07c", "#b08066", "#d8b792", "#8a5f4a", "#3f2e25"
    G, GD, GL = "#c4a27c", "#a5835f", "#d6b994"            # lower storeys: plainer buff stone
    W0, B0 = 8.55, 5.20                                    # half width and half depth of the wall storey
    sh = []
    def course(n, y0, y1, g, c, cone=0., rd=0.):
        q = dict(cone=cone) if cone else {}
        return [box(n, R([0, (y0+y1)/2, 0]), R([2*(W0+g), y1-y0, 2*(B0+g)]), c, round=rd, **q), box(n+"c", R([0, (y0+y1)/2, 0]), R([2*3.05+2*g, y1-y0, 2*(B0+g+.45)]), c, round=rd, **q)]
    sh += course("foot", 0, .55, 1.15, GD)+course("base", .54, 2.15, .85, G)+course("base_cap", 2.05, 2.35, 1.02, GL)+course("slope", 2.34, 3.05, .85, G, .06)+course("roll", 3.04, 3.42, .42, GL, 0, .06)+course("neck", 3.41, 3.75, .18, GD)+course("shelf", 3.74, 3.95, .34, GL)
    sh += course("wall", 3.9, 7.7, 0, G)+course("arch", 7.35, 7.70, .16, GD)+course("eave", 7.69, 7.95, .62, GL)+course("eave2", 7.94, 8.45, .50, G, .035)
    # low panels and tall wall niches between pilasters
    lowp = [bx(f"lp{i}", x-.62, x+.62, .86, 1.82, 5.85, 7, GD, 0) for i, x in enumerate((4.75, 6.35, 7.95, -4.75, -6.35, -7.95))]
    sh += [grp("low_f", lowp, mirror="z", mode="sub"), grp("low_s", [bx(f"ls{i}", 9.2, 10.5, .86, 1.82, z-.70, z+.70, GD, 0) for i, z in enumerate((-4.0, -2.0, 0, 2.0, 4.0))], mirror="x", mode="sub")]
    def wniche(w, z): return [bx("body", -w, w, 4.45, 6.55, z-.2, z+.16, GL), bx("sill", -w*1.2, w*1.2, 4.32, 4.50, z-.2, z+.26, GL), bx("hole", -w*.62, w*.62, 4.55, 6.10, z-.30, z+1, GD, 0, mode="sub"), bx("hood", -w*1.25, w*1.25, 6.40, 6.58, z-.2, z+.30, GL), pointed("crest", w*.80, 6.62, w*1.1, 6.5, .40, G, z=z+.02)]
    sh += [grp("pil_f", [box("p", R([0, 5.65, B0]), R([.26, 3.5, .30]), GL, repeat=lin(4, 1, 1, 1.68, 0, 0)), box("pc", R([0, 7.12, B0]), R([.46, .22, .44]), G, repeat=lin(4, 1, 1, 1.68, 0, 0)),
                    grp("n0", wniche(.46, B0), at=[-1.68, 0, 0]), grp("n1", wniche(.46, B0), at=[1.68, 0, 0])], at=[5.86, 0, 0], mirror="x")]
    sh[-1] = grp("wall_front", [sh[-1]], mirror="z")
    sh.append(grp("wall_side", [grp("t", [box("p", R([0, 5.65, W0]), R([.26, 3.5, .30]), GL, repeat=lin(6, 1, 1, 1.95, 0, 0)), box("pc", R([0, 7.12, W0]), R([.46, .22, .44]), G, repeat=lin(6, 1, 1, 1.95, 0, 0)), grp("n0", wniche(.50, W0)), grp("n1", wniche(.46, W0), at=[3.9, 0, 0]), grp("n2", wniche(.46, W0), at=[-3.9, 0, 0])], rotate=[0, 90, 0])], mirror="x"))
    # seven tiers of shrines
    ys = [8.44, 10.82, 13.04, 15.10, 17.00, 18.74, 20.32, 21.76]
    zt = lambda i: i/7
    for i in range(7):
        y, h = ys[i], ys[i+1]-ys[i]; W, B = 8.35-3.45*zt(i), 5.05-2.40*zt(i); q = lambda n, y0, y1, g, c, **k: bx(f"{n}{i}", -W-g, W+g, y+y0*h, y+y1*h, -B-g, B+g, c, **k)
        s = h*.95; w = .96*(1-.36*zt(i)); cw = 2.30-1.02*zt(i)                 # shrine height, corner shrine width, half width of the middle bay
        sh += [q("wall", -.05, 1.0, -w*.86, D), q("sill", -.02, .08, .02, E), q("eave", .80, .90, -w*.36, E, rd=.03), box(f"eave_up{i}", R([0, y+.95*h, 0]), R([2*(W-w*.42), .12*h, 2*(B-w*.42)]), C, cone=.03)]
        y1 = y+.07*h; zc = B-w*.50; xs = (W+cw)/2-w*.1; sw = (W-cw)*(.50 if i < 5 else .52)
        sh += [kuta(f"corner{i}", w, s, C, E, D, (W-w*.50, y1, zc), mirror="xz"), shala(f"front{i}", sw, w, s, C, E, J, (xs, y1, zc), ends=i < 5, mirror="xz")]
        sh.append(grp(f"side{i}", [grp("t", [shala("s", B*.95, w, s, C, E, J, (0, y1, W-w*.50))], rotate=[0, 90, 0])], mirror="x"))
        sh.append(grp(f"pil{i}", [box("p", R([xs, y+h*.42, B-w*.80]), R([w*.20, h*.80, w*.26]), C, repeat=lin(4, 1, 1, r4((W-cw)*.245), 0, 0))], mirror="xz"))
        z = B+.16; o = cw*.27
        sh.append(grp(f"bay{i}", [bx("mass", -cw*.80, cw*.80, y, y+h*.92, B-w-.3, z, C), bx("foot", -cw*.92, cw*.92, y, y+h*.12, B-w, z+.22, E), bx("eave", -cw*1.0, cw*1.0, y+h*.80, y+h*.91, B-w-.2, z+.30, E, .05), box("roof", R([0, y+h*.97, B-w*.3]), R([1.7*cw, h*.16, w*1.5]), C, cone=.12),
                                  bx("post", cw*.40, cw*.52, y+h*.1, y+h*.82, B-w, z+.16, E, mirror="x"), bx("wing", cw*.64, cw*.76, y+h*.1, y+h*.82, B-w, z+.10, E, mirror="x"),
                                  (pointed("hole", o, y+h*.50, o*1.05, y+h*.14, 1.5, V, z=z, mode="sub") if i < 6 else bx("hole", -o, o, y+h*.14, y+h*.68, z-.8, z+1, V, 0, mode="sub"))], mirror="z"))
    # great barrel roof, its horseshoe ends with horns, a medallion in the middle of both faces
    T = ys[7]; W, B = 4.75, 2.45
    sh += [bx("t_base", -W-.05, W+.05, T-.05, T+.30, -B, B, E), bx("t_neck", -W+.08, W-.08, T+.25, T+.80, -B+.45, B-.45, D), bx("t_pil", -.09, .09, T+.25, T+.80, B-.55, B-.32, C, repeat=lin(9, 1, 1, 1.0, 0, 0), mirror="z"), bx("t_eave", -W-.12, W+.12, T+.78, T+.98, -B-.12, B+.12, E, .05)]
    R_ = 2.42; yc = T+1.25; el = lambda n, r, x0, x1, c, **k: S("cylinder", n, R([(x0+x1)/2, yc, 0]), R([2*r, x1-x0, 2*r*1.02]), c, axis="x", **k)
    sh += [grp("Barrel", [el("b", R_, -W+.15, W-.15, C), bx("ridge", -W+.15, W-.15, yc+1.9, yc+R_+.14, -.32, .32, E, .1), bx("flat", -9, 9, T-3, T+.95, -5, 5, C, 0, mode="sub"),
                          box("rows", R([0, yc, 0]), [12, .06, .30], J, mode="seam", blend=.045, repeat=rad(28, R_, "x")), box("cols", R([0, yc, 0]), R([.31, 8, 8]), J, mode="seam", blend=.045, repeat=lin(15, 1, 1, .62, 0, 0))])]
    sh.append(grp("Ends", [grp("e", [el("o", R_+.30, W-.35, W+.28, E), el("sunk", R_-.42, W+.10, W+1, D, mode="sub"), bx("flat", 0, 9, T-3, T+.95, -5, 5, C, 0, mode="sub")]), el("boss", .95, W, W+.24, E), el("boss2", .60, W, W+.36, C),
                           S("sphere", "leaf", R([W+.12, yc, 0]), R([.34, .85, .42]), C, repeat=rad(12, 1.52, "x")),
                           spl("horn", [(W-.05, yc+R_+.10, 0, .42), (W-.02, yc+R_+.55, 0, .34), (W+.04, yc+R_+.95, 0, .33), (W+.20, yc+R_+1.22, 0, .30), (W+.46, yc+R_+1.22, 0, .22), (W+.56, yc+R_+1.02, 0, .13)], E),
                           spl("horn_b", [(W-.05, yc+R_+.80, 0, .30), (W-.28, yc+R_+1.12, 0, .22), (W-.46, yc+R_+1.10, 0, .12)], E)], mirror="x"))
    zf = B+.10
    sh.append(grp("Medallion", [bx("step", -1.35, 1.35, T-.02, T+1.05, B-.6, zf+.12, C), bx("step_top", -1.50, 1.50, T+.80, T+1.05, B-.6, zf+.26, E), disc("d", 0, T+1.90, 1.05, .9, zf+.10, E), box("tip", R([0, T+2.76, 1.70]), R([.82, .82, 2*(zf+.10-1.70)]), E, rotate=[0, 0, 45]), disc("sunk", 0, T+1.90, .78, zf-.10, zf+1, D, mode="sub"),
                                S("sphere", "petal", R([0, T+1.90, zf-.06]), R([.32, .56, .24]), C, repeat=rad(8, .44, "z")), ball("eye", R([0, T+1.90, zf-.02]), [.36, .36, .30], E)], mirror="z"))
    # the passage: moulded frame of three steps, lintel, posts inside
    F = B0+.45
    fr = [bx("f0", -2.45, 2.45, 0, 7.30, F-.6, F+.24, G), bx("f1", -2.15, 2.15, 0, 7.02, F-.6, F+.36, GL), bx("f2", -1.85, 1.85, 0, 6.74, F-.6, F+.30, GD), bx("lintel", -2.75, 2.75, 7.28, 7.68, F-.6, F+.44, GL), bx("foot", 1.62, 2.55, 0, .95, F-.6, F+.98, GL, mirror="x"), bx("foot2", 1.70, 2.45, .94, 1.35, F-.6, F+.62, G, mirror="x")]
    sh.append(grp("Frame", fr, mirror="z"))
    sh += [bx("notch", -1.62, 1.62, -1, 1.4, F+.40, 9, GD, 0, mode="sub", mirror="z"), bx("passage", -1.60, 1.60, -1, 6.40, -9, 9, GD, 0, mode="sub"), bx("hall", -2.6, 2.6, .30, 7.0, -3.0, 3.0, GD, 0, mode="sub"),
           grp("inner_posts", [bx("p", 2.15, 2.62, .25, 7.05, 0, .5, G), bx("c", 1.95, 2.62, 6.2, 7.05, -.1, .6, GL)], at=[0, 0, 1.1], mirror="xz")]
    brass = [kalash(f"k{i}", yc+R_+.05, 1.75 if i == 0 else 1.45) if i == 0 else grp(f"k{i}", [kalash("k", yc+R_+.05, 1.45)], at=[1.12*i, 0, 0], mirror="x") for i in range(4)]
    about = ("Gate tower of a South Indian temple, 19.5 m wide, 13 m deep and 27 m high. Mass: a high moulded base and a wall storey of buff stone, then seven storeys that shrink evenly, and a barrel roof. Added on every storey: small domed shrines on the corners, small barrel-roofed shrines between them on all sides, pilasters behind, and a middle bay with a window; niches are plain, without figures. Top: a barrel roof with tile lines, horseshoe gables with curled horns at both ends, a medallion front and back, seven brass pots on the ridge. Cut: a passage 3.2 m wide and 6.4 m high right through, with a wider hall inside, wall niches and low panels. Front and back are alike.")
    return about, tags("gate", ["gopuram", "temple gate", "temple tower", "south indian temple", "gate tower", "gopura"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True), "Brass": M("brass", hollow=True)}, setting=["temple"]), [L("Stone", sh, .8), L("Brass", brass, .25, 1)]

def lobed(n, a, y0, h, ybot, lobes, depth, c, x=0, z=0, g=0., **k):
    """Prism (along z) of a pointed arch whose edge is cut into `lobes` round lobes a flank; g grows it. The top lobe pair ends in the arch's own point."""
    d = (h*h-a*a)/(2*a); r = a+d; top = math.atan2(h, d); step = r*top/(lobes+1.05); lr = step*.58+g; hh = h*1.05
    pts = arch_points(a, y0, h, [(i+.45)*step/(r*top) for i in range(lobes)])
    return grp(n, [pointed("core", a+g*.7, y0, hh+g*1.5, ybot, depth, c)]+[cyl(f"l{i}", R([px-lr*.25, py-lr*.12, 0]), r4(lr), depth, c, axis="z", mirror="x") for i, (px, py) in enumerate(pts)], at=R([x, 0, z]), **k)
def rose(n, x, y, z, r, c, cd, m=8):
    return grp(n, [cyl("rim", [0, 0, 0], r, r*.30, c, axis="z"), cyl("sunk", [0, 0, r*.2], r*.84, r*.30, cd, axis="z", mode="sub"), S("sphere", "petal", [0, 0, r*.05], R([r*.40, r*.52, r*.22]), c, repeat=rad(m, r4(r*.50), "z")), ball("eye", [0, 0, r*.10], R([r*.36, r*.36, r*.24]), c)], at=R([x, y, z]))
def gate_iwan():
    C, D, E, J = RED, RED_D, RED_L, RED_J; V = "#4b2a25"
    W, F, H = 8.05, 2.90, 15.1; Bk = -2.90          # half width, front and back face, top of the wall
    sh = [bx("plinth", -W-.45, W+.45, 0, .42, Bk-.45, F+.45, D), bx("plinth2", -W-.28, W+.28, .41, .62, Bk-.28, F+.28, E), bx("body", -W, W, .6, H, Bk, F, C)]
    # both faces: framed borders, a band of carved lozenges, four blind niches a side
    AX, Y0, AH = 4.45, 7.55, 5.10
    def face():
        z = F; q = []
        q += [grp("sunk", [bx("s", -7.60, 7.60, .3, 14.45, z-.12, z+1, C, 0), grp("keep", [bx("k", -7.38, 7.38, .3, 14.23, z-.6, z+2, C, 0)], mode="sub")], mode="sub"),
              grp("line2", [bx("s", -5.62, 5.62, .3, 12.98, z-.12, z+1, C, 0), bx("k", -5.40, 5.40, .1, 12.76, z-.6, z+2, C, 0, mode="sub")], mode="sub"),
              bx("band", -7.05, 7.05, 13.28, 14.02, z-.14, z+1, D, 0, mode="sub")]
        q += [grp("loz", [grp("l", [box("d", [0, 0, 0], [.42, .42, .20], E, rotate=[0, 0, 45])], repeat=lin(13, 1, 1, 1.08, 0, 0))], at=R([0, 13.65, z-.10])),
              S("sphere", "buds", R([0, 13.65, z-.10]), [.26, .52, .22], E, repeat=lin(12, 1, 1, 1.08, 0, 0))]
        nic = [bx("panel", 5.92, 7.08, y0, y0+2.12, z-.14, z+1, D, 0) for y0 in (2.55, 5.12, 7.69, 10.26)]
        q.append(grp("npanels", nic, mirror="x", mode="sub"))
        one = [pointed("frame", .46, 1.12, .66, .16, .30, C, z=z-.09), pointed("hole", .31, 1.06, .46, .28, 1.0, D, z=z+.32, mode="sub"), bx("sill", -.52, .52, .08, .20, z-.2, z+.08, E), ball("bud", R([0, 1.86, z-.10]), [.20, .24, .16], E)]
        q.append(grp("niches", [grp("n", one, repeat=lin(1, 4, 1, 0, 2.57, 0))], at=[6.50, 2.55+1.5*2.57, 0], mirror="x"))
        return q
    fc = face(); subs = [x for x in fc if x.get("mode") == "sub"]; adds = [x for x in fc if x.get("mode") != "sub"]
    sh += [grp("Cuts", [{k: v for k, v in x.items() if k != "mode"} for x in subs], mirror="z", mode="sub"), grp("Adds", adds, mirror="z")]
    # the great arch: a lobed edge, then the vault behind it stepping in three times to the back wall
    zb = -.55
    sh += [grp("arch_band", [lobed("o", AX, Y0, AH, 2.0, 7, .5, E, z=F-.10, g=.20), bx("clip", -6, 6, 2.0, 13.2, F-1, F+.16, E, 0, mode="intersect")]),
           lobed("mouth", AX, Y0, AH, .62, 7, 1.0, C, z=F, mode="sub"),
           pointed("vault0", AX+.12, Y0, AH+.02, .62, 1.10, D, z=F-1.0, mode="sub"), pointed("vault1", AX-.12, Y0, AH-.18, .62, 2.0, C, z=F-1.5, mode="sub"), pointed("vault2", AX-.40, Y0, AH-.46, .62, 2.0, C, z=F-2.1, mode="sub"), pointed("vault3", AX-.68, Y0, AH-.74, .62, 3.45, C, z=zb+1.725, mode="sub")]
    # back wall of the vault: impost band, a framed doorway, side niches, a window with a sill, fan ribs
    zw = zb
    bw = [bx("impost", -4.6, 4.6, 7.25, 7.55, zw-.2, zw+.22, E), bx("impost2", -4.6, 4.6, 7.05, 7.27, zw-.2, zw+.12, D),
          bx("doorframe", -2.55, 2.55, .6, 7.06, zw-.2, zw+.26, C), bx("doorsink", -2.30, 2.30, .1, 6.82, zw+.14, zw+1, D, 0, mode="sub")]
    for i, y0 in enumerate((1.30, 4.25)):
        bw.append(grp(f"bn{i}", [bx("fr", -.52, .52, y0, y0+2.45, zw-.1, zw+.14, E), bx("si", -.42, .42, y0+.12, y0+2.33, zw+.04, zw+1, D, 0, mode="sub"), pointed("in", .30, y0+1.45, .46, y0+.3, .30, C, z=zw)], at=[3.12, 0, 0], mirror="x"))
    wf = [pointed("fr", .86, 9.15, 1.15, 7.95, .60, E, z=zw), bx("sill", -1.15, 1.15, 7.90, 8.12, zw-.1, zw+.50, E), S("cube", "brk", R([0, 7.80, zw+.2]), [.16, .30, .40], C, repeat=lin(5, 1, 1, .48, 0, 0))]
    side = [pointed("sf", .56, 8.75, .80, 7.95, .34, E, z=zw, x=2.20), pointed("sh", .40, 8.72, .60, 8.10, .5, D, z=zw+.26, x=2.20, mode="sub")]
    sh += [grp("Backwall", bw), grp("Window", wf), grp("Side_niches", side, mirror="x")]
    # doorway right through, lobed; window hole into the upper room, room above the passage
    sh += [grp("door_rim", [lobed("o", 1.78, 4.55, 1.95, 1.0, 4, .5, E, z=zw+.12, g=.14), bx("clip", -2.28, 2.28, .7, 6.80, zw-.2, zw+.30, E, 0, mode="intersect")]),
           lobed("door", 1.78, 4.55, 1.95, -.5, 4, 1.2, D, z=zw, mode="sub"), pointed("passage", 1.95, 4.60, 2.0, -.5, 6, D, z=-4.05, mode="sub"), bx("floor_cut", -1.78, 1.78, -.5, .7, -5, 5, D, 0, mode="sub"),
           pointed("win", .60, 9.10, .88, 8.12, 2.0, V, z=zw-.3, mode="sub")]
    # back face: a plain pointed arch round the passage, a row of blind arches above
    zk = Bk
    bk = [bx("kf", -2.95, 2.95, .6, 8.15, zk-.24, zk+.1, C), bx("ks", -2.65, 2.65, .1, 7.85, zk-1, zk-.12, D, 0, mode="sub"), grp("rim", [pointed("o", 2.18, 4.60, 2.35, .6, .5, E, z=zk-.05), bx("cl", -3, 3, .6, 8, zk-.26, zk+.3, E, 0, mode="intersect")])]
    sh += [grp("Back", bk), pointed("kpass", 1.95, 4.60, 2.0, -.5, 2.5, D, z=zk, mode="sub")]
    ba = [bx("fr", -1.10, 1.10, 8.75, 12.35, zk-.14, zk+.1, E), bx("si", -.95, .95, 8.90, 12.20, zk-1, zk-.04, D, 0, mode="sub"), pointed("a", .74, 10.65, 1.05, 9.05, .24, C, z=zk), pointed("h", .52, 10.60, .80, 9.25, .60, V, z=zk-.1, mode="sub")]
    sh += [grp("Back_windows", [grp("b0", ba), grp("b1", ba, at=[3.05, 0, 0]), grp("b2", ba, at=[-3.05, 0, 0])]), grp("Back_side", [bx("p", 3.55, 4.95, 2.55, 7.85, zk-.12, zk+.1, E), bx("ps", 3.70, 4.80, 2.70, 7.70, zk-1, zk-.02, D, 0, mode="sub"), pointed("pa", .42, 6.10, .66, 2.95, .20, C, z=zk, x=4.25)], mirror="x")]
    # low benches with panels in front
    sh.append(grp("Bench", [bx("b", 2.70, W+.35, 0, 1.95, F-.2, F+1.05, C), bx("bf", 2.62, W+.43, 0, .34, F-.2, F+1.22, D), bx("bt", 2.60, W+.45, 1.94, 2.16, F-.2, F+1.18, E), bx("bp0", 3.05, 5.30, .58, 1.70, F+.95, F+2, D, 0, mode="sub"), bx("bp1", 5.65, 7.90, .58, 1.70, F+.95, F+2, D, 0, mode="sub"), bx("bf0", 3.30, 5.05, .80, 1.48, F+.8, F+1.01, E), bx("bf1", 5.90, 7.65, .80, 1.48, F+.8, F+1.01, E)], mirror="x"))
    sh.append(grp("Steps", [bx("s0", -2.61, 2.61, 0, .14, F-.2, F+1.05, D), bx("s1", -2.61, 2.61, 0, .28, F-.2, F+.72, E), bx("s2", -2.61, 2.61, 0, .42, Bk-.45, F+.40, D)]))
    # sides: tall blind arches
    sd = [bx("fr", -1.15, 1.15, 2.2, 13.9, W-.1, W+.14, E), bx("si", -.95, .95, 2.4, 13.7, W+.02, W+1, D, 0, mode="sub"), bx("mid", -1.1, 1.1, 7.75, 8.05, W-.1, W+.14, E), pointed("a", .72, 5.85, 1.1, 2.75, .20, C, z=W), pointed("b", .72, 11.45, 1.1, 8.35, .20, C, z=W)]
    sh.append(grp("Sides", [grp("t", sd, rotate=[0, 90, 0])], mirror="x"))
    # cornice, merlons, corner shafts
    sh += [bx("neck", -W-.08, W+.08, 14.55, 14.72, Bk-.08, F+.08, E), bx("cor0", -W-.22, W+.22, H-.02, H+.22, Bk-.22, F+.22, E), bx("cor1", -W-.36, W+.36, H+.21, H+.42, Bk-.36, F+.36, C), bx("roof", -W-.05, W+.05, H+.40, H+.62, Bk-.05, F+.05, D)]
    p = 1.06; yM = H+.60
    def mer(m, z): return [grp("m", [pointed("leaf", .45, yM+.75, .72, yM-.1, .46, C, z=z), pointed("rim", .28, yM+.72, .46, yM+.35, .14, D, z=z+.23, mode="sub"), bx("slot", -.05, .05, yM+.42, yM+.90, z-1, z+1, V, 0, mode="sub")], repeat=lin(m, 1, 1, p, 0, 0))]
    sh += [grp("Merlons", mer(14, F-.20), mirror="z"), grp("Merlons_side", [grp("t", mer(4, W-.20), rotate=[0, 90, 0])], mirror="x")]
    sh.append(bx("walk", -W+.42, W-.42, H+.35, yM+.12, Bk+.42, F-.42, D))
    TX, TZ = W+.12, F+.12
    tw = [S("polygon", "shaft", [0, 8.3, 0], [.92, 16.2, .92], C, points=8), S("polygon", "foot", [0, .75, 0], [1.42, 1.5, 1.42], D, points=8), S("polygon", "foot2", [0, 1.60, 0], [1.28, .24, 1.28], E, points=8), S("polygon", "ring", [0, 8.3, 0], [1.20, .26, 1.20], E, points=8, repeat=lin(1, 5, 1, 0, 3.35, 0)),
          turned("cap", [(0, 16.3), (.48, 16.31), (.70, 16.55), (.70, 16.72), (.50, 16.80), (.44, 16.95), (.53, 17.15), (.56, 17.35), (.50, 17.62), (.34, 17.86), (.20, 18.02), (.14, 18.12), (.24, 18.22), (.22, 18.34), (.08, 18.48), (0, 18.72)], E),
          S("sphere", "leaves", [0, 16.98, 0], [.27, .40, .15], C, repeat=rad(10, .48))]
    sh.append(grp("Corner_towers", [grp("t", tw, at=R([TX, 0, TZ]), rotate=[0, 0, 0])], mirror="xz"))
    sh += [grp("Roses", [rose("r", 4.42, 12.02, F+.02, .56, E, D)], mirror="x")]
    about = ("Great gate portal of red sandstone, 18 m wide, 7 m deep and 18.7 m high. Mass: one thick wall block on a plinth with an eight-sided slender shaft on every corner, ringed and ending in a bud. Cut in the front: a pointed arch 9 m wide with a lobed edge, a vault behind it that steps in three times to a back wall, and through that a lobed doorway 3.6 m wide that runs right through the gate. Cut in the faces: border lines, a band of plain lozenges and buds, four blind niches on each side. Added: an impost band, a window and side niches in the vault, two rosettes, panelled benches beside the steps, a cornice and leaf-shaped merlons all round. The back has a plain framed passage and three windows, the sides tall blind arches. No door leaves.")
    return about, tags("gate", ["iwan", "pishtaq", "mughal gate", "portal", "monumental gate", "red sandstone gate", "arched gateway"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True)}, setting=["palace", "fortress"]), [L("Stone", sh, .8)]

# ================================================================ PART 2
def flight(n, w, rise, run, m, c, cl, at, turn=0):
    """Straight stair of m risers going up towards -z; its foot (front edge of the first step) at `at`. One step repeated along the slope."""
    a = math.degrees(math.atan2(rise, run)); s = math.hypot(rise, run)
    hh = rise*m; step = box("step", R([0, 0, 0]), R([w, hh, run*2.2]), c)          # nose at its upper front edge, solid down to the ground
    y, z = rise-hh/2, -run*1.1                                          # middle of the first step
    k = grp("line", [grp("st", [grp("lv", [step], rotate=[r4(-a), 0, 0])], repeat=lin(1, 1, m, 0, 0, r4(s)))], at=R([0, y+rise*(m-1)/2, z-run*(m-1)/2]), rotate=[r4(a), 0, 0])
    k["mode"] = "intersect"; k = grp("keep", [bx("clip", -w/2, w/2, 0, rise*m, -run*m-.3, 0, c, 0), k])
    return grp(n, [k], at=R(at), **({"rotate": [0, turn, 0]} if turn else {}))
def taj():
    C, D, E, J = MAR, MAR_D, MAR_L, "#9c9488"; K = "#6f6a63"                 # marble, its shade, its light, dark inlay lines, shaded openings
    TH, TA = 4.2, 23.0; A, ch = 17.0, 4.6; Y = TH; HW = 14.2; dg = (2*A-ch)/math.sqrt(2)
    k8 = cos(22.5); oc = lambda n, y0, y1, ap, c, **q: octa(n, y0, y1, ap/k8, c, **q)
    sh = [sq("t_foot", 0, .45, TA+.35, D, 0), sq("t_foot2", .44, .75, TA+.18, E, 0), sq("terrace", .7, TH-.02, TA, C, 0), sq("t_string", TH-.62, TH-.42, TA+.12, E, 0), sq("t_top", TH-.30, TH, TA+.25, E, 0)]
    m = 15; p = 2*TA/m
    tf = [box("strip", R([0, 2.15, TA]), R([.34, 2.9, .24]), E, repeat=lin(m+1, 1, 1, r4(p*.995), 0, 0)), box("panel", R([0, 2.12, TA]), R([p*.64, 2.0, .16]), D, repeat=lin(m, 1, 1, r4(p*.995), 0, 0)), box("panel2", R([0, 2.12, TA]), R([p*.48, 1.62, .26]), C, repeat=lin(m, 1, 1, r4(p*.995), 0, 0))]
    sh += four("t_face", tf)
    # stair let into the front of the terrace
    n = 24; run = .30; zs = TA+.4
    sh += [bx("stair_cut", -3.2, 3.2, -.1, TH+.5, TA-n*run+.3, TA+2, D, 0, mode="sub"), flight("Stair", 6.5, TH/n, run, n, C, E, (0, 0, zs)), grp("Stair_side", [bx("s", 3.2, 3.75, TH-.05, TH+.55, TA-n*run+.2, TA+.25, E, 0), bx("e", 3.10, 3.85, .4, TH+.75, TA-.55, TA+.45, C, 0), bx("ec", 3.02, 3.93, TH+.74, TH+.92, TA-.63, TA+.53, E, 0)], mirror="x")]
    # tomb: a square with cut corners
    def cham(n, y0, y1, g, c, **k): return grp(n, [sq("s", y0, y1, A+g, c, 0), grp("d", [sq("t", y0-1, y1+1, dg+g, c, 0)], rotate=[0, 45, 0], mode="intersect")], **k)
    sh += [cham("m0", Y-.05, Y+.35, .42, D), cham("m1", Y+.34, Y+.95, .22, E), cham("mass", Y+.9, Y+HW, 0, C), cham("line", Y+7.05, Y+7.30, .12, E), cham("cor0", Y+HW-.75, Y+HW-.45, .14, D), cham("cor1", Y+HW-.30, Y+HW, .30, E), cham("par", Y+HW-.01, Y+HW+.85, .02, C), cham("par2", Y+HW+.84, Y+HW+1.05, .20, E)]
    def bay(n, x, z, hw, y0, ys, rise, dep=1.7, full=True):
        """Framed niche: a raised frame, a sunk field with a blossom on each side, a deep pointed opening with a rim, a dark screen in its back."""
        t = ys+rise; w = hw+.55
        q = [bx("fr", -w-.22, w+.22, y0, t+.95, -.4, .16, E, 0), bx("fs", -w, w, y0-.1, t+.73, .05, 1, J, 0, mode="sub"), bx("field", -w+.10, w-.10, y0, t+.63, -.4, .10, C, 0),
             parch("rim", hw+.16, ys, rise+.20, y0+.02, .60, E, z=-.12), parch("hole", hw, ys, rise, y0+.02, 2*dep, D, z=.2, mode="sub"),
             parch("scr_f", hw*.66, ys-.55, rise*.74, y0, .5, E, z=-dep+.05), parch("scr", hw*.50, ys-.60, rise*.58, y0+.30, .62, K, z=-dep+.05),
             S("sphere", "bud", R([w*.74, t+.02, .10]), R([.62, .62, .22]), E, mirror="x")]
        return grp(n, q, at=R([x, Y, z]))
    AX, YS, AR = 4.55, 8.7, 5.7; zp = A+.55; pw = 6.55; ph = 19.4
    xb = (pw+A-ch)/2+.05
    front = [bx("pish", -pw, pw, Y, Y+ph, A-3.6, zp, C, 0), bx("p_foot", -pw-.12, pw+.12, Y, Y+.95, A-3.6, zp+.16, E, 0),
             bx("p_fr", -pw+.28, pw-.28, Y+.9, Y+ph-1.15, zp-.2, zp+.14, E, 0), bx("p_fs", -pw+.62, pw-.62, Y+.5, Y+ph-1.50, zp+.02, zp+1, J, 0, mode="sub"), bx("p_in", -pw+1.42, pw-1.42, Y+.9, Y+ph-2.30, zp-.3, zp+.12, J, 0), bx("p_field", -pw+1.56, pw-1.56, Y+.9, Y+ph-2.44, zp-.2, zp+.17, C, 0),
             parch("rim", AX+.24, Y+YS, AR+.30, Y+.9, .8, E, z=zp-.12), parch("mouth", AX, Y+YS, AR, Y+.02, 2.4, D, z=zp+.2, mode="sub"), parch("vault", AX-.35, Y+YS, AR-.42, Y+.02, 6.8, C, z=zp+.05, mode="sub"),
             S("sphere", "rose", R([3.55, Y+YS+AR-.55, zp+.14]), [1.15, 1.15, .30], D, mirror="x"), S("sphere", "rose_e", R([3.55, Y+YS+AR-.55, zp+.24]), [.50, .50, .26], E, mirror="x"),
             S("sphere", "studs", R([0, Y+ph-1.90, zp+.03]), [.62, .34, .16], E, repeat=lin(11, 1, 1, .98, 0, 0)),
             bx("p_cor", -pw-.10, pw+.10, Y+ph-.75, Y+ph-.50, A-3.7, zp+.14, D, 0), bx("p_cap", -pw-.22, pw+.22, Y+ph-.22, Y+ph+.10, A-3.8, zp+.28, E, 0)]
    zb = zp-3.35                                            # back wall of the great niche
    front += [bx("b_band", -AX, AX, Y+7.0, Y+7.35, zb-.3, zb+.22, E, 0), bx("b_fr", -2.35, 2.35, Y, Y+6.6, zb-.3, zb+.20, E, 0), bx("b_fs", -2.10, 2.10, Y-.1, Y+6.35, zb+.05, zb+1, J, 0, mode="sub"), bx("b_field", -2.02, 2.02, Y, Y+6.27, zb-.3, zb+.10, C, 0), parch("b_door", 1.35, Y+3.4, 1.75, Y+.02, 2.6, K, z=zb-.4, mode="sub"),
              parch("b_win_f", 1.75, Y+9.3, 2.35, Y+7.9, .5, E, z=zb), parch("b_win", 1.42, Y+9.3, 1.95, Y+8.2, .56, K, z=zb), S("cube", "grille", R([0, Y+9.6, zb+.26]), [.16, 2.9, .14], E, repeat=lin(4, 1, 1, .56, 0, 0)), S("cube", "grille2", R([0, Y+9.4, zb+.26]), [2.5, .16, .12], E, repeat=lin(1, 4, 1, 0, .60, 0)),
              grp("b_side", [bx("f", 2.75, 3.95, Y+1.1, Y+6.3, zb-.2, zb+.12, E, 0), bx("s", 2.92, 3.78, Y+1.3, Y+6.1, zb+.02, zb+1, D, 0, mode="sub")], mirror="x")]
    front.append(grp("bays", [bay("low", xb, A, 1.75, .95, 3.75, 2.05), bay("up", xb, A, 1.75, 7.30, 9.70, 2.05)], mirror="x"))
    # the same holes cut out of the block behind (a cut inside a group only acts there)
    hb = lambda x, z: grp("hb", [parch("lo", 1.75, 3.75, 2.05, .97, 3.4, D, z=.2), parch("up", 1.75, 9.70, 2.05, 7.32, 3.4, D, z=.2)], at=R([x, Y, z]))
    sh += four("Holes", [parch("vault", AX-.35, Y+YS, AR-.42, Y+.02, 6.8, C, z=zp+.05), parch("door", 1.35, Y+3.4, 1.75, Y+.02, 2.6, K, z=zb-.4), grp("m", [hb(xb, A)], mirror="x")], mode="sub")
    sh.append(grp("Corner_holes", [grp("t", [hb(0, dg)], rotate=[0, 45, 0])], mirror="xz", mode="sub"))
    sh += four("Face", front)
    sh.append(grp("Corner", [grp("t", [bay("low", 0, dg, 1.75, .95, 3.75, 2.05), bay("up", 0, dg, 1.75, 7.30, 9.70, 2.05)], rotate=[0, 45, 0])], mirror="xz"))
    # slender shafts on every edge, ending in a bud
    def shaft(n, x, z, top, r=.30):
        return grp(n, [cyl("s", R([0, (Y+top)/2, 0]), r, top-Y, C), S("cylinder", "rings", R([0, Y+(top-Y)*.5, 0]), R([2*r+.24, .22, 2*r+.24]), E, repeat=lin(1, 4, 1, 0, r4((top-Y)*.27), 0)),
                       turned("bud", [(0, top-.05), (r*1.1, top-.04), (r*1.75, top+.30), (r*1.75, top+.42), (r*1.1, top+.55), (r*1.45, top+.95), (r*1.40, top+1.30), (r*.7, top+1.72), (r*.35, top+1.90), (r*.6, top+2.05), (r*.2, top+2.35), (0, top+2.75)], E)], at=R([x, 0, z]))
    e = A+.02; sh.append(grp("Shafts", [shaft("a", A-ch, e, Y+HW+1.6), shaft("b", e, A-ch, Y+HW+1.6), shaft("c", pw+.02, zp+.05, Y+ph+.9), shaft("d", zp+.05, pw+.02, Y+ph+.9)], mirror="xz"))
    # four kiosks on the roof
    yk = Y+HW+.3; ka = 2.75; cut = lambda n, a: grp(n, [parch("p", .78, yk+3.05, 1.0, yk+.95, 9, D)], rotate=[0, a, 0], mode="sub")
    kio = [oc("k0", yk-.4, yk+.60, ka+.40, C), oc("k1", yk+.59, yk+.85, ka+.55, E), grp("k_walls", [oc("o", yk+.8, yk+4.6, ka, C), oc("room", yk+.95, yk+4.0, ka-.55, D, mode="sub"), *[cut(f"c{a}", a) for a in (0, 45, 90, 135)]]),
           grp("k_eave", [S("polygon", "e", [0, 0, 0], R([2*(ka+1.15)/k8, .55, 2*(ka+1.15)/k8]), E, points=8, cone=.20)], at=R([0, yk+4.72, 0]), rotate=[0, 22.5, 0]), oc("k_drum", yk+4.9, yk+5.65, ka-.15, C), oc("k_band", yk+5.55, yk+5.80, ka+.02, E),
           turned("k_dome", [(0, yk+5.7), (2.42, yk+5.71), (2.62, yk+6.10), (2.72, yk+6.60), (2.68, yk+7.10), (2.50, yk+7.60), (2.20, yk+8.05), (1.80, yk+8.45), (1.32, yk+8.78), (.85, yk+9.02), (.48, yk+9.25), (0, yk+9.45)], C), S("sphere", "k_leaf", R([0, yk+8.88, 0]), [.52, .34, .95], E, repeat=rad(14, .95)), S("sphere", "k_foot", R([0, yk+5.98, 0]), [.70, .60, .24], E, repeat=rad(20, 2.52))]
    sh.append(grp("Kiosks", [grp("k", kio, at=R([10.55, 0, 10.55]))], mirror="xz"))
    # drum, onion dome, lotus
    yd = Y+HW+.3; y0 = Y+21.0; Rm = 9.15; ym = y0+4.4
    sh += [oc("roof", yd-.5, yd+.9, 10.2, D), turned("drum", [(0, yd), (8.75, yd+.01), (8.75, yd+1.5), (8.45, yd+1.7), (8.45, y0-1.35), (8.62, y0-1.25), (8.75, y0-.95), (8.62, y0-.65), (8.25, y0-.5), (8.25, y0+.1), (0, y0+.11)], C),
           cyl("d_band", R([0, y0-2.75, 0]), 8.56, .9, E), S("cube", "d_studs", R([0, y0-2.75, 0]), [.95, .46, .30], J, repeat=rad(36, 8.52)), cyl("d_line", R([0, yd+2.75, 0]), 8.58, .24, E)]
    pf = [(Rm*cos(t), ym+5.3*sin(t)) for t in (-50, -38, -26, -13, 0)]+[(Rm*cos(t), ym+10.7*sin(t)) for t in (9, 18, 27, 36, 45, 53, 60, 66)]
    r1, y1 = pf[-1]; pf += [(r1*.83, y1+.55), (r1*.66, y1+1.10), (r1*.50, y1+1.75), (r1*.36, y1+2.5)]
    top = pf[-1][1]
    dm = [turned("shell", [(0, pf[0][1]-.6), (pf[0][0]-.05, pf[0][1]-.59)]+pf+[(0, top+.01)], C)]
    sh.append(grp("Dome", dm))
    sh.append(S("sphere", "dome_foot", R([0, y0+.55, 0]), [1.36, 1.05, .50], E, repeat=rad(40, 8.12)))
    sh.append(S("sphere", "lotus", R([0, y1+.05, 0]), [1.30, .75, 2.5], E, repeat=rad(16, r4(r1*.86)))); sh.append(turned("lotus_top", [(0, top-1.3), (r1*.74, top-1.29), (r1*.62, top-.75), (r1*.40, top-.10), (r1*.36, top+.10), (0, top+.11)], D))
    # chamber inside
    sh += [oc("chamber", Y, Y+11.0, 6.2, C, mode="sub"), bx("way", -1.34, 1.34, Y, Y+4.2, 5.0, zb-.2, K, 0, mode="sub")]
    gilt = "#b98f3c"; brass = [kalash("k", top-.05, 6.3, gilt), grp("ks", [kalash("k", yk+9.25, 1.9, gilt)], at=[10.55, 0, 10.55], mirror="xz")]
    about = ("Great domed tomb of white marble on a terrace, 47 m square and 48 m high. Mass: a panelled terrace 4.2 m high with a stair let into its front, a square block with cut corners, a round drum and a swelling onion dome. On each side a tall portal block with a pointed vault, a doorway and a pierced window at its back; beside it and on the cut corners deep pointed niches in two storeys, framed with thin dark inlay lines. Added: slender shafts with buds on all edges, four eight-sided kiosks with domes round the drum, a ring of leaves under the dome, a lotus on top, gilded finials. Only the front door leads in, to an eight-sided chamber. The four free-standing towers are a piece of their own.")
    return about, tags("mausoleum", ["taj mahal", "marble tomb", "domed tomb", "mughal tomb", "palace", "marble palace", "mosque"], "ground", {"Marble": M("marble", finish=["carved"], hollow=True), "Brass": M("brass", finish=["gilded"], hollow=True)}, setting=["palace", "garden"]), [L("Marble", sh, .45), L("Brass", brass, .25, 1)]

def torana():
    """Carved gate of the stupa, facing +z, centred on the origin: 4.9 m wide, 7.4 m high, 2.3 m clear."""
    C, D, E, J = "#c9a684", "#a5835f", "#dcc09d", "#8a6b4c"; X0 = 1.48; ys = (4.55, 5.42, 6.29)
    post = [bx("foot", -.40, .40, 0, .30, -.40, .40, D), bx("shaft", -.30, .30, .2, 3.62, -.30, .30, C), bx("shaft_up", -.25, .25, 4.2, 6.75, -.25, .25, C),
            S("cube", "panels", R([0, 1.95, .30]), [.44, .78, .08], D, mirror="z", repeat=lin(1, 3, 1, 0, .98, 0)),
            S("sphere", "rosettes", R([0, 1.95, .34]), [.34, .34, .10], E, mirror="z", repeat=lin(1, 3, 1, 0, .98, 0)), S("sphere", "rosettes_x", R([.30, 1.95, 0]), [.10, .40, .34], E, mirror="x", repeat=lin(1, 3, 1, 0, .98, 0)),
            S("cube", "bands", R([0, 2.44, 0]), [.68, .09, .68], E, repeat=lin(1, 4, 1, 0, .98, 0)),
            turned("bell", [(0, 3.58), (.30, 3.59), (.42, 3.68), (.43, 3.78), (.34, 3.92), (.27, 4.02), (0, 4.03)], E), bx("abacus", -.42, .42, 4.0, 4.22, -.36, .36, C)]
    sh = [grp("Posts", [grp("p", post, at=[X0, 0, 0])], mirror="x")]
    Ra = 11.0
    for i, y in enumerate(ys):
        cy = y-Ra+.30; w = 2.18
        sh.append(grp(f"beam{i}", [grp("b", [bx("clip", -w, w, y-.35, y+.40, -.24, .24, C, 0), cyl("o", R([0, cy, 0]), Ra+.05, 2, C, axis="z", mode="intersect"), cyl("i", R([0, cy, 0]), Ra-.42, 3, C, axis="z", mode="sub")]),
                                   grp("lip", [bx("clip", -w, w, y-.35, y+.50, -.30, .30, E, 0), cyl("o", R([0, cy, 0]), Ra+.09, 2, E, axis="z", mode="intersect"), cyl("i", R([0, cy, 0]), Ra-.02, 3, E, axis="z", mode="sub")]),
                                   disc("scroll", w, y+.0, .30, -.27, .27, E, mirror="x"), grp("coil", [disc("o", w, y, .215, .22, .5, D), disc("i", w, y, .13, 0, 1, D, mode="sub")], mirror="xz", mode="sub"), disc("eye", w, y, .06, -.31, .31, C, mirror="x"),
                                   S("sphere", "flowers", R([0, y+.08, .24]), [.34, .25, .12], E, mirror="z", repeat=lin(5, 1, 1, .46, 0, 0))]))
    for i in (0, 1): sh.append(S("cube", f"uprights{i}", R([0, ys[i]+.46, 0]), [.12, .56, .22], C, repeat=lin(5, 1, 1, .42, 0, 0)))
    sh.append(grp("Brackets", [spl("arm", [(X0+.26, 3.35, 0, .10), (X0+.52, 3.62, 0, .12), (X0+.66, 3.98, 0, .12), (X0+.66, 4.38, 0, .10)], E), ball("leaf", R([X0+.40, 3.30, 0]), [.26, .30, .24], C)], mirror="x"))
    yw = 7.16; sh += [bx("seat", -.36, .36, 6.60, 6.78, -.20, .20, D), grp("Wheel", [disc("o", 0, yw, .42, -.09, .09, E), disc("i", 0, yw, .31, -1, 1, E, mode="sub"), S("cube", "spokes", R([0, yw, 0]), [.055, .30, .10], C, repeat=rad(12, .18, "z")), disc("hub", 0, yw, .11, -.13, .13, C)]),
                      grp("Tops", [bx("b", X0-.28, X0+.28, 6.60, 6.82, -.24, .24, E), almond("leaf", R([X0, 7.14, 0]), .20, .38, .16, C), ball("n", R([X0, 7.10, 0]), [.16, .16, .26], E)], mirror="x")]
    return sh
def stupa():
    C, D, E, J = "#c4a27c", "#a5835f", "#d8bb98", "#8a6b4c"; B = "#bd9a78"
    RV = 11.60; ym, Rd = 2.55, 7.75; cyd = 3.05; g = 1.62
    sh = [cyl("floor", [0, .10, 0], 12.25, .20, D), bx("gate_floor", -2.6, 2.6, 0, .20, 10, 13.7, D), grp("floor_ring", [cyl("a", [0, .2, 0], 10.4, .3, J), ], mode="seam", blend=.03)]
    # round terrace and the dome of coursed stone
    sh += [turned("drum", [(0, .1), (9.45, .11), (9.45, .42), (9.25, .50), (9.05, ym-.36), (0, ym-.35)], C), turned("drum_top", [(0, ym-.40), (9.12, ym-.39), (9.38, ym-.26), (9.38, ym-.08), (9.28, ym), (0, ym+.001)], E)]
    dome = [turned("dome", [(0, 1.5), (Rd, 1.501)]+[(Rd*cos(t), cyd+7.0*sin(t)) for t in (0, 8, 16, 24, 32, 40, 48, 56, 63, 69)]+[(0, cyd+7.0*sin(69)+.02)], B)]
    top = cyd+7.0*sin(69)
    dome += [S("cube", "courses", [0, 6.0, 0], [18, .52, 18], J, mode="seam", blend=.035, repeat=lin(1, 7, 1, 0, 1.04, 0))]
    sh.append(grp("Dome", dome)); sh.append(turned("dome_foot", [(0, ym-.1), (Rd+.28, ym-.09), (Rd+.28, ym+.22), (Rd+.12, ym+.34), (0, ym+.341)], E))
    # railings: round posts row, three lens rails, a heavy rounded coping
    def rail(n, r, y0, h, m, w, t, rails=3, cut=()):
        k = [box("posts", R([0, y0+h*.44, 0]), R([w, h*.90, t]), E, repeat=rad(m, r))]
        for i in range(rails):
            y = y0+h*(.20+.235*i); k.append(grp(f"rail{i}", [turned("o", [(0, y-h*.085), (r+t*.10, y-h*.084), (r+t*.36, y), (r+t*.10, y+h*.084), (0, y+h*.085)], C), cyl("i", R([0, y, 0]), r-t*.22, h*.3, C, mode="sub")]))
        k.append(grp("cope", [turned("o", [(0, y0+h*.83), (r+t*.62, y0+h*.831), (r+t*.66, y0+h*.90), (r+t*.40, y0+h*.98), (r+t*.10, y0+h), (0, y0+h*1.001)], E), cyl("i", R([0, y0+h*.9, 0]), r-t*.58, h*.6, E, mode="sub")]))
        return grp(n, k+[bx(f"gap{i}", *c, C, 0, mode="sub") for i, c in enumerate(cut)])
    sh.append(rail("Vedika", RV, .15, 2.55, 60, .42, .36, 3, [(-1.78, 1.78, .2, 4, 8, 14)]))
    sh.append(rail("Terrace_rail", 9.0, ym-.02, 1.05, 52, .24, .22, 2, [(-1.0, 1.0, ym+.01, 5, 7, 11)]))
    # railing arms that join the gate
    arm = [bx("p0", 1.60, 1.96, .15, 2.62, 11.15, 11.6, E), bx("p1", 1.60, 1.96, .15, 2.62, 12.3, 12.62, E), S("cube", "bars", R([1.78, 1.22, 11.8]), [.20, .34, 1.4], C, repeat=lin(1, 3, 1, 0, .62, 0)), bx("cope", 1.54, 2.02, 2.28, 2.70, 11.15, 12.62, E, .2)]
    sh.append(grp("Arms", arm, mirror="x"))
    # double stair against the drum in front
    n = 14; rise = (ym-.2)/n; run = .255; zc = 9.45; wd = 1.20
    sh += [bx("landing", -1.15, 1.15, .1, ym, 8.2, zc+wd/2, C), bx("landing_top", -1.22, 1.22, ym-.14, ym+.005, 8.2, zc+wd/2+.08, E)]
    L_ = run*n; an = math.degrees(math.atan2(ym-.2, L_)); hy = math.hypot(ym-.2, L_)
    fl = lambda s: grp(f"stair{s}", [flight("f", wd, rise, run, n, D, E, (0, .2, L_+1.15)), grp("para", [box("p", [0, 0, 0], R([.22, .82, hy]), E), box("c", [0, .43, 0], R([.32, .14, hy+.1]), C)], at=R([-wd/2*s, .2+(ym-.2)/2+.32, 1.15+L_/2]), rotate=[r4(an), 0, 0]), bx("newel", -wd/2*s-.19, -wd/2*s+.19, .1, 1.45, L_+.90, L_+1.28, E)], at=[0, 0, zc], rotate=[0, 90*s, 0])
    sh += [fl(1), fl(-1), grp("Landing_rail", [bx("p", .98, 1.22, ym-.05, ym+1.15, zc+wd/2-.14, zc+wd/2+.10, E, mirror="x"), S("cube", "b", R([0, ym+.62, zc+wd/2-.02]), [2.1, .24, .13], C, repeat=lin(1, 2, 1, 0, .42, 0)), bx("c", -1.26, 1.26, ym+1.03, ym+1.22, zc+wd/2-.17, zc+wd/2+.13, E, .2)])]
    # square railing on top, core, mast and three stone umbrellas
    a = 1.55; y = top-.12
    q = [S("cube", "posts", R([0, y+.72, a]), [.24, 1.44, .22], E, repeat=lin(5, 1, 1, r4(a/2), 0, 0)), S("cube", "bars", R([0, y+.78, a]), [2*a, .26, .13], C, repeat=lin(1, 3, 1, 0, .40, 0)), bx("cope", -a-.18, a+.18, y+1.38, y+1.62, a-.18, a+.18, E, .15)]
    sh += [sq("h_floor", y-.35, y+.14, a+.35, D), *four("Harmika", q), sq("core", y, y+.95, .72, C), sq("core2", y+.90, y+1.12, .86, E), octa("mast", y+1.0, y+4.05, .19, C)]
    for i, (yy, r) in enumerate(((y+2.05, 1.62), (y+2.90, 1.26), (y+3.68, .90))):
        sh.append(turned(f"umbrella{i}", [(0, yy-.14), (r*.96, yy-.139), (r, yy-.08), (r, yy+.05), (r*.72, yy+.17), (r*.38, yy+.25), (.24, yy+.29), (.22, yy+.40), (0, yy+.401)], E if i % 2 == 0 else C))
    sh.append(turned("tip", [(0, y+3.9), (.22, y+3.91), (.30, y+4.12), (.24, y+4.30), (.12, y+4.42), (.14, y+4.52), (.05, y+4.72), (0, y+4.85)], E))
    sh.append(grp("Gate", torana(), at=[0, .1, 12.95]))
    about = ("Great stupa of buff sandstone, 24 m across and 14 m high. Mass: a paved round floor, a round terrace 2.5 m high and on it a solid flattened dome with course lines. Added: a stone railing right round, posts with three lens-shaped rails and a heavy rounded coping, open only at the gate; a smaller railing on the terrace; a double stair against the terrace in front with sloping parapets; on top a square railing round a stone chest, a mast and three stone umbrellas. In front (+z) one carved gate: two square posts with rosette panels, three bowed beams with scroll ends, uprights, a wheel and two leaf points.")
    return about, tags("stupa", ["great stupa", "buddhist shrine", "buddhist monument", "relic mound", "sanchi stupa", "burial mound"], "ground", {"Stone": M("sandstone", finish=["carved"], hollow=True)}, setting=["temple"]), [L("Stone", sh, .8)]

def lion_quarter(P):
    """One of four lions sitting back to back: chest, forelegs, head and mane, its back on the axis, facing +z; paws on y 0, about 1.6 m high."""
    from he01 import Field, frame
    C, G, D, E = P; s_ = lambda n, pts, c=C, b=.02, **k: spl(n, pts, c, **{"blend": b, **k}); b_ = lambda n, at, d, c=C, b=.03, **k: ball(n, R(at), R(d), c, blend=b, **k)
    trunk = [b_("chest", (0, .70, .27), (.60, .84, .54)), b_("breast", (0, .82, .40), (.42, .52, .32), b=.06), b_("neck", (0, 1.10, .24), (.50, .56, .46), b=.06), b_("shoulder", (.225, .66, .30), (.22, .52, .36), b=.04, **X), b_("belly", (0, .30, .24), (.44, .50, .36), b=.05), b_("haunch", (.27, .24, .30), (.22, .46, .42), b=.03, **X)]
    legs = [s_("leg", [(.185, .62, .44, .105), (.180, .42, .50, .088), (.178, .24, .525, .074), (.178, .10, .535, .076)], b=.03, **X), b_("knee", (.180, .40, .555), (.13, .17, .10), b=.03, **X), b_("paw", (.178, .065, .600), (.185, .135, .25), b=.02, **X),
            *[b_(f"toe{i}", (.178+dx, .050, .700-abs(dx)*.4), (.062, .092, .105), b=.008, **X) for i, dx in enumerate((-.060, 0, .060))]]
    hy, hz = 1.265, .40; h = lambda x, y, z: (x, hy+y, hz+z)
    head = [b_("skull", h(0, .02, 0), (.40, .42, .42), b=.04), b_("brow_mass", h(0, .10, .13), (.31, .17, .20), b=.03), b_("cheek", h(.115, -.05, .11), (.17, .22, .24), b=.03, **X), box("muzzle", R(h(0, -.035, .215)), [.200, .125, .22], C, round=.7, blend=.03), b_("pad", h(.055, -.045, .300), (.135, .115, .13), b=.02, **X),
            box("jaw", R(h(0, -.205, .175)), [.185, .070, .22], C, round=.7, blend=.03), b_("chin", h(0, -.215, .265), (.125, .075, .08), b=.02)]
    det = [grp("mouth", [box("gape", R(h(0, -.135, .28)), [.25, .080, .24], G, round=.3)], mode="sub", blend=.008), s_("tongue", [h(0, -.175, .10)+(.045,), h(0, -.165, .22)+(.042,), h(0, -.160, .275)+(.028,)], D, 0),
           s_("fang", [h(.066, -.090, .315)+(.020,), h(.066, -.130, .318)+(.012,)], E, 0, **X), s_("fang_low", [h(.055, -.185, .270)+(.018,), h(.055, -.140, .275)+(.010,)], E, 0, **X), box("teeth", R(h(0, -.100, .335)), [.085, .026, .022], E),
           s_("bridge", [h(0, .085, .20)+(.050,), h(0, .035, .285)+(.044,), h(0, .015, .325)+(.040,)], C, .02), b_("nose", h(0, .010, .350), (.105, .070, .065), D, .008), b_("nostril", h(.030, .000, .378), (.030, .024, .03), G, .003, mode="sub", **X),
           b_("socket", h(.092, .060, .215), (.105, .080, .09), G, .008, mode="sub", **X), b_("eye", h(.090, .056, .206), (.084, .072, .084), E, 0, **X), cyl("iris", R(h(.094, .054, .250)), .017, .03, G, axis="z", mode="sub", mirror="x"), s_("lid", [h(.045, .055, .238)+(.011,), h(.090, .104, .240)+(.015,), h(.142, .070, .195)+(.011,)], C, .004, **X),
           s_("brow", [h(.026, .105, .240)+(.022,), h(.085, .142, .228)+(.028,), h(.150, .115, .165)+(.018,)], C, .008, **X), *[s_(f"whisker{i}", [h(.050, y, .355)+(.010,), h(.110, y+.004, .315)+(.010,), h(.135, y+.010, .26)+(.010,)], G, .003, mode="sub", **X) for i, y in enumerate((-.030, -.062))],
           grp("ear", [ball("o", [0, 0, 0], [.13, .15, .07], C), ball("i", [0, -.005, .030], [.075, .095, .05], G, mode="sub")], at=R(h(.222, .175, .045)), rotate=[0, 22, -38], size=1.15, **X)]
    # mane: overlapping locks laid on the surface in rows, a ruff round the face and rows down the chest
    F = Field(trunk+head[:3]); locks = []; j = 0
    def lock(rays, w, mid=False):          # a pointed lock through the surface points of the rays, fat above, thin at its tip
        nonlocal j
        pts = []
        for (o, d), f in zip(rays, (.55, 1, .80, .22)):
            p, nn = F.hit(np.array(o, float), np.array(d, float)/np.linalg.norm(d)); pts.append((*(p+nn*w*(.10 if f > .3 else .30)), w*f))
        locks.append(spl(f"lock{j}", pts, D if j % 4 == 1 else C, **({} if mid else X))); j += 1
    for i, a in enumerate((14, 40, 66, 92, 118, 144)):          # ruff: locks swept back from the face
        rays = []
        for t, back in enumerate((.02, -.09, -.20, -.30)):
            d = np.array([sin(a+t*9), cos(a+t*9), 0]); o = np.array(h(0, 0, .10+back)); rays.append((o+d*(1.2 if a < 100 else .36), -d))
        lock(rays, .068)
    for y, xs in ((1.10, (64, 90)), (.98, (0, 20, 46, 74)), (.85, (10, 34, 60)), (.72, (0, 22, 48))):
        for a in xs: lock([((2*sin(a+dx), y-dy, .10+2*cos(a+dx)), (-sin(a+dx), 0, -cos(a+dx))) for dy, dx in ((0, 0), (.08, 0), (.16, 2*(a > 0)), (.235, 6*(a > 0)))], .076, a == 0)
    return [grp("Body", trunk+legs+head+det), *locks]
def column_ashoka():
    P = ("#cdb28d", "#8d7352", "#bd9f78", "#dfc7a4"); C, G, D, E = P; B = "#b99a74"
    base = [sq("b0", 0, .24, 1.70, "#a88a66", .01), sq("b1", .23, .46, 1.38, B, .01), sq("b2", .45, .68, 1.06, "#a88a66", .01), sq("plinth", .67, .98, .76, B, .02),
            grp("joints", [box("jx", R([.85, 0, 0]), [1.70, 1.35, 9], G), ], mode="seam", blend=.014), grp("joints2", [box("jz", R([0, 0, .55]), [9, 1.35, 1.10], G)], mode="seam", blend=.014)]
    y0, y1 = .96, 6.05
    sh = [turned("shaft", [(0, y0), (.60, y0+.001), (.62, y0+.06), (.60, y0+.13), (.515, y0+.17), (.500, y0+.24), (.475, 2.6), (.440, 4.4), (.400, y1-.10), (.400, y1+.06), (0, y1+.07)], C)]
    # bell of hanging petals between two rope rings
    bell = [(.40, y1+.02), (.52, y1+.05), (.60, y1+.13), (.615, y1+.23), (.575, y1+.36), (.500, y1+.50), (.430, y1+.64), (.395, y1+.76), (.385, y1+.84)]
    sh += [turned("bell", [(0, y1+.01)]+bell+[(0, y1+.86)], G), grp("petals", [spl(f"p{i}", [(*polar(r-.026, 360*(i+.5)/16, y), w) for (r, y), w in zip(bell[1:], (.050, .092, .100, .092, .080, .068, .060, .056))], C) for i in range(4)], mirror="xz"),
           grp("petals_low", [spl(f"q{i}", [(*polar(r-.022, 360*i/16, y), w) for (r, y), w in zip(bell[1:5], (.022, .040, .040, .018))], E) for i in range(5)], mirror="xz"),
           turned("ring0", [(0, y1-.08), (.43, y1-.079), (.465, y1-.035), (.43, y1+.01), (0, y1+.011)], E), S("sphere", "rope", R([0, y1+.88, 0]), [.105, .105, .09], E, repeat=rad(26, .40)), cyl("rope_core", R([0, y1+.88, 0]), .40, .08, D)]
    ya = y1+.93; yb = ya+.46; r = .70
    sh += [turned("abacus", [(0, ya), (r-.05, ya+.001), (r+.03, ya+.03), (r+.03, ya+.07), (r-.03, ya+.09), (r-.03, yb-.09), (r+.03, yb-.07), (r+.03, yb-.02), (r+.01, yb), (0, yb+.001)], C)]
    ym = (ya+yb)/2
    wheel = [disc("rim", 0, ym, .165, .3, r+.045, E), disc("rim_in", 0, ym, .122, r-.015, 2, D, mode="sub"), S("cube", "spokes", R([0, ym, r-.03]), [.020, .11, .09], E, repeat=rad(12, .068, "z")), disc("hub", 0, ym, .040, .3, r+.048, E)]
    sh += [grp(f"wheel{a}", [grp("t", wheel, rotate=[0, a, 0])]) for a in (0, 90, 180, 270)]
    # between the wheels a standing leaf with two side leaves
    leaf = [ball("mid", R([0, ym, r-.02]), [.10, .27, .07], E), ball("side", R([.085, ym-.03, r-.03]), [.075, .19, .07], E, rotate=[0, 0, -28], mirror="x"), ball("dot", R([.205, ym, r-.055]), [.07, .07, .06], E, mirror="x")]
    sh.append(grp("leaves", [grp("t", leaf, rotate=[0, 45, 0])], mirror="xz"))
    q = lion_quarter(P); sh.append(grp("Lions", [ball("core", [0, .78, 0], [.62, 1.30, .62], C)]+[grp(f"lion{a}", q, rotate=[0, a, 0]) for a in (0, 90, 180, 270)], at=R([0, yb-.004, 0])))
    about = ("Free-standing pillar of polished buff stone, 9 m high, on three square steps. Mass: one slightly tapering round shaft on a ring foot. Capital: a bell of sixteen long hanging petals between two rings, a round drum with four twelve-spoked wheels and leaf sprays between them, and on it four lions sitting back to back, looking to +z, -z and both sides: straight forelegs with toes, open jaws, and manes of overlapping locks laid in rows. One lion is built and turned round the axis three times.")
    return about, tags("column", ["ashoka pillar", "lion pillar", "lion capital", "victory column", "stone pillar", "monument"], "ground", {"Stone": M("sandstone", finish=["polished"]), "Stone_steps": M("sandstone")}, setting=["temple", "town"]), [L("Stone", sh, .32), L("Stone_steps", base, .8)]

IA = "indian/architecture/"
TYPES = {"temple_nagara": "buildings", "gopuram": "gates", "gate_iwan": "gates", "taj": "buildings", "stupa": "buildings", "column_ashoka": "monuments"}
NUM = {}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t]()
        d = ROOT/IA/TYPES[t]/t/"candidates"/f"{NUM.get(t, 'c01')}.json"; d.parent.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d, "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
