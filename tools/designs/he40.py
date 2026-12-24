"""HE40 First Nations: palisade with carved posts and its gate, low house with a painted front, great feast house, gate of two poles, house with two poles.
Usage: python tools/designs/he40.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
       python tools/designs/he40.py flat         (draws the flat designs in 2D to _scratch/he40/flat.png, no Geode)
New here: `palisade` (stakes and twined rope on a .20 pitch, shared by fence and gate), `hall` (hollow plank house) and `roof`, beings wolf, beaver, owl, otter."""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import he38, he39
from he38 import (Des, Post, S, box, cyl, ball, grp, lin, L, spl, R, bx, sin, cos, count, Mt, CD, W, WL, WD, GR, BLK, RED, TEAL, CRM, YEL, FN, COL, CEDAR, PAINTED, put, tg, LL, flat_layers)
from he39 import curl, loop
from sdfkit import lathe, rad
from sh19 import door, BEAM
from sh20 import shingles
TYPES = {"palisade_figures": "fences", "gate_palisade_carved": "gates", "house_painted_face": "buildings", "house_longhouse_painted_big": "buildings", "gate_poles": "gates", "house_two_poles": "buildings"}
tan = lambda a: math.tan(math.radians(a))
ROPE = Mt("rope"); he38.NAMES["m"] = "Copper"


# ---------------------------------------------------------------- palisade: stakes on a pitch of .20, centre line z 0, rope at .72 and 1.86
PIT, RS, HS, YR = .20, .083, 2.46, (.72, 1.86)
BARK = ("#8f7355", "#80664a", "#9a7d5d", "#88704f")
def stakes(xs, seed):
    rn = random.Random(seed); out = []
    for i, x in enumerate(xs):
        h = HS+rn.uniform(-.13, .15); r = RS*rn.uniform(.94, 1.04); c = BARK[(i+rn.randrange(2)) % 4]
        out.append(grp(f"stake{i}", [cyl("pole", [0, h/2-.14, 0], r, h-.28, c, round=.03), lathe("point", [0, h-.15, 0], [[r*.985, -.14], [r*.99, -.125], [r*.62, .02], [.014, .15]], "#c3a176")],
                       at=R([x, 0, rn.uniform(-.008, .008)]), rotate=R([rn.uniform(-.5, .5), 0, rn.uniform(-.7, .7)])))
    return out
def ropes(x0, x1):
    """Two twisted ropes, before and behind the stakes, tied together in the gaps; flat at x0 and x1."""
    n = round((x1-x0)/.10); m = round((x1-x0)/PIT)-1; c = (x0+x1)/2; out = []
    for i, y in enumerate(YR):
        out.append(grp(f"rope{i}", [grp("strands", [ball("lobe", [0, 0, 0], [.165, .072, .078], "#ab9169", rotate=[0, 0, 34])], at=[c, y, .102], repeat=lin(n, 1, 1, .10, 0, 0)),
                                    cyl("core", [c, y, .102], .030, x1-x0, "#7f6a4a", axis="x"), cyl("back", [c, y, -.102], .040, x1-x0, "#9a8159", axis="x"),
                                    box("ties", [c, y, 0], [.036, .05, .20], "#9a8159", repeat=lin(m, 1, 1, PIT, 0, 0)),
                                    bx("flat_ends", x0, x1, y-.3, y+.3, -.5, .5, "#9a8159", mode="intersect")]))
    return out
def gouge(P_R, strokes, c="#4a2b1a", n="cuts"):
    """Swelling cuts (x, y, r) laid on a round log, a quarter turn of them mirrored to all sides."""
    return grp(n, [spl(f"cut{i}", [(x, y, math.sqrt(P_R*P_R-x*x), r) for x, y, r in s], c) for i, s in enumerate(strokes)], mode="sub", mirror="xz")
def watch_post(k):
    r = .185; H = 3.36; c = "#9a5f3c"
    face = [[(.0, 2.900, .010), (.07, 2.935, .034), (.15, 2.885, .022)], [(.030, 2.800, .008), (.085, 2.815, .034), (.150, 2.770, .010)] if k == 0 else [(.035, 2.79, .010), (.09, 2.775, .036), (.155, 2.83, .010)],
            [(.034, 2.730, .008), (.066, 2.640, .030), (.028, 2.600, .010)], [(.150, 2.700, .008), (.145, 2.600, .034), (.110, 2.505, .010)], [(0, 2.515, .026), (.065, 2.510, .024), (.125, 2.465, .008)]]
    low = [[(0, 2.415, .036), (.07, 2.345, .022), (.160, 2.250, .008)], [(.160, 2.400, .036), (.115, 2.355, .010)], [(0, 2.255, .010), (0, 2.205, .042), (0, 2.140, .010)], [(.160, 2.135, .036), (.10, 2.190, .020), (.055, 2.255, .008)], [(.045, 2.080, .008), (.085, 2.095, .026), (.125, 2.050, .008)]] if k == 0 else \
          [[(0, 2.385, .010), (.055, 2.400, .034), (.150, 2.345, .010)], [(0, 2.310, .036), (.06, 2.255, .018), (.10, 2.215, .008)], [(.160, 2.265, .038), (.110, 2.195, .020), (.045, 2.130, .008)], [(0, 2.135, .010), (.0, 2.085, .036), (0, 2.045, .010)], [(.160, 2.085, .030), (.115, 2.060, .010)]]
    return [grp("post", [cyl("log", [0, H/2, 0], r, H, c, round=.03), cyl("head", [0, H-.17, 0], r+.014, .30, "#ad7a50", round=.10), cyl("collar", [0, 1.94, 0], r+.014, .07, "#ad7a50", round=.15), cyl("collar2", [0, 1.46, 0], r+.014, .10, "#ad7a50", round=.15),
                          *[cyl("line", [0, y, 0], r+.05, .012, WD, mode="seam", ) | {"blend": .012} for y in (3.00, 1.46)],
                          cyl("foot", [0, .19, 0], r+.006, .38, "#84694a", round=.03), gouge(r, face), gouge(r, low)])]
def palisade_figures():
    X = 2.0; slots = [-X+PIT*(i+.5) for i in range(20)]; free = [x for i, x in enumerate(slots) if i not in (3, 4, 15, 16)]
    wood = stakes(free, 5)+[grp(f"carved{k}", watch_post(k), at=[(-1.2, 1.2)[k], 0, 0]) for k in (0, 1)]
    lay = {"Wood": wood, "Rope": ropes(-X, X)}
    t = tg("palisade", ["stockade", "stake fence", "wooden fence", "carved fence", "defensive wall", "village fence"], "ground", {"Wood": 0}, sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}})
    t["layers"]["Rope"] = ROPE
    return ("Palisade 4 m long. Mass: round pointed stakes on a pitch of .20, half a pitch free at each end, so that copies and the carved gate go on in the same rhythm; two thicker log posts, 3.36 high, each in place of two stakes. Cut: each post head is gouged into a plain watching face with chevrons and wedges below, on both sides, between raised collars; no paint. Added: two lines of twisted rope before and behind the stakes, tied together in the gaps, cut flat at the ends.",
            t, [L("Wood", wood, .85), L("Rope", lay["Rope"], .9)])


# ---------------------------------------------------------------- flat designs
def d_gpost():
    """Two links of the gate post's chain, .32 x .84, middle at 0: 'black' is the line that is cut."""
    d = Des(); k = "black"; q = lambda p, m=1: d.st(k, p, m=m)
    def ring(x, y, w, h, t): d.ov(k, x, y, w, h, 0); d.ov(k, x, y-.004, w-2*t, h-2*t, 0, cut=True)
    ring(0, .215, .250, .225, .026); q([(-.055, .222, .008), (0, .232, .032), (.055, .222, .008)]); q([(-.045, .168, .006), (0, .160, .012), (.045, .168, .006)])
    q([(-.135, .355, .008), (-.075, .378, .020), (0, .372, .014), (.075, .378, .020), (.135, .355, .008)]); q([(-.135, .070, .008), (-.075, .055, .020), (0, .066, .014), (.075, .055, .020), (.135, .070, .008)])
    q(curl(.012, -.215, .108, 150, -430, .024, .014)); q([(.012, -.215, .016), (.018, -.212, .016)])
    q([(-.135, -.075, .008), (-.090, -.055, .022), (.02, -.062, .016), (.125, -.085, .007)]); q([(.135, -.345, .008), (.085, -.372, .022), (-.02, -.362, .016), (-.125, -.340, .007)])
    return d
