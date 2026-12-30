"""Sheet 20, rows 3 and 4: vegetables, herbs, nuts, fruit."""
import math, random, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

KITCHEN = {"mount": "surface", "setting": ["kitchen"]}


def turn(p, rot):
    """A point turned as Geode turns a group: x, then y, then z."""
    x, y, z = p; a, b, c = map(math.radians, rot)
    y, z = y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a)
    x, z = x*math.cos(b)+z*math.sin(b), -x*math.sin(b)+z*math.cos(b)
    x, y = x*math.cos(c)-y*math.sin(c), x*math.sin(c)+y*math.cos(c)
    return [x, y, z]
def add(a, b): return P(*[p+q for p, q in zip(a, b)])


def leaf(n, base, L, W, c, pitch=0, yaw=0, roll=0, dome=None, t=.0046, teeth=0, rib=None, notch=.055):
    """Curved pointed leaf from its base along +z (after yaw), arched up; pitch<0 lifts the tip."""
    d = L*.14 if dome is None else dome; a, h = W/2, L/2
    R = (h*h+d*d)/(2*d); Rc = (a*a+h*h)/(2*a)
    kids = [ball("skin", [0, d-R, h], 2*R, c), ball("under", [0, d-R, h], 2*(R-t), c, mode="sub"),
            cyl("left", [Rc-a, 0, h], Rc+.0009, 4*(d+.01), c, mode="intersect", blend=.0018), cyl("right", [a-Rc, 0, h], Rc+.0009, 4*(d+.01), c, mode="intersect", blend=.0018),
            bx("keep", -W, W, -W, d+.01, -.003, L*.93, c, mode="intersect", blend=.0025)]
    for i in range(teeth):
        z = L*(.24+.5*i/max(1, teeth-1)) if teeth > 1 else L*.55; x = math.sqrt(Rc*Rc-(z-h)**2)-(Rc-a); r = L*notch
        kids.append(cyl(f"notch{i}", [x+r*.55, 0, z+r*.25], r, 4*(d+.01), c, mode="sub", mirror="x"))
    g = [grp("blade", kids)]
    if rib:
        y = lambda z: d-R+math.sqrt(R*R-(z-h)**2)
        zs = [0, L*.3, L*.62, L*.86]
        g += [rod(f"rib{i}", [0, y(u)-t*.15, u], [0, y(v)-t*.15, v], t*.42, rib, round_=1) for i, (u, v) in enumerate(zip(zs, zs[1:]))]
    return grp(n, g, at=P(*base), rotate=[pitch, yaw, roll])


def seeds(n, spots, z, c, l, w):
    return [ball(f"{n}{i}", [x, y, z], [w, l, w*.8], c, rotate=[0, 0, a]) for i, (x, y, a) in enumerate(spots)]


def halfsquash(prof, at, tilt, yaw, rind, flesh, pulp, seed, cav, skin=.004):
    """Half of a turned fruit, its cut face towards +z, leaning back by tilt. cav: (y centre, width, height) of the seed hollow."""
    inner = [P(max(r-skin, .002), skin+y*(prof[-1][1]-2*skin)/prof[-1][1]) for r, y in prof]
    big = max(r for r, _ in prof)+.01; top = prof[-1][1]
    cut = lambda n, z, col: bx(n, -big, big, -.02, top+.02, -big, z, col, mode="intersect")
    cy, cw, ch = cav
    a = grp("rind", [lathe("out", [0, 0, 0], prof, rind), lathe("in", [0, 0, 0], inner, rind, mode="sub"), cut("cut", 0, rind)])
    b = grp("flesh", [lathe("meat", [0, 0, 0], inner, flesh), cut("cut", .0012, flesh), ball("hollow", [0, cy, .002], [cw, ch, cw*.6], pulp, mode="sub")])
    pulpy = grp("pulp", [ball("bed", [0, cy, -cw*.3+.001], [cw*.86, ch*.9, cw*.22], pulp), bx("mid", -cw*.05, cw*.05, cy-ch*.46, cy+ch*.42, -cw*.3, .0008, flesh, round=.3)])
    sp = [(sx*cw*u, cy+ch*v, sx*r) for sx in (-1, 1) for u, v, r in ((.2, .24, 20), (.3, .06, -5), (.19, -.1, 25), (.28, -.24, -20), (.14, .08, -30))]
    s = grp("seeds", seeds("seed", sp, -cw*.17, seed, ch*.13, cw*.11))
    low = min(y*cs(tilt)-r*sn(tilt) for r, y in prof)
    wrap = lambda n, g: grp(n, [g], at=P(at[0], at[1]-low, at[2]), rotate=[-tilt, yaw, 0])
    return wrap("half_rind", a), wrap("half_flesh", b), wrap("half_pulp", pulpy), wrap("half_seeds", s)


def stalk(n, pts, r, c):
    return bent(n, pts, r, c, f=.02, seg=3)


@piece("cherry_tomatoes")
def cherry_tomatoes():
    # truss about 15 cm long, tomatoes 3.6 cm; one half tomato in front, cut side up
    R_, R2, G, G2, F, SE = "#c92a1c", "#d63a20", "#4f7a2c", "#628c36", "#e8634a", "#f0cf7a"
    spots = [(-.052, .000, .008), (-.020, .000, .030), (.016, .001, .012), (-.028, .001, -.022), (.040, .002, -.022), (.004, .004, -.038)]
    fr, green = [], []
    vine = [(-.02, .047, .004), (.0, .050, -.008), (.02, .052, -.022), (.048, .058, -.038), (.064, .056, -.048)]
    for i, (x, y, z) in enumerate(spots):
        d = .037 if i % 3 else .034
        fr.append(ball(f"t{i}", [x, y+d*.47, z], [d, d*.94, d], R2 if i % 2 else R_))
        top = [x, y+d*.93, z]
        for k in range(5):
            a = k*math.tau/5+i
            green.append(rod(f"sep{i}_{k}", top, [x+.012*math.cos(a), top[1]+.001+(.003 if k % 2 else -.0015), z+.012*math.sin(a)], .0017, G2, round_=1))
        v = min(vine, key=lambda p: math.dist((p[0], p[2]), (x, z)))
        green.append(stalk(f"ped{i}", [top, ((x+v[0])/2, max(top[1], v[1])+.009, (z+v[2])/2), v], .0018, G))
    green.append(stalk("vine", vine, .0028, G))
    hx, hz = .050, .026
    cut = [grp("bowl", [ball("skin", [0, 0, 0], .037, R_), ball("core", [0, 0, 0], .032, R_, mode="sub"), bx("lower", -.03, .03, -.03, 0, -.03, .03, R_, mode="intersect")])]
    meat = [grp("meat", [ball("flesh", [0, 0, 0], .032, F), bx("lower", -.03, .03, -.03, .0008, -.03, .03, F, mode="intersect"),
                         ball("c0", [-.0075, .001, -.002], [.0095, .007, .017], F, mode="sub"), ball("c1", [.0075, .001, -.002], [.0095, .007, .017], F, mode="sub"), ball("c2", [0, .001, .0095], [.012, .007, .007], F, mode="sub")])]
    pips = [ball(f"pip{i}", [x, -.0022, z], [.0032, .0022, .0045], SE) for i, (x, z) in enumerate(((-.008, -.006), (-.007, .002), (.008, -.005), (.0075, .003), (-.002, .0095), (.003, .0095)))]
    w = lambda n, g: grp(n, g, at=[hx, .0165, hz], rotate=[32, 0, -12])
    return "Truss of six cherry tomatoes on the vine and one halved", [layer("Fruit", "fruit", fr+[w("half_skin", cut), w("half_meat", meat)], rough=.3), layer("Fruit_seeds", "fruit", [w("half_pips", pips)]), layer("Herb_vine", "herb", green)], KITCHEN


