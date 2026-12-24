"""Greek basic building pieces: orders, entablature, roof, pediment, walls, anta post, on classical_kit.
python tools/designs/gr_a1.py [id ...]   Writes candidates/cNN.json (keeps the number it used before, in _scratch/gr_a1/nums.json)."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import classical_kit as ck
from classical_kit import *
NUMS = ROOT / "_scratch/gr_a1/nums.json"
D, DESIGNS = "greek/architecture/", {}
# pack colours, with their joint tones registered so that the kit's dark()/deep() work on them
GM, GM_D, BLUE, BLUE_D, RED, RED_D = "#d9d1c1", "#a49a86", "#4f6f9c", "#37507a", "#a04a38", "#753326"
CLAY, CLAY_L, CLAY_D, PLASTER, PL_D, STONE, STONE_D, MUD = "#b5603c", "#c06d47", "#84442b", "#ddd6c8", "#b5ac9b", "#b3a283", "#84765c", "#a5835c"
ck.DARK.update({GM: GM_D, BLUE: BLUE_D, RED: RED_D, CLAY: CLAY_D, PLASTER: PL_D, STONE: STONE_D})
CREAM = "#e2d6b8"
# the pack's shared proportions
R0, RI0, R1 = .34, .30, .26          # Doric foot, Ionic foot, neck under every capital
COL, SLOPE = 4.4, 14                  # column height; pediment and roof pitch in degrees
ENDS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}


def save(path, about, is_, aka, layers, mats, mount="ground", **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.parent.mkdir(exist_ok=True); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": ["temple", "town"], "mount": mount, "layers": mats, **extra}
    (d / "candidates").mkdir(exist_ok=True)
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f
def mm(painted=False): return {"material": "marble", "finish": ["carved", "painted"] if painted else ["carved"]}
def one(about, is_, aka, shapes, painted=False, **k):
    return dict(about=about, is_=is_, aka=aka, layers=[L("Marble", shapes, .5)], mats={"Marble": mm(painted)}, **k)
def clip(x0, x1, y0=-1, y1=9, z0=-2, z1=2, c=GM):
    return box("clip", [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, mode="intersect")


# ---- reusable parts
def stub(n, r0, r1, H, flutes, sharp, necking=False, c=GM):
    """Short length of fluted shaft that a loose capital or base carries, foot at y 0."""
    s = [shaft(n+"_shaft", H, r0, r1, c, flutes=flutes, sharp=sharp, plain=(-.1, -.1) if sharp else (-.1, .04))]
    if necking: s.append(cyl("necking", [0, H-.075, 0], r1*1.4, .014, dark(c), mode="seam", blend=.012, repeat=lin(ny=3, sy=.026)))
    return grp(n, s)
def doric_cap(n, r=R1, c=GM, at=(0, 0, 0)):
    """Greek Doric capital: a full cushion echinus over three rings and a plain thick abacus; 1.25 r high, abacus 3.5 r wide."""
    a, h = 1.75*r, 1.25*r; ha = h*.45; he = h-ha; e = a*.97
    pts = [[r, 0], [r*1.06, he*.10], [r+(e-r)*.45, he*.27], [r+(e-r)*.80, he*.46], [r+(e-r)*.97, he*.66], [e, he*.82], [e*.97, he*.94], [e*.92, he]]
    return grp(n, [lathe("echinus", [0, he/2, 0], [[round(x, 5), round(y-he/2, 5)] for x, y in pts], c), cyl("ring", [0, he*.07, 0], r*1.11, he*.045, c, repeat=lin(ny=3, sy=he*.085)),
                   box("abacus", [0, he+ha/2, 0], [2*a, ha, 2*a], c, round=.03)], at=at)
def volute(n, R, t, c, ground, at=(0, 0, 0), hand=1, back=False):
    """Bold flat scroll facing +z: a thin disc of the ground colour with a thick raised spiral on it. It opens to -x, hand=-1 turns that round."""
    line = [(hand*x, y, t*.5, R*.13*(1-.5*i/24)) for i, (x, y) in enumerate(spiral(R*.87, R*.16, 1.9, step=30))]
    m = {"mirror": "z"} if back else {}
    return grp(n, [cyl("disc", [0, 0, 0], R*.96, t, ground, axis="z"), spl("spiral", line, c, **m), ball("eye", [0, 0, t*.5], [R*.32, R*.32, R*.30], c, **m)], at=at)
def ionic_neck(n, r, c=GM):
    """The palmette neck under an Ionic capital, .16 high, foot at y 0: a blue band, marble palmettes and buds round it, a roll below."""
    pal = [ball("petal", [0, .098, r*1.04], [.026, .095, .022], c)]
    for i, (a, l) in enumerate(((24, .085), (48, .068))):
        pal.append(grp(f"pair{i}", [grp("p", [ball("petal", [0, l*.55, 0], [.022, l, .020], c)], at=[0, .048, r*1.04], rotate=[0, 0, -a])], mirror="x"))
    pal += [ball("heart", [0, .045, r*1.04], [.05, .036, .03], c), ball("bud", [math.pi*r/10, .09, r*1.03], [.024, .07, .022], c)]
    return grp(n, [cyl("band", [0, .08, 0], r*1.035, .16, BLUE), cyl("roll", [0, .012, 0], r*1.12, .026, c, round=1),
                   grp("ring", [grp("palm", pal)], repeat=rad(10, 0))])
def ionic_base(n, r=RI0, c=GM, at=(0, 0, 0)):
    """Greek Ionic base for a shaft of foot radius r: two fat rolls with horizontal grooves, a hollow between, no plinth. .32 high."""
    low = turned("low_roll", [("r", .13, r*1.42)], c); hollow = turned("scotia", [("f", .02, r*1.22), ("h", .07, r*1.20, r*1.07), ("f", .02, r*1.16)], c, at=[0, .13, 0])
    up = turned("up_roll", [("r", .10, r*1.25), ("f", .02, r*1.06)], c, at=[0, .24, 0])
    groove = lambda nm, y, k, step: cyl(nm, [0, y, 0], r*2, step*.45, dark(c), mode="seam", blend=.010, repeat=lin(ny=k, sy=step))
    return grp(n, [grp("lower", [low, groove("g_low", .045, 3, .032)]), hollow, grp("upper", [up, groove("g_up", .267, 3, .025)])], at=at)
def neck_capital(n, c=GM, at=(0, 0, 0)):
    """The kit column's Ionic capital with its palmette neck: foot of the neck on `at`, .16 + 1.45 r high."""
    return grp(n, [ionic_neck("neck", R1, c), ionic_capital("volutes", R1, c, at=[0, .16, 0])], at=at)

