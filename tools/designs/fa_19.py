"""Batch FA19: dead tree, root tangle, twisted trunk, hollow log, rocks with roots, crystal cluster.
python tools/designs/fa_19.py [type ...]  writes candidates/cNN.json (same number again if this script wrote it)."""
import json, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fantasy_kit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
BARK, BARK_L, BARK_D, PALE, HOLE = "#6f5b47", "#7d6851", "#5a4837", "#c2a679", "#241b14"
ROCK, ROCK_L, ROCK_D, MOSS, FUNGUS = "#8a877c", "#9d9a8d", "#6c6a62", "#5f7a3c", "#c99b62"
CRY, CRY_L, CRY_T = "#c9d6da", "#f4fbff", "#e9d9b4"


def spl(n, pts, c, blend=0, **k):
    return {"name": n, "points": [[round(v, 4) for v in p[:3]] + [round(max(p[3], .012), 4)] for p in pts], "curvature": 1,
            "spline_behavior": "smooth", "color": c, "blend": blend, **k}


def cyl_pt(a, d, y, r):
    """Point at angle a (degrees), distance d from the y axis."""
    return [d*math.cos(math.radians(a)), y, d*math.sin(math.radians(a)), r]


def crook(pts, amp, r, ground=False):
    """A midpoint pushed aside in every span, alternating: crooked growth."""
    out = [list(pts[0])]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        l = math.dist(a[:3], b[:3]); m = [(x+y)/2 for x, y in zip(a, b)]
        for j in range(3): m[j] += r.uniform(.4, 1)*amp*l*(1 if (i+j) % 2 else -1)
        if ground: m[1] = max(m[1], m[3]*.6)
        out += [m, list(b)]
    return out


def plane(n, normal, dist, c, at=(0, 0, 0), s=1.5, **k):
    """Cuts away everything beyond the plane `dist` along `normal` from `at` (a big box, its -x face on the plane)."""
    l = math.sqrt(sum(v*v for v in normal)); x, y, z = (v/l for v in normal)
    return box(n, [at[i]+(x, y, z)[i]*(dist+s/2) for i in range(3)], [s, s, s], c,
               rotate=[0, round(-math.degrees(math.asin(z)), 2), round(math.degrees(math.atan2(y, x)), 2)], mode="sub", **k)


def snap(n, end, prev, r, c=PALE):
    """Splintered end: two crisp wedge cuts across the tip of a branch running prev -> end."""
    d = [e-p for e, p in zip(end, prev)]; l = math.sqrt(sum(v*v for v in d)); d = [v/l for v in d]
    side = [-d[2], 0, d[0]] if abs(d[1]) < .9 else [1, 0, 0]; sl = math.sqrt(sum(v*v for v in side)); side = [v/sl for v in side]
    return [plane(f"{n}_{i}", [d[j]+s*side[j]*1.5 for j in range(3)], r*.05, c, at=end, s=r*3.2) for i, s in enumerate((1, -1))]


