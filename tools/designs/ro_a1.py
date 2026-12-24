"""Roman entablatures, cornices, friezes, arches, walls, window, door, roof parts, finial and balustrade on classical_kit.
python tools/designs/ro_a1.py [id ...]   Writes candidates/cNN.json (keeps the number it used before, in _scratch/ro_a1/nums.json)."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from classical_kit import *
NUMS = ROOT / "_scratch/ro_a1/nums.json"
D, DESIGNS = "roman/architecture/", {}
ENDS = {"left": {"joins": "wall", "at": [-1.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}}
IRON, OAK, CONC = "#4a4d50", "#6b4a30", "#b3ab9b"


def save(path, about, is_, aka, layers, mats, mount="ground", **extra):
    d = ROOT / D / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1); NUMS.parent.mkdir(exist_ok=True); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": ["classical"], "setting": ["town"], "mount": mount,
            "layers": {k: v if isinstance(v, dict) else {"material": v} for k, v in mats.items()}, **extra}
    (d / "candidates").mkdir(exist_ok=True)
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8"); print(D+path+":"+nums[path])
def design(path):
    def f(fn): DESIGNS[path.split("/")[-1]] = lambda: save(path, **fn()); return fn
    return f
def one(about, is_, aka, shapes, m, **k):
    """A piece of a single stone: m is 'travertine' or 'marble'."""
    n = m.capitalize(); return dict(about=about, is_=is_, aka=aka, layers=[L(n, shapes, .8 if m == "travertine" else .45)], mats={n: m if m == "travertine" else {"material": m, "finish": ["carved"]}}, **k)
def clip(x0, x1, y0=-1, y1=9, z0=-2, z1=2, c=MARBLE):
    return box("clip", [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2], [x1-x0, y1-y0, z1-z0], c, mode="intersect")


def bound(n, shapes, lo, hi, c):
    """Shapes clipped to their real box: geode measures a file's size loosely round shapes cut from much larger ones."""
    return grp(n, [*shapes, clip(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], c)])


# ---- leaves and swags
def leaf(n, at, l, w, t, ang, c):
    """Pointed flat leaf l long, its midrib grooved, turned `ang` degrees in the wall plane."""
    return grp(n, [ball("blade", [0, 0, 0], [l, w, t], c), cyl("rib", [l*.06, 0, t*.55], w*.07, l*.72, c, axis="x", mode="sub", round=1)], at=at, rotate=[0, 0, round(ang, 2)])
def swag(n, span, drop, r, c, per=7, at=(0, 0, 0), fruit=True, **k):
    """Garland hanging between (-span/2, 0) and (span/2, 0): a smooth roll, thick in the middle, with leaves in herringbone over it and fruit at its belly."""
    h = span/2; y = lambda x: -drop*(1-(x/h)**2); slope_ = lambda x: math.degrees(math.atan(2*drop*x/h**2)); th = lambda x: r*(1-.55*(x/h)**2)
    kids = [spl("roll", [(x, y(x), r*.35, th(x)*.72) for x in [h*(i/5-1) for i in range(11)]], c)]
    for side in (-1, 1):
        for i in range(per):
            x = side*h*(1-(i+.45)/(per+.2)); a = slope_(x)+(0 if side < 0 else 180); s = th(x); nx_, ny_ = -math.sin(math.radians(slope_(x))), math.cos(math.radians(slope_(x)))
            for j, up in enumerate((-1, 1)):
                kids.append(leaf(f"leaf{side}_{i}_{j}", [x+nx_*up*s*.55, y(x)+ny_*up*s*.55, r*.9+.004*(i % 2)], s*2.5, s*1.05, s*.8, a+(up*28 if side < 0 else -up*28), c))
    if fruit: kids += [ball(f"fruit{i}", [x, y(x)+dy, r*1.25], [d]*3, c) for i, (x, dy, d) in enumerate(((0, .0, r*1.25), (-r*.95, .25*r, r*.95), (r*.95, .25*r, r*.95)))]
    return grp(n, kids, at=at, **k)


# ---- entablatures
def ionic_arm(c, x1, x0=-1.5):
    """The kit's Ionic entablature (roman/architecture/orders/entablature) from x0 to x1."""
    d = .215
    low = [("f", .125, 0), ("f", .145, .016), ("r", .022, .032), ("f", .150, .036), ("o", .035, .036, .062), ("f", .028, .07)]
    fr = [("f", .235, .004), ("o", .035, .012, .045)]; bed = [("f", .155, .035)]
    top = [("o", .04, .10, .125), ("f", .115, .27), ("r", .025, .285), ("h", .045, .285, .315), ("o", .035, .315, .345), ("f", .03, .355)]
    y1 = height(low); y2 = y1+height(fr); y3 = y2+height(bed); W = x1-x0; mx = (x0+x1)/2
    s = [run(n, W, p, c, d, at=[mx, y, 0], mirror="z") for n, p, y in (("Architrave", low, 0), ("Frieze", fr, y1), ("Dentil_band", bed, y2), ("Cornice", top, y3))]
    return s, y1, y2

@design("entablature/entablature_corner")
def _():
    c, d = MARBLE, .215
    def arm(nm, out):
        s, y1, y2 = ionic_arm(c, .7, -1.1)
        # dentils of the two faces end where the faces meet: the outer face runs on to the corner, the inner one stops short
        den = [box("outer", [-.425, y2+.0805, out*(d+.0745)], [.096, .125, .089], c, repeat=lin(9, sx=.15)), box("inner", [-.65, y2+.0805, -out*(d+.0745)], [.096, .125, .089], c, repeat=lin(6, sx=.15))]
        sw = swag("swag", .48, .085, .036, c, per=5, fruit=False)
        turn = [0, 0 if out > 0 else 180, 0]
        garl = [grp("swags", [grp("row", [sw], repeat=lin(2, sx=.6))], at=[-.42, y1+.19, out*(d-.004)], rotate=turn),
                grp("knobs", [grp("row", [rosette("knob", .045, .045, c, petals=6)], repeat=lin(3, sx=.6))], at=[-.42, y1+.19, out*(d-.004)], rotate=turn)]
        return grp(nm, [grp("courses", s), *den, grp("garland", garl)])
    half = lambda side: box("mitre", [-side*.99, .6, side*.99], [2.8, 1.6, 2.8], c, rotate=[0, 45, 0], mode="intersect")
    a = grp("Front_arm", [arm("run", 1), half(1)])
    b = grp("Side_arm", [grp("turned", [arm("run", -1)], rotate=[0, -90, 0]), half(-1)])
    return one("Mass: the Ionic entablature of the kit (three-stepped architrave, frieze, dentils, S cornice; same profile and height) as two arms of half a bay, mitred at 45 degrees over the corner column. The column axis is at x = z = 0; one arm runs to -x, the other to -z, both end flat 1.1 m from the axis. Leaf swags with rosettes on the two outer faces of the frieze.",
        "entablature", ["entablature corner", "cornice corner", "corner frieze", "architrave corner"], [bound("Corner", [a, b], (-1.1, -.001, -1.1), (.575, 1.2, .575), c)], "marble", mount="surface")

