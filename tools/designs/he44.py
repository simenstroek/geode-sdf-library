"""HE44 Indian carved brackets and capitals: elephants, peacock, third lotus capital and scroll bracket.
Usage: python tools/designs/he44.py [type ...]   (writes the candidate number in NUM)

New here: elephant_head() and elephant() a carved Indian elephant in the round or sunk half into a wall (relief), facing +z, the shoulder 1 unit high;
rings_on() cut rings round a trunk, ear() a curved leaf-thin ear with veins, beads() a row of beads on a surface."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from he01 import spl, R, frame, curve, rot, euler
from beasts import Hide, lay, groove, front, side, over, look, unit
from sh29 import (RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, CARVED, tags, bx, turned, sq, octa, sin, cos, count)
from he41 import clean
X, XZ = dict(mirror="x"), dict(mirror="xz")
V = lambda *a: np.array(a, float)
PR = dict(C=RED, G=RED_J, D=RED_D, E=RED_L)
PB = dict(C=BUFF, G=BUFF_J, D=BUFF_D, E=BUFF_L)
PT = dict(C=TEAK, G="#442716", D=TEAK_D, E=TEAK_L)

# ================================================================ the carved elephant
DOWN = [(0, .02, .20, .165), (0, -.14, .30, .160), (0, -.34, .375, .132), (0, -.58, .395, .108), (0, -.80, .375, .088), (0, -.97, .325, .073), (0, -1.055, .235, .063), (0, -1.02, .145, .054), (0, -.935, .150, .046), (0, -.925, .205, .038)]
UP = [(0, .02, .20, .165), (0, -.14, .32, .155), (0, -.29, .46, .128), (0, -.34, .62, .108), (0, -.25, .77, .093), (0, -.07, .85, .081), (0, .12, .855, .072), (0, .28, .80, .064), (0, .38, .84, .056), (0, .37, .92, .050)]
def rings_on(pts, c, m=12, t0=.16, t1=.93, w=.011, half=125, n="ring"):
    """Rings cut round the outer side of a trunk that lies in the plane x = 0; closer together towards its tip."""
    q = curve(pts, 14); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; f = lambda t: V(*[np.interp(t*s[-1], s, q[:, i]) for i in range(4)]); out = []
    for i in range(m):
        t = t0+(t1-t0)*(i/(m-1))**.88; p = f(t); k = unit(f(t+.012)[:3]-f(t-.012)[:3]); nn = V(0, k[2], -k[1]); r = p[3]; ww = w*(1-.35*i/m)
        out.append(spl(f"{n}{i}", [(*(p[:3]+(nn*cos(a)+V(1, 0, 0)*sin(a))*(r+ww*(.15 if a < half else .9))), ww) for a in (0, half*.33, half*.67, half)], c, .003, mode="sub", **X))
    return out
def beads(n, F, v, pts, r, c, **k):
    P, N = F.hits([v(*p) for p in pts]); return [ball(f"{n}{i}", R(p+q*r*.25), 2*r, c, **({} if abs(p[0]) < .004 else X), **k) for i, (p, q) in enumerate(zip(P, N))]
def ear(P, a=30, tilt=0, veins=True, mirror=True):
    """Broad ear on the +x side: a sheet cut from a hollow ball, clipped to its outline, upper edge rolled forward, hem waved, veins cut. a: how far it is swept back (0: spread)."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; Ro, t = .90, .058; ce = V(.12, -.05, -Ro+.05); z = lambda x, y, r=Ro: ce[2]+math.sqrt(r*r-(x-ce[0])**2-(y-ce[1])**2)
    d = lambda n, x, y, r, b=.09, **k: cyl(n, [x, y, 0], r, 1, C, axis="z", blend=b, **k)
    out = grp("outline", [d("top", .17, .11, .20, 0), d("mid", .235, -.06, .19), d("low", .20, -.24, .125), d("lobe", .165, -.37, .055), d("root", .02, -.02, .15),
                          d("wave0", .475, -.165, .07, .03, mode="sub"), d("wave1", .385, -.335, .07, .03, mode="sub")], mode="intersect")
    k = [ball("sheet", R(ce), 2*Ro, C), ball("hollow", R(ce), 2*(Ro-t), D, mode="sub"), out,
         spl("fold", [(x, y, z(x, y)+.004, r) for x, y, r in ((.02, .17, .026), (.10, .265, .034), (.20, .285, .038), (.305, .235, .037), (.375, .13, .030), (.41, .02, .016))], C, .012)]
    if veins:
        for i, q in enumerate((((.09, .06), (.18, .13), (.27, .17)), ((.10, .0), (.23, .02), (.36, .015)), ((.10, -.05), (.23, -.10), (.355, -.14)), ((.09, -.10), (.19, -.20), (.275, -.29)), ((.06, -.14), (.13, -.26), (.17, -.37)))):
            k.append(spl(f"vein{i}", [(x, y, z(x, y)+w*.25, w) for (x, y), w in zip(q, (.017, .015, .009))], G, .004, mode="sub"))
    return grp("Ear", k, at=[.215, .10, -.03], rotate=[tilt, a, 0], blend=.012, **(X if mirror else {}))
