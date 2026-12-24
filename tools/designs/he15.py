"""HE15 (showpieces redone): waka huia, papahou, manaia, pekapeka, carved bench, colonial capital.
Usage: python tools/designs/he15.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Flat carving is drawn as 2D strands (x, y, r) and put on a face by a map; `double` is the two-armed Maori spiral as ONE strand."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, horn, L
from he01 import view, spl, R, curve
from he02 import W, WD, WM, smooth, offset, scaled, spiral
from he05 import WL, meander, Skin
from he07 import B1, B2, BD, CORD, groove, relief, loop
from he08 import rh
Q = .0105                                                  # thinnest cutter


# ---------------------------------------------------------------- flat carving
def double(cx, cy, r0, turns, a0, hand, t, a=(), b=(), per=9, core=.10):
    """Two-armed spiral as one strand: in along one arm, through the middle, out along the other. a, b: points (x, y, r) before and after."""
    p = spiral(cx, cy, r0, r0*core, turns, a0, hand, per); q = [(2*cx-x, 2*cy-y) for x, y in p][::-1]
    return [*a, *[(x, y, t) for x, y in p[:-1]], (cx, cy, t), *[(x, y, t) for x, y in q[1:]], *b]
def koru(cx, cy, r0, turns, a0, hand, t0, t1=None, lead=(), per=9, r1=.004):
    p = spiral(cx, cy, r0, r1, turns, a0, hand, per); t1 = t1 or t0; n = len(p)-1
    return [*lead, *[(x, y, t0+(t1-t0)*i/n) for i, (x, y) in enumerate(p)]]
def gaps(strands, inside, box_, rmin=.0095, rmax=.017, gap=.005, count=12):
    """The largest free circles between the strands: places for bosses."""
    P = np.vstack([curve(p, 6) for p in strands]); out = []; x0, x1, y0, y1 = box_
    G = [(x, y) for x in np.arange(x0, x1, .004) for y in np.arange(y0, y1, .004)]
    d = np.array([min((np.hypot(P[:, 0]-x, P[:, 1]-y)-P[:, 2]).min(), inside(x, y)) for x, y in G])-gap
    for _ in range(count):
        i = int(d.argmax()); r = min(d[i], rmax)
        if r < rmin: break
        out.append((*G[i], r)); d = np.minimum(d, np.array([math.hypot(G[i][0]-x, G[i][1]-y) for x, y in G])-r-gap)
    return out
def carve(n, strands, m, c=WL, sink=.002, lined=(), notched=(), bosses=(), pitch=.026):
    """Strands on a face. m(x, y, h) -> point h above the ground. lined: indices with a groove down the back; notched: {index: (from, to)} slanting notches."""
    out = []
    for i, p in enumerate(strands): out.append(spl(f"{n}{i}", [(*m(x, y, -sink), r) for x, y, r in p], c))
    for i in lined:
        p = strands[i]; out.append(spl(f"{n}{i}_line", [(*m(x, y, r-sink+Q-.0045), Q) for x, y, r in p], WD, mode="sub"))
    for i, (a, b) in dict(notched).items():
        p = strands[i][a:b]; r = max(q[2] for q in p)
        out.append({**spl(f"{n}{i}_notches", [(*m(x, y, r-sink+Q-.0055), Q) for x, y in meander(smooth([q[:2] for q in p], 4), r*.62, pitch, .6)], WD, mode="sub"), "curvature": 0})
    out += [ball(f"{n}_bud{i}", m(x, y, 0), 2*r, c) for i, (x, y, r) in enumerate(bosses)]
    return out


# ---- layouts (also drawn by `sketch`)
def lay_front():                                           # half, x 0 to .283, y 0 to .178
    arch = [(.016, .010, .011), (.026, .060, .0125), (.052, .112, .015), (.098, .148, .017), (.155, .160, .017)]+koru(.205, .092, .064, 1.45, 85, -1, .0155, .0115)
    low = koru(.106, .064, .044, 1.3, 185, -1, .0125, .0105, lead=[(.044, .010, .010), (.056, .034, .0115)])
    top = koru(.032, .147, .020, .8, 185, -1, .0105, lead=[(.0105, .092, .010), (.0108, .120, .0105)])
    st = [arch, low, top]
    ins = lambda x, y: min(.283-x, y, .178-y, x+.0)
    return st, gaps(st, ins, (.0, .283, 0, .178)), ins, {0: (1, 7)}, [], (.283, .178)
def lay_side():                                            # half, 0 to .168
    s = double(.092, .089, .061, .95, 250, 1, .0120, a=[(.0125, .150, .0105), (.0135, .100, .0125), (.024, .055, .0135)], b=[(.146, .150, .0110)])
    st = [s]
    ins = lambda x, y: min(.168-x, y, .178-y, x)
    return st, gaps(st, ins, (.0, .168, 0, .178)), ins, {0: (0, 4)}, [], (.168, .178)
def lay_lid():                                             # quarter, x 0 to .290, y (= z) 0 to .175; the knob covers .055 x .035
    big = double(.205, .088, .058, .95, 160, 1, .0120, a=[(.276, .158, .0105), (.222, .1625, .0125), (.170, .146, .0130)], b=[(.240, .030, .0130), (.188, .0135, .0130), (.128, .0135, .0120), (.078, .0125, .0105)])
    arch = koru(.076, .100, .038, 1.3, 110, -1, .0135, .0105, lead=[(.0125, .046, .0105), (.0145, .090, .0130), (.034, .130, .0145)])
    st = [big, arch]
    ins = lambda x, y: min(.290-x, .175-y, x+.0, y+.0, max(x-.055, y-.035))
    return st, gaps(st, ins, (0, .290, 0, .175)), ins, {0: (0, 4), 1: (0, 5)}, [], (.290, .175)
def lay_wall():                                            # one bay, s 0 to .209, y 0 to .145; put down eight times
    arch = [(.013, .008, .011), (.021, .050, .012), (.044, .096, .0145), (.088, .125, .0165)]+koru(.135, .070, .056, 1.45, 95, -1, .0155, .011)
    low = koru(.069, .040, .025, .95, 185, -1, .0108, .010, lead=[(.036, .009, .010), (.041, .024, .0105)])
    st = [arch, low]; ins = lambda x, y: min(.209-x, y, .145-y, x)
    return st, gaps(st, ins, (0, .209, 0, .145)), ins, {0: (1, 6)}, [], (.209, .145)
A2, B2_ = .300, .176
def lay_oval():                                            # quarter of the oval lid
    star = [(.258, .009, .0105), (.155, .021, .0130), (.080, .046, .0145), (.032, .085, .0130), (.012, .150, .0105)]
    big = double(.152, .091, .044, .82, 110, -1, .0108, a=[(.040, .160, .0100), (.078, .1525, .0115), (.110, .142, .0115)], b=[(.206, .042, .0115), (.236, .048, .0108), (.238, .076, .0105), (.224, .092, .0100)])
    curl = koru(.068, .108, .015, .8, 160, 1, .0100, lead=[])
    axis = [(.036, .0, .0105), (.075, .0, .0135), (.130, .0, .0105)]
    st = [star, big, curl, axis]
    def ins(x, y): k = math.hypot(x/A2, y/B2_); return min((1-k)*B2_*1.05, x-.0, y-.0, math.hypot(x, y)-.036)
    return st, gaps(st, ins, (0, .3, 0, .176)), ins, {0: (0, 5)}, [], (.300, .176)
def sketch(out):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1500, 920), "#43210f"); d = ImageDraw.Draw(im); K = 1250; ox = oy = 0
    for n, f, mx, my in (("front", lay_front, 1, 0), ("side", lay_side, 1, 0), ("lid", lay_lid, 1, 1), ("oval", lay_oval, 1, 1), ("wall", lay_wall, 1, 0)):
        st, bs, ins, nt, ln, (w, h) = f(); ww = 2*w*K; hh = (2 if my else 1)*h*K
        if ox+ww > 1500: ox = 0; oy += 235
        if n == 'oval': ox = 0 if 0 else 745
        cx, cy = ox+w*K, oy+(h*K if my else h*K)
        d.rectangle([ox, oy, ox+ww-4, oy+hh-4], outline="white")
        for sx in (1, -1):
            for sy in ((1, -1) if my else (1,)):
                T = lambda x, y: (cx+sx*x*K, cy-sy*y*K)
                for i, p in enumerate(st):
                    for x, y, r in curve(p, 24):
                        a, b = T(x, y); q = r*K; d.ellipse([a-q, b-q, a+q, b+q], fill="#a5623a")
                for i, p in enumerate(st): d.line([T(x, y) for x, y, _ in curve(p, 10)], fill="#e0a070", width=2)
                for x, y, r in bs: a, b = T(x, y); q = r*K; d.ellipse([a-q, b-q, a+q, b+q], fill="#c98a5a")
        ox += ww+8
    im.save(out)


# ---------------------------------------------------------------- treasure box
def box_waka_huia():
    """.67 x .44, .40 high."""
    X, Z, Y0, Y1 = .320, .208, .048, .292; g = .014; fy = .080
    body = [box("chest", [0, (Y0+Y1)/2, 0], [2*X, Y1-Y0, 2*Z], W, round=.03)]
    fields = [box("front_field", [0, fy+.089, Z], [.572, .184, 2*g], WM, mode="sub", round=.1, mirror="z"), box("side_field", [X, fy+.089, 0], [2*g, .184, .344], WM, mode="sub", round=.1, mirror="x")]
    a, bs, _, nt, _, _ = lay_front(); c, bs2, _, nt2, _, _ = lay_side()
    F = carve("front", a, lambda x, y, h: (x, fy+y, Z-g+h), notched=nt, bosses=bs)
    G = carve("side", c, lambda x, y, h: (X-g+h, fy+y, x), notched=nt2, bosses=bs2)
    foot = grp("Foot", [box("block", [X-.047, .030, Z-.047], [.118, .060, .118], W, round=.04),
                        cyl("arc_x", [X-.106, .004, Z-.04], .036, .3, W, axis="z", mode="sub"), cyl("arc_z", [X-.04, .004, Z-.106], .036, .3, W, axis="x", mode="sub")])
    base = box("base_mould", [0, .058, 0], [2*X+.024, .022, 2*Z+.024], W, round=.3)
    wood = grp("Chest", [*body, *fields, *F, *G, base, foot], mirror="xz")
    LY, LT = .294, .044; top = LY+LT; e, bs3, _, nt3, _, _ = lay_lid(); lg = .013
    lid = grp("Lid", [box("board", [0, LY+LT/2, 0], [2*X+.034, LT, 2*Z+.034], W, round=.12), box("lid_field", [0, top, 0], [.592, 2*lg, .362], WM, mode="sub", round=.1),
                      *carve("lid", e, lambda x, y, h: (x, top-lg+h, y), notched=nt3, bosses=bs3), box("rebate", [0, LY-.004, 0], [2*X-.07, .02, 2*Z-.07], W)], mirror="xz")
    knob = grp("Knob", [box("grip", [0, top+.018, 0], [.100, .064, .056], W, round=.10), box("bevel", [0, top+.060, .034], [.2, .034, .070], W, mode="sub", rotate=[38, 0, 0], mirror="z")])
    about = "Mass: a chest and an overhanging lid board. Cut: a sunk field in every side and in the lid, two arcs under each bracket foot. Added in the fields: raised strands, on the long sides an arched notched stem that rolls into a spiral, on the short sides and the lid two-armed spirals, buds in the gaps. Base moulding, plain block knob with bevelled top. One quarter is built, mirror xz. The lid lifts off on a rebate."
    tags = {"schema": 1, "is": "treasure_box", "aka": ["waka huia", "carved box", "jewellery box", "chest", "feather box"], "style": ["ornate"], "mount": "surface",
            "layers": {"Wood": {"material": "lumber", "finish": ["carved"], "hollow": True}, "Wood_lid": {"material": "lumber", "finish": ["carved"]}}, "parts": {"lid": {"layers": ["Wood_lid"], "joint": "loose"}}}
    k = .955; return about, tags, [L("Wood", scaled([wood], k), .55), L("Wood_lid", scaled([lid, knob], k), .55)]


def oval(n, y, a, b, h, c, **k): return S("cylinder", n, [0, y, 0], [2*a, h, 2*b], c, **k)
def box_papahou():
    """.68 x .43 oval, .25 high."""
    A, B = .318, .193; y0 = .034
    t = np.linspace(0, math.pi/2, 400); xs, zs = A*np.sin(t), B*np.cos(t); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(zs)))]); half = s[-1]/2
    def wall(x, y, h):
        u = np.interp(x, s, t); n = np.array([math.sin(u)/A, math.cos(u)/B]); n /= np.linalg.norm(n); return (A*math.sin(u)+n[0]*h, y0+y, B*math.cos(u)+n[1]*h)
    a, bs, _, nt, _, _ = lay_wall(); k = half/.209
    near = lambda x, y, h: wall(x*k, y, h); far = lambda x, y, h: wall(2*half-x*k, y, h)
    wood = grp("Box", [oval("core", .105, A, B, .19, WM), oval("foot_band", .018, A+.020, B+.020, .036, W, round=.2), oval("rim_band", .189, A+.018, B+.018, .022, W, round=.2),
                       *carve("near", a, near, notched=nt, bosses=bs), *carve("far", a, far, notched=nt, bosses=bs)], mirror="xz")
    LY, LT, lg = .202, .046, .013; top = LY+LT; e, bs3, _, nt3, _, _ = lay_oval()
    lid = grp("Lid", [oval("board", LY+LT/2, A+.028, B+.028, LT, W, round=.18), oval("lid_field", top, A2+.006, B2_+.006, 2*lg, WM, mode="sub"), oval("rim_line", LY+.013, 1, 1, .008, WD, mode="seam", blend=.005),
                      *carve("lid", e, lambda x, y, h: (x, top-lg+h, y), notched=nt3, bosses=bs3), cyl("centre", [0, top-lg+.004, 0], .031, .026, WL, round=.3), cyl("centre_ring", [0, top, 0], .017, .1, WD, mode="seam", blend=.006), oval("rebate", LY-.004, A-.03, B-.03, .02, W)], mirror="xz")
    r = .0105; zo = B+.028; path = lambda x: [(x*.6, top-.004, zo-.085), (x, top+.010, zo-.062), (x, top+.009, zo-.018), (x, top-.004, zo+.006), (x, LY+.012, zo+.010), (x, LY-.012, zo+.006), (x*.95, .150, zo+.002), (x*.8, .118, zo-.002)]
    cord = [spl("strand", [(*p, r) for p in path(.0125)], CORD, mirror="x"), S("cylinder", "whip", [0, .148, zo+.002], [.056, .026, .040], CORD, round=.4), ball("knot", [0, .116, zo+.000], [.044, .036, .036], CORD)]
    about = "Mass: an oval drum between two proud bands, with an oval lid that overhangs. Cut: a sunk oval field in the lid, a line round its edge. Added: one bay of carving, an arched notched stem that rolls into a spiral, put round the wall eight times; on the lid a four-pointed star of notched strands, two-armed spirals and curls between, buds in the gaps. One quarter is built, mirror xz. A doubled cord runs over the lid's edge to a knot on the front."
    tags = {"schema": 1, "is": "treasure_box", "aka": ["papahou", "carved box", "oval box", "jewellery box", "trinket box"], "style": ["ornate"], "mount": "surface",
            "layers": {"Wood": {"material": "lumber", "finish": ["carved"], "hollow": True}, "Wood_lid": {"material": "lumber", "finish": ["carved"]}, "Rope": {"material": "rope"}}, "parts": {"lid": {"layers": ["Wood_lid"], "joint": "loose"}}}
    k = .945; return about, tags, [L("Wood", scaled([wood], k), .55), L("Wood_lid", scaled([lid], k), .55), L("Rope", scaled(cord, k), .9)]


# ---------------------------------------------------------------- bone pendants
def neck_cord(y, d):
    """Cord through a hole at height y in a plate of depth d: a loop, a whipping, two ends that part."""
    r = .0100; z = d/2+.008
    return [loop("loop", [(0, y-.002, 0), (0, y+.001, z), (0, y+.022, z), (0, y+.042, .006)], r), loop("loop_back", [(0, y-.002, 0), (0, y+.001, -z), (0, y+.022, -z), (0, y+.042, -.006)], r),
            cyl("whip", [0, y+.043, 0], .0185, .020, CORD, round=.4), {**loop("end", [(.004, y+.046, 0), (.014, y+.064, 0), (.031, y+.090, 0)], r), "mirror": "x"}]
def pendant_manaia():
    """Bone .305 high, .19 wide, with cord .40 (3 x life size)."""
    c = B1; D = .3
    disc = lambda n, x, y, r, **k: cyl(n, [x, y, 0], r, D, c, axis="z", **k)
    disc = lambda n, x, y, r, **k: cyl(n, [x, y, 0], r, D, c, axis="z", **k); m = dict(mirror="x"); sub = dict(mode="sub")
    egg = lambda n, x, y, a, b, **k: S("cylinder", n, [x, y, 0], [2*a, D, 2*b], c, axis="z", **k)
    lens = ball("lens", [0, .150, 0], [.262, .396, .050], c)
    plate = [disc("crown", 0, .234, .072), egg("middle", 0, .165, .086, .080), egg("tail", 0, .098, .094, .084, blend=.006), almond("keel", [0, .060, 0], .058, .060, D, c, blend=.010)]
    cuts = [disc("under_crown", .072, .204, .037, **sub, **m), grp("trunk_gap", [almond("gap", [.0315, .165, 0], .0115, .046, D, c, rotate=[0, 0, 7])], **sub, **m), disc("nape", .101, .152, .026, **sub, **m), disc("shoulder_trim", .101, .113, .017, **sub, **m)]
    # left: a short hooked slit. right: a gap that runs in and curls round a bud
    left = grp("slit", [horn("hook", [-.074, .078, 0], .034, .016, .010, 20, 125, D, c), disc("end", -.047, .087, .0095)], **sub)
    clear = grp("curl_room", [disc("round", .046, .078, .037), box("mouth", [.080, .1020, 0], [.070, .022, D], c, rotate=[0, 0, -4]), disc("side", .094, .083, .017)], **sub)
    curl = [spl("curl", [(x, y, 0, r) for x, y, r in [(.018, .030, .022), (.050, .034, .0205), (.073, .052, .0170), (.079, .076, .0145), (.064, .0945, .0125), (.046, .0905, .0120), (.041, .077, .0135)]], c, .006)]
    head = grp("head", [egg("skull", .062, .194, .023, .026), horn("beak", [.071, .188, 0], .027, .024, .004, 95, -25+0 if 0 else 95, D, c) if 0 else horn("beak", [.070, .186, 0], .028, .004, .024, -28, 100, D, c), disc("jaw", .072, .176, .0095), disc("crest", .050, .214, .0085), disc("eye", .061, .197, .0095, **sub)], blend=0, **m)
    out = [*plate, *cuts, left, clear, *curl, head, {**lens, "mode": "intersect", "blend": .007}]
    s = Skin([lens], view([0, 0, 0])); g = lambda n, p, w=.0100, mir="z", tp=2: groove(s, n, p, w, BD, taper=tp, mirror=mir)
    E = lambda k, a: ((.094-k)*math.cos(math.radians(a)), .098+(.092-k*1.0)*math.sin(math.radians(a))); rim = [E(.040, a) for a in range(-156, -70, 12)]
    en = [g("tail_line", rim)]+[g(f"notch{i}", [E(.030, a), E(.021, a+3), E(.011, a+6)], .0095, tp=False) for i, a in enumerate(range(-150, -66, 16))]
    en += [g("crown_koru", [(.014, .238), (.022, .250)]+[(x, y) for x, y in spiral(.040, .250, .014, .004, 1.1, 165, -1)], .0095, "xz"), *[g(f"bar{i}", [(-.012, y), (0, y+.007), (.012, y+.014)], .0095, tp=False) for i, y in enumerate((.122, .139, .156))]
           ]
    hole = cyl("cord_hole", [0, .276, 0], .0125, D, BD, axis="z", mode="sub", blend=.004)
    about = "Mass: a flat bone plate; its outline is a crescent crown, a slim trunk, two necks that end in beaked heads looking out and a heavy tail that sweeps round into a curl, all clipped by one flat ellipsoid, so it is full in the middle and thin at the edge. Cut: bites under the crown, eyes, open gaps between necks and trunk, the curl, cord hole. Engraved: slanting notches down the tail, chevrons, lines on crown and shoulders, on both faces (mirror z). The tail is not symmetric. Cord with a whipping."
    tags = {"schema": 1, "is": "pendant", "depicts": "manaia", "aka": ["manaia", "bone necklace", "bone pendant", "amulet", "bird man"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    k = .965; return about, tags, [L("Bone", scaled([grp("Manaia", out+en+[hole])], k), .25), L("Rope", scaled(neck_cord(.276, .044), k), .9)]


def pendant_pekapeka():
    """Bone .30 high, .21 wide, with cord .39 (3 x life size)."""
    c = B1; D = .3; m = dict(mirror="x")
    disc = lambda n, x, y, r, **k: cyl(n, [x, y, 0], r, D, c, axis="z", **k)
    wing_lens = ball("wing_lens", [0, .175, 0], [.260, .400, .040], c)
    wings = grp("wings", [S("cylinder", "sweep", [0, .173, 0], [.210, D, .310], c, axis="z"), S("cylinder", "tips", [.026, .322, 0], [.082, D, .140], c, axis="z", mode="sub", **m), box("cap", [0, .33, 0], [.06, .1, 1], c, mode="sub"),
                          disc("low_bite", .098, .064, .040, mode="sub", **m), box("low", [0, .02, 0], [.4, .14, 1], c, mode="sub"), {**wing_lens, "mode": "intersect", "blend": .007},
                          grp("slits", [almond("slit", [.054, .243, 0], .0125, .027, D, c, rotate=[0, 0, 52])], mode="sub", blend=.003, **m)])
    head = grp("head", [S("cylinder", "mask", [.030, .064, 0], [.100, D, .086], c, axis="z", **m), almond("ear", [.066, .078, 0], .015, .036, D, c, rotate=[0, 0, -38], blend=.006, **m), almond("chin", [0, .038, 0], .025, .046, D, c, blend=.008),
                        {**ball("head_lens", [0, .060, 0], [.190, .180, .052], c), "mode": "intersect", "blend": .007}])
    gapsh = grp("gaps", [S("cylinder", "gap", [.047, .114, 0], [.044, D, .030], c, axis="z", rotate=None) if 0 else S("cylinder", "gap", [.047, .115, 0], [.046, D, .028], c, axis="z")], mode="sub", blend=.003, **m)
    body = [ball("body", [0, .190, 0], [.080, .200, .074], c, blend=.004), ball("neck", [0, .112, 0], [.056, .100, .056], c, blend=.008), ball("crest", [0, .272, 0], [.058, .062, .050], c, blend=.006)]
    rings = [grp("eye_ring", [S("cylinder", "ring", [0, 0, 0], [.062, .058, .062], c, axis="z", round=.35), S("cylinder", "dish", [0, 0, .030], [.044, .022, .044], c, axis="z", mode="sub", round=.2, mirror="z")], at=[.042, .066, 0], **m)]
    eyes = cyl("eye", [.042, .066, 0], .0135, D, BD, axis="z", mode="sub", **m)
    nose = ball("beak", [0, .040, 0], [.026, .078, .062], c, blend=.003)
    sh = [wings, head, gapsh, ball("body_line", [0, .190, 0], [.090, .206, .30], BD, mode="seam", blend=.0045), *body, *rings, nose, eyes]
    s = Skin([ball("body", [0, .190, 0], [.080, .200, .074], c), ball("neck", [0, .112, 0], [.056, .100, .056], c, blend=.008)], view([0, 0, 0]))
    ch = [groove(s, f"chevron{i}", [(0, y+.010), (.012, y+.006), (.026, y-.006)], .0095, BD, mirror="xz", taper=False) for i, y in enumerate((.122, .139, .156))]
    w = Skin([wing_lens], view([0, 0, 0])); vein = [groove(w, "wing_line", smooth([(.080, .262), (.090, .215), (.0885, .165), (.074, .122)], 3), .0095, BD, mirror="xz", taper=2)]
    hole = cyl("cord_hole", [0, .280, 0], .0125, D, BD, axis="z", mode="sub", blend=.003)
    about = "Mass: a flat bone plate, two swept wings cut from one oval, a long swelling body down the middle and a wide mask below, each clipped by its own flat ellipsoid. Cut: arcs that leave the pointed wing tips, slanting slits, gaps between wing and mask, eye holes, cord hole. Added: raised eye rings, beak ridge. Engraved: chevrons on the breast, a line along each wing. Mirror x and z. Cord with a whipping."
    tags = {"schema": 1, "is": "pendant", "depicts": "bat", "aka": ["pekapeka", "bat pendant", "bone necklace", "bone pendant", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return about, tags, [L("Bone", [grp("Pekapeka", sh+ch+vein+[hole])], .25), L("Rope", neck_cord(.280, .050), .9)]


# ---------------------------------------------------------------- carved bench
def bench_carved():
    """1.42 long, .38 deep, .17 high."""
    X, Z, T, g = .710, .190, .172, .020; y1 = .098
    flat = lambda n, kids, at, **k: grp(n, kids, at=at, rotate=[-90, 0, 0], **k)
    top = lambda x, z, h: (x, T-g+h, z)
    plank = [box("plank", [0, (T+y1)/2, 0], [2*X, T-y1, 2*Z], W, round=.10)]
    x1, x2, x3 = .175, .335, .505                           # centre panel to x1, lozenge about x2, end panel from x3
    f = lambda n, a, b, d: box(n, [(a+b)/2, T, 0], [b-a, 2*d, 2*Z-.056], WM, mode="sub", round=.05)
    fields = [box("mid_field", [0, T, 0], [2*x1-.012, 2*g, 2*Z-.056], WM, mode="sub", round=.05), f("loz_field", x1+.018, x3-.018, .034), f("end_field", x3+.008, X-.028, g)]
    # pierced lozenge: a thick frame, holes through beside the inner lozenge
    hw, hh = (x3-x1)/2-.020, Z-.030; fr = .034; e = lambda k: (hw-k*math.hypot(hw, hh)/hh, hh-k*math.hypot(hw, hh)/hw)
    a0, b0 = e(-.004); a1, b1 = e(.028); a2, b2 = e(.066); a3, b3 = e(.094)
    loz = [flat("pierced", [rh("open", a1, b1, .4, WD)], [x2, T, 0], mode="sub"),
           flat("lozenge", [rh("o", a0, b0, .068, WL), rh("i", a1, b1, 1, WL, mode="sub")], [x2, T-.040, 0]),
           grp("clip_frame", [box("tie_x", [x2, T-.042, 0], [2*hw, .040, .030], W), box("tie_z", [x2, T-.042, 0], [.030, .040, 2*hh], W)]),
           flat("heart", [rh("o", a2, b2, .068, WL), rh("sunk", a3, b3, .030, WM, mode="sub") if 0 else {**rh("sunk", a3, b3, .036, WM, mode="sub"), "at": [0, 0, .034]}], [x2, T-.040, 0])]
    loz += [ball("eye", [x2, T-.026, 0], [.056, .040, .056], WL)]
    corner = [koru(q*0+x2+sx*(hw-.036), Z-.066, .024, .9, 90 if sx > 0 else 90, -sx, .0120, .0110, lead=[]) for q in (0,) for sx in (1, -1)]
    cs = carve("corner", corner, lambda x, y, h: (x, T-.034+h, y), sink=-.004)
    # end panel: two-armed spirals; centre: ribs that run in zigzags
    ex = (x3+.008+X-.028)/2
    ends = [double(ex, .083, .066, 1.1, 75, 1, .0135)]
    ins = lambda x, y: min(x-x3-.008, X-.028-x, Z-.028-y, y+.004)
    E_ = carve("end", ends, lambda x, y, h: (x, T-g+h, y), bosses=gaps(ends, ins, (x3, X, 0, Z)), sink=-.002)
    zz = [0, .054, .108, .162]; am = .021
    zig = [{**spl(f"zigzag{i}", [(x+(am if j % 2 else -am), T-g+.003, z, .0145) for j, z in enumerate(zz)], WL), "curvature": 0} for i, x in enumerate((.030, .070, .110, .150))]
    clip = [box("mid_clip", [x1/2-.003, T-.1, 0], [x1-.006, .4, 2*Z-.05], W, mode="intersect")]
    # carved edges and feet
    edge = [{**spl("edge_notches", [(x, y, Z+Q-.007, Q) for x, y in meander([(.02, (T+y1)/2), (X-.03, (T+y1)/2)], .019, .046, .8)], WD, mode="sub"), "curvature": 0}]
    foot = grp("Foot", [box("block", [.555, .055, 0], [.120, .110, 2*Z-.030], W, round=.06), cyl("arch", [.555, -.035, 0], .105, .5, W, axis="x", mode="sub")])
    wood = grp("Bench", [*plank, *fields, *loz, *cs, *E_, grp("Zigzags", zig+clip), *edge, foot], mirror="xz")
    about = "Mass: one thick plank on two low feet. Cut: five sunk panels along the seat, two of them pierced right through round a lozenge, notches along both long edges, an arch under each foot. Added in the panels: zigzag ribs in the middle, a lozenge frame round a smaller sunk lozenge with an eye, curls in its corners, two-armed spirals and buds at the ends. One quarter is built, mirror xz."
    tags = {"schema": 1, "is": "bench", "aka": ["carved plank", "low seat", "whakairo", "carved bench", "canoe seat"], "style": ["ornate"], "mount": "ground", "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}}}
    return about, tags, [L("Wood", [wood], .55)]


# ---------------------------------------------------------------- colonial capital
S1_, S2_, S3_ = "#a39c8b", "#aea797", "#837c6c"
def acanthus(n, at, turn, h, lean, c=S2_):
    """One acanthus leaf, foot at the group's origin, its back to -z: a cupped blade, a midrib and three pairs of lobes that run up it and curl out,
    drilled eyes between the lobes. h: height to the top of the curl."""
    f = h/.26; q = lambda pts: [(x*f, y*f, z*f, r*f) for x, y, z, r in pts]; b = .010*f
    lobe = lambda n, x, y, z, w, l, a, tip: ball(n, [x*f, y*f, z*f], [w*f, l*f, .036*f], c, rotate=[tip, 0, a], mirror="x", blend=.005*f)
    vein = lambda n, p: spl(n, q([(x, y, z+.0075, .0105/f) for x, y, z in p]), S3_, mode="sub", mirror="x")
    kids = [ball("blade", [0, .115*f, .004*f], [.150*f, .270*f, .054*f], c), lobe("lobe_low", .054, .056, .012, .066, .112, -46, 10), lobe("lobe_mid", .062, .116, .020, .066, .118, -38, 16), lobe("lobe_top", .050, .180, .032, .064, .112, -28, 28),
            grp("curl", [ball("lip", [0, .226*f, .050*f], [.110*f, .056*f, .116*f], c, rotate=[12, 0, 0]), ball("lip_side", [.042*f, .214*f, .056*f], [.056*f, .046*f, .092*f], c, rotate=[20, 26, -24], mirror="x"), ball("tip", [0, .204*f, .098*f], [.050*f, .066*f, .034*f], c, rotate=[-14, 0, 0], blend=b),
                         ball("under", [0, .176*f, .072*f], [.140*f, .062*f, .072*f], c, mode="sub")], blend=.006*f),
            vein("vein_low", [(.016, .018, .031), (.040, .050, .032), (.070, .078, .027)]), vein("vein_mid", [(.016, .074, .034), (.042, .108, .037), (.076, .138, .032)]), vein("vein_top", [(.016, .130, .036), (.036, .166, .043), (.060, .200, .046)]),
            spl("midrib", q([(0, -.005, .026, .013), (0, .080, .030, .0125), (0, .160, .030, .0115), (0, .200, .034, .010)]), c),
            spl("curl_rib", q([(0, .244, .020, .0105/f), (0, .262, .056, .0105/f), (0, .247, .100, .0105/f), (0, .215, .121, .0105/f)]), S3_, mode="sub")]
    return grp(n, [grp("leaf", kids, rotate=[lean, 0, 0], at=[0, 0, at[1]])], at=[0, at[0], 0], rotate=[0, turn, 0])
def capital_colonial():
    """.90 across the corners' sides, .86 high."""
    bell = lathe("bell", [0, .44, 0], [[.232, -.26], [.226, -.18], [.228, -.06], [.242, .06], [.272, .16], [.318, .235], [.345, .265]], S1_)
    drum = [cyl("shaft", [0, .075, 0], .238, .15, S1_, round=.02), cyl("fillet", [0, .150, 0], .256, .022, S1_, round=.1), cyl("astragal", [0, .178, 0], .280, .048, S2_, round=.95)]
    # abacus: each tier a square with four hollow sides and cut corners
    def tier(n, y, h, a, c, r=.05):
        Rr = 1.15; dip = .070
        return grp(n, [box("slab", [0, y, 0], [2*a, h, 2*a], c, round=r), cyl("hollow_z", [0, y, a-dip+Rr], Rr, 1, c, mode="sub", mirror="z"), cyl("hollow_x", [a-dip+Rr, y, 0], Rr, 1, c, mode="sub", mirror="x"),
                       box("corners", [0, y, 0], [2*(a*1.414-.055), 1, 2*(a*1.414-.055)], c, mode="intersect", rotate=[0, 45, 0])])
    aba = [tier("abacus_low", .716, .034, .372, S1_), tier("abacus_cove", .748, .036, .392, S1_), tier("abacus_mid", .782, .040, .425, S2_, .3), tier("abacus_top", .826, .056, .452, S1_, .12)]
    row1 = [acanthus(f"leaf_a{i}", (.200, .226), a, .235, 4) for i, a in enumerate((0, 45))]
    row2 = [acanthus(f"leaf_b{i}", (.290, .222), a, .300, 7) for i, a in enumerate((22.5,))]
    # corner volutes: two scrolls that meet on the diagonal, their stems rising from behind the leaves
    vr = .098; tr = 62; ce = [.066, .592, .430]
    coil_ = [(x, y, .040, .0200-.0070*i/19) for i, (x, y) in enumerate(spiral(0, 0, vr-.014, .020, 2.05, 90, 1, per=9))]
    scroll = grp("scroll", [cyl("disc", [0, 0, -.010], vr-.004, .080, S3_, axis="z", round=.05), spl("coil", [(.200, -.190, -.040, .018), (.150, -.075, .000, .020), (.082, .045, .030, .021), *coil_], S2_), ball("eye", [0, 0, .036], [.040, .040, .050], S2_)], at=ce, rotate=[0, tr, 0], mirror=None)
    scroll.pop("mirror"); vol = [scroll, box("spine", [0, ce[1], ce[2]+.010], [.050, .130, .070], S1_, round=.3)]
    # small inner scrolls under each flower
    inn = [(x, y, .0, t) for x, y, t in koru(.062, .640, .040, 1.3, 20, 1, .0150, .0120, lead=[(.105, .500, .012), (.112, .575, .0145)], r1=.008)]
    inner = lambda n, a: grp(n, [spl("helix", [(-x, y, z+.318, r) for x, y, z, r in inn], S2_)], rotate=[0, a, 0])
    def flower(n, a):
        return grp(n, [grp("bloom", [cyl("bed", [0, 0, -.02], .054, .06, S1_, axis="z", round=.2), ball("petal", [0, 0, .010], [.046, .058, .044], S2_, repeat=rad(6, .040, "z")), ball("heart", [0, 0, .026], [.046, .046, .046], S2_), cyl("heart_ring", [0, 0, .02], .030, .1, S3_, axis="z", mode="seam", blend=.006)], at=[0, .776, .392])], rotate=[0, a, 0])
    stone = grp("Capital", [bell, *drum, grp("Turned", [grp("Eighth", [*row1, *row2, inner("Inner_scroll", 45), *vol, flower("Flower", 45)], mirror="x")], rotate=[0, 45, 0]), *aba], mirror="xz")
    about = "Mass: a flaring bell on a drum with an astragal. Added: two rows of eight acanthus leaves, each a cupped blade with a midrib and three pairs of lobes that curl out at the tips; pairs of scrolls that meet on each corner, small scrolls between them. Abacus of four moulded tiers, each a square with four hollow sides and cut corners. A six-petalled flower on each side. Cut: drilled eyes between the lobes, line down the rib. One eighth is built, mirrored about the diagonal and in x and z."
    tags = {"schema": 1, "is": "capital", "aka": ["column capital", "corinthian capital", "acanthus capital", "mission capital", "column top"], "style": ["ornate"], "mount": "surface", "layers": {"Stone": {"material": "limestone", "finish": ["carved"]}}}
    return about, tags, [L("Stone", [stone], .85)]


TYPES = {"box_waka_huia": "maori/props/containers", "box_papahou": "maori/props/containers", "pendant_manaia": "maori/props/jewellery", "pendant_pekapeka": "maori/props/jewellery", "bench_carved": "maori/props/furniture", "capital_colonial": "latin_american/architecture/columns"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he15"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["sketch"]: sketch(TMP / "sketch.png"); sys.exit()
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tags, layers = globals()[t]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