@piece("butternut_squash")
def butternut_squash():
    # whole one 27 cm high, 13 cm at the bulb; a half beside it showing flesh and seeds
    S0, S1, ST = "#eabd80", "#f2a62c", "#8f8250"
    prof = [[.028, 0], [.055, .008], [.066, .038], [.065, .072], [.056, .11], [.046, .14], [.043, .175], [.046, .215], [.040, .245], [.018, .262], [.008, .265]]
    whole = grp("whole", [lathe("body", [0, 0, 0], prof, S0)], at=[-.055, 0, -.015])
    stem = [grp("stem0", [lathe("s", [0, 0, 0], [[.014, .260], [.009, .268], [.008, .286], [.011, .292]], ST)], at=[-.055, 0, -.015])]
    hp = [[r*.95, y*.88] for r, y in prof]
    a, b, c, d = halfsquash(hp, [.068, 0, .03], 22, -8, "#d9a466", S1, "#cf761c", "#f3dca0", (.055, .074, .083), .004)
    st = grp("half_stem", [lathe("s", [0, 0, -.006], [[.009, .230], [.008, .246], [.010, .252]], ST)], at=a["at"], rotate=a["rotate"])
    return "Butternut squash, whole and halved with its seed hollow", [layer("Vegetable", "vegetable", [whole, a], rough=.55), layer("Vegetable_flesh", "vegetable", [b, c]), layer("Vegetable_seeds", "vegetable", [d]), layer("Vegetable_stem", "vegetable", stem+[st], rough=.8)], KITCHEN


def ribbed(n, H, R, k, c, c2=None, off=.42, w=.62, lean=8, blend=.004, start=0):
    """Ribbed round fruit: k upright lobes leaning in at the poles."""
    out = []
    for i in range(k):
        a = 360*i/k+start
        out.append(grp(f"rib{i}", [ball("lobe", [0, H*.5, R*off], [R*w, H*.98, R*(1-off)*2], c2 if c2 and i % 2 else c)], rotate=[0, a, 0], blend=blend if i else 0))
    out.append(ball("core", [0, H*.5, 0], [R*1.35, H*.84, R*1.35], c, blend=blend))
    return grp(n, out)


@piece("acorn_squash")
def acorn_squash():
    # 14 cm high, 15 cm across, dark green with an orange flank; half with seeds beside it
    G, OR, Y, ST = "#3d5e36", "#d8862a", "#f0b834", "#9a9058"
    H, R = .128, .074
    body = ribbed("body", H, R, 10, G, "#47693a", off=.45, w=.6, start=10)
    tip = lathe("tip", [0, 0, 0], [[.006, -.004], [.045, .022]], G, blend=.012)
    patch = grp("patch", [ribbed("over", H, R*1.008, 10, OR, "#b9801f", off=.45, w=.6, start=10), ball("where", [.052, .040, .052], [.085, .070, .085], OR, mode="intersect")])
    whole = grp("whole", [grp("b", [body, tip]), patch], at=[-.05, .006, -.025])
    stem = [grp("stem0", [lathe("s", [0, 0, 0], [[.019, H-.016], [.009, H-.004], [.008, H+.018], [.011, H+.026]], ST)], at=[-.05, .006, -.025], rotate=[0, 0, -5])]
    prof = [[.006, 0], [.032, .016], [.055, .045], [.061, .072], [.052, .100], [.032, .114], [.008, .117]]
    a, b, c, d = halfsquash(prof, [.064, 0, .045], 38, -12, "#3d5e36", Y, "#d98a1e", "#f5e2ac", (.062, .060, .068), skin=.0045)
    st = grp("half_stem", [lathe("s", [0, 0, -.005], [[.008, .110], [.006, .126], [.008, .131]], ST)], at=a["at"], rotate=a["rotate"])
    return "Acorn squash, ribbed and dark green with an orange flank, and one half", [layer("Vegetable", "vegetable", [whole, a], rough=.45), layer("Vegetable_flesh", "vegetable", [b, c]), layer("Vegetable_seeds", "vegetable", [d]), layer("Vegetable_stem", "vegetable", stem+[st], rough=.8)], KITCHEN