def d_gbeam(bend):
    """Right half of the gate beam, .85 x .40, middle at 0."""
    d = Des(bend); k = "black"; q = lambda p, m=1: d.st(k, p, m=m)
    q([(0, .165, .020), (.095, .135, .020), (.155, .055, .022), (.155, -.045, .022), (.100, -.130, .020), (0, -.165, .020)], 2)
    q([(0, .098, .016), (.060, .078, .016), (.092, .015, .017), (.070, -.060, .016), (0, -.092, .016)], 2)
    q([(.018, .030, .007), (.040, .034, .014), (.062, .024, .006)]); q([(0, .008, .007), (.012, -.018, .012), (0, -.026, .012)]); q([(0, -.056, .010), (.034, -.052, .006)])
    for x, y0, y1, l in ((.225, .135, .100, .24), (.225, .060, .030, .30), (.225, -.030, -.040, .30), (.225, -.110, -.120, .22)): q([(x, y0, .008), (x+l*.45, (y0+y1)/2+.012, .021), (x+l, y1-.012, .006)])
    d.ov(k, .655, .030, .235, .175, -4); d.ov(k, .655, .026, .180, .120, -4, cut=True); q([(.610, .028, .007), (.655, .036, .026), (.700, .026, .007)])
    q([(.500, .150, .008), (.620, .162, .019), (.740, .145, .018), (.800, .085, .009)]); q([(.510, -.130, .008), (.600, -.092, .020), (.700, -.110, .018), (.795, -.150, .008)])
    return d

def eye2(d, x, y, w, h, ang, t=.10, k="black", in_="blue"):
    """Long eye: black ovoid, a coloured ring, a cream field, black pupil under a lid."""
    q = d.loc(x, y, ang); T = t*w
    d.ov(k, x, y, w, h, ang); d.ov(k, *q(0, -T*.15), w-2*T, h-1.9*T, ang, cut=True)
    a, b, g = w-2*T, h-1.9*T, T*.26
    d.ov(in_, *q(0, -T*.15), a-2*g, b-2*g, ang); d.ov(in_, *q(0, -T*.25), a-2*g-1.35*T, b-2*g-1.0*T, ang, cut=True)
    u, v = a-2*g-1.35*T, b-2*g-1.0*T
    d.st("cream", [(*q(-u*.42, -T*.40), .012), (*q(-u*.24, -T*.28), v*.32), (*q(0, -T*.22), v*.40), (*q(u*.24, -T*.28), v*.32), (*q(u*.42, -T*.40), .012)])
    d.ov(k, *q(0, -T*.10), v*.95, v*.62, ang, late=True)
def d_low():
    """Right half of the low house's front, real metres; wall top 3.60-.44x, door jamb to .66, lintel top 2.02."""
    d = Des(); k = "black"
    eye2(d, 1.60, 2.36, 1.46, .74, -21)
    # forehead: a little crested brow between the eyes
    d.st(k, [(0, 2.99, .060), (.26, 2.955, .058), (.47, 2.82, .056), (.56, 2.62, .040), (.55, 2.45, .016)]); d.ov("red", 0, 2.665, .74, .40); d.ov("red", 0, 2.645, .50, .235, cut=True); d.ov("blue", 0, 2.640, .42, .165); d.ov(k, 0, 2.645, .17, .09, late=True)
    d.st("red", [(0, 3.13, .040), (0, 3.22, .026)]); d.st(k, [(.19, 3.105, .036), (.210, 3.18, .018)]); d.st("red", [(.37, 3.02, .036), (.405, 3.095, .016)])
    # one black line swings from the door out under the eye and round its end
    d.st(k, [(0, 2.29, .055), (.35, 2.275, .060), (.72, 2.13, .068), (1.10, 1.93, .072), (1.60, 1.70, .078), (2.10, 1.53, .080), (2.55, 1.45, .078), (2.86, 1.52, .070), (2.985, 1.76, .060), (2.94, 2.02, .040), (2.80, 2.17, .014)], m=2)
    d.st("red", [(.665, 2.90, .012), (.71, 2.76, .040), (.715, 2.60, .044), (.69, 2.44, .014)])
    d.st("red", [(.56, 2.30, .020), (.70, 2.27, .045), (.90, 2.12, .030), (1.10, 2.045, .010)])
    d.st("red", [(1.62, 1.895, .012), (1.95, 1.755, .062), (2.30, 1.695, .100), (2.60, 1.720, .125), (2.745, 1.86, .085), (2.74, 2.02, .020)], m=2); d.st("red", [(2.00, 1.80, .010), (2.32, 1.725, .030), (2.60, 1.745, .050), (2.68, 1.80, .030)], cut=True)
    # fin: a joint by the door, long blades sweeping out along the sill
    d.ov(k, 1.06, 1.36, .66, .62, -16); d.ov(k, 1.06, 1.345, .50, .455, -16, cut=True); d.ov("red", 1.06, 1.345, .455, .41, -16); d.ov("red", 1.06, 1.34, .28, .225, -16, cut=True); d.ov("cream", 1.06, 1.34, .235, .18, -16); d.ov(k, 1.06, 1.35, .12, .085, -16, late=True)
    def blade(p, r, fill, split):
        """A curved blade: black, hollowed, coloured heart, split from the root."""
        d.st(k, [(x, y, r*f) for (x, y), f in zip(p, (.55, .95, 1.0, .72, .12))], m=2); d.st(k, [(x, y, max(.01, r*f-.055)) for (x, y), f in zip(p[:4], (.55, .95, .98, .55))], cut=True, m=2)
        d.st(fill, [(x, y, max(.008, r*f-.080)) for (x, y), f in zip(p[:4], (.55, .95, .98, .45))], m=2)
        if split: d.st(fill, [(p[0][0], p[0][1], r*.30), (p[1][0], p[1][1], r*.26), (p[2][0], p[2][1], .008)], cut=True)
    blade([(1.50, 1.38), (1.85, 1.24), (2.25, 1.13), (2.62, 1.12), (2.97, 1.24)], .175, "red", True)
    blade([(1.36, .98), (1.72, .84), (2.15, .74), (2.60, .76), (2.99, .94)], .185, "blue", True)
    blade([(.80, .93), (.90, .74), (1.12, .58), (1.45, .49), (1.80, .46)], .150, "red", False)
    d.st("red", [(2.20, .455, .010), (2.50, .47, .050), (2.80, .56, .055), (2.98, .68, .020)])
    return d
def d_thunder():
    """Right half of the feast house's front, real metres: wall top 4.80-.56x, door ring centre 1.38, half .76 x 1.12; clear to x 2.90."""
    d = Des(); k = "black"
    # head: eyes, hooked beak over the ring, curled horns
    d.eye(.50, 3.27, .80, .47, 7, line=.12)
    d.st(k, [(1.00, 3.12, .014), (.93, 3.38, .038), (.70, 3.585, .056), (.40, 3.60, .062), (.16, 3.47, .066), (.055, 3.24, .070), (.0, 2.98, .085), (0, 2.76, .075), (0, 2.62, .030)], m=2)
    d.st("red", [(.115, 2.975, .012), (.20, 2.92, .050), (.32, 2.90, .062), (.44, 2.94, .040), (.50, 3.00, .010)]); d.st("red", [(.23, 2.93, .012), (.32, 2.918, .024), (.40, 2.94, .008)], cut=True)
    d.st(k, [(.14, 2.70, .018), (.34, 2.735, .042), (.56, 2.71, .046), (.74, 2.58, .044), (.86, 2.38, .040)])
    d.st("red", [(.09, 3.70, .050), (.13, 3.93, .072), (.30, 4.12, .080), (.54, 4.12, .074), (.70, 3.97, .064), (.66, 3.80, .050), (.51, 3.79, .034), (.47, 3.87, .014)], m=2)
    # wing: the great shoulder ovoid, arm line over it, long feathers under it
    d.eye(1.92, 2.52, 1.42, .92, -9, line=.13)
    d.st(k, [(1.10, 3.28, .014), (1.30, 3.33, .052), (1.70, 3.24, .070), (2.20, 3.06, .074), (2.62, 2.80, .068), (2.83, 2.45, .058), (2.86, 2.10, .044), (2.80, 1.92, .016)], m=2)
    d.st("red", [(1.13, 2.62, .012), (1.13, 2.90, .055), (1.24, 3.10, .070), (1.42, 3.13, .030), (1.56, 3.10, .008)])
    d.st("red", [(1.55, 3.50, .012), (1.78, 3.46, .058), (2.10, 3.36, .070), (2.44, 3.18, .058), (2.70, 2.97, .014)]); d.st("red", [(1.85, 3.445, .008), (2.08, 3.37, .028), (2.32, 3.255, .008)], cut=True)
    d.st("blue", [(1.18, 3.55, .012), (1.27, 3.65, .046), (1.42, 3.67, .050), (1.56, 3.62, .014)])
    d.st(k, [(.93, 2.10, .012), (1.10, 1.95, .050), (1.60, 1.90, .056), (2.10, 1.86, .056), (2.60, 1.83, .054), (2.84, 1.92, .030)], m=2)
    d.u(1.13, 1.88, 1.36, .43, -93, t=.15, fill="blue"); d.u(1.62, 1.82, 1.36, .45, -90, t=.15, fill="red"); d.u(2.12, 1.78, 1.30, .45, -88, t=.15, fill="blue"); d.u(2.61, 1.76, 1.24, .43, -87, t=.15, fill="red")
    # the tips are marked by a small ovoid each
    for x, y, c in ((1.375, .56, "red"), (1.87, .54, "blue"), (2.375, .53, "red")): d.st(c, [(x-.055, y-.03, .010), (x, y+.10, .040), (x+.055, y-.03, .010)])
    return d