def elephant_head(P, trunk=DOWN, ear_a=30, veins=True, dress=True, tusk=1.0, rings=12):
    """Carved head about 1.5 high with the trunk hanging, skull at the origin, domes to y .44, looking along +z."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.01, **k: spl(n, pts, c, b, **k)
    mass = [ball("skull", [0, .03, -.04], [.50, .62, .56], C), ball("dome", [.115, .27, -.03], [.27, .33, .36], C, blend=.05, **X), ball("forehead", [0, .09, .13], [.36, .42, .26], C, blend=.06), ball("brow", [.165, .045, .13], [.16, .13, .20], C, blend=.05, **X),
            ball("cheek", [.150, -.17, .08], [.21, .32, .34], C, blend=.05, **X), ball("jaw", [0, -.29, .12], [.22, .24, .28], C, blend=.05), s_("trunk", trunk, C, .05), ball("sheath", [.120, -.215, .235], [.13, .19, .17], C, blend=.035, **X)]
    F = Hide(mass); out = [ear(P, ear_a, veins=veins)]
    # eye: a socket, the ball, two lids, folds
    v = look([.2, .0, .15], 62, 0); (p,), (nn,) = F.hits([v(0, 0)]); fr = frame(nn, (0, 1, 0))
    eye = [ball("socket", [0, 0, .022], [.150, .095, .06], G, mode="sub", blend=.02)]
    out = eye+out
    out += [grp("Eye", [ball("eyeball", [0, 0, -.006], [.088, .062, .062], E), cyl("iris", [.0, .0, .03], .014, .02, G, axis="z", mode="sub"),
                        s_("lid_up", [(-.066, -.010, -.004, .010), (-.034, .032, .016, .0155), (.012, .038, .020, .0165), (.060, .002, .0, .011)], C, .004), s_("lid_low", [(-.066, -.012, -.004, .010), (-.025, -.034, .012, .0125), (.022, -.030, .012, .0125), (.060, .0, .0, .010)], C, .004)], at=R(p), rotate=fr, **X)]
    for i, q in enumerate((((-.09, .030), (-.03, .075), (.05, .068), (.10, .015)), ((-.085, -.035), (-.03, -.070), (.04, -.066), (.085, -.030)), ((-.070, -.070), (-.02, -.103), (.045, -.098)))): out.append(groove(f"fold{i}", F, v, q, .009, G, .010, **X))
    out += rings_on(trunk, G, rings)
    out.append(groove("mouth", F, look([.1, -.3, .1], 75, 0), [(-.13, -.055), (-.03, -.045), (.06, -.005), (.12, .055)], .013, G, .018, **X))
    q = tusk; out += [s_("tusk", [(.125, -.24, .25, .046), (.150, -.24-.10*q, .25+.10*q, .044), (.170, -.24-.17*q, .25+.23*q, .035), (.165, -.24-.175*q, .25+.36*q, .024), (.150, -.24-.13*q, .25+.46*q, .012)], E, 0, **X),
                      s_("tusk_ring", [(.150+.052*cos(a), -.24-.095*q+.040*sin(a), .25+.09*q+.036*sin(a), .014) for a in range(0, 421, 60)], D, 0, **X)]
    if dress:       # cloth cap with a point on the forehead, cord hem, beads, blossom, drop and bells
        g = .034; inf = lambda b: {**b, "size": R(V(*b["size"])+g)}; tr = {**mass[6], "points": [[*q[:3], round(q[3]+g/2, 4)] for q in mass[6]["points"][:3]]}
        capm = [inf(b) for b in mass[:4]]+[tr]
        rg = grp("cut", [box("above", [0, .67, .0], [2, 1, .72], E, blend=0), box("point", [0, .17, .4], [.30, .30, .8], E, rotate=[0, 0, 45])], mode="intersect")
        out.append(grp("Cap", [*capm, rg], blend=0))
        H = Hide(capm); vf = look([0, .1, 0], 0, 0)
        hem = [(0, -.142), (.075, -.067), (.142, .0)]; back_ = look([0, .17, 0], 0, 0)
        out.append(lay("hem_point", H, vf, [(-.0, -.142), (.05, -.092), (.10, -.042), (.142, .0)], .015, .004, D, **X))
        rnd = lambda a, y: (V(sin(a)*3, y, cos(a)*3-.03), V(-sin(a), 0, -cos(a)))
        out.append(lay("hem_side", H, rnd, [(a, .170) for a in (42, 62, 84, 106)], .015, .004, D, **X))
        out += beads("bead", H, vf, [(0, -.085), (.040, -.045), (.080, -.005), (.120, .035)], .019, E)+beads("bead_side", H, rnd, [(a, .215) for a in (48, 62, 76, 90)], .019, E)
        (a, b), (na, nb) = H.hits([vf(0, .075), vf(.0, .19)])
        out += [grp("Blossom", [ball("petal", [0, 0, 0], [.040, .064, .030], C, repeat=rad(8, .046, "z")), ball("heart", [0, 0, .008], .044, D)], at=R(a), rotate=frame(na, (0, 1, 0))), ball("drop_top", R(b), [.040, .075, .035], D, rotate=frame(nb, (0, 1, 0)))]
        (d, ), (nd, ) = H.hits([look([.12, .27, 0], 40, 25)(0, 0)]); pts = [(.080*(1-.75*i/9)*cos(20+430*i/9), .080*(1-.75*i/9)*sin(20+430*i/9), .012, .012) for i in range(10)]
        out.append(grp("Curl", [ball("disc", [0, 0, 0], [.18, .18, .040], C), spl("line", pts, G, .002, mode="sub")], at=R(d), rotate=frame(nd, (0, 1, 0)), **X))
        if trunk is DOWN: (e, ), (ne, ) = F.hits([front(0, -.105)]); out += [ball("bell_loop", R(e+ne*.012+V(0, .018, 0)), [.036, .05, .036], D), ball("bell", R(e+ne*.020+V(0, -.035, 0)), [.066, .070, .060], E)]
    return mass+out
def elephant(P, trunk=DOWN, head_at=(0, .93, .52), head_rot=(0, 0, 0), hs=.60, stride=.10, wide=1.0, dress=True, cloth=True, collar=True, ear_a=30, veins=True, far=None, rings=11, tusk=1.0):
    """A standing or walking elephant, sole on y 0, the shoulder 1 high, facing +z. stride: how far the legs swing. far: x of the far pair of legs when the body is sunk half into a wall (a relief seen from +x)."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.05, **k: spl(n, pts, c, b, **k); w = wide
    body = [ball("barrel", [0, .660, -.10], [.58*w, .60, .96], C), ball("rump", [0, .665, -.38], [.50*w, .60, .50], C, blend=.08), ball("shoulders", [0, .690, .20], [.52*w, .62, .48], C, blend=.08), s_("back", [(0, .86, -.46, .08), (0, .935, -.20, .08), (0, .93, .08, .09), (0, .95, .30, .13)], C, .08), s_("neck", [(0, .76, .15, .21), (0, .86, .42, .175)], C, .06)]
    legs, nails, bands = [], [], []
    for sg in (1, -1):
        d = stride*sg; x = .155*w*sg if sg > 0 or far is None else far
        for nm, top, zk, zf, r in (("fore", (.62, .24), .27+d*.55, .27+d, .112), ("hind", (.60, -.38), -.36-d*.2, -.45-d, .118)):
            bend = .035 if nm == "fore" else .05; t = f"{nm}{'l' if sg > 0 else 'r'}"
            body.append(s_(t, [(x*.92, top[0], top[1], r*1.42), (x*1.02, .40, (top[1]+zk)/2+bend*.3, r*1.12), (x*1.04, .235, zk+(bend if nm == "fore" else -bend*.5), r*.90), (x*1.05, .10, zf-.005, r*.90)], C, .04))
            legs.append(cyl(t+"_foot", R([x*1.05, .050, zf+.012]), r*1.10, .110, C, round=.5, blend=.045)); bands.append(cyl(t+"_anklet", R([x*1.045, .185, zf+(zk-zf)*.55]), r*1.03, .034, D, round=.5))
            nails += [ball(f"{t}_nail{i}", R([x*1.05+r*1.10*sin(a), .042, zf+.012+r*1.06*cos(a)]), R([.066, .062, .050]), E, rotate=[0, a, 0]) for i, a in enumerate((-8*sg, 42*sg, 92*sg) if far is None else (-10, 40, 90))]
    F = Hide(body); out = body+legs+nails+bands; sd = side(1); g2 = dict(X) if far is None else {}
    out += [groove("flank", F, sd, [(-.17, .47), (-.24, .58), (-.25, .72)], .012, G, .012, **g2), groove("elbow", F, sd, [(.12, .45), (.09, .57), (.13, .70)], .012, G, .012, **g2)]
    out.append(s_("tail", [(0, .80, -.60, .040), (0, .66, -.675, .030), (.02, .44, -.665, .024), (.03, .32, -.645, .030), (.03, .22, -.655, .014)], C, .015))
    if cloth:
        g = .048; inf = lambda b: {**b, "size": R(V(*b["size"])+g)}; base = [inf(b) for b in body[:3]]+[{**body[3], "points": [[*q[:3], round(q[3]+g/2, 4)] for q in body[3]["points"]]}]
        z0, z1, y0 = -.40, .10, .52; zm = (z0+z1)/2; H = Hide(base); rr = lambda z, a: (V(3*sin(a), .62+3*cos(a), z), V(-sin(a), -cos(a), 0)); lo = 109
        out.append(grp("Cloth", base+[bx("cut", -1, 1, y0, 2, z0, z1, E, 0, mode="intersect")], blend=0))
        out += [lay("hem_low", H, sd, [(z0, y0+.01), (zm, y0+.01), (z1, y0+.01)], .018, .006, D, **g2)]+[lay(f"hem_{i}", H, rr, [(z, a) for a in (0, 30, 60, 85, lo)], .018, .006, D, **X) for i, z in enumerate((z0+.01, z1-.01))]
        out.append(lay("hem_in", H, rr, [(z0+.075, 40), (z0+.075, 70), (z0+.085, 94), (zm, 97), (z1-.085, 94), (z1-.075, 70), (z1-.075, 40)], .012, .003, D, **g2))
        (p,), (nn,) = H.hits([sd(zm, .735)]); out.append(grp("Medallion", [ball("petal", [0, 0, .006], [.056, .088, .036], C, repeat=rad(8, .062, "z")), ball("heart", [0, 0, .014], .062, D)], at=R(p), rotate=frame(nn, (0, 1, 0)), **g2))
        P2, N2 = H.hits([sd(z0+(z1-z0)*t, y0) for t in (.04, .27, .5, .73, .96)]); out += [ball(f"tassel{i}", R(p-n_*.004-V(0, .030, 0)), [.040, .070, .040], E, **g2) for i, (p, n_) in enumerate(zip(P2, N2))]
    if collar:
        vf = lambda a, y: (V(3*sin(a), y, .15+3*cos(a)), V(-sin(a), 0, -cos(a))); q = [(0, .50), (28, .54), (52, .63), (74, .76)]
        out.append(lay("collar", F, vf, q, .020, .006, D, **X)); P3, N3 = F.hits([vf(a, y-.045) for a, y in q[:3]]); out += [ball(f"bell{i}", R(p+n_*.012), [.066, .074, .060], E, **(X if i else {})) for i, (p, n_) in enumerate(zip(P3, N3))]
    head = grp("Head", elephant_head(P, trunk, ear_a, veins, dress, tusk, rings), at=R(head_at), rotate=list(head_rot), size=hs, blend=.03)
    return out+[head]