@design("entablature/entablature_doric")
def _():
    c, d = TRAV, .215
    arch = [("f", .43, .012)]; taenia = [("f", .06, .055)]
    y1 = height(arch); y2 = y1+height(taenia); fh = .50; y3 = y2+fh
    top = [("f", .05, .05), ("f", .03, .04), ("f", .085, .21), ("f", .07, .235), ("r", .03, .25), ("h", .045, .25, .28), ("f", .04, .29)]
    s = [run("Architrave", 3, arch, c, d, mirror="z"), run("Taenia", 3, taenia, c, d, at=[0, y1, 0], mirror="z"),
         box("metopes", [0, y2+fh/2, 0], [3, fh+.002, 2*d], c), run("Cornice", 3, top, c, d, at=[0, y3, 0], mirror="z")]
    pitch = .75
    tri = grp("triglyph", [box("face", [0, y2+fh/2, d+.014], [.30, fh, .04], c), box("cap", [0, y3-.025, d+.022], [.33, .05, .056], c),
                           box("groove", [0, y2+fh/2-.035, d+.034], [.036, fh-.09, .036], dark(c), rotate=[0, 45, 0], mode="sub", repeat=lin(2, sx=.10)),
                           box("edge", [.15, y2+fh/2-.035, d+.034], [.036, fh-.09, .036], dark(c), rotate=[0, 45, 0], mode="sub", mirror="x")])
    under = grp("regula", [box("band", [0, y1-.02, d+.026], [.32, .042, .05], c), cyl("guttae", [0, y1-.058, d+.026], .017, .042, c, repeat=lin(6, sx=.052))])
    mut = grp("mutule", [box("slab", [0, y3+.062, d+.115], [.31, .045, .15], c), cyl("drops", [0, y3+.032, d+.165], .017, .030, c, repeat=lin(6, sx=.05))])
    for nm, g in (("Triglyphs", tri), ("Regulae", under), ("Mutules", mut)):
        s.append(grp(nm, [grp("row", [g], repeat=lin(5, sx=pitch)), clip(-1.5, 1.5, c=c)], mirror="z"))
    return one("Mass: tall plain architrave, taenia, frieze of triglyphs and plain metopes, projecting cornice with mutules; guttae under each regula and mutule; both faces alike. Triglyphs .75 apart, one over each column axis, so the end ones are halves: repeats every 3 m from axis to axis. Soffit .43 wide, as the shafts.",
        "entablature", ["doric entablature", "triglyph frieze", "cornice", "lintel", "architrave"], s, "travertine", mount="surface")


# ---- cornices (flat back on z = 0)
@design("entablature/cornice_dentil")
def _():
    c, d = TRAV, .10
    low = [("f", .06, .015), ("f", .05, .035), ("f", .235, .045)]; y0 = height(low[:2])
    top = [("r", .04, .19), ("f", .03, .17), ("o", .05, .175, .21), ("f", .02, .22), ("h", .10, .22, .265), ("o", .08, .265, .31), ("f", .02, .32), ("f", .09, .33)]
    s = [run("Bed", 3, low, c, d), box("shade", [0, y0+.13, d+.044], [3, .208, .006], deep(c)), dentils("Dentils", 3, 16, .21, .135, c, at=[0, y0+.026, d+.045], gap=.42), run("Crown", 3, top, c, d, at=[0, height(low), 0])]
    return one("Mass: straight runs one on another: two stepped fillets, a bed carrying 16 big dentils as one repeat, roll and ovolo, a tall S curve and a square top fillet. Back flat on z = 0. 3 m, ends flat and square through every moulding, half a gap at each end: repeats every 3 m.",
        "cornice", ["dentil cornice", "moulding", "wall top trim", "dentils"], s, "travertine", mount="wall")

@design("entablature/cornice_bracketed")
def _():
    c, d = TRAV, .08; P = .6
    low = [("f", .055, .03), ("r", .035, .045), ("f", .42, 0)]; y0 = .09; ys = height(low)
    top = [("f", .035, .30), ("f", .08, .33), ("r", .025, .34), ("h", .09, .33, .375), ("o", .075, .375, .40), ("f", .055, .42)]
    br = grp("console", [box("back", [0, y0+.21, d+.065], [.19, .42, .13], c), box("cap", [0, ys-.025, d+.14], [.27, .05, .30], c),
                         box("arm", [0, ys-.075, d+.12], [.23, .06, .25], c), cyl("roll", [0, ys-.14, d+.13], .065, .25, c, axis="x", round=.2),
                         cyl("roll_eye", [0, ys-.14, d+.13], .028, .275, c, axis="x", round=.4), cyl("foot_roll", [0, y0+.05, d+.10], .042, .24, c, axis="x", round=.2),
                         acanthus("leaf", .23, .34, c, at=[0, y0+.04, d+.155], curl=.42, lean=.16, lobes=3)])
    brackets = grp("Brackets", [br], repeat=lin(5, sx=P))
    cof = grp("panel", [box("frame", [0, ys-.012, d+.15], [.31, .03, .25], c), box("recess", [0, ys-.03, d+.15], [.25, .04, .19], dark(c), mode="sub"),
                        grp("flower", [rosette("rosette", .075, .035, c, petals=6)], at=[0, ys-.012, d+.15], rotate=[90, 0, 0])])
    back = grp("wall_panel", [box("field", [0, y0+.20, d], [.24, .30, .06], c), box("sink", [0, y0+.20, d+.03], [.18, .24, .03], dark(c), mode="sub")])
    coff = grp("Coffers", [grp("row", [cof, back], repeat=lin(6, sx=P)), clip(-1.5, 1.5, c=c)])
    flo = grp("Flowers", [rosette("flower", .072, .05, c, petals=6)], at=[0, ys+.035+.08+.025+.085, d+.345], repeat=lin(4, sx=.75))
    tongues = grp("Tongues", [ball("tongue", [0, ys+.235, d+.352], [.06, .17, .075], c, repeat=lin(24, sx=.125)), ball("flute", [0, ys+.235, d+.392], [.026, .13, .04], dark(c), mode="sub", repeat=lin(24, sx=.125))])
    s = [run("Base", 3, low, c, d), brackets, coff, run("Crown", 3, top, c, d, at=[0, ys, 0]), tongues, flo]
    return one("Mass: a base moulding and wall band, five scroll consoles (two rolls and an arm, an acanthus leaf on the front) .6 m apart, a coffer with a rosette in the soffit between them, and a deep crown with a row of leaf tongues and four flowers. Back flat on z = 0. 3 m, ends flat and square half way between two consoles: repeats every 3 m.",
        "cornice", ["bracketed cornice", "modillion cornice", "corbel cornice", "moulding"], s, "travertine", mount="wall")


