"""SH07 part 2: Celtic building parts, hardware and monuments (run through sh07.py)."""
import math, random
import numpy as np
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, horn
from he12 import poly
from he03 import weave
from no05 import plait
from sh05 import beam, rod, R, r4
from sh07 import M, tags, CS, MOSS, CW, CWL, CWD, CEL, block, voussoirs

STONE_SET = ["home", "town"]
def mossy(n, pts, rng):
    out = []
    for i, (x, y, z, w, h, d) in enumerate(pts):
        c = (MOSS, "#687543", "#727b4c")[rng.randrange(3)]; long = max((w, 0), (h, 1), (d, 2))[1]; kids = []
        for j, t in enumerate((-.42, -.12, .2, .45)):
            at = [x, y, z]; size = [w*.42, h*.55, d*.55] if long == 0 else [w*.55, h*.42, d*.55] if long == 1 else [w*.55, h*.55, d*.42]
            at[long] += (w, h, d)[long]*t
            at[(long+1) % 3] += rng.uniform(-.25, .25)*(w, h, d)[(long+1) % 3]
            f = rng.uniform(.7, 1.2); kids.append(ball(f"m{j}", R(at), R([q*f for q in size]), c, blend=.012))
        out.append(grp(f"{n}{i}", kids))
    return out
def stone(n, at, size, rng, round=.22, tilt=2.0, c=None):
    return box(n, R(at), R(size), c or CS[rng.randrange(5)], round=round, rotate=R([rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt)]))

def roof_thatch_slope():
    rng = random.Random(51); TH = ("#b79a62", "#c4a86e", "#a88c58"); TD = "#7d6540"
    W, H, D = 2.6, 1.45, 1.5; a = math.degrees(math.atan2(H, D)); sl = math.hypot(H, D)
    def tier(n, z0, z1, lift, c, w_off):
        kids = [box("mat", R([0, lift, (z0+z1)/2]), R([W, .17, z1-z0]), c, round=.35)]
        nx = 30; w = W/nx
        for i in range(nx+1):
            x = -W/2+w*(i+w_off % 1); ln = rng.uniform(.18, .40)
            kids.append(box(f"tip{i}", R([x+rng.uniform(-.02, .02), lift-.015+rng.uniform(-.035, .02), z1+ln/2-.1]), R([w*1.35, ln, .11]), TH[rng.randrange(3)], cone=.86, rotate=R([90+rng.uniform(-6, 6), rng.uniform(-9, 9), 0])))
        for k, (col, dx) in enumerate(((TD, .0), (TD, .043))):
            kids.append(box(f"straw{k}", R([dx, lift+.092, z1-.20-.07*k]), [.014, .05, .46-.1*k], col, mode="sub", repeat=lin(17-2*k, 1, 1, .149+.021*k)))
        return grp(n, kids)
    front = [tier("t0", .86, sl-.12, .10, TH[0], .5), tier("t1", .36, 1.45, .19, TH[1], .2), tier("t2", -.02, .90, .28, TH[0], .8),
             box("bed", R([0, .03, sl/2-.06]), R([W, .11, sl-.18]), TD)]
    def cap(n, sign):
        k = [box("mat", [0, .375, .17], [W, .13, .42], TH[1], round=.45)]
        for i in range(27):
            ln = rng.uniform(.14, .27); k.append(box(f"tip{i}", R([-W/2+W*(i+.3*sign)/26, .37+rng.uniform(-.02, .02), .34+ln/2-.07]), R([.13, ln, .085]), TH[rng.randrange(3)], cone=.84, rotate=R([90, rng.uniform(-10, 10), 0])))
        k.append(box("straw", [.02, .45, .2], [.014, .05, .36], TD, mode="sub", repeat=lin(17, 1, 1, .151)))
        return grp(n, k)
    thatch = [grp("front", front, at=[0, H, 0], rotate=[r4(a), 0, 0]),
              grp("back", [box("mat", [0, .2, -.25], [W, .28, .6], TH[2], round=.35), grp("turn", [cap("cap_b", 2)], rotate=[0, 180, 0])], at=[0, H, 0], rotate=[r4(-a), 0, 0]),
              grp("capf", [cap("cap_f", 1)], at=[0, H, 0], rotate=[r4(a), 0, 0]),
              grp("ridge", [cyl("roll", [0, H+.31, 0], .11, W, TH[1], axis="x", round=.3), box("ties", [0, H+.31, 0], [.025, .4, .4], TD, mode="sub", repeat=lin(17, 1, 1, .151)), cyl("keep", [0, H+.31, 0], .095, W, TD, axis="x")])]
    thatch = [grp("all", thatch), box("ends", [0, 1, 0], [W, 5, 6], TD, mode="intersect")]
    def on(z, off): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [H+off*c-z*s, off*s+z*c]
    y, z = on(.56, .40)
    wood = [cyl("sway", [0, r4(y), r4(z)], .033, W, CW, axis="x", round=.2)]
    for i, x in enumerate((-1.15, -.38, .38, 1.15)):
        y0, z0 = on(0, -.07); y1, z1 = on(sl-.02, -.07)
        wood.append(beam(f"rafter{i}", (x, y0, z0), (x, y1, z1), .1, CWD))
        wood.append(beam(f"back{i}", (x, y0, z0), (x, y0-.42, z0-.42), .095, CWD))
        yp, zp = on(.56, .345); wood.append(rod(f"spar{i}", (x*.93, yp-.09, zp-.06), (x*.93, yp+.02, zp+.015), .025, CWL))
    wood.append(box("ridge_beam", [0, r4(H-.1), -.02], [W, .12, .12], CW))
    return ("Mass: one thatched slope 2.6 m along the ridge: three overlapping coats with ragged straw ends, a short lap over the ridge, a hazel sway rod pinned across, rafters below. Ends flat and square so that copies repeat.",
            tags("roof", ["thatched roof", "straw roof", "thatch section", "cottage roof", "roof slope"], "roof", {"Thatch": M("thatch", hollow=True), "Wood": M("oak")}, setting=["home", "farm"]),
            [L("Thatch", thatch, .95), L("Wood", wood, .8)])


