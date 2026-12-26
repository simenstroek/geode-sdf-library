"""SH39: Latin American monuments and colonial corner buildings from the reference sheets.
Usage: python tools/designs/sh39.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from ar05 import tags, M, rod, TOWN, RUINS, ST, ST_D, ST_L, JT

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = "latin_american/" + p; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def B(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, **k)
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, a, 0], **k)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def face_cut(n, y0, y1, d0, d1, c):
    """Cutter for a battered face toward +z: the face passes through (y0, z d0) and (y1, z d1); everything outside goes."""
    a = math.degrees(math.atan2(d0-d1, y1-y0)); S_ = 6.0
    return box(n, R([0, (y0+y1)/2+S_/2*sin(a), (d0+d1)/2+S_/2*cos(a)]), [16, S_+3, S_], c, rotate=[r4(-a), 0, 0], mode="sub")
def talud(n, hx, hz, y0, y1, in_, c):
    """Rectangular block whose four faces lean in by in_."""
    return grp(n, [B("block", -hx, hx, y0, y1, -hz, hz, c)]+[turn(f"face{a}", a, [face_cut("cut", y0, y1, d, d-in_, c)], mode="sub") for a, d in ((0, hz), (180, hz), (90, hx), (270, hx))])
def beds(n, hx, hz, ys, c, w=.022, d=.03):
    """Bed joints: a thin frame cut round a rectangular block at each height."""
    return grp(n, [grp(f"bed{i}", [B("o", -hx-.2, hx+.2, y-w/2, y+w/2, -hz-.2, hz+.2, c), B("i", -hx+d, hx-d, y-.2, y+.2, -hz+d, hz-d, c, mode="sub")]) for i, y in enumerate(ys)], mode="sub")
def heads(n, hx, hz, y0, y1, step, c, off=0.0, w=.022, d=.03):
    """Head joints round a rectangular block for one course."""
    out = []
    for tag, half, depth, a in (("f", hx, hz, 0), ("s", hz, hx, 90)):
        m = max(1, round(2*half/step)); p = 2*half/m; k = m-1 if not off else m
        out.append(turn(f"{n}{tag}", a, [box("head", R([0, (y0+y1)/2, depth]), R([w, y1-y0, 2*d]), c, repeat=lin(max(1, k), 1, 1, r4(p), 0, 0), mirror="z")], mode="sub"))
    return grp(n, out, mode="sub")

LIME, LIME_D, LIME_L, LIME_J = "#b3a58a", "#978a72", "#c4b79c", "#685d4b"
TAN = ["#b6a88c", "#ab9d81", "#bfb197", "#a39579"]

def ashlar_row(n, x0, x1, y0, y1, z0, z1, rng, pal, w=(.5, .8), half=False, g=.022, rd=.1):
    out = []; x = x0; i = 0
    while x < x1-1e-6:
        l = rng.uniform(*w)*(.6 if (half and i == 0) else 1); e = min(x1, x+l)
        if x1-e < w[0]*.6: e = x1
        out.append(B(f"{n}_{i}", x+g/2, e-g/2, y0+g/2, y1-g/2, z0, z1, rng.choice(pal), round=rd)); x = e; i += 1
    return out

# ================================================================ 1 ball court wall
@design("architecture/buildings/ballcourt_ring")
def ballcourt_ring():
    rng = random.Random(5)
    W = 3.0; zf, zb = -.25, -1.05     # wall faces
    st = [B("core", -W+.03, W-.03, .02, 3.55, zb+.05, zf-.05, LIME_J)]
    y = .0; hs = [.34, .34, .30, .33, .30, .32, .29, .31, .29, .28, .30]
    for i, h in enumerate(hs):
        y1 = y+h; proud = .07 if i == 2 else 0
        st += ashlar_row(f"w{i}", -W, W, y, min(y1, 3.4), zb-proud, zf+proud, rng, TAN, (.46, .80), i % 2 == 1)
        y = y1
        if y >= 3.39: break
    # coping: a projecting moulding and a cap course
    st += [B("cornice", -W-.05, W+.05, 3.40, 3.50, zb-.06, zf+.06, LIME_D, round=.1)]
    st += ashlar_row("cap", -W-.1, W+.1, 3.50, 3.80, zb-.11, zf+.11, rng, [LIME_L, LIME, "#bcae92"], (.7, 1.1), g=.02, rd=.12)
    # playing apron: sloping bench with framed relief panels
    zt, zo = .62, .98; h = .80
    bench = grp("Bench", [B("body", -W, W, 0, h-.12, zf, zo, LIME_J), face_cut("slope", .12, h-.12, zo, zt, LIME_J)])
    a = math.degrees(math.atan2(zo-zt, h-.24)); slen = math.hypot(zo-zt, h-.24)
    toe = ashlar_row("toe", -W-.03, W+.03, 0, .13, zf, zo+.08, rng, [LIME_D, "#9d9077", "#a5977d"], (.6, .95), rd=.14)
    ends = [grp("ends", [grp("blocks", [B(f"e{i}", W-.16, W+.02, y0+.012, y1-.012, z0+.012, z1-.012, LIME if i % 2 else "#a39679", round=.1) for i, (y0, y1, z0, z1) in
                                     enumerate(((.11, .41, zf, .30), (.11, .41, .30, 1.0), (.41, .69, zf, .02), (.41, .69, .02, .62), (.41, .69, .62, 1.0)))]),
                         face_cut("slope", .12, h-.12, zo+.02, zt+.02, LIME_J)], mirror="x")]
    deck = []
    for j, (z0, z1) in enumerate(((zf, .16), (.16, zt+.09))):
        deck += ashlar_row(f"deck{j}", -W-.03, W+.03, h-.13, h, z0, z1, rng, [LIME, LIME_L, "#ac9f84"], (.55, .95), j == 1, rd=.12)
    FC, FD = "#c6b99e", "#8d806a"
    def motif(k):
        if k == 0:   # ball player's disc
            return [grp("ring", [cyl("o", [0, 0, 0], .17, .07, FC, axis="z"), cyl("i", [0, 0, 0], .105, 1, FC, axis="z", mode="sub")]), cyl("boss", [0, 0, 0], .06, .09, FC, axis="z", round=.3),
                    ball("dot", [.27, 0, 0], [.09, .09, .07], FC, repeat=lin(1, 2, 1, 0, .2, 0), mirror="x"), box("bar", [.37, 0, 0], [.05, .30, .06], FC, mirror="x", round=.2)]
        if k == 1:   # stepped fret
            return [grp("fret", [box("foot", [-.14, -.12, 0], [.40, .07, .06], FC), box("up", [-.31, .01, 0], [.07, .25, .06], FC), box("s1", [-.17, .10, 0], [.25, .07, .06], FC),
                                 box("s2", [-.08, .03, 0], [.07, .15, .06], FC), box("s3", [.04, -.03, 0], [.20, .07, .06], FC), box("s4", [.11, .06, 0], [.07, .20, .06], FC),
                                 box("s5", [.25, .13, 0], [.24, .07, .06], FC), box("s6", [.34, -.01, 0], [.07, .29, .06], FC), box("s7", [.22, -.12, 0], [.18, .07, .06], FC)])]
        return [grp("skull", [ball("head", [0, .02, -.01], [.28, .27, .12], FC), box("jaw", [0, -.12, 0], [.17, .09, .07], FC, round=.3),
                              ball("eye", [.06, .04, .05], [.075, .075, .07], FD, mode="sub", mirror="x"), box("teeth", [0, -.13, .035], [.016, .08, .04], FD, mode="sub", repeat=lin(3, 1, 1, .045, 0, 0))]),
                grp("plume", [almond("f", [0, 0, 0], .045, .14, .06, FC)], at=[.28, 0, 0], rotate=[0, 0, -25], mirror="x"), grp("plume2", [almond("f", [0, 0, 0], .04, .12, .06, FC)], at=[.38, -.03, 0], rotate=[0, 0, -55], mirror="x")]
    ym, zm = (.12+h-.12)/2, (zt+zo)/2
    panels = []
    for i, k in enumerate((1, 0, 2, 0, 1)):
        x = -2.4+1.2*i
        p = [grp("frame", [box("o", [0, 0, 0], [1.08, .50, .07], FD, round=.08), box("in", [0, 0, .06], [.94, .38, .10], FD, mode="sub")])]+motif(k)
        panels.append(grp(f"panel{i}", p, at=R([x, ym+.012*sin(a), zm+.012*cos(a)]), rotate=[r4(-a), 0, 0]))
    # the ring: stands out of the wall, its plane across the wall
    ry, rz, ro = 2.52, zf+.62, .56
    RC, RD = "#c2b498", "#857861"
    ring = grp("Ring", [grp("body", [cyl("o", [0, ry, rz], ro, .28, RC, axis="x", round=.22), cyl("i", [0, ry, rz], .25, 1, RD, axis="x", mode="sub")]),
                        grp("groove", [cyl("o", [.14, ry, rz], .475, .08, RD, axis="x"), cyl("i", [.14, ry, rz], .445, 1, RD, axis="x", mode="sub")], mode="sub", mirror="x"),
                        grp("lip", [cyl("o", [.135, ry, rz], .33, .05, RC, axis="x", round=.3), cyl("i", [.135, ry, rz], .26, 1, RC, axis="x", mode="sub")], mirror="x"),
                        ball("scale", [.135, ry, rz], [.07, .12, .085], RC, repeat=rad(14, .39, "x"), mirror="x")])
    tenon = [B("tenon", -.17, .17, ry-.30, ry+.30, zf-.1, rz-.42, LIME_D, round=.1), B("tenon_plate", -.27, .27, ry-.42, ry+.42, zf-.02, zf+.07, LIME_L, round=.12)]
    about = ("Mass: a 6 m dressed stone wall under a moulded cap course, with a sloping bench along the playing side. Ring: one thick carved stone ring standing out of the wall on a tenon, 2.5 m up, its plane across the wall, with scale bosses and grooves on both faces. "
             "Bench face: five framed relief panels (stepped frets, discs, a skull). The back of the wall is coursed like the front.")
    return about, tags("ball_court", ["ball court wall", "maya ball court", "stone hoop wall", "ball game ring", "tlachtli"], "ground", {"Stone": M("limestone", finish=["carved"], condition=["weathered"])}, **RUINS), \
        [L("Stone", st+[bench]+toe+deck+ends+panels+tenon+[ring], .86)]

# ================================================================ 2 pyramid with corner serpents
def serpent(n, s, c=ST_L, cd=JT, neck=True):
    """A feathered serpent head looking +z, its chin on y = 0, neck at z 0."""
    Q = lambda v: R([x*s for x in v])
    def bx_(nm, at, size, col, **k): return box(nm, Q(at), Q(size), col, **k)
    k = [bx_("jaw", [0, .09, .27], [.42, .17, .60], c, round=.3),
         bx_("skull", [0, .43, .13], [.54, .34, .46], c, round=.3),
         bx_("snout", [0, .42, .44], [.44, .23, .42], c, round=.35),
         bx_("throat", [0, .24, .06], [.40, .26, .30], c, round=.2),
         cyl("curl", Q([0, .56, .60]), r4(.085*s), r4(.30*s), c, axis="x", round=.25),
         cyl("curl_eye", Q([0, .56, .60]), r4(.038*s), r4(.34*s), cd, axis="x", mode="sub"),
         bx_("lip", [0, .318, .42], [.50, .06, .42], c, round=.3),
         ball("eye", Q([.25, .47, .24]), Q([.13, .15, .16]), c, mirror="x"),
         ball("pupil", Q([.315, .47, .25]), Q([.05, .07, .07]), cd, mirror="x"),
         bx_("brow", [.21, .58, .22], [.16, .09, .32], c, round=.3, mirror="x"),
         box("fang", Q([.14, .25, .55]), Q([.07, .15, .07]), "#d9cfb4", round=.5, mirror="x"),
         box("teeth", Q([.19, .185, .40]), Q([.05, .07, .06]), "#d9cfb4", round=.3, mirror="x", repeat=lin(1, 1, 3, 0, 0, r4(.10*s))),
         bx_("tongue", [0, .19, .47], [.13, .05, .36], cd, round=.4)]
    if neck:
        k += [bx_("collar", [0, .34, -.10], [.66, .58, .16], c, round=.25),
              ball("plume", Q([.0, .68, -.10]), Q([.12, .34, .13]), c, repeat=lin(5, 1, 1, r4(.13*s), 0, 0)),
              ball("plume_side", Q([.38, .31, -.10]), Q([.28, .12, .13]), c, mirror="x", repeat=lin(1, 4, 1, 0, r4(.135*s), 0))]
    return grp(n, k)

@design("architecture/buildings/pyramid_serpents")
def pyramid_serpents():
    TH, TN_ = 1.0, 4; halves = [3.85, 3.28, 2.71, 2.14]
    st = []
    for i, h in enumerate(halves):
        y0 = i*TH
        tier = [B("body", -h, h, y0, y0+TH-.14, -h, h, ST),
                B("cornice", -h-.08, h+.08, y0+TH-.16, y0+TH, -h-.08, h+.08, ST_L, round=.04),
                B("base", -h-.05, h+.05, y0, y0+.10, -h-.05, h+.05, ST_D, round=.05),
                beds("beds", h, h, [y0+.39], JT),
                heads("low", h, h, y0+.10, y0+.39, .62, JT),
                heads("high", h, h, y0+.39, y0+TH-.16, .62, JT, off=.5),
                heads("cap", h+.08, h+.08, y0+TH-.16, y0+TH, 1.05, JT, off=.5)]
        st.append(grp(f"tier{i}", tier))
    H = TH*TN_
    top = [B("floor", -1.8, 1.8, H-.02, H+.06, -1.8, 1.8, ST_L),
           grp("joints", [box("jx", [0, H+.06, 0], [3.7, .05, .024], JT, repeat=lin(1, 1, 5, 0, 0, .68)), box("jz", [0, H+.06, 0], [.024, .05, 3.7], JT, repeat=lin(5, 1, 1, .68, 0, 0))], mode="sub")]
    # four stairs
    n = 16; rise = H/n; z_top, z_bot = 2.16, 4.70; run = (z_bot-z_top)/n
    ang = math.degrees(math.atan2(H, z_bot-z_top)); hw = .78
    flight = [B(f"step{i}", -hw, hw, i*rise, (i+1)*rise, z_top-.3, z_bot-i*run, ST if i % 2 else "#ada592", round=.04) for i in range(n)]
    slen = math.hypot(H, z_bot-z_top)
    mid = ((H)/2, (z_top+z_bot)/2)
    def slab(nm, lift, t, w, col, **k):
        return box(nm, R([hw+.17, mid[0]+lift*cos(ang), mid[1]+lift*sin(ang)]), R([w, t, slen+.9]), col, rotate=[r4(ang), 0, 0], **k)
    bal = [grp("rail", [slab("body", .0, .50, .34, ST_D), slab("cap", .27, .12, .40, ST_L, round=.2),
                        B("clip", -9, 9, 0, H+.36, z_top-.25, z_bot+.05, ST_D, mode="intersect")], mirror="x"),
           grp("headblock", [B("block", hw-.04, hw+.40, 0, .30, z_bot-.35, z_bot+.30, ST_D, round=.08),
                             B("block_top", hw-.01, hw+.37, H+.02, H+.36, z_top-.42, z_top+.02, ST_D, round=.1)], mirror="x"),
           grp("heads", [serpent("head", 1.15)], at=R([hw+.20, .28, z_bot-.10]), mirror="x")]
    for a in (0, 90, 180, 270):
        st.append(turn(f"stair{a}", a, flight+bal))
    # serpents reared on the corners of the top platform
    for a in (45, 135, 225, 315):
        d = 1.8*math.sqrt(2)-.32
        corner = [B("plinth", -.34, .34, H, H+.22, d-.40, d+.20, ST_D, round=.08),
                  grp("neck", [box("lower", [0, H+.42, d-.22], [.44, .46, .34], ST_L, round=.35),
                               box("upper", [0, H+.74, d-.16], [.40, .36, .34], ST_L, round=.4, rotate=[22, 0, 0]),
                               box("bands", [0, H+.40, d-.05], [.34, .05, .10], JT, mode="sub", repeat=lin(1, 3, 1, 0, .14, 0))]),
                  grp("head", [serpent("h", 1.3)], at=R([0, H+.72, d-.14]))]
        st.append(turn(f"serpent{a}", a, corner))
    about = ("Mass: four square tiers with a base course and a projecting cornice each, a paved platform on top. A steep stair with real treads on all four sides between sloped balustrades, each ending in a feathered serpent head at the foot. "
             "Four serpents rear on the corners of the platform, jaws open, looking out. Coursed joints cut all round.")
    return about, tags("pyramid", ["serpent pyramid", "temple pyramid", "aztec pyramid", "maya pyramid", "step pyramid"], "ground", {"Stone": M("limestone", finish=["carved"], condition=["weathered"])}, **RUINS), \
        [L("Stone", st+top, .88)]

# ================================================================ 3 columned palace
PW, PD, PL, PJ = "#b7a584", "#97866a", "#cbbb9a", "#64573f"
def fret(n, c, s=1.0, d=.09):
    """A stepped fret (greca) 1.0 x .56 at s 1, in x-y."""
    q = [(-.5, -.28, .62, .10), (-.5, -.18, .10, .46), (-.40, .18, .36, .10), (-.14, .02, .10, .16), (-.28, -.06, .14, .08),
         (-.04, -.04, .22, .10), (.08, -.04, .10, .22), (.18, .08, .32, .10), (.40, -.18, .10, .26), (.20, -.18, .20, .09), (.20, -.09, .08, .08)]
    return grp(n, [B(f"f{i}", x*s, (x+w)*s, y*s, (y+h)*s, -d/2, d/2, c) for i, (x, y, w, h) in enumerate(q)])
def rosette_(n, c, cd, r, d=.09):
    return grp(n, [grp("ring", [cyl("o", [0, 0, 0], r, d, c, axis="z"), cyl("i", [0, 0, 0], r*.72, 1, c, axis="z", mode="sub")]),
                   ball("petal", [0, 0, 0], R([r*.42, r*.42, d*1.1]), c, repeat=rad(6, r4(r*.44), "z")), cyl("boss", [0, 0, 0], r4(r*.2), d*1.5, c, axis="z", round=.4),
                   box("corner", [r4(r*1.12), r4(r*.92), 0], [r4(r*.35), r4(r*.35), d], c, rotate=[0, 0, 45], mirror="x", repeat=lin(1, 2, 1, 0, r4(r*1.84), 0))])

@design("architecture/buildings/palace_columns")
def palace_columns():
    rng = random.Random(9); st = []
    W, D, H0 = 4.2, 2.1, 1.0
    # platform
    plat = [B("foot", -W-.12, W+.12, 0, .16, -D-.12, D+.12, PD, round=.06), B("body", -W, W, .14, H0-.12, -D, D, PW),
            B("lip", -W-.10, W+.10, H0-.14, H0, -D-.10, D+.10, PL, round=.05),
            heads("lipj", W+.10, D+.10, H0-.14, H0, .95, PJ, off=.5),
            heads("footj", W+.12, D+.12, 0, .16, 1.2, PJ)]
    st.append(grp("platform", plat))
    def serp(n, c):   # an undulating serpent band
        return grp(n, [grp("coil", [cyl("o", [0, 0, 0], .17, .09, c, axis="z"), cyl("i", [0, 0, 0], .095, 1, c, axis="z", mode="sub"), B("half", -1, 1, 0, 1, -1, 1, c, mode="intersect")], at=[x, y, 0], rotate=[0, 0, a]) for x, y, a in ((-.40, 0, 0), (-.14, 0, 180), (.12, 0, 0), (.38, 0, 180))]
                   + [B("head", .47, .66, -.02, .13, -.045, .045, c, round=.3), B("tail", -.68, -.55, -.11, -.01, -.045, .045, c, round=.4)])
    for i, x in enumerate((-3.35, -2.0, 2.0, 3.35)):
        st.append(grp(f"psn{i}", [grp("s", [serp("s", PL)], at=[0, 0, 0])], at=R([x, .50, D+.015])))
    st.append(grp("back_panels", [serp("s", PL)], at=R([0, .50, -D-.015]), repeat=lin(5, 1, 1, 1.6, 0, 0)))
    st.append(turn("side_panels", 90, [grp("s", [serp("s", PL)], at=R([0, .50, W+.015]), mirror="z", repeat=lin(2, 1, 1, 1.7, 0, 0))]))
    # stair with real treads
    sn = 5; rise = H0/sn
    st.append(grp("stair", [B(f"step{i}", -1.15, 1.15, i*rise, (i+1)*rise, D-.3, D+.20+(sn-1-i)*.27+.12, PL if i % 2 else "#c3b292", round=.08) for i in range(sn)]))
    za, zb = D+.02, D+1.45
    ang = math.degrees(math.atan2(H0, zb-za-.1))
    st.append(grp("cheeks", [box("body", R([1.30, H0/2-.02, (za+zb)/2]), [.30, .34, 2.4], PD, rotate=[r4(ang), 0, 0]),
                             box("cap", R([1.30, H0/2+.17*cos(ang), (za+zb)/2+.17*sin(ang)]), [.37, .09, 2.4], PL, rotate=[r4(ang), 0, 0], round=.2),
                             B("clip", 0, 3, 0, H0+.18, D-.1, zb, PD, mode="intersect")], mirror="x"))
    # square piers of the porch
    cz = D-.42; CH = 2.05
    def pier(n):
        out = [B("plinth", -.29, .29, H0, H0+.17, -.29, .29, PD, round=.1)]
        y = H0+.17
        for j, h in enumerate((.62, .56, .50)):
            out.append(B(f"drum{j}", -.23, .23, y+.008, y+h-.008, -.23, .23, ["#bba988", "#b19f7f", "#c3b191"][j], round=.07)); y += h
        out += [B("joint_core", -.21, .21, H0+.1, y, -.21, .21, PJ), B("neck", -.27, .27, y, y+.08, -.27, .27, PL, round=.1), B("abacus", -.33, .33, y+.08, y+.22, -.33, .33, PW, round=.06)]
        return grp(n, out)
    st.append(grp("front_piers", [pier("p")], at=[0, 0, cz], repeat=lin(6, 1, 1, 1.46, 0, 0)))
    top = H0+.17+1.68+.22
    st.append(grp("side_piers", [pier("p")], at=[3.65, 0, .25], mirror="x"))
    # cella wall behind the porch: three doorways
    bz0, bz1 = -D+.12, -D+.62
    cella = [B("wall", -W+.12, W-.12, H0-.02, top+.02, bz0, bz1, "#ac9b7b"),
             beds("cb", W-.12, .25, [], PJ) if False else grp("bedj", [box("bed", R([0, H0+.42, bz1]), [8.2, .024, .06], PJ, repeat=lin(1, 4, 1, 0, .42, 0))], mode="sub")]
    cella += [grp("door_cuts", [B("o", -.42, .42, H0-.1, H0+1.55, bz0+.18, bz1+.3, "#4c4231")], mode="sub", repeat=lin(3, 1, 1, 2.2, 0, 0)),
              grp("doorframes", [B("j", .42, .57, H0, H0+1.55, bz1-.08, bz1+.08, PL, round=.06, mirror="x"), B("lintel", -.70, .70, H0+1.53, H0+1.75, bz1-.08, bz1+.10, PL, round=.08)], repeat=lin(3, 1, 1, 2.2, 0, 0))]
    ch = (top-H0)/5
    cella.append(grp("back_blocks", [q for j in range(5) for q in ashlar_row(f"bk{j}", -W+.12, W-.12, H0+j*ch, H0+(j+1)*ch, bz0-.05, bz0+.10, rng, ["#b4a382", "#ab9a7a", "#bcac8b"], (.9, 1.4), j % 2 == 1, rd=.1)]))
    st.append(grp("cella", cella))
    st.append(grp("end_walls", [B("wall", W-.62, W-.12, H0-.02, top+.02, bz0, -.45, "#b09f7f"), B("cap", W-.68, W-.06, top-.16, top, bz0-.03, -.39, PL, round=.08),
                                box("bed", R([W-.12, H0+.42, -1.2]), [.06, .024, 1.7], PJ, mode="sub", repeat=lin(1, 4, 1, 0, .42, 0))], mirror="x"))
    # entablature with fret frieze
    y0 = top
    ex, ez = W-.02, D-.05
    ent = [B("architrave", -ex, ex, y0, y0+.30, -ez, ez, PW, round=.02), B("fillet", -ex-.10, ex+.10, y0+.28, y0+.40, -ez-.10, ez+.10, PL, round=.05),
           B("frieze", -ex+.03, ex-.03, y0+.38, y0+1.16, -ez+.03, ez-.03, "#a5946f"),
           B("cornice1", -ex-.10, ex+.10, y0+1.14, y0+1.27, -ez-.10, ez+.10, PL, round=.05), B("cornice2", -ex-.18, ex+.18, y0+1.27, y0+1.45, -ez-.18, ez+.18, PW, round=.08),
           B("roof", -ex+.1, ex-.1, y0+1.44, y0+1.52, -ez+.1, ez-.1, PD, round=.04),
           grp("roof_joints", [box("jx", [0, r4(y0+1.52), 0], [r4(2*ex-.5), .05, .025], PJ, repeat=lin(1, 1, 3, 0, 0, .9)), box("jz", [0, r4(y0+1.52), 0], [.025, .05, r4(2*ez-.4)], PJ, repeat=lin(7, 1, 1, 1.0, 0, 0))], mode="sub"),
           heads("aj", ex, ez, y0, y0+.28, 1.46, PJ), heads("cj", ex+.18, ez+.18, y0+1.27, y0+1.45, 1.0, PJ, off=.5)]
    st.append(grp("entablature", ent))
    fy = y0+.77
    FW = 2*(ex-.03)/5
    fz = ez-.02
    for side, zz, a in (("front", fz, 0), ("back", fz, 180)):
        kids = [grp("posts", [B("post", -.07, .07, -.39, .39, -.06, .06, PL, round=.06)], repeat=lin(6, 1, 1, r4(FW), 0, 0))]
        for i in range(5):
            x = -2*FW+i*FW
            if i % 2 == 0: kids.append(grp(f"rose{i}", [rosette_("r", "#d0c09f", PJ, .26)], at=R([x, 0, 0])))
            else: kids.append(grp(f"fret{i}", [fret("f", "#d0c09f", 1.15)], at=R([x, .01, 0])))
        st.append(turn(f"frieze_{side}", a, [grp("k", kids, at=R([0, fy, zz]))]))
    sx = ex-.02
    st.append(turn("frieze_sides", 90, [grp("k", [fret("f", "#d0c09f", 1.1), grp("posts", [B("post", .66, .80, -.39, .39, -.06, .06, PL, round=.06), B("corner", 1.88, 2.02, -.39, .39, -.06, .06, PL, round=.06)], mirror="x"),
                                                     grp("roses", [rosette_("r", "#d0c09f", PJ, .26)], at=[1.34, 0, 0], mirror="x")], at=R([0, fy, sx]), mirror="z")]))
    about = ("Mass: a stone platform with serpent band panels and a five-step stair between sloped cheeks; a porch of square piers before a cella wall with three doorways and end walls; a tall entablature with a frieze of stepped frets and rosettes between mouldings, flat roof. All four sides carved.")
    return about, tags("palace", ["temple palace", "columned temple", "maya palace", "zapotec palace", "colonnade temple"], "ground", {"Stone": M("sandstone", finish=["carved"], condition=["weathered"])}, **RUINS), \
        [L("Stone", st, .86)]

# ================================================================ 4 dark talud pyramid
DK, DD, DL, DJ, DC = "#7b7872", "#66645e", "#908c84", "#3d3b36", "#a29e95"
def medal(n, r):
    """Carved disc relief facing +z, proud of z 0."""
    return grp(n, [grp("ring", [cyl("o", [0, 0, 0], r, .10, DC, axis="z"), cyl("i", [0, 0, 0], r*.74, 1, DC, axis="z", mode="sub")]),
                   grp("ring2", [cyl("o", [0, 0, 0], r*.52, .09, DC, axis="z"), cyl("i", [0, 0, 0], r*.30, 1, DC, axis="z", mode="sub")]),
                   cyl("boss", [0, 0, 0], r4(r*.16), .12, DC, axis="z", round=.4),
                   box("tab", R([0, -r*1.14, 0]), R([r*.5, r*.36, .09]), DC, round=.2), box("slit", R([0, -r*1.2, .04]), R([r*.08, r*.34, .1]), DJ, mode="sub")])

@design("architecture/buildings/pyramid_talud_dark")
def pyramid_talud_dark():
    hx, hz = 3.7, 3.4
    st = []
    # stage 1: low socle with carved band
    st.append(grp("socle", [B("foot", -hx-.20, hx+.20, 0, .18, -hz-.20, hz+.20, DD, round=.08),
                            B("body", -hx, hx, .16, .80, -hz, hz, DK),
                            B("lip", -hx-.14, hx+.14, .78, .98, -hz-.14, hz+.14, DL, round=.05),
                            heads("fj", hx+.20, hz+.20, 0, .18, 1.1, DJ), heads("lj", hx+.14, hz+.14, .78, .98, 1.15, DJ, off=.5)]))
    y1, y2, inn = .98, 2.28, .55
    bx_, bz_ = hx-.25, hz-.25
    st.append(talud("talud", bx_, bz_, y1-.02, y2, inn, DK))
    a = math.degrees(math.atan2(inn, y2-y1))
    def panel(n, x, w, m=True):
        h = math.hypot(inn, y2-y1)-.14
        kids = [grp("frame", [box("o", [0, 0, 0], [r4(w), r4(h), .11], DL, round=.05), box("in", [0, 0, .07], [r4(w-.22), r4(h-.20), .14], "#55534e", mode="sub")])]
        if m: kids.append(grp("m", [medal("md", .34)], at=[0, .08, .015]))
        if m and w > 1.5:
            kids.append(grp("side", [box("v", [0, 0, 0], [.09, .66, .08], DC, round=.3), box("c1", [-.09, .28, 0], [.2, .09, .08], DC, round=.3), box("c2", [-.09, -.28, 0], [.2, .09, .08], DC, round=.3)], at=R([w/2-.30, 0, .015]), mirror="x"))
        return grp(n, kids, at=R([x, 0, 0]))
    ym = (y1+y2)/2
    def on_face(n, ang, dist, kids):
        zm = dist-inn/2
        return turn(n, ang, [grp("tilt", kids, at=R([0, ym+.02*sin(a), zm+.02*cos(a)]), rotate=[r4(-a), 0, 0])])
    st.append(on_face("pan_front", 0, bz_, [grp("pair", [panel("p", 1.98, 1.95)], mirror="x")]))
    st.append(on_face("pan_back", 180, bz_, [panel("p0", 0, 1.9), grp("pair", [panel("p", 2.05, 1.75)], mirror="x")]))
    st.append(on_face("pan_l", 90, bx_, [panel("p0", 0, 1.8), grp("pair", [panel("p", 1.85, 1.5)], mirror="x")]))
    st.append(on_face("pan_r", 270, bx_, [panel("p0", 0, 1.8), grp("pair", [panel("p", 1.85, 1.5)], mirror="x")]))
    # corner stones of the slope
    st.append(grp("quoins", [B("q", bx_-.22, bx_+.05, y1, y2, bz_-.22, bz_+.05, DL), turn("cf", 0, [face_cut("c", y1, y2, bz_+.04, bz_+.04-inn, DL)], mode="sub"), turn("cs", 90, [face_cut("c", y1, y2, bx_+.04, bx_+.04-inn, DL)], mode="sub")], mirror="xz"))
    # stage 3: tablero of upright slats under the cornice
    tx, tz = bx_-inn+.18, bz_-inn+.18
    t0, t1 = y2, y2+.62
    st.append(grp("tablero", [B("bed", -tx-.08, tx+.08, t0, t0+.11, -tz-.08, tz+.08, DL, round=.05), B("back", -tx+.06, tx-.06, t0+.1, t1-.1, -tz+.06, tz-.06, DD),
                              B("top", -tx-.08, tx+.08, t1-.12, t1, -tz-.08, tz+.08, DL, round=.05),
                              box("slats_f", R([0, (t0+t1)/2, tz-.05]), [.13, .42, .11], DC, repeat=lin(21, 1, 1, r4((2*tx-.1)/21), 0, 0), mirror="z", round=.12),
                              turn("slats_s", 90, [box("slat", R([0, (t0+t1)/2, tx-.05]), [.13, .42, .11], DC, repeat=lin(17, 1, 1, r4((2*tz-.2)/17), 0, 0), mirror="z", round=.12)])]))
    c0, c1 = t1, t1+.26
    st.append(grp("cornice", [B("slab", -tx-.24, tx+.24, c0, c1, -tz-.24, tz+.24, DK, round=.06), heads("j", tx+.24, tz+.24, c0, c1, 1.0, DJ, off=.5),
                             grp("top_joints", [box("jx", [0, r4(c1), 0], [r4(2*tx+.6), .05, .024], DJ, repeat=lin(1, 1, 5, 0, 0, r4((2*tz+.4)/5))), box("jz", [0, r4(c1), 0], [.024, .05, r4(2*tz+.6)], DJ, repeat=lin(6, 1, 1, r4((2*tx+.4)/6), 0, 0))], mode="sub")]))
    H = c1
    st.append(grp("top", [B("s1", -1.75, 1.75, H-.02, H+.36, -1.6, 1.6, DD, round=.02), B("s1l", -1.85, 1.85, H+.34, H+.46, -1.7, 1.7, DL, round=.08),
                          B("s2", -1.40, 1.40, H+.44, H+.70, -1.25, 1.25, DK, round=.02), B("s2l", -1.50, 1.50, H+.68, H+.80, -1.35, 1.35, DL, round=.08),
                          heads("s1j", 1.75, 1.6, H, H+.34, .7, DJ), heads("s2j", 1.40, 1.25, H+.46, H+.68, .56, DJ),
                          grp("floor", [box("jx", [0, H+.80, 0], [3.2, .06, .025], DJ, repeat=lin(1, 1, 3, 0, 0, .68)), box("jz", [0, H+.80, 0], [.025, .06, 2.7], DJ, repeat=lin(4, 1, 1, .7, 0, 0))], mode="sub"),
                          B("altar", -.45, .45, H+.78, H+.98, -.35, .35, DL, round=.1), B("altar_top", -.55, .55, H+.96, H+1.08, -.43, .43, DC, round=.15)]))
    # socle reliefs
    def small(n): return grp(n, [medal("m", .20), box("bar", [.34, 0, 0], [.07, .40, .08], DC, round=.3, mirror="x"), box("dot", [.48, .09, 0], [.11, .11, .08], DC, round=.5, mirror="x", repeat=lin(1, 2, 1, 0, .20, 0))])
    st.append(grp("soc_front", [small("m")], at=R([2.35, .50, hz+.01]), mirror="x"))
    st.append(turn("soc_back", 180, [grp("r", [small("m")], at=R([0, .50, hz+.01]), repeat=lin(5, 1, 1, 1.35, 0, 0))]))
    for ang in (90, 270):
        st.append(turn(f"soc_{ang}", ang, [grp("r", [small("m")], at=R([0, .50, hx+.01]), repeat=lin(5, 1, 1, 1.25, 0, 0))]))
    # front stair: real treads up to the top of the cornice
    n = 15; rise = H/n; za, zb = tz+.20, hz+1.05; run = (zb-za)/n; hw = .80
    st.append(grp("stair", [B(f"step{i}", -hw, hw, i*rise, (i+1)*rise, tz-.6, zb-i*run, DL if i % 2 else "#7d7a73", round=.04) for i in range(n)]))
    ang = math.degrees(math.atan2(H, zb-za)); slen = math.hypot(H, zb-za)
    mid = (H/2, (za+zb)/2)
    def slab(nm, lift, t, w, col, **k):
        return box(nm, R([hw+.17, mid[0]+lift*cos(ang), mid[1]+lift*sin(ang)]), R([w, t, slen+.9]), col, rotate=[r4(ang), 0, 0], **k)
    st.append(grp("rails", [slab("body", -.02, .46, .34, DD), slab("cap", .25, .11, .40, DL, round=.2), B("clip", 0, 3, 0, H+.30, tz-.3, zb+.12, DD, mode="intersect")], mirror="x"))
    st.append(grp("rail_ends", [B("foot", hw-.04, hw+.38, 0, .28, zb-.1, zb+.22, DL, round=.12), B("head", hw-.02, hw+.36, H-.02, H+.34, za-.35, za+.02, DL, round=.12)], mirror="x"))
    about = ("Mass: a talud-tablero platform in dark stone: a socle with carved discs, a sloping stage with deep framed medallion panels on all four faces, a band of upright slats under a heavy cornice, and two low steps with an altar on top. "
             "A front stair with real treads between sloped balustrades.")
    return about, tags("pyramid", ["temple platform", "talud tablero pyramid", "dark pyramid", "teotihuacan pyramid", "stepped temple base"], "ground", {"Stone": M("basalt", finish=["carved"], condition=["weathered"])}, **RUINS), \
        [L("Stone", st, .9)]

# ================================================================ 5 curved Inca tower
@design("architecture/buildings/tower_sun_curved")
def tower_sun_curved():
    R0, R1, H, T = 3.0, 2.5, 4.35, .62
    Ro = lambda y: R0+(R1-R0)*y/H
    Ri = lambda y: Ro(y)-T
    TC_, TD_, TL_, TJ_ = "#b2a996", "#999080", "#c2b9a5", "#57503f"
    ys = [0]
    for h in (.48, .45, .42, .40, .38, .37, .36, .35, .34, .33, .47): ys.append(ys[-1]+h)
    H_ = ys[-1]; H = 4.35
    k = [lathe("wall", [0, 0, 0], [[R0, 0], [R(([Ro(H)]))[0], H]], TC_)]
    k = [lathe("wall", [0, H/2, 0], [[r4(R0), r4(-H/2)], [r4(Ro(H)), r4(H/2)]], TC_),
         lathe("bore", [0, H/2+.1, 0], [[r4(Ri(.1)), r4(-H/2+.05)], [r4(Ri(H+.3)), r4(H/2+.3)]], TD_, mode="sub")]
    # bed joints: a ring groove at each course, on both faces
    for i, y in enumerate(ys[1:-1]):
        if y > H-.1: break
        for tag, r in (("o", Ro(y)), ("i", Ri(y))):
            k.append(grp(f"bed{tag}{i}", [cyl("o", [0, y, 0], r4(r+.06), .028, TJ_), cyl("i", [0, y, 0], r4(r-.022), .2, TJ_, mode="sub")], mode="sub", blend=.048, chamfer=True))
    # head joints: thin blades round each course, every other course half a stone on
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        a_, b_ = a, min(b, H)
        if b_-a_ < .1: break
        ym = (a_+b_)/2; h = b_-a_
        for tag, r in (("o", Ro(ym)), ("i", Ri(ym))):
            m = max(8, round(2*math.pi*r/(h*1.45)))
            lean = math.degrees(math.atan2(R0-R1, H))
            k.append(grp(f"heads{tag}{i}", [box("blade", [0, 0, 0], [.028, r4(h), .05], TJ_, repeat=rad(m, r4(r+.004), "y"))], at=[0, r4(ym), 0], rotate=[0, r4((180/m if i % 2 else 0)+i*7.0), 0], mode="sub", blend=.048, chamfer=True))
    # broken, stepped rim: the front right is lower, with a window notch
    def cut(n, a0, depth, w, y0, col=TD_):
        """Cut the rim down to y0 over a width w, centred on azimuth a0 (0 = front)."""
        return turn(n, a0, [B("c", -w/2, w/2, y0, H+1, 1.2, R0+.6, col)], mode="sub")
    k += [cut("low_front", -8, 0, 3.0, ys[10]),
          cut("notch", 42, 0, 1.25, ys[7]),
          cut("low_left", -55, 0, 1.0, ys[9]),
          cut("chip_back", 190, 0, 1.3, ys[10]),
          cut("chip_left", 262, 0, .9, ys[10])]
    st = [grp("shell", k)]
    rng = random.Random(4)
    def arc(n, a0, a1, y0, y1, ro, ri, col, gap=.9):
        """A curved stone between two azimuths (0 = front), a0 < a1 < a0+180."""
        return grp(n, [cyl("o", [0, r4((y0+y1)/2), 0], r4(ro), r4(y1-y0), col, round=.03), cyl("i", [0, r4((y0+y1)/2), 0], r4(ri), r4(y1-y0+.2), col, mode="sub"),
                       turn("from", r4(a0+gap/4), [B("h", 0, 8, y0-1, y1+1, -8, 8, col)], mode="intersect"), turn("to", r4(a1-gap/4), [B("h", -8, 0, y0-1, y1+1, -8, 8, col)], mode="intersect")])
    # sill and stepped jambs of the sun window
    st += [arc("sill_a", 27, 41, ys[7]-.05, ys[7]+.15, Ro(ys[7])+.09, Ri(ys[7])-.07, TL_), arc("sill_b", 41, 57, ys[7]-.05, ys[7]+.15, Ro(ys[7])+.09, Ri(ys[7])-.07, TL_),
           arc("jamb_low", 50, 62, ys[7]+.12, ys[8]+.06, Ro(ys[8])+.03, Ri(ys[8])-.02, TC_),
           arc("jamb_high", 54.5, 66, ys[8]+.06, ys[9]+.06, Ro(ys[9])+.03, Ri(ys[9])-.02, TL_)]
    # the higher broken part of the rim: curved cap stones
    for i, (a0, a1, h) in enumerate(((60, 73, .34), (73, 87, .36), (87, 101, .33), (101, 115, .36), (115, 128, .24), (128, 138, .14))):
        st.append(arc(f"crown{i}", a0, a1, H-.05, H+h, Ro(H)+.05, Ri(H)-.05, rng.choice([TC_, TL_, TD_])))
    st += [arc("top_a", 92, 104, H+.30, H+.60, Ro(H)+.02, Ri(H)-.02, TC_), arc("top_b", 104, 116, H+.32, H+.62, Ro(H)+.02, Ri(H)-.02, TL_)]
    for i, (a0, a1, h) in enumerate(((210, 224, .22), (224, 239, .24), (239, 250, .12))):
        st.append(arc(f"crown_b{i}", a0, a1, H-.05, H+h, Ro(H)+.04, Ri(H)-.04, rng.choice([TC_, TL_])))
    # a trapezoid doorway at the back with its lintel
    def trapz(n, az, wb, wt, y0, y1, z0, z1, col, **kw):
        g = (wb-wt)/2; a = math.degrees(math.atan2(g, y1-y0))
        return turn(n, az, [B("o", -wb/2, wb/2, y0, y1, z0, z1, col),
                            box("sl", R([wb/2-g/2+.6*cos(a), (y0+y1)/2+.6*sin(a), (z0+z1)/2]), R([1.2, (y1-y0)*1.6, z1-z0+.2]), col, rotate=[0, 0, r4(a)], mode="sub", mirror="x")], **kw)
    st[0]["children"].append(trapz("door_cut", 170, 1.20, .86, -.1, 2.05, 1.6, R0+.6, "#4a4334", mode="sub"))
    st += [arc("lintel", 154, 186, 2.02, 2.42, Ro(2.2)+.09, Ri(2.2)-.07, TL_), arc("sill_door", 156, 184, 0, .09, Ro(0)+.12, Ri(0)-.1, TD_)]
    # floor slab inside
    st.append(cyl("floor", [0, .06, 0], r4(Ri(.1)+.1), .12, TD_))
    about = ("Mass: a battered drum of fitted pillowed stone, 6 m across at the foot, open to the sky: courses getting lower upward, joints cut on the outside and the inside. The rim is broken in steps, lower at the front with the sun window notch and its sill; a trapezoid doorway with a stone lintel at the back.")
    return about, tags("tower", ["inca tower", "sun temple tower", "round tower", "torreon", "curved stone wall ruin"], "ground", {"Stone": M("granite", condition=["weathered"])}, **RUINS), \
        [L("Stone", st, .88)]

# ================================================================ 6 corbelled Maya arch
@design("architecture/gates/arch_corbelled")
def arch_corbelled():
    from fn03 import cvx
    rng = random.Random(12)
    T = .72      # half depth
    steps = [(0, 3.10), (2.55, 3.22), (2.92, 2.72), (3.29, 2.34), (3.66, 1.96), (4.03, 1.62), (4.40, 1.62)]
    ys = [.0, .46, .88, 1.30, 1.70, 2.14, 2.55, 2.92, 3.29, 3.66, 4.03, 4.40]
    half = []
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        xo = [w for y, w in steps if y <= a+.01][-1]
        inner = .0
        if b <= 2.56: inner = 1.20
        else:
            inner = max(.0, 1.20-(b-2.55)*1.0/1.65-.12)
        half += ashlar_row(f"c{j}", inner, xo, a, b, -T, T, rng, TAN, (.42, .72), j % 2 == 1, rd=.11)
        half.append(B(f"core{j}", inner+.03, xo-.05, a, b, -T+.06, T-.06, LIME_J))
        half.append(B(f"sidejoint{j}", xo-.07, xo+.2, a, b, (.12 if j % 2 else -.20)-.012, (.12 if j % 2 else -.20)+.012, LIME_J, mode="sub"))
        # projecting caps on the broken steps of the shoulders
        nxt = [w for y, w in steps if y <= b+.01][-1]
        if nxt < xo-.1 or (b == 2.55):
            half += ashlar_row(f"cap{j}", nxt-.05 if nxt < xo else xo-.62, xo+.09, b-.02, b+.14, -T-.08, T+.08, rng, [LIME_L, "#bcae92"], (.34, .55), rd=.12)
    plinth = ashlar_row("pl", 1.10, 3.24, 0, .24, -T-.14, T+.14, rng, [LIME_D, "#9d9077"], (.55, .85), rd=.12)
    opening = [(-1.20, -.2), (1.20, -.2), (1.20, 2.55), (.20, 4.20), (-.20, 4.20), (-1.20, 2.55)]
    body = grp("half", half+plinth, mirror="x")
    mass = grp("mass", [body, cvx("opening", opening, 2.4, LIME_D, mode="sub")])
    # dressed facing of the opening: jambs, imposts, the two slanting vault faces and the capstone
    sl = math.hypot(1.0, 1.65); a = math.degrees(math.atan2(1.0, 1.65))
    trim = []
    for i, (y0, y1) in enumerate(((.22, .98), (1.00, 1.72), (1.74, 2.42))):
        trim.append(B(f"jamb{i}", 1.19, 1.43, y0, y1, -T-.05, T+.05, LIME_L if i % 2 else "#bcae92", round=.1))
    trim.append(B("impost", 1.14, 1.54, 2.42, 2.64, -T-.09, T+.09, LIME_L, round=.12))
    u = (-1.0/sl, 1.65/sl); nrm = (1.65/sl, 1.0/sl)
    for i in range(3):
        t = .17+sl/3*(i+.5)-.04
        trim.append(box(f"vault{i}", R([1.20+u[0]*(t-.02)+nrm[0]*.11, 2.55+u[1]*(t-.02)+nrm[1]*.11, 0]), R([.25, sl/3-.015, 2*T+.10]), LIME_L if i % 2 == 0 else "#bcae92", rotate=[0, 0, r4(a)], round=.1))
    trims = grp("facing", trim, mirror="x")
    top = [B("capstone", -.46, .46, 4.18, 4.42, -T-.05, T+.05, LIME_L, round=.1),
           B("band", -1.74, 1.74, 4.38, 4.56, -T-.12, T+.12, LIME_L, round=.08)]
    frieze = [B("bed", -1.45, 1.45, 4.54, 5.02, -T+.02, T-.02, LIME),
              grp("niche", [B("cut", -.19, .19, 4.56, 4.93, T-.30, T+.3, "#4c4434")], mode="sub", mirror="z"),
              box("colonnettes", R([.90, 4.78, T-.01]), [.17, .48, .11], LIME_L, repeat=lin(4, 1, 1, .29, 0, 0), mirror="xz", round=.3),
              grp("frame", [B("j", .19, .33, 4.55, 4.96, T-.08, T+.08, LIME_L, round=.1, mirror="x"), B("l", -.37, .37, 4.93, 5.04, T-.08, T+.10, LIME_L, round=.1)], mirror="z"),
              B("cornice", -1.60, 1.60, 5.00, 5.16, -T-.08, T+.08, LIME_D, round=.08)]
    frieze += ashlar_row("crest", -1.48, 1.48, 5.15, 5.42, -T+.04, T-.04, rng, [LIME_L, LIME, "#bcae92"], (.55, .9), rd=.14)
    about = ("Mass: two piers of coursed dressed limestone joined by a corbelled vault, with stepped shoulders capped by projecting slabs. Cut: the tall pointed Maya opening with its flat capstone. "
             "Added: plinth blocks, dressed jambs, imposts and slanted vault stones, a moulded band and a roof comb frieze of colonnettes with a small niche on both faces.")
    return about, tags("arch", ["maya arch", "corbel arch", "ruined gateway", "temple gate", "stone archway"], "ground", {"Stone": M("limestone", condition=["weathered"])}, **RUINS), \
        [L("Stone", [mass, trims]+top+frieze, .87)]

# ================================================================ 7 intihuatana
@design("props/monuments/stone_sun_hitching")
def stone_sun_hitching():
    C, CD, CL_ = "#b0ada1", "#8c897f", "#b3b0a5"
    def rock(n, x0, x1, y0, y1, z0, z1, tx, tz, c, rd=.16, yaw=0):
        """A tapered, rounded block: its top is smaller than its foot by tx, tz on each side."""
        hx, hz, h = (x1-x0)/2, (z1-z0)/2, y1-y0
        k = [box("block", [0, r4(h/2), 0], R([2*hx, h, 2*hz]), c, round=rd)]
        for a, d, i in ((0, hz, tz), (180, hz, tz), (90, hx, tx), (270, hx, tx)):
            q = face_cut("cut", 0, h, d, d-i, c); q["blend"] = .07
            k.append(turn(f"f{a}", a, [q], mode="sub", blend=.07))
        return grp(n, k, at=R([(x0+x1)/2, y0, (z0+z1)/2]), rotate=[0, yaw, 0])
    base = [rock("foot", -.99, .97, 0, .24, -.80, .80, .07, .07, C, .22, 2),
            rock("shelf_left", -.86, .18, .20, .45, -.62, .64, .07, .07, C, .18, -2),
            rock("body", -.70, .70, .20, .92, -.68, .28, .17, .13, C, .16, 1),
            # carved ledges climbing the front right
            rock("ledge1", .00, .84, .18, .40, -.40, .70, .04, .04, C, .14, -3),
            rock("ledge2", .20, .77, .36, .57, -.40, .50, .04, .04, C, .14, -1),
            rock("ledge3", .38, .73, .53, .74, -.50, .30, .05, .04, C, .14, 2)]
    notch = [box("notch", [.12, .92, .24], [.38, .40, .34], C, mode="sub", round=.08, rotate=[0, -5, 0], blend=.025),
             box("seat", [-.50, .93, .28], [.30, .20, .24], C, mode="sub", round=.1, rotate=[0, 8, 0], blend=.025)]
    gnomon = [rock("gnomon", -.22, .18, .86, 1.47, -.38, -.02, .065, .06, C, .12, 9),
              rock("socle", -.30, .27, .84, .97, -.46, .06, .05, .05, C, .25, 9)]
    rng = random.Random(33); chips = []
    # weathering: shallow flat facets shaved off the outer corners and edges
    for i, (x, y, z, az, tip) in enumerate(((-.99, .24, .80, -50, 40), (.97, .24, .78, 50, 45), (-.98, .22, -.80, -130, 40), (.96, .24, -.80, 130, 45), (-.30, .25, .82, -4, 50), (.45, .26, -.80, 176, 48),
                                             (-.94, .25, .02, -90, 46), (.93, .25, -.25, 90, 50), (-.56, .90, -.54, -135, 45), (.54, .90, -.54, 135, 42), (-.55, .91, .14, -40, 48), (-.82, .45, .55, -48, 45), (.83, .40, .62, 45, 50))):
        chips.append(turn(f"chip{i}", az, [box("c", [0, 0, .16], [.8, .5, .30], C, rotate=[r4(-tip), 0, r4(rng.uniform(-18, 18))], round=.05, blend=.03)], at=(x, y+.01, z), mode="sub", blend=.03))
    floor = box("flat", [0, -.5, 0], [4, 1.0, 4], C, mode="sub")
    stone = grp("stone", [grp("mass", base, blend=.035)]+notch+[grp("top", gnomon, blend=.03)]+chips+[floor], blend=0)
    about = ("Mass: one outcrop of bedrock carved in place: rounded tapered tiers from a broad foot to a top table, with ledges climbing the front right and a notch cut into the top; a squat tapered four-sided gnomon rises from it, turned a little. Weathered facets knocked off the edges all round.")
    return about, tags("sun_stone", ["intihuatana", "sun hitching post", "inca sundial", "carved rock altar", "ritual stone"], "ground", {"Stone": M("granite", condition=["weathered"])}, **RUINS), \
        [L("Stone", [stone], .92)]

# ================================================================ colonial kit
PLA, PLA_D, DADO, OCH = "#e3d6ba", "#c9b897", "#b0715a", "#c99a5c"
SS_, SSD_, SSL_ = "#bcae91", "#988a70", "#d0c4a8"
TC, TC_D, TC_L = "#ad5d3a", "#7d3f28", "#c4734a"
WD, WD_D, WD_L = "#7a4a2c", "#4a2f20", "#98683f"

# ================================================================ 8 cloister corner
@design("architecture/buildings/cloister_corner")
def cloister_corner():
    E = 3.6; CL_ = -1.75; BAY = 1.75
    stone, plas, tile, wood = [], [], [], []
    stone.append(B("floor", -E-.05, E+.05, 0, .18, -E-.05, E+.05, SS_, round=.04))
    stone.append(grp("paving", [box("jx", [0, .18, 0], [2*E, .05, .025], SSD_, repeat=lin(1, 1, 9, 0, 0, .72)), box("jz", [0, .18, 0], [.025, .05, 2*E], SSD_, repeat=lin(9, 1, 1, .72, 0, 0))], mode="sub"))
    def column(n, x, z, y0, h):
        return grp(n, [B("plinth", -.19, .19, 0, .14, -.19, .19, SSD_, round=.1),
                       lathe("shaft", [0, r4(h/2), 0], [[.17, r4(-h/2+.12)], [.19, r4(-h/2+.17)], [.13, r4(-h/2+.23)], [.135, r4(-h/2+h*.4)], [.11, r4(h/2-.26)], [.15, r4(h/2-.23)], [.11, r4(h/2-.19)], [.18, r4(h/2-.10)]], SSL_),
                       B("abacus", -.21, .21, h-.11, h+.02, -.21, .21, SS_, round=.08)], at=R([x, y0, z]))
    Y0, H1, Y1, H2 = .18, 1.60, 3.24, 1.28
    cols = [-1.75, 0.0, 1.75, 3.42]
    for side in (False, True):
        P = (lambda u, y, v: [v, y, u]) if side else (lambda u, y, v: [u, y, v])
        def bx_(n, u0, u1, y0, y1, v0, v1, c, **k):
            return box(n, R(P((u0+u1)/2, (y0+y1)/2, (v0+v1)/2)), R(P(u1-u0, y1-y0, v1-v0)), c, **k)
        def cy(n, u, y, v, r, d, c, along_v=True, **k):
            return cyl(n, R(P(u, y, v)), r4(r), r4(d), c, axis=("x" if side else "z") if along_v else ("z" if side else "x"), **k)
        S_ = "s" if side else "b"
        for i, u in enumerate(cols):
            if side and i == 0: continue
            x, _, z = P(u, 0, CL_)
            stone.append(column(f"{S_}col{i}", x, z, Y0, H1)); stone.append(column(f"{S_}up{i}", x, z, Y1, H2))
        # arcades: a wall band over each row of columns with round arches cut through
        for tag, ys_, top in (("lo", Y0+H1, 3.06), ("hi", Y1+H2, 5.52)):
            r = BAY/2-.11
            band = [bx_("band", CL_-.19, E, ys_, top, CL_-.15, CL_+.15, PLA)]
            for i, (a, b) in enumerate(zip(cols, cols[1:])):
                m = (a+b)/2; rr = (b-a)/2-.11
                band.append(cy(f"cut{i}", m, ys_, CL_, rr, .8, PLA_D, mode="sub"))
            plas.append(grp(f"{S_}{tag}_band", band))
            for i, (a, b) in enumerate(zip(cols, cols[1:])):
                m = (a+b)/2; rr = (b-a)/2-.11
                ring = [cy("o", m, ys_, CL_, rr+.11, .37, SS_), cy("i", m, ys_, CL_, rr, .9, SSD_, mode="sub"), bx_("half", m-2, m+2, ys_, ys_+2, -9, 9, SS_, mode="intersect")]
                stone.append(grp(f"{S_}{tag}_arch{i}", ring))
                stone.append(bx_(f"{S_}{tag}_key{i}", m-.08, m+.08, ys_+rr-.02, ys_+rr+.17, CL_-.21, CL_+.21, SSL_, round=.1))
            stone.append(bx_(f"{S_}{tag}_corn", CL_-.2, E+.04, top-.02, top+.14, CL_-.2, CL_+.22, SSL_, round=.08))
        # gallery floor between the storeys
        stone.append(bx_(f"{S_}deck", -E+.2, E, 3.04, 3.24, -E+.2, CL_+.14, SS_, round=.03))
        # balustrade of turned stone
        for i, (a, b) in enumerate(zip(cols, cols[1:])):
            stone.append(bx_(f"{S_}rail{i}", a+.12, b-.12, 3.92, 4.03, CL_-.09, CL_+.09, SSL_, round=.1))
            stone.append(bx_(f"{S_}foot{i}", a+.12, b-.12, 3.22, 3.34, CL_-.08, CL_+.08, SS_, round=.05))
            n = 6; p = (b-a-.34)/(n-1)
            x, _, z = P((a+b)/2, 0, CL_)
            rp = lin(1, 1, n, 0, 0, r4(p)) if side else lin(n, 1, 1, r4(p), 0, 0)
            stone += [cyl(f"{S_}balusters{i}", R([x, 3.63, z]), .035, .62, SS_, repeat=dict(rp)), ball(f"{S_}bellies{i}", R([x, 3.54, z]), [.14, .24, .14], SS_, repeat=dict(rp)),
                      cyl(f"{S_}collars{i}", R([x, 3.79, z]), .055, .05, SS_, repeat=dict(rp))]
        # closing arches at the open end of the wing
        for tag, y0, sp, top in (("lo", Y0, Y0+H1, 3.06), ("hi", Y1, Y1+H2, 5.52)):
            vm = (-E+.35+CL_)/2; rr = (CL_-(-E+.35))/2-.13
            plas.append(grp(f"{S_}{tag}_end", [bx_("w", E-.26, E-.02, sp, top, -E+.2, CL_+.1, PLA), cy("cut", E-.14, sp, vm, rr, .8, PLA_D, along_v=False, mode="sub")]))
            stone.append(grp(f"{S_}{tag}_endarch", [cy("o", E-.14, sp, vm, rr+.10, .30, SS_, along_v=False), cy("i", E-.14, sp, vm, rr, .9, SSD_, along_v=False, mode="sub"), bx_("half", -9, 9, sp, sp+2, -9, 9, SS_, mode="intersect")]))
            stone.append(bx_(f"{S_}{tag}_pil", E-.30, E+.02, y0-.02, sp, -E+.3, -E+.52, SS_, round=.06))
            stone.append(bx_(f"{S_}{tag}_imp", E-.34, E+.05, sp-.10, sp+.03, -E+.3, -E+.56, SSL_, round=.1))
        # back wall with its dado, doors inside and windows outside
        wall = [bx_("wall", -E, E, .1, 6.30 if not side else 6.30, -E, -E+.34, PLA)]
        for j, (u, y0, w, h) in enumerate(((-.85, Y0, .86, 1.75), (1.75, Y0, .86, 1.75), (-.85, 3.24, .80, 1.55), (1.75, 3.24, .80, 1.55))):
            wall.append(bx_(f"door{j}", u-w/2, u+w/2, y0, y0+h, -E+.22, -E+.6, "#6b5743", mode="sub"))
            wood.append(bx_(f"{S_}leaf{j}", u-w/2-.01, u+w/2+.01, y0-.02, y0+h+.01, -E+.17, -E+.25, WD))
            wood.append(grp(f"{S_}panel{j}", [bx_("p", u-w/4-.13, u-w/4+.13, y0+.18, y0+h*.45, -E+.23, -E+.28, WD_D, round=.1), bx_("q", u-w/4-.13, u-w/4+.13, y0+h*.55, y0+h-.16, -E+.23, -E+.28, WD_D, round=.1),
                                              bx_("p2", u+w/4-.13, u+w/4+.13, y0+.18, y0+h*.45, -E+.23, -E+.28, WD_D, round=.1), bx_("q2", u+w/4-.13, u+w/4+.13, y0+h*.55, y0+h-.16, -E+.23, -E+.28, WD_D, round=.1)]))
            stone.append(bx_(f"{S_}lintel{j}", u-w/2-.12, u+w/2+.12, y0+h, y0+h+.15, -E+.26, -E+.41, SSL_, round=.1))
        for j, (u, y0) in enumerate(((-2.0, 1.2), (.3, 1.2), (2.4, 1.2), (-2.0, 4.0), (.3, 4.0), (2.4, 4.0))):
            wall.append(bx_(f"win{j}", u-.32, u+.32, y0, y0+.95, -E-.3, -E+.16, "#6b5743", mode="sub"))
            wood.append(bx_(f"{S_}shut{j}", u-.33, u+.33, y0-.01, y0+.96, -E+.11, -E+.18, WD_D))
            wood.append(bx_(f"{S_}mull{j}", u-.03, u+.03, y0, y0+.95, -E+.06, -E+.14, WD_L))
            stone.append(bx_(f"{S_}sill{j}", u-.45, u+.45, y0-.12, y0+.01, -E-.09, -E+.1, SSL_, round=.12))
            stone.append(bx_(f"{S_}head{j}", u-.43, u+.43, y0+.95, y0+1.09, -E-.05, -E+.1, SS_, round=.1))
        plas.append(grp(f"{S_}wall", wall))
        stone.append(bx_(f"{S_}plinth", -E-.05, E+.03, .1, .60, -E-.06, -E+.04, SSD_, round=.04))
        stone.append(bx_(f"{S_}belt", -E-.04, E+.02, 3.06, 3.22, -E-.07, -E+.1, SS_, round=.08))
        stone.append(bx_(f"{S_}quoin", E-.24, E+.04, .1, 6.30, -E-.04, -E+.38, SS_, round=.04))
        stone.append(grp(f"{S_}qj", [bx_("j", E-.3, E+.1, .9, .925, -E-.2, -E+.6, SSD_)], mode="sub", repeat=lin(1, 8, 1, 0, .62, 0)) if False else bx_(f"{S_}qcap", E-.3, E+.08, 6.26, 6.40, -E-.08, -E+.42, SSL_, round=.1))
        dado = [bx_(f"d0", -E+.33, E-.28, .18, .85, -E+.33, -E+.36, OCH), bx_("d1", -E+.33, E-.28, 3.24, 3.80, -E+.33, -E+.36, OCH)]
        dado += [grp("dcut", [bx_(f"dc{j}", u-w/2-.02, u+w/2+.02, y0-.1, y0+2, -9, 9, OCH) for j, (u, y0, w) in enumerate(((-.85, .18, .86), (1.75, .18, .86), (-.85, 3.24, .80), (1.75, 3.24, .80)))], mode="sub")]
        plas.append(grp(f"{S_}dado", dado))
        # tiled roof falling to the court, mitred against the other wing
        va, vb, ya, yb = -E-.12, CL_+.45, 6.55, 5.58
        ang = math.degrees(math.atan2(ya-yb, vb-va)); sl = math.hypot(ya-yb, vb-va)
        mid = P(0, (ya+yb)/2, (va+vb)/2); rot = [0, 0, r4(-ang)] if side else [r4(ang), 0, 0]
        n = round((2*E+.1)/.26); p = (2*E+.1)/n
        def rows(nm, y, r, c, off=0.0, m=n):
            q = cyl(nm, R(P(off, y, 0)), r, r4(sl), c, axis="x" if side else "z")
            q["repeat"] = lin(1, 1, m, 0, 0, r4(p)) if side else lin(m, 1, 1, r4(p), 0, 0)   # on the shape: much faster than a repeated group
            return q
        slab = [box("bed", [0, 0, 0], R(P(2*E+.16, .10, sl)), TC_D), rows("barrel", .06, .085, TC),
                box("course", R(P(0, .13, 0)), R(P(2*E+.3, .06, .022)), TC_D, mode="sub", repeat=lin(3 if side else 1, 1, 1 if side else 3, .55 if side else 0, 0, 0 if side else .55))]
        mitre = turn("mitre", 45, [B("h", -12, 0, 0, 12, -12, 12, TC)] if side else [B("h", 0, 12, 0, 12, -12, 12, TC)], mode="intersect")
        tile.append(grp(f"{S_}roof", [grp("slope", slab, at=R(mid), rotate=rot), mitre]))
        x0, _, z0 = P(0, 0, va+.06)
        tile.append(grp(f"{S_}ridge", [cyl("r", R(P(.05 if not side else .05, ya+.08, va+.06)), .12, r4(2*E+.1), TC_L, axis="z" if side else "x", round=.1)]))
        # timber under the eaves and the gable at the open end
        g = [bx_("g", E-.24, E-.04, 5.40, 6.6, -E+.2, CL_+.2, PLA)]
        cut = box("over", R(P(E-.14, (ya+yb)/2+.5, (va+vb)/2)), R(P(2, 1.0, sl+1)), PLA, rotate=rot, mode="sub")
        plas.append(grp(f"{S_}gable", g+[cut]))
        wood.append(bx_(f"{S_}plate", CL_-.1, E+.05, 5.62, 5.76, CL_-.12, CL_+.12, WD_D))
    tile.append(grp("valley", [rod("v", (-E-.05, 6.62, -E-.05), (CL_+.45, 5.68, CL_+.45), .11, TC_L)]))
    about = ("Mass: the corner of a two-storey cloister: two plastered back walls at right angles on a paved floor, each fronted by a gallery of three round arches on turned stone columns, one over the other. "
             "Stone arch rings and cornices, turned balusters upstairs, panelled doors inside and shuttered windows outside, clay barrel tile roofs mitred at the corner and falling to the court.")
    return about, tags("cloister", ["cloister corner", "courtyard arcade", "colonial patio", "monastery gallery", "mission courtyard"], "ground",
                       {"Stone": M("limestone"), "Plaster": M("plaster", finish=["whitewashed"]), "Tile": M("roof_tile"), "Wood": M("oak")}, setting=["town", "temple"]), \
        [L("Stone", stone, .85), L("Plaster", plas, .92), L("Tile", tile, .75), L("Wood", wood, .7)]

# ================================================================ 9 corner house with a round balcony
BRK, BRK_J = "#a8654a", "#7d4a38"
@design("architecture/buildings/house_corner_balcony")
def house_corner_balcony():
    W, EY, AY = 3.0, 6.0, 7.45
    CH = 4.2          # chamfer: x + z <= CH
    R2 = math.sqrt(2)
    dc = CH/R2        # distance of the chamfer face from the axis
    def chamfered(n, h, y0, y1, ch, col, **k):
        return grp(n, [B("b", -h, h, y0, y1, -h, h, col), turn("ch", 45, [B("c", -6, 6, y0-1, y1+1, ch/R2, ch/R2+6, col)], mode="sub")], **k)
    def onf(n, a, d, kids, **k):
        """Parts on a face turned a degrees whose plane is at distance d: local x along the face, z out from it."""
        return turn(n, a, [grp("f", kids, at=[0, 0, r4(d)])], **k)
    plas, brick, wood, stone, tile = [], [], [], [], []
    body = chamfered("body", W, .10, EY, CH, PLA)["children"]
    dado = chamfered("dado", W+.035, .10, 1.00, CH+.05, BRK)["children"]
    dado += [grp("courses", [chamfered("line", W+.3, y-.011, y+.011, CH+.45, BRK_J) if False else grp(f"l{j}", [chamfered("o", W+.2, y-.011, y+.011, CH+.3, BRK_J), chamfered("i", W+.012, y-.1, y+.1, CH+.018, BRK_J, mode="sub")]) for j, y in enumerate((.34, .56, .78))], mode="sub")]
    # ---- openings
    def opening(n, a, d, u, y0, w, h, door=False, arch=False):
        """Recess in the body (and dado), panelled leaves or a barred casement, a timber lintel and a stone sill."""
        cut = [B("o", u-w/2, u+w/2, y0, y0+h, -.20, .5, "#5e4a38")]
        if arch: cut.append(cyl("t", R([u, y0+h, .15]), w/2, .70, "#5e4a38", axis="z"))
        c = onf(n+"c", a, d, cut, mode="sub"); body.append(c)
        if y0 < 1.0: dado.append(onf(n+"d", a, d, cut, mode="sub"))
        lf = [B("leaf", u-w/2-.02, u+w/2+.02, y0-.02, y0+h+.02, -.24, -.14, WD_D if not door else WD)]
        if arch: lf.append(cyl("top", R([u, y0+h, -.19]), r4(w/2+.02), .10, WD, axis="z"))
        lf.append(B("mid", u-.022, u+.022, y0, y0+h+(w/2 if arch else 0)-.02, -.15, -.11, WD_D))
        for s_ in (-1, 1):
            cx = u+s_*w/4
            if door:
                for j, (a_, b_) in enumerate(((.08, .45), (.55, .93))):
                    lf.append(B(f"p{s_}{j}", cx-w/4+.09, cx+w/4-.07, y0+h*a_, y0+h*b_, -.15, -.10, WD_L, round=.15))
            else:
                lf += [B(f"v{s_}", cx-.02, cx+.02, y0, y0+h, -.15, -.10, WD_L), B(f"h{s_}", cx-w/4, cx+w/4, y0+h*.36, y0+h*.36+.04, -.15, -.10, WD_L), B(f"i{s_}", cx-w/4, cx+w/4, y0+h*.68, y0+h*.68+.04, -.15, -.10, WD_L)]
        fr = [B("j", u+w/2-.04, u+w/2+.11, y0, y0+h, -.10, .07, WD_D), B("j2", u-w/2-.11, u-w/2+.04, y0, y0+h, -.10, .07, WD_D)]
        if not arch: fr.append(B("lintel", u-w/2-.2, u+w/2+.2, y0+h-.02, y0+h+.17, -.10, .11, WD_D, round=.08))
        wood.append(onf(n+"w", a, d, lf+([] if arch else fr)))
        if not door: stone.append(onf(n+"s", a, d, [B("sill", u-w/2-.18, u+w/2+.18, y0-.12, y0+.01, -.1, .15, SSL_, round=.15)]))
    def balcony(n, a, d, u, y):
        k = [B("floor", u-.85, u+.85, y-.16, y, -.1, .62, WD), B("edge", u-.90, u+.90, y-.08, y+.02, -.05, .68, WD_D, round=.1),
             B("rail", u-.90, u+.90, y+.88, y+.99, .55, .67, WD_D, round=.2),
             box("bal", R([u, y+.45, .61]), [.055, .90, .055], WD, repeat=lin(9, 1, 1, .20, 0, 0)),
             grp("rsides", [B("rail_s", u+.79, u+.90, y+.88, y+.99, -.05, .62, WD_D, round=.2), box("bal_s", R([u+.845, y+.45, .30]), [.055, .90, .055], WD, repeat=lin(1, 1, 3, 0, 0, .19))]),
             box("rail_l", R([u-.845, y+.935, .28]), [.11, .11, .68], WD_D, round=.2), box("bal_l", R([u-.845, y+.45, .30]), [.055, .90, .055], WD, repeat=lin(1, 1, 3, 0, 0, .19)),
             grp("corbels", [B("top", -.07, .07, y-.30, y-.14, -.1, .52, WD_D), B("low", -.07, .07, y-.48, y-.28, -.1, .27, WD_D, round=.2)], at=[r4(u), 0, 0], repeat=lin(3, 1, 1, .66, 0, 0))]
        wood.append(onf(n, a, d, k))
    # front face (+z) and right face (+x) mirror each other
    for tag, a, m in (("f", 0, 1), ("r", 90, -1)):
        opening(f"{tag}door", a, W, -2.15*m, .10, .95, 2.15, door=True)
        opening(f"{tag}win", a, W, -.25*m, 1.20, .78, 1.05)
        opening(f"{tag}up", a, W, -1.35*m, 3.55, .96, 1.85, door=True)
        balcony(f"{tag}balc", a, W, -1.35*m, 3.55)
    for tag, a in (("b", 180), ("l", 270)):
        for j, u in enumerate((-1.5, 1.5)):
            opening(f"{tag}lo{j}", a, W, u, 1.20, .80, 1.05)
            opening(f"{tag}hi{j}", a, W, u, 4.05, .80, 1.15)
    # ---- the corner: arched door below, door to the round balcony above
    opening("cdoor", 45, dc, 0, .10, 1.20, 1.85, door=True, arch=True)
    opening("cup", 45, dc, 0, 3.55, 1.05, 1.90, door=True)
    stone.append(onf("portal", 45, dc, [
        B("pil_r", .62, .84, .10, 1.95, -.1, .14, SSL_, round=.08), B("pil_l", -.84, -.62, .10, 1.95, -.1, .14, SSL_, round=.08),
        B("cap_r", .58, .88, 1.88, 2.03, -.1, .18, SS_, round=.1), B("cap_l", -.88, -.58, 1.88, 2.03, -.1, .18, SS_, round=.1),
        grp("arch", [cyl("o", [0, 1.95, 0], .84, .26, SSL_, axis="z"), cyl("i", [0, 1.95, 0], .61, 1, SSD_, axis="z", mode="sub"), B("half", -2, 2, 1.95, 4, -2, 2, SSL_, mode="intersect")]),
        B("key", -.11, .11, 2.50, 2.84, -.1, .19, SS_, round=.1), B("step", -.95, .95, .06, .17, 0, .48, SS_, round=.1)]))
    # round balcony
    Y = 3.55
    front = lambda nm, kids, **k: grp(nm, kids+[B("front", -3, 3, -1, 9, -.12, 3, WD, mode="intersect")], **k)
    half = lambda nm, y0, y1, r, col, **k: front(nm, [cyl("d", [0, r4((y0+y1)/2), 0], r, r4(y1-y0), col, **k)])
    ringh = lambda nm, y0, y1, ro, ri, col: front(nm, [cyl("o", [0, r4((y0+y1)/2), 0], ro, r4(y1-y0), col, round=.05), cyl("i", [0, r4((y0+y1)/2), 0], ri, r4(y1-y0+.3), col, mode="sub")])
    bc = [half("floor", Y-.14, Y, 1.55, WD), half("mould", Y-.30, Y-.12, 1.44, WD_D, round=.1), half("lip", Y-.05, Y+.03, 1.60, WD_D),
          half("under", Y-.48, Y-.28, 1.16, WD), half("under2", Y-.64, Y-.46, .80, WD_D),
          ringh("rail", Y+.90, Y+1.02, 1.56, 1.42, WD_D), ringh("kick", Y, Y+.09, 1.54, 1.44, WD_D),
          ringh("head", 5.14, 5.30, 1.54, 1.38, WD_D)]
    for i in range(13):
        t = -90+180*(i+.5)/13
        bc.append(cyl(f"bal{i}", R([1.49*sin(t), Y+.46, 1.49*cos(t)]), .035, .90, WD))
    for i, t in enumerate((-84, -38, 0, 38, 84)):
        if i != 2: bc.append(cyl(f"post{i}", R([1.46*sin(t), (Y+5.18)/2, 1.46*cos(t)]), .075, r4(5.18-Y), WD, round=.1))
    for i, t in enumerate((-62, 0, 62)):
        bc.append(turn(f"corbel{i}", t, [B("c1", -.08, .08, Y-.52, Y-.14, .2, 1.34, WD_D, round=.1), B("c2", -.08, .08, Y-.86, Y-.5, .1, .66, WD_D, round=.2)]))
    wood.append(onf("round_balcony", 45, dc, bc))
    # its own little tiled roof
    cone = [front("roof", [lathe("c", [0, 5.52, 0], [[1.76, -.26], [1.70, -.14], [.95, .12], [.25, .26]], TC_D)])]
    pitch = math.degrees(math.atan2(.56, 1.55))
    for i in range(13):
        t = -83+166*i/12
        cone.append(rod(f"rib{i}", (.2*sin(t), 5.81, .2*cos(t)), (1.78*sin(t), 5.29, 1.78*cos(t)), .085, TC if i % 2 else TC_L))
    tile.append(onf("balcony_roof", 45, dc, cone))
    # ---- hip roof with the corner taken off
    E, DC = W+.48, dc+.48
    slope_ = (AY-EY)/E
    pa = math.degrees(math.atan(slope_))
    def roofcut(n, a, d0):
        return turn(n, a, [face_cut("cut", EY, EY+d0*slope_, d0, 0, TC_D)], mode="sub")
    tile.append(grp("deck", [B("slab", -E, E, EY-.02, AY, -E, E, TC_D)]+[roofcut(f"s{a}", a, E) for a in (0, 90, 180, 270)]+[turn("sc", 45, [face_cut("cut", EY, EY+E*slope_, DC, DC-E, TC_D)], mode="sub")]))
    sl = E/math.cos(math.radians(pa))
    def rows(n, a, d0, width, lo, hi):
        """Barrel tiles up one face, kept to the sector between the azimuths lo..hi of its hips."""
        m = int(width/.29)
        run = E; mid = (d0-run/2); ym = EY+run/2*slope_
        q = cyl("t", [0, 0, 0], .085, r4(sl+.25), TC, axis="z")
        q["repeat"] = lin(m, 1, 1, .29, 0, 0)
        bars = turn(n+"f", a, [grp("tilt", [q], at=R([0, ym+.03, mid]), rotate=[r4(pa), 0, 0])])
        return grp(n, [bars, turn("lo", r4(lo), [B("h", 0, 9, 0, 12, -9, 9, TC)], mode="intersect"), turn("hi", r4(hi), [B("h", -9, 0, 0, 12, -9, 9, TC)], mode="intersect")])
    hx = DC*R2-E          # where the chamfer eave meets the front eave
    az = math.degrees(math.atan2(hx, E))
    tile += [rows("rows_front", 0, E, 7.2, -45, az), rows("rows_right", 90, E, 7.2, 90-az, 135), rows("rows_back", 180, E, 7.2, 135, 225), rows("rows_left", 270, E, 7.2, 225, 315),
             rows("rows_corner", 45, DC, 4.0, az, 90-az)]
    apex = (0, AY+.06, 0)
    for i, (x, z) in enumerate(((-E, -E), (E, -E), (-E, E), (hx, E), (E, hx))):
        tile.append(rod(f"hip{i}", apex, (x, EY+.09, z), .13, TC_L))
    tile.append(ball("apex", [0, AY+.08, 0], [.42, .34, .42], TC_L))
    wood.append(chamfered("eaves", W+.30, EY-.14, EY, CH+.42, WD_D))
    stone.append(chamfered("belt", W+.07, 3.34, 3.46, CH+.10, SS_))
    pave = chamfered("pavement", W+.75, 0, .12, CH+1.15, SS_)
    pave["children"] += [grp("joints", [box("jx", [0, .12, 0], [2*W+2, .06, .028], SSD_, repeat=lin(1, 1, 9, 0, 0, .82)), box("jz", [0, .12, 0], [.028, .06, 2*W+2], SSD_, repeat=lin(9, 1, 1, .82, 0, 0))], mode="sub")]
    stone.append(pave)
    plas.append(grp("walls", body)); brick.append(grp("dado_walls", dado))
    about = ("Mass: a two-storey plastered house with its front corner cut off, on a paved kerb, with a brick foot band and a low hip roof of barrel tiles. The corner: a double door in a stone arch below, "
             "and above it a half-round timber balcony on corbels with posts, balusters and its own tiled hood. The two street faces mirror each other: doors, windows and small railed balconies; windows at the back.")
    return about, tags("house", ["corner house", "colonial house", "balcony house", "town house", "tavern"], "ground",
                       {"Plaster": M("plaster", condition=["weathered"]), "Brick": M("brick"), "Wood": M("oak"), "Stone": M("limestone"), "Tile": M("roof_tile")}, **TOWN), \
        [L("Plaster", plas, .92), L("Brick", brick, .9), L("Wood", wood, .68), L("Stone", stone, .85), L("Tile", tile, .75)]

# ================================================================ 10 bastion with a sentry box
@design("architecture/buildings/fort_corner_sentry")
def fort_corner_sentry():
    rng = random.Random(17)
    h0, h1, H = 3.0, 2.55, 3.55      # half width at the foot, at the cordon, height of the battered wall
    half = lambda y: h0+(h1-h0)*y/H
    FT = ["#aaa28f", "#9b9482", "#b6ad99", "#a59a85", "#938c7c"]
    FJ = "#544e42"
    body = [talud("batter", h0, h0, 0, H, h0-h1, "#a59d8a")]
    ys = [0, .50, .96, 1.40, 1.80, 2.19, 2.55, 2.90, 3.23, H]
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        m = (a+b)/2; hm = half(m)
        if j: body.append(beds(f"bed{j}", half(a), half(a), [a], FJ, w=.028, d=.04))
        for tag, az in (("f", 0), ("s", 90)):
            x = -hm+(.30 if j % 2 else .55); xs = []
            while x < hm-.25:
                xs.append(x); x += rng.uniform(.5, .82)
            body.append(turn(f"heads{j}{tag}", az, [grp("h", [box("v", R([x, m, hm]), [.026, r4(b-a), .10], FJ, mirror="z") for x in xs], mode="sub")], mode="sub"))
    # a few stones standing a little proud, in other tones
    a_ = math.degrees(math.atan2(h0-h1, H))
    proud = []
    for i in range(22):
        j = rng.randrange(0, 8); a, b = ys[j], ys[j+1]; m = (a+b)/2; hm = half(m)
        x = rng.uniform(-hm+.45, hm-.45); w = rng.uniform(.34, .6); az = (0, 90, 180, 270)[i % 4]
        if az in (0, 90) and 1.3 < m < 2.7 and abs(x) < .8: continue
        proud.append(turn(f"stone{i}", az, [box("s", R([x, m, hm-.045]), R([w, b-a-.06, .12]), rng.choice(FT), rotate=[r4(-a_), 0, 0], round=.2)]))
    # embrasures: splayed stone surrounds with a dark recess
    emb_cut, frames = [], []
    for i, az in enumerate((0, 90, 180, 270)):
        y = 2.05; d = half(y)
        emb_cut.append(turn(f"emb{i}", az, [B("o", -.25, .25, y-.30, y+.30, d-.42, d+.6, "#423b30")], mode="sub"))
        frames.append(turn(f"frame{i}", az, [B("lintel", -.50, .50, y+.29, y+.55, half(y+.42)-.20, half(y+.42)+.09, "#bcb39e", round=.1),
                                            B("sill", -.48, .48, y-.50, y-.28, half(y-.39)-.20, half(y-.39)+.12, "#bcb39e", round=.1),
                                            B("jr", .24, .45, y-.3, y+.3, d-.20, d+.05, "#aea590", round=.08), B("jl", -.45, -.24, y-.3, y+.3, d-.20, d+.05, "#aea590", round=.08)]))
    cordon = [B("cordon", -h1-.15, h1+.15, H-.04, H+.13, -h1-.15, h1+.15, "#bcb39e", round=.05), B("cordon2", -h1-.08, h1+.08, H-.14, H-.02, -h1-.08, h1+.08, "#a59d8a")]
    # parapet round a walled platform
    P0, P1 = H+.10, H+.62
    par = [grp("parapet", [B("o", -h1, h1, P0, P1, -h1, h1, "#a59d8a"), B("i", -h1+.48, h1-.48, P0+.08, P1+1, -h1+.48, h1-.48, "#8f8877", mode="sub"),
                           box("vx", R([0, (P0+P1)/2, h1]), [.024, P1-P0, .08], FJ, repeat=lin(7, 1, 1, .72, 0, 0), mirror="z", mode="sub"),
                           box("vz", R([h1, (P0+P1)/2, 0]), [.08, P1-P0, .024], FJ, repeat=lin(1, 1, 7, 0, 0, .72), mirror="x", mode="sub")]),
           B("deck", -h1+.4, h1-.4, H, P0+.09, -h1+.4, h1-.4, "#8f8877")]
    def merlon(x, z, i, w=.56, d=.50):
        return grp(f"merlon{i}", [B("m", -w/2, w/2, P1-.03, P1+.50, -d/2, d/2, FT[i % 5], round=.09), B("c", -w/2-.04, w/2+.04, P1+.44, P1+.60, -d/2-.04, d/2+.04, "#bcb39e", round=.15)], at=R([x, 0, z]))
    c = h1-.25
    spots = [(-c, -c), (0, -c), (-1.15, -c), (1.15, -c), (c, -c), (-c, c), (-c, 0), (-c, -1.15), (-c, 1.15), (c, -1.15), (c, 0), (-1.15, c), (0, c), (c, .95), (.95, c)]
    for i, (x, z) in enumerate(spots):
        side = abs(abs(x)-c) < .01 and abs(z) < c-.1
        par.append(merlon(x, z, i, .50 if side else .60, .60 if side else .50))
    # the sentry box, corbelled out over the front right corner
    sx = sz = h1-.02
    SC, SD, SL_ = "#b3aa96", "#8f8776", "#c6bda8"
    def disc_(n, y0, y1, r, col=SL_, rd=.12): return cyl(n, R([0, (y0+y1)/2, 0]), r, r4(y1-y0), col, round=rd)
    sentry = [lathe("corbel", [0, 3.10, 0], [[0, -.82], [.14, -.72], [.17, -.55], [.34, -.44], [.36, -.28], [.56, -.14], [.60, .06], [.76, .18], [.77, .36]], SC),
              disc_("ring0", 3.40, 3.55, .88), disc_("ring1", 3.55, 3.66, .80, SD),
              cyl("drum", [0, 4.48, 0], .68, 1.75, SC),
              disc_("impost", 4.92, 5.02, .73, SD), disc_("eave", 5.30, 5.45, .86), disc_("eave2", 5.43, 5.53, .77, SD),
              lathe("dome", [0, 5.88, 0], [[.73, -.40], [.71, -.24], [.63, -.06], [.49, .11], [.30, .23], [.12, .30], [0, .32]], SC),
              disc_("neck", 6.16, 6.28, .17), ball("knob", [0, 6.37, 0], .24, SL_), ball("tip", [0, 6.53, 0], [.11, .18, .11], SL_)]
    for i, az in enumerate((45, -30, 120)):
        sentry += [turn(f"window{i}", az, [B("o", -.13, .13, 4.36, 4.74, .42, 1.0, "#423b30"), cyl("t", [0, 4.74, .71], .13, .58, "#423b30", axis="z")], mode="sub"),
                   turn(f"wframe{i}", az, [B("sill", -.22, .22, 4.25, 4.37, .55, .77, SL_, round=.2),
                                           grp("arch", [cyl("o", [0, 4.74, .69], .21, .09, SL_, axis="z"), cyl("i", [0, 4.74, .69], .13, 1, SD, axis="z", mode="sub"), B("half", -1, 1, 4.74, 6, 0, 2, SL_, mode="intersect")])])]
    sentry.append(grp("joints", [grp(f"j{j}", [cyl("o", [0, y, 0], .75, .022, FJ), cyl("i", [0, y, 0], .655, .2, FJ, mode="sub")]) for j, y in enumerate((4.02, 4.46))], mode="sub"))
    box_ = grp("sentry", sentry, at=R([sx, 0, sz]))
    about = ("Mass: a square bastion with battered walls of coursed stone under a round cordon moulding and a crenellated parapet round its platform, one embrasure with sill and lintel in each face. "
             "The front right corner carries a round sentry box on a moulded corbel, with three little arched windows, a cornice, a stone dome and a ball finial.")
    return about, tags("bastion", ["fort bastion", "sentry box", "garita", "fortress corner", "colonial fort"], "ground", {"Stone": M("limestone", condition=["weathered"])}, setting=["town", "ruins"]), \
        [L("Stone", [grp("wall", body+emb_cut)]+proud+frames+cordon+par+[box_], .9)]

# ================================================================ 7b intihuatana, second candidate: hewn planes
@design("props/monuments/stone_sun_hitching_hewn")
def stone_sun_hitching_hewn():
    C, CD = "#aeab9f", "#a19e93"
    K = .92
    def plane(n, az, el, d, c, blend=.016):
        """Keeps what lies inside the plane whose outward normal points to azimuth az (0 front, 90 right) and elevation el, d from the group's origin."""
        S_ = 4.0; d *= K
        q = box("cut", R([0, (d+S_/2)*sin(el), (d+S_/2)*cos(el)]), [S_+1, S_+1, S_], c, rotate=[r4(-el), 0, 0], blend=blend)
        return turn(n, az, [q], mode="sub", blend=blend)
    def hewn(n, at, reach, top, faces, c=C, y0=-.12):
        """A convex block: faces = (azimuth, lean, distance at the foot); top = (height, azimuth, tilt)."""
        h, taz, tilt = top
        k = [box("block", R([0, K*(y0+h+.2)/2, 0]), R([2*reach, K*(h+.2-y0), 2*reach]), c)]
        k += [plane(f"face{i}", az, el, d*cos(el), c) for i, (az, el, d) in enumerate(faces)]
        a = 90-tilt
        k.append(plane("top", taz, a, h*sin(a), c))
        return grp(n, k, at=R([K*at[0], 0, K*at[1]]))
    mass = [
        # the foot: an irregular spreading shelf of bedrock
        hewn("foot", (0, 0), 1.2, (.24, 25, 3), [(3, 20, .80), (47, 26, 1.02), (94, 17, .97), (143, 24, 1.00), (184, 14, .76), (233, 21, 1.01), (268, 28, .98), (318, 33, 1.00)], CD),
        # long low ledge along the front left
        hewn("ledge", (-.34, .08), .8, (.45, 300, 4), [(352, 12, .57), (88, 8, .50), (180, 6, .55), (262, 18, .53), (310, 22, .66)]),
        # the upper mass the post is left standing on
        hewn("body", (-.04, -.18), 1.0, (.93, 75, 3), [(356, 17, .50), (41, 20, .84), (97, 13, .70), (152, 19, .76), (187, 9, .50), (229, 17, .78), (274, 21, .67), (325, 24, .74)]),
        # a lower platform left on the back
        hewn("back_shelf", (-.22, -.44), .8, (.53, 250, 3), [(178, 16, .42), (222, 20, .50), (268, 22, .66), (140, 12, .42), (0, 0, .3), (88, 14, .40)]),
        # steps climbing the front right, each of another height and angle
        hewn("step1", (.45, .24), .6, (.37, 110, 3), [(9, 14, .43), (98, 19, .42), (186, 0, .4), (276, 3, .40), (52, 20, .54)]),
        hewn("step2", (.47, .08), .6, (.56, 20, 2), [(2, 9, .37), (93, 16, .35), (182, 0, .4), (272, 4, .28)]),
        hewn("shoulder", (.50, -.30), .6, (.72, 90, 6), [(354, 8, .34), (86, 17, .34), (172, 14, .36), (270, 0, .3), (128, 18, .40)])]
    # two hewn platforms sunk into the upper corners, open to the sides
    def seat(n, x0, x1, y0, z0, z1, yaw, pitch, roll):
        return grp(n, [box("cut", R([K*(x0+x1)/2, K*(y0+.3), K*(z0+z1)/2]), R([K*(x1-x0), K*.6, K*(z1-z0)]), C, rotate=[pitch, yaw, roll] if False else [pitch, 0, roll], blend=.016)], mode="sub", blend=.016)
    seats = [seat("seat_right", .06, .98, .70, -.04, .9, 0, 2, -3), seat("seat_left", -1.0, -.34, .73, -.14, .7, 0, -2, 4),
             seat("seat_back", .22, 1.0, .54, -1.1, -.55, 0, -3, 2)]
    post = hewn("post", (-.09, -.23), .5, (1.49, 40, 7), [(4, 4.5, .28), (97, 7, .31), (183, 6, .255), (271, 3.5, .265)], y0=.62)
    post["rotate"] = [0, 11, 0]
    floor = box("flat", [0, -.5, 0], [4, 1.0, 4], CD, mode="sub")
    stone = grp("stone", [grp("mass", mass, blend=.012)]+seats+[grp("standing", [post], blend=.014), floor])
    about = ("Mass: one block of granite hewn from the bedrock: a spreading irregular foot, a long low ledge on the front left, three steps of unlike height climbing the front right, a faceted upper mass with a platform sunk into two of its corners, "
             "and the upright post left standing on top, its four faces tapering unequally to a crisp tilted top. All faces flat tilted planes with small rounded edges.")
    return about, tags("sun_stone", ["intihuatana", "sun hitching post", "inca sundial", "carved rock altar", "ritual stone"], "ground", {"Stone": M("granite", condition=["weathered"])}, **RUINS), \
        [L("Stone", [stone], .92)]
TYPES["stone_sun_hitching_hewn"] = "latin_american/props/monuments/stone_sun_hitching"

def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh39/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
