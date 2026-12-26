"""New models, batch ga_14: twelve things wanted by the game.
python tools/designs/ga_14.py <type>[:v] [...]  writes candidates/c0v.json."""
import math, random, sys
from ga_12 import convex_parts
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_05 import smooth

E, F = "everyday/props/", "food/props/food/"
cos, sin, rd = math.cos, math.sin, math.radians


def make(D, v, about, name, aka, layers, mats, hollow=(), mount="surface", **k):
    t = {"schema": 1, "is": name, "aka": aka, "mount": mount, **k,
         "layers": {l["name"]: {"material": mats[l["name"]], **({"hollow": True} if l["name"] in hollow else {})} for l in layers}}
    (ROOT/D/"candidates").mkdir(exist_ok=True)
    write(D, f"c0{v}", about, t, layers)

def glass(n, shapes, t, rough=.05):
    return {**L(n, shapes, rough, 0), "transparency": t}

def ell(n, at, rx, rz, h, c, **k):  # upright elliptical drum
    return S("cylinder", n, at, [2*rx, h, 2*rz], c, **k)

def zell(n, at, w, h, d, c, **k):  # elliptical drum facing +z: width w, height h, depth d
    return S("cylinder", n, at, [w, d, h], c, axis="z", **k)


# ================================================================= gingerbread house
GB, GB2, IC, DR = "#d69347", "#ab662c", "#fbf6ec", "#c98a45"
CANDY = ["#e0453f", "#f2c23a", "#3f9fd8", "#58b257", "#ef7fae", "#f08a2e", "#8e6cc0"]

def window(n, at, w, h, turn=0):
    return grp(n, [box("pane", [0, 0, 0], [w, h, .004], "#f7c95a", round=.05),
                   box("frame_h", [0, h/2, .002], [w+.008, .006, .006], IC, round=.8), box("sill", [0, -h/2, .002], [w+.012, .007, .007], IC, round=.8),
                   box("frame_v", [w/2, 0, .002], [.006, h, .006], IC, round=.8, mirror="x"),
                   box("bar_v", [0, 0, .002], [.004, h, .005], IC, round=.6), box("bar_h", [0, 0, .002], [w, .004, .005], IC, round=.6)], at=at, rotate=[0, turn, 0])

def gingerbread_house(v):
    D = F+"gingerbread_house"
    u = random.Random(5)
    W, Z, HW, AP = .086, .100, .122, .232  # half width, half depth, wall height, apex
    pent = [(-W, 0), (W, 0), (W, HW), (0, AP-.006), (-W, HW)]
    ang = math.degrees(math.atan2(AP-HW, W)); slen = math.hypot(W, AP-HW)
    th, over = .011, .024
    walls, ic, door = [], [], []
    walls.append(ext("walls", pent, -Z, Z, GB, axis="z"))
    # corner icing beads, piped
    for i, (x, z) in enumerate([(W, Z), (-W, Z), (W, -Z), (-W, -Z)]):
        ic.append(grp(f"corner{i}", [ball("bead", [0, 0, 0], .0125, IC)], at=[x, .061, z], repeat=lin(1, 11, 1, 0, .011, 0)))
    # door: arched biscuit
    door.append(grp("door", [box("leaf", [0, .030, 0], [.040, .060, .008], GB2, round=.05), zell("arch", [0, .060, 0], .040, .040, .008, GB2)], at=[0, 0, Z+.002]))
    door.append(box("plank", [.0, .045, Z+.006], [.0022, .085, .004], "#6e3a16", mode="sub", repeat=lin(3, 1, 1, .010)))
    door.append(ball("knob", [.011, .033, Z+.007], .008, "#e0453f"))
    for i in range(13):
        a = rd(180*i/12); ic.append(ball(f"doorarc{i}", [.023*cos(a), .060+.023*sin(a), Z+.002], .009, IC))
    ic.append(grp("jamb", [ball("bead", [0, 0, 0], .009, IC)], at=[.023, .030, Z+.002], repeat=lin(1, 7, 1, 0, .009, 0)))
    ic.append(grp("jamb2", [ball("bead", [0, 0, 0], .009, IC)], at=[-.023, .030, Z+.002], repeat=lin(1, 7, 1, 0, .009, 0)))
    ic.append(window("win_fr", [.055, .055, Z+.001], .030, .040)); ic.append(window("win_fl", [-.055, .055, Z+.001], .030, .040))
    for i, z in enumerate((-.045, .045)):
        ic.append(window(f"win_r{i}", [W+.001, .062, z], .030, .034, 90)); ic.append(window(f"win_l{i}", [-W-.001, .062, z], .030, .034, -90))
    ic.append(window("win_b", [0, .065, -Z-.001], .040, .040, 180))
    # gable: round window ringed with sweets, front and back
    for s in (1, -1):
        ic.append(zell(f"round_pane{s}", [0, .158, s*(Z+.001)], .030, .030, .005, "#6e3a16"))
        for i in range(11):
            a = rd(360*i/11); ic.append(ball(f"ring{s}{i}", [.019*cos(a), .158+.019*sin(a), s*(Z+.002)], .0105, CANDY[i % 7]))
    # garland across the front
    for i in range(11):
        x = -.070+.014*i; ic.append(ball(f"garland{i}", [x, .109+.010*(x/.07)**2-.002*(i % 2), Z+.001], .0095, CANDY[(i*3) % 7]))
    # roof: one slope built flat, turned, mirrored
    n = (-sin(rd(ang)), 0)
    mx, my = (W+over*cos(rd(ang)))/2, (AP+HW-over*sin(rd(ang)))/2
    Ls, D2 = slen+over, 2*Z+.036
    nx, ny = sin(rd(ang)), cos(rd(ang))
    at = [mx+nx*th/2-nx*.004, my+ny*th/2-ny*.004, 0]
    def slope(n_, kids): return grp(n_, [grp("turn", kids, at=at, rotate=[0, 0, -ang])], mirror="x")
    walls.append(slope("roof", [box("slab", [0, 0, 0], [Ls+.004, th, D2], GB, round=.08)]))
    top = th/2
    if v == 1:  # piped diamond lattice
        lat = []
        for sgn in (1, -1):
            a = 45*sgn
            lat.append(grp(f"lat{sgn}", [box("strip", [0, 0, 0], [.0048, .0052, .5], IC, round=.8, repeat=lin(13, 1, 1, .029, 0, 0))], at=[0, top, 0], rotate=[0, a, 0]))
        clip = box("clip", [0, top, 0], [Ls-.012, .05, D2-.012], IC, mode="intersect")
        ic.append(slope("lattice", [*lat, clip]))
    else:  # rows of round wafer tiles
        tiles = []
        cols = ["#e8776a", "#f4e3b0", "#8fc7a4", "#f4e3b0"]
        for r in range(5):
            x = Ls/2-.022-r*.026
            for j in range(8):
                z = -D2/2+.016+j*(D2-.032)/7+(.008 if r % 2 else -.008)*0
                tiles.append(cyl(f"wafer{r}_{j}", [x, top+.0005+r*.0006, z+(.012 if r % 2 and j < 7 else 0)], .0155, .005, cols[(r+j) % 4], round=.3, rotate=[0, 0, 5]))
        ic.append(slope("wafers", tiles))
    # snowy icing edge: along the eave and both gable rakes, with drips
    eave = [ball(f"eave{i}", [Ls/2, top*.3, -D2/2+i*D2/19], .0165, IC) for i in range(20)]
    eave += [rod(f"drip{i}", [Ls/2+.002, 0, -D2/2+i*D2/19], [Ls/2+.004+u.uniform(.004, .016), -.004, -D2/2+i*D2/19], .0052, IC) for i in range(1, 19, 2)]
    rakes = []
    for s in (1, -1):
        m = 13
        rakes += [ball(f"rake{s}{i}", [-Ls/2+i*Ls/(m-1), top*.3, s*D2/2], .0165, IC) for i in range(m)]
        rakes += [ball(f"rdrip{s}{i}", [-Ls/2+(i+.5)*Ls/(m-1), -.005, s*D2/2], .0105, IC) for i in range(1, m-2, 2)]
    ic.append(slope("icing_edges", eave+rakes))
    ytop = AP+.008
    ic.append(rod("ridge", [0, ytop-.006, -D2/2], [0, ytop-.006, D2/2], .0105, IC))
    for i in range(12):
        ic.append(ball(f"gumdrop{i}", [0, ytop+.008, -D2/2+.008+i*(D2-.016)/11], [.0175, .019, .0175], CANDY[i % 7]))
    # chimney on the right slope (second candidate only)
    if v == 2:
        walls.append(box("chimney", [.050, .200, -.035], [.030, .070, .030], GB2, round=.08))
        ic.append(box("chimney_snow", [.050, .237, -.035], [.038, .012, .038], IC, round=.8))
    # sweets and snow round the foot
    ring_ = []
    for x in [-.087+.0249*i for i in range(8)]:
        ring_ += [(x, -Z-.008)] + ([(x, Z+.009)] if abs(x) > .024 else [])
    for z in [-.075+.025*i for i in range(7)]:
        ring_ += [(W+.009, z), (-W-.009, z)]
    for i, (x, z) in enumerate(ring_):
        ic.append(ball(f"foot{i}", [x, .0085, z], [.018, .017, .018], CANDY[(i*2) % 7]))
    ic.append(box("drift_fb", [.056, .004, Z+.006], [.070, .009, .022], IC, round=.9, mirror="x"))
    ic.append(box("drift_b", [0, .004, -Z-.006], [2*W+.02, .009, .022], IC, round=.9))
    ic.append(box("drift_s", [W+.006, .004, 0], [.022, .009, 2*Z+.01], IC, round=.9, mirror="x"))
    make(D, v, "Gingerbread house: a pentagon-gabled biscuit box, two roof slabs, piped icing " + ("lattice" if v == 1 else "and wafer tiles, a chimney") + ", icing eaves with drips, gumdrop ridge, arched biscuit door, framed windows, sweets round the foot.",
         "gingerbread_house", ["candy house", "gingerbread"], [L("Bread", walls, .75), L("Sugar", ic, .35), L("Bread_door", door, .7)],
         {"Bread": "bread", "Sugar": "sugar", "Bread_door": "bread"}, hollow=("Bread",), mount="surface", setting=["home"])


