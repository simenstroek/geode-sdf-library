"""Sheet 35 rows 7-8: flower patch, gnome house, wheat ear, houses, pool, parks, dam, trees, stable, kiosk, ruin, plants. Metres, front +z."""
import pathlib, sys, math, random
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_03a import H, walls, window, door, gable, chimney, turned, quad, cut, face
OUT.clear()


def mm(a, b, t): return [a[i]+(b[i]-a[i])*t for i in range(3)]


# ------------------------------------------------------------------ flower field
@piece("flower_field_patch")
def flower_field_patch():
    # real size 2 x 2 m, flowers to 0.45 m
    rnd = random.Random(7)
    soil = [bx("soil", -1, 1, 0, .2, -1, 1, "#8a5f42", round=.02),
            grp("cracks", [bx("v", -.012, .012, .03, .17, .985, 1.02, "#6d4a34", repeat=lin(5, sx=.38))], mode="seam", blend=.012),
            grp("cracks_s", [bx("v", .985, 1.02, .03, .17, -.012, .012, "#6d4a34", repeat=lin(1, 1, 5, sz=.38))], mode="seam", blend=.012)]
    grass = [bx("turf", -1.01, 1.01, .18, .26, -1.01, 1.01, "#6f9a3a", round=.5)]
    for i in range(8):
        for j in range(8):
            x, z = -.86+i*.245+rnd.uniform(-.05, .05), -.86+j*.245+rnd.uniform(-.05, .05); a = rnd.uniform(0, 90)
            grass.append(grp("tuft", [rod("blade", (.02, 0, 0), (.09, rnd.uniform(.11, .17), 0), .014, "#7fac42", round_=1, repeat=rad(4, 0))], at=P(x, .24, z), rotate=[0, a, 0]))
    stems, heads = [], {k: [] for k in ("White", "Yellow", "Pink", "Purple")}
    cols = dict(White="#f4efe2", Yellow="#f2c230", Pink="#e2728f", Purple="#9a7cd0")
    names = list(cols)
    n = 0
    for i in range(7):
        for j in range(7):
            x, z = -.82+i*.27+rnd.uniform(-.08, .08), -.82+j*.27+rnd.uniform(-.08, .08)
            y = rnd.uniform(.36, .5); col = names[(i*3+j*5+rnd.randrange(2)) % 4]; c = cols[col]; form = n % 3; n += 1
            stems.append(rod("stem", (x, .22, z), (x, y, z+.015), .012, "#5f8a34"))
            eye = "#d9822b" if col in ("White", "Yellow") else "#f2c230"
            if form == 0:    # daisy: flat ring of petals
                kids = [grp("petals", [ball("petal", [.042, 0, 0], [.072, .044, .046], c)], repeat=rad(7, 0)), ball("eye", [0, .012, 0], [.05, .045, .05], eye)]
            elif form == 1:  # cup of five round petals
                kids = [grp("petals", [ball("petal", [.033, .012, 0], [.066, .044, .066], c, rotate=[0, 0, 28])], repeat=rad(5, 0)), ball("eye", [0, .012, 0], .042, eye)]
            else:            # aster: two tiers of narrow petals
                kids = [grp("low", [ball("petal", [.04, 0, 0], [.08, .038, .034], c)], repeat=rad(9, 0)),
                        grp("high", [ball("petal", [.022, .018, 0], [.052, .038, .034], c, rotate=[0, 0, 30])], repeat=rad(6, 0)), ball("eye", [0, .024, 0], .044, eye)]
            heads[col].append(grp("flower", kids, at=P(x, y, z+.015), rotate=[rnd.uniform(12, 28), 0, rnd.uniform(-10, 10)]))
    L = [layer("Soil", "soil", soil), layer("Grass", "grass", grass), layer("Herb_stems", "herb", stems)]
    L += [layer(f"Flower_{k.lower()}", "flower", v) for k, v in heads.items()]
    return "Flower field patch 2 m square: earth block, turf with tufts, 49 flowers of three forms in four colours", L


# ------------------------------------------------------------------ gnome house (designed at 10x)
@piece("garden_gnome_house")
def gnome():
    # real size 30 cm high, 26 cm wide
    W, W2, B, M = "#d0a672", "#9a7048", "#b08456", "#8fae48"
    sm = lambda shapes: [grp("small", shapes, size=.1)]
    body = grp("trunk", [lathe("wall", [0, 0, 0], [[.93, .08], [.8, .35], [.72, .9], [.74, 1.45], [.82, 1.8]], W),
                         lathe("room", [0, 0, 0], [[.62, .25], [.6, .9], [.62, 1.45], [.68, 1.9]], W2, mode="sub")])
    def arch(n, w, h, z0, z1, c, x=0, y=0, **k):
        return grp(n, [bx("sq", x-w/2, x+w/2, y, y+h-w/2, z0, z1, c), cyl("round", [x, y+h-w/2, (z0+z1)/2], w/2, z1-z0, c, axis="z")], **k)
    body["children"] += [arch("doorway", .62, 1.0, .3, 1.2, W2, y=.1, mode="sub"), grp("win", [arch("hole", .32, .44, .3, 1.2, W2, y=.78)], rotate=[0, -52, 0], mode="sub")]
    body["children"] += [grp("win_b", [arch("hole", .3, .4, .3, 1.2, W2, y=.8)], rotate=[0, 165, 0], mode="sub"),
                         grp("furrows", [rod("f", (0, .1, .95), (0, 1.75, .83), .025, W2)], rotate=[0, 100, 0], mode="seam", blend=.05)]
    body["children"] += [grp("furrows2", [rod("f", (0, .1, .95), (0, 1.75, .83), .025, W2)], rotate=[0, a, 0], mode="seam", blend=.05) for a in (72, 128, 205, 235, 265, 300)]
    frames_b = grp("winframe_b", [grp("f", [arch("out", .44, .54, .66, .84, B, y=.73), arch("in", .28, .38, .3, 1.2, B, y=.81, mode="sub")]), bx("v", -.025, .025, .8, 1.2, .7, .77, B), bx("h", -.15, .15, .96, 1.01, .7, .77, B)], rotate=[0, 165, 0])
    frames = [grp("jamb", [arch("out", .86, 1.14, .66, .9, B, y=.07), arch("in", .6, 1.0, .2, 1.3, B, y=.1, mode="sub")]),
              grp("winframe", [grp("f", [arch("out", .46, .58, .66, .83, B, y=.71), arch("in", .3, .42, .3, 1.2, B, y=.79, mode="sub")]),
                               bx("v", -.025, .025, .79, 1.2, .7, .76, B), bx("h", -.16, .16, .96, 1.01, .7, .76, B), bx("sill", -.27, .27, .68, .75, .68, .88, B)], rotate=[0, -52, 0])]
    door_ = [grp("leaf", [arch("plank", .62, 1.0, .74, .82, "#b9844c", y=.1), grp("gaps", [bx("g", -.01, .01, .1, 1.15, .81, .84, W2, repeat=lin(3, sx=.155), at_=None)], mode="seam", blend=.018)])]
    door_[0]["children"][1]["children"][0] = bx("g", -.165, -.145, .1, 1.15, .81, .84, W2, repeat=lin(3, sx=.155))
    knob = [ball("knob", [.17, .55, .84], .09, "#4f4a42"), torus("peep", [0, .82, .82], .09, .03, "#4f4a42", axis="z")]
    roots = []
    for a, l in ((35, 1.3), (-38, 1.28), (75, 1.22), (-100, 1.18), (140, 1.15), (205, 1.2)):
        u, v = sn(a), cs(a)
        roots.append(spl("root", [[u*.66, .62, v*.66, .15], [u*.93, .25, v*.93, .14], [u*l, .08, v*l, .06]], B, blend=.06))
    roofc = "#b58a5a"
    roof = [grp("roof", [lathe("out", [0, 0, 0], [[1.12, 1.62], [1.02, 1.72], [.74, 1.95], [.55, 2.2], [.45, 2.42]], roofc),
                         lathe("under", [0, 0, 0], [[1.0, 1.55], [.88, 1.7], [.6, 1.9], [.3, 2.1]], W2, mode="sub")])]
    dormer = [grp("dormer", [bx("cheek", -.24, .24, 1.76, 2.08, .5, .84, W), quad("gab", [(-.24, 2.06), (.24, 2.06), (0, 2.34)], .5, .84, W),
                             arch("hole", .24, .34, .66, 1.0, "#3f2e22", y=1.82, mode="sub")], rotate=[0, 38, 0]),
              grp("lids", [quad("l", [(-.34, 2.0), (0, 2.34), (0, 2.45), (-.34, 2.09)], .42, .94, roofc), quad("r", [(0, 2.34), (.34, 2.0), (.34, 2.09), (0, 2.45)], .42, .94, roofc),
                           bx("bar", -.018, .018, 1.8, 2.18, .72, .77, B)], rotate=[0, 38, 0])]
    stump = [grp("stump", [lathe("s", [0, 0, 0], [[.52, 2.2], [.42, 2.5], [.38, 2.85], [.42, 3.05]], "#b48a5a"),
                           cyl("hole", [0, 3.05, 0], .28, .6, W2, mode="sub"),
                           bx("notch", -.16, .12, 2.86, 3.4, .1, .7, W2, mode="sub", rotate=[0, 0, 14]), bx("notch2", .2, .8, 2.92, 3.4, -.3, .05, W2, mode="sub", rotate=[0, -10, -18]),
                           grp("furrows", [rod("f", (.45, 2.3, 0), (.42, 3.1, 0), .03, W2, repeat=rad(11, 0))], mode="seam", blend=.05)])]
    moss = [grp("drape", [lathe("skin", [0, 0, 0], [[1.15, 1.63], [1.05, 1.75], [.77, 1.98], [.58, 2.23], [.48, 2.45]], M),
                          lathe("under", [0, 0, 0], [[1.02, 1.5], [.9, 1.68], [.62, 1.88], [.3, 2.1]], M, mode="sub"),
                          grp("where", [ball("w", [sn(a)*r, y, cs(a)*r], [w, w*.8, w], M) for a, y, r, w in ((-28, 2.0, .8, .9), (-62, 1.75, .95, .55), (12, 2.35, .55, .6), (105, 1.9, .85, .8), (190, 2.1, .7, .95), (262, 1.8, .9, .7), (50, 1.7, 1.05, .45))], mode="intersect")])]
    for x, z, s in ((-.85, .66, .46), (-.98, .35, .34), (.9, .55, .34), (-.55, .88, .3)):
        moss.append(ball("tussock", [x, .16, z], [s, s*.7, s], "#85a344", blend=.08))
    ground = [cyl("mound", [0, .05, 0], 1.26, .1, "#7f9c42", round=.6), cyl("m2", [.2, .05, .35], 1.12, .1, "#7f9c42", round=.6, blend=.2)]
    stones = [bx("st", x-w, x+w, .06, .14, z-.11, z+.11, "#b9b1a0", round=.5) for x, z, w in ((.02, 1.02, .2), (-.12, 1.28, .17), (.2, 1.3, .15), (.1, 1.5, .18))]
    stems, pink, blue = [], [], []
    for x, z, h, L in ((-1.05, .35, .72, pink), (-.9, .55, .52, blue), (1.0, .42, .7, blue), (1.12, .18, .52, pink), (.88, .66, .42, pink)):
        stems.append(rod("stem", (x, .08, z), (x, h, z), .022, "#5f8a34"))
        L.append(ball("head", [x, h+.02, z], [.19, .12, .19], "#d96a72" if L is pink else "#9a86c8"))
    stems.append(spl("sprig", [[.62, 1.9, -.2, .05], [1.02, 2.25, -.1, .03], [1.08, 2.55, -.05, .02]], "#6d8c38"))
    leaves = [ball("l", [1.22, 2.55, -.05], [.34, .07, .2], "#7cab3e", rotate=[0, 0, 30]), ball("l2", [.93, 2.62, -.05], [.32, .07, .19], "#7cab3e", rotate=[0, 0, -35])]
    L = [layer("Wood", "log", sm([body]+roots+stump+dormer[:1]), hollow=True), layer("Wood_trim", "lumber", sm(frames+[frames_b]+dormer[1:])), layer("Wood_door", "lumber", sm(door_)),
         layer("Iron", "iron", sm(knob)), layer("Wood_roof", "bark", sm(roof), hollow=True), layer("Moss", "moss", sm(moss)),
         layer("Grass", "grass", sm(ground+stems+leaves)), layer("Stone", "stone", sm(stones)), layer("Flower_pink", "flower", sm(pink)), layer("Flower_blue", "flower", sm(blue))]
    return "Gnome house 30 cm: hollow stump house, round-topped door and window, mossy bark roof, broken stump top, roots, stepping stones", L, \
        {"parts": {"door": part(["Wood_door", "Iron"], "hinge", [-.031, .06, .078], [0, 1, 0])}}


