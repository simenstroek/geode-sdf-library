"""CE05: redos (Norse nails, Celtic basket, lamp, shears, Latin American stirrup) and Celtic metalwork, household goods, roof.
python tools/designs/ce05.py [id ...]   (writes the next free candidate, remembered in _scratch/ce05/numbers.json)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from ce03 import torus, rod, spl as tube
import ce04
from ce04 import ext, curve2, band_xy, interp, smooth_profile, turned, tags, H_, rd, seg

TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

def flat(n, pts, t, c, z=0, **k):
    """Flat blade or bar: a spline of (x, y, half width) clipped to thickness t."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; w = max(p[2] for p in pts)*2+.04
    return grp(n, [tube("s", [(x, y, z, r) for x, y, r in pts], .02, c),
                   box("t", [rd((min(xs)+max(xs))/2), rd((min(ys)+max(ys))/2), z], [rd(max(xs)-min(xs)+w), rd(max(ys)-min(ys)+w), t], c, mode="intersect")], **k)
def arc(cx, cy, r, a0, a1, n): return [(cx+r*cos(a), cy+r*sin(a)) for a in np.linspace(a0, a1, n)]
def wire(n, pts, r, c, z=0): return tube(n, [(x, y, z, r) for x, y in pts], r, c)


# ================================================================ PART 1
@design("norse/props/hardware/nails")
def nails():
    d = json.load(open(ROOT / "norse/props/hardware/nails/candidates/c02.json", encoding="utf-8"))
    f = .84
    def sc(o):
        if isinstance(o, list): return [sc(v) for v in o]
        if isinstance(o, dict):
            r = {}
            for k, v in o.items():
                if k in ("at", "size", "from", "to", "points", "profile"): r[k] = json.loads(json.dumps(v), parse_float=lambda s: rd(float(s)*f), parse_int=lambda s: rd(int(s)*f))
                elif k == "repeat" and "steps" in v: r[k] = {**v, "steps": [rd(x*f) for x in v["steps"]]}
                elif k in ("radius",): r[k] = rd(v*f)
                else: r[k] = sc(v)
            return r
        return o
    return d["about"], d["tags"], sc(d["layers"])


@design("celtic/props/containers/basket_wicker")
def basket_wicker():
    about, t, layers = ce04.TYPES["basket_wicker"][1]()
    from la04 import prism
    layers[0]["shapes"].append(grp("floor", [prism("floor_in", .150, .121, .100, .004, .032, "#6c4a28")]))
    return about, t, layers


@design("latin_american/props/travel/stirrup")
def stirrup():
    about, t, layers = ce04.TYPES["stirrup"][1]()
    SILL = "#d0d3d6"
    outer = [(0, .136), (.008, .147), (.030, .153), (.065, .150), (.110, .132), (.160, .104), (.215, .080), (.270, .066), (.330, .060), (.386, .059)]
    depth = [(-.01, .075), (.05, .075), (.12, .066), (.22, .046), (.30, .034), (.45, .032)]
    inner = [(.028, .104), (.040, .120), (.062, .128), (.095, .119), (.160, .078), (.215, .054), (.270, .042), (.330, .037), (.440, .037)]
    xo = lambda y, z=0: math.sqrt((.4+interp(outer, y))**2-z*z)-.4
    amp = lambda y: interp(depth, y)*.40
    zv = lambda y: amp(y)*math.sin((y-.05)/.085*2*math.pi)
    vine = [(xo(y, zv(y))-.0062, y, zv(y), .0100) for y in np.linspace(.045, .325, 34)]
    orn = [tube("vine", vine, .01, SILL)]
    for i in range(6):
        y = .050+.0425*(i+.5); s = -1 if zv(y) > 0 else 1; d = interp(depth, y)
        z = zv(y)+s*d*.34
        orn.append(ball(f"leaf{i}", [rd(xo(y, z)-.0028), rd(y), rd((zv(y)+z)/2)], [.014, .030, rd(d*.55)], SILL, rotate=[rd(-32*s), 0, 0]))
    for i, y in enumerate((.040, .335)):
        orn.append(ball(f"end{i}", [rd(xo(y)-.003), y, rd(zv(y))], [.014, .024, .024], SILL))
    def recentre(o):   # a larger bend radius for the extruded outlines: the small one left one-cell crumbs
        if isinstance(o, list): [recentre(v) for v in o]
        elif isinstance(o, dict):
            if o.get("brush") == "lathe" and o.get("name", "").endswith("_l"):
                i = 0 if o["at"][0] < 0 else 2; old = -o["at"][i]; o["at"][i] = -.65
                o["profile"] = [[rd(q-old+.65), h] for q, h in o["profile"]]
            for v in o.values(): recentre(v)
    recentre(layers)
    met = layers[0]["shapes"]
    for g in layers[1]["shapes"]:
        if g["name"] == "lining":
            g.clear(); g.update(grp("lining", [ext("o", [(y, w+.006) for y, w in inner], "#8a5530"), {**ext("i", [(y+.004, w-.018) for y, w in inner], "#8a5530"), "mode": "sub"}, box("low", [0, .22, 0], [.4, .32, .3], "#8a5530", mode="intersect"), ext("depth", [(y, d-.012) for y, d in depth], "#8a5530", axis="x", mode="intersect")]))
    layers[0]["shapes"] = [s for s in met if s["name"] != "chase"]+[grp("chase", orn, mirror="x")]
    return ("Mass: one smooth bell-shaped iron band, flush sides, deep at the tread, narrowing to two round ears. Raised: one continuous wavy vine with leaves on each broad outer side, sunk into the band. Added: wooden lining, grooved tread, wooden bar riveted through the ears.", t, layers)


