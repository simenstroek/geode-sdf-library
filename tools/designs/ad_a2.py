"""Art Deco architecture, batch ad_a2: walls, doorways, windows, balcony, railing, steps, awning, fountain, floor, and three redos.
Shares the colours and ornament of ad_a1. Usage: python tools/designs/ad_a2.py [name ...]   one candidate per type, rewritten only when changed."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, ball, grp, lin, rad, L
from ad_p1 import poly, disc, zring, T, M, GOLD
from ad_p4 import bar, slab, LIME, LIME_D, BRZ, BRZ_D, ABRASS, ABRASS_D, TERRA, TERRA_D, IRON_D
from classical_kit import run, turned
from ad_a1 import chevrons, sunburst, clip, two_faced, frieze_frame, bronze_plate

GRAN, GRAN_L, GRAN_J = "#6a6c6e", "#8b8c8a", "#4d4f51"
IRON, CHROME, CHROME_D = "#565c5c", "#c3c8cc", "#8f969c"
GLASS, GLASS_W, GLASS_D, SASH = "#7c999f", "#e4e6da", "#647f84", "#4a4b4c"
MARB, MARB_K, MARB_T = "#e6e3dc", "#44464a", "#c2a878"
D, MARK = {}, " (ad_a2)"


def design(path):
    def reg(f):
        D[path.split("/")[-1]] = (path, f); return f
    return reg


def r5(v):
    return [round(q, 5) for q in v]


# layer name (before "_") -> material, roughness, metallic
MATS = {"Limestone": (M("limestone", "carved"), .85, 0), "Granite": (M("granite", "polished"), .3, 0), "Bronze": (M("bronze", hollow=True), .4, .8),
        "Brass": (M("brass", "gilded", hollow=True), .3, .9), "Terracotta": (M("terracotta"), .8, 0), "Iron": (M("wrought_iron", "painted"), .5, .7),
        "Chrome": (M("stainless_steel", "polished", hollow=True), .2, 1), "Glass": (M("clear_glass"), .1, 0), "Wood": (M("lumber", "painted"), .6, 0),
        "Canvas": (M("canvas", "painted"), .9, 0), "Marble": (M("marble", "polished"), .2, 0)}


def done(about, is_, aka, layers, mount="wall", setting=("town",), style=("streamline",), mats=None, **k):
    m = {n: (mats or {}).get(n) or MATS[n.split("_")[0]] for n, _ in layers}
    return about, T(is_, aka, {n: m[n][0] for n, _ in layers}, mount=mount, setting=setting, style=list(style), **k), [L(n, s, m[n][1], m[n][2]) for n, s in layers]


def wall_sockets(w=3.0):
    return {"left": {"joins": "wall", "at": [-w/2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [w/2, 0, 0], "dir": [1, 0, 0]}}


def cut(shape, y, w, h):
    return {"shape": shape, "at": [0, round(y, 4), 0], "size": [round(w, 4), round(h, 4)]}


def frame(n, hw, y0, y1, t, z, c, open_foot=False, **k):
    """Rectangular ring: outer half width hw, y0..y1, members t wide, depth +-z. open_foot: a U standing on y0."""
    lo = y0-.1 if open_foot else y0+t
    return grp(n, [slab("o", 2*hw, y0, y1, -z, z, c), slab("i", 2*(hw-t), lo, y1-t, -z-.2, z+.2, c, mode="sub")], **k)


def seam(n, at, size, c, b=.012, **k):
    return box(n, r5(at), r5(size), c, mode="seam", blend=b, **k)


# ---------------------------------------------------------------- the three redos
def stroke(n, pts, c, **k):
    return {"name": n, "points": [r5(p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}


@design("architecture/walls/frieze_wave")
def frieze_wave():
    W, H, c, P, R, z = 1.5, .66, LIME, .5, .19, .2
    y0, y1 = .09, .57; cy = (y0+y1)/2
    st = frieze_frame(W, H, c, lo=y0, hi=H-y1)

    def wave(n, dr, r0, r1, rc, zz, turns=1.55, k0=0):
        """One wave whose curl is centred on x = 0: the back leaves the foot of the curl before, sweeps up and winds in. dr: offset outward."""
        pts = []
        for i in range(k0, 11):                       # the back: a cosine sweep from the previous trough to the crest
            t = i/10; x = -P+P*t; y = cy-(R+dr*.2)*math.cos(math.pi*t)+dr*math.sin(math.pi*t/2)**2*.8
            pts.append((x, y, zz, r0+(r1-r0)*t))
        steps = round(turns*10)
        for i in range(1, steps+1):                   # the curl, clockwise from the top
            a = math.pi/2-i*2*math.pi/10; q = (R+dr)*(.24**(i/steps))
            pts.append((q*math.cos(a), cy+q*math.sin(a), zz, r1+(rc-r1)*(i/steps)**.8))
        return stroke(n, pts, c)

    unit = [wave("crest", 0, .022, .046, .018, z),
            # a second, finer line following under the back and curling inside
            stroke("echo", [(-P+.16, cy-R-.004, z, .012), (-P+.27, cy-R+.04, z, .022), (-.2, cy+.0, z, .022), (-.155, cy+.06, z, .019), (-.11, cy+.095, z, .01)], c),
            stroke("foam", [(.06, cy-R-.005, z, .02), (.15, cy-R+.012, z, .022), (.21, cy-R+.07, z, .016), (.235, cy-R+.13, z, .008)], c),
            stroke("drop", [(-.25, cy+R+.005, z, .01), (-.19, cy+R-.035, z, .026), (-.135, cy+R-.035, z, .012)], c),
            ball("heart", [.012, cy-.004, z+.008], [.085, .085, .08], c)]
    st.append(two_faced("waves", [grp("run", unit, repeat=lin(round(W/P)+2, sx=P))], W, y0-.01, y1+.01, c))
    st.append(box("joint", [.25, H-.04, 0], [.008, .08, .7], LIME_D, mode="seam", blend=.008, mirror="x"))
    return done("Mass: a limestone band the depth of the walls with stepped fillets. Added, both faces: one running wave, each crest curling over and its back sweeping without a break into the next, a finer line under each back, small foam tails and drops between; three periods, cut square at 1.5 m.",
                "frieze", ["wave frieze", "scroll frieze", "running dog", "wall band", "stone trim"], [("Limestone", st)], style=("ornate",), setting=("town", "palace"))


@design("architecture/orders/capital_lotus")
def capital_lotus():
    c = LIME
    bell = [(.25, .12), (.255, .2), (.262, .33), (.28, .45), (.315, .56), (.365, .64), (.39, .675)]
    st = [cyl("neck", [0, .065, 0], .26, .13, c), {"name": "bell", "brush": "lathe", "at": [0, .4, 0], "profile": [[r, round(y-.4, 4)] for r, y in bell], "color": c, "blend": 0},
          box("abacus_low", [0, .685, 0], [.84, .03, .84], c), box("abacus", [0, .745, 0], [.94, .095, .94], c, round=.02)]

    def petal(n, h, w, y, r, lean, angles):
        kids = [ball("body", [0, h*.42, 0], [w, h*.86, .07], c),
                ball("upper", [0, h*.69, .012], [w*.84, h*.56, .06], c, rotate=[11, 0, 0], blend=.03),
                ball("tip", [0, h*.93, .043], [w*.26, h*.24, .038], c, rotate=[30, 0, 0], blend=.035),
                ball("curl", [0, h*1.0, .082], [w*.11, .03, .055], c, blend=.028),
                ball("crease", [0, h*.50, .042], [w*.11, h*.76, .05], c, mode="sub", blend=.018)]
        one = grp("petal", kids, at=[0, y, r], rotate=[lean, 0, 0])
        # one quarter drawn and mirrored: far cheaper to render than a ring of eight
        return grp(n, [grp(f"q{a}", [one], rotate=[0, a, 0]) for a in angles], mirror="xz")
    st += [petal("tall", .525, .275, .15, .258, 7, (22.5, 67.5)), petal("low", .28, .215, .14, .305, 3, (0, 45, 90))]
    br = [turned("astragal", [("f", .02, .275), ("r", .06, .31), ("f", .02, .28)], GOLD, at=(0, .11, 0))]
    return done("Mass: a round neck of the column's radius (.26), a flaring bell and a thick square abacus. Added: a gilt astragal, eight broad tall lotus petals with a soft centre crease and curled tips, a row of eight shorter ones standing between them.",
                "capital", ["lotus capital", "column capital", "column top", "leaf capital"], [("Limestone", st), ("Brass", br)], mount="surface", style=("ornate",), setting=("town", "palace"))


@design("architecture/reliefs/panel_speed")
def panel_speed():
    W, H, c, hi = 1.4, .82, BRZ, "#ad8a4e"
    st = bronze_plate(W, H)
    # speed bands: long parallel bars behind the bird, the outer two bending round its head into one ring
    for i, (y, x0, x1) in enumerate(((.69, -.36, .3), (.605, -.52, .3), (.49, -.62, .1), (.41, -.57, .1), (.33, -.62, .1), (.215, -.52, .3), (.13, -.36, .3))):
        st.append(slab(f"band{i}", x1-x0, y-.02, y+.02, .03, .082, c, x=(x0+x1)/2, round=.4))
    st.append(grp("ring", [disc("o", [.29, .41, .055], .3, .054, c), disc("i", [.29, .41, .055], .26, .3, c, mode="sub"),
                           box("right", [.49, .41, .055], [.4, .7, .3], c, mode="intersect")]))

    def blade(n, a, b, w, z, d=.07):
        """Smooth pointed blade from a to b."""
        dx, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dy)
        return ball(n, r5([(a[0]+b[0])/2, (a[1]+b[1])/2, z]), r5([ln, w, d]), hi, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)])
    body = [ball("body", [.12, .375, .095], [.5, .185, .17], hi),
            ball("breast", [.23, .38, .095], [.24, .18, .17], hi, blend=.05),
            ball("head", [.385, .44, .1], [.155, .13, .14], hi, blend=.05),
            stroke("beak", [(.43, .445, .115, .045), (.5, .437, .115, .026), (.555, .425, .112, .013), (.595, .405, .11, .008)], hi),
            ball("socket", [.405, .462, .168], [.05, .042, .04], BRZ_D, mode="sub"), ball("eye", [.405, .462, .152], [.028, .028, .03], hi),
            stroke("mouth", [(.44, .428, .162, .006), (.51, .422, .145, .006), (.57, .412, .125, .005)], BRZ_D, mode="sub")]
    st.append(grp("bird", body))
    # the wing swept up and back: three broad blades melted into one smooth wing, long grooves between its feathers
    def blade_(n, x1, y1, w):
        dx, dy = x1-.24, y1-.385; ln = math.hypot(dx, dy)
        return ball(n, r5([(.24+x1)/2, (.385+y1)/2, .12]), r5([ln, w, .09]), hi, rotate=[0, 0, round(math.degrees(math.atan2(dy, dx)), 2)], blend=.025)
    st.append(grp("wing", [blade_("w1", -.4, .725, .15), blade_("w2", -.45, .6, .12), blade_("w3", -.36, .485, .11),
                           stroke("q1", [(.02, .474, .166, .006), (-.16, .573, .164, .009), (-.36, .668, .15, .006)], BRZ_D, mode="sub"),
                           stroke("q2", [(-.02, .42, .166, .006), (-.17, .48, .164, .009), (-.36, .546, .15, .006)], BRZ_D, mode="sub")]))
    st.append(grp("tail", [blade("t1", (.0, .37), (-.42, .29), .08, .095), blade("t2", (.0, .36), (-.34, .215), .065, .092)]))
    return done("Mass: a framed bronze plate. Added, well raised: a smooth streamlined bird flying right with a round head, hooked beak, eye and three long swept wing blades, a forked tail, long parallel speed bands behind it and a half ring sweeping round its head.",
                "relief", ["speed panel", "streamline plaque", "bronze plaque", "bird relief", "wall panel"], [("Bronze", st)], setting=("town", "office"), depicts="bird")


# ---------------------------------------------------------------- walls
W, HW = 3.0, 3.5


def inwall(n, kids, y0=-.1, y1=HW+.1, **k):
    return grp(n, [*kids, clip("ends", W, y0, y1, LIME, d=1.2)], **k)


@design("architecture/walls/wall_marble_lobby")
def wall_block():
    rng = random.Random(7)
    foot, top = .55, 3.36
    gr = [slab("core", W, 0, foot, -.2, .2, GRAN_J),
          inwall("slabs", [box(f"s{i}", r5([x, (foot+.0)/2, 0]), [.744, foot-.006, .46], GRAN, chamfer=True, round=.07) for i, x in enumerate((-1.125, -.375, .375, 1.125))])]
    st = [slab("core", W, foot-.01, top, -.17, .17, LIME_D)]
    ch = (top-foot)/7; blocks = []
    for j in range(7):
        y = foot+ch*(j+.5)
        xs = [-1.2, -.6, 0, .6, 1.2] if j % 2 == 0 else [-1.5, -.9, -.3, .3, .9, 1.5]
        xs = [x for x in xs]
        for i, x in enumerate(xs):
            # both ends of a course get one depth and tone, so that the halves match the neighbour
            end = abs(x) > 1.49
            d = .42 if end else .40+rng.random()*.045
            tone = LIME if end else rng.choice((LIME, "#d6ccb9", "#c5baa5"))
            blocks.append(box(f"b{j}_{i}", r5([x, y, 0]), r5([.6, ch, d]), tone, chamfer=True, round=.17))
    # even courses end on a joint: their end blocks are the same width as the rest
    st.append(inwall("courses", blocks))
    st.append(run("coping", W, [("f", .09, .03), ("f", .05, .045)], LIME, d=.2, at=(0, top, 0), mirror="z"))
    return done("Mass: a wall 3 x 3.5 x .4 m of pale limestone blocks in running bond with deep chamfered joints and uneven faces, on a foot of dark granite slabs, a flat coping; ends flat and square, half blocks complete in a row.",
                "wall", ["stone wall", "block wall", "limestone wall", "ashlar wall", "lobby wall"], [("Limestone", st), ("Granite", gr)], sockets=wall_sockets())


@design("architecture/walls/wall_chevron_cladding")
def wall_chevron():
    c = TERRA
    st = [slab("core", W, 0, HW, -.16, .16, TERRA_D), slab("base", W, 0, .24, -.2, .2, c)]
    for i, (y0, y1) in enumerate(((.24, .33), (.95, 1.07), (2.43, 2.55), (3.23, 3.31))):
        st.append(run(f"rail{i}", W, [("f", (y1-y0)*.25, .02), ("r", (y1-y0)*.5, .045), ("f", (y1-y0)*.25, .02)], c, d=.16, at=(0, y0, 0), mirror="z"))
    st.append(run("coping", W, [("f", .06, .03), ("f", .13, .05)], c, d=.16, at=(0, 3.31, 0), mirror="z"))
    # interlaced bands: two zigzags crossing, top and bottom
    for n, y0, y1 in (("low", .33, .95), ("high", 2.55, 3.23)):
        h = y1-y0
        for m, (down, z1, dy) in enumerate(((False, .2, 0), (True, .188, 0))):
            st.append(chevrons(f"{n}{m}", W, y0+.06, .5, h-.12, .055, .15, z1, c, rows=2, dy=.14, down=down, ylim=(-.06, h-.06), mirror="z"))
    # middle: three broad panels with notched corners, narrow strips with stacked studs between them
    def panel():
        return [grp("frame", [slab("o", .66, 1.14, 2.36, .15, .2, c), slab("i", .54, 1.2, 2.30, .0, .4, c, mode="sub")]),
                grp("field", [slab("f", .46, 1.28, 2.22, .15, .19, c),
                              *[disc(f"n{k}", [sx*.23, y, .17], .1, .1, c, mode="sub") for k, (sx, y) in enumerate(((-1, 1.28), (1, 1.28), (-1, 2.22), (1, 2.22)))]])]
    mid = [grp("panels", panel(), repeat=lin(3, sx=1.0))]
    strip = [slab("o", .2, 1.07, 2.43, .15, .195, c), slab("groove", .1, 1.14, 2.36, .17, .3, TERRA_D, mode="sub"),
             box("stud", [0, 1.245, .175], [.065, .11, .05], c, round=.15, repeat=lin(ny=7, sy=.168))]
    mid.append(grp("strips", strip, repeat=lin(4, sx=1.0)))
    st.append(two_faced("middle", [inwall("m", mid)], W, 1.06, 2.44, c))
    return done("Mass: a wall 3 x 3.5 x .4 m clad in terracotta: plain foot, moulded rails and coping. Added, both faces: a band of crossing zigzags low and high, three notched panels between narrow studded strips; period 1 m, ends flat and square.",
                "wall", ["terracotta wall", "panel wall", "chevron wall", "clad wall", "relief wall"], [("Terracotta", st)], style=("ornate",), sockets=wall_sockets())


@design("architecture/walls/wall_sunburst_relief")
def wall_niches():
    c = LIME
    st = [slab("body", W, 0, 3.34, -.15, .15, c),
          run("plinth", W, [("f", .3, .05), ("f", .05, .025)], c, d=.15, mirror="z"),
          run("sill_band", W, [("f", .06, .025), ("f", .04, .012)], c, d=.15, at=(0, .62, 0), mirror="z"),
          run("frieze_bed", W, [("f", .06, .04), ("f", .02, .02)], c, d=.15, at=(0, 2.68, 0), mirror="z"),
          run("coping", W, [("f", .05, .025), ("f", .11, .06)], c, d=.15, at=(0, 3.34, 0), mirror="z")]
    pil = [slab("shaft", .2, 0, 3.36, -.215, .215, c), slab("foot", .26, 0, .38, -.23, .23, c), slab("cap", .26, 3.3, 3.5, -.23, .23, c),
           slab("strip", .09, .45, 2.6, -.235, .235, c)]
    st.append(inwall("pilasters", [grp("p", pil, repeat=lin(4, sx=1.0))]))
    # three niches with a sunburst in the head, on both faces
    def arched(n, w, y0, ys, z0, z1, **k):
        return grp(n, [slab("s", w, y0, ys, z0, z1, c), disc("h", [0, ys, (z0+z1)/2], w/2, z1-z0, c)], **k)
    niche = [grp("surround", [arched("o", .5, .72, 2.05, .1, .19), arched("i", .38, .78, 2.05, 0, .4, mode="sub")]),
             slab("sill", .58, .68, .77, .1, .2, c),
             arched("hole", .38, .78, 2.05, .09, .4, mode="sub"),
             sunburst("fan", [0, 2.05, 0], [(a, .05, .175, .022) for a in (-72, -36, 0, 36, 72)], .08, .135, c),
             disc("hub", [0, 2.05, .11], .055, .08, c), slab("transom", .4, 1.98, 2.04, .08, .13, c),
             box("mullion", [.065, 1.38, .09], [.035, 1.2, .06], c, mirror="x")]
    st.append(grp("recess", [arched("hole", .38, .78, 2.05, .09, .4)], repeat=lin(3, sx=1.0), mirror="z", mode="sub"))
    st.append(two_faced("niches", [inwall("n", [grp("one", niche, repeat=lin(3, sx=1.0))])], W, .66, 2.55, c))
    # frieze: crossed zigzags in a sunk field between the pilasters
    fr = [chevrons("up", W, 2.83, .25, .36, .045, .13, .185, c, ylim=(-.02, .38), mirror="z"),
          chevrons("down", W, 2.83, .25, .36, .045, .13, .178, c, down=True, ylim=(-.02, .38), mirror="z")]
    st += fr
    st.append(seam("heads", [.25, .2, 0], [.006, .36, .8], LIME_D, mirror="x"))
    return done("Mass: a garden wall 3 x 3.5 x .4 m of pale limestone: plinth, sill band, coping, flat pilasters at 1 m centres (halved at the ends). Added, both faces: a frieze of crossed zigzags and three narrow round-headed niches with a sunburst in each head.",
                "wall", ["garden wall", "niche wall", "blind window wall", "sunburst wall", "stone wall"], [("Limestone", st)], style=("ornate",), setting=("town", "garden"), sockets=wall_sockets())


@design("architecture/walls/wall_fluted_pilaster")
def wall_fluted():
    c = LIME
    gr = [run("foot", W, [("f", .3, .045), ("f", .06, .025)], GRAN, d=.17, mirror="z")]
    st = [slab("body", W, .34, 3.3, -.15, .15, c),
          run("low_band", W, [("f", .2, .04), ("f", .03, .02)], c, d=.15, at=(0, .36, 0), mirror="z"),
          run("mid_band", W, [("f", .02, .02), ("f", .12, .045), ("f", .02, .02)], c, d=.15, at=(0, 2.36, 0), mirror="z"),
          run("head_band", W, [("f", .03, .02), ("f", .14, .04)], c, d=.15, at=(0, 3.0, 0), mirror="z"),
          run("coping", W, [("f", .06, .035), ("f", .14, .065)], c, d=.15, at=(0, 3.3, 0), mirror="z")]
    reeds = lambda n, y0, y1: grp(n, [cyl("reed", [x, (y0+y1)/2, .15], .048, y1-y0, c, round=1, mirror="z") for x in (-.315, -.21, -.105, 0, .105, .21, .315)], repeat=lin(3, sx=1.0))
    st.append(inwall("panels", [reeds("tall", .64, 2.32), reeds("short", 2.57, 2.96)]))
    st.append(inwall("flats", [grp("flat", [slab("s", .18, .36, 3.3, -.205, .205, c), slab("line", .05, .65, 2.3, -.22, .22, c)], repeat=lin(4, sx=1.0))]))
    return done("Mass: a wall 3 x 3.5 x .4 m of pale limestone on a dark granite foot with flat bands and coping. Added, both faces: three ribbed panels of round reeds, a short ribbed panel above each, flat strips at 1 m centres (halved at the ends).",
                "wall", ["fluted wall", "ribbed wall", "stone wall", "pilaster wall", "reeded wall"], [("Limestone", st), ("Granite", gr)], sockets=wall_sockets())


@design("architecture/walls/block_granite_carved")
def block_granite():
    S_, h = .94, .47
    st = [box("block", [0, h, 0], [S_, S_, S_], GRAN, chamfer=True, round=.035)]
    # half a notched shield on each of the two faces that meet at the front corner; u runs from the corner
    outer = [(.0, .5), (.14, .5), (.2, .43), (.3, .43), (.38, .53), (.38, .8), (.33, .8), (.33, .95)]
    inner = [(.0, .59), (.12, .59), (.17, .52), (.25, .52), (.29, .57), (.29, .95)]
    ribs = [[(.16, .95), (.16, .75), (.08, .66), (.0, .66)], [(.29, .72), (.16, .72)]]
    def face(n, put):
        kids = []
        for k, path in enumerate([outer, inner, *ribs]):
            for i, (a, b) in enumerate(zip(path, path[1:])):
                kids.append(bar(f"g{k}_{i}", (h-a[0]*1.18, a[1]*1.3-.295), (h-b[0]*1.18, b[1]*1.3-.295), .04 if k < 2 else .03, .06, GRAN_J, z=h, ext=.036))
        return grp(n, kids, mode="sub", **put)
    st.append(face("front", {}))
    # the same on the +x face: mirrored in the diagonal through the corner
    turned_ = [box(x["name"], [-x["at"][0], x["at"][1], x["at"][2]], x["size"], GRAN_J, rotate=[0, 0, -x["rotate"][2]]) for x in face("s", {})["children"]]
    st.append(grp("side", turned_, rotate=[0, 90, 0], mode="sub"))
    st += [seam("top_x", [0, S_, .16], [S_+.1, .05, .008], GRAN_J), seam("top_x2", [0, S_, -.2], [S_+.1, .05, .008], GRAN_J), seam("top_z", [.1, S_, 0], [.008, .05, S_+.1], GRAN_J)]
    return done("Mass: a square granite cornerstone .94 m with chamfered edges. Cut: a notched double-lined shield wrapping the front corner over both faces, with ribs running to the top, and joint lines on the top.",
                "cornerstone", ["granite block", "carved block", "foundation stone", "stone block"], [("Granite", st)], mount="ground", mats={"Granite": (M("granite", "carved"), .45, 0)})


# ---------------------------------------------------------------- doors
@design("architecture/doors/doorway_stone_deco")
def doorway_stone():
    c, ih, iw = LIME, 2.36, .7
    st = [frame("outer", iw+.4, 0, ih+.4, .14, .235, c, open_foot=True),
          frame("groove_a", iw+.27, 0, ih+.27, .05, .19, c, open_foot=True),
          frame("rib", iw+.225, 0, ih+.225, .1, .255, c, open_foot=True),
          frame("groove_b", iw+.135, 0, ih+.135, .045, .19, c, open_foot=True),
          frame("inner", iw+.095, 0, ih+.095, .095, .22, c, open_foot=True),
          grp("plinths", [slab("block", .5, 0, .28, -.27, .27, c, x=iw+.21), slab("cap", .46, .27, .31, -.255, .255, c, x=iw+.21)], mirror="x"),
          poly("key", [(-.11, ih-.03), (.11, ih-.03), (.19, ih+.5), (-.19, ih+.5)], -.275, .275, c),
          poly("key_face", [(-.055, ih+.0), (.055, ih+.0), (.095, ih+.53), (-.095, ih+.53)], -.295, .295, c)]
    for i, y in enumerate((.72, 1.14, 1.56, 1.98)):
        st.append(seam(f"course{i}", [iw+.2, y, 0], [.5, .007, .8], LIME_D, mirror="x"))
    st.append(box("mitre", [iw+.2, ih+.2, 0], [.008, .6, .8], LIME_D, rotate=[0, 0, -45], mode="seam", blend=.01, mirror="x"))
    return done("Mass: a limestone door surround: stepped nested mouldings, proud and sunk in turn, round a 1.4 x 2.36 m opening, block plinths, a tall double keystone. Cut: course joints and mitres. No leaf, no wall.",
                "doorway", ["stone doorway", "door frame", "door surround", "stepped doorway", "entrance"], [("Limestone", st)], mount="opening", setting=("town", "home"), cut=cut("rect", 0, 1.8, ih+.2))


@design("architecture/doors/doorway_arch_deco")
def doorway_arch():
    c, iw, ys = LIME, .7, 1.75
    st = []
    ch = (ys-.3)/5
    jamb = [slab("plinth", .5, 0, .3, -.26, .26, c, x=iw+.22), slab("core", .34, .29, ys, -.19, .19, LIME_D, x=iw+.21)]
    for j in range(5):
        jamb.append(box(f"b{j}", r5([iw+.21, .3+ch*(j+.5), 0]), r5([.42, ch-.004, .46]), c, chamfer=True, round=.09))
    st.append(grp("jambs", jamb, mirror="x"))
    n = 11; step = 180/n
    def wedge(name, a, r0, r1, z, half, col=c, gap=.006):
        t = math.radians(half); h0, h1 = r0*math.tan(t)-gap, r1*math.tan(t)-gap
        return poly(name, [(-h0, r0), (h0, r0), (h1, r1), (-h1, r1)], -z, z, col, rotate=[0, 0, round(a, 3)])
    vs = []
    for i in range(n//2+1):                       # from the crown (i 0) down to the springing
        a = i*step; r1 = (1.45, 1.2, 1.34, 1.18, 1.27, 1.14)[i]
        if i:
            vs.append(grp(f"v{i}", [wedge("w", -a, iw+.0, r1, .23, step/2)], mirror="x"))
        else:
            vs.append(wedge("key", 0, iw-.02, r1, .265, step*.66))
            vs.append(wedge("key_face", 0, iw+.03, r1+.04, .29, step*.3))
    st.append(grp("arch", vs, at=[0, ys, 0]))
    st.append(grp("back", [disc("o", [0, ys, 0], iw+.3, .36, LIME_D), disc("i", [0, ys, 0], iw+.02, .6, LIME_D, mode="sub"), box("up", [0, ys+.6, 0], [3, 1.2, 1], LIME_D, mode="intersect")]))
    st.append(grp("inner", [grp("ring", [disc("o", [0, ys, 0], iw+.085, .52, c), disc("i", [0, ys, 0], iw, .9, c, mode="sub"), box("up", [0, ys+.6, 0], [3, 1.2, 1], c, mode="intersect")]),
                            box("legs", [iw+.0425, (ys+.3)/2, 0], [.085, ys-.3+.02, .52], c, mirror="x")]))
    return done("Mass: a round-headed limestone doorway, 1.4 m wide and 2.45 m clear: piers of five chamfered blocks on plinths, eleven wedge stones of stepping length under a tall doubled keystone, a plain inner band. No leaf, no wall.",
                "doorway", ["arched doorway", "door arch", "stone arch", "door frame", "entrance"], [("Limestone", st)], mount="opening", setting=("town", "home"), cut=cut("arch", 0, 1.86, ys+.93))


@design("architecture/doors/gate_lift_folding")
def gate_lift():
    c, d = ABRASS, ABRASS_D
    hw, top = .74, 2.5
    fr = [grp("jambs", [slab("o", .13, 0, top, -.235, .235, c, x=hw-.065), slab("face", .06, .1, top-.12, -.25, .25, d, x=hw-.065), slab("shoe", .17, 0, .14, -.26, .26, c, x=hw-.07)], mirror="x"),
          slab("head", 2*hw+.04, top-.09, top, -.255, .255, c), slab("transom", 2*hw-.2, 2.16, 2.23, -.19, .19, c), slab("sill", 2*hw-.2, 0, .045, -.19, .19, d),
          grp("lattice", [grp("bars", [bar("a", (-.42, -.42), (.42, .42), .022, .04, c)], repeat=lin(13, sx=.11)), grp("bars2", [bar("b", (-.42, .42), (.42, -.42), .022, .04, c)], repeat=lin(13, sx=.11)),
                          box("field", [0, 0, 0], [2*hw-.24, .2, .1], c, mode="intersect")], at=[0, 2.32, 0]),
          grp("crest", [disc("boss", [0, 2.32, 0], .075, .07, c), ball("tip", [0, 2.4, 0], [.05, .07, .06], c), ball("side", [.085, 2.33, 0], [.08, .05, .06], c, mirror="x")]),
          box("lock", [hw-.065, 1.05, .25], [.07, .26, .04], c, round=.2), ball("knob", [hw-.065, 1.09, .285], .055, c)]
    z = .06; gw = hw-.12
    g = [grp("stiles", [slab("s", .06, .035, 2.17, z-.03, z+.03, c, x=gw-.025), slab("mid", .032, .035, 2.17, z-.028, z+.028, c, x=.018)], mirror="x"),
         grp("rails", [slab(f"r{i}", 2*gw, y-.022, y+.022, z-.024, z+.024, c) for i, y in enumerate((.06, .34, .82, 1.04, 1.52, 1.82, 2.14))]),
         grp("uprights", [cyl("u", [x, 1.1, z], .014, 2.1, c, mirror="x") for x in (.103, .188, .273, .358, .443, .528)])]
    for i, (y, a) in enumerate(((.34, .48), (1.04, .48), (1.82, .32))):
        for down in (False, True):
            g.append(chevrons(f"x{i}{int(down)}", 2*gw, y+.02, 2*gw/7, a-.04 if i < 2 else .28, .022, z-.016, z+.016, c, down=down, ylim=(-.03, a if i < 2 else .32)))
    g.append(box("pull", [.07, 1.28, z+.035], [.03, .22, .04], d, round=.5))
    return done("Mass: a brass lift entrance: two jambs, a head with a crossed lattice transom and crest, a sill and lock plate. One sliding part: the folding gate of round uprights, rails, two stiles each side and three bands of crossing bars. No wall.",
                "gate", ["lift gate", "elevator gate", "folding gate", "scissor gate", "lift door"], [("Brass", fr), ("Brass_gate", g)], mount="opening", setting=("town", "office"),
                cut=cut("rect", 0, 1.36, 2.45), parts={"gate": {"layers": ["Brass_gate"], "joint": "slide", "pivot": [0, 0, .06], "axis": [1, 0, 0]}})


# ---------------------------------------------------------------- windows
@design("architecture/windows/window_fan_leaded")
def window_fan():
    R, y = .9, .11
    dark, lead = "#56524c", "#8a6a3a"
    def half(n, kids, lo=0, **k):
        return grp(n, [*kids, box("upper", [0, y+lo+R, 0], [2*R+.2, 2*R, 1.0], dark, mode="intersect")], **k)
    def ring(n, ro, ri, z, col, lo=0):
        return half(n, [disc("o", [0, y, 0], ro, 2*z, col), disc("i", [0, y, 0], ri, 2*z+.4, col, mode="sub")], lo=lo)
    fr = [ring("frame", R, R-.12, .24, dark), ring("lip", R-.09, R-.13, .075, dark), slab("sill", 2*R, 0, y+.03, -.25, .25, dark)]
    ld = [ring("outer", R-.115, R-.14, .04, lead), ring("mid", .53, .5, .04, lead), ring("hub", .235, .2, .05, lead)]
    for i, a in enumerate((-72, -48, -24, 0, 24, 48, 72)):
        ld.append(box(f"ray{i}", r5([-.367*math.sin(math.radians(a)), y+.367*math.cos(math.radians(a)), 0]), [.024, .3, .075], lead, rotate=[0, 0, a]))
    for i, a in enumerate((-84, -60, -36, -12, 12, 36, 60, 84)):
        # the outer row: a pointed lancet of lead between each two
        p = lambda r, da: (-r*math.sin(math.radians(a+da)), y+r*math.cos(math.radians(a+da)))
        ld += [bar(f"a{i}", p(.515, -12), p(.68, 0), .02, .07, lead, ext=.01), bar(f"b{i}", p(.515, 12), p(.68, 0), .02, .07, lead, ext=.01),
               box(f"spoke{i}", r5([*p(.72, 0), 0]), [.02, .1, .07], lead, rotate=[0, 0, a])]
    gl = [half("pane", [disc("p", [0, y-.0, 0], R-.11, .026, GLASS_W)], lo=-.02), half("sun", [disc("s", [0, y, 0], .205, .07, GOLD)], lo=-.02)]
    for i, a in enumerate((-72, -48, -24, 0, 24, 48)):
        p = lambda r, da: (-r*math.sin(math.radians(a+da+12)), y+r*math.cos(math.radians(a+da+12)))
        gl.append(poly(f"gem{i}", [p(.55, 0), p(.69, -4.5), p(.775, 0), p(.69, 4.5)], -.047, .047, "#e0b84a"))
    return done("Mass: a half round window 1.8 m wide in a dark bronze frame with a sill. Added: lead cames in a fan of seven rays round a hub, a ring of pointed lancets outside, white glass with a gilt-yellow sun and seven gold diamonds.",
                "window", ["fanlight", "half round window", "leaded window", "stained glass window", "sunburst window"], [("Bronze", fr), ("Brass", ld), ("Glass", gl)], mount="opening",
                setting=("town", "home"), mats={"Glass": (M("stained_glass"), .15, 0)}, cut=cut("arch", .02, 1.68, .86))


@design("architecture/windows/grille_iron_deco")
def grille():
    c = IRON; hw, hh = .6, .8
    b = lambda n, p, q, w=.032, d=.05: bar(n, p, q, w, d, c, ext=w*.8)
    def loop(n, pts, **k):
        return [b(f"{n}{i}", p, q, **k) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    # one quarter, origin at the middle
    q = [*loop("v1", [(.43, 0), (.43, .73)]), *loop("h1", [(0, .66), (.57, .66)]), *loop("v2", [(.27, .16), (.27, .73)], w=.028),
         *loop("h0", [(0, .73), (.57, .73)], w=.028), *loop("edge", [(.51, 0), (.51, .73)], w=.026),
         *loop("square", [(0, .2), (.13, .2), (.13, 0)]), *loop("diamond", [(0, .4), (.4, 0)]), *loop("diamond_in", [(0, .29), (.29, 0)], w=.026),
         *loop("lancet", [(0, .66), (.1, .52), (0, .39)], w=.028), *loop("fan", [(.27, .5), (.12, .66)], w=.028), *loop("fan2", [(.27, .3), (.43, .46), (.27, .62)], w=.028),
         *loop("side", [(.43, .1), (.51, .0)], w=.026), *loop("corner", [(.43, .73), (.57, .66)], w=.024), *loop("corner2", [(.43, .66), (.57, .73)], w=.024),
         b("tie", (.4, 0), (.57, 0), .028), b("foot", (.13, .11), (.3, .11), .026), b("spine", (0, .39), (0, .2), .028)]
    st = [frame("frame", hw, 0, 2*hh, .065, .07, c), grp("quarter", [grp("qx", q, mirror="x")], at=[0, hh, 0]),
          grp("quarter_low", [grp("qx", [{**s, "at": [s["at"][0], -s["at"][1], s["at"][2]], "rotate": [0, 0, -s["rotate"][2]]} for s in q], mirror="x")], at=[0, hh, 0])]
    return done("Mass: a flat wrought-iron grille 1.2 x 1.6 m in a square-section frame. Added: a symmetric Art Deco pattern of a centre square in two diamonds, pointed lancets above and below, side bars, crossed corners.",
                "grille", ["window grille", "iron grille", "window bars", "deco screen", "vent cover"], [("Iron", st)], mount="opening", setting=("town", "home"), cut=cut("rect", .03, 1.13, 1.54))


def octagon(n, a, z, col, cy, **k):
    R = a/math.cos(math.pi/8)
    return poly(n, [(R*math.cos(math.radians(22.5+45*i)), cy+R*math.sin(math.radians(22.5+45*i))) for i in range(8)], -z, z, col, **k)


@design("architecture/windows/window_octagon")
def window_oct():
    c, br, cy = LIME, "#a88545", .7
    st = [grp("surround", [octagon("o", .7, .235, c, cy), octagon("i", .575, .5, c, cy, mode="sub")]),
          grp("step", [octagon("o", .66, .26, c, cy), octagon("i", .6, .5, c, cy, mode="sub")])]
    for i in range(8):
        a = math.radians(22.5+45*i)
        st.append(box(f"mitre{i}", r5([.68*math.cos(a), cy+.68*math.sin(a), 0]), [.2, .008, .6], LIME_D, rotate=[0, 0, 22.5+45*i], mode="seam", blend=.01))
    petal = [bar("a", (0, .12), (0, .3), .032, .05, br, ext=.02),
             grp("half", [bar("s1", (0, .3), (.14, .39), .03, .05, br, ext=.025), bar("s2", (.14, .39), (.115, .46), .028, .05, br, ext=.025),
                          bar("s3", (.115, .46), (.21, .55), .028, .05, br, ext=.025), ball("barb", [.152, .385, 0], [.055, .055, .05], br)], mirror="x")]
    bars = [grp("bead", [octagon("o", .595, .05, br, cy), octagon("i", .545, .3, br, cy, mode="sub")]),
            zring("hub", [0, cy, 0], .125, .022, br),
            grp("petals", [grp(f"p{i}", petal, rotate=[0, 0, 45*i]) for i in range(8)], at=[0, cy, 0])]
    gl = [octagon("pane", .59, .012, GLASS_D, cy)]
    return done("Mass: an eight-sided window 1.4 m across in a stepped limestone frame with mitre joints. Added: a brass bead, a centre ring and eight pointed petal bars with small barbs, a single glass pane.",
                "window", ["octagon window", "eight sided window", "petal window", "deco window"], [("Limestone", st), ("Brass", bars), ("Glass", gl)], mount="opening", setting=("town", "home"), cut=cut("circle", cy-.645, 1.29, 1.29))


@design("architecture/windows/window_arched_sash")
def window_sash():
    c = LIME
    iw, ys, sill = .5, 1.55, .16
    def arched(n, hw, y0, z, col, **k):
        return grp(n, [slab("s", 2*hw, y0, ys+.002, -z, z, col), disc("h", [0, ys, 0], hw, 2*z, col)], **k)
    def upper(n, ro, ri, z, col):
        return grp(n, [disc("o", [0, ys, 0], ro, 2*z, col), disc("i", [0, ys, 0], ri, 2*z+.4, col, mode="sub"), box("up", [0, ys+.6, 0], [2.4, 1.2, 1], col, mode="intersect")])
    st = [slab("sill", 1.66, 0, .1, -.28, .28, c), slab("sill_lip", 1.56, .09, sill, -.26, .26, c),
          grp("pilaster", [slab("shaft", .31, sill-.01, ys, -.235, .235, c, x=iw+.155), slab("foot", .34, sill-.01, sill+.1, -.255, .255, c, x=iw+.155),
                           slab("cap", .37, ys-.05, ys+.05, -.265, .265, c, x=iw+.155),
                           *[cyl(f"flute{i}", [x, (sill+ys)/2+.03, .235], .028, ys-sill-.32, c, round=1, mode="sub", mirror="z") for i, x in enumerate((iw+.085, iw+.165, iw+.245))]], mirror="x"),
          upper("arch", iw+.31, iw, .23, c), upper("rib_out", iw+.31, iw+.24, .258, c), upper("rib_mid", iw+.19, iw+.13, .258, c), upper("rib_in", iw+.065, iw, .258, c),
          poly("key", [(-.085, ys+iw-.02), (.085, ys+iw-.02), (.13, ys+iw+.39), (-.13, ys+iw+.39)], -.28, .28, c),
          poly("key_face", [(-.04, ys+iw+.01), (.04, ys+iw+.01), (.065, ys+iw+.42), (-.065, ys+iw+.42)], -.3, .3, c)]
    mid = 1.08
    wd = [grp("box_frame", [arched("o", iw+.012, sill-.005, .085, SASH), arched("i", iw-.06, sill+.05, .3, SASH, mode="sub")]),
          grp("upper_sash", [grp("r", [arched("o", iw-.05, mid-.03, .02, SASH), arched("i", iw-.11, mid+.04, .3, SASH, mode="sub")], at=[0, 0, -.035])])]
    low = [grp("f", [slab("o", 2*(iw-.05), sill+.04, mid+.04, .015, .065, "#5a5c5e"), slab("i", 2*(iw-.12), sill+.14, mid-.03, -.1, .3, SASH, mode="sub")]),
           box("lift", [0, sill+.09, .07], [.16, .025, .03], "#5a5c5e", round=.5)]
    gu = [grp("g", [arched("p", iw-.09, mid+.0, .006, GLASS)], at=[0, 0, -.035])]
    gl = [slab("p", 2*(iw-.1), sill+.11, mid-.01, .034, .046, GLASS)]
    return done("Mass: a round-headed window 1.66 x 2.5 m: sill, fluted limestone pilasters with caps, a ribbed arch and doubled keystone, a dark painted frame with the upper sash. One sliding part: the lower sash with its pane.",
                "window", ["arched window", "sash window", "stone window", "deco window"], [("Limestone", st), ("Wood", wd), ("Wood_sash", low), ("Glass", gu), ("Glass_sash", gl)], mount="opening", setting=("town", "home"),
                cut=cut("arch", sill-.06, 2*(iw+.14), ys+iw+.14-sill+.06), parts={"sash": {"layers": ["Wood_sash", "Glass_sash"], "joint": "slide", "pivot": [0, sill+.04, .04], "axis": [0, 1, 0]}})


@design("architecture/windows/window_porthole_liner")
def porthole():
    c, cy = CHROME, .6
    st = [grp("flange", [disc("o", [0, cy, 0], .6, .46, c, round=.08), disc("i", [0, cy, 0], .41, .9, c, mode="sub"),
                         disc("step", [0, cy, .23], .525, .08, c, mode="sub"), disc("step_back", [0, cy, -.23], .525, .08, c, mode="sub")]),
          zring("roll", [0, cy, .2], .555, .038, c), zring("roll_back", [0, cy, -.2], .555, .038, c),
          zring("collar", [0, cy, .19], .435, .045, c), zring("collar_back", [0, cy, -.19], .435, .045, c),
          grp("bolts", [grp("ring", [disc("washer", [0, 0, 0], .034, .44, CHROME_D), ball("head", [0, 0, .222], [.05, .05, .045], c, mirror="z")], repeat=rad(12, .493, "z"))], at=[0, cy, 0])]
    gl = [disc("pane", [0, cy, 0], .42, .03, GLASS_D)]
    return done("Mass: a ship's liner porthole 1.2 m across: a thick chrome ring through the wall with rolled rims, an inner collar round the glass and twelve domed bolts on both faces.",
                "porthole", ["porthole window", "round window", "ship window", "chrome window"], [("Chrome", st), ("Glass", gl)], mount="opening", setting=("town", "ship"), cut=cut("circle", cy-.52, 1.04, 1.04))


# ---------------------------------------------------------------- balcony, railing, steps
@design("architecture/stairs_balconies/balcony_stepped_bay")
def balcony():
    c = LIME; y = .62                       # walking surface
    st = [slab("floor", 2.4, y-.11, y, 0, .86, c), slab("lip", 2.44, y-.05, y-.02, 0, .88, c),
          slab("under1", 2.24, y-.2, y-.1, 0, .78, c), slab("under2", 1.98, y-.27, y-.19, 0, .66, c),
          grp("bracket", [slab("a", .22, y-.36, y-.26, 0, .6, c, x=.78), slab("b", .2, y-.45, y-.35, 0, .42, c, x=.78), slab("d", .18, y-.55, y-.44, 0, .26, c, x=.78),
                          slab("e", .16, 0, y-.54, 0, .12, c, x=.78), slab("strip", .06, .02, y-.27, 0, .15, c, x=.78)], mirror="x")]
    top = y+1.0; fz = .8; hw = 1.14
    ir = []
    b = lambda n, p, q, w=.028, z=fz: bar(n, p, q, w, w+.006, IRON, z=z, ext=w*.8)
    def loop(n, pts, w=.028, z=fz):
        return [b(f"{n}{i}", p, q, w, z) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    def rect(n, x0, x1, y0, y1, w=.026):
        return loop(n, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w)
    front = [b("post", (hw, y-.01), (hw, top), .055), b("post_in", (.66, y-.01), (.66, top), .036),
             slab("hand", hw+.03, top-.02, top+.035, fz-.045, fz+.045, IRON, x=(hw+.03)/2),
             b("sub", (0, top-.12), (hw, top-.12)), b("low", (0, y+.11), (hw, y+.11)),
             *loop("loz", [(0, y+.8), (.29, y+.5), (0, y+.2)], .03), *loop("loz_in", [(0, y+.67), (.17, y+.5), (0, y+.33)]),
             *loop("cross", [(.42, y+.11), (0, y+.53)], .022), *loop("cross2", [(.42, y+.88), (0, y+.47)], .022),
             b("tie", (.29, y+.5), (.66, y+.5), .024), b("v", (.42, y+.11), (.42, y+.88), .024),
             *rect("panel", .77, 1.02, y+.21, y+.78), *rect("panel_in", .85, .94, y+.33, y+.66, .022),
             b("pt", (.895, y+.78), (.895, y+.88), .022), b("pb", (.895, y+.11), (.895, y+.21), .022), b("pl", (.66, y+.5), (.85, y+.5), .022), b("pr", (.94, y+.5), (hw, y+.5), .022)]
    ir.append(grp("front", front, mirror="x"))
    side = [b("low", (-.4, y+.11), (.4, y+.11), z=0), b("sub", (-.4, top-.12), (.4, top-.12), z=0), slab("hand", .82, top-.02, top+.035, -.045, .045, IRON),
            b("wall_post", (-.385, y-.01), (-.385, top), .04, z=0),
            *loop("loz", [(0, y+.82), (.24, y+.5), (0, y+.18), (-.24, y+.5), (0, y+.82)], z=0),
            b("v", (0, y+.82), (0, top-.12), .024, z=0), b("v2", (0, y+.11), (0, y+.18), .024, z=0), b("l", (-.385, y+.5), (-.24, y+.5), .024, z=0), b("r", (.24, y+.5), (.4, y+.5), .024, z=0)]
    ir.append(grp("sides", [grp("s", side, at=[hw, 0, .4], rotate=[0, -90, 0])], mirror="x"))
    return done("Mass: a balcony 2.4 m wide standing .86 m out from the wall: a limestone floor slab stepped under twice, two stepped brackets; an iron rail on three sides with a double lozenge in the middle, framed rectangles beside it and a flat hand rail.",
                "balcony", ["stone balcony", "iron balcony", "window balcony", "deco balcony"], [("Limestone", st), ("Iron", ir)], setting=("town", "home"))


@design("architecture/stairs_balconies/railing_chevron")
def railing():
    L_, c, br = 2.0, BRZ, "#a88545"
    gr = [slab("kerb", L_, 0, .2, -.17, .17, GRAN_L), slab("kerb_top", L_, .19, .23, -.13, .13, GRAN_L)]
    y0, y1, top = .33, 1.12, 1.2
    st = [slab("low", L_, y0-.02, y0+.025, -.03, .03, c), slab("high", L_, y1-.025, y1+.02, -.03, .03, c),
          cyl("hand", [0, top, 0], .048, L_, br, axis="x"), slab("hand_bed", L_, top-.06, top-.02, -.035, .035, c),
          grp("end_post", [slab("p", .07, .22, top, -.045, .045, c, x=L_/2-.035), slab("shoe", .1, .22, .27, -.065, .065, c, x=L_/2-.05)], mirror="x"),
          grp("posts", [slab(f"v{i}", .034, y0, top, -.024, .024, c, x=-L_/2+L_/6*i) for i in range(1, 6)]),
          grp("studs", [slab(f"s{i}", .03, .22, y0, -.02, .02, c, x=-L_/2+L_/6*i) for i in (1, 3, 5)])]
    p = L_/6
    for i in range(6):
        x = -L_/2+p*(i+.5); s = 1 if i % 2 == 0 else -1
        st.append(grp(f"bay{i}", [grp("lines", [bar("d", (-p/2, -s*.11), (p/2, s*.11), .032, .04, br, ext=.04)], repeat=lin(ny=6, sy=.17)),
                                   box("field", [0, 0, 0], [p, y1-y0, .1], br, mode="intersect")], at=[r5([x])[0], (y0+y1)/2, 0]))
    return done("Mass: a bronze railing 2 m long on a granite kerb: round hand rail, two rails, uprights every third of a metre, half a post at each end so that copies join. Added: slanting bars that turn each bay, making running chevrons.",
                "railing", ["chevron railing", "bronze railing", "balustrade", "handrail", "fence"], [("Bronze", st), ("Granite", gr)], mount="ground", setting=("town",))


@design("architecture/stairs_balconies/steps_granite")
def steps():
    n, rise, run_, w = 6, .17, .31, 2.1
    D_ = n*run_; z0 = -D_/2
    gr, li = [], []
    for i in range(n):              # step 0 is the lowest, at the front
        zf = D_/2-i*run_
        gr.append(slab(f"step{i}", w, 0 if i == 0 else rise*i-.01, rise*(i+1)-.045, z0, zf-.035, GRAN))
        gr.append(slab(f"tread{i}", w, rise*(i+1)-.05, rise*(i+1), z0, zf, GRAN_L))
    gr.append(box("tread_joint", [.35, .55, 0], [.006, 1.2, D_+.2], GRAN_J, mode="seam", blend=.008, mirror="x"))
    H = n*rise; x = w/2+.2
    zt, zb = z0+.2, D_/2-.05          # pier centres, top and foot
    yt, yb = H+.55, .62
    za, zc = zt+.2, zb-.2
    ha, hc = yt-.14, yb-.1
    ang = math.degrees(math.atan2(ha-hc, zc-za)); ln = math.hypot(zc-za, ha-hc)
    def cheek(n_, t, drop, col, xx):
        return grp(n_, [box("flight", [xx, (ha+.3)/2, (za+zc)/2], [t, ha+.3, zc-za+.04], col),
                        box("slope", [xx, (ha+hc)/2-drop+1.5*math.cos(math.radians(ang)), (za+zc)/2+1.5*math.sin(math.radians(ang))], [t+.2, 3, ln+1.2], col, mode="sub", rotate=[round(ang, 3), 0, 0])])
    wall = [cheek("cheek", .3, 0, GRAN, x),
            slab("top_pier", .4, 0, yt, zt-.2, zt+.2, GRAN, x=x), slab("foot_pier", .4, 0, yb, zb-.2, zb+.2, GRAN, x=x)]
    for j, y in enumerate((.25, .5, .75, 1.0, 1.25)):
        wall.append(seam(f"bed{j}", [x, y, 0], [.5, .007, D_+.6], GRAN_J))
    wall.append(seam("head", [x, .375, .12], [.5, .24, .007], GRAN_J))
    wall.append(seam("head2", [x, .625, -.2], [.5, .24, .007], GRAN_J))
    gr.append(grp("walls", wall, mirror="x"))
    cop = [box("coping", [x, (ha+hc)/2+.035, (za+zc)/2], r5([.36, .1, ln+.04]), LIME, rotate=[round(ang, 3), 0, 0])]
    for zz, yy, k in ((zt, yt, "t"), (zb, yb, "b")):
        cop += [slab(f"cap{k}", .5, yy, yy+.11, zz-.25, zz+.25, LIME, x=x), slab(f"cap_top{k}", .42, yy+.1, yy+.14, zz-.21, zz+.21, LIME, x=x)]
    li.append(grp("copings", cop, mirror="x"))
    return done("Mass: a flight of six granite steps 2.1 m wide with proud treads, between two stepped granite side walls with sloping limestone copings, a capped pier at the foot and a taller one at the head; coursed joints.",
                "steps", ["granite steps", "entrance steps", "stairs", "front steps", "stoop"], [("Granite", gr), ("Limestone", li)], mount="ground")


# ---------------------------------------------------------------- street
@design("architecture/street/awning_striped")
def awning():
    W_, n, c1, c2 = 2.6, 13, "#5f8a78", "#e2d6b8"
    y_back, y_front, z_front = 1.16, .72, 1.05
    ang = math.degrees(math.atan2(y_back-y_front, z_front)); ln = math.hypot(z_front, y_back-y_front); p = W_/n
    cv = []
    for i in range(n):
        x = -W_/2+p*(i+.5); col = c1 if i % 2 == 0 else c2
        cv.append(box(f"cloth{i}", r5([x, (y_back+y_front)/2, z_front/2]), r5([p+.002, .035, ln]), col, rotate=[round(ang, 3), 0, 0]))
        cv.append(slab(f"val{i}", p+.002, y_front-.14, y_front+.012, z_front-.018, z_front+.018, col, x=x))
        cv.append(disc(f"scallop{i}", [x, y_front-.135, z_front], p/2-.004, .036, col))
    side = []
    for i in range(5):
        z = z_front*(i+.5)/5; y = y_back-(y_back-y_front)*z/z_front; col = c1 if i % 2 == 0 else c2
        side += [box(f"flap{i}", r5([0, y-.06, z]), r5([.03, .14, z_front/5+.004]), col),
                 cyl(f"sc{i}", r5([0, y-.125, z]), z_front/10-.004, .03, col, axis="x")]
    cv.append(grp("sides", side, at=[W_/2-.016, 0, 0], mirror="x"))
    x = W_/2-.12
    ir = [cyl("back_rod", [0, y_back, .03], .03, W_+.06, IRON_D, axis="x"), cyl("front_rod", [0, y_front-.015, z_front-.02], .024, W_, IRON_D, axis="x")]
    under = lambda z: y_back-(y_back-y_front)*z/z_front-.04
    br = [slab("wall_bar", .085, 0, under(0)+.03, 0, .06, IRON, x=x),
          box("arm", r5([x, (under(0)+under(.9))/2+.005, .45]), r5([.075, .065, math.hypot(.9, under(0)-under(.9))]), IRON, rotate=[round(ang, 3), 0, 0]),
          stroke("curve", [(x, .06, .04, .045), (x, .34, .1, .042), (x, .55, .26, .04), (x, .68, .5, .04), (x, under(.88)-.01, .88, .038)], IRON),
          stroke("curl", [(x, .55, .26, .028), (x, .76, .22, .028), (x, .84, .36, .028), (x, .76, .47, .028), (x, .69, .42, .022)], IRON),
          ball("foot", [x, .055, .045], [.11, .11, .09], IRON)]
    ir.append(grp("brackets", br, mirror="x"))
    return done("Mass: a shop awning 2.6 m wide reaching 1.05 m from the wall: canvas sloping in thirteen green and cream stripes with a scalloped valance in front and at the sides, on a back rod, a front rod and two scrolled iron brackets.",
                "awning", ["shop awning", "striped awning", "canopy", "sunshade"], [("Canvas", cv), ("Iron", ir)], setting=("town", "shop", "market"))


@design("architecture/street/street_tiered_fountain")
def fountain():
    c = LIME
    def lathe(n, pts, **k):
        y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts); m = (y0+y1)/2
        return {"name": n, "brush": "lathe", "at": [0, round(m, 4), 0], "profile": [[r, round(y-m, 4)] for r, y in pts], "color": k.pop("color", c), "blend": 0, **k}
    def water(n, pts):
        return lathe(n, pts, mode="sub", color=LIME_D)
    st = [grp("basin", [lathe("wall", [(1.66, 0), (1.76, .04), (1.74, .13), (1.66, .17), (1.68, .3), (1.74, .4), (1.73, .43)]),
                        cyl("lip", [0, .475, 0], 1.8, .13, c, round=.9),
                        water("bed", [(1.4, .12), (1.52, .2), (1.55, .42), (1.55, .65)]),
                        box("joints", [0, .3, 0], [.012, .7, .24], LIME_D, mode="seam", blend=.012, repeat=rad(20, 1.7))]),
          lathe("foot1", [(.55, .1), (.55, .22), (.45, .25), (.4, .34), (.27, .45), (.23, .66), (.27, .85), (.36, .92), (.34, .98), (.28, 1.02), (.3, 1.1)]),
          grp("bowl2", [lathe("cup", [(.28, 1.08), (.5, 1.11), (.76, 1.18), (.93, 1.28), (.97, 1.33)]), cyl("lip", [0, 1.37, 0], 1.02, .1, c, round=.9),
                        water("bed", [(.5, 1.25), (.78, 1.3), (.88, 1.39), (.88, 1.55)]),
                        box("joints", [0, 1.27, 0], [.01, .24, .4], LIME_D, mode="seam", blend=.01, repeat=rad(16, .85))]),
          lathe("foot2", [(.3, 1.24), (.3, 1.34), (.22, 1.38), (.14, 1.5), (.12, 1.66), (.17, 1.8), (.22, 1.83), (.2, 1.89), (.16, 1.96)]),
          grp("bowl3", [lathe("cup", [(.16, 1.94), (.28, 1.96), (.44, 2.02), (.54, 2.1), (.56, 2.14)]), cyl("lip", [0, 2.17, 0], .6, .08, c, round=.9),
                        water("bed", [(.28, 2.07), (.44, 2.11), (.5, 2.18), (.5, 2.3)]),
                        box("joints", [0, 2.09, 0], [.008, .16, .26], LIME_D, mode="seam", blend=.008, repeat=rad(12, .5))]),
          lathe("top", [(.18, 2.04), (.17, 2.13), (.09, 2.2), (.07, 2.36), (.13, 2.44), (.18, 2.48), (.17, 2.52), (.07, 2.54), (.06, 2.58), (.11, 2.66), (.1, 2.72), (.05, 2.8), (.0, 2.86)])]
    return done("Mass: a round limestone fountain 3.6 m across and 2.85 m high: a wide low basin with a thick rolled rim, two bowls on turned stems one above the other, a bud finial; stone joints round every rim. Built empty, water goes in the sockets.",
                "fountain", ["tiered fountain", "street fountain", "water fountain", "stone fountain"], [("Limestone", st)], mount="ground", setting=("town", "garden", "street"), style=("classical",),
                sockets={"basin": {"for": "water", "at": [0, .4, 0], "size": 3.0}, "bowl": {"for": "water", "at": [0, 1.37, 0], "size": 1.74},
                         "top_bowl": {"for": "water", "at": [0, 2.17, 0], "size": .98}, "spout": {"for": "water", "at": [0, 2.86, 0], "size": .06}})


# ---------------------------------------------------------------- floor
@design("architecture/floors/floor_star")
def floor_star():
    S_ = 3.0; h = S_/2
    # drawn in a plan (x, y) with height along z, then laid flat
    flat = lambda n, kids: [grp(n, kids, rotate=[-90, 0, 0])]
    def ring(n, ro, ri, t, col):
        return grp(n, [disc("o", [0, 0, t/2], ro, t, col), disc("i", [0, 0, t/2], ri, 1, col, mode="sub")])
    def sq(n, a, b, t, col):
        return grp(n, [box("o", [0, 0, t/2], [2*a, 2*a, t], col), box("i", [0, 0, t/2], [2*b, 2*b, 1], col, mode="sub")])
    white = [box("field", [0, 0, .025], [S_, S_, .05], MARB)]
    black = [sq("border", h, h-.24, .058, MARB_K), ring("band", .99, .87, .058, MARB_K), disc("centre", [0, 0, .035], .33, .07, MARB_K)]
    tan = []
    for i in range(8):
        a = math.radians(45*i); r = .86 if i % 2 == 0 else .72
        p = lambda rr, da: (rr*math.cos(a+math.radians(da)), rr*math.sin(a+math.radians(da)))
        tan.append(poly(f"point{i}", [(0, 0), p(.4, -22.5), p(r, 0), p(.4, 22.5)], 0, .062 if i % 2 == 0 else .0615, MARB_T))
    w = .022
    brass = [sq("in", h-.23, h-.25, .064, ABRASS), ring("r1", 1.0, .975, .064, ABRASS), ring("r2", .885, .86, .064, ABRASS), ring("r3", .355, .325, .074, ABRASS),
             grp("diags", [grp("d", [bar("d", (.69, .69), (h-.005, h-.005), w, .064, ABRASS, z=.032)], rotate=[0, 0, 90*i]) for i in range(4)]),
             grp("ties", [grp("t", [bar("v", (.75, h-.24), (.75, h-.004), w, .064, ABRASS, z=.032), bar("u", (h-.24, .75), (h-.004, .75), w, .064, ABRASS, z=.032)], rotate=[0, 0, 90*i]) for i in range(4)]),
             grp("mids", [grp("t", [bar("v", (0, .99), (0, h-.004), w, .064, ABRASS, z=.032)], rotate=[0, 0, 90*i]) for i in range(4)])]
    return done("Mass: a square floor tile 3 x 3 m of white marble. Added, each colour its own layer, a few mm proud: a black border and ring, an eight-pointed tan marble star with four long points, a black centre, brass dividing strips.",
                "floor", ["star floor", "marble floor", "inlaid floor", "compass floor", "lobby floor"],
                [("Marble", flat("white", white)), ("Marble_black", flat("black", black)), ("Marble_tan", flat("tan", tan)), ("Brass", flat("brass", brass))],
                mount="surface", setting=("town", "palace"), mats={"Brass": (M("brass", "polished"), .3, .9)})


def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    text = json.dumps({"about": about+MARK, "tags": tags, "layers": layers})
    if not out.exists() or out.read_text(encoding="utf-8") != text:
        out.write_text(text, encoding="utf-8")
    print(f"art_deco/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