def tree_dead():
    r = random.Random(4); wood, twigs = [], []
    # six strands, each one grown piece: root tip -> flare -> twisting trunk -> limb
    limbs = [  # angle, distance, height of three limb points
        [(8, .55, 2.00), (356, 1.05, 2.20), (12, 1.35, 2.85)], [(72, .34, 2.15), (90, .70, 2.60), (70, .70, 3.25)],
        [(150, .55, 1.95), (164, 1.05, 2.10), (152, 1.50, 2.55)], [(196, .32, 2.20), (178, .65, 2.75), (200, 1.00, 3.35)],
        [(262, .45, 1.90), (278, .80, 2.35), (256, 1.00, 2.95)], [(330, .40, 2.10), (314, .72, 2.50), (338, .62, 3.15)]]
    for i, lm in enumerate(limbs):
        a = i*60+10
        pts = [cyl_pt(a-38, 1.22+.15*r.random(), .02, .016), cyl_pt(a-22, .84, .075, .045), cyl_pt(a-34, .52, .10, .075),
               cyl_pt(a-18, .29, .33, .14), cyl_pt(a+8, .18, .72, .15), cyl_pt(a+48, .16, 1.15, .14), cyl_pt(a+88, .16, 1.55, .135)]
        (a1, d1, y1), (a2, d2, y2), (a3, d3, y3) = lm
        pts += [cyl_pt(a1, d1*.7, y1-.1, .115), cyl_pt(a2, d2*.85, y2, .075), cyl_pt(a3, d3, y3, .03)]
        bent = pts[:7]+crook(pts[6:], .2, r)[1:]
        wood.append(spl(f"strand{i}", bent, [BARK, BARK_L, BARK][i % 3], .03))
        k = pts[-2]; t = pts[-1]
        for j, (da, dd, dy) in enumerate(((35, .30, .28), (-42, .22, .48))):
            s = k if j else pts[-3]
            mid = cyl_pt(a2+da*.7, d2+dd*.35, s[1]+dy*.65, .045); end = cyl_pt(a2+da, d2+dd, s[1]+dy*.95+.1*r.random(), .013)
            twigs.append(spl(f"twig{i}_{j}", crook([s[:3]+[s[3]*.75], mid, end], .22, r), BARK, .035))
        m = bent[-2][:3]
        twigs.append(spl(f"spur{i}", [m+[.045], cyl_pt(a3+(25 if i % 2 else -25), d3+.2, m[1]+.04, .013)], BARK, .02))
        rt = pts[2]
        twigs.append(spl(f"rootfork{i}", [rt[:3]+[.06], cyl_pt(a-6, .80, .06, .035), cyl_pt(a-2+8*r.random(), 1.1, .016, .014)], BARK_D, .04))
    core = lathe("core", [0, .9, 0], [[.27, -.75], [.22, -.2], [.18, .5], [.1, .9]], BARK_D, )
    core["blend"] = .02
    stub = spl("stub", [[.05, 1.55, 0, .11], [.12, 1.9, .06, .08], [.09, 2.2, .08, .055]], BARK, .04)
    hollow = ball("hollow", [.03, .98, .37], [.19, .46, .36], HOLE, mode="sub", blend=.03, rotate=[0, 0, -12])
    return ("Dead tree. Mass: six twisting tapered strands, each root-trunk-limb in one spline, around a dark core; twigs blended at forks. Cut: hollow, splintered stub. Not symmetric.",
            [L("Wood", [core]+wood+[stub]+twigs+[hollow]+snap("stubcut", [.09, 2.2, .08], [.12, 1.9, .06], .055), .9)])


def trunk_twisted():
    r = random.Random(9); wood, roots, cuts = [], [], []
    spikes = []
    core = lathe("core", [0, 1.15, 0], [[.27, -1.0], [.21, -.4], [.19, .5], [.16, .95]], HOLE); wood.append(core)
    heights = [2.42, 2.15, 2.54, 1.98, 2.37, 2.58, 2.22]
    for i, h in enumerate(heights):
        a = i*360/7
        f = lambda y: a + 105*y
        pts = [cyl_pt(a-26, .92+.14*r.random(), .02, .018), cyl_pt(a-10, .62, .07, .055), cyl_pt(a-16, .42, .14, .085)]
        for y, d, rr in ((.45, .27, .12), (.85, .22, .115), (1.25, .20, .105), (1.65, .21, .10), (2.0, .25, .09)):
            if y < h-.2:
                pts.append(cyl_pt(f(y)+r.uniform(-8, 8), d+r.uniform(-.015, .02), y, rr))
        pts.append(cyl_pt(f(h), .31+r.uniform(-.02, .07), h, .05))
        wood.append(spl(f"strand{i}", pts, [BARK, BARK_L, BARK_D][i % 3], .022))
        tip, prev = pts[-1], pts[-2]
        spikes.append(spl(f"splinter{i}", [prev[:3]+[.06], [tip[0]*.84, h-.1, tip[2]*.84, .045], [tip[0]*.9+.03, h+r.uniform(.1, .18), tip[2]*.9, .012]], PALE if i % 2 else BARK_L, .012))
        cuts += snap(f"crown{i}", tip[:3], prev[:3], .06)
        ra = a+24
        roots.append(spl(f"root{i}", [cyl_pt(f(.5)+8, .2, .55, .07), cyl_pt(ra-6, .40, .13, .065), cyl_pt(ra+8, .62, .05, .04), cyl_pt(ra+r.uniform(-4, 14), .84, .016, .014)], BARK_D, .035))
    for i, (a, y0, y1) in enumerate(((35, .5, 1.5), (160, 1.0, 2.1), (285, .7, 1.8))):
        wood.append(spl(f"vine{i}", [cyl_pt(a, .28, y0, .03), cyl_pt(a+45, .30, (y0+y1)/2, .05), cyl_pt(a+90, .28, y1, .028)], BARK_L, .015))
    hollow = ball("hollow", [.02, 1.45, .28], [.13, .38, .26], HOLE, mode="sub", blend=.02, rotate=[0, 0, -20])
    return ("Twisted broken trunk. Mass: seven wound strands lightly blended (deep furrows) round a dark core, root flare. Cut: two wedge breaks per strand end (pale), a hollow. Not symmetric.",
            [L("Wood", wood+roots+[hollow]+cuts+spikes, .9)])


