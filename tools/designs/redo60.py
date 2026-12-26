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


def web(n, grid, t, c, cr=None, r=.02, r1=.012, cover=.93, lap=1.10, every=1, **k):
    """A fin: grid[i] = the points of ray i from root to tip. Thin tapered panels between the rays, the rays as proud ribs that stand out a little past the edge."""
    G = [[V(*p) for p in g] for g in grid]; o = []; K = len(G[0])-1
    for i, (a, b) in enumerate(zip(G, G[1:])):
        for j in range(K):
            a0, a1, b0, b1 = a[j], a[j+1], b[j], b[j+1]; q = cover if j == K-1 else 1.02; a1, b1 = a0+(a1-a0)*q, b0+(b1-b0)*q
            p, e = (a0+b0)/2, (a1+b1)/2; y = unit(e-p); x = (b0-a0)+(b1-a1); x = unit(x-y*(x@y)); w0, w1 = abs((b0-a0)@x), abs((b1-a1)@x); wd = max(w0, w1); wn = min(w0, w1); y = y if w1 <= w0 else -y
            M = np.column_stack([x, y, np.cross(x, y)]); f = max(wn/wd, .12)
            o.append({**box(f"web{i}_{j}", R((p+e)/2), R([wd*lap, np.linalg.norm(e-p)*1.03, t/max(.5, (1+f)/2)]), c, round=.2, rotate=euler(M)), "cone": round(1-f, 3)})
    for i, g in enumerate(G):
        if i % every == 0: m = len(g); o.append(spl(f"ray{i}", [(*p, r+(r1-r)*j/(m-1)) for j, p in enumerate(g)] if m > 2 else [(*g[0], r), (*((g[0]+g[1])/2), (r+r1)/2), (*g[1], r1)], cr or c, .004))
    return grp(n, o, **k)
