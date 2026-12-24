"""HE43 Chinese showpieces: guardian lion, bronze dragon, studded gate doors, drum stone, moon gate, caisson ceiling.
Usage: python tools/designs/he43.py [type ...]   (writes candidates/c01.json)

New here: pedestal() sumeru base with a carved cloth, knob() spiral mane knob on any surface, lion_head() in the round, mask() lion face relief (unit size),
body3() and leg3() the dragon of he41 in the round along a path in space, wave() area under a waving wall top."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve, rot, euler, Field, view, round_y, drape
import sh23 as n3
from sh23 import M, tags, bx, rod, count, floor, walls, eave_disc, drip_tile, sin, cos, LAC, LAC_D, GRN, GRAN, GRAN_D, BRICK, PLAST, OCH, OCH_D, OCH_L, MARBLE, TIMB
from he41 import dhead, cloud, scroll, pearl, lock, clean
from he42 import beast, flipx, whisk, drop
from he29 import band
X, XZ = dict(mirror="x"), dict(mirror="xz")
V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float)/np.linalg.norm(v)
def turn(n, kids, a, **k): return grp(n, kids, rotate=[0, a, 0], **k)

ST = dict(C="#8f8c83", G="#57544b", D="#9b988f", E="#aaa79d", F="#6f6c63")

# ================================================================ shared stone parts
def flap(w, h, P, t=.045, tassel=True):
    """Corner of a cloth hanging down, tip at (0, -h), back on z 0: border, sunk field, coin and leaves."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]
    def tri(n, f, z0, z1, c, **k):     # triangle by two slanted planes
        a = math.degrees(math.atan2(h, w/2)); kids = [bx("b", -w/2*f, w/2*f, -h*f, 0, z0, z1, c)]
        for s in (1, -1): kids.append(grp(f"e{s}", [box("q", [0, -w*.4, 0], [w*2.2, w*.8, w*2.5], c)], at=[0, -h*f, 0], rotate=[0, 0, s*a], mode="sub"))
        return grp(n, kids, **k)
    k = [tri("cloth", 1, -.02, t, D), grp("in", [tri("field", .72, t*.62, t+.05, G)], at=[0, -h*.075, 0], mode="sub"), grp("line", [tri("line", .90, -.03, t+.03, G)], at=[0, -h*.025, 0], mode="seam", blend=.006)]
    k.append(grp("fold", [tri("fold", 1, -t*.45, .03, D)], rotate=[90, 0, 0]))
    r = w*.115; y = -h*.34
    k += [cyl("coin", [0, y, t*.7], r, t*.75, E, axis="z", round=.2), box("coin_eye", [0, y, t], [r*.62]*2+[t*1.2], G, mode="sub", rotate=[0, 0, 45]),
          *[ball(f"leaf{i}", R([sx*w*.215, yy, t*.62]), R([w*.15, w*.065, t*.9]), E, rotate=[0, 0, a], **X) for i, (sx, yy, a) in enumerate(((1.05, -h*.19, -14), (.74, -h*.42, 50)))], ball("leaf_low", R([0, -h*.66, t*.62]), R([w*.075, h*.15, t*.9]), E)]
    if tassel: k += [ball("knot", R([0, -h-.002, t*.40]), R([w*.075]*2+[t*1.2]), E), lathe("tassel", R([0, -h-w*.080, t*.40]), [[w*.036, -w*.055], [w*.032, 0], [w*.014, w*.045]], D)]
    return k
def pedestal(W, D, H, P, cloth=True, fw=.80, petals=5):
    """Sumeru base standing on y 0: foot with cut cloud legs, two rings of lotus petals round a waist, top slab with a hanging cloth corner on every side."""
    C, G, D_, E = P["C"], P["G"], P["D"], P["E"]; u = min(W, D); s = lambda n, i, a, b, c=C, rd=.06, **k: bx(n, -W/2+i, W/2-i, a*H, b*H, -D/2+i, D/2-i, c, rd, **k)
    k = [s("foot", 0, 0, .17), s("foot2", u*.025, .16, .245, D_), s("step_low", u*.055, .24, .33), s("waist", u*.105, .32, .66, P["F"]), s("step_up", u*.055, .64, .73), s("top", 0, .73, 1.0, C, .05), s("top_line", -.1, .775, .795, G, 0, mode="seam", blend=.007)]
    def side(w, d):          # cuts and petals of one face, w wide, d half depth
        q = w/petals*.82/1
        c = [bx("arch", -w*.27, w*.27, -.1, .055*H, d-.10, d+.1, G, mode="sub"), cyl("arch_l", [w*.27, .0, d], .055*H, .2, G, axis="z", mode="sub", **X), cyl("arch_l2", [w*.375, .0, d], .085*H, .2, G, axis="z", mode="sub", **X)]
        a = [ball("petal", [0, .30*H, d-u*.062], R([q*1.12, .20*H, u*.085]), E, repeat=lin(petals, 1, 1, q, 0, 0)), ball("petal_up", [0, .675*H, d-u*.062], R([q*1.12, .19*H, u*.085]), D_, repeat=lin(petals, 1, 1, q, 0, 0))]
        return c, a
    f, g = side(W, D/2), side(D, W/2)
    k += [grp("cut_f", f[0], mirror="z"), grp("cut_s", [turn("t", g[0], 90)], mirror="x")]
    k[-2]["mode"] = k[-1]["mode"] = "sub"
    for q in k[-2]["children"]+k[-1]["children"][0]["children"]: q.pop("mode")
    k += [grp("petals_f", f[1], mirror="z"), grp("petals_s", [turn("t", g[1], 90)], mirror="x"), grp("corner", [cyl("post", [0, .49*H, 0], u*.034, .34*H, D_), ball("bulb", [0, .49*H, 0], R([u*.10, .15*H, u*.10]), E)], at=R([W/2-u*.105, 0, D/2-u*.105]), mirror="xz")]
    if cloth:
        t = u*.028; k += [grp("cloth_f", flap(W*fw, H*.62, P, t), at=R([0, H*.985, D/2]), mirror="z"), grp("cloth_s", [grp("t", flap(D*fw, H*.62, P, t), at=R([W/2, H*.985, 0]), rotate=[0, 90, 0])], mirror="x")]
    return grp("Pedestal", k)

def knob(n, p, nn, r, P, up=(0, 1, 0), start=0, hand=1, turns=1.35, h=1.7, c=None, w=.17, **k):
    """Snail curl of the mane: a domed knob on the surface with a deep spiral that climbs to the top."""
    a = r; z = lambda q: h/2*r*math.sqrt(max(.0, 1-(q/r)**2)); m = 9; pts = []
    for i in range(m):
        t = i/(m-1); q = r*(.93-.72*t); b = start+hand*360*turns*t; pts.append((q*cos(b), q*sin(b), z(q)+r*.02, max(.010, r*w*(1-.2*t))))
    return grp(n, [ball("dome", [0, 0, 0], R([2*r, 2*r, h*r]), c or P["D"]), spl("spiral", pts, P["G"], .003, mode="sub")], at=R(p), rotate=frame(np.asarray(nn, float), up), **k)