def truss_queen():
    C1, C2, C3 = "#855635", "#9a673f", "#6e4529"
    X, H = 1.7, 1.75
    wood = [box("tie_top", [0, .25, 0], [2*X, .15, .2], C2, bevel=.15), box("tie_low", [0, .11, 0], [2*X-.03, .14, .19], C3, bevel=.15),
            box("king", [0, 1.02, 0], [.23, 1.5, .185], C1, bevel=.1),
            box("cap", [0, H, 0], [.3, .25, .215], C2, cone=.35, round=.08)]
    for s in (-1, 1):
        wood += [beam(f"rafter{s}", (s*(X-.2), .37, 0), (s*.07, H-.02, 0), .21, C1 if s < 0 else C2, bevel=.1),
                 beam(f"strut{s}", (s*.06, .45, 0), (s*.71, .98, 0), .15, C2, bevel=.1)]
    wood.append(box("foot_cut", [0, -.2, 0], [4, .4, 1], C3, mode="sub"))
    iron = [cyl(f"bolt{i}", [x, y, z], .042, .05, "#4b4c4e", axis="z", round=.4) for i, (x, y, z) in enumerate((x, y, z) for x, y in ((-1.48, .18), (1.48, .18), (0, .18), (0, .55), (0, 1.5)) for z in (-.108, .108))]
    iron += [grp("ring", [cyl("o", [0, 0, 0], .06, .03, "#4b4c4e", axis="z", round=.3), cyl("i", [0, 0, 0], .03, .2, "#4b4c4e", axis="z", mode="sub")], at=[0, H-.02, z]) for z in (-.112, .112)]
    return ("Mass: a timber roof truss: a doubled tie beam, two principal rafters meeting a centre post under a pegged cap, two struts from the post foot to the rafters, iron bolts.",
            tags("truss", ["roof truss", "rafter frame", "timber truss", "roof beams", "gable frame"], "roof", {"Wood": M("oak"), "Metal": M("wrought_iron")}, setting=["home", "town", "farm"]),
            [L("Wood", wood, .75), L("Metal", iron, .5, 1)])


def arch_ring():
    rng = random.Random(61); ri, t = .70, .31
    st = voussoirs("v", (0, .0), ri, t, 0, 180, 11, .44, rng, gap=.9, rr=.035)
    st.append(box("moss_a", [-.86, .02, .215], [.2, .05, .04], MOSS, round=.8))
    st.append(box("moss_b", [.9, .025, .215], [.16, .06, .04], MOSS, round=.8))
    return ("Mass: a free half ring of eleven wedge stones with open joints, a little uneven, standing on its two springers so that it sets on piers or a wall.",
            tags("arch", ["stone arch", "round arch", "arch ring", "voussoirs", "doorway arch"], "surface", {"Stone": M("stone")}, setting=["castle", "temple", "town"]),
            [L("Stone", st, .95)])


