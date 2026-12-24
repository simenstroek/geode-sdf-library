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
    """Mirror-symmetric outline [(y, half width)] extruded straight along z (or x): a lathe of huge radius about a far-off axis, mirrored. Clip its depth."""
    C = 0.4; y0, y1 = prof[0][0], prof[-1][0]; m = (y0+y1)/2
    l = {"name": n+"_l", "brush": "lathe", "at": [-C, rd(m), 0] if axis == "z" else [0, rd(m), -C], "profile": [[rd(C+w), rd(y-m)] for y, w in prof], "color": c, "blend": 0}
    w = max(p[1] for p in prof); ex = [2*w, y1-y0+.004, .18] if axis == "z" else [.6, y1-y0+.004, 2*w]
    cl = {"name": n+"_b", "brush": "cube", "at": [0, rd(m), 0], "size": [rd(v) for v in ex], "color": c, "mode": "intersect", "round": 0, "blend": 0}
    return grp(n, [l, cl], mirror="x" if axis == "z" else "z", **k)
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
    xo = lambda y, z=0: math.sqrt((.4+interp(outer, y))**2-z*z)-.4-.0012
    vine = [(xo(y, z), y, z, .0055) for y, z in ((y, .022*math.sin(i*math.pi/2.6)*interp(depth, y)/.06) for i, y in enumerate(ys))]
    orn.append(tube("vine", vine, .0058, SILL))
    for i, y in enumerate(ys[1:-1:2]):
        s = -1 if i % 2 else 1; d = interp(depth, y)
        orn += [ball(f"leaf{i}", [rd(xo(y, d*.42)-.001), rd(y+.006), rd(s*d*.42)], [.011, .030, .017], SILL, rotate=[rd(38*s), 0, 0])]
    for sz in (1, -1):
        orn.append(tube(f"edge{sz}", [(xo(y, interp(depth, y)-.0065)-.002, y, sz*(interp(depth, y)-.0065), .0046) for y in np.linspace(.012, .345, 12)], .0046, SILL))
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
    LE, FL, LED, ST, IR = "#8c4a28", "#a25a31", "#723a1e", "#7d3f20", "#a0a4a8"
    def body(g, c):
        return [box("mid", [0, .125, 0], [.325+g, .225+g, .112+g], c, round=.6),
                ball("belly", [0, .092, .010], [.375+g, .200+g, .160+g], c, blend=.055),
                box("upper", [0, .208, -.012], [.300+g, .128+g, .086+g], c, round=.75, blend=.045)]
    def floor(): return box("floor", [0, -.2, 0], [1, .4, 1], LE, mode="sub")
    flapo = [(.112, .030), (.116, .085), (.128, .130), (.150, .165), (.180, .182), (.230, .183), (.262, .170), (.285, .140), (.300, .09)]
    def part(n, g, c, clips): return grp(n, body(g, c)+clips)
    flap = part("flap", .018, FL, [ext("outline", flapo, FL, mode="intersect"), box("front", [0, .21, .045], [.40, .25, .21], FL, mode="intersect")])
    Ff, Fb = Field(body(.018, FL)), Field(body(0, LE))
    v = view((0, .15, 0))
    def on(F, x, y, lift=0.0):
        q, n = F.hit(*v(x, y-.15)); return q+n*lift
    edge = [(-.150, .250), (-.168, .206), (-.160, .166), (-.130, .134), (-.082, .118), (0, .114), (.082, .118), (.130, .134), (.160, .166), (.168, .206), (.150, .250)]
    lip = tube("lip", [(*on(Ff, x, y, -.001), .0095) for x, y in edge], .0095, LED)
    def line(F, n, pts, c=LED, r=.0034): return tube(n, [(*on(F, x, y, -.0012), r) for x, y in pts], r, c)
    def oval(F, n, cx, cy, a, b, c=LED, r=.0034): return line(F, n, [(cx+a*math.cos(t), cy+b*math.sin(t)) for t in np.linspace(0, 2*math.pi, 17)], c, r)
    tool = [oval(Ff, "medal", 0, .192, .044, .030), oval(Ff, "medal_in", 0, .192, .020, .014), ball("boss", R(on(Ff, 0, .192, -.003)), [.012, .012, .012], LED)]
    for s in (1, -1):
        tool += [line(Ff, f"scroll{s}", [(s*x, y) for x, y in [(.048, .192), (.060, .212), (.074, .206), (.070, .194)]]),
                 line(Ff, f"scroll_b{s}", [(s*x, y) for x, y in [(.048, .192), (.060, .172), (.074, .178), (.070, .190)]]),
                 line(Ff, f"corner{s}", [(s*x, y) for x, y in [(.152, .210), (.146, .170), (.124, .145)]])]
    btool = [oval(Fb, "bmedal", 0, .062, .030, .030), ball("bboss", R(on(Fb, 0, .062)), [.020, .020, .013], LED)]
    for i in range(6):
        x, y = .044*cos(60*i), .062+.038*sin(60*i); btool.append(ball(f"bp{i}", R(on(Fb, x, y, -.003)), [.012, .012, .010], LED))
    straps, tails, metal = [], [], []
    for sx in (1, -1):
        x = sx*.100
        straps.append(part(f"strap{sx}", .034, ST, [box("w", [x, .24, .045], [.040, .29, .21], ST, mode="intersect")]))
        tails.append(part(f"tail{sx}", .018, ST, [box("w", [x, .075, .065], [.036, .085, .13], ST, mode="intersect", bevel=.45), floor()]))
        yb = .112; z = max(on(Ff, x, yb)[2], on(Fb, x, yb)[2])+.012
        metal.append(grp(f"buckle{sx}", [box("o", [0, 0, 0], [.062, .048, .016], IR, round=.25), box("i", [0, 0, 0], [.038, .026, .05], IR, mode="sub"),
                                         box("tongue", [0, -.004, .006], [.009, .042, .008], IR)], at=[x, yb, rd(z)]))
    loops = [grp("loops", [box("o", [0, 0, 0], [.066, .140, .026], ST, round=.45), box("i", [0, 0, 0], [.09, .100, .010], LED, mode="sub"),
                           box("stitch", [.022, .02, .013], [.005, .10, .005], LED, mode="sub", mirror="x")], at=[.096, .298, -.044], mirror="x")]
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
            out.append(seg(f"r{li}_{k}", p, q, wd, th, WOOD_D, over=.020))
            out.append(seg(f"f{li}_{k}", np.add(p, (0, 0, .004)), np.add(q, (0, 0, .004)), wd-.024, th, WOOD_L, over=.022))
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
        metal += [box(f"shank{k}", at((.02+ln)/2), [.035, ln-.02, .035], c, cone=.72, rotate=[0, 0, rd(180-th)]),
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
    edge = [(x, .167) for x in (-.108, -.075, -.04, 0, .04, .075, .108)]
    lip = tube("lip", [(*(surf(Ff, x, y)[0]), .0042) for x, y in edge], .0042, FLAP)
    seam = [(-.114, .150), (-.119, .115), (-.118, .080), (-.106, .048), (-.080, .026), (-.042, .014), (0, .011), (.042, .014), (.080, .026), (.106, .048), (.118, .080), (.119, .115), (.114, .150)]
    pts = np.array(seam); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    stitches = []
    for i, a in enumerate(np.linspace(.004, s[-1]-.004, 30)):
        x, y = np.interp(a, s, pts[:, 0]), np.interp(a, s, pts[:, 1])
        dx, dy = np.interp(a+.004, s, pts[:, 0])-np.interp(a-.004, s, pts[:, 0]), np.interp(a+.004, s, pts[:, 1])-np.interp(a-.004, s, pts[:, 1])
        q, n = surf(Fb, x, y)
        stitches.append(box(f"st{i}", R(q), [.0045, .010, .006], DK, rotate=[0, 0, rd(math.degrees(math.atan2(dy, dx))+35)], round=.5))
    drops = []
    lens = (.070, .092, .080, .104, .086, .110, .082, .100, .072)
    for i, ln in enumerate(lens):
        x = -.076+i*.019; top = .150
        z = max(surf(Fb, x, y)[0][2] for y in (.14, .10, .07, .045))+.006
        h = ln/2
        drops.append(lathe(f"drop{i}", [rd(x), rd(top-h), rd(z)], [[0, -h], [.0034, -h*.7], [.007, -h*.1], [.0077, h*.6], [.0055, h*.92], [0, h]], BONE))
        zt = float(surf(Ff, x, .168)[0][2])
        stitches.append(rod(f"thong{i}", [x, .170, zt-.004], [x, top-.008, z], .0036, DK))
        stitches.append(ball(f"bead{i}", [x, .151, rd(z)], .013, DK))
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
            a = 360*i/m+rnd.uniform(-12, 12); d = R_+rnd.uniform(.032, .040)
            out.append(box(f"{n}{i}", [rd(d*sin(a)), rd(y+rnd.uniform(-.04, .04)), rd(d*cos(a))], [.08, .08, .06], c, mode="sub", rotate=[rd(rnd.uniform(-20, 20)), rd(a+rnd.uniform(-15, 15)), rd(rnd.uniform(20, 70))]))
        return out
    def pits(n, y0, y1, R_, c, m):
        return [ball(f"{n}{i}", [rd(R_*sin(a)), rd(rnd.uniform(y0, y1)), rd(R_*cos(a))], rd(rnd.uniform(.008, .015)), c, mode="sub") for i, a in enumerate(rnd.uniform(0, 360) for _ in range(m))]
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
    W, WL, WD, IR = "#a8713f", "#c08c56", "#5a3620", "#5d6167"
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


# ================================================================ PART 2: Celtic household goods
def vprof(P): return [[rd(r), rd(y)] for y, r in P]
def turned(n, P, c, **k): return lathe(n, [0, 0, 0], vprof(P), c, **k)
def curve2(pts, m=8):
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(len(p)-1):
        A, B, C, D = q[i:i+4]
        for u in np.linspace(0, 1, m, endpoint=False): out.append(.5*(2*B+(C-A)*u+(2*A-5*B+4*C-D)*u*u+(3*B-A-3*C+D)*u**3))
    out.append(p[-1]); return out
def band_xy(n, pts, w, t, c, z=0, m=5):
    """Flat strap/bar following pts (x, y) in the front plane: width w, depth t, rounded joints."""
    P = curve2(pts, m); k = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        k.append(seg(f"s{i}", (*a, z), (*b, z), w, t, c, over=w*.15))
        k.append(cyl(f"k{i}", [rd(b[0]), rd(b[1]), z], w/2, t, c, axis="z"))
    return grp(n, k)


@design("celtic/props/tableware/tankard")
def tankard():
    W, WD, BR, BRL = "#96633a", "#4a2c18", "#9a8142", "#c3a960"
    P = smooth_profile([(0, .130), (.11, .124), (.22, .112), (.34, .103)], 10)
    body = [turned("tub", P, W), grp("staves", [box("j", [0, 0, 0], [.006, .40, .07], WD)], at=[0, .17, 0], repeat=rad(14, .12), mode="seam", blend=.006),
            cyl("bore", [0, .30, 0], .086, .32, WD, mode="sub")]
    hoops = []
    for i, y in enumerate((.070, .262)):
        hoops.append(grp(f"hoop{i}", [lathe("o", [0, 0, 0], [[rd(interp(P, y-.025)+.007), rd(y-.025)], [rd(interp(P, y+.025)+.007), rd(y+.025)]], BR),
                                      cyl("i", [0, y, 0], interp(P, y)-.012, .2, BR, mode="sub"),
                                      ball("rivet", [0, y, 0], .017, BRL, repeat=rad(5, interp(P, y)+.0075))]))
    handle = [band_xy("grip", [(.100, .285), (.150, .305), (.188, .275), (.192, .200), (.172, .120), (.142, .090), (.112, .085)], .032, .046, W),
              band_xy("thumb", [(.140, .300), (.160, .336), (.176, .348)], .024, .046, W),
              ball("peg", [.135, .298, .022], [.018, .018, .010], BRL)]
    return ("Mass: a staved wooden tub, wider at the foot, hollow. Cut: the bore and stave joints. Added: two riveted bronze hoops and a shaped flat wooden handle with a thumb rest.",
            tags("tankard", ["wooden tankard", "mug", "ale mug", "beer mug", "drinking cup"], "surface", {"Wood": H_("oak"), "Metal": H_("bronze")}, 2, setting=["tavern", "home"]),
            [L("Wood", body+handle, .6), L("Metal", hoops, .35, .85)])


@design("celtic/props/tableware/horn_drinking")
def horn_drinking():
    PALE, MID, BRN, DARK, CUT, IN = "#dcc79a", "#bda57c", "#7a6048", "#3c2e24", "#8a6e48", "#a8895c"
    pts = [(-.165, .010, .009), (-.115, .022, .014), (-.062, .052, .022), (-.012, .100, .031), (.030, .160, .041), (.055, .220, .049), (.068, .280, .055), (.072, .345, .060), (.072, .372, .061)]
    def part(n, a, b, c): return tube(n, [(x, y, 0, r) for x, y, r in pts[a:b+1]], .02, c)
    P = curve2([(x, y, r) for x, y, r in pts], 5)
    keys = [(0, DARK), (.10, DARK), (.45, MID), (.75, PALE), (1, PALE)]
    def shade(t): return "#%02x%02x%02x" % tuple(int(np.interp(t, [k[0] for k in keys], [int(k[1][i:i+2], 16) for k in keys])) for i in (1, 3, 5))
    horn = [*[tube(f"h{j}", [(v[0], v[1], 0, v[2]) for v in P[j*2:j*2+3]], .02, shade(j*2/(len(P)-1))) for j in range((len(P)-1)//2)],
            box("trim", [.072, .50, 0], [.3, .25, .3], PALE, mode="sub")]
    bore = [cyl("bore", [.072, .34, 0], .048, .10, IN, mode="sub", round=.5)]
    collar = [lathe("collar", [.072, 0, 0], [[.0605, .270], [.0635, .290], [.0655, .345], [.066, .362]], PALE),
              cyl("collar_in", [.072, .34, 0], .048, .12, IN, mode="sub"),
              torus("lip", .0615, .0065, PALE, at=[.072, .372, 0], face="y"), torus("cord_low", .0625, .0048, CUT, at=[.072, .278, 0], face="y"),
              torus("cord_high", .066, .0042, CUT, at=[.072, .354, 0], face="y")]
    for i in range(6):
        y = .317; r = .064
        sp = [((.004+.022*k/26)*math.cos(k/26*4*math.pi), y+(.004+.022*k/26)*math.sin(k/26*4*math.pi), r, .0035) for k in range(27)]
        collar.append(grp(f"sp{i}", [tube("s", sp, .0035, CUT)], at=[.072, 0, 0], rotate=[0, 60*i+20, 0]))
    horn_all = [grp("body", horn), *collar, *bore]
    return ("Mass: one curved tapering cow horn standing mouth up, pale at the mouth shading to a dark tip. Cut: the drinking mouth. Carved: a collar with cord borders and spirals, a rolled lip.",
            tags("horn", ["drinking horn", "mead horn", "ale horn", "horn cup", "feasting horn"], "held", {"Horn": H_("horn")}, setting=["tavern", "castle"]),
            [L("Horn", horn_all, .3)])


@design("celtic/props/lighting/lamp_clay")
def lamp_clay():
    C, CL, CD, SOOT = "#a95f3c", "#bd7049", "#7c3f24", "#3a281e"
    body = [turned("bowl", [(0, .052), (.010, .072), (.038, .102), (.066, .106), (.092, .088), (.108, .050), (.110, 0)], C),
            box("nozzle", [-.108, .055, 0], [.10, .062, .066], C, round=.55, blend=.024),
            cyl("nozzle_end", [-.155, .058, 0], .040, .062, C, round=.35, blend=.012),
            cyl("floor", [0, -.1, 0], .5, .2, C, mode="sub"),
            cyl("fill", [.010, .115, 0], .038, .08, SOOT, mode="sub", round=.2),
            cyl("wick", [-.157, .092, 0], .018, .05, SOOT, mode="sub"),
            box("channel", [-.095, .086, 0], [.075, .012, .010], CD, mode="sub")]
    add = [torus("fill_rim", .045, .009, CL, at=[.010, .107, 0], face="y"), torus("wick_rim", .024, .0075, CL, at=[-.157, .088, 0], face="y"),
           torus("handle", .030, .0115, C, at=[.128, .072, 0]), box("handle_root", [.102, .055, 0], [.040, .030, .030], C, round=.5, blend=.01)]
    for i in range(12):
        a = 30*i+15
        if 240 < a < 300: continue
        x, z = .010+.066*sin(a), .066*cos(a)
        add.append(torus(f"stamp{i}", .0100, .0034, CD, at=[rd(x), rd(float(np.interp(math.hypot(x, z), [.05, .086, .106], [.1085, .092, .066]))+.001), rd(z)], face="y", rotate=[rd(12*cos(a)), 0, rd(-12*sin(a))]))
    return ("Mass: a squat turned clay lamp with a long spout, flat foot. Cut: the fill hole in the middle, the wick hole at the spout tip, a channel between. Added: raised rims, a ring handle, stamped circles round the shoulder.",
            tags("lamp", ["oil lamp", "clay lamp", "pottery lamp", "light"], "surface", {"Clay": H_("terracotta")}, 2, setting=["home", "shrine"], contents="oil",
                 sockets={"flame": {"for": "fire", "at": [-.157, .088, 0], "size": .03}}),
            [L("Clay", body+add, .7)])


@design("celtic/props/kitchen/pot_clay")
def pot_clay():
    C, CL, CD = "#a45c39", "#b86d46", "#6f3822"
    P = smooth_profile([(0, .074), (.020, .092), (.065, .128), (.125, .142), (.180, .130), (.220, .100), (.240, .092), (.262, .098)], 20)
    body = [turned("belly", P, C), torus("rim", .098, .0135, CL, at=[0, .264, 0], face="y"), torus("foot", .070, .007, CL, at=[0, .007, 0], face="y"),
            cyl("mouth", [0, .25, 0], .080, .10, CD, mode="sub"), ball("inside", [0, .140, 0], [.235, .195, .235], CD, mode="sub")]
    handles = grp("handles", [band_loop("ear", [(.098, .236), (.140, .246), (.162, .218), (.155, .180), (.128, .165)], .0125, CL)], mirror="x")
    deco = [torus("line_hi", rd(interp(P, .190)-.0008), .0036, CD, at=[0, .190, 0], face="y"), torus("line_lo", rd(interp(P, .166)-.0008), .0036, CD, at=[0, .166, 0], face="y")]
    zz = []
    n = 26
    for i in range(n):
        a = 360*i/n; r = interp(P, .178)-.001
        zz.append(grp(f"z{i}", [box("d", [0, .178, r], [.0062, .028, .006], CD, rotate=[-18, 0, 40 if i % 2 else -40])], rotate=[0, rd(a), 0]))
    return ("Mass: a turned round-bellied clay pot with a short neck and rolled rim, hollow. Added: two ear handles from rim to shoulder, a foot ring, an incised zigzag band between two lines.",
            tags("pot", ["clay pot", "two handled pot", "cooking pot", "pottery jar", "storage pot"], "ground", {"Clay": H_("terracotta")}, setting=["home"]),
            [L("Clay", body+[handles]+deco+zz, .7)])

def band_loop(n, pts, r, c): return tube(n, [(x, y, 0, r) for x, y in pts], r, c)


@design("celtic/props/containers/basket_wicker")
def basket_wicker():
    from la04 import weave as wv, rope_path, rim_path, prism
    S1, S2, ST, BK, RM = "#c08a4c", "#aa763e", "#8f6232", "#6c4a28", "#b9854a"
    H = .235
    def shape(y):
        t = y/H; a = .150+.060*t**.6-.010*max(0, 1-y/.05)**2; b = a-.030; return a, b, b-.006
    kids = wv(shape, H, 13, 5, .0098, .0062, [S1, S1, S2], ST, BK)
    cuts = []
    for k in range(5):
        a_, b_, rc_ = shape(H*(k+.5)/5)
        cuts.append(prism(f"cav{k}", a_-.022, b_-.022, rc_-.020, max(.028, H*k/5), H*(k+1)/5+(.1 if k == 4 else .001), BK))
    a, b, rc = shape(H)
    rim = rope_path("rim", rim_path(a-.004, b-.004, rc, H+.004, 72), .0150, .0100, .034, RM, S2)
    arch = [(-(a-.010), H-.09, 0), (-(a-.006), H+.02, 0), (-(a-.030), H+.11, 0), (-.090, H+.185, 0), (0, H+.210, 0), (.090, H+.185, 0), (a-.030, H+.11, 0), (a-.006, H+.02, 0), (a-.010, H-.09, 0)]
    handle = rope_path("handle", [np.array(p) for p in curve2(arch, 8)], .0135, .0095, .032, RM, S2)
    wrap = grp("wraps", [torus("w", .020, .0065, S2, at=[a-.008, H+.035, 0], face="y", rotate=[0, 0, -8])], mirror="x")
    return ("Mass: a round-oval willow basket swelling to the top, hollow. Added: thin strands woven over and under upright stakes, a thick twisted rim, one twisted arch handle bound at the roots.",
            tags("basket", ["wicker basket", "shopping basket", "woven basket", "willow basket"], "ground", {"Wicker": H_("wicker")}, setting=["home", "market"]),
            [L("Wicker", kids+[grp("cav", cuts, mode="sub")]+rim+handle+[wrap], .85)])


@design("celtic/props/workshop/spindle")
def spindle():
    W, WD, ST, STD, TH, THD = "#8a5834", "#54331d", "#a9a294", "#77716a", "#d6c49a", "#b39d72"
    shaft = [turned("shaft", [(0, 0), (.012, .0055), (.060, .0095), (.180, .0105), (.300, .0095), (.335, .0075), (.350, .009), (.362, 0)], W),
             torus("nock", .0085, .0028, WD, at=[0, .340, 0], face="y")]
    whorl = [turned("stone", [(.248, .018), (.254, .044), (.266, .056), (.282, .056), (.294, .044), (.300, .018)], ST),
             torus("ring", .034, .0042, STD, at=[0, .297, 0], face="y"), torus("ring_low", .034, .0042, STD, at=[0, .251, 0], face="y")]
    coil = [torus(f"turn{i}", .0115, .0046, TH if i % 2 else THD, at=[0, .304+.0072*i, 0], face="y") for i in range(4)]
    cord = tube("tail", [(.012, .318, .004), (.050, .308, .008), (.064, .268, .010), (.058, .225, .006), (.066, .185, .008)], .0042, TH)
    return ("Mass: a drop spindle standing on its point: a turned wooden shaft, a thick stone whorl near the top, a few turns of thread above it and a loose end hanging down.",
            tags("spindle", ["drop spindle", "hand spindle", "spinning tool", "spindle whorl"], "held", {"Wood": "lumber", "Stone": "stone", "Cord": "wool"}, setting=["home"]),
            [L("Wood", shaft, .55), L("Stone", whorl, .85), L("Cord", coil+[cord], .95)])


@design("celtic/props/tools/shears")
def shears():
    IR, IRL, IRD = "#565b61", "#99a0a6", "#3a3d42"
    bow = [torus("bow", .046, .0085, IR, at=[0, .052, 0]), box("gap", [0, .098, 0], [.034, .030, .05], IR, mode="sub")]
    arm = [band_xy("arm", [(.022, .092), (.026, .130), (.024, .175), (.019, .212)], .013, .014, IR),
           grp("blade", [box("flat", [.024, .290, 0], [.036, .170, .011], IRL),
                         box("back", [rd(.025+.04*cos(13)), rd(.320+.04*sin(13)), 0], [.080, .24, .05], IRL, mode="sub", rotate=[0, 0, 13]),
                         box("heel", [.052, .196, 0], [.05, .034, .05], IR, mode="sub", rotate=[0, 0, 40]),
                         box("bevel", [.008, .310, .0075], [.008, .14, .006], IRD, mode="sub", mirror="z")])]
    parts = [grp("bow", bow), grp("arms", arm, mirror="x")]
    return ("Mass: iron spring shears in one piece. A round spring bow at the foot, two flat arms bowing out as finger grips and closing to tangs, two pointed blades facing each other with a narrow gap, points up.",
            tags("shears", ["spring shears", "sheep shears", "scissors", "clippers"], "held", {"Metal": "wrought_iron"}, setting=["farm", "workshop"]),
            [L("Metal", parts, .4, .85)])


def softbag(body, flapo, g, FL, front=.20):
    w = max(p[1] for p in flapo)
    return grp("flap", body(g, FL)+[ext("outline", flapo, FL, mode="intersect"), box("front", [0, .2, rd(front/2-.035)], [rd(2*w+.02), .5, front], FL, mode="intersect")])

def caster(F, yc=.14):
    v = view((0, yc, 0))
    def on(x, y, lift=0.0):
        q, n = F.hit(*v(x, y-yc)); return q+n*lift
    return on

def along(on, pts, step):
    pts = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; out = []
    for a in np.linspace(.003, s[-1]-.003, max(2, int(s[-1]/step))):
        x, y = np.interp(a, s, pts[:, 0]), np.interp(a, s, pts[:, 1])
        dx = np.interp(a+.003, s, pts[:, 0])-np.interp(a-.003, s, pts[:, 0]); dy = np.interp(a+.003, s, pts[:, 1])-np.interp(a-.003, s, pts[:, 1])
        out.append((on(x, y), math.degrees(math.atan2(dy, dx))))
    return out


@design("celtic/props/clothing/satchel_strap")
def satchel_strap():
    LE, FL, ED, ST, BRS, TH = "#7a4427", "#8d5030", "#54291a", "#6c3a20", "#cda94e", "#d2b088"
    def body(g, c):
        return [box("mid", [0, .125, 0], [.290+g, .240+g, .105+g], c, round=.34),
                ball("belly", [0, .095, .004], [.290+g, .180+g, .135+g], c, blend=.035)]
    flapo = [(.118, .070), (.124, .120), (.145, .150), (.25, .160), (.29, .14)]
    flap = softbag(body, flapo, .018, FL)
    on = caster(Field(body(.018, FL))); onb = caster(Field(body(0, LE)))
    edge = [(-.140, .236), (-.143, .180), (-.136, .148), (-.108, .128), (-.04, .120), (0, .119), (.04, .120), (.108, .128), (.136, .148), (.143, .180), (.140, .236)]
    lip = tube("lip", [(*on(x, y, -.0015), .0065) for x, y in edge], .0065, ED)
    stitches = [box(f"fs{i}", R(q), [.011, .0042, .006], TH, rotate=[0, 0, rd(a)], round=.5) for i, (q, a) in enumerate(along(on, [(x*.91, y+.014) for x, y in edge[1:-1]], .022))]
    lace = [box(f"bs{i}", R(q), [.004, .013, .008], "#a8805a", rotate=[0, 0, rd(a+40)], round=.5) for i, (q, a) in enumerate(along(onb, [(-.130, .100), (-.130, .060), (-.112, .030), (-.070, .020), (0, .018), (.070, .020), (.112, .030), (.130, .060), (.130, .100)], .026))]
    tab = [tube("tab", [(*on(0, y, .001), .0095) for y in (.215, .180, .145, .122)], .0095, ST)]
    z = float(rd(on(0, .130)[2]+.008))
    tail = grp("tail", [box("strip", [0, .093, z-.006], [.030, .085, .012], ST), box("point", [0, .050, z-.006], [.0212, .0212, .012], ST, rotate=[0, 0, 45]),
                        box("keeper", [0, .082, z-.003], [.080, .018, .022], ED, round=.35), ball("k_stud", [.031, .082, z+.008], [.011, .011, .007], BRS, mirror="x")])
    toggle = [box("toggle", [0, .150, rd(on(0, .150)[2]+.012)], [.030, .040, .016], BRS, round=.3)]
    strap = [band_xy("strap_r", [(.150, .215), (.185, .200), (.196, .140), (.200, .065), (.192, .022), (.160, .010), (.110, .014)], .016, .034, ST, z=.020),
             band_xy("strap_l", [(-.150, .215), (-.176, .195), (-.178, .120), (-.170, .050), (-.140, .035)], .016, .034, ST, z=-.010),
             grp("lugs", [box("lug", [.142, .213, .008], [.030, .044, .040], ED, round=.3)], mirror="x")]
    hw = grp("rings", [torus("ring", .019, .0055, BRS, at=[.165, .215, .016])], mirror="x")
    end = [cyl("tip", [.110, .014, .020], .008, .034, ST, axis="z")]
    return ("Mass: a boxy soft leather satchel, rounded corners, sagging belly. A flap over the top with a thick edge and stitching, a middle strap with keeper and brass toggle, lacing round the sides, a shoulder strap through brass rings, its slack resting by the bag.",
            tags("satchel", ["leather satchel", "shoulder bag", "messenger bag", "leather bag"], "ground", {"Leather": H_("leather"), "Leather_flap": "leather", "Metal": "brass"}, setting=["road", "home"],
                 parts={"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .25, -.055], "axis": [1, 0, 0]}}),
            [L("Leather", [grp("bag", body(0, LE)+[box("floor", [0, -.2, 0], [.6, .4, .6], LE, mode="sub")]), *lace, tail, *strap, *end], .6), L("Leather_flap", [flap, lip, *stitches, *tab], .5), L("Metal", [hw, *toggle], .3, .9)])


@design("celtic/props/clothing/pouch_tooled")
def pouch_tooled():
    LE, FL, ED, ST, BRS = "#86462a", "#9a5534", "#5c2c1a", "#743c22", "#b9b0a0"
    def body(g, c):
        return [ball("belly", [0, .110, 0], [.305+g, .230+g, .125+g], c),
                box("upper", [0, .185, -.004], [.250+g, .150+g, .080+g], c, round=.6, blend=.045)]
    flapo = [(.118, .012), (.135, .065), (.163, .115), (.200, .142), (.245, .136), (.270, .115)]
    flap = softbag(body, flapo, .018, FL)
    on = caster(Field(body(.018, FL))); onb = caster(Field(body(0, LE)))
    edge = [(-.120, .252), (-.134, .208), (-.118, .170), (-.070, .138), (0, .119), (.070, .138), (.118, .170), (.134, .208), (.120, .252)]
    lip = tube("lip", [(*on(x, y, -.0015), .0062) for x, y in edge], .0062, ED)
    def line(n, pts, r=.0036): return tube(n, [(*on(x, y, -.0010), r) for x, y in pts], r, ED)
    tool = []
    for s in (1, -1):
        cx, cy = .082, .200
        tool += [line(f"tri{s}", [(s*x, y) for x, y in [(.045, .244), (.100, .246), (.122, .230), (.112, .190), (.088, .160), (.068, .185), (.052, .215), (.045, .244)]]),
                 line(f"knot_a{s}", [(s*x, y) for x, y in [(.060, .236), (.090, .222), (.108, .200), (.096, .182), (.082, .198), (.092, .222), (.108, .232)]]),
                 line(f"knot_b{s}", [(s*x, y) for x, y in [(.062, .222), (.074, .202), (.092, .180)]])]
    studs_ = [ball(f"st{i}", R(q), .0095, BRS) for i, (q, a) in enumerate(along(onb, [(-.130, .130), (-.133, .088), (-.108, .048), (-.060, .022), (0, .013), (.060, .022), (.108, .048), (.133, .088), (.130, .130)], .030))]
    tab = [tube("tab", [(*on(0, y, .001), .0125) for y in (.220, .180, .140, .122)], .0125, ST), *[ball(f"riv{i}", R(on(x, .208, .006)), .010, BRS) for i, x in enumerate((-.012, .012))]]
    z = float(rd(on(0, .128)[2]+.009))
    tail = grp("tail", [box("strip", [0, .093, z-.008], [.034, .080, .014], ST), box("point", [0, .053, z-.008], [.024, .024, .014], ST, rotate=[0, 0, 45]),
                        box("keeper", [0, .086, z-.005], [.058, .022, .022], ED, round=.35)])
    strap = grp("side", [tube("strap", [(.120, .240, 0, .0080), (.156, .215, .006, .0080), (.164, .150, .014, .0080), (.162, .085, .020, .0080), (.146, .045, .022, .0080), (.114, .040, .018, .0080)], .008, ST),
                         box("lug", [.122, .232, 0], [.030, .040, .050], ED, round=.35), torus("ring", .014, .0045, BRS, at=[.156, .214, .006])], mirror="x")
    return ("Mass: a round-bottomed leather pouch with a bulging face. A flap ending in a broad point, a thick edge and tooled knot-work at its corners; a riveted strap tab through a keeper; metal studs round the seam; thin side straps.",
            tags("pouch", ["tooled pouch", "belt pouch", "leather pouch", "purse", "sporran"], "ground", {"Leather": H_("leather"), "Leather_flap": "leather", "Metal": "iron"}, setting=["home", "market"],
                 parts={"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .26, -.045], "axis": [1, 0, 0]}}),
            [L("Leather", [grp("bag", body(0, LE)+[box("floor", [0, -.2, 0], [.6, .4, .6], LE, mode="sub")]), tail, strap], .6), L("Leather_flap", [flap, lip, *tool, *tab], .5), L("Metal", studs_, .35, .8)])


@design("celtic/props/household/blanket_plaid")
def blanket_plaid():
    BASE, DK, RED, CRM, GRV = "#6d7450", "#35443a", "#964032", "#d2bd8c", "#2a2d22"
    Ln, Rr, yc, zc = .60, .108, .108, -.04
    def roll(n, g, c, *clips): return grp(n, [cyl("c", [0, yc, zc], Rr+g, Ln+g, c, axis="x", round=.10), *clips])
    cloth = [roll("roll", 0, BASE), *[roll(f"end{sx}", .009, "#b39c74", box("b", [sx*(Ln/2), yc, zc], [.02, .4, .4], "#b39c74", mode="intersect")) for sx in (1, -1)]]
    def stripes(n, xs, w, g, c): return [roll(f"{n}{i}", g, c, box("b", [x, yc, zc], [w, .4, .4], c, mode="intersect")) for i, x in enumerate(xs)]
    def lengthwise(n, angs, w, g, c): return [roll(f"{n}{i}", g, c, box("b", [0, rd(yc+.1*cos(a)), rd(zc+.1*sin(a))], [1, .2, w], c, mode="intersect", rotate=[a, 0, 0])) for i, a in enumerate(angs)]
    cloth += lengthwise("wide", (0, 72, 144, 216, 288), .046, .0030, DK)+stripes("band", (-.20, 0, .20), .062, .0045, DK)
    cloth += lengthwise("thin", (36, 108, 180, 252, 324), .012, .0058, CRM)+stripes("red", (-.10, .10), .022, .0070, RED)+stripes("cream", (-.20, 0, .20), .010, .0082, CRM)
    for sx in (1, -1):
        pts = []
        for i in range(44):
            t = i/43*2.9*2*math.pi; r = .014+(Rr-.026)*i/43
            pts.append((sx*(Ln/2+.002), yc+r*math.cos(t+2.6), zc+r*math.sin(t+2.6), .0072))
        cloth.append(tube(f"spiral{sx}", pts, .0072, GRV, mode="sub"))
    flat = [box("flap", [0, .010, .085], [Ln, .020, .23], BASE, round=.3),
            box("under", [0, .014, -.02], [Ln, .028, .14], BASE, round=.3)]
    for i, x in enumerate((-.20, 0, .20)):
        flat += [box(f"fb{i}", [x, .012, .09], [.062, .020, .22], DK), box(f"fc{i}", [x, .0135, .09], [.010, .020, .22], CRM)]
    flat += [box(f"fr{i}", [x, .013, .09], [.022, .020, .22], RED) for i, x in enumerate((-.10, .10))]
    flat += [box("z_dk", [0, .0125, .120], [Ln, .020, .040], DK), box("z_cr", [0, .0145, .170], [Ln, .020, .010], CRM)]
    fringe = [grp(f"fringe{k}", [cyl("t", [0, .008, 0], .0072, .065, col, axis="z", round=1)], at=[rd(-Ln/2+.012+.0196*k*1), 0, .226], rotate=[0, (7, -4, 2, -8, 5)[k % 5], 0])
              for k in range(30) for col in ((BASE, DK, BASE, RED, BASE, CRM)[k % 6],)]
    return ("Mass: a thick woollen blanket rolled into a cylinder, lying, with its loose end flat in front. Cut: the spiral of the roll on both ends. Added: a plaid of broad dark and thin red and cream stripes both ways, a fringe.",
            tags("blanket", ["plaid blanket", "rolled blanket", "tartan", "bedroll", "wool blanket"], "ground", {"Cloth": H_("wool")}, setting=["home", "camp", "bedroom"]),
            [L("Cloth", cloth+flat+fringe, .95)])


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
