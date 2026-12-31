"""Grow sheet 32, rows 7-8: cheese boards, cheeses, salads, soups and a dip."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def at_(n, shapes, x, y, z, a=0, tilt=0, roll=0, **k):
    """Group at (x, y, z), turned by yaw a, after it tipped by tilt (about x) and roll (about z)."""
    if tilt or roll: shapes = [grp(n + "_t", shapes, rotate=[tilt, 0, roll])]
    return grp(n, shapes, at=P(x, y, z), rotate=[0, a, 0], **k)
def polar(r, deg): return r*cs(deg), r*sn(deg)


def wedge(n, R, h, ang, c, extra=()):
    """Cheese wedge: tip on the left at x = -R/2, long cut face to +z, rounded rind to +x, open angle ang."""
    zf = R*sn(ang)/2; x0 = -R/2; B = 3*R
    body = [cyl("round", [x0, h/2, zf], R, h, c, round=.05),
            bx("front", -B, B, -.02, h+.02, zf-B, zf, c, mode="intersect", blend=.0015),
            box("back", P(x0 + B/2*sn(ang), h/2, zf + B/2*cs(ang)), [B, h+.04, B], c, rotate=[0, ang, 0], mode="intersect", blend=.0015)]
    return grp(n, body + list(extra)), x0, zf


@piece("swiss_cheese")
def swiss_cheese():
    # wedge 14 cm long, 7 cm high, 9 cm at the rind
    C, D = "#f5dc8a", "#dcb861"
    R, h, A = .14, .07, 40
    zf = R*sn(A)/2; x0 = -R/2
    holes = []
    def hole(x, y, z, d): holes.append(ball(f"hole{len(holes)}", P(x, y, z), d, D, mode="sub", blend=.001))
    for x, y, d in [(-.036, .037, .014), (-.01, .055, .019), (-.006, .016, .012), (.02, .034, .022), (.043, .058, .01), (.052, .022, .015), (-.052, .012, .009)]:
        hole(x, y, zf + d*.14, d)
    for x, z, d in [(.0, .02, .016), (.034, .0, .02), (.046, .026, .009), (.038, -.025, .012), (-.026, .028, .008)]:
        hole(x, h + d*.16, z, d)
    for a, y, d in [(10, .04, .016), (27, .018, .012), (24, .055, .01)]:
        hole(x0 + (R+d*.14)*cs(a), y, zf - (R+d*.14)*sn(a), d)
    for x, y in [(x0+.004, .02), (.012, 0)]: hole(x, y, zf, .015)
    body, _, _ = wedge("wedge", R, h, A, C, holes)
    return "Wedge of Swiss cheese 14 cm: round holes on the cut faces, top and rind", [layer("Cheese", "cheese", [body], rough=.5)], {"mount": "surface", "setting": ["kitchen"]}


@piece("cheddar")
def cheddar():
    # wedge 14 cm long, 7.5 cm high, orange, with a waxed rind edge and a small break at the tip
    C, D = "#fbb23a", "#e8961f"
    R, h, A = .14, .075, 38
    zf = R*sn(A)/2; x0 = -R/2
    cuts = [box("break", P(x0+.001, .004, zf), [.016, .022, .016], C, rotate=[0, 40, 25], mode="sub", blend=.002),
            box("nick", P(.02, -.001, zf+.002), [.012, .007, .008], C, rotate=[0, 0, 20], mode="sub", blend=.002),
            grp("rind_line", [ring("groove", h-.012, h-.0108, R+.02, R-.0012, D)], at=P(x0, 0, zf), mode="sub")]
    body, _, _ = wedge("wedge", R, h, A, C, cuts)
    return "Wedge of cheddar 14 cm: sharp cut faces, curved rind end", [layer("Cheese", "cheese", [body], rough=.55)], {"mount": "surface", "setting": ["kitchen"]}


@piece("blue_cheese")
def blue_cheese():
    # wedge 13 cm long, 7 cm high; blue-green veins lie in the cut faces and the top
    C, V, V2, RD = "#f3edd4", "#4a7268", "#6f9283", "#ddc891"
    R, h, A = .13, .07, 44
    zf = R*sn(A)/2; x0 = -R/2
    cuts = [ball(f"crumb{i}", P(*p), d, C, mode="sub", blend=.002) for i, (p, d) in enumerate([
        ((x0+.012, h, zf), .016), ((x0, .03, zf), .012), ((-.02, 0, zf+.002), .014), ((-.012, h+.002, zf+.001), .011), ((.03, -.001, zf+.001), .01)])]
    body, _, _ = wedge("wedge", R, h, A, C, cuts)
    rind = grp("rind", [ring("skin", .002, h+.0006, R+.0008, R-.006, RD),
                        bx("front", -.3, .3, -.02, .2, -.3, -.0005, RD, mode="intersect"),
                        box("back", P(.2*sn(A), .04, .2*cs(A)), [.4, .2, .4], RD, rotate=[0, A, 0], mode="intersect")], at=P(x0, 0, zf))
    veins = []
    def blot(n, k, top):
        out = []
        for j, (du, dv, w, t, q) in enumerate(k):
            col = V if j % 3 else V2
            for m, (f, g, sw, st) in enumerate([(0, 0, .7, .55), (.45, .35, .4, .4), (-.4, -.15, .45, .3), (.1, -.55, .25, .35), (-.2, .5, .22, .22)]):
                u = du+(f*cs(q)-g*sn(q))*w; v = dv+(f*sn(q)+g*cs(q))*(w if top else w)
                size = [w*sw, .0016, max(t*st, .0022)] if top else [w*sw, max(t*st, .0022), .0016]
                out.append(ball(f"{n}_{j}_{m}", P(u, h, v) if top else P(u, v, zf), size, col, rotate=[0, -q-m*23, 0] if top else [0, 0, q+m*23]))
        return grp(n, out, blend=.0012)
    front = [(-.032, .03, .016, .006, 35), (-.024, .036, .006, .012, 10), (-.016, .022, .009, .004, -20), (-.006, .048, .018, .005, 25), (.004, .054, .006, .01, -35),
             (.008, .018, .02, .006, -25), (.017, .024, .007, .011, 15), (.028, .042, .014, .007, 40), (.038, .05, .008, .004, 0), (.04, .022, .011, .008, -40),
             (.048, .036, .006, .012, 20), (-.044, .018, .007, .004, 30), (.022, .06, .008, .004, 10)]
    top = [(-.012, .022, .014, .006, 30), (-.004, .016, .006, .01, 0), (.018, .006, .018, .006, -40), (.026, -.006, .007, .009, 20), (.036, .022, .012, .005, 15),
           (.038, -.024, .01, .006, 50), (.006, .032, .007, .004, -10), (.046, .006, .006, .004, 0)]
    veins = [blot("front", front, False), blot("top", top, True)]
    return "Wedge of blue cheese 13 cm: pale paste with blue veins, rind on the round end", [layer("Cheese", "cheese", [body, rind], rough=.6), layer("Cheese_veins", "cheese", veins, rough=.6)], \
        {"mount": "surface", "setting": ["kitchen"]}


@piece("slice_of_cheese")
def slice_of_cheese():
    # one processed slice 9 x 9 cm, folded over in a soft loop; 3 mm thick
    C, C2 = "#f7bd35", "#f4b22a"
    t = .003
    low = at_("lower", [bx("sheet", -.046, .036, 0, t, -.044, .044, C2, round=.3)], -.002, 0, 0, -9)
    loop = grp("loop", [cyl("out", [.03, .0125, 0], .0125, .088, C, axis="z"), cyl("in", [.03, .0125, 0], .0125-t, .12, C, axis="z", mode="sub"),
                        bx("keep", .03, .08, -.02, .05, -.06, .06, C, mode="intersect")])
    x1, y1, x2, y2 = .031, .0235, -.038, .0052
    a = math.degrees(math.atan2(y1-y2, x1-x2)); L = math.dist((x1, y1), (x2, y2))
    top = [box("top", P((x1+x2)/2, (y1+y2)/2, 0), P(L+.002, t, .088), C, rotate=[0, 0, a]),
           grp("curl", [cyl("o", [-.0385, .0068, 0], .0048, .088, C, axis="z"), cyl("i", [-.0385, .0068, 0], .0022, .12, C, axis="z", mode="sub"), bx("k", -.06, -.0385, -.02, .03, -.06, .06, C, mode="intersect")])]
    return "Folded slice of cheese, its fold standing in a soft loop", [layer("Cheese", "cheese", [low, grp("fold", [loop, *top, cyl("corners", [0, .02, 0], .062, .08, C, mode="intersect", blend=.004)], blend=.001)], rough=.35)], {"mount": "surface", "setting": ["kitchen"]}


def basil(n, x, y, z, a, s=1.0, tilt=0, c="#4fa63c"):
    """Broad basil leaf, pointed, cupped, with a middle vein; stem end at the origin, tip to +x."""
    k = [ball("blade", [.022*s, 0, 0], [.044*s, .006*s, .026*s], c), ball("tip", [.038*s, .001*s, 0], [.022*s, .004*s, .011*s], c, blend=.006*s),
         rod("vein", [0, .0022*s, 0], [.038*s, .0032*s, 0], .0011*s, "#7fb559", round_=1),
         rod("stalk", [-.006*s, 0, 0], [.006*s, 0, 0], .0017*s, "#5c9a3c", round_=1)]
    return at_(n, k, x, y, z, a, roll=tilt)


@piece("mozzarella")
def mozzarella():
    # plate 16 cm, a ball 8 cm across with its pinched knot, one slice cut off it, basil
    M, I, C, B = "#f7f5ee", "#fbf8ec", "#eeeae0", "#a98a62"
    plate_ = [lathe("plate", [0, 0, 0], [[.052, 0], [.058, .004], [.074, .012], [.081, .02]], C),
              lathe("well", [0, 0, 0], [[.055, .009], [.07, .015], [.0775, .023]], C, mode="sub"), torus("lip", [0, .0198, 0], .079, .0022, B)]
    knob = [ball("ball", [-.008, .038, -.014], [.084, .068, .08], M), ball("belly", [-.008, .028, -.014], [.09, .046, .086], M, blend=.014),
            ball("knot", [-.008, .068, -.013], [.022, .012, .02], M, blend=.012),
            ball("dimple", [-.006, .076, -.011], [.009, .008, .009], M, mode="sub", blend=.006),
            box("fold", P(.006, .072, .004), [.03, .006, .004], M, rotate=[35, -40, -20], mode="sub", blend=.006, round=.8),
            box("cut", P(-.008-.068*.71, .04, -.014+.068*.71), [.06, .12, .12], I, rotate=[0, 45, 0], mode="sub", blend=.001),
            bx("sit", -.08, .08, -.02, .009, -.09, .07, M, mode="sub")]
    piece_ = at_("slice", [ball("round", [0, 0, 0], [.058, .05, .016], I), bx("flat_a", -.04, .04, -.04, .04, .0058, .02, I, mode="sub", blend=.001),
                           bx("flat_b", -.04, .04, -.04, .04, -.02, -.0058, I, mode="sub", blend=.001)], -.036, .0165, .033, 25, tilt=-78)
    leaves = [basil("leaf1", .03, .017, .032, -6, 1.25, 22), basil("leaf2", .03, .019, .032, 62, 1.1, 34), basil("leaf3", .03, .022, .032, -78, .85, 34), basil("leaf4", .03, .022, .032, 196, .65, 42),
              rod("stem", [.03, .008, .032], [.03, .022, .032], .0022, "#5c9a3c", round_=1)]
    return "Mozzarella ball on a small plate with a cut slice and basil", [layer("Ceramic", "ceramic", plate_, finish="glazed"), layer("Cheese", "cheese", [grp("mozzarella", knob), piece_], rough=.3),
        layer("Herb", "herb", leaves)], {"mount": "surface", "setting": ["kitchen"]}


@piece("string_cheese")
def string_cheese():
    # stick 2.4 cm thick, 15 cm long, the front half pulled into strands
    C, D = "#f8edc4", "#efdfa8"
    r = .0125
    stick = grp("stick", [rod("log", [0, r, -.075], [0, r, .006], r, C, round_=.12),
                          grp("grain", [rod("line", [r*.99, 0, -.072], [r*.99, 0, 0], .0009, D, round_=1)], at=[0, r, 0], mode="seam", blend=.001),
                          *[rod(f"ridge{i}", P(r*.93*cs(q), r+r*.93*sn(q), -.068), P(r*.93*cs(q), r+r*.93*sn(q), 0), .0009, D, mode="sub") for i, q in enumerate((35, 80, 130, 175))]])
    def strand(n, pts, c): return spl(n, pts, c, blend=.0002)
    S_ = [strand("a", [[-.006, .015, -.004, .007], [-.012, .009, .026, .0055], [-.031, .0048, .046, .0046], [-.052, .0046, .056, .0042]], C),
          strand("b", [[-.002, .008, -.004, .007], [-.006, .0062, .028, .0062], [-.016, .006, .052, .0058], [-.022, .0058, .073, .0054]], C),
          strand("c", [[.004, .017, -.004, .0065], [.003, .012, .026, .0052], [.000, .0046, .05, .0042], [.002, .0042, .078, .0038]], D),
          strand("d", [[.006, .009, -.004, .006], [.011, .006, .024, .0048], [.02, .0042, .046, .004], [.022, .004, .068, .0036]], C),
          strand("e", [[.005, .014, -.004, .0055], [.015, .009, .018, .0042], [.031, .004, .033, .0036], [.042, .0036, .046, .0032]], D)]
    return "String cheese stick, one end peeled into strands", [layer("Cheese", "cheese", [stick, fine("strands", S_, 10)], rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


def cracker_round(n, x, y, z, r, c="#e8b766", rim="#d3974a"):
    k = [cyl("disc", [0, .0035, 0], r, .007, c, round=.3), torus("edge", [0, .0042, 0], r-.0035, .0028, rim),
         *[ball(f"dock{i}", P(a*r, .0074, b*r), .0042, rim, mode="sub") for i, (a, b) in enumerate([(0, 0), (.45, .1), (-.45, -.1), (.1, -.46), (-.12, .46), (.36, -.32), (-.36, .32)])]]
    return grp(n, k, at=P(x, y, z))


def cracker_square(n, x, y, z, s, a, c="#edc174", d="#c98f44"):
    k = [bx("plate", -s/2, s/2, 0, .007, -s/2, s/2, c, round=.25),
         grp("scallop", [cyl("nick", [0, .004, s/2+.0022], .0028, .02, d)], mode="sub", repeat=lin(4, 1, 1, s/4.2)),
         grp("scallop2", [cyl("nick", [0, .004, -s/2-.0022], .0028, .02, d)], mode="sub", repeat=lin(4, 1, 1, s/4.2)),
         *[ball(f"dock{i}", P(u*s, .0074, v*s), .0042, d, mode="sub") for i, (u, v) in enumerate([(-.32, -.32), (.32, -.32), (-.32, .32), (.32, .32), (-.34, 0), (.34, 0)])]]
    return at_(n, k, x, y, z, a)


def board_round(n, x, z, hx, hz, h, c, d):
    """Board with rounded corners and a handle with a hole toward -z."""
    return grp(n, [bx("plank", x-hx, x+hx, 0, h, z-hz, z+hz, c, round=.3),
                   bx("neck", x-.018, x+.018, 0, h, z-hz-.04, z-hz+.01, c, blend=.012),
                   cyl("grip", [x, h/2, z-hz-.045], .026, h, c, round=.25, blend=.008),
                   cyl("hole", [x, h/2, z-hz-.05], .008, .06, d, mode="sub", blend=.001)])


@piece("cheese_and_crackers")
def cheese_and_crackers():
    # board 18 x 24 cm plus handle; two square crackers with cheese in front, round ones behind
    W, D, Y, Y2 = "#a96a37", "#7e4a24", "#f8bd30", "#efae1e"
    h = .018
    board = board_round("board", 0, 0, .09, .112, h, W, D)
    crackers = [cracker_round("round1", -.028, h-.0004, -.064, .037), cracker_round("round2", .036, h-.0004, -.052, .037),
                cracker_round("round3", .036, h+.0063, -.042, .037),
                cracker_square("square1", -.033, h-.0004, .018, .064, 8), cracker_square("square2", .022, h+.0064, .052, .064, -12)]
    cheese = [at_("slice1", [bx("s", -.024, .024, 0, .009, -.022, .022, Y, round=.15)], -.034, h+.0062, .014, 14),
              at_("slice2", [bx("s", -.025, .025, 0, .009, -.024, .024, Y, round=.15)], .022, h+.013, .052, -8)]
    support = cracker_square("square3", .034, h-.0004, .044, .06, 4)
    return "Cheese and crackers on a small wooden board with a handle", [layer("Wood", "lumber", [board], finish="varnished"),
        layer("Bread", "bread", crackers+[support], rough=.8), layer("Cheese", "cheese", cheese, rough=.4)], {"mount": "surface", "setting": ["kitchen"]}


def salami(n, x, y, z, a, r, roll, c, rim, fat="#ecc2b4"):
    k = [cyl("casing", [0, 0, 0], r, .0042, rim, round=.3), cyl("meat", [0, .0004, 0], r-.0028, .0048, c, round=.2),
         *[ball(f"fat{i}", P(u*r, .0024, v*r), [.0055, .0018, .0046], fat) for i, (u, v) in enumerate([(.4, .2), (-.3, .42), (-.42, -.22), (.12, -.46), (.02, .08)])]]
    return at_(n, k, x, y, z, a, roll=roll)


def ham(n, x, y, z, a, c, f="#f4d3c6"):
    """Thin round slice folded over: fold at -x, the upper half lifted toward +x."""
    def half(nm, y0, roll, r):
        return grp(nm, [cyl("d", [0, 0, 0], r, .0038, c, round=.4), bx("h", 0, .05, -.01, .01, -.05, .05, c, mode="intersect"),
                        rod("fat", [.004, .0018, .012], [r*.82, .0018, .006], .0012, f, round_=1), rod("fat2", [.006, .0018, -.014], [r*.6, .0018, -.011], .001, f, round_=1)],
                   at=[-.022, y0, 0], rotate=[0, 0, roll])
    k = [half("lower", 0, 1, .044), half("upper", .0095, 8, .039), cyl("fold", [-.022, .0047, 0], .0062, .05, c, axis="z", round=.8, blend=.004),
         ball("wave", [-.002, .0095, -.012], [.026, .008, .016], c, blend=.007)]
    return at_(n, k, x, y, z, a)


@piece("charcuterie_board")
def charcuterie_board():
    # round board 30 cm with a handle; fans of salami, folded ham, cheese slices and a wedge around a dish of olives
    W, D = "#a5662f", "#7a461f"
    h = .02; R = .15
    board = grp("board", [cyl("round", [0, h/2, 0], R, h, W, round=.18), bx("neck", -.022, .022, 0, h, -R-.045, -R+.02, W, blend=.014),
                          cyl("grip", [0, h/2, -R-.05], .028, h, W, round=.25, blend=.008), cyl("hole", [0, h/2, -R-.056], .009, .06, D, mode="sub", blend=.001)])
    dish = [shell("dish", [[.034, h-.0005], [.042, h+.006], [.046, h+.028]], .0045, "#a9adae", floor=.005)]
    olives = [at_(f"olive{i}", [ball("o", [0, 0, 0], [.027, .021, .021], "#7d7a22" if i % 3 else "#5d5a1c"), ball("pit", [.0128, 0, 0], .006, "#3f3a12", mode="sub")],
                  *([x, h+y, z]), a, roll=ro) for i, (x, y, z, a, ro) in enumerate([
        (-.02, .016, -.008, 20, 12), (.006, .016, -.022, 100, -10), (.022, .017, .006, -40, 15), (-.004, .016, .022, 60, 0), (-.022, .017, .016, 160, -12), (.001, .029, -.001, -20, 20)])]
    sal = []
    for i, th in enumerate((48, 76, 104, 132)):
        x, z = polar(.102, th); sal.append(salami(f"salami{i}", x, h+.004+i*.0016, z, -th, .034, 0, "#b23a34", "#e3b9a5"))
    for i, th in enumerate((293, 309, 325, 341)):
        x, z = polar(.108, th); sal.append(salami(f"dark{i}", x, h+.003+i*.0018, z, -th, .027, 0, "#86262a", "#5f1c20"))
    hams = []
    for i, th in enumerate((156, 180, 204, 228)):
        x, z = polar(.101, th); hams.append(ham(f"ham{i}", x, h+.0035+i*.001, z, 180-th+(i % 2)*14-7, "#cd6a5c" if i % 2 else "#c4584e"))
    slices = []
    for i, th in enumerate((-4, 9, 22, 35)):
        x, z = polar(.096, th); slices.append(at_(f"cheese{i}", [bx("s", -.038, .038, 0, .007, -.012, .012, "#f6d77a" if i % 2 else "#f9e092", round=.2)], x, h-.0004+i*.0022, z, -th))
    w, _, _ = wedge("wedge", .082, .042, 44, "#f7d367")
    w = grp("wedge_at", [w], at=P(.006, h-.0004, -.092), rotate=[0, -105, 0])
    return "Charcuterie board: salami, folded ham, cheese and a dish of olives on a round wooden board", [layer("Wood", "lumber", [board], finish="varnished"),
        layer("Steel", "stainless_steel", dish, rough=.45), layer("Fruit", "fruit", olives, rough=.3), layer("Pork", "pork", sal+hams, rough=.55), layer("Cheese", "cheese", slices+[w], rough=.45)], \
        {"mount": "surface", "setting": ["kitchen"]}


# --- bowls ---
def soup_bowl(c, lip=None):
    """Soup bowl 15 cm, 6.4 high, wall 6 mm; soup stands at y = .055."""
    k = [shell("bowl", [[.038, 0], [.042, .007], [.062, .021], [.0735, .043], [.076, .064]], .006, c, floor=.01), torus("lip", [0, .064, 0], .073, .0033, lip or c)]
    return k


def soup_body(c, y=.055):
    return lathe("soup", [0, 0, 0], [[.034, .0095], [.056, .023], [.0668, .041], [.0695, y]], c)


def soup_tags(y=.055, what="stew"): return {"mount": "surface", "setting": ["kitchen"], "sockets": {"soup": {"for": what, "at": [0, y, 0], "size": .135}}}


def leaflet(n, x, y, z, a, c, d=.011):
    """Small chopped herb bit."""
    return at_(n, [ball("a", [0, 0, 0], [d, .0032, d*.55], c), ball("b", [d*.2, 0, d*.28], [d*.6, .003, d*.4], c, blend=.001)], x, y, z, a)


@piece("tomato_soup")
def tomato_soup():
    W, T = "#f4f2ed", "#c93b1d"
    y = .055
    swirl = [[.03*cs(q)*(1-q/900), y+.0006, .03*sn(q)*(1-q/900)] for q in range(20, 330, 30)]
    body = [grp("soup_g", [soup_body(T), bent("swirl", swirl, .0024, "#e0612f", f=.01, seg=2, mode="seam", blend=.0016)])]
    body = [soup_body(T), grp("cream", [bent("swirl", [[x*1.45, y-.0009, z*1.45] for x, _, z in swirl], .0018, "#e8764a", f=.012, seg=2)])]
    leaves = [basil("leaf1", 0, y+.003, 0, 5, .8, 14), basil("leaf2", 0, y+.003, 0, 150, .75, 14), basil("leaf3", 0, y+.004, 0, 85, .55, 28), basil("leaf4", 0, y+.004, 0, -80, .45, 30)]
    return "Bowl of tomato soup with basil", [layer("Porcelain", "porcelain", soup_bowl(W), finish="glazed"), layer("Vegetable", "vegetable", body, rough=.25), layer("Herb", "herb", leaves)], soup_tags()


@piece("chicken_noodle_soup")
def chicken_noodle_soup():
    W, Bq, N = "#f4f2ed", "#dca92f", "#f9e7a8"
    y = .055
    noodles = []
    paths = [[(-.052, .0), (-.03, -.02), (-.012, -.004), (.008, -.022)], [(-.032, .036), (-.022, .012), (.0, .022), (.014, .004)], [(.012, -.05), (.026, -.032), (.012, -.012), (.032, .002)],
             [(.05, -.016), (.03, -.006), (.036, .02), (.018, .034)], [(-.004, .052), (.01, .032), (-.008, .012), (.004, -.008)], [(-.044, -.028), (-.02, -.036), (-.008, -.018), (-.026, -.004)],
             [(.052, .022), (.036, .038), (.014, .048)], [(-.056, .018), (-.038, .012), (-.036, -.01), (-.05, -.022)], [(-.012, -.054), (-.02, -.04), (.002, -.034)], [(-.03, .048), (-.04, .03), (-.02, .026)]]
    for i, p in enumerate(paths):
        noodles.append(bent(f"noodle{i}", [(x, y+.0008+(.0036 if (j+i) % 2 else 0)+(i % 3)*.0007, z) for j, (x, z) in enumerate(p)], .0029, N, f=.014, seg=3))
        noodles.append(bent(f"ribbon{i}", [(-z*.93, y+.0002+(j % 2)*.0028, x*.93) for j, (x, z) in enumerate(p)], .0026, "#f3dc92", f=.014, seg=2))
    carrots = []
    for i, (x, z, a) in enumerate([(-.027, -.008, 10), (.03, -.018, 70), (.02, .022, 200), (-.008, .036, 320), (-.046, .02, 130), (.004, -.038, 250)]):
        carrots.append(at_(f"carrot{i}", [cyl("c", [0, 0, 0], .0095, .007, "#ef7c1d", round=.25), bx("flat", -.02, .02, -.01, .01, .005, .03, "#ef7c1d", mode="sub"), cyl("core", [0, .0032, 0], .0045, .0022, "#f59a3a")], x, y+.005, z, a, tilt=8))
    chicken = [at_(f"chicken{i}", [box("c", [0, 0, 0], [.019, .012, .015], "#f3d9ad", round=.6)], x, y+.003, z, a) for i, (x, z, a) in enumerate([(.044, .006, 30), (-.018, .016, -20), (.004, -.014, 60)])]
    green = [leaflet(f"herb{i}", x, y+.0085, z, i*67, "#4b8b2d") for i, (x, z) in enumerate([(-.006, .004), (.024, -.036), (-.038, -.012), (.04, .03), (-.02, .032), (.012, .012), (-.012, -.03)])]
    return "Chicken noodle soup: golden broth with noodles, carrot and chicken", [layer("Porcelain", "porcelain", soup_bowl(W), finish="glazed"), layer("Vegetable", "vegetable", [soup_body(Bq), *carrots], rough=.25),
        layer("Dough", "dough", noodles, rough=.4), layer("Poultry", "poultry", chicken), layer("Herb", "herb", green)], soup_tags()


def mushroom_slice(n, x, y, z, a, s=1.0):
    """Lengthwise slice of a mushroom lying flat: domed cap with a brown skin and a flared stalk toward +z."""
    def form(nm, c, g, dy, h):
        return grp(nm, [cyl("cap", [0, dy, 0], .021*s+g, h, c, round=.3), bx("under", -.04, .04, -.01, .03, .001*s+g*.3, .05, c, mode="sub", blend=.002),
                        ball("gap", [-.012*s, dy, .005*s], .011*s-g*1.4, c, mode="sub"), ball("gap2", [.012*s, dy, .005*s], .011*s-g*1.4, c, mode="sub"),
                        bx("stalk", -.0065*s-g, .0065*s+g, dy-h/2, dy+h/2, -.008*s, .022*s+g, c, round=.45, blend=.004),
                        ball("foot", [0, dy, .019*s], [.017*s+2*g, h, .01*s+2*g], c, blend=.004)])
    gills = [rod("gill", [-.014*s, .0088, -.001*s], [.014*s, .0088, -.001*s], .0014, "#9c7450", round_=1)]
    return at_(n, [form("skin", "#7a4c2c", .0028, 0, .007), form("flesh", "#ecd8b4", 0, .0008, .0078), *gills], x, y, z, a)


@piece("mushroom_soup")
def mushroom_soup():
    C, L, Sp = "#d8cdb8", "#9a7350", "#d9bd92"
    y = .055
    slices = [mushroom_slice("slice1", -.012, y+.0025, .002, 38, 1.15), mushroom_slice("slice2", .015, y+.004, -.016, -12, 1.05)]
    bits = [at_(f"bit{i}", [ball("b", [0, 0, 0], [.012, .005, .008], "#b89469")], x, y, z, i*71) for i, (x, z) in enumerate([(.038, .022), (-.042, -.016), (.012, .044), (-.028, .036)])]
    green = [leaflet(f"herb{i}", x, y+.0008, z, i*53, "#54802f", .0085) for i, (x, z) in enumerate([(.022, .022), (.032, .012), (-.036, .016), (-.022, -.032), (.044, -.012), (.0, .034), (-.008, -.044), (.02, -.046), (-.046, .0)])]
    return "Cream of mushroom soup with mushroom slices and herbs, in a stoneware bowl", [layer("Ceramic", "ceramic", soup_bowl(C, L), finish="glazed"), layer("Vegetable", "vegetable", [soup_body(Sp), *slices, *bits], rough=.3),
        layer("Herb", "herb", green)], soup_tags()


@piece("onion_soup")
def onion_soup():
    W, Br, O = "#f4f2ed", "#8c4712", "#dca65c"
    y = .054
    onions = []
    spots = [(-.046, .006, 20), (-.03, .042, 100), (.002, .052, 170), (.042, .03, 240), (.052, -.008, 300), (.026, -.046, 10), (-.014, -.052, 80), (-.046, -.028, 150), (-.038, .02, 250), (.024, .044, 40)]
    for i, (x, z, a) in enumerate(spots):
        pts = [(.011*cs(q), 0, .011*sn(q)) for q in (-70, -25, 20, 65)]
        onions.append(at_(f"onion{i}", [bent("strip", pts, .0024, O if i % 3 else "#c4843a", f=.008, seg=2)], x, y+.0006, z, a))
    # toasted bread slice with the cut outline of a baguette, cheese melted over it
    def slab(n, g, y0, y1, c, r):
        return grp(n, [cyl("a", [-.014, (y0+y1)/2, 0], .029+g, y1-y0, c, round=r), cyl("b", [.018, (y0+y1)/2, 0], .025+g, y1-y0, c, round=r, blend=.012)])
    bread = at_("bread", [slab("crust", 0, 0, .016, "#a8601f", .35), slab("crumb", -.0055, .006, .0174, "#e09a3c", .3)], 0, y-.002, 0, 30, tilt=5)
    melt = [ball(f"m{i}", P(x, .0165, z), [w, .0045, d], "#f0c35c", blend=.005) for i, (x, z, w, d) in enumerate([(-.02, .004, .036, .04), (-.004, -.008, .034, .026), (.004, .012, .028, .024), (.02, -.002, .032, .034)])]
    melt += [ball(f"drip{i}", P(x, .012, z), [.009, .012, .009], "#f0c35c", blend=.006) for i, (x, z) in enumerate([(-.01, .026), (.036, .006)])]
    melt += [ball(f"toast{i}", P(x, .0182, z), [w, .0028, w*.7], "#c9822c", rotate=[0, i*47, 0]) for i, (x, z, w) in enumerate([(-.026, .008, .011), (-.012, -.006, .008), (.0, .012, .01), (.016, -.01, .012), (.026, .008, .008), (-.008, .002, .005), (.012, .006, .006)])]
    cheese = at_("cheese", melt, 0, y-.002, 0, 30, tilt=5)
    green = [leaflet(f"herb{i}", x, y+.019, z, i*97, "#5d7d2c", .007) for i, (x, z) in enumerate([(-.006, .006), (.016, -.008), (-.022, .006)])]
    return "French onion soup: dark broth with onion, a toasted bread slice under melted cheese", [layer("Porcelain", "porcelain", soup_bowl(W), finish="glazed"), layer("Vegetable", "vegetable", [soup_body(Br, y), *onions], rough=.25),
        layer("Bread", "bread", [bread]), layer("Cheese", "cheese", [cheese], rough=.35), layer("Herb", "herb", green)], soup_tags(y)


@piece("french_onion_dip")
def french_onion_dip():
    # small stoneware bowl 13 cm, thick dip with a swirl, two crisps stuck in at the back
    C, L, D = "#d6cbb6", "#97734f", "#f1e9d3"
    bowl = [shell("bowl", [[.036, 0], [.04, .007], [.056, .02], [.065, .038], [.066, .056]], .006, C, floor=.01), torus("lip", [0, .056, 0], .063, .0033, L)]
    swirl = [((.046-.038*q/660)*cs(q), .056+.012*q/660, (.046-.038*q/660)*sn(q)) for q in range(0, 661, 44)]
    body = grp("dip", [lathe("fill", [0, 0, 0], [[.032, .0095], [.052, .025], [.0595, .05], [.056, .0545], [.03, .06], [.008, .063]], D),
                       bent("swirl", swirl, .0062, D, f=.012, seg=2, blend=.008),
                       bent("furrow", [(x*.78, y+.0065, z*.78) for x, y, z in swirl[1:]], .0028, D, f=.012, seg=2, mode="sub", blend=.004),
                       ball("peak", [.002, .069, .0], [.02, .016, .018], D, blend=.01)])
    def crisp(n, x, y, z, a, tilt, r=.031):
        sh = [ball("out", [0, 0, -.041], .09, "#f6cb5c"), ball("in", [0, 0, -.041], .0802, "#fadc80", mode="sub"),
              ball("cut", [0, 0, 0], [r*1.7, r*2.05, .05], "#dea13a", mode="intersect"),
              *[ball(f"wave{i}", P(r*.9*cs(q), r*1.06*sn(q), 0), [r*.3, r*.3, .03], "#dea13a", mode="sub", blend=.006) for i, q in enumerate((25, 100, 200))],
              *[ball(f"blister{i}", P(u*r, v*r, .0026-.0105*(u*u+v*v)), [.016, .012, .0034], "#f9d266", rotate=[0, 0, i*50], blend=.002) for i, (u, v) in enumerate([(-.2, .35), (.25, -.05)])]]
        return at_(n, [grp("c", sh)], x, y, z, a, tilt=tilt)
    crisps = [crisp("crisp1", .004, .078, -.036, -8, -20), crisp("crisp2", .034, .072, -.016, -48, -26, .029)]
    onion = [leaflet(f"onion{i}", x, y, z, i*83, "#c9a262", .007) for i, (x, y, z) in enumerate([(.022, .066, .026), (-.032, .0645, .012), (-.008, .065, -.028), (.038, .0615, .006), (-.012, .066, .032)])]
    return "French onion dip in a small bowl, two crisps standing in it", [layer("Ceramic", "ceramic", bowl, finish="glazed"), layer("Cheese", "cheese", [body], rough=.4),
        layer("Vegetable", "vegetable", crisps+onion, rough=.55)], {"mount": "surface", "setting": ["kitchen"]}


# --- salads ---
def salad_bowl():
    """Stoneware bowl 20 cm, 8.4 high, really hollow."""
    C = "#d5ccbb"
    return [shell("bowl", [[.05, 0], [.055, .008], [.078, .026], [.094, .052], [.099, .084]], .0065, C, floor=.012), torus("lip", [0, .084, 0], .0958, .0036, "#bfb29b")]


def mound(c, top=.076):
    return lathe("bed", [0, 0, 0], [[.045, .0115], [.07, .028], [.085, .05], [.086, .062], [.06, top-.004], [.02, top]], c)


def salad_tags(): return {"mount": "surface", "setting": ["kitchen"]}


def lettuce(n, th, r, y, tilt, c, rib="#c4dc8c", s=1.0, a=0):
    """Broad wavy leaf, its stalk toward the middle of the bowl, its ruffled end rising outward at angle th."""
    k = [ball("blade", [0, 0, 0], [.066*s, .009, .046*s], c),
         ball("lobe_l", [.016*s, .004, .019*s], [.032*s, .009, .024*s], c, blend=.005), ball("lobe_r", [.018*s, -.001, -.018*s], [.03*s, .009, .023*s], c, blend=.005),
         ball("lobe_e", [.033*s, .005, .001], [.026*s, .009, .028*s], c, blend=.005),
         ball("dent_a", [.012*s, .012, .006*s], [.022*s, .015, .012*s], c, mode="sub", blend=.004), ball("dent_b", [.02*s, -.012, -.008*s], [.02*s, .016, .012*s], c, mode="sub", blend=.004),
         *[ball(f"ruffle{i}", P(u*s, v, w*s), [.015*s, .008, .014*s], c, blend=.0025) for i, (u, v, w) in enumerate([(.044, .009, .01), (.043, .004, -.011), (.03, .008, .028), (.028, .002, -.029), (.008, .007, .031)])],
         rod("rib", [-.03*s, .0035, 0], [.022*s, .0045, 0], .0022, rib, round_=1)]
    x, z = polar(r, th)
    return at_(n, k, x, y, z, -th+a, roll=tilt)


@piece("caesar_salad")
def caesar_salad():
    y = .076
    leaves = [lettuce(f"leaf{i}", i*36+8, .068, .082+(i % 3)*.004, 30+(i % 2)*10, "#a2c84a" if i % 2 else "#7fae36", s=1.0, a=(i % 3)*14-14) for i in range(10)]
    leaves += [lettuce(f"inner{i}", i*60+30, .032, .079+(i % 2)*.004, 10, "#c3da74" if i % 2 else "#aacb58", s=.95, a=25) for i in range(6)]
    cubes = []
    for i, (x, z, h, a, t) in enumerate([(-.042, .024, .092, 20, 12), (.002, .046, .092, 55, -10), (.05, .022, .091, 10, 8), (-.002, -.004, .093, 40, 15), (.03, -.042, .093, 70, -12), (-.038, -.034, .09, 5, 10)]):
        h += .006
        cubes.append(at_(f"crouton{i}", [box("c", [0, 0, 0], [.028, .024, .026], "#d8953a", round=.3), box("face", [0, .0016, 0], [.021, .024, .019], "#eab85c", round=.3)], x, h, z, a, tilt=t, roll=t*.6))
    cheese = []
    for i, (x, z, h, a, t) in enumerate([(-.02, .03, .088, 30, 14), (.028, .012, .09, -40, -16), (.012, -.026, .088, 75, 20), (-.028, -.006, .09, -10, -12), (.03, .048, .087, 15, 10), (-.05, -.006, .088, 100, 18), (.002, .02, .087, -70, 8)]):
        cheese.append(at_(f"shaving{i}", [bx("s", -.022, .022, -.0018, .0018, -.014, .014, "#f8ecbc", round=.6), bx("curl", .01, .028, .0, .0036, -.012, .012, "#f8ecbc", round=.6)], x*1.05, h+.02+(i % 2)*.003, z*1.05, a, tilt=t, roll=-t*.5))
    return "Caesar salad: romaine leaves, croutons and shaved parmesan in a stoneware bowl", [layer("Ceramic", "ceramic", salad_bowl(), finish="glazed"), layer("Vegetable", "vegetable", [mound("#8db04a"), *leaves]),
        layer("Bread", "bread", cubes), layer("Cheese", "cheese", cheese, rough=.45)], salad_tags()


@piece("greek_salad")
def greek_salad():
    leaves = [lettuce(f"leaf{i}", th, .068, .085, 36, "#6f9f30" if i % 2 else "#86b23c", a=(i % 2)*16-8) for i, th in enumerate((185, 225, 265, 305, 130))]
    def cucumber(n, x, y, z, a, tilt):
        k = [cyl("skin", [0, 0, 0], .019, .012, "#4f8a2e", round=.2), cyl("flesh", [0, .0004, 0], .0158, .013, "#c6dc8e", round=.15), cyl("core", [0, .001, 0], .0075, .013, "#dbe7ad", round=.15)]
        return at_(n, k, x, y, z, a, tilt=tilt)
    def tomato(n, x, y, z, a, tilt):
        k = [ball("skin", [0, 0, 0], [.036, .03, .036], "#d0301f"), bx("cut", -.03, .03, -.03, .03, -.03, 0, "#e8604a", mode="sub"),
             bx("cut2", -.03, .03, -.03, -.006, -.03, .03, "#e8604a", mode="sub"), ball("seeds", [0, .002, 0], [.02, .012, .004], "#f0a06a")]
        return at_(n, k, x, y, z, a, tilt=tilt)
    veg, feta, olives, onion = [], [], [], []
    for i, (x, z, h, a, t) in enumerate([(-.012, .048, .086, 0, 34), (.052, .024, .086, 70, 30), (-.052, .002, .088, -80, 26), (.022, -.008, .092, 30, -18), (-.022, -.044, .09, 200, 24), (.044, -.038, .087, 130, 28)]):
        veg.append(cucumber(f"cucumber{i}", x, h, z, a, t))
    for i, (x, z, h, a, t) in enumerate([(.026, .048, .087, 20, -55), (-.044, .032, .088, -50, -60), (-.026, -.01, .09, 100, -65), (.056, -.012, .088, 80, -50), (.008, -.05, .09, 190, -60)]):
        veg.append(tomato(f"tomato{i}", x, h, z, a, t))
    for i, (x, z, h, a, t) in enumerate([(.004, .024, .095, 20, 10), (-.028, .016, .094, 55, -14), (.038, .006, .097, -25, 16), (-.004, -.026, .097, 35, -10), (.028, -.03, .094, 10, 14), (-.046, -.026, .091, 65, 12), (.008, .062, .086, -10, 20)]):
        feta.append(at_(f"feta{i}", [box("c", [0, 0, 0], [.019, .017, .019], "#f6f3e8", round=.12)], x, h, z, a, tilt=t, roll=-t*.7))
    for i, (x, z, h, a) in enumerate([(-.024, .042, .096, 30), (.026, .022, .098, -40), (-.008, -.002, .099, 80), (.05, -.022, .097, 10), (-.018, -.03, .098, -70), (-.056, .018, .093, 45)]):
        olives.append(at_(f"olive{i}", [ball("o", [0, 0, 0], [.025, .019, .019], "#38203c")], x, h, z, a, roll=14))
    for i, (x, z, a) in enumerate([(.012, .036, 100), (-.036, -.004, 220), (.034, -.018, 340)]):
        onion.append(at_(f"onion{i}", [bent("ring", [(.014*cs(q), 0, .014*sn(q)) for q in (-90, -30, 30, 90)], .0022, "#9c4a86", f=.01, seg=2)], x, .096, z, a, tilt=18))
    return "Greek salad: cucumber, tomato wedges, feta cubes, olives and red onion in a stoneware bowl", [layer("Ceramic", "ceramic", salad_bowl(), finish="glazed"), layer("Vegetable", "vegetable", [mound("#7a9c3c"), *leaves, *veg, *onion]),
        layer("Cheese", "cheese", feta, rough=.55), layer("Fruit", "fruit", olives, rough=.25)], salad_tags()


@piece("pasta_salad")
def pasta_salad():
    cols = ["#f2c955", "#f2c955", "#d9602c", "#f2c955", "#769c3a"]
    def fusilli(n, x, y, z, a, tilt, c):
        k = [ball(f"turn{j}", P(-.019+j*.0076, .0042*cs(j*72), .0042*sn(j*72)), [.0085, .0165, .0165], c, blend=.0008) for j in range(6)]
        return at_(n, [grp("screw", k)], x, y, z, a, roll=tilt)
    pasta = []
    spots = [(0, 0, .1)] + [(*polar(.031, th), .093) for th in range(10, 360, 72)] + [(*polar(.063, th), .085) for th in range(0, 360, 30)] + [(*polar(.048, th), .096) for th in (45, 165, 285)]
    for i, (x, z, h) in enumerate(spots):
        ang = (i*137) % 180 if i < 6 or i > 17 else 90-math.degrees(math.atan2(z, x))*1 + (i % 3)*30-30
        pasta.append(fusilli(f"fusilli{i}", x, h+(i*7 % 3)*.002, z, ang, ((i*53) % 5-2)*9, cols[i % 5]))
    return "Pasta salad: three-colour fusilli heaped in a stoneware bowl", [layer("Ceramic", "ceramic", salad_bowl(), finish="glazed"), layer("Dough", "dough", [mound("#dfab45", .08), *pasta], rough=.45)], salad_tags()


run(__file__)
