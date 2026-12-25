"""Quality redo, batch ga_12: desk_globe land from real outlines, then eight foods.
python tools/designs/ga_12.py <type>[:v] [...]  writes candidates/cNN.json."""
import json, math, random, sys
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write
from ga_05 import smooth
from ga_07 import tags

E = "everyday/props/"
F = "food/props/food/"


def finish(D, c, about, mats, layers, hollow=(), parts=None, **k):
    """mats: layer -> material; tags.layers is rebuilt from it."""
    t = tags(D, **k)
    t["layers"] = {n: {"material": m, **({"hollow": True} if n in hollow else {})} for n, m in mats.items()}
    if parts is not None: t["parts"] = parts
    write(D, c, about, t, layers)


# ---- convex split of a simple outline -------------------------------------
def _cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
def _area(p): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) / 2

def simplify(P, a):
    """Drop the flattest corner while its triangle is smaller than a (Visvalingam)."""
    P = list(P)
    while len(P) > 5:
        t, i = min((abs(_cross(P[i-1], P[i], P[(i+1) % len(P)]))/2, i) for i in range(len(P)))
        if t > a: break
        P.pop(i)
    return P

def convex_parts(P):
    """The split with the fewest shapes over some random ear and merge orders."""
    best = min((_split(P, random.Random(s)) for s in range(60)), key=lambda t: sum(len(p)+1 for p in t))
    return best

def _split(P, rng):
    """Ear clipping, then neighbours merged while the union stays convex."""
    if _area(P) < 0: P = P[::-1]
    idx, tris = list(range(len(P))), []
    while len(idx) > 3:
        for k in rng.sample(range(len(idx)), len(idx)):
            a, b, c = idx[k-1], idx[k], idx[(k+1) % len(idx)]
            if _cross(P[a], P[b], P[c]) <= 1e-12: continue
            if any(min(_cross(P[a], P[b], P[q]), _cross(P[b], P[c], P[q]), _cross(P[c], P[a], P[q])) >= -1e-12 for q in idx if q not in (a, b, c)): continue
            tris.append([a, b, c]); idx.pop(k); break
        else: raise ValueError("outline crosses itself")
    tris.append(idx)
    rng.shuffle(tris)
    merged = True
    while merged:
        merged = False
        for i in range(len(tris)):
            for j in range(i+1, len(tris)):
                A, B = tris[i], tris[j]
                for k in range(len(A)):
                    u, v = A[k], A[(k+1) % len(A)]
                    if u in B and v in B and B[(B.index(v)+1) % len(B)] == u:
                        ra = A[(k+1) % len(A):] + A[:(k+1) % len(A)]            # v ... u
                        m = B.index(u); rb = B[m:] + B[:m]                      # u ... v
                        U = ra + rb[1:-1]
                        if all(_cross(P[U[n-1]], P[U[n]], P[U[(n+1) % len(U)]]) >= -1e-10 for n in range(len(U))):
                            tris[i] = U; tris.pop(j); merged = True
                        break
                if merged: break
            if merged: break
    return [[P[i] for i in t] for t in tris]