# ---- friezes, 1.5 m, flat back on z = 0
def framed(c, W, d, low, mid, top):
    y1 = height(low); y2 = y1+mid
    return y1, y2, [run("Foot", W, low, c, d), box("ground", [0, (y1+y2)/2, d/2], [W, mid+.002, d], c), run("Head", W, top, c, d, at=[0, y2, 0])]
F_LOW = [("f", .07, .055), ("r", .03, .05), ("f", .02, .02)]
F_TOP = [("f", .02, .015), ("r", .025, .04), ("o", .03, .04, .065), ("f", .085, .085)]

@design("entablature/frieze_egg_dart")
def _():
    c, d, h, o, n, W = TRAV, .07, .34, .125, 4, 1.5; p = W/n
    y1, y2, s = framed(c, W, d, F_LOW, h, F_TOP)
    zf = lambda y: d+o*math.sqrt(max(.05, 1-((h-y)/h)**2))
    pts = []
    for i in range(13):
        a = math.radians(38+i*(360-76)/12); x, y = p*.415*math.sin(a), h*.60+h*.50*math.cos(a)
        y = min(y, h*.97); pts.append((x, y1+y, zf(y)-.012, .017))
    shells = grp("Shells", [grp("row", [spl("shell", pts, c)], repeat=lin(n, sx=p))])
    s += [egg_dart("Eggs", W, n, h, o, c, at=[0, y1, d]), shells]
    return one("Mass: plinth and crown mouldings round a bulging band. Kit egg-and-dart: four eggs in sunk sockets with a dart between, each egg in a raised shell. Back flat on z = 0. 1.5 m, ends on half a dart: repeats every 1.5 m.",
        "frieze", ["egg and dart", "moulding", "trim", "ovolo"], s, "travertine", mount="wall")

@design("entablature/frieze_guilloche")
def _():
    c, d, W, n = TRAV, .08, 1.5, 6; p = W/n; mid = .34
    y1, y2, s = framed(c, W, d, F_LOW, mid, F_TOP); yc = y1+mid/2; A = .112
    def strand(nm, sg):
        xs = [-W/2-p+p*i/6 for i in range(6*(n+2)+1)]
        pts = lambda off: [(x, yc+sg*A*math.sin(math.pi*(x+W/2)/p)+off, d+.028+sg*.022*math.cos(math.pi*(x+W/2)/p), .024) for x in xs]
        return [spl(nm+"_a", pts(.020), c), spl(nm+"_b", pts(-.020), c)]
    eyes = grp("Eyes", [ball("button", [0, yc, d], [.07, .07, .075], c, repeat=lin(n, sx=p)),
                        grp("rings", [{"name": "ring", "preset": "torus", "at": [0, yc, d+.004], "major": .058, "minor": .011, "axis": "z", "color": c}], repeat=lin(n, sx=p))])
    s += [grp("Strands", [*strand("up", 1), *strand("down", -1), clip(-W/2, W/2, c=c)]), eyes]
    return one("Mass: plinth and crown mouldings round a plain band. Two strands, each a pair of round cords, waving against each other; at every crossing one passes over and the other under, turn and turn about. A ringed button in each of the six eyes. Back flat on z = 0. 1.5 m, ends flat: repeats every 1.5 m.",
        "frieze", ["guilloche", "braid band", "interlace", "trim", "moulding"], s, "travertine", mount="wall")

@design("entablature/frieze_anthemion")
def _():
    c, d, W = TRAV, .08, 1.5; mid = .46
    low = [("f", .08, .05), ("r", .03, .04)]; y1, y2, s = framed(c, W, d, low, mid, F_TOP); z = d
    def petal(nm, pts, r, **k): return spl(nm, [(x, y1+y, z+zz, rr*r) for x, y, zz, rr in pts], c, **k)
    lotus = grp("lotus", [petal("spike", [(0, .15, .008, .7), (0, .29, .016, 1.3), (0, .43, .002, .25)], .02),
                          petal("wing", [(.012, .15, .01, .8), (.050, .28, .016, 1.1), (.105, .385, .012, 1.0), (.180, .415, .002, .3)], .019, mirror="x"),
                          petal("inner", [(.008, .16, .008, .7), (.020, .27, .014, 1.0), (.048, .37, .002, .25)], .016, mirror="x"),
                          box("collar", [0, y1+.135, z+.014], [.11, .045, .044], c, round=.3), box("collar_top", [0, y1+.175, z+.012], [.085, .022, .036], c, round=.3),
                          petal("calyx", [(.01, .12, .012, 1.0), (.04, .06, .01, .9), (.10, .035, .002, .5)], .018, mirror="x")])
    def volute(x, y, R, hand):
        pts = [(x+hand*px, y+py, z+.012, .015*(1-.4*i/20)) for i, (px, py) in enumerate(spiral(R, R*.28, 1.6, start=90, step=40))]
        return pts
    stem = grp("stems", [petal("stem", [(px, py, .012, .9) for px, py in ((-.305, .035), (-.24, .045), (-.17, .10))]+[(-.12+x, .075+y, .012, .9-.4*i/14) for i, (x, y) in enumerate(spiral(.052, .016, 1.4, start=90, step=36))], .017),
                         petal("stem2", [(px, py, .012, .9) for px, py in ((-.305, .035), (-.34, .05), (-.36, .09))]+[(-.375+.0, .11, .012, .6)], .015)])
    pal = grp("palm", [palmette("palmette", .34, .40, .065, c, at=[0, y1+.05, z-.006], pairs=4, scrolls=False),
                       petal("volute", [(x, y, 0, r/.015) for x, y, _, r in [(a, b-y1, c_, r_) for a, b, c_, r_ in volute(.085, y1+.075, .055, 1)]], .015, mirror="x")])
    lot = grp("lotus_row", [grp("row", [lotus], repeat=lin(2, sx=.75))])
    link = grp("links", [petal("arc", [(.11, .05, .010, .8), (.20, .025, .014, 1.0), (.29, .04, .012, .9), (.34, .09, .008, .6), (.31, .12, .002, .3)], .016, mirror="x"),
                         petal("arc2", [(.375, .10, .010, .8), (.375, .03, .012, .8)], .016)], mirror="x")
    pals = grp("palm_row", [grp("row", [pal], repeat=lin(3, sx=.75))])
    s.append(grp("Relief", [pals, lot, link, clip(-W/2, W/2, y1-.01, y2+.01, c=c)]))
    return one("Mass: plinth and crown mouldings round a plain band. Kit palmettes and lotus flowers (a spike between two curling petals over a bound collar) in turn, joined along the foot by scrolling stems. Back flat on z = 0. 1.5 m: a palmette in the middle, half a palmette at each end, so it repeats every 1.5 m.",
        "frieze", ["anthemion", "palmette frieze", "lotus frieze", "trim", "ornament band"], s, "travertine", mount="wall")

