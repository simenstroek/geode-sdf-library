"""Art Deco props, batch ad_p1: clocks, lamps, bar and tea ware, desk things, a dressing mirror.
Usage: python tools/designs/ad_p1.py [name ...]   writes candidates/cNN.json (one new candidate, then reuses it)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from ro_p1 import smooth, turned, body, bore, torus, spline

BRASS, BRASS_D, GOLD, BRONZE = "#b89446", "#8a6d32", "#cfa84c", "#8f7440"
STEEL, SILVER, SILVER_D = "#a9adb2", "#c3c6ca", "#8e9297"
BLACK, MARBLE, CREAM, PAPER, DARK = "#1f2024", "#2b2c31", "#efe3c4", "#e8e1cc", "#25262a"
FROST, PANE, CRYSTAL, MIRROR, JADE, BONE = "#f0e8d2", "#a9c4c8", "#cfe3e6", "#cdd8de", "#2f8a64", "#e2d6b8"


# ---------------------------------------------------------------- solids by their faces
def half(n, p, normal, c, big=4.0, z=4.0):
    """Cutter for everything past the line through p (x-y plane) on the side of `normal`."""
    l = math.hypot(*normal); nx, ny = normal[0]/l, normal[1]/l
    return box(n, [round(p[0]+nx*big/2, 5), round(p[1]+ny*big/2, 5), 0], [big, big, z], c, mode="sub", rotate=[0, 0, round(math.degrees(math.atan2(ny, nx)), 3)])


def poly(n, pts, z0, z1, c, grow=0, **k):
    """Convex outline in x-y (counterclockwise) extruded from z0 to z1."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; m = 3*grow if grow > 0 else 0
    kids = [box("slab", [(min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (z0+z1)/2], [max(xs)-min(xs)+2*m+.01, max(ys)-min(ys)+2*m+.01, z1-z0], c)]
    for i, a in enumerate(pts):
        b = pts[(i+1) % len(pts)]; nx, ny = b[1]-a[1], a[0]-b[0]; l = math.hypot(nx, ny)
        kids.append(half(f"e{i}", (a[0]+nx/l*grow, a[1]+ny/l*grow), (nx, ny), c))
    return grp(n, kids, **k)


def frustum(n, sides, a0, a1, y0, y1, c, turn=0, **k):
    """Regular tapering prism, apothem a0 at y0 and a1 at y1; a flat faces +z (turned by `turn`)."""
    R = max(a0, a1)/math.cos(math.pi/sides)*1.05; h = y1-y0; th = math.atan((a1-a0)/h); am = (a0+a1)/2; B = 4.0
    kids = [cyl("stock", [0, (y0+y1)/2, 0], R, h, c)]
    for i in range(sides):
        phi = turn+360*i/sides; cz = am+math.cos(th)*B/2; t = math.radians(phi)
        kids.append(box(f"f{i}", [round(cz*math.sin(t), 5), round((y0+y1)/2-math.sin(th)*B/2, 5), round(cz*math.cos(t), 5)], [B, B, B], c, mode="sub", rotate=[round(math.degrees(th), 3), round(phi, 3), 0]))
    return grp(n, kids, **k)


def vert(a, sides, i, y):
    """Corner i of such a prism at apothem a."""
    R = a/math.cos(math.pi/sides); t = math.radians(360*(i+.5)/sides)
    return [round(R*math.sin(t), 5), y, round(R*math.cos(t), 5)]


def rod(n, a, b, r, c, round_=1, **k):
    return {"name": n, "brush": "cylinder", "from": [round(v, 5) for v in a], "to": [round(v, 5) for v in b], "radius": r, "round": round_, "color": c, "blend": k.pop("blend", 0), **k}


def disc(n, at, r, depth, c, **k):
    return cyl(n, at, r, depth, c, axis="z", **k)


def zring(n, at, R, r, c, **k):
    """Torus facing +z."""
    return grp(n, [torus("t", [0, 0, 0], R, r, c)], at=at, rotate=[90, 0, 0], **k)


def T(is_, aka, layers, mount="surface", setting=("home",), **k):
    return {"schema": 1, "is": is_, "aka": aka, "setting": list(setting), "mount": mount, "layers": layers, **k}


def M(material, *finish, **k):
    return {"material": material, **({"finish": list(finish)} if finish else {}), **k}


D = {}
MARK = " (ad_p1)"
ROUND2 = {"lamp_table_tiffany", "light_floor_torchiere", "lantern_hexagon", "decanter_cut", "inkstand_marble"}
def design(path):
    def reg(f):
        D[path.split("/")[1]] = (path, f); return f
    return reg


def dial(cy, z, R):
    """Clock face at height cy with its front at z: (cream disc, black batons and hands)."""
    face = [disc("face", [0, cy, z-.006], R, .012, CREAM)]
    marks = []
    for i in range(12):
        big = i % 3 == 0
        marks.append(grp(f"m{i}", [box("m", [0, R*(.78 if big else .81), 0], [R*(.085 if big else .045), R*(.24 if big else .17), .008], DARK)], at=[0, cy, z+.001], rotate=[0, 0, 30*i]))
    for n, ang, ln, w in (("hour", 58, .5, .085), ("minute", -52, .72, .06)):
        marks.append(grp(n, [box("h", [0, R*ln*.42, 0], [R*w, R*ln, .008], DARK, round=.3)], at=[0, cy, z+.009], rotate=[0, 0, ang]))
    marks.append(disc("pin", [0, cy, z+.01], R*.07, .016, DARK, round=.4))
    return face, marks


# ---------------------------------------------------------------- clocks
@design("decor/clock_sunburst")
def clock_sunburst():
    cy, br = .36, []
    for i in range(32):
        kind = 0 if i % 4 == 0 else (1 if i % 2 == 0 else 2)
        end, w, z, th = [(.36, .062, .022, .030), (.315, .052, .018, .026), (.27, .044, .014, .022)][kind]
        br.append(grp(f"ray{i}", [box("ray", [0, (.15+end)/2, 0], [w, end-.15, th], GOLD, cone=.82),
                                  box("rib", [0, (.15+end)/2-.01, th/2], [w*.3, end-.17, .012], GOLD, cone=.9, chamfer=True)],
                      at=[0, cy, z], rotate=[0, 0, 11.25*i]))
    br += [disc("case", [0, cy, .029], .178, .058, BRASS, round=.12), disc("seat", [0, cy, .06], .15, .03, BRASS, mode="sub"),
           zring("bezel", [0, cy, .058], .164, .016, GOLD), zring("inner", [0, cy, .05], .148, .006, BRASS_D)]
    face, marks = dial(cy, .056, .15)
    return ("Mass: a round case with a moulded bezel on a sunburst of 32 pointed gilt rays in three lengths. Cut: the dial seat. Added: enamel dial, twelve batons, two hands. Flat back, hangs on a wall.",
            T("clock", ["sunburst clock", "wall clock", "starburst clock", "sun clock"], {"Brass": M("brass", "gilded"), "Porcelain": M("porcelain", "enamelled"), "Steel": M("steel", "painted")}, mount="wall", setting=("home", "office"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Porcelain", face, .35), L("Steel", marks, .4, .6)])


@design("tech/tech_deco_clock_mantel")
def clock_mantel():
    cy, br = .18, []
    for n, y, w, h, d in (("plinth", .02, .27, .022, .112), ("step", .037, .245, .014, .098), ("step2", .05, .22, .014, .086)):
        br.append(box(n, [0, y, 0], [w, h, d], BRASS, round=.06))
    br.append(box("feet", [.11, .006, .036], [.038, .014, .032], BRASS_D, mirror="xz"))
    case = grp("case", [disc("top", [0, cy, 0], .09, .068, BRASS, round=.06), box("foot", [0, .097, 0], [.085, .09, .062], BRASS, cone=.0)])
    br += [case, disc("seat", [0, cy, .04], .072, .03, BRASS, mode="sub"), zring("bezel", [0, cy, .033], .077, .008, GOLD), zring("back_ring", [0, cy, .006], .09, .004, BRASS_D)]
    for i, (x, top, w) in enumerate(((.0985, .19, .017), (.114, .155, .015), (.1275, .118, .013))):
        br.append(grp(f"fin{i}", [box("fin", [x, (.05+top)/2, 0], [w, top-.05, .058-.008*i], BRASS, round=.08),
                                  box("flute", [x, (.05+top)/2+.004, .03-.004*i], [.0035, top-.07, .008], BRASS_D, mode="sub")], mirror="x"))
    br.append(grp("pivot", [cyl("knob", [.108, cy, 0], .011, .022, GOLD, axis="x", round=.5)], mirror="x"))
    br.append(rod("axle", [-.1, cy, 0], [.1, cy, 0], .006, BRASS_D))
    face, marks = dial(cy, .03, .072)
    return ("Mass: a round brass drum case on a waisted foot, between stepped fluted side fins, on a stepped plinth with four feet. Cut: the dial seat, fin flutes. Added: bezel, dial, batons, hands, side knobs.",
            T("clock", ["mantel clock", "shelf clock", "table clock", "desk clock"], {"Brass": M("brass", "polished"), "Porcelain": M("porcelain", "enamelled"), "Steel": M("steel", "painted")}, setting=("home", "office"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Porcelain", face, .35), L("Steel", marks, .4, .6)])


# ---------------------------------------------------------------- lamps
@design("lighting/lamp_table_tiffany")
def lamp_table():
    br = [box("p1", [0, .03, 0], [.21, .03, .21], BRONZE, round=.05), box("p2", [0, .056, 0], [.17, .024, .17], BRONZE, round=.05),
          box("p3", [0, .078, 0], [.132, .022, .132], BRONZE, round=.05), box("p4", [0, .097, 0], [.1, .018, .1], BRONZE, round=.05),
          box("feet", [.083, .009, .083], [.042, .018, .042], BRASS_D, mirror="xz"),
          cyl("neck", [0, .395, 0], .017, .1, BRASS), cyl("collar", [0, .362, 0], .03, .016, BRASS_D, round=.3)]
    for i, (x, lean, top, wt, d) in enumerate(((.0, 0, .365, .048, .074), (.03, 7, .322, .046, .06), (.052, 14, .272, .044, .046))):
        h = top-.098; blade = [poly("b", [(-.018, 0), (.018, 0), (wt/2, h), (-wt/2, h)], -d/2, d/2, BRASS if i != 1 else BRONZE),
                              box("flute", [0, h*.62, d/2], [.006, h*.6, .008], BRASS_D, mode="sub")]
        for side in ((0,) if not i else (1, -1)):
            br.append(grp(f"blade{i}{side}", blade, at=[x*side*.62, .098, 0], rotate=[0, 0, -lean*side]))
    y0, y1, a0, a1 = .375, .53, .235, .052
    ap = lambda y: a0+(a1-a0)*(y-y0)/(y1-y0)
    for i in range(8):
        br.append(rod(f"rib{i}", vert(a0, 8, i, y0+.004), vert(a1, 8, i, y1), .0065, BRASS))
        br.append(rod(f"rim{i}", vert(a0, 8, i, y0+.004), vert(a0, 8, (i+1) % 8, y0+.004), .008, BRASS))
        br.append(rod(f"rail{i}", vert(ap(.41), 8, i, .41), vert(ap(.41), 8, (i+1) % 8, .41), .0048, BRASS))
        br.append(rod(f"crown{i}", vert(a1, 8, i, y1), vert(a1, 8, (i+1) % 8, y1), .007, BRASS))
        th = math.atan((a0-a1)/(y1-y0)); ym = .392
        br.append(grp(f"mull{i}", [box("m", [.017, ym, ap(ym)], [.0075, .046, .008], BRASS, rotate=[-round(math.degrees(th), 2), 0, 0], mirror="x")], rotate=[0, 45*i, 0]))
    br += [frustum("cap", 8, .058, .03, .528, .545, BRASS), cyl("fstem", [0, .552, 0], .008, .02, BRASS), ball("finial", [0, .567, 0], .028, BRASS),
           cyl("hub", [0, .435, 0], .02, .02, BRASS_D)]
    br += [rod(f"spider{i}", [0, .435, 0], vert(ap(.435), 8, 2*i, .435), .005, BRASS_D) for i in range(4)]
    glass = [grp("shade", [frustum("out", 8, a0-.003, a1-.003, y0, y1, FROST), frustum("in", 8, a0-.018, a1-.018, y0-.012, y1+.012, FROST, mode="sub")])]
    return ("Mass: stepped square bronze foot, a flaring stem of stepped fan slats, a wide eight-panel glass shade. Cut: the shade is a shell open below. Added: bronze ribs, rims, a lower rail with mullions, a cap and ball finial.",
            T("lamp", ["table lamp", "tiffany lamp", "panel shade lamp", "desk lamp"], {"Bronze": M("bronze", "polished"), "Glass": M("clear_glass")}, setting=("home", "library", "office"), style=["streamline"]),
            [L("Bronze", br, .35, 1), L("Glass", glass, .5)])


@design("lighting/light_wall_sconce_fan")
def sconce():
    piv = .08; br, gl = [], []
    for name, ang, ln, wt, z in (("c", 0, .34, .098, .05), ("m", 17, .292, .084, .036), ("o", 33, .235, .072, .022)):
        pts = [(-.02, 0), (.02, 0), (wt/2, ln), (0, ln+.034), (-wt/2, ln)]
        for side in ((0,) if ang == 0 else (1, -1)):
            frame = grp(f"f{name}{side}", [poly("o", pts, 0, z, BRASS), poly("i", pts, z-.012, z+.05, BRASS_D, grow=-.009, mode="sub")], at=[0, piv, 0], rotate=[0, 0, -ang*side])
            br.append(frame)
            gl.append(grp(f"g{name}{side}", [poly("p", pts, z-.014, z-.004, FROST, grow=-.0075)], at=[0, piv, 0], rotate=[0, 0, -ang*side]))
    br += [box("back", [0, .12, .006], [.11, .11, .012], BRONZE),
           grp("boss", [poly("a", [(0, 0), (.082, .092), (0, .172), (-.082, .092)], 0, .072, BRASS),
                        poly("b", [(0, .022), (.056, .092), (0, .147), (-.056, .092)], .06, .084, GOLD),
                        poly("c", [(0, .046), (.03, .092), (0, .122), (-.03, .092)], .075, .095, BRASS),
                        box("ridge", [0, .045, .074], [.006, .07, .012], BRONZE, mode="sub")])]
    return ("Mass: a fan of five pointed frosted blades, the middle one tallest and proudest, over a stepped diamond boss. Cut: each bronze frame is sunk for its glass pane. Flat back on the wall.",
            T("sconce", ["wall light", "wall lamp", "fan lamp", "fan sconce"], {"Brass": M("brass", "polished"), "Glass": M("clear_glass")}, mount="wall", setting=("theatre", "home"), style=["streamline"]),
            [L("Brass", br, .35, 1), L("Glass", gl, .45)])


@design("lighting/lamp_banker")
def lamp_banker():
    br = [box("p1", [0, .014, 0], [.19, .028, .15], BRASS, round=.05), box("p2", [0, .035, 0], [.152, .018, .116], BRASS, round=.05),
          box("p3", [0, .052, 0], [.114, .018, .086], BRASS, round=.05), box("p4", [0, .068, 0], [.08, .016, .06], BRASS, round=.05),
          box("block", [0, .086, -.005], [.032, .03, .032], BRASS_D),
          cyl("joint", [0, .104, -.005], .018, .096, BRASS, axis="x", round=.3), cyl("caps", [.05, .104, -.005], .012, .014, BRASS_D, axis="x", round=.6, mirror="x"),
          rod("arm", [.03, .104, -.005], [.03, .29, -.075], .0085, BRASS, mirror="x"),
          cyl("joint2", [0, .29, -.075], .015, .09, BRASS, axis="x", round=.4),
          rod("stay", [.03, .29, -.075], [.03, .325, -.02], .0085, BRASS, mirror="x")]
    cy = .315
    def humps(n, r, w, c, **k):
        return grp(n, [cyl("back", [0, cy, -.018], r, w, c, axis="x"), cyl("front", [0, cy, .05], r, w, c, axis="x")], **k)
    br.append(grp("shade", [humps("out", .05, .36, BRASS), humps("in", .041, .338, GOLD, mode="sub"),
                            box("open", [0, cy-.108, 0], [.5, .2, .3], BRASS_D, mode="sub")]))
    br += [grp("ends", [cyl("e", [.178, cy, -.018], .053, .01, BRASS_D, axis="x"), cyl("f", [.178, cy, .05], .053, .01, BRASS_D, axis="x"),
                        box("cut", [.178, cy-.108, 0], [.05, .2, .3], BRASS_D, mode="sub")], mirror="x"),
           cyl("tube_rod", [0, cy+.02, .016], .007, .34, BRASS_D, axis="x")]
    return ("Mass: stepped brass foot, a pair of slanting arms between two barrel joints, a long double-humped half-round shade with end caps. Cut: the shade is hollow and open below.",
            T("lamp", ["banker lamp", "desk lamp", "brass lamp", "reading lamp"], {"Brass": M("brass", "polished")}, setting=("office", "library"), style=["streamline"]),
            [L("Brass", br, .3, 1)])


@design("lighting/light_floor_torchiere")
def torchiere():
    foot = smooth([(.30, 0), (.292, .035), (.225, .06), (.185, .09), (.12, .12), (.085, .16), (.07, .2)])
    br = [body("foot", foot, BRASS, N=22), torus("foot_ring", [0, .038, 0], .285, .02, BRASS, blend=.008), torus("foot_ring2", [0, .095, 0], .175, .016, BRASS_D, blend=.005),
          torus("bead", [0, .2, 0], .073, .03, GOLD), cyl("core", [0, .8, 0], .03, 1.22, BRASS_D),
          turned("cup", [(.045, .2), (.09, .23), (.085, .265)], BRASS),
          turned("collar", [(.11, 1.34), (.175, 1.365), (.185, 1.39), (.13, 1.415), (.09, 1.445), (.095, 1.475), (.15, 1.505), (.175, 1.53)], BRASS),
          torus("band", [0, 1.38, 0], .178, .02, GOLD), torus("band2", [0, 1.52, 0], .165, .016, GOLD)]
    y0, y1, r0, r1 = .24, 1.36, .075, .162
    flutes = [turned("column", [(r0-.002, y0-.02), (r1+.002, y1+.02)], FROST)]
    for i in range(18):
        u = (math.sin(math.pi*i/9), math.cos(math.pi*i/9))
        flutes.append(rod(f"fl{i}", [(r0+.006)*u[0], y0+.03, (r0+.006)*u[1]], [(r1+.008)*u[0], y1-.03, (r1+.008)*u[1]], .017, "#cfc6ae", mode="sub"))
    keys = [(.15, 1.52), (.27, 1.575), (.40, 1.66), (.48, 1.73), (.54, 1.80)]
    out = smooth(keys)
    dish = [body("bowl", out, FROST, N=20), bore("in", out, .035, 1.565, "#e4dcc4")]
    for i in range(24):
        t = math.pi*i/12; u = (math.sin(t), math.cos(t)); v = (math.sin(t+math.pi/24), math.cos(t+math.pi/24))
        dish.append(spline(f"pl{i}", [((r+w-d)*u[0], y, (r+w-d)*u[1], w) for (r, y), w, d in zip(keys+[(.585, 1.84)], (.01, .013, .017, .021, .024, .025), (.003, .007, .01, .012, .013, .013))], "#d8cfb6", mode="sub", blend=.012))
        dish.append(ball(f"wave{i}", [.525*v[0], 1.828, .525*v[1]], [.11, .075, .11], FROST, mode="sub", blend=.02))
    return ("Mass: moulded round brass foot, a tall fluted glass column widening upward, a brass collar, a wide pleated glass dish with a scalloped rim. Cut: flutes, the pleats, the hollow of the dish.",
            T("lamp", ["floor lamp", "torchiere", "uplighter", "standing lamp"], {"Brass": M("brass", "polished"), "Glass": M("clear_glass", hollow=True)}, mount="ground", setting=("home", "theatre"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Glass", [grp("column_g", flutes), grp("dish", dish)], .35)])


@design("lighting/lantern_hexagon")
def lantern():
    a = .092; y0, y1 = .06, .345; s = 2*a*math.tan(math.pi/6)
    st = [frustum("base", 6, .12, .12, .018, .038, STEEL), frustum("base2", 6, .114, .1, .036, .062, STEEL),
          box("feet", [.062, .012, .084], [.028, .024, .028], SILVER_D, mirror="xz", round=.3),
          frustum("sill", 6, .102, .102, y1, y1+.018, STEEL), frustum("roof", 6, .114, .042, y1+.016, .462, SILVER),
          frustum("eave", 6, .12, .12, y1+.012, y1+.024, SILVER_D),
          cyl("chimney", [0, .47, 0], .036, .028, STEEL), torus("cap_rim", [0, .484, 0], .036, .007, SILVER), ball("dome", [0, .483, 0], [.064, .038, .064], SILVER),
          ball("knob", [0, .507, 0], .026, STEEL), zring("ring", [0, .546, 0], .033, .006, SILVER)]
    for i in range(6):
        st.append(rod(f"post{i}", vert(a, 6, i, y0-.004), vert(a, 6, i, y1+.004), .009, SILVER, round_=0))
        st.append(rod(f"rib{i}", vert(.114, 6, i, y1+.02), vert(.043, 6, i, .46), .0055, STEEL))
    for i in range(1, 6):
        st.append(grp(f"rails{i}", [box("r", [0, y0+.008, a], [s, .016, .011], STEEL), box("r2", [0, y1-.008, a], [s, .016, .011], STEEL)], rotate=[0, 60*i, 0]))
    glass = [grp(f"pane{i}", [box("p", [0, (y0+y1)/2, a-.003], [s-.004, y1-y0, .005], PANE)], rotate=[0, 60*i, 0]) for i in range(1, 6)]
    w = s-.018; h = y1-y0
    door = [box("frame", [0, (y0+y1)/2, a+.002], [w+.004, h-.002, .01], SILVER), box("hole", [0, (y0+y1)/2, a], [w-.028, h-.032, .05], SILVER, mode="sub"),
            ball("handle", [w/2-.006, (y0+y1)/2, a+.01], .016, SILVER_D), cyl("hinge", [-w/2, y0+.04, a+.004], .006, .024, SILVER_D),
            cyl("hinge2", [-w/2, y1-.04, a+.004], .006, .024, SILVER_D)]
    pane = [box("p", [0, (y0+y1)/2, a], [w-.022, h-.026, .005], PANE)]
    return ("Mass: six-sided lantern: stepped base on four feet, six corner posts with glass between, a six-faced pointed roof, a domed cap, knob and hanging ring. Front face is a hinged glazed door. Empty inside.",
            T("lantern", ["hexagon lantern", "candle lantern", "hanging lantern", "lamp"], {"Steel": M("stainless_steel", "polished"), "Glass": M("clear_glass"), "Steel_door": M("stainless_steel", "polished"), "Glass_door": M("clear_glass")},
              setting=("home", "garden"), style=["streamline"], sockets={"flame": {"for": "fire", "at": [0, .064, 0], "size": .03}},
              parts={"door": {"layers": ["Steel_door", "Glass_door"], "joint": "hinge", "pivot": [round(-w/2, 4), (y0+y1)/2, a], "axis": [0, 1, 0]}}),
            [L("Steel", st, .25, 1), L("Glass", glass, .1), L("Steel_door", door, .25, 1), L("Glass_door", pane, .1)])


# ---------------------------------------------------------------- bar and table
@design("tableware/decanter_cut")
def decanter():
    hw = .11; top = .30
    gl = [box("body", [0, top/2, 0], [2*hw, top, 2*hw], CRYSTAL, round=.07), box("shoulder", [0, top+.018, 0], [2*hw-.012, .04, 2*hw-.012], CRYSTAL, cone=.45, blend=.012),
          turned("neck", [(.075, top+.03), (.048, top+.055), (.044, top+.10), (.05, top+.125)], CRYSTAL, blend=.018), torus("collar", [0, top+.062, 0], .05, .011, CRYSTAL, blend=.004),
          torus("lip", [0, top+.128, 0], .048, .013, CRYSTAL, blend=.004), cyl("mouth", [0, top+.13, 0], .03, .1, "#a9c4c8", mode="sub")]
    V, C = .018, "#9dbcc2"
    for i in range(4):
        cuts = []
        for j in range(-4, 5):
            a = math.radians(19*j); ln = min(.15, .094/max(abs(math.sin(a)), 1e-6))
            cuts.append(grp(f"r{j}", [box("g", [0, ln/2, 0], [V, ln, V], C, rotate=[0, 45, 0])], at=[0, .022, hw], rotate=[0, 0, 19*j]))
        for j, y in enumerate((.19, .272)):
            cuts.append(box(f"line{j}", [0, y, hw], [.19, .011, .011], C, rotate=[45, 0, 0]))
        for j in range(-2, 3):
            for k in (45, -45):
                cuts.append(grp(f"d{j}{k}", [box("g", [0, 0, 0], [.012, .105, .012], C, rotate=[0, 45, 0])], at=[.035*j, .231, hw], rotate=[0, 0, k]))
        gl.append(grp(f"face{i}", cuts, rotate=[0, 90*i, 0], mode="sub"))
    s = top+.13
    stop = [cyl("plug", [0, s, 0], .028, .07, CRYSTAL, round=.2), cyl("waist", [0, s+.034, 0], .022, .02, CRYSTAL),
            grp("block", [box("a", [0, s+.078, 0], [.13, .076, .13], CRYSTAL), box("plan", [0, s+.078, 0], [.158, .2, .158], CRYSTAL, rotate=[0, 45, 0], mode="intersect"),
                          box("lr", [0, s+.078, 0], [.119, .119, .2], CRYSTAL, rotate=[0, 0, 45], mode="intersect"),
                          box("fb", [0, s+.078, 0], [.2, .119, .119], CRYSTAL, rotate=[45, 0, 0], mode="intersect")])]
    return ("Mass: square crystal body, sloped shoulders, round neck with a collar and lip, an octagon-cut block stopper. Cut: a fan of nine V grooves and a diamond-cut band on each face, the mouth. Modelled twice life size.",
            T("decanter", ["whisky decanter", "crystal decanter", "bottle", "carafe"], {"Glass": M("clear_glass", hollow=True), "Glass_stopper": M("clear_glass")}, setting=("home", "tavern"), scale=2,
              sockets={"wine": {"for": "wine", "at": [0, .19, 0], "size": .19}}, parts={"stopper": {"layers": ["Glass_stopper"], "joint": "loose"}}),
            [L("Glass", gl, .08), L("Glass_stopper", stop, .08)])


@design("tableware/shaker_cocktail")
def shaker():
    st = [frustum("body", 8, .068, .1, 0, .3, STEEL), cyl("band", [0, .315, 0], .11, .045, SILVER, round=.12),
          torus("bead", [0, .338, 0], .104, .009, SILVER, blend=.003), torus("bead2", [0, .296, 0], .104, .006, SILVER_D),
          turned("shoulder", [(.108, .335), (.105, .355), (.09, .385), (.062, .41), (.052, .418)], SILVER, blend=.004),
          cyl("spout", [0, .428, 0], .048, .03, SILVER)]
    cap = [turned("cap", [(.05, .428), (.05, .45), (.047, .492), (.043, .502)], SILVER), torus("cap_edge", [0, .434, 0], .046, .007, SILVER, blend=.002),
           cyl("top", [0, .502, 0], .035, .012, SILVER, round=.5)]
    cap.append(cyl("socket", [0, .425, 0], .0485, .016, SILVER_D, mode="sub"))
    return ("Mass: eight-sided body widening upward, a round band, a domed shoulder and a short spout under a loose cap. Modelled twice life size.",
            T("shaker", ["cocktail shaker", "martini shaker", "bar shaker", "mixer"], {"Steel": M("stainless_steel", "polished", hollow=True), "Steel_cap": M("stainless_steel", "polished", hollow=True)}, setting=("tavern", "home"), scale=2,
              parts={"cap": {"layers": ["Steel_cap"], "joint": "loose"}}),
            [L("Steel", st, .22, 1), L("Steel_cap", cap, .18, 1)])


@design("tableware/ashtray_octagon")
def ashtray():
    br = [frustum("base", 8, .178, .178, 0, .026, BRASS), frustum("step", 8, .166, .158, .025, .04, BRASS),
          frustum("wall", 8, .148, .14, .038, .108, BRASS),
          turned("dish", [(.04, .045), (.09, .052), (.106, .075), (.11, .108), (.11, .13)], BRASS_D, mode="sub"),
          torus("lip", [0, .108, 0], .111, .005, GOLD)]
    for i in range(4):
        br.append(grp(f"notch{i}", [cyl("n", [0, .112, .125], .02, .07, BRASS_D, axis="z")], rotate=[0, 90*i, 0], mode="sub"))
        br[-1]["children"][0]["mode"] = "add"
    return ("Mass: heavy eight-sided brass tray on two stepped mouldings. Cut: a round dished well and four cigarette rests across the rim. Modelled twice life size.",
            T("ashtray", ["brass ashtray", "ash tray", "cigar tray", "octagon dish"], {"Brass": M("brass", "polished")}, setting=("office", "tavern"), scale=2),
            [L("Brass", br, .32, 1)])


@design("tableware/bucket_ice")
def bucket():
    f = smooth([(.118, .05), (.132, .11), (.157, .25), (.176, .38)])
    st = [body("pail", f, STEEL, N=16), turned("foot", [(.14, 0), (.14, .016), (.122, .03), (.108, .045), (.12, .06)], SILVER),
          torus("foot_ring", [0, .014, 0], .134, .013, SILVER),
          cyl("band", [0, .352, 0], .178, .062, SILVER), torus("rim", [0, .385, 0], .174, .013, SILVER, blend=.004), torus("under", [0, .322, 0], .17, .008, SILVER)]
    n = 22
    for i in range(n):
        t = 2*math.pi*i/n; u = (math.sin(t), math.cos(t))
        st.append(rod(f"fl{i}", [(f(.085)+.008)*u[0], .085, (f(.085)+.008)*u[1]], [(f(.305)+.008)*u[0], .305, (f(.305)+.008)*u[1]], .017, SILVER_D, mode="sub"))
    st.append(turned("inside", [(.1, .07), (.118, .11), (.143, .25), (.16, .38), (.163, .42)], SILVER_D, mode="sub"))
    st.append(grp("boss", [cyl("b", [.182, .33, 0], .026, .026, SILVER, axis="x", round=.4), ball("pin", [.196, .33, 0], .022, SILVER)], mirror="x"))
    br = [grp("ring", [grp("t", [torus("t", [0, 0, 0], .046, .0085, BRASS)], at=[.2, .286, 0], rotate=[0, 0, 90])], mirror="x")]
    return ("Mass: flaring steel pail on a moulded foot, a plain top band with a rolled rim. Cut: 22 flutes and the hollow. Added: two bosses with hanging brass rings. Modelled twice life size.",
            T("bucket", ["ice bucket", "champagne bucket", "wine cooler", "pail"], {"Steel": M("stainless_steel", "polished"), "Brass": M("brass", "polished")}, setting=("tavern", "home"), scale=2),
            [L("Steel", st, .28, 1), L("Brass", br, .3, 1)])


@design("tableware/tray_serving")
def tray():
    st = [box("slab", [0, .022, 0], [.47, .044, .33], STEEL, bevel=.3),
          box("well", [0, .05, 0], [.436, .076, .296], SILVER_D, bevel=.28, mode="sub"),
          grp("lip", [box("o", [0, .042, 0], [.486, .01, .346], SILVER, bevel=.31, round=.2), box("i", [0, .042, 0], [.44, .1, .3], SILVER, bevel=.28, mode="sub")])]
    br = [grp("handle", [spline("bar", [(.222, .042, .085, .0085), (.25, .074, .082, .0085), (.262, .082, .05, .0085), (.262, .082, -.05, .0085), (.25, .074, -.082, .0085), (.222, .042, -.085, .0085)], BRASS),
                         ball("foot", [.224, .044, .085], .028, BRASS), ball("foot2", [.224, .044, -.085], .028, BRASS)], mirror="x")]
    br[0]["children"][0]["spline_behavior"] = "precise"
    return ("Mass: a flat rectangular tray with well-rounded corners and a rolled lip. Cut: the shallow well. Added: a brass bar handle at each short end (mirror x).",
            T("tray", ["serving tray", "butler tray", "drinks tray", "platter"], {"Steel": M("stainless_steel", "polished"), "Brass": M("brass", "polished")}, setting=("home", "kitchen")),
            [L("Steel", st, .3, 1), L("Brass", br, .3, 1)])


@design("tableware/stand_cake")
def cake_stand():
    def plate(n, y, R):
        return grp(n, [turned("dish", [(R*.72, y), (R*.9, y+.004), (R, y+.018), (R, y+.022)], SILVER),
                       turned("well", [(R*.72, y+.009), (R*.83, y+.012), (R*.93, y+.024), (R*.96, y+.04)], SILVER_D, mode="sub"),
                       torus("rim", [0, y+.022, 0], R-.003, .0045, SILVER, blend=.002)])
    si = [turned("foot", [(.074, 0), (.072, .008), (.05, .018), (.028, .03), (.022, .045), (.04, .056)], SILVER), torus("foot_ring", [0, .007, 0], .071, .007, SILVER, blend=.002),
          plate("low", .052, .15), plate("high", .172, .105)]
    br = [cyl("rod", [0, .175, 0], .0062, .24, BRASS),
          turned("knop1", [(.014, .06), (.008, .072), (.006, .09)], BRASS), ball("knop2", [0, .125, 0], [.022, .03, .022], BRASS),
          turned("knop3", [(.007, .155), (.012, .17), (.007, .175)], BRASS), turned("knop4", [(.012, .18), (.007, .2), (.006, .21)], BRASS),
          ball("knop5", [0, .245, 0], [.02, .028, .02], BRASS), turned("knop6", [(.006, .282), (.013, .292), (.006, .302)], BRASS),
          zring("loop", [0, .325, 0], .024, .0055, BRASS), torus("seat", [0, .064, 0], .016, .006, BRASS), torus("seat2", [0, .184, 0], .013, .005, BRASS)]
    return ("Mass: two round dished plates, the upper smaller, on a moulded foot and a knopped brass stem ending in a ring. Cut: the plate wells.",
            T("cake_stand", ["tiered stand", "cake tray", "two tier stand", "serving stand"], {"Silver": M("silver", "polished"), "Brass": M("brass", "polished")}, setting=("home", "kitchen")),
            [L("Silver", si, .28, 1), L("Brass", br, .3, 1)])


@design("tableware/teapot_faceted")
def teapot():
    def facets(n, g, c, **k):
        return grp(n, [frustum("low", 8, .09+g, .14+g, .045, .105, c), frustum("mid", 8, .14+g, .14+g, .104, .27, c), frustum("top", 8, .14+g, .092+g, .269, .318, c)], **k)
    si = [facets("body", 0, SILVER), turned("foot", [(.108, 0), (.108, .016), (.092, .026), (.086, .05)], SILVER), torus("foot_ring", [0, .012, 0], .104, .011, SILVER),
          torus("neck", [0, .318, 0], .082, .009, SILVER, blend=.003),
          spline("spout", [(-.11, .12, 0, .042), (-.17, .14, 0, .033), (-.2, .2, 0, .025), (-.215, .265, 0, .019), (-.255, .31, 0, .016)], SILVER, blend=.022),
          rod("bore", [-.232, .286, 0], [-.3, .356, 0], .009, SILVER_D, round_=0, mode="sub"),
          box("cut", [-.268, .352, 0], [.08, .06, .08], SILVER, rotate=[0, 0, 0], mode="sub"),
          cyl("socket", [0, .325, 0], .068, .022, SILVER_D, mode="sub"),
          box("lug", [.135, .27, 0], [.05, .03, .03], SILVER, round=.2), box("lug2", [.135, .11, 0], [.05, .028, .03], SILVER, round=.2)]
    bk = [spline("handle", [(.145, .27, 0, .017), (.2, .295, 0, .019), (.238, .29, 0, .02), (.246, .25, 0, .019), (.23, .18, 0, .017), (.19, .128, 0, .015), (.148, .11, 0, .014)], BLACK),
          box("thumb", [.228, .307, 0], [.05, .018, .03], BLACK, round=.3, blend=.006)]
    lid = [turned("lid", [(.076, .315), (.08, .328), (.066, .345), (.04, .358), (.014, .365), (0, .366)], SILVER),
           torus("lid_rim", [0, .327, 0], .074, .006, SILVER, blend=.002), cyl("stem", [0, .372, 0], .011, .022, SILVER)]
    knob = [turned("knob", [(.012, .378), (.016, .386), (.03, .398), (.028, .408), (.01, .415), (0, .416)], BLACK)]
    return ("Mass: eight-sided silver pot, waisted below and at the shoulder, on a round foot. Added: a swan spout blended into the belly, a black angular handle on two lugs, a loose domed lid with a black knob. Modelled twice life size.",
            T("teapot", ["tea pot", "silver teapot", "kettle", "pot"], {"Silver": M("silver", "polished", hollow=True), "Plastic": M("plastic"), "Silver_lid": M("silver", "polished"), "Plastic_lid": M("plastic")},
              setting=("home", "kitchen"), scale=2, sockets={"spout": {"for": "water", "at": [-.255, .318, 0], "dir": [-.75, .66, 0], "size": .016}},
              parts={"lid": {"layers": ["Silver_lid", "Plastic_lid"], "joint": "loose"}}),
            [L("Silver", si, .22, 1), L("Plastic", bk, .25), L("Silver_lid", lid, .22, 1), L("Plastic_lid", knob, .25)])


# ---------------------------------------------------------------- boxes and desk
@design("containers/box_cigarette")
def cig_box():
    W, Dp, ch = .38, .27, .032
    def plan(n, g, y0, y1, c, **k):
        a, b = W/2+g, Dp/2+g; q = ch+g*.41
        pts = [(-a+q, -b), (a-q, -b), (a, -b+q), (a, b-q), (a-q, b), (-a+q, b), (-a, b-q), (-a, -b+q)]
        return grp(n, [poly("p", pts, y0, y1, c)], rotate=[90, 0, 0], **k)
    # plan() is drawn in x-y and laid flat by a turn about x: its "z" becomes height, downward
    def slab(n, g, y0, y1, c, **k): return plan(n, g, -y1, -y0, c, **k)
    wood = [slab("body", -.004, .006, .062, BLACK)]
    br = [slab("base", .004, 0, .012, GOLD), slab("belt", .004, .048, .062, GOLD),
          box("catch", [0, .05, Dp/2+.004], [.07, .022, .014], GOLD, round=.1),
          slab("hollow", -.016, -.01, .08, BRASS_D, mode="sub"), slab("floor", -.012, .006, .016, BRASS_D)]
    lw = [slab("lid", -.004, .064, .1, BLACK)]
    strips = grp("bands", [grp(f"s{i}", [box("s", [o, .1005, 0], [.0075, .007, .6], GOLD)], at=[.085, 0, -.05], rotate=[0, 45, 0]) for i, o in enumerate((-.04, -.024, -.008, .008, .024, .04))])
    lb = [slab("seam", .004, .063, .074, GOLD), grp("top_frame", [slab("o", .002, .09, .103, GOLD), slab("i", -.014, .08, .12, GOLD, mode="sub")]),
          grp("stripes", [strips, slab("clip", -.008, .08, .12, GOLD, mode="intersect")]),
          box("tab", [0, .072, Dp/2+.004], [.06, .016, .014], GOLD, round=.1)]
    return ("Mass: flat black lacquer case with cut corners. Added: gold base, belt and lid bands, a framed lid crossed at one corner by six thin gold strips, a catch. The lid hinges at the back. Modelled twice life size.",
            T("box", ["cigarette box", "cigarette case", "lacquer box", "trinket box"], {"Wood": M("lumber", "lacquered", hollow=True), "Brass": M("brass", "polished"), "Wood_lid": M("lumber", "lacquered"), "Brass_lid": M("brass", "polished")},
              setting=("home", "office"), scale=2, parts={"lid": {"layers": ["Wood_lid", "Brass_lid"], "joint": "hinge", "pivot": [0, .063, -Dp/2], "axis": [1, 0, 0]}}),
            [L("Wood", wood, .15), L("Brass", br, .3, 1), L("Wood_lid", lw, .15), L("Brass_lid", lb, .3, 1)])


@design("writing/inkstand_marble")
def inkstand():
    mb = [box("slab", [0, .028, 0], [.35, .034, .18], MARBLE, round=.08), box("groove", [0, .05, .06], [.2, .02, .022], "#1c1d21", mode="sub", round=.5)]
    br = [box("feet", [.145, .007, .065], [.034, .016, .03], BRASS, mirror="xz", round=.2),
          box("inlay", [0, .046, .034], [.19, .007, .007], GOLD),
          turned("holder", [(.026, .044), (.025, .054), (.014, .062), (.012, .075), (.017, .112)], BRASS),
          torus("holder_ring", [0, .05, 0], .024, .006, GOLD), rod("mouth", [0, .085, 0], [0, .14, 0], .0085, BRASS_D, round_=0, mode="sub")]
    gl, caps = [], []
    for side, sx in (("left", -1), ("right", 1)):
        x = .112*sx
        gl.append(grp(f"well_{side}", [box("cube", [x, .077, -.012], [.078, .068, .078], CRYSTAL, round=.12), cyl("neck", [x, .114, -.012], .022, .016, CRYSTAL),
                                      box("bore", [x, .08, -.012], [.056, .052, .056], "#a9c4c8", mode="sub", round=.1),
                                      cyl("mouth", [x, .115, -.012], .014, .04, "#a9c4c8", mode="sub")]))
        caps.append([cyl("cap", [x, .128, -.012], .029, .018, BRASS, round=.15), torus("edge", [0, 0, 0], .027, .0045, GOLD, blend=0), ball("top", [x, .136, -.012], [.036, .012, .036], BRASS)])
        caps[-1][1]["at"] = [x, .121, -.012]
    return ("Mass: black marble slab on four brass feet, two square glass wells with brass caps, an empty turned pen holder between them, a pen groove and a brass inlay line.",
            T("inkwell", ["inkstand", "desk set", "ink wells", "pen stand"], {"Marble": M("marble", "polished"), "Brass": M("brass", "polished"), "Glass": M("clear_glass"), "Brass_cap_left": M("brass", "polished"), "Brass_cap_right": M("brass", "polished")},
              setting=("office", "library"), sockets={f"ink_{n}": {"for": "ink", "at": [x, .09, -.012], "size": .05} for n, x in (("left", -.112), ("right", .112))},
              parts={f"cap_{n}": {"layers": [f"Brass_cap_{n}"], "joint": "loose"} for n in ("left", "right")}),
            [L("Marble", mb, .18), L("Brass", br, .3, 1), L("Glass", gl, .08), L("Brass_cap_left", caps[0], .3, 1), L("Brass_cap_right", caps[1], .3, 1)])


@design("writing/magnifier_jade")
def magnifier():
    cy = .39
    jd = [turned("grip", [(.024, .045), (.03, .065), (.031, .095), (.026, .14), (.022, .185), (.024, .21)], JADE)]
    br = [turned("end", [(0, 0), (.016, .004), (.019, .016), (.013, .026), (.027, .036), (.029, .05), (.024, .056)], BRASS),
          turned("ferrule", [(.026, .205), (.03, .212), (.022, .226), (.019, .24), (.028, .25), (.016, .26), (.015, .285)], BRASS),
          zring("rim", [0, cy, 0], .123, .014, BRASS), zring("rim2", [0, cy, .006], .108, .0055, GOLD), disc("edge", [0, cy, 0], .118, .016, BRASS),
          disc("open", [0, cy, 0], .108, .1, BRASS_D, mode="sub")]
    lens = [ball("lens", [0, cy, 0], [.224, .224, .034], "#9fc3c6")]
    return ("Mass: round lens in a double brass rim on a turned green handle with brass ferrule and end knob. Stands upright on the knob. Modelled twice life size.",
            T("magnifying_glass", ["magnifier", "reading glass", "lens", "loupe"], {"Jade": M("jade", "polished"), "Brass": M("brass", "polished"), "Glass": M("clear_glass")}, mount="held", setting=("office", "library"), scale=2),
            [L("Jade", jd, .2), L("Brass", br, .3, 1), L("Glass", lens, .05)])


@design("writing/calendar_desk")
def calendar():
    mb = [box("p1", [0, .014, 0], [.44, .028, .17], MARBLE, round=.05), box("p2", [0, .035, 0], [.405, .018, .145], MARBLE, round=.05), box("p3", [0, .05, 0], [.375, .016, .122], MARBLE, round=.05)]
    ry = .322
    br = [grp("post", [box("foot", [.166, .09, 0], [.042, .07, .044], BRASS, round=.08), box("shaft", [.166, .21, 0], [.022, .25, .026], BRASS, round=.08),
                       box("cap", [.166, ry+.014, 0], [.03, .02, .034], GOLD, round=.1)], mirror="x"),
          rod("rail", [-.17, ry, 0], [.17, ry, 0], .0085, GOLD), rod("low_rail", [-.17, .088, -.012], [.17, .088, -.012], .0085, BRASS),
          box("ledge", [0, .092, .046], [.306, .016, .024], GOLD, round=.15)]
    for i, x in enumerate((-.105, -.062, .062, .105)):
        br.append(grp(f"loop{i}", [torus("t", [0, 0, 0], .02, .0052, GOLD)], at=[x, ry-.011, .006], rotate=[0, 0, 90]))
    tilt = -9
    pp = [grp("leaves", [box("block", [0, -.11, 0], [.29, .21, .03], PAPER, round=.02),
                         box("edge", [0, -.213, .017], [.3, .006, .008], "#b9b09a", mode="sub"),
                         box("v", [.048, -.14, .016], [.005, .13, .006], "#a89f8a", mode="sub", mirror="x"),
                         box("h", [0, -.068, .016], [.29, .005, .006], "#a89f8a", mode="sub")], at=[0, ry-.02, .005], rotate=[tilt, 0, 0])]
    br.append(rod("prop", [-.155, .092, .04], [.155, .092, .04], .007, BRASS))
    br.append(rod("stay", [-.14, .088, -.012], [-.14, .092, .04], .007, BRASS)); br.append(rod("stay2", [.14, .088, -.012], [.14, .092, .04], .007, BRASS))
    return ("Mass: a stepped black marble base, two brass posts with a top rail, a block of blank leaves hanging from four rings and resting on a brass ledge. Modelled twice life size.",
            T("calendar", ["desk calendar", "flip calendar", "date stand", "day planner"], {"Marble": M("marble", "polished"), "Brass": M("brass", "polished"), "Paper": M("paper")}, setting=("office",), scale=2),
            [L("Marble", mb, .18), L("Brass", br, .3, 1), L("Paper", pp, .8)])


@design("writing/tray_letter")
def letter_tray():
    br = [box("slab", [0, .042, 0], [.29, .084, .33], BRASS, round=.03), box("well", [0, .066, 0], [.27, .12, .31], BRASS_D, mode="sub"),
          box("notch", [0, .093, .165], [.16, .11, .06], BRASS_D, round=.45, mode="sub"),
          box("base", [0, .006, 0], [.302, .012, .342], BRONZE, round=.15)]
    return ("Mass: a shallow square brass tray with upright sides on a thin base moulding. Cut: the well and a rounded scoop in the front wall.",
            T("tray", ["letter tray", "paper tray", "in tray", "document tray"], {"Brass": M("brass", "polished")}, setting=("office",)),
            [L("Brass", br, .38, 1)])


@design("decor/mirror_dressing")
def mirror():
    br = [box("p1", [0, .012, 0], [.4, .024, .13], BRASS, round=.06), box("p2", [0, .032, 0], [.362, .018, .108], BRASS, round=.06), box("p3", [0, .049, 0], [.325, .018, .086], BRASS, round=.06)]
    for i, (x, top, z) in enumerate(((.128, .335, .0), (.15, .27, .0), (.171, .2, .0))):
        br.append(grp(f"fin{i}", [box("f", [x, (.05+top)/2, z], [.02, top-.05, .05-.009*i], BRASS, round=.05),
                                  box("cut", [x+.011, top, z], [.024, .024, .1], BRASS, rotate=[0, 0, 45], mode="sub")], mirror="x", rotate=[0, 0, 0]))
    pts = [(-.092, .07), (.092, .07), (.142, .42), (0, .52), (-.142, .42)]
    br.append(grp("frame", [poly("o", pts, -.018, .018, GOLD), poly("i", pts, -.008, .05, BRASS_D, grow=-.017, mode="sub")]))
    br.append(box("sill", [0, .066, 0], [.23, .022, .046], BRASS, round=.1))
    gl = [poly("glass", pts, -.01, .006, MIRROR, grow=-.0145)]
    return ("Mass: a pointed five-sided mirror, wider at the top, between three stepped fins a side on a stepped base. Cut: the frame is sunk for the glass.",
            T("mirror", ["dressing mirror", "vanity mirror", "table mirror", "looking glass"], {"Brass": M("brass", "polished"), "Mirror": M("mirror_glass")}, setting=("bedroom", "home"), style=["streamline"]),
            [L("Brass", br, .3, 1), L("Mirror", gl, .05, 1)])


# ---------------------------------------------------------------- write
def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco/props" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    mark = " (ad_p1 r2)" if name in ROUND2 else MARK
    mine = [p for p in sorted(cdir.glob("c*.json")) if mark in p.read_text(encoding="utf-8")]
    if mine:
        out = mine[0]
    else:
        out = cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    out.write_text(json.dumps({"about": about+mark, "tags": tags, "layers": layers}), encoding="utf-8")
    print(f"art_deco/props/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