# ================================================================ guardian lion
def lion_head(P):
    """In metres, about .6 wide, skull at the origin, looking along +z, mouth open."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.01, **k: spl(n, pts, c, b, **k)
    mass = [ball("skull", [0, .03, -.02], [.52, .50, .48], C), ball("mane_mass", [0, .0, -.13], [.70, .74, .46], C, blend=.03), ball("forehead", [0, .13, .13], [.42, .26, .24], C, blend=.04), ball("cheek", [.185, -.055, .10], [.20, .27, .30], C, blend=.04, **X),
            box("muzzle", [0, -.045, .225], [.40, .165, .28], C, round=.75, blend=.04), ball("pad", [.095, -.045, .315], [.21, .155, .17], C, blend=.025, **X),
            ball("jaw_root", [.165, -.20, .06], [.17, .30, .24], C, blend=.03, **X), box("jaw", [0, -.310, .175], [.35, .115, .30], C, round=.7, blend=.03), ball("chin", [0, -.320, .30], [.20, .12, .12], C, blend=.03)]
    mouth = grp("mouth", [box("gape", [0, -.186, .32], [.8, .145, .38], G, round=.25), ball("throat", [0, -.18, .12], [.27, .19, .22], G)], mode="sub", blend=.010)
    f = [mouth, *[s_(n, p, D, .006, **X) for n, p in (("lip", [(0, -.112, .395, .022), (.075, -.120, .385, .024), (.150, -.115, .340, .024), (.200, -.120, .235, .024), (.232, -.170, .150, .028), (.215, -.250, .150, .024), (.185, -.268, .225, .021), (.140, -.266, .300, .021), (.070, -.263, .342, .021), (0, -.263, .350, .021)]),)],
         s_("fang", [(.115, -.115, .355, .030), (.118, -.165, .362, .025), (.112, -.228, .350, .010)], E, 0, **X), s_("fang_low", [(.082, -.265, .325, .028), (.084, -.210, .335, .022), (.080, -.165, .325, .010)], E, 0, **X),
         *[ball(f"tooth{i}", R(p), [.044, .062, .040], E, **X) for i, p in enumerate(((.024, -.145, .374), (.068, -.145, .368), (.185, -.147, .275), (.196, -.150, .215)))], *[ball(f"tooth_low{i}", R(p), [.042, .050, .038], E, **X) for i, p in enumerate(((.022, -.248, .330), (.160, -.248, .265), (.178, -.244, .205)))],
         s_("tongue", [(0, -.250, .10, .060), (0, -.247, .22, .055), (0, -.225, .30, .030)], C)]
    f += [s_("bridge", [(0, .125, .235, .060), (0, .075, .300, .055), (0, .045, .345, .052)], C, .03), ball("nose", [0, .040, .372], [.165, .115, .130], C, blend=.015), ball("wing", [.075, .015, .350], [.125, .100, .125], C, blend=.012, **X), ball("nostril", [.056, .005, .415], [.055, .042, .06], G, mode="sub", blend=.006, **X),
          *[s_(f"wrinkle{i}", [(0, y+.012, z, .020), (.050, y, z-.010, .020), (.085, y-.028, z-.040, .012)], D, .006, **X) for i, (y, z) in enumerate(((.125, .305), (.090, .350)))],
          ball("socket", [.125, .085, .245], [.165, .120, .15], G, mode="sub", blend=.012, **X), ball("eyeball", [.122, .083, .228], [.128]*3, E, **X), cyl("iris", [.130, .080, .292], .026, .03, G, axis="z", mode="sub", **X),
          s_("lid_up", [(.045, .070, .285, .013), (.085, .128, .288, .020), (.145, .140, .268, .021), (.200, .095, .200, .015)], C, .006, **X), s_("lid_low", [(.045, .066, .288, .013), (.095, .030, .285, .017), (.155, .035, .258, .017), (.200, .085, .200, .013)], C, .006, **X),
          s_("brow", [(.022, .135, .305, .030), (.070, .185, .305, .046), (.140, .215, .265, .050), (.205, .190, .185, .040), (.265, .215, .105, .016)], D, .010, **X), *[ball(f"brow_curl{i}", R(p), [.085, .080, .080], D, blend=.006, **X) for i, p in enumerate(((.060, .225, .275), (.130, .262, .225)))],
          *[ball(f"pit{i}", R(p), [.020]*3, G, mode="sub", **X) for i, p in enumerate(((.085, -.045, .402), (.120, -.030, .388), (.125, -.068, .386)))]]
    ear = [grp("ear", [ball("leaf", [0, .045, 0], [.150, .210, .080], C), ball("cup", [0, .040, .038], [.088, .140, .060], G, mode="sub"), ball("fold", [.0, .0, .030], [.06, .07, .05], D)], at=[.262, .185, .075], rotate=[-8, 32, -46], **X)]
    F = Field(mass); mane = []; j = 0
    def put(theta, phi, r, c0=(0, -.02, -.06), **k):
        nonlocal j
        d = V(sin(theta)*sin(phi), sin(theta)*cos(phi), cos(theta)); p, nn = F.hit(V(*c0)+d*1.2, -d); on = abs(d[0]) < 1e-6; mane.append(knob(f"curl{j}", p-nn*r*.12, nn, r, P, start=70*j, hand=1 if j % 2 else -1, **({} if on else X), **k)); j += 1
    for th, r, phis in ((64, .080, (0, 32)), (87, .095, (16, 47, 74, 100, 126, 151)), (111, .100, (0, 34, 64, 93, 121, 150)), (136, .094, (20, 60, 100, 140)), (160, .086, (0, 90))):
        for ph in phis: put(th, ph, r)
    beard = [q for i, l in enumerate((((.045, -.350, .285), (.060, -.415, .285), (.040, -.475, .250)), ((.115, -.345, .210), (.140, -.415, .200), (.125, -.485, .160)))) for q in lock(f"beard{i}", l, .042, P, line=False, **X)]
    return mass+f+ear+mane+beard
def paw(n, x, y, z, P, w=.27, s=1, claw=True, up=0, **k):
    """Broad foot with four toes, toes at +z; its sole on y."""
    C, E, G = P["C"], P["E"], P["G"]; q = [ball("foot", [0, .085, 0], [w, .19, .30], C, blend=.02)]
    for i, (dx, dz) in enumerate(((-.375, -.035), (-.128, .0), (.128, .0), (.375, -.035))):
        q += [spl(f"toe{i}", [(dx*w*.9, .115, .045+dz, .038), (dx*w, .110, .125+dz, .044), (dx*w*1.02, .050-up, .165+dz, .040)], C, .008)]
        if claw: q.append(spl(f"claw{i}", [(dx*w*1.02, .062-up, .185+dz, .020), (dx*w*1.02, .030-up, .218+dz, .012)], E))
    return grp(n, q, at=[x, y, z], **k)
def lion_guardian():
    P = ST; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; H = .52; s_ = lambda n, pts, c=C, b=.03, **k: spl(n, pts, c, b, **k)
    body = [ball("rump", [0, .33, -.30], [.62, .62, .60], C), s_("torso", [(0, .37, -.28, .265), (0, .58, -.10, .265), (0, .78, .06, .25), (0, 1.06, .10, .20)], C, .08), ball("chest", [0, .70, .19], [.62, .56, .40], C, blend=.06), ball("breast", [.13, .66, .27], [.30, .34, .26], C, blend=.03, **X),
            ball("shoulder", [.265, .70, .12], [.27, .46, .40], C, blend=.03, **X), ball("haunch", [.285, .29, -.20], [.30, .54, .62], C, blend=.02, **X), ball("shin", [.335, .11, .06], [.19, .20, .42], C, blend=.02, **X),
            s_("leg_l", [(.255, .72, .18, .140), (.275, .47, .25, .112), (.265, .30, .30, .098), (.270, .10, .33, .098)]), s_("leg_r", [(-.255, .74, .20, .140), (-.300, .56, .36, .115), (-.285, .46, .44, .098), (-.275, .40, .49, .090)])]
    feet = [paw("paw_l", .272, 0, .40, P), paw("paw_r", -.275, .335, .50, P, up=.045), paw("hind", .345, 0, .22, P, w=.23, claw=True, **X)]
    # the ball: net of double grooves, blossoms where they cross, ribbon
    bc, br = V(-.280, .185, .53), .190
    sph = grp("Ball", [ball("sphere", [0, 0, 0], 2*br, D)]+[cyl(f"net{i}", [0, 0, 0], br*f, 1, G, axis=a, mode="seam", blend=.020) for i, (a, f) in enumerate((("z", .70), ("x", .70)))]+[cyl("net_y", [0, 0, 0], br*.70, 1, G, mode="seam", blend=.020)]
              +[q for i, d in enumerate(((0, 0, 1), (-1, 0, 0), (.62, 0, .78), (-.60, .35, .72), (-.60, -.35, .72))) for q in [ball(f"flower{i}", R(unit(d)*br*.985), [.105, .105, .035], E, rotate=frame(unit(d), (0, 1, 0))), ball(f"pip{i}", R(unit(d)*(br*1.09)), [.032]*3, G, mode="sub")][:2 if i < 2 else 1]], at=R(bc), rotate=[0, -12, 0])
    F = Field(body); B = Field(body[:6])
    # collar: a broad band with two cords, beads, bell and tassels
    ry = round_y(.06); lay = lambda n, y0, y1, r, rise, c: drape(B, n, ry, [(a, y0+(y1-y0)*(a/180)) for a in range(0, 181, 22)], r, c, rise=rise, taper=False)
    col = [lay("band", .765, .925, .062, .018, C), lay("cord_low", .700, .860, .020, .024, D), lay("cord_up", .830, .985, .020, .024, D)]
    for i, a in enumerate(range(18, 175, 19)): p, nn = B.hit(*ry(a, .765+.16*a/180)); col.append(ball(f"stud{i}", R(p+nn*.018), [.062, .062, .040], E, rotate=frame(nn, (0, 1, 0)), **X))
    p, nn = B.hit(*view([0, 0, 0])(0, .70)); bl = p+nn*.055
    col += [grp("Bell", [ball("bell", [0, 0, 0], .15, E), cyl("belt", [0, .005, 0], .082, .020, D, round=.4), box("slit", [0, -.04, .06], [.10, .016, .12], G, mode="sub"), cyl("hole", [.05, -.04, .06], .014, .14, G, axis="z", mode="sub", **X), ball("bow", [0, .095, -.005], [.13, .07, .07], D)], at=R(bl), rotate=[-8, 0, 0])]
    for i, (x, dx) in enumerate(((.125, .02),)): p, nn = B.hit(*view([0, 0, 0])(x, .66)); p2, n2 = B.hit(*view([0, 0, 0])(x+dx, .53)); col += [spl("ribbon", [(*(p+nn*.012+V(0, .06, 0)), .026), (*(p+nn*.018), .030), (*(p2+n2*.018), .042)], D, **X), ball("ribbon_end", R(p2+n2*.012+V(.004, -.035, 0)), [.10, .10, .05], D, rotate=frame(n2, (0, 1, 0)), **X)]
    # carved lines and curls on the body
    side = view([0, 0, 0], 90); car = []
    def at(v, a, b): return F.hit(*v(a, b))
    p, nn = at(side, .18, .36); car.append(knob("haunch_curl", p-nn*.030, nn, .115, P, start=200, turns=1.6, h=.80, w=.13, c=C, **X))
    p, nn = at(view([0, 0, 0], 82), -.10, .70); car.append(knob("shoulder_curl", p-nn*.012, nn, .095, P, start=20, turns=1.5, h=.85, w=.13, c=C, **X))
    car += [drape(F, "haunch_line", side, [(-.02, .12), (-.085, .24), (-.07, .38), (.03, .50), (.16, .555)], .016, G, sink=.014, blend=.006)]
    car += [q for i, l in enumerate((((.30, .40, .16), (.345, .43, .07), (.35, .52, .01)), ((.32, .32, .19), (.370, .33, .10), (.385, .40, .03)))) for q in lock(f"elbow{i}", l, .042, P, line=False, side=(1, 0, 0), **X)]
    for i, (b, r) in enumerate(((.76, .082), (.60, .078), (.44, .072))): p, nn = at(view([0, 0, 0], 180, 12), 0, b); car.append(knob(f"spine{i}", p-nn*.012, nn, r, P, start=90*i))
    tail = lock("tail_mid", [(0, .16, -.56), (0, .36, -.69), (0, .60, -.68), (0, .86, -.60)], .10, P, side=(0, 0, -1))+lock("tail_a", [(.05, .15, -.55), (.14, .30, -.65), (.165, .47, -.64), (.115, .66, -.60)], .075, P, side=(.3, 0, -1), **X)+lock("tail_b", [(.10, .10, -.50), (.215, .18, -.57), (.265, .30, -.56), (.235, .43, -.53)], .060, P, side=(.5, 0, -1), **X)+[ball("tail_root", [0, .13, -.55], [.22, .20, .18], C)]
    head = grp("Head", lion_head(P), at=[.012, 1.175, .19], rotate=[2, 13, 0], size=1.06)
    lion = grp("Lion", [grp("Body", body+feet)]+car+col+tail+[sph, head, floor(C, 4)], at=[0, H-.006, .02])
    about = ("Carved from one block of grey granite, 2 m high, looks along +z with the head turned a little to its left. Base: sumeru pedestal, foot with cut cloud legs, two rings of lotus petals round a waist, a carved cloth hanging a corner over every side. Lion, seated: broad blended chest, shoulders and haunches, the right forepaw on a ball carved as a net with blossoms. "
             "Head: square open jaws with fangs, teeth and rolled lips, broad nose, bulging eyes under knotted brows; the mane is rows of snail knobs, each a dome with a spiral cut. Collar with cords, studs, bell and ribbons; flame tail; curls on shoulder and haunch, cut lines that follow the surface. The other lion of the pair (a cub under the left paw) is an asset of its own.")
    return about, tags("statue", ["guardian lion", "stone lion", "foo dog", "lion statue", "shishi", "temple lion"], "ground", {"Stone": M("granite", finish=["carved"])}, setting=["temple", "palace"], depicts="lion"), [L("Stone", [pedestal(1.02, 1.30, H, P), lion], .85)]

# ================================================================ bronze dragon in the round
BZ = dict(C="#8a6d3a", G="#3f3018", D="#a08147", E="#b8985a", F="#6c542b")
def body3(path, backs, P, step=1.62, t0=.1, fin=2.0, belly=1.45, hide=None):
    """Scaled dragon body in space: path (x, y, z, r) from the neck to the tail, backs = direction of the back at each point. hide(p, n): scales nobody sees."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; b = spl("body", path, C); cv = np.array(curve(b["points"])); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]
    u = np.linspace(0, len(path)-1, len(cv)); bk = np.column_stack([np.interp(u, range(len(path)), [unit(q)[j] for q in backs]) for j in range(3)])
    def at(t):
        f = lambda A, t: V(*[np.interp(t, s, A[:, j]) for j in range(A.shape[1])]); p = f(cv, t); d = unit(f(cv[:, :3], min(t+.02, s[-1]))-f(cv[:, :3], max(t-.02, 0))); o = f(bk, t); o = unit(o-d*(o@d)); return p, d, o, np.cross(d, o)
    def plate(n, t, a, w, l, th, c, lift, tilt):
        p, d, o, q = at(t); nn = o*cos(a)+q*sin(a)
        if not (hide and hide(p, nn)): out.append(ball(n, R(p[:3]+nn*p[3]*lift), R([w*p[3], l*p[3], th*p[3]]), c, rotate=frame(nn, -d, tilt)))
    out = [b]; end = s[-1]; t = t0; i = 0
    while t < end-.12:
        r = at(t)[0][3]
        for a in ((32, 88, -32, -88) if i % 2 else (60, 116, -60, -116)) if r > .07 else (45, -45): plate(f"scale{i}_{a}", t, a, 1.02, 1.50, .36, D if i % 2 else C, .92, 17)
        t += step*r*.62; i += 1
    t = t0
    while t < end-.4: plate(f"belly{t:.2f}", t, 180, 1.50, 1.62, .40, E, .86, 15); t += belly*at(t)[0][3]
    t = t0*.6; i = 0
    while t < end-.08:
        p, d, o, q = at(t); r = p[3]; h = max(r, .05); c = p[:3]
        if not (hide and hide(p, o)): out.append(spl(f"fin{i}", [(*(c+o*r*.85-d*h*.10), h*.36), (*(c+o*(r+h*.42)+d*h*.25), h*.25), (*(c+o*(r+h*.80)+d*h*.85), .010)], E))
        t += fin*h; i += 1
    p, d, o, q = at(end-.01)
    for j, (a, e, l) in enumerate(((-50, 0, .17), (-8, 0, .27), (36, 0, .20), (0, 45, .19), (0, -45, .19))):
        v = d*cos(a)*cos(e)+o*sin(a)+q*sin(e); w = unit(v+o*.8); out += lock(f"tail{j}", [p[:3]-d*.05, p[:3]+v*l*.5, p[:3]+v*l*.55+w*l*.55], .044, P, line=False)
    return out
