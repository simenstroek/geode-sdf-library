"""Fantasy batch FA26: watchtower, palisade, gallows frame, pillory, hanging cage, square cage, windlass table, chopping block (all empty).  python tools/designs/fa_26.py [id ...]"""
import json, math, random, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools/designs"))
from sdfkit import *
from fantasy_kit import *
from fa_25 import beam, pole, torus, arc, twist, spline, M, W, R_


def hewn(n, at, w, l, c=OAK, axis="y", crack=True, ch=1.26, **k):
    """Square timber of side w and length l centred on `at`, four edges chamfered, one drying crack on two faces."""
    i = "xyz".index(axis); sz = [w, w, w]; sz[i] = l; big = [w*ch, w*ch, w*ch]; big[i] = l+.1
    turn = [0, 0, 0]; turn[i] = 45
    kids = [box("stick", [0, 0, 0], sz, c, round=.04), box("chamfer", [0, 0, 0], big, c, rotate=turn, mode="intersect")]
    if crack:
        s = [.012, .012, .012]; s[i] = l*.3; p = [0, 0, 0]; p[i] = l*.17; face = 2 if i != 2 else 0; p[face] = w/2
        q = [0, 0, 0]; q[i] = -l*.22; q[face] = -w/2; s2 = list(s); s2[i] = l*.2
        kids += [box("crack", p, s, OAK_D, mode="sub"), box("crack2", q, s2, OAK_D, mode="sub")]
    return grp(n, kids, at=at, **k)

def peg(n, at, r=.022, d=.04, axis="z", c=OAK_L, **k): return cyl(n, at, r, d, c, axis=axis, round=.3, **k)


def watchtower_wood():
    lean = math.degrees(math.atan2(.18, 3.0))
    frame = [grp("posts", [grp("post", [hewn("p", [0, 0, 0], .19, 3.04), ], at=[.91, 1.5, .91], rotate=[-lean, 0, lean])], mirror="xz")]
    def face(n):
        return [grp(n, [beam("brace_a", [-.93, -1.1, .02], [.84, .85, .02], .11, .07), beam("brace_b", [.93, -1.1, -.025], [-.84, .85, -.025], .11, .07, OAK_D),
                        hewn("rail_lo", [0, -1.15, .01], .12, 2.16, axis="x", crack=False), hewn("rail_hi", [0, .95, .01], .12, 1.96, axis="x", crack=False),
                        grp("pegs", [peg("peg", [.9, -1.15, .09])], mirror="x"), grp("pegs_hi", [peg("peg", [.82, .95, .09])], mirror="x"),
                        peg("cross_peg", [0, -.135, .06], .03, c=IRON)], at=[0, 1.5, .93], rotate=[-lean, 0, 0])]
    frame += [grp("front_back", face("face"), mirror="z"), grp("sides", [grp("turn", face("face"), rotate=[0, 90, 0])], mirror="x")]
    deck = [box("floor", [0, 3.08, 0], [2.24, .08, 2.24], PLANK, round=.05),
            box("plank_gap", [0, 3.08, 0], [.016, .12, 2.4], OAK_D, mode="seam", blend=.01, repeat=lin(nx=8, sx=.28)),
            grp("joists", [hewn("j", [0, 2.98, .86], .14, 2.3, axis="x", crack=False)], mirror="z"),
            grp("joists_side", [hewn("j", [.86, 2.95, 0], .12, 2.3, axis="z", crack=False)], mirror="x"),
            grp("roof_posts", [hewn("p", [.98, 3.75, .98], .15, 1.3)], mirror="xz"),
            grp("side_rail", [hewn("top", [.98, 3.88, 0], .1, 1.96, axis="z", crack=False), box("mid", [.98, 3.5, 0], [.06, .08, 1.96], OAK_L, round=.1),
                              box("baluster", [.98, 3.5, 0], [.07, .74, .09], OAK, round=.1, repeat=lin(nz=5, sz=.34))], mirror="x"),
            hewn("back_top", [0, 3.88, -.98], .1, 1.96, axis="x", crack=False), box("back_mid", [0, 3.5, -.98], [1.96, .08, .06], OAK_L, round=.1),
            box("back_bal", [-.17, 3.5, -.98], [.09, .74, .07], OAK, round=.1, repeat=lin(nx=4, sx=.34)),
            box("tilted_board", [.66, 3.5, -.93], [.14, .82, .04], PLANK, rotate=[0, 0, 16], round=.08),
            hewn("front_top", [-.55, 3.88, .98], .1, .86, axis="x", crack=False), box("front_mid", [-.55, 3.5, .98], [.86, .08, .06], OAK_L, round=.1),
            box("front_bal", [-.55, 3.5, .98], [.09, .74, .07], OAK, round=.1, repeat=lin(nx=2, sx=.3)),
            hewn("ladder_stop", [-.12, 3.5, .98], .09, .84, crack=False),
            grp("plates", [hewn("p", [0, 4.36, .98], .13, 2.2, axis="x", crack=False)], mirror="z"),
            grp("tie", [hewn("p", [.98, 4.33, 0], .11, 2.0, axis="z", crack=False), box("king", [.98, 4.69, 0], [.09, .66, .09], OAK, round=.08)], mirror="x"),
            box("ridge_beam", [0, 4.97, 0], [2.5, .12, .12], OAK_D, round=.1)]
    lad = grp("ladder", [grp("rails", [box("r", [.23, 0, 0], [.075, 3.2, .11], OAK_L, round=.15)], mirror="x"),
                         box("rung", [0, -.09, 0], [.46, .055, .07], PLANK, round=.3, repeat=lin(ny=10, sy=.29))], at=[.34, 1.58, 1.45], rotate=[-11.3, 0, 0])
    roof = [tiled_slope("roof", 2.5, 1.3, .8, c=SHINGLE, c2="#6c5140", row=.22, tile=.24, at=(0, 4.24, 0)),
            box("ridge_cap", [0, 5.07, 0], [2.56, .1, .2], OAK_D, round=.3)]
    iron = [grp("straps", [box("band", [.91+.002, 2.98, .84], [.215, .07, .215], IRON, round=.1)], mirror="xz")]
    return ("Mass: four leaning chamfered posts with X bracing and rails on each face (mirrored), plank deck, railed platform, shingled gable roof, front ladder. Added: one slipped board, pegs, iron bands.",
            [W(frame+deck+[lad]), L("Tile", roof, .9), M(iron)])