@design("entablature/frieze_garland")
def _():
    c, d, W = MARBLE, .09, 1.5
    low = [("f", .08, .045), ("r", .03, .04), ("h", .03, .035, .012)]; top = [("h", .035, .012, .04), ("f", .02, .045), ("o", .035, .045, .07), ("f", .065, .08)]
    y1, y2, s = framed(c, W, d, low, .72, top); z = d-.02; ym = (y1+y2)/2
    s[1] = grp("ground", [s[1], box("panel", [0, ym, d+.02], [1.30, .58, .08], c, mode="sub")])
    frame = grp("Frame", [box("side", [.67, ym, d], [.035, .65, .036], c, mirror="x", round=.3), box("rail", [0, ym+.3075, d], [1.375, .035, .036], c, round=.3), box("rail_low", [0, ym-.3075, d], [1.375, .035, .036], c, round=.3)])
    hy = y2-.20; hx = .50
    garl = swag("Garland", 2*hx, .29, .062, c, per=8, at=[0, hy, z-.004])
    drop = [spl("cord", [(0, .0, .02, .014), (0, -.30, .02, .016)], c)]+[leaf(f"l{i}_{s_}", [s_*.024, -.085-.05*i, .025+.002*i], .11, .05, .036, -90+s_*30, c) for i in range(4) for s_ in (-1, 1)]+[leaf("tip", [0, -.31, .03], .10, .048, .036, -90, c)]
    drops = grp("Drops", [grp("drop", drop, at=[hx, hy, z])], mirror="x")
    knobs = grp("Knobs", [rosette("knob", .06, .06, c, at=[hx, hy, z], petals=8)], mirror="x")
    ribbon = grp("Ribbons", [spl("ribbon", [(hx-.02, hy+.03, z+.028, .016), (hx-.09, hy+.11, z+.03, .020), (hx-.17, hy+.09, z+.028, .018), (hx-.22, hy+.02, z+.028, .020), (hx-.30, hy+.03, z+.026, .012)], c, mirror="x"),
                             spl("ribbon_up", [(hx, hy+.05, z+.022, .014), (hx+.02, hy+.11, z+.025, .018), (hx-.025, hy+.15, z+.022, .009)], c, mirror="x")])
    s += [frame, garl, drops, knobs, ribbon]
    return one("Mass: a marble block with a sunk panel in a raised frame between a moulded foot and cornice. A garland of herringbone leaves with fruit at its belly hangs from two flower knobs, a drop of leaves under each, ribbons curling from the knots. Back flat on z = 0. 1.5 m, ends flat: repeats.",
        "relief", ["garland", "swag", "festoon", "carved panel", "frieze"], s, "marble", mount="wall")


# ---- flat (low segmental) arches: intrados radius 1.375, half angle 28.7 degrees, ring .5
RI, RO, TH = 1.375, 1.875, 28.7
def radial(n, a, shape):
    """shape built at the top of the ring (y up), turned `a` degrees round the arch's centre."""
    return grp(n, shape if isinstance(shape, list) else [shape], rotate=[0, 0, round(a, 3)])
def sector(nm, a0, a1, ri, ro, depth, c, **k):
    """Piece of a ring round the z axis between angles a0..a1 (degrees from upright, anticlockwise)."""
    cut = lambda i, a, sg: grp(f"end{i}", [box("half", [sg*1.1, 0, 0], [2.2, 4.4, 1.4], c)], rotate=[0, 0, a], mode="sub")
    return grp(nm, [cyl("o", [0, 0, 0], ro, depth, c, axis="z", **k), cyl("i", [0, 0, 0], ri, depth+1, c, axis="z", mode="sub"), cut(0, a1, -1), cut(1, a0, 1)])

@design("arches/arch_segment_stone")
def _():
    c = TRAV; Y = -RI*math.cos(math.radians(TH)); w = 2*TH/3; blocks = []
    r = random.Random(4)
    for i, col in enumerate((TRAV, TRAV_L, TRAV)):
        a0 = -TH+w*i; kids = [sector("body", a0, a0+w, RI+.004*i, RO+(.012 if i == 1 else 0), .50+.006*i, col),
                               sector("margin", a0+1.5, a0+w-1.5, RI+.045, RO-.045, .53+.006*i, col, round=.02)]
        for j in range(5):
            a = math.radians(a0+w*r.uniform(.15, .85)); rr = r.uniform(RI+.09, RO-.09)
            kids.append(ball(f"pit{j}", [-rr*math.sin(a), rr*math.cos(a), r.choice([-1, 1])*.268], [r.uniform(.04, .09), r.uniform(.03, .06), .025], col, mode="sub"))
        blocks.append(grp(f"Block{i}", kids))
    joints = [grp(f"joint{i}", [box("cut", [0, (RI+RO)/2, 0], [.016, .7, .9], dark(c))], rotate=[0, 0, a], mode="sub") for i, a in enumerate((-w/2, w/2))]
    # the blocks touch on a core inside the joints
    core = sector("core", -TH+2, TH-2, RI+.06, RO-.06, .44, dark(c))
    body = grp("Blocks", [core, grp("stones", [*blocks, *joints])])
    return one("Mass: a low segmental ring, intrados radius 1.375 over 57 degrees: three wedge blocks with radial ends, open joints on a recessed core, a raised field on each and a few pits. Span 1.32 at the springing, .5 deep. Stands on its two springing corners; goes over a door or window.",
        "arch", ["flat arch", "lintel", "segmental arch", "voussoirs", "stone lintel"], [bound("Arch", [grp("ring", [body], at=[0, Y, 0])], (-.93, -.01, -.29), (.93, .75, .29), c)], "travertine", mount="surface")

@design("arches/arch_segment_brick")
def _():
    Y = -RI*math.cos(math.radians(TH)); n = 17; w = 2*TH/n; br, mo = [], []
    r = random.Random(7)
    for i in range(n):
        a = -TH+w*(i+.5); wd = math.radians(w)*1.56-.014; split = RI+(.19 if i % 2 else .31)
        col = r.choice([BRICK, BRICK, BRICK_L, "#97492f"])
        br.append(radial(f"brick{i}", a, [box("low", [0, (RI+split)/2-.004, 0], [wd-.006, split-RI-.008, .50+.008*r.random()], col, round=.04),
                                          box("high", [0, (split+RO)/2+.004, 0], [wd+.008, RO-split-.008, .50+.008*r.random()], col, round=.04)]))
    br = grp("Bricks", [grp("all", br), sector("ring", -TH, TH, RI, RO, .9, BRICK)])
    br["children"][1]["mode"] = "intersect"
    core = sector("core", -TH+.8, TH-.8, RI+.025, RO-.025, .46, "#c3b49a")
    return dict(about="Mass: a low segmental ring, the same curve as the stone one: 17 upright long bricks fanned to the centre, each column in two pieces split high and low by turns, on a mortar core set back from both faces. Span 1.32 at the springing, .5 deep. Goes over a door or window.",
        is_="arch", aka=["flat arch", "brick lintel", "segmental arch", "relieving arch"], layers=[L("Brick", [grp("Arch", [br], at=[0, Y, 0])], .9), L("Mortar", [grp("Joints", [core], at=[0, Y, 0])], .95)],
        mats={"Brick": "brick", "Mortar": "mortar"}, mount="surface")