# ================================================================= caramel apple
def caramel_apple(v):
    D = F+"caramel_apple"
    C, C2, WD, AP = "#b8620f", "#9c4f0a", "#e8c48c", "#c43a2b"
    u = random.Random(3)
    if v == 1:
        coat = [lathe("apple", [0, .047, 0], [[.020, -.043], [.033, -.038], [.0405, -.022], [.0435, -.002], [.0445, .014], [.041, .028], [.031, .0375], [.017, .040], [0, .0405]], C), ball("dimple", [0, .0935, 0], [.024, .016, .024], C2, mode="sub", blend=.006),
                lathe("pool", [0, .006, 0], [[.052, -.006], [.0535, -.002], [.047, .002], [.040, .006], [.030, .010], [0, .012]], C)]
        for i in range(9):
            a = rd(40*i+u.uniform(-12, 12)); r = .046+u.uniform(-.002, .006); d = u.uniform(.022, .034)
            coat.append(ball(f"lobe{i}", [r*cos(a), .0035, r*sin(a)], [d, .007, d*.9], C, blend=.005))
        core = lathe("fruit", [0, .047, 0], [[.018, -.037], [.034, -.028], [.0395, -.002], [.040, .014], [.030, .030], [.012, .032], [0, .033]], AP)
    else:
        coat = [ball("body", [0, .042, 0], [.080, .082, .080], C)]
        coat += [ball(f"shoulder{i}", [.015*cos(rd(72*i+20)), .054, .015*sin(rd(72*i+20))], [.054, .046, .054], C, blend=.014) for i in range(5)]
        coat += [ball("dimple", [0, .087, 0], [.026, .018, .026], C2, mode="sub", blend=.008)]
        coat += [cyl("pool", [0, .0035, 0], .046, .007, C, round=.8, blend=.010)]
        for i in range(8):
            a = rd(45*i+u.uniform(-14, 14)); d = u.uniform(.022, .032)
            coat.append(ball(f"lobe{i}", [.043*cos(a), .0035, .043*sin(a)], [d, .007, d], C, blend=.008))
        for i in range(3):
            a = rd(120*i+55)
            coat.append(ball(f"run{i}", [.0375*cos(a), .026+.004*i, .0375*sin(a)], [.012, .030, .012], C, blend=.010))
        coat.append(box("flat", [0, -.05, 0], [.3, .1, .3], C, mode="sub"))
        core = ball("fruit", [0, .044, 0], [.068, .068, .068], AP)
    stick = [cyl("stick", [0, .125, 0], .0052, .140, WD, round=.6)]
    stick[0]["rotate"] = [0, 0, -1.5]
    make(D, v, "Caramel apple: a glossy caramel coat over an apple, the caramel pooled round its foot, a flat-rounded wooden stick in the top.",
         "caramel_apple", ["toffee apple", "candy apple"], [L("Sugar", coat, .08), L("Fruit", [core], .6), L("Wood", stick, .6)],
         {"Sugar": "sugar", "Fruit": "fruit", "Wood": "lumber"}, hollow=("Sugar",), setting=["market"])


# ================================================================= coconut drink
def coconut_drink(v):
    D = F+"coconut_drink"
    HK, HK2, HK3, FL = "#a87040", "#6e4524", "#c29560", "#f7f4ea"
    u = random.Random(11)
    R, cy, rim = .068, .064, .097
    ry = .068
    def clipped(n, at, s, c): return ball(n, at, s, c)
    husk = [ball("outer", [0, cy, 0], [2*R, 2*ry, 2*R], HK),
            ball("inner", [0, cy, 0], [2*R-.020, 2*ry-.020, 2*R-.020], HK2, mode="sub"),
            box("opening", [0, rim+.1, 0], [.3, .2, .3], HK2, mode="sub", rotate=[6, 0, -5]),
            box("foot", [0, -.094, 0], [.3, .2, .3], HK2, mode="sub")]
    flesh = [ball("outer", [0, cy, 0], [2*R-.016, 2*ry-.016, 2*R-.016], FL),
             ball("inner", [0, cy, 0], [2*R-.036, 2*ry-.036, 2*R-.036], "#ece7d8", mode="sub"),
             box("opening", [0, rim+.1025, 0], [.3, .2, .3], FL, mode="sub", rotate=[6, 0, -5])]
    # hair: short fibres lying on the shell, running from pole to pole
    hair = []
    n = 420 if v == 1 else 260
    for i in range(n):
        y = 1-2*(i+.5)/n; y = y*.86-.08
        a = i*2.39996+u.uniform(-.2, .2); r = math.sqrt(1-y*y)
        p = (R*r*cos(a), cy+ry*y, R*r*sin(a))
        t = (-y*cos(a), r, -y*sin(a)); s = u.uniform(-.25, .25); side = (-sin(a), 0, cos(a))
        t = [t[j]+s*side[j] for j in range(3)]
        l = u.uniform(.005, .009)
        nrm = (r*cos(a), y, r*sin(a))
        A = [p[j]-t[j]*l-nrm[j]*.0016 for j in range(3)]; B = [p[j]+t[j]*l+nrm[j]*(.0025 if v == 2 else .0002) for j in range(3)]
        if max(A[1], B[1]) > rim-.012 or min(A[1], B[1]) < .006: continue
        hair.append(rod(f"hair{i}", A, B, .0016, [HK2, HK3, HK, HK, "#b07c4a"][i % 5]))
    husk += hair
    if v == 2:
        for i in range(34):  # ragged fibres standing at the lip
            a = rd(i*10.6); r = .058
            y = rim-.006+.005*cos(a)-.005*sin(a)
            husk.append(rod(f"lip{i}", [r*cos(a), y-.008, r*sin(a)], [(r+.008)*cos(a+.05), y+u.uniform(-.002, .006), (r+.008)*sin(a+.05)], .0024, HK3))
    # bent straw: stripes as alternating sleeves, a hair proud
    p0, p1, p2 = (-.006, .0165, .0), (.040, .185, 0), (.092, .218, 0)
    straw = []
    def leg(n, a, b, k):
        for i in range(k):
            s = [a[j]+(b[j]-a[j])*i/k for j in range(3)]; e = [a[j]+(b[j]-a[j])*(i+1)/k for j in range(3)]
            straw.append(rod(f"{n}{i}", s, e, .0054 if i % 2 else .0050, "#ef8b2c" if i % 2 else "#fbf6ec", round=0))
    leg("stem", p0, p1, 17); leg("tip", p1, p2, 6)
    straw.append(ball("knee", list(p1), .0112, "#fbf6ec"))
    make(D, v, "Coconut drink: a brown hairy coconut with its top struck off, a thick white rim of flesh, empty inside, a striped bent straw leaning out.",
         "coconut_drink", ["coconut cocktail", "coco drink", "coconut"], [L("Fibre", husk, .95), L("Fruit", flesh, .45), L("Paper", straw, .5)],
         {"Fibre": "fibre", "Fruit": "fruit", "Paper": "paper"}, setting=["market"],
         sockets={"juice": {"for": "juice", "at": [0, .075, 0], "size": .085}})