def lion_head(n, c=GM, at=(0, 0, 0), s=1.0, **k):
    """Lion's head spout facing +z, its back on `at`: about .30 wide at s=1, open mouth at (0, -.08, .2)*s."""
    ring_ = lambda nm, r, w, l, z, k: ball(nm, [0, 0, z], [w, l, .055], c, repeat=rad(k, r, "z"), blend=0)
    mane = grp("mane", [ball("ruff", [0, -.01, .03], [.25, .28, .09], c), ring_("tuft", .128, .042, .12, .032, 17),
                        grp("inner", [ring_("lock", .095, .034, .095, .062, 14)], rotate=[0, 0, 13]),
                        ball("beard", [0, -.14, .055], [.09, .11, .06], c)])
    face = grp("face", [ball("skull", [0, .005, .085], [.16, .17, .13], c), ball("brow", [.036, .038, .135], [.075, .035, .05], c, mirror="x", blend=.012),
                        ball("bridge", [0, .005, .155], [.045, .10, .06], c, blend=.015), ball("pad", [.028, -.038, .165], [.068, .055, .07], c, mirror="x", blend=.008),
                        ball("chin", [0, -.107, .125], [.085, .038, .085], c, blend=.01), ball("cheek", [.055, -.045, .105], [.06, .07, .07], c, mirror="x", blend=.015),
                        ball("socket", [.038, .012, .153], [.042, .026, .035], dark(c), mode="sub", mirror="x"), ball("eye", [.038, .012, .138], [.022]*3, c, mirror="x"),
                        ball("nose", [0, -.015, .196], [.048, .028, .028], c), ball("mouth", [0, -.078, .17], [.085, .042, .10], "#6e5a48", mode="sub"),
                        cyl("fang", [.026, -.064, .175], .007, .024, c, mirror="x", round=.8)])
    ears = ball("ear", [.07, .092, .11], [.034, .044, .026], c, mirror="x")
    return grp(n, [grp("head", [mane, ears, grp("muzzle", [face], size=1.15, at=[0, .006, -.01])])], at=at, **({"size": s} if s != 1 else {}), **k)
def antefix(n, w, c=CLAY, at=(0, 0, 0), d=.05, **k):
    """Painted palmette antefix w wide, 1.12 w high, back on z = 0, facing +z: red round-headed ground, cream leaves and scrolls, blue under them. Built .40 wide."""
    def head(nm, grow, z0, z1, col, **q):
        t, z = z1-z0, (z0+z1)/2
        return grp(nm, [cyl("cap", [0, .25, z], .185+grow, t, col, axis="z"), box("low", [0, .14, z], [2*(.185+grow), .22, t], col)], **q)
    slab = grp("slab", [head("ground", 0, 0, d, c), head("sink", -.022, d-.012, d+.2, RED, mode="sub"), box("foot", [0, .025, d/2+.006], [.40, .05, d+.012], c, round=.08)])
    leaf_ = lambda l, wd: [ball("leaf", [0, .04+l*.56, d-.008], [wd, l*.82, .032], CREAM), box("rib", [0, .04+l*.56, d+.008], [.004, l*.6, .006], dark(CREAM), round=.5)]
    fan = [grp("mid", leaf_(.27, .048), at=[0, .09, 0])]
    for i, (a, l) in enumerate(((20, .235), (40, .20), (61, .175), (82, .16))):
        fan.append(grp(f"pair{i}", [grp("p", leaf_(l, .042-.002*i), at=[0, .11, 0], rotate=[0, 0, -a])], mirror="x"))
    blue = box("blue", [0, .074, d-.006], [.32, .05, .016], BLUE)
    scr = [grp("in_scroll", [volute("s", .046, .016, CREAM, RED, at=[.047, .096, d-.005], hand=-1)], mirror="x"),
           grp("out_scroll", [volute("s", .043, .016, CREAM, RED, at=[.137, .093, d-.005])], mirror="x"),
           ball("heart", [0, .14, d], [.055, .07, .032], CREAM)]
    return grp(n, [slab, blue, *fan, *scr], at=at, **({"size": w/.40} if w != .40 else {}), **k)
