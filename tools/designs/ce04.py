"""CE04: redos (Latin American, Norse, First Nations, Native American) and Celtic household goods.
python tools/designs/ce04.py [id ...]   (writes the next free candidate, remembered in _scratch/ce04/numbers.json)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import Field, view, spl, R, euler
from ce03 import torus, rod, spl as tube

TYPES = {}
def design(path):
    def f(fn): TYPES[path.split("/")[-1]] = (path, fn); return fn
    return f
rd = lambda x: round(float(x), 4)
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

def tags(is_, aka, mount, layers, scale=1, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k, "layers": {a: (b if isinstance(b, dict) else {"material": b}) for a, b in layers.items()}}
    if scale != 1: t["scale"] = scale
    return t
def H_(m): return {"material": m, "hollow": True}

def ext(n, prof, c, axis="z", **k):
    """Mirror-symmetric outline [(y, half width)] extruded straight: a lathe stretched 10 times along z (or x). Clip its depth."""
    y0, y1 = prof[0][0], prof[-1][0]; m = (y0+y1)/2; at = k.pop("at", (0, 0, 0))
    return {"name": n, "brush": "lathe", "at": [at[0], rd(at[1]+m), at[2]], "size": [1, 1, 10] if axis == "z" else [10, 1, 1],
            "profile": [[rd(w), rd(y-m)] for y, w in prof], "color": c, "blend": 0, **k}
def interp(prof, y): return float(np.interp(y, [p[0] for p in prof], [p[1] for p in prof]))


# ================================================================ PART 1
@design("latin_american/props/travel/stirrup")
def stirrup():
    SIL, SILL, SILD, W, WD = "#9ea2a6", "#d0d3d6", "#666a6f", "#8a5530", "#54301b"
    outer = [(0, .136), (.008, .147), (.030, .153), (.065, .150), (.110, .132), (.160, .104), (.215, .080), (.270, .066), (.330, .060), (.386, .059)]
    inner = [(.028, .104), (.040, .120), (.062, .128), (.095, .119), (.160, .078), (.215, .054), (.270, .042), (.330, .037), (.440, .037)]
    depth = [(-.01, .075), (.05, .075), (.12, .066), (.22, .046), (.30, .034), (.45, .032)]
    band = grp("band", [ext("outer", outer, SIL), {**ext("inner", inner, SIL), "mode": "sub"}, ext("depth", depth, SIL, axis="x", mode="intersect")])
    ears = grp("ears", [cyl("disc", [.049, .386, 0], .033, .024, SIL, axis="x", round=.15), torus("ring", .019, .0046, SILL, at=[.0615, .386, 0], face="x"),
                        ball("rivet", [.062, .386, 0], [.014, .020, .020], SILL)], mirror="x")
    orn = []
    ys = np.linspace(.035, .325, 13)
    xo = lambda y: interp(outer, y)+.0015
    vine = [(xo(y), y, .022*math.sin(i*math.pi/2.6)*interp(depth, y)/.06, .0058) for i, y in enumerate(ys)]
    orn.append(tube("vine", vine, .0058, SILL))
    for i, y in enumerate(ys[1:-1:2]):
        s = -1 if i % 2 else 1; d = interp(depth, y)
        orn += [ball(f"leaf{i}", [rd(xo(y)), rd(y+.006), rd(s*d*.42)], [.011, .030, .017], SILL, rotate=[rd(38*s), 0, 0])]
    for sz in (1, -1):
        orn.append(tube(f"edge{sz}", [(xo(y)-.0012, y, sz*(interp(depth, y)-.0065), .0055) for y in np.linspace(.012, .345, 12)], .0055, SILL))
    orn = grp("chase", orn, mirror="x")
    wood = [grp("lining", [ext("o", [(y, w+.0005) for y, w in inner], W), {**ext("i", [(y+.004, w-.012) for y, w in inner], W), "mode": "sub"},
                           box("low", [0, .22, 0], [.4, .32, .3], W, mode="intersect"), ext("depth", [(y, d-.008) for y, d in depth], W, axis="x", mode="intersect")]),
            grp("tread", [box("plank", [0, .044, 0], [.228, .030, .152], W, round=.15), box("groove", [0, .060, 0], [.19, .007, .007], WD, mode="sub", repeat=lin(nz=3, sz=.042))]),
            cyl("bar", [0, .386, 0], .022, .100, W, axis="x", round=.1), box("bar_groove", [0, .386, 0], [.005, .07, .07], WD, mode="seam", blend=.004, repeat=lin(nx=2, sx=.052))]
    return ("Mass: one smooth bell-shaped iron band extruded from an outer and an inner outline, deep at the tread and narrowing to the top, ending in two round ears. Raised vine with leaves and edge beads on its broad outer sides. Added: wooden lining, flat grooved tread, turned wooden bar riveted through the ears.",
            tags("stirrup", ["saddle stirrup", "riding stirrup", "horse tack"], "surface", {"Metal": "iron", "Wood": "lumber"}, 2, setting=["farm"]),
            [L("Metal", [band, ears, orn], .35, .8), L("Wood", wood, .6)])


@design("latin_american/props/travel/satchel_tooled")
def satchel_tooled():
    LE, FL, LED, ST, IR = "#8c4a28", "#a25a31", "#5c2d18", "#7d3f20", "#a0a4a8"
    def body(g, c):
        return [box("mid", [0, .125, 0], [.325+g, .225+g, .112+g], c, round=.6),
                ball("belly", [0, .092, .010], [.375+g, .200+g, .160+g], c, blend=.055),
                box("upper", [0, .208, -.012], [.300+g, .128+g, .086+g], c, round=.75, blend=.045)]
    def floor(): return box("floor", [0, -.2, 0], [1, .4, 1], LE, mode="sub")
    flapo = [(.112, .030), (.116, .085), (.128, .130), (.150, .165), (.180, .182), (.230, .183), (.262, .170), (.285, .140), (.300, .09)]
    def part(n, g, c, clips): return grp(n, body(g, c)+clips)
    flap = part("flap", .018, FL, [ext("outline", flapo, FL, mode="intersect"), box("front", [0, .25, .25], [.6, .5, .60], FL, mode="intersect")])
    Ff, Fb = Field(body(.018, FL)), Field(body(0, LE))
    v = view((0, .15, 0))
    def on(F, x, y, lift=0.0):
        q, n = F.hit(*v(x, y-.15)); return q+n*lift
    edge = [(-.150, .250), (-.168, .206), (-.160, .166), (-.130, .134), (-.082, .118), (0, .114), (.082, .118), (.130, .134), (.160, .166), (.168, .206), (.150, .250)]
    lip = tube("lip", [(*on(Ff, x, y, -.001), .0095) for x, y in edge], .0095, LED)
    def line(F, n, pts, c=LED, r=.0048): return tube(n, [(*on(F, x, y, -.0012), r) for x, y in pts], r, c)
    def oval(F, n, cx, cy, a, b, c=LED, r=.0046): return line(F, n, [(cx+a*math.cos(t), cy+b*math.sin(t)) for t in np.linspace(0, 2*math.pi, 17)], c, r)
    tool = [oval(Ff, "medal", 0, .190, .040, .034), ball("boss", R(on(Ff, 0, .190)), [.026, .026, .014], LED)]
    for s in (1, -1):
        tool += [line(Ff, f"scroll{s}", [(s*x, y) for x, y in [(.050, .178), (.062, .204), (.056, .222), (.042, .218), (.046, .206)]]),
                 line(Ff, f"border{s}", [(s*x, y) for x, y in [(.020, .136), (.055, .140), (.062, .150)]]),
                 line(Ff, f"wing{s}", [(s*x, y) for x, y in [(.150, .235), (.150, .185), (.140, .160), (.124, .158), (.126, .172)]])]
    btool = [oval(Fb, "bmedal", 0, .062, .030, .030), ball("bboss", R(on(Fb, 0, .062)), [.020, .020, .013], LED)]
    for i in range(6):
        x, y = .046*cos(60*i), .062+.040*sin(60*i); btool.append(ball(f"bp{i}", R(on(Fb, x, y, -.002)), [.016, .016, .012], LED))
    straps, tails, metal = [], [], []
    for sx in (1, -1):
        x = sx*.100
        straps.append(part(f"strap{sx}", .034, ST, [box("w", [x, .25, .2], [.040, .31, .52], ST, mode="intersect")]))
        tails.append(part(f"tail{sx}", .018, ST, [box("w", [x, .075, .2], [.036, .085, .4], ST, mode="intersect", bevel=.45), floor()]))
        yb = .112; z = max(on(Ff, x, yb)[2], on(Fb, x, yb)[2])+.012
        metal.append(grp(f"buckle{sx}", [box("o", [0, 0, 0], [.062, .048, .016], IR, round=.25), box("i", [0, 0, 0], [.038, .026, .05], IR, mode="sub"),
                                         box("tongue", [0, -.004, .006], [.009, .042, .008], IR)], at=[x, yb, rd(z)]))
    loops = [grp("loops", [box("o", [0, 0, 0], [.052, .140, .032], ST, round=.55), box("i", [0, -.004, 0], [.09, .104, .012], LED, mode="sub", round=.4),
                           ball("stud", [0, .042, .015], [.018, .018, .010], LED)], at=[.096, .300, -.042], mirror="x")]
    seam = grp("welt", [box("z", [0, .15, 0], [.6, .5, .030], LED)], mode="seam", blend=.006)
    return ("Mass: a slumped leather bag, wide soft belly, narrower top, symmetric. A flap over the top and front with a thick rounded edge, two flat straps over it into buckles with pointed tails, two flat loops standing behind, low tooled medallions and scrolls, a welt round the sides.",
            tags("satchel", ["saddle bag", "leather bag", "tooled bag", "shoulder bag"], "ground", {"Leather": H_("leather"), "Leather_flap": "leather", "Metal": "iron"}, setting=["farm", "market"],
                 parts={"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .28, -.055], "axis": [1, 0, 0]}}),
            [L("Leather", [grp("bag", body(0, LE)+[floor(), seam]), *loops, *tails, *btool], .55), L("Leather_flap", [flap, lip, *straps, *tool], .5), L("Metal", metal, .35, .8)])


@design("latin_american/architecture/floors/tile_talavera")
def tile_talavera():
    CR, BL, BLD, E = "#eae2ca", "#2a4a8c", "#1c2f62", "#b9764c"
    s = .30; zf = .018; c = s/2
    paint, veins = [], []
    def leaf(n, x, y, ang, ln, wd, col=BL, to=None, z=.0006):
        """pointed petal from (x, y), heading ang (deg from up, clockwise), length ln."""
        mx, my = x+ln/2*sin(ang), y+ln/2*cos(ang)
        (to if to is not None else paint).append(almond(n, [rd(mx), rd(my+c), rd(zf+z-.003)], wd/2, ln/2, .006, col, rotate=[0, 0, rd(-ang)]))
    for k in range(4):
        a = 90*k
        P = lambda r, d=0: (r*sin(a+d), r*cos(a+d))
        leaf(f"lance{k}", *P(.030), a, .112, .036); leaf(f"mid{k}", *P(.052), a, .062, .007, CR, veins, .0016)
        for g in (1, -1):
            leaf(f"arm{k}{g}", *P(.052), a+g*42, .066, .024); leaf(f"tip{k}{g}", *P(.096), a+g*58, .046, .017)
            leaf(f"low{k}{g}", *P(.030), a+g*24, .050, .019)
        d = a+45
        leaf(f"diag{k}", *P(.028, 45), d, .066, .025); leaf(f"dv{k}", *P(.040, 45), d, .040, .006, CR, veins, .0016)
        cx, cy = math.copysign(c-.012, sin(d)), math.copysign(c-.012, cos(d))
        back = d+180
        leaf(f"cmain{k}", cx, cy, back, .082, .030); leaf(f"cv{k}", cx+.016*sin(back), cy+.016*cos(back), back, .050, .0065, CR, veins, .0016)
        for g in (1, -1):
            leaf(f"cside{k}{g}", cx, cy, back+g*30, .074, .022); leaf(f"cedge{k}{g}", cx, cy, back+g*47, .100, .017)
            paint.append(cyl(f"bud{k}{g}", [rd(cx+.090*sin(back+g*25)), rd(c+cy+.090*cos(back+g*25)), zf-.0025], .0085, .0062, BL, axis="z"))
    for i in range(8): leaf(f"ros{i}", .006*sin(45*i), .006*cos(45*i), 45*i, .024, .013, BL)
    paint += [grp("ring", [cyl("o", [0, c, zf-.0025], .039, .0062, BL, axis="z"), cyl("i", [0, c, zf-.0025], .030, .02, BL, axis="z", mode="sub")]),
              cyl("eye", [0, c, zf-.0022], .006, .0062, BLD, axis="z")]
    clip = box("clip", [0, c, zf], [s-.012, s-.012, .05], BL, mode="intersect")
    k = [box("body", [0, c, 0], [s, s, 2*zf], CR, round=.05), box("edge", [0, c, -.008], [s+.0015, s+.0015, .018], E),
         grp("glaze", paint+[clip]), grp("veins", veins)]
    return ("Mass: one square glazed tile with a terracotta edge, standing, face to +z. Inlaid flush: a four-fold blue floral pattern, fleurs to the sides, leaf sprays filling the corners, a rosette in the middle, all inside the square so tiles lie side by side.",
            tags("tile", ["talavera tile", "floor tile", "painted tile", "mexican tile", "ceramic tile"], "surface", {"Ceramic": "ceramic"}, 2, setting=["home", "church"]),
            [L("Ceramic", k, .25)])


def seg(n, p, q, w, t, c, over=.012):
    """Flat ribbon piece from p to q (3D): width w in the panel's plane, thickness t towards +z."""
    p, q = np.array(p, float), np.array(q, float); d = q-p; ln = np.linalg.norm(d); x = d/ln
    y = np.cross([0, 0, 1], x); y /= np.linalg.norm(y); z = np.cross(x, y)
    return {"name": n, "brush": "cube", "at": R((p+q)/2), "size": R([ln+over, w, t]), "color": c, "round": 0, "blend": 0, "rotate": euler(np.column_stack([x, y, z]))}