# ================================================================= cowboy hat
def cowboy_hat(v):
    D = E+"clothing/cowboy_hat"
    FE, FE2, LE, ST = "#9a6238", "#7a4a2a", "#4a2a18", "#c9c4ba"
    A, B = .087, .102   # crown half width, half length at the band
    BW, BL = .178, .200  # brim half width, half length
    t = .007
    hole = lambda c: ell("head_hole", [0, .04, 0], A-.008, B-.008, .16, c, mode="sub")
    if v == 1:  # brim: an elliptical trough across, cut to an oval plan
        a_, b_ = .186, .092
        brim = [grp("sheet", [zell("o", [0, b_, 0], 2*a_, 2*b_, .46, FE), zell("i", [0, b_, 0], 2*(a_-t), 2*(b_-t), .6, FE2, mode="sub"),
                              box("lower", [0, b_-.2-.01, 0], [.6, .4, .6], FE, mode="intersect")]),
                ell("plan", [0, .05, 0], BW, BL, .2, FE2, mode="intersect"), hole(FE2)]
    else:  # brim: flat oval middle, two rolled sides
        R = .064; x0 = .112
        curl = grp("curl", [zell("o", [x0, R, 0], 2*R, 2*R, .42, FE), zell("i", [x0, R, 0], 2*(R-t), 2*(R-t), .6, FE2, mode="sub"),
                            box("quarter", [x0+.1, R-.1-.004, 0], [.2, .2, .6], FE, mode="intersect")], mirror="x")
        mid = box("flat", [0, t/2, 0], [2*x0+.002, t, .46], FE)
        brim = [grp("sheet", [mid, curl]), ell("plan", [0, .06, 0], .172, BL, .2, FE2, mode="intersect"), hole(FE2)]
    crown = [ball("dome", [0, 0, 0], [2*A+.016, .370, 2*B+.018], FE),
             ball("top", [0, .040, 0], [.262, .212, .300], FE, mode="intersect", blend=.012),
             box("under", [0, -.099, 0], [.3, .2, .3], FE, mode="sub")]
    if v == 2:
        crown = [ell("barrel", [0, .060, 0], A+.002, B+.002, .118, FE),
                 ball("cap", [0, .112, 0], [2*A+.004, .064, 2*B+.004], FE, blend=.008)]
    # the cattleman crease: a long dent along the top and two pinches at the front
    crown += [ball("crease", [0, .160, -.004], [.066, .060, .21], FE, mode="sub", blend=.012),
              ball("pinch", [.072, .136, .064], [.058, .082, .100], FE, mode="sub", blend=.014, mirror="x"),
              ball("inside", [0, .0, 0], [2*A-.012, .19, 2*B-.012], FE2, mode="sub")]
    g = .0098 if v == 1 else .0065
    band = [ell("o", [0, .030, 0], A+g, B+g+.001, .024, LE, round=.1), ell("i", [0, .03, 0], A-.004, B-.004, .1, LE, mode="sub")]
    studs = []
    for ang in (25, 55, 125, 155, 205, 335):
        x, z = (A+g+.0004)*cos(rd(ang)), (B+g+.0014)*sin(rd(ang))
        studs.append(ball(f"stud{ang}", [x, .030, z], .011, ST))
    # stitched edge: a groove just inside the brim edge
    brim.append(grp("stitch", [ell("o", [0, .05, 0], (BW if v == 1 else .172)-.008, BL-.008, .3, FE2), ell("i", [0, .05, 0], (BW if v == 1 else .172)-.0105, BL-.0105, .4, FE2, mode="sub")], mode="seam", blend=.0016))
    make(D, v, "Cowboy hat: felt brim curled up at the sides, tall crown with a centre crease and two front pinches, leather band with metal studs, open underneath.",
         "cowboy_hat", ["western hat", "stetson hat", "hat"], [L("Felt", brim+[grp("crown", crown)], .9), L("Leather_band", band, .55), L("Steel", studs, .3, .8)],
         {"Felt": "felt", "Leather_band": "leather", "Steel": "steel"}, hollow=("Felt", "Leather_band"), setting=["home"],
         sockets={"worn": {"fits": "head", "at": [0, .025, 0], "size": .16}})


# ================================================================= chef hat
def chef_hat(v):
    D = E+"clothing/chef_hat"
    W, W2 = "#f4f3ef", "#dcdbd5"
    R = .098
    band = [cyl("band", [0, .052, 0], R, .104, W, round=.04), cyl("bore", [0, .045, 0], R-.007, .12, W2, mode="sub"),
            grp("stitch_lo", [cyl("s", [0, .010, 0], R+.02, .0024, W2), cyl("si", [0, .01, 0], R-.003, .01, W2, mode="sub")], mode="seam", blend=.0022),
            grp("stitch_hi", [cyl("s", [0, .093, 0], R+.02, .0024, W2), cyl("si", [0, .093, 0], R-.003, .01, W2, mode="sub")], mode="seam", blend=.0022),
            box("join", [0, .052, -R], [.0024, .12, .012], W2, mode="seam", blend=.002)]
    u = random.Random(2)
    if v == 1:  # turned puff with pleats cut into it
        puff = [lathe("puff", [0, .180, 0], [[.090, -.082], [.101, -.060], [.122, -.028], [.142, .006], [.150, .032], [.140, .056], [.112, .072], [.070, .080], [.030, .0835], [0, .084]], W),
                grp("pleats", [rod("pleat", [0, -.085, .100], [0, .004, .146], .0085, W2, mode="sub", blend=.010)], at=[0, .180, 0], mode="sub", blend=.009, repeat=rad(18, 0)),
                grp("short", [rod("pleat", [0, -.090, .100], [0, -.040, .120], .006, W2, mode="sub", blend=.006)], at=[0, .180, 0], rotate=[0, 10, 0], mode="sub", blend=.006, repeat=rad(18, 0)),
                rod("fold0", [.02, .268, .02], [.11, .256, .07], .007, W2, mode="sub", blend=.012), rod("fold1", [-.03, .268, -.01], [-.12, .252, .02], .007, W2, mode="sub", blend=.012),
                rod("fold2", [.01, .268, -.04], [.03, .252, -.13], .007, W2, mode="sub", blend=.012)]
    else:  # gathered lobes round a core
        puff = [cyl("throat", [0, .110, 0], R-.001, .024, W, round=.2), ball("core", [0, .150, 0], [.212, .100, .212], W, blend=.02)]
        for i in range(17):
            a = 360*i/17+u.uniform(-4, 4); k = u.uniform(.95, 1.05)
            puff.append(grp(f"gather{i}", [ball("fold", [0, 0, .096*k], [.036, .112, .052], W, rotate=[36, 0, 0])], at=[0, .147+u.uniform(-.004, .004), 0], rotate=[0, a, 0], blend=.003))
        puff += [ball("crown", [.006, .196, -.004], [.286, .112, .286], W, blend=.009), ball("top", [-.006, .216, .004], [.200, .078, .200], W, blend=.024)]
    make(D, v, "Chef hat: a plain stitched white band, open underneath, under a tall puffed crown gathered in pleats.",
         "chef_hat", ["chefs hat", "cook hat", "toque", "hat"], [L("Cotton", band+[grp("top", puff)], .92)], {"Cotton": "cotton"}, hollow=("Cotton",), setting=["home"],
         sockets={"worn": {"fits": "head", "at": [0, .02, 0], "size": .182}})