@design("celtic/props/lighting/lamp_clay")
def lamp_clay():
    C, CL, CD, SOOT = "#ad633e", "#c57a50", "#8a482a", "#3a281e"
    body = turned("bowl", [(0, .066), (.008, .082), (.026, .101), (.044, .105), (.060, .098), (.070, .086), (.074, .060), (.075, 0)], C)
    spout = grp("spout", [tube("s", [(-.04, .040, 0, .058), (-.095, .042, 0, .040), (-.130, .044, 0, .030), (-.160, .046, 0, .032), (-.188, .048, 0, .016)], .03, C),
                          box("flat", [-.11, .036, 0], [.24, .072, .16], C, mode="intersect", round=.12)], blend=.022)
    mass = grp("mass", [body, spout, cyl("floor", [0, -.1, 0], .5, .2, C, mode="sub"),
                        cyl("fill", [.012, .080, 0], .038, .08, SOOT, mode="sub"),
                        cyl("wick", [-.155, .074, 0], .017, .06, SOOT, mode="sub")])
    add = [torus("fill_rim", .044, .0090, CL, at=[.012, .075, 0], face="y"), torus("edge_ring", .086, .0052, CL, at=[.012, .070, 0], face="y"),
           torus("wick_rim", .022, .0065, CL, at=[-.155, .072, 0], face="y"),
           torus("handle", .030, .0118, C, at=[.130, .074, 0]), box("root", [.104, .045, 0], [.040, .040, .032], C, round=.5, blend=.012)]
    for i in range(10):
        a = 36*i+18; r = .067
        x, z = .012+r*sin(a), r*cos(a)
        if i % 2:
            add.append(torus(f"ring{i}", .0112, .0036, CL, at=[rd(x), .0738, rd(z)], face="y"))
            add.append(ball(f"dot{i}", [rd(x), .074, rd(z)], [.008, .006, .008], CL))
        else:
            pts = [(.012+(r+.010*math.sin(u*2*math.pi))*sin(a-14+28*u), .0738, (r+.010*math.sin(u*2*math.pi))*cos(a-14+28*u), .0042) for u in np.linspace(0, 1, 9)]
            add.append(tube(f"curl{i}", pts, .0042, CL))
    return ("Mass: a flat round turned lamp body flowing in one smooth blend into a pointed spout, flat foot. Cut: the filling hole and the open wick hole at the spout tip. Added: raised rims, a stamped band of rings and curls round the filling hole, a loop handle standing up.",
            tags("lamp", ["oil lamp", "clay lamp", "pottery lamp", "light"], "surface", {"Clay": H_("terracotta")}, 2, setting=["home", "shrine"], contents=["oil"],
                 sockets={"flame": {"for": "fire", "at": [-.155, .072, 0], "size": .03}}),
            [L("Clay", [mass]+add, .65)])


@design("celtic/props/tools/shears")
def shears():
    IR, IRL, IRD = "#6b7178", "#a9b0b6", "#44484d"
    def half(n, s, z, c, c2):
        P = lambda pts: [(s*x, y) for x, y in pts]
        ringc = (s*.058, .045)
        loop = torus("loop", .033, .0100, c, at=[ringc[0], ringc[1], z])
        shank = band_xy("shank", P([(.050, .078), (.036, .105), (.022, .135), (0, .172)]), .019, .014, c, z=z)
        bl = grp("blade", [lathe("b", [0, 0, 0], [[.012, -.095], [.027, -.055], [.025, -.005], [.017, .045], [0, .105]], c2), box("thin", [0, 0, 0], [.07, .23, .012], c2, mode="intersect")],
                 at=[-s*.021, .262, z], rotate=[0, 0, 13*s])
        return grp(n, [loop, shank, bl])
    k = [half("a", 1, .006, IR, IRL), half("b", -1, -.006, IRD, "#8d949b"),
         cyl("boss", [0, .173, 0], .017, .030, IR, axis="z", round=.2), ball("rivet", [0, .173, .016], [.016, .016, .010], IRL, mirror="z")]
    return ("Mass: two forged iron halves crossing at a rivet, each with its own round finger loop, a flat shank and a broad pointed blade, the points slightly apart, standing points up.",
            tags("shears", ["scissors", "iron shears", "clippers", "snips"], "held", {"Metal": "wrought_iron"}, setting=["farm", "workshop"]),
            [L("Metal", k, .4, .85)])


@design("celtic/props/trade/scales_bronze")
def scales_bronze():
    B, BL, BD = "#9c7c42", "#c3a262", "#6a5028"
    base = [turned("base", [(0, .115), (.016, .118), (.026, .100), (.036, .098), (.052, .062), (.068, .038), (.084, .022), (.100, .020)], B),
            torus("base_ring", .106, .0075, BL, at=[0, .019, 0], face="y")]
    post = [turned("post", [(.09, .020), (.11, .028), (.125, .016), (.14, .026), (.16, .015), (.45, .012), (.47, .022), (.50, .016), (.52, .021), (.545, .012), (.575, .019), (.60, .006), (.61, .007)], B),
            torus("top_ring", .022, .0066, BL, at=[0, .628, 0]), cyl("pin", [0, .495, .004], .012, .062, BL, axis="z", round=.3)]
    beam = []
    for s in (1, -1):
        beam.append(band_xy(f"arm{s}", [(0, .495), (s*.08, .505), (s*.17, .490), (s*.235, .500)], .020, .018, BL, z=.028))
        x = s*.245
        beam.append(torus(f"eye{s}", .016, .0065, BL, at=[x, .492, .028]))
        py = .175
        for j, (dx, dz) in enumerate(((-.072, .030), (.072, .030), (0, -.080))):
            p0 = np.array([x, .480, .028]); p1 = np.array([x+dx, py+.028, .028+dz])
            beam.append(rod(f"c{s}{j}", p0, p1, .0048, BD))
            for m, u in enumerate(np.linspace(.10, .90, 6)):
                beam.append(ball(f"l{s}{j}_{m}", [rd(v) for v in p0+(p1-p0)*u], .0165, B))
        beam.append(grp(f"pan{s}", [lathe("p", [0, 0, 0], [[.012, py-.030], [.045, py-.025], [.072, py-.006], [.090, py+.030], [.092, py+.036]], B),
                                    ball("hollow", [0, py+.052, 0], [.164, .140, .164], BD, mode="sub"),
                                    torus("lip", .0875, .0062, BL, at=[0, py+.032, 0], face="y")], at=[x, 0, .028]))
    beam.append(cyl("hub", [0, .495, .026], .020, .030, B, axis="z", round=.2))
    return ("Mass: a turned bronze column on a moulded round foot, a ring at the top. Added: a shaped beam pivoting on a pin, two shallow pans each hung by three beaded chains.",
            tags("scales", ["balance scales", "weighing scales", "balance", "merchant scales"], "surface", {"Bronze": H_("bronze"), "Bronze_beam": "bronze"}, setting=["market", "workshop"],
                 parts={"beam": {"layers": ["Bronze_beam"], "joint": "hinge", "pivot": [0, .495, 0], "axis": [0, 0, 1]}}),
            [L("Bronze", base+post, .3, .85), L("Bronze_beam", beam, .3, .85)])


