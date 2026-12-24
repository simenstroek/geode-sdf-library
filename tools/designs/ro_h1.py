"""RO_H1 heroes, Roman: two lion heads, relief stele, sarcophagus, altar, couch, lion table, chariot, scutum, two helmets.
Usage: python tools/designs/ro_h1.py [type ...]   (writes candidates/cNN.json)

Shared by later batches (import them): `lion` (a head on z = 0, two characters), `mane`, `relief_figure` (a clothed person half out of the ground),
`garland`, `volute` (a bolster or scroll end)."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lathe, lin, rad, L, horn, almond
from he01 import R, spl, rot, euler, curve, frame, curl
from beasts import Hide, Head, look, front, side, lay, groove, shade, muscle, unit, A

MARBLE, MARBLE_D, TERRA, TERRA_D = "#dcd8cf", "#a9a498", "#b5603c", "#7c3f27"
BRONZE, BRASS, IRON, WOOD, WOOD_D = "#8a6d3a", "#b08d3f", "#565a5f", "#7a4a2c", "#4a2f20"
D = math.radians
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def pol(cy, r, a, sy=1.06): return r*math.sin(D(a)), cy+r*math.cos(D(a))*sy


# ---------------------------------------------------------------- lions
def fine(n, pts, c, blend=0, f=.4, **k):
    """A spline that may be thinner than .01 m (down to .01*f): drawn larger in a scaled group."""
    top = {x: k.pop(x) for x in ("mode", "mirror") if x in k}
    return grp(n, [spl(n, A(pts)/f, c, 0, **k)], size=f, blend=blend, **top)
def strand(n, F, v, pts, r, off, c, cd, w=.0085, cut=1, **k):
    """A thick carved lock that follows the surface F with one groove down its back that fades at both ends. r, off: one per point."""
    P, N = F.hits([v(*p) for p in pts]); m = len(pts)
    out = [spl(n, [(*(p+q*o), ri) for p, q, o, ri in zip(P, N, off, r)], c, .004, **k)]
    if cut:
        B = curve([(*(p+q*(o+ri)), *q) for p, q, o, ri in zip(P, N, off, r)], 9); B = B[[int(round(x*(len(B)-1))) for x in (.10, .32, .56, .78, .93)]]
        out.append(fine(n+"_cut", [(*(b[:3]+b[3:]*w*e), w*q) for b, e, q in zip(B, (.45, -.05, -.05, .05, .3), (.5, 1, 1, .8, .5))], cd, .002, mode="sub", **k))
    return out
def mane(F, tiers, c, cd, cy, sag=1.0):
    """Tiers of S-shaped locks round a face, right half mirrored. Tier: (count, first angle, last angle, root radius, length, thickness, bend, tip lift, seed)."""
    out = []
    for j, (m, a0, a1, r0, l, t, bend, tip, seed) in enumerate(tiers):
        g = np.random.default_rng(seed)
        for i in range(m):
            a = a0+(a1-a0)*i/(m-1); b = bend*g.uniform(.75, 1.2)*math.sin(D(min(170, max(14, a))))**.5*sag; q = l*g.uniform(.86, 1.14)
            pts = [pol(cy, r0, a), pol(cy, r0+q*.30, a+b*.15), pol(cy, r0+q*.60, a+b*.65), pol(cy, r0+q*.84, a+b*1.0), pol(cy, r0+q, a+b*.75)]
            out += strand(f"lock{j}_{i}", F, front, pts, [t*x for x in (.70, 1.05, 1.0, .74, .38)], [-.5*t, .05*t, .15*t, .12*t+tip*.5, tip*.6], c, cd, mirror="x")
    return out
def tooth(n, at, l, r, c, down=True, tilt=0, **k):
    p = [[0, -l*.5], [r*.55, -l*.25], [r*.95, l*.15], [r, l*.5]]
    return lathe(n, at, p if down else [[a, -b] for a, b in p][::-1], c, rotate=[tilt, 0, 0], **k)
def lion(c, cd, kind, cy=.42):
    """Lion head in relief growing out of the plane z = 0, face centre at height cy, about .6 across the mane. kind: "roar" (furrowed, bared fangs) or "calm" (wide-eyed, a channel mouth).
    Returns (mane base, head shapes, hide)."""
    y = lambda v: v+cy-.42; roar = kind == "roar"; h = Head(c)
    h.mass(ball("skull", [0, y(.505), .05], [.37, .36, .40], c), ball("cheek", [.105, y(.395), .09], [.22, .30, .28], c, blend=.05, mirror="x"),
           ball("bridge", [0, y(.475), .245], [.150, .26, .20], c, blend=.05, rotate=[-28, 0, 0]),
           box("muzzle", [0, y(.372), .24], [.215, .135, .27], c, round=.9, blend=.045),
           ball("pad", [.056, y(.352), .325], [.135, .125, .145], c, blend=.028, mirror="x"),
           spl("jaw", [(.150, y(.31), .04, .055), (.120, y(.215), .13, .050), (.075, y(.170), .23, .045), (0, y(.160), .275, .045)] if roar else
               [(.150, y(.30), .04, .055), (.128, y(.215), .12, .048), (.085, y(.175), .20, .042), (0, y(.165), .235, .042)], c, .04, mirror="x"),
           ball("jaw_floor", [0, y(.180), .12], [.23, .09, .28], c, blend=.03))
    F0 = h.F
    if roar:                              # brows drawn down to the nose, cheek muscles bunched up
        h.mass(lay("brow", F0, front, [(.026, y(.532)), (.062, y(.566)), (.112, y(.590)), (.158, y(.566))], [.024, .034, .033, .020], [.002, .008, .006, 0], c, .018, mirror="x"),
               lay("cheekbone", F0, front, [(.075, y(.425)), (.115, y(.445)), (.158, y(.455))], [.020, .030, .022], [0, .002, 0], c, .03, mirror="x"),
               ball("frown", [0, y(.60), .235], [.030, .10, .05], shade(c, .92), mode="sub", blend=.02))
    else:                                 # high arched brows, smooth forehead
        h.mass(lay("brow", F0, front, [(.034, y(.500)), (.050, y(.570)), (.100, y(.612)), (.152, y(.590)), (.176, y(.535))], [.016, .021, .022, .020, .013], [.002, .006, .006, .005, 0], c, .012, mirror="x"),
               lay("cheekbone", F0, front, [(.060, y(.440)), (.105, y(.432)), (.150, y(.450))], [.016, .022, .016], [0, .001, 0], c, .025, mirror="x"))
    h.mass(ball("nose", [0, y(.425), .372], [.118, .052, .07], c, blend=.016), ball("nose_tip", [0, y(.405), .380], [.050, .055, .055], c, blend=.012), ball("wing", [.040, y(.418), .366], [.044, .046, .056], c, blend=.010, mirror="x"))
    ea = dict(at=(.092, y(.506), .2), az=24, a=.050, b=.0275, tilt=17) if roar else dict(at=(.092, y(.515), .2), az=22, a=.050, b=.036, tilt=4)
    h.eye(**ea, iris=shade(c, 1.03), bulge=.50, rim=c, sink=.10)
    e = h.eyes[-1]; dd = ea["a"]*1.05; e["children"][1:] = [ball("pupil", [-.003, .004 if roar else 0, dd*1.02], [.020, .020, .018], cd, mode="sub"),
        grp("iris", [cyl("o", [-.003, .004 if roar else 0, dd], ea["b"]*.80, .05, c, axis="z")], mode="seam", blend=.0035)]
    h.nostril((.030, y(.410), .39), 18, (.026, .018), tilt=28, c=cd)
    cut = h.coat.append
    cut(groove("philtrum", h.F, front, [(0, y(.392)), (0, y(.365)), (0, y(.318))], .0105, cd, .010))
    if roar:
        for i, (yy, s) in enumerate(((.462, 0), (.488, .004), (.514, .008))): cut(groove(f"snarl{i}", h.F, front, [(.020, y(yy+.012)), (.045+s, y(yy)), (.072+s, y(yy-.026))], [.0105]*3, cd, .008, mirror="x"))
    whisk = look((.09, y(.35), .3), 42)
    for i, q in enumerate((.026, .004, -.018)): cut(groove(f"whisker{i}", h.F, whisk, [(-.045, q*.7), (0, q+.004), (.058, q*1.25+.006)], [.0100]*3, cd, .0075, mirror="x"))
    # mouth: a wedge through the muzzle that ends in the cheeks
    if roar:
        m = [cyl("corner", [0, y(.268), .125], .046, .262, cd, axis="x"), box("upper", [0, y(.284), .33], [.262, .062, .42], cd, rotate=[-5, 0, 0]), box("lower", [0, y(.244), .33], [.262, .062, .42], cd, rotate=[7, 0, 0])]
    else:
        m = [cyl("throat", [0, y(.288), .25], .092, .40, cd, axis="z"), cyl("corner", [0, y(.285), .13], .040, .285, cd, axis="x"), box("gape", [0, y(.288), .33], [.285, .080, .40], cd)]
    cut(grp("mouth", m, mode="sub", blend=.010))
    t = shade(c, 1.04)
    if roar:
        h.coat += [ball("tongue", [0, y(.222), .19], [.115, .050, .26], c, blend=.004, rotate=[4, 0, 0]),
                   tooth("fang_up", [.060, y(.288), .348], .080, .0165, t, tilt=6, mirror="x"), tooth("fang_low", [.052, y(.236), .272], .068, .0150, t, down=False, tilt=-8, mirror="x"),
                   ball("incisors_up", [0, y(.312), .370], [.0165, .030, .016], t, repeat=lin(5, 1, 1, .0165)), ball("incisors_low", [0, y(.212), .288], [.0165, .030, .016], t, repeat=lin(4, 1, 1, .0165)),
                   ball("molars_up", [.090, y(.312), .265], [.020, .034, .026], t, repeat=lin(1, 1, 3, 0, 0, .030), mirror="x"), ball("molars_low", [.090, y(.218), .170], [.020, .036, .026], t, repeat=lin(1, 1, 3, 0, 0, .028), mirror="x")]
    base = ball("mane_base", [0, y(.42), 0], [.70, .74, .22], c)
    ear = lambda at, ro, l, w: h.ear(at, ro, l, w, inner=cd, kind="round", blend=.012)
    if roar: ear([.192, y(.615), .075], [-8, 28, -46], .085, .115)
    else: ear([.168, y(.600), .120], [-4, 24, -38], .085, .110)
    return base, h.coat+h.eyes, h.F
def lion_head_marble():
    c, d = MARBLE, MARBLE_D; W, H, T = .76, .80, .13; cy = .43
    block = [box("block", [0, H/2, -T/2], [W, H, T], c, round=.05), *[box(f"chip{i}", p, [.09, .09, .09], c, mode="sub", rotate=r) for i, (p, r) in enumerate((([-W/2-.026, .13, .03], [30, 40, 20]), ([W/2+.018, H-.01, .035], [20, 50, 35]), ([.20, -.036, .036], [40, 20, 10])))]]
    base, face, F1 = lion(c, d, "roar", cy); F = Hide([block[0], base, *F1.sh])
    beard = [strand(f"beard{i}", F, front, [(x, .170), (x*1.12, .140), (x*1.25+.006, .105), (x*.9, .062-(.012 if i == 0 else 0))], [.022, .030, .025, .011], [-.004, .006, .014, .012], c, d, mirror="x") for i, x in enumerate((.026, .080, .134))]
    out = [*block, grp("Mane_base", [base]), *mane(F, [(10, 6, 176, .235, .135, .036, 22, .004, 3), (9, 14, 150, .205, .125, .034, 24, .012, 5)], c, d, cy), grp("Face", face, blend=.006),
           *mane(F, [(6, 8, 112, .180, .105, .029, 26, .014, 8)], c, d, cy), *sum(beard, []), box("back", [0, .4, -T-.5], [2, 2, 1], c, mode="sub")]
    return dict(about="Lion head relief. Mass: a square block, a flat mane dome and a blended head (skull, bridge, muzzle, jaw). Cut: a wedge through the muzzle as the roaring mouth, eye sockets, drilled pupils, snarl folds, whisker lines, one groove in every lock. "
                "Repeats: teeth in rows, three tiers of S-shaped locks. Symmetry: x for the head, chips at the block's edges are not. Added: fangs, tongue, ears laid back.",
                tags=tags("relief", ["lion head", "lion carving", "wall ornament", "marble lion", "sculpture"], "wall", {"Marble": {"material": "marble", "finish": ["carved"], "condition": ["chipped"]}}, depicts="lion", style=["classical"]),
                layers=[L("Marble", [grp("All", out, at=[0, 0, -.135])], .55)])
def spout_lion():
    c, d = TERRA, TERRA_D; W, H, T = .64, .70, .10; cy = .37; ch = cy-.132
    block = [box("plaque", [0, H/2, -T/2], [W, H, T], c, round=.10), box("frame", [0, H/2, .02], [W-.055, H-.055, .05], d, mode="seam", blend=.008)]
    base, face, F1 = lion(c, d, "calm", cy); base["size"] = [.58, .62, .16]; F = Hide([block[0], base, *F1.sh])
    outer, inner = [], []
    for i in range(9):                    # stiff tongues that end in snail curls
        a = 11+158*i/8; p, q, e = pol(cy, .205, a), pol(cy, .245, a+2), pol(cy, .270, a+4)
        outer += strand(f"tongue{i}", F, front, [p, q, e], [.034, .036, .030], [0, .004, .004], c, d, mirror="x")
        x, yy = pol(cy, .276, a+5); P, N = F.hits([front(x, yy)]); outer.append(curl(f"snail{i}", [x, yy, .022], [0, 0, -a], .040, .075, c, d, turns=1.15, w=.0105, start=200, hand=-1, mirror="x"))
    for i in range(8):                    # a ruff of short leaves in front of them
        a = 6+136*i/7; inner += strand(f"ruff{i}", F, front, [pol(cy, .183, a), pol(cy, .212, a+1), pol(cy, .242, a+2)], [.020, .028, .012], [.000, .008, .018], c, d, mirror="x")
    tube = lambda n, r, z0, z1, **k: grp(n, [cyl("round", [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z"), box("wall", [0, .035, (z0+z1)/2], [2*r, .07, z1-z0], c)], **k)
    channel = grp("Channel", [tube("trough", .080, -.06, .50), {**tube("bore", .056, -1, 1), "mode": "sub"}, box("lid_off", [0, .045+.5, .5], [1, 1, 2], c, mode="sub"), box("lip_line", [0, -.02, .468], [.3, .3, .012], d, mode="seam", blend=.006)], at=[0, ch, 0], rotate=[4, 0, 0])
    hole = cyl("water_hole", [0, ch, 0], .056, .6, d, axis="z", mode="sub")
    fangs = [tooth("fang", [.066, cy-.085, .335], .070, .0150, shade(c, 1.12), tilt=4, mirror="x")]
    chin = [strand(f"tuft{i}", F, front, [(x, cy-.255), (x*1.15, cy-.285), (x*1.05, cy-.325)], [.020, .023, .011], [.002, .008, .012], c, d, mirror="x") for i, x in enumerate((.024, .068))]
    return dict(about="Terracotta lion spout in an old Etruscan manner. Mass: a flat plaque, a low mane dome, a blended head with round calm eyes under high arched brows. Cut: the gaping mouth, a water hole through the plaque, a bored channel open on top. "
                "Repeats: nine stiff tongues that end in snail curls, eight ruff leaves, mirrored in x. Joints: a sunk line round the plaque, a rim line at the channel's end. Added: the channel, two fangs that rest on its rims, chin tufts.",
                tags=tags("water_spout", ["lion spout", "lion head", "gargoyle", "gutter spout", "fountain spout"], "wall", {"Terracotta": {"material": "terracotta"}}, depicts="lion", style=["classical"],
                          sockets={"spout": {"for": "water", "at": R([0, ch-.056-.035+.02, .50-.21]), "dir": [0, 0, 1], "size": .10}}),
                layers=[L("Terracotta", [grp("All", [*block, grp("Mane_base", [base]), *outer, grp("Face", face, blend=.006), *inner, *sum(chin, []), box("back", [0, .4, -T-.5], [2, 2, 1], c, mode="sub"), hole, channel, *fangs], at=[0, 0, -.21])], .85)])


# ---------------------------------------------------------------- arms
RED, HAIR, TIN = "#96281f", "#8e2a22", "#9a9fa5"
def oval(n, a, b, y0, y1, c, **k): return S("cylinder", n, [0, (y0+y1)/2, 0], [2*a, y1-y0, 2*b], c, **k)
AX, AZ, CY = 1.08, 1.28, 2.35                                   # helmet bowl: half width, half length, height of its widest place; 1 unit = 10 cm
def dome(g, c, low=1.45, **k): return grp("dome", [ball("cap", [0, CY, 0], [2*(AX+g), 2*(1.20+g), 2*(AZ+g)], c), oval("skirt", AX+g, AZ+g, low, CY, c)], **k)
def cheek(sg, c, trim, dark, studs):
    """Hinged cheek piece on side sg (+1, -1): the plate and its rim, clipped from an oval tube. Returns (plate layer shapes, trim layer shapes)."""
    def outline(g, col):
        disc = lambda n, z, y, rz, ry, **k: S("cylinder", n, [0, y, z], [2*ry, 4, 2*rz], col, axis="x", **k)
        return [box("top", [0, 1.50, .24], [4, .98+2*g, .96+2*g], col), disc("belly", .36, 1.02, .60+g, .82+g, blend=.10), disc("chin", .70, .40, .42+g, .40+g, blend=.12),
                disc("eye_bay", 1.02, 1.52, .36-g, .40-g, mode="sub", blend=.03), disc("mouth_bay", 1.26, .82, .33-g, .27-g, mode="sub", blend=.03)]
    def shell(g, h, col): return [oval("face", AX+.03+g, AZ+.03+g, -1, 3, col, mode="intersect"), oval("inside", AX-.05-h, AZ-.05-h, -2, 4, col, mode="sub"), box("half", [sg*2, 1, 0], [4, 8, 8], col, mode="intersect")]
    rim = [grp("border", [*outline(.045, trim), grp("window", outline(-.055, trim), mode="sub")]), *shell(.035, .02, trim)]
    at = lambda z, y: (sg*(AX+.03)*math.sqrt(1-(z/(AZ+.03))**2), y, z); boss = []
    for i, (z, y, r) in enumerate(studs):
        x, _, _ = at(z, y); nn = unit((x/(AX+.03)**2, 0, z/(AZ+.03)**2)); boss.append(grp(f"boss{i}", [ball("dome", [0, 0, 0], [1.5*r, 1.5*r, .8*r], trim), cyl("rim", [0, 0, 0], r, .05, trim, axis="z", round=.4)], at=R((x, y, z)), rotate=frame(nn, (0, 1, 0))))
    x, _, _ = at(.22, 0); hinge = grp("hinge", [cyl("knuckle", [0, 0, 0], .075, .17, trim, axis="z", repeat=lin(1, 1, 1)), cyl("knuckle2", [0, 0, .40], .075, .17, trim, axis="z"), cyl("knuckle3", [0, 0, -.40], .075, .17, trim, axis="z"), cyl("pin", [0, 0, 0], .042, 1.06, dark, axis="z"), box("leaf", [-sg*.03, -.16, 0], [.05, .22, .90], trim, round=.1)], at=R((x+sg*.03, 1.97, .22)))
    turn = dict(at=[sg*AX, 1.95, 0], rotate=[0, 0, -sg*7]); wrapg = lambda n, q: grp(n, [grp("hang", q, at=[-sg*AX, -1.95, 0])], **turn)
    return [wrapg("cheek", [*outline(0, c), *shell(0, 0, c)])], [wrapg("cheek_trim", [grp("rim", rim), *boss, hinge])]
def bowl(c, dark, guard=2.0):
    """The hollow bowl: dome with a deeper back, cut free for the face and the ears; a stepped neck guard."""
    neck = grp("Neck_guard", [S("cylinder", "plate", [0, 0, 0], [2*1.46, .085, 2*(guard-.05)], c, round=.3),
                              *[S("cylinder", f"step{i}", [0, .5, 0], [2*(1.46-q), .95, 2*(guard-.05-q)], c, mode="seam", blend=.022) for i, q in enumerate((.22, .36))],
                              box("back_only", [0, 0, -2.5], [6, 4, 4.05], c, mode="intersect")], at=[0, 1.67, 0], rotate=[-9, 0, 0])
    return [grp("Shell", [dome(0, c), neck, *[grp(f"ridge{i}", [oval("o", AX+.05, AZ+.05, y-.045, y+.045, c, round=.9), box("back", [0, y, -1.75], [4, 1, 2.3], c, mode="intersect")], blend=.015) for i, y in enumerate((1.64, 1.80, 1.96))],
                          dome(-.09, dark, low=.5, mode="sub"), box("face", [0, 1.0, 1.36], [4, 1.98, 3.20], dark, mode="sub"), S("cylinder", "ears", [0, 1.72, -.26], [.80, 4, .72], dark, axis="x", mode="sub")])]
def guard_rim(c, guard):
    return grp("Neck_rim", [S("cylinder", "o", [0, 0, 0], [2*1.50, .15, 2*(guard-.01)], c, round=.5), S("cylinder", "i", [0, 0, 0], [2*1.41, 1, 2*(guard-.10)], c, mode="sub"), box("back_only", [0, 0, -2.55], [6, 4, 4.05], c, mode="intersect")], at=[0, 1.67, 0], rotate=[-9, 0, 0])
def ear_rim(c):
    return grp("Ear_guard", [grp("ring", [S("cylinder", "o", [0, 1.72, -.26], [1.00, 2*(AX+.10), .92], c, axis="x", round=.03), S("cylinder", "i", [0, 1.72, -.26], [.80, 4, .72], c, axis="x", mode="sub"), box("arch", [0, 2.02, -.60], [4, .90, .98], c, mode="intersect")]), dome(-.02, c, low=.5, mode="sub")])
def brow_band(c, y0, y1, g=.055):
    return grp("Brow_band", [oval("band", AX+g, AZ+g, y0, y1, c, round=.12), oval("bead_low", AX+g+.025, AZ+g+.025, y0+.015, y0+.075, c, round=.9), oval("bead_high", AX+g+.025, AZ+g+.025, y1-.075, y1-.015, c, round=.9),
                             oval("inside", AX-.05, AZ-.05, 0, 4, c, mode="sub"), box("front", [0, 2, 1.62], [4, 2, 3.2], c, mode="intersect")])
def rivets(F, c, pts, r=.05, **k):
    P, N = F.hits([side()(z, y) for z, y in pts]); return [ball(f"rivet{i}", R(p), [2*r, 2*r, 1.5*r], c, rotate=frame(q, (0, 1, 0)), mirror="x", **k) for i, (p, q) in enumerate(zip(P, N))]
def held(shapes, y=0): return [grp("Scaled", shapes, at=[0, y, 0], size=.1)]
def helmet_layers(metal, trim, name, tname, cheeks, dark, extra_m, extra_t, y):
    l, r = cheek(1, metal, trim, dark, cheeks), cheek(-1, metal, trim, dark, cheeks); mt = (.38, .7)
    lay_ = [L(name, held(extra_m, y), *mt), L(tname, held(extra_t, y), .35, .8), L(name+"_cheek_left", held(l[0], y), *mt), L(tname+"_cheek_left", held(l[1], y), .35, .8), L(name+"_cheek_right", held(r[0], y), *mt), L(tname+"_cheek_right", held(r[1], y), .35, .8)]
    parts = {f"cheek_{q}": {"layers": [f"{name}_cheek_{q}", f"{tname}_cheek_{q}"], "joint": "hinge", "pivot": R([s_*.107, .197+y, .022]), "axis": [0, 0, 1]} for q, s_ in (("left", 1), ("right", -1))}
    return lay_, parts
def helmet_galea():
    c, t, d = IRON, BRASS, "#33363a"; E = Hide([dome(0, c)]); tw = lambda n, pts, w: lay(n, E, side(), pts, [w*x for x in (.45, .9, 1, .8, .4)], [0]*5, t, .01, mirror="x")
    brows = [tw("brow1", [(1.22, 2.62), (.92, 2.98), (.45, 3.02), (-.10, 2.80), (-.62, 2.86)], .055), tw("brow2", [(1.14, 2.76), (.80, 3.18), (.32, 3.20), (-.24, 2.98), (-.74, 3.00)], .050), tw("brow3", [(1.02, 2.92), (.66, 3.34), (.18, 3.34), (-.34, 3.14), (-.80, 3.12)], .045)]
    peak = grp("Peak", [S("cylinder", "bar", [0, 0, 0], [2*(AX+.24), .115, 2*(AZ+.42)], t, round=.35), box("front", [0, 0, 1.4], [6, 2, 2.3], t, mode="intersect"), grp("bore", [dome(-.03, t)], at=[0, -2.36, 0], mode="sub")], at=[0, 2.36, 0], rotate=[2, 0, 0])
    knob = grp("Crest_knob", [cyl("washer", [0, 3.55, 0], .24, .09, t, round=.4), box("lug", [0, 3.68, 0], [.17, .26, .30], t, round=.25), box("slot", [0, 3.72, 0], [.055, .20, .6], d, mode="sub")])
    neck_rim = guard_rim(t, 2.0)
    F2 = Hide([dome(0, c)])
    trim = [*brows, peak, knob, neck_rim, brow_band(t, 1.97, 2.20), ear_rim(t), *rivets(F2, t, [(.62, 2.285), (.20, 2.285), (-.75, 2.15)], .055)]
    layers, parts = helmet_layers(c, t, "Iron", "Brass", [(.02, 1.18, .13), (.52, 1.18, .12), (.66, .44, .12)], d, bowl(c, d), trim, .0)
    return dict(about="Imperial Gallic legionary helmet, drawn at 10 units to the metre. Mass: a dome on an oval skirt, a sloping neck guard disc. Cut: the hollow inside, the face opening, two round ear cuts. Repeats: three brow ridges and three ridges over the nape. "
                "Symmetry: x; each cheek piece is its own part on a hinge. Trim: brass peak, brow band, rims cut from the grown outline of each plate. Added: slotted crest knob, bosses.",
                tags=tags("helmet", ["galea", "legionary helmet", "roman helmet", "soldier helmet", "armour"], "held", {l["name"]: {"material": "iron" if l["name"].startswith("Iron") else "brass", "hollow": True} for l in layers}, parts=parts, style=["military"], setting=["battlefield", "camp"]), layers=layers)
def helmet_centurion():
    c, t, d = TIN, BRASS, "#4b4a47"; E = Hide([dome(0, c)]); out = []
    band = grp("Diadem", [grp("plate", [dome(.05, t, low=1.97), dome(-.05, t, low=.5, mode="sub")]), box("under", [0, 1.0, 0], [6, 1.94, 6], t, mode="sub"), box("slope", [0, 2.55+1.5, 0], [6, 3, 7], t, mode="sub", rotate=[-14, 0, 0]), box("front", [0, 2.4, 1.86], [6, 4, 3.6], t, mode="intersect")])
    G = Hide([dome(.05, t)]); leaves = []
    ray = lambda az, y: (A([4*math.sin(D(az)), y, 4*math.cos(D(az))]), -A([math.sin(D(az)), 0, math.cos(D(az))]))
    for i in range(6):
        az = 13+11.5*i; ym = 2.395-.014*i
        for j, (dy, tw) in enumerate(((.085, 58), (-.085, 122))):
            P, N = G.hits([ray(az, ym+dy*(1-.05*i))]); leaves.append(ball(f"leaf{i}{j}", R(P[0]), [.115, .25, .10], t, rotate=euler(rot(frame(N[0], (0, 1, 0))) @ rot([0, 0, -tw])), mirror="x"))
    P, N = G.hits([ray(0, 2.42)]); medal = grp("Medallion", [cyl("disc", [0, 0, 0], .20, .10, t, axis="z", round=.2), ball("eye", [0, 0, .05], [.16, .16, .12], t), grp("petals", [ball("petal", [0, 0, .05], [.075, .13, .06], t)], repeat=rad(8, .125, "z"))], at=R(P[0]), rotate=frame(N[0], (0, 1, 0)))
    curls = []
    for i, (z, y, r, st) in enumerate(((.30, 2.82, .23, 200), (-.42, 2.72, .20, 20))):
        P, N = E.hits([side()(z, y)]); curls.append(curl(f"volute{i}", P[0], frame(N[0], (0, 1, 0)), r, .11, t, d, turns=1.3, w=.026, start=st, hand=1 if i == 0 else -1, mirror="x"))
    stem = lay("volute_stem", E, side(), [(.34, 2.60), (.0, 2.50), (-.35, 2.50), (-.62, 2.62)], [.03, .045, .045, .03], [0]*4, t, 0, mirror="x")
    # crest across the head, ear to ear
    yc = 2.30; arch = lambda n, r0, r1, w, col, **k: grp(n, [cyl("o", [0, yc, 0], r1, w, col, axis="z", round=.04), cyl("i", [0, yc, 0], r0, w+1, col, axis="z", mode="sub"), box("upper", [0, yc+2.18, 0], [8, 4, 4], col, mode="intersect")], **k)
    holder = [arch("Crest_box", 1.02, 1.52, .40, t), arch("Crest_lip", 1.44, 1.56, .50, t), arch("Crest_foot", 1.02, 1.30, .50, t),
              grp("Crest_studs", [grp("studs", [ball("stud", [0, 0, .20], [.10, .10, .09], t, mirror="z")], at=[0, yc, 0], repeat=rad(28, 1.37, "z")), box("upper", [0, yc+2.24, 0], [8, 4, 4], t, mode="intersect")])]
    tufts = lambda n, m, l, dep, col, turn: grp(n, [box("tuft", [0, 0, 0], [.098, l, dep], col, round=.5, repeat=rad(m, 1.40+l/2, "z"))], at=[0, yc, 0], rotate=[0, 0, turn])
    hair = [cyl("core", [0, yc, 0], 1.96, .40, shade(HAIR, .7), axis="z"), tufts("Tufts_long", 52, .90, .50, HAIR, 0), tufts("Tufts_short", 52, .80, .56, shade(HAIR, 1.2), 3.46), box("rows", [0, yc, .10], [9, 9, .035], shade(HAIR, .7), mode="sub", mirror="z"),
            cyl("core2", [0, yc, 0], 1.96, .30, shade(HAIR, .7), axis="z"), box("upper", [0, yc+2.23, 0], [8, 4, 4], HAIR, mode="intersect"), cyl("bore", [0, yc, 0], 1.50, 2, HAIR, axis="z", mode="sub")]
    neck_rim = guard_rim(t, 1.75)
    trim = [band, *leaves, medal, *curls, stem, *holder, neck_rim, brow_band(t, 1.97, 2.12, .08), ear_rim(t)]
    layers, parts = helmet_layers(c, t, "Bronze", "Brass", [(.25, 1.35, .20), (.66, .44, .12)], d, bowl(c, d, 1.75), trim, .0)
    layers.append(L("Horsehair", held(hair), .9))
    tg = {l["name"]: {"material": "bronze" if l["name"].startswith("Bronze") else "brass", "hollow": True} for l in layers}; tg["Horsehair"] = {"material": "horsehair", "hollow": True}
    for k in tg:
        if k.startswith("Bronze"): tg[k]["finish"] = ["plated"]
    return dict(about="Centurion helmet of tinned bronze, drawn at 10 units to the metre. Mass: a dome on an oval skirt; across it, ear to ear, an arched crest box with a fan of dyed horsehair. Cut: the hollow inside, face opening, ear cuts, sloping top of the brow plate. "
                "Repeats: two rings of tufts round one centre, crest studs, laurel leaves in pairs, petals. Symmetry: x; each cheek piece is its own part on a hinge. Added: medallion, side volutes.",
                tags=tags("helmet", ["centurion helmet", "crested helmet", "roman officer helmet", "galea", "armour"], "held", tg, parts=parts, style=["military", "ornate"], setting=["battlefield", "camp"]), layers=layers)
def scutum():
    H, W, Rr = 1.05, .67, .50; zc = -.44; c, g, wd = RED, "#c39a3c", "#8a6238"
    z = lambda x, q=0: zc+math.sqrt((Rr+q)**2-x*x)
    plan = lambda q, col, **k: box("outline", [0, H/2, 0], [W+2*q, 2, H+2*q], col, bevel=.16, rotate=[90, 0, 0], **k)
    shell = lambda a, b, col: [cyl("face", [0, H/2, zc], Rr+a, 3, col, mode="intersect"), cyl("back", [0, H/2, zc], Rr+b, 4, col, mode="sub"), box("front_half", [0, H/2, zc+1], [3, 3, 2], col, mode="intersect")]
    board = [grp("Board", [plan(-.010, wd), *shell(-.006, -.026, wd)]), grp("Battens", [box("cross", [0, H/2, 0], [W-.10, .055, 2], WOOD_D, repeat=lin(1, 3, 1, 0, .36, 0)), box("upright", [0, H/2, 0], [.050, H-.10, 2], WOOD_D, repeat=lin(3, 1, 1, .235, 0, 0)), *shell(-.024, -.042, WOOD_D)]),
             ball("hand_hole", [0, H/2, z(0, 0)], [.17, .17, .12], wd, mode="sub"), grp("Grip", [cyl("bar", [0, H/2, z(0, -.058)], .017, .36, wd, axis="x", round=.3), box("blocks", [.150, H/2, z(.15, -.045)], [.05, .075, .045], wd, mirror="x", round=.1)])]
    skin = [grp("Facing", [plan(-.008, c), *shell(0, -.008, c)]), cyl("boss_hole", [0, H/2, 0], .088, 2, c, axis="z", mode="sub")]
    # gilt relief: tubes and bars through the face, clipped by one slightly larger shell, a quarter drawn and mirrored
    def rib(n, pts, **k): return spl(n, [(x, y, z(x)-.004, r) for x, y, r in pts], g, 0, curvature=k.pop("curvature", 1), **k)
    feathers = [rib("wing_arm", [(.085, .075, .024), (.150, .105, .028), (.215, .175, .024), (.262, .270, .018), (.284, .375, .010)])]
    for i, (x0, y0, x1, y1, x2, y2, r) in enumerate([(.205, .185, .238, .290, .246, .400, .0165), (.180, .165, .207, .285, .206, .405, .0165), (.155, .145, .175, .262, .165, .378, .0165), (.128, .128, .144, .228, .128, .330, .0155), (.102, .110, .113, .188, .098, .272, .0140)]):
        feathers.append(rib(f"feather{i}", [(x0, y0, r*.8), ((x0+x1)/2+.004, (y0+y1)/2, r), (x1, y1, r), (x2, y2, r*.45)]))
    bolt = [rib("bolt", [(.040, .100, .0100), (.072, .185, .0110), (.030, .225, .0110), (.068, .320, .0110), (.038, .350, .0100), (.056, .412, .0100)], curvature=0), grp("bolt_head", [box("tip", [0, 0, 0], [.052, .052, 1], g, rotate=[0, 0, 45]), box("cut", [0, -.03, 0], [.2, .06, 2], g, mode="sub")], at=[.058, .428, 0], rotate=[0, 0, -10])]
    quarter = grp("Wings_and_bolts", [grp("quarter", [*feathers, *bolt], mirror="xy")], at=[0, H/2, 0])
    cross = [box("spine", [0, H/2, 0], [.030, H-.13, 2], g), box("bar", [0, H/2, 0], [W-.09, .030, 2], g), *[grp(n, [S("polygon", "lozenge", [0, 0, 0], [.075, 2, .075], g, points=4, axis="z")], at=[0, H/2, 0], repeat=rp) for n, rp in (("knots_v", lin(1, 2, 1, 0, .60, 0)), ("ends_v", lin(1, 2, 1, 0, .90, 0)), ("ends_h", lin(2, 1, 1, .52, 0, 0)))]]
    relief = [quarter, *cross, *shell(.009, -.004, g)]
    b = BRASS; edge = grp("Edge", [grp("frame", [plan(.004, b), plan(-.024, b, mode="sub")]), *shell(.007, -.032, b)])
    rv = [ball(f"edge_rivet{i}", R([x, H/2+dy, z(x, .007)]), [.018, .018, .014], b, mirror="x") for i, (x, dy) in enumerate(((.24, .511), (.24, -.511), (.322, .40), (.322, .15), (.322, -.15), (.322, -.40)))]
    boss = [grp("Boss_plate", [box("plate", [0, H/2, 0], [.235, 2, .235], b, bevel=.12, rotate=[90, 0, 0]), *shell(.017, -.002, b)]), grp("Dome", [ball("dome", [0, H/2, z(0, -.005)], [.170, .170, .170], b), cyl("collar", [0, H/2, z(0, .012)], .094, .022, b, axis="z", round=.4), ball("hollow", [0, H/2, z(0, -.012)], [.142, .142, .142], b, mode="sub"), box("behind", [0, H/2, z(0, -.01)-.5], [1, 1, 1], b, mode="sub")]),
            grp("Knob", [cyl("knob", [0, H/2, z(0, .082)], .017, .022, b, axis="z", round=.4)]), *[ball(f"plate_rivet{i}", R([x, H/2+y, z(x, .018)]), [.020, .020, .016], b, mirror="x") for i, (x, y) in enumerate(((.095, .095), (.095, -.095), (.098, 0)))], ball("plate_rivet_mid", [0, H/2+.100, z(0, .018)], [.020, .020, .016], b), ball("plate_rivet_low", [0, H/2-.100, z(0, .018)], [.020, .020, .016], b)]
    s0 = lambda q: [grp("Placed", q, at=[0, 0, 0])]
    return dict(about="Legionary shield. Mass: one curved shell clipped by a rounded rectangle. Cut: the hand hole behind the boss, the hollow boss. Repeats: battens on the back, lozenges. Symmetry: the gilt wings and lightning bolts are one quarter mirrored in x and y. "
                "Trim: all relief is drawn as bars and tubes and clipped once by a slightly larger shell; the brass edge is the outline minus a smaller one. Added: boss plate, dome, rivets, wooden grip.",
                tags=tags("shield", ["scutum", "roman shield", "legionary shield", "tower shield", "soldier shield"], "held", {"Wood": {"material": "plywood"}, "Leather": {"material": "leather", "finish": ["painted"]}, "Wood_relief": {"material": "wood", "finish": ["carved", "gilded"]}, "Brass": {"material": "brass"}}, style=["military"], setting=["battlefield", "camp"]),
                layers=[L("Wood", s0(board), .75), L("Leather", s0(skin), .5), L("Wood_relief", s0(relief), .35, .6), L("Brass", s0([edge, *rv, *boss]), .3, .8)])


# ---------------------------------------------------------------- furniture
def small_lion(c, d):
    """Lion head and breast for a bronze leg, about 1 unit across, looking along +z; 25 shapes."""
    m = [ball("skull", [0, .10, 0], [.62, .62, .66], c), ball("bridge", [0, .06, .30], [.26, .34, .34], c, blend=.08), ball("muzzle", [0, -.10, .36], [.38, .28, .42], c, blend=.08), ball("pad", [.095, -.13, .47], [.22, .20, .22], c, blend=.04, mirror="x"),
         spl("brow", [(.05, .17, .38, .05), (.16, .23, .33, .06), (.27, .16, .20, .05)], c, .05, mirror="x"), ball("chin", [0, -.28, .32], [.26, .15, .32], c, blend=.05)]
    F = Hide(m); P, N = F.hits([look((.16, .09, .2), 26)(0, 0)]); f = frame(N[0], (0, 1, 0))
    out = [*m, ball("nose", [0, .005, .555], [.19, .10, .12], c, blend=.03), ball("socket", R(P[0]+N[0]*.02), [.19, .12, .11], d, mode="sub", blend=.02, rotate=f, mirror="x"), ball("eyeball", R(P[0]-N[0]*.025), [.125, .125, .125], c, mirror="x"), ball("pupil", R(P[0]+N[0]*.04), [.045, .045, .06], d, mode="sub", mirror="x"),
           grp("mouth", [box("gap", [0, -.215, .5], [.8, .045, .55], d, round=.5, rotate=[4, 0, 0])], mode="sub", blend=.01), groove("philtrum", F, front, [(0, -.03), (0, -.10), (0, -.20)], .016, d, .02), ball("ear", [.27, .36, .05], [.20, .24, .12], c, rotate=[0, 25, -35], mirror="x"), ball("ear_cup", [.285, .36, .11], [.11, .14, .10], d, mode="sub", rotate=[0, 25, -35], mirror="x")]
    ruff = ball("ruff", [0, .02, -.14], [.98, 1.12, .62], c); G = Hide([ruff]); locks = []
    for i in range(6):
        a = 14+29*i; locks += strand(f"lock{i}", G, front, [pol(.02, .28, a), pol(.02, .40, a+5), pol(.02, .475, a+13)], [.07, .085, .035], [.0, .02, .03], c, d, w=.022, mirror="x")
    return [ruff, *locks, grp("Face", out, blend=.02)]
def table_tripod_lion():
    c, d = BRONZE, "#5a4524"; g = "#6b6a45"; Rt, yt = .385, .725
    top = [grp("Top", [cyl("disc", [0, yt-.022, 0], Rt, .044, c, round=.25), cyl("sunk", [0, yt+.01, 0], Rt-.030, .04, g, mode="sub"), cyl("line", [0, yt-.022, 0], Rt+.01, .008, d, mode="seam", blend=.006), *[cyl(f"inlay{i}", [0, yt, 0], r, .3, d, mode="seam", blend=.004) for i, r in enumerate((.31, .13))]]),
           grp("Rosette", [S("sphere", "petal", [0, yt-.012, 0], [.030, .012, .085], c, repeat=rad(8, .060)), ball("eye", [0, yt-.010, 0], [.05, .016, .05], c)]),
           lathe("apron", [0, yt-.070, 0], [[.245, -.034], [.262, -.030], [.262, -.022], [.250, -.012], [.262, .004], [.292, .018], [.300, .030]], c), cyl("apron_hollow", [0, yt-.105, 0], .225, .07, d, mode="sub"),
           grp("Beads", [ball("bead", [0, yt-.078, 0], [.015, .015, .015], c, repeat=rad(48, .256))])]
    axis = [(0, .070, .335, .026), (0, .14, .300, .0205), (0, .22, .268, .0215), (0, .31, .258, .029), (0, .40, .276, .040), (0, .475, .288, .047), (0, .55, .272, .045), (0, .625, .250, .036), (0, .668, .245, .032)]
    body = [spl("leg", axis, c)]; F = Hide(body); q = side()
    front_ = lambda x, y: (A([x, y, 3]), A([0, 0, -1.])); leg = [*body]
    leg += [fine("flute_side", [(*p, .0065) for p in F.hits([q(z, y) for z, y in ((.300, .15), (.270, .22), (.262, .30), (.278, .38), (.290, .43))])[0]], d, .002, mode="sub", mirror="x"),
            lay("shin_ridge", F, front_, [(0, .12), (0, .20), (0, .30), (0, .37)], [.010, .012, .012, .010], [-.002]*4, c, .008)]
    for i, (x0, x1, x2, y1, w) in enumerate(((0, 0, 0, .335, .021), (.018, .030, .040, .350, .016), (.030, .046, .048, .390, .013))):        # acanthus leaf hanging from the breast over the knee
        leg += strand(f"leaf{i}", F, front_ if i < 2 else look((0, .42, .27), 50), [(x0, .45), (x1, .40), (x2, y1)] if i < 2 else [(-.01, .045), (.002, -.005), (.004, -.05)], [w*.9, w, w*.55], [.002, .004, .010], c, d, w=.004, **({"mirror": "x"} if i else {}))
    from beasts import paw_
    pw, claws = paw_("Paw", (0, 0, .345), dict(w=.098, l=.115, h=.052, toes=4, claw=.013, turn=0, horn=c), c)
    leg += [*pw, *claws, ball("ankle_cuff", [0, .082, .328], [.062, .030, .066], c, blend=.004), grp("Lion", small_lion(c, d), at=[0, .572, .305], size=.112, rotate=[4, 0, 0]), box("bracket", [0, .668, .262], [.085, .030, .085], c, round=.15)]
    legs = grp("Legs", [grp("leg", leg)], repeat=rad(3, 0))
    return dict(about="Bronze tripod table. Mass: a turned top, three cabriole legs as one tapered curve each. Cut: the sunk table top, ring inlays, the hollow under the apron, flutes along the legs, eyes and mouths. Repeats: one leg three times round the axis, beads and petals. "
                "Symmetry: each leg mirrored about its own plane. Added: lion head and mane on the breast of every leg, acanthus leaf over the knee, paw with claws.",
                tags=tags("table", ["tripod table", "lion table", "side table", "bronze table", "round table"], "ground", {"Bronze": {"material": "bronze", "condition": ["tarnished"]}}, style=["classical", "ornate"], setting=["home", "palace"]),
                layers=[L("Bronze", [legs, *top], .4, .75)])
def pillow(n, at, size, c, d, rot_=(0, 0, 0)):
    """Stuffed cushion, thin at its seams, with pulled corners. size = (length, thickness, width) in its own frame."""
    a, t, b = size; k = [ball("stuffing", [0, 0, 0], [a*1.08, t, b*1.08], c), box("cloth", [0, 0, 0], [a*.93, t*.42, b*.93], c, round=1, blend=t*.45), spl("corner", [(a*.30, 0, b*.30, t*.24), (a*.43, 0, b*.43, t*.13), (a*.50, 0, b*.50, t*.07)], c, t*.18, mirror="xz"),
                       box("seam", [0, 0, 0], [a*2, .004, b*2], d, mode="seam", blend=.006)]
    for i, (x, z, x2, z2) in enumerate(((.40, .36, .24, .20), (.44, .18, .30, .10), (.22, .40, .13, .26))): k.append(spl(f"pucker{i}", [(a*x, t*.20, b*z, .010), (a*(x+x2)/2, t*.38, b*(z+z2)/2, .013), (a*x2, t*.56, b*z2, .010)], c, .012, mode="sub", mirror="xz"))
    return grp(n, k, at=at, rotate=list(rot_))
def couch_kline():
    w, dk, li, cl, br = WOOD, WOOD_D, "#d9cfb8", "#8d3a2e", BRASS; D_ = .82
    def end(n, x, f, sg):                 # a C-shaped board that rolls outward at the top; drawn for the +x end
        k = [horn("board", [.40, .30, 0], .425, .050, .058, 124, 226, D_/f-.05, w), horn("rim", [.40, .30, 0], .438, .076, .080, 124, 226, .045, w, round=.2)]
        k[1]["at"] = [.40, .30, D_/f/2-.030]; k[1]["mirror"] = "z"
        for nm, px, py, r, st, h in (("top", .205, .640, .066, -160, -1), ("foot", .120, .010, .060, 60, 1)): k += [cyl(nm+"_roll", [px, py, 0], r*.93, D_/f-.02, w, axis="z"), curl(nm+"_scroll", [px, py, D_/f/2-.020], [0, 0, 0], r, .052, w, dk, turns=1.35, w=.0115, start=st, hand=h, mirror="z"), ball(nm+"_eye", [px, py, D_/f/2+.004], [.034, .034, .022], br, mirror="z")]
        eyes = [q for q in k if q["name"].endswith("eye")]; k = [q for q in k if not q["name"].endswith("eye")]
        k.append(horn("panel", [.40, .30, 0], .395, .02, .02, 142, 208, .50/f, dk, mode="seam", blend=.008))
        g = lambda q: grp(n, [grp("size", q, size=f)], at=[sg*x, .455, 0], rotate=[0, 0 if sg > 0 else 180, 0])
        return g(k), g(eyes)
    a, ae = end("Head_end", .745, 1.0, 1); b, be = end("Foot_end", .775, .80, -1)
    leg = lathe("leg", [.80, .165, .315], [[.030, -.165], [.040, -.150], [.040, -.128], [.024, -.112], [.030, -.090], [.056, -.055], [.062, -.030], [.050, .000], [.028, .018], [.046, .030], [.046, .044], [.026, .056], [.034, .085], [.056, .105], [.058, .122], [.044, .135], [.044, .165]], w, mirror="xz")
    frame_ = [grp("Frame", [box("rail", [0, .405, 0], [1.76, .110, D_-.02], w, round=.03), box("top_mould", [0, .462, 0], [1.80, .026, D_+.024], w, round=.6), box("low_mould", [0, .352, 0], [1.78, .022, D_+.004], w, round=.6),
                            box("panel_long", [0, .405, D_/2-.01], [1.30, .058, .024], dk, mode="sub", mirror="z", round=.1), box("panel_end", [.88, .405, 0], [.024, .058, .50], dk, mode="sub", mirror="x", round=.1), box("mid_line", [0, .405, 0], [1.24, .034, 3], dk, mode="seam", blend=.005)]),
              box("leg_block", [.80, .392, .315], [.135, .150, .165], w, mirror="xz", round=.06)]
    brass = [ae, be, grp("rosettes", [cyl("disc", [.80, .395, .402], .040, .014, br, axis="z", mirror="xz", round=.3), ball("eye", [.80, .395, .410], [.028, .028, .020], br, mirror="xz")]), cyl("foot_cap", [.80, .016, .315], .041, .032, br, mirror="xz", round=.15), cyl("neck_ring", [.80, .202, .315], .049, .013, br, mirror="xz", round=.5)]
    mat = [grp("Mattress", [box("block", [0, .545, 0], [1.50, .150, D_-.065], li, round=.62), ball("belly", [0, .600, 0], [1.40, .085, .64], li, blend=.05), box("piping", [0, .545, 0], [3, .070, 3], shade(li, .7), mode="seam", blend=.007), grp("quilting", [box("line", [0, .60, 0], [.012, .2, .70], shade(li, .75), repeat=lin(4, 1, 1, .30, 0, 0))], mode="sub", blend=.02)])]
    bol = [lathe("bolster", [.590, .710, 0], [[.018, -.355], [.030, -.345], [.022, -.325], [.070, -.300], [.094, -.260], [.100, -.12], [.101, 0], [.100, .12], [.094, .260], [.070, .300], [.022, .325], [.030, .345], [.018, .355]], cl, axis="z"),
           grp("bands", [cyl("band", [.590, .710, .185], .104, .040, "#c39a3c", axis="z", mirror="z", round=.2)])]
    pil = [pillow("Pillow", [.440, .800, .02], [.40, .165, .56], "#e4d9bd", "#a8966a", (0, 0, 52))]
    # wool throw: ridges side by side that run over the mattress and down past the rail
    rng = np.random.default_rng(4); path = [(-.33, .590), (-.27, .634), (-.10, .650), (.12, .652), (.30, .634), (.385, .592), (.436, .500), (.448, .400), (.452, .285)]; folds = []; m = 11
    for i in range(m):
        s_ = i/(m-1)-.5; j = rng.uniform(-.010, .010); q = rng.uniform(.9, 1.2); folds.append(spl(f"fold{i}", [(-.36+s_*(.40-.05*t)+j*math.sin(3*t+i)+.045*t, y+.006, z_*1.0, (.0205+.004*(t > .6))*q) for t, (z_, y) in zip(np.linspace(0, 1, 9), path)], "#8c7a4e" if i in (1, 2, 8, 9) else "#6f6a3c", .016 if i else 0))
    throw = [grp("Throw", [*folds, box("hem", [-.32, -.20, .45], [2, 1, 1], "#6f6a3c", mode="sub", rotate=[0, 0, 5])])]
    lt = {"Wood": {"material": "wood", "finish": ["carved", "polished"]}, "Brass": {"material": "brass"}, "Linen": {"material": "linen"}, "Wool": {"material": "wool"}, "Silk_bolster": {"material": "silk"}, "Linen_pillow": {"material": "linen"}}
    return dict(about="Dining couch (kline). Mass: a boxed frame, two C-shaped end boards cut from discs, a stuffed mattress. Cut: sunk panels in the rails, volute grooves, panel lines on the end boards, quilting. Repeats: four legs from one lathe (mirror xz), quilting lines. "
                "Symmetry: the head end is higher than the foot end, so only z is symmetric. Added: bolster with gathered ends, a pillow leaning on it, a folded wool throw over the front rail, brass caps, rosettes and scroll eyes.",
                tags=tags("couch", ["kline", "daybed", "roman bed", "dining couch", "lounge", "lectus"], "ground", lt, style=["classical", "ornate"], setting=["home", "palace", "bedroom"]),
                layers=[L("Wood", [*frame_, leg, a, b], .45), L("Brass", brass, .3, .8), L("Linen", mat, .9), L("Wool", throw, .95), L("Silk_bolster", bol, .55), L("Linen_pillow", pil, .85)])


# ---------------------------------------------------------------- chariot
def chariot():
    wk, wd, dk, br, ir = "#b08347", "#8a5630", WOOD_D, BRASS, IRON; from fantasy_kit import wheel
    Rb, y0 = .405, .50; yc, zc, r_ = 1.74, -.26, .86; hb = .031; n = 11            # tub radius, floor; the cutter that shapes the rim
    ytop = lambda z: yc-math.sqrt(r_*r_-(z-zc)**2)
    def weave(nm, y1, turn, q): return grp(nm, [cyl("bands", [0, y1, 0], Rb+q, hb*1.12, wk, round=.75, repeat=lin(1, n, 1, 0, 2*hb, 0)), grp("tucks", [cyl("tuck", [0, .9, 0], .013, 2, shade(wk, .7), repeat=rad(28, Rb+q+.003))], rotate=[0, turn, 0], mode="sub", blend=.012)])
    mid = y0+.02+n*hb
    shapeit = [cyl("inside", [0, 1.2, 0], Rb-.030, 2, shade(wk, .8), mode="sub"), cyl("rim_cut", [0, yc, zc], r_, 2, wk, axis="x", mode="sub"), box("back_open", [0, 1, -1.245], [2, 3, 2], wk, mode="sub")]
    tub = [grp("Tub", [weave("Over", mid-hb/2, 0, .002), {**weave("Under", mid+hb/2, 180/28, -.002)}, *shapeit])]
    ring_pts = lambda q, a0, a1, m, f, r: [((Rb+q)*math.sin(D(a)), f((Rb+q)*math.cos(D(a))), (Rb+q)*math.cos(D(a)), r) for a in np.linspace(a0, a1, m)]
    zb = -.245; ab = math.degrees(math.acos(zb/Rb))
    # wood: floor, ribs, rim rail that runs on into the hand loops
    floor = grp("Floor", [cyl("plate", [0, y0-.022, 0], Rb+.028, .055, wd, round=.15), box("tail", [0, y0-.022, -.17], [2*Rb+.056, .055, .30], wd, round=.1), box("tail_cut", [0, y0, -1.33], [2, 1, 2], wd, mode="sub"), box("planks", [0, y0, 0], [.012, .2, 3], dk, mode="seam", blend=.006, repeat=lin(5, 1, 1, .15, 0, 0))])
    loop = [(p[0], p[1]+.012, p[2], p[3]) for p in ring_pts(-.012, 0, ab-6, 7, ytop, .024)]; xb, zb2 = (Rb-.012)*math.sin(D(ab)), zb
    loop += [(xb+.004, ytop(zb)+.045, zb2-.035, .023), (xb-.004, ytop(zb)+.125, zb2-.100, .022), (xb-.008, ytop(zb)+.120, zb2-.185, .022), (xb-.008, ytop(zb)-.01, zb2-.215, .022), (xb-.006, y0+.17, zb2-.120, .022), (xb-.004, y0, zb2-.035, .024)]
    rail = [spl("Rail", loop, wd, 0, mirror="x")]
    ribs = [spl(f"rib{i}", [((Rb+.014)*math.sin(D(a)), y, (Rb+.014)*math.cos(D(a)), .0185) for y in (y0, (y0+ytop(Rb*math.cos(D(a))))/2, ytop(Rb*math.cos(D(a)))+.01)], wd, 0, **({"mirror": "x"} if a else {})) for i, a in enumerate((0, 38, 78, ab-3))]
    bands = grp("Mid_band", [cyl("o", [0, .72, 0], Rb+.016, .040, wd, round=.3), cyl("i", [0, .72, 0], Rb-.02, 1, wd, mode="sub"), box("front", [0, .72, .755], [2, 1, 2], wd, mode="intersect")])
    ya = .435; pole = [spl("Pole", [(0, y0-.075, -.36, .040), (0, y0-.075, .10, .042), (0, y0-.070, .50, .041), (0, y0+.02, .86, .037), (0, y0+.15, 1.22, .034), (0, y0+.24, 1.58, .031), (0, y0+.285, 1.86, .029)], wd), box("axle", [0, ya, -.03], [1.02, .078, .085], wd, round=.25), box("bolster", [.27, y0-.045, -.03], [.075, .075, .60], wd, mirror="x", round=.1),
                       spl("brace", [(.27, y0-.05, .22, .022), (.13, y0-.055, .46, .021), (.028, y0-.035, .64, .019)], wd, 0, mirror="x"), cyl("yoke_peg", [0, y0+.33, 1.74], .017, .15, wd, round=.3)]
    zf = ytop(Rb); front_board = grp("Front_shield", [almond("o", [0, .955, 0], .105, .185, 2, wd, rotate=[0, 0, 0]), cyl("face", [0, .9, 0], Rb+.034, 3, wd, mode="intersect"), cyl("in", [0, .9, 0], Rb-.01, 4, wd, mode="sub"), box("fr", [0, .9, 1], [2, 2, 2], wd, mode="intersect"), almond("line", [0, .955, 0], .080, .150, 3, dk, mode="seam", blend=.006)])
    leather = "#6b3a22"; ties = [grp(f"Lash{i}", [cyl("wrap", [0, 0, 0], .054, .013, leather, axis="z", round=.6, repeat=lin(1, 1, 1))], at=p, repeat=lin(1, 1, 4, 0, 0, .021), rotate=ro) for i, (p, ro) in enumerate((([0, y0-.040, .655], [-14, 0, 0]), ([0, y0+.262, 1.72], [-9, 0, 0])))]
    grip = [spl("Rail_wrap", [(p[0], p[1], p[2], .030) for p in loop[7:10]], leather, 0, mirror="x"), spl("Front_wrap", [(p[0], p[1], p[2], .030) for p in ring_pts(-.012, -14, 14, 5, lambda z: ytop(z)+.012, 0)], leather)]
    brass = [spl("Pole_head", [(0, y0+.287, 1.85, .036), (0, y0+.300, 1.92, .036), (0, y0+.340, 1.985, .030), (0, y0+.395, 1.975, .022), (0, y0+.405, 1.925, .016)], br), cyl("pole_ring", [0, y0+.283, 1.845], .040, .028, br, axis="z", round=.4),
             ball("shield_boss", [0, .955, Rb+.030], [.075, .075, .045], br), grp("shield_studs", [ball("stud", [0, 0, 0], [.020, .020, .020], br, repeat=rad(8, .058, "z"))], at=[0, .955, Rb+.032]), ball("rail_knob", R([(Rb-.012)*math.sin(D(38)), ytop((Rb-.012)*math.cos(D(38)))+.030, (Rb-.012)*math.cos(D(38))]), [.052, .046, .052], br, mirror="x")]
    layers = [L("Wicker", tub, .85), L("Wood", [floor, *rail, *ribs, bands, *pole, front_board], .6), L("Leather", [*ties, *grip], .7), L("Brass", brass, .3, .8)]; parts = {}
    for q, sg in (("left", 1), ("right", -1)):
        a, b = wheel("Wheel", [sg*.565, .435, -.03], .435, .062, 8, c=wd, tyre=ir); a["children"][1]["children"][0].update(color=shade(wd, 1.12), size=[.044, .31, .040])
        a["children"].append(grp("collars", [lathe("collar", [0, .275, 0], [[.022, -.045], [.034, -.018], [.026, 0], [.034, .018], [.022, .045]], shade(wd, 1.12))], repeat=rad(8, 0, "z")))
        b["children"].append(box("linchpin", [0, 0, sg*.085], [.016, .11, .016], ir, round=.3)); layers += [L(f"Wood_wheel_{q}", [a], .6), L(f"Iron_wheel_{q}", [b], .5, .7)]
        parts[f"wheel_{q}"] = dict(layers=[f"Wood_wheel_{q}", f"Iron_wheel_{q}"], joint="spin", pivot=[sg*.565, .435, -.03], axis=[1, 0, 0])
    layers = [{**l, "shapes": [grp("Placed", l["shapes"], at=[0, 0, -.76])]} for l in layers]
    for v in parts.values(): v["pivot"][2] = R([v["pivot"][2]-.76])[0]
    mt = lambda n: {"material": {"Wick": "wicker", "Wood": "wood", "Leat": "leather", "Bras": "brass", "Iron": "iron"}[n[:4]]}
    return dict(about="Racing chariot. Mass: a round wicker tub open at the back, a plank floor, a long curved pole. Cut: the hollow tub, its rim swept low at the sides by one big cylinder, the open back. Repeats: two sets of willow bands tucked in turn behind the staves, "
                "planks, wheel spokes. Symmetry: x. Joints: plank lines in the floor. Trim: almond board on the front clipped to the tub. Added: bent rail that runs on into the hand loops, ribs, axle, braces, leather grips and lashings, brass swan head on the pole; each wheel is its own part.",
                tags=tags("chariot", ["racing chariot", "biga", "roman chariot", "war chariot", "horse cart"], "ground", {l["name"]: mt(l["name"]) for l in layers}, parts=parts, style=["classical"], setting=["arena", "road"]), layers=layers)


# ---------------------------------------------------------------- writing
TYPES = {"lion_head_marble": ("architecture/carvings", 1), "spout_lion": ("architecture/carvings", 1), "couch_kline": ("props/furniture", 12), "table_tripod_lion": ("props/furniture", 1), "sarcophagus": ("props/tombs", 13),
         "stele_relief": ("props/tombs", 1), "altar": ("props/town", 13), "chariot": ("props/transport", 1), "scutum": ("props/arms", 1), "helmet_galea": ("props/arms", 1), "helmet_centurion": ("props/arms", 1)}
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        cat, n = TYPES[t]; p = ROOT/"roman"/cat/t/"candidates"/f"c{n:02d}.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(globals()[t](), indent=1), encoding="utf-8"); print(p.relative_to(ROOT).as_posix())