# ================================================================= desk globe
# (longitude, latitude)
LAND = {
    "samerica": ("#86b257", (-60, -20), [(-81,-5),(-79,1),(-77,8),(-72,12),(-64,11),(-60,9),(-52,5),(-50,0),(-44,-3),(-35,-5),(-35,-9),(-39,-14),(-41,-22),(-48,-26),(-53,-34),(-58,-35),(-57,-38),(-62,-39),(-65,-43),(-65,-47),(-69,-52),(-72,-54),(-75,-50),(-73,-42),(-71,-30),(-70,-18),(-76,-14)]),
    "africa": ("#e0a24e", (17, 3), [(-17,15),(-17,21),(-13,28),(-6,36),(3,37),(10,37),(11,33),(19,30),(25,32),(32,31),(34,27),(37,21),(43,12),(51,12),(48,5),(40,-3),(39,-10),(41,-15),(35,-20),(33,-26),(27,-34),(19,-35),(15,-27),(12,-17),(13,-10),(9,-1),(9,4),(4,6),(-8,4),(-13,8)]),
    "madagascar": ("#e0a24e", (47, -19), [(44,-25),(43,-17),(49,-12),(50,-16),(47,-25)]),
    "namerica": ("#d8bc62", (-98, 45), [(-166,66),(-156,71),(-141,70),(-125,70),(-95,68),(-94,59),(-83,55),(-79,52),(-78,62),(-65,60),(-56,52),(-60,47),(-66,45),(-70,42),(-76,35),(-81,31),(-80,25),(-84,30),(-90,29),(-97,28),(-97,21),(-95,18),(-90,21),(-87,21),(-88,16),(-83,15),(-83,9),(-78,9),(-80,7),(-86,11),(-92,14),(-105,19),(-110,23),(-115,30),(-124,40),(-124,48),(-133,56),(-148,61),(-162,55),(-158,59),(-166,62)]),
    "baffin": ("#d8bc62", (-75, 72), [(-90,73),(-80,74),(-68,70),(-62,66),(-72,63),(-78,68)]),
    "greenland": ("#eef2f4", (-40, 72), [(-45,60),(-52,65),(-54,71),(-69,77),(-60,82),(-35,83),(-20,81),(-19,74),(-25,69),(-40,65)]),
    "europe": ("#a6c46a", (15, 52), [(-9,37),(-9,43),(-2,44),(-5,48),(2,51),(8,54),(9,57),(11,54),(20,55),(24,60),(22,65),(17,62),(19,60),(16,56),(11,58),(5,59),(5,62),(14,68),(25,71),(40,67),(60,69),(60,50),(48,45),(40,47),(30,46),(28,41),(23,40),(23,36),(19,42),(13,45),(18,40),(16,38),(10,44),(3,43),(0,39),(-5,36)]),
    "britain": ("#a6c46a", (-3, 54), [(-5,50),(1,51),(2,53),(-2,58),(-6,58),(-4,54),(-5,52)]),
    "asia": ("#dfc55c", (85, 45), [(55,69),(70,73),(105,78),(130,72),(160,70),(179,68),(179,65),(163,60),(156,51),(155,59),(140,59),(135,55),(140,52),(130,42),(127,35),(122,39),(118,38),(122,30),(115,22),(108,21),(105,9),(100,13),(104,1),(98,8),(97,17),(90,22),(80,15),(77,8),(72,21),(67,25),(57,25),(57,45),(55,55)]),
    "mideast": ("#d9ab62", (45, 30), [(27,37),(36,37),(48,41),(54,37),(62,40),(68,25),(57,26),(50,30),(56,25),(60,22),(52,17),(44,12),(39,21),(35,28),(36,36),(30,36)]),
    "japan": ("#dfc55c", (138, 37), [(130,31),(136,34),(140,35),(142,40),(145,44),(141,45),(139,38),(133,35)]),
    "indonesia": ("#a6c46a", (115, -2), [(95,5),(105,-6),(116,-8),(118,-3),(117,6),(109,2),(104,-2)]),
    "newguinea": ("#a6c46a", (141, -5), [(131,-1),(141,-3),(150,-10),(143,-9),(138,-8)]),
    "australia": ("#d98a4b", (134, -26), [(114,-22),(122,-18),(130,-11),(137,-12),(136,-15),(140,-18),(142,-11),(146,-19),(153,-25),(153,-31),(150,-37),(140,-38),(135,-35),(129,-32),(115,-34)]),
}
def desk_globe(v):
    D = E + "decor/desk_globe"
    old = json.load(open(ROOT/D/"candidates/c02.json"))
    lay = {l["name"]: l for l in old["layers"]}
    globe = lay["Plastic"]["shapes"][0]
    sea = [s for s in globe["children"] if s["name"] == "sea" or s["name"].startswith(("meridian", "parallel"))]
    R, lon0 = .150, -40
    Rh = R + .0032
    def piece(n, c, pts2, rot):
        kids = []
        for i, p in enumerate(convex_parts(pts2)):
            kids.append(ext(f"p{i}", p, R*.35, R*1.2, c, axis="z"))
        return grp(n, [ball("skin", [0, 0, 0], 2*Rh, c), grp("outline", kids, mode="intersect")], rotate=rot)
    lands = []
    for n, (c, (clon, clat), pts) in LAND.items():
        f, p0 = math.radians, math.radians(clat)
        q = []
        for lon, lat in pts:
            d, a = f(lon - clon), f(lat)
            q.append((round(Rh*math.cos(a)*math.sin(d), 5), round(Rh*(math.cos(p0)*math.sin(a) - math.sin(p0)*math.cos(a)*math.cos(d)), 5)))
        lands.append(piece(n, c, simplify(q, 3e-5 if n == "namerica" else 1.3e-4), [-clat, clon - lon0, 0]))
    # Antarctica: a cap round the south pole, its peninsula reaching towards South America
    lands.append(grp("antarctica", [ball("skin", [0, 0, 0], 2*Rh, "#eef2f4"), grp("outline", [
        cyl("cap", [0, -R, .006], R*math.sin(math.radians(19)), .12, "#eef2f4", round=0),
        ext("peninsula", [(-.052, -.02), (-.072, .045), (-.058, .05), (-.022, .012)], -R*1.2, -R*.5, "#eef2f4", axis="y")], mode="intersect")]))
    globe["children"] = sea + lands
    finish(D, f"c0{v}", "Desk globe: sea-blue ball with raised continents cut to their real outlines, the Atlantic in front, tilted on its axis in a brass half meridian on a turned brass foot.",
           {"Plastic": "plastic", "Brass": "brass"}, [L("Plastic", [globe], .4), lay["Brass"]], hollow=("Plastic", "Brass"))


# ================================================================= food
def rnd(seed): return random.Random(seed).uniform
def fit(rng, a, b): return round(rng.uniform(a, b), 4)

def food(D, v, about, layers, mats, **k):
    t = tags(F+D, **k); t.pop("scale", None)
    t["layers"] = {n: {"material": m, **({"hollow": True} if n in k.get("hollow", ()) else {})} for n, m in mats.items()}
    t.pop("hollow", None)
    write(F+D, f"c0{v}", about, t, layers)

def disc(n, at, rx, rz, h, c, **k): return S("cylinder", n, at, [2*rx, h, 2*rz], c, **k)


