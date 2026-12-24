"""HE25, whole vehicles: longship, turtle ship, war canoe, palanquin, war chariot.
Usage: python tools/designs/he25.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Hulls: one solid used at several offsets (strakes, rail, hollow, ribs), cut by sheer and strake lines that are big circles (`Line`). Bows point to +x."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L, _arc
from he01 import spl, frame, R
from he02 import spiral
from he12 import tags, rod, clean
import he03, he05, he07

sq = lambda v: math.sqrt(max(0, v))
class Line:
    """A curve like the sheer: a circle in the x-y plane, height y0 amidships, y1 at x = xe. d is measured downwards."""
    def __init__(s, y0, y1, xe): s.r = (xe*xe+(y1-y0)**2)/(2*(y1-y0)); s.yc = y0+s.r
    def y(s, x, d=0): return s.yc-math.sqrt((s.r+d)**2-x*x)
    def above(s, d, c, mode="intersect", n="line"): return cyl(n, [0, s.yc, 0], s.r+d, 12, c, axis="z", mode=mode)      # sub: cuts off what is above; intersect: keeps it
def seg(p, q, f): return [a+(b-a)*f for a, b in zip(p, q)]
def ringz(n, ro, ri, t, c, at=(0, 0, 0), **k): return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=.15), cyl("i", [0, 0, 0], ri, t+1, c, axis="z", mode="sub")], at=at, **k)


# ---------------------------------------------------------------- longship
def ship_longship():
    W1, W2, WD, WI, RIB, PINE, OAR = "#744a2b", "#95683f", "#4f321d", "#a47a4c", "#6a4428", "#a07a4a", "#b08c5c"
    RED, CRM, BLUE, OCH, ROPE, GOLD, IRON = "#a5372a", "#e2d6b8", "#2f4a5e", "#cf9c3a", "#b89a66", "#c39a3c", "#5f646a"
    UP = .185; A, B, C, D, CY = 6.0, 1.99, 2.0, .60, 1.90; k = sq(1-(D/C)**2); AK, BK = A*k, B*k
    half = lambda x, y, g=0: -D+(C+g)*sq(1-(x/(A+g))**2-((y-CY)/(B+g))**2)
    hull = lambda n, g, c, **q: grp(n, [ball("side", [0, CY, -D], [2*(A+g), 2*(B+g), 2*(C+g)], c)], mirror="z", **q)
    ls = [Line(a, b, 5.5) for a, b in ((1.12, 2.15), (.90, 1.95), (.70, 1.76), (.51, 1.58), (.33, 1.41))]; sh = ls[0]
    G = [.24-.055*i for i in range(5)]
    st = [grp(f"strake{i}", [hull("side", G[i], [W1, W2][i % 2])]+([ls[i+1].above(0, WD)] if i < 4 else [])) for i in range(5)]
    body = [*st, grp("hollow", [hull("inside", -.03, WI), box("floor", [0, 2.40, 0], [14, 4, 6], WI)], mode="sub"), sh.above(0, W1, "sub", "sheer")]
    body[5]["children"][1]["mode"] = "intersect"
    body.append(box("floor_boards", [0, .40, 0], [5.4, .10, .010], WD, mode="seam", blend=.022, repeat=lin(1, 1, 5, 0, 0, .21)))
    rail = grp("rail", [hull("o", .32, W2), hull("i", .0, W2, mode="sub"), sh.above(.09, W2, "intersect"), sh.above(-.07, W2, "sub")])
    rail["children"][2:] = [grp("band", [sh.above(.09, W2, "add"), sh.above(-.07, W2, "sub")], mode="intersect")]
    ribs = grp("ribs", [hull("o", .02, RIB), hull("i", -.13, RIB, mode="sub"), box("rib", [0, 1, 0], [.12, 3, 4], RIB, mode="intersect", repeat=lin(13, 1, 1, .74)), sh.above(.05, RIB, "sub"), box("keep", [0, 2.35, 0], [14, 4, 6], RIB, mode="intersect")])
    thw = grp("thwarts", [box("bench", [0, .70, 0], [.27, .09, 4], WI, repeat=lin(8, 1, 1, .8)), hull("fit", .02, WI, mode="intersect")])
    ell = lambda a, d=0: ((AK+d)*math.sin(math.radians(a)), CY-(BK+d)*math.cos(math.radians(a)))
    keel = he03.flat("keel", [(0, ell(a, .02)[1], ell(a, .02)[0], .165) for a in np.linspace(-90, 90, 25)], .10, W1, rotate=[0, 90, 0])
    # dragon: neck and head of the prow piece, standing on the stem
    P = {x["name"]: x for x in he03.prow_dragon()[2][0]["shapes"][0]["children"][0]["children"]}
    dragon = grp("Dragon", [grp("t", [P["Neck"], P["panel"], *[x for n, x in P.items() if n.startswith("strand")], P["Crest"], P["Head"], P["Tongue"]], rotate=[0, 90, 0])], at=[AK-.79, .82, 0])
    # stern: the plank curls over into a spiral, leaves on its back
    T = [(1.75, AK-.02, .15), (2.2, AK+.05, .19), (2.75, AK+.05, .22), (3.3, AK-.13, .22)]; cy, cz = 3.42, AK-.80
    T += [(cy+r*math.sin(a), cz+r*math.cos(a), t) for a, r, t in ((.55, .70, .21), (1.15, .67, .20), (1.8, .62, .185), (2.5, .56, .165), (3.25, .50, .15), (4.0, .44, .135), (4.75, .37, .12), (5.5, .29, .11), (6.4, .20, .10))]
    tp = he03.Path(T); hf = .115
    tail = [he03.flat("curl", [(0, *p) for p in T], hf, W2)]+[spl("curl_line", [(hf+.012, y, z, .034) for y, z, r in T[1:-1]], WD, mode="sub", mirror="x")]
    fins = grp("leaves", [he03.hook(f"leaf{i}", tp, d, 1, .30, .10, W1, .8, 0) for i, d in enumerate(np.linspace(.65, tp.len*.50, 5))]+[box("thin", [0, 0, 0], [.13, 12, 16], W1, mode="intersect", blend=.015)])
    tail = grp("Tail", tail+[fins, cyl("eye", [0, cy, cz], .13, .30, W2, axis="x", round=.4)], rotate=[0, -90, 0])
    # shields hang outside the rail, overlapping; oars come out below them
    shw, shm = [], []
    for i in range(9):
        x = (i-4)*.80; y = sh.y(x)-.02; e = .05; z = half(x, y, .28)+.075; nn = np.array([-(half(x+e, y)-half(x-e, y))/(2*e)+.07, .10, 1]); nn /= np.linalg.norm(nn); a = frame(nn, [0, 1, 0])
        c1, c2 = ((RED, CRM), (BLUE, OCH))[i % 2]
        quarter = [box("q", [.25, .25, 0], [.5, .5, 1], c2), box("q2", [-.25, -.25, 0], [.5, .5, 1], c2)] if i % 2 == 0 else [cyl("inner", [0, 0, 0], .27, 1, c2, axis="z"), cyl("middle", [0, 0, 0], .19, 1, c2, axis="z", mode="sub")]
        shw.append(grp(f"shield{i}", [cyl("rim", [0, 0, 0], .45, .08, WD, axis="z", round=.3), cyl("face", [0, 0, .02], .395, .075, c1, axis="z"), grp("paint", quarter+[cyl("clip", [0, 0, .03], .385, .075, c2, axis="z", mode="intersect")])], at=R([x, y, z]), rotate=a))
        shm.append(grp(f"boss{i}", [ball("boss", [0, 0, .06], [.26, .26, .20], IRON), cyl("flange", [0, 0, .06], .165, .05, IRON, axis="z", round=.3)], at=R([x, y, z]), rotate=a))
    oars = []; ports = []
    for i in range(4):
        x = .4+.8*i; yp = sh.y(x)-.47; zp = half(x, yp, .12); p0, p1 = np.array([x, yp, zp]), np.array([x, .16, 3.55]); d = (p1-p0)/np.linalg.norm(p1-p0); q = p0-d*(zp-.32); an = math.degrees(math.atan2(-d[1], d[2])); b = p1-d*.45
        oars += [rod(f"shaft{i}", q, p1-d*.3, .055, OAR, mirror="x"), box(f"blade{i}", R(b), [.27, .075, 1.0], OAR, rotate=[an, 0, 0], round=.7, mirror="x")]
        ports.append(cyl(f"port{i}", R([x, yp, zp]), .12, .26, WD, axis="z", mirror="x", round=.2))
    oars = grp("Oars", oars, mirror="z")
    # mast, yard, the furled sail: one swelling bay per stripe, tied up
    YY = 5.45; XM = .0; XY = .20
    mast = [lathe("mast", [XM, 3.55, 0], [[.15, -3.15], [.155, -2], [.135, 0], [.10, 2.4], [.085, 2.95]], PINE), ball("truck", [XM, 6.52, 0], [.27, .20, .27], PINE), box("mast_partner", [0, .55, 0], [1.5, .34, .46], RIB, round=.35),
            spl("yard", [(XY, YY, z, r) for z, r in ((-3.1, .075), (-1.5, .10), (0, .11), (1.5, .10), (3.1, .075))], PINE)]
    bay = lambda n, z, w, h, c, **q: ball(n, [XY, YY-.08-h*.34, z], [h*.80, h, w], c, blend=.03, **q)
    sail = grp("Sail", [bay("bay0", 0, 1.02, 1.16, RED), bay("bay1", .82, 1.02, 1.12, CRM, mirror="z"), bay("bay2", 1.62, 1.0, 1.0, RED, mirror="z"), bay("bay3", 2.36, .92, .80, CRM, mirror="z"),
                        box("folds", [XY, YY-.30, 0], [3, .012, 9], "#86483a", mode="seam", blend=.026, repeat=lin(1, 4, 1, 0, .20, 0))])
    ties = [ball("tie", [XY, YY-.13, z], [.62*f, .78*f, .15], ROPE, mirror="z") for z, f in ((.41, 1.0), (1.22, .95), (2.00, .84), (2.76, .60))]
    rp = lambda n, a, b, **q: rod(n, a, b, .055, ROPE, **q)
    rope = ties+[rp("forestay", (XM, 6.38, 0), (AK-.25, 2.0, 0)), rp("backstay", (XM, 6.38, 0), (-AK+.10, 2.0, 0)), rp("shroud1", (XM, 6.30, 0), (-.80, sh.y(.8)-.0, half(.8, 1.15)+.06), mirror="z"), rp("shroud2", (XM, 6.30, 0), (-1.65, sh.y(1.65), half(1.65, 1.25)+.06), mirror="z"),
                 rp("brace", (XY, YY, 3.0), (-3.9, sh.y(3.9), half(3.9, 1.6)+.08), mirror="z"), cyl("mast_lash", [XM, YY, 0], .165, .30, ROPE, round=.3)]
    vane = grp("vane", [cyl("quarter", [0, 0, 0], .62, .07, GOLD, axis="z"), box("corner", [-.31, -.31, 0], [.62, .62, 1], GOLD, mode="intersect"), cyl("hole", [-.20, -.20, 0], .10, 1, GOLD, axis="z", mode="sub")], at=[XM, 7.22, 0])
    vane = [vane, cyl("spindle", [XM, 6.88, 0], .045, .80, GOLD)]
    sx = -4.35; sz = half(sx, 1.55, .28)
    steer = [box("boss_block", [sx, 1.42, sz-.04], [.26, .34, .26], RIB, round=.4)]
    rud = [rod("stock", (sx+.12, 2.25, sz+.13), (sx-.16, .65, sz+.13), .075, OAR), grp("blade", [box("plate", [0, 0, 0], [.46, 1.25, .10], OAR, round=.6)], at=[sx-.24, .50, sz+.13], rotate=[0, 0, -10]), rod("tiller", (sx+.09, 2.12, sz+.16), (sx+.14, 2.16, sz-.62), .05, OAR)]
    up = lambda n, s: grp(n, s, at=[0, UP, 0])
    about = ("Mass: hull = two leaning ellipsoids meeting in a keel, so that keel, stems and sheer are true curves. Strakes: the same hull a little thicker for each higher strake, cut along big circles that close up towards the stems, so they lap. Cut: the hollow with a flat boarded floor, the sheer. "
             "Ribs and rowing benches: repeated slabs clipped by the hull. Added: rail, keel plank running up into a carved dragon neck and head and a curled tail, nine shields a side hung over the rail, eight oars a side, a steering oar, mast with a yard and the striped sail furled bay by bay, stays, shrouds, a gilt vane. Mirror z except the steering oar.")
    tg = tags("ship", ["longship", "viking ship", "dragon ship", "drakkar", "longboat", "sailing ship"], "water", {"Wood": {"material": "oak"}, "Wood_shields": {"material": "lumber", "finish": ["painted"]}, "Metal_shields": {"material": "iron", "hollow": True}, "Wood_oars": {"material": "pine"}, "Wood_rudder": {"material": "oak"},
              "Cloth": {"material": "wool"}, "Rope": {"material": "rope"}, "Gold": {"material": "bronze", "finish": ["gilded"]}}, style=["dragon"], setting=["harbour", "ship"],
              parts={"oars": {"layers": ["Wood_oars"], "joint": "loose"}, "shields": {"layers": ["Wood_shields", "Metal_shields"], "joint": "loose"}, "rudder": {"layers": ["Wood_rudder"], "joint": "hinge", "pivot": R([sx, 1.42+UP, sz+.13]), "axis": R([.172, .985, 0])}})
    return about, tg, [L("Wood", [up("Ship", [grp("Hull", [grp("planking", body), rail, ribs, thw, box("fit", [0, 1.2, 0], [11.9, 3.2, 3.6], W1, mode="intersect")]), keel, *mast, grp("Ports", ports, mirror="z"), *steer, dragon, tail])], .7), L("Wood_shields", [up("Shields", [grp("s", shw, mirror="z")])], .6), L("Metal_shields", [up("Bosses", [grp("s", shm, mirror="z")])], .4, .9),
                       L("Wood_oars", [up("O", [oars])], .7), L("Wood_rudder", [up("Rudder", rud)], .7), L("Cloth", [up("Sail", [sail])], .9), L("Rope", [up("Rigging", rope)], .9), L("Gold", [up("Vane", vane)], .3, 1)]


# ---------------------------------------------------------------- turtle ship
def dragon_korean():
    """Head and neck looking along +z, neck foot at the origin."""
    G, G2, GD, RD, CR, GO, BK = "#3f7a5c", "#5c9a72", "#24483a", "#a83528", "#e8dcc0", "#cf9f3c", "#22201e"
    MX = {"mirror": "x"}
    neck = [spl("neck", [(0, -.10, -.35, .44), (0, .10, .10, .42), (0, .42, .48, .38), (0, .80, .72, .37)], G), spl("throat", [(0, -.32, .02, .30), (0, .02, .46, .30), (0, .42, .84, .27)], "#c9b27a", .03)]
    neck += [grp("scutes", [cyl("ring", [0, .62, -.62], r, 3, "#8c7440", axis="x") for r in ()]+[box("cut", [0, 0, 0], [2, .02, 2], "#7c6638")], at=[0, .0, .45], rotate=[-38, 0, 0], mode="seam", blend=.02)]
    head = [ball("skull", [0, 1.06, .82], [.86, .74, .92], G), ball("cheek", [.26, .90, .88], [.46, .56, .62], G, blend=.08, **MX), ball("snout", [0, 1.06, 1.38], [.64, .42, .90], G, blend=.12), ball("muzzle", [.15, 1.02, 1.68], [.40, .36, .42], G2, blend=.07, **MX),
            ball("nose", [0, 1.19, 1.72], [.34, .26, .30], G2, blend=.05), ball("wing", [.15, 1.20, 1.74], [.20, .20, .22], G2, blend=.03, **MX), ball("nostril", [.16, 1.20, 1.86], [.12, .11, .16], BK, mode="sub", blend=.01, **MX),
            grp("jaw", [ball("bone", [0, 0, .46], [.58, .24, 1.10], G), ball("chin", [0, -.02, .90], [.42, .26, .34], G2, blend=.06)], at=[0, .70, .84], rotate=[16, 0, 0], blend=.05)]
    mouth = grp("mouth", [box("gape", [0, 0, .62], [2, .24, 1.24], RD, rotate=[7, 0, 0]), cyl("corner", [0, .02, .10], .13, 2, RD, axis="x")], at=[0, .845, .92], mode="sub", blend=.02)
    face = [ball("eye", [.27, 1.30, 1.10], .29, CR, **MX), ball("iris", [.325, 1.325, 1.20], .15, GO, **MX), ball("pupil", [.345, 1.335, 1.255], .085, BK, **MX),
            spl("brow", [(.10, 1.36, 1.32, .06), (.25, 1.48, 1.20, .085), (.42, 1.47, .98, .09), (.52, 1.40, .74, .05), (.58, 1.44, .56, .02)], GO, **MX), spl("lip", [(0, .99, 1.90, .055), (.20, .955, 1.82, .06), (.30, .96, 1.55, .055), (.33, .97, 1.24, .055), (.40, .92, .98, .06), (.42, .78, .92, .05)], G2, .02, **MX),
            spl("lip_low", [(0, .515, 1.80, .045), (.19, .53, 1.72, .05), (.27, .61, 1.42, .05), (.35, .69, 1.10, .055), (.42, .78, .92, .05)], G2, .02, **MX),
            spl("horn", [(.20, 1.34, .70, .10), (.28, 1.62, .44, .085), (.32, 1.86, .10, .065), (.30, 2.08, -.12, .025)], GO, **MX), spl("tine", [(.30, 1.70, .36, .07), (.42, 1.94, .36, .05), (.46, 2.10, .30, .02)], GO, .02, **MX),
            spl("ear", [(.38, 1.16, .64, .08), (.58, 1.28, .50, .10), (.76, 1.34, .30, .02)], G2, .03, **MX), spl("whisker", [(.24, 1.08, 1.78, .05), (.48, 1.02, 1.86, .045), (.66, 1.14, 1.72, .04), (.80, 1.30, 1.74, .025)], RD, **MX),
            spl("tongue", [(0, .70, 1.0, .12), (0, .69, 1.36, .10), (0, .74, 1.66, .07), (0, .86, 1.84, .03)], "#c9563f")]
    mane = [spl(f"mane{i}", [(x, y, z, .12), (x*1.35+.05, y+dy*.5, z-.26, .10), (x*1.5+.10, y+dy, z-.58, .02)], RD, .02, **MX) for i, (x, y, z, dy) in enumerate(((.30, .72, .72, -.16), (.36, .94, .60, .02), (.28, 1.20, .52, .16)))]+[spl("beard", [(.10, .50, 1.62, .07), (.13, .32, 1.58, .055), (.12, .20, 1.44, .02)], RD, **MX)]
    crest = [spl(f"fin{i}", [(0, y, z, .11), (0, y+.20, z-.13, .07), (0, y+.30, z-.32, .02)], RD) for i, (y, z) in enumerate(((1.36, .62), (1.06, .40), (.72, .24), (.42, .02)))]
    teeth = [spl(f"tooth{i}", [(.27-.02*i, .97, z, .05), (.27-.02*i, .855, z+.01, .02)], CR, **MX) for i, z in enumerate((1.14, 1.28, 1.42, 1.56))]+[spl("fang", [(.17, .97, 1.78, .06), (.18, .84, 1.81, .045), (.17, .73, 1.79, .015)], CR, **MX), spl("fang_low", [(.15, .56, 1.68, .055), (.16, .69, 1.71, .035), (.15, .77, 1.70, .015)], CR, **MX)]
    return neck[:2]+mane+crest+[grp("Head", [*head, mouth])]+face+teeth
def ship_turtle():
    W1, W2, WD, WI, RIB, DECK = "#8a5e39", "#9a6c43", "#4d3220", "#6b4529", "#7a4a2c", "#a87a4c"; PR, PG, PGD, CRM = "#92392b", "#3d7560", "#284f41", "#e2d3ac"
    ROOF, ROOF2, RL, IRON, BZ, SAIL, BAM = "#7a5f45", "#6d5542", "#2f231a", "#777c82", "#8c6d38", "#d9c597", "#9a7a45"
    A, B, FL, YR = 5.6, 1.75, 12, 1.5; q = (A*A+B*B)/(2*B); t = math.radians(FL); XB, XS = 4.35, -4.25
    plan = lambda x, d=0: sq((q+d)**2-x*x)-(q-B)
    sh = Line(1.55, 1.95, 4.3)
    sides = lambda n, d, c, **k: grp(n, [cyl("side", [0, YR, B-q/math.cos(t)], q+d, 6, c, rotate=[FL, 0, 0], mirror="z")], **k)
    walls = lambda n, d, c, **k: grp(n, [cyl("side", [0, 2, B-q], q+d, 8, c, mirror="z")], **k)
    span = lambda a, b, c, **k: grp("span", [sh.above(-a, c, "add"), sh.above(-b, c, "sub")], mode="intersect", **k)       # between heights a and b over the sheer
    G = [.16-.04*i for i in range(5)]
    st = []
    for i in range(5): st.append(grp(f"strake{i}", [sides("s", G[i], [W1, W2][i % 2])]+([sh.above(.31*(i+1), WD)] if i < 4 else [])))
    ends = [grp("bow_rake", [box("r", [2, 0, 0], [4, 9, 6], W2)], at=[XB-.10, 1.5, 0], rotate=[0, 0, -30], mode="sub"), grp("stern_rake", [box("r", [-2, 0, 0], [4, 9, 6], W2)], at=[XS+.08, 1.5, 0], rotate=[0, 0, 22], mode="sub")]
    hull = grp("Hull", st+[cyl("rocker", [0, 21, 0], 21, 9, W1, axis="z", mode="intersect"), sh.above(0, W1, "sub", "sheer"), *ends,
                           box("bow_boards", [4.1, 1.1, 0], [1.6, 2.4, .012], WD, mode="seam", blend=.026, repeat=lin(1, 1, 5, 0, 0, .30)), box("stern_boards", [-4.1, 1.1, 0], [1.4, 2.4, .012], WD, mode="seam", blend=.026, repeat=lin(1, 1, 5, 0, 0, .30))])
    chine = grp("rail", [sides("s", .23, PR), span(-.13, .06, PR), *ends])
    wings = grp("stern_wings", [walls("o", .24, W2), walls("i", .08, W2, mode="sub"), span(-.45, .22, W2), box("x", [-4.45, 2, 0], [1.1, 5, 3.6], W2, mode="intersect"), grp("rake", [box("r", [-2, 0, 0], [4, 5, 6], W2)], at=[-4.72, 1.7, 0], rotate=[0, 0, 32], mode="sub")])
    # fighting deck
    X1 = 3.92; ext = lambda c, x=X1: box("ends", [0, 2, 0], [2*x, 8, 8], c, mode="intersect")
    beams = grp("beams", [box("beam", [0, 1.75, 0], [.17, 1.2, 6], RIB, repeat=lin(13, 1, 1, .62)), walls("w", .50, RIB, mode="intersect"), span(-.10, .10, RIB)])
    F = .83; PX = (.62, 1.86, 3.10)
    port = lambda w, h, c, y=.50, **k: grp("port", [box(f"p{i}", [x, sh.y(x)+y, 0], [w, h, 8], c, mirror="x") for i, x in enumerate(PX)], **k)
    deck = [grp("Bulwark", [walls("w", .40, PG), ext(PG), span(.08, 1.0, PG), port(.42, .42, WD, mode="sub"), box("panel_lines", [0, 2.3, 0], [.012, 3, 8], PGD, mode="seam", blend=.024, repeat=lin(25, 1, 1, .31))]),
            grp("core", [walls("w", .14, WD), ext(WD, X1-.2), span(.05, 1.0, WD)]),
            grp("posts", [walls("w", .47, PR), box("post", [0, 2, 0], [.15, 4, 8], PR, mode="intersect", repeat=lin(7, 1, 1, 1.24)), span(.08, 1.0, PR)]),
            grp("port_frames", [walls("w", .46, CRM), port(.58, .58, CRM, mode="intersect"), port(.40, .40, CRM, mode="sub")]),
            grp("sill", [walls("w", .56, PR), ext(PR, X1+.10), span(.06, .20, PR)]), grp("end_posts", [box("p", [X1, 2.35, z], [.16, 1.5, .16], PR, mirror="x" if z == 0 else "xz") for z in (.55, 1.22)]+[span(.08, 1.2, PR)])]
    # turtle back
    AX, RR, YC = 6.24, 2.56, 1.5; X2 = 4.12
    back = lambda n, g, c, **k: ball(n, [0, YC, 0], [2*(AX+g), 2*(RR+g), 2*(RR+g)], c, **k)
    rx = lambda x: RR*sq(1-(x/AX)**2)
    roof = [grp("Back", [back("shell", 0, ROOF), walls("plan", .60, ROOF, mode="intersect"), ext(ROOF, X2), sh.above(-.88, ROOF, "sub") if 0 else span(.88, 9, ROOF),
                         grp("plank_lines", [box("p", [0, 0, 0], [12, .014, 8], RL)], at=[0, YC, 0], mode="seam", blend=.030)]),
            grp("eave", [back("s", .05, PR), walls("o", .64, PR, mode="intersect"), walls("i", .50, PR, mode="sub"), ext(PR, X2+.04), span(.84, 9, PR)]),
            grp("gable_edge", [back("s", .07, PR), back("i", -.12, PR, mode="sub"), walls("o", .64, PR, mode="intersect"), box("x", [X2, 3, 0], [.18, 6, 6], PR, mode="intersect", mirror="x"), span(.84, 9, PR)]),
            grp("spine", [back("s", .08, DECK), box("w", [0, 3, 0], [2*X2-.3, 6, .46], DECK, mode="intersect"), box("steps", [0, 3.7, 0], [.012, 2, 2], WD, mode="seam", blend=.026, repeat=lin(17, 1, 1, .46)), span(1.2, 9, DECK)])]
    pl = roof[0]["children"][-1]; pl["children"] = [grp(f"p{i}", [box("p", [0, 0, 0], [12, .014, 8], RL)], rotate=[a, 0, 0]) for i, a in enumerate(range(35, 146, 10))]
    roof[0]["children"].append(box("cross_lines", [0, 3, 0], [.014, 6, 8], RL, mode="seam", blend=.024, repeat=lin(8, 1, 1, 1.0)))
    spikes = []
    for i in range(8):
        x = .25+.5*i; r = rx(x); lim = math.degrees(math.asin(min(1, (plan(x)+.48)/r)))
        for j, a in enumerate(np.arange(10 if i % 2 else 15, lim, 10)):
            if a > lim-2.5: continue
            sl = math.degrees(math.atan2(x*RR*RR/AX**2, r)); u = math.radians(a)
            spikes.append(grp(f"sp{i}{j}", [box("spike", [0, .13, 0], [.20, .34, .20], IRON, cone=.80)], at=R([x, YC+r*math.cos(u), r*math.sin(u)]), rotate=R([a, 0, -sl])))
    spikes = grp("Spikes", spikes, mirror="xz")
    guns = []
    for i, x in enumerate(PX):
        z = plan(x)+.40; sl = math.degrees(math.atan2(x, sq(q*q-x*x)))
        guns.append(grp(f"gun{i}", [grp("t", [lathe("barrel", [0, .16, 0], [[.10, -.5], [.115, -.1], [.10, .15], [.10, .27], [.145, .31], [.145, .40], [.12, .43]], BZ), cyl("bore", [0, .56, 0], .062, .3, "#33291a", mode="sub")], rotate=[90, 0, 0])], at=R([x, sh.y(x)+.50, z+.10]), rotate=[0, sl*.4, 0]))
    guns = grp("Guns", guns, mirror="xz")
    # oars: one group repeated
    a0, a1 = np.array([0, 1.62, 1.2]), np.array([0, .22, 3.75]); d = (a1-a0)/np.linalg.norm(a1-a0); an = math.degrees(math.atan2(-d[1], d[2]))
    oars = grp("Oars", [grp("oar", [rod("shaft", a0, a1-d*.4, .075, DECK), box("blade", R(a1-d*.45), [.28, .08, 1.0], DECK, rotate=[an, 0, 0], round=.7)], repeat=lin(10, 1, 1, .62))], mirror="z")
    masts, cloth, bam, rope = [], [], [], []
    for i, (x, h, w, y0) in enumerate(((1.55, 7.6, 2.3, 4.65), (-1.75, 8.0, 2.6, 4.65))):
        masts += [lathe(f"mast{i}", [x, h/2+1, 0], [[.13, 2.2-h/2], [.13, 0], [.095, h/2-1.3], [.08, h/2-1]], PR), box(f"mast_step{i}", [x, YC+rx(x)+.05, 0], [.50, .30, .50], PR, bevel=.2)]
        H = h-.35-y0; yaw = -38; sheet = lambda n, g, c, **k: grp(n, [cyl("o", [-9, 0, 0], 9.0+g, w+2*g, c, axis="z"), cyl("i", [-9, 0, 0], 8.93-g, w+3, c, axis="z", mode="sub"), box("cut", [0, 0, 0], [3, H+2*g, 5], c, mode="intersect")], **k)
        pl = dict(at=[x+.20, y0+H/2, 0], rotate=[0, yaw, 0])
        cloth.append(grp(f"sail{i}", [sheet("sheet", 0, SAIL), box("taper", [0, 0, w/2+.02], [3, H+1, .2], SAIL, mode="sub", rotate=[-4, 0, 0], mirror="z")], **pl))
        bam.append(grp(f"battens{i}", [grp("bars", [sheet("s", .045, BAM), box("slab", [0, 0, 0], [3, .10, 6], BAM, mode="intersect", repeat=lin(1, 5, 1, 0, H/5.2, 0))]), *[cyl(m, [-.14, s*H/2, 0], .075, w+.34, BAM, axis="z", round=.3) for m, s in (("yard", 1), ("boom", -1))]], **pl))
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for m, zz in (("a", 1), ("b", -1)):
            z = zz*(w/2+.05); rope.append(rod(f"sheet{i}{m}", (x+.20+z*s*.8-.14*c, y0, z*c*.8+.14*s), (x+.20+z*s*.8-.5, YC+sq(rx(x)**2-.7**2)-.12, zz*.7), .05, "#b89a66"))
    rope.append(rod("stay", (1.55, 7.45, 0), (-1.75, 7.85, 0), .05, "#b89a66"))
    bowx = 4.05; dr = grp("Dragon", [grp("t", dragon_korean(), rotate=[0, 90, 0])], at=[bowx+.05, 2.50, 0], size=.98)
    # guardian face on the bow boards
    fa = [cyl("disc", [0, 0, 0], .44, .16, PR, axis="z", round=.6), ball("snout", [0, -.08, .08], [.36, .26, .26], "#c0543a"), ball("eye", [.16, .12, .08], [.17, .17, .16], CRM, mirror="x"), ball("pupil", [.16, .12, .155], [.07, .07, .05], "#22201e", mirror="x"),
          spl("brow", [(.04, .20, .10, .035), (.17, .27, .11, .05), (.33, .22, .08, .03)], "#cf9f3c", mirror="x"), box("mouth", [0, -.27, .1], [.42, .09, .12], "#3a1712", mode="sub", round=.4), box("teeth", [0, -.27, .05], [.055, .08, .10], CRM, repeat=lin(5, 1, 1, .08)), spl("horn", [(.20, .34, .0, .07), (.32, .52, .0, .05), (.26, .66, .02, .02)], "#cf9f3c", mirror="x")]
    guard = grp("Guardian", [grp("f", fa, rotate=[0, 90, 0])], at=[XB+.0, 1.42, 0], rotate=[0, 0, -30])
    rx_ = -4.62; rud = [grp("blade", [box("plate", [0, 0, 0], [.62, 1.75, .13], W2, round=.3), box("boards", [0, 0, 0], [.012, 3, 1], WD, mode="seam", blend=.024, repeat=lin(2, 1, 1, .20))], at=[rx_+.10, .88, 0]), rod("stock", (rx_+.12, 1.4, 0), (rx_+.12, 2.75, 0), .085, W2), rod("tiller", (rx_+.12, 2.66, 0), (rx_+1.0, 2.78, 0), .06, W2)]
    stern = [box("rudder_block", [-4.40, 1.72, 0], [.52, .24, .42], RIB, round=.2)]
    about = ("Mass: a broad flat-bottomed hull between two leaning curved sides, cut by a slanting bow and stern of boards and a rocker; over it a wider fighting deck with the same curved plan, and a turtle back: one long spheroid clipped to the deck. "
             "Strakes: the same sides thicker for each higher strake, lapped along the sheer. Cut: gun ports to a dark core, boards of roof, bow and walls as seams. Repeats: oars, deck beams, posts, panel lines. "
             "Added: iron spikes square to the back in staggered rows, a boarded walk along the ridge, bronze cannon in the ports, a painted dragon head at the bow, a guardian face below it, two masts with battened sails turned a little, rudder. Mirror x and z for deck and roof.")
    tg = tags("ship", ["turtle ship", "geobukseon", "warship", "ironclad", "korean ship", "battleship"], "water", {"Wood": {"material": "pine", "finish": ["painted"], "hollow": True}, "Wood_oars": {"material": "lumber"}, "Wood_rudder": {"material": "pine"}, "Metal": {"material": "iron"}, "Bronze": {"material": "bronze"}, "Cloth": {"material": "canvas"}, "Bamboo": {"material": "bamboo"}, "Rope": {"material": "rope"}},
              style=["dragon", "military"], setting=["harbour", "battlefield"], parts={"oars": {"layers": ["Wood_oars"], "joint": "loose"}, "rudder": {"layers": ["Wood_rudder"], "joint": "hinge", "pivot": R([F*(rx_+.12), F*1.7, 0]), "axis": [0, 1, 0]}})
    sc = lambda n, x, *a: L(n, [grp(n, x, size=F)], *a)
    return about, tg, [sc("Wood", [grp("Ship", [hull, chine, wings, beams, *deck, *roof, box("fit", [-.2, 2.1, 0], [10.4, 4.25, 5.2], W1, mode="intersect")]), *masts, dr, guard, *stern], .7), sc("Wood_oars", [oars], .7), sc("Wood_rudder", rud, .7), sc("Metal", [spikes], .4, .9), sc("Bronze", [guns], .35, .9), sc("Cloth", cloth, .9), sc("Bamboo", bam, .7), sc("Rope", rope, .9)]


# ---------------------------------------------------------------- war canoe
def waka_whole():
    HC, HD, HB, W, WL = "#7a2f22", "#33190f", "#4a2417", he05.W, he05.WL; CRM, WHT, BLK = "#e6dcc0", "#eee9dc", "#2a2422"
    M, A, B, C, D, CY = 2.0, 3.4, 1.30, .95, .40, 1.24; k = sq(1-(D/C)**2); TIP = M/2+A*k; SH = TIP-.667; sh = Line(1.0, 1.345, 4.08)
    ex = lambda x: max(0, abs(x)-M/2)
    half = lambda x, y, g=0: -D+(C+g)*sq(1-(ex(x)/(A+g))**2-((y-CY)/(B+g))**2)
    hull = lambda n, g, c, **q: grp(n, [ball("fore", [M/2, CY, -D], [2*(A+g), 2*(B+g), 2*(C+g)], c, mirror="x"), S("cylinder", "mid", [0, CY, -D], [2*(B+g), M+.02, 2*(C+g)], c, axis="x")], mirror="z", **q)
    band = lambda d0, d1, c: grp("band", [sh.above(d1, c, "add"), sh.above(d0, c, "sub")], mode="intersect")
    strip = lambda n, g, d0, d1, c: grp(n, [hull("skin", g, c), hull("in", -.05, c, mode="sub"), band(d0, d1, c)])
    shell = grp("Hull", [hull("shell", 0, HC), hull("inside", -.075, HB, mode="sub"), sh.above(0, HC, "sub", "sheer")])
    on = lambda x, d, g, off=0: (x, sh.y(x, d), half(x, sh.y(x, d), g)+off)
    waves = []; xs = np.linspace(-3.55, 3.55, 17)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        m = (a+b)/2; w = (b-a)*(1 if m > 0 else -1)
        pts = [(m-w*.62, .28), (m-w*.40, .25), (m-w*.22, .16)]+[(m+w*.08+(.31-.25*t)*w*math.cos(math.radians(200-430*t)), .175-(.31-.25*t)*abs(w)*.85*math.sin(math.radians(200-430*t))) for t in np.linspace(.05, 1, 9)]
        waves.append(spl(f"wave{i}", [(*on(x, d, .040, .002), .026) for x, d in pts], HD))
    strakes = [strip("rail", .080, -.045, .065, WL), grp("Strake", [strip("strake", .040, .05, .32, W), grp("scrolls", waves, mode="sub", mirror="z")]), strip("batten", .075, .315, .405, BLK)]
    thw = grp("thwarts", [box("bar", [0, .93, 0], [.24, .085, 3], WL, repeat=lin(7, 1, 1, .86)), hull("fit", .0, WL, mode="intersect")])
    ribs = grp("ribs", [hull("o", -.05, W), hull("i", -.14, W, mode="sub"), box("rib", [0, .6, 0], [.12, 3, 3], W, mode="intersect", repeat=lin(8, 1, 1, .86)), sh.above(.05, W, "sub")])
    floor = grp("floor", [box("slats", [0, .27, 0], [6.2, .07, .13], WL, repeat=lin(1, 1, 3, 0, 0, .20)), hull("fit", -.03, WL, mode="intersect")])
    keel = lambda a: (A*k*math.sin(math.radians(a)), CY-B*k*math.cos(math.radians(a)))
    bow_l = he05.waka_prow()[2]; st_l = he07.waka_stern()[2]
    P = {x["name"]: x for x in bow_l[0]["shapes"]}; Q = {x["name"]: x for x in st_l[0]["shapes"][0]["children"]}
    bow = lambda n, s: grp(n, s, at=[SH, 0, 0]); stern = lambda n, s: grp(n, s, at=[-SH, 0, 0], rotate=[0, 180, 0])
    big = lambda x, f, a, b: grp("larger", [x], at=R([a*(1-f), b*(1-f), 0]), size=f)
    stem = spl("stern_stem", [(SH+.0, .52, 0, .05), (SH+.26, .665, 0, .075), (SH+.47, .84, 0, .09), (SH+.62, 1.04, 0, .095), (SH+.74, 1.26, 0, .08)], W); stem["points"] = [[-p[0], *p[1:]] for p in stem["points"]]
    zz = [(*on(x, .300 if i % 2 else .420, .075, .006), .027) for i, x in enumerate(np.linspace(-3.5, 3.5, 59))]
    lash = [{**spl(f"lashing{j}", zz[a:a+23], CRM, mirror="z"), "curvature": .5} for j, a in enumerate((0, 22, 44))]
    # painted scrolls low on the ends: each stem ends in a coil
    paint = []
    for s in (1, -1):
        for i, (x, y, r) in enumerate(((2.90, .56, .13), (2.27, .465, .135), (1.63, .41, .135), (.97, .385, .135))):
            p = [(x-.52, y-.17), (x-.34, y-.20), (x-.12, y-r-.02)]+[(x+u, y+v) for u, v in spiral(0, 0, r, .03, 1.25, -70, 1, 8)]
            paint.append(spl(f"koru{i}{'b' if s > 0 else 's'}", [(s*u, v, half(u, v)-.018, .020+.020*min(1, j/5)) for j, (u, v) in enumerate(p)], CRM, mirror="z"))
    # feathers: tufts on the batten, two wands at the bow, streamers at the stern
    nT = 2*round(math.pi*(sh.r+.42)/.48)
    tufts = grp("tufts", [ball("tuft", [0, sh.yc, 0], [.12, .18, 9], WHT, repeat=rad(nT, sh.r+.43, "z")), hull("o", .135, WHT, mode="intersect"), hull("i", .03, WHT, mode="sub"), box("x", [0, .7, 0], [7.2, 1.6, 4], WHT, mode="intersect")])
    wand = [(SH+.55, 1.30, .10), (SH+1.05, 1.42, .22), (SH+1.62, 1.72, .40), (SH+2.02, 2.20, .55), (SH+2.12, 2.72, .62)]
    from he01 import curve
    cw = curve(wand, 12); wands = [spl("wand", [(*p, .05) for p in wand], WL, mirror="z")]
    balls = [ball(f"wand_tuft{i}", R(cw[j]), [.20, .17, .20], WHT, mirror="z") for i, j in enumerate((14, 21, 28, 35, 42))]+[ball("wand_tip", R(cw[-1]), [.15, .26, .15], WHT, mirror="z")]
    xt = -(SH+1.24); lift = lambda x: grp("Streamers", x, at=[-.22, .35, 0]); stream = [spl("streamer", [(xt+.05, 2.86, .09, .05), (xt-.20, 2.70, .15, .055), (xt-.28, 2.2, .20, .06), (xt-.16, 1.6, .22, .065), (xt-.22, 1.0, .24, .075), (xt-.36, .62, .26, .03)], WHT, mirror="z")]+[ball(f"plume{i}", [xt+dx, y, z], [.21, .22, .19], WHT, mirror="z", blend=.03) for i, (dx, y, z) in enumerate(((-.27, 2.3, .20), (-.18, 1.8, .22), (-.18, 1.3, .23), (-.27, .86, .25)))]
    F = .90; up = lambda n, s: grp(n, s, at=[0, -.055*F, 0], size=F)
    wood = [grp("Canoe", [shell, *strakes, thw, ribs, floor, stem, box("fit", [0, .9, 0], [2*TIP+.3, 2.2, 1.6], W, mode="intersect")]), bow("Bow", [P["Stem"], P["Breakwater"], big(P["Crest"], 1.18, .30, 1.15), P["Figurehead"]]), stern("Stern", [big(Q["Sternpost"], 1.22, .35, 1.15), Q["Guardian"]]), *wands, grp("Paint", paint)]
    about = ("Mass: one long hull: two leaning ellipsoid halves at each end and the same section drawn straight between them, meeting in a keel. Cut: the hollow, a sheer that is one big circle. Bands (rail, strake, black batten) are the same hull a little larger between concentric lines; a running scroll is cut into the strake. "
             "Repeats: thwarts, ribs and floor slats, clipped by the hull; feather tufts along the batten. Added: carved bow with pierced crest, breakwater and figurehead, tall pierced sternpost with a guardian, lashing in a zigzag over the batten, painted coils, two feathered wands at the bow and streamers at the stern. Mirror z.")
    tg = tags("canoe", ["waka", "war canoe", "waka taua", "maori canoe", "boat", "carved canoe"], "water", {"Wood": {"material": "lumber", "finish": ["carved", "painted"]}, "Rope": {"material": "rope"}, "Feather": {"material": "feather"}, "Shell": he05.TAG_EYE}, style=["ornate"], setting=["harbour", "village"])
    return about, tg, [L("Wood", [up("Waka", wood)], .6), L("Rope", [up("Lashing", lash)], .9), L("Feather", [up("Feathers", [tufts, *balls, lift(stream)])], .95), L("Shell", [up("Eyes", [bow("b", bow_l[2]["shapes"]), stern("s", [st_l[2]["shapes"][0]["children"][0]])])], .25)]


# ---------------------------------------------------------------- palanquin
def palanquin():
    LQ, LQD, BK, BKL, GO, BLU, GRN, CRM, PAP, RED, WP = "#8e2f24", "#5a1d17", "#2b2826", "#403a36", "#c39a3c", "#2f5f86", "#3f7f68", "#e6dcc0", "#ece3c8", "#b8392c", "#7a4a2c"
    HW, Y0, YT = .50, .26, 1.36; Z = HW
    both = lambda n, kids, f=True: [grp(n+"_fb", kids, mirror="z"), grp(n+"_lr", [grp("turned", kids, rotate=[0, 90, 0])], mirror="x")]
    # roof: four slopes of one huge ellipsoid, so the eaves rise and swing out to the corners
    YE, Dr, H, LIFT, OUT = 1.42, .80, .34, .15, .05; zc, yc, RS = _arc(Dr, H, .06); k0 = RS*RS-(Dr-zc)**2; ax = RS*Dr/sq(k0-(sq(k0)-LIFT)**2)
    ys = lambda x, z, g=0: YE+yc-sq((RS+g)**2*(1-x*x/(ax+g)**2)-(z-zc)**2)
    ell = lambda n, g, c, **k: ball(n, [0, YE+yc, zc], [2*(ax+g), 2*(RS+g), 2*(RS+g)], c, **k)
    Rp = Dr*Dr/(2*OUT); hipc = lambda c: box("hip_clip", [0, 0, 20/math.sqrt(2)], [20, 40, 20], c, mode="intersect", rotate=[0, 45, 0])
    ext = lambda c, z=Dr: grp("extent", [box("b", [0, YE, 1], [4, 3, 2], c), cyl("swing", [0, YE, z-OUT+Rp], Rp, 5, c, mode="sub")], mode="intersect")
    slope = [grp("shell", [ell("low", .055, BK), ell("up", 0, BK, mode="sub"), box("ribs", [0, YE+.3, 1], [.012, 2, 3], "#151312", mode="seam", blend=.012, repeat=lin(7, 1, 1, .19)), ext(BK), hipc(BK)]),
             grp("edge", [ell("low", .085, LQ), ell("up", -.012, LQ, mode="sub"), grp("strip", [box("b", [0, YE, 1], [4, 3, 2], LQ), cyl("so", [0, YE, Dr+.012-OUT+Rp], Rp, 5, LQ, mode="sub"), cyl("si", [0, YE, Dr-.045-OUT+Rp], Rp, 4.9, LQ, mode="intersect")], mode="intersect"), hipc(LQ)])]
    r2 = math.sqrt(2); hp = [(ys(t, t)+.010, t*r2) for t in np.linspace(.03, Dr, 8)]; ey, ez = hp[-1]
    hips = [grp("hips", [grp("hip", [spl("rib", [(0, y, z, .036) for y, z in hp]+[(0, ey+.045, ez+.055, .034), (0, ey+.105, ez+.05, .022)], GO)], rotate=[0, 45, 0])], mirror="xz")]
    ya = ys(0, 0); gold = hips+[lathe("finial", [0, ya+.02, 0], [[.13, -.05], [.135, .0], [.10, .025], [.055, .045], [.05, .07], [.085, .10], [.10, .145], [.08, .19], [.035, .22], [.030, .24], [.045, .265], [.03, .30], [0, .33]], GO)]
    # body: posts, rails, recessed panels
    post = [box("post", [HW-.035, (Y0+YT)/2+.03, HW-.035], [.075, YT-Y0+.10, .075], LQ, mirror="xz", bevel=.15)]
    rail = lambda y, h, d=.0: box("rail", [0, y, Z-.035+d], [2*HW-.08, h, .07], LQ)
    rails = both("rails", [{**rail(Y0+.045, .10, .012), "name": "sill"}, {**rail(.66, .055), "name": "mid"}, {**rail(YT-.0, .10, .008), "name": "head"}])
    base = [box("floor", [0, Y0-.015, 0], [2*HW+.10, .06, 2*HW+.10], LQD, round=.2), *both("skirt", [grp("s", [box("board", [0, Y0-.09, HW-.0], [2*HW, .12, .05], LQ), S("cylinder", "cusp", [0, Y0-.16, HW], [.60, .3, .15], LQ, axis="z", mode="sub")])]),
            grp("feet", [box("foot", [HW-.03, .115, HW-.03], [.115, .23, .115], LQ, round=.25), box("toe", [HW-.0, .03, HW-.0], [.15, .06, .15], LQD, round=.4)], mirror="xz"), box("ceiling", [0, YT+.055, 0], [2*HW, .14, 2*HW], LQD)]
    lowp = [box("low_panel", [0, .49, Z-.055], [2*HW-.12, .32, .035], GRN), box("low_line", [0, .49, Z-.03], [2*HW-.22, .22, .2], "#285244", mode="seam", blend=.010)]
    flower = lambda y, s, c=GO, c2=RED: [grp("flower", [cyl("petal", [0, 0, 0], .038*s, .03, c, axis="z", round=.3)], at=[0, y, Z-.035], repeat=rad(6, .052*s, "z")), cyl("flower_eye", [0, y, Z-.028], .034*s, .04, c2, axis="z", round=.3)]
    lattice = lambda y0, y1, w, z, c=LQ: [box("v", [0, (y0+y1)/2, z], [.026, y1-y0, .034], c, repeat=lin(5, 1, 1, w/5)), box("h", [0, (y0+y1)/2, z+.002], [w, .026, .034], c, repeat=lin(1, 4, 1, 0, (y1-y0)/4, 0)), box("f_side", [w/2-.018, (y0+y1)/2, z], [.05, y1-y0, .05], c, mirror="x"), box("f_top", [0, y1-.02, z+.001], [w-.01, .045, .05], c), box("f_low", [0, y0+.02, z+.001], [w-.01, .045, .05], c)]
    winz = Z-.04
    side = [grp("panel", lowp), *flower(.49, 1.15), box("side_fill", [.40, 1.0, Z-.05], [.13, .66, .04], BLU, mirror="x"), *lattice(.69, 1.31, .70, winz)]
    walls = [grp("sides", [grp("turned", side, rotate=[0, 90, 0])], mirror="x"), grp("back", [grp("turned", side, rotate=[0, 180, 0])])]
    paper = [grp("sides", [grp("t", [box("sheet", [0, 1.0, winz-.018], [.69, .60, .024], PAP)], rotate=[0, 90, 0])], mirror="x"), box("back_sheet", [0, 1.0, -(winz-.018)], [.69, .60, .024], PAP)]
    # front: one leaf that lifts, hinged under the head rail
    dw = 2*HW-.165; door = [box("stile", [dw/2-.028, .825, Z-.03], [.06, .96, .055], LQ, mirror="x"), box("top", [0, 1.285, Z-.029], [dw-.02, .055, .055], LQ), box("lock_rail", [0, .70, Z-.029], [dw-.02, .06, .055], LQ), box("bottom", [0, .365, Z-.029], [dw-.02, .06, .055], LQ), grp("panel", [box("p", [0, .53, Z-.05], [dw-.06, .32, .03], GRN), box("l", [0, .53, Z-.03], [dw-.20, .20, .2], "#285244", mode="seam", blend=.010)]), *flower(.53, 1.15), *lattice(.72, 1.27, dw-.09, Z-.032)]
    pdoor = [box("sheet", [0, .995, Z-.053], [dw-.08, .54, .024], PAP)]
    bz_door = [grp("hinges", [cyl("pin", [.26, 1.325, Z+.012], .024, .13, GO, axis="x", mirror="x", round=.3), box("strap", [.26, 1.27, Z+.004], [.05, .10, .022], GO, mirror="x")]), grp("pull", [ringz("ring", .046, .024, .024, GO), ball("boss", [0, .045, 0], .045, GO)], at=[0, .685, Z+.012])]
    # valance: scalloped cloth under the eave, tassels at the corners
    val = both("valance", [grp("v", [box("cloth", [0, 1.335, Z+.055], [2*HW+.10, .17, .035], BLU), grp("scallops", [box("low", [0, 1.27, 0], [4, .13, 4], BLU, mode="add"), cyl("s", [0, 1.335, Z], .082, 3, BLU, axis="z", mode="sub", repeat=lin(8, 1, 1, .1375))], mode="sub")]), box("band", [0, 1.40, Z+.058], [2*HW+.125, .05, .05], RED)])
    cx = (HW+.215); ty = 1.405
    tas = [grp("tassels", [rod("cord", (cx, ty+.10, cx), (cx, ty-.20, cx), .020, RED), ball("knot", [cx, ty-.10, cx], [.085, .075, .085], GO), ball("knot2", [cx, ty-.215, cx], [.075, .065, .075], RED), lathe("tassel", [cx, ty-.36, cx], [[.058, -.16], [.060, -.10], [.052, .02], [.036, .09], [.028, .13]], RED), box("strands", [cx, ty-.50, cx], [.010, .16, .16], "#7d231b", mode="sub"), cyl("tie", [cx, ty-.265, cx], .045, .03, GO, round=.4)], mirror="xz")]
    tas[0]["children"].pop(4)
    PX_, PY = HW+.095, .47; poles = [spl("pole", [(PX_, PY, z, r) for z, r in ((-1.52, .036), (-.9, .044), (0, .047), (.9, .044), (1.52, .036))], WP, mirror="x"), box("bracket", [HW+.045, PY-.075, .30], [.20, .055, .10], LQ, mirror="xz", round=.2)]
    metal = [grp("clamps", [grp("clamp", [cyl("o", [0, 0, 0], .070, .07, GO, axis="z", round=.2)], at=[PX_, PY, .30]), cyl("cap", [PX_, PY, 1.50], .052, .11, GO, axis="z", round=.3), box("corner", [HW-.035, 1.27, HW-.035], [.092, .07, .092], GO, bevel=.15), box("corner_low", [HW-.035, .35, HW-.035], [.092, .07, .092], GO, bevel=.15)], mirror="xz")]
    about = ("Mass: a square box of posts and rails on four feet, and a roof of four slopes that are shells of one huge ellipsoid, so the eaves lift to the corners. Cut: scallops of the valance, cusped skirt, panel lines and roof ribs as seams. Repeats: lattice bars, petals, scallops. Symmetry: sides mirrored in x, one side turned for the back; the front has a leaf hinged at the top. "
             "Added: gilt hip ribs and finial, corner tassels, two tapering poles in brackets with brass clamps and caps, paper behind the lattice.")
    tg = tags("palanquin", ["gama", "sedan chair", "litter", "carried chair", "bridal carriage", "royal carriage"], "ground", {"Wood": {"material": "lumber", "finish": ["lacquered", "painted"]}, "Paper": {"material": "paper"}, "Brass": {"material": "brass", "hollow": True}, "Cloth": {"material": "silk"}, "Wood_door": {"material": "lumber", "finish": ["lacquered", "painted"]}, "Paper_door": {"material": "paper"}, "Brass_door": {"material": "brass"}},
              style=["ornate"], setting=["palace", "street"], parts={"door": {"layers": ["Wood_door", "Paper_door", "Brass_door"], "joint": "hinge", "pivot": [0, 1.325, Z+.012], "axis": [1, 0, 0]}})
    return about, tg, [L("Wood", [*both("roof", slope), *post, *rails, *base, *walls, *poles], .3), L("Paper", paper, .9), L("Brass", [*gold, *metal], .3, .9), L("Cloth", [*val, *tas], .85), L("Wood_door", door, .3), L("Paper_door", pdoor, .9), L("Brass_door", bz_door, .3, .9)]


# ---------------------------------------------------------------- war chariot
def chariot_war():
    W, WL, WD, IR, IRL, BZ, WK, WK2, LE, LED, ROPE, RED = "#7d5130", "#976740", "#47291a", "#54575c", "#7d8288", "#b0813a", "#b58a50", "#94703c", "#7a4527", "#4f2b18", "#b0905c", "#a63a2b"
    RW, ZW, FY, HX, HZ = .52, .74, .66, .50, .45
    from ce03 import torus
    def wheel(z, s):
        f = RW/.46; w = [grp("rim", [cyl("o", [0, 0, 0], .438*f, .085, W, axis="z"), cyl("i", [0, 0, 0], .352*f, .3, WD, axis="z", mode="sub"), grp("felloes", [box("j", [0, 0, 0], [.009, .16, .3], WD)], repeat=rad(6, .40*f, "z"), mode="seam", blend=.009)]),
             grp("spokes", [grp("spoke", [cyl("s", [0, 0, 0], .024, .30, WL), ball("swell", [0, -.06, 0], [.068, .11, .068], WL)], repeat=rad(12, .245*f, "z"))]),
             {"name": "hub", "brush": "lathe", "at": [0, 0, 0], "profile": [[.060, -.125], [.072, -.095], [.080, -.06], [.112, -.045], [.115, .045], [.080, .06], [.072, .095], [.060, .125]], "color": W, "blend": 0, "rotate": [90, 0, 0]}]
        i = [grp("tyre", [cyl("o", [0, 0, 0], RW, .078, IR, axis="z", round=.05), cyl("i", [0, 0, 0], .434*f, .3, IR, axis="z", mode="sub")]), ball("nail", [0, 0, 0], [.032, .032, .108], IRL, repeat=rad(18, .405*f, "z"))]
        b = [torus("hub_ring", .092, .013, BZ, at=[0, 0, u]) for u in (.056, -.056)]+[torus("nose", .058, .014, BZ, at=[0, 0, u]) for u in (.115, -.115)]
        return [[grp("wheel", x, at=[0, RW, z])] for x in (w, i, b)]
    wl, wr = wheel(ZW, 1), wheel(-ZW, -1)
    axle = [box("axle_tree", [0, RW+.005, 0], [.12, .12, 2*ZW-.30], W, bevel=.2), cyl("axle", [0, RW, 0], .038, 2*ZW+.42, WL, axis="z", round=.2)]
    # platform: ash frame with a floor of plaited hide straps
    frm = [box("side_beam", [0, FY, HZ], [2*HX, .075, .075], W, round=.3, mirror="z"), box("cross_beam", [HX-.04, FY, 0], [.075, .072, 2*HZ], W, round=.3, mirror="x"), box("axle_block", [0, RW+.075, .33], [.16, .10, .10], W, mirror="z")]
    nx, nz = 9, 8; px, pz = (2*HX-.10)/nx, (2*HZ-.08)/nz
    straps = [box("strap_x", [0, FY+.012, 0], [2*HX-.06, .022, pz*.80], LE, repeat=lin(1, 1, nz, 0, 0, pz))]
    beads = [grp("over", [ball("bead", [0, 0, 0], [px*.86, .030, pz*1.30], "#8f5633", repeat=lin(5, 1, 4, 2*px, 0, 2*pz)) for _ in (0,)], at=[ox, FY+.020, oz]) for ox, oz in ((0, -pz*.5), (0, pz*.5))]
    beads[0]["children"][0]["repeat"] = lin(5, 1, 4, 2*px, 0, 2*pz); beads[1]["children"][0]["repeat"] = lin(4, 1, 4, 2*px, 0, 2*pz)
    # sides: two bent bows each, filled with wicker
    ar, ah, ac = .235, .30, .245; yb = FY+.03
    def bow(cx, r=ar): return [(cx-r, yb-.05), (cx-r, yb+ah*.5), (cx-r, yb+ah)]+[(cx-r*math.cos(a), yb+ah+r*math.sin(a)) for a in np.linspace(.45, math.pi-.45, 6)]+[(cx+r, yb+ah), (cx+r, yb+ah*.5), (cx+r, yb-.05)]
    bows = grp("bows", [spl("bow", [(x, y, HZ, .029) for x, y in bow(ac)], WL, mirror="x"), cyl("mid_tie", [0, yb+ah*.55, HZ], .036, .10, LE, round=.3)], mirror="z")
    infill = lambda c: grp("outline", [box("low", [ac, yb+ah/2, HZ], [2*ar, ah+.02, .3], c, mirror="x"), cyl("arch", [ac, yb+ah, HZ], ar, .3, c, axis="z", mirror="x")], mode="intersect")
    pw, ph = .078, .046; NX, NY = 12, 12; ym = yb+NY*ph/2
    def beads_(n, zoff, ox, oy, c): return ball(n, [ox*pw, ym+oy*ph, HZ+zoff], [pw*2.05, ph*1.06, .036], c, repeat=lin(8, 7, 1, 2*pw, 2*ph, 0))
    wick = grp("Wicker", [grp("panel", [box("back", [0, yb+.28, HZ], [1.0, .62, .018], WK2), cyl("stake", [0, yb+.28, HZ], .017, .64, WK2, repeat=lin(13, 1, 1, pw)),
                                        beads_("front_a", .015, .5, .5, WK), beads_("front_b", .015, -.5, -.5, WK), beads_("back_a", -.015, -.5, .5, WK), beads_("back_b", -.015, .5, -.5, WK), infill(WK)])], mirror="z")
    # pole and yoke, the pole propped on a forked stick
    YX, YY = 2.32, 1.02
    pole = [spl("pole", [(-HX+.02, FY-.075, 0, .046), (.0, FY-.080, 0, .052), (.55, FY-.05, 0, .052), (1.1, .76, 0, .048), (1.7, .92, 0, .044), (YX, YY-.045, 0, .041), (YX+.20, YY+.02, 0, .044), (YX+.30, YY+.11, 0, .036)], W)]
    yoke = [spl("yoke", [(YX, YY+.050, 0, .052), (YX, YY+.045, .11, .050), (YX, YY+.12, .25, .050), (YX, YY+.165, .37, .050), (YX, YY+.105, .49, .046), (YX, YY+.045, .59, .042), (YX, YY+.105, .68, .040), (YX, YY+.18, .69, .030)], WL, mirror="z")]
    prop = [spl("prop", [(YX-.30, YY-.115, 0, .038), (YX-.29, YY-.35, 0, .036), (YX-.27, .55, .02, .036)], WL), spl("prop_leg", [(YX-.27, .60, .0, .034), (YX-.25, .35, .12, .032), (YX-.22, .028, .25, .030)], WL, mirror="z")]
    lash = [cyl("yoke_lash", [YX, YY+.0, 0], .080, .13, ROPE, axis="x", round=.4), grp("cross", [cyl("wrap", [0, 0, 0], .088, .075, ROPE, axis="z", round=.6)], at=[YX, YY+.045, .075], mirror="z"), ball("prop_lash", [YX-.30, YY-.09, 0], [.11, .13, .12], ROPE), ball("pole_lash", [HX-.04, FY-.05, 0], [.12, .16, .15], ROPE)]
    lash += [ball("bow_lash", [x, yb+.0, HZ], [.085, .075, .085], ROPE, mirror="xz") for x in (.48,)]+[ball("bow_lash_mid", [0, yb+.0, HZ], [.11, .075, .085], ROPE, mirror="z")]
    # straps that hang the platform from the axle tree to the pole
    strap = [spl("hanger", [(HX-.02, FY-.0, HZ-.07, .022), (.85, FY-.03, .20, .022), (1.02, .735, .03, .022)], LE, mirror="z")]
    br = [grp("terret", [torus("ring", .045, .015, BZ, at=[0, .055, 0], face="x"), cyl("foot", [0, 0, 0], .034, .03, BZ, round=.3)], at=[YX, y, z], mirror="z") for y, z in ((YY+.195, .30), (YY+.175, .44))]
    br += [ball("yoke_cap", [YX, YY+.205, .69], [.075, .06, .075], BZ, mirror="z"), ball("pole_cap", [YX+.31, YY+.135, 0], [.085, .085, .085], BZ), cyl("pole_ring", [YX+.13, YY-.005, 0], .054, .035, BZ, axis="x", round=.3)]
    lz = ZW+.165; br += [grp("linchpin", [box("pin", [0, 0, 0], [.028, .19, .028], BZ, round=.3), torus("eye", .030, .013, BZ, at=[0, .115, 0]), ball("foot", [0, -.095, 0], .045, BZ)], at=[0, RW, lz], mirror="z")]
    br += [grp("side_disc", [cyl("plate", [0, 0, 0], .085, .03, BZ, axis="z", round=.3), torus("ring", .055, .010, "#8c6d38", at=[0, 0, .016]), ball("enamel", [0, 0, .014], [.055, .055, .035], RED)], at=[ac, yb+ah+.02, HZ+.036], mirror="xz")]
    sp = [rod(f"spear{i}", a, b, .021, "#a3794a", round=.3) for i, (a, b) in enumerate((((-.10, FY+.03, .30), (-.46, 2.02, .385)), ((.06, FY+.03, .24), (-.34, 1.92, .375))))]
    def head(i):
        a, b = np.array(sp[i]["from"]), np.array(sp[i]["to"]); d = (b-a)/np.linalg.norm(b-a); an = math.degrees(math.atan2(-d[0], d[1])); ti = math.degrees(math.asin(d[2]))
        return grp(f"head{i}", [cyl("socket", [0, .0, 0], .032, .12, IRL, round=.2), grp("blade", [almond("leaf", [0, .20, 0], .062, .20, .034, IRL), box("rib", [0, .15, 0], [.024, .34, .055], IRL, round=.5)])], at=R(b), rotate=[ti, 0, an])
    heads = [head(0), head(1)]
    about = ("Mass: a light ash frame on an axle tree, floor of plaited hide straps. Sides: two bent bows each, filled with wicker: rows of repeated beads passing before and behind the stakes, clipped to the bows. Open front and back. "
             "Repeats: spokes, nails, felloe joints, beads, straps. Added: tall twelve-spoked wheels with iron tyres, a curved pole propped on a forked stick, a two-humped yoke lashed on, bronze terrets, linchpins and side discs, two throwing spears. Mirror z except the spears.")
    lay = {"Wood": {"material": "lumber"}, "Wicker": {"material": "wicker"}, "Leather": {"material": "leather"}, "Rope": {"material": "rope"}, "Bronze": {"material": "bronze"}}
    for s in ("left", "right"): lay |= {f"Wood_wheel_{s}": {"material": "oak"}, f"Metal_wheel_{s}": {"material": "iron"}, f"Bronze_wheel_{s}": {"material": "bronze"}}
    lay |= {"Wood_spears": {"material": "lumber"}, "Metal_spears": {"material": "iron"}}
    parts = {f"wheel_{s}": {"layers": [f"{m}_wheel_{s}" for m in ("Wood", "Metal", "Bronze")], "joint": "spin", "pivot": [0, RW, z], "axis": [0, 0, 1]} for s, z in (("left", -ZW), ("right", ZW))} | {"spears": {"layers": ["Wood_spears", "Metal_spears"], "joint": "loose"}}
    tg = tags("chariot", ["war chariot", "battle chariot", "celtic chariot", "horse cart", "cart"], "ground", lay, style=["military"], setting=["battlefield", "road"], parts=parts)
    out = [L("Wood", [*axle, *frm, bows, *pole, *yoke, *prop], .65), L("Wicker", [wick], .85), L("Leather", [*straps, *beads, *strap], .8), L("Rope", lash, .9), L("Bronze", br, .35, .85)]
    for s, w in (("left", wr), ("right", wl)): out += [L(f"Wood_wheel_{s}", w[0], .65), L(f"Metal_wheel_{s}", w[1], .4, .8), L(f"Bronze_wheel_{s}", w[2], .35, .85)]
    return about, tg, out+[L("Wood_spears", sp, .7), L("Metal_spears", heads, .35, .9)]


TYPES = {"ship_longship": "norse/props/vehicles", "ship_turtle": "korean/props/vehicles", "waka_whole": "maori/props/vehicles", "palanquin": "korean/props/vehicles", "chariot_war": "celtic/props/vehicles"}
if __name__ == "__main__":
    memo = ROOT / "_scratch/he25/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