@design("arches/keystone_carved")
def _():
    c = TRAV; H = .68; wb, wt = .19, .27; d = .22
    ang = math.degrees(math.atan((wt-wb)/H))
    def trap(nm, inset, z0, z1, col, **k):
        side = lambda i, sg: grp(f"cheek{i}", [box("half", [sg*.2, 0, 0], [.4, 1.2, .9], col)], at=[sg*((wt+wb)/2-inset), H/2, 0], rotate=[0, 0, -sg*ang], mode="sub")
        return grp(nm, [box("slab", [0, H/2, (z0+z1)/2], [2*wt+.04, H-2*inset, z1-z0], col), side(0, 1), side(1, -1)], **k)
    stone = grp("Stone", [trap("block", 0, 0, d, c), trap("panel", .058, d-.035, d+.06, deep(c), mode="sub"),
                          trap("bead_o", .040, d-.01, d+.02, dark(c), mode="seam", blend=.008), box("cap", [0, H-.025, d/2+.006], [2*wt+.012, .05, d+.012], c, round=.1)])
    z = d-.035
    rel = [scroll("scroll", .058, .075, c, at=[.064, .135, z+.014], turns=1.7, back=False, mirror="x", hand=1),
           acanthus("leaf", .27, .40, c, at=[0, .17, z+.008], curl=.12, lean=.04, lobes=4),
           box("band", [0, .175, z+.022], [.10, .038, .05], c, round=.3), ball("bud", [0, .105, z+.012], [.05, .09, .05], c),
           spl("sprig", [(.02, .17, z+.01, .014), (.09, .21, z+.014, .012), (.11, .27, z+.012, .010), (.085, .29, z+.01, .006)], c, mirror="x")]
    return one("Mass: a wedge block .54 wide at the top, .38 at the foot and .68 high, back flat on z = 0. Cut: a sunk panel with a line round it. In it two spiral scrolls tied by a band, an acanthus leaf rising from them with a tip rolling forward, a curling sprig each side.",
        "keystone", ["carved keystone", "arch stone", "voussoir", "acanthus keystone"], [bound("Keystone", [stone, grp("Relief", rel)], (-.285, 0, 0), (.285, .682, .27), c)], "travertine", mount="wall")

@design("arches/semidome")
def _():
    R, ri = 1.94, 1.70; c = CONC
    front = lambda z0, z1, col: box("half", [0, 3, (z0+z1)/2], [6, 6, z1-z0], col, mode="intersect")
    shell = grp("Shell", [ball("outer", [0, 0, 0], [2*R]*3, c), ball("inner", [0, 0, 0], [2*ri]*3, "#9d9686", mode="sub"), front(-3, 0, c),
                          grp("lifts", [cyl("lift", [0, .55, 0], 2.2, .02, "#8d8676", repeat=lin(ny=3, sy=.42))], mode="seam", blend=.016)])
    ring_ = lambda nm, ro, rin, t, z, col: grp(nm, [cyl("o", [0, 0, z], ro, t, col, axis="z"), cyl("i", [0, 0, z], rin, t+1, col, axis="z", mode="sub"), front(-1, 1, col)])
    joints = grp("joints", [box("joint", [0, 0, 0], [.016, .8, 1], MARBLE_D, repeat=rad(14, 1.84, "z"))], rotate=[0, 0, 360/28], mode="sub")
    rim = grp("Rim", [ring_("stones", 2.0, 1.66, .24, -.08, MARBLE), ring_("lip", 2.0, 1.90, .05, .055, MARBLE), ring_("bead", 1.73, 1.66, .045, .05, MARBLE), joints])
    return dict(about="Mass: a quarter sphere shell of concrete .24 thick, radius 1.94, open to the front, with the lines of its pouring lifts. Its front edge carries a rim of marble wedge stones with a raised outer lip and inner bead. Stands on its springing: set it on top of a niche.",
        is_="dome", aka=["half dome", "semi dome", "apse", "niche head", "conch"], layers=[L("Concrete", [shell], .95), L("Marble", [rim], .45)], mats={"Concrete": "concrete", "Marble": "marble"}, mount="surface")


# ---- walls 3 x 3 x .5
@design("walls/wall_reticulate")
def _():
    c = "#b39c74"; P = .25; mortar = "#837761"
    bands = []
    for i, (y, h) in enumerate(((0, .32), (1.36, .32), (2.68, .32))):
        bands.append(grp(f"Band{i}", brickwork(3, h, .52, y=y, course=h/3, length=.5, proud=4, seed=i+2)))
    cuts = []
    for i, a in enumerate((45, -45)):
        cuts.append(grp(f"diag{i}", [box("groove", [0, 0, .25], [.032, 6, .06], mortar, rotate=[0, 0, a], mirror="z", repeat=lin(25, sx=P))], at=[0, 1.5, 0], mode="sub"))
    r = random.Random(5); proud = []
    cells = [(a, b) for a in range(-10, 11) for b in range(4, 21) if (a+b) % 2 and (.34 < b*P/2-.12 and b*P/2+.12 < 1.36 or 1.68 < b*P/2-.12 and b*P/2+.12 < 2.68)]
    for i, (a, b) in enumerate(r.sample(cells, 22)):
        proud.append(box(f"tone{i}", [a*P/2, b*P/2, r.choice([-1, 1])*.222], [.154, .154, .064], r.choice(["#c0ab85", "#c0ab85", "#9e855f", "#a9906c"]), rotate=[0, 0, 45], round=.06))
    field = [box("field", [0, .83, 0], [3, 1.08, .50], c), box("field_up", [0, 2.18, 0], [3, 1.02, .50], c), *cuts]
    return dict(about="Mass: a slab of small tufa pyramids set on the diagonal: two families of grooves at 45 degrees, .25 apart along the wall, cut into both faces, some stones a shade lighter or darker and a little proud. Three brick bands of three courses each, at the foot, middle and top. 3 x 3 x .5 m, ends flush and square: net and bond continue in a copy.",
        is_="wall", aka=["opus reticulatum", "net wall", "diamond wall", "roman wall"], layers=[L("Limestone", [grp("Net", field), grp("Tones", proud)], .9), L("Brick", bands, .9)],
        mats={"Limestone": "limestone", "Brick": "brick"}, sockets=ENDS)