def tortilla(v):
    u = random.Random(v)
    R, T = .105, .0064
    plate = [lathe("plate", [0, .009, 0], [[.085, -.009], [.11, -.006], [.135, .006], [.139, .009]], "#b98a5a"),
             lathe("well", [0, .012, 0], [[.085, -.006], [.11, -.001], [.130, .010]], "#c99b68", mode="sub"),
             grp("rings", [cyl("o", [0, .006, 0], .075, .004, "#8a6038"), cyl("i", [0, .006, 0], .071, .02, "#8a6038", mode="sub")])]
    CL, CL2 = "#f7f2e6", "#d9cfb8"
    cloth = [box("napkin", [0, .0195, 0], [.206, .006, .206], CL, rotate=[0, 24, 0], round=.05)]
    cloth += [box("hem", [0, .0215, 0], [.188, .02, .188], CL2, rotate=[0, 24, 0], mode="seam", blend=.0018),
              ball("ripple0", [.084, .0205, .052], [.075, .008, .016], CL, rotate=[0, 62, 0], blend=.006), ball("ripple1", [-.070, .0205, .072], [.070, .008, .015], CL, rotate=[0, -48, 0], blend=.006)]
    bread = []
    n = 8 if v == 2 else 5
    y = .027
    tops = ["#ffefc4", "#f8e2ac"]
    for i in range(n):
        top = i == n-1
        x, z = fit(u, -.006, .006), fit(u, -.006, .006)
        if top: x, z = 0, 0
        kids = [disc("round", [0, 0, 0], R*fit(u, .96, 1.02), R*fit(u, .93, .99), T, tops[i % 2], round=.7),
                disc("lobe", [fit(u, -.012, .012), 0, fit(u, -.012, .012)], R*.9, R*.88, T*.9, tops[i % 2], round=.7)]
        bread.append(grp(f"tortilla{i}", kids, at=[x, y, z], rotate=[fit(u, -1.2, 1.2), fit(u, 0, 180), fit(u, -1.2, 1.2)], blend=.002))
        y += T*.86
    y += T*.14
    def spot(j, x, z, r, c, h=.0024):
        return disc(f"spot{j}", [x, y - .0008, z], r, r*fit(u, .6, 1), h, c, rotate=[0, fit(u, 0, 180), 0], round=.6)
    spots = [(-.052, -.028, .0095), (.012, -.050, .008), (.047, -.012, .0105), (-.012, .008, .007), (-.058, .030, .0075), (.030, .040, .009), (-.020, .058, .0065), (.065, .032, .006), (-.028, -.066, .006)]
    for j, (x, z, r) in enumerate(spots):
        bread.append(grp(f"blister{j}", [spot(f"{j}_{k}", x+fit(u, -.6, .6)*r, z+fit(u, -.6, .6)*r, r*fit(u, .45, .75), "#b9712f" if k else "#d79b4e", .0018+k*.0002) for k in range(3)]))
    for j in range(34):
        a, q = fit(u, 0, 6.28), math.sqrt(fit(u, 0, 1))*.088
        bread.append(spot(f"f{j}", q*math.cos(a), q*math.sin(a), fit(u, .0017, .0034), u.choice(["#c99758", "#b77d3c", "#d9ad6c"])))
    if v == 3:
        # one more folded in quarters, leaning on the stack
        bread.append(grp("folded", [disc("d", [0, 0, 0], .095, .095, .016, "#f0dcae", round=.6), box("q", [.06, 0, .06], [.12, .1, .12], "#f0dcae", mode="intersect", round=.05),
                                    box("layer", [.05, 0, .05], [.3, .004, .3], "#c9a468", mode="seam", blend=.003)]
                         + [ball(f"s{j}", [fit(u, .015, .06), .008, fit(u, .015, .06)], [.01, .003, .008], "#b06f30") for j in range(6)],
                         at=[.02, y+.01, -.02], rotate=[0, 8, 4]))
    food("tortilla", v, "Tortilla: a stack of thin, slightly uneven flat rounds with toasted brown blisters, on a folded linen napkin in a shallow brown dish.",
         [L("Ceramic", plate, .5), L("Cloth", cloth, .95), L("Bread", bread, .85)], {"Ceramic": "ceramic", "Cloth": "cloth", "Bread": "bread"})


def fib(n):
    for i in range(n):
        y = 1 - 2*(i+.5)/n; q = math.sqrt(1-y*y); a = i*2.39996
        yield (q*math.cos(a), y, q*math.sin(a))


