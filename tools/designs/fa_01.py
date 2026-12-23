"""Fantasy batch FA01: stone walls, ruins, foundation block.  python tools/designs/fa_01.py [id ...]"""
import json, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *


def chips(n, pts, s=.13, c=STONE_L):
    """Knocked corners: a small tilted cube bitten out at each point."""
    return grp(n, [box(f"chip{i}", p, [s, s, s], c, rotate=[35, 45+17*i, 20]) for i, p in enumerate(pts)], mode="sub")


def courses(wall):
    """Course lines and head-joint x positions of a stone_wall, read back from its joint shapes."""
    j = next(s for s in wall if s["name"] == "joints")["children"]
    beds = [s["at"][1] for s in j if s["name"].startswith("bed")]
    heads = []
    for g in j:
        if g["name"].startswith("heads"):
            m, s, o = g["repeat"]["linear"][0], g["repeat"]["steps"][0], g["at"][0]
            heads.append([o+(k-(m-1)/2)*s for k in range(m)])
    return beds, heads


def wall_stone():
    w = stone_wall(seed=1)
    w.append(chips("chips", [[-.47, 3.0, .31], [.94, 2.82, .31], [-.9, .32, .32], [.5, 3.0, -.31]], .1))
    return "Mass: kit stone_wall (coursed slab, cut joints, proud blocks, plinth, coping). Cut: four knocked corners. Ends flush, tiles.", [L("Stone", w, .9)]


def wall_loophole():
    w = stone_wall(seed=2)
    y0, y1 = 1.25, 2.15; ym = (y0+y1)/2
    fr = lambda n, x, y, sx, sy, d=.62, c=STONE_L: box(n, [x, y, 0], [sx, sy, d], c, round=.06)
    w += [fr("lintel", 0, y1+.12, .66, .24), fr("sill", 0, y0-.09, .72, .18, .66),
          grp("jambs", [fr("low", .19, y0+.23, .24, .44, .59), fr("high", .23, y1-.22, .32, .43, .585, STONE)], mirror="x"),
          box("slit", [0, ym, 0], [.13, y1-y0, 1], STONE_D, mode="sub"),
          box("chamfer", [.065, ym, .31], [.07, y1-y0, .07], STONE_D, rotate=[0, 45, 0], mode="sub", mirror="x"),
          grp("splay", [box("room", [0, ym, -.24], [.6, y1-y0, .52], STONE_D),
                        box("cheek", [.29, ym, -.04], [.22, y1, .8], STONE_D, rotate=[0, -30, 0], mode="sub", mirror="x")], mode="sub"),
          chips("chips", [[.33, y1+.24, .31], [-1.0, 3.0, .31]], .09)]
    return "Mass: stone_wall. Added: dressed lintel, sill and jamb blocks through the wall. Cut: the slit with chamfered front edges and a wide splay on the back.", [L("Stone", w, .9)]


def pointed(n, a, R, ys, y0, grow, z, d, c, **k):
    """Pointed arch prism: half width a, arc radius R from springing ys, straight down to y0."""
    # two arcs intersected (no mirrored group: that left a ledge and a fin inside the recess)
    return grp(n, [cyl("arc_r", [a-R, ys, z], R+grow, d, c, axis="z"), cyl("arc_l", [R-a, ys, z], R+grow, d, c, axis="z", mode="intersect"),
                   box("upper", [0, ys+R, z], [4*R, 2*R, d+.1], c, mode="intersect"),
                   box("jambs", [0, (y0+ys+.06)/2, z], [2*(a+grow), ys+.06-y0, d], c)], **k)