# ================================================================= eyeglasses
def eyeglasses(v):
    D = E+"clothing/eyeglasses"
    TO, AM, AM2, MT, GL = "#6a3414", "#b06a22", "#c98838", "#d9b866", "#dcecf2"
    u = random.Random(8)
    cx, cy, w, h, z = .0385, .026, .058, .050, .064
    def shape(n, grow, depth, c):
        if v == 1:
            return grp(n, [zell("oval", [0, -.001, 0], w+2*grow, h+2*grow+.002, depth, c), box("browline", [0, -.1+h/2-.003+grow, 0], [.2, .2, .2], c, mode="intersect")], at=[cx, cy, z])
        P = [(-.028, .006), (-.024, .019), (-.010, .023), (.014, .023), (.027, .017), (.029, .002), (.022, -.016), (.008, -.0245), (-.010, -.024), (-.023, -.013)]
        k = 1+grow/.027
        return grp(n, [ext("poly", [(x*k, y*k) for x, y in P], -depth/2, depth/2, c, axis="z")], at=[cx, cy, z])
    rim = [grp("rims", [shape("o", .0045, .0062, TO), {**shape("i", 0, .03, TO), "mode": "sub"}], mirror="x")]
    bridge = [grp("bridge", [zell("o", [0, cy+.0045, z], .030, .022, .0055, TO), zell("i", [0, cy+.001, z], .024, .019, .02, TO, mode="sub"),
                             box("upper", [0, cy+.052, z], [.022, .08, .02], TO, mode="intersect")])]
    end = [box("endpiece", [cx+w/2+.0055, cy+.012, z-.001], [.009, .008, .007], TO, round=.3, mirror="x")]
    # tortoiseshell: amber patches a hair proud of the front
    spots = []
    for i in range(34):
        a = u.uniform(0, 360); rx, ry = w/2+.0022, h/2+.002
        x, y = cx+rx*cos(rd(a)), cy+min(ry*sin(rd(a)), h/2-.001)
        spots.append(ball(f"m{i}", [x, y, z+.0031], [u.uniform(.008, .014), u.uniform(.0026, .004), .0007], [AM, AM, AM2][i % 3], rotate=[0, 0, a+90], mirror="x"))
    temples = []
    X = cx+w/2+.008
    path = [(X, cy+.012, z-.002), (X+.001, cy+.012, z-.030), (X-.001, cy+.010, z-.070), (X-.003, cy+.006, z-.095), (X-.005, cy-.006, z-.113), (X-.007, cy-.0225, z-.128)]
    pts = smooth(path, 3)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        temples.append(rod(f"temple{i}", a, b, .0026 if i < 10 else .0034, AM if i % 4 == 2 else TO, mirror="x"))
    lens = [grp("lens", [shape("l", .001, .0024, GL)], mirror="x")]
    metal = [box("rivet", [cx+w/2+.006, cy+.012, z+.003], [.006, .0032, .002], MT, round=.6, mirror="x"),
             box("hinge", [X, cy+.012, z-.006], [.0062, .0095, .006], MT, round=.2, mirror="x")]
    make(D, v, "Eyeglasses: tortoiseshell rims with a keyhole bridge, clear lenses, gilt rivets and hinges, both temples unfolded and bent down behind.",
         "eyeglasses", ["glasses", "spectacles", "reading glasses"],
         [L("Plastic", rim+bridge+end+spots, .2), L("Plastic_temples", temples, .2), glass("Clear_glass", lens, .82), L("Brass", metal, .25, .9)],
         {"Plastic": "plastic", "Plastic_temples": "plastic", "Clear_glass": "clear_glass", "Brass": "brass"}, setting=["home"],
         parts={"temples": {"layers": ["Plastic_temples"], "joint": "hinge", "pivot": [X, cy+.012, z-.004], "axis": [0, 1, 0]}})


# ================================================================= crystal ball
def crystal_ball(v):
    D = E+"decor/crystal_ball"
    BR, BR2 = "#b8933f", "#7d6026"
    cy, R = .137 if v == 1 else .139, .074
    stand = []
    if v == 1:  # collar on three scrolled legs
        stand += [lathe("collar", [0, .064, 0], [[.040, -.010], [.052, -.007], [.049, -.001], [.055, .005], [.050, .010]], BR),
                  ball("seat", [0, cy, 0], 2*R-.002, BR2, mode="sub"),
                  lathe("boss", [0, .050, 0], [[0, -.010], [.012, -.006], [.010, 0], [.020, .007]], BR)]
        leg = []
        P = smooth([(.042, .062), (.060, .052), (.052, .036), (.044, .022), (.058, .008), (.075, .008), (.076, .019), (.068, .021)], 3)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            r = .0085-.0036*i/len(P)
            leg.append(rod(f"s{i}", [0, a[1], a[0]], [0, b[1], b[0]], r, BR))
        leg += [ball("knee", [0, .052, .060], .016, BR), ball("bead", [0, .061, .056], .010, BR2),
                box("vein", [0, .044, .058], [.003, .03, .02], BR2, mode="sub")]
        for k in range(3):
            stand.append(grp(f"leg{k}", leg, rotate=[0, 120*k, 0]))
        stand.append(grp("brace", [cyl("o", [0, .025, 0], .047, .0055, BR, round=.6), cyl("i", [0, .025, 0], .040, .02, BR, mode="sub")]))
    else:  # turned foot with a petal cup
        stand += [lathe("foot", [0, .011, 0], [[.070, -.011], [.072, -.006], [.064, -.001], [.050, .004], [.052, .011]], BR),
                  lathe("stem", [0, .040, 0], [[.050, -.020], [.028, -.012], [.022, 0], [.030, .010], [.046, .020]], BR),
                  lathe("cup", [0, .072, 0], [[.042, -.013], [.058, -.002], [.064, .012]], BR),
                  ball("seat", [0, cy, 0], 2*R-.002, BR2, mode="sub"),
                  grp("scallop", [ball("cut", [0, .088, .064], [.030, .022, .030], BR2)], mode="sub", repeat=rad(12, 0)),
                  grp("flutes", [ball("cut", [0, .068, .061], [.011, .026, .009], BR2)], rotate=[0, 15, 0], mode="sub", repeat=rad(12, 0)),
                  grp("beads", [ball("b", [0, .011, 0], .009, BR2)], repeat=rad(28, .069)),
                  grp("knops", [ball("b", [0, .040, 0], .008, BR)], repeat=rad(10, .023))]
    orb = [ball("orb", [0, cy, 0], 2*R, "#d6cbf6")]
    make(D, v, "Crystal ball: a clear violet-tinted glass sphere, seated on a carved brass stand.",
         "crystal_ball", ["fortune ball", "magic ball", "orb", "fortune teller ball"],
         [glass("Clear_glass", orb, .55, .04), L("Brass", stand, .3, .85)],
         {"Clear_glass": "clear_glass", "Brass": "brass"}, setting=["home"])