def palisade_spikes():
    r = random.Random(4)
    def stake(n, x, h, rr, c):
        return lathe(n, [x, h/2, 0], [[rr*1.04, -h/2], [rr, 0], [rr*.96, h/2-.42], [rr*.9, h/2-.37], [rr*.47, h/2-.19], [.014, h/2]], c)
    wood, pale = [], [2.12, 1.93, 2.3, 2.16, 1.98, 2.38, 2.2, 2.06, 2.27, 2.4]
    for i, h in enumerate(pale):
        x = -1.35+.3*i; wood.append(stake(f"stake{i}", x, h, r.uniform(.095, .125), [OAK, OAK_L, OAK][i % 3]))
    wood += [box("crack", [-.75, 1.0, .11], [.012, .5, .07], OAK_D, mode="sub"), box("crack2", [.75, .8, .11], [.012, .42, .07], OAK_D, mode="sub")]
    for i, l in enumerate([1.22, 1.14, 1.3, 1.2, 1.12, 1.26, 1.18, 1.3, 1.16, 1.24]):
        x = -1.35+.3*i; a = 45+r.uniform(-3, 3); s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); rr = r.uniform(.064, .078)
        k = stake(f"spike{i}", 0, l, rr, [OAK_L, OAK][i % 2]); k["at"] = [x, rr*s+l/2*c, .08+l/2*s]; k["rotate"] = [a, 0, 0]; wood.append(k)
    wood += [cyl("rail_front", [0, 1.46, .145], .058, 3.0, OAK_L, axis="x", round=.1), cyl("rail_back", [0, .62, -.13], .058, 3.0, OAK, axis="x", round=.1),
             cyl("rail_spikes", [0, .4, .55], .065, 3.0, OAK_D, axis="x", round=.1)]
    lash = [grp("lash_top", [torus("a", [-.026, 1.46, .145], .062, .016, ROPE, "x"), torus("b", [.026, 1.46, .145], .062, .016, ROPE, "x"),
                             pole("diag", [-.085, 1.38, .15], [.085, 1.54, .15], .017, ROPE), pole("diag2", [.085, 1.38, .175], [-.085, 1.54, .175], .017, ROPE)],
                at=[0, 0, 0], repeat=lin(nx=10, sx=.3)),
            grp("lash_low", [torus("a", [-.018, .4, .55], .068, .015, ROPE, "x"), torus("b", [.018, .4, .55], .068, .015, ROPE, "x")], repeat=lin(nx=10, sx=.3))]
    return ("Mass: ten sharpened logs of uneven height on a 3.0 m module, two rails, a front row of slanted spikes on a low rail. Added: rope lashings (one repeated group). Rails end flush for tiling.",
            [W(wood), R_(lash)])