@piece("portobello_mushroom")
def portobello_mushroom():
    # cap 12 cm, lying tipped on its rim so the gills show; a cut slice beside it
    CAP, GILL, DARK, ST, CUT = "#b4855c", "#7a5644", "#4a3228", "#d9c3a2", "#efe3cc"
    out = [[.058, 0], [.062, .008], [.058, .022], [.044, .036], [.022, .044], [.004, .046]]
    cap = grp("cap", [lathe("dome", [0, 0, 0], out, CAP), lathe("under", [0, 0, 0], [[.054, -.004], [.050, .008], [.034, .020], [.012, .025], [.002, .026]], CAP, mode="sub")])
    gills = grp("gills", [grp("fin", [bx("blade", .012, .053, .005, .030, -.0011, .0011, GILL)], rotate=[0, 360*i/34, 0]) for i in range(34)] +
                [lathe("fit", [0, 0, 0], [[.055, .004], [.051, .012], [.035, .024], [.012, .029], [.002, .030]], GILL, mode="intersect")])
    bed = lathe("bed", [0, 0, 0], [[.044, .0155], [.030, .023], [.008, .029]], DARK)
    stemg = [lathe("stalk", [0, 0, 0], [[.015, -.052], [.018, -.046], [.0145, -.02], [.016, .010], [.021, .026]], ST), torus("skirt", [0, -.004, 0], .0155, .0032, ST, blend=.002)]
    tilt, at = [-68, 24, 0], [-.028, .058, -.018]
    w = lambda n, g: grp(n, g, at=at, rotate=tilt)
    # the slice: the section of a half mushroom, lying back with its face up
    def section(n, z0, z1, c, shrink=0):
        s = shrink
        return grp(n, [grp("head", [lathe("d", [0, 0, 0], [[.042-s, s], [.045-s, .007], [.040-s, .020], [.028-s, .029-s], [.004, .034-s]], c), lathe("u", [0, 0, 0], [[.032, -.004], [.026, .005], [.016, .009], [.002, .010]], c, mode="sub")]),
                       lathe("foot", [0, 0, 0], [[.011-s, -.038+s], [.0135-s, -.032], [.010-s, -.008], [.0125-s, .020]], c),
                       bx("slab", -.06, .06, -.05, .05, z0, z1, c, mode="intersect")])
    sl = [section("skin", -.022, 0, CAP), section("meat", -.020, .0016, CUT, .0032),
          grp("gill_l", [rod("g", [-.029, .002, .0012], [-.010, .0105, .0012], .0028, GILL, round_=1), rod("g2", [.029, .002, .0012], [.010, .0105, .0012], .0028, GILL, round_=1)])]
    w2 = lambda n, g: grp(n, g, at=[.040, .030, .030], rotate=[-34, -12, 28])
    return "Portobello mushroom tipped to show its gills, with a cut slice", [
        layer("Vegetable_cap", "vegetable", [w("cap0", [cap]), w2("slice_skin", [sl[0]])], rough=.65),
        layer("Vegetable_gills", "vegetable", [w("gills0", [gills, bed]), w2("slice_gills", [sl[2]])], rough=.8),
        layer("Vegetable_stem", "vegetable", [w("stem0", stemg), w2("slice_meat", [sl[1]])], rough=.7)], KITCHEN


@piece("tofu")
def tofu():
    # block 9 x 6 x 8 cm on a 17 cm saucer, one 4.5 cm cube beside it
    T, C, E = "#f2ead2", "#d8d0c0", "#a9855c"
    plate = [shell("plate", [[.058, 0], [.066, .005], [.080, .014], [.086, .026]], .006, C, floor=.009), torus("rim", [0, .026, 0], .083, .0033, E)]
    def block(n, at, s, yaw, pores):
        w, h, d = s
        kids = [bx("b", -w/2, w/2, 0, h, -d/2, d/2, T, round=.08)]
        for i, (x, y, z, r) in enumerate(pores): kids.append(ball(f"pore{i}", [x*w, y*h, z*d], r, "#e4d9ba", mode="sub"))
        return grp(n, kids, at=at, rotate=[0, yaw, 0])
    big = block("big", [-.008, .0088, -.006], (.092, .058, .082), 28, [(-.2, .6, .5, .006), (.25, .3, .5, .0045), (.5, .55, -.1, .006), (.1, 1, .15, .005), (.5, .2, .2, .004), (-.3, .2, .5, .0035)])
    small = block("small", [.092, 0, .058], (.044, .040, .042), 14, [(.1, .5, .5, .005), (-.25, .25, .5, .0035), (.5, .6, .1, .004), (.15, 1, -.1, .004)])
    return "Tofu: a block on a saucer and one cube beside it", [layer("Ceramic", "ceramic", plate, finish="glazed"), layer("Vegetable", "vegetable", [big, small], rough=.7)], KITCHEN


@piece("basil")
def basil():
    # sprig 17 cm across: two crossed pairs of broad domed leaves, a small pair on top, one loose leaf
    A, B, C, V, ST = "#468a24", "#559a2a", "#6aac34", "#8dbb4e", "#6f9c38"
    top = [0, .055, 0]
    stem = [stalk("stem", [(.004, .003, .012), (-.002, .028, -.002), top], .0038, ST), stalk("tip", [top, (.002, .074, .002)], .0026, ST)]
    lv = []
    for i, (yaw, L, W, p) in enumerate(((-58, .088, .062, 24), (66, .090, .060, 22), (-132, .074, .052, -8), (142, .078, .054, -2))):
        base = add(top, turn([0, 0, .012], [0, yaw, 0]))
        stem.append(rod(f"pet{i}", top, base, .0024, ST, round_=1))
        lv.append(leaf(f"leaf{i}", base, L, W, A if i < 2 else B, pitch=p, yaw=yaw, dome=L*.2, rib=V))
    for i, yaw in enumerate((12, 196)):
        lv.append(leaf(f"young{i}", [0, .072, 0], .042, .027, C, pitch=-24, yaw=yaw, dome=.009, rib=V))
    loose = leaf("loose", [.004, .001, .012], .050, .029, C, pitch=-4, yaw=62, dome=.010, rib=V)
    return "Basil sprig with domed oval leaves and one loose leaf", [layer("Herb", "herb", lv+[loose], rough=.5), layer("Herb_stem", "herb", stem)], KITCHEN


