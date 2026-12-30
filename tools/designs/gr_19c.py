"""Grow sheet 19, rows 5 and 6: table games and arcade things."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

RED, GREEN, BLUE, YELLOW, WHITE, BLACK = "#c8463c", "#4f9a55", "#3f6fb4", "#e6bd3c", "#f1ede2", "#2a2a2c"


def star(n, at, r, c, t=.002, flat=True, **k):
    """Five-pointed star: five thin kites round the middle."""
    kids = [poly(f"p{i}", [(0, -r*.38), (r*.36, 0), (0, r), (-r*.36, 0)], -t/2, t/2, c, rotate=[0, 0, 72*i]) for i in range(5)]
    g = grp(n, kids)
    return grp(n, [g], at=list(at), rotate=[-90, 0, 0] if flat else [0, 0, 0], **k)


@piece("board_game")
def board_game():
    # board .46 m square, 1.4 cm thick; meeples 5 cm, four card piles
    base = [bx("board", -.23, .23, 0, .012, -.23, .23, "#4a453f", round=.002)]
    face = [bx("field", -.218, .218, .006, .0145, -.218, .218, "#e8d6a8")]
    pts = [(-.18, .175), (-.08, .175), (-.07, .075), (-.175, .055), (-.17, -.055), (-.06, -.05), (-.05, -.165), (.06, -.17), (.055, -.04), (.03, .06), (.07, .165), (.175, .16), (.17, .04), (.12, -.04), (.17, -.165)]
    cols = [RED, YELLOW, GREEN, BLUE]
    tiles, i, carry = [], 0, 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); d = carry
        while d < L:
            t = d/L; x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            tiles.append(cyl(f"t{i}", [x, .0148+.0001*(i % 2), z], .0175, .003, cols[i % 4], round=.15)); i += 1; d += .030
        carry = d-L
    tiles += [star("start", [-.16, .0165, .13], .022, "#d9792f"), star("goal", [.12, .0165, -.11], .026, "#8a5cae")]
    cards, faces = [], []
    for j, (x, z, c, turn) in enumerate([(-.30, .12, RED, 8), (-.30, -.09, GREEN, -6), (.30, -.12, YELLOW, 5), (.30, .09, BLUE, -9)]):
        cards.append(grp(f"pile{j}", [bx("stack", -.04, .04, 0, .018, -.056, .056, WHITE, round=.004), grp("cuts", [bx("c", -.05, .05, .0055, .0067, -.07, .07, WHITE)], mode="sub"),
                                     bx("back", -.033, .033, .015, .0195, -.049, .049, c, round=.001), bx("mid", -.019, .019, .018, .0212, -.031, .031, WHITE, round=.001)], at=[x+(.045 if x < 0 else -.045), 0, z], rotate=[0, turn, 0]))
    men = []
    for j, c in enumerate([YELLOW, RED, GREEN, BLUE]):
        x, z = -.045+j*.052, .205-.006*(j % 2)
        men.append(grp(f"man{j}", [poly("body", [(-.019, 0), (-.005, 0), (0, .006), (.005, 0), (.019, 0), (.008, .032), (-.008, .032)][:2]+[(.019, .0), (.008, .034), (-.008, .034)][1:], -.007, .007, c) if False else lathe("body", [0, .012, 0], [[.015, 0], [.016, .006], [.008, .03], [.006, .036]], c),
                                   rod("arms", [-.018, .022, 0], [.018, .022, 0], .006, c, round_=1, blend=.006), ball("head", [0, .044, 0], .019, c, blend=.002)], at=[x, 0, z]))
    return "Race board game 46 cm: winding coloured track, four card piles, four playing figures", [layer("Cardboard", "cardboard", base), layer("Paper", "paper", face), layer("Paper_cards", "paper", cards), layer("Plastic", "plastic", tiles+men)], {"mount": "surface"}


@piece("letter_tile_game")
def letter_tile_game():
    # wooden rack 19 cm with seven blank tiles leaning back
    W, T = "#d2a971", "#ecd2a0"
    rack = [bx("rack", -.095, .095, 0, .020, -.019, .019, W, round=.0012), bx("groove", -.11, .11, .007, .04, -.008, .009, W, mode="sub"),
            bx("back", -.095, .095, .016, .027, -.019, -.0095, W, round=.0012)]
    tiles = [grp(f"tile{i}", [bx("t", -.0108, .0108, 0, .026, 0, .0055, T, round=.0012)], at=[-.072+i*.024, .0068, .0012], rotate=[-17, 0, 0]) for i in range(7)]
    return "Letter tile game: wooden rack holding seven blank tiles", [layer("Wood", "lumber", rack), layer("Wood_tiles", "lumber", tiles)], {"mount": "surface"}


@piece("backgammon")
def backgammon():
    # open case: each half .40 x .27, 4 cm deep; lid stands at the hinge
    W, IN, DK, LT = "#8f4e2c", "#dcb47c", "#6e341f", "#efe0bd"
    def half(z0, z1):   # tray with its floor, open upward
        return [bx("case", -.20, .20, 0, .042, z0, z1, W, round=.004), bx("well", -.184, .184, .012, .08, z0+.016, z1-.016, W, mode="sub")]
    def points(z0, z1, top):
        out = []
        for i in range(6):
            x = -.150+i*.060; c = DK if i % 2 == 0 else "#b4673a"
            out.append(grp(f"a{i}", [poly("tri", [(-.023, 0), (.023, 0), (.002, .098), (-.002, .098)], -top, -.006, c)], at=[x, 0, z0], rotate=[90, 0, 0]))
            c = "#b4673a" if i % 2 == 0 else DK
            out.append(grp(f"b{i}", [poly("tri", [(-.023, 0), (.023, 0), (.002, .098), (-.002, .098)], .006, top, c)], at=[x, 0, z1], rotate=[-90, 0, 0]))
        return out
    base = half(-.135, .135); floor = [bx("floor", -.186, .186, .006, .0135, -.121, .121, IN)]
    inl = points(-.120, .120, .0155)
    def lidg(n, kids): return grp(n, kids, at=[0, .044, -.135], rotate=[-103, 0, 0])
    lid = [lidg("lidcase", [bx("case", -.20, .20, -.002, .036, 0, .27, W, round=.004), bx("well", -.184, .184, -.05, .024, .016, .254, W, mode="sub"), bx("panel", -.172, .172, .034, .0395, .028, .242, "#a7623a", round=.002)])]
    lfloor = [lidg("lidfloor", [bx("floor", -.186, .186, .0225, .030, .014, .256, IN)])]
    linl = [lidg("lidinl", [grp(f"a{i}", [poly("tri", [(-.023, 0), (.023, 0), (.002, .098), (-.002, .098)], .0, .006, DK if i % 2 == 0 else "#b4673a")], at=[-.150+i*.060, .0205+.006, .015], rotate=[90, 0, 0]) for i in range(6)]
                           + [grp(f"b{i}", [poly("tri", [(-.023, 0), (.023, 0), (.002, .098), (-.002, .098)], -.006, 0, "#b4673a" if i % 2 == 0 else DK)], at=[-.150+i*.060, .0205+.006, .255], rotate=[-90, 0, 0]) for i in range(6)])]
    def chip(n, x, z, c, y=.0185): return grp(n, [cyl("c", [0, 0, 0], .017, .010, c, round=.25), torus("r", [0, .005, 0], .009, .0018, c)], at=[x, y, z])
    light = [chip(f"l{i}", -.150, .102-i*.034, LT) for i in range(4)] + [chip(f"m{i}", -.09+i*0, .102-i*.034, LT) for i in range(2)]
    dark = [chip(f"d{i}", .150, .102-i*.034, "#4a2618") for i in range(3)] + [chip(f"e{i}", .09, -.102+i*.034, "#4a2618") for i in range(4)] + [chip("e9", .15, .102, "#4a2618", .028)]
    brass = [cyl(f"hinge{s}", [s*.11, .042, -.137], .005, .045, "#c59a45", axis="x") for s in (-1, 1)] + [bx("latch", -.018, .018, .016, .032, .132, .139, "#c59a45", round=.002)] + [bx("c", .14, .165, .016, .032, .132, .138, "#c59a45", round=.002, mirror="x")]
    return "Backgammon: open wooden case with long points and round pieces", [layer("Wood", "lumber", base, finish="varnished"), layer("Wood_board", "lumber", floor+inl), layer("Wood_lid", "lumber", lid+lfloor+linl), layer("Wood_men", "lumber", light+dark), layer("Brass", "brass", brass)], {"mount": "surface", "parts": {"lid": part(["Wood_lid"], "hinge", [0, .043, -.137], [1, 0, 0])}}


@piece("chess_set")
def chess_set():
    # board .46 m, squares 4.8 cm; king 10 cm
    s, top = .048, .040
    W, DK, LT = "#8a5232", "#6d4026", "#e9cf9c"
    board = [bx("frame", -.23, .23, 0, top, -.23, .23, W, round=.004), grp("groove", [bx("o", -.205, .205, .018, .022, -.25, .25, W), bx("i", -.222, .222, 0, .05, -.3, .3, W, mode="sub")], mode="sub") if False else bx("recess", -4*s, 4*s, top-.004, .1, -4*s, 4*s, W, mode="sub")]
    light = [bx("field", -4*s, 4*s, top-.008, top-.001, -4*s, 4*s, LT)]
    dark = [bx(f"sq{i}", -s/2, s/2, top-.006, top, -s/2, s/2, "#8f5a36") for i in range(0)]
    for k, (ox, oz) in enumerate([(-3.5, -3.5), (-2.5, -2.5)]):
        dark.append(grp(f"set{k}", [box("sq", [0, 0, 0], [s, .006, s], "#8f5a36", repeat=lin(4, 1, 4, 2*s, 0, 2*s))], at=[(ox+3)*s, top-.0027, (oz+3)*s]))
    def army(side, c, tag):
        xb, xp = side*3.5*s, side*2.5*s
        def piece_(n, prof, z, extra=(), mirror=True):
            return grp(n, [lathe("b", [0, 0, 0], prof, c), *extra], at=[xb, top-.001, z], **({"mirror": "z"} if mirror else {}))
        base = lambda r: [[r, 0], [r, .006], [r*.82, .009], [r*.8, .013]]
        pawn = grp("pawns", [grp("p", [lathe("b", [0, 0, 0], base(.015)+[[.0065, .026], [.0062, .032], [.011, .034], [.005, .037]], c), ball("h", [0, .044, 0], .019, c)], repeat=lin(1, 1, 8, 0, 0, s))], at=[xp, top-.001, 0])
        rook = piece_("rook", base(.018)+[[.0115, .02], [.0105, .040], [.016, .044], [.016, .058]], 3.5*s, [cyl("in", [0, .058, 0], .009, .012, c, mode="sub"), bx("n1", -.003, .003, .052, .07, -.03, .03, c, mode="sub"), bx("n2", -.03, .03, .052, .07, -.003, .003, c, mode="sub")])
        horse = grp("head", [poly("neck", [(-.012, .016), (.012, .016), (.013, .045), (.008, .060), (-.004, .064), (-.007, .040)], -.0075, .0075, c),
                             poly("muzzle", [(-.019, .038), (-.003, .036), (.006, .058), (-.004, .064), (-.017, .048)], -.0068, .0068, c)])
        knight = grp("knight", [lathe("b", [0, 0, 0], base(.018)+[[.010, .019]], c), horse if side > 0 else grp("h2", [horse], rotate=[0, 180, 0]), poly("ear", [(-.002, .058), (.009, .056), (.006, .072)], -.0055, .0055, c)], at=[xb, top-.001, 2.5*s], mirror="z")
        bishop = piece_("bishop", base(.018)+[[.0075, .034], [.007, .042], [.013, .045], [.007, .048], [.0115, .058], [.008, .068], [.002, .074]], 1.5*s, [ball("tip", [0, .076, 0], .008, c)])
        queen = piece_("queen", base(.020)+[[.008, .040], [.0075, .056], [.015, .060], [.0085, .064], [.012, .076], [.015, .082], [.007, .083], [.003, .088]], .5*s, [ball("tip", [0, .089, 0], .010, c)], mirror=False)
        king = grp("king", [lathe("b", [0, 0, 0], base(.021)+[[.009, .042], [.008, .060], [.016, .064], [.009, .068], [.013, .083], [.004, .086]], c), bx("cv", -.0028, .0028, .083, .104, -.0028, .0028, c), bx("ch", -.0028, .0028, .093, .0985, -.0085, .0085, c)], at=[xb, top-.001, -.5*s])
        return [pawn, rook, knight, bishop, queen, king]
    return "Chess set: framed wooden board with both armies standing", [layer("Wood", "lumber", board, finish="varnished"), layer("Wood_light", "lumber", light), layer("Wood_dark", "lumber", dark),
                                                                       layer("Wood_men_dark", "lumber", army(-1, "#54301f", "d"), finish="varnished"), layer("Wood_men_light", "lumber", army(1, "#e3c088", "l"), finish="varnished")], {"mount": "surface"}


@piece("go_fish_cards")
def go_fish_cards():
    # deck 9 x 6.4 cm, 2.6 cm high; the top card shows a fish
    B = "#3f7fb8"
    deck = [bx("stack", -.045, .045, 0, .024, -.032, .032, WHITE, round=.004), grp("cuts", [bx("c", -.06, .06, .0038, .0047, -.05, .05, "#c9c4b8", repeat=lin(1, 1, 1))], mode="sub") if False else
            grp("cuts", [bx(f"c{i}", -.06, .06, y, y+.0009, -.05, .05, "#c9c4b8") for i, y in enumerate((.0048, .0096, .0144, .019))] + [bx("keep", -.0442, .0442, -.01, .1, -.0312, .0312, "#c9c4b8", mode="sub")], mode="sub")]
    top = [bx("card", -.045, .045, .0232, .0250, -.032, .032, WHITE, round=.0006)]
    back = [bx("field", -.040, .040, .0240, .0258, -.027, .027, B), grp("lines", [bx("o", -.035, .035, .0250, .03, -.022, .022, B), bx("i", -.0335, .0335, .02, .04, -.0205, .0205, B, mode="sub")], mode="sub") if False else bx("slot", -.035, .035, .0250, .03, -.022, .022, B, mode="sub")]
    panel = [bx("panel", -.033, .033, .0240, .0261, -.020, .020, "#5796c9")]
    fish = [ball("body", [-.005, .0262, 0], [.032, .003, .019], "#f2a33c"), grp("tail", [poly("t", [(.007, 0), (.022, -.0095), (.022, .0095)], -.0012, .0012, "#f2a33c")], at=[0, .0262, 0], rotate=[-90, 0, 0]),
            ball("eye", [-.014, .0276, -.003], [.004, .0022, .004], BLACK), ball("b1", [-.026, .0262, -.008], [.005, .0022, .005], WHITE), ball("b2", [-.028, .0262, -.015], [.0035, .002, .0035], WHITE)]
    return "Go fish cards: a squared deck, the top card with a fish", [layer("Cardboard", "cardboard", deck+top), layer("Paper", "paper", back+panel+fish, finish="printed")], {"mount": "surface"}


@piece("wooden_block_tower_game")
def wooden_block_tower_game():
    # blocks 7.5 x 2.5 x 1.5 cm, 18 courses = 27 cm; some pulled out, two lie at its foot
    C = ["#e0b882", "#d3a66d", "#e8c795"]
    gone = {(2, 1), (4, 0), (6, 1), (8, 2), (9, 1), (11, 0), (12, 1), (14, 2), (17, 1)}
    blocks = []
    for L in range(18):
        for i in range(3):
            if (L, i) in gone: continue
            off = (i-1)*.0251; push = .006 if (L, i) in ((5, 2), (10, 0), (15, 1)) else 0
            sx, sz = (.0249, .075) if L % 2 == 0 else (.075, .0249)
            x, z = (off, push) if L % 2 == 0 else (push, off)
            blocks.append(box(f"b{L}_{i}", [x, .015*L+.0075, z], [sx, .0151, sz], ("#e8c590" if L % 2 == 0 else "#cf9f66"), round=.0017))
    loose = [grp("l1", [box("b", [0, .0075, 0], [.025, .015, .075], C[1], round=.0012)], at=[.052, 0, .028], rotate=[0, 28, 0]),
             grp("l2", [box("b", [0, .0075, 0], [.025, .015, .075], C[0], round=.0012)], at=[.075, 0, .004], rotate=[0, -20, 0])]
    return "Tower of wooden blocks, several pulled out, two lying at its foot", [layer("Wood", "lumber", blocks+loose)], {"mount": "surface"}


@piece("bingo_card")
def bingo_card():
    # card 15 x 19 cm, lies flat, header at the back
    INK = "#4b4a4c"
    card = [bx("card", -.075, .075, 0, .004, -.095, .095, "#f3eedd", round=.002)]
    lines = [box("h", [0, .0038, .0225], [.130+.002, .002, .002], INK, repeat=lin(1, 1, 6, 0, 0, .026)), box("v", [0, .0038, .0225], [.002, .002, .132], INK, repeat=lin(6, 1, 1, .026, 0, 0))]
    lines += [bx("t", -.066, .066, .0028, .0048, -.0855, -.0835, INK), bx("s", -.066, -.064, .0028, .0048, -.0845, -.042, INK), bx("s2", .064, .066, .0028, .0048, -.0845, -.042, INK)]
    cols = [RED, YELLOW, GREEN, BLUE, "#8a5cae"]
    marks = [bx(f"head{i}", -.0625+i*.026, -.0395+i*.026, .002, .0050, -.079, -.048, c, round=.001) for i, c in enumerate(cols)]
    marks += [star(f"st{i}", [-.051+i*.026, .0054, -.0635], .0095, WHITE, t=.0016) for i in range(5)]
    for k, (i, j) in enumerate([(0, 0), (3, 0), (1, 1), (4, 2), (0, 3), (3, 3), (2, 4), (1, 4)]):
        marks.append(cyl(f"d{k}", [-.052+i*.026, .0042, -.0305+j*.026+.001], .009, .002, cols[(i+j) % 5], round=.2))
    marks.append(star("free", [0, .0046, .0225], .011, "#d9792f"))
    return "Bingo card: coloured header fields with stars, a five by five grid, a few dabbed dots", [layer("Cardboard", "cardboard", card), layer("Paper", "paper", lines+marks, finish="printed")], {"mount": "surface"}


@piece("tic_tac_toe")
def tic_tac_toe():
    # wooden board 25 cm with grooves, rings and crosses
    B, P_ = "#e5c696", "#a86c3f"
    board = [bx("board", -.125, .125, 0, .022, -.125, .125, B, round=.006)]
    lines = [bx("gx", -.111, .111, .018, .0226, -.041, -.036, "#9a6b42", mirror="z"), bx("gz", -.041, -.036, .018, .0229, -.111, .111, "#9a6b42", mirror="x")]
    g = .077
    men = [torus(f"o{i}", [x, .0275, z], .022, .0065, P_) for i, (x, z) in enumerate([(-g, -g), (0, 0), (g, g)])]
    for i, (x, z) in enumerate([(g, -g), (-g, 0), (0, g)][:3]):
        x, z = [(g, -g), (-g, .0), (-g, g)][i]
        men.append(grp(f"x{i}", [box("a", [0, 0, 0], [.064, .012, .014], P_, round=.003), box("b", [0, .0002, 0], [.014, .012, .064], P_, round=.003)], at=[x, .027, z], rotate=[0, 45, 0]))
    return "Tic tac toe: grooved wooden board with three rings and three crosses", [layer("Wood", "lumber", board), layer("Wood_lines", "lumber", lines), layer("Wood_men", "lumber", men)], {"mount": "surface"}


@piece("foosball_table")
def foosball_table():
    # table-top size .72 x .40, 25 cm high on short legs; 8 rods
    W, DK, G = "#b9793f", "#2f2d2c", "#3d8a55"
    body = [bx("cab", -.36, .36, .09, .20, -.19, .19, W, round=.008), bx("well", -.335, .335, .112, .3, -.165, .165, W, mode="sub"),
            box("grip", [.36, .15, 0], [.05, .035, .11], W, round=.012, mode="sub", mirror="x")]
    trim = [bx("cap", -.364, .364, .196, .208, .163, .194, DK, round=.003, mirror="z"), bx("end", .333, .364, .196, .208, -.17, .17, DK, round=.003, mirror="x")]
    trim += [grp("leg", [box("l", [0, .052, 0], [.04, .105, .04], DK, round=.006), cyl("f", [0, .007, 0], .025, .014, DK, round=.2)], at=[.325, 0, .155], mirror="xz")]
    field = [bx("field", -.337, .337, .105, .118, -.167, .167, G)]
    lines = [bx("mid", -.002, .002, .116, .1195, -.165, .165, WHITE), torus("circle", [0, .1185, 0], .045, .002, WHITE), grp("boxes", [bx("o", .272, .336, .116, .1192, -.062, .062, WHITE), bx("i", .277, .35, .1, .13, -.057, .057, WHITE, mode="sub")], mirror="x")]
    lay = [layer("Wood", "lumber", body, hollow=True, finish="varnished"), layer("Plastic", "plastic", trim), layer("Felt", "felt", field+lines)]
    parts = {}
    # rods: x, men, side whose team it is (+1 front)
    rods = [(-.28, 1, 1), (-.20, 2, 1), (-.12, 3, -1), (-.04, 4, 1), (.04, 4, -1), (.12, 3, 1), (.20, 2, -1), (.28, 1, -1)]
    for k, (x, m, side) in enumerate(rods, 1):
        col = "#d8a04a" if side > 0 else "#4a78b8"; y = .178
        step = {1: 0, 2: .11, 3: .095, 4: .074}[m]
        steel = [rod("rod", [x, y, -.215*(1 if side < 0 else 1.0)], [x, y, .215], .0055, "#c9ccd0"), ]
        steel = [rod("rod", [x, y, -.205 if side > 0 else -.25], [x, y, .25 if side > 0 else .205], .0055, "#c9ccd0")]
        grip = cyl("grip", [x, y, side*.282], .0145, .095, DK, axis="z", round=.25)
        man = grp("man", [box("body", [0, -.012, 0], [.024, .038, .016], col, round=.004), ball("head", [0, .014, 0], .023, col), box("foot", [0, -.040, 0], [.027, .022, .014], col, round=.003)], at=[x, y, 0], **({} if m == 1 else {}))
        if m > 1: man = grp("men", [grp("one", man["children"], repeat=lin(1, 1, m, 0, 0, step))], at=[x, y, 0])
        lay += [layer(f"Steel_rod_{k}", "steel", steel), layer(f"Plastic_rod_{k}", "plastic", [grip, man])]
        parts[f"rod_{k}"] = part([f"Steel_rod_{k}", f"Plastic_rod_{k}"], "spin", [x, y, 0], [0, 0, 1])
    return "Table football, table-top size: green pitch, eight rods with peg players, side handles, four short legs", lay, {"mount": "surface", "parts": parts}


@piece("air_hockey_table")
def air_hockey_table():
    # table-top .80 x .44, 12 cm high
    W, DK = "#a8663a", "#2c2c2e"
    body = [bx("cab", -.40, .40, .022, .110, -.22, .22, W, round=.012), bx("well", -.375, .375, .094, .2, -.195, .195, W, mode="sub")]
    corner = [grp("corner", [box("c", [0, .066, 0], [.085, .098, .085], DK, round=.028)], at=[.366, 0, .186], mirror="xz"),
              grp("foot", [cyl("f", [0, .014, 0], .026, .028, DK, round=.2)], at=[.355, 0, .175], mirror="xz"),
              grp("goal", [box("g", [.402, .075, 0], [.022, .046, .17], DK, round=.008), box("slot", [.415, .075, 0], [.02, .016, .12], DK, mode="sub")], mirror="x")]
    face = [bx("surface", -.377, .377, .085, .097, -.197, .197, "#eef0ee")]
    R_ = "#c9453d"
    marks = [bx("mid", -.0035, .0035, .095, .0982, -.196, .196, R_), torus("c0", [0, .0972, 0], .060, .0032, R_)]
    marks += [torus(f"c{i}", [sx*.24, .0972, sz*.10], .038, .003, R_) for i, (sx, sz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)])]
    marks += [bx("blue", .12, .127, .095, .0980, -.196, .196, "#4a86c2", mirror="x")]
    def mallet(n, x, z, c): return grp(n, [lathe("m", [0, 0, 0], [[.040, 0], [.041, .012], [.034, .018], [.014, .022], [.012, .045], [.017, .056], [.012, .064]], c)], at=[x, .097, z])
    play = [mallet("red1", -.27, .03, "#cf3d34"), mallet("red2", .28, -.04, "#cf3d34")]
    puck = [cyl("puck", [.08, .103, .07], .028, .012, "#3b3b40", round=.25)]
    return "Air hockey, table-top: wooden rim with black corners, white rink, two mallets and a puck", [layer("Wood", "lumber", body, hollow=True, finish="varnished"), layer("Plastic", "plastic", corner), layer("Plastic_rink", "plastic", face+marks), layer("Plastic_mallets", "plastic", play+puck)], {"mount": "surface"}


@piece("dartboard_with_darts")
def dartboard_with_darts():
    # 45 cm board, 4 cm thick, on the wall; three darts stick in it
    R, cy = .225, .225
    CREAM, BLK = "#e6d5ab", "#29282a"
    rim = [cyl("body", [0, cy, .019], R, .038, BLK, axis="z", round=.12)]
    face = [cyl("cream", [0, cy, .034], .172, .012, CREAM, axis="z")]
    def wedge(n, a, r, c, z0, z1, half=9):
        t = r*math.tan(math.radians(half))
        return grp(n, [poly("w", [(0, 0), (t, r), (-t, r)], z0, z1, c)], at=[0, cy, 0], rotate=[0, 0, a])
    black = [grp("singles", [wedge(f"w{i}", i*36, .170, BLK, .034, .0412) for i in range(10)]+[cyl("lim", [0, cy, .038], .1695, .02, BLK, axis="z", mode="intersect")])]
    def bands(n, c, z1, odd):
        return grp(n, [grp("rings", [grp("d", [cyl("o", [0, cy, .035], .170, z1*0+.014+odd, c, axis="z"), cyl("i", [0, cy, .035], .157, .1, c, axis="z", mode="sub")]),
                                      grp("t", [cyl("o", [0, cy, .035], .108, .014+odd, c, axis="z"), cyl("i", [0, cy, .035], .095, .1, c, axis="z", mode="sub")])]),
                       grp("pick", [wedge(f"w{i}", i*36+(0 if n == "red" else 18), .24, c, 0, .08, half=8.9) for i in range(10)], mode="intersect")])
    red = [bands("red", "#c23b34", 0, .0026)]; green = [bands("green", "#3c8c55", 0, .0026)]
    green += [cyl("bull_o", [0, cy, .0418], .018, .006, "#3c8c55", axis="z")]; red += [cyl("bull", [0, cy, .0438], .008, .006, "#c23b34", axis="z")]
    wire = [torus(f"wire{i}", [0, cy, .040], r, .0022, "#b9bcc0", axis="z") for i, r in enumerate((.1705, .212))]
    dots = [ball(f"dot{i}", [.191*sn(i*18), cy+.191*cs(i*18), .0385], [.013, .013, .006], "#d5d7da") for i in range(20)]
    brass, shaft, fl = [], [], []
    for i, (x, y, rx, ry, col) in enumerate([(.050, .283, -12, 10, "#c8382f"), (-.072, .205, 4, -16, "#3f6fb4"), (.022, .145, 14, 8, "#e1b53a")]):
        def g(n, kids): return grp(f"{n}{i}", kids, at=[x, y, .040], rotate=[rx, ry, 0])
        brass.append(g("barrel", [rod("tip", [0, 0, -.006], [0, 0, .022], .0028, "#c9ccd0"), lathe("b", [0, 0, .040], [[.003, -.022], [.0065, -.012], [.0065, .018], [.004, .022]], "#c59a45", axis="z")]))
        shaft.append(g("shaft", [rod("s", [0, 0, .058], [0, 0, .115], .0032, BLK)]))
        flight = [(0, .088), (.020, .108), (.020, .130), (0, .122), (-.020, .130), (-.020, .108)]
        fl.append(g("flight", [grp("v", [poly("f", [(.088, 0), (.108, -.020), (.132, -.020), (.132, .020), (.108, .020)], -.0024, .0024, col)], rotate=[0, -90, 0]),
                               grp("h", [grp("v2", [poly("f", [(.088, 0), (.108, -.020), (.132, -.020), (.132, .020), (.108, .020)], -.0024, .0024, col)], rotate=[0, -90, 0])], rotate=[0, 0, 90])]))
    return "Dartboard with three darts: sector fields, double and treble rings, bull, dots in place of numbers", [
        layer("Cork", "cork", rim), layer("Paper", "paper", face+black+red+green), layer("Steel", "steel", wire+dots), layer("Brass", "brass", brass), layer("Plastic", "plastic", shaft+fl)], {"mount": "wall"}


def plush(n, at, c, kind, turn=0, s=1.0):
    D = "#2e2623"
    ears = [ball("ear", [.055, .235, 0], [.06, .06, .035], c, mirror="x", blend=.012)] if kind == "bear" else [spl("ear", [[.03, .20, 0, .022], [.05, .27, -.01, .026], [.06, .32, -.015, .016]], c, blend=.012, mirror="x")]
    kids = [ball("body", [0, .075, 0], [.15, .15, .12], c), ball("head", [0, .185, .005], [.13, .115, .11], c, blend=.02), *ears,
            ball("arm", [.07, .10, .025], [.05, .09, .05], c, blend=.012, mirror="x"), ball("leg", [.052, .025, .055], [.062, .05, .085], c, blend=.012, mirror="x"),
            ball("muzzle", [0, .168, .055], [.062, .045, .035], "#f3e6cd"), ball("nose", [0, .180, .073], [.022, .018, .018], D), ball("eye", [.028, .202, .055], .019, D, mirror="x")]
    return grp(n, [grp("s", up(kids, s))], at=list(at), rotate=[0, turn, 0])


@piece("claw_machine")
def claw_machine():
    # arcade crane .86 x 1.80 x .80; front and sides open, plush toys and balls inside
    WHITE_, SIL, RD = "#e8e8e4", "#b9bec4", "#cf4a45"
    cab = [bx("base", -.42, .42, .05, .72, -.39, .39, WHITE_, round=.015), bx("door", .02, .36, .10, .50, .375, .42, WHITE_, mode="sub"),
           bx("chute", -.34, -.06, .42, .60, .25, .45, WHITE_, mode="sub"),
           bx("top", -.42, .42, 1.53, 1.77, -.39, .39, WHITE_, round=.015), bx("hollow", -.38, .38, 1.50, 1.60, -.35, .35, WHITE_, mode="sub"),
           bx("back", -.40, .40, .70, 1.55, -.39, -.355, "#7fb6d6")]
    sign = [bx("sign", -.36, .36, 1.575, 1.73, .385, .398, RD, round=.004)] + [star(f"s{i}", [x, 1.652, .400], .052, "#f0c544", t=.012, flat=False) for i, x in enumerate((-.22, 0, .22))]
    frame = [bx("post", .38, .425, .70, 1.56, .35, .395, SIL, round=.008, mirror="xz"), bx("lipf", -.425, .425, .705, .75, .352, .398, SIL, round=.006, mirror="z"), bx("lips", .38, .428, .705, .75, -.39, .39, SIL, round=.006, mirror="x"),
             bx("headf", -.425, .425, 1.525, 1.555, .352, .398, SIL, round=.006, mirror="z"), bx("caps", -.43, .43, 1.765, 1.80, -.40, .40, SIL, round=.01),
             bx("doorp", .045, .335, .12, .48, .372, .388, SIL, round=.004), bx("coin", .13, .22, .33, .44, .385, .400, BLACK, round=.006), bx("lock", .165, .185, .19, .24, .385, .398, BLACK),
             bx("tray", -.36, -.04, .385, .43, .36, .49, SIL, round=.008), bx("lip", -.36, -.04, .42, .47, .465, .49, SIL, round=.008), bx("side", -.36, -.338, .42, .47, .38, .48, SIL), bx("side2", -.062, -.04, .42, .47, .38, .48, SIL),
             bx("chute_floor", -.35, -.05, .41, .43, .24, .40, SIL),
             grp("feet", [cyl("f", [0, .03, 0], .045, .06, BLACK)], at=[.35, 0, .32], mirror="xz")]
    joy = [cyl("j", [.19, .735, .42], .014, .09, SIL), ball("knob", [.19, .79, .42], .055, RD), bx("shelf", .04, .36, .66, .705, .37, .47, SIL, round=.012), cyl("btn", [.09, .71, .425], .028, .03, "#e7b83e", round=.2)]
    crane = [bx("rail", -.40, .40, 1.47, 1.51, -.05, -.01, SIL, round=.004), bx("trolley", .02, .16, 1.43, 1.515, -.085, .025, "#6f757c", round=.012), bx("hang", -.40, -.37, 1.47, 1.55, -.05, -.01, SIL, mirror="x"),
             rod("cable", [.09, 1.44, -.03], [.09, 1.25, -.03], .011, "#5b6066"), lathe("hub", [.09, 1.19, -.03], [[.028, 0], [.05, .015], [.05, .055], [.022, .085]], SIL)]
    for i in range(3):
        a = math.radians(i*120+30); ux, uz = math.cos(a), math.sin(a)
        crane.append(spl(f"prong{i}", [[.09+.03*ux, 1.20, -.03+.03*uz, .014], [.09+.12*ux, 1.15, -.03+.12*uz, .013], [.09+.11*ux, 1.07, -.03+.11*uz, .012], [.09+.05*ux, 1.03, -.03+.05*uz, .011]], SIL, blend=.008))
    toys = [plush("bear", [-.22, .735, .05], "#c48a52", "bear", 12, 1.15), plush("bunny", [.23, .735, .10], "#e59ab4", "bunny", -18, 1.1), plush("cat", [.03, .80, -.17], "#86b8a0", "bear", 0, 1.1), plush("bear2", [-.25, .78, -.24], "#8fa6d8", "bunny", 20, 1.0)]
    balls_ = []
    cols = [RED, YELLOW, "#4f8fc4", "#62a862", "#9a6cb8", "#e58a3c"]
    for i, (x, y, z, r) in enumerate([(-.31, .78, .26, .065), (-.17, .775, .27, .06), (-.03, .785, .24, .07), (.11, .775, .28, .06), (.31, .78, .27, .062), (.04, .78, .10, .065), (-.09, .775, .03, .06), (.30, .79, -.08, .075),
                                     (.17, .78, -.19, .07), (-.33, .79, -.09, .065), (-.14, .76, -.12, .07), (.30, .80, -.27, .08), (.14, .78, .05, .06), (-.06, .78, -.30, .08), (.10, .78, -.29, .07), (-.33, .78, .10, .055), (.17, .87, -.27, .06)]):
        balls_.append(ball(f"b{i}", [x, y, z], 2*r, cols[i % 6]))
    floor = [bx("floor", -.40, .40, .70, .725, -.37, .37, "#4a6f9a")]
    return "Claw machine: open play case with a three-pronged claw over plush toys and balls, prize tray, star sign", [
        layer("Steel", "steel", cab, hollow=True, finish="painted"), layer("Plastic", "plastic", sign+joy+floor+balls_), layer("Aluminium", "aluminium", frame+crane), layer("Cloth", "cloth", toys)], {"parts": {}}


@piece("whack_a_mole")
def whack_a_mole():
    # arcade cabinet .66 x 1.0 x .66: sloped green deck with moles, upright sign board
    B, O, G = "#3566ad", "#e0782f", "#69b447"
    def side_(n, pts, x0, x1, c):   # pts (z, y) taken as a side profile
        return grp(n, [poly("p", [(-z, y) for z, y in pts][::-1], x0, x1, c)], rotate=[0, 90, 0])
    prof = [(-.33, 0), (.31, 0), (.31, .40), (-.15, .57), (-.33, .57)]
    body = [grp("low", [grp("p", [poly("p", [(-.31, 0), (.33, 0), (.33, .57), (.15, .57), (-.31, .40)], -.32, .32, B)], rotate=[0, 90, 0])]),
            bx("tall", -.32, .32, .50, .99, -.33, -.21, B, round=.006)]
    trim = [grp("rail", [rod("a", [.322, .402, .312], [.322, .575, -.152], .016, O, round_=1), rod("b", [.322, .575, -.152], [.322, .575, -.205], .016, O, round_=1), rod("c", [.322, .57, -.208], [.322, .99, -.208], .016, O, round_=1),
                        rod("d", [.322, .0, .312], [.322, .40, .312], .016, O, round_=1)], mirror="x"), rod("e", [-.322, .99, -.208], [.322, .99, -.208], .018, O, round_=1), rod("f", [-.322, .402, .312], [.322, .402, .312], .016, O, round_=1),
            bx("foot", -.33, .33, 0, .035, -.335, .32, O, round=.008)]
    ang = math.degrees(math.atan2(.17, .46))
    def on_deck(n, kids): return grp(n, kids, at=[0, .485, .08], rotate=[ang, 0, 0])
    deck = [on_deck("deck", [bx("g", -.30, .30, -.012, .016, -.235, .235, G, round=.004)])]
    holes, moles = [], []
    spots = [(-.19, -.125, .075), (0, -.125, 0), (.19, -.125, .035), (-.19, .015, 0), (0, .015, .085), (.19, .015, 0), (-.19, .150, .04), (0, .150, 0), (.19, .150, .07)]
    for i, (x, z, h) in enumerate(spots):
        holes += [on_deck(f"hole{i}", [cyl("d", [x, .0165, z], .058, .004, "#2a2420"), torus("r", [x, .018, z], .060, .011, "#c9453d")])]
        if h:
            moles.append(on_deck(f"mole{i}", [grp("m", [lathe("b", [0, 0, 0], [[.046, 0], [.047, h*.6], [.040, h+.014], [.024, h+.034], [.006, h+.040]], "#8a5a3a"), ball("snout", [0, h+.001, .040], [.050, .034, .034], "#e3b58c"), ball("nose", [0, h+.012, .058], [.022, .017, .017], "#c9575a"),
                                                       ball("eye", [.017, h+.022, .036], .014, "#1f1a18", mirror="x")], at=[x, .012, z])]))
    sign = [bx("board", -.29, .29, .66, .95, -.215, -.198, "#f0e3bd", round=.004)]
    cards = [bx(f"card{i}", x-.082, x+.082, .685, .925, -.205, -.190, c, round=.003) for i, (x, c) in enumerate([(-.18, "#c9453d"), (0, "#e6bd3c"), (.18, "#4f8fc4")])]
    cards += [star(f"s{i}", [x, .805, -.188], .062, WHITE, t=.008, flat=False) for i, x in enumerate((-.18, 0, .18))]
    front = [bx("coin", .14, .23, .17, .28, .305, .320, "#c9ccd0", round=.008), bx("slot", .178, .19, .20, .25, .316, .324, BLACK), cyl("lock", [-.18, .22, .315], .025, .02, "#c9ccd0", axis="z", round=.15), cyl("peg", [0, .27, .325], .028, .05, O, axis="z", round=.2)]
    mallet = [grp("mallet", [cyl("head", [0, 0, 0], .048, .12, "#e6bd3c", axis="x", round=.25), cyl("cap", [.063, 0, 0], .050, .022, "#c9453d", axis="x", round=.2, mirror="x"), rod("handle", [0, 0, 0], [0, -.19, 0], .017, "#c9453d", round_=1)], at=[.385, .34, .10])]
    mallet += [rod("hook", [.31, .25, .10], [.385, .25, .10], .012, "#c9ccd0", round_=1), spl("cord", [[.385, .15, .10, .008], [.36, .06, .28, .008], [.12, .10, .345, .008], [0, .265, .345, .008]], "#5b5d61")]
    return "Whack a mole cabinet: moles popping out of a sloped deck, star board behind, mallet on a cord", [
        layer("Wood", "plywood", body, hollow=True, finish="painted"), layer("Plastic", "plastic", trim+deck+holes), layer("Plastic_moles", "plastic", moles), layer("Plastic_sign", "plastic", sign+cards), layer("Steel", "steel", front), layer("Plastic_mallet", "plastic", mallet)], {"parts": {"mallet": part(["Plastic_mallet"], "loose")}}


@piece("jukebox")
def jukebox():
    # arched jukebox .84 x 1.55 x .60
    W, D, CH = "#6d3a24", "#4a2618", "#c9ccd2"
    cx, top = 0.0, 1.13   # middle of the arch
    body = [grp("shape", [bx("low", -.37, .37, .05, top, -.28, .24, W, round=.015), cyl("arc", [0, top, -.02], .37, .52, W, axis="z", round=.06)]),
            grp("window", [cyl("a", [0, 1.14, .26], .255, .12, D, axis="z"), bx("b", -.255, .255, 1.05, 1.14, .20, .32, D)], mode="sub")]
    feet = [grp("foot", [cyl("f", [0, .045, 0], .072, .09, CH, round=.12), cyl("g", [0, .045, 0], .078, .022, CH, round=.2)], at=[.345, 0, .22], mirror="x"), bx("plinth", -.34, .34, .02, .09, -.27, .23, D, round=.01)]
    posts = [grp("post", [cyl("base", [0, .19, 0], .072, .22, D, round=.1)], at=[.345, 0, .22], mirror="x")]
    body += [bx("sidepanel", .362, .382, .20, 1.05, -.22, .13, "#8a4c2e", round=.008, mirror="x"), bx("backpanel", -.27, .27, .20, 1.05, -.292, -.27, "#8a4c2e", round=.008)]
    body_trim = [bx("sidestrip", .368, .388, y, y+.022, -.235, .145, CH, round=.005, mirror="x") for y in (.17, 1.06)]
    Z = .235
    def seg(n, a, b, c, r=.056): return rod(n, [a[0], a[1], Z], [b[0], b[1], Z], r, c, round_=1)
    tubes = [seg("g", (-.345, .31), (-.345, .50), "#8fd07a"), seg("y", (-.345, .52), (-.345, .76), "#f0d25a"), seg("p", (-.345, .78), (-.345, top), "#ee8fb0"),
             seg("g2", (.345, .31), (.345, .50), "#8fd07a"), seg("y2", (.345, .52), (.345, .76), "#f0d25a"), seg("p2", (.345, .78), (.345, top), "#ee8fb0")]
    arc = lambda a: (.345*cs(a), top+.345*sn(a))
    for i, (a0, a1, c) in enumerate([(0, 45, "#f2a45a"), (45, 90, "#f0d25a"), (90, 135, "#f0d25a"), (135, 180, "#f2a45a")]):
        pts = [(*arc(a0+(a1-a0)*j/5), Z) for j in range(6)]
        tubes.append(bent(f"arc{i}", pts, .056, c, f=.02))
    bands = [grp(f"band{i}", [cyl("c", [0, y, 0], .069, .03, CH, round=.2)], at=[.345, 0, Z], mirror="x") for i, y in enumerate((.305, .93, .99, 1.05))]
    crest = [bx("crest", -.055, .055, 1.45, 1.545, .19, .29, CH, round=.025), ball("gem", [0, 1.505, .29], [.07, .06, .04], "#c9453d")]
    inner = [torus("frame", [0, 1.14, .245], .262, .014, CH, axis="z"), bx("cut", -.3, .3, .80, 1.14, .2, .3, CH, mode="sub")]
    deck = [cyl("record", [0, 1.19, .215], .15, .02, "#232224", axis="z"), cyl("label", [0, 1.19, .227], .055, .012, "#c9453d", axis="z"), cyl("pin", [0, 1.19, .235], .014, .02, CH, axis="z"),
            bx("shelf", -.25, .25, 1.05, 1.085, .19, .255, CH, round=.008), rod("arm", [.19, 1.30, .23], [.09, 1.20, .235], .011, CH, round_=1), ball("pivot", [.19, 1.30, .23], .045, CH)]
    strips = [bx("panel", -.25, .25, .87, 1.035, .225, .26, CH, round=.008)]
    cards = [bx("c", -.228, -.012, .885, .915, .25, .268, "#f1e3b0", repeat=lin(1, 4, 1, 0, .037, 0)) if False else grp("cardcol", [box("c", [0, 0, 0], [.215, .026, .016], "#f1e3b0", repeat=lin(1, 4, 1, 0, .036, 0))], at=[s*.12, .953, .258]) for s in (-1, 1)]
    keys = [bx("keybar", -.25, .25, .785, .855, .22, .268, D, round=.008), grp("keys", [box("k", [0, 0, 0], [.028, .034, .02], "#f1ede2", round=.005, repeat=lin(10, 1, 1, .046, 0, 0))], at=[0, .820, .272])]
    grille = [bx("cloth", -.22, .22, .20, .75, .23, .252, "#8a5a3c")]
    lattice = [grp("lat", [grp("a", [box("s", [0, 0, 0], [.016, .9, .014], "#d9c07a", repeat=lin(9, 1, 1, .09, 0, 0))], rotate=[0, 0, 36]), grp("b", [box("s", [0, 0, 0], [.016, .9, .0144], "#d9c07a", repeat=lin(9, 1, 1, .09, 0, 0))], rotate=[0, 0, -36]),
                           bx("keep", -.19, .19, -.25, .26, -.05, .05, "#d9c07a", mode="intersect")], at=[0, .475, .254])]
    u = [(-.235, .72), (-.235, .42)] + [(.235*cs(a), .42+.235*sn(a)) for a in range(200, 360, 20)] + [(.235, .42), (.235, .72)]
    utube = [bent("u", [(x, y, .262) for x, y in u], .030, "#f0d25a", f=.02)]
    teal = [cyl("teal", [.15, .55, .27], .034, .25, "#5fc4c0", round=.25, mirror="x"), grp("medal", [cyl("o", [0, .24, .285], .058, .04, CH, axis="z", round=.2), cyl("i", [0, .24, .307], .030, .016, "#c9453d", axis="z", round=.2)])]
    return "Arched jukebox: coloured tube arch and pillars, record window, title cards, keys and latticed speaker front", [
        layer("Wood", "lumber", body+posts, hollow=True, finish="varnished"), layer("Plastic", "plastic", tubes+utube+teal), layer("Plastic_parts", "plastic", deck+cards+keys), layer("Steel", "steel", feet+body_trim+bands+crest+inner+strips+lattice, finish="plated"), layer("Cloth", "cloth", grille)]


@piece("lottery_ticket")
def lottery_ticket():
    # scratch card 10 x 15 cm, lies flat, top at the back
    card = [bx("card", -.050, .050, 0, .003, -.075, .075, "#f4f2ec", round=.0012)]
    head = [bx("head", -.044, .044, .0015, .0038, -.069, -.030, "#e6b93c", round=.0006), bx("win", -.030, .030, .0030, .0046, -.062, -.037, WHITE, round=.0004)]
    head += [star(f"s{i}", [x, .0048, -.0495], .0085, c, t=.0012) for i, (x, c) in enumerate([(-.018, RED), (0, BLUE), (.018, GREEN)])]
    head += [star(f"c{i}", [x, .0042, z], .0055, WHITE, t=.0012) for i, (x, z) in enumerate([(-.037, -.060), (.037, -.060), (-.037, -.039), (.037, -.039)])]
    field = [bx("field", -.044, .044, .0015, .0036, -.025, .057, "#6f9fca", round=.0006)]
    silver = [grp("pads", [box("pad", [0, 0, 0], [.0135, .0026, .0126], "#c3c7cc", round=.0012, repeat=lin(5, 1, 5, .0166, 0, .0156))], at=[0, .0038, .016]),
              bx("strip", -.044, .016, .0015, .0042, .061, .070, "#c3c7cc", round=.001)]
    dots = [cyl(f"d{i}", [.024+i*.009, .0033, .0655], .0036, .0022, c, round=.2) for i, c in enumerate((RED, GREEN, "#8a5cae"))]
    return "Lottery scratch ticket: gold header with stars, twenty-five silver scratch squares, a bar and three dots", [layer("Cardboard", "cardboard", card), layer("Paper", "paper", head+field+dots, finish="printed"), layer("Paper_foil", "paper", silver, metal=.6, rough=.4)], {"mount": "surface"}


@piece("fortune_ball_toy")
def fortune_ball_toy():
    # black ball 11 cm; window tilted up with a blue triangle point down
    R = .055; K = "#35353d"
    def face(n, kids): return grp(n, kids, at=[0, R-.001, 0], rotate=[-27, 24, 0])
    shell_ = [ball("ball", [0, R-.001, 0], 2*R, K), bx("flat", -.1, .1, -.05, 0, -.1, .1, K, mode="sub"), face("well", [cyl("w", [0, 0, R], .027, .016, K, axis="z")])]
    shell_[2]["mode"] = "sub"
    lip = [face("lip", [torus("r", [0, 0, .0478], .0272, .0026, "#34343a", axis="z")])]
    glass = [face("window", [cyl("d", [0, 0, .0455], .0262, .004, "#10142c", axis="z")])]
    tri = [face("tri", [poly("t", [(0, -.0180), (.0172, .0118), (-.0172, .0118)], .0465, .0490, "#2f55c4", soft=.0012)])]
    return "Fortune ball toy: black ball with a round window and a blue triangle", [layer("Plastic", "plastic", shell_+lip, rough=.12, finish="polished"), layer("Plastic_window", "plastic", glass+tri, rough=.2)], {"mount": "surface"}


run(__file__)