def leg3(n, pts, aim, nrm, P, r=.105, cl=.17, tuft=None):
    """Leg in the round: hip, knee, ankle, palm in space; the claws fan out in the plane through aim, square to nrm (the back of the foot)."""
    C, D, E = P["C"], P["D"], P["E"]; h, kn, an, pa = [V(*p) for p in pts]; aim = unit(aim); nrm = unit(V(*nrm)-aim*(V(*nrm)@aim)); w = np.cross(nrm, aim)
    k = [spl(n, [(*h, r*1.30), (*((h+kn)/2), r*1.10), (*kn, r*.82), (*((kn+an)/2), r*.66), (*an, r*.56), (*pa, r*.62)], C, .03), ball(n+"_palm", R(pa), [r*1.8, r*1.8, r*1.25], C, blend=.02, rotate=frame(nrm, aim))]
    for j, a in enumerate((-58, -20, 20, 58, 128)):
        l = cl*(.75 if j == 4 else 1); u = aim*cos(a)+w*sin(a); g = lambda q, z: (*(pa+u*q+nrm*z),)
        k.append(spl(f"{n}_toe{j}", [(*g(r*.4, .0), r*.42), (*g(l*.65, .040), r*.42), (*g(l*1.0, .012), r*.33)], C, .006)); k.append(spl(f"{n}_claw{j}", [(*g(l*.98, .016), r*.27), (*g(l*1.25, -.012), r*.20), (*g(l*1.42, -.055), .010)], E))
    for j, q in enumerate((.10, .45, .80)):
        d = unit(kn-h); m = h+(kn-h)*q; rr = r*(1.28-.45*q); o = V(0, 1, 0)-d*d[1]; o = unit(o) if np.linalg.norm(o) > .2 else unit(np.cross(d, V(1, 0, 0))); sd = np.cross(d, o); sd = sd*np.sign(sd@V(h[0], 0, h[2]+.3) or 1)
        for i, nn in enumerate((unit(sd+.7*o),)): k.append(ball(f"{n}_scale{j}{i}", R(m+nn*rr*.90), R([rr*1.3, rr*1.4, rr*.36]), D, rotate=frame(nn, -d, 16)))
    if tuft is not None: v = unit(tuft); k += lock(n+"_flame", [kn-v*r*.3, kn+v*r*1.4+V(0, .02, 0), kn+v*r*2.0+V(0, .13, 0)], r*.50, P, line=False)
    return k