# ================================================================= treasure map
def treasure_map(v):
    D = E+"decor/treasure_map"
    PA, PA2, PA3, INK, SEA, LAND, RED = "#ecd29a", "#d4b176", "#b89258", "#5b3d22", "#6f8d8a", "#b9a35a", "#b3231a"
    u = random.Random(21)
    T = .006
    x0, x1 = (-.158, .150) if v == 1 else (-.130, .196)
    Z = .130
    paper = [box("sheet", [(x0+x1)/2, T/2, 0], [x1-x0, T, 2*Z], PA)]
    # worn edges: bites out of the two long sides
    for i in range(13):
        for s in (1, -1):
            x = x0+.02+i*(x1-x0-.04)/12+u.uniform(-.008, .008)
            paper.append(cyl(f"bite{i}{s}", [x, T/2, s*(Z+u.uniform(.001, .006))], u.uniform(.006, .011), .05, PA3, mode="sub"))
    def roll(n, x, r, tilt=0):
        k = [cyl("tube", [0, 0, 0], r, 2*Z+.006, PA, axis="z", round=.04),
             cyl("lip", [0, 0, 0], r+.0016, 2*Z-.004, PA2, axis="z", round=.04)]
        k.append(box("flap", [0, r*.93, 0], [r*.9, .004, 2*Z-.004], PA, round=.2))
        for s in (1, -1):  # the wound edges seen at both ends
            for j, rr in enumerate((r*.78, r*.52, r*.26)):
                k.append(grp(f"wind{j}{s}", [cyl("o", [0, 0, s*(Z+.003)], rr, .010, PA3, axis="z"), cyl("i", [(j % 2)*.0015, 0, s*(Z+.003)], rr-.0028, .03, PA3, axis="z", mode="sub")], mode="sub"))
        return grp(n, k, at=[x, r+.0016, 0], rotate=[0, tilt, 0])
    if v == 1:
        rolls = [roll("roll_left", x0, .027), roll("roll_right", x1, .018)]
    else:
        rolls = [roll("roll_left", x0, .040), roll("curl_right", x1, .010)]
    paper += rolls
    y = T
    ink = []
    def blob(n, cx, cz, pts, c, h):
        P = [(cx+x, cz+z) for x, z in pts]
        return grp(n, [ext(f"p{i}", q, T-.002, T+h, c, axis="y") for i, q in enumerate(convex_parts(P))])
    # the island, with a darker shore and a sea ring
    isl = [(-.062, -.012), (-.072, -.040), (-.046, -.050), (-.014, -.064), (.006, -.048), (.040, -.058), (.070, -.040), (.054, -.014), (.066, .008), (.062, .036), (.038, .034), (.022, .060), (-.008, .048), (-.034, .060), (-.050, .034), (-.072, .024), (-.052, .006)]
    cx = .012 if v == 1 else .040
    ink.append(blob("shore", cx, -.004, [(x*1.13, z*1.13) for x, z in isl], SEA, .0006))
    ink.append(blob("rim", cx, -.004, [(x*1.04, z*1.04) for x, z in isl], INK, .0012))
    ink.append(blob("land", cx, -.004, isl, LAND, .0018))
    top = T+.0018
    for i, (x, z, r) in enumerate([(-.070, .042, .020), (.072, .040, .016), (.020, -.070, .014)]):
        ink.append(cyl(f"cape{i}", [cx+x*.86, T-.0004, z*.9], r*.7, .0028, LAND, round=.1))
    for i, (x, z, s) in enumerate([(-.012, -.026, 1.0), (.012, -.030, 1.35), (.034, -.020, .9)]):
        ink.append(S("prism", f"peak{i}", [cx+x, top, z], [.024*s, .0022, .024*s], INK, rotate=[0, 180, 0]))
        ink.append(S("prism", f"snow{i}", [cx+x, top+.001, z-.004*s], [.010*s, .0022, .010*s], PA, rotate=[0, 180, 0]))
    for i, (x, z) in enumerate([(-.040, -.006), (-.028, .030), (.040, .022)]):
        ink.append(box(f"trunk{i}", [cx+x, top, z+.006], [.0032, .002, .016], INK))
        for j, a in enumerate((20, 90, 160, 215, 325)):
            ink.append(ball(f"frond{i}{j}", [cx+x+.006*cos(rd(a)), top, z-.003-.006*sin(rd(a))], [.014, .0026, .0042], "#4c6b2f", rotate=[0, a, 0]))
    path = smooth([(cx-.052, .026), (cx-.026, .006), (cx-.002, .026), (cx+.010, .006), (cx+.000, -.008), (cx+.022, -.004), (cx+.030, .012)], 8)
    d = 0; last = path[0]
    for p in path[1:]:
        d += math.dist(p, last); last = p
        if d > .0105:
            d = 0; ink.append(cyl(f"dot{len(ink)}", [p[0], top, p[1]], .0028, .0022, INK))
    for s in (45, -45):
        ink.append(box(f"cross{s}", [cx+.036, top+.0004, .022], [.032, .003, .0064], RED, rotate=[0, s, 0], round=.3))
    # compass rose and waves
    rx = -.092 if v == 1 else -.055
    ink.append(grp("rose_ring", [cyl("o", [rx, T, .078], .023, .0016, INK), cyl("i", [rx, T, .078], .0205, .01, INK, mode="sub")]))
    ink.append(S("polygon", "rose", [rx, T, .078], [.052, .002, .052], INK, points=4, star=.72))
    ink.append(S("polygon", "rose2", [rx, T, .078], [.032, .0028, .032], RED, points=4, star=.6, rotate=[0, 45, 0]))
    ink.append(cyl("rose_eye", [rx, T+.001, .078], .0045, .003, PA))
    for i, (x, z) in enumerate([(-.09, -.07), (-.105, -.02), (-.07, -.10), (.09, -.085), (.105, .075), (.02, .095), (.115, -.01)]):
        if v == 2 and x < -.08: x += .06
        for s in (-1, 1):
            ink.append(grp(f"wave{i}{s}", [cyl("o", [x+s*.0075, T, z], .0085, .0016, SEA), cyl("i", [x+s*.0075, T, z+.0022], .0085, .01, SEA, mode="sub")]))
    ink.append(grp("frame", [box("o", [(x0+x1)/2, T, 0], [x1-x0-.078, .0016, 2*Z-.030], PA3), box("i", [(x0+x1)/2, T, 0], [x1-x0-.084, .01, 2*Z-.036], PA3, mode="sub")]))
    layers = [L("Parchment", paper+ink, .9)]
    mats = {"Parchment": "parchment"}
    make(D, v, "Treasure map: an old parchment sheet lying partly unrolled between its two rolled ends, nicked edges, an island with peaks and palms, a dotted path to a red cross, a compass rose and waves. No writing.",
         "treasure_map", ["pirate map", "old map", "map"], layers, mats, hollow=("Parchment",), setting=["home"])