@piece("mint")
def mint():
    # two stems, 18 cm across, pointed toothed leaves in crossed pairs, two loose leaves
    A, B, C, V, ST = "#3f7a2c", "#4c8a32", "#64a040", "#86b45a", "#6d9440"
    stem, lv = [], []
    for s, (base, top, turn0) in enumerate((((.0, .003, .01), (-.030, .070, -.006), 35), ((.006, .003, .008), (.045, .052, -.022), 80))):
        mid = [(base[0]+top[0])/2, top[1]*.55, (base[2]+top[2])/2]
        stem.append(stalk(f"stem{s}", [base, mid, top], .003, ST))
        for tier, (at, L, pitch, col) in enumerate(((mid, .064, 14, A), (top, .054, -8, B), (top, .032, -44, C))):
            n = 4 if s == 0 else 3 if tier < 2 else 2
            for i in range(n):
                yaw = turn0+360*i/n+tier*47
                p = add(at, turn([0, 0, .008], [0, yaw, 0]))
                stem.append(rod(f"pet{s}{tier}{i}", at, p, .0019, ST, round_=1))
                lv.append(leaf(f"leaf{s}{tier}{i}", p, L, L*.66, col, pitch=pitch+(6 if i % 2 else -3), yaw=yaw, dome=L*.13, teeth=5, rib=V, notch=.052))
    lv += [leaf("loose0", [.006, .001, .008], .038, .024, B, yaw=110, dome=.005, teeth=5, rib=V), leaf("loose1", [.000, .001, .010], .032, .020, C, yaw=38, dome=.004, teeth=5, rib=V)]
    return "Mint sprigs with pointed toothed leaves", [layer("Herb", "herb", lv, rough=.6), layer("Herb_stem", "herb", stem)], KITCHEN


def lobes(n, base, size, c, pitch, yaw, roll=0, curl=.16, teeth=2, fan=58, round_=.78, notch=.055):
    """Leaf in three lobes from one point, each notched at the tip end."""
    kids = []
    for i, (a, f) in enumerate(((0, 1.0), (-fan, .82), (fan, .82))):
        L = size*f; kids.append(leaf(f"lobe{i}", [0, i*.0003, 0], L, L*round_, c, yaw=a, pitch=-6 if i else 0, dome=L*curl, teeth=teeth, t=.0046, notch=notch))
    return grp(n, kids, at=P(*base), rotate=[pitch, yaw, roll])


def curly(n, base, size, c, pitch, yaw, roll=0):
    """Parsley leaf: three crinkled lobes, each a thick oval with a notched tip, curled up its own way."""
    kids = []
    for i, (a, f, tilt, r) in enumerate(((0, 1.0, -28, 0), (-62, .85, -6, -34), (62, .85, -10, 34))):
        L = size*f
        lobe = [ball("oval", [0, 0, L*.52], [L*.72, .022, L*1.04], c), bx("flat", -L, L, -.0036, .0036, -.01, L*1.2, c, mode="intersect", blend=.0016), cyl("v", [0, 0, L*1.06], L*.14, .03, c, mode="sub", blend=.0025),
                cyl("side", [L*.38, 0, L*.58], L*.1, .03, c, mode="sub", mirror="x", blend=.0025)]
        kids.append(grp(f"lobe{i}", lobe, rotate=[tilt, a, r], blend=.0025 if i else 0))
    return grp(n, kids, at=P(*base), rotate=[pitch, yaw, roll])


def bunch(tips, foot, rnd, c, r=.0021):
    """Stems from near `foot` to each tip."""
    out = []
    for i, t in enumerate(tips):
        f = [foot[0]+rnd.uniform(-.009, .009), r+rnd.uniform(0, .006), foot[2]+rnd.uniform(-.009, .009)]
        tie = [foot[0]*.55+rnd.uniform(-.004, .004), .010, foot[2]*.55+rnd.uniform(-.004, .004)]
        out.append(stalk(f"stem{i}", [f, tie, t], r, c))
    return out


@piece("parsley")
def parsley():
    # tied bunch 22 cm long, leaves to the back right, curled three-lobed leaves in clumps
    A, B, C, ST, TIE = "#2f6e1f", "#3d8226", "#4d9430", "#7aa83e", "#d8c38f"
    rnd = random.Random(4)
    foot = [-.072, 0, .060]
    tips = [(.070, .046, -.030), (.020, .050, -.055), (.085, .030, .012), (.040, .082, -.035), (-.010, .046, -.040), (.050, .040, .020), (.070, .040, -.070), (.022, .060, -.012), (.020, .030, -.075)]
    stems = bunch(tips, foot, rnd, ST)
    lv = []
    for i, t in enumerate(tips):
        for k in range(3):
            yaw = 135+(k-1)*105+rnd.uniform(-30, 30)
            lv.append(curly(f"l{i}_{k}", add(t, [0, (k-1)*.004-.002, 0]), rnd.uniform(.021, .026), (A, B, C)[(i+k) % 3], rnd.uniform(-46, -12) if k else -55, yaw, rnd.uniform(-20, 20)))
    # loose sprig in front
    stems += [stalk("sprig", [(-.034, .009, .036), (.030, .004, .072), (.082, .006, .052)], .002, ST)]
    lv += [curly(f"s{i}", p, .020, B, -4, yaw) for i, (p, yaw) in enumerate((([.082, .006, .052], 100), ([.064, .006, .060], 160), ([.066, .006, .060], 30)))]
    tie = [grp("tie", [torus(f"band{i}", [0, 0, i*.0045], .0125, .0022, TIE, axis="z") for i in range(2)], at=[-.040, .0125, .033], rotate=[-8, 128, 0])]
    return "Bunch of curly parsley, tied, with a loose sprig", [layer("Herb", "herb", lv, rough=.7), layer("Herb_stem", "herb", stems), layer("Rope", "rope", tie)], KITCHEN


@piece("cilantro")
def cilantro():
    # loose bunch 22 cm, flat round lobed leaves, lighter green, and one sprig
    A, B, C, ST = "#4f9a2e", "#62aa36", "#78b844", "#86b64a"
    rnd = random.Random(9)
    foot = [-.078, 0, .062]
    tips = [(.075, .040, -.030), (.010, .050, -.062), (.085, .016, .020), (.045, .062, -.052), (-.022, .038, -.040), (.042, .030, .016), (.082, .030, -.072), (.020, .050, -.016)]
    stems = bunch(tips, foot, rnd, ST, .0019)
    lv = []
    for i, t in enumerate(tips):
        lv.append(lobes(f"a{i}", t, .034, (A, B, C)[i % 3], -30, 130+rnd.uniform(-35, 35), rnd.uniform(-15, 15), curl=.1, teeth=2, fan=66, round_=.72, notch=.085))
        m = (foot[0]*.55, .010, foot[2]*.55); u = [m[j]+(t[j]-m[j])*.68 for j in range(3)]
        side = 1 if i % 2 else -1
        if i > 5: continue
        v = [u[0]+side*.022, u[1]+.008, u[2]+side*.018]
        stems.append(rod(f"twig{i}", u, v, .0014, ST, round_=1))
        lv.append(lobes(f"b{i}", v, .028, (B, C, A)[i % 3], -20, 130+side*75, side*14, curl=.1, teeth=2, fan=66, round_=.72, notch=.085))
    stems += [stalk("sprig", [(-.038, .009, .038), (.028, .003, .078), (.076, .005, .060)], .0019, ST)]
    lv += [lobes(f"s{i}", p, .027, B, -6, yaw, curl=.08, teeth=2, fan=66, round_=.72, notch=.085) for i, (p, yaw) in enumerate((([.076, .002, .060], 108), ([.058, .002, .068], 165), ([.060, .002, .068], 40)))]
    return "Bunch of cilantro with flat rounded three-lobed leaves and a loose sprig", [layer("Herb", "herb", lv, rough=.65), layer("Herb_stem", "herb", stems)], KITCHEN