def statue_dragon():
    P = BZ; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; path, backs = [], []
    def add(x, y, z, r, b): path.append((x, y, z, r)); backs.append(b)
    pol = lambda a, q: (q*cos(a), q*sin(a))                 # angle from +x towards +z
    add(.03, 1.60, .10, .105, (0, 1, -.5)); add(.0, 1.50, -.07, .115, (0, .5, -1)); add(-.10, 1.30, -.15, .130, (-.2, .2, -1)); add(-.19, 1.08, -.05, .142, (-.5, .4, -1)); add(-.08, .92, .13, .148, (-.1, .9, -.7)); add(.19, .82, .20, .150, (.3, 1, .1))
    for a, y, q, r in ((-5, .74, .43, .150), (-60, .665, .47, .148), (-115, .58, .49, .144), (-170, .50, .52, .138), (-225, .445, .55, .130), (-275, .41, .57, .120), (-325, .39, .60, .104), (-368, .40, .64, .084), (-398, .47, .67, .064)):
        x, z = pol(a, q); add(x, y, z, r, (.7*cos(a), 1, .7*sin(a)))
    for a, y, q, r in ((-418, .60, .66, .048), (-430, .74, .60, .036)): x, z = pol(a, q); add(x, y, z, r, (cos(a), .3, sin(a)))
    # the tail comes out at the front left of the base and flicks up
    def hide(p, n): return p[1] < .95 and (n[0]*p[0]+n[2]*p[2] < -.02*1 and n[1] < .75 or n[1] < -.55)
    b = body3(path, backs, P, hide=hide, t0=.22)
    legs = [*leg3("raised", [(-.17, 1.10, .02), (-.43, 1.02, .20), (-.56, 1.24, .30), (-.585, 1.36, .33)], (-.12, 1, .10), (-.35, -.1, -1), P, r=.100, cl=.155, tuft=(-.8, -.2, -.6)),
            *leg3("fore", [(.02, 1.00, .10), (.33, 1.06, .26), (.46, .84, .44), (.47, .70, .50)], (.35, -.25, 1), (.1, 1, .3), P, r=.100, cl=.155, tuft=(.7, .4, -.7)),
            *leg3("hind", [(-.42, .56, -.22), (-.76, .66, -.10), (-.80, .42, .04), (-.80, .29, .12)], (-.1, -.1, 1), (0, 1, .1), P, r=.105, cl=.14, tuft=(-.4, .5, -1)),
            *leg3("hind2", [(.24, .62, -.44), (.52, .74, -.60), (.66, .46, -.58), (.72, .29, -.52)], (1, -.1, .35), (.1, 1, 0), P, r=.105, cl=.14, tuft=(-.1, .5, -1))]
    pl = V(-.60, 1.545, .46); prl = [ball("pearl", R(pl), .20, E), *[q for j, (a, l) in enumerate(((95, .25), (40, .19), (150, .19))) for q in lock(f"flame{j}", [pl+V(cos(a)*.07, sin(a)*.07, -.03), pl+V(cos(a-14)*l*.72, sin(a-14)*l*.72, -.06), pl+V(cos(a+12)*l*1.15, sin(a+12)*l*1.15, -.05)], .042, P, line=False)]]
    head = grp("Head", drop([{**q, "points": [[a, b, c, max(t, .021)] for a, b, c, t in q["points"]]} if "points" in q and q.get("mode") != "sub" else q for q in dhead(P)], "molar", "incisor", "tine_front"), at=[.045, 1.665, .20], rotate=[7, 14, 0], size=.70)
    # base: a turned drum with cut cartouches, on it a heap of clouds
    base = [cyl("foot", [0, .035, 0], .90, .07, C, round=.15), cyl("waist", [0, .11, 0], .84, .10, P["F"]), cyl("top", [0, .175, 0], .89, .06, D, round=.3), grp("cartouches", [box("c", [0, .11, 0], [.28, .055, .05], E, round=.5)], repeat=rad(12, .835)),
            ball("mound", [0, .19, 0], [1.50, .42, 1.50], C), lathe("core", [0, .50, 0], [[.52, -.32], [.44, -.10], [.38, .10], [.24, .28], [.02, .36]], C)]
    cl = []
    def heap(n, a, q, y, s, lean=35):      # a cloud: three snail knobs in a heap, on the slope of the mound
        nn = V(cos(a)*cos(lean), sin(lean), sin(a)*cos(lean)); o = V(cos(a)*q, y, sin(a)*q); f = rot(frame(nn, (0, 1, 0)))
        for j, (x, yy, r, h) in enumerate(((-.125, 0, .130, 1), (.125, -.01, .120, -1), (.005, .135, .110, 1))): cl.append(knob(f"{n}{j}", o+f @ V(x*s, yy*s, 0), nn, r*s, P, start=200 if h > 0 else -20, hand=h, turns=1.25, h=1.5, c=C, w=.15))
    for i, (a, q, y, s) in enumerate(((62, .75, .235, 1.0), (108, .74, .235, 1.0), (22, .76, .235, .9), (152, .76, .235, .9), (-90, .75, .235, 1.0), (-140, .75, .235, .9), (200, .75, .235, .8))): heap(f"cloud{i}_", a, q, y, s)
    for i, (a, y, q, s) in enumerate(((62, .60, .36, 1.0), (15, .60, .36, .9), (118, .62, .36, .9))): heap(f"inner{i}_", a, q, y, s, 15)
    about = ("Cast bronze, about 2 m high. Base: a low turned drum with raised cartouches and a mound of curling clouds. Dragon in the round: from a tail that flicks up at the front its body lies in one full coil, crosses the front and rises in an S to the head, which looks along +z and a little to its left. The body is one tapering sweep with staggered rows of tilted scales, belly plates and a back fin that follow it in space. "
             "Four legs with five claws: one grips its own coil, two stand on the clouds, one is raised and holds up a flaming pearl. Head with open jaws, horns, flame locks, beard and whiskers.")
    return about, tags("statue", ["dragon statue", "bronze dragon", "dragon", "chinese dragon", "temple dragon", "palace guardian"], "ground", {"Bronze": M("bronze", finish=["polished"], hollow=True)}, setting=["palace", "temple"], depicts="dragon"), [L("Bronze", base+cl+[grp("Dragon", b+legs+prl+[head]), floor(C, 4)], .42, .7)]

