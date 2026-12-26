"""HE50 Indian statues and seats: brass elephant, Nandi, Ganesha, Nataraja; Buddha, temple dancer, lion throne, howdah.
Usage: python tools/designs/he50.py [type ...]   (writes candidates/c01.json)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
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
    return about, tags("statue", ["ganesha", "ganesh statue", "elephant god", "hindu statue", "temple statue", "stone idol"], "ground", {"Stone": CARVED("stone")}, setting=["temple", "home"], depicts="ganesha", sockets=heads((0, 1.24, -.03), .27)), [L("Stone", [lotus_seat(.56, HY, P, 28), fig], .75)]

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
    base = [box("slab", [0, .024, 0], [.76, .048, .72], C, round=.06), box("slab_line", [0, .024, 0], [1, .007, 1], G, mode="seam", blend=.004), box("slab2", [0, .055, 0], [.72, .020, .69], D, round=.05), lotus_seat(.350, .130, P, 30, .055)]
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
    e = [al.cuff("cuff_l", .93, .030, .006, E, dark=G), ar.cuff("cuff_r", .93, .030, .006, E, dark=G), spl("collar", [(*p, .0112) for p in snap(SDF(torso), [Q.on("chest", (0, .392, .034))+rot((22, 0, 0))@V(.098*sin(a_), 0, .096*cos(a_)) for a_ in range(0, 421, 30)], .001)], C, .004)]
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

# ================================================================ temple dancer
from people import skirt
RST = dict(C="#b0614f", G="#743a30", D="#9a5243", E="#c67a66")
def statue_apsara():
    P = RST; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.02, **k: spl(n, pts, c, b, **k); f = .72; HY = .165
    Q = Person(1.66, "f", .96, pelvis=dict(at=(-.050, .005), drop=.075, rot=(0, -6, -9)), chest=(-2, 8, 9), head=(3, 14, -12), head_size=1.10,
               feet=dict(R=dict(at=(-.075, .010), yaw=-32), L=dict(at=(.150, .090), yaw=40, heel=24)), knees=dict(R=(-.7, 0, 1), L=(.9, 0, 1)),
               hands=dict(R=dict(at=(-.215, 1.640, .055), fwd=(.93, .30, .10), palm=(-.25, .93, .25), pose="open"), L=dict(at=(.430, 1.030, .120), fwd=(.62, -.70, .30), palm=(-.55, -.62, -.30), pose="rest")), elbows=dict(R=(-1, .15, -.1), L=(1, -.3, -.55)))
    Q.report(); J = Q.J; torso = Q.torso(D, .006, waist=.94); al, ar = Q.arm_tube("L"), Q.arm_tube("R"); o, M = Q.pelvis_
    top = [grp("Bodice", [*torso, *[Tube([(*t.at(u)[:3], t.at(u)[3]+.008) for u in (0, .15, .28, .40)]).shape("sleeve", D, .02) for t in (al, ar)]])]; FT = Hide(torso)
    skin = [*Q.neck(C), al.shape("arm_l", C), ar.shape("arm_r", C), *Q.hand("L", C), *Q.hand("R", C), *Q.foot("L", C), *Q.foot("R", C)]
    sl = [t.band(n, .400, .026, .013, E, round=.7) for n, t in (("hem_l", al), ("hem_r", ar))]+[t.band(n, .355, .012, .012, C, round=.9) for n, t in (("hem2_l", al), ("hem2_r", ar))]
    # skirt: pleats from the hips to the ankles, the thighs press through
    lt, rt = Q.leg_tube("L", .010), Q.leg_tube("R", .010); kn = [s_("press"+q, [(*t.at(u)[:3], t.at(u)[3]) for u in (.10, .28, .44, .56)]+[(*(V(*t.at(.72)[:3])-V(0, 0, .02)), t.at(.72)[3]*.85), (*(V(*t.at(.88)[:3])-V(0, 0, .03)), t.at(.88)[3])], C, .05) for q, t in (("l", lt), ("r", rt))]
    wy = o[1]+.045
    sk = [skirt("Skirt", C, (o[0]+.005, wy, o[2]-.002, .158, .118), (.030, .075, .020, .285, .215), folds=30, r=(.0115, .030), depth=.004, drift=0, seed=4, press_blend=.022, ease=1.05, press=kn, inner=.03, blend=.010, mids=(.33, .68))]
    HS = Hide([*bigger([x for x in torso if x["name"] in ("Pelvis", "Waist")], .012, C), *kn]); v = around(o[2], o[0])
    hipy = lambda a: wy-.045+.018*math.sin(math.radians(a))
    girdle = [grp("Yoke", [*bigger([x for x in torso if x["name"] in ("Pelvis", "Waist")], .016, D), put("slab", M, o+M@V(0, .030, 0), [box("slab", [0, 0, 0], [1.2, .10, 1.2], D)], mode="intersect")])]
    ring_ = lambda dy: [(a, wy+dy-.028*math.sin(math.radians(a))*-1) for a in range(-180, 181, 24)]
    girdle += [lay("belt", HS, v, ring_(.022), .015, .001, E), lay("belt_low", HS, v, ring_(-.040), .013, .008, E), *string("stud", HS, v, [(a, y) for a, y in ring_(-.009) if abs(a) <= 100], .032, E, 17, .012)]
    # a long pleated panel in front, its hem cut in steps, and two strings of beads that swing over the hips
    px, pz = o[0]+.012, .0; pan = []
    for i, (x, y1) in enumerate(((-.054, .30), (-.027, .24), (0, .19), (.027, .24), (.054, .30))): pan.append(s_(f"pan{i}", [(px+x*.55, wy-.03, o[2]+.128, .013), (px+x*.8+.012, .62, .185, .0175), (px+x+.024, .42, .210, .0195), (px+x*1.25+.034, y1, .236, .021)], E if i == 2 else D, .006))
    HK = Hide([kn[0], kn[1], *bigger([x for x in torso if x["name"] == "Pelvis"], .016, C)])
    swing = []
    for sg in (1, -1):
        for j, (dip, m) in enumerate(((.10, 11), (.17, 14))):
            pts = [(o[0]+sg*(.035+.135*t), wy-.055-dip*4*t*(1-t)-.01*t) for t in np.linspace(0, 1, 7)]; Pp, Nn = HK.hits([front(*p) for p in pts]); l = Tube([(*(p+n*(.014+.012*j)), .01) for p, n in zip(Pp, Nn)])
            swing += [ball(f"sw{sg}{j}{i}", R(l.at((i+.5)/m)[:3]), [.028]*3, E) for i in range(m)]
    # shawl ends that fly out behind on both sides
    sh = []
    for sg, pts in ((1, [(.13, wy+.01, -.06), (.27, wy-.05, -.09), (.37, wy-.20, -.08), (.42, wy-.36, -.05), (.52, wy-.44, -.03)]), (-1, [(-.18, wy+.02, -.06), (-.31, wy-.03, -.09), (-.40, wy-.17, -.08), (-.44, wy-.33, -.05), (-.54, wy-.40, -.03)])):
        sh.append(grp(f"Shawl{sg}", [s_(f"s{i}", [(x+dx*sg*t, y+dx*(.8 if t < .5 else .3), z, .0170) for (x, y, z), t in zip(pts, (.1, .5, 1, 1, 1))], (D, E, D)[i], .006) for i, dx in enumerate((-.028, 0, .028))]))
    # jewels
    c0 = Q.on("chest", (0, .1, 0)); vc = around(c0[2], c0[0]); cy = J["neck"][1]; orn = []
    ncol = lambda n, dy, dip, r_, c, off=.004: lay(n, FT, vc, dense([(a, cy-dy-dip*(1+math.cos(math.radians(a)))/2) for a in range(-180, 181, 30)], 3), r_, off, c)
    orn += [spl("neckline", [(*p, .0110) for p in snap(SDF(torso), [Q.on("chest", (0, .366, .030))+Q.chest_[1]@rot((26, 0, 0))@V(.100*sin(a), 0, .100*cos(a)) for a in range(0, 421, 30)], .002)], E, .002), *string("pearl", FT, vc, [(-50, cy-.050), (-30, cy-.092), (0, cy-.112), (30, cy-.092), (50, cy-.050)], .025, E, 15, .004)]
    cp = [Q.on("chest", (x, y, .3)) for x, y in ((.075, .335), (.052, .27), (.012, .20), (0, .13), (0, .10))]; ds = -Q.chest_[1][:, 2]
    for sg in (1, -1):
        q = [Q.on("chest", (sg*x, y, .3)) for x, y in ((.085, .325), (.060, .255), (.018, .175), (0, .125))]; Pp, Nn = FT.hits([(p, ds) for p in q]); l = Tube([(*(p+n*.005), .01) for p, n in zip(Pp, Nn)]); orn += [ball(f"long{sg}{i}", R(l.at((i+.5)/9)[:3]), [.022]*3, C) for i in range(9)]
    (p,), (nn,) = FT.hits([(Q.on("chest", (0, .115, .3)), ds)]); orn.append(ball("pendant", R(p+nn*.006), [.044, .060, .026], E, rotate=frame(nn, (0, 1, 0))))
    for n, t in (("l", al), ("r", ar)): orn += [t.band(f"bangle_{n}{i}", u, .014, .007, (E, D, E)[i], round=.8) for i, u in enumerate((.865, .900, .935))]
    for n, t in (("l", Q.leg_tube("L")), ("r", Q.leg_tube("R"))): orn += [t.band(f"anklet_{n}", .955, .026, .010, E, round=.7)]
    # head: hair combed back into a large side knot with a ring of blossoms, a band with a leaf in front
    hd, z = serene(P, "f", .85, smile=1.0, lips=1.2); hd.append(long_ear(P, 1.0, jewel=True)); X_ = V(0, .650, -.080)
    hair = [ball("cap", R(X_), [.745, .78, .90], D), ball("nape", [0, .36, -.24], [.58, .56, .50], D, blend=.06), ball("face_cut", [0, .305, .45], [.60, .92, .72], D, mode="sub", blend=.02), box("low", [0, -.40, 0], [2, 1.1, 2], D, mode="sub")]
    FH = Hide(hair[:2]); lines = []
    for i, a in enumerate((14, 32, 50, 68, 86)):
        pts = []
        for ph in np.linspace(30-3*i, 150, 6): d = V(sin(a), cos(a)*sin(ph), cos(a)*cos(ph)); pts.append((X_+d*2, -d))
        Pp, Nn = FH.hits(pts); lines.append(spl(f"comb{i}", [(*(p+n*.006), .014) for p, n in zip(Pp, Nn)], G, .006, mode="sub", **X))
    kc = V(.10, .80, -.60); knot = [grp("Knot", [ball("bun", [0, 0, 0], [.48, .46, .40], D), *[s_(f"coil{i}", [((.19-.055*i)*cos(a), (.185-.055*i)*sin(a), .115+.045*i, .030) for a in range(0, 361, 45)], D, .008) for i in range(3)], ball("blossom", [0, 0, -.075], [.115, .115, .100], E, repeat=rad(13, .250, "z")), ball("pin", [0, 0, .24], [.09, .09, .08], E)], at=R(kc), rotate=[-28, 172, 0])]
    band = [lay("band", FH, lambda a, y: (X_*V(1, 0, 1)+V(3*sin(a), y, 3*cos(a)), V(-sin(a), 0, -cos(a))), dense([(a, .845-.0011*abs(a)) for a in range(-105, 106, 30)], 3), .026, .008, E), *[ball(f"bs{i}", R(p+n*.022), [.052]*3, C) for i, (p, n) in enumerate(zip(*FH.hits([(X_*V(1, 0, 1)+V(3*sin(a), .845-.0011*abs(a), 3*cos(a)), V(-sin(a), 0, -cos(a))) for a in (-90, -72, -54, -36, -18, 18, 36, 54, 72, 90)])))]]
    (p,), (nn,) = FH.hits([(V(0, .86, 3), V(0, 0, -1))]); band.append(grp("Leaf", [ball("leaf", [0, .06, 0], [.15, .25, .06], E), ball("gem", [0, .035, .022], [.062, .085, .05], D), *[ball(f"side{sg}", [sg*.095, .02, -.012], [.10, .15, .05], E, rotate=[0, 0, -sg*30]) for sg in (1, -1)], ball("drop", [0, -.095, .012], [.042, .070, .040], E)], at=R(p), rotate=frame(nn, (0, 1, 0))))
    head = Q.headgrp("Head", [*hd, grp("Hair", [*hair, *lines]), *knot, *band], blend=.006)
    fig = grp("Figure", [*top, *skin, *sl, *sk, *girdle, *pan, *swing, *sh, *orn, head], at=[.020, HY-.004, -.015], size=f)
    about = ("Dancing temple figure carved from red sandstone on a round lotus base, looks along +z. Mass: a posed body in the threefold bend: weight on the right foot, the left heel lifted, the right hand turned up over the head, the left arm swung out to the side with a falling hand. She wears a fitted bodice with short sleeves down to the waist and a long skirt to the ankles: an oval bell of thirty pleats, each one tapering fold, hollow below, the thighs pressing through. "
             "Added: hip belts with studs, a stepped pleated panel, swags of beads, shawl ends that fly out, necklaces, bangles, anklets, disc earrings, a side knot with a ring of blossoms, a leaf on the brow band. Cut: combed lines, eye slits, mouth. Not mirrored: the pose is not.")
    return about, tags("statue", ["apsara", "temple dancer", "dancing woman statue", "celestial dancer", "indian dancer statue"], "ground", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"], depicts="dancer", sockets=heads(Q.on("head", (0, .70, -.075))*f+V(.020, HY, -.015), .75*Q.hs*f)), [L("Stone", [lotus_seat(.34, HY, P, 24), fig], .85)]

# ================================================================ lion throne
from beasts import lock
GLD = dict(C="#c39a3c", G="#6d4f19", D="#a67f2c", E="#dbb65a")
def lion(P):
    """A standing Indian lion, soles on y 0, shoulder .62 high, facing +z: broad chest, flame-lock mane, calm closed jaws."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.03, **k: spl(n, pts, c, b, **k)
    body = [ball("chest", [0, .480, .200], [.235, .330, .270], C), s_("barrel", [(0, .50, .16, .115), (0, .490, -.08, .098), (0, .50, -.28, .112)], C, .04), ball("rump", [0, .485, -.285], [.215, .270, .255], C, blend=.04), ball("mane", [0, .665, .235], [.255, .370, .290], C, blend=.05),
            s_("fore", [(.062, .470, .205, .070), (.072, .270, .235, .048), (.072, .075, .235, .040)], C, .03, **X), s_("hind", [(.068, .44, -.290, .086), (.080, .270, -.225, .058), (.082, .165, -.350, .037), (.082, .070, -.320, .037)], C, .03, **X)]
    feet = []
    for n, z in (("fore", .270), ("hind", -.285)):
        feet += [ball(n+"_paw", [.074, .036, z], [.104, .076, .150], C, blend=.018, **X), *[s_(f"{n}_toe{i}", [(.074+dx, .046, z+.030, .020), (.074+dx*1.1, .026, z+.076-abs(dx)*.3, .019)], C, .006, **X) for i, dx in enumerate((-.033, 0, .033))]]
    F = Hide(body); sd = side(1)
    ln = [groove(f"rib{i}", F, sd, dense([(z, .56), (z-.012, .49), (z+.004, .43)], 2), .0100, G, .008, blend=.004, **X) for i, z in enumerate((-.02, -.075, -.13))]+[groove("haunch", F, sd, dense([(-.185, .39), (-.165, .47), (-.21, .56), (-.29, .60)], 2), .0105, G, .010, blend=.004, **X)]
    tail = [s_("tail", [(0, .56, -.390, .030), (0, .47, -.440, .024), (.0, .32, -.445, .021), (0, .22, -.400, .020)], C, .012), s_("tuft", [(0, .235, -.405, .020), (0, .180, -.385, .040), (0, .125, -.385, .030), (0, .085, -.40, .011)], D, .01)]
    # mane: pointed locks in rows, from the back rows to the front
    rv = lambda a, y: (V(2*sin(a), y+.0, .22+2*cos(a)), V(-sin(a), 0, -cos(a))); mane = []; j = 0
    for y0, dy, As, rr in ((.560, .150, (0, 24, 50, 78, 106, 136, 166), .032), (.665, .140, (12, 38, 66, 94, 122, 152, 180), .033), (.765, .130, (28, 56, 84, 112, 142, 170), .033)):
        for a in As:
            sw = 7*(-1)**j; j += 1; k = X if 2 < a < 178 else {}
            mane.append(lock(f"lock{j}", F, rv, [(a, y0), (a+sw*(a > 2), y0-dy*.5), (a-sw*.3*(a > 2), y0-dy)], rr, (D, C)[j % 2], .30, .004, .003, **k))
    # head, .24 wide
    hm = [ball("skull", [0, .02, .0], [.200, .185, .210], C), ball("brow", [.045, .055, .065], [.085, .060, .080], C, blend=.02, **X), box("muzzle", [0, -.022, .110], [.112, .090, .130], C, round=.75, blend=.025), ball("pad", [.032, -.034, .155], [.072, .062, .060], C, blend=.012, **X), ball("chin", [0, -.074, .125], [.080, .050, .080], C, blend=.014), ball("cheek", [.070, -.030, .040], [.080, .110, .110], C, blend=.02, **X)]
    HF = Hide(hm); g = lambda n, pts, w=.0100, d=.008, **k: groove(n, HF, front, pts, w, G, d, blend=.002, **k)
    (p,), (nn,) = HF.hits([look([.052, .026, .095], 24, 0)(0, 0)]); fr = frame(nn, (0, 1, 0)); up = 4
    hd = [*hm, grp("Eye", [ball("socket", [0, 0, 0], [.056, .036, .012], G), ball("ball", [0, -.001, .002], [.040, .026, .020], E), ball("pupil", [0, -.001, .012], [.011, .011, .006], G)], at=R(p), rotate=fr, **X), lay("lid", HF, front, [(.026, .024), (.050, .046), (.080, .032)], .0105, .003, C, .003, **X),
          ball("nose", [0, .008, .172], [.058, .036, .036], D, blend=.004), g("lip_mid", [(0, -.008), (0, -.045)], .0100, .006), g("lip", [(0, -.050), (.026, -.056), (.052, -.050), (.066, -.032)], .0100, .010, **X), *[ball(f"dot{i}", R(q), [.010]*3, G, mode="sub", **X) for i, q in enumerate(((.040, -.028, .182), (.050, -.040, .172), (.034, -.042, .184)))],
          grp("Ear", [ball("shell", [0, .02, 0], [.070, .090, .040], C), ball("cup", [0, .022, .018], [.040, .056, .026], G, mode="sub")], at=[.088, .096, -.020], rotate=[-8, 24, -28], **X)]
    ruff = [ball(f"ruff{i}", R([.118*sin(a), .012+.118*cos(a), -.018]), [.056, .100, .064], (D, E)[i % 2], rotate=[0, 0, -a], **(X if 0 < a < 180 else {})) for i, a in enumerate((0, 26, 72, 98, 124, 150, 180))]
    return [grp("Body", [*body, *feet, *ln, *tail])]+mane+[grp("Head", [*ruff, *hd], at=[0, .775, .345], rotate=[3, 0, 0], size=1.08)]