def flat():
    from PIL import Image
    sh = lambda d, dy: (lambda e: ([setattr(e, q, {k: [("st", [(x, y+dy, r) for x, y, r in i[1]]) if i[0] == "st" else (i[0], i[1], i[2]+dy, *i[3:]) for i in v] for k, v in getattr(d, q).items()}) for q in "abc"], e)[1])(Des())
    ims = [sh(d_low(), -1.85).raster(6.2, 3.2, 130), sh(d_thunder(), -2.3).raster(6.0, 4.3, 130), d_gpost().raster(.36, .84, 420, mirror=False), d_gbeam(None).raster(1.75, .42, 420)]
    o = Image.new("RGB", (1620, 980)); [o.paste(Image.fromarray(i), p) for i, p in zip(ims, ((0, 0), (820, 0), (0, 580), (200, 580)))]
    o.save(ROOT/"_scratch/he40/flat.png"); print([f.count() for f in (d_low(), d_thunder(), d_gpost(), d_gbeam(None))])


# ---------------------------------------------------------------- the gate in the palisade
def groove(d, z, dep, n, c="#54321c"):
    """The design as grooves of depth dep in the face at z (a cutter group)."""
    o = [i for i in d.a["black"] if i[0] == "ov"]; s = [i for i in d.a["black"] if i[0] == "st"]
    return grp(n, [grp("rings", d.prims(o, c, z, dep*2)), grp("islands", d.prims(d.c["black"], c, z, .3), mode="sub"), *d.prims(s, c, z+.004, .1)])
def gate_palisade_carved():
    X, px, hw, H = 2.27, 1.06, .21, 3.62; red = "#9a5b3a"; D = .38
    post = [box("post", [px, H/2, 0], [2*hw, H, D], red, round=.02), box("neck", [px, H-.13, 0], [1, .016, 1], WD, mode="seam", blend=.016), box("cap", [px, H+.0, 0], [2*hw+.03, .20, D+.03], "#ad7a50", bevel=.0, round=.12, cone=.10),
            grp("butt", [box("wet", [px, .24, 0], [2*hw+.025, .48, D+.025], "#7f7a58", round=.05), box("wet2", [px, .54, 0], [2*hw+.012, .16, D+.012], "#8d6a4a", round=.04)]),
            grp("carving", [grp("links", [groove(d_gpost(), 0, .030, "g")], at=[px, 1.94, D/2], repeat=lin(1, 3, 1, 0, .84, 0))], mirror="z", mode="sub")]
    yc, Rm = 2.92-3.55+.12, 3.55                                     # the beam is a band of a wide circle: its middle line is .12 higher in the middle than at the posts
    bend = lambda x, y: (x, y-(Rm-math.sqrt(Rm*Rm-x*x)), -math.degrees(math.asin(x/Rm)))
    beam = [grp("beam", [cyl("top", [0, yc, 0], Rm+.225, .28, "#a5673f", axis="z"), cyl("under", [0, yc, 0], Rm-.225, 1, "#a5673f", axis="z", mode="sub"), bx("span", -px, px, 2.3, 3.6, -1, 1, "#a5673f", mode="intersect"),
                          grp("carving", [grp("half", [groove(d_gbeam(bend), 0, .028, "g")], at=[0, 3.04, .14], mirror="x")], mirror="z", mode="sub")]),
            grp("tenons", [bx("tenon", px, px+hw+.32, 2.64, 3.02, -.115, .115, "#ad7a50", .04), cyl("wedge_peg", [px+hw+.10, 2.83, 0], .035, .34, WL, axis="z", round=.1)], mirror="x")]
    side = lambda s: [s*(px+hw+PIT*(i+.5)) for i in range(5)]
    hx, hz = .775, -.09
    wood = [grp("posts", post, mirror="x"), *beam, *stakes(sorted(side(-1)), 21), *stakes(side(1), 33),
            *[grp(f"pivot_block{y}", [bx("block", hx-.10, px-hw+.02, y, y+.13, hz-.10, hz+.10, "#84603f", .12)]) for y in (.10, 2.17)]]
    # the leaf, drawn shut from its pole towards -x, then swung open to the back
    rn = random.Random(3); xs = [-.17-.232*i for i in range(7)]
    leaf = [cyl("harr", [0, 1.21, 0], .062, 2.32, "#7b5a3b", round=.1)]
    leaf += [box(f"plank{i}", R([x, (h := 2.02+(.05, .12, .03, .10, .16, .06, .11)[i])/2+.07, 0]), R([.222, h, .062 if i % 2 else .075]), BARK[(i+rn.randrange(2)) % 4], round=.10) for i, x in enumerate(xs)]
    leaf += [bx("ledge", -1.66, .02, y-.07, y+.07, .025, .095, "#7b5a3b", .12) for y in (.42, 1.80)]+[box("brace", [-.82, 1.11, .055], [1.86, .12, .055], "#7b5a3b", round=.12, rotate=[0, 0, -40])]
    leaf += [grp("pegs", [cyl("peg", [0, 0, 0], .024, .05, WL, axis="z", round=.2)], at=[-.865, y, .10], repeat=lin(4, 1, 1, .464, 0, 0)) for y in (.42, 1.80)]
    door_ = [grp("leaf", [grp("swung", leaf, rotate=[0, -68, 0])], at=[hx, 0, hz])]
    rope = ropes(-X, -px-hw)+ropes(px+hw, X)
    t = tg("gate", ["palisade gate", "stockade gate", "village gate", "carved gate", "gateway", "fort gate"], "ground", {"Wood": 0}, sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}},
           parts={"leaf": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [hx, 0, hz], "axis": [0, 1, 0]}})
    t["layers"].update({"Wood_door": CEDAR, "Rope": ROPE})
    return ("Gate for the palisade: same stakes, pitch, ropes and centre line, five stakes at each side, ends flat. Mass: two square cedar posts on damp grey-green butts, a cambered beam, one band of a wide circle, tenoned through them and pegged outside. Cut: on front and back the design is sunk as swelling lines: a round face with feathers and an ovoid at each side on the beam, a chain of ovoid eyes and scrolls up the posts; no paint. Moving: one ledged and braced plank leaf that turns on its own pole in two blocks, shown open to the back.",
            t, [L("Wood", wood, .82), L("Wood_door", door_, .85), L("Rope", rope, .9)])