def wall_arch_blind():
    w = stone_wall(seed=3, proud=10)
    a, R, ys, y0, face = .7, 1.28, 1.42, .32, .06
    w += [pointed("recess", a, R, ys, y0, .1, face+.3, .6, STONE, mode="sub"),
          grp("recess_joints", [grp("beds", [box("bed", [0, 0, face], [2*a+.16, .024, .05], JOINT)], at=[0, y0+.29*4, 0], repeat=lin(ny=7, sy=.29))] +
              [grp(f"heads{i}", [box("head", [0, 0, face], [.024, .29, .05], JOINT)], at=[.11 if i % 2 else -.11, y0+.29*i+.145, 0], repeat=lin(nx=4 if i % 2 else 3, sx=.44)) for i in range(7)], mode="sub")]
    # two stepped orders of the archivolt
    order = lambda n, g0, g1, z0, z1, c: grp(n, [pointed("o", a, R, ys, ys, g1, (z0+z1)/2, z1-z0, c), pointed("i", a, R, ys, ys-.1, g0, (z0+z1)/2, 1, c, mode="sub")])
    w += [order("outer", .11, .23, .16, .33, STONE_L), order("inner", .0, .12, .02, .25, STONE),
          grp("roll_groove", [pointed("o", a, R, ys, ys, .19, .33, .06, STONE_D), pointed("i", a, R, ys, ys-.1, .165, .33, 1, STONE_D, mode="sub")], mode="sub"),
          grp("columns", [box("footing", [a+.1, .16, .23], [.28, .32, .3], STONE_D, round=.08), box("base", [a+.1, .37, .24], [.24, .1, .24], STONE_L, round=.2),
                          cyl("shaft", [a+.14, (.4+ys)/2, .26], .072, ys-.4, STONE_L), cyl("shaft_in", [a+.01, (.4+ys)/2, .14], .06, ys-.4, STONE),
                          box("neck", [a+.1, ys-.14, .23], [.22, .05, .24], STONE_L, round=.3), box("capital", [a+.1, ys-.07, .22], [.26, .09, .28], STONE, round=.1),
                          box("abacus", [a+.11, ys, .23], [.34, .08, .3], STONE_L, round=.08), box("jamb_back", [a+.12, (ys+y0)/2, .1], [.24, ys-y0, .24], STONE)], mirror="x"),
          chips("chips", [[1.02, 1.46, .39], [-.31, 3.0, .31]], .09)]
    return "Mass: stone_wall. Cut: a pointed recess (two arcs, mirrored) with its own courses, a groove round the outer order. Added: two-order archivolt on mirrored colonnettes.", [L("Stone", w, .9)]


def wall_crenel_buttress():
    H = 2.62
    w = stone_wall(H=H, coping=0, seed=4)
    w += [grp("corbels", [box("corbel", [0, H-.13, .29], [.14, .2, .18], STONE, round=.1), box("under", [0, H-.25, .36], [.2, .14, .14], STONE, rotate=[45, 0, 0], mode="sub")], mirror="z", repeat=lin(nx=10, sx=.3)),
          box("ledge", [0, H+.05, 0], [3, .1, .82], STONE_L, round=.1),
          box("parapet", [0, H+.27, 0], [3, .36, .68], STONE),
          grp("merlons", [box("merlon", [0, H+.62, 0], [.46, .36, .68], STONE), box("cap", [0, H+.84, 0], [.5, .11, .76], STONE_L),
                          box("weathering", [0, H+.9, .4], [.6, .1, .14], STONE_L, rotate=[35, 0, 0], mode="sub", mirror="z"),
                          box("joint", [0, H+.62, 0], [.5, .024, .9], JOINT, mode="seam", blend=.016)], repeat=lin(nx=4, sx=.75)),
          box("bed", [0, H+.27, 0], [3.1, .022, .68], JOINT, mode="seam", blend=.016),
          grp("heads", [box("j", [0, H+.18, .34], [.024, .18, .05], JOINT, mirror="z")], repeat=lin(nx=6, sx=.47), mode="sub"),
          grp("heads2", [box("j", [0, H+.36, .34], [.024, .18, .05], JOINT, mirror="z")], repeat=lin(nx=5, sx=.55), mode="sub"),
          grp("buttress", [grp("body", [box("pier", [0, .98, .36], [.38, 1.96, .5], STONE),
                                        box("slope", [0, 2.02, .66], [.6, .34, .8], STONE, rotate=[48, 0, 0], mode="sub"),
                                        box("bed1", [0, .66, .36], [.6, .024, .5], JOINT, mode="seam", blend=.018),
                                        box("bed2", [0, 1.02, .36], [.6, .024, .5], JOINT, mode="seam", blend=.018),
                                        box("bed3", [0, 1.38, .36], [.6, .024, .5], JOINT, mode="seam", blend=.018)]),
                           box("cap", [0, 1.865, .47], [.46, .09, .5], STONE_L, rotate=[48, 0, 0], round=.1),
                           box("foot", [0, .16, .42], [.5, .32, .52], STONE_D, round=.1)], at=[.82, 0, 0], mirror="x"),
          chips("chips", [[-1.35, H+.89, .38], [.15, H+.89, .38], [1.07, .32, .68]], .09)]
    return "Mass: stone_wall. Added: corbel row (one repeat), ledge, parapet with 4 merlons (tiles: half gaps at the ends), two buttresses (one mirrored) with sloped caps.", [L("Stone", w, .9)]