# ------------------------------------------------------------------ ear of wheat (designed at 10x)
@piece("ear_of_wheat")
def wheat():
    # real size 40 cm high: stalk, ear of 12 cm with awns, two blades
    G, G2, S_, St = "#ffcf66", "#f7b84c", "#eaa94e", "#ecb254"
    sm = lambda shapes: [grp("small", shapes, size=.1)]
    soil = [lathe("mound", [0, 0, 0], [[.62, 0], [.55, .1], [.3, .2], [.06, .25]], "#8a6340")]
    base, tip = (.3, 1.95, 0), (1.12, 3.38, 0)
    stalk = [spl("stalk", [[0, .1, 0, .06], [.02, 1.1, 0, .055], [.3, 1.95, 0, .05]], St), rod("core", base, tip, .06, S_, round_=1)]
    tilt = -math.degrees(math.atan2(tip[0]-base[0], tip[1]-base[1])); L = math.dist(base, tip)
    grains, awns = [], []
    seed = [[.02, 0], [.10, .08], [.115, .18], [.075, .29], [.018, .38]]
    for k in range(9):
        y = .02+k*.152; s = 1-.035*max(k-4, 0)**1.3*.6
        for side in (1, -1):
            yy = y+(.076 if side < 0 else 0)
            grains.append(grp("g", [lathe("seed", [0, 0, 0], [[r*s, h*s] for r, h in seed], G)], at=P(side*.075, yy, 0), rotate=[0, 0, -side*27]))
            a = (side*(.075+.165*s), yy+.32*s, 0); b = (side*(.34+.012*k), yy+.95+.02*k, .05*((k % 3)-1))
            awns.append(rod("awn", a, b, .02, "#f0b552", round_=1))
        for side in (1, -1):
            yy = y+.04+(.076 if side < 0 else 0)
            grains.append(grp("gf", [lathe("seed", [0, 0, 0], [[r*s*.85, h*s*.9] for r, h in seed], G2)], at=P(0, yy, side*.085), rotate=[side*22, 0, 0]))
            if k % 2 == 0: awns.append(rod("awnf", (0, yy+.3, side*.2), (side*.06, yy+.9, side*.36), .02, "#f0b552", round_=1))
    grains.append(lathe("end", [0, L-.06, 0], [[.04, 0], [.08, .1], [.015, .3]], G))
    for dx, dz in ((0, 0), (.12, .05), (-.11, -.04)):
        awns.append(rod("top", (0, L+.15, 0), (dx*1.6, L+.85, dz), .02, "#f0b552", round_=1))
    ear = grp("ear", grains+awns, at=P(*base), rotate=[0, 0, tilt])
    def blade(n, pts, z):
        return grp(n, [spl("s", [[x, y, z, r] for x, y, r in pts], "#f2bd58"), bx("flat", -2, 2, 0, 3.4, z-.028, z+.028, "#f2bd58", mode="intersect"),
                       spl("rib", [[x, y, z, .022] for x, y, r in pts], "#cf9f42")])
    blades = [blade("left", [(0, .15, .07), (-.18, 1.0, .14), (-.5, 1.75, .11), (-.92, 2.4, .02)], .05),
              blade("right", [(.02, .15, .07), (.2, 1.2, .13), (.72, 1.75, .11), (1.02, 1.12, .02)], -.05)]
    return "Ear of wheat 40 cm: grains in four rows with chunky awns on a bent stalk, two flat blades, soil stub", \
        [layer("Straw", "straw", sm(stalk+blades)), layer("Wheat", "straw", sm([ear]), rough=.6), layer("Soil", "soil", sm(soil))], {"mount": "ground"}


# ------------------------------------------------------------------ lighthouse keeper's house
@piece("lighthouse_keepers_house")
def keeper():
    # real size about 10 x 8 m, ridge 6.6 m
    WC, BL, ROOF = "#f7f4ea", "#5a86b0", ("#d06c46", "#bd5c3a")
    h = H()
    main = walls(h, "Plaster", "plaster", -4, 1.8, -2.7, 2.7, 0, 4.0, WC)
    ann = walls(h, "Plaster", "plaster", 1.6, 4.6, -2.3, 1.9, 0, 2.6, "#e4dfd2")
    h.put("Stone_plinth", "stone", grp("plinth", [bx("o", -4.1, 1.9, 0, .4, -2.8, 2.8, "#a9a295"), bx("a", 1.6, 4.7, 0, .4, -2.4, 2.0, "#a9a295"),
                                                  bx("i", -3.75, 1.55, -.1, .6, -2.45, 2.45, "#a9a295", mode="sub"), bx("i2", 1.85, 4.35, -.1, .6, -2.05, 1.65, "#a9a295", mode="sub")]))
    door(h, main, "f", .1, .15, 1.15, 2.25, BL, name="door")
    door(h, ann, "f", 3.2, .15, 1.05, 2.1, "#5f7d5a", name="door_shed")
    for u in (-2.6,): window(h, main, "f", u, 1.0, 1.15, 1.25, tc=BL)
    window(h, main, "f", -2.6, 2.75, .95, .95, tc=BL); window(h, main, "f", .1, 2.75, .95, .95, tc=BL)
    window(h, main, "l", 0, 1.0, 1.1, 1.2, tc=BL); window(h, main, "l", 0, 2.75, .9, .9, tc=BL)
    window(h, main, "b", -2.4, 1.0, 1.1, 1.2, tc=BL); window(h, main, "b", .2, 1.0, 1.1, 1.2, tc=BL); window(h, main, "b", -1.1, 2.75, .9, .9, tc=BL)
    window(h, ann, "r", -.2, 1.0, .95, 1.0, tc=BL); window(h, ann, "b", 3.2, 1.0, .9, 1.0, tc=BL)
    gable(h, -1.1, 0, 5.8, 2.7, 3.95, 2.5, "x", ROOF, wall=("Plaster", "plaster", WC), ov=.4, vo=.3, n=7, mat="terracotta", rl="Terracotta_roof", barge="#b9573a")
    gable(h, 3.15, -.2, 2.9, 2.1, 2.55, 1.45, "x", ROOF, wall=("Plaster", "plaster", "#e4dfd2"), ov=.35, vo=.22, n=5, mat="terracotta", rl="Terracotta_roof", barge="#b9573a")
    for x in (-3.55, 1.3):
        chimney(h, x, 0, 5.4, 7.2, "#ddd6c6", w=.65, d=.65, layer="Plaster_chimney", mat="plaster")
        h.put("Terracotta_pot", "terracotta", cyl("pot", [x, 7.52, 0], .16, .42, "#b4643e"))
    h.put("Stone_step", "stone", bx("step", -.75, .95, 0, .16, 2.65, 3.25, "#b5ad9f", round=.1))
    rnd = random.Random(3)
    def wall_run(a, b):
        l = math.dist(a, b); dx, dz = (b[0]-a[0])/l, (b[1]-a[1])/l; ang = math.degrees(math.atan2(-dz, dx))
        for row in range(3):
            t = 0 if row != 1 else .28
            while t < l-.05:
                w = min(rnd.uniform(.45, .7), l-t)
                if l-t-w < .25: w = l-t
                m = t+w/2
                h.put("Stone_wall", "stone", box("st", [a[0]+dx*m, .14+row*.25, a[1]+dz*m], [w+.04, .29, .5-row*.04], ("#b7b0a2", "#a59e91", "#c3bcad")[rnd.randrange(3)], rotate=[0, ang, 0], round=.35))
                t += w
            if row == 1: h.put("Stone_wall", "stone", box("st0", [a[0]+dx*.14, .39, a[1]+dz*.14], [.34, .29, .46], "#a59e91", rotate=[0, ang, 0], round=.35))
    wall_run((-4.1, 2.5), (-4.1, 4.8)); wall_run((-4.1, 4.8), (-1.6, 4.8)); wall_run((1.6, 4.8), (4.5, 4.8)); wall_run((4.5, 4.8), (4.5, 1.8))
    return h.done("Lighthouse keeper's house: whitewashed stone cottage, tile roof, two chimneys, lean-to, blue joinery, drystone yard wall")


