"""Grow sheet 21, rows 1 and 2: festive things; repair of chicken wings and nuggets."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_20c import plate, at_
from sdfkit import almond
from he16 import up
OUT.clear()


def along(d):
    """rotate that turns +y along the direction d."""
    l = math.sqrt(sum(q*q for q in d))
    return [round(math.degrees(math.asin(d[2]/l)), 3), 0, round(math.degrees(math.atan2(-d[0], d[1])), 3)]


def seg(n, a, b, w, t, c, **k):
    """Flat band from a to b: w wide, t thick."""
    d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(q*q for q in d))
    return box(n, P(*[(p+q)/2 for p, q in zip(a, b)]), P(w, l+t, t), c, rotate=along(d), **k)


def star(n, R, r, z0, z1, c, soft=0, **k):
    kids = []
    for i in range(5):
        a = 90+72*i
        pts = [(0, 0), (r*cs(a-36), r*sn(a-36)), (R*cs(a), R*sn(a)), (r*cs(a+36), r*sn(a+36))]
        kids.append(poly(f"ray{i}", [tuple(P(*p)) for p in pts], z0, z1, c, soft=soft))
    return grp(n, kids, **k)


@piece("cornucopia")
def cornucopia():
    # horn of plenty 50 cm long, mouth 26 cm, tip curled up at the back left, harvest spilling to the front right
    W, D, IN = "#b9854a", "#94622f", "#4e3018"
    path = [(.02, .135, -.03, .135), (-.10, .115, -.06, .095), (-.20, .14, -.07, .055), (-.245, .24, -.07, .028), (-.215, .33, -.07, .014)]
    m = (.8, 0, .6)
    horn_ = spl("horn", [[x, y, z, r] for x, y, z, r in path], W)
    hollow = spl("hollow", [[.09, .14, 0, .128], [.02, .135, -.03, .115], [-.09, .118, -.058, .072], [-.17, .128, -.068, .025]], IN, mode="sub")
    front = bx("trim", .065, .4, -.1, .4, -.3, .3, IN, mode="sub")
    body = grp("cone", [horn_, front, hollow])
    bands = [torus("lipring", (.058, .137, -.022), .122, .017, D, rotate=along((1, .1, .3)))]
    for i, (p, q) in enumerate(zip(path, path[1:])):
        for j, f in enumerate((0, .33, .67) if i < 3 else (0, .5)):
            if i == 0 and f == 0: continue
            m_ = [p[k]+(q[k]-p[k])*f for k in range(4)]
            d_ = [q[k]-p[k] for k in range(3)]
            bands.append(torus(f"band{i}_{j}", m_[:3], m_[3]-.0055, .0095, D if (i+j) % 2 else "#a9743a", rotate=along(d_)))
    horn_all = grp("hornall", [grp("hornback", [body, *bands], at=[-.02, 0, .03])], at=[.02, 0, -.03], rotate=[0, -28, 0])
    fruit, veg, leaves = [], [], []
    px, pz = .03, .13
    veg.append(grp("pumpkin", [ball("body", [0, 0, 0], [.12, .085, .12], "#e8831f"),
                               grp("cuts", [box("cut", [0, 0, 0], [.004, .1, .15], "#c9661a", rotate=[0, q, 0]) for q in (0, 45, 90, 135)], mode="seam", blend=.008),
                               rod("stem", [0, .035, 0], [.008, .062, 0], .008, "#6e7a30", round_=.5)], at=[px, .043, pz]))
    for n, at, d, c in [("orange", (.095, .112, .02), .088, "#f29a1f"), ("apple1", (.155, .075, .06), .078, "#c4342b"), ("apple2", (.205, .045, .095), .082, "#b92c2a"),
                        ("orange2", (.075, .085, .045), .08, "#f2a82a"), ("apple3", (.08, .065, -.015), .082, "#c4342b"), ("pear", (.075, .055, .035), .08, "#d9a63a"), ("nut", (.095, .028, .15), .052, "#c98a46"), ("plum", (.09, .175, -.02), .06, "#8a5a2a")]:
        fruit.append(ball(n, at, d, c))
        if n.startswith("apple"): fruit.append(rod(n+"s", [at[0], at[1]+d*.38, at[2]], [at[0]+.008, at[1]+d*.66, at[2]], .005, "#5b3a1e"))
    k = 0
    for x, y, z in [(.135, .025, .14), (.163, .025, .145), (.19, .023, .14), (.148, .024, .17), (.177, .023, .172), (.206, .02, .162), (.163, .022, .195),
                    (.15, .051, .15), (.18, .049, .152), (.166, .047, .175), (.165, .071, .155), (.14, .04, .12), (.155, .04, .105)]:
        fruit.append(ball(f"grape{k}", [x, y, z], .036, "#6b2a5c" if k % 3 else "#7d3a70")); k += 1
    for i, (a, b, r) in enumerate([((.07, .1, .02), (.24, .2, -.05), .03), ((.09, .06, -.02), (.29, .1, -.02), .032)]):
        veg.append(spl(f"corn{i}", [[*a, r*.8], [(a[0]+b[0])/2, (a[1]+b[1])/2+.008, (a[2]+b[2])/2, r], [*b, r*.3]], "#f0c53c"))
        for j, o in enumerate((-.032, .032)):
            leaves.append(spl(f"husk{i}{j}", [[*a, .014], [(a[0]+b[0])/2, (a[1]+b[1])/2+o*.6-.008, (a[2]+b[2])/2+o, .016], [b[0]+.035, b[1]+o*.5, b[2]+o, .004]], "#8ea53e"))
    veg.append(spl("squash", [[.07, .06, .08, .03], [.11, .085, .08, .024], [.14, .115, .065, .012]], "#a9b84a"))
    for i, (x, z, a, c) in enumerate([(-.04, .12, 200, "#d9a21f"), (-.01, .17, 250, "#c4561f"), (.09, .185, 275, "#d9741f"), (.23, .13, 345, "#c4561f"), (.26, .07, 15, "#d9a21f"), (.25, .02, 40, "#a8782a")]):
        leaf = [box("blade", [.035, 0, 0], [.07, .012, .048], c, round=.6), box("lobe", [.04, 0, 0], [.038, .011, .038], c, rotate=[0, 45, 0]), rod("vein", [-.01, .002, 0], [.06, .006, 0], .005, "#8a5a1e")]
        leaves.append(at_(f"leaf{i}", leaf, x, .007, z, -a))
        leaves.append(rod(f"stalk{i}", [x, .008, z], [(x+.09)/2, .03, (z+.08)/2], .006, "#8a5a1e"))
    return "Cornucopia: wicker horn with pumpkin, apples, orange, corn, grapes and autumn leaves", [
        layer("Wicker", "wicker", [horn_all], hollow=True), layer("Fruit", "fruit", fruit, rough=.35), layer("Vegetable", "vegetable", veg, rough=.55), layer("Leaf", "leaf", leaves)], {"mount": "surface"}


@piece("pilgrim_hat")
def pilgrim_hat():
    # brim 36 cm, crown 17 cm: tall tapered crown, flat brim, wide band with a square brass buckle
    F, B, G = "#6b4e3a", "#93654a", "#e2b84c"
    hat = grp("hat", [lathe("brim", [0, 0, 0], [[.17, 0], [.18, .006], [.172, .014], [.11, .017]], F),
                      lathe("crown", [0, 0, 0], [[.108, .006], [.102, .05], [.085, .165], [.08, .178], [.066, .185], [.003, .188]], F, blend=.006),
                      lathe("inside", [0, 0, 0], [[.092, -.01], [.09, .05], [.073, .165], [.003, .17]], "#4a362a", mode="sub"),
                      torus("stitch", [0, .0145, 0], .165, .0035, "#7d5e48")])
    band = [grp("band", [lathe("b", [0, 0, 0], [[.1085, .018], [.108, .024], [.101, .06]], B), lathe("in", [0, 0, 0], [[.1, .0], [.09, .08]], B, mode="sub")])]
    buckle = [grp("buckle", [bx("o", -.032, .032, -.028, .028, -.006, .006, G, round=.25), bx("i", -.02, .02, -.017, .017, -.02, .02, G, mode="sub")], at=[0, .04, .1085], rotate=[-9, 0, 0]),
              rod("pin", [0, .04, .112], [.03, .04, .113], .0036, G, round_=1)]
    return "Pilgrim hat: tall felt crown, flat round brim, band and square buckle", [layer("Felt", "felt", [hat], hollow=True), layer("Leather", "leather", band), layer("Brass", "brass", buckle)], {
        "mount": "surface", "sockets": {"worn": {"fits": "head", "at": [0, .02, 0], "size": .185}}}


@piece("fireworks")
def fireworks():
    # five unlit rockets on sticks, 75 cm, fanned out from the bottom
    paper, wood, caps, fuse = [], [], [], []
    for i, (x, a, L, bc, sc, cc) in enumerate([(-.04, 14, .46, "#c9302c", "#f0b429", "#8c3fb0"), (-.02, 5, .56, "#1f8a96", "#f0c93a", "#f0b429"), (0, -6, .63, "#cc332c", "#f2a93b", "#d8332c"),
                                               (.02, -18, .54, "#c9302c", "#2a8fb5", "#2470b8"), (.04, -31, .44, "#cc332c", "#f0d9a0", "#2470b8")]):
        z = (i % 2)*.008
        turn = lambda n, s: grp(n, s, at=[x, .012, z], rotate=[0, 0, a])
        wood.append(turn(f"stick{i}", [rod("s", [0, 0, 0], [0, L-.08, 0], .0072, "#d2a564", round_=.4)]))
        zt = .02
        tube = [cyl("tube", [0, L-.075, zt], .029, .15, bc, round=.1)]
        tube += [grp("stripes", [ring("r", -.011, .011, .0315, .026, sc, rotate=[0, 0, 24])], at=[0, L-.125, zt])]
        tube[-1]["children"][0]["repeat"] = lin(1, 3, 1, 0, .045, 0)
        paper.append(turn(f"tube{i}", tube))
        caps.append(turn(f"cap{i}", [lathe("cone", [0, L-.002, zt], [[.04, 0], [.038, .008], [.003, .085]], cc)]))
        wood.append(turn(f"tie{i}", [bx("t", -.008, .008, L-.13, L-.09, 0, .018, "#d2a564")]))
        fuse.append(turn(f"fuse{i}", [bent("f", [(0, L-.148, zt), (.004, L-.18, zt+.004), (.03, L-.2, zt+.008), (.034, L-.23, zt+.008)], .0045, "#e8ddc4", f=.012, seg=3)]))
    return "Five unlit fireworks rockets on sticks with striped tubes, cone tips and fuses", [
        layer("Cardboard", "cardboard", paper, rough=.45, finish="printed"), layer("Plastic", "plastic", caps), layer("Wood", "lumber", wood), layer("Rope", "rope", fuse)]


@piece("new_years_ball")
def new_years_ball():
    # the Times Square ball, 3.6 m, on its pole and foot: 5.9 m in all
    R, cy = 1.8, 3.6
    def cuts(n):
        lat = grp(n+"lat", [bx("h", -2.5, 2.5, -.02, .02, -2.5, 2.5, "#8d9aab")], mode="seam", blend=.09, repeat=lin(1, 7, 1, 0, .45, 0))
        lon = grp(n+"lon", [box("v", [0, 0, 0], [.04, 4.2, 5], "#8d9aab", rotate=[0, q, 0]) for q in range(0, 180, 20)], mode="seam", blend=.09)
        return [lat, lon]
    shades = ["#dfe6f2", "#c6d4ee", "#eee4f2", "#cfe8ee", "#f2f0e8", "#d8d0ee", "#c6d4ee", "#e8eef6"]
    bands = []
    ys = [-R]+[-1.35+.45*i for i in range(7)]+[R]
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        h = [a+(b-a)*t for t in (0, .25, .5, .75, 1)]
        bands.append(lathe(f"band{i}", [0, 0, 0], [[max(.02, math.sqrt(max(R*R-q*q, 0))), round(q, 4)] for q in h], shades[i]))
    ball_ = grp("ball", bands+cuts("c"), at=[0, cy, 0])
    cap = [lathe("collar", [0, cy+R-.08, 0], [[.45, 0], [.43, .3], [.34, .36]], "#d4ab4a"), torus("lip", [0, cy+R+.27, 0], .42, .05, "#e6c263"),
           torus("loop", [0, cy+R+.5, 0], .18, .055, "#d4ab4a", axis="z")]
    pole = [lathe("foot", [0, 0, 0], [[1.0, 0], [1.0, .14], [.9, .2], [.3, .28], [.17, .36]], "#6f747c"), cyl("pole", [0, 1.1, 0], .13, 1.6, "#8d9299"),
            torus("col", [0, 1.75, 0], .19, .06, "#d4ab4a"), lathe("cup", [0, 0, 0], [[.14, 1.68], [.42, 1.86], [.5, 1.98]], "#8d9299")]
    return "New Year's ball: great faceted crystal ball with a gold cap, on its pole", [layer("Crystal", "crystal", [ball_], rough=.12, metal=.35, hollow=True), layer("Gold", "gold", cap), layer("Steel", "steel", pole, finish="painted", hollow=True)]


@piece("party_glasses")
def party_glasses():
    # novelty star glasses 21 cm wide, temples back, glittering dots, two little star sprigs
    PK, BL, LP = "#f2a6cf", "#8fd0ee", "#c9a4ee"
    R, r, cx, cy = .054, .028, .055, .044
    frame, lens, dots = [], [], []
    for s in (-1, 1):
        f = grp("f", [star("o", R, r, -.005, .005, PK), star("i", R*.68, r*.7, -.02, .02, PK, mode="sub")])
        frame.append(grp(f"star{s}", [f], at=[s*cx, cy, 0]))
        lens.append(grp(f"lens{s}", [star("l", R*.72, r*.74, -.0018, .0018, "#3c3350")], at=[s*cx, cy, 0]))
        for i in range(5):
            for j, (q, a) in enumerate([(R*.86, 90+72*i), ((r*.86), 126+72*i), (R*.6, 90+72*i+17), (R*.6, 90+72*i-17)]):
                dots.append(ball(f"d{s}{i}{j}", [s*cx+q*cs(a), cy+q*sn(a), .005], .0065, ["#fff0a8", BL, "#ffffff", LP][(i+j) % 4]))
        ex = s*(cx+R*.62)
        frame.append(bent(f"temple{s}", [(s*(cx+.028), cy+.01, 0), (s*(cx+R+.004), cy+.014, -.004), (s*(cx+R+.008), cy+.012, -.11), (s*(cx+R+.004), cy-.022, -.14)], .0036, LP, f=.014))
        for j, (dx, dy, c) in enumerate([(.028, .072, BL), (.047, .058, "#fff0a8")]):
            a, b = (s*(cx+.012), cy+.014, -.002), (s*(cx+dx), cy+dy, -.002)
            frame.append(rod(f"sprig{s}{j}", a, b, .0028, c))
            dots.append(grp(f"spark{s}{j}", [star("s", .012, .0055, -.004, .004, c)], at=list(b)))
    frame.append(bent("bridge", [(-.028, cy+.012, 0), (0, cy+.027, .002), (.028, cy+.012, 0)], .0048, PK, f=.02))
    return "Party glasses with star-shaped frames, sparkles and star sprigs", [layer("Plastic", "plastic", frame, rough=.25), layer("Plastic_lens", "plastic", lens, rough=.08), layer("Plastic_glitter", "plastic", dots, rough=.15, metal=.4)], {"mount": "surface"}


@piece("dragon_dance_dragon")
def dragon_dance_dragon():
    # dance dragon 6 m long carried on five poles; head 1.3 m at the left, turned a little to the front
    RED, GO, TE, WH, DK = "#d8342a", "#f2bd2c", "#1fa3a8", "#f6f1e4", "#7a1c18"
    pts = [(-1.5, 1.95, .1, .27), (-.8, 1.55, 0, .3), (-.05, 1.95, -.1, .29), (.75, 1.45, .06, .27), (1.55, 1.85, .05, .23), (2.3, 1.5, -.05, .17), (2.85, 1.85, -.05, .07)]
    body = [spl("body", [[x, y, z, r] for x, y, z, r in pts], RED)]
    belly = [spl("belly", [[x, y-r*.3, z, r*.8] for x, y, z, r in pts], GO)]
    fins, poles, hoops = [], [], []
    def on(t):
        i = min(int(t), len(pts)-2); f = t-i
        return [pts[i][j]*(1-f)+pts[i+1][j]*f for j in range(4)], [pts[i+1][j]-pts[i][j] for j in range(3)]
    for k in range(17):
        p, d = on(.2+k*.33)
        x, y, z, r = p
        h = r*.95
        col = [GO, TE, GO, "#f07c28"][k % 4]
        fins.append(grp(f"fin{k}", [poly("p", [(-.13, 0), (.15, 0), (.14, h*.75)], -.035, .035, col, soft=.02)], at=P(x, y+r*.82, z), rotate=[0, 0, round(math.degrees(math.atan2(d[1], d[0])), 2)]))
    for k in range(11):
        p, d = on(.35+k*.5)
        hoops.append(torus(f"scale{k}", p[:3], p[3]-.004, .028, GO, rotate=along(d)))
    for k, t in enumerate((.6, 1.7, 2.8, 3.9, 5.1)):
        p, _ = on(t)
        poles.append(rod(f"pole{k}", [p[0], 0, p[2]], [p[0], p[1]-p[3]*.6, p[2]], .035, "#c28a4a", round_=.3))
        poles.append(cyl(f"grip{k}", [p[0], .75, p[2]], .045, .3, RED, round=.3))
    tail = [grp(f"tail{i}", [poly("p", [(0, -.07), (.45, 0), (0, .07)], -.03, .03, c, soft=.025)], at=[2.8, 1.83, -.05], rotate=[0, 0, a]) for i, (a, c) in enumerate([(62, GO), (30, RED), (-2, TE)])]
    # head, built facing -x
    head = [ball("skull", [0, .08, 0], [.66, .54, .6], RED), ball("snout", [-.4, .02, 0], [.62, .3, .42], RED, blend=.1),
            ball("brow", [-.17, .27, 0], [.3, .18, .56], RED, blend=.07), bx("mouthcut", -.9, -.08, -.17, -.06, -.5, .5, DK, mode="sub", round=.2)]
    jaw = [grp("jaw", [spl("j", [[.05, -.1, 0, .17], [-.25, -.31, 0, .13], [-.6, -.36, 0, .085]], RED),
                       bx("top", -.8, -.1, -.31, -.1, -.3, .3, DK, mode="sub", round=.1)])]
    lips = [bent("lipu", [(.0, -.06, .25), (-.35, -.07, .2), (-.68, -.05, .1), (-.71, -.05, 0), (-.68, -.05, -.1), (-.35, -.07, -.2), (0, -.06, -.25)], .033, GO, f=.1),
            bent("lipl", [(-.02, -.17, .2), (-.35, -.3, .14), (-.62, -.31, .07), (-.65, -.31, 0), (-.62, -.31, -.07), (-.35, -.3, -.14), (-.02, -.17, -.2)], .03, GO, f=.1)]
    tongue = [spl("tongue", [[-.1, -.2, 0, .09], [-.35, -.3, 0, .075], [-.55, -.27, 0, .04]], "#e8606a")]
    teeth = []
    for s in (-1, 1):
        for i, (x, z, h) in enumerate([(-.62, .11, .14), (-.5, .15, .07), (-.39, .17, .07), (-.28, .19, .09)]):
            teeth.append(lathe(f"tu{s}{i}", [0, 0, 0], [[.032, 0], [.006, h]], WH) | {"at": [x, -.055, s*z], "rotate": [180, 0, 0]})
            y = -.33+(x+.62)*.34
            teeth.append(lathe(f"tl{s}{i}", [x+.02, y, s*z*.62], [[.028, 0], [.006, h*.75]], WH))
    eyes, pup, deco = [], [], []
    for s in (-1, 1):
        eyes.append(ball(f"eye{s}", [-.26, .2, s*.23], .2, WH))
        pup.append(ball(f"iris{s}", [-.33, .2, s*.265], .1, "#3a2318"))
        deco.append(spl(f"lid{s}", [[-.36, .29, s*.19, .03], [-.24, .36, s*.29, .055], [-.06, .34, s*.33, .02]], TE))
        deco.append(ball(f"nostril{s}", [-.67, .1, s*.09], .15, RED))
        pup.append(ball(f"hole{s}", [-.735, .11, s*.095], .045, DK))
        deco.append(spl(f"antler{s}", [[-.02, .28, s*.15, .06], [.05, .55, s*.22, .048], [.2, .72, s*.25, .03]], "#e8a93a"))
        deco.append(spl(f"tine{s}", [[.04, .5, s*.21, .045], [-.06, .66, s*.25, .028]], "#e8a93a"))
        deco.append(spl(f"whisker{s}", [[-.6, .04, s*.17, .036], [-.78, .2, s*.36, .034], [-.66, .42, s*.48, .03]], RED))
        for i, (a, L, c) in enumerate([(62, .36, GO), (35, .42, TE), (8, .44, GO), (-20, .4, "#f07c28"), (-48, .33, TE)]):
            deco.append(grp(f"mane{s}{i}", [poly("p", [(0, -.1), (L, 0), (0, .1)], -.035, .035, c, soft=.03)], at=[.15+.04*cs(a), .06+.12*sn(a), s*(.22-.02*i % 1)], rotate=[0, -s*16, a]))
        deco.append(spl(f"cheek{s}", [[.02, -.04, s*.28, .07], [.14, -.14, s*.31, .05], [.3, -.14, s*.3, .012]], GO))
    beard = [spl(f"beard{i}", [[x, -.36, z, .065], [x+.06, -.53, z*1.3, .05], [x+.14, -.64, z*1.5, .022]], GO) for i, (x, z) in enumerate([(-.5, 0), (-.34, .08), (-.34, -.08)])]
    pearl = [ball("pearl", [-.2, .4, 0], .13, TE)]
    H = lambda n, s: grp(n, up(s, 1.95), at=[-2.05, 2.2, .22], rotate=[0, 26, -4])
    head_poles = [rod("hp", [-1.7, 0, .12], [-1.7, 1.8, .12], .045, "#c28a4a", round_=.3), cyl("hg", [-1.7, .75, .12], .057, .32, RED, round=.3)]
    return "Dragon dance dragon: horned head with open jaws, wavy scaled body with back fins, tail, carried on poles", [
        layer("Paper", "paper", [H("head", head+jaw+deco)], hollow=True, finish="painted"),
        layer("Cloth", "cloth", body+belly, hollow=True), layer("Cloth_trim", "cloth", hoops+fins+tail),
        layer("Paper_face", "paper", [H("face", eyes+pup+teeth+lips+tongue+pearl)], finish="painted"), layer("Silk", "silk", [H("beard", beard)]), layer("Wood", "lumber", poles+head_poles)], {"depicts": "dragon"}


@piece("red_envelope")
def red_envelope():
    # lucky money envelope 9.5 x 17 cm standing on its end: flap, gilt frame, corner curls, a blossom
    RD, G = "#d22f2c", "#eec25a"
    env = [bx("body", -.047, .047, 0, .166, -.0028, .0028, RD, round=.15),
           grp("flap", [poly("p", [(-.038, 0), (.038, 0), (.047, .0005), (.047, .001), (-.047, .001)], -.0028, .0028, RD)], at=[0, .165, 0]),
           poly("flapfront", [(-.03, .134), (.03, .134), (.047, .166), (-.047, .166)], .0018, .0045, "#b82624", soft=.001)]
    Z = .0036
    gilt = [bx(f"side{s}", s*.039-.0011, s*.039+.0011, .012, .124, 0, Z, G) for s in (-1, 1)]
    gilt += [bx("low", -.039, .039, .012, .0142, 0, Z, G), bx("high", -.039, .039, .122, .1242, 0, Z, G), bx("low2", -.031, .031, .019, .0205, 0, Z, G), bx("high2", -.031, .031, .1155, .117, 0, Z, G)]
    gilt = [grp("frames", gilt, mirror="z")]
    for i, (x, y) in enumerate([(-.033, .019), (.033, .019), (-.033, .117), (.033, .117)]):
        gilt.append(torus(f"curl{i}", [x, y, .0024], .0062, .0016, G, axis="z"))
    flower = [cyl("heart", [0, 0, .0032], .006, .0028, G, axis="z")]
    flower += [cyl(f"petal{i}", [.0125*cs(90+72*i), .0125*sn(90+72*i), .0028], .0082, .0022, G, axis="z") for i in range(5)]
    flower += [torus("halo", [0, 0, .0026], .025, .0015, G, axis="z")]
    gilt.append(grp("flower", flower, at=[0, .068, 0]))
    gilt.append(grp("seal", [cyl("c", [0, 0, 0], .011, .003, G, axis="z"), bx("s", -.004, .004, -.004, .004, -.01, .01, G, mode="sub")], at=[0, .137, .0045]))
    return "Red envelope with a folded flap, gilt border, corner curls and a blossom", [layer("Paper", "paper", env), layer("Paper_gilt", "paper", gilt, rough=.3, metal=.7, finish="gilded")], {"mount": "surface"}


@piece("dreidel")
def dreidel():
    # wooden dreidel 9 cm: square body, pointed base, turned stem, a raised Hebrew letter on each side
    A, B, D = "#d9a866", "#c08c4c", "#6e4320"
    h = .0225
    body = [bx("block", -h, h, .024, .063, -h, h, A, round=.09),
            box("point", [0, .0128, 0], [2*h-.001, .025, 2*h-.001], A, cone=.82, rotate=[180, 0, 0], round=.04, blend=.001),
            ball("tip", [0, .004, 0], .008, A, blend=.003),
            lathe("stem", [0, 0, 0], [[.014, .062], [.0125, .066], [.0062, .069], [.0058, .08], [.0085, .083], [.0062, .086], [.0058, .09], [.008, .093], [.007, .097], [.001, .098]], B)]
    def bar(n, x0, y0, x1, y1): return rod(n, (x0, y0, 0), (x1, y1, 0), .0022, D, round_=.4)
    letters = [
        [bar("a", -.0005, .0095, .004, .0095), bar("b", .004, .0095, .004, -.0095), bar("c", .004, -.0095, -.0045, -.0095)],
        [bar("a", -.004, .009, .004, .009), bar("b", .004, .009, .004, -.01), bar("c", .002, -.001, -.007, -.009)],
        [bar("a", -.008, .009, .008, .009), bar("b", .007, .009, .007, -.01), bar("c", -.006, .001, -.006, -.01)],
        [bar("a", -.009, .008, -.009, -.007), bar("b", 0, .007, 0, -.007), bar("c", .009, .009, .008, -.007), bar("d", -.009, -.008, .008, -.008)]]
    marks = []
    for i, L in enumerate(letters):
        frame = [bx("t", -.018, .018, .0154, .017, -.001, .0009, D), bx("u", -.018, .018, -.017, -.0154, -.001, .0009, D),
                 bx("l", -.018, -.0164, -.017, .017, -.001, .0009, D), bx("r", .0164, .018, -.017, .017, -.001, .0009, D)]
        marks.append(grp(f"face{i}", [grp("m", L+frame, at=[0, .0435, h+.0001])], rotate=[0, 90*i, 0]))
    return "Wooden dreidel with a turned handle and a carved letter on each of its four sides", [layer("Wood", "lumber", body, rough=.45), layer("Wood_letters", "lumber", marks)], {"mount": "surface"}


@piece("diya_lamp_row")
def diya_lamp_row():
    # five clay lamps 9 cm in a shallow bow, 45 cm; unlit, no oil, a cotton wick in each
    T, D, L = "#c4673a", "#9c4626", "#e0955c"
    clay, wick, sockets = [], [], {}
    spots = [(-.176, -.05), (-.092, -.02), (0, .0), (.092, -.02), (.176, -.05)]
    for i, (x, z) in enumerate(spots):
        bowl = grp("bowl", [lathe("body", [0, 0, 0], [[.022, 0], [.025, .004], [.038, .014], [.046, .028], [.047, .036]], T),
                            ball("lip", [0, .03, .036], [.03, .013, .032], T, blend=.012),
                            lathe("in", [0, 0, 0], [[.015, .012], [.031, .019], [.0395, .03], [.0415, .045]], D, mode="sub"),
                            ball("spoutcut", [0, .037, .044], [.014, .014, .022], D, mode="sub", blend=.003)])
        clay.append(grp(f"lamp{i}", [bowl, torus("rim", [0, .0355, 0], .0445, .0032, L), torus("band", [0, .018, 0], .0412, .0022, L),
                                     grp("dots", [ball("dot", [0, 0, 0], .007, L)], at=[0, .0265, 0], repeat=rad(12, .0455))], at=[x, 0, z]))
        wick.append(bent(f"wick{i}", [(x, .014, z+.006), (x, .024, z+.024), (x, .036, z+.038), (x, .044, z+.041)], .0042, "#fff6e0", f=.008))
        sockets[f"flame_{i+1}"] = {"for": "fire", "at": P(x, .048, z+.041), "size": .012}
    return "Row of five unlit clay diya lamps with cotton wicks", [layer("Terracotta", "terracotta", clay), layer("Cotton", "cotton", wick)], {"mount": "surface", "sockets": sockets}


@piece("carnival_mask")
def carnival_mask():
    # half mask 19 cm wide with a fan of five feathers, 31 cm high, curved round the face
    CR, G, PI, BL = "#f0e3bf", "#d8a93c", "#a8376a", "#2f7f9a"
    R, zc = .115, -.098
    def wrap(x): return zc+math.sqrt(R*R-x*x)
    def curved(n, r0, r1, c, prism):
        return grp(n, [cyl("o", [0, .06, zc], r1, .2, c), cyl("i", [0, .06, zc], r0, .3, c, mode="sub"), grp("cut", prism, mode="intersect"), bx("frontonly", -.2, .2, -.1, .4, -.02, .2, c, mode="intersect")])
    def oval_(n, x, y, a, b, c, rz=0, **k): return grp(n, [cyl("o", [0, 0, 0], a, .4, c, axis="z") ], at=[x, y, 0], **k)
    def ell(n, x, y, w, h, c, rz=0, **k): return S("cylinder", n, [x, y, 0], [w, .4, h], c, rotate=[90, 0, 0], **k) if not rz else grp(n, [S("cylinder", "e", [0, 0, 0], [w, .4, h], c, rotate=[90, 0, 0])], at=[x, y, 0], rotate=[0, 0, rz], **k)
    eyes = lambda g, c: [ell(f"eye{s}", s*.041, .056, .046+g, .026+g, c, rz=s*12) for s in (-1, 1)]
    outline = [ell("l", -.045, .056, .1, .078, CR, rz=-8), ell("r", .045, .056, .1, .078, CR, rz=8), ell("mid", 0, .062, .06, .07, CR), ell("nose", 0, .042, .03, .04, CR)]
    base = curved("face", R-.006, R, CR, outline+[grp("e", eyes(0, CR), mode="sub"), ell("notch", 0, .012, .024, .026, CR, mode="sub")])
    rims = [curved(f"rim{s}", R-.002, R+.0035, G, [ell("a", s*.041, .056, .058, .038, G, rz=s*12), ell("b", s*.041, .056, .046, .026, G, rz=s*12, mode="sub")]) for s in (-1, 1)]
    paint = [curved(f"pink{s}", R-.002, R+.0016, PI, [ell("a", s*.052, .07, .062, .028, PI, rz=s*18), ell("b", s*.041, .056, .056, .037, PI, rz=s*12, mode="sub")]) for s in (-1, 1)]
    paint += [curved(f"blue{s}", R-.002, R+.0016, BL, [ell("a", s*.062, .038, .04, .026, BL, rz=s*25), ell("b", s*.041, .056, .056, .037, BL, rz=s*12, mode="sub")]) for s in (-1, 1)]
    top = [(x, y, wrap(x)+.0) for x, y in [(-.092, .073), (-.065, .093), (-.03, .093), (0, .1), (.03, .093), (.065, .093), (.092, .073)]]
    low = [(x, y, wrap(x)) for x, y in [(-.092, .073), (-.085, .035), (-.055, .02), (-.022, .024), (0, .042), (.022, .024), (.055, .02), (.085, .035), (.092, .073)]]
    trim = [bent("top", top, .0042, G, f=.02), bent("low", low, .004, G, f=.014), rod("nose", (0, .045, wrap(0)-.001), (0, .09, wrap(0)-.001), .0035, G, round_=1),
            ball("boss", [0, .104, wrap(0)], [.03, .038, .014], G)]
    trim += [ball(f"bead{i}", [x, y, wrap(x)+.001], .0085, G) for i, (x, y) in enumerate([(-.072, .09), (-.045, .095), (.045, .095), (.072, .09)])]
    gem = [ball("gem", [0, .105, wrap(0)+.006], [.016, .022, .01], "#1f8f74")]
    feathers = []
    zf = wrap(0)-.012
    for i, (a, L, c, back) in enumerate([(56, .122, "#a83a5e", .006), (-56, .122, "#8a40a6", .006), (28, .14, "#32979a", .003), (-28, .14, "#b06244", .003), (0, .156, "#e0a034", 0)]):
        nicks = [grp(f"n{q}", [box("n", [0, 0, 0], [L*.12, L*.024, .02], c, rotate=[0, 0, q*40])], at=[q*L*.085, L*(.5+.03*q), 0], mode="sub", repeat=lin(1, 4, 1, 0, L*.13, 0)) for q in (-1, 1)]
        vane = grp("v", [almond("blade", [0, L*.55, 0], L*.1, L*.45, .006, c), *nicks])
        quill = rod("q", [0, 0, .003], [L*.025, L*.9, .003], .0026, "#f1d9a0", round_=1)
        feathers.append(grp(f"feather{i}", [vane, quill], at=[a*.0004, .095, zf-back], rotate=[0, 0, a]))
    return "Venetian carnival mask: gilded half mask with painted patches, a jewel and a fan of feathers", [
        layer("Porcelain", "porcelain", [base], hollow=True, finish="glazed"), layer("Porcelain_paint", "porcelain", paint, finish="painted"),
        layer("Gold", "gold", rims+trim), layer("Gemstone", "gemstone", gem), layer("Feather", "feather", feathers)], {"mount": "surface"}


@piece("mardi_gras_beads")
def mardi_gras_beads():
    # a heap of bead necklaces 34 cm across: purple, gold and green
    PU, GO, GR = "#8b3bb5", "#e0b12e", "#1f9e6a"
    lay = {PU: [], GO: [], GR: []}
    d = .0105
    for i, (x, z, R, y, tx, tz, c) in enumerate([(-.07, .02, .088, 0, 0, 0, PU), (.072, .01, .086, .001, 0, 0, GR), (.0, -.055, .08, .006, 0, 0, GO),
                                                  (.005, .06, .078, .010, 2, -2, PU), (-.045, -.035, .068, .015, -3, 2, GR), (.05, .045, .066, .019, 3, 3, GO),
                                                  (.04, -.028, .058, .024, -3, -3, PU), (-.022, .022, .062, .027, 2, -4, GO), (.008, -.004, .045, .033, 4, 4, GR)]):
        def at_t(q):
            r = R*(1+.17*math.sin(3*q+i*1.9)+.09*math.sin(5*q+i*4.1))
            return (x+r*math.cos(q), d/2+y+.0022*(1+math.sin(2*q+i)), z+r*math.sin(q))
        fine_ = [at_t(2*math.pi*k/720) for k in range(721)]
        beads, last = [], fine_[0]
        for q_ in fine_:
            if not beads or math.dist(q_, last) >= d*.93:
                if beads and math.dist(q_, fine_[0]) < d*.6: break
                beads.append(ball(f"b{len(beads)}", P(*q_), d, c)); last = q_
        lay[c].append(grp(f"string{i}", beads))
    return "Heap of Mardi Gras bead necklaces in purple, gold and green", [layer("Plastic", "plastic", lay[PU], rough=.15, metal=.5), layer("Plastic_gold", "plastic", lay[GO], rough=.15, metal=.6), layer("Plastic_green", "plastic", lay[GR], rough=.15, metal=.5)], {"mount": "surface"}


def flower(n, at, R, petal, heart):
    k = [ball("heart", [0, 0, R*.16], [R*.8, R*.8, R*.45], heart)]
    k += [ball(f"p{i}", [R*.68*cs(45*i), R*.68*sn(45*i), 0], [R*.66, R*.66, R*.28], petal if i % 2 else "#f7a9c4", blend=0) for i in range(8)]
    return grp(n, k, at=P(*at))


def bunting(n, a, b, sag, count, w, h, t, r, colours, string="#e9e2cf", shift=0):
    pts = [tuple(a[j]+(b[j]-a[j])*i/8-(sag*4*(i/8)*(1-i/8) if j == 1 else 0) for j in range(3)) for i in range(9)]
    line = [rod(f"{n}s{i}", p, q, r, string, round_=1) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    flags = []
    for i in range(count):
        u = (i+.5)/count
        x, y, z = [a[j]+(b[j]-a[j])*u for j in range(3)]; y -= sag*4*u*(1-u)
        slope = math.degrees(math.atan2((b[1]-a[1])-sag*4*(1-2*u), math.hypot(b[0]-a[0], b[2]-a[2])))
        flags.append(grp(f"{n}f{i}", [poly("t", [(-w/2, 0), (0, -h), (w/2, 0)], -t/2, t/2, colours[(i+shift) % len(colours)])], at=P(x, y-r*.3, z), rotate=[0, 0, round(slope, 2)]))
    return line, flags


@piece("parade_float")
def parade_float():
    # parade wagon 6 m long with tow bar, 3.6 m high: skirt, swags, striped posts with flowers, bunting, prizes on deck
    CR, PK, WH, YE, TL, WO = "#f4dc8a", "#e8628c", "#f8f4ea", "#f2c53d", "#3fb0b5", "#a8743f"
    deck = [bx("bed", -2.3, 2.3, .95, 1.25, -1.05, 1.05, WH, round=.1), bx("floor", -2.22, 2.22, 1.22, 1.29, -.98, .98, "#d9b06c")]
    skirt = [bx("sk", -2.27, 2.27, .55, 1.0, -1.02, 1.02, CR), bx("hole", -2.17, 2.17, .3, .93, -.92, .92, CR, mode="sub"),
             bx("arch", -1.95, -1.05, .2, .93, -1.2, 1.2, CR, mode="sub", mirror="x", round=.25)]
    pleat = [cyl("pf", [0, .775, 1.02], .075, .43, "#f8e7a8", repeat=lin(25, 1, 1, .18, 0, 0), mirror="z"),
             cyl("ps", [2.27, .775, 0], .075, .43, "#f8e7a8", repeat=lin(1, 1, 11, 0, 0, .18), mirror="x")]
    pleat = [grp("pleats", pleat+[bx("arch", -1.95, -1.05, .2, .93, -1.4, 1.4, CR, mode="sub", mirror="x", round=.25)])]
    swag = []
    for s in (1, -1):
        for i, x in enumerate((-1.725, -.575, .575, 1.725)):
            swag.append(bent(f"swag{s}{i}", [(x-.55, 1.16, s*1.11), (x-.3, .93, s*1.12), (x, .85, s*1.12), (x+.3, .93, s*1.12), (x+.55, 1.16, s*1.11)], .075, PK, f=.15))
            swag.append(bent(f"swagw{s}{i}", [(x-.55, 1.22, s*1.07), (x-.3, 1.06, s*1.09), (x, 1.0, s*1.09), (x+.3, 1.06, s*1.09), (x+.55, 1.22, s*1.07)], .06, WH, f=.15))
        swag += [ball(f"knot{s}{i}", [x, 1.17, s*1.1], .22, YE) for i, x in enumerate((-2.28, -1.15, 0, 1.15, 2.28))]
    posts, flowers = [], []
    for i, (x, z) in enumerate([(-2.12, .9), (2.12, .9), (-2.12, -.9), (2.12, -.9)]):
        posts.append(cyl(f"post{i}", [x, 2.25, z], .07, 2.0, WH))
        posts.append(grp(f"stripe{i}", [grp("one", [ring("r", -.07, .07, .085, .05, PK, rotate=[0, 0, 22])], repeat=lin(1, 5, 1, 0, .36, 0))], at=[x, 2.25, z]))
        flowers.append(flower(f"fl{i}", (x, 3.35, z), .29, PK, YE))
    cols = [PK, TL, YE, "#9b6fd0", "#e87a34"]
    lines, flags = [], []
    for i, (a, b, sag, n) in enumerate([((-2.12, 3.16, .9), (2.12, 3.16, .9), .28, 13), ((-2.12, 3.16, -.9), (2.12, 3.16, -.9), .28, 13),
                                        ((-2.12, 2.75, -.9), (2.12, 2.75, -.9), .2, 13)]):
        l, f = bunting(f"b{i}", a, b, sag, n, .26, .34, .06, .03, cols, shift=i*2)
        lines += l; flags += f
    load = []
    load += [lathe("tier1", [.05, 1.28, 0], [[.55, 0], [.55, .28], [.5, .32]], PK), lathe("tier2", [.05, 1.59, 0], [[.4, 0], [.4, .28], [.35, .32]], WH),
             lathe("tier3", [.05, 1.9, 0], [[.25, 0], [.25, .26], [.2, .3]], TL)]
    load += [grp("drops", [ball("d", [0, 0, 0], .14, YE)], at=[.05, 1.58, 0], repeat=rad(14, .52)), grp("drops2", [ball("d", [0, 0, 0], .12, PK)], at=[.05, 1.9, 0], repeat=rad(11, .37)),
             cyl("mast", [.05, 2.45, 0], .06, .6, WH), flower("topflower", (.05, 2.85, .0), .32, YE, PK)]
    for i, (x, z, s, c, rb) in enumerate([(-1.55, .45, .5, TL, YE), (-1.05, -.35, .4, PK, WH), (1.15, .4, .45, "#9b6fd0", YE), (1.68, -.3, .55, YE, PK), (-1.75, -.45, .32, "#e87a34", WH)]):
        load += [bx(f"gift{i}", x-s/2, x+s/2, 1.28, 1.28+s, z-s/2, z+s/2, c, round=.05),
                 bx(f"ra{i}", x-.045, x+.045, 1.28, 1.29+s+.012, z-s/2-.015, z+s/2+.015, rb), bx(f"rb{i}", x-s/2-.015, x+s/2+.015, 1.28, 1.29+s+.008, z-.045, z+.045, rb),
                 torus(f"bowa{i}", [x-.08, 1.32+s, z], .075, .035, rb, axis="z"), torus(f"bowb{i}", [x+.08, 1.32+s, z], .075, .035, rb, axis="z")]
    wheels, layers_w, parts = [], [], {}
    for i, (x, z) in enumerate([(-1.5, 1.14), (1.5, 1.14), (-1.5, -1.14), (1.5, -1.14)]):
        w = [torus("tyre", [0, 0, 0], .39, .07, "#6f4a28", axis="z"), cyl("hub", [0, 0, 0], .12, .2, "#c99a55", axis="z", round=.2)]
        w += [grp(f"sp{j}", [bx("s", -.38, .38, -.035, .035, -.035, .035, WO)], rotate=[0, 0, 45*j]) for j in range(4)]
        layers_w.append(layer(f"Wood_wheel_{i+1}", "lumber", [grp("wheel", w, at=[x, .46, z])]))
        parts[f"wheel_{i+1}"] = part([f"Wood_wheel_{i+1}"], "spin", [x, .46, z], [0, 0, 1])
    frame = [cyl("axle", [s*1.5, .46, 0], .06, 2.34, "#5a3d24", axis="z") for s in (-1, 1)]
    frame += [bx(f"hang{s}{t}", s*1.5-.07, s*1.5+.07, .42, 1.0, t*.8-.07, t*.8+.07, "#5a3d24") for s in (-1, 1) for t in (-1, 1)]
    frame += [rod("tow", (-2.2, .7, 0), (-3.15, .42, 0), .065, WO, round_=.3), rod("grip", (-3.12, .42, -.3), (-3.12, .42, .3), .055, WO, round_=.3)]
    return "Parade float: decorated wagon with skirt and swags, flower posts, bunting, a tiered centre and presents", [
        layer("Wood", "lumber", deck+frame, hollow=True, finish="painted"), layer("Cloth", "cloth", skirt+pleat, hollow=True), layer("Cloth_trim", "cloth", swag+flags), layer("Rope", "rope", lines),
        layer("Wood_post", "lumber", posts, finish="painted"), layer("Paper", "paper", flowers, finish="painted"), layer("Cardboard", "cardboard", load, hollow=True, finish="painted"), *layers_w], {"parts": parts}


@piece("flag_bunting")
def flag_bunting():
    # two candy-striped posts 2.1 m on round feet, 2.6 m apart, three swags of pennants
    W, RD = "#f4f0e4", "#d63a3a"
    wood, posts, stripes = [], [], []
    for i, s in enumerate((-1, 1)):
        x = s*1.3
        wood += [lathe(f"foot{i}", [x, 0, 0], [[.24, 0], [.25, .05], [.21, .085], [.06, .1]], "#b97f48"), ball(f"knob{i}", [x, 2.1, 0], .12, "#b97f48"), cyl(f"neck{i}", [x, 2.03, 0], .05, .05, "#b97f48")]
        posts.append(cyl(f"post{i}", [x, 1.05, 0], .037, 1.96, W))
        stripes.append(grp(f"stripe{i}", [grp("one", [ring("r", -.042, .042, .045, .025, RD, rotate=[0, 0, 32])], repeat=lin(1, 11, 1, 0, .17, 0))], at=[x, 1.05, 0]))
    cols = ["#3da9d9", "#ea4b50", "#f4c430"]
    lines, flags = [], []
    for i, y in enumerate((1.95, 1.52, 1.09)):
        l, f = bunting(f"b{i}", (-1.3, y, 0), (1.3, y, 0), .2, 9, .25, .28, .028, .016, cols, shift=i)
        lines += l; flags += f
    return "Flag bunting: three strings of coloured pennants between two striped posts", [layer("Wood", "lumber", wood), layer("Wood_post", "lumber", posts+stripes, finish="painted"), layer("Rope", "rope", lines), layer("Cloth", "cloth", flags)]


@piece("maypole")
def maypole():
    # maypole 5 m: round foot, striped pole, ribboned hoop near the top, ribbons hanging from it
    W, WD = "#f4efe2", "#b97f48"
    cols = ["#e0453f", "#2f9fc4", "#f2bc2f", "#3fae7a", "#ee7f9a"]
    base = [lathe("foot", [0, 0, 0], [[.85, 0], [.86, .18], [.8, .24], [.2, .27], [.13, .36]], WD), ball("knob", [0, 4.88, 0], .25, WD), cyl("neck", [0, 4.73, 0], .08, .14, WD),
            torus("hoop", [0, 3.75, 0], .92, .07, WD)]
    base += [grp(f"spoke{i}", [rod("s", (0, 3.75, 0), (.92, 3.75, 0), .032, WD)], rotate=[0, 90*i+45, 0]) for i in range(4)]
    pole = [cyl("pole", [0, 2.5, 0], .085, 4.5, W)]
    pole += [grp(f"stripe{i}", [grp("one", [ring("r", -.07, .07, .098, .06, c, rotate=[0, 0, 28])], repeat=lin(1, 5, 1, 0, .84, 0))], at=[0, 2.2+.21*i, 0]) for i, c in enumerate(cols[:4])]
    wraps = [grp(f"wrap{i}", [torus("t", [0, 0, 0], .1, .032, cols[i % 5], axis="x")], at=[.92*cs(30*i+8), 3.75, .92*sn(30*i+8)], rotate=[0, -(30*i+8)-90, 0]) for i in range(12)]
    ribs = []
    for i in range(12):
        a = 30*i+22; c = cols[i % 5]
        u = (cs(a), sn(a))
        ribs.append(seg(f"top{i}", (u[0]*.07, 4.72, u[1]*.07), (u[0]*.92, 3.79, u[1]*.92), .09, .05, c))
        end = 1.1+.22*((i*5) % 4)
        prev = (u[0]*.95, 3.76, u[1]*.95)
        for k in range(1, 5):
            t = k/4
            r = .93+.5*t*t+(.025 if k % 2 else 0)
            aa = a+(1.5 if k % 2 else -1)
            p = (r*cs(aa), 3.76-(3.76-end)*t, r*sn(aa))
            ribs.append(seg(f"hang{i}_{k}", prev, p, .1, .05, c))
            prev = p
    return "Maypole: striped pole on a round foot, hoop wrapped in colours, long ribbons", [layer("Wood", "lumber", base), layer("Wood_pole", "lumber", pole, finish="painted"), layer("Silk", "silk", wraps+ribs)]


@piece("bonfire_stack")
def bonfire_stack():
    # unlit bonfire 1.9 m across, 1.25 m high: split logs leaning in a cone over kindling
    BARK = ["#946a45", "#ad7d50", "#805c3e"]
    END = "#f0cb8e"
    bark, split, ends = [], [], []
    def log(n, a, b, r, i, cleft):
        d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(q*q for q in d)); e = [q/l for q in d]
        if cleft:
            split.append(box(n, P(*[(p+q)/2 for p, q in zip(a, b)]), P(r*1.9, l, r*1.55), ["#f0c488", "#e4b070", "#dba566"][i % 3], round=.22, rotate=along(d)))
            split.append(box(n+"b", P(*[(p+q)/2 for p, q in zip(a, b)]), P(r*1.95, l*.97, r*.7), BARK[i % 3], round=.3, rotate=along(d), ))
        else:
            bark.append(rod(n, a, b, r, BARK[i % 3], round_=.12))
            for k, (p, s) in enumerate(((a, -1), (b, 1))):
                ends.append(rod(f"{n}e{k}", [p[j]-s*e[j]*.03 for j in range(3)], [p[j]+s*e[j]*.008 for j in range(3)], r*.82, END))
                ends.append(rod(f"{n}h{k}", [p[j] for j in range(3)], [p[j]+s*e[j]*.014 for j in range(3)], r*.28, "#b98a52"))
    for i in range(11):
        a = 360*i/11+(i % 3)*5
        R = .82+.1*((i*7) % 3)/2
        top = .16+.05*(i % 3)
        hi = [1.12, .86, 1.0, .72, 1.18, .95, .8, 1.08, .9, 1.15, .78][i]
        foot = (R*cs(a), .085, R*sn(a))
        k_ = 1-hi/1.25
        tip = (-top*cs(a+14)+k_*foot[0]*.7, hi, -top*sn(a+14)+k_*foot[2]*.7)
        log(f"lean{i}", foot, tip, .096+.018*(i % 2), i, i % 2 == 0)
    for i, (x0, z0, x1, z1, y) in enumerate([(-.95, .32, -.2, .7, .065), (.25, .8, .95, .25, .07), (-.8, -.5, -.1, -.8, .065), (.35, -.75, .9, -.3, .065), (-.5, .2, .5, -.15, .07)]):
        log(f"flat{i}", (x0, y, z0), (x1, y, z1), .078, i+1, i % 2 == 1)
    for i in range(5):
        a = 72*i+20
        log(f"core{i}", (.42*cs(a), .07, .42*sn(a)), (-.08*cs(a), .8, -.08*sn(a)), .095, i, i % 2 == 1)
    for i in range(12):
        a = 30*i+11
        bark.append(rod(f"twig{i}", (.98*cs(a+9), .026, .98*sn(a+9)), (.25*cs(a-6), .09, .25*sn(a-6)), .025, "#8a6440", round_=.6))
    return "Unlit bonfire: split logs and branches leaned into a cone, kindling around the foot", [layer("Log", "log", bark+ends, rough=.85), layer("Wood", "lumber", split, rough=.85)], {
        "sockets": {"flame": {"for": "fire", "at": [0, .3, 0], "size": .7}}}


@piece("christmas_gifts_under_tree")
def gifts():
    # Christmas tree 2 m with star, baubles and garland, five presents round its foot
    G1, G2, GO, RD = "#2f7a3c", "#3b8a45", "#f0c23c", "#cc2e32"
    tiers, bits, gold = [], [], []
    for i, (y, R, h) in enumerate([(.3, .58, .44), (.58, .49, .4), (.82, .42, .39), (1.06, .34, .38), (1.3, .26, .36), (1.54, .18, .34)]):
        n = max(9, int(R*30))
        tiers.append(grp(f"tier{i}", [lathe("cone", [0, 0, 0], [[R*.86, 0], [R, .045], [R*.66, h*.42], [R*.2, h*.88], [.012, h]], G1 if i % 2 else G2),
                                      grp("scallop", [ball("s", [0, -.02, 0], R*2*math.pi/n*.8, "#276632")], mode="sub", blend=.02, repeat=rad(n, R*1.02))], at=[0, y, 0], rotate=[0, i*23, 0]))
        for j in range(6 if i < 4 else 4):
            a = j*(60 if i < 4 else 90)+i*37+15
            r = R*.96
            (bits if j % 2 else gold).append(ball(f"bauble{i}_{j}", [r*cs(a), y+h*.18, r*sn(a)], .105 if i < 4 else .085, RD if j % 2 else GO))
    tiers.append(cyl("trunk", [0, .2, 0], .09, .4, "#7a5030"))
    for i, (y, r) in enumerate([(.69, .46), (1.16, .32), (1.6, .16)]):
        n = int(2*math.pi*r/.052)
        gold.append(grp(f"garland{i}", [ball("g", [0, 0, 0], .034, "#e8c25a")], at=[0, y, 0], rotate=[9, i*70, 0], repeat=rad(n, r*.89)))
    gold += [rod("starstem", (0, 1.85, 0), (0, 1.94, 0), .02, GO), grp("star", [star("s", .13, .058, -.025, .025, "#f6cd46", soft=.008)], at=[0, 2.0, 0])]
    paper, ribbon = [], []
    for i, (x, z, w, h, d, c, rc, a) in enumerate([(-.53, .3, .36, .42, .34, RD, GO, 18), (-.21, .5, .34, .34, .28, "#e9cfa0", RD, 8), (.13, .52, .36, .32, .28, RD, "#f3efe4", -10),
                                                 (.47, .32, .34, .42, .32, "#e3c48c", GO, -22), (-.4, -.42, .34, .36, .3, "#2f6fb0", "#f3efe4", 30)]):
        paper.append(at_(f"gift{i}", [bx("box", -w/2, w/2, 0, h*.84, -d/2, d/2, c, round=.04), bx("lid", -w/2-.012, w/2+.012, h*.76, h, -d/2-.012, d/2+.012, c, round=.1)], x, 0, z, a))
        rb = [bx("ra", -.028, .028, 0, h+.008, -d/2-.018, d/2+.018, rc), bx("rb", -w/2-.018, w/2+.018, 0, h+.006, -.028, .028, rc), ball("knot", [0, h+.022, 0], [.06, .045, .055], rc)]
        for s in (-1, 1):
            rb.append(grp(f"loop{s}", [torus("t", [0, 0, 0], .042, .016, rc, axis="z")], at=[s*.055, h+.038, 0], rotate=[0, 0, s*22]))
            rb.append(seg(f"tail{s}", (0, h+.012, .01), (s*.07, h+.008, .085), .03, .018, rc))
        ribbon.append(at_(f"bow{i}", rb, x, 0, z, a))
    return "Christmas tree with star, baubles and garland, wrapped presents with bows around it", [
        layer("Leaf", "leaf", tiers, rough=.8, hollow=True), layer("Ceramic", "ceramic", bits, rough=.2, finish="glazed", hollow=True), layer("Gold", "gold", gold, rough=.3),
        layer("Cardboard", "cardboard", paper, hollow=True, finish="printed"), layer("Silk", "silk", ribbon, rough=.4)]


KITCHEN = {"mount": "surface", "setting": ["kitchen"]}


def wing(n, x, y, z, a, roll=0):
    """One wing lying flat, a narrow V: plump drumette, bent elbow, flat middle with two bone ridges, pointed tip."""
    C, H, D = "#c2661a", "#e6992f", "#a04c12"
    flat = lambda nm, col, at, size, turn, **k: box(nm, at, size, col, round=.75, rotate=[0, turn, 0], **k)
    k = [spl("drumette", [[-.05, .002, .026, .009], [-.038, .004, .012, .0235], [-.022, .001, -.008, .018], [-.012, 0, -.018, .011]], C, blend=.002),
         ball("knuckle", [-.052, .002, .029], .017, D, blend=.002),
         ball("elbow", [-.01, 0, -.019], .025, C, blend=.004),
         flat("flat", C, [.012, -.001, -.012], [.056, .018, .042], -17, blend=.004),
         spl("ridge_a", [[-.008, .004, -.028, .0068], [.012, .005, -.025, .0062], [.033, .003, -.01, .0055]], H, blend=.002),
         spl("ridge_b", [[-.006, .004, -.006, .0062], [.014, .005, -.001, .0058], [.028, .003, .006, .005]], H, blend=.002),
         spl("tip", [[.032, 0, -.003, .0135], [.045, -.001, .006, .0105], [.052, -.002, .019, .0065]], D, blend=.003),
         ball("glaze", [-.038, .022, .012], [.022, .007, .016], H, blend=.004)]
    return at_(n, [fine("wing", k, 10)], x, y, z, a, roll=roll)


@piece("chicken_wings")
def chicken_wings():
    # five glazed wings 12 cm on a 34 cm plate: four side by side in a fan, one leaning on top
    w = [wing("w1", -.093, .022, .004, -105), wing("w2", -.034, .022, -.018, -93), wing("w3", .027, .022, -.018, -82), wing("w4", .09, .022, .006, -68),
         wing("w5", -.002, .045, .02, -22, roll=5)]
    return "Plate of five glazed chicken wings", [layer("Ceramic", "ceramic", plate(.17), finish="glazed"), layer("Poultry", "poultry", w, rough=.22, finish="glazed")], KITCHEN


CRUST, CRUST2 = "#e08c22", "#eaa030"


def nugget_shapes(c, v):
    """Flat irregular piece 5 x 4 x 1.8 cm, its crust a few shallow bumps."""
    ov = lambda n, x, z, w, d, h, q, **k: S("cylinder", n, [x, 0, z], [w, h, d], c, round=.75, rotate=[0, q, 0], **k)
    s = [[(0, 0, .046, .037), (.009, .006, .03, .028), (-.011, -.004, .03, .03)], [(0, 0, .048, .034), (-.008, .008, .028, .027), (.012, -.003, .028, .032)],
         [(0, 0, .042, .04), (.012, .005, .028, .026), (-.008, .008, .026, .026)]][v % 3]
    k = [ov(f"o{i}", x, z, w, d, .018-(i*.001), v*31+i*20, blend=.008) for i, (x, z, w, d) in enumerate(s)]
    for i, (x, z) in enumerate([(-.014, -.008), (.003, .01), (.015, -.007), (-.003, -.004), (-.012, .01), (.008, -.013), (.017, .007), (-.019, .001), (.007, .001), (-.005, -.014)]):
        k.append(ball(f"bump{i}", [x+.002*((v+i) % 2), .0074, z], [.0085, .0056, .0078], c, blend=.0015))
    return k


def nugget(n, x, y, z, a, c, v, tilt=0, roll=0): return at_(n, nugget_shapes(c, v), x, y, z, a, tilt=tilt, roll=roll)


@piece("chicken_nuggets")
def chicken_nuggets():
    # seven nuggets 5 cm on a 27 cm plate: a loose heap of six, one in front bitten open
    whole = [nugget("n1", -.05, .018, -.028, 20, CRUST, 0), nugget("n2", .002, .018, -.048, -35, CRUST2, 1), nugget("n3", .05, .018, -.022, 55, CRUST, 2),
             nugget("n4", -.04, .018, .016, -60, CRUST2, 2), nugget("n5", .014, .018, -.004, 10, CRUST, 1),
             nugget("n6", -.015, .033, -.026, 75, CRUST2, 0, tilt=7, roll=6)]
    def bite(g): return [bx("cut", .006+g, .06, -.03, .03, -.04, .04, "#f7e6c4", mode="sub"), ball("tooth", [.008+g, .006, -.006], [.012, .03, .014], "#f7e6c4", mode="sub")]
    crust = grp("crust", nugget_shapes(CRUST, 0)+bite(0))
    meat = grp("meat", [S("cylinder", "m", [0, 0, 0], [.04, .012, .031], "#f8ead0", round=.6), S("cylinder", "m2", [.007, 0, .005], [.026, .011, .022], "#f8ead0", round=.6, blend=.004)]+bite(.0012))
    at = (.028, .018, .048)
    whole.append(at_("bitten", [crust], *at, -68))
    return "Plate of golden chicken nuggets, one bitten open", [layer("Ceramic", "ceramic", plate(.115), finish="glazed"), layer("Bread", "bread", whole, rough=.75),
                                                               layer("Poultry", "poultry", [at_("white", [meat], *at, -68)], rough=.6)], KITCHEN


run(__file__)
