"""EV2 b15: small toys and food made again. Usage: python tools/designs/ev2_b15.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

ALL = {}
def type_(f):
    ALL[f.__name__] = f
    return f

def folder(t):
    return next(d for p in ("everyday/props/toys", "food/props/food") for d in [ROOT / p / t] if d.exists())

def cand_of(d):
    mine = d / "build" / "ev2_b15.txt"
    if mine.exists():
        return mine.read_text().strip()
    n = 2
    while (d / "candidates" / f"c{n:02d}.json").exists():
        n += 1
    mine.parent.mkdir(exist_ok=True)
    mine.write_text(f"c{n:02d}")
    return f"c{n:02d}"

def write(t, about, layers, mats=None, parts=None, sockets=None):
    d = folder(t)
    tg = json.load(open(d / "meta.json", encoding="utf-8"))["tags"]
    tg.pop("scale", None)
    old = tg["layers"]
    tg["layers"] = {l["name"]: (mats or {}).get(l["name"]) or old[l["name"]] for l in layers}
    if parts is not None: tg["parts"] = parts
    if sockets is not None: tg["sockets"] = sockets
    c = cand_of(d)
    json.dump({"about": about, "tags": tg, "layers": layers}, open(d / "candidates" / f"{c}.json", "w"), indent=1)
    print(t, c)

R = lambda v: [round(float(x), 5) for x in v]
def spl(n, pts, c, blend=0, **k):
    return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": blend, "curvature": 1, "spline_behavior": "smooth", **k}
def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": round(r, 5), "color": c, "blend": k.pop("blend", 0), "round": k.pop("round", 0), **k}
def ring(n, at, ro, ri, h, c, axis="y", rnd=0, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, axis=axis, round=rnd), cyl("i", [0, 0, 0], ri, h*4, c, axis=axis, mode="sub")], at=at, **k)
def sized(n, s, shapes, at=(0, 0, 0), **k):
    return grp(n, shapes, at=at, size=s, **k)

# ------------------------------------------------------------------ confetti
@type_
def confetti():
    rng = random.Random(7)
    cols = ["#ef6a62", "#f7a648", "#f4d44e", "#8fd05a", "#4fc9a4", "#5cb8e8", "#7d8fe0", "#b57ad6", "#ef7db8", "#f79a86"]
    kids, placed = [], []
    def piece(x, z, y, i, way=None):
        c = cols[rng.randrange(len(cols))]
        yaw, tilt = rng.uniform(0, 180), rng.uniform(-14, 14) if y > .006 else 0
        if way is not None: yaw = way+rng.uniform(-25, 25)
        if i % 3 == 0:
            s = cyl(f"p{i}", [0, 0, 0], rng.uniform(.0050, .0062), .0030, c, round=.3)
        else:
            s = box(f"p{i}", [0, 0, 0], [rng.uniform(.010, .015), .0030, rng.uniform(.0065, .0085)], c, round=.3)
        kids.append(grp(f"q{i}", [grp("t", [s], rotate=[tilt, 0, 0])], at=R([x, y, z]), rotate=[0, round(yaw, 1), 0]))
        placed.append((x, z, y))
    i = 0
    kids.append(cyl("bed", [0, .0016, 0], .040, .0028, "#f4d44e", round=.3))
    # a soft heap in the middle, then loose pieces spreading out, each lapping onto one already there
    for level, (rr, num) in enumerate([(.050, 55), (.044, 42), (.034, 28), (.024, 16), (.013, 8)]):
        for k in range(num):
            a = k*2.39996+level; d = rr*math.sqrt((k+.5)/num)
            piece(d*math.cos(a), d*math.sin(a), .0016+level*.0027+rng.uniform(-.0003, .0003), i); i += 1
    for k in range(13):
        a = k*2*math.pi/13+rng.uniform(-.15, .15); d = .040; end = rng.uniform(.076, .100)
        while d < end:
            d += .0085; a2 = a+rng.uniform(-.06, .06)
            piece(d*math.cos(a2), d*math.sin(a2), .0016+(i % 2)*.0012, i, -math.degrees(a2)); i += 1
    for k, (px, pz, py) in enumerate([q for q in placed[150:] if math.hypot(q[0], q[1]) > .056][::3]):
        a = math.atan2(pz, px)+(1 if k % 2 else -1)*rng.uniform(1.1, 1.9)
        piece(px+.0080*math.cos(a), pz+.0080*math.sin(a), .0016+((k+1) % 3)*.0007, k, -math.degrees(a))
    write("confetti", "A soft heap of bright paper confetti, rounds and short strips, thinning out into loose pieces that lap one another.",
          [L("Paper", kids, rough=.7)])

# ------------------------------------------------------------------ finger puppet (felt lion)
@type_
def finger_puppet():
    OR, ORD, CR, MN, MN2, DK = "#e7a13a", "#cf8626", "#f0dcae", "#8e4a22", "#a65c28", "#2a1a14"
    body_prof = [[2.02, 0], [2.14, .18], [2.05, .5], [1.84, 1.6], [1.72, 2.8], [1.78, 3.7], [1.55, 4.5], [1.0, 5.0]]
    body = grp("body", [lathe("b", [0, 0, 0], body_prof, OR), cyl("bore", [0, 0, 0], 1.62, 6.2, "#7a4a1c", mode="sub", round=.45),
                        box("hem", [0, .42, 0], [6, .07, 6], ORD, mode="seam", blend=.0)])
    belly = grp("belly", [lathe("skin", [0, 0, 0], [[r+.06, y] for r, y in body_prof], CR),
                          ball("patch", [0, 1.3, 1.9], [2.35, 4.2, 2.0], CR, mode="intersect"), box("foot", [0, 5.1, 0], [8, 10, 8], CR, mode="intersect")])
    arms = grp("arm", [spl("limb", [[1.35, 3.55, .1, .72], [2.25, 3.75, .35, .55], [3.0, 4.35, .55, .52]], OR, .2),
                       ball("paw", [3.1, 4.5, .6], [1.3, 1.35, 1.05], OR, blend=.2), ball("pad", [3.08, 4.5, 1.0], [.8, .85, .4], CR)], mirror="x")
    HY = 6.35
    mane = [ball("back", [0, HY, -.35], [4.6, 4.7, 2.3], MN),
            grp("tufts", [ball("t", [0, 0, 0], [.95, 1.75, .9], MN2, blend=.12)], at=[0, HY, -.15], repeat=rad(15, 1.95, "z")),
            grp("tufts2", [grp("turn", [ball("t", [0, 1.78, 0], [1.05, 1.5, 1.0], MN, blend=.1)], rotate=[0, 0, 12])], at=[0, HY, -.6]),
            grp("tufts_b", [ball("t", [0, 0, 0], [1.0, 1.7, 1.0], MN, blend=.12)], at=[0, HY, -.75], repeat=rad(13, 1.75, "z"))]
    face = [ball("head", [0, HY, .35], [3.5, 3.35, 2.8], OR),
            grp("ears", [ball("ear", [1.6, HY+1.72, .15], [1.35, 1.35, .8], OR), ball("in", [1.58, HY+1.7, .52], [.8, .8, .35], CR)], mirror="x"),
            ball("muzzle", [.42, HY-.62, 1.55], [1.25, 1.1, .9], CR, blend=.18, mirror="x"), ball("chin", [0, HY-1.05, 1.38], [1.2, .75, .8], CR, blend=.2),
            ball("nose", [0, HY-.22, 2.02], [.74, .5, .42], DK, blend=.06),
            rod("philtrum", [0, HY-.4, 2.07], [0, HY-.82, 2.02], .075, DK),
            grp("mouth", [spl("m", [[0, HY-.8, 2.02, .1], [.3, HY-1.02, 1.99, .09], [.66, HY-.82, 1.86, .07]], DK)], mirror="x"),
            grp("eyes", [ball("eye", [.72, HY+.34, 1.65], [.46, .54, .34], DK), ball("glint", [.8, HY+.46, 1.81], [.15, .15, .1], "#ffffff")], mirror="x")]
    write("finger_puppet", "A felt finger puppet of a lion: open tube body with a cream belly, two raised paws, a round face in a two-tone tufted mane.",
          [L("Felt", [sized("puppet", .0103, [body, belly, arms, *mane, *face])], rough=.95)],
          sockets={"head": {"takes": "head", "at": [0, .0815, .002], "size": .034}})

# ------------------------------------------------------------------ fishing rod
@type_
def fishing_rod():
    A, B = (-.90, .045, 0), (.92, .70, 0)
    P = lambda t, dy=0, dz=0: [A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t+dy, dz]
    BL, BL2, CK, CKD, ST, DK = "#3d434b", "#20242a", "#d6a468", "#a9784a", "#c3cad1", "#2a2d31"
    carbon = [rod("butt", P(.0), P(.30), .0155, BL2), rod("s1", P(.29), P(.52), .0130, BL), rod("s2", P(.51), P(.76), .0102, BL), rod("s3", P(.75), P(1.006), .0074, BL),
              rod("seat", P(.175), P(.265), .023, DK, round=.2)]
    cork = [rod("grip", P(.022), P(.165), .028, CK, round=.25), rod("fore", P(.272), P(.345), .025, CK, round=.35),
            *[rod(f"joint{i}", P(t), P(t+.004), .0284, CKD) for i, t in enumerate((.055, .130))]]
    steel = [rod("cap", P(0), P(.026), .029, DK, round=.4), rod("hood_a", P(.170), P(.190), .027, ST, round=.3), rod("hood_b", P(.247), P(.267), .027, ST, round=.3),
             rod("check", P(.345), P(.358), .017, ST, round=.3)]
    # guides: a wrap, a leg and a ring under the blank
    guides = []
    ux, uy = B[0]-A[0], B[1]-A[1]; ang = math.degrees(math.atan2(uy, ux))
    for i, (t, rr) in enumerate([(.45, .030), (.60, .025), (.74, .021), (.87, .017)]):
        p = P(t)
        guides.append(grp(f"guide{i}", [cyl("wrap", [0, 0, 0], .0120-i*.0012, .022, ST, axis="x", round=.2),
                                        rod("leg", [-.012, 0, 0], [0, -rr, 0], .0042, ST),
                                        ring("eye", [0, -rr-.008, 0], .0150, .0058, .009, ST, axis="x")], at=R(p), rotate=[0, 0, round(ang, 2)]))
    tip = P(1.0)
    guides.append(ring("tip_eye", R([tip[0]+.006, tip[1], 0]), .016, .0050, .011, ST, axis="x"))
    # reel under the seat
    s = P(.22); rx, ry = s[0], s[1]
    reel = [rod("stem", [rx, ry-.008, 0], [rx+.012, ry-.078, 0], .0085, DK),
            cyl("gear", [rx+.006, ry-.088, 0], .027, .040, DK, axis="z", round=.45),
            cyl("body", [rx+.02, ry-.090, 0], .022, .050, DK, axis="x", round=.3),
            cyl("rotor", [rx+.050, ry-.090, 0], .034, .014, ST, axis="x", round=.3),
            cyl("spool", [rx+.070, ry-.090, 0], .025, .030, "#d9dde2", axis="x"), cyl("line_on", [rx+.070, ry-.090, 0], .029, .018, "#e8eef0", axis="x", round=.2),
            cyl("lip", [rx+.089, ry-.090, 0], .033, .009, ST, axis="x", round=.4), cyl("drag", [rx+.097, ry-.090, 0], .012, .012, DK, axis="x", round=.4),
            spl("bail", [[rx+.05, ry-.09, .034, .0105], [rx+.082, ry-.135, .024, .0105], [rx+.082, ry-.135, -.024, .0105], [rx+.05, ry-.09, -.034, .0105]], ST),
            rod("shaft", [rx+.006, ry-.088, .015], [rx+.006, ry-.088, .060], .0085, ST),
            rod("crank", [rx+.006, ry-.088, .053], [rx-.035, ry-.125, .056], .0090, ST, round=.5),
            cyl("knob", [rx-.035, ry-.125, .068], .0145, .034, DK, axis="z", round=.6)]
    def shift(x):
        for k in ("at", "from", "to"):
            if k in x: x[k] = R([x[k][0]-rx, x[k][1]-ry, x[k][2]])
        if "points" in x: x["points"] = [R([q[0]-rx, q[1]-ry, q[2], q[3]]) for q in x["points"]]
        return x
    reel = [grp("reel", [shift(x) for x in reel], at=R([rx, ry, 0]), size=1.25)]
    # line
    LN = "#dfe6e8"; fx = tip[0]+.012
    line = [rod("l0", [rx+.094, ry-.052, 0], P(.45, -.0405), .0048, LN)]
    pts = [P(.45, -.0405), P(.60, -.0355), P(.74, -.0315), P(.87, -.0275), [tip[0]+.012, tip[1]-.004, 0], [fx, .215, 0]]
    line += [rod(f"l{i+1}", a, b, .0034, LN) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    line += [rod("leader", [fx, .17, 0], [fx, .085, 0], .0034, LN)]
    flt = [lathe("float_top", [fx, .192, 0], [[.027, 0], [.026, .010], [.020, .028], [.006, .040]], "#d83a30"),
           lathe("float_low", [fx, .192, 0], [[.006, -.036], [.018, -.026], [.025, -.012], [.027, 0]], "#f2ede2"),
           cyl("pin", [fx, .238, 0], .0055, .022, "#d83a30", round=.5)]
    hk = [ring("eye", [fx, .078, 0], .011, .0048, .006, ST, axis="z"),
          rod("shank", [fx, .070, 0], [fx, .028, 0], .0048, ST),
          spl("bend", [[fx, .030, 0, .0105], [fx-.012, .0105, 0, .0105], [fx-.034, .013, 0, .0105], [fx-.038, .040, 0, .0102]], ST)]
    hk[2]["points"] = [R(p[:3])+[.0102] for p in hk[2]["points"]]
    write("fishing_rod", "A spinning rod resting on its butt: cork grips, reel seat with hoods, a tapering blank in sections, ring guides, a spinning reel with bail and crank, the line down to a red and white float and a hook.",
          [L("Carbon_fibre", carbon, rough=.35), L("Cork", cork, rough=.9), L("Steel", steel+guides+reel+hk, rough=.3, metal=.75), L("Rope", line, rough=.5), L("Plastic", flt, rough=.25)])

# ------------------------------------------------------------------ handcuffs
@type_
def handcuffs():
    SV, SV2, DK = "#c4c9cf", "#9aa1aa", "#454a52"
    y = .0085
    cuffs = []
    for sx in (-1, 1):
        cx = .090*sx
        k = [ring("band", [cx, y, 0], .050, .036, .0115, SV, rnd=.5),
             ring("groove", [cx, y+.0062, 0], .0436, .0418, .0035, SV2), 
             box("parting", [cx, y, .044], [.0022, .03, .02], DK, mode="sub"),
             cyl("hinge", [cx+.030*sx, y, .0335], .0095, .0148, SV2, round=.35), cyl("pin", [cx+.030*sx, y+.0074, .0335], .0036, .003, DK),
             grp("lock", [box("case", [0, 0, 0], [.036, .0165, .034], SV, round=.45), box("face", [0, .0083, 0], [.028, .0014, .026], SV2, round=.2),
                          cyl("keyhole", [.004*sx, .009, -.002], .0036, .003, DK), box("slot", [.004*sx, .009, .0035], [.0022, .003, .007], DK),
                          grp("rivets", [cyl("r", [-.009*sx, .0088, 0], .0026, .003, DK, round=.5)], repeat=lin(1, 1, 2, 0, 0, .015))],
                 at=R([cx-.036*sx, y, -.029]), rotate=[0, -38*sx, 0]),
             cyl("eye", [cx-.052*sx, y, -.040], .0075, .008, SV2, round=.4)]
        cuffs.append(grp(f"cuff{sx}", k))
    def link(n, x, z, flat, a=0):
        return grp(n, [grp("l", [box("o", [0, 0, 0], [.028, .0075, .019] if flat else [.028, .016, .0062], SV, round=.9),
                                box("i", [0, 0, 0], [.016, .03, .0075] if flat else [.016, .0065, .03], SV, round=.9, mode="sub")])], at=R([x, y, z]), rotate=[0, a, 0])
    xs = [-.0345, -.0173, 0, .0173, .0345]
    zs = [-.0405, -.0445, -.0465, -.0445, -.0405]
    chain = [link(f"c{i}", x, z, i % 2 == 1, [-18, -10, 0, 10, 18][i]) for i, (x, z) in enumerate(zip(xs, zs))]
    KY = .006
    key = [ring("bow", [0, KY, -.020], .016, .0085, .0065, SV, rnd=.5),
           ring("keyring", [0, KY, -.0385], .0125, .0085, .0045, SV2),
           rod("shaft", [0, KY, -.006], [0, KY, .040], .0042, SV, round=.3),
           cyl("collar", [0, KY, -.001], .0062, .007, SV, axis="z", round=.3),
           box("bit", [.007, KY, .032], [.012, .0055, .007], SV), box("bit2", [.006, KY, .0225], [.009, .0055, .005], SV)]
    write("handcuffs", "Toy handcuffs lying open-side up: two double-strand rings with hinge and parting line, riveted lock cases with keyholes, a five link chain and a little key on its ring.",
          [L("Plastic", cuffs+chain, rough=.22, metal=.55), L("Plastic_key", key, rough=.22, metal=.55)],
          mats={"Plastic_key": {"material": "plastic"}}, parts={"key": {"layers": ["Plastic_key"], "joint": "loose"}})

# ------------------------------------------------------------------ kaleidoscope
@type_
def kaleidoscope():
    PA, BR, BR2 = "#e6c88f", "#bf9442", "#8d6a28"
    Y = .040
    def tube(n, x0, x1, r, c, **k): return cyl(n, [(x0+x1)/2, Y, 0], r, x1-x0, c, axis="x", **k)
    card = [tube("main", -.112, .030, .0322, PA), tube("drum", .028, .112, .0362, PA)]
    rng = random.Random(3)
    pats = []
    for ci, col in enumerate(["#c8502f", "#3f7f8c", "#6d8b3a", "#e58a2c", "#7b3f63"]):
        spots = []
        for j, (x0, x1, r) in enumerate([(-.094, .012, .0322), (.046, .096, .0362)]):
            nrow = 3 if j == 0 else 2
            for q in range(nrow):
                for k in range(2):
                    a = (k*180 + ci*72 + q*47 + j*31) % 360
                    x = x0+(x1-x0)*(q+.5)/nrow+(ci-2)*.0042
                    s = ball(f"s{j}{q}{k}", [0, r, 0], [.024, .014, .0105], col, rotate=[0, rng.choice((-50, -30, 30, 50)), 0])
                    spots.append(grp(f"a{j}{q}{k}", [s], at=R([x, Y, 0]), rotate=[a, 0, 0]))
        skin = grp("skin", [tube("m", -.096, .014, .0322+.0003+ci*.00008, col), tube("d", .046, .098, .0362+.0003+ci*.00008, col)], mode="intersect")
        pats.append(grp(f"pattern{ci}", [grp("spots", spots), skin]))
    def band(n, x, r, w, c=BR): return cyl(n, [x, Y, 0], r, w, c, axis="x", round=.45)
    brass = [band("eye_cap", -.114, .0368, .022), band("eye_bead", -.101, .0352, .006, BR2), ring("eye_lip", [-.1255, Y, 0], .030, .020, .009, BR, axis="x", rnd=.4),
             band("b1", -.094, .0340, .005), band("m0", .018, .0385, .010), band("m1", .029, .0398, .012, BR2), band("m2", .040, .0386, .008),
             band("end_bead", .099, .0380, .006, BR2),
             grp("end_cap", [band("c", .114, .040, .024), cyl("cup", [.127, Y, 0], .031, .016, BR2, axis="x", mode="sub")])]
    brass.append(grp("peep", [cyl("o", [0, 0, 0], .0362, .022, BR, axis="x"), cyl("h", [0, 0, 0], .019, .08, BR2, axis="x", mode="sub")], at=[-.1175, Y, 0]))
    brass = brass[1:]  # the peep tube replaces the solid eye cap
    glass = [cyl("lens", [-.1205, Y, 0], .0195, .008, "#56707c", axis="x", round=.5),
             cyl("window", [.117, Y, 0], .0315, .006, "#cfe3e8", axis="x")]
    beads = [(0, 0, "#d93f3f", 0), (.014, .004, "#2f7fd0", 30), (-.012, .009, "#f2c230", 60), (.004, -.015, "#35a95a", 10), (-.015, -.008, "#9a50c0", 45),
             (.002, .0175, "#ef7a2a", 20), (.018, -.012, "#e65f9c", 70), (-.003, -.001, "#f2f2f2", 45), (-.019, .004, "#2fb3b0", 15), (.015, .015, "#d93f3f", 50)]
    for i, (z, dy, c, a) in enumerate(beads):
        glass.append(box(f"bead{i}", [.1205+(i % 3)*.0006, Y+dy, z], [.004, .0105, .0105], c, round=.35, rotate=[a, 0, 0]))
    write("kaleidoscope", "A kaleidoscope lying down: patterned paper tube in two widths, brass peephole with lens, stacked brass rings at the joint and a brass end cup holding coloured glass pieces.",
          [L("Cardboard", card+pats, rough=.6), L("Brass", brass, rough=.3, metal=.8), L("Clear_glass", glass, rough=.1)])

# ------------------------------------------------------------------ kazoo
@type_
def kazoo():
    RD, RD2, GD, GD2 = "#cf2b25", "#8c1a17", "#d9ac45", "#94702a"
    Y = .0110
    def body(n, x0, x1, h, w, c, rnd, cone=0, **k):
        return box(n, [(x0+x1)/2, Y, 0], [h, x1-x0, w], c, rotate=[0, 0, -90], round=rnd, cone=cone, **k)
    red = [body("shell", -.060, .060, .0220, .0290, RD, .32, cone=.62),
           body("mouth", -.075, -.020, .0156, .0222, RD2, .5, mode="sub"),
           box("vent", [.062, Y, 0], [.030, .0055, .0090], RD2, round=.8, mode="sub"),
           box("moulding", [.010, Y, 0], [.13, .0016, .05], RD2, mode="seam", blend=.0012),
           lathe("collar", [-.004, 0, 0], [[.0134, .0160], [.0120, .0215], [.0122, .0262], [.0138, .0285]], RD),
           cyl("well", [-.004, .030, 0], .0084, .022, RD2, mode="sub")]
    gold = [ring("cap", [-.004, .0305, 0], .0142, .0084, .0062, GD, rnd=.6), ring("thread", [-.004, .0274, 0], .0137, .0084, .0022, GD2),
            ring("inner", [-.004, .0265, 0], .0088, .0050, .0040, GD2), cyl("membrane", [-.004, .0235, 0], .0090, .0030, "#e8dcae"),
            cyl("eyelet", [-.004, .0252, 0], .0030, .0016, GD, round=.5)]
    write("kazoo", "A kazoo: a flat rounded body tapering from the wide mouth opening to the small end vent, a raised collar and a turned gold buzzer cap with its membrane.",
          [L("Plastic", [grp("turned", red, rotate=[0, 180, 0])], rough=.18), L("Brass", [grp("turned", gold, rotate=[0, 180, 0])], rough=.25, metal=.8)])

# ------------------------------------------------------------------ pinwheel
@type_
def pinwheel():
    cols = ["#f0682c", "#f8c92e", "#4db04a", "#2489d8", "#7d52b8", "#e8479a", "#ee4a3c", "#22b3b0"]
    HY, T, RC, CX = .315, .0042, .078, .004
    blades = []
    for i, c in enumerate(cols):
        sheet = grp("sheet", [cyl("o", [CX, .07, RC], RC, .2, c, axis="y"), cyl("i", [CX, .07, RC], RC-T, .24, c, axis="y", mode="sub"),
                              box("front", [.02, .07, .022], [.16, .2, .054], c, mode="intersect")])
        # a sickle: a round belly, its upper left scooped out so that the tip hooks over
        cut = grp("outline", [cyl("belly", [.012, .062, .02], .068, .2, c, axis="z"),
                              cyl("scoop", [-.048, .096, .02], .062, .3, c, axis="z", mode="sub"),
                              box("edge", [-.0635, .02, .02], [.11, .3, .3], c, mode="sub", rotate=[0, 0, 12])], mode="intersect")
        blades.append(grp(f"blade{i}", [sheet, cut], at=R([0, HY, .0002*i]), rotate=[0, 0, -45*i]))
    hub = [cyl("backing", [0, HY, -.001], .017, .010, "#e9d9a8", axis="z", round=.4),
           cyl("button", [0, HY, .013], .016, .014, "#f3dc8c", axis="z", round=.7), cyl("pin", [0, HY, .021], .0075, .008, "#5f9a45", axis="z", round=.7),
           rod("axle", [0, HY, -.030], [0, HY, .014], .0052, "#e9d9a8"),
           cyl("stop", [0, HY, -.030], .0105, .007, "#e9d9a8", axis="z", round=.4)]
    wood = [rod("stick", [0, 0, -.022], [0, HY+.012, -.022], .0082, "#d9a86a", round=.25)]
    write("pinwheel", "A pinwheel: eight curled paper sails in bright colours round a pinned hub, on a round wooden stick.",
          [L("Paper", blades, rough=.55), L("Lumber", wood, rough=.6), L("Plastic", hub, rough=.3)],
          parts={"wheel": {"layers": ["Paper", "Plastic"], "joint": "spin", "pivot": [0.0, HY, 0.0], "axis": [0, 0, 1]}})

# ------------------------------------------------------------------ pogo stick
@type_
def pogo_stick():
    RD, RD2, CH, SP, RB, RB2 = "#d22d27", "#93201c", "#cfd4d9", "#9298a0", "#24262a", "#3a3d42"
    tubes = grp("side", [spl("tube", [[.058, .37, 0, .0175], [.058, .66, 0, .0175], [.055, .84, 0, .0175], [.019, .93, 0, .0175], [.019, 1.02, 0, .0175], [.050, 1.13, 0, .0170], [.105, 1.17, 0, .0165], [.165, 1.172, 0, .0165]], RD),
                         rod("bar", [.160, 1.172, 0], [.235, 1.172, 0], .0125, CH),
                         cyl("bolt", [.058, .385, .016], .009, .012, CH, axis="z", round=.5), cyl("foot_bolt", [.058, .385, -.016], .009, .012, CH, axis="z", round=.5),
                         cyl("socket", [.058, .405, 0], .022, .075, RD2, round=.25)], mirror="x")
    deck = [grp("foot_deck", [box("plate", [0, .346, 0], [.34, .070, .056], RD, round=.12),
                              box("slant", [.1475, .2923, 0], [.40, .10, .2], RD, mode="sub", rotate=[0, 0, 23.4], mirror="x")]),
            cyl("boss", [0, .312, 0], .030, .045, RD2, round=.25),
            cyl("clamp", [0, .965, 0], .044, .034, RD, round=.35), cyl("clamp2", [0, 1.005, 0], .040, .018, RD2, round=.4),
            cyl("cross", [0, .835, 0], .042, .040, RD, round=.3), cyl("collar", [0, .805, 0], .030, .025, RD2, round=.3)]
    spring = [rod("plunger", [0, .045, 0], [0, .84, 0], .0185, CH), cyl("top", [0, .80, 0], .038, .018, CH, round=.4), cyl("seat", [0, .405, 0], .038, .020, CH, round=.4),
              grp("coil", [ring("turn", [0, 0, 0], .037, .022, .0135, SP, rnd=.85)], at=[0, .602, 0], repeat=lin(1, 17, 1, 0, .0226, 0))]
    rubber = [lathe("tip", [0, 0, 0], [[.028, 0], [.036, .008], [.034, .022], [.024, .050], [.022, .075]], RB),
              grp("treads", [box("pad", [.125, .384, 0], [.082, .012, .062], RB, round=.5),
                             grp("ribs", [box("rib", [0, 0, 0], [.008, .006, .056], RB2, round=.4)], at=[.125, .391, 0], repeat=lin(4, 1, 1, .018, 0, 0)),
                             cyl("grip", [.245, 1.172, 0], .0235, .105, RB, axis="x", round=.25),
                             cyl("flange", [.194, 1.172, 0], .031, .010, RB, axis="x", round=.5),
                             cyl("butt", [.298, 1.172, 0], .028, .012, RB2, axis="x", round=.5),
                             grp("rings", [cyl("r", [0, 0, 0], .0255, .008, RB2, axis="x", round=.5)], at=[.245, 1.172, 0], repeat=lin(5, 1, 1, .018, 0, 0))], mirror="x")]
    write("pogo_stick", "A pogo stick: two red tubes around a coil spring on a chrome plunger with a rubber tip, a tapered foot deck with ribbed treads, and handlebars that part in a Y with rubber grips.",
          [L("Steel", [tubes, *deck, *spring], rough=.25, metal=.6), L("Rubber", rubber, rough=.85)])

# ------------------------------------------------------------------ sparkler
@type_
def sparkler():
    ST, CO, CO2 = "#c2c7cd", "#77736d", "#8a857c"
    wire = [rod("wire", [0, 0, 0], [0, .300, 0], .0036, ST, round=.5)]
    coat = [lathe("coat", [0, 0, 0], [[.0040, .128], [.0072, .137], [.0078, .165], [.0072, .190], [.0079, .220], [.0074, .250], [.0078, .275], [.0066, .292], [.0040, .2985]], CO),
            lathe("tip", [0, 0, 0], [[.0075, .270], [.0081, .276], [.0069, .2925], [.0042, .2995], [.0015, .301]], CO2)]
    paper = [lathe("wrap", [0, 0, 0], [[.0040, .014], [.0062, .017], [.0062, .066], [.0040, .069]], "#d0342c"),
             cyl("band_a", [0, .030, 0], .0066, .005, "#f2c53a", round=.4), cyl("band_b", [0, .054, 0], .0066, .005, "#f2c53a", round=.4)]
    write("sparkler", "An unlit sparkler: a thin steel wire, its upper part thickly coated in grey, a small paper wrap to hold it by.",
          [L("Steel", wire, rough=.3, metal=.8), L("Gunpowder", coat, rough=.95), L("Paper", paper, rough=.7)],
          sockets={"flame": {"for": "fire", "at": [0, .29, 0], "size": .016}})

# ------------------------------------------------------------------ yo-yo
@type_
def yo_yo():
    RD, RD2, YL, BL, ST = "#d5262b", "#8f171c", "#f7c62f", "#2363c4", "#efe5cc"
    CY = .340   # group units: the body group is sized .12, the string .1
    half = grp("half", [lathe("shell", [0, 0, 0], [[.27, .045], [.322, .065], [.342, .105], [.335, .150], [.300, .190], [.245, .214], [.205, .218]], RD),
                        cyl("dish", [0, .235, 0], .205, .06, RD2, mode="sub", round=.3),
                        cyl("face", [0, .199, 0], .197, .024, YL, round=.2),
                        cyl("centre", [0, .214, 0], .058, .018, BL),
                        *[grp(f"ray{i}", [box("r", [0, 0, .112], [.11, .018, .15], BL),
                                        box("flank", [.083, 0, .143], [.12, .05, .34], BL, mode="sub", rotate=[0, -22.9, 0], mirror="x")],
                              at=[0, .214, 0], rotate=[0, 180+72*i, 0]) for i in range(5)]])
    def side(n, rot): return grp(n, [half], at=[0, CY, 0], rotate=[rot, 0, 0])
    body = [side("front", 90), side("back", -90), cyl("axle", [0, CY, 0], .085, .12, RD2, axis="z")]
    r = .026
    pts = [[0, .31, 0], [.12, .18, 0], [.28, .045, .06], [.50, r, .30], [.82, r, .46], [1.12, r, .34], [1.26, r, .02], [1.45, r, -.20], [1.84, r, -.14], [1.94, r, .14], [1.70, r, .34], [1.32, r, .22], [1.16, r*2.6, -.02], [1.00, r, -.28], [.72, r, -.34], [.56, r, -.12]]
    cord = [spl("cord", [p+[r] for p in pts], ST), ball("knot", [.56, .04, -.12], [.085, .075, .085], ST)]
    write("yo_yo", "A red yo-yo standing on its rim, both faces dished with a yellow disc and a blue star, its white string running out along the ground in a loose loop.",
          [L("Plastic", [sized("yoyo", .12, body)], rough=.16), L("Cotton", [sized("string", .1, cord)], rough=.9)])

# ------------------------------------------------------------------ almonds
@type_
def almonds():
    C = ["#da9a5c", "#d08d50", "#e3a86a"]; DK = "#a86a36"
    prof = [[.22, -1.20], [.52, -1.05], [.70, -.68], [.74, -.22], [.63, .30], [.42, .72], [.22, 1.04], [.08, 1.27], [.02, 1.40]]
    def nut(i, at, yaw, tilt=0, roll=0):
        c = C[i % 3]
        n = grp("n", [lathe("form", [0, 0, 0], prof, c), ball("flat", [0, 0, 0], [3.4, 4.6, .96], c, mode="intersect"),
                      box("line", [.20, 0, 0], [.035, 1.75, 2], DK, mode="seam", blend=.045, mirror="x")])
        return grp(f"almond{i}", [grp("t", [grp("lie", [n], rotate=[90, 0, 0])], rotate=[roll, 0, tilt])], at=at, rotate=[0, yaw, 0])
    spots = [(-2.9, .46, -1.0, 20, 0, 4), (-.9, .46, -1.9, -40, 0, -5), (1.2, .46, -1.6, 15, 0, 6), (3.2, .46, -.6, -65, 0, 0), (-3.0, .46, 1.0, -25, 0, -6),
             (-.8, .46, .2, 75, 0, 0), (1.3, .46, .3, -15, 0, 5), (-1.6, .46, 2.0, 35, 0, 0), (.6, .46, 2.1, -50, 0, -4), (2.8, .46, 1.3, 30, 0, 5),
             (-1.9, 1.15, -.5, -55, 6, 12), (.2, 1.15, -.9, 50, -8, -8), (2.0, 1.15, .1, 5, 10, 8), (-.4, 1.15, 1.1, -10, -6, 10), (-2.2, 1.1, 1.0, 62, 8, -10),
             (-.7, 1.8, .0, 28, -10, 6), (1.0, 1.75, .3, -38, 12, -8)]
    write("almonds", "A small heap of shelled almonds: pointed, flattened kernels with two fine ridges, lying across one another.",
          [L("Food", [sized("heap", .0102, [nut(i, R(q[:3]), q[3], q[4], q[5]) for i, q in enumerate(spots)])], rough=.55)])

BOWL_O = [[2.7, 0], [2.95, .15], [2.95, .55], [4.3, 1.2], [5.4, 2.6], [5.95, 4.4], [6.05, 6.0]]
BOWL_I = [[.6, .95], [2.8, 1.25], [4.3, 2.0], [5.15, 3.3], [5.55, 4.8], [5.65, 6.4]]
def bowl(c, rim, hi=None):
    return [grp("bowl", [lathe("outer", [0, 0, 0], BOWL_O, c), lathe("inner", [0, 0, 0], BOWL_I, hi or c, mode="sub"),
                         ring("lip", [0, 5.98, 0], 6.15, 5.56, .36, rim, rnd=.9), ring("line", [0, 4.95, 0], 6.02, 5.6, .24, rim, rnd=.5)])]

# ------------------------------------------------------------------ applesauce
@type_
def applesauce():
    SA, SA2, BL, BL2, ST = "#e9bb4c", "#d9a73c", "#3f7ec2", "#e9eef4", "#c9ced4"
    sauce = [lathe("fill", [0, 0, 0], [[.6, .9], [2.85, 1.2], [4.35, 1.95], [5.22, 3.3], [5.58, 4.75], [5.45, 4.95], [3.0, 5.05], [.3, 5.15]], SA),
             ball("heap", [-.9, 4.95, -.6], [5.4, 1.15, 4.8], SA, blend=.8), ball("heap2", [1.2, 4.9, 1.6], [3.6, .85, 3.2], SA, blend=.8),
             spl("swirl", [[.1, 5.75, -.5, .12], [-1.7, 5.65, .1, .26], [-1.3, 5.5, 1.7, .30], [.9, 5.4, 1.9, .30], [2.2, 5.35, .1, .28], [1.2, 5.4, -2.2, .26], [-1.8, 5.35, -2.3, .12]], SA2, .35, mode="sub"),
             ball("dollop", [-.5, 5.55, .1], [1.7, .75, 1.6], SA, blend=.45),
             ball("lump", [-3.4, 4.9, 1.6], [1.5, .6, 1.3], SA, blend=.4), ball("lump2", [2.9, 4.9, -2.6], [1.4, .55, 1.2], SA, blend=.4)]
    spoon = [ball("scoop", [1.7, 5.05, -.9], [2.9, .9, 2.0], ST, rotate=[0, 0, 24]),
             spl("handle", [[2.6, 5.4, -.95, .27], [4.6, 6.15, -1.1, .24], [6.2, 6.75, -1.25, .27], [7.4, 7.5, -1.35, .36], [8.3, 8.0, -1.45, .40]], ST, .15),
             ball("end", [8.35, 8.02, -1.45], [2.0, .55, 1.25], ST, rotate=[0, 0, 30], blend=.3)]
    write("applesauce", "A blue bowl with a pale lip and line, filled with smooth golden applesauce swirled by the spoon that stands in it.",
          [L("Ceramic", [sized("b", .01, bowl(BL, BL2))], rough=.2), L("Food", [sized("s", .01, sauce)], rough=.4), L("Steel", [sized("p", .01, spoon)], rough=.2, metal=.85)],
          parts={"spoon": {"layers": ["Steel"], "joint": "loose"}})

# ------------------------------------------------------------------ asparagus
@type_
def asparagus():
    G, G2, PALE, TIP, PUR, RAF = "#86a83c", "#9bb94a", "#d8dfa0", "#6f8f33", "#77605a", "#c9a063"
    rng = random.Random(5)
    spears = [(.56, -1.68, -.3), (.55, -.56, .4), (.56, .56, -.1), (.55, 1.68, .2), (1.48, -1.12, .7), (1.50, 0, -.6), (1.48, 1.12, .9), (2.40, -.50, .1)]
    kids = []
    for i, (y, z, dx) in enumerate(spears):
        c = G if i % 3 else G2; x0, x1 = -10.3+dx*.8, 7.6+dx
        yaw = rng.uniform(-.25, .25)
        stalk = [rod("stalk", [x0, 0, 0], [x1, 0, yaw], .54, c, round=.2),
                 rod("foot", [x0-.03, 0, -.002], [x0+1.5, 0, .02], .552, "#bcc978", round=.15),
                 cyl("cut", [x0-.06, 0, 0], .43, .05, PALE, axis="x")]
        bud = [lathe("bud", [0, 0, 0], [[.53, -.3], [.78, .7], [.76, 1.6], [.54, 2.5], [.26, 3.2], [.05, 3.55]], TIP)]
        for k in range(8):
            a = k*137.5+i*40; h = .15+k*.40; rr = .66-max(0, h-1.0)*.22
            bud.append(grp(f"b{k}", [ball("bract", [rr, 0, 0], [.42, 1.30, .72], PUR if k % 2 else "#a9c35a", rotate=[0, 0, 4])], at=[0, round(h, 2), 0], rotate=[0, round(a % 360, 1), 0]))
        stalk.append(grp("tip", [grp("turn", bud, rotate=[0, 0, -90])], at=R([x1, 0, yaw])))
        for k, xx in enumerate((x1-2.2, x1-5.0)):
            stalk.append(ball(f"scale{k}", [xx+i*.31 % 1.3, .30 if k else .22, .40 if (i+k) % 2 else -.40], [1.25, .34, .42], PUR))
        kids.append(grp(f"spear{i}", stalk, at=[0, y, z]))
    loop = [(-2.34, .60), (-1.75, 1.85), (-.85, 2.85), (-.30, 3.10), (.45, 2.6), (1.15, 2.1), (2.05, 1.3), (2.34, .55), (1.6, .10), (0, .10), (-1.6, .10), (-2.34, .60)]
    tie = [spl(f"wrap{j}", [[x, y, z, .17] for z, y in loop], RAF) for j, x in enumerate((-2.6, -2.2))]
    top = [-2.4, 3.2, -.3]
    tie += [ball("knot", top, [.75, .55, .65], RAF)]
    for sx, dz in ((-1, -.9), (1, .9)):
        tie.append(spl("bow", [top+[.17], [-2.4+sx*1.4, 3.85, -.3+dz*.6, .17], [-2.4+sx*2.2, 3.35, -.3+dz, .17], [-2.4+sx*1.2, 3.0, -.3+dz*.5, .17], top+[.17]], RAF))
    tie += [spl("tail_a", [top+[.17], [-3.0, 2.9, 1.1, .17], [-3.5, 1.9, 2.2, .16], [-4.0, .7, 2.75, .15]], RAF),
            spl("tail_b", [top+[.17], [-1.7, 3.0, 1.0, .17], [-1.2, 1.9, 2.25, .16], [-1.1, .5, 2.75, .15]], RAF)]
    write("asparagus", "A bunch of green asparagus lying on its side: pale cut ends, little purple scales, closed pointed buds, tied with raffia in a bow.",
          [L("Vegetable", [sized("bunch", .01, kids)], rough=.55), L("Raffia", [sized("tie", .01, tie)], rough=.9)])

# ------------------------------------------------------------------ blackberry
@type_
def blackberry():
    COL = ["#43294f", "#322040", "#53305a"]
    ax, ay, cy = 6.1, 7.6, 9.9
    beads = [ball("core", [0, cy, 0], [ax*2, ay*2, ax*2], "#160e1c")]
    n, rng = 62, random.Random(11)
    for i in range(n):
        u = 1-2*(i+.5)/n
        if u > .93: continue
        a = i*2.39996; q = math.sqrt(1-u*u); d = rng.uniform(4.4, 5.1)*(1-.14*max(0, -u-.5))
        beads.append(ball(f"d{i}", R([ax*q*math.cos(a), cy+ay*u, ax*q*math.sin(a)]), [round(d, 2)]*3, COL[i % 3]))
    beads.append(ball("end", [0, 3.0, 0], [5.4, 5.4, 5.4], COL[0]))
    G, G2 = "#4f8a2c", "#3c6b22"
    cap = [ball("seat", [0, cy+ay+1.4, 0], [6.4, 2.2, 6.4], G2),
           *[grp(f"s{k}", [ball("sepal", [3.9, 0, 0], [7.0, 1.3, 3.0], G, rotate=[0, 0, -20])], at=[0, round(cy+ay+1.9, 2), 0], rotate=[0, 72*k+10, 0]) for k in range(5)],
           spl("stem", [[0, cy+ay+1.5, 0, 1.35], [.3, cy+ay+3.6, 0, 1.15], [1.5, cy+ay+5.2, .2, 1.1]], G2),
           ball("stem_end", [1.55, cy+ay+5.25, .2], [2.3, 2.0, 2.3], "#86a552", blend=.2)]
    write("blackberry", "One ripe blackberry: glossy dark drupelets packed round a core, a star of green sepals and a short bent stem.",
          [L("Fruit", [sized("berry", .001, beads)], rough=.12), L("Leaf", [sized("cap", .001, cap)], rough=.6)])

# ------------------------------------------------------------------ caramel
@type_
def caramel():
    C = ["#c0782a", "#b36c22", "#c98334"]; PAP, PAP2 = "#ecd9a6", "#d9bf80"
    def cube(n, at, yaw, c, tilt=0):
        x, y, z = at
        return grp(n, [box("body", [0, 0, 0], [2.0, 1.75, 2.0], c, round=.28),
                       box("foot", [0, -.74, 0], [2.14, .27, 2.14], c, round=.95, blend=.25),
                       ball("dimple", [.15, 1.33, -.1], [1.7, 1.0, 1.6], c, mode="sub", blend=.3)], at=at, rotate=[0, yaw, tilt])
    sugar = [cube("a", [-1.2, .875, -.55], 14, C[0]), cube("b", [1.1, .875, -.85], -20, C[1]), cube("c", [-.55, .875, 1.45], -32, C[2]),
             cube("top", [-.15, 2.50, -.25], 28, C[0], 3), box("wrapped_core", [1.62, .76, 1.3], [1.75, 1.3, 1.6], C[1], round=.3, rotate=[0, 32, 0])]
    def end(sx):
        return grp(f"end{sx}", [grp("fan", [lathe("flare", [0, 0, 0], [[.20, 0], [.26, .2], [.55, .5], [.95, .95], [.90, 1.05]], PAP),
                                              ball("flat", [0, .3, 0], [4, 5, .62], PAP, mode="intersect"),
                                              grp("folds", [box("fold", [0, 0, 0], [.07, .6, 1.2], PAP2, round=.4)], at=[0, .9, 0], mode="sub", repeat=lin(3, 1, 1, .45, 0, 0))],
                                     rotate=[0, 0, -90*sx])], at=[.95*sx, 0, 0])
    wrap = [box("sleeve", [0, 0, 0], [1.95, 1.50, 1.82], PAP, round=.4), box("seam", [0, .6, .3], [2.2, .6, .09], PAP2, mode="seam", blend=.07),
            end(1), end(-1), cyl("twist", [0, 0, 0], .2, 2.45, PAP2, axis="x", round=.4)]
    write("caramel", "A little pile of soft golden caramel squares with rounded, slightly sunken tops, and one in waxed paper twisted at both ends.",
          [L("Sugar", [sized("sweets", .01, sugar)], rough=.16), L("Paper", [sized("w", .01, [grp("wrap", wrap, at=[1.62, .76, 1.3], rotate=[0, 32, 0])])], rough=.45)])

# ------------------------------------------------------------------ chestnut
@type_
def chestnut():
    BR, BR2, PALE, TUFT = "#6b2a14", "#4a1c0e", "#c49a68", "#a88a5c"
    prof = [[.80, 0], [1.45, .16], [1.86, .62], [1.93, 1.25], [1.72, 1.90], [1.22, 2.50], [.62, 2.90], [.24, 3.12], [.08, 3.30]]
    flat = lambda c, g=0: ball("flat", [0, 1.55, .04], [4.3+g, 6.6+g, 2.9+g], c, mode="intersect")
    nut = grp("nut", [lathe("shell", [0, 0, 0], prof, BR), flat(BR),
                      grp("streaks", [box("line", [0, 1.9, 0], [.035, 1.9, 4], BR2)], mode="seam", blend=.03),
                      grp("streak_b", [box("line", [.62, 1.7, 0], [.035, 1.8, 4], BR2, rotate=[0, 0, 13], mirror="x")], mode="seam", blend=.03)])
    scar = grp("scar", [lathe("skin", [0, 0, 0], [[r+.04, y] for r, y in prof], PALE), flat(PALE, .08),
                        ball("edge", [0, -.55, 0], [6.4, 2.7, 6.0], PALE, mode="intersect")])
    tuft = [lathe("tip", [0, 3.18, 0], [[.17, 0], [.13, .16], [.04, .34]], TUFT),
            grp("hair", [spl("h", [[0, 3.22, 0, .055], [.11, 3.45, 0, .035], [.24, 3.55, 0, .018]], TUFT)], mirror="x")]
    write("chestnut", "A glossy sweet chestnut standing on its broad pale scar, one side flatter, with a little dry tip.",
          [L("Food", [sized("c", .0102, [nut, scar, *tuft])], rough=.2)])

# ------------------------------------------------------------------ coleslaw
@type_
def coleslaw():
    rng = random.Random(9)
    GB, GB2 = "#3f8f57", "#e6efe4"
    base = [lathe("fill", [0, 0, 0], [[.6, .9], [2.85, 1.2], [4.35, 1.95], [5.22, 3.3], [5.58, 4.8], [5.45, 5.5], [4.4, 6.5], [2.6, 7.2], [.4, 7.5]], "#e4e2b4")]
    cols = ["#f1f0d2", "#e7edc0", "#cbdb98", "#f6f3df", "#b9d084", "#ee8a2c"]
    shreds = []
    N = 130
    for i in range(N):
        t = (i+.5)/N; d = 5.1*math.sqrt(t); a = i*2.39996
        h = 7.5-2.0*(d/5.45)**2.2
        x, z = d*math.cos(a), d*math.sin(a)
        c = "#ee8a2c" if i % 6 == 3 else cols[rng.randrange(5)]
        s = box("s", [0, 0, 0], [rng.uniform(1.5, 2.5), .20, rng.uniform(.26, .40)], c, round=.6)
        slope = math.degrees(math.atan(.8*(d/5.45)**1.2))
        shreds.append(grp(f"q{i}", [grp("y", [grp("t", [s], rotate=[rng.uniform(-18, 18), 0, rng.uniform(-22, 22)])], rotate=[0, round(rng.uniform(0, 180), 1), 0])],
                          at=R([x, h+rng.uniform(-.05, .3), z])))
    write("coleslaw", "A green bowl heaped with coleslaw: thin shreds of white and green cabbage with slivers of orange carrot over a creamy mound.",
          [L("Ceramic", [sized("b", .0142, bowl(GB, GB2))], rough=.2), L("Vegetable", [sized("salad", .0142, base+shreds)], rough=.45)])

# ------------------------------------------------------------------ crackers
@type_
def crackers():
    TOP, EDGE, HOLE = "#e8bc68", "#c08438", "#9a6424"
    W = 5.6; step = W/8
    def cracker(n, i=0):
        h = W/2
        notch = [grp("nx", [cyl("o", [0, 0, 0], .17, 2, EDGE)], at=[0, 0, h+.05], repeat=lin(9, 1, 1, step, 0, 0)),
                 grp("nx2", [cyl("o", [0, 0, 0], .17, 2, EDGE)], at=[0, 0, -h-.05], repeat=lin(9, 1, 1, step, 0, 0)),
                 grp("nz", [cyl("o", [0, 0, 0], .17, 2, EDGE)], at=[h+.05, 0, 0], repeat=lin(1, 1, 9, 0, 0, step)),
                 grp("nz2", [cyl("o", [0, 0, 0], .17, 2, EDGE)], at=[-h-.05, 0, 0], repeat=lin(1, 1, 9, 0, 0, step))]
        for q in notch: q["mode"] = "sub"
        return grp(n, [box("dough", [0, 0, 0], [W, .42, W], EDGE, round=.3), box("top", [0, .12, 0], [W-.6, .28, W-.6], TOP, round=.9),
                       box("under", [0, -.12, 0], [W-.6, .28, W-.6], TOP, round=.9), *notch,
                       grp("holes", [cyl("h", [0, 0, 0], .17, 1.2, HOLE)], mode="sub", repeat=lin(3, 1, 3, 1.45, 0, 1.45))])
    stack = [grp(f"st{i}", [cracker("c")], at=[x, .25+i*.47, z], rotate=[0, a, 0]) for i, (x, z, a) in
             enumerate([(0, 0, 2), (.12, -.08, -5), (-.1, .06, 4), (.06, .1, -2), (-.06, -.1, 7), (.04, 0, -4)])]
    ang = 40; t = math.radians(ang); Y0 = .5*W*math.sin(t)+.21*math.cos(t); Z0 = 2.75+2.55/math.tan(t)-.35
    lean = grp("lean", [cracker("c")], at=R([.35, Y0-.03, Z0]), rotate=[ang, 0, 0])
    write("crackers", "A stack of square golden crackers with scalloped edges and nine docking holes, one leaning against it.",
          [L("Bread", [sized("pile", .01, stack+[lean])], rough=.75)])

# ------------------------------------------------------------------ cranberries
@type_
def cranberries():
    rng = random.Random(4)
    C = ["#b3121f", "#c41b25", "#9d0e1c", "#cc2a2a"]
    spots = [(-2.9, .8, -.6), (-1.3, .8, -1.9), (.5, .8, -2.0), (2.2, .8, -1.2), (-1.5, .8, -.2), (.2, .8, -.4), (1.8, .8, .4), (-2.5, .8, 1.1), (-.8, .8, 1.3),
             (.8, .8, 1.4), (3.2, .8, .0), (-1.9, 1.95, -.9), (-.3, 1.95, -1.2), (1.2, 1.95, -.6), (-1.5, 1.95, .5), (.2, 1.95, .5), (1.7, 1.9, .8),
             (-.7, 3.0, -.3), (.8, 2.95, -.1), (2.8, .8, 2.2), (-3.6, .8, .5)]
    kids = []
    for i, (x, y, z) in enumerate(spots):
        c = C[i % 4]
        pitch, yaw = rng.uniform(35, 100), rng.uniform(-70, 70)
        if y < 2 and i % 4 == 2: pitch = rng.uniform(-20, 20)
        berry = [ball("skin", [0, 0, 0], [1.62, 1.84, 1.62], c), ball("dimple", [0, 1.08, 0], [.56, .46, .56], "#6d0a12", mode="sub", blend=.14),
                 grp("crown", [ball("lobe", [.11, 0, 0], [.20, .16, .10], "#8a5a30")], at=[0, .84, 0], repeat=rad(5, 0, "y")),
                 ball("eye", [0, .84, 0], [.2, .14, .2], "#4a1a10")]
        kids.append(grp(f"berry{i}", [grp("t", berry, rotate=[round(pitch, 1), 0, 0])], at=[x, y+.08, z], rotate=[0, round(yaw, 1), 0]))
    write("cranberries", "A small heap of glossy oval cranberries, each with the dried crown in a dimple at its end.",
          [L("Fruit", [sized("heap", .0102, kids)], rough=.14)])

# ------------------------------------------------------------------ flour sack
@type_
def flour_sack():
    CL, CL2, TW, WH, WH2, FL = "#e2d2ad", "#c9b68d", "#a98550", "#c89a3c", "#a87c2a", "#f7f3ea"
    flat = lambda: ball("flat", [0, 19, 0], [48, 104, 23], CL, mode="intersect")
    sack = [grp("body", [lathe("cloth", [0, 0, 0], [[11.5, 0], [14.4, .9], [15.6, 3.5], [15.4, 10], [14.2, 21], [13.0, 29], [11.0, 34], [7.6, 37], [4.6, 39.2], [3.8, 40.2]], CL), flat()]),
            grp("ears", [ball("ear", [12.2, 2.3, 4.0], [8, 4.6, 7], CL, blend=2.2, mirror="xz")]),
            spl("fold_a", [[-3.2, 38.6, 5.0, .5], [-6.5, 34.5, 8.2, .8], [-9.2, 28, 9.6, .25]], CL, 1.3),
            spl("fold_b", [[2.6, 38.6, 5.2, .5], [4.2, 34, 9.2, .7], [3.6, 29, 10.9, .2]], CL, 1.3),
            spl("fold_c", [[3.6, 38.4, -4.8, .5], [6.6, 33, -8.8, .9], [7.4, 24, -10.6, .25]], CL, 1.4),
            spl("crease", [[-13.8, 5.0, 8.0, .25], [-8, 3.4, 11.6, .7], [-1, 4.4, 12.6, .2]], CL2, .7, mode="sub"),
            cyl("neck", [0, 40.4, 0], 3.4, 2.4, CL, round=.2),
            grp("ruffle", [lathe("flare", [0, 0, 0], [[3.3, 40.8], [4.2, 42.4], [6.4, 45.0], [8.0, 47.0], [7.6, 47.6]], CL),
                           lathe("mouth", [0, 0, 0], [[1.0, 42.0], [3.2, 43.5], [5.6, 45.8], [7.4, 48.4]], CL2, mode="sub"),
                           grp("scallop", [ball("n", [8.2, 0, 0], [4.6, 3.6, 3.4], CL2)], at=[0, 47.8, 0], mode="sub", blend=.7, repeat=rad(7, 0, "y")),
                           grp("folds", [ball("rib", [4.9, 0, 0], [2.2, 6.0, 1.6], CL, rotate=[0, 0, -36], blend=.8)], at=[0, 43.6, 0], repeat=rad(7, 0, "y")),
                           ball("oval", [0, 44, 0], [18, 14, 12.5], CL, mode="intersect")])]
    grains = [rod("stalk", [0, 12.5, 11.9], [0, 27, 11.9], .42, WH2, round=.5), ball("grain_top", [0, 28.1, 11.8], [1.7, 3.6, 1.2], WH)]
    for k in range(4):
        y = 18.6+k*2.5
        grains.append(grp(f"pair{k}", [ball("grain", [1.5, 0, 0], [1.8, 3.8, 1.3], WH, rotate=[0, 0, -33])], at=[0, round(y, 2), 11.85], mirror="x"))
    grains.append(spl("leaf", [[0, 13.5, 11.9, .3], [-2.6, 15.5, 11.9, .5], [-4.0, 19.2, 11.6, .2]], WH2))
    loop = [[4.0*math.cos(a*math.pi/4), 40.2, 3.8*math.sin(a*math.pi/4), .62] for a in range(9)]
    rope = [spl("turn", loop, TW), spl("turn2", [[p[0], 41.0, p[2], .55] for p in loop], TW), ball("knot", [.5, 40.6, 4.3], [2.3, 1.9, 1.9], TW)]
    for sx in (-1, 1):
        rope.append(spl("bow", [[.5, 40.6, 4.4, .45], [.5+sx*3.6, 42.6, 6.6, .45], [.5+sx*5.6, 40.8, 6.6, .45], [.5+sx*3.2, 39.6, 6.0, .45], [.5, 40.4, 4.6, .45]], TW))
    rope += [spl("tail_a", [[.3, 40.3, 4.6, .5], [-1.4, 37.4, 7.0, .48], [-3.4, 34.6, 8.9, .45]], TW),
             spl("tail_b", [[.8, 40.3, 4.6, .5], [2.4, 36.8, 7.4, .48], [2.2, 33.4, 9.6, .45]], TW)]
    spill = [lathe("mound", [11.5, 0, 11.0], [[6.4, 0], [5.8, .5], [3.4, 1.9], [1.4, 2.9], [.3, 3.2]], FL),
             ball("drift", [7.5, .35, 13.5], [8, 1.6, 5.5], FL, blend=1.2), ball("drift2", [14.6, .3, 7.5], [6, 1.4, 5], FL, blend=1.2),
             ball("fleck", [8.2, .25, 15.6], [2.2, .8, 1.8], FL, blend=.3)]
    write("flour_sack", "A full cotton flour sack: soft oval body with creases, gathered neck and ruffled mouth, tied with twine in a bow, a wheat ear on the front and a little spilled flour.",
          [L("Jute", [sized("sack", .01, sack+[grp("wheat", grains)])], rough=.95), L("Rope", [sized("twine", .01, rope)], rough=.9), L("Food", [sized("flour", .01, spill)], rough=1.0)])

if __name__ == "__main__":
    for t in sys.argv[1:] or ALL:
        ALL[t]()