# ================================================================ lion mask, unit size (about 1 wide), relief towards +z, back buried
def mask(P, curls=True, teeth=True):
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; s_ = lambda n, pts, c=C, b=.015, **k: spl(n, pts, c, b, **k)
    k = [ball("face", [0, 0, 0], [.80, .88, .46], C), ball("forehead", [0, .20, .10], [.58, .38, .36], C, blend=.04), ball("cheek", [.235, -.12, .13], [.32, .34, .30], C, blend=.04, **X), ball("muzzle", [0, -.16, .22], [.46, .24, .32], C, blend=.04),
         grp("mouth", [box("gape", [0, -.315, .28], [.44, .125, .40], G, round=.6)], mode="sub", blend=.012), ball("jaw", [0, -.415, .15], [.44, .14, .32], C, blend=.03),
         s_("lip", [(0, -.235, .385, .026), (.12, -.245, .355, .028), (.225, -.275, .250, .032), (.225, -.360, .230, .028), (.12, -.392, .315, .026), (0, -.396, .335, .026)], D, .008, **X), s_("bridge", [(0, .16, .27, .075), (0, .02, .355, .072)], C, .03),
         ball("nose", [0, -.045, .385], [.22, .15, .16], C, blend=.02), ball("wing", [.105, -.075, .345], [.16, .13, .15], C, blend=.015, **X), ball("nostril", [.075, -.095, .420], [.070, .050, .07], G, mode="sub", blend=.006, **X),
         ball("socket", [.185, .065, .245], [.225, .165, .17], G, mode="sub", blend=.012, **X), ball("eyeball", [.180, .062, .215], [.165]*3, E, **X), cyl("pupil", [.185, .060, .295], .032, .05, G, axis="z", mode="sub", **X),
         s_("brow", [(.030, .125, .345, .040), (.110, .205, .330, .062), (.225, .235, .255, .062), (.330, .195, .150, .045), (.400, .245, .060, .020)], D, .012, **X), ball("ear", [.395, .325, .06], [.20, .24, .15], C, rotate=[0, 0, -35], **X), ball("ear_cup", [.398, .322, .125], [.11, .15, .10], G, mode="sub", rotate=[0, 0, -35], **X)]
    if teeth: k += [s_("fang", [(.150, -.255, .315, .036), (.150, -.355, .315, .012)], E, 0, **X), ball("tooth", [.040, -.275, .345], [.070, .075, .06], E, **X), ball("tooth2", [.105, -.275, .325], [.058, .070, .06], E, **X)]
    if curls: k += [ball(f"tuft{i}", R([x, y, z]), R([d, d, d*.85]), D, **(X if x else {})) for i, (x, y, z, d) in enumerate(((0, .415, .13, .19), (.155, .390, .12, .17), (.075, .325, .22, .14)))]+[knob(f"curl{i}", V(.455*sin(a), -.03+.475*cos(a), .06), (.35*sin(a), .35*cos(a), 1), .105, P, start=90*i, h=1.5, **X) for i, a in enumerate((78, 104, 130, 155))]
    return k

# ================================================================ gate doors
BR = dict(C="#b08d3f", G="#5b431a", D="#c09c4b", E="#d0ae5e", F="#94742f")
def door_red_studs():
    P = BR; z = .29; xi, xo, yt = .94, 1.20, 2.78                 # clear opening, outer edge and top of the frame
    wood = [grp("jamb", [bx("post", xi, xo, 0, yt, -z, z, LAC, .05), bx("groove", xi+.07, xo-.07, .52, 2.18, z-.022, z+.1, LAC_D, mode="sub"), bx("groove_b", xi+.07, xo-.07, .52, 2.18, -z-.1, -z+.022, LAC_D, mode="sub"), bx("reveal", xi-.045, xi+.02, .0, 2.35, .02, z-.05, LAC_D, .1)], mirror="x"),
            bx("head", -xo-.10, xo+.10, 2.60, yt+.04, -z-.03, z+.03, LAC, .06), bx("head_line", -2, 2, 2.645, 2.665, -1, 1, LAC_D, mode="seam", blend=.008),
            bx("lintel", -xi-.02, xi+.02, 2.30, 2.61, .0, z-.03, LAC, .04), bx("lintel_field", -xi+.07, xi-.07, 2.355, 2.555, z-.055, z+.2, LAC_D, mode="sub"), bx("lintel_back", -xi-.02, xi+.02, 2.42, 2.61, -z+.05, -.115, LAC, .05),
            bx("threshold", -xi-.02, xi+.02, 0, .235, .005, .155, LAC, .08), bx("threshold_cap", -xi-.02, xi+.02, .22, .255, -.0, .17, LAC_D, .3)]
    # door clasps on the lintel
    cl = grp("clasps", [S("polygon", "peg", [0, 2.455, z-.03], [.205, .15, .205], LAC, points=6, axis="z", round=.05)], repeat=None); cl.pop("repeat"); xs = [.21, .63]
    wood += [grp(f"clasp{i}", cl["children"], at=[x, 0, 0], mirror="x") for i, x in enumerate(xs)]
    gilt = [grp(f"clasp{i}", [grp("ring", [S("polygon", "o", [0, 2.455, z+.020], [.222, .040, .222], P["D"], points=6, axis="z"), S("polygon", "i", [0, 2.455, z+.05], [.172, .10, .172], P["D"], points=6, axis="z", mode="sub")]), ball("boss", [0, 2.455, z+.048], [.062, .062, .045], P["E"]), ball("petal", [0, 2.455, z+.045], [.050, .052, .030], P["C"], repeat=rad(6, .050, "z"))], at=[x, 0, 0], mirror="x") for i, x in enumerate(xs)]
    stone = [grp("block", [bx("base", xi-.10, xo+.05, 0, .30, -z-.05, z+.10, GRAN, .06), bx("panel", xi-.05, xo, .06, .22, z+.075, z+.3, GRAN_D, mode="sub"), bx("plinth", xi-.12, xo+.07, 0, .06, -z-.07, z+.12, GRAN, .1), ball("flower", [xi+.105, .14, z+.075], [.19, .10, .05], "#a19e95"), bx("leaf_way", 0, xi-.012, -.1, .62, -.125, -.0, GRAN_D, mode="sub")], mirror="x")]
    zf, zb, xl = -.012, -.105, xi-.018                       # faces and outer edge of a leaf
    sc = .275; my, mx = 1.24, .165; py, px = .235, .165
    def leaf():               # the right hand leaf (+x)
        w = [bx("leaf", .004, xl, .03, 2.40, zb, zf, LAC, .02), *[bx(f"plank{i}", x-.002, x+.002, -1, 3, zf-.02, zf+.02, LAC_D, mode="seam", blend=.006) for i, x in enumerate((.247, .4125, .5775, .7425))],
             grp("ledges", [bx("ledge", .06, xl-.05, -.05, .05, zb-.045, zb+.01, LAC_D, .1)], at=[0, 1.24, 0], repeat=lin(1, 4, 1, 0, .60, 0)), cyl("pivot", [xl-.035, 1.215, (zf+zb)/2], .034, 2.46, LAC_D)]
        b = [grp("studs", [ball("dome", [0, 0, .005], [.088, .088, .115], P["D"], repeat=lin(5, 9, 1, px, py, 0)), cyl("collar", [0, 0, .006], .053, .024, P["F"], axis="z", round=.3, repeat=lin(5, 9, 1, px, py, 0))], at=[mx+2*px, my, zf]),
             grp("Mask", [cyl("plate", [0, 0, -.02], .60, .14, P["F"], axis="z", round=.25), cyl("bead", [0, 0, .06], .035, .05, P["E"], axis="z", round=.6, repeat=rad(20, .54, "y")), grp("face", mask(P, curls=False)+[ball(f"curl{i}", R([.455*sin(a), -.03+.475*cos(a), .07]), [.17, .17, .17], P["D"], **X) for i, a in enumerate((76, 101, 126, 151))], size=.92, at=[0, .0, .03])], at=[mx, my, zf], size=sc),
             grp("corner_low", [bx("strap", .012, .30, -.05, .05, zf-.01, zf+.012, P["C"], .1), cyl("end", [.30, 0, zf+.001], .05, .022, P["C"], axis="z", round=.1)], at=[0, .175, 0]) if 0 else bx("edge", .010, xl-.01, 2.255, 2.29, zf-.01, zf+.010, P["C"], .2),
             bx("edge_low", .010, xl-.01, .262, .290, zf-.01, zf+.010, P["C"], .2), grp("nails", [ball("nail", [0, 0, 0], [.036, .036, .03], P["C"], repeat=lin(5, 4, 1, px, .60, 0))], at=[mx+2*px, my, zb-.045])]
        rr = .098; yr = my-.315*sc*.92-rr+.012; zr = zf+.335*sc*.92; a = np.linspace(0, 360, 17); ringp = [(mx+rr*sin(q), yr+rr*cos(q), zr, .0145+.002*(1-cos(q))/2) for q in a]
        g = [spl("ring", ringp, P["E"]), *[ball(f"knuckle{i}", R([mx+rr*sin(q), yr+rr*cos(q), zr]), [.042]*3, P["D"]) for i, q in enumerate((120, 180, 240))]]
        return w, b, g, [mx, yr+rr, zr]
    w, b, g, pv = leaf(); neg = lambda v: [-v[0], *v[1:]]; pz = (zf+zb)/2
    parts = {"right": {"layers": ["Wood_right", "Brass_right"], "joint": "hinge", "pivot": R([xl-.035, 0, pz]), "axis": [0, 1, 0]}, "left": {"layers": ["Wood_left", "Brass_left"], "joint": "hinge", "pivot": R([-xl+.035, 0, pz]), "axis": [0, 1, 0]},
             "ring_right": {"layers": ["Brass_ring_right"], "joint": "hinge", "pivot": R(pv), "axis": [1, 0, 0], "on": "right"}, "ring_left": {"layers": ["Brass_ring_left"], "joint": "hinge", "pivot": R(neg(pv)), "axis": [1, 0, 0], "on": "left"}}
    lac = lambda: M("lumber", finish=["lacquered"]); bra = lambda: M("brass")
    about = ("Palace gate in red lacquer, 2.6 m wide, 2.8 m high, .58 deep. Fixed: two posts with a sunk line under an overhanging head, a lintel with a sunk field and four hexagonal door clasps rimmed in brass, a high threshold, granite pivot blocks under the posts. Two leaves of five boards, hung on wooden pivots behind threshold and lintel, open inwards (-z); each has nine rows of five domed studs (one, repeated), ledges with nails on the back "
             "and a lion mask on a beaded plate that holds a ring in its teeth. The right leaf is built and mirrored; leaves and rings are parts.")
    def m(k):       # the mask is symmetric (its shapes carry their own mirror): only its place changes
        return [{**q, "at": [-q["at"][0], *q["at"][1:]]} if q["name"] == "Mask" else flipx([q])[0] for q in k]
    return about, tags("door", ["red gate", "palace door", "studded door", "chinese door", "temple gate", "double door"], "opening", {"Wood": lac(), "Brass": bra(), "Stone": M("granite", finish=["carved"]), "Wood_right": lac(), "Brass_right": M("brass", hollow=True), "Brass_ring_right": bra(), "Wood_left": lac(), "Brass_left": M("brass", hollow=True), "Brass_ring_left": bra()},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [2.16, 2.68]}, parts=parts, setting=["palace", "temple"]), \
        [L("Wood", wood, .3), L("Brass", gilt, .32, .8), L("Stone", stone, .85), L("Wood_right", w, .3), L("Brass_right", b, .32, .8), L("Brass_ring_right", g, .3, .8), L("Wood_left", m(w), .3), L("Brass_left", m(b), .32, .8), L("Brass_ring_left", m(g), .3, .8)]