@design("norse/architecture/walls/panel_interlace")
def panel():
    WOOD, WOOD_L, WOOD_D, WOOD_G = "#7a4a2c", "#b07a48", "#3c2416", "#4a2d1b"
    W, H, T = 1.4, 2.0, .22
    NI, NJ, d = 6, 10, .144; x0, y0 = -NI*d/2, H/2-NJ*d/2
    seen, loops = set(), []
    for si in range(1, NI+NJ, 2):                     # start on the bottom edge and follow the mirror curve
        if si >= NI or (si, 0) in seen: continue
        i, j, di, dj, path = si, 0, 1, 1, []
        while True:
            path.append((i, j, di, dj)); seen.add((i, j))
            ni = -di if (i == 0 and di < 0) or (i == NI and di > 0) else di
            nj = -dj if (j == 0 and dj < 0) or (j == NJ and dj > 0) else dj
            i, j, di, dj = i+ni, j+nj, ni, nj
            if (i, j) == (si, 0) and len(path) > 2: break
        loops.append(path)
    def pos(i, j): return np.array([x0+i*d, y0+j*d])
    out = []; wd, th = .074, .030
    for li, path in enumerate(loops):
        n = len(path); pts = []
        edge = lambda i, j: i in (0, NI) or j in (0, NJ)
        def level(k):
            i, j, _, _ = path[k % n]; pi, pj = path[(k-1) % n][:2]
            slope = (i-pi)*(j-pj) > 0
            return .090 if slope == (i % 2 == 0) else .068
        for k in range(n):
            i, j = path[k][:2]
            if not edge(i, j): pts.append((*pos(i, j), level(k))); continue
            a, b, m = pos(*path[k-1][:2]), pos(*path[(k+1) % n][:2]), pos(i, j)
            za = level(k-1) if not edge(*path[k-1][:2]) else .079
            zb = level(k+1) if not edge(*path[(k+1) % n][:2]) else .079
            s, e = (a+m)/2 if not edge(*path[k-1][:2]) else (a+m)/2, (b+m)/2
            for u in np.linspace(0, 1, 6):
                p = (1-u)**2*s+2*u*(1-u)*(m+(m-(s+e)/2)*.25)+u*u*e
                pts.append((*p, (za+zb)/2))
        for k, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1])):
            if np.linalg.norm(np.array(p[:2])-q[:2]) < 1e-4: continue
            out.append(seg(f"r{li}_{k}", p, q, wd, th, WOOD_L, over=.020))
    front = grp("interlace", out, mirror="z")
    core = box("core", [0, H/2, 0], [W-.3, H-.3, .12], WOOD_G)
    stiles = box("stile", [W/2-.105, H/2, 0], [.21, H, T], WOOD, mirror="x")
    rails = [box("foot", [0, .12, 0], [W-.41, .24, T-.012], WOOD), box("head", [0, H-.12, 0], [W-.41, .24, T-.012], WOOD),
             grp("boards", [box("j", [0, 0, 0], [.014, .26, .4], WOOD_D)], at=[0, .12, 0], repeat=lin(4, 1, 1, .2, 0, 0), mode="seam", blend=.012),
             grp("boards2", [box("j", [0, 0, 0], [.014, .26, .4], WOOD_D)], at=[0, H-.12, 0], repeat=lin(4, 1, 1, .2, 0, 0), mode="seam", blend=.012)]
    pegs = grp("pegs", [grp("p", [ball("peg", [W/2-.105, y, T/2], [.07, .07, .045], WOOD_D) for y in (.12, H-.12)], mirror="x")], mirror="z")
    t = tags("wall", ["wall panel", "carved wall", "interlace", "knotwork panel", "hall wall"], "ground", {"Wood": {"material": "oak", "finish": ["carved"]}}, setting=["home", "town"],
             sockets={"left": {"joins": "wall", "at": [-W/2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [W/2, 0, 0], "dir": [1, 0, 0]}})
    return ("Mass: a framed oak wall panel, two stiles and two rails of short boards round a sunk dark field. Carved on both faces: a plait of broad flat ribbons, each unbroken, passing over and under in turn, rounded turns at the frame. Cut: board joints. Added: pegs.",
            t, [L("Wood", [core, stiles, *rails, pegs, front], .7)])


@design("norse/props/hardware/nails")
def nails():
    IR = ["#7b8188", "#696f76", "#868c93", "#70767d", "#808690"]
    O = np.array([0, .018]); ln = .275; metal = []
    for k, th in enumerate((-44, -22, 0, 22, 44)):
        u = np.array([sin(th), cos(th)]); c = IR[k]
        at = lambda s: [rd(O[0]+u[0]*s), rd(O[1]+u[1]*s), 0]
        metal += [box(f"shank{k}", at((.02+ln)/2), [.030, ln-.02, .030], c, cone=.72, rotate=[0, 0, rd(180-th)]),
                  grp(f"head{k}", [lathe("h", [0, 0, 0], [[0, -.012], [.026, -.010], [.038, -.002], [.037, .006], [.022, .016], [0, .019]], c),
                                   box("facet", [.040, .015, 0], [.02, .02, .09], c, mode="sub", rotate=[0, 0, 45])], at=at(ln+.006), rotate=[0, 0, rd(-th)])]
    wood = [box("block", [0, .038, 0], [.150, .076, .085], "#8a5a34", round=.18),
            box("band", [0, .034, 0], [.158, .020, .093], "#4a2f20", round=.2),
            box("grain", [0, .062, .043], [.12, .006, .01], "#4a2f20", mode="sub")]
    return ("Mass: a small wooden holder block. Added: five square tapered forged nails with domed heads, fanned flat to face +z, none crossing, their points sunk into the block.",
            tags("nail", ["nails", "iron nails", "spikes", "handful of nails"], "surface", {"Metal": "wrought_iron", "Wood": "oak"}, 3, setting=["workshop"]),
            [L("Metal", metal, .45, .8), L("Wood", wood, .7)])


@design("first_nations/props/ceremonial/copper_shield")
def copper_shield():
    CU, RIM, GR, CUD = "#b0683e", "#d28b58", "#6f8b6c", "#8d4d2c"
    prof = [(0, .222), (.05, .232), (.18, .212), (.34, .190), (.45, .188), (.55, .210), (.66, .258), (.74, .300), (.80, .332), (.87, .375)]
    def outline(n, g, t_, c, z=0, **k):
        p = [(y, w-g) for y, w in prof]
        return grp(n, [ext("sides", p, c), box("depth", [0, .45, z], [1, 1.2, t_], c, mode="intersect"),
                       cyl("top", [0, .31, z], .548-g, t_+.02, c, axis="z", mode="intersect"),
                       cyl("bottom", [0, .66, z], .66-g, t_+.02, c, axis="z", mode="intersect")], **k)
    plate = outline("plate", 0, .034, CU)
    rim = grp("rim", [outline("o", 0, .062, RIM), outline("i", .022, .2, RIM, mode="sub")])
    green = grp("border", [outline("o", .020, .040, GR), outline("i", .062, .2, GR, mode="sub")])
    ridge = grp("ridge", [grp("T", [box("bar", [0, .425, 0], [.60, .050, .064], RIM, round=.3), box("stem", [0, .212, 0], [.050, .43, .064], RIM, round=.3)]),
                          outline("within", .004, .2, RIM, mode="intersect")])
    return ("Mass: a plain copper plate with a curved flaring top, concave sides to a waist and a round foot. A green tinted border inside a raised rim; the raised T ridge: a bar at the waist and a stem down to the foot, on both faces.",
            tags("shield", ["copper", "ceremonial copper", "copper shield", "potlatch copper", "treasure plate"], "ground", {"Copper": H_("copper")}, setting=["home"]),
            [L("Copper", [plate, green, rim, ridge], .35, .85)])


@design("native_american/props/clothing/bag_bone_trim")
def bag_bone_trim():
    LEA, FLAP, DK, BONE, BR, CORD, ST = "#b97c45", "#9a5a2c", "#5a3018", "#eadfc0", "#c39a3c", "#7d4a28", "#e0bc86"
    def body(g, c):
        return [ball("belly", [0, .105, 0], [.245+g, .200+g, .092+g], c),
                box("base", [0, .100, 0], [.226+g, .184+g, .064+g], c, round=.7, blend=.035),
                box("upper", [0, .170, -.002], [.218+g, .128+g, .052+g], c, round=.55, blend=.035)]
    flap = grp("flap", body(.028, FLAP)+[box("cut", [0, .263, 0], [.5, .20, .5], FLAP, mode="intersect", round=.06)])
    Fb, Ff = Field(body(0, LEA)), Field(body(.028, FLAP))
    v = view((0, .11, 0))
    def surf(F, x, y): q, n = F.hit(*v(x, y-.11)); return q, n
    edge = [(x, .166) for x in (-.116, -.08, -.04, 0, .04, .08, .116)]
    lip = tube("lip", [(*(surf(Ff, x, y)[0]), .0052) for x, y in edge], .0052, DK)
    seam = [(-.103, .160), (-.108, .120), (-.108, .085), (-.098, .055), (-.075, .033), (-.042, .022), (0, .018), (.042, .022), (.075, .033), (.098, .055), (.108, .085), (.108, .120), (.103, .160)]
    pts = np.array(seam); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    stitches = []
    for i, a in enumerate(np.linspace(.004, s[-1]-.004, 24)):
        x, y = np.interp(a, s, pts[:, 0]), np.interp(a, s, pts[:, 1])
        dx, dy = np.interp(a+.004, s, pts[:, 0])-np.interp(a-.004, s, pts[:, 0]), np.interp(a+.004, s, pts[:, 1])-np.interp(a-.004, s, pts[:, 1])
        q, n = surf(Fb, x, y)
        stitches.append(box(f"st{i}", R(q), [.008, .014, .007], ST, rotate=[0, 0, rd(math.degrees(math.atan2(dy, dx)))], round=.5))
    drops = []
    lens = (.066, .084, .074, .094, .080, .100, .078, .092, .070, .086, .062)
    for i, ln in enumerate(lens):
        x = -.085+i*.017; top = .172
        z = max(surf(Fb, x, y)[0][2] for y in (.16, .13, .10, .085))+.0075
        h = ln/2
        drops.append(lathe(f"drop{i}", [rd(x), rd(top-h), rd(z)], [[0, -h], [.0040, -h*.75], [.0078, -h*.15], [.0082, h*.6], [.0062, h*.9], [0, h]], BONE))
    drops.append(box("thong", [0, .170, float(rd(surf(Fb, 0, .165)[0][2]+.005))], [.18, .010, .010], BONE, round=.5))
    q = surf(Ff, 0, .196)[0]
    button = [cyl("disc", [0, .196, rd(q[2]+.002)], .019, .012, BR, axis="z", round=.3), torus("ring", .010, .0032, BR, at=[0, .196, rd(q[2]+.008)])]
    strap = [tube("strap", [(-.110, .206, .004), (-.140, .180, .006), (-.150, .115, .012), (-.158, .050, .022), (-.125, .012, .030), (-.055, .008, .048), (0, .012, .050),
                            (.055, .008, .048), (.125, .012, .030), (.158, .050, .022), (.150, .115, .012), (.140, .180, .006), (.110, .206, .004)], .0062, CORD),
             grp("tabs", [box("tab", [.106, .206, 0], [.022, .030, .060], DK, round=.4)], mirror="x"),
             ball("knot", [.012, .012, .050], [.026, .018, .022], CORD)]
    return ("Mass: a pillowy leather bag. A thick flap over its top third with a straight lower edge. Added: long thin bone drops of uneven length close together under the edge, a brass button, stitches along the outer seam, a thin cord strap in soft curves.",
            tags("bag", ["leather bag", "satchel", "pouch", "shoulder bag"], "ground", {"Leather": H_("leather"), "Bone": "bone", "Metal": "brass", "Leather_cord": "leather"}, setting=["camp", "home"]),
            [L("Leather", [grp("bag", body(0, LEA)), flap, lip, *stitches], .75), L("Bone", drops, .4), L("Metal", button, .35, .85), L("Leather_cord", strap, .8)])


def smooth_profile(pts, n=21):
    """[(y, r)] corners -> n points on a smooth monotone-in-y curve."""
    ys = [p[0] for p in pts]; rs = [p[1] for p in pts]; out = []
    t = np.linspace(0, len(pts)-1, n)
    q = [2*ys[0]-ys[1]]+ys+[2*ys[-1]-ys[-2]]; w = [rs[0]]+rs+[rs[-1]]
    def cr(a, v):
        i = min(int(v), len(pts)-2); u = v-i; A, B, C, D = a[i:i+4]
        return .5*(2*B+(C-A)*u+(2*A-5*B+4*C-D)*u*u+(3*B-A-3*C+D)*u**3)
    for v in t:
        y, r = cr(q, v), cr(w, v)
        if out and y <= out[-1][0]+.001: continue
        out.append((y, max(r, 0)))
    return out


@design("celtic/props/tableware/flagon_bronze")
def flagon_bronze():
    B, BL, BD = "#93743f", "#bd9d5c", "#5a4424"
    prof = [(0, .083), (.016, .085), (.030, .062), (.045, .060), (.070, .096), (.108, .112), (.148, .102), (.185, .070), (.222, .049), (.275, .043), (.320, .050), (.338, .062)]
    P = smooth_profile(prof, 22)
    body = lathe("body", [0, 0, 0], [[rd(r), rd(y)] for y, r in P], B)
    bands = [torus(f"band{i}", rd(interp(P, y)), .0046, BL, at=[0, y, 0], face="y") for i, y in enumerate((.018, .066, .150, .232, .318))]
    spiral = []
    for i in range(9):
        y = .108; r0 = interp(P, y)
        spiral.append(grp(f"sp{i}", [torus("o", .030, .0046, BL, at=[0, y, r0-.004]), torus("m", .0145, .0040, BL, at=[0, y, r0+.0005]), ball("dot", [0, y, r0+.001], .012, BL)], rotate=[0, 40*i, 0]))
    spout = [tube("spout", [(-.030, .278, 0, .024), (-.058, .312, 0, .022), (-.082, .338, 0, .018), (-.106, .350, 0, .012)], .02, B),
             ball("spout_bore", [-.096, .362, 0], [.040, .024, .022], BD, mode="sub")]
    lid = [lathe("lid", [0, 0, 0], [[.064, .336], [.066, .344], [.048, .356], [.046, .366], [.036, .384], [.016, .394], [.008, .398], [.012, .408], [.006, .418], [0, .428]], B),
           torus("lid_band", .062, .0052, BL, at=[0, .343, 0], face="y"),
           box("thumb", [.066, .347, 0], [.040, .012, .024], B, round=.3)]
    h = [(.046, .322, 0, .012), (.082, .350, 0, .013), (.122, .332, 0, .0125), (.140, .285, 0, .0115), (.128, .228, 0, .0108), (.118, .180, 0, .0105), (.092, .140, 0, .012)]
    handle = [tube("handle", h, .012, BL), tube("curl", [(.118, .180, 0, .0095), (.142, .158, 0, .009), (.138, .138, 0, .008), (.122, .142, 0, .007)], .008, BL),
              # the beast on top of the handle, its muzzle on the lid
              ball("skull", [.083, .366, 0], [.044, .038, .036], BL), tube("muzzle", [(.078, .366, 0, .015), (.052, .366, 0, .010)], .012, BL),
              grp("face", [ball("eye", [.070, .375, .016], .009, BD), lathe("ear", [.092, .392, .012], [[.009, -.014], [.006, .002], [0, .018]], BL, rotate=[18, 0, -28]),
                           ], mirror="z"),
              ball("nose", [.050, .369, 0], .013, BD),
              ball("root", [.090, .140, 0], [.022, .038, .032], BL)]
    return ("Mass: a turned bronze flagon: a flaring foot, a full belly, a narrow neck. Added: a beaked spout, raised bands, nine ring spirals round the belly, a domed lid with a knop, and an S handle topped by a beast's head biting at the lid.",
            tags("jug", ["flagon", "bronze flagon", "ewer", "pitcher", "wine jug"], "surface", {"Bronze": H_("bronze"), "Bronze_lid": "bronze"}, setting=["tavern", "palace"],
                 parts={"lid": {"layers": ["Bronze_lid"], "joint": "hinge", "pivot": [.064, .345, 0], "axis": [0, 0, 1]}}),
            [L("Bronze", [body, *bands, *spiral, *spout, *handle], .3, .85), L("Bronze_lid", lid, .3, .85)])


@design("celtic/props/kitchen/quern")
def quern():
    ST, ST2, DK, W = "#8f8d84", "#9d9b91", "#57564f", "#8a5a34"
    rnd = random.Random(4)
    def chips(n, y, R_, c, m):
        out = []
        for i in range(m):
            a = 360*i/m+rnd.uniform(-12, 12); d = R_+rnd.uniform(.026, .036)
            out.append(box(f"{n}{i}", [rd(d*sin(a)), rd(y+rnd.uniform(-.04, .04)), rd(d*cos(a))], [.08, .08, .06], c, mode="sub", rotate=[rd(rnd.uniform(-20, 20)), rd(a+rnd.uniform(-15, 15)), rd(rnd.uniform(20, 70))]))
        return out
    def pits(n, y0, y1, R_, c, m):
        return [ball(f"{n}{i}", [rd(R_*sin(a)), rd(rnd.uniform(y0, y1)), rd(R_*cos(a))], rd(rnd.uniform(.012, .024)), c, mode="sub") for i, a in enumerate(rnd.uniform(0, 360) for _ in range(m))]
    low = [lathe("lower", [0, 0, 0], [[.212, 0], [.226, .008], [.232, .035], [.228, .088], [.214, .100]], ST), *chips("c", .045, .232, ST, 9), *pits("p", .02, .08, .232, DK, 22),
           cyl("spindle_hole", [0, .10, 0], .03, .03, DK, mode="sub")]
    up = [lathe("upper", [0, 0, 0], [[.196, .106], [.214, .114], [.219, .145], [.212, .195], [.196, .208]], ST2), *chips("u", .155, .219, ST2, 8), *pits("q", .12, .19, .219, DK, 20),
          cyl("dish", [0, .212, 0], .165, .022, ST2, mode="sub", round=.4), lathe("eye", [0, 0, 0], [[.022, .12], [.026, .17], [.050, .212]], DK, mode="sub"),
          torus("lip", .060, .010, ST2, at=[0, .198, 0], face="y")]
    pin = [cyl("spindle", [0, .11, 0], .017, .09, W, round=.2)]
    hand = [lathe("handle", [.150, 0, .045], [[.019, .17], [.021, .20], [.020, .28], [.025, .34], [.024, .37], [0, .385]], W),
            cyl("collar", [.150, .205, .045], .030, .016, W, round=.3)]
    return ("Mass: two round dressed millstones, the upper a little smaller, with a gap between. Cut: the dished top, the funnel eye, pecked pits and knocked-off flakes round both rims. Added: a wooden spindle and the upright turning peg near the edge.",
            tags("quern", ["hand mill", "millstone", "grinding stones", "grain mill", "rotary quern"], "ground", {"Stone": "stone", "Wood": "lumber", "Stone_upper": "stone", "Wood_upper": "lumber"}, setting=["home", "farm"],
                 parts={"runner": {"layers": ["Stone_upper", "Wood_upper"], "joint": "spin", "pivot": [0, .15, 0], "axis": [0, 1, 0]}}),
            [L("Stone", low, .9), L("Stone_upper", up, .9), L("Wood", pin, .65), L("Wood_upper", hand, .65)])


@design("celtic/props/kitchen/churn")
def churn():
    W, WL, WD, IR = "#8d5c34", "#a87444", "#4a2c18", "#55595e"
    prof = [(0, .222), (.10, .236), (.30, .228), (.55, .200), (.74, .176)]
    P = smooth_profile(prof, 18)
    barrel = [lathe("barrel", [0, 0, 0], [[rd(r), rd(y)] for y, r in P], W),
              grp("staves", [box("j", [0, 0, 0], [.008, .80, .13], WD)], at=[0, .37, 0], repeat=rad(16, .21), mode="seam", blend=.008),
              cyl("mouth", [0, .76, 0], .150, .10, WD, mode="sub")]
    lid = [cyl("lid", [0, .718, 0], .153, .034, WL, round=.15), box("lid_joint", [.055, .735, 0], [.008, .05, .4], WD, mode="seam", blend=.006, repeat=lin(nx=2, sx=.11)),
           lathe("boss", [0, 0, 0], [[.050, .73], [.046, .75], [.030, .765]], WL)]
    hoops = [grp(f"hoop{i}", [lathe("o", [0, 0, 0], [[rd(interp(P, y-.022)+.008), rd(y-.022)], [rd(interp(P, y)+.009), rd(y)], [rd(interp(P, y+.022)+.008), rd(y+.022)]], IR),
                              cyl("i", [0, y, 0], interp(P, y)-.02, .2, IR, mode="sub"),
                              ball("rivet", [0, y, rd(interp(P, y)+.008)], .020, IR)]) for i, y in enumerate((.085, .37, .63))]
    dash = [lathe("stick", [0, 0, 0], [[.022, .12], [.022, .98], [.027, 1.02], [.031, 1.06], [.028, 1.09], [0, 1.10]], WL),
            cyl("paddle", [0, .13, 0], .12, .035, WL, round=.2)]
    return ("Mass: a tapering staved tub, wider at the foot. Cut: the open mouth and the stave joints. Added: three riveted iron hoops, a sunk plank lid with a boss, and the long plunger with its turned grip standing through it.",
            tags("churn", ["butter churn", "plunger churn", "dairy churn", "barrel churn"], "ground", {"Wood": H_("oak"), "Metal": H_("iron"), "Wood_dasher": "lumber"}, setting=["farm", "home"],
                 parts={"dasher": {"layers": ["Wood_dasher"], "joint": "slide", "pivot": [0, .73, 0], "axis": [0, 1, 0]}}),
            [L("Wood", barrel+lid, .65), L("Metal", hoops, .4, .8), L("Wood_dasher", dash, .5)])


if __name__ == "__main__":
    memo = ROOT / "_scratch/ce04/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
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
