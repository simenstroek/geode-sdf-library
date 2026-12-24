"""Roman orders, walls, pediment, coffer, tiled roof and arch, built with classical_kit.  python tools/designs/ro_k.py [id ...]
Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_k/nums.json).
Plain order (Tuscan, plain shaft, pilaster, walls, arch) in travertine, rich orders and the temple parts in white marble."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from classical_kit import *
NUMS = ROOT / "_scratch/ro_k/nums.json"
OAK = "#6b4a30"
ENDS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}
D, DESIGNS = "roman/architecture/", {}


def save(path, about, is_, aka, layers, mats, mount="ground", setting=("town",), **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in mats.items()}, **extra}
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f
def one(about, is_, aka, shapes, m, **k):
    """A piece of a single stone: m is 'travertine' or 'marble'."""
    n = m.capitalize(); return dict(about=about, is_=is_, aka=aka, layers=[L(n, shapes, .8 if m == "travertine" else .45)], mats={n: m if m == "travertine" else {"material": m, "finish": ["carved"]}}, **k)
def stub(H, c, flutes=0): return shaft("stub", H, R1, R1, c, flutes=flutes, plain=(-.1, .02) if flutes else (0, 0))


@design("orders/tuscan_capital")
def _(): return one("Mass: a turned necking and echinus under a square abacus. Mitred moulding: the same profile run along x and z, intersected. Rolls and fillets are turned members. A stub of the plain shaft, radius .22, below; .47 m high in all: base .33 + shaft 2.8 + this = 3.6 m.",
    "capital", ["tuscan capital", "column top", "column capital"], [stub(.141, TRAV), doric_capital("Capital", R1, TRAV, a=.35, h=.33, at=[0, .14, 0])], "travertine")
@design("orders/doric_capital")
def _(): return one("Mass: turned necking and bowl under a square abacus. Cut: egg sockets, one radial repeat, with eggs and darts set in; flutes one radial repeat. Eight rosettes round the necking. Radius .22, .47 m high.",
    "capital", ["doric capital", "column top", "egg and dart capital"], [stub(.141, MARBLE, 24), doric_capital("Capital", R1, MARBLE, a=.36, h=.33, eggs=24, rosettes=8, at=[0, .14, 0])], "marble")
@design("orders/ionic_capital")
def _(): return one("Mass: a sagging band between two scrolls, front and back. Each scroll is a sunk disc with a flat-faced rim along a true spiral that runs on from the band's top edge. Bolsters are turned, with a belt. Egg-and-dart bowl and roll on the shaft, moulded abacus. One quarter built, mirrored in x and z. Radius .22, .47 m high.",
    "capital", ["ionic capital", "scroll capital", "volute", "column top"], [stub(.151, MARBLE, 24), ionic_capital("Capital", R1, MARBLE, h=.32, at=[0, .15, 0])], "marble")
@design("orders/ionic_capital_diagonal")
def _(): return one("Mass: a horned abacus (square slab minus four large cylinders) over an egg-and-dart bowl. One scroll on the diagonal with a spiral on both faces, folded to four corners. All four faces alike, for corner columns. Radius .22, .47 m high.",
    "capital", ["four sided ionic capital", "ionic capital", "scroll capital", "column top"], [stub(.151, MARBLE), ionic_capital_diagonal("Capital", R1, MARBLE, h=.32, at=[0, .15, 0])], "marble")
@design("orders/corinthian_capital")
def _(): return one("Mass: a turned bell on a roll. One acanthus leaf (hollowed lobes, a midrib, a tip rolling over) repeated eight times in the lower ring and eight in the upper, standing between them. Corner scrolls on ribbons folded to four corners, pairs of small scrolls on each side, horned abacus with a flower a side. Radius .22, stands straight on a shaft; .55 m high.",
    "capital", ["corinthian capital", "acanthus capital", "column top"], [corinthian_capital("Capital", R1, MARBLE, a=.418)], "marble")
@design("orders/composite_capital")
def _(): return one("Mass: a turned bell with two rings of eight acanthus leaves, each ring one repeated leaf. Over it an egg-and-dart bowl and four full Ionic scrolls on the diagonals, one folded to four. Horned abacus with a flower a side. Radius .22, stands straight on a shaft; .55 m high.",
    "capital", ["composite capital", "acanthus capital", "column top"], [corinthian_capital("Capital", R1, MARBLE, a=.418, composite=True)], "marble")
@design("orders/column_base")
def _(): return one("Mass: round plinth and turned members: big roll, hollow between fillets, small roll. Stub of the fluted shaft, 24 flutes as one radial repeat with round ends at the foot. Shaft radius .235, .33 m high.",
    "column_base", ["attic base", "column foot", "pedestal", "plinth"], [attic_base("Base", R0, MARBLE, a=.35, h=.215, square_plinth=False), shaft("Stub", .116, R0, R0, MARBLE, flutes=24, plain=(.012, -.1), at=[0, .214, 0])], "marble")
@design("orders/column_base_square")
def _(): return one("Mass: square plinth, one fat roll, a fillet and a hollow running into the plain shaft. Shaft radius .235, .33 m high.",
    "column_base", ["tuscan base", "column foot", "plinth", "pedestal"], [tuscan_base("Base", R0, TRAV, a=.38, h=.23), cyl("Stub", [0, .279, 0], R0, .102, TRAV)], "travertine")
@design("orders/column_shaft_fluted")
def _(): return one("Mass: one turned shaft, radius .235 at the foot to .22, nearly upright below and drawn in above. Cut: 24 flutes, one radial repeat, running out through both flat ends to meet the flutes of the base and the capital. 2.8 m.",
    "column_shaft", ["fluted column", "column", "pillar", "fluted shaft"], [shaft("Shaft", 2.8, R0, R1, MARBLE, flutes=24, plain=(-.1, -.1))], "marble")
@design("orders/column_shaft_plain")
def _(): return one("Mass: one turned shaft, radius .235 at the foot to .22, with a slight swelling. Two seams: three drums. 2.8 m, flat ends.",
    "column_shaft", ["column", "pillar", "plain column", "stone shaft"], [shaft("Shaft", 2.8, R0, R1, TRAV, joints=2)], "travertine")
@design("orders/doric_column")
def _(): return one("Mass: turned plain shaft with a swelling between a square-plinthed base and a Tuscan capital; two drum joints as seams. 3.6 m, centred on its axis.",
    "column", ["tuscan column", "doric column", "pillar", "roman column"], [column("Column", "tuscan", 3.6, TRAV, joints=2)], "travertine")
@design("orders/pilaster")
def _():
    c, d, w = TRAV, .10, .22; back = lambda: box("wall_plane", [0, 2, 2], [4, 8, 4], c, mode="intersect")
    base = [("f", .20, .075), ("r", .085, .075), ("f", .02, .05), ("h", .05, .045, .02), ("f", .015, .028)]
    cap = [("r", .035, .03), ("f", .13, 0), ("f", .02, .018), ("f", .02, .035), ("o", .075, .035, .085), ("f", .085, .095), ("h", .04, .10, .125), ("f", .045, .13)]
    y = 3.6-height(cap)
    s = [grp("Pilaster", [box("shaft", [0, 1.8, 0], [2*w, 3.5, 2*d], c), cyl("flutes", [0, (.45+y-.06)/2, d+.008], .0215, y-.06-.45, c, round=1, mode="sub", repeat=lin(7, sx=.058)),
                          square("base", w, base, c, b=d), square("capital", w, cap, c, b=d, at=[0, y, 0]), grp("rosettes", [rosette("r", .048, .035, c, at=[0, y+.10, d-.004], petals=6)], repeat=lin(3, sx=.145)), back()])]
    return one("Mass: a flat strip .44 wide and .10 deep, back flat on z = 0. Cut: seven round-ended flutes, one linear repeat. Base and capital are one moulding each, mitred round the three free sides. 3.6 m, the height of the columns.",
        "pilaster", ["wall column", "half column", "fluted pilaster", "attached column"], s, "travertine", mount="wall")
@design("orders/pier_brick")
def _():
    w, y0, y1 = .78, .30, 2.82
    foot = square("Foot", .39, [("f", .22, .035), ("o", .08, .035, .008)], TRAV); cap = [("f", .05, .0), ("h", .07, .002, .03), ("f", .16, .035)]
    return dict(about="Mass: a square brick body, .78 wide, with the joints of a running bond cut on all four faces: one repeated bed and two repeated head cutters a face. Moulded travertine foot and cap .85 square, one profile mitred round four sides. The pack's corner post, .1 higher than the walls.",
        is_="pier", aka=["brick pillar", "corner post", "brick column", "gate post"], layers=[L("Brick", [grp("Body", brickwork(w-.012, y1-y0+.04, w-.012, y=y0-.02, course=.107, length=.39, sides=True, proud=0))], .9), L("Travertine", [foot, square("Cap", .39, cap, TRAV, at=[0, y1, 0])], .8)],
        mats={"Brick": "brick", "Travertine": "travertine"}, sockets={"post": {"joins": "wall", "at": [0, 0, 0]}})
@design("orders/entablature")
def _():
    c, d = MARBLE, .215
    low = [("f", .125, 0), ("f", .145, .016), ("r", .022, .032), ("f", .150, .036), ("o", .035, .036, .062), ("f", .028, .07)]
    fr = [("f", .235, .004), ("o", .035, .012, .045)]; bed = [("f", .155, .035)]
    top = [("o", .04, .10, .125), ("f", .115, .27), ("r", .025, .285), ("h", .045, .285, .315), ("o", .035, .315, .345), ("f", .03, .355)]
    y1 = height(low); y2 = y1+height(fr); y3 = y2+height(bed)
    s = [run("Architrave", 3, low, c, d, mirror="z"), run("Frieze", 3, fr, c, d, at=[0, y1, 0], mirror="z"), run("Dentil_band", 3, bed, c, d, at=[0, y2, 0], mirror="z"),
         grp("Dentils", [dentils("row", 3, 20, .125, .088, c, at=[0, y2+.018, d+.035])], mirror="z"), run("Cornice", 3, top, c, d, at=[0, y3, 0], mirror="z")]
    return one("Mass: four straight runs one on another, the same on both faces: architrave of three stepped bands, plain frieze, 20 dentils as one repeat, projecting cornice with an S curve. 3 m, ends flat and square through every moulding: repeats every 3 m from column axis to column axis. Soffit .43 wide, as the shafts.",
        "entablature", ["cornice", "architrave", "lintel", "stone beam", "frieze"], s, "marble", mount="surface")
@design("walls/wall_straight")
def _():
    y0, yb = .32, 1.93; base = [("f", .22, .04), ("r", .035, .04), ("h", .065, .035, .005)]
    a = brickwork(3, yb-y0, .5, y=y0, seed=3, proud=9); b = brickwork(3, 3-yb-.10, .5, y=yb+.10, seed=8, proud=6)
    base = run("Base", 3, base, TRAV, .25, mirror="z")
    joints = grp("base_joints", [box("j", [0, .12, .29], [.016, .40, .05], TRAV_D, mirror="z", repeat=lin(3, sx=1.0))], mode="sub")
    band = grp("Band", [box("tiles", [0, yb+.05, 0], [3, .104, .545], TERRA), box("gaps", [0, yb+.05, .2725], [.016, .2, .04], TERRA_D, mode="sub", mirror="z", repeat=lin(6, sx=.5)), box("bed", [0, yb+.05, .2725], [3.1, .012, .024], TERRA_D, mode="sub", mirror="z")])
    return dict(about="Mass: one brick slab with the joints of a running bond of long flat bricks cut on both faces: a repeated bed and two repeated head cutters. Some bricks stand a little proud. A double course of large tiles runs through at 1.93 m, moulded travertine base. 3 x 3 x .5 m, ends flush and square: the bond continues in a copy.",
        is_="wall", aka=["brick wall", "roman wall", "house wall"], layers=[L("Brick", [grp("Lower", a), grp("Upper", b)], .9), L("Travertine", [grp("Plinth", [base, joints])], .8), L("Terracotta", [band], .85)], mats={"Brick": "brick", "Travertine": "travertine", "Terracotta": "terracotta"}, sockets=ENDS)
@design("walls/wall_ashlar")
def _():
    base = run("Base", 3, [("f", .24, .05), ("r", .05, .05), ("f", .02, .035), ("h", .07, .03, .0)], TRAV, .25, mirror="z")
    joints = grp("base_joints", [box("j", [0, .12, .30], [.016, .40, .05], TRAV_D, mirror="z", repeat=lin(3, sx=1.0))], mode="sub")
    return one("Mass: one slab with the joints of five courses of big blocks cut on both faces. Each block has a flat drafted margin and a raised field: two repeated shapes, the half blocks cut off flush at the ends. Moulded base. 3 x 3 x .5 m, ends flush and square: the bond continues in a copy.",
        "wall", ["stone wall", "block wall", "ashlar wall", "temple wall"], [grp("Blocks", blockwork(3, 2.64, .5, TRAV, y=.36)), grp("Plinth", [base, joints])], "travertine", sockets=ENDS)


# ---- pediment with figures
def fig_top(q, c, b, h, lift):
    """Head, neck and arms shared by the upright figures; q scales a point from units of the figure's height."""
    return [spl("neck", [q(0, .80, .05, .034), q(.004, .87, .06, .032)], c, blend=b), ball("head", [.006*h, .915*h, .07*h], [.105*h, .14*h, .12*h], c, blend=b), ball("hair", [.004*h, .940*h, .052*h], [.135*h, .125*h, .13*h], c),
            spl("arm_low", [q(-.115, .775, .05, .040), q(-.165, .62, .07, .036), q(-.08, .53, .15, .028)], c, blend=b),
            spl("arm", [q(.115, .765, .05, .040), q(.21, .69, .09, .036), q(.235, .84, .11, .028)] if lift else [q(.115, .765, .05, .040), q(.165, .62, .08, .036), q(.05, .57, .16, .028)], c, blend=b)]
