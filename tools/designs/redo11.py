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
def rod_(n, a, b, r, c): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": 1, "blend": 0}
def sn_(a): return math.sin(math.radians(a))
def cs_(a): return math.cos(math.radians(a))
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
        def skin(n, c): return [grp("outer", s.low(.006, c, "block side shoulder nose tail")), grp("inner", s.low(-.014, c, "block side shoulder nose tail"), mode="sub")]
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

# ====================================================================== SKYSCRAPER
CN, CN_D, CN_L, GLS, GLS_D = "#d9d4c8", "#a9a497", "#ece8de", "#4d7ca6", "#39607f"
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, [round((x0+x1)/2, 4), round((y0+y1)/2, 4), round((z0+z1)/2, 4)], [round(x1-x0, 4), round(y1-y0, 4), round(z1-z0, 4)], c, **k)
@design("everyday/architecture/buildings/skyscraper", "c02")
def skyscraper():
    con, gls, dl, dr = [], [], [], []
    FH = .92
    def tier(n, cx, cz, w, d, y0, floors, nx, nz, corner=.26, cap=True, fh=FH):
        """A block of glass behind floor bands and slim mullions, standing on y0; returns its top."""
        h = floors*fh; y1 = y0+h; hw, hd = w/2, d/2
        gls.append(bx(n+"_glass", cx-hw+.09, cx+hw-.09, y0, y1, cz-hd+.09, cz+hd-.09, GLS))
        k = [grp("bands", [bx("band", -hw, hw, -.07, .07, -hd, hd, CN)], at=[cx, y0+h/2+fh/2 - .0, cz], repeat=lin(1, floors, 1, 0, fh, 0))]
        k[0]["at"] = [cx, round(y0+(floors+1)*fh/2, 4), cz]
        sx, sz = (w-corner)/nx, (d-corner)/nz
        if nx > 1: k.append(grp("mull_fb", [bx("m", -.04, .04, -h/2, h/2, hd-.12, hd+.035, CN_L, mirror="z")], at=[cx, y0+h/2, cz], repeat=lin(nx-1, 1, 1, sx, 0, 0)))
        if nz > 1: k.append(grp("mull_side", [bx("m", hw-.12, hw+.035, -h/2, h/2, -.04, .04, CN_L, mirror="x")], at=[cx, y0+h/2, cz], repeat=lin(1, 1, nz-1, 0, 0, sz)))
        k.append(grp("piers", [bx("p", hw-corner+.07, hw+.07, -h/2, h/2, hd-corner+.07, hd+.07, CN, mirror="xz", round=.08)], at=[cx, y0+h/2, cz]))
        if cap:
            k.append(grp("parapet", [bx("o", -hw-.13, hw+.13, 0, .34, -hd-.13, hd+.13, CN_L), bx("lip", -hw-.19, hw+.19, .28, .38, -hd-.19, hd+.19, CN),
                                     bx("i", -hw+.14, hw-.14, .14, .6, -hd+.14, hd-.14, CN_D, mode="sub")], at=[cx, y1-.02, cz]))
        con.extend(k)
        return y1+.12
    # ---- podium: two tall storeys of glass between broad piers
    PW, PD = 4.3, 3.75
    con.append(bx("step", -PW-.35, PW+.35, 0, .14, -PD-.35, PD+.35, CN_D))
    con.append(bx("plinth", -PW-.08, PW+.08, .1, .34, -PD-.08, PD+.08, CN_D))
    gls.append(bx("lobby", -PW+.2, PW-.2, .3, 2.85, -PD+.2, PD-.2, GLS_D))
    con.append(grp("piers_front", [bx("p", -.19, .19, .3, 2.75, -.22, .08, CN, round=.06)], at=[0, 0, PD], repeat=lin(6, 1, 1, (2*PW-.38)/5, 0, 0)))
    con.append(grp("piers_back", [bx("p", -.19, .19, .3, 2.75, -.08, .22, CN, round=.06)], at=[0, 0, -PD], repeat=lin(6, 1, 1, (2*PW-.38)/5, 0, 0)))
    con.append(grp("piers_side", [bx("p", -.22, .08, .3, 2.75, -.19, .19, CN, mirror="x", round=.06)], at=[0, 0, 0], repeat=lin(1, 1, 3, 0, 0, (2*PD-.38)/4)))
    con[-1]["children"][0]["at"] = [PW-.07, 1.525, 0]
    con.append(grp("thin_mull", [bx("m", -.035, .035, .3, 2.75, PD-.21, PD-.13, CN_L, mirror="z")], repeat=lin(10, 1, 1, (2*PW-.38)/10, 0, 0)))
    con.append(bx("transom", -PW+.1, PW-.1, 2.18, 2.28, -PD+.13, PD-.13, CN_L))
    con.append(bx("frieze", -PW, PW, 2.72, 3.12, -PD, PD, CN_L, round=.03))
    con.append(bx("frieze_line", -PW-.04, PW+.04, 2.82, 2.9, -PD-.04, PD+.04, CN_D))
    con.append(bx("cornice", -PW-.18, PW+.18, 3.1, 3.3, -PD-.18, PD+.18, CN, round=.1))
    con.append(grp("roofwall", [bx("o", -PW, PW, 3.28, 3.62, -PD, PD, CN_L), bx("i", -PW+.2, PW-.2, 3.34, 3.9, -PD+.2, PD-.2, CN_D, mode="sub")]))
    con.append(grp("vents", [bx("v", -.34, .34, 3.3, 3.62, -.26, .26, CN_D, round=.12), bx("slot", -.26, .26, 3.56, 3.7, -.03, .03, "#6e6a62", mode="sub")], at=[3.55, 0, -2.2], mirror="x"))
    # doorway
    DW, DH, fz = .92, 2.0, PD-.05
    hole = lambda c: bx("doorway", -DW-.03, DW+.03, .34, .34+DH+.04, PD-.5, PD+.5, c, mode="sub")
    con.append(hole(CN_D)); gls.append(hole(GLS_D))
    gls.append(bx("lobby_back", -DW-.05, DW+.05, .32, 2.45, PD-.62, PD-.46, "#2c4a63"))
    con.append(grp("door_case", [bx("jamb", DW+.01, DW+.17, .14, .34+DH+.14, PD-.3, PD+.14, CN_L, mirror="x", round=.1), bx("head", -DW-.17, DW+.17, .34+DH+.02, .34+DH+.2, PD-.3, PD+.14, CN_L, round=.1),
                                 bx("sill", -DW-.2, DW+.2, .12, .36, PD-.6, PD+.22, CN)]))
    con.append(grp("canopy", [bx("slab", -1.55, 1.55, 2.5, 2.66, PD-.1, PD+.72, CN, round=.14), bx("edge", -1.62, 1.62, 2.56, 2.62, PD-.1, PD+.79, CN_D)]))
    con.append(bx("steps1", -1.5, 1.5, 0, .24, PD+.2, PD+.6, CN_D))
    for sg, lay in ((1, dl), (-1, dr)):
        s = -sg      # door_left hinges at -x
        x0, x1 = sorted((s*.012, s*DW))
        lay.append(grp("leaf", [bx("pane", x0, x1, .37, .34+DH, fz-.045, fz+.005, GLS),
                                bx("stile_o", *sorted((s*(DW-.09), s*DW)), .37, .34+DH, fz-.06, fz+.035, "#263b4d"), bx("stile_i", *sorted((s*.012, s*.085)), .37, .34+DH, fz-.06, fz+.035, "#263b4d"),
                                bx("rail_b", x0, x1, .37, .53, fz-.06, fz+.035, "#263b4d"), bx("rail_t", x0, x1, .34+DH-.1, .34+DH, fz-.06, fz+.035, "#263b4d"),
                                rod_("pull", (s*.17, .95, fz+.09), (s*.17, 1.55, fz+.09), .028, CN_L), bx("foot1", *sorted((s*.145, s*.195)), 1.0, 1.05, fz, fz+.1, CN_L), bx("foot2", *sorted((s*.145, s*.195)), 1.45, 1.5, fz, fz+.1, CN_L)]))
    # ---- the tower: shaft, then setbacks; a raised central bay runs up every face
    y = 3.3
    a = tier("shaft", 0, 0, 5.3, 4.6, y, 8, 8, 7)
    tier("bay_f", 0, 2.5, 2.6, .7, y, 10, 4, 1, corner=.2)
    tier("bay_b", 0, -2.5, 2.6, .7, y, 10, 4, 1, corner=.2)
    tier("bay_l", 2.85, 0, .7, 2.3, y, 10, 1, 3, corner=.2)
    tier("bay_r", -2.85, 0, .7, 2.3, y, 10, 1, 3, corner=.2)
    b = tier("upper", 0, 0, 4.0, 3.5, a, 4, 6, 5)
    c = tier("top", 0, 0, 2.8, 2.5, b, 2, 4, 4)
    con.extend([bx("crown1", -1.05, 1.05, c-.1, c+.45, -.95, .95, CN_L, round=.04), bx("crown1_cap", -1.14, 1.14, c+.4, c+.52, -1.04, 1.04, CN),
                grp("crown_slots", [bx("s", -.06, .06, -.14, .14, .9, 1.1, "#6e6a62", mirror="z")], at=[0, c+.19, 0], mode="sub", repeat=lin(5, 1, 1, .34, 0, 0)),
                bx("crown2", -.68, .68, c+.5, c+.98, -.6, .6, CN_L, round=.04), bx("crown2_cap", -.76, .76, c+.94, c+1.06, -.68, .68, CN),
                lathe("cone", [0, c+1.3, 0], [[.46, -.26], [.3, -.02], [.17, .24], [.14, .3]], CN_D),
                cyl("mast", [0, c+2.25, 0], .11, 1.5, CN_D), cyl("collar1", [0, c+1.95, 0], .2, .09, CN_L, round=.3), cyl("collar2", [0, c+2.55, 0], .16, .08, CN_L, round=.3),
                cyl("needle", [0, c+3.45, 0], .07, 1.0, CN_L, round=.5), ball("tip", [0, c+3.0, 0], .24, "#c5473c")])
    parts = {"door_left": {"layers": ["Clear_glass_door_left"], "joint": "hinge", "pivot": [-DW, .34, fz], "axis": [0, 1, 0]},
             "door_right": {"layers": ["Clear_glass_door_right"], "joint": "hinge", "pivot": [DW, .34, fz], "axis": [0, 1, 0]}}
    tg = json.loads((ROOT / "everyday/architecture/buildings/skyscraper/meta.json").read_text(encoding="utf-8"))["tags"]
    tg["parts"] = parts
    about = "Mass: a podium, a glass shaft and two setbacks, a raised glass bay up each face, a stepped crown and a mast. Cut: doorway, hollow parapets, crown slots. Repeats: floor bands, mullions, podium piers. Added: entrance with canopy, step, two hinged glass doors, roof vents."
    return about, tg, [L("Concrete", con, .8), L("Clear_glass_windows", gls, .12), L("Clear_glass_door_left", dl, .1), L("Clear_glass_door_right", dr, .1)]