def steps_rough():
    rng = random.Random(62); W, d, h, n = 1.7, .29, .19, 6; zf = d*n/2
    st = []; moss = []
    for k in range(n):
        y = h*(k+.5); z1 = zf-d*k; z0 = z1-d
        ws = [rng.uniform(.8, 1.2) for _ in range(3)]; f = W/sum(ws); x = -W/2
        for i, w in enumerate(ws):
            w *= f; st.append(stone(f"tread{k}_{i}", [x+w/2, y+rng.uniform(-.008, .008), (z0+z1)/2+rng.uniform(-.012, .018)], [w-.024, h-.016, d+.015], rng, round=.42, tilt=3)); x += w
            if i < 2 and rng.random() < .75: moss.append((x, h*(k+1)-.025, z1-d*rng.uniform(.2, .8), .06, .04, rng.uniform(.14, .24)))
        back = -zf
        if z0-back > .1:
            m = max(1, round((z0-back)/.36)); ln = (z0-back)/m
            for s in (-1, 1):
                for j in range(m):
                    st.append(stone(f"side{k}_{s}_{j}", [s*(W/2-.11)+rng.uniform(-.012, .012), y, back+ln*(j+.5)+(.04 if k % 2 and j < m-1 else 0)], [.22, h-.016, ln-.022], rng, round=.42, tilt=3))
            m2 = 4
            for j in range(m2):
                st.append(stone(f"rear{k}_{j}", [-W/2+.22+(W-.44)*(j+.5)/m2, y, back+.11], [(W-.44)/m2-.016, h-.012, .22], rng))
            st.append(box(f"core{k}", R([0, y, (z0+back)/2]), R([W-.24, h+.004, z0-back-.04]), "#66665c"))
        for i in range(3): moss.append((rng.uniform(-W/2+.1, W/2-.1), h*k+.012 if k else .02, z1-.0, rng.uniform(.18, .4), .06, .07))
    st += mossy("moss", moss, rng)
    return ("Mass: six steps of roughly squared stones, three to a tread, the flanks and back built up in courses on a solid core, moss in the joints.",
            tags("steps", ["stone steps", "stairs", "stone stairs", "rough staircase", "garden steps"], "ground", {"Stone": M("stone", condition=["mossy"])}, setting=["castle", "temple", "town"]),
            [L("Stone", st, .95)])


def paving_cobble():
    rng = random.Random(63); X = .8; n = 6; p = 2*X/n
    st = []
    for i in range(n):
        for j in range(n):
            h = rng.uniform(.12, .15)
            st.append(box(f"c{i}_{j}", R([-X+p*(i+.5)+rng.uniform(-.008, .008), h/2, -X+p*(j+.5)+rng.uniform(-.008, .008)]), R([p-rng.uniform(.035, .055), h, p-rng.uniform(.035, .055)]), CS[rng.randrange(5)], round=.4, rotate=R([0, rng.uniform(-3.5, 3.5), 0])))
    moss = [box("bed", [0, .035, 0], [2*X, .07, 2*X], "#6c7a3a")]
    for i in range(26):
        x = -X+p*rng.randrange(1, n); z = rng.uniform(-X+.1, X-.1)
        at = [x, .072, z] if i % 2 else [z, .072, x]
        moss.append(ball(f"tuft{i}", R(at), R([.075, .06, rng.uniform(.1, .24)] if i % 2 else [rng.uniform(.1, .24), .06, .075]), ("#6f7c3c", "#7c8a44", "#66703a")[i % 3]))
    return ("Mass: a square of thirty-six cushion-topped setts, each a little different, on a mossy bed with tufts in the joints. Half joints at the edges, so that squares repeat at 1.6 m.",
            tags("paving", ["cobblestones", "cobbled floor", "stone floor", "mossy cobbles", "road"], "ground", {"Stone": M("stone"), "Moss": M("moss")}, setting=["town", "home", "castle"]),
            [L("Stone", st, .95), L("Moss", moss, .95)])


