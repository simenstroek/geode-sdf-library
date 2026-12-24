"""SH24: three Native American redos (bark flap window, thatched granary, turf pit house) and Chinese kit pieces (roofs, brackets, beams, orders, windows, doors).
Usage: python tools/designs/sh24.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R
import sh22 as n2, sh23 as n3
from sh23 import M, tags, r4, sin, cos, bx, rod, count, floor, LAC, LAC_D, OCH, OCH_D, OCH_L, GRN, TILE, MARBLE, MARBLE_D, TIMB, GOLD, GRAN, GRAN_D

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
NA, CH = "native_american/architecture/", "chinese/architecture/"
def PT(n, **k): return M("lumber", finish=["painted"], **k)

# ================================================================ Native American redos
@design(NA+"windows/window_bark_flap")
def window_bark_flap():
    POLE, END, BD = n3.POLE, n3.END, n3.BARK_D
    ZF = .23; wood = [rod("lintel", (-.64, 1.19, ZF), (.64, 1.20, ZF), .1, POLE[2], .3), rod("lintel_b", (-.62, 1.19, -ZF), (.62, 1.19, -ZF), .09, POLE[0], .3),
                      rod("sill", (-.62, .10, ZF), (.62, .095, ZF), .095, POLE[0], .3), rod("sill_b", (-.61, .10, -ZF), (.61, .10, -ZF), .09, POLE[1], .3)]
    for j, z in enumerate((ZF, -ZF)):
        for x in (-.645, .645): wood += [cyl(f"endl{j}{x}", [x, 1.195, z], .066, .03, END, axis="x"), cyl(f"ends{j}{x}", [x*.972, .1, z], .064, .03, END, axis="x")]
        for i, x in enumerate((-.56, .56)): wood.append(n3.pole(f"post{i}{j}", (x, .1, z), (x, 1.19, z), .08, POLE[1+i], 24+i+j*2))
    wood += [bx(f"jamb{x}", x-.06, x+.06, .08, 1.16, -.26, .26, "#6b4c33", .12) for x in (-.52, .52)]
    wood += [bx("head", -.58, .58, 1.07, 1.19, -.26, .26, "#755438", .15), bx("cill", -.58, .58, .05, .17, -.26, .26, "#755438", .15), floor(POLE[0])]
    A = 44; hy, hz = 1.17, ZF+.12
    def P(x, d, off=0.0): return (x, hy-d*cos(A)-off*sin(A), hz+d*sin(A)-off*cos(A))
    slabs = [bx("back", -.47, .47, -.54, -.02, -.02, .012, n3.BARK_D)]
    for i, (x, w, top, bot, z, c, turn) in enumerate(((-.25, .55, .03, -.64, .012, "#86624a", -2), (.25, .56, .02, -.56, .030, "#a07253", 2),
                                                     (-.24, .57, -.40, -1.00, .062, "#9a6a49", 3), (.26, .53, -.36, -.92, .082, "#8a5c40", -4))):
        q = n3.slab(f"s{i}", x, bot*.82, top*.82, z, w, 50+i*9, t=.04, tilt=0, sag=.014)
        for ch in q["children"]:
            if ch["name"] in ("o", "plate"): ch["color"] = c
        q["children"] = [ch for ch in q["children"] if ch["name"] not in ("foot_slant", "crack")]; q["rotate"] = [0, 0, turn]
        slabs.append(q)
    sheet = grp("flap", slabs, at=[0, hy, hz], rotate=[-A, 0, 0])
    loops = [rod("batten", P(-.48, .13, -.01), P(.48, .13, -.01), .028, POLE[3], .3)]
    ties = []
    for i, x in enumerate((-.36, .36)):
        ties += [rod(f"strap{i}", (x, 1.29, ZF+.04), P(x, .17, -.03), .034, n3.ROPE, .8), cyl(f"wrap{i}", [x, 1.195, ZF], .118, .06, n3.ROPE, axis="x", round=.4)]
    prop = [rod("prop", (-.40, .17, ZF+.04), P(-.40, .64, .02), .032, POLE[3], .2)]
    about = ("Mass: a simple frame of round logs, lintel and sill over two posts with pale sawn ends, lined with split boards. A flap of four large overlapping slabs of bark with ragged feet hangs from the lintel on two straps, propped open by one stick.")
    parts = {"flap": {"layers": ["Bark_flap", "Wood_batten", "Rope_flap", "Wood_prop"], "joint": "hinge", "pivot": [0, 1.195, ZF], "axis": [1, 0, 0]}}
    return about, tags("window", ["bark window", "flap window", "shutter window", "propped shutter", "lodge window"], "opening", {"Wood": M("log"), "Bark_flap": M("bark"), "Wood_batten": M("log"), "Rope_flap": M("rope"), "Wood_prop": M("lumber")}, parts=parts, cut={"shape": "rect", "at": [0, .11, 0], "size": [1.02, 1.02]}, setting=["home"]), \
        [L("Wood", wood, .9), L("Bark_flap", [sheet], .95), L("Wood_batten", loops, .9), L("Rope_flap", ties, .95), L("Wood_prop", prop, .9)]

@design(NA+"buildings/granary_thatched")
def granary_thatched():
    _, tg, layers = n2.granary_thatched()
    X, Z, floor_ = 1.45, 1.05, 1.3
    wall_h = n2.raised(X, Z, floor_, 6, .12, 23, (-.4, .42, 0, 1.15))[1]
    yr = wall_h+1.15; half, ye = Z+.55, wall_h-.2
    A = math.degrees(math.atan2(yr-ye, half)); ln = math.hypot(half, yr-ye); rn = random.Random(33)
    TH = ["#bfa064", "#b3935a", "#c9aa6c", "#ab8b54"]; x0, x1 = -X-.45, X+.45
    straw = []
    for sg in (1, -1):
        def P(x, t, up): return R((x, ye+(yr-ye)*t+up*cos(A), sg*(half*(1-t)+up*sin(A))))
        rot = r4(sg*A)
        straw.append(box(f"bed{sg}", P(0, .5, .02), R([x1-x0-.12, .16, ln]), TH[3], round=.5, rotate=[rot, 0, 0]))
        for tier, (t0, t1) in enumerate(((-.08, .26), (.17, .50), (.41, .74), (.65, 1.0))):
            up = .12+tier*.012
            straw.append(box(f"tier{sg}{tier}", P(0, (t0+t1)/2+.03, up), R([x1-x0, .12, (t1-t0)*ln]), TH[1 if tier % 2 else 0], round=.6, rotate=[r4(sg*(A-5)), 0, 0]))
            x = x0+.05; i = 0
            while x < x1-.03:
                w = rn.uniform(.12, .2); l_ = rn.uniform(.26, .42); tt = t0+l_/2/ln+rn.uniform(-.055, .045)
                straw.append(box(f"tg{sg}{tier}_{i}", P(min(x1-w/2+.03, x), tt, up+.035+rn.uniform(-.012, .02)), R([w, rn.uniform(.075, .11), l_]), TH[rn.randrange(4)], round=.45,
                                 rotate=[r4(sg*(A-7)), r4(rn.uniform(-9, 9)), 0]))
                for q in (rn.uniform(-.04, .04),):
                    straw.append(rod(f"wisp{sg}{tier}_{i}{q}", P(x+q, tt, up+.04), P(x+q+rn.uniform(-.04, .04), t0+rn.uniform(-.085, -.02), up+.035), .024, TH[rn.randrange(4)], .9))
                x += rn.uniform(.11, .14); i += 1
    ridge = [rod("cap", (x0+.02, yr+.17, 0), (x1-.02, yr+.17, 0), .16, TH[0], .7)]
    x = x0+.1; i = 0
    while x < x1-.08:
        for sg in (1, -1):
            ridge.append(box(f"rg{sg}{i}", R([x, yr+.13-rn.uniform(0, .04), sg*.2]), R([rn.uniform(.11, .17), .08, rn.uniform(.34, .46)]), TH[rn.randrange(4)], round=.5, rotate=[r4(sg*A), r4(rn.uniform(-8, 8)), 0]))
        x += .125; i += 1
    bind = []
    for sg in (1, -1):
        bind += n3.pole(f"bind{sg}", (x0-.05, ye+(yr-ye)*.68+.27*cos(A), sg*(half*.32+.27*sin(A))), (x1+.05, ye+(yr-ye)*.68+.27*cos(A), sg*(half*.32+.27*sin(A))), .05, n3.POLE[1], 66+sg),
    for l_ in layers:
        if l_["name"] == "Thatch": l_["shapes"] = straw+ridge
        if l_["name"] == "Wood": l_["shapes"] = [q for q in l_["shapes"] if not str(q.get("name", "")).startswith("bind")]+bind
    about = "Mass: a log-walled granary on four posts with upright poles. Cut: a wide doorway in the long side. Roof: dense shaggy thatch in four overlapping tiers on each slope, a fringe of straw at every tier, a bound rounded ridge, binding poles, plank gables. Added: a loose ladder."
    return about, tg, layers

@design(NA+"buildings/earth_house_grass")
def earth_house_grass():
    _, tg, layers = n2.earth_house_grass()
    rn = random.Random(12); a, b, c = 2.7, 2.05, 2.5
    G = ("#6f7f3a", "#778640", "#677735")
    bumps = [(0, -.05, -.1, a, b, c)]+[(x, y, z, s*.43, s*.28, s*.43) for x, y, z, s in ((-1.5, .7, 1.1, 1.5), (1.6, .6, .8, 1.6), (-1.2, 1.3, -.9, 1.6), (.9, 1.45, -1.0, 1.5), (.0, 1.75, .25, 1.4), (-1.85, .3, -.5, 1.5), (1.8, .3, -1.0, 1.4))]
    def surf(x, z):
        best = None
        for X_, Y_, Z_, A_, B_, C_ in bumps:
            u = 1-((x-X_)/A_)**2-((z-Z_)/C_)**2
            if u > 0:
                y = Y_+B_*math.sqrt(u)
                if best is None or y > best: best = y
        return best
    def cuts(): return [bx("passage", -.68, .68, -.5, 1.44, .9, 4, G[2], .04, mode="sub"), bx("face", -1.12, 1.12, -1, 1.98, 1.72, 4, G[2], .1, mode="sub")]
    lumps = [ball("cap", [-.05, .22, -.3], [2*a*.93, 2*(b-.14), 2*c*.90], G[0])]
    i = 0
    for k in range(130):
        an = k*137.5+rn.uniform(-15, 15); q = math.sqrt((k+.5)/130)
        x = -.05+q*2.5*sin(an); z = -.3+q*2.35*cos(an); y = surf(x, z)
        if y is None or y < .55+rn.uniform(-.1, .4) or (abs(x) < 1.35 and z > 1.45): continue
        dx = (surf(x+.08, z) or y-.2)-(surf(x-.08, z) or y-.2); dz = (surf(x, z+.08) or y-.2)-(surf(x, z-.08) or y-.2)
        nx, ny, nz = -dx/.16, 1, -dz/.16; tilt = min(62, math.degrees(math.atan2(math.hypot(nx, nz), ny))); az = math.degrees(math.atan2(nx, nz))
        s = rn.uniform(.55, 1.0)
        lumps.append(grp(f"l{k}", [ball("b", [0, 0, 0], R([s, rn.uniform(.24, .36), s*rn.uniform(.6, .95)]), G[rn.randrange(3)], rotate=[r4(tilt), r4(rn.uniform(-30, 30)), 0])], at=R([x, y-.01, z]), rotate=[0, r4(az), 0], blend=.09))
    turf = [grp("turf", [grp("mass", lumps), *cuts(), n2.ground()])]
    g = []
    def clump(n, at, s):
        q = rn.uniform(0, 70)
        return grp(n, [ball("root", [0, -.04, 0], R([.3*s, .18, .28*s]), G[1])]+[grp(f"b{i}", [box("b", R([0, .14*s, .06*s]), R([.1*s, rn.uniform(.28, .46)*s, .08*s]), ("#98a84a", "#a3b055", "#8c9c42")[i % 3], cone=.8, rotate=R([rn.uniform(8, 34), 0, 0]))], rotate=[0, r4(q+72*i+rn.uniform(-18, 18)), 0]) for i in range(5)], at=R(at))
    for x, z, s in ((-1.5, .6, 1.15), (-1.15, .35, .8), (1.55, .1, 1.1), (.35, -.1, .9), (-.5, -1.3, 1.2), (1.1, -1.5, .9), (-2.0, -.6, .9), (.75, .9, .75), (.9, .55, 1.0), (-.9, 1.0, .9), (1.7, -1.0, 1.0)):
        g.append(clump(f"t{len(g)}", [x, surf(x, z)+.1, z], s*1.3))
    keep = [l for l in layers if l["name"] not in ("Turf", "Grass")]
    about = "Mass: a low earth mound over a pit house on a flat apron of soil. Turf: one lumpy mass of many flattened swells in close greens over the top, with a ragged edge, and a few irregular grass tufts. Cut: a timbered passage and an open entry ramp. Added: doubled log posts and lintels, plank back, stepped stone retaining walls."
    return about, tg, keep+[L("Turf", turf, .97), L("Grass", g, .95)]

# ================================================================ Chinese roofs
@design(CH+"roofs/roof_glazed_yellow")
def roof_glazed_yellow():
    about = ("Mass: a concave roof slope 3 m wide in yellow glaze, the kit's roof section. Ten rows of half-round tile at .3 m over pan tiles, petal end discs, pointed drip tiles, a stacked ridge, rafters beneath. Ends flat at x +-1.5 so copies run on.")
    return about, tags("roof", ["yellow roof", "glazed roof", "palace roof", "temple roof", "roof section", "eaves"], "roof", {"Tile": M("roof_tile", finish=["glazed"]), "Wood": M("lumber")}, setting=["temple", "town"]), n3.roof_section(OCH, OCH_L, OCH_D)

@design(CH+"roofs/roof_ridge_round")
def roof_ridge_round():
    T, TL = "#2f7a72", "#4f968c"
    def clip(c): return box("ends", [0, .4, 0], [3.0, 2.0, 2.0], c, mode="intersect")
    skirt = []
    for s in (1, -1):
        for i in range(4):
            x = -1.125+.75*i
            skirt.append(box(f"sk{s}{i}", R([x, .075, s*.33]), [.736, .07, .36], [T, "#347f76"][i % 2], round=.25, rotate=[r4(s*21), 0, 0]))
        skirt.append(rod(f"lip{s}", (-1.5, .01, s*.495), (1.5, .01, s*.495), .032, TL, .1))
    skirt += [bx("seat", -1.5, 1.5, -.02, .14, -.2, .2, T, .05)]
    band = [bx("band", -1.5, 1.5, .11, .30, -.17, .17, GRN), bx("top", -1.5, 1.5, .29, .33, -.20, .20, "#4f8d73", .2), bx("low", -1.5, 1.5, .12, .16, -.20, .20, "#4f8d73", .2)]
    fr = []
    for s in (1, -1):
        fr += [grp(f"fr{s}", [bx("o", -.15, .15, .175, .27, -.012, .012, "#c7a24a"), bx("i", -.115, .115, .198, .247, -.1, .1, GRN, mode="sub"), bx("dot", -.04, .04, .2, .245, -.012, .012, "#c7a24a")], at=[0, 0, s*.172], repeat=lin(8, 1, 1, .375, 0, 0))]
    cap = [cyl("roll", [0, .34, 0], .19, 3.0, OCH, axis="x"), cyl("hollow", [0, .34, 0], .11, 3.4, OCH_D, axis="x", mode="sub"),
           box("under", [0, .24, 0], [3.4, .18, .6], OCH_D, mode="sub"),
           box("j", [0, .5, 0], [.016, .4, .6], OCH_D, mode="sub", repeat=lin(3, 1, 1, .75, 0, 0))]
    collars = []
    for x in (-.75, 0, .75):
        collars.append(grp(f"col{x}", [cyl("o", [0, 0, 0], .208, .07, OCH_L, axis="x", round=.2), cyl("i", [0, 0, 0], .17, .2, OCH_L, axis="x", mode="sub"), box("half", [0, -.25, 0], [.3, .34, .6], OCH_L, mode="sub")], at=[x, .34, 0]))
    cap = [grp("cap", cap), *collars]
    about = ("Mass: a rounded ridge 3 m long without a crest. A yellow glazed half-round cap in four lengths with collars, over a green band with gilt frames, on teal flat tiles sloping down both sides to fit a roof. Ends flat at x +-1.5 so copies run on.")
    return about, tags("roof_ridge", ["roof ridge", "ridge tiles", "glazed ridge", "rounded ridge", "temple ridge"], "roof", {"Tile_skirt": M("roof_tile", finish=["glazed"]), "Tile_band": M("roof_tile", finish=["glazed"]), "Gilt": M("gold"), "Tile_cap": M("roof_tile", finish=["glazed"])}, setting=["temple", "town"]), \
        [L("Tile_skirt", [grp("s", skirt+[clip(T)])], .28), L("Tile_band", band, .28), L("Gilt", fr, .3, .8), L("Tile_cap", [grp("all", cap+[clip(OCH)])], .25)]

@design(CH+"roofs/roof_frame_timber")
def roof_frame_timber():
    W1, W2, W3 = TIMB, "#7a5036", "#64402c"
    frame = []
    for sx, x in enumerate((-1.2, 1.2)):
        for z in (-1.2, 1.2):
            frame.append(bx(f"post{sx}{z}", x-.085, x+.085, 0, .98, z-.085, z+.085, W1, .08))
        frame += [bx(f"tie{sx}", x-.09, x+.09, .80, .98, -1.45, 1.45, W2, .06), bx(f"low{sx}", x-.055, x+.055, .42, .52, -1.2, 1.2, W3, .06),
                  bx(f"sp{sx}a", x-.075, x+.075, .97, 1.36, -.72, -.58, W1, .06), bx(f"sp{sx}b", x-.075, x+.075, .97, 1.36, .58, .72, W1, .06),
                  bx(f"beam2{sx}", x-.085, x+.085, 1.28, 1.45, -.82, .82, W2, .06), bx(f"king{sx}", x-.075, x+.075, 1.44, 1.87, -.07, .07, W1, .06),
                  bx(f"mid{sx}", x-.045, x+.045, .5, .82, -.05, .05, W3, .05)]
        for z, y in ((-1.2, 1.02), (1.2, 1.02), (-.65, 1.47), (.65, 1.47)):
            frame.append(bx(f"block{sx}{z}", x-.1, x+.1, y-.06, y+.03, z-.11, z+.11, W3, .1))
    for i, (z, y) in enumerate(((-1.2, 1.09), (1.2, 1.09), (-.65, 1.54), (.65, 1.54), (0, 1.91))):
        frame.append(cyl(f"purlin{i}", [0, y, z], .082, 3.0, W2, axis="x", round=.05))
    raft = []
    prof = [(0, 2.05), (.3, 1.89), (.65, 1.68), (.95, 1.42), (1.2, 1.22), (1.48, 1.08), (1.78, 1.03)]
    for i, x in enumerate((-1.3, -.65, 0, .65, 1.3)):
        for s in (1, -1):
            raft.append(spl(f"r{i}{s}", [(x, y, s*z, .062) for z, y in prof], [W1, W2][i % 2]))
            raft.append(n3.eave_disc(f"end{i}{s}", [x, 1.03, s*1.79], .08, "#8a5a3c", W3, "#9a6a46", rotate=[0, 0 if s > 0 else 180, 0]))
        raft.append(ball(f"apex{i}", [x, 2.04, 0], [.13, .13, .16], [W1, W2][i % 2]))
    frame.append(floor(W1))
    about = ("Mass: an open stepped timber roof frame, ridge along x. Two trusses of posts, a tie beam, short posts carrying a second beam and a king post; five round purlins across them; five pairs of curved rafters with carved round ends flaring at the eaves.")
    return about, tags("roof_frame", ["timber frame", "roof truss", "rafters", "wooden roof frame", "beam frame"], "roof", {"Wood": M("lumber"), "Wood_rafters": M("lumber")}, setting=["home", "temple"]), [L("Wood", frame, .8), L("Wood_rafters", raft, .8)]

@design(CH+"roofs/finial_pearl")
def finial_pearl():
    T, TL, TD = "#2f7a72", "#55a095", "#1f544f"
    skirt = [lathe("cone", [0, .30, 0], [[.40, -.16], [.42, -.11], [.33, -.02], [.24, .08], [.19, .16], [.17, .2]], TD)]
    n = 10
    for i in range(n):
        a = 360*i/n
        skirt.append(grp(f"t{i}", [rod("tube", (0, .50, .17), (0, .33, .34), .072, T, .05), rod("tube2", (0, .34, .33), (0, .20, .54), .07, T, .05), rod("collar", (0, .355, .315), (0, .315, .355), .084, TL, .2),
                                   n3.eave_disc("disc", [0, .19, .55], .09, TL, TD, "#6fb5a8")], rotate=[0, r4(a), 0]))
        skirt.append(grp(f"d{i}", [rod("pan", (0, .42, .20), (0, .17, .47), .05, T, .1), n3.drip_tile("drip", [0, .19, .48], .19, .17, TL, TD, "#6fb5a8")], rotate=[0, r4(a+180/n), 0]))
    gp = [(.0, .40), (.21, .42), (.235, .46), (.17, .515), (.165, .545), (.195, .565), (.195, .595), (.13, .62), (.12, .655), (.135, .675)]
    gp += [(r4(.25*math.sin(math.radians(t))**1.0), r4(.89-.235*math.cos(math.radians(t)))) for t in (32, 50, 70, 90, 110, 130, 148)]
    gp += [(.085, 1.11), (.035, 1.15), (0, 1.195)]
    gold = [lathe("pearl", [0, .8, 0], [[r, y-.8] for r, y in gp], GOLD)]
    gold += [cyl(f"ring{y}", [0, y, 0], r, .02, "#d8b252", round=.8) for r, y in ((.242, .462), (.205, .58), (.148, .672))]
    about = ("Mass: a turned gilt pearl with a pointed tip on a waisted neck with two thick rings, standing on a small round skirt of green glazed tube tiles with petal end discs and drip tiles, to crown a pointed roof.")
    return about, tags("finial", ["roof finial", "gold pearl", "pagoda top", "roof ornament", "spire"], "roof", {"Tile": M("roof_tile", finish=["glazed"]), "Gilt": M("gold", hollow=True)}, setting=["temple"]), [L("Tile", [grp("skirt", skirt)], .25), L("Gilt", gold, .22, .85)]

# ================================================================ brackets, beams
@design(CH+"brackets/bracket_hanging_post")
def bracket_hanging_post():
    W1, W2, W3, E = TIMB, "#7d5238", "#5e3b29", "#a87d58"
    def arm(n, y0, y1, reach, w, c):
        r = (y1-y0)*.85
        return grp(n, [bx("a", 0, reach, y0, y1, -w/2, w/2, c), bx("cutb", reach-r, reach+.1, y0-.1, y0+r, -.2, .2, c, mode="sub"),
                       cyl("curve", [reach-r, y0+r, 0], r, w, c, axis="z")])
    def dou(n, x, y, s=.15, h=.11):
        return grp(n, [bx("top", x-s/2, x+s/2, y+h*.45, y+h, -s/2, s/2, W2, .04), box("low", [x, y+h*.25, 0], [s*.74, h*.52, s*.74], W3, round=.04)])
    A_ = "#9a6a47"
    wing = [bx("beam_top", 0, .84, .99, 1.14, -.055, .055, W1, .04), bx("beam_low", 0, .76, .72, .86, -.05, .05, W1, .04),
            bx("end_top", .835, .845, 1.012, 1.118, -.04, .04, E), bx("end_low", .755, .765, .74, .84, -.035, .035, E),
            arm("a1", .40, .52, .31, .12, A_), dou("d1", .24, .51, .14, .11), arm("a2", .61, .73, .56, .12, A_),
            dou("d2", .30, .855, .15, .14), dou("d3", .60, .855, .15, .14), arm("a0", .29, .41, .18, .11, W3)]
    body = [grp("turn", [grp("wx", wing), grp("wz", wing, rotate=[0, -90, 0])], rotate=[0, -45, 0]),
            grp("postg", [bx("post", -.085, .085, .30, 1.19, -.085, .085, W1, .08), bx("cap", -.105, .105, 1.17, 1.21, -.105, .105, W3, .1)], rotate=[0, -45, 0])]
    bud = [lathe("bud", [0, .14, 0], [[0, -.14], [.05, -.13], [.11, -.09], [.135, -.03], [.13, .03], [.10, .09], [.07, .12], [0, .13]], W2),
           grp("ribs", [ball("cut", [0, 0, 0], [.03, .3, .03], W3)], at=[0, .12, 0], repeat=rad(12, .138), mode="sub"),
           cyl("c1", [0, .272, 0], .105, .035, W3, round=.5), cyl("neck", [0, .295, 0], .065, .05, W1), cyl("c2", [0, .325, 0], .12, .04, W2, round=.5)]
    about = ("Mass: a corner bracket: two arms at right angles, each two beams over stepped curved bracket arms and bearing blocks that gather on a square hanging post. The post ends below in rings and a ribbed lotus bud.")
    return about, tags("bracket", ["hanging post", "lotus post", "corner bracket", "dougong", "eave bracket"], "wall", {"Wood": M("lumber", finish=["carved"])}, setting=["temple", "home"]), [L("Wood", body+bud, .65)]

@design(CH+"brackets/bracket_carved")
def bracket_carved():
    W1, W2, W3 = TIMB, "#8a5c3e", "#5c3a28"
    frame = [bx("back", -.42, -.31, 0, 1.0, -.075, .075, W1, .06), bx("beam", -.42, .42, .87, 1.0, -.07, .07, W1, .05),
             bx("cap", -.43, .44, .965, 1.01, -.085, .085, W2, .1),
             grp("nose", [bx("n", .28, .47, .80, .975, -.065, .065, W1, .08), cyl("c", [.47, .80, 0], .085, .3, W1, axis="z", mode="sub"), cyl("c2", [.28, .80, 0], .05, .3, W1, axis="z", mode="sub")])]
    for s in (1, -1):
        frame += [n2.sm(f"end{s}", [(.12, .92, s*.072, .012), (.19, .945, s*.072, .012), (.27, .93, s*.072, .012), (.285, .90, s*.072, .012), (.25, .895, s*.072, .012)], W2),
                  n2.sm(f"end2{s}", [(.20, .895, s*.072, .012), (.13, .895, s*.072, .012)], W2),
                  cyl(f"rosette{s}", [.37, .915, s*.066], .042, .02, W2, axis="z", round=.3), ball(f"boss{s}", [.37, .915, s*.078], [.03, .03, .022], "#a2714d")]
    # stepped outer edge of the pierced panel
    steps = [(.27, .87), (.245, .77), (.14, .74), (.115, .64), (.01, .61), (-.015, .51), (-.11, .47), (-.13, .36), (-.21, .32), (-.23, .19), (-.31, .14)]
    k = []
    for i in range(len(steps)-1):
        (xa, ya), (xb, yb) = steps[i], steps[i+1]
        mx, my = (xa+xb)/2+.018, (ya+yb)/2-.018
        k.append(n2.sm(f"edge{i}", [(xa, ya, 0, .024), (mx, my, 0, .027), (xb, yb, 0, .024)], W2))
    def scroll(n, cx, cy, r, a0, turns, hand, rr=.022):
        pts = []; m = int(14*turns)
        for j in range(m+1):
            t = j/m; an = a0+hand*360*turns*t; q = r*(1-.68*t)
            pts.append((cx+q*cos(an), cy+q*sin(an), 0, rr*(1-.25*t)))
        return [n2.sm(n, pts, W2), ball(n+"eye", R([pts[-1][0], pts[-1][1], 0]), [.055, .055, .075], "#96663f")]
    k += scroll("s0", -.17, .72, .125, 180, 1.45, -1, .027)+scroll("s1", .055, .775, .08, 200, 1.35, 1)+scroll("s2", -.195, .50, .095, 90, 1.4, 1)+scroll("s3", -.055, .605, .065, 0, 1.3, -1, .02)+scroll("s4", -.25, .29, .058, 90, 1.25, -1, .019)
    for i, pts in enumerate((((-.31, .72), (-.29, .72)), ((-.17, .845), (-.17, .875)), ((.055, .855), (.06, .875)), ((.13, .775), (.25, .77)), ((-.075, .69), (.0, .72)), ((-.31, .53), (-.27, .50)), ((-.18, .60), (-.11, .61)),
                             ((-.11, .55), (.0, .60)), ((-.14, .47), (-.11, .47)), ((-.21, .40), (-.23, .34)), ((-.31, .27), (-.29, .29)), ((-.25, .235), (-.23, .19)), ((-.06, .80), (-.02, .78)), ((-.29, .84), (-.25, .815)))):
        k.append(n2.sm(f"link{i}", [(pts[0][0], pts[0][1], 0, .022), (pts[1][0], pts[1][1], 0, .022)], W2))
    panel = grp("panel", k)
    about = ("Mass: a corner brace: an upright strip and a top beam with a carved nose, meeting at a right angle. Between them a pierced panel of cloud scrolls joined to each other and to the frame, its outer edge stepped down to the foot.")
    return about, tags("bracket", ["corner brace", "queti", "carved bracket", "scroll bracket", "beam brace"], "wall", {"Wood": M("lumber", finish=["carved"])}, setting=["temple", "home"]), [L("Wood", frame+[panel, floor(W1)], .65)]

BLUE = "#2f5f88"
@design(CH+"beams/beam_painted_chinese")
def beam_painted_chinese():
    H, D, h = .40, .28, .20
    core = [bx("core", -1.5, 1.5, 0, H, -D/2, D/2, LAC, .05)]
    def P(n, u, c):   # everything from the left end to a chevron tip at x = u
        s = h*math.sqrt(2)
        return grp(n, [bx("flat", -1.7, u-h, -.2, H+.2, -.5, .5, c), box("tip", [r4(u-h), h, 0], R([s, s, 1.0]), c, rotate=[0, 0, 45])])
    def band(n, u0, u1, c):
        a = P("a", u1, c); k = [a]
        if u0 is not None:
            q = P("b", u0, c); q["mode"] = "sub"; k.append(q)
        g = grp(n, k)
        return g
    def colour(n, bands, c, grow):
        k = grp("bands", [band(f"b{i}", a, b, c) for i, (a, b) in enumerate(bands)])
        one = grp("end", [k, bx("skin", -1.5, 1.5, -grow, H+grow, -D/2-grow, D/2+grow, c, mode="intersect")])
        return grp(n, [one, grp("other", [one], rotate=[0, 180, 0])])
    green = colour("g", [(None, -1.38), (-1.02, -.91), (-.70, -.60)], GRN, .012)
    blue = colour("bl", [(-1.34, -1.20), (-.87, -.74)], BLUE, .012)
    gold = colour("go", [(-1.38, -1.34), (-1.20, -1.17), (-1.05, -1.02), (-.91, -.87), (-.74, -.70), (-.60, -.565)], "#d0a843", .017)
    # flower medallions in the middle of the blue field and gold rails along the edges
    fl = []
    for s in (1, -1):
        fl.append(grp(f"fl{s}", [cyl("c", [0, 0, 0], .028, .03, "#d0a843", axis="z", round=.3), ball("p", [0, 0, 0], [.045, .045, .028], "#d0a843", repeat=rad(6, .058, "z"))], at=[-1.215+.0-.0, h, s*(D/2+.012)]))
    flowers = grp("flowers", fl)
    fl2 = []
    for x in (-1.22, 1.22):
        for s in (1, -1):
            fl2.append(grp(f"f{x}{s}", [cyl("c", [0, 0, 0], .03, .032, "#d0a843", axis="z", round=.3), ball("p", [0, 0, 0], [.044, .044, .03], "#d0a843", repeat=rad(6, .056, "z"))], at=[x*1.0+(-.02 if x < 0 else .02), h, s*(D/2+.012)]))
    rails = [bx(f"rail{y}{s}", -1.5, 1.5, y, y+.022, s*(D/2)-.012, s*(D/2)+.02, "#d0a843", .1) for y in (.028, H-.05) for s in (1, -1)]
    about = ("Mass: a squared beam 3 m long, flat ends. Painted in crisp raised bands: at each end chevrons of green and blue parted by gold lines, pointing to a plain red middle, gold flowers in the end fields and a gold line along top and bottom of each face.")
    return about, tags("beam", ["painted beam", "temple beam", "red beam", "lintel beam", "chinese beam"], "surface", {"Wood": M("lumber", finish=["lacquered"]), "Paint_green": M("lumber", finish=["painted"]), "Paint_blue": M("lumber", finish=["painted"]), "Gilt": M("gold")}, setting=["temple"]), \
        [L("Wood", core, .35), L("Paint_green", [green], .5), L("Paint_blue", [blue], .5), L("Gilt", [gold, grp("fl", fl2), grp("rails", rails)], .3, .8)]

# ================================================================ PART 2: carved wood and lattices
WF, WL_, WD = "#7a4c34", "#93603f", "#5e3b29"   # frame, lattice bars, recess
PAPER = "#e5dcc4"
def bar(n, x0, y0, x1, y1, w=.032, d=.06, z=0, c=WL_, ext=.5):
    """A straight lattice bar in the xy plane from point to point, lengthened by ext*w at both ends."""
    l_ = math.hypot(x1-x0, y1-y0)+2*ext*w; a = math.degrees(math.atan2(y1-y0, x1-x0))
    k = {"rotate": [0, 0, r4(a)]} if abs(a % 90) > .01 else {}
    if not k and abs(a % 180) > 45: return box(n, R([(x0+x1)/2, (y0+y1)/2, z]), R([w, l_, d]), c)
    return box(n, R([(x0+x1)/2, (y0+y1)/2, z]), R([l_, w, d]), c, **k)
def rect_ring(n, x0, x1, y0, y1, w, d, z=0, c=WF, rd=.04):
    return grp(n, [bx("o", x0, x1, y0, y1, z-d/2, z+d/2, c, rd), bx("i", x0+w, x1-w, y0+w, y1-w, z-d, z+d, c, mode="sub")])
def fret(n, x0, x1, y0, y1, px=.2, py=.12, w=.028, d=.05, z=0, c=WL_):
    """Fret lattice: rails at pitch py, staggered short stiles between them, inner returns that turn each cell into a key."""
    nx, ny = max(1, round((x1-x0)/px)), max(2, round((y1-y0)/py)); px, py = (x1-x0)/nx, (y1-y0)/ny; k = []
    for j in range(1, ny): 
        k.append(bar(f"h{j}", x0, y0+j*py, x1, y0+j*py, w, d, z, c, 0))
    for j in range(ny):
        ya, yb = y0+j*py, y0+(j+1)*py
        for i in range(nx+1):
            x = x0+px*i+(px*.5 if j % 2 else 0)
            if x0+.04 < x < x1-.04: k.append(bar(f"v{j}_{i}", x, ya, x, yb, w, d, z, c, 0))
        for i in range(nx):
            x = x0+px*(i+.5)+(px*.5 if j % 2 else 0)
            if x0+.04 < x < x1-.04 and (i+j) % 2 == 0: k.append(bar(f"k{j}_{i}", x, ya if j % 2 else ya+py*.5, x, ya+py*.5 if j % 2 else yb, w, d, z, c, 0))
    return grp(n, k)
def curl(n, cx, cy, r, a0, turns, hand, rr, z=0, c=WL_):
    pts = []; m = int(12*turns)
    for j in range(m+1):
        t = j/m; an = a0+hand*360*turns*t; q = r*(1-.66*t)
        pts.append((cx+q*cos(an), cy+q*sin(an), z, rr*(1-.2*t)))
    return n2.sm(n, pts, c)
def sc(n, pts, rr, z=0, c=WL_): return n2.sm(n, [(x, y, z, rr) for x, y in pts], c)

def brace(n, x, y, z, s=1.0, c=WL_):
    """Small pierced corner brace with its corner at (x, y), reaching +x and down."""
    k = [bar("u", 0, -.015, .42, -.015, .03, .06, c=c, ext=0), bar("s", .015, 0, .015, -.30, .03, .06, c=c, ext=0),
         curl("c0", .105, -.105, .082, 180, 1.35, -1, .02, c=c), curl("c1", .255, -.07, .055, 200, 1.25, 1, .018, c=c), curl("c2", .07, -.225, .055, 90, 1.25, 1, .018, c=c),
         sc("e", [(.42, -.02), (.36, -.075), (.30, -.085), (.25, -.13), (.18, -.14), (.165, -.20), (.11, -.215), (.085, -.29), (.02, -.31)], .019, c=c),
         sc("l0", [(.19, -.10), (.20, -.02)], .016, c=c), sc("l1", [(.10, -.19), (.02, -.17)], .016, c=c)]
    return grp(n, k, at=R([x, y, z]), size=s) if s != 1 else grp(n, k, at=R([x, y, z]))

@design(CH+"beams/valance_carved")
def valance_carved():
    Y1, Y0 = .80, .42
    frame = [bx("top", -1.5, 1.5, Y1, .94, -.08, .08, WF, .08), bx("rail", -1.38, 1.38, Y0-.08, Y0+.01, -.06, .06, WF, .08)]
    for x in (-1.42, 1.42):
        frame += [bx(f"post{x}", x-.075, x+.075, .10, Y1+.02, -.075, .075, WF, .08), bx(f"neck{x}", x-.05, x+.05, .06, .11, -.05, .05, WD), bx(f"foot{x}", x-.07, x+.07, -.0, .075, -.07, .07, WF, .15)]
    for x in (-.45, .45): frame.append(bx(f"mull{x}", x-.045, x+.045, Y0, Y1+.02, -.055, .055, WF, .08))
    panels = []
    for i, (x0, x1) in enumerate(((-1.345, -.495), (-.405, .405), (.495, 1.345))):
        cx, cy, hx, hy = (x0+x1)/2, (Y0+Y1)/2+.005, (x1-x0)/2, (Y1-Y0)/2
        q = [rect_ring("lip", -hx-.005, hx+.005, -hy-.005, hy+.005, .034, .07, c=WD),
             grp("quad", [curl("a", .13, .085, .085, 180, 1.3, -1, .017), curl("b", .29, .075, .075, 0, 1.3, 1, .017), sc("s", [(.04, .0), (.10, .02), (.19, .08), (.27, .0), (hx-.02, .0)], .016),
                          sc("t", [(.20, .09), (.21, hy-.02)], .015), sc("u", [(.34, .09), (hx-.02, .12)], .015), ball("p", [.035, .045, 0], [.06, .075, .055], WL_), sc("m", [(0, .05), (0, hy-.02)], .015)], mirror="xy")]
        panels.append(grp(f"panel{i}", q, at=R([cx, cy, 0])))
    br = [brace("bl", -1.36, Y0-.07, 0), grp("br", [brace("b", -1.36, Y0-.07, 0)], rotate=[0, 180, 0])]
    about = ("Mass: a hanging valance 3 m wide between two short posts with turned feet. A top beam and a rail frame three pierced panels of mirrored cloud scrolls; below the rail a scrolled corner brace at each post.")
    return about, tags("valance", ["carved valance", "wooden frieze", "hanging screen", "beam decoration", "carved lintel"], "wall", {"Wood": M("lumber", finish=["carved"])}, setting=["temple", "home"]), [L("Wood", frame+panels+br, .6)]

@design(CH+"orders/column_bronze_shoe")
def column_bronze_shoe():
    BZ, BZD, BZL = "#8a6d3a", "#66512c", "#a88a4c"
    r = .21
    shoe = [lathe("base", [0, .11, 0], [[.33, -.11], [.365, -.085], [.37, -.05], [.345, -.01], [.29, .025], [.255, .05], [.25, .075], [.27, .095], [.245, .11]], BZ),
            grp("sleeve", [cyl("o", [0, .52, 0], .237, .66, BZ, round=.01), cyl("i", [0, .52, 0], .19, .8, BZD, mode="sub"),
                           grp("scallop", [ball("c", [0, 0, .235], [.175, .25, .14], BZD)], at=[0, .87, 0], repeat=rad(8, 0), mode="sub")])]
    edge = []
    for i in range(8):
        a0 = 45*i
        pts = [(.24*sin(a0+t), y, .24*cos(a0+t), .017) for t, y in ((-22.5, .845), (-19, .775), (-11, .742), (0, .73), (11, .742), (19, .775), (22.5, .845))]
        edge.append(n2.sm(f"edge{i}", pts, BZL))
    edge += [cyl("band", [0, .225, 0], .255, .045, BZL, round=.5), cyl("foot_rim", [0, .03, 0], .372, .05, BZL, round=.5)]
    ht = 3.4-.19
    wood = [lathe("shaft", [0, .19+ht/2, 0], [[r, -ht/2], [r*1.01, -ht*.2], [r*.97, ht*.15], [r*.90, ht/2]], TIMB),
            grp("checks", [box("c", [0, 0, .21], [.012, 1.3, .03], "#4f3223")], at=[0, 2.4, 0], rotate=[0, 24, 0], mode="sub"),
            grp("checks2", [box("c", [0, 0, .212], [.01, .8, .03], "#4f3223")], at=[0, 1.7, 0], rotate=[0, 160, 0], mode="sub")]
    about = ("Mass: a 3.4 m round timber column, tapering a little, standing in a bronze shoe: a swelling moulded foot ring and a sleeve whose top edge is cut in eight lotus points with a raised rim. Centred on the axis.")
    return about, tags("column", ["timber column", "bronze footed column", "wooden pillar", "temple column", "post"], "ground", {"Wood": M("lumber"), "Bronze": M("bronze")}, setting=["temple", "town"]), [L("Wood", wood, .65), L("Bronze", shoe+edge, .35, .8)]

@design(CH+"orders/pedestal_sumeru")
def pedestal_sumeru():
    C, D, Lt = MARBLE, "#b0aca2", "#e2dfd7"
    body = [bx("plinth", -.40, .40, 0, .16, -.40, .40, C, .03), bx("step", -.375, .375, .15, .19, -.375, .375, D),
            bx("lotus_core", -.34, .34, .18, .31, -.34, .34, D, .2), bx("ledge", -.33, .33, .30, .345, -.33, .33, C, .1),
            bx("waist", -.275, .275, .33, .70, -.275, .275, C, .02), bx("ledge2", -.31, .31, .69, .73, -.31, .31, C, .1),
            bx("cornice", -.355, .355, .725, .84, -.355, .355, C, .03), bx("top", -.41, .41, .835, 1.0, -.41, .41, C, .05)]
    for f in range(4):
        z = .40
        k = [bx("notch", -.20, .20, -.05, .045, z-.05, z+.1, D, .2, mode="sub")]
        cut = grp(f"cut{f}", k+[bx("panel", -.22, .22, .385, .655, .255, .4, D, mode="sub")], rotate=[0, 90*f, 0], mode="sub")
        body.append(cut)
        face = [rect_ring("frame", -.235, .235, .37, .67, .022, .03, .268, Lt),
                grp("scr", [curl("a", .085, .565, .06, 180, 1.35, -1, .016, .270, Lt), curl("b", .095, .46, .055, 150, 1.3, 1, .016, .270, Lt),
                            sc("s", [(.018, .40), (.025, .50), (.022, .57), (.05, .62), (.13, .625), (.17, .59)], .014, .270, Lt), sc("t", [(.025, .50), (.10, .515), (.175, .49), (.165, .43), (.13, .42)], .013, .270, Lt)], mirror="x"),
                ball("bud", [0, .625, .270], [.05, .07, .03], Lt),
                grp("petals", [ball("rim", [0, 0, 0], [.125, .15, .07], Lt), ball("groove", [0, .008, .037], [.085, .11, .03], D, mode="sub"), ball("heart", [0, .004, .018], [.055, .085, .04], Lt)],
                    at=[0, .247, .342], rotate=[-22, 0, 0], repeat=lin(5, 1, 1, .142, 0, 0)),
                grp("fret", [rect_ring("o", -.036, .036, -.033, .033, .015, .022, 0, Lt, 0), bx("tick", -.008, .03, -.008, .008, -.011, .011, Lt)], at=[0, .782, .357], repeat=lin(7, 1, 1, .0933, 0, 0)),
                bx("rail_lo", -.355, .355, .728, .742, .35, .366, Lt), bx("rail_hi", -.355, .355, .822, .836, .35, .366, Lt)]
        body.append(grp(f"face{f}", face, rotate=[0, 90*f, 0]))
    body.append(floor(C, 2))
    about = ("Mass: a square sumeru pedestal 1 m high: a footed plinth, a row of lotus petals on each side, a narrow waist with a framed scroll panel on each face, a key-fret cornice and a broad flat top slab.")
    return about, tags("pedestal", ["sumeru pedestal", "lotus pedestal", "carved plinth", "statue base", "stone stand"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["temple"]), [L("Marble", body, .45)]

def square_frame(w, h, f=.09, d=.46):
    """Deep window frame standing on y = 0 with a beaded inner lip: returns shapes."""
    return [rect_ring("frame", -w/2, w/2, 0, h, f, d, c=WF, rd=.06), rect_ring("lip_f", -w/2+f-.02, w/2-f+.02, f-.02, h-f+.02, .035, .03, d/2-.035, WD, .2), floor(WF)]
def wtags(is_, aka, layers, cut, **k): return tags(is_, aka, "opening", layers, cut=cut, setting=["home", "temple"], **k)

@design(CH+"windows/window_lattice_double")
def window_lattice_double():
    frame = square_frame(1.42, 1.42)
    layers = {}
    for side, s in (("left", -1), ("right", 1)):
        x0, x1 = (-.625, -.004) if s < 0 else (.004, .625); cx = (x0+x1)/2; y0, y1 = .085, 1.335; ym = (y0+y1)/2
        k = [rect_ring("stile", x0, x1, y0, y1, .048, .08, c=WF)]
        for j, (a, b) in enumerate(((y0+.048, ym-.04), (ym+.04, y1-.048))):
            cy = (a+b)/2; rx, ry = .15, .17
            k.append(rect_ring(f"sq{j}", cx-rx, cx+rx, cy-ry, cy+ry, .034, .055, c=WL_, rd=0))
            for t in (-1, 1):
                k += [bar(f"vt{j}{t}", cx+t*.085, cy+ry-.02, cx+t*.085, b, .028), bar(f"vb{j}{t}", cx+t*.085, a, cx+t*.085, cy-ry+.02, .028),
                      bar(f"hl{j}{t}", x0+.04, cy+t*.10, cx-rx+.02, cy+t*.10, .028, ext=0), bar(f"hr{j}{t}", cx+rx-.02, cy+t*.10, x1-.04, cy+t*.10, .028, ext=0)]
            k += [bar(f"ct{j}", x0+.04, b-.075, x1-.04, b-.075, .028, ext=0), bar(f"cb{j}", x0+.04, a+.075, x1-.04, a+.075, .028, ext=0)]
        k.append(bx("mid", x0+.02, x1-.02, ym-.042, ym+.042, -.035, .035, WF, .08) if False else bar("midbar", x0+.03, ym, x1-.03, ym, .03, ext=0))
        k += [bar("mt", cx, ym-.04, cx, ym+.04, .03)]
        layers[f"Wood_{side}"] = k
        layers[f"Paper_{side}"] = [bx("paper", x0+.02, x1-.02, y0+.02, y1-.02, -.034, -.022, PAPER)]
    about = ("Mass: a deep square timber frame with two casement leaves, each with two square medallions tied to its stiles and rails by straight bars, paper behind the lattice.")
    parts = {"left": {"layers": ["Wood_left", "Paper_left"], "joint": "hinge", "pivot": [-.625, .71, 0], "axis": [0, 1, 0]}, "right": {"layers": ["Wood_right", "Paper_right"], "joint": "hinge", "pivot": [.625, .71, 0], "axis": [0, 1, 0]}}
    mats = {"Wood": M("lumber")}; mats.update({k: M("paper" if k.startswith("Paper") else "lumber") for k in layers})
    return about, wtags("window", ["lattice window", "paper window", "casement window", "double window", "wooden window"], mats, {"shape": "rect", "at": [0, .06, 0], "size": [1.30, 1.30]}, parts=parts), \
        [L("Wood", frame, .6)]+[L(n, v, .9 if n.startswith("Paper") else .6) for n, v in layers.items()]

@design(CH+"windows/panel_lattice_coins")
def panel_lattice_coins():
    frame = square_frame(1.42, 1.42)
    n, a = 6, .08; p = (1.42-2*a)/n
    def holes(nm, m, offs, r): return [grp(f"{nm}{i}", [cyl("h", [0, 0, 0], r, .4, WL_, axis="z")], at=R([x, .71+y, 0]), repeat=lin(m, m, 1, p, p, 0), mode="sub") for i, (x, y) in enumerate(offs)]
    e, f = .046, .025
    half = grp("lat", [bx("slab", -.64, .64, .07, 1.35, -.032, .032, WL_), *holes("q", n, ((e, 0), (-e, 0), (0, e), (0, -e)), .037), grp("mid", [box("m", [0, 0, 0], [.088, .088, .4], WL_)], at=[0, .71, 0], repeat=lin(n, n, 1, p, p, 0), mode="sub"), grp("corners", [box("d", [0, 0, 0], [.092, .092, .4], WL_, rotate=[0, 0, 45])], at=[0, .71, 0], repeat=lin(n-1, n-1, 1, p, p, 0), mode="sub")])
    about = ("Mass: a deep square timber frame filled with a pierced coin lattice: rows of four-lobed openings with a small diamond opening at every corner between them.")
    return about, wtags("window", ["coin lattice", "lattice panel", "lattice window", "ring lattice", "coin window"], {"Wood": M("lumber"), "Wood_lattice": M("lumber")}, {"shape": "rect", "at": [0, .06, 0], "size": [1.30, 1.30]}), \
        [L("Wood", frame, .6), L("Wood_lattice", [half], .6)]

@design(CH+"windows/window_round_lattice")
def window_round_lattice():
    cy = .71
    frame = [grp("rim", [cyl("o", [0, cy, 0], .71, .46, WF, axis="z", round=.04), cyl("i", [0, cy, 0], .605, .7, WF, axis="z", mode="sub")]),
             grp("lip", [cyl("o", [0, cy, .195], .63, .03, WD, axis="z"), cyl("i", [0, cy, .195], .59, .2, WD, axis="z", mode="sub")])]
    a = .15
    k = []
    for t in (-a, a):
        k += [bar(f"v{t}", t, -.62, t, .62, .036, ext=0), bar(f"h{t}", -.62, t, .62, t, .036, ext=0)]
    k += [box("hole", [0, 0, 0], [2*a-.02, 2*a-.02, .4], WL_, mode="sub"), rect_ring("sq", -a-.018, a+.018, -a-.018, a+.018, .036, .07, c=WL_, rd=0)]
    for f in range(4):
        arm = [bar("mid", 0, a, 0, .62, .03, ext=0), bar("r1", -a, .35, a, .35, .03, ext=0), bar("r2", -a, .49, a, .49, .03, ext=0)]
        k.append(grp(f"arm{f}", arm, rotate=[0, 0, 90*f]))
    quad = [bar("qv", .26, a, .26, .26, .032), bar("qh", a, .26, .26, .26, .032), sc("arc", [(.465*cos(t), .465*sin(t)) for t in (18, 27, 36, 45, 54, 63, 72)], .019),
            bar("d", .26, .26, .46, .46, .032)]
    for f in range(4): k.append(grp(f"quad{f}", quad, rotate=[0, 0, 90*f]))
    lat = grp("lat", [grp("bars", k), cyl("clip", [0, 0, 0], .62, .3, WL_, axis="z", mode="intersect")], at=[0, cy, 0])
    about = ("Mass: a deep round timber rim. Lattice: a square eye in the middle, paired bars running out of it to the rim as a ladder in each direction, stepped bars and a diagonal in each quarter.")
    return about, wtags("window", ["round window", "moon window", "circular lattice", "lattice window", "porthole window"], {"Wood": M("lumber"), "Wood_lattice": M("lumber")}, {"shape": "circle", "at": [0, .055, 0], "size": [1.31, 1.31]}), \
        [L("Wood", frame, .6), L("Wood_lattice", [lat], .6)]

def octa(n, a, d, c, **k):
    """Regular octagon prism facing +z, half width a."""
    return grp(n, [box("sq", [0, 0, 0], [2*a, 2*a, d], c), box("di", [0, 0, 0], [2*a, 2*a, d+.2], c, rotate=[0, 0, 45], mode="intersect")], **k)
def octa_ring(n, a, w, d, c, z=0, **k): return grp(n, [octa("o", a, d, c), octa("i", a-w, d+.5, c, mode="sub")], at=[0, 0, z], **k)

@design(CH+"windows/window_octagon_lattice")
def window_octagon_lattice():
    cy = .70
    frame = [grp("rim", [octa_ring("ring", .70, .095, .46, WF), octa_ring("lip", .625, .035, .03, WD, .195)], at=[0, cy, 0])]
    k = [octa_ring("eye", .25, .036, .07, WL_)]
    e = .25*math.tan(math.radians(22.5))
    for f in range(4):
        arm = [bar(f"v{x}", x, .235, x, .61, .03, ext=0) for x in (-.20, -.068, .068, .20)]
        arm += [bar(f"h{y}", -.20, y, .20, y, .03) for y in (.34, .47)]
        arm += [bar("d0", .20, .34, .34, .20, .034), bar("d1", .20, .47, .47, .20, .034), bar("t", .265, .265, .41, .41, .034, ext=.8)]
        k.append(grp(f"arm{f}", arm, rotate=[0, 0, 90*f]))
    lat = grp("lat", [grp("bars", k), octa("clip", .615, .3, WL_, mode="intersect")], at=[0, cy, 0])
    about = ("Mass: a deep eight-sided timber rim. Lattice: an eight-sided eye in the middle, a square grid running out from it in four directions, slanted bars joining the grids across the corners.")
    return about, wtags("window", ["octagon window", "eight sided window", "bagua window", "lattice window", "octagonal lattice"], {"Wood": M("lumber"), "Wood_lattice": M("lumber")}, {"shape": "circle", "at": [0, .05, 0], "size": [1.30, 1.30]}), \
        [L("Wood", frame, .6), L("Wood_lattice", [lat], .6)]

def carved_panel(n, x0, x1, y0, y1, z, d=.04, flip=False):
    """Sunk board with a frame and a deep mirrored scroll relief on both faces."""
    cx, cy, hx, hy = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; k = [bx("board", -hx, hx, -hy, hy, -d/2, d/2, WD)]
    r = min(hy*.55, hx*.28)
    for s in (1, -1):
        zz = s*(d/2+.004)
        k.append(grp(f"rel{s}", [grp("q", [curl("a", hx*.36, hy*.06, r, 180, 1.35, -1, .014, zz), curl("b", hx*.72, -hy*.08, r*.75, 0, 1.25, 1, .012, zz),
                                           sc("s", [(0, -hy*.45), (hx*.18, -hy*.55), (hx*.45, -hy*.62), (hx*.66, -hy*.3), (hx*.86, hy*.45)], .012, zz)], mirror="x"),
                                 ball("boss", [0, 0, zz], [r*.8, r*1.1, .03], WL_)]))
    return grp(n, k, at=R([cx, cy, z]))

@design(CH+"interior/partition_lattice")
def partition_lattice():
    frame, lat = [], []
    for x in (-1.45, -.78, .78, 1.45):
        frame.append(bx(f"post{x}", x-.055, x+.055, 0, 3.2, -.07, .07, WF, .08))
    frame += [bx("top", -1.505, 1.505, 3.10, 3.22, -.085, .085, WF, .08), bx("head", -1.45, 1.45, 2.66, 2.76, -.07, .07, WF, .08)]
    for x in (-.45, .45): frame.append(bx(f"mull{x}", x-.04, x+.04, 2.72, 3.14, -.055, .055, WF, .08))
    for i, (a, b) in enumerate(((-1.40, -.49), (-.41, .41), (.49, 1.40))):
        frame.append(rect_ring(f"tr{i}", a-.01, b+.01, 2.75, 3.11, .035, .08, c=WD, rd=0))
        lat.append(fret(f"tf{i}", a+.01, b-.01, 2.77, 3.09, .19, .105))
    for s in (-1, 1):
        a, b = sorted((s*.835, s*1.395))
        frame += [bx(f"{n}{s}", a-.02, b+.02, y0, y1, -.06, .06, WF, .08) for n, y0, y1 in (("sill", .06, .15), ("r1", .72, .80), ("r2", .93, 1.02))]
        frame += [carved_panel(f"skirt{s}", a, b, .14, .73, 0), carved_panel(f"waist{s}", a, b, .79, .94, 0), rect_ring(f"sring{s}", a+.05, b-.05, .19, .68, .025, .09, c=WF, rd=0),
                  rect_ring(f"wing{s}", a-.01, b+.01, 1.01, 2.67, .035, .08, c=WD, rd=0)]
        lat.append(fret(f"side{s}", a+.012, b-.012, 1.03, 2.65, .19, .115))
        frame.append(bx(f"foot{s}", *sorted((s*.70, s*1.52)), 0, .075, -.13, .13, WF, .2))
    lat.append(fret("hang", -.72, .72, 2.36, 2.66, .2, .10))
    frame.append(bx("hangrail", -.73, .73, 2.32, 2.37, -.045, .045, WF, .05))
    lat += [brace("bl", -.73, 2.33, 0), grp("br", [brace("b", -.73, 2.33, 0)], rotate=[0, 180, 0])]
    about = ("Mass: a timber room divider 3 m wide with an open doorway in the middle. Three lattice lights across the top, a fret lattice wing on each side over a waist panel and a carved skirting panel, a lattice hanging with scrolled braces over the opening, feet under the wings.")
    return about, tags("partition", ["room divider", "lattice screen", "wooden archway", "carved screen", "moon gate screen"], "ground", {"Wood": M("lumber", finish=["carved"]), "Wood_lattice": M("lumber")}, setting=["home", "temple"]), [L("Wood", frame, .6), L("Wood_lattice", lat, .6)]

@design(CH+"stairs/railing_wood_chinese")
def railing_wood_chinese():
    frame, lat = [], []
    for x in (-1.0, 1.0):
        frame += [bx(f"post{x}", x-.10, x+.10, 0, 1.06, -.085, .085, WF, .06), bx(f"neck{x}", x-.07, x+.07, 1.05, 1.10, -.06, .06, WD), bx(f"cap{x}", x-.095, x+.095, 1.095, 1.24, -.082, .082, WF, .12)]
    frame += [bx("hand", -1.0, 1.0, .92, 1.0, -.06, .06, WF, .15), bx("mid", -1.0, 1.0, .74, .80, -.045, .045, WF, .05), bx("low", -1.0, 1.0, .13, .20, -.05, .05, WF, .05),
              bx("skirt", -.92, .92, .085, .135, -.03, .03, WD, .05)]
    for x in (-.62, 0, .62):
        frame.append(grp(f"block{x}", [curl("a", .045, 0, .045, 180, 1.2, -1, .016), curl("b", -.045, 0, .045, 0, 1.2, 1, .016), bar("u", 0, -.065, 0, .065, .035, .05)], at=[x, .86, 0]))
    def B(n, *p): return bar(n, *p, w=.034, d=.055)
    unit = [B("a", -.29, .66, -.08, .66), B("b", -.08, .66, -.08, .54), B("c", -.08, .54, .12, .54), B("d", .12, .54, .12, .66), B("e", .12, .66, .29, .66),
            B("f", -.29, .54, -.19, .54), B("g", -.19, .54, -.19, .42), B("h", -.19, .42, .03, .42), B("i", .03, .42, .03, .54), B("j", .21, .54, .29, .54), B("k", .21, .54, .21, .30), B("l", .21, .30, .08, .30),
            B("m", -.29, .29, -.08, .29), B("n", -.08, .29, -.08, .42), B("o", -.19, .29, -.19, .19), B("p", .08, .30, .08, .42), B("q", .08, .42, .21, .42), B("r", -.08, .19, -.08, .29), B("s", .03, .19, .03, .30),
            B("t", -.29, .42, -.19, .42), B("u", .21, .42, .29, .42), B("v", .12, .30, .12, .19), B("w", -.19, .66, -.19, .74), B("x", .03, .66, .03, .74), B("y", .21, .66, .21, .74), B("z", -.29, .19, -.29, .74)]
    lat.append(grp("fret", unit, at=[0, 0, 0], repeat=lin(3, 1, 1, .60, 0, 0)))
    lat.append(bar("last", .90, .19, .90, .74, .034, .055))
    all_ = [grp("all", frame), box("ends", [0, .7, 0], [2.0, 1.5, .5], WF, mode="intersect")]
    about = ("Mass: a timber balustrade 2 m long between two half posts with square caps, cut flat at x +-1 so that copies set 2 m apart make whole posts. A handrail, carved spacer blocks over a second rail, and a key-fret lattice down to the bottom rail.")
    return about, tags("railing", ["wooden railing", "balustrade", "lattice fence", "balcony railing", "banister"], "ground", {"Wood": M("lumber"), "Wood_lattice": M("lumber")}, setting=["home", "temple"]), [L("Wood", all_, .6), L("Wood_lattice", lat, .6)]

@design(CH+"doors/door_lattice_chinese")
def door_lattice_chinese():
    W, H = 1.80, 2.62
    frame = [rect_ring("o", -W/2, W/2, -.2, H, .095, .46, c=WF, rd=.04), bx("sill", -W/2+.05, W/2-.05, 0, .05, -.22, .22, WD, .2), floor(WF)]
    layers = {}; Z = .12
    for side, x0, x1 in (("left", -.81, -.004), ("right", .004, .81)):
        cx = (x0+x1)/2; hw = (x1-x0)/2
        k = [rect_ring("edge", x0, x1, .045, 2.53, .065, .085, Z, WF)]
        k += [bx(f"rail{y}", x0+.03, x1-.03, y, y+.065, Z-.04, Z+.04, WF, .06) for y in (.45, .54, 2.13, 2.22)]
        k += [carved_panel("low", x0+.055, x1-.055, .10, .46, Z), carved_panel("top", x0+.055, x1-.055, 2.275, 2.475, Z), carved_panel("waist", x0+.055, x1-.055, .505, .55, Z, .03) if False else bx("waist", x0+.04, x1-.04, .50, .56, Z-.02, Z+.02, WD)]
        a, b = x0+.06, x1-.06
        k.append(rect_ring("lr", a-.008, b+.008, .60, 2.135, .03, .06, Z, WL_, 0))
        bars = []
        for y in (1.00, 1.74):
            rx, ry = .17, .21
            m = [rect_ring("o", cx-rx, cx+rx, y-ry, y+ry, .032, .055, Z, WL_, 0)]
            m += [bx(f"cut{i}{j}", cx+i*rx-.055, cx+i*rx+.055, y+j*ry-.055, y+j*ry+.055, Z-.2, Z+.2, WL_, mode="sub") for i in (-1, 1) for j in (-1, 1)]
            bars.append(grp(f"med{y}", m))
            for i in (-1, 1):
                for j in (-1, 1):
                    px, py = cx+i*(rx-.055), y+j*(ry-.055)
                    bars += [bar(f"n{y}{i}{j}a", px, py, cx+i*rx, py, .03, .055, Z), bar(f"n{y}{i}{j}b", px, py, px, y+j*ry, .03, .055, Z)]
                bars += [bar(f"s{y}{i}", cx+i*(rx-.01), y+i*0, a if i < 0 else b, y, .03, .055, Z, ext=0),
                         bar(f"s2{y}{i}", a if i < 0 else b, y+.12, cx+i*(rx-.01), y+.12, .03, .055, Z, ext=0), bar(f"s3{y}{i}", a if i < 0 else b, y-.12, cx+i*(rx-.01), y-.12, .03, .055, Z, ext=0),
                         bar(f"u{y}{i}", cx+i*.07, y+ry-.01, cx+i*.07, y+.37, .03, .055, Z, ext=0), bar(f"d{y}{i}", cx+i*.07, y-ry+.01, cx+i*.07, y-.37, .03, .055, Z, ext=0)]
        bars += [bar(f"h{y}", a, y, b, y, .03, .055, Z, ext=0) for y in (.71, 1.31, 1.43, 2.03)]
        bars += [bar(f"vv{i}", cx+i*.26, .62, cx+i*.26, 2.12, .03, .055, Z, ext=0) for i in (-1, 1)]
        bars += [bar("mid", cx, 1.31, cx, 1.43, .03, .055, Z)]
        layers[f"Wood_{side}"] = k+bars
    about = ("Mass: a pair of tall lattice doors in a deep timber frame with a low sill. Each leaf: a carved panel at the top and at the foot, a waist rail, and a lattice with two stepped-corner medallions tied to the stiles by straight bars.")
    parts = {"left": {"layers": ["Wood_left"], "joint": "hinge", "pivot": [-.81, 0, Z], "axis": [0, 1, 0]}, "right": {"layers": ["Wood_right"], "joint": "hinge", "pivot": [.81, 0, Z], "axis": [0, 1, 0]}}
    return about, wtags("door", ["lattice door", "double doors", "wooden doors", "temple door", "screen doors"], {"Wood": M("lumber"), "Wood_left": M("lumber", finish=["carved"]), "Wood_right": M("lumber", finish=["carved"])}, {"shape": "rect", "at": [0, 0, 0], "size": [1.70, 2.57]}, parts=parts), \
        [L("Wood", frame, .6)]+[L(n, v, .6) for n, v in layers.items()]

def main(args):
    nf = ROOT / "_scratch/sh24/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t]()
        d = TYPES[t]; cd = ROOT / d / "candidates"; cd.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (cd / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (cd / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{d}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
        nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