def fig_stand(n, h, c, at, turn=0, lift=1, **k):
    """Standing robed figure h high in deep relief, weight on one leg, a cloak across the body, one arm raised (lift 1) or both held in front."""
    q = lambda x, y, z, r: (x*h, y*h, z*h, r*h); b = .012*h
    kids = [spl("robe", [q(.035, 0, .02, .118), q(.045, .25, .035, .098), q(.015, .50, .04, .100)], c), spl("knee", [q(-.085, .0, .06, .060), q(-.075, .27, .105, .058), q(-.04, .48, .06, .080)], c, blend=2*b), spl("body", [q(0, .50, .04, .098), q(-.012, .62, .045, .086), q(-.008, .75, .045, .092)], c, blend=2*b),
            spl("shoulders", [q(-.10, .785, .04, .046), q(0, .80, .045, .052), q(.10, .775, .04, .046)], c, blend=2*b)]
    kids += [spl(f"fold{i}", [q(x0, .47, .145, .012), q(x1, .24, .135, .015), q(x2, -.02, .125, .017)], c, mode="sub", blend=b*.6) for i, (x0, x1, x2) in enumerate(((.0, .0, -.015), (.045, .055, .045), (.085, .110, .105)))]
    kids += [spl("cloak", [q(.10, .79, .05, .042), q(.03, .66, .105, .038), q(-.09, .52, .10, .044), q(-.11, .40, .06, .040)], c, blend=b*.5), spl("cloak_end", [q(-.135, .55, .04, .045), q(-.150, .36, .03, .055), q(-.155, .17, .02, .050)], c, blend=b*.5)]
    return grp(n, kids+fig_top(q, c, b, h, lift), at=at, rotate=[0, turn, 0], **k)
