"""RO_A3: the last 22 Roman architecture types, on classical_kit and the shared parts of ro_h2.  python tools/designs/ro_a3.py [id ...]
Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_a3/nums.json)."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from classical_kit import *
from classical_kit import _bond
from ro_h2 import B, bound, course, ent, dent_row, hole, arch, joints, side_joints, col, spread, vault_coffers

NUMS = ROOT / "_scratch/ro_a3/nums.json"
D, DESIGNS = "roman/architecture/", {}
ENDS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}
MARB = {"material": "marble", "finish": ["carved"]}
CONC, CONC_D, IRON, OAK, BRONZE, GILT = "#b3ab9b", "#8a8375", "#4a4d50", "#6b4a30", "#8a6d3a", "#c39a3c"


def save(path, about, is_, aka, layers, mats, mount="ground", setting=("town",), **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}; (d / "candidates").mkdir(exist_ok=True)
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": list(setting), "mount": mount, "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in mats.items()}, **extra}
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f
def ends(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
def turnY(n, kids, a=90, **k): return grp(n, kids, rotate=[0, a, 0], **k)
def water(at, size, **k): return {"for": "water", "at": at, "size": size, **k}


@design("temple/plinth_statue")
def _():
    c, a = MARBLE, .34
    s = [course("Foot", a, a, [("f", .14, .10), ("r", .06, .095), ("h", .06, .07, .012)], c),
         box("die", [0, .645, 0], [2*a, .80, 2*a], c),
         box("panel_z", [0, .645, a], [.46, .56, .06], deep(c), mode="sub", mirror="z"), box("panel_x", [a, .645, 0], [.06, .56, .46], deep(c), mode="sub", mirror="x"),
         box("field_z", [0, .645, a-.035], [.36, .46, .034], c, mirror="z"), box("field_x", [a-.035, .645, 0], [.034, .46, .36], c, mirror="x"),
         course("Cap", a, a, [("r", .035, .02), ("f", .04, .025), ("o", .06, .025, .09), ("f", .08, .11)], c, at=[0, 1.04, 0]),
         box("top", [0, 1.285, 0], [.78, .065, .78], c, round=.02)]
    return dict(about="Mass: a square die with a moulded base (plinth, roll, hollow) and cap (bead, ovolo, corona) under a top slab. Cut: a sunk panel on all four faces with a raised field. 1.32 m, one stone.",
        is_="plinth", aka=["statue base", "pedestal", "statue plinth", "stone base"], layers=[L("Marble", s, .45)], mats={"Marble": MARB})


@design("orders/column_pier")
def _():
    c, a, H = MARBLE, .36, 3.6
    s = [course("Base", a, a, [("f", .24, .09), ("r", .07, .09), ("f", .03, .05), ("h", .05, .045, .02), ("r", .05, .035)], c),
         box("shaft", [0, 1.82, 0], [2*a, 2.78, 2*a], c),
         cyl("drums", [0, 1.8, 0], .65, .006, dark(c), mode="seam", blend=.012, repeat=lin(ny=2, sy=.92)),
         course("Cap", a, a, [("r", .04, .03), ("f", .09, 0), ("f", .025, .025), ("o", .08, .025, .085), ("f", .09, .10), ("o", .04, .10, .13), ("f", .04, .135)], c, at=[0, 3.195, 0])]
    return dict(about="Mass: a square pier, .72 wide, on a moulded base (plinth, roll, hollow) under a moulded cap. Two seams: three blocks. 3.6 m, the height of the kit's columns, centred on its axis.",
        is_="pier", aka=["square column", "square pillar", "stone post", "pillar"], layers=[L("Marble", s, .45)], mats={"Marble": MARB})


@design("walls/wall_fresco")
def _():
    CREAM, RED, DARK_, OCHRE, WHITE = "#e2d6b8", "#a63a2b", "#3f2b27", "#c8922f", "#eee8d8"
    z = .22                                                        # the painted face; the back stays at -.25
    def panel(n, x, w):
        y, h = 1.62, 1.66
        frame_ = grp(n+"_frame", [box("o", [x, y, z+.006], [w, h, .03], WHITE), box("i", [x, y, z], [w-.11, h-.11, .2], WHITE, mode="sub")])
        return [box(n+"_field", [x, y, z], [w-.10, h-.10, .036], RED, mode="sub"), box(n+"_line", [x, y, z-.018], [w-.24, h-.24, .012], OCHRE),
                box(n+"_inner", [x, y, z-.012], [w-.29, h-.29, .014], RED), frame_]
    body = [box("wall", [0, 1.5, (z-.25)/2], [3, 3, z+.25], CREAM), *panel("left", -1.02, .78), *panel("mid", 0, 1.10), *panel("right", 1.02, .78)]
    motifs = [ball("disc", [1.02, 1.62, z-.012], [.26, .26, .05], OCHRE, mirror="x"), box("lozenge", [0, 1.62, z-.012], [.26, .26, .04], OCHRE, rotate=[0, 0, 45]),
              ball("heart", [0, 1.62, z+.004], [.13, .13, .05], WHITE)]
    dado = [box("dado", [0, .34, z], [3, .68, .07], DARK_), box("dado_panel", [0, .34, z+.035], [.82, .42, .03], RED, mode="sub", repeat=lin(3, sx=1.0)),
            box("dado_cap", [0, .715, z+.01], [3, .07, .10], WHITE)]
    band = [box("ochre", [0, 2.58, z], [3, .16, .05], OCHRE), box("lip_low", [0, 2.49, z+.005], [3, .035, .07], WHITE)]
    cor = [box("bed", [0, 2.73, z], [3, .07, .09], WHITE), dentils("dentils", 3, 20, .09, .11, WHITE, at=[0, 2.765, z]),
           box("corona", [0, 2.90, z+.04], [3, .09, .24], WHITE), box("top", [0, 2.972, z+.06], [3, .056, .29], WHITE)]
    return dict(about="Mass: a wall 3 x 3 m, plastered and painted on the front, plain behind. Cut: three sunk red fields in white stucco frames with an ochre line and a raised emblem. Dark dado with red panels, ochre band, cornice with 20 dentils. Ends flat and square: repeats every 3 m.",
        is_="wall", aka=["painted wall", "fresco wall", "villa wall", "interior wall", "red wall"], layers=[L("Plaster", [*body, *motifs, *dado, *band, *cor], .8)],
        mats={"Plaster": {"material": "plaster", "finish": ["painted"]}}, sockets=ENDS, setting=("town", "home"))


@design("ruins/column_broken")
def _():
    c = MARBLE; r0, r1 = .30, .285
    def snap(n, y, cuts):
        return [box(f"{n}{i}", [x, y+dy+.5, z], [1.4, 1.0, 1.4], c, mode="sub", rotate=[ax, 0, az], round=.02) for i, (x, dy, z, ax, az) in enumerate(cuts)]
    stump = grp("stump", [shaft("Shaft", 1.55, r0, r1, c, flutes=20, plain=(.06, -.1)),
                          *snap("break", 1.42, ((-.30, .0, .0, 8, 28), (.34, -.02, .12, -14, -22), (.05, .04, -.34, -30, 6), (.0, .08, .30, 24, -8)))], at=[0, .27, 0])
    drum = grp("fallen", [grp("lie", [shaft("Drum", .62, r0, r0-.012, c, flutes=20, plain=(-.1, -.1), at=[0, -.31, 0]),
                                      box("chip", [r0, .30, .12], [.24, .26, .5], c, mode="sub", rotate=[20, 30, 40])], rotate=[0, 0, 90])], at=[.72, r0-.012, .28], rotate=[0, 38, 0])
    base = attic_base("Base", r0, c, a=.43, h=.28)
    bits = [box("rubble", [-.48, .075, .30], [.22, .18, .20], c, rotate=[10, 35, 12], round=.15)]
    return dict(about="Mass: an attic base with the stump of a fluted shaft, 20 flutes, snapped off by four tilted cuts. A fallen drum lies on its side with one end against the plinth, a lump of stone by the other side. 1.7 m high.",
        is_="column", aka=["broken column", "ruined pillar", "ruin", "fallen column"], layers=[L("Marble", [base, stump, drum, *bits], .65)], mats={"Marble": {"material": "marble", "condition": ["chipped"]}}, setting=("ruins",))


@design("baths/hypocaust_floor")
def _():
    n, p = 6, .54
    pila = [box("ground", [0, .05, 0], [3.0, .10, 3.0], BRICK_D),
            grp("pilae", [box("foot", [0, .13, 0], [.27, .07, .27], BRICK, repeat=lin(n, 1, n, p, 0, p)), box("stem", [0, .40, 0], [.19, .56, .19], BRICK, repeat=lin(n, 1, n, p, 0, p)),
                          box("neck", [0, .68, 0], [.27, .06, .27], BRICK_L, repeat=lin(n, 1, n, p, 0, p)), box("capital", [0, .74, 0], [.40, .07, .40], BRICK, repeat=lin(n, 1, n, p, 0, p)),
                          box("beds", [0, .40, 0], [3.4, .004, 3.4], BRICK_D, mode="seam", blend=.012, repeat=lin(ny=6, sy=.09))])]
    def broken(c, g):
        """The same jagged corner in slab and paving; g: how much further the paving breaks back."""
        return grp("broken", [box(f"bite{i}", [x, .95, z], [d+g, .6, d+g], c, rotate=[0, t, 0]) for i, (x, z, d, t) in enumerate(((1.55, 1.55, 2.6, 45), (1.5, -.12, .55, 45), (-.12, 1.5, .55, 45), (.62, .66, .50, 20)))], mode="sub")
    slab = [box("concrete", [0, .875, 0], [3.0, .21, 3.0], CONC), broken(CONC_D, 0)]
    tiles = [box("paving", [0, 1.005, 0], [3.0, .06, 3.0], TRAV), box("joint_x", [0, 1.035, 0], [.006, .06, 3.2], TRAV_D, mode="seam", blend=.012, repeat=lin(5, sx=.5)),
             box("joint_z", [0, 1.035, 0], [3.2, .06, .006], TRAV_D, mode="seam", blend=.012, repeat=lin(nz=5, sz=.5)),
             broken(TRAV_D, .05)]
    return dict(about="Mass: a floor slab on 36 brick pillars (pilae: foot tile, stem, neck and a wide capital tile, one repeat each) standing on a brick bed. The floor is concrete under stone paving; a corner is broken away in steps to show the pillars. 3 x 3 m, 1.04 m high.",
        is_="floor", aka=["hypocaust", "heated floor", "underfloor heating", "bath floor", "raised floor"], layers=[L("Brick", pila, .9), L("Concrete", slab, .95), L("Travertine", tiles, .75)],
        mats={"Brick": "brick", "Concrete": "concrete", "Travertine": "travertine"}, setting=("bath",))


@design("baths/flue_tile")
def _():
    c = TERRA; w, h, l = .29, .27, .40
    combs = [grp(f"keys{i}", [grp("lines", [box("comb", [w/2, 0, 0], [.014, .008, .8], TERRA_D)], rotate=[a, 0, 0], repeat=lin(ny=5, sy=.075)),
                              box("face", [w/2, 0, 0], [.02, h*.76, l*.84], TERRA_D, mode="intersect")], at=[0, h/2, 0], mode="sub", mirror="x") for i, a in enumerate((34, -34))]
    s = [box("tile", [0, h/2, 0], [w, h, l], c, round=.04), box("flue", [0, h/2, 0], [w-.055, h-.055, l+.1], TERRA_D, round=.05, mode="sub"), *combs]
    return dict(about="Mass: a box of fired clay, .29 x .27 x .40 m, lying on its side. Cut: the flue right through, open at both ends; crossed combed grooves on both sides to key the plaster.",
        is_="flue_tile", aka=["box tile", "tubulus", "hollow brick", "heating duct", "clay pipe"], layers=[L("Terracotta", s, .9)], mats={"Terracotta": "terracotta"}, mount="surface", setting=("bath",))


@design("baths/plunge_pool")
def _():
    c = MARBLE; X, Z, H = 1.9, 1.5, .95
    body = [box("tank", [0, H/2, 0], [2*X, H, 2*Z], c, round=.01), box("water_room", [0, H/2+.14, 0], [2*X-.62, H, 2*Z-.62], deep(c), mode="sub")]
    inner = [box(f"step_in{i}", [-X+.31+(3-i)*.15, .14+(i+.5)*.19-.01, 0], [(3-i)*.30+.002, .19, 2*Z-.60], c, round=.02) for i in range(3)]
    coping = grp("Coping", [box("o", [0, H+.04, 0], [2*X+.10, .11, 2*Z+.10], c, round=.1), box("i", [0, H, 0], [2*X-.64, 1, 2*Z-.64], c, mode="sub"),
                            box("joints_x", [0, H+.09, 0], [.006, .08, 2*Z+.3], MARBLE_D, mode="seam", blend=.012, repeat=lin(4, sx=.92)),
                            box("joints_z", [0, H+.09, 0], [2*X+.3, .08, .006], MARBLE_D, mode="seam", blend=.012, repeat=lin(nz=3, sz=.9))])
    step = [box("outer_step", [0, .16, Z+.24], [2*X+.10, .32, .52], c, round=.03), box("outer_joints", [0, .32, Z+.30], [.006, .2, .6], MARBLE_D, mode="seam", blend=.012, repeat=lin(3, sx=1.2))]
    plate = [box("foot", [0, .06, 0], [2*X+.08, .12, 2*Z+.08], c, round=.05), box("floor_joints", [0, .14, 0], [.006, .05, 2*Z-.6], MARBLE_D, mode="seam", blend=.012, repeat=lin(5, sx=.55))]
    return dict(about="Mass: a square marble tank with thick walls under a rounded coping of jointed slabs. Cut: the basin, open and empty. Three steps go down into it along the left side; one broad step runs along the front outside. Water socket. 3.9 x 3.6 x 1.04 m.",
        is_="pool", aka=["plunge bath", "bath", "bathing pool", "marble pool", "frigidarium"], layers=[L("Marble", [*body, *inner, coping, *step, *plate], .35)], mats={"Marble": "marble"}, setting=("bath",),
        sockets={"water": water([0, .80, 0], 2.8)})


@design("baths/latrine_bench")
def _():
    c = MARBLE; W = 3.0; xs = lin(5, sx=.58)
    keyholes = lambda col_: [cyl("hole", [0, .5, -.06], .125, .5, col_, mode="sub", repeat=xs), box("slot", [0, .42, .20], [.085, .48, .50], col_, mode="sub", repeat=xs)]
    seat = [box("seat", [0, .50, -.02], [W, .10, .60], c, round=.02), box("front", [0, .345, .235], [W, .23, .07], c), *keyholes(deep(c)),
            box("seat_joints", [0, .55, -.02], [.006, .06, .7], MARBLE_D, mode="seam", blend=.012, repeat=lin(2, sx=1.16)),
            box("splash", [0, .66, -.33], [W, .30, .09], c, round=.02)]
    stone_ = [box("floor", [0, .06, .14], [W, .12, 1.12], TRAV), box("gutter", [0, .12, .52], [W+.2, .11, .15], TRAV_D, mode="sub"),
              box("paving", [0, .12, .52], [.008, .06, .7], TRAV_D, mode="seam", blend=.012, repeat=lin(4, sx=.75)),
              box("support", [0, .28, -.05], [.14, .36, .56], TRAV, round=.02, repeat=lin(6, sx=.572)), box("backing", [0, .30, -.335], [W, .48, .08], TRAV)]
    return dict(about="Mass: a marble seat slab with a front board on six stone supports, and a low splash back against the wall. Cut: five keyholes, a round hole on top with a slot running over the front edge and down the board. In the stone floor in front, the washing gutter, running out through both ends. 3 m long, ends flat: repeats every 3 m.",
        is_="latrine", aka=["toilet", "public toilet", "latrine bench", "stone bench", "lavatory"], layers=[L("Marble", seat, .4), L("Travertine", stone_, .8)], mats={"Marble": "marble", "Travertine": "travertine"},
        setting=("bath", "town"), sockets={"water": water([0, .09, .52], .12)})


@design("amphitheatre/vomitorium")
def _():
    c = TRAV; X, w, sp = 2.4, 1.25, 2.1; zf, zb = .75, -2.4
    front = grp("Front", [B("wall", -X, X, 0, 4.2, zf-.6, zf, c), grp("face", [*_bond("b", 2*X, 4.2, 0, .46, .96, .3, .025, .025, TRAV_D, "z")[0]], at=[0, 0, zf-.3], mode="sub"),
                          hole("opening", w, -.5, sp, 6, c)])
    cap = [B("coping", -X-.06, X+.06, 4.17, 4.40, zf-.66, zf+.06, c, round=.05)]
    ring_ = arch("Arch", w, w+.48, .6, c, [0, sp, zf-.30], stones=13, key=1.1, out=.04)
    back = grp("Passage", [grp("rows", [B("r1", -X, X, 0, 3.90, -.75, zf-.55, c), B("r2", -X, X, 0, 3.64, -1.6, -.74, c), B("r3", -X, X, 0, 3.40, zb, -1.59, c)]),
                           side_joints("sides", -zb+zf, 3.4, 0, .46, .96, X, c, .025, .025), hole("tunnel", w, -.5, sp, 8, c)])
    slope_ = math.degrees(math.atan(.8/1.7))
    cheek = grp("Cheeks", [B("block", w, X, 0, 1.9, zf-.1, 2.6, c),
                           grp("cut", [box("above", [(w+X)/2, 1.0, 0], [2.0, 2.0, 4.0], c)], at=[0, 1.35, 1.68], rotate=[slope_*.62, 0, 0], mode="sub"),
                           box("beds", [(w+X)/2, .5, 1.7], [1.4, .006, 2.2], TRAV_D, mode="seam", blend=.022, repeat=lin(ny=2, sy=.46)),
                           box("heads", [(w+X)/2, .25, 1.7], [1.4, .46, .006], TRAV_D, mode="seam", blend=.022, repeat=lin(nz=2, sz=.8))], mirror="x")
    floor = [B("floor", -w-.05, w+.05, 0, .07, zb, 2.6, c), box("slabs_z", [0, .08, .1], [2*w, .05, .006], TRAV_D, mode="seam", blend=.016, repeat=lin(nz=6, sz=.8)),
             box("slabs_x", [0, .08, .1], [.006, .05, 5.0], TRAV_D, mode="seam", blend=.016, repeat=lin(2, sx=.85))]
    return dict(about="Mass: a thick front wall of big blocks with a coping, and behind it the passage, its top stepping down in three seat rows. Cut: a round-headed tunnel right through. Arch of wedge stones with a keystone on the front. Two low ramped walls flank the way in; paved floor. 4.8 wide, 5 deep, 4.4 high.",
        is_="entrance", aka=["vomitorium", "tunnel entrance", "arena entrance", "vaulted passage", "gateway"], layers=[L("Travertine", [bound("Body", [front, *cap, ring_, back, cheek, grp("Paving", floor)], X+.1, 0, 4.45, zb, 2.6, c)], .85)],
        mats={"Travertine": "travertine"}, setting=("arena",))


def wedge(n, half, y, ang, c, h=20):
    """Cuts that lean in both faces of +-x and +-z, from half width `half` at height y, `ang` degrees from upright."""
    one_ = lambda nm: grp(nm, [box("out", [2, 0, 0], [4, h, 6], c)], at=[half, y, 0], rotate=[0, 0, ang])
    return [grp(n+"_x", [one_("lean")], mirror="x", mode="sub"), grp(n+"_z", [grp("turn", [one_("lean")], mirror="x")], rotate=[0, 90, 0], mode="sub")]
@design("monuments/obelisk_spina")
def _():
    GRAN, GRAN_D = "#a5604f", "#7c4438"; c = TRAV
    steps = [box(f"step{i}", [0, .14+.26*i, 0], [s, .28, s], c, round=.01) for i, s in enumerate((2.8, 2.25, 1.7))]
    ped = [course("Pedestal_base", .60, .60, [("f", .12, .10), ("r", .08, .09), ("h", .08, .07, .01)], c, at=[0, .78, 0]), box("die", [0, 1.56, 0], [1.2, 1.02, 1.2], c),
           box("panel_z", [0, 1.55, .6], [.86, .70, .08], deep(c), mode="sub", mirror="z"), box("panel_x", [.6, 1.55, 0], [.08, .70, .86], deep(c), mode="sub", mirror="x"),
           course("Pedestal_cap", .60, .60, [("r", .05, .03), ("o", .08, .03, .12), ("f", .10, .14)], c, at=[0, 2.05, 0])]
    y0, y1 = 2.27, 7.55; b0, b1 = .43, .30; a = math.degrees(math.atan((b0-b1)/(y1-y0)))
    shaft_ = bound("Needle", [box("stone", [0, (y0+y1)/2, 0], [2*b0, y1-y0, 2*b0], GRAN), *wedge("taper", b0, y0, a, GRAN_D)], b0, y0, y1, -b0, b0, GRAN)
    tip = bound("Point", [box("stone", [0, y1+.29, 0], [2*b1+.02, .60, 2*b1+.02], GILT), *wedge("point", b1+.01, y1, 29, GILT)], b1+.02, y1-.01, y1+.58, -b1-.02, b1+.02, GILT)
    return dict(about="Mass: three square steps, a moulded pedestal with a sunk panel on each face, and a needle of red granite, square, tapering from .86 to .60, under a gilt pyramidion. No writing. 8.1 m.",
        is_="obelisk", aka=["monument", "needle", "stone pillar", "egyptian obelisk"], layers=[L("Travertine", [*steps, *ped], .8), L("Granite", [shaft_], .4), L("Gold", [tip], .25, 1)],
        mats={"Travertine": "travertine", "Granite": "granite", "Gold": {"material": "bronze", "finish": ["gilded"]}}, setting=("arena", "town"))


@design("arches/aqueduct_arch_tier")
def _():
    c = TRAV; X, T, w, sp = 3.0, .70, 2.25, 3.25; y2 = 6.05; ws, sps = .65, 7.45
    low = grp("Lower", [B("wall", -X, X, 0, y2+.02, -T, T, c), joints("joints", 2*X, y2, 0, .55, 1.2, T, c, .03, .03), hole("opening", w, -.5, sp, 4, c)])
    a = arch("Arch", w, w+.55, 2*T, c, [0, sp, 0], stones=17, key=1.1, out=.04)
    imp = grp("Imposts", [grp("one", [B("a", w-.10, X, sp-.24, sp-.10, -T-.06, T+.06, c), B("b", w-.16, X, sp-.11, sp+.01, -T-.12, T+.12, c)])], mirror="x")
    foot = grp("Feet", [grp("one", [B("plinth", w-.10, X, 0, .34, -T-.10, T+.10, c, round=.02)])], mirror="x")
    str1 = [B("string", -X, X, y2, y2+.14, -T-.10, T+.10, c), B("string_top", -X, X, y2+.13, y2+.28, -T-.18, T+.18, c)]
    T2 = .60
    up = grp("Upper", [B("wall", -X, X, y2+.25, 8.55, -T2, T2, c), joints("joints", 2*X, 2.3, y2+.28, .38, .75, T2, c, .025, .025),
                       grp("openings", [hole("opening", ws, y2+.28, sps, 4, c)], repeat=lin(3, sx=2.0), mode="sub")])
    small = grp("Small_arches", [arch("Arch", ws, ws+.28, 2*T2, c, [0, sps, 0], stones=9, key=1.0, out=.03)], repeat=lin(3, sx=2.0))
    str2 = [B("cornice", -X, X, 8.52, 8.66, -T2-.08, T2+.08, c), B("cornice_top", -X, X, 8.65, 8.78, -T2-.16, T2+.16, c)]
    chan = grp("Channel", [B("trough", -X, X, 8.76, 9.45, -.62, .62, c), B("lids", -X, X, 9.40, 9.55, -.70, .70, c, round=.03),
                           B("water_way", -X-.2, X+.2, 9.02, 9.8, -.36, .36, TRAV_D, mode="sub"), box("slab_joints", [0, 9.55, 0], [.01, .12, 1.8], TRAV_D, mode="seam", blend=.02, repeat=lin(5, sx=1.0))])
    return dict(about="One bay of an aqueduct, 6 m from pier axis to pier axis, 9.55 m high. Mass: a wall of big blocks in two tiers. Cut: one great arch below, three small ones above, the open water channel along the top. Arches of wedge stones, moulded imposts, two projecting string courses. The piers are cut on their axis at x = -3 and 3: a copy 6 m further completes them.",
        is_="aqueduct", aka=["aqueduct arch", "arches", "water bridge", "viaduct"], layers=[L("Travertine", [bound("Bay", [low, a, imp, foot, *str1, up, small, *str2, chan], X, 0, 9.56, -.95, .95, c)], .85)],
        mats={"Travertine": "travertine"}, sockets={**ends(3.0), "water": water([0, 9.25, 0], .7)})


@design("arches/arch_bridge")
def _():
    c = TRAV; X, T, w, sp = 4.0, 1.5, 3.0, .45; top, end = 4.35, 3.85; rise = top-end; R = (X*X+rise*rise)/(2*rise); yc = top-R
    disc = lambda n, r, d, col_, **k: cyl(n, [0, yc, 0], r, d, col_, axis="z", **k)
    body = grp("Body", [B("block", -X, X, 0, top, -T, T, c), disc("hump", R, 2*T+1, c, mode="intersect"), joints("joints", 2*X, 4.4, 0, .44, .9, T, c, .03, .03), hole("opening", w, -.5, sp, 6, c)])
    a = arch("Arch", w, w+.50, 2*T, c, [0, sp, 0], stones=19, key=1.0, out=.05)
    def band(n, r0, r1, z0, z1, col_):
        return grp(n, [disc("o", r1, z1-z0, col_), disc("i", r0, 3, col_, mode="sub"), B("clip", -X, X, 2.5, 6, -1, 1, col_, mode="intersect")], at=[0, 0, (z0+z1)/2], mirror="z")
    par = [band("Parapet", R-.02, R+.62, T-.28, T+.02, c), band("Coping", R+.60, R+.76, T-.34, T+.10, c), band("String", R-.20, R-.06, T-.05, T+.12, c),
           grp("Parapet_joints", [box("j", [0, end+.3, T-.13], [.012, 1.9, .5], TRAV_D, repeat=lin(9, sx=.9))], mode="sub", mirror="z")]
    cw = grp("Cutwaters", [grp("one", [grp("prow", [box("pier", [0, 1.1, 0], [1.4, 2.2, 1.4], c, rotate=[0, 45, 0]), box("cap", [0, 2.28, 0], [1.56, .18, 1.56], c, rotate=[0, 45, 0]),
                                                     box("cap2", [0, 2.45, 0], [1.04, .18, 1.04], c, rotate=[0, 45, 0]), box("beds", [0, 1.1, 0], [2.4, .006, 2.4], TRAV_D, mode="seam", blend=.024, repeat=lin(ny=4, sy=.46))], at=[X, 0, T])])], mirror="xz")
    return dict(about="One span of a stone bridge, 8 m from pier axis to pier axis, 3 m wide. Mass: a block with a slightly humped deck. Cut: one round arch right through, block joints. Arch ring of wedge stones, a string course, parapets with a coping that follow the hump, pointed cutwaters with stepped caps at the piers. Ends cut through the pier axes: repeats every 8 m.",
        is_="bridge", aka=["stone bridge", "arch bridge", "roman bridge", "river crossing"], layers=[L("Travertine", [bound("Span", [body, a, *par, cw], X, 0, 5.2, -2.5, 2.5, c)], .85)],
        sockets=ends(4.0), mats={"Travertine": "travertine"}, setting=("road", "town"))


@design("arches/arch_gate")
def _():
    X, T, w, sp = 2.3, .40, 1.2, 2.75; c = BRICK; m = MARBLE
    brick = grp("Body", [*brickwork(2*X, 4.25, 2*T, c, course=.107, length=.42, proud=0), hole("opening", w, -.5, sp, 3, c)])
    ring_ = grp("Voussoirs", [arch_ring("ring", w, w+.42, 2*T+.08, BRICK_L, stones=25, key=0, steps=0, at=[0, sp, 0])])
    order = grp("Columns", [grp("one", [col("column", 3.6, .19, m, "ionic", at=[1.82, .65, T+.12]),
                                       course("pedestal", .27, .27, [("f", .14, .05), ("f", .40, 0), ("f", .11, .05)], m, at=[1.82, 0, T+.12])])], mirror="xz")
    trim = [grp("Imposts", [grp("one", [B("a", w-.06, X+.02, sp-.20, sp-.09, -T-.06, T+.06, m), B("b", w-.12, X+.05, sp-.10, sp, -T-.10, T+.10, m)])], mirror="x"),
            grp("Keystone", [box("key", [0, sp+w+.22, 0], [.30, .52, 2*T+.24], m, round=.06)]),
            course("Entablature", X+.05, T+.32, ent(.65, .22), m, at=[0, 4.22, 0], flat=True), dent_row("Dentils", 2*X, .65, .22, T+.32, 4.22, m, 30),
            B("blocking", -X-.05, X+.05, 4.86, 5.05, -T-.20, T+.20, m, round=.02)]
    return dict(about="Mass: a brick gate 4.6 wide and .8 thick. Cut: a round-headed opening right through, the joints of the long bricks. A ring of brick voussoirs; marble imposts and keystone; on both faces two engaged Ionic columns on pedestals carry a marble entablature with dentils. 5 m high, mirrored in x and z.",
        is_="arch", aka=["gate", "gateway", "city gate", "brick arch", "archway"], layers=[L("Brick", [brick, ring_], .9), L("Marble", [order, *trim], .45)], mats={"Brick": "brick", "Marble": MARB})


@design("arches/vault_barrel")
def _():
    ri, ro, sp, L_ = 2.0, 2.45, 2.3, 1.5; c = BRICK
    wall = grp("Walls", [turnY("turn", brickwork(2*L_, sp+.02, .75, c, course=.115, length=.5, proud=6))], mirror="x")
    wall["children"][0]["at"] = [ri+.375, 0, 0]
    rings = grp("End_arches", [grp("ring", [cyl("o", [0, 0, 0], ro+.02, .18, c, axis="z"), cyl("i", [0, 0, 0], ri, 1, c, axis="z", mode="sub"), box("upper", [0, 2, 0], [6, 4, 1], c, mode="intersect"),
                                            grp("joints", [box("j", [0, 0, 0], [.014, .6, .5], BRICK_D, repeat=rad(52, (ri+ro)/2, "z"))], mode="sub")], at=[0, sp, L_-.09])], mirror="z")
    shell = grp("Vault", [cyl("o", [0, sp, 0], ro, 2*L_-.34, CONC, axis="z"), cyl("i", [0, sp, 0], ri, 5, CONC, axis="z", mode="sub"), B("upper", -3, 3, sp, 6, -2, 2, CONC, mode="intersect"),
                          vault_coffers(ri, sp, 2*L_-.34, CONC, n=9, nz=4),
                          box("lifts", [0, sp, 0], [8, 8, .008], CONC_D, mode="seam", blend=.02, repeat=lin(nz=3, sz=.66))])
    imp = grp("Imposts", [grp("one", [B("band", ri-.09, ri+.81, sp-.14, sp+.02, -L_, L_, TRAV), B("lip", ri-.05, ri+.78, sp-.24, sp-.13, -L_, L_, TRAV)])], mirror="x")
    plinth_ = grp("Plinths", [grp("one", [B("p", ri-.05, ri+.80, 0, .26, -L_, L_, TRAV)])], mirror="x")
    return dict(about="One bay of a barrel vault, 3 m long, 4 m wide inside. Mass: two brick walls and a half round shell of concrete over them. Cut: square coffers in rows inside the vault, the brick joints. A brick arch at each end, stone imposts and plinths. Ends flat and square: repeats every 3 m along its length.",
        is_="vault", aka=["barrel vault", "tunnel", "arched roof", "vaulted passage", "corridor"], layers=[L("Brick", [wall, rings], .9), L("Concrete", [shell], .95), L("Travertine", [imp, plinth_], .8)],
        mats={"Brick": "brick", "Concrete": "concrete", "Travertine": "travertine"}, setting=("town", "bath"))


@design("arches/vault_groin")
def _():
    X, ri, ro, sp = 3.0, 2.3, 2.94, 2.9; c = TRAV
    pier = grp("Piers", [grp("one", [B("shaft", 2.28, 2.98, 0, sp-.2, 2.28, 2.98, c),
                                    course("base", .35, .35, [("f", .26, .02), ("h", .06, .02, .0)], c, at=[2.63, 0, 2.63]),
                                    course("cap", .35, .35, [("f", .06, .02), ("o", .08, .0, .05), ("f", .10, .02)], c, at=[2.63, sp-.22, 2.63]),
                                    box("beds", [2.63, 1.4, 2.63], [.9, .006, .9], TRAV_D, mode="seam", blend=.02, repeat=lin(ny=3, sy=.62))])], mirror="xz")
    L_ = 2*X-.36
    cy = lambda n, r, l, ax, **k: cyl(n, [0, sp, 0], r, l, CONC, axis=ax, **k)
    shell = grp("Vault", [cy("o_z", ro, L_, "z"), cy("o_x", ro, L_, "x"), cy("i_z", ri, 9, "z", mode="sub"), cy("i_x", ri, 9, "x", mode="sub"),
                          B("upper", -X, X, sp, 8, -X, X, CONC, mode="intersect")])
    face = lambda: grp("ring", [cyl("o", [0, 0, 0], X, .2, BRICK, axis="z"), cyl("i", [0, 0, 0], ri, 1, BRICK, axis="z", mode="sub"), box("upper", [0, 2, 0], [7, 4, 1], BRICK, mode="intersect"),
                                grp("joints", [box("j", [0, 0, 0], [.018, .8, .5], BRICK_D, repeat=rad(56, (ri+X)/2, "z"))], mode="sub")], at=[0, sp, X-.1])
    rings = [grp("Front_back", [face()], mirror="z"), grp("Sides", [grp("turn", [face()], mirror="z")], rotate=[0, 90, 0])]
    return dict(about="One square bay of a groin vault, 6 m each way. Mass: four stone piers in the corners; two half round shells of concrete crossing over them, so the vaults meet in diagonal groins. A brick arch on each of the four faces. Outer faces of piers and arches on the bay's edges: repeats both ways every 6 m.",
        is_="vault", aka=["groin vault", "cross vault", "vaulted hall", "arched roof", "bath hall"], layers=[L("Travertine", [pier], .8), L("Concrete", [shell], .95), L("Brick", rings, .9)],
        mats={"Travertine": "travertine", "Concrete": "concrete", "Brick": "brick"}, setting=("town", "bath"))


@design("orders/arcade_two_storey")
def _():
    c, m = TRAV, MARBLE; X, T, w, sp = 4.5, .28, 1.24, 3.1
    three = lambda n, kid, **k: grp(n, [kid], repeat=lin(3, sx=3.0), **k)
    floor = [B("step", -X, X, 0, .14, -.62, .62, c), B("floor", -X, X, .13, .28, -.50, .50, c), box("slab_joints", [0, .28, 0], [.008, .08, 1.3], TRAV_D, mode="seam", blend=.016, repeat=lin(8, sx=1.0))]
    low = grp("Arcade_wall", [B("wall", -X, X, sp, 4.85, -T, T, c), three("openings", hole("opening", w, sp-1, sp, 3, c), mode="sub")])
    arches = three("Arches", arch("Arch", w, w+.25, 2*T, c, [0, sp, 0], stones=11, key=.9, out=.04))
    up = grp("Upper_wall", [B("wall", -X, X, 5.3, 7.65, -T+.02, T-.02, c), three("openings", hole("window", .56, 5.75, 6.75, 3, c), mode="sub")])
    wins = three("Window_arches", arch("Arch", .56, .76, 2*T-.04, c, [0, 6.75, 0], stones=9, key=1.0, out=.03))
    sills = three("Sills", grp("s", [B("sill", -.82, .82, 5.63, 5.76, -T-.05, T+.05, c), B("jamb_l", -.76, -.56, 5.75, 6.76, -T-.01, T+.01, c), B("jamb_r", .56, .76, 5.75, 6.76, -T-.01, T+.01, c)]))
    pil = grp("Pilasters", [grp("one", [B("shaft", -.17, .17, 5.55, 7.45, -T-.06, T+.06, m), B("foot", -.22, .22, 5.28, 5.56, -T-.10, T+.10, m), B("cap", -.22, .22, 7.42, 7.66, -T-.11, T+.11, m)])], repeat=lin(4, sx=3.0))
    cols = spread("Columns", col("column", sp-.28, .18, m, "tuscan"), lin(4, sx=3.0), at=[0, .28, 0])
    ent1 = [course("Entablature", X, T+.06, ent(.50, .16), c, at=[0, 4.82, 0], flat=True), dent_row("Dentils", 2*X, .50, .16, T+.06, 4.82, c, 54)]
    top = [course("Cornice", X, T, [("f", .14, .02), ("f", .06, .05), ("o", .10, .07, .16), ("f", .12, .22), ("f", .08, .10)], c, at=[0, 7.63, 0], flat=True)]
    return dict(about="Three bays of a two-storey arcade, 3 m each, 8.1 m high. Below: Tuscan marble columns carry round arches of wedge stones under an entablature with dentils. Above: an arched window in each bay between flat marble pilasters, under a cornice. The end columns and pilasters are cut on their axis at x = -4.5 and 4.5: repeats every 3 m.",
        is_="arcade", aka=["arches", "loggia", "clerestory", "two storey facade", "colonnade"], layers=[L("Travertine", [bound("Walls", [*floor, low, arches, up, wins, sills, *ent1, *top], X, 0, 8.15, -.85, .85, c)], .8), L("Marble", [bound("Orders", [cols, pil], X, .25, 7.7, -.6, .6, m)], .45)],
        mats={"Travertine": "travertine", "Marble": MARB}, sockets={"left": {"joins": "wall", "at": [-X, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [X, 0, 0], "dir": [1, 0, 0]}})


@design("temple/podium")
def _():
    c = TRAV; X, z0, z1, H = 4.5, -3.4, 2.0, 1.8; sx, cx = 2.6, 3.55; ze = 3.9
    PL = [("f", .22, .14), ("r", .09, .13), ("h", .09, .10, .01)]; CAP = [("r", .05, .03), ("o", .09, .03, .12), ("f", .12, .15)]
    def blk(n, x, z, a, b):
        return grp(n, [box("die", [0, H/2, 0], [2*a, H, 2*b], c), square("plinth", a, PL, c, b=b), square("cap", a, CAP, c, b=b, at=[0, H-height(CAP), 0])], at=[x, 0, z])
    body = blk("Body", 0, (z0+z1)/2, X-.15, (z1-z0)/2)
    cheeks = grp("Cheeks", [grp("one", [blk("cheek", cx, (ze+z1)/2-.1, .70, (ze-z1)/2+.1), box("panel", [cx, .92, ze], [.90, .80, .10], deep(c), mode="sub")])], mirror="x")
    n = 9; h = H/n; run_ = (ze-z1)/n
    stairs = [B(f"step{i}", -sx-.3, sx+.3, i*h-.002 if i else 0, (i+1)*h, z1-.1, ze-i*run_, MARBLE, round=.02) for i in range(n)]
    paving_ = [B("paving", -X+.15, X-.15, H-.03, H+.04, z0+.05, z1+.02, MARBLE), box("joint_x", [0, H+.04, -.7], [.01, .05, 5.6], MARBLE_D, mode="seam", blend=.022, repeat=lin(7, sx=1.1)),
               box("joint_z", [0, H+.04, -.7], [8.8, .05, .01], MARBLE_D, mode="seam", blend=.022, repeat=lin(nz=4, sz=1.1))]
    die = grp("Blocks", [box("beds", [0, .93, (z0+z1)/2], [2*X-.24, .008, z1-z0+.06], TRAV_D, mode="seam", blend=.024)])
    body["children"] += [box("upright_x", [0, .93, 0], [.008, 1.0, 9], TRAV_D, mode="seam", blend=.024, repeat=lin(6, sx=1.4)),
                         box("upright_z", [0, .93, 0], [12, 1.0, .008], TRAV_D, mode="seam", blend=.024, repeat=lin(nz=3, sz=1.4)), box("bed", [0, .93, 0], [12, .008, 9], TRAV_D, mode="seam", blend=.024)]
    return dict(about="Mass: a solid podium 9 x 5.4 m, 1.8 m high, with a moulded plinth and cap all round and jointed blocks. In front a flight of nine marble steps between two cheek walls with the same mouldings and a sunk panel. Marble paving on top: the temple's columns stand on it. 7.6 m deep over all.",
        is_="podium", aka=["temple base", "platform", "temple steps", "stairs", "dais"], layers=[L("Travertine", [body, cheeks], .8), L("Marble", [*stairs, grp("Paving", paving_)], .45)], mats={"Travertine": "travertine", "Marble": "marble"}, setting=("temple",))


@design("town/peristyle_bay")
def _():
    c = MARBLE; X = 1.5; y0 = .22
    base = [B("step", -X, X, 0, .10, -.46, .46, c, round=.02), B("stylobate", -X, X, .09, y0, -.36, .36, c), box("joints", [0, .2, 0], [.008, .1, 1.0], MARBLE_D, mode="seam", blend=.014, repeat=lin(3, sx=1.0))]
    cols = grp("Columns", [grp("one", [col("column", 3.6, .225, c, "corinthian", flutes=16, at=[X, y0, 0])])], mirror="x")
    bal = [grp("Balusters", [baluster("b", .66, .085, c, at=[0, y0-.005, 0])], repeat=lin(8, sx=.29)), B("rail", -1.33, 1.33, y0+.64, y0+.76, -.11, .11, c, round=.1)]
    yt = y0+3.6
    en = [course("Entablature", X, .25, ent(.62, .24), c, at=[0, yt, 0], flat=True), dent_row("Dentils", 2*X, .62, .24, .25, yt, c, 20)]
    return dict(about="One bay of a peristyle: two fluted Corinthian columns on a two-step stylobate carry an entablature with dentils; a low balustrade of eight turned balusters between them. Columns whole, centred at x = -1.5 and 1.5; stylobate and entablature cut on their axes: a copy 3 m further shares a column and continues every line. 4.44 m.",
        is_="colonnade", aka=["peristyle", "columns", "balustrade", "courtyard colonnade", "portico"], layers=[L("Marble", [*base, cols, *bal, *en], .45)], sockets=ends(1.5), mats={"Marble": MARB}, setting=("town", "garden"))


# ---- portico and its corner: front columns on z = 0, roof rising to the back, eave at z = .55
ZR, ZE, YE, YR = -1.05, .55, 4.00, 4.65
ANG = math.degrees(math.atan((YR-YE)/(ZE-ZR)))
def slab_on_slope(n, x0, x1, off, th, c, ze=ZE, **k):
    """A board lying under the tile plane, `off` below it, th thick."""
    l = math.hypot(ze-ZR, (ze-ZR)*(YR-YE)/(ZE-ZR)); a = math.radians(ANG); zm = (ZR+ze)/2; ym = YR-(zm-ZR)*math.tan(a); d = off+th/2
    return box(n, [(x0+x1)/2, ym-d*math.cos(a), zm-d*math.sin(a)], [x1-x0, th, l], c, rotate=[round(ANG, 3), 0, 0], **k)
def arm(x0, x1):
    """Lean-to from x0 to x1 (x1-x0 a multiple of .5): (marble beam, tiles, timber)."""
    W = x1-x0; mx = (x0+x1)/2
    tiles = [tile_roof("Tiles", W, ZE-ZR, YR-YE, at=[mx, YE, ZR])]
    wood = [slab_on_slope("boards", x0, x1, -.004, .05, OAK),
            grp("rafters", [slab_on_slope("rafter", -.05, .05, .045, .10, OAK, ze=ZE-.03)], at=[mx, 0, 0], repeat=lin(round(W/.5), sx=.5)),
            B("wall_plate", x0, x1, 4.36, 4.52, -1.02, -.86, OAK)]
    return tiles, wood
def beam(x0, x1):
    return [B("architrave", x0, x1, 3.75, 3.99, -.22, .22, MARBLE), B("taenia", x0, x1, 3.98, 4.06, -.26, .26, MARBLE), B("frieze", x0, x1, 4.05, 4.10, -.20, .20, MARBLE)]
def tuscan(n, x, z): return column(n, "tuscan", 3.6, MARBLE, r0=.225, r1=.20, at=[x, .15, z])
@design("town/portico_bay")
def _():
    X = 1.5; tiles, wood = arm(-X, X)
    base = [B("stylobate", -X, X, 0, .16, -.40, .40, MARBLE, round=.02), box("joints", [0, .16, 0], [.008, .1, 1.0], MARBLE_D, mode="seam", blend=.014, repeat=lin(2, sx=1.0))]
    cols = grp("Columns", [grp("one", [tuscan("column", X, 0)])], mirror="x")
    return dict(about="One bay of a portico: two Tuscan columns on a stylobate carry a marble beam and a lean-to roof of tiles and cover tiles on oak rafters and boards, its back resting on an oak wall plate. Columns whole, centred at x = -1.5 and 1.5; stylobate, beam and roof cut on their axes: repeats every 3 m.",
        is_="portico", aka=["colonnade", "porch", "veranda", "covered walkway", "stoa"], layers=[L("Marble", [*base, cols, *beam(-X, X)], .45), L("Terracotta", [bound("Roof", tiles, X, 3.8, 5.0, -1.1, .7, TERRA)], .85), L("Wood", wood, .7)],
        sockets=ends(1.5), mats={"Marble": MARB, "Terracotta": "terracotta", "Wood": "oak"}, setting=("town", "home"))


@design("town/peristyle_corner")
def _():
    shift = [-.975, 0, -.975]
    def half(n, c, a):
        """Keeps one side of the diagonal valley."""
        return box(n, [3*math.cos(math.radians(a)), 4.3, -3*math.sin(math.radians(a))], [6, 2.4, 11], c, rotate=[0, a, 0], mode="intersect")
    ta, wa = arm(-1.5, 3.0); tb, wb = arm(-3.0, 1.5)
    tiles = [grp("Roof_x", [*ta, half("valley", TERRA, 45)]), grp("Roof_z", [grp("turn", tb, rotate=[0, 90, 0]), half("valley", TERRA, -135)])]
    wood = [grp("Timber_x", [*wa, half("valley", OAK, 45)]), grp("Timber_z", [grp("turn", wb, rotate=[0, 90, 0]), half("valley", OAK, -135)])]
    st = [B("stylobate_x", -.40, 3.0, 0, .16, -.40, .40, MARBLE, round=.02), B("stylobate_z", -.40, .40, 0, .158, -.40, 3.0, MARBLE, round=.02),
          box("joints_x", [1.5, .16, 0], [.008, .1, 1.0], MARBLE_D, mode="seam", blend=.014, repeat=lin(2, sx=1.0)), box("joints_z", [0, .16, 1.5], [1.0, .1, .008], MARBLE_D, mode="seam", blend=.014, repeat=lin(nz=2, sz=1.0))]
    cols = [tuscan("column_corner", 0, 0), tuscan("column_x", 3.0, 0), tuscan("column_z", 0, 3.0)]
    beams = [*beam(-.22, 3.0), grp("Beam_z", beam(-3.0, .22), rotate=[0, 90, 0])]
    return dict(about="An inner corner of the portico: three Tuscan columns, one in the angle and one 3 m along each arm, carry marble beams and two lean-to roofs that meet in a diagonal valley, the courtyard inside the angle. Arms end flat on the outer column axes, where a portico bay continues with the same columns, beam, rafters and tiles.",
        is_="colonnade", aka=["portico corner", "peristyle corner", "cloister corner", "courtyard corner", "porch"],
        layers=[L("Marble", [grp("Stone", [*st, *cols, *beams], at=shift)], .45), L("Terracotta", [grp("Roof", tiles, at=shift)], .85), L("Wood", [grp("Timber", wood, at=shift)], .7)],
        mats={"Marble": MARB, "Terracotta": "terracotta", "Wood": "oak"}, setting=("town", "home"))


@design("town/fountain_basin")
def _():
    c = MARBLE
    basin = [turned("plinth", [("f", .10, 2.05), ("r", .07, 2.02), ("h", .06, 1.99, 1.92)], c),
             cyl("drum", [0, .41, 0], 1.92, .40, c), turned("rim", [("o", .08, 1.92, 2.04), ("f", .09, 2.07)], c, at=[0, .58, 0]),
             cyl("hollow", [0, .66, 0], 1.72, .96, deep(c), mode="sub"),
             box("panels", [0, .40, 0], [.60, .24, .10], deep(c), mode="sub", repeat=rad(12, 1.93)),
             box("rim_joints", [0, .76, 0], [.012, .08, .5], MARBLE_D, mode="seam", blend=.016, repeat=rad(12, 1.9))]
    stem = lathe("stem", [0, .85, 0], [[.44, -.70], [.46, -.62], [.34, -.55], [.20, -.36], [.17, -.10], [.21, .14], [.30, .34], [.22, .46], [.26, .55]], c)
    dish = grp("Dish", [lathe("bowl", [0, 1.53, 0], [[.24, -.17], [.55, -.09], [.82, .03], [.93, .12], [.95, .17]], c),
                        ball("hollow", [0, 1.83, 0], [1.66, .42, 1.66], deep(c), mode="sub"),
                        ball("gadroons", [0, 1.52, 0], [.13, .20, .13], c, repeat=rad(20, .66))])
    top = [lathe("neck", [0, 1.92, 0], [[.20, -.29], [.12, -.18], [.09, .02], [.14, .18], [.10, .28]], c),
           lathe("small_bowl", [0, 2.25, 0], [[.10, -.09], [.28, -.02], [.40, .07]], c), ball("small_hollow", [0, 2.37, 0], [.70, .14, .70], deep(c), mode="sub")]
    jet = [lathe("pinecone", [0, 2.44, 0], [[.07, -.15], [.06, -.08], [.115, .01], [.09, .10], [.02, .19]], BRONZE)]
    return dict(about="Mass: a wide round basin with a moulded plinth and rim, sunk panels round its wall; a turned stem carries a broad dish with gadroons below, a neck and a small bowl with a bronze pine cone as the spout. All basins hollow and empty, with water sockets. 4.1 m across, 2.6 m high.",
        is_="fountain", aka=["tiered fountain", "water fountain", "basin", "courtyard fountain", "well"], layers=[L("Marble", [*basin, stem, dish, *top], .4), L("Bronze", jet, .4, 1)], mats={"Marble": MARB, "Bronze": "bronze"},
        setting=("town", "garden"), sockets={"water": water([0, .60, 0], 3.3), "dish": water([0, 1.66, 0], 1.6), "jet": {"for": "water", "at": [0, 2.64, 0], "dir": [0, 1, 0], "size": .05}})


@design("town/drain_arch")
def _():
    c = TRAV; X, T, w, sp, H = 1.6, .32, .95, .50, 2.0
    body = grp("Wall", [B("block", -X, X, 0, H-.14, -T, T, c), joints("joints", 2*X, H-.2, 0, .31, .58, T, c, .03, .03), hole("opening", w, -.5, sp, 2, c)])
    a = arch("Arch", w, w+.36, 2*T, c, [0, sp, 0], stones=11, key=.9, out=.04)
    feet = grp("Footings", [grp("one", [B("low", w-.02, X+.04, 0, .28, -T-.14, T+.14, c, round=.05), B("up", w, w+.42, .27, sp+.01, -T-.09, T+.09, c, round=.05)])], mirror="x")
    cop = [B("coping", -X-.05, X+.05, H-.16, H, -T-.08, T+.08, c, round=.06), box("coping_joints", [0, H, 0], [.012, .34, 1.0], TRAV_D, mode="seam", blend=.022, repeat=lin(5, sx=.66))]
    cop = grp("Coping", cop)
    iron = [grp("Lattice", [box("uprights", [0, .8, .05], [.05, 1.6, .05], IRON, round=.4, repeat=lin(11, sx=.175)), box("bars", [0, .72, .05], [2*w+.2, .055, .04], IRON, repeat=lin(ny=2, sy=.58)),
                            hole("outline", w+.05, -.2, sp, 1, IRON)])]
    iron[0]["children"][-1]["mode"] = "intersect"
    return dict(about="Mass: a short wall of squared blocks under a coping. Cut: a low round-headed outfall right through, block joints. Arch of wedge stones with a keystone, projecting footing blocks, a fixed iron grille of eleven bars and two rails let into the stone. 3.3 m wide, 2 m high.",
        is_="drain", aka=["sewer", "culvert", "outfall", "grille", "sewer gate"], layers=[L("Travertine", [bound("Front", [body, a, feet, cop], X+.06, 0, H+.01, -.6, .6, c)], .85), L("Iron", iron, .5, 1)],
        mats={"Travertine": "travertine", "Iron": "wrought_iron"}, setting=("town",), sockets={"water": {"for": "water", "at": [0, .08, .34], "dir": [0, 0, 1], "size": 1.2}})


if __name__ == "__main__":
    for k in (sys.argv[1:] or DESIGNS): DESIGNS[k]()