def root_tangle():
    w, f = [], []; r = random.Random(5)
    main = [
        # the knot on top: a loop, then the big legs arching out of it
        [(-.98, .02, .30, .018), (-.72, .20, .24, .06), (-.55, .66, .14, .095), (-.20, .80, .05, .11), (.02, 1.02, .10, .11), (.28, 1.14, .08, .105), (.40, .92, .04, .095), (.20, .74, .02, .09), (-.02, .84, -.06, .085), (-.20, 1.10, -.20, .055), (-.32, 1.38, -.22, .018)],
        [(.98, .02, .48, .018), (.72, .10, .36, .055), (.55, .52, .30, .09), (.30, .84, .16, .11), (-.02, .92, -.02, .10), (-.30, .72, -.20, .09), (-.55, .28, -.30, .07), (-.92, .02, -.48, .018)],
        [(.20, .02, .82, .018), (.10, .14, .60, .06), (.04, .55, .42, .085), (.10, .86, .14, .10), (.34, .82, -.16, .09), (.55, .50, -.34, .075), (.62, .10, -.55, .05), (.80, .02, -.76, .016)],
        [(-.55, .02, .78, .018), (-.42, .10, .54, .05), (-.40, .42, .34, .07), (-.22, .72, .12, .09), (.05, .66, -.18, .085), (-.05, .42, -.46, .065), (-.22, .03, -.62, .045), (-.14, .02, -.86, .015)],
        [(1.08, .02, -.14, .018), (.84, .14, -.08, .055), (.68, .44, .02, .075), (.42, .70, .00, .09), (.10, .80, -.02, .09)],
        [(.62, .02, .82, .016), (.52, .08, .58, .045), (.48, .40, .40, .065), (.30, .70, .22, .08)]]
    for i, p in enumerate(main):
        w.append(spl(f"root{i}", crook(p, .13, r, True), [BARK, BARK_L, BARK, BARK_D][i % 4], .03))
    forks = [
        [(-.60, .55, .16, .06), (-.80, .62, .22, .04), (-.96, .50, .30, .028), (-1.10, .56, .32, .013)],
        [(-.72, .20, .24, .05), (-.80, .08, .46, .035), (-.98, .02, .60, .013)],
        [(.58, .48, .30, .065), (.80, .52, .22, .04), (.88, .72, .14, .03), (1.04, .78, .12, .013)],
        [(.70, .11, .35, .045), (.74, .05, .60, .03), (.90, .02, .70, .013)],
        [(.05, .55, .42, .06), (-.14, .34, .60, .045), (-.14, .06, .72, .03), (-.30, .02, .92, .013)],
        [(-.45, .25, -.30, .05), (-.74, .20, -.20, .035), (-1.02, .02, -.12, .013)],
        [(.55, .45, -.34, .055), (.80, .34, -.40, .035), (1.00, .02, -.44, .013)],
        [(.20, 1.10, .08, .065), (.34, 1.28, .10, .035), (.54, 1.30, .12, .025), (.62, 1.46, .10, .013)],
        [(.34, 1.28, .10, .03), (.26, 1.45, .16, .013)],
        [(-.02, .98, .02, .06), (-.24, 1.08, .18, .035), (-.46, 1.04, .28, .013)],
        [(-.05, .42, -.46, .05), (.14, .26, -.62, .03), (.18, .02, -.80, .013)],
        [(.68, .44, .02, .045), (.92, .42, .18, .028), (1.10, .26, .24, .013)],
        [(-.40, .42, .34, .045), (-.68, .34, .48, .028), (-.72, .14, .62, .013)]]
    for i, p in enumerate(forks):
        f.append(spl(f"fork{i}", crook(p, .18, r, True), BARK if i % 2 else BARK_D, .025))
    loop = [(.08+.27*math.cos(math.radians(a)), 1.10+.25*math.sin(math.radians(a)), .10+.10*math.cos(math.radians(a+40)), .068) for a in range(215, -100, -45)]
    w.append(spl("loop", [(-.42, .66, .10, .07)]+loop+[(.52, .62, .22, .05)], BARK_L, .02))
    twist = [spl("twist0", [(-.55, .70, .18, .03), (-.25, .76, .12, .055), (0, 1.00, .00, .055), (.30, 1.18, .12, .05), (.45, .95, .06, .03)], BARK_L, .012),
             spl("twist1", [(.62, .50, .34, .028), (.35, .78, .10, .055), (.05, .98, .05, .05), (-.28, .78, -.24, .045), (-.50, .38, -.26, .025)], BARK_D, .012)]
    return ("Root tangle. Mass: six arching tapered roots knotted in a loop over a hollow, forks blended in. Cut: none, the hollow is the space under the arch. Not symmetric.",
            [L("Wood", w+twist+f, .9)])