def cantaloupe(v):
    u = random.Random(v)
    R = .075
    RIND, NET, GRN = "#c3b27c", "#efe3bc", "#7f9150"
    at = [-.030, R*.96, -.035]
    melon = [ball("body", [0, 0, 0], [2*R, 2*R*.96, 2*R], RIND)]
    pts = list(fib(200 if v == 2 else 90))
    cell = .0110 if v == 2 else .016
    melon += [grp("net", [ball(f"n{i}", [x*R*1.0+fit(u, -.002, .002), y*R*.96+fit(u, -.002, .002), z*R+fit(u, -.002, .002)], 2*cell*fit(u, .7, 1.05), NET) if True else None], mode="seam", blend=.0017)
              for i, (x, y, z) in enumerate(pts)]
    melon += [box(f"rib{i}", [0, 0, 0], [.0045, .4, .4], GRN, mode="seam", blend=.0035, rotate=[0, 180*i/5+11, 0]) for i in range(5)]
    melon += [ball("navel", [0, R*.96, 0], [.030, .008, .030], "#a99a62")]
    stem = spl("stem", [(0, R*.93, 0, .007), (.001, R+.007, 0, .0045), (.005, R+.016, .002, .004), (.012, R+.021, .003, .0048)], "#8a9a48")
    fruit = [grp("melon", melon+[stem], at=at)]
    # the slice: a crescent standing on its rind, cut face to the front
    Ro = .082
    cav = lambda c, g=0: ball("cavity", [0, .030, 0], [1.74*Ro+g, 1.36*Ro+g, 1.5*Ro], c, mode="sub")
    def clip(c): return [box("faces", [0, 0, 0], [.4, .4, .040], c, mode="intersect", round=.04),
                         box("top", [0, -.1+.014, 0], [.4, .2, .4], c, mode="intersect")]
    def shell(n, ro, ri, c):
        return grp(n, [ball("o", [0, 0, 0], 2*ro, c), ball("i", [0, 0, 0], 2*ri, c, mode="sub")] + clip(c))
    slice_ = [shell("skin", Ro, Ro-.0045, "#cdbd84"), shell("green", Ro-.0045, Ro-.011, "#a9c35c"),
              grp("flesh", [ball("o", [0, 0, 0], 2*(Ro-.011), "#ff9a48"), cav("#ffbd70")] + clip("#ff9a48"))]
    # skin net, seeds and pulp along the cavity
    slice_.append(grp("skinnet", [grp("s", [ball("o", [0, 0, 0], 2*Ro+.001, "#cdbd84")] + clip("#cdbd84"))]))
    slice_[-1] = grp("skin_lines", [box("l", [0, 0, 0], [.0022, .4, .4], NET, rotate=[0, 0, a]) for a in range(-70, 71, 14)] , mode="seam", blend=.0012)
    slice_.insert(1, slice_.pop())
    for i in range(11):
        a = math.radians(-58 + i*11.6)
        x, y = .87*Ro*math.sin(a), .030 - .68*Ro*math.cos(a)
        if y < .004:
            slice_.append(ball(f"pulp{i}", [x, y, .012], [.013, .007, .014], "#ef7f2c", rotate=[0, 0, math.degrees(a)*.7]))
            slice_.append(ball(f"seed{i}", [x+fit(u, -.003, .003), y+.003, .017-.006*(i % 2)], [.0095, .0046, .0048], "#f6e2ae", rotate=[0, 0, math.degrees(a)*.7+fit(u, -25, 25)]))
    low = Ro*math.cos(math.radians(14))
    fruit.append(grp("slice", slice_, at=[.066, Ro-.001, .062], rotate=[-16, -14, 0]))
    food("cantaloupe", v, "Cantaloupe: a netted tan melon with green grooves and a short stem, and a crescent slice standing on its rind in front, orange flesh, green edge and seeds.",
         [L("Fruit", fruit, .75)], {"Fruit": "fruit"})


def chip(n, at, rx, rz, c, rim, rot, dish):
    """A thin fried slice: a curled shell with an uneven outline, one side flipped up, toasted freckles."""
    Rb = (rx*rx)/(2*dish)
    shell = [ball("o", [0, Rb, 0], 2*Rb, c), ball("i", [0, Rb, 0], 2*(Rb-.0052), c, mode="sub")]
    outline = grp("outline", [disc("a", [-rx*.14, dish, 0], rx*.86, rz, dish*2+.012, c), disc("b", [rx*.32, dish, rz*.16], rx*.68, rz*.80, dish*2+.012, c)], mode="intersect")
    kids = [grp("slice", shell + [outline])]
    return grp(n, kids, at=at, rotate=rot)


def crisps(v):
    u = random.Random(v+9)
    GOLD = ["#ffd95c", "#ffca44", "#ffe378", "#f9bd38"]
    layers, chips = [], []
    def one(n, x, y, z, tx, ty, tz, s=1.0):
        return chip(n, [x, y, z], .031*s*fit(u, .9, 1.1), .025*s*fit(u, .9, 1.1), u.choice(GOLD), "#cf8a22", [tx, ty, tz], fit(u, .0045, .0075))
    if v == 2:
        RED = "#c23b33"
        bowl = [lathe("out", [0, .034, 0], [[.045, -.034], [.052, -.029], [.052, -.024], [.083, -.012], [.104, .010], [.112, .030], [.114, .034]], RED),
                lathe("in", [0, .040, 0], [[.040, -.028], [.072, -.018], [.094, .002], [.104, .029]], "#f4eee2", mode="sub"),
                grp("lip", [cyl("o", [0, .066, 0], .1155, .007, "#f4eee2", round=.8), cyl("i", [0, .066, 0], .104, .03, "#f4eee2", mode="sub")])]
        layers.append(L("Ceramic", bowl, .25))
        for ring, (n, r, y, tilt) in enumerate([(8, .070, .045, 30), (7, .060, .062, 24), (6, .043, .076, 18), (3, .020, .090, 10)]):
            for i in range(n):
                a = 2*math.pi*(i + .5*ring)/n + fit(u, -.2, .2)
                # outer edge raised, turned about its own radius
                chips.append(one(f"c{ring}_{i}", round(r*math.cos(a), 4), y+fit(u, -.004, .004), round(r*math.sin(a), 4), fit(u, -14, 14), round(-math.degrees(a), 1), tilt+fit(u, -18, 18)))
        chips.append(one("crown", .004, .103, .006, 8, 30, -10, 1.05))
        chips.append(lathe("mound", [0, .058, 0], [[.040, -.040], [.070, -.024], [.076, -.010], [.056, .010], [.030, .028], [0, .038]], "#e0ab38"))
        food("crisps", v, "Crisps: a red bowl heaped high with thin, curled golden potato slices, a few fallen beside it.",
             layers + [L("Food", chips, .55)], {"Ceramic": "ceramic", "Food": "food"}, hollow=("Food",))
    else:
        SIL, SIL2 = "#d5dae0", "#aab1ba"
        H = .235
        bag = [ext("side", [(-.004, .006), (.004, .006), (.030, .045), (.036, .12), (.027, .19), (.004, .224), (-.004, .224), (-.027, .19), (-.036, .12), (-.030, .045)], -.09, .09, SIL, soft=.012),
               ext("front", [(-.078, .0), (.078, .0), (.066, .06), (.070, .17), (.078, H), (-.078, H), (-.070, .17), (-.066, .06)], -.06, .06, SIL, axis="z", soft=.008, mode="intersect")]
        bag += [ball(f"dent{i}", [x, y, z], [sx, sy, .012], SIL2, mode="sub", blend=.006, rotate=[0, 0, r]) for i, (x, y, z, sx, sy, r) in enumerate([(-.035, .06, .038, .05, .012, 30), (.04, .075, .037, .04, .01, -40), (.02, .175, .034, .06, .011, 15), (-.04, .16, .036, .018, .06, -12)])]
        seals = [box(f"seal{i}", [0, y, 0], [.158, .020, .007], SIL, round=.1) for i, y in enumerate((.011, H-.010))]
        seals += [grp(f"crimp{i}", [box("r", [0, 0, 0], [.0028, .016, .03], SIL2)], at=[0, y, 0], mode="seam", blend=.0016, repeat=lin(22, 1, 1, .0068, 0, 0)) for i, y in enumerate((.011, H-.010))]
        layers.append(L("Foil", [grp("bag", bag), grp("seals", seals)], .28, .85))
        chips = [one("a", .055, .004, .060, 0, 20, 4, 1.1), one("b", .010, .001, .075, 0, -40, 0), one("c", .040, .014, .072, 22, 60, -12), one("d", -.050, .002, .062, 0, 80, 6), one("e", .085, .001, .030, 0, -15, 0, .9)]
        food("crisps", v, "Crisps: a silver foil bag with crimped seals, a few golden crisps spilled at its foot.",
             layers + [L("Food", chips, .55)], {"Foil": "aluminium", "Food": "food"}, hollow=("Foil",))