def fan(roots, tips, m, bow=None, long=None, K=2):
    """Grid for `web`: m rays from the line `roots` to the line `tips`; bow: how far the middle of a ray moves out; long: factor of the length per ray."""
    a, b = curve([(*p, 0) for p in roots], 12)[:, :3], curve([(*p, 0) for p in tips], 12)[:, :3]; g = lambda c, u: V([np.interp(u*(len(c)-1), range(len(c)), c[:, q]) for q in range(3)]); o = []
    for i in range(m):
        u = i/(m-1); p, q = g(a, u), g(b, u); f = long[i % len(long)] if long else 1; q = p+(q-p)*f; w = V(*(bow(u) if callable(bow) else bow or (0, 0, 0))); o.append([p+(q-p)*s+w*4*s*(1-s) for s in np.linspace(0, 1, K+1)])
    return o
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
    C, RI, C2, FI, FR, SA, SA2, WE, WE2, N = "#e9a23a", "#f6c45f", "#d58a2a", "#f7dfa2", "#e6b765", "#dcc596", "#cfb585", "#5f9a57", "#7cb56c", "#7a4417"
    # trunk and tail: (y, z, half width, half depth), then the curl round the weed
    tr = [(2.22, -.05, .110, .125), (2.06, -.16, .118, .140), (1.87, -.205, .135, .165), (1.66, -.165, .165, .215), (1.45, -.095, .186, .258), (1.24, -.075, .180, .250), (1.05, -.125, .150, .192), (.89, -.200, .118, .138), (.73, -.255, .098, .108), (.56, -.268, .084, .088)]
    cy, cz = .515, .150
    for a, q, r in ((200, .385, .077), (232, .355, .071), (270, .325, .065), (315, .290, .059), (0, .255, .053), (50, .222, .047), (100, .190, .041), (150, .158, .036), (205, .130, .031), (262, .110, .026), (318, .098, .020)): t = math.radians(a); tr.append((cy+q*math.sin(t), cz+q*math.cos(t), r, r))
    P = Path([(0, y, z, w, d) for y, z, w, d in tr]); fr = lambda s: unit(np.cross(V(1, 0, 0), P.T(s))*-1)      # fr: the belly side
    ss = np.r_[np.linspace(0, .52, 15), np.linspace(.56, 1, 13)]
    body = [spl("core", [(*P(s), P.r(s)*.93) for s in ss], C)]
    if fr(.2)[2] < 0: fr = (lambda g: lambda s: -g(s))(fr)
    st = np.linspace(0, .47, 12)
    for g, nm in ((1, "belly"), (-1, "back")): body.append(spl(nm, [(*(P(s)+fr(s)*g*max(0, P.r(s, 4)*.93-P.r(s)*.86)), P.r(s)*.86) for s in st], C, .05))
    def at(s, ang, k=1.0):
        """Point on the oval of the ring at s, ang degrees from the belly to the +x side."""
        a = math.radians(ang); w, d = P.r(s)*k, P.r(s, 4)*k; f = fr(s); n = unit(V(1, 0, 0)*math.sin(a)/w+f*math.cos(a)/d); return P(s)+V(1, 0, 0)*w*math.sin(a)+f*d*math.cos(a), n
    # bony rings: a flat oval band at every step, crossed by ridges; a knob where they meet
    rg, kn = [], []; s = .045; i = 0; stops = []
    while s < .985: stops.append(s); s += max(.0185, .034*(P.r(s, 4)/.25)**.45); i += 1
    for i, s in enumerate(stops):
        w, d, h = P.r(s), P.r(s, 4), max(.022, .034*P.r(s)/.18); M = np.column_stack([V(1, 0, 0), P.T(s), np.cross(V(1, 0, 0), P.T(s))]); rg.append({**S("cylinder", f"ring{i}", R(P(s)), R([2*w*1.035+.006, h, 2*d*1.035+.006]), RI, round=.55, blend=.012), "rotate": euler(M)})
        trunk_ = s < .47
        for j, a in enumerate((52, 102, 152) if trunk_ else (48, 140)):
            if s > .80 and j == 0: continue
            p, n = at(s, a); z = (.030 if trunk_ else .021)*(.55+.45*min(1, w/.12))*(1.35 if a > 135 else 1); kn.append(B.muscle(f"knob{i}_{j}", p-n*z*.6, p+n*z*1.25, z*1.35, z*1.35, RI, .010, out=(0, 1, .01), long=1.25, **m_))
    ridge = [spl(f"ridge{j}", [(*at(s, a)[0], .0165) for s in np.linspace(.03, .48, 12)], RI, .012, **m_) for j, a in enumerate((52, 102, 152))]+[spl("keel", [(*at(s, 0)[0], .018) for s in np.linspace(.07, .46, 10)], RI, .012)]
    ridge += [spl(f"tail_ridge{j}", [(*at(s, a+(b-a)*min(1, (s-.48)/.06), .99)[0], .0125) for s in np.linspace(.48, .90, 13)], RI, .010, **m_) for j, (a, b) in enumerate(((52, 48), (152, 140)))]
    # head: a deep narrow skull, long tube of a snout with a small flared mouth, a crown on top
    o, ro, ln = (0, 2.30, -.120), (21, 7, 0), .800; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .200], [.310, .430, .500], C), ball("nape", [0, .020, .030], [.27, .40, .34], C, blend=.08), ball("cheek", [.070, -.060, .170], [.215, .330, .370], C, blend=.05, **m_), spl("snout", [(0, .010, .36, .128), (0, -.012, .54, .082), (0, -.018, .74, .070), (0, -.012, .90, .076), (0, -.004, .975, .092)], C, .06), ball("orbit", [.095, .085, .330], [.150, .185, .205], C, blend=.035, **m_), spl("bridge", [(0, .215, .30, .040), (0, .125, .43, .034), (0, .062, .58, .024)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.12, .085, .345), 76, 6, .068, .062, .058, 0, "#f3cf6a", RI, "#6b3a12", (.60, .60), .010, face=.12)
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


FUN = {k: v for k, v in list(globals().items()) if k in ("seahorse", "jellyfish", "starfish", "shrimp", "eel", "catfish", "tuna", "tadpole", "snail")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