def gutter_stone():
    rng = random.Random(64); X = .5
    st = []
    for i, (x0, x1, c) in enumerate(((-X, -.02, CS[0]), (-.02, X, CS[2]))):
        st.append(box(f"stone{i}", R([(x0+x1)/2, .12, 0]), R([x1-x0-(.008), .24, .42]), c, round=.08))
    st.append(box("core", [0, .09, 0], [2*X, .14, .36], CS[1]))
    st.append(cyl("channel", [0, .25, 0], .125, 2*X+.2, "#74736a", axis="x", mode="sub"))
    for i, (x, y, z, sz) in enumerate(((-.22, .25, .225, .075), (.28, .245, -.22, .06), (-.31, .26, -.215, .05))):
        st.append(box(f"chip{i}", [x, y, z], [sz*1.5, sz, sz], "#77756d", mode="sub", rotate=[45, 25*i, 30]))
    for i, (x, z) in enumerate(((.2, .215),)):
        st.append(box(f"crack{i}", [x, .08, z], [.008, .17, .03], "#55544d", mode="sub", rotate=[0, 0, 18-40*i]))
    st += mossy("moss", [(-.02, .015, .208, .14, .06, .03), (.34, .02, .205, .2, .07, .035), (-.3, .13, .0, .22, .025, .09), (.18, .128, .02, .16, .022, .07), (-.02, .2, -.19, .1, .1, .05), (-.4, .02, -.205, .16, .06, .03)], rng)
    return ("Mass: two lengths of dressed stone with a round channel cut along the top, chipped edges, moss in the joint and the channel. Ends flat and square at +-.5 m, so that the run repeats.",
            tags("gutter", ["stone gutter", "drain channel", "stone drain", "water channel", "trough stone"], "ground", {"Stone": M("stone", condition=["mossy"])}, setting=["town", "castle", "home"]),
            [L("Stone", st, .95)])


IR, IRD, IRL = "#68635e", "#4d4a47", "#8b8680"
def stud(n, x, y, z, d=.022): return ball(n, R([x, y, z]), R([d, d, d*.7]), IRL)
def latch_ring():
    y = .185
    plate = [box("plate", [0, y, 0], [.40, .13, .016], IR, round=.08),
             *[stud(f"s{i}", x, yy, .009) for i, (x, yy) in enumerate(((-.175, y+.04), (-.175, y-.04), (.178, y+.04), (.178, y-.04)))],
             box("hasp", [.09, y+.005, .012], [.058, .19, .018], IR, round=.1), box("tip_t", [.09, y+.105, .012], [.042, .042, .018], IR, rotate=[0, 0, 45]), box("tip_b", [.09, y-.095, .012], [.042, .042, .018], IR, rotate=[0, 0, 45]),
             stud("hs1", .09, y+.085, .022), stud("hs2", .09, y-.075, .022),
             box("keeper", [.098, y+.012, .032], [.052, .036, .036], IRD, round=.2), box("tongue", [.115, y-.012, .036], [.03, .085, .03], IRD, round=.2), cyl("pin", [.09, y+.035, .034], .011, .07, IRL, axis="x", round=.3),
             box("loop", [-.08, y+.012, .022], [.046, .056, .04], IRD, round=.35)]
    ring = [{"name": "ring", "preset": "torus", "at": [-.08, r4(y-.078), .034], "major": .083, "minor": .0135, "axis": "z", "color": IR, "blend": 0}]
    return ("Mass: a wrought iron latch: a long riveted back plate, a drop ring hanging from a loop on the left, a pointed hasp plate with keeper and tongue on the right.",
            tags("latch", ["ring latch", "door knocker", "ring pull", "door handle", "iron latch"], "wall", {"Metal": M("wrought_iron"), "Metal_ring": M("wrought_iron")}, setting=["home", "castle"],
                 parts={"ring": {"layers": ["Metal_ring"], "joint": "hinge", "pivot": [-.08, r4(y+.008), .034], "axis": [1, 0, 0]}}),
            [L("Metal", plate, .55, 1), L("Metal_ring", ring, .5, 1)])