def twist_stick(n, a, b, c, r=.0085, strands=4, pitch=.055):
    """A ridged twisted rope from a to b, designed four times larger (splines are at least 1 cm)."""
    k = 4.0
    d = [q-p for p, q in zip(a, b)]; Ln = math.sqrt(sum(x*x for x in d))
    yaw = math.degrees(math.atan2(d[0], d[2])); pit = -math.degrees(math.asin(d[1]/Ln))
    l, rh = Ln*k, r*.56*k
    steps = max(8, round(Ln/pitch*6))
    kids = [cyl("core", [0, 0, 0], r*.62*k, l+.02, c, axis="z")]
    for j in range(strands):
        ph = 2*math.pi*j/strands
        kids.append(spl(f"s{j}", [(rh*math.cos(ph+2*math.pi*Ln*i/steps/pitch), rh*math.sin(ph+2*math.pi*Ln*i/steps/pitch), -l/2-.03+(l+.06)*i/steps, r*.47*k) for i in range(steps+1)], c))
    kids.append(box("ends", [0, 0, 0], [1, 1, l], "#5a382e", mode="intersect"))
    kids.append(cyl("hole", [0, 0, 0], r*.2*k, l+.2, "#1f100d", axis="z", mode="sub"))
    return grp(n, kids, at=[round((p+q)/2, 4) for p, q in zip(a, b)], rotate=[round(pit, 2), round(yaw, 2), 0], size=1/k)


def licorice(v):
    C, C2 = "#452824", "#56322b"
    if v == 2:
        sticks = [((-.082, .0085, -.026), (.070, .0085, -.040)), ((-.074, .0085, -.004), (.082, .0085, -.014)), ((-.085, .0085, .022), (.066, .0085, .012)),
                  ((-.060, .0235, -.022), (.084, .0235, -.028)), ((-.072, .0235, .004), (.074, .0235, .006)),
                  ((-.040, .0125, .058), (.048, .040, -.052))]
        kids = [twist_stick(f"stick{i}", a, b, C if i % 2 else C2) for i, (a, b) in enumerate(sticks)]
    else:
        kids = [twist_stick("stick0", (-.02, .0085, -.035), (.08, .0085, -.005), C), twist_stick("stick1", (-.03, .0085, .000), (.075, .0085, .035), C2),
                twist_stick("stick2", (.00, .0235, -.030), (.065, .0235, .030), C)]
        pts = []
        for i in range(34):
            a = i*math.pi/4.5; q = .008 + .0083*a/(2*math.pi)*1.0
            pts.append((round((-.050+q*math.cos(a))*4, 4), .024, round((.012+q*math.sin(a))*4, 4), .0165))
        kids.append(grp("wheel", [spl("coil", pts, C), ball("middle", [-.2, .024, .048], .05, C2)], size=.25))
    food("licorice", v, "Licorice: black twisted ropes with ridged spirals and cut ends, piled crosswise.", [L("Sugar", kids, .22)], {"Sugar": "sugar"})