# ================================================================ drum stone
MS = dict(C="#b3afa4", G="#6f6b61", D="#bdb9ae", E="#c8c4ba", F="#908c81")
def drumstone():
    P = MS; C, G, D, E = P["C"], P["G"], P["D"], P["E"]; W, Dp, H = .52, .44, .34; Rd, T, cy = .245, .15, .60
    prof = [(Rd-.022, -T), (Rd-.004, -T+.012), (Rd+.006, -T+.05), (Rd+.020, -T*.35), (Rd+.024, 0), (Rd+.020, T*.35), (Rd+.006, T-.05), (Rd-.004, T-.012), (Rd-.022, T)]
    drum = [grp("barrel", [lathe("drum", [0, 0, 0], [list(q) for q in prof], C)], rotate=[90, 0, 0]), *[grp(f"face_cut{s}", [cyl("field", [0, 0, s*(T+.05)], Rd-.052, .128, P["F"], axis="z")], mode="sub") for s in (1, -1)],
            ball("stud", [0, 0, T-.036], [.034, .034, .030], E, repeat=rad(30, Rd+.010, "z"), mirror="z") if 0 else grp("studs", [ball("stud", [0, 0, T-.036], [.036, .036, .034], E, repeat=rad(28, Rd+.008, "z"))], mirror="z"),
            grp("hoop", [cyl("line", [0, 0, 0], 1, .008, G, axis="z")], at=[0, 0, 0], mode="seam", blend=.004) if 0 else None,
            grp("lines", [cyl("line", [0, 0, T-.068], Rd+.03, .006, G, axis="z")], mirror="z", mode="seam", blend=.007)]
    drum = [q for q in drum if q]
    face = grp("Lion_face", mask(P), at=[0, -.012, T-.030], size=.335)
    # the other side: a whirl of clouds round a boss
    whirl = [ball("boss", [0, 0, 0], [.090, .090, .05], E)]
    for i in range(6): whirl.append(grp(f"w{i}", scroll("s", .112, .012, .046, 1, 200, [(.090, -.030), (.040, -.045), (.0, -.02)], P, z=0, th=.05), rotate=[0, 0, 60*i]))
    back = grp("Whirl", whirl, at=[0, 0, -T+.012], rotate=[0, 180, 0])
    # clouds on the rim, between the rows of studs
    rim = [grp(f"rim{i}", [grp("c", [cloud("c", 0, 0, .30, P, t, tail=False)], at=[0, 0, Rd+.004], rotate=[0, 0, 90])], rotate=euler(rot([0, 90, 0]) @ rot([-a, 0, 0]))) for i, (a, t) in enumerate(((8, 0), (48, 0), (132, 0), (172, 0)))]
    # cradle: big scrolls on both sides carry the drum
    cr = [bx("saddle", -.20, .20, H-.02, H+.10, -.125, .125, C, .1), grp("scrolls", [cyl("roll", [.208, H+.066, 0], .070, .27, D, axis="z", round=.08), *[spl(f"spiral{s}", [(.208+.064*(1-.082*i)*cos(120-52*i), H+.066+.064*(1-.082*i)*sin(120-52*i), s*.137, .0105) for i in range(10)], G, 0, mode="sub") for s in (1, -1)],
                                                                                        ], mirror="x"), grp("leaf", [ball("leaf", [.150, H+.040, .125], [.10, .07, .05], E, rotate=[0, 0, 25])], mirror="xz")]
    s_ = lambda n, pts, c=C, b=.04, **k: spl(n, pts, c, b, **k)       # a crouching lion, its head from the big one
    cub = grp("Lion_on_top", [ball("rump", [0, .20, -.30], [.62, .54, .54], C), s_("torso", [(0, .22, -.26, .24), (0, .30, .05, .25), (0, .46, .16, .21)]), ball("haunch", [.29, .13, -.24], [.28, .50, .54], C, blend=.02, **X), s_("foreleg", [(.23, .28, .06, .14), (.31, .10, .16, .11), (.30, .02, .34, .095)], b=.02, **X),
                              *[grp("paws", paw("p", .30, -.08, .38, P, w=.25, claw=False)["children"], at=[.30, -.08, .38], mirror="x")], *[ball(f"spine{i}", [0, y, z], [.15, .13, .16], D) for i, (y, z) in enumerate(((.50, -.12), (.465, -.28), (.37, -.43)))],
                              *lock("tail", [(0, .10, -.54), (0, .28, -.66), (0, .50, -.62), (0, .72, -.54)], .10, P, side=(0, 0, -1)), *lock("tail_b", [(.08, .08, -.50), (.18, .22, -.58), (.20, .40, -.54), (.16, .54, -.50)], .07, P, line=False, **X),
                              grp("Head", drop(lion_head(P), "pit", "wrinkle", "tooth_low"), at=[0, .68, .22], rotate=[6, 0, 0], size=.95)], at=[0, cy+Rd+.018, -.005], size=.27)
    out = [pedestal(W, Dp, H, P, fw=.78, petals=5), *cr, grp("Drum", drum+[face, back]+rim, at=[0, cy, 0]), cub, floor(C, 4)]
    about = ("Carved from one block of pale stone, 1.2 m high; it stands beside a door, one on each side (build one, place it twice). Base: a small sumeru pedestal with cut cloud legs, lotus petals round a waist and a carved cloth that hangs a corner over each side. On it a drum on its edge, bulging like a barrel, held between two rolled scrolls: a row of studs along each skin (one, repeated), clouds on the rim, "
             "a lion face in high relief on the front (+z), a whirl of six clouds on the back, and a small crouching lion on top.")
    return about, tags("drum_stone", ["door stone", "menzhen", "stone drum", "gate pier stone", "door guardian", "stone lion"], "ground", {"Stone": M("limestone", finish=["carved"])}, setting=["home", "town"], depicts="lion"), [L("Stone", out, .8)]

