"""Sheet 2 rows 5-6: body parts and organs as clean anatomical models. Authored in centimetres, scaled by one group."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import euler
import numpy as np

A = lambda v: np.array(v, float)
U = lambda v: A(v)/np.linalg.norm(v)
def cm(shapes, at=(0, 0, 0)):
    """Centimetres to metres; `at` (cm) moves the whole thing."""
    return [grp("cm", shapes, at=[q/100 for q in at], size=.01)]
def done(about, material, shapes, at=(0, 0, 0), more=(), tags=None):
    return about, [layer(n, m, cm(s, at)) for n, m, s in ((material.capitalize(), material, shapes), *more)], {"mount": "surface", **(tags or {})}
def tube(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def chain(n, J, rr, c, b=.3, **k):
    """Tapered capsules joint to joint."""
    return grp(n, [tube(f"{n}{i}", [[*J[i], rr[i]], [*J[i+1], rr[i+1]]], c, b if i else 0) for i in range(len(J)-1)], **k)
def aimed(n, at, size, y, z, c, **k):
    """Ellipsoid with its long (y) axis along y and its thin side (z) toward z."""
    y = U(y); z = A(z) - y*np.dot(A(z), y); z = U(z); M = np.column_stack([np.cross(y, z), y, z])
    return ball(n, P(*at), P(*size), c, rotate=euler(M), **k)
def stub(n, a, b, r, wall, c, inside):
    """The bore of a cut vessel: a dark hole at end b."""
    d = U(A(b)-A(a))
    return rod(n, A(b)-d*1.2, A(b)+d*.6, r-wall, inside, mode="sub")

def recolour(x, c, g):
    y = dict(x); y["color"] = c
    if "children" in y: y["children"] = [recolour(k, c, g) for k in y["children"]]; return y
    if y.get("mode") == "sub": return y
    if "points" in y: y["points"] = [[*p[:3], p[3]+g] for p in y["points"]]
    elif isinstance(y.get("size"), list): y["size"] = [q+2*g for q in y["size"]]
    return y
def inlay(n, form, region, c, g=.07):
    """The form's own surface, a hair proud, kept only inside `region`: a colour patch, never a strip laid on top."""
    return grp(n, [recolour(grp("skin", form), c, g), grp("region", region, mode="intersect")])

# ------------------------------------------------------------------ hands
SKIN, NAIL, CREASE = "#f2c09c", "#fbd6cc", "#e0a283"
def nail(n, J, rr, back, wide=1.45):
    a, b = A(J[-2]), A(J[-1]); d = U(b-a); nn = U(A(back)-d*np.dot(A(back), d)); r = rr[-1]
    w, L = r*wide, min(r*2.1, np.linalg.norm(b-a)*.8)
    at = b - d*(L*.5 - r*.35) + nn*(r*.86)
    return aimed(n, at, [w, L, r*.55], d, nn, NAIL)
def crease(n, p, axis, palm, r, t=.11):
    """Short soft cut across a finger on its palm side."""
    s = U(np.cross(A(axis), A(palm))); c = A(p)+U(palm)*(r+t*.35)
    return rod(n, c-s*r*.75, c+s*r*.75, t, CREASE, mode="sub", blend=.12, round_=1)

def hand(fingers, thumb, T=lambda p: A(p), extra=(), spread=()):
    """One right hand, palm to +z, thumb to +x, cut at y=0; wrist crease at y=3. fingers: (joints, radii, nail back or None, creases) index..little."""
    V = lambda v: T(v)-T([0, 0, 0])
    TT = lambda J: [T(q) for q in J]
    sh = [tube("wrist_r", [[*T([1.25, -2, 0]), 2.15], [*T([1.45, 4, .1]), 2.2]], SKIN),
          tube("wrist_l", [[*T([-1.25, -2, 0]), 2.15], [*T([-1.45, 4, .1]), 2.2]], SKIN, 1.6)]
    for k, (J, rr, back, cr) in enumerate(fingers):
        sh.append(tube(f"meta{k}", [[*T([1.5-k, 3.6, .1]), 1.7], [*T(J[0]), rr[0]+.1]], SKIN, 1.1))
    sh += [tube("heel_little", [[*T([-1.9, 3.6, .5]), 1.55], [*T([-3.0, 8.6, .2]), 1.2]], SKIN, 1.0),
           tube("thenar", [[*T([1.5, 3.8, .7]), 1.75], [*T(thumb[0][1]), thumb[1][1]+.25]], SKIN, .9),
           tube("web", [[*T([1.8, 7.2, 0]), 1.3], [*T(thumb[0][1]), thumb[1][1]]], SKIN, .9)]
    for k, (J, rr, back, cr) in enumerate(fingers):
        kids = [tube(f"f{k}_{i}", [[*T(J[i]), rr[i]], [*T(J[i+1]), rr[i+1]]], SKIN, .25 if i else 0) for i in range(3)]
        sh.append(grp(f"finger{k}", kids, blend=.22))
        if back is not None: sh.append(nail(f"nail{k}", TT(J), rr, V(back)))
    curl = []
    for k, (J, rr, back, cr) in enumerate(fingers):
        x, y, z = J[0]
        sh.append(ball(f"knuckle{k}", P(*T([x, y-.15, z-.8])), [2.0, 2.1, 1.9], SKIN, blend=.35))
        sh.append(tube(f"tendon{k}", [[*T([x*.3, 3.4, -1.65]), .22], [*T([x*.7, 7.2, -1.42]), .33], [*T([x, y-.8, z-1.0]), .36]], SKIN, .8))
        if J[3][1] < y: curl.append([*T([x, y-1.3, 1.1]), 1.25])
    if len(curl) > 1: sh.append(tube("curl_fill", curl, SKIN, .5))
    J, rr, back = thumb
    sh.append(grp("thumb", [tube(f"t{i}", [[*T(J[i]), rr[i]], [*T(J[i+1]), rr[i+1]]], SKIN, .35 if i else 0) for i in range(len(J)-1)], blend=.3))
    sh.append(nail("thumb_nail", TT(J), rr, V(back)))
    for k, (J_, rr_, back_, cr) in enumerate(fingers):
        for i, palm in cr:
            sh.append(crease(f"cr{k}_{i}", T(J_[i]), V(A(J_[i+1])-A(J_[i-1])), V(palm), rr_[i]))
    sh += [tube("life_line", [[*T([.3, 4.2, 2.5]), .04], [*T([1.0, 6.4, 2.5]), .08], [*T([2.6, 8.4, 2.05]), .04]], CREASE, .5, mode="sub"),
           *extra]
    d = U(V([0, 1, 0])); side = U(np.cross(d, [0, 0, 1])); M = np.column_stack([side, d, np.cross(side, d)])
    sh.append(box("cut", P(*(T([0, 0, 0])-d*4)), [11, 8, 11], SKIN, mode="sub", rotate=euler(M)))
    return sh