# ====================================================================== JAIL
BR, BR_D, MORTAR = "#a2584a", "#8c4a3f", "#c8b3a2"
ST, ST_L, ST_D = "#cfc7b6", "#e2dccd", "#a39a89"
IR, IR_L, DK = "#33373d", "#575d66", "#241e1d"
@design("everyday/architecture/buildings/jail", "c02")
def jail():
    stone, iron, gate = [], [], []
    X, Z, T, H = 4.45, 3.55, .42, 2.55          # outer half sizes, wall thickness, wall height
    BZ = -1.15                                   # front face of the cell block
    BH = 3.75
    def joints(n, axis, face, u0, u1, y0, y1, sign):
        """Brick courses cut into the face at coordinate `face` of the wall (axis "z": face looks along z)."""
        ch, bw = .25, .56; rows = int((y1-y0)/ch)
        def b(nm, u, y, su, sy):
            at = [u, y, face] if axis == "z" else [face, y, u]; sz = [su, sy, .05] if axis == "z" else [.05, sy, su]
            return box(nm, [round(q, 4) for q in at], [round(q, 4) for q in sz], MORTAR)
        def rep(nm, kid, cnt, step, ax):
            lin_ = lin(1, cnt, 1, 0, step, 0) if ax == "y" else (lin(cnt, 1, 1, step, 0, 0) if ax == "x" else lin(1, 1, cnt, 0, 0, step))
            return grp(nm, [kid], repeat=lin_)
        uax = "x" if axis == "z" else "z"
        um, ul = (u0+u1)/2, u1-u0
        kids = [rep("beds", b("bed", um, y0+rows*ch/2, ul, .028), rows-1, ch, "y")] if rows > 2 else []
        n_u = max(1, int(ul/bw)-1)
        for k, off in enumerate((-.14, .14)):
            r2 = (rows+1-k)//2
            yc = y0 + ch*(k+.5) + ch*(r2-1)
            row = rep("col", b("head", um+off, y0+ch*(k+.5)+ch*(r2-1), .028, ch), n_u, bw, uax)
            kids.append(rep(f"heads{k}", row, r2, 2*ch, "y"))
        return grp(n, kids, mode="sub")
    def wall(n, x0, x1, z0, z1, y1=H, faces=()):
        k = [bx("mass", x0, x1, 0, y1, z0, z1, BR)]
        for i, (axis, face, u0, u1) in enumerate(faces): k.append(joints(f"joints{i}", axis, face, u0, u1, .5, y1-.02, 1))
        stone.append(grp(n, k))
        stone.append(grp(n+"_base", [bx("plinth", x0-.07, x1+.07, 0, .5, z0-.07, z1+.07, ST_D, round=.03), bx("cap", x0-.1, x1+.1, .42, .52, z0-.1, z1+.1, ST)]))
    def coping(n, x0, x1, z0, z1, y=H):
        stone.append(bx(n, x0-.09, x1+.09, y-.02, y+.17, z0-.09, z1+.09, ST_L, round=.12))
    def spikes(n, x0, x1, z0, z1, y=H+.17):
        """A row of pointed bars with two rails along the longer side."""
        along_x = (x1-x0) > (z1-z0); L_ = (x1-x0) if along_x else (z1-z0); cnt = max(2, int(L_/.24))
        cx, cz = (x0+x1)/2, (z0+z1)/2
        bar = grp("bar", [cyl("shaft", [0, .23, 0], .028, .5, IR), lathe("tip", [0, .52, 0], [[.05, -.04], [.055, -.015], [.0, .11]], IR_L)])
        iron.append(grp(n, [grp("row", [bar], at=[cx, y-.02, cz], repeat=lin(cnt, 1, 1, L_/cnt, 0, 0) if along_x else lin(1, 1, cnt, 0, 0, L_/cnt))]))
        iron.append(bx(n+"_rail", x0 if along_x else cx-.022, x1 if along_x else cx+.022, y+.33, y+.38, cz-.022 if along_x else z0, cz+.022 if along_x else z1, IR))
    def window(axis, face, sign, u, y, w=.62, h=.78, depth=.3):
        """Barred window let into the wall whose face is at `face`, looking towards sign along `axis`."""
        def place(nm, du0, du1, y0, y1, d0, d1, c, **k):   # d: distance behind the face (negative: proud)
            a, b_ = sorted((face - sign*d0, face - sign*d1))
            return bx(nm, u+du0, u+du1, y0, y1, a, b_, c, **k) if axis == "z" else bx(nm, a, b_, y0, y1, u+du0, u+du1, c, **k)
        stone.append(place("hole", -w/2, w/2, y, y+h, -.2, depth, DK, mode="sub"))
        stone.append(place("sill", -w/2-.1, w/2+.1, y-.14, y+.0, -.11, .12, ST_L, round=.12))
        stone.append(place("lintel", -w/2-.1, w/2+.1, y+h, y+h+.17, -.05, .1, ST, round=.08))
        stone.append(place("key", -.07, .07, y+h-.01, y+h+.2, -.08, .1, ST_L, round=.08))
        for i in (-1, 0, 1):
            iron.append(place("bar", i*w/4-.028, i*w/4+.028, y-.04, y+h+.04, .08, .135, IR_L, round=.5))
        iron.append(place("cross", -w/2-.04, w/2+.04, y+h*.5-.025, y+h*.5+.025, .09, .125, IR_L, round=.3))
    # ---- cell block along the back
    stone.append(grp("block", [bx("mass", -X, X, 0, BH, -Z, BZ, BR),
                               joints("jf", "z", BZ, -X, X, .5, BH-.02, 1), joints("jb", "z", -Z, -X, X, .5, BH-.02, -1),
                               joints("jl", "x", -X, -Z, BZ, .5, BH-.02, -1), joints("jr", "x", X, -Z, BZ, .5, BH-.02, 1),
                               ]))
    stone.append(bx("block_plinth", -X-.07, X+.07, 0, .5, -Z-.07, BZ+.07, ST_D, round=.03))
    stone.append(bx("block_plinth_cap", -X-.1, X+.1, .42, .52, -Z-.1, BZ+.1, ST))
    stone.append(bx("block_band", -X-.06, X+.06, 2.02, 2.18, -Z-.06, BZ+.06, ST, round=.08))
    stone.append(grp("parapet", [bx("o", -X-.1, X+.1, BH-.04, BH+.3, -Z-.1, BZ+.1, ST_L, round=.04), bx("i", -X+.28, X-.28, BH+.08, BH+.6, -Z+.28, BZ-.28, ST_D, mode="sub")]))
    stone.append(grp("vents", [bx("stack", -.3, .3, BH, BH+.72, -2.7, -2.1, BR), bx("cap", -.38, .38, BH+.66, BH+.82, -2.78, -2.02, ST), bx("slot", -.18, .18, BH+.36, BH+.52, -2.9, -1.9, DK, mode="sub")], at=[2.3, 0, 0], mirror="x"))
    for u in (-3.35, -2.15, -.95, .25, 1.45, 2.65):
        window("z", BZ, 1, u, 2.55, .56, .7)
        if abs(u+.95) > .1: window("z", BZ, 1, u, .95, .56, .7)
    for u in (-3.2, -1.6, 0, 1.6, 3.2):
        for y in (.95, 2.55): window("z", -Z, -1, u, y)
    for sg in (-1, 1):
        for y in (.95, 2.55): window("x", sg*X, sg, -2.35, y)
    # yard door of the block
    stone.append(bx("door_frame", -1.55, -.35, 0, 1.92, BZ-.1, BZ+.09, ST, round=.05))
    stone.append(bx("door_recess", -1.38, -.52, .08, 1.74, BZ-.14, BZ+.3, DK, mode="sub"))
    iron.append(bx("cell_door", -1.42, -.48, .06, 1.78, BZ-.16, BZ-.1, IR_L, round=.05))
    iron.append(grp("straps", [bx("s", -1.42, -.48, -.04, .04, BZ-.13, BZ-.07, IR)], at=[0, .9, 0], repeat=lin(1, 3, 1, 0, .55, 0)))
    iron.append(ball("knob", [-.62, .95, BZ-.07], .09, IR))
    # ---- side walls and front wall
    TX0 = X-1.75                      # the watchtower takes the right front corner
    wall("left", -X, -X+T, BZ, Z, faces=(("x", -X, BZ, Z), ("x", -X+T, BZ, Z)))
    wall("right", X-T, X, BZ, Z-1.5, faces=(("x", X, BZ, Z-1.6), ("x", X-T, BZ, Z-1.6)))
    coping("cope_l", -X, -X+T, BZ, Z); coping("cope_r", X-T, X, BZ, Z-1.7)
    GX0, GX1, GH = -2.25, -.25, 2.35
    wall("front_a", -X, GX0, Z-T, Z, faces=(("z", Z, -X, GX0), ("z", Z-T, -X+T, GX0)))
    wall("front_b", GX1, TX0+.1, Z-T, Z, faces=(("z", Z, GX1, TX0), ("z", Z-T, GX1, TX0)))
    coping("cope_fa", -X, GX0-.1, Z-T, Z); coping("cope_fb", GX1+.1, TX0, Z-T, Z)
    spikes("spk_fa", -X+.1, GX0-.45, Z-T/2-.02, Z-T/2+.02); spikes("spk_fb", GX1+.45, TX0-.1, Z-T/2-.02, Z-T/2+.02)
    spikes("spk_l", -X+T/2-.02, -X+T/2+.02, BZ+.15, Z-.45); spikes("spk_r", X-T/2-.02, X-T/2+.02, BZ+.15, Z-1.85)
    for x in (GX0-.2, GX1+.2):
        stone.append(grp("gate_pier", [bx("shaft", -.27, .27, 0, 3.0, -.3, .3, BR), bx("base", -.34, .34, 0, .52, -.37, .37, ST_D, round=.04),
                                       grp("bands", [bx("b", -.3, .3, -.08, .08, -.33, .33, ST)], at=[0, 1.55, 0], repeat=lin(1, 3, 1, 0, .6, 0)),
                                       bx("cap", -.38, .38, 2.96, 3.16, -.41, .41, ST_L, round=.14), lathe("point", [0, 3.3, 0], [[.3, -.16], [.14, .0], [.0, .14]], ST)], at=[x, 0, Z-T/2]))
    # corner pier at the front left, buttresses
    stone.append(grp("corner", [bx("shaft", -.3, .3, 0, 2.86, -.3, .3, BR), bx("base", -.37, .37, 0, .52, -.37, .37, ST_D, round=.04), bx("cap", -.4, .4, 2.82, 3.02, -.4, .4, ST_L, round=.14),
                                lathe("point", [0, 3.16, 0], [[.32, -.16], [.15, .0], [.0, .14]], ST)], at=[-X+.21, 0, Z-.21]))
    butt = lambda n, at, ry: grp(n, [bx("body", -.2, .2, 0, 1.75, 0, .26, BR), bx("base", -.26, .26, 0, .5, 0, .33, ST_D, round=.04), bx("top", -.24, .24, 1.7, 2.12, -.02, .3, ST, round=.04),
                                     box("slope", [0, 2.12, .32], [.7, .5, .5], ST, rotate=[45, 0, 0], mode="sub")], at=at, rotate=[0, ry, 0])
    stone += [butt("b1", [-3.3, 0, Z-.03], 0), butt("b2", [1.15, 0, Z-.03], 0), butt("b3", [-X+.03, 0, 1.2], -90), butt("b4", [X-.03, 0, .5], 90)]
    # ---- the gate: stone threshold, arch bar, one leaf of real bars
    stone.append(bx("threshold", GX0, GX1, 0, .08, Z-.55, Z+.2, ST_D))
    iron.append(bx("head_bar", GX0-.05, GX1+.05, GH+.14, GH+.24, Z-T/2-.05, Z-T/2+.05, IR))
    iron.append(grp("head_spikes", [lathe("s", [0, 0, 0], [[.055, -.08], [.06, -.03], [.0, .17]], IR_L)], at=[(GX0+GX1)/2, GH+.31, Z-T/2], repeat=lin(9, 1, 1, .22, 0, 0)))
    gz = Z-T/2; a, b = GX0+.08, GX1-.08; cx = (a+b)/2
    gate += [grp("bars", [cyl("bar", [0, (GH+.14)/2+.02, 0], .032, GH-.06, IR)], at=[cx, 0, gz], repeat=lin(11, 1, 1, (b-a-.07)/10, 0, 0)),
             bx("stile_l", a-.04, a+.08, .1, GH+.08, gz-.055, gz+.055, IR, round=.15), bx("stile_r", b-.08, b+.04, .1, GH+.08, gz-.055, gz+.055, IR, round=.15),
             bx("rail_b", a, b, .16, .29, gz-.05, gz+.05, IR, round=.15), bx("rail_m", a, b, 1.1, 1.21, gz-.05, gz+.05, IR, round=.15), bx("rail_t", a, b, GH-.14, GH-.03, gz-.05, gz+.05, IR, round=.15),
             bx("lockplate", b-.36, b-.08, .96, 1.36, gz-.07, gz+.07, IR_L, round=.15), cyl("keyhole", [b-.22, 1.2, gz+.07], .035, .06, DK, axis="z"),
             bx("hinge1", a-.1, a+.2, .42, .52, gz-.075, gz+.075, IR_L, round=.2), bx("hinge2", a-.1, a+.2, 1.9, 2.0, gz-.075, gz+.075, IR_L, round=.2)]
    # ---- watchtower
    tx, tz, hw, TH = X-.87, Z-.87, .9, 5.05
    stone.append(grp("tower", [bx("mass", tx-hw, tx+hw, 0, TH, tz-hw, tz+hw, BR),
                               joints("jf", "z", tz+hw, tx-hw, tx+hw, .5, TH, 1), joints("jr", "x", tx+hw, tz-hw, tz+hw, .5, TH, 1),
                               joints("jl", "x", tx-hw, tz-hw, tz+hw, .5, TH, -1), joints("jb", "z", tz-hw, tx-hw, tx+hw, .5, TH, -1)]))
    stone += [bx("t_base", tx-hw-.09, tx+hw+.09, 0, .52, tz-hw-.09, tz+hw+.09, ST_D, round=.04),
              bx("t_band", tx-hw-.08, tx+hw+.08, 2.55, 2.73, tz-hw-.08, tz+hw+.08, ST, round=.08),
              grp("quoins", [bx("q", hw-.22, hw+.045, -.11, .11, hw-.22, hw+.045, ST_L, mirror="xz", round=.04)], at=[tx, 2.6, tz], repeat=lin(1, 9, 1, 0, .46, 0)),
              bx("corbel", tx-hw-.12, tx+hw+.12, TH-.12, TH+.02, tz-hw-.12, tz+hw+.12, ST, round=.06),
              bx("deck", tx-hw-.3, tx+hw+.3, TH, TH+.18, tz-hw-.3, tz+hw+.3, ST_L, round=.08),
              bx("cab", tx-.68, tx+.68, TH+.16, TH+.62, tz-.68, tz+.68, BR),
              grp("posts", [bx("p", .52, .7, TH+.6, TH+1.4, .52, .7, ST, mirror="xz", round=.1), bx("mid", -.05, .05, TH+.6, TH+1.4, .57, .67, ST, mirror="z"), bx("mid2", .57, .67, TH+.6, TH+1.4, -.05, .05, ST, mirror="x")], at=[tx, 0, tz]),
              bx("plate", tx-.76, tx+.76, TH+1.36, TH+1.52, tz-.76, tz+.76, ST_D, round=.06),
              box("eave", [tx, TH+1.56, tz], [2.2, .12, 2.2], "#6c737d", round=.1),
              box("roof", [tx, TH+1.94, tz], [2.12, .68, 2.12], "#7c848f", cone=.86),
              box("hip_line", [tx, TH+1.9, tz], [3.2, .04, .05], "#5b626c", rotate=[0, 45, 0], mode="seam", blend=.0),
              ball("finial", [tx, TH+2.34, tz], .2, ST_L), cyl("finial_pin", [tx, TH+2.5, tz], .035, .25, ST_D, round=.5)]
    for x0 in (-.55, .55):
        pass
    window("z", tz+hw, 1, tx, 3.55, .46, .7); window("x", tx+hw, 1, tz, 3.55, .46, .7)
    window("z", tz+hw, 1, tx, 1.2, .46, .66); window("x", tx+hw, 1, tz, 1.2, .46, .66)
    R = .98
    rail = lambda n, y: grp(n, [bx("x", -R-.02, R+.02, y-.025, y+.025, R-.025, R+.025, IR, mirror="z"), bx("z", R-.025, R+.025, y-.025, y+.025, -R-.02, R+.02, IR, mirror="x")], at=[tx, 0, tz])
    iron += [rail("rail_top", TH+.72), rail("rail_mid", TH+.45),
             grp("balusters_fb", [bx("b", -.025, .025, TH+.16, TH+.72, R-.025, R+.025, IR, mirror="z")], at=[tx, 0, tz], repeat=lin(7, 1, 1, 2*R/6, 0, 0)),
             grp("balusters_side", [bx("b", R-.025, R+.025, TH+.16, TH+.72, -.025, .025, IR, mirror="x")], at=[tx, 0, tz], repeat=lin(1, 1, 5, 0, 0, 2*R/6))]
    tg = json.loads((ROOT / "everyday/architecture/buildings/jail/meta.json").read_text(encoding="utf-8"))["tags"]
    tg["parts"] = {"gate": {"layers": ["Iron_gate"], "joint": "hinge", "pivot": [round(a-.04, 3), 1.2, round(gz, 3)], "axis": [0, 1, 0]}}
    about = "Mass: a walled yard of brick on a stone plinth, a two-storey cell block at the back, a square watchtower at the front corner. Cut: brick courses, barred window recesses, the yard door. Added: coping with pointed bars, gate piers, buttresses, a gate of real bars on hinges, a railed gallery with a hipped roof."
    return about, tg, [L("Stone", stone, .85), L("Iron", iron, .45, .7), L("Iron_gate", gate, .45, .7)]

