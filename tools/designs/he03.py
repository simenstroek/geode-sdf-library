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
def weave(n, paths, put, c, amp=.6, step=None, chunk=22, **k):
    """paths: [[(u, v, r), ...], ...] (first == last point: a closed ring). put(u, v, h) -> 3D point, h = height of the strand's centre over the ground.
    Crossings alternate over/under along every strand; amp = how far (in radii) a strand rises or dips there."""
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
        pts = [(*put(u, v, amp*r*hh), r) for (u, v, r), hh in zip(q, h)]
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
    C, G, H, E = "#7f4f2e", "#4a2c1a", "#96623a", "#cbb184"
    ly, lz, lr, lw = .95, -.54, 1.50, .46                      # the hull: a lens (two big spheres) whose sharp rim is the stem line
    Rs = (lr*lr+lw*lw)/(2*lw); lx = lw-Rs
    lens = lambda n, o, c, **k: ball(n, [lx, ly, lz], 2*(Rs+o), c, mirror="x", **k)
    gy, gz, g0, gs = 2.08, -.95, 1.43, .235                    # the sheer line and strake laps: circles about one centre
    arc = lambda n, r, c, **k: cyl(n, [0, gy, gz], r, 3, c, axis="x", **k)
    strake = lambda n, i, r1, o, c: grp(n, [lens("side", o, c), arc("lap", r1, c, mode="intersect")])
    hull = [strake(f"strake{i}", i, g0+gs*(i+1), .075-.027*i, [C, H][i % 2]) for i in range(5)]
    hull = grp("Hull", [strake("rail", 0, g0+.085, .115, C)]+hull+[arc("sheer", g0, G, mode="sub"),
        grp("inside", [lens("room", -.075, G), box("floor", [0, 1.62, 0], [4, 3, 6], G, mode="intersect")], mode="sub"),
        box("section", [0, 1, .3], [3, 2, 2.44], G, mode="intersect"),
        grp("top_plane", [box("p", [0, 2, 0], [3, 4, 8], G)], at=[0, 1.29, .60], rotate=[36, 0, 0], mode="sub")])
    ribs = grp("Ribs", [lens("o", -.05, C), lens("i", -.16, C, mode="sub"), arc("under_rail", g0+.03, C, mode="sub"), box("ground", [0, 1, 0], [3, 2, 9], C, mode="intersect"),
                        box("bays", [0, 1, -.45], [3, 3, .09], C, mode="intersect", repeat=lin(1, 1, 2, 0, 0, .5))])
    keel = box("floor_boards", [0, .06, -.42], [.44, .12, 1.0], C)
    a = lambda y: lz+math.sqrt(1.38**2-(y-ly)**2)
    stem = flat("Stem", [(0, y, a(y), .14) for y in (-.12, .15, .45, .75, 1.05, 1.35, 1.6)], .10, C)
    base = box("ground", [0, -.5, 0], [4, 1, 6], G, mode="sub")
    # neck
    NP = [(1.12, .80, .13), (1.38, .72, .22), (1.66, .575, .262), (2.02, .435, .258), (2.38, .385, .24), (2.68, .43, .235), (2.90, .55, .22)]
    neck = Path(NP); px = lambda y: .172+(2.5-y)*.075; tilt = math.degrees(math.atan(.075))
    plane = lambda n, d, c, **k: grp(n, [box("half", [1, 0, 0], [2, 8, 8], c)], at=[px(2)-d, 2, 0], rotate=[0, 0, tilt], **k)   # everything outside the side face, sunk by d
    nk = grp("Neck", [spl("sweep", [(0, *p) for p in NP], C), grp("sides", [plane("s", 0, C)], mirror="x", mode="sub", blend=.02)])
    panel = grp("panel", [spl("well", [(0, y, z, r-.052) for y, z, r in NP[1:-1]], G), plane("depth", .04, G, mode="intersect")], mirror="x", mode="sub", blend=.006)
    s0, s1 = neck.find(1.50, .66), neck.find(2.60, .41); m = 4
    def put(u, v, h):
        y, z = neck.off(u, v); return (px(y)-.033+h, y, z)
    st = []
    for q in (1, -1): st.append([(s0+(s1-s0)*t, q*.62*(neck.at(s0+(s1-s0)*t)[2]-.05)*math.sin(math.pi*m*t)*(1.0), .030) for t in np.linspace(.0, 1, 8*m+1)])
    for i in range(m):
        d = s0+(s1-s0)*(i+.5)/m; w = .100
        st.append([(d+.115*math.cos(x), .125*math.sin(x), .022) for x in np.linspace(.3, 2*math.pi+.3, 13)])
    knots = weave("strand", st, put, H, amp=.55, mirror="x")
    crest = grp("Crest", [hook(f"fin{i}", neck, d, 1, .20+.02*math.sin(i*2), .085, C, -1, 0) for i, d in enumerate(np.linspace(neck.find(1.55, .62), neck.len-.06, 8))]
                +[box("thin", [0, 0, 0], [.10, 9, 9], C, mode="intersect", blend=.015)])
    # head
    head = [ball("skull", [0, 2.88, .60], [.50, .48, .62], C), ball("jaw_muscle", [.09, 2.64, .62], [.34, .52, .46], C, mirror="x", blend=.05),
            spl("snout", [(0, 2.95, .72, .20), (0, 2.90, 1.0, .155), (0, 2.82, 1.26, .125), (0, 2.80, 1.46, .115)], C, .06),
            spl("upper_jaw", [(.13, 2.73, .80, .10), (.125, 2.72, 1.08, .075), (.10, 2.70, 1.32, .07), (0, 2.70, 1.48, .08)], C, .04, mirror="x"),
            spl("jawbone", [(.17, 2.56, .62, .13), (.145, 2.41, .90, .082), (.10, 2.31, 1.14, .066), (0, 2.27, 1.31, .075)], C, .04, mirror="x"),
            ball("jaw_floor", [0, 2.40, .92], [.24, .16, .75], C, blend=.04, rotate=[17, 0, 0])]
    F = Field(head)
    nose = [ball("nose", [0, 2.86, 1.49], [.25, .17, .20], C, blend=.03), ball("nose_wing", [.10, 2.87, 1.48], [.145, .16, .20], C, blend=.02, mirror="x"),
            spl("nose_curl", [(.05, 2.95, 1.40, .03), (.12, 2.98, 1.36, .034), (.165, 2.92, 1.33, .028), (.15, 2.86, 1.35, .018)], C, .012, mirror="x"),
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
    ear = [grp("ear", [spl("shell", [(0, -.06, 0, .085), (.01, .10, -.03, .090), (.02, .27, -.10, .055), (.01, .43, -.20, .014)], C),
                       spl("hollow", [(.045, .02, .075, .035), (.05, .13, .045, .046), (.045, .25, -.02, .030), (.03, .34, -.09, .010)], G, .01, mode="sub")], at=[.185, 3.05, .46], rotate=[0, 20, -14], mirror="x", blend=.03)]
    teeth = []
    for i, z in enumerate((.985, 1.075, 1.165, 1.25)):
        teeth.append(spl(f"tooth_up{i}", [(.135-.012*i, 2.65, z, .030), (.133-.012*i, 2.585, z+.012, .012)], E, 0, mirror="x"))
        teeth.append(spl(f"tooth_low{i}", [(.140-.014*i, 2.415-.034*i, z-.02, .028), (.138-.014*i, 2.475-.034*i, z-.005, .011)], E, 0, mirror="x"))
    teeth += [spl("fang_up", [(.095, 2.68, 1.375, .040), (.098, 2.58, 1.40, .030), (.095, 2.49, 1.39, .010)], E, 0, mirror="x"), spl("incisor", [(.030, 2.65, 1.505, .028), (.030, 2.585, 1.52, .013)], E, 0, mirror="x"),
              spl("fang_low", [(.072, 2.29, 1.275, .038), (.075, 2.39, 1.305, .027), (.070, 2.47, 1.29, .010)], E, 0, mirror="x")]
    tongue = [spl("tongue", [(0, 2.50, .80, .08), (0, 2.45, 1.0, .068), (0, 2.42, 1.16, .055), (0, 2.47, 1.30, .042), (0, 2.55, 1.37, .018)], "#8a3b28")]
    beard = [spl("chin_barb", [(0, 2.27, 1.22, .062), (0, 2.17, 1.20, .046), (0, 2.09, 1.12, .012)], C, .02), spl("jaw_barb", [(.09, 2.36, .98, .06), (.10, 2.24, .95, .044), (.10, 2.15, .86, .012)], C, .02, mirror="x")]
    hd = grp("Head", head+nose+lip[:0]+[mouth]+lip+eye+lines+[jaw_curl]+ear+beard+teeth, blend=.07)
    # the band that ends the planking and the nails
    body = Field([hull, stem, nk]); band = drape(body, "end_band", side, sd((.405, 1.425), (.48, 1.38), (.58, 1.305), (.72, 1.20), (.90, 1.07)), .050, C, rise=.036, taper=False)
    def nail(n, z, y, col="#5a5d61"):
        p, nn = body.hit(*side(-z, y)); return ball(n, R(p), [.055, .055, .035], col, mirror="x", rotate=frame(nn, [0, 1, 0]))
    nails = []
    for i in range(1, 5):
        for j, th in enumerate(np.linspace(8+3*i, 47-3*i, 4)):
            r = g0+gs*i-.055; z, y = gz+r*math.sin(math.radians(th)), gy-r*math.cos(math.radians(th))
            if y > .06: nails.append(nail(f"nail{i}{j}", z, y))
    nails += [nail(f"stem_nail{j}", a(y)+.02, y) for j, y in enumerate((.25, .62, .98))]
    turn = lambda n, sh: grp(n, [grp("t", sh, rotate=[0, 90, 0])], at=[-.32, 0, 0])
    return ("Mass: hull = a lens of two big spheres, cut at the sheer line, hollowed, sawn flat at the back; stem = a curved plank; neck = a fat curved sweep between two leaning flat faces; head = blended masses. "
            "Cut: sunk panel on the neck, mouth as one wedge, sockets, nostrils, folds. Strakes: the same lens a little thicker for each higher strake, so they lap. "
            "Added: ring chain woven over and under in the panel, crest fins, teeth, tongue, ears, nails. Mirror across the keel.",
            {"schema": 1, "is": "ship_prow", "depicts": "dragon", "aka": ["dragon head", "figurehead", "longship prow", "viking ship", "dragon ship"], "style": ["dragon"], "setting": ["ship", "harbour"], "mount": "ground",
             "layers": {"Wood": {"material": "oak", "finish": ["carved"]}, "Metal": {"material": "iron"}}},
            [L("Wood", [turn("Prow", [hull, ribs, keel, stem, base, nk, panel, *knots, crest, hd, *tongue, band])], .7), L("Metal", [turn("Nails", nails)], .5, 1)])


# ---------------------------------------------------------------- spiral stem
def prow_spiral():
    C, G, H = "#865432", "#4d2f1c", "#9d6a40"
    SP = [(-.35, .02, .72), (.0, .10, .60), (.35, .165, .50), (.70, .15, .41), (1.05, .07, .335), (1.42, -.13, .265), (1.88, -.36, .205), (2.32, -.47, .185), (2.72, -.36, .172), (2.99, -.05, .16), (2.93, .31, .142), (2.62, .47, .122),
          (2.34, .33, .105), (2.27, .08, .09), (2.46, -.07, .078), (2.63, .07, .068), (2.56, .21, .07)]
    path = Path(SP); px = lambda y: .165-.020*y; tilt = math.degrees(math.atan(.020))
    plane = lambda n, d, c, **k: grp(n, [box("half", [1, 0, 0], [2, 9, 9], c)], at=[px(1.5)-d, 1.5, 0], rotate=[0, 0, tilt], **k)
    sweep = grp("Stem", [spl("sweep", [(0, *p) for p in SP], C), grp("sides", [plane("s", 0, C)], mirror="x", mode="sub", blend=.02)])
    ground = box("ground", [0, -.5, 0], [4, 1, 6], G, mode="sub")
    end = next(i for i, p in enumerate(SP) if p[0] == 2.62)
    well = [(0, y, z, max(r-.05, .02)) for y, z, r in SP[3:end+1]]; well[-1] = (*well[-1][:3], .03)
    # the arch that ends the carved field: everything under it is plain boarding
    arch = lambda n, r, c, **k: S("cylinder", n, [0, .10, .10], [2*r, 4, 1.72*r], c, axis="x", **k)
    panel = grp("panel", [spl("well", well, G), plane("depth", .04, G, mode="intersect"), arch("arch", 1.0, G, mode="sub")], mirror="x", mode="sub", blend=.006)
    s0, s1 = path.find(1.20, .0), path.find(2.68, .46)
    def put(u, v, h):
        y, z = path.off(u, v); return (px(y)-.034+h, y, z)
    # a serpent in a wave, and a thinner one looping round it
    m = 9; A, B = [], []; room = lambda d: path.at(d)[2]-.05
    for t in np.linspace(0, 1, 6*m+1):
        d = s0+(s1-s0)*t; A.append((d, .60*room(d)*math.sin(math.pi*m*t), .15*room(d)+.012))
    for t in np.linspace(.02, .97, 12*m+1):
        d = s0+(s1-s0)*t; w = room(d); f = math.pi*m*t
        B.append((d+.40*w*math.sin(2*f), -.62*w*math.sin(f)*1.0, .10*w+.009))
    knots = weave("strand", [A, B], put, H, amp=.6, mirror="x")
    leaves = [hook(f"leaf{i}", path, d, 1, .15+.03*(i % 2), .075, C, 1, 0) for i, d in enumerate(np.linspace(path.find(2.60, -.42), path.find(2.45, .42), 7))]
    tendril = [spl("tendril", [(0, 2.33, .30, .085), (0, 2.16, .17, .082), (0, 1.95, .04, .080), (0, 1.74, .05, .074), (0, 1.62, .20, .066), (0, 1.70, .36, .058), (0, 1.83, .32, .060)], C),
               spl("leaf_low", [(0, 2.36, .38, .08), (0, 2.18, .47, .055), (0, 2.02, .56, .013)], C, .02), spl("leaf_neck", [(0, 2.05, .09, .06), (0, 1.98, .22, .045), (0, 1.99, .33, .012)], C, .02)]
    extra = grp("Leaves", leaves+tendril+[box("faces", [0, 0, 0], [.17, 9, 9], C, mode="intersect", blend=.02)])
    side = view([0, 0, 0], 90); F = Field([sweep])
    band = grp("Band", [spl("sweep", [(0, y, z, r+.012) for y, z, r in SP[1:7]], C), grp("sides", [plane("s", -.035, C)], mirror="x", mode="sub", blend=.012), arch("o", 1.03, C, mode="intersect"), arch("i", .89, C, mode="sub", blend=.012)])
    # boards under the arch
    grooves = [drape(F, f"board{i}", side, [(-(z0+(z1-z0)*t+bend*math.sin(math.pi*t)), y) for t, y in zip(np.linspace(0, 1, 5), np.linspace(.0, .98, 5))], .024, G, sink=.024, taper=False, blend=.008)
               for i, (z0, z1, bend) in enumerate([(-.22, -.02, .10), (.12, .17, .05), (.42, .36, .03)])]
    eye = [grp("eye", [cyl("boss", [0, 0, 0], .10, .24, C, axis="x", round=.3), cyl("ring", [0, 0, 0], .058, .5, G, axis="x", mode="seam", blend=.014)], at=[0, 2.55, .20])]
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
    C, G, H = "#8f8d84", "#5d5b54", "#a5a298"
    ZF = .42                                                   # the dressed face
    def cut(n, at, rot, c=C): return grp(n, [box("p", [0, 0, 2], [6, 6, 4], c)], at=at, rotate=rot, mode="sub", blend=.03)   # removes what lies in front (+z) of a turned plane
    rock = [box("block", [0, 1.15, 0], [1.90, 2.50, .96], C, round=.10),
            cut("face", [0, 1.1, ZF], [0, 0, 0]),
            cut("left", [-.86, .9, 0], [-7, -82, 0]), cut("right", [.88, .9, 0], [-5, 84, 0]),
            cut("left_shoulder", [-.80, 1.52, 0], [-34, -84, 0]), cut("right_shoulder", [.80, 1.62, 0], [-39, 80, 0]),
            cut("top_left", [-.42, 2.17, 0], [-62, -78, 0]), cut("top_right", [.36, 2.22, 0], [-66, 70, 0]),
            cut("edge_low_left", [-.80, .5, .36], [6, -48, 0]), cut("edge_low_right", [.81, .62, .36], [10, 52, 0]), cut("edge_left", [-.76, 1.35, .34], [-16, -50, 0]), cut("edge_right", [.745, 1.45, .34], [-20, 46, 0]),
            cut("brow", [.12, 2.18, .34], [-52, 8, 0]), cut("foot", [.1, .10, .40], [32, -6, 0]),
            cut("back_low", [.25, .6, -.40], [4, 171, 0]), cut("back_left", [-.42, .9, -.36], [-6, 214, 0]), cut("back_right", [.52, 1.2, -.34], [-13, 146, 0]), cut("back_top", [0, 1.8, -.30], [-34, 186, 0])]
    well = grp("field", [S("cylinder", "top", [0, 1.17, ZF], [1.36, .11, 1.74], G, axis="z"), box("low", [0, .72, ZF], [1.36, 1.02, .11], G, round=0)], mode="sub", blend=.01)
    well["children"][1] = grp("low", [box("b", [0, .74, ZF], [1.36, .90, .11], G), *[grp(f"c{i}", [box("q", [0, 0, 0], [.5, .5, 1], G)], at=[.68, .29, ZF], rotate=[0, 0, 45], mode="sub", mirror="x") for i in range(1)]])
    put = lambda u, v, h: (u, v, ZF-.047+h)
    w = .058
    outer = [(-.02, .80, .024), (.13, .74, .034), (.14, .60, .044), (.0, .47, .052), (-.26, .375, w), (-.48, .43, w), (-.575, .68, w), (-.585, 1.02, w), (-.54, 1.38, w), (-.38, 1.72, w), (0, 1.905, w),
             (.38, 1.72, w), (.54, 1.38, w), (.585, 1.02, w), (.575, .68, w), (.48, .43, w), (.26, .375, w), (0, .47, w), (-.15, .60, w), (-.19, .72, .060)]
    v = .044; f = np.linspace(.36, 2*math.pi-.30, 44)
    inner = [(.385*math.sin(2*x), 1.24+.43*math.cos(3*x)*(1 if math.cos(3*x) > 0 else .86), v*(1 if i < 30 else 1-.5*(i-30)/13)) for i, x in enumerate(f)]
    knots = weave("band", [outer, inner], put, H, amp=.42, step=.055)
    def beast(n, at, rot, s):
        z = ZF-.03
        kids = [ball("skull", [0, 0, 0], [.24, .19, .12], H), spl("snout", [(.05, .01, .0, .060), (.17, .0, .0, .046), (.25, -.035, .0, .040), (.27, -.075, .0, .022)], H, .03),
                spl("jaw", [(.02, -.055, 0, .042), (.13, -.085, 0, .030), (.20, -.125, 0, .016)], H, .02), spl("crest", [(-.02, .06, 0, .045), (-.12, .12, 0, .034), (-.22, .10, 0, .013)], H, .015),
                S("sphere", "eye_cut", [.035, .02, .055], [.115, .075, .05], G, mode="sub"), ball("eye", [.04, .02, .032], [.055, .050, .05], H)]
        for x in kids:
            if "points" in x: x["points"] = [R([p[0], p[1], p[2], p[3]]) for p in x["points"]]
        return grp(n, kids, at=[*at, z], rotate=rot, size=s)
    heads = [beast("head_outer", [-.20, .80], [0, 0, 70], 1.0), beast("head_inner", [inner[0][0]-.06, inner[0][1]+.05], [0, 180, 0], 1.0)]
    return ("Mass: one thick block cut by 16 leaning planes on all sides, the front dressed flat. Cut: the field of the carving, sunk 5 cm. Left standing in it: a serpent that frames the field and crosses itself at the foot, "
            "and a second beast knotted inside it, both passing over and under. No runes. Not symmetric.",
            {"schema": 1, "is": "runestone", "depicts": "serpent", "aka": ["memorial stone", "standing stone", "picture stone", "carved stone", "viking stone"], "setting": ["graveyard", "road"], "mount": "ground",
             "layers": {"Stone": {"material": "granite", "finish": ["carved"], "condition": ["weathered"]}}},
            [L("Stone", [grp("Rock", rock+[well]), *knots, *heads, box("ground", [0, -.5, 0], [5, 1, 5], C, mode="sub")], .9)])


# ---------------------------------------------------------------- idol
def idol_wood():
    C, G, H = "#8a5a36", "#4f301d", "#9f6c42"
    body = [box("trunk", [0, .46, 0], [.54, .94, .46], C, round=.72), ball("shoulder", [.17, .84, 0], [.24, .20, .40], C, mirror="x", blend=.05)]
    head = [ball("skull", [0, 1.10, -.01], [.44, .62, .42], C), box("face_block", [0, 1.04, .10], [.27, .36, .20], C, round=.5, blend=.06),
            spl("cheekbone", [(.06, 1.085, .195, .030), (.125, 1.085, .165, .040), (.17, 1.10, .09, .04)], C, .03, mirror="x")]
    F0 = Field(head); fr = view([0, 0, 0]); z0 = lambda x, y: float(F0.hit(*fr(x, y))[0][2])
    face = [ball("eye_socket", [.080, 1.150, z0(.08, 1.15)+.012], [.135, .085, .075], G, mode="sub", blend=.025, mirror="x"),
            spl("brow", [(0, 1.185, z0(0, 1.185)+.012, .022), (.05, 1.198, z0(.05, 1.198)+.014, .026), (.11, 1.205, z0(.11, 1.205)+.010, .024), (.165, 1.17, z0(.165, 1.17)+.0, .015)], C, .012, mirror="x"),
            spl("nose", [(0, 1.185, z0(0, 1.185)+.004, .022), (0, 1.12, z0(0, 1.12)+.022, .026), (0, 1.055, z0(0, 1.055)+.042, .034)], C, .012),
            ball("nose_wing", [.030, 1.045, z0(.03, 1.045)+.022], [.050, .050, .07], C, blend=.010, mirror="x"),
            ball("eyeball", [.080, 1.148, z0(.08, 1.148)-.030], [.088, .080, .080], H, mirror="x")]
    ex = z0(.08, 1.148)
    face += [spl("lid_up", [(.030, 1.142, ex+.004, .008), (.055, 1.170, ex+.010, .012), (.085, 1.176, ex+.008, .012), (.118, 1.160, ex-.004, .010), (.135, 1.140, ex-.020, .008)], C, .004, mirror="x"),
             spl("lid_low", [(.030, 1.142, ex+.004, .008), (.060, 1.122, ex+.006, .010), (.095, 1.118, ex+.002, .010), (.135, 1.140, ex-.020, .008)], C, .004, mirror="x"),
             ball("pupil", [.080, 1.148, ex+.012], [.024, .026, .022], G, mode="sub", mirror="x")]
    beard = [spl("beard_side", [(.165, 1.08, .06, .04), (.150, .98, .125, .055), (.10, .87, .165, .065), (.045, .77, .185, .05)], C, .02, mirror="x"),
             spl("beard", [(0, .955, .165, .06), (0, .87, .195, .075), (0, .76, .215, .060), (0, .655, .235, .018)], C, .035)]
    FB = Field(head+beard); zb = lambda x, y: float(FB.hit(*fr(x, y))[0][2])
    lips = [spl("mouth_dark", [(0, .966, zb(0, .966), .016), (.040, .960, zb(.04, .96), .012), (.062, .952, zb(.062, .952), .006)], G, 0, mode="sub", mirror="x"),
            spl("lip_low", [(0, .942, zb(0, .942)+.004, .017), (.032, .945, zb(.032, .945)+.002, .012), (.055, .952, zb(.055, .952), .006)], C, .005, mirror="x"),
            spl("moustache", [(.004, 1.008, zb(0, 1.0)+.018, .021), (.045, .992, zb(.045, .992)+.020, .028), (.095, .945, zb(.095, .945)+.014, .024), (.128, .885, zb(.128, .885)+.004, .008)], H, .004, mirror="x")]
    comb = [drape(FB, f"comb{i}", fr, p, .0085, G, sink=.009, blend=.004) for i, p in enumerate([
        [(.018, .915), (.018, .84), (.012, .76), (.006, .70)], [(.048, .915), (.052, .85), (.038, .77), (.018, .72)], [(.082, .905), (.082, .85), (.062, .78), (.036, .735)], [(.115, .87), (.105, .83), (.085, .785)],])]
    comb += [drape(FB, "nose_fold", fr, [(.052, 1.055), (.078, 1.030), (.100, .998)], .010, G, sink=.009, blend=.005), drape(FB, "frown", fr, [(.012, 1.215), (.016, 1.19), (.014, 1.17)], .008, G, sink=.012, blend=.004)]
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
           ball("hand", [.072, .525, .250], [.125, .098, .085], C, mirror="x", blend=.006, rotate=[0, 12, 8])]
    fingers = [box(f"finger{i}", [.050, .553-.024*i, .295], [.085, .0085, .05], G, mode="sub", mirror="x", rotate=[0, 12, 8]) for i in range(1, 3)]
    thumb = spl("thumb", [(.10, .562, .262, .018), (.060, .580, .272, .017), (.030, .582, .272, .013)], C, .004, mirror="x")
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
    knots, wells = [], []
    for nm, az in (("front", 46), ("back", 134)):
        rays = round_y(0); wy, wa = .098, 31 if nm == "front" else 36
        def put(u, v, h, az=az, rays=rays):
            p, nn = B.hit(*rays(az+u*180/math.pi/.27, .290+v)); q = p+nn*(h-.004); return q
        wells.append(drape(B, f"well_{nm}", lambda a, y: rays(a, y), [(az+x*wa*.80, .290+y*.070) for x, y in ((-1, 1), (1, 1), (1, .33), (-1, .33), (-1, -.33), (1, -.33), (1, -1), (-1, -1))], .040, G, sink=.024, taper=False))
        a = wa/180*math.pi*.27*.80
        knots += weave(f"knot_{nm}", [[(a*math.sin(2*x+.0), .076*math.sin(3*x+.8), .0125) for x in np.linspace(0, 2*math.pi, 37)]], put, H, amp=.6, step=.017, mirror="x")
    neck_cut = drape(Field(body), "yoke", round_y(0), [(a, .80) for a in range(60, 181, 15)], .010, G, sink=.010, taper=False)
    base = box("ground", [0, -.5, 0], [3, 1, 3], C, mode="sub")
    crack = [grp("crack", [box("k", [0, .33, -.23], [.018, .5, .12], G, rotate=[0, 0, 3])], mode="sub")]
    return ("Mass: a tree trunk (rounded block) that keeps its log shape, head and shoulders blended on it. Cut: eye sockets, comb lines in the beard, hair locks, finger gaps, sunk panels in the skirt, a drying crack at the back. "
            "Added: brow, long nose, lids, moustache, ribbed helmet with studded rim, arms folded over the belt, woven knot in each panel. Mirror x.",
            {"schema": 1, "is": "statue", "depicts": "god", "aka": ["idol", "wooden idol", "carved god", "totem", "wood figure"], "setting": ["shrine", "forest"], "mount": "ground",
             "layers": {"Wood": {"material": "oak", "finish": ["carved"]}}},
            [L("Wood", [grp("Idol", body+[neck_cut, *foot, *wells, *crack, grp("Head", head+face+beard+lips+comb), locks, *ln, helm, *hair, *ribs, *studs, *dress, *knots, *arm, *fingers, thumb, base])], .7)])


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