@piece("rosemary")
def rosemary():
    # three woody sprigs about 22 cm lying crossed, needle leaves in pairs round each stem
    A, B, W = "#4a6e3c", "#6f8c5a", "#8a6a48"
    rnd = random.Random(2)
    wood, needles = [], []
    def sprig(n, pts, k, ln, bare=0):
        wood.append(stalk(f"stem_{n}", pts, .0027, W))
        segs = list(zip(pts, pts[1:])); total = sum(math.dist(a, b) for a, b in segs)
        for j in range(k):
            s = total*(bare+(1-bare)*j/k)
            for a, b in segs:
                l = math.dist(a, b)
                if s <= l: break
                s -= l
            l = math.dist(a, b); d = [(q-p)/l for p, q in zip(a, b)]; at = [p+q*min(s, l) for p, q in zip(a, d)]
            side = [-d[2], 0, d[0]]; m = math.hypot(*side); side = [q/m for q in side]
            for sgn in (-1, 1):
                up_ = .15+.6*((j+(sgn > 0)) % 3)/2
                v = [d[i]*.75+side[i]*sgn*(.75-up_*.35)+(up_ if i == 1 else 0) for i in range(3)]; vl = math.hypot(*v); f = ln*rnd.uniform(.85, 1.1)*(1-.3*j/k)
                e = [at[i]+v[i]/vl*f for i in range(3)]; e[1] = max(e[1], .0022)
                needles.append(rod(f"n_{n}_{j}_{sgn}", at, e, .0019, A if (j+sgn) % 3 else B, round_=1))
        d = [q-p for p, q in zip(pts[-2], pts[-1])]; l = math.hypot(*d)
        needles.append(rod(f"tip_{n}", pts[-1], [pts[-1][i]+d[i]/l*ln*.6 for i in range(3)], .0019, A, round_=1))
    sprig("a", [(-.085, .004, .062), (-.040, .009, .030), (.008, .013, -.020), (.050, .016, -.078)], 24, .030, .14)
    sprig("b", [(-.060, .006, .044), (-.012, .010, .030), (.040, .010, .004), (.088, .012, -.034)], 20, .029, .1)
    sprig("c", [(-.030, .006, .040), (.018, .006, .064), (.070, .007, .056)], 13, .023, .2)
    return "Rosemary sprigs with needle leaves", [layer("Herb", "herb", needles, rough=.7), layer("Herb_stem", "herb", wood)], KITCHEN


@piece("gourd")
def gourd():
    # warted, striped ornamental gourd 13 cm high, and one half
    G, Y, W, FL, ST = "#3d6230", "#e8ad2c", "#efd98a", "#f1b933", "#7f7c46"
    H, R = .115, .064
    body = ribbed("body", H, R, 12, G, Y, off=.5, w=.52, blend=.003)
    warts = []
    rnd = random.Random(7)
    for i in range(12):
        a = math.radians(30*i)
        for j, v in enumerate((-.55, -.2, .15, .48) if i % 2 else (-.38, .0, .34, .62)):
            rr = R*(.5+.5*math.sqrt(1-v*v))
            rr = R*.5+R*.5*math.sqrt(1-v*v) if abs(v) < .5 else R*(.5+.5*math.sqrt(1-v*v))-.002
            d = .0125 if i % 2 else .009
            warts.append(ball(f"w{i}_{j}", [(rr-.0022)*math.sin(a+rnd.uniform(-.06, .06)), H*.5+H*.49*v, (rr-.0022)*math.cos(a)], d, W if (i+j) % 2 else Y, blend=0))
    at = [-.045, 0, -.022]
    whole = grp("whole", [body]+warts, at=at)
    stem = [grp("stem0", [stalk("s", [(0, H-.012, 0), (.001, H+.016, 0), (.012, H+.030, .002), (.028, H+.032, .002)], .0055, ST), lathe("base", [0, 0, 0], [[.016, H-.016], [.006, H-.002]], ST)], at=at)]
    prof = [[.012, 0], [.038, .012], [.054, .038], [.052, .062], [.036, .084], [.018, .097], [.006, .100]]
    a, b, c, d = halfsquash(prof, [.060, 0, .042], 34, -14, "#4c6e34", FL, "#d8921f", "#f7e6b4", (.047, .052, .060), skin=.0045)
    hw = grp("half_warts", [ball(f"w{i}", [r*math.cos(math.radians(q)), y, r*math.sin(math.radians(q))], .0095, W if i % 2 else Y) for i, (r, y, q) in enumerate(((.052, .042, -8), (.050, .062, -35), (.036, .020, -25), (.052, .040, -172), (.048, .066, -148), (.034, .084, -30), (.036, .018, -160), (.050, .038, -90)))], at=a["at"], rotate=a["rotate"])
    st = grp("half_stem", [stalk("s", [(0, .096, -.006), (.002, .114, -.007), (.012, .124, -.007)], .0042, ST)], at=a["at"], rotate=a["rotate"])
    return "Striped warty ornamental gourd and one half with seeds", [layer("Vegetable", "vegetable", [whole, a, hw], rough=.5), layer("Vegetable_flesh", "vegetable", [b, c]), layer("Vegetable_seeds", "vegetable", [d]), layer("Vegetable_stem", "vegetable", stem+[st], rough=.8)], KITCHEN