def torch_holder():
    a, b = np.array([.085, .045, .105]), np.array([.105, .43, .185]); u = (b-a)/np.linalg.norm(b-a); tilt = math.degrees(math.atan2(.08, .385))
    at = lambda t: a+(b-a)*t
    iron = [box("plate", [0, .25, 0], [.11, .31, .022], IR, round=.1), box("end_t", [0, .40, 0], [.078, .078, .022], IR, rotate=[0, 0, 45]), box("end_b", [0, .10, 0], [.078, .078, .022], IR, rotate=[0, 0, 45]),
            *[stud(f"s{i}", x, y, .012) for i, (x, y) in enumerate(((0, .41), (0, .09), (-.022, .36), (.022, .14)))],
            rod("arm", (0, .30, .0), tuple(at(.62)), .017, IRD), rod("brace", (0, .15, .0), tuple(at(.60)), .014, IRD),
            rod("shaft", tuple(a), tuple(b), .026, "#5a453a"), ball("butt", R(a), [.066, .05, .066], IR),
            rod("foot_tip", tuple(a), tuple(a-u*.04), .014, IRD),
            rod("collar", tuple(at(.56)), tuple(at(.68)), .040, IR, round=.2), rod("neck", tuple(at(.95)), tuple(at(1.04)), .036, IR, round=.2)]
    cup = [lathe("dish", [0, 0, 0], [[.03, 0], [.072, .022], [.074, .036]], IR),
           cyl("floor", [0, .03, 0], .06, .02, IRD),
           grp("band_lo", [cyl("o", [0, .075, 0], .078, .024, IR, round=.2), cyl("i", [0, .075, 0], .06, .1, IR, mode="sub")]),
           grp("band_hi", [cyl("o", [0, .145, 0], .089, .024, IR, round=.2), cyl("i", [0, .145, 0], .071, .1, IR, mode="sub")])]
    for k in range(6):
        an = k*math.pi/3+.3; c, s = math.cos(an), math.sin(an)
        cup.append(rod(f"stave{k}", (.062*c, .025, .062*s), (.084*c, .165, .084*s), .0095, IRD))
        cup.append(rod(f"prong{k}", (.083*c, .15, .083*s), (.112*c, .232, .112*s), .0085, IR, round=.4))
    head = R(b+u*.015)
    iron.append(grp("cage", cup, at=head, rotate=[r4(tilt), 0, 0]))
    fire = R(b+u*.075)
    return ("Mass: a pointed riveted wall plate with two arms holding a tilted iron torch: shaft with pointed butt, collars and an empty basket of staves, two hoops and flared prongs. Flame socket in the basket.",
            tags("torch_holder", ["torch bracket", "wall sconce", "torch", "cresset", "wall torch"], "wall", {"Metal": M("wrought_iron")}, setting=["castle", "home", "dungeon"],
                 sockets={"flame": {"for": "fire", "at": fire, "size": .11}}),
            [L("Metal", iron, .55, 1)])


def slab_cross():
    rng = random.Random(66); ST_, HI, DK = "#8f8d84", "#a3a196", "#6f6e66"; zf = .11; cy = .93
    slab = [box("slab", [0, .79, 0], [1.02, 1.58, .22], ST_, round=.14)]
    for i, (x, y, sx, rz) in enumerate(((-.53, 1.59, .14, 45), (.54, 1.55, .11, 35), (.52, .02, .13, 50), (-.53, .55, .07, 45), (.525, .95, .055, 45), (-.1, 1.615, .075, 45))):
        slab.append(box(f"chip{i}", [x, y, .02*(i % 3-1)], [sx, sx, .5], DK, mode="sub", rotate=[0, 0, rz]))
    for i, (x, y, l, an) in enumerate(((-.37, 1.4, .24, -40), (-.29, 1.30, .14, 20), (.36, .24, .3, 55), (-.36, .34, .22, -65), (.38, 1.42, .18, 40), (-.4, .2, .16, 10))):
        slab.append(box(f"crack{i}", [x, y, zf], [.011, l, .035], DK, mode="sub", rotate=[0, 0, an]))
    ring = grp("ring", [cyl("o", [0, cy, zf], .37, .05, HI, axis="z", round=.2), cyl("i", [0, cy, zf], .25, .2, HI, axis="z", mode="sub")])
    def arm(n, pts): return poly(n, pts, .09, HI, soft=.008)
    w0, w1 = .085, .14
    cross = [grp("top", [arm("a", [(-w0, 0), (w0, 0), (w1, .50), (-w1, .50)])], at=[0, cy, zf]),
             grp("bottom", [arm("a", [(-w1, -.70), (w1, -.70), (w0, 0), (-w0, 0)])], at=[0, cy, zf]),
             grp("left", [arm("a", [(-.45, -w1), (0, -w0), (0, w0), (-.45, w1)])], at=[0, cy, zf]),
             grp("right", [arm("a", [(0, -w0), (.45, -w1), (.45, w1), (0, w0)])], at=[0, cy, zf])]
    braids = []
    def braid(n, cx, y_, m, k, w, h, vert=True):
        paths = plait(m, k, w, h, .017, -h/2)
        put = (lambda u, v, hh: (r4(cx+u), r4(y_+v), r4(zf+.045+hh*.6))) if vert else (lambda u, v, hh: (r4(cx+v), r4(y_+u), r4(zf+.045+hh*.6)))
        return weave(n, paths, put, "#b4b2a6", amp=.5, lift=.2)
    for n, cx, y_, k, w, h, v in (("bt", 0, cy+.30, 3, .16, .33, True), ("bb", 0, cy-.41, 5, .17, .50, True), ("bl", -.28, cy, 3, .15, .29, False), ("br", .28, cy, 3, .15, .29, False)):
        g = braid(n, cx, y_, 1 if w < 0 else 2, k, w, h, v); braids += g if isinstance(g, list) else [g]
    boss = [ball("boss", [0, cy, zf+.04], [.11, .11, .08], HI)]
    moss = mossy("moss", [(-.43, .03, .09, .24, .09, .06), (.4, .22, .105, .16, .1, .02), (-.46, .75, .105, .07, .2, .02), (.2, .02, .1, .2, .06, .05), (.3, 1.575, .03, .26, .035, .14), (.44, .5, -.105, .1, .2, .02)], rng)
    return ("Mass: an upright slab with chipped corners and cracks, carved in relief with a ringed cross: flared arms, a wheel ring, plaited interlace along each arm and a round boss. Moss at the foot.",
            tags("cross_slab", ["celtic cross", "grave slab", "carved stone", "headstone", "cross stone"], "ground", {"Stone": M("stone", finish=["carved"], condition=["mossy"])}, setting=["temple", "town"]),
            [L("Stone", [grp("all", slab+[ring]+cross+boss+braids+moss)], .95)])