# ====================================================================== TOILET
PO, PO_D, PL_W, PL_S, CH = "#f1f1ee", "#c9ccca", "#e9eae7", "#c4c8c8", "#c6ccd2"
def spl_(n, pts, c, bl=0, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": bl, **k}
def ell(n, at, x, z, h, c, **k): return {"name": n, "brush": "cylinder", "at": list(at), "size": [x, h, z], "color": c, "round": k.pop("round", 0), "blend": k.pop("blend", 0), **k}
@design("everyday/props/household/toilet", "c02")
def toilet():
    BZ = .125                              # middle of the bowl (z)
    body = [
        # one flowing casting: foot, waist, bowl, rim, the shelf the tank stands on
        ell("foot", [0, .032, .04], .27, .40, .064, PO, round=.3),
        ell("waist", [0, .15, .055], .205, .285, .24, PO, round=.55, blend=.05),
        grp("bowl", [ball("egg", [0, .40, BZ], [.37, .40, .47], PO), box("top", [0, .60, BZ], [.6, .41, .7], PO, mode="sub")], blend=.055),
        ell("collar", [0, .385, BZ], .385, .485, .045, PO, round=.55, blend=.012),
        box("shelf", [0, .34, -.14], [.30, .12, .25], PO, round=.3, blend=.045),
        box("neck", [0, .22, -.09], [.17, .26, .18], PO, round=.5, blend=.05),
        # trapway: the S of the drain pipe stands out of both sides
        spl_("trap", [(.076, .295, .085, .036), (.090, .265, -.035, .040), (.096, .185, -.085, .042), (.096, .10, -.035, .040), (.092, .082, .045, .036), (.078, .052, .085, .03)], PO, .022, mirror="x"),
        ball("bolt_cap", [.133, .066, -.005], [.042, .038, .042], PO, mirror="x"),
        ell("bolt_washer", [.130, .060, -.005], .055, .055, .012, PO_D, round=.3, mirror="x"),
        # the hollow
        ball("basin", [0, .405, BZ+.012], [.285, .30, .385], PO_D, mode="sub", blend=.018),
        ball("well", [0, .28, BZ-.02], [.15, .14, .18], PO_D, mode="sub", blend=.03),
        ell("water_line", [0, .295, BZ+.01], .2, .26, .006, PO_D, mode="seam", blend=.004),
    ]
    body = [q for q in body if q]
    tank = [grp("tank", [box("shell", [0, .585, -.205], [.43, .37, .175], PO, round=.16),
                         box("taper_l", [-.245, .42, -.205], [.06, .34, .3], PO, rotate=[0, 0, 6], mode="sub"), box("taper_r", [.245, .42, -.205], [.06, .34, .3], PO, rotate=[0, 0, -6], mode="sub")]),
            box("gasket", [0, .406, -.19], [.24, .026, .13], PO_D, round=.4),
            box("tank_lid", [0, .793, -.205], [.462, .052, .205], PO, round=.28),
            box("lid_lip", [0, .771, -.205], [.444, .016, .188], PO_D, round=.3),
            box("front_line", [0, .405, -.2], [.6, .008, .4], PO_D, mode="seam", blend=.0) ]
    lever = [cyl("rosette", [.214, .715, -.165], .028, .014, CH, axis="x", round=.35), cyl("stem", [.226, .715, -.165], .011, .025, CH, axis="x"),
             {"name": "handle", "brush": "cylinder", "from": [.238, .716, -.17], "to": [.238, .695, -.095], "radius": .0105, "color": CH, "round": 1, "blend": 0},
             ball("tip", [.238, .695, -.095], [.024, .026, .034], CH),
             cyl("pin_l", [-.085, .438, -.062], .012, .05, CH, axis="x", round=.4), cyl("pin_r", [.085, .438, -.062], .012, .05, CH, axis="x", round=.4),
             cyl("supply_nut", [-.17, .405, -.21], .022, .03, CH, round=.2)]
    seat = [grp("ring", [ell("outer", [0, .428, BZ+.008], .372, .47, .03, PL_W, round=.6), ell("hole", [0, .428, BZ+.022], .245, .325, .2, PL_W, mode="sub"),
                         box("flat_back", [0, .43, -.155], [.5, .1, .1], PL_W, mode="sub")]),
            ell("bumper", [.12, .411, BZ+.14], .03, .03, .012, PL_S, mirror="x"), ell("bumper_b", [.13, .411, BZ-.06], .03, .03, .012, PL_S, mirror="x"),
            box("lug", [.085, .437, -.048], [.04, .024, .05], PL_W, round=.4, mirror="x"),
            cyl("knuckle", [.05, .44, -.062], .015, .03, PL_W, axis="x", round=.3, mirror="x")]
    # the lid stands open, leaning back a little against the tank
    lid = [grp("lid", [
                       grp("disc", [ell("plate", [0, 0, 0], .372, .455, .022, PL_W, round=.7)], at=[0, .232, 0], rotate=[90, 0, 0]),
                       grp("raise", [ell("rim_o", [0, 0, 0], .318, .40, .014, PL_W, round=.6), ell("rim_i", [0, 0, 0], .286, .368, .2, PL_W, mode="sub")], at=[0, .232, .010], rotate=[90, 0, 0]),
                       box("lug", [0, .006, -.004], [.075, .05, .02], PL_W, round=.4),
                       ell("stop", [.09, .375, -.012], .03, .016, .03, PL_S, mirror="x")], at=[0, .438, -.062], rotate=[-4.5, 0, 0])]
    tg = json.loads((ROOT / "everyday/props/household/toilet/meta.json").read_text(encoding="utf-8"))["tags"]
    tg["parts"] = {"seat": {"layers": ["Plastic_seat"], "joint": "hinge", "pivot": [0, .438, -.062], "axis": [1, 0, 0]},
                   "lid": {"layers": ["Plastic_lid"], "joint": "hinge", "pivot": [0, .438, -.062], "axis": [1, 0, 0]}}
    tg["sockets"] = {"bowl": {"for": "water", "at": [0, .295, .13], "size": .18}}
    about = "Mass: one porcelain casting of foot, waist, egg bowl and shelf, with the tank above. Cut: the hollow basin and well, seams under tank and lid. Added: trapway relief, bolt caps, tank lid with lip, chrome flush lever, seat ring with bumpers and hinge knuckles, the open lid with a raised border."
    return about, tg, [L("Porcelain", body+tank, .15), L("Plastic_seat", seat, .3), L("Plastic_lid", lid, .3), L("Steel_chrome", lever, .2, .8)]

# ====================================================================== MAILBOX
MB, MB_L, MB_D, RED_, RED_D, WD1, WD2, WD3, STL, STL_D = "#2f63a8", "#4a7fc4", "#1e4272", "#cc2f26", "#8f1f19", "#a9764a", "#96673f", "#6d4a2c", "#c5cbd1", "#6d747c"
@design("everyday/props/garden/mailbox", "c02")
def mailbox():
    Y0, W, YS = .985, .135, 1.135            # floor, half width, where the dome springs
    Zb, Zf = -.27, .265
    def profile(n, z0, z1, grow, c, y_grow=None):
        g = grow; L_ = z1-z0; zc = (z0+z1)/2
        yg = g if y_grow is None else y_grow
        return grp(n, [box("sides", [0, (Y0-yg+YS)/2, zc], [2*(W+g), YS-Y0+yg, L_], c, round=.0),
                       cyl("dome", [0, YS, zc], W+g, L_, c, axis="z")])
    st = [profile("shell", Zb, Zf, 0, MB),
          profile("rib_back", Zb-.006, Zb+.035, .009, MB_L), profile("rib_front", Zf-.04, Zf+.004, .009, MB_L), profile("rib_mid", -.022, .004, .005, MB_L),
          box("floor_lip", [0, Y0+.01, -.002], [2*W+.02, .022, Zf-Zb+.012], MB_D, round=.3),
          profile("mouth", Zf-.05, Zf+.05, -.02, "#14243d", -.02) | {"mode": "sub"},
          grp("back_panel", [profile("o", Zb-.02, Zb+.05, -.035, MB_D, -.035)], mode="seam", blend=.008),
          grp("side_panel", [box("p", [0, 1.08, -.145], [.5, .085, .18], MB_D, round=.25)], mode="seam", blend=.007),
          grp("rivets", [ball("r", [W+.004, Y0+.033, 0], [.017, .017, .017], STL, mirror="x")], repeat=lin(1, 1, 7, 0, 0, .074)),
          cyl("flag_boss", [W+.008, 1.105, -.05], .032, .02, STL, axis="x", round=.3), cyl("catch_pin", [0, YS+W-.014, Zf+.012], .014, .05, STL, axis="y", round=.4),
          box("catch_tab", [0, YS+W+.004, Zf-.02], [.03, .014, .07], STL, round=.3)]
    door = [profile("plate", Zf+.004, Zf+.026, -.006, MB),
            grp("rim", [profile("o", Zf+.02, Zf+.038, -.006, MB_L), profile("i", Zf, Zf+.1, -.034, MB_L) | {"mode": "sub"}]),
            grp("field", [profile("o", Zf+.022, Zf+.033, -.052, MB_L, -.052)]),
            box("plate_blank", [0, 1.095, Zf+.038], [.15, .055, .012], MB_D, round=.25),
            cyl("knob_stem", [0, 1.222, Zf+.032], .011, .035, STL, axis="z"), ball("knob", [0, 1.222, Zf+.058], [.036, .036, .03], STL),
            box("latch", [0, 1.248, Zf+.028], [.034, .04, .014], STL, round=.35),
            cyl("knuckle", [.07, Y0+.006, Zf+.022], .013, .05, STL_D, axis="x", round=.3, mirror="x"), box("leaf", [.07, Y0+.028, Zf+.028], [.05, .04, .01], STL_D, round=.3, mirror="x")]
    fx = W+.027
    flag = [cyl("hub", [fx, 1.105, -.05], .022, .018, RED_D, axis="x", round=.3), cyl("screw", [fx+.012, 1.105, -.05], .009, .01, STL, axis="x", round=.4),
            box("arm", [fx, 1.255, -.05], [.014, .31, .034], RED_, round=.3),
            grp("cloth", [box("plate", [fx, 1.365, -.125], [.014, .092, .155], RED_, round=.15),
                          box("notch", [fx, 1.365, -.212], [.06, .05, .05], RED_, rotate=[45, 0, 0], mode="sub")]),
            box("rib", [fx+.007, 1.365, -.12], [.006, .012, .11], RED_D, round=.3)]
    PZ = -.08
    wood = [grp("post", [box("shaft", [0, .47, PZ], [.115, .94, .115], WD1, round=.06),
                         box("g1", [.0575, .42, PZ+.02], [.012, .55, .008], WD3, mode="sub"), box("g2", [-.02, .55, PZ+.0575], [.008, .46, .012], WD3, mode="sub"),
                         box("g3", [.028, .28, PZ+.0575], [.007, .28, .012], WD3, mode="sub"), box("g4", [-.0575, .3, PZ-.015], [.012, .4, .008], WD3, mode="sub"),
                         box("g5", [.015, .62, PZ-.0575], [.008, .4, .012], WD3, mode="sub"),
                         box("chip", [.0575, .0, PZ+.0575], [.03, .12, .03], WD3, mode="sub", rotate=[0, 45, 0])]),
            box("arm", [0, .958, .015], [.12, .06, .47], WD2, round=.1), box("arm_grain", [0, .958, .25], [.07, .012, .02], WD3, mode="sub"),
            {"name": "brace", "brush": "cube", "at": [0, .835, .058], "size": [.07, .07, .29], "color": WD2, "round": .08, "blend": 0, "rotate": [-45, 0, 0]},
            box("cleat_l", [.078, .92, .03], [.028, .045, .39], WD3, round=.2, mirror="x")]
    nails = [ball("n1", [.063, .895, PZ], [.018, .024, .024], STL, mirror="x"), ball("n2", [.063, .835, PZ], [.018, .024, .024], STL, mirror="x"),
             cyl("n3", [.096, .922, .15], .012, .012, STL, axis="x", round=.4, mirror="x"), cyl("n4", [.096, .922, -.11], .012, .012, STL, axis="x", round=.4, mirror="x"),
             ball("n5", [0, .745, PZ+.06], [.024, .024, .018], STL)]
    tg = json.loads((ROOT / "everyday/props/garden/mailbox/meta.json").read_text(encoding="utf-8"))["tags"]
    tg["layers"]["Steel"] = {"material": "steel", "hollow": True, "finish": ["painted"]}
    tg["layers"]["Steel_nails"] = {"material": "steel"}
    tg["parts"] = {"door": {"layers": ["Steel_door"], "joint": "hinge", "pivot": [0, round(Y0+.006, 3), round(Zf+.022, 3)], "axis": [1, 0, 0]},
                   "flag": {"layers": ["Steel_flag"], "joint": "hinge", "pivot": [round(fx, 3), 1.105, -.05], "axis": [1, 0, 0]}}
    about = "Mass: a domed tin box on a squared wooden post with a bearer and a diagonal brace. Cut: the mouth behind the flap, stamped panels, wood splits. Repeats: rivets. Added: pressed end ribs, hinged front flap with rim, knob and latch, the red flag on its pivot, nails."
    return about, tg, [L("Lumber", wood, .85), L("Steel", st, .35, .5), L("Steel_door", door, .35, .5), L("Steel_flag", flag, .4, .4), L("Steel_nails", nails, .3, .7)]

# ====================================================================== TELEVISION
TK, TK_L, TK_D, SC, SC_L, SC_M = "#353a42", "#646c77", "#1d2026", "#16222e", "#4a6074", "#263748"
@design("everyday/props/tech/television", "c02")
def television():
    y0, H, W, fz = .098, .712, 1.228, .012              # bottom of the panel, height, width, front face
    cy = y0+H/2
    sw, sb, st = W-.040, y0+.040, y0+H-.020            # screen opening
    sy, sh = (sb+st)/2, st-sb
    pl = [grp("panel", [box("shell", [0, cy, fz-.022], [W, H, .044], TK, round=.06),
                        box("opening", [0, sy, fz], [sw, sh, .022], TK_D, mode="sub"),
                        box("part_line", [0, cy, fz-.02], [W+.1, H+.1, .004], TK_D, mode="seam", blend=.003)]),
          box("chin_lip", [0, y0+.012, fz-.002], [W-.02, .014, .008], TK_L, round=.5),
          box("led_window", [0, y0+.0225, fz], [.05, .012, .006], "#c9dbe8", round=.4),
          # back: a swelling over the electronics, vent slots, a socket bay
          grp("bulge", [box("b", [0, y0+.27, -.05], [.90, .40, .056], TK, round=.3),
                        grp("vents", [box("v", [0, 0, -.078], [.23, .011, .026], TK_D, round=.3)], at=[-.24, y0+.36, 0], mode="sub", repeat=lin(1, 8, 1, 0, .022, 0)),
                        grp("vents2", [box("v", [0, 0, -.078], [.23, .011, .026], TK_D, round=.3)], at=[.24, y0+.36, 0], mode="sub", repeat=lin(1, 8, 1, 0, .022, 0)),
                        box("bay", [.27, y0+.17, -.08], [.20, .12, .03], TK_D, mode="sub", round=.1),
                        grp("ports", [box("port", [0, 0, -.064], [.022, .046, .006], TK_L, round=.2)], at=[.27, y0+.17, 0], repeat=lin(4, 1, 1, .042, 0, 0))]),
          grp("mount", [cyl("screw", [0, 0, -.0765], .016, .008, TK_L, axis="z", round=.3)], at=[0, y0+.27, 0], repeat=lin(2, 2, 1, .2, .2, 0)),
          box("speaker_slot", [0, y0+.001, -.02], [.6, .012, .012], TK_D, mode="sub", round=.4),
          # stand: a plate foot and a leaning neck
          {"name": "neck", "brush": "cube", "at": [0, .083, -.052], "size": [.12, .165, .026], "color": TK_L, "round": .2, "blend": 0, "rotate": [12, 0, 0]},
          box("neck_plate", [0, y0+.085, -.044], [.19, .10, .02], TK, round=.25),
          grp("foot", [box("plate", [0, .014, -.045], [.56, .022, .25], TK, round=.45), box("top", [0, .028, -.045], [.30, .012, .15], TK_L, round=.6),
                       box("pad", [.23, .005, .05], [.05, .01, .03], TK_D, round=.3, mirror="x"), box("pad_b", [.23, .005, -.14], [.05, .01, .03], TK_D, round=.3, mirror="x")])]
    pl = [p for p in pl if p]
    gz = fz-.0085
    def sheen(n, x, w, c):
        return grp(n, [box("face", [0, sy, gz+.0015], [sw-.004, sh-.004, .0035], c), box("band", [x, sy, gz], [w, 1.4, .05], c, rotate=[0, 0, -38], mode="intersect")])
    glass = [box("pane", [0, sy, gz-.001], [sw, sh, .007], SC), sheen("sheen_a", -.30, .17, SC_M), sheen("sheen_b", -.14, .05, SC_M), sheen("glint", -.40, .02, SC_L)]
    tg = json.loads((ROOT / "everyday/props/tech/television/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a thin panel on a central foot. Cut: the screen opening, side parting line, vent slots and socket bay at the back, a speaker slot below. Added: glass with a diagonal sheen, chin lip and standby light, back swelling, mount screws, leaning neck and plate foot with pads."
    return about, tg, [L("Plastic", pl, .4), L("Clear_glass_screen", glass, .08)]

# ====================================================================== CROWN (designed ten times life size)
AU, AU_L, AU_D, RB, RB_L, SP, VV, VV_D = "#e3b23c", "#f6d377", "#a87a1f", "#c31f3c", "#ee6076", "#2b56c4", "#7a1d46", "#55112f"
@design("everyday/props/decor/crown", "c02")
def crown():
    from sdfkit import almond
    R = .93
    gold, ruby, saph, cap = [], [], [], []
    def around(n, ang, kids, **k): return grp(n, kids, rotate=[0, ang, 0], **k)       # kids face +z at radius R
    def tor(n, y, ro, ri, h, c, rd=.8): return grp(n, [cyl("o", [0, y, 0], ro, h, c, round=rd), cyl("i", [0, y, 0], ri, h+.2, c, mode="sub")])
    gold += [tor("band", .23, R, R-.09, .40, AU, .05), tor("rim_low", .065, R+.045, R-.11, .11, AU_L), tor("rim_low2", .155, R+.015, R-.09, .035, AU_D),
             tor("rim_top", .405, R+.045, R-.11, .09, AU_L), tor("rim_top2", .325, R+.015, R-.09, .035, AU_D)]
    for i in range(8):
        a = i*45
        stone = ruby if i % 2 == 0 else saph; c = RB if i % 2 == 0 else SP
        if i % 2 == 0:      # oval stone in a collar
            gold.append(around(f"bez{i}", a, [grp("s", [cyl("o", [0, 0, 0], .13, .07, AU_L, axis="z", round=.4), cyl("i", [0, 0, .04], .095, .07, AU_D, axis="z", mode="sub")], at=[0, .24, R+.0])]))
            stone.append(around(f"gem{i}", a, [ball("g", [0, .24, R+.02], [.19, .165, .11], c), ball("glint", [-.035, .265, R+.066], [.04, .03, .03], RB_L)]))
        else:               # lozenge
            gold.append(around(f"bez{i}", a, [box("o", [0, .24, R], [.17, .17, .06], AU_L, rotate=[0, 0, 45], round=.15), box("i", [0, .24, R+.035], [.115, .115, .06], AU_D, rotate=[0, 0, 45], mode="sub")]))
            stone.append(around(f"gem{i}", a, [box("g", [0, .24, R+.012], [.108, .108, .07], c, rotate=[0, 0, 45], round=.35)]))
        gold.append(around(f"studs{i}", a+22.5, [ball("s", [0, .24, R+.01], [.085, .085, .06], AU_L), ball("u", [0, .325, R+.015], [.04, .04, .04], AU_L)]))
    def pattee(n, y, z, s, depth=.075):
        return grp(n, [box("sq", [0, 0, 0], [s, s, depth], AU, round=.12),
                       *[cyl(f"bite{j}", [x*s*.57, yy*s*.57, 0], s*.34, depth+.1, AU_D, axis="z", mode="sub") for j, (x, yy) in enumerate(((.88, .88), (-.88, .88), (.88, -.88), (-.88, -.88)))],
                       cyl("boss", [0, 0, depth*.4], s*.13, depth*.6, AU_L, axis="z", round=.6)], at=[0, y, z])
    for i in range(4):
        a = i*90
        # crosses (under the arches) and lilies between them
        gold.append(around(f"cross{i}", a, [box("foot", [0, .47, R-.02], [.15, .1, .09], AU, round=.3), pattee("p", .66, R-.01, .38), ball("pearl_top", [0, .885, R-.01], [.085, .085, .085], AU_L)]))
        ruby.append(around(f"cross_gem{i}", a, [ball("g", [0, .66, R+.038], [.085, .085, .075], RB)])) if i % 2 == 0 else saph.append(around(f"cross_gem{i}", a, [ball("g", [0, .66, R+.038], [.085, .085, .075], SP)]))
        gold.append(around(f"lily{i}", a+45, [grp("fl", [almond("mid", [0, .66, 0], .095, .24, .075, AU_L, round=.12),
                                                     grp("sl", [almond("p", [0, 0, 0], .06, .17, .07, AU, round=.12)], at=[-.13, .585, 0], rotate=[0, 0, 42]),
                                                     grp("sr", [almond("p", [0, 0, 0], .06, .17, .07, AU, round=.12)], at=[.13, .585, 0], rotate=[0, 0, -42]),
                                                     ball("curl_l", [-.215, .65, 0], [.085, .085, .07], AU_L), ball("curl_r", [.215, .65, 0], [.085, .085, .07], AU_L),
                                                     box("tie", [0, .505, .0], [.22, .065, .11], AU_L, round=.5), box("stem", [0, .455, 0], [.1, .1, .085], AU, round=.3)], at=[0, 0, R-.02])]))
        # an arch from each cross to the middle, dipping under the orb, with a row of beads
        path = [(R-.01, .86), (R+.075, 1.10), (R-.03, 1.33), (.66, 1.48), (.36, 1.49), (.06, 1.37)]
        gold.append(around(f"arch{i}", a, [spl_("rail_l", [(-.062, y, z, .045) for z, y in path], AU), spl_("rail_r", [(.062, y, z, .045) for z, y in path], AU),
                            spl_("web", [(0, y-.012, z-.006, .042) for z, y in path], AU_D)]))
        dense = []
        for (z0, y0), (z1, y1) in zip(path, path[1:]):
            m = max(1, round(math.hypot(z1-z0, y1-y0)/.125))
            dense += [(z0+(z1-z0)*j/m, y0+(y1-y0)*j/m) for j in range(m)]
        gold.append(around(f"beads{i}", a, [ball(f"b{j}", [0, y+.045, z+.012], [.085, .085, .085], AU_L) for j, (z, y) in enumerate(dense[1:-1])]))
    # orb and cross
    gold += [cyl("neck", [0, 1.40, 0], .13, .12, AU, round=.3), ball("orb", [0, 1.59, 0], [.34, .33, .34], AU),
             tor("orb_band", 1.59, .185, .14, .055, AU_L),
             grp("hoop", [ball("o", [0, 1.59, 0], [.06, .37, .37], AU_L), box("cut", [0, 1.40, 0], [.2, .38, .5], AU_L, mode="sub")]),
             cyl("cross_stem", [0, 1.79, 0], .045, .1, AU_L, round=.3), pattee("top_cross", 1.93, 0, .27, .075)]
    ruby.append(ball("orb_gem", [0, 1.59, .17], [.08, .08, .06], RB))
    # the velvet cap: four puffs, open underneath
    puffs = [ball("dome", [0, .42, 0], [1.66, 1.66, 1.66], VV, blend=0)]
    for i in range(4):
        x, z = math.sin(math.radians(45+90*i)), math.cos(math.radians(45+90*i))
        puffs.append(ball(f"puff{i}", [round(x*.30, 3), .80, round(z*.30, 3)], [1.04, .94, 1.04], VV, blend=.06))
    puffs += [box("crease_a", [0, 1.45, 0], [.07, .42, 2.2], VV_D, mode="sub", blend=.14), box("crease_b", [0, 1.45, 0], [2.2, .42, .07], VV_D, mode="sub", blend=.14),
              box("floor", [0, -.29, 0], [3, 1.3, 3], VV_D, mode="sub"), ball("hollow", [0, .30, 0], [1.46, 1.55, 1.46], VV_D, mode="sub")]
    cap = puffs
    def small(n, k): return grp(n, k, size=.1)
    tg = json.loads((ROOT / "everyday/props/decor/crown/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a gold circlet with rolled rims round a puffed velvet cap, hollow below. Repeats: eight set stones, four crosses and four lilies, four beaded arches meeting under an orb with a plain cross. Cut: stone collars, the cross shapes, creases of the cap."
    return about, tg, [L("Gold", [small("gold", gold)], .28, .95), L("Ruby", [small("rubies", ruby)], .08), L("Sapphire", [small("sapphires", saph)], .08), L("Velvet_cap", [small("velvet", cap)], .95)]

# ====================================================================== BRIEFCASE
LE, LE_L, LE_D, TH, BS, BS_L, BS_D = "#6a331f", "#7d3f27", "#4a2214", "#d2a873", "#c9a04a", "#e8c97a", "#8a6a2a"
@design("everyday/props/containers/briefcase", "c02")
def briefcase():
    le, br = [], []
    W, H, D = .445, .305, .112           # body
    zf = D/2                             # front face of the body
    def body(g, n="core", c=LE): return box(n, [0, H/2, 0], [W+2*g, H+2*g, D+2*g], c, round=.14)
    le.append(body(0))
    # gusset sides: sunk panel with a centre fold, piping round front and back
    le.append(grp("gusset_cut", [box("g", [W/2, H/2+.004, 0], [.016, H-.05, D-.03], LE_D, round=.3, mirror="x")], mode="sub"))
    le.append(box("gusset_fold", [W/2-.008, H/2-.01, 0], [.008, H-.09, .008], LE_L, round=.9, mirror="x"))
    for z in (zf-.009, -zf+.009):
        le += [cyl("pipe_bottom", [0, .006, z], .0062, W-.04, LE_D, axis="x", round=.8),
               cyl("pipe_side", [W/2-.004, H/2, z], .0062, H-.05, LE_D, round=.8, mirror="x")]
    le.append(box("bottom_line", [0, .02, 0], [W+.05, .003, D+.05], LE_D, mode="seam", blend=.003))
    # flap: over the top and down two thirds of the front, with a rolled edge and square-cut rounded corners
    FB, FW = .115, W+.012                 # bottom of the flap, its width
    def flap_shape(n, g, c, z0, z1):
        r = .035; h = H+.012-FB; zc, zd = (z0+z1)/2, z1-z0
        return grp(n, [box("a", [0, FB+r+(h-r)/2+g/2, zc], [FW+2*g, h-r+g, zd], c, round=.04),
                       box("b", [0, FB+r/2, zc], [FW-2*r, r+2*g, zd], c, round=.0),
                       cyl("corner", [FW/2-r, FB+r, zc], r+g, zd, c, axis="z", mirror="x")])
    le += [flap_shape("flap", 0, LE_L, zf-.004, zf+.012),
           box("flap_top", [0, H+.004, 0], [FW, .022, D+.014], LE_L, round=.5),
           box("flap_back", [0, H-.03, -zf-.002], [FW, .07, .012], LE_L, round=.3),
           cyl("hem", [0, FB+.004, zf+.009], .0062, FW-.07, LE_D, axis="x", round=.8),
           cyl("hem_side", [FW/2-.003, (FB+.035+H)/2, zf+.009], .0058, H-FB-.045, LE_D, round=.8, mirror="x")]
    # stitches: short raised threads
    zs = zf+.012
    def row(n, at, size, cnt, step, ax):
        return grp(n, [box("st", [0, 0, 0], size, TH, round=.4)], at=at, repeat=lin(cnt, 1, 1, step, 0, 0) if ax == "x" else lin(1, cnt, 1, 0, step, 0))
    le += [row("st_flap", [0, FB+.019, zs], [.009, .0028, .0024], 22, .0176, "x"),
           row("st_flap_top", [0, H-.012, zs], [.009, .0028, .0024], 22, .0176, "x"),
           row("st_side_r", [FW/2-.018, (FB+H)/2+.01, zs], [.0028, .009, .0024], 9, .0176, "y"),
           row("st_side_l", [-FW/2+.018, (FB+H)/2+.01, zs], [.0028, .009, .0024], 9, .0176, "y"),
           row("st_low", [0, .022, zf+.0006], [.009, .0028, .0024], 19, .0176, "x"),
           row("st_back", [0, .024, -zf-.0006], [.009, .0028, .0024], 22, .0176, "x"),
           row("st_back_top", [0, H-.075, -zf-.0085], [.009, .0028, .0024], 22, .0176, "x")]
    # corner patches at the foot, front and back
    for sg in (-1, 1):
        cx = sg*(W/2+.004)
        le.append(grp(f"patch{sg}", [body(.0035, "skin", LE_D), cyl("round", [cx, -.004, 0], .072, .3, LE_D, axis="z", mode="intersect")]))
        le.append(grp(f"patch_line{sg}", [cyl("o", [cx, -.004, 0], .061, .3, TH, axis="z")], mode="seam", blend=.0016))
    # straps: down over the flap to a buckle on the body
    for x in (-.118, .118):
        le.append(grp("strap", [box("upper", [0, (H+.014+FB)/2, zs+.002], [.032, H+.014-FB, .008], LE_D, round=.3),
                                box("over", [0, H+.015, 0], [.032, .008, D+.03], LE_D, round=.3),
                                box("behind", [0, H-.04, -zf-.009], [.032, .12, .008], LE_D, round=.3),
                                box("lower", [0, .085, zf+.006], [.032, .09, .008], LE_D, round=.3),
                                box("tongue", [0, .036, zf+.0065], [.0226, .0226, .007], LE_D, rotate=[0, 0, 45], round=.2),
                                box("tab", [0, .215, zs+.006], [.052, .034, .008], LE, round=.5),
                                box("keeper", [0, .078, zf+.0105], [.042, .014, .012], LE, round=.35),
                                grp("holes", [cyl("h", [0, 0, zf+.01], .0032, .012, TH, axis="z")], at=[0, .05, 0], repeat=lin(1, 2, 1, 0, .014, 0))], at=[x, 0, 0]))
        br.append(grp("buckle", [grp("frame", [box("o", [0, .108, zf+.0145], [.054, .044, .009], BS, round=.35), box("i", [0, .108, zf+.0145], [.034, .025, .03], BS_D, round=.2, mode="sub")]),
                                 box("bar", [0, .108, zf+.0135], [.048, .006, .006], BS_D, round=.6), box("prong", [0, .1155, zf+.019], [.006, .027, .006], BS_L, round=.5),
                                 ball("rivet", [-.016, .215, zs+.0105], [.010, .010, .006], BS_L), ball("rivet2", [.016, .215, zs+.0105], [.010, .010, .006], BS_L)], at=[x, 0, 0]))
    # handle: a padded grip on two rings set in leather tabs
    le.append(spl_("grip", [(-.078, H+.045, 0, .011), (-.062, H+.078, 0, .0145), (-.025, H+.092, 0, .0165), (.025, H+.092, 0, .0165), (.062, H+.078, 0, .0145), (.078, H+.045, 0, .011)], LE))
    le.append(spl_("grip_cord", [(-.058, H+.092, 0, .01), (-.025, H+.106, 0, .01), (.025, H+.106, 0, .01), (.058, H+.092, 0, .01)], LE_L))
    le.append(box("foot_tab", [.082, H+.019, 0], [.038, .014, .05], LE_D, round=.35, mirror="x"))
    for sg in (-1, 1):
        br += [grp("ring", [cyl("o", [sg*.081, H+.042, 0], .022, .009, BS, axis="x", round=.3), cyl("i", [sg*.081, H+.042, 0], .013, .05, BS_D, axis="x", mode="sub")]),
               box("eye", [sg*.082, H+.022, 0], [.016, .016, .022], BS_D, round=.3),
               cyl("collar", [sg*.077, H+.048, 0], .0125, .012, BS_L, axis="y", round=.3),
               ball("tab_rivet", [sg*.095, H+.026, .012], [.009, .006, .009], BS_L), ball("tab_rivet2", [sg*.095, H+.026, -.012], [.009, .006, .009], BS_L)]
    br.append(grp("feet", [ball("f", [W/2-.035, .004, D/2-.026], [.02, .012, .02], BS_D, mirror="xz")]))
    tg = json.loads((ROOT / "everyday/props/containers/briefcase/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a soft leather box with gusset sides. Cut: sunk gussets, a foot seam, patch stitch lines. Repeats: stitches. Added: a flap with a rolled edge, two straps with brass buckles, keepers and rivets, a padded handle on brass rings, corner patches."
    return about, tg, [L("Leather", le, .55), L("Brass", br, .28, .9)]

# ====================================================================== PEDAL BIN
SV, SV_L, SV_D, BK, BK_L = "#c3c8cd", "#e0e4e8", "#8d949c", "#2b2e33", "#4a4f56"
def tube_(n, y0, y1, ro, ri, c, rd=0, x=0, z=0):
    return grp(n, [cyl("o", [x, (y0+y1)/2, z], ro, y1-y0, c, round=rd), cyl("i", [x, (y0+y1)/2, z], ri, y1-y0+.3, c, mode="sub")])
@design("everyday/props/furniture/trash_can", "c02")
def trash_can():
    R = .215; TOP = .655
    pl = [  # the shell, open at the top, on its floor
        tube_("shell", .05, TOP, R, R-.009, SV), cyl("floor", [0, .058, 0], R-.004, .02, SV_D),
        # plinth ring with a shadow groove and a recess where the pedal sits
        grp("base", [tube_("skirt", .0, .058, R+.008, R-.03, BK, .12), tube_("bead", .052, .07, R+.004, R-.008, BK_L, .5),
                     box("pedal_bay", [0, .02, R], [.13, .06, .09], BK, mode="sub", round=.15)]),
        tube_("top_band", TOP-.03, TOP+.002, R+.004, R-.011, SV_L, .35), tube_("seat_lip", TOP-.002, TOP+.014, R-.014, R-.024, BK_L, .4),
        # the removable bucket inside
        tube_("bucket", .085, TOP-.012, R-.022, R-.031, BK_L), cyl("bucket_floor", [0, .092, 0], R-.026, .016, BK_L), tube_("bucket_lip", TOP-.03, TOP-.012, R-.007, R-.031, BK, .3),
        cyl("bucket_stand", [0, .072, 0], .12, .03, BK),
        box("back_seam", [0, .35, -R], [.004, .54, .03], SV_D, mode="seam", blend=.004),
        # pedal: a ribbed tread on two arms from the plinth
        box("arm", [.038, .025, R+.005], [.016, .016, .085], BK_L, round=.3, mirror="x"),
        cyl("axle", [0, .025, R-.02], .011, .12, BK_L, axis="x", round=.3),
        grp("tread", [box("plate", [0, .032, R+.052], [.115, .022, .07], BK_L, round=.4), box("cap", [0, .044, R+.054], [.098, .01, .055], SV, round=.4),
                      grp("ribs", [box("rib", [0, .051, R+.054], [.082, .007, .006], SV_D, round=.5)], repeat=lin(1, 1, 4, 0, 0, .012))]),
        # hinge housing at the back
        box("hinge_block", [0, TOP-.035, -R-.006], [.11, .07, .032], BK, round=.3),
        cyl("lift_rod", [0, .35, -R-.008], .007, .58, BK_L, round=.3), box("rod_clip", [0, .2, -R-.003], [.03, .024, .02], BK, round=.3),
        box("rod_clip2", [0, .45, -R-.003], [.03, .024, .02], BK, round=.3)]
    y = TOP+.014
    lid = [tube_("skirt", y, y+.052, R+.006, R-.02, SV, .12), lathe("top", [0, y+.052, 0], [[R+.004, -.012], [R+.004, .0], [R-.012, .012], [R-.035, .017], [.12, .026], [0, .031]], SV_L),
           tube_("lid_gasket", y-.004, y+.012, R-.006, R-.022, BK, .3),
           tube_("top_groove", y+.0615, y+.085, R-.05, R-.056, SV_D) | {"mode": "sub"},
           tube_("rim_groove", y+.014, y+.019, R+.03, R+.0035, SV_D) | {"mode": "sub"},
           box("tongue", [0, y+.022, -R-.008], [.08, .036, .03], BK_L, round=.3),
           cyl("knuckle", [0, y+.012, -R-.022], .014, .1, BK_L, axis="x", round=.25)]
    tg = json.loads((ROOT / "everyday/props/furniture/trash_can/meta.json").read_text(encoding="utf-8"))["tags"]
    tg["parts"] = {"lid": {"layers": ["Plastic_lid"], "joint": "hinge", "pivot": [0, round(y+.012, 3), round(-R-.022, 3)], "axis": [1, 0, 0]}}
    about = "Mass: a round hollow shell on a dark plinth ring with an inner bucket. Cut: the pedal bay, a back seam, lid grooves. Added: top band and seat lip, a ribbed pedal on arms and axle, the lift rod up the back, a domed lid with gasket on a hinge."
    return about, tg, [L("Plastic", pl, .32), L("Plastic_lid", lid, .28)]

# ====================================================================== BROOM
BW, BW_D, BW_L, STR, STR_D, STR_L, TW, TW_L = "#b57b45", "#8a5a30", "#d29a60", "#d9b56a", "#b8914a", "#ecd08e", "#a63d2b", "#e8d2a0"
@design("everyday/props/household/broom", "c02")
def broom():
    import random
    rnd = random.Random(7)
    wood = [  # one turned stick
        cyl("shaft", [0, .9, 0], .0158, 1.02, BW, round=.1),
        lathe("swell", [0, .47, 0], [[.0158, -.055], [.019, -.02], [.0195, .02], [.0158, .055]], BW),
        lathe("knob", [0, 1.425, 0], [[.0145, -.035], [.02, -.022], [.0225, .0], [.019, .018], [.0, .027]], BW_L),
        cyl("bead_a", [0, 1.362, 0], .0188, .011, BW_D, round=.8), cyl("bead_b", [0, 1.345, 0], .0188, .011, BW_D, round=.8),
        cyl("cord_hole", [0, 1.421, 0], .0075, .08, BW_D, axis="z", mode="sub"),
        box("grain", [.0158, .88, .002], [.004, .5, .003], BW_D, mode="sub"), box("grain2", [-.004, 1.08, .0158], [.003, .3, .004], BW_D, mode="sub")]
    top = .345
    def half_w(y): return .052 + (.172-.052)*min(1, max(0, (top-y)/(top-.02)))**.85
    def half_d(y): return .034 - .006*(top-y)/top
    straw = []
    # solid heart of the head so nothing shows through, then the bundles lying on it, front and back
    heart = [box("h", [0, .185, 0], [.36, .31, .038], STR_D, round=.05)]
    ang = math.degrees(math.atan2(.172-.052, top-.02))
    for sg in (-1, 1):
        heart.append(box(f"cut{sg}", [sg*(.107+.2*cs_(ang)), .18+.2*sn_(ang)*1.0, 0], [.4, .8, .2], STR_D, rotate=[0, 0, round(sg*ang, 2)], mode="sub"))
    straw.append(grp("heart", heart))
    for k, (z, cnt, col, r) in enumerate(((.022, 15, STR, .0125), (-.022, 15, STR, .0125), (.012, 14, STR_L, .012), (-.012, 14, STR_D, .012))):
        for i in range(cnt):
            u = -1 + 2*i/(cnt-1)
            yb = round(.008 + rnd.random()*.035 + .012*u*u, 4)
            xb = u*(.172-.008) + rnd.uniform(-.004, .004)
            zz = z*(1.0 if abs(z) > .02 else 1.55)
            c = col if rnd.random() > .3 else (STR_D if col == STR else STR)
            straw.append(rod_(f"s{k}_{i}", (round(xb, 4), yb, round(zz*.8, 4)), (round(u*.043, 4), top-.01, round(zz*.95, 4)), r, c) | {"round": .15})
    # two rows of stitching pressed round the flat head
    for n, y in (("stitch_hi", .258), ("stitch_lo", .198)):
        w, d = half_w(y)+.007, .039
        straw.append(grp(n, [box("band", [0, y, 0], [2*w, .017, 2*d], TW, round=.45)]))
        straw.append(grp(n+"_thread", [box("th", [0, 0, 0], [.0065, .03, .0065], TW_L, rotate=[0, 0, 28], round=.5)], at=[0, y, d-.0005], repeat=lin(int(w/.0125), 1, 1, .025, 0, 0)))
        straw.append(grp(n+"_thread_b", [box("th", [0, 0, 0], [.0065, .03, .0065], TW_L, rotate=[0, 0, -28], round=.5)], at=[0, y, -d+.0005], repeat=lin(int(w/.0125), 1, 1, .025, 0, 0)))
    # the neck: straw gathered round the stick and whipped with cord
    straw.append({"name": "neck", "brush": "cylinder", "at": [0, .365, 0], "size": [.094, .08, .064], "color": STR, "round": .35, "blend": 0})
    for i, y in enumerate((.338, .355, .372, .389)):
        straw.append({"name": f"wrap{i}", "brush": "cylinder", "at": [0, y, 0], "size": [round(.112-.011*i, 4), .0135, round(.078-.007*i, 4)], "color": TW if i in (0, 3) else TW_L, "round": .7, "blend": 0})
    straw.append(lathe("collar", [0, .43, 0], [[.036, -.035], [.032, -.01], [.022, .025], [.0175, .04]], STR))
    straw.append(grp("collar_grooves", [box("g", [0, 0, .034], [.006, .075, .012], STR_D)], at=[0, .43, 0], mode="sub", repeat=rad(10, 0)))
    straw.append(cyl("collar_tie", [0, .456, 0], .0235, .013, TW, round=.7))
    tg = json.loads((ROOT / "everyday/props/household/broom/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a turned stick and a flat flaring head of straw. Repeats: bundles in four ranks over a heart, stitches. Cut: cord hole, grain, grooves in the collar. Added: two sewn rows, whipped neck, knob with two beads."
    return about, tg, [L("Wood", wood, .55), L("Straw_bristles", straw, .9)]

# ====================================================================== MILK CARTON
CW, CW_D, CB, CB_L, CAP, CAP_D = "#f2efe6", "#d8d3c6", "#3f86c4", "#a9d0ea", "#2a68b0", "#1d4c84"
@design("food/props/food/milk_carton", "c02")
def milk_carton():
    W, H = .094, .178                       # side and height of the walls
    h = W/2; RZ = .230                      # height of the ridge
    rise = RZ-H
    pa = math.degrees(math.atan2(rise, h))  # pitch of the gable faces from the level
    def walls(c, g=0, y0=0): return box("walls", [0, (y0+H)/2, 0], [W+2*g, H-y0, W+2*g], c, round=.035)
    # gable: slopes to front and back; the sides are pressed in as triangles that meet the ridge
    big = .13; ln = math.hypot(h, rise)
    def plane_(n, p, nr, c, off=0, mode="sub"):
        """A big box lying beyond (sub) or behind (intersect) the plane through p with normal nr (in one of the x-y or y-z planes)."""
        l = math.sqrt(sum(v*v for v in nr)); nx, ny, nz = [v/l for v in nr]
        d = off + (big/2 if mode == "sub" else -big/2)
        rot = [round(math.degrees(math.atan2(nz, ny)), 3), 0, 0] if abs(nx) < 1e-9 else [0, 0, round(math.degrees(math.atan2(-nx, ny)), 3)]
        return box(n, [round(p[0]+nx*d, 5), round(p[1]+ny*d, 5), round(p[2]+nz*d, 5)], [big, big, big], c, rotate=rot, mode=mode)
    def gable(c):
        return grp("gable", [box("block", [0, H+rise/2-.001, 0], [W, rise+.002, W], c),
                             plane_("front", (0, H+rise/2, h/2), (0, h, rise), c), plane_("back", (0, H+rise/2, -h/2), (0, h, -rise), c)])
    card = [walls(CW), gable(CW)]
    for sg in (-1, 1):
        card.append(grp(f"inset{sg}", [plane_("tilt", (sg*h, H, 0), (sg*rise, .013, 0), CW_D, mode="sub") | {"mode": "add"},
                                       plane_("keep_f", (0, H+rise/2, h/2), (0, h, rise), CW_D, -.0045, "intersect"), plane_("keep_b", (0, H+rise/2, -h/2), (0, h, -rise), CW_D, -.0045, "intersect"),
                                       box("keep_low", [0, H+.2-.0005, 0], [.5, .4, .5], CW_D, mode="intersect"), box("keep_side", [sg*.04, H+.05, 0], [.06, .2, .2], CW_D, mode="intersect")], mode="sub"))
    # fold creases: the eaves line, the folded triangles on the gable ends, the glued side seam
    def crease(n, a, b, w=.0016, c=CW_D, mode="seam"):
        return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": w, "color": c, "round": 1, "blend": .0016, "mode": mode}
    for sg in (-1, 1):
        x = sg*h
        card += [crease(f"tri_l{sg}", (x, H, h), (x, H+rise*.86, 0)), crease(f"tri_r{sg}", (x, H, -h), (x, H+rise*.86, 0)), crease(f"mid{sg}", (x, H+rise*.86, 0), (x, RZ, 0))]
    card += [crease(f"eave_{i}", (-h, H, z), (h, H, z)) for i, z in enumerate((h, -h))]
    card += [crease("eave_l", (-h, H, -h), (-h, H, h)), crease("eave_r", (h, H, -h), (h, H, h)),
             box("glue_seam", [-h, H/2, -h+.014], [.008, H+.03, .0014], CW_D, mode="seam", blend=.0012),
             box("foot_fold", [0, .006, 0], [W+.02, .0012, W+.02], CW_D, mode="seam", blend=.0012)]
    # the sealed ridge: a thin fin along x, notched where it was pressed
    card += [box("fin", [0, RZ+.007, 0], [W+.0005, .019, .0075], CW, round=.12),
             box("fin_line", [0, RZ+.005, 0], [W+.01, .0012, .02], CW_D, mode="seam", blend=.0012),
             grp("crimps", [box("c", [0, 0, .0042], [.0026, .008, .0028], CW_D, round=.3, mirror="z")], at=[0, RZ+.012, 0], mode="sub", repeat=lin(11, 1, 1, .0078, 0, 0))]
    # blue wave with a real step: a skin of card round the foot, its top a wave on every side
    def wave(n, c, grow, level, amp, shift):
        k = [walls(c, grow)]
        cuts = [box("above", [0, level+amp+.15, 0], [.3, .3, .3], c, mode="sub")]
        # a crest and a trough on each face, rounded by two cylinders lying across the carton
        cuts += [cyl("trough_z", [-.022+shift, level+amp+.026-.004, 0], .037, .3, c, axis="z", mode="sub"),
                 cyl("trough_x", [0, level+amp+.026-.004, -.022-shift], .037, .3, c, axis="x", mode="sub")]
        k += cuts
        k.append(box("inner", [0, H/2, 0], [W-.004, H, W-.004], c, mode="sub"))
        return grp(n, k)
    card += [wave("light_band", CB_L, .0007, .060, .006, .002), wave("blue_band", CB, .0014, .050, .006, -.002)]
    # the spout on the front slope, and its screw cap
    ca = math.degrees(math.atan2(rise, h))
    slope_up = (0, math.cos(math.radians(90-ca)), math.sin(math.radians(90-ca)))
    ln = math.hypot(rise, h); ny, nz = h/ln, rise/ln
    base = (0, H+rise*.48, h*(1-.48))
    def along(d): return [0, round(base[1]+ny*d, 5), round(base[2]+nz*d, 5)]
    tilt = round(math.degrees(math.atan2(nz, ny)), 3)
    card.append({"name": "spout", "brush": "cylinder", "at": along(.003), "size": [.033, .009, .033], "color": CW, "round": .2, "blend": 0, "rotate": [tilt, 0, 0]})
    cap = [grp("cap", [cyl("flange", [0, .0, 0], .0205, .004, CAP_D, round=.4), cyl("body", [0, .009, 0], .0178, .016, CAP, round=.22),
                       grp("ridges", [box("r", [0, .009, 0], [.0016, .0125, .0028], CAP_D, round=.3)], repeat=rad(22, .0178)),
                       cyl("top_ring_o", [0, .0172, 0], .0125, .002, CAP_D, round=.5), cyl("top_dish", [0, .018, 0], .0105, .003, CAP, round=.3)], at=along(.0095), rotate=[tilt, 0, 0])]
    tg = json.loads((ROOT / "food/props/food/milk_carton/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a square card column under a gable. Cut: folded side triangles, creases, the glued seam, crimps in the sealed ridge. Added: a raised blue wave with a second lighter step above it, the spout and a ribbed screw cap."
    return about, tg, [L("Cardboard", card, .7), L("Plastic_cap", cap, .35)]

# ====================================================================== CHOCOLATE BAR
CH, CH_L, CH_D, FO, FO_L, FO_D, KR, KR_L, KR_D = "#6e3b23", "#84492d", "#482313", "#cfd5dc", "#eef2f6", "#99a2ad", "#c8a272", "#d8b788", "#a58052"
def seg_(n, a, b, th, hi, c, **k):
    """A thin plate from a to b in plan (x, z), as a box turned about y."""
    dx, dz = b[0]-a[0], b[1]-a[1]
    return box(n, [round((a[0]+b[0])/2, 5), k.pop("y"), round((a[1]+b[1])/2, 5)], [round(math.hypot(dx, dz), 5), hi, th], c, rotate=[0, round(math.degrees(math.atan2(-dz, dx)), 3), 0], **k)
@design("food/props/food/chocolate_bar", "c02")
def chocolate_bar():
    import random
    rnd = random.Random(5)
    px, pz = .0292, .0292
    z_far = -.096
    ch = [box("base", [0, .0062, (z_far+.052)/2], [.0895, .0104, .052-z_far], CH, round=.06)]
    for i in range(3):
        for j in range(5):
            x, z = (i-1)*px, z_far+.0031+j*pz+px/2-.001
            ch.append(grp(f"sq{i}{j}", [box("body", [0, .0137, 0], [.0274, .0078, .0274], CH, cone=.3, round=.08),
                                        box("face", [0, .0176, 0], [.0172, .0016, .0172], CH_L, round=.2)], at=[round(x, 5), 0, round(z, 5)]))
    # the bite: a great round mouthful out of the far corner, with the scallops of the teeth
    bx_, bz_, R_ = .051, z_far-.008, .036
    ch.append(cyl("bite", [bx_, .012, bz_], R_, .05, CH_L, mode="sub"))
    for k, a in enumerate(range(92, 189, 19)):
        ch.append(cyl(f"tooth{k}", [round(bx_+(R_-.001)*cs_(a), 5), .012, round(bz_+(R_-.001)*sn_(a), 5)], .0068, .05, CH_L, mode="sub"))
    # ---- foil: one crumpled cuff round the bar, its edge torn in points, two curls peeled out
    def bite_(n, x, z, s, turn=45): return box(n, [x, .02, z], [s, .06, s], FO_D, rotate=[0, turn, 0], mode="sub")
    cuff = [box("sheet", [0, .0118, .02], [.098, .0232, .056], FO, round=.14)]
    for k in range(20):                                   # facets: shallow tilted planes shaved off the top
        x, z = -.045+.09*((k*7) % 20)/19+rnd.uniform(-.004, .004), -.004+.032*((k*3) % 7)/6
        cuff.append(box(f"facet{k}", [round(x, 4), round(.0285+rnd.uniform(-.0012, .0006), 4), round(z, 4)], [.022, .012, .022], FO_L if k % 3 == 0 else (FO_D if k % 3 == 1 else FO),
                        rotate=[rnd.randint(-17, 17), rnd.randint(0, 89), rnd.randint(-17, 17)], mode="sub"))
    for k, (x, z, q, t) in enumerate(((-.043, -.008, .02, 40), (-.027, -.007, .014, 52), (-.013, -.009, .024, 45), (.004, -.007, .012, 38), (.018, -.008, .021, 50), (.034, -.007, .013, 45), (.047, -.008, .022, 35))):
        cuff.append(bite_(f"tear{k}", x, z, q, t))
    for k in range(10):
        x, z = rnd.uniform(-.042, .042), rnd.uniform(-.002, .024)
        cuff.append(box(f"crease{k}", [round(x, 4), .022, round(z, 4)], [round(rnd.uniform(.016, .034), 4), .01, .0008], FO_D, rotate=[0, rnd.randint(-75, 75), 0], mode="seam", blend=.0008))
    fo = [box("sheet", [0, .0011, .022], [.097, .0022, .098], FO, round=.1), grp("cuff", cuff)]
    def wing(n, sg, z, ln, segs, teeth):
        """A peeled side of the foil: flat facets folded one after another, the last with a torn edge of points."""
        out, x, y = [], sg*.0455, .0185
        for i, (run, ang, c) in enumerate(segs):
            ex, ey = x+sg*run*cs_(ang), y+run*sn_(ang)
            k = [box("leaf", [0, 0, 0], [run+.0022, .0022, ln-.004*i], c, round=.2),
                 box("fold", [0, 0, 0], [.0008, .008, ln*1.3], FO_D, rotate=[0, 28*(-1)**i, 0], mode="seam", blend=.0007)]
            if i == len(segs)-1:
                k += [box(f"t{j}", [sg*(run/2+.001), 0, dz], [q, .03, q], FO_D, rotate=[0, 45, 0], mode="sub") for j, (dz, q) in enumerate(teeth)]
            out.append(grp(f"{n}{i}", k, at=[round((x+ex)/2, 5), round((y+ey)/2, 5), z], rotate=[0, 0, round(sg*ang, 2)]))
            x, y = ex, ey
        return out
    fo += wing("wing_l", -1, .008, .044, ((.011, 18, FO_L), (.01, 48, FO), (.008, 22, FO_L)), ((-.016, .011), (-.003, .008), (.01, .012), (.019, .006)))
    fo += wing("wing_r", 1, .012, .032, ((.009, 30, FO), (.008, 62, FO_L)), ((-.01, .01), (.003, .007), (.013, .008)))
    # ---- paper wrapper: a sleeve over the near end, its end folded like an envelope
    W_, T_, z0, z1 = .1015, .0285, .025, .101
    pa = [grp("sleeve", [box("body", [0, T_/2, (z0+z1)/2], [W_, T_, z1-z0], KR, round=.12),
                         box("mouth", [0, T_/2+.0004, z0], [W_-.004, T_-.0045, .03], KR_D, mode="sub", round=.12),
                         box("dip", [0, T_, z0-.004], [.03, .03, .03], KR_D, rotate=[0, 45, 0], mode="sub")])]
    pa.append(box("lip", [0, T_-.0012, z0+.017], [.06, .0018, .004], KR_L, round=.5))
    # end flap folded up over the top, pointed
    pa.append(grp("end_flap", [box("tri", [0, T_+.0001, z1], [.068, .0022, .068], KR_L, rotate=[0, 45, 0], round=.03),
                               box("clip", [0, T_, z1-.05], [W_-.008, .02, .1], KR_L, mode="intersect")]))
    top = T_
    pa += [seg_(f"fold{sg}", (sg*.048, z1-.001), (sg*.002, z1-.047), .0009, .004, KR_D, y=top, mode="seam", blend=.0009) for sg in (-1, 1)]
    pa += [seg_(f"mouth_fold{sg}", (sg*.048, z0+.002), (sg*.022, z0+.026), .0009, .004, KR_D, y=top, mode="seam", blend=.0008) for sg in (-1, 1)]
    pa += [box("side_crease", [0, T_*.5, z1-.008], [W_+.02, .0009, .0009], KR_D, mode="seam", blend=.0008),
           box("end_crease", [0, T_*.55, z1], [W_-.012, .0009, .008], KR_D, mode="seam", blend=.0009)]
    tg = json.loads((ROOT / "food/props/food/chocolate_bar/meta.json").read_text(encoding="utf-8"))["tags"]
    about = "Mass: a slab of bevelled squares, a foil bed and a paper sleeve. Cut: a bite with tooth scallops, the jagged tear and crumpled creases of the foil, the open mouth and folds of the paper. Added: raised square faces, peeled foil wings, rolled torn edge, a pointed end flap."
    return about, tg, [L("Chocolate", ch, .45), L("Aluminium", fo, .22, .9), L("Paper", pa, .85)]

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