# ---------------------------------------------------------------- houses: hollow hall under two board slopes, ridge along z, front at +Z
def hall(X, Z, E, PK, t, c, seams, holes, fl=.12):
    a = math.degrees(math.atan2(PK-E, X))
    clip = lambda up: [box("slope", R([-s*10*sin(a), PK+up-10*cos(a), 0]), [30, 20, 40], c, rotate=R([0, 0, -s*a]), mode="intersect") for s in (1, -1)]
    return grp("walls", [bx("mass", -X, X, .02, PK, -Z, Z, c), *clip(0), box("board_joints", [0, 3, 0], [.014, 9, 40], GR, mode="seam", repeat=lin(int(2*X/seams), 1, 1, seams, 0, 0)) | {"blend": .020},
                         grp("inside", [bx("room", -X+t, X-t, fl, PK, -Z+t, Z-t, "#4a3020"), *clip(-.10)], mode="sub"), *holes])
def side_boards(X, Z, y0, y1, w=.36, c=("#8d6749", "#7f5c41")):
    """Raised boards on both long sides and the back, every other one proud."""
    n = int(2*Z/(2*w)); return [box("side_boards", [X, (y0+y1)/2, 0], [.07, y1-y0, w-.02], c[0], repeat=lin(1, 1, n, 0, 0, 2*w), mirror="x"), box("side_boards2", [X, (y0+y1)/2, 0], [.035, y1-y0, w-.02], c[1], repeat=lin(1, 1, n+1, 0, 0, 2*w), mirror="x")] if n % 2 else \
        [box("side_boards", [X, (y0+y1)/2, 0], [.07, y1-y0, w-.02], c[0], repeat=lin(1, 1, n-1, 0, 0, 2*w), mirror="x"), box("side_boards2", [X, (y0+y1)/2, 0], [.035, y1-y0, w-.02], c[1], repeat=lin(1, 1, n, 0, 0, 2*w), mirror="x")]
def roof(X, E, PK, z0, z1, over, rows, seed, hole=None, pal=("#7d6049", "#8b6c52", "#6f5440", "#93745a"), w=.34, t=.07):
    a = math.degrees(math.atan2(PK-E, X)); ye = E-over*tan(a); zc = (z0+z1)/2; h = (z1-z0)/2
    k = [grp("slopes", shingles("s", X+over, ye, PK, -h, h, rows, seed, t=t, pal=pal, w=w), at=[0, 0, zc], rotate=[0, 90, 0]),
         *[box(f"ridge_board{s}", R([s*.15, PK+.125, zc]), R([.40, .07, 2*h+.10]), pal[s > 0], round=.08, rotate=R([0, 0, -s*a*.85])) for s in (1, -1)]]
    return grp("roof", k+([bx("smoke_hole", *hole, WD, mode="sub")] if hole else []))
def on_slope(X, E, PK, x, up=0): a = math.atan2(PK-E, X); return R([x+up*math.sin(a), PK-x*(PK-E)/X+up*math.cos(a)]), math.degrees(a)
def barge(X, E, PK, z, over, h, t, c, dy=-.02, **k):
    """Pair of bargeboards under the roof's edge, standing at z."""
    a = math.degrees(math.atan2(PK-E, X)); ln = (X+over)/cos(a)
    return grp("barge", [grp("turned", [bx("board", -.4, ln, -h, 0, -t/2, t/2, c, .06)], at=R([0, PK+dy, z]), rotate=R([0, 0, -a]))], mirror="x", **k)

def house_painted_face():
    X, Z, E, PK = 3.36, 3.45, 2.12, 3.60; dw, dh, y0 = .94, 1.72, .14; zf = Z; FR = "#84603f"; FL = "#a2805f"
    hole = lambda: bx("doorway", -dw/2, dw/2, y0, y0+dh, Z-.6, Z+.6, WD, mode="sub")
    vz = -.55                                                        # the smoke vent stands on the ridge
    wood = [hall(X, Z, E, PK, .14, "#a87345", .42, [hole(), bx("smoke_hole", -.42, .42, PK-1, PK+1, vz-.55, vz+.55, WD, mode="sub")], fl=.13), *side_boards(X, Z, .2, E-.02),
            grp("gable_boards", [bx("lap", 0, X, 0, 9, zf-.05, zf+.028, "#8f6845"), *[box("slope", R([-10*sin(23.77), PK-10*cos(23.77), 0]), [30, 20, 40], "#8f6845", rotate=[0, 0, -23.77], mode="intersect")],
                                 grp("below", [box("line", R([-10*sin(23.77), PK-.33-10*cos(23.77), 0]), [30, 20, 40], "#8f6845", rotate=[0, 0, -23.77])], mode="sub")], mirror="x"),
            bx("sill_f", -X-.05, X+.05, 0, .30, Z-.10, Z+.13, "#8a7457", .06), bx("sill_b", -X-.05, X+.05, 0, .28, -Z-.10, -Z+.1, "#8a7457", .06), bx("sill_s", X-.08, X+.12, 0, .28, -Z-.1, Z+.1, "#8a7457", .06, mirror="x"),
            grp("corner_posts", [bx("post", X-.27, X+.08, 0, E-.08, Z-.22, Z+.12, FR, .05)], mirror="xz"), bx("plate", X-.12, X+.12, E-.26, E-.09, -Z-.42, Z+.42, FR, .06, mirror="x"), bx("ridge_beam", -.14, .14, PK-.32, PK-.03, -Z-.40, Z+.40, FR, .08),
            bx("back_post", 1.05, 1.31, .2, PK-1.31*(PK-E)/X-.06, -Z-.09, -Z+.05, FR, .05, mirror="x"),
            bx("jamb", dw/2, dw/2+.17, y0, y0+dh+.02, Z-.12, Z+.14, FL, .06, mirror="x"), bx("lintel", -dw/2-.28, dw/2+.28, y0+dh, y0+dh+.17, Z-.12, Z+.18, FL, .08), bx("threshold", -dw/2-.17, dw/2+.17, 0, y0+.02, Z-.2, Z+.20, FR, .08),
            bx("step", -.72, .72, 0, .10, Z+.13, Z+.62, FL, .08), barge(X, E, PK, Z+.36, .42, .22, .07, "#7b5a3f"), barge(X, E, PK, -Z-.36, .42, .22, .07, "#7b5a3f"),
            roof(X, E, PK, -Z-.42, Z+.42, .42, 7, 3, (-.42, .42, PK-1, PK+1, vz-.55, vz+.55))]
    # vent: a low box over the hole with a little lifted roof, open at both ends
    v = [bx("side", .46, .56, PK-.30, PK+.36, -.62, .62, FR, .05, mirror="x"), bx("sleeper", -.56, .56, PK-.05, PK+.15, .54, .64, FR, .05, mirror="z")]
    v += [grp("cap", [grp("turned", [bx("cap_board", -.05, 1.02, 0, .065, -.95, .95, "#8b6c52", .06), box("cap_joint", [.5, .06, 0], [2, .05, .016], "#3f2a1c", mode="sub", repeat=lin(1, 1, 5, 0, 0, .34))], at=[0, PK+.62, 0], rotate=[0, 0, -23.8])], mirror="x"), bx("cap_beam", -.06, .06, PK+.46, PK+.66, -.90, .90, FR, .08), bx("cap_post", -.06, .06, PK+.05, PK+.5, .52, .62, FR, .05, mirror="z")]
    wood.append(grp("vent", v, at=[0, 0, vz]))
    lay = {"Wood": wood}
    for n, g in flat_layers(d_low(), 0, {"black": .034, "red": .026, "blue": .022, "cream": .022}).items(): lay[n] = [grp("both", [grp("on_wall", g, at=[0, 0, zf])], mirror="x")]
    t = tg("house", ["plank house", "longhouse", "cedar house", "painted house", "big house", "home"], "ground", lay, parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-dw/2, 0, Z]), "axis": [0, 1, 0]}},
           sockets={"smoke": {"for": "smoke", "at": R([0, PK+.33, vz+.64]), "dir": [0, 0, 1], "size": .7}})
    t["layers"]["Wood_door"] = CEDAR
    return ("Low plank house. Mass: one broad hall, cut by two flat roof planes and hollowed out, bare inside; board joints are seams, raised boards on the long sides one repeat. Added: sills, corner posts, plates and ridge beam whose ends carry the bargeboards, seven courses of roof boards, a vent with its own lifted roof over the smoke hole. The front carries one low, wide face of our own, half and mirrored: two long cream eyes that lie along the roof slope, a crested brow, one black line that swings from the door round the eyes, and fins of three curved blades along the sill. Moving: plank door.",
            t, LL(lay)+[L("Wood_door", door(0, Z+.02, dw-.02, dh-.02, y0+.01), .82)])