MCP = [(2.7, 11.4, -.2), (.8, 11.7, -.2), (-1.1, 11.3, -.2), (-2.85, 10.4, -.2)]
def curled(k, up=0):
    x = [2.85, .85, -1.15, -3.0][k]; y = [11.4, 11.8, 11.3, 10.3][k] + up; r = [1.12, 1.15, 1.08, .95][k]
    J = [MCP[k], (x, y+.9, 2.3), (x*.98, y-1.9, 3.05), (x*.93, y-2.9, 1.5)]
    return J, [r+.1, r+.05, r*.95, r*.85], (0, -1, .6), []
def straight(k, tip):
    a = A(MCP[k]); d = A(tip)-a; J = [a, a+d*.45+A([0, 0, .15]), a+d*.73+A([0, 0, .2]), A(tip)]
    r = [1.12, 1.14, 1.06, .95][k]
    return J, [r+.12, r, r*.88, r*.80], (0, 0, -1), [(1, (0, 0, 1)), (2, (0, 0, 1))]

@piece("fist")
def fist():
    # fist with a short wrist, 14 cm
    th = ([(2.2, 4.6, .6), (3.7, 7.8, 1.5), (3.3, 9.9, 4.0), (.3, 10.2, 4.8)], [1.9, 1.4, 1.3, 1.1], (.1, .5, 1))
    return done("Right fist: fingers curled, thumb wrapped across, short wrist with a flat cut", "skin", hand([curled(k) for k in range(4)], th), at=(-.3, 0, -.6))

@piece("thumbs_up")
def thumbs_up():
    # thumbs up, 15 cm wide
    t = math.radians(16); c, s = math.cos(t), math.sin(t)
    def T0(p):
        x, y, z = -p[0], p[1], p[2]; x, y = y, -x  # thumb side up, fingers to +x
        return A([x*c-y*s, x*s+y*c, z])
    low = min(T0(p)[1]-r for p, r in [((-2.9, 9, 3), 1.1), ((-3.0, 10.3, -.2), 1.1), ((-3.2, 0, 0), 2.1), ((-2.4, 4, 0), 2.1), ((-2.9, 12, 2), 1.0)])
    T = lambda p: T0(p)+A([-6.2, -low, -.6])
    th = ([(2.2, 4.4, .4), (4.2, 7.4, .6), (7.0, 8.9, .7), (9.6, 8.8, .7)], [1.9, 1.55, 1.25, 1.0], (.0, -.6, .8))
    lines = [crease("th_ip", T((7.0, 8.9, .7)), T0((2.7, .7, 0)), T0((-.1, 1, .5)), 1.25)]
    return done("Thumbs up: curled fingers, thumb upright, short wrist with a flat cut", "skin", hand([curled(k) for k in range(4)], th, T, lines))

@piece("peace_sign_hand")
def peace():
    # V sign, 21 cm
    f = [straight(0, (5.0, 19.2, -.1)), straight(1, (-1.0, 20.3, -.1)), curled(2, -.6), curled(3, -.4)]
    th = ([(2.2, 4.6, .6), (3.6, 7.2, 1.5), (1.9, 8.8, 3.9), (-.5, 9.9, 4.4)], [1.8, 1.38, 1.15, .95], (.1, .35, 1))
    return done("Hand making a V sign: two fingers up, thumb over the two curled ones", "skin", hand(f, th), at=(-.7, 0, -.6))

@piece("finger")
def finger():
    # one finger, 9 cm, standing on its flat cut; nail to the front
    J = [(0, -1, 0), (0, 3.6, .1), (0, 6.3, .05), (0, 8.45, 0)]; rr = [1.14, 1.07, .98, .9]
    sh = [chain("body", J, rr, SKIN, .4), ball("knuckle", [0, 3.55, .3], [1.95, 1.7, 1.9], SKIN, blend=.4), ball("pad", [0, 7.7, -.28], [1.6, 2.0, 1.4], SKIN, blend=.4),
          nail("nail", [A(J[2]), A(J[3])], rr, (0, 0, 1), 1.65)]
    for i, (y, z, w) in enumerate([(3.4, 1.19, .55), (3.85, 1.18, .5), (6.3, 1.01, .55)]):
        sh.append(tube(f"fold{i}", [[-w, y-.05, z-.22, .08], [0, y+.07, z, .1], [w, y-.05, z-.22, .08]], CREASE, .15, mode="sub"))
    for i, (y, z) in enumerate([(3.4, -1.02), (6.3, -.95)]):
        sh.append(rod(f"under{i}", (-.8, y, z), (.8, y, z), .11, CREASE, mode="sub", blend=.2, round_=1))
    sh.append(bx("cut", -3, 3, -4, 0, -3, 3, SKIN, mode="sub"))
    return done("One finger with nail and joint creases, cut flat at the base", "skin", sh)