@design("walls/wall_rubble")
def _():
    r = random.Random(11); cols = ["#a99c88", "#958a7a", "#b6a78d", "#a48a70", "#8b8780"]
    hs = [r.uniform(.24, .34) for _ in range(10)]; f = 3.0/sum(hs); y = 0; stones = []
    for i, h in enumerate(h*f for h in hs):
        x = -1.5-(.17 if i % 2 else 0)
        while x < 1.44:
            w = r.uniform(.24, .45)
            if 1.5-(x+w) < .14: w = 1.56-x
            z = r.choice([.0, .008, .016])
            sw, sh = w-.012, h*r.uniform(.92, 1.02)
            stones.append(box(f"s{len(stones)}", [x+w/2, y+h/2+r.uniform(-.012, .012), .185+z], [sw, sh if i else sh+.02, .13], r.choice(cols), round=r.uniform(.85, 1.0), rotate=[0, 0, round(r.uniform(-7, 7), 1)]))
            x += w
        y += h
    st = grp("Stones", [grp("face", stones, mirror="z"), clip(-1.5, 1.5, 0, 3.0, c=cols[0])])
    core = box("core", [0, 1.495, 0], [3, 2.99, .40], "#7f7363")
    return dict(about="Mass: a mortar core .4 thick faced on both sides with rounded field stones of unequal size in rough courses, five tones, each tilted a little. 3 x 3 x .5 m; stones at the ends and top are cut off flush, so it repeats in a row.",
        is_="wall", aka=["rubble wall", "stone wall", "field stone wall", "cobble wall"], layers=[L("Limestone", [st], .95), L("Mortar", [core], .98)], mats={"Limestone": "limestone", "Mortar": "mortar"}, sockets=ENDS)

@design("walls/wall_ruined")
def _():
    r = random.Random(3); PL, PLD = "#d6cab0", "#b3a689"
    steps = [(-1.28, -1.05, 2.86), (-1.05, -.80, 2.70), (-.80, -.62, 2.48), (-.62, -.30, 2.55), (-.30, -.08, 2.20), (-.08, .22, 2.05), (.22, .42, 2.24), (.42, .70, 2.50), (.70, .86, 2.42), (.86, 1.08, 2.72), (1.08, 1.28, 2.90)]
    def broken(col, z): return grp("Break", [box("bite", [(a+b)/2, h+1, z], [b-a+.18, 2, 1.0], col, rotate=[0, 0, round(r.uniform(-6, 6), 1)]) for a, b, h in steps], mode="sub")
    state = r.getstate(); cutb = broken(BRICK_D, 0); r.setstate(state); cutp = broken(PLD, 0)
    for k in cutp["children"]: k["at"][1] -= .03
    brick = grp("Body", [grp("courses", brickwork(3, 3, .46, proud=8, seed=4, course=.10, length=.42)), cutb])
    def patch(nm, x, y, R, n, seed, face):
        q = random.Random(seed); kids = []
        for i in range(n):
            a, t = q.uniform(0, 2*math.pi), q.uniform(.2, .9)
            kids.append(cyl(f"c{i}", [x+R*t*math.cos(a), y+R*t*.7*math.sin(a), face*.3], R*q.uniform(.25, .52), .15, PLD, axis="z"))
            kids.append(box(f"b{i}", [x+R*t*1.25*math.cos(a+1), y+R*t*.8*math.sin(a+1), face*.3], [R*q.uniform(.4, .7), R*q.uniform(.15, .3), .15], PLD, rotate=[0, 0, round(q.uniform(-40, 40))]))
        return kids
    holes = []
    for i, (x, y, R, face) in enumerate(((-1.3, .35, .55, 1), (1.05, .75, .48, 1), (1.35, 1.25, .30, 1), (.15, 1.95, .36, 1), (-.75, 2.35, .22, 1), (-.2, .15, .25, 1),
                                         (1.25, .3, .5, -1), (-.8, 1.3, .45, -1), (.35, 2.0, .35, -1))):
        holes += patch(f"p{i}", x, y, R, 7, 20+i, face)
    skin = grp("Plaster", [box("coat", [0, 1.5, 0], [3, 3, .50], PL), box("hollow", [0, 1.5, 0], [3.2, 3.2, .455], PL, mode="sub"), grp("Fallen", holes, mode="sub"), cutp])
    # loose bites so the plaster's edge is not on the brick's
    return dict(about="Mass: a brick wall .46 thick with its joints, plastered on both faces. The top is broken away in steps, lowest in the middle, the ends still full height; the plaster has fallen off in ragged patches and shows the bricks. 3 x 3 x .5 m, ends flush and square for wall sockets.",
        is_="wall", aka=["broken wall", "ruined wall", "ruin", "crumbling wall", "plaster wall"], layers=[L("Brick", [brick], .9), L("Plaster", [skin], .85)],
        mats={"Brick": "brick", "Plaster": {"material": "plaster", "condition": ["broken"]}}, sockets=ENDS)

@design("walls/wall_battlement")
def _():
    c = TRAV
    body = grp("Blocks", blockwork(3, 2.56, .8, c, rows=6, per=3, proud=.022))
    plin = run("Plinth", 3, [("f", .20, .035), ("h", .06, .035, .0)], c, .40, mirror="z")
    course = run("String", 3, [("o", .09, .0, .05), ("f", .12, .07), ("f", .05, .055)], c, .40, at=[0, 2.52, 0], mirror="z")
    corbel = grp("Corbels", [box("corbel", [0, 2.45, .43], [.13, .17, .09], c, round=.15, mirror="z", repeat=lin(6, sx=.5))])
    para = [box("parapet", [0, 3.01, .31], [3, .52, .26], c), box("kerb", [0, 2.84, -.37], [3, .18, .14], c),
            box("merlon", [0, 3.43, .31], [.60, .38, .26], c, repeat=lin(3, sx=1.0)), box("caps", [0, 3.635, .31], [.66, .07, .32], c, round=.2, repeat=lin(3, sx=1.0)),
            box("sills", [0, 3.28, .31], [.42, .05, .31], c, repeat=lin(2, sx=1.0)), box("sill_end", [1.45, 3.28, .31], [.10, .05, .31], c, mirror="x"),
            box("slit", [0, 3.42, .31], [.055, .20, .4], dark(c), mode="sub", repeat=lin(3, sx=1.0)),
            grp("lines", [box("bed", [0, 3.01, .44], [3.1, .014, .03], dark(c)), box("heads", [0, 2.88, .44], [.014, .26, .03], dark(c), repeat=lin(5, sx=.6)),
                          box("heads_up", [0, 3.14, .44], [.014, .26, .03], dark(c), repeat=lin(6, sx=.5)), box("merlon_bed", [0, 3.45, .44], [3.1, .014, .03], dark(c))], mode="sub"),
            box("paving", [0, 2.76, -.04], [.012, .04, .66], dark(c), mode="sub", repeat=lin(5, sx=.6))]
    deck = box("walkway", [0, 2.68, 0], [3, .16, .84], c)
    return one("Mass: a wall of big squared blocks .8 thick on a plinth, a corbelled string course, a flat walkway at 2.76 with a low kerb behind, and a parapet in front with three merlons a metre apart, each with a slit and a cap. 3 x 3.67 x .8 m, half a crenel at each end: repeats in a row.",
        "wall", ["battlement", "rampart", "city wall", "fortress wall", "crenellated wall"], [body, grp("Courses", [plin, course, corbel, deck]), grp("Parapet", para)], "travertine", sockets=ENDS)