# ================================================================= boombox
def boombox(v):
    D = E+"tech/boombox"
    SV, SV2, DK, BK, CH, RD = "#b9bcbf", "#8e9297", "#2c2e33", "#17181b", "#dfe2e5", "#c6473d"
    W, H, Dp = .50, .262, .124
    zf = Dp/2
    body, dark, chrome, door, win, handle, aerial, feet = [], [], [], [], [], [], [], []
    y0 = .010
    spx, spy, sr = .165, y0+.092, .076
    if v == 1:
        body += [box("case", [0, y0+H/2, 0], [W, H, Dp], SV, round=.06)]
        body += [zell("spk_well", [spx, spy, zf], 2*sr+.008, 2*sr+.008, .016, SV2, mode="sub", mirror="x")]
    else:
        body += [box("core", [0, y0+H/2+.012, 0], [.33, H-.024, Dp-.012], SV, round=.08),
                 grp("pod", [cyl("drum", [spx, y0+.100, 0], .098, Dp, SV2, axis="z", round=.18), box("flat", [spx, y0-.05, 0], [.3, .1, .3], SV2, mode="sub")], mirror="x"),
                 box("deck_top", [0, y0+H-.040, .002], [W-.05, .080, Dp], SV, round=.2),
                 zell("spk_well", [spx, y0+.100, zf], .160, .160, .016, SV2, mode="sub", mirror="x")]
        spy, sr = y0+.100, .076
    body += [box("part_line", [0, y0+H/2, 0], [W+.02, H+.02, .003], SV2, mode="seam", blend=.0025),
             box("top_panel", [0, y0+H-.066, zf], [.47 if v == 1 else .41, .0035, .02], DK, mode="seam", blend=.0025),
             box("battery", [0, y0+.070, -zf], [.19, .090, .014], SV2, mode="seam", blend=.0026),
             box("vent", [0, y0+.170, -zf], [.20, .0055, .012], DK, mode="sub", repeat=lin(1, 6, 1, 0, .012, 0)),
             box("side_groove", [W/2, y0+.12, 0], [.010, .0045, .08], DK, mode="sub", mirror="x", repeat=lin(1, 8, 1, 0, .015, 0)) if v == 1 else box("nothing", [0, -1, 0], [.001]*3, DK, mode="sub"),
             box("cass_well", [0, y0+.100, zf], [.118, .082, .016], DK, mode="sub")]
    # speakers: surround, cone, dome, then a chrome ring with a spoked guard
    zs = zf-.008
    spk = [zell("back", [0, 0, 0], 2*sr+.002, 2*sr+.002, .006, BK),
           lz("cone", 0, 0, [[.020, .001], [.040, .004], [.062, .008]], DK)]
    spk += [zell("bore", [0, 0, .0095], .100, .100, .008, BK, mode="sub"),
            grp("surround", [zell("o", [0, 0, .006], .122, .122, .006, BK, round=.3), zell("i", [0, 0, .006], .102, .102, .03, BK, mode="sub")]),
            ball("cap", [0, 0, .004], [.042, .042, .016], BK)]
    dark.append(grp("speakers", spk, at=[spx, spy, zs], mirror="x") if False else grp("speakers", [grp("one", spk, at=[spx, spy, zs])], mirror="x"))
    guard = [grp("bezel", [zell("o", [0, 0, 0], 2*sr+.010, 2*sr+.010, .009, CH, round=.35), zell("i", [0, 0, 0], 2*sr-.014, 2*sr-.014, .05, CH, mode="sub")])]
    for r in (.028, .045, .060):
        guard.append(grp(f"ring{int(r*1000)}", [zell("o", [0, 0, .001], 2*r+.0042, 2*r+.0042, .003, SV2), zell("i", [0, 0, .001], 2*r-.0042, 2*r-.0042, .02, SV2, mode="sub")]))
    guard += [box("spoke", [0, 0, .001], [2*sr-.012, .0045, .003], SV2, rotate=[0, 0, a]) for a in (30, 90, 150)]
    guard += [zell("hub", [0, 0, .002], .022, .022, .005, CH, round=.3)]
    chrome.append(grp("guards", [grp("one", guard, at=[spx, spy, zf+.0015])], mirror="x"))
    for a in (45, 135, 225, 315):
        chrome.append(grp(f"screw{a}", [zell("s", [spx+(sr+.012)*cos(rd(a)), spy+(sr+.012)*sin(rd(a)), zf+.001], .008, .008, .004, DK)], mirror="x"))
    # tuner strip with ticks and needle, tweeters beside it
    ty = y0+H-.038
    dark.append(box("tuner", [0, ty, zf+.001], [.300, .040, .008], BK, round=.1))
    chrome += [box("tuner_frame", [0, ty+.022, zf+.002], [.310, .005, .008], CH, round=.5), box("tuner_frame_lo", [0, ty-.022, zf+.002], [.310, .005, .008], CH, round=.5),
               box("tick", [-.008, ty+.008, zf+.0048], [.0025, .009, .002], CH, repeat=lin(27, 1, 1, .0095)),
               box("tick2", [-.008, ty-.007, zf+.0048], [.010, .0028, .002], CH, repeat=lin(15, 1, 1, .0175)),
               box("needle", [.046, ty, zf+.0052], [.0035, .034, .002], RD)]
    tx = .197
    dark.append(grp("tweeters", [zell("t", [tx, ty, zf], .046, .046, .008, BK), ball("td", [tx, ty, zf+.003], [.020, .020, .010], DK)], mirror="x"))
    chrome.append(grp("tweeter_rings", [zell("o", [tx, ty, zf+.002], .056, .056, .007, CH, round=.3), zell("i", [tx, ty, zf+.002], .042, .042, .03, CH, mode="sub")], mirror="x"))
    # cassette door with window and two spools; piano keys under it
    door += [box("lid", [0, y0+.100, zf-.004], [.114, .078, .008], SV, round=.08),
             box("window_well", [0, y0+.108, zf+.002], [.080, .040, .012], BK, mode="sub"),
             box("grip", [0, y0+.072, zf+.001], [.050, .006, .006], DK, mode="sub")]
    win += [box("pane", [0, y0+.108, zf-.001], [.082, .042, .0025], "#b9c9d0")]
    chrome += [grp("spools", [zell("s", [.019, y0+.108, zf-.003], .017, .017, .003, CH), S("polygon", "core", [.019, y0+.108, zf-.001], [.009, .002, .009], BK, points=6, axis="z")], mirror="x")]
    chrome.append(box("tape", [0, y0+.108, zf-.0035], [.038, .007, .002], "#8a5a30"))
    ky = y0+.036
    dark.append(box("key_bed", [0, ky, zf], [.130, .028, .006], DK, round=.05))
    chrome.append(box("key", [0, ky, zf+.006], [.0175, .020, .012], CH, round=.12, repeat=lin(6, 1, 1, .0205)))
    dark.append(box("key_red", [-.0512, ky+.012, zf+.006], [.012, .004, .008], RD))
    # top: knobs and sliders
    top = y0+H
    for i, x in enumerate((-.165, -.125, .125, .165)):
        chrome.append(cyl(f"knob{i}", [x, top+.006, .022], .014, .014, CH, round=.15))
        dark.append(box(f"knobmark{i}", [x, top+.0135, .030], [.003, .002, .010], BK))
    dark.append(box("slot", [0, top, .030], [.13, .004, .006], BK, repeat=lin(1, 1, 2, 0, 0, -.022)))
    chrome.append(box("slider", [-.03, top+.006, .030], [.012, .012, .010], CH, round=.2))
    chrome.append(box("slider2", [.02, top+.006, .008], [.012, .012, .010], CH, round=.2))
    # handle on two posts, aerial
    hx = .200 if v == 1 else .150
    handle += [rod("post", [hx, top-.012, -.030], [hx, top+.052, -.030], .0085, DK, mirror="x", round=0),
               rod("bar", [-hx-.008, top+.052, -.030], [hx+.008, top+.052, -.030], .0115, DK),
               rod("grip", [-.10, top+.052, -.030], [.10, top+.052, -.030], .0135, BK, round=.2)]
    ax = -hx-.020
    aerial += [rod("a0", [ax, top-.006, -.048], [ax, top+.070, -.048], .0052, CH), rod("a1", [ax, top+.066, -.048], [ax, top+.130, -.048], .0046, CH),
               rod("a2", [ax, top+.126, -.048], [ax, top+.185, -.048], .0044, CH), ball("tip", [ax, top+.188, -.048], .013, CH)]
    feet.append(box("foot", [.17, y0/2+.001, .0], [.050, y0+.002, .090], BK, round=.2, mirror="x"))
    make(D, v, "Boombox: a silver portable stereo with two ringed speakers, a tuner strip with a red needle, tweeters, a cassette door, piano keys, knobs, a carrying handle and a telescopic aerial.",
         "boombox", ["ghetto blaster", "cassette player", "portable stereo", "radio"],
         [L("Plastic", body+feet, .38, .35), L("Plastic_dark", dark, .55), L("Steel", chrome, .25, .85), L("Plastic_door", door, .3, .3),
          glass("Plastic_window", win, .6), L("Plastic_handle", handle, .4), L("Steel_aerial", aerial, .2, .9)],
         {"Plastic": "plastic", "Plastic_dark": "plastic", "Steel": "steel", "Plastic_door": "plastic", "Plastic_window": "plastic", "Plastic_handle": "plastic", "Steel_aerial": "steel"},
         hollow=("Plastic",), setting=["home"],
         parts={"door": {"layers": ["Plastic_door", "Plastic_window"], "joint": "hinge", "pivot": [0, y0+.062, zf-.004], "axis": [1, 0, 0]},
                "handle": {"layers": ["Plastic_handle"], "joint": "hinge", "pivot": [0, top-.006, -.030], "axis": [1, 0, 0]},
                "aerial": {"layers": ["Steel_aerial"], "joint": "hinge", "pivot": [ax, top, -.048], "axis": [0, 0, 1]}})