# ---------------------------------------------------------------- beings on round logs (units: log radius .30, head .58 high over a body of about .74)
def arms(P, y, c=RED, k="r", top=.68, hand=.46, claw=BLK, spread=30, n=4):
    P.bands(k, "arm", [[(86, y+top-.02, .060), (82, y+top-.17, .074), (68, y+hand-.10, .066), (48, y+hand-.09, .054), (spread+4, y+hand-.02, .046)]], .036, c)
    P.bands("w", "fingers", [[(spread-i*8, y+hand+.045, .025), (spread-1-i*8, y+hand-.045, .024)] for i in range(n)], .066, WL)
    if claw: P.bands("k", "claws", [[(spread-1-i*8, y+hand-.055, .017), (spread-2-i*8, y+hand-.095, .010)] for i in range(n)], .072, claw)
def legs(P, y, c=W, k="w", joint="b"):
    P.bands(k, "leg", [[(84, y+.09, .070), (80, y+.22, .084), (60, y+.27, .086), (42, y+.19, .070), (35, y+.08, .056)]], .046, c)
    P.bands("w", "toes", [[(20+i*12, y+.062, .029), (20+i*12, y+.030, .029)] for i in range(3)], .080, WL)
    for kk, w_, r_, q, cc in (("k", 8, .055, .056, BLK), (joint, 6, .032, .064, TEAL if joint == "b" else RED)): P.bands(kk, "joint", [[(66-w_, y+.215, r_), (66+w_, y+.215, r_)]], q, cc)
def ear(P, h, x=.175, lean=.03, l=.30, r=.088, c=W, k="w"):
    """Upright ears standing free over the top of the pole, bowls painted red."""
    P.l[k].append(grp("ears", [spl("ear", [(x, h-.08, .07, r), (x+lean, h+l*.45, .075, r*.88), (x+lean*1.2, h+l, .06, r*.28)], c), box("front", [x, h, .06], [1, 2, .13], c, mode="intersect")], mirror="x"))
    P.l["r"].append(grp("ear_bowls", [spl("bowl", [(x, h+.02, .10, r*.45), (x+lean, h+l*.45, .10, r*.50), (x+lean*1.1, h+l*.78, .10, r*.16)], RED), box("front", [x, h, .10], [1, 2, .07], RED, mode="intersect")], mirror="x"))
def wolf(P, y):
    P.R = .30; P.body(y+.02, .74); legs(P, y); arms(P, y)
    P.bands("b", "chest", [[(0, y+.60, .026), (12, y+.65, .024), (20, y+.72, .012)]], .020, TEAL)
    h = y+.76; r = P.R = .322; w = P.l["w"]
    w.append(cyl("head", [0, h+.28, 0], r, .58, W, round=.20))
    P.face(h, (37, .375, .096, .044, 13), ((3, .400, .028), (16, .455, .046), (38, .505, .052), (60, .495, .040), (84, .40, .014)), (.29, .19, .19), .044)
    w.append(grp("snout", [box("upper", [0, h+.235, r+.075], [.255, .150, .44], W, round=.45, rotate=[7, 0, 0]), box("bridge", [0, h+.330, r-.03], [.165, .20, .20], W, round=.5, rotate=[-32, 0, 0], blend=.03), box("jaw", [0, h+.070, r+.035], [.235, .085, .36], W, round=.45),
                           ball("nostril", [.070, h+.250, r+.278], [.070, .056, .09], GR, mode="sub", mirror="x")]))
    P.l["k"].append(grp("nose", [ball("pad", [0, h+.285, r+.262], [.150, .070, .085], BLK)]))
    P.l["r"].append(box("tongue", [0, h+.130, r+.015], [.170, .075, .36], RED, round=.3))
    P.l["c"] += [box("teeth", [.098, h+.140, r+.045], [.026, .060, .040], CRM, round=.3, repeat=lin(1, 1, 5, 0, 0, .056), mirror="x"), spl("fang", [(.082, h+.180, r+.215, .026), (.084, h+.095, r+.212, .010)], CRM, mirror="x")]
    P.bands("r", "lips", [[(26, h+.120, .036), (46, h+.122, .032), (64, h+.170, .022), (74, h+.225, .010)]], .030, RED)
def beaver(P, y):
    P.R = .30; P.body(y+.02, .74); legs(P, y, RED, "r"); arms(P, y, W, "w", hand=.52, spread=36, n=4)
    # the gnawed stick in its paws, the hatched tail turned up before it
    P.l["w"].append(grp("stick", [cyl("rod", [0, y+.515, .335], .036, .60, "#cda06c", axis="x", round=.1), ball("bite", [.115, y+.55, .35], [.09, .05, .09], WL, mode="sub", mirror="x")]))
    P.l["k"].append(grp("tail", [box("paddle", [0, y+.225, .315], [.250, .065, .42], BLK, bevel=.85, rotate=[90, 0, 0]), *[box("hatch", [0, 0, 0], [.013, 1, .03], CRM, mode="sub", repeat=lin(6, 1, 1, .066, 0, 0)) | {"at": R([0, y+.225, .350]), "rotate": [0, 0, a]} for a in (42, -42)]]))
    h = y+.76; r = P.R = .322; w = P.l["w"]
    w.append(cyl("head", [0, h+.27, 0], r, .56, W, round=.24))
    P.face(h, (37, .375, .092, .048, 5), ((3, .425, .030), (16, .475, .048), (38, .500, .052), (60, .465, .040), (84, .36, .014)), (.28, .19, .19), .044)
    w.append(grp("muzzle", [ball("cheek", [.090, h+.205, r+.020], [.235, .190, .22], W, mirror="x"), box("bridge", [0, h+.32, r-.02], [.150, .20, .15], W, round=.5, rotate=[-22, 0, 0], blend=.02), ball("pit", [0, h+.055, r+.05], [.24, .17, .17], GR, mode="sub")]))
    P.l["k"].append(ball("nose", [0, h+.278, r+.105], [.150, .090, .10], BLK)); P.l["r"].append(ball("nostril", [.036, h+.270, r+.145], [.034, .026, .03], RED, mirror="x"))
    P.l["c"].append(box("incisor", [.040, h+.080, r+.070], [.072, .185, .046], CRM, round=.25, mirror="x"))
    P.bands("r", "lips", [[(0, h-.020, .022), (24, h-.012, .024), (42, h+.035, .024), (54, h+.110, .022)]], .040, RED); P.bands("k", "cheek_line", [[(54, h+.06, .010), (68, h+.14, .024), (80, h+.24, .020), (88, h+.30, .008)]], .016, BLK)
    P.bands("w", "ear", [[(76, h+.50, .044), (78, h+.545, .044)]], .070, W); P.bands("r", "ear_bowl", [[(76, h+.505, .020), (78, h+.540, .020)]], .080, RED)
def owl(P, y):
    P.R = .30; P.body(y+.02, .74)
    for i, (k, c) in enumerate((("b", TEAL), ("k", BLK), ("b", TEAL))): P.bands(k, "feather", [[(44+i*20, y+.56, .044), (39+i*20, y+.32, .052), (37+i*20, y+.12-.02*i, .044), (35+i*20, y+.02-.02*i, .014)]], .038-.004*i, c)
    P.bands("k", "shoulder", [[(40, y+.60, .052), (62, y+.63, .070), (88, y+.61, .060)]], .056, BLK); P.bands("r", "shoulder_red", [[(48, y+.612, .022), (64, y+.632, .032), (82, y+.618, .022)]], .066, RED)
    P.bands("w", "breast", [[(0, y+.58, .11), (0, y+.30, .10)]], .012, WL)
    P.bands("r", "chevrons", [[(0, y+v, .024), (11, y+v+.035, .020), (20, y+v+.09, .010)] for v in (.50, .39, .28)], .024, RED)
    P.bands("y", "talons", [[(9+i*11, y+.145, .026), (8+i*11, y+.075, .027), (8+i*11, y-.0, .012)] for i in range(3)], .064, YEL)
    h = y+.76; r = P.R = .325; w = P.l["w"]
    w.append(cyl("head", [0, h+.28, 0], r, .58, W, round=.20))
    d = Des(); d.ov("black", 0, 0, .315, .330, bow=.5, rd=.95); d.ov("black", 0, 0, .265, .280, bow=.5, rd=.95, cut=True); d.ov("cream", 0, 0, .250, .262, bow=.5, rd=.95)
    for a in range(0, 180, 45): d.st("cream", [(-.14*cos(a+20), -.14*sin(a+20), .008), (.14*cos(a+20), .14*sin(a+20), .008)], cut=True)
    P.wrap(d, 34, h+.275, "disc", .018)
    P.R = r; P.eyes.append((34, h+.280, .070, .062, 0, r+.006))
    P.bands("k", "brow", [[(0, h+.335, .030), (12, h+.420, .044), (32, h+.500, .054), (56, h+.555, .046), (78, h+.575, .018)]], .046, BLK)
    P.l["y"].append(grp("beak", [spl("hook", [(0, h+.330, r-.05, .066), (0, h+.265, r+.060, .062), (0, h+.165, r+.100, .044), (0, h+.085, r+.080, .014)], YEL), ball("nostril", [.050, h+.275, r+.075], [.030, .026, .05], BLK, mode="sub", mirror="x")]))
    P.bands("r", "lips", [[(0, h+.050, .024), (24, h+.058, .024), (48, h+.080, .018), (62, h+.12, .008)]], .026, RED)