def throne_lion_indian():
    W_, WD, WL = "#6b3d24", "#4a2918", "#865034"; A = GLD; C, G, D, E = A["C"], A["G"], A["D"], A["E"]; RD, RDD, RDL = "#a5302a", "#6f1c1a", "#bb463c"
    zb, th = -.395, .090
    # ---- wood: platform, seat box, back board
    b = lambda n, x, y0, y1, z0, z1, c, rd=.03, **k: bx(n, -x, x, y0, y1, z0, z1, c, rd, **k)
    wood = [b("foot", .665, 0, .040, -.50, .50, W_, .1), b("foot2", .640, .038, .085, -.475, .475, WD), b("floor", .665, .083, .120, -.50, .50, W_, .1)]
    wood += [grp("Seat", [b("box", .385, .11, .430, -.42, .345, W_), grp("panels", [box("p", [0, .270, .345], [.205, .185, .030], WD)], repeat=lin(3, 1, 1, .250, 0, 0), mode="sub"), box("side", [.385, .270, 0], [.030, .185, .50], WD, mode="sub", mirror="x"), box("line", [0, .405, -.03], [2, .010, 2], WD, mode="seam", blend=.005)]), b("rim", .405, .428, .462, -.42, .370, WL, .15)]
    def arch(n, w, y0, ya, bb, z0, z1, c, **k): return grp(n, [bx("low", -w, w, y0, ya, z0, z1, c, 0), almond("top", [0, ya, (z0+z1)/2], w, bb, z1-z0, c)], **k)
    ya = 1.045; board = [arch("board", .395, .11, ya, .500, zb-th/2, zb+th/2, W_), arch("back_field", .300, .34, ya, .385, zb-th, zb-th/2+.018, WD, mode="sub"), arch("front_field", .290, .50, ya, .370, zb+th/2-.022, zb+th, WD, mode="sub"), arch("edge", .372, -.2, ya, .472, -2, 2, WD, mode="seam", blend=.005)]
    wood += [grp("Back", board), *[grp(f"Post{i}", [turned("post", [(0, .11), (.046, .111), (.046, .200), (.034, .215), (.034, .30), (.044, .32), (.034, .34), (.031, .70), (.030, .98), (.043, 1.00), (.043, 1.03), (.030, 1.05), (.036, 1.10), (.046, 1.12), (0, 1.121)], W_)], at=[.440, 0, zb], mirror="x") for i in range(1)]]
    wood.append(box("arm", [.505, .744, -.140], [.105, .044, .520], WL, round=.5, mirror="x"))
    # ---- gilded: lions, frame mouldings, leaves round the arch, crest, finials, bead rows
    lions = grp("Lions", [grp("lion", lion(A), at=[.505, .117, .040])], mirror="x")
    R_ = lambda a_, b_: (a_*a_+b_*b_)/(2*a_)
    def on_arch(w, bb, t):        # t 0 at the springing, 1 at the point: place on the right-hand arc and its outward angle
        q = R_(w, bb); an = math.asin(bb/q)*t; return V(w-q+q*math.cos(an), ya+q*math.sin(an)), math.degrees(an)
    fz = zb+th/2; gilt = [lions]
    for nm, w, bb, rr in (("in", .300, .383, .0130), ("out", .378, .479, .0115)):
        for sgz, zz in (("f", fz+.002), ("b", zb-th/2-.002)): 
            pts = [(w, .47 if nm == "in" and sgz == "f" else .34 if nm == "in" else .47, zz, rr), (w, .75, zz, rr)]+[(*on_arch(w, bb, t)[0], zz, rr) for t in (0, .25, .5, .75, .97)]+[(0, ya+bb-.004, zz, rr)]; gilt.append(spl(f"mould_{nm}_{sgz}", pts, E if nm == "in" else D, 0, **X))
    for i, t in enumerate((.06, .22, .38, .54, .70, .86)):
        q, an = on_arch(.395, .500, t); gilt.append(grp(f"leaf{i}", [ball("a", [.026, 0, 0], [.110, .080, .056], C), ball("b", [.030, 0, 0], [.066, .036, .076], E)], at=R([*q, zb]), rotate=[0, 0, r4(an)], **X))
    for i, y in enumerate((.56, .66, .76, .86, .96)): gilt.append(grp(f"ros{i}", [ball("p", [0, 0, 0], [.020, .030, .018], C, repeat=rad(6, .016, "z")), ball("h", [0, 0, .004], [.020]*3, E)], at=R([.339, y, fz+.004]), **X))
    for i, t in enumerate((.02, .22, .42, .62, .82)): q, an = on_arch(.339, .431, t); gilt.append(grp(f"rosa{i}", [ball("p", [0, 0, 0], [.020, .030, .018], C, repeat=rad(6, .016, "z")), ball("h", [0, 0, .004], [.020]*3, E)], at=R([*q, fz+.004]), **X))
    # crest: a lotus sun with a kalasha on top
    gilt += [grp("Crest", [cyl("disc", [0, 0, 0], .070, .110, D, axis="z", round=.2), ball("ray", [0, 0, 0], [.046, .080, .076], C, repeat=rad(12, .078, "z")), ball("petal", [0, 0, 0], [.034, .056, .128], E, repeat=rad(8, .040, "z")), ball("heart", [0, 0, 0], [.044, .044, .150], C)], at=[0, 1.500, zb]), grp("Kalash", [turned("k", [(0, 0), (.030, .001), (.022, .020), (.042, .040), (.050, .062), (.040, .086), (.018, .098), (.024, .108), (.016, .118), (.012, .150), (0, .178)], E)], at=[0, 1.590, zb])]
    gilt += [grp("Finial", [turned("k", [(0, 0), (.046, .001), (.050, .014), (.026, .024), (.050, .046), (.060, .074), (.050, .102), (.022, .118), (.030, .130), (.018, .142), (.014, .175), (0, .205)], C), cyl("ring0", [0, -.105, 0], .049, .020, E, round=.6), cyl("ring1", [0, -.800, 0], .050, .020, E, round=.6)], at=[.440, 1.118, zb], mirror="x")]
    gilt += [grp("Rosettes", [ball("p", [0, .270, .334], [.034, .062, .030], C, repeat=rad(8, .040, "z")), ball("h", [0, .270, .338], [.040, .040, .034], E)], repeat=lin(3, 1, 1, .250, 0, 0)), box("frieze", [0, .144, .345], [.77, .020, .020], D, round=.3), ball("bead_f", [0, .446, .370], [.022, .022, .018], E, repeat=lin(23, 1, 1, .034, 0, 0))]
    gilt += [ball("stud_f", [0, .062, .475], [.034, .034, .024], E, repeat=lin(21, 1, 1, .060, 0, 0), mirror="z"), ball("stud_s", [.640, .062, 0], [.024, .034, .034], E, repeat=lin(1, 1, 15, 0, 0, .060), mirror="x")]
    gilt += [grp("Back_flower", [ball("p", [0, 0, 0], [.052, .110, .026], C, repeat=rad(10, .078, "z")), ball("q", [0, 0, -.006], [.034, .060, .030], E, repeat=rad(10, .036, "z")), ball("h", [0, 0, -.010], [.044]*3, D)], at=[0, .98, zb-th/2+.016])]
    gilt += [box("arm_cap", [.505, .752, .125], [.112, .046, .024], E, round=.5, mirror="x"), box("arm_cap2", [.505, .752, -.335], [.112, .046, .024], E, round=.5, mirror="x")]
    # ---- red: padded back with buttons, loose cushion with piping and tassels
    pad = [grp("Pad", [arch("pad", .278, .505, ya, .352, fz-.024, fz+.018, RD), grp("puff", [ball("t", [0, 0, 0], [.200, .200, .070], RD, repeat=lin(3, 5, 1, .165, .165, 0))], at=[0, .87, fz+.012], blend=.02), arch("clip", .280, .505, ya, .355, -1, 1, RD, mode="intersect"), grp("buttons", [ball("d", [0, 0, 0], [.040, .040, .050], RDD, repeat=lin(2, 4, 1, .165, .165, 0))], at=[0, .87, fz+.034], mode="sub", blend=.018)]), ball("button", [0, .87, fz+.014], [.028, .028, .022], RDL, repeat=lin(2, 4, 1, .165, .165, 0))]
    cu = [box("cushion", [0, .518, .000], [.755, .120, .700], RD, round=.75), ball("crown", [0, .548, .0], [.70, .130, .65], RD, blend=.04)]
    H = Hide(cu); cu += [box("seam", [0, .518, 0], [2, .004, 2], RDD, mode="seam", blend=.006)]+[groove(f"crease{i}", H, over, q, .012, RDD, .007, blend=.012, **X) for i, q in enumerate(([(.33, .29), (.27, .235), (.20, .20)], [(.33, -.27), (.27, -.22), (.21, -.19)], [(.35, .20), (.29, .17)]))]
    tas = [grp("Tassel", [ball("knot", [0, 0, 0], [.036, .036, .036], E), lathe("fringe", [0, -.050, 0], [[.026, -.040], [.023, -.010], [.013, .035]], D)], at=[.370, .505, .345], mirror="x")]
    lay_ = [L("Wood", wood, .55), L("Wood_gilded", gilt, .35, .9), L("Cloth", pad, .9), L("Cloth_cushion", cu, .9), L("Cloth_tassels", tas, .7)]
    about = ("Lion throne, 1.77 m high, seat at .57, looks along +z. Mass: a stepped platform, a seat box with a rim, a tall back board with a pointed arch. Two gilded lions stand on the platform, one body mirrored in x: blended chest, barrel and rump, legs with haunch and hock, a mane of pointed locks, calm closed jaws; their backs carry the arm rests. Cut: sunk panels in the seat front and sides, sunk fields in both faces of the back. "
             "Added: gilded mouldings along the arch, leaves on its edge, rows of rosettes and studs, turned posts with kalash finials, a lotus sun as crest, a flower on the back. Red: a padded back with drawn-in buttons, and a loose cushion with seam, creases and corner tassels.")
    return about, tags("throne", ["lion throne", "royal chair", "maharaja throne", "king's chair", "golden throne"], "ground", {"Wood": {"material": "teak", "finish": ["polished"]}, "Wood_gilded": {"material": "lumber", "finish": ["gilded"]}, "Cloth": {"material": "cloth"}, "Cloth_cushion": {"material": "cloth"}, "Cloth_tassels": {"material": "cloth"}}, setting=["palace"], parts={"cushion": {"layers": ["Cloth_cushion", "Cloth_tassels"], "joint": "loose"}}), lay_