def caramel(v):
    u = random.Random(v)
    C, C2, P = "#e08a2c", "#d27c22", "#e59a3d"
    s = .025
    def cube(n, x, y, z, yaw, c=C):
        return grp(n, [box("block", [0, 0, 0], [s, s*.96, s], c, round=.3),
                       ball("soft", [0, s*.36, 0], [s*.9, s*.30, s*.9], c, blend=.004)], at=[x, y, z], rotate=[0, yaw, 0])
    def pool(n, x, z, parts):
        return grp(n, [disc(f"p{i}", [x+dx, .0019, z+dz], rx, rz, .0038, C2, round=.9) for i, (dx, dz, rx, rz) in enumerate(parts)], blend=.009)
    if v == 2:
        spots = [(-.021, .006, 14), (.017, .017, -22), (.012, -.018, 34)]
        kids = [cube(f"cube{i}", x, s*.48+.002, z, a) for i, (x, z, a) in enumerate(spots)]
        kids.append(cube("cube_top", .000, s*1.44+.001, .001, 8, "#d98a30"))
    else:
        kids = [cube("cube0", -.018, s*.48+.002, .000, 20), cube("cube1", .014, s*.48+.002, .012, -15), cube("cube2", -.003, s*1.43+.001, .005, 40, "#d98a30")]
    kids += [pool(f"pool{i}", x, z, [(0, 0, .019, .017), (fit(u, -.012, .012), .012, .010, .008), (.013, fit(u, -.008, .008), .008, .011)]) for i, (x, z) in enumerate([(-.020, .008), (.018, .016), (.012, -.016)])]
    # one wrapped piece with twisted ends
    wx, wz = .034, .034
    W = "#f3e7c4"
    paper = [grp("wrapper", [box("wrap", [0, .0062, 0], [.020, .0124, .015], "#f0c878", round=.3),
                             grp("ends", [ext("fan", [(.009, .0062), (.022, -.0002), (.020, .0062), (.022, .0128)], -.006, .006, W, axis="z", soft=.0008),
                                          box("pleat", [.019, .0062, 0], [.012, .03, .0016], W, mode="seam", blend=.0012, repeat=lin(1, 1, 2, 0, 0, .0045))], mirror="x"),
                             box("band", [0, .0062, 0], [.0022, .03, .03], W, mode="seam", blend=.001)], at=[wx, 0, wz], rotate=[0, -35, 0])]
    food("caramel", v, "Caramel: glossy soft cubes piled in their own melted puddles, one still in a twisted paper wrapper.",
         [L("Sugar", kids, .18), L("Paper", paper, .6)], {"Sugar": "sugar", "Paper": "paper"})


def cornbread(v):
    u = random.Random(v)
    CR, CR2, IN, IN2 = "#e2982e", "#f0ae3a", "#ffdc62", "#e0ab3a"
    plate = [lathe("plate", [0, .007, 0], [[.065, -.007], [.080, -.005], [.100, .004], [.103, .007]], "#f1efe8"),
             lathe("well", [0, .011, 0], [[.070, -.005], [.082, -.002], [.096, .006]], "#f8f6f0", mode="sub"),
             grp("ring", [cyl("o", [0, .0058, 0], .074, .002, "#d8d4c8"), cyl("i", [0, .0058, 0], .071, .02, "#d8d4c8", mode="sub")])]
    def piece(n, w, h, d, at, yaw, cross):
        kids = [box("crumb", [0, h*.44, 0], [w, h*.88, d], IN, round=.07)]
        # pores in the four cut sides
        for j in range(int(70*w/.1)):
            face = j % 4; q = fit(u, -.42, .42); y = fit(u, .10, .72)*h; r = fit(u, .0022, .0062)
            x, z = [(q*w, d/2), (w/2, q*d), (q*w, -d/2), (-w/2, q*d)][face]
            kids.append(ball(f"pore{j}", [round(x, 4), round(y, 4), round(z, 4)], [r, r*.75, r], IN2, mode="sub", blend=.001))
        kids.append(box("base_crust", [0, .002, 0], [w+.0016, .0045, d+.0016], "#c07a24", round=.3))
        if cross:
            kids += [grp(f"top{i}", [box("t", [0, 0, 0], [w/2+.001, .013, d/2+.001], CR, round=.35), ball("dome", [0, .001, 0], [w*.49, .017, d*.49], CR, blend=.008)]
                                    + [ball(f"g{k}", [fit(u, -.018, .018), .0088, fit(u, -.018, .018)], [fit(u, .004, .008), .0025, fit(u, .004, .008)], u.choice([CR2, "#c2741c", "#f0b44a"])) for k in range(12)], at=[sx*(w/4+.0002), h*.90, sz*(d/4+.0002)])
                     for i, (sx, sz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)])]
        else:
            kids += [box("top", [0, h*.90, 0], [w+.002, .013, d+.002], CR, round=.3), ball("dome", [0, h*.91, 0], [w*.85, .017, d*.85], CR2, blend=.006)]
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    if v == 2:
        bread = [piece("square", .100, .058, .100, [0, .0055, -.004], 28, True)]
    else:
        bread = [piece("back", .068, .046, .068, [-.028, .0055, -.014], 14, False), piece("front", .068, .046, .068, [.030, .0055, .022], -26, False),
                 piece("top", .058, .040, .058, [-.008, .056, .000], 40, False)]
    for j in range(16):
        a = fit(u, .2, 2.9); q = fit(u, .068, .088); r = fit(u, .003, .0065)
        bread.append(box(f"bit{j}", [round(q*math.cos(a), 4), .0065, round(q*math.sin(a), 4)], [r, r*.7, r*.8], u.choice([IN, CR2]), round=.5, rotate=[0, fit(u, 0, 90), 0]))
    food("cornbread", v, "Cornbread: a tall square of golden crumbly bread with a browned domed top scored in four, on a white plate with crumbs.",
         [L("Ceramic", plate, .2), L("Bread", bread, .85)], {"Ceramic": "ceramic", "Bread": "bread"})