# ------------------------------------------------------------------ face
@piece("nose")
def nose():
    # nose 6 cm high, flat at the back
    S_, D = "#f2bf9e", "#8e4f40"
    sh = [tube("patch", [[0, 6.2, -.55, 1.0], [0, 3.8, -.75, 1.3], [0, 2.5, -.6, 1.55]], S_),
          tube("bridge", [[0, 6.4, .15, .72], [0, 4.4, .85, .6], [0, 3.0, 1.45, .66], [0, 2.15, 1.85, .78]], S_, .9),
          tube("wall", [[.3, 4.8, .1, .55], [.6, 3.2, .45, .7], [.95, 1.8, .6, .82]], S_, .8, mirror="x"),
          ball("tip", [0, 1.85, 1.85], [1.85, 1.65, 1.8], S_, blend=.55),
          ball("ala", [1.12, 1.55, 1.05], [1.5, 1.45, 1.8], S_, blend=.65, mirror="x"),
          ball("septum", [0, 1.2, 1.55], [.65, .8, 1.5], S_, blend=.2),
          tube("ala_fold", [[1.0, 2.45, 1.75, .12], [1.8, 2.1, 1.3, .14], [2.0, 1.35, .9, .12]], "#ecb596", .4, mode="sub", mirror="x"),
          ball("nostril", [.7, .95, 1.75], [.85, .6, 1.3], D, mode="sub", blend=.15, rotate=[-22, 22, 16], mirror="x"),
          bx("back", -4, 4, -2, 8, -3, -.25, S_, mode="sub"), bx("top", -4, 4, 6.1, 9, -3, 4, S_, mode="sub")]
    return done("A nose: bridge, round tip, two nostrils, flat back", "skin", sh, at=(0, -.3, -.9))

@piece("mouth")
def mouth():
    # lips on a patch of face, 9 cm wide
    S_, L, L2 = "#f2bf9e", "#d97a74", "#e28a81"
    patch = [ball("patch", [0, 3.0, -.3], [8.8, 6.0, 2.6], S_), ball("muzzle", [0, 3.0, .1], [6.6, 4.4, 2.6], S_, blend=1.2), ball("chin", [0, 1.1, .3], [3.6, 1.6, 1.3], S_, blend=.8),
             tube("philtrum", [[0, 4.3, 1.55, .16], [0, 5.6, 1.15, .12]], "#f2bf9e", .7, mode="sub"),
             tube("part", [[-2.7, 3.05, 1.4, .08], [0, 3.0, 1.85, .13], [2.7, 3.05, 1.4, .08]], "#9a4a48", .2, mode="sub"),
             tube("under_lip", [[-1.5, 1.7, 1.1, .2], [0, 1.55, 1.3, .28], [1.5, 1.7, 1.1, .2]], "#f2bf9e", .8, mode="sub"),
             bx("back", -6, 6, -1, 8, -4, -.3, S_, mode="sub")]
    upper = [tube("up", [[-3.1, 3.05, .85, .1], [-2.0, 3.33, 1.1, .3], [-.9, 3.66, 1.25, .44], [0, 3.5, 1.33, .45], [.9, 3.66, 1.25, .44], [2.0, 3.33, 1.1, .3], [3.1, 3.05, .85, .1]], L)]
    lower = [tube("low", [[-3.0, 2.98, .85, .1], [-1.7, 2.55, 1.15, .5], [0, 2.35, 1.3, .64], [1.7, 2.55, 1.15, .5], [3.0, 2.98, .85, .1]], L2)]
    teeth = [bx("teeth", -1.1, 1.1, 2.86, 3.14, .9, 1.66, "#d9b7a8", round=.5)]
    cutter = [s_ for s_ in patch if s_["name"] in ("part", "back")]
    patch = [s_ for s_ in patch if s_["name"] not in ("part", "back")]
    return done("Smiling lips with a glimpse of teeth on a soft patch of face", "skin", patch+[grp("upper", upper, blend=.22), grp("lower", lower, blend=.22)]+cutter+teeth, at=(0, 0, -.5))

@piece("tongue")
def tongue():
    # tongue 10 cm, held up tip down, top side to the front
    C = "#e5777d"
    sh = [ball("lobe", [1.6, 7.7, 0], [4.0, 4.4, 3.0], C, mirror="x"),
          ball("mid", [0, 5.6, 0], [6.6, 6.6, 3.6], C, blend=1.0),
          ball("low", [0, 3.2, .2], [4.8, 5.0, 2.6], C, blend=1.2),
          ball("tip", [0, 1.4, .6], [3.0, 2.8, 1.5], C, blend=.8),
          ball("notch", [0, 10.55, 0], [1.6, 1.5, 4], C, mode="sub", blend=.7),
          tube("groove", [[0, 9.9, 1.3, .16], [0, 7.6, 1.8, .12], [0, 4.6, 1.95, .1], [0, 2.3, 1.55, .04]], "#c9626a", .45, mode="sub"),
          bx("back", -5, 5, -1, 12, -3, -1.0, C, mode="sub", blend=.4)]
    return done("A tongue: two soft lobes, a middle furrow, round tip", "flesh", sh, at=(0, 0, -.2))

# ------------------------------------------------------------------ organs
def gyri(n, centre, ax, count, seed, c, r, side_only=True, flow=None):
    """Winding ridges lying on an ellipsoid (z >= 0 half, mirrored by the caller)."""
    rnd = random.Random(seed); C_, ax = A(centre), A(ax); out = []; ga = math.pi*(3-math.sqrt(5))
    for i in range(count):
        h = (i+.5)/count  # height over the equator plane z=0
        q = math.sqrt(1-h*h); d = A([q*math.cos(i*ga), q*math.sin(i*ga), max(h, .07)])
        u = U(np.cross(d, [0, 0, 1]) if h < .93 else np.cross(d, [0, 1, 0])); v = np.cross(d, u)
        th = rnd.uniform(0, math.pi) if flow is None else flow+rnd.uniform(-.25, .25)
        e1 = u*math.cos(th)+v*math.sin(th); e2 = np.cross(d, e1); bend = rnd.choice((-1, 1))*rnd.uniform(.5, .75)
        pts = []
        for t, s, rr in ((-1.7, -bend*.6, r*.85), (-.55, bend*.7, r), (.6, -bend*.6, r), (1.7, bend*.6, r*.85)):
            p = C_+ax*d*.98 + e1*t + e2*s
            m = (p-C_)/ax; m = U([m[0], m[1], max(m[2], .04)]); p = C_+ax*m
            pts.append([*p, rr])
        out.append(tube(f"{n}{i}", pts, c, .12))
    return out