# ================================================================ moon gate
def moon_gate():
    XE, W, H0, HU = 2.25, 1.90, 2.64, .66; ph = 2*math.degrees(math.atan(HU/W)); Rc = W/(2*sin(ph)); yc = H0+HU-Rc            # the wave: a convex arc and two hollow ones, equal radius, tangent at W/2
    xm = W/2; cy, ri, ro = 1.02, 1.12, 1.30; GS, GD, GL_ = "#8b8d89", "#5f625f", "#9a9c97"
    def under(n, off, d, c, y0=2.0, xe=XE, **k):       # everything under the wave line moved out by off, d thick
        s = Rc-off
        return grp(n, [grp("mid", [bx("b", -xm-.0, xm+.0, y0, H0+HU+.4, -d/2, d/2, c), cyl("arc", [0, yc, 0], Rc+off, d+1, c, axis="z", mode="intersect")]), grp("side", [bx("b", xm-.03, xe, y0, H0+HU/2+off+.05, -d/2, d/2, c), cyl("hollow", [W, H0+Rc, 0], s, d+1, c, axis="z", mode="sub"), bx("flat", W, 4, H0+off, 6, -2, 2, c, mode="sub")], mirror="x")], **k)
    hole = lambda c, r=ro-.03: grp("moon", [cyl("moon", [0, cy, 0], r, 3, c, axis="z"), bx("low", -.80, .80, -.2, .6, -1.5, 1.5, c)], mode="sub")
    wx, wy = 1.675, 1.50
    def win(n, g, d, c, **k): return grp(n, [box("a", [0, 0, 0], [2*(.285+g), 2*(.185+g), d], c), box("b", [0, 0, 0], [2*(.185+g), 2*(.285+g), d], c)], at=[wx, wy, 0], mirror="x", **k)
    def holes(c): return [hole(c), win("windows", .02, 3, c, mode="sub")]
    plaster = [bx("panel", -XE, XE, .60, 2.10, -.19, .19, PLAST), under("hump", -.10, .38, PLAST), *holes(PLAST)]
    brick = [grp("laid", [n3.brickwork("plinth", -XE, XE, .30, .66, .42, tone=False, ch=.12), bx("sill", -XE, XE, .66, .72, -.225, .225, "#626564", .1), hole(BRICK)]),
             grp("frieze", [under("f", -.07, .44, BRICK, 2.3), under("low", -.19, 1, BRICK, 1, 3, mode="sub")]), grp("corbel", [under("f", 0, .50, "#7b7d7a", 2.3), under("low", -.072, 1.2, "#7b7d7a", 1, 3, mode="sub")])]
    foot = [grp("foot", [n3.blocks("foot", -XE, XE, 0, .30, .48, lens=(.75, .6, .9, .9, .6, .75)), hole(GRAN)])]
    # moon ring of grey stone with fret feet
    k = [cyl("ring", [0, cy, 0], ro, .50, GS, axis="z"), cyl("bead", [0, cy, 0], ro-.045, .54, GL_, axis="z", round=.02), cyl("face", [0, cy, 0], ri+.055, .60, GS, axis="z", mode="sub"), cyl("face2", [0, cy, 0], ri+.06, .50, GS, axis="z"), bx("above", -3, 3, 0, 4, -1, 1, GS, mode="intersect")]
    jt = [box(f"joint{i}", [0, cy, 0], [.006, 4, 2], GD, rotate=[0, 0, a], mode="seam", blend=.008) for i, a in enumerate((11, 33.7, 56.3, 78.8, 101.3, 123.7, 146.3, 169))]
    sq = []; x0, y0, q = .985, .225, .150; pts = [(-q, -q), (-q, q), (q, q), (q, -q*.95), (-q*.42, -q*.95), (-q*.42, q*.42), (q*.42, q*.42), (q*.42, -q*.38), (0, -q*.38)]
    for i in range(1, len(pts)-1): (a, b), (c, d) = pts[i], pts[i+1]; sq.append(bx(f"f{i}", x0+min(a, c)-.021, x0+max(a, c)+.021, y0+min(b, d)-.021, y0+max(b, d)+.021, .28, .325, GL_, .1))
    ft = grp("feet", [bx("block", .72, 1.24, 0, .48, -.300, .300, GS, .03), box("chamfer", [.72, .48, 0], [.14, .14, 1], GS, mode="sub", rotate=[0, 0, 45]), grp("fret", sq, mirror="z")], mirror="x")
    stone = [grp("Moon", [*k, *jt, cyl("way", [0, cy, 0], ri, 3, GS, axis="z", mode="sub"), bx("way_low", -.74, .74, -.1, .50, -2, 2, GS, mode="sub"), ft]),
             grp("Window_frames", [win("o", .075, .47, GS), win("i", .0, 2, GS, mode="sub")]),
             grp("Plaque", [bx("frame", -.36, .36, 2.52, 2.86, .15, .235, GL_, .06), bx("field", -.315, .315, 2.565, 2.815, .215, .4, GD, mode="sub"), ball("cloud", [0, 2.69, .20], [.13, .13, .07], GL_), *[ball(f"cl{i}", [x, y, .20], R([d, d*.8, .06]), GL_, mirror="x") for i, (x, y, d) in enumerate(((.10, 2.675, .12), (.18, 2.70, .10), (.25, 2.675, .08)))]])]
    # lattice: diagonal bars woven in a frame shape
    lat = grp("Lattice", [grp("bars", [box("d", [0, 0, 0], [.030, 1, .07], GRN)], rotate=[0, 0, 45]) if 0 else grp("d1", [box("bar", [0, 0, 0], [.030, 1.0, .080], GRN, repeat=lin(5, 1, 1, .128, 0, 0))], rotate=[0, 0, 45]), grp("d2", [box("bar", [0, 0, 0], [.030, 1.0, .070], "#356b54", repeat=lin(5, 1, 1, .128, 0, 0))], rotate=[0, 0, -45]),
                           cyl("rose", [0, 0, 0], .085, .10, GRN, axis="z", round=.1), cyl("rose_hole", [0, 0, 0], .050, 1, GRN, axis="z", mode="sub"), grp("keep", [box("a", [0, 0, 0], [.61, .41, 1], GRN), box("b", [0, 0, 0], [.41, .61, 1], GRN)], mode="intersect")], at=[wx, wy, 0], mirror="x")
    # tile cap: one bay of tile along the wave, front and back
    C, C2, C3 = GRN, "#2f5f4a", "#579a7c"; hd, rise = .36, .19; ang = math.degrees(math.atan2(rise, hd)); sl = math.hypot(rise, hd)
    def wave(x):
        x = abs(x); return (yc+math.sqrt(Rc**2-x*x), -math.degrees(math.asin(x/Rc))) if x < xm else (H0+Rc-math.sqrt(Rc**2-(W-x)**2), -math.degrees(math.asin((W-x)/Rc))) if x < W else (H0, 0.)
    xs = np.linspace(0, XE, 400); ln = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff([wave(x)[0] for x in xs])))]; n = 12; p = ln[-1]/(n+.5)
    tile = []
    for i in range(n+1):
        x = float(np.interp(p*i, ln, xs)); y, t = wave(x)
        kids = [box("pan", [0, rise/2, hd/2], [p+.05, .06, sl], C2, rotate=[ang, 0, 0]), rod("roll", (0, rise+.035, 0), (0, .035, hd+.005), p*.30, C, .05), rod("collar", (0, .035+rise*.5, hd*.5), (0, .035+rise*.40, hd*.60), p*.35, C3, .2),
                cyl("disc", [0, .030, hd+.012], p*.38, .05, C, axis="z", round=.1), cyl("disc_in", [0, .030, hd+.034], p*.26, .02, C2, axis="z", mode="sub"), ball("disc_boss", [0, .030, hd+.024], [p*.30, p*.30, .03], C3)]
        tile.append(grp(f"t{i}", kids, at=R([x, y, 0]), rotate=R([0, 0, t]), mirror=None)); tile[-1].pop("mirror")
        if i < n+1:
            x = min(float(np.interp(p*(i+.5), ln, xs)), XE); y, t = wave(x); tile.append(grp(f"d{i}", [box("drip", [0, -.030, hd-.015], [p*.60, .07, .045], C), box("point", [0, -.062, hd-.015], [p*.424, p*.424, .045], C, rotate=[0, 0, 45]), ball("bud", [0, -.050, hd+.008], [p*.32, .06, .03], C3)], at=R([x, y, 0]), rotate=R([0, 0, t])))
    line = [(x, wave(x)[0], 0) for x in np.r_[np.linspace(-XE-.1, -W, 3), np.linspace(-W, W, 17)[1:-1], np.linspace(W, XE+.1, 3)]]
    up = lambda d: [(x, y+d, z) for x, y, z in line]
    cap = [grp("Tiles", [grp("half", tile)], mirror="xz"), band("fill", up(.03), .50, .10, C2, ax=2), band("ridge", up(rise+.02), .13, .10, C3, ax=2), spl("ridge_roll", [(*q, .065) for q in up(rise+.13)], C), box("ends", [0, 3, 0], [2*XE, 3, 3], C, mode="intersect")]
    about = ("A garden wall 4.5 m long (as long as one and a half walls), .4 thick, that rises in a wave from the kit's 3 m to 3.7 m over a round opening 2.24 m wide; you step through at floor level, 1.4 m wide there. Same section as wall_plaster_tiled: granite foot, grey brick plinth, white plaster, brick frieze and corbel, tile coping at the same height at the ends, flat and square at x +-2.25. "
             "The wave is one convex and two hollow arcs of equal radius, tangent. Cut: the round opening, two cross-shaped windows. Added: a moulded ring of grey stone with radial joints and square feet with a key fret, green glazed lattices, a plaque, and a green glazed cap of tile rolls, discs and drips that ride the wave (a quarter built, mirrored).")
    return about, tags("gate", ["moon gate", "round gate", "garden gate", "circular doorway", "chinese gate", "moon door"], "ground", {"Plaster": M("plaster"), "Brick": M("brick"), "Stone": M("granite"), "Stone_ring": M("granite", finish=["carved"]), "Tile_lattice": M("roof_tile", finish=["glazed"]), "Tile": M("roof_tile", finish=["glazed"])}, sockets=walls(XE), setting=["garden", "home", "palace"]), \
        [L("Plaster", plaster, .95), L("Brick", brick, .9), L("Stone", foot, .85), L("Stone_ring", stone, .8), L("Tile_lattice", [lat], .35), L("Tile", cap, .3)]

