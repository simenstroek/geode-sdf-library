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
    r = random.Random(7); R = .34; H = 1.8; y = R+.03
    k = [cyl("shell", [0, y, 0], R, H, BARK, axis="x")]
    for j, (n, off, rr, ln) in enumerate(((11, 0, .042, .98), (11, 14, .030, .86), (7, 27, .026, .7))):
        for i in range(n):
            a = math.radians(i*360/n+off+r.uniform(-6, 6)); w = rr*r.uniform(.8, 1.2)
            x = r.uniform(-.5, .5)*H*(1-ln); d = R-.008
            k.append(box(f"ridge{j}_{i}", [x, y+d*math.cos(a), d*math.sin(a)], [H*ln, w*1.3, w*1.9], [BARK_L, BARK, BARK_D][(i+j) % 3],
                         rotate=[round(math.degrees(a), 1), 0, 0], round=.45, blend=.008))
    k.append(spl("stub", [[.18, y+.2, -.10, .15], [.40, y+.47, -.17, .095], [.50, y+.74, -.14, .065]], BARK, .09))
    k.append(spl("stub_fork", [[.40, y+.47, -.17, .07], [.62, y+.60, -.20, .042]], BARK, .04))
    k.append(spl("side_root", [[.55, y-.1, .27, .09], [.82, y-.22, .42, .06], [1.02, .03, .52, .02]], BARK, .07))
    k.append(cyl("bore", [0, y, 0], R*.70, H+1, HOLE, axis="x", mode="sub"))
    # jagged ends: tilted wedge cuts round each rim, leaving long splinters between them
    for side in (-1, 1):
        k.append(plane(f"end{side}", [side, .14, .10*side], H/2-.07, PALE, at=(0, y, 0)))
        for i in range(5):
            a = math.radians(i*72+(20 if side > 0 else 55)+r.uniform(-12, 12)); depth = r.uniform(.10, .26)
            c = (side*(H/2), y+.33*math.cos(a), .33*math.sin(a))
            s = r.uniform(.15, .21)
            k.append(box(f"notch{side}_{i}", c, [2*depth, s, s], PALE, rotate=[round(math.degrees(a)+45, 1), 0, 0], mode="sub"))
    k += snap("stubcut", [.50, y+.74, -.14], [.40, y+.47, -.17], .068)
    k.append(ball("knot", [-.15, y+.02, R+.03], [.17, .13, .12], HOLE, mode="sub", blend=.02))
    k.append(box("ground", [0, -.5, 0], [4, 1, 3], BARK_D, mode="sub"))
    def shelf(n, at, d, tilt):
        return grp(n, [lathe("cap", [0, 0, 0], [[d*.30, -d*.10], [d*.5, -d*.03], [d*.42, d*.04], [d*.22, d*.10], [0, d*.13]], FUNGUS),
                       lathe("lip", [0, -d*.10, 0], [[0, -d*.07], [d*.32, 0], [d*.33, d*.02]], PALE)], at=at, rotate=[tilt, 0, 0])
    fungi = [shelf("shelf0", [.10, y+.10, R+.04], .27, 8), shelf("shelf1", [.17, y-.03, R+.05], .34, 4), shelf("shelf2", [-.55, y+.27, .25], .20, 14)]
    moss = [ball(f"moss{i}", p, s, MOSS, rotate=[t, 0, 0]) for i, (p, s, t) in enumerate((
        ((-.35, y+R+.005, .02), [.42, .08, .26], 0), ((-.14, y+R-.02, .12), [.22, .08, .18], 20), ((.30, y+R-.04, .17), [.34, .07, .20], 30), ((-.58, y+R-.10, -.24), [.24, .08, .20], -45)))]
    return ("Hollow log. Mass: a cylinder with raised bark ridges, stub and side root blended in. Cut: real bore, jagged rim of wedge notches, knot hole, flat underside. Shelf fungi and moss domes. Not symmetric.",
            [L("Wood", k, .9), L("Fungus", fungi, .8), L("Moss", moss, 1)])


