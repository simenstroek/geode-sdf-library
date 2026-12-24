"""LA04 Latin American (baskets, stirrup, satchel, chest, hinge, wheel, cart, door, capital, roof tiles, baluster, talavera) and African
(jar, pouch, kente, bogolan, loom, fish trap, spindle).
Usage: python tools/designs/la04.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L
from he01 import spl, R
from la01 import curve, prof, band, painted, around, bar, strokes
from la02 import tags, mat, rod, strip
from la03 import torus
import fantasy_kit as fk

IRON, IRON_L, IRON_D = "#55524f", "#77736e", "#3a3836"
WOOD, WOOD_L, WOOD_D = "#7a4a2c", "#9a6a42", "#4a2f20"


# ---------------------------------------------------------------- woven baskets
def quarter(a, b, rc):
    """Quarter outline of a rounded rectangle from (0, b) to (a, 0): u in 0..1 -> x, z, outward normal."""
    l1, l2, l3 = a-rc, rc*math.pi/2, b-rc; T = l1+l2+l3
    def f(u):
        s = u*T
        if s <= l1: return (s, b, 0, 1)
        if s <= l1+l2:
            t = (s-l1)/rc; return (a-rc+rc*math.sin(t), b-rc+rc*math.cos(t), math.sin(t), math.cos(t))
        return (a, b-rc-(s-l1-l2), 1, 0)
    return f, T
def prism(n, a, b, rc, y0, y1, c):
    """Rounded-corner upright block (quarter, mirrored)."""
    h, ym = y1-y0, (y0+y1)/2
    return grp(n, [box("x", [(a-rc)/2, ym, b/2], [a-rc+.004, h, b], c), box("z", [a/2, ym, max(b-rc, .004)/2], [a, h, max(b-rc, .004)+.004], c), cyl("c", [a-rc, ym, b-rc], rc, h, c)], mirror="xz")
def weave(shape, H, rows, q, sr, amp, cols, stake_c, back_c, floor_t=.03):
    """shape(y) -> a, b, rc. Thin horizontal strands going in front of and behind upright stakes, neighbouring rows shifted."""
    out = []; p = (H-.006)/rows
    for k in range(5):
        a, b, rc = shape(H*k/5)
        out.append(prism(f"back{k}", a-.016, b-.016, max(rc-.016, .02), H*k/5+(.004 if k == 0 else 0), H*(k+1)/5+.001, back_c))
    for i in range(rows):
        y = .006+p*(i+.5); f, T = quarter(*shape(y)); s = -1 if i % 2 else 1; pts = []
        for j in range(4*q+1):
            u = j/(4*q); x, z, nx, nz = f(u); w = math.cos(math.pi*u*q)*s; o = amp*math.copysign(abs(w)**.6, w)
            pts.append((x+nx*o, y, z+nz*o, sr))
        out.append(grp(f"row{i}", [spl("strand", pts, cols[i % len(cols)])], mirror="xz"))
    for k in range(q+1):
        u = k/q; pts = []
        for y in (.012, H*.34, H*.67, H-.004):
            f, T = quarter(*shape(y)); x, z, nx, nz = f(u); pts.append((x-nx*.001, y, z-nz*.001, sr*.76))
        out.append(grp(f"stake{k}", [spl("stake", pts, stake_c)], mirror="xz"))
    return out
def rope_path(n, pts, r, off, turn, c, c2):
    """Two strands twisted round a path (pts), ~turn metres per half turn."""
    p = np.array(pts, float); d = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); T = s[-1]
    m = max(8, round(T/(turn/3))); out = []
    at = lambda v: np.array([np.interp(v, s, p[:, k]) for k in range(3)])
    for k in (0, 1):
        tw = []
        for j in range(m+1):
            v = T*j/m; q = at(v); t = at(min(T, v+.006))-at(max(0, v-.006)); t /= np.linalg.norm(t)
            e1 = np.cross(t, [0, 0, 1] if abs(t[2]) < .9 else [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(t, e1)
            a = math.pi*v/turn+k*math.pi
            tw.append((*(q+off*(e1*math.cos(a)+e2*math.sin(a))), r))
        out.append(spl(f"{n}{k}", tw, c2 if k else c))
    return out
def rim_path(a, b, rc, y, m=64):
    f, T = quarter(a, b, rc); qp = [f(j/(m//4))[:2] for j in range(m//4+1)]
    full = [(x, y, z) for x, z in qp]+[(x, y, -z) for x, z in qp[::-1][1:]]+[(-x, y, -z) for x, z in qp[1:]]+[(-x, y, z) for x, z in qp[::-1][1:]]
    return full


def basket_market():
    S1, S2, SK, BK, RM = "#dcb878", "#c9a264", "#a98548", "#8a6a3a", "#d2ac6c"
    H = .262
    def shape(y):
        t = y/H; a = .170+.045*t-.006*max(0, 1-y/.04)**2; b = .087+.028*t-.005*max(0, 1-y/.04)**2; return a, b, min(b-.004, .062)
    kids = weave(shape, H, 15, 5, .0102, .0060, [S1, S1, S2], "#c4a062", BK)
    a, b, rc = shape(H)
    cuts = []
    for k in range(5):
        a_, b_, rc_ = shape(H*(k+.5)/5)
        cuts.append(prism(f"cav{k}", a_-.024, b_-.024, max(rc_-.020, .02), max(.03, H*k/5), H*(k+1)/5+(.1 if k == 4 else .001), BK))
    cav = grp("cav", cuts, mode="sub")
    rim = rope_path("rim", rim_path(a-.002, b-.002, rc, H+.006, 72), .0125, .0085, .030, RM, S2)
    handles = []
    for z in (1, -1):
        zz = lambda y, d=0: z*(shape(min(y, H))[1]-.020+d)
        path = [(-.108, .12, zz(.12, .006)), (-.100, H, z*(b-.006)), (-.092, H+.07, z*(b-.018)), (-.060, H+.128, z*(b-.040)), (0, H+.150, z*(b-.048)),
                (.060, H+.128, z*(b-.040)), (.092, H+.07, z*(b-.018)), (.100, H, z*(b-.006)), (.108, .12, zz(.12, .006))]
        fine = curve([(0, i) for i in range(2)], 2) if False else None
        pp = np.array(path); t = np.linspace(0, len(pp)-1, 60)
        q = np.vstack([2*pp[0]-pp[1], pp, 2*pp[-1]-pp[-2]])
        def cr(v):
            i = min(int(v), len(pp)-2); u = v-i; A, B, C, D = q[i:i+4]
            return .5*(2*B+(C-A)*u+(2*A-5*B+4*C-D)*u*u+(3*B-A-3*C+D)*u**3)
        handles += rope_path(f"handle{z}", [cr(v) for v in t], .0110, .0080, .026, RM, S2)
    return ("Mass: an oval-cornered basket leaning outwards, rounded at the foot, hollow. Added: fifteen thin willow strands going over and under upright stakes (rows shifted), a twisted rope rim, two twisted rope handles running down into the body.",
            tags("basket", ["market basket", "shopping basket", "wicker basket", "woven basket", "tote"], {"Wicker": mat("wicker", hollow=True)}, setting=["market", "home"]),
            [L("Wicker", kids+[cav]+rim+handles, .85)])


def basket_laundry():
    S1, S2, SK, BK, RM = "#c08e4a", "#a9763a", "#835a2a", "#6c4a22", "#b98644"
    H = .400
    def shape(y):
        r = .178+.077*(y/H)-.007*max(0, 1-y/.05)**2; return r, r, r-.002
    kids = weave(shape, H, 16, 5, .0122, .0065, [S1, S1, S2], "#a0703a", BK)
    a = shape(H)[0]
    cav = lathe("cav", [0, 0, 0], [[shape(.04)[0]-.028, .034], [a-.024, H], [a-.024, H+.08]], BK, mode="sub")
    rim = rope_path("rim", rim_path(a, a, a-.002, H+.008, 52), .0145, .010, .034, RM, S2)
    rim += rope_path("foot", rim_path(*shape(.016), .016, 40), .0105, .006, .034, S2, SK)
    handles = []
    for s in (1, -1):
        pts = [(s*(a-.045), H-.09, -.078), (s*(a-.012), H, -.076)]+[(s*(a+.004+.026*math.sin(math.radians(v))), H+.105*math.sin(math.radians(v)), -.072*math.cos(math.radians(v))) for v in range(20, 161, 20)]+[(s*(a-.012), H, .076), (s*(a-.045), H-.09, .078)]
        handles += rope_path(f"handle{s}", pts, .0125, .009, .028, RM, S2)
    return ("Mass: a tall round basket widening to the top, hollow, rounded at the foot. Added: sixteen thin willow strands going over and under upright stakes (rows shifted), twisted rope rim and foot, two twisted rope ear handles running down into the wall.",
            tags("basket", ["laundry basket", "wicker basket", "hamper", "two handled basket", "storage basket"], {"Wicker": mat("wicker", hollow=True)}, setting=["home", "market"]),
            [L("Wicker", kids+[cav]+rim+handles, .85)])


# ---------------------------------------------------------------- stirrup (2x)
def stirrup():
    SIL, SILD, SILL, W, WD = "#9da0a2", "#6e7174", "#bfc2c4", "#7c4a2b", "#5a3420"
    half = [(0, .030), (.085, .030), (.128, .040), (.148, .075), (.142, .130), (.118, .195), (.088, .265), (.072, .330), (.070, .395)]
    pts = []
    c = np.array(half, float); q = np.vstack([2*c[0]-c[1], c, 2*c[-1]-c[-2]])
    for i in range(len(c)-1):
        A, B, C, D = q[i:i+4]
        for j in range(5):
            u = j/5; pts.append(.5*(2*B+(C-A)*u+(2*A-5*B+4*C-D)*u*u+(3*B-A-3*C+D)*u**3))
    pts.append(c[-1])
    def band_(n, off, w, d, col):
        k = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            t = b-a; t = t/np.linalg.norm(t); nm = np.array([t[1], -t[0]])          # outward
            k.append(strip(f"s{i}", (*(a+nm*off), 0), (*(b+nm*off), 0), w, d, col, over=.008))
            k.append(cyl(f"k{i}", [*R(b+nm*off), 0], w/2, d, col, axis="z"))
        return grp(n, k)
    def side_clip(d0, d1):
        # depth narrows from the tread to the bar
        sl = math.degrees(math.atan((d0-d1)/2/.36))
        return grp("narrow", [box("p", [0, 0, .25], [1, 1.4, .5], SIL)], at=[0, 0, d0/2], rotate=[-round(sl, 2), 0, 0], mirror="z", mode="sub")
    iron = [band_("rim", .006, .020, .16, SIL), side_clip(.150, .068)]
    iron = [grp("frame", iron, mirror="x")]
    wood = [grp("lining", [band_("l", -.012, .022, .14, W), side_clip(.132, .056)], mirror="x"),
            box("tread", [0, .038, 0], [.215, .046, .138], W, round=.15), box("tread_grain", [0, .061, 0], [.17, .006, .012], WD, mode="sub", repeat=lin(nz=3, sz=.038)),
            cyl("bar", [0, .388, 0], .019, .128, W, axis="x"), box("bar_groove", [0, .388, 0], [.004, .06, .06], WD, mode="seam", blend=.004, repeat=lin(nx=2, sx=.076))]
    ears = grp("ears", [cyl("disc", [.072, .392, 0], .033, .078, SIL, axis="z", round=.15), cyl("ring", [.072, .392, .042], .020, .010, SILD, axis="z", mirror="z"),
                        ball("rivet", [.072, .392, .047], .020, SILL, mirror="z")], mirror="x")
    orn = []
    zf = lambda y: .150/2-(y-.03)*(.150-.068)/2/.36
    way = [(.140, .070), (.139, .105), (.135, .140), (.121, .172), (.111, .205), (.100, .240), (.090, .272), (.082, .310), (.079, .345)]
    vp = [(x+(.006 if i % 2 else -.006)-.002, y, zf(y)) for i, (x, y) in enumerate(way)]
    orn += [rod(f"vine{i}", a, b, .0048, SILL) for i, (a, b) in enumerate(zip(vp, vp[1:]))]+[ball(f"knee{i}", R(p), .0096, SILL) for i, p in enumerate(vp)]
    orn += [ball(f"bud{i}", [way[i][0]-.002+(-.006 if i % 2 else .006), way[i][1], zf(way[i][1])], [.009, .012, .009], SILL) for i in (1, 3, 5, 7)]
    orn = grp("chase", [grp("front", orn, mirror="z")], mirror="x")
    return ("Mass: a bell-shaped stirrup, symmetric. A curved iron band outside a wooden lining, narrowing to the top; a flat wooden tread; a turned wooden bar between two riveted iron ears; chased scrolls on both faces.",
            tags("stirrup", ["saddle stirrup", "riding stirrup", "horse tack"], {"Metal": mat("iron"), "Wood": mat("lumber")}, mount="surface", setting=["farm"], scale=2),
            [L("Metal", iron+[ears, orn], .35, .8), L("Wood", wood, .6)])


# ---------------------------------------------------------------- tooled satchel
def satchel_tooled():
    LE, LEF, LED, LES, IR = "#9a5530", "#ad6439", "#6a361d", "#854527", "#8f9194"
    ea, eb, ec, ey = .255, .275, .112, .17
    def outline(n, g, col):
        r = .085
        return grp(n, [box("top", [0, .19, 0], [.36+2*g, .12+2*g, .3], col), box("crown", [0, .25, 0], [.27, .08+2*g, .3], col), cyl("shoulder", [.135, .245, 0], .045+g, .3, col, axis="z", mirror="x"), box("mid", [0, .09, 0], [.36+2*g-2*r, .18+2*g, .3], col),
                       box("side", [0, .13, 0], [.36+2*g, .09, .3], col), cyl("corner", [.18-r, r, 0], r+g, .3, col, axis="z", mirror="x")])
    def pillow(g, col, mode="intersect"): return S("sphere", "bulge", [0, ey, 0], [2*(ea+g), 2*(eb+g), 2*(ec+g)], col, mode=mode)
    def slab(g, col): return box("depth", [0, .2, 0], [.6, .5, .19+2*g], col, round=.8, mode="intersect")
    zf = lambda x, y, g: min((ec+g)*math.sqrt(max(0, 1-(x/(ea+g))**2-((y-ey)/(eb+g))**2)), .095+g)
    body = [outline("o", 0, LE), pillow(0, LE), box("depth", [0, .2, 0], [.6, .5, .19], LE, round=.8, mode="intersect"),
            box("floor", [0, -.2, 0], [1, .4, 1], LE, mode="sub"),
            grp("welt", [outline("w", -.016, LED), box("zz", [0, .2, 0], [1, 1, .2], LED, mode="intersect")], mode="seam", blend=.006)]
    def flap_edge(n, g, col, low):
        return grp(n, [box("up", [0, .45, 0], [.6, .5-0, .5], col), grp("round", [cyl("c", [0, .46, 0], .46-low, .5, col, axis="z"), box("w", [0, .2, 0], [.385, .4, .5], col, mode="intersect")])], mode="intersect")
    low = .128
    def shell(n, g0, g1, col, extra):
        inner = grp("in", [outline("io", g0, col), pillow(g0, col), slab(g0, col)], mode="sub")
        return grp(n, [outline("oo", g1, col), pillow(g1, col), slab(g1, col), *extra, inner])
    flap = [shell("flap", .001, .015, LEF, [flap_edge("edge", 0, LEF, low),
                  box("noback", [0, .08, -.2], [1, .42, .4], LEF, mode="sub")])]
    # tooling on the flap: a stitched border, a rosette and leaves
    def on(n, x, y, g, r0, col, **k):
        return torus(n, (x, y, zf(x, y, g)-.002), r0, .006, col, "xy", m=12, **k)
    tool = [on("ros", 0, .215, .015, .040, LED), on("ros_in", 0, .215, .015, .017, LED), ball("boss", [0, .215, zf(0, .215, .015)], [.018, .018, .012], LES)]
    for i in range(8):
        a = math.radians(i*45+22); x, y = .054*math.cos(a), .215+.054*math.sin(a); tool.append(ball(f"pet{i}", R([x, y, zf(x, y, .015)-.001]), [.020, .020, .012], LES))
    for sx in (1, -1):
        sc = [(sx*x, y) for x, y in [(.066, .205), (.078, .240), (.070, .262), (.052, .258), (.056, .244)]]
        tool.append(spl(f"scroll{sx}", [(x, y, zf(x, y, .015)-.002, .006) for x, y in sc], LED))
        br = [(sx*x, y) for x, y in [(.150, .255), (.152, .195), (.135, .162), (.092, .150)]]
        tool.append(spl(f"border{sx}", [(x, y, zf(x, y, .015)-.003, .0055) for x, y in br], LED))
    br = [(x, .149-.006*math.cos(x/.09*math.pi/2)) for x in (-.093, -.05, 0, .05, .093)]
    tool.append(spl("border_low", [(x, y, zf(x, y, .015)-.003, .0055) for x, y in br], LED))
    # tooling on the body below the flap
    btool = [on("bros", 0, .080, 0, .030, LED), ball("bboss", [0, .080, zf(0, .08, 0)-.001], [.022, .022, .012], LES)]
    for i in range(6):
        a = math.radians(i*60); x, y = .046*math.cos(a), .080+.046*math.sin(a); btool.append(ball(f"bpet{i}", R([x, y, zf(x, y, 0)-.002]), [.016, .016, .011], LES))
    straps, metal = [], []
    for sx in (1, -1):
        x = sx*.112
        straps.append(shell(f"strap{sx}", .012, .024, LE, [box("w", [x, .22, .2], [.032, .34, .4], LE, mode="intersect")]))
        straps.append(shell(f"tail{sx}", -.001, .010, LE, [box("w", [x, .075, .2], [.032, .11, .4], LE, mode="intersect", bevel=.4)]))
        yb = .132; z = zf(x, yb, .024)
        metal.append(grp(f"buckle{sx}", [box("o", [0, 0, 0], [.050, .040, .014], IR, round=.25), box("i", [0, 0, 0], [.030, .022, .05], IR, mode="sub"), box("tongue", [0, .004, .004], [.007, .034, .008], IR)], at=[x, yb, z+.001]))
    loops = []
    for sx in (1, -1):
        loops.append(grp(f"loop{sx}", [box("o", [0, 0, 0], [.068, .150, .052], LES, round=.7), box("i", [0, -.004, 0], [.09, .112, .018], LED, mode="sub", round=.6)], at=[sx*.112, .345, -.048]))
        straps.append(ball(f"stud{sx}", [sx*.112, .345, -.022], [.022, .022, .014], LED))
    return ("Mass: a soft rounded leather bag, bulging faces, rounded bottom corners, symmetric. A flap shell lies over the front with its rounded edge, tooled rosette, scrolls and border; two straps with buckles; two belt loops standing at the back; a welt seam and a rosette on the body.",
            tags("satchel", ["saddle bag", "leather bag", "tooled bag", "belt pouch", "shoulder bag"], {"Leather": mat("leather", hollow=True), "Leather_flap": mat("leather"), "Metal": mat("iron")}, setting=["farm", "market"],
                 parts={"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .30, -.075], "axis": [1, 0, 0]}}),
            [L("Leather", body+loops+straps+btool, .55), L("Leather_flap", flap+tool, .5), L("Metal", metal, .35, .8)])


# ---------------------------------------------------------------- colonial chest
def chest_colonial():
    W, WL, WD, WC, I, ID = "#84492a", "#a0643c", "#4c2a18", "#b8794a", "#57534f", "#3b3835"
    w, d, y0, H, rz = .94, .50, .09, .445, .185
    body = [box("box", [0, (y0+H)/2, 0], [w, H-y0, d], W, round=.02),
            box("base", [0, y0+.028, 0], [w+.035, .055, d+.035], W, round=.15),
            box("lip", [0, H-.018, 0], [w+.02, .036, d+.02], WL, round=.2),
            grp("panels", [box("front", [0, .265, d/2], [.34, .24, .03], WD), box("sidef", [.325, .265, d/2], [.16, .24, .03], WD, mirror="x")], mode="sub"),
            box("end_panel", [w/2, .265, 0], [.03, .22, .34], WD, mode="sub", mirror="x")]
    feet = grp("feet", [grp("foot", [box("block", [w/2-.075, .055, d/2-.04], [.16, .11, .085], W), cyl("arch", [w/2-.175, .005, d/2-.04], .075, .2, W, axis="z", mode="sub"),
                                      box("floor", [0, -.2, 0], [2, .4, 2], W, mode="sub")])], mirror="xz")
    def scroll(n, x, y, z, s, fx, fy):
        p = [(.000, -.085), (.035, -.055), (.038, -.005), (.005, .030), (-.028, .010), (-.020, -.022), (.004, -.015)]
        return spl(n, [(x+fx*u*s, y+fy*v*s, z, .0100) for u, v in p], WC)
    carve = []
    z = d/2-.014
    for fx in (1, -1):
        carve += [scroll(f"c_up{fx}", fx*.075, .295, z, 1.0, fx, 1), scroll(f"c_dn{fx}", fx*.075, .235, z, 1.0, fx, -1)]
        carve += [scroll(f"s_up{fx}", fx*.325, .300, z, .9, 1, 1), scroll(f"s_dn{fx}", fx*.325, .230, z, .9, -1, -1)]
    carve += [torus("ros", (0, .265, z), .032, .010, WC, m=12), ball("rosb", [0, .265, z], [.028, .028, .022], WC)]
    carve += [grp("end_ros", [torus("er", (w/2-.012, .265, 0), .065, .011, WC, "zy", m=14), ball("eb", [w/2-.012, .265, 0], [.025, .05, .05], WC)], mirror="x")]
    wood = body+[feet]+carve
    # iron on the box
    def upright(n, x, wd):
        return grp(n, [box("band", [x, (y0+H)/2, 0], [wd, H-y0, d+.036], I), box("core", [x, (y0+H)/2, 0], [wd+.1, H, d-.01], I, mode="sub"),
                       grp("nails", [ball("nail", [0, 0, d/2+.018], [.024, .024, .016], IRON_L)], at=[x, .26, 0], repeat=lin(ny=3, sy=.14))])
    metal = [grp("bands", [upright("corner", w/2-.022, .055), upright("mid", .212, .045)], mirror="x")]
    metal += [grp("handle", [box("plate", [w/2+.008, .330, .0], [.016, .05, .19], I), torus("loop", (w/2+.028, .320, 0), .068, .013, ID, "zy", a0=180, a1=360, m=10)], mirror="x")]
    metal += [box("hasp_plate", [0, H-.045, d/2+.008], [.085, .085, .018], I, round=.15)]
    # lid
    def arch(n, ww, g, col, **k):
        return grp(n, [S("cylinder", "vault", [0, H, 0], [2*(rz+g), ww, d+2*g], col, axis="x") if False else
                       grp("v", [S("cylinder", "c", [0, 0, 0], [2*(rz+g), ww, d+2*g], col, rotate=[0, 0, 90])], at=[0, H+.006, 0]),
                       box("cut", [0, H-.5+.006, 0], [2, 1, 1], col, mode="sub")], **k)
    lid = [arch("vault", w, 0, W), grp("planks", [box("g", [0, 0, 0], [1.2, .006, .8], WD, rotate=[a, 0, 0]) for a in (58, 90, 122)], at=[0, H+.006, 0], mode="seam", blend=.007),
           box("lid_base", [0, H+.022, 0], [w+.02, .032, d+.02], WL, round=.2)]
    def lidband(n, x, wd):
        return grp(n, [arch("o", wd, .016, I), arch("i", wd+.1, -.004, I, mode="sub")], at=[x, 0, 0])
    nails = []
    for x in (w/2-.022, .212):
        for a in (30, 65, 115, 150):
            nails.append(ball(f"n{int(x*100)}_{a}", R([x, H+.006+(rz+.016)*math.sin(math.radians(a)), (d/2+.016)*math.cos(math.radians(a))]), .022, IRON_L))
    lidm = [grp("lid_bands", [lidband("corner", w/2-.022, .055), lidband("mid", .212, .045)]+nails, mirror="x"),
            box("hasp_top", [0, H+.045, d/2+.012], [.055, .085, .024], I, round=.2), torus("ring", (0, H-.052, d/2+.026), .032, .011, ID, m=12), box("tongue", [0, H-.004, d/2+.022], [.030, .05, .016], I, round=.3)]
    return ("Mass: a plank box on bracket feet under a barrel lid, symmetric. Sunk panels with carved scrolls and rosettes; iron straps with nail heads round box and lid; hasp with ring; drop handles at the ends.",
            tags("chest", ["treasure chest", "trunk", "strongbox", "colonial chest", "coffer"], {"Wood": mat("lumber", hollow=True), "Metal": mat("wrought_iron", hollow=True), "Wood_lid": mat("lumber", hollow=True), "Metal_lid": mat("wrought_iron", hollow=True)},
                 setting=["home", "church"], parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, H, -d/2], "axis": [1, 0, 0]}}),
            [L("Wood", wood, .55), L("Metal", metal, .45, .7), L("Wood_lid", lid, .5), L("Metal_lid", lidm, .45, .7)])


# ---------------------------------------------------------------- strap hinge
def hinge_strap():
    I, IH, ID = "#6e6560", "#968d86", "#4c4744"
    T = .020; yc = .17
    def nail(n, x, y): return grp(n, [cyl("washer", [x, y, T/2], .017, .008, ID, axis="z"), ball("head", [x, y, T/2+.004], [.026, .026, .018], IH)])
    def poly(n, pts, c, t=T):
        """Convex polygon extruded in z: a box clipped by one half plane per edge."""
        P = np.array(pts, float); lo, hi = P.min(0), P.max(0); k = [box("b", [*R((lo+hi)/2), 0], [*R(hi-lo), t], c)]
        for i in range(len(P)):
            a, b = P[i], P[(i+1) % len(P)]; e = b-a; e /= np.linalg.norm(e); nm = np.array([e[1], -e[0]])      # ccw: outward
            ang = math.degrees(math.atan2(nm[1], nm[0])); m = (a+b)/2
            k.append(box(f"e{i}", [*R(m+nm*.25), 0], [.5, 1.2, t+.02], c, rotate=[0, 0, round(ang, 2)], mode="sub"))
        return grp(n, k)
    # fixed plate: upright strap with swallow tails
    plate = [box("stem", [-.150, yc, 0], [.046, .24, T], I),
             grp("swell", [cyl("sw", [-.150, yc, 0], .036, T, I, axis="z")])]
    for s, nm in ((1, "top"), (-1, "bot")):
        y = yc+s*.125
        plate.append(grp(nm, [poly("tail", [(-.176, y-.030), (-.124, y-.030), (-.108, y+.045), (-.192, y+.045)] if s > 0 else [(-.192, y-.045), (-.108, y-.045), (-.124, y+.030), (-.176, y+.030)], I),
                              cyl("notch", [-.150, y+s*.058, 0], .027, .1, I, axis="z", mode="sub")]))
    plate += [box("arm", [-.098, yc, 0], [.085, .062, T], I), nail("n1", -.150, yc+.112), nail("n2", -.150, yc-.112), nail("n3", -.150, yc)]
    plate += [grp("knuckle_fixed", [cyl("top", [-.050, yc+.031, .004], .020, .022, I), cyl("bot", [-.050, yc-.031, .004], .020, .022, I), cyl("pin", [-.050, yc, .004], .009, .10, IH), ball("cap", [-.050, yc+.049, .004], .022, IH)])]
    leaf = [cyl("knuckle", [-.050, yc, .004], .022, .037, ID),
            poly("strap", [(-.050, yc-.036), (.170, yc-.021), (.170, yc+.021), (-.050, yc+.036)], I),
            cyl("collar", [.166, yc, 0], .030, T+.002, I, axis="z"),
            poly("arrow", [(.176, yc-.052), (.262, yc), (.176, yc+.052), (.194, yc)] if False else [(.180, yc-.048), (.258, yc), (.180, yc+.048)], I),
            box("neck", [.180, yc, 0], [.03, .034, T], I),
            nail("n4", .050, yc), nail("n5", .200, yc)]
    for s, nm in ((1, "up"), (-1, "dn")):
        cy = yc+s*.066
        def half_(n, ang): return grp(n, [box("h", [0, .2, 0], [.4, .4, .2], I)], rotate=[0, 0, ang], mode="intersect")
        # a curl: a flat ring sector sweeping out from the strap and back in
        curl = grp(nm, [cyl("o", [0, 0, 0], .048, T-.002, I, axis="z"), cyl("i", [.006, s*.004, 0], .027, .1, I, axis="z", mode="sub"),
                        box("open", [.04, -s*.012, 0], [.08, .044, .1], I, mode="sub", rotate=[0, 0, 0])], at=[.152, cy, 0])
        leaf += [curl, cyl(f"tip_{nm}", [.190, cy+s*.022, 0], .014, T-.002, I, axis="z")]
    return ("Mass: a flat forged strap hinge standing on its wall plate. Fixed upright leaf with swallow-tail ends; a knuckle with pin; the moving strap tapering to a fleur of two curls and an arrow point; domed nails.",
            tags("hinge", ["strap hinge", "door hinge", "iron hinge", "gate hinge", "wrought iron hinge"], {"Metal": mat("wrought_iron"), "Metal_leaf": mat("wrought_iron")}, mount="wall", setting=["home", "church"],
                 parts={"leaf": {"layers": ["Metal_leaf"], "joint": "hinge", "pivot": [-.05, yc, .004], "axis": [0, 1, 0]}}),
            [L("Metal", plate, .5, .75), L("Metal_leaf", leaf, .45, .75)])


# ---------------------------------------------------------------- wheel and cart
def wheel_(n, at, Rw, axis_x, w, spokes=12):
    W, TY = "#94603a", "#4b4643"
    wood, iron = fk.wheel(n, at, Rw, w=w, spokes=spokes, axis_x=axis_x, c=W, tyre=TY)
    for x in wood["children"]:
        if x["name"] == "spokes": x["children"][0].update(size=[Rw*.085, Rw*.72, w*.55], color="#9e6a42", round=.5)
        if x["name"] == "hub": x["profile"] = [[Rw*.10, -w*1.7], [Rw*.12, -w*1.3], [Rw*.17, -w*.75], [Rw*.20, -w*.3], [Rw*.20, w*.3], [Rw*.17, w*.75], [Rw*.12, w*1.3], [Rw*.10, w*1.7]]; x["color"] = "#7a4a2c"
    wood["children"] += [cyl("boss", [0, 0, 0], Rw*.145, w*2.9, "#7a4a2c", axis="z"), cyl("bore", [0, 0, 0], Rw*.055, w*5, "#24160e", axis="z", mode="sub")]
    iron["children"] = iron["children"][:2]+[grp("bands", [cyl("bo", [0, 0, w*1.2], Rw*.158, w*.22, TY, axis="z"), cyl("bi", [0, 0, w*1.2], Rw*.09, w, TY, axis="z", mode="sub")], mirror="z")]
    iron["children"].append(grp("nails", [ball("nail", [0, 0, w*.44], Rw*.035, IRON_L)], repeat=rad(spokes, Rw*.97, "z"), mirror="z"))
    return wood, iron


def wheel_cart():
    Rw = .60
    wood, iron = wheel_("Wheel", [0, Rw, 0], Rw, False, .10)
    return ("Mass: a twelve-spoked wooden wheel with iron tyre, standing upright. Felloe joints seamed, turned banded hub with a bore, tyre nails.",
            tags("wheel", ["cart wheel", "wagon wheel", "wooden wheel", "spoked wheel"], {"Wood": mat("oak"), "Metal": mat("iron")}, setting=["farm", "market"]),
            [L("Wood", [wood], .7), L("Metal", [iron], .5, .6)])


def cart_wood():
    W, WL, WD, B = "#8a5a36", "#9c6c44", "#5a3a24", "#a5764c"
    Rw = .55; tilt = 16.5
    wheels_w, wheels_i = [], []
    for s in (1, -1):
        wd, ir = wheel_(f"w{s}", [s*.74, Rw, 0], Rw, True, .08)
        wheels_w.append(wd); wheels_i.append(ir)
    # bed frame, in axle coordinates (z forward)
    k = [box("floor", [0, .10, -.12], [1.04, .06, 1.55], W), box("floor_gaps", [0, .13, -.12], [.014, .02, 1.7], WD, mode="seam", blend=.012, repeat=lin(nx=5, sx=.19))]
    sides = grp("side", [box(f"plank{i}", [.545, y, -.12], [.045, .125, 1.60], B if i % 2 else WL, round=.08) for i, y in enumerate((.20, .36, .52))] +
                [box("rail", [.555, .70, -.12], [.055, .09, 1.68], WL, round=.15),
                 grp("stakes", [box("stake", [0, 0, 0], [.07, .80, .075], W, round=.12)], at=[.575, .46, -.12], repeat=lin(nz=4, sz=.50))], mirror="x")
    k += [sides]
    for i, y in enumerate((.20, .36, .52)):
        k.append(box(f"front{i}", [0, y, .655], [1.10, .125, .045], B if i % 2 else WL, round=.08))
    k += [box("tail", [0, .20, -.895], [1.10, .125, .045], B, round=.08), box("cross", [0, .075, .66], [1.20, .08, .09], W), box("cross_b", [0, .075, -.86], [1.20, .08, .09], W),
          grp("shafts", [box("shaft", [.40, .035, .55], [.085, .085, 3.0], W, round=.3), box("tip_band", [.40, .035, 2.02], [.098, .098, .07], WD, round=.2)], mirror="x"),
          box("yoke_bar", [0, .035, 1.78], [.86, .055, .06], WD, round=.4)]
    bed = grp("bed", k, at=[0, Rw, 0], rotate=[tilt, 0, 0])
    axle = [cyl("axle", [0, Rw, 0], .055, 1.56, WD, axis="x"), box("bolster", [0, Rw+.05, 0], [1.10, .11, .17], WD)]
    pins = [cyl("pin", [s*.89, Rw, 0], .028, .05, IRON_L, axis="x") for s in (1, -1)]
    pz = .0
    return ("Mass: a plank-bed cart on two spoked wheels, tipped forward so its two shafts rest on the ground. Slatted sides with stakes and top rail, planked front, low tail board, axle and bolster, cross bar between the shafts.",
            tags("cart", ["wooden cart", "handcart", "ox cart", "two wheeled cart", "wagon"], {"Wood": mat("lumber"), "Wood_wheels": mat("oak"), "Metal_wheels": mat("iron")}, setting=["farm", "market"],
                 parts={"wheels": {"layers": ["Wood_wheels", "Metal_wheels"], "joint": "spin", "pivot": [0, Rw, 0], "axis": [1, 0, 0]}}),
            [L("Wood", [bed]+axle, .75), L("Wood_wheels", wheels_w, .7), L("Metal_wheels", wheels_i+pins, .5, .6)])


# ---------------------------------------------------------------- panelled door
def door_panelled():
    F, FD, W, WP, WC, WD, I = "#6e4128", "#4a2a18", "#8a5532", "#96603a", "#b07a4c", "#4c2c1a", "#3c3a38"
    lw, H = 1.14, 2.30
    fw = .13; wi = lw/2
    frame = [grp("jamb", [box("post", [wi+fw/2-.005, (H+fw)/2, 0], [fw, H+fw, .30], F, round=.04), box("bead", [wi+.012, H/2, .150], [.022, H, .02], FD, mode="sub", mirror="z")], mirror="x"),
             box("head", [0, H+fw/2, 0], [lw+2*fw-.02, fw, .32], F, round=.05), box("head_line", [0, H+fw/2, .165], [lw+2*fw, .02, .02], FD, mode="sub", mirror="z")]
    t = .09
    xs, pw = .268, .39
    cells = [(xs, 2.005, pw, .39), (-xs, 2.005, pw, .39), (xs, 1.505, pw, .46), (-xs, 1.505, pw, .46), (0, 1.00, .925, .37), (xs, .455, pw, .56), (-xs, .455, pw, .56)]
    leaf = [box("slab", [0, H/2+.004, 0], [lw, H-.008, t], W, round=.01)]
    for i, (x, y, w, h) in enumerate(cells):
        leaf.append(box(f"sink{i}", [x, y, t/2], [w, h, .06], WD, mode="sub", mirror="z"))
    for i, (x, y, w, h) in enumerate(cells):
        leaf.append(box(f"field{i}", [x, y, t/2-.022], [w-.085, h-.085, .040], WP, bevel=.0, round=.12, mirror="z"))
    zc = t/2+.001
    def rib(n, pts, r=.014): return spl(n, [(x, y, zc, r) for x, y in pts], WC)
    carve = []
    for i, (x, y, w, h) in enumerate(cells):
        a, b = w/2-.085, h/2-.080
        if i < 2:                 # crossed leaves and a boss
            carve += [rib(f"x{i}a", [(x-a, y-b), (x, y), (x+a, y+b)]), rib(f"x{i}b", [(x-a, y+b), (x, y), (x+a, y-b)]), ball(f"boss{i}", [x, y, zc], [.085, .085, .04], WC),
                      *[ball(f"leaf{i}{j}", [x+u, y+v, zc], [.075 if v == 0 else .045, .045 if v == 0 else .085, .03], WC) for j, (u, v) in enumerate(((a*.85, 0), (-a*.85, 0), (0, b*.85), (0, -b*.85)))]]
        elif i == 4:              # running vine
            carve += [rib("vine", [(x-.36+.09*j, y+.055*math.sin(j*math.pi/2)) for j in range(9)]), ball("fl", [x, y, zc], [.10, .10, .045], WC),
                      *[ball(f"vl{j}", [x+u, y+v, zc], [.085, .05, .032], WC) for j, (u, v) in enumerate(((-.27, -.045), (-.09, .045), (.09, -.045), (.27, .045)))]]
        else:                     # paired scrolls
            for s in (1, -1):
                carve.append(rib(f"sc{i}{s}", [(x+s*u*a, y+v*b) for u, v in ((.12, -1), (.12, .2), (.45, .72), (.88, .52), (.78, .12), (.45, .25))]))
            carve += [ball(f"bud{i}", [x, y+b*.72, zc], [.055, .10, .035], WC), ball(f"base{i}", [x, y-b*.85, zc], [.11, .05, .035], WC)]
    carve = [grp("front", carve), grp("back", json.loads(json.dumps(carve)), rotate=[0, 180, 0])]
    metal = [grp("handle", [box("plate", [wi-.055, 1.08, t/2+.006], [.05, .22, .018], I, round=.3), torus("pull", (wi-.055, 1.075, t/2+.042), .062, .014, I, "zy", a0=90, a1=270, m=10, sx=.55),
                            cyl("stem", [wi-.055, 1.137, t/2+.028], .016, .045, I, axis="z"), cyl("stem2", [wi-.055, 1.013, t/2+.028], .016, .045, I, axis="z"), ball("knob", [wi-.055, 1.17, t/2+.012], .032, IRON_L)]),
             grp("hinges", [cyl("barrel", [-wi+.004, 0, t/2+.008], .022, .15, I), box("leafp", [-wi+.045, 0, t/2+.004], [.08, .09, .012], I)], at=[0, 1.20, 0], repeat=lin(ny=3, sy=.83))]
    cut = {"shape": "rect", "at": [0, 0, 0], "size": [round(lw+fw, 3), round(H+fw/2, 3)]}
    return ("Mass: a plank frame round a hinged leaf. Seven sunk panels, each with a raised field carved with crossed leaves, scrolls or a vine, on both faces; iron pull and three hinges.",
            tags("door", ["panelled door", "carved door", "wooden door", "colonial door", "mission door"], {"Wood": mat("lumber"), "Wood_leaf": mat("lumber"), "Metal_leaf": mat("wrought_iron")}, mount="opening", setting=["home", "church"],
                 cut=cut, parts={"leaf": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [-wi, 0, t/2], "axis": [0, 1, 0]}}),
            [L("Wood", frame, .6), L("Wood_leaf", leaf+carve, .55), L("Metal_leaf", metal, .45, .7)])


# ---------------------------------------------------------------- mission capital
def capital_colonial():
    ST, STL, STD = "#bdb49f", "#cfc7b3", "#8d8572"
    bell_r = curve([(.215, .26), (.218, .42), (.235, .56), (.285, .66), (.335, .72)])
    k = [lathe("shaft", [0, 0, 0], [[.232, 0], [.228, .19]], ST),
         lathe("astragal", [0, 0, 0], [[.228, .185], [.262, .198], [.272, .222], [.262, .246], [.232, .260], [.218, .272]], STL),
         lathe("bell", [0, 0, 0], prof(bell_r, .26, .72, 0, 14), ST),
         box("neck_line", [0, .19, 0], [1, .012, 1], STD, mode="sub")]
    def leaf(n, y0, h, r0, r1, w):
        ym = y0+h*.55
        tilt = math.degrees(math.atan2(r1-r0, h))
        return grp(n, [S("sphere", "blade", [0, 0, 0], [w, h*1.05, .075], STL),
                       box("rib", [0, -.01, .040], [.016, h*.95, .03], STD, mode="sub"),
                       box("vein", [.036, 0, .040], [.011, h*.55, .025], STD, mode="sub", rotate=[0, 0, -32]),
                       box("vein2", [-.036, 0, .040], [.011, h*.55, .025], STD, mode="sub", rotate=[0, 0, 32]),
                       cyl("notch", [w*.52, h*.12, 0], w*.14, .2, STD, axis="z", mode="sub", mirror="x"), cyl("notch2", [w*.45, -h*.20, 0], w*.12, .2, STD, axis="z", mode="sub", mirror="x"),
                       ], at=[0, ym-y0, (r0+r1)/2+.008], rotate=[round(tilt, 1), 0, 0])
    def acanthus(n, y0, h, r0, r1, w, turn):
        lf = leaf("leaf", y0, h, r0, r1, w)
        tip = grp("tip", [S("sphere", "curl", [0, h*.95, r1+.028], [w*.60, .060, .115], STL), box("tc", [0, h*.95, r1+.078], [.014, .1, .07], STD, mode="sub")])
        return grp(n, [grp("t", [lf, tip], rotate=[0, turn, 0])], at=[0, y0, 0], repeat=rad(8, 0))
    k += [acanthus("low", .265, .185, .215, .235, .185, 0), acanthus("high", .29, .31, .205, .262, .165, 22.5)]
    def volute(n):
        x = .0
        return grp(n, [cyl("disc", [0, .635, .385], .105, .085, STL, axis="x", round=.1),
                       grp("sp1", [cyl("o", [0, .635, .385], .076, .02, STD, axis="x"), cyl("i", [0, .635, .385], .058, .05, STD, axis="x", mode="sub")], mode="sub", mirror=None),
                       ], rotate=[0, 0, 0])
    vol = []
    for s in (1, -1):
        x = s*.045
        vol += [grp(f"groove{s}", [cyl("o", [x, .628, .383], .074, .022, STD, axis="x"), cyl("i", [x, .636, .378], .052, .05, STD, axis="x", mode="sub")], mode="sub"),
                grp(f"groove_in{s}", [cyl("o", [x, .630, .381], .034, .022, STD, axis="x"), cyl("i", [x, .636, .378], .016, .05, STD, axis="x", mode="sub")], mode="sub")]
    corner = grp("volute", [cyl("disc", [0, .622, .386], .118, .092, STL, axis="x", round=.08), *vol,
                            spl("stalk", [(0, .45, .235, .030), (0, .58, .275, .034), (0, .70, .335, .034), (0, .722, .40, .030)], ST), ball("eye", [.045, .634, .380], .032, STL), ball("eye2", [-.045, .634, .380], .032, STL)])
    k += [grp("corners", [grp("c", [corner], rotate=[0, 45, 0])], repeat=rad(4, 0))]
    abacus = grp("abacus", [box("under", [0, .752, 0], [.72, .062, .72], ST, round=.05), box("slab", [0, .828, 0], [.82, .092, .82], STL, round=.02),
                            box("fillet", [0, .786, 0], [.86, .012, .86], STD, mode="seam", blend=.010)])
    ros = grp("face", [ball("flower", [0, .775, .385], [.12, .12, .085], STL), cyl("eye", [0, .775, .425], .022, .03, STD, axis="z", mode="sub"),
                       box("cutv", [0, .775, .43], [.011, .14, .05], STD, mode="sub"), box("cuth", [0, .775, .43], [.14, .011, .05], STD, mode="sub"),
                       spl("tendril", [(.02, .60, .262, .016), (.07, .70, .30, .016), (.14, .712, .33, .016), (.15, .665, .318, .014), (.11, .662, .305, .012)], STL),
                       spl("tendril_b", [(-.02, .60, .262, .016), (-.07, .70, .30, .016), (-.14, .712, .33, .016), (-.15, .665, .318, .014), (-.11, .662, .305, .012)], STL)])
    k += [abacus, grp("faces", [ros], repeat=rad(4, 0))]
    return ("Mass: a turned bell on a short shaft with an astragal ring, under a square moulded abacus. Two tiers of eight acanthus leaves with cut midribs and curled tips; four corner volutes with spiral grooves; a rosette and tendrils on each face.",
            tags("capital", ["column capital", "corinthian capital", "pillar top", "stone capital", "mission column"], {"Stone": mat("limestone")}, mount="surface", setting=["church"]),
            [L("Stone", k, .85)])


DIRS = {"basket_market": "latin_american/props/containers", "basket_laundry": "latin_american/props/containers", "stirrup": "latin_american/props/travel", "satchel_tooled": "latin_american/props/travel",
        "chest_colonial": "latin_american/props/containers", "hinge_strap": "latin_american/props/hardware", "wheel_cart": "latin_american/props/travel", "cart_wood": "latin_american/props/vehicles",
        "door_panelled": "latin_american/architecture/doors", "capital_colonial": "latin_american/architecture/columns"}


# ================================================================ PART 2
def tiles_barrel():
    C = ["#bd6b45", "#b0603c", "#c67a50"]; CD, BED = "#8c4a2e", "#9a5336"
    a, TL, step = 20.0, .56, .45
    def tile(n, x, z, y, col, up, r0=.150, r1=.122):
        # half tube, wide at the eave end: up = cover, else channel
        t = .030
        o = lathe("o", [0, 0, 0], [[r1, -TL/2], [r0, TL/2]], col, axis="z")
        i = lathe("i", [0, 0, 0], [[r1-t, -TL/2-.02], [r0-t, TL/2+.02]], CD, axis="z", mode="sub")
        half = box("half", [0, .2 if up else -.2, 0], [.5, .4, .8], col, mode="intersect")
        return grp(n, [o, i, half, box("lip", [0, .15 if up else -.15, TL/2-.055], [.5, .4, .012], CD, mode="seam", blend=.008)], at=[x, y, z], rotate=[-3.2, 0, 0])
    k = [box("bed", [0, -.035, 0], [1.54, .07, 1.34], BED, round=.1)]
    for row in range(3):
        z = .40-row*step
        for i, x in enumerate((-.60, -.20, .20, .60)):
            if True: k.append(tile(f"pan{row}_{i}", x, z, .125, C[(row+i) % 3], False, .150, .130))
        for i, x in enumerate((-.40, 0, .40)):
            k.append(tile(f"cover{row}_{i}", x, z+.03, .105, C[(row*2+i+1) % 3], True))
    k += [box("sleeper", [0, -.085, z_], [1.54, .05, .10], CD, round=.2) for z_ in (.55, -.55)]
    h = .11*math.cos(math.radians(a))+.67*math.sin(math.radians(a))
    bed = grp("slope", k, at=[0, h, 0], rotate=[a, 0, 0])
    return ("Mass: a sloping section of mission tile roof. Channel tiles hollow side up, cover tiles over the joints, three overlapping courses on a bed and two battens.",
            tags("roof", ["roof tiles", "barrel tiles", "terracotta roof", "spanish tiles", "clay tile roof"], {"Terracotta": mat("terracotta")}, mount="roof", setting=["church", "home"]),
            [L("Terracotta", [bed], .8)])


def baluster():
    W, WD, WL = "#9c6238", "#754526", "#b0784a"
    def blk(n, y, h): return grp(n, [box("b", [0, y, 0], [.150, h, .150], W, round=.04), box("panel", [0, y, .078], [.095, h-.05, .012], WD, mode="sub", mirror="z"),
                                      box("panel_x", [.078, y, 0], [.012, h-.05, .095], WD, mode="sub", mirror="x")])
    f = curve([(.040, .268), (.058, .295), (.066, .325), (.058, .360), (.040, .395), (.036, .400)], 20)
    g = curve([(.036, .430), (.046, .455), (.070, .515), (.072, .545), (.062, .590), (.040, .650), (.033, .690), (.040, .712)], 20)
    k = [blk("foot", .085, .17), lathe("base", [0, 0, 0], [[.070, .165], [.074, .182], [.056, .196], [.040, .212], [.038, .225], [.050, .245], [.040, .270]], W),
         lathe("bulb", [0, 0, 0], prof(f, .268, .398, 0, 14), WL), cyl("bead1", [0, .413, 0], .056, .032, W, round=.7), cyl("fil1", [0, .392, 0], .046, .012, WD),
         lathe("vase", [0, 0, 0], prof(g, .428, .712, 0, 18), WL), cyl("bead2", [0, .722, 0], .057, .026, W, round=.7), cyl("neck", [0, .745, 0], .038, .03, WD), cyl("bead3", [0, .766, 0], .066, .022, W, round=.6),
         blk("head", .838, .13)]
    return ("Mass: one turned wooden baluster between two square blocks. Lathe turned bulb, long vase and beads; sunk panels on the blocks.",
            tags("baluster", ["banister post", "railing post", "spindle post", "stair post", "turned post"], {"Wood": mat("lumber")}, mount="surface", setting=["home", "church"]),
            [L("Wood", k, .5)])


def tile_talavera():
    CR, BL, BLD, E = "#e8dfc6", "#2c4a86", "#1f3566", "#b9764c"
    s, t = .30, .035; y = t
    def pet(n, r, ang, ln, wd, col=BL, turn=0, h=.008):
        # flat pointed-oval petal: centre at radius r, direction ang (deg), long axis turned by turn more
        x, z = r*math.sin(math.radians(ang)), r*math.cos(math.radians(ang))
        return S("sphere", n, [x, y, z], [wd, h, ln], col, rotate=[0, round(ang+turn, 2), 0])
    q = []
    # axial fleur (towards +z)
    q += [pet("lance", .100, 0, .082, .030), pet("lance_v", .098, 0, .052, .006, CR, h=.012)]
    for sg in (1, -1):
        q += [pet(f"leaf_a{sg}", .088, sg*13, .062, .019, turn=sg*30), pet(f"leaf_b{sg}", .112, sg*14, .052, .015, turn=sg*52), pet(f"inner{sg}", .058, sg*14, .048, .020, turn=sg*8),
              ball(f"dot{sg}", [sg*.040, y, .130], [.014, .011, .014], BL)]
    q += [pet("stem", .048, 0, .045, .014)]
    # corner spray (towards the +x +z corner)
    q += [pet("c_leaf", .160, 45, .075, .030), pet("c_vein", .158, 45, .048, .006, CR, h=.012), ball("c_knob", [.077, y, .077], [.022, .011, .022], BL)]
    for sg in (1, -1):
        q += [pet(f"c_side{sg}", .150, 45+sg*13, .062, .018, turn=sg*48), pet(f"c_curl{sg}", .122, 45+sg*16, .048, .017, turn=sg*80)]
    k = [box("body", [0, t/2, 0], [s, t, s], CR, round=.08), box("edge", [0, .004, 0], [s+.002, .016, s+.002], E),
         grp("quarters", q, repeat=rad(4, 0)),
         ring("ring", y-.004, y+.0045, .033, .026, BL),
         grp("flower", [S("sphere", "p", [0, y+.010, .011], [.012, .009, .024], BL)], repeat=rad(8, 0)), ball("eye", [0, y+.010, 0], [.012, .012, .012], BLD)]
    k += [box("glaze_line", [0, y, .141], [.282, .010, .0045], BL), box("glaze_line2", [.141, y, 0], [.0045, .010, .282], BL)] if False else []
    return ("Mass: one square glazed floor tile with a terracotta edge. A blue pattern in low relief, four-fold: fleurs to the sides, leaf sprays to the corners, a rosette in the middle.",
            tags("tile", ["talavera tile", "floor tile", "painted tile", "mexican tile", "ceramic tile"], {"Ceramic": mat("ceramic")}, mount="surface", setting=["home", "church"], scale=2),
            [L("Ceramic", k, .25)])


def jar_incised():
    C, D, IN = "#cc7650", "#8a4429", "#9c5636"
    f = curve([(.108, 0), (.128, .02), (.172, .09), (.198, .17), (.206, .23), (.196, .29), (.165, .345), (.125, .385), (.110, .405), (.112, .425), (.138, .448)], 20)
    body = [lathe("jar", [0, 0, 0], prof(f, 0, .445, 0, 20), C), lathe("lip", [0, 0, 0], [[.118, .428], [.140, .436], [.146, .450], [.136, .464], [.112, .468]], "#d4825a"),
            lathe("cavity", [0, 0, 0], [[0, .03], [.09, .045], [.172, .17], [.182, .23], [.155, .31], [.092, .39], [.090, .43], [.110, .475], [.115, .50]], IN, mode="sub")]
    y0, y1, n, dp = .200, .302, 18, .0065
    ym, h = (y0+y1)/2, y1-y0
    def cell(nm, sg, start):
        w = 2*math.pi*f(ym)/n
        bars = [box(f"b{j}", [j*.0215, 0, f(ym)-.01], [.0068, .19, .09], D, rotate=[0, 0, sg*52]) for j in (-2, -1, 0, 1, 2)]
        c = [grp("bars", bars), box("clip", [0, 0, f(ym)-.01], [w-.007, h-.014, .1], D, mode="intersect")]
        one = grp("cell", c, at=[0, ym, 0])
        return grp(nm, [grp("turn", [grp("one", c, repeat=rad(n//2, 0))], rotate=[0, start, 0])], at=[0, ym, 0])
    shell = grp("shell", [band("o", f, y0-.02, y1+.02, D, .012), band("i", f, y0-.03, y1+.03, D, -dp) | {"mode": "sub"}], mode="intersect")
    cuts = grp("incised", [cell("a", 1, 0), cell("b", -1, 360/n), shell], mode="sub")
    lines = grp("lines", [grp("rings", [cyl(f"l{i}", [0, y, 0], .3, .0075, D) for i, y in enumerate((y0-.006, y1+.006, y1+.028))]),
                          grp("shell", [band("o", f, y0-.02, y1+.05, D, .012), band("i", f, y0-.03, y1+.06, D, -dp) | {"mode": "sub"}], mode="intersect")], mode="sub")
    return ("Mass: one round water jar with a short neck and rolled lip, hollow. Cut: a broad band of incised basket hatching, cells of slanting strokes turning alternately, between grooves, equally deep all round.",
            tags("jar", ["water jar", "clay pot", "pottery", "vase", "amphora"], {"Terracotta": mat("terracotta", hollow=True)}, setting=["home", "market"], sockets={"water": {"for": "water", "at": [0, .36, 0], "size": .2}}),
            [L("Terracotta", body+[cuts, lines], .7)])


def pouch_cowrie():
    LE, LED, RO, ROD, SH, SHD = "#a9653a", "#6e4024", "#b98a58", "#80582f", "#eee6d2", "#6b5540"
    f = curve([(.075, 0), (.140, .022), (.172, .095), (.160, .185), (.118, .265), (.070, .330), (.048, .368), (.046, .400)], 20)
    bag = [lathe("bag", [0, 0, 0], prof(f, 0, .40, 0, 20), LE),
           lathe("frill", [0, 0, 0], [[.046, .392], [.054, .42], [.076, .468], [.082, .484]], LE),
           grp("scallop", [ball("s", [0, .50, .082], [.07, .085, .07], LED)], repeat=rad(6, 0), mode="sub"),
           lathe("mouth", [0, 0, 0], [[.02, .40], [.050, .45], [.068, .50]], LED, mode="sub"),
           grp("gathers", [spl("g", [(0, .385, .056, .010), (0, .335, .083, .011), (0, .275, .128, .010)], LED)], repeat=rad(11, 0), mode="sub", blend=.006),
           box("floor", [0, -.2, 0], [1, .4, 1], LE, mode="sub")]
    bag[4]["children"] = [grp("t", bag[4]["children"], rotate=[0, 16, 0])]
    cord = [torus(f"wrap{i}", (0, y, 0), r, .0115, RO if i % 2 else ROD, "xz", m=18) for i, (y, r) in enumerate(((.366, .051), (.384, .049), (.400, .050)))]
    for s in (1, -1):
        pts = [(s*.048, .385, .0), (s*.105, .345, .02), (s*.168, .245, .03), (s*.205, .120, .05), (s*.245, .028, .07), (s*.225, .014, .17), (s*.120, .014, .225), (0, .014, .235)]
        cord.append(spl(f"strap{s}", [(*p, .0135) for p in pts], RO))
        cord += [torus(f"knot{s}", (s*.140, .296, .024), .011, .012, ROD, "xy", m=10)]
    cord += [ball("knot_front", [0, .016, .235], [.055, .034, .034], ROD)]
    shells = []
    for i, y in enumerate((.052, .105, .158, .211, .264, .315)):
        r = f(y); sl = math.degrees(math.atan((f(y+.02)-f(y-.02))/.04))
        sc = 1 if i < 5 else .8
        shells.append(grp(f"cowrie{i}", [S("sphere", "shell", [0, 0, 0], [.050*sc, .060*sc, .032], SH), box("slit", [0, 0, .016], [.007, .044*sc, .016], SHD, mode="sub"),
                                         box("teeth", [0, 0, .016], [.020*sc, .0035, .012], SHD, mode="sub", repeat=lin(ny=4, sy=.010*sc))], at=[0, y, r+.004], rotate=[round(sl, 1), 0, 0]))
    return ("Mass: a soft round-bellied leather bag gathered at the neck into a scalloped mouth, symmetric. Gather creases cut radially, cord wraps, a cord strap lying round the foot with a knot, a column of cowrie shells down the front.",
            tags("pouch", ["cowrie bag", "money bag", "coin pouch", "leather pouch", "medicine bag"], {"Leather": mat("leather", hollow=True), "Rope": mat("rope"), "Shell": mat("shell")}, setting=["market"], scale=2),
            [L("Leather", bag, .55), L("Rope", cord, .85), L("Shell", shells, .35)])


RL, RR = .62, .098       # cloth roll length and radius
def roll_end(col):
    return [cyl(f"wind{i}", [0, RR, 0], r, RL+.1, col, axis="x", mode="seam", blend=.008) for i, r in enumerate((.022, .046, .070, .088))]
def around_x(n, patch, count, start=0):
    """patch placed at [x, 0, r]; copies round the roll axis."""
    return grp(n, [grp("turn", [grp("one", patch, repeat=rad(count, 0, "x"))], rotate=[start, 0, 0])], at=[0, RR, 0])


def cloth_kente():
    GOLD, RED_, GRN, BLU, PUR, ORA = "#e0a424", "#b4362a", "#2f7a4a", "#2c4f8c", "#7a3a78", "#d9641e"
    strips = [(GOLD, GRN), (RED_, GOLD), (BLU, ORA), (ORA, PUR), (GOLD, RED_), (GRN, GOLD), (PUR, ORA), (GOLD, BLU)]
    w = RL/len(strips); k, flat = [], []
    for i, (c1, c2) in enumerate(strips):
        x = -RL/2+w*(i+.5)
        k.append(cyl(f"roll{i}", [x, RR, 0], RR, w+.001, c1, axis="x"))
        k.append(around_x(f"blocks{i}", [box("p", [x, 0, RR-.001], [w-.008, .052, .006], c2)], 5, start=(i % 3)*24))
        k.append(around_x(f"bars{i}", [box("p", [x, 0, RR-.001], [w-.008, .010, .008], BLU if c1 != BLU else GOLD)], 10, start=(i % 3)*24+18))
        flat.append(box(f"flat{i}", [x, .008, .185], [w+.001, .016, .37], c1))
        for j in range(3):
            z = .10+j*.118+(.050 if i % 2 else 0)
            if z < .36:
                flat.append(box(f"fb{i}_{j}", [x, .016, z-.008], [w-.008, .005, .052], c2))
                flat.append(box(f"fs{i}_{j}", [x, .016, min(z+.034, .362)], [w-.008, .007, .010], BLU if c1 != BLU else GOLD))
    k += roll_end("#5a2a1c")
    k += flat+[box("floor", [0, -.2, 0], [2, .4, 2], GOLD, mode="sub"),
               box("threads", [0, .016, .2], [.006, .012, .36], "#6a2a1c", mode="seam", blend=.005, repeat=lin(nx=9, sx=w))]
    return ("Mass: a length of strip-woven cloth, rolled at one end with the rest lying flat. Eight sewn strips, each with blocks of a second colour, wound layers cut at the roll ends.",
            tags("cloth", ["kente", "fabric roll", "woven cloth", "textile", "african cloth"], {"Cloth": mat("cotton")}, setting=["market", "home"]),
            [L("Cloth", k, .9)])


def cloth_bogolan():
    INK_, CR, OC = "#2c2622", "#e6dabc", "#a9743f"
    k = [cyl("roll", [0, RR, 0], RR, RL, INK_, axis="x", round=.04), box("flat", [0, .009, .20], [RL, .018, .40], INK_)]
    lines = [-.292, -.205, -.180, -.075, .030, .055, .160, .265, .292]
    for i, x in enumerate(lines):
        c = OC if i in (2, 5) else CR
        k += [cyl(f"ring{i}", [x, RR, 0], RR+.0025, .011, c, axis="x"), box(f"line{i}", [x, .017, .20], [.011, .006, .398], c)]
    # motifs between the lines: zigzags, crosses, dashes
    def motif(kind, x, c):
        if kind == 0: return [box("a", [x-.015, 0, 0], [.012, .046, .006], c, rotate=[0, 0, 40]), box("b", [x+.015, 0, 0], [.012, .046, .006], c, rotate=[0, 0, -40])]
        if kind == 1: return [box("a", [x, 0, 0], [.012, .052, .006], c, rotate=[0, 0, 45]), box("b", [x, 0, 0], [.012, .052, .006], c, rotate=[0, 0, -45])]
        return [box("a", [x-.016, 0, 0], [.022, .022, .006], c, rotate=[0, 0, 45]), box("b", [x+.020, 0, 0], [.012, .034, .006], c)]
    for i, (x, kind, c) in enumerate(((-.249, 0, CR), (-.128, 1, CR), (-.022, 2, OC), (.108, 0, CR), (.213, 1, CR))):
        patch = [grp("m", motif(kind, x, c), at=[0, 0, RR-.0005])]
        k.append(around_x(f"motifs{i}", patch, 8, start=i*17))
        for j in range(5):
            z = .13+j*.062
            k.append(grp(f"fm{i}_{j}", motif(kind, x, c), at=[0, .018, z], rotate=[-90, 0, 0]))
    k += roll_end("#6b5a48")
    k += [box("hem", [0, .012, .405], [RL+.004, .022, .022], "#201b18", round=.4),
          grp("fringe", [box("f", [0, .007, .43], [.013, .014, .045], CR, round=.3)], repeat=lin(nx=20, sx=.031)),
          box("floor", [0, -.2, 0], [2, .4, 2], INK_, mode="sub")]
    return ("Mass: a length of mud-dyed cloth, rolled at one end with the rest lying flat and a knotted fringe. Cream and ochre stripes running round the roll and along the flap, with zigzags, crosses and diamonds between them.",
            tags("cloth", ["bogolan", "mud cloth", "fabric roll", "textile", "african cloth"], {"Cloth": mat("cotton")}, setting=["market", "home"]),
            [L("Cloth", k, .95)])


def loom():
    W, WD, WL, TH, TH2 = "#96603a", "#6a3e22", "#ac7448", "#e4d8bc", "#cabc9c"
    X = .46
    k = [grp("side", [box("skid", [X, .045, 0], [.09, .09, 1.14], W, round=.1),
                      box("post_back", [X, .60, -.40], [.085, 1.16, .085], W, round=.08),
                      box("post_mid", [X, .27, .06], [.07, .42, .07], W, round=.08),
                      box("post_front", [X, .27, .46], [.085, .50, .085], W, round=.08),
                      box("rail", [X, .30, .26], [.05, .05, .44], WL, round=.15),
                      cyl("peg_top", [X+.06, 1.03, -.40], .022, .08, WD, axis="x"), cyl("peg_back", [X+.06, .55, -.40], .022, .08, WD, axis="x"), cyl("peg_f", [X+.06, .42, .46], .022, .08, WD, axis="x"),
                      cyl("skid_peg", [X+.045, .045, -.40], .018, .02, WD, axis="x"), cyl("skid_peg2", [X+.045, .045, .46], .018, .02, WD, axis="x")], mirror="x"),
         box("stretch_back", [0, .06, -.50], [.92, .06, .075], WD), box("stretch_front", [0, .06, .50], [.92, .06, .075], WD),
         cyl("warp_beam", [0, 1.07, -.40], .048, 1.02, W, axis="x"), cyl("back_roller", [0, .60, -.40], .036, 1.0, WL, axis="x"), cyl("cloth_beam", [0, .44, .46], .048, 1.02, W, axis="x"),
         grp("beater", [box("top", [0, .645, .02], [.86, .045, .05], WL, round=.2), box("bot", [0, .455, .02], [.86, .05, .06], WL, round=.2),
                        box("end", [.40, .55, .02], [.045, .22, .045], W, mirror="x"), box("tooth", [0, .55, .02], [.012, .17, .02], WD, repeat=lin(nx=13, sx=.052))]),
         box("beater_rest", [0, .43, .02], [1.0, .035, .045], WD)]
    n, s = 15, .046
    x = [(i-(n-1)/2)*s for i in range(n)]
    cl = [grp("warp_down", [rod("t", (0, 1.07, -.352), (0, .60, -.364), .0105, TH)], repeat=lin(nx=n, sx=s)),
          grp("warp_flat", [rod("t", (0, .60, -.366), (0, .50, .0), .0105, TH), rod("u", (0, .50, .0), (0, .485, .20), .0105, TH)], repeat=lin(nx=n, sx=s)),
          cyl("wound_top", [0, 1.07, -.40], .056, n*s+.01, TH2, axis="x"),
          box("web", [0, .487, .315], [n*s, .022, .25], TH, round=.3), cyl("wound_front", [0, .44, .46], .064, n*s+.01, TH, axis="x"),
          box("weft", [0, .50, .31], [n*s+.1, .008, .008], TH2, mode="seam", blend=.006, repeat=lin(nz=6, sz=.036)),
          box("wraps", [0, 1.07, -.40], [.007, .14, .14], TH2, mode="seam", blend=.006, repeat=lin(nx=14, sx=.048))]
    return ("Mass: a small upright-and-flat strip loom in a pegged frame, symmetric. Skids, posts and stretchers; warp beam on tall back posts, cloth beam in front, a comb beater between; warp threads from beam to woven web.",
            tags("loom", ["weaving loom", "strip loom", "hand loom", "weaving frame"], {"Wood": mat("lumber"), "Cloth": mat("cotton")}, setting=["home", "market"]),
            [L("Wood", k, .65), L("Cloth", cl, .9)])


def trap_fish():
    CA, CB, CD = "#d9b072", "#bd9154", "#8f693a"
    g = curve([(.040, 0), (.058, .10), (.112, .28), (.178, .48), (.218, .68), (.228, .80), (.222, .88)], 20)
    ys = [0, .14, .30, .48, .68, .88]
    n = 15
    ribs = grp("ribs", [rod(f"r{i}", (0, a, g(a)), (0, b, g(b)), .0095, CA) for i, (a, b) in enumerate(zip(ys, ys[1:]))]+[ball(f"j{i}", [0, y, round(g(y), 4)], .019, CA) for i, y in enumerate(ys)], repeat=rad(n, 0))
    def hoop(nm, y, r, t, c): return grp(nm, [lathe("o", [0, 0, 0], [R([r-t*.7, -t]), R([r+t*.45, -t*.85]), R([r+t, 0]), R([r+t*.45, t*.85]), R([r-t*.7, t])], c), cyl("i", [0, 0, 0], r-t*.7, t*4, c, mode="sub")], at=[0, y, 0])
    k = [ribs]+[hoop(f"h{i}", y, g(y)+.004, .0115 if 0 < i < 7 else .012, CB) for i, y in enumerate(ys[1:-1], 1)]
    k += [hoop("mouth", .875, g(.875), .020, CB), hoop("mouth2", .845, g(.845)+.008, .012, CD)]
    k += [ring("tip_bind", .03, .11, .066, .030, CD), ring("tip_end", -.01, .035, .052, .028, CA), hoop("tip_cord", .055, .066, .010, CB), hoop("tip_cord2", .09, .070, .010, CB)]
    k += [grp("funnel", [rod("f", (0, .88, .212), (0, .63, .075), .0095, CB)], repeat=rad(n//2+3, 0)), hoop("throat", .63, .075, .012, CD)]
    tilt = math.degrees(math.atan((.228-.045)/.82))
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    low = min(y*s-(g(y)+.012)*c for y in [i/40*.88 for i in range(41)])
    X0 = -.43
    trap = grp("trap", k, at=[X0, round(-low-.003, 4), 0], rotate=[0, 0, round(-(90-tilt), 2)])
    return ("Mass: a conical fish trap of split cane lying on its side. Fifteen long ribs bent over hoops, a bound narrow tail, a thick mouth rim and an inward funnel of canes.",
            tags("fish_trap", ["basket trap", "fishing basket", "eel trap", "cage trap"], {"Wicker": mat("wicker")}, setting=["home", "market"]),
            [L("Wicker", [trap], .8)])


def spindle():
    W, WD, WL, CO, COD = "#8d5a34", "#4f2f1b", "#b07c4a", "#efe9da", "#d3cab4"
    k = [lathe("shaft", [0, 0, 0], [[0, 0], [.006, .02], [.0105, .07], [.0105, .33], [.0075, .41], [.0065, .425]], W),
         lathe("whorl", [0, .09, 0], [[.012, -.028], [.040, -.022], [.068, -.006], [.070, .006], [.052, .018], [.018, .026]], WL),
         ring("whorl_line", .094, .101, .085, .052, WD, mode="seam", blend=.005),
         cyl("boss", [0, .118, 0], .019, .012, WD, round=.3), ball("nock", [0, .428, 0], .022, WD)]
    cop = [lathe("cop", [0, 0, 0], [[.016, .122], [.037, .140], [.040, .165], [.033, .195], [.018, .215], [.012, .222]], CO),
           grp("turns", [ring("t", -.0025, .0025, .06, .030, COD)], at=[0, .168, 0], repeat=lin(ny=7, sy=.012), mode="seam", blend=.005),
           torus("tie", (0, .405, 0), .012, .010, CO, "xz", m=12)]
    cx, cy = .125, .055
    puff = [ball(f"p{i}", [cx+x, cy+y, z], d, CO, blend=.004) for i, (x, y, z, d) in enumerate([(0, 0, 0, .070), (.040, -.010, .010, .055), (-.035, -.012, .005, .052), (.012, .030, -.005, .052),
            (-.020, .025, .015, .045), (.030, .022, .016, .040), (.005, -.022, .025, .050), (.000, .000, -.028, .055)])]
    thread = [(0, .405, .010, .0100), (.035, .385, .012, .010), (.075, .30, .010, .010), (.092, .21, .006, .010), (.120, .14, .004, .010), (.123, .082, .0, .011)]
    feed = [(.028, .140, .022, .010), (.055, .085, .030, .010), (.092, .052, .022, .010)]
    def line(n, pts): return [rod(f"{n}{i}", a[:3], b[:3], .0048, CO) for i, (a, b) in enumerate(zip(pts, pts[1:]))]+[ball(f"{n}k{i}", list(p[:3]), .0096, CO) for i, p in enumerate(pts[1:-1])]
    cop += puff+line("thread", thread)+line("feed", feed)
    return ("Mass: a drop spindle standing on its point. Turned shaft with a nock, a disc whorl, the wound cop above it; the thread running over the top to a tuft of raw cotton.",
            tags("spindle", ["drop spindle", "hand spindle", "spinning tool", "thread spindle", "cotton spindle"], {"Wood": mat("lumber"), "Cotton": mat("cotton")}, mount="held", setting=["home", "market"]),
            [L("Wood", k, .55), L("Cotton", cop, .95)])


DIRS.update({"tiles_barrel": "latin_american/architecture/roofs", "baluster": "latin_american/architecture/stairs", "tile_talavera": "latin_american/architecture/floors",
             "jar_incised": "african/props/ceramics", "pouch_cowrie": "african/props/clothing", "cloth_kente": "african/props/household", "cloth_bogolan": "african/props/household",
             "loom": "african/props/workshop", "trap_fish": "african/props/fishing", "spindle": "african/props/workshop"})


if __name__ == "__main__":
    memo = ROOT / "_scratch/la04/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or DIRS:
        d = ROOT / DIRS[t] / t / "candidates"; d.mkdir(parents=True, exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