@design("windows/window_brick_arch")
def _():
    c = TRAV
    frame = [box("sill", [0, .06, 0], [1.10, .12, .60], c, round=.05), box("sill_under", [0, .135, 0], [1.0, .035, .56], c),
             box("jamb", [.415, .64, 0], [.13, 1.04, .54], c, mirror="x"), box("lintel", [0, 1.22, 0], [1.02, .14, .56], c), box("lintel_cap", [0, 1.30, 0], [1.08, .035, .59], c, round=.1),
             box("jamb_line", [.405, .64, .27], [.014, 1.04, .03], dark(c), mode="sub", mirror="xz"), box("lintel_line", [0, 1.215, .28], [.84, .014, .03], dark(c), mode="sub", mirror="z")]
    a, rise, y0 = .52, .17, 1.31; R = (a*a+rise*rise)/(2*rise); yc = y0+rise-R; th = math.degrees(math.asin(a/R))
    tym = grp("tympanum", [cyl("disc", [0, yc, 0], R+.008, .51, c, axis="z"), box("above", [0, y0+.3, 0], [2, .6, 1], c, mode="intersect")])
    n = 17; w = 2*th/n; br = []
    for i in range(n):
        br.append(grp(f"brick{i}", [box("brick", [0, R+.115, 0], [math.radians(w)*(R+.11)-.012, .23, .57], (BRICK, BRICK_L)[i % 3 == 1], round=.05)], rotate=[0, 0, round(-th+w*(i+.5), 3)]))
    mort = grp("mortar", [cyl("o", [0, 0, 0], R+.205, .53, "#c3b49a", axis="z"), cyl("i", [0, 0, 0], R+.012, 1, "#c3b49a", axis="z", mode="sub"),
                          grp("e0", [box("half", [-.7, 0, 0], [1.4, 2.4, .8], "#c3b49a")], rotate=[0, 0, th-.7], mode="sub"), grp("e1", [box("half", [.7, 0, 0], [1.4, 2.4, .8], "#c3b49a")], rotate=[0, 0, .7-th], mode="sub")], at=[0, yc, 0])
    grille = [cyl("bar", [0, .655, 0], .018, 1.06, IRON, repeat=lin(3, sx=.175)), box("rail", [0, .64, 0], [.74, .032, .032], IRON, repeat=lin(ny=4, sy=.235)),
              grp("knots", [ball("knot", [0, 0, 0], [.055]*3, IRON, repeat=lin(3, sx=.175))], at=[0, .64, 0], repeat=lin(ny=4, sy=.235))]
    return dict(about="Mass: a moulded stone sill, two jambs and a lintel round a .7 x 1.04 m light; over the lintel a stone tympanum under a low arch of 17 upright bricks. An iron grille of three bars and four rails with knots, set in the middle of the depth. Cut: a rectangle hidden behind the frame.",
        is_="window", aka=["arched window", "barred window", "brick arch window", "grille window"],
        layers=[L("Travertine", [bound("Stone", [grp("Frame", frame), tym], (-.56, 0, -.31), (.56, 1.5, .31), c)], .8), L("Brick", [bound("Arch_bricks", [grp("Arch", br, at=[0, yc, 0])], (-.68, 1.25, -.3), (.68, 1.73, .3), BRICK)], .9), L("Mortar", [bound("Bed", [mort], (-.66, 1.25, -.28), (.66, 1.70, .28), "#c3b49a")], .95), L("Iron", [grp("Grille", grille)], .5, .9)],
        mats={"Travertine": "travertine", "Brick": "brick", "Mortar": "mortar", "Iron": "wrought_iron"}, mount="opening", cut={"shape": "rect", "at": [0, .07, 0], "size": [.82, 1.19]})

@design("doors/doorway_arch_stone")
def _():
    c = TRAV; sp = 1.82; kids = []
    step = [box("threshold", [0, .06, 0], [2.24, .12, .68], c, round=.05), box("sill", [0, .135, 0], [1.42, .04, .58], c, round=.1)]
    jambs = []
    for i, (y0, y1) in enumerate(((.12, .68), (.68, 1.18), (1.18, 1.66))):
        jambs.append(box(f"block{i}", [.875, (y0+y1)/2, 0], [.35-(.012 if i % 2 else 0), y1-y0+.004, .54], (TRAV, TRAV_L, TRAV)[i], mirror="x", round=.035))
        jambs.append(box(f"field{i}", [.89, (y0+y1)/2, 0], [.24, y1-y0-.09, .575], (TRAV, TRAV_L, TRAV)[i], mirror="x", round=.1))
    jambs.append(box("jamb_core", [.875, .9, 0], [.30, 1.6, .50], dark(c), mirror="x"))
    imp = square("Impost", .175, [("f", .04, .012), ("h", .05, .012, .05), ("f", .03, .055), ("f", .055, .07)], c, b=.27)
    imps = grp("Imposts", [imp], at=[.875, 1.65, 0], mirror="x")
    arch = arch_ring("Arch", .70, 1.05, .57, c, stones=9, key=1.5, steps=0, at=[0, sp, 0])
    def trim(x):
        if x.get("name") in ("opening",): x["size"][1] = .8
        if x.get("name") == "joint": x["size"] = [.012, 1.0, .8]
        if x.get("name") == "upper_half": x.update(at=[0, .7, 0], size=[2.4, 1.4, .8])
        if str(x.get("name", "")).startswith("cheek"):
            for h in x["children"]: h.update(at=[h["at"][0]/10, 0, 0], size=[.4, 1.2, .9])
        else:
            for k in x.get("children", []): trim(k)
    trim(arch)
    hood = grp("Hood", [cyl("o", [0, 0, 0], 1.11, .60, c, axis="z"), cyl("i", [0, 0, 0], 1.035, 1, c, axis="z", mode="sub"), box("up", [0, .7, 0], [2.4, 1.4, .8], c, mode="intersect")], at=[0, sp, 0])
    return one("Mass: a threshold, two jambs of three dressed blocks with raised fields, moulded imposts, and a round arch of nine wedge stones with a big keystone under a thin hood moulding. Opening 1.4 m wide, 2.5 m high. Cut: a round-headed hole running behind the middle of the frame.",
        "doorway", ["arched doorway", "stone door frame", "archway", "portal", "entrance"], [bound("Doorway", [grp("Step", step), grp("Jambs", jambs), imps, arch, hood], (-1.13, 0, -.36), (1.13, 3.05, .36), c)], "travertine",
        mount="opening", cut={"shape": "arch", "at": [0, 0, 0], "size": [1.75, 2.695]})