def log_hollow():
    r = random.Random(21); H = 1.7; h = H/2
    bend = lambda x: .06*(1-(x/h)**2)                 # sideways, so the log still lies flat
    rad_ = lambda x: .315-.04*x/h                     # -x end thicker
    ay = lambda x: rad_(x)+.035
    xs = [-h-.06, -h*.5, 0, h*.5, h+.06]
    k = [spl("shell", [(x, ay(x), bend(x), rad_(x)-.012) for x in xs], BARK_D)]
    a = 0
    widths = [1.3, .7, 1.1, .8, 1.45, .9, .65, 1.25, .85]
    for i, w in enumerate(widths):
        a += (w+widths[i-1])/2*360/sum(widths); rr = .066*w; ph = r.uniform(0, 6.3); tw = r.uniform(8, 18)
        pts = []
        for x in xs:
            t = math.radians(a+tw*x/h+5*math.sin(3.5*x+ph)); d = rad_(x)-rr*.5
            pts.append((x, ay(x)+d*math.cos(t), bend(x)+d*math.sin(t), rr*(1.08-.14*x/h)))
        k.append(spl(f"strand{i}", pts, [BARK, BARK_L, BARK_D][i % 3], .012))
    k.append(spl("stub", [[.12, ay(.12)+.2, -.08, .14], [.34, ay(.3)+.44, -.15, .085], [.43, ay(.4)+.66, -.13, .055]], BARK, .08))
    k.append(spl("stub_fork", [[.34, ay(.3)+.44, -.15, .062], [.56, ay(.5)+.54, -.19, .03]], BARK, .035))
    k.append(spl("side_root", [[.42, .24, .24, .085], [.68, .14, .40, .055], [.90, .025, .50, .016]], BARK, .06))
    k.append(spl("bore", [(x*1.15, ay(x)-.018*x/h-.012, bend(x)+.022-.015*x/h, rad_(x)*(.70+.05*math.sin(4*x))) for x in xs], HOLE, mode="sub"))
    top = lambda x, z: [x, ay(x)+rad_(x)+.012, bend(x)+z]
    k.append(spl("crack", [top(x, z)+[w] for x, z, w in ((-h-.02, .03, .04), (-.58, -.025, .03), (-.40, .03, .027), (-.18, -.01, .02), (.02, .035, .012))], HOLE, mode="sub"))
    for side in (-1, 1):
        k.append(plane(f"end{side}", [side, .16, .12*side], h-.09, PALE, at=(0, ay(0), 0)))
    k += snap("stubcut", [.43, ay(.4)+.66, -.13], [.34, ay(.3)+.44, -.15], .058)
    k.append(box("ground", [0, -.5, 0], [4, 1, 3], BARK_D, mode="sub"))
    # torn ends: long tapering wedges standing on the wall
    for side, spec in ((-1, ((15, .30), (80, .14), (150, .20), (225, .10), (300, .24), (338, .12))), (1, ((40, .16), (105, .27), (190, .11), (262, .21), (325, .13)))):
        for i, (ang, ln) in enumerate(spec):
            x0 = side*(h-.2); ln2 = ln*.85+.15; d = rad_(side*h)*.84
            k.append(grp(f"splinter{side}_{i}", [box("wedge", [x0+side*ln2/2, d, 0], [.085, ln2, r.uniform(.17, .27)], [BARK_L, PALE, BARK][i % 3],
                         cone=.9, rotate=[0, 0, -90*side])], at=[0, ay(side*h), bend(side*h)], rotate=[ang, 0, 0]))
    def shelf(n, x, ang, d):
        """Half of the disc is inside the bark: flat top, curved underside."""
        t = math.radians(ang); R = rad_(x)+.012
        return lathe(n, [x, ay(x)+R*math.cos(t), bend(x)+R*math.sin(t)], [[0, -d*.34], [d*.55, -d*.27], [d*.90, -d*.12], [d, 0], [d*.97, d*.05]], FUNGUS)
    fungi = [shelf("shelf0", -.30, 74, .19), shelf("shelf1", -.16, 98, .155), shelf("shelf2", -.42, 108, .12), shelf("shelf3", -.22, 62, .10)]
    return ("Hollow log. Mass: nine wavy strands of different width on a bent tube, one end thicker; stub and side root. Cut: uneven bore, torn ends with long splinters, crack along the top. Four shelf fungi in one group. Not symmetric.",
            [L("Wood", k, .9), L("Fungus", fungi, .8)])