@design("celtic/props/containers/chest_bronze_bound")
def chest():
    W, WL, WD, B, BL, BD = "#7a4a2c", "#8d5a36", "#43281a", "#8c7a42", "#b7a05c", "#4c4224"
    Wd, D = .86, .48
    body = [box("body", [0, .275, 0], [Wd, .35, D], W, round=.04),
            box("boards", [0, .215, 0], [1.2, .008, .8], WD, mode="seam", blend=.008, repeat=lin(ny=2, sy=.115)),
            box("post", [Wd/2-.035, .235, D/2-.035], [.085, .43, .085], WL, round=.1, mirror="xz"),
            box("skirt", [0, .112, 0], [Wd+.014, .040, D+.014], WL, round=.2),
            box("gap", [0, 0, 0], [Wd-.24, .14, 1], W, mode="sub", round=.5), box("gap2", [0, 0, 0], [1.2, .14, D-.22], W, mode="sub", round=.5)]
    lid = [box("lid", [0, .515, 0], [Wd+.028, .13, D+.028], W, round=.06),
           box("chamf", [0, .590, D/2+.05], [1.2, .10, .10], W, mode="sub", rotate=[45, 0, 0], mirror="z"),
           box("lid_board", [0, .58, 0], [1.2, .06, .008], WD, mode="seam", blend=.008, repeat=lin(nz=2, sz=.14)),
           box("lid_line", [0, .475, 0], [1.2, .012, .8], WD, mode="seam", blend=.006)]
    def strap(n, at, size): return box(n, at, size, B, round=.12)
    def stud(n, p): return ball(n, p, [.024, .024, .020], BL)
    metal = []
    for sx in (1, -1):
        x = sx*(Wd/2-.035)
        for k, y in enumerate((.175, .385)):
            metal += [strap(f"fs{sx}{k}", [sx*(Wd/2-.075), y, D/2+.006], [.17, .062, .018]),
                      box(f"ft{sx}{k}", [sx*(Wd/2-.16), y, D/2+.006], [.044, .044, .018], B, rotate=[0, 0, 45]),
                      stud(f"s1{sx}{k}", [sx*(Wd/2-.035), y, D/2+.015]), stud(f"s2{sx}{k}", [sx*(Wd/2-.11), y, D/2+.015]),
                      strap(f"ss{sx}{k}", [sx*(Wd/2+.004), y, D/2-.07], [.018, .062, .16]), strap(f"bk{sx}{k}", [sx*(Wd/2-.075), y, -D/2-.006], [.17, .062, .018])]
        metal += [grp(f"handle{sx}", [torus("h", .055, .0115, BL, at=[0, -.02, 0], face="x"), box("cut", [0, .06, 0], [.1, .12, .2], BL, mode="sub"),
                                      cyl("pin", [-sx*.008, .040, .050], .016, .036, B, axis="x", round=.2), cyl("pin2", [-sx*.008, .040, -.050], .016, .036, B, axis="x", round=.2)], at=[sx*(Wd/2+.018), .295, 0])]
    metal += [box("lock", [0, .375, D/2+.008], [.11, .11, .022], B, round=.2), box("lock_tip", [0, .322, D/2+.008], [.072, .072, .022], B, rotate=[0, 0, 45]),
              cyl("keyhole", [0, .36, D/2+.022], .014, .03, BD, axis="z", mode="sub"), box("keyslot", [0, .34, D/2+.022], [.011, .034, .03], BD, mode="sub")]
    mlid = []
    for i, x in enumerate((-.29, 0, .29)):
        mlid += [strap(f"top{i}", [x, .583, 0], [.062, .016, D-.085]), box(f"sl{i}", [x, .558, D/2-.018], [.062, .017, .085], B, rotate=[45, 0, 0]),
                 box(f"slb{i}", [x, .558, -D/2+.018], [.062, .017, .085], B, rotate=[-45, 0, 0]),
                 strap(f"fr{i}", [x, .505, D/2+.016], [.062, .09, .018]), stud(f"st{i}", [x, .500, D/2+.026]), stud(f"su{i}", [x, .594, .09]), stud(f"sv{i}", [x, .594, -.09])]
    for sx in (1, -1):
        x = sx*(Wd/2-.035)
        mlid += [box(f"corner{sx}", [sx*(Wd/2-.04), .500, D/2+.016], [.125, .085, .018], B, round=.15), stud(f"cs{sx}", [sx*(Wd/2-.035), .500, D/2+.027]),
                 box(f"cside{sx}", [sx*(Wd/2+.016), .500, D/2-.045], [.018, .085, .12], B, round=.15), box(f"cornerb{sx}", [sx*(Wd/2-.04), .500, -D/2-.016], [.125, .085, .018], B, round=.15)]
    mlid += [box("hasp", [0, .470, D/2+.028], [.062, .14, .018], BL, round=.2), torus("hasp_eye", .020, .007, BL, at=[0, .408, D/2+.030]), stud("hs", [0, .50, D/2+.040])]
    return ("Mass: a plank chest with corner posts that end in short feet, a deep flat lid with chamfered long edges. Cut: board joints, the arches between the feet, the keyhole. Added: riveted bronze straps with pointed ends, lid bands, corner plates, a lock with its hasp, a drop handle at each end.",
            tags("chest", ["treasure chest", "strongbox", "coffer", "wooden chest", "loot"], "ground", {"Wood": H_("oak"), "Metal": H_("bronze"), "Wood_lid": H_("oak"), "Metal_lid": H_("bronze")}, setting=["home", "castle"],
                 parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, .45, -D/2], "axis": [1, 0, 0]}}),
            [L("Wood", body, .65), L("Metal", metal, .35, .85), L("Wood_lid", lid, .65), L("Metal_lid", mlid, .35, .85)])


