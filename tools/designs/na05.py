"""NA05: Native American small goods, Korean brush pot, Norse tools.  python tools/designs/na05.py [type ...]
Writes candidates/cNN.json (first free number; reuses the number it made before)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, view, curve, R
from he02 import smooth, spiral
from he05 import Skin


def tube(n, pts, r, c, **k):
    """pts (x, y, z) with radius r (number or list)."""
    return spl(n, [(*p, r[i] if isinstance(r, (list, tuple)) else r) for i, p in enumerate(pts)], c, **k)
def path(pts, step):
    c = curve(pts, 24); c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > 1e-7]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(3, int(s[-1]/step)+1))
    return np.column_stack([np.interp(t, s, c[:, i]) for i in range(3)])
def twist(n, pts, r, c, c2=None, pitch=None):
    """A two-strand twisted cord of outer radius about r along pts."""
    pitch = pitch or r*9; p = path(pts, pitch/6); out = []; u = None; s = 0
    strands = [[], []]
    for i, q in enumerate(p):
        d = p[min(i+1, len(p)-1)]-p[max(i-1, 0)]; d /= np.linalg.norm(d)
        if u is None: u = np.cross(d, [0.3, .5, .8])
        u = u-d*(u@d); u /= np.linalg.norm(u); v = np.cross(d, u)
        if i: s += np.linalg.norm(q-p[i-1])
        a = 2*math.pi*s/pitch
        for j in (0, 1): strands[j].append(q+(u*math.cos(a+j*math.pi)+v*math.sin(a+j*math.pi))*r*.34)
    for j, col in enumerate((c, c2 or c)):
        st = strands[j]
        for m, a in enumerate(range(0, len(st)-1, 40)):
            out.append(tube(f"{n}{j}_{m}", st[a:a+41], round(max(.0101, r*.72), 4), col))
    return grp(n, out)
def clipped(n, shapes, body, c):
    """`shapes` kept only inside `body` (a list of shapes): a painted / beaded patch standing on a surface."""
    return grp(n, shapes+[grp("skin", body, mode="intersect")])
def diamond(n, x, y, s, c, z=0, depth=.6, sx=1):
    return grp(n, [box("d", [0, 0, 0], [s*1.414, s*1.414, depth], c, rotate=[0, 0, 45])], at=[x, y, z]) if sx == 1 else box(n, [x, y, z], [s*1.414, s*1.414, depth], c, rotate=[0, 0, 45])
def bar(n, p, q, w, c, z=0, depth=.6, ext=0):
    """Flat strip from p to q in the x-y plane, extruded along z."""
    dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy)
    return box(n, [(p[0]+q[0])/2, (p[1]+q[1])/2, z], [w, l+ext, depth], c, rotate=[0, 0, round(-math.degrees(math.atan2(dx, dy)), 3)])
def tags(is_, aka, layers, mount="ground", scale=None, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
    if scale: t["scale"] = scale
    return t


# ================================================================ PART 1
def sash_beaded():
    BLUE, TAN, RED, CRM, NAVY, GOLD, FR = "#8fbcb8", "#b9966a", "#a8402d", "#e6dcc0", "#2f4560", "#c99a45", "#bd9a6c"
    AX, AZ, T = .27, .13, .022
    def shell(d, c, y0=0, y1=.92):
        return [cyl("o", [0, (y0+y1)/2, 0], 1, y1-y0, c) | {"size": [2*(AX+d), y1-y0, 2*(AZ+d)]},
                cyl("i", [0, (y0+y1)/2, 0], 1, y1-y0+.2, c) | {"size": [2*(AX-T), y1-y0+.2, 2*(AZ-T)], "mode": "sub"}]
    front = lambda c: box("front", [0, .5, .3], [1, 1.2, .6], c, mode="intersect")
    P = [(-.272, .838), (-.228, .775), (-.135, .655), (0, .475), (.095, .33), (.165, .215)]
    W = .112
    def band(pts, w, c, off=0):
        out = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
            out.append(bar(f"s{i}", (a[0]+nx*off, a[1]+ny*off), (b[0]+nx*off, b[1]+ny*off), w, c, z=.3, ext=.004 if i < len(pts)-2 else 0))
            if i: out.append(cyl(f"j{i}", [a[0]+nx*off, a[1]+ny*off, .3], w/2, .6, c, axis="z"))
        return out
    def along(pts, t):
        seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = t*sum(seg)
        for (a, b), l in zip(zip(pts, pts[1:]), seg):
            if d <= l: return a[0]+(b[0]-a[0])*d/l, a[1]+(b[1]-a[1])*d/l
            d -= l
        return pts[-1]
    out = []; cords = []
    for k, (side, d) in enumerate(((-1, 0), (1, .010))):
        pts = [(-side*x, y) for x, y in P]; d = .010-d if side < 0 else 0
        d = .010 if side < 0 else 0
        out.append(grp(f"strap{k}", band(pts, W, BLUE)+[grp("skin", shell(d, BLUE)+[front(BLUE)], mode="intersect")]))
        out.append(clipped(f"edge{k}", band(pts, .020, CRM, W/2-.012)+band(pts, .020, CRM, -W/2+.012), shell(d+.004, CRM)+[front(CRM)], CRM))
        dashes = [];
        for i in range(11):
            x, y = along(pts, (i+.5)/11); a, b = along(pts, max(0, i/11)), along(pts, (i+1)/11); ux, uy = b[0]-a[0], b[1]-a[1]; l = math.hypot(ux, uy); nx, ny = -uy/l, ux/l
            for j, o in enumerate((W/2-.012, -W/2+.012)):
                dashes.append(bar(f"tick{i}_{j}", (x+nx*o-ux/l*.012, y+ny*o-uy/l*.012), (x+nx*o+ux/l*.012, y+ny*o+uy/l*.012), .022, RED, z=.3))
        out.append(clipped(f"ticks{k}", dashes, shell(d+.006, RED)+[front(RED)], RED))
        big = [along(pts, t) for t in (.17, .80)]; small = [along(pts, t) for t in (.34, .94, .05)]
        out.append(clipped(f"big{k}", [diamond(f"b{i}", x, y, .058, NAVY, .3) for i, (x, y) in enumerate(big)], shell(d+.005, NAVY)+[front(NAVY)], NAVY))
        out.append(clipped(f"bigin{k}", [diamond(f"g{i}", x, y, .042, GOLD, .3) for i, (x, y) in enumerate(big)], shell(d+.008, GOLD)+[front(GOLD)], GOLD))
        out.append(clipped(f"reds{k}", [diamond(f"r{i}", x, y, .036, RED, .3) for i, (x, y) in enumerate(small)]+[diamond(f"c{i}", x, y, .018, RED, .3) for i, (x, y) in enumerate(big)], shell(d+.010, RED)+[front(RED)], RED))
        # fringe
        a, b = pts[-2], pts[-1]; ux, uy = b[0]-a[0], b[1]-a[1]; l = math.hypot(ux, uy); ux, uy = ux/l, uy/l; nx, ny = -uy, ux
        for i in range(7):
            o = (i-3)*.0165; x0, y0 = b[0]+nx*o-ux*.012, b[1]+ny*o-uy*.012
            z = (AZ+d-T/2)*math.sqrt(max(.05, 1-(x0/(AX))**2))
            x1 = x0+ux*.07+nx*o*.25; end = .002+.012*((i*3) % 4)/3
            cords.append(tube(f"fr{k}_{i}", [(x0, y0, z), (x1, y0-.075, z+.008), (x1+ux*.045+nx*o*.15, end+.009, z+.006)], .0092, FR))
    # collar behind: tan lining inside, beadwork outside
    back = lambda c: box("back", [0, .5, -.29], [1, 1.2, .6], c, mode="intersect")
    out.append(grp("collar", shell(0, TAN, .785, .90)+[back(TAN)]))
    out.append(clipped("collar_back", [box("b", [0, .842, -.3], [1, .115, .58], BLUE)], shell(.004, BLUE, .785, .90), BLUE))
    out.append(clipped("collar_edge", [box("t", [0, .892, -.29], [1, .016, .62], CRM), box("u", [0, .793, -.29], [1, .016, .62], CRM)], shell(.007, CRM, .785, .90), CRM))
    z = AZ+.010
    out.append(grp("rosette", [cyl("pad", [0, .475, z-.01], .072, .032, CRM, axis="z", round=.2), cyl("r1", [0, .475, z+.008], .058, .014, NAVY, axis="z", round=.3),
                               cyl("r2", [0, .475, z+.012], .046, .014, GOLD, axis="z", round=.3), cyl("r3", [0, .475, z+.016], .032, .014, BLUE, axis="z", round=.3), cyl("r4", [0, .475, z+.020], .017, .014, RED, axis="z", round=.4),
                               grp("beads", [ball("bead", [0, 0, 0], .014, RED)], at=[0, .475, z+.006], repeat=rad(16, .066, "z"))]))
    about = ("Mass: one curved cloth band on an elliptical cylinder: the back half is the collar (tan lining seen inside), two straps cross on the front. "
             "Added: beaded borders, diamonds, a round rosette over the crossing, seven fringe cords at each end. Symmetry: straps mirrored, one lying over the other.")
    return about, tags("sash", ["beaded sash", "bandolier", "belt", "regalia"], {"Cloth": {"material": "wool"}, "Leather_fringe": {"material": "leather"}}, mount="surface"), [
        L("Cloth", out, .75), L("Leather_fringe", cords, .85)]


def canteen_clay():
    CL, CL2, CORD, CORD2, CORK = "#ad5c39", "#8f472c", "#c3a06b", "#a5845a", "#a9824f"
    cy, r = .128, .118
    prof = [(0, 0), (.055, .002)]+[(r*math.cos(a), cy+r*.99*math.sin(a)) for a in np.linspace(math.radians(-66), math.radians(66), 12)]+[(.034, .248), (.030, .268), (.031, .285), (.040, .292), (.040, .302), (.022, .304)]
    body = lathe("body", [0, 0, 0], [R(p) for p in prof], CL)
    collar = lathe("ring", [0, .262, 0], [[.028, -.006], [.0385, -.002], [.0385, .004], [.028, .008]], CL2)
    lugs = grp("lug", [cyl("o", [.075, .228, 0], .028, .030, CL2, axis="z", round=.45), cyl("i", [.080, .232, 0], .0115, .1, CL2, axis="z", mode="sub")], mirror="x")
    cork = lathe("cork", [0, 0, 0], [[.019, .292], [.023, .302], [.027, .334], [.022, .337]], CORK)
    y = .0085
    left = [(-.082, .236, 0), (-.117, .222, .006), (-.135, .165, .012), (-.142, .095, .022), (-.162, .032, .034), (-.172, y, .065), (-.140, y, .103), (-.092, y, .095), (-.085, y, .040), (-.087, y, -.040), (-.070, y, -.095), (0, y, -.125)]
    cord = twist("sling", left+[(-x, yy, z) for x, yy, z in left[-2::-1]], .0078, CORD, CORD2, pitch=.055)
    knots = [ball("knot", [.092, .236, 0], [.026, .022, .024], CORD, mirror="x")]
    about = ("Mass: one turned round-bellied jar with a narrow neck and flared lip, a cork stopper, two pierced clay lugs. Added: a two-strand twisted cord from lug to lug, "
             "hanging in curves, looping out on the ground and passing behind the foot. Symmetry: mirrored in x.")
    return about, tags("canteen", ["clay canteen", "water bottle", "flask", "water jug"], {"Terracotta": {"material": "terracotta", "hollow": True}, "Cork": {"material": "cork"}, "Rope": {"material": "rope"}}, mount="ground"), [
        L("Terracotta", [body, collar, lugs], .65), L("Cork", [cork], .9), L("Rope", [cord]+knots, .9)]


def comb_bone():
    B1, B2, BD = "#e6d9b8", "#cdb582", "#9a7b4c"
    lens = ball("lens", [0, .235, 0], [.232, .34, .044], B1)
    plate = [box("root", [0, .178, 0], [.150, .050, .2], B1, round=.25), box("stem", [0, .235, 0], [.096, .12, .2], B1, round=.2, blend=.022), ball("lobe", [.036, .292, 0], [.078, .066, .2], B1, blend=.012, mirror="x"),
             ball("ear", [.062, .196, 0], [.040, .060, .2], B1, blend=.014, mirror="x"),
             cyl("waist", [.089, .242, 0], .030, .4, B1, axis="z", mode="sub", mirror="x", blend=.004), cyl("notch", [0, .334, 0], .016, .4, B1, axis="z", mode="sub", blend=.01),
             {**lens, "mode": "intersect", "blend": .012}]
    teeth = grp("Teeth", [lathe("tooth", [0, 0, 0], [[0, -.088], [.0030, -.084], [.0054, -.050], [.0068, .000], [.0068, .086]], B1)], at=[0, .088, 0], repeat=lin(9, 1, 1, .0164, 0, 0))
    s = Skin([lens], view([0, 0, 0]))
    def relief(n, p, r=.0105, h=.0042, c=B2):
        m = len(p); off = [h-r]*m; off[-1] = -r*.8
        return {**s.lay(n, p, r, off, c), "mirror": "xz"}
    carve = [relief("top_scroll", smooth([(.004, .236), (.010, .268), (.022, .294)], 3)[:-1]+spiral(.037, .292, .019, .005, 1.3, 150, -1, per=10)),
             relief("low_scroll", smooth([(.004, .236), (.014, .214), (.030, .197)], 3)[:-1]+spiral(.042, .207, .0175, .005, 1.25, 215, 1, per=10)),
             relief("sprig", smooth([(.010, .236), (.022, .248), (.030, .244), (.030, .234), (.022, .234)], 4), .0105, .0030),
             {**s.blob("heart", 0, .236, .000, [.022, .040, .012], B2), "mirror": "z"}]
    cuts = [{**s.cut("heart_cut", [(0, .224), (0, .236), (0, .248)], [.0045, .006, .0045], BD, -.008, mirror=None)},
            box("tooth_line", [0, .170, 0], [1, .008, 1], BD, mode="seam", blend=.0045), box("tooth_line2", [0, .186, 0], [1, .008, 1], BD, mode="seam", blend=.004),
            grp("ticks", [box("t", [0, 0, 0], [.0055, .022, 1], BD, rotate=[0, 0, 35])], at=[0, .178, 0], mode="seam", blend=.003, repeat=lin(9, 1, 1, .0164, 0, 0))]
    about = ("Mass: a thin bone plate that swells in the middle: square root, waisted stem, two rounded lobes with a notch between, two small ears. Cut: waists, a banded root with slanting ticks. "
             "Repeat: nine turned, tapering teeth. Added: raised rounded scrolls growing from a central drop, on both faces. Symmetry x and z.")
    return about, tags("comb", ["bone comb", "hair comb", "carved comb", "hair ornament"], {"Bone": {"material": "bone", "finish": ["polished"]}}, mount="held", scale=2), [
        L("Bone", [grp("plate", plate), teeth]+carve+cuts, .3)]


def bowl_wood():
    W1, IN, DK, LIP = "#a4562f", "#bb6c3d", "#6a2f18", "#c98550"
    outer = [(0, 0), (.062, .002), (.092, .008), (.125, .028), (.150, .055), (.166, .085), (.174, .115), (.175, .140), (.173, .158)]
    body = lathe("body", [0, 0, 0], [R(p) for p in outer], W1)
    cav = lathe("cavity", [0, 0, 0], [[0, .030], [.060, .034], [.100, .050], [.130, .078], [.149, .112], [.155, .140], [.157, .175]], IN, mode="sub")
    lip = lathe("lip", [0, 0, 0], [[.160, .152], [.175, .155], [.1755, .161], [.170, .168], [.160, .170]], LIP)
    def rr(y):
        for (r0, y0), (r1, y1) in zip(outer[1:], outer[2:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return .175
    def on(a, y, off=.001): q = rr(y)+off; return (q*math.sin(a), y, q*math.cos(a))
    cuts = []
    N = 6
    for k in range(N):
        a0 = 2*math.pi*k/N; span = 2*math.pi/N
        # a running wave with an eye-shaped scroll in each bay
        sp = spiral(0, 0, .031, .009, 1.2, 0, 1, per=12)
        cuts.append(tube(f"eye{k}", [on(a0+u/.17, .090+v*.95, .0032) for u, v in sp], .0068, DK, mode="sub"))
        for n, sg in (("up", 1), ("dn", -1)):
            pts = [on(a0+span*t, .090+sg*(.040*math.cos(math.pi*2*t)*.5+.020), .0040) for t in np.linspace(0, 1, 13)]
            cuts.append(tube(f"{n}{k}", pts, .0068, DK, mode="sub"))
        cuts.append(tube(f"mid{k}", [on(a0+span*t, .090, .0040) for t in (.36, .44, .5, .56, .64)], [.004, .0065, .0072, .0065, .004], DK, mode="sub"))
    lines = [grp(f"groove{i}", [cyl("o", [0, y, 0], rr(y)+.02, .0075, DK), cyl("i", [0, y, 0], rr(y)-.0032, .05, DK, mode="sub")], mode="sub") for i, y in enumerate((.040, .139))]
    about = ("Mass: one turned deep bowl, hollowed, with a pale rounded lip. Cut: a carved band between two turned grooves: six scrolls, each in a bay of two crossing waves. Symmetry: six-fold.")
    return about, tags("bowl", ["wooden bowl", "carved bowl", "food bowl", "dish"], {"Wood": {"material": "wood", "finish": ["polished"]}}, mount="surface"), [
        L("Wood", [body, lip, cav]+lines+cuts, .35)]


def bag_pipe():
    HIDE, HD, CRM, RED, BLUE, NAVY, BR, CORD = "#c6a371", "#a58353", "#e8ddc0", "#a5402c", "#4f93a3", "#2b4361", "#7a4a2a", "#96704a"
    def body(g, c):
        return [box("trunk", [0, .265, 0], [.150+g, .29+g, .062+g], c, round=.45), ball("belly", [0, .205, .002], [.162+g, .19+g, .080+g], c, blend=.04),
                box("foot", [0, .150, 0], [.164+g, .072+g, .044+g], c, round=.35, blend=.025)]
    neck = tube("neck", [(0, .37, 0), (.004, .42, 0), (.006, .462, 0)], [.050, .034, .023], HIDE, blend=.035)
    mouth = grp("mouth", [lathe("flare", [0, 0, 0], [[.023, .455], [.028, .475], [.046, .508], [.050, .522], [.040, .530]], HIDE),
                          grp("pleats", [cyl("p", [0, 0, 0], .011, .06, HD)], at=[0, .522, 0], mode="sub", repeat=rad(8, .052)), ball("hole", [0, .535, 0], [.05, .03, .05], HD, mode="sub")], at=[.007, 0, 0])
    creases = [tube(f"crease{i}", p, .0105, HD, mode="sub", blend=.006) for i, p in enumerate(([(-.012, .43, .030), (-.028, .385, .044), (-.040, .33, .044)], [(.022, .42, .032), (.026, .375, .045)]))]
    ties = [lathe(f"tie{i}", [.006, y, 0], [[.022, -.0065], [.031, -.003], [.031, .003], [.022, .0065]], BR) for i, y in enumerate((.452, .466))]
    loop = twist("loop", [(.030, .460, .008), (.072, .49, .006), (.118, .455, 0), (.132, .375, 0), (.118, .30, .004), (.096, .31, .006), (.094, .375, .008), (.072, .435, .012), (.030, .450, .016)], .0075, CORD)
    pz = lambda n, s, c, h: clipped(n, s, body(h, c), c)
    zig = lambda n, y, c, w=.013, a=.013: [bar(f"{n}{i}", (-.09+i*.030, y+(a if i % 2 else -a)), (-.09+(i+1)*.030, y+(-a if i % 2 else a)), w, c, z=.05, depth=.1, ext=.006) for i in range(6)]
    beads = [pz("panel", [box("p", [0, .186, .05], [.4, .118, .1], CRM)], CRM, .005),
             pz("lines", [box("t", [0, .246, .05], [.4, .012, .1], RED), box("b", [0, .127, .05], [.4, .012, .1], RED)], RED, .008),
             pz("zz", zig("u", .232, BLUE)+zig("l", .141, BLUE), BLUE, .009),
             pz("mid", [diamond("m", 0, .186, .050, NAVY, .05, .1)]+[diamond(f"s{i}", x, .188, .028, NAVY, .05, .1) for i, x in enumerate((-.052, .052))], NAVY, .009),
             pz("mid2", [diamond("m", 0, .186, .033, RED, .05, .1)]+[diamond(f"s{i}", x, .188, .013, CRM, .05, .1) for i, x in enumerate((-.052, .052))], RED, .012),
             pz("mid3", [diamond("m", 0, .186, .014, CRM, .05, .1)], CRM, .015)]
    fringe = []
    for i in range(9):
        x = -.068+i*.017; e = .001+.020*((i*5) % 3)/2
        fringe.append(tube(f"fr{i}", [(x, .128, 0), (x*1.18, .075, .008 if i % 2 else -.006), (x*1.33+.004*math.sin(i*2.3), e+.0085, 0)], .0086, HD))
    about = ("Mass: a soft long hide bag, pillowy, fullest low down, pinched to a tied neck with a pleated flaring mouth. Added: a beaded panel on the front (borders, zigzags, three diamonds), "
             "a twisted cord loop at the neck, nine fringe strands. Creases cut under the neck.")
    return about, tags("bag", ["pipe bag", "pouch", "fringed bag", "beaded bag"], {"Leather": {"material": "leather", "hollow": True}, "Leather_cord": {"material": "leather"}}, mount="ground"), [
        L("Leather", [*body(0, HIDE), neck, mouth, *creases, *beads, *fringe], .85), L("Leather_cord", ties+[loop], .8)]


def tray_winnowing():
    C1, C2, C3, RIM, TIE = "#c99c61", "#e3bd80", "#a67d48", "#b4844c", "#6d4a2a"
    R0, ZB, ZF, T = .205, -.050, .245, .024
    def outline(d, c, y=.1, h=.2, zf=ZF):
        r = R0+d
        return [cyl("arc", [0, y, ZB], r, h, c), box("run", [0, y, (ZB+zf)/2], [2*r, h, zf-ZB], c)]
    top = lambda z: .175-(z+.255)*(.175-.040)/(ZF+.255)
    ang = math.degrees(math.atan((.175-.040)/(ZF+.255))); a = math.radians(ang)
    clip = box("clip", [0, top(0)-.5*math.cos(a), -.5*math.sin(a)], [1.2, 1, 1.2], C1, rotate=[round(ang, 2), 0, 0], mode="intersect")
    wall = grp("wall", outline(0, C1)+[grp("in", outline(-T, C3, .122, .2, ZF+.1), mode="sub"), clip])
    def weave(n, dx, dz, c):
        return grp(n, [grp("lay", [box("q", [dx, .0215, dz], [.040, .012, .040], c, repeat=lin(9, 1, 9, .080, 0, .080))], rotate=[0, 45, 0]), grp("in", outline(-T+.004, c, .02, .1, ZF-.004), mode="intersect")])
    checks = [weave("w0", 0, 0, C2), weave("w1", .040, .040, C2)]
    slats = grp("staves", [box("s", [0, .07, 0], [.012, .2, .6], C3, mode="sub")], mode="sub")
    pts = [(R0-T/2, top(ZF)-.004, ZF)]+[(R0-T/2, top(z)-.004, z) for z in (.15, .05)]+[((R0-T/2)*math.cos(t), top(ZB-(R0-T/2)*math.sin(t))-.004, ZB-(R0-T/2)*math.sin(t)) for t in np.linspace(0, math.pi, 11)]+[(-R0+T/2, top(z)-.004, z) for z in (.05, .15, ZF)]
    rim = tube("rim", pts, .0175, RIM)
    front = tube("lip", [(-R0+.01, .016, ZF), (0, .016, ZF+.004), (R0-.01, .016, ZF)], .0155, RIM)
    feet = [ball("end", [R0-T/2, top(ZF)-.004, ZF], .036, TIE, mirror="x")]
    p = path(pts, .02); ties = []
    for i in range(3, len(p)-2, 4):
        d = p[i+1]-p[i-1]; d /= np.linalg.norm(d)
        ties.append(tube(f"tie{i}", [p[i]-d*.006, p[i]+d*.006], .0205, TIE))
    ribs = [tube(f"rib{i}", [((R0+.001)*math.sin(t), .006, ZB-(R0+.001)*math.cos(t)), ((R0+.001)*math.sin(t), top(ZB-R0*math.cos(t))-.01, ZB-(R0+.001)*math.cos(t))], .0105, C3) for i, t in enumerate(np.linspace(-1.45, 1.45, 9))]
    courses = [grp(f"course{i}", outline(.004, C2, y, .014, ZF-.02)+[grp("in", outline(-.004, C2, y, .1, ZF+.1), mode="sub"), {**clip, "at": [0, clip["at"][1]-.014, clip["at"][2]]}]) for i, y in enumerate((.022, .052, .082))]
    about = ("Mass: a scoop-shaped tray, round at the back and open flat at the front, its wall falling to nothing toward the mouth (cut by a tilted plane). Repeat: diagonal checker weave on the floor. "
             "Added: a round rim bound with ties, a front bar, upright ribs and woven courses outside.")
    return about, tags("tray", ["winnowing tray", "basket tray", "woven tray", "grain tray"], {"Wicker": {"material": "wicker"}}, mount="surface"), [
        L("Wicker", [wall, *checks, *courses, *ribs, rim, front, *ties, *feet], .8)]


def basket_shell_trim():
    ST, ST2, DK, IN, SH, SH2 = "#c89c5c", "#dbb674", "#8a6334", "#8f6c3e", "#f0ead9", "#dcd2bb"
    H = .245
    P = [(.110, 0), (.142, .018), (.165, .055), (.175, .100), (.173, .135), (.160, .180), (.142, .215), (.136, H)]
    def rr(y):
        for (r0, y0), (r1, y1) in zip(P, P[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return P[-1][0]
    n = 13; h = H/n; coils = []
    for i in range(n):
        y0 = i*h; a, b = rr(y0), rr(y0+h); m = rr(y0+h/2)
        coils.append(lathe(f"coil{i}", [0, 0, 0], [[a-.014, y0-.001], [a-.001, y0+.003], [m+.004, y0+h/2], [b-.001, y0+h-.003], [b-.014, y0+h+.001]], ST if i % 2 else ST2))
    core = lathe("core", [0, 0, 0], [[r-.012, y] for r, y in P], ST)
    cav = lathe("cavity", [0, 0, 0], [[0, .022], [.100, .026], [.140, .055], [.150, .100], [.147, .140], [.135, .180], [.119, .215], [.117, .30]], IN, mode="sub")
    def on(a, y, off): q = rr(y)+off; return (q*math.sin(a), y, q*math.cos(a))
    staves = [box("stake", [0, .12, 0], [.011, .4, .5], DK, mode="seam", blend=.0045, repeat=rad(18, .25))]
    shells = []
    for i in range(30):
        for n, a, y, ln, c in (("long", i*12, .101, .070, SH), ("short", i*12+6, .146, .046, SH2)):
            tilt = -math.degrees(math.atan((rr(y+.02)-rr(y-.02))/.04))
            shells.append(grp(f"{n}{i}", [ball("tusk", [0, y, rr(y)+.010], [.0125, ln, .0135], c, rotate=[-round(tilt, 1), 0, 0])], rotate=[0, a, 0]))
    cord = [lathe(f"band{i}", [0, y, 0], [[rr(y)-.004, -.006], [rr(y)+.0085, 0], [rr(y)-.004, .006]], DK) for i, y in enumerate((.133, .066))]
    rim = lathe("rim", [0, 0, 0], [[.134, .232], [.150, .236], [.155, .248], [.149, .261], [.134, .265]], ST2)
    wraps = grp("wraps", [box("w", [0, 0, 0], [.0075, .06, .06], DK, rotate=[0, 0, 28])], at=[0, .248, 0], mode="seam", blend=.0045, repeat=rad(34, .140))
    about = ("Mass: a round-bellied coiled basket, hollow, with a fat bound rim. Repeat: thirteen coil rings, 36 upright stakes crossing them, two staggered rows of white tusk shells round the belly between two cords, "
             "slanting wraps on the rim.")
    return about, tags("basket", ["shell basket", "woven basket", "gathering basket", "dentalium basket"], {"Wicker": {"material": "wicker", "hollow": True}, "Shell": {"material": "shell"}}), [
        L("Wicker", [core, *coils, *staves, *cord, grp("rimgrp", [rim, wraps]), cav], .85), L("Shell", shells, .35)]


def game_sticks():
    W1, W2, W3, DK = "#9c5f37", "#ab6c40", "#8d5330", "#43210f"
    H = .026
    def stick(n, p0, p1, prof, c, carve):
        dx, dz = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dx, dz); yaw = math.degrees(math.atan2(-dz, dx))
        outline = spl("o", [(t*l, H/2, 0, r) for t, r in prof], c)
        kids = [outline, box("slab", [l/2, H/2, 0], [l+.2, H, .2], c, round=.35, mode="intersect")]
        g = lambda nm, pts, r=.0105: tube(nm, [(x*l, H+.0055, z) for x, z in pts], r, DK, mode="sub")
        return grp(n, kids+carve(g, l), at=[p0[0], 0, p0[1]], rotate=[0, round(yaw, 2), 0])
    def ringcut(nm, x, a, b):
        return tube(nm, [(x+a*math.cos(t), H+.0055, b*math.sin(t)) for t in np.linspace(0, 2*math.pi, 17)], .0095, DK, mode="sub")
    def c0(g, l): return [ringcut("e0", .80*l, .045, .016), ringcut("e1", .62*l, .030, .010), g("a", [(.14, .012), (.30, -.008), (.46, .010)]), g("b", [(.18, -.014), (.30, -.022), (.40, -.010)]), g("n", [(.92, -.028), (.90, 0), (.92, .028)])]
    def c1(g, l): return [g("z0", [(x, .015 if i % 2 else -.015) for i, x in enumerate(np.linspace(.52, .90, 9))]), g("z1", [(x, -.015 if i % 2 else .015) for i, x in enumerate(np.linspace(.52, .90, 9))]), g("l0", [(.14, 0), (.30, 0), (.42, 0)])]
    def c2(g, l): return [ringcut("e0", .74*l, .032, .013)]+[g(f"v{i}", [(x-.035, -.024), (x, 0), (x-.035, .024)]) for i, x in enumerate((.90, .59, .52))]+[ringcut("end", .10*l, .016, .006)]
    sticks = [stick("paddle", (-.255, -.046), (.255, -.145), [(0, .026), (.12, .030), (.30, .024), (.55, .030), (.72, .042), (.90, .043), (1, .034)], W1, c0),
              stick("middle", (-.260, .000), (.215, -.010), [(0, .025), (.15, .027), (.35, .019), (.55, .028), (.80, .033), (1, .027)], W2, c1),
              stick("knife", (-.245, .046), (.200, .125), [(0, .022), (.10, .025), (.30, .015), (.55, .019), (.70, .031), (.85, .028), (1, .006)], W3, c2)]
    def die(n, at, yaw, c):
        s = .060
        pips = [cyl("p0", [0, s, 0], .0085, .018, DK, mode="sub"), ringcut_at("r", [0, s, 0], .019, "y"), ringcut_at("f", [0, s/2, s/2], .016, "z"), cyl("p1", [s/2, s*.68, .012], .0085, .018, DK, axis="x", mode="sub"), cyl("p2", [s/2, s*.32, -.012], .0085, .018, DK, axis="x", mode="sub")]
        return grp(n, [box("cube", [0, s/2, 0], [s, s, s], c, round=.18)]+pips, at=at, rotate=[0, yaw, 0])
    def ringcut_at(n, at, r, axis):
        return grp(n, [cyl("o", [0, 0, 0], r, .009, DK, axis=axis), cyl("i", [0, 0, 0], r-.006, .05, DK, axis=axis, mode="sub")], at=at, mode="sub")
    dice = [die("die0", [-.085, 0, .119], 14, W2), die("die1", [.005, 0, .134], -20, W1)]
    about = ("Mass: three flat throwing sticks of different outlines (paddle, waisted, pointed), fanned with their handle ends touching, and two cube dice. Cut: eyes, zigzags and chevrons on the sticks, "
             "pips and rings on the dice.")
    return about, tags("game_sticks", ["stick dice", "throwing sticks", "dice game", "gambling sticks"], {"Wood": {"material": "wood", "finish": ["polished"]}}, mount="surface", scale=2), [
        L("Wood", [grp("set", sticks+dice, rotate=[0, 104, 0])], .45)]


def mortar_stone():
    ST, IN, PS = "#9a9a93", "#85857f", "#a9a8a0"
    prof = [(0, 0), (.090, .002), (.100, .010), (.097, .034), (.083, .045), (.104, .065), (.128, .090), (.142, .120), (.148, .160), (.148, .200), (.146, .222), (.138, .229)]
    body = lathe("body", [0, 0, 0], [R(p) for p in prof], ST)
    cav = lathe("cavity", [0, 0, 0], [[0, .072], [.050, .076], [.085, .100], [.105, .140], [.112, .190], [.115, .220], [.122, .240]], IN, mode="sub")
    pestle = [tube("rod", [(-.028, .104, .005), (.075, .212, .012), (.185, .332, .020)], [.036, .034, .028], PS),
              ball("grind", [-.028, .106, .005], [.078, .072, .078], PS, blend=.022)]
    pits = [ball(f"pit{i}", [(.146 if y > .1 else .12)*math.sin(a), y, (.146 if y > .1 else .12)*math.cos(a)], .012, IN, mode="sub") for i, (a, y) in enumerate([(k*2.4, .085+(k % 7)*.019) for k in range(16)])]
    about = ("Mass: one turned stone mortar with thick walls on a low foot ring, deeply hollowed; a club-shaped pestle stands in it and leans on the rim. Small pits pecked in the stone.")
    return about, tags("mortar", ["mortar and pestle", "grinding bowl", "stone bowl", "grinder"], {"Stone": {"material": "granite"}, "Stone_pestle": {"material": "granite"}}, mount="surface",
                       parts={"pestle": {"layers": ["Stone_pestle"], "joint": "loose"}}), [L("Stone", [body, cav], .9), L("Stone_pestle", pestle, .8)]


def gorget_silver():
    AG, AG2, DK, CORD, CORD2 = "#bfc3c7", "#d4d7da", "#6f7378", "#8a5a37", "#6e4528"
    def cres(n, ro, ri, c, z, d, top=.25):
        return grp(n, [cyl("o", [0, .2, z], ro, d, c, axis="z", round=.15), cyl("i", [0, .255, z], ri, d+.1, c, axis="z", mode="sub"), box("top", [0, top+.5, z], [1, 1, 1], c, mode="sub")])
    plate = cres("plate", .2, .155, AG, 0, .018)
    rims = [grp("outer_rim", [cres("a", .2, .155, AG2, .007, .012), cyl("in", [0, .2, 0], .186, .2, AG2, axis="z", mode="sub")]),
            grp("inner_rim", [cres("a", .2, .155, AG2, .007, .012), cyl("keep", [0, .255, 0], .168, .2, AG2, axis="z", mode="intersect")])]
    def boss(n, x, y, r, dots):
        return grp(n, [cyl("disc", [0, 0, .012], r, .012, AG2, axis="z", round=.3), ball("dome", [0, 0, .014], [r*1.05, r*1.05, .022], AG), cyl("ring", [0, 0, .02], r*.68, .02, DK, axis="z", mode="seam", blend=.0045),
                       grp("dots", [ball("dot", [0, 0, 0], .0085, AG)], at=[0, 0, .018], repeat=rad(dots, r*.82, "z"))], at=[x, y, 0])
    bosses = [boss("mid", 0, .050, .036, 12), boss("left", -.118, .098, .024, 8), boss("right", .118, .098, .024, 8)]
    holes = [cyl("hole", [.173, .232, 0], .0085, .2, DK, axis="z", mode="sub", mirror="x")]
    half = [(.173, .232, .012), (.186, .252, .016), (.184, .280, 0), (.165, .338, 0), (.120, .386, 0), (.058, .413, 0), (0, .420, 0)]
    cord = [twist("cord", [(-x, y, z) for x, y, z in half]+half[-2::-1], .0095, CORD, CORD2, pitch=.045),
            grp("knot", [tube("w0", [(-.030, .418, 0), (.030, .421, 0)], .0145, CORD2), tube("t0", [(.022, .421, .008), (.040, .436, .010), (.062, .442, .008)], .0062, CORD), tube("t1", [(-.022, .421, .008), (-.034, .402, .010), (-.040, .384, .008)], .0062, CORD),
                         grp("turns", [ball("turn", [0, 0, 0], [.012, .032, .032], CORD)], at=[0, .420, 0], repeat=lin(4, 1, 1, .014, 0, 0))]),
            tube("stitch", [(-.173, .232, -.012), (-.173, .232, .013)], .0085, CORD), tube("stitch2", [(.173, .232, -.012), (.173, .232, .013)], .0085, CORD),
            tube("t2", [(-.173, .234, .012), (-.186, .252, .014)], .007, CORD), tube("t3", [(.173, .234, .012), (.186, .252, .014)], .007, CORD)]
    about = ("Mass: a flat crescent plate with blunt horns. Added: raised rims along both edges, three domed bosses ringed with dots. Cut: two cord holes. A twisted leather cord arches from horn to horn with a knot at the top. Symmetry x.")
    return about, tags("gorget", ["silver gorget", "necklace", "breastplate ornament", "pendant"], {"Metal": {"material": "silver", "finish": ["polished"]}, "Leather": {"material": "leather"}}, mount="wall", scale=2), [
        L("Metal", [plate, *rims, *bosses, *holes], .3, .9), L("Leather", cord, .8)]


TYPES = {"sash_beaded": "native_american/props/clothing", "canteen_clay": "native_american/props/ceramics", "comb_bone": "native_american/props/household",
         "bowl_wood": "native_american/props/kitchen", "bag_pipe": "native_american/props/ceremonial", "tray_winnowing": "native_american/props/kitchen",
         "basket_shell_trim": "native_american/props/containers", "game_sticks": "native_american/props/household", "mortar_stone": "native_american/props/kitchen",
         "gorget_silver": "native_american/props/jewellery"}

def write(types, fns):
    memo = ROOT / "_scratch/na05/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in types:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(parents=True, exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = fns[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(f"{TYPES[t]}/{t}:{nums[t]}", end="  ")
    json.dump(nums, open(memo, "w"))

if __name__ == "__main__":
    try: import na05b; TYPES.update(na05b.TYPES); extra = na05b.FNS
    except ImportError: extra = {}
    write(sys.argv[1:] or TYPES, {**globals(), **extra})