def nut(n, kind, at, rot):
    """One nut, about 2 cm, lying along x."""
    if kind == "almond":
        k = [grp("a", [ball("b", [-.002, 0, 0], [.022, .010, .0145], "#b87a42"), ball("tip", [.007, 0, 0], [.012, .007, .007], "#b87a42", blend=.004)])]
    elif kind == "hazel":
        k = [ball("b", [0, 0, 0], [.017, .016, .017], "#9a5f30"), ball("cap", [-.0052, 0, 0], [.009, .0145, .0145], "#c9a476")]
    elif kind == "walnut":
        c = "#b98a52"
        k = [grp("w", [ball("a", [0, 0, .0048], [.024, .017, .0135], c), ball("b", [0, 0, -.0048], [.024, .017, .0135], c, blend=.001)] +
                 [ball(f"d{i}", [x, .0085, z], [.006, .0055, .0045], c, mode="sub", blend=.0012) for i, (x, z) in enumerate(((-.006, .0055), (.004, .0075), (.0055, -.0055), (-.004, -.0075), (.000, .0028)))])]
    elif kind == "pecan":
        c = "#8a4c26"
        k = [grp("p", [ball("b", [0, 0, 0], [.030, .012, .017], c), rod("g0", [-.014, .0062, 0], [.014, .0062, 0], .0018, c, mode="sub"),
                       rod("g1", [-.011, .0056, .005], [.011, .0056, .005], .001, c, mode="sub"), rod("g2", [-.011, .0056, -.005], [.011, .0056, -.005], .001, c, mode="sub")])]
    else:
        c = "#e6c086"
        k = [fine("c", [spl("s", [[-.0085, 0, .0035, .0046], [-.003, 0, -.0032, .0056], [.004, 0, -.0034, .0058], [.0095, 0, .003, .0042]], c)], 10)]
    return grp(n, k, at=P(*at), rotate=list(rot))


@piece("mixed_nuts")
def mixed_nuts():
    # bowl 13 cm, heaped; a cashew and a pecan in front
    C = "#d9d2c4"
    bowl = [shell("bowl", [[.034, 0], [.040, .006], [.057, .022], [.065, .046]], .0055, C, floor=.008), torus("lip", [0, .046, 0], .0622, .003, C)]
    heap = lathe("heap", [0, 0, 0], [[.046, .022], [.053, .038], [.034, .050], [.006, .055]], "#80522e")
    rnd = random.Random(11)
    kinds = ["walnut", "almond", "pecan", "cashew", "hazel", "almond"]
    spots = [(0, 0, .061)] + [(.022, 60*i+10, .056) for i in range(6)] + [(.043, 30*i, .047) for i in range(12)]
    ns = []
    order = ["walnut", "almond", "pecan", "cashew", "walnut", "hazel", "almond", "walnut", "almond", "hazel", "pecan", "walnut", "cashew", "almond", "pecan", "hazel", "walnut", "cashew", "almond"]
    for i, ((r, a, y), k) in enumerate(zip(spots, order)):
        a_ = math.radians(a)
        ns.append(nut(f"nut{i}", k, [r*math.cos(a_), y, r*math.sin(a_)], [rnd.uniform(-18, 18), rnd.uniform(0, 360), rnd.uniform(-18, 18)]))
    ns += [nut("out_cashew", "cashew", [.020, .0058, .046], [0, 160, 0]), nut("out_pecan", "pecan", [.041, .006, .045], [0, -35, 0])]
    return "Bowl of mixed nuts: walnuts, almonds, pecans, cashews, hazelnuts", [layer("Ceramic", "ceramic", bowl, finish="glazed"), layer("Nut", "nut", [heap]+ns, rough=.6)], KITCHEN


def berry(n, at, rot, seeds_=True):
    """Strawberry 4 cm, standing on its tip, calyx on top."""
    R_, G, Y = "#cc2222", "#4c8a2c", "#e9c25a"
    body = lathe("body", [0, 0, 0], [[.0025, 0], [.011, .008], [.019, .022], [.0205, .032], [.016, .040], [.006, .043]], R_)
    k = [body]
    cal = [leaf(f"sep{i}", [0, .0422, 0], .019, .0085, G, yaw=60*i+10, pitch=-6 if i % 2 else 10, dome=.0024, t=.0042) for i in range(6)]
    cal.append(rod("stem", [0, .041, 0], [.002, .053, 0], .0022, G, round_=1))
    pips = []
    if seeds_:
        for i, (y, r, a0) in enumerate(((.013, .0153, 0), (.023, .0196, 25), (.033, .0208, 5))):
            for k_ in range(7):
                a = math.radians(a0+51.4*k_)
                pips.append(ball(f"pip{i}_{k_}", [r*math.sin(a), y, r*math.cos(a)], .0027, Y))
    w = lambda m, g: grp(m, g, at=P(*at), rotate=list(rot))
    return w(n, k), w(n+"_cal", cal), w(n+"_pips", pips) if pips else None