def acro_palmette(n, h, c=GM, at=(0, 0, 0), scrolls=True, **k):
    """Acroterion palmette h high on two spiral scrolls, facing +z, both faces alike, foot on `at`. Built 1 high."""
    fan = []
    for i, (a, l) in enumerate(((0, .74), (17, .66), (35, .57), (54, .49), (74, .43))):
        petal = [ball("petal", [0, l*.66, 0], [.125, l*.66, .09], c), cyl("stem", [0, l*.27, 0], .026, l*.55, c),
                 cyl("flute", [0, l*.68, .055], .020, l*.45, dark(c), round=1, mode="sub", mirror="z")]
        fan.append(grp("mid", petal, at=[0, .24, 0]) if not a else grp(f"pair{i}", [grp("p", petal, at=[0, .24, 0], rotate=[0, 0, -a])], mirror="x"))
    scr = [grp("big", [volute("s", .16, .10, c, dark(c), at=[.165, .17, 0], hand=-1, back=True)], mirror="x"),
           grp("small", [volute("s", .10, .08, c, dark(c), at=[.40, .11, 0], back=True)], mirror="x"),
           box("foot", [0, .025, 0], [.95, .05, .17], c, round=.1), ball("heart", [0, .25, 0], [.16, .20, .15], c)]
    return grp(n, [*fan, *(scr if scrolls else scr[3:])], at=at, **({"size": h} if h != 1 else {}), **k)


# ---- orders
@design("orders/capital_doric_greek")
def _():
    s = [stub("Stub", R1*1.02, R1, .34, 20, True, necking=True), doric_cap("Capital", at=[0, .34, 0])]
    return one("Mass: a length of shaft with twenty sharp flutes and three necking grooves, a spreading cushion echinus over three rings, a plain thick square abacus. Neck radius .26, as every capital of the pack.",
        "capital", ["doric capital", "column top", "greek capital", "column head"], s, mount="surface")
@design("orders/capital_ionic_greek")
def _():
    s = [stub("Stub", R1*1.03, R1, .34, 24, False), neck_capital("Capital", at=[0, .34, 0])]
    return one("Mass: a length of shaft with 24 flutes, a neck band of palmettes on blue over a roll, egg-and-dart, two spiral scrolls front and back joined by a sagging channel, bolsters at the sides, a moulded abacus. Neck radius .26.",
        "capital", ["ionic capital", "volute capital", "column top", "scroll capital"], s, painted=True, mount="surface")
@design("orders/capital_corinthian_greek")
def _():
    c, r = GM, R1; h = 2.6*r; a = 1.8*r; ar = .045; ab = h*.13; top = h-ab; B = top-ar
    bell = lambda y: r*(1.0+.36*(max(0, y)/B)**2.6)
    kids = [cyl("astragal", [0, ar/2, 0], r*1.20, ar, c, round=1), lathe("bell", [0, ar+B/2, 0], [[round(bell(B*i/8), 5), round(B*i/8-B/2, 5)] for i in range(9)], c),
            grp("leaves", [grp("ring", [acanthus("leaf", 2*math.pi*r/8*1.18, B*.54, c, lean=.14, curl=.34, lobes=4)], repeat=rad(8, r*1.01))], at=[0, ar, 0], rotate=[0, 22.5, 0]),
            corner_scrolls("scrolls", a*1.27, h*.15, r*.24, c, top, stem=(r*1.0, ar+B*.16)),
            grp("buds", [grp("bud", [palmette("palm", .15, .17, .04, c, pairs=2, scrolls=False)], at=[0, top-.17, bell(B*.8)-.012])], repeat=rad(4, 0)),
            horned("abacus", a, [(ab*.42, a*.10), (ab*.16, a*.06), (ab*.42, 0)], c, at=[0, top, 0])]
    return one("Mass: a roll, a tall bell left mostly bare, one ring of eight tall acanthus leaves, thin stems rising from between them and curling into corner scrolls, a small palmette on each face, an abacus with curved sides.",
        "capital", ["corinthian capital", "acanthus capital", "column top", "leaf capital"], [grp("Capital", kids)], mount="surface")
@design("orders/column_drum_doric")
def _():
    hc = 1.25*R1; Hs = COL-hc; h = Hs/5
    drum = shaft("Drum", h, R0, swell(R0, R1, .2), GM, flutes=20, sharp=True, plain=(-.1, -.1))
    s = [grp("Body", [drum, box("dowel", [0, h, 0], [.13, .14, .13], dark(GM), mode="sub"), box("dowel_low", [0, 0, 0], [.13, .14, .13], dark(GM), mode="sub")])]
    return one("Mass: the lowest of the five drums of the pack's Doric column: a tapering cylinder with twenty sharp flutes, a square dowel hole in the top and the bed.",
        "column_drum", ["drum", "column segment", "column piece", "fluted drum"], s, mount="surface")
@design("orders/column_doric_greek")
def _():
    hc = 1.25*R1
    s = [shaft("Shaft", COL-hc, R0, R1, GM, flutes=20, sharp=True, plain=(-.1, -.1), joints=4), doric_cap("Capital", at=[0, COL-hc, 0]),
         cyl("necking", [0, COL-hc-.11, 0], R1*1.4, .016, dark(GM), mode="seam", blend=.014, repeat=lin(ny=3, sy=.032))]
    return one("Mass: no base. A shaft of five drums with a strong taper and a slight swelling, twenty sharp flutes, three necking grooves, the Doric cushion capital with its plain abacus. 4.4 m high, axis on the origin: bays of 3 m.",
        "column", ["doric column", "greek column", "pillar", "temple column"], s)
@design("orders/column_ionic_greek")
def _():
    hb, hc = .32, .16+1.45*R1
    s = [ionic_base("Base"), shaft("Shaft", COL-hb-hc, RI0, R1, GM, flutes=24, plain=(.07, .06), at=[0, hb, 0]), neck_capital("Capital", at=[0, COL-hc, 0])]
    return one("Mass: a base of two grooved rolls, a slender shaft with 24 round-ended flutes and flat ridges, a palmette neck and the Ionic capital. 4.4 m high, axis on the origin: bays of 3 m.",
        "column", ["ionic column", "greek column", "pillar", "scroll column"], s, painted=True)