# ------------------------------------------------------------------ pool
@piece("swimming_pool_with_slide")
def pool():
    # real size 9 x 5.5 m, basin 0.9 m, slide top 2.3 m
    CO, TI, BL, ST = "#d9c7a6", "#62b6d4", "#4f9fd6", "#b9c4cc"
    def bean(n, grow, y0, y1, c, **k):
        ym = (y0+y1)/2
        out = [cyl("a", [-1.9, ym, .15], 2.05+grow, y1-y0, c, round=0), cyl("b", [1.8, ym, -.15], 2.25+grow, y1-y0, c, round=0), bx("mid", -1.9, 1.8, y0, y1, -1.75-grow, 1.75+grow, c)]
        out += [cyl("waist", [-.15, ym, z], 1.5-grow, y1-y0+.3, c, mode="sub", round=0) for z in (2.85, -2.85)]
        return grp(n, [grp("u", out)], **k)
    shellw = grp("shell", [bean("out", .12, 0, .86, "#c9d9df"), bean("in", -.12, .14, 1.4, TI, mode="sub")]) 
    band = grp("band", [bean("o", -.08, .66, .84, "#eef4f2"), bean("i", -.2, .4, 1.2, "#eef4f2", mode="sub")])
    cope = grp("coping", [bean("o", .55, .84, .98, CO), bean("i", -.17, .5, 1.4, CO, mode="sub"),
                          grp("joints", [bx("j", -.012, .012, .9, 1.05, 1.0, 3.6, "#b5a283", repeat=rad(14, 0))], mode="seam", blend=.012, at=[-1.9, 0, .15]),
                          grp("joints2", [bx("j", -.012, .012, .9, 1.05, 1.0, 3.6, "#b5a283", repeat=rad(14, 0))], mode="seam", blend=.012, at=[1.8, 0, -.15])])
    # slide: runs along -x, turned towards the middle of the basin
    path = [(.0, 2.75), (-.55, 2.68), (-1.15, 2.2), (-1.75, 1.6), (-2.35, 1.2), (-3.0, 1.1)]
    chute, lips = [], []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        chute.append(quad("floor", [(x1, y1-.08), (x0, y0-.08), (x0, y0), (x1, y1)], -.46, .46, BL))
    for s in (-.5, .5):
        lips.append(bent("lip", [(x, y+.08, s) for x, y in path], .11, "#6fb4e4", f=.2, seg=3))
        chute.append(grp("cheek", [quad("c", [(x1, y1-.08), (x0, y0-.08), (x0, y0+.1), (x1, y1+.1)], s-.045, s+.045, BL) for (x0, y0), (x1, y1) in zip(path, path[1:])]))
    deck = bx("top", -.05, .55, 2.65, 2.75, -.54, .54, BL, round=.2)
    lad = [rod("rail", (.55, 2.7, .45), (1.15, .97, .45), .05, ST, mirror="z"),
           bent("hand", [(.55, 2.7, .45), (.5, 3.5, .45), (.1, 3.5, .45), (-.02, 2.7, .45)], .045, ST, f=.2, mirror="z"),
           rod("leg", (.0, 2.7, .4), (-.1, .14, .4), .055, ST, mirror="z")]
    lad += [rod("rung", (*mm((.55, 2.7, 0), (1.15, .97, 0), t)[:2], -.45), (*mm((.55, 2.7, 0), (1.15, .97, 0), t)[:2], .45), .045, ST) for t in (.17, .34, .51, .68, .85)]
    lad += [rod("brace", (-.07, .8, -.4), (-.07, .8, .4), .045, ST)]
    place = dict(at=[2.9, 0, -1.25], rotate=[0, 28, 0])
    slide = grp("slide", chute+lips+[deck], **place)
    ladder = grp("slide_ladder", lad+[bx("foot", .95, 1.35, .9, 1.02, -.55, .55, ST), bx("foot2", -.3, .1, .1, .2, -.5, .5, ST)], **place)
    pool_ladder = []
    for dz in (-.3, .3):
        pool_ladder.append(bent("u", [(-3.1, .2, 1.55+dz*.0+dz*.2), (-3.1, 1.6, 1.55+dz), (-3.75, 1.6, 1.55+dz), (-3.75, .9, 1.55+dz)], .05, ST, f=.28))
    pool_ladder = []
    for x in (-2.55, -1.95):
        pool_ladder.append(bent("u", [(x, .12, 1.78), (x, 1.62, 1.78), (x, 1.62, 2.55), (x, .92, 2.55)], .05, ST, f=.3))
    pool_ladder += [bx("rung", -2.55, -1.95, y-.03, y+.03, 1.7, 1.86, ST) for y in (.3, .55, .8)]
    L = [layer("Concrete", "concrete", [shellw], hollow=True), layer("Ceramic", "ceramic", [band], finish="glazed"), layer("Stone_coping", "stone", [cope]),
         layer("Plastic_slide", "plastic", [slide], hollow=True), layer("Steel", "stainless_steel", [ladder]+pool_ladder, hollow=True)]
    return "Swimming pool 9 m: kidney basin with tile band and jointed coping, dry; blue slide with ladder, pool steps", L, {"sockets": {"water": {"for": "water", "at": [0, .72, 0], "size": 6.5}}}


# ------------------------------------------------------------------ dog park
@piece("dog_park")
def dog_park():
    # real size 9 x 9 m, fence 1.1 m
    M, WD, WD2 = "#6f8796", "#c08c52", "#8f6238"
    ground = [bx("earth", -4.5, 4.5, 0, .22, -4.5, 4.5, "#8a6346")]
    grass = [bx("turf", -4.55, 4.55, .2, .34, -4.55, 4.55, "#7d9f45", round=.2)]
    G = .33
    def run_(n, a, b, k):
        l = math.dist(a, b); d = ((b[0]-a[0])/l, (b[1]-a[1])/l)
        pts = [(a[0]+d[0]*l*i/k, a[1]+d[1]*l*i/k) for i in range(k+1)]
        out = [rod("rail", (a[0], G+y, a[1]), (b[0], G+y, b[1]), .045, M) for y in (.22, .92)]
        out += [rod("post", (x, G-.05, z), (x, G+1.15, z), .07, M, round_=.4) for x, z in pts]
        out += [ball("cap", [x, G+1.18, z], .17, M) for x, z in pts]
        for p, q in zip(pts, pts[1:]):
            m = max(int(math.dist(p, q)/.3), 1)
            out += [rod("bar", (p[0]+(q[0]-p[0])*i/m, G+.2, p[1]+(q[1]-p[1])*i/m), (p[0]+(q[0]-p[0])*i/m, G+1.0, p[1]+(q[1]-p[1])*i/m), .045, M) for i in range(1, m)]
        return out
    E = 4.3
    fence = run_("b", (-E, -E), (E, -E), 4)+run_("l", (-E, -E), (-E, E), 4)+run_("r", (E, -E), (E, E), 4)+run_("fl", (-E, E), (1.0, E), 3)+run_("fr", (2.4, E), (E, E), 1)
    gate = [rod("g_rail", (1.06, G+y, E), (2.33, G+y, E), .05, "#5b7180") for y in (.18, .96)]
    gate += [rod("g_bar", (x, G+.15, E), (x, G+1.0, E), .05, "#5b7180") for x in (1.1, 1.42, 1.72, 2.02, 2.3)]
    # arched walkway
    walk = []
    arc = [(-3.2, G), (-2.55, G+.5), (-1.9, G+.78), (-1.25, G+.82), (-.6, G+.6), (.05, G)]
    for (x0, y0), (x1, y1) in zip(arc, arc[1:]):
        walk.append(quad("plank", [(x0, y0), (x1, y1), (x1, y1+.14), (x0, y0+.14)], -.42, .42, WD))
    walk += [bx("cleat", x-.05, x+.05, y+.11, y+.18, -.42, .42, WD2) for x, y in ((-2.85, G+.27), (-2.55, G+.5), (-.6, G+.6), (-.25, G+.3))]
    walk += [bx("leg", x-.07, x+.07, G-.05, G+.82, z-.07, z+.07, WD2) for x in (-1.9, -1.25) for z in (-.34, .34)]
    bridge = grp("bridge", walk, at=[-.2, 0, -.6], rotate=[0, 35, 0])
    tunnel = grp("tunnel", [grp("t", [cyl("o", [0, 0, 0], .5, 1.3, WD, axis="x", round=.08), cyl("i", [0, 0, 0], .39, 1.6, WD2, axis="x", mode="sub")]),
                            grp("hoops", [torus("h", [0, 0, 0], .5, .05, "#6b4a30", axis="x", repeat=None)])], at=[.3, G+.48, 1.7], rotate=[0, 30, 0])
    tunnel["children"][1] = grp("hoops", [torus("h", [x, 0, 0], .5, .05, "#6b4a30", axis="x") for x in (-.45, .45)])
    jump = [rod("p", (x, G-.05, -3.1), (x, G+1.5, -3.1), .09, WD2) for x in (-1.0, .6)]+[rod("bar", (-1.05, G+y, -3.1), (.65, G+y, -3.1), .07, WD) for y in (.6, 1.3)]
    jump += [rod("p2", (x, G-.05, -2.4), (x, G+1.3, -2.4), .08, WD2) for x in (-1.0, .6)]+[rod("s", (x, G+1.3, -3.1), (x, G+1.3, -2.4), .07, WD) for x in (-1.0, .6)]
    jump += [rod("diag", (-1.0, G+.2, -3.1), (-.3, G+1.3, -3.1), .05, WD), rod("post", (-3.2, G-.05, -2.4), (-3.2, G+1.1, -2.4), .13, WD2, round_=.3)]
    balls = [ball("ball", [1.55, G+.33, 1.1], .68, "#c9814e"), ball("ball2", [2.6, G+.25, 2.4], .52, "#b9603e")]
    h = H()
    kw = walls(h, "Plaster", "plaster", 1.7, 3.4, -2.6, -.9, G-.05, G+1.15, "#e8ddc6", t=.12)
    cut(kw, "f", 2.55, .18, .7, .55, .8)
    kw["g"]["children"].append(cyl("arch", [2.55, G+.68, -.9], .35, 1.2, "#e8ddc6", axis="z", mode="sub"))
    gable(h, 2.55, -1.75, 1.7, .85, G+1.13, .65, "z", ("#b9573c", "#a44a33"), wall=("Plaster", "plaster", "#e8ddc6"), ov=.18, vo=.18, tv=.09, n=3, mat="terracotta", rl="Terracotta_roof", barge="#8f6238")
    about, hl, tags = h.done("x")
    L = [layer("Soil", "soil", ground), layer("Grass", "grass", grass), layer("Steel", "steel", fence, finish="painted", hollow=True), layer("Steel_gate", "steel", gate, finish="painted", hollow=True),
         layer("Wood", "lumber", [bridge]+jump), layer("Wood_tunnel", "lumber", [tunnel], hollow=True), layer("Rubber", "rubber", balls, hollow=True)]+hl
    return "Dog park 9 m: fenced lawn with gate, arched walkway, tunnel barrel, jump frame, balls, kennel; empty", L, {"parts": {"gate": part(["Steel_gate"], "hinge", [1.06, .9, E], [0, 1, 0])}}


