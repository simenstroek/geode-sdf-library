"""Art Deco furniture, batch ad_p2.
Usage: python tools/designs/ad_p2.py [name ...]   writes candidates/cNN.json (one new candidate, then reuses it)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from ro_p1 import turned, torus, spline
from ad_p1 import poly, rod, zring, disc, T, M

MARK = " (ad_p2)"
BRASS, BRASS_D, GOLD, BRONZE, BRONZE_D = "#b89446", "#8a6d32", "#cfa84c", "#8a6d3a", "#66502a"
WALNUT, WALNUT_D, WALNUT_L, LACQ = "#6b3f26", "#452818", "#82502f", "#222327"
LEATHER, LEATHER_D, LEATHER_L = "#8a4a28", "#6a361d", "#9c5830"
JADE, JADE_D, CREAM, CREAM_D = "#2f7560", "#235a4a", "#ded0ae", "#b59a6c"
MARBLE, MARBLE_D, CHROME, GLASS, RUBBER, MIRROR = "#3b3d44", "#2a2b31", "#c6cacf", "#a9c4c8", "#2c2a28", "#cdd8de"

D = {}
def design(n):
    def reg(f):
        D[n] = f; return f
    return reg


def loop(n, w, d, y, r, c, q=.012, at=(0, 0), **k):
    """Piping: a closed rounded rectangle of cord, w by d, corners of radius r, at height y."""
    pts = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in (a0, a0+45, a0+90):
            pts.append((at[0]+sx*(w/2-r)+r*math.cos(math.radians(a)), y, at[1]+sz*(d/2-r)+r*math.sin(math.radians(a)), q))
    return spline(n, pts+[pts[0], pts[1]], c, **k)


def cushion(n, at, w, h, d, c, pipe, sag=.09):
    """A full soft cushion: rounded slab swollen by an ellipsoid, a shallow sag on top, cord at both edges."""
    x, y, z = at
    return grp(n, [box("slab", [x, y, z], [w, h*.86, d], c, round=.45, bevel=.12), ball("swell", [x, y, z], [w*.97, h*1.16, d*.97], c, blend=h*.25),
                   ball("sag", [x, y+h*.86, z+d*.04], [w*.66, h*.6+h*sag, d*.66], c, mode="sub", blend=h*.3),
                   loop("cord_top", w-.012, d-.012, y+h*.27, min(w, d)*.13, pipe, at=(x, z), blend=.006),
                   loop("cord_low", w-.012, d-.012, y-h*.27, min(w, d)*.13, pipe, at=(x, z), blend=.006)])


# ---------------------------------------------------------------- cart, stands, tables
@design("bar_cart")
def bar_cart():
    X, Z = .36, .19; br = []; gl = []
    br.append(grp("post", [box("p", [X, .465, Z], [.024, .71, .024], BRASS, round=.15), box("collar", [X, .115, Z], [.032, .022, .032], GOLD, round=.2)], mirror="xz"))
    br.append(grp("handle", [rod("h", [X, .81, Z], [X+.07, .875, Z], .012, BRASS, mirror="z"),
                             rod("h2", [X+.07, .875, Z], [X+.105, .875, Z], .012, BRASS, mirror="z"),
                             rod("bar", [X+.1, .875, -Z-.008], [X+.1, .875, Z+.008], .014, GOLD)], mirror="x"))
    for i, y in enumerate((.23, .70)):
        for j, dy in enumerate((0, .085)):
            br.append(grp(f"rail{i}{j}", [box("x", [0, y+dy, Z], [2*X, .018, .016], BRASS, mirror="z"), box("z", [X, y+dy, 0], [.016, .018, 2*Z], BRASS, mirror="x")]))
        gl.append(box(f"tray{i}", [0, y+.006, 0], [2*X+.004, .012, 2*Z+.004], GLASS))
    wheels = []; parts = {}
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        x, z = sx*X, sz*Z; n = f"wheel_{i+1}"
        br.append(grp(f"fork{i}", [cyl("swivel", [x, .105, z], .016, .022, BRASS_D), box("crown", [x, .09, z], [.04, .014, .05], BRASS, round=.3),
                                   box("cheek", [x, .066, z+.02], [.03, .056, .008], BRASS), box("cheek2", [x, .066, z-.02], [.03, .056, .008], BRASS),
                                   rod("axle", [x, .048, z-.028], [x, .048, z+.028], .006, GOLD)]))
        wheels.append(L(f"Rubber_{n}", [disc("tyre", [x, .046, z], .046, .026, RUBBER, round=.6), disc("hub", [x, .046, z], .02, .03, "#5a544c", round=.3)], .7))
        parts[n] = {"layers": [f"Rubber_{n}"], "joint": "spin", "pivot": [x, .046, z], "axis": [0, 0, 1]}
    return ("Mass: four square brass posts, two glass trays each in a double rail, handles kicked out at both ends, four forked castors with rubber wheels.",
            T("cart", ["bar cart", "drinks trolley", "tea trolley", "serving cart"], {"Brass": M("brass", "polished"), "Glass": M("clear_glass"), **{f"Rubber_wheel_{i}": M("rubber") for i in range(1, 5)}},
              mount="ground", setting=("home", "tavern"), parts=parts),
            [L("Brass", br, .3, 1), L("Glass", gl, .08)]+wheels)


@design("stand_umbrella")
def umbrella_stand():
    R = .148; y0, y1 = .085, .535
    br = [torus("top", [0, .575, 0], R+.012, .012, GOLD), torus("top2", [0, .535, 0], R, .011, BRASS),
          torus("low", [0, .1, 0], R, .012, BRASS), torus("foot_band", [0, .055, 0], R+.012, .012, GOLD),
          grp("collar", [cyl("o", [0, .555, 0], R+.006, .04, BRASS), cyl("i", [0, .555, 0], R-.006, .1, BRASS, mode="sub")]),
          grp("skirt", [cyl("o", [0, .076, 0], R+.008, .048, BRASS), cyl("i", [0, .076, 0], R-.008, .1, BRASS, mode="sub")])]
    for i in range(8):
        for s in (1, -1):
            pts = []
            for k in range(9):
                t = k/8; a = 2*math.pi*i/8 + s*.62*math.sin(math.pi*t)**1
                pts.append((R*math.sin(a), y0+(y1-y0)*t, R*math.cos(a), .0105))
            br.append(spline(f"band{i}{'a' if s > 0 else 'b'}", pts, BRASS))
    for i in range(4):
        a = math.pi/4+math.pi/2*i; x, z = R*math.sin(a), R*math.cos(a)
        br.append(ball(f"foot{i}", [x, .022, z], [.044, .044, .044], GOLD))
        br.append(rod(f"ankle{i}", [x, .025, z], [x, .058, z], .013, BRASS))
    tray = [turned("pan", [(R-.015, .04), (R-.004, .048), (R-.004, .066)], CHROME), cyl("well", [0, .075, 0], R-.018, .04, "#8e9297", mode="sub")]
    tray.append(cyl("seat", [0, .048, 0], R+.002, .01, CHROME))
    return ("Mass: a round openwork stand of sixteen bent brass bands crossing in ogees between moulded rings, on four ball feet, with a lift-out steel drip tray. Empty.",
            T("umbrella_stand", ["umbrella holder", "stick stand", "cane stand", "hall stand"], {"Brass": M("brass", "polished"), "Steel_tray": M("steel")},
              setting=("home",), parts={"tray": {"layers": ["Steel_tray"], "joint": "loose"}}),
            [L("Brass", br, .3, 1), L("Steel_tray", tray, .35, 1)])


@design("table_pedestal_fluted")
def pedestal_table():
    mb = [cyl("top", [0, .735, 0], .43, .06, MARBLE, round=.08), cyl("neck", [0, .692, 0], .17, .035, MARBLE, round=.15),
          cyl("shaft", [0, .41, 0], .13, .57, MARBLE)]
    for i in range(16):
        a = math.pi*i/8
        mb.append(rod(f"flute{i}", [.14*math.sin(a), .15, .14*math.cos(a)], [.14*math.sin(a), .65, .14*math.cos(a)], .023, MARBLE_D, mode="sub"))
    mb += [cyl("torus", [0, .13, 0], .162, .036, MARBLE, round=.7), cyl("step3", [0, .098, 0], .19, .04, MARBLE, round=.12),
           cyl("step2", [0, .064, 0], .22, .036, MARBLE, round=.12), cyl("step1", [0, .025, 0], .25, .05, MARBLE, round=.12)]
    return ("Mass: a thick round black marble top on a fluted column over a stepped round foot. Cut: sixteen flutes.",
            T("table", ["pedestal table", "marble table", "round table", "cafe table"], {"Marble": M("marble", "polished")}, mount="ground", setting=("home", "palace")),
            [L("Marble", mb, .15)])


@design("table_side_stepped")
def side_table():
    br = [box("base1", [0, .018, 0], [.36, .036, .36], BRASS, round=.05), box("base2", [0, .046, 0], [.31, .024, .31], BRASS, round=.05),
          box("top_edge", [0, .572, 0], [.45, .03, .45], BRASS, round=.06), box("top_step", [0, .552, 0], [.41, .016, .41], BRASS_D, round=.08),
          box("shelf_edge", [0, .29, 0], [.405, .022, .405], BRASS, round=.08)]
    leg = [(.063, .05), (.112, .05), (.205, .55), (.115, .55)]
    legs = [poly("board", leg, .14, .175, BRASS)]
    for j, (xa, xb) in enumerate(((.08, .145), (.096, .175))):
        legs.append(rod(f"groove{j}", [xa, .06, .177], [xb, .54, .177], .005, BRASS_D, mode="sub"))
    br.append(grp("legs", legs, mirror="xz"))
    mb = [box("top", [0, .59, 0], [.42, .016, .42], MARBLE, round=.05), box("shelf", [0, .302, 0], [.385, .012, .385], MARBLE, round=.05)]
    return ("Mass: two square black marble shelves edged in brass, carried by four fluted brass legs fanning out from a stepped square base.",
            T("table", ["side table", "end table", "lamp table", "nightstand"], {"Brass": M("brass", "polished"), "Marble": M("marble", "polished")}, mount="ground", setting=("home", "bedroom")),
            [L("Brass", br, .3, 1), L("Marble", mb, .15)])


@design("table_round_brass")
def round_table():
    R, H, q = .35, .66, .19
    br = [grp("apron", [cyl("o", [0, H-.035, 0], R, .07, BRASS, round=.1), cyl("i", [0, H, 0], R-.028, .05, BRASS, mode="sub")]),
          torus("rim", [0, H-.004, 0], R-.008, .012, GOLD), torus("bead", [0, H-.048, 0], R, .006, GOLD),
          cyl("boss", [0, .17, 0], .032, .026, GOLD, round=.4)]
    br += [rod(f"stretch{i}", [-sx*q, .17, -q], [sx*q, .17, q], .0095, BRASS) for i, sx in enumerate((1, -1))]
    black = []
    for i, (x, z) in enumerate(((q, q), (-q, q), (q, -q), (-q, -q))):
        lg = turned(f"leg{i}", [(.014, .055), (.019, .16), (.025, .52), (.027, .57)], LACQ); lg["at"][0], lg["at"][2] = x, z; black.append(lg)
        ft = turned(f"foot{i}", [(.012, 0), (.017, .012), (.011, .032), (.016, .048), (.018, .062)], BRASS); ft["at"][0], ft["at"][2] = x, z; br.append(ft)
        br += [cyl(f"ring{i}", [x, .17, z], .024, .034, GOLD, round=.35), cyl(f"cap{i}", [x, .575, z], .033, .026, GOLD, round=.3),
               box(f"block{i}", [x, .605, z], [.05, .06, .05], BRASS, round=.12)]
        for k in range(2):
            black.append(rod(f"reed{i}{k}", [x+(.02 if k else 0)*(1 if x > 0 else -1), .2, z+(0 if k else .02)*(1 if z > 0 else -1)],
                             [x+(.028 if k else 0)*(1 if x > 0 else -1), .55, z+(0 if k else .028)*(1 if z > 0 else -1)], .006, "#3a3c42", mode="sub"))
    top = [cyl("top", [0, H-.012, 0], R-.016, .02, MARBLE, round=.1)]
    return ("Mass: a round black marble top in a moulded brass frame on four tapered black lacquer legs with brass feet and collars, braced by a crossed stretcher.",
            T("table", ["coffee table", "round table", "side table", "gueridon"], {"Brass": M("brass", "polished"), "Wood": M("lumber", "lacquered"), "Marble": M("marble", "polished")}, mount="ground"),
            [L("Brass", br, .3, 1), L("Wood", black, .15), L("Marble", top, .15)])


# ---------------------------------------------------------------- screen, stool, rack
@design("screen_deco")
def screen():
    W, a = .42, 26; dx = W*math.cos(math.radians(a)); br = []; wood = []
    def outline(n, g, z, c, **k):
        return grp(n, [box("a", [0, (.0+1.56-g)/2+g/2, 0], [W-2*g, 1.56-2*g, z], c), box("b", [0, 1.5, 0], [W-.12-2*g, .28-2*g, z], c),
                       box("c", [0, 1.56, 0], [W-.22-2*g, .26-2*g, z], c)], **k)
    for i in range(4):
        x = (i-1.5)*dx; turn = a if i % 2 else -a
        fr = [outline("o", 0, .036, BRASS), outline("i", .032, .1, BRASS_D, mode="sub"), box("feet_gap", [0, .03, 0], [W-.09, .12, .1], BRASS_D, mode="sub")]
        fr.append(box("sill", [0, .105, 0], [W-.02, .03, .034], BRASS))
        bars = []
        for y, s in ((.3, 1), (1.38, -1)):
            bars += [box("h1", [0, y, 0], [W-.04, .016, .026], BRASS), box("h2", [0, y-s*.075, 0], [.2, .016, .026], BRASS),
                     box("v1", [.1, y-s*.04, 0], [.016, .09, .026], BRASS, mirror="x"), box("v2", [.05, y-s*.12, 0], [.016, .1, .026], BRASS, mirror="x"),
                     box("h3", [0, y-s*.165, 0], [.116, .016, .026], BRASS)]
        bars.append(box("stile", [.145, .84, 0], [.012, 1.09, .026], BRASS, mirror="x"))
        br.append(grp(f"panel{i}", fr+bars, at=[x, 0, 0], rotate=[0, turn, 0]))
        wood.append(grp(f"field{i}", [outline("f", .024, .018, LACQ), box("gap", [0, .03, 0], [W-.08, .18, .1], LACQ, mode="sub")], at=[x, 0, 0], rotate=[0, turn, 0]))
    br += [cyl(f"hinge{i}{k}", [(i-1)*dx, y, (1 if i % 2 == 0 else -1)*W/2*math.sin(math.radians(a))], .014, .09, GOLD, round=.4)
           for i in range(3) for k, y in enumerate((.35, .85, 1.35))]
    return ("Mass: four tall panels set in a zigzag, stepped at the top corners, brass frames on short feet round black lacquer fields with fret bands. One piece.",
            T("screen", ["folding screen", "room divider", "partition", "dressing screen"], {"Brass": M("brass", "polished"), "Wood": M("lumber", "lacquered")}, mount="ground", setting=("home", "bedroom", "theatre")),
            [L("Brass", br, .3, 1), L("Wood", wood, .2)])


@design("ottoman_pattern")
def ottoman():
    W = .52
    wd = [box("frame", [0, .12, 0], [W-.02, .055, W-.02], WALNUT, round=.12),
          box("leg", [.215, .055, .215], [.06, .11, .06], WALNUT_D, cone=.0, round=.12, mirror="xz")]
    def cut(n, at, size, rot):
        return box(n, at, size, CREAM_D, mode="seam", blend=.011, rotate=rot)
    # quilted fans: rays from the middle of the lid, and from the foot of each side
    body = [box("seat", [0, .235, 0], [W-.02, .19, W-.02], CREAM, round=.22, bevel=.1),
            box("lid", [0, .375, 0], [W, .1, W], CREAM, round=.5, bevel=.1), ball("dome", [0, .375, 0], [W*.96, .15, W*.96], CREAM, blend=.05)]
    for i in range(4):
        for j, ang in enumerate((-48, -20, 20, 48)):
            body.append(box(f"q{i}{j}", [round((W/2-.01)*math.sin(math.pi*i/2), 4), .145, round((W/2-.01)*math.cos(math.pi*i/2), 4)], [.004, .7, .075], CREAM_D, mode="seam", blend=.011, rotate=[0, 90*i, ang]))
    body += [cut(f"top{i}", [0, .45, 0], [.004, .12, .9], [0, 22.5+45*i, 0]) for i in range(4)]
    body += [box("gap", [0, .328, 0], [1, .006, 1], CREAM_D, mode="seam", blend=.008),
             loop("cord_lid", W-.014, W-.014, .334, .06, CREAM_D, blend=.004), loop("cord_top", W-.03, W-.03, .41, .08, CREAM_D, blend=.006),
             loop("cord_low", W-.028, W-.028, .15, .05, CREAM_D, blend=.004)]
    return ("Mass: a square padded stool with a domed cushion lid over a soft box, on a walnut frame with short square legs. Cut: fan lines quilted into the cover. Cord at the edges.",
            T("ottoman", ["footstool", "pouffe", "stool", "hassock"], {"Cloth": M("velvet"), "Wood": M("lumber", "varnished")}, mount="ground", setting=("home", "bedroom")),
            [L("Cloth", body, .9), L("Wood", wd, .35)])


@design("bookrack")
def bookrack():
    X = .205
    end = [(-.13, 0), (.13, 0), (.13, .16), (.06, .27), (-.13, .27)]
    # drawn in x-y as (depth, height), then turned so that depth runs along -z
    wd = [grp("end", [grp("e", [poly("p", end, -.016, .016, WALNUT)], rotate=[0, 90, 0])], at=[X, 0, 0], mirror="x"),
          box("back", [0, .128, -.062], [2*X, .2, .022], WALNUT_L, rotate=[-24, 0, 0]),
          box("shelf", [0, .074, .03], [2*X, .022, .17], WALNUT_L, rotate=[24, 0, 0]),
          box("lip", [0, .048, .108], [2*X, .04, .018], WALNUT)]
    br = [grp("inlay", [rod("a", [X+.016, .025, .11], [X+.016, .23, -.05], .0065, BRASS), rod("b", [X+.016, .025, .075], [X+.016, .25, -.1], .0065, BRASS),
                        rod("c", [X+.016, .09, -.11], [X+.016, .15, .1], .0065, GOLD)], mirror="x"),
          grp("edge", [rod("t", [X, .27, .13], [X, .27, -.06], .007, BRASS), rod("s", [X, .27, -.06], [X, .16, -.13], .007, BRASS)], mirror="x")]
    return ("Mass: two walnut end boards with a cut corner holding a tilted shelf and back in a V, with a low front lip. Added: crossed brass strips on the ends and a brass edge. Empty.",
            T("book_rack", ["bookrack", "book stand", "book trough", "book holder"], {"Wood": M("lumber", "varnished"), "Brass": M("brass", "polished")}, setting=("office", "library")),
            [L("Wood", wd, .35), L("Brass", br, .3, 1)])


# ---------------------------------------------------------------- upholstery
@design("furn_club_armchair")
def armchair():
    le = [box("base", [0, .23, .005], [.6, .24, .76], LEATHER, round=.12),
          box("back", [0, .53, -.29], [.64, .56, .18], LEATHER, round=.6, rotate=[-8, 0, 0]),
          ball("crown", [0, .755, -.325], [.6, .2, .18], LEATHER, blend=.06), ball("lumbar", [0, .56, -.235], [.52, .34, .14], LEATHER, blend=.06),
          grp("arm", [box("wall", [.375, .32, .005], [.15, .42, .76], LEATHER, round=.15),
                      cyl("roll", [.388, .53, .02], .105, .74, LEATHER, axis="z", round=.25, blend=.03),
                      cyl("scroll_cut", [.388, .53, .405], .07, .04, LEATHER_D, axis="z", mode="sub", round=.3),
                      cyl("eye", [.388, .53, .378], .056, .03, LEATHER, axis="z", round=.7, blend=.004)], mirror="x"),
          grp("pipe", [zring("ring", [.388, .53, .392], .098, .011, LEATHER_D),
                       rod("in", [.305, .1, .385], [.305, .49, .385], .01, LEATHER_D), rod("out", [.445, .1, .385], [.445, .47, .385], .01, LEATHER_D)], mirror="x"),
          rod("front_cord", [-.3, .345, .385], [.3, .345, .385], .01, LEATHER_D)]
    seat = [cushion("seat", [0, .42, .085], .59, .15, .63, LEATHER_L, LEATHER_D, sag=.16)]
    nails = [grp("in", [ball("n", [.33, .292, .386], .019, GOLD)], repeat=lin(ny=9, sy=.043), mirror="x"),
             grp("out", [ball("n", [.42, .2705, .386], .019, GOLD)], repeat=lin(ny=8, sy=.043), mirror="x")]
    feet = [box("front", [.37, .06, .3], [.085, .12, .085], WALNUT_D, cone=.0, round=.2, mirror="x"),
            box("rear", [.37, .06, -.3], [.085, .12, .085], WALNUT_D, round=.2, mirror="x")]
    return ("Mass: a deep low club chair: fat back with a cambered crown, two rolled arms ending in scrolls, a loose full seat cushion with cord, on four short feet. Added: cord and brass nail heads on the arm fronts.",
            T("armchair", ["club chair", "leather chair", "easy chair", "lounge chair"], {"Leather": M("leather", "polished"), "Leather_cushion": M("leather", "polished"), "Brass": M("brass", "polished"), "Wood": M("lumber", "varnished")},
              mount="ground", setting=("home", "library", "office"), parts={"cushion": {"layers": ["Leather_cushion"], "joint": "loose"}}),
            [L("Leather", le, .45), L("Leather_cushion", seat, .45), L("Brass", nails, .3, 1), L("Wood", feet, .35)])


@design("furn_deco_sofa")
def sofa():
    ve = [box("base", [0, .235, 0], [1.68, .17, .8], JADE, round=.15),
          box("back", [0, .5, -.31], [1.68, .5, .17], JADE, round=.45)]
    # channelled back: nine full upright rolls
    ve += [box(f"channel{i}", [(i-4)*.182, .575, -.245], [.19, .46-.004*(i-4)**2, .13], JADE, round=.95, blend=.012) for i in range(9)]
    cush = []
    for i in range(3):
        cush.append(L(f"Velvet_cushion_{i+1}", [cushion("c", [(i-1)*.542, .39, .075], .535, .165, .66, JADE, JADE_D)], .9))
    wd = []
    for i, (x, h, d) in enumerate(((.868, .68, .86), (.944, .58, .89), (1.015, .47, .92))):
        wd.append(grp(f"step{i}", [box("slab", [x, (h+.08)/2, 0], [h-.08, .085, d], WALNUT if i % 2 == 0 else WALNUT_L, rotate=[0, 0, 90], bevel=.42, round=.08)], mirror="x"))
    wd.append(box("plinth", [0, .12, 0], [1.7, .07, .82], WALNUT, round=.1))
    br = [grp("shoe", [box("s", [.945, .04, .0], [.27, .08, .8], BRASS, round=.08)], mirror="x"),
          box("strip", [0, .122, .41], [1.66, .022, .012], BRASS, round=.3),
          grp("cap", [box("t", [.868, .684, 0], [.05, .012, .5], BRASS, round=.3)], mirror="x"),
          box("leg", [0, .045, .3], [.09, .09, .09], BRASS_D, round=.15, mirror="z")]
    return ("Mass: a long streamlined sofa: three full loose seat cushions, a low back of nine upright rolls, walnut arms in three steps with rounded shoulders, a walnut plinth. Added: brass shoes and strips.",
            T("sofa", ["couch", "settee", "lounge sofa", "three seater"], {"Velvet": M("velvet"), **{f"Velvet_cushion_{i}": M("velvet") for i in range(1, 4)}, "Wood": M("lumber", "varnished"), "Brass": M("brass", "polished")},
              mount="ground", setting=("home", "theatre"), style=["streamline"], parts={f"cushion_{i}": {"layers": [f"Velvet_cushion_{i}"], "joint": "loose"} for i in range(1, 4)}),
            [L("Velvet", ve, .9)]+cush+[L("Wood", wd, .3), L("Brass", br, .3, 1)])


@design("furn_streamline_bench")
def bench():
    le = [box("seat", [0, .39, 0], [1.5, .15, .54], LEATHER, round=.55, bevel=.1), ball("swell", [0, .395, 0], [1.62, .2, .53], LEATHER, blend=.04),
          box("trim", [0, .39, 0], [1.5, .3, .6], LEATHER, mode="intersect")]
    for i in range(7):
        for k, z in enumerate((-.09, .09)):
            x = (i-3)*.2
            le.append(ball(f"tuft{i}{k}", [x, .5, z], [.09, .08, .09], LEATHER_D, mode="sub", blend=.05))
            le.append(ball(f"button{i}{k}", [x, .457, z], [.032, .024, .032], LEATHER_D))
    le += [loop("cord_top", 1.49, .52, .43, .09, LEATHER_D, blend=.005), loop("cord_low", 1.49, .52, .345, .09, LEATHER_D, blend=.005)]
    # each end: a bowed bronze wall, the slice of a great ring, rounded over in side view, with a roll on top
    bow = grp("bow", [cyl("o", [.36, .37, 0], .52, .56, BRONZE, axis="z"), cyl("i", [.36, .37, 0], .45, .7, BRONZE, axis="z", mode="sub"),
                      box("clip", [1.04, .365, 0], [.59, .6, .57], BRONZE, rotate=[0, 0, 90], bevel=.55, mode="intersect")])
    ribs = grp("ribs", [cyl("o", [.36, .37, 0], .533, .56, GOLD, axis="z"), cyl("i", [.36, .37, 0], .5, .7, GOLD, axis="z", mode="sub"),
                        grp("bands", [box("b", [.87, .37, 0], [.3, .46, .028], GOLD), box("b2", [.87, .34, .11], [.3, .36, .028], GOLD, mirror="z")], mode="intersect")])
    br = [grp("end", [bow, ribs, cyl("roll", [.79, .65, 0], .036, .5, GOLD, axis="z", round=.6),
                      box("foot", [.8, .045, 0], [.15, .09, .6], BRONZE, round=.15)], mirror="x"),
          box("rail", [0, .295, 0], [1.66, .05, .5], BRONZE, round=.15),
          cyl("stretcher", [0, .11, 0], .022, 1.6, BRONZE_D, axis="x")]
    return ("Mass: a long buttoned leather seat between two bowed bronze ends with rolled tops and three raised bands each, on a bronze rail and stretcher. Cut: fourteen tufts.",
            T("bench", ["lobby bench", "banquette", "upholstered bench", "window seat"], {"Leather": M("leather", "polished"), "Bronze": M("bronze", "polished")}, mount="ground", setting=("theatre", "home"), style=["streamline"]),
            [L("Leather", le, .45), L("Bronze", br, .32, 1)])


# ---------------------------------------------------------------- cabinets
def door(x, y, w, h, z, pull_x):
    """A veneered door leaf with a raised inner panel, and its brass bar pull."""
    leaf = [box("leaf", [x, y, z], [w, h, .022], WALNUT_L), box("panel", [x, y, z+.012], [w-.07, h-.07, .008], WALNUT, round=.06)]
    pull = [rod("bar", [pull_x, y-.06, z+.038], [pull_x, y+.06, z+.038], .009, BRASS),
            grp("stud", [box("s", [pull_x, y+.045, z+.022], [.012, .012, .03], BRASS)]), box("stud2", [pull_x, y-.045, z+.022], [.012, .012, .03], BRASS)]
    return leaf, pull


def drawer(x, y, w, h, zf, depth, pw):
    """A drawer: front, open box behind it, brass pull."""
    wd = [box("front", [x, y, zf], [w, h, .022], WALNUT_L),
          grp("tray", [box("o", [x, y-.008, zf-depth/2], [w-.02, h-.035, depth], WALNUT), box("i", [x, y+.012, zf-depth/2], [w-.05, h-.035, depth-.035], WALNUT_D, mode="sub")])]
    br = [rod("bar", [x-pw/2, y, zf+.034], [x+pw/2, y, zf+.034], .009, BRASS), box("studs", [x+pw*.36, y, zf+.018], [.012, .012, .03], BRASS), box("studs2", [x-pw*.36, y, zf+.018], [.012, .012, .03], BRASS)]
    return wd, br


@design("sideboard_walnut")
def sideboard():
    zf, gap = .203, .005
    wd = [box("carcass", [0, .52, 0], [1.14, .64, .43], WALNUT, bevel=.22),
          box("top", [0, .86, .005], [1.2, .045, .47], WALNUT_L, bevel=.2, round=.25),
          box("moulding", [0, .212, .003], [1.155, .026, .44], WALNUT_D, bevel=.22, round=.4),
          box("doorway", [0, .435, zf], [.92, .42, .07], WALNUT_D, mode="sub"), box("inside", [0, .435, .02], [.9, .4, .32], WALNUT_D, mode="sub"),
          box("slot", [.232, .745, .06], [.456, .14, .36], WALNUT_D, mode="sub", mirror="x"),
          grp("apron", [box("a", [0, .185, .188], [1.02, .05, .03], WALNUT), cyl("scoop", [.25, .11, .188], .19, .1, WALNUT, axis="z", mode="sub")], mirror="x"),
          box("leg", [.515, .12, .165], [.075, .17, .075], WALNUT, rotate=[180, 0, 0], cone=.4, round=.12, mirror="xz"),
          grp("stile", [box("s", [.515, .52, zf+.012], [.012, .62, .012], WALNUT_D, mode="add")], mirror="x")]
    br = [box("shoe", [.515, .02, .165], [.05, .04, .05], BRASS, round=.35, mirror="xz")]
    layers, parts, tags = [], {}, {}
    for side, s in (("left", -1), ("right", 1)):
        leaf, pull = door(s*.23, .435, .46-2*gap, .42-2*gap, zf, s*.045)
        dw, db = drawer(s*.232, .745, .456-2*gap, .14-2*gap, zf+.004, .34, .14)
        for kind, a, b, joint in (("door", leaf, pull, {"joint": "hinge", "pivot": [s*.46, .435, .215], "axis": [0, 1, 0]}),
                                  ("drawer", dw, db, {"joint": "slide", "pivot": [s*.232, .745, zf], "axis": [0, 0, 1]})):
            n = f"{kind}_{side}"
            layers += [L(f"Wood_{n}", a, .25), L(f"Brass_{n}", b, .3, 1)]
            parts[n] = {"layers": [f"Wood_{n}", f"Brass_{n}"], **joint}
            tags.update({f"Wood_{n}": M("lumber", "varnished"), f"Brass_{n}": M("brass", "polished")})
    return ("Mass: a walnut carcass with rounded front corners under an overhanging top, on four tapered legs with brass shoes and a scalloped apron. Cut: two drawer slots over a doorway. Two drawers slide, two doors hinge.",
            T("sideboard", ["buffet", "cabinet", "credenza", "dresser"], {"Wood": M("lumber", "varnished"), "Brass": M("brass", "polished"), **tags}, mount="ground", setting=("home", "palace"), parts=parts),
            [L("Wood", wd, .25), L("Brass", br, .3, 1)]+layers)


@design("furn_vanity_dresser")
def vanity():
    zf = .19
    wd = [grp("block", [box("carcass", [.46, .32, 0], [.42, .48, .42], WALNUT, bevel=.28),
                        box("slot_hi", [.46, .437, .06], [.32, .19, .36], WALNUT_D, mode="sub"), box("slot_lo", [.46, .207, .06], [.32, .19, .36], WALNUT_D, mode="sub"),
                        box("plinth", [.46, .04, -.005], [.38, .08, .37], WALNUT_D, bevel=.28),
                        box("flute", [.652, .32, .19], [.012, .4, .012], WALNUT_D, mode="sub")], mirror="x"),
          box("bridge", [0, .2, -.02], [.52, .06, .36], WALNUT, round=.15), box("bridge_back", [0, .39, -.185], [.52, .4, .035], WALNUT)]
    top = [grp("tops", [box("t", [.46, .578, .005], [.45, .036, .45], MARBLE, bevel=.28, round=.2)], mirror="x"),
           box("shelf", [0, .236, -.015], [.52, .018, .34], MARBLE, round=.15)]
    cy = 1.02
    br = [zring("frame", [0, cy, -.18], .4, .026, BRASS), zring("bead", [0, cy, -.165], .368, .008, GOLD),
          disc("backing", [0, cy, -.19], .4, .026, BRASS_D),
          grp("fin", [box("f1", [.29, .73, -.19], [.045, .34, .035], BRASS, round=.1), box("f2", [.338, .685, -.19], [.04, .25, .032], BRASS, round=.1),
                      box("f3", [.38, .645, -.19], [.035, .17, .03], BRASS, round=.1)], mirror="x"),
          box("rail", [0, .59, -.19], [.56, .03, .045], BRASS, round=.2)]
    gl = [disc("glass", [0, cy, -.172], .372, .012, MIRROR)]
    layers, parts, tags = [], {}, {}
    i = 0
    for s in (-1, 1):
        for y in (.437, .207):
            i += 1; n = f"drawer_{i}"
            dw, db = drawer(s*.46, y, .31, .18, zf+.012, .32, .1)
            layers += [L(f"Wood_{n}", dw, .25), L(f"Brass_{n}", db, .3, 1)]
            parts[n] = {"layers": [f"Wood_{n}", f"Brass_{n}"], "joint": "slide", "pivot": [s*.46, y, zf], "axis": [0, 0, 1]}
            tags.update({f"Wood_{n}": M("lumber", "varnished"), f"Brass_{n}": M("brass", "polished")})
    return ("Mass: two low rounded drawer blocks with marble tops joined by a low shelf, and a great round mirror rising between three stepped brass fins a side. Cut: four drawer slots.",
            T("dressing_table", ["vanity", "vanity table", "dresser", "makeup table"], {"Wood": M("lumber", "varnished"), "Marble": M("marble", "polished"), "Brass": M("brass", "polished"), "Mirror": M("mirror_glass"), **tags},
              mount="ground", setting=("bedroom",), style=["streamline"], parts=parts),
            [L("Wood", wd, .25), L("Marble", top, .15), L("Brass", br, .3, 1), L("Mirror", gl, .05, 1)]+layers)


@design("furn_cocktail_bar")
def cocktail_bar():
    R, zc, half_w = 2.0, -1.75, 1.17
    def band(n, ro, ri, y0, y1, c, w=half_w, **k):
        """Slice of an upright ring: the curved front of the bar, its ends cut square at x = +-w."""
        return grp(n, [cyl("o", [0, (y0+y1)/2, zc], ro, y1-y0, c), cyl("i", [0, (y0+y1)/2, zc], ri, y1-y0+.2, c, mode="sub"),
                       box("w", [0, (y0+y1)/2, .0], [2*w, y1-y0+.2, 1.6], c, mode="intersect")], **k)
    wd = [band("body", R, R-.4, .09, 1.06, WALNUT), band("shelf_space", R-.13, R-.5, .18, .96, WALNUT_D, w=1.06, mode="sub"),
          band("shelf", R-.12, R-.39, .55, .58, WALNUT_L, w=1.07)]
    def on_arc(r, a, y): return [r*math.sin(a), y, zc+r*math.cos(a)]
    amax = math.asin((half_w-.03)/R)
    for i in range(23):
        a = -amax+2*amax*i/22
        wd.append(rod(f"rib{i}", on_arc(R, a, .17), on_arc(R, a, .94), .027, WALNUT_L, round_=0))
    wd.append(band("plinth", R-.035, R-.37, 0, .1, LACQ, w=1.14))
    top = [band("counter", R+.08, R-.47, 1.06, 1.12, MARBLE, w=half_w+.05)]
    cr = [band("chrome_low", R+.038, R-.02, .13, .175, CHROME, w=half_w+.004), band("chrome_mid", R+.038, R-.02, .935, .965, CHROME, w=half_w+.004),
          band("chrome_top", R+.038, R-.02, .995, 1.025, CHROME, w=half_w+.004), band("edge", R+.09, R+.06, 1.072, 1.096, CHROME, w=half_w+.055)]
    a1 = math.asin(1.1/(R+.16))
    cr.append(spline("foot_rail", [(*on_arc(R+.16, -a1+2*a1*i/10, .2), .025) for i in range(11)], CHROME))
    for i in range(5):
        a = -a1*.95+a1*.475*i
        cr.append(rod(f"bracket{i}", on_arc(R-.01, a, .145), on_arc(R+.16, a, .2), .016, CHROME))
    return ("Mass: a bowed bar counter: walnut front with 23 upright ribs, black marble top, three chrome bands and a foot rail on five brackets, black plinth. Cut: the shelf space behind, with one shelf. Bare.",
            T("bar", ["cocktail bar", "bar counter", "counter", "pub bar"], {"Wood": M("lumber", "varnished"), "Marble": M("marble", "polished"), "Steel": M("stainless_steel", "chromed")},
              mount="ground", setting=("tavern", "theatre"), style=["streamline"]),
            [L("Wood", wd, .28), L("Marble", top, .12), L("Steel", cr, .18, 1)])


def write(name):
    cdir = ROOT / "art_deco/props/furniture" / name / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = D[name]()
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    out.write_text(json.dumps({"about": about+MARK, "tags": tags, "layers": layers}), encoding="utf-8")
    print(f"art_deco/props/furniture/{name}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
