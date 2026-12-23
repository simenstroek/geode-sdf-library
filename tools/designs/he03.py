"""HE03 heroes, Norse: dragon prow, spiral stem, carved memorial stone, wooden idol.
Usage: python tools/designs/he03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Interlace: `weave` finds where the strands cross and lets them pass over and under in turn. The prows are modelled in a frame with z forward and
x across, then turned so the bow points to +x and the profile faces the viewer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from he01 import R, spl, Field, view, round_y, drape, frame, curl, curve


# ---------------------------------------------------------------- strands
def resample(pts, step):
    c = curve(pts, 24); c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > 1e-7]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))]
    n = max(4, int(round(s[-1]/step))); t = np.linspace(0, s[-1], n+1)
    return np.column_stack([np.interp(t, s, c[:, i]) for i in range(c.shape[1])]), t
def weave(n, paths, put, c, amp=.6, step=None, chunk=60, lift=0, **k):
    """paths: [[(u, v, r), ...], ...] (first == last point: a closed ring). put(u, v, h) -> 3D point, h = height of the strand's centre over the ground.
    Crossings alternate over/under along every strand; amp = how far (in radii) a strand rises or dips there, lift = height of its centre (in radii; below 0 = a flat band)."""
    P = []
    for p in paths:
        p = [tuple(q) for q in p]
        q, s = resample(p, step or 1.1*min(x[2] for x in p)); P.append((q, s))
    X = []                                             # (strand, s, strand, s)
    for i, (a, sa) in enumerate(P):
        for j, (b, sb) in enumerate(P[i:], i):
            for e in range(len(a)-1):
                p, d = a[e, :2], a[e+1, :2]-a[e, :2]; q, f = b[:-1, :2], b[1:, :2]-b[:-1, :2]
                det = d[0]*f[:, 1]-d[1]*f[:, 0]; det = np.where(abs(det) < 1e-12, 1e-12, det); w = q-p
                t = (w[:, 0]*f[:, 1]-w[:, 1]*f[:, 0])/det; u = (w[:, 0]*d[1]-w[:, 1]*d[0])/det
                for g in np.nonzero((t >= 0) & (t < 1) & (u >= 0) & (u < 1))[0]:
                    if i == j and (g <= e+1 or (e == 0 and g >= len(b)-2)): continue
                    X.append((i, sa[e]+t[g]*(sa[e+1]-sa[e]), j, sb[g]+u[g]*(sb[g+1]-sb[g])))
    par = list(range(len(X))); sgn = [1]*len(X)
    def find(a):
        s = 1
        while par[a] != a: s *= sgn[a]; a = par[a]
        return a, s
    along = [[] for _ in P]
    for m, (i, s, j, t) in enumerate(X): along[i].append((s, m, 1)); along[j].append((t, m, -1))
    for l in along:
        l.sort()
        for (_, a, x), (_, b, y) in zip(l, l[1:]):     # want level(a)*x == -level(b)*y
            (ra, sa), (rb, sb) = find(a), find(b)
            if ra != rb: par[ra] = rb; sgn[ra] = -x*y*sa*sb
    out = []
    for i, (q, s) in enumerate(P):
        h = np.zeros(len(s)); wt = np.zeros(len(s))
        for t, m, x in along[i]:
            w = 2.6*q[:, 2].mean(); b = np.clip(1-abs(s-t)/w, 0, 1); b = b*b*(3-2*b); better = b > wt
            h = np.where(better, b*x*find(m)[1], h); wt = np.maximum(wt, b)
        pts = [(*put(u, v, (lift+amp*hh)*r), r) for (u, v, r), hh in zip(q, h)]
        for m, a in enumerate(range(0, len(pts)-1, chunk)):
            seg = pts[a:a+chunk+1]
            if len(seg) > 1: out.append(spl(f"{n}{i}_{m}", seg, c, 0, **k))
    return out
class Path:
    """A centre line in the y-z plane with a radius: points (y, z, r)."""
    def __init__(s, pts):
        s.p, s.t = resample(pts, .02); s.len = s.t[-1]
    def at(s, d): return np.array([np.interp(d, s.t, s.p[:, i]) for i in range(3)])
    def nrm(s, d): a, b = s.at(max(0, d-.03)), s.at(min(s.len, d+.03)); v = (b-a)[:2]; v /= np.linalg.norm(v); return np.array([-v[1], v[0]])   # left of the way
    def off(s, d, t): return s.at(d)[:2]+s.nrm(d)*t
    def find(s, y, z): return s.t[np.argmin(np.hypot(s.p[:, 0]-y, s.p[:, 1]-z))]
def flat(n, pts, half, c, **k):
    """A plank cut to a curve: a fat spline between two flat faces."""
    return grp(n, [spl("sweep", pts, c), box("faces", [0, 0, 0], [2*half, 12, 12], c, mode="intersect", blend=.02)], **k)
def hook(n, path, d, side, length, r, c, lean, half):
    """One pointed leaf on the edge of a path, leaning along the way."""
    q = path.at(d); nn = path.nrm(d)*side; t = np.array([nn[1], -nn[0]])*side*lean
    f = lambda a, b: q[:2]+nn*(q[2]+a)+t*b
    a, b, e = f(-r*.9, -length*.25), f(length*.45, length*.15), f(length*.8, length*.95)
    return spl(n, [(0, *a, r), (0, *b, r*.62), (0, *e, .012)], c)


# ---------------------------------------------------------------- dragon prow
def prow_dragon():
    C, G, H, E = "#946039", "#53321e", "#b27d4b", "#d8c193"
    ly, lz, lr, lw = .95, -.54, 1.50, .46                      # the hull: a lens (two big spheres) whose sharp rim is the stem line
    Rs = (lr*lr+lw*lw)/(2*lw); lx = lw-Rs
    lens = lambda n, o, c, **k: ball(n, [lx, ly, lz], 2*(Rs+o), c, mirror="x", **k)
    gy, gz, g0, gs = 2.08, -.95, 1.43, .235                    # the sheer line and strake laps: circles about one centre
    arc = lambda n, r, c, **k: cyl(n, [0, gy, gz], r, 3, c, axis="x", **k)
    strake = lambda n, i, r1, o, c: grp(n, [lens("side", o, c), arc("lap", r1, c, mode="intersect")])
    hull = [strake(f"strake{i}", i, g0+gs*(i+1), .075-.027*i, [C, "#9f6a40"][i % 2]) for i in range(5)]
    hull = grp("Hull", [strake("rail", 0, g0+.085, .115, C)]+hull+[arc("sheer", g0, G, mode="sub"),
        grp("inside", [lens("room", -.075, G), box("floor", [0, 1.62, 0], [4, 3, 6], G, mode="intersect")], mode="sub"),
        box("section", [0, 1, .3], [3, 2, 2.44], G, mode="intersect"),
        grp("top_plane", [box("p", [0, 2, 0], [3, 4, 8], G)], at=[0, 1.29, .60], rotate=[36, 0, 0], mode="sub")])
    ribs = grp("Ribs", [lens("o", -.05, C), lens("i", -.16, C, mode="sub"), arc("under_rail", g0+.03, C, mode="sub"), box("ground", [0, 1, 0], [3, 2, 9], C, mode="intersect"),
                        box("bays", [0, 1, -.45], [3, 3, .09], C, mode="intersect", repeat=lin(1, 1, 2, 0, 0, .5))])
    keel = box("floor_boards", [0, .06, -.42], [.30, .12, .88], C)
    a = lambda y: lz+math.sqrt(1.38**2-(y-ly)**2)
    stem = flat("Stem", [(0, y, a(y), .14) for y in (-.12, .15, .45, .75, 1.05, 1.35, 1.6)], .10, C)
    base = box("ground", [0, -.5, 0], [4, 1, 6], G, mode="sub")
    # neck
    NP = [(1.12, .80, .13), (1.38, .72, .22), (1.66, .575, .262), (2.02, .435, .258), (2.38, .385, .24), (2.68, .43, .235), (2.90, .55, .22)]
    neck = Path(NP); px = lambda y: .172+(2.5-y)*.075; tilt = math.degrees(math.atan(.075))
    plane = lambda n, d, c, **k: grp(n, [box("half", [1, 0, 0], [2, 8, 8], c)], at=[px(2)-d, 2, 0], rotate=[0, 0, tilt], **k)   # everything outside the side face, sunk by d
    nk = grp("Neck", [spl("sweep", [(0, *p) for p in NP], C), grp("sides", [plane("s", 0, C)], mirror="x", mode="sub", blend=.02)])
    panel = grp("panel", [spl("well", [(px(y), y, z, r-.052) for y, z, r in NP[1:-1]], G), plane("depth", .04, G, mode="intersect")], mirror="x", mode="sub", blend=.006)
    s0, s1 = neck.find(1.50, .66), neck.find(2.60, .41); m = 4
    def put(u, v, h):
        y, z = neck.off(u, v); return (px(y)-.033+h, y, z)
    st = []
    for q in (1, -1): st.append([(s0+(s1-s0)*t, q*.66*(neck.at(s0+(s1-s0)*t)[2]-.05)*math.sin(math.pi*m*t), .033) for t in np.linspace(.0, 1, 8*m+1)])
    for i in range(1, m):                                      # a ring round every crossing: the Norse ring chain
        d = s0+(s1-s0)*i/m
        st.append([(d+.085*math.cos(x), .115*math.sin(x), .024) for x in np.linspace(.3, 2*math.pi+.3, 17)])
    knots = weave("strand", st, put, H, amp=.6, step=.045, mirror="x")
    crest = grp("Crest", [hook(f"fin{i}", neck, d, -1, .23+.03*(i % 2), .095, C, .75, 0) for i, d in enumerate(np.linspace(neck.find(1.55, .62), neck.len-.06, 7))]
                +[box("thin", [0, 0, 0], [.10, 9, 9], C, mode="intersect", blend=.015)])
    # head (modelled at its own size, then enlarged about the nape)
    HS = 1.17
    head = [ball("skull", [0, 2.88, .60], [.50, .48, .62], C), ball("jaw_muscle", [.09, 2.64, .62], [.34, .52, .46], C, mirror="x", blend=.05),
            spl("snout", [(0, 2.95, .72, .20), (0, 2.90, 1.0, .155), (0, 2.82, 1.26, .125), (0, 2.80, 1.46, .115)], C, .06),
            spl("upper_jaw", [(.13, 2.73, .80, .10), (.125, 2.72, 1.08, .075), (.10, 2.70, 1.32, .07), (0, 2.70, 1.48, .08)], C, .04, mirror="x"),
            spl("jawbone", [(.17, 2.56, .62, .13), (.145, 2.41, .90, .082), (.10, 2.31, 1.14, .066), (0, 2.27, 1.31, .075)], C, .04, mirror="x"),
            ball("jaw_floor", [0, 2.40, .92], [.24, .16, .75], C, blend=.04, rotate=[17, 0, 0])]
    F = Field(head)
    nose = [ball("nose", [0, 2.86, 1.49], [.25, .17, .20], C, blend=.03), ball("nose_wing", [.10, 2.87, 1.48], [.145, .16, .20], C, blend=.02, mirror="x"),
            ball("nostril", [.115, 2.875, 1.565], [.075, .07, .12], G, mode="sub", blend=.01, mirror="x", rotate=[0, 40, 0])]
    mouth = grp("mouth", [cyl("corner", [0, 2.565, .90], .055, 1.4, G, axis="x"), box("roof", [0, 2.565, 1.30], [1.4, .11, .80], G, rotate=[-3, 0, 0]),
                          box("mid", [0, 2.505, 1.28], [1.4, .10, .80], G, rotate=[8, 0, 0]), box("floor", [0, 2.45, 1.27], [1.4, .11, .80], G, rotate=[17, 0, 0])], mode="sub", blend=.01)
    side = view([0, 0, 0], 90)                                 # (a, b): a = -z, b = y
    sd = lambda *p: [(-z, y) for z, y in p]
    lip = [drape(F, "lip_up", side, sd((1.44, 2.655), (1.25, 2.65), (1.05, 2.645), (.90, 2.655), (.82, 2.60), (.84, 2.50)), [.026, .028, .030, .034, .036, .032], C, rise=.030, taper=False, blend=.012),
           drape(F, "lip_low", side, sd((.82, 2.55), (.88, 2.48), (1.02, 2.425), (1.18, 2.365), (1.28, 2.335)), [.034, .032, .028, .026, .024], C, rise=.024, taper=False, blend=.012)]
    ve = view([.2, 2.93, .8], 62, 4); ec, en = F.hit(*ve(0, 0)); ang = frame(en, [0, 1, 0])
    eye = [ball("socket", R(ec+en*.015), [.24, .19, .13], G, mode="sub", blend=.02, mirror="x", rotate=ang), ball("eyeball", R(ec-en*.050), .185, E, mirror="x"),
           ball("pupil", R(ec+en*.043), [.060, .060, .05], G, mode="sub", mirror="x", rotate=ang),
           drape(F, "lid_up", ve, [(-.15, -.05), (-.085, .055), (0, .095), (.08, .06), (.14, -.02)], [.014, .026, .030, .026, .014], C, rise=.030, blend=.008),
           drape(F, "lid_low", ve, [(-.15, -.05), (-.07, -.085), (.02, -.092), (.09, -.065), (.14, -.02)], [.014, .020, .022, .020, .014], C, rise=.020, blend=.008),
           spl("brow", [(.05, 3.02, 1.02, .035), (.125, 3.085, .90, .056), (.205, 3.095, .76, .064), (.255, 3.02, .62, .050), (.27, 2.92, .53, .022)], C, .025, mirror="x")]
    lines = [drape(F, f"snout_fold{i}", side, sd((z, 2.755), (z+.02, 2.81), (z-.03, 2.865), (z-.09, 2.88)), .015, G, sink=.015, blend=.006) for i, z in enumerate((1.20, 1.10))]
    lines += [drape(F, "cheek_line", side, sd((.98, 2.735), (.82, 2.735), (.725, 2.64), (.73, 2.50), (.84, 2.40), (1.0, 2.345)), .018, G, sink=.017, blend=.006)]
    p, nn = F.hit(*side(-.585, 2.64)); jaw_curl = curl("jaw_curl", p-nn*.012, frame(nn, [0, 1, 0]), .125, .09, C, G, turns=1.5, w=.018, start=20, mirror="x", blend=.012)
    ear = [grp("ear", [spl("shell", [(0, -.06, 0, .085), (.01, .10, -.03, .090), (.02, .23, -.10, .058), (.01, .34, -.19, .014)], C),
                       spl("hollow", [(.045, .02, .075, .035), (.05, .13, .045, .046), (.045, .20, -.015, .030), (.03, .27, -.08, .010)], G, .01, mode="sub")], at=[.185, 3.05, .46], rotate=[0, 20, -14], mirror="x", blend=.03)]
    teeth = []
    for i, z in enumerate((.985, 1.075, 1.165, 1.25)):
        teeth.append(spl(f"tooth_up{i}", [(.135-.012*i, 2.66, z, .037), (.133-.012*i, 2.565, z+.014, .012)], E, 0, mirror="x"))
        if i < 3: teeth.append(spl(f"tooth_low{i}", [(.140-.014*i, 2.425-.032*i, z-.02, .036), (.138-.014*i, 2.515-.032*i, z-.003, .012)], E, 0, mirror="x"))
    teeth += [spl("fang_up", [(.095, 2.68, 1.375, .040), (.098, 2.58, 1.40, .030), (.095, 2.49, 1.39, .010)], E, 0, mirror="x"), spl("incisor", [(.030, 2.65, 1.505, .028), (.030, 2.585, 1.52, .013)], E, 0, mirror="x"),
              spl("fang_low", [(.072, 2.29, 1.275, .038), (.075, 2.39, 1.305, .027), (.070, 2.47, 1.29, .010)], E, 0, mirror="x")]
    tongue = [spl("tongue", [(0, 2.52, .74, .13), (0, 2.46, .98, .085), (0, 2.42, 1.16, .055), (0, 2.47, 1.30, .042), (0, 2.55, 1.37, .018)], "#8a3b28")]
    beard = [spl("chin_barb", [(0, 2.27, 1.22, .062), (0, 2.17, 1.20, .046), (0, 2.09, 1.12, .012)], C, .02), spl("jaw_barb", [(.09, 2.36, .98, .06), (.10, 2.24, .95, .044), (.10, 2.15, .86, .012)], C, .02, mirror="x")]
    hd = grp("Head", head+nose+[mouth]+lip+eye+lines+[jaw_curl]+ear+beard+teeth, at=R([0, 2.70*(1-HS), .42*(1-HS)]), size=HS, blend=.06)
    # the band that ends the planking and the nails
    body = Field([hull, stem, nk]); th = math.degrees(math.atan2(.48, .70)); strip = lambda n, w, **k: box(n, [0, 1.255, .66], [2, w, 1.4], C, rotate=[th, 0, 0], **k)
    band = grp("End_band", [lens("over_hull", .125, C), grp("over_neck", [spl("s", [(0, y, z, r+.035) for y, z, r in NP], C), grp("sides", [plane("s", -.035, C)], mirror="x", mode="sub")]),
                            strip("strip", .13, mode="intersect", blend=.012), arc("sheer", g0-.02, G, mode="sub"), cyl("fore", [0, ly, lz], 1.555, 3, C, axis="x", mode="intersect", blend=.02)])
    def nail(n, z, y, col="#5a5d61"):
        p, nn = body.hit(*side(-z, y)); return ball(n, R(p), [.055, .055, .035], col, mirror="x", rotate=frame(nn, [0, 1, 0]))
    nails = []
    for i in range(1, 4):
        for j, th in enumerate(np.linspace(9+3*i, 45-3*i, 3)):
            r = g0+gs*i-.055; z, y = gz+r*math.sin(math.radians(th)), gy-r*math.cos(math.radians(th))
            if y > .06: nails.append(nail(f"nail{i}{j}", z, y))
    nails += [nail(f"stem_nail{j}", a(y)+.02, y) for j, y in enumerate((.32, .85))]
    turn = lambda n, sh: grp(n, [grp("t", sh, rotate=[0, 90, 0])], at=[-.32, 0, 0], size=.95)
    return ("Mass: hull = a lens of two big spheres, cut at the sheer line, hollowed, sawn flat at the back; stem = a curved plank; neck = a fat curved sweep between two leaning flat faces; head = blended masses. "
            "Cut: sunk panel on the neck, mouth as one wedge, sockets, nostrils, folds. Strakes: the same lens a little thicker for each higher strake, so they lap. "
            "Added: ring chain woven over and under in the panel, crest fins, teeth, tongue, ears, nails. Mirror across the keel.",
            {"schema": 1, "is": "ship_prow", "depicts": "dragon", "aka": ["dragon head", "figurehead", "longship prow", "viking ship", "dragon ship"], "style": ["dragon"], "setting": ["ship", "harbour"], "mount": "ground",
             "layers": {"Wood": {"material": "oak", "finish": ["carved"]}, "Metal": {"material": "iron"}}},
            [L("Wood", [turn("Prow", [hull, ribs, keel, stem, base, nk, panel, *knots, crest, hd, grp("Tongue", tongue, at=hd["at"], size=HS), band])], .7), L("Metal", [turn("Nails", nails)], .5, 1)])


# ---------------------------------------------------------------- spiral stem
def prow_spiral():
    C, G, H = "#97633b", "#54331f", "#b9844f"
    SP = [(-.35, .02, .72), (.0, .10, .60), (.35, .165, .50), (.70, .15, .41), (1.05, .07, .335), (1.42, -.13, .265), (1.88, -.36, .205), (2.32, -.47, .185), (2.72, -.36, .172), (2.99, -.05, .16), (2.93, .31, .142), (2.62, .47, .122)]
    SP += [(2.53+q*math.sin(math.radians(t)), .16+q*math.cos(math.radians(t)), w) for t, q, w in ((-30, .31, .113), (-70, .285, .104), (-110, .26, .095), (-150, .23, .087), (-190, .195, .080), (-230, .16, .074), (-270, .12, .070), (-320, .07, .068))]
    path = Path(SP); px = lambda y: .165-.020*y; tilt = math.degrees(math.atan(.020))
    plane = lambda n, d, c, **k: grp(n, [box("half", [1, 0, 0], [2, 9, 9], c)], at=[px(1.5)-d, 1.5, 0], rotate=[0, 0, tilt], **k)
    sweep = grp("Stem", [spl("sweep", [(0, *p) for p in SP], C), grp("sides", [plane("s", 0, C)], mirror="x", mode="sub", blend=.02)])
    ground = box("ground", [0, -1.5, 0], [4, 3, 6], G, mode="sub")
    end = next(i for i, p in enumerate(SP) if p[0] == 2.62)
    well = [(px(y), y, z, max(r-.05, .02)) for y, z, r in SP[3:end+1]]; well[-1] = (*well[-1][:3], .03)
    # the arch that ends the carved field: everything under it is plain boarding
    arch = lambda n, r, c, **k: S("cylinder", n, [0, .10, .10], [2*r, 4, 1.72*r], c, axis="x", **k)
    panel = grp("panel", [spl("well", well, G), plane("depth", .04, G, mode="intersect"), arch("arch", 1.0, G, mode="sub")], mirror="x", mode="sub", blend=.006)
    s0, s1 = path.find(1.20, .0), path.find(2.68, .46)
    def put(u, v, h):
        y, z = path.off(u, v); return (px(y)-.034+h, y, z)
    # a vine in a wave; in every bay a tendril leaves it, crosses over and curls up
    room = lambda d: path.at(d)[2]-.05
    nodes = [s0-.05]
    while nodes[-1] < s1: nodes.append(nodes[-1]+1.75*room(nodes[-1])+.03)
    A, B = [], []; W = .70
    for i, (d, e) in enumerate(zip(nodes, nodes[1:])):
        q = -1 if i % 2 else 1
        for t in (0, .25, .5, .75): x = d+(e-d)*t; A.append((x, q*W*room(x)*math.sin(math.pi*t), .13*room(x)+.017))
        c0 = (d+e)/2; w = room(c0); cu = []
        for t in np.linspace(0, 1, 13):
            th = math.radians(200-470*t); rr = w*(.80-.62*t); cu.append((c0+.02*w+rr*math.cos(th)*.95, -q*(.34*w+rr*math.sin(-th)*.78), (.115*w+.013)*(1-.25*t)))
        cu.insert(0, (d-.10*w, q*.10*w, .10*w+.012)); B.append(cu)
        if i: pass
    knots = weave("vine", [A]+B, put, H, amp=.45, mirror="x")
    for i, cu in enumerate(B): u, v, rr = cu[-1]; knots.append(ball(f"bud{i}", R(put(u, v, .004)), round(rr*3.1, 4), H, mirror="x"))
    leaves = [hook(f"leaf{i}", path, d, -1, .17+.03*(i % 2), .085, C, 1, 0) for i, d in enumerate(np.linspace(path.find(2.60, -.42), path.find(2.45, .42), 7))]
    tendril = [spl("tendril", [(0, 2.33, .30, .085), (0, 2.16, .17, .082), (0, 1.97, .06, .080), (0, 1.80, .04, .076), (0, 1.66, .10, .071), (0, 1.60, .22, .066), (0, 1.66, .34, .062), (0, 1.78, .36, .058), (0, 1.84, .28, .062)], C),
               spl("leaf_low", [(0, 2.36, .38, .08), (0, 2.18, .47, .055), (0, 2.02, .56, .013)], C, .02), spl("leaf_neck", [(0, 2.05, .09, .06), (0, 1.98, .22, .045), (0, 1.99, .33, .012)], C, .02)]
    extra = grp("Leaves", leaves+tendril+[box("faces", [0, 0, 0], [.17, 9, 9], C, mode="intersect", blend=.02)])
    side = view([0, 0, 0], 90); F = Field([sweep])
    band = grp("Band", [spl("sweep", [(0, y, z, r+.012) for y, z, r in SP[1:7]], C), grp("sides", [plane("s", -.035, C)], mirror="x", mode="sub", blend=.012), arch("o", 1.03, C, mode="intersect"), arch("i", .89, C, mode="sub", blend=.012)])
    # boards under the arch
    grooves = [drape(F, f"board{i}", side, [(-(z0+(z1-z0)*t+bend*math.sin(math.pi*t)), y) for t, y in zip(np.linspace(0, 1, 5), np.linspace(.0, .98, 5))], .024, G, sink=.024, taper=False, blend=.008)
               for i, (z0, z1, bend) in enumerate([(-.22, -.02, .10), (.12, .17, .05), (.42, .36, .03)])]
    eye = [grp("eye", [cyl("boss", [0, 0, 0], .10, .24, C, axis="x", round=.3), cyl("ring", [0, 0, 0], .058, .5, G, axis="x", mode="seam", blend=.014)], at=[0, 2.55, .19])]
    spine = [drape(Field([sweep]), "volute_line", side, [(-z, y) for y, z in [path.off(d, 0) for d in np.linspace(path.find(2.50, .44), path.find(2.62, .05), 12)]], [.012]+[.017]*10+[.012], G, sink=.016, blend=.006)]
    nails = []
    def nail(n, z, y, d=.075): p, nn = Field([sweep, band]).hit(*side(-z, y)); nails.append(ball(n, R(p), [d, d, .045], "#5a5d61", mirror="x", rotate=frame(nn, [0, 1, 0])))
    for i, th in enumerate((-17, 0, 17)): nail(f"nail{i}", .10+.96*.86*math.sin(math.radians(th)), .10+.96*math.cos(math.radians(th)))
    for i, (z, y) in enumerate([(-.30, .16), (0, .16), (.28, .16), (.55, .16)]): nail(f"foot_nail{i}", z, y, .065)
    turn = lambda n, sh: grp(n, [grp("t", sh, rotate=[0, 90, 0])], at=[-.05, 0, 0])
    return ("Mass: one curved sweep, wide at the foot and thinning into a volute, between two leaning flat faces like a plank sawn to a curve. Cut: a sunk field along the curve, board lines at the foot, a line round the volute. "
            "Added: two serpents woven over and under in the field, an arched band where the carving ends, leaves on the outer edge, a hanging tendril, nails. Mirror across the thickness.",
            {"schema": 1, "is": "ship_stem", "aka": ["ship prow", "spiral prow", "longship stem", "stern post", "viking ship"], "style": ["ornate"], "setting": ["ship", "harbour"], "mount": "ground",
             "layers": {"Wood": {"material": "oak", "finish": ["carved"]}, "Metal": {"material": "iron"}}},
            [L("Wood", [turn("Stem_piece", [sweep, panel, *grooves, *spine, *knots, band, extra, *eye, ground])], .7), L("Metal", [turn("Nails", nails)], .5, 1)])


# ---------------------------------------------------------------- memorial stone
def runestone():
    C, G, H = "#8f8d84", "#504e48", "#a9a69c"
    ZF = .42                                                   # the dressed face
    def cut(n, at, rot, c=C): return grp(n, [box("p", [0, 0, 2], [6, 6, 4], c)], at=at, rotate=rot, mode="sub", blend=.03)   # removes what lies in front (+z) of a turned plane
    rock = [box("block", [0, 1.15, 0], [1.90, 2.50, .96], C, round=.10),
            cut("face", [0, 1.1, ZF], [0, 0, 0]),
            cut("left", [-.86, .9, 0], [-7, -82, 0]), cut("right", [.88, .9, 0], [-5, 84, 0]),
            cut("left_shoulder", [-.80, 1.60, 0], [-37, -84, 0]), cut("right_shoulder", [.815, 1.45, 0], [-24, 82, 0]),
            cut("top_left", [-.42, 2.17, 0], [-64, -78, 0]), cut("top_right", [.42, 2.17, 0], [-52, 74, 0]),
            cut("edge_low_left", [-.80, .5, .36], [6, -48, 0]), cut("edge_low_right", [.81, .62, .36], [10, 52, 0]), cut("edge_left", [-.76, 1.35, .34], [-16, -50, 0]), cut("edge_right", [.745, 1.45, .34], [-20, 46, 0]),
            cut("brow", [.12, 2.18, .34], [-52, 8, 0]), cut("side_right_back", [.90, 1.1, -.10], [-12, 108, 0]), cut("side_left_back", [-.90, .9, -.12], [-4, -110, 0]), cut("foot", [.1, .10, .40], [32, -6, 0]),
            cut("back_low", [.2, .45, -.44], [16, 168, 0]), cut("back_left", [-.30, 1.0, -.41], [-8, 222, 0]), cut("back_right", [.34, 1.2, -.40], [-14, 140, 0]), cut("back_top", [-.1, 1.55, -.38], [-32, 190, 0])]
    well = grp("field", [S("cylinder", "top", [0, 1.17, ZF], [1.36, .11, 1.74], G, axis="z"), box("low", [0, .72, ZF], [1.36, 1.02, .11], G, round=0)], mode="sub", blend=.01)
    well["children"][1:] = [box("low", [0, .87, ZF], [1.36, .64, .11], G), box("foot", [0, .42, ZF], [.80, .27, .11], G), cyl("corner", [.40, .565, ZF], .28, .11, G, axis="z", mirror="x")]
    put = lambda u, v, h: (u, v, ZF-.052+h)
    w = .088
    outer = [(-.03, .575, .024), (.06, .645, .038), (.19, .625, .056), (.14, .49, .070), (-.05, .405, .080), (-.30, .365, w), (-.49, .45, w), (-.565, .72, w), (-.575, 1.05, w), (-.53, 1.42, w), (-.37, 1.74, w), (0, 1.90, w),
             (.37, 1.74, w), (.53, 1.42, w), (.575, 1.05, w), (.565, .72, w), (.49, .45, w), (.30, .365, w), (.05, .405, w), (-.12, .49, w), (-.22, .59, .080)]
    v = .078                                                   # the beast: a figure of eight, head and tail at the top; a thin ring binds it
    beastp = [(-.06, 1.64, .075), (-.24, 1.62, v), (-.345, 1.47, v), (-.25, 1.30, v), (0, 1.17, v), (.25, 1.05, v), (.335, .90, v), (.20, .775, v), (0, .80, v*.95), (-.20, .775, v*.9), (-.335, .90, v*.85), (-.25, 1.05, v*.8), (0, 1.17, v*.75),
              (.25, 1.30, v*.7), (.36, 1.46, v*.62), (.27, 1.60, v*.5), (.14, 1.54, v*.42), (.16, 1.44, v*.34)]
    ringp = [((.33+.115*math.cos(4*x))*math.sin(x)*1.0, 1.17+(.33+.115*math.cos(4*x))*math.cos(x)*.80, .044) for x in np.linspace(0, 2*math.pi, 33)]
    knots = weave("band", [outer, beastp, ringp], put, H, amp=.26, step=.06, lift=-.42)
    line = lambda n, pts: spl(n, [(x, y, ZF-.052+.049+(.022 if i in (0, len(pts)-1) else .004), .017) for i, (x, y) in enumerate(pts)], G, .004, mode="sub")
    lines = [line("rim_line", [q[:2] for q in outer[6:17]])]
    def beast(n, at, rot, s, f=1, lap=1):
        """Head in profile, looking to +x (f=1) or -x."""
        kids = [ball("skull", [0, 0, 0], [.25, .20, .13], H), spl("snout", [(.05, .02, .0, .062), (.17, .015, .0, .048), (.26, -.01, .0, .042), (.31, -.06, .0, .030), (.29, -.10, 0, .018)], H, .03),
                spl("jaw", [(.0, -.06, 0, .046), (.12, -.105, 0, .034), (.20, -.155, 0, .026), (.19, -.20, 0, .014)], H, .015), spl("lappet", [(-.03, .06, 0, .048), (-.13, .06+.07*lap, 0, .038), (-.24, .02+.12*lap, 0, .028), (-.28, .09*lap-.03*(1-lap), 0, .015)], H, .015),
                ball("eye_cut", [.045, .025, .06], [.125, .085, .06], G, mode="sub", rotate=[0, 0, -12*f]), ball("eye", [.05, .025, .036], [.060, .054, .05], H)]
        for x in kids:
            if "points" in x: x["points"] = [R([f*p[0], p[1], p[2], p[3]]) for p in x["points"]]
            else: x["at"][0] *= f
        return grp(n, kids, at=[*at, ZF-.040], rotate=rot, size=s)
    heads = [beast("head_outer", [-.27, .60], [0, 0, 4], .95, -1, .3), beast("head_inner", [-.02, 1.64], [0, 0, -12], .86, 1)]
    flakes = [ball(f"flake{i}", at, d, C, mode="sub", blend=.02) for i, (at, d) in enumerate([([1.00, 1.05, .30], [.50, .62, .7]), ([-1.05, .66, .22], [.52, .56, .8]), ([-.90, 1.64, .30], [.44, .42, .7]), ([.74, 2.02, .22], [.46, .40, .7]),
              ([.98, .30, .42], [.44, .44, .5]), ([-.35, .06, .60], [.62, .26, .34]), ([.98, 1.3, -.25], [.4, .6, .5]), ([-.2, 1.0, -.62], [.8, .6, .30])])]
    return ("Mass: one thick block cut by 16 leaning planes on all sides, the front dressed flat. Cut: the field of the carving, sunk 5 cm. Left standing in it: a serpent that frames the field and crosses itself at the foot, "
            "and a second beast knotted inside it, both passing over and under. No runes. Not symmetric.",
            {"schema": 1, "is": "runestone", "depicts": "serpent", "aka": ["memorial stone", "standing stone", "picture stone", "carved stone", "viking stone"], "setting": ["graveyard", "road"], "mount": "ground",
             "layers": {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered"]}}},
            [L("Stone", [grp("Rock", rock+flakes+[well]), *knots, *lines, *heads, box("ground", [0, -.5, 0], [5, 1, 5], C, mode="sub")], .9)])


# ---------------------------------------------------------------- idol
def idol_wood():
    C, G, H = "#97643c", "#573520", "#ac7848"
    body = [box("trunk", [0, .26, 0], [.54, 1.34, .46], C, round=.72), ball("shoulder", [.17, .84, 0], [.24, .20, .40], C, mirror="x", blend=.05)]
    head = [ball("skull", [0, 1.10, -.01], [.44, .62, .42], C), box("face_block", [0, 1.04, .10], [.27, .36, .20], C, round=.5, blend=.06),
            spl("cheekbone", [(.06, 1.085, .195, .030), (.125, 1.085, .165, .040), (.17, 1.10, .09, .04)], C, .03, mirror="x")]
    F0 = Field(head); fr = view([0, 0, 0]); z0 = lambda x, y: float(F0.hit(*fr(x, y))[0][2])
    face = [ball("eye_socket", [.080, 1.150, z0(.08, 1.15)+.012], [.135, .085, .075], G, mode="sub", blend=.025, mirror="x"),
            spl("brow", [(0, 1.185, z0(0, 1.185)+.012, .022), (.05, 1.186, z0(.05, 1.186)+.016, .027), (.11, 1.203, z0(.11, 1.203)+.012, .025), (.150, 1.180, z0(.150, 1.180)-.002, .010)], C, .012, mirror="x"),
            spl("nose", [(0, 1.185, z0(0, 1.185)+.004, .022), (0, 1.12, z0(0, 1.12)+.022, .026), (0, 1.055, z0(0, 1.055)+.042, .034)], C, .012),
            ball("nose_wing", [.030, 1.045, z0(.03, 1.045)+.022], [.050, .050, .07], C, blend=.010, mirror="x"),
            ball("eyeball", [.080, 1.148, z0(.08, 1.148)-.030], [.088, .080, .080], H, mirror="x")]
    ex = z0(.08, 1.148)
    face += [spl("lid_up", [(.030, 1.142, ex+.004, .008), (.055, 1.162, ex+.012, .013), (.085, 1.168, ex+.010, .013), (.118, 1.158, ex-.004, .011), (.135, 1.140, ex-.020, .008)], C, .004, mirror="x"),
             spl("lid_low", [(.030, 1.142, ex+.004, .008), (.060, 1.122, ex+.006, .010), (.095, 1.118, ex+.002, .010), (.135, 1.140, ex-.020, .008)], C, .004, mirror="x"),
             ball("pupil", [.080, 1.148, ex+.012], [.022, .022, .014], G, mode="sub", mirror="x")]
    beard = [spl("beard_side", [(.165, 1.08, .06, .04), (.150, .98, .125, .055), (.10, .87, .165, .065), (.045, .77, .185, .05)], C, .02, mirror="x"),
             spl("beard", [(0, .955, .165, .06), (0, .87, .195, .075), (0, .76, .215, .060), (0, .655, .235, .018)], C, .035)]
    FB = Field(head+beard); zb = lambda x, y: float(FB.hit(*fr(x, y))[0][2])
    lips = [spl("mouth_dark", [(0, .966, zb(0, .966), .016), (.040, .960, zb(.04, .96), .012), (.062, .952, zb(.062, .952), .006)], G, 0, mode="sub", mirror="x"),
            spl("lip_low", [(0, .942, zb(0, .942)+.004, .017), (.032, .945, zb(.032, .945)+.002, .012), (.055, .952, zb(.055, .952), .006)], C, .005, mirror="x"),
            spl("moustache", [(.004, 1.008, zb(0, 1.0)+.018, .021), (.045, .992, zb(.045, .992)+.020, .028), (.095, .945, zb(.095, .945)+.014, .024), (.128, .885, zb(.128, .885)+.004, .008)], H, .004, mirror="x")]
    comb = [drape(FB, f"comb{i}", fr, p, .0085, G, sink=.009, blend=.004) for i, p in enumerate([
        [(.018, .915), (.018, .84), (.012, .76), (.006, .70)], [(.048, .915), (.052, .85), (.038, .77), (.018, .72)], [(.082, .905), (.082, .85), (.062, .78), (.036, .735)], [(.115, .87), (.105, .83), (.085, .785)],])]
    comb += [drape(FB, "nose_fold", fr, [(.052, 1.055), (.078, 1.030), (.100, .998)], .010, G, sink=.009, blend=.005)]
    # helmet
    dome = [ball("dome", [0, 1.265, -.01], [.485, .50, .465], C), box("rim_plane", [0, .77, 0], [2, 1, 2], C, mode="sub")]
    helm = grp("Helmet", dome+[grp("flutes", [box("flute", [0, 1.40, .235], [.012, .36, .06], G, repeat=None)], at=[0, 0, 0])][:0]+[
        S("cylinder", "rim", [0, 1.283, -.01], [.525, .085, .505], C, round=.25), S("cylinder", "rim_line_low", [0, 1.258, -.01], [.60, .5, .58], G, mode="seam", blend=.0001)][:3-0])
    helm["children"] = helm["children"][:3]
    ribs = [grp("ribs", [grp("rib_front", [S("cylinder", "o", [0, 1.265, -.01], [.515, .066, .495*1.0+.02], C, axis="x"), box("up", [0, 1.55, 0], [1, .5, 1], C, mode="intersect")]),
                         grp("rib_side", [S("cylinder", "o", [0, 1.265, -.01], [.515, .066, .515], C, axis="z"), box("up", [0, 1.55, 0], [1, .5, 1], C, mode="intersect")])]),
            cyl("knob", [0, 1.52, -.01], .038, .06, C, round=.4)]
    Fd = Field([ball("dome", [0, 1.265, -.01], [.485, .50, .465], C)]); cy = round_y(-.01)
    hair = [drape(Fd, f"plate_line{i}", cy, [(a, 1.335), (a, 1.39), (a+(45-a)*.25, 1.445), (a+(45-a)*.55, 1.485)], .0085, G, sink=.009, blend=.004) for i, a in enumerate((20, 37, 53, 70))]
    hair += [drape(Fd, f"plate_back{i}", cy, [(a, 1.335), (a, 1.39), (a+(135-a)*.25, 1.445), (a+(135-a)*.55, 1.485)], .0085, G, sink=.009, blend=.004) for i, a in enumerate((110, 127, 143, 160))]
    studs = [ball(f"stud{i}", R([.2625*math.sin(math.radians(a)), 1.283, -.01+.2525*math.cos(math.radians(a))]), [.036, .036, .036], H, **({"mirror": "x"} if a not in (0, 180) else {})) for i, a in enumerate((0, 26, 52, 78, 104, 130, 156, 180))]
    # hair falling from the helmet, cut square on the shoulders
    locks = grp("Hair", [grp("fall", [S("cylinder", "o", [0, 1.07, -.02], [.49, .38, .45], C, round=.05), S("cylinder", "face_gap", [0, 1.05, .22], [.36, 1, .46], C, mode="sub")])])
    Fl = Field([box("p", [0, 0, 0], [.1, .1, .1], C)])
    lines = [grp("lock_lines", [box("l", [0, 1.07, 0], [.014, .34, .03], G, repeat=None)])][:0]
    ln = []
    for i, a in enumerate((72, 88, 104, 120, 136, 152, 168)):
        t = math.radians(a); x, z = .245*math.sin(t), -.02+.225*math.cos(t)
        ln.append(spl(f"lock{i}", [(x, 1.24, z, .010), (x*1.0, 1.07, z, .010), (x*1.0, .885, z, .010)], G, .004, mode="sub", mirror="x"))
    # arms, hands, dress
    arm = [spl("arm", [(.225, .84, -.01, .072), (.262, .68, .02, .078), (.262, .53, .075, .074)], H, .02, mirror="x"), spl("forearm", [(.262, .53, .075, .074), (.215, .495, .185, .066), (.135, .515, .238, .056)], H, .015, mirror="x"),
           spl("cuff", [(.150, .512, .230, .063), (.120, .517, .243, .063)], H, .003, mirror="x"),
           ball("hand", [.090, .520, .250], [.12, .115, .085], C, mirror="x", blend=.006)]
    fingers = [spl(f"finger{i}", [(.085, .558-.026*i, .278, .015), (.050, .556-.026*i, .291, .015), (.022, .553-.026*i, .280, .0135)], C, .003, mirror="x") for i in range(4)]
    thumb = spl("thumb", [(.105, .572, .262, .020), (.072, .592, .275, .018), (.045, .590, .278, .014)], C, .004, mirror="x")
    A = Field(body+arm[:2]); sl = view([.2, .6, .1], 60)
    folds = [drape(A, f"sleeve{i}", sl, p, [.006, .011, .012, .010, .006], G, sink=.008, blend=.010) for i, p in enumerate([[(.0, -.065), (.02, -.080), (.055, -.085), (.10, -.075), (.13, -.05)], [(.02, -.018), (.04, -.032), (.07, -.036), (.11, -.02), (.14, .01)]])]
    B = Field(body); b2 = Field(body+arm[:0])
    dress = [drape(B, "collar", fr, [(.19, .905), (.135, .80), (.065, .705), (0, .635)], .026, H, rise=.020, taper=False),
             drape(B, "hem_band", round_y(0), [(a, .155) for a in range(0, 181, 15)], .022, H, rise=.020, taper=False), drape(B, "belt", round_y(0), [(a, .425) for a in range(0, 181, 15)], .034, H, rise=.024, taper=False),
             box("front_strip", [0, .29, .225], [.095, .25, .05], C, round=.12), box("strip_line", [.030, .29, .255], [.010, .22, .03], G, mode="sub", mirror="x"),
             box("buckle", [0, .425, .25], [.095, .085, .05], H, round=.2), box("buckle_eye", [0, .425, .28], [.050, .042, .03], G, mode="sub"), ball("brooch", [0, .636, .245], [.062, .062, .045], H)]
    ch = [box("foot_cuts", [0, .065, 0], [.012, .13, .03], G)][:0]
    foot = []
    for i, a in enumerate(range(12, 180, 22)):
        p, nn = B.hit(*round_y(0)(a, .07)); foot.append(box(f"foot_cut{i}", R([p[0], .055, p[2]]), [.013, .12, .028], G, mode="sub", mirror="x", rotate=frame(nn, [0, 1, 0])))
    # a closed knot sunk in each side of the skirt, front and back
    knots, wells = [], []; rays = round_y(0)
    core = box("core", [0, .26, 0], [.54-.05, 1.34, .46-.05], G, round=.72)
    for nm, x0, za, zb_, a0, a1 in (("front", .068, .035, .5, 19, 80), ("back", .035, -.5, -.035, 102, 170)):
        wells.append(grp(f"well_{nm}", [box("field", [x0+.3, .2875, (za+zb_)/2], [.6, .205, zb_-za], G), core], mode="sub", mirror="x")); core = dict(core)
        wells[-1]["children"][1] = dict(core, mode="sub")
        def put(u, v, h, rays=rays):
            p, nn = B.hit(*rays(u, .2875+v)); return p+nn*(h-.017)
        # azimuths spaced so that the band moves evenly over the rounded surface
        az = np.linspace(a0, a1, 60); q = np.array([B.hit(*rays(t, .29))[0] for t in az]); ln_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        pos = lambda u: float(np.interp(u, ln_, az)); wd = ln_[-1]
        flatp = [(wd/2+(wd/2-.022)*math.sin(2*x), .078*math.sin(3*x), .0145) for x in np.linspace(0, 2*math.pi, 37)]
        knots += weave(f"knot_{nm}", [flatp], lambda u, v, h: put(pos(u), v, h), H, amp=.55, step=.018, mirror="x")
    base = box("ground", [0, -1, 0], [3, 2, 3], C, mode="sub")
    crack = [grp("crack", [box("k", [0, .33, -.23], [.018, .5, .12], G, rotate=[0, 0, 3])], mode="sub")]
    return ("Mass: a tree trunk (rounded block) that keeps its log shape, head and shoulders blended on it. Cut: eye sockets, comb lines in the beard, hair locks, finger gaps, sunk panels in the skirt, a drying crack at the back. "
            "Added: brow, long nose, lids, moustache, ribbed helmet with studded rim, arms folded over the belt, woven knot in each panel. Mirror x.",
            {"schema": 1, "is": "statue", "depicts": "god", "aka": ["idol", "wooden idol", "carved god", "totem", "wood figure"], "setting": ["shrine", "forest"], "mount": "ground",
             "layers": {"Wood": {"material": "oak", "finish": ["carved"]}}},
            [L("Wood", [grp("Idol", body+[*foot, *wells, *crack, grp("Head", head+face+beard+lips+comb), locks, *ln, helm, *hair, *ribs, *studs, *dress, *knots, *arm, *folds, *fingers, thumb, base])], .7)])


TYPES = {"prow_dragon": "props/vehicles", "prow_spiral": "props/vehicles", "runestone": "props/monuments", "idol_wood": "props/statues"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/he03/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "norse" / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
        json.dump(nums, open(memo, "w"))