@design("celtic/props/hardware/door_ring")
def door_ring():
    IR, IRL, IRD = "#5a5f65", "#7f858c", "#3d4045"
    t = .022; cy = .385
    def fleur(n, at, ang):
        k = [almond("tip", [0, .066, 0], .032, .055, t, IR)]
        for s in (1, -1):
            k.append(flat(f"curl{s}", [(s*x, y, r) for x, y, r in [(.008, .014, .020), (.040, .030, .018), (.064, .056, .012), (.066, .074, .010)]], t, IR))
        k += [box("waist", [0, .010, 0], [.062, .026, t+.012], IRL, round=.3), cyl("stud", [0, .040, t/2+.002], .014, .014, IRL, axis="z", round=.4)]
        return grp(n, k, at=at, rotate=[0, 0, ang])
    plate = [ball("hub", [0, cy, 0], [.12, .12, t], IR), cyl("disc", [0, cy, 0], .060, t, IR, axis="z"),
             box("armx", [0, cy, 0], [.24, .050, t], IR), box("army", [0, cy-.01, 0], [.050, .17, t], IR),
             fleur("top", [0, cy+.062, 0], 0), fleur("right", [.105, cy, 0], -90), fleur("left", [-.105, cy, 0], 90),
             almond("tail", [0, cy-.175, 0], .028, .052, t, IR),
             grp("tail_curls", [flat("c", [(.008, cy-.115, .018), (.038, cy-.130, .014), (.056, cy-.158, .010)], t, IR)], mirror="x"),
             cyl("stud_low", [0, cy-.090, t/2+.002], .014, .014, IRL, axis="z", round=.4),
             # the staple that holds the ring
             grp("staple", [cyl("k", [0, cy+.004, .040], .030, .062, IRL, axis="y", round=.2), box("neck", [0, cy+.004, .020], [.052, .048, .040], IR),
                            torus("band", .030, .0065, IRD, at=[0, cy+.035, .040], face="y"), torus("band2", .030, .0065, IRD, at=[0, cy-.027, .040], face="y")])]
    R = .135
    ring_ = [torus("ring", R, .0185, IRL, at=[0, cy-R, .040]),
             grp("knuckle", [cyl("k", [0, 0, 0], .027, .058, IR, axis="x", round=.2), torus("b", .025, .006, IRD, at=[.029, 0, 0], face="x"), torus("b2", .025, .006, IRD, at=[-.029, 0, 0], face="x")], at=[0, cy-2*R, .040])]
    lift = -(cy-2*R-.031)
    k = [grp("plate", plate, at=[0, rd(lift), 0])]
    k2 = [grp("swing", ring_, at=[0, rd(lift), 0])]
    return ("Mass: a flat forged back plate with three fleur-de-lis arms and a short pointed tail. Added: domed studs, a barrel staple, a heavy round ring hanging in it with a knuckle at the bottom.",
            tags("handle", ["door knocker", "ring handle", "door ring", "door pull", "iron ring"], "wall", {"Metal": "wrought_iron", "Metal_ring": "wrought_iron"}, 2, setting=["castle", "home"],
                 parts={"ring": {"layers": ["Metal_ring"], "joint": "hinge", "pivot": [0, rd(cy+lift), .04], "axis": [1, 0, 0]}}),
            [L("Metal", k, .45, .8), L("Metal_ring", k2, .4, .8)])


@design("celtic/props/tools/tongs")
def tongs():
    A, B, R = "#7b7f86", "#63676d", "#a0a5ab"
    def lever(n, s, z, c):
        P = lambda pts: [(s*x, y) for x, y in pts]
        rein = band_xy("rein", P([(-.088, .020), (-.058, .120), (-.030, .260), (-.006, .385), (0, .412)]), .021, .018, c, z=z, m=2)
        hook = band_xy("hook", P([(-.088, .022), (-.100, .010), (-.118, .016)]), .019, .018, c, z=z, m=2)
        jaw = band_xy("jaw", P([(0, .412), (.018, .430), (.052, .450), (.064, .490), (.050, .528), (.022, .545)]), .025, .020, c, z=z, m=2)
        tip = band_xy("tip", P([(.022, .545), (.011, .565), (.011, .625)]), .020, .034, c, z=z/3, m=2)
        return grp(n, [rein, hook, jaw, tip, cyl("eye", [0, .412, z], .030, .018, c, axis="z", round=.2)])
    k = [lever("a", 1, .009, A), lever("b", -1, -.009, B), cyl("rivet", [0, .412, 0], .016, .050, R, axis="z", round=.3)]
    return ("Mass: two flat forged levers crossing at a rivet: long straight reins with small outward hooks, round bowed jaws closing into flat parallel tips. Added: rivet bosses.",
            tags("tongs", ["smith's tongs", "blacksmith tongs", "forge tongs", "pincers"], "held", {"Metal": "wrought_iron"}, setting=["workshop"]),
            [L("Metal", k, .45, .85)])


@design("celtic/props/travel/horse_bit")
def horse_bit():
    B, BL, BD = "#9c8448", "#c2a863", "#75602e"
    cy = .165; X = .165
    side = [rod("cheek", [X, cy-.095, 0], [X, cy+.095, 0], .0125, B),
            lathe("boss", [X, cy, 0], [[.016, -.045], [.027, -.030], [.027, .030], [.016, .045]], BL),
            torus("top", .032, .0100, BL, at=[X, cy+.122, 0]), torus("bottom", .032, .0100, BL, at=[X, cy-.122, 0]),
            torus("collar_t", .014, .006, BD, at=[X, cy+.082, 0], face="y"), torus("collar_b", .014, .006, BD, at=[X, cy-.082, 0], face="y"),
            wire("dee", [(X, cy+.082), (X+.040, cy+.072), (X+.068, cy+.030), (X+.072, cy), (X+.068, cy-.030), (X+.040, cy-.072), (X, cy-.082)], .0108, B)]
    mouth = [lathe("bar", [.0875, cy, 0], [[.011, -.070], [.012, -.055], [.022, .060], [.026, .070], [.026, .085]], B, axis="x", rotate=None)]
    mouth[0] = {"name": "bar", "brush": "lathe", "at": [.091, cy, 0], "profile": [[.0125, -.068], [.0135, -.040], [.021, .045], [.025, .056], [.025, .070]], "color": B, "blend": 0, "rotate": [0, 0, -90]}
    mid = [torus("link_a", .022, .0078, BL, at=[-.015, cy, 0]), torus("link_b", .022, .0078, BL, at=[.015, cy, 0], face="y")]
    k = [grp("cheeks", side, mirror="x"), grp("mouth", mouth, mirror="x"), *mid,
         rod("join_a", [-.040, cy, 0], [-.030, cy, 0], .0125, B), rod("join_b", [.030, cy, 0], [.040, cy, 0], .0125, B)]
    return ("Mass: a jointed bronze mouthpiece of two tapered bars linked by two interlocking rings. Added at each end: an upright cheek bar with a boss, a rein ring above and below and a broad D ring outward. Mirror x.",
            tags("bit", ["horse bit", "snaffle", "bridle bit", "horse tack", "harness"], "held", {"Bronze": "bronze"}, 2, setting=["farm", "road"]),
            [L("Bronze", k, .3, .85)])