def gallows():
    deck = [box("deck", [0, .8, 0], [2.3, .1, 1.7], PLANK, round=.05),
            box("plank_gap", [0, .8, 0], [2.5, .14, .016], OAK_D, mode="seam", blend=.01, repeat=lin(nz=7, sz=.24)),
            box("broken_end", [1.16, .8, .72], [.14, .2, .22], OAK_D, mode="sub", rotate=[0, 30, 0]),
            grp("skirt", [hewn("s", [0, .69, .74], .13, 2.2, axis="x", crack=False)], mirror="z"),
            grp("skirt_side", [hewn("s", [1.04, .69, 0], .12, 1.5, axis="z", crack=False)], mirror="x"),
            grp("legs", [hewn("leg", [1.02, .38, .72], .15, .76), beam("knee", [.99, .3, .72], [.66, .66, .72], .09, .08), peg("peg", [1.02, .69, .815])], mirror="xz")]
    frame = [grp("uprights", [hewn("post", [.82, 1.98, -.35], .16, 2.3), beam("knee", [.79, 2.55, -.35], [.4, 3.1, -.35], .1, .09),
                              beam("foot", [.84, 1.34, -.35], [1.12, .85, -.35], .1, .09)], mirror="x")]
    frame += [grp("foot_fb", [grp("one", [grp("turn", [beam("f", [.04, 1.34, 0], [.44, .85, 0], .1, .09)], rotate=[0, -90, 0])], at=[.82, 0, -.35])], mirror="x")]
    frame += [hewn("top_beam", [0, 3.17, -.35], .19, 2.2, axis="x"), grp("top_pegs", [peg("peg", [.82, 3.17, -.25], .03)], mirror="x")]
    stair = [grp("steps", [grp("side", [beam("string", [-.7, .06, .3], [.02, .76, .3], .14, .07, OAK)], mirror="z"),
                           *[box(f"tread{i}", [-.56+.19*i, .17+.18*i, 0], [.24, .055, .6], PLANK, round=.1) for i in range(4)]],
                 at=[-.55, 0, .9], rotate=[0, 90, 0])]
    iron = [grp("straps", [box("strap", [.82, 3.17, -.35], [.05, .215, .215], IRON, round=.08)], at=[.0, 0, 0], mirror="x"),
            grp("nails", [ball("n", [.99, .69, .808], .035, IRON_L)], mirror="xz")]
    x, z = 0.0, -.35
    rp = [torus("wrap_a", [x-.025, 3.17, z], .135, .022, ROPE, "x"), torus("wrap_b", [x+.022, 3.17, z], .137, .022, ROPE, "x"),
          twist("drop", [x, 3.06, z+.02], [x, 2.55, z+.02], .024),
          lathe("knot", [x, 2.47, z+.02], [[.02, -.11], [.05, -.08], [.048, .06], [.022, .11]], ROPE),
          grp("knot_turns", [box("g", [0, 0, 0], [.14, .012, .14], "#8a6c42")], at=[x, 2.47, z+.02], repeat=lin(ny=4, sy=.035), mode="seam", blend=.009),
          spline("loop", [[0, 2.38, -.33], [.085, 2.27, -.33], [.11, 2.1, -.33], [.07, 1.97, -.33], [0, 1.94, -.33], [-.07, 1.97, -.33], [-.11, 2.1, -.33], [-.085, 2.27, -.33], [0, 2.38, -.33]], .022)]
    return ("Mass: braced plank platform on four legs, two uprights and a top beam with knee braces, four-tread stair. Added: empty rope loop with knot, iron straps, pegs.",
            [W(deck+frame+stair), M(iron), R_(rp)])


