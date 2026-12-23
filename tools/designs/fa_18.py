"""Fantasy batch FA18: stools, coat stand, racks, longcase clock. python tools/designs/fa_18.py [type ...] writes the next free candidate."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, horn, almond
from fantasy_kit import *

def wood(s): return L("Wood", s, .75)
def iron(s): return L("Iron", s, .5, .8)
def brass(s): return L("Brass", s, .4, .9)

def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", .1), **k}

def splayed(n, top, foot, H, parts):
    """A leg standing on y 0 whose axis runs foot (x, z) -> top (x, z) at height H, clipped flat at floor and top. parts(length) -> shapes."""
    dx, dz = foot[0]-top[0], foot[1]-top[1]
    rz = math.degrees(math.atan2(dx, H)); rx = math.degrees(math.atan2(dz, H))
    lean = grp("lean", parts(math.hypot(math.hypot(dx, dz), H)+.06), at=[(top[0]+foot[0])/2, H/2, (top[1]+foot[1])/2], rotate=[-rx, 0, rz])
    return grp(n, [lean, box("floor_cut", [(top[0]+foot[0])/2, H/2, (top[1]+foot[1])/2], [.5, H, .5], OAK, mode="intersect")], mirror="xz")

def tenon(n, at, s, c=OAK_L, **k):
    """Square through-tenon end with its dark wedge, standing 6 mm proud of the face at `at`."""
    return grp(n, [box("socket", [0, -.012, 0], [s*1.28, .028, s*1.28], OAK_D, round=.3), box("end", [0, -.008, 0], [s, .028, s], c, round=.08),
                   box("wedge", [0, .008, 0], [s*.17, .02, s*1.1], OAK_D, mode="sub", rotate=[0, 35, 0])], at=at, **k)

# ---- stools ----
def stool_round():
    H = .56; R = .205
    seat = grp("seat", [cyl("disc", [0, H-.04, 0], R, .08, OAK_L, round=.22),
                        ball("dish", [0, H+1.0-.014, 0], 2.0, OAK, mode="sub"),
                        box("check", [-.19, H, .03], [.1, .07, .009], OAK_D, mode="sub", rotate=[0, 8, 0]),
                        box("chip", [.11, H, .178], [.06, .04, .05], OAK, mode="sub", rotate=[30, 32, 20]),
                        box("chip2", [-.13, H-.08, -.165], [.07, .045, .05], OAK_D, mode="sub", rotate=[35, -38, 10]),
                        cyl("plank_line", [0, H, 1.0-.055], 1.0, .2, OAK_D, mode="seam", blend=.005)])
    top, foot = .108, .178
    legs = splayed("legs", (top, top), (foot, foot), H-.06,
                   lambda l: [lathe("leg", [0, 0, 0], [[.028, -l/2], [.031, -l*.3], [.029, l*.1], [.024, l*.38], [.024, l/2]], OAK)])
    at = lambda y: foot-(foot-top)*y/(H-.06)
    rungs = [rod("rung_fb", [-at(.23), .23, at(.23)], [at(.23), .23, at(.23)], .017, OAK_L, mirror="z"),
             rod("rung_side", [at(.155), .155, -at(.155)], [at(.155), .155, at(.155)], .017, OAK_L, mirror="x")]
    tenons = grp("tenons", [tenon("t", [0, 0, 0], .038, PLANK)], at=[.107, H-.001, .107], mirror="xz")
    return "Round stool: thick disc seat with a worn dish, four turned legs splayed, their wedged tenons through the seat; rungs at two heights. One leg mirrored.", [wood([seat, legs, *rungs, tenons])]

def stool_saddle():
    R = 1.15; y0 = .485
    seat = grp("seat", [box("slab", [0, .47, 0], [.64, .11, .33], OAK_L, round=.07),
                        cyl("saddle", [0, y0+R, 0], R, .6, OAK, axis="z", mode="sub"),
                        cyl("belly", [0, .415-.55, 0], .55, .6, OAK_D, axis="z", mode="sub"),
                        box("plank_joint", [0, .5, .035], [.8, .1, .008], OAK_D, mode="seam", blend=.005),
                        box("check", [-.31, .51, -.07], [.11, .08, .009], OAK_D, mode="sub", rotate=[0, -6, 0]),
                        box("chip", [.31, .535, .16], [.06, .05, .06], OAK, mode="sub", rotate=[30, 40, 15])])
    leg = lambda l: [box("leg", [0, 0, 0], [.07, l, .065], OAK, round=.12)]
    legs = splayed("legs", (.205, .095), (.27, .15), .45, leg)
    xat = lambda y: .27-.065*y/.45
    zat = lambda y: .15-.055*y/.45
    ends = grp("end_rails", [box("rail", [xat(.19), .19, 0], [.045, .07, 2*zat(.19)], OAK_L, round=.1)], mirror="x")
    long = [box("stretcher", [0, .19, 0], [2*xat(.19)+.13, .045, .05], OAK, round=.1),
            grp("pegs", [box("peg", [0, 0, 0], [.022, .1, .022], PLANK, round=.2, rotate=[0, 0, 7])], at=[xat(.19)+.045, .192, 0], mirror="x")]
    a = math.degrees(math.atan(.2/R))
    tenons = grp("tenons", [tenon("t", [0, 0, 0], .042, PLANK, rotate=[0, 0, a])], at=[.208, y0+.2*.2/(2*R), .096], mirror="xz")
    return "Saddle stool: plank seat hollowed along its length by one big cylinder cut (and lightly underneath), four splayed square legs wedged through the seat, end rails, a long stretcher through them locked with pegs.", [wood([seat, legs, ends, *long, tenons])]

# ---- coat stand ----
def coat_stand():
    post = lathe("post", [0, .95, 0], [[.02, -.79], [.045, -.72], [.052, -.62], [.034, -.55], [.036, -.1], [.033, .3], [.03, .66], [.05, .7], [.03, .74], [.032, .8], [.02, .84]], OAK)
    collars = [cyl(f"collar{i}", [0, y, 0], r, .032, OAK_L, round=.6) for i, (y, r) in enumerate([(.36, .066), (.56, .054), (1.56, .048)])]
    finial = lathe("finial", [0, 1.84, 0], [[.025, -.06], [.045, -.025], [.038, .005], [.018, .025], [.028, .042], [0, .07]], OAK_L)
    foot = grp("foot", [horn("leg", [.31, .31, 0], .3, .07, .042, 180, 270, .05, OAK),
                        lathe("toe", [.32, .025, 0], [[.036, -.025], [.042, -.005], [.028, .018], [0, .027]], OAK_L)])
    hook = grp("hook", [horn("arm", [.165, 1.73, 0], .18, .05, .036, 180, 325, .042, OAK),
                        ball("tip", [.296, 1.645, 0], .072, BRASS),
                        horn("curl", [.092, 1.775, 0], .08, .028, .028, 15, 190, .04, OAK_L),
                        horn("low", [.08, 1.50, 0], .09, .036, .032, 180, 335, .04, OAK),
                        ball("low_tip", [.147, 1.475, 0], .056, BRASS)])
    brace = grp("brace", [rod("strut", [.02, .56, 0], [.185, .815, 0], .019, OAK)])
    four = lambda n, k: grp(n+"_turn", [grp(n+"s", [k], repeat=rad(4, 0))], rotate=[0, 20, 0])
    hoop = grp("hoop", [cyl("o", [0, .82, 0], .21, .036, OAK_L, round=.3), cyl("i", [0, .82, 0], .172, .1, OAK_L, mode="sub")])
    return "Coat stand: turned post with collars and finial, four scrolled hooks over four small ones, an umbrella hoop on four struts, four curved feet with turned toes.", [
        wood([post, *collars, finial, four("foot", foot), four("hook", hook), four("brace", brace), hoop])]

# ---- standing rack ----
def rack_empty():
    X = .62; H = 1.34
    post = [box("post", [0, H/2+.03, 0], [.09, H-.06, .09], OAK, round=.06),
            box("cap", [0, H+.015, 0], [.09, .05, .09], OAK_L, cone=.5),
            box("sledge", [0, .045, 0], [.11, .09, .62], OAK_D, round=.08),
            box("relief", [0, 0, 0], [.2, .06, .34], OAK_D, mode="sub", round=.3),
            grp("braces", [rod("brace", [0, .075, .255], [0, .43, .03], .03, OAK_L)], mirror="z")]
    posts = grp("posts", post, at=[X, 0, 0], mirror="x")
    top = grp("top_rail", [box("board", [0, 1.14, 0], [1.52, .14, .06], OAK_L, round=.06),
                           grp("notch", [cyl("seat", [0, 1.185, 0], .033, .2, OAK_D, axis="z"), box("mouth", [0, 1.225, 0], [.066, .08, .2], OAK_D)], repeat=lin(nx=7, sx=.145), mode="sub"),
                           grp("scallop", [cyl("arc", [0, 1.058, 0], .036, .2, OAK_D, axis="z")], repeat=lin(nx=6, sx=.145), mode="sub"),
                           box("worn", [.77, 1.21, .03], [.05, .05, .05], OAK_D, mode="sub", rotate=[20, 30, 40])])
    low = [box("low_rail", [0, .24, 0], [1.42, .085, .045], OAK, round=.08),
           box("low_board", [0, .085, 0], [2*X, .05, .09], OAK_L, round=.15)]
    pegs = grp("pegs", [rod("peg_top", [0, 1.14, -.072], [0, 1.14, .072], .018, PLANK), rod("peg_low", [0, .24, -.066], [0, .24, .066], .016, PLANK),
                        box("wedge", [.085, .242, 0], [.022, .13, .022], PLANK, round=.2, rotate=[0, 0, -8])], at=[X, 0, 0], mirror="x")
    return "Standing rack: two posts on sledge feet with two braces each, a top rail with seven seats cut in its upper edge and scallops below, two low rails, draw pegs through the joints.", [wood([posts, top, *low, pegs])]

# ---- firewood ----
BARK, BARK_L, PALE, RING = "#47352a", "#57402f", "#c9a46f", "#8a6a44"
def section(form, R, turn):
    """2D cross section (convex polygon, about its centroid) for stacking, and the centroid offset."""
    lo, hi = {"round": (0, 360), "half": (0, 180), "quarter": (0, 90)}[form]
    p = [(.96*R*math.cos(math.radians(a)), .96*R*math.sin(math.radians(a))) for a in range(lo, hi+(0 if hi == 360 else 1), 15)]
    if form == "quarter": p.append((0, 0))
    c = {"round": (0, 0), "half": (0, .42*R), "quarter": (.42*R, .42*R)}[form]
    t = math.radians(turn); co, si = math.cos(t), math.sin(t)
    return [((x-c[0])*co-(y-c[1])*si, (x-c[0])*si+(y-c[1])*co) for x, y in p], c

def sep(a, b):
    """Separation of two convex polygons (negative: they overlap), by their edge normals."""
    best = -9
    for P, Q in ((a, b), (b, a)):
        for (x0, y0), (x1, y1) in zip(P, P[1:]+P[:1]):
            nx, ny = y1-y0, x0-x1; l = math.hypot(nx, ny)
            if l > 1e-9: best = max(best, min(((x-x0)*nx+(y-y0)*ny)/l for x, y in Q))
    return best

def log(n, form, R, c, at, turn, length, bark, yaw=0):
    """Split log along z: faceted bark (its edges are the ridges), pale heart proud on the ends, one split, a ring seam, a drying crack."""
    cx, cy = c
    k = [S("polygon", "bark", [-cx, -cy, 0], [2*R, length, 2*R], bark, points=9, axis="z"),
         S("polygon", "heart", [-cx, -cy, 0], [2*R-.016, length+.008, 2*R-.016], PALE, points=18, axis="z")]
    if form != "round":
        w = .4
        k.append(box("split", [-cx+(w/2 if form == "quarter" else 0), -cy+w/2, 0], [w, w, 1], PALE, mode="intersect"))
    d = {"round": (0, 0), "half": (0, .34*R), "quarter": (.3*R, .3*R)}[form]      # ring centre stays the pith
    k.append(cyl("ring", [-cx, -cy, 0], R*.56, length+.2, RING, axis="z", mode="seam", blend=.004))
    a = {"round": 70, "half": 105, "quarter": 45}[form]
    r0 = R*.62
    k.append(box("crack", [-cx+r0*math.cos(math.radians(a)), -cy+r0*math.sin(math.radians(a)), 0], [R*.55, .0045, length+.1], BARK, mode="sub", rotate=[0, 0, a]))
    g = grp("turn", k, rotate=[0, 0, turn])
    return grp(n, [g], at=list(at), **({"rotate": [0, yaw, 0]} if yaw else {}))

def rack_firewood():
    X, Z = .43, .2
    post = [box("post", [0, .43, 0], [.04, .86, .04], IRON, round=.1),
            box("foot", [0, .014, 0], [.075, .028, .075], IRON, round=.2),
            grp("curl", [cyl("o", [.033, .855, 0], .048, .032, IRON, axis="z"), cyl("i", [.033, .855, 0], .022, .1, IRON, axis="z", mode="sub"),
                         box("open", [.075, .82, 0], [.06, .05, .1], IRON, mode="sub")])]
    frame = [grp("posts", post, at=[X, 0, Z], mirror="xz"),
             grp("end", [box("rail_hi", [0, .65, 0], [.028, .035, 2*Z], IRON), box("rail_mid", [0, .4, 0], [.024, .028, 2*Z], IRON),
                         box("bar", [0, .38, 0], [.028, .56, .028], IRON, round=.2)], at=[X, 0, 0], mirror="x"),
             box("base_rail", [0, .1, Z], [2*X, .045, .032], IRON, mirror="z"),
             grp("grate", [box("cross", [0, .1, 0], [.035, .03, 2*Z], IRON)], repeat=lin(nx=5, sx=.19))]
    r = random.Random(11)
    Rr, Rh, Rq = .062, .073, .122
    rows = [[("half", Rh, 4), ("round", Rr, 0), ("quarter", Rq, 45), ("half", .068, -6), ("quarter", .118, 40)],
            [("quarter", .115, -135), ("half", Rh, 182), ("round", .058, 0), ("quarter", Rq, -40), ("half", .07, 8)],
            [("round", .065, 0), ("quarter", .12, 50), ("half", .07, 175), ("half", .068, -12), ("round", .057, 0)],
            [("half", .066, 6), ("quarter", .112, 38), ("half", .072, -84), ("quarter", .116, -130), ("round", .06, 0)]]
    placed, logs = [], []
    for i, row in enumerate(rows):
        secs = [section(f, R, t) for f, R, t in row]
        wid = [max(x for x, _ in p)-min(x for x, _ in p) for p, _ in secs]
        left = -(sum(wid)+.011*(len(row)-1))/2
        for j, ((f, R, t), (p, c), w) in enumerate(zip(row, secs, wid)):
            loose = i == 3 and j == 4
            x = left-min(q for q, _ in p); left += w+.011
            y = .9
            while True:
                q = [(a+x, b+y) for a, b in p]
                if min(b for _, b in q) <= .12 or any(sep(q, o) < -.004 for o in placed): break
                y -= .001
            placed.append(q)
            logs.append(log(f"log{i}_{j}", f, R, c, [x, y, r.uniform(-.01, .01)], t+(33 if loose else 0), .45+r.uniform(-.02, .02),
                            BARK_L if (i+j) % 3 == 0 else BARK, yaw=17 if loose else 0))
    return "Firewood rack: wrought iron cradle holding four clean rows of split logs (rounds, halves, quarters) with small gaps, faceted dark bark, pale split faces, a growth ring and a drying crack on each end; one log lies loose on top.", [wood(logs), iron(frame)]

# ---- herb rack ----
def rack_herbs():
    X = .66; H = 1.58
    zf = lambda y: .34-.42*y/H          # the front pole's z at height y
    lash = lambda n, at, r=.04: cyl(n, at, r, .06, ROPE, axis="x", round=.4)
    end = grp("end", [rod("front", [0, .012, .34], [0, H, -.08], .028, OAK), rod("back", [.04, .012, -.34], [.04, H, .08], .028, OAK_D),
                      ], at=[X-.02, 0, 0], mirror="x")
    top, mid, low = (1.31, 0), (.82, zf(.82)+.028), (.24, zf(.24))
    zl = zf(.24)
    poles = [rod("top_pole", [-.76, top[0], top[1]], [.76, top[0], top[1]], .025, OAK_L),
             rod("mid_pole", [-.74, mid[0], mid[1]], [.74, mid[0], mid[1]], .024, OAK_L),
             rod("shelf_front", [-.73, .24, zl], [.73, .24, zl], .023, OAK_L), rod("shelf_back", [-.73, .24, -zl], [.73, .24, -zl], .023, OAK_L)]
    ties = grp("lashings", [lash("top", [X, top[0], 0], .046), lash("mid", [X-.02, mid[0], mid[1]-.012]), lash("sf", [X-.02, .24, zl]), lash("sb", [X+.02, .24, -zl])], mirror="x")
    wicker = [grp("warp", [box("stake", [0, .245, 0], [.024, .018, 2*zl], OAK_D)], repeat=lin(nx=9, sx=.14)),
              grp("weft", [box("withy", [0, .258, 0], [1.3, .016, .034], ROPE, round=.4)], repeat=lin(nz=7, sz=2*zl/7.4))]
    G1, G2, G3, DRY, LAV = LEAF, "#7d8c4e", "#4c6436", "#96763c", "#75618a"
    def hang(n, x, pole, drop, parts):
        """Loop round the pole, a string down `drop`, a binding, and the bundle below (its parts in coordinates from the binding)."""
        y, z = pole
        string = [cyl("loop", [0, 0, 0], .036, .022, ROPE, axis="x", round=.4), rod("cord", [0, -.02, 0], [0, -drop, 0], .009, ROPE)]
        return [grp(n+"_string", string, at=[x, y, z]), grp(n+"_tie", [cyl("bind", [0, -.012, 0], .026, .036, ROPE, round=.4)], at=[x, y-drop, z])], grp(n, parts, at=[x, y-drop, z])
    def leaf(n, a, ln, w, c, turn=0, d=.016):
        t = math.radians(a)
        return almond(n, [ln*math.sin(t), -ln*math.cos(t), 0], w, ln, d, c, rotate=[0, turn, a])
    def fan(n, spec, c, c2):
        return [grp(f"{n}{i}", [leaf("l", a, ln, w, c2 if i % 2 else c)], rotate=[0, turn, 0]) for i, (a, ln, w, turn) in enumerate(spec)]
    bay = fan("bay", [(0, .17, .05, 0), (26, .13, .042, 15), (-27, .13, .042, -10), (20, .12, .042, 100), (-22, .14, .045, 80)], G3, G1)
    sage = [ball(f"tuft{i}", [x, y, z], [w, h, w], G2 if i % 2 else G1, blend=.012) for i, (x, y, z, w, h) in enumerate(
        [(0, -.07, 0, .09, .1), (-.045, -.13, .01, .085, .11), (.045, -.14, -.01, .08, .12), (0, -.19, .02, .09, .12), (.01, -.26, 0, .06, .09)])]
    lav = []
    for i, (dx, dz, l) in enumerate([(-.085, .01, .25), (-.04, -.035, .29), (0, .03, .31), (.045, -.01, .28), (.085, .025, .24)]):
        lav += [rod(f"stem{i}", [0, -.02, 0], [dx, -l, dz], .009, G2), rod(f"bud{i}", [dx*.7, -l*.7, dz*.7], [dx*1.12, -l*1.12, dz*1.12], .023, LAV, round=1)]
    onions = [rod("braid", [0, 0, 0], [0, -.22, 0], .017, STRAW)] + [lathe(f"bulb{i}", [x, y, z], [[0, -.045], [.036, -.032], [.048, -.004], [.026, .03], [.008, .056]], c)
              for i, (x, y, z, c) in enumerate([(-.035, -.08, .01, "#c49a5c"), (.037, -.14, -.005, "#b5804a"), (-.008, -.23, .012, "#d6bd8a")])]
    poppy = []
    for i, (dx, dz, l) in enumerate([(-.07, .02, .17), (.0, -.03, .23), (.072, .015, .18), (.015, .045, .14)]):
        poppy += [rod(f"stalk{i}", [0, -.02, 0], [dx, -l, dz], .009, DRY), ball(f"head{i}", [dx, -l-.022, dz], [.06, .066, .06], "#8a6240"),
                  cyl(f"crown{i}", [dx, -l-.056, dz], .022, .014, DRY)]
    mint = fan("mint", [(0, .12, .048, 0), (38, .1, .042, 0), (-40, .105, .044, 0), (32, .095, .04, 90), (-30, .1, .042, 90), (8, .14, .05, 45)], G1, G2)
    dry = fan("dry", [(-12, .16, .024, 0), (12, .17, .024, 30), (0, .19, .026, 90), (-26, .13, .022, 60), (27, .135, .022, -40)], DRY, "#a98b4c")
    strings, herbs = [], []
    for a in [("bay", -.47, top, .09, bay), ("lavender", -.24, top, .11, lav), ("sage", 0, top, .08, sage), ("onions", .23, top, .1, onions), ("dry", .47, top, .09, dry),
              ("poppy", -.3, mid, .09, poppy), ("mint", .04, mid, .08, mint), ("sage2", .36, mid, .1, [grp("small", sage[:4])])]:
        s, b = hang(*a); strings += s; herbs.append(b)
    r = random.Random(7)
    loose = [grp(f"loose{i}", [almond("l", [0, 0, 0], r.uniform(.03, .045), r.uniform(.08, .11), .018, r.choice([G1, G2, G3, DRY]), rotate=[90, 0, 0])],
                 at=[x+r.uniform(-.03, .03), .272+r.uniform(0, .012), r.uniform(-.12, .12)], rotate=[0, r.uniform(0, 180), 0]) for i, x in enumerate([-.5, -.42, -.34, -.12, -.04, .05, .3, .38, .46])]
    return "Herb drying rack: two crossed-pole ends lashed to a top pole, a front pole and a pole shelf with a wicker bed; eight bundles of different herbs hang on tied strings (bay, lavender, sage, onions, straw, poppy heads, mint), loose leaves on the shelf.", [
        wood([end, *poles, *wicker]), L("Cloth", [ties, *strings], .9), L("Accent", herbs+loose, .8)]

# ---- longcase clock ----
def clock_longcase():
    def mould(n, y, w, d, h, c=OAK_L, **k): return box(n, [0, y, 0], [w, h, d], c, round=k.pop("round", .25), **k)
    plinth = [mould("floor_step", .035, .6, .38, .07, OAK_D, round=.08), box("base", [0, .26, 0], [.52, .4, .32], OAK, round=.02),
              box("panel_cut", [0, .26, .16], [.36, .26, .03], OAK_D, mode="sub", blend=.01, chamfer=True),
              box("field", [0, .26, .145], [.3, .024, .2], OAK_L, rotate=[90, 0, 0], cone=.09),
              mould("base_bead", .47, .55, .35, .035), mould("base_cove", .50, .49, .31, .035, OAK_D)]
    trunk = grp("trunk", [box("case", [0, .95, 0], [.42, .88, .27], OAK, round=.02),
                          box("hollow", [0, .93, .1], [.25, .66, .23], "#2b1d14", mode="sub"),
                          box("side_cut", [.21, .93, 0], [.024, .7, .15], OAK_D, mode="sub", blend=.008, chamfer=True, mirror="x")])
    door = grp("door", [box("frame", [0, .93, .14], [.33, .75, .028], OAK_L, round=.08), box("light", [0, .93, .14], [.235, .64, .1], OAK_D, mode="sub", blend=.008, chamfer=True)])
    hinges = grp("hinges", [box("h", [0, 0, 0], [.022, .075, .022], BRASS, round=.3)], at=[-.168, .93, .148], repeat=lin(ny=2, sy=.46))
    neck = [mould("waist_bead", 1.40, .47, .32, .035), mould("waist_cove", 1.435, .52, .35, .04, OAK_D), mould("sill", 1.475, .57, .39, .045)]
    hood = [box("hood", [0, 1.73, -.01], [.46, .48, .29], OAK, round=.015),
            box("side_light", [.23, 1.72, -.01], [.026, .3, .15], "#2b1d14", mode="sub", blend=.008, chamfer=True, mirror="x"),
            grp("columns", [lathe("shaft", [0, 1.72, 0], [[.03, -.19], [.033, -.08], [.025, .19]], OAK_L),
                            box("foot", [0, 1.513, 0], [.074, .035, .074], OAK_D, round=.1), cyl("base_torus", [0, 1.54, 0], .038, .025, OAK_L, round=.6),
                            cyl("neck_ring", [0, 1.895, 0], .033, .022, OAK_L, round=.6), box("capital", [0, 1.928, 0], [.074, .042, .074], OAK_D, round=.1)], at=[.228, 0, .147], mirror="x"),
            mould("frieze", 1.985, .55, .37, .075, OAK, round=.04), mould("cornice_cove", 2.035, .58, .40, .032, OAK_D), mould("cornice", 2.07, .62, .43, .042)]
    pediment = [grp("swan", [box("tympanum", [.175, 2.12, .10], [.19, .08, .06], OAK_D, round=.04),
                             horn("neck", [.085, 2.052, .12], .2, .048, .048, 8, 90, .09, OAK_L),
                             cyl("rosette", [.082, 2.222, .13], .042, .09, OAK, axis="z", round=.15), ball("rose_boss", [.082, 2.222, .177], [.036, .036, .024], BRASS),
                             box("bounds_clip", [.17, 2.16, .08], [.36, .19, .3], OAK, mode="intersect")], mirror="x"),
                box("back_board", [0, 2.13, -.11], [.5, .09, .04], OAK, round=.1),
                box("finial_block", [0, 2.11, .11], [.075, .055, .075], OAK, round=.08),
                lathe("finial", [0, 2.185, .11], [[.022, -.07], [.043, -.025], [.026, .01], [.015, .025], [.026, .042], [0, .078]], OAK_L)]
    y = 1.725; z = .135
    bezel = grp("bezel", [cyl("o", [0, y, z+.022], .188, .032, BRASS, axis="z", round=.3), cyl("i", [0, y, z+.022], .158, .1, BRASS, axis="z", mode="sub")])
    face = cyl("face", [0, y, z+.012], .162, .014, PARCH, axis="z")
    marks = grp("marks", [box("mark", [0, 0, 0], [.014, .032, .012], IRON)], at=[0, y, z+.02], repeat=rad(12, .128, "z"))
    hands = [grp("hour_hand", [box("bar", [0, .032, 0], [.017, .09, .01], IRON, round=.3)], at=[0, y, z+.026], rotate=[0, 0, 58]),
             grp("minute_hand", [box("bar", [0, .048, 0], [.012, .13, .01], IRON, round=.3)], at=[0, y, z+.033], rotate=[0, 0, -62]),
             cyl("arbor", [0, y, z+.032], .018, .028, IRON_L, axis="z", round=.3)]
    movement = [rod("pendulum_rod", [0, 1.27, .065], [.028, .78, .065], .009, BRASS), cyl("bob", [.03, .73, .065], .062, .032, BRASS, axis="z", round=.6),
                ball("bob_boss", [.03, .73, .082], [.05, .05, .022], BRASS), ball("bob_tail", [.033, .66, .065], .024, BRASS),
                grp("weights", [rod("cord", [0, 1.27, .02], [0, 1.02, .02], .007, BRASS), cyl("weight", [0, .93, .02], .03, .2, BRASS, round=.2),
                                cyl("cap", [0, 1.035, .02], .017, .02, BRASS)], at=[.08, 0, 0], mirror="x"),
                ball("door_knob", [.14, .93, .162], .032, BRASS), ball("plinth_boss", [0, .26, .163], [.075, .075, .03], BRASS)]
    return "Longcase clock: stepped plinth with a raised panel, trunk with an open-framed door onto pendulum and two weights, moulded waist, hood with turned columns, moulded cornice, broken swan-neck pediment with rosettes and finial, round dial with raised bezel, twelve bar marks and two hands.", [
        wood(plinth+[trunk, door]+neck+hood+pediment), brass([bezel, hinges, *movement]), L("Plaster", [face], .6), iron([marks, *hands])]

TYPES = {"stool_round": "furniture", "stool_saddle": "furniture", "coat_stand": "furniture", "rack_empty": "storage",
         "rack_firewood": "household", "rack_herbs": "workshop", "clock_longcase": "decor"}
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, layers = globals()[t]()
        d = ROOT / "fantasy/props" / TYPES[t] / t / "candidates"
        d.mkdir(exist_ok=True)
        n = next(i for i in range(1, 99) if not (d / f"c{i:02d}.json").exists())
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
