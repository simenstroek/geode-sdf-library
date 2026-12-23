"""Fantasy batch FA34: coin stacks, spilled purse, dice and cup, balance scales.  python tools/designs/fa_34.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

GOLD, GOLD_D, GOLD_L = "#d2a738", "#a57b24", "#e2bd55"


def capsule(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 4) for v in a], "to": [round(v, 4) for v in b], "radius": r, "round": 1, "color": c, "blend": 0, **k}
def spline(n, pts, r, c): return {"name": n, "points": [[round(v, 4) for v in p]+[r] for p in pts], "color": c, "blend": 0, "curvature": 1}
def spindle(n, a, b, r, c, **k):
    """Pointed rib from a to b: a lathe turned from +y onto the line."""
    x, y, z = (q-p for p, q in zip(a, b)); l = math.sqrt(x*x+y*y+z*z)
    rot = [round(math.degrees(math.asin(z/l)), 2), 0, round(math.degrees(math.atan2(-x, y)), 2)]
    return lathe(n, [round((p+q)/2, 4) for p, q in zip(a, b)], [[0, -l/2], [r*.8, -l*.3], [r, -l*.08], [r*.7, l*.25], [0, l/2]], c, rotate=rot, **k)
def torus(n, at, R, r, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)
def turned(n, prof, c, at=(0, 0, 0), **k):
    """Lathe with its profile given in absolute heights over `at` (along the lathe's axis)."""
    m = (prof[0][1]+prof[-1][1])/2; i = "xyz".index(k.get("axis", "y")); p = list(at); p[i] += m
    return lathe(n, p, [[r, round(h-m, 4)] for r, h in prof], c, **k)


def coin(n, at, r, th, reeds=0, **k):
    """Flat coin, both faces the same shape as far as anyone sees: raised rim, a crowned tower in relief on top."""
    y, h = th*.36, th*.28
    s = [cyl("blank", [0, 0, 0], r, th, GOLD, round=.25),
         cyl("field", [0, th/2, 0], r*.76, th*.56, GOLD_D, mode="sub"),
         box("base", [0, y, r*.34], [r*.82, h, r*.18], GOLD_L),
         box("tower", [0, y, r*.02], [r*.46, h, r*.56], GOLD_L),
         grp("merlons", [box("merlon", [0, 0, 0], [r*.15, h, r*.24], GOLD_L)], at=[0, y, -r*.36], repeat=lin(nx=3, sx=r*.22))]
    if reeds: s.append(grp("reeds", [box("reed", [0, 0, 0], [r*.07, th*2, r*.07], GOLD_D)], repeat=rad(reeds, r*1.005), mode="sub"))
    return grp(n, s, at=at, **k)


# ---- coin stacks ----
def coin_stacks():
    r, th = .028, .0095
    rnd = random.Random(5); step = th-.0003; out = []
    def stack(name, x, z, counts):
        y = 0
        for i, m in enumerate(counts):
            dx, dz = (rnd.uniform(-.0036, .0036), rnd.uniform(-.0036, .0036)) if i else (0, 0)
            sub = coin("coin", [0, 0, 0], r, th, repeat=lin(ny=m, sy=step)) if m > 1 else coin("coin", [0, 0, 0], r, th)
            out.append(grp(f"{name}{i}", [sub, grp("reeds", [box("reed", [0, 0, 0], [r*.07, m*step+.006, r*.07], GOLD_D)], repeat=rad(18, r*1.005), mode="sub")], at=[x+dx, y+th/2+(m-1)*step/2, z+dz], rotate=[0, rnd.uniform(0, 90), 0]))
            y += m*step
    stack("tall", 0, -.036, [5, 4, 4, 3])
    stack("mid", -.047, -.008, [4, 3, 3])
    stack("low", .048, -.006, [3, 2, 2])
    def lean(n, x, z, az, tilt):
        """Coin with one edge on the floor, the other against the stack at (x, z), seen from azimuth az."""
        a = math.radians(tilt); d = r+r*math.cos(a)-.0015; t = math.radians(az)
        out.append(grp(n, [grp("tip", [coin("coin", [0, 0, 0], r, th)], rotate=[tilt, 0, 0])],
                       at=[x+d*math.sin(t), r*math.sin(a)+th/2*math.cos(a)-.0004, z+d*math.cos(t)], rotate=[0, az, 0]))
    lean("lean_low", .048, -.006, 10, 38)
    lean("lean_mid", -.047, -.008, -35, 29)
    for i, (x, y, z, ry) in enumerate(((-.014, th/2, .044, 20), (.02, th*1.3, .056, -25), (.036, th/2, .068, 50), (-.044, th/2, .066, -10))):
        out.append(coin(f"loose{i}", [x, y, z], r, th, reeds=18, rotate=[0, ry, 0]))
    tags = {"schema": 1, "is": "coin", "aka": ["coins", "gold", "money", "treasure", "coin stack"], "setting": ["dungeon", "tavern", "market"], "mount": "surface",
            "layers": {"Metal": {"material": "gold"}}}
    return ("Mass: one chunky coin (raised rim, crowned tower relief, reeded edge) on a group repeat: three stacks of clearly different height, each in 3 to 4 slightly shifted and turned sub-stacks; four loose coins and two leaning.",
            tags, [L("Metal", out, .35, 1)])


# ---- spilled purse ----
def coin_purse():
    C, CL, D = "#83502f", "#915b38", "#3b2216"
    yaw = -35; ax = .06
    prof = [(0, -.135), (.056, -.127), (.083, -.098), (.087, -.052), (.072, -.008), (.049, .026), (.038, .046), (.043, .062), (.059, .08), (.067, .092)]
    surf = lambda z: next(a+(b-a)*(z-p)/(q-p) for (a, p), (b, q) in zip(prof, prof[1:]) if z <= q)
    at_ = lambda deg, R, z: [round(math.sin(math.radians(deg))*R, 4), round(max(.0065, ax+math.cos(math.radians(deg))*R), 4), round(z, 4)]
    body = [turned("sack", [list(v) for v in prof], C, at=[0, ax, 0], axis="z"),
            ball("slump", [0, .032, -.062], [.196, .068, .158], C, blend=.03),
            ball("dent", [-.025, .165, -.055], [.085, .075, .10], C, mode="sub", blend=.022)]
    lip = lambda i: (lambda a: at_(i*15, .064+.0075*math.sin(5*a+1)+.002*math.sin(2*a), .092+.008*math.sin(5*a+2.4)))(math.radians(i*15))
    # uneven ribs: fade out into the belly behind the tie, and fan out to the lip in front of it
    for i, (a, z1, r) in enumerate(((2, -.085, .011), (33, -.04, .008), (64, -.07, .0095), (99, -.03, .007), (134, -.055, .009),
                                     (203, -.035, .0075), (236, -.075, .0105), (270, -.045, .008), (303, -.065, .01), (334, -.03, .007))):
        z0 = .05; zm = (z0+z1)/2; d = surf(zm)+.0055-r-(surf(z0)+surf(z1))/2
        body.append(spindle(f"rib{i}", at_(a, surf(z0)+d, z0), at_(a+9, surf(z1)+d-.006, z1), r, CL, blend=.012))
        e = int(round((a-6)/15.0)) % 24
        body.append(spindle(f"frill{i}", at_(a, .034, .036), [v*1.0 for v in lip(e)], r*.78, CL, blend=.007))
    body += [turned("mouth", [[0, .004], [.026, .022], [.029, .048], [.05, .083], [.066, .118]], D, at=[0, ax, 0], axis="z", mode="sub", blend=.004),
             grp("lip", [capsule(f"lip{i}", lip(i), lip(i+1), .0062, CL, blend=.005) for i in range(24)], blend=.004),
             box("floor", [0, -.1, 0], [.6, .2, .6], D, mode="sub")]
    g = .01
    ring_pts = [at_(a, .041+.0012*math.sin(math.radians(3*a)), .046+.0015*math.sin(math.radians(2*a))) for a in range(0, 361, 30)]
    kx = .047
    tail_a = [[kx, ax-.014, .046], [.066, .03, .046], [.082, g, .038], [.102, g, .016], [.102, g, -.006], [.09, g, -.026], [.098, g, -.048], [.116, g, -.058]]
    tail_b = [[kx, ax-.014, .046], [.062, .03, .062], [.07, g, .078], [.082, g, .098], [.102, g, .104], [.12, g, .092], [.138, g, .09], [.15, g, .1]]
    tab = lambda n, p, turn: box(n, [p[0], .005, p[2]], [.024, .01, .034], LEATHER_D, rotate=[0, turn, 0], round=.3)
    cords = [spline("tie", ring_pts, .01, ROPE), ball("knot", [kx, ax-.012, .046], [.027, .03, .026], ROPE),
             spline("tail_a", tail_a, .01, ROPE), spline("tail_b", tail_b, .01, ROPE),
             tab("tab_a", [.127, 0, -.064], 118), tab("tab_b", [.161, 0, .11], 48)]
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    r, th = .023, .0085
    coins = []
    # (out of the mouth, sideways, height, tilt, turn)
    for i, (d, w, y, tilt, ry) in enumerate(((-.03, .002, .037, 24, 10), (-.015, -.019, .031, 18, -40), (-.012, .02, .029, 15, 70), (.004, -.002, .023, 22, -15), (-.008, .0, .016, 8, 45),
                                             (.022, .005, .0115, 12, 25), (.038, -.028, .0042, 0, -15), (.052, .024, .0042, 0, 55),
                                             (.064, -.008, .011, 9, -60), (.077, -.043, .0042, 0, 30), (.088, .02, .0042, 0, -5),
                                             (-.008, .006, .027, 24, -20), (.014, -.016, .0185, 17, 45), (.101, -.017, .0092, -11, 80), (.052, .061, .0085, 10, 15), (.126, -.004, .0042, 0, -35))):
        x = s*(.09+d)+c*w; z = c*(.09+d)-s*w
        coins.append(grp(f"coin{i}", [coin("coin", [0, 0, 0], r, th, rotate=[0, ry, 0])], at=[round(x, 4), y, round(z, 4)], rotate=[tilt, 0, 0]))
    tags = {"schema": 1, "is": "purse", "aka": ["coin purse", "money bag", "pouch", "loot", "gold coins"], "setting": ["tavern", "market", "dungeon"], "mount": "surface",
            "layers": {"Leather": {"material": "leather", "hollow": True}, "Rope": {"material": "leather"}, "Metal": {"material": "gold"}},
            "parts": {"coins": {"layers": ["Metal"], "joint": "loose"}}}
    return ("Mass: a slumped leather bag lying on its side, mouth to the front left: lathe body with blended sag, uneven ribs fading into the belly, a flared wavy lip over an open dark inside, a smooth spline drawstring with a knot and two tails ending in leather tabs. Fourteen coins (one coin group) fan out of the mouth, overlapping.",
            tags, [L("Leather", [grp("purse", body, rotate=[0, yaw, 0])], .75), L("Rope", [grp("string", cords, rotate=[0, yaw, 0])], .9), L("Metal", coins, .35, 1)])


# ---- dice and cup ----
def polar(t, r, y): return [round(math.sin(math.radians(t))*r, 4), round(y, 4), round(math.cos(math.radians(t))*r, 4)]
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}