def pillory():
    wood = [grp("sides", [hewn("post", [.82, .95, 0], .17, 1.72), box("cap", [.82, 1.82, 0], [.2, .06, .2], OAK_L, round=.3),
                          hewn("foot", [.82, .08, 0], .16, 1.02, axis="z", crack=False),
                          grp("braces", [grp("turn", [beam("b", [.04, .6, 0], [.42, .12, 0], .1, .1), peg("peg", [.09, .55, .06])], rotate=[0, -90, 0])], at=[.82, 0, 0], mirror="z")], mirror="x"),
            hewn("sill", [0, .09, 0], .13, 1.5, axis="x")]
    # board: two planks meeting at the hole centres, proud of the posts on both faces
    holes = grp("holes", [cyl("neck", [0, 1.34, 0], .125, .6, OAK_D, axis="z"), cyl("wrist", [.46, 1.34, 0], .07, .6, OAK_D, axis="z", mirror="x")], mode="sub")
    board = grp("board", [box("lower", [0, 1.19, 0], [1.98, .29, .23], PLANK, round=.06), box("upper", [0, 1.491, .0], [1.98, .29, .23], OAK_L, round=.06),
                          box("grain", [-.55, 1.56, .115], [.5, .012, .03], OAK_D, mode="sub"), box("grain2", [.5, 1.1, .115], [.42, .012, .03], OAK_D, mode="sub"),
                          box("grain3", [.3, 1.55, -.115], [.6, .012, .03], OAK_D, mode="sub"),
                          box("chip", [-.99, 1.64, .11], [.12, .07, .1], OAK_D, mode="sub", rotate=[0, 0, 35]), holes])
    wood.append(board)
    iron = [grp("post_bands", [box("band", [.82, y, .0], [.19, .06, .25], IRON, round=.08) for y in (1.11, 1.57)], mirror="x"),
            grp("nails", [ball("n", [.82, y, .128], .04, IRON_L) for y in (1.11, 1.57)], mirror="x"),
            box("hinge_a", [-.98, 1.27, 0], [.06, .12, .26], IRON, round=.1), box("hinge_b", [-.98, 1.41, 0], [.06, .12, .26], IRON_L, round=.1),
            cyl("hinge_pin", [-1.0, 1.34, .13], .03, .3, IRON, round=.3),
            box("hasp", [.3, 1.36, .122], [.07, .2, .02], IRON, round=.1), torus("staple", [.3, 1.27, .14], .025, .009, IRON_L, "x"),
            box("padlock", [.3, 1.17, .15], [.1, .09, .045], IRON_L, round=.35), torus("shackle", [.3, 1.235, .15], .032, .01, IRON, "z")]
    return ("Mass: two chamfered posts on sledge feet with braces both sides and a sill, a two-plank board with one large and two small holes. Added: end hinge, hasp and padlock, post bands.",
            [W(wood), M(iron)])


