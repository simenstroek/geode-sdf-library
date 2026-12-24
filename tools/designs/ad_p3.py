"""Art Deco small things and fire irons, batch ad_p3.
Usage: python tools/designs/ad_p3.py [name ...]   writes candidates/cNN.json (one new candidate, then reuses it)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from ro_p1 import smooth, curve, turned, body, bore, torus, spline
from ad_p1 import poly, frustum, rod, zring, disc, T, M, BRASS, BRASS_D, GOLD, BRONZE, STEEL, SILVER, SILVER_D, BLACK, MARBLE, CREAM, PAPER, DARK, FROST, CRYSTAL, MIRROR, JADE
from ad_p2 import BRONZE_D, WALNUT, WALNUT_D, WALNUT_L, LACQ, CREAM_D, CHROME, loop

MARK = " (ad_p3)"
CLEAR, CLEAR_D = "#bfd9dc", "#a9c4c8"
D = {}
def design(path):
    def reg(f):
        D[path.split("/")[1]] = (path, f); return f
    return reg


def rnd(v):
    return [round(q, 5) for q in v]


def plane_cut(n, centre, normal, h, c, B=.12):
    """Cut everything past the plane at distance h from centre along normal (only near the foot of the normal)."""
    l = math.sqrt(sum(q*q for q in normal)); u = [q/l for q in normal]
    return box(n, rnd([centre[i]+u[i]*(h+B/2) for i in range(3)]), [B, B, B], c, mode="sub",
               rotate=[round(-math.degrees(math.asin(u[1])), 3), round(math.degrees(math.atan2(u[0], u[2])), 3), 0])


# ---------------------------------------------------------------- dressing table
@design("decor/perfume_atomizer")
def atomizer():
    R, cy = .086, .08
    p = (1+5**.5)/2
    dirs = []
    for a in (-1, 1):
        for b in (-1, 1):
            dirs += [(0, a, b*p), (a, b*p, 0), (b*p, 0, a)]                       # 12 corners of an icosahedron
            dirs += [(0, a/p, b*p), (a/p, b*p, 0), (b*p, 0, a/p)]                 # 12 + 8: its faces
    dirs += [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    gl = [ball("ball", [0, cy, 0], 2*R, CLEAR)]+[plane_cut(f"f{i}", [0, cy, 0], d, R*.912, CLEAR_D, .1) for i, d in enumerate(dirs) if d[1]/math.sqrt(sum(q*q for q in d)) < .97]
    gl += [box("flat", [0, -.05, 0], [.3, .112, .3], CLEAR_D, mode="sub"), cyl("neck", [0, cy+R-.004, 0], .036, .02, CLEAR)]
    t = cy+R
    br = [cyl("collar", [0, t+.028, 0], .037, .052, BRASS, round=.1), torus("bead", [0, t+.008, 0], .038, .006, GOLD), torus("bead2", [0, t+.052, 0], .033, .006, GOLD),
          turned("head", [(.02, t+.05), (.012, t+.062), (.013, t+.07), (.022, t+.082), (.022, t+.098), (.012, t+.106), (.008, t+.112), (.012, t+.118), (.003, t+.128)], BRASS),
          rod("tube", [0, t+.09, 0], [.06, t+.095, 0], .0085, BRASS), cyl("nut", [.052, t+.0945, 0], .016, .014, GOLD, axis="x", round=.2),
          cyl("nozzle", [-.024, t+.09, 0], .008, .016, BRASS_D, axis="x", round=.3)]
    bx, by = .11, t+.098
    bulb = [ball("bulb", [bx, by, 0], [.115, .08, .08], "#26262a"), cyl("mouth", [bx-.055, by-.002, 0], .015, .02, "#26262a", axis="x", blend=.008)]
    for i in range(6):
        bulb.append(box(f"net{i}", [bx, by, 0], [.2, .0016, .2], "#17171a", mode="seam", blend=.0035, rotate=[30*i, 0, 0]))
    for i in range(-2, 3):
        for s in (1, -1):
            bulb.append(box(f"ring{i}{s}", [bx+.022*i, by, 0], [.0016, .2, .2], "#17171a", mode="seam", blend=.003, rotate=[0, 0, 18*s]))
    return ("Mass: a faceted crystal ball on a flat foot. Cut: forty flat facets. Added: a brass collar and spray head, a side pipe to a netted rubber bulb. Modelled twice life size.",
            T("perfume_bottle", ["atomizer", "perfume atomizer", "scent bottle", "perfume spray"], {"Glass": M("clear_glass", hollow=True), "Brass": M("brass", "polished"), "Rubber": M("rubber", hollow=True)}, setting=("bedroom",), scale=2),
            [L("Glass", gl, .06), L("Brass", br, .3, 1), L("Rubber", bulb, .7)])


@design("decor/frame_photo")
def photo_frame():
    W, H = .37, .5
    br, back, card = [], [], []
    def rect(n, w, h, t, z0, z1):
        return [grp(n, [box("o", [0, H/2, (z0+z1)/2], [w, h, z1-z0], BRASS), box("i", [0, H/2, (z0+z1)/2], [w-2*t, h-2*t, .2], BRASS_D, mode="sub")])]
    br += rect("outer", W, H, .016, -.012, .016)+rect("inner", W-.13, H-.13, .016, -.012, .018)
    for k, off in enumerate((.028, .046)):
        br += rect(f"fret{k}", W-2*off, H-2*off, .007, -.004, .008)
    br += [box("corner", [W/2-.033, y, .002], [.052, .052, .022], GOLD, mirror="x") for y in (.033, H-.033)]
    br += [box("corner_in", [W/2-.033, y, .014], [.028, .028, .006], BRASS_D, mirror="x") for y in (.033, H-.033)]
    # a stepped fan on the middle of each side, its point toward the opening
    for n, at, ang in (("top", [0, H, 0], 180), ("bottom", [0, 0, 0], 0), ("left", [-W/2, H/2, 0], -90), ("right", [W/2, H/2, 0], 90)):
        br.append(grp(f"fan_{n}", [grp("v1", [poly("o", [(-.075, 0), (.075, 0), (0, .068)], -.006, .019, GOLD), poly("i", [(-.075, 0), (.075, 0), (0, .068)], 0, .05, BRASS_D, grow=-.009, mode="sub")]),
                                   poly("v2", [(-.042, .004), (.042, .004), (0, .042)], -.004, .022, GOLD),
                                   box("ray", [0, .024, .022], [.006, .03, .006], BRASS_D, mode="sub")], at=at, rotate=[0, 0, ang]))
    back.append(box("board", [0, H/2, -.011], [W-.012, H-.012, .012], LACQ))
    card.append(box("card", [0, H/2, -.001], [W-.152, H-.152, .012], PAPER))
    tilt = -11
    lean = lambda shapes: [grp("leaning", shapes, at=[0, .004, 0], rotate=[tilt, 0, 0])]
    s, c = math.sin(math.radians(-tilt)), math.cos(math.radians(-tilt))
    hinge = [0, .33*c, -.33*s-.012]
    strut = [rod("leg", [0, hinge[1], hinge[2]], [0, .012, -.2], .012, LACQ), rod("foot", [-.04, .012, -.2], [.04, .012, -.2], .012, LACQ),
             poly("web", [(-.03, .0), (.03, .0), (.02, .02), (-.02, .02)], -.2, -.188, LACQ), rod("tie", [0, .08, -.028], [0, .08, -.15], .006, LACQ)]
    return ("Mass: an upright leaning frame: a brass outer and inner moulding with two fine fret bars between them over black lacquer. Added: stepped fans on the four sides, square corner blocks, a blank card, a strut behind. Modelled twice life size.",
            T("photo_frame", ["picture frame", "frame", "photograph frame", "desk frame"], {"Brass": M("brass", "polished"), "Wood": M("lumber", "lacquered"), "Paper": M("paper")}, setting=("home", "office"), scale=2),
            [L("Brass", lean(br), .3, 1), L("Wood", lean(back)+strut, .2), L("Paper", lean(card), .8)])


@design("decor/compact_powder")
def compact():
    R, h = .16, .05
    si = [turned("case", [(R-.022, 0), (R-.006, .006), (R, .018), (R, h-.008), (R-.006, h)], SILVER),
          torus("groove", [0, .028, 0], R+.001, .0025, SILVER_D, mode="sub"),
          cyl("well", [0, h, 0], R-.022, .036, SILVER_D, mode="sub"), torus("lip", [0, h-.002, 0], R-.014, .006, SILVER),
          box("catch", [0, h-.012, R], [.07, .016, .014], SILVER, round=.3),
          cyl("knuckle", [.042, h, -R-.004], .013, .03, SILVER, axis="x", mirror="x", round=.2), box("leaf", [.042, h-.008, -R+.004], [.03, .016, .022], SILVER, mirror="x")]
    powder = [cyl("cake", [0, h-.017, 0], R-.022, .022, "#e8c3a0", round=.08),
              box("mark", [0, h-.006, 0], [.004, .006, 2*R], "#d4ac88", mode="seam", blend=.003), box("mark2", [0, h-.006, 0], [2*R, .006, .004], "#d4ac88", mode="seam", blend=.003)]
    # the lid is drawn shut, hung on the hinge line, then swung open
    hinge = [0, h+.002, -R-.004]
    t = .036
    lid = [turned("shell", [(R-.006, 0), (R, .008), (R, t-.014), (R-.012, t-.004), (R-.05, t)], SILVER),
           cyl("seat", [0, 0, 0], R-.018, .032, SILVER_D, mode="sub"), torus("rim", [0, .002, 0], R-.012, .006, SILVER),
           torus("ring", [0, t, 0], R*.55, .004, SILVER_D)]
    lid = [grp("swing", [grp("disc", lid, at=[0, 0, R+.004]), cyl("knuckle", [0, 0, 0], .0125, .05, SILVER, axis="x", round=.2),
                         box("neck", [0, .006, .012], [.05, .012, .026], SILVER)], at=hinge, rotate=[-108, 0, 0])]
    glass = [grp("swing", [cyl("glass", [0, .012, R+.004], R-.019, .009, MIRROR)], at=hinge, rotate=[-108, 0, 0])]
    return ("Mass: a shallow round silver case with a pressed powder cake, and its domed lid standing open on a two-knuckle hinge with a mirror inside. Modelled five times life size.",
            T("powder_compact", ["compact", "makeup compact", "face powder", "powder box"], {"Silver": M("silver", "polished", hollow=True), "Powder": M("clay"), "Silver_lid": M("silver", "polished", hollow=True), "Mirror_lid": M("mirror_glass")},
              setting=("bedroom",), scale=5, parts={"lid": {"layers": ["Silver_lid", "Mirror_lid"], "joint": "hinge", "pivot": rnd(hinge), "axis": [1, 0, 0]}}),
            [L("Silver", si, .25, 1), L("Powder", powder, .9), L("Silver_lid", lid, .25, 1), L("Mirror_lid", glass, .04, 1)])


@design("decor/mirror_hand")
def hand_mirror():
    cy, w, h = .39, .27, .32
    def oval(n, dw, z0, z1, c, **k):
        return S("cylinder", n, [0, cy, (z0+z1)/2], [w+dw, z1-z0, h+dw], c, axis="z", **k)
    si = [oval("plate", 0, -.016, .014, SILVER, round=.3), oval("sink", -.044, .002, .06, SILVER_D, mode="sub"),
          grp("bead", [oval("o", -.012, .008, .022, SILVER), oval("i", -.044, -.1, .1, SILVER, mode="sub")])]
    # stepped lugs at the four quarters
    for n, x, y, ang in (("top", 0, cy+h/2, 0), ("left", -w/2, cy, 90), ("right", w/2, cy, -90)):
        si.append(grp(f"lug_{n}", [box("a", [0, -.004, 0], [.066, .022, .028], SILVER, round=.15), box("b", [0, .01, 0], [.04, .018, .024], SILVER, round=.15),
                                   box("c", [0, .021, 0], [.018, .014, .02], SILVER, round=.2)], at=[x, y, 0], rotate=[0, 0, ang], blend=.004))
    nb = cy-h/2
    si += [poly("shoulder", [(-.022, nb-.05), (.022, nb-.05), (.062, nb+.014), (-.062, nb+.014)], -.014, .014, SILVER, blend=.012),
           poly("grip", [(-.028, .03), (.028, .03), (.019, nb-.035), (-.019, nb-.035)], -.013, .013, SILVER, blend=.012),
           box("collar", [0, nb-.05, 0], [.056, .014, .034], SILVER, round=.3), box("collar2", [0, nb-.068, 0], [.046, .01, .032], SILVER, round=.3),
           poly("butt", [(-.02, 0), (.02, 0), (.038, .028), (.028, .048), (-.028, .048), (-.038, .028)], -.015, .015, SILVER, blend=.008),
           box("flute", [0, .15, .014], [.006, .17, .008], SILVER_D, mode="sub"), box("flute2", [0, .15, -.014], [.006, .17, .008], SILVER_D, mode="sub")]
    # sun fan in relief on the back
    for i in range(-4, 5):
        si.append(grp(f"ray{i}", [box("r", [0, .08+(.01 if i % 2 == 0 else 0), 0], [.012, .08+(.02 if i % 2 == 0 else 0), .01], SILVER_D)], at=[0, cy-.13, -.017], rotate=[0, 0, 13*i]))
    si.append(disc("sun", [0, cy-.11, -.017], .034, .014, SILVER, round=.3))
    gl = [oval("glass", -.04, -.002, .01, MIRROR)]
    return ("Mass: an oval silver frame on a fluted tapering handle with a stepped butt, stepped lugs at three quarters of the rim. Cut: the glass seat. Back: a fan of rays. Stands upright, modelled twice life size.",
            T("hand_mirror", ["mirror", "vanity mirror", "looking glass", "silver mirror"], {"Silver": M("silver", "polished"), "Mirror": M("mirror_glass")}, mount="held", setting=("bedroom",), scale=2),
            [L("Silver", si, .25, 1), L("Mirror", gl, .04, 1)])


@design("decor/umbrella_closed")
def umbrella():
    keys = [(.010, .07), (.017, .14), (.033, .30), (.046, .48), (.047, .56), (.036, .64), (.014, .70)]
    f = smooth(keys)
    cloth = [body("roll", f, "#232327", N=20)]
    for i in range(8):                       # folds of the rolled silk, wound a sixth of a turn
        pts = []
        for k in range(8):
            y = .09+.6*k/7; a = math.pi*i/4+1.1*k/7; r = f(y)+.0075
            pts.append((r*math.sin(a), y, r*math.cos(a), .0105))
        cloth.append(spline(f"fold{i}", pts, "#141417", mode="sub", blend=.004))
    cloth += [torus("strap", [0, .46, 0], .045, .006, "#2c2c31"), ball("button", [0, .46, .051], [.018, .018, .01], "#3a3a40")]
    br = [turned("tip", [(.003, 0), (.007, .012), (.0085, .05), (.012, .055), (.012, .082)], BRASS),
          rod("shaft", [0, .06, 0], [0, .76, 0], .0075, BRASS_D),
          cyl("notch", [0, .70, 0], .016, .02, BRASS, round=.1),
          cyl("step1", [0, .748, 0], .023, .018, BRASS, round=.1), cyl("step2", [0, .766, 0], .019, .018, GOLD, round=.1), cyl("step3", [0, .783, 0], .0165, .016, BRASS, round=.1)]
    cr = .05; top = .86
    pts = [(0, .785, 0, .0145), (0, .82, 0, .0145)]+[(cr-cr*math.cos(math.radians(a)), top+cr*math.sin(math.radians(a)), 0, .0145) for a in (0, 30, 60, 90, 120, 150, 180)]+[(2*cr, .835, 0, .015)]
    wd = [spline("crook", pts, WALNUT)]
    br.append(cyl("cap", [2*cr, .828, 0], .018, .018, BRASS, round=.3))
    return ("Mass: a slim spindle of rolled black silk on a brass shaft, a ferrule below, stepped brass collars and a walnut crook above. Cut: eight wound folds. Added: a strap with a button. Stands handle up, as it is carried.",
            T("umbrella", ["closed umbrella", "parasol", "brolly", "walking umbrella"], {"Cloth": M("silk"), "Brass": M("brass", "polished"), "Wood": M("lumber", "varnished")}, mount="held", setting=("home",)),
            [L("Cloth", cloth, .6), L("Brass", br, .3, 1), L("Wood", wd, .3)])


@design("decor/trophy_cup")
def trophy():
    br = [frustum("plinth", 8, .072, .072, 0, .022, BRONZE), frustum("plinth2", 8, .062, .058, .021, .038, BRONZE),
          turned("foot", [(.052, .037), (.048, .046), (.028, .056), (.015, .07), (.012, .088), (.014, .094)], BRONZE),
          ball("knop", [0, .104, 0], [.048, .026, .048], BRONZE), turned("neck", [(.014, .112), (.016, .124), (.028, .136)], BRONZE),
          frustum("low", 12, .026, .062, .132, .17, BRONZE), frustum("mid", 12, .062, .076, .169, .255, BRONZE), frustum("high", 12, .076, .082, .254, .335, BRONZE),
          grp("band", [cyl("o", [0, .332, 0], .087, .022, BRONZE, round=.2), cyl("i", [0, .33, 0], .074, .1, BRONZE, mode="sub")]),
          turned("inside", [(.015, .15), (.046, .166), (.058, .19), (.068, .255), (.0745, .32), (.0745, .37)], BRONZE_D, mode="sub")]
    q = .0075
    br.append(grp("handle", [rod("top", [.078, .318, 0], [.129, .318, 0], q, BRONZE, round_=.15), rod("down", [.126, .318, 0], [.118, .25, 0], q, BRONZE, round_=.3),
                             rod("in", [.118, .252, 0], [.06, .188, 0], q, BRONZE, round_=.3), box("serif", [.133, .325, 0], [.012, .024, .018], BRONZE)], mirror="x", blend=.003))
    return ("Mass: a tall twelve-faceted bronze cup on a knopped stem and a two-step eight-sided plinth. Cut: the hollow. Added: a rolled rim band and two angular handles (mirror x).",
            T("trophy", ["trophy cup", "loving cup", "prize cup", "goblet", "award"], {"Bronze": M("bronze", "polished", hollow=True)}, setting=("home", "office")),
            [L("Bronze", br, .32, 1)])


@design("decor/mirror_sunburst")
def sunburst_mirror():
    cy, br = .42, []
    def ray(n, ang, end, w, z, th, c):
        # a bar with a blunt point: a finer tip breaks up into crumbs
        return grp(n, [box("ray", [0, (.2+end)/2, 0], [w, end-.2, th], c), box("tip", [0, end, 0], [w*.66, w*.66, th], c, rotate=[0, 0, 45])], at=[0, cy, z], rotate=[0, 0, ang])
    for i in range(16):
        a = 22.5*i
        br.append(ray(f"long{i}", a, .39 if i % 2 == 0 else .35, .022, .03, .018, GOLD))
        for s in (1, -1):
            br.append(ray(f"side{i}{s}", a+s*5.4, .33 if i % 2 == 0 else .3, .016, .024, .014, BRASS))
        br.append(ray(f"under{i}", a+11.25, .325, .026, .01, .016, BRASS_D))
    br += [grp("back", [disc("b", [0, cy, .014], .225, .028, BRASS), disc("h", [0, cy, .04], .17, .03, BRASS_D, mode="sub")]),
           zring("frame", [0, cy, .033], .19, .02, GOLD), zring("outer", [0, cy, .028], .218, .009, BRASS), zring("bead", [0, cy, .038], .168, .007, BRASS)]
    gl = [disc("glass", [0, cy, .029], .17, .012, MIRROR)]
    return ("Mass: a round mirror in a moulded gilt ring on a sunburst of thin pointed rays in two layers, long ones in front, broad ones behind. Flat back, hangs on a wall.",
            T("mirror", ["sunburst mirror", "starburst mirror", "wall mirror", "round mirror"], {"Brass": M("brass", "gilded"), "Mirror": M("mirror_glass")}, mount="wall", setting=("home", "theatre"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Mirror", gl, .04, 1)])


@design("decor/vase_glass_fluted")
def vase():
    keys = [(.045, .025), (.062, .045), (.077, .075), (.07, .11), (.052, .145), (.052, .18), (.062, .225), (.078, .265), (.098, .30)]
    f = smooth(keys)
    gl = [turned("foot", [(.064, 0), (.066, .008), (.056, .018), (.042, .026), (.042, .036)], CLEAR), body("body", f, CLEAR, N=22),
          torus("waist_foot", [0, .032, 0], .046, .007, CLEAR, blend=.004)]
    n = 16
    for i in range(n):
        a = 2*math.pi*i/n; u = (math.sin(a), math.cos(a))
        gl.append(spline(f"fl{i}", [((f(y)+.0068)*u[0], y, (f(y)+.0068)*u[1], .0108) for y in (.05, .075, .105, .14, .175, .21, .245, .275, .312)], CLEAR_D, mode="sub", blend=.002))
        b = a+math.pi/n
        gl.append(ball(f"scallop{i}", [.103*math.sin(b), .308, .103*math.cos(b)], [.022, .022, .022], CLEAR_D, mode="sub", blend=.006))
        gl.append(box(f"footcut{i}", [.066*u[0], .006, .066*u[1]], [.008, .018, .014], CLEAR_D, mode="sub", rotate=[0, round(math.degrees(a), 2), 0]))
    gl.append(bore("inside", f, .011, .05, CLEAR_D))
    return ("Mass: a clear baluster vase: cut foot, a low belly, a slim waist and a flaring trumpet mouth. Cut: sixteen flutes over the whole height, a scalloped rim, the hollow.",
            T("vase", ["glass vase", "crystal vase", "flower vase", "fluted vase"], {"Glass": M("clear_glass", hollow=True)}, setting=("home", "palace")),
            [L("Glass", gl, .06)])


@design("decor/bowl_marble")
def marble_bowl():
    f = curve([(.08, .022), (.112, .038), (.137, .065), (.148, .095), (.149, .12), (.146, .14)])
    mb = [body("bowl", f, "#24252a", N=20), bore("inside", f, .018, .045, "#2f3036")]
    br = [turned("foot", [(.088, 0), (.09, .006), (.084, .018), (.08, .03)], BRASS), cyl("under", [0, 0, 0], .07, .012, BRASS_D, mode="sub"),
          grp("rim", [cyl("o", [0, .139, 0], .154, .022, BRASS, round=.2), cyl("i", [0, .139, 0], .127, .1, BRASS, mode="sub")])]
    return ("Mass: a deep round bowl of black marble. Cut: the hollow. Added: a broad flat brass rim and a brass foot ring.",
            T("bowl", ["marble bowl", "fruit bowl", "centrepiece", "dish"], {"Marble": M("marble", "polished", hollow=True), "Brass": M("brass", "polished")}, setting=("home", "palace")),
            [L("Marble", mb, .12), L("Brass", br, .3, 1)])


@design("lighting/candelabrum_stepped")
def candelabrum():
    C, Cd = "#8a6046", "#63432f"
    br = [box("p1", [0, .009, 0], [.15, .018, .1], C, round=.05), box("p2", [0, .025, 0], [.122, .016, .082], C, round=.05),
          box("p3", [0, .04, 0], [.096, .016, .064], C, round=.05), box("p4", [0, .055, 0], [.068, .016, .048], C, round=.05),
          box("stem", [0, .2, 0], [.034, .29, .022], C), box("flute", [0, .175, .011], [.008, .2, .008], Cd, mode="sub"), box("flute2", [0, .175, -.011], [.008, .2, .008], Cd, mode="sub"),
          box("post", [0, .355, 0], [.015, .05, .015], C), box("collar", [0, .083, 0], [.048, .016, .034], C, round=.1)]
    def bar(n, a, b, w=.014):
        return box(n, [(a[0]+b[0])/2, (a[1]+b[1])/2, 0], [abs(b[0]-a[0])+w, abs(b[1]-a[1])+w, w], C)
    arms = []
    for n, path in (("inner", [(.01, .215), (.044, .215), (.044, .27), (.082, .27), (.082, .355)]),
                    ("outer", [(.01, .135), (.062, .135), (.062, .18), (.114, .18), (.114, .24), (.158, .24), (.158, .33)])):
        arms += [bar(f"{n}{i}", a, b) for i, (a, b) in enumerate(zip(path, path[1:]))]
    arms += [bar("key_in", (.044, .25), (.02, .25), .01), bar("key_out", (.062, .165), (.03, .165), .01), bar("key_out2", (.03, .165), (.03, .135), .01)]
    br.append(grp("arms", arms, mirror="x"))
    def cup(n, x, y):
        return grp(n, [box("pan", [0, 0, 0], [.056, .009, .056], C, round=.1), box("pan2", [0, -.009, 0], [.036, .012, .036], C, round=.1),
                       turned("cup", [(.017, .003), (.02, .012), (.019, .03), (.023, .04), (.023, .046)], C),
                       cyl("bore", [0, .036, 0], .0125, .036, Cd, mode="sub")], at=[x, y, 0])
    br.append(cup("cup_mid", 0, .385))
    br.append(grp("cups", [cup("cup_in", .082, .36), cup("cup_out", .158, .335)], mirror="x"))
    return ("Mass: a stepped rectangular foot, a flat fluted stem and four square stepped arms in two tiers (mirror x), five square drip pans with turned cups, the middle one highest. Empty: no candles.",
            T("candelabrum", ["candelabra", "candle holder", "candlestick", "menorah style holder"], {"Bronze": M("bronze", "polished")}, setting=("home", "palace")),
            [L("Bronze", br, .34, 1)])


# ---------------------------------------------------------------- hearth
HOOK_Y, TOOL = .62, .62      # the stand's hooks, and every iron's length
GRIP = .55                   # the collar of an iron that sits in the fork
HOOKS = (-.165, -.058, .046, .165)     # far enough apart that brush, tongs, poker and shovel hang clear


@design("interior/stand_fire_irons")
def iron_stand():
    br = [box("base", [0, .014, 0], [.44, .028, .18], BRASS, round=.05), box("base2", [0, .036, 0], [.4, .018, .145], BRASS, round=.05),
          box("feet", [.195, .006, .068], [.04, .016, .034], BRASS_D, mirror="xz", round=.2),
          box("foot_block", [0, .06, -.045], [.052, .036, .036], BRASS, round=.1),
          box("post", [0, .36, -.045], [.022, .6, .016], BRASS, round=.1), box("flute", [0, .34, -.037], [.006, .48, .006], BRASS_D, mode="sub"),
          box("bar", [0, HOOK_Y-.012, -.045], [.38, .022, .018], BRASS, round=.15), box("bar_low", [0, HOOK_Y-.045, -.045], [.11, .012, .012], BRASS, round=.2),
          box("ends", [.193, HOOK_Y-.012, -.045], [.016, .036, .024], GOLD, mirror="x", round=.15),
          box("cap", [0, .665, -.045], [.036, .016, .028], GOLD, round=.15), box("cap2", [0, .68, -.045], [.022, .016, .02], GOLD, round=.2), ball("knob", [0, .694, -.045], .022, GOLD)]
    for i, x in enumerate(HOOKS):      # open forks: the iron's neck drops in from the front, its collar rests on top
        br.append(grp(f"hook{i}", [box("tine", [.0115, HOOK_Y-.006, -.012], [.007, .009, .056], GOLD, mirror="x", round=.2),
                                   box("lip", [.0115, HOOK_Y+.001, .013], [.007, .012, .007], GOLD, mirror="x", round=.3)], at=[x, 0, 0]))
    return ("Mass: a two-step rectangular brass foot, a flat fluted post behind, a crossbar with four open forks, a stepped finial. Bare: the four irons are assets of their own.",
            T("fire_iron_stand", ["fireside stand", "companion set stand", "fire tool holder", "hearth stand"], {"Brass": M("brass", "polished")}, mount="ground", setting=("home",)),
            [L("Brass", br, .3, 1)])


def iron_handle(shaft_to):
    """The handle and shaft that all four irons share, drawn hanging (grip up, top at TOOL); the shaft ends at shaft_to."""
    g = GRIP
    return [rod("shaft", [0, shaft_to, 0], [0, g, 0], .0075, BRASS, round_=0),
            cyl("ferrule", [0, g-.03, 0], .012, .02, BRASS, round=.2), cyl("collar", [0, g, 0], .0215, .012, GOLD, round=.2),
            cyl("step1", [0, g+.012, 0], .015, .013, BRASS, round=.15), cyl("step2", [0, g+.023, 0], .012, .012, GOLD, round=.15),
            cyl("grip", [0, TOOL-.026, 0], .0105, .032, BRASS), cyl("step3", [0, TOOL-.012, 0], .0135, .008, GOLD, round=.2), ball("knob", [0, TOOL-.0125+.0, 0], .025, BRASS)]


def iron(name, is_, aka, about, layers):
    """Flip the hanging drawing so that the working end is up and the knob stands on the ground."""
    out = [L(n, [grp("iron", shapes, at=[0, TOOL, 0], rotate=[0, 0, 180])], r, m) for n, shapes, r, m in layers]
    tags = {n: (M("horsehair") if n == "Bristle" else M("brass", "polished")) for n, *_ in layers}
    return (about+" The handle and shaft are the same on all four irons. Stands working end up; turned over it hangs in the stand's fork by its collar.",
            T(is_, aka, tags, mount="held", setting=("home",)), out)


@design("interior/poker_deco")
def poker():
    br = iron_handle(.05)+[cyl("boss", [0, .11, 0], .012, .026, GOLD, round=.3),
                           turned("point", [(.0015, 0), (.009, .03), (.0105, .05), (.008, .058)], BRASS),
                           spline("hook", [(0, .085, 0, .01), (.022, .082, 0, .01), (.037, .062, 0, .0102), (.04, .032, 0, .01)], BRASS, blend=.006)]
    return iron("poker_deco", "poker", ["fire poker", "fire iron", "hearth poker"], "Mass: a brass rod ending in a point with a turned-down side hook.", [("Brass", br, .3, 1)])


@design("interior/tongs_hearth_deco")
def tongs():
    br = iron_handle(.36)+[cyl("hinge", [0, .36, 0], .02, .03, GOLD, axis="z", round=.2), disc("rivet", [0, .36, .016], .008, .01, BRASS_D, round=.5)]
    arm = [rod("up", [.004, .36, 0], [.04, .29, 0], .0065, BRASS), rod("down", [.04, .29, 0], [.043, .075, 0], .0065, BRASS),
           rod("in", [.043, .078, 0], [.03, .04, 0], .0065, BRASS), poly("jaw", [(.012, .0), (.036, .0), (.038, .05), (.022, .05)], -.022, .022, BRASS)]
    br.append(grp("arms", arm, mirror="x"))
    br.append(spline("spring", [(-.03, .31, 0, .01), (0, .292, 0, .01), (.03, .31, 0, .01)], BRASS_D))
    return iron("tongs_hearth_deco", "fire_tongs", ["tongs", "hearth tongs", "coal tongs", "fire iron"], "Mass: two sprung brass legs from a riveted joint, ending in flat jaws.", [("Brass", br, .3, 1)])


@design("interior/shovel_hearth_deco")
def shovel():
    br = iron_handle(.15)
    out = [(-.055, 0), (.055, 0), (.066, .11), (.04, .15), (-.04, .15), (-.066, .11)]
    br.append(grp("pan", [grp("blade", [poly("o", out, -.012, .014, BRASS), poly("i", [(-.055, -.05), (.055, -.05), (.066, .11), (.04, .15), (-.04, .15), (-.066, .11)], -.004, .06, BRASS_D, grow=-.008, mode="sub")])]))
    br += [poly("neck", [(-.032, .148), (.032, .148), (.01, .182), (-.01, .182)], -.012, .004, BRASS, blend=.004)]
    br += [grp(f"rib{i}", [box("r", [0, .06, 0], [.006, .08, .006], GOLD)], at=[0, .15, -.004], rotate=[0, 0, 180+a]) for i, a in enumerate((-30, 0, 30))]
    return iron("shovel_hearth_deco", "shovel", ["hearth shovel", "ash shovel", "coal shovel", "fire iron"], "Mass: a shallow brass pan with raised sides and a stepped shoulder, three fan ribs.", [("Brass", br, .3, 1)])


@design("interior/brush_hearth_deco")
def brush():
    br = iron_handle(.15)+[poly("head", [(-.05, .13), (.05, .13), (.02, .168), (-.02, .168)], -.022, .022, BRASS),
                           box("band", [0, .12, 0], [.11, .026, .05], BRASS, round=.12), box("line", [0, .12, .025], [.11, .006, .006], BRASS_D, mode="seam", blend=.003),
                           box("line2", [0, .12, -.025], [.11, .006, .006], BRASS_D, mode="seam", blend=.003)]
    hair = [poly("tuft", [(-.062, .0), (.062, .0), (.05, .11), (-.05, .11)], -.022, .022, "#2a2826")]
    for i in range(-5, 6):
        hair.append(rod(f"g{i}", [i*.0115, -.01, .023], [i*.0095, .1, .023], .0035, "#171615", mode="sub"))
        hair.append(rod(f"h{i}", [i*.0115, -.01, -.023], [i*.0095, .1, -.023], .0035, "#171615", mode="sub"))
        hair.append(box(f"end{i}", [i*.0115+.0058, 0, 0], [.005, .03, .08], "#171615", mode="sub", rotate=[0, 0, 0]))
    return iron("brush_hearth_deco", "brush", ["hearth brush", "fireplace brush", "ash brush", "fire iron"], "Mass: a flat flaring tuft of black bristle in a brass band under a sloped brass head.",
                [("Brass", br, .3, 1), ("Bristle", hair, .85, 0)])


@design("interior/andiron")
def andiron():
    z = .12
    br = [grp("arch", [poly("o", [(-.12, 0), (.12, 0), (.115, .075), (.06, .135), (-.06, .135), (-.115, .075)], z-.024, z+.024, BRASS),
                       S("cylinder", "gap", [0, .005, z], [.13, .1, .15], BRASS_D, axis="z", mode="sub")]),
          box("toe", [.102, .011, z], [.062, .022, .056], BRASS, mirror="x", round=.15),
          box("step1", [0, .143, z], [.098, .022, .062], BRASS, round=.08), box("step2", [0, .164, z], [.074, .022, .05], BRASS, round=.08),
          box("shaft", [0, .265, z], [.054, .185, .038], BRASS, cone=.3), box("flute", [0, .26, z+.018], [.01, .13, .008], BRASS_D, mode="sub"),
          box("neck", [0, .362, z], [.056, .016, .042], BRASS, round=.1), box("neck2", [0, .377, z], [.04, .018, .03], BRASS),
          box("head", [0, .408, z], [.07, .046, .05], BRASS, round=.1), box("crown", [0, .44, z], [.07, .022, .05], BRASS, cone=.5),
          box("boss", [0, .408, z+.025], [.026, .024, .008], GOLD)]
    iron_ = [box("bar", [0, .105, -.055], [.026, .026, .33], "#3c3e42", round=.1), box("leg", [0, .055, -.2], [.026, .11, .026], "#3c3e42", round=.1),
             box("foot", [0, .009, -.2], [.085, .018, .034], "#3c3e42", round=.2), box("lug", [0, .12, .085], [.036, .048, .03], "#3c3e42", round=.1)]
    return ("Mass: a stepped brass upright on an arched two-foot base, a tapering fluted shaft and a block head; behind it an iron log bar on its own foot. One of a pair.",
            T("andiron", ["fire dog", "firedog", "log holder", "hearth iron"], {"Brass": M("brass", "polished"), "Iron": M("wrought_iron")}, mount="ground", setting=("home",)),
            [L("Brass", br, .32, 1), L("Iron", iron_, .55, 1)])


# ---------------------------------------------------------------- casket
@design("containers/cont_jewel_casket")
def casket():
    W, Dp, y0, ys = .3, .19, .012, .105
    MB, MD = "#202126", "#34353c"
    mb = [box("body", [0, (y0+ys)/2, 0], [W, ys-y0, Dp], MB, round=.04), box("inside", [0, ys, 0], [W-.04, .15, Dp-.04], MD, mode="sub"),
          box("panel", [0, .058, Dp/2], [W-.07, .058, .008], MD, mode="seam", blend=.004)]
    br = [box("feet", [W/2-.018, .009, Dp/2-.018], [.046, .018, .046], BRASS, mirror="xz", round=.12),
          box("belt", [0, .1, 0], [W+.004, .008, Dp+.004], GOLD), box("belt_hole", [0, .1, 0], [W-.02, .02, Dp-.02], GOLD, mode="sub"),
          box("plate", [0, .07, Dp/2+.002], [.056, .05, .008], BRASS, round=.1),
          cyl("key", [0, .074, Dp/2+.006], .007, .012, "#2a2418", axis="z", mode="sub"), box("slot", [0, .064, Dp/2+.006], [.006, .018, .012], "#2a2418", mode="sub")]
    br += [box(f"pin{i}{j}", [x, y, Dp/2+.006], [.007, .007, .004], GOLD) for i, x in enumerate((-.02, .02)) for j, y in enumerate((.053, .087))]
    t0, t1 = ys+.003, .152
    lm = [box("lid", [0, (t0+t1)/2, 0], [W, t1-t0, Dp], MB, round=.06), box("under", [0, t0, 0], [W-.04, .044, Dp-.04], MD, mode="sub")]
    corner = grp("corner", [box("cap", [W/2-.02, t1-.011, Dp/2-.02], [.048, .03, .048], BRASS, round=.08),
                            box("cut", [W/2-.038, t1+.005, Dp/2-.038], [.034, .012, .034], BRASS, rotate=[0, 45, 0], mode="sub")], mirror="xz")
    lb = [corner, box("rim", [0, t0+.004, 0], [W+.004, .008, Dp+.004], GOLD), box("rim_hole", [0, t0+.004, 0], [W-.02, .02, Dp-.02], GOLD, mode="sub"),
          box("bed", [0, t1+.002, 0], [.128, .008, .082], GOLD, round=.1), box("hasp", [0, t0+.006, Dp/2+.002], [.036, .022, .009], BRASS, round=.15),
          box("hinge", [.08, t0, -Dp/2-.002], [.045, .014, .012], BRASS, mirror="x", round=.3)]
    jd = [box("plaque", [0, t1+.008, 0], [.11, .012, .064], JADE, chamfer=True, round=.2),
          box("field", [0, t1+.0145, 0], [.082, .006, .038], "#24684c", mode="seam", blend=.003),
          box("diamond", [0, t1+.0145, 0], [.02, .006, .02], "#24684c", mode="seam", blend=.003, rotate=[0, 45, 0])]
    return ("Mass: a low black marble box with a flat lid. Cut: the hollows of box and lid, a front panel line, the keyhole. Added: brass feet, belts, corner caps, lock plate and hasp, a green plaque on the lid. The lid hinges at the back.",
            T("jewel_box", ["jewelry box", "casket", "trinket box", "marble box"], {"Marble": M("marble", "polished", hollow=True), "Brass": M("brass", "polished"), "Marble_lid": M("marble", "polished"), "Brass_lid": M("brass", "polished"), "Jade_lid": M("jade", "polished")},
              setting=("bedroom", "home"), parts={"lid": {"layers": ["Marble_lid", "Brass_lid", "Jade_lid"], "joint": "hinge", "pivot": [0, t0, -Dp/2], "axis": [1, 0, 0]}}),
            [L("Marble", mb, .12), L("Brass", br, .3, 1), L("Marble_lid", lm, .12), L("Brass_lid", lb, .3, 1), L("Jade_lid", jd, .18)])


# ---------------------------------------------------------------- machines
@design("tech/tech_deco_telephone")
def telephone():
    BK, BK_D = "#222327", "#141518"
    body_ = [box("plinth", [0, .045, 0], [.36, .06, .31], BK, round=.12), box("feet", [.145, .012, .12], [.05, .028, .05], BK_D, mirror="xz", round=.3)]
    # pyramid with a sloping front face that carries the dial
    y0, y1 = .072, .23
    zf0, zf1 = .14, .035
    slope = math.atan((zf0-zf1)/(y1-y0))
    hull = [box("stock", [0, (y0+y1)/2, -.005], [.33, y1-y0, .29], BK, cone=.32, round=.06)]
    n = (0, math.sin(slope), math.cos(slope))
    mid = ((y0+y1)/2, (zf0+zf1)/2)
    hull.append(box("front", [0, mid[0]+n[1]*.2, mid[1]+n[2]*.2], [.5, .5, .4], BK, mode="sub", rotate=[-math.degrees(slope), 0, 0]))
    body_ += [grp("hull", hull)]
    body_ += [box("neck", [0, .245, -.02], [.17, .05, .085], BK, round=.25, blend=.02),
              grp("cradle", [box("prong", [.078, .283, -.02], [.028, .07, .075], BK, round=.2), box("lip", [.092, .318, -.02], [.014, .022, .075], BK, round=.4, blend=.006),
                             box("lip_in", [.064, .314, -.02], [.012, .016, .075], BK, round=.4, blend=.006)], mirror="x", blend=.008)]
    face_y = .147
    face_z = mid[1]+(mid[0]-face_y)*math.tan(slope)
    def on_face(d, shapes, name):
        return grp(name, shapes, at=rnd([0, face_y+n[1]*d, face_z+n[2]*d]), rotate=[-round(math.degrees(slope), 3), 0, 0])
    enamel = [on_face(.002, [disc("card", [0, 0, 0], .09, .008, CREAM)], "card")]
    holes = [math.radians(a) for a in [62+29*i for i in range(10)]]     # ten, leaving the gap for the finger stop
    for i, a in enumerate(holes):
        enamel.append(on_face(.0064, [box("mark", [.064*math.cos(a), .064*math.sin(a), 0], [.007, .011, .0032], DARK)], f"mark{i}"))
    dial = [disc("ring", [0, 0, .012], .087, .014, CHROME, round=.15)]
    dial += [disc(f"hole{i}", [.062*math.cos(a), .062*math.sin(a), .012], .0145, .06, "#8a8f94", mode="sub") for i, a in enumerate(holes)]
    dial += [disc("boss", [0, 0, .019], .034, .016, CHROME, round=.35), disc("spindle", [0, 0, .004], .022, .016, CHROME)]
    dial = [on_face(.002, dial, "dial")]
    brass = [box("plate", [0, .046, .156], [.09, .026, .006], BRASS, round=.1),
             on_face(.006, [box("stop", [.074, -.046, .012], [.04, .012, .014], BRASS, rotate=[0, 0, -32], round=.3), disc("pin", [.09, -.056, .005], .009, .024, BRASS)], "stop")]
    hs = [spline("grip", [(-.185, .345, -.02, .03), (-.13, .385, -.02, .026), (-.05, .392, -.02, .024), (.05, .392, -.02, .024), (.13, .385, -.02, .026), (.185, .345, -.02, .03)], BK),
          grp("end", [turned("bell", [(.05, .235), (.062, .244), (.064, .262), (.052, .272), (.048, .29), (.056, .305), (.05, .332), (.03, .35), (.0, .356)], BK, blend=.014)], at=[.19, 0, -.02], mirror="x", blend=.014),
          grp("hollow", [cyl("h", [0, .232, 0], .038, .018, BK_D)], at=[.19, 0, -.02], mirror="x", mode="sub")]
    # a coiled cord: a core with ribs along it, from the left receiver down to the table and into the back
    way = [(-.205, .242, -.02), (-.262, .2, -.015), (-.275, .11, 0), (-.265, .045, .04), (-.235, .02, .09), (-.195, .02, .07), (-.195, .02, 0), (-.2, .025, -.07), (-.165, .04, -.1)]
    cord = [spline("core", [(*p, .0125) for p in way], BK)]
    def cr(p0, p1, p2, p3, t):
        return [.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in range(3)]
    ext = [way[0]]+way+[way[-1]]
    pts = [cr(*ext[i:i+4], j/30) for i in range(len(way)-1) for j in range(30)]
    left, k = 0.0, 0
    for a, b in zip(pts, pts[1:]):
        left -= math.dist(a, b)
        if left <= 0:
            u = [(b[q]-a[q])/math.dist(a, b) for q in range(3)]
            cord.append(rod(f"c{k}", [a[q]-u[q]*.0038 for q in range(3)], [a[q]+u[q]*.0038 for q in range(3)], .0175, BK, round_=.6)); left += .0125; k += 1
    cord.append(cyl("plug", [-.155, .045, -.105], .018, .04, BK, axis="x", round=.4))
    return ("Mass: a low plinth under a tapering black case with a sloped front, a forked cradle on top. Added: an enamel number ring, a chrome dial with ten real finger holes and a brass stop, a brass name plate, a handset with two round receivers and a coiled cord. Modelled twice life size.",
            T("telephone", ["phone", "dial telephone", "rotary phone", "bakelite phone"], {"Plastic": M("bakelite", hollow=True), "Porcelain": M("porcelain", "enamelled"), "Steel_dial": M("stainless_steel", "chromed"), "Brass": M("brass", "polished"), "Plastic_handset": M("bakelite", hollow=True), "Rubber_cord": M("rubber")},
              setting=("home", "office"), scale=2, parts={"handset": {"layers": ["Plastic_handset", "Rubber_cord"], "joint": "loose"},
                                                          "dial": {"layers": ["Steel_dial"], "joint": "spin", "pivot": rnd([0, face_y, face_z]), "axis": rnd(n)}}),
            [L("Plastic", body_, .22), L("Porcelain", enamel, .35), L("Steel_dial", dial, .22, 1), L("Brass", brass, .3, 1), L("Plastic_handset", hs, .22), L("Rubber_cord", cord, .4)])


@design("tech/tech_streamline_radio")
def radio():
    BR, BR_D = "#5a3022", "#3a1e16"
    W, H, Dp = .34, .22, .12
    zf = Dp/2
    case = [box("c", [0, .012+H/2, 0], [W, Dp, H], BR, rotate=[90, 0, 0], bevel=.3, round=.12),
            box("speaker", [-.065, .12, zf], [.146, .13, .024], BR_D, mode="sub", round=.1),
            disc("seat", [.085, .14, zf], .066, .012, BR_D, mode="sub"),
            box("foot", [.12, .01, .03], [.035, .022, .03], BR_D, mirror="xz", round=.4),
            box("band", [0, .045, 0], [W+.1, .004, Dp+.1], BR_D, mode="seam", blend=.003)]
    br = [box(f"slat{i}", [-.065, .068+.0175*i, zf-.006], [.152, .0095, .012], BRASS, round=.3) for i in range(7)]
    br += [zring("bezel", [.085, .14, zf+.001], .064, .0085, BRASS), disc("tune", [.085, .14, zf+.008], .022, .02, BRONZE, round=.3), disc("tune_cap", [.085, .14, zf+.019], .012, .01, GOLD, round=.5),
           box("needle", [.085, .172, zf-.001], [.004, .034, .006], BRONZE_D, rotate=[0, 0, 0])]
    br += [grp(f"knob{i}", [disc("k", [0, 0, .008], .0135, .022, GOLD, round=.25), disc("s", [0, 0, 0], .017, .006, BRASS)], at=[.05+.038*i, .052, zf]) for i in range(3)]
    br.append(grp("lug", [box("plate", [.152, .2, 0], [.012, .05, .04], BRASS, round=.2), rod("strap", [.155, .2, 0], [.15, .272, 0], .0085, BRASS), rod("turn", [.15, .272, 0], [.128, .288, 0], .0085, BRASS),
                          disc("pivot", [.152, .2, .021], .011, .012, GOLD, round=.5), cyl("eye", [.122, .288, 0], .013, .016, GOLD, axis="x", round=.2)], mirror="x"))
    face = [disc("face", [.085, .14, zf-.006], .059, .008, CREAM)]
    for i in range(11):
        a = math.radians(-60+30*i)
        face.append(box(f"tick{i}", [.085+.046*math.cos(a), .14+.046*math.sin(a), zf-.0015], [.004, .01, .003], DARK, rotate=[0, 0, -60+30*i-90]))
    wd = [rod("grip", [-.125, .288, 0], [.125, .288, 0], .0125, "#4a271b", round_=.3)]
    return ("Mass: a rounded brown case with a domed top. Cut: the speaker recess and dial seat. Added: seven brass speaker bars, a round dial with bezel, needle and tuner, three knobs, a brass-ended carrying handle with a wood grip.",
            T("radio", ["portable radio", "wireless", "transistor radio", "receiver"], {"Plastic": M("bakelite", hollow=True), "Brass": M("brass", "polished"), "Porcelain": M("porcelain", "enamelled"), "Wood": M("lumber", "varnished")},
              setting=("home", "office"), style=["streamline"]),
            [L("Plastic", case, .25), L("Brass", br, .3, 1), L("Porcelain", face, .35), L("Wood", wd, .3)])


@design("tech/opera_glasses")
def opera_glasses():
    X, cy = .112, .075
    br, en, gl = [], [], []
    def zc(n, z, r, d, c, **k):
        return disc(n, [X, cy, z], r, d, c, **k)
    br.append(grp("tube", [grp("lip", [zc("o", .092, .075, .03, BRASS, round=.25), zc("i", .11, .06, .04, BRASS_D, mode="sub")]),
                           zring("front_bead", [X, cy, .075], .069, .006, GOLD), zc("mid", -.028, .058, .02, BRASS, round=.2),
                           zc("draw", -.062, .037, .05, BRASS), zc("eye", -.096, .05, .032, BRASS, round=.3),
                           grp("cup", [zc("o", -.118, .045, .022, BRASS, round=.3), zc("i", -.135, .028, .03, BRASS_D, mode="sub")])], mirror="x"))
    en.append(grp("barrels", [S("cylinder", "cone", [X, cy, .026], [.132, .104, .132], "#1d2420", axis="z"), zc("back", -.04, .052, .032, "#1d2420", round=.2)], mirror="x"))
    br[0]["children"] += []
    for i, z in enumerate((.04, -.034)):
        br.append(grp(f"bridge{i}", [box("plate", [0, cy+.052, z], [2*X, .014, .034], BRASS, round=.25),
                                     box("strap", [X-.022, cy+.045, z], [.05, .022, .034], BRASS, round=.3, mirror="x", blend=.012),
                                     S("cylinder", "waist", [0, cy+.052, z+.042], [.1, .05, .06], BRASS_D, mode="sub"),
                                     S("cylinder", "waist2", [0, cy+.052, z-.042], [.1, .05, .06], BRASS_D, mode="sub")]))
    br += [rod("spindle", [0, cy+.052, -.05], [0, cy+.052, .05], .009, BRASS),
           disc("wheel", [0, cy+.052, .002], .03, .026, GOLD, round=.15),
           grp("knurl", [box("k", [0, .031, 0], [.005, .008, .03], BRASS_D, mode="add")], at=[0, cy+.052, .002], repeat=None) if False else
           disc("wheel_line", [0, cy+.052, .002], .022, .03, BRASS_D)]
    gl.append(grp("lens", [S("cylinder", "front", [X, cy, .091], [.124, .008, .124], "#54707c", axis="z"), zc("eyelens", -.118, .03, .008, "#54707c")], mirror="x"))
    return ("Mass: two short flaring black barrels with brass rims, draw tubes and eye cups (mirror x), joined by two waisted brass bridges with a focus wheel between. Cut: the lenses sit deep. Modelled three times life size.",
            T("opera_glasses", ["theatre glasses", "binoculars", "lorgnette", "field glasses"], {"Brass": M("brass", "polished", hollow=True), "Enamel": M("enamel", hollow=True), "Glass": M("clear_glass")}, setting=("theatre",), scale=3),
            [L("Brass", br, .28, 1), L("Enamel", en, .12), L("Glass", gl, .04)])


# ---------------------------------------------------------------- furniture, second round
@design("furniture/ottoman_pattern")
def ottoman():
    W = .52
    wd = [box("frame", [0, .12, 0], [W-.02, .055, W-.02], WALNUT, round=.12),
          box("leg", [.215, .055, .215], [.06, .11, .06], WALNUT_D, round=.12, mirror="xz")]
    body_ = [box("seat", [0, .235, 0], [W-.02, .19, W-.02], CREAM, round=.22, bevel=.1),
             box("lid", [0, .375, 0], [W, .1, W], CREAM, round=.5, bevel=.1), ball("dome", [0, .375, 0], [W*.96, .15, W*.96], CREAM, blend=.05)]
    def groove(n, at, size, rot):
        return box(n, at, size, CREAM_D, mode="seam", blend=.009, rotate=rot)
    # top: eight grooves from the middle to the piping (four lines; the diagonals are longer, out to the corners)
    body_ += [groove(f"top{i}", [0, .44, 0], [.004, .1, .49 if i % 2 == 0 else .62], [0, 45*i, 0]) for i in range(4)]
    # sides: a fan of five from just above the lower cord, all ending at one height inside the face
    for i in range(4):
        ry = math.radians(90*i)
        for j, a in enumerate((-50, -26, 0, 26, 50)):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            r0, r1 = .022, .122/c
            u, y = -s*(r0+r1)/2, .178+c*(r0+r1)/2
            at = [u*math.cos(ry)+.25*math.sin(ry), y, -u*math.sin(ry)+.25*math.cos(ry)]
            # front and back roll about z, the two sides about x (a yaw would tip the groove out of its face)
            size, rot = ([.004, round(r1-r0, 4), .03], [0, 0, a]) if i % 2 == 0 else ([.03, round(r1-r0, 4), .004], [a, 0, 0])
            body_.append(groove(f"fan{i}{j}", rnd(at), size, rot))
    body_ += [box("gap", [0, .328, 0], [1, .006, 1], CREAM_D, mode="seam", blend=.008),
              loop("cord_lid", W-.014, W-.014, .334, .06, CREAM_D, blend=.004), loop("cord_top", W-.03, W-.03, .41, .08, CREAM_D, blend=.006),
              loop("cord_low", W-.028, W-.028, .15, .05, CREAM_D, blend=.004)]
    return ("Mass: a square padded stool with a domed cushion lid over a soft box, on a walnut frame with short square legs. Cut: eight grooves from the middle of the top to the piping, a symmetric fan of five on each side. Cord at the edges.",
            T("ottoman", ["footstool", "pouffe", "stool", "hassock"], {"Cloth": M("velvet"), "Wood": M("lumber", "varnished")}, mount="ground", setting=("home", "bedroom")),
            [L("Cloth", body_, .9), L("Wood", wd, .35)])


@design("furniture/bookrack")
def bookrack():
    X = .205
    end = [(-.13, 0), (.13, 0), (.13, .16), (.06, .27), (-.13, .27)]
    def bars(z0, z1, c, grow):
        # drawn in x-y like the board; clipped to the board's outline moved inward, so every end runs along an edge
        kids = [box(f"bar{i}", [off, .135, (z0+z1)/2], [.009+2*grow, .5, z1-z0], c, rotate=[0, 0, -36]) for i, off in enumerate((-.042, -.012, .018))]
        kids.append(poly("field", end, z0-.01, z1+.01, c, grow=-.022+grow, mode="intersect"))
        return grp("bars", [grp("flat", kids)], at=[X, 0, 0], rotate=[0, 0, 0])
    def turned90(z0, z1, c, grow):
        g = bars(z0, z1, c, grow); g["at"] = [0, 0, 0]
        return grp("side", [grp("t", [g], rotate=[0, 90, 0])], at=[X, 0, 0], mirror="x")
    groove = turned90(.012, .03, WALNUT_D, 0)
    groove["mode"] = "sub"
    wd = [grp("end", [grp("e", [poly("p", end, -.016, .016, WALNUT)], rotate=[0, 90, 0])], at=[X, 0, 0], mirror="x"),
          groove,
          box("back", [0, .128, -.062], [2*X, .2, .022], WALNUT_L, rotate=[-24, 0, 0]),
          box("shelf", [0, .074, .03], [2*X, .022, .17], WALNUT_L, rotate=[24, 0, 0]),
          box("lip", [0, .048, .108], [2*X, .04, .018], WALNUT)]
    br = [turned90(.012, .0168, BRASS, 0),
          grp("edge", [rod("t", [X, .27, .13], [X, .27, -.06], .007, BRASS), rod("s", [X, .27, -.06], [X, .16, -.13], .007, BRASS)], mirror="x")]
    return ("Mass: two walnut end boards with a cut corner holding a tilted shelf and back in a V, with a low front lip. Added: three slim brass bars inlaid nearly flush in each end, ending along the board's edges, and a brass top edge. Empty.",
            T("book_rack", ["bookrack", "book stand", "book trough", "book holder"], {"Wood": M("lumber", "varnished"), "Brass": M("brass", "polished")}, setting=("office", "library")),
            [L("Wood", wd, .35), L("Brass", br, .3, 1)])


def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco/props" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    out.write_text(json.dumps({"about": about+MARK, "tags": tags, "layers": layers}), encoding="utf-8")
    print(f"art_deco/props/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