def wall_ruin_gap():
    w = stone_wall(seed=5, proud=14)
    beds, heads = courses(w)
    ys = [.32]+beds+[2.82, 3.0]
    E = 1.13                                    # both ends keep full height and coping, so the piece tiles
    # removed (x0, x1) per course from the bottom; uneven steps, some courses stay put, some jump
    gap = [None, None, None, (-.26, .1), (-.34, .46), (-.8, .52), (-.86, .55), (-1.0, 1.02), (-E, E)]
    cuts, spans = [], []
    for i, iv in enumerate(gap[:len(ys)-1]):
        if not iv: continue
        snap = lambda x: min([q for q in (heads[i] if i < len(heads) else []) if abs(q) <= E], key=lambda q: abs(q-x), default=x)
        x0, x1 = snap(iv[0]), snap(iv[1])
        hi = ys[i+1]+.03 if i < len(ys)-2 else 3.5
        cuts.append(box(f"cut{i}", [(x0+x1)/2, (ys[i]+hi)/2, 0], [x1-x0, hi-ys[i], 1], STONE_D))
        spans.append((i, x0, x1))
    w.append(grp("break", cuts, mode="sub"))
    sp = {i: (x0, x1) for i, x0, x1 in spans}
    at = lambda n, x, y, size, c=STONE, rot=(0, 0, 0), z=0: box(n, [x, y, z], size, c, rotate=list(rot), round=.25)
    mid = lambda i: (ys[i]+ys[i+1])/2
    w += [at("jut_left", sp[5][0]+.04, mid(5), [.46, ys[6]-ys[5]-.03, .52], STONE_L),
          at("jut_right", sp[4][1]-.06, mid(4), [.42, ys[5]-ys[4]-.03, .54]),
          at("tilted", sp[5][0]+.12, ys[6]+.075, [.3, .19, .36], STONE_D, (0, 18, -17)),
          at("on_floor", -.05, ys[3]+.085, [.34, .19, .36], STONE_L, (0, 24, 0), .02),
          at("fallen1", -.25, .11, [.42, .24, .3], STONE_D, (0, 22, 0), .43), at("fallen2", .28, .075, [.28, .17, .24], STONE, (0, -35, 0), .42),
          chips("chips", [[1.5, 3.0, .31], [-1.2, .32, .32]], .1)]
    return "Mass: stone_wall. Cut: an uneven gap along the head joints, both ends left at full height with coping. Added: two blocks jutting into the gap, a tilted one, fallen ones.", [L("Stone", w, .9)]