def spout_stone():
    rng = random.Random(67); ST_, HI, DK = "#8f8d84", "#99978d", "#6f6e66"
    block_ = [box("block", [0, .25, -.02], [.52, .50, .22], ST_, round=.1)]
    for i, (x, y, sx) in enumerate(((-.27, .51, .09), (.27, .01, .07), (.265, .5, .05))):
        block_.append(box(f"chip{i}", [x, y, 0], [sx, sx, .5], DK, mode="sub", rotate=[0, 0, 45]))
    block_.append(box("crack", [-.14, .42, .09], [.008, .18, .03], DK, mode="sub", rotate=[0, 0, 35]))
    z0, z1 = .02, .68
    spout = grp("spout", [cyl("belly", [0, .21, (z0+z1)/2], .15, z1-z0, HI, axis="z", round=.08),
                          box("sides", [0, .275, (z0+z1)/2], [.30, .14, z1-z0], HI, round=.08),
                          cyl("bore", [0, .235, .42], .082, .66, DK, axis="z", mode="sub"),
                          box("open", [0, .33, .42], [.164, .19, .66], DK, mode="sub")])
    under = box("haunch", [0, .11, .12], [.2, .14, .2], ST_, round=.15)
    moss = mossy("moss", [(.17, .06, .09, .13, .07, .03), (0, .156, .32, .07, .025, .22), (.145, .17, .2, .025, .08, .18)], rng)
    return ("Mass: a squared wall stone carrying a long open trough with a rounded belly, its channel cut along the top and through the lip. Chipped corners, moss. Water socket at the lip.",
            tags("spout", ["water spout", "gargoyle spout", "stone spout", "drain spout", "fountain spout"], "wall", {"Stone": M("stone", condition=["mossy"])}, setting=["castle", "temple", "town"],
                 sockets={"water": {"for": "water", "at": [0, .2, z1], "dir": [0, -.3, 1], "size": .12}}),
            [L("Stone", [*block_, under, spout, *moss], .95)])


def register(T):
    for path, fn in (("architecture/roofs/roof_thatch_slope", roof_thatch_slope), ("architecture/roofs/truss_queen", truss_queen), ("architecture/arches/arch_ring", arch_ring),
                     ("architecture/stairs/steps_rough", steps_rough), ("architecture/floors/paving_cobble", paving_cobble), ("architecture/floors/gutter_stone", gutter_stone),
                     ("props/hardware/latch_ring", latch_ring), ("props/lighting/torch_holder", torch_holder), ("props/monuments/slab_cross", slab_cross), ("architecture/roofs/spout_stone", spout_stone)):
        T[path.split("/")[-1]] = ("celtic/"+path, fn)