# ================================================================ PART 2
@design("celtic/props/vehicles/wheel_chariot")
def wheel_chariot():
    W, WL, WD, IR, IRL, B = "#7d5130", "#976740", "#47291a", "#54575c", "#7d8288", "#8c6d38"
    cy = .46
    rim = grp("rim", [cyl("o", [0, 0, 0], .438, .072, W, axis="z"), cyl("i", [0, 0, 0], .362, .2, WD, axis="z", mode="sub"),
                      grp("felloes", [box("j", [0, 0, 0], [.008, .12, .2], WD)], repeat=rad(6, .40, "z"), mode="seam", blend=.008),
                      torus("lip", .385, .006, WD, at=[0, 0, .036]), torus("lip_b", .385, .006, WD, at=[0, 0, -.036])])
    spokes = [grp(f"spoke{i}", [lathe("s", [0, .232, 0], [[.028, -.145], [.022, -.115], [.019, .02], [.017, .115], [.025, .140]], WL),
                                torus("ring", .023, .006, W, at=[0, .128, 0], face="y")], rotate=[0, 0, 30*i]) for i in range(12)]
    hub = [{"name": "hub", "brush": "lathe", "at": [0, 0, 0], "profile": [[.055, -.095], [.066, -.075], [.072, -.055], [.105, -.040], [.108, .040], [.072, .055], [.066, .075], [.055, .095]], "color": W, "blend": 0, "rotate": [90, 0, 0]},
           cyl("bore", [0, 0, 0], .030, .3, WD, axis="z", mode="sub")]
    wood = [grp("wheel", [rim, *spokes, *hub], at=[0, cy, 0])]
    tyre = grp("tyre", [cyl("o", [0, 0, 0], .46, .066, IR, axis="z", round=.04), cyl("i", [0, 0, 0], .434, .2, IR, axis="z", mode="sub")])
    bands = [torus("hub_ring", .088, .009, B, at=[0, 0, z]) for z in (.048, -.048)]+[torus("nose", .048, .010, B, at=[0, 0, z]) for z in (.094, -.094)]
    nail = grp("nails", [ball("n", [0, 0, z], [.020, .020, .014], IRL) for z in (.037, -.037)], repeat=rad(18, .410, "z"))
    return ("Mass: a light tall wheel: a thick wooden felloe ring, twelve turned spokes, a long stepped turned hub. Cut: the axle bore, felloe joints. Added: a thin iron tyre, nails through the felloes, bronze hub bands.",
            tags("wheel", ["chariot wheel", "cart wheel", "wagon wheel", "spoked wheel"], "ground", {"Wood": "oak", "Metal": H_("iron"), "Bronze": "bronze"}, setting=["road", "farm"]),
            [L("Wood", wood, .65), L("Metal", [grp("iron", [tyre, nail], at=[0, cy, 0])], .4, .8), L("Bronze", [grp("bz", bands, at=[0, cy, 0])], .35, .85)])


@design("celtic/architecture/roofs/roof_shingle")
def roof_shingle():
    COLS, WD, BEAM = ["#8c6340", "#7e573a", "#96704a", "#80603f"], "#3f2a1b", "#6b4429"
    Wd, D, H = 2.55, 1.25, 1.45
    ln = math.hypot(D, H); a = math.degrees(math.atan2(H, D))
    nx = 9; p = Wd/nx; rows = 5; s = (ln-.02)/rows
    kids = [box("boards", [0, -.04, ln/2-.03], [Wd-.12, .05, ln-.10], WD)]
    for i in range(rows):
        c = COLS[i % 4]; z0 = i*s-(.0 if i else .0); z1 = (i+1)*s+.03
        r = p/2-.004; body_end = z1-r
        xs = lambda k: rd(-Wd/2+p*(k+.5))
        k = [box("slab", [0, 0, (z0+body_end)/2], [Wd, .034, body_end-z0+.01], c),
             cyl("tongue", [0, 0, rd(body_end)], r, .034, c, repeat=lin(nx=nx, sx=p)),
             box("gap", [0, 0, rd(z1-.17)], [.012, .2, .34], WD, mode="sub", repeat=lin(nx=nx-1, sx=p))]
        kids.append(grp(f"row{i}", k, at=[0, rd(.012), 0], rotate=[0, 0, 0]) if False else grp(f"row{i}", [grp("tilt", [{**q, "at": [q["at"][0], q["at"][1], rd(q["at"][2]-z0)]} for q in k], at=[0, .006, rd(z0)], rotate=[-3.2, 0, 0])]))
    slope = grp("slope", kids, at=[0, H, 0], rotate=[rd(a), 0, 0])
    half = [slope]
    wood = [grp("slopes", half, mirror="z")]
    raf = grp("rafters", [box("raf", [0, -.11, ln/2], [.13, .12, ln+.02], BEAM)], at=[0, H, 0], rotate=[rd(a), 0, 0])
    fr = [grp("frame", [raf], mirror="z"), box("tie", [0, .34, 0], [.12, .12, 2*D*(1-.34/H)-.06], BEAM), box("king", [0, rd((.34+H-.1)/2), 0], [.11, rd(H-.1-.34), .11], BEAM)]
    wood.append(grp("ends", [grp("end", fr, at=[Wd/2-.16, 0, 0])], mirror="x"))
    wood += [box("purlin", [0, .34, rd(D*(1-.34/H)-.14)], [Wd-.2, .11, .11], BEAM, mirror="z"),
             box("ridge_beam", [0, H-.14, 0], [Wd-.1, .13, .13], BEAM),
             grp("cap", [box("cap", [0, -.0, .11], [Wd+.06, .05, .24], "#9a7048", round=.15)], at=[0, H+.085, 0], rotate=[rd(a), 0, 0])]
    wood.append(grp("cap_b", [box("cap", [0, 0, -.11], [Wd+.06, .05, .24], "#9a7048", round=.15)], at=[0, H+.085, 0], rotate=[rd(-a), 0, 0]))
    return ("Mass: a gable roof section, two straight slopes of overlapping shingles with rounded lower ends in five courses, on an open timber frame: rafters, tie beams, king posts, purlins and a ridge. Cut: the gaps between shingles. Added: ridge boards. Mirror z.",
            tags("roof", ["shingle roof", "wooden roof", "gable roof", "roof section", "cottage roof"], "roof", {"Wood": "lumber"}, setting=["home", "farm", "town"]),
            [L("Wood", wood, .8)])