def otter(P, y):
    P.R = .30; P.body(y+.02, .74); legs(P, y, W, "w", "r"); arms(P, y, TEAL, "b", hand=.47, spread=35, n=3, claw=None)
    # a sea urchin held on the breast
    P.l["r"].append(grp("urchin", [ball("shell", [0, y+.475, .305], [.245, .215, .20], RED), box("ribs", [0, y+.475, .40], [.012, .07, .10], CRM, mode="sub", repeat=rad(9, .080, "z")), cyl("eye", [0, y+.475, .40], .022, .10, CRM, axis="z", mode="sub")]))
    P.bands("w", "tail", [[(0, y+.30, .030), (0, y+.18, .058), (0, y+.06, .060), (0, y+.035, .056)]], .040, "#94603a")
    h = y+.76; r = P.R = .322; w = P.l["w"]
    w.append(cyl("head", [0, h+.27, 0], r, .55, W, round=.34))
    P.face(h, (36, .350, .086, .046, -4), ((4, .435, .022), (18, .462, .038), (38, .462, .042), (58, .415, .032), (74, .34, .012)), (.27, .19, .19), .040)
    w.append(grp("muzzle", [ball("cheek", [.080, h+.175, r-.005], [.230, .170, .20], WL, mirror="x"), box("bridge", [0, h+.29, r-.045], [.170, .20, .13], W, round=.5, rotate=[-18, 0, 0], blend=.025)]))
    P.l["k"] += [box("nose", [0, h+.248, r+.072], [.140, .078, .075], BLK, round=.6), spl("mouth", [(0, h+.185, r+.075, .012), (.012, h+.130, r+.080, .013), (.075, h+.092, r+.080, .013), (.150, h+.105, r+.035, .013), (.195, h+.150, r-.03, .008)], BLK, mirror="x")]
    P.bands("k", "whiskers", [[(40, h+.19-.045*i, .010), (58, h+.205-.075*i, .013), (74, h+.21-.10*i, .008)] for i in range(3)], .030, BLK); P.bands("r", "chin", [[(0, h+.030, .024), (22, h+.034, .024), (40, h+.050, .010)]], .030, RED)
    P.bands("w", "ear", [[(82, h+.415, .040), (84, h+.45, .040)]], .062, W); P.bands("r", "ear_bowl", [[(82, h+.42, .018), (84, h+.447, .018)]], .072, RED)
def man_face(P, h, frown=0):
    r = P.R = .322; w = P.l["w"]; w.append(cyl("head", [0, h+.28, 0], r, .58, W, round=.18))
    P.face(h, (34, .355, .086, .040, 3+9*frown), ((5, .400-.02*frown, .022), (18, .452-.01*frown, .040), (38, .480+.03*frown, .046), (60, .455+.04*frown, .036), (78, .38+.05*frown, .012)), (.26, .175, .18), .040)
    w += [grp("nose", [box("wedge", R([0, h+.275, r+.015]), [.150, .28, .17], W, round=.22, cone=.52, rotate=[-15, 0, 0]), ball("wing", R([.056, h+.172, r+.040]), [.078, .068, .090], W, blend=.012, mirror="x"), ball("nostril", R([.044, h+.142, r+.062]), [.042, .030, .06], GR, mode="sub", mirror="x")])]
    P.bands("r", "lips", [[(0, h+.092, .017), (10, h+.096, .019), (26, h+.082, .016), (35, h+.058, .008)], [(0, h+.040, .019), (14, h+.040, .019), (27, h+.046, .014), (35, h+.056, .008)]], .036, RED)
    P.bands("w", "ear", [[(92, h+.40, .030), (96, h+.32, .042), (93, h+.21, .026)]], .046, W)


def crest_pole(low, high, ears):
    P = Post(.30); f = .27; top = f+2.64
    P.l["w"] += [cyl("log", [0, top/2, 0], .30, top-.02, W), cyl("foot", [0, f/2, 0], .372, f, "#94603a", round=.10), cyl("foot_line", [0, f-.045, 0], .385, .04, WD, round=.2)]
    low(P, f); high(P, f+1.33); ears(P, top+.02)
    return P.done()
def house_two_poles():
    X, Z, E, PK = 3.05, 2.70, 2.28, 3.42; dw, dh, y0 = .96, 1.78, .16; FR = "#84603f"; FL = "#a2805f"; px, pz, k = 1.42, Z+.52, 1.27
    a = math.degrees(math.atan2(PK-E, X))
    wood = [hall(X, Z, E, PK, .14, "#9c6239", .38, [bx("doorway", -dw/2, dw/2, y0, y0+dh, Z-.6, Z+.6, WD, mode="sub"), box("proud", [0, 2, Z], [.36, 9, .05], "#90593a", mode="sub", repeat=lin(8, 1, 1, .76, 0, 0))], fl=.14), *side_boards(X, Z, .2, E-.02, .36, ("#96623f", "#875638")),
            bx("sill_f", -X-.05, X+.05, 0, .26, Z-.10, Z+.13, FL, .06), bx("sill_b", -X-.05, X+.05, 0, .26, -Z-.10, -Z+.1, FL, .06), bx("sill_s", X-.08, X+.13, 0, .26, -Z-.1, Z+.1, FL, .06, mirror="x"),
            grp("corner_posts", [bx("post", X-.26, X+.10, 0, E-.08, Z-.20, Z+.16, FL, .05)], mirror="xz"),
            bx("back_post", .95, 1.19, .2, PK-1.19*(PK-E)/X-.06, -Z-.10, -Z+.05, FL, .05, mirror="x"),
            bx("jamb", dw/2, dw/2+.17, y0, y0+dh+.02, Z-.12, Z+.15, FL, .06, mirror="x"), bx("lintel", -dw/2-.36, dw/2+.36, y0+dh, y0+dh+.19, Z-.12, Z+.19, FL, .08), bx("threshold", -dw/2-.17, dw/2+.17, 0, y0+.02, Z-.2, Z+.22, FR, .08),
            # wall plates and ridge beam run out through the bargeboards and are pegged before them
            grp("plates", [cyl("plate", [X-.06, E-.17, 0], .155, 2*Z+1.36, FL, axis="z", round=.08), box("key", [X-.06, E-.13, Z+.60], [.13, .62, .085], FR, round=.12)], mirror="xz"), cyl("ridge_beam", [0, PK-.19, 0], .16, 2*Z+1.1, FR, axis="z", round=.08),
            barge(X, E, PK, Z+.46, .62, .30, .10, FL, dy=.02), barge(X, E, PK, -Z-.46, .62, .30, .10, FL, dy=.02), roof(X, E, PK, -Z-.50, Z+.42, .60, 4, 8, w=.31, pal=("#8b6f55", "#7c624a", "#977a5e", "#846850"))]
    loose = []
    for i, (x, z, l, r_) in enumerate(((1.7, .95, 1.9, 2), (-1.6, -.2, 1.7, -3))):
        s = 1 if x > 0 else -1; (u, v), A = on_slope(X, E, PK, abs(x), .165); loose.append(box(f"loose_board{i}", R([s*u, v, z]), [l, .06, .36], ("#a08468", "#94785c", "#a08468")[i], round=.08, rotate=R([0, r_, -s*A])))
    wood += loose
    lay = {"Wood": wood}
    put(lay, crest_pole(beaver, wolf, lambda P, h: ear(P, h)), at=[-px, 0, pz], size=k)
    put(lay, crest_pole(otter, owl, lambda P, h: ear(P, h, .200, .055, .27, .076, BLK, "k")), at=[px, 0, pz], size=k)
    lay["Wood"].append(grp("ties", [bx("tie", px-.13, px+.13, 2.40, 2.58, Z-.05, pz-.2, FR)], mirror="x"))
    t = tg("house", ["totem pole house", "plank house", "clan house", "longhouse", "cedar house", "big house"], "ground", lay, parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-dw/2, 0, Z]), "axis": [0, 1, 0]}})
    t["layers"]["Wood_door"] = CEDAR
    return ("Plank house with two poles before its front. Mass: a hall cut by two roof planes and hollowed out, bare inside; every other board of the front sunk. Log wall plates run out through the bargeboards and are keyed before them; four courses of roof boards, a few loose ones on top. Two round cedar poles, higher than the ridge, stand at both sides of the plank door, tied to the wall; each carries two beings that keep the log's cylinder: left a wolf with a long toothed snout over a beaver with gnawed stick and hatched tail, right an owl with ear tufts and folded wings over an otter with a sea urchin. Figures of our own. Moving: plank door.",
            t, LL(lay)+[L("Wood_door", door(0, Z+.02, dw-.02, dh-.02, y0+.01), .82)])