def test_head():
    return "test", tags("carving", ["a"], "surface", {"Stone": CARVED("sandstone")}), [L("Stone", elephant_head(PR), .8)]
def test_body():
    return "test", tags("carving", ["a"], "surface", {"Stone": CARVED("sandstone")}), [L("Stone", elephant(PB, UP), .8)]

# ================================================================ pieces with elephants
def capital_elephants():
    P = PR; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; f = .47
    head = grp("Head", elephant_head(P, DOWN, ear_a=-14), at=[0, .575, .262], size=f)
    heads = grp("Heads", [grp("corner", [head], rotate=[0, 45, 0])], mirror="xz")
    sh = [octa("shaft", 0, .27, .205, C), octa("shaft_line", .225, .245, .195, G, mode="seam"), turned("core", [(0, .25), (.20, .251), (.235, .275), (.245, .30), (.235, .325), (.215, .34), (.215, .37), (.24, .385), (.25, .41), (.24, .435), (.22, .45), (.235, .52), (.30, .62), (.33, .80), (0, .801)], C)]
    sh += [ball("bead", [0, .355, 0], [.050, .030, .050], E, repeat=rad(20, .218)), ball("leaf", [0, .485, 0], [.070, .11, .05], E, repeat=rad(16, .232))]
    sh += [grp("turned_heads", [heads], rotate=[0, 45, 0]), sq("abacus_low", .785, .815, .330, D, .05), sq("abacus_step", .810, .840, .362, E, .05), sq("abacus", .835, .905, .400, C, .03), sq("abacus_top", .903, .925, .380, D, 0)]
    about = ("Mass: a stub of octagonal shaft, a turned bell with two rolls, a bead row and a ring of leaves, a thin stepped square abacus. Added: four elephant heads, one on each side, carved once and folded by two mirrors: twin domed brows, lidded eyes with folds, broad ears with cut veins that meet over the corners, ringed trunks that hang down and curl in, tusks with a ring; a cloth cap with a point, bead hem, blossom, curls and a bell. Column axis at the origin, stands on the kit's columns.")
    return about, tags("capital", ["elephant capital", "column top", "pillar head", "temple capital", "carved capital"], "surface", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"], depicts="elephant"), [L("Stone", sh, .8)]

def bracket_elephant():
    P = PR; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; f = .415; y0 = .385
    el = grp("Elephant", elephant(P, UP, head_at=(0, .93, .52), stride=.07, ear_a=20), at=[0, y0-.004, .385], size=f)
    b = lambda n, h, y0_, y1, z0, z1, c, rd=.03, **k: bx(n, -h, h, y0_, y1, z0, z1, c, rd, **k)
    top = .905
    sh = [b("plate", .135, 0, 1.03, 0, .075, C), b("plate_field", .095, .42, .84, .06, .5, G, 0, mode="sub")]
    sh = [grp("Plate", [b("plate", .135, 0, 1.03, 0, .085, C), b("field", .100, .42, .86, .068, .2, D, 0, mode="sub")]),
          b("beam0", .095, top-.02, top+.02, .04, .80, D), b("beam1", .110, top+.015, top+.050, .04, .845, E), b("beam", .126, top+.045, top+.135, 0, .895, C), b("beam_top", .116, top+.133, top+.155, 0, .88, D, 0),
          b("shelf", .150, .315, .385, .04, .655, C), b("shelf_low", .130, .280, .318, .04, .615, E, .1)]
    # stepped corbel below: three rolls with a volute on each side
    steps = [grp("Corbel", [b("s0", .115, .10, .29, .04, .50, C, .1), cyl("roll0", [0, .215, .49], .072, .23, C, axis="x", round=.08), b("cut", .3, -.2, .19, .33, .8, G, 0, mode="sub"), b("s1", .110, .06, .24, .04, .34, C, .1), cyl("roll1", [0, .135, .315], .072, .22, C, axis="x", round=.08), b("cut2", .3, -.3, .095, .19, .8, G, 0, mode="sub"), b("s2", .100, .0, .16, .04, .17, C, .1), cyl("roll2", [0, .052, .165], .056, .20, C, axis="x", round=.08)])]
    def vol(n, z, y, r, x, a0, hand):
        pts = [(x+.004, y+r*(.90-.68*i/9)*sin(a0+hand*430*i/9), z+r*(.90-.68*i/9)*cos(a0+hand*430*i/9), r*.13) for i in range(10)]; return spl(n, pts, G, .003, mode="sub", **X)
    steps += [vol("vol0", .49, .215, .070, .115, 90, -1), vol("vol1", .315, .135, .070, .110, 90, -1), vol("vol2", .165, .052, .054, .100, 90, -1)]
    lf = [((.40, .262), (.33, .245), (.25, .245), .030), ((.23, .20), (.18, .205), (.12, .235), .028), ((.215, .15), (.15, .145), (.105, .175), .024)]
    steps += [spl(f"leaf{i}", [(.110, y, z, r*k) for (z, y), k in zip((a, b_, c_), (.35, 1, .6))], E, .004, **X) for i, (a, b_, c_, r) in enumerate(lf)]
    sh += steps+[el]
    sh += [grp("beam_dots", [ball("dot", [.126, top+.090, 0], [.030, .052, .052], E, repeat=lin(1, 1, 8, 0, 0, .100))], at=[0, 0, .45], mirror="x"), grp("front_dots", [ball("dot", [0, top+.090, .895], [.052, .052, .030], E, repeat=lin(3, 1, 1, .08, 0, 0))])]
    sh.append(grp("lintel_pad", [ball("lotus", [0, top-.025, .74], [.13, .05, .13], E)]))
    about = ("Red sandstone bracket, back on z 0, reaching out along +z. Mass: a wall plate with a sunk field, a moulded beam on top, a shelf on three stepped rolls cut with volutes and leaves. On the shelf a carved elephant in the round: barrel, shoulders and rump blended, pillar legs with toenails and anklets, saddle cloth with a hem, medallion and tassels, collar of bells, cloth cap; its raised trunk curls up to carry the beam on a lotus pad.")
    return about, tags("bracket", ["elephant bracket", "corbel", "stone bracket", "temple bracket", "balcony support"], "wall", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"], depicts="elephant"), [L("Stone", sh, .8)]

def frieze_elephants():
    P = PB; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; f = .40; W = 1.5; zf = .205
    m = lambda n, y0, y1, d, c, rd=0., **k: bx(n, -W, W, y0, y1, -d, d, c, rd, **k)
    roll = lambda n, y, d, r, c: cyl(n, [0, y, d], r, 2*W, c, axis="x", mirror="z")
    y0 = .275; k = [m("base", 0, .115, .40, C), m("base2", .11, .150, .375, E), m("torus_core", .145, .235, .33, C), roll("torus", .19, .325, .045, C), m("fillet", .230, .275, .315, D), m("die", .27, .80, zf, C), m("top0", .775, .815, .285, D), m("top1", .81, .85, .325, E), m("corona", .845, .930, .385, C), m("cap", .928, .955, .365, D)]
    pet = grp("petals", [ball("p", [0, .805, .305], [.115, .10, .070], E, repeat=lin(24, 1, 1, .125, 0, 0)), ball("dot", [0, .888, .385], [.046, .046, .026], E, repeat=lin(24, 1, 1, .125, 0, 0)), ball("bead", [0, .252, .318], [.050, .034, .030], E, repeat=lin(48, 1, 1, .0625, 0, 0))], mirror="z")
    def one(n, x, trunk, **q): return grp(n, [grp("t", elephant(P, trunk, wide=.92, far=.02, ear_a=40, rings=9, collar=False, **q), at=[.028, 0, 0], rotate=[0, -90, 0], size=f)], at=[x, y0-.003, zf-.015], repeat=lin(2, 1, 1, 1.5, 0, 0))
    a = one("Walking", -.375+.02, DOWN, stride=.12, head_at=(.02, .90, .52)); b = one("Greeting", .375+.02, UP, stride=-.10, head_at=(.02, .92, .50))
    # a lotus on its stalk between the animals
    lot = grp("Lotus", [spl("stalk", [(0, .27, zf, .020), (.012, .40, zf+.004, .017), (-.004, .56, zf+.006, .015)], D, 0), ball("bud", [0, .62, zf+.006], [.058, .125, .062], E), *[grp(f"pt{s}", [ball("petal", [0, .05, 0], [.050, .115, .060], C)], at=[0, .565, zf+.008], rotate=[0, 0, a_]) for s, a_ in enumerate((38, -38))]], repeat=lin(3, 1, 1, .75, 0, 0))
    k += [pet, grp("Reliefs", [a, b, lot], mirror="z")]
    k.append(m("ends", -.1, 2, 2, C, mode="intersect"))
    about = ("Plinth course 3 m long, .955 high; repeats: flat square ends, pitch 3.0 m along x, every moulding, petal and bead runs on (petals at .125, elephants at .75). Mass: moulded base with a torus, a plain die, a petal course and a corona. Carved on both long faces in high relief: elephants in file, one walking with its trunk down, the next raising its trunk, a lotus bud on a stalk between them; saddle cloths, caps, toenails and ears with veins. No end faces are carved: the pieces stand in a row.")
    return about, tags("plinth", ["elephant frieze", "temple base", "carved plinth", "stone relief", "podium"], "ground", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"], depicts="elephant"), [L("Stone", k, .8)]

# ================================================================ lotus capital
def capital_lotus_marble():
    C, D, E = MAR, MAR_D, MAR_L
    def petal(n, a, path, w, wt, r, m=3, back=.020, rim=True):
        """One petal at angle a: m strands down the same bent path, spread by w*wt and blended into one smooth curling leaf."""
        k = []; last = len(path)-1; thin = [1]*(last-4)+[.95, .86, .76, .66, .56]
        for j in sorted(range(1-m, m), key=abs):           # from the middle outwards, both sides written out: a mirror would leave a crease
            u = j/(m-1); k.append(spl(f"s{j}", [(w*q*u, y, z-back*u*u*(1 if i < last-3 else .5), r*thin[i]*(1-.12*u*u)) for i, ((z, y), q) in enumerate(zip(path, wt))], C, r*.9))
        if rim: k.append(spl("rib", [(0, y+.35*r*(i > 3), z+r*(1.20 if i < 4 else .85), .014*(1 if 0 < i < 4 else .7)) for i, (z, y) in enumerate(path[:5])], E, .004))
        return grp(n, [grp("t", k)], rotate=[0, a, 0])
    big = [(.235, .345), (.312, .372), (.376, .440), (.388, .535), (.380, .632), (.428, .706), (.496, .716), (.536, .674), (.518, .634), (.486, .638)]
    bw = [.45, .80, 1.02, 1.0, .90, .88, .76, .54, .31, .12]
    mid = [(.23, .35), (.285, .39), (.328, .48), (.338, .59), (.360, .685), (.420, .738), (.478, .730), (.500, .690), (.480, .662)]; mw = [.5, .8, 1, 1, .95, .82, .60, .36, .15]
    low = [(.215, .262), (.258, .278), (.292, .315), (.318, .355), (.356, .378), (.386, .362), (.380, .336)]; lw = [.8, 1, 1, .92, .70, .40, .15]
    pet = [petal(f"mid{i}", a, mid, .104, mw, .026, 4, .010) for i, a in enumerate((22.5, 67.5))]+[petal(f"big{i}", a, big, .104, bw, .027, 4, .034) for i, a in enumerate((0, 45, 90))]+[petal(f"low{i}", a, low, .046, lw, .018, 3, .008, rim=False) for i, a in enumerate((0, 22.5, 45, 67.5, 90))]
    sh = [turned("shaft", [(0, 0), (.205, .001), (.20, .205), (0, .206)], C), turned("astragal", [(0, .19), (.21, .191), (.240, .200), (.256, .216), (.261, .232), (.256, .248), (.240, .264), (.215, .273), (0, .274)], E),
          turned("bell", [(0, .26), (.205, .261), (.235, .32), (.275, .42), (.300, .55), (.320, .67), (.330, .765), (0, .766)], D), grp("Petals", pet, mirror="xz"),
          sq("abacus_low", .745, .780, .345, E, .05), sq("abacus", .775, .840, .395, C, .04), sq("abacus_top", .838, .856, .375, E, 0)]
    about = ("Mass: a round neck of shaft, a torus, a flaring bell and a thin square abacus .79 wide. Carved: three rings of lotus petals. Eight broad smooth petals swell out, bend outward past the abacus and roll over at the tip in a full curl; eight more stand between them, a little higher; sixteen short ones turn out over the torus. Each petal is a sheet of strands along one bent path, blended into one surface with a raised rib. Built as one quarter, mirrored twice.")
    return about, tags("capital", ["lotus capital", "marble capital", "column top", "pillar head", "lotus column head"], "surface", {"Marble": CARVED("marble")}, setting=["palace", "temple"]), [L("Marble", sh, .4)]

# ================================================================ wood: scroll bracket and peacock
def zs(n, z, y, r, a0, hand, turns, w, c, r1=.30, x=0., lead=(), m=9, **k):
    """Flat scroll in the zy plane, from its rim (after the points `lead`) inwards."""
    N = max(6, int(turns*m)); pts = [(x, py, pz, pw) for pz, py, pw in lead]+[(x, y+r*(1-(1-r1)*i/N)*sin(a0+hand*360*turns*i/N), z+r*(1-(1-r1)*i/N)*cos(a0+hand*360*turns*i/N), w*(1-.25*i/N)) for i in range(N+1)]
    return spl(n, pts, c, k.pop("blend", .004), **k)
def leafz(n, z, y, ln, wd, a, c, g, th=.052):
    """Leaf lying in the zy plane: a lens with a cut midrib, root at (z, y), pointing along angle a (0: +z, 90: up)."""
    return grp(n, [ball("l", [0, ln/2, 0], R([th, ln, wd]), c), box("vein", [th*.52, ln*.48, 0], R([.020, ln*.78, .010]), g, mode="sub", mirror="x")], at=R([0, y, z]), rotate=[90-a, 0, 0])
def dropz(n, z, y, s, c, cl, cd):
    """Turned hanging bud, its top at y."""
    t = [(0, -.265), (.012, -.262), (.020, -.245), (.013, -.225), (.022, -.212), (.050, -.185), (.062, -.150), (.056, -.118), (.034, -.095), (.030, -.085), (.052, -.076), (.052, -.056), (.034, -.046), (.034, -.030), (.058, -.022), (.058, 0), (0, .001)]
    return grp(n, [turned("b", [(r*s, yy*s) for r, yy in t], cl), ball("flute", [0, -.150*s, 0], R([.020*s, .075*s, .020*s]), cd, repeat=rad(10, round(.060*s, 4)))], at=R([0, y, z]))
def bracket_wood_carved():
    C, G, D, E = PT["C"], PT["G"], PT["D"], PT["E"]; top = .97; z0 = .11
    c0, c1 = V(.105, .27), V(.81, .975); mid = (c0+c1)/2; ch = np.linalg.norm(c1-c0); Rr = 4.0; Cc = mid+V(1, -1)*.045+V(1, -1)/math.sqrt(2)*math.sqrt(Rr*Rr-ch*ch/4); half = math.degrees(math.asin(ch/2/Rr)); nf = 7
    ang = [135+half*(1-(2*i+1)/nf) for i in range(nf)]; foil = [Cc+Rr*V(cos(a), sin(a)) for a in ang]; rf = Rr*math.radians(half/nf)*1.12
    dz = lambda n, p, r, h, c, **k: cyl(n, R([0, p[1], p[0]]), r4(r), h, c, axis="x", **k)
    def band(n, ro, ri, h, c): return grp(n, [*[dz(f"o{i}", p, ro, h, c) for i, p in enumerate(foil)], *[dz(f"i{i}", p, ri, 1, c, mode="sub") for i, p in enumerate(foil)], dz("under", Cc, Rr+.050, 1, c, mode="sub"), bx("clip", -1, 1, .2, top+.01, .06, .86, c, mode="intersect")])
    rib = [band("rib", rf+.046, rf, .100, C), band("rib_edge", rf+.020, rf+.0005, .128, E)]
    at = lambda u, v: (z0+u, top-v)
    st, lv = [], []
    def pair(tag, u, v, r, a0, hand, turns, w, lead):            # a scroll and its mirror image across the diagonal
        z, y = at(u, v); st.append(zs(tag+"a", z, y, r, a0, hand, turns, w, E, lead=[(*at(p, q), w*.95) for p, q in lead]))
        if u != v: z, y = at(v, u); st.append(zs(tag+"b", z, y, r, -90-a0, -hand, turns, w, E, lead=[(*at(q, p), w*.95) for p, q in lead]))
    w = .0165
    pair("big", .150, .150, .128, 225, -1, 1.55, .019, [(.02, .02)])
    pair("side", .375, .098, .088, 180, -1, 1.45, w, [(.300, .225), (.283, .16)])
    pair("tip", .545, .058, .050, 180, -1, 1.25, .015, [(.49, .135), (.482, .10)])
    st += [spl("stem", [(0, y, z, .018) for z, y in (at(-.01, .56), at(.06, .52), at(.165, .425), at(.232, .335), at(.285, .285), at(.335, .232), at(.425, .165), at(.52, .060+.05), at(.60, .02))], E, .004)]
    for i, (u, v, l, wd, a) in enumerate(((.030, .110, .075, .040, -75), (.262, .035, .085, .042, -15), (.470, .030, .060, .034, -40), (.205, .285, .075, .044, 45+90), (.285, .205, .0001, .04, 0))):
        if l < .01: continue
        z, y = at(u, v); lv.append(leafz(f"leaf{i}a", z, y, l, wd, a, E, G))
        z, y = at(v, u); lv.append(leafz(f"leaf{i}b", z, y, l, wd, -90-a, E, G))
    def flower(n, u, v, r):
        z, y = at(u, v); return grp(n, [cyl("disc", [0, 0, 0], r*.62, .050, C, axis="x", round=.2), ball("petal", [0, 0, 0], R([.058, r*.62, r*.62]), E, repeat=rad(6, r4(r*.62), "x")), ball("heart", [0, 0, 0], R([.080, r*.55, r*.55]), D)], at=R([0, y, z]))
    fl = [flower("fl_big", .150, .150, .066)]+[flower(f"fl{i}", u, v, .040) for i, (u, v) in enumerate(((.375, .098), (.098, .375)))]+[ball(f"bud{i}", R([0, *at(u, v)[::-1]]), [.060, .036, .036], E) for i, (u, v) in enumerate(((.545, .058), (.058, .545)))]
    # free circles between the stems get a berry that touches its neighbours
    Pq = np.vstack([curve([(p[2], p[1], 0, p[3]) for p in s["points"]], 8) for s in st]); Y, Z = np.mgrid[.30:top:.006, z0:.80:.006]; q = np.stack([Z.ravel(), Y.ravel()], 1)
    d = np.min(np.hypot(q[:, None, 0]-Pq[None, :, 0], q[:, None, 1]-Pq[None, :, 1])-Pq[None, :, 3], 1)
    occ = [(*at(.15, .15), .085)]+[(*at(u, v), .05) for u, v in ((.375, .098), (.098, .375))]+[(*foil[i], rf+.046) for i in range(nf)]
    for a_, b_, c_ in occ: d = np.minimum(d, np.hypot(q[:, 0]-a_, q[:, 1]-b_)-c_)
    d = np.minimum(d, np.minimum(q[:, 0]-z0, top-q[:, 1])); d[np.hypot(q[:, 0]-Cc[0], q[:, 1]-Cc[1]) < Rr+.03] = -1; be = []
    for i in range(16):
        j = int(d.argmax()); r = min(d[j], .021)
        if r < .011: break
        be.append(ball(f"berry{i}", R([0, q[j, 1], q[j, 0]]), R([.050, 2*r+.012, 2*r+.012]), E)); d = np.minimum(d, np.hypot(q[:, 0]-q[j, 0], q[:, 1]-q[j, 1])-r-.012)
    fill = grp("Scrollwork", st+lv+fl+be+[*[dz(f"f{i}", p, rf+.012, 1, D, mode="sub") for i, p in enumerate(foil)], dz("u", Cc, Rr+.07, 1, D, mode="sub"), bx("ends", -1, 1, .2, 1.0, .08, .84, D, mode="intersect")])
    h = .072
    fr = [grp("Plate", [bx("plate", -h, h, 0, 1.05, 0, .125, C, .03), bx("line", h-.012, h+.1, .12, .93, .040, .085, G, 0, mode="sub", mirror="x")]), grp("Beam", [bx("beam", -h, h, top, 1.075, 0, .96, C, .03), bx("line", h-.012, h+.1, 1.002, 1.045, .06, .90, G, 0, mode="sub", mirror="x")]),
          bx("beam_top", -.090, .090, 1.07, 1.105, 0, .985, E, .1), bx("bead", -.066, .066, top-.020, top+.004, .12, .93, E, .1), bx("bead_v", -.066, .066, .27, top, .12, .142, E, .1),
          grp("plate_pearls", [ball("p", [h-.010, .525, .0625], [.026, .040, .030], E, repeat=lin(1, 14, 1, 0, .056, 0))], mirror="x"), grp("beam_pearls", [ball("p", [h-.010, 1.0235, .48], [.026, .030, .040], E, repeat=lin(1, 1, 15, 0, 0, .056))], mirror="x"),
          bx("block", -.085, .085, .880, .975, .790, .945, C, .06), bx("block2", -.075, .075, .850, .885, .800, .935, E, .15), bx("foot_block", -.085, .085, .205, .300, .05, .235, C, .06), bx("foot_block2", -.075, .075, .180, .210, .05, .225, E, .15)]
    sh = fr+rib+[fill, dropz("drop_end", .868, .855, 1.05, C, E, D), dropz("drop_foot", .170, .185, .66, C, E, D)]
    about = ("Teak bracket, back on z 0, reaching out along +z. Mass: a wall plate and a beam with sunk pearl fields, joined by a brace whose lower edge is a moulded rib of seven cusps along the slant. Fill: scrollwork sawn right through: a stem climbs along the rib and throws off five spirals with blossoms, leaves with cut veins and berries, laid out symmetrically about the corner's diagonal. Added: turned fluted drops under the beam end and at the foot.")
    return about, tags("bracket", ["wooden bracket", "corbel", "brace", "carved bracket", "eave support"], "wall", {"Wood": CARVED("teak")}, setting=["home", "palace", "temple"]), [L("Wood", sh, .65)]
def r4(v): return round(float(v), 4)

def bracket_peacock():
    C, G, D, E = PT["C"], PT["G"], PT["D"], PT["E"]; s_ = lambda n, pts, c=C, b=.01, **k: spl(n, [(p[2] if len(p) > 3 else 0, p[1], p[0], p[-1]) for p in pts], c, b, **k); top = .945
    body = [ball("trunk", [0, .455, .400], [.205, .215, .370], C, rotate=[-24, 0, 0]), ball("breast", [0, .505, .490], [.190, .215, .190], C, blend=.05),
            s_("neck", [(.480, .515, .080), (.562, .570, .056), (.605, .650, .038), (.586, .730, .030), (.588, .800, .029)], C, .03), ball("head", [0, .815, .612], [.076, .080, .100], C, blend=.015)]
    F = Hide(body); out = list(body); v = side(1)
    out += [s_("beak", [(.650, .815, .022), (.685, .807, .016), (.715, .785, .010)], E, .004), groove("gape", Hide(body+[s_("beak", [(.650, .815, .022), (.685, .807, .016), (.715, .785, .010)], E, .004)]), v, [(.655, .805), (.680, .799), (.700, .788)], .004, G, .005, **X)]
    (p, ), (nn, ) = F.hits([v(.622, .825)]); out.append(grp("Eye", [ball("rim", [0, 0, 0], [.044, .034, .016], D), ball("ball", [0, 0, .003], [.022, .022, .018], E)], at=R(p), rotate=frame(nn, (0, 1, 0)), **X))
    # crest: a fan of five plumes under a lotus knob of the beam
    for i, a in enumerate((128, 108, 88, 68, 48)): out += [s_(f"plume{i}", [(.602+.015*cos(a), .838, .010), (.602+.075*cos(a), .842+.058*sin(a), .010)], D, 0), ball(f"plume_eye{i}", R([0, .842+.078*sin(a), .602+.100*cos(a)]), [.036, .040, .040], E)]
    # scales of neck and breast: cushions in staggered rows, each with its lower edge free
    from he28 import plates
    ax = [(.606, .700), (.606, .655), (.598, .612), (.572, .575), (.535, .550)]; rays, ups, ws = [], [], []
    path = curve([(.480, .515, 0), (.562, .570, 0), (.605, .650, 0), (.586, .730, 0), (.588, .800, 0)], 12); sl = np.r_[0, np.cumsum(np.hypot(*np.diff(path[:, :2], axis=0).T))]
    for j, t in enumerate(np.linspace(.84, .02, 10)):
        q = lambda t: V(np.interp(t*sl[-1], sl, path[:, 0]), np.interp(t*sl[-1], sl, path[:, 1])); c = q(t); k = q(min(1, t+.03))-q(max(0, t-.03)); k /= np.linalg.norm(k); nfr = V(k[1], -k[0]); r = .031+.060*(1-t)**1.5
        for a in ((0, 55, 110) if j % 2 else (28, 84)):
            d = V(sin(a), nfr[1]*cos(a), nfr[0]*cos(a)); rays.append((V(0, c[1], c[0]), d, 1)); ups.append(V(0, k[1], k[0])); ws.append(r*.98)
    P_, N_ = F.hits(rays)
    for i, (p, nn, u, w) in enumerate(zip(P_, N_, ups, ws)): out.append(ball(f"scale{i}", R(p+nn*.002), R([w, w*1.15, min(.020, w*.42)]), (E, C)[i % 2], rotate=frame(nn, u, 14), **({} if abs(p[0]) < .004 else X)))
    # wing: a cushion with two rows of coverts and long quills
    wing = grp("Wing", [ball("w", [0, 0, 0], [.060, .150, .285], C), *[box(f"quill{i}", [.03, -.012-.024*i, -.055-.006*i], [.05, .008, .19], G, mode="sub", rotate=[-6+3*i, 0, 0]) for i in range(3)], ball("edge", [.022, .0, .0], [.02, .02, .02], C)], at=[.088, .470, .385], rotate=[-30, 0, 0], **X)
    wh = Hide([ball("w", [.088, .470, .385], [.060, .150, .285], C, rotate=[-30, 0, 0])]); cov = []
    for j, (dz_, ys) in enumerate(((-.005, (-.045, -.005, .035)), (.035, (-.058, -.022, .016, .046)), (.075, (-.038, -.002, .030)), (.108, (-.016, .012)))):
        for y in ys: c_, s__ = cos(30), sin(30); cov.append((.385+dz_*c_-y*s__, .470+dz_*s__+y*c_))
    out += [wing, *plates("covert", wh, [v(*q) for q in cov], [V(0, .5, .866)]*len(cov), .046, .056, .020, E, 14, .003, **X)]
    # train: three layers of long feathers that sweep down to the wall, each ending in an eye
    def feather(n, x, end, bow, r, ey):
        a = V(.300, .430); e = V(*end); m = (a+e)/2+V(*bow); q = [a, a*.45+m*.55+V(0, .008), m*.6+e*.4+V(*bow)*.15, e]
        d = e-q[2]; an = math.degrees(math.atan2(d[1], d[0])); k = [spl(n, [(x*(.7+.3*i/3), p[1], p[0], r*(.8, 1, .95, .8)[i]) for i, p in enumerate(q)], (C, D)[ey % 2], .003, **X)]
        c = e+d/np.linalg.norm(d)*.012; w = .030 if ey < 6 else .026
        k.append(grp(n+"_eye", [ball("vane", [0, 0, 0], R([.044, w*3.1, w*2.2]), C), ball("ring", [.010, .006, 0], R([.040, w*2.1, w*1.5]), E), ball("sink", [.030, .008, 0], R([.024, w*1.35, w*.95]), G, mode="sub"), ball("pupil", [.012, .008, 0], R([.030, w*.80, w*.62]), E)], at=R([x+.004, c[1], c[0]]), rotate=[90-an+180, 0, 0], **X)); return k
    long_ = [(.122, .092), (.168, .076), (.216, .086), (.258, .116), (.290, .160)]; mids = [(.126, .190), (.168, .166), (.213, .172), (.252, .206), (.284, .250)]; shorts = [(.150, .260), (.196, .245), (.240, .270)]
    for i, e in enumerate(long_): out += feather(f"long{i}", .020, e, (-.035+.012*i, .035-.012*i), .023, i % 2)
    for i, e in enumerate(mids): out += feather(f"mid{i}", .050, e, (-.03+.012*i, .03-.01*i), .021, i % 2)
    for i, e in enumerate(shorts): out += feather(f"short{i}", .074, e, (-.02+.012*i, .02-.008*i), .020, 6+i % 2)
    out.append(ball("rump", [0, .425, .300], [.170, .130, .150], C, blend=.02))
    # legs and the bough it stands on
    out += [s_("leg", [(.415, .400, .050, .036), (.425, .340, .052, .017), (.418, .292, .050, .015)], D, .006, **X)]+[s_(f"toe{i}", [(.418, .296, .050, .013), (.418+dz_*.6, .292, .050+dx*.6, .013), (.418+dz_, .272, .050+dx, .009)], D, .003, **X) for i, (dz_, dx) in enumerate(((.060, -.018), (.062, .014), (-.040, 0)))]
    bough = [s_("bough", [(.050, .100, .036), (.200, .175, .036), (.330, .240, .036), (.440, .252, .034), (.500, .232, .024)], C, 0), zs("bough_curl", .555, .290, .070, -100, 1, 1.45, .019, C, r1=.26, lead=[(.470, .243, .030)]), leafz("bough_leaf", .500, .215, .11, .055, -35, E, G, .07), leafz("bough_leaf2", .380, .222, .10, .050, -50, E, G, .07)]
    bough.append(cyl("rest", [0, .264, .425], .024, .15, D, axis="x", round=.4))
    # frame and corner scrollwork
    h = .070
    fr = [grp("Plate", [bx("plate", -h, h, 0, 1.05, 0, .095, C, .03), bx("line", h-.010, h+.1, .08, .90, .030, .065, G, 0, mode="sub", mirror="x")]), bx("beam", -h, h, top, 1.045, 0, .86, C, .03), bx("beam_top", -.085, .085, 1.035, 1.070, 0, .88, E, .1), bx("beam_low", -.055, .055, top-.022, top+.01, .08, .80, E, .1),
          grp("beam_dots", [ball("dot", [h, .994, .45], [.026, .040, .040], E, repeat=lin(1, 1, 13, 0, 0, .060))], mirror="x"), ball("knob", [0, top-.010, .612], [.12, .05, .12], E), ball("beam_drop", [0, top-.03, .79], [.075, .09, .075], E)]
    sc = [zs("sc0", .205, .815, .092, 210, -1, 1.5, .019, E, lead=[(.095, .56, .020), (.105, .68, .020)]), zs("sc1", .385, .858, .058, 170, -1, 1.35, .016, E, lead=[(.275, .715, .015), (.305, .800, .016)]), zs("sc2", .160, .640, .055, 150, -1, 1.3, .016, E, lead=[(.095, .58, .016)]), 
          leafz("lf0", .28, .74, .10, .045, 10, E, G), leafz("lf1", .20, .70, .08, .040, -20, E, G), leafz("lf2", .43, .82, .09, .042, 35, E, G), leafz("lf3", .295, .88, .075, .040, 60, E, G), leafz("lf4", .10, .90, .075, .04, 30, E, G),
          *[grp(f"ros{i}", [ball("petal", [0, 0, 0], R([.05, r*.7, r*.7]), E, repeat=rad(6, r4(r*.6), "x")), ball("heart", [0, 0, 0], R([.07, r*.6, r*.6]), D)], at=[0, y, z]) for i, (z, y, r) in enumerate(((.205, .815, .042), (.385, .858, .027), (.160, .640, .027)))]]
    sh = fr+sc+bough+[grp("Peacock", out)]
    about = ("Teak bracket, back on z 0, reaching out along +z. Mass: a wall plate with a sunk line, a beam with bosses, scrolls and leaves in the corner. Carved in the round: a peacock that stands on a curling bough; S neck and breast covered in rows of raised scales, wing with coverts and quills, a crest of five plumes under a lotus knob; its train sweeps down to the foot of the wall plate in three layers of long feathers, each with an eye, and makes the curve of the brace. Body mirrored in x.")
    return about, tags("bracket", ["peacock bracket", "corbel", "carved bracket", "wooden bracket", "eave support"], "wall", {"Wood": CARVED("teak")}, setting=["palace", "temple", "home"], depicts="peacock"), [L("Wood", sh, .65)]

# ================================================================ writing
IA = "indian/architecture/"
TYPES = {"capital_lotus_marble": "orders", "bracket_wood_carved": "brackets", "bracket_peacock": "brackets", "bracket_elephant": "brackets", "capital_elephants": "orders", "frieze_elephants": "temple"}
NUM = {"capital_lotus_marble": "c03", "bracket_wood_carved": "c03"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t]()
        d = ROOT/"_scratch/he44"/f"{t}.json" if t.startswith("test") else ROOT/IA/TYPES[t]/t/"candidates"/f"{NUM.get(t, 'c01')}.json"
        q = {"layers": layers} if t.startswith("test") else {"about": about, "tags": tg, "layers": layers}
        json.dump(clean(q), open(d, "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