def fig_sit(n, h, c, at, **k):
    """Seated robed figure on a block, knees towards -x; h is its height if it stood."""
    q = lambda x, y, z, r: (x*h, y*h, z*h, r*h); b = .012*h; dy = -.235
    up = [spl("body", [q(0, .50, .04, .100), q(.0, .62, .045, .086), q(-.008, .75, .045, .092)], c), spl("shoulders", [q(-.10, .785, .04, .046), q(0, .80, .045, .052), q(.10, .775, .04, .046)], c, blend=2*b), spl("cloak", [q(.10, .79, .05, .042), q(.03, .66, .105, .038), q(-.07, .54, .10, .044)], c, blend=b*.5)]
    return grp(n, [box("seat", [.05*h, .10*h, .04*h], [.24*h, .20*h, .24*h], c, round=.05), grp("upper", up+fig_top(q, c, b, h, 0), at=[0, dy*h, 0]),
                   spl("lap", [q(.03, .27, .05, .105), q(-.12, .275, .08, .078), q(-.235, .27, .09, .068)], c, blend=b), spl("shin", [q(-.235, .26, .09, .066), q(-.25, .12, .08, .062), q(-.235, 0, .08, .080)], c, blend=b), spl("shin2", [q(-.17, .25, .05, .066), q(-.17, .12, .06, .060), q(-.14, 0, .07, .075)], c, blend=b*.5),
                   spl("fold", [q(-.04, .29, .155, .011), q(-.17, .20, .145, .014), q(-.19, .0, .145, .015)], c, mode="sub", blend=b*.6)], at=at, **k)