def die(n, at, s, yaw, stand):
    """Bone die: 1 2 3 counter-clockwise round their corner, opposite faces adding to 7. `stand` lays it on another face."""
    h, o, P = s/2, s*.25, "#35291f"
    kids = [box("cube", [0, 0, 0], [s, s, s], BONE, round=.3)]
    for v, axis, sign in ((1, 1, 1), (6, 1, -1), (2, 2, 1), (5, 2, -1), (3, 0, 1), (4, 0, -1)):
        for j, (a, b) in enumerate(PIPS[v]):
            p = [a*o, b*o]; p.insert(axis, sign*(h+s*.035))
            kids.append(ball(f"pip{v}_{j}", p, s*.19, P, mode="sub"))
    return grp(n, [grp("lie", kids, rotate=stand)], at=at, rotate=[0, yaw, 0])

def dice_cup():
    C, CL, D = "#7a4a2b", "#935c36", "#3a2116"
    prof = [[.036, 0], [.0405, .004], [.0415, .018], [.0465, .09], [.0495, .117], [.0495, .124]]
    rad_at = lambda y: next(a+(b-a)*(y-p)/(q-p) for (a, p), (b, q) in zip(prof, prof[1:]) if y <= q)
    cup = [turned("body", prof, C),
           turned("lip", [[.047, .114], [.0535, .118], [.0555, .123], [.0535, .128], [.049, .1305]], CL, blend=.002),
           turned("foot_band", [[.040, .003], [.0448, .007], [.0455, .012], [.044, .017], [.040, .021]], CL),
           turned("band_low", [[.042, .022], [.0462, .026], [.047, .030], [.043, .034]], CL),
           turned("band_high", [[.045, .092], [.0502, .096], [.0505, .100], [.047, .104]], CL)]
    seam_at = 30
    cup.append(grp("ground", [cyl("o", [0, .063, 0], .07, .056, D), turned("core", [[r-.0016, y] for r, y in prof], C, mode="sub")], mode="sub"))
    cup[-1]["children"][0]["color"] = D
    skin = lambda y: rad_at(y)-.0016                  # the sunk ground
    vine = [polar(a, skin(y)+.0008, y) for a, y in ((a, .0455+.0028*math.cos(math.radians((a-(seam_at+20))*9))) for a in range(seam_at+12, seam_at+349, 8))]
    cup += [grp("vine", [capsule(f"vine{i}", p, q, .0023, CL, blend=.001) for i, (p, q) in enumerate(zip(vine, vine[1:]))])]
    for i in range(9):
        y = .067
        leaf = [almond(f"lobe{j}", [sx*.0036, 0, 0], .0068, .0195 if j else .0205, .0048, CL, rotate=[0, 0, sx*11], blend=.0015) for j, sx in enumerate((-1, 1))]
        leaf.append(spindle("midrib", [0, -.022, .0022], [0, .024, .0022], .0022, CL, blend=.0008))
        cup.append(grp(f"leaf{i}", [grp("leaf", leaf, at=[0, 0, skin(y)-.0002], rotate=[4.1, 0, 0])], at=[0, y, 0], rotate=[0, seam_at+20+40*i, 0]))
    cup += [grp("seam", [box("groove", [0, .063, rad_at(.063)], [.0035, .06, .0045], D, rotate=[4.1, 0, 0], mode="seam", blend=.0025),
                         grp("stitches", [capsule("stitch", [-.0075, -.002, 0], [.0075, .002, 0], .0024, ROPE)], at=[0, .063, rad_at(.063)+.0006],
                             repeat=lin(ny=5, sy=.0115))], rotate=[0, seam_at, 0]),
            turned("hollow", [[0, .012], [.032, .015], [.0355, .03], [.041, .09], [.0435, .118], [.046, .14]], D, mode="sub", blend=.001)]
    s = .044; cx, cz = .032, -.022
    def beside(n, az, yaw, stand, gap):
        t = math.radians(az); d = rad_at(.04)+s/2+gap
        return die(n, [round(cx+d*math.sin(t), 4), s/2, round(cz+d*math.cos(t), 4)], s, yaw, stand)
    d1 = beside("die1", -68, -68, [0, 0, 0], -.001)            # one up
    d2 = beside("die2", -2, -2, [90, 0, 0], -.001)             # stood on another face
    tags = {"schema": 1, "is": "dice", "aka": ["dice cup", "die", "gambling", "game of chance"], "setting": ["tavern", "camp"], "mount": "surface",
            "layers": {"Leather": {"material": "leather"}, "Bone_die1": {"material": "bone"}, "Bone_die2": {"material": "bone"}},
            "parts": {"die1": {"layers": ["Bone_die1"], "joint": "loose"}, "die2": {"layers": ["Bone_die2"], "joint": "loose"}}}
    return ("Mass: tapered leather cup, truly hollow, rolled lip, three raised bands, a wavy vine with nine carved upright leaves on a sunk ground and a stitched seam; two bone dice (rounded, sunk pips, opposite faces 7) resting against it.",
            tags, [L("Leather", [grp("cup", cup, at=[cx, 0, cz])], .7), L("Bone_die1", [d1], .55), L("Bone_die2", [d2], .55)])