@design("orders/base_ionic_greek")
def _():
    s = [ionic_base("Base"), stub("Stub", RI0, RI0*.99, .36, 24, False)]
    s[1]["at"] = [0, .32, 0]
    return one("Mass: two fat rolls with horizontal grooves and a hollow between them, no square plinth, carrying a short length of shaft with 24 flutes. Shaft radius .30, the foot of the pack's Ionic column.",
        "column_base", ["ionic base", "plinth", "column foot", "pillar base"], s, mount="surface")


# ---- entablature and friezes
@design("entablature/entablature_doric_painted")
def _():
    c, d = GM, .28; y1, y2 = .40, .47; y3 = y2+.58
    s = [run("Architrave", 3, [("f", y1, 0)], c, d, mirror="z"), run("Taenia", 3, [("f", y2-y1, .035)], RED, d, at=[0, y1, 0], mirror="z"),
         box("metopes", [0, (y2+y3)/2, 0], [3, y3-y2+.002, 2*d-.04], c),
         run("Cornice", 3, [("f", .05, .02)], RED, d, at=[0, y3, 0], mirror="z"), run("Geison", 3, [("f", .12, .22), ("f", .02, .20), ("o", .05, .21, .25), ("f", .05, .26)], c, d, at=[0, y3+.05, 0], mirror="z")]
    tri = grp("tri", [box("face", [0, (y2+y3)/2, d+.0], [.34, y3-y2, .08], BLUE), box("cap", [0, y3-.03, d+.012], [.355, .06, .07], BLUE),
                      box("groove", [0, (y2+y3)/2-.035, d+.04], [.045, y3-y2-.10, .045], BLUE_D, rotate=[0, 45, 0], mode="sub", repeat=lin(2, sx=.11)),
                      box("edge", [.17, (y2+y3)/2-.035, d+.04], [.045, y3-y2-.10, .045], BLUE_D, rotate=[0, 45, 0], mode="sub", mirror="x")])
    under = grp("reg", [box("band", [0, y1-.025, d+.015], [.34, .052, .04], BLUE), cyl("guttae", [0, y1-.075, d+.012], .020, .052, c, repeat=lin(6, sx=.056))])
    mut = grp("mut", [box("slab", [0, y3+.035, d+.11], [.34, .045, .18], BLUE), cyl("drops", [0, y3+.008, d+.06], .016, .026, c, repeat=lin(6, sx=.056)), cyl("drops2", [0, y3+.008, d+.15], .016, .026, c, repeat=lin(6, sx=.056))])
    for nm, g, k, p in (("Triglyphs", tri, 5, .75), ("Regulae", under, 5, .75), ("Mutules", mut, 9, .375)):
        s.append(grp(nm, [grp("row", [g], repeat=lin(k, sx=p)), clip(-1.5, 1.5)], mirror="z"))
    return one("Mass: a plain architrave, a red taenia, blue triglyphs with two grooves and chamfered edges between plain metopes, regulae with six guttae, a red band, blue mutules with drops under a projecting cornice. Both faces alike. Triglyphs .75 apart, halves at the ends: repeats every 3 m from axis to axis.",
        "entablature", ["doric entablature", "triglyph frieze", "painted lintel", "architrave", "temple beam"], s, painted=True, mount="surface")

@design("reliefs/metope_rosette")
def _():
    c = GM; y = .5
    slab = grp("Slab", [box("block", [0, y, .06], [1.0, 1.0, .12], c, round=.01), box("sink", [0, y, .14], [.80, .80, .10], BLUE, mode="sub"),
                        box("line", [0, y, .12], [.88, .88, .02], dark(c), mode="seam", blend=.012)])
    petals = lambda nm, k, r, l, w, z, t: [ball(nm, [0, 0, z], [w, l, t], c, repeat=rad(k, r, "z")), ball(nm+"_dish", [0, 0, z+t*.55], [w*.55, l*.78, t*.6], dark(c), mode="sub", repeat=rad(k, r, "z"))]
    fl = grp("Rosette", [grp("outer", petals("petal", 18, .232, .215, .092, .09, .055)), grp("ring", [{"name": "torus", "preset": "torus", "at": [0, 0, .105], "major": .125, "minor": .020, "axis": "z", "color": c}]),
                         cyl("disc", [0, 0, .092], .13, .045, c, axis="z"), grp("inner", petals("small", 12, .078, .080, .040, .115, .030)), ball("button", [0, 0, .112], [.095, .095, .07], c)], at=[0, y, 0])
    return one("Mass: a square marble slab, a moulded line round a sunk panel with a blue ground; on it a flat daisy of eighteen dished petals, a ring, twelve small petals and a button. Back flat on z = 0.",
        "metope", ["rosette metope", "rosette panel", "flower relief", "carved panel"], [slab, fl], painted=True, mount="wall")

