"""HE50 Indian statues and seats: brass elephant, Nandi, Ganesha, Nataraja; Buddha, temple dancer, lion throne, howdah.
Usage: python tools/designs/he50.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, rot, euler
from beasts import Hide, lay, groove, front, side, back, over, look, unit, shade, tone
from he44 import elephant, elephant_head, rings_on, ear, beads, DOWN, CARVED, tags, bx, turned, sq, sin, cos, count
from he41 import clean
from people import Tube, SDF, Person, Coat, put, basis, bigger, rod, lens, oval_lathe, oval_ring, snap, hair_cap, ribbon, V as VV
from sh29 import BUFF, BUFF_D, BUFF_L, BUFF_J
X, XZ = dict(mirror="x"), dict(mirror="xz")
V = lambda *a: np.array(a, float)
r4 = lambda v: round(float(v), 4)
BRS = dict(C="#a5803a", G="#5a4019", D="#8a6829", E="#c6a052")

def dense(pts, m=4):
    """More places along a path of (a, b) on a surface, so that no chord dives under the skin."""
    q = curve([[*p, 0] if len(p) < 3 else p for p in pts], m); q = q[[0]+[i for i in range(1, len(q)) if np.linalg.norm(q[i]-q[i-1]) > 1e-9]]; return [tuple(p[:2]) for p in q]
def spread(r, n): return list(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r))
def heads(at, size, **k): return {"head": {"takes": "head", "at": R(at), "size": r4(size), **k}}

# ================================================================ brass elephant with a saddle cloth
def statue_elephant():
    P = BRS; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; f = .222
    s_ = lambda n, pts, c=C, b=.05, **k: spl(n, pts, c, b, **k)
    trunk_ = [ball("barrel", [0, .650, -.12], [.62, .62, 1.02], C), ball("rump", [0, .650, -.42], [.56, .62, .52], C, blend=.10), ball("shoulders", [0, .680, .18], [.54, .64, .50], C, blend=.10), s_("back", [(0, .81, -.50, .10), (0, .845, -.22, .13), (0, .83, .08, .14), (0, .87, .32, .14)], C, .10), s_("neck", [(0, .74, .15, .23), (0, .82, .46, .20)], C, .06)]
    legs, extra = [], []
    for sg, d0, d1 in ((1, .14, .13), (-1, -.13, -.12)):
        x = .165*sg; t = "l" if sg > 0 else "r"
        for nm, pts in (("fore", [(x*.90, .62, .20, .155), (x*1.0, .42, .235+d0*.42, .128), (x*1.02, .235, .255+d0*.80, .100), (x*1.02, .112, .265+d0, .098)]),
                        ("hind", [(x*.86, .58, -.40, .185), (x*.98, .40, -.355-d1*.35, .140), (x*1.02, .215, -.440-d1*.80, .100), (x*1.03, .112, -.430-d1, .100)])):
            tb = Tube(pts); fz = pts[-1][2]; fx = pts[-1][0]; legs += [s_(nm+t, pts, C, .05), cyl(nm+t+"_foot", R([fx, .045, fz+.010]), .114, .10, C, round=.35, blend=.06)]
            for j, (u, r, c) in enumerate(((.740, .010, E), (.775, .017, D), (.810, .010, E))): extra.append(tb.band(f"{nm}{t}_anklet{j}", u, r*2, r*.75, c, round=.9))
            q = [-8*sg, 34*sg, 76*sg, -50*sg]
            extra += [ball(f"{nm}{t}_nail{i}", R([fx+.112*sin(a_), .030, fz+.010+.112*cos(a_)]), [.064, .070, .034], E, rotate=[0, a_, 0]) for i, a_ in enumerate(q)]
    base = trunk_+legs; F = Hide(base); sd = side(1)
    tail = [s_("tail", [(0, .83, -.62, .045), (0, .70, -.705, .034), (.02, .48, -.70, .026), (.03, .34, -.675, .034), (.03, .22, -.685, .016)], C, .02)]+[s_(f"tuft{i}", [(.03+dx, .36, -.675, .010), (.03+dx*1.3, .29, -.678+dz, .010), (.03+dx*.6, .23, -.684+dz*.5, .010)], G, .003, mode="sub") for i, (dx, dz) in enumerate(((.028, .0), (-.028, .0), (.0, -.034)))]
    skin = [s_("belly_fold", [(.23, .40, .10, .010), (.27, .47, .085, .012), (.29, .56, .075, .010)], G, .003, mode="sub", **X)]
    head = elephant_head(P, DOWN, 30, True, True, .95, 15); er = next(q for q in head if q["name"] == "Ear"); er.update(at=[.200, .085, -.045], rotate=[6, 47, -6], size=1.0)
    hp, hq = (next(q for q in head if q["name"] == n)["points"] for n in ("hem_point", "hem_side")); m_ = (V(*hp[-1])+V(*hq[0]))/2; m_[2] += .012; m_[0] += .006
    head.append(s_("hem_join", [hp[-1], m_, hq[0]], D, 0, **X)); next(q for q in head if q["name"] == "Eye")["size"] = 1.15
    body = [*base, *skin, *tail, *extra, grp("Head", head, at=[0, .905, .575], rotate=[5, 0, 0], size=.70, blend=.03)]
    z0, z1, y0 = -.50, .115, .455; zm = (z0+z1)/2; g = .052
    big = [{**b, "size": R(V(*b["size"])+g), "blend": .12*(i > 0)} for i, b in enumerate(trunk_[:3])]+[s_("back", [(0, .81, -.54, .125), (0, .845, -.22, .155), (0, .83, .16, .165)], C, .12), box("side", [0, .52, zm], [.630, .32, .72], C, round=.35, blend=.10)]
    H = Hide(big)
    def rv(z, u):       # u 0: along the back, 90: level with the middle of the side, more: cm below that
        if u <= 90: return V(3*sin(u), .62+3*cos(u), z), V(-sin(u), -cos(u), 0)
        return V(3, .62-(u-90)*.01, z), V(-1, 0, 0)
    low = 90+(.62-y0)*100
    def frame_(n, d, r, off, c):      # a line that runs parallel to the hem, d inside it
        us = (0, 20, 40, 60, 78, 92, low-d*100-1.5); e = .012; pts = [(z0+d, u) for u in us]+[(z0+d+e*1.5, low-d*100), (zm, low-d*100), (z1-d-e*1.5, low-d*100)]+[(z1-d, u) for u in us[::-1]]
        return lay(n, H, rv, pts, r, off, c, **X)
    cl = [grp("Cloth", big+[bx("cut", -1, 1, y0, 2, z0, z1, D, 0, mode="intersect")])]
    cl += [frame_("hem", .012, .017, .008, E), frame_("line1", .062, .0095, .005, E), frame_("line2", .112, .013, .006, C), frame_("line3", .150, .008, .005, E)]
    # beads between the hem and the first line; a round of petals between the second and third
    rows = [(z, low-3.6) for z in np.linspace(z0+.037, z1-.037, 11)]+[(z, u) for z in (z0+.037, z1-.037) for u in (8, 19, 30, 41, 52, 63, 74, 85, 94, 101)]
    Pp, Nn = H.hits([rv(*q) for q in rows]); cl += [ball(f"bead{i}", R(p+n*.007), [.034]*3, E, **X) for i, (p, n) in enumerate(zip(Pp, Nn))]
    # the field: a drop in a ring of petals, a sickle below it, sprays of leaves
    (p,), (nn,) = H.hits([rv(zm, 62)]); fr = frame(nn, (0, 1, 0))
    leaf = lambda n, x, y, l, w, a, c=E, z=.004: ball(n, R([x, y, z]), R([w, l, .030]), c, rotate=[0, 0, a])
    med = [ball("disc", [0, 0, -.004], [.17, .20, .026], C), ball("drop", [0, -.012, .012], [.080, .100, .036], E), spl("tip", [(0, .02, .012, .026), (0, .058, .010, .017), (.010, .084, .006, .010)], E, .01), spl("sickle", [(sg*x, y, z, r) for sg, x, y, z, r in ((-1, .105, .015, .002, .010), (-1, .085, -.065, .004, .016), (1, 0, -.115, .006, .022), (1, .085, -.065, .004, .016), (1, .105, .015, .002, .010))], C, 0),
           *[leaf(f"ray{i}", .112*sin(a), .125*cos(a), .056, .034, -a) for i, a in enumerate(range(-75, 76, 25))]]
    cl.append(grp("Medallion", med, at=R(p+nn*.004), rotate=fr, **X))
    (p,), (nn,) = H.hits([rv(zm, low-23)]); sp = [ball("heart", [0, .004, .006], [.040, .040, .026], E)]+[leaf(f"l{i}", sg*l*.55*sin(a), l*.55*cos(a)+dy, l, .034, -sg*a) for i, (sg, a, l, dy) in enumerate([(s, a, l, dy) for s in (1, -1) for a, l, dy in ((88, .115, .0), (124, .085, -.005), (52, .075, .005))])]
    cl.append(grp("Spray", sp, at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    for i, (z, u, a) in enumerate(((z0+.205, 86, 35), (z1-.205, 86, -35), (z0+.205, 36, 145), (z1-.205, 36, -145))):
        (p,), (nn,) = H.hits([rv(z, u)]); cl.append(grp(f"Corner{i}", [leaf("a", 0, .01, .085, .036, 0), leaf("b", .030, -.012, .060, .030, -48), leaf("c", -.030, -.012, .060, .030, 48)], at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    # crupper strap to the tail, breast cord with drops
    out = [lay("crupper", F, lambda z, y, b=0: back(z, y) if b else side(1)(z, y), [(z0+.01, .775), (-.60, .79), (.10, .79, 1), (.03, .785, 1)], .014, .004, E, **X)]
    vf = lambda a, y, top=0: rv(.262, y) if top else (V(3*sin(a), y, .15+3*cos(a)), V(-sin(a), 0, -cos(a))); q = [(0, .515), (28, .55), (50, .635), (68, .735), (84, .88)]
    out += [lay("collar", F, vf, [*q[:4], (0, 62, 1), (0, 40, 1), (0, 18, 1), (0, 0, 1)], .019, .008, D, **X), lay("collar2", F, vf, [(a, y+.040) for a, y in q[:4]], .014, .006, E, **X)]
    Pp, Nn = F.hits([vf(a, np.interp(a, [t[0] for t in q], [t[1] for t in q])-.038) for a in (0, 13, 26, 39, 52, 64)]); out += [ball(f"drop{i}", R(p+n*.010), [.036, .056, .036], E, **(X if i else {})) for i, (p, n) in enumerate(zip(Pp, Nn))]
    sh = [grp("Elephant", body+cl+out, at=[0, 0, -.028], size=f)]
    about = ("Cast brass elephant, walking, looks along +z, stands on its own feet. Mass: barrel, shoulders and rump blended with pillar legs that stride in pairs, a big domed head with a ringed trunk that curls in at its tip. Cloth: the body a little larger, clipped to a rectangle, with a corded hem, three inner border lines, a row of beads, and on each side a drop medallion with a sickle and leaf sprays. Cut: trunk rings, eye folds, ear veins, flank creases. Added: tusks with a ring, cap with a point and curls, breast cords with drops, crupper, anklets, toenails, tufted tail. Cloth and head mirrored in x, the legs not.")
    return about, tags("statue", ["elephant statue", "brass elephant", "elephant figurine", "elephant ornament"], "surface", {"Metal": {"material": "brass"}}, setting=["home", "temple", "palace"], depicts="elephant", sockets=heads((0, .226, .095), .078)), [L("Metal", sh, .38, .85)]

from people import lens
# ================================================================ a lotus plinth for stone statues
def plinth(W, D_, H, P, pitch=.11, dots=True):
    """Low statue base: foot slab with a sunk line, a ring of lotus petals, a flat top slab with a row of studs. Origin on the ground."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; b = lambda n, i, y0, y1, c, rd=.04, **k: bx(n, -W/2+i, W/2-i, y0*H, y1*H, -D_/2+i, D_/2-i, c, rd, **k); u = H*.12
    nx, nz = round((W-2*u)/pitch), round((D_-2*u)/pitch); px, pz = (W-1.2*u)/nx, (D_-1.2*u)/nz
    k = [b("foot", 0, 0, .27, C, .08), b("foot_line", -.1, .115, .150, G, 0, mode="seam", blend=.006), b("step", u*.8, .25, .36, D, .05), b("core", u*1.9, .34, .74, D, 0), b("top", 0, .72, 1, C, .08)]
    yp, h = .535*H, .40*H
    def pet(p): return [lens("leaf", [0, 0, 0], h*.62, p*.47, u*2.4, C, rotate=[0, 0, 90]), lens("inner", [0, -h*.05, u*.95], h*.44, p*.29, u*.9, E, rotate=[0, 0, 90])]
    k += [grp("petals_x", [grp("p", pet(px), at=R([0, yp, D_/2-u*1.5]), repeat=lin(nx, 1, 1, px, 0, 0))], mirror="z"), grp("petals_z", [grp("t", [grp("p", pet(pz), repeat=lin(nz, 1, 1, pz, 0, 0))], at=R([W/2-u*1.5, yp, 0]), rotate=[0, 90, 0])], mirror="x"), grp("corner", [grp("t", pet(px*.8), rotate=[0, 45, 0])], at=R([W/2-u*1.75, yp, D_/2-u*1.75]), mirror="xz")]
    if dots: r = H*.085; k += [ball("stud_x", [0, .86*H, D_/2], R([2*r, 2*r, r]), E, repeat=lin(nx, 1, 1, px, 0, 0), mirror="z"), ball("stud_z", [W/2, .86*H, 0], R([r, 2*r, 2*r]), E, repeat=lin(1, 1, nz, 0, 0, pz), mirror="x")]
    return grp("Plinth", k)