def gibbet_cage():
    cx, R = -.38, .42; y0, y1 = .62, 1.88
    wood = [hewn("post", [.75, 1.55, 0], .2, 3.1), box("cap", [.75, 3.12, 0], [.23, .06, .23], OAK_L, round=.3),
            hewn("arm", [.17, 2.86, 0], .16, 1.46, axis="x"), beam("knee", [.7, 2.3, 0], [.18, 2.82, 0], .11, .1),
            hewn("foot_x", [.75, .08, 0], .15, .9, axis="x", crack=False), hewn("foot_z", [.75, .081, 0], .15, .9, axis="z", crack=False),
            grp("feet_x", [beam("b", [.42, .14, 0], [.69, .55, 0], .09, .09), beam("c", [1.08, .14, 0], [.81, .55, 0], .09, .09)]),
            grp("feet_z", [grp("turn", [beam("b", [.04, .55, 0], [.36, .12, 0], .09, .09)], rotate=[0, -90, 0])], at=[.75, 0, 0], mirror="z")]
    cage = [grp("verticals", [box("bar", [0, 0, 0], [.022, y1-y0, .055], IRON, round=.1)], at=[cx, (y0+y1)/2, 0], repeat=rad(10, R, "y"))]
    for i, y in enumerate([y0+.03, .93, 1.25, 1.57, y1]):
        cage.append(ring(f"hoop{i}", y-.03, y+.03, R+.024, R-.012, IRON_L if i in (0, 4) else IRON, at=[cx, 0, 0]))
    for i in range(5):
        cage.append(grp(f"dome{i}", [arc("m", 0, 0, R, .022, 0, 180, .055, IRON)], at=[cx, y1, 0], rotate=[0, 36*i, 0]))
    cage += [ring("dome_hoop", y1+.26, y1+.31, R*.8+.02, R*.8-.03, IRON, at=[cx, 0, 0]), cyl("crown", [cx, y1+R, 0], .1, .05, IRON_L, round=.3),
             torus("eye", [cx, y1+R+.07, 0], .05, .017, IRON, "z"),
             grp("floor", [cyl("plate", [0, 0, 0], R, .035, IRON), box("slot", [0, 0, 0], [.07, .1, .6], JOINT, mode="sub", repeat=lin(nx=5, sx=.14))], at=[cx, y0+.01, 0]),
             grp("rivets", [ball("r", [0, 0, 0], .03, IRON_L)], at=[cx, .93, 0], repeat=rad(10, R+.028, "y")),
             grp("rivets_hi", [ball("r", [0, 0, 0], .03, IRON_L)], at=[cx, 1.57, 0], repeat=rad(10, R+.028, "y"))]
    # door: two heavier jambs on the front, knuckle hinges one side, hasp and padlock the other
    for sx, n in ((-.17, "hinge"), (.17, "latch")):
        z = math.sqrt(R*R-sx*sx)+.022
        cage.append(box(f"jamb_{n}", [cx+sx, 1.25, z], [.045, .68, .035], IRON_L, round=.1))
        if n == "hinge": cage.append(cyl("knuckle", [cx+sx-.02, 1.25, z+.012], .028, .09, IRON, round=.3, repeat=lin(ny=2, sy=.5)))
        else: cage += [box("hasp", [cx+sx, 1.25, z+.02], [.11, .045, .03], IRON, round=.2), box("padlock", [cx+sx+.01, 1.14, z+.035], [.085, .08, .045], BRASS, round=.35),
                       torus("shackle", [cx+sx+.01, 1.195, z+.033], .028, .009, IRON, "z")]
    top = 2.79; ch, ln = chain("Chain", [cx, top, 0], top-(y1+R+.1), link=.1)
    iron = cage+[ch, torus("arm_loop", [cx, 2.86, 0], .105, .022, IRON, "x"),
                 box("strap", [.75, 2.86, 0], [.23, .2, .23], IRON, round=.08), grp("nails", [ball("n", [.75, y, .118], .035, IRON_L) for y in (2.81, 2.91)]),
                 ring("collar", .66, .74, .15, .09, IRON, at=[.75, 0, 0])]
    return ("Mass: chamfered post with cross feet and knee brace, arm, kit chain, empty round-topped cage of ten flat straps (radial repeat) and hoops. Added: door jambs, hinges, padlock, rivets.",
            [W(wood), M(iron)])


