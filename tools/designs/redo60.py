"""REDO 60: seahorse, jellyfish, starfish, shrimp; eel, catfish, tuna, tadpole, snail.
Usage: python tools/designs/redo60.py [name ...]   (writes the candidate; no name: all). Needs GEODE_EXE (`out` measures each piece once to centre it).
Shared: `web` (a fin of any outline: rays with thin panels between them), `Path` (a curve with radii and a frame), `body3` (deep oval body from three tubes)."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe
from people import basis, spl, unit, V, put, rod
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip
from redo18 import eye_pair
from redo30 import facing, line, fin
from redo46 import head_group, solid
from redo54 import out, FUR
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade


def web(n, grid, t, c, cr=None, r=.02, r1=.012, cover=.93, lap=1.10, every=1, end=1.0, **k):
    """A fin: grid[i] = the points of ray i from root to tip. Thin tapered panels between the rays, the rays as proud ribs that stand out a little past the edge."""
    G = [[V(*p) for p in g] for g in grid]; o = []; K = len(G[0])-1
    for i, (a, b) in enumerate(zip(G, G[1:])):
        for j in range(K):
            a0, a1, b0, b1 = a[j], a[j+1], b[j], b[j+1]; q = cover if j == K-1 else 1.02; a1, b1 = a0+(a1-a0)*q, b0+(b1-b0)*q
            p, e = (a0+b0)/2, (a1+b1)/2; y = unit(e-p); x = (b0-a0)+(b1-a1); x = unit(x-y*(x@y)); w0, w1 = abs((b0-a0)@x), abs((b1-a1)@x); wd = max(w0, w1); wn = min(w0, w1); y = y if w1 <= w0 else -y
            M = np.column_stack([x, y, np.cross(x, y)]); f = max(wn/wd, .12)
            o.append({**box(f"web{i}_{j}", R((p+e)/2), R([wd*lap, np.linalg.norm(e-p)*1.03, t]), c, round=.2, rotate=euler(M)), "cone": round(1-f, 3)})
    for i, g in enumerate(G):
        g = [*g[:-1], g[-2]+(g[-1]-g[-2])*end]
        if i % every == 0: m = len(g); o.append(spl(f"ray{i}", [(*p, r+(r1-r)*j/(m-1)) for j, p in enumerate(g)] if m > 2 else [(*g[0], r), (*((g[0]+g[1])/2), (r+r1)/2), (*g[1], r1)], cr or c, .004))
    return grp(n, o, **k)
def foot_cuts(rk, half, c, seed, m=7):
    """Slanting planes round the foot of a boulder, so that its sides do not stand like walls."""
    g = np.random.default_rng(seed); at = rk["at"]
    for i in range(m):
        a = 2*math.pi*(i+g.uniform(-.25, .25))/m; e = g.uniform(.25, .5); v = V(math.cos(a)*math.cos(e), math.sin(e), math.sin(a)*math.cos(e)); q = 1/np.linalg.norm(V(v[0], 0, v[2])/V(half[0], 1, half[1]))*g.uniform(.92, 1.0); f = rot(B.frame(v, (0, 1, 0))); rk["children"].insert(-1, box(f"foot{i}", R(V(0, 0, 0)+v*(q+2)), [4, 4, 4], c, mode="sub", blend=.02, rotate=euler(f)))
    return rk
def fan(roots, tips, m, bow=None, long=None, K=2):
    """Grid for `web`: m rays from the line `roots` to the line `tips`; bow: how far the middle of a ray moves out; long: factor of the length per ray."""
    a, b = curve([(*p, 0) for p in roots], 12)[:, :3], curve([(*p, 0) for p in tips], 12)[:, :3]; g = lambda c, u: V([np.interp(u*(len(c)-1), range(len(c)), c[:, q]) for q in range(3)]); o = []
    for i in range(m):
        u = i/(m-1); p, q = g(a, u), g(b, u); f = long[i % len(long)] if long else 1; q = p+(q-p)*f; w = V(*(bow(u) if callable(bow) else (0, 0, 0) if bow is None else bow)); o.append([p+(q-p)*s+w*4*s*(1-s) for s in np.linspace(0, 1, K+1)])
    return o
def round_eye(F, at, az, el, r, iris, lid, rim, pupil=.60, face=.12, out=0, sink=.42, look_=(0, 0)):
    """Fish eye: a ball in a low round lid with a thin dark rim. Drawn at radius 1 in a group of size r. -> (coat, eyes), both mirrored."""
    P, N = F.hits([look(at, az, el)(0, 0)]); P, N = P[0], N[0]; d = unit(N*(1-face)+V(math.sin(math.radians(az))*.8, .05, 1)*face); y = unit(V(0, 1, 0)-d*d[1]); M = np.column_stack([np.cross(y, d), y, d]); c = P-d*(sink-out)*r; h = 1.16; a = .90
    T = np.linspace(0, 2*math.pi, 15); ring = spl("rim", [(a*math.cos(t), a*math.sin(t), math.sqrt(h*h-a*a)+.005, .062) for t in T], rim); disc = lambda n, q, w, c_, x=0, y_=0: grp(n, [ball("shell", [0, 0, 0], 2*(1+w), c_), cyl("disc", [x, y_, 1], q, 2, c_, axis="z", mode="intersect")])
    coat = put("eye", M, c, [ball("lid", [0, 0, 0], 2*h, lid), cyl("opening", [0, 0, 1.05], a, 2.1, rim, axis="z", mode="sub"), ring], size=r, blend=r*.22, **m_); eyes = put("eye", M, c, [ball("ball", [0, 0, 0], 2, iris), disc("pupil", pupil, .025, "#100d0b", *look_), disc("light", .15, .05, "#f6f3ea", -.24, .34)], size=r, **m_); return [coat], [eyes]
class Path:
    """Points (x, y, z, radius...) with everything read by the share s of the length: P(s) -> point, T direction, r radius (or column q)."""
    def __init__(t, pts, m=16):
        t.c = np.vstack([np.column_stack([curve([(*p[:3], 0) for p in pts], m)[:, :3], *[curve([(p[j], 0, 0, 0) for p in pts], m)[:, 0] for j in range(3, len(pts[0]))]])]); d = np.linalg.norm(np.diff(t.c[:, :3], axis=0), axis=1); t.s = np.r_[0, np.cumsum(d)]; t.l = t.s[-1]; t.s = t.s/t.l
    def __call__(t, s): return V(*[np.interp(s, t.s, t.c[:, i]) for i in range(3)])
    def r(t, s, q=3): return float(np.interp(s, t.s, t.c[:, q]))
    def T(t, s, e=.012): return unit(t(min(1, s+e))-t(max(0, s-e)))
def sand(size, c, c2, seed=1, at=(0, 0), ripples=4, stones=()):
    """A low mound of sand with a few soft ripples and pebbles pressed in."""
    a, h, b = size; m = [ball("mound", [at[0], 0, at[1]], [a, 2*h, b], c), ball("drift", R([at[0]+a*.16, 0, at[1]+b*.12]), R([a*.62, 1.45*h, b*.58]), c, blend=h*.5), ball("drift2", R([at[0]-a*.20, 0, at[1]-b*.16]), R([a*.56, 1.3*h, b*.54]), c, blend=h*.5)]; F = B.Hide(m[:1]); g = np.random.default_rng(seed)
    for i in range(ripples):
        z = b*(-.33+.66*(i+.5)/ripples)+at[1]; w = a*.30*math.sqrt(max(.1, 1-((z-at[1])/(b*.5))**2)); m.append(B.lay(f"ripple{i}", F, over, [(at[0]+w*x+g.uniform(-.02, .02)*a, z+b*.03*(-1)**j) for j, x in enumerate((-1, -.35, .35, 1))], [h*.10, h*.16, h*.16, h*.10], -h*.03, c2 if i % 2 else c, h*.12))
    return m+[ball(f"pebble{i}", R([x, y, z]), R(s), q, rotate=[8, 40*i, 6], blend=.004) for i, (x, y, z, s, q) in enumerate(stones)]


# ================================================================ seahorse (1 unit = 10 cm)
def seahorse():
    C, RI, C2, FI, FR, SA, SA2, WE, WE2, N = "#eba53f", "#f4bd58", "#d58a2a", "#f7dfa2", "#e6b765", "#dcc596", "#cfb585", "#5f9a57", "#7cb56c", "#7a4417"
    # trunk and tail: (y, z, half width, half depth), then the curl round the weed
    tr = [(2.22, -.05, .110, .125), (2.06, -.16, .118, .140), (1.87, -.205, .135, .165), (1.66, -.165, .165, .215), (1.45, -.095, .186, .258), (1.24, -.075, .180, .250), (1.05, -.125, .150, .192), (.89, -.200, .118, .138), (.73, -.255, .098, .108), (.56, -.268, .084, .088)]
    cy, cz = .515, .150
    for a, q, r in ((200, .385, .077), (232, .355, .071), (270, .325, .065), (315, .290, .059), (0, .255, .053), (50, .222, .047), (100, .190, .041), (150, .158, .036), (205, .130, .031), (262, .110, .026), (318, .098, .020)): t = math.radians(a); tr.append((cy+q*math.sin(t), cz+q*math.cos(t), r, r))
    P = Path([(0, y, z, w, d) for y, z, w, d in tr]); fr = lambda s: unit(np.cross(V(1, 0, 0), P.T(s))*-1)      # fr: the belly side
    ss = np.r_[np.linspace(0, .52, 15), np.linspace(.56, 1, 13)]
    body = [spl("core", [(*P(s), P.r(s)*.955) for s in ss], C)]
    if fr(.2)[2] < 0: fr = (lambda g: lambda s: -g(s))(fr)
    st = np.linspace(0, .47, 12)
    for g, nm in ((1, "belly"), (-1, "back")): body.append(spl(nm, [(*(P(s)+fr(s)*g*max(0, P.r(s, 4)*.955-P.r(s)*.88)), P.r(s)*.88) for s in st], C, .05))
    def at(s, ang, k=1.0):
        """Point on the oval of the ring at s, ang degrees from the belly to the +x side."""
        a = math.radians(ang); w, d = P.r(s)*k, P.r(s, 4)*k; f = fr(s); n = unit(V(1, 0, 0)*math.sin(a)/w+f*math.cos(a)/d); return P(s)+V(1, 0, 0)*w*math.sin(a)+f*d*math.cos(a), n
    # bony rings: a flat oval band at every step, crossed by ridges; a knob where they meet
    rg, kn = [], []; s = .045; i = 0; stops = []
    while s < .985: stops.append(s); s += max(.0185, .034*(P.r(s, 4)/.25)**.45); i += 1
    for i, s in enumerate(stops):
        w, d, h = P.r(s), P.r(s, 4), max(.022, .034*P.r(s)/.18); M = np.column_stack([V(1, 0, 0), P.T(s), np.cross(V(1, 0, 0), P.T(s))]); rg.append({**S("cylinder", f"ring{i}", R(P(s)), R([2*w*1.035+.006, h, 2*d*1.035+.006]), RI, round=.55, blend=.022), "rotate": euler(M)})
        trunk_ = s < .47
        for j, a in enumerate((52, 102, 152) if trunk_ else (48, 140)):
            if s > .80 and j == 0: continue
            p, n = at(s, a); z = (.030 if trunk_ else .021)*(.55+.45*min(1, w/.12))*(1.35 if a > 135 else 1); kn.append(B.muscle(f"knob{i}_{j}", p-n*z*.6, p+n*z*1.25, z*1.35, z*1.35, RI, .010, out=(0, 1, .01), long=1.25, **m_))
    ridge = [spl(f"ridge{j}", [(*at(s, a)[0], .0165) for s in np.linspace(.03, .48, 12)], RI, .012, **m_) for j, a in enumerate((52, 102, 152))]+[spl("keel", [(*at(s, 0)[0], .018) for s in np.linspace(.07, .46, 10)], RI, .012)]
    ridge += [spl(f"tail_ridge{j}", [(*at(s, a+(b-a)*min(1, (s-.48)/.06), .99)[0], .0125) for s in np.linspace(.48, .90, 13)], RI, .010, **m_) for j, (a, b) in enumerate(((52, 48), (152, 140)))]
    # head: a deep narrow skull, long tube of a snout with a small flared mouth, a crown on top
    o, ro, ln = (0, 2.30, -.120), (21, 7, 0), .800; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .200], [.310, .430, .500], C), ball("nape", [0, .020, .030], [.27, .40, .34], C, blend=.08), ball("cheek", [.070, -.060, .170], [.215, .330, .370], C, blend=.05, **m_), spl("snout", [(0, .010, .36, .128), (0, -.012, .54, .082), (0, -.018, .74, .070), (0, -.012, .90, .076), (0, -.004, .975, .092)], C, .06), ball("orbit", [.095, .085, .330], [.150, .185, .205], C, blend=.035, **m_), spl("bridge", [(0, .215, .30, .040), (0, .125, .43, .034), (0, .062, .58, .024)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = round_eye(hF, (.12, .085, .345), 76, 6, .072, "#f3cf6a", RI, "#6b3a12")
    face = [ball("mouth", [0, .010, 1.075], [.150, .040, .16], "#8a4a1c", mode="sub", rotate=[-14, 0, 0]), B.groove("gill", hF, side(), [(.200, .150), (.085, .110), (.020, -.020), (.055, -.150), (.160, -.215)], [.010, .016, .018, .016, .010], C2, .018, blend=.02, **m_), *[B.lay(f"gill_rib{i}", hF, side(), [(.235, -.005), (z, y)], [.018, .012], .002, RI, .012, **m_) for i, (z, y) in enumerate(((.110, .085), (.070, .010), (.075, -.080), (.130, -.150), (.215, -.180)))]]
    spines = [spl("brow_spine", [(.100, .175, .335, .040), (.135, .235, .325, .026), (.158, .285, .310, .012)], RI, .02, **m_), spl("cheek_spine", [(.130, -.165, .150, .036), (.165, -.215, .135, .024), (.185, -.255, .115, .012)], RI, .02, **m_), spl("nose_spine", [(0, .200, .395, .036), (0, .250, .420, .023), (0, .290, .435, .012)], RI, .02)]
    crown = [spl("crown_foot", [(0, .22, .115, .105), (0, .315, .080, .078), (0, .365, .065, .084)], C, .04)]+[spl(f"crown{i}", [(.045*math.sin(a), .350, .062+.045*math.cos(a), .036), (.105*math.sin(a), .425, .058+.100*math.cos(a), .026), (.145*math.sin(a), .485, .054+.140*math.cos(a), .012)], RI, .014) for i, a in enumerate(np.radians([0, 72, 144, 216, 288]))]
    neckspine = [spl(f"mane{i}", [(0, y, z, .038), (0, y+.035, z-.060, .024), (0, y+.060, z-.110, .012)], RI, .015) for i, (y, z) in enumerate(((.205, -.075), (.055, -.125)))]
    H = head_group(o, ro, ln); sk = flat(mass, o, ro, ln); sk[0]["blend"] = .07
    fins = [web("back_fin", fan([(0, 1.300, -.300), (0, 1.175, -.310), (0, 1.050, -.290)], [(.03, 1.560, -.500), (.0, 1.330, -.680), (-.03, 1.050, -.640), (-.03, .930, -.500)], 12, lambda u: (.02*math.sin(6*u), 0, 0)), .020, FI, FR, .0135, .0105), *[web(f"cheek_fin{g}", fan([(g*.105, 2.035, -.085), (g*.110, 1.955, -.100)], [(g*.250, 2.175, -.215), (g*.300, 2.040, -.265), (g*.255, 1.900, -.230)], 6, (g*.02, 0, 0)), .018, FI, FR, .0125, .0105) for g in (1, -1)]]
    # weed: a stem that leans through the curl of the tail and long wavy leaves
    we = [spl("stem", [(.330, -.02, .10, .060), (.250, .18, .12, .056), (.080, .43, .15, .054), (-.110, .60, .15, .052), (-.285, .82, .11, .047), (-.350, 1.10, .04, .040), (-.340, 1.36, -.02, .030)], WE)]
    def leaf(n, pts, w, c, face):
        q = Path([(*p, 0) for p in pts]); m = 9; ts = np.linspace(0, 1, m)
        for j, x in enumerate((-1, 0, 1)): we.append(spl(f"{n}{j}", [(*(q(s)+unit(np.cross(q.T(s), V(*face)))*x*w*.52*math.sin(math.pi*min(.93, .16+.80*s))**.7), max(.0105, (w*.50 if x else .030)*(.30 if x else 1)*(1-.35*s))) for s in ts], c, .030 if j else .02))
    def blade(n, pts, w, c, face):
        """A leaf: flat balls along a curve, blended, with a rib."""
        q = Path([(*p, 0) for p in pts]); m = 7
        for j in range(m): s = (j+.5)/m; a, b = q(max(0, s-.7/m)), q(min(1, s+.7/m)); f = w*math.sin(math.pi*(.13+.80*s))**.8; tw = 14*(-1)**j; d = unit(b-a); z = V(*face); z = unit(z-d*(z@d)); M = np.column_stack([np.cross(d, z), d, z])@rot((0, tw, 0)); we.append(ball(f"{n}{j}", R((a+b)/2), R([f, np.linalg.norm(b-a)*1.35, .045]), c, rotate=euler(M), blend=.03 if j else 0))
        we.append(spl(n+"_rib", [(*(q(s)+unit(V(*face))*.014), .016-.005*s) for s in np.linspace(0, .97, 8)], tone(c, WE, .6), .008))
    blade("leaf_a", [(-.300, .84, .11), (-.44, 1.10, .16), (-.43, 1.42, .10), (-.52, 1.75, .02)], .165, WE2, (.3, 0, 1)); blade("leaf_b", [(.255, .16, .13), (.42, .36, .16), (.44, .60, .10), (.54, .84, .12)], .150, WE2, (-.2, .1, 1)); blade("leaf_c", [(-.345, 1.18, .02), (-.27, 1.42, -.10), (-.33, 1.68, -.20), (-.25, 1.95, -.24)], .135, WE, (.6, 0, 1)); blade("leaf_d", [(-.200, .70, .13), (-.36, .74, .30), (-.50, .92, .36), (-.58, 1.14, .30)], .125, WE, (.5, .4, 1))
    sa = sand((1.18, .135, 1.02), SA, SA2, 3, (0, .02), 4, ((-.36, .070, .22, (.15, .11, .13), "#b9aa94"), (-.27, .060, .33, (.10, .08, .09), "#a59683"), (.30, .080, -.24, (.14, .10, .12), "#c9bba6")))
    Ls = [("Fish", [spl("fish", [(*P(s), max(.012, P.r(s)-.045)) for s in np.linspace(.03, .80, 16)], "#e09a8c")], .6), ("Skin", [grp("skin", [*body, *sk, *rg, *ridge, *kn, H("Head", [*ec, *spines, *crown, *neckspine], blend=.004), H("Cuts", solid([x for x in face if x.get("mode") == "sub"]), mode="sub"), H("Ribs", [x for x in face if x.get("mode") != "sub"], blend=.006)]), *fins], .5), ("Eyes", [H("Eyes", ey)], .08), ("Sand", sa, .95), ("Seaweed", [grp("weed", we)], .6)]
    out("seahorse", "Seahorse of 26 cm holding on to a stem of seaweed with its tail. Drawn in units of 10 cm inside a shrunk group. Mass: an S of a body, narrow from side to side and deep from belly to back, that runs out in a tail of one and a half turns; a narrow head bent down, long tube of a snout with a flared mouth. Added: a bony ring at every step of the body, ridges along it and a knob where ring and ridge meet, a five-pointed crown, spines at brow, cheek and nose, back fin and cheek fins as rays with thin panels between them. The leaning weed passes through the curl. Cut: mouth, gill cover. Mirror: body and head; weed and sand are not symmetric.",
        "seahorse", ["sea horse"], ["harbour"], Ls, {"Fish": "fish", "Skin": FUR(), "Eyes": "obsidian", "Sand": "sand", "Seaweed": "seaweed"}, .1, ("Sand", "Seaweed"), head=(V(o)+rot(ro)@(V(0, .20, .20)*ln), .30*ln, facing(ro)))


# ================================================================ jellyfish (1 unit = 10 cm)
def jellyfish():
    B1, B2, LI, GO, GO2, AR, AR2, TE, W1, W2 = "#a9c6e8", "#d6d2f0", "#e6effa", "#ef9fc4", "#d87fae", "#f6d9e6", "#eabfd6", "#b7b4e4", "#a8764a", "#7f5634"
    g = np.random.default_rng(6); Y, ro = 4.02, (5, 0, -7); M = rot(ro); O = V(0, Y, 0); W = lambda p: O+M@V(*p)
    # bell: one turned dome, hollow, its rim drawn in; sixteen lobes hang from it
    outer = [[1.300, -.80], [1.365, -.70], [1.425, -.52], [1.462, -.28]]+[[1.475*math.cos(math.radians(t)), 1.24*math.sin(math.radians(t))] for t in (0, 14, 27, 39, 50, 59, 67, 74, 80, 85, 88)]+[[0, 1.24]]; inner = [[1.215, -1.00], [1.290, -.66], [1.320, -.34], [1.270, -.02], [1.120, .28], [.860, .52], [.480, .66], [0, .705]]
    dome = lathe("dome", [0, 0, 0], outer, B1); F = B.Hide([dome]); TF = B.Hide([ball("top", [0, 0, 0], [2.95, 2.48, 2.95], B1)]); cav = {**lathe("hollow", [0, 0, 0], inner, B2), "mode": "sub", "blend": .03}
    polar = lambda a, q: over(q*math.sin(math.radians(a)), q*math.cos(math.radians(a))); m = 16; lobes, ribs = [], []
    for i in range(m):
        a = 360*(i+.5)/m; t = math.radians(a); f = 1+.07*math.sin(2.4*i); e = V(math.sin(t), 0, math.cos(t)); d = unit(V(-e[0]*.32, -1, -e[2]*.32)); lobes.append(ball(f"lobe{i}", R(e*1.330+V(0, -.845, 0)), R([.505, .56*f, .165]), B2, rotate=euler(np.column_stack([np.cross(-d, e), -d, np.cross(np.cross(-d, e), -d)])), blend=.035))
    ray = lambda a: lambda q, y: (V(4*math.sin(math.radians(a)), y, 4*math.cos(math.radians(a))), -V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    flutes = [B.groove(f"flute{i}", F, ray(360*i/m), [(0, -.66), (0, -.54), (0, -.36), (0, -.16), (0, .02)], [.070, .075, .066, .050, .024], tone(B1, B2, .5), .045, blend=.08) for i in range(m)]
    for i in range(m): a = 360*(i+.5)/m; ribs.append(B.lay(f"canal{i}", TF, lambda q, w, a=a: polar(a+w, q), [(.70+.10*(i % 2), 0), (.82, 1.5*(-1)**i), (.95, 1.5*(-1)**i), (1.08, 0), (1.20, -1), (1.31, 0), (1.40, 0), (1.445, 0)], [.012, .018, .020, .021, .021, .020, .018, .012], [-.010, *[-.011]*6, -.014], LI))
    # four horseshoes seen through the top, each a pink band round a paler field
    shoe = []
    for i in range(4):
        a0 = 45+90*i; c = V(math.sin(math.radians(a0)), math.cos(math.radians(a0)))*.45; f = lambda t, q, c=c, a0=a0: tuple(c+V(math.sin(math.radians(a0+t)), math.cos(math.radians(a0+t)))*q)
        shoe += [B.lay(f"shoe{i}", TF, over, [f(t, .235) for t in np.linspace(-145, 145, 13)], [.040, .055, .066, .074, .080, .084, .085, .084, .080, .074, .066, .055, .040], [-.022, -.030, -.038, -.044, -.049, -.052, -.053, -.052, -.049, -.044, -.038, -.030, -.022], GO), B.spot(f"field{i}", TF, over, tuple(c), (.30, .30), AR, .012, up=(0, 0, 1))]
    shoe.append(B.spot("middle", TF, over, (0, 0), (.20, .20), GO, .016, up=(0, 0, 1)))
    # frilly arms: a soft core with ruffled leaves to both sides, wound a little round the post
    arms = [spl("stalk", [(*W((0, .72, 0)), .34), (*W((0, .30, 0)), .40), (*W((0, -.15, 0)), .36), (*W((0, -.55, 0)), .27)], AR)]; frill = []
    for i, (a0, L_, tw) in enumerate(((12, 3.05, 44), (98, 2.62, -30), (190, 3.20, 36), (284, 2.45, 40))):
        pts = []
        for j, u in enumerate(np.linspace(0, 1, 8)): t = math.radians(a0+tw*u+9*(-1)**j); q = .16+.13*math.sin(math.pi*min(1, u*1.05))+.05*(-1)**j*(u > .2); pts.append((*(W((0, -.30, 0))*(1-u)+V(0, 3.72-L_, 0)*u+V(math.sin(t)*q, 0, math.cos(t)*q)), .165-.110*u))
        P = Path(pts); arms.append(spl(f"arm{i}", [(*P(s), P.r(s)) for s in np.linspace(0, 1, 12)], AR, .10)); n_ = 11
        for j in range(n_):
            s = .05+.92*(j+.3)/n_; p, d = P(s), P.T(s); e = V(math.sin(math.radians(a0+tw*s)), 0, math.cos(math.radians(a0+tw*s))); x = unit(np.cross(d, e)); w = .43*(1-.52*s)*g.uniform(.88, 1.14)
            for k, sg in enumerate((1, -1)):
                h = p+d*(.12*k*L_/n_*3)+x*sg*(P.r(s)+w*.22)+e*w*.10; y = unit(x*sg+d*.35); z = unit(np.cross(y, d)); T_ = np.column_stack([np.cross(y, z), y, z])@rot((0, 34*(1 if (j+k) % 2 else -1)+g.uniform(-8, 8), 0)); frill.append(ball(f"frill{i}_{j}{'ab'[k]}", R(h), R([.30*(1-.35*s), w, .085]), (AR, AR2)[(j+k) % 2], rotate=euler(T_), blend=.065))
    # tentacles: from between the lobes, swinging out and in, each end rolled up; every second one shorter
    ten = []
    for i in range(12):
        a = 360*(i+.25)/12+g.uniform(-5, 5); L_ = (2.75, 1.75, 2.35, 1.45)[i % 4]*g.uniform(.92, 1.06); t = math.radians(a); e, x = V(math.sin(t), 0, math.cos(t)), V(math.cos(t), 0, -math.sin(t)); top = W(e*1.24+V(0, -.78, 0)); sg = (-1)**(i//2); pts = [(*W(e*1.27+V(0, -.60, 0)), .062), (*top, .060)]
        for u in (.18, .36, .54, .72, .88): pts.append((*(top+V(0, -L_*u, 0)+e*(.16*math.sin(3.4*u)-.42*u*u)+x*sg*.17*math.sin(5.6*u+i)), .058-.012*u))
        q = V(*pts[-1][:3]); v = V(0, -1, 0); r_ = .15; c = q+x*sg*r_
        for b, k in ((55, 1.0), (115, .98), (180, .92), (245, .80), (310, .62)): b = math.radians(b); pts.append((*(c+(-x*sg*math.cos(b)+v*math.sin(b))*r_*k), .046-.004*(b > 3)))
        ten.append(spl(f"tentacle{i}", pts, TE))
    post = [lathe("base", [0, .17, 0], [[.98, -.17], [1.00, -.10], [.985, .02], [.90, .07], [.86, .10], [.80, .165], [.30, .175]], W1), cyl("collar", [0, .37, 0], .16, .12, W2, round=.4, blend=.01), rod("post", (0, .2, 0), (0, 3.95, 0), .075, W1)]
    for a, l in ((20, .5), (150, .42), (262, .55)): post.insert(1, grp(f"grain{a}", [ball("g", [0, .345, .62], [.016, .022, l], W2, blend=.004)], rotate=[0, a, 0], mode="sub"))
    H = lambda n, k: grp(n, k, at=R(O), rotate=list(ro)); core = [ball("flesh", R(W((0, .60, 0))), [1.1, .30, 1.1], "#f0c8d8")]
    Ls = [("Skin_bell", [H("bell", [dome, *flutes, *lobes, cav]), H("canals", ribs)], .16), ("Skin_pink", [H("pattern", shoe), grp("arms", [*arms, *frill])], .35), ("Skin_tentacles", ten, .3), ("Wood", [grp("stand", post)], .7)]
    out("jellyfish", "Jellyfish over a turned wooden stand, the bell a little tilted. Drawn in units of 10 cm inside a shrunk group. Mass: one turned dome, hollowed from below, its rim drawn in. Cut: the hollow, sixteen flutes that climb from the rim. Added: a scalloped edge of sixteen lobes, fine canals that run to the rim, four horseshoes seen through the top; four frilly arms of unlike length, each a soft core with ruffled leaves to both sides, wound round the thin post that carries the bell; twelve tentacles in four lengths that swing in and end rolled up, so that nothing thin sticks out. No symmetry below the bell.",
        "jellyfish", ["jelly fish"], ["harbour"], Ls, {"Skin_bell": FUR(), "Skin_pink": "skin", "Skin_tentacles": "skin", "Wood": "wood"}, .1, (), head=(W((0, .86, 0)), 2.42))


# ================================================================ starfish (1 unit = 10 cm)
def starfish():
    C, C2, KN, KN2, U, U2, G1, ST, ST2 = "#e8703f", "#d4592c", "#f08a55", "#f7ab78", "#f3c79a", "#fbe0bd", "#b9683f", "#a3a097", "#8f8b83"
    g = np.random.default_rng(11); tilt = (-40, 0, 5); M = rot(tilt); O = V(0, 1.02, .10)
    # five arms in the plane z 0 (their upper side +z): angle, length, bend sideways, rise of the middle and of the tip
    arms = []
    for a, l, b, zm, zt in ((4, 1.42, .10, .05, -.16), (74, 1.36, -.13, .06, -.10), (146, 1.40, .10, .03, .13), (217, 1.44, -.16, .04, .10), (289, 1.32, .12, .06, .04)):
        t = math.radians(a); d, x = V(math.sin(t), math.cos(t), 0), V(math.cos(t), -math.sin(t), 0); arms.append(Path([(*(d*l*u+x*b*w+V(0, 0, z)), r) for u, w, z, r in ((0, 0, 0, .330), (.22, .05, .02, .300), (.42, .30, zm, .245), (.62, .62, zm*.8, .200), (.82, .85, zt*.35, .150), (.97, 1.0, zt, .105))]))
    S_ = np.linspace(0, 1, 9); body = [ball("middle", [0, 0, .01], [.98, .98, .60], C)]+[spl(f"arm{i}", [(*P(s), P.r(s)) for s in S_], C, .13) for i, P in enumerate(arms)]
    low = lambda P, s: P(s)-V(0, 0, 1)*P.r(s)*1.45; under = [spl(f"under{i}", [(*low(P, s), P.r(s)*1.28) for s in S_], U, .05 if i else 0) for i, P in enumerate(arms)]+[ball("under_middle", [0, 0, -.52], [1.15, 1.15, .90], U, blend=.05)]
    hull = [*body, *[{**x, "mode": "sub", "blend": .035} for x in under]]; F = B.Hide(body); UF = B.Hide(hull); beads, soft_, feet, cut = [], [], [], []
    def row(n, i, P, s0, s1, ang, m, r, c, sink=.35, jit=.12):
        """A row of knobs along arm i, `ang` degrees off its ridge: one tube whose radius swells and sinks."""
        rays = []; sp = np.linspace(s0, s1, m)+np.r_[0, g.uniform(-jit, jit, m-2), 0]*(s1-s0)/(m-1); q = []
        for j, s in enumerate(sp):
            q.append((s, 1)); 
            if j < m-1: q.append(((s+sp[j+1])/2, 0))
        for s, k in q: d = P.T(s); x = unit(np.cross(d, V(0, 0, 1))); z = np.cross(x, d); a = math.radians(ang(s) if callable(ang) else ang); rays.append((P(s), z*math.cos(a)+x*math.sin(a), 1))
        p, nn = F.hits(rays); f = lambda s: 1-.48*s
        beads.append(spl(n, [(*(p[j]+nn[j]*(r*f(s)*(1-2*sink) if k else -r*1.3)), max(.0105, r*f(s)*g.uniform(.86, 1.14)) if k else .0105) for j, (s, k) in enumerate(q)], c, .030))
    for i, P in enumerate(arms):
        row(f"ridge{i}", i, P, .15, 1.0, 0, 10, .066, KN2, .40)
        for sg in (1, -1): row(f"mid{i}{sg}", i, P, .21, .95, sg*34, 9, .050, KN, .44, .3); row(f"out{i}{sg}", i, P, .29, .95, sg*63, 9, .046, KN, .44, .3); row(f"edge{i}{sg}", i, P, .24, 1.0, sg*92, 10, .054, KN2, .36)
        # below: a groove down each arm between two rows of small feet
        dn = lambda s, x, P=P: (P(s)+np.cross(P.T(s), V(0, 0, 1))*x+V(0, 0, -3.), V(0, 0, 1.)); ss = np.linspace(.10, .95, 8)
        cut.append(B.groove(f"groove{i}", UF, dn, [(s, 0) for s in ss], [.046-.022*s for s in ss], G1, .050, blend=.02))
        for sg in (1, -1):
            q = np.linspace(.16, .92, 15); p, nn = UF.hits([dn(s, sg*(.090-.038*s)) for s in q]); feet.append(spl(f"feet{i}{sg}", [(*(p[j]+nn[j]*(.012 if j % 2 == 0 else -.03)), (.030-.010*s) if j % 2 == 0 else .0105) for j, s in enumerate(q)], U2, .006))
    ring = [spl(f"disc{j}", [(*F.hits([(V(q*math.sin(t), q*math.cos(t), 3), V(0, 0, -1.))])[0][0]-V(0, 0, 0 if k % 2 == 0 else .045), (.050 if k % 2 == 0 else .0105)*f) for k, t in enumerate(np.linspace(0, 2*math.pi, 2*m_n+1)+o)], c, .008) for j, (q, m_n, o, f, c) in enumerate(((.115, 5, .3, 1.05, KN2), (.245, 9, .1, .9, KN)))]
    plate = [B.spot("sieve", F, front, (.20, .06), (.115, .115), KN2, .030)]
    mouth = [ball("mouth", R(UF.hits([(V(0, 0, -3), V(0, 0, 1.))])[0][0]), [.17, .17, .13], G1, mode="sub", blend=.03)]
    Tn = lambda n, k, **w: grp(n, k, at=R(O), rotate=list(tilt), **w)
    # rock: low and broad, its sloping face is the starfish's own bed
    rk = B.boulder("rock", (.04, 0, -.28), (1.55, 1.24, 1.20), ST, cuts=17, seed=8, soft=.018, c2=ST2); rk = foot_cuts(rk, (.86, .70), ST, 5); bed = [Tn("bed", [box("face", [0, 0, 1.92], [6, 6, 4], ST2)], mode="sub", blend=.02)]
    Ls = [("Skin", [Tn("star", [*hull, *beads, *ring, *plate, *cut, *mouth])], .75), ("Skin_feet", [Tn("feet", feet)], .6), ("Stone", [grp("stone", [rk, *bed])], .85)]
    out("starfish", "Starfish climbing over a low rock, face to the front, 27 cm across. Drawn in units of 10 cm inside a shrunk group. Mass: five tapering arms that melt into a softer middle, no two alike: each has its own length and bend, the upper ones dip over the rock, the lower ones lift at the tip. Cut: a hollow underside with a groove down each arm to the mouth. Added: rows of knobs, each row one tube whose radius swells and sinks, big on ridge and edge, smaller between; the round sieve plate; two rows of small feet along each groove. The rock has a sloping face that takes the animal. No symmetry.",
        "starfish", ["sea star"], ["harbour"], Ls, {"Skin": FUR(), "Skin_feet": "skin", "Stone": "stone"}, .1, ("Stone",))


# ================================================================ shrimp (1 unit = 5 cm)
def shrimp():
    C, C2, BA, P, FA, LE, IV = "#f4ab88", "#ee9672", "#d9583c", "#fbd9c2", "#e2664a", "#ec8a66", "#f9c9ae"
    # breast: one shell, deeper than broad, with a saw-toothed beak
    rows_ = [(1.02, 1.300, .170, .03), (.78, 1.290, .250, .07), (.42, 1.275, .315, .11), (.05, 1.300, .345, .12), (-.22, 1.345, .335, .10)]
    shell = [spl("breast", [(0, y+h*.8, z, r) for z, y, r, h in rows_], C), spl("breast_low", [(0, y-h, z, r*.96) for z, y, r, h in rows_], C, .08)]; F = B.Hide(shell); s1 = side(1)
    beak = [spl("beak", [(0, 1.605, .30, .060), (0, 1.590, .70, .062), (0, 1.530, 1.05, .055), (0, 1.560, 1.45, .036), (0, 1.660, 1.80, .012)], BA, .05)]+[spl(f"tooth{i}", [(0, y, z, .034), (0, y+.060, z+.045, .022), (0, y+.095, z+.100, .0105)], BA, .015) for i, (y, z) in enumerate(((1.655, .42), (1.650, .62), (1.620, .82), (1.580, 1.02), (1.578, 1.20), (1.595, 1.37)))]+[spl("low_tooth", [(0, 1.535, 1.28, .026), (0, 1.495, 1.36, .0105)], BA, .01)]
    cut = [B.groove("neck", F, s1, [(.36, 1.62), (.30, 1.48), (.33, 1.32), (.46, 1.18), (.66, 1.12)], [.020, .028, .030, .028, .018], BA, .026, blend=.03, **m_), B.groove("cheek", F, s1, [(-.36, 1.12), (.0, 1.05), (.40, 1.06), (.80, 1.16)], [.016, .022, .022, .016], C2, .020, blend=.03, **m_)]
    marks = [B.mark(f"stripe{i}", F, s1, p, w, BA, .010, **m_) for i, (p, w) in enumerate((([(.80, 1.50), (.62, 1.40), (.56, 1.26)], [0, .030, 0]), ([(.13, 1.63), (.06, 1.52), (.09, 1.33)], [.010, .034, 0]), ([(-.17, 1.66), (-.20, 1.54), (-.16, 1.30)], [.010, .036, 0])))]
    red = [grp("breast", [*shell, *beak, *cut]), *marks]
    # tail: six overlapping rings along an arch, a red band before each hind edge, side plates below
    path = [(1.405, -.50, .345), (1.395, -.86, .335), (1.285, -1.20, .312), (1.075, -1.48, .280), (.800, -1.66, .245), (.500, -1.75, .205)]; pt = [(1.36, -.18)]+[q[:2] for q in path]+[(.18, -1.77)]; flap, pale, legs = [], [], []
    for i, (y, z, r) in enumerate(path):
        d = unit(V(0, pt[i][0]-pt[i+2][0], pt[i][1]-pt[i+2][1])); l = .43 if i < 5 else .50; M = basis(d, (0, 1, 0)); up = M[:, 2]; q = V(0, y, z)
        red.append(put(f"ring{i}", M, q, [lathe("plate", [0, 0, 0], [[r*.86, -l*.53], [r*1.005, -l*.47], [r*1.045, -l*.34], [r*1.01, 0], [r*.90, l*.52]], C), lathe("band", [0, -l*.30, 0], [[r*.98, -.062], [r*1.066, -.040], [r*1.062, .020], [r*.96, .052]], BA)]))
        f = r/.345; a, b = q+V(r*.86, 0, 0)-up*r*.10, q+V(r*.92, 0, 0)-up*r*1.12-d*.09*f
        flap.append(B.muscle(f"side{i}", a, b, .11*f, .40*f, C2, 0, out=(1, .1, 0), long=1.40, **m_))
        if i < 5:
            for k, (o, w) in enumerate(((.62, .15), (.36, .12))): pale.append(B.muscle(f"paddle{i}{k}", q-up*r*.70+V(r*o, 0, 0), q-up*(r*.95+.30*f)+V(r*o*1.25+.02, 0, 0)-d*(.13-.10*k)+d*.10, .055, w*f, IV if k else LE, 0, long=1.25, **m_))
    # fan: a pointed middle piece and two pairs of leaves with ribs and a red hem
    root = V(0, .30, -1.76); hem = []
    def blade(n, az, el, l, w, dz, mir=True):
        a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), -math.cos(a)*math.cos(e)); nr = V(0, 1, 0)-d*d[1]; nr = unit(nr+V(math.sin(a)*.25, 0, 0)); nr = unit(nr-d*(nr@d)); M = np.column_stack([np.cross(d, nr), d, nr]); o = root+V(math.sin(a)*.09, dz, 0)
        red.append(put(n, M, o, [ball("hem", [0, l*.60, -.010], [w*1.10, l*.98, .058], FA), ball("leaf", [0, l*.46, 0], [w, l*1.02, .085], C), *[spl(f"rib{j}", [(x*.3, l*.12, .036, .020), (x*.8, l*.52, .038, .017), (x*1.1, l*.86, .028, .0115)], BA, .010) for j, x in enumerate((-w*.22, w*.0, w*.22))]], **(m_ if mir else {})))
    blade("fan_out", 47, -13, .74, .34, -.02); blade("fan_in", 21, -11, .82, .32, .02)
    red.append(put("fan_mid", basis((0, -.16, -1), (0, 1, 0)), root+V(0, .065, 0), [lathe("spike", [0, .34, 0], [[.115, -.40], [.105, -.10], [.060, .24], [.012, .46]], C2), B.groove("mid", B.Hide([lathe("spike", [0, .34, 0], [[.115, -.40], [.105, -.10], [.060, .24], [.012, .46]], C2)]), front, [(0, .05), (0, .30), (0, .55)], [.014, .018, .010], BA, .014)]))
    # five pairs of thin walking legs, the first two with small nippers; feeding legs under the mouth
    for sg in (1, -1):
        for i, (z, az, re, kn) in enumerate(((.62, 42, .95, .86), (.42, 24, 1.00, .92), (.20, 6, 1.02, .92), (-.02, -14, 1.02, .90), (-.24, -34, 1.02, .86))):
            az += sg*(4, -4, 3, -5, 4)[i]; re *= 1+.05*sg*(-1)**i; a = math.radians(az); d = V(sg*math.cos(a), 0, math.sin(a)); h = V(sg*.17, 1.02, z); o = lambda q, y: V(h[0], y, h[2])+d*q; k, w, f = o(re*.50, kn), o(re*.74, .44), o(re*.92, 0); n = f"leg{i}{'lr'[sg < 0]}"
            legs += [spl(n+"_thigh", [(*h, .066), (*(h*.5+k*.5+V(0, .02, 0)), .060), (*k, .050)], C2), spl(n+"_shin", [(*k, .054), (*(k*.45+w*.55), .043), (*w, .038)], LE), spl(n+"_foot", [(*w, .044), (*(w*.5+f*.5+d*.015), .033), (*(f+V(0, .012, 0)), .022)], C2)]
            if i < 2: legs.append(spl(n+"_nipper", [(*(w*.50+f*.50+V(0, 0, .040)), .022), (*(w*.26+f*.74+V(0, 0, .072)), .021), (*(w*.06+f*.94+V(0, .01, .030)), .012)], BA))
        legs.append(spl(f"feeder{sg}", [(sg*.09, 1.06, .82, .058), (sg*.12, .90, 1.04, .050), (sg*.11, .92, 1.28, .042), (sg*.07, 1.06, 1.42, .026)], LE))
    # feelers: from stout joints up and back in a wide bow, their ends laid on the back of the tail
    fe = []; TP = lambda i, u: V(0, path[i][0], path[i][1])+V(0, u*path[i][2], 0)
    for sg, q in ((1, 0), (-1, 1)):
        fe += [spl(f"feeler_root{sg}", [(sg*.10, 1.20, .98, .078), (sg*.155, 1.20, 1.16, .070)], C2), spl(f"feeler_joint{sg}", [(sg*.160, 1.205, 1.18, .056), (sg*.200, 1.27, 1.32, .052)], C),
               spl(f"feeler{sg}", [(sg*.200, 1.27, 1.32, .044), (sg*.285, 1.44, 1.50, .041), (sg*(.42+.03*q), 1.74, 1.46-.05*q, .038), (sg*(.55+.05*q), 2.02-.05*q, 1.12-.06*q, .035), (sg*(.60+.05*q), 2.12-.07*q, .60-.08*q, .033), (sg*(.55+.05*q), 2.05-.08*q, .05, .031), (sg*(.43+.05*q), 1.90-.06*q, -.48, .029), (sg*(.27+.04*q), 1.76-.03*q, -.90, .027), (sg*(.12+.05*q), 1.605, -1.24, .024)], BA),
               *[spl(f"short{k}{sg}", [(sg*.055, 1.38, 1.12, .040), (sg*(.075+.02*k), 1.41, 1.38, .032), (sg*(.12+.06*k), 1.46+.05*k, 1.62-.05*k, .026), (sg*(.20+.09*k), 1.58+.08*k, 1.78-.12*k, .018)], LE) for k in (0, 1)],
               B.muscle(f"scale{sg}", (sg*.13, 1.235, 1.10), (sg*.24, 1.20, 1.56), .050, .200, P, 0, out=(0, 1, 0), long=1.10)]
    stalk = [spl("stalk", [(.08, 1.43, .90, .062), (.155, 1.475, 1.00, .058), (.205, 1.500, 1.055, .070)], C2, **m_)]; eyes = [ball("eye", [.235, 1.515, 1.090], [.170, .175, .170], "#17110f", **m_), ball("glint", [.280, 1.562, 1.150], [.036, .038, .030], "#f6f3ea", **m_)]
    pale += [spl("breast_plate", [(0, 1.03, .80, .085), (0, 1.00, .45, .150), (0, 1.02, .0, .165), (0, 1.08, -.28, .13)], P), B.muscle("jaw", (.062, 1.06, .96), (.070, 1.20, 1.10), .10, .14, LE, 0, out=(0, 0, 1), long=1.25, **m_)]
    fish = [spl("fish", [(0, 1.32, .75, .13), (0, 1.33, .1, .24), (0, 1.37, -.5, .24), (0, 1.25, -1.15, .22), (0, .82, -1.6, .16)], "#f0c9b0")]
    Ls = [("Fish", fish, .6), ("Shell", [*red, *flap, *legs, *fe, *stalk, *pale], .30), ("Eyes", eyes, .06)]
    out("shrimp", "Shrimp of 20 cm standing on five pairs of thin legs, the tail arched down to its fan. Drawn in units of 5 cm inside a shrunk group. Mass: a breast shell deeper than broad with a saw-toothed beak that turns up; six rings turned on a lathe, each slipping under the one before it along an arch, a red band at every hind edge, side plates below. Cut: neck groove, cheek line. Added: tail fan of a pointed middle piece and four ribbed leaves, paddles in pairs under the tail, nippers on the first two pairs of legs, flat scales and short feelers in front; the long feelers bow up and back and rest on the tail. Eyes on stalks. Mirror: body and fan; legs and feelers differ.",
        "shrimp", ["prawn"], ["harbour"], Ls, {"Fish": "fish", "Shell": FUR("shell"), "Eyes": "obsidian"}, .05, ("Shell",), head=((0, 1.62, .85), .56))



def tubes(rows_, c, blend, g=0, n="body"):
    """A body of oval sections from four tubes: rows (z, middle y, half height, half width[, x])."""
    q = [(*r, 0)[:5] for r in rows_]; o = []
    for nm, dy, dx in (("up", 1, 0), ("low", -1, 0), ("left", 0, 1), ("right", 0, -1)): o.append(spl(f"{n}_{nm}", [(x+dx*max(0, w-h)*.94, m+dy*max(0, h-w)*.94, z, max(.02, min(h, w)*(.985 if dy or dx else 1)+g)) for z, m, h, w, x in q], c, blend if o else 0))
    return o
def at_z(rows_, z):
    """(middle, half height, half width, x) of the body at z."""
    q = V([(*r, 0)[:5] for r in rows_])[::-1]; return [float(np.interp(z, q[:, 0], q[:, j])) for j in (1, 2, 3, 4)]
def region(n, pts, r, c, up=1, x=None):
    """Everything above (up 1) or below (up -1) a waving line of (z, y): a fat tube beyond it."""
    return [spl(n, [(x(z) if x else 0, y+up*r, z, r) for z, y in pts], c)]
def perch(h, sa, wo, at=(0, 0), r=.10, seed=2, saw=None):
    """Post of driftwood from the sand up to height h, with cracks and two stubs of branches."""
    a, d = at; W, W2 = wo; p = [lathe("pole", [a, h/2, d], [[r*1.35, -h/2], [r*1.12, -h*.30], [r*.98, -h*.05], [r*.95, h*.20], [r*1.12, h/2]], W)]; g = np.random.default_rng(seed)
    for i in range(5): t = 2*math.pi*(i+.3)/5; y = h*g.uniform(.35, .65); p.append(box(f"crack{i}", R([a+r*1.02*math.sin(t), y, d+r*1.02*math.cos(t)]), R([r*.17, h*g.uniform(.22, .40), r*.42]), W2, mode="sub", rotate=R([0, math.degrees(t), g.uniform(-4, 4)]), blend=r*.06))
    for i, (t, y, l) in enumerate(((.9, .62, 1.9), (3.9, .42, 1.5))): u = V(math.sin(t), .55, math.cos(t)); o = V(a, h*y, d); p += [spl(f"stub{i}", [(*o, r*.62), (*(o+u*r*l*.8), r*.48), (*(o+u*r*l*1.25), r*.44)], W, r*.35), {**cyl(f"stub_end{i}", R(o+u*r*l*1.62), r*.36, r*.10, W2, round=.3), "rotate": euler(basis(u, (0, 0, 1)))}]
    return p


# ================================================================ eel (1 unit = 10 cm)
def eel():
    C, C2, C3, Y_, FI, FR, ST, ST2, MO = "#a1a85a", "#828a46", "#c0be74", "#efd67a", "#bcba6c", "#8f9550", "#cdb88c", "#b9a478", "#6e4a34"
    P = Path([(.17, 2.66, 3.40, .385), (.23, 2.36, 2.94, .440), (.10, 1.94, 2.28, .515), (-.42, 1.60, 1.42, .555), (-.95, 1.36, .50, .570), (-.92, .98, -.42, .565), (-.20, .62, -1.12, .550), (.88, .505, -1.46, .515), (1.72, .47, -2.12, .470), (1.76, .425, -3.02, .415), (.98, .37, -3.66, .345), (-.12, .31, -3.84, .270), (-1.10, .25, -4.16, .185), (-1.72, .23, -4.72, .085)])
    ss = np.linspace(0, 1, 21); body = [spl("body", [(*P(s), P.r(s)) for s in ss], C), spl("back", [(*(P(s)+V(0, P.r(s)*(.10+.30*s), 0)), P.r(s)*(.93-.20*s)) for s in ss], C, .10)]
    o, ro, ln = (.14, 2.73, 3.40), (11, -7, 0), 1.92; h = B.Head(C)
    h.mass(spl("skull", [(0, -.005, .04, .195), (0, .010, .28, .192), (0, .020, .52, .160), (0, -.004, .76, .110), (0, -.022, .945, .070)], C), spl("jaw", [(0, -.070, .20, .165), (0, -.095, .50, .126), (0, -.098, .78, .088), (0, -.090, .985, .058)], C, .03), ball("cheek", [.085, -.030, .24], [.24, .30, .42], C, blend=.08, **m_), spl("snout_side", [(.060, -.020, .50, .098), (.044, -.028, .74, .074), (.024, -.030, .92, .052)], C, .04, **m_), ball("brow", [.085, .098, .530], [.120, .095, .22], C, blend=.05, **m_))
    mass = list(h.coat); hF = B.Hide(mass); H = head_group(o, ro, ln); sk = flat(mass, o, ro, ln); sk[0]["blend"] = .10
    ec, ey = round_eye(hF, (.12, .062, .565), 74, 10, .046, "#e9c04c", C2, "#3d3a1c")
    cut = [B.lay("mouth", hF, lambda q, y: (V(3*math.sin(math.radians(q)), y, .72+3*math.cos(math.radians(q))), -V(math.sin(math.radians(q)), 0, math.cos(math.radians(q)))), [(q, -.056-.044*(abs(q)/106)**4) for q in (-106, -101, -94, -78, -50, -22, 0, 22, 50, 78, 94, 101, 106)], [.011, .015, .017, .018, .018, .018, .018, .018, .018, .018, .017, .015, .011], .002, MO, .004, mode="sub"), B.groove("gill", hF, side(), [(.060, .075), (.030, .020), (.035, -.050), (.072, -.105)], [.010, .016, .016, .010], C2, .024, blend=.02, **m_)]
    lip = [B.lay("lip_up", hF, side(), [(.90, -.028), (.76, -.030), (.62, -.034), (.50, -.044), (.40, -.066)], [.012, .016, .017, .016, .010], -.006, C3, .010, **m_), B.lay("lip_low", hF, side(), [(.93, -.085), (.78, -.088), (.62, -.092), (.48, -.100), (.39, -.116)], [.010, .016, .017, .016, .010], -.006, C3, .010, **m_), spl("nose_tube", [(.040, .010, .930, .020), (.052, .030, .965, .017)], C2, .01, **m_)]
    folds = [B.groove(f"fold{i}", hF, side(), p, [.008, .013, .008], C2, .010, blend=.022, **m_) for i, p in enumerate((((.36, -.110), (.30, -.155), (.20, -.180)), ((.44, .030), (.39, -.020), (.38, -.060))))]
    # yellow belly: the same tube set lower, so that it stands out of the skin below a slowly waving line
    bl = [spl("belly", [(*(P(s)-V(0, P.r(s)*(.122+.016*math.sin(16*s)), 0)), P.r(s)*.968) for s in np.linspace(0, .97, 20)], Y_)]; HM = rot(ro); jaw_ = [x for x in sk if x["name"].startswith(("jaw", "skull", "cheek", "snout_side"))]
    chin = patches("chin", jaw_, [spl("where", [(*(V(o)+HM@(V(0, y, z)*ln)), q*ln) for y, z, q in ((-.500, -.02, .370), (-.485, .25, .345), (-.470, .55, .350), (-.480, .82, .358), (-.500, 1.05, .372))], Y_)], Y_, .016, blend=0)
    F = B.Hide(body); wr = lambda s, a: (P(s), (lambda k, u: u*math.cos(math.radians(a))+np.cross(u, k)*math.sin(math.radians(a)))(P.T(s), unit(V(0, 1, 0)-P.T(s)*P.T(s)[1])), 1)
    # one long low fin from behind the head round the tip of the tail, a slanting ray at every step
    m = 36; grid = []
    for i, s in enumerate(np.linspace(.13, .985, m)):
        p, n = F.hits([wr(s, 0)]); u = (i/(m-1)); hh = .36*min(1, .25+u*5)*(1-.45*max(0, u-.72)/.28); x = unit(np.cross(P.T(s), V(0, 1, 0))); lean = -P.T(s)*0; tip = p[0]+V(0, hh, 0)+P.T(s)*hh*.16+x*.06*math.sin(i*.75); grid.append([p[0]-V(0, .07, 0), tip])
    e, d = P(1), P.T(1); grid += [[e-V(0, .02, 0)-d*.05, e+V(0, .16, 0)+d*.30], [e-V(0, .03, 0), e+V(0, .03, 0)+d*.40], [e-V(0, .06, 0)-d*.10, e-V(0, .12, 0)+d*.30], [e-V(0, .08, 0)-d*.24, e-V(0, .19, 0)+d*.02]]
    long_ = grp("long_fin", [web("sheet", grid, .046, FI, FR, .030, .024, cover=1.0, lap=1.04), spl("edge1", [(*k[1], .034) for k in grid[:21]], FI), spl("edge2", [(*k[1], .034) for k in grid[20:]], FI)]); fins = []
    for g in (1, -1):
        a, b = F.hits([wr(.075, g*84), wr(.095, g*112)])[0]; w = unit((a-P(.075))*V(1, 0, 1)); d = P.T(.085); fins.append(web(f"side_fin{g}", fan([a-w*.05, (a+b)/2-w*.03, b-w*.05], [a+w*.20+d*.62+V(0, .26, 0), a+w*.30+d*.88-V(0, .06, 0), b+w*.26+d*.60-V(0, .22, 0)], 8, w*.05), .045, FI, FR, .026, .017))
    lat = [B.groove(f"line{g}", F, wr, [(s, g*78) for s in np.linspace(.07, .93, 20)], [.012, *[.019]*18, .010], C2, .016, blend=.02) for g in (1, -1)]
    g_ = np.random.default_rng(5); sp, done = [], []
    while len(sp) < 46:
        s, a = g_.uniform(.075, .93), g_.uniform(16, 74)*g_.choice((-1, 1)); p = P(s)+V(0, 0, a*.012)
        if any(np.linalg.norm(p-q) < .24 for q in done): continue
        done.append(p); w = P.r(s)*g_.uniform(.12, .26); sp.append(B.spot(f"fleck{len(sp)}", F, wr, (s, a), (w*g_.uniform(1.1, 1.9), w), C3 if len(sp) % 3 else C2, .010, float(g_.uniform(-25, 25))))
    rk = foot_cuts(B.boulder("stone", (-.42, 0, 1.38), (3.05, 1.22, 3.05), ST, cuts=15, seed=4, soft=.05, c2=ST2), (1.62, 1.62), ST2, 3, 8); bed = [spl("bed", [(*(P(s)-V(0, .03, 0)), P.r(s)*1.03) for s in np.linspace(.08, .62, 9)], ST2, .05, mode="sub")]
    Ls = [("Fish", [spl("fish", [(*P(s), max(.02, P.r(s)-.10)) for s in np.linspace(.0, .94, 16)], "#e09a8c")], .6), ("Skin", [grp("skin", [*body, *sk, *lat, H("Cuts", solid(cut), mode="sub"), H("Head", [*ec, *lip], blend=.006), H("Folds", solid(folds), mode="sub", blend=.012), *sp]), long_, *fins], .38), ("Skin_belly", [grp("belly", bl), grp("chin", [chin, H("Cuts", solid(cut), mode="sub")])], .42), ("Eyes", [H("Eyes", ey)], .08), ("Sand", [grp("stone", [rk, *bed])], .95)]
    out("eel", "Eel in a long S, its head raised from a flat sandy stone, the body running down behind it over the ground. Drawn in units of 10 cm inside a shrunk group. Mass: one tapering tube, deeper towards the tail; a pointed head with a lower jaw a little longer than the upper. Cut: long mouth between soft lips, small gill slit, a fine line along each side, the bed of the body in the stone. Added: one low fin from behind the head to the tip of the tail and round it, with a slanting ray at every step; round fins behind the gills, nose tubes, small flat flecks; the yellow belly is the same tube set lower, so that it ends in a crisp waving line. No symmetry but in the head.",
        "eel", ["moray", "eels"], ["harbour"], Ls, {"Fish": "fish", "Skin": FUR(), "Skin_belly": FUR(), "Eyes": "obsidian", "Sand": "sand"}, .1, ("Skin", "Skin_belly", "Sand"), head=(V(o)+rot(ro)@(V(0, .165, .50)*ln), .31*ln, facing(ro)))


# ================================================================ catfish (1 unit = 10 cm)
def catfish():
    C, C2, C3, W, FI, FR, SA, SA2, LI, N = "#93a18e", "#737f6b", "#b1baa1", "#e9dfc6", "#aca092", "#857b6e", "#dcc596", "#cfb585", "#d3b3a0", "#3a3f36"
    Y = 3.35; rows_ = [(4.02, -.13, .23, .46, .0), (3.72, -.12, .40, .76, .0), (3.20, -.08, .60, .97, .0), (2.45, .00, .80, 1.03, .0), (1.60, .06, .96, .90, .0), (.55, .05, .97, .74, .0), (-.60, .03, .80, .56, .02), (-1.70, .05, .58, .37, .09), (-2.55, .09, .43, .23, .20), (-3.10, .11, .40, .16, .30)]
    rows_ = [(z, Y+m, h, w, x) for z, m, h, w, x in rows_]; body = tubes(rows_, C, .16); X = lambda z: at_z(rows_, z)[3]
    head = [ball("skull", [0, Y+.20, 2.75], [1.15, .95, 1.75], C, blend=.20), ball("cheek", [.56, Y-.12, 2.55], [.90, 1.05, 1.35], C, blend=.20, **m_), spl("ridge", [(0, Y+.42, 3.35, .16), (0, Y+.66, 2.60, .20), (0, Y+.88, 1.75, .20), (0, Y+.98, 1.10, .16)], C, .18), ball("brow", [.62, Y+.32, 3.02], [.42, .34, .58], C, blend=.14, **m_)]
    base = [*body, *head]; F = B.Hide(base); s1 = side(1)
    rim = lambda q, y: (V(4*math.sin(math.radians(q)), Y+y, 3.30+4*math.cos(math.radians(q))), -V(math.sin(math.radians(q)), 0, math.cos(math.radians(q))))
    mouth = [B.lay("mouth", F, rim, [(q, -.155-.080*(abs(q)/95)**3) for q in (-95, -84, -70, -52, -35, -17, 0, 17, 35, 52, 70, 84, 95)], [.024, .040, .050, .055, .058, .060, .060, .060, .058, .055, .050, .040, .024], .004, N, .012, mode="sub")]
    lip = [B.lay("lip_up", F, rim, [(0, -.080), (18, -.080), (36, -.084), (54, -.092), (70, -.108), (84, -.140)], [.075, .075, .072, .068, .060, .040], -.030, LI, .05, **m_), B.lay("lip_low", F, rim, [(0, -.240), (18, -.240), (36, -.243), (54, -.250), (70, -.262), (85, -.278)], [.080, .080, .076, .070, .060, .040], -.034, LI, .05, **m_)]
    gill = [B.groove("gill", F, s1, [(1.95, Y+.62), (1.72, Y+.30), (1.66, Y-.10), (1.84, Y-.46), (2.25, Y-.68)], [.035, .055, .060, .055, .035], C2, .060, blend=.05, **m_), B.groove("gill2", F, s1, [(2.42, Y+.18), (2.30, Y-.12), (2.42, Y-.42)], [.02, .035, .02], C2, .026, blend=.06, **m_)]
    ec, ey = round_eye(F, (.74, Y+.26, 3.02), 66, 22, .135, "#e2bd62", C2, "#2f342b")
    nost = [ball("nostril", R(F.hits([over(.26, 3.62)])[0][0]), [.09, .10, .12], N, mode="sub", blend=.02, **m_)]
    # pale belly, its border in slow waves; dark and light mottles that lie flush in the skin
    wave = [(4.35, -.35), (3.90, -.33), (3.30, -.36), (2.70, -.42), (2.10, -.40), (1.50, -.50), (.90, -.44), (.30, -.52), (-.30, -.40), (-.90, -.42), (-1.60, -.28), (-2.30, -.24), (-3.10, -.18)]
    belly = patches("belly", [*body, head[1]], region("where", [(z, Y+y) for z, y in wave], 2.2, W, -1, X), W, .030, blend=0)
    g = np.random.default_rng(3); mt, done = [], []; F2 = B.Hide([*base])
    while len(mt) < 46:
        z = g.uniform(-2.7, 2.9); m, h, w, x = at_z(rows_, z); a = g.uniform(-.34, .78); sg = g.choice((1, -1)); y = m+h*a; q = float(g.choice([.10, .15, .22, .30], p=[.3, .35, .25, .1]))*(.6+.5*h)
        if any((z-c)**2+(y-b)**2+(4 if sg != e else 0) < ((q+k)*.62+.07)**2 for c, b, k, e in done) or 1.35 < z < 2.65 or (z > 2.2 and a < .25): continue
        done.append((z, y, q, sg)); mt.append(B.spot(f"mottle{len(mt)}", F2, side(sg), (z, y), (q*g.uniform(1.1, 1.9), q*g.uniform(.7, 1.0)), C3 if len(mt) % 5 == 0 else C2, .016, float(g.uniform(-35, 35))))
    # whiskers: thick, eight of them; the long pair starts above the corners of the mouth and sweeps back
    wh = []
    for sg, d in ((1, 0), (-1, .08)):
        a = lambda x, y, z, r: (sg*x, Y+y, z, r)
        wh += [spl(f"long{sg}", [a(.52, -.09, 3.96, .125), a(.86, -.06, 4.12, .110), a(1.34, -.10-d, 4.02, .100), a(1.78, -.30-d, 3.58, .090), a(2.02, -.62-d, 2.90, .078), a(2.06, -.92-d, 2.20, .062), a(1.92, -1.02-d, 1.62, .044)], C2, .05),
               spl(f"nose{sg}", [a(.26, .16, 3.70, .080), a(.34, .42, 3.80, .070), a(.50, .74+d, 3.70, .058), a(.68, .92+d, 3.42, .040)], C2, .03),
               spl(f"chin{sg}", [a(.40, -.38, 3.76, .095), a(.50, -.66, 3.86, .085), a(.60, -1.02-d, 3.70, .074), a(.62, -1.36-d, 3.34, .060), a(.56, -1.52-d, 2.92, .042)], C3, .04), spl(f"chin2{sg}", [a(.15, -.36, 3.90, .085), a(.19, -.62, 4.02, .075), a(.26, -.92+d, 3.94, .064), a(.33, -1.16+d, 3.66, .046)], C3, .04)]
    # fins: rays with panels; a stout spine in front of the back and breast fins
    TX = lambda z: X(max(-3.1, z)); fins = [web("back_fin", fan([(0, Y+.92, 1.35), (0, Y+.94, .95), (0, Y+.90, .48)], [(0, Y+2.18, .78), (.03, Y+1.98, .22), (.0, Y+1.46, -.10)], 8, (0, .04, .06)), .060, FI, FR, .046, .030), spl("back_spine", [(0, Y+.88, 1.46, .105), (0, Y+1.55, 1.18, .080), (0, Y+2.24, .80, .034)], C2, .03),
        web("fat_fin", fan([(TX(-1.2), Y+.62, -1.10), (TX(-1.6), Y+.52, -1.62)], [(TX(-1.6), Y+.98, -1.62), (TX(-1.9), Y+.92, -1.92), (TX(-1.9), Y+.66, -1.98)], 5), .070, FI, FR, .05, .034),
        web("vent_fin", fan([(TX(-.5), Y-.62, -.42), (TX(-1.4), Y-.52, -1.35), (TX(-2.2), Y-.34, -2.20)], [(TX(-1), Y-1.24, -.88), (TX(-1.9)+.03, Y-1.16, -1.92), (TX(-2.6), Y-.66, -2.72)], 13, (0, -.04, .05)), .055, FI, FR, .042, .028)]
    TR = lambda y, z: (X(-3.1)+.06*(-3.1-z), Y+.11+y, z); fins.append(web("tail_fin", fan([TR(.34, -3.02), TR(.18, -3.12), TR(0, -3.14), TR(-.18, -3.12), TR(-.34, -3.02)], [TR(1.24, -4.46), TR(.86, -4.58), TR(.0, -4.06), TR(-.86, -4.54), TR(-1.20, -4.40)], 17, lambda u: (0, .10*(1-2*u), .02)), .060, FI, FR, .044, .028))
    for sg in (1, -1):
        q = lambda x, y, z: (sg*x, Y+y, z); fins += [web(f"breast_fin{sg}", fan([q(.70, -.50, 1.52), q(.72, -.56, 1.22), q(.66, -.60, .98)], [q(1.92, -1.06-.06*sg, .92), q(1.72, -1.20, .42), q(1.22, -1.06, .22)], 9, (sg*.04, .08, .05)), .060, FI, FR, .044, .030), spl(f"breast_spine{sg}", [(*q(.64, -.48, 1.58), .100), (*q(1.30, -.74, 1.38), .080), (*q(1.98, -1.08-.06*sg, .92), .034)], C2, .03), web(f"belly_fin{sg}", fan([q(.34, -.70, .12), q(.32, -.68, -.14)], [q(.82, -1.36, -.34), q(.70, -1.36, -.70), q(.44, -1.08, -.82)], 7, (sg*.03, 0, .04)), .055, FI, FR, .040, .028)]
    lat = [B.groove(f"line{sg}", F, side(sg), [(z, Y+.18-.02*(z-1.4)) for z in np.linspace(1.45, -2.9, 10)], [.014, *[.026]*8, .014], C2, .022, blend=.03) for sg in (1, -1)]
    sa = sand((2.90, .34, 2.60), SA, SA2, 4, (0, .55), 4, ((.78, .20, 1.16, (.34, .24, .28), "#b9aa94"), (.96, .12, .84, (.22, .16, .20), "#a59683"), (-.70, .22, -.05, (.30, .22, .26), "#c4b6a0")))
    Ls = [("Fish", inflate(body, -.14, "#e09a8c"), .6), ("Skin", [grp("skin", [*base, *lip, *mouth, *gill, *nost, *lat, grp("lids", ec), *mt]), *wh, *fins], .40), ("Skin_belly", [grp("belly", [belly, *gill[:2]])], .42), ("Eyes", ey, .08), ("Sand", sa, .95), ("Wood", [grp("post", perch(Y-.86, None, ("#9a7650", "#6f5236"), (0, .55), .155))], .8)]
    out("catfish", "Catfish on a little post that stands in a mound of sand, the tail bent to one side. Drawn in units of 10 cm inside a shrunk group. Mass: a head far broader than high that turns into a body higher than broad, from four tubes that melt together. Cut: a wide mouth between thick lips, gill covers, nostrils, a line along the sides. Added: eight thick whiskers (the long pair sweeps back, two pairs hang from the chin, a short pair stands on the nose), fins as rays with thin panels between them, a stout spine in front of back and breast fins, long fin under the tail, forked tail; pale belly with a waving border and flush mottles in two tones. Mirror: head; tail, whiskers and mottles differ.",
        "catfish", ["cat fish", "whiskered fish"], ["harbour"], Ls, {"Fish": "fish", "Skin": FUR(), "Skin_belly": FUR(), "Eyes": "obsidian", "Sand": "sand", "Wood": "driftwood"}, .1, ("Sand",), head=((0, Y+.50, 2.80), 1.70))


# ================================================================ tuna (1 unit = 20 cm)
def tuna():
    BL, BL2, BA, SI, SI2, YE, FD, SA, SA2, N = "#4478b4", "#33639c", "#86b9dc", "#dfe5e8", "#b4bfc7", "#f0c63e", "#4d6a8c", "#dcc596", "#cfb585", "#27323d"
    Y = 3.30; rows_ = [(4.42, -.04, .10, .08), (4.14, -.04, .32, .24), (3.62, -.03, .64, .48), (2.80, .00, .98, .74), (1.75, .03, 1.18, .90), (.60, .04, 1.18, .90), (-.60, .04, .99, .74), (-1.80, .03, .68, .48), (-2.75, .02, .39, .27), (-3.45, .02, .19, .16), (-3.95, .02, .15, .12)]
    rows_ = [(z, Y+m, h, w) for z, m, h, w in rows_]; body = tubes(rows_, SI, .14); base = [*body]; F = B.Hide(base); s1 = side(1)
    # dark blue back over a light band over the silver sides, each a skin of its own with a clean flowing edge
    w1 = [(4.60, .10), (4.0, .13), (3.3, .24), (2.4, .36), (1.4, .44), (.3, .46), (-.8, .40), (-1.8, .27), (-2.7, .13), (-3.4, .05), (-4.1, .04)]; w2 = [(4.60, .02), (4.0, .02), (3.3, .06), (2.4, .10), (1.4, .16), (.3, .22), (-.8, .20), (-1.8, .13), (-2.7, .04), (-3.4, -.02), (-4.1, -.02)]
    band = patches("band", body, region("where", [(z, Y+y) for z, y in w2], 3.0, BA), BA, .016, blend=0); blue = patches("back", body, region("where", [(z, Y+y) for z, y in w1], 3.0, BL), BL, .034, blend=0); TF = B.Hide(inflate(body, .034, BL))
    rim = lambda z, y: (V(4, Y+y, z), V(-1, 0, 0)); bow = lambda q, y: (V(4*math.sin(math.radians(q)), Y+y, 3.70+4*math.cos(math.radians(q))), -V(math.sin(math.radians(q)), 0, math.cos(math.radians(q)))); mouth = [B.lay("mouth", TF, bow, [(q, -.078-.016*(abs(q)/97)**2) for q in (-97, -84, -60, -36, -18, -7, 0, 7, 18, 36, 60, 84, 97)], [.014, .026, .031, .032, .032, .031, .031, .031, .032, .032, .031, .026, .014], -.010, N, .006, mode="sub")]
    lip = [B.lay("lip_low", F, rim, [(4.40, -.134), (4.20, -.140), (3.98, -.146), (3.78, -.156)], [.022, .034, .036, .022], -.010, SI2, .03, **m_), B.lay("jaw_bone", F, rim, [(4.10, -.030), (3.92, -.036), (3.76, -.046), (3.64, -.080)], [.020, .036, .040, .026], -.012, SI2, .03, **m_)]
    gill = [B.groove("gill", TF, s1, [(2.62, Y+.62), (2.34, Y+.34), (2.24, Y-.04), (2.34, Y-.42), (2.70, Y-.74)], [.026, .040, .046, .040, .026], N, .058, blend=.02, **m_), B.groove("gill2", TF, s1, [(3.10, Y+.20), (2.94, Y-.06), (3.02, Y-.36), (3.26, Y-.52)], [.018, .028, .028, .018], SI2, .050, blend=.03, **m_)]
    ec, ey = round_eye(TF, (.46, Y+.12, 3.52), 74, 6, .168, "#cfd6cf", SI2, "#33404b", face=.06)
    nost = [ball("nostril", R(TF.hits([look((.2, Y+.20, 3.95), 46, 28)(0, 0)])[0][0]), [.05, .035, .07], N, mode="sub", blend=.01, **m_)]
    lat = [B.groove(f"line{sg}", TF, side(sg), [(2.10, Y+.56), (1.80, Y+.78), (1.30, Y+.80), (.6, Y+.68), (-.3, Y+.61), (-1.2, Y+.50), (-2.0, Y+.35), (-2.8, Y+.20)], [.012, *[.022]*6, .012], BL2, .020, blend=.02) for sg in (1, -1)]
    # fins: a folding sail of rays in front, sickles behind it and below, a crescent of a tail on a thin keeled root
    sail = [web("sail", fan([(0, Y+1.16, 2.02), (0, Y+1.17, 1.30), (0, Y+1.08, .32)], [(0, Y+2.12, 1.66), (0, Y+1.66, .82), (0, Y+1.30, .10)], 13, lambda u: (.012*math.sin(9*u), .02, .05)), .040, FD, BL2, .040, .022, cover=.88)]
    sick = [fin("back_sickle", (.16, Y+.98), (-.86, Y+2.18), (-.52, Y+.90), .105, YE, .10, .22, blend=.05), fin("vent_sickle", (-.10, Y-.92), (-1.06, Y-2.10), (-.74, Y-.78), .100, YE, .10, .22, blend=.05), spl("back_tip", [(0, Y+1.84, -.69, .048), (0, Y+2.05, -.795, .034), (0, Y+2.15, -.845, .020)], YE, .01), spl("vent_tip", [(0, Y-1.78, -.90, .048), (0, Y-1.98, -1.005, .034), (0, Y-2.07, -1.045, .020)], YE, .01)]
    tail = [fin("tail_up", (-3.62, Y+.05), (-5.05, Y+2.02), (-4.22, Y+.05), .120, FD, .13, .14, blend=.05), fin("tail_low", (-3.62, Y-.01), (-4.98, Y-1.96), (-4.22, Y-.01), .120, FD, .13, .14, blend=.05), ball("tail_root", [0, Y+.02, -3.98], [.22, .40, .62], FD, blend=.08), ball("keel", [.13, Y+.02, -3.52], [.26, .075, 1.05], FD, blend=.04, **m_), *[ball(f"small_keel{i}", [.07, Y+.02+dy, -4.02], [.14, .05, .42], FD, blend=.02, rotate=[0, 0, 18*np.sign(dy)], **m_) for i, dy in enumerate((.10, -.10))]]
    tl = [spl(f"tail_ray{i}{'ud'[k]}", [(0, Y+.02+q*.16*f, -3.98-.04*f, .05), (0, Y+.02+q*.75*(.7+.3*f), -4.12-.34*f, .060), (0, Y+.02+q*1.20*(.75+.25*f), -4.42-.36*f, .050)], BL2, .02) for k, q in enumerate((1, -1)) for i, f in enumerate((.35, .75, 1.10))] if False else []
    fl = []
    for q, z0, z1, n_ in ((1, -.95, -3.10, 9), (-1, -1.18, -3.10, 8)):
        for i, z in enumerate(np.linspace(z0, z1, n_)): m, h, w, _ = at_z(rows_, z); s_ = .26-.013*i; a = V(0, m+q*(h-.03), z); b = a+V(0, q*s_*.82, -s_*.95); fl.append(B.muscle(f"finlet{'ud'[q < 0]}{i}", a, b, .060, s_*.46, YE, .012, out=(1, 0, 0), long=1.18))
    pect = [grp(f"breast{sg}", [fin("sickle", (.24, -.03), (-1.52, 1.10), (-.26, -.03), .062, FD, .10, .13)], at=[sg*.80, Y-.02, 1.72], rotate=[-26, 0, sg*-(72 if sg > 0 else 69)], blend=.03) for sg in (1, -1)] if False else []
    for sg in (1, -1): q = lambda x, y, z: (sg*x, Y+y, z); pect.append(web(f"breast_fin{sg}", fan([q(.80, .02, 1.96), q(.84, -.12, 1.84), q(.82, -.22, 1.70)], [q(1.22+.05*sg, -.30, -.42), q(1.18+.05*sg, -.42, .10), q(1.02, -.44, .82)], 8, (sg*.14, .06, .02), K=3), .030, FD, BL2, .036, .026, cover=1.0)); pect[-1]["children"].append(spl("hem", [q(1.22+.05*sg, -.30, -.42)+(.026,), q(1.20+.05*sg, -.385, -.12)+(.030,), q(1.18+.05*sg, -.42, .10)+(.030,), q(1.02, -.44, .82)+(.030,), q(.82, -.22, 1.70)+(.034,)], FD)); pect.append(web(f"belly_fin{sg}", fan([q(.32, -1.02, 1.42), q(.28, -1.06, 1.14)], [q(.60, -1.74, .74), q(.46, -1.52, .58), q(.34, -1.26, .62)], 6, (0, 0, .03)), .028, SI2, FD, .036, .026))
    sa = sand((3.10, .36, 3.00), SA, SA2, 6, (0, .55), 4, ((-.82, .22, 1.20, (.40, .28, .32), "#b9aa94"), (-1.02, .13, .86, (.24, .18, .22), "#a59683"), (.80, .22, -.10, (.32, .24, .28), "#c4b6a0")))
    Ls = [("Fish", inflate(body, -.13, "#c9605a"), .6), ("Skin", [grp("silver", [*base, *lip, *mouth, *gill, *nost, *pect[1::2]]), grp("lids", ec)], .28), ("Skin_blue", [grp("band", [band, *mouth, *gill, *nost]), grp("blue", [blue, *sail, *tail, *gill[:1], *lat, *nost]), *pect[0::2]], .32), ("Skin_yellow", [*sick, *fl], .40), ("Eyes", ey, .06), ("Sand", sa, .95), ("Wood", [grp("post", perch(Y-1.05, None, ("#9a7650", "#6f5236"), (0, .55), .19, 5))], .8)]
    out("tuna", "Tuna of 1.9 m on a post that stands in a mound of sand. Drawn in units of 20 cm inside a shrunk group. Mass: a hard torpedo, deepest before the middle, that runs out in a very thin tail root; one body from four tubes. The dark blue back and the light band below it are skins of their own with a clean flowing edge on the silver sides. Cut: mouth, gill covers, nostrils, a fine line that bows up over the breast fin. Added: crescent tail as two flat lenses with a hollow rear edge, keels at its root, a folding back fin of rays and panels, yellow sickles behind it and below, a row of small yellow finlets along both edges, long breast fins laid back. Mirror: all but post and sand.",
        "tuna", ["tuna fish", "tunny"], ["harbour"], Ls, {"Fish": "fish", "Skin": FUR(), "Skin_blue": FUR(), "Skin_yellow": "skin", "Eyes": "obsidian", "Sand": "sand", "Wood": "driftwood"}, .2, ("Sand",), head=((0, Y+.52, 3.10), 1.02))



# ================================================================ tadpole (1 unit = 1 cm: true size, 5 cm)
def tadpole():
    C, C2, C3, W, FI, FR, ST, ST2, GO = "#8b9359", "#6c7544", "#b0b36f", "#d9d2a6", "#b9b98a", "#8b8d58", "#a9a69e", "#96938b", "#d8bd62"
    Y = 1.52; body = [spl("body", [(0, Y-.02, 1.62, .46), (0, Y+.02, 1.22, .66), (0, Y+.02, .72, .765), (0, Y-.03, .20, .740), (0, Y-.02, -.26, .560), (0, Y+.03, -.62, .340)], C), ball("wide", [0, Y-.02, .66], [1.92, 1.34, 1.90], C, blend=.18), ball("brow", [.42, Y+.40, 1.20], [.62, .46, .70], C, blend=.16, **m_), ball("snout", [0, Y-.08, 1.74], [.92, .66, .62], C, blend=.18)]
    tp = [(0, Y+.02, -.30, .400), (.0, Y+.05, -.75, .275), (.10, Y+.08, -1.22, .205), (.20, Y+.11, -1.72, .155), (.13, Y+.13, -2.22, .112), (-.08, Y+.16, -2.66, .076), (-.24, Y+.22, -3.04, .045), (-.25, Y+.28, -3.34, .022)]; P = Path(tp)
    tail = [spl("tail", [(*P(s), P.r(s)) for s in np.linspace(0, 1, 14)], C, .16)]; base = [*body, *tail]; F = B.Hide(base); HF = B.Hide(body)
    # high wavy fins above and below the tail: a vein at every step, thin panels between, one soft edge along the outside
    m = 17; fins = []; g = np.random.default_rng(2)
    for nm, q, s0, tall in (("up", 1, .04, (.10, .42, .62, .70, .66, .54, .34, .06)), ("low", -1, .13, (.08, .32, .47, .52, .48, .40, .25, .05))):
        grid, edge = [], []
        for i, u in enumerate(np.linspace(0, 1, m)):
            s = s0+(1.0-s0)*u; p, d = P(s), P.T(s); x = unit(np.cross(d, V(0, 1, 0))); up = unit(np.cross(x, d)); up = up if up[1] > 0 else -up; hh = float(np.interp(u, np.linspace(0, 1, 8), tall))*(1+.05*math.sin(i*1.7)); w = .085*math.sin(1.15*i+(0 if q > 0 else 1.3))*min(1, u*3)
            r_ = P.r(s); grid.append([p+up*q*r_*.72, p+up*q*(r_+hh*.55)+d*hh*.16+x*w*.45, p+up*q*(r_+hh)+d*hh*.34+x*w])
        fins.append(web(f"fin_{nm}", grid, .026, FI, FR, .028, .019, cover=1.0, lap=1.05, end=.93)); fins.append(spl(f"edge_{nm}", [(*k[-1], .030) for k in grid], FI))
    e, d = P(1.0), P.T(1.0); fins.append(spl("tip", [(*(e-d*.25), .050), (*(e+d*.05), .040), (*(e+d*.20), .018)], FI))
    # face: large calm eyes, a small smile, nostrils; the breathing hole on the left side
    ec, ey = round_eye(HF, (.56, Y+.36, 1.36), 52, 20, .265, "#e2b54e", C2, "#2f3220", .64, .22, .02)
    rim = lambda q, y: (V(4*math.sin(math.radians(q)), Y+y, 1.10+4*math.cos(math.radians(q))), -V(math.sin(math.radians(q)), 0, math.cos(math.radians(q))))
    mouth = [B.groove("smile", HF, rim, [(0, -.235), (12, -.232), (24, -.220), (36, -.195), (47, -.150), (54, -.100)], [.026, .027, .027, .026, .022, .012], "#4a3626", .040, blend=.012, **m_)]
    lip = [B.lay("lip", HF, rim, [(-34, -.275), (-18, -.300), (0, -.308), (18, -.300), (34, -.275)], [.03, .055, .062, .055, .03], -.026, C3, .05)]
    nost = [ball("nostril", R(HF.hits([look((.17, Y+.14, 1.9), 22, 24)(0, 0)])[0][0]), [.060, .045, .08], "#2f3220", mode="sub", blend=.02, **m_)]
    vent = [B.lay("spout", HF, side(1), [(.18, Y-.12), (.02, Y-.08), (-.14, Y-.04)], [.05, .075, .07], [-.02, .0, .02], C, .05), ball("spout_hole", R(HF.hits([side(1)(-.17, Y-.035)])[0][0]+V(.03, 0, -.03)), [.09, .075, .10], C2, mode="sub", blend=.01)]
    folds = [B.groove("cheek", HF, side(), [(1.02, Y+.02), (.88, Y-.18), (.92, Y-.42)], [.02, .035, .02], C2, .022, blend=.06, **m_)]
    # pale belly with a flowing edge, the coiled gut faintly drawn on it; small gold flecks
    wave = [(2.3, -.36), (1.9, -.34), (1.5, -.30), (1.1, -.27), (.7, -.30), (.3, -.24), (-.1, -.26), (-.5, -.16), (-.9, -.14)]; belly = patches("belly", [body[0], body[1], body[3]], region("where", [(z, Y+y) for z, y in wave], 1.6, W, -1), W, .022, blend=0)
    fl, done = [], []
    for _ in range(4000):
        if len(fl) >= 44: break
        z = g.uniform(-2.3, 1.5); a = g.uniform(8, 100)*g.choice((-1, 1)); q = g.uniform(.045, .105)*(1 if z > -.6 else .62)
        v = wrap([(0, Y, 1.5), (0, Y, .8), (0, Y, .1), *[p[:3] for p in tp[1:7]]]); t = (1.5-z)/4.6; o_ = v(t, a); p, n = F.hits([o_]); p = p[0]
        if any(np.linalg.norm(p-k) < q+w+.05 for k, w in done) or (p[2] > .85 and np.linalg.norm(abs(p[0])-.56)+abs(p[1]-Y-.36) < .55) or p[1] < Y-.12: continue
        done.append((p, q)); fl.append(B.spot(f"fleck{len(fl)}", F, v, (t, a), (q*g.uniform(1, 1.6), q), GO if len(fl) % 3 == 0 else C3, .010, float(g.uniform(0, 180))))
    peb = [ball("stone", [.05, .28, .38], [2.55, 1.50, 2.20], ST, rotate=[0, 24, 4]), ball("shoulder", [-.40, .22, .10], [1.75, 1.20, 1.70], ST, blend=.34, rotate=[0, -12, 5]), *[{**x, "mode": "sub", "blend": .05} for x in inflate(body[:2], .012, ST)]]
    Ls = [("Meat", inflate([body[0], tail[0]], -.10, "#a8443c"), .6), ("Skin", [grp("skin", [*base, *lip, *mouth, *folds, *nost, *vent, grp("lids", ec), *fl]), grp("fins", fins)], .30), ("Skin_belly", [grp("belly", [belly, *mouth])], .36), ("Eyes", ey, .06), ("Stone", [grp("pebble", peb)], .7)]
    out("tadpole", "Tadpole at its true size of 5 cm, its belly on a smooth pebble. Drawn in centimetres inside a shrunk group. Mass: a round head and body in one, a little broader than high, that runs out in a slim tail bent in an S. Cut: smile, nostrils, the breathing hole on its left side, soft cheek folds, the bed in the pebble. Added: large calm eyes on low bulges, high wavy fins above and below the tail with a vein at every step and thin panels between them, small flush flecks, pale belly with a flowing edge. Mirror: head; tail and flecks are not symmetric.",
        "tadpole", ["polliwog", "pollywog"], ["garden"], Ls, {"Meat": "meat", "Skin": FUR(), "Skin_belly": FUR(), "Eyes": "obsidian", "Stone": "stone"}, .01, ("Stone",), head=((0, Y+.62, .98), 1.52))


# ================================================================ snail (1 unit = 1 cm: true size, 6 cm)
def snail():
    SH, SH2, BD, GR, LIP, C, C2, C3, SO = "#cb9054", "#d8a263", "#7d4a28", "#b27740", "#ecd6b0", "#b5a183", "#978469", "#cbb99b", "#d8c8ab"
    # shell: a tube round an axis that leans out to the side; every turn is half as large as the one before
    ax = unit(V(.86, .34, -.18)); FW = unit(V(0, 0, 1)-ax*ax[2]); UP = np.cross(FW, ax); UP = UP if UP[1] > 0 else -UP; O = V(-.42, 2.02, -.62); RO, RR, HT, Wd = .98, .97, 1.62, 1.95; a0 = -52
    def coil(t): f = Wd**(-t); a = math.radians(a0+360*t); return O+(FW*math.cos(a)+UP*math.sin(a))*RO*f+ax*HT*(1-f), RR*f
    def tan(t): d = coil(t+.004)[0]-coil(t-.004)[0]; return unit(d)
    tube = []
    for i, (t0, t1) in enumerate(((0, .92), (.86, 1.86), (1.78, 2.80), (2.70, 4.2))): tube.append(spl(f"turn{i}", [(*coil(t)[0], max(.012, coil(t)[1])) for t in np.linspace(t0, t1, 14)], SH, .012 if i else 0))
    p0, r0 = coil(0); d0 = -tan(0); M0 = basis(d0, ax); tube[0] = grp("last_turn", [tube[0], {**cyl("mouth_plane", R(p0+d0*r0*.60), r0*1.12, r0*1.2, C3, mode="sub"), "rotate": euler(M0)}])
    apex = [ball("apex", R(coil(4.0)[0]+ax*.02), [.22, .22, .22], SH2, blend=.05)]
    # growth lines: thin discs across the tube, uneven; bands: broad ribbons that follow the coil just under the surface
    g = np.random.default_rng(7); lines, bands = [], []; t = .035; i = 0
    while t < 2.35:
        p, r = coil(t); q = 1.005+.010*g.random()+(.012 if i % 9 == 0 else 0); lines.append({**S("cylinder", f"growth{i}", R(p), R([2*r*q, r*g.uniform(.022, .050), 2*r*q]), (GR, SH2, SH2, GR, SH2)[i % 5], round=.5), "rotate": euler(basis(tan(t), ax)), "blend": .008}); t += g.uniform(.022, .044)*(1+.30*t); i += 1
    def ribbon(n, ang, w, t0, t1, m, lift=.034):
        """A flat band on the outside of the tube, `ang` degrees from the side away from the axis towards the tip."""
        q = []
        for t in np.linspace(t0, t1, m): p, r = coil(t); a = math.radians(a0+360*t); e = FW*math.cos(a)+UP*math.sin(a); b = math.radians(ang); d = e*math.cos(b)+ax*math.sin(b); k = r*w*(1 if t0+.02 < t else .6); rb = (k*k+(lift*r)**2)/(2*lift*r)*.9; q.append((*(p+d*(r+lift*r*.9-rb)), max(.0105, rb)))
        return [spl(n, q, BD, 0)]
    for n, an, w in (("band_top", 62, .115), ("band_mid", 28, .150), ("band_low", -22, .115)):
        for j, (u0, u1) in enumerate(((-.012, .80), (.77, 1.60), (1.57, 2.40))): bands += ribbon(f"{n}{j}", an, w, u0, u1, 15) if n != "band_low" or j == 0 else []
    lipr = [grp("lip", [S("cylinder", "rim", [0, 0, 0], [2*r0*1.085, .150, 2*r0*1.085], LIP, round=.9), S("cylinder", "hole", [0, .10, 0], [2*r0*.86, .30, 2*r0*.86], LIP, mode="sub", blend=.05)], at=R(p0+d0*.03), rotate=euler(M0))]
    # body: a flat-soled foot with a waving skirt, neck and head raised, two long and two short feelers
    foot = [spl("foot", [(.02, .13, -3.00, .055), (.0, .22, -2.45, .20), (-.04, .30, -1.70, .38), (-.03, .36, -.80, .54), (.0, .40, .10, .60), (.03, .40, 1.00, .54), (.06, .34, 1.66, .40), (.08, .20, 2.12, .20)], C), spl("back", [(-.05, .62, -1.35, .34), (-.05, .80, -.60, .52), (.0, .88, .20, .56), (.04, 1.00, 1.05, .50), (.08, 1.22, 1.70, .42), (.11, 1.46, 2.12, .37)], C, .22), spl("mantle", [(-.10, 1.50, -.55, .62), (-.08, 1.36, .05, .64), (-.02, 1.20, .60, .56)], C, .20)]
    head = [ball("head", [.13, 1.52, 2.30], [.78, .74, .92], C, blend=.18, rotate=[8, 7, 0]), ball("muzzle", [.16, 1.34, 2.66], [.58, .48, .46], C, blend=.14), *[ball(f"lip{q}", [.16+q*.14, 1.20, 2.76], [.26, .24, .26], C3, blend=.06) for q in (1, -1)]]
    sk = []
    for q in (1, -1): sk.append(spl(f"skirt{q}", [(q*(w+.045*math.sin(2.9*i+q))+x, .085+.030*max(0, math.sin(2.2*i+1+q)), z, r) for i, (z, w, x, r) in enumerate(((-2.95, .03, .02, .060), (-2.55, .20, .0, .085), (-2.12, .36, -.02, .100), (-1.68, .49, -.04, .112), (-1.22, .60, -.04, .118), (-.76, .67, -.03, .122), (-.30, .71, -.01, .125), (.16, .73, .0, .125), (.62, .71, .02, .122), (1.06, .66, .03, .118), (1.48, .56, .05, .110), (1.84, .42, .07, .100), (2.10, .22, .08, .092), (2.18, .02, .08, .088)))], SO, .11))
    base = [*foot, *head]; F = B.Hide(base); body = [*base, *sk]
    tent = []; eyes = []
    for q, pts in ((1, ((.28, 1.74, 2.38, .165), (.36, 2.06, 2.50, .118), (.50, 2.50, 2.70, .092), (.66, 2.92, 2.92, .086))), (-1, ((-.02, 1.76, 2.38, .165), (-.12, 2.10, 2.46, .118), (-.30, 2.58, 2.56, .092), (-.42, 3.06, 2.62, .086)))):
        tent.append(spl(f"feeler{q}", pts, C, .08)); e = V(*pts[-1][:3]); d = unit(e-V(*pts[-2][:3])); tent.append(ball(f"knob{q}", R(e+d*.06), [.25, .25, .25], C3, blend=.05)); eyes.append(ball(f"eye{q}", R(e+d*.105+V(0, .012, .065)), [.150, .150, .150], "#1b1512")); eyes.append(ball(f"glint{q}", R(e+d*.105+V(.028, .058, .118)), [.034]*3, "#f6f3ea"))
        tent += [spl(f"short{q}", [(.16+q*.16, 1.34, 2.74, .100), (.16+q*.23, 1.26, 2.96, .076), (.16+q*.29, 1.26, 3.12, .068)], C3, .05)]
    # skin: rows of soft flat warts, each row one tube whose radius swells and sinks; they grow smaller towards the sole
    wr = wrap([(.10, 1.30, 2.45), (.05, .98, 1.55), (.0, .72, .70), (-.03, .58, -.30), (-.04, .42, -1.30), (.0, .24, -2.35), (.02, .15, -2.90)]); warts = []
    for q in (1, -1):
        for j, (an, s0, s1, m, r) in enumerate(((16, .00, .30, 6, .080), (44, -.0, .40, 8, .084), (68, .02, .95, 16, .080), (90, .05, .97, 17, .074), (110, .10, .93, 16, .064))):
            ts = np.linspace(s0, s1, m)+np.r_[0, g.uniform(-.25, .25, m-2), 0]*(s1-s0)/m; k = [];
            for a, b in zip(ts, ts[1:]): k += [(a, 1), ((a+b)/2, 0)]
            k.append((ts[-1], 1)); 
            for c0 in range(0, len(k)-1, 16):
                kk = k[c0:c0+17]; pp, nn = F.hits([wr(max(.002, t), q*(an+5*(-1)**i)) for i, (t, _) in enumerate(kk)]); f = lambda t: 1-.42*max(0, t-.35)
                warts.append(spl(f"warts{q}_{j}_{c0}", [(*(p+n*(-r*.62*f(t) if u else -r*1.5)), r*f(t)*g.uniform(.9, 1.12) if u else .012) for p, n, (t, u) in zip(pp, nn, kk)], C3 if j % 2 else C, .030))
    warts += [B.groove("back_line", F, wr, [(t, 0) for t in np.linspace(.02, .30, 6)], .028, C2, .030, blend=.03)]
    face = [B.groove("mouth", F, front, [(.02, 1.235), (.16, 1.20), (.30, 1.235)], [.018, .026, .018], "#5d4a38", .035, blend=.012)]
    Ls = [("Meat", [spl("meat", [(0, .34, -1.7, .24), (0, .55, -.6, .42), (.0, .62, .4, .44), (.05, .95, 1.4, .32), (.12, 1.45, 2.2, .24)], "#a8443c")], .6), ("Skin", [grp("snail", [*body, *tent, *warts, *face])], .34), ("Shell", [grp("shell", [*tube, *apex, *lines, *bands]), *lipr], .32), ("Eyes", eyes, .06)]
    out("snail", "Garden snail at its true size of 6 cm, creeping with its head up. Drawn in centimetres inside a shrunk group. Mass: the shell is one tube wound round a leaning axis, every turn half as large as the one before, its tip out to the side; the foot is a long flat-soled body that rises into neck and head. Added: uneven growth lines as thin discs across the tube, three dark bands that run with the coil, a pale thick lip at the opening; a waving skirt round the sole, rows of soft warts, two long feelers with eyes at their ends and two short ones. Cut: mouth, line along the neck. No symmetry.",
        "snail", ["slug"], ["garden"], Ls, {"Meat": "meat", "Skin": FUR(), "Shell": FUR("shell"), "Eyes": "obsidian"}, .01, ("Skin",), head=((.12, 1.84, 2.28), .62))



FUN = {k: v for k, v in list(globals().items()) if k in ("seahorse", "jellyfish", "starfish", "shrimp", "eel", "catfish", "tuna", "tadpole", "snail")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
