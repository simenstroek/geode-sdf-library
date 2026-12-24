"""Greek (and two Roman) pieces: ten redone, twelve new. python tools/designs/gr_a2.py [id ...]
Writes candidates/cNN.json (keeps the number it used before, in _scratch/gr_a2/nums.json). FLAT=1 leaves the ceiling coffer facing +z to look at it."""
import json, math, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import classical_kit as ck
import gr_a1 as a1
import ro_h1 as ro
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from classical_kit import spl

GM, GM_D, BLUE, BLUE_D, RED, CREAM, STONE = a1.GM, a1.GM_D, a1.BLUE, a1.BLUE_D, a1.RED, a1.CREAM, a1.STONE
RM, RM_D, BRONZE, BRONZE_D, IRON, BONE, WOOD, WOOD_D, GOLD = ck.MARBLE, ck.MARBLE_D, "#8a6d3a", "#5a4524", "#565a5f", "#dccfae", "#7a4a2c", "#4a2f20", "#c39a3c"
NUMS = ROOT / "_scratch/gr_a2/nums.json"
G, DESIGNS = "greek/architecture/", {}


def design(path):
    def f(fn):
        DESIGNS[path.split("/")[-1]] = (path, fn); return fn
    return f
def save(path, about, is_, aka, layers, mats, mount="ground", style=("classical",), setting=("temple", "town"), **extra):
    d = ROOT / path; nums = json.loads(NUMS.read_text()) if NUMS.exists() else {}
    if path not in nums:
        nums[path] = "c%02d" % (max([0]+[int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")])+1)
        NUMS.parent.mkdir(parents=True, exist_ok=True); NUMS.write_text(json.dumps(nums, indent=1))
    tags = {"schema": 1, "is": is_, "aka": aka, "style": list(style), "setting": list(setting), "mount": mount, "layers": mats, **extra}
    (d / "candidates").mkdir(exist_ok=True)
    (d / "candidates" / f"{nums[path]}.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
    print(path+":"+nums[path])
def mm(*finish, mat="marble", **k): return {"material": mat, **({"finish": list(finish)} if finish else {}), **k}
def marble(about, is_, aka, shapes, painted=False, **k):
    return dict(about=about, is_=is_, aka=aka, layers=[L("Marble", shapes, .5)], mats={"Marble": mm(*(["carved", "painted"] if painted else ["carved"]))}, **k)
def recolor(x, a, b):
    if isinstance(x, list): return [recolor(v, a, b) for v in x]
    if isinstance(x, dict): return {k: (b.get(v, v) if k == "color" else recolor(v, a, b)) if k in ("color", "children") else v for k, v in x.items()}
    return x


# ---------------------------------------------------------------- lions
def big_lion(n, at, s):
    """The head of ro_h1.lion_head_marble without its block: face centre on `at` (on the wall plane), about .7*s across."""
    g = ro.lion_head_marble()["layers"][0]["shapes"][0]["children"]
    head = [x for x in g if not (x["name"] == "block" or x["name"].startswith("chip") or x["name"] == "back")]
    head = recolor(head, None, {ro.MARBLE: GM, ro.MARBLE_D: GM_D})
    return grp(n, [*head, box("back", [0, .445, -.53], [2, 2, 1], GM, mode="sub")], at=[at[0], at[1]-.445*s, at[2]], size=s)

@design(G+"roofs/sima_lion")
def _():
    c = GM; W = 1.0
    block = grp("Gutter", [
        box("body", [0, .12, 0], [W, .24, .50], c),
        box("back_wall", [0, .34, -.14], [W, .22, .22], c),
        S("cylinder", "back_curve", [0, .47, -.02], [.46, W+.2, .34], c, axis="x", mode="sub"),
        box("lip", [0, .262, .215], [W, .05, .09], c),
        box("fascia", [0, .205, .252], [W, .05, .025], c),
        box("foot", [0, .02, .252], [W, .04, .025], c),
        box("ends", [0, .3, 0], [W, 1.2, 2], c, mode="intersect")])
    s = [block, big_lion("Lion", [0, .175, .25], .56)]
    return marble("A marble gutter block: a plain fascia with a lip, the gutter behind it rising to a curved back wall, ends cut square so that blocks run on. On the front the lion head of the Roman hero relief (brow, muzzle, roaring mouth, locks lying back), the water socket in its mouth.",
                  "water_spout", ["lion spout", "gutter", "lion head", "sima", "gargoyle"], s, mount="roof", depicts="lion",
                  sockets={"spout": {"for": "water", "at": [0, .09, .40], "dir": [0, -.3, 1], "size": .05}})

@design(G+"entablature/cornice_lions")
def _():
    c, d, W = GM, .12, 3.0
    s = [ck.run("Bed", W, [("f", .03, .02), ("r", .025, .03)], c, d),
         ck.egg_dart("Eggs", W, 24, .09, .07, c, at=[0, .055, d]),
         box("face", [0, .34, d/2], [W, .40, d], c),
         ck.run("Shelf", W, [("h", .05, .03, .09), ("f", .03, .27), ("f", .10, .29), ("o", .03, .29, .33), ("f", .025, .34)], c, d, at=[0, .50, 0]),
         box("leaf_ground", [0, .845, .33], [W, .22, .10], c),
         box("leaf_paint", [0, .845, .381], [W, .20, .006], RED),
         grp("Leaves", [grp("leaf", [spl("mid", [(0, .755, .383, .016), (0, .84, .392, .022), (0, .93, .385, .004)], c),
                                     spl("in", [(.008, .752, .383, .012), (.040, .815, .388, .017), (.038, .895, .383, .004)], c, mirror="x"),
                                     spl("out", [(.012, .750, .383, .010), (.062, .775, .388, .013), (.080, .845, .383, .004)], c, mirror="x")], repeat=lin(16, sx=.1875))]),
         box("top", [0, .97, .345], [W, .035, .13], c)]
    head = ro.small_lion(c, GM_D)
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        s.append(grp(f"Lion{i}", head, at=[x, .318, d+.085], size=.37))
        s.append(box(f"console{i}", [x, .485, d+.08], [.24, .05, .16], c, round=.15))
    return marble("A run of gutter cornice 3 m long: a bead and egg-and-dart at the foot, a blue field with three lion head spouts a metre apart, each under a small console, a deep shelf that projects well beyond the heads, and above it a row of upright leaves on red under a fillet. Ends cut square; heads at -1, 0 and 1 so that copies keep the pitch.",
                  "cornice", ["lion cornice", "gutter cornice", "sima", "lion frieze", "moulding"], s, painted=True, mount="wall", depicts="lion")


# ---------------------------------------------------------------- capital
@design(G+"orders/capital_corinthian_greek")
def _():
    c, r = GM, a1.R1
    cap = ck.corinthian_capital("Capital", r, c)
    h = 2.5*r; ar = r*.17; B = h-h*.13-ar
    bell = lambda y: r*(1.0+.34*(max(0, y)/B)**2.6)
    w = 2*math.pi*r/8*1.02
    def leaf(n, top_, off):
        """A broad leaf lying on the bell, facing +z, from y 0 to top_, its tip rolled forward."""
        ys = [B*i/8 for i in range(9)]; R = lambda y: bell(y)+off
        skin = lathe("skin", [0, B/2, 0], [[round(R(y), 5), round(y-B/2, 5)] for y in ys], c)
        outline = grp("outline", [S("cylinder", f"o{i}", [0, top_*y, r], [w*a_, 2*r, top_*b], c, axis="z") for i, (y, a_, b) in enumerate(((.22, 1.0, .56), (.52, .94, .44), (.80, .70, .40)))], mode="intersect")
        nicks = [cyl(f"nick{i}", [w*x, top_*y, r], w*.105, 2*r, GM_D, axis="z", mode="sub", mirror="x") for i, (x, y) in enumerate(((.54, .20), (.52, .40), (.45, .68)))]
        onskin = lambda x, y, lift=0: (x, y, math.sqrt(max(0, (R(y)+lift)**2-x*x)))
        veins = [spl(f"rib{i}", [(*onskin(w*x0, top_*.03, -.002), .004), (*onskin(w*x1, top_*.45, -.001), .0048), (*onskin(w*x2, top_*f2, -.002), .003)], c, mirror="x")
                 for i, (x0, x1, x2, f2) in enumerate(((.09, .13, .30, .70), (.19, .27, .44, .50), (.29, .38, .47, .28)))]
        cuts = [spl(f"cut{i}", [(*onskin(w*x0, top_*.08, .001), .004), (*onskin(w*x1, top_*.45, .001), .0055), (*onskin(w*x2, top_*f2, .001), .003)], GM_D, mirror="x", mode="sub")
                for i, (x0, x1, x2, f2) in enumerate(((.05, .065, .12, .82), (.14, .20, .38, .60), (.24, .33, .47, .38)))]
        rib = spl("midrib", [(*onskin(0, top_*f, .004), q) for f, q in ((.02, .012), (.35, .010), (.65, .009), (.9, .008))], c)
        zt = R(top_)
        lip = [spl("over", [(0, top_*.90, R(top_*.9), .014), (0, top_*.99, zt+.018, .018), (0, top_*.975, zt+.042, .018)], c, blend=.012),
               spl("curl", [(0, top_*.975, zt+.050, .024), (w*.14, top_*.962, zt+.046, .022), (w*.26, top_*.925, zt+.028, .016), (w*.34, top_*.87, zt+.008, .008)], c, mirror="x", blend=.012),
               ball("drop", [0, top_*.925, zt+.052], [w*.22, .042, .034], c, blend=.014)]
        def thin(nm, lines, **k):      # splines are never thinner than .01: draw them larger in a scaled group
            return grp(nm, [{**{key: val for key, val in x.items() if key != "mode"}, "points": [[v/.4 for v in q] for q in x["points"]]} for x in lines], size=.4, **k)
        return grp(n, [skin, outline, *nicks, thin("cuts", cuts, mode="sub"), thin("ribs", [*veins, rib]), *lip])
    low, high = leaf("leaf", .50*B, .042), leaf("leaf", .82*B, .020)
    cap["children"][1]["color"] = "#a8a294"
    turn = lambda g, angles: [grp(f"leaf{a_}", g["children"], rotate=[0, a_, 0]) for a_ in angles]
    cap["children"][2] = grp("leaves", [grp("upper", turn(high, (22.5, 67.5)), mirror="xz"), grp("lower", turn(low, (0, 45, 90)), mirror="xz")], at=[0, ar, 0])
    return marble("A Corinthian capital: a roll, a bell covered by two rows of eight broad acanthus leaves, corner scrolls on ribbons rising from between them, small inner scrolls, a flower on each face of an abacus with curved sides.",
                  "capital", ["corinthian capital", "acanthus capital", "column top", "leaf capital"], [cap], mount="surface")


# ---------------------------------------------------------------- acroteria
def fold(n, kids, at):
    """Half a design drawn in a face frame (x = distance from the corner along the face, z = out of the face) and folded round the corner edge at `at`: faces +z and +x."""
    return grp(n, [grp("mirrored", [grp("face", kids, rotate=[0, 45, 0])], mirror="x")], at=at, rotate=[0, 45, 0])
def half_palm(h, c, deepc, t=.07):
    """Half a palmette with one scroll, in a face frame, foot at y 0, h high."""
    y0 = .34*h; kids = [ball("web", [0, y0+.10*h, -t*.22], [.46*h, .46*h, t*.7], deepc)]
    for i, (a, l, w) in enumerate(((0, .66, .19), (22, .60, .17), (45, .53, .155), (68, .45, .14))):
        petal = [ball("petal", [0, l*h*.54, 0], [w*h, l*h*.94, t], c), ball("dish", [0, l*h*.64, t*.56], [w*h*.46, l*h*.62, t*.5], deepc, mode="sub")]
        kids.append(grp(f"petal{i}", petal, at=[0, y0, -t*.14 if i % 2 else 0], rotate=[0, 0, -a]))
    kids += [ball("heart", [0, y0, 0], [.15*h, .14*h, t*1.6], c),
             cyl("stem", [0, y0*.55, -t*.1], .04*h, y0, c),
             a1.volute("scroll", .19*h, t*1.2, c, deepc, at=[.225*h, .235*h, -t*.05], hand=-1),
             spl("tail", [(.225*h, .41*h, 0, .045*h), (.40*h, .32*h, 0, .038*h), (.50*h, .15*h, 0, .028*h), (.60*h, .08*h, 0, .022*h)], c),
             ball("curl", [.57*h, .11*h, 0], [.11*h, .11*h, t*1.2], c),
             box("foot", [.31*h, .03*h, -t*.1], [.66*h, .06*h, t*1.3], c, round=.15)]
    return kids

@design(G+"roofs/acroterion_greek")
def _():
    c = GM
    plinth = ck.square("Plinth", .37, [("f", .065, .006), ("r", .03, .016), ("f", .02, 0), ("o", .03, .004, .036), ("f", .045, .045)], c)
    palm = fold("Palmette", half_palm(.76, c, GM_D, .085), at=[.32, .188, .32])
    return marble("A corner acroterion: a square moulded block; on its corner a palmette folded round the edge, half on each face, with one clean scroll running out each way.",
                  "acroterion", ["palmette", "roof ornament", "corner ornament", "antefix", "akroterion"], [plinth, palm], mount="roof")

@design("roman/architecture/roofs/acroterion_corner")
def _():
    c, d = RM, RM_D; Ln, H0, s = .78, .40, 19.0; t = math.tan(math.radians(s))
    under = lambda y: grp("under", [grp("plane", [box("half", [0, -.6, 0], [2.4, 1.2, 2.4], c)], at=[0, y, 0], rotate=[0, 0, -s])], mode="intersect")
    body = grp("body", [box("block", [Ln/2, H0/2, -Ln/2], [Ln, H0, Ln], c), under(H0-.02),
                        grp("tympanum", [box("panel", [(Ln+.07)/2, H0/2+.085, 0], [Ln-.07, H0, .09], d), grp("top", [grp("plane", [box("half", [0, -.6, 0], [2.4, 1.2, .5], d)], at=[0, H0-.185, 0], rotate=[0, 0, -s])], mode="intersect")], mode="sub"),
                        box("base_line", [0, .045, 0], [1.7, .012, .1], d, mode="sub")])
    cor = ck.run("cornice", .90, [("f", .02, .012), ("h", .03, .012, .04), ("f", .045, .05), ("o", .028, .052, .07), ("f", .017, .075)], c, d=.12, at=[.37, -.14, -.12])
    cornice = grp("slope", [cor], at=[0, H0, 0], rotate=[0, 0, -s])
    clip = lambda: box("end", [(Ln-.2)/2, .3, 0], [Ln+.2, 1.0, .6], c, mode="intersect")
    face = [body, grp("Cornice", [cornice, clip()]), box("pedestal", [.11, H0-.05, -.075], [.22, .15, .15], c, round=.05)]
    palm = half_palm(.52, c, d, .07)
    s_ = [fold("Corner", face, at=[Ln/2, 0, Ln/2]), fold("Palmette", palm, at=[Ln/2-.04, H0+.02, Ln/2-.04])]
    return marble("A gable corner: a square block whose two sloping cornices meet at the corner and fall away along both faces, a sunk triangle under each, and on the corner a palmette folded round the edge with a scroll on each face.",
                  "acroterion", ["palmette", "corner ornament", "gable corner", "roof ornament", "antefix"], s_, mount="roof")


# ---------------------------------------------------------------- bowls
def prof(n, pts, c, **k):
    """Lathe from (radius, height) points in absolute heights."""
    y0, y1 = pts[0][1], pts[-1][1]; m = (y0+y1)/2
    return lathe(n, [0, m, 0], [[round(r, 5), round(y-m, 5)] for r, y in pts], c, **k)
def lobes(n, count, line, c):
    """Upright lobes all round: one rib in the plane x = 0, `line` = (radius from the axis, y, thickness) from the foot up, repeated radially."""
    return grp(n, [grp(f"lobe{i}", [spl("lobe", [(0, y, r, q) for r, y, q in line], c)], rotate=[0, (i+.5)*360/count, 0]) for i in range(count//4)], mirror="xz")

@design("roman/architecture/town/fountain_bowl")
def _():
    c, d = RM, RM_D
    bowl = grp("Bowl", [
        prof("foot", [(.50, 0), (.52, .05), (.50, .09), (.44, .11), (.32, .17), (.28, .23), (.32, .28)], c),
        prof("bowl", [(.26, .27), (.46, .30), (.64, .37), (.75, .47), (.80, .59), (.80, .70), (.82, .80), (.82, .84)], c),
        lobes("lobes", 28, [(.738, .45, .064), (.772, .50, .073), (.788, .57, .077), (.795, .625, .078)], c),
        cyl("band", [0, .685, 0], .825, .035, c, round=1),
        {"name": "rim", "preset": "torus", "at": [0, .84, 0], "major": .82, "minor": .075, "color": c},
        cyl("foot_ring", [0, .235, 0], .33, .045, c, round=1),
        prof("hollow", [(0, .50), (.40, .53), (.62, .62), (.73, .74), (.77, .88), (.77, .98)], d if False else c, mode="sub")])
    jet = grp("Jet", [cyl("seat", [0, .53, 0], .075, .08, BRONZE), cyl("pipe", [0, .66, 0], .030, .24, BRONZE), ball("knob", [0, .79, 0], [.085, .075, .085], BRONZE, blend=.01), cyl("nozzle", [0, .845, 0], .018, .06, BRONZE, round=.4)])
    return dict(about="A marble fountain basin: a moulded round foot, a bowl with twenty-eight upright lobes, a plain band and a thick rolled lip, hollowed, a small bronze jet pipe in the middle.",
                is_="fountain", aka=["fountain bowl", "basin", "labrum", "water bowl"], layers=[L("Marble", [bowl], .5), L("Bronze", [jet], .4, .7)],
                mats={"Marble": mm("carved"), "Bronze": mm(mat="bronze")}, setting=("town", "garden"),
                sockets={"water": {"for": "water", "at": [0, .80, 0], "size": 1.48}, "jet": {"for": "water", "at": [0, .875, 0], "dir": [0, 1, 0], "size": .03}})

@design("greek/props/bath/louterion")
def _():
    c = GM
    stem = [cyl("plinth", [0, .03, 0], .20, .06, c, round=.3), ck.turned("base", [("r", .045, .175), ("f", .012, .14), ("h", .04, .135, .105)], c, at=[0, .055, 0]),
            ck.shaft("shaft", .44, .105, .082, c, flutes=20, plain=(.03, .03), at=[0, .15, 0]),
            ck.turned("neck", [("r", .035, .11), ("f", .02, .088), ("r", .025, .10), ("o", .035, .09, .14)], c, at=[0, .585, 0])]
    bowl = grp("Bowl", [
        prof("body", [(.11, .695), (.23, .72), (.32, .76), (.355, .80), (.362, .85), (.375, .885)], c),
        lobes("lobes", 32, [(.318, .770, .024), (.337, .80, .029), (.350, .835, .031)], c),
        cyl("band", [0, .862, 0], .378, .016, c, round=1),
        {"name": "rim", "preset": "torus", "at": [0, .888, 0], "major": .37, "minor": .030, "color": c},
        prof("hollow", [(0, .785), (.18, .80), (.30, .845), (.348, .905), (.348, .98)], c, mode="sub")])
    return marble("A marble wash basin: a round plinth and moulded base, a fluted column, ringed neck, a wide bowl with thirty-two upright lobes and a rolled rim, hollowed.",
                  "washbasin", ["basin", "louterion", "font", "bird bath", "wash stand"], [*stem, bowl], setting=("bath", "temple", "garden"),
                  sockets={"water": {"for": "water", "at": [0, .875, 0], "size": .66}})


# ---------------------------------------------------------------- sundial, arms
@design("greek/props/town/sundial_hemicycle")
def _():
    c, d = GM, GM_D; H, D, R, f = .50, .36, .265, .18
    block = grp("Block", [
        box("block", [0, (.075+H)/2, 0], [.66, H-.075, D], c, round=.02),
        ball("hollow", [0, H, f], [2*R]*3, c, mode="sub"),
        grp("hours", [box("line", [0, 0, 0], [.0055, 2*R+.1, 2*R], d, repeat=rad(12, 0, "z")), ball("skin", [0, 0, 0], [2*R+.012]*3, d, mode="intersect"),
                      box("short", [0, 0, -R/2-.04-.5*.02], [1, 1, R], d, mode="intersect")], at=[0, H, f], mode="sub"),
        grp("arc", [{"name": "ring", "preset": "torus", "at": [0, 0, 0], "major": R*.954, "minor": .0042, "axis": "z", "color": d}], at=[0, H, f-R*.30], mode="sub")])
    base = [box("plinth", [0, .0475, -.01], [.70, .055, D+.04], c, round=.05)]
    paw = [ball("leg", [0, .062, -.01], [.105, .105, .095], c), ball("pad", [0, .026, .02], [.11, .052, .09], c, blend=.012),
           ball("toe_a", [.018, .022, .058], [.034, .040, .045], c, blend=.004, mirror="x"), ball("toe_b", [.047, .020, .045], [.030, .036, .042], c, blend=.004, mirror="x")]
    base.append(grp("paws", [grp("paw", paw, at=[.29, 0, .145])], mirror="x"))
    gn = grp("Gnomon", [grp("blade", [spl("pin", [(0, H-.004, f-R-.035, .030), (0, H-.004, f-R+.06, .022), (0, H-.004, f-R+.175, .010)], BRONZE),
                                      box("flat", [0, H-.004, f-R+.06], [.075, .012, .34], BRONZE, mode="intersect")]),
                        cyl("seat", [0, H, f-R-.028], .022, .022, BRONZE, round=.3)])
    return dict(about="A hollow sundial: a marble block with a quarter sphere cut out of its top front edge, thin hour grooves running from the foot of the pointer and one arc across them, a flat bronze pointer, a plinth on two lion paws.",
                is_="sundial", aka=["sun dial", "clock", "hemicycle", "solar clock"], layers=[L("Marble", [block, *base], .5), L("Bronze", [gn], .4, .7)],
                mats={"Marble": mm("carved"), "Bronze": mm(mat="bronze")}, setting=("town", "garden", "temple"))

@design("greek/props/arms/greave")
def _():
    c, d = BRONZE, BRONZE_D
    pts = [(.043, 0), (.038, .05), (.043, .11), (.055, .18), (.065, .26), (.058, .32), (.053, .36), (.060, .41), (.056, .47), (.050, .50)]
    def r(y):
        for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return pts[-1][0]
    top, bot, rise, zc = .455, .012, .028, -.006
    Rt = (r(top)**2+rise**2)/(2*rise); Rb = (r(bot)**2+.022**2)/(2*.022)
    yt = lambda x: top+rise-Rt+math.sqrt(max(0, Rt*Rt-x*x))
    yb = lambda x: bot+.022-Rb+math.sqrt(max(0, Rb*Rb-x*x))
    shell = grp("shell", [
        prof("leg", pts, c),
        ball("knee", [0, .405, r(.405)-.010], [.080, .100, .042], c, blend=.022),
        ball("calf", [.032, .262, r(.262)-.030], [.040, .17, .050], c, blend=.028, mirror="x"),
        ball("shin", [0, .19, r(.19)-.014], [.016, .24, .024], c, blend=.018),
        prof("inside", [(x-.0045, y) for x, y in [(pts[0][0], -.02)]+pts[1:-1]+[(pts[-1][0], .53)]], d, mode="sub"),
        box("open_back", [0, .25, zc-.2], [.4, .8, .4], d, mode="sub"),
        grp("top_edge", [cyl("arch", [0, top+rise-Rt, 0], Rt, .5, c, axis="z"), box("below", [0, (top+rise-Rt)/2-.05, 0], [.4, top+rise-Rt+.1, .5], c)], mode="intersect"),
        cyl("instep", [0, bot+.022-Rb, 0], Rb, .5, c, axis="z", mode="sub")])
    def edge(n, fn):
        out = []
        for i in range(9):
            x0 = -1+2*i/8; y = None; x = 0
            for _ in range(8):
                y = fn(x); rr = r(y)-.002; a = x0*math.acos(max(-1, min(1, zc/rr))); x = rr*math.sin(a); z = rr*math.cos(a)
            out.append((x, fn(x), z+.001, .0068))
        return ro.fine(n, out, c, .003, f=.4)
    zt = lambda y: math.sqrt((r(y)-.002)**2-zc**2)
    ye0, ye1 = yb(zt(bot)), yt(zt(top))
    side = ro.fine("side_rim", [(zt(y), y, zc+.001, .0062) for y in [ye0+(ye1-ye0)*i/12 for i in range(13)]], c, .003, f=.4, mirror="x")
    def onleg(x, y, lift): return (x, y, math.sqrt(max(0, (r(y)+lift)**2-x*x)), .0048)
    lines = ro.fine("calf_line", [onleg(*p, .002) for p in ((.006, .07), (.022, .14), (.043, .22), (.047, .28), (.036, .33), (.040, .38), (.046, .42))], c, .002, f=.35, mirror="x")
    s = [shell, edge("top_rim", yt), edge("foot_rim", yb), side, lines]
    return dict(about="One bronze greave, open behind: a thin shell shaped to the leg, a soft swelling over the kneecap, the two calf muscles and the shin in low relief with a raised line round them, a rolled rim all round the edge, an arched top and a notch over the instep.",
                is_="greave", aka=["shin guard", "leg armour", "armor", "bronze greave"], layers=[L("Bronze", s, .35, .8)],
                mats={"Bronze": mm("polished", mat="bronze", hollow=True)}, mount="held", setting=("battlefield", "arena", "camp"))

@design("greek/props/arms/kopis")
def _():
    blade = [(0, .00, .019), (-.006, .07, .0165), (-.006, .15, .019), (.004, .23, .027), (.024, .31, .039), (.047, .365, .046), (.074, .415, .042), (.103, .455, .028), (.136, .492, .002)]
    body = grp("Blade", [ro.fine("plate", [(x, y, 0, q) for x, y, q in blade], IRON, f=.18),
                         box("flat", [.05, .25, 0], [.4, .6, .0075], IRON, mode="intersect")])
    back = ro.fine("back", [(x-q+.004, y, 0, .0055) for x, y, q in blade[:-1]], IRON, .001, f=.45)
    groove = [ro.fine(f"fuller{i}", [(x-q+.0165, y, z, .0030) for x, y, q in blade[1:7]], "#3a3d41", f=.28, mode="sub") for i, z in enumerate((.0050, -.0050))]
    grip = grp("Grip", [spl("handle", [(0, -.008, 0, .0155), (-.005, -.045, 0, .0135), (-.006, -.085, 0, .0150), (.000, -.118, 0, .019)], BONE),
                        ball("head", [.006, -.130, 0], [.046, .042, .030], BONE, blend=.008),
                        spl("beak", [(.020, -.124, 0, .014), (.042, -.116, 0, .010), (.052, -.098, 0, .0100), (.048, -.082, 0, .0100)], BONE, blend=.004),
                        ball("eye_socket", [.010, -.124, .0155], [.011, .011, .008], WOOD_D, mode="sub", mirror="z")])
    fit = grp("Fittings", [box("guard", [0, .002, 0], [.052, .016, .030], BRONZE, round=.2), box("langet", [.020, .020, 0], [.010, .030, .020], BRONZE, round=.2, mirror="x"),
                           ball("eye", [.010, -.124, .0125], .0085, BRONZE, mirror="z"), cyl("rivet", [-.005, -.050, 0], .0048, .031, BRONZE, axis="z", round=.4), cyl("rivet2", [-.005, -.090, 0], .0048, .033, BRONZE, axis="z", round=.4)])
    return dict(about="A kopis: a single-edged iron blade that bends forward, narrow above the grip and broad and heavy near the point, the edge on the inside of the bend, a thick back with a groove beside it; a bone grip ending in a hooked bird head, bronze collar and rivets.",
                is_="sword", aka=["kopis", "machete", "falchion", "curved sword", "blade"], layers=[L("Iron", [body, back, *groove], .35, .8), L("Bone_grip", [grip], .5), L("Bronze", [fit], .35, .8)],
                mats={"Iron": mm(mat="iron"), "Bone_grip": mm(mat="bone"), "Bronze": mm("polished", mat="bronze")}, mount="held", setting=("battlefield", "arena", "camp"))


# ---------------------------------------------------------------- timber, ceilings
@design(G+"interior/bracket_timber")
def _():
    c, d = WOOD, WOOD_D
    brace = grp("Brace", [cyl("outer", [0, .24, .70], .64, .11, c, axis="x"), cyl("inner", [0, .24, .70], .52, .4, c, axis="x", mode="sub"),
                          box("quarter", [0, .24+.4, .70-.4], [1, .8, .8], c, mode="intersect"),
                          cyl("line", [0, .24, .70], .545, .4, d, axis="x", mode="seam", blend=.010)])
    s = [box("post", [0, .50, .045], [.14, 1.0, .09], c, round=.06),
         box("beam", [0, .93, .42], [.15, .14, .84], c, round=.06),
         brace,
         box("head_block", [0, .835, .66], [.13, .065, .16], c, round=.08),
         box("foot_step", [0, .215, .115], [.12, .055, .07], c, round=.1),
         box("foot_step2", [0, .165, .10], [.115, .055, .045], c, round=.1),
         box("end_cross", [0, .93, .84], [.012, .09, .012], d, mode="sub"), box("end_cross2", [0, .93, .84], [.095, .012, .012], d, mode="sub"),
         cyl("peg", [0, .93, .09], .018, .17, d, axis="x", round=.2), cyl("peg2", [0, .30, .045], .018, .165, d, axis="x", round=.2)]
    return dict(about="A timber roof bracket: a post on the wall, a beam reaching out from its head, a curved brace between them on a stepped foot, two pegs and a cut mark on the beam end. Back flat on z = 0.",
                is_="bracket", aka=["roof bracket", "corbel", "brace", "wooden support", "strut"], layers=[L("Wood", s, .75)], mats={"Wood": mm(mat="lumber")}, mount="wall", setting=("home", "temple", "town"))

@design(G+"ceilings/coffer_star")
def _():
    c = GM; a, d = 1.0, .18; z1, z2 = d*(1-.45), d*(1-.85)
    frame = ck.coffer("coffer", a, d, c, steps=((.80, .45), (.56, .85)), eggs=0, flower=False)
    teeth = grp("teeth", [grp("side", [box("tongue", [0, .37, z1+.014], [.028, .052, .028], BLUE, round=.5, repeat=lin(15, sx=.0503))])], repeat=rad(4, 0, "z"))
    paint = [box("blue_ground", [0, 0, z2+.003], [.54, .54, .012], BLUE),
             grp("gold_line", [box("o", [0, 0, z1+.004], [.80, .80, .014], GOLD), box("i", [0, 0, z1+.004], [.765, .765, .1], GOLD, mode="sub")]),
             grp("gold_line2", [box("o", [0, 0, z2+.012], [.56, .56, .014], GOLD), box("i", [0, 0, z2+.012], [.525, .525, .1], GOLD, mode="sub")]),
             grp("blue_step", [box("o", [0, 0, z1+.003], [.70, .70, .012], BLUE), box("i", [0, 0, z1+.003], [.64, .64, .1], BLUE, mode="sub")]), teeth]
    def ray(n, a_, b, turn):
        """A straight-sided spike: a slab with its four corners cut along the diamond's edges."""
        g = math.atan2(a_, b); L_ = math.hypot(a_, b); nx_, ny_ = b/L_, a_/L_
        cut = [grp(f"cut{i}", [box("c", [a_/2+nx_*.15, sg*(b/2+ny_*.15), 0], [.3, .3, .2], GOLD, rotate=[0, 0, sg*math.degrees(g)])], mirror="x", mode="sub") for i, sg in enumerate((1, -1))]
        return grp(n, [grp("ray", [box("slab", [0, 0, 0], [2*a_, 2*b, .030], GOLD), *cut], at=[0, b*.92, 0]), box("ridge", [0, b*.92, .014], [.007, b*1.55, .012], GOLD, round=.5)], rotate=[0, 0, turn])
    star = [*[ray(f"long{i}", .040, .128, 90*i) for i in range(4)], *[ray(f"short{i}", .030, .098, 45+90*i) for i in range(4)],
            cyl("collar", [0, 0, .012], .058, .030, GOLD, axis="z", round=.4), ball("boss", [0, 0, .030], [.075, .075, .055], GOLD)]
    flat = os.environ.get("FLAT")
    put = lambda n, kids: grp(n, kids, rotate=[0, 0, 0] if flat else [90, 0, 0])
    return dict(about="A ceiling coffer, facing down, its back at y = 0: a marble frame stepped twice inward, a row of blue tongues round the first step, gilt lines, a blue ground with an eight-rayed gilt star. 1 m square so that coffers tile.",
                is_="ceiling_panel", aka=["coffer", "star coffer", "ceiling tile", "caisson", "gold star"],
                layers=[L("Marble", [put("Frame", [frame, *paint])], .5), L("Gold", [put("Star", [grp("at", star, at=[0, 0, z2+.020])])], .3, .9)],
                mats={"Marble": mm("carved", "painted"), "Gold": mm(mat="gold", hollow=True)}, mount="ceiling")

@design(G+"ceilings/beam_painted")
def _():
    W, hh, dd = 3.0, .34, .28; c, ochre = "#b98d5a", "#d9b978"; y, z = -hh/2, dd/2; P = .25
    ends = lambda: box("ends", [0, y, 0], [W, 1, 1], c, mode="intersect")
    sp = ck.spiral(.068, .016, 1.6, step=30)
    wave = [(-.13, -.070), (-.085, -.040), (-.062, .025), (-.040, .058)]+sp
    face = [box("ground", [0, y, z], [W, .19, .012], BLUE),
            grp("waves", [grp("unit", [spl("curl", [(x, y+v, z+.008, .0125) for x, v in wave], ochre), spl("run", [(0, y-.069, z+.008, .0125), (.06, y-.080, z+.008, .012), (.125, y-.070, z+.008, .0125)], ochre)], repeat=lin(12, sx=P)), ends()]),
            box("rule_up", [0, y+.103, z+.004], [W, .016, .016], CREAM), box("rule_low", [0, y-.103, z+.004], [W, .016, .016], CREAM),
            box("tooth_ground", [0, y+.135, z], [W, .045, .008], CREAM), box("tooth_ground2", [0, y-.135, z], [W, .045, .008], CREAM),
            box("teeth_up", [0, y+.135, z+.006], [.024, .040, .012], RED, repeat=lin(60, sx=.05)), box("teeth_low", [0, y-.135, z+.006], [.024, .040, .012], RED, repeat=lin(60, sx=.05)),
            box("edge_up", [0, y+.164, z+.004], [W, .012, .016], RED), box("edge_low", [0, y-.164, z+.004], [W, .012, .016], RED)]
    s = [box("beam", [0, y, 0], [W, hh, dd], c), grp("Faces", face, mirror="z"),
         cyl("boss_ring", [W/2, y, 0], .085, .014, WOOD, axis="x", mode="sub"), cyl("boss", [W/2-.006, y, 0], .055, .012, c, axis="x"),
         cyl("boss_ring2", [-W/2, y, 0], .085, .014, WOOD, axis="x", mode="sub"), cyl("boss2", [-W/2+.006, y, 0], .055, .012, c, axis="x")]
    return dict(about="A painted ceiling beam 3 m long, hanging from y = 0: on both long faces a running wave scroll in ochre on blue (twelve waves of .25, so that beams join), cream rules, red tooth bands. Ends cut square with a carved ring.",
                is_="beam", aka=["ceiling beam", "rafter", "wave beam", "timber beam", "lintel"], layers=[L("Wood", s, .7)], mats={"Wood": mm("painted", mat="lumber")}, mount="ceiling")


# ---------------------------------------------------------------- scroll bracket, door, window
def ancon(n, c, leaf=True, at=(0, 0, 0), **k):
    """S scroll bracket .76 high with its cap, .36 wide, back slab on z = 0."""
    w = .26
    body = grp("body", [box("web", [0, .35, .085], [w, .46, .17], c), cyl("belly", [0, .53, .175], .145, w, c, axis="x"), cyl("toe", [0, .125, .125], .088, w, c, axis="x"),
                        cyl("hollow", [0, .275, .345], .215, 1, c, axis="x", mode="sub"), box("block", [0, .62, .11], [w, .10, .22], c)])
    def coil(n_, cy, cz, R, turns):
        return spl(n_, [(w/2, cy+y, cz+x, R*.11*(1-.45*i/20)) for i, (x, y) in enumerate(ck.spiral(R*.84, R*.14, turns, step=30))], c, mirror="x")
    edge = spl("edge", [(w/2, y, z, .012) for z, y in ((.175, .655), (.265, .615), (.300, .53), (.265, .45), (.175, .40), (.135, .30), (.150, .22), (.205, .15), (.19, .075), (.125, .045))], c, mirror="x")
    kids = [box("slab", [0, .345, .022], [.34, .69, .044], c), body, edge, coil("coil_up", .53, .175, .12, 2.1), coil("coil_low", .125, .125, .07, 1.7),
            cyl("eye_up", [0, .53, .175], .020, w+.035, c, axis="x", round=.4), cyl("eye_low", [0, .125, .125], .014, w+.03, c, axis="x", round=.4),
            cyl("roll_groove", [.055, .125, .125], .10, .016, GM_D, axis="x", mode="seam", blend=.012, mirror="x"),
            ck.square("cap", .17, [("f", .018, 0), ("o", .035, .004, .028), ("f", .032, .032)], c, b=.16, at=[0, .668, .178])]
    if leaf:
        front = [(.648, .262), (.60, .305), (.53, .322), (.47, .30), (.43, .225), (.37, .162), (.30, .136), (.23, .146), (.18, .19), (.145, .212)]
        lf = [spl("midrib", [(0, y, z+.016, .011) for y, z in front], c), spl("web", [(.035, y, z-.004, .020) for y, z in front[1:-1]], c, mirror="x", blend=.012)]
        for i, (j, wd) in enumerate(((2, .100), (4, .095), (6, .075), (8, .085))):
            (y, z), (y2, z2), (y3, z3) = front[j], front[j-1], front[j-2]
            lf.append(spl(f"lobe{i}", [(.012, y, z+.004, .018), (wd*.62, y2, z2+.006, .030), (wd, (y2+y3)/2, (z2+z3)/2+.008, .022), (wd+.012, y2, z2+.012, .009)], c, mirror="x", blend=.005))
            lf.append(spl(f"vein{i}", [(.018, y, z+.026, .005), (wd*.62, y2, z2+.038, .007), (wd*.92, (y2+y3)/2, (z2+z3)/2+.030, .004)], GM_D, mirror="x", mode="sub"))
        kids.append(grp("leaf", lf))
    return grp(n, kids, at=at, **k)

@design(G+"carvings/bracket_scroll")
def _():
    return marble("A scroll bracket: a thin back slab, an S-shaped console with a large coil above and a small one below on both cheeks, an acanthus leaf down its front, a moulded cap. Back flat on z = 0.",
                  "bracket", ["ancon", "corbel", "console", "scroll bracket", "shelf support"], [ancon("Bracket", GM)], mount="wall")

@design(G+"doors/doorway_greek")
def _():
    c, d = GM, GM_D; hb, ht, H, J = .675, .60, 2.40, .30; a = math.degrees(math.atan((hb-ht)/H))
    bands = lambda x, horiz: None
    up = lambda n, x, w, top, d_, **k: box(n, [x, (H+top)/2, 0], [w, H+top, d_], c, **k)
    jamb = grp("jamb", [up("inner", .055, .11, .06, .50), up("middle", .155, .095, .155, .535), up("outer", .25, .10, .25, .57), up("bead", .29, .028, .30, .59, round=.3)], at=[hb, 0, 0], rotate=[0, 0, a])
    jambs = grp("Jambs", [grp("side", [jamb], mirror="x"), box("height", [0, (H+.3)/2, 0], [4, H+.3, 2], c, mode="intersect")])
    lintel = grp("Lintel", [box("inner", [0, H+.055, 0], [2*(ht+.11), .11, .50], c), box("middle", [0, H+.155, 0], [2*(ht+.205), .095, .535], c),
                            box("outer", [0, H+.25, 0], [2*(ht+.30), .10, .57], c), box("bead", [0, H+.29, 0], [2*(ht+.31), .028, .59], c, round=.6),
                            box("frieze", [0, H+.40, 0], [2*(ht+.27), .20, .53], c)])
    cornice = ck.run("Cornice", 2.28, [("f", .025, .015), ("o", .045, .015, .06), ("f", .02, .065), ("f", .065, .10), ("o", .03, .10, .125), ("f", .025, .13)], c, d=.265, at=[0, H+.50, 0], mirror="z")
    br = ancon("bracket", c, leaf=False)
    brackets = grp("Brackets", [grp("bk", [br], at=[ht+.30, H+.505-.758*.62, .275], size=.62)], mirror="xz")
    ros = ck.rosette("rosette", .072, .045, c, at=[-.56, H+.40, .262], petals=8, repeat=lin(5, sx=.28))
    ros["at"] = [0, H+.40, .262]
    s = [jambs, lintel, cornice, brackets, grp("Rosettes", [ros], mirror="z")]
    return marble("A doorway that narrows upward (1.35 m clear at the foot, 1.2 m at the head, 2.4 m high): jambs and lintel in three stepped bands with a bead, a frieze with five rosettes, a deep cornice carried on two scroll brackets each side. Both faces alike; no leaf and no wall.",
                  "door_frame", ["doorway", "doorframe", "temple door", "portal", "greek door"], s, mount="opening",
                  cut={"shape": "rect", "at": [0, 0, 0], "size": [1.62, 2.55]})

@design(G+"windows/window_shutters")
def _():
    c, d = GM, GM_D; w, y0, y1 = .29, .13, .85
    frame = [box("jamb", [w+.05, (y0+y1)/2, 0], [.10, y1-y0, .52], c, mirror="x"),
             box("jamb_band", [w+.075, (y0+y1)/2, 0], [.05, y1-y0, .55], c, mirror="x"),
             ck.run("Sill", .96, [("f", .025, .0), ("o", .035, .0, .03), ("f", .025, .035), ("f", .045, .045)], c, d=.26, mirror="z"),
             box("lintel", [0, y1+.045, 0], [2*(w+.10), .09, .53], c),
             ck.run("Cornice", .92, [("f", .018, .008), ("o", .032, .008, .04), ("f", .032, .05)], c, d=.26, at=[0, y1+.09, 0], mirror="z")]
    z = .15; layers = [L("Marble", frame, .5)]; parts = {}; mats = {"Marble": mm("carved")}
    for side, sg in (("left", -1), ("right", 1)):
        x = sg*w/2
        boards = grp("leaf", [box("boards", [x, (y0+y1)/2, z], [w+.004, y1-y0+.006, .034], "#6b4026"),
                              box("joint", [x, (y0+y1)/2, z+.017], [.008, y1-y0+.1, .016], WOOD_D, mode="sub", repeat=lin(2, sx=.095)),
                              box("batten", [x, (y0+y1)/2-.23, z+.024], [w-.018, .065, .022], WOOD, round=.08, repeat=lin(1, 3, 1, 0, .23, 0))])
        boards["children"][2] = grp("battens", [box(f"batten{i}", [x, (y0+y1)/2+.25*(i-1), z+.024], [w-.018, .065, .022], WOOD, round=.08) for i in range(3)])
        metal = [box(f"strap{i}", [sg*(w-.085), (y0+y1)/2+.25*(i-1), z+.037], [.17, .026, .008], BRONZE, round=.2) for i in (0, 2)]
        metal += [cyl(f"knuckle{i}", [sg*(w-.008), (y0+y1)/2+.25*(i-1), z+.032], .013, .07, BRONZE, round=.3) for i in (0, 2)]
        metal += [ball("stud", [x, (y0+y1)/2-.25, z+.036], .020, BRONZE, repeat=lin(4, 1, 1, .06)), ball("stud_mid", [x, (y0+y1)/2, z+.036], .020, BRONZE, repeat=lin(4, 1, 1, .06)),
                  ball("stud_up", [x, (y0+y1)/2+.25, z+.036], .020, BRONZE, repeat=lin(4, 1, 1, .06)),
                  {"name": "ring", "preset": "torus", "at": [sg*.05, (y0+y1)/2-.075, z+.030], "major": .030, "minor": .0065, "axis": "z", "color": BRONZE},
                  ball("ring_boss", [sg*.05, (y0+y1)/2-.045, z+.026], [.034, .034, .030], BRONZE)]
        layers += [L(f"Wood_{side}", [boards], .75), L(f"Bronze_{side}", metal, .4, .7)]
        mats.update({f"Wood_{side}": mm(mat="lumber"), f"Bronze_{side}": mm(mat="bronze")})
        parts[f"leaf_{side}"] = {"layers": [f"Wood_{side}", f"Bronze_{side}"], "joint": "hinge", "pivot": [round(sg*w, 3), y0, z+.032], "axis": [0, 1, 0]}
    return dict(about="A small window: marble jambs, a moulded sill and a lintel with a little cornice, both faces alike, and in it two plank shutters on hinges with three battens, bronze straps, studs and pull rings. 1 m high; no wall around it.",
                is_="window", aka=["shuttered window", "shutters", "wooden window", "greek window"], layers=layers, mats=mats, mount="opening", parts=parts,
                setting=("home", "town"), cut={"shape": "rect", "at": [0, .065, 0], "size": [.70, .87]})


# ---------------------------------------------------------------- railings
def rails(c):
    W = 2.0
    post = [box("post", [1.0, .50, 0], [.20, 1.0, .18], c), box("post_foot", [1.0, .06, 0], [.24, .12, .22], c), box("post_neck", [1.0, .905, 0], [.225, .03, .20], c), box("post_cap", [1.0, .985, 0], [.25, .07, .23], c)]
    return [box("plinth", [0, .045, 0], [W, .09, .19], c), box("bottom", [0, .105, 0], [W, .05, .15], c), box("top", [0, .915, 0], [W, .07, .15], c), box("coping", [0, .965, 0], [W, .035, .19], c),
            grp("Posts", [grp("p", post, mirror="x"), box("ends", [0, .5, 0], [W, 3, 1], c, mode="intersect")])]

@design(G+"stairs/railing_crossed")
def _():
    c = GM; pw, ph = .45, .39; L_ = math.hypot(pw, ph); a = math.degrees(math.atan(ph/pw))
    cell = [box("d1", [0, 0, 0], [L_, .048, .085], c, rotate=[0, 0, a]), box("d2", [0, 0, 0], [L_, .048, .085], c, rotate=[0, 0, -a])]
    lattice = grp("Lattice", [box("upright", [0, .51, 0], [.055, .80, .10], c, repeat=lin(5, sx=pw)), box("mid", [0, .51, 0], [1.82, .055, .10], c),
                              *[grp(f"cell{i}_{j}", cell, at=[pw*(i-1.5), .13+ph*(j+.5)-.005, 0]) for i in range(4) for j in range(2)],
                              box("panel", [0, .505, 0], [1.82, .80, .2], c, mode="intersect")])
    return marble("A stone lattice railing 2 m long: a plinth and rail below, a rail and coping above, a pierced panel of two rows of four crossed squares. Half a pier at each end, so that two set side by side make a whole one.",
                  "railing", ["balustrade", "lattice railing", "stone fence", "parapet", "barrier"], [*rails(c), lattice])

@design(G+"stairs/railing_meander")
def _():
    c = GM; P, g, t = .45, .09, .05
    segs = [((0, 0), (0, 4)), ((0, 4), (4, 4)), ((4, 4), (4, 1)), ((4, 1), (2, 1)), ((2, 1), (2, 2.4))]
    def key(y0, sg):
        out = []
        for k, ((u0, v0), (u1, v1)) in enumerate(segs):
            out.append(box(f"s{k}", [-.90+g*(u0+u1)/2, y0+sg*g*(v0+v1)/2, 0], [abs(u1-u0)*g+t, abs(v1-v0)*g+t, .085], c, repeat=lin(4, sx=P)))
        return out
    for_ = lambda lst: [{**x, "at": [x["at"][0]+1.5*P, x["at"][1], 0]} for x in lst]
    fret = grp("Fret", [*for_(key(.135, 1)), *for_([{**x, "name": x["name"]+"t"} for x in key(.875, -1)]), box("mid", [0, .505, 0], [1.82, .045, .085], c),
                        box("end", [.89, .505, 0], [t, .80, .085], c), box("panel", [0, .505, 0], [1.82, .80, .2], c, mode="intersect")])
    fret["children"] = fret["children"]
    return marble("A key-pattern stone railing 2 m long: plinth, rails and coping, between them a pierced panel of two bands of Greek key, the upper one the lower turned over. Half a pier at each end, so that two set side by side make a whole one.",
                  "railing", ["balustrade", "key railing", "meander", "stone fence", "parapet"], [*rails(c), fret])


# ---------------------------------------------------------------- floor, drain, steps
@design(G+"floors/floor_pebble")
def _():
    W = 3.0; dark_, white, red = "#3a3b3d", "#e6e0d0", "#a04a38"; p = .052
    def pebbles(n, c, y, size, off=(0, 0), count=55):
        return ball(n, [off[0], y, off[1]], [size, .028, size*.86], c, repeat=lin(count, 1, count, p, 0, p*.99))
    def dolphin(grow=0):
        pts = [(-.66, .30, .045), (-.55, .10, .085), (-.38, -.08, .15), (-.12, -.19, .21), (.17, -.17, .22), (.42, -.04, .175), (.58, .11, .105), (.66, .16, .060), (.84, .24, .034)]
        return [spl("body", [(x, .08, z, r+grow) for x, z, r in pts], white),
                spl("fluke_a", [(-.66, .08, .30, .045+grow), (-.83, .08, .30, .050+grow), (-.95, .08, .22, .012+grow)], white),
                spl("fluke_b", [(-.66, .08, .30, .045+grow), (-.70, .08, .47, .050+grow), (-.62, .08, .60, .012+grow)], white),
                spl("dorsal", [(-.10, .08, -.33, .085+grow), (-.24, .08, -.47, .052+grow), (-.42, .08, -.52, .012+grow)], white),
                spl("flipper", [(.16, .08, .02, .075+grow), (.08, .08, .20, .052+grow), (-.08, .08, .32, .014+grow)], white)]
    border = [  # one key of pitch .40 along the +z side, repeated six times
        box(f"k{i}", [x, .08, 1.22+z], [w, .1, h], white, repeat=lin(6, sx=.40))
        for i, (x, z, w, h) in enumerate(((0, .090, .40, .066), (-.155, -.005, .066, .25), (-.045, -.095, .28, .066), (.065, -.04, .066, .17), (.02, .012, .17, .060)))]
    mask_b = grp("keys", [grp("side", border)], repeat=rad(4, 0, "y"), mode="intersect")
    lines = grp("rules", [box("o", [0, .08, 0], [2.90, .1, 2.90], white), box("i", [0, .08, 0], [2.76, .1, 2.76], white, mode="sub")])
    lines2 = grp("rules2", [box("o", [0, .08, 0], [2.10, .1, 2.10], white), box("i", [0, .08, 0], [1.96, .1, 1.96], white, mode="sub")])
    s = [box("bed", [0, .035, 0], [W, .07, W], "#26272a"),
         grp("black", [pebbles("p", dark_, .068, .050), grp("not_white", [box("hole", [0, .08, 0], [3, .2, 3], dark_), box("in", [0, .08, 0], [2.10, .4, 2.10], dark_, mode="sub")], mode="sub"),
                       grp("not_dolphin", dolphin(.012), mode="sub")]),
         grp("border", [pebbles("p", white, .071, .052), mask_b]),
         grp("rule_outer", [pebbles("p", white, .071, .052), grp("m", [lines, lines2], mode="intersect")]),
         grp("Dolphin", [pebbles("p", white, .072, .054, (.012, .014)), grp("shape", dolphin(), mode="intersect")]),
         ball("eye", [.50, .082, .05], [.07, .03, .07], "#26272a"), spl("mouth", [(.63, .086, .185, .011), (.73, .086, .215, .011), (.83, .086, .24, .010)], "#26272a"),
         grp("drops", [pebbles("p", red, .073, .056), grp("m", [cyl("d1", [-.62, .08, -.52], .09, .1, red), cyl("d2", [.62, .08, .55], .09, .1, red), cyl("d3", [.68, .08, -.62], .055, .1, red), cyl("d4", [-.66, .08, .72], .055, .1, red)], mode="intersect")])]
    return dict(about="A pebble mosaic floor 3 m square: dark pebbles in a bed, a border of white Greek key between two white rules, in the middle a white dolphin with eye and mouth and four red rounds.",
                is_="floor", aka=["mosaic", "pebble floor", "dolphin mosaic", "tile floor", "pavement"], layers=[L("Stone", s, .6)], mats={"Stone": mm("polished", mat="stone")}, setting=("home", "bath", "palace"))

@design(G+"town/drain_channel")
def _():
    c, d = STONE, a1.STONE_D; W = 1.5
    stone = [box("block", [0, .16, 0], [W, .32, .62], c, round=0),
             grp("channel", [cyl("round", [0, .20, 0], .13, W+.2, d, axis="x"), box("sides", [0, .29, 0], [W+.2, .18, .26], d)], mode="sub"),
             box("rebate", [0, .305, 0], [1.14, .05, .34], d, mode="sub"),
             box("joint", [.36, .16, 0], [.012, .5, .8], d, mode="seam", blend=.012),
             box("chip", [-W/2, .33, .31], [.07, .07, .07], c, mode="sub", rotate=[30, 40, 20]), box("chip2", [W/2, -.012, .32], [.08, .08, .08], c, mode="sub", rotate=[20, 30, 50])]
    grate = grp("Grate", [box("rail", [0, .294, .142], [1.13, .030, .050], BRONZE, round=.1, mirror="z"),
                          box("end", [.54, .294, 0], [.05, .030, .33], BRONZE, round=.1, mirror="x"),
                          box("bar", [0, .294, 0], [.034, .026, .30], BRONZE, round=.1, repeat=lin(13, sx=.077))])
    return dict(about="A length of stone drain 1.5 m long, cut square at both ends so that it repeats: a block with a round-bottomed channel, a rebate, and in it a bronze grate of thirteen bars that lifts out, leaving the channel open at both ends.",
                is_="drain", aka=["gutter", "drain channel", "grate", "water channel", "sewer"], layers=[L("Stone", stone, .85), L("Bronze_grate", [grate], .45, .7)],
                mats={"Stone": mm("carved", mat="limestone"), "Bronze_grate": mm(mat="bronze", condition=["tarnished"])}, setting=("town",),
                parts={"grate": {"layers": ["Bronze_grate"], "joint": "loose"}})

RISE, TREAD, HALF = .28, .42, 1.0      # the steps' rise and tread; both pieces run from z = -1 to 1 - step*.42
def stepblock(n, x0, x1, i, z1):
    return box(n, [(x0+x1)/2, RISE*(i+.5), (-HALF+z1)/2], [x1-x0, RISE, z1+HALF], GM, round=.02)
def joint(n, at, size): return box(n, at, size, GM_D, mode="seam", blend=.016)

@design(G+"temple/step_blocks")
def _():
    s = []
    for i in range(3):
        e = HALF-i*TREAD
        jx = (.05, -.35, .02)[i]
        s.append(grp(f"step{i}", [stepblock("slab", -HALF, e, i, e), joint("jx", [jx, RISE*(i+.5), e], [.012, RISE, .9 if i < 2 else 4]), joint("jz", [e, RISE*(i+.5), jx], [.9, RISE, .012]),
                                  joint("bed", [0, RISE*i+.001, 0], [3, .010, 3])]))
    return marble("The corner of a temple platform: three steps of .28 rise and .42 tread turning a corner, in separate blocks with cut joints. The two inner faces are flat and match the end of the straight steps.",
                  "steps", ["temple steps", "stairs", "crepis", "corner steps", "step corner"], s)

@design(G+"temple/steps_crepis")
def _():
    s = []
    for i in range(3):
        e = HALF-i*TREAD
        xs = ((-.52, .47), (-1.02, -.01, .98), (-.55, .50))[i]
        s.append(grp(f"step{i}", [stepblock("slab", -1.5, 1.5, i, e), *[joint(f"j{k}", [x, RISE*(i+.5), e-.2], [.012, RISE+.02, .9 if i < 2 else 4]) for k, x in enumerate(xs)],
                                  joint("bed", [0, RISE*i+.001, 0], [4, .010, 3])]))
    return marble("A straight run of temple steps 3 m long: three steps of .28 rise and .42 tread in staggered blocks, ends cut square. The profile is that of the corner piece, so the two join.",
                  "steps", ["temple steps", "stairs", "crepis", "staircase", "platform steps"], s)


if __name__ == "__main__":
    for k in sys.argv[1:] or DESIGNS:
        path, fn = DESIGNS[k]; save(path, **fn())