def rocks_roots():
    r = random.Random(31); rocks, solids = [], []
    ico = [v for a in (-1, 1) for b in (-1.618, 1.618) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    def spin(v, ang):
        for i, t in enumerate(ang):
            j, k = (i+1) % 3, (i+2) % 3; v = list(v); c, s_ = math.cos(t), math.sin(t)
            v[j], v[k] = c*v[j]-s_*v[k], s_*v[j]+c*v[k]
        return v
    def boulder(n, c, e, col, strata=False):
        kids = [box("mass", [0, 0, 0], [2.8*v for v in e], col)]; planes = []
        ang = [r.uniform(0, 6.3) for _ in range(3)]
        for i, d in enumerate(ico):
            v = [x+r.uniform(-.35, .35) for x in spin(d, ang)]; l = math.sqrt(sum(x*x for x in v)); nv = [x/l for x in v]
            if nv[1] < -.75: continue                 # underground anyway
            dist_ = math.sqrt(sum((x*h)**2 for x, h in zip(nv, e)))*r.uniform(.84, 1.03)
            kids.append(plane(f"cut{i}", nv, dist_, [col, ROCK_L, col, ROCK_D][i % 4], s=2.2, blend=.014)); planes.append((nv, dist_))
        if strata:
            kids.append(box("strata", [0, -e[1]*.15, 0], [3, e[1]*.6, 3], ROCK_D, rotate=[9, 0, -12], mode="seam", blend=.022))
        planes += [(tuple(s_*(a == j) for j in range(3)), 1.4*e[a]) for a in range(3) for s_ in (-1, 1)]
        solids.append((c, planes)); rocks.append(grp(n, kids, at=c))
    boulder("top", [-.06, .62, -.12], [.45, .52, .40], ROCK, True)
    boulder("left", [-.58, .26, .16], [.36, .33, .33], ROCK_L)
    boulder("right", [.55, .22, .06], [.34, .27, .37], ROCK)
    boulder("front", [-.10, .11, .48], [.21, .17, .19], ROCK_L)
    boulder("small", [.50, .08, .52], [.12, .11, .13], ROCK_D)
    def dist(p):
        return min(max(sum(n[i]*(p[i]-c[i]) for i in range(3))-d for n, d in pl) for c, pl in solids)
    def top(x, z):
        y = 1.8
        while y > 0 and dist([x, y, z]) > 0: y -= .004
        return y
    def drape(pts, into_ground=True):
        """Subdivide the path and put every point on the rocks or the ground, sunk by a third of its radius."""
        fine = []
        for a, b in zip(pts, pts[1:]):
            fine += [[a[i]+(b[i]-a[i])*t/3 for i in range(4)] for t in range(3)]
        fine.append(list(pts[-1]))
        for p in fine:
            want = p[3]*.67
            for _ in range(80):
                d = dist(p[:3])
                if p[1] < want: p[1] = want; d = dist(p[:3])
                if d >= want-.004 and (d <= want+.004 or p[1] <= want+.004): break
                g = [dist([p[j]+(.004 if j == i else 0) for j in range(3)])-d for i in range(3)]; l = math.sqrt(sum(v*v for v in g)) or 1
                for i in range(3): p[i] += g[i]/l*(want-d)*.6
        if into_ground: fine[-1][1] = 0
        return fine
    kx, kz = -.02, -.12; knot = [kx, top(kx, kz)+.05, kz, .095]
    def path(*xz):                                    # from the knot down; x, z, radius
        return [knot[:3]+[.08]]+[[x, top(x, z), z, w*.84 if w > .02 else w] for x, z, w in xz]
    mains = [drape(p) for p in (
        path((.14, .08, .085), (.22, .26, .072), (.18, .46, .052), (.26, .66, .030), (.22, .84, .013)),
        path((-.22, .02, .080), (-.40, .20, .064), (-.48, .42, .048), (-.66, .56, .030), (-.88, .60, .013)),
        path((.24, -.12, .082), (.44, -.02, .064), (.66, .16, .046), (.84, .30, .028), (.98, .44, .013)),
        path((.02, -.34, .075), (.20, -.50, .058), (.42, -.52, .036), (.66, -.60, .013)),
        path((-.24, -.24, .075), (-.46, -.20, .056), (-.74, -.16, .036), (-1.02, -.20, .013)))]
    roots = [spl(f"root{i}", p, [BARK, BARK_D, BARK_L][i % 3], .025) for i, p in enumerate(mains)]
    for i, (m, k, rest) in enumerate(((0, 2, ((.40, .40, .034), (.42, .64, .013))), (1, 2, ((-.30, .48, .030), (-.34, .74, .013))),
                                      (2, 3, ((.66, -.08, .024), (.90, -.14, .013))))):
        a = mains[m][3*k]
        p = drape([[*a[:3], a[3]*.7]]+[[x, top(x, z), z, w] for x, z, w in rest])
        roots.append(spl(f"fork{i}", p, BARK, .022))
    roots.append(spl("crown", [knot, [kx+.10, knot[1]+.09, kz-.02, .055], [kx+.14, knot[1]+.22, kz+.01, .013]], BARK, .04))
    ground = box("ground", [0, -.5, 0], [4, 1, 3], ROCK_D, mode="sub")
    return ("Rocks gripped by roots. Mass: five boulders of different size. Cut: about ten tilted facets each, two strata grooves. Roots: from a knot on top, draped on the computed rock faces into the ground, tapering to tips. Not symmetric.",
            [L("Stone", rocks+[ground], .85), L("Wood", roots+[ground | {"color": BARK_D}], .9)])


def crystal_cluster():
    r = random.Random(3); gems, rocks = [], []
    def gem(i, at, rad_, h, lean, az):
        col = [CRY, CRY_T, CRY][i % 3]; rise = math.radians(48)
        kids = [S("polygon", "shaft", [0, h/2, 0], [2*rad_, h, 2*rad_], col, points=6)]
        apo = rad_*math.cos(math.radians(30))
        a = math.radians(30); apex = h
        nv = [math.cos(a)*math.cos(math.pi/2-rise), math.sin(math.pi/2-rise), math.sin(a)*math.cos(math.pi/2-rise)]
        kids.append(grp("tip", [plane("facet", nv, 0, CRY_L, s=rad_*5) | {"mode": "add"}], at=[0, apex, 0], repeat=rad(6, 0), mode="sub"))
        # lean away from the centre: tilt about z, then turn
        gems.append(grp(f"gem{i}", [grp("lean", kids, rotate=[0, 0, -lean])], at=list(at), rotate=[0, -az, 0]))
    gem(0, (0, .12, -.04), .17, 1.22, 2, 200)
    for i, (az, d, rr, h, lean) in enumerate((
            (176, .24, .11, .80, 24), (6, .25, .115, .84, 26), (305, .22, .095, .66, 20), (240, .22, .09, .72, 22),
            (125, .28, .075, .52, 36), (55, .27, .085, .56, 32), (90, .33, .065, .30, 24), (152, .42, .055, .34, 48),
            (25, .43, .055, .30, 52), (270, .32, .075, .46, 34)), 1):
        a = math.radians(az)
        gem(i, (d*math.cos(a), .13, d*math.sin(a)), rr, h, lean, az)
    def rock(n, at, e, col):
        kids = [box("mass", [0, 0, 0], [2*v for v in e], col)]
        for i, d in enumerate(((1, 1, 1), (-1, 1, 1), (0, 1, -1), (0, .3, 1))):
            nv = [v+r.uniform(-.35, .35) for v in d]; l = math.sqrt(sum(v*v for v in nv))
            kids.append(plane(f"cut{i}", nv, sum(abs(v)/l*h for v, h in zip(nv, e))*r.uniform(.68, .82), [col, ROCK_D, ROCK][i % 3], s=1))
        rocks.append(grp(n, kids, at=at, rotate=[0, r.uniform(-30, 30), 0]))
    rock("core", [0, .09, 0], [.36, .11, .34], ROCK_D)
    for i in range(7):
        a = math.radians(i*51.4+8); s = r.uniform(.12, .17)
        rock(f"stone{i}", [.45*math.cos(a), s*.62, .43*math.sin(a)], [s, s*.75, s*.9], [ROCK_D, ROCK][i % 2])
    ground = box("ground", [0, -.5, 0], [3, 1, 3], ROCK_D, mode="sub")
    return ("Crystal cluster. Mass: eleven six-sided prisms fanning from a ring of rough stones. Cut: six facet planes make each pointed tip (lighter). Not symmetric.",
            [L("Glow", gems, .15), L("Stone", rocks+[ground], .9)])


if __name__ == "__main__":
    for t in sys.argv[1:] or ["tree_dead", "root_tangle", "trunk_twisted", "log_hollow", "rocks_roots", "crystal_cluster"]:
        about, layers = globals()[t]()
        d = ROOT/"fantasy/props/nature"/t/"candidates"
        mine = [p for p in d.glob("c*.json") if '[fa19]' in p.read_text()]
        if t in ("log_hollow", "rocks_roots"):   # round 2 keeps c01 as it was
            mine = [d/"c02.json"]
        out = mine[0] if mine else next(d/f"c{i:02d}.json" for i in range(1, 99) if not (d/f"c{i:02d}.json").exists())
        out.write_text(json.dumps({"about": about+" [fa19]", "layers": layers}, indent=1))
        print(t, out.name)