@design("entablature/frieze_acanthus")
def _():
    c, d, W, H = GM, .07, 1.5, .64
    s = [run("Foot", W, [("f", .05, .04), ("r", .025, .045)], c, d), box("ground", [0, H/2, d/2], [W, H-.02, d], BLUE),
         egg_dart("Eggs", W, 12, .09, .08, c, at=[0, H-.13, d]), run("Head", W, [("f", .04, .09)], c, d, at=[0, H-.04, 0]), box("line", [0, H-.14, d/2+.02], [W, .022, d+.04], c)]
    yc, z, A, P = .29, d+.006, .085, .75
    xs = [-1.5+P*i/10 for i in range(41)]
    wave = lambda x: yc+A*math.sin(2*math.pi*(x+.75)/P)
    kids = [spl("stem", [(x, wave(x), z, .024) for x in xs], c)]
    for i in range(-2, 4):
        x = -.75+P*(i*.5+.25); up = 1 if i % 2 == 0 else -1         # a crest or a trough: the tendril curls back into the hollow
        cx, cy = x, yc-up*.020
        sp = [(cx+px*up, cy+py*up, z+.012, .021*(1-.45*j/20)) for j, (px, py) in enumerate(spiral(.108, .024, 1.6, start=150, step=30))]
        kids += [spl(f"curl{i}", [(cx-up*.17, wave(cx-up*.17), z, .020)]+sp, c), ball(f"eye{i}", [sp[-1][0], sp[-1][1], z+.004], [.042]*3, c)]
        for j, pts in enumerate((((-.17, -.03), (-.17, -.10), (-.12, -.155), (-.075, -.16)), ((-.02, -.11), (.02, -.17), (.085, -.175), (.12, -.14)),
                                 ((.10, -.08), (.15, -.10), (.175, -.06), (.165, -.02)), ((-.14, .02), (-.175, .07), (-.155, .12), (-.115, .125)))):
            kids.append(spl(f"leaf{i}_{j}", [(cx+dx*up, yc+dy*up, z, rr) for (dx, dy), rr in zip(pts, (.014, .030, .022, .004))], c))
    s.append(grp("Relief", [*kids, clip(-W/2, W/2, .07, H-.15, 0, 1)]))
    return one("Mass: a moulded foot, a blue ground, one long stem in S curves with a curled tendril in each bend and pointed leaves filling the hollows, egg-and-dart over it. Back flat on z = 0. 1.5 m, two waves, ends flat: repeats every 1.5 m.",
        "frieze", ["acanthus frieze", "scroll frieze", "vine band", "carved band", "rinceau"], s, painted=True, mount="wall")

@design("entablature/cornice_lions")
def _():
    c, d, W = GM, .10, 3.0
    s = [run("Foot", W, [("f", .06, .02)], c, d), egg_dart("Eggs", W, 20, .10, .09, c, at=[0, .06, d]), box("egg_back", [0, .11, d/2], [W, .11, d], c),
         run("Field", W, [("f", .30, 0)], c, d, at=[0, .16, 0]), run("Red", W, [("f", .045, .05)], RED, d, at=[0, .46, 0]),
         run("Geison", W, [("f", .09, .22), ("o", .045, .22, .25), ("f", .02, .255)], c, d, at=[0, .505, 0]),
         box("sima", [0, .79, (d+.23)/2], [W, .26, d+.23], c), run("Lip", W, [("r", .035, .275), ("f", .02, .25)], c, d, at=[0, .92, 0])]
    pal = grp("palm", [palmette("palmette", .20, .22, .035, c, pairs=3, scrolls=False), ball("bud", [.15, .09, 0], [.035, .14, .03], c)], at=[0, .675, d+.228])
    s += [box("paint", [0, .79, d+.228], [W, .25, .012], BLUE), grp("Palmettes", [grp("row", [pal], repeat=lin(9, sx=.3333)), clip(-W/2, W/2)])]
    s.append(grp("Lions", [lion_head("lion", at=[0, .33, d-.02], s=1.35)], repeat=lin(3, sx=1.0)))
    sockets = {f"spout_{i+1}": {"for": "water", "at": [x, .248, .29], "dir": [0, 0, 1], "size": .06} for i, x in enumerate((-1.0, 0, 1.0))}
    return one("Mass: a gutter cornice: fillet and egg-and-dart, a plain field carrying three lion-head spouts 1 m apart, a red band, the projecting geison and over it the gutter wall with a row of palmettes on blue. Back flat on z = 0. 3 m, ends flat: repeats every 3 m.",
        "cornice", ["gutter", "lion cornice", "water spout", "sima", "eaves moulding"], s, painted=True, mount="wall", sockets=sockets)

@design("entablature/frieze_meander")
def _():
    W, d, g = 1.5, .06, .05; H = .52
    s = [box("ground", [0, H/2, d/2], [W, H, d], CREAM),
         run("Foot", W, [("f", .045, .022)], STONE, d), run("Red_low", W, [("f", .055, .012)], RED, d, at=[0, .055, 0]),
         run("Red_high", W, [("f", .055, .012)], RED, d, at=[0, H-.11, 0]), run("Head", W, [("f", .045, .022)], STONE, d, at=[0, H-.045, 0])]
    path = [(0, 0), (0, 4), (5, 4), (5, 1), (2, 1), (2, 2), (4, 2), (4, 3), (1, 3), (1, 0), (6, 0)]
    w, y0 = .030, H/2-2*g
    segs = [box(f"seg{i}", [(a[0]+b[0])/2*g, y0+(a[1]+b[1])/2*g, d+.004], [abs(b[0]-a[0])*g+w, abs(b[1]-a[1])*g+w, .022], BLUE) for i, (a, b) in enumerate(zip(path, path[1:]))]
    s.append(grp("Key", [grp("row", [grp("unit", segs, at=[-.75-6*g+w/2, 0, 0])], at=[6*g*3, 0, 0], repeat=lin(7, sx=6*g)), clip(-W/2, W/2, 0, H, 0, 1)]))
    return one("Mass: a cream band with a raised blue key pattern in strips, a red band above and below and a stone fillet at top and foot. Back flat on z = 0. 1.5 m, five keys, ends flat: repeats every 1.5 m.",
        "frieze", ["meander", "key pattern", "greek key", "painted band", "border"], s, painted=True, mount="wall")