# ================================================================ Nandi
GRY = dict(C="#85817a", G="#4b4843", D="#726e67", E="#a09b92")
from beasts import wrap
def nandi():
    P = GRY; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.05, **k: spl(n, pts, c, b, **k)
    trunk_ = [ball("barrel", [0, .37, -.12], [.66, .66, 1.10], C), ball("belly", [0, .20, -.10], [.66, .42, .90], C, blend=.08), ball("rump", [0, .38, -.46], [.60, .64, .52], C, blend=.08), ball("shoulders", [0, .42, .24], [.60, .74, .52], C, blend=.10), ball("hip", [.175, .57, -.46], [.18, .16, .26], C, blend=.08, **X)]
    hump = [s_("hump", [(0, .66, .02, .10), (0, .79, .11, .140), (0, .80, .22, .125), (0, .74, .33, .11)], C, .08)]
    neck = [s_("neck", [(0, .50, .32, .235), (0, .70, .46, .170), (0, .92, .55, .140)], C, .08), ball("brisket", [0, .30, .47], [.36, .50, .32], C, blend=.08), ball("dewlap", [0, .535, .575], [.100, .80, .345], C, blend=.075, rotate=[-3, 0, 0])]
    thigh = [ball("thigh", [.295, .255, -.36], [.26, .47, .62], C, blend=.030, rotate=[-14, 0, 0], **X), s_("shank", [(.350, .235, -.07, .098), (.375, .13, -.24, .076), (.380, .085, -.46, .064)], C, .022, **X), s_("cannon", [(.392, .078, -.47, .062), (.420, .060, -.26, .050), (.428, .060, -.06, .054)], C, .018, **X)]
    arm = [ball("upper_arm_l", [.235, .34, .22], [.20, .44, .32], C, blend=.05, rotate=[24, 0, 0]), s_("fore_l", [(.250, .23, .22, .115), (.262, .155, .42, .095), (.262, .105, .60, .078)], C, .04), s_("cannon_l", [(.270, .070, .615, .062), (.315, .060, .45, .050), (.335, .060, .32, .054)], C, .015),
           ball("upper_arm_r", [-.235, .34, .24], [.20, .44, .32], C, blend=.05, rotate=[24, 0, 0]), s_("fore_r", [(-.245, .26, .26, .115), (-.255, .32, .47, .092), (-.250, .355, .66, .074)], C, .04), s_("cannon_r", [(-.250, .345, .675, .068), (-.250, .20, .705, .050), (-.250, .10, .725, .056)], C, .02)]
    def hoof(n, at, yaw, pitch, **k):
        return grp(n, [box("a", [0, 0, .035], [.115, .080, .125], E, round=.55), ball("dew", [.034, .012, -.055], [.034, .034, .040], E, **X), box("split", [0, 0, .09], [.013, .2, .12], G, mode="sub"), box("band", [0, 0, -.022], [.2, .2, .010], G, mode="seam", blend=.006)], at=at, rotate=[pitch, yaw, 0], **k)
    hooves = [hoof("hoof_hind", [.430, .050, -.010], 4, 0, **X), hoof("hoof_l", [.340, .050, .275], 188, 0), hoof("hoof_r", [-.250, .044, .760], 0, 0)]
    body = trunk_+hump+neck+thigh+arm; F = Hide(body); sd = side(1); sl = side(-1)
    g = lambda n, v, pts, w=.012, d=.012, **k: groove(n, F, v, pts, w, G, d, **k)
    lines = [g("thigh_line", sd, [(-.10, .40), (-.13, .50), (-.24, .57), (-.38, .58)], **X), g("arm_line", sd, [(.10, .28), (.08, .40), (.13, .52), (.22, .58)], **X)]
    lines += [g(f"dew{i}", sd, [(z0, y0), (z1, y1), (z2, y2)], .012, .014, **X) for i, (z0, y0, z1, y1, z2, y2) in enumerate(((.50, .80, .57, .66, .60, .50), (.55, .84, .625, .70, .645, .56), (.47, .66, .54, .50, .60, .34), (.60, .48, .645, .38, .62, .24)))]
    # ---- saddle cloth: the body a little larger, clipped
    cb = [{**b, "size": R(V(*b["size"])+.034), "blend": .09*(i > 0)} for i, b in enumerate(trunk_)]
    z0, z1, y0 = -.52, .035, .385; zm = (z0+z1)/2; H = Hide(cb); rv = lambda z, a: (V(3*sin(a), .40+3*cos(a), z), V(-sin(a), -cos(a), 0))
    cl = [grp("Cloth", cb+[bx("cut", -1, 1, y0, 2, z0, z1, D, 0, mode="intersect")])]
    for n, d, r, off, c in (("hem", .012, .016, .008, E), ("line", .070, .010, .005, E)):
        A_ = (0, 22, 44, 62, 78); cl.append(lay(n, H, lambda z, a, b=0: sd(z, a) if b else rv(z, a), [(z0+d, a) for a in A_]+[(z0+d+.01, y0+d, 1), (zm, y0+d, 1), (z1-d-.01, y0+d, 1)]+[(z1-d, a) for a in A_[::-1]], r, off, c, **X))
    q = [(z, y0+.041, 1) for z in np.linspace(z0+.041, z1-.041, 9)]+[(z, a) for z in (z0+.041, z1-.041) for a in (6, 18, 30, 42, 54, 66, 76)]
    Pp, Nn = H.hits([sd(*p[:2]) if len(p) > 2 else rv(*p) for p in q]); cl += [ball(f"bead{i}", R(p+n*.004), [.036]*3, E, **X) for i, (p, n) in enumerate(zip(Pp, Nn)) if i != 16]
    (p,), (nn,) = H.hits([rv(zm, 52)]); cl.append(grp("Lotus", [ball("disc", [0, 0, -.006], [.24, .24, .034], C), ball("petal", [0, 0, .010], [.052, .092, .030], E, repeat=rad(8, .066, "z")), ball("heart", [0, 0, .016], .058, D), ball("dot", [0, 0, .004], [.024]*3, E, repeat=rad(16, .118, "z"))], at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    # ---- garlands: bell strings round the neck, a swag of beads along the flank
    ax = wrap([(0, .40, .20), (0, .70, .42), (0, .95, .54)]); gar = []
    ang = lambda n: np.linspace(0, 180, n)
    def loop(n, t0, t1, r, off, c): return lay(n, F, ax, [(t0+(t1-t0)*(a/180), a) for a in ang(9)], r, off, c, **X)
    gar += [loop("cord0", .86, .80, .017, .008, D), loop("cord1", .77, .46, .024, .010, D), loop("cord1b", .81, .525, .012, .008, E)]
    Pp, Nn = F.hits([ax(.80-.06*(a/180), a) for a in (12, 32, 52, 72, 92, 112, 132, 150, 166)]); gar += [ball(f"nut{i}", R(p+n*.010), [.044]*3, E, **X) for i, (p, n) in enumerate(zip(Pp, Nn))]
    Pp, Nn = F.hits([ax(.715-.30*(a/180), a) for a in (38, 60, 82, 104, 126, 148)])
    bell = lambda n, p, nn, f=1, **k: grp(n, [ball("loop", [0, .046, 0], [.034, .034, .024], D), lathe("bell", [0, 0, 0], [[.044, -.046], [.040, -.030], [.031, -.004], [.026, .020], [.012, .036]], E), box("slit", [0, -.046, 0], [.014, .030, .2], G, mode="sub")], at=R(p+nn*.022*f), size=f, **k)
    gar += [bell(f"bell{i}", p-V(0, .030, 0), n, 1.0, **X) for i, (p, n) in enumerate(zip(Pp, Nn))]
    (p,), (nn,) = F.hits([ax(.46, 180)]); gar += [bell("bell_front", p+V(0, -.070, -.004), V(0, 0, 1), 1.6)]
    # ---- tail over the thigh
    bk = lambda a, y: (V(3*sin(a), y, -.40-3*cos(a)), V(-sin(a), 0, cos(a)))
    tp = dense([(0, .62), (5, .46), (18, .32), (40, .26), (62, .27)]); tf = [(60, .27), (72, .285), (82, .315), (90, .355)]
    tail = [lay("tail", F, bk, tp, spread([.050, .038, .031, .029, .032], len(tp)), .014, C, .012)]+[lay(f"tuft{i}", F, bk, dense([(a, y+dy*t) for (a, y), t in zip(tf, (0, .8, 1, .5))]), spread([.026, .040, .032, .012], 10), .012, D, .006) for i, dy in enumerate((0, .035, -.035))]
    # ---- head
    hm = [ball("skull", [0, 0, 0], [.290, .28, .30], C), ball("poll", [0, .085, -.01], [.230, .13, .17], C, blend=.04), s_("face", [(0, .025, .06, .115), (0, .0, .20, .090), (0, -.022, .33, .080)], C, .05), ball("muzzle", [0, -.040, .355], [.200, .165, .150], C, blend=.035), ball("jaw", [0, -.090, .13], [.150, .15, .34], C, blend=.05), ball("cheek", [.072, -.055, .04], [.130, .21, .24], C, blend=.04, **X), ball("brow", [.092, .066, .085], [.095, .075, .13], C, blend=.03, **X)]
    HF = Hide(hm); v = look([.05, .012, .095], 62, 8); (p,), (nn,) = HF.hits([v(0, 0)]); fr = frame(nn, (0, 1, 0))
    eye = [ball("socket", R(p+nn*.012), [.118, .080, .05], C, mode="sub", blend=.022, rotate=fr, **X), grp("Eye", [ball("ball", [0, 0, -.018], [.092, .066, .066], E), ball("iris", [0, 0, .016], [.030, .030, .014], G, mode="sub"), s_("up", [(-.056, -.012, -.004, .010), (-.026, .024, .010, .013), (.016, .026, .010, .013), (.054, -.004, -.006, .010)], C, .004), s_("low", [(-.056, -.014, -.004, .010), (-.018, -.030, .006, .011), (.022, -.026, .006, .011), (.054, -.006, -.006, .010)], C, .004)], at=R(p), rotate=fr, **X)]
    hg = lambda n, v, pts, w=.010, d=.012, **k: groove(n, HF, v, pts, w, G, d, **k)
    fv = look([0, 0, .2], 0, 25); hv = look([.05, -.03, .30], 55, 0)
    hd = [*eye, hg("mouth", side(1), [(.425, -.085), (.36, -.088), (.29, -.080), (.225, -.062)], .010, .014, **X), hg("lid_line", look([.05, .012, .095], 62, 8), [(-.075, .030), (-.03, .062), (.03, .062), (.075, .025)], .008, .009, **X), ball("nostril", [.056, -.012, .425], [.036, .026, .05], G, mode="sub", rotate=[0, 0, 28], blend=.006, **X),
          s_("horn", [(.080, .105, -.02, .056), (.150, .175, -.035, .050), (.190, .275, -.020, .040), (.170, .375, .020, .026), (.135, .435, .050, .012)], E, .012, **X),
          grp("Ear", [ball("leaf", [.105, 0, 0], [.250, .115, .070], C), ball("cup", [.115, .002, .040], [.175, .066, .060], G, mode="sub"), s_("root", [(-.02, .0, -.01, .036), (.05, 0, -.004, .036)], C, .02)], at=[.120, .030, -.045], rotate=[8, 14, -16], **X)]
    hd += [s_(f"horn_ring{i}", [(.080+dx+(.056-.004*i)*cos(a)*.80, .105+dy-(.056-.004*i)*cos(a)*.62, -.022+(.056-.004*i)*sin(a), .010) for a in range(0, 421, 60)], D, 0, **X) for i, (dx, dy) in enumerate(((.028, .026), (.052, .053)))]
    # halter: noseband, cheek strap, forehead drop
    hx = wrap([(0, -.03, .0), (0, -.03, .22), (0, -.03, .42)]); hd += [lay("noseband", HF, hx, [(.62, a) for a in ang(7)], .013, .006, D, **X), lay("cheek_strap", HF, side(1), [(.262, -.03), (.16, -.035), (.02, -.04), (-.06, -.02)], .012, .006, D, **X)]
    (a_, b_), (na, nb) = HF.hits([look([0, .04, .1], 0, 50)(0, .0), look([0, .04, .1], 0, 50)(0, -.105)])
    hd += [grp("Jewel", [ball("disc", [0, 0, 0], [.095, .095, .030], D), ball("petal", [0, 0, .008], [.024, .040, .022], E, repeat=rad(8, .040, "z")), ball("heart", [0, 0, .012], .034, E)], at=R(a_), rotate=frame(na, (0, 1, 0))), ball("drop", R(b_), [.036, .070, .026], E, rotate=frame(nb, (0, 1, 0))), lay("brow_band", HF, lambda a, y: (V(2*sin(a), y, 2*cos(a)), V(-sin(a), 0, -cos(a))), [(0, .115), (24, .105), (48, .100), (72, .085)], .012, .005, D, **X)]
    HY = .24
    head = grp("Head", hm+hd, at=[0, 1.000, .640], rotate=[14, 0, 0])
    bull = grp("Bull", [grp("cut", body+hooves+[bx("floor", -2, 2, -.02, 3, -2, 2, C, 0, mode="intersect")]), *lines, *cl, *gar, *tail, head], at=[0, HY-.002, -.085], size=.96)
    about = ("Kneeling bull carved from one block of grey granite with its plinth, looks along +z. Mass: barrel, belly, rump, shoulders, hump, neck and dewlap blended; the hind legs lie folded along the belly, the left foreleg is tucked under, the right one is set forward with its hoof down. Cut: cloven hooves, dewlap folds, creases of thigh, flank and arm, nostrils, mouth, lids. Cloth: the body a little larger, clipped, with corded hem, beads and a lotus. Added: horns with rings, ears, halter with a jewel, a string of nuts, a cord of bells with one large bell, the tail laid over the left thigh. Plinth: foot, one ring of repeated lotus petals, slab with studs. Mostly mirrored in x; forelegs and tail are not.")
    return about, tags("statue", ["nandi", "bull statue", "stone bull", "temple bull", "kneeling bull", "sacred bull"], "ground", {"Stone": CARVED("granite")}, setting=["temple"], depicts="bull", sockets=heads((0, 1.27, .50), .27)), [L("Stone", [plinth(.98, 1.80, HY, P, .088), bull], .8)]

# ================================================================ shared parts of the seated and dancing figures
from types import SimpleNamespace
def hand_(q, c, Lh, fwd, palm=None, at=None, pose="rest", grip=None, along=None, r=None, f=False, b=1.0):
    """A hand of people.py on its own: (shapes, wrist). q "L" is the figure's left, on the +x side."""
    m = 1 if q == "L" else -1; F = unit(fwd)
    if grip is not None:
        D = unit(along); F = unit(F-D*(F@D)); X_ = -m*D; Z = np.cross(X_, F); M = np.column_stack([X_, F, Z]); wr = V(*grip)-M@V(0, .47, .082+r/Lh)*Lh; h = dict(grip=grip, r=r)
    else: M = basis(F, palm); wr = V(*at); h = dict(pose=pose)
    return Person.hand(SimpleNamespace(hand_={q: (wr, M, Lh, h)}, f=f, b=b), q, c), wr
def foot_(q, c, k, o, M, f=False): return Person.foot(SimpleNamespace(foot_={q: (V(*o), M)}, k=k, f=f), q, c)
def lotus_seat(r, h, P, n=16, yb=0):
    """Round double lotus: petals hanging down below, standing up above, a narrow waist with beads, flat top at yb + h."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; w = 2*math.pi*r/n
    k = [turned("body", [(0, 0), (r*.98, .001), (r*1.0, h*.05), (r*.98, h*.10), (r*.88, h*.14), (r*.87, h*.40), (r*.78, h*.47), (r*.78, h*.53), (r*.86, h*.60), (r*.90, h*.90), (r*.90, h*.995), (0, h)], C)]
    for nm, y, tl, dy in (("down", h*.305, -20, -1), ("up", h*.725, 14, 1)):
        for j, (m, rr, c, wd) in enumerate(((n, r*(.835 if dy < 0 else .865), D, .52), (n, r*(.875 if dy < 0 else .905), C, .53))):
            pe = lambda nn, a, b, d, z, c: lens(nn, [0, dy*(a-h*.27), z], r4(a), r4(b), r4(d), c, rotate=[0, 0, 90])
            p = [pe("leaf", h*.275, w*wd, w*.36, 0, c)]+([pe("inner", h*.205, w*.36, w*.30, w*.075, E)] if j else [])
            k.append(grp(f"{nm}{j}", [grp("t", p, at=R([0, y, rr]), rotate=[tl, 0, 0])], rotate=[0, (180/n)*(j == 0), 0], repeat=rad(m, 0)))
    k.append(ball("bead", [0, h*.50, 0], R([w*.24, h*.085, w*.24]), E, repeat=rad(2*n, r4(r*.80))))
    return grp("Lotus_seat", k, at=[0, yb, 0])
def around(z0=0., x0=0.): return lambda a, y: (V(x0+3*sin(a), y, z0+3*cos(a)), V(-sin(a), 0, -cos(a)))
def string(n, F, v, pts, d, c, m, off=.0, skip=()):
    """m beads of size d evenly along a path on the surface."""
    q = V(*dense(pts, 10)) if False else np.array(dense(pts, 10)); P_, N = F.hits([v(*p) for p in q]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; o = []
    for i in range(m):
        t = l[-1]*(i+.5)/m; p = V(*[np.interp(t, l, P_[:, j]) for j in range(3)]); nn = V(*[np.interp(t, l, N[:, j]) for j in range(3)]); o.append(ball(f"{n}{i}", R(p+unit(nn)*off), [d]*3, c))
    return o
def on_tube(t): return lambda u, a: (lambda q: (q[0]+q[1]*.25, -q[1]))(t.on(min(1, max(0, u)), a))
def pleats(n, t, rows, w, c, F=None, d=None, **k):
    """Fold lines across a limb: rows of (u, a) places, cut into its surface and running out at both ends."""
    F = F or Hide([t.shape("x", c)]); return [groove(f"{n}{i}", F, on_tube(t), dense(q, 3), w, c, d or w*1.1, blend=w*.7, **k) for i, q in enumerate(rows)]
SCH = dict(C="#79796f", G="#43443e", D="#66675e", E="#949488")

# ================================================================ Ganesha
def statue_ganesha():
    P = SCH; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.03, **k: spl(n, pts, c, b, **k); HY = .25
    body = [ball("pelvis", [0, .17, -.07], [.56, .36, .46], C), ball("belly", [0, .345, .05], [.57, .54, .52], C, blend=.06), ball("chest", [0, .58, -.02], [.47, .38, .34], C, blend=.08), ball("pec", [.105, .585, .085], [.21, .16, .15], C, blend=.04, **X), ball("shoulder", [.235, .640, -.03], [.18, .18, .19], C, blend=.05, **X), s_("nape", [(0, .66, -.05, .15), (0, .84, -.02, .125)], C, .05)]
    # legs: left one folded flat, right knee drawn up
    lt = Tube([(.14, .15, .0, .140), (.31, .135, .12, .130), (.415, .115, .225, .100), (.33, .100, .345, .092), (.13, .085, .405, .072), (.0, .072, .420, .052)]); rt = Tube([(-.15, .16, .0, .140), (-.29, .31, .13, .125), (-.345, .400, .235, .100), (-.345, .27, .285, .090), (-.335, .135, .270, .066), (-.330, .075, .265, .052)])
    legs = [lt.shape("leg_l", C, .035), rt.shape("leg_r", C, .035)]
    feet = [*foot_("L", C, .95, (-.005, .050, .345), basis((.08, .34, .93), (-1, -.06, .10))), *foot_("R", C, .98, (-.330, 0, .275), rot((0, -8, 0)))]
    # arms
    Lh, hb = .185, 1.22; k = []; bands = []
    axe_g, lot_g = V(-.480, .855, .050), V(.480, .855, .050)
    h1, w1 = hand_("R", C, Lh, (-.05, 1, .10), (.05, -.05, 1), at=(-.335, .545, .315), pose="flat", b=hb)
    h2, w2 = hand_("L", C, Lh, (-.45, .05, .90), (0, 1, .05), at=(.285, .345, .290), pose="hold", b=hb)
    h3, w3 = hand_("R", C, Lh, (.15, .35, .90), grip=axe_g, along=(0, 1, 0), r=.016, b=hb); h4, w4 = hand_("L", C, Lh, (-.15, .35, .90), grip=lot_g, along=(0, 1, 0), r=.016, b=hb)
    arm = lambda n, a, e, w, r=(.082, .078, .064, .062, .046): Tube([(*V(*a), r[0]), (*(V(*a)*.5+V(*e)*.5), r[1]), (*V(*e), r[2]), (*(V(*e)*.6+w*.4), r[3]), (*w, r[4])])
    tb = dict(lr=arm("", (-.235, .640, .0), (-.415, .455, .130), w1), ll=arm("", (.235, .640, .0), (.420, .420, .110), w2), ur=arm("", (-.225, .660, -.085), (-.470, .640, -.115), w3), ul=arm("", (.225, .660, -.085), (.470, .640, -.115), w4))
    arms = [t.shape("arm_"+n, C, .035) for n, t in tb.items()]
    for n, t in tb.items():
        for j, (u, r, c) in enumerate(((.90, .011, E), (.94, .015, D))): bands.append(t.band(f"bangle_{n}{j}", u, 2*r, r*.8, c, round=.9))
        bands += [t.band(f"armlet_{n}", .30, .034, .009, D, round=.5), t.band(f"armlet2_{n}", .30, .014, .016, E, round=.6)]
    for n, t, us in (("l", lt, (.880, .915)), ("r", rt, (.885, .930))): bands += [t.band(f"anklet_{n}{j}", u, .026, .010, (E, D)[j], round=.9) for j, u in enumerate(us)]
    # dhoti: pleats round the legs, a band at its hem, the pleated end in front
    pl = pleats("pleat_l", lt, [[(.27, -100), (.34, -60), (.37, -10)], [(.545, 125), (.525, 75), (.53, 20)], [(.62, 140), (.595, 90), (.60, 35), (.62, -10)], [(.70, 135), (.675, 85), (.68, 30)]], .010, G)
    pl += pleats("pleat_r", rt, [[(.45, 95), (.475, 50), (.475, 0), (.46, -40)], [(.575, -50), (.550, 0), (.555, 50), (.58, 100)], [(.655, -60), (.635, -10), (.640, 40)], [(.73, 120), (.710, 70), (.715, 10)]], .010, G)
    pl += [t.band(f"hem_{n}", .80, .024, .008, D, round=.7) for n, t in (("l", lt), ("r", rt))]
    B0 = Hide(body); v = around(0); F = Hide(body+legs)
    belt = [lay("belt", B0, v, dense([(a, .235+.055*(1-cos(a))/2) for a in range(0, 181, 20)], 3), .024, .010, D, **X), *string("belt_bead", B0, v, [(a, .235+.055*(1-cos(a))/2) for a in range(-100, 101, 20)], .036, E, 19, .030)[4:]]
    # necklaces, thread over the left shoulder, navel
    nk = [lay("collar", B0, v, dense([(0, .600), (30, .625), (60, .690), (95, .740), (140, .745), (180, .735)], 4), .024, .006, D, **X), lay("collar2", B0, v, dense([(0, .560), (26, .590), (50, .660)], 4), .012, .006, E, **X), *string("pearl", B0, v, [(-58, .650), (-44, .560), (-24, .490), (0, .468), (24, .490), (44, .560), (58, .650)], .034, E, 17, .006)]
    th = dense([(58, .715), (44, .62), (28, .50), (4, .38), (-28, .30), (-62, .27), (-95, .30), (-130, .40), (-165, .53), (-200, .64), (-232, .715)], 4); nk.append(lay("thread", B0, v, th, .012, .006, E))
    (p,), (nn,) = B0.hits([v(0, .345)]); nk.append(ball("navel", R(p), [.040, .034, .050], G, mode="sub", blend=.012))
    # what the hands hold: axe, lotus, bowl of sweets
    ax = [rod("shaft", axe_g+V(0, -.13, 0), axe_g+V(0, .20, 0), .0150, D, round=.4), ball("knob", R(axe_g+V(0, .215, 0)), [.046]*3, E), ball("butt", R(axe_g+V(0, -.135, 0)), [.044]*3, E),
          grp("blade", [cyl("disc", [-.030, 0, 0], .100, .030, C, axis="z", round=.3), cyl("bite_up", [.012, .105, 0], .085, 1, G, axis="z", mode="sub"), cyl("bite_low", [.012, -.105, 0], .085, 1, G, axis="z", mode="sub"), box("back", [.10, 0, 0], [.165, 1, 1], G, mode="sub"), box("socket", [.022, 0, 0], [.062, .060, .046], D, round=.3)], at=R(axe_g+V(-.022, .145, 0)))]
    lo = lot_g+V(0, .165, 0); lotus = [s_("stem", [(*(lot_g+V(.01, -.13, 0)), .013), (*lot_g, .015), (*(lot_g+V(0, .12, 0)), .015)], D, 0), grp("Bud", [ball("core", [0, .02, 0], [.075, .130, .075], E), ball("cup", [0, -.040, 0], [.075, .040, .075], D), grp("ring", [grp("p", [ball("petal", [0, .030, 0], [.052, .125, .032], C)], at=[0, -.035, .030], rotate=[24, 0, 0])], repeat=rad(6, 0))], at=R(lo))]
    bc = V(.205, .420, .425); bowl = [grp("bowl", [turned("b", [(0, -.050), (.040, -.049), (.052, -.040), (.078, -.012), (.092, .022), (.090, .030), (0, .031)], D), ball("sweet", [0, .036, 0], [.056, .060, .056], E, repeat=rad(6, .050)), ball("top", [0, .064, 0], [.058, .070, .058], E)], at=R(bc))]
    # head
    f = .50; tr = [(0, .02, .20, .165), (0, -.15, .32, .160), (-.015, -.36, .435, .135), (-.02, -.58, .535, .112), (.03, -.79, .610, .095), (.150, -.915, .665, .082), (.300, -.900, .700, .070), (.390, -.800, .705, .060), (.400, -.715, .715, .052)]
    hd = [q for q in elephant_head(P, tr, 26, True, False, 1.0, 0) if q["name"] not in ("tusk", "tusk_ring")]; er = next(q for q in hd if q["name"] == "Ear"); er.update(at=[.215, .06, -.03]); next(q for q in hd if q["name"] == "Eye")["size"] = 1.15
    tt = Tube(tr); hd += [tt.ring(f"ring{i}", .16+.78*(i/14)**.92, .0125-.0003*i, G, -118, 118, lift=.002, m=7, mode="sub", blend=.003) for i in range(15)]
    hd += [s_("tusk_l", [(.125, -.24, .25, .046), (.155, -.33, .34, .044), (.180, -.40, .47, .036), (.180, -.41, .60, .024), (.170, -.375, .69, .012)], E, 0), rod("tusk_r", (-.125, -.24, .25), (-.158, -.335, .36), .044, E, round=.10), *[rod(f"tusk_ring{sg}", (sg*.140, -.283, .30), (sg*.147, -.303, .323), .056, D, round=.6) for sg in (1, -1)]]
    HM = Hide([q for q in hd[:8]]); (p,), (nn,) = HM.hits([front(0, .020)]); hd.append(ball("mark", R(p), [.052, .072, .036], E, rotate=frame(nn, (0, 1, 0))))
    hd += [lay(f"line{i}", HM, front, [(x, y) for x in (-.12, -.06, 0, .06, .12)], .0125, .004, D) for i, y in enumerate((.080, .118, .156))]
    cr = [turned("crown", [(.0, .16), (.285, .161), (.310, .175), (.318, .205), (.300, .225), (.300, .300), (.318, .315), (.322, .340), (.300, .360), (.262, .375), (.272, .430), (.262, .475), (.215, .495), (.226, .545), (.215, .585), (.165, .605), (.174, .650), (.165, .685), (.112, .705), (.120, .745), (.105, .785), (.05, .800)], C),
          ball("finial", [0, .845, 0], [.120, .125, .120], E), ball("tip", [0, .915, 0], [.045, .080, .045], E, blend=.02), ball("stud", [0, .262, 0], [.052, .052, .036], E, repeat=rad(18, .300)), ball("leaf1", [0, .425, 0], [.070, .100, .034], D, repeat=rad(14, .264)), ball("leaf2", [0, .540, 0], [.064, .088, .032], D, repeat=rad(12, .216)), ball("leaf3", [0, .645, 0], [.054, .074, .030], D, repeat=rad(10, .166))]
    hd.append(grp("Crown", [*cr, grp("Plaque", [ball("leaf", [0, .040, 0], [.150, .235, .050], D), ball("jewel", [0, .015, .022], [.060, .080, .040], E), ball("rim", [0, .040, .006], [.105, .175, .050], C)], at=[0, .275, .305], rotate=[-6, 0, 0])], at=[0, .055, -.030], rotate=[-5, 0, 0]))
    head = grp("Head", hd, at=[0, .915, .055], rotate=[3, 0, 0], size=f, blend=.03)
    fig = grp("Figure", [grp("Body", [*body, *legs, *arms]), *feet, *h1, *h2, *h3, *h4, *pl, *bands, *belt, *nk, *ax, *lotus, *bowl, head], at=[0, HY-.004, -.075])
    about = ("Seated Ganesha carved from one block of dark schist, looks along +z. Mass: round belly, chest and shoulders blended with plump limbs; the left leg lies folded, the right knee is drawn up. Elephant head with domed brow, veined ears and a ringed trunk that turns to his left and rests at the bowl of sweets; one tusk whole, the other broken off flat. Four arms: the front right hand raised open, the front left one holds the bowl, behind them an axe and a lotus bud. "
             "Cut: pleats of the waistcloth, trunk rings, navel, eye folds. Added: tiered crown with rows of leaves, collar, pearls, thread over the left shoulder, armlets, bangles, anklets, beaded belt. Seat: a round double lotus, each row one repeated petal. Not mirrored: the pose is not.")
    return about, tags("statue", ["ganesha", "ganesh statue", "elephant god", "hindu statue", "temple statue", "stone idol"], "ground", {"Stone": CARVED("stone")}, setting=["temple", "home"], depicts="ganesha", sockets=heads((0, 1.24, -.03), .27)), [L("Stone", [lotus_seat(.56, HY, P, 18), fig], .75)]

# ================================================================ a calm carved face
from redo22 import adult_head
def serene(P, sex="f", open_=.6, mark=True, **k):
    """adult_head in one material with lowered eyes: heavy upper lids, a narrow slit, arched brows as fine ridges. Head units -> (shapes, z(x, y))."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]
    k = {**dict(nose=.95, nose_w=.95, smile=.75, lash=0, lips=1.15, dark=G), **k}; hd, F, z = adult_head(C, G, C, sex, **k); w = k.get("wide", 1)*(.97 if sex == "f" else 1); hd = [q for q in hd if q["name"] not in ("eye_l", "eye_r", "nostril", "Ear")]
    ex, ey = .140*w, .497; ez = z(ex, ey); X_ = np.linspace(-1, 1, 7); lz = lambda x, y: -.044+.075*math.sqrt(max(0, 1-(x/.095)**2-(y/.077)**2)); yl = lambda x: -.004-.018*(1-x*x)
    eye = [ball("lid", [0, 0, -.044], [.190, .154, .150], C, blend=.012), lens("slit", [0, -.020, 0], .076, .017*open_+.004, .4, G, mode="sub"), ball("white", [0, -.002, -.046], [.176, .136, .134], D),
           spl("lid_edge", [(x*.078, yl(x)+.010*open_*(1-x*x), lz(x*.078, yl(x))+.001, .0100) for x in X_], C, .004), spl("crease", [(x*.080, .030-.030*x*x, lz(x*.080, .030-.030*x*x)+.006, .0100) for x in X_], G, .004, mode="sub")]
    hd.append(put("Eye", rot((0, 13, 0)), [ex, ey, ez-.004], eye, mirror="x", blend=.004))
    hd.append(spl("eyebrow", [(x, y, z(x, y)-.001, r) for x, y, r in ((.030, .578, .0110), (.075, .606, .0125), (.135, .622, .0130), (.195, .606, .0120), (.245, .566, .0100))], E, .006, mirror="x"))
    hd.append(ball("nostril", [.024, .300, z(0, .335)+.034], [.026, .020, .040], G, mode="sub", mirror="x"))
    if mark: hd.append(ball("tilak", [0, .605, z(0, .605)], [.044, .052, .024], E))
    return hd, z
def long_ear(P, w=1.0, ring=True, jewel=False):
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]
    k = [ball("shell", [0, .02, 0], [.085, .235, .150], C), ball("bowl", [.040, .035, .016], [.055, .130, .080], G, mode="sub", blend=.012), spl("lobe", [(.0, -.060, .012, .034), (.002, -.160, .016, .028), (.004, -.235, .018, .032)], C, .025)]
    if not jewel: k.append(box("slot", [.0, -.170, .018], [.2, .085, .020], G, mode="sub", round=.5))
    else: k += [cyl("disc", [.030, -.235, .02], .082, .060, E, axis="x", round=.4), cyl("disc_eye", [.064, -.235, .02], .040, .040, D, axis="x", round=.6)]
    return grp("Ear", k, at=R([.313*w, .455, -.030]), rotate=[0, -20, -6], mirror="x", blend=.012)
def arm_of(a, e, w, k=1.0, r=(.048, .053, .043, .045, .031)):
    a, e, w = V(*a), V(*e), V(*w); return Tube([(*a, r[0]*k), (*(a*.58+e*.42), r[1]*k), (*e, r[2]*k), (*(e*.62+w*.38), r[3]*k), (*w, r[4]*k)])
def reach(a, w, pole, k=1.0, l=(.300, .262)):
    from people import ik
    e, st = ik(a, w, l[0]*k, l[1]*k, pole); print("reach", round(st, 2), end=" "); return arm_of(a, e, w, k)
BZE = dict(C="#8a6a3c", G="#3d2e18", D="#715530", E="#a88650")

# ================================================================ Nataraja
def statue_nataraja():
    P = BZE; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.02, **k: spl(n, pts, c, b, **k); f = .575
    Q = Person(1.75, "m", .88, pelvis=dict(at=(-.015, 0), drop=.150, rot=(0, -8, 4)), chest=(0, 3, -3), head=(0, 0, 0), head_size=1.04,
               feet=dict(R=dict(at=(-.075, -.045), yaw=-38), L=dict(ankle=(-.330, .720, .330), yaw=-74, heel=14, roll=0)), knees=dict(R=(-1, 0, .75), L=(.35, 1, .55)),
               hands=dict(R=dict(at=(-.335, 1.085, .235), fwd=(-.06, 1, .08), palm=(.05, -.08, 1), pose="flat"), L=dict(at=(-.150, 1.085, .285), fwd=(-.52, -.85, .10), palm=(.25, -.30, -1), pose="rest")), elbows=dict(R=(-.8, -1, -.2), L=(1, -.45, .15)))
    Q.report(); J = Q.J; sh = lambda sg: J["shoulder"+("L" if sg > 0 else "R")]+V(0, .005, -.055)
    torso = Q.torso(C, 0, waist=.86); skin = [*torso, *Q.neck(C)]; F0 = Hide([x for x in torso if x["name"][:4] != "delt"])
    lim = {"armR": Q.arm_tube("R"), "armL": Q.arm_tube("L"), "legR": Q.leg_tube("R"), "legL": Q.leg_tube("L")}
    # back arms: drum and flame
    dg, fl = V(-.560, 1.470, .035), V(.560, 1.400, .045)
    h3, w3 = hand_("R", C, .186, (.10, .75, .55), grip=dg, along=(1, .12, 0), r=.021, b=.9); h4, w4 = hand_("L", C, .186, (.10, .22, .95), (-.05, 1, -.20), at=fl+V(-.005, -.03, -.09), pose="hold", b=.9)
    lim["backR"] = reach(sh(-1), w3, (-.6, -1, -.1)); lim["backL"] = reach(sh(1), w4, (.6, -1, -.1))
    skin += [t.shape(n, C, .02) for n, t in lim.items()]; skin = [grp("Skin", skin), *Q.hand("R", C), *Q.hand("L", C), *h3, *h4, *Q.foot("R", C), *Q.foot("L", C)]
    drum = [put("Drum", basis((1, .12, 0), (0, 0, 1)), dg, [lathe("d", [0, 0, 0], [[.074, -.128], [.080, -.118], [.074, -.106], [.050, -.062], [.022, -.014], [.022, .014], [.050, .062], [.074, .106], [.080, .118], [.074, .128]], E), cyl("cord", [0, 0, 0], .030, .018, D, round=.5)])]
    flame = [grp("Flame", [lathe("cup", [0, 0, 0], [[.0, -.020], [.034, -.018], [.050, .0], [.054, .014]], D), s_("tongue", [(0, .0, 0, .040), (.0, .050, 0, .040), (-.012, .100, 0, .026), (.004, .160, 0, .0105)], E, 0), s_("tongue2", [(.026, .010, 0, .024), (.044, .050, 0, .021), (.034, .100, 0, .0105)], E, .008), s_("tongue3", [(-.026, .010, 0, .024), (-.046, .045, 0, .020), (-.042, .090, 0, .0105)], E, .008)], at=R(fl+V(-.005, .012, .0)))]
    # waistcloth: hips and upper thighs a little larger, with folds, belt, sash ends
    hips = bigger([x for x in torso if x["name"] in ("Pelvis",)], .010, D); cl = [grp("Cloth", [*hips, *[spl("thigh"+q, [(*t.at(u)[:3], t.at(u)[3]+.010) for u in (0, .15, .30, .44)], D, .03) for q, t in (("R", lim["legR"]), ("L", lim["legL"]))]])]
    HC = Hide(cl); pr = dict(w=.010, c=G, F=HC, d=.010)
    for q, rows in (("legR", [[(.14, -60), (.20, 0), (.21, 60)], [(.25, -80), (.30, -20), (.31, 40)], [(.34, 90), (.385, 40), (.385, -20)]]), ("legL", [[(.16, -40), (.21, 20), (.20, 80)], [(.28, -70), (.31, -10), (.30, 50)], [(.36, 80), (.39, 20), (.38, -40)]])): cl += pleats("pl"+q, lim[q], rows, **pr)
    cl += [t.band("hem"+q, .440, .022, .016, E, round=.7) for q, t in lim.items() if q[:3] == "leg"]
    o, M = Q.pelvis_; v = around(o[2], o[0]); yb = lambda a: o[1]+.055+.012*math.cos(math.radians(a))*0
    FB = Hide([*bigger([x for x in torso if x["name"] in ("Pelvis", "Waist")], .008, C)]); ring_ = [(a, o[1]+.050) for a in range(-180, 181, 24)]
    belt = [lay("belt", FB, v, ring_, .021, .004, E), lay("belt_low", FB, v, [(a, y-.034) for a, y in ring_], .012, .004, D), *string("bb", FB, v, [(a, o[1]-.002) for a in range(-80, 81, 20)], .026, E, 13, .008)]
    (p,), (nn,) = FB.hits([v(0, o[1]+.050)]); belt += [grp("Clasp", [ball("petal", [0, 0, 0], [.024, .042, .024], E, repeat=rad(8, .030, "z")), ball("heart", [0, 0, .010], .036, D)], at=R(p+nn*.018), rotate=frame(nn, (0, 1, 0)))]
    # flying sash: from the waist to the ring on the left, an end hanging on the right
    sx = [(.10, .035, -.09), (.26, .045, -.085), (.42, -.02, -.060), (.58, .01, -.040), (.76, .115, -.020), (1.04, .10, -.010)]
    belt += [grp("Sash", [s_(f"s{i}", [(x+o[0], o[1]+y+dy*(1+i*.0)*(1+x*.6), z, r) for (x, y, z), r in zip(sx, (.018, .017, .016, .016, .017, .020))], E if i == 1 else D, .006) for i, dy in enumerate((-.026, 0, .026))]), grp("Sash_r", [s_(f"s{i}", [(o[0]-.10, o[1]+.045+dy, -.09, .017), (o[0]-.24, o[1]+.02+dy, -.09, .016), (o[0]-.36, o[1]-.10+dy*1.3, -.07, .016), (o[0]-.47, o[1]-.10+dy*1.6, -.05, .014)], D if i else E, .006) for i, dy in enumerate((0, .026, -.026))])]
    # necklaces, thread, limb ornaments
    c0 = Q.on("chest", (0, .1, 0)); vc = around(c0[2], c0[0]); cy = J["neck"][1]
    nk = [lay("collar", F0, vc, dense([(a, cy-.075+.085*(1-math.cos(math.radians(a)))/2+.012) for a in range(-180, 181, 30)], 3), .017, .004, E), *string("pearl", F0, vc, [(-52, cy-.035), (-34, cy-.105), (0, cy-.155), (34, cy-.105), (52, cy-.035)], .024, E, 15, .004)]
    nk.append(lay("thread", F0, vc, dense([(50, cy-.03), (36, cy-.12), (16, cy-.23), (-16, cy-.33), (-60, cy-.36), (-110, cy-.33), (-160, cy-.20), (-205, cy-.08), (-226, cy-.02)], 4), .0105, .004, E))
    (p,), (nn,) = F0.hits([vc(0, cy-.150)]); nk.append(ball("pendant", R(p+nn*.006-V(0, .022, 0)), [.040, .056, .026], D))
    orn = []
    for n, t in lim.items():
        if n[:3] == "leg": orn += [t.band(f"{n}_a{i}", u, w, h_, c, round=.8) for i, (u, w, h_, c) in enumerate(((.905, .024, .011, E), (.935, .016, .007, D)))]+[t.band(f"{n}_k", .565, .016, .007, E, round=.8)]
        else: orn += [t.band(f"{n}_w{i}", u, w, h_, c, round=.8) for i, (u, w, h_, c) in enumerate(((.93, .018, .009, E), (.90, .016, .006, D)))]+[t.band(f"{n}_u", .285, .024, .009, E, round=.6)]
    # head: calm face, tall crown of matted hair, locks that fly out to both sides
    hd, z = serene(P, "m", .75, jaw=.92, wide=.98); hd.append(long_ear(P, 1.0, jewel=True)); hc = V(0, .655, -.075)
    hair = [ball("cap", R(hc+V(0, .03, -.02)), [.740, .76, .88], D), ball("face_cut", [0, .30, .44], [.62, .92, .66], D, mode="sub", blend=.02), box("low", [0, -.30, 0], [2, 1.1, 2], D, mode="sub")]
    hair += [ball("curl", R([.335*sin(a), .735-.05*abs(sin(a)), -.03+.395*cos(a)]), [.080, .080, .070], D, **(X if a else {})) for a in (0, 16, 33, 51, 70)]
    hair += [turned("band", [(0, .80), (.375, .801), (.392, .82), (.392, .86), (.375, .88), (0, .881)], E), turned("jata", [(0, .86), (.335, .861), (.345, .92), (.325, .98), (.305, 1.0), (.318, 1.05), (.295, 1.12), (.262, 1.14), (.272, 1.19), (.245, 1.26), (.205, 1.28), (.212, 1.32), (.175, 1.39), (.120, 1.415), (.125, 1.45), (.07, 1.50), (0, 1.52)], D)]
    hair[-2]["at"] = R(V(*hair[-2]["at"])+V(0, 0, -.06)); hair[-1]["at"] = R(V(*hair[-1]["at"])+V(0, 0, -.07))
    hair += [ball("groove", [0, 1.09, -.07], [.028, .60, .050], G, mode="sub", repeat=rad(16, .315), rotate=None), *[ball(f"leaf{i}", R([0, .985, -.07]), [.10, .19, .05], E, repeat=rad(9, .315)) for i in range(1)], s_("moon", [(.13+.075*cos(a), 1.17+.075*sin(a), .265, .024*(1-abs(a+45)/130*.55)) for a in range(-155, 66, 30)], E, 0), grp("Plaque", [ball("leaf", [0, .07, 0], [.13, .22, .05], E), ball("gem", [0, .04, .02], [.055, .080, .04], D)], at=[0, .86, .315])]
    fly = []
    for i, (y0, y1, y2, x2, dz) in enumerate(((.86, 1.10, .98, 1.62, 0), (.74, .86, .74, 1.86, .015), (.62, .62, .48, 1.92, 0), (.50, .38, .24, 1.78, .015), (.38, .14, .02, 1.48, 0))):
        fly.append(s_(f"lock{i}", [(.26, y0, -.30, .070), (.60, (y0+y1)/2+.05, -.29+dz, .066), (1.0, y1, -.27+dz, .062), (1.35*x2/1.8, (y1+y2)/2-.045, -.25+dz, .058), (x2, y2+.02, -.24+dz, .052), (x2+.085, y2+.100, -.24+dz, .043), (x2+.01, y2+.170, -.24+dz, .034), (x2-.055, y2+.105, -.24+dz, .026)], D, 0, **X))
    fly += [ball(f"flower{i}", R([x, y, -.24]), [.12, .12, .10], E, **X) for i, (x, y) in enumerate(((.98, .99), (1.12, .76), (1.14, .49), (1.02, .25), (.62, .80), (.66, .52)))]
    head = Q.headgrp("Head", [*hd, grp("Hair", hair), *fly], blend=.006)
    # the dwarf of ignorance under the right foot
    y = lambda q: q-.262; fr = J["ankleR"]
    dw = [grp("Dwarf", [ball("chest", [-.20, y(.135), .0], [.32, .235, .27], C), ball("belly", [-.02, y(.130), .01], [.34, .245, .29], C, blend=.05), ball("seat", [.17, y(.135), .0], [.27, .245, .28], C, blend=.05), s_("leg0", [(.20, y(.12), .07, .080), (.36, y(.085), .15, .070), (.24, y(.052), .225, .050), (.12, y(.045), .235, .040)], C, .02), s_("leg1", [(.22, y(.12), -.06, .080), (.42, y(.13), -.08, .066), (.52, y(.23), -.05, .048), (.55, y(.300), -.03, .036)], C, .02), s_("foot1", [(.55, y(.300), -.03, .036), (.51, y(.335), -.01, .032), (.46, y(.340), .0, .024)], C, .01), s_("foot0", [(.12, y(.045), .235, .040), (.06, y(.040), .250, .034), (.01, y(.032), .250, .026)], C, .01),
           s_("arm0", [(-.27, y(.15), .10, .058), (-.20, y(.060), .200, .050), (-.33, y(.052), .245, .040), (-.41, y(.095), .220, .034)], C, .02), s_("arm1", [(-.28, y(.15), -.10, .058), (-.36, y(.06), -.18, .048), (-.48, y(.050), -.12, .038)], C, .02), s_("neck", [(-.30, y(.16), .0, .075), (-.39, y(.20), .02, .070)], C, .02), s_("cloth_line", [(.10, y(.262), -.03, .012), (.085, y(.225), .115, .012), (.08, y(.12), .165, .012), (.085, y(.03), .14, .012)], E, 0)])]
    hd2, _ = serene(P, "m", 1.6, mark=False, jaw=1.1, wide=1.08, smile=.2); hd2 = [q for q in hd2 if q["name"] not in ("eyebrow",)]
    dw.append(grp("Dwarf_head", [*hd2, ball("ear", [.33, .44, -.03], [.09, .22, .15], C, mirror="x"), ball("hair", [0, .70, -.13], [.74, .70, .80], D), ball("curl", [0, .80, -.13], [.13, .13, .13], D, repeat=rad(12, .345))], at=[-.455, y(.160), .045], rotate=[-14, -24, 8], size=.195, blend=.006))
    fig = grp("Figure", [*skin, *drum, *flame, *cl, *belt, *nk, *orn, head, *dw], at=[.015, .185+.262*f-.004, .0], size=f)
    # ring with plain flame-shaped points, on a lotus base
    rc, Ri, Ro = .765, .600, .648; n = 31
    rg = [grp("Ring", [cyl("o", [0, 0, 0], Ro, .046, C, axis="z", round=.15), cyl("i", [0, 0, 0], Ri, .2, C, axis="z", mode="sub"), cyl("line", [0, 0, 0], .624, .3, G, axis="z", mode="seam", blend=.005)], at=[0, rc, -.012]),
          grp("Points", [grp("ring", [ball("bead", [0, 0, 0], [.032, .032, .060], E, repeat=rad(62, .624, "z"))]), grp("fl", [grp("f", [lens("mid", [0, .036, 0], .058, .024, .034, E, rotate=[0, 0, 90]), grp("side", [lens("s", [.022, .018, 0], .034, .014, .028, C, rotate=[0, 0, 58])], mirror="x")], at=[0, Ro, 0])], repeat=rad(n, 0, "z"))], at=[0, rc, -.012])]
    base = [box("slab", [0, .024, 0], [.76, .048, .72], C, round=.06), box("slab_line", [0, .024, 0], [1, .007, 1], G, mode="seam", blend=.004), box("slab2", [0, .055, 0], [.72, .020, .69], D, round=.05), lotus_seat(.350, .125, P, 14, .060)]
    about = ("Dancing Shiva (Nataraja), cast bronze, looks along +z. Mass: a posed body on the bent right leg, the left leg lifted across; the right foot stands on the dwarf who lies on the lotus base. Four arms: the front right hand raised open, the front left arm laid across the chest and pointing to the lifted foot, the back hands with the hourglass drum and a bronze flame on a dish. Calm face with lowered lids, a tall crown of matted hair with the crescent, long locks that fly out to both sides and curl. "
             "Waistcloth: hips and thighs a little larger, with cut folds, belt, clasp and a sash that reaches the ring. Ring: a disc minus a disc, a cut line, one bead and one plain flame-shaped point repeated round it. Base: slab and round double lotus of repeated petals. Not mirrored: the pose is not.")
    return about, tags("statue", ["nataraja", "dancing shiva", "shiva statue", "hindu bronze", "temple bronze", "cosmic dancer"], "ground", {"Metal": {"material": "bronze"}}, setting=["temple"], depicts="shiva", sockets=heads(Q.on("head", (0, .70, -.06))*f+V(.015, .185+.262*f, 0), .70*Q.hs*f)), [L("Metal", [*base, *rg, fig], .4, .85)]

# ================================================================ seated Buddha
SND = dict(C=BUFF, G=BUFF_J, D=BUFF_D, E=BUFF_L)
def fade(m, o=-.004, e=-.0155): return [e, *([o-.004]+[o]*(m-4)+[o-.004]), e]
def curls(c, h, keep, n, d, col):
    """Snail curls as small balls spread evenly over an ellipsoid (centre c, half axes h), mirrored in x: keep(p) says where hair grows."""
    o = []; g = math.pi*(3-math.sqrt(5))
    for i in range(n):
        y = 1-2*(i+.5)/n; r = math.sqrt(1-y*y); a = g*i; u = V(r*math.sin(a), y, r*math.cos(a)); p = V(*c)+u*V(*h)
        if u[0] >= .045 and keep(p): o.append(ball(f"curl{i}", R(p), [d]*3, col, mirror="x"))
        elif abs(u[0]) < .045 and keep(p): o.append(ball(f"curl{i}", R(p*V(0, 1, 1)), [d]*3, col))
    return o
def statue_buddha_indian():
    P = SND; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.02, **k: spl(n, pts, c, b, **k); f = 1.25; HY = .27
    Q = Person(1.76, "m", .98, pelvis=dict(at=(0, -.02), drop=.825), chest=(1, 0, 0), head=(5, 0, 0), head_size=1.19, feet=dict(L=dict(ankle=(-.12, .13, .30)), R=dict(ankle=(.12, .17, .32))),
               hands=dict(L=dict(at=(.118, .250, .225), fwd=(-1, 0, .10), palm=(0, 1, -.10), pose="flat"), R=dict(at=(-.112, .285, .220), fwd=(1, 0, .10), palm=(0, 1, -.10), pose="flat")), elbows=dict(L=(1, -.45, -.25), R=(-1, -.45, -.25)))
    Q.report(); J = Q.J; lw = .014
    torso = Q.torso(C, lw, waist=.92); lt = Tube([(.09, .125, -.02, .118), (.24, .115, .09, .112), (.385, .095, .185, .088), (.27, .100, .285, .080), (.08, .105, .325, .066), (-.02, .110, .320, .054)]); rt = Tube([(-.09, .125, -.02, .118), (-.24, .115, .09, .112), (-.385, .095, .185, .088), (-.27, .115, .290, .080), (-.08, .145, .335, .064), (.03, .160, .325, .052)])
    al, ar = (Q.arm_tube(q, lw+.004) for q in "LR")
    robe = [*torso, lt.shape("leg_l", C, .035), rt.shape("leg_r", C, .025), al.shape("arm_l", C, .03), ar.shape("arm_r", C, .03)]
    # cloth that hangs from the forearms on to the thighs
    robe += [s_("fall0", [(.245, .40, .03, .050), (.275, .28, .07, .060), (.285, .17, .10, .070)], C, .045, **X), s_("fall1", [(.235, .30, .14, .042), (.265, .22, .16, .050), (.275, .16, .16, .060)], C, .045, **X)]
    neck = [put("neck_cut", rot((14, 0, 0)), Q.on("chest", (0, .400, .040)), [ball("scoop", [0, 0, 0], [.170, .130, .165], C)], mode="sub", blend=.006)]
    F = Hide(torso); v = around(-.02); ny = J["neck"][1]
    def u_fold(i, y0, dip, half, r=.0125, side_=0, m=9):     # one hanging fold: a catenary from shoulder to shoulder
        t = np.linspace(-1, 1, m); pts = [(side_+half*q, y0-dip*(1-abs(q)**2.2)) for q in t]; q = dense(pts, 2); return lay(f"fold{side_}_{i}", F, v, q, r, fade(len(q)), C, .010)
    fo = [u_fold(i, ny-.055-.012*i, .050+.043*i, 36+2.6*i) for i in range(8)]
    fo += [u_fold(i, ny-.030-.030*i, .030+.045*i, 40+2*i, side_=180) for i in range(6)]
    ring_ = lambda n, t, us, a0, a1, sl, r=.0120: [lay(f"{n}{i}", Hide([t.shape("x", C)]), on_tube(t), dense([(u+sl*math.cos(math.radians((a-(a0+a1)/2)*.9)), a) for a in np.linspace(a0, a1, 6)], 2), r, fade(6), C, .010) for i, u in enumerate(us)]
    fo += ring_("fl", al, (.14, .22, .30, .385, .47, .56, .65, .74, .83), -118, 118, .035)+ring_("fr", ar, (.14, .22, .30, .385, .47, .56, .65, .74, .83), -118, 118, .035)
    fo += ring_("sl", lt, (.50, .575, .65, .725, .80), -10, 135, -.03, .0125)+ring_("sr", rt, (.50, .575, .65, .725, .80, .87), -140, 20, -.03, .0125)
    fo += ring_("tl", lt, (.24, .315, .39), -120, 0, .02, .0125)+ring_("tr", rt, (.24, .315, .39), 0, 120, .02, .0125)
    e = [al.cuff("cuff_l", .93, .030, .006, E, dark=G), ar.cuff("cuff_r", .93, .030, .006, E, dark=G), spl("collar", [(*p, .0145) for p in snap(SDF(torso), [Q.on("chest", (0, .392, .034))+rot((22, 0, 0))@V(.098*sin(a_), 0, .096*cos(a_)) for a_ in range(0, 421, 30)], .004)], E, .004)]
    # the hem spread in front as a fan
    fan = [grp("Fan", [S("cylinder", "leaf", [0, .012, .10], [.46, .034, .42], C, round=.7), *[ball(f"scallop{i}", R([.225*sin(a), .010, .10+.205*cos(a)]), [.085, .034, .085], C, blend=.012) for i, a in enumerate(range(-75, 76, 25))], *[box(f"pleat{i}", R([.12*sin(a), .036, .06+.12*cos(a)]), [.011, .020, .30], G, rotate=[0, a, 0], mode="sub", blend=.006) for i, a in enumerate((-62.5, -37.5, -12.5, 12.5, 37.5, 62.5))]], at=[0, 0, .262], size=.74)]
    feet = [*foot_("R", C, .95, V(.035, .215, .365), basis((-.05, -.72, -.70), (1, .10, -.12)))]
    skin = [spl('neck', [(*Q.on('chest', (0, .36, -.02)), .076), (*Q.on('chest', (0, .43, -.008)), .062), (*Q.on('head', (0, .30, -.12)), .064)], C, .02), *feet, *Q.hand("L", C), *Q.hand("R", C)]
    # head
    hd, z = serene(P, "m", .30, jaw=.94, wide=1.0, smile=.55, lips=1.25); hd.append(long_ear(P, 1.0)); hc, hh = (0, .665, -.080), (.372, .385, .448)
    line = lambda p: p[1] > (.775 if p[2] > .20 else .775-(.20-p[2])*.62 if p[2] > -.08 else .60-(-.08-p[2])*1.15)
    hair = [ball("cap", R(hc), R(2*V(*hh)-.02), D), ball("face_cut", [0, .305, .46], [.68, .93, .74], D, mode="sub", blend=.02), box("low", [0, -.30, -.1], [2, 1.05, 2], D, mode="sub"), ball("ushnisha", [0, 1.035, -.11], [.36, .27, .36], D, blend=.05)]
    hair += curls(hc, hh, line, 190, .100, D)+curls((0, 1.035, -.11), (.175, .130, .175), lambda p: p[1] > 1.045, 40, .085, D)
    head = Q.headgrp("Head", [*hd, grp("Hair", hair)], blend=.006)
    nt = Tube([(*Q.on("chest", (0, .390, -.014)), .069), (*Q.on("head", (0, .06, -.12)), .064)]); nl = [t for i, u in enumerate((.30, .62)) for t in [nt.ring(f"neck{i}", u, .0100, C, -100, 100, lift=-.0045, m=7, blend=.006)]]
    hy, hz = Q.on("head", (0, .62, 0))[1], Q.on("head", (0, .5, -.52))[2]
    halo = [grp("Halo", [cyl("disc", [0, 0, 0], .345, .060, C, axis="z", round=.25), cyl("line", [0, 0, 0], .305, .4, G, axis="z", mode="seam", blend=.006), cyl("field", [0, 0, .050], .285, .060, D, axis="z", round=.1, mode="sub")], at=R([0, hy, hz-.010])), s_("stem", [(0, .60, -.10, .07), (0, .80, hz+.03, .045)], C, .0)]
    fig = grp("Figure", [grp("Robe", [*robe, *neck, *fo]), *e, *fan, *skin, *nl, head, *halo], at=[0, HY-.004, -.14], size=f)
    about = ("Seated Buddha carved from buff sandstone, looks along +z, in meditation: legs crossed, the right foot on the left thigh with its sole up, right hand laid on the left in the lap, lowered lids, calm mouth. Mass: a posed body whose thin robe is that body a little larger, over both shoulders, falling from the forearms to the thighs. Raised: the fine folds, one rounded cord each, hanging in even arcs over chest and back and running round arms and legs; the hem lies in front as a pleated fan. Cut: neckline, neck lines, eye slits, pierced ear lobes. "
             "Added: snail curls set evenly over hair and crown knob, mark on the brow. A plain round halo with one sunk field behind the head, a rectangular lotus plinth. The body is nearly a mirror image, hands and feet are not.")
    return about, tags("statue", ["buddha", "buddha statue", "seated buddha", "meditating buddha", "sandstone buddha"], "ground", {"Stone": CARVED("sandstone")}, setting=["temple"], depicts="buddha", sockets=heads(Q.on("head", (0, .69, -.075))*f+V(0, HY, -.14), .76*Q.hs*f)), [L("Stone", [plinth(1.36, 1.02, HY, P, .092), fig], .85)]

# ================================================================ writing
IP = "indian/props/"
TYPES = {"statue_elephant": "statues", "nandi": "statues", "statue_ganesha": "religious", "statue_nataraja": "religious", "statue_buddha_indian": "religious", "statue_apsara": "statues", "throne_lion_indian": "furniture", "howdah": "vehicles"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/IP/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
