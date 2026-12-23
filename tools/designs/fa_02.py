"""Fantasy batch FA02: roofs, chimney, awning.  python tools/designs/fa_02.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *
from sdfkit import horn

W, D, H = 3.0, 1.6, 1.9
LEN = math.hypot(D, H); ANG = math.degrees(math.atan2(H, D)); SA, CA = H/LEN, D/LEN
def on(x, y, z): return [x, H+y*CA-z*SA, y*SA+z*CA]          # slope frame (+z side) -> world
def above(x, y, c=OAK_D):   # cutter: everything below y (keeps what is above)
    return box("floor", [0, y-2, 0], [8, 4, 8], c, mode="sub")


def roof(c, c2, row, tile, t, slips, gaps, seed=1, gable=False, raised=0):
    """Both slopes of the module: (tiles, wood). slips / gaps: (side 0 front 1 back, row, x)."""
    r = random.Random(seed); tiles, wood = [], []
    for side in (0, 1):
        g = tiled_slope("s", W, D, H, c, c2, row, tile, t, seed=seed+side, mirror=None)
        rows = g["children"][0]["children"]; wood_boards = rows.pop(0); s = LEN/len(rows)
        def put(i, x, kind, rows=rows):
            kids = rows[i]["children"]; z = (i+.5)*s
            if kind == "gap": kids.append(box(f"missing{len(kids)}", [x, t*.6, z+.03], [tile*.94, t*3, s*1.1], OAK_D, mode="sub"))
            elif kind == "slip":
                kids.append(box(f"hole{len(kids)}", [x, t*.6, z+.02], [tile*.96, t*3, s*1.1], OAK_D, mode="sub"))
                kids.append(box(f"slipped{len(kids)}", [x+.03, t*1.35, z+s*.55], [tile*.88, t, s*1.15], c, rotate=[-5, 11, 0]))
            else: kids.append(box(f"raised{len(kids)}", [x, t*1.05, z+s*.12], [tile*r.uniform(.7, .95), t*.8, s*1.15], r.choice([c, c2]), rotate=[-7, r.uniform(-4, 4), 0]))
        for sd, i, x in gaps:
            if sd == side: put(i, x, "gap")
        for sd, i, x in slips:
            if sd == side: put(i, x, "slip")
        for _ in range(raised): put(r.randrange(1, len(rows)-1), r.uniform(-1.3, 1.3), "raised")
        turn = {"rotate": [0, 180, 0]} if side else {}
        tiles.append(grp(f"slope{side}", [g], **turn))
        wood.append(grp(f"under{side}", [grp("boards", [wood_boards], at=[0, H, 0], rotate=[ANG, 0, 0])], **turn))
    # rafters (under the boards), horizontal tail stubs out past the eave, purlins, ridge beam
    wood.append(grp("Rafters", [grp("pair", [box("rafter", on(0, -.1, LEN/2), [.11, .11, LEN], OAK, rotate=[ANG, 0, 0]), above(0, 0)], repeat=lin(nx=4, sx=.947))], mirror="z"))
    wood.append(grp("Tails", [box("tail", [0, .05, 1.53], [.09, .1, .46], OAK_L)], repeat=lin(nx=4, sx=.947), mirror="z"))
    wood.append(grp("Purlins", [box("purlin", on(0, -.19, LEN*.56), [W, .11, .12], OAK_D, rotate=[ANG, 0, 0])], mirror="z"))
    wood.append(box("ridge_beam", [0, H-.29, 0], [W, .18, .12], OAK_D))
    # end trusses: tie beam, king post, two braces
    for name, x in ([("end_l", -1.42)] if gable else [("end_l", -1.42), ("end_r", 1.42)]):
        wood.append(grp(name, [box("tie", [0, .08, 0], [.12, .14, 2.9], OAK), box("king", [0, .92, 0], [.11, 1.62, .13], OAK),
                               grp("braces", [strut("brace", (.04, .2), (.74, .98), .09, .09)], mirror="z")], at=[x, 0, 0]))
    return tiles, wood


def strut(n, a, b, w, thick, c=OAK, x=0):
    """Straight timber in the y-z plane from a=(z, y) to b."""
    dz, dy = b[0]-a[0], b[1]-a[1]
    return box(n, [x, (a[1]+b[1])/2, (a[0]+b[0])/2], [thick, w, math.hypot(dz, dy)], c, rotate=[math.degrees(math.atan2(-dy, dz)), 0, 0])


def ridge_tiles(c, c2):
    return [grp("Ridge", [cyl("tile", [0, H+.05, 0], .105, 3/7-.012, c, axis="x", round=.15), cyl("collar", [3/14-.04, H+.05, 0], .125, .07, c2, axis="x", round=.2)], repeat=lin(nx=7, sx=3/7))]


def gable_end():
    """Closed gable at +x: plaster, timber frame, bargeboards, finial post."""
    cutter = grp("over_roof", [box("o", on(1.4, 1.5-.02, LEN/2), [1, 3, LEN+2], PLASTER, rotate=[ANG, 0, 0])], mirror="z", mode="sub")
    plaster = [grp("Gable", [box("panel", [1.38, H/2+.05, 0], [.08, H-.1, 3.0], PLASTER), cutter], )]
    wood = [box("tie", [1.43, .1, 0], [.14, .18, 2.9], OAK), box("king", [1.43, .94, 0], [.13, 1.68, .15], OAK),
            grp("braces", [strut("brace", (.05, .22), (.8, .9), .11, .11, OAK_L, 1.43), strut("stud", (.82, .15), (.82, .86), .1, .11, OAK, 1.425)], mirror="z"),
            grp("Barge", [grp("board", [box("b", on(1.555, -.02, LEN/2), [.11, .2, LEN+.04], OAK, rotate=[ANG, 0, 0]), above(0, 0)])], mirror="z"),
            grp("pegs", [cyl("peg", [1.615, on(0, 0, f*LEN)[1]-.02, on(0, 0, f*LEN)[2]], .03, .05, OAK_D, axis="x") for f in (.25, .6, .85)], mirror="z")]
    return plaster, wood


def finial_post(c=OAK):
    return [box("finial_post", [1.555, H+.08, 0], [.14, .72, .14], c), box("finial_collar", [1.555, H+.46, 0], [.19, .07, .19], OAK_D),
            lathe("finial_spike", [1.555, H+.72, 0], [[.085, -.23], [.095, -.16], [.04, -.04], [0, .23]], c)]


def roof_slate():
    tiles, wood = roof(SLATE, SLATE_D, .27, .3, .045, slips=[(0, 6, .45), (1, 4, -.6)], gaps=[(0, 3, -.75), (1, 7, .9)])
    return "Two kit slate slopes (different seeds), boards, rafters with tail stubs, purlins, end trusses, collared ridge tiles. Ends flush, tiles along x.", [L("Tile", tiles+ridge_tiles(SLATE_D, SLATE)), L("Wood", wood)]

def roof_slate_gable():
    tiles, wood = roof(SLATE, SLATE_D, .27, .3, .045, slips=[(0, 6, -.45), (1, 5, .4)], gaps=[(0, 2, .5)], seed=4, gable=True)
    plaster, gw = gable_end()
    return "Slate module closed at +x: plaster gable, timber frame, bargeboards, finial post.", [L("Tile", tiles+ridge_tiles(SLATE_D, SLATE)), L("Wood", wood+gw+finial_post()), L("Plaster", plaster)]

def roof_shingle():
    c, c2 = SHINGLE, "#6d513e"
    tiles, wood = roof(c, c2, .23, .21, .04, slips=[(0, 7, .7), (0, 3, -.3), (1, 5, -.8)], gaps=[(0, 5, -1.0), (1, 8, .3)], seed=7, gable=True, raised=7)
    plaster, gw = gable_end()
    ridge = [grp("Ridge_boards", [box("cap", on(0, .09, .11), [W, .05, .24], OAK_L, rotate=[ANG, 0, 0])], mirror="z"), box("ridge_pole", [0, H+.11, 0], [W+.06, .09, .09], OAK)]
    return "Shingle module, same slope as the slate roof: two-board ridge, slipped and raised shingles, timbered gable end at +x.", [L("Wood", tiles+wood+gw+ridge), L("Plaster", plaster)]


def roof_dormer():
    tiles, wood = roof(SLATE, SLATE_D, .27, .3, .045, slips=[(0, 6, 1.05), (1, 4, -.6)], gaps=[(0, 2, -1.0)], seed=11)
    ZF, EY, RY, HW = 1.1, 1.36, 1.82, .47
    # clip: keep only what is above the main roof surface
    def over(c): return grp("above_roof", [box("o", on(0, 2.04, LEN/2), [6, 4, LEN+3], c, rotate=[ANG, 0, 0])], mode="intersect")
    slope = tiled_slope("dormer_tiles", 1.34, .68, RY-EY+.03, SLATE, SLATE_D, .17, .19, .035, seed=5)
    k = slope["children"][0]["children"]; k.pop(0)
    tiles.append(grp("Dormer_roof", [grp("turned", [slope], at=[0, EY, .68], rotate=[0, 90, 0]), over(SLATE)]))
    tiles.append(grp("Dormer_ridge", [cyl("t", [0, RY+.05, .72], .065, 1.32, SLATE_D, axis="z", round=.1), over(SLATE_D)]))
    gab = math.degrees(math.atan2(RY-EY, .68))
    def gable_cut(z): return grp("over_gable", [box("o", [.34, (RY+EY)/2+.5/math.cos(math.radians(gab))-.02, z], [1.2, 1, 1.2], PLASTER, rotate=[0, 0, -gab])], mirror="x", mode="sub")
    plaster = [grp("Cheeks", [box("body", [0, (RY+.4)/2, ZF-.45], [2*HW, RY-.4, .9], PLASTER), gable_cut(ZF-.45), box("win_hole", [0, .98, ZF], [.62, .62, .2], OAK_D, mode="sub"),
                              over(PLASTER)])]
    bz = ZF+.01
    wood += [grp("Dormer_frame", [grp("corner", [box("post", [HW-.02, 1.0, bz-.02], [.11, .86, .11], OAK)], mirror="x"), box("head", [0, EY-.03, bz], [1.02, .1, .1], OAK),
                                  box("sill", [0, .63, bz+.03], [1.08, .11, .16], OAK_L), box("king", [0, 1.55, bz-.01], [.07, .34, .07], OAK),
                                  grp("jamb", [box("j", [.33, .98, bz], [.08, .64, .09], OAK_D)], mirror="x"), box("lintel", [0, 1.29, bz], [.66, .07, .09], OAK_D),
                                  box("mull_v", [0, .98, bz], [.04, .62, .05], OAK_D), grp("mull_h", [box("m", [0, .98, bz], [.6, .035, .05], OAK_D)], repeat=lin(ny=2, sy=.21)),
                                  grp("barge", [box("b", [.345, (RY+EY)/2+.015, 1.355], [.8, .09, .07], OAK, rotate=[0, 0, -gab])], mirror="x")]),
             grp("Cheek_rails", [box("rail", [HW, EY-.03, .75], [.07, .09, .72], OAK_D)], mirror="x")]
    glass = [box("pane", [0, .98, ZF-.07], [.66, .66, .05], "#33424e")]
    return "Slate module with a gabled timber dormer: cheeks clipped to the roof plane, small kit slate roof turned 90, paned window.", [L("Tile", tiles+ridge_tiles(SLATE_D, SLATE)), L("Wood", wood), L("Plaster", plaster), L("Glass", glass, .1)]


def roof_cresting():
    tiles, wood = roof(SLATE, SLATE_D, .27, .3, .045, slips=[(0, 3, .15), (1, 7, -.2)], gaps=[(0, 7, -1.1), (1, 2, .45)], seed=13)
    y0, y1 = H+.2, H+.72; yc = (y0+y1)/2                 # six bays of .5; the tall finial only at -x, the next piece brings the one at +x
    arc = grp("scroll", [cyl("o", [0, 0, 0], .22, .045, IRON_L, axis="z"), cyl("i", [0, 0, 0], .175, .2, IRON_L, axis="z", mode="sub"),
                         box("sector", [-.3, 0, 0], [.41, .6, .2], IRON_L, mode="intersect")], at=[.25, 0, 0])
    ends = grp("ball_ends", [ball("end", [.155, 0, 0], .072, IRON_L)], repeat=lin(ny=2, sy=.36))
    bay = grp("bay", [grp("half", [arc, ends], mirror="x"), box("tie", [0, 0, 0], [.085, .055, .06], IRON)])
    iron = [box("rail_low", [0, y0, 0], [3.0, .055, .07], IRON), box("rail_top", [0, y1, 0], [3.0, .055, .07], IRON),
            grp("bays", [bay], at=[0, yc, 0], repeat=lin(nx=6, sx=.5)),
            grp("posts", [box("post", [0, (H+.1+y1)/2, 0], [.05, y1-H-.1, .055], IRON), lathe("spear", [0, y1+.15, 0], [[.025, -.14], [.065, -.05], [.032, .03], [0, .14]], IRON),
                          ball("bead", [0, y1+.04, 0], .085, IRON_L)], at=[0, 0, 0], repeat=lin(nx=5, sx=.5)),
            box("end_post", [-1.45, H+.6, 0], [.1, 1.05, .1], IRON), ball("end_knop", [-1.45, H+1.15, 0], .15, IRON_L), box("end_cross", [-1.45, H+1.01, 0], [.24, .055, .06], IRON_L),
            lathe("end_spike", [-1.45, H+1.36, 0], [[.045, -.18], [.06, -.08], [.025, .02], [0, .2]], IRON_L)]
    return "Slate module, ridge tile row, iron cresting: per bay a pair of back-to-back C-scrolls with ball ends, speared posts between; tall finial at -x only so it tiles.", [L("Tile", tiles+ridge_tiles(SLATE_D, SLATE)), L("Wood", wood), L("Metal", iron, .4, 1)]


def roof_cone():
    lead = "#72787e"
    def rr(y): return 1.12*(3.3-y)/2.9 + .42*max(0, 1-y/.9)**2          # straight cone, flaring out at the eave
    def cone(n, y0, y1, r0, r1, c): return lathe(n, [0, (y0+y1)/2, 0], [[r0, (y0-y1)/2], [r1, (y1-y0)/2]], c)
    tiles = [cone(f"core{i}", a, b, rr(a)-.05, max(.03, rr(b)-.05), "#4a5258") for i, (a, b) in enumerate([(.1, .4), (.4, .8), (.8, 3.1)])]
    y, h, rings = .09, .276, []
    for i in range(10):
        top = y+h*1.2; R = rr(y)+.085; Rt = rr(top)-.012; d = max(3, round(math.pi*R/.4)); c = SLATE if i % 2 else "#59626b"
        kids = [cone("ring", y, top, R, Rt, c),
                grp("gaps", [box("gap", [0, (y+top)/2, 0], [3.9, h*1.5, .038], "#353c42")], repeat=rad(d, 0), rotate=[0, (i % 2)*90/d, 0], mode="sub")]
        if i == 4: kids.append(grp("missing", [box("m", [0, y+h*.4, R], [.34, h*.9, .24], "#353c42", mode="sub")], rotate=[0, 38, 0], mode="sub"))
        tiles.append(grp(f"ring{i}", kids)); rings.append((y, top, R, Rt, d)); y += h
    for j, (i, a) in enumerate([(1, -20), (3, 14), (5, -52), (6, 75)]):          # slates standing proud
        y0, y1, R, Rt, d = rings[i]
        tiles.append(grp(f"proud{j}", [box("s", [0, y0+h*.45, R-(R-Rt)*.37+.035], [min(.33, math.pi*R/d*.85), h*1.05, .05], SLATE,
                                           rotate=[-math.degrees(math.atan((R-Rt)/(y1-y0)))-7, 0, (-1)**j*5])], rotate=[0, a, 0]))
    R = rr(.09)+.02
    wood = [cyl("eave_board", [0, .085, 0], R, .09, OAK), grp("tails", [box("t", [0, .045, 0], [2*R+.3, .09, .1], OAK_L)], repeat=rad(10, 0), rotate=[0, 9, 0])]
    metal = [lathe("lead_cap", [0, 3.06, 0], [[rr(2.76)+.12, -.3], [rr(2.9)+.05, -.16], [.1, .06], [.065, .24], [.055, .34]], lead),
             cyl("lead_lip", [0, 2.77, 0], rr(2.76)+.135, .05, lead, round=.4), ball("knop", [0, 3.46, 0], [.21, .18, .21], lead),
             cyl("collar", [0, 3.6, 0], .085, .05, IRON), lathe("spike", [0, 3.94, 0], [[.05, -.38], [.035, 0], [0, .38]], IRON)]
    return "Mass: cone flaring at the eave. 10 slate rings (frustum with a proud lower edge, half-slate staggered gap cutter repeated round the axis), proud slates, lead cap filleting into the finial.", [L("Tile", tiles), L("Wood", wood), L("Metal", metal, .4, 1)]


def chimney_stone():
    r = random.Random(5); S0 = .86; top = 1.44; hs = [.25, .23, .25, .23, .25, .23]
    k = [box("core", [0, top/2, 0], [S0-.09, top, S0-.09], JOINT)]; y = 0
    for i, h in enumerate(hs):
        col = [STONE, STONE, STONE_L, STONE][i % 4]; o = .13 if i % 2 else -.1
        k.append(grp(f"course{i}", [box("block", [0, y+h/2, 0], [S0+r.uniform(-.02, .02), h-.025, S0+r.uniform(-.02, .02)], col, round=.12),
                                    box("head_fb", [o, y+h/2, 0], [.028, h, 1.2], JOINT, mode="sub"), box("head_fb2", [o-.34*(1 if o > 0 else -1), y+h/2, .4], [.026, h, .3], JOINT, mode="sub"),
                                    box("head_s", [0, y+h/2, -o*1.1], [1.2, h, .028], JOINT, mode="sub")])); y += h
    for j, (x, yy, z, w, d) in enumerate([(-.2, .86, .43, .28, .08), (.22, 1.14, .43, .24, .07), (.43, .62, -.1, .08, .3), (-.43, 1.1, .12, .08, .26), (.1, 1.1, -.43, .3, .08)]):
        k.append(box(f"proud{j}", [x, yy, z], [w, .18, d], [STONE_L, STONE_D][j % 2], round=.3))
    # saddle cut: sits over a ridge of the set's roof pitch
    def under(n, a, **kw): return box(n, [0, .56-2*CA, -2*SA*(1 if a > 0 else -1)], [3, 4, 9], STONE_D, rotate=[a, 0, 0], **kw)
    k.append(grp("saddle", [under("a", ANG), under("b", -ANG, mode="intersect")], mode="sub"))
    cap = [grp("Cap", [box("slab", [0, top+.11, 0], [1.1, .22, 1.1], STONE_L, round=.1),
                       box("gap_x", [-.17, top+.11, 0], [.026, .3, 1.3], JOINT, mode="sub"), box("gap_x2", [.2, top+.11, 0], [.026, .3, 1.3], JOINT, mode="sub"),
                       box("gap_z", [0, top+.11, .12], [1.3, .3, .026], JOINT, mode="sub"), box("chip", [.56, top+.22, .56], [.16, .12, .16], STONE_D, rotate=[0, 45, 30], mode="sub")]),
           box("step", [0, top+.27, 0], [.9, .12, .9], STONE, round=.15)]
    def pot(n, x, z, h, tilt):
        return grp(n, [lathe("body", [0, h/2, 0], [[.17, -h/2], [.15, -h*.3], [.135, h*.3], [.14, h/2]], CLAY),
                       cyl("lip", [0, h-.035, 0], .175, .07, CLAY, round=.3), cyl("band", [0, h*.2, 0], .165, .05, CLAY, round=.3),
                       cyl("flue", [0, h, 0], .11, h*.8, "#2e241f", mode="sub")], at=[x, top+.31, z], rotate=[0, 0, tilt])
    return "Mass: rubble stack of courses (block minus head joints) on a joint core, saddle-cut to sit on the ridge; stepped cap, two clay pots.", [L("Stone", k+cap, .9), L("Terracotta", [pot("pot_a", -.2, .05, .4, 0), pot("pot_b", .22, -.05, .52, -2.5)], .8)]


def awning_wood():
    zf, yb, yf = 1.12, 1.62, 1.18; sl = (yb-yf)/zf; a = math.degrees(math.atan(sl)); l = math.hypot(zf, yb-yf)
    def ry(z): return yb-sl*z
    wood = [grp("Brackets", [box("post", [.76, .82, .055], [.13, 1.64, .11], OAK), box("post_cap", [.76, 1.66, .06], [.16, .06, .13], OAK_D),
                             strut("rafter", (.02, ry(.02)-.07), (1.2, ry(1.2)-.07), .13, .12, OAK, .76),
                             grp("brace", [horn("arc", [0, 0, 0], .9, .11, .11, 1, 82, .085, OAK_L)], at=[.76, .3, .9], rotate=[0, 90, 0])], mirror="x"),
            box("front_beam", [0, ry(.98)-.09, .98], [1.8, .1, .1], OAK_D),
            box("wall_rail", [0, 1.5, .04], [1.52, .14, .08], OAK_D)]
    w = l/4; planks = []
    for i, (dx, lx, tw, c) in enumerate([(0, 1.68, 0, PLANK), (.02, 1.66, .5, OAK_L), (-.01, 1.69, -.4, PLANK), (-.03, 1.62, 1.3, OAK_L)]):
        s = (i+.5)*w; z = s*zf/l; planks.append(box(f"plank{i}", [dx, ry(z)+.015+.006*i, z+.004], [lx, .05, w-.014], c, rotate=[a, tw, 0]))
    planks.append(box("split", [-.62, ry(.98), 1.0], [.5, .2, .016], OAK_D, rotate=[a, 4, 0], mode="sub"))
    iron = [grp("pegs", [ball("rafter_nail", [.76, ry(z)+.0, z], [.06, .05, .06], IRON) for z in (.14, 1.17)] + [ball("post_bolt", [.76, y, .11], [.07, .07, .05], IRON) for y in (.28, 1.3)], mirror="x")]
    return "Wall piece, back on z=0: two posts, sloped rafters and curved braces (one side mirrored), front beam, four uneven planks.", [L("Wood", wood+[grp("Planks", planks)]), L("Metal", iron, .4, 1)]


ALL = [roof_slate, roof_slate_gable, roof_shingle, roof_dormer, roof_cresting, roof_cone, chimney_stone, awning_wood]
for f in ALL:
    if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
    d = ROOT/"fantasy/architecture/roofs"/f.__name__/"candidates"
    n = sorted(d.glob("c*.json")); p = d/"c02.json" if f in (roof_cresting, roof_cone) else d/"c01.json"       # round 2 of these two is c02
    about, layers = f(); json.dump({"about": about, "layers": layers}, open(p, "w"), indent=1)
    print(f.__name__, p.stem)