def cage_square():
    a, H = .62, 1.62   # half width, bar height
    bars = [grp("front_back", [box("bar", [0, H/2+.06, a], [.045, H, .018], IRON, repeat=lin(nx=8, sx=.14)),
                               *[box(f"band{i}", [0, y, a+.012], [2*a+.04, .055, .022], IRON_L, round=.1) for i, y in enumerate((.45, .87, 1.29))]], mirror="z"),
            grp("sides", [box("bar", [a, H/2+.06, 0], [.018, H, .045], IRON, repeat=lin(nz=8, sz=.14)),
                          *[box(f"band{i}", [a+.012, y, 0], [.022, .055, 2*a+.04], IRON_L, round=.1) for i, y in enumerate((.45, .87, 1.29))]], mirror="x"),
            grp("corners", [box("post", [a, .85, a], [.075, 1.7, .075], IRON, round=.15),
                            grp("rivets", [ball("r", [a, 0, a+.042], .032, IRON_L), ball("s", [a+.042, 0, a], .032, IRON_L)], at=[0, .87, 0], repeat=lin(ny=3, sy=.42))], mirror="xz")]
    frame = []
    for y, n in ((.05, "base"), (1.68, "top")):
        frame.append(grp(n, [box("fb", [0, y, a], [2*a+.1, .09, .08], IRON, round=.1, mirror="z"), box("lr", [a, y, 0], [.08, .088, 2*a+.1], IRON, round=.1, mirror="x")]))
    frame += [box("floor", [0, .045, 0], [2*a, .04, 2*a], IRON, round=.05), box("floor_gap", [0, .06, 0], [.014, .04, 2*a-.1], JOINT, mode="sub", repeat=lin(nx=6, sx=.18)),
              box("roof_x", [0, 1.69, 0], [2*a, .018, .05], IRON_L, repeat=lin(nz=6, sz=.18)), box("roof_z", [0, 1.705, 0], [.05, .018, 2*a], IRON, repeat=lin(nx=6, sx=.18))]
    z = a+.045
    door = [grp("door", [box("o", [0, .79, z], [.56, 1.36, .035], IRON_L, round=.05), box("i", [0, .79, z], [.45, 1.25, .1], IRON_L, mode="sub")]),
            box("door_mid", [0, .87, z], [.5, .065, .036], IRON_L, round=.1),
            grp("hinges", [cyl("knuckle", [-.3, 0, z+.01], .032, .14, IRON, round=.3), box("leaf", [-.22, 0, z+.022], [.15, .065, .018], IRON, round=.2),
                           ball("rivet", [-.19, 0, z+.033], .03, IRON_L)], at=[0, .83, 0], repeat=lin(ny=2, sy=.92)),
            box("hasp", [.28, .87, z+.028], [.17, .06, .024], IRON, round=.15), torus("staple", [.31, .85, z+.045], .025, .009, IRON_L, "x"),
            box("padlock", [.31, .75, z+.052], [.11, .1, .05], BRASS, round=.3), torus("shackle", [.31, .82, z+.05], .036, .011, IRON_L, "z"),
            box("keyhole", [.31, .745, z+.085], [.016, .045, .03], JOINT, mode="sub")]
    chains = []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        _, ln = chain("c", [0, 0, 0], .42, link=.095)
        chains += [chain(f"chain{i}", [sx*a, 1.74+ln, sz*a], .42, link=.095)[0], torus(f"eye{i}", [sx*a, 1.74, sz*a], .038, .015, IRON_L, "z")]
    return ("Mass: square cage of flat bars (one face repeated and mirrored), angle corners, base and top frames, open bar roof. Added: framed door with two hinges and a brass padlock, four short kit chains, rivets. Empty.",
            [M(bars+frame+door+chains)])