def fig_lean(n, l, c, at, **k):
    """Reclining robed figure, l long, legs to +x, leaning on an elbow, head up at the -x end: it fills the corner of a pediment."""
    q = lambda x, y, z, r: (x*l, y*l, z*l, r*l); b = .015*l
    kids = [spl("leg", [q(-.10, .085, .10, .085), q(.20, .15, .13, .066), q(.42, .045, .11, .040), q(.52, .045, .12, .028)], c), spl("leg2", [q(-.10, .08, .06, .08), q(.18, .085, .16, .062), q(.46, .035, .16, .034)], c, blend=b), spl("body", [q(-.12, .09, .09, .088), q(-.24, .19, .09, .078), q(-.31, .28, .09, .078)], c, blend=2*b),
            spl("neck", [q(-.32, .31, .09, .034), q(-.325, .38, .10, .032)], c, blend=b), ball("head", [-.325*l, .425*l, .11*l], [.10*l, .13*l, .115*l], c, blend=b), ball("hair", [-.33*l, .445*l, .095*l], [.125*l, .12*l, .125*l], c),
            spl("arm", [q(-.37, .30, .10, .038), q(-.43, .16, .12, .034), q(-.33, .04, .19, .028)], c, blend=b), spl("arm2", [q(-.25, .30, .13, .036), q(-.13, .23, .19, .031), q(.02, .20, .20, .026)], c, blend=b),
            spl("fold", [q(-.16, .20, .175, .012), q(0, .14, .19, .013), q(.18, .10, .215, .011)], c, mode="sub", blend=b), spl("fold2", [q(-.12, .10, .185, .012), q(.05, .06, .185, .012), q(.24, .04, .21, .010)], c, mode="sub", blend=b)]
    return grp(n, kids, at=at, **k)