# ------------------------------------------------------------------ tide pool
@piece("tide_pool")
def tide_pool():
    # real size 2.6 x 2.2 m, rim 0.55 m; dry
    rnd = random.Random(14)
    floor = [lathe("bed", [0, 0, 0], [[1.12, 0], [1.14, .08], [1.0, .15]], "#bcb29c")]
    rocks = []
    for k in range(13):
        a = k*360/13+rnd.uniform(-7, 7); back = -cs(a)
        r = 1.0+rnd.uniform(-.06, .08); w = rnd.uniform(.5, .68); hh = rnd.uniform(.24, .34)+.2*max(back, 0)
        if abs(((a+180) % 360)-180) < 40: hh = rnd.uniform(.17, .23)
        c = ("#8f897f", "#a29b8f", "#807a71")[k % 3]
        c = ("#aaa397", "#bfb7a8", "#989187")[k % 3]
        rock = [ball("core", [0, hh*.35, 0], [w*1.15, hh*2, .52], c),
                ball("lump", [rnd.choice((-1, 1))*w*.27, hh*.45, rnd.uniform(-.06, .06)], [w*.66, hh*1.7, .4], c, blend=.07),
                box("f1", [rnd.uniform(-.1, .1), hh*1.12+.17, 0], [1.2, .34, 1.2], c, rotate=[rnd.uniform(-16, 16), 0, rnd.uniform(-18, 18)], mode="sub", blend=.035),
                box("f2", [w*.62+.1, hh*.5, .1], [.3, 1, .7], c, rotate=[0, rnd.uniform(10, 40), 12], mode="sub", blend=.035),
                box("f3", [rnd.uniform(-.2, .2), hh*.5, .38], [1, 1, .3], c, rotate=[rnd.uniform(-25, -8), rnd.uniform(-20, 20), 0], mode="sub", blend=.035),
                bx("level", -1, 1, -1, 0, -1, 1, c, mode="sub")]
        rocks.append(grp("rock", rock, at=P(sn(a)*r*1.12, 0, cs(a)*r*.92), rotate=[0, a, 0]))
    rocks += [bx("flat", .02, .72, 0, .25, .42, .86, "#a8a194", round=.5), bx("mid", -.75, -.3, .05, .24, -.55, -.15, "#8f897f", round=.6)]
    def star(n, x, y, z, R, c, turn):
        return grp(n, [grp("arms", [spl("arm", [[0, 0, 0, R*.24], [0, -.005, R*.55, R*.16], [R*.08, -.01, R, R*.07]], c, blend=.02)], repeat=rad(5, 0)), ball("hub", [0, .005, 0], [R*.55, R*.32, R*.55], c, blend=.04)], at=P(x, y, z), rotate=[0, turn, 0])
    stars = [star("s1", .36, .29, .66, .26, "#d9813f", 10), star("s2", -.45, .19, .28, .2, "#c9603f", 45)]
    def anemone(x, z, R, c, c2, y=.14):
        return grp("an", [lathe("col", [0, 0, 0], [[R*.55, 0], [R*.4, R*.4], [R*.55, R*.65]], c2), grp("t", [spl("t", [[R*.35, R*.6, 0, R*.14], [R*.75, R*.95, 0, R*.12], [R*1.05, R*.82, 0, R*.11]], c)], repeat=rad(10, 0)),
                          grp("t2", [spl("t", [[R*.15, R*.65, 0, R*.12], [R*.35, R*1.15, 0, R*.1], [R*.55, R*1.22, 0, R*.1]], c)], repeat=rad(6, 0))], at=P(x, y, z))
    pink = [anemone(.52, -.05, .21, "#c9669a", "#a44d7d"), anemone(-.55, -.2, .17, "#8d6fb8", "#6f559a", .2)]
    green = [anemone(.02, -.45, .2, "#8fa65a", "#6f8642"), anemone(-.1, .15, .13, "#c7b05a", "#a08c40")]
    shells = []
    for x, y, z, s, c, t in ((.6, .2, .3, .19, "#e6d3b3", 30), (-.62, .25, .55, .14, "#d9b79c", -40), (.2, .15, -.05, .11, "#e9dcc4", 80)):
        shells.append(grp("shell", [ball("cup", [0, 0, 0], [s, s*.55, s*.9], c), bx("under", -s, s, -s, -.01, -s, s, c, mode="sub"),
                                    grp("ribs", [bx("r", -.006, .006, 0, s, 0, s, "#b89a7c", repeat=None)], mode="seam", blend=.008), bx("hinge", -s*.18, s*.18, -.01, .025, -s*.52, -s*.34, c)], at=P(x, y, z), rotate=[0, t, 0]))
        shells[-1]["children"][2]["children"] = [grp("r", [bx("l", -.006, .006, 0, s, 0, s, "#b89a7c")], at=[0, 0, -s*.35], rotate=[0, a, 0]) for a in (-55, -27, 0, 27, 55)]
    L = [layer("Stone_bed", "stone", floor), layer("Stone", "stone", rocks), layer("Shell", "shell", shells), layer("Flesh_star", "flesh", stars),
         layer("Flesh_pink", "flesh", pink), layer("Flesh_green", "flesh", green)]
    return "Tide pool 2.6 m: ring of worn rocks round a dry basin with starfish, scallop shells and sea anemones", L, {"sockets": {"water": {"for": "water", "at": [0, .25, 0], "size": 1.7}}}