def rack_stretching():
    top = .76
    wood = [grp("legs", [hewn("leg", [.86, .36, .36], .12, .72), beam("lo", [.0, .25, .36], [.86, .25, .36], .09, .07), peg("peg", [.86, .25, .425])], mirror="z"),
            grp("legs_l", [hewn("leg", [-.86, .72, .48], .13, 1.44), box("cap", [-.86, 1.46, .48], [.15, .05, .15], OAK_L, round=.3),
                           beam("lo", [-.86, .25, .36], [.02, .25, .36], .09, .07), peg("peg", [-.86, .25, .55])], mirror="z"),
            box("end_stretcher_l", [-.86, .25, 0], [.07, .09, .94], OAK, round=.1), box("end_stretcher_r", [.86, .25, 0], [.07, .09, .72], OAK, round=.1),
            grp("aprons", [hewn("a", [.02, top-.11, .39], .1, 1.9, axis="x", crack=False)], mirror="z")]
    for i, (z, c, x1) in enumerate(((-.3, PLANK, 1.03), (-.1, OAK_L, .99), (.1, PLANK, 1.05), (.3, OAK_L, 1.01))):
        wood.append(box(f"plank{i}", [(x1-.8)/2, top-.035, z], [x1+.8, .075, .19], c, round=.08))
    wood += [box("knot_crack", [.2, top, .1], [.42, .02, .01], OAK_D, mode="sub"), box("end_crack", [.98, top, -.3], [.2, .02, .01], OAK_D, mode="sub"),
             grp("end_beams", [hewn("e", [.96, top-.09, 0], .11, .9, axis="z", crack=False)]),
             cyl("roller", [-.86, 1.22, 0], .095, 1.12, OAK_L, axis="z", round=.05),
             grp("roller_end", [cyl("collar", [-.86, 1.22, .6], .065, .1, OAK, axis="z", round=.2),
                                box("handle", [0, 0, 0], [.038, .46, .038], OAK_L, round=.4, rotate=[0, 0, 20]),
                                box("handle2", [0, 0, 0], [.46, .038, .034], OAK_L, round=.4, rotate=[0, 0, 20])], at=[0, 0, 0])]
    for k in wood[-1]["children"][1:]: k["at"] = [-.86, 1.22, .625]
    ratchet = grp("ratchet", [cyl("disc", [0, 0, 0], .13, .045, IRON, axis="z"),
                              grp("notches", [box("n", [0, 0, 0], [.045, .045, .2], JOINT)], repeat=rad(10, .135, "z"), mode="sub")], at=[-.86, 1.22, -.585])
    iron = [ratchet, beam("pawl", [-.86, 1.38, -.585], [-.74, 1.32, -.585], .04, .045, IRON_L), ball("pawl_pin", [-.86, 1.385, -.57], .05, IRON_L),
            grp("leg_straps", [box("s", [-.86, 1.22, .48], [.145, .08, .145], IRON, round=.1)], mirror="z"),
            grp("corner_nails", [ball("n", [.96, top-.09, .455], .035, IRON_L)], mirror="z")]
    for i, x in enumerate((-.3, .66)):
        iron += [box(f"buckle{i}", [x, top+.035, .2], [.14, .025, .12], IRON_L, round=.15), box(f"buckle_hole{i}", [x, top+.04, .2], [.085, .05, .07], JOINT, mode="sub"),
                 box(f"tongue{i}", [x, top+.04, .2], [.13, .016, .016], IRON, round=.3)]
    leather = [grp(f"strap{i}", [box("over", [0, top+.012, 0], [.1, .025, .82], LEATHER, round=.2),
                                 box("down", [0, top-.075, .405], [.1, .19, .025], LEATHER, round=.2, mirror="z"),
                                 box("hole", [0, top+.025, -.08], [.025, .02, .025], LEATHER_D, mode="sub", repeat=lin(nz=4, sz=.07))], at=[x, 0, 0]) for i, x in enumerate((-.3, .66))]
    rp = [grp("wraps", [torus("t", [0, 0, 0], .1, .019, ROPE, "z")], at=[-.86, 1.22, .22], repeat=lin(nz=4, sz=.04)),
          grp("wraps2", [torus("t", [0, 0, 0], .1, .019, ROPE, "z")], at=[-.86, 1.22, -.22], repeat=lin(nz=4, sz=.04))]
    for i, z in enumerate((.22, -.22)):
        rp += [twist(f"line{i}", [-.83, 1.31, z], [-.32, top+.045, z], .02), torus(f"loop{i}", [-.27, top+.03, z], .05, .018, ROPE, "y")]
    return ("Mass: heavy plank table on four chamfered legs with stretchers, two tall legs carrying a windlass roller. Added: handles, notched ratchet and pawl, rope wraps and lines, two leather straps with buckles. Empty.",
            [W(wood), M(iron), L("Leather", leather, .7), R_(rp)])