def rosemary(n, at, yaw, u, L_=.07):
    kids = [spl("stem", [(-L_/2, .004, 0, .01*.25), (0, .006, .003, .01*.25), (L_/2, .008, 0, .01*.25)], "#5d6b2c")]
    kids = [rod("stem", (-L_/2, .004, 0), (L_/2, .006, 0), .0022, "#6d7434")]
    for i in range(9):
        x = -L_/2 + L_*(i+.6)/10
        for s in (-1, 1):
            kids.append(ball(f"n{i}_{s}", [round(x+.005, 4), .0055, s*.0062], [.016, .0036, .0042], "#4f7a34" if i % 2 else "#66923f", rotate=[0, -s*38+fit(u, -8, 8), 0]))
    return grp(n, kids, at=at, rotate=[0, yaw, 0])


def meatloaf(v):
    u = random.Random(v)
    CR, CR2, CR3, IN = "#bc4a22", "#dc6a28", "#8c331a", "#c48a6c"
    W, H, Ln = .100, .074, .150
    sec = [(-.046, 0), (.046, 0), (.052, .018), (.050, .046), (.038, .064), (.018, .073), (-.018, .073), (-.038, .064), (-.050, .046), (-.052, .018)]
    inner = [(x*.87, .005+y*.86) for x, y in sec]
    def speck(n, z, k, sc=1.0):
        out = []
        for j in range(k):
            x, y = fit(u, -.034, .034)*sc, fit(u, .012, .055)*sc
            out.append(ball(f"{n}{j}", [x, y, z], [fit(u, .004, .009), fit(u, .003, .007), .0026], u.choice(["#8a5240", "#d39c80", "#94593f", "#7c4634", "#c98f72"])))
        return out
    def lumps(k, z0, z1):
        out = []
        for j in range(k):
            a = fit(u, -1.35, 1.35); z = fit(u, z0, z1)
            x = .048*math.sin(a); y = .040 + .033*math.cos(a)
            out.append(ball(f"lump{j}", [round(x, 4), round(y, 4), round(z, 4)], [fit(u, .008, .014), fit(u, .0045, .0075), fit(u, .008, .014)], u.choice([CR, CR2, CR2, CR3]), rotate=[0, 0, round(-math.degrees(a), 1)]))
        return out
    loaf = [grp("crust", [ext("section", sec, -Ln/2, Ln/2, CR, axis="z", soft=.012),
                          ext("side", [(-.072, 0), (.085, 0), (.085, .100), (-.040, .100), (-.066, .060)], -.07, .07, CR, soft=.022, mode="intersect")]),
            ext("meat", inner, Ln/2-.012, Ln/2+.0022, IN, axis="z", soft=.004)] + speck("s", Ln/2+.0018, 44) + lumps(100, -Ln/2+.018, Ln/2-.006)
    loaf += [ball(f"side{j}", [(.0505 if j % 2 else -.0505), fit(u, .012, .048), fit(u, -.045, .065)], [.0055, fit(u, .007, .012), fit(u, .008, .013)], u.choice([CR, CR2, CR3])) for j in range(30)]
    loaf = grp("loaf", loaf, at=[.030, .010, -.030], rotate=[0, -28, 0])
    T = .015
    def slice_(n, at, rot):
        kids = [ext("crust", sec, -T/2, T/2, CR3, axis="z", soft=.004), ext("meat", inner, -T/2-.0016, T/2+.0016, IN, axis="z", soft=.002)] + speck("s", T/2+.0016, 30)
        kids += [ball(f"rim{j}", [round(.048*math.sin(a), 4), round(.040+.031*math.cos(a), 4), 0], [.011, .009, T*.9], CR2 if j % 2 else CR) for j, a in enumerate([-1.3, -.9, -.5, -.15, .2, .55, .9, 1.25])]
        inner_ = grp("turn", kids, at=[0, -H/2, 0])
        return grp(n, [inner_], at=at, rotate=rot)
    if v == 2:
        slices = [slice_("slice0", [-.040, .0335, .026], [-64, 14, 0]), slice_("slice1", [-.060, .0235, .056], [-76, 24, 0])]
    else:
        slices = [slice_("slice0", [-.052, .0475, .022], [-6, 30, 0]), slice_("slice1", [-.030, .0195, .062], [-88, 12, 0])]
    herbs = [rosemary("sprig_top", [.038, .0835, -.045], 62, u, .060), rosemary("sprig_plate", [.095, .012, .040], 55, u, .075)]
    rx, rz = .155, .112
    ov = lambda n, y, gx, h, c, **k: disc(n, [0, y, 0], rx-gx, rz-gx, h, c, **k)
    plate = [ov("base", .0065, 0, .013, "#e9e2d0", round=.35), ov("well", .016, .012, .012, "#f2ecdc", mode="sub", round=.3),
             grp("rim", [ov("o", .0128, .001, .003, "#b0824e"), ov("i", .0128, .008, .02, "#b0824e", mode="sub")])]
    food("meatloaf", v, "Meatloaf: a domed loaf with a lumpy red glazed crust, the cut end showing speckled meat, two slices laid before it and rosemary, on an oval plate.",
         [L("Ceramic", plate, .25), L("Food", [loaf] + slices + herbs, .5)], {"Ceramic": "ceramic", "Food": "food"})


