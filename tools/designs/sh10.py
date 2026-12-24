"""SH10: Latin American architecture from reference sheets (20 pieces).
Usage: python tools/designs/sh10.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, ashlar
from ar05 import tags, M, walls, trap, rod, bars, RUINS, TOWN
from he01 import spl
from sh06 import sp

ST, ST_D, ST_L, JT = "#a69e8b", "#857e6c", "#bab29d", "#575145"
TONES = ["#aca48f", "#a39b87", "#b4ac97", "#9c9481", "#a8a18e"]
FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        c, t = p.split("/"); TYPES[t] = f"latin_american/architecture/{c}"; FUN[t] = f; return f
    return deco
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def clip(n, kids, x0, x1, y0=-1, y1=6, d=4, **k):
    """A group cut off flat at x0, x1 (and y0, y1)."""
    return grp(n, kids+[box("clip", R([(x0+x1)/2, (y0+y1)/2, 0]), R([x1-x0, y1-y0, d]), JT, mode="intersect")], **k)
def block(n, x0, x1, y0, y1, d, c, z=0, rd=.12, g=.014):
    """One dressed stone from x0..x1, y0..y1, depth d, with its joint gap."""
    return box(n, R([(x0+x1)/2, (y0+y1)/2, z]), R([x1-x0-g, y1-y0-g, d]), c, round=rd)
def course(n, xs, y0, y1, d, rng, z=0, rd=.12, g=.014, tones=TONES):
    return [block(f"{n}{i}", a, b, y0, y1, d, rng.choice(tones), z, rd, g) for i, (a, b) in enumerate(zip(xs, xs[1:]))]
def chips(n, rng, k, x0, x1, y0, y1, z, s=.05, c=ST_D):
    """Small flakes knocked off a face at +z and -z."""
    return grp(n, [box(f"f{i}", R([rng.uniform(x0, x1), rng.uniform(y0, y1), z+s*.62]), R([s*rng.uniform(1.4, 2.6), s*rng.uniform(.8, 1.6), s*1.6]), c,
                       rotate=R([rng.uniform(18, 38)*rng.choice((-1, 1)), rng.uniform(-38, 38), rng.uniform(0, 180)])) for i in range(k)], mode="sub", mirror="z")


# ================================================================ PART 1
@design("walls/talud_tablero")
def talud_tablero():
    rng = random.Random(3)
    base = course("base", [-1.62, -.93, -.2, .52, 1.08, 1.62], 0, .46, 1.06, rng, rd=.10)
    neck = course("neck", [-1.62, -1.12, -.45, .2, .86, 1.62], 1.42, 1.78, .52, rng, rd=.10)
    top = course("top", [-1.62, -.78, .02, .80, 1.62], 1.77, 2.40, .92, rng, rd=.10)
    lip = box("lip_groove", [0, 1.93, .46], [3.4, .04, .05], JT, mode="sub", mirror="z")
    stone = clip("courses", base+neck+[grp("cap", top+[lip])], -1.5, 1.5)
    zb, zt, y0, y1 = .51, .26, .44, 1.43
    a = math.degrees(math.atan2(zb-zt, y1-y0)); na = math.radians(a); h = math.hypot(zb-zt, y1-y0)
    mid = [0, (y0+y1)/2, (zb+zt)/2]
    body = [box("talud", [0, (y0+y1)/2, 0], [3.0, y1-y0, 2*zb], "#a39b87"),
            box("slope", R([0, mid[1]+.5*math.sin(na), mid[2]+.5*math.cos(na)]), [3.4, 2.2, 1.0], "#a39b87", rotate=[r4(-a), 0, 0], mode="sub", mirror="z")]
    # fitted slabs of uneven width on the slope: joints as V grooves, some slanted
    xs = [-1.02, -.54, -.04, .50, 1.00]; tilt = [.07, -.03, .09, -.08, .04]
    ed = [((x-t, -h/2), (x+t, h/2)) for x, t in zip(xs, tilt)]
    ed += [((-.54, .06), (-.04, -.09)), ((.50, -.08), (1.0, .07)), ((-1.5, -.02), (-1.02, .02)), ((1.0, -.12), (1.5, -.12))]
    face = grp("face", bars(ed, 0, .042, c="#6f6959"), at=R(mid), rotate=[r4(-a), 0, 0])
    body.append(grp("joints", [face], mode="sub", mirror="z"))
    tal = grp("talud_body", body)
    flakes = chips("flakes", rng, 7, -1.4, 1.4, .08, .4, .53, .04)
    flakes2 = chips("flakes_top", rng, 9, -1.4, 1.4, 1.82, 2.34, .46, .045)
    about = ("Mass: a talud (battered base slabs) between a plinth course and an overhanging tablero course above a recessed neck course, both faces alike. Cut: joints between separate dressed stones, V joints of uneven slabs on the slopes, a shadow groove under the cap, flakes. "
             "Ends flat and square, sockets at the ends, so copies 3 m apart continue every course.")
    return about, tags("wall", ["talud tablero", "temple base", "pyramid base", "sloping wall", "platform wall", "plinth wall"], "ground", {"Stone": M("limestone", condition=["weathered"])}, sockets=walls(), **RUINS), [L("Stone", [tal, stone, flakes, flakes2], .85)]


@design("carvings/frieze_stepped_fret")
def frieze_stepped_fret():
    u = .045; W, H = 36*u, 25*u; B = u*.5   # field 16 units either side, 21 high above the frame
    Y = lambda v: r4(2.1*u+v*u)
    def path(n, pts, w=1.35, c=ST_L, mirror="x"):
        out = []
        for i, ((a, b), (cx, d)) in enumerate(zip(pts, pts[1:])):
            out.append(box(f"{n}{i}", R([(a+cx)/2*u, Y((b+d)/2), .06]), R([(abs(cx-a)+w)*u, (abs(d-b)+w)*u, .07]), c, round=.04))
        return grp(n, out, mirror=mirror) if mirror else grp(n, out)
    carve = [path("fret_top", [(8.6, 11.8), (14.6, 11.8), (14.6, 19.4), (9.0, 19.4), (9.0, 14.6), (11.9, 14.6), (11.9, 16.8)]),
             path("fret_low", [(7.6, 8.6), (14.6, 8.6), (14.6, 2.0), (9.0, 2.0), (9.0, 5.9), (11.9, 5.9), (11.9, 4.0)]),
             path("gable", [(.0, 19.4), (1.5, 19.4), (1.5, 16.7), (3.2, 16.7), (3.2, 14.0), (4.9, 14.0), (4.9, 11.3), (6.4, 11.3), (6.4, 8.6), (7.6, 8.6)]),
             path("gable_in", [(1.0, 11.3), (1.0, 11.3)], 0)]
    carve.pop()
    pyr = [box(f"pyr{i}", [0, Y(v0+v1/2-.7), .06], R([hw*2*u, v1*u, .07]), ST_L, round=.04) for i, (hw, v0, v1) in enumerate([(6.4, .7, 2.7), (4.6, 3.3, 2.7), (2.9, 5.9, 2.7), (1.3, 8.5, 2.6)])]
    fw = 2.1*u
    frame = [box("top", [0, r4(H-fw/2), .085], [r4(W), r4(fw), .11], ST, round=.12), box("bottom", [0, r4(fw/2), .085], [r4(W), r4(fw), .11], ST, round=.12),
             box("side", [r4(W/2-fw/2), r4(H/2), .085], [r4(fw), r4(H), .11], ST, round=.12, mirror="x")]
    back = box("slab", [0, r4(H/2), 0], [r4(W), r4(H), .10], "#726b5b", round=.03)
    joints = [box(f"joint{i}", R([x, y, .14]), R([.014, fw*1.3, .08]), JT, mode="sub") for i, (x, y) in enumerate([(-.38, H-fw/2), (.41, H-fw/2), (-.12, fw/2), (.52, fw/2)])]
    joints += [box(f"jside{i}", R([x, y, .14]), R([fw*1.3, .014, .08]), JT, mode="sub") for i, (x, y) in enumerate([(-W/2+fw/2, .66), (W/2-fw/2, .42)])]
    rng = random.Random(5)
    flakes = chips("flakes", rng, 6, -.75, .75, 1.08, 1.12, .14, .03)
    about = ("Mass: a slab with a raised frame. Added in relief: two square frets above and two below, a stepped gable between them and a small stepped pyramid under it, mirrored in x. Cut: joints of the frame stones, flakes. "
             "Sides flat and square, so panels stand edge to edge in a row.")
    return about, tags("frieze", ["stepped fret", "meander panel", "wall carving", "temple relief", "greca panel", "stone panel"], "wall", {"Stone": M("limestone", finish=["carved"])}, **RUINS), \
        [L("Stone", [back]+frame+carve+pyr+joints, .85)]


@design("brackets/corbel_inverted_steps")
def corbel_inverted_steps():
    def sq(n, y0, y1, a, c, rd=.06): return box(n, [0, r4((y0+y1)/2), 0], R([2*a, y1-y0, 2*a]), c, round=rd)
    def teeth(n, y0, y1, core, out, k, c):
        w = 2*out/(2*k-1)
        one = [box("t", [r4(-out+w/2+2*w*i), r4((y0+y1)/2), r4(out-.05)], R([w, y1-y0, .10]), c, round=.08) for i in range(k)]
        return [sq(n+"_core", y0, y1, core, "#5f594a", .02)]+[grp(f"{n}{a}", one, rotate=[0, a, 0]) for a in (0, 90, 180, 270)]
    body = [sq("neck", 0, .24, .31, TONES[0]), sq("bed", .235, .285, .34, TONES[3])]
    body += teeth("teeth_low", .28, .39, .29, .40, 3, TONES[2])+[sq("step1", .385, .44, .42, TONES[1])]
    body += teeth("teeth_up", .435, .535, .36, .48, 4, TONES[0])
    body += [sq("step2", .53, .59, .50, TONES[2]), sq("step3", .585, .65, .54, TONES[3])]
    # the cyma: a block with a hollow worked along each of its four lower edges
    y0, y1, a = .645, .83, .66
    hollow = [grp(f"cove{g}", [cyl("c", [0, y0, a+.02], .10, 2, JT if False else TONES[0], axis="x")], rotate=[0, g, 0]) for g in (0, 90, 180, 270)]
    body.append(grp("cyma", [sq("cyma_block", y0, y1, a, TONES[4])]+[{**h, "mode": "sub"} for h in hollow]))
    body += [sq("abacus", .825, .97, .675, TONES[0], .12)]
    seams = [box(f"seam{i}", R([x, y, 0]), R([.012, h, 1.6]), JT, mode="seam", blend=.016, chamfer=True) for i, (x, y, h) in enumerate([(-.02, .12, .24), (.14, .71, .13), (-.24, .9, .16)])]
    seams += [box(f"seamz{i}", R([0, y, x]), R([1.6, h, .012]), JT, mode="seam", blend=.016, chamfer=True) for i, (x, y, h) in enumerate([(.05, .12, .24), (-.2, .72, .13), (.22, .9, .15)])]
    about = ("Mass: a square block that steps out upwards: neck, two rows of dentil blocks, plain steps, a hollow-moulded course and a top slab, alike on all four faces. Cut: coves under the cornice, stone joints as seams.")
    return about, tags("capital", ["corbel", "stepped capital", "capital block", "column top", "bracket stone", "cornice block"], "surface", {"Stone": M("limestone", finish=["carved"])}, **RUINS), [L("Stone", [grp("all", body+seams, size=.91)], .85)]


def inca_faces(n, rows, rng, zf=.25, d=.11, tilts=True):
    """Pillowed stones as separate rounded blocks standing proud of a dark core, on both faces."""
    out = []
    for j, (y0, y1, xs) in enumerate(rows):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            c = rng.choice(["#a7a193", "#9d978a", "#b0a999", "#948f83"]); name = f"{n}{j}_{i}"
            stone = [box("s", R([(a+b)/2, (y0+y1)/2, 0]), R([b-a-.018, y1-y0-.018, .5]), c, round=.30)]
            if tilts:   # two or three broad knocked planes so that no face is a smooth box
                for k in range(3):
                    x = rng.uniform(a+.1, b-.1); y = rng.uniform(y0+.1, y1-.1)
                    stone.append(box(f"cut{k}", R([x, y, zf+.205]), [.9, .9, .4], c, mode="sub", rotate=R([rng.uniform(-4, 4), rng.uniform(-4, 4), rng.uniform(0, 90)]), round=.05))
            out.append(grp(name, stone))
    return out


@design("walls/wall_ashlar_inca")
def wall_ashlar_inca():
    rng = random.Random(21)
    rows = [(0, 1.04, [-1.62, -.70, .46, 1.62]), (1.04, 2.12, [-1.62, -.93, .28, .98, 1.62]), (2.12, 3.0, [-1.62, -.64, .66, 1.62])]
    stones = clip("stones", inca_faces("stone", rows, rng), -1.5, 1.5, 0, 3.0)
    core = box("core", [0, 1.5, 0], [3.0, 2.94, .38], JT)
    about = ("Mass: nine large pillowed blocks of different widths in three courses, both faces, on a dark core that shows only as thin deep joints. Cut: broad knocked planes on each block. "
             "Ends and top flat and square, sockets at the ends.")
    return about, tags("wall", ["inca wall", "stone wall", "ashlar wall", "block wall", "temple wall", "megalithic wall"], "ground", {"Stone": M("granite")}, sockets=walls(), **RUINS), [L("Stone", [core, stones], .85)]


@design("walls/niche_trapezoid")
def niche_trapezoid():
    rng = random.Random(8)
    rows = [(0, .62, [-1.62, -.86, .02, .78, 1.62]), (.62, 1.52, [-1.62, -.30, .30, 1.62]), (1.52, 2.36, [-1.62, -.22, .22, 1.62]), (2.36, 3.0, [-1.62, -.95, 0, .95, 1.62])]
    st = inca_faces("stone", rows, rng)
    st = [s for s in st if s["name"] not in ("stone1_1", "stone2_1")]
    cut = lambda: trap("niche_cut", 1.50, 1.02, .62, 2.36, .7, ST_D, z=.35+.25-.35, mode="sub") 
    stones = clip("stones", st+[trap("niche_cut", 1.50, 1.02, .62, 2.36, .8, "#8a8476", z=.28, mode="sub")], -1.5, 1.5, 0, 3.0)
    core = grp("core_g", [box("core", [0, 1.5, 0], [3.0, 2.94, .38], JT), trap("niche_cut", 1.50, 1.02, .62, 2.36, .8, "#726c5e", z=.28, mode="sub")])
    back = grp("back", [box("bs", [0, 1.49, -.17], [1.7, 1.9, .18], "#6c6658"), box("bj", [0, 1.45, -.07], [1.8, .02, .03], JT, mode="sub"), box("bj2", [.08, 1.92, -.07], [.02, .95, .03], JT, mode="sub")])
    sill = box("sill", [0, .635, .05], [1.50, .07, .42], "#b0a999", round=.12)
    about = ("Mass: fitted pillowed blocks on a dark core. Cut: a deep trapezoid niche in the front face, wider at the foot, with a sill slab and a plain back stone; thin joints. Ends flat and square, sockets at the ends.")
    return about, tags("wall", ["niche wall", "inca niche", "trapezoid niche", "stone wall", "shrine wall", "alcove"], "ground", {"Stone": M("granite")}, sockets=walls(), **RUINS), [L("Stone", [core, back, stones, sill], .85)]


@design("carvings/relief_puma")
def relief_puma():
    C, D = "#aaa391", "#79725f"
    slab = [box("slab", [0, .545, -.02], [1.52, 1.05, .14], "#948d7b", round=.05)]
    for i, (x, y, w, h, r) in enumerate([(-.78, 1.10, .62, .28, 24), (-.40, 1.14, .42, .12, -6), (.82, 1.14, .30, .34, 40), (.83, .34, .20, .42, -20), (.80, .62, .14, .26, 8), (-.82, -.02, .12, .2, 40)]):
        slab.append(box(f"break{i}", R([x, y, 0]), R([w, h, .4]), D, mode="sub", rotate=[0, 0, r]))
    ledge = box("ledge", [-.02, .12, .08], [1.34, .10, .13], C, round=.15)
    def leg(n, pts, z, c=C): return spl(n, [(x, y, z, r) for x, y, r in pts], c, .02)
    z = .085
    far = [leg("far_hind", [(-.28, .58, .08), (-.19, .42, .055), (-.21, .28, .037), (-.14, .20, .04)], .05, "#9c9582"),
           leg("far_fore", [(.20, .58, .08), (.19, .40, .05), (.17, .24, .038), (.21, .20, .04)], .05, "#9c9582")]
    body = [ball("chest", [.20, .62, z], [.40, .38, .22], C, blend=.06), ball("rump", [-.34, .63, z], [.36, .34, .20], C, blend=.06),
            spl("belly", [(-.34, .63, z, .14), (-.08, .61, z, .125), (.18, .62, z, .165)], C, .05),
            spl("neck", [(.24, .68, z, .14), (.36, .77, z+.01, .095), (.43, .82, z+.02, .085)], C, .05),
            leg("near_hind", [(-.35, .62, .11), (-.30, .46, .075), (-.47, .33, .045), (-.45, .20, .038), (-.39, .19, .043)], .13),
            leg("near_fore", [(.24, .62, .10), (.31, .42, .058), (.38, .25, .042), (.43, .195, .045)], .13),
            spl("tail", [(-.47, .70, z, .045), (-.58, .62, z, .036), (-.62, .45, z, .031), (-.58, .30, z, .030), (-.64, .23, z, .033), (-.70, .27, z, .033)], C, .015)]
    head = [ball("skull", [.47, .85, .12], [.24, .22, .19], C, blend=.03), spl("muzzle", [(.51, .84, .13, .075), (.62, .815, .13, .052)], C, .03),
            spl("jaw", [(.47, .78, .12, .05), (.55, .725, .12, .032), (.61, .72, .12, .026)], C, .015),
            ball("brow", [.53, .90, .19], [.11, .045, .06], C, blend=.02), ball("ear", [.415, .955, .12], [.085, .11, .06], C, blend=.012)]
    cuts = [spl("mouth", [(.66, .775, .2, .024), (.58, .768, .2, .022), (.53, .775, .2, .011)], D, mode="sub"),
            ball("eye_socket", [.535, .868, .215], [.062, .04, .045], D, mode="sub"), ball("ear_hollow", [.418, .958, .152], [.04, .062, .03], D, mode="sub"),
            spl("nose_line", [(.645, .84, .19, .010), (.625, .80, .19, .010)], D, mode="sub"), spl("cheek_line", [(.47, .865, .22, .010), (.455, .815, .22, .010), (.49, .775, .215, .010)], D, mode="sub")]
    eye = [ball("eye", [.535, .868, .188], [.035, .03, .03], C)]
    fang = [spl("fang", [(.615, .79, .15, .014), (.610, .745, .15, .010)], C)]
    lines = [spl("shoulder", [(.12, .76, .20, .011), (.17, .63, .21, .011), (.28, .52, .20, .011)], D, mode="sub"),
             spl("haunch", [(-.42, .76, .19, .011), (-.23, .66, .20, .011), (-.25, .50, .20, .011)], D, mode="sub")]
    paws = []
    for n, (x, y, zz) in enumerate([(-.375, .195, .135), (.455, .198, .135), (-.12, .197, .06), (.235, .197, .06)]):
        paw = [ball("paw", [x, y, zz], [.13, .075, .09], C if n < 2 else "#9c9582")]
        paw += [box(f"toe{i}", R([x+.02+.028*i, y-.012, zz+.03]), [.010, .055, .09], D, mode="sub") for i in range(2)]
        paws.append(grp(f"foot{n}", paw))
    about = ("Mass: a broken-edged slab with a ledge. Added: a puma in high relief walking right: ribcage, rump and belly blended, four jointed legs, curving tail, head with muzzle and open jaw. Cut: broken corners, mouth, eye, ear, shoulder and haunch lines, toes.")
    return about, tags("relief", ["puma relief", "jaguar relief", "cat carving", "stone carving", "wall plaque", "big cat"], "wall", {"Stone": M("limestone", finish=["carved"], condition=["chipped"])}, depicts="puma", **RUINS), \
        [L("Stone", slab+[ledge]+far+[grp("puma", body+head+lines+cuts)]+eye+fang+paws, .85)]


@design("floors/channel_stone")
def channel_stone():
    rng = random.Random(14)
    def seg(n, x0, x1, c):
        return grp(n, [box("block", R([(x0+x1)/2, .22, 0]), R([x1-x0-.012, .44, .62]), c, round=.10),
                       box("trough", R([(x0+x1)/2, .44, 0]), [1.0, .42, .28], "#77725f", mode="sub")])
    parts = clip("blocks", [seg("a", -.95, -.20, TONES[1]), seg("b", -.20, .38, TONES[3]), seg("c", .38, .95, TONES[0])], -.75, .75)
    floor = box("bed", [0, .10, 0], [1.5, .14, .40], "#77725f")
    flakes = []
    for i, (x, y, z) in enumerate([(-.5, .45, .32), (.1, .44, .33), (.55, .0, .33), (-.3, .45, -.32), (.2, .45, .135), (-.62, .445, -.135), (.46, .445, .14), (-.1, .02, -.33), (.7, .45, -.32)]):
        flakes.append(box(f"nick{i}", R([x, y, z]), R([rng.uniform(.07, .15), .05, .05]), ST_D, mode="sub", rotate=R([45, rng.uniform(-25, 25), rng.uniform(-10, 10)])))
    about = ("Mass: a run of three dressed blocks. Cut: a square channel along the top, joints, nicked edges. Ends flat and square with the channel cut straight through, so copies 1.5 m apart carry the water on. Water socket in the channel.")
    return about, tags("channel", ["water channel", "gutter", "aqueduct", "drain", "stone trough", "irrigation channel"], "ground", {"Stone": M("granite")},
                       sockets={"water": {"for": "water", "at": [0, .34, 0], "size": .28}}, **RUINS), [L("Stone", [floor, parts]+flakes, .85)]


@design("walls/wall_plaster_brick")
def wall_plaster_brick():
    BK, MO, PL, PLD = "#ad5e3e", "#d8ccb0", "#e9dfc4", "#c4b291"
    rng = random.Random(17)
    nc = 18; ys = [3.0*i/nc for i in range(nc+1)]
    brick = [box("core", [0, 1.5, 0], [3.0, 3.0, .46], BK)]
    brick.append(ashlar("mortar", 3.0, ys, [8+(i % 2) for i in range(nc)], .23, MO, j=.028, d=.035))
    bricks = grp("bricks", brick)
    def hole(n, cx, cy, rx, ry, seed, z):
        r = random.Random(seed); kids = [cyl("mid", R([cx, cy, z]), r4(min(rx, ry)*.95), .12, PLD, axis="z")]
        for i in range(26):
            a = 2*math.pi*i/26+r.uniform(-.1, .1); k = r.uniform(.68, .98); w = r.uniform(.10, .25)
            kids.append(box(f"e{i}", R([cx+rx*k*math.cos(a), cy+ry*k*math.sin(a), z]), R([w, w*r.uniform(.55, 1.0), .12]), PLD, rotate=[0, 0, r4(r.uniform(0, 90))]))
            if i % 2: kids.append(cyl(f"m{i}", R([cx+rx*.42*math.cos(a), cy+ry*.42*math.sin(a), z]), r4(max(rx, ry)*.3), .12, PLD, axis="z"))
        return grp(n, kids, mode="sub")
    def crack(n, pts, z): return spl(n, [(x, y, z, .011) for x, y in pts], "#8d7c5e", mode="sub")
    def coat(n, z, holes, cracks):
        return grp(n, [box("skin", R([0, 1.5, z]), [3.0, 3.0, .06], PL)]+[hole(f"hole{i}", *h, z=z) for i, h in enumerate(holes)]+[crack(f"crack{i}", c, z+math.copysign(.030, z)) for i, c in enumerate(cracks)])
    front = coat("front", .248, [(1.28, 1.95, .62, .66, 1), (-.98, .55, .66, .50, 2), (-.70, 2.42, .17, .12, 5)],
                 [[(.75, 2.5), (.45, 2.68), (.38, 3.0)], [(.72, 1.55), (.3, 1.32), (.18, .95), (-.3, .75)], [(-.72, 2.32), (-.9, 1.95), (-1.5, 1.78)], [(-.6, 2.5), (-.25, 2.65), (-.12, 3.0)]])
    back = coat("back", -.248, [(-1.1, 1.6, .5, .6, 3), (.9, .45, .55, .42, 4)], [[(-.6, 1.8), (-.1, 2.3), (.3, 2.35)], [(.9, .9), (1.1, 1.6), (1.5, 1.75)]])
    about = ("Mass: a brick wall with a thick coat of lime plaster on both faces. Cut: ragged patches fallen out of the plaster that show the courses and mortar joints of the brick, and a few cracks. Ends flat and square, sockets at the ends.")
    return about, tags("wall", ["plaster wall", "brick wall", "worn wall", "ruined wall", "house wall", "crumbling wall"], "ground", {"Brick": M("brick"), "Plaster": M("plaster", condition=["cracked"])}, sockets=walls(), **TOWN), \
        [L("Brick", [bricks], .9), L("Plaster", [front, back, box("top_coat", [0, 3.005, 0], [3.0, .05, .556], PL)], .9)]


@design("walls/wall_adobe_brick")
def wall_adobe_brick():
    rng = random.Random(29); tones = ["#c08759", "#b67c50", "#c99365", "#ae754b"]
    n = 11; h = 3.0/n; bw = .62; out = []
    for j in range(n):
        x = -1.5-(bw/2 if j % 2 else 0)-.02; i = 0
        while x < 1.5:
            w = bw+rng.uniform(-.05, .05)
            if x+w > 1.38: w = 1.62-x
            d = .50+rng.uniform(-.012, .018)
            out.append(box(f"b{j}_{i}", R([x+w/2, h*j+h/2+rng.uniform(-.006, .006), 0]), R([w-.045, h-.045+rng.uniform(-.01, .008), d]), rng.choice(tones), round=.32, rotate=R([0, 0, rng.uniform(-.8, .8)])))
            x += w; i += 1
    bricks = clip("bricks", out, -1.5, 1.5, 0, 3.0)
    mortar = box("mortar", [0, 1.5, 0], [3.0, 2.96, .42], "#976a46")
    nicks = chips("nicks", rng, 22, -1.4, 1.4, .1, 2.9, .262, .032, "#8f5c39")
    about = ("Mass: sun-dried mud bricks in running bond, each a rounded block a little out of true, proud of a recessed mud mortar, both faces. Cut: nicks. Ends and top flat and square, sockets at the ends.")
    return about, tags("wall", ["adobe wall", "mud brick wall", "brick wall", "pueblo wall", "house wall", "clay wall"], "ground", {"Adobe": M("adobe")}, sockets=walls(), **TOWN), [L("Adobe", [mortar, bricks, nicks], .95)]


@design("doors/doorframe_vine")
def doorframe_vine():
    C, L_, D = "#aba28d", "#c0b79f", "#82796a"
    ow, oh, fw, dp = 1.30, 2.34, .40, .56; X = ow/2+fw/2; top = oh+fw
    parts = [box("jamb", R([X, oh/2+.1, 0]), R([fw, oh-.2+.02, dp-.08]), D, mirror="x"),
             box("lintel", R([0, oh+fw/2, 0]), R([ow+2*fw, fw, dp-.08]), D),
             box("plinth", R([X, .19, 0]), R([fw+.07, .38, dp+.04]), C, round=.08, mirror="x"),
             box("cap", R([0, top+.015, 0]), R([ow+2*fw+.06, .07, dp]), C, round=.15)]
    # raised borders round both edges of the carved band, on both faces
    zf = dp/2-.04; bw = .055
    def rim(n, x0, x1, y0, y1): return box(n, R([(x0+x1)/2, (y0+y1)/2, zf]), R([x1-x0, y1-y0, .075]), L_, round=.2)
    rims = [grp("rims", [rim("in_v", ow/2, ow/2+bw, .36, oh+bw), rim("out_v", ow/2+fw-bw, ow/2+fw, .36, top), rim("foot", ow/2, ow/2+fw, .37, .37+bw)], mirror="x"),
            rim("in_h", -ow/2-bw, ow/2+bw, oh, oh+bw), rim("out_h", -ow/2-fw, ow/2+fw, top-bw, top)]
    vines = []; t = .020
    def leaf(n, x, y, a, s=1.0): return ball(n, R([x, y, zf+.012]), R([.105*s, .048*s, .045]), L_, rotate=[0, 0, r4(a)])
    def stem(n, pts, r=t): return spl(n, [(x, y, zf+.012, r) for x, y in pts], L_)
    def curl(n, cx, cy, r, a0, hand): return spl(n, [(x, y, zf+.012, w) for x, y, w in sp(cx, cy, r, 1.3, a0, hand, .019, t1=.014)], L_)
    # jambs: one flowing stem, curls left and right in turn
    m = 6; y0, y1 = .46, oh+.02; step = (y1-y0)/m; kids = []
    wave = [(X+(.085 if i % 2 else -.085), y0+step*i/2) for i in range(0, 2*m+1)]
    wave = [(X+.09*math.sin(math.pi*i/2), y0+step*i/2) for i in range(2*m+1)]
    kids.append(stem("stem", wave))
    for i in range(m):
        s = 1 if i % 2 else -1; yy = y0+step*(i+.5)
        cx = X-s*.042
        kids.append(curl(f"curl{i}", cx, yy, .088, 180 if s < 0 else 0, -s))
        kids += [leaf(f"leaf{i}a", X+s*.095, yy-step*.36, 55*s), leaf(f"leaf{i}b", X+s*.10, yy+step*.34, -50*s)]
    vines.append(grp("jamb_vine", kids, mirror="x"))
    yc = oh+fw/2+.0; kids = []
    xs, xe = .17, ow/2+fw-.09; k = 3; st = (xe-xs)/k
    kids.append(stem("stem", [(xs+st*i/2, yc+.09*math.sin(math.pi*i/2)) for i in range(2*k+1)]))
    for i in range(k):
        s = 1 if i % 2 else -1; xx = xs+st*(i+.5)
        kids.append(curl(f"curl{i}", xx, yc-s*.042, .086, 90 if s < 0 else 270, s))
        kids += [leaf(f"leaf{i}a", xx-st*.38, yc+s*.095, 40*s), leaf(f"leaf{i}b", xx+st*.36, yc+s*.10, -40*s)]
    vines.append(grp("lintel_vine", kids, mirror="x"))
    rose = [cyl("boss", R([0, yc, zf+.008]), .048, .06, L_, axis="z", round=.6)]
    rose += [grp("petals", [ball("p", [0, 0, 0], [.055, .085, .045], L_)], at=R([0, yc, zf+.008]), repeat=rad(8, .085, "z"))]
    vines.append(grp("rosette", rose))
    both = grp("faces", rims+vines, mirror="z")
    seams = [box(f"joint{i}", R([x, y, 0]), R([w, h, 1]), JT, mode="seam", blend=.012, chamfer=True) for i, (x, y, w, h) in enumerate([(X, .38, .6, .008), (-X, .38, .6, .008), (X, oh, .5, .008), (-X, oh, .5, .008)])]
    about = ("Mass: two jambs on plinth blocks and a lintel with a cap slab, open. Added: raised borders, a flowing vine stem with curls and leaves up each jamb and along the lintel to a rosette, on both faces. Cut: stone joints. The opening cut ends behind the frame.")
    return about, tags("doorway", ["door frame", "stone doorway", "carved doorway", "portal", "temple entrance", "vine arch"], "opening", {"Stone": M("limestone", finish=["carved"])},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [r4(ow+fw), r4(oh+fw/2)]}, **TOWN), [L("Stone", parts+[both]+seams, .85)]


# ================================================================ PART 2
CR, CR_L, CR_D, CR_J = "#c6baa0", "#d6ccb4", "#a2977f", "#6e6450"
WD, WD_L, WD_D, WD_K = "#8d5635", "#aa7048", "#6a3d26", "#38210f"
IR, IR_L = "#3b3c3e", "#6a6d70"
CSTONE = {"material": "limestone", "finish": ["carved"]}
CWOOD = {"material": "mahogany", "finish": ["carved"]}
def turned(seq, sides=("front",)): return seq
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=.06, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def sb(n, y0, y1, a, b, c, rd=.08): return bx(n, -a, a, y0, y1, -b, b, c, rd)
def seamline(n, at, size, c=CR_J): return box(n, R(at), R(size), c, mode="seam", blend=.012, chamfer=True)
def strand(n, pts, c, r=None): return spl(n, [(x, y, z, w) for x, y, z, w in pts], c)
def scroll(n, cx, cy, z, r0, turns, a0, hand, t, c, lead=()):
    return spl(n, [(x, y, z, w) for x, y, w in sp(cx, cy, r0, turns, a0, hand, t, lead=lead, t1=t*.72)], c)
def notched(n, cx, cy, w, h, z, d, k, c, **kw):
    """A tablet with its four corners bitten out: the panel shape of the kit."""
    kids = [box("t", R([cx, cy, z]), R([w, h, d]), c)]
    kids += [cyl(f"n{i}", R([cx+sx*w/2, cy+sy*h/2, z]), k, d+.2, c, axis="z", mode="sub") for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    return grp(n, kids, **kw)


@design("windows/window_stone_moulded")
def window_stone_moulded():
    ow, oh, y0 = .92, 1.22, .20; fw = .22; X = ow/2
    parts = [bx("jamb", X, X+fw-.04, y0, y0+oh, -.23, .23, CR_D, .02, mirror="x"), bx("head", -X-fw+.04, X+fw-.04, y0+oh, y0+oh+fw-.04, -.23, .23, CR_D, .02)]
    # two stepped mouldings round the opening, on both faces
    def band(n, a, b, z0, z1, c):
        return [bx(n+"_v", X+a, X+b, y0-.01, y0+oh+b, z0, z1, c, .16, mirror="x"), bx(n+"_h", -X-b, X+b, y0+oh+a, y0+oh+b, z0, z1, c, .16)]
    faces = band("outer", .135, fw, .20, .285, CR_L)+band("mid", .055, .14, .19, .255, CR)+band("inner", 0, .05, .18, .275, CR_L)
    both = grp("faces", faces, mirror="z")
    top = y0+oh+fw
    cornice = [sb("c1", top-.01, top+.05, X+fw+.02, .27, CR, .15), sb("c2", top+.045, top+.11, X+fw+.07, .30, CR_D, .3), sb("c3", top+.105, top+.19, X+fw+.12, .33, CR_L, .1)]
    sill = [sb("s1", 0, .075, X+fw+.03, .27, CR_D, .3), sb("s2", .07, .14, X+fw+.11, .32, CR_L, .12), sb("s3", .135, .205, X+fw+.06, .29, CR, .15)]
    seams = [seamline(f"j{i}", [s*(X+fw/2), y, 0], [fw+.08, .009, 1]) for i, (s, y) in enumerate([(1, .52), (-1, .52), (1, .84), (-1, .84), (1, 1.16), (-1, 1.16), (1, y0+oh), (-1, y0+oh)])]
    seams += [seamline("jt", [.22, top+.09, 0], [.009, .24, 1]), seamline("jt2", [-.30, top+.09, 0], [.009, .24, 1]), seamline("jb", [.14, .1, 0], [.009, .24, 1])]
    about = ("Mass: two jambs and a head round an open hole. Added: stepped mouldings on both faces, a three-step cornice and a moulded sill. Cut: stone joints. The wall cut ends behind the frame.")
    return about, tags("window", ["stone window", "window frame", "colonial window", "moulded window", "window surround"], "opening", {"Stone": CSTONE},
                       cut={"shape": "rect", "at": [0, .10, 0], "size": [r4(ow+fw), r4(oh+fw/2+y0-.10)]}, **TOWN), [L("Stone", parts+[both]+cornice+sill+seams, .8)]


@design("columns/pedestal_scroll")
def pedestal_scroll():
    a, b = .29, .23
    stone = [sb("plinth", 0, .15, .42, .36, CR_D, .1), sb("torus", .145, .235, .385, .325, CR_L, .45), sb("fillet", .23, .27, .345, .285, CR, .15)]
    die = [sb("die", .265, 1.19, a, b, CR, .025)]
    pw, ph, cy = .41, .70, .73
    def ring(n, z, rot):
        return grp(n, [grp("groove", [notched("o", 0, cy, pw, ph, z, .07, .085, CR_D), notched("i", 0, cy, pw-.085, ph-.085, z, .2, .085, CR_D, mode="sub")], mode="sub")], rotate=[0, rot, 0])
    cuts = []
    for n, z, rot, w in (("f", b, 0, 0), ("bk", b, 180, 0)):
        cuts.append(grp(n, [grp("o", [box("t", R([0, cy, z]), R([pw, ph, .06]), CR_D)]+[cyl(f"n{i}", R([sx*pw/2, cy+sy*ph/2, z]), .08, .3, CR_D, axis="z", mode="sub") for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))])], rotate=[0, rot, 0], mode="sub"))
    die += cuts
    stone.append(grp("shaft", die))
    stone += [grp("field", [notched("f", 0, cy, pw-.10, ph-.10, b-.022, .028, .08, CR_L)], mirror="z"),
              grp("side_fields", [grp("s", [notched("f", 0, cy, .30, ph-.10, a+.004, .028, .07, CR_L)], rotate=[0, 90, 0])], mirror="x")]
    stone += [sb("astragal", 1.185, 1.255, .345, .285, CR_L, .5), sb("bell", 1.25, 1.50, .28, .22, CR, .03)]
    stone += [sb("ab_neck", 1.495, 1.555, .365, .29, CR_D, .2), sb("abacus", 1.55, 1.66, .42, .34, CR_L, .08)]
    # the capital: two big curls under the abacus with a leaf between, front and back
    z = b+.005; cap = []
    cap += [cyl("eye_disc", R([.29, 1.395, 0]), .125, 2*z-.02, CR_D, axis="z", round=.02, mirror="x")]
    face = [grp("v", [scroll("vol", .29, 1.395, z+.012, .108, 1.7, 90, 1, .026, CR_L, lead=[(.02, 1.495), (.16, 1.51)]), ball("eye", R([.29, 1.395, z+.012]), [.05, .05, .05], CR_L),
                      scroll("curl", .115, 1.305, z+.008, .05, 1.3, 90, -1, .018, CR_L, lead=[(.03, 1.42)])], mirror="x"),
            ball("leaf", [0, 1.40, r4(z)], [.075, .19, .07], CR_L), ball("leaf_l", [.055, 1.40, r4(z)], [.05, .15, .055], CR_L, rotate=[0, 0, -28], mirror="x"),
            ball("bud", [0, 1.29, r4(z)], [.07, .06, .07], CR_L), box("midrib", R([0, 1.40, z+.036]), [.012, .15, .02], CR_D, mode="sub")]
    cap.append(grp("faces", [grp("front", face, mirror="z")]))
    about = ("Mass: a square shaft between a moulded foot and a capital. Cut: a notched-corner panel with a raised field on every face. Added: two large volutes, small curls and a leaf front and back, abacus.")
    return about, tags("pedestal", ["scroll pedestal", "column base", "statue stand", "pilaster", "stone post", "plant stand"], "ground", {"Stone": CSTONE}, **TOWN), [L("Stone", stone+cap, .8)]


@design("columns/column_fluted_short")
def column_fluted_short():
    rs = .46; top = 1.78
    shaft = [lathe("shaft", [0, 0, 0], [[0, 0], [rs, .004], [rs*.985, .7], [rs*.95, 1.4], [rs*.91, top], [0, top+.004]], CR)]
    flute = spl("flute", [(0, -.1, rs+.022, .066), (0, .6, rs*.985+.022, .065), (0, 1.1, rs*.955+.022, .063), (0, 1.62, rs*.92+.022, .059)], CR_D, mode="sub")
    shaft += [grp(f"fl{i}", [flute], rotate=[0, i*22.5, 0], mode="sub") for i in range(16)]
    cap = [lathe("neck", [0, 0, 0], [[0, top-.01], [.43, top], [.43, 1.95], [0, 1.955]], CR),
           {"name": "astragal", "preset": "torus", "at": [0, 1.80, 0], "major": .44, "minor": .055, "axis": "y", "color": CR_L, "blend": 0},
           cyl("fillet", [0, 1.95, 0], .48, .05, CR_L, round=.1),
           lathe("echinus", [0, 0, 0], [[0, 1.965], [.46, 1.97], [.57, 2.005], [.625, 2.06], [.635, 2.11], [.61, 2.16], [0, 2.17]], CR),
           sb("abacus", 2.155, 2.30, .70, .70, CR, .05), sb("cap_top", 2.295, 2.46, .74, .74, CR_L, .08)]
    flakes = [box(f"nick{i}", R([x, y, z]), [.09, .05, .05], CR_D, mode="sub", rotate=R([45, ry, 20])) for i, (x, y, z, ry) in enumerate([(.73, 2.46, .2, 90), (-.3, 2.30, .74, 0), (.5, 2.16, .70, 0), (-.73, 2.38, -.4, 90)])]
    about = ("Mass: a tapering shaft without base under a cushion capital and a two-step square abacus. Cut: sixteen round-headed flutes running out at the foot, nicks in the abacus edges.")
    return about, tags("column", ["fluted column", "stone column", "pillar", "doric column", "temple column", "colonial column"], "ground", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["weathered"]}}, **TOWN), \
        [L("Stone", [grp("Shaft", shaft)]+cap+flakes, .85)]


def extz(n, prof, w, c, C=6.0):
    """Side outline [(y, depth)] standing out from z = 0, width w: a huge lathe about a far axis, clipped."""
    y0, y1 = prof[0][0], prof[-1][0]; m = (y0+y1)/2; d = max(p[1] for p in prof)
    return grp(n, [{"name": "l", "brush": "lathe", "at": [0, r4(m), -C], "profile": [R([C+q, y-m]) for y, q in prof], "color": c, "blend": 0},
                   box("clip", R([0, m, d/2]), R([w, y1-y0, d+.02]), c, mode="intersect")])


@design("brackets/bracket_wood_scroll")
def bracket_wood_scroll():
    prof = [(.05, .20), (.10, .34), (.18, .40), (.28, .42), (.38, .45), (.47, .54), (.55, .68), (.63, .84), (.70, .93), (.80, .93), (.86, .90)]
    w = .34
    wood = [bx("plate", -.20, .20, 0, 1.0, 0, .11, WD_D, .04),
            extz("body", prof, w, WD),
            cyl("roll_front", [0, .73, .91], .15, w+.03, WD, axis="x", round=.05), cyl("roll_low", [0, .235, .25], .19, w+.03, WD, axis="x", round=.05),
            bx("beam", -.19, .19, .855, 1.05, 0, 1.10, WD, .03), bx("nose1", -.205, .205, .95, 1.07, 1.02, 1.22, WD_L, .12), bx("nose2", -.195, .195, .895, .955, 1.06, 1.16, WD_D, .3),
            bx("cap", -.21, .21, 1.045, 1.12, 0, 1.24, WD_L, .1)]
    seams = [box("s_beam", [0, .965, .55], [.7, .007, 1.0], WD_K, mode="seam", blend=.010, chamfer=True), box("s_beam2", [0, .9, .5], [.7, .007, .9], WD_K, mode="seam", blend=.010, chamfer=True),
             box("s_roll", [.06, .73, .93], [.014, .4, .4], WD_K, mode="seam", blend=.016, mirror="x"), box("s_roll2", [.07, .23, .26], [.014, .5, .5], WD_K, mode="seam", blend=.016, mirror="x")]
    # carved scrolls raised on both cheeks, drawn in (z, y)
    X = w/2+.016
    def onside(n, pts, c=WD_L): return spl(n, [(X, y, z, t) for z, y, t in pts], c)
    def curl(n, z, y, r0, turns, a0, hand, t, lead=()): return onside(n, sp(z, y, r0, turns, a0, hand, t, lead=lead, t1=t*.75))
    side = [curl("roll_eye", .91, .73, .115, 1.6, 90, -1, .027, lead=[(.45, .43), (.62, .55), (.74, .80)]),
            curl("low_eye", .25, .235, .14, 1.6, 270, -1, .029, lead=[(.66, .66), (.50, .42), (.36, .11)]),
            curl("mid_a", .24, .59, .115, 1.5, 0, 1, .026, lead=[(.33, .40), (.37, .50)]),
            curl("mid_b", .46, .70, .085, 1.4, 180, -1, .022, lead=[(.30, .77), (.37, .79)]),
            curl("tip", .17, .77, .048, 1.3, 270, 1, .018),
            onside("rim", [(.14, .815, .018), (.45, .815, .018), (.70, .83, .016)])]
    wood.append(grp("carving", side, mirror="x"))
    about = ("Mass: a wall plate, a long beam with a stepped moulded nose and, under it, a deep S-curved console with a roll at each end. Added: carved scrolls in relief on both cheeks. Cut: grooves round the rolls and along the beam.")
    return about, tags("bracket", ["corbel", "wooden bracket", "beam support", "console", "carved support", "eave bracket"], "wall", {"Wood": CWOOD}, **TOWN), [L("Wood", [grp("all", wood+seams, size=.96)], .6)]


@design("columns/capital_wood")
def capital_wood():
    wood = [lathe("shaft", [0, 0, 0], [[0, 0], [.235, .004], [.235, .22], [0, .224]], WD),
            {"name": "torus", "preset": "torus", "at": [0, .235, 0], "major": .255, "minor": .045, "axis": "y", "color": WD_L, "blend": 0},
            lathe("bell", [0, 0, 0], [[0, .22], [.25, .25], [.245, .45], [.27, .62], [.33, .76], [.37, .82], [0, .825]], WD_D)]
    def leaf(n, a, y0, y1, r0, r1, w, c):
        h = y1-y0; lean = math.degrees(math.atan2(r1-r0, h)); m = (y0+y1)/2; rm = (r0+r1)/2+.012
        kids = [ball("tongue", R([0, m, rm]), R([w, h*1.12, .065]), c, rotate=[r4(lean), 0, 0])]
        kids += [ball(f"tooth{i}", R([sx*w*.40, y0+h*t, r0+(r1-r0)*t+.010]), R([w*.42, h*.17, .040]), c, rotate=R([lean, 0, -sx*38])) for i, (sx, t) in enumerate(((1, .30), (-1, .30), (1, .58), (-1, .58)))]
        kids.append(spl("tip", [(0, y1-.05, r1+.012, .030), (0, y1+.008, r1+.045, .030), (0, y1-.012, r1+.085, .024), (0, y1-.045, r1+.080, .018)], c))
        kids.append(spl("rib", [(0, y0, r0+.047, .010), (0, m, rm+.036, .010), (0, y1-.04, r1+.050, .010)], WD_K, mode="sub"))
        return grp(f"{n}{a}", kids, rotate=[0, a, 0])
    wood += [leaf("low", a, .26, .47, .255, .285, .165, WD_L) for a in range(0, 360, 45)]
    wood += [leaf("high", a+22.5, .34, .64, .235, .315, .125, WD) for a in range(0, 360, 45)]
    vol = [cyl("disc", [.34, .70, 0], .115, .64, WD_D, axis="z", round=.03, mirror="x")]
    face = [grp("v", [scroll("vol", .34, .70, .33, .108, 1.7, 90, 1, .026, WD_L, lead=[(.05, .60), (.17, .80)]), ball("eye", [.34, .70, .33], [.05]*3, WD_L),
                      scroll("curl", .10, .68, .318, .045, 1.3, 270, 1, .016, WD_L, lead=[(.04, .56)])], mirror="x")]
    ros = [cyl("heart", [0, .875, .41], .033, .05, WD_D, axis="z", round=.5), grp("petals", [ball("p", [0, 0, 0], [.036, .070, .045], WD_L)], at=[0, .875, .40], repeat=rad(9, .058, "z"))]
    wood += vol+[grp("faces", [grp("front", face+ros, mirror="z")])]
    top = [sb("ab_low", .80, .86, .40, .37, WD_D, .2), sb("abacus", .855, .93, .47, .42, WD, .06), sb("ab_top", .925, .965, .49, .44, WD_L, .2)]
    top += [cyl(f"cz{i}", [0, .89, s*1.25], .85, .3, WD, mode="sub") for i, s in enumerate((1, -1))]
    wood.append(grp("Abacus", top))
    about = ("Mass: a bell on a short round shaft with a neck ring. Added: two staggered rows of acanthus leaves with curled tips, volutes under the corners front and back, a flower on the abacus. Cut: leaf veins, abacus mouldings.")
    return about, tags("capital", ["wooden capital", "corinthian capital", "column top", "carved capital", "acanthus capital"], "surface", {"Wood": CWOOD}, **TOWN), [L("Wood", wood, .55)]


@design("columns/pedestal_flower")
def pedestal_flower():
    a = .40; b = .40
    stone = [sb("plinth", 0, .19, .57, .57, CR_D, .06), sb("step", .185, .24, .535, .535, CR, .1), sb("cyma", .235, .30, .485, .485, CR_L, .45), sb("fillet", .295, .335, .445, .445, CR_D, .1)]
    die = [sb("die", .33, 1.11, a, b, CR, .02)]
    pw, ph, cy = .61, .60, .72
    for rot in (0, 90, 180, 270):
        die.append(grp(f"cut{rot}", [grp("o", [box("t", [0, cy, b], [pw, ph, .08], CR_D)]+[cyl(f"n{i}", R([sx*pw/2, cy+sy*ph/2, b]), .085, .3, CR_D, axis="z", mode="sub") for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))])], rotate=[0, rot, 0], mode="sub"))
    stone.append(grp("shaft", die))
    for rot in (0, 90, 180, 270):
        lip = grp("lip", [notched("o", 0, cy, pw-.04, ph-.04, b-.028, .045, .085, CR_L), notched("i", 0, cy, pw-.11, ph-.11, b-.028, .2, .085, CR_L, mode="sub")])
        fl = [grp("petals", [ball("p", [0, 0, 0], [.070, .175, .055], CR_L)], at=[0, cy, b-.026], repeat=rad(16, .135, "z")),
              cyl("ring", [0, cy, b-.02], .082, .05, CR_D, axis="z", round=.3), ball("dome", [0, cy, b-.005], [.12, .12, .09], CR_L)]
        veins = grp("veins", [box("v", [0, 0, 0], [.010, .09, .03], CR_D)], at=[0, cy, b+.002], repeat=rad(16, .155, "z"), mode="sub")
        stone.append(grp(f"face{rot}", [lip, grp("daisy", fl[:1]+[veins]), *fl[1:]], rotate=[0, rot, 0]))
    stone += [sb("c1", 1.105, 1.15, .435, .435, CR_D, .15), sb("c2", 1.145, 1.20, .48, .48, CR, .45), sb("c3", 1.195, 1.235, .51, .51, CR_D, .1), sb("top", 1.23, 1.35, .565, .565, CR_L, .08)]
    cracks = [box("crack", [.19, 1.30, .565], [.010, .14, .05], CR_J, mode="sub", rotate=[0, 0, 14]), box("crack2", [-.57, .09, .15], [.05, .12, .010], CR_J, mode="sub", rotate=[20, 0, 0])]
    about = ("Mass: a square die between a stepped base and a moulded cornice. Cut: a notched-corner panel on every face. Added: a moulding inside each panel and a sixteen-petal flower with a domed heart.")
    return about, tags("pedestal", ["flower pedestal", "statue base", "plinth", "stone block", "statue stand", "column base"], "ground", {"Stone": CSTONE}, **TOWN), [L("Stone", stone+cracks, .8)]


@design("doors/doorframe_wood_carved")
def doorframe_wood_carved():
    ow, oh, fw = 1.30, 2.24, .28; X = ow/2+fw/2; z = .28
    core = [bx("jamb", ow/2, ow/2+fw, 0, oh+.02, -z+.04, z-.04, WD_D, .02, mirror="x"), bx("lintel", -ow/2-fw, ow/2+fw, oh, oh+.34, -z+.04, z-.04, WD_D, .02)]
    pil = [bx("foot", -.165, .165, 0, .32, z-.09, z+.015, WD, .05), bx("foot_cap", -.155, .155, .315, .37, z-.09, z, WD_L, .25),
           grp("shaft", [bx("s", -.13, .13, .365, oh-.34, z-.09, z-.012, WD, .02), bx("slot", -.072, .072, .47, oh-.44, z-.045, z+.1, WD_K, .02, mode="sub")]),
           bx("bead", -.022, .022, .52, oh-.49, z-.07, z-.02, WD_L, .5),
           bx("neck", -.155, .155, oh-.345, oh-.30, z-.09, z+.004, WD_L, .25), bx("block", -.125, .125, oh-.305, oh-.05, z-.09, z-.012, WD, .02),
           strand("x1", [(-.075, oh-.26, z, .018), (0, oh-.18, z, .024), (.075, oh-.09, z, .018)], WD_L), strand("x2", [(.075, oh-.26, z, .018), (0, oh-.18, z, .024), (-.075, oh-.09, z, .018)], WD_L),
           bx("cap", -.165, .165, oh-.055, oh+.02, z-.09, z+.02, WD_L, .2),
           bx("rblock", -.135, .135, oh+.015, oh+.32, z-.09, z+.008, WD, .03),
           cyl("disc", [0, oh+.17, z+.008], .092, .035, WD_L, axis="z", round=.2), cyl("disc_in", [0, oh+.17, z+.03], .045, .04, WD_D, axis="z", round=.6)]
    y = oh+.17
    frieze = [bx("rail_lo", -ow/2+.02, ow/2-.02, oh, oh+.045, z-.09, z, WD_L, .3), bx("rail_hi", -ow/2+.02, ow/2-.02, oh+.285, oh+.33, z-.09, z, WD_L, .3),
              bx("field", -ow/2+.02, ow/2-.02, oh+.04, oh+.29, z-.09, z-.04, WD_K, .01),
              ball("shield", [0, y, z-.035], [.17, .21, .07], WD_L), ball("shield_in", [0, y, z-.008], [.085, .12, .05], WD),
              grp("vine", [scroll("s1", .185, y-.01, z-.032, .082, 1.4, 180, -1, .022, WD_L, lead=[(.075, y-.09)]),
                           scroll("s2", .36, y+.015, z-.032, .078, 1.4, 180, 1, .021, WD_L, lead=[(.22, y+.09)]),
                           scroll("s3", .52, y-.012, z-.032, .064, 1.3, 180, -1, .019, WD_L, lead=[(.40, y-.085)]),
                           ball("leaf", [.445, y+.078, z-.035], [.11, .045, .045], WD_L, rotate=[0, 0, 25]), ball("leaf2", [.27, y-.07, z-.035], [.10, .045, .045], WD_L, rotate=[0, 0, 35])], mirror="x")]
    top = oh+.33
    crown = [sb("c1", top-.01, top+.05, ow/2+fw+.015, z+.01, WD_D, .2), sb("c2", top+.045, top+.10, ow/2+fw+.05, z+.035, WD, .4), sb("c3", top+.095, top+.17, ow/2+fw+.085, z+.065, WD_L, .12)]
    crown.append(grp("ears", [sb("e1", top-.015, top+.05, .175, z+.035, WD, .2), sb("e2", top+.045, top+.105, .205, z+.065, WD_L, .4), sb("e3", top+.10, top+.195, .235, z+.095, WD, .12)], at=[X, 0, 0]))
    crown[-1]["mirror"] = None
    del crown[-1]["mirror"]
    ears = crown.pop(); crown.append(ears); crown.append(grp("ears_l", ears["children"], at=[-X, 0, 0]))
    both = grp("faces", [grp("pils", [grp("pil", pil, at=[X, 0, 0]), grp("pil_l", pil, at=[-X, 0, 0])]), *frieze], mirror="z")
    about = ("Mass: two jambs and a deep lintel round an open way. Added: pilasters with plinths, sunk panels and crossed carving, rosette blocks, a frieze with a shield between scrolls, a stepped cornice breaking forward over the pilasters; both faces.")
    return about, tags("doorway", ["door frame", "wooden doorway", "carved doorway", "colonial door frame", "portal"], "opening", {"Wood": CWOOD},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [r4(ow+fw), r4(oh+.17)]}, **TOWN), [L("Wood", core+[both]+crown, .6)]


@design("windows/window_turned_bars")
def window_turned_bars():
    w, y0, y1 = .50, .14, 1.40
    frame = [bx("jamb", w, w+.13, .10, y1+.02, -.26, .26, WD, .06, mirror="x"),
             bx("head", -w-.23, w+.23, y1, y1+.17, -.28, .29, WD_L, .08), bx("sill", -w-.23, w+.23, 0, .11, -.28, .29, WD, .08), bx("sill2", -w-.16, w+.16, .10, y0+.02, -.27, .27, WD_D, .12)]
    frame += [bx("stop", w-.045, w+.01, y0, y1, -.09, .09, WD_D, .1, mirror="x")]
    h = (y1-y0-2*.07)/3
    for i in (1, 2):
        yy = y0+i*h+(i-1)*.07
        frame.append(bx(f"rail{i}", -w-.01, w+.01, yy, yy+.07, -.085, .085, WD_L, .15))
    for i in range(3):
        a = y0+i*(h+.07); H = h+.03; a -= .015
        P = [(.030, .005), (.030, .09), (.018, .12), (.036, .17), (.019, .21), (.026, .30), (.040, .42), (.040, .50), (.026, .64), (.018, .78), (.036, .83), (.018, .88), (.030, .91), (.030, .995)]
        frame.append(grp(f"tier{i}", [lathe("bar", [0, 0, 0], [[0, 0]]+[[r, r4(t*H)] for r, t in P]+[[0, r4(H+.002)]], WD_L)], at=[0, r4(a), 0], repeat=lin(7, 1, 1, .130, 0, 0)))
    seams = [box(f"s{i}", R([s*(w+.065), y, 0]), [.2, .007, .7], WD_K, mode="seam", blend=.010, chamfer=True) for i, (s, y) in enumerate(((1, y1), (-1, y1), (1, .112), (-1, .112)))]
    about = ("Mass: a timber frame with a projecting head and sill. Added: two rails that split the opening into three tiers, seven lathe-turned bars in each. The wall cut ends behind the frame.")
    return about, tags("window", ["barred window", "turned bars", "wooden window", "grille window", "spindle window", "lattice window"], "opening", {"Wood": CWOOD},
                       cut={"shape": "rect", "at": [0, .06, 0], "size": [r4(2*w+.13), r4(y1+.085-.06)]}, **TOWN), [L("Wood", frame+seams, .6)]


@design("windows/shutters_louvred")
def shutters_louvred():
    w, y0, y1 = .60, .09, 1.55; fz = .26
    frame = [bx("jamb", w, w+.09, 0, y1+.09, -fz, fz, WD_D, .05, mirror="x"), bx("head", -w-.01, w+.01, y1, y1+.09, -fz, fz, WD_D, .05), bx("sill", -w-.01, w+.01, 0, y0, -fz, fz, WD_D, .05),
             grp("trim", [bx("t_v", w+.01, w+.075, .015, y1+.075, fz-.01, fz+.02, WD, .3, mirror="x"), bx("t_h", -w-.075, w+.075, y1+.015, y1+.075, fz-.01, fz+.02, WD, .3), bx("t_b", -w-.075, w+.075, .015, .075, fz-.01, fz+.02, WD, .3)])]
    z = fz-.045; layers = [L("Wood", frame, .6)]; parts = {}; lt = {"Wood": {"material": "mahogany"}}
    for side, s in (("left", -1), ("right", 1)):
        a, b = (-w-.004, -.003) if s < 0 else (.003, w+.004)
        st = .085; mid = (a+b)/2; iw = b-a-2*st
        leaf = [bx("stile_a", a, a+st, y0-.004, y1+.004, z-.04, z+.04, WD_L, .08), bx("stile_b", b-st, b, y0-.004, y1+.004, z-.04, z+.04, WD_L, .08)]
        leaf += [bx(f"rail{i}", a+st-.01, b-st+.01, p, q, z-.038, z+.038, WD_L, .06) for i, (p, q) in enumerate(((y0-.004, y0+.11), (.755, .865), (y1-.10, y1+.004)))]
        for j, (p, q) in enumerate(((y0+.11, .755), (.865, y1-.10))):
            n = 9 if j == 0 else 9; pitch = (q-p)/n
            leaf.append(grp(f"louvres{j}", [box("slat", [0, 0, 0], R([iw+.03, pitch*.86, .022]), WD, round=.3, rotate=[38, 0, 0])], at=R([mid, (p+q)/2, z]), repeat=lin(1, n, 1, 0, pitch, 0)))
        hx = s*(w+.004)
        metal = [cyl(f"knuckle{i}", R([hx, y, z+.052]), .018, .14, IR, round=.3) for i, y in enumerate((.33, 1.32))]
        metal += [bx(f"strap{i}", min(hx, hx-s*.13), max(hx, hx-s*.13), y-.022, y+.022, z+.033, z+.052, IR, .2) for i, y in enumerate((.33, 1.32))]
        metal += [bx("latch", s*.016 if s > 0 else -.052, .052 if s > 0 else -.016, .74, .88, z+.033, z+.056, IR_L, .3)]
        layers += [L(f"Wood_{side}", leaf, .6), L(f"Metal_{side}", metal, .45, .8)]
        lt[f"Wood_{side}"] = {"material": "mahogany"}; lt[f"Metal_{side}"] = {"material": "iron"}
        parts[side] = {"layers": [f"Wood_{side}", f"Metal_{side}"], "joint": "hinge", "pivot": R([hx, (y0+y1)/2, z+.052]), "axis": [0, 1, 0]}
    about = ("Mass: a deep timber frame and two hinged leaves. Each leaf: stiles and three rails with slanted slats between them, strap hinges and a latch plate. The wall cut ends behind the frame.")
    return about, tags("shutters", ["louvred shutters", "window shutters", "shuttered window", "wooden shutters", "blinds"], "opening", lt, parts=parts,
                       cut={"shape": "rect", "at": [0, .045, 0], "size": [r4(2*w+.09), r4(y1+.045-.045)]}, **TOWN), layers


@design("doors/pediment_wood")
def pediment_wood():
    z = .09
    board = [bx("lintel", -.86, .86, .40, .76, 0, z, WD_D, .02),
             grp("arch", [cyl("o", [0, .66, z/2], .36, z, WD_D, axis="z"), bx("low", -.5, .5, .2, .72, -.2, .3, WD_D, 0, mode="sub")]),
             bx("shoulder", -.46, .46, .72, .84, 0, z, WD_D, .02)]
    pend = [bx("drop", -.11, .11, 0, .44, 0, z+.01, WD, .03), bx("drop_foot", -.125, .125, 0, .055, 0, z+.035, WD_L, .2), bx("slot", -.07, .07, .09, .37, z-.02, z+.1, WD_K, .03, mode="sub"),
            scroll("d1", 0, .28, z-.004, .048, 1.3, 90, 1, .016, WD_L, lead=[(0, .36)]), scroll("d2", 0, .16, z-.004, .046, 1.3, 270, 1, .016, WD_L, lead=[(.0, .22)]),
            bx("block", -.105, .105, .45, .70, z-.02, z+.025, WD, .08), bx("tab", -.055, .055, .50, .65, z, z+.045, WD_L, .25)]
    pend_g = grp("drops", [grp("drop_side", pend, at=[.75, 0, 0])])
    pend_l = grp("drops_l", [grp("drop_side", pend, at=[-.75, 0, 0])])
    rails = [bx("bot", -.66, .66, .39, .455, z-.03, z+.04, WD_L, .3)]
    cor = []
    def mould(n, pts, r, zz, c): return spl(n, [(x, y, zz, r) for x, y in pts], c, curvature=0)
    half = [(.0, 1.02), (.09, 1.01), (.17, .975), (.23, .92), (.27, .855), (.33, .845), (.40, .84), (.455, .815), (.50, .77), (.56, .755), (.90, .755)]
    cor.append(grp("crown", [spl("top", [(x, y, z+.015, .045) for x, y in half], WD_L), spl("under", [(x, y-.075, z, .024) for x, y in half], WD)], mirror="x"))
    cor += [bx("shelf", .52, .925, .735, .80, 0, z+.075, WD_L, .2, mirror="x")]
    y = .60
    carve = [ball("cartouche", [0, .66, z], [.22, .30, .13], WD_L), {"name": "frame", "preset": "torus", "at": [0, .66, z+.01], "major": .13, "minor": .026, "axis": "z", "color": WD, "blend": 0},
             grp("beads", [ball("b", [0, 0, 0], [.06, .06, .05], WD_L)], at=[0, .66, z+.005], repeat=rad(14, .175, "z")),
             grp("vine", [scroll("s1", .265, .60, z+.008, .092, 1.5, 180, -1, .024, WD_L, lead=[(.13, .49)]),
                          scroll("s2", .435, .585, z+.008, .070, 1.4, 180, 1, .021, WD_L, lead=[(.30, .73)]),
                          scroll("s3", .575, .565, z+.008, .056, 1.3, 180, -1, .019, WD_L, lead=[(.47, .50)]),
                          spl("sweep", [(.17, .80, z+.008, .022), (.30, .76, z+.008, .022), (.42, .69, z+.008, .020), (.60, .68, z+.008, .014)], WD_L),
                          ball("leaf", [.20, .755, z], [.13, .06, .05], WD_L, rotate=[0, 0, -40])], mirror="x")]
    about = ("Mass: a lintel board with a raised round head, hung on two short carved drops. Added: a stepped moulded crown following the outline, an oval cartouche in a beaded ring, scrollwork either side. Flat back for the wall.")
    return about, tags("pediment", ["door crown", "door header", "overdoor", "carved crest", "door topper", "lintel carving"], "wall", {"Wood": CWOOD}, **TOWN), \
        [L("Wood", board+rails+[pend_g, pend_l]+cor+carve, .6)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh10/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