@piece("brain")
def brain():
    # brain 17 cm long, seen from its left side as pictured; front to -x
    C, C2, D = "#f0bbaa", "#dc9f92", "#e3a797"
    core = [ball("cerebrum", [-.3, 8.6, 0], [15.8, 10.3, 12.0], D, mirror="z")]
    wr = gyri("g", [-.3, 8.6, .9], [7.7, 4.8, 4.9], 29, 4, C, .78)
    temporal = [ball("temporal", [-1.0, 5.3, 2.8], [9.4, 3.8, 5.0], D, rotate=[0, 0, 8])]
    tg = [tube(f"tg{i}", p, C, .12) for i, p in enumerate([
        [[-5.4, 4.9, 3.6, .55], [-3.4, 5.9, 5.0, .7], [-1.2, 5.3, 5.3, .7], [1.8, 6.3, 5.0, .65]],
        [[-4.8, 3.9, 3.6, .55], [-2.4, 4.2, 5.0, .7], [.4, 4.0, 4.9, .7], [3.2, 5.0, 4.2, .6]],
        [[-3.6, 3.6, 2.2, .55], [-.8, 3.2, 3.4, .7], [1.8, 3.9, 3.0, .6]]])]
    half = core+temporal+wr+tg+[tube("sylvian", [[-5.0, 6.0, 5.0, .25], [-2.2, 6.9, 5.9, .42], [.6, 7.2, 6.0, .4], [2.6, 8.4, 5.4, .2]], D, .1, mode="sub"),
                                bx("fissure", -10, 10, 9, 16, -.2, .0, D, mode="sub", blend=.2)]
    cer = [ball("cerebellum", [4.6, 4.4, 0], [6.0, 4.2, 8.6], C2)] + [box(f"fold{i}", P(4.6, y, 0), [9, .12, 11], "#c98b7e", rotate=[0, 0, a], mode="seam", blend=.14) for i, (y, a) in enumerate(((3.0, -14), (3.6, -9), (4.2, -5), (4.8, 0), (5.4, 6)))]
    stem = [tube("stem", [[1.0, 6.0, 0, 1.6], [2.4, 4.0, 0, 1.25], [3.1, 1.9, 0, .72], [3.3, -.4, 0, .66]], "#ecc0a6", .0),
            bx("cut", -2, 8, -3, 0, -3, 3, "#ecc0a6", mode="sub")]
    return done("Human brain from the side: winding folds, striped cerebellum, brain stem", "flesh",
                [grp("hemispheres", half, mirror="z"), grp("cerebellum", cer), grp("stem", stem)])