@design("roofs/roof_ridge")
def _():
    W, dz = 3.0, 1.25; H = dz*math.tan(math.radians(25)); l = math.hypot(dz, H); y = .20
    tiles = tile_roof("Slope", W, dz, H, antefix=False, at=[0, y, 0])
    both = grp("Tiles", [tiles], mirror="z")
    ridge = [ridge_tiles("Ridge", W, .135, at=[0, y+H+.035, 0]), box("bed", [0, y+H-.02, 0], [W, .10, .17], TERRA_D)]
    wood = grp("Timber", [grp("slope", [box("boards", [0, l/2, -.022], [W, l-.03, .05], OAK), box("rafters", [0, l/2-.02, -.10], [.11, l-.08, .13], OAK, round=.04, repeat=lin(4, sx=.75)),
                                        box("board_gaps", [0, l/2, -.047], [W+1, .014, .02], "#4c3423", mode="sub", repeat=lin(1, 5, 1, 0, .28, 0))], at=[0, 0, dz], rotate=[25-90, 0, 0])], at=[0, y, 0], mirror="z")
    beam = box("ridge_beam", [0, y+H-.19, 0], [W, .18, .14], OAK, round=.04)
    return dict(about="Mass: two slopes of 25 degrees of the kit's flat and half round tiles, as on roof_tegula, meeting under a row of half round ridge tiles with collars; boards, rafters and a ridge beam below. 3 m along the ridge, 2.5 m across: repeats every 3 m and sits at the head of two roof slopes.",
        is_="roof", aka=["roof ridge", "tiled roof", "roman roof", "roof crest"], layers=[L("Terracotta", [both, *ridge], .85), L("Wood", [wood, beam], .85)], mats={"Terracotta": "roof_tile", "Wood": "lumber"}, mount="roof")

@design("roofs/antefix_palmette")
def _():
    c, hi, d = TERRA, TERRA_L, .045
    a, sp, top = .165, .19, .43; rise = top-sp; off = (rise*rise-a*a)/(2*a); R = off+a
    def arch_(nm, z0, z1, grow, col, **k):
        t = z1-z0; z = (z0+z1)/2
        cap = grp("cap", [cyl("l", [off, sp, z], R+grow, t, col, axis="z"), cyl("r", [-off, sp, z], R+grow, t, col, axis="z", mode="intersect"), box("up", [0, sp+.3, z], [1, .6, t+.01], col, mode="intersect")])
        return grp(nm, [cap, box("low", [0, (sp+.03)/2, z], [2*(a+grow), sp-.02, t], col)], **k)
    slab = grp("Slab", [arch_("ground", 0, d, 0, c), arch_("sink", d-.012, d+.2, -.018, "#9a5034", mode="sub")])
    y0 = .135; petals = []
    for i, (ang, ln, wd) in enumerate(((0, .27, .056), (19, .22, .050), (38, .18, .048), (58, .162, .045), (79, .152, .041))):
        p = [ball("loop", [0, ln-ln*.36, d-.006], [wd, ln*.74, .040], hi), ball("dish", [0, ln-ln*.35, d+.016], [wd*.48, ln*.56, .026], c, mode="sub"), spl("stem", [(0, .02, d-.006, .008), (0, ln*.35, d-.004, .011)], hi)]
        petals.append(grp(f"petal{i}", p, at=[0, y0, 0], rotate=[0, 0, -ang]) if not ang else grp(f"pair{i}", [grp("p", p, at=[0, y0, 0], rotate=[0, 0, -ang])], mirror="x"))
    fan = [grp("heart", [ball("heart", [0, y0, d-.004], [.085, .10, .045], hi), cyl("rib", [0, y0+.012, d+.02], .006, .07, c, round=1, mode="sub")])]
    scr = [scroll("scroll", .062, .05, hi, at=[.073, .108, d], turns=1.8, back=False, mirror="x", hand=1),
           spl("tail", [(.13, .10, d, .012), (.165, .06, d, .011), (.19, .075, d, .009), (.18, .095, d, .006)], hi, mirror="x"),
           spl("root", [(.012, .12, d, .012), (.012, .06, d, .009), (.03, .048, d, .008)], hi, mirror="x")]
    foot = box("foot", [0, .024, d*.75], [.41, .048, d*1.5+.012], c, round=.08)
    return dict(about="Mass: a terracotta slab with a pointed round head, sunk inside a raised rim, on a foot strip. In raised relief a fan of nine looped petals from a heart leaf, two spiral scrolls under it with curling tails. Back flat on z = 0: it closes a cover tile at the eave.",
        is_="antefix", aka=["palmette antefix", "roof ornament", "tile end", "acroterion"], layers=[L("Terracotta", [slab, grp("Relief", petals+fan+scr), foot], .85)], mats={"Terracotta": "terracotta"}, mount="roof")

@design("roofs/finial_stone")
def _():
    c = TRAV
    foot = square("Foot", .19, [("f", .10, .09), ("f", .04, .06), ("h", .16, .055, -.075), ("f", .02, -.07), ("f", .075, -.035)], c)
    y = .395
    neck = turned("Neck", [("r", .045, .105), ("f", .03, .085)], c, at=[0, y, 0])
    pts = [(.075, 0), (.115, .03), (.148, .08), (.167, .14), (.172, .20), (.166, .26), (.150, .32), (.125, .375), (.092, .425), (.052, .465), (.022, .488), (0, .50)]
    egg = lathe("egg", [0, y+.065+.25, 0], [[r, round(h-.25, 4)] for r, h in pts], c)
    return one("Mass: a square foot in steps: a plinth, a fillet, a concave pyramid and a square cap, one profile mitred round four sides. On it a turned roll and neck carrying a smooth pointed egg. .9 m high, for a gable, a post or a gate pier.",
        "finial", ["pine cone finial", "stone egg", "post top", "pinecone", "roof ornament"], [foot, neck, egg], "travertine", mount="surface")

@design("orders/balustrade")
def _():
    c = MARBLE; X = .90
    def post():
        return grp("post", [square("base", .145, [("f", .09, .035), ("r", .035, .03), ("f", .02, .01)], c), box("shaft", [0, .54, 0], [.29, .80, .29], c),
                            box("panel", [0, .53, .145], [.18, .58, .03], deep(c), mode="sub", mirror="z"), box("panel_side", [.145, .53, 0], [.03, .58, .18], deep(c), mode="sub", mirror="x"),
                            square("cap", .145, [("f", .03, .012), ("o", .04, .012, .045), ("f", .065, .06)], c, at=[0, .915, 0])])
    posts = grp("Posts", [grp("p", [post()], at=[X, 0, 0])], mirror="x")
    W = 2*X-.28
    low = run("Base_rail", W, [("f", .08, .035), ("r", .03, .03), ("f", .045, .0)], c, .11, mirror="z")
    top = run("Top_rail", W, [("f", .03, .0), ("h", .035, .0, .03), ("f", .065, .045), ("r", .015, .035)], c, .11, at=[0, .855, 0], mirror="z")
    bal = grp("Balusters", [baluster("b", .71, .095, c)], at=[0, .15, 0], repeat=lin(5, sx=W/5))
    return one("Mass: five turned vase balusters with square blocks, between a moulded base rail and hand rail, closed by two square posts with sunk panels and moulded base and cap. 2.1 m long, 1.05 m high.",
        "balustrade", ["railing", "balcony rail", "parapet", "baluster fence"], [posts, low, top, bal], "marble", mount="surface")


if __name__ == "__main__":
    for i in sys.argv[1:] or DESIGNS: DESIGNS[i]()