# ---- roof
@design("roofs/sima_lion")
def _():
    c, W = GM, 1.0
    body = grp("Trough", [box("block", [0, .25, .0], [W, .50, .56], c), cyl("channel", [0, .62, -.02], .26, W+.2, dark(PLASTER), axis="x", mode="sub"),
                          box("front_cut", [0, .52, .26], [W+.2, .16, .20], c, mode="sub"), box("under_cut", [0, 0, .28], [W+.2, .34, .16], c, mode="sub")])
    trim = [run("Lip", W, [("o", .035, .0, .03), ("f", .025, .035)], c, .28, at=[0, .38, 0]), box("blue", [0, .352, .272], [W, .035, .025], BLUE), box("red", [0, .19, .272], [W, .035, .025], RED),
            grp("back", [box("wall", [0, .58, -.19], [W, .20, .18], c), cyl("hollow", [0, .66, -.03], .16, W+.2, dark(PLASTER), axis="x", mode="sub")])]
    s = [body, *trim, lion_head("Lion", at=[0, .30, .26], s=1.25)]
    return one("Mass: a marble gutter block hollowed along its length with a high back, a moulded front lip over a blue and a red line, and a lion's head with open mouth as the spout. 1 m, ends flat: blocks run in a row along the eave.",
        "gutter", ["sima", "lion spout", "waterspout", "eaves block", "gargoyle"], s, painted=True, mount="roof",
        sockets={"spout": {"for": "water", "at": [0, .198, .48], "dir": [0, 0, 1], "size": .06}})

@design("roofs/antefix_greek")
def _():
    return dict(about="Mass: a terracotta tile end with a round head, sunk red ground inside a clay rim, a cream palmette of nine leaves over two pairs of cream scrolls, a blue strip behind them. Back flat on z = 0: it closes a cover tile at the eave.",
        is_="antefix", aka=["palmette antefix", "roof ornament", "tile end", "painted antefix"], layers=[L("Terracotta", [antefix("Antefix", .40)], .8)],
        mats={"Terracotta": {"material": "terracotta", "finish": ["painted"]}}, mount="roof")

@design("roofs/acroterion_greek")
def _():
    c = GM; a = .50
    base = [square("Step", a, [("f", .11, 0), ("f", .02, -.015)], c), square("Cap", a-.07, [("f", .07, 0), ("o", .025, .0, .02), ("f", .03, .025)], c, at=[0, .13, 0])]
    y = .255; q = a-.11
    wing = lambda nm: grp(nm, [volute("big", .17, .08, c, dark(c), at=[-.18, .158, 0], back=True), volute("small", .105, .07, c, dark(c), at=[-.455, .095, 0], hand=-1, back=True),
                               spl("stem", [(-.455, .215, 0, .025), (-.34, .19, 0, .024), (-.18, .345, 0, .03), (-.02, .37, 0, .035)], c) ])
    stem = cyl("stalk", [q-.11, y+.16, q-.11], .06, .32, c)
    wings = [grp("Front", [wing("w")], at=[q, y, q-.045]), grp("Side", [grp("t", [wing("w")], rotate=[0, -90, 0])], at=[q-.045, y, q])]
    pal = grp("Palm", [acro_palmette("palm", .84, c, scrolls=False)], at=[q-.11, y+.10, q-.11], rotate=[0, 45, 0])
    return one("Mass: a square plinth in two moulded steps; on its front and side faces a pair of spiral scrolls meeting at the corner, and over the corner a tall palmette set on the diagonal.",
        "acroterion", ["roof ornament", "corner palmette", "akroterion", "temple ornament", "finial"], [*base, *wings, stem, pal], mount="roof")

@design("roofs/roof_tiles_greek")
def _():
    W, Dp, p, a = 3.0, 1.9, .5, SLOPE; l = Dp/math.cos(math.radians(a)); m = 4; s = l/m; t = .045
    cover = grp("cover", [box("prism", [0, 0, 0], [.17, s*1.08, .17], CLAY_L, rotate=[0, 45, 0])])
    lip = grp("lip", [box("prism", [0, -s*.49, .004], [.19, s*.10, .19], CLAY_L, rotate=[0, 45, 0])])
    tile = grp("tile_row", [box("pans", [0, 0, t/2], [W, s*1.08, t], CLAY), box("flanges", [0, 0, t*1.1], [.27, s*1.08, t], CLAY, repeat=lin(6, sx=p)),
                            grp("covers", [cover, lip], at=[0, 0, t*1.1], repeat=lin(6, sx=p))], rotate=[-math.degrees(math.atan(t*.9/s)), 0, 0])
    rows = grp("rows", [tile], at=[0, l/2, 0], repeat=lin(1, m, 1, 0, s, 0))
    slope_ = grp("slope", [rows, box("under", [0, l/2, -.5], [W+1, 2*l, 1.0], CLAY_D, mode="sub"), box("ends", [0, l/2, 0], [W, l, 2], CLAY, mode="intersect")], at=[0, 0, Dp], rotate=[a-90, 0, 0])
    fix = grp("antefixes", [antefix("a", .32, at=[0, -.025, 0])], at=[0, 0, Dp+.018], repeat=lin(6, sx=p))
    return dict(about="Mass: one slope of 14 degrees, as the pediment's: four courses of flat clay pans with raised edges, angular ridged cover tiles over the joints every .5 m, a painted palmette antefix closing each at the eave. 3 m wide, ends through the middle of a pan: repeats; mirror it for the other slope.",
        is_="roof", aka=["tile roof", "clay roof", "temple roof", "roof slope", "roof tiles"], layers=[L("Terracotta", [slope_, fix], .85)], mats={"Terracotta": {"material": "roof_tile"}}, mount="roof")