# ================================================================ caisson ceiling
def octa(n, a, y0, y1, c, **k):
    """Eight-sided plate, flat to flat 2a, flats towards x and z."""
    return grp(n, [bx("s", -a, a, y0, y1, -a, a, c), box("d", [0, (y0+y1)/2, 0], [2*a, y1-y0+.1, 2*a], c, rotate=[0, 45, 0], mode="intersect")], **k)
def oring(n, ao, ai, y0, y1, c, **k): return grp(n, [octa("o", ao, y0, y1, c), octa("i", ai, y0-.1, y1+.1, c, mode="sub")], **k)
def ceiling_caisson():
    RW, RD_, GI = "#8a3a2a", "#6a2a1f", "#c39a3c"; BLU, GRE, LINE = "#355f8c", "#3f7a62", "#ddd5c0"; tn = math.tan(math.radians(22.5))
    tiers = [(1.06, .15, .185, 5, 1.0), (.80, .42, .165, 4, .86), (.56, .67, .145, 3, .72)]           # apothem of the wall, foot, height, brackets a side, scale
    wood = [oring("frame", 1.20, 1.035, 0, .16, RW), oring("frame_step", 1.10, .985, .05, .15, RD_), oring("lid0", 1.17, 1.02, .15, .20, RD_)]; gilt = [oring("bead0", 1.155, 1.125, -.012, .05, GI), oring("bead0b", 1.00, .978, .085, .115, GI)]; brk, brk2 = [], []
    for i, (a, y, h, nb, s) in enumerate(tiers):
        an = tiers[i+1][0] if i < 2 else .37
        wood += [oring(f"wall{i}", a+.05, a, y-.01, y+h+.02, RD_), oring(f"plate{i}", a+.05, an-.005, y+h, y+h+.045, RW), oring(f"cornice{i}", an+.085, an-.03, y+h-.03, y+h+.075, RW), oring(f"stile{i}", an+.05, an, y+h+.04, y+h+.09, RD_)]
        gilt += [oring(f"bead{i+1}", an+.055, an+.028, y+h-.040, y+h, GI)]
        L_ = 2*a*tn; p = (L_-.05*s)/nb; z = s*.17
        # one bracket set: block, two arms along the wall, one arm out, small blocks; inward is -z
        c1, c2 = (BLU, GRE) if i % 2 else (GRE, BLU)
        def st(c1, c2): return [box("block", [0, .022*s/.9, -.045*s], R([.062*s, .044*s, .075*s]), c2, cone=.0), box("arm", [0, .068*s, -.030*s], R([.135*s, .038*s, .040*s]), c1, round=.2), box("arm_up", [0, .135*s, -.075*s], R([min(.19*s, p*.92), .036*s, .036*s]), c1, round=.2), box("out", [0, .098*s, -.065*s], R([.036*s, .052*s, .150*s]), c1, round=.15), box("tip", [0, .118*s, -.125*s], R([.055*s, .030*s, .040*s]), c2)]
        brk.append(grp(f"tier{i}", [grp("side", [{**q, "at": R([0, q["at"][1]+y, q["at"][2]]), "repeat": lin(nb, 1, 1, round(p, 4), 0, 0)} for q in st(c1, c2)])], repeat=rad(8, a)))
    a, y, h, *_ = tiers[-1]; yt = y+h+.045
    wood += [octa("back", .42, yt+.09, yt+.13, RW), cyl("dome", [0, yt+.05, 0], .37, .11, RD_), cyl("dome_cut", [0, yt+.0, 0], .325, .15, RD_, mode="sub")]
    gilt += [grp("rose_ring", [cyl("o", [0, yt+.02, 0], .335, .05, GI), cyl("i", [0, yt+.02, 0], .300, .1, GI, mode="sub")]), ball("petal", [0, yt+.075, 0], [.125, .075, .17], GI, repeat=rad(8, .205)), ball("petal_in", [0, yt+.058, 0], [.085, .070, .12], "#d3ad52", repeat=rad(8, .115)), ball("pearl", [0, yt+.035, 0], .15, "#dcbc6a"), cyl("pearl_ring", [0, yt+.075, 0], .095, .035, GI, round=.4)]
    # battens on the back, seen from above only
    rb = [bx("rib", -.03, .03, .335, .41, -1.085, -.86, TIMB, .06, repeat=lin(3, 1, 1, .27, 0, 0)), bx("rib2", -.03, .03, .62, .69, -.825, -.62, TIMB, .06, repeat=lin(2, 1, 1, .30, 0, 0)), bx("cross", -.03, .03, yt+.12, yt+.175, -.40, 0, TIMB, .06)]
    wood += [grp(f"ribs{j}", rb, rotate=[0, 45*j, 0]) for j in range(8)]
    about = ("Hangs in a ceiling, opening down (-y), lowest edge at y 0; look up into it. 2.4 m from flat to flat, a well of three eight-sided steps, each smaller and higher than the last. Mass: eight-sided frames, every one a plate minus a smaller plate. Repeats: each step has a wall with a row of painted bracket sets under its cornice, one set repeated along a side and the side repeated eight times (40, 32 and 24 sets). "
             "Thin gilt beads mark every edge; at the top a round sunk panel with a gilt lotus and pearl. The back is plain stepped timber with ribs.")
    lac = M("lumber", finish=["lacquered"])
    return about, tags("ceiling", ["caisson ceiling", "coffered ceiling", "octagonal ceiling", "zaojing", "ceiling dome", "temple ceiling"], "ceiling", {"Wood": lac, "Wood_brackets": M("lumber", finish=["painted"]), "Gilt": M("lumber", finish=["gilded"])}, setting=["temple", "palace"]), [L("Wood", wood, .5), L("Wood_brackets", brk, .55), L("Gilt", gilt, .35, .8)]

# ================================================================ writing
CH = "chinese/"
TYPES = {"lion_guardian": "props/statues", "statue_dragon": "props/statues", "door_red_studs": "architecture/doors", "drumstone": "architecture/doors", "moon_gate": "architecture/gates", "ceiling_caisson": "architecture/ceilings"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/CH/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/"c01.json", "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
