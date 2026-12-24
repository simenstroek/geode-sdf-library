"""HE35 Maori showpieces round one carved face: sill heads, sliding door, tattooed head post, gate, great face panel, post foot.
Usage: python tools/designs/he35.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
`face` is the shared head, drawn 1 wide with the chin at y 0 and put down in a group of the right size: heavy slanted brow,
paua eyes, flat nose, figure-eight mouth with teeth, a flat tongue lying over the chin. `whorl` is the double spiral with a notched rim."""
import json
from beasts import *
from sdfkit import S, almond, rad
from he02 import smooth, offset
from he05 import meander
from he08 import tags
from he15 import double
from he27 import Skin2, on, cutline, around
M = dict(mirror="x")
RED, RD, RM, RL = "#93402f", "#4b1b14", "#7c3326", "#a64d3a"          # red ochre: face of the wood, cuts, sunk ground, raised
PA, PB, PK = "#dfe8e0", "#7fbdb8", "#17242a"                          # paua shell
CARVED = {"material": "lumber", "finish": ["painted", "carved"]}; SHELL = {"material": "shell", "finish": ["polished"]}
def r4(v): return round(float(v), 4)
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=k.pop("round", rd), **k)
def sm(p, m=3): return smooth(p, m)


def whorl(n, x, y, r, z, turns=1.5, a0=90, hand=1, c=RED, d=.03, g=None, notch=True, core=.12):
    """Double spiral on a face at z: a low round boss, one deep two-armed groove, slanting notches on the outer ridge."""
    g = g or r*.075; p = double(x, y, r*.93, turns, a0, hand, g, per=10, core=core)
    out = [cyl(n+"_boss", R([x, y, z+d/2-.02]), r, d+.04, c, axis="z", round=.12), spl(n+"_groove", [(px, py, z+d+g*.15, q) for px, py, q in p], RD, mode="sub")]
    if notch:
        ring = [(x+r*.84*math.cos(math.radians(a)), y+r*.84*math.sin(math.radians(a))) for a in range(0, 361, 12)]
        s = spl(n+"_notch", [(px, py, z+d+g*.35, g*.62) for px, py in meander(ring, r*.085, r*.23, .5)], RD, mode="sub"); s["curvature"] = 0; out.append(s)
    return out