# ================================================================= record player
def record_player(v):
    D = E+"tech/record_player"
    WD, WD2, BG, MT, MT2, BK, RD = "#7b4a27", "#54301a", "#c9ad82", "#c6c9cc", "#7f8388", "#141416", "#cc4434"
    W, Dp = .450, .355
    px = -.040
    wood, top_, metal, platter, record, arm, rubber = [], [], [], [], [], [], []
    if v == 1:
        h0, h1 = .022, .088
        wood += [box("plinth", [0, (h0+h1)/2, 0], [W, h1-h0, Dp], WD, round=.12),
                 box("shadow", [0, .044, 0], [W+.02, .0045, Dp+.02], WD2, mode="seam", blend=.0035),
                 box("deck_recess", [0, h1, 0], [W-.026, .006, Dp-.026], WD2, mode="sub")]
        top_ += [box("deck", [0, h1-.004, 0], [W-.030, .006, Dp-.030], BG, round=.02)]
    else:
        h0, h1 = .030, .112
        wood += [box("cabinet", [0, (h0+h1)/2, 0], [W, h1-h0, Dp], WD, round=.08),
                 box("grille_well", [-.04, .066, Dp/2], [.30, .052, .016], "#3a2416", mode="sub"),
                 box("slat", [-.04, .066, Dp/2-.007], [.007, .052, .006], WD, round=.3, repeat=lin(21, 1, 1, .014)),
                 box("deck_recess", [0, h1, 0], [W-.036, .008, Dp-.036], WD2, mode="sub")]
        top_ += [box("deck", [0, h1-.005, 0], [W-.040, .007, Dp-.040], "#2b2a29", round=.02)]
        for x in (.150, .195):
            metal.append(zell(f"front_knob{int(x*1000)}", [x, .068, Dp/2+.006], .028, .028, .014, MT, round=.15))
    deck = h1-.001
    rubber += [cyl("foot", [W/2-.045, h0/2, Dp/2-.045], .024, h0+.004, BK, round=.25, mirror="xz")]
    metal += [cyl("foot_ring", [W/2-.045, h0-.003, Dp/2-.045], .027, .006, MT2, round=.2, mirror="xz")]
    PR = .150
    platter += [cyl("disc", [px, deck+.010, 0], PR, .022, MT, round=.06),
                grp("strobe", [ball("dot", [0, deck+.008, 0], .0068, MT2)], at=[px, 0, 0], repeat=rad(84, PR)),
                cyl("spindle", [px, deck+.034, 0], .0045, .022, MT, round=.4)]
    ry = deck+.0235
    record += [cyl("vinyl", [px, ry, 0], .144, .0052, BK, round=.3)]
    for r in (.066, .080, .086, .100, .116, .122, .136):
        record.append(grp(f"groove{int(r*1000)}", [cyl("o", [px, ry, 0], r+.0014, .02, "#2b2b30"), cyl("i", [px, ry, 0], r, .03, "#2b2b30", mode="sub")], mode="seam", blend=.0012))
    record += [cyl("label", [px, ry+.0022, 0], .048, .0022, RD), cyl("label_ring", [px, ry+.0027, 0], .012, .002, "#e9d9b0"), cyl("hole", [px, ry, 0], .0046, .05, BK, mode="sub")]
    # tone arm: gimbal, S-less bent tube, headshell, counterweight, rest
    ax, az = .165, -.090
    metal += [cyl("arm_base", [ax, deck+.006, az], .036, .014, MT2, round=.15), cyl("arm_post", [ax, deck+.028, az], .013, .040, MT, round=.1)]
    ay = deck+.050
    arm += [cyl("gimbal", [ax, ay, az], .018, .018, BK, round=.3),
            rod("tube1", [ax, ay, az], [ax-.004, ay, az+.090], .0058, MT),
            rod("tube2", [ax-.004, ay, az+.090], [ax-.062, ay-.006, az+.150], .0058, MT),
            box("headshell", [ax-.072, ay-.008, az+.160], [.022, .011, .040], BK, rotate=[0, -45, 0], round=.2),
            box("cartridge", [ax-.072, ay-.017, az+.160], [.014, .012, .022], RD, rotate=[0, -45, 0], round=.2),
            rod("stylus", [ax-.076, ay-.018, az+.164], [ax-.077, ry+.002, az+.165], .0035, MT),
            rod("stub", [ax, ay, az], [ax+.002, ay, az-.058], .0068, MT),
            cyl("weight", [ax+.0018, ay, az-.048], .0185, .030, MT2, axis="z", round=.15),
            box("lift", [ax-.018, ay+.012, az+.082], [.030, .005, .005], BK)]
    metal += [cyl("rest_post", [ax+.022, deck+.020, az+.085], .0055, .042, MT2), box("rest_cup", [ax+.012, deck+.040, az+.085], [.026, .007, .012], BK, round=.2)]
    # controls
    metal += [cyl("speed", [-.180, deck+.005, .135], .019, .012, MT, round=.15), cyl("speed2", [-.135, deck+.003, .145], .010, .008, MT2, round=.2),
              box("slider_plate", [.180, deck+.001, .080], [.030, .005, .120], MT, round=.1), box("slot", [.180, deck+.003, .080], [.0045, .012, .095], BK, mode="sub"),
              box("slider", [.180, deck+.008, .062], [.022, .012, .014], BK, round=.2), cyl("button", [.150, deck+.004, .145], .012, .010, MT, round=.2)]
    top_ += [box("speed_mark", [-.180, deck, .105], [.004, .002, .014], BK)]
    make(D, v, "Record player: a wooden plinth on rubber feet, a metal platter with strobe dots, a grooved black record with a red label, and a tone arm with counterweight and rest.",
         "record_player", ["turntable", "vinyl player", "gramophone"],
         [L("Wood", wood, .45), L("Plywood_deck", top_, .7), L("Steel", metal, .28, .85), L("Aluminium_platter", platter, .3, .85), L("Plastic_record", record, .22),
          L("Aluminium_arm", arm, .25, .85), L("Rubber_feet", rubber, .8)],
         {"Wood": "lumber", "Plywood_deck": "plywood", "Steel": "steel", "Aluminium_platter": "aluminium", "Plastic_record": "plastic", "Aluminium_arm": "aluminium", "Rubber_feet": "rubber"},
         hollow=("Wood", "Aluminium_platter"), setting=["home"],
         parts={"platter": {"layers": ["Aluminium_platter"], "joint": "spin", "pivot": [px, deck, 0], "axis": [0, 1, 0]},
                "record": {"layers": ["Plastic_record"], "joint": "loose", "on": "platter"},
                "arm": {"layers": ["Aluminium_arm"], "joint": "hinge", "pivot": [ax, ay, az], "axis": [0, 1, 0]}})