def chopping_block():
    Rr, h = .33, .6; r = random.Random(7)
    stump = [lathe("trunk", [0, h/2, 0], [[Rr+.07, -h/2], [Rr+.015, -h/2+.1], [Rr-.01, -.03], [Rr, h/2]], OAK_D)]
    for i in range(17):
        a = 2*math.pi*(i+r.uniform(-.25, .25))/17; t = r.uniform(.035, .055); c, s = math.cos(a), math.sin(a)
        stump.append(pole(f"bark{i}", [(Rr+.022)*c, .03, (Rr+.022)*s], [(Rr-.03)*c, h-r.uniform(.01, .09), (Rr-.03)*s], t*.75, OAK, blend=.035))
    for i, a in enumerate((20, 100, 165, 250, 320)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        stump.append({"name": f"root{i}", "points": [[.24*c, .3, .24*s, .09], [.31*c, .13, .31*s, .1], [.39*c, .03, .39*s, .075], [.45*c, -.02, .45*s, .055]], "color": OAK, "blend": .06})
    stump += [box("floor_cut", [0, -.2, 0], [1.4, .4, 1.4], OAK_D, mode="sub"), box("saw_top", [0, h+.2, 0], [1.2, .4, 1.2], PLANK, mode="sub")]
    top = [cyl("heart", [0, h-.01, 0], Rr-.035, .045, PLANK, round=.05)]
    top += [grp(f"ring{i}", [cyl("o", [0, h, 0], q, .2, OAK_L), cyl("i", [0, h, 0], q-.008, .3, OAK_L, mode="sub")], at=[.02*(2-i), 0, .012*i], mode="seam", blend=.006) for i, q in enumerate((.07, .14, .215))]
    cuts = [box(f"cut{i}", [x, h+.012, z], [l, .03, .011], OAK_D, mode="sub", rotate=[0, a, 0]) for i, (x, z, l, a) in enumerate(((-.12, .12, .2, 25), (-.06, -.14, .17, -40), (-.2, -.03, .13, 70), (.1, .17, .15, -15)))]
    cuts += [box("split", [-.31, h-.08, .1], [.2, .34, .022], "#2e2118", mode="sub", rotate=[0, 18, 7]), box("split2", [.12, h-.05, -.31], [.018, .28, .2], "#2e2118", mode="sub", rotate=[-6, 20, 0])]
    # axe: blade bitten into the top, haft rising toward +x
    head = grp("head", [box("eye", [0, .1, 0], [.11, .1, .062], IRON_L, round=.15), box("neck", [-.005, .02, 0], [.085, .1, .036], IRON, round=.05),
                        grp("bit", [cyl("disc", [0, .05, 0], .18, .036, IRON, axis="z"), box("clip", [-.01, -.085, 0], [.25, .13, .2], IRON, mode="intersect")])],
               at=[.04, h+.11, 0], rotate=[0, 0, 24])
    haft = {"name": "haft", "points": [[-.035, .775, 0, .028], [.15, .865, 0, .025], [.34, .935, 0, .024], [.52, 1.035, 0, .027], [.62, 1.115, 0, .034]], "color": "#8a5a36", "blend": 0}
    chips = [box(f"chip{i}", [x, .018, z], [.11, .036, .06], PLANK, rotate=[0, a, t], round=.1) for i, (x, z, a, t) in enumerate(((.27, .31, 30, 8), (.37, .18, -50, -6), (-.04, .39, 10, 5), (.14, .39, 65, 4)))]
    iron = [head]
    return ("Mass: one flared stump with bark ribs and roots, sawn top with growth-ring seams, axe cuts and two splits. Added: splitting axe bitten into the top (as the reference), a few chips against the roots.",
            [W(stump+top+cuts+[haft]+chips), M(iron)])


ALL = [(watchtower_wood, "architecture/buildings"), (palisade_spikes, "architecture/fences"), (gallows, "props/dungeon"), (pillory, "props/dungeon"),
       (gibbet_cage, "props/dungeon"), (cage_square, "props/dungeon"), (rack_stretching, "props/dungeon"), (chopping_block, "props/workshop")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, layers = f()
        p = ROOT/"fantasy"/cat/f.__name__/"candidates"/("c02.json" if f.__name__ in ("chopping_block", "cauldron_legs") else "c01.json")
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__)