def face(base, h=1.25, c=RED, cl=RL, brow=((0, .80), (.10, .850), (.25, .935), (.40, .995), (.54, 1.00)), br=.070, eye=(.272, .735, .128, 22), round_eye=False,
         lip=((0, .400), (.10, .455), (.22, .485), (.345, .455), (.415, .355), (.385, .245), (.28, .185), (.14, .165), (0, .160)), lr=.056,
         gape=((.265, .325, .115, .088, -12), (0, .285, .20, .060, 0)), tongue=(.27, .36, .0), teeth=True, nose=(.165, .555), crown=2, fan=True, cheek=2, notch=True, ymin=.02, xmax=.47, clip=.497):
    """(wood shapes with the base first, shell shapes), front of the base about z 0. tongue = (width, length below the mouth's middle, sideways lean)."""
    F = Skin2(base); sh = list(base); nw, ny = nose; ex, ey, ea, tilt = eye
    mir = lambda p: [tuple(q) for q in p]
    sh += [ball("socket", [ex, ey+.035, .05], [.42, .27, .25], c, mode="sub", blend=.03, rotate=[0, 0, tilt*.8], **M),
           ball("cheekbone", [.33, .56, -.03], [.34, .17, .16], c, blend=.05, rotate=[0, 0, 15], **M),
           ball("muzzle", [0, .32, -.06], [.98, .56, .26], c, blend=.05)]
    F1 = Skin2(sh); bp = sm(mir(brow), 2)
    sh.append(lay("brow", F, front, bp, [br*(1-.15*x/.5) for x, _ in bp], [.012]*len(bp), cl, .012, **M))
    # flat broad nose: a wedge from the brow, a wide low tip, two wings
    sh += [box("nose_bridge", [0, ny+.13, .035], [.125, .34, .13], c, round=.4, blend=.03, rotate=[-9, 0, 0]), ball("nose_tip", [0, ny+.008, .070], [nw*1.7, .120, .125], cl, blend=.03),
           ball("nose_wing", [nw*.78, ny-.004, .042], [nw*1.05, .112, .130], cl, blend=.012, **M)]
    lp = sm(mir(lip), 2); F2 = Skin2(sh[:len(base)+3])
    sh.append(lay("lips", F2, front, lp, lr, .012, cl, .006, **M))
    kids = []
    for i, (x, y, a, b, t) in enumerate(gape):
        kids.append(S("cylinder", f"lobe{i}", R([x, y, 0]), [2*a, .5, 2*b], RD, rotate=[90, 0, 0]) if not t else grp(f"lobe{i}", [S("cylinder", "o", [0, 0, 0], [2*a, .5, 2*b], RD, rotate=[90, 0, 0])], at=R([x, y, 0]), rotate=[0, 0, t]))
    sh += [grp("mouth", [grp("gape", kids, mirror="x"), bx("floor", -1, 1, -1, 2, -.12, 1, RD, mode="intersect")], mode="sub"),
           ball("nostril", [nw*.52, ny-.050, .085], [nw*.52, .055, .10], RD, mode="sub", blend=.004, **M)]
    if teeth:                                             # a row above and below: a ring inside each lobe, slotted
        gx, gy, ga, gb, gt = gape[0]; TC = "#c9a58a"; el = lambda n, u, v, d, **k: S("cylinder", n, [0, 0, 0], R([2*u, d, 2*v]), TC, rotate=[90, 0, 0], **k)
        sh.append(grp("teeth", [grp("row", [el("o", ga*1.28, gb*1.45, .17), el("i", ga*1.5, gb*.42, .5, mode="sub"), box("slots", [0, 0, 0], [.013, .6, .5], RD, repeat=lin(7, 1, 1, .052, 0, 0), mode="sub")], at=R([gx, gy, -.070]), rotate=[0, 0, gt])], mirror="x"))
    if tongue:                                            # a flat slab: rises from the throat, bends over the lip, lies down the chin
        w, ln, lean = tongue; ty = -(ln-w*.42)
        sh.append(grp("tongue", [box("root", [0, .030, -.075], [w*.90, .25, .075], cl, round=.35, rotate=[-58, 0, 0]), box("blade", [0, ty/2-.015, 0], [w, -ty+.03, .070], cl, round=.35, blend=.035),
                                 S("cylinder", "tip", [0, ty, 0], [w*.995, .066, w*.84], cl, rotate=[90, 0, 0], round=.30, blend=.012), spl("middle", [(0, .015, .034, .014), (0, -.05, .036, .020), (0, ty*.55, .036, .020), (0, ty, .038, .016), (0, ty-w*.18, .044, .012)], RD, mode="sub")],
                       at=R([0, .255, .085]), rotate=[0, 0, lean]))
    K = []; ok = lambda p: [q for q in p if -.001 <= q[0] < xmax and ymin < q[1] < h-.03]
    FF = Skin2(sh[:len(base)+4]); g = .0165
    bb = [p for p in bp if p[0] < xmax-.06]
    if notch: K.append({**lay("brow_notch", FF, front, meander([p for p in bb if p[0] > .03], br*.50, .062, .6), .0125, .001, RD, mode="sub", **M), "curvature": 0})
    K += [cutline("brow_low", FF, front, offset(bb, -br*.66), g, RD, .020, **M), cutline("brow_up", FF, front, ok(offset(bb, br*.72))[:-1], g, RD, .024, **M)]
    for i in range(crown):
        q = ok([(max(0, x), y) for x, y in offset(bp, br+.062+.072*i)])
        if len(q) > 2: K.append(cutline(f"crown{i}", FF, front, q, g*1.15, RD, .024, **M))
    if fan:
        y = brow[0][1]+br+.062+.072*crown
        K += [cutline("fan0", FF, front, [(0, y+.02), (0, y+.09), (0, h-.05)], [.012, .024, .016], RD, .024), cutline("fan1", FF, front, [(.035, y+.05), (.075, y+.12), (.135, h-.045)], [.012, .022, .014], RD, .022, **M)]
    FL = Skin2(sh[:len(base)+3]+[q for q in sh if q["name"] == "lips"])
    K.append(cutline("lip_line", FL, front, [p for p in lp if p[1] > .19 or p[0] > .15], g*.95, RD, .018, **M))
    out = [p for p in offset(lp, lr+.030)]
    for i in range(cheek):
        q = [p for p in offset(lp, lr+.034+.066*i) if p[0] > (.20 if i == 0 else .26) and p[0] < xmax and p[1] > ymin]
        if len(q) > 2: K.append(cutline(f"cheek{i}", FL, front, q, g, RD, .022, **M))
    K.append(cutline("wing_line", FF, front, [(nw*.62, ny+.115), (nw*1.15, ny+.085), (nw*1.50, ny+.012), (nw*1.30, ny-.05)], g*.9, RD, .018, **M))
    # eye: raised lids round a shell disc
    q, nn = on(F1, front, (ex, ey)); z = float(q[2]); a = ea
    if round_eye:
        lids = [cyl("lid", [0, 0, 0], a, .10, cl, axis="z", round=.3), cyl("bed", [0, 0, .05], a*.78, .07, RD, axis="z", mode="sub")]
        ey_ = [cyl("shell", [0, 0, .012], a*.70, .07, PA, axis="z", round=.35), grp("ring", [cyl("o", [0, 0, .05], a*.46, .035, PB, axis="z"), cyl("i", [0, 0, .05], a*.36, .05, PB, axis="z", mode="sub")], mode="sub"), cyl("pupil", [0, 0, .016], a*.24, .075, PK, axis="z", round=.2)]
    else:
        lids = [almond("lid", [0, 0, 0], a*.66, a*1.20, .10, cl, rotate=[0, 0, 90], round=.12), almond("bed", [0, 0, .05], a*.46, a*.96, .08, RD, rotate=[0, 0, 90], mode="sub")]
        ey_ = [almond("shell", [0, 0, .010], a*.44, a*.92, .07, PA, rotate=[0, 0, 90]), grp("ring", [cyl("o", [0, 0, .045], a*.40, .03, PB, axis="z"), cyl("i", [0, 0, .045], a*.31, .05, PB, axis="z", mode="sub")], mode="sub"), cyl("pupil", [0, 0, .014], a*.20, .075, PK, axis="z", round=.2)]
    at = dict(at=R([ex, ey, z+.012]), rotate=[0, 14, tilt], **M)
    sh.append(grp("lids", lids, **at))
    if clip: K.append(bx("sides", -clip, clip, -3, 4, -3, 3, c, mode="intersect"))
    return sh+K, [grp("eye", ey_, **at)]