def stew(v):
    u = random.Random(v)
    CREAM, TAN = "#e4d8bc", "#a87a48"
    bowl = [lathe("out", [0, .040, 0], [[.042, -.040], [.048, -.035], [.049, -.032], [.072, -.016], [.086, .010], [.092, .040]], CREAM),
            lathe("in", [0, .046, 0], [[.035, -.034], [.062, -.020], [.077, .002], [.083, .036]], "#efe6d0", mode="sub"),
            grp("lip", [cyl("o", [0, .079, 0], .0932, .006, TAN, round=.8), cyl("i", [0, .079, 0], .083, .03, TAN, mode="sub")])]
    food_ = [lathe("base", [0, .036, 0], [[.034, -.024], [.060, -.012], [.074, .006], [.079, .022]], "#9a4418")]
    def beef(n, x, y, z, s):
        return grp(n, [box("chunk", [0, 0, 0], [s, s*.72, s*.86], "#7d3b1f", round=.35), ball("knob", [s*.24, s*.2, s*.1], [s*.66, s*.46, s*.6], "#8f4826", blend=.004),
                       box("grain", [0, 0, 0], [.0018, s*2, s*2], "#5a2814", mode="seam", blend=.0016, rotate=[0, 35, 20], repeat=lin(3, 1, 1, s*.3, 0, 0))], at=[x, y, z], rotate=[fit(u, -16, 16), fit(u, 0, 180), fit(u, -16, 16)])
    def carrot(n, x, y, z):
        return grp(n, [cyl("round", [0, 0, 0], .0135, .012, "#f58a1f", round=.3), cyl("heart", [0, .0055, 0], .006, .0026, "#ffb24a", round=.5)], at=[x, y, z], rotate=[fit(u, -30, 30), 0, fit(u, -30, 30)])
    def potato(n, x, y, z):
        return box(n, [x, y, z], [.026, .020, .023], "#f2cf7a", round=.4, rotate=[fit(u, -20, 20), fit(u, 0, 90), fit(u, -20, 20)])
    P = {"beef": [(-.030, .070, .014), (.012, .074, .030), (.006, .072, -.022), (.044, .068, -.010), (-.050, .064, -.020), (-.008, .082, .004)],
         "carrot": [(-.052, .068, .024), (-.014, .066, .052), (.050, .067, .032), (.028, .076, .006), (-.020, .068, -.048), (.030, .064, -.048)],
         "potato": [(-.034, .072, -.018), (.030, .067, .050), (.058, .064, .006), (-.046, .063, .048)]}
    if v == 3:
        P = {"beef": [(-.028, .068, .020), (.026, .070, .022), (.000, .070, -.028), (-.048, .064, -.018), (.050, .064, -.016)],
             "carrot": [(.000, .072, .048), (-.056, .065, .018), (.052, .065, .024), (-.022, .070, -.010), (.022, .070, -.046), (-.026, .064, -.048), (.004, .082, .000)],
             "potato": [(.024, .074, -.006), (-.030, .068, .048), (.032, .066, .048)]}
    for kind, f in (("beef", None), ("carrot", carrot), ("potato", potato)):
        for i, (x, y, z) in enumerate(P[kind]):
            food_.append(beef(f"beef{i}", x, y, z, fit(u, .029, .035)) if f is None else f(f"{kind}{i}", x, y, z))
    food_ += [ball(f"pea{i}", [x, y, z], .0115, "#8fbf3a") for i, (x, y, z) in enumerate([(-.006, .074, .026), (.004, .071, .048), (.036, .074, -.026), (-.052, .068, .002), (.014, .080, -.010), (-.022, .073, .034), (.052, .066, -.030), (-.004, .072, -.050)])]
    # parsley
    for i, (a, x, z) in enumerate([(0, -.004, .000), (72, .006, .004), (150, -.010, .008), (215, .000, -.006), (290, .009, -.003), (40, -.008, -.004)]):
        food_.append(ball(f"leaf{i}", [-.004+x, .092+.001*(i % 3), .012+z], [.014, .0045, .008], "#3f7a2c" if i % 2 else "#59973a", rotate=[fit(u, -20, 20), a, fit(u, -15, 25)]))
    for f_ in food_[1:]: f_["at"] = [f_["at"][0], round(f_["at"][1]+.007, 4), f_["at"][2]]
    spoon = [grp("handle", [box("bar", [.045, 0, 0], [.09, .0065, .014], "#c59054", round=.6), ball("end", [.086, 0, 0], [.028, .008, .021], "#c59054")], at=[.030, .072, -.008], rotate=[0, 12, 29]),
             ball("scoop", [.028, .063, -.008], [.042, .016, .030], "#a8743c", rotate=[0, 12, 26])]
    t = json.load(open(ROOT/(F+"stew")/"meta.json"))["tags"]
    so = t["sockets"]; so["stew"].update(at=[0, .060, 0], size=.155)
    food("stew", v, "Stew: a cream stoneware bowl with a tan lip heaped with beef chunks, carrot rounds, potato, peas and parsley over thick brown ragout, a wooden spoon in it.",
         [L("Ceramic", bowl, .25), L("Food", food_, .35), L("Wood", spoon, .6)], {"Ceramic": "ceramic", "Food": "food", "Wood": "wood"}, sockets=so)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, _, v = a.partition(":")
        globals()[n](int(v or 2))