@design("celtic/props/kitchen/firedogs")
def firedogs():
    I, IL, ID = "#575b61", "#7d828a", "#3f4247"
    x = .31
    dog = [box("post", [0, .43, 0], [.046, .46, .046], I), box("neck", [0, .68, 0], [.032, .06, .032], I),
           torus("ring", .056, .0165, IL, at=[0, .745, 0]),
           box("collar", [0, .44, 0], [.072, .030, .072], IL, round=.2), box("collar2", [0, .655, 0], [.062, .024, .062], IL, round=.2), box("block", [0, .23, 0], [.064, .09, .064], I, round=.15),
           grp("legs", [band_xy("leg", [(0, .235), (.060, .200), (.092, .130), (.100, .050), (.128, .016), (.165, .024)], .032, .046, I)], mirror="x"),
           box("log_bar", [0, .235, -.21], [.040, .040, .44], I), box("rear", [0, .175, -.41], [.042, .35, .042], I), box("rear_foot", [0, .014, -.41], [.042, .028, .11], I),
           box("rear_cap", [0, .358, -.41], [.056, .022, .056], IL, round=.2)]
    k = [grp("dogs", [grp("dog", dog, at=[x, 0, 0])], mirror="x"), box("crossbar", [0, .235, -.02], [2*x, .036, .036], IL), box("crossbar_back", [0, .235, -.38], [2*x, .032, .032], I)]
    return ("Mass: two forged andirons, each an upright with a ring finial on two arched splayed feet, a log bar running back to a short rear post. Joined by two crossbars. Mirror x.",
            tags("firedogs", ["andirons", "fire dogs", "hearth irons", "fireplace irons", "log holder"], "ground", {"Metal": "wrought_iron"}, setting=["home", "tavern", "castle"]),
            [L("Metal", [grp("all", k, at=[0, 0, .2])], .5, .8)])


@design("celtic/props/tableware/spoon_bronze")
def spoon_bronze():
    B, BL, BD = "#9a8046", "#c6ab66", "#6c5729"
    by = .352
    bowl = grp("bowl", [ball("o", [0, by, 0], [.142, .192, .070], B), ball("i", [0, by+.003, .026], [.116, .164, .060], BD, mode="sub"),
                        box("front", [0, by, .061], [.3, .3, .10], B, mode="sub")])
    stem = flat("stem", [(0, .268, .021), (0, .240, .0125), (0, .19, .012), (0, .135, .015), (0, .09, .030), (0, .055, .038), (0, .035, .028), (0, .018, .014)], .018, B)
    deco = [torus("eye_a", .017, .0036, BL, at=[0, .056, .010]), ball("d", [0, .056, .009], [.012, .012, .009], BL),
            torus("eye_b", .0095, .0033, BL, at=[0, .098, .010]), ball("tip", [0, .021, .009], [.012, .012, .008], BL),
            torus("neck", .012, .0046, BL, at=[0, .258, 0], face="y")]
    for s in (1, -1):
        deco.append(wire(f"v{s}", [(s*.004, .190), (s*.008, .160), (s*.006, .122), (s*.018, .092), (s*.031, .062), (s*.025, .038), (s*.008, .030)], .0038, BL, z=.0085))
    return ("Mass: a cast bronze spoon standing bowl up: a leaf-oval shallow bowl, a slim flat stem widening into a spatulate end. Cut: the hollow of the bowl. Added: raised curving lines and ring-and-dot ornament on the grip, a neck collar.",
            tags("spoon", ["bronze spoon", "ladle", "feasting spoon", "cutlery"], "held", {"Bronze": "bronze"}, 2, setting=["home", "palace"]),
            [L("Bronze", [bowl, stem, *deco], .3, .85)])


@design("celtic/props/kitchen/spoon_wood")
def spoon_wood():
    W, WD, WI = "#a4683c", "#4f2f1a", "#84502c"
    by = .288
    bowl = grp("bowl", [ball("o", [0, by, 0], [.105, .128, .070], W), ball("i", [0, by+.002, .022], [.082, .104, .060], WI, mode="sub"),
                        box("front", [0, by, .066], [.3, .3, .10], W, mode="sub")])
    stem = grp("stem", [tube("s", [(0, .238, -.012, .021), (0, .205, -.008, .013), (0, .13, -.002, .014), (0, .065, 0, .017), (0, .030, 0, .024), (0, .020, 0, .020)], .015, W),
                        box("t", [0, .12, 0], [.1, .28, .024], W, mode="intersect", round=.4),
                        cyl("hole", [0, .030, 0], .0095, .1, WD, axis="z", mode="sub")])
    return ("Mass: one carved wooden spoon standing bowl up: a deep round-oval bowl, a slender handle swelling to a rounded end. Cut: the hollow, the hanging hole.",
            tags("spoon", ["wooden spoon", "cooking spoon", "stirring spoon", "kitchen spoon"], "held", {"Wood": "lumber"}, setting=["home"]),
            [L("Wood", [bowl, stem], .55)])


@design("celtic/props/tools/sickle_bronze")
def sickle_bronze():
    B, BL, BD, W, WD = "#a58a4a", "#cbb26c", "#7b6330", "#86522e", "#4d2e19"
    cx, cy, r = -.042, .232, .095
    hx = .053
    path = [(hx, .140, .013), (hx+.002, .175, .014), (hx+.004, .200, .023)]
    ws = [.023, .025, .025, .023, .021, .017, .013, .010]
    pts = arc(cx, cy, r, 6, 166, len(ws))
    path += [(x, y, w) for (x, y), w in zip(pts, ws)]
    path.append((cx+(r+.004)*cos(183), cy+(r+.004)*sin(183), .010))
    blade = flat("blade", path, .013, B)
    rib = wire("rib", [(x, y) for x, y in arc(cx, cy, r+.006, 10, 138, 12)], .0100, BL, z=-.0)
    ribc = grp("midrib", [rib, box("t", [cx, cy+.02, 0], [.4, .4, .019], BL, mode="intersect")])
    ferr = [cyl("ferrule", [hx, .128, 0], .024, .036, B, round=.15), torus("f1", .023, .0050, BL, at=[hx, .145, 0], face="y"), torus("f2", .023, .0050, BL, at=[hx, .112, 0], face="y")]
    grip = [lathe("grip", [hx, 0, 0], [[.014, 0], [.026, .006], [.027, .016], [.018, .030], [.021, .060], [.020, .090], [.022, .116]], W),
            torus("g", .0215, .0036, WD, at=[hx, .030, 0], face="y")]
    return ("Mass: a broad bronze crescent sweeping up and over to a fine point from a short neck, a turned wooden grip with a knob. Added: a raised midrib along the back, a ringed bronze ferrule.",
            tags("sickle", ["bronze sickle", "reaping hook", "harvest tool", "golden sickle", "druid sickle"], "held", {"Bronze": "bronze", "Wood": "lumber"}, setting=["farm"]),
            [L("Bronze", [blade, ribc, *ferr], .3, .85), L("Wood", grip, .55)])