def feast_figure():
    """Corner post of the feast house: a standing man who holds a copper-shaped shield before him."""
    P = Post(.30); w = P.l["w"]; f = .16
    w += [cyl("log", [0, 1.02, 0], .30, 2.00, W), cyl("foot", [0, f/2, 0], .35, f, "#94603a", round=.1)]
    y = f; P.body(y+.02, 1.04)
    P.bands("w", "leg", [[(30, y+.42, .078), (32, y+.26, .080), (30, y+.10, .066)]], .040, W); P.bands("w", "foot_", [[(24, y+.045, .040), (40, y+.045, .040)]], .085, WL)
    P.bands("r", "kilt", [[(0, y+.46, .085), (30, y+.46, .085), (62, y+.47, .080), (92, y+.47, .06)]], .056, RED); P.bands("k", "fringe", [[(0, y+.385, .020), (30, y+.385, .020), (62, y+.395, .020), (92, y+.395, .020)]], .066, BLK)
    P.bands("w", "arm", [[(88, y+1.00, .070), (86, y+.82, .074), (74, y+.70, .066), (56, y+.70, .056), (46, y+.74, .046)]], .044, W)
    P.l["m"] = []; P.l["m"].append(grp("copper", [box("lower", [0, y+.66, .315], [.250, .30, .075], "#b4683c", round=.12), box("upper", [0, y+.90, .315], [.44, .30, .075], "#b4683c", round=.12), box("flare", [.255, y+.79, .315], [.16, .36, .2], "#b4683c", rotate=[0, 0, -24], mode="sub", mirror="x"),
                                   box("ridge_h", [0, y+.79, .357], [.5, .020, .03], "#5f321c", mode="sub"), box("ridge_v", [0, y+.62, .357], [.020, .32, .03], "#5f321c", mode="sub")]))
    P.bands("w", "fingers", [[(40-i*1.0, y+.80-.042*i, .024), (26, y+.80-.042*i, .022)] for i in range(4)], .092, WL)
    man_face(P, y+1.08)
    w += [cyl("brim", [0, y+1.69, 0], .375, .085, WL, round=.4), cyl("crown", [0, y+1.79, 0], .25, .16, W, round=.1)]; P.l["k"].append(cyl("brim_line", [0, y+1.69, 0], .382, .024, BLK, round=.2))
    return P.done()
def house_longhouse_painted_big():
    X, Z, E, PK = 3.70, 3.80, 2.73, 4.80; FR = "#9a7049"; FL = "#ab8055"; cy = 1.38
    ell = lambda n, a, b, dp, c, z=Z, **k: S("cylinder", n, [0, cy, z], R([2*a, dp, 2*b]), c, rotate=[90, 0, 0], **k)
    a = math.degrees(math.atan2(PK-E, X))
    wood = [hall(X, Z, E, PK, .16, "#b98a57", .46, [ell("doorway", .60, .96, 1.4, WD, mode="sub"), bx("smoke_hole", .05, .93, PK-1.3, PK+1, -.99, -.01, WD, mode="sub")], fl=.13), *side_boards(X, Z, .2, E-.02, .40, ("#96714e", "#86643f")),
            bx("sill_f", -X-.05, X+.05, 0, .28, Z-.10, Z+.10, FL, .06), bx("sill_b", -X-.05, X+.05, 0, .28, -Z-.10, -Z+.1, FL, .06), bx("sill_s", X-.08, X+.13, 0, .28, -Z-.1, Z+.1, FL, .06, mirror="x"),
            grp("corner_posts", [bx("post", X-.40, X+.10, 0, E-.08, Z-.25, Z+.06, FR, .05)], mirror="xz"),
            *[grp(f"beam{i}", [cyl("log", R([x, PK-x*(PK-E)/X-.235, 0]), .185, 2*Z+1.36, FL, axis="z", round=.08), cyl("ring", R([x, PK-x*(PK-E)/X-.235, Z+.68]), .115, .03, WD, axis="z", mode="seam") | {"blend": .012}], mirror="x") for i, x in enumerate((.34, 1.98, X-.12))],
            bx("back_post", 1.20, 1.50, .2, PK-1.5*(PK-E)/X-.06, -Z-.10, -Z+.05, FR, .05, mirror="x"),
            bx("step", -.66, .66, 0, .16, Z+.12, Z+.60, FL, .10), roof(X, E, PK, -Z-.56, Z+.56, .55, 6, 12, (-.02, .98, PK-1.3, PK+1, -1.05, .05), w=.40, pal=("#9c8468", "#8b745a", "#a8906f", "#947c60"))]
    # smoke hole with a frame and a tilted board to windward
    (hx, hy), A = on_slope(X, E, PK, .50, .10)
    wood.append(grp("smoke_frame", [grp("frame", [box("curb", [0, .05, 0], [1.18, .26, 1.28], FR, round=.06), box("hole", [0, .1, 0], [.90, 1.2, 1.0], WD, mode="sub")]), box("shield", [-.52, .32, 0], [.075, .66, 1.36], "#a8906f", round=.1, rotate=[0, 0, -30]), {"name": "prop", "brush": "cylinder", "from": [-.40, .50, .45], "to": [.52, .12, .45], "radius": .045, "color": FL, "round": .2, "blend": 0}], at=[hx, hy, -.50], rotate=R([0, 0, -A])))
    lay = {"Wood": wood, "Wood_red": [barge(X, E, PK, Z+.50, .52, .30, .10, "#a5402f", dy=-.0), grp("door_ring", [ell("ring", .77, 1.13, .34, RED, Z+.06, round=.12), ell("way", .575, .935, 1.4, RED, mode="sub"), grp("groove", [ell("o", .690, 1.05, .05, "#6e2219", Z+.23), ell("i", .655, 1.015, .2, "#6e2219", Z+.23, mode="sub")], mode="sub")])]}
    for n, g in flat_layers(d_thunder(), 0, {"black": .034, "red": .026, "blue": .022, "cream": .022}).items(): lay.setdefault(n, []).append(grp("both", [grp("on_wall", g, at=[0, 0, Z])], mirror="x"))
    for n, g in put({}, feast_figure(), size=1.12).items(): lay.setdefault(n, []).append(grp("figures", [grp("right", g, at=[X-.30, 0, Z+.28])], mirror="x"))
    t = tg("house", ["feast house", "longhouse", "big house", "potlatch house", "plank house", "clan house"], "ground", lay, sockets={"smoke": {"for": "smoke", "at": R([hx+.1, hy+.2, -.5]), "size": .9}}); t["layers"]["Copper"] = Mt("copper", hollow=True)
    copper = lay.pop("Copper")
    return ("Great feast house. Mass: a high hall cut by two roof planes and hollowed out, bare inside, with an oval way in through a thick red ring. Six roof beams, whole logs, run the length of the house and show their ends under red bargeboards; six courses of roof boards; a framed smoke hole with a tilted shield. One thunderbird of our own covers the gable, half and mirrored: hooked head with curled red horns over the door, wings to both sides with a great eye in each shoulder and four long feathers. Two corner figures: men in brimmed hats who hold a copper-shaped shield.",
            t, LL(lay)+[L("Copper", copper, .45, .8)])