@design("temple/pediment_plain")
def _():
    c, a = GM, math.radians(SLOPE); hw, y0 = 4.74, .36; H = hw*math.tan(a); co, ta = math.cos(a), math.tan(a)
    geison = [run("Geison_bed", 2*hw, [("f", .08, .02)], c, .20), box("red", [0, .11, .11], [2*hw, .06, .22], RED), run("Geison", 2*hw, [("f", .12, .15), ("o", .06, .15, .19), ("f", .04, .20)], c, .20, at=[0, .14, 0])]
    mut = grp("Mutules", [box("mutule", [0, .125, .29], [.30, .045, .13], BLUE, repeat=lin(25, sx=.375)), clip(-hw, hw)])
    tri = lambda ang, sg: grp(f"slope{sg}", [box("under", [0, -2, 0], [12, 4, .6], BLUE)], at=[0, y0+H, 0], rotate=[0, 0, ang], mode="intersect")
    tymp = grp("Tympanum", [box("wall", [0, y0+H/2, .07], [2*hw, H, .14], BLUE), tri(SLOPE, 0), tri(-SLOPE, 1)])
    # right raking cornice, built along x and tipped down toward the corner; mirrored for the left
    Ln = hw/co+.5
    arm = grp("arm", [run("bed", Ln, [("f", .07, .02)], c, .20), box("red", [0, .095, .11], [Ln, .05, .22], RED), run("crown", Ln, [("f", .09, .15), ("o", .06, .15, .20), ("f", .035, .21)], c, .20, at=[0, .12, 0])],
              at=[hw/2, y0+H-hw/2*ta, 0], rotate=[0, 0, -SLOPE])
    rake = grp("Rake", [arm, clip(0, hw+.02, y0, y0+H+.45, -.01, .45)], mirror="x")
    top = y0+H+.305/co
    acro = [grp("Apex_base", [box("block", [0, top-.02, .18], [.56, .18, .36], c)]), acro_palmette("Apex", .95, c, at=[0, top+.06, .18]),
            grp("Corners", [box("block", [hw-.22, y0+.36, .18], [.44, .14, .36], c), acro_palmette("corner", .62, c, at=[hw-.22, y0+.42, .18])], mirror="x")]
    return one("Mass: a horizontal cornice with a red band and blue mutules, a blue tympanum wall, raking cornices at 14 degrees meeting at the apex, three palmette acroteria; no figures. 9.6 m: three bays of 3 m with their end columns. Back flat on z = 0.",
        "pediment", ["gable", "temple front", "fronton", "temple roof end"], [*geison, mut, tymp, rake, *acro], painted=True, mount="surface")


# ---- walls 3 x 3 x .5, both faces alike
@design("walls/orthostate")
def _():
    c, d, W = GM, .22, 1.5
    s = [run("Foot", W, [("f", .10, .07), ("f", .035, .045)], c, d, mirror="z"), run("Slab", W, [("f", .46, .02)], c, d, at=[0, .135, 0], mirror="z"),
         run("Crown", W, [("r", .055, .06), ("f", .02, .025), ("h", .10, .025, .08), ("o", .045, .08, .07), ("f", .05, .085)], c, d, at=[0, .595, 0], mirror="z"),
         box("red", [0, .575, 0], [W, .04, 2*d+.052], RED)]
    return one("Mass: the tall base course of a marble wall: a stepped foot, a smooth upright slab, a red line under a crown of roll, hollow and fillet, the same on both faces. 1.5 m long, .87 high, ends flat and square: blocks run in a row.",
        "wall_base", ["orthostate", "plinth block", "dado", "base course", "marble block"], s, painted=True, mount="ground")

@design("walls/wall_marble_greek")
def _():
    c = GM
    base = grp("Base", [box("orthostates", [0, .46, 0], [3, .76, .50], c), box("foot", [0, .05, 0], [3, .10, .56], c),
                        box("heads", [-.5, .47, .25], [.016, .74, .04], dark(c), repeat=lin(2, sx=1.0), mirror="z", mode="sub"), box("top", [0, .84, .25], [3.1, .016, .04], dark(c), mirror="z", mode="sub")])
    courses = grp("Courses", brickwork(3, 2.16, .48, c, y=.84, course=.432, length=1.0, joint=.02, depth=.022, proud=0))
    return one("Mass: fitted marble blocks without mortar: a low step, a course of tall upright slabs, then five even courses of long blocks in running bond, fine joints on both faces. 3 x 3 x .5 m, ends flush and square: the bond continues in a copy.",
        "wall", ["marble wall", "ashlar wall", "temple wall", "isodomic wall", "greek wall"], [base, courses], sockets=ENDS)

def voronoi(pts, W, H):
    """Edges of the Voronoi cells of pts in a W x H strip that repeats in x (x from -W/2)."""
    all_ = [(x+k*W, y) for x, y in pts for k in (-1, 0, 1)]; out = {}
    for p in pts:
        poly = [(p[0]-W, -.2), (p[0]+W, -.2), (p[0]+W, H+.2), (p[0]-W, H+.2)]
        for q in all_:
            if q == p: continue
            nx, ny = q[0]-p[0], q[1]-p[1]; lim = (q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2
            new = []
            for i, a in enumerate(poly):
                b = poly[(i+1) % len(poly)]; fa, fb = a[0]*nx+a[1]*ny-lim, b[0]*nx+b[1]*ny-lim
                if fa <= 0: new.append(a)
                if fa*fb < 0: t = fa/(fa-fb); new.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
            poly = new
        for i, a in enumerate(poly):
            b = poly[(i+1) % len(poly)]; mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
            if math.dist(a, b) > .03 and -W/2-.1 < mx < W/2+.1 and 0 < my < H:
                out[(round(mx, 2), round(my, 2))] = (a, b)
    return list(out.values())

@design("walls/wall_polygonal")
def _():
    r = random.Random(8); W, H = 3.0, 3.0; pts = []
    for j, n in enumerate((5, 6, 5, 6, 5)):
        for i in range(n):
            pts.append((-1.5+W*(i+.5*(j % 2))/n+r.uniform(-.16, .16)*5/n, H*(j+.5)/5+r.uniform(-.17, .17)))
    pts = [((x+1.5) % W-1.5, y) for x, y in pts]
    cuts = [box(f"joint{i}", [(a[0]+b[0])/2, (a[1]+b[1])/2, .25], [math.dist(a, b)+.026, .036, .09], STONE_D, rotate=[0, 0, round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])), 2)], mirror="z") for i, (a, b) in enumerate(voronoi(pts, W, H))]
    body = grp("Blocks", [box("body", [0, H/2, 0], [W, H, .50], STONE), grp("joints", cuts, mode="sub")])
    return dict(about="Mass: a .5 slab of large many-sided blocks fitted tight without mortar, their joints cut into both faces; the pattern repeats sideways. 3 x 3 x .5 m, ends flush and square.",
        is_="wall", aka=["polygonal wall", "stone wall", "fitted stone wall", "terrace wall"], layers=[L("Limestone", [body], .9)], mats={"Limestone": {"material": "limestone"}}, sockets=ENDS)