def wall_corner_ruin():
    W, H, t = 2.4, 3.0, .5
    MORTAR, rh = "#8b7d6a", .1
    stone, brick = [], []
    # (name, seed, yaw, at, sgn: which local end is the corner, broken edge as (y_from, y_to, distance from the corner))
    for name, seed, yaw, at, sgn, edge, up in (("back", 6, 0, [0, 0, -.95], 1, [(.65, .95, 2.25), (.95, 1.3, 1.95), (1.3, 1.65, 1.65), (1.65, 2.3, 1.15), (2.3, 2.65, .8), (2.65, 3.5, .55)], .28),
                                               ("side", 8, 90, [-.95, 0, 0], -1, [(.65, .95, 2.1), (.95, 1.3, 1.75), (1.3, 1.65, 1.5), (1.65, 2.3, 1.0), (2.3, 2.65, .7), (2.65, 3.5, .5)], .3)):
        w = stone_wall(W, H, t, seed=seed, coping=0, proud=0)
        w = [x for x in w if x["name"] not in ("plinth_bevel", "plinth_joints")]
        span = lambda n, s0, y0, y1, z, d, c: box(n, [sgn*((s0+W+.3)/2-W/2), (y0+y1)/2, z], [W+.3-s0, y1-y0, d], c)
        g = grp("break", [span(f"cut{i}", s0, y0, y1+.03, 0, t+.5, BRICK) for i, (y0, y1, s0) in enumerate(edge)], mode="sub")
        # facing fallen off the inner face above the base courses, down to the brick
        patch = grp("patch", [span(f"p{i}", s0, y0, H+.5, .25, .3, BRICK) for i, (s0, y0) in enumerate([(1.3, .62), (.6, 1.22)])], mode="sub")
        stone.append(grp(name, w+[g, patch], at=at, rotate=[0, yaw, 0]))
        core = [box("core", [0, H/2-.04, .045], [W-.04, H-.08, .35], BRICK),
                box("beds", [0, H/2, .22], [W+.2, .016, .04], MORTAR, mode="sub", repeat=lin(ny=29, sy=rh))]
        core += [box(f"heads{o}", [o*.125-.06, H/2-rh/2+o*rh, .22], [.016, rh, .04], MORTAR, mode="sub", repeat=lin(nx=10, ny=14, sx=.25, sy=2*rh)) for o in (0, 1)]
        # the brick core stands a few courses higher than the stone facing
        core.append(grp("break", [span(f"cut{i}", s0+.1, round((y0+up)/rh)*rh, round((y1+up)/rh)*rh+.02, 0, 1, BRICK) for i, (y0, y1, s0) in enumerate(edge) if y0+up < H], mode="sub"))
        brick.append(grp(name, core, at=at, rotate=[0, yaw, 0]))
    loose = lambda n, x, z, s, yaw, c: box(n, [x, s[1]/2-.01, z], s, c, rotate=[0, yaw, 0], round=.2)
    stone += [loose("fallen1", -.35, -.45, [.4, .22, .3], 28, STONE)]
    brick += [loose("brick1", -.3, -.3, [.22, .09, .11], 35, BRICK)]
    return "Mass: two stone_walls (one turned 90) round a brick core. Cut: stepped breaks toward both ends, fallen facing on the inner faces showing brick. Added: rubble.", [L("Stone", stone, .9), L("Brick", brick, .9)]


def foundation_block():
    W, t = 1.9, .9
    body = stone_wall(W, .58, t, seed=7, plinth=0, coping=0, proud=6, y0=.3)
    beds, _ = courses(body)
    ends = [box(f"end_bed{i}", [W/2, y, 0], [.05, .026, t+.2], JOINT, mirror="x") for i, y in enumerate(beds)]
    ys = [.3]+beds+[.88]
    ends += [box(f"end_head{i}", [W/2, (ys[i]+ys[i+1])/2, (.1, -.14, .12)[i % 3]], [.05, ys[i+1]-ys[i], .026], JOINT, mirror="x") for i in range(len(ys)-1)]
    body.append(grp("ends", ends, mode="sub"))
    paving = []
    for j, (z, xs) in enumerate([(-.31, [-.95, -.42, .15, .55, .95]), (0, [-.95, -.6, -.05, .4, .95]), (.31, [-.95, -.35, .28, .95])]):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            paving.append(box(f"pave{j}_{i}", [(a+b)/2, .96, z*1.01], [b-a-.022, .2+.012*((i+j) % 3), .32 if j != 1 else .29], (STONE, STONE_L, STONE)[(i+j) % 3], round=.14))
    body += [box("bedding", [0, .88, 0], [W-.06, .08, t-.06], JOINT)]+paving
    body += [box("plinth", [0, .15, 0], [2.1, .31, 1.1], STONE_D, round=.06),
             grp("plinth_front", [box("j", [0, .15, .55], [.028, .4, .07], JOINT, mirror="z")], repeat=lin(nx=3, sx=.55), mode="sub"),
             grp("plinth_ends", [box("j", [1.05, .15, 0], [.07, .4, .028], JOINT, mirror="x")], at=[0, 0, .05], mode="sub"),
             chips("chips", [[1.05, .31, .55], [-.95, 1.06, .46], [.2, .31, .55]], .1)]
    return "Mass: a short thick stone_wall body (two big courses, joints on the ends too) on a wider plinth course, topped by separate paving stones.", [L("Stone", body, .9)]


DIRS = {"wall_stone": "walls", "wall_loophole": "walls", "wall_arch_blind": "walls", "wall_crenel_buttress": "walls",
        "wall_ruin_gap": "ruins", "wall_corner_ruin": "ruins", "foundation_block": "walls"}
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        about, layers = globals()[i]()
        d = ROOT/"fantasy/architecture"/DIRS[i]/i/"candidates"
        p = d/("c02.json" if DIRS[i] == "ruins" else "c01.json")
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, p.relative_to(ROOT).as_posix())