@design("temple/pediment")
def _():
    c, d = MARBLE, .215; A = 4.5+d                                            # half length of the frieze face: columns at 0, 3, 6, 9 m
    low = [("f", .035, .02), ("f", .115, .035), ("o", .04, .10, .125), ("f", .115, .27), ("r", .025, .285)]; yh = height(low); xe = A+.285
    rake = [("f", .13, .035), ("o", .04, .10, .125), ("f", .115, .27), ("r", .025, .285), ("h", .05, .285, .32), ("o", .04, .32, .355), ("f", .035, .36)]; hr = height(rake)
    a = math.radians(14.5); run_ = xe+.075; ln = run_/math.cos(a)             # the rake's underside starts at the cornice's end and climbs to the middle
    up = lambda x: (run_-x)*math.tan(a)
    slope_ = grp("right", [grp("rake", [run("mould", ln+1.2, rake, c, d, mirror="z"), grp("dentils", [dentils("row", ln-.4, 24, .10, .080, c, at=[0, .016, d+.035])], mirror="z")], at=[run_/2, yh+up(run_/2), 0], rotate=[0, 0, -math.degrees(a)]),
                           box("plumb_end", [0, 2, 0], [2*run_, 8, 4], c, mode="intersect"), box("on_cornice", [0, yh+2-.003, 0], [30, 4, 4], c, mode="intersect")], mirror="x")
    tymp = grp("tympanum", [grp("half", [box("wall", [2.5, yh+.8, -.04], [5, 1.8, .26], c), grp("under", [box("cut", [0, 1.02, 0], [14, 2, 3], c)], at=[run_/2, yh+up(run_/2), 0], rotate=[0, 0, -math.degrees(a)], mode="sub")], mirror="x")])
    f = yh-.012; z = .085; ya = yh+up(0)+hr/math.cos(a)
    figs = grp("Relief", [fig_stand("centre", up(0)*.93, c, [0, f, z])])
    figs2 = grp("Relief_sides", [fig_stand("side", up(.95)*.90, c, [.82, f, z], turn=-18, lift=0), fig_sit("seated", 1.0, c, [1.72, f, z]), fig_lean("river", 1.35, c, [2.92, f, z])], mirror="x")
    block = lambda nm, x, y, w, h: box(nm, [x, y+h/2, 0], [w, h, .44], c, round=.04)
    pal = lambda nm, x, y, w, h: grp(nm, [grp("two", [palmette("p", w, h, .12, c)], mirror="z")], at=[x, y, 0])
    acro = [block("top_block", 0, ya-.13, .58, .22), pal("Palmette_top", 0, ya+.08, .74, .84), grp("Corner_palmettes", [grp("one", [block("b", xe-.20, yh+hr*.55, .50, .32), pal("p", xe-.20, yh+hr*.55+.31, .54, .62)])], mirror="x")]
    s = [square("Cornice", 4.5+d, low, c, b=d), slope_, tymp, figs, figs2, grp("Akroteria", acro)]
    return one("Mass: a level cornice with returned ends and a triangular wall between two raking cornices. The rake is one straight moulding with dentils, turned 14.5 degrees and cut by the mirror plane, so both meet in a mitre at the top. Figures in deep relief: a standing one in the middle, one standing, one seated and one reclining a side, robed. Three standing palmettes on blocks. For three bays of 3 m (columns at -4.5, -1.5, 1.5, 4.5), set on the entablature.",
        "pediment", ["temple front", "gable", "temple gable", "tympanum"], s, "marble", mount="roof")
