"""REDO11: two repairs (paint can, sandbox) and twelve redos.
Usage: python tools/designs/redo11.py type[:cNN] ...   (writes candidates/cNN.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path, c):
    def f(fn):
        t = path.split("/")[-1]; DIRS[t] = path; FUN.setdefault(t, {})[c] = fn; return fn
    return f
def load(path, c): return json.loads((ROOT / path / "candidates" / f"{c}.json").read_text(encoding="utf-8"))
def find(shapes, name):
    for s in shapes:
        if s["name"] == name: return s
        if "children" in s:
            q = find(s["children"], name)
            if q: return q
def layer(spec, n): return next(l for l in spec["layers"] if l["name"] == n)

# ====================================================================== repair: paint can
@design("everyday/props/tools/paint_can", "c03")
def paint_can():
    d = load("everyday/props/tools/paint_can", "c02")
    R, a, r = .082, 77, .074
    sa, ca = math.sin(math.radians(a)), math.cos(math.radians(a))
    lid = find(layer(d, "Steel_lid")["shapes"], "lid")
    cy = (r+.002)*sa - .006*ca
    # sample the lid's inner face and edge, find the smallest centre x that keeps every point outside the can
    def body(y):
        if y < .012 or y > .178: return R+.0035
        if .054 < y < .129 or .026 < y < .046: return R+.0022
        return R
    need = 0
    turn = math.radians(38)
    for rr, w in ((r, -.011), (r-.006, -.011), (r, .001), (r+.002, .0005), (r+.002, .006), (.04, -.0028), (0, -.0028)):
        for i in range(181):
            t = math.radians(i*2)
            u, z = rr*math.cos(t), rr*math.sin(t)         # u uphill in the disc, z across
            y = cy + u*sa + w*ca
            xr = -u*ca + w*sa                             # x relative to the disc centre
            rb = body(y)
            if abs(z) < rb: need = max(need, math.sqrt(rb*rb - z*z) - xr)
    lid["at"][0] = round(need + .0002, 5)
    lid["rotate"] = [0, 0, -a]
    lid["at"][1] = round((r+.002)*sa - .006*ca, 5)
    return d["about"] + " The lid rests against the wall without entering it.", d["tags"], d["layers"]

# ====================================================================== repair: sandbox
@design("everyday/props/toys/sandbox", "c03")
def sandbox():
    d = load("everyday/props/toys/sandbox", "c02")
    SN = "#dcbc7e"
    H, T = .72, .065
    def heap(n, x, z, w, h, dep, bl=.09, y=.18): return ball(n, [x, y, z], [w, h, dep], SN, blend=bl)
    sand = [box("fill", [0, .095, 0], [2*(H-T)+.02, .17, 2*(H-T)+.02], SN, round=.02),
            lathe("mound", [-.2, .24, -.17], [[.36, -.08], [.3, -.045], [.2, .02], [.11, .085], [.05, .115], [0, .125]], SN, blend=.07),
            heap("foot", -.06, -.2, .56, .15, .46, .11), heap("shoulder", -.32, -.02, .4, .16, .44, .1),
            heap("heap", .3, -.28, .46, .12, .38), heap("drift", -.36, .3, .6, .08, .46), heap("drift2", .4, .14, .4, .09, .56),
            heap("swell", -.02, .3, .6, .07, .34), heap("swell2", .24, .42, .38, .06, .24),
            ball("dip", [.12, .23, .08], [.5, .12, .44], SN, mode="sub", blend=.1),
            ball("dip2", [-.42, .235, .42], [.3, .1, .24], SN, mode="sub", blend=.08)]
    layer(d, "Sand")["shapes"] = sand
    return d["about"], d["tags"], d["layers"]

# ====================================================================== TAXI (bodywork machinery of redo01)
from redo01 import Classic, hs, rod, V, car_layers, seats, SDF, hard, BLK, GREY, CHROME, lin, rad
YEL, CREAM = "#f4b512", "#f6f0dc"
class Cab(Classic):
    def sculpt(s):
        def skin(n, c): return [*s.low(.005, c, "block side shoulder"), {**s.low(-.014, c, "block side shoulder")[0], "mode": "sub", "blend": 0}]
        def band(n, c, y, off):
            sq = .085
            cells = grp("cells", [grp("row", [box("sq", [.9, y, off], [.5, .075, sq], c)], repeat=lin(1, 1, 24, 0, 0, 2*sq))])
            cells["mode"] = "intersect"
            return grp(n, skin(n, c) + [cells])
        return [grp("Checker", [band("black1", "#17181b", .725, 0), band("white1", "#f4f2ea", .725, .085),
                                band("black2", "#17181b", .650, .085), band("white2", "#f4f2ea", .650, 0)])]
    def lid(s, g=0, c=None): return [box("lid", [0, 1.0, -2.14], [1.22+2*g, .84+2*g, 1.02+2*g], c or s.paint, round=.09), hs("under", (0, .575, 0), (0, -1, 0), c or s.paint, g, .03)]

@design("vehicles/props/vehicles/taxi", "c03")
def taxi():
    P, OFF = YEL, "#d9d9d4"
    s = Cab(paint=P, hw=.900, ys=.58, zs=-.05, rside=(1.0, 1.3, 6.4), nsh=(1, .36, 0), crease=.782, sill=.30, top=(-.35, .960, (11, 17, 19)), edge=.06, front=2.25, rear=-2.31, ynose=.58, ytail=.64, rnose=(3.2, 1.8, 4.8), rtail=(3.3, 1.8, 4.8), corner=.10, floor=.20, rib=1.8,
            flank=((.800, .93), (.665, 1.45)), rfl=2.4, lfl=4.8, zc=-.30, roof=1.545, rroof=(3.4, 3.6, 4.8), cant=.09, ws=((.95, .920), (.52, 1.490)), bl=((-1.55, .920), (-1.16, 1.490)), rws=2.0, rbl=2.0, header=.07,
            wtop=((.34, 1.405), (-.35, 1.432), (-1.20, 1.392)), belt=.950, wedge=.0, wfront=((.795, .920), (.375, 1.490)), wback=((-1.36, .920), (-.99, 1.490)), backr=2.0, dz=(-.42, .73), dy=.285, jamb=.73, fl=.30, cz=(-1.25, .76), wy=.325, ww=.190, ra=.378, axles=(1.45, -1.40), track=.785,
            pillars=((-.42, .085, 0), (-1.08, .030, 0)), wg=(.700, .585), wr=(.670, .560), tpivot=(0, .945, -1.65), trunk_layers=["Steel_trunk"])
    s.F = SDF(s.low()); X, Y = .640, .665
    ringz = None
    gr = lambda g, c: [box("grille", [0, .655, 2.2], [.86+2*g, .175+2*g, .7], c, round=.14)]
    zl = s.nz(X, Y)
    steel = [cyl("lamp_box", [X, Y, 2.22], .112, .5, BLK, axis="z", mode="sub"), grp("tail_box", [box("t", [.66, .715, -2.32], [.20, .26, .34], BLK, round=.4)], mode="sub"),
             grp("mouth", [*gr(0, BLK), {**s.low(-.07, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="sub"),
             grp("lid_hole", [*s.lid(.008, BLK), grp("in", hard(s.low(-.052, GREY, "block shoulder deck tail")), mode="sub"), grp("glass_foot", hard(s.cab(.0, P, "block backlight flank")), mode="sub")], mode="sub"),
             box("boot", [0, .68, -1.98], [1.04, .60, .48], GREY, mode="sub", round=.1),
             grp("ws_hole", [grp("p", s.pane(s.ws, .004, *s.wg, BLK, 1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"), grp("bl_hole", [grp("p", s.pane(s.bl, .004, *s.wr, BLK, -1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"),
             grp("bonnet", [box("b", [0, 1.17, 1.57], [1.20, .9, 1.14], BLK, round=.10)], mode="seam", blend=.009), grp("bonnet_spine", [box("spine", [0, .5, 1.65], [.10, 1.5, 1.3], P)], mode="seam", blend=.006),
             grp("louvres", [box("vent", [0, .93, 1.03], [.075, .3, .016], BLK, round=.3)], at=[.22, 0, 0], repeat=lin(4, 1, 1, .105, 0, 0), mode="sub"),
             grp("rear_door", [grp("leaf", [box("l", [.8, .615, -.835], [1.0, .66, .80], BLK, round=.05), cyl("arch", [.8, s.wy, s.axles[1]], .44, 2, BLK, axis="x", mode="sub")]),
                               grp("frame", [*s.dlo(.042, BLK, .05), hs("f", (0, 0, -.44), (0, 0, 1), BLK), hs("r", (0, 0, -1.20), (0, 0, -1), BLK)])], mode="seam", blend=.009),
             ball("scoop", [.905, .862, -1.04], [.06, .065, .15], P, mode="sub", blend=.008), box("handle", [.910, .868, -1.04], [.028, .026, .18], CHROME, round=.6),
             box("tunnel", [0, .19, -.2], [.28, .20, 3.6], GREY, round=.3, mode="sub"), box("pan", [.40, .19, 0], [.36, .035, 1.7], GREY, round=.3, mode="sub")]
    lights = [grp("Lamps", [grp("lens", [ball("lens", [X, Y, zl-.022], [.196, .196, .075], "#e9f0f2"), box("flutes", [X, Y, zl], [.008, .3, .3], "#b9c6cc", repeat=lin(5, 1, 1, .034, 0, 0), mode="seam", blend=.004)]),
                            cyl("bucket", [X, Y, zl-.075], .104, .10, GREY, axis="z"),
                            box("turn", [.66, .535, s.nz(.66, .535)-.004], [.17, .050, .04], "#ec8a1f", round=.4),
                            grp("tail", [*s.low(.012, "#b3161b", "block side shoulder deck tail"), box("t", [.66, .715, -2.32], [.185, .245, .34], "#b3161b", round=.4, mode="intersect"), {**s.low(-.12, GREY, "tail")[0], "mode": "sub", "blend": 0},
                                         box("split", [.66, .760, -2.4], [.3, .014, .5], "#5a0b0e", mode="seam", blend=.007), box("white", [.66, .635, -2.4], [.11, .042, .3], "#eee7e2", round=.5, mode="sub")])], mirror="x")]
    bar = lambda g0, g1, y, h, c, n: grp(n, [grp("outer", s.low(g1, c, "block side nose tail")), grp("inner", s.low(g0, c, "block side nose tail"), mode="sub"), box("slab", [.5, y, 0], [2, h, 4.8], c, round=.0, mode="intersect"), box("ends", [.98, y, -.03], [.66, 1, 3.92], c, mode="sub", round=.12)])
    chrome = [grp("Bumpers", [bar(.020, .070, .420, .11, CHROME, "blade"), box("stay_f", [.36, .42, 2.25], [.06, .05, .16], CHROME), box("stay_r", [.36, .42, -2.30], [.06, .05, .16], CHROME)], mirror="x"),
              grp("Bezels", [grp("bezel", [cyl("o", [X, Y, zl-.004], .126, .060, CHROME, axis="z", round=.5), cyl("i", [X, Y, zl], .096, .3, CHROME, axis="z", mode="sub")]),
                             grp("grille_frame", [*gr(.018, CHROME), grp("in", gr(-.006, CHROME), mode="sub"), grp("shell", [*s.low(.016, CHROME, "nose"), {**s.low(-.05, CHROME, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect")]),
                             grp("grille_bars", [box("bar", [.0, .655, 0], [.028, .2, 4.8], CHROME, repeat=lin(9, 1, 1, .092, 0, 0)), box("mid", [0, .655, 0], [.90, .020, 4.8], CHROME), grp("shell", [*s.low(-.010, CHROME, "nose"), {**s.low(-.072, CHROME, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect"), grp("in", gr(.004, CHROME), mode="intersect")])], mirror="x"),
              rod("exhaust", (.12, .215, 1.0), (.12, .215, -1.75), .034, "#7d8286"), box("silencer", [.36, .225, -1.98], [.46, .11, .22], "#7d8286", round=.6), rod("link", (.12, .215, -1.75), (.34, .225, -1.98), .03, "#7d8286", round=1), rod("tip", (.46, .235, -1.98), (.46, .235, -2.40), .030, CHROME), rod("tip_bore", (.46, .235, -2.33), (.46, .235, -2.45), .020, BLK, mode="sub"),
              rod("axle", (-.74, .325, -1.40), (.74, .325, -1.40), .038, GREY), ball("diff", [0, .325, -1.40], [.25, .23, .27], GREY), rod("axle_f", (-.74, .325, 1.45), (.74, .325, 1.45), .038, GREY), box("engine", [0, .32, 1.45], [.5, .25, .44], GREY, round=.3),
              box("length", [0, .6, -.03], [2.6, 2, 4.86], CHROME, mode="intersect")]
    rubber = [grp("Rubber", [bar(.064, .084, .420, .035, BLK, "strip"), box("overrider_f", [.36, .425, s.nz(.36, .425)+.058], [.06, .16, .08], BLK, round=.6), box("overrider_r", [.36, .425, s.tz(.36, .425)-.058], [.06, .16, .08], BLK, round=.6)], mirror="x")]
    trim = [grp("Plates", [box("front", [0, .300, s.nz(0, .30)+.006], [.44, .095, .03], "#e8eaea", round=.2), box("rear", [0, .515, s.tz(0, .515)-.004], [.44, .09, .03], "#e8eaea", round=.2)]),
            grp("Wipers", [rod("arm", V(-.08, 0, 0)+s.pt(s.ws, .10, .012), V(-.46, 0, 0)+s.pt(s.ws, .17, -.040), .010, BLK, round=1), rod("arm2", V(.48, 0, 0)+s.pt(s.ws, .10, -.035), V(.10, 0, 0)+s.pt(s.ws, .17, .012), .010, BLK, round=1)]),
            grp("Dash", [box("dash", [0, .83, .58], [1.28, .16, .24], GREY, round=.4), box("face", [0, .83, .455], [1.1, .07, .03], CHROME, round=.3)]),
            grp("Steering", [cyl("o", [0, 0, 0], .195, .028, BLK, round=.8), cyl("i", [0, 0, 0], .167, .2, BLK, mode="sub", blend=.01), box("spoke", [0, 0, 0], [.35, .016, .03], BLK, round=.4), cyl("hub", [0, 0, 0], .05, .05, BLK, round=.4)], at=[.36, .87, .35], rotate=[-58, 0, 0]), rod("column", (.36, .87, .35), (.36, .80, .52), .03, BLK)]
    roof = [box("base", [0, 1.548, -.30], [.62, .045, .27], BLK, round=.3), box("lamp", [0, 1.625, -.30], [.54, .15, .20], CREAM, round=.35),
            box("end", [.25, 1.625, -.30], [.075, .165, .215], YEL, round=.3, mirror="x"), box("top_line", [0, 1.655, -.30], [.6, .012, .3], BLK, mode="seam", blend=.006)]
    about = ("A roomy old-style saloon taxi, yellow, far longer than the family car: long bonnet and boot, tall upright cabin. Mass: one skin cut out by huge curved surfaces. Cut: wheel arches, windows with a bright rebate, doorways, boot, lamp boxes, grille. "
             "Seams: bonnet and spine, rear doors. Mirror: everything in x. Added: two-row checker band of inlaid squares, chrome bumpers and grille, blank roof lamp, mirrors, handles, fare meter, seats, five-part wheels with domed caps.")
    a, t, Ls = car_layers(s, steel, {"Rubber_bumper": rubber, "Plastic_lights": lights, "Plastic_trim": trim, "Steel_trim": chrome}, "", seats("#3d4148", "#2c3036", .30, (-.02, -.86), .35), about, ("steel", OFF))
    Ls.append(L("Plastic_roof_light", roof, .3))
    t["layers"].pop("Steel_bogus", None)
    meta = json.loads((ROOT / "vehicles/props/vehicles/taxi/meta.json").read_text(encoding="utf-8"))["tags"]
    t.update({"is": "taxi", "aka": meta["aka"]})
    t["layers"]["Plastic_roof_light"] = {"material": "plastic"}
    return about, t, Ls

def write(t, c):
    about, tg, layers = FUN[t][c]()
    d = ROOT / DIRS[t] / "candidates"; d.mkdir(exist_ok=True)
    (d / f"{c}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1), encoding="utf-8")
    def count(x): return sum(count(q["children"]) if "children" in q else 1 for q in x)
    print(t, c, "shapes", sum(count(l["shapes"]) for l in layers))

if __name__ == "__main__":

    for a in sys.argv[1:]:
        t, _, c = a.partition(":")
        for q in ([c] if c else FUN[t]): write(t, q)