# ---- balance scales ----
def arc(n, cx, cy, R, t, a0, a1, d, c, **k):
    out = R+t/2
    half = lambda m, a: grp(m, [box("half", [0, out+.01, 0], [2*out+.04, 2*out+.02, d+1], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [cyl("o", [0, 0, 0], out, d, c, axis="z", round=.3), cyl("i", [0, 0, 0], R-t/2, d+.1, c, axis="z", mode="sub"),
                   half("from", a0), half("to", a1-180)], at=[cx, cy, 0], **k)

def scales_balance():
    B, BL, BD = BRASS, "#bd9a4f", "#7d602a"
    py, tilt = .362, -5
    stand = [turned("foot", [[.103, 0], [.11, .007], [.106, .017], [.092, .021]], B),
             turned("step", [[.086, .018], [.082, .03], [.062, .042], [.034, .05], [.022, .064], [.031, .078], [.018, .094]], BL),
             turned("shaft", [[.018, .088], [.0145, .15], [.0115, .30], [.012, .345]], B),
             turned("collar", [[.012, .30], [.018, .308], [.012, .317]], BL),
             turned("head", [[.012, .34], [.021, .35], [.021, .374], [.012, .388]], B),
             turned("finial", [[.009, .384], [.018, .398], [.009, .412], [.008, .42], [.014, .434], [0, .462]], BL),
             cyl("pivot", [0, py, .004], .009, .058, BD, axis="z", round=.4)]
    half = [arc("inner", .062, .05, .076, .0135, 230, 310, .017, B), arc("outer", .157, -.065, .073, .0125, 50, 130, .016, B),
            ball("joint", [.11, -.008, 0], [.02, .02, .02], BL), torus("scroll", [.206, -.012, 0], .012, .0058, BL, "z")]
    beam = [grp("arms", half, mirror="x"), cyl("boss", [0, 0, .022], .018, .014, BL, axis="z", round=.3),
            turned("pointer", [[.007, .012], [.0058, .05], [.008, .056], [0, .09]], BD, at=[0, 0, .025])]
    t = math.radians(tilt); hang = []; weight = []
    for side, nm in ((-1, "left"), (1, "right")):
        lx, ly = side*.206, -.027
        ex, ey = lx*math.cos(t)-ly*math.sin(t), py+lx*math.sin(t)+ly*math.cos(t)
        bot = ey-.215
        pan = [turned("dish", [[0, 0], [.046, .002], [.064, .012], [.072, .03]], B),
               torus("rim", [0, .029, 0], .068, .0062, BL),
               turned("hollow", [[0, .0095], [.042, .012], [.057, .019], [.065, .045]], BD, mode="sub")]
        chains = [torus("ring", [0, .215-.006, 0], .009, .0055, BD, "z")]
        for i, az in enumerate((180, 60, -60)):
            a = [0, .205, 0]; b = [round(math.sin(math.radians(az))*.067, 4), .03, round(math.cos(math.radians(az))*.067, 4)]
            chains.append(capsule(f"chain{i}", a, b, .0054, BD))
            chains += [ball(f"link{i}_{j}", [round(p+(q-p)*(j+1)/6, 4) for p, q in zip(a, b)], [.015, .019, .015], B) for j in range(5)]
        hang.append(grp(nm, [grp("pan", pan), grp("chains", chains)], at=[round(ex, 4), round(bot, 4), 0]))
        if side > 0:
            weight = [turned("weight", [[.022, 0], [.024, .004], [.021, .028], [.009, .032], [.008, .037], [.013, .043], [0, .05]], IRON, at=[round(ex, 4), round(bot+.009, 4), 0])]
    mt = lambda: {"material": "brass"}
    tags = {"schema": 1, "is": "scales", "aka": ["balance scales", "weighing scales", "merchant scales", "balance"], "setting": ["market", "shop", "library"], "mount": "surface",
            "layers": {"Metal": mt(), "Metal_beam": mt(), "Metal_weight": {"material": "iron"}},
            "parts": {"beam": {"layers": ["Metal_beam"], "joint": "hinge", "pivot": [0, py, 0], "axis": [0, 0, 1]},
                      "weight": {"layers": ["Metal_weight"], "joint": "loose"}}}
    return ("Mass: turned brass post on a stepped foot; a scrolled beam (two arcs and an end ring, mirrored) tipped 5 degrees with a pointer; two thick pans hanging level on three beaded chains each; an iron weight in the lower pan.",
            tags, [L("Metal", stand, .35, 1), L("Metal_beam", [grp("beam", beam, at=[0, py, 0], rotate=[0, 0, tilt]), *hang], .35, 1), L("Metal_weight", weight, .5, 1)])


ALL = [(coin_stacks, "props/treasure"), (coin_purse, "props/treasure"), (dice_cup, "props/decor"), (scales_balance, "props/treasure")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, tags, layers = f()
        p = ROOT/"fantasy"/cat/f.__name__/"candidates"/("c02.json" if f in (coin_purse, dice_cup) else "c01.json")
        p.write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1))
        print(f.__name__)