@design("walls/wall_plaster_greek")
def _():
    r = random.Random(12); c = PLASTER
    stones = []
    for i, (y, h) in enumerate(((0, .30), (.30, .25))):
        x = -1.5-(.2 if i else 0)
        while x < 1.45:
            w = r.uniform(.30, .55)
            if 1.5-(x+w) < .2: w = 1.56-x
            stones.append(box(f"s{len(stones)}", [x+w/2, y+h/2, 0], [w-.018, h-.012 if i else h, .52+r.choice([0, .012, .024])], (STONE, "#a8987c", "#bbab8c")[len(stones) % 3], round=.22)); x += w
    foot = [grp("Stones", [*stones, clip(-1.5, 1.5, 0, .55)]), ]
    brick = grp("Bricks", brickwork(3, 2.44, .43, MUD, y=.55, course=.122, length=.42, joint=.016, depth=.018, proud=0))
    holes = []
    for nm, x, y, n, R, face in (("corner", 1.02, .95, 16, .42, 1), ("corner_back", 1.10, .80, 9, .32, -1), ("chip", -.75, 2.45, 7, .22, 1)):
        for i in range(n):
            a = r.uniform(0, 6.28); t = r.uniform(.2, 1)
            holes.append(box(f"{nm}{i}", [min(x+R*t*math.cos(a), 1.30), y+R*t*.9*math.sin(a), face*.25], [R*r.uniform(.45, .8), R*r.uniform(.35, .7), .07], c, rotate=[0, 0, round(r.uniform(-45, 45))], round=.35))
    skin = grp("Plaster", [box("coat", [0, 1.775, 0], [3, 2.45, .50], c), box("hollow", [0, 1.775, 0], [3.2, 2.35, .43], c, mode="sub"), grp("Fallen", holes, mode="sub")])
    cap = box("cap", [0, 2.975, 0], [3, .05, .52], c, round=.2)
    return dict(about="Mass: a house wall: a foot of two courses of rough stone, a mudbrick body over it, white plaster on both faces that has fallen off round the lower corner and in a small patch and shows the bricks. 3 x 3 x .5 m, ends flush and square.",
        is_="wall", aka=["house wall", "plaster wall", "white wall", "mudbrick wall"], layers=[L("Plaster", [skin, cap], .9), L("Mudbrick", [brick], .95), L("Limestone", foot, .9)],
        mats={"Plaster": {"material": "plaster", "condition": ["broken"]}, "Mudbrick": {"material": "adobe"}, "Limestone": {"material": "limestone"}}, sockets=ENDS)

@design("posts/post_anta")
def _():
    c, a, H = GM, .36, 3.1
    foot = [square("Plinth", .39, [("f", .14, .035)], c), square("Base", a, [("r", .07, .045), ("h", .05, .035, .0), ("f", .03, .012)], c, at=[0, .14, 0])]
    body = grp("Shaft", [box("pier", [0, 1.5, 0], [2*a, 2.44, 2*a], c, round=.008), box("panel", [0, 1.52, a], [2*a-.22, 2.12, .03], dark(c), mode="seam", blend=.016, mirror="z"),
                         box("panel_side", [a, 1.52, 0], [.03, 2.12, 2*a-.22], dark(c), mode="seam", blend=.016, mirror="x")])
    head = [square("Neck", a, [("f", .03, .015)], RED, at=[0, 2.62, 0]), square("Frieze", a, [("f", .14, 0)], BLUE, at=[0, 2.65, 0]),
            square("Cap", a, [("r", .03, .02), ("h", .07, .0, .045), ("o", .06, .045, .055), ("f", .03, .03)], c, at=[0, 2.79, 0]), box("abacus", [0, 3.04, 0], [.88, .12, .88], c, round=.04)]
    pal = grp("t", [palmette("palm", .20, .125, .025, c, pairs=3, scrolls=False)], at=[0, 2.655, a-.004])
    faces = grp("Palmettes", [grp("f", [grp("row", [pal], repeat=lin(3, sx=.22))])], repeat=rad(4, 0))
    return one("Mass: the wall-end pier: a square plinth and moulded foot, a plain pier with a sunk line round a flat panel on each face, a red fillet, a blue neck frieze with marble palmettes, the anta capital's flat mouldings and a thick abacus. .85 square, 3.1 m high.",
        "pillar", ["anta", "pilaster", "corner post", "wall pier", "square column"], [*foot, body, *head, faces], painted=True, sockets={"post": {"joins": "wall", "at": [0, 0, 0]}})


if __name__ == "__main__":
    for i in sys.argv[1:] or DESIGNS: DESIGNS[i]()