@design("celtic/props/tools/billhook")
def billhook():
    ST, STL, IRD, W, WD = "#767c84", "#c2c9cf", "#4a4e54", "#80502f", "#452817"
    path = [(.052, .145, .012), (.048, .180, .013), (.038, .200, .026), (.024, .240, .030), (.004, .290, .032), (-.022, .335, .031), (-.055, .368, .026), (-.088, .376, .018), (-.114, .362, .010), (-.126, .345, .010)]
    blade = flat("blade", path, .015, ST)
    edge = flat("edge", [(.010, .200, .010), (-.006, .238, .010), (-.028, .288, .011), (-.050, .325, .011), (-.072, .350, .010), (-.100, .358, .010), (-.122, .345, .010)], .009, STL)
    nub = [torus("nub", .0125, .0068, "#a08a52", at=[.031, .318, 0]), box("nub_root", [.026, .316, 0], [.026, .012, .010], ST, rotate=[0, 0, 28])]
    ferr = [cyl("ferrule", [.053, .132, 0], .022, .030, IRD, round=.15), torus("f1", .021, .0048, ST, at=[.053, .146, 0], face="y"), torus("f2", .021, .0048, ST, at=[.053, .118, 0], face="y")]
    grip = [grp("grip", [lathe("g", [0, 0, 0], [[.016, 0], [.027, .010], [.028, .032], [.018, .055], [.022, .085], [.019, .112], [.021, .122]], W),
                         cyl("hole", [0, .024, 0], .009, .1, WD, axis="z", mode="sub")], at=[.053, 0, 0])]
    return ("Mass: a long flat iron blade leaning forward from a waisted tang and curving over into a pointed hook, a swelled turned grip. Cut: the thong hole. Added: a bright ground edge along the inside, a small ring boss on the back, a ringed ferrule.",
            tags("billhook", ["bill hook", "brush hook", "pruning knife", "hedging tool"], "held", {"Metal": "wrought_iron", "Wood": "lumber"}, setting=["farm", "workshop"]),
            [L("Metal", [blade, edge, *nub, *ferr], .4, .85), L("Wood", grip, .55)])


@design("celtic/props/tableware/bowl_quaich")
def bowl_quaich():
    W, WL, WD, WI = "#94582f", "#b2764a", "#4e2c17", "#7a4524"
    prof = [(0, .105), (.022, .103), (.030, .090), (.045, .120), (.072, .158), (.108, .184), (.150, .196), (.185, .196), (.205, .198)]
    body = [turned("body", prof, W), ball("hollow", [0, .215, 0], [.340, .270, .340], WI, mode="sub"),
            torus("rim", .186, .0125, WL, at=[0, .205, 0], face="y"), torus("foot", .100, .0075, WL, at=[0, .012, 0], face="y")]
    lug = grp("lug", [box("plate", [.232, .194, 0], [.105, .040, .115], WL, round=.4), ball("tip", [.270, .192, 0], [.050, .040, .125], WL),
                      box("under", [.200, .168, 0], [.070, .050, .075], W, round=.7, blend=.03)], mirror="x")
    band = [torus(f"line{i}", rd(interp(prof, y)-.001), .0055, WL, at=[0, y, 0], face="y") for i, y in enumerate((.071, .163))]
    n, yc = 9, .117
    for j in (0, 1):
        pts = []
        for i in range(n*8+1):
            th = 360*i/(n*8); ph = math.radians(th*n/2)+j*math.pi
            y = yc+.028*math.sin(ph); rr = interp(prof, y)+.0005+.0055*math.cos(ph)*(1 if j else -1)
            pts.append((rr*sin(th), y, rr*cos(th), .0100))
        band.append(tube(f"braid{j}", pts, .01, WL))
    return ("Mass: a wide turned wooden bowl on a low foot, hollow. Added: two flat lugs level with the rim, a rolled lip, a raised two-strand braid between two lines round the belly.",
            tags("bowl", ["quaich", "drinking bowl", "cup", "two handled cup", "wooden bowl"], "surface", {"Wood": H_("lumber")}, 2, setting=["home", "tavern"]),
            [L("Wood", body+[lug]+band, .45)])


@design("celtic/props/containers/bucket_bronze")
def bucket_bronze():
    W, WD, WL, B, BL = "#8a5a34", "#47291a", "#9d6c42", "#86743e", "#c0a860"
    prof = [(0, .150), (.30, .180)]
    r = lambda y: interp(prof, y)
    body = [turned("tub", [(0, .150), (.15, .165), (.30, .180)], W),
            box("ear", [.160, .32, 0], [.032, .12, .070], WL, round=.25, mirror="x"),
            cyl("bore", [0, .30, 0], .150, .52, WD, mode="sub"),
            grp("staves", [box("j", [0, 0, 0], [.008, .70, .08], WD)], at=[0, .15, 0], repeat=rad(18, .172), mode="seam", blend=.008),
            cyl("peg", [.170, .355, 0], .018, .058, WD, axis="x", round=.3, mirror="x")]
    hoops = []
    for i, y in enumerate((.062, .225)):
        hoops.append(grp(f"hoop{i}", [lathe("o", [0, 0, 0], [[rd(r(y-.024)+.009), rd(y-.024)], [rd(r(y+.024)+.009), rd(y+.024)]], B),
                                      cyl("i", [0, y, 0], r(y)-.012, .2, B, mode="sub"),
                                      grp("rivets", [ball("rv", [0, y, 0], [.018, .018, .018], BL)], repeat=rad(8, r(y)+.009))]))
    bail = [wire("bail", [(-.188, .355), (-.175, .395), (-.120, .440), (0, .462), (.120, .440), (.175, .395), (.188, .355)], .0105, BL),
            torus("eye", .016, .0075, BL, at=[.190, .355, 0], face="x", mirror="x")]
    return ("Mass: a tapering staved bucket, wider at the mouth, hollow. Cut: the bore and stave joints. Added: two riveted bronze hoops, two tall stave ears with pegs, an arched bronze bail handle.",
            tags("bucket", ["wooden bucket", "pail", "water bucket", "bronze bound bucket"], "ground", {"Wood": H_("oak"), "Bronze": H_("bronze"), "Bronze_handle": "bronze"}, setting=["home", "farm"],
                 parts={"handle": {"layers": ["Bronze_handle"], "joint": "hinge", "pivot": [0, .355, 0], "axis": [1, 0, 0]}}),
            [L("Wood", body, .65), L("Bronze", hoops, .35, .85), L("Bronze_handle", bail, .35, .85)])