# ================================================================= snow globe
def snow_globe(v):
    D = E+"decor/snow_globe"
    WD, WD2, SN, LOG, RF, FIR, GL = "#6e3b1f", "#4c2712", "#f3f6fb", "#9a5a2c", "#e9eef6", "#2f6a43", "#d7eaf4"
    cy, R = .086, .050
    if v == 2:
        foot = [lathe("foot", [0, .021, 0], [[.050, -.021], [.053, -.015], [.051, -.007], [.043, -.003], [.040, .006], [.046, .012], [.043, .021]], WD),
                grp("line", [cyl("o", [0, .0075, 0], .08, .0022, WD2), cyl("i", [0, .0075, 0], .046, .01, WD2, mode="sub")], mode="seam", blend=.0016)]
    else:
        foot = [S("polygon", "base", [0, .006, 0], [.108, .012, .108], WD2, points=8, round=.15),
                S("polygon", "mid", [0, .021, 0], [.094, .020, .094], WD, points=8, round=.1),
                cyl("neck", [0, .037, 0], .042, .014, WD2, round=.3),
                box("panel", [0, .021, .044], [.022, .010, .006], WD2, mode="sub")]
    g = .040  # floor of the scene
    snow = [lathe("mound", [0, g+.003, 0], [[.030, -.008], [.040, -.002], [.038, .004], [.024, .008], [0, .009]], SN)]
    if v == 2:
        snow += [ball("drift", [.018, g+.010, .016], [.026, .008, .022], SN, blend=.004), ball("drift2", [-.022, g+.010, -.008], [.028, .009, .026], SN, blend=.004)]
    s = g+.010
    hw, hd, wh, ap = .0165, .0140, .022, .037
    hx = .002
    house = [grp("walls", [ext("shell", [(-hw, -.002), (hw, -.002), (hw, wh), (0, ap-.002), (-hw, wh)], -hd, hd, LOG, axis="z"),
                           box("log", [0, .0045, 0], [.06, .0011, .06], WD2, mode="seam", blend=.0008, repeat=lin(1, 4, 1, 0, .0052, 0))], at=[hx, s, 0]),
             box("door", [hx-.006, s+.0065, hd], [.0085, .014, .003], "#3f5d3a", round=.1),
             box("win", [hx+.0078, s+.010, hd], [.0085, .0085, .003], "#ffd469", round=.1),
             box("win_bar", [hx+.0078, s+.010, hd+.001], [.0012, .0088, .002], WD2), box("win_bar2", [hx+.0078, s+.010, hd+.001], [.0088, .0012, .002], WD2),
             box("win_side", [hx+hw, s+.011, 0], [.003, .008, .009], "#ffd469"), box("win_side2", [hx-hw, s+.011, 0], [.003, .008, .009], "#ffd469"),
             box("win_attic", [hx, s+.026, hd], [.007, .007, .003], "#ffd469"),
             box("chimney", [hx+.008, s+.036, -.004], [.007, .016, .007], "#a44a33")]
    ang = math.degrees(math.atan2(ap-wh, hw)); sl = math.hypot(hw, ap-wh)+.005
    nx, ny = sin(rd(ang)), cos(rd(ang))
    mid = ((hw+.005*cos(rd(ang)))/2, (ap+wh-.005*sin(rd(ang)))/2)
    roof = grp("roof", [grp("one", [box("slab", [mid[0]+nx*.001, s+mid[1]+ny*.001, 0], [sl+.002, .0045, 2*hd+.008], RF, rotate=[0, 0, -ang], round=.4)], mirror="x")], at=[hx, 0, 0])
    snow += [roof, ball("cap", [hx+.008, s+.045, -.004], [.009, .005, .009], SN)]
    tree = []
    def fir(n, x, z, h):
        tree.append(cyl(n+"trunk", [x, s+.003, z], .0028, .012, WD2))
        k = 4
        for i in range(k):
            r = h*.30*(1-i/(k+.6)); y = s+.006+i*h*.19
            tree.append(lathe(f"{n}tier{i}", [x, y+h*.13, z], [[r*.6, -h*.14], [r, -h*.11], [r*.45, h*.02], [0, h*.14]], FIR if i % 2 == 0 else "#3a7a50"))
            snow.append(lathe(f"{n}cap{i}", [x, y+h*.215, z], [[r*.50, -h*.055], [r*.2, -h*.01], [0, h*.05]], SN))
    fir("fa", -.0285, -.004, .042); fir("fb", .030, -.010, .048)
    if v == 2: fir("fc", -.015, -.026, .034)
    flakes = []
    orb = [ball("orb", [0, cy, 0], 2*R, GL), box("seat", [0, g-.1-.002, 0], [.3, .2, .3], GL, mode="sub")]
    if v == 2:
        orb += [ball("inner", [0, cy, 0], 2*R-.005, GL, mode="sub"), cyl("view", [0, cy, R], .044, R*2, "#ffffff", axis="z", mode="sub")]
    ring_ = [grp("lip", [cyl("o", [0, .0425, 0], .0435 if v == 2 else .042, .007, WD2, round=.4), cyl("i", [0, .0425, 0], .0385, .03, WD2, mode="sub")])]
    make(D, v, "Snow globe: a clear glass ball on a turned wooden foot, inside it a log cabin with a snowy roof and chimney between snow-capped firs on a mound of snow.",
         "snow_globe", ["snowglobe", "winter globe", "christmas globe"],
         [L("Wood", foot+ring_, .35), glass("Clear_glass", orb, .88, .03), L("Plastic_snow", snow, .9), L("Plastic", house, .6), L("Plastic_trees", tree, .7)],
         {"Wood": "lumber", "Clear_glass": "clear_glass", "Plastic_snow": "plastic", "Plastic": "plastic", "Plastic_trees": "plastic"},
         hollow=("Clear_glass",), setting=["home"],
         sockets={"water": {"for": "water", "at": [0, cy+.030, 0], "size": .08}})


# ================================================================= rubber duck
def rubber_duck(v):
    D = E+"toys/rubber_duck"
    Y, Y2, OR, OR2, BK = "#ffd21c", "#e8b80c", "#f57c14", "#c9560a", "#17120e"
    if v == 1:
        body = [ball("belly", [0, .026, -.004], [.064, .052, .074], Y),
                ball("breast", [0, .028, .014], [.052, .046, .046], Y, blend=.012),
                ball("rear", [0, .030, -.028], [.046, .038, .040], Y, blend=.012),
                rod("tail", [0, .032, -.033], [0, .050, -.0455], .008, Y, blend=.014),
                ball("head", [0, .062, .014], [.047, .046, .047], Y, blend=.006),
                ball("cheek", [0, .056, .021], [.042, .032, .036], Y, blend=.008)]
    else:
        body = [lz("hull", 0, .025, [[.006, -.047], [.017, -.040], [.027, -.026], [.0325, -.006], [.0315, .012], [.026, .027], [.015, .036], [0, .040]], Y, sy=.86),
                rod("tail", [0, .030, -.036], [0, .051, -.0455], .0075, Y, blend=.016),
                lathe("head", [0, .062, .015], [[0, -.024], [.017, -.019], [.0235, -.005], [.0235, .006], [.017, .018], [.006, .0235], [0, .0238]], Y, blend=.006),
                rod("tuft", [0, .083, .013], [0, .090, .006], .0028, Y, blend=.006)]
    body.append(box("flat", [0, -.047, 0], [.2, .1, .2], Y2, mode="sub"))
    # wings: a raised drop on each side ending in three feather points
    wing = [ball("pad", [.0285, .031, -.004], [.012, .026, .036], Y, rotate=[-10, -6, 0])]
    for i, (yy, zz, l) in enumerate([(.038, -.020, .022), (.031, -.023, .020), (.024, -.020, .017)]):
        wing.append(rod(f"feather{i}", [.029, yy-.002, zz+.010], [.026-.001*i, yy+.006, zz-.008], .0042, Y))
    body.append(grp("wings", [grp("wing", wing, blend=.0015)], mirror="x"))
    body.append(grp("wing_line", [ball("o", [.031, .029, -.006], [.020, .021, .031], Y2, rotate=[-10, -6, 0])], mode="seam", blend=.0012, mirror="x"))
    # beak: two flat lips, orange, proud of the face
    body += [ball("upper", [0, .0575, .040], [.031, .0105, .025], OR, rotate=[-6, 0, 0]),
             ball("upper_ridge", [0, .061, .0365], [.018, .009, .016], OR, blend=.004),
             ball("lower", [0, .0515, .038], [.024, .0075, .019], OR2, rotate=[10, 0, 0]),
             ball("nostril", [.0045, .0645, .043], [.0028, .002, .004], OR2, mirror="x")]
    ex, ey, ez = .0128, .069, .0335
    body += [ball("eye", [ex, ey, ez], [.0095, .0112, .0078], BK, mirror="x"),
             ball("glint", [ex+.0012, ey+.0026, ez+.0036], .0028, "#ffffff", mirror="x")]
    make(D, v, "Rubber duck: one hollow squeaky-toy body, flat underneath, upturned tail, round head, an orange beak of two lips, black eyes with a glint, raised feathered wings.",
         "rubber_duck", ["rubber ducky", "bath duck", "duck toy"], [L("Rubber", body, .28)], {"Rubber": "rubber"}, hollow=("Rubber",),
         depicts="duck", setting=["home"],
         sockets={"head": {"takes": "head", "at": [0, .082, .012], "size": .045}})


DIRS = {"gingerbread_house": F, "caramel_apple": F, "coconut_drink": F, "cowboy_hat": E+"clothing/", "chef_hat": E+"clothing/", "eyeglasses": E+"clothing/",
        "crystal_ball": E+"decor/", "treasure_map": E+"decor/", "snow_globe": E+"decor/", "boombox": E+"tech/", "record_player": E+"tech/", "rubber_duck": E+"toys/"}
if __name__ == "__main__":
    for a in sys.argv[1:]:
        name, _, v = a.partition(":")
        for n in [int(v)] if v else [1, 2]:
            globals()[name](n)