def rocks_roots():
    r = random.Random(12); rocks, solids = [], []
    def boulder(n, c, e, col, ncut, groove):
        kids = [box("mass", [0, 0, 0], [2.7*v for v in e], col)]; planes = []
        corners = [(1, 1, 1), (-1, 1, 1), (1, 1, -1), (-1, 1, -1), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (-1, 0, -1), (1, 1, 0)]
        r.shuffle(corners)
        faces = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        for i, d in enumerate(faces+corners[:ncut-6]):
            j = 0 if d == (0, -1, 0) else .36 if i < 6 else .35
            nv = [v+r.uniform(-j, j) for v in d]; l = math.sqrt(sum(v*v for v in nv)); nv = [v/l for v in nv]
            dist = e[i//2]*r.uniform(.94, 1.06) if i < 6 else sum(abs(v)*h for v, h in zip(nv, e))*r.uniform(.66, .76)
            kids.append(plane(f"cut{i}", nv, dist, [col, ROCK_L, ROCK_D][i % 3], s=2.2, blend=.012)); planes.append((nv, dist))
        planes += [(tuple(s*(a == j) for j in range(3)), 1.35*e[a]) for a in range(3) for s in (-1, 1)]     # the mass box limits it too
        if groove:
            kids.append(box("strata", [0, -e[1]*.2, 0], [3, e[1]*.55, 3], ROCK_D, rotate=[7, 0, 9], mode="seam", blend=.018))
        solids.append((c, planes)); rocks.append(grp(n, kids, at=c))
    boulder("top", [-.08, .72, -.10], [.38, .36, .33], ROCK, 9, True)
    boulder("left", [-.55, .27, .18], [.33, .28, .30], ROCK_L, 9, False)
    boulder("right", [.52, .28, .08], [.31, .29, .33], ROCK, 9, False)
    boulder("under", [0, .22, -.08], [.34, .25, .34], ROCK_D, 7, False)
    for i, (x, z, s) in enumerate(((-.20, .56, .12), (.52, .55, .09), (.82, .34, .07), (-.82, -.14, .10))):
        boulder(f"pebble{i}", [x, s*.6, z], [s, s*.7, s*.85], [ROCK, ROCK_L][i % 2], 6, False)
    def dist(p):
        return min(max(sum(n[i]*(p[i]-c[i]) for i in range(3))-d for n, d in pl) for c, pl in solids)
    def drape(pts):
        """Subdivide the path and push every point to sit on the rocks (or the ground), sunk a little."""
        fine = []
        for a, b in zip(pts, pts[1:]):
            fine += [[a[i]+(b[i]-a[i])*t for i in range(4)] for t in (0, .5)]
        fine.append(list(pts[-1]))
        for p in fine:
            for _ in range(60):
                d = dist(p[:3]); want = p[3]*.55
                if abs(d-want) < .004: break
                g = [dist([p[j]+(.004 if j == i else 0) for j in range(3)])-d for i in range(3)]; l = math.sqrt(sum(v*v for v in g)) or 1
                for i in range(3): p[i] += g[i]/l*(want-d)*.6
                p[1] = max(p[1], p[3]*.6)
        return fine
    paths = [  # over the top rock and down between the others
        [(.16, 1.22, -.28, .02), (.22, 1.04, .00, .05), (.27, .82, .20, .085), (.16, .54, .28, .085), (.02, .34, .36, .07), (-.12, .14, .50, .05), (-.34, .04, .70, .018)],
        [(.27, .82, .20, .06), (.42, .60, .24, .055), (.56, .56, .34, .045), (.70, .28, .46, .035), (.84, .03, .60, .014)],
        [(.02, .34, .36, .05), (.12, .16, .52, .04), (.28, .03, .72, .014)],
        [(-.10, 1.10, -.40, .05), (-.36, .86, -.20, .06), (-.46, .56, .02, .06), (-.30, .34, .34, .05), (-.55, .12, .56, .035), (-.80, .02, .62, .014)],
        [(.14, 1.05, -.34, .07), (.30, .62, -.34, .075), (.40, .34, -.40, .06), (.62, .10, -.44, .04), (.88, .02, -.42, .014)],
        [(-.02, .60, .28, .035), (-.16, .42, .34, .03), (-.36, .50, .42, .025), (-.58, .40, .46, .013)]]
    roots = [spl(f"root{i}", drape(p), [BARK, BARK_D, BARK_L][i % 3], .025) for i, p in enumerate(paths)]
    tip = spl("root_up", [[.22, 1.0, .02, .045], [.40, 1.10, .10, .03], [.46, 1.28, .10, .013]], BARK, .03)
    def top(x, z):
        y = 1.6
        while y > 0 and dist([x, y, z]) > 0: y -= .004
        return y
    moss = [ball(f"moss{i}", [x, top(x, z)-.012, z], s, MOSS) for i, (x, z, s) in enumerate(((-.22, -.08, [.34, .09, .28]), (-.60, .14, [.28, .08, .24]), (.60, .04, [.26, .08, .26])))]
    return ("Rocks gripped by roots. Mass: three big boulders on a low one, pebbles. Cut: 6 to 9 planes each, strata grooves. Roots: splines draped on the computed rock surfaces. Moss domes. Not symmetric.",
            [L("Stone", rocks+[box("ground", [0, -.5, 0], [4, 1, 3], ROCK_D, mode="sub")], .85), L("Wood", roots+[tip], .9), L("Moss", moss, 1)])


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
        out = mine[0] if mine else next(d/f"c{i:02d}.json" for i in range(1, 99) if not (d/f"c{i:02d}.json").exists())
        out.write_text(json.dumps({"about": about+" [fa19]", "layers": layers}, indent=1))
        print(t, out.name)