@piece("human_heart")
def heart():
    # anatomical heart, 14 cm
    M, AT, RED, BLUE, FAT, DK = "#c44f45", "#d67f7b", "#db4539", "#5f85cc", "#eea452", "#5e1f22"
    body = [tube("ventricles", [[-.6, 6.0, .2, 3.5], [.5, 4.6, .4, 3.3], [1.9, 2.6, .5, 2.2], [3.1, 1.2, .5, .9]], M),
            ball("right_v", [-1.3, 5.3, .5], [6.0, 6.2, 5.6], M, blend=1.0), ball("left_v", [1.6, 5.2, -.2], [5.6, 6.0, 5.4], M, blend=.8),
            tube("sulcus", [[.7, 8.2, 3.0, .2], [1.0, 5.8, 3.55, .24], [2.0, 3.6, 3.0, .2], [3.0, 1.6, 1.6, .12]], FAT, .3, mode="sub")]
    atria = [ball("atrium_r", [-2.6, 7.6, .9], [3.6, 4.4, 3.8], AT, rotate=[0, 0, -18]), ball("atrium_l", [2.7, 8.0, -.2], [3.4, 3.0, 3.6], AT, blend=.3),
             ball("back", [0, 8.0, -1.3], [6.0, 3.6, 3.4], AT, blend=.6)]
    fat = [tube("fat_up", [[-2.6, 6.0, 2.4, .45], [-1.4, 7.1, 2.8, .75], [.4, 7.6, 2.9, .85], [2.7, 6.8, 2.6, .45]], FAT),
           tube("fat_mid", [[.6, 7.4, 2.9, .55], [.9, 5.6, 3.05, .42], [2.0, 3.6, 2.65, .3], [2.9, 2.0, 1.6, .2]], FAT, .25)]
    fat += [tube("fat_low", [[-3.2, 5.0, 2.4, .3], [-2.0, 3.6, 2.6, .55], [.0, 2.5, 2.5, .3]], FAT, .3), tube("fat_side", [[2.3, 6.4, 2.8, .3], [3.3, 4.8, 2.1, .5], [3.4, 2.9, 1.3, .25]], FAT, .3)]
    cor, red = [], []
    def vessel(n, pts, c=BLUE): (red if c == RED else cor).append(tube(n, [[*p[:3], p[3]+.08] for p in pts], c, 0))
    vessel("lad", [[.4, 8.0, 3.3, .24], [1.0, 5.9, 3.7, .22], [1.8, 4.0, 3.35, .18], [2.8, 2.1, 2.1, .13]])
    vessel("diag", [[1.0, 6.0, 3.65, .17], [2.3, 5.6, 3.1, .14], [3.6, 4.6, 2.0, .11]])
    vessel("diag2", [[1.6, 4.4, 3.45, .15], [.7, 3.4, 3.1, .12], [.6, 2.5, 2.4, .1]], RED)
    vessel("rca", [[-2.6, 6.4, 3.35, .24], [-2.4, 4.8, 3.5, .2], [-1.1, 3.4, 3.0, .15], [0, 2.6, 2.45, .11]])
    vessel("rca2", [[-2.45, 5.0, 3.2, .15], [-.9, 4.8, 3.6, .13], [-.4, 4.0, 3.45, .1]], RED)
    ao = [tube("aorta", [[-.3, 7.4, .6, 1.35], [-1.0, 10.6, .5, 1.3], [.6, 12.0, -.2, 1.25], [2.2, 10.6, -1.0, 1.1]], RED),
          tube("aorta_down", [[2.2, 10.6, -1.0, 1.1], [2.2, 7.6, -1.8, 1.0]], RED, .2)]
    for i, (x, tx) in enumerate(((-.6, -1.3), (.45, .3), (1.45, 1.9))):
        ao += [rod(f"branch{i}", (x, 11.6, -.2), (tx, 14.0, -.2), .52, RED, round_=.15), rod(f"bore{i}", (tx-(tx-x)*.3, 13.3, -.2), (tx+(tx-x)*.3, 14.7, -.2), .28, DK, mode="sub")]
    cava = [tube("cava_up", [[-2.6, 13.2, -.2, .75], [-3.0, 10.5, .2, .8], [-2.6, 8.0, .3, 1.0]], BLUE), tube("cava_down", [[-2.3, 6.0, -1.2, 1.1], [-2.6, 3.0, -1.0, .9], [-2.7, .2, -1.0, .85]], BLUE),
            rod("cava_side", (-2.7, 10.2, 0), (-4.7, 10.0, 0), .55, BLUE, round_=.15),
            rod("bore_up", (-2.7, 12.5, -.2), (-2.68, 14.5, -.2), .55, DK, mode="sub"), rod("bore_side", (-4.1, 10.03, 0), (-5.4, 9.96, 0), .3, DK, mode="sub"),
            bx("cut_down", -5, 0, -2, .2, -3, 1, BLUE, mode="sub")]
    pul = [tube("pulmonary", [[.5, 7.0, 2.3, 1.3], [.6, 9.0, 1.9, 1.2], [1.9, 10.2, 1.2, .95], [4.6, 10.5, .4, .85]], BLUE),
           tube("pul_left", [[1.0, 9.6, 1.4, .8], [-.8, 9.8, -1.4, .7], [-4.0, 9.0, -1.6, .65]], BLUE, .2),
           bx("pul_face", 4.9, 8, 9, 12, -2, 3, BLUE, mode="sub"), rod("bore_pul", (3.6, 10.45, .55), (5.8, 10.6, .0), .5, DK, mode="sub")]
    veins = [rod("vein_r1", (2.8, 8.6, -.5), (5.0, 8.9, -.4), .42, RED, round_=.2), rod("vein_r2", (2.8, 7.4, -.5), (4.9, 7.2, -.4), .42, RED, round_=.2),
             rod("vein_l1", (-2.6, 7.9, -1.0), (-4.9, 8.4, -.6), .42, RED, round_=.2), rod("vein_l2", (-2.6, 6.8, -1.0), (-4.8, 6.6, -.5), .42, RED, round_=.2)]
    return done("Anatomical heart: ventricles with fat and coronary vessels, two atria, red aorta with three branches, blue veins", "flesh",
                [grp("body", body), inlay("fat", body[:3], [dict(t, blend=0, points=[[*p[:3], p[3]+.15] for p in t["points"]]) for t in fat], FAT, .05),
                 inlay("veins_blue", body[:3], cor, BLUE, .17), inlay("veins_red", body[:3], red, RED, .17), grp("atria", atria, blend=.2), grp("aorta", ao), grp("cava", cava), grp("pul", pul), *veins], at=(0, -.2, 0))

@piece("lungs")
def lungs():
    # pair of lungs with windpipe, 30 cm
    C, D, W, WD = "#eb9a93", "#c9706c", "#dfc3ae", "#c4a18c"
    def lung(n, s, notch):
        kids = [tube("body", [[s*4.2, 19.0, -.6, 1.7], [s*6.3, 14.5, -2.0, 3.8], [s*7.2, 9.0, -2.4, 5.2], [s*7.8, 4.0, -2.4, 5.3]], C),
                tube("front", [[s*4.4, 17.5, .6, 1.5], [s*6.0, 13.0, 2.2, 3.0], [s*6.8, 8.0, 2.8, 4.2], [s*7.4, 4.0, 2.6, 4.4]], C, 2.2),
                tube("inner", [[s*3.9, 16.0, 0, 2.2], [s*4.9, 10.0, 0, 3.2], [s*4.6, 3.6, 0, 3.0]], C, 1.6),
                ball("flat", [0, 10, 0], [34, 32, 17.0], C, mode="intersect", blend=1.0),
                ball("dome", [s*6.5, -2.6, 0], [13, 11, 18], D, mode="sub", blend=.6)]
        if notch: kids.append(ball("cardiac", [s*-.6, 6.0, 1.0], [8.8, 8.4, 24], D, mode="sub", blend=1.0))
        kids.append(box("fiss1", [s*7, 7.4, 0], [20, .25, 20], D, rotate=[32, 0, -s*18], mode="seam", blend=.35))
        if not notch: kids.append(box("fiss2", [s*7, 11.6, 0], [20, .25, 20], D, rotate=[0, 0, s*4], mode="seam", blend=.3))
        return grp(n, kids)
    pipe = [rod("trachea", (0, 14.6, 0), (0, 26.2, 0), 1.15, W), grp("rings", [torus("ring", [0, 0, 0], 1.17, .27, WD)], at=[0, 20.3, 0], repeat=lin(1, 11, 1, 0, 1.0, 0)),
            tube("bronchus", [[0, 15.2, 0, 1.0], [2.0, 13.4, 0, .8], [4.8, 11.8, 0, .7]], W, .3, mirror="x"),
            ball("larynx", [0, 26.6, 0], [3.3, 2.4, 2.8], W, blend=.5), ball("v_notch", [0, 28.3, .9], [1.3, 1.8, 2.6], WD, mode="sub", blend=.2),
            rod("bore", (0, 26.2, 0), (0, 29, 0), .75, "#8a5a50", mode="sub")]
    return done("Lungs: two lobed lungs with their fissures, the left one notched, ringed windpipe and bronchi", "flesh", [lung("right", -1, False), lung("left", 1, True)],
                at=(0, -.1, 0), more=[("Bone", "bone", pipe)])