def put(n, kids, at, f, **k): return grp(n, kids, at=R(at), size=f, **k)


def band(n, pts, z, c=RL, line=True, notch=None, **k):
    """A raised strand on a flat ground at z, points (x, y, r), with a groove down its back or slanting notches between two points."""
    out = [spl(n, [(x, y, z, r) for x, y, r in pts], c, **k)]
    if line: out.append(spl(n+"_line", [(x, y, z+r+.004, max(.010, r*.30)) for x, y, r in pts], RD, mode="sub", **k))
    if notch:
        i, j = notch; q = pts[i:j]; r = min(p[2] for p in q); d = spl(n+"_notch", [(x, y, z+r+.004, .0105) for x, y in meander(sm([p[:2] for p in q], 4), r*.62, .042, .5)], RD, mode="sub", **k); d["curvature"] = 0; out.append(d)
    return out
def rings(n, x, y, z, radii, w, c=RD): return [grp(f"{n}{i}", [cyl("o", [0, 0, 0], r+w/2, w*2, c, axis="z"), cyl("i", [0, 0, 0], r-w/2, 1, c, axis="z", mode="sub")], at=R([x, y, z]), mode="sub") for i, r in enumerate(radii)]


def sill_heads():
    f, X, yb = .385, .81, .075; y1 = .40; zf = .055
    head, eyes = face([bx("block", -.5, .5, 0, 1.42, -.62, 0, RED, .10)], h=1.42, tongue=(.30, .43, 0), cheek=1, crown=3)
    at = dict(mirror="x"); H = grp("Head", [put("face", head, [X, yb, .115], f)], **at)
    foot = bx("foot", X-.17, X+.17, 0, .13, -.10, .075, RED, .08, mirror="x")
    plank = [bx("plank", -.70, .70, 0, y1, -.085, .085, RED, .03), bx("field", -.585, .585, .055, y1-.055, zf, .2, RM, mode="sub", round=.05)]
    cy = y1/2; one = whorl("outer", .455, cy, .125, zf, 1.35, 200, 1, RL, .034, .0115)+whorl("inner", .205, cy, .105, zf, 1.2, 20, -1, RL, .034, .0112, notch=False)
    one += band("arch", [(.03, cy+.030, .014), (.080, cy+.098, .024), (.17, cy+.128, .026), (.30, cy+.116, .024), (.375, cy+.128, .015)], zf+.004)+band("under", [(.03, cy-.030, .014), (.080, cy-.098, .024), (.17, cy-.128, .026), (.30, cy-.116, .024), (.375, cy-.128, .015)], zf+.004)
    mid = [box("loz", [0, cy, zf+.005], [.115, .115, .05], RL, rotate=[0, 0, 45], round=.1), box("loz_in", [0, cy, zf+.03], [.055, .055, .035], RD, rotate=[0, 0, 45], mode="sub")]
    lines = bx("edge", -1, 1, y1-.030, y1-.018, .075, .2, RD, mode="sub")
    about = "Mass: a sill plank between two upright head blocks that stand proud and taller. Cut: a sunk field in the plank, mouths, eye beds, nested brow lines. Added: heavy slanted brows, flat nose, figure-eight lips, a flat tongue lying over each chin, two double spirals a side between notched arches, a lozenge in the middle. Mirror x."
    return about, tags("threshold", ["carved sill", "door sill with heads", "paepae", "carved beam", "tiki sill"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"]), \
        [L("Wood", [grp("Plank", plank+[grp("Scrolls", one, mirror="x")]+mid+[lines]), foot, H], .62), L("Shell", [grp("Eyes", [put("e", eyes, [X, yb, .115], f)], **at)], .25)]


def door_sliding_figure():
    top, jx, jw = 1.78, .53, .15; z = -.02; zf = z+.012; hw, y0, y1 = .385, .30, 1.60
    wood = [box("jamb", [jx, top/2, 0], [jw, top, .33], RED, round=.03, mirror="x"), box("jamb_line", [jx, top/2, .165], [.024, top-.36, .03], RD, mode="sub", mirror="x"),
            box("lintel", [0, top+.055, 0], [1.90, .15, .38], RED, round=.08), box("lintel_line", [0, top+.055, .19], [1.74, .022, .03], RD, mode="sub"),
            box("sill", [0, .065, 0], [1.90, .13, .40], RED, round=.08), box("track", [0, .135, z], [1.06, .05, .095], RD, mode="sub"), box("head_rail", [0, top-.045, -.02], [.96, .10, .15], RED, round=.1)]
    leaf = [bx("leaf", -.485, .485, .115, top-.03, z-.04, z+.05, RED, .02), bx("field", -hw, hw, y0, y1, zf, .3, RM, mode="sub"), box("pull", [.436, .92, z+.05], [.030, .19, .05], RD, round=.5, mode="sub")]
    bg = []                                               # the ground is all ridges: stepped discs with spirals, clipped by the field
    for i, (x, y, r, rr, a, hd) in enumerate(((.245, 1.44, .30, .125, 200, 1), (.245, .46, .32, .130, 160, -1))):
        bg.append(grp(f"Fan{i}", [cyl("disc", R([x, y, zf]), r, .036, RED, axis="z"), *rings("ring", x, y, zf+.022, [rr+.028+.044*k for k in range(int((r-rr)/.044))], .017), *whorl("w", x, y, rr, zf+.006, 1.35, a, hd, RL, .022, .0112)]))
    for i, (y, r, hd) in enumerate(((1.075, .118, -1), (.815, .112, 1))): bg.append(grp(f"Side{i}", whorl("w", .275, y, r, zf+.012, 1.2, 20, hd, RL, .024, .0110, notch=not i)))
    ground = grp("Ground", [grp("half", bg, mirror="x"), bx("clip", -hw, hw, y0, y1, -1, 1, RED, mode="intersect")])
    zb = z+.055
    fig = [ball("chest", [0, 1.000, zb], [.330, .270, .150], RL), ball("belly", [0, .800, zb+.012], [.290, .280, .190], RL, blend=.05), ball("hips", [0, .670, zb], [.300, .170, .150], RL, blend=.04),
           ball("shoulder", [.135, 1.030, zb+.012], [.150, .150, .130], RL, blend=.02, **M),
           spl("thigh", [(.075, .665, zb+.010, .068), (.150, .600, zb+.040, .068), (.168, .535, zb+.050, .058)], RL, .012, **M), spl("shin", [(.168, .545, zb+.045, .056), (.130, .465, zb+.028, .046), (.110, .400, zb+.020, .043)], RL, .010, **M),
           box("foot", [.120, .362, zb+.030], [.120, .060, .125], RL, round=.45, blend=.008, **M),
           spl("upper_arm", [(.155, 1.020, zb+.018, .048), (.200, .925, zb+.022, .043), (.192, .850, zb+.035, .040)], RL, .010, **M), spl("forearm", [(.192, .855, zb+.035, .039), (.140, .815, zb+.075, .034), (.085, .805, zb+.098, .032)], RL, .008, **M)]
    fingers = [spl(f"finger{i}", [(.095, .828-.027*i, zb+.100, .0145), (.055, .826-.028*i, zb+.112, .0145), (.022, .822-.028*i, zb+.110, .0125)], RL, **M) for i in range(3)]
    F = Skin2(fig[:6]); cuts = [cutline("belt", F, front, [(0, .706), (.06, .712), (.12, .728)], .011, RD, .012, **M), box("toes", [.120, .350, zb+.090], [.012, .05, .05], RD, mode="sub"),]
    cuts[-1] = grp("toes", [box(f"t{i}", [x, .352, zb+.090], [.011, .05, .05], RD) for i, x in enumerate((.100, .140))], mode="sub", mirror="x")
    sp = [spl("shoulder_spiral", [(px, py, zb+.078-((px-.140)**2+(py-1.030)**2)*4, .0105) for px, py, _ in double(.140, 1.030, .050, .9, 60, 1, .0105, per=10)], RD, mode="sub", **M),
          spl("hip_spiral", [(px, py, zb+.108-((px-.150)**2+(py-.575)**2)*6, .0105) for px, py, _ in double(.150, .580, .044, .85, 240, -1, .0105, per=10)], RD, mode="sub", **M)]
    loin = box("maro", [0, .625, zb+.050], [.105, .165, .085], RED, round=.25)
    head, eyes = face([bx("block", -.5, .5, 0, 1.18, -.42, 0, RL, .22)], h=1.18, c=RL, tongue=(.30, .37, 0), cheek=0, crown=1, notch=False, fan=False)
    hat = dict(at=[0, 1.105, zb+.085], f=.300)
    leaf += [ground, grp("Figure", [*fig, *fingers, loin, *cuts, *sp, put("Head", head, **hat)])]
    about = "Mass: a carved frame (two jambs, long overhanging lintel and sill) and one slab for a leaf that slides sideways in the sill track. Cut: a field in the leaf, grooves, finger pull. The field is filled with stepped fans of ring grooves round double spirals. Added: a squat frontal ancestor with a broad head, flat tongue, hands on the belly, bent legs, spirals on shoulders and hips. Mirror x."
    return about, tags("door", ["sliding door", "carved door", "figure door", "maori door", "tatau"], "opening", {"Wood": CARVED, "Wood_door": CARVED, "Shell_door": SHELL}, setting=["town"], depicts="ancestor",
                       parts={"door": {"layers": ["Wood_door", "Shell_door"], "joint": "slide", "pivot": [0, 0, z], "axis": [1, 0, 0]}}, cut={"shape": "rect", "at": [0, 0, 0], "size": [2*jx, top+.055]}), \
        [L("Wood", wood, .62), L("Wood_door", leaf, .62), L("Shell_door", [put("Eyes", eyes, **hat)], .25)]


def panel_face():
    X, H, zf = .52, 2.2, .06
    board = [bx("board", -X, X, 0, H, -.09, .09, RED, .02), bx("field", -X+.045, X-.045, .045, H-.045, zf, .3, RM, mode="sub")]
    f = .92; yc = 1.17
    head, eyes = face([ball("dome", [0, .50, -.06], [.98, 1.02, .22], RED), bx("plate", -.44, .44, .12, .86, -.10, .0, RED, .3, blend=.05)], h=1.12, round_eye=True, eye=(.290, .722, .112, 0), tongue=None, crown=1, fan=False, cheek=0, clip=.50,
                      brow=((0, .665), (.09, .745), (.20, .855), (.33, .950), (.480, .985)), br=.088, lr=.074, nose=(.165, .515), teeth=True,
                      lip=((0, .330), (.10, .415), (.215, .458), (.340, .420), (.405, .305), (.375, .185), (.27, .130), (.13, .115), (0, .100)), gape=((.250, .295, .125, .072, -34), (0, .215, .19, .050, 0)))
    low = [grp("Fan", [cyl("disc", [.245, .285, zf], .335, .034, RED, axis="z"), *rings("ring", .245, .285, zf+.022, [.240, .285], .020), bx("clip", 0, X-.045, .045, .60, -1, 1, RED, mode="intersect")])]+whorl("low", .245, .285, .205, zf-.005, 1.9, 90, 1, RL, .055, .0165)
    shoulder = whorl("shoulder", .335, 1.030, .145, zf-.005, 1.5, 250, -1, RL, .060, .0145)
    arm = band("arm", [(.420, .930, .046), (.440, .790, .058), (.405, .655, .062), (.300, .590, .058), (.200, .625, .050), (.180, .705, .042), (.235, .740, .034), (.262, .705, .026)], zf+.006, notch=(1, 5), **M)
    # the tongue: three flat slabs, out of the throat, down over the lip, aslant along the body
    zl = zf+.03+f*float(on(Skin2(head[:4]+[q for q in head if q["name"] == "lips"]), front, (0, .10))[0][2]); a, b = np.array([1.315, zl+.014]), np.array([1.090, zf+.045]); d = a-b; ln = math.hypot(*d); an = math.degrees(math.atan2(d[1], d[0])); m = (a+b)/2
    tl = [grp("Tongue", [box("lower", [-.050, .955, zf+.030], [.205, .40, .080], RL, round=.35, rotate=[0, 0, -12]), S("cylinder", "tip", [0, 0, 0], [.203, .075, .30], RL, round=.30, blend=.014, rotate=[90, 0, 0]),
                          box("over_lip", R([0, m[0], m[1]]), [.200, r4(ln+.05), .080], RL, round=.35, rotate=[r4(an), 0, 0], blend=.045), box("root", R([0, a[0]+.010, a[1]-.085]), [.180, .080, .22], RL, round=.35, rotate=[-20, 0, 0], blend=.035),
                          spl("mid", [(0, a[0]+.01, a[1]+.046, .016), (-.002, m[0], m[1]+.050, .021), (-.022, 1.075, zf+.092, .022), (-.055, .94, zf+.078, .021), (-.088, .78, zf+.078, .017), (-.104, .70, zf+.082, .012)], RD, mode="sub")])]
    tl[0]["children"][1]["at"] = R([-.092, .760, zf+.030])
    crest = band("crest", [(.0, 2.02, .012), (.045, 2.075, .024), (.10, 2.125, .012)], zf, line=False, **M)
    about = "Mass: one thick upright plank. Cut: a sunk field inside a plain border, mouth, eye beds. Added: a great face with sweeping notched brows, round shell eyes, flat nose and wide figure-eight lips; a long flat tongue that hangs aslant down the body, spirals for the shoulders, arms that curl round into hooks, two big double spirals at the foot. Square flat ends."
    s = {"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}}
    return about, tags("wall", ["carved wall panel", "poupou", "face panel", "maori carving", "ancestor panel"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor", sockets=s), \
        [L("Wood", [*board, grp("Spirals", low+shoulder, mirror="x"), *arm, *crest, *tl, put("Face", head, [0, yc, zf+.03], f)], .62), L("Shell", [put("Eyes", eyes, [0, yc, zf+.03], f)], .25)]


def post_base_face():
    w, y0, f = .66, .15, .66; T, TD = "#8f6f4c", "#4d3825"
    face_, eyes = face([bx("block", -.5, .5, 0, 1.14, -.45, 0, RED, .02)], h=1.14, tongue=None, eye=(.285, .660, .115, 16), brow=((0, .690), (.10, .745), (.25, .840), (.40, .872), (.55, .855)), br=.062, crown=2, cheek=1, nose=(.170, .500), xmax=.49, clip=None,
                       lip=((0, .335), (.10, .392), (.23, .418), (.360, .375), (.415, .265), (.370, .155), (.26, .115), (.12, .135), (0, .110)), lr=.056, gape=((.270, .270, .108, .072, -14), (0, .225, .18, .042, 0)))
    q = 1.2; wedge = grp("wedge", [box("w", [0, .6, 0], [q, 4, q], RED)], at=R([0, 0, -(w/2-.02)/f+q/math.sqrt(2)]), rotate=[0, 45, 0], mode="intersect")
    one = lambda k: [put("f", [*k, wedge], [0, y0, w/2-.02], f)]                              # each face keeps to its own quarter of the block
    side = lambda n, k: grp(n, [grp("front_back", one(k), mirror="z"), grp("sides", [grp("turn", one(k), rotate=[0, 90, 0])], mirror="x")])
    yt = y0+f*1.12; core = bx("core", -.17, .17, .10, yt, -.17, .17, RED)
    pl = [bx("plinth", -.46, .46, 0, .155, -.46, .46, RED, .10), grp("plinth_line", [bx("o", -1, 1, .070, .088, -1, 1, RD), bx("i", -.448, .448, 0, .2, -.448, .448, RD, mode="sub")], mode="sub")]
    cap = [bx("cap", -w/2-.015, w/2+.015, yt-.01, yt+.045, -w/2-.015, w/2+.015, RL, .3), bx("socket", -.24, .24, .7, 2, -.24, .24, RD, mode="sub")]
    post = [bx("post", -.235, .235, .72, 1.42, -.235, .235, T, .05)]
    post += [box(f"check{i}", [x, y, z], [a, l, b], TD, mode="sub", rotate=[0, 0, r]) for i, (x, y, z, a, l, b, r) in enumerate(((.07, 1.27, .235, .014, .50, .09, 2), (-.12, 1.10, .235, .012, .44, .06, -2), (.235, 1.24, -.05, .09, .50, .014, 0), (.235, 1.06, .12, .05, .30, .012, 0), (-.235, 1.24, .06, .08, .46, .014, 0), (.03, 1.26, -.235, .014, .48, .09, -2), (.04, 1.42, .06, .012, .05, .34, 0)))]
    about = "Mass: a square shoe on a wide plinth that takes the foot of a plain square post. One face, four times round: slanted brow with nested lines, shell eyes near the corners, flat nose, open figure-eight mouth with teeth. Cut: mouths, eye beds, plinth line, drying checks in the bare post."
    return about, tags("post", ["carved post base", "post foot", "column base", "tiki base", "pillar foot"], "ground", {"Wood": CARVED, "Wood_post": {"material": "lumber", "condition": ["weathered"]}, "Shell": SHELL}, setting=["town"], depicts="ancestor"), \
        [L("Wood", [core, *pl, *cap, side("Faces", face_)], .62), L("Wood_post", post, .9), L("Shell", [side("Eyes", eyes)], .25)]


def gate_lintel_face():
    PX, pw, H = 1.10, .32, 2.62; b0, b1 = 2.02, 2.40; zp = .15; zb = .11
    posts = [bx("post", PX-pw/2, PX+pw/2, 0, H, -zp, zp, RED, .10), *[bx(f"cut{i}", PX-.3, PX+.3, y-.012, y+.012, zp-.02, .3, RD, mode="sub", mirror="z") for i, y in enumerate((.50, 1.88))],
             grp("Foot", whorl("foot", PX, .275, .130, zp-.010, 1.35, 90, 1, RL, .030, .0118), mirror="z"), bx("panel", PX-.115, PX+.115, 1.945, 2.56, zp-.02, .3, RM, mode="sub", round=.1)]
    zq = zp-.018
    posts += [*whorl("s_top", PX+.022, 2.445, .082, zq, 1.0, 200, 1, RL, .026, .0108, notch=False), *whorl("s_low", PX-.022, 2.060, .082, zq, 1.0, 20, 1, RL, .026, .0108, notch=False), *band("stem", [(PX-.070, 2.42, .014), (PX-.055, 2.32, .022), (PX, 2.25, .026), (PX+.055, 2.185, .022), (PX+.070, 2.085, .014)], zq)]
    small, se = face([bx("block", -.5, .5, 0, 1.2, -.35, 0, RED, .08)], h=1.2, tongue=(.32, .44, 0), cheek=0, crown=1, notch=False)
    sp = dict(at=[PX, 1.44, zp+.005], f=.325)
    # below the head: the ancestor's body, arms to the belly, bent legs
    z = zp-.005; bd = [ball("chest", [PX, 1.235, z], [.29, .30, .13], RL), ball("belly", [PX, 1.03, z], [.24, .25, .17], RL, blend=.05)]
    lim = [spl("arm", [(.105, 1.33, z+.02, .044), (.128, 1.20, z+.030, .040), (.100, 1.09, z+.060, .034), (.045, 1.06, z+.088, .030)], RL, .006), spl("leg", [(.050, .93, z+.02, .056), (.112, .84, z+.045, .052), (.090, .72, z+.035, .042), (.080, .62, z+.030, .040)], RL, .006), box("foot", [.085, .570, z+.045], [.105, .055, .11], RL, round=.4, blend=.006)]
    lc = [spl("sh", [(x, y, z+.066, .0105) for x, y, _ in double(.095, 1.315, .036, .75, 60, 1, .0105, per=10)], RD, mode="sub"), *[box(f"fg{i}", [.040, 1.072-.024*i, z+.118], [.075, .010, .03], RD, mode="sub") for i in range(2)]]
    bd.append(box("maro", [PX, .865, z+.055], [.082, .185, .070], RED, round=.25))
    posts += [*bd, grp("Limbs", [grp("half", lim+lc, mirror="x")], at=[PX, 0, 0]), put("Head", small, **sp)]
    beam = [bx("beam", -1.45, 1.45, b0, b1, -zb, zb, RED, .05), bx("beam_field", .30, .925, b0+.045, b1-.045, zb-.02, .3, RM, mode="sub", mirror="xz"), *[grp(n, k, mirror="xz") for n, k in
            (("Scroll", whorl("big", .705, (b0+b1)/2, .150, zb-.022, 1.6, 180, 1, RL, .040, .0135)), ("Fan", rings("arc", .30, b0+.02, zb-.012, [.10, .145, .19, .235], .016)))], *[bx(f"tail{i}", 1.27, 1.6, y-.007, y+.007, zb-.012, .3, RD, mode="sub", mirror="x") for i, y in enumerate((b0+.11, b1-.11))]]
    fan = grp("Fan", [cyl("d", [.30, b0+.06, zb-.02], .255, .035, RL, axis="z"), *rings("arc", .30, b0+.06, zb, [.09, .135, .18, .225], .016), bx("clip", .28, .95, b0+.045, b1-.045, -1, 1, RL, mode="intersect")], mirror="xz")
    beam = [q for q in beam if q["name"] != "Fan"]; beam.insert(2, fan)
    big, be = face([bx("block", -.5, .5, 0, 1.50, -.55, 0, RED, .16)], h=1.50, tongue=(.32, .47, 0), crown=3, cheek=1)
    bp = dict(at=[0, 1.99, .20], f=.62)
    about = "Mass: two square posts and a beam run through them, a great head block set on the middle of the beam. Cut: sunk fields, mouths, eye beds, rings. Added: on the beam double spirals and fans of ridges, on each post a scroll, a smaller face over a body with hands on the belly and bent legs, a double spiral at the foot. Mirror x. The beam ends run into the walls beside it."
    e = PX+pw/2; s = {"left": {"joins": "wall", "at": [-e, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [e, 0, 0], "dir": [1, 0, 0]}}
    return about, tags("gateway", ["carved gate", "gate frame", "maori gate", "waharoa", "village entrance", "tiki gate"], "ground", {"Wood": CARVED, "Shell": SHELL}, setting=["town"], depicts="ancestor", sockets=s), \
        [L("Wood", [grp("Posts", posts, mirror="x"), grp("Beam", beam), put("Great", big, **bp)], .62), L("Shell", [grp("Small", [put("e", se, **sp)], mirror="x"), put("Eyes", be, **bp)], .25)]


def post_head_tattooed():
    C, CD, CL, G = "#8d6a4b", "#5a4230", "#9b7857", "#33393b"; O = lambda n, y0, y1, w, d, c, **k: S("cylinder", n, R([0, (y0+y1)/2, 0]), [w, y1-y0, d], c, **k)
    skull = [O("log", .30, 1.36, .64, .56, C, round=.16), ball("jaw", [0, .56, .10], [.60, .50, .45], C, blend=.06), ball("chin", [0, .455, .235], [.24, .16, .16], C, blend=.06),
             ball("cheek", [.150, .760, .190], [.20, .19, .20], C, blend=.05, **M), spl("brow_mass", [(.0, .938, .240, .044), (.07, .962, .252, .052), (.15, 1.003, .232, .050), (.225, 1.032, .165, .036), (.275, 1.030, .100, .022)], C, .045, **M), ball("glabella", [0, .945, .265], [.13, .12, .10], C, blend=.03),
             ball("socket", [.130, .895, .300], [.205, .115, .135], C, mode="sub", blend=.025, rotate=[0, 20, 10], **M)]
    nose = [box("bridge", [0, .835, .290], [.082, .25, .13], C, round=.5, blend=.03, rotate=[-14, 0, 0]), ball("tip", [0, .735, .345], [.115, .095, .115], C, blend=.03), ball("wing", [.062, .728, .305], [.085, .078, .10], C, blend=.012, **M)]
    F0 = Skin2(skull); F1 = Skin2(skull+nose); Z = around(0)
    lips = [ball("mouth_mass", [0, .615, .250], [.25, .13, .12], C, blend=.04),]
    FL = Skin2(skull+lips)
    lips += [lay("upper_lip", FL, front, [(0, .640), (.035, .650), (.080, .634), (.125, .596)], [.022, .025, .021, .011], .003, CL, .008, **M), lay("lower_lip", FL, front, [(0, .588), (.04, .588), (.085, .584), (.120, .580)], [.026, .025, .019, .010], .002, CL, .008, **M)]
    FM = Skin2(skull+lips); cut = [cutline("mouth_line", FM, front, [(0, .613), (.04, .616), (.085, .604), (.135, .572)], [.012, .012, .012, .010], CD, .016, **M), ball("nostril", [.040, .697, .335], [.040, .030, .05], CD, mode="sub", **M),
           cutline("wing_line", F1, front, [(.082, .785), (.115, .760), (.118, .715)], .011, CD, .010, blend=.008, **M), cutline("smile_fold", F0, front, [(.120, .725), (.165, .670), (.185, .600), (.172, .540)], .014, CD, .010, blend=.016, **M),
           cutline("frown", F1, front, [(.020, .985), (.026, .950), (.018, .915)], .011, CD, .012, **M)]
    q, nn = on(F0, front, (.128, .888)); e = dict(at=R([.128, .888, float(q[2])+.006]), rotate=[0, 20, 9], **M)
    lids = grp("lids", [almond("lid", [0, 0, 0], .038, .074, .055, CL, rotate=[0, 0, 90], round=.2), almond("bed", [0, 0, .03], .024, .058, .05, CD, rotate=[0, 0, 90], mode="sub")], **e)
    eye_ = grp("eye", [ball("ball", [0, 0, -.004], [.112, .062, .058], PA), cyl("iris", [0, .002, .022], .0185, .02, PB, axis="z"), cyl("pupil", [0, .002, .024], .0100, .022, PK, axis="z")], **e)
    # moko: broad shallow grooves stained dark, following brow, cheek and chin
    FX = Skin2(skull); mk = lambda n, pts, w, F=FX, dp=.007: lay(n, F, Z, [(a, y) for a, y in pts], w, [x-dp for x in w], G, mode="sub", **M)
    moko = []
    for i in range(4):
        moko.append(mk(f"forehead{i}", [(5+i*.8, 1.000+.054*i), (15+i*1.0, 1.066+.056*i), (31, 1.108+.056*i), (50-2*i, 1.096+.057*i), (66-5*i, 1.040+.062*i)], [.010, .016, .0185, .016, .010]))
    for i in range(5):
        moko.append(mk(f"cheek{i}", [(20+i*8.5, .800-.002*i), (31+i*9, .730), (40+i*9.2, .620), (36+i*9.5, .510), (26+i*9, .430+.003*i)], [.010, .016, .018, .015, .010]))
    moko += [mk("temple", [(58, .945), (63, .905), (64, .860)], [.010, .015, .010]), lay("chin_whorl", FX, front, [p[:2] for p in double(.066, .488, .047, 1.0, 100, 1, .0105, per=10)], .0108, .0045, G, mode="sub", **M)]
    moko += [lay("ear_whorl", FX, side(), [p[:2] for p in double(-.035, .790, .078, 1.25, 90, 1, .013, per=10)], .0145, .006, G, mode="sub", **M)]
    moko += [cutline("nose_line", F1, front, [(.026, .900), (.030, .850), (.036, .790), (.048, .755)], [.010, .012, .012, .010], G, .008, **M)]
    stump = [O("stump", 0, .36, .70, .62, C, round=.03), S("cylinder", "flare", [0, .30, 0], [.66, .16, .58], C, blend=.05)]
    nicks = [box(f"hew{i}", R([.365*math.sin(math.radians(a)), .385+.012*(i % 3), .325*math.cos(math.radians(a))]), [.17, .12, .11], CL if i % 2 else CD, rotate=[38, a, 0], mode="sub") for i, a in enumerate(range(8, 368, 36))]
    checks = [box(f"check{i}", R([.34*math.sin(math.radians(a)), y, .30*math.cos(math.radians(a))]), [.016, l, d], CD, rotate=[0, a, t], mode="sub") for i, (a, y, l, d, t) in enumerate(((-14, .15, .34, .10, 2), (24, .12, .30, .07, -2), (62, .16, .34, .09, 0), (118, .14, .32, .10, 1), (180, .8, 1.3, .12, 0), (212, .20, .5, .07, 1), (150, 1.05, .8, .07, -1), (-70, .14, .30, .07, 0), (-105, .7, 1.2, .08, 0)))]
    checks += [box("top_check", [-.04, 1.36, .10], [.016, .10, .50], CD, mode="sub", rotate=[0, -8, 0]), box("top_check2", [.09, 1.36, -.02], [.28, .08, .015], CD, mode="sub", rotate=[0, 22, 0]), box("brow_check", [-.035, 1.27, .28], [.014, .26, .09], CD, mode="sub", rotate=[0, 0, 2])]
    about = "Mass: one round log, its lower end left as a rough stump with hewn facets. The upper part is a man's head: jaw and cheeks swell out of the log, heavy slanted brow, deep sockets, straight nose with broad wings, closed full lips. Cut: facial tattoo as broad shallow grooves stained dark that follow brow, cheek and chin, spirals on chin and temples, drying checks."
    return about, tags("statue", ["tiki head", "carved head post", "tattooed head", "maori head", "wooden head", "totem"], "ground", {"Wood": {"material": "log", "finish": ["carved"], "condition": ["weathered", "cracked"]}, "Shell": SHELL}, setting=["town"], depicts="ancestor"), \
        [L("Wood", [grp("Stump", stump+nicks), *skull, *nose, *lips, *cut, lids, *moko, *checks], .9), L("Shell", [eye_], .3)]


TYPES = {"sill_heads": "architecture/doors", "door_sliding_figure": "architecture/doors", "post_head_tattooed": "props/statues", "gate_lintel_face": "architecture/gates", "panel_face": "architecture/walls", "post_base_face": "architecture/posts"}
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he35"; TMP.mkdir(parents=True, exist_ok=True); memo = TMP / "numbers.json"; nums = json.load(open(memo)) if memo.exists() else {}
    if sys.argv[1:2] == ["test"]:
        _, _, ly = test(); json.dump({"layers": ly}, open(TMP / "test.json", "w"), default=float); print(sum(count(x) for l in ly for x in l["shapes"])); sys.exit()
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "maori" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"; json.dump(nums, open(memo, "w"))
        about, tg, layers = globals()[t](); json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(f"maori/{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