@piece("strawberry_basket")
def strawberry_basket():
    # thin wooden punnet 12 cm square, 8 cm high, narrower at the foot; berries heaped; half a berry in front
    W, D, R_, F, FL = "#d8ab72", "#b98c58", "#cc2222", "#f4b3a2", "#e2584a"
    taper = lambda n, a, b, y0, y1, c, **k: grp(n, [bx("b", -b, b, y0, y1, -b, b, c)] + [box(f"t{i}", P(*p), P(*s), c, rotate=r, mode="intersect") for i, (p, s, r) in enumerate((
        (((a+b)/2-.15, (y0+y1)/2, 0), (.3, .4, .3), [0, 0, -math.degrees(math.atan((b-a)/(y1-y0)))]), ((-(a+b)/2+.15, (y0+y1)/2, 0), (.3, .4, .3), [0, 0, math.degrees(math.atan((b-a)/(y1-y0)))]),
        ((0, (y0+y1)/2, (a+b)/2-.15), (.3, .4, .3), [math.degrees(math.atan((b-a)/(y1-y0))), 0, 0]), ((0, (y0+y1)/2, -(a+b)/2+.15), (.3, .4, .3), [-math.degrees(math.atan((b-a)/(y1-y0))), 0, 0])))], **k)
    body = grp("punnet", [taper("out", .046, .060, 0, .078, W), taper("in", .042, .056, .005, .10, D, mode="sub"),
                          bx("slot_z", -.0205, -.0185, .006, .064, -.08, .08, D, mode="sub"), bx("slot_z2", .0185, .0205, .006, .064, -.08, .08, D, mode="sub"),
                          bx("slot_x", -.08, .08, .006, .064, -.0205, -.0185, D, mode="sub"), bx("slot_x2", -.08, .08, .006, .064, .0185, .0205, D, mode="sub")])
    liner = taper("liner", .0432, .0565, .004, .055, D)
    rim = grp("rim", [bx("o", -.0625, .0625, .068, .081, -.0625, .0625, "#e0b880", round=.05), bx("i", -.0555, .0555, .05, .10, -.0555, .0555, D, mode="sub")])
    berries = []
    for i, (x, y, z, rx, ry, rz) in enumerate(((-.030, .057, .028, 8, 0, 22), (.026, .055, .030, 16, 30, -20), (-.032, .058, -.022, -16, 50, 20), (.031, .058, -.024, -14, 10, -24), (.000, .077, -.004, -6, 20, 5), (.001, .050, .020, 30, 70, 4), (.0, .048, -.032, -20, 0, 0))):
        berries.append(berry(f"berry{i}", [x, y, z], [rx, ry, rz]))
    # half a berry, cut face up and towards the front
    prof = lambda s: [[.0025, s], [.011-s*.7, .008+s*.5], [.019-s, .022], [.0205-s, .032], [.016-s, .040-s*.5], [.006-s*.6, .043-s*.8]]
    half = lambda n, s, z, c: grp(n, [lathe("b", [0, 0, 0], prof(s), c), bx("cut", -.03, .03, -.01, .05, -.03, z, c, mode="intersect")])
    hp = [half("skin", 0, -.0008, R_), half("pale", .0022, .0008, F), half("red", .0065, .0024, FL), grp("core", [ball("c", [0, .028, .0022], [.007, .022, .0022], "#f8d8cc")])]
    hw = lambda n, g: grp(n, g, at=[.060, .0185, .064], rotate=[-66, -25, -28])
    hcal = [rod(f"hsep{i}", [0, .042, -.003], [.014*math.sin(a), .046+.004*(i % 2), -.003-.014*abs(math.cos(a))], .0026, "#4c8a2c", round_=1) for i, a in enumerate(map(math.radians, (-90, -40, 0, 40, 90)))]
    return "Punnet of strawberries with half a berry", [
        layer("Wood", "pine", [body, liner, rim]),
        layer("Fruit", "fruit", [b[0] for b in berries]+[hw("half", hp)], rough=.35),
        layer("Fruit_seeds", "fruit", [b[2] for b in berries]),
        layer("Leaf", "leaf", [b[1] for b in berries]+[hw("half_cal", hcal)], rough=.6)], KITCHEN