@piece("stomach_organ")
def stomach():
    # stomach, 26 cm
    C, D = "#f0a89b", "#8c4a44"
    sh = [tube("gullet", [[-.5, 26.0, -1.6, 1.6], [.2, 22.5, -1.3, 1.55], [2.4, 19.5, -.4, 1.8]], C),
          tube("sack", [[4.6, 17.0, 0, 4.4], [5.2, 12.5, 0, 5.4], [1.6, 8.0, 0, 4.8], [-3.4, 7.4, 0, 2.9]], C, 1.6),
          ball("fundus", [6.0, 17.3, 0], [9.6, 9.8, 9.0], C, blend=2.0),
          tube("pylorus", [[-3.0, 7.4, 0, 2.9], [-5.6, 8.6, 0, 1.85], [-8.0, 8.9, 0, 2.3]], C, .8),
          tube("duodenum", [[-7.6, 8.9, 0, 2.3], [-10.6, 6.8, -.6, 2.2], [-10.9, 3.4, -1.6, 1.85], [-10.6, .2, -2.0, 1.8]], C, .5),
          rod("mouth_bore", (-.35, 24.6, -1.5), (-.6, 27.0, -1.65), 1.0, D, mode="sub"),
          rod("end_bore", (-10.6, 1.4, -1.85), (-10.55, -.8, -2.1), 1.1, D, mode="sub"),
          torus("lip", [-.45, 25.9, -1.6], 1.32, .36, C),
          bx("cut", -14, -6, -2, 0, -4, 4, C, mode="sub"),
          bx("top_cut", -5, 4, 26.3, 32, -4, 4, C, mode="sub")]
    return done("Stomach: cut gullet, big fundus, curved body, pylorus and the first bend of the gut", "flesh", sh, at=(0, 0, 0))

@piece("kidney")
def kidney():
    # kidney with its vessels, 13 cm
    C, RED, BLUE, TAN, DK = "#ab494a", "#db4539", "#5f85cc", "#d7a878", "#5a2024"
    bean = [tube("bean", [[.2, 11.2, 0, 2.3], [2.7, 10.2, 0, 2.9], [3.8, 7.6, 0, 2.7], [2.8, 4.8, 0, 2.9]], C),
            ball("top", [1.2, 10.5, 0], [5.6, 5.4, 4.6], C, blend=1.2), ball("bottom", [2.0, 4.8, 0], [5.8, 5.6, 4.6], C, blend=1.4),
            ball("hilum", [-.8, 7.6, 1.0], [3.4, 3.4, 4.8], DK, mode="sub", blend=1.0),
            ball("flat", [2, 8, 0], [12, 16, 4.8], C, mode="intersect", blend=.7)]
    vs = [tube("artery", [[-4.6, 8.7, .3, .55], [-2.0, 8.4, .4, .55], [.6, 8.8, .3, .5], [2.0, 9.6, 0, .4]], RED),
          tube("artery2", [[-1.4, 8.45, .4, .42], [0, 7.9, .8, .36], [1.8, 7.9, .3, .3]], RED),
          tube("vein", [[-4.6, 7.2, .2, .72], [-2.2, 7.3, .3, .7], [0, 7.2, .2, .65], [2.0, 6.9, 0, .5]], BLUE),
          tube("pelvis", [[1.8, 7.4, -.2, 1.2], [-.3, 6.6, -.2, .85], [-1.7, 5.4, 0, .6]], TAN),
          tube("ureter", [[-1.7, 5.4, 0, .6], [-2.5, 3.8, 0, .55], [-2.6, 0, 0, .55]], TAN, .2)]
    ends = [bx("a_face", -9, -4.5, 7.95, 10, -2, 2, RED, mode="sub"), bx("v_face", -9, -4.7, 6.2, 7.95, -2, 2, BLUE, mode="sub"), rod("a_end", (-4.3, 8.66, .3), (-5.6, 8.85, .3), .28, DK, mode="sub"), rod("v_end", (-4.3, 7.22, .2), (-5.8, 7.15, .2), .4, DK, mode="sub"), bx("cut", -6, 0, -2, 0, -2, 2, TAN, mode="sub")]
    return done("Kidney: dark bean shape, red artery, blue vein and the tan ureter leaving its hollow", "flesh", [grp("bean", bean), grp("vessels", vs+ends)], at=(-.6, 0, 0))

@piece("liver")
def liver():
    # liver, 26 cm wide: thick right lobe to -x, left lobe thinning to a point at +x
    C, TAN, G = "#b8574b", "#d9b183", "#7d9448"
    lobes = [ball("right", [-6.5, 9.2, -.8], [12.5, 13.0, 14.5], C), ball("right_low", [-8.8, 5.0, 0], [7.0, 9.0, 11.0], C, blend=2.5),
             tube("tail_low", [[-10.6, 2.6, .8, 1.0], [-6.0, 5.4, 0, 2.2], [0, 7.6, 0, 2.6]], C, 2.0),
             tube("left", [[-2.0, 11.4, 0, 3.8], [3.5, 11.0, 0, 3.4], [8.0, 11.3, 0, 1.9], [12.8, 12.4, 0, .5]], C, 2.0),
             tube("left_low", [[0, 8.6, 0, 2.4], [5.0, 9.2, 0, 1.8], [12.2, 12.2, 0, .45]], C, 1.4),
             ball("flat", [0, 9, -.8], [34, 22, 14.0], C, mode="intersect", blend=1.2),
             tube("fissure", [[1.4, 16.0, -.5, .3], [1.0, 13.8, 3.4, .35], [.6, 10.0, 5.0, .35], [1.0, 5.0, 2.6, .3]], "#6b2b28", .3, mode="sub")]
    lig = [box("upper", [.95, 13.2, 4.5], [.75, 6.8, 11], TAN, rotate=[0, 0, -9]), box("lower", [1.0, 6.8, 4.5], [.75, 6.8, 11], TAN, rotate=[0, 0, 9])]
    gall = [tube("gall", [[-2.0, 7.2, 1.4, 1.0], [-3.3, 5.0, 2.4, 1.5], [-4.4, 3.6, 2.6, 1.55]], G)]
    low = 3.2-1.9
    return done("Liver: large right lobe, pointed left lobe, pale ligament between them and the green gall bladder below", "flesh", [grp("lobes", lobes), inlay("ligament", lobes[:6], lig, TAN, .12), *gall], at=(-1.2, -low, -.3))