@design("celtic/props/decor/mount_wheel_cross")
def mount_wheel_cross():
    B, BL, BD = "#8e7640", "#c7ad68", "#5d4b24"
    cy = .26
    ringk = [grp("ring", [cyl("o", [0, 0, 0], .212, .026, B, axis="z"), cyl("i", [0, 0, 0], .150, .1, B, axis="z", mode="sub")]),
             torus("ro", .208, .0075, BL, at=[0, 0, .011]), torus("ri", .155, .0075, BL, at=[0, 0, .011]),
             grp("ticks", [box("t", [0, 0, .013], [.011, .028, .008], BL, rotate=[0, 0, 30]), box("u", [.014, 0, .013], [.011, .020, .008], BL)], repeat=rad(28, .182, "z"))]
    def arm(n, ang):
        outline = [(.035, .040), (.10, .030), (.15, .036), (.20, .050), (.245, .068), (.258, .070)]
        plate = grp("plate", [ext("o", outline, B), box("d", [0, .145, 0], [.3, .25, .046], B, mode="intersect"),
                              cyl("end", [0, .435, 0], .185, .1, B, axis="z", mode="sub")])
        z = .024
        k = [plate]
        for s in (1, -1):
            k.append(wire(f"edge{s}", [(s*.033, .060), (s*.024, .10), (s*.030, .15), (s*.044, .20), (s*.059, .241)], .0062, BL, z=z-.001))
            k.append(wire(f"knot{s}", [(s*-.016, .072), (s*.014, .105), (s*-.012, .140), (s*-.028, .180), (s*0, .212), (s*.022, .200)], .0052, BL, z=z+(.0012 if s > 0 else -.0002)))
        return grp(n, k, rotate=[0, 0, ang])
    centre = [grp("boss", [cyl("c", [0, 0, 0], .068, .048, B, axis="z"), cyl("h", [0, 0, 0], .030, .2, BD, axis="z", mode="sub")]), torus("hr", .037, .0085, BL, at=[0, 0, .022]), torus("hr2", .063, .0055, BL, at=[0, 0, .022])]
    k = [grp("cross", ringk+[arm(f"arm{i}", 90*i) for i in range(4)]+centre, at=[0, cy, 0])]
    return ("Mass: a flat cast ring crossed by four flaring arms with hollow ends that reach past it. Cut: the open quarters and the middle hole. Added: raised borders, a two-strand knot on each arm, hatched marks round the ring, a collar at the centre.",
            tags("ornament", ["wheel cross", "celtic cross", "bronze mount", "sun cross", "wall ornament"], "wall", {"Bronze": "bronze"}, 2, setting=["church", "shrine", "home"]),
            [L("Bronze", k, .32, .85)])


@design("celtic/props/hardware/latch_iron")
def latch_iron():
    I, IL, ID = "#575b60", "#7b8188", "#383b3f"
    cy = .14
    def stud(n, x, y, z=.014): return ball(n, [x, y, z], [.026, .026, .018], IL)
    lx, rx = -.155, .155
    plate = []
    # left strap: a vertical bar with leaf ends and a leaf pointing outward
    plate += [box("lbar", [lx, cy, 0], [.046, .17, .020], I), almond("ltop", [lx, cy+.098, 0], .034, .045, .020, I), almond("lbot", [lx, cy-.098, 0], .034, .045, .020, I),
              almond("lout", [lx-.045, cy, 0], .024, .040, .018, I, rotate=[0, 0, 90]), box("lneck", [lx-.015, cy, 0], [.035, .030, .018], I),
              stud("s1", lx, cy+.098), stud("s2", lx, cy-.098), stud("s3", lx-.05, cy)]
    keep = lambda n, x: grp(n, [box("o", [x, cy, .025], [.040, .078, .048], IL, round=.2), box("i", [x, cy, .024], [.08, .040, .026], ID, mode="sub")])
    plate += [keep("keep_l", lx), box("rplate", [rx, cy, 0], [.080, .27, .020], I, round=.1),
              *[stud(f"r{i}", rx+sx*.022, cy+sy*.112) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))],
              grp("barrel", [cyl("b", [rx-.022, cy, .026], .025, .11, IL, round=.15), torus("b1", .024, .006, ID, at=[rx-.022, cy+.035, .026], face="y"), torus("b2", .024, .006, ID, at=[rx-.022, cy-.035, .026], face="y")]),
              box("rweb", [rx-.012, cy, .013], [.035, .08, .026], I)]
    bolt = [box("bar", [-.035, cy, .025], [.32, .038, .024], I, round=.15),
            box("hang", [.010, cy-.035, .044], [.048, .115, .018], IL, round=.25), ball("hang_end", [.010, cy-.092, .044], [.048, .048, .018], IL),
            box("slot", [.010, cy-.075, .044], [.016, .046, .06], ID, mode="sub", round=.9),
            box("collar", [.010, cy, .030], [.052, .056, .040], IL, round=.2)]
    low = cy-.135
    return ("Mass: a sliding iron bolt: a flat bar running through a staple on a leaf-ended strap into a barrel on a riveted keep plate. Added: rivet heads, a hanging slotted pull on a collar.",
            tags("latch", ["door bolt", "bolt", "door latch", "slide bolt", "lock"], "wall", {"Metal": "wrought_iron", "Metal_bolt": "wrought_iron"}, setting=["home", "castle", "farm"],
                 parts={"bolt": {"layers": ["Metal_bolt"], "joint": "slide", "pivot": [0, rd(cy-low), .025], "axis": [1, 0, 0]}}),
            [L("Metal", [grp("p", plate, at=[0, rd(-low), 0])], .5, .8), L("Metal_bolt", [grp("b", bolt, at=[0, rd(-low), 0])], .42, .8)])


if __name__ == "__main__":
    memo = ROOT / "_scratch/ce05/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for key in sys.argv[1:] or TYPES:
        path, fn = TYPES[key]; d = ROOT / path / "candidates"; d.mkdir(parents=True, exist_ok=True)
        if key not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[key] = f"c{i:02d}"
        about, t, layers = fn()
        (d / f"{nums[key]}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1, default=float), encoding="utf-8")
        json.dump(nums, open(memo, "w"))
        print(f"{path}:{nums[key]}")