@piece("crate_of_oranges")
def crate_of_oranges():
    # slatted crate 32 x 14 x 26 cm, oranges 8.6 cm, a half orange in front
    W, D, OR, G = "#e0bd86", "#c79c65", "#f28a12", "#5a7a2a"
    crate = [bx("floor", -.150, .150, .0, .012, -.122, .122, D)]
    crate.append(grp("posts", [bx("post", .136, .152, 0, .138, .108, .124, D)], mirror="xz"))
    for i, (y0, y1) in enumerate(((.004, .040), (.052, .090), (.102, .140))):
        crate.append(grp(f"long{i}", [bx("slat", -.162, .162, y0, y1, .122, .133, W, round=.08)], mirror="z"))
        crate.append(grp(f"short{i}", [bx("slat", .150, .161, y0, y1, -.1225, .1225, W, round=.08)], mirror="x"))
    fruit, stems = [], []
    for i, (x, y, z) in enumerate(((-.094, .100, .040), (.008, .105, .066), (.094, .100, .020), (-.048, .100, -.056), (.060, .100, -.060), (-.006, .160, -.006), (-.090, .055, -.05), (.06, .055, .05), (-.04, .055, .05))):
        fruit.append(ball(f"o{i}", [x, y, z], [.088, .084, .088], OR if i % 2 else "#f59a1c"))
        if i < 6: stems.append(grp(f"nib{i}", [cyl("n", [0, .0415, 0], .0055, .005, G, round=.4)] + [rod(f"p{k}", [0, .0412, 0], [.011*math.cos(k*1.26), .0405, .011*math.sin(k*1.26)], .0022, G, round_=1) for k in range(5)], at=[x, y, z], rotate=[14 if z > 0 else -8, 0, -x*120]))
    def disc(n, r, z0, z1, c, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    R = .043
    peel = grp("peel", [ball("o", [0, 0, 0], 2*R, OR), ball("i", [0, 0, 0], 2*R-.006, OR, mode="sub"), bx("back", -.06, .06, -.06, .06, -.06, 0, OR, mode="intersect")])
    pith = grp("pith", [ball("o", [0, 0, 0], 2*R-.006, "#fbeecb"), bx("back", -.06, .06, -.06, .06, -.06, .0008, "#fbeecb", mode="intersect")])
    seg = grp("segments", [disc("d", R-.0085, -.004, .0022, "#f7a726"), disc("mid", .0055, -.01, .01, "#fbeecb", mode="sub")] +
              [grp(f"cut{i}", [bx("s", -.0011, .0011, 0, R, -.01, .01, "#fbeecb", mode="sub")], rotate=[0, 0, 36*i], mode="sub") for i in range(10)])
    w = lambda n, g: grp(n, [g], at=[.128, .034, .172], rotate=[-38, 12, 0])
    return "Slatted wooden crate full of oranges, one halved in front", [
        layer("Wood", "pine", crate), layer("Fruit", "fruit", fruit+[w("h_peel", peel), w("h_seg", seg)], rough=.45),
        layer("Fruit_pith", "fruit", [w("h_pith", pith)]), layer("Leaf", "leaf", stems)], KITCHEN


@piece("cassava")
def cassava():
    # two tapering roots, 30 and 22 cm, brown bark-like skin, the front one cut to the white
    SK, SK2, PA, WH, RIM = "#7a5236", "#96704e", "#c9a880", "#f4eee0", "#cfa98a"
    def root(n, prof, patches, rings):
        k = [lathe("body", [0, 0, 0], prof, SK, axis="y")]
        def rad_at(y): return next((a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= y <= b[1]), prof[-1][0])
        extra = [torus(f"ring{i}", [0, y, 0], rad_at(y)-.0006, .0016, SK2) for i, y in enumerate(rings)]
        pale = [grp(f"p{i}", [ball("s", [0, 0, rad_at(y)-.0019], [.015, .03, .0062], PA)], at=[0, y, 0], rotate=[0, a, 0]) for i, (y, a) in enumerate(patches)]
        return k+extra, pale
    p1 = [[.022, 0], [.029, .02], [.036, .09], [.035, .16], [.029, .23], [.018, .265], [.012, .285], [.015, .297]]
    a, ap = root("a", p1, [(.05, 20), (.09, -30), (.14, 35), (.17, -5), (.21, 55), (.11, 60), (.23, -40)], [.035, .075, .125, .185, .235])
    p2 = [[.035, 0], [.038, .03], [.036, .09], [.028, .15], [.016, .175], [.012, .195], [.014, .205]]
    b, bp = root("b", p2, [(.04, 25), (.08, -20), (.11, 45), (.14, 0)], [.028, .065, .105, .148])
    face = [cyl("rim", [0, -.0008, 0], .0345, .004, RIM, round=.1), cyl("white", [0, -.0018, 0], .0305, .0045, WH, round=.1), cyl("core", [0, -.0036, 0], .0045, .003, "#d8c9a8", round=.2)]
    wa = lambda n, g: grp(n, [grp("lie", g, rotate=[0, 0, -90])], at=[-.070, .036, .120], rotate=[0, 70, 0])
    wb = lambda n, g: grp(n, [grp("lie", g, rotate=[0, 0, -90])], at=[-.011, .038, .163], rotate=[0, 70, 0])
    nib = [cyl("end", [0, -.001, 0], .019, .006, RIM, round=.3)]
    return "Two cassava roots, one cut showing the white inside", [
        layer("Vegetable", "vegetable", [wa("a", a), wb("b", b)], rough=.85), layer("Vegetable_patches", "vegetable", [wa("ap", ap), wb("bp", bp)], rough=.85),
        layer("Vegetable_flesh", "vegetable", [wb("face", face), wa("nib", nib)], rough=.6)], KITCHEN


def frond(n, at, c, rnd, s=1):
    """Feathery fennel tuft: a few threads with side threads."""
    out = []
    for i in range(4):
        a = i*math.tau/4+rnd.random(); tip = [at[0]+.022*s*math.cos(a), at[1]+rnd.uniform(.035, .058)*s, at[2]+.016*s*math.sin(a)]
        out.append(rod(f"{n}m{i}", at, tip, .0017, c, round_=1))
        for j, f in enumerate((.4, .6, .8)):
            p = [at[k]+(tip[k]-at[k])*f for k in range(3)]
            for sg in (-1, 1):
                q = [p[0]+sg*.012*s*math.cos(a+1.57), p[1]+.010*s, p[2]+sg*.012*s*math.sin(a+1.57)]
                out.append(rod(f"{n}s{i}{j}{sg}", p, q, .0014, c, round_=1))
    return out


@piece("fennel")
def fennel():
    # bulb 10 cm wide with cut stalks and feathery tufts, 20 cm high; a half bulb beside it
    BU, B2, LN, ST, FR = "#e9edd6", "#dde6bf", "#b9cc8a", "#9fc065", "#5d8c34"
    rnd = random.Random(5)
    bulb = grp("bulb", [ball("heart", [0, .048, 0], [.088, .096, .062], BU),
                        ball("sheath_l", [-.027, .043, .006], [.058, .086, .060], B2, blend=.0005), ball("sheath_r", [.028, .046, .000], [.056, .090, .058], B2, blend=.0005),
                        lathe("neck", [0, 0, 0], [[.030, .06], [.020, .105]], BU, blend=.012), cyl("foot", [0, .006, 0], .022, .012, "#d8cfa8", round=.3, blend=.004)] +
               [grp(f"vein{i}", [torus("t", [0, 0, 0], .046, .0014, LN, axis="x")], at=[x, .048, 0], rotate=[0, 0, 0]) for i, x in enumerate(())])
    veins = [bent(f"vein{i}", [(x*.45, .010, .0245), (x, .030, z+.0022), (x*1.02, .055, z+.0032), (x*.62, .088, z*.78)], .0014, LN, f=.015) for i, (x, z) in enumerate(((-.030, .0295), (-.012, .0300), (.008, .0305), (.028, .0285)))]
    stalks, tufts = [], []
    for i, (bx_, tx, ty, tz) in enumerate(((-.022, -.050, .165, .002), (-.006, -.014, .185, -.012), (.012, .022, .175, -.004), (.024, .050, .150, .006))):
        stalks.append(rod(f"stalk{i}", [bx_, .080, 0], [tx, ty, tz], .0095 if i % 3 else .0085, ST, round_=.15))
    tufts += frond("a", [-.006, .100, .008], FR, rnd, 1.7) + frond("b", [.012, .110, -.008], FR, rnd, 1.45)
    at = [-.042, 0, -.022]
    w = lambda n, g: grp(n, g, at=at)
    # half bulb: cut face towards the front, its layers as nested arches
    def half(n, w_, h, y, z, c):
        return grp(n, [ball("o", [0, y, 0], [w_, h, .050], c), lathe("neck", [0, 0, 0], [[w_*.30, y+h*.15], [w_*.20, y+h*.62]], c, blend=.010), bx("cut", -.06, .06, -.01, .14, -.04, z, c, mode="intersect")])
    layers_ = [half("h0", .076, .088, .044, 0, BU), half("h1", .058, .070, .039, .0012, LN), half("h2", .050, .064, .037, .0022, BU), half("h3", .032, .046, .030, .0032, LN), half("h4", .024, .040, .028, .0042, "#f2f2dc")]
    hs = [rod("hs0", [-.008, .060, -.010], [-.022, .128, -.012], .0075, ST, round_=.15), rod("hs1", [.008, .060, -.010], [.030, .118, -.012], .0075, ST, round_=.15), cyl("core", [0, .012, .001], .011, .012, "#d8cfa8", round=.3)]
    hf = frond("c", [0, .072, -.006], FR, rnd, .9)
    wh = lambda n, g: grp(n, g, at=[.028, .006, .026], rotate=[-20, -12, -10])
    return "Fennel bulb with cut stalks and feathery fronds, and a halved bulb", [
        layer("Vegetable", "vegetable", [w("bulb0", [bulb]), wh("half0", layers_)], rough=.55),
        layer("Vegetable_stem", "vegetable", [w("veins", veins), w("stalks", stalks), wh("half_stalks", hs)], rough=.6),
        layer("Herb", "herb", [w("fronds", tufts), wh("half_frond", hf)])], KITCHEN


run(__file__)