@piece("teeth")
def teeth():
    # dentist's jaw model, 9.6 cm wide, held open a little
    BASE, GUM, W = "#f2e7c8", "#e8918c", "#fff5d8"
    def arch(t, rx, rz, z0): return (rx*math.sin(t), z0+rz*math.cos(t))
    def jaw(n, up):
        s = 1 if up else -1; ye = 4.0+s*1.6  # gum line
        base = [ball("core", [0, 0, 0], [1, 1, 1], BASE)]
        yb0, yb1 = sorted((ye+s*1.3, ye+s*2.75))
        arc = [arch(math.radians(a), 3.9, 4.6, -2.0) for a in (-92, -55, -20, 20, 55, 92)]
        plate = grp("plate", [tube("rim", [[x, (yb0+yb1)/2, z, 1.15] for x, z in arc], BASE),
                              ball("fill", [0, (yb0+yb1)/2, -1.0], [8.4, 3.4, 5.6], BASE, blend=1.0),
                              bx("flat", -7, 7, yb0, yb1, -3.0, 6, BASE, mode="intersect", round=.3)])
        g = [tube("gum", [[*((x), ye+s*.7, z), .66] for x, z in (arch(t, 3.75, 4.5, -2.0) for t in (math.radians(a) for a in a3))], GUM, .5) for a3 in ((0, -28, -54, -80), (0, 28, 54, 80))]
        g.append(tube("gum2", [[x, ye+s*1.25, z, .6] for x, z in (arch(math.radians(a), 3.6, 4.4, -2.0) for a in (-80, -40, 0, 40, 80))], GUM, .5))
        g += [bx("palate", -3.2, 3.2, min(ye+s*.5, ye+s*1.1), max(ye+s*.5, ye+s*1.1), -2.2, .6, GUM, round=.4, blend=.4)]
        tt = []; widths = (.95, .78, .82, .78, .78, .98, .95)
        L = [1.5, 1.35, 1.45, 1.22, 1.1, 1.0, .95]
        a = 0
        for i, w in enumerate(widths):
            # walk the arch by arc length
            ang = a
            for _ in range(2):
                x, z = arch(ang, 3.8, 4.55, -2.0); ds = math.hypot(3.8*math.cos(ang), 4.55*math.sin(ang)); ang = a+(w/2)/ds
            x, z = arch(ang, 3.8, 4.55, -2.0); nx, nz = math.sin(ang)/3.8, math.cos(ang)/4.55; yaw = math.degrees(math.atan2(nx, nz))
            a = 2*ang-a
            tt.append(box(f"tooth{i}", P(x, ye-s*(L[i]/2-.22), z), P(w*.93, L[i], .62 if i < 3 else .85), W, round=.85, rotate=[0, round(yaw, 2), 0], mirror="x"))
        g += [ball(f"scallop{i}", t["at"][:1]+[round(ye+s*.12, 3), t["at"][2]], [t["size"][0]*1.12, .75, t["size"][2]+.14], GUM, rotate=t["rotate"], blend=.25, mirror="x") for i, t in enumerate(tt)]
        return plate, grp(n+"_gum", g), grp(n+"_teeth", tt)
    posts = [rod("post", (2.9, -.1, -1.8), (2.9, 8.1, -1.8), .3, "#b9b39c", mirror="x"), rod("pin", (0, .1, -.6), (0, 7.9, -.6), .14, "#8d8d88")]
    up, low = jaw("upper", True), jaw("lower", False)
    return done("Dentist's model of the teeth: two jaws with pink gums and fourteen teeth each, on posts, slightly open", "plaster", [up[0], low[0]], at=(0, .45, -.3), more=[("Plastic", "plastic", [up[1], low[1]]), ("Porcelain", "porcelain", [up[2], low[2]]), ("Steel", "steel", posts)])

# ------------------------------------------------------------------ bones
B, B2, CART = "#e4d5b4", "#d6c39d", "#eadcba"