# ================================================================ howdah
SLV = dict(C="#b4b8bc", G="#6f747a", D="#9ea3a9", E="#cdd1d4")
def howdah():
    W_, WD = "#6b3d24", "#4a2918"; C, G, D, E = (SLV[q] for q in "CGDE"); c, g, d, e = (GLD[q] for q in "CGDE"); RD, RDD, RDL = "#a5302a", "#6f1c1a", "#bb463c"
    b = lambda n, x, y0, y1, z, col, rd=.03, **k: bx(n, -x, x, y0, y1, -z, z, col, rd, **k); HX, HZ = .46, .64; y1 = .335
    # ---- the frame it stands on: two arched trestles and runners that sit over the elephant's back
    wood = [grp("Trestle", [bx("beam", -.43, .43, .0, .285, -.055, .055, W_, .06), S("cylinder", "arch", [0, -.015, 0], [.62, 1, .47], WD, axis="z", mode="sub"), box("line", [0, .262, 0], [2, .008, 2], WD, mode="seam", blend=.004)], at=[0, 0, .47], mirror="z"),
            *[bx(f"runner{i}", x0, x1, ya, yb, -.60, .60, W_, .12, mirror="x") for i, (x0, x1, ya, yb) in enumerate(((.335, .445, 0, .070), (.345, .430, .200, .285)))], bx("mid", .355, .420, .05, .22, -.04, .04, W_, .05, mirror="x"), b("deck", .455, .275, .312, .635, W_, .05)]
    # ---- silver: tray, walls with beaten panels, columns, canopy
    def side_wall(x, n):       # high at the back, dipping towards the front
        return grp(n, [bx("wall", x-.020, x+.020, y1-.02, .735, -HZ+.03, HZ-.03, C, .10), cyl("dip", [x, 1.205, .215], .640, .3, C, axis="x", mode="sub"), bx("front_low", x-.1, x+.1, .575, 1, .215, 1, C, 0, mode="sub"),
                        *[grp(f"pan{i}", [bx("out", x+.010, x+.1, .385, .535, z-.115, z+.115, G, .06)], mode="sub") for i, z in enumerate((-.42, -.14, .14, .42))], *[grp(f"pin{i}", [bx("in", x-.1, x-.010, .385, .535, z-.115, z+.115, G, .06)], mode="sub") for i, z in enumerate((-.42, -.14, .14, .42))]])
    sil = [b("tray", HX+.035, .300, y1, HZ+.035, C, .15), b("tray_line", HX+.045, .312, .322, HZ+.045, G, 0, mode="seam", blend=.003), grp("Side_walls", [side_wall(HX-.01, "side")], mirror="x")]
    sil += [grp("Front_wall", [bx("w", -HX+.02, HX-.02, y1-.02, .575, HZ-.035, HZ+.005, C, .10), *[bx(f"p{i}", -w, w, .385, .535, z0, z1, G, .06, **k) for i, (w, z0, z1, k) in enumerate(((.115, HZ-.005, 1, dict(mode="sub")),))], box("p1", [.285, .460, HZ+.045], [.230, .150, .100], G, round=.06, mode="sub", mirror="x")]),
            grp("Back_wall", [bx("w", -HX+.02, HX-.02, y1-.02, .735, -HZ-.005, -HZ+.035, C, .10), cyl("crown", [0, .720, -HZ+.015], .200, .040, C, axis="z", round=.1), box("p0", [0, .500, -HZ-.045], [.230, .230, .100], G, round=.06, mode="sub"), box("p1", [.285, .500, -HZ-.045], [.230, .230, .100], G, round=.06, mode="sub", mirror="x")])]
    # rosettes beaten in the panels
    ros = lambda n, k=1.: [ball(n+"p", [0, 0, 0], R([.036*k, .062*k, .030]), E, repeat=rad(8, r4(.036*k), "z")), ball(n+"h", [0, 0, .006], R([.034*k]*3), e)]
    sil += [grp("Side_ros", [grp("t", [grp(f"r{i}", ros("a"), at=[-z, .460, 0]) for i, z in enumerate((-.42, -.14, .14, .42))], at=[HX-.004, 0, 0], rotate=[0, 90, 0])], mirror="x"), grp("Front_ros", [grp("m", ros("a"), at=[0, .460, HZ-.008]), grp("s", ros("b"), at=[.285, .460, HZ-.008], mirror=None)], at=[0, 0, 0]), grp("Front_ros2", [grp("s", ros("b"), at=[.285, .460, HZ-.008])], mirror="x"), grp("Back_ros", [grp("m", [*ros("a", 1.4)], at=[0, .500, -HZ+.006])]), grp("Back_ros2", [grp("s", ros("b", 1.4), at=[.285, .500, -HZ+.006])], mirror="x")]
    sil = [q for q in sil if q["name"] != "Front_ros"]+[grp("Front_ros", ros("a"), at=[0, .460, HZ-.008])]
    yc = 1.265; cx_, cz_ = HX-.015, HZ-.015
    prof = [(0, y1-.02), (.046, y1-.019), (.046, .400), (.032, .415), (.040, .435), (.048, .465), (.040, .500), (.026, .520), (.024, .560), (.030, .585), (.030, .600), (.022, .620), (.0205, 1.080), (.028, 1.095), (.028, 1.110), (.021, 1.125), (.030, 1.165), (.044, 1.195), (.046, yc), (0, yc+.001)]
    sil += [grp("Column", [turned("col", prof, C), box("flute", [0, .850, .026], [.008, .420, .012], G, mode="sub")], at=[cx_, 0, cz_], mirror="xz")]
    top = [b("plate", HX+.030, yc-.005, yc+.050, HZ+.030, C, .10), b("plate_line", 2, yc+.012, yc+.018, 2, G, 0, mode="seam", blend=.003)]
    dome = [S("sphere", "dome", [0, yc+.045, 0], [.860, .620, 1.200], C), b("clip", 1, yc+.045, 3, 1, C, 0, mode="intersect")]
    HD = Hide(dome[:1]); O = V(0, yc+.045, 0); rayd = lambda a, t: (lambda u: (O+u*3, -u))(V(cos(t)*sin(a), sin(t), cos(t)*cos(a)))
    sil += [grp("Canopy", top), grp("Dome", dome)]
    for i, a in enumerate((0, 24, 45, 63, 78, 90)):
        kk = {} if a == 0 else X; pts = dense([(a, t) for t in (2, 24, 46, 66, 82)], 2)
        ln = lay(f"rib{i}", HD, rayd, pts, spread([.020, .019, .015, .011], len(pts)), .002, E, .004); xs = "z" if a == 0 else "x" if a == 90 else "xz"; ln["points"] = [[max(0, p[0]) if a else 0, p[1], max(0, p[2]) if a != 90 else 0, p[3]] for p in ln["points"]]; ln["mirror"] = xs; sil.append(ln)
    # ---- gold: rails, mouldings, finials, rings for the girth ropes
    def rail(z): return .735 if z < -.19 else None
    q = [(-HZ+.02, .738), (-.30, .738)]+[(.215+.640*math.sin(math.radians(t)), 1.205-.640*math.cos(math.radians(t))+.004) for t in (-43, -32, -20, -10, 0)]+[(.42, .579), (HZ-.02, .579)]
    gold = [spl("side_rail", [(HX-.01, y, z, .026) for z, y in q], c, 0, mirror="x"), cyl("front_rail", [0, .579, HZ-.015], .026, 2*HX-.04, c, axis="x"), spl("back_rail", [(x, y, -HZ+.015, .026) for x, y in ((0, .925), (.075, .910), (.140, .865), (.185, .800), (.235, .748), (.330, .738), (HX-.02, .738))], c, 0, mirror="x")]
    gold += [grp("Sun", [ball("p", [0, 0, 0], [.036, .064, .070], c, repeat=rad(10, .046, "z")), ball("h", [0, 0, 0], [.048, .048, .080], e)], at=[0, .800, -HZ+.015])]
    gold += [grp("Tray_edge", [bx("f", -HX-.045, HX+.045, .286, .304, -HZ-.045, HZ+.045, d, .3), ball("bx_", [0, .295, HZ+.045], [.030, .030, .022], e, repeat=lin(21, 1, 1, .048, 0, 0), mirror="z"), ball("bz_", [HX+.045, .295, 0], [.022, .030, .030], e, repeat=lin(1, 1, 28, 0, 0, .048), mirror="x")])]
    gold += [grp("Col_gold", [cyl("r0", [0, .400, 0], .050, .018, e, round=.5), cyl("r1", [0, .592, 0], .034, .018, e, round=.5), cyl("r2", [0, 1.102, 0], .032, .018, e, round=.5), ball("leaf", [0, 1.180, 0], [.028, .066, .026], c, repeat=rad(8, .036)), ball("knob", [0, .465, 0], [.026, .056, .024], c, repeat=rad(8, .040))], at=[cx_, 0, cz_], mirror="xz")]
    fin = [turned("k", [(0, 0), (.052, .001), (.054, .012), (.030, .024), (.052, .046), (.062, .074), (.052, .102), (.024, .118), (.034, .130), (.022, .142), (.032, .160), (.022, .178), (.014, .215), (0, .250)], c), ball("leaf", [0, .010, 0], [.050, .030, .070], e, repeat=rad(10, .055))]
    gold += [grp("Finial", fin, at=[0, yc+.340, 0], size=1.0), grp("Corner_finial", [grp("f", fin[:1], size=.50)], at=[HX-.010, yc+.046, HZ-.010], mirror="xz")]
    gold += [grp("Eave", [bx("m", -HX-.042, HX+.042, yc+.024, yc+.042, -HZ-.042, HZ+.042, d, .4), bx("m2", -HX-.038, HX+.038, yc-.014, yc+.004, -HZ-.038, HZ+.038, c, .4)])]
    gold += [grp("Dome_foot", [S("cylinder", "o", [0, yc+.062, 0], [.900, .026, 1.240], c, round=.5)]), ball("stud", [0, .238, .528], [.040, .040, .022], c, repeat=lin(3, 1, 1, .200, 0, 0), mirror="z")]
    gold += [grp("Ring", [cyl("plate", [.440, .110, 0], .046, .026, d, axis="x", round=.4), grp("loop", [cyl("o", [.462, .070, 0], .048, .024, e, axis="x", round=.7), cyl("i", [.462, .070, 0], .025, .1, e, axis="x", mode="sub")])], at=[0, 0, .24], repeat=None)]
    gold[-1] = grp("Rings", [grp("a", gold[-1]["children"], at=[-.012, 0, .47])], mirror="xz")
    # ---- cloth: scalloped valance with tassels, cushions
    val = [grp("Val_f", [bx("band", -HX, HX, yc-.040, yc-.004, HZ-.012, HZ+.012, RD, .2), cyl("sc", [0, yc-.045, HZ], .048, .024, RD, axis="z", round=.3, repeat=lin(10, 1, 1, .092, 0, 0))], mirror="z"), grp("Val_s", [bx("band", HX-.012, HX+.012, yc-.040, yc-.004, -HZ, HZ, RD, .2), cyl("sc", [HX, yc-.045, 0], .0475, .024, RD, axis="x", round=.3, repeat=lin(1, 1, 14, 0, 0, .0914))], mirror="x")]
    gold += [ball("tas_f", [0, yc-.098, HZ], [.022, .036, .022], e, repeat=lin(10, 1, 1, .092, 0, 0), mirror="z"), ball("tas_s", [HX, yc-.098, 0], [.022, .036, .022], e, repeat=lin(1, 1, 14, 0, 0, .0914), mirror="x")]
    def cushion(n, at, sz, col=RD, **k): x, y, z = sz; return grp(n, [box("core", [0, 0, 0], sz, col, round=.8), ball("puff", [0, y*.12, 0], R([x*.92, y*1.12, z*.92]), col, blend=.03), box("seam", [0, -y*.05, 0], [2, .004, 2], RDD, mode="seam", blend=.005)], at=at, **k)
    cu = [cushion("Seat", [0, .395, .215], [.800, .135, .720]), cushion("Rear_seat", [0, .385, -.440], [.780, .115, .300]), grp("Backrest", [box("core", [0, 0, 0], [.760, .400, .110], RD, round=.75), ball("puff", [0, 0, .012], [.70, .38, .14], RD, blend=.03), *[box(f"tuft{i}", [x, 0, .06], [.010, .30, .032], RDD, mode="sub", blend=.022, mirror="x") for i, x in enumerate((.125,))]], at=[0, .620, -.205], rotate=[-10, 0, 0]), S("cylinder", "Bolster", [.325, .505, .20], [.120, .420, .120], RDL, axis="z", round=.35, mirror="x")]
    trim = [grp("Bolster_end", [cyl("disc", [.325, .505, .405], .040, .030, e, axis="z", round=.4), ball("heart", [.325, .505, .422], [.030, .030, .024], c)], mirror="x")]
    lay_ = [L("Wood", wood, .6), L("Silver", sil, .35, .9), L("Gold", gold, .3, .95), L("Cloth", val, .9), L("Cloth_cushion", cu, .9), L("Gold_cushion", trim, .35, .9)]
    about = ("Howdah, the saddle seat of a royal elephant, 1.86 m high, front to +z, standing on its own frame. Mass: two arched trestles on runners that fit over the elephant's back, a deck, a silver tray with walls that stand high at the back and dip towards the front, four turned columns, a flat plate and an oval ribbed dome. Cut: the arch of the trestles, sunk panels on every wall, flutes, plate lines. "
             "Added: beaten rosettes, gilded rails that follow the walls, bead rows, a sun on the back, kalash finials, rope rings on the frame, a scalloped red valance with gilded drops. Loose: seat cushions, a backrest between front and rear seat, two bolsters. Mirrored in x; columns, ribs and rings also in z.")
    return about, tags("howdah", ["elephant saddle", "elephant seat", "elephant carriage", "royal litter", "hathi howdah"], "ground", {"Wood": {"material": "teak"}, "Silver": {"material": "silver", "hollow": True}, "Gold": {"material": "gold", "hollow": True}, "Cloth": {"material": "cloth"}, "Cloth_cushion": {"material": "velvet"}, "Gold_cushion": {"material": "gold", "hollow": True}}, setting=["palace"], parts={"cushions": {"layers": ["Cloth_cushion", "Gold_cushion"], "joint": "loose"}}), lay_

# ================================================================ writing
IP = "indian/props/"
TYPES = {"statue_elephant": "statues", "nandi": "statues", "statue_ganesha": "religious", "statue_nataraja": "religious", "statue_buddha_indian": "religious", "statue_apsara": "statues", "throne_lion_indian": "furniture", "howdah": "vehicles"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/IP/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