@design("temple/ceiling_coffer")
def _():
    a, d = 1.5, .26
    return one("Mass: one slab. Cut: two stepped square recesses. Egg-and-dart in four mitred runs, one radial repeat, corner blocks, a line cut round each step, a rosette in the middle. Faces down, its frame on y = 0, its back flat for the ceiling; copies tile every 1.5 m.",
        "coffer", ["ceiling panel", "ceiling coffer", "ceiling tile", "rosette panel"], [grp("Coffer", [coffer("panel", a, d, MARBLE)], at=[0, d, 0], rotate=[90, 0, 0])], "marble", mount="ceiling")
@design("roofs/roof_tegula")
def _():
    W, dz = 3.0, 2.4; H = dz*math.tan(math.radians(25)); l = math.hypot(dz, H); y = .20
    tiles = tile_roof("Tiles", W, dz, H, at=[0, y, -dz/2])
    wood = grp("Timber", [grp("slope", [box("boards", [0, l/2, -.022], [W, l-.05, .05], OAK), box("rafters", [0, l/2, -.10], [.11, l-.12, .13], OAK, round=.04, repeat=lin(4, sx=.75)), box("board_gaps", [0, l/2, -.047], [W+1, .014, .02], "#4c3423", mode="sub", repeat=lin(1, 9, 1, 0, .28, 0))], at=[0, 0, dz], rotate=[25-90, 0, 0])], at=[0, y, -dz/2])
    return dict(about="Mass: a slope of 25 degrees, 3 m wide, 2.4 m deep. One row of tiles (flat pans, side flanges, half round cover tiles with collars) repeated up the slope, each row lapping over the one below. A palmette antefix closes every cover tile at the eave. Boards and rafters below. Repeats sideways every 3 m (six tiles of .5, joints in the middle of a pan).",
        is_="roof", aka=["tiled roof", "roman roof", "terracotta roof", "roof slope"], layers=[L("Terracotta", [tiles], .85), L("Wood", [wood], .85)], mats={"Terracotta": "roof_tile", "Wood": "lumber"}, mount="roof")
@design("arches/arch_single")
def _(): return one("Mass: a half ring, a drum minus its bore, cut flat on y = 0. Two flat bands stepping forward, a roll and an outer lip, the same on both faces. Eleven wedge stones: one radial seam. A larger keystone. Opening 2.3 m wide, set over an opening in a .5 m wall; ends flat.",
    "arch", ["stone arch", "archway", "round arch", "archivolt"], [arch_ring("Arch", 1.15, 1.5, .54, TRAV)], "travertine", mount="surface")


if __name__ == "__main__":
    for i in sys.argv[1:] or DESIGNS: DESIGNS[i]()