# ---------------------------------------------------------------- gate of two poles
STAIN = "#a65a3e"
def tier_legs(P, y):
    P.R = .30; P.body(y+.02, .48)
    P.bands("r", "leg", [[(10, y+.07, .044), (12, y+.23, .052), (24, y+.38, .066), (44, y+.40, .074), (62, y+.30, .074), (72, y+.12, .066)]], .046, STAIN); P.bands("w", "shin", [[(40, y+.20, .052), (42, y+.07, .044)]], .020, W)
    P.bands("w", "toes", [[(5+i*11, y+.045, .026), (5+i*11, y+.022, .026)] for i in range(2)], .076, WL)
def tier_arms(P, y):
    P.R = .30; P.body(y+.02, .46)
    P.bands("r", "arm", [[(92, y+.42, .056), (66, y+.42, .062), (40, y+.42, .062), (0, y+.42, .058)], [(92, y+.10, .050), (76, y+.24, .062), (52, y+.27, .064), (34, y+.18, .052)]], .046, STAIN)
    P.bands("w", "fingers", [[(32-i*9, y+.155, .024), (30-i*9, y+.045, .022)] for i in range(3)], .062, WL)
def goggle(P, h, kind):
    """A broad face with great ringed eyes. kind 0: dogfish, down-drawn mouth with sharp teeth, gill slits. 1: a sea monster, square teeth, flared nose."""
    r = P.R = .325; w = P.l["w"]; w.append(cyl("head", [0, h+.29, 0], r, .60, "#a4603a", round=.18))
    d = Des(); d.ov("blue", 0, 0, .350, .300, 4); d.ov("blue", 0, -.004, .235, .185, 4, cut=True); d.st("black", [(-.155, .085, .010), (-.09, .150, .024), (.03, .175, .032), (.13, .140, .026), (.185, .05, .010)])
    P.wrap(d, 39, h+.355, "goggle", .034); P.socket(39, h+.35, (.225, .175, .17)); P.eyes.append((39, h+.350, .080, .056, 4, r))
    if kind == 0:
        w.append(grp("snout", [box("ridge", [0, h+.36, r-.01], [.130, .34, .12], W, round=.5, cone=.3, rotate=[-14, 0, 0]), ball("nostril", [.045, h+.225, r+.055], [.040, .034, .06], GR, mode="sub", mirror="x")]))
        P.bands("r", "mouth", [[(0, h+.150, .036), (24, h+.128, .038), (46, h+.070, .036), (58, h-.0, .020)]], .040, RED); P.bands("c", "teeth", [[(6+i*13, h+.150-.013*i-.004*i*i, .022), (6+i*13, h+.095-.013*i-.004*i*i, .008)] for i in range(4)], .052, CRM)
        P.bands("k", "gills", [[(66+i*9, h+.155, .008), (68+i*9, h+.09, .015), (67+i*9, h+.02, .008)] for i in range(3)], .022, BLK)
    else:
        w.append(grp("snout", [box("ridge", [0, h+.33, r+.005], [.140, .24, .14], W, round=.4, cone=.4, rotate=[-14, 0, 0]), ball("flare", [.066, h+.225, r+.035], [.100, .080, .10], W, blend=.012, mirror="x"), ball("nostril", [.060, h+.205, r+.068], [.046, .036, .06], GR, mode="sub", mirror="x")]))
        P.bands("r", "lips", [[(0, h+.150, .020), (26, h+.150, .022), (50, h+.140, .024), (60, h+.085, .024), (48, h+.030, .022), (24, h+.016, .021), (0, h+.016, .021)]], .042, RED); P.bands("k", "gape", [[(0, h+.083, .046), (28, h+.083, .046), (48, h+.086, .036)]], .012, BLK)
        P.bands("c", "teeth", [[(5+i*10, h+.112, .020), (5+i*10, h+.054, .020)] for i in range(5)], .028, CRM)
def hawk_face(P, h):
    r = P.R = .322; w = P.l["w"]; w.append(cyl("head", [0, h+.28, 0], r, .58, W, round=.18))
    P.face(h, (36, .375, .092, .042, 14), ((3, .385, .030), (16, .440, .048), (38, .500, .054), (62, .510, .042), (84, .45, .014)), (.28, .18, .19), .046)
    # the beak turns right back to the mouth: the mark of the hawk
    w.append(grp("beak", [spl("hook", [(0, h+.385, r-.05, .070), (0, h+.330, r+.065, .068), (0, h+.225, r+.125, .056), (0, h+.130, r+.090, .040), (0, h+.105, r+.015, .024)], WL), ball("nostril", [.056, h+.305, r+.085], [.034, .034, .06], GR, mode="sub", mirror="x")]))
    P.bands("r", "lips", [[(0, h+.120, .022), (26, h+.128, .024), (50, h+.105, .024), (61, h+.060, .018), (46, h+.024, .021), (24, h+.012, .021), (0, h+.012, .021)]], .034, RED); P.bands("k", "gape", [[(0, h+.066, .034), (30, h+.070, .034), (50, h+.066, .018)]], .010, BLK)
def gate_pole(k):
    P = Post(.30); f = .25; H = 3.42
    P.l["w"] += [cyl("log", [0, H/2, 0], .30, H, W, round=.02), cyl("top", [0, H-.17, 0], .318, .34, WL, round=.08), grp("foot", [cyl("butt", [0, f/2, 0], .375, f, "#94785a", round=.10), box("splits", [0, f/2, 0], [.022, 1, .05], "#5f4a34", mode="sub", repeat=rad(9, .375))])]
    tier_legs(P, f); tier_arms(P, f+.49); goggle(P, f+.98, k); (hawk_face if k == 0 else lambda P, h: man_face(P, h, 1))(P, f+1.59)
    return P.done()
def gate_poles():
    px, k = 1.55, 1.2; y0, y1 = 2.47*k, 2.80*k
    wood = [bx("beam", -2.5, 2.5, y0, y1, -.17, .17, "#a98058", .02), grp("adze", [ball("scoop", R([x, y0+.2+d, .17]), [.30, .17, .03], "#977049", rotate=[0, 0, 3*(-1)**i]) for i, (x, d) in enumerate(((-.85, .03), (-.42, -.04), (.02, .02), (.45, -.03), (.88, .04)))], mode="sub", mirror="z"),
            grp("end_bevels", [box("b", R([2.5, y, 0]), [.09, .09, 1], WL, rotate=[0, 0, 45]) for y in (y0, y1)], mode="sub", mirror="x")]
    lay = {"Wood": [grp("beam", wood), grp("pegs", [cyl("peg", R([px, (y0+y1)/2, 0]), .050, 2*.30*k+.10, WL, axis="z", round=.15), bx("collar", px-.44, px+.44, y0-.035, y0+.01, -.23, .23, WD, .1)], mirror="x")]}
    for i, x in ((0, -px), (1, px)): put(lay, gate_pole(i), at=[x, 0, 0], size=k)
    return ("Free-standing gate. Mass: two round cedar logs on uncut split feet, their tops left plain; one squared beam 5 m long goes through both under the tops and is pegged from the front. Each log is carved into two beings, one over the other, that keep its cylinder: folded legs and arms left standing as red-stained bands, above them a broad face with great ringed eyes, above that a second face. Left a hawk whose beak turns back to its mouth, over a dogfish with gill slits; right a stern man over a square-toothed sea being. Figures of our own. It stands free, no wall sockets.",
            tg("gate", ["gateway", "totem poles", "totem gate", "carved gate", "entrance", "archway"], "ground", lay), LL(lay))


def main(args):
    if args == ["flat"]: return flat()
    nf = ROOT/"_scratch/he40/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tag, layers = globals()[t](); d = ROOT/FN/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tag, "layers": layers}, indent=1, default=float))
        print(f"{FN}{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__": main(sys.argv[1:])
