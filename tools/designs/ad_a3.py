"""Art Deco large architecture, batch ad_a3. Usage: python tools/designs/ad_a3.py [name ...]   one candidate per type, rewritten only when changed."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, ball, grp, lin, rad, lathe
from ro_p1 import turned as lathed, torus
from ad_p1 import poly, frustum, rod, disc, zring, M
from ad_p4 import bar, slab, LIME, LIME_D, GRANITE, GRAN_D, BRZ, BRZ_D, ABRASS, ABRASS_D, TERRA, TERRA_D
from ad_a1 import four
from ad_a2 import done, cut, seam, r5
from classical_kit import arch_ring

D, MARK = {}, " (ad_a3)"
GL, GL_D = "#8fa9b0", "#5d747c"
COP, COP_D = "#7fa08c", "#5d7a69"
BROWN, BROWN_D = "#9a7254", "#705139"
STEEL_, STEEL_D = "#8d7a60", "#6b5c48"
CREAM, CANV = "#e6dcc3", "#a8603f"
TANK, STEP = "#b0906c", "#77787a"
LIMEH = M("limestone", "carved", hollow=True)
EXTRA = {"Copper": (M("copper", "polished", condition=["tarnished"], hollow=True), .45, .7), "Steel": (M("steel", "painted", hollow=True), .5, .6),
         "Lamp": (M("lamp", hollow=True), .3, 0), "Wood": (M("lumber", "varnished", hollow=True), .6, 0)}


def design(path):
    def reg(f):
        D[path.split("/")[-1]] = (path, f); return f
    return reg


def made(about, is_, aka, layers, mount="ground", mats=None, **k):
    """layers: (name, shapes); limestone walls of rooms are passed hollow through mats."""
    return done(about, is_, aka, [(n, s) for n, s in layers], mount=mount, mats={**{n: EXTRA[n.split("_")[0]] for n, _ in layers if n.split("_")[0] in EXTRA}, **(mats or {})}, **k)


HOLLOW = {"Limestone": (LIMEH, .85, 0)}


def poly_pts(n, a):
    """Corners of a regular n-gon of apothem a in (x, z), counterclockwise there; a flat faces +z."""
    R = a/math.cos(math.pi/n)
    return [(R*math.sin(2*math.pi*(i+.5)/n), R*math.cos(2*math.pi*(i+.5)/n)) for i in range(n)][::-1]


def prism(n, pts, y0, y1, c, **k):
    """Upright convex prism over (x, z) corners (counterclockwise)."""
    return grp(n, [poly("p", pts, -y1, -y0, c)], rotate=[90, 0, 0], **k)


def shell(n, pts_o, pts_i, y0, y1, c, **k):
    return grp(n, [prism("o", pts_o, y0, y1, c), prism("i", pts_i, y0-.1, y1+.1, c, mode="sub")], **k)


def face(n, a, b, kids, **k):
    """Group on the edge a->b of such an outline: local x along it, local +z outward, origin at its middle."""
    dx, dz = b[0]-a[0], b[1]-a[1]
    return grp(n, kids(math.hypot(dx, dz)), at=r5([(a[0]+b[0])/2, 0, (a[1]+b[1])/2]), rotate=[0, round(math.degrees(math.atan2(dz, -dx)), 3), 0], **k)


def frame(n, x0, x1, y0, y1, t, z0, z1, c, **k):
    return grp(n, [slab("o", x1-x0, y0, y1, z0, z1, c, x=(x0+x1)/2), slab("i", x1-x0-2*t, y0+t, y1-t, z0-.1, z1+.1, c, x=(x0+x1)/2, mode="sub")], **k)


def bars(n, w, y0, y1, nx, ny, t, z0, z1, c, **k):
    """nx upright and ny level glazing bars inside a window w wide."""
    out = []
    if nx: out.append(box("v", r5([0, (y0+y1)/2, (z0+z1)/2]), r5([t, y1-y0, z1-z0]), c, repeat=lin(nx, sx=round(w/(nx+1), 5))))
    if ny: out.append(box("h", r5([0, (y0+y1)/2, (z0+z1)/2]), r5([w, t, z1-z0]), c, repeat=lin(ny=ny, sy=round((y1-y0)/(ny+1), 5))))
    return grp(n, out, **k)


def round_arch(n, x, y0, ys, hw, z0, z1, c, **k):
    """Upright opening with a half round head springing at ys (usable as a cutter with mode sub)."""
    return grp(n, [slab("s", 2*hw, y0, ys+.01, z0, z1, c, x=x), disc("h", r5([x, ys, (z0+z1)/2]), hw, z1-z0, c)], **k)


# ================================================================ facade and windows
@design("architecture/walls/facade_factory_bay")
def facade():
    H, gr, li, te, st, gl = 12.7, [], [], [], [], []
    li.append(grp("piers", [slab("shaft", .3, .6, 12.1, -.24, .34, LIME, x=2.35), slab("rib", .12, .6, 11.9, .3, .4, LIME, x=2.34),
                            slab("cap", .38, 11.9, 12.12, -.26, .42, LIME, x=2.31), slab("foot", .34, .6, 1.0, -.25, .38, LIME, x=2.33)], mirror="x"))
    li += [slab("par", 5, 12.1, 12.5, -.22, .24, LIME), slab("coping", 5, 12.48, H, -.28, .34, LIME), slab("base", 5, .55, .8, -.22, .24, LIME)]
    for i in range(3):
        y = .8+3.8*i
        li += [slab(f"sill{i}", 4.42, y-.02, y+.14, -.18, .3, LIME), slab(f"head{i}", 4.42, y+2.6, y+2.8, -.2, .26, LIME)]
        te.append(grp(f"spandrel{i}", [slab("panel", 4.42, y+2.79, y+3.8, -.17, .1, TERRA),
                                       frame("edge", -2.1, 2.1, y+2.92, y+3.67, .09, .05, .17, TERRA),
                                       grp("flutes", [box("r", [0, y+3.295, .1], [.11, .5, .1], TERRA, round=.4)], repeat=lin(15, sx=.26))]))
        gl.append(slab(f"glass{i}", 4.42, y+.1, y+2.62, -.07, -.03, GL_D))
        st.append(grp(f"win{i}", [frame("f", -2.2, 2.2, y+.12, y+2.62, .09, -.12, .08, STEEL_D),
                                  bars("panes", 4.4, y+.14, y+2.6, 11, 4, .045, -.06, .02, STEEL_D),
                                  box("mullion", [0, y+1.37, -.02], [.11, 2.5, .15], STEEL_D, repeat=lin(2, sx=1.47))]))
    gr.append(slab("plinth", 5, 0, .57, -.3, .36, GRANITE))
    gr.append(box("joint", [0, .28, 0], [.012, .7, .8], GRAN_D, mode="seam", blend=.012, repeat=lin(3, sx=1.25)))
    sk = {"left": {"joins": "wall", "at": [-2.5, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [2.5, 0, 0], "dir": [1, 0, 0]}}
    return made("Mass: one 5 m bay of a factory front, 12.7 m high: half a ribbed limestone pier at each square cut end (repeats at a 5 m pitch), granite plinth, three storeys of wide steel windows in small panes, fluted terracotta spandrels, parapet.",
                "wall", ["factory wall", "factory front", "warehouse wall", "industrial facade", "building front"],
                [("Limestone", li), ("Granite", gr), ("Terracotta", te), ("Steel", st), ("Glass", gl)], setting=("town", "factory"), sockets=sk)


@design("architecture/windows/bay_window")
def bay_window():
    def out(g):  # outline grown by g
        return [(-1.5-g*1.3, 0), (1.5+g*1.3, 0), (.9+g*.5, .75+g), (-.9-g*.5, .75+g)]
    br, gl, li = [], [], []
    y0 = .75
    for n, a, b, g in (("base", y0, y0+.2, .06), ("apron", y0+.18, y0+.4, 0), ("mid", 2.55, 3.45, 0), ("mid_lo", 2.52, 2.64, .06), ("mid_hi", 3.36, 3.48, .06), ("head", 5.0, 5.2, 0), ("cornice", 5.16, 5.34, .14), ("lid", 5.32, 5.46, .06)):
        br.append(prism(n, out(g), a, b, BRZ_D if n in ("mid", "head") else BRZ))
    pts = out(-.02)
    edges = [(pts[1], pts[2]), (pts[2], pts[3]), (pts[3], pts[0])]
    for j, (a, b) in enumerate(edges):
        front = j == 1
        def kids(L, front=front):
            n = 2 if front else 1
            k = []
            for s, (lo, hi) in enumerate(((y0+.38, 2.56), (3.44, 5.02))):
                k += [bars(f"m{s}", L, lo, hi, n, 0, .08, -.07, .03, BRZ), bars(f"t{s}", L, lo, hi, 0, 1, .06, -.07, .01, BRZ) if s == 0 else slab("tr", L, hi-.48, hi-.42, -.07, .01, BRZ)]
            k.append(grp("flutes", [box("r", [0, 3.0, .03], [.075, .48, .07], BRZ, round=.4)], repeat=lin(7 if front else 4, sx=.18)))
            return k
        br.append(face(f"face{j}", a, b, kids))
    for i, p in enumerate(pts):
        br.append(cyl(f"post{i}", r5([p[0]*.985, (y0+5.2)/2, p[1]+(.02 if p[1] == 0 else -.02)]), .075, 5.2-y0, BRZ))
    for i, (lo, hi) in enumerate(((y0+.36, 2.58), (3.44, 5.02))):
        gl.append(shell(f"glass{i}", out(-.07), out(-.11), lo, hi, GL_D))
    for i, (a, b, g) in enumerate(((0, .2, -.45), (.19, .42, -.25), (.41, .6, -.08), (.59, .76, .1))):
        li.append(prism(f"corbel{i}", [(x, z) for x, z in out(g)] if g > 0 else [(-1.5-g, 0), (1.5+g, 0), (.9+g*.6, .75+g*.7), (-.9-g*.6, .75+g*.7)], a, b, LIME))
    return made("Mass: a two storey bronze bay window on a flat back (z = 0), a front light and two splayed sides, hollow behind the glass: fluted apron between the storeys, mullions and transoms, stepped cornice, a stepped limestone corbel under it.",
                "window", ["bay window", "oriel window", "bronze window", "projecting window"], [("Bronze", br), ("Glass", gl), ("Limestone", li)], mount="wall",
                setting=("town", "home"))


# ================================================================ roofs
@design("architecture/roofs/roof_stepped_crown")
def crown():
    li, te, co, gl = [], [], [], []
    li += [box("body", [0, 1.7, 0], [5.4, 3.4, 5.4], LIME)]
    li += four("front", [box("slot", [0, 1.75, 2.72], [.42, 2.2, .34], LIME_D, mode="sub", repeat=lin(3, sx=.85))], mode="sub")
    li += four("piers", [box("pier", [0, 1.8, 2.72], [.2, 3.6, .24], LIME, repeat=lin(4, sx=.85))])
    gl += four("win", [box("glass", [0, 1.75, 2.54], [.46, 2.2, .06], GL_D, repeat=lin(3, sx=.85))])
    li.append(grp("turrets", [box("t", [2.35, 2.25, 2.35], [1.25, 4.5, 1.25], LIME)], mirror="xz"))
    te.append(grp("turret_caps", [box("c1", [2.35, 4.6, 2.35], [1.42, .34, 1.42], TERRA), box("c2", [2.35, 4.9, 2.35], [1.14, .34, 1.14], TERRA),
                                  box("c3", [2.35, 5.18, 2.35], [.82, .3, .82], TERRA), box("band", [2.35, 3.7, 2.35], [1.34, .26, 1.34], TERRA)], mirror="xz"))
    te.append(box("cornice", [0, 3.5, 0], [5.7, .24, 5.7], TERRA))
    te.append(box("shaft", [0, 5.6, 0], [3.3, 4.4, 3.3], TERRA))
    li += four("mid_pier", [box("p", [1.45, 5.3, 1.66], [.6, 3.8, .24], LIME), box("p2", [1.45, 7.35, 1.6], [.42, .5, .2], LIME)], )
    li.append(grp("mid_pier_l", [box("p", [-1.45, 5.3, 1.66], [.6, 3.8, .24], LIME), box("p2", [-1.45, 7.35, 1.6], [.42, .5, .2], LIME)]))
    li += [grp(f"mid_pier_l{a}", [box("p", [-1.45, 5.3, 1.66], [.6, 3.8, .24], LIME)], rotate=[0, a, 0]) for a in (90, 180, 270)]
    li += four("centre", [box("strip", [0, 5.6, 1.72], [.34, 4.4, .22], LIME), box("tip", [0, 7.95, 1.66], [.24, .36, .2], LIME)])
    co += four("fins", [grp("pair", [box("panel", [.62, 5.7, 1.66], [.54, 3.9, .08], COP_D), box("rib", [.62, 5.8, 1.72], [.1, 3.7, .12], COP),
                                     box("rib2", [.45, 5.4, 1.71], [.08, 2.9, .1], COP), box("rib3", [.79, 5.4, 1.71], [.08, 2.9, .1], COP)], mirror="x")])
    te += [box("s1", [0, 7.98, 0], [3.56, .42, 3.56], TERRA), box("s2", [0, 8.5, 0], [2.7, .64, 2.7], TERRA), box("s3", [0, 8.9, 0], [2.9, .22, 2.9], TERRA)]
    co += [box("curb", [0, 9.08, 0], [2.2, .18, 2.2], COP)]
    gl += [frustum("pyramid", 4, .95, .05, 9.15, 9.95, GL)]
    co += [rod(f"hip{i}", [sx*.95, 9.17, sz*.95], [sx*.04, 9.97, sz*.04], .055, COP) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    co += [ball("knob", [0, 10.0, 0], .2, COP)]
    return made("Mass: a tower crown with a flat underside: a square limestone storey with window slots and ribbed piers, four corner turrets with stepped terracotta caps, a tall terracotta shaft faced with limestone strips and green copper fins, stepped cap and a glazed pyramid. Same on all four sides.",
                "tower_top", ["skyscraper crown", "tower crown", "building top", "spire", "deco tower"], [("Limestone", li), ("Terracotta", te), ("Copper", co), ("Glass", gl)], mount="roof", mats=HOLLOW)


@design("architecture/roofs/tech_radio_tower_base")
def radio_mast():
    li, gl, st = [], [], []
    tiers = [(2.7, 0, 2.2), (2.15, 2.2, 3.8), (1.6, 3.8, 5.2), (1.15, 5.2, 6.2)]
    for i, (a, y0, y1) in enumerate(tiers):
        li += [box(f"tier{i}", r5([0, (y0+y1)/2, 0]), r5([2*a, y1-y0, 2*a]), LIME), box(f"cap{i}", r5([0, y1-.07, 0]), r5([2*a+.14, .14, 2*a+.14]), LIME)]
        n = [5, 4, 3, 2][i]; h = (y1-y0)-.6; p = 2*a/(n+1)
        li += four(f"slot{i}", [box("s", r5([0, (y0+y1)/2-.08, a]), r5([p*.42, h, .24]), LIME_D, mode="sub", repeat=lin(n, sx=round(p, 4)))], mode="sub")
        li += four(f"pier{i}", [box("p", r5([0, (y0+y1)/2, a+.03]), r5([p*.3, y1-y0, .12]), LIME, repeat=lin(n+1, sx=round(p, 4)))])
        gl += four(f"win{i}", [box("g", r5([0, (y0+y1)/2-.08, a-.11]), r5([p*.46, h, .04]), GL_D, repeat=lin(n, sx=round(p, 4)))])
    y0, y1, a0, a1 = 6.15, 12.3, .85, .2
    at = lambda t: (a0+(a1-a0)*t, y0+(y1-y0)*t)
    f = []
    a, b = at(0)[0], at(1)[0]
    f.append(rod("leg", [-a, y0, a], [-b, y1, b], .085, BRZ))
    ts = [0, .27, .51, .71, .87, 1]
    for i, (s, t) in enumerate(zip(ts, ts[1:])):
        (w0, h0), (w1, h1) = at(s), at(t)
        f += [rod(f"x{i}", [-w0, h0, w0], [w1, h1, w1], .048, BRZ), rod(f"y{i}", [w0, h0, w0], [-w1, h1, w1], .048, BRZ), rod(f"ring{i}", [-w1, h1, w1], [w1, h1, w1], .055, BRZ)]
    st += four("lattice", f)
    st += [box("head", [0, 12.36, 0], [.6, .16, .6], BRZ), cyl("pole", [0, 13.0, 0], .085, 1.3, BRZ), cyl("collar", [0, 12.85, 0], .17, .12, BRZ), ball("ball", [0, 13.78, 0], .42, ABRASS)]
    return made("Mass: a four stepped limestone base with window slots and ribbed piers on every side, and on it a tapering square bronze lattice mast of crossed braces and rings, a pole and a brass ball. Same on all four sides.",
                "radio_mast", ["radio tower", "antenna", "broadcast tower", "aerial", "mast"], [("Limestone", li), ("Glass", gl), ("Bronze", st)], mount="roof", mats=HOLLOW, setting=("town",))


@design("architecture/roofs/roof_jade_cap_dome")
def dome():
    li, co, br = [], [], []
    R = 2.95
    li += [cyl("foot", [0, .12, 0], 3.45, .24, LIME), cyl("drum", [0, .6, 0], 3.28, .84, LIME), cyl("cap", [0, 1.1, 0], 3.45, .24, LIME),
           cyl("bore", [0, .6, 0], 2.8, 1.9, LIME_D, mode="sub"),
           grp("blocks", [box("b", [0, .6, 0], [.75, .76, .24], LIME, round=.06)], repeat=rad(8, 3.28)),
           box("joint", [0, .6, 0], [.02, .8, 7.0], LIME_D, mode="seam", blend=.02, rotate=[0, 22.5, 0]),
           box("joint2", [0, .6, 0], [.02, .8, 7.0], LIME_D, mode="seam", blend=.02, rotate=[0, -67.5, 0])]
    H = 3.05
    prof = [(R*math.cos(math.radians(a)), H*math.sin(math.radians(a))) for a in (0, 10, 20, 30, 40, 50, 60, 70, 78, 85, 90)]
    prof[-1] = (0, H)
    co.append(lathe("dome", [0, 1.18, 0], [r5([r, y]) for r, y in prof], BROWN))
    co.append(cyl("eave", [0, 1.28, 0], R+.08, .2, BROWN_D))
    for j, a in enumerate((28, 55)):
        co.append(torus(f"lap{j}", r5([0, 1.18+H*math.sin(math.radians(a)), 0]), r5([R*math.cos(math.radians(a))])[0], .03, BROWN_D))
    for i in range(16):
        a = 2*math.pi*i/16
        br.append({"name": f"rib{i}", "points": [r5([(r+.015)*math.sin(a), 1.2+y, (r+.015)*math.cos(a), .065]) for r, y in prof[:-2]] + [r5([.3*math.sin(a), 1.18+H-.03, .3*math.cos(a), .06])],
                   "color": ABRASS, "blend": 0, "curvature": 1})
    br.append(lathed("finial", [(.6, 4.15), (.5, 4.3), (.22, 4.4), (.16, 4.55), (.27, 4.72), (.12, 4.9), (.07, 5.05), (.12, 5.15), (.04, 5.35), (.02, 5.9)], ABRASS))
    return made("Mass: a round limestone drum with eight raised blocks and joints, on it a tall brown copper dome with two lapped courses, sixteen brass ribs running up to a turned brass finial.",
                "dome", ["copper dome", "roof dome", "cupola", "rotunda roof"], [("Limestone", li), ("Copper", co), ("Bronze", br)], mount="roof", mats=HOLLOW)


@design("architecture/roofs/skylight_barrel")
def barrel():
    li, br, gl = [], [], []
    W, R, y = 4.3, 1.4, .42
    li += [slab("curb", 5.0, 0, .3, -1.85, 1.85, LIME), slab("curb_top", 4.75, .28, y, -1.68, 1.68, LIME),
           slab("well", 3.9, -.1, y+.1, -1.15, 1.15, LIME_D, mode="sub"),
           box("joint", [0, .2, 0], [.015, .7, 4.0], LIME_D, mode="seam", blend=.015, repeat=lin(4, sx=1.2))]
    above = lambda: slab("above", 6, y-.02, y+2.2, -2, 2, BRZ, mode="intersect")
    def band(n, x0, w, ro, ri, c):
        return grp(n, [cyl("o", [x0, y, 0], ro, w, c, axis="x"), cyl("i", [x0, y, 0], ri, w+.3, c, axis="x", mode="sub"), above()])
    gl.append(band("shell", 0, W-.06, R, R-.04, GL))
    for i in range(7):
        br.append(band(f"rib{i}", -W/2+.06+i*(W-.12)/6, .11, R+.05, R-.07, ABRASS))
    for i, a in enumerate((35, 62, 90, 118, 145)):
        br.append(box(f"purlin{i}", r5([0, y+(R+.01)*math.sin(math.radians(a)), (R+.01)*math.cos(math.radians(a))]), [W, .07, .07], ABRASS, rotate=[round(-a, 2), 0, 0]))
    br.append(grp("sill", [slab("s", W+.12, y-.02, y+.16, R-.1, R+.07, ABRASS)], mirror="z"))
    for s in (-1, 1):
        x = s*(W/2-.04)
        gl.append(grp(f"gable{s}", [cyl("d", [x, y, 0], R-.03, .04, GL, axis="x"), above()]))
        br.append(grp(f"gbars{s}", [box("v", [x, y+R/2, 0], [.08, R+.1, .06], ABRASS, repeat=lin(nz=5, sz=.48)), box("h", [x, y+.68, 0], [.08, .06, 2.8], ABRASS),
                                    cyl("clip", [x, y, 0], R-.02, .3, ABRASS, axis="x", mode="intersect")]))
    return made("Mass: a half round glass vault 4.3 m long on a stepped limestone curb with an open well: seven brass ribs, five purlins, sills, and glazed gable ends with bars.",
                "skylight", ["barrel skylight", "glass roof", "roof light", "glass vault", "greenhouse roof"], [("Limestone", li), ("Brass", br), ("Glass", gl)], mount="roof", mats=HOLLOW)


@design("architecture/roofs/skylight_tower")
def lantern():
    li, br, gl, bz = [], [], [], []
    li += [slab("floor", 3.9, 0, .22, -1.95, 1.95, LIME), slab("rim", 3.9, .2, .55, -1.95, 1.95, LIME), slab("tray", 3.3, .22, .7, -1.65, 1.65, LIME_D, mode="sub")]
    li += four("joint", [box("j", [0, .3, 1.93], [.015, .65, .3], LIME_D, mode="sub", repeat=lin(3, sx=.98))], mode="sub")
    bz += [slab("base", 2.2, .2, .62, -1.1, 1.1, BRZ), slab("base_top", 2.08, .6, .72, -1.04, 1.04, BRZ), slab("core", 1.7, .1, .9, -.85, .85, BRZ_D, mode="sub")]
    br.append(grp("posts", [box("p", [.94, 1.9, .94], [.16, 2.5, .16], ABRASS)], mirror="xz"))
    br += four("frame", [slab("low", 1.9, .7, .82, .9, 1.02, ABRASS), slab("high", 2.0, 3.0, 3.16, .9, 1.04, ABRASS), slab("cor", 2.16, 3.14, 3.24, .94, 1.1, ABRASS),
                         bars("blocks", 1.75, .8, 3.0, 5, 8, .035, .93, .99, "#d8d3c2")])
    gl += four("pane", [slab("g", 1.76, .78, 3.04, .89, .95, GL)])
    gl.append(frustum("roof", 4, .98, .14, 3.22, 3.92, GL))
    br += [rod(f"hip{i}", [sx*.99, 3.24, sz*.99], [sx*.14, 3.93, sz*.14], .055, ABRASS) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    br += four("roof_bars", [rod(f"r{i}", [x, 3.245, .985], [x*.15, 3.915, .155], .025, ABRASS) for i, x in enumerate((-.45, 0, .45))])
    br += [box("cap", [0, 3.97, 0], [.44, .14, .44], ABRASS), box("cap2", [0, 4.08, 0], [.28, .12, .28], ABRASS)]
    return made("Mass: a square roof lantern in a limestone curb tray: bronze base, brass corner posts and rails, four walls of glass blocks, a glazed pyramid roof with brass hips and a stepped cap. Hollow.",
                "skylight", ["glass lantern", "roof lantern", "glass tower", "roof light"], [("Limestone", li), ("Bronze", bz), ("Brass", br), ("Glass", gl)], mount="roof", mats=HOLLOW)


# ================================================================ utilities
@design("architecture/utilities/water_tower")
def water_tower():
    st, wd, gr = [], [], []
    at = lambda y: 2.3+(1.6-2.3)*y/6.2
    f = [rod("leg", [-at(.3), .3, at(.3)], [-at(6.2), 6.2, at(6.2)], .13, STEEL_, round_=0)]
    for i, (a, b) in enumerate(((.5, 3.3), (3.3, 6.0))):
        f += [rod(f"x{i}", [-at(a), a, at(a)], [at(b), b, at(b)], .06, STEEL_), rod(f"y{i}", [at(a), a, at(a)], [-at(b), b, at(b)], .06, STEEL_),
              rod(f"h{i}", [-at(b), b, at(b)], [at(b), b, at(b)], .09, STEEL_)]
    st += four("frame", f)
    gr.append(grp("feet", [box("f", [2.27, .2, 2.27], [.62, .4, .62], GRANITE)], mirror="xz"))
    st += [box("deck", [0, 6.2, 0], [3.6, .18, 3.6], STEEL_D), cyl("floor", [0, 6.38, 0], 2.55, .2, STEEL_D),
           torus("rail", [0, 7.35, 0], 2.48, .055, STEEL_), torus("rail_mid", [0, 6.9, 0], 2.48, .035, STEEL_),
           grp("rail_posts", [box("p", [0, 6.9, 0], [.07, .95, .07], STEEL_)], repeat=rad(16, 2.48)),
           cyl("drain", [0, 5.5, 0], .16, 1.5, STEEL_D)]
    wd += [cyl("tank", [0, 8.25, 0], 2.05, 3.6, TANK), grp("staves", [box("s", [0, 8.25, 0], [.04, 3.7, .12], BROWN_D, mode="sub")], mode="sub", repeat=rad(32, 2.05)),
           lathe("cone", [0, 10.6, 0], [[2.3, -.6], [2.28, -.52], [1.15, -.02], [.14, .5], [.02, .56]], TANK)]
    wd += [rod(f"seam{i}", [2.27*math.sin(a), 10.08, 2.27*math.cos(a)], [.1*math.sin(a), 11.13, .1*math.cos(a)], .035, BROWN_D) for i, a in enumerate(math.pi*2*j/10 for j in range(10))]
    st += [torus(f"hoop{i}", [0, y, 0], 2.07, .06, STEEL_D) for i, y in enumerate((6.75, 7.7, 8.8, 9.75))]
    st += [ball("knob", [0, 11.24, 0], .26, STEEL_D)]
    lz = lambda y: at(y)+.28
    st.append(grp("ladder_low", [rod("rail", [.28, .1, lz(.1)], [.28, 6.5, lz(6.5)-.0], .045, STEEL_D)], mirror="x"))
    st += [rod(f"rung{i}", [-.28, y, lz(y)], [.28, y, lz(y)], .03, STEEL_D) for i, y in enumerate(.45+.42*j for j in range(15))]
    st.append(grp("ladder_tank", [box("rail", [.28, 8.15, 2.62], [.08, 3.6, .08], STEEL_D), box("tie", [.28, 9.8, 2.36], [.07, .07, .56], STEEL_D)], mirror="x"))
    st.append(box("rungs_tank", [0, 8.15, 2.62], [.6, .06, .06], STEEL_D, repeat=lin(ny=9, sy=.38)))
    st += [rod(f"stay{i}", [s*.28, y, lz(y)], [s*at(y)*.0+s*.28, y, at(y)-.02], .03, STEEL_D) for i, (s, y) in enumerate(((1, 2.0), (-1, 2.0), (1, 4.6), (-1, 4.6)))]
    st.append(box("stay_bar", [0, 3.3, at(3.3)], [2*at(3.3), .1, .1], STEEL_D))
    return made("Mass: a wooden stave tank with four hoops and a conical lid on a splayed four legged steel frame with crossed braces, granite feet, a railed platform and a ladder up the front.",
                "water_tower", ["water tank", "rooftop tank", "wooden tank", "water cistern"], [("Wood", wd), ("Steel", st), ("Granite", gr)], mount="ground", setting=("town", "factory"), style=("industrial",))


@design("architecture/utilities/cooling_tower")
def cooling():
    ca, iron, fan, lv = [], [], [], []
    ca += [slab("body", 2.4, .3, 2.1, -1.0, 1.0, CREAM), slab("lip", 2.52, 2.08, 2.22, -1.06, 1.06, CREAM), slab("foot", 2.48, .3, .46, -1.04, 1.04, CREAM),
           slab("bay_front", 2.0, .6, 1.95, .86, 1.2, STEEL_D, mode="sub"), slab("bay_side", .3, .6, 1.95, -.8, .8, STEEL_D, x=1.2, mode="sub"), slab("bay_left", .3, .6, 1.95, -.8, .8, STEEL_D, x=-1.2, mode="sub"),
           cyl("stack", [0, 2.62, 0], .86, .86, CREAM), cyl("rim", [0, 3.06, 0], .94, .16, CREAM), cyl("collar", [0, 2.24, 0], .94, .12, CREAM),
           cyl("throat", [0, 2.9, 0], .8, 1.0, STEEL_D, mode="sub"),
           seam("seam", [0, 1.3, 0], [.015, 2.0, 2.3], STEEL_D, .015)]
    lv.append(grp("front", [box("slat", [0, 1.28, .97], [2.02, .05, .2], CREAM, rotate=[35, 0, 0], repeat=lin(ny=8, sy=.165)), slab("mid", .08, .58, 1.97, .9, 1.05, CREAM)]))
    lv.append(grp("side", [grp("s", [box("slat", [0, 1.28, 0], [.2, .05, 1.62], CREAM, rotate=[0, 0, -35], repeat=lin(ny=8, sy=.165))], at=[1.17, 0, 0])], mirror="x"))
    iron.append(grp("skids", [slab("s", .24, 0, .32, -1.12, 1.12, STEEL_D, x=1.05)], mirror="x"))
    iron += [box("bearer", [0, 2.72, 0], [1.66, .08, .1], STEEL_D), box("bearer2", [0, 2.72, 0], [.1, .08, 1.66], STEEL_D)]
    ca += [disc("port", [-.75, 1.7, 1.04], .2, .14, CREAM), disc("port_boss", [-.75, 1.7, 1.1], .09, .08, STEEL_D)]
    iron += [cyl("pipe", [1.27, .75, .7], .09, 1.3, STEEL_D), rod("elbow", [1.27, 1.38, .7], [1.1, 1.38, .7], .09, STEEL_D)]
    fan += [cyl("hub", [0, 2.93, 0], .17, .36, STEEL_D), ball("cap", [0, 3.1, 0], [.3, .2, .3], STEEL_D),
            grp("blades", [box("b", [0, 3.0, 0], [.3, .035, .62], "#8d9298", rotate=[0, 0, 22])], repeat=rad(6, .42))]
    return made("Mass: a painted steel box on two skids with louvred bays on three sides and a round fan stack with a rolled rim; inside the open throat a six bladed fan on crossed bearers, a spinning part; a pipe on the right.",
                "cooling_tower", ["rooftop vent", "air conditioner", "cooling unit", "roof fan"], [("Steel", ca + lv), ("Iron", iron), ("Steel_fan", fan)], mount="roof", setting=("town", "factory"), style=("industrial",),
                parts={"fan": {"layers": ["Steel_fan"], "joint": "spin", "pivot": [0, 2.93, 0], "axis": [0, 1, 0]}})


# ================================================================ buildings
@design("architecture/buildings/bungalow_deco")
def bungalow():
    li, te, br, gl, wd, gr, dw, rf, sm = [], [], [], [], [], [], [], [], []
    H = 4.0
    li += [slab("house", 11.0, 0, H, -3.6, 3.0, LIME), slab("porch_block", 3.6, 0, H+.55, 2.6, 3.25, LIME), slab("porch_step", 1.9, H+.5, H+.85, 2.6, 3.2, LIME),
           slab("parapet_in", 10.5, H-.35, H+.5, -3.35, 2.6, LIME_D, mode="sub"), slab("room", 10.4, .5, H-.55, -3.3, 2.7, LIME_D, mode="sub")]
    li.append(grp("coping", [slab("o", 11.2, H-.02, H+.14, -3.7, 3.1, LIME), slab("i", 10.5, H-.1, H+.3, -3.35, 2.75, LIME, mode="sub")]))
    wins = [(-4.2, 1.2), (-2.7, 1.2), (3.65, 1.7)]
    door = slab("door_cut", 1.3, .5, 2.9, 2.4, 3.4, LIME_D, mode="sub")
    cuts = [slab(f"w{i}", w, 1.35, 2.75, 2.5, 3.3, LIME_D, x=x, mode="sub") for i, (x, w) in enumerate(wins)]
    side = [slab(f"sw{i}", 1.0, 1.35, 2.75, z-.55, z+.55, LIME_D, x=5.3, mode="sub") for i, z in enumerate((-1.9, .5))]
    li += cuts + [door] + side + [slab(f"lw{i}", 1.0, 1.35, 2.75, z-.55, z+.55, LIME_D, x=-5.3, mode="sub") for i, z in enumerate((-1.9, .5))]
    li.append(slab("plinth", 11.16, 0, .5, -3.68, 3.06, LIME))
    for i, (x, w) in enumerate(wins):
        li.append(slab(f"sill{i}", w+.2, 1.25, 1.36, 2.9, 3.14, LIME, x=x))
        br.append(grp(f"frame{i}", [frame("f", x-w/2-.02, x+w/2+.02, 1.33, 2.77, .09, 2.78, 2.93, BRZ),
                                    grp("b", [bars("v", w, 1.35, 2.75, 2 if w > 1.4 else 1, 0, .07, 2.8, 2.9, BRZ), slab("t", w, 2.34, 2.4, 2.8, 2.9, BRZ)], at=[x, 0, 0])]))
        gl.append(slab(f"glass{i}", w, 1.36, 2.74, 2.82, 2.86, GL_D, x=x))
    for s in (1, -1):
        for i, z in enumerate((-1.9, .5)):
            br.append(grp(f"sf{s}{i}", [box("o", [0, 2.05, 0], [.14, 1.46, 1.12], BRZ), box("i", [0, 2.05, 0], [.3, 1.28, .94], BRZ, mode="sub"), box("v", [0, 2.05, 0], [.08, 1.3, .07], BRZ), box("h", [0, 2.37, 0], [.08, .06, .96], BRZ)], at=[s*5.4, 0, z]))
            gl.append(box(f"sg{s}{i}", [s*5.38, 2.05, z], [.04, 1.3, .96], GL_D))
    for n, x0, x1 in (("l", -5.56, -1.8), ("r", 1.8, 5.56)):
        te.append(grp(f"band_{n}", [slab("b", x1-x0, 3.05, 3.5, 2.9, 3.07, TERRA, x=(x0+x1)/2),
                                    box("z", r5([(x0+x1)/2, 3.275, 3.08]), [.16, .16, .1], TERRA_D, rotate=[0, 0, 45], repeat=lin(int((x1-x0)/.34), sx=.34))]))
    te.append(grp("band_side", [slab("b", .17, 3.05, 3.5, -3.66, 3.07, TERRA, x=5.5)], mirror="x"))
    te.append(grp("crest", [slab("t", .9, H-.3, H+.55, 3.2, 3.3, TERRA), grp("r", [box("v", [0, H+.12, 3.31], [.11, .66, .08], TERRA_D)], repeat=lin(3, sx=.24))]))
    li += [slab("canopy", 3.5, 3.05, 3.3, 3.1, 4.3, LIME), slab("canopy_top", 3.1, 3.28, 3.42, 3.1, 4.1, LIME)]
    li.append(grp("porch_piers", [slab("p", .3, .5, 3.1, 3.85, 4.15, LIME, x=1.4), slab("p2", .14, .5, 3.1, 4.1, 4.22, LIME, x=1.4)], mirror="x"))
    gr += [slab("porch", 3.5, 0, .5, 3.0, 4.3, STEP), slab("s1", 2.5, 0, .34, 4.28, 4.62, STEP), slab("s2", 2.5, 0, .17, 4.6, 4.94, STEP)]
    li.append(grp("planters", [slab("box", 3.0, 0, .55, 3.0, 3.85, LIME, x=3.95), slab("hole", 2.74, .25, .7, 3.13, 3.72, LIME_D, x=3.95, mode="sub")], mirror="x"))
    br.append(frame("door_frame", -.72, .72, .42, 2.97, .12, 2.75, 3.3, BRZ))
    br.append(slab("door_sill_cut", 1.2, -.1, .5, 2.6, 3.4, BRZ, mode="sub"))
    dw += [slab("leaf", 1.22, .5, 2.86, 2.93, 3.01, BROWN, x=0), slab("light_cut", .5, 1.6, 2.6, 2.8, 3.2, BROWN_D, mode="sub"),
           grp("ribs", [box("r", [0, 1.1, 3.02], [.09, .8, .05], BROWN_D)], repeat=lin(3, sx=.3)),
           ball("knob", [.45, 1.55, 3.06], .11, ABRASS)]
    gl.append(slab("door_glass", .54, 1.58, 2.62, 2.95, 2.99, GL))
    rf += [slab("roof", 10.56, H-.4, H-.2, -3.4, 2.66, "#8b8d8c"), box("lap", [0, H-.2, -.35], [.02, .1, 6.2], "#6f7171", mode="sub", repeat=lin(6, sx=1.6))]
    li += [slab("chimney", .8, H-.45, H+.75, -2.4, -1.6, LIME, x=-2.4), slab("chimney_cap", .96, H+.72, H+.88, -2.48, -1.52, LIME, x=-2.4), slab("flue", .4, H+.4, H+1.0, -2.2, -1.8, GRAN_D, x=-2.4, mode="sub")]
    layers = [("Limestone", li), ("Terracotta", te), ("Bronze", br), ("Glass", gl), ("Granite", gr), ("Wood_door", dw), ("Glass_door", [gl.pop()]), ("Asphalt", rf)]
    return made("Mass: a flat roofed limestone bungalow, hollow, 11 m wide: parapet and coping, terracotta frieze, bronze windows, a raised porch bay with crest, canopy on two piers, three granite steps, two empty planters, a hinged front door, a chimney.",
                "house", ["bungalow", "deco house", "home", "cottage", "building"], layers, mount="ground", setting=("town", "village"),
                mats={**HOLLOW, "Asphalt": (M("asphalt"), .9, 0), "Wood_door": (M("lumber", "varnished"), .6, 0), "Glass_door": (M("clear_glass"), .1, 0)},
                parts={"door": {"layers": ["Wood_door", "Glass_door"], "joint": "hinge", "pivot": [-.61, .5, 2.97], "axis": [0, 1, 0]}},
                sockets={"smoke": {"for": "smoke", "at": [-2.4, H+.88, -2.0], "size": .4}})


@design("architecture/buildings/bandstand")
def bandstand():
    li, br, co, ab = [], [], [], []
    li += [frustum("base", 8, 3.3, 3.3, 0, .22, LIME), frustum("step", 8, 3.0, 3.0, .2, .44, LIME), frustum("floor", 8, 2.75, 2.75, .42, .68, LIME)]
    a = 2.45
    pts = poly_pts(8, a)
    for i, p in enumerate(pts):
        br += [cyl(f"col{i}", r5([p[0], 2.1, p[1]]), .11, 2.9, BRZ), cyl(f"foot{i}", r5([p[0], .82, p[1]]), .18, .32, BRZ),
               cyl(f"cap{i}", r5([p[0], 3.42, p[1]]), .18, .18, BRZ), cyl(f"neck{i}", r5([p[0], 3.0, p[1]]), .15, .09, BRZ)]
    for i in range(8):
        p, q = pts[i], pts[(i+1) % 8]
        front = (p[1]+q[1])/2 > a-.1
        def kids(L, front=front):
            k = [slab("beam", L, 3.48, 3.72, -.09, .09, BRZ)]
            k += [grp("braces", [bar("b", (L/2-.55, 3.5), (L/2-.08, 3.05), .09, .09, BRZ, ext=.06)], mirror="x")]
            if not front:
                k += [slab("rail", L, 1.55, 1.65, -.06, .06, BRZ), slab("low", L, .82, .9, -.045, .045, BRZ),
                      grp("bal", [box("b", [0, 1.22, 0], [.06, .7, .06], BRZ)], repeat=lin(7, sx=round(L/8, 4)))]
            return k
        br.append(face(f"side{i}", p, q, kids))
    co += [frustum("eave", 8, 3.3, 3.28, 3.68, 3.82, BROWN_D), frustum("t1", 8, 3.3, 2.1, 3.8, 4.35, BROWN), frustum("lip2", 8, 2.3, 2.28, 4.33, 4.47, BROWN_D),
           frustum("t2", 8, 2.28, 1.25, 4.45, 5.0, BROWN), frustum("lip3", 8, 1.42, 1.4, 4.98, 5.1, BROWN_D), frustum("t3", 8, 1.4, .55, 5.08, 5.55, BROWN),
           frustum("drum", 8, .46, .46, 5.53, 5.9, BROWN_D), frustum("top", 8, .68, .12, 5.88, 6.3, BROWN)]
    for n, a0, a1, y0, y1 in (("r1", 3.3, 2.1, 3.82, 4.36), ("r2", 2.28, 1.25, 4.47, 5.01), ("r3", 1.4, .55, 5.1, 5.56)):
        c8 = math.cos(math.pi/8)
        for i in range(8):
            t = 2*math.pi*(i+.5)/8
            co.append(rod(f"{n}h{i}", [a0/c8*math.sin(t), y0, a0/c8*math.cos(t)], [a1/c8*math.sin(t), y1, a1/c8*math.cos(t)], .05, BROWN_D))
    ab.append(lathed("finial", [(.14, 6.27), (.07, 6.38), (.15, 6.52), (.05, 6.66), (.02, 6.95)], ABRASS))
    return made("Mass: an eight sided bandstand: three limestone steps, eight turned bronze columns with beams and braces, a rail with balusters on seven sides and the front open, a three tiered brown copper roof with hip rolls and a brass finial.",
                "bandstand", ["gazebo", "pavilion", "music stand", "park shelter"], [("Limestone", li), ("Bronze", br), ("Copper", co), ("Brass", ab)], mount="ground",
                setting=("town", "garden"))


# ================================================================ street
@design("architecture/street/street_newsstand_kiosk")
def market_kiosk():
    wd, cv, br, gl = [], [], [], []
    wd += [slab("counter", 2.7, .1, .95, -.55, .55, BROWN), slab("inside", 2.5, .2, .88, -.75, .42, BROWN_D, mode="sub"),
           slab("plinth", 2.78, 0, .14, -.59, .59, BROWN_D), slab("top", 2.92, .94, 1.03, .28, .68, BROWN), grp("ends", [slab("e", .4, .94, 1.03, -.6, .3, BROWN, x=1.26)], mirror="x")]
    for i, x in enumerate((-.9, 0, .9)):
        wd.append(grp(f"panel{i}", [frame("f", -.4, .4, .2, .88, .07, .53, .6, BROWN_D), bar("x1", (-.36, .24), (.36, .84), .055, .05, BROWN_D, z=.565),
                                    bar("x2", (-.36, .84), (.36, .24), .055, .05, BROWN_D, z=.565)], at=[x, 0, 0]))
    for i, (x, z) in enumerate(((1.34, .5), (-1.34, .5), (1.34, -.5), (-1.34, -.5))):
        wd.append(lathed(f"post{i}", [(.07, .9), (.075, 1.15), (.045, 1.25), (.05, 1.9), (.042, 2.2), (.07, 2.3), (.06, 2.42)], BROWN, at=[x, 1.66, z]))
    wd += [grp("beams", [slab("b", 2.82, 2.38, 2.48, .44, .56, BROWN)], mirror="z"), grp("cross", [slab("c", .1, 2.38, 2.48, -.5, .5, BROWN, x=1.34)], mirror="x")]
    W, n = 3.2, 16
    p = W/n
    ang = 20
    for i in range(n):
        x = -W/2+p*(i+.5); col = CREAM if i % 2 == 0 else CANV
        cv.append(grp(f"strip{i}", [box("cloth", [0, 2.62, .45], [p+.004, .045, 1.0], col, rotate=[ang, 0, 0]), box("back", [0, 2.62, -.45], [p+.004, .045, 1.0], col, rotate=[-ang, 0, 0]),
                                    slab("val", p+.004, 2.32, 2.47, .885, .925, col), disc("sc", [0, 2.325, .905], p/2-.004, .04, col),
                                    slab("valb", p+.004, 2.32, 2.47, -.925, -.885, col), disc("scb", [0, 2.325, -.905], p/2-.004, .04, col)], at=[round(x, 4), 0, 0]))
    br += [slab("sign_foot", 2.2, 2.7, 2.88, -.07, .07, ABRASS), slab("sign", 2.0, 2.85, 3.12, -.045, .045, ABRASS), disc("crown", [0, 3.02, 0], .42, .09, ABRASS),
           grp("ears", [slab("e", .14, 2.85, 3.22, -.06, .06, ABRASS, x=1.04), ball("k", [1.04, 3.24, 0], .14, ABRASS)], mirror="x"),
           slab("field", 1.8, 2.92, 3.07, .025, .1, BRZ_D, mode="sub"), disc("field_top", [0, 3.02, .06], .33, .07, BRZ_D, mode="sub")]
    gl.append(grp("board", [slab("b", 1.84, 2.91, 3.08, -.01, .035, CREAM), disc("t", [0, 3.02, .012], .34, .045, CREAM)]))
    return made("Mass: a market kiosk: a hollow wooden counter with crossed panels and an empty top, four turned posts, a pitched striped awning with scalloped valances front and back, a shaped brass signboard with a blank field on the ridge.",
                "kiosk", ["market stall", "stall", "newsstand", "vendor stand", "booth"], [("Wood", wd), ("Canvas", cv), ("Brass", br), ("Plywood", gl)], mount="ground",
                mats={"Plywood": (M("plywood", "painted"), .5, 0)}, setting=("town", "market"))


@design("architecture/street/kiosk_news")
def news_kiosk():
    br, gl, co, ab, gr, flap = [], [], [], [], [], []
    a = 1.05
    out, pts = poly_pts(6, a), poly_pts(6, a-.02)
    gr.append(prism("plinth", poly_pts(6, a+.08), 0, .16, GRANITE))
    br += [shell("base", out, poly_pts(6, a-.1), .14, 1.05, BRZ), shell("base_band", poly_pts(6, a+.04), poly_pts(6, a-.1), .95, 1.08, BRZ),
           prism("frieze", out, 2.45, 2.72, BRZ), prism("cornice", poly_pts(6, a+.12), 2.7, 2.82, BRZ), prism("cornice2", poly_pts(6, a+.04), 2.8, 2.9, BRZ)]
    br.append(prism("under", poly_pts(6, a-.1), 2.3, 2.55, BRZ_D, mode="sub"))
    for i in range(6):
        p, q = pts[i], pts[(i+1) % 6]
        mz, mx = (p[1]+q[1])/2, (p[0]+q[0])/2
        front = mz > a*.9
        def kids(L, front=front):
            k = [frame("panel", -L/2+.14, L/2-.14, .28, .86, .06, 0, .06, ABRASS)]
            if not front:
                k += [bars("m", L, 1.06, 2.47, 1, 3, .05, -.06, .0, BRZ)]
            else:
                # empty racks: shallow shelf lips on both jambs
                k += [grp("racks", [slab("side", .26, 1.06, 2.46, -.09, .0, BRZ_D, x=L/2-.2), grp("lips", [box("l", [0, 1.55, .03], [.26, .05, .09], ABRASS)], at=[L/2-.2, 0, 0], repeat=lin(ny=4, sy=.3))], mirror="x")]
            return k
        br.append(face(f"side{i}", p, q, kids))
        if not front:
            gl.append(face(f"glass{i}", p, q, lambda L: [slab("g", L-.06, 1.06, 2.47, -.055, -.025, GL_D)]))
    for i, p in enumerate(pts):
        br.append(cyl(f"post{i}", r5([p[0], 1.55, p[1]]), .075, 2.8, BRZ))
    L = 2*a*math.tan(math.pi/6)
    br.append(slab("counter", L+.1, 1.04, 1.12, a-.14, a+.1, ABRASS))
    br.append(slab("lintel", L, 2.3, 2.47, a-.08, a+.02, BRZ))
    flap += [slab("board", L-.12, 1.045, 1.115, a+.1, a+.42, BROWN), slab("edge", L-.1, 1.035, 1.125, a+.38, a+.44, BROWN_D)]
    br.append(grp("awning", [box("roof", [0, 2.5, a+.24], [L+.2, .05, .56], ABRASS, rotate=[18, 0, 0]), box("ribs", [0, 2.53, a+.24], [.04, .05, .56], BRZ, rotate=[18, 0, 0], repeat=lin(5, sx=.24)),
                             slab("val", L+.2, 2.33, 2.43, a+.48, a+.53, ABRASS), grp("stay", [rod("s", [L/2-.02, 2.12, a], [L/2-.02, 2.4, a+.46], .025, BRZ)], mirror="x")]))
    R = 1.03
    prof = [(R, 2.88), (R*.99, 3.02), (R*.92, 3.2), (R*.78, 3.36), (R*.56, 3.49), (R*.3, 3.57), (.16, 3.6)]
    gl.append(lathed("dome", prof, "#a9c6bc"))
    for i in range(6):
        t = 2*math.pi*(i+.5)/6
        co.append({"name": f"rib{i}", "points": [r5([(r+.012)*math.sin(t), y, (r+.012)*math.cos(t), .045]) for r, y in prof], "color": COP, "blend": 0, "curvature": 1})
    co += [torus("dome_ring", [0, 2.93, 0], R, .06, COP), torus("dome_ring2", [0, 3.34, 0], R*.8, .03, COP), cyl("cap", [0, 3.62, 0], .24, .1, COP)]
    ab.append(lathed("finial", [(.1, 3.65), (.05, 3.73), (.09, 3.8), (.015, 3.95)], ABRASS))
    ab.append(grp("plate", [disc("p", [0, 2.92, a+.04], .3, .06, ABRASS), slab("cut", .7, 2.6, 2.86, a-.1, a+.2, ABRASS, mode="sub")]))
    layers = [("Bronze", br), ("Glass", gl), ("Copper", co), ("Brass", ab), ("Granite", gr), ("Wood_flap", flap)]
    return made("Mass: a six sided bronze news kiosk on a granite plinth, hollow: panelled base, five glazed sides with bars, an open serving front with empty racks on its jambs, a counter and a hinged flap, a ribbed awning, cornice, and a glass dome on copper ribs.",
                "kiosk", ["news kiosk", "newsstand", "paper stand", "street booth"], layers, mount="ground", setting=("town",), mats={"Wood_flap": (M("lumber", "varnished"), .6, 0)},
                parts={"flap": {"layers": ["Wood_flap"], "joint": "hinge", "pivot": [0, 1.08, round(a+.1, 3)], "axis": [1, 0, 0]}})


@design("architecture/street/phone_booth")
def phone_booth():
    br, gl, gr, dr, dg, la = [], [], [], [], [], []
    h = .52
    gr.append(slab("plinth", 1.2, 0, .12, -.6, .6, GRANITE))
    br.append(grp("posts", [box("p", [h-.05, 1.14, h-.05], [.1, 2.1, .1], BRZ)], mirror="xz"))
    br += four("head", [slab("beam", 1.04, 2.0, 2.28, .42, .52, BRZ), slab("cor", 1.1, 2.26, 2.33, .42, .55, BRZ),
                        grp("ped", [disc("d", [0, 1.83, .47], .72, .1, BRZ), slab("c", 1.04, 2.32, 2.7, .3, .6, BRZ, mode="intersect")]),
                        slab("signcut", .74, 2.08, 2.22, .49, .6, BRZ_D, mode="sub")])
    br += [grp("roof", [cyl("a", [0, 1.78, 0], .72, .96, BRZ, axis="x"), cyl("b", [0, 1.78, 0], .72, .96, BRZ, axis="z", mode="intersect"),
                        slab("c", 1.0, 2.3, 2.6, -.5, .5, BRZ, mode="intersect")])]
    la += four("sign", [slab("s", .74, 2.08, 2.22, .47, .5, CREAM)])
    glazing = lambda: [frame("f", -.43, .43, .12, 2.01, .07, .445, .5, BRZ), slab("kick", .76, .12, .42, .45, .49, BRZ), bars("b", .74, .42, 1.95, 2, 5, .035, .45, .495, BRZ)]
    br += [grp(f"side{a}", glazing(), rotate=[0, a, 0]) for a in (90, 180, 270)]
    gl += [grp(f"glass{a}", [slab("g", .76, .4, 1.96, .455, .47, GL)], rotate=[0, a, 0]) for a in (90, 180, 270)]
    dr += [frame("f", -.415, .415, .14, 1.995, .09, .45, .515, BRZ), slab("kick", .7, .16, .44, .46, .5, BRZ), bars("b", .66, .44, 1.91, 2, 5, .035, .46, .505, BRZ),
           slab("handle", .05, .95, 1.25, .5, .57, ABRASS, x=.34)]
    dg.append(slab("g", .7, .42, 1.93, .465, .48, GL))
    layers = [("Bronze", br), ("Glass", gl), ("Granite", gr), ("Lamp", la), ("Bronze_door", dr), ("Glass_door", dg)]
    return made("Mass: an empty bronze telephone box on a granite foot: four posts, three glazed sides with bars, a hinged glazed door in front, a lit blank panel under an arched head on every side, a low domed roof.",
                "phone_booth", ["telephone box", "phone box", "telephone booth", "call box"], layers, mount="ground", setting=("town", "street"),
                mats={"Bronze_door": (M("bronze", hollow=True), .4, .8), "Glass_door": (M("clear_glass"), .1, 0)},
                parts={"door": {"layers": ["Bronze_door", "Glass_door"], "joint": "hinge", "pivot": [-.41, .14, .48], "axis": [0, 1, 0]}})


@design("architecture/street/street_ticket_booth")
def ticket():
    li, br, gl, gr, ab, rf = [], [], [], [], [], []
    def out(g):  # rectangle with cut front corners
        return [(-1.0-g, -.75-g), (1.0+g, -.75-g), (1.0+g, .45+g*.4), (.7+g*.4, .75+g), (-.7-g*.4, .75+g), (-1.0-g, .45+g*.4)]
    gr.append(prism("plinth", out(.07), 0, .18, GRANITE))
    li += [shell("base", out(0), out(-.14), .16, 1.05, LIME)]
    li += [shell("back", out(-.001), out(-.14), 1.0, 2.2, LIME), slab("open", 2.4, 1.0, 2.3, -.45, 1.2, LIME_D, mode="sub")]
    li.append(box("course", [0, .6, 0], [2.3, .012, 1.8], LIME_D, mode="seam", blend=.012))
    br += [shell("sill", out(.09), out(-.12), 1.02, 1.12, BRZ), shell("head", out(.02), out(-.12), 2.12, 2.24, BRZ)]
    pts = out(-.045)
    for i in (1, 2, 3, 4, 5):
        p, q = pts[i], pts[(i+1) % 6]
        front = i == 3
        if i in (1, 5):
            p, q = ((p[0], -.45), q) if i == 1 else (p, (q[0], -.45))
        def gk(L, front=front):
            return [slab("g", L, 1.1, 2.14, -.02, .0, GL)] + ([disc("speak", [0, 1.6, -.01], .11, .1, GL, mode="sub"), slab("slot", .46, 1.05, 1.22, -.1, .1, GL, mode="sub")] if front else [])
        gl.append(face(f"glass{i}", p, q, gk))
        def fk(L, front=front):
            k = [grp("jamb", [slab("p", .07, 1.1, 2.14, -.05, .04, BRZ, x=L/2-.02)], mirror="x")]
            if front:
                k += [zring("speak", [0, 1.6, -.01], .11, .022, ABRASS), slab("tray", .56, 1.08, 1.16, -.05, .14, ABRASS), slab("slot", .42, 1.12, 1.2, -.02, .1, BRZ_D, mode="sub")]
            return k
        br.append(face(f"frame{i}", p, q, fk))
    br.append(grp("brk", [slab("a", .08, .78, 1.04, .72, .86, BRZ, x=.55), slab("b", .08, .9, 1.04, .84, .94, BRZ, x=.55)], mirror="x"))
    br += [shell("frieze", out(.04), out(-.12), 2.22, 2.6, BRZ_D)]
    ep = out(.04)
    for i in range(6):
        def zk(L):
            n = max(1, int(L/.34))
            w = L/n
            return [grp("zz", [bar("a", (-w/2, 2.28), (0, 2.54), .05, .06, ABRASS, z=.01, ext=.04), bar("b", (0, 2.54), (w/2, 2.28), .05, .06, ABRASS, z=.01, ext=.04),
                               bar("c", (-w/2, 2.54), (0, 2.28), .035, .05, ABRASS, z=.01, ext=.03), bar("d", (0, 2.28), (w/2, 2.54), .035, .05, ABRASS, z=.01, ext=.03)], repeat=lin(n, sx=round(w, 4)))]
        ab.append(face(f"zig{i}", ep[i], ep[(i+1) % 6], zk))
    ab += [shell("lip_lo", out(.09), out(-.02), 2.2, 2.28, ABRASS), shell("lip_hi", out(.09), out(-.02), 2.55, 2.63, ABRASS)]
    rf += [prism("roof", out(.1), 2.62, 2.8, "#8b8d8c"), prism("tray", out(-.02), 2.73, 2.9, "#777979", mode="sub")]
    br.append(prism("ceil", out(-.1), 2.5, 2.63, BRZ_D))
    return made("Mass: an empty ticket booth with cut front corners: granite plinth, limestone base and back wall, glass on the front and both sides over a bronze sill, a round speaking hole and a money slot with a tray, a zigzag brass frieze and a flat leaded roof with a raised edge.",
                "ticket_booth", ["ticket office", "box office", "booth", "kiosk", "cashier booth"], [("Limestone", li), ("Bronze", br), ("Glass", gl), ("Granite", gr), ("Brass", ab), ("Lead", rf)],
                mount="ground", setting=("town", "theatre"), mats={**HOLLOW, "Lead": (M("lead", hollow=True), .6, .5)})


# ================================================================ stairs
@design("architecture/stairs_balconies/stairs_grand_deco")
def grand_stair():
    li, br = [], []
    n, rise, run_ = 14, .17, .3
    z0 = n*run_/2
    for i in range(n):
        li.append(slab(f"step{i}", 3.0, 0, rise*(i+1), -z0, z0-i*run_, LIME))
    for i in range(2):
        li += [slab(f"curtail{i}", 3.4, 0, rise*(i+1), z0-(i+1)*run_-.02, z0-i*run_+.02, LIME), grp(f"ends{i}", [cyl("e", [1.7, rise*(i+1)/2, z0-i*run_-.14], .16, rise*(i+1), LIME)], mirror="x")]
    ang = math.degrees(math.atan2(rise, run_))
    H = n*rise
    za, zb = z0-2*run_, -z0+.05           # rail from the third step to the head
    ya, yb = .34, H
    def wall():
        k = [slab("w", .34, 0, H+.1, -z0-.02, za+.25, LIME, x=1.66)]
        ln = math.hypot(za-zb, yb-ya)+4
        th = math.radians(ang)
        k.append(box("slope", [1.66, round((ya+yb)/2+.2+1.5*math.cos(th), 4), round((za+zb)/2+1.5*math.sin(th), 4)], [.6, 3.0, round(ln, 4)], LIME, mode="sub", rotate=[round(ang, 3), 0, 0]))
        k.append(box("cope", [1.66, round((ya+yb)/2+.2, 4), round((za+zb)/2, 4)], [.4, .1, round(math.hypot(za-zb, yb-ya)+.3, 4)], LIME, rotate=[round(ang, 3), 0, 0]))
        k.append(box("joint", [1.66, .42, 0], [.5, .012, 5.0], LIME_D, mode="seam", blend=.012, repeat=lin(ny=4, sy=.5)))
        return k
    li.append(grp("walls", wall(), mirror="x"))
    hb, ht = .2, 1.1
    ln = math.hypot(za-zb, yb-ya)
    mid = lambda up: [1.66, round((ya+yb)/2+up, 4), round((za+zb)/2, 4)]
    rails = [box("hand", mid(ht), [.13, .1, round(ln+.1, 4)], ABRASS, round=.3, rotate=[round(ang, 3), 0, 0]),
             box("sub", mid(ht-.16), [.06, .05, round(ln, 4)], BRZ, rotate=[round(ang, 3), 0, 0]),
             box("low", mid(hb+.07), [.09, .06, round(ln, 4)], BRZ, rotate=[round(ang, 3), 0, 0])]
    for i in range(1, 16):
        t = i/16
        y = ya+(yb-ya)*t; z = za+(zb-za)*t
        rails.append(box(f"bal{i}", r5([1.66, y+(hb+ht)/2, z]), r5([.045, ht-hb, .045 if i % 4 else .09]), BRZ))
    br.append(grp("rails", rails, mirror="x"))
    newel = []
    for k, (z, y) in enumerate(((za+.06, .34), (zb, H))):
        newel += [slab(f"foot{k}", .28, y-.05, y+.3, z-.14, z+.14, BRZ, x=1.66), slab(f"shaft{k}", .18, y+.25, y+1.2, z-.09, z+.09, BRZ, x=1.66),
                  slab(f"cap{k}", .28, y+1.18, y+1.28, z-.14, z+.14, BRZ, x=1.66), slab(f"cap2{k}", .2, y+1.26, y+1.36, z-.1, z+.1, BRZ, x=1.66),
                  box(f"flute{k}", r5([1.66, y+.72, z+.09]), [.05, .7, .05], BRZ_D, mode="sub")]
    br.append(grp("newels", newel, mirror="x"))
    br.append(grp("newel_foot", [slab("p", .3, 0, .4, za+.06-.15, za+.06+.15, BRZ, x=1.66)], mirror="x"))
    return made("Mass: a broad stair of fourteen limestone steps 3 m wide, the lowest two running past in rounded ends, between two sloped limestone string walls; bronze rails with square balusters, a brass handrail and stepped newel posts at foot and head.",
                "stairs", ["grand staircase", "stair", "entrance stairs", "lobby stairs", "steps"], [("Limestone", li), ("Bronze", br)], mount="ground", setting=("town", "palace"))


@design("architecture/stairs_balconies/stairs_spiral_bronze")
def spiral():
    br, tr, ab = [], [], []
    n, rise, da = 18, .2, 22.5
    R = 1.35
    br += [cyl("pole", [0, 2.3, 0], .13, 4.6, BRZ), cyl("base", [0, .07, 0], .36, .14, BRZ), cyl("base2", [0, .2, 0], .25, .16, BRZ)]
    pt = lambda deg, r: (r*math.sin(math.radians(deg)), r*math.cos(math.radians(deg)))
    for i in range(n):
        a = i*da
        y = rise*(i+1)
        corners = [pt(a+13, .08), pt(a+13, R), pt(a-13, R), pt(a-13, .08)]
        tr.append(prism(f"tread{i}", corners, y-.07, y, "#8d9298"))
        br.append(cyl(f"hubring{i}", r5([0, y-.07, 0]), .18, .09, BRZ))
        for j, off in enumerate((-7, 4)):
            x, z = pt(a+off, R-.06)
            h = y + rise*off/da
            br.append(cyl(f"bal{i}_{j}", r5([x, (y-.05+h+.95)/2, z]), .026, h+.95-y+.05, BRZ))
    def helix(name, r, up, th, a0, a1, c, step=30):
        m = int(round((a1-a0)/step))
        return {"name": name, "points": [r5([*(lambda p: (p[0], rise*(1+(a0+(a1-a0)*k/m)/da)+up, p[1]))(pt(a0+(a1-a0)*k/m, r)), th]) for k in range(m+1)], "color": c, "blend": 0, "curvature": 1}
    end = (n-1)*da
    ab.append(helix("hand", R-.06, .98, .055, -10, end+10, ABRASS, 22.5*((end+20)/(22.5*17))))
    br.append(helix("string", R-.01, -.1, .06, -6, end+6, BRZ, (end+12)/17))
    top = rise*n
    # landing: a quarter turn past the last tread, with a rail round it
    a = n*da
    corners = [pt(a+80, .08), pt(a+80, R+.02), pt(a+33, R+.14), pt(a-13, R+.02), pt(a-13, .08)]
    tr.append(prism("landing", corners, top+rise-.09, top+rise, "#8d9298"))
    yl = top+rise
    ring_ = [pt(a-8, R-.06), pt(a+33, R+.05), pt(a+76, R-.06), pt(a+76, .1)]
    for s, (p, q) in enumerate(zip(ring_, ring_[1:])):
        br.append(rod(f"lr{s}", [p[0], yl+.98, p[1]], [q[0], yl+.98, q[1]], .05, BRZ))
        for k in range(5):
            x, z = p[0]+(q[0]-p[0])*k/4, p[1]+(q[1]-p[1])*k/4
            br.append(cyl(f"lp{s}{k}", r5([x, yl+.48, z]), .03 if k % 4 else .05, 1.02, BRZ))
    br.append(cyl("cap", [0, 4.66, 0], .18, .14, BRZ))
    return made("Mass: a spiral stair round a bronze newel pole: eighteen wedge treads rising 20 cm each through one turn and more, two balusters on each, a brass handrail and a bronze string winding with them, a railed landing at the top.",
                "stairs", ["spiral stair", "spiral staircase", "winding stair", "helix stairs"], [("Bronze", br), ("Iron", tr), ("Brass", ab)], mount="ground", setting=("town", "library"))


@design("architecture/stairs_balconies/fire_escape")
def fire_escape():
    st, tr = [], []
    y, P = .6, 3.5              # landing top, storey pitch
    W, Dp = 1.6, 1.3
    st += [slab("back", 2*W, y-.12, y, 0, .09, STEEL_), slab("front", 2*W, y-.12, y, Dp-.09, Dp, STEEL_), grp("ends", [slab("e", .09, y-.12, y, 0, Dp, STEEL_, x=W-.045)], mirror="x")]
    hole = (-.5, 1.25, .6, 1.22)     # where the flight from below arrives
    def bars_(n_, x0, x1, z0, z1):
        m = max(1, int((x1-x0)/.14))
        return grp(n_, [box("b", r5([(x0+x1)/2, y-.04, (z0+z1)/2]), r5([.06, .05, z1-z0]), STEEL_D, repeat=lin(m, sx=round((x1-x0)/m, 4)))])
    tr += [bars_("deck_back", -W, W, .04, hole[2]), bars_("deck_left", -W, hole[0], hole[2]-.02, Dp-.04), bars_("deck_right", hole[1], W, hole[2]-.02, Dp-.04),
           slab("trim", hole[1]-hole[0]+.06, y-.08, y-.005, hole[2]-.05, hole[2]+.01, STEEL_D, x=(hole[0]+hole[1])/2),
           grp("trim_ends", [slab("a", .06, y-.08, y-.005, hole[2], Dp, STEEL_D, x=hole[0]), slab("b", .06, y-.08, y-.005, hole[2], Dp, STEEL_D, x=hole[1])])]
    st.append(slab("mid", 2*W, y-.12, y-.06, .28, .34, STEEL_))
    zr = Dp-.045
    st += [slab("rail", 2*W, y+.95, y+1.03, Dp-.09, Dp, STEEL_), slab("rail2", 2*W, y+.12, y+.17, Dp-.07, Dp-.02, STEEL_),
           box("bal", [0, y+.5, zr], [.045, 1.0, .045], STEEL_, repeat=lin(17, sx=.1875))]
    st.append(grp("side", [slab("rail", .09, y+.95, y+1.03, 0, Dp, STEEL_, x=W-.045), slab("rail2", .05, y+.12, y+.17, 0, Dp, STEEL_, x=W-.045),
                           box("bal", [W-.045, y+.5, .63], [.045, 1.0, .045], STEEL_, repeat=lin(nz=6, sz=.2)), slab("post", .09, y-.1, y+1.08, Dp-.09, Dp, STEEL_, x=W-.045)], mirror="x"))
    st.append(grp("brackets", [slab("wall", .09, 0, y, 0, .07, STEEL_, x=W-.2), rod("strut", [W-.2, .07, .04], [W-.2, y-.08, Dp-.1], .05, STEEL_), slab("arm", .09, y-.16, y-.08, 0, Dp-.05, STEEL_, x=W-.2)], mirror="x"))
    x0, x1 = -1.35, 1.2
    steps = 14
    dx, dy = (x1-x0)/steps, P/steps
    for i in range(1, steps):
        tr.append(box(f"tread{i}", r5([x0+dx*i, y+dy*i-.03, .91]), [.26, .05, .6], STEEL_D))
    for k, z in enumerate((.62, 1.2)):
        st.append(bar(f"stringer{k}", (x0, y-.02), (x1, y+P-.02), .13, .06, STEEL_, z=z, ext=.1))
    st.append(bar("hand", (x0, y+.95), (x1, y+P+.95), .06, .07, STEEL_, z=1.2))
    for i in (0, 2, 4, 6, 8, 10, 12, 14):
        st.append(box(f"fpost{i}", r5([x0+dx*i, y+dy*i+.47, 1.2]), [.045, .95, .045], STEEL_))
    return made("Mass: one storey of an iron fire escape on a flat back: a barred landing with rails on three sides on strut brackets, and a flight of open treads rising 3.5 m to the next landing, whose opening sits where it arrives. Repeats upward at a 3.5 m pitch.",
                "fire_escape", ["iron stairs", "escape ladder", "metal stairs", "outside stairs"], [("Steel", st), ("Iron", tr)], mount="wall", setting=("town", "factory"), style=("industrial",))


# ================================================================ bridges and monuments
@design("architecture/bridges/walkway_mezzanine_bridge")
def footbridge():
    br, dk = [], []
    L, y, hw = 6.0, 2.4, 1.1
    br.append(grp("girders", [slab("g", L, y-.28, y-.02, hw-.14, hw, BRZ), slab("flange", L, y-.3, y-.22, hw-.18, hw+.04, BRZ), slab("top", L, y-.07, y+.02, hw-.16, hw+.05, BRZ),
                              box("stud", [0, y-.14, hw], [.09, .2, .06], BRZ_D, repeat=lin(11, sx=.5))], mirror="z"))
    br.append(box("joists", [0, y-.18, 0], [.12, .16, 2*hw-.2], BRZ_D, repeat=lin(7, sx=.9)))
    dk.append(slab("deck", L, y-.08, y+.03, -hw+.1, hw-.1, "#9a9a94"))
    dk.append(box("plank", [0, y+.03, 0], [.015, .04, 2.2], "#77776f", mode="sub", repeat=lin(9, sx=.6)))
    z = hw-.07
    rail = [slab("hand", L, y+1.0, y+1.09, z-.06, z+.06, BRZ), slab("sub", L, y+.82, y+.86, z-.025, z+.025, BRZ), slab("low", L, y+.14, y+.19, z-.025, z+.025, BRZ)]
    for i, x in enumerate((-3.0, -1.5, 0, 1.5, 3.0)):
        rail += [slab(f"post{i}", .16, y, y+1.12, z-.08, z+.08, BRZ, x=x), slab(f"cap{i}", .2, y+1.11, y+1.18, z-.1, z+.1, BRZ, x=x)]
    for i, x in enumerate((-2.25, -.75, .75, 2.25)):
        rail.append(grp(f"bay{i}", [grp("v", [box("u", [0, y+.5, z], [.04, .68, .04], BRZ)], repeat=lin(3, sx=.17), at=[-.46, 0, 0]),
                                    grp("v2", [box("u", [0, y+.5, z], [.04, .68, .04], BRZ)], repeat=lin(3, sx=.17), at=[.46, 0, 0]),
                                    bar("a", (-.2, y+.16), (.2, y+.84), .05, .045, ABRASS, z=z), bar("b", (.2, y+.16), (-.2, y+.84), .05, .045, ABRASS, z=z),
                                    frame("m", -.2, .2, y+.16, y+.84, .045, z-.022, z+.022, BRZ)], at=[x, 0, 0]))
    br.append(grp("rails", [*rail, slab("ends", L, y-.4, y+1.3, -.5, hw+.3, BRZ, mode="intersect")], mirror="z"))
    legs = [slab("leg", .2, 0, y-.2, hw-.18, hw+.02, BRZ, x=2.3), slab("foot", .34, 0, .2, hw-.25, hw+.09, BRZ, x=2.3), slab("cap", .3, y-.42, y-.28, hw-.23, hw+.07, BRZ, x=2.3)]
    br.append(grp("legs", [*legs], mirror="xz"))
    br.append(grp("arches", [grp("a", [cyl("o", [1.45, 1.35, hw-.08], .85, .1, BRZ, axis="z"), cyl("i", [1.45, 1.35, hw-.08], .73, .3, BRZ, axis="z", mode="sub"),
                                       slab("q", .86, 1.35, y-.25, hw-.3, hw+.1, BRZ, x=1.83, mode="intersect")]),
                             ], mirror="xz"))
    br.append(grp("out_brace", [grp("a", [cyl("o", [2.3+.62, 1.55, hw-.08], .62, .09, BRZ, axis="z"), cyl("i", [2.3+.62, 1.55, hw-.08], .52, .3, BRZ, axis="z", mode="sub"),
                                          slab("q", .66, 1.55, y-.25, hw-.3, hw+.1, BRZ, x=2.3+.33, mode="intersect")])], mirror="xz"))
    br.append(grp("ties", [box("t", [2.3, 1.0, 0], [.1, .1, 2*hw-.2], BRZ)], mirror="x"))
    return made("Mass: a bronze footbridge 6 m long with square cut ends, so copies join: two girders with studs, a jointed deck, rails with posts every 1.5 m (half ones at the ends), upright bars and a crossed panel in each bay, four legs with arched braces.",
                "bridge", ["footbridge", "walkway", "mezzanine", "metal bridge", "catwalk"], [("Bronze", br), ("Concrete", dk)], mount="ground", mats={"Concrete": (M("concrete"), .8, 0)}, setting=("town", "factory"))


@design("architecture/bridges/skybridge")
def skybridge():
    li, br, gl = [], [], []
    W, y0, y1, hz = 9.0, 2.2, 5.0, 1.3
    li.append(grp("piers", [slab("p", .6, 0, 5.7, -hz-.25, hz+.25, LIME, x=4.7), slab("pl", .72, 0, .45, -hz-.31, hz+.31, LIME, x=4.7),
                            slab("cap", .72, 5.65, 5.95, -hz-.31, hz+.31, LIME, x=4.7),
                            grp("way", [slab("s", .9, -.1, 1.35, -.85, .85, LIME_D, x=4.7), cyl("h", [4.7, 1.35, 0], .85, .9, LIME_D, axis="x")], mode="sub"),
                            slab("door", .9, y0+.2, 4.35, -.85, .85, LIME_D, x=4.7, mode="sub")], mirror="x"))
    li += [slab("body", 8.9, y0, y1, -hz, hz, LIME), slab("cornice", 8.9, y1-.12, y1+.1, -hz-.14, hz+.14, LIME), slab("belt", 8.9, y0+.75, y0+.9, -hz-.08, hz+.08, LIME),
           slab("foot", 8.9, y0, y0+.16, -hz-.09, hz+.09, LIME), slab("hall", 9.4, y0+.2, y1+.3, -hz+.2, hz-.2, LIME_D, mode="sub")]
    xs = [g+d for g in (-2.9, 0, 2.9) for d in (-.72, 0, .72)]
    li += [round_arch(f"win{i}", x, y0+1.05, 3.85, .26, -hz-.3, hz+.3, LIME_D, mode="sub") for i, x in enumerate(xs)]
    for s in (1, -1):
        gl.append(slab(f"glass{s}", 8.8, y0+1.0, 4.2, s*(hz-.13)-.02, s*(hz-.13)+.02, GL_D))
    br.append(grp("mullions", [box("m", [x, 3.65, hz-.11], [.04, 1.0, .05], BRZ) for x in xs] + [slab("t", 8.6, 3.83, 3.88, hz-.14, hz-.09, BRZ)], mirror="z"))
    li.append(grp("pil", [box("p", [x, 3.55, hz+.02], [.26, 2.8, .16], LIME) for x in (-4.35, -1.45, 1.45, 4.35)] +
                  [box(f"r{i}", [x+d, 3.55, hz+.11], [.05, 2.8, .06], LIME) for i, (x, d) in enumerate((x, d) for x in (-1.45, 1.45) for d in (-.07, .07))], mirror="z"))
    br.append(grp("fret", [box("a", [0, 4.6, hz+.02], [.04, .5, .06], BRZ, rotate=[0, 0, 28], repeat=lin(26, sx=.33)), box("b", [0, 4.6, hz+.02], [.04, .5, .06], BRZ, rotate=[0, 0, -28], repeat=lin(26, sx=.33)),
                           slab("lo", 8.6, 4.34, 4.4, hz-.02, hz+.07, BRZ), slab("hi", 8.6, 4.8, 4.86, hz-.02, hz+.07, BRZ)], mirror="z"))
    # glass barrel roof
    R, cy = 1.75, y1+.05-1.75*math.cos(math.asin(1.15/1.75))
    def band(n_, x, w, ro, ri, c):
        return grp(n_, [cyl("o", [x, cy, 0], ro, w, c, axis="x"), cyl("i", [x, cy, 0], ri, w+.3, c, axis="x", mode="sub"), slab("up", w+.5, y1+.05, y1+1.6, -1.5, 1.5, c, x=x, mode="intersect")])
    gl.append(band("vault", 0, 8.8, R, R-.05, GL))
    for i, x in enumerate((-4.35, -2.9, -1.45, 0, 1.45, 2.9, 4.35)):
        br.append(band(f"rib{i}", x, .14, R+.07, R-.08, ABRASS))
    br.append(slab("ridge", 8.9, cy+R-.02, cy+R+.08, -.07, .07, ABRASS))
    br.append(grp("arches", [cyl("o", [0, -3.3, hz-.15], 5.75, .14, BRZ, axis="z"), cyl("i", [0, -3.3, hz-.15], 5.5, .4, BRZ, axis="z", mode="sub"),
                             slab("u", 8.9, .9, y0+.05, -2, 2, BRZ, mode="intersect")], mirror="z"))
    br.append(grp("spandrel", [slab("s", .08, max(.9, -3.45+math.sqrt(5.6**2-x*x)), 2.22, hz-.19, hz-.11, BRZ, x=x) for x in (3.3, 3.8, 4.25)], mirror="xz"))
    return made("Mass: a closed bridge between two limestone end piers, hollow from end to end with a door opening in each pier: arched windows in threes between ribbed pilasters, a bronze fret under the cornice, a glass barrel roof with brass ribs, a bronze arch brace underneath.",
                "bridge", ["skybridge", "covered bridge", "sky walkway", "footbridge", "enclosed walkway"], [("Limestone", li), ("Bronze", br), ("Glass", gl)], mount="ground", mats=HOLLOW)


@design("architecture/bridges/bridge_stone_deco")
def stone_bridge():
    li, gr = [], []
    L, hz, H = 9.0, 1.7, 4.4
    ri, ys = 2.5, 1.2
    li += [slab("body", L-.3, 0, H, -hz, hz, LIME),
           grp("opening", [slab("s", 2*ri, -.2, ys, -hz-.6, hz+.6, LIME_D), cyl("h", [0, ys, 0], ri, 2*hz+1.2, LIME_D, axis="z")], mode="sub")]
    li.append(arch_ring("ring", ri, ri+.5, 2*hz+.14, LIME, stones=13, key=1.0, steps=0, at=(0, ys, 0)))
    li.append(box("j", [0, .5, hz], [1.55, .025, .025], LIME_D, mode="sub", repeat=lin(2, 6, 1, 7.0, .6, 0)))
    li.append(box("jb", [0, .5, -hz], [1.55, .025, .025], LIME_D, mode="sub", repeat=lin(2, 6, 1, 7.0, .6, 0)))
    li.append(grp("ends", [slab("pier", .75, 0, H+1.05, -hz-.18, hz+.18, LIME, x=L/2-.375), slab("plinth", .85, 0, .6, -hz-.26, hz+.26, LIME, x=L/2-.425),
                           slab("band", .85, H-.2, H+.06, -hz-.26, hz+.26, LIME, x=L/2-.425), slab("cap", .85, H+1.02, H+1.3, -hz-.26, hz+.26, LIME, x=L/2-.425),
                           grp("flute", [box("f", [0, 3.3, hz+.18], [.09, .9, .09], LIME_D)], mode="sub", at=[L/2-.375, 0, 0], repeat=lin(2, sx=.22))], mirror="x"))
    li += [slab("deck_band", L-1.6, H-.06, H+.14, -hz-.15, hz+.15, LIME)]
    para = [slab("wall", L-1.4, H+.1, H+.95, hz-.3, hz, LIME), slab("cope", L-1.4, H+.92, H+1.1, hz-.36, hz+.07, LIME),
            slab("mid", .5, H+.1, H+1.2, hz-.36, hz+.08, LIME),
            grp("slots", [box("s", [0, H+.54, hz-.15], [.13, .52, .6], LIME_D)], mode="sub", at=[1.85, 0, 0], repeat=lin(10, sx=.29)),
            grp("slots2", [box("s", [0, H+.54, hz-.15], [.13, .52, .6], LIME_D)], mode="sub", at=[-1.85, 0, 0], repeat=lin(10, sx=.29))]
    li.append(grp("parapets", para, mirror="z"))
    gr.append(slab("road", L-1.4, H+.08, H+.18, -hz+.35, hz-.35, "#9b968a"))
    return made("Mass: a limestone bridge 9 m long with one round arch of wedge stones and a keystone, coursed abutments, tall end piers with flutes and caps, a slotted parapet on both sides and a granite roadway; flat square ends.",
                "bridge", ["stone bridge", "arch bridge", "road bridge", "deco bridge"], [("Limestone", li), ("Granite", gr)], mount="ground", setting=("town",))


@design("architecture/monuments/stairs_ziggurat_plinth")
def plinth_():
    li = []
    rise, tread, a0 = .3, .24, 1.8
    for i in range(6):
        a = a0-tread*i; y = rise*i
        li.append(box(f"step{i}", r5([0, y+rise/2, 0]), r5([2*a, rise+.001, 2*a]), LIME))
        li += four(f"joints{i}", [box("j", r5([0, y+rise/2, a]), [.018, rise-.0, .05], LIME_D, mode="sub", repeat=lin(int(2*a/.6)-(i % 2), sx=round(2*a/int(2*a/.6), 4)))], mode="sub")
    return made("Mass: a square stepped plinth of six even limestone steps on all four sides, each course jointed into blocks, flat on top.",
                "plinth", ["stepped plinth", "ziggurat base", "pedestal", "monument base", "stepped pyramid"], [("Limestone", li)], mount="ground", setting=("town",))


def write(name):
    path, f = D[name]
    cdir = ROOT / "art_deco" / path / "candidates"; cdir.mkdir(exist_ok=True)
    about, tags, layers = f()
    mine = [p for p in sorted(cdir.glob("c*.json")) if MARK in p.read_text(encoding="utf-8")]
    out = mine[0] if mine else cdir / f"c{max([int(p.stem[1:]) for p in cdir.glob('c*.json')], default=0)+1:02d}.json"
    text = json.dumps({"about": about+MARK, "tags": tags, "layers": layers})
    if not out.exists() or out.read_text(encoding="utf-8") != text:
        out.write_text(text, encoding="utf-8")
    print(f"art_deco/{path}:{out.stem}")


if __name__ == "__main__":
    for n in sys.argv[1:] or D:
        write(n)