# ------------------------------------------------------------------ beaver dam
@piece("beaver_dam")
def beaver_dam():
    # real size 4.5 x 2.4 m, 1.1 m high; 50 chewed sticks of one form
    rnd = random.Random(5)
    mud = [spl("ridge", [[-1.9, .02, 0, .28], [-.7, .12, 0, .48], [.7, .12, -.05, .5], [1.9, .02, 0, .3]], "#6b4c34"),
           ball("bank", [-2.05, .1, -.05], [.9, .65, 1.2], "#735338", blend=.2), ball("bank2", [2.05, .12, .05], [.95, .72, 1.15], "#735338", blend=.2),
           bx("level", -3, 3, -1, 0, -2, 2, "#6b4c34", mode="sub")]
    bark, ends = [], []
    def log(a, b, r, c):
        l = math.dist(a, b); d = [(b[i]-a[i])/l for i in range(3)]
        bark.append(rod("log", a, b, r, c))
        for p, s in ((a, -1), (b, 1)):
            q = [p[i]+s*d[i]*.05 for i in range(3)]; t = [p[i]+s*d[i]*.11 for i in range(3)]
            ends.append(rod("cut", [p[i]-s*d[i]*.02 for i in range(3)], q, r*.82, "#d0a56c"))
            ends.append(rod("tip", q, t, r*.45, "#c29460", round_=.5))
    cols = ("#7a5232", "#694529", "#8a603a")
    for k in range(50):
        row = k % 5; x = -1.75+3.5*((k//5)+rnd.uniform(0, 1))/10
        r = rnd.uniform(.05, .072); l = rnd.uniform(1.1, 1.75); yaw = rnd.uniform(-48, 48)
        cy = [.32, .48, .6, .72, .42][row]*(1-.18*(abs(x)/1.9)**2)
        cz = [.4, .2, -.02, -.18, -.45][row]+rnd.uniform(-.1, .1)
        pitch = [34, 25, 6, -16, -34][row]+rnd.uniform(-7, 7)
        d = (sn(yaw)*cs(pitch), -sn(pitch), cs(yaw)*cs(pitch))
        if row in (1, 2) and k % 3 == 0:
            d = (cs(yaw*.6), sn(rnd.uniform(-8, 8)), sn(yaw*.6)); l = 1.1
        a = [x-d[0]*l/2, cy-d[1]*l/2, cz-d[2]*l/2]; b = [x+d[0]*l/2, cy+d[1]*l/2, cz+d[2]*l/2]
        for p, o in ((a, b), (b, a)):
            if p[1] < .1:
                t = (.1-p[1])/(o[1]-p[1]); p[:] = mm(p, o, t)
        log(a, b, r, cols[k % 3])
    tufts = []
    for x, y, z in ((-2.15, .38, -.2), (-1.9, .35, .3), (2.1, .44, -.15), (2.3, .34, .32), (1.85, .4, -.4)):
        tufts.append(grp("tuft", [rod("b", (.03, 0, 0), (.22, .42, 0), .028, "#85a347", round_=1, repeat=rad(6, 0)), rod("m", (0, 0, 0), (0, .55, 0), .028, "#97b552", round_=1),
                                  ball("base", [0, .02, 0], [.36, .16, .36], "#6f8f3a")], at=P(x, y, z)))
    stones = [ball("s", [x, .14, z], [w, w*.65, w*.85], "#8e877b") for x, z, w in ((-2.3, .42, .5), (2.35, -.4, .55), (-1.8, -.55, .4))]
    return "Beaver dam 4.5 m: mud ridge heaped with 50 chewed sticks, earth banks, stones and grass tufts; dry", \
        [layer("Soil", "soil", mud), layer("Wood", "log", bark), layer("Wood_cut", "lumber", ends), layer("Grass", "grass", tufts), layer("Stone", "stone", stones)], \
        {"sockets": {"water": {"for": "water", "at": [0, .4, -1.2], "size": 4}}}


# ------------------------------------------------------------------ four seasons tree
@piece("four_seasons_tree")
def tree():
    # real size 7 m high, 7 m wide; winter front left, spring back left, summer back right, autumn front right
    B, B2 = "#94694a", "#b09076"
    wood = [spl("trunk", [[0, .05, 0, .55], [.05, .6, 0, .36], [-.05, 1.5, 0, .3], [0, 2.5, 0, .25]], B, blend=.12)]
    for a in (15, 85, 150, 215, 290, 340):
        wood.append(spl("root", [[sn(a)*.15, .6, cs(a)*.15, .2], [sn(a)*.55, .16, cs(a)*.55, .13], [sn(a)*1.15, .05, cs(a)*1.15, .06]], B, blend=.15))
    socks = {}
    rnd = random.Random(9)
    def quarter(season, kind, az, size, c, extra):
        places = []
        u = lambda a, r, y, rr: [sn(a)*r, y, cs(a)*r, rr]
        limbs = [(az-18, 2.9, 4.0, 2.2), (az+22, 2.6, 4.9, 2.45), (az+2, 1.5, 5.9, 2.5)]
        for i, (a, R, top, y0) in enumerate(limbs):
            p0 = [0, y0-.5, 0, .2]; p1 = u(a-6, R*.35, y0+(top-y0)*.45, .14); p2 = u(a+4, R*.7, y0+(top-y0)*.8, .09); p3 = u(a, R, top, .05)
            wood.append(spl("limb", [p0, p1, p2, p3], c, blend=.08))
            for q, da, dr, dy in ((p1, -30, .85, .65), (p1, 28, .8, .25), (p2, -26, .7, .55), (p2, 30, .65, .15)):
                if not extra and dr < .75: continue
                e = [q[0]+sn(a+da)*dr, q[1]+dy, q[2]+cs(a+da)*dr, .035]
                m = [(q[0]+e[0])/2, (q[1]+e[1])/2+.12, (q[2]+e[2])/2, .06]
                wood.append(spl("twig", [q[:3]+[.08], m, e], c, blend=.03))
                places.append([*P(*e[:3]), *P(sn(a+da), .5, cs(a+da)), size])
                if extra:
                    for s in (-1, 1):
                        f = [m[0]+sn(a+da+s*55)*.42, m[1]+.18+.1*s, m[2]+cs(a+da+s*55)*.42, .028]
                        wood.append(spl("tip", [m[:3]+[.045], f], c))
                        if season != "winter": places.append([*P(*f[:3]), *P(sn(a+da+s*55), .4, cs(a+da+s*55)), size])
            places.append([*P(*p3[:3]), *P(sn(a)*.5, .8, cs(a)*.5), size])
        socks[f"leaves_{season}"] = {"leafy": kind, "land": "forest", "places": places[:22]}
    quarter("winter", "birchtwig", -50, .5, B2, True)
    quarter("spring", "blossom", -130, .9, B, False)
    quarter("summer", "oaktwig", 135, 1.0, B, False)
    quarter("autumn", "mapletwig", 55, 1.0, B, False)
    snow = [ball("snow", [sn(a)*r, 0, cs(a)*r], [w, .18, w*.75], "#eef3f8", blend=.09) for a, r, w in ((-50, .8, 1.3), (-95, 1.25, .9), (-15, 1.35, .85), (-55, 1.6, 1.0), (-35, 2.05, .6), (-78, 1.9, .55), (-60, 1.1, 1.2), (-20, .75, .7), (-100, .7, .65))]
    snow.append(bx("level", -4, 4, -1, 0, -4, 4, "#e8eff5", mode="sub"))
    return "Four seasons tree 6 m: one trunk with roots, four quarters of branches (fine bare winter twigs), snow at the winter foot; leaves as sockets per season", \
        [layer("Wood", "bark", wood), layer("Snow", "snow", snow)], {"sockets": socks}


# ------------------------------------------------------------------ stable
@piece("stable_house")
def stable():
    # real size house 8 x 5 m, ridge 6 m, paddock to 9 x 9 m
    WD, WD2, TR = "#c4955f", "#a87a4c", "#8c6440"
    h = H()
    W = walls(h, "Wood", "lumber", -3.8, 3.8, -4.2, .2, 0, 3.6, WD, t=.2)
    boards = lambda n, *k: grp(n, list(k), mode="seam", blend=.025)
    W["g"]["children"] += [boards("fr", bx("v", -3.6, -3.575, .1, 3.5, .17, .3, TR, repeat=lin(19, sx=.4))), boards("bk", bx("v", -3.6, -3.575, .1, 3.5, -4.3, -4.17, TR, repeat=lin(19, sx=.4))),
                           boards("sd", bx("v", 3.77, 3.9, .1, 3.5, -3.85, -3.825, TR, repeat=lin(1, 1, 11, sz=.37))), boards("sl", bx("v", -3.9, -3.77, .1, 3.5, -3.85, -3.825, TR, repeat=lin(1, 1, 11, sz=.37)))]
    def arch(u, w, top, y0, name=None):
        cut(W, "f", u, y0, w, top-y0-w*.3, .6)
        W["g"]["children"].append(cyl("round", [u, top-w*.5, .2], w/2, .9, WD, axis="z", mode="sub"))
        h.put("Wood_trim", "lumber", grp("casing", [bx("o", u-w/2-.14, u+w/2+.14, y0, top-w*.5, .14, .28, TR), cyl("oc", [u, top-w*.5, .21], w/2+.14, .14, TR, axis="z"),
                                                   bx("i", u-w/2, u+w/2, y0-.2, top-w*.5, -.2, .6, TR, mode="sub"), cyl("ic", [u, top-w*.5, .2], w/2, .9, TR, axis="z", mode="sub")]))
    parts = {}
    for i, u in enumerate((-2.35, 2.35)):
        arch(u, 1.4, 2.7, .1)
        a = .72
        leaf = [bx("leaf", u-a, u+a, .14, 1.4, .1, .2, "#d2a26c"), grp("g", [bx("v", u-.36, u-.34, .1, 1.5, .18, .3, TR, repeat=lin(3, sx=.35))], mode="seam", blend=.02),
                bx("top", u-a, u+a, 1.26, 1.4, .18, .25, TR), bx("bot", u-a, u+a, .14, .28, .18, .25, TR),
                rod("d1", (u-a+.08, .22, .22), (u+a-.08, 1.3, .22), .055, TR), rod("d2", (u-a+.08, 1.3, .22), (u+a-.08, .22, .22), .055, TR)]
        h.put(f"Wood_door_{i+1}", "lumber", grp("half_door", leaf))
        s = -1 if i == 0 else 1
        parts[f"door_{i+1}"] = part([f"Wood_door_{i+1}"], "hinge", [u+s*a, .7, .2], [0, 1, 0])
    arch(0, 1.9, 3.25, .1)
    cut(W, "l", -1.0, 1.5, .7, .8); cut(W, "l", -3.0, 1.5, .7, .8); cut(W, "r", -2.0, 1.5, .8, .8)
    for f, u in (("l", -1.0), ("l", -3.0), ("r", -2.0)):
        x, z, ry = face(W, f, u)
        h.put("Wood_trim", "lumber", turned("wf", [grp("rim", [bx("o", -.5, .5, -.1, .9, -.06, .08, TR), bx("i", -.36, .36, .04, .78, -.4, .4, TR, mode="sub")]), bx("bar", -.04, .04, 0, .8, -.05, .04, TR)], x, 1.48, z, ry))
    for x in (-3.8, 3.8):
        h.put("Wood_trim", "lumber", bx("corner", x-.12, x+.12, 0, 3.62, .08, .32, TR), bx("corner_b", x-.12, x+.12, 0, 3.62, -4.32, -4.08, TR))
    for x, s in ((-3.86, 1), (3.86, -1)):
        h.put("Wood_trim", "lumber", rod("brace", (x, .2, .1), (x, 2.6, -1.9), .09, TR), rod("tie", (x, 2.65, .2), (x, 2.65, -4.2), .1, TR))
    g = gable(h, 0, -2.0, 7.6, 2.2, 3.55, 2.4, "x", ("#ae7f56", "#966b46"), wall=("Wood", "lumber", WD), ov=.5, vo=.35, tv=.16, n=8, mat="lumber", rl="Wood_roof", barge=TR)
    # hay-loft dormer
    dm = grp("dormer", [bx("box", -.65, .65, 4.1, 5.15, -1.3, .12, WD), quad("t", [(-.65, 5.12), (.65, 5.12), (0, 5.7)], -.1, .12, WD),
                        bx("hole", -.34, .34, 4.3, 4.75, -.6, .6, TR, mode="sub"), cyl("holer", [0, 4.75, 0], .34, 1.2, TR, axis="z", mode="sub")])
    droof = grp("dr", [quad("l", [(-.9, 5.0), (0, 5.72), (0, 5.9), (-.9, 5.18)], -1.6, .4, "#966b46"), quad("r", [(0, 5.72), (.9, 5.0), (.9, 5.18), (0, 5.9)], -1.6, .4, "#ae7f56")])
    h.put("Wood_dormer", "lumber", dm, droof, bx("sill", -.45, .45, 4.2, 4.32, .08, .24, TR))
    ground = [bx("earth", -4.6, 4.6, -.0, .1, -4.6, 4.4, "#7f9446", round=.3)]
    sand = [bx("sand", -3.9, 3.9, .06, .13, -4.0, 4.0, "#c9a86a", round=.2)]
    fence = []
    def run_(a, b, k):
        for i in range(k+1):
            x, z = a[0]+(b[0]-a[0])*i/k, a[1]+(b[1]-a[1])*i/k
            fence.append(bx("post", x-.09, x+.09, .05, 1.25, z-.09, z+.09, WD2, round=.25))
        fence.extend(rod("rail", (a[0], y, a[1]), (b[0], y, b[1]), .065, "#bb8b58") for y in (.55, .98))
    run_((-4.25, .1), (-4.25, 4.0), 3); run_((-4.25, 4.0), (1.4, 4.0), 4); run_((4.25, 4.0), (4.25, .1), 3); run_((3.0, 4.0), (4.25, 4.0), 1)
    fence.extend(rod("tie_in", (x, .98, .15), (s, .98, .15), .065, WD2) for x, s in ((-4.25, -3.7), (4.25, 3.7)))
    about, hl, tags = h.done("x")
    L = hl+[layer("Grass", "grass", ground), layer("Sand", "sand", sand), layer("Wood_fence", "lumber", fence)]
    return "Stable 8 m: board walls with three arched stall openings, two half doors, loft dormer, shingle roof, empty stalls and fenced paddock", L, {"parts": parts}


# ------------------------------------------------------------------ bookshop kiosk
@piece("bookshop_kiosk")
def kiosk():
    # real size 2.9 m wide, 1.8 m deep, 2.85 m high
    WD, TR, IN = "#c38b58", "#a56f46", "#8e6440"
    body = grp("body", [bx("shell", -1.35, 1.35, 0, 2.5, -.8, .55, WD),
                        bx("room", -1.22, 1.22, .1, 2.4, -.68, .42, IN, mode="sub"),
                        bx("front", -1.15, 1.15, 1.02, 2.15, .3, .9, IN, mode="sub"),
                        bx("side", -1.5, -1.0, .95, 2.1, -.05, .4, IN, mode="sub"), bx("sideR", 1.0, 1.5, .95, 2.1, -.05, .4, IN, mode="sub"),
                        grp("planks", [bx("v", -1.06, -1.035, .08, .88, .52, .6, TR, repeat=lin(9, sx=.265))], mode="seam", blend=.02),
                        grp("back_planks", [bx("v", -1.06, -1.035, .1, 2.4, -.85, -.77, TR, repeat=lin(9, sx=.265))], mode="seam", blend=.02)])
    posts = [bx("post", x-.08, x+.08, 0, 2.5, z-.08, z+.08, TR, round=.1) for x in (-1.33, 1.33) for z in (-.78, .53)]
    plinth_ = [grp("plinth", [bx("o", -1.43, 1.43, 0, .14, -.88, .63, TR), bx("i", -1.22, 1.22, -.1, .3, -.68, .42, TR, mode="sub")])]
    side_door = [grp("leaf", [bx("p", -1.385, -1.33, .16, 2.12, -.68, -.14, "#d09a64"), bx("s1", -1.5, -1.37, 1.2, 1.95, -.6, -.22, TR, mode="sub"), bx("s2", -1.5, -1.37, .34, 1.02, -.6, -.22, TR, mode="sub")])]
    knob = [ball("knob", [-1.4, 1.08, -.2], .075, "#c9a451")]
    cap = [bx("top", -1.48, 1.48, 2.48, 2.6, -.92, .7, TR, round=.1), bx("fascia", -1.36, 1.36, 2.58, 2.9, -.8, .6, WD), bx("lid", -1.46, 1.46, 2.88, 2.99, -.9, .68, TR, round=.2)]
    sign = [bx("board", -1.12, 1.12, 2.63, 2.84, .58, .63, "#e6d3a8")]
    shelves = [bx("shelf", -1.24, 1.24, y-.05, y, -.7, .12, TR) for y in (1.3, 1.73)]
    shelves += [bx("sside", x0, x1, y-.04, y, -.05, .4, TR) for x0, x1 in ((-1.3, -1.02), (1.02, 1.3)) for y in (1.33, 1.71)]
    counter = [grp("counter", [bx("slab", -1.42, 1.42, -.035, .035, -.3, .3, "#d09a64"), bx("lip", -1.42, 1.42, -.02, .08, .26, .32, TR)], at=[0, .98, .66], rotate=[14, 0, 0])]
    counter += [rod("brk", (x, .55, .52), (x, .92, .86), .045, TR) for x in (-1.15, 0, 1.15)]
    rnd = random.Random(4)
    cols = ("#3f7a8c", "#a5503c", "#c59a45", "#5d7a48", "#e3d6b8")
    books = {i: [] for i in range(5)}
    for y in (1.02, 1.3, 1.73):
        x = -1.18
        while x < 1.12:
            w = rnd.uniform(.07, .12); hh = rnd.uniform(.27, .36); i = rnd.randrange(5)
            books[i].append(bx("book", x, x+w-.012, y-.01, y+hh, -.7, -.34 if y == 1.02 else -.02, cols[i], round=.08)); x += w
    for x0 in (-1.27, 1.04):
        for y in (.96, 1.33, 1.71):
            z = -.02
            while z < .34:
                w = rnd.uniform(.07, .1); i = rnd.randrange(5)
                books[i].append(bx("sbook", x0, x0+.23, y-.01, y+rnd.uniform(.25, .32), z, z+w-.012, cols[i], round=.08)); z += w
    for k, x in enumerate((-1.1, -.65, -.2, .25, .7, 1.12)):
        i = (k*2) % 5
        books[i].append(grp("show", [bx("cover", -.17, .17, 0, .42, -.035, .035, cols[i], round=.15), bx("label", -.09, .09, .22, .33, .02, .05, cols[i])], at=[x, 1.02, .58], rotate=[-22, 0, 0]))
    awn = []
    stripe = ("#ead9a9", "#dfc98e")
    for k in range(8):
        x0 = -1.44+k*.36; c = stripe[k % 2]
        awn.append(grp("cloth", [bx("sheet", x0, x0+.362, -.025, .025, 0, .78, c)], at=[0, 2.45, .58], rotate=[22, 0, 0]))
        awn.append(grp("scallop", [bx("val", x0+.004, x0+.356, 2.06, 2.18, 1.28, 1.325, c), cyl("half", [x0+.18, 2.06, 1.3], .176, .045, c, axis="z")]))
    arms = [rod("arm", (x, 1.9, .52), (x, 2.16, 1.27), .028, "#5a4a3a") for x in (-1.3, 1.3)]
    L = [layer("Wood", "lumber", [body], hollow=True), layer("Wood_frame", "lumber", posts+plinth_+cap+shelves+counter), layer("Wood_door", "lumber", side_door),
         layer("Brass", "brass", knob), layer("Wood_sign", "lumber", sign, finish="painted"), layer("Canvas", "canvas", awn), layer("Iron", "iron", arms)]
    L += [layer(f"Paper_{i+1}", "paper", v) for i, v in books.items() if v]
    return "Bookshop kiosk 2.9 m: wooden booth with book shelves, books standing on a slanted counter, side shelf, door, striped scalloped awning, blank sign", L, \
        {"parts": {"door": part(["Wood_door", "Brass"], "hinge", [-1.36, 1.1, -.68], [0, 1, 0])}}


# ------------------------------------------------------------------ food court
@piece("food_court")
def food_court():
    # real size 11 x 11 m plaza, stalls 3.3 m high
    WD, TR, CO = "#cf985a", "#a47246", "#e6b878"
    plate = [grp("paving", [bx("slab", -5.5, 5.5, 0, .2, -5.5, 5.5, "#c9c2b4", round=.02),
                            grp("jx", [bx("j", -4.42, -4.38, .17, .3, -5.6, 5.6, "#a39c8f", repeat=lin(8, sx=1.26))], mode="seam", blend=.03),
                            grp("jz", [bx("j", -5.6, 5.6, .17, .3, -4.42, -4.38, "#a39c8f", repeat=lin(1, 1, 8, sz=1.26))], mode="seam", blend=.03)])]
    def stall(n, roofc, at, ry):
        G = .18
        kids = [grp("counter", [bx("c", -2.2, 2.2, G, G+1.05, .35, .95, WD), grp("panels", [bx("p", -1.95, -1.35, G+.18, G+.85, .9, 1.1, TR, repeat=lin(5, sx=.825))], mode="sub")]),
                bx("top", -2.32, 2.32, G+1.02, G+1.14, .25, 1.1, CO, round=.2),
                bx("back", -2.2, 2.2, G, G+1.0, -.95, -.83, WD), bx("sideL", -2.2, -2.08, G, G+1.0, -.9, .4, WD), bx("sideR", 2.08, 2.2, G, G+1.0, -.9, .4, WD),
                bx("shelf", -2.1, 2.1, G+1.75, G+1.83, -.95, -.55, CO)]
        kids += [bx("post", x-.09, x+.09, G, G+2.55, z-.09, z+.09, TR) for x in (-2.2, 2.2) for z in (-.9, .9)]
        kids += [bx("beam", -2.35, 2.35, G+2.42, G+2.58, z-.07, z+.07, TR) for z in (-.9, .9)]
        kids += [rod("knee", (x, G+2.0, .9), (x*.8, G+2.45, .9), .06, TR) for x in (-2.2, 2.2)]
        roof = []
        for k in range(12):
            x0 = -2.5+k*5/12; c = roofc[k % 2]
            roof.append(grp("strip", [quad("f", [(-1.35, 2.62), (0, 3.22), (0, 3.34), (-1.35, 2.74)], x0, x0+5/12+.01, c), quad("b", [(0, 3.22), (1.35, 2.62), (1.35, 2.74), (0, 3.34)], x0, x0+5/12+.01, c)], at=[0, G, 0], rotate=[0, 0, 0]))
        rz = [grp("rafters", [rod("r", (x, G+2.55, z), (x, G+3.25, 0), .07, TR) for x in (-2.2, 2.2) for z in (-.9, .9)]+[rod("ridge", (-2.55, G+3.3, 0), (2.55, G+3.3, 0), .09, TR)])]
        # roof strips are drawn in the x-y plane, then turned so that they fall to the front and back
        r2 = []
        for k in range(12):
            x0 = -2.5+k*5/12; c = roofc[k % 2]
            r2.append(grp("strip", [quad("f", [(-1.35, 2.62), (0, 3.22), (0, 3.34), (-1.35, 2.74)], x0, x0+5/12+.01, c), quad("b", [(0, 3.22), (1.35, 2.62), (1.35, 2.74), (0, 3.34)], x0, x0+5/12+.01, c)], at=[0, G, 0], rotate=[0, 90, 0]))
        fix = []
        for g in r2:
            for q in g["children"]: pass
        for k in range(12):
            x0 = -2.5+k*5/12; c = roofc[k % 2]; xm = x0+5/24
            fix.append(box("front_slope", [xm, G+2.98, .68], [5/12+.006, .12, 1.5], c, rotate=[24, 0, 0]))
            fix.append(box("back_slope", [xm, G+2.98, -.68], [5/12+.006, .12, 1.5], c, rotate=[-24, 0, 0]))
        turn = dict(at=P(*at), rotate=[0, ry, 0])
        return grp(n, kids+rz, **turn), grp(n+"_roof", fix, **turn)
    s1, r1 = stall("back", ("#f0cc84", "#dfb66c"), (1.2, 0, -3.9), 0)
    s2, r2 = stall("left", ("#d6c27c", "#c2ad66"), (-3.9, 0, 1.2), 90)
    def table(x, z, ry):
        k = [bx("plank", -1.1, 1.1, .9, .98, z0, z0+.27, CO, round=.2) for z0 in (-.43, -.135, .16)]
        k += [bx("bench", -1.1, 1.1, .6, .68, s-.17, s+.17, CO, round=.2) for s in (-.78, .78)]
        for xx in (-.78, .78):
            k += [rod("leg", (xx, .15, s*.68), (xx, .92, s*.28), .065, TR) for s in (-1, 1)]+[bx("bearer", xx-.07, xx+.07, .52, .62, -.93, .93, TR), bx("cleat", xx-.07, xx+.07, .83, .91, -.42, .42, TR)]
        return grp("table", k, at=P(x, 0, z), rotate=[0, ry, 0])
    L = [layer("Stone", "stone", plate), layer("Wood", "lumber", [s1, s2]), layer("Wood_roof", "lumber", [r1, r2]), layer("Wood_table", "lumber", [table(.6, .2, 12), table(1.6, 2.9, 12)])]
    return "Food court 11 m: paved square, two empty market stalls with striped pitched roofs in an L, two picnic tables with benches", L


# ------------------------------------------------------------------ aqueduct ruin
@piece("aqueduct_ruin")
def aqueduct():
    # real size 13 m long, 9.6 m high, 1.5 m thick
    S1, S2, S3, J = "#dccdae", "#c9b999", "#e8dabc", "#a0927a"
    def arches(n, xs, spring, R, y0, **k):
        return [grp(f"{n}{i}", [bx("open", x-R, x+R, y0, spring, -2, 2, J), cyl("round", [x, spring, 0], R, 4, J, axis="z")], mode="sub") for i, x in enumerate(xs)]
    low = [bx("wall", -6.2, 6.2, 0, 5.6, -.65, .65, S1)]+arches("a", (-3.9, 0, 3.9), 3.3, 1.45, -.5)
    low += [grp("courses", [bx("c", -7, 7, .9, .93, z, z+.2, J, repeat=lin(1, 4, 1, sy=.9)) for z in (.62, -.82)], mode="seam", blend=.035)]
    up_ = [bx("wall", -6.0, 4.6, 5.55, 8.7, -.55, .55, S1)]+arches("u", (-4.55, -2.15, .25, 2.65), 7.0, .78, 5.85)
    up_ += [box("break1", [5.2, 8.6, 0], [3.0, 2.6, 2], S2, rotate=[0, 0, 38], mode="sub"), box("break2", [4.3, 9.0, 0], [1.6, 1.0, 2], S2, rotate=[0, 0, -20], mode="sub")]
    low += [box("bite", [6.35, 5.7, 0], [1.7, 1.5, 2], S2, rotate=[0, 0, 33], mode="sub")]
    rings = []
    for xs, spring, R, z, t in (((-3.9, 0, 3.9), 3.3, 1.45, .68, .34), ((-4.55, -2.15, .25, 2.65), 7.0, .78, .58, .24)):
        for i, x in enumerate(xs):
            k = [cyl("o", [x, spring, 0], R+t, z*2, S3, axis="z"), cyl("i", [x, spring, 0], R, 4, S3, axis="z", mode="sub"), bx("half", x-3, x+3, spring-3, spring, -2, 2, S3, mode="sub")]
            k += [grp("joint", [bx("j", -.018, .018, R-.1, R+t+.2, s-.1, s+.1, J) for s in (z, -z)], at=[x, spring, 0], mode="seam", blend=.04, rotate=[0, 0, a]) for a in (-64, -38, -13, 13, 38, 64)]
            if R < 1 and i == 3: k.append(box("broke", [x+1.1, spring+1.1, 0], [1.2, 2.2, 2], S2, rotate=[0, 0, 38], mode="sub"))
            rings.append(grp("ring", k))
    trim = [bx("impost", x-.36, x+.36, 3.12, 3.34, -.78, .78, S2, round=.1) for x in (-5.65, -2.15, -1.75, 1.75, 2.15, 5.65)]
    trim += [bx("base", x-.55, x+.55, 0, .45, -.82, .82, S2, round=.1) for x in (-5.8, -1.95, 1.95, 5.8)]
    trim += [bx("cornice", -6.4, 5.7, 5.45, 5.75, -.82, .82, S3, round=.1), bx("cap", -6.15, 1.6, 8.62, 8.95, -.7, .7, S3, round=.1),
             bx("cap2", 1.75, 3.0, 8.62, 8.9, -.66, .66, S2, round=.2)]
    rubble = [box("r", [x, h*.4, z], [w, h, w*.75], c, rotate=[0, a, t], round=.35) for x, z, w, h, c, a, t in
              ((6.6, .5, .9, .6, S2, 25, 8), (6.2, 1.2, .55, .4, S1, -30, -6), (7.1, -.1, .5, .35, S3, 50, 0), (-6.4, .8, .7, .45, S1, 15, 5), (3.0, .9, .45, .32, S2, 60, 0))]
    rubble += [bx("foot", 5.6, 7.0, 0, .2, -.3, .5, S2, round=.5), bx("foot2", -6.6, -6.0, 0, .2, .2, .8, S1, round=.5), bx("foot3", 2.6, 3.2, 0, .2, .55, 1.0, S2, round=.5)]
    ivy = []
    rnd = random.Random(8)
    for x, y, z, n in ((-2.0, 5.7, .82, 9), (3.9, 5.6, .82, 6), (-5.6, 8.85, .72, 5), (5.55, 3.2, .7, 7), (-.4, 8.85, .72, 4), (-5.9, .9, .84, 4), (2.0, 2.4, .7, 5)):
        px, py = x, y
        for k in range(n):
            for q in range(2):
                ivy.append(ball("leaf", [px+rnd.uniform(-.2, .2), py+rnd.uniform(-.1, .1), z+rnd.uniform(-.03, .04)], [rnd.uniform(.26, .38), rnd.uniform(.18, .26), .16], ("#7a9a42", "#92b050")[(k+q) % 2], rotate=[0, 0, rnd.uniform(-45, 45)]))
            ivy.append(ball("stem", [px, py, z-.04], [.16, .3, .14], "#6e8a3c"))
            px += rnd.uniform(-.1, .1); py -= .22
    return "Aqueduct ruin 13 m: three tall arches under a broken upper tier of small arches, ringed stone, ledges, rubble and ivy", \
        [layer("Stone", "stone", [grp("lower", low), grp("upper", up_)]), layer("Stone_trim", "stone", rings+trim+rubble), layer("Leaf", "leaf", ivy)]


# ------------------------------------------------------------------ bamboo grove
@piece("bamboo_grove")
def bamboo():
    # real size 5 m high, 3 m wide
    G, G2, N, LF = "#7da83c", "#93b648", "#c3cf7a", ("#5f8f34", "#77a63f")
    canes, leaves, nodes = [], [], []
    rnd = random.Random(2)
    def spray(x, y, z, a, k):
        twig = (x+sn(a)*.42, y+.2, z+cs(a)*.42)
        canes.append(rod("twig", (x, y, z), twig, .028, G2, round_=1))
        for j, (da, dp) in enumerate(((0, -18), (65, -32), (-65, -26))):
            l = .7
            leaves.append(grp("lf", [ball("l", [l*.44, 0, 0], [l, .14, .21], LF[(k+j) % 2], rotate=[0, 0, dp])], at=P(*twig), rotate=[0, a-90+da, 0]))
    spots = ((0, 0, 5.0, 0, 0), (-.42, .18, 4.3, -5, 2), (.4, .2, 4.6, 5, 1), (-.2, -.4, 4.8, -2, -5), (.25, -.35, 4.1, 4, -4), (.05, .45, 3.6, 1, 6), (-.62, -.18, 3.5, -8, -2), (.66, -.08, 3.3, 8, 0), (.14, .12, 4.4, 3, 2))
    for i, (x, z, h, lx, lz) in enumerate(spots):
        at = lambda t: (x+h*t*sn(lx), h*t, z+h*t*sn(lz))
        r = .065 if i % 3 else .08
        canes.append(rod("cane", at(0), at(.55), r, G if i % 2 else G2)); canes.append(rod("cane_top", at(.54), at(1), r*.75, G2 if i % 2 else G, round_=1))
        k = 0; y = .34+(i % 3)*.11
        while y < h-.15:
            t = y/h; rr = (r if t < .55 else r*.75)+.018
            nodes.append(rod("node", at(t-.022/h), at(t+.022/h), rr, N, round_=.6)); y += .52; k += 1
        for j, t in enumerate((.66, .82, .98)):
            p = at(t); spray(*p, rnd.uniform(0, 360) if i == 0 else math.degrees(math.atan2(x, z))+(j-1)*75+rnd.uniform(-30, 30), i+j)
    soil = [lathe("mound", [0, 0, 0], [[1.05, 0], [.95, .07], [.6, .14], [.1, .17]], "#7c5a3a")]
    return "Bamboo grove 5 m: nine jointed canes with sprays of long leaves on a soil mound", [layer("Bamboo", "bamboo", canes), layer("Bamboo_nodes", "bamboo", nodes), layer("Leaf", "leaf", leaves), layer("Soil", "soil", soil)]


# ------------------------------------------------------------------ cactus garden
@piece("cactus_garden")
def cactus():
    # real size bed 3.4 x 2.8 m, saguaro 2.3 m
    G1, G2, G3, AG = "#7fae58", "#9cc468", "#6fa060", "#9cc8b8"
    sand = [lathe("bed", [0, 0, 0], [[1.55, 0], [1.56, .08], [1.4, .17]], "#d9bd85")]
    stones = []
    rnd = random.Random(6)
    for k in range(24):
        a = k*15+rnd.uniform(-3, 3)
        stones.append(box("st", [sn(a)*1.57, .11, cs(a)*1.57], [rnd.uniform(.36, .44), rnd.uniform(.2, .27), .24], ("#a89d8c", "#968b7b", "#b9ae9b")[k % 3], rotate=[0, a, 0], round=.6))
    def column(n, pts, r, c, ribs=9):
        g = [spl("stem", [[x, y, z, r] for x, y, z in pts], c)]
        for k in range(ribs):
            u, v = sn(k*360/ribs)*r*.92, cs(k*360/ribs)*r*.92
            g.append(spl("rib", [[x+u, y, z+v, r*.2] for x, y, z in pts], c, blend=r*.18))
        return grp(n, g)
    sag = [column("trunk", [(0, .1, -.35), (0, 1.2, -.35), (0, 2.3, -.35)], .19, G1, 10),
           column("armL", [(-.1, .95, -.35), (-.5, 1.05, -.35), (-.55, 1.45, -.35), (-.55, 1.85, -.35)], .11, G1, 8),
           column("armR", [(.1, 1.2, -.35), (.46, 1.32, -.35), (.5, 1.62, -.35), (.5, 1.95, -.35)], .10, G1, 8)]
    def barrel(x, z, R, c):
        ribs = [grp("m", [torus("rib", [0, 0, 0], R*.98, R*.06, "#c3d98a", axis="x")], rotate=[0, a, 0]) for a in range(0, 180, 30)]
        return grp("barrel", [ball("b", [0, 0, 0], R*1.94, c), grp("ribs", ribs, size=[1, 1, 1])], at=P(x, .14+R*.8, z))
    bar_ = [barrel(.45, .75, .36, G3), barrel(-.3, .95, .2, G2), barrel(1.05, .35, .13, G1)]
    pads = []
    def pad(x, y, z, w, h, tilt, ry=0): pads.append(grp("pad", [ball("p", [0, h*.42, 0], [w, h, .13], G2)], at=P(x, y, z), rotate=[0, ry, tilt]))
    pad(.9, .08, -.3, .42, .6, 0, 15); pad(.82, .52, -.3, .34, .46, 34, 15); pad(1.0, .5, -.28, .32, .48, -30, 5); pad(.62, .83, -.3, .24, .32, 14, 30); pad(1.21, .84, -.27, .24, .33, -48, -10); pad(1.03, .9, -.28, .22, .3, -4, 0)
    flowers = [ball("fl", [x, y, z], [.11, .09, .11], "#e06a8a") for x, y, z in ((.53, 1.13, -.3), (1.42, 1.07, -.27), (1.05, 1.17, -.28))]
    flowers.append(ball("bf", [.45, .14+.36*1.82, .75], [.15, .1, .15], "#f2c230"))
    def rosette(x, z, R, c, c2, n):
        def leaf_(pitch, l, col, turn):
            return grp("lv", [grp("l", [lathe("blade", [0, 0, 0], [[R*.07, 0], [R*.13, l*.3], [R*.085, l*.65], [.014, l]], col)], rotate=[0, 0, -pitch])], at=[0, 0, 0], rotate=[0, turn, 0])
        k = [leaf_(66, R, c, i*360/n) for i in range(n)]+[leaf_(40, R*1.05, c2, i*360/(n-2)+20) for i in range(n-2)]+[leaf_(14, R*.95, c, i*360/4+50) for i in range(4)]
        return grp("rosette", k+[ball("core", [0, 0, 0], R*.28, c)], at=P(x, .18, z))
    agave = [rosette(-.85, .3, .7, AG, "#92bbab", 9)]
    cluster = [column("c1", [(-.95, .1, -.65), (-.96, .9, -.66)], .09, "#aabc62", 7), column("c2", [(-.72, .1, -.75), (-.68, .65, -.78)], .08, "#aabc62", 7),
               column("c3", [(-1.12, .1, -.45), (-1.19, .55, -.42)], .075, "#aabc62", 7)]
    pebbles = [ball("pb", [x, .17, z], [w, w*.6, w], "#a89d8c") for x, z, w in ((0, 1.2, .14), (.2, 1.3, .09), (-.6, -.1, .12))]
    return "Cactus garden 3.4 m: stone-edged sand bed with saguaro, barrel cacti, prickly pear, agave and a clump of small columns", \
        [layer("Sand", "sand", sand), layer("Stone", "stone", stones+pebbles), layer("Plant_saguaro", "herb", sag), layer("Plant_barrel", "herb", bar_), layer("Plant_pear", "herb", pads),
         layer("Plant_agave", "herb", agave), layer("Plant_column", "herb", cluster), layer("Flower", "flower", flowers)]


# ------------------------------------------------------------------ mossy stump
@piece("mossy_stump")
def stump():
    # real size 1.3 m across the roots, 0.85 m high
    B, BD, W, M = "#a98460", "#76583e", "#e4c088", "#86a442"
    rnd = random.Random(12)
    trunk = grp("trunk", [lathe("body", [0, 0, 0], [[.48, .02], [.37, .16], [.31, .38], [.3, .62], [.32, .8]], B),
                          grp("grooves", [rod("g", (.355, .08, 0), (.32, .82, 0), .016, BD, repeat=rad(17, 0))], mode="seam", blend=.055),
                          box("slant", [0, 1.0, 0], [1, .36, 1], BD, rotate=[0, 0, 4], mode="sub")])
    roots = [trunk]
    for a, l in ((5, .66), (62, .7), (118, .6), (180, .68), (238, .62), (300, .72)):
        u, v = sn(a), cs(a)
        roots.append(spl("root", [[u*.2, .42, v*.2, .15], [u*.41, .14, v*.41, .1], [u*l, .035, v*l, .04]], B, blend=.07))
    roots.append(bx("level", -1, 1, -1, 0, -1, 1, B, mode="sub"))
    top = [grp("face", [cyl("disc", [0, .81, 0], .285, .045, W), torus("r1", [.02, .835, 0], .21, .009, "#a87c4c", mode="sub"), torus("r2", [.015, .835, .01], .13, .009, "#a87c4c", mode="sub"),
                        torus("r3", [.01, .835, .01], .055, .009, "#a87c4c", mode="sub"), bx("crack", .02, .34, .815, .9, -.007, .007, "#8a6038", mode="sub", rotate=[0, 0, 0])])]
    moss = []
    for a, l in ((5, .66), (62, .7), (180, .68), (300, .72)):
        for t, y, w in ((.52, .17, .17), (.72, .09, .14), (.9, .055, .11)):
            moss.append(ball("on_root", [sn(a)*l*t, y+.035, cs(a)*l*t], [w, w*.55, w*1.25], M, rotate=[0, a, 0], blend=.07))
        moss.append(ball("up", [sn(a)*.33, .3, cs(a)*.33], [.17, .24, .12], M, rotate=[0, a, 0], blend=.07))
    for a, y, r, s in ((-35, .42, .3, .2), (-25, .55, .28, .15), (100, .3, .33, .24), (215, .5, .29, .22), (150, .76, .28, .2), (-70, .8, .28, .17), (-95, .74, .29, .14)):
        moss.append(ball("pad", [sn(a)*r, y, cs(a)*r], [s, s*.75, s], "#809a3c" if y > .5 else M, blend=.05))
    moss += [ball("turf", [sn(a)*.45, .02, cs(a)*.45], [.34, .1, .34], "#7f9a40", blend=.08) for a in (35, 95, 150, 210, 270, 335)]
    stems, caps = [], []
    for x, z, h, w in ((-.55, .28, .26, .17), (-.66, .12, .17, .13), (.62, -.08, .34, .24), (.66, .17, .21, .17), (.52, -.34, .15, .12)):
        stems.append(spl("stem", [[x*.92, .02, z*.92, w*.17], [x, h*.6, z, w*.13], [x, h, z, w*.12]], "#e6d8bd"))
        caps.append(lathe("cap", [x, h-.02, z], [[w*.5, 0], [w*.42, w*.2], [w*.22, w*.32], [.015, w*.37]], "#b98a62"))
    stems.append(ball("foot", [-.5, .04, .22], [.34, .1, .3], "#e6d8bd"))
    sprout = [rod("s", (-.12, .8, -.2), (-.13, .99, -.21), .014, "#6d8c38", round_=1)]
    sprout += [ball("l", [-.13+dx, y, -.21], [.12, .03, .065], "#8cb048", rotate=[0, 0, r]) for dx, y, r in ((.055, .96, 25), (-.055, .99, -30), (.01, 1.02, 65))]
    return "Mossy stump 85 cm: furrowed trunk with spreading roots, ringed sawn top, soft moss pads, mushrooms and a sprout", \
        [layer("Wood", "bark", roots), layer("Wood_top", "lumber", top), layer("Moss", "moss", moss), layer("Mushroom", "vegetable", stems+caps), layer("Leaf", "leaf", sprout)]


run(__file__)