@piece("rib_cage")
def rib_cage():
    # rib cage with collar bones and shoulder blades, 36 cm wide, 42 cm high
    spine = []
    for i in range(15):
        y = 3.2+i*2.6; z = -8.0+2.6*math.sin(math.pi*min(1, max(0, (y-4)/36))) * -1
        z = -6.0-2.6*math.sin(math.pi*min(1, max(0, (y-3)/38)))
        w = 2.3-i*.06
        spine += [cyl(f"v{i}", P(0, y, z), w, 1.85, B, round=.45), cyl(f"d{i}", P(0, y+1.3, z), w*.8, 1.0, B2),
                  rod(f"tp{i}", (-w-1.2, y, z-.9), (w+1.2, y, z-.9), .5, B, round_=1)]
    ribs = []
    yb = [36.4, 34.0, 31.4, 28.8, 26.2, 23.6, 21.0, 18.4, 15.8, 13.2]
    half = [6.4, 9.3, 11.4, 12.7, 13.6, 14.1, 14.3, 14.0, 13.4, 12.6]
    front = [32.2, 29.2, 26.4, 23.8, 21.4, 19.2, 17.2, 14.2, 11.4, 8.8]
    depth = [2.2, 3.2, 4.3, 5.2, 6.0, 6.5, 6.8]
    sz = lambda y: 2.0+5.2*min(1, max(0, (33.5-y)/15))  # front of the chest at height y
    for i in range(10):
        y, W_, yf = yb[i], half[i], front[i]; z = -6.0-2.6*math.sin(math.pi*min(1, max(0, (y-3)/38)))
        end = (W_*(.42 if i < 7 else .55+.1*(i-7)), yf, depth[i] if i < 7 else 5.4-(i-7)*.8)
        ribs.append(tube(f"rib{i}", [[1.6, y, z, .6], [W_*.72, y-.6, z-.6, .6], [W_, y-(y-yf)*.45, -1.2, .62], [W_*.82, yf+(y-yf)*.12, end[2]-2.0, .58], [end[0], end[1], end[2], .52]], B, .15))
        tgt = (.9, 0, 0)
        ty = 32.6-i*2.3 if i < 7 else [19.6, 19.0, 18.5][i-7]
        tgt = (.9, ty, sz(ty))
        mid = ((end[0]+tgt[0])/2, (end[1]+tgt[1])/2-.6, (end[2]+tgt[2])/2+.5)
        if i < 9: ribs.append(tube(f"cart{i}", [[*end, .5], [*mid, .48], [*tgt, .48]], CART, .2))
    sternum = [tube("manubrium", [[0, 33.6, sz(33.6), 2.5], [0, 30.4, sz(30.4), 1.35]], CART),
               tube("body", [[0, 30.2, sz(30.2), 1.25], [0, 24.0, sz(24.0), 1.5], [0, 19.4, sz(19.4), 1.6]], CART, .35),
               tube("xiphoid", [[0, 19.4, sz(19.4), .8], [0, 16.6, sz(16.6)-.4, .5]], CART, .3),
               box("slab", [0, 26, 4.75], [9, 26, 1.5], CART, mode="intersect", round=.5, rotate=[-19, 0, 0])]
    shoulder = [tube("clavicle", [[1.4, 33.8, 2.4, .9], [6.0, 35.6, 3.4, .65], [11.0, 36.4, .0, .65], [15.4, 37.8, -2.4, .95]], B, mirror="x"),
                grp("scapula", [tube("spine_edge", [[15.0, 37.0, -3.4, 1.1], [10.0, 36.0, -9.4, .9], [5.8, 34.4, -10.6, .7]], B2),
                                tube("outer", [[15.0, 36.4, -3.4, 1.3], [12.6, 30.0, -7.6, .8], [8.0, 23.6, -10.2, .65]], B2, .5),
                                tube("inner", [[5.8, 34.4, -10.6, .65], [6.4, 28.0, -10.8, .65], [8.0, 23.6, -10.2, .6]], B2, .5),
                                tube("web", [[11.4, 34.6, -8.0, 1.5], [8.6, 29.0, -9.8, 1.7], [8.0, 25.0, -10.0, .8]], B2, 1.6),
                                aimed("blade", (10.0, 31.0, -9.6), [7.5, 13.0, 1.3], (.35, 1, .05), (.25, 0, 1), B2, blend=.8),
                                ball("glenoid", [15.2, 35.6, -2.6], [2.6, 3.4, 2.4], B2, blend=.6)], mirror="x")]
    return done("Rib cage: spine, ten pairs of ribs, cartilage to the breastbone, collar bones and shoulder blades", "bone",
                [grp("spine", spine), *[dict(r, mirror="x") for r in ribs], grp("sternum", sternum), *shoulder], at=(0, -2.2, 1.2))

@piece("spine")
def spine():
    # spine with sacrum, 68 cm
    DISC = "#c9a988"; sh = []; y = 8.6
    for i in range(24):  # from the loins up
        k = i/23; lumb = i < 5; neck = i >= 17
        r = 2.55-1.5*k; h = 2.3-1.15*k
        z = 1.6*math.cos(math.pi*2*min(1, i/8))*(i < 9) + (1.6 if 9 <= i < 9 else 0)
        z = [1.0, 1.7, 2.0, 1.7, 1.0, .2, -.6, -1.3, -1.8, -2.1, -2.2, -2.2, -2.0, -1.7, -1.3, -.8, -.2, .4, .9, 1.2, 1.2, 1.0, .7, .4][i]
        yc = y+h/2
        tw = r+(1.7 if lumb else 1.3 if not neck else .9)
        sh += [cyl(f"body{i}", P(0, yc, z), r, h*.92, B, round=.4),
               rod(f"wing{i}", (-tw, yc, z-r*.7), (tw, yc, z-r*.7), h*.24, B, round_=1),
               rod(f"back{i}", (0, yc, z-r*.6), (0, yc-h*(.2 if lumb else .8), z-r-(1.9 if not neck else 1.1)), h*.3, B, round_=1)]
        y += h
        sh.append(cyl(f"disc{i}", P(0, y+.22, z), r*.82, .7, DISC, round=.2)); y += .45
    sh += [ball("atlas", [0, y+.3, .4], [4.4, 1.2, 2.6], B),
           grp("sacrum", [tube("s", [[0, 8.4, .8, 2.4], [0, 5.4, -.4, 1.9], [0, 2.6, -.8, .9], [0, .6, -.2, .5]], B2),
                          tube("ala", [[0, 7.6, .4, 1.9], [3.2, 7.8, 0, 1.6], [4.0, 6.6, -.4, 1.0]], B2, 1.0, mirror="x"),
                          tube("flank", [[3.4, 7.0, -.2, 1.0], [1.4, 3.8, -.5, .8]], B2, 1.2, mirror="x"),
                          ball("hole", [1.2, 6.4, 1.4], [.9, .9, 5], "#9a8765", mode="sub", mirror="x"), ball("hole2", [1.0, 4.6, .6], [.75, .75, 5], "#9a8765", mode="sub", mirror="x")])]
    return done("Human spine: twenty-four vertebrae with discs and processes, the S curve, sacrum at the bottom", "bone", sh, at=(0, -.1, 0))

run(__file__)
