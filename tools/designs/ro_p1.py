"""Roman props, batch ro_p1: vessels, baskets, crates, kitchen and bath things.
Usage: python tools/designs/ro_p1.py [name ...]   writes candidates/cNN.json"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, grp, lin, rad, L, horn, almond
from fantasy_kit import chain

CLAY, CLAY_D, BLACK, RED = "#b5603c", "#8f4a30", "#2e2f31", "#c0582f"
OAK, OAK_L, OAK_D, PALE = "#7a5436", "#916845", "#4a2f20", "#98714a"
WICK, WICK_L, STRAW, STRAW_D = "#a67a42", "#bd9255", "#b69255", "#8c6c3c"
IRON, BRONZE, BRONZE_L, COPPER = "#565a5f", "#8a6d3a", "#a8874a", "#94603c"
GLASS, GLASS_D, MARBLE, MARBLE_D, STONE, STONE_D = "#8fc3b4", "#6fa596", "#dcd8cf", "#c3beb2", "#9a968c", "#7f7b72"


# ---------------------------------------------------------------- turned shapes
def curve(keys):
    """Monotone cubic r(y) through keys [(r, y)]."""
    y = [k[1] for k in keys]; r = [k[0] for k in keys]; n = len(y)
    d = [(r[i+1]-r[i])/(y[i+1]-y[i]) for i in range(n-1)]
    m = [d[0]] + [0 if d[i-1]*d[i] <= 0 else 2/(1/d[i-1]+1/d[i]) for i in range(1, n-1)] + [d[-1]]
    def f(t):
        t = min(max(t, y[0]), y[-1]); i = max(j for j in range(n-1) if y[j] <= t)
        h = y[i+1]-y[i]; s = (t-y[i])/h
        return (2*s**3-3*s*s+1)*r[i]+(s**3-2*s*s+s)*h*m[i]+(3*s*s-2*s**3)*r[i+1]+(s**3-s*s)*h*m[i+1]
    f.y0, f.y1 = y[0], y[-1]
    return f


def smooth(keys):
    """Natural cubic r(y): no curvature jumps, so no bands on a glossy body."""
    from scipy.interpolate import CubicSpline
    s = CubicSpline([k[1] for k in keys], [k[0] for k in keys], bc_type="natural")
    f = lambda t: float(s(min(max(t, keys[0][1]), keys[-1][1])))
    f.y0, f.y1 = keys[0][1], keys[-1][1]
    return f


def turned(n, pts, c, **k):
    y0, y1 = pts[0][1], pts[-1][1]; mid = (y0+y1)/2
    return {"name": n, "brush": "lathe", "at": [0, round(mid, 4), 0], "profile": [[round(max(r, 0), 4), round(y-mid, 4)] for r, y in pts], "color": c, "blend": k.pop("blend", 0), **k}


def body(n, f, c, grow=0, N=20, **k):
    ys = [f.y0+(f.y1-f.y0)*i/(N-1) for i in range(N)]
    return turned(n, [(f(y)+grow, y) for y in ys], c, **k)


def bore(n, f, t, floor, c, N=20, over=.04, **k):
    """The inside of a vessel: the outline moved in by the wall t, open past the top."""
    def r(y): return min(f(y+t*j/10)-t*math.sqrt(1-(j/10)**2) for j in range(-10, 11))
    ys = [floor+(f.y1-floor)*i/(N-2) for i in range(N-1)]
    pts = [(r(y), y) for y in ys]; pts[0] = (pts[0][0]*.9, pts[0][1])
    return turned(n, pts+[(f(f.y1)-t, f.y1+over)], c, mode="sub", **k)


def torus(n, at, R, r, c, **k):
    """R ring radius, r tube radius, axis y."""
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, mode="sub", blend=r*.9)], at=at, **k)


def spline(n, pts, c, **k):
    return {"name": n, "points": [[round(q, 4) for q in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def strap(n, xy, r, c, blend, **k):
    """Strap handle in the x-y plane, mirrored: two strands side by side melted flat; both ends grow out of the body."""
    return grp(n, [spline("a", [(x, y, r*.6, q) for x, y, q in xy], c), spline("b", [(x, y, -r*.6, q) for x, y, q in xy], c, blend=r*.8)], blend=blend, mirror="x", **k)


def T(is_, aka, layers, mount="ground", setting=("home",), **k):
    return {"schema": 1, "is": is_, "aka": aka, "setting": list(setting), "mount": mount, "layers": layers, **k}


D = {}
def design(path, n):
    def reg(f):
        D[path.split("/")[1]] = (path, n, f); return f
    return reg


# ---------------------------------------------------------------- pottery
@design("containers/amphora", 38)
def amphora():
    f = curve([(.022, 0), (.034, .05), (.075, .13), (.15, .30), (.192, .48), (.197, .60), (.175, .69), (.115, .755), (.072, .81), (.063, .90), (.066, .955), (.092, .985), (.095, 1.01)])
    r = .021
    h = [(.05, .945, r), (.13, .955, r), (.175, .92, r), (.178, .83, r), (.165, .75, r), (.135, .70, r*1.1)]
    sh = [body("Body", f, CLAY, N=22), strap("Handles", h, r, CLAY, .025), torus("Lip", [0, 1.0, 0], .078, .02, CLAY, blend=.012),
          bore("Inside", f, .022, .2, CLAY_D), box("throw", [0, .46, 0], [1, .007, 1], CLAY_D, mode="seam", blend=.005, repeat=lin(ny=3, sy=.11))]
    return ("Mass: one turned body from spike to lip. Cut: the hollow, open at the mouth; throwing lines. Repeats: two strap handles (mirror x). Joints: handles blended into neck and shoulder.",
            T("amphora", ["wine jar", "oil jar", "clay jar", "pot"], {"Terracotta": {"material": "terracotta"}}, setting=("harbour", "market")), [L("Terracotta", sh)])


@design("containers/amphora_flat", 1)
def amphora_flat():
    f = curve([(.105, 0), (.108, .022), (.085, .038), (.12, .09), (.17, .20), (.208, .33), (.215, .41), (.19, .48), (.125, .535), (.083, .575), (.075, .66), (.085, .705), (.11, .73), (.112, .75)])
    r = .02
    h = [(.055, .69, r), (.15, .71, r), (.195, .665, r), (.195, .58, r), (.175, .51, r), (.145, .47, r*1.1)]
    sh = [body("Body", f, CLAY, N=22), strap("Handles", h, r, CLAY, .025), torus("Lip", [0, .742, 0], .093, .02, CLAY, blend=.012),
          torus("Foot", [0, .016, 0], .092, .016, CLAY, blend=.01), bore("Inside", f, .022, .06, CLAY_D),
          box("throw", [0, .25, 0], [1, .006, 1], CLAY_D, mode="seam", blend=.004, repeat=lin(ny=2, sy=.13))]
    return ("Mass: turned body with a foot ring, broad shoulder, narrow neck. Cut: the hollow. Repeats: two strap handles (mirror x).",
            T("amphora", ["wine jar", "oil jar", "clay jar", "jug"], {"Terracotta": {"material": "terracotta"}}, setting=("market", "kitchen")), [L("Terracotta", sh)])


@design("containers/dolium", 11)
def dolium():
    f = curve([(.24, 0), (.31, .06), (.44, .24), (.525, .46), (.545, .64), (.515, .80), (.43, .93), (.31, 1.02), (.27, 1.07), (.285, 1.12)])
    lug = [(.36, .985, .035), (.45, 1.01, .033), (.495, .95, .033), (.46, .87, .038)]
    sh = [body("Body", f, CLAY, N=22), grp("Lugs", [spline("lug", [(x, y, 0, q) for x, y, q in lug], CLAY)], blend=.04, mirror="x"),
          torus("Rim", [0, 1.12, 0], .29, .052, CLAY, blend=.025), bore("Inside", f, .055, .08, CLAY_D),
          box("girth", [0, .5, 0], [2, .016, 2], CLAY_D, mode="seam", blend=.01, repeat=lin(ny=2, sy=.3)),
          box("neck_line", [0, .955, 0], [2, .012, 2], CLAY_D, mode="seam", blend=.008)]
    return ("Mass: huge round turned belly. Cut: thick-walled hollow. Added: rolled rim, two small lugs (mirror x). Joints: coil lines as seams.",
            T("dolium", ["storage jar", "big pot", "grain jar", "pithos", "urn"], {"Terracotta": {"material": "terracotta"}}, setting=("farm", "shop")), [L("Terracotta", sh)])


@design("containers/olla_handled", 1)
def olla():
    f = curve([(.085, 0), (.095, .018), (.125, .06), (.162, .125), (.172, .18), (.158, .232), (.118, .27), (.103, .287), (.112, .305), (.13, .318)])
    lug = [(.11, .272, .013), (.168, .282, .012), (.182, .245, .012), (.155, .212, .015)]
    sh = [body("Body", f, CLAY, N=20), grp("Handles", [spline("loop", [(x, y, 0, q) for x, y, q in lug], CLAY)], blend=.012, mirror="x"),
          torus("Rim", [0, .318, 0], .12, .016, CLAY, blend=.008), bore("Inside", f, .016, .022, CLAY_D),
          box("lines", [0, .175, 0], [1, .004, 1], CLAY_D, mode="seam", blend=.003, repeat=lin(ny=3, sy=.02))]
    return ("Mass: round turned belly, wide neck. Cut: the hollow. Added: rolled rim, two small loop handles (mirror x).",
            T("pot", ["cooking pot", "olla", "clay pot", "jar"], {"Terracotta": {"material": "terracotta"}}, mount="surface", setting=("kitchen", "home")), [L("Terracotta", sh)])


def leaves(n, R, y, count, a, b, tilt, c, both=False):
    """Pointed leaves standing round a turned body, to be clipped to a shell. both: they lean left and right in turn."""
    return [grp(f"{n}{i}", [ball("leaf", [0, y, R], [a, b, R*.5], c, rotate=[0, 0, tilt if not both or i % 2 else -tilt])], rotate=[0, 360*i/count, 0]) for i in range(count)]


@design("tableware/bowl_samian", 2)
def bowl():
    f = curve([(.11, .035), (.165, .055), (.21, .095), (.233, .14), (.24, .17), (.247, .215), (.252, .232)])
    foot = curve([(.128, 0), (.124, .018), (.11, .045)])
    relief = grp("Relief", [body("shell", f, "#d06c40", grow=.012), bore("shell_in", f, .01, .05, RED),
                            grp("band", [grp(f"l{i}", [almond("leaf", [0, .131, .215], .024, .042, .09, "#d06c40"), box("rib", [0, .128, .215], [.006, .06, .12], "#a94a27", mode="sub")], rotate=[0, 360*i/14, 0]) for i in range(14)], mode="intersect")])
    sh = [body("Body", f, RED), body("Foot", foot, RED, blend=.012), bore("Inside", f, .018, .06, "#a94a27"), relief,
          torus("Rim", [0, .232, 0], .242, .013, RED, blend=.006), torus("upper", [0, .181, 0], .243, .007, RED), torus("lower", [0, .081, 0], .199, .007, RED)]
    return ("Mass: turned bowl on a foot ring. Cut: the hollow. Added: rounded rim, two ridges, a row of fourteen upright pointed leaves between two thin rolls.",
            T("bowl", ["samian ware", "terra sigillata", "red bowl", "dish"], {"Terracotta": {"material": "terracotta", "finish": ["glazed"]}}, mount="surface", setting=("home", "kitchen"), scale=2),
            [L("Terracotta", sh, .25)])


@design("containers/krater", 18)
def krater():
    f = curve([(.10, .13), (.19, .165), (.245, .235), (.258, .31), (.248, .40), (.25, .48), (.28, .55), (.335, .60), (.345, .62)])
    foot = curve([(.19, 0), (.188, .03), (.12, .055), (.07, .09), (.075, .125), (.12, .16)])
    handle = [(.22, .235, 0, .028), (.33, .245, 0, .024), (.375, .31, 0, .023), (.35, .385, 0, .023), (.30, .40, 0, .025), (.235, .345, 0, .028)]
    sh = [body("Body", f, BLACK, N=22), body("Foot", foot, BLACK, blend=.02), grp("Handles", [spline("loop", handle, BLACK)], blend=.02, mirror="x"),
          torus("Rim", [0, .622, 0], .335, .022, BLACK, blend=.01), bore("Inside", f, .028, .18, "#242527")]
    red = [body("shell", f, RED, grow=.007), bore("shell_in", f, .012, .2, RED),
           grp("band", leaves("l", .262, .47, 16, .046, .11, 42, RED, both=True) + [torus("stem", [0, .47, 0], .26, .008, RED), torus("hi", [0, .545, 0], .285, .012, RED), torus("lo", [0, .395, 0], .256, .012, RED)], mode="intersect")]
    return ("Mass: wide-mouthed turned bowl on a moulded foot. Cut: the hollow. Added: two loop handles low on the belly (mirror x), a red band of leaves clipped to the wall.",
            T("krater", ["wine bowl", "mixing bowl", "vase", "crater"], {"Terracotta": {"material": "terracotta", "finish": ["painted", "glazed"]}, "Terracotta_band": {"material": "terracotta", "finish": ["painted"]}},
              mount="surface", setting=("home", "palace"), sockets={"wine": {"for": "wine", "at": [0, .54, 0], "size": .5}}),
            [L("Terracotta", sh, .25), L("Terracotta_band", red, .3)])


@design("containers/urn", 13)
def urn():
    f = curve([(.135, 0), (.135, .02), (.105, .035), (.085, .07), (.115, .11), (.17, .19), (.205, .28), (.207, .34), (.17, .385), (.165, .40), (.18, .42)])
    handle = [(.165, .365, .019), (.245, .375, .017), (.27, .33, .017), (.235, .285, .016), (.19, .27, .02)]
    sh = [body("Body", f, MARBLE, N=22), grp("Handles", [spline("loop", [(x, y, 0, q) for x, y, q in handle], MARBLE)], blend=.016, mirror="x"),
          torus("Foot", [0, .02, 0], .127, .018, MARBLE, blend=.008), torus("Rim", [0, .42, 0], .175, .016, MARBLE, blend=.006),
          bore("Inside", f, .024, .1, MARBLE_D), box("line", [0, .375, 0], [1, .006, 1], MARBLE_D, mode="seam", blend=.004)]
    dome = curve([(.195, .432), (.19, .452), (.165, .462), (.145, .50), (.10, .535), (.04, .553), (.025, .56), (.045, .585), (.044, .60), (.022, .622), (0, .645)])
    lid = [body("Dome", dome, MARBLE, N=22), cyl("seat", [0, .42, 0], .14, .04, MARBLE_D)]
    return ("Mass: turned marble urn and a separate domed lid with a knob. Cut: the hollow under the lid. Added: two handles (mirror x).",
            T("urn", ["ash urn", "cinerary urn", "funeral urn", "vase"], {"Marble": {"material": "marble", "finish": ["polished"]}, "Marble_lid": {"material": "marble", "finish": ["polished"]}},
              mount="surface", setting=("graveyard", "shrine"), parts={"lid": {"layers": ["Marble_lid"], "joint": "loose"}}),
            [L("Marble", sh, .35), L("Marble_lid", lid, .35)])


# ---------------------------------------------------------------- wood and weave
@design("containers/barrel_oak", 1)
def barrel():
    H = .95
    f = curve([(.29, 0), (.33, .12), (.362, .30), (.372, .475), (.362, .65), (.33, .83), (.29, H)])
    wood = [body("Staves", f, OAK), cyl("head_top", [0, H, 0], .258, .11, OAK, mode="sub"), cyl("head_bot", [0, 0, 0], .258, .09, OAK, mode="sub"),
            box("stave_joints", [0, H/2, 0], [.007, H+.1, .12], OAK_D, mode="seam", blend=.007, repeat=rad(22, .345)),
            box("boards", [0, H-.055, 0], [.007, .03, .8], OAK_D, mode="seam", blend=.006, repeat=lin(nx=4, sx=.13))]
    iron = []
    for i, y in enumerate((.055, .185, .305, .645, .765, .895)):
        g = curve([(f(y-.026)+.009, y-.026), (f(y)+.009, y), (f(y+.026)+.009, y+.026)])
        iron.append(grp(f"hoop{i}", [body("o", g, IRON, N=5), body("i", curve([(f(y-.026)-.006, y-.06), (f(y)-.006, y), (f(y+.026)-.006, y+.06)]), IRON, N=5, mode="sub"),
                                      ball("rivet", [0, y, f(y)+.008], [.024, .024, .016], IRON)]))
    return ("Mass: bulging turned body. Cut: both heads sunk inside the chime; 22 stave joints by one radial seam; head boards. Added: six iron hoops with a rivet each.",
            T("barrel", ["cask", "keg", "wine barrel", "tun"], {"Wood": {"material": "oak", "hollow": True}, "Metal": {"material": "iron"}}, setting=("harbour", "tavern")),
            [L("Wood", wood), L("Metal", iron, .5, 1)])


def stakes(n, f, grow, count, w, c, y0, y1):
    R = max(f(y0+(y1-y0)*i/10) for i in range(11))
    return grp(n, [body("shell", f, c, grow=grow), box("trim", [0, (y0+y1)/2, 0], [2*R+1, y1-y0, 2*R+1], c, mode="intersect"),
                   grp("ribs", [box("rib", [0, (y0+y1)/2, 0], [w, y1-y0, R], c, repeat=rad(count, R*.75))], mode="intersect")])


@design("containers/basket_handled", 1)
def basket_handled():
    f = curve([(.16, 0), (.175, .03), (.195, .12), (.22, .24), (.245, .34)])
    sh = [body("Body", f, WICK), box("weave", [0, .17, 0], [1, .011, 1], OAK_D, mode="seam", blend=.011, chamfer=True, repeat=lin(ny=8, sy=.034)),
          stakes("Stakes", f, .009, 24, .02, WICK_L, .02, .32), bore("Inside", f, .022, .03, "#7d5a30")]
    twist = grp("twist", [grp(f"t{i}", [box("cut", [0, .34, .248], [.01, .09, .09], OAK_D, rotate=[0, 0, 40])], rotate=[0, 12*i, 0]) for i in range(30)], mode="seam", blend=.01)
    rim = grp("Rim", [torus("roll", [0, .34, 0], .242, .026, WICK_L), twist])
    loop = grp("Handles", [torus("loop", [0, 0, 0], .07, .017, WICK_L, rotate=[0, 0, 90])], at=[.247, .385, 0], mirror="x")
    base = torus("Base", [0, .018, 0], .158, .018, WICK_L)
    return ("Mass: tapering turned basket. Cut: the hollow; woven rows as repeated V seams. Added: upright stakes clipped to the wall, a twisted rim roll, a base roll, two loop handles (mirror x).",
            T("basket", ["wicker basket", "hamper", "log basket", "laundry basket"], {"Wicker": {"material": "wicker"}}, setting=("home", "market")), [L("Wicker", sh+[rim, base, loop], .9)])


@design("containers/basket_lidded", 1)
def basket_lidded():
    f = curve([(.17, 0), (.20, .03), (.245, .12), (.262, .22), (.248, .31), (.215, .37), (.21, .39)])
    coil = lambda y, n, s: box("coils", [0, y, 0], [1, .012, 1], STRAW_D, mode="seam", blend=.013, chamfer=True, repeat=lin(ny=n, sy=s))
    sh = [body("Body", f, STRAW, N=20), coil(.19, 10, .036), box("stitch", [0, .2, 0], [.006, .5, .14], STRAW_D, mode="seam", blend=.005, repeat=rad(20, .24)),
          bore("Inside", f, .024, .035, "#7a5e34"), torus("Lip", [0, .388, 0], .207, .017, STRAW),
          grp("Handles", [torus("loop", [0, 0, 0], .052, .015, STRAW)], at=[.262, .29, 0], mirror="x")]
    dome = curve([(.238, .39), (.245, .412), (.225, .432), (.16, .468), (.09, .50), (.035, .515)])
    lid = [body("Dome", dome, STRAW), coil(.47, 4, .028), cyl("neck", [0, .522, 0], .026, .03, STRAW),
           ball("knob", [0, .548, 0], [.095, .055, .095], STRAW, blend=.01), cyl("seat", [0, .378, 0], .184, .032, STRAW_D)]
    return ("Mass: round coiled basket and a loose conical lid. Cut: the hollow; coils as repeated V seams, stitch columns by one radial seam. Added: lip, two small loops (mirror x), knob.",
            T("basket", ["lidded basket", "coiled basket", "hamper", "storage basket"], {"Straw": {"material": "straw"}, "Straw_lid": {"material": "straw"}},
              parts={"lid": {"layers": ["Straw_lid"], "joint": "loose"}}), [L("Straw", sh, .9), L("Straw_lid", lid, .9)])


@design("containers/crate_slatted", 1)
def crate_slatted():
    W, Dp, H, t = .66, .46, .38, .024
    ys = dict(ny=4, sy=.091)
    wood = [box("posts", [W/2-t-.022, H/2+.012, Dp/2-t-.022], [.046, H+.02, .046], OAK_D, mirror="xz", round=.08),
            box("slat_long", [0, .19, Dp/2-t/2], [W, .064, t], OAK_L, mirror="z", round=.1, repeat=lin(**ys)),
            box("slat_end", [W/2-t/2, .19, 0], [t, .064, Dp-2*t], OAK, mirror="x", round=.1, repeat=lin(**ys)),
            box("bottom", [0, .058, 0], [.115, .026, Dp-2*t+.01], PALE, round=.1, repeat=lin(nx=5, sx=.124)),
            box("runner", [W/2-.11, .02, 0], [.07, .06, Dp-.01], OAK_D, mirror="x"),
            ]
    nails = [grp("nails", [ball("nail", [0, 0, 0], [.018, .018, .012], IRON)], at=[W/2-t-.022, .19, Dp/2], repeat=lin(**ys), mirror="xz")]
    return ("Mass: four corner posts with four slats a side. Cut: the gaps between slats; open top. Repeats: slats (linear y), bottom boards (linear x), everything mirrored; nail heads; two runners.",
            T("crate", ["box", "fruit crate", "wooden crate", "slatted box"], {"Wood": {"material": "lumber"}, "Metal": {"material": "iron"}}, setting=("market", "harbour")),
            [L("Wood", wood), L("Metal", nails, .5, 1)])


@design("containers/crate_braced", 1)
def crate_braced():
    W, Dp, H = .82, .64, .66
    w, pr = .075, .022
    core = [box("core", [0, H/2, 0], [W-2*pr, H, Dp-2*pr], OAK),
            box("boards", [0, H/2, 0], [W+.2, .008, Dp+.2], OAK_D, mode="seam", blend=.007, repeat=lin(ny=5, sy=.11))]
    len_f, ang_f = math.hypot(W-2*w, H-2*w), math.degrees(math.atan2(H-2*w, W-2*w))
    len_s, ang_s = math.hypot(Dp-2*w, H-2*w), math.degrees(math.atan2(H-2*w, Dp-2*w))
    frame = [box("posts", [W/2-w/2, H/2, Dp/2-w/2], [w, H, w], OAK_L, mirror="xz", round=.06),
             box("rail_x", [0, H/2, Dp/2-pr], [W-w, w, 2*pr], PALE, mirror="z", round=.06, repeat=lin(ny=2, sy=H-w)),
             box("rail_z", [W/2-pr, H/2, 0], [2*pr, w, Dp-w], PALE, mirror="x", round=.06, repeat=lin(ny=2, sy=H-w)),
             grp("brace_f", [box("b", [0, H/2, Dp/2-pr], [len_f, w*.9, 2*pr-.006], PALE, rotate=[0, 0, ang_f], round=.06)]),
             grp("brace_b", [box("b", [0, H/2, -Dp/2+pr], [len_f, w*.9, 2*pr-.006], PALE, rotate=[0, 0, -ang_f], round=.06)]),
             grp("brace_s", [box("b", [W/2-pr, H/2, 0], [2*pr-.006, w*.9, len_s], PALE, rotate=[ang_s, 0, 0], round=.06)]),
             grp("brace_s2", [box("b", [-W/2+pr, H/2, 0], [2*pr-.006, w*.9, len_s], PALE, rotate=[-ang_s, 0, 0], round=.06)])]
    iron = [grp("corners", [box("cap", [W/2-.05, .05, Dp/2-.05], [.114, .114, .114], IRON, round=.08),
                            box("cut_x", [W/2-.11, .11, Dp/2], [.11, .11, .06], IRON, mode="sub"),
                            ball("n1", [W/2-.075, .03, Dp/2+.008], [.022]*3, IRON), ball("n2", [W/2+.008, .03, Dp/2-.075], [.022]*3, IRON)], mirror="xz"),
            grp("corners_top", [box("cap", [W/2-.05, H-.05, Dp/2-.05], [.114, .114, .114], IRON, round=.08),
                                ball("n1", [W/2-.075, H-.03, Dp/2+.008], [.022]*3, IRON), ball("n2", [W/2+.008, H-.03, Dp/2-.075], [.022]*3, IRON)], mirror="xz")]
    lid = [box("panel", [0, H+.022, 0], [W-.04, .044, Dp-.04], OAK),
           box("boards", [0, H+.04, 0], [W+.2, .03, .008], OAK_D, mode="seam", blend=.007, repeat=lin(nz=4, sz=.13)),
           box("batten", [W/2-.05, H+.035, 0], [w, .056, Dp], OAK_L, mirror="x", round=.06),
           box("edge", [0, H+.035, Dp/2-w/2], [W, .056, w], OAK_L, mirror="z", round=.06),
           grp("lid_brace", [box("b", [0, H+.035, 0], [math.hypot(W-2*w, Dp-2*w), .05, w*.85], PALE, rotate=[0, -math.degrees(math.atan2(Dp-2*w, W-2*w)), 0])])]
    return ("Mass: boarded box with a proud frame. Cut: board joints as seams. Added: posts and rails (mirrored), one diagonal brace a side, nailed iron corner caps; a loose framed lid with its own diagonal.",
            T("crate", ["box", "cargo crate", "shipping crate", "chest"], {"Wood": {"material": "lumber", "hollow": True}, "Metal": {"material": "iron"}, "Wood_lid": {"material": "lumber"}},
              setting=("harbour", "shop"), parts={"lid": {"layers": ["Wood_lid"], "joint": "loose"}}),
            [L("Wood", core+frame), L("Metal", iron, .5, 1), L("Wood_lid", lid)])


# ---------------------------------------------------------------- metal and glass
def arc(n, at, R, r, c, up=True, **k):
    """Half a ring of round bar in the x-y plane: a wire handle."""
    return grp(n, [torus("ring", [0, 0, 0], R, r, c, rotate=[90, 0, 0]), box("half", [0, (R+r) if up else -(R+r), 0], [3*R, 2*(R+r), 6*r], c, mode="intersect")], at=at, **k)


@design("containers/situla_bucket", 1)
def bucket():
    H = .24
    f = curve([(.103, 0), (.105, .012), (.14, H)])
    sh = [body("Body", f, BRONZE, N=6), torus("Foot", [0, .011, 0], .106, .01, BRONZE_L, blend=.004), bore("Inside", f, .01, .014, "#6d552c", N=6),
          torus("Rim", [0, H, 0], .14, .009, BRONZE_L, blend=.003)]
    sh += [torus(f"band{i}", [0, y, 0], f(y)+.001, .0045, BRONZE_L) for i, y in enumerate((.05, .064, .165, .179))]
    sh += [grp("Ears", [torus("eye", [.15, H+.004, 0], .019, .0075, BRONZE, rotate=[90, 0, 0]), box("tab", [.14, H-.022, 0], [.012, .045, .034], BRONZE, round=.3)], mirror="x"),
           arc("Bail", [0, H+.006, 0], .148, .0072, BRONZE_L)]
    return ("Mass: tapering turned pail. Cut: thin-walled hollow. Added: rolled rim and foot, two pairs of raised bands, two eyes (mirror x), a half-ring bail standing up.",
            T("bucket", ["pail", "situla", "bronze bucket", "water bucket"], {"Bronze": {"material": "bronze"}}, setting=("home", "bath"),
              sockets={"water": {"for": "water", "at": [0, .2, 0], "size": .24}}), [L("Bronze", sh, .35, 1)])


@design("containers/bottles_glass", 2)
def bottles():
    w, h = .15, .30
    sq = grp("Square", [box("body", [0, h/2, 0], [w, h, w], GLASS, round=.16),
                        turned("neck", [(.062, h-.015), (.04, h+.02), (.033, h+.05), (.032, h+.15)], GLASS, blend=.02),
                        torus("lip", [0, h+.15, 0], .038, .012, GLASS, blend=.005),
                        cyl("bore", [0, h+.1, 0], .022, .2, GLASS_D, mode="sub"),
                        box("inside", [0, h/2+.008, 0], [w-.026, h-.028, w-.026], GLASS_D, round=.16, mode="sub")], at=[-.092, 0, 0])
    cy, R, t = .095, .115, .012
    round_ = grp("Round", [ball("body", [0, cy, 0], 2*R, GLASS), box("flat", [0, -.1, 0], [.4, .2, .4], GLASS, mode="sub"),
                           cyl("neck", [0, .25, 0], .028, .12, GLASS, blend=.025), torus("lip", [0, .31, 0], .033, .011, GLASS, blend=.005),
                           grp("inside", [ball("hollow", [0, cy, 0], 2*(R-t), GLASS_D), box("floor", [0, .214, 0], [.4, .4, .4], GLASS_D, mode="intersect")], mode="sub"),
                           cyl("bore", [0, .27, 0], .018, .14, GLASS_D, mode="sub")], at=[.095, 0, 0])
    return ("Mass: a square bottle and a round flask standing side by side, touching. Cut: both hollow with thin walls. Added: rolled lips.",
            T("bottle", ["flask", "glass bottles", "vial", "phial"], {"Glass": {"material": "clear_glass"}}, mount="surface", setting=("home", "shop"), scale=2),
            [L("Glass", [sq, round_], .08)])


@design("tableware/jug_glass", 2)
def jug():
    neck = smooth([(.044, .15), (.033, .195), (.030, .235), (.038, .272), (.060, .31)])
    handle = [(x, y, 0, q) for x, y, q in ((.055, .300, .0105), (.092, .304, .0105), (.122, .284, .0105), (.134, .245, .0105), (.122, .195, .0105), (.098, .162, .0115), (.072, .142, .015))]
    sh = [ball("Belly", [0, .097, 0], [.206, .212, .206], GLASS), box("flat", [0, -.1, 0], [.4, .2, .4], GLASS, mode="sub"),
          body("Neck", neck, GLASS, N=14, blend=.05),
          spline("Spout", [(-.03, .28, 0, .022), (-.05, .302, 0, .016), (-.078, .316, 0, .01)], GLASS, blend=.022),
          spline("Handle", handle, GLASS, blend=.012), torus("Foot", [0, .008, 0], .06, .008, GLASS, blend=.006),
          grp("Inside", [ball("hollow", [0, .097, 0], [.19, .196, .19], GLASS_D), box("floor", [0, .214, 0], [.4, .4, .4], GLASS_D, mode="intersect"),
                         bore("throat", neck, .008, .16, GLASS_D, N=14, over=.05) | {"mode": "add", "blend": .035}], mode="sub"),
          spline("Channel", [(-.01, .305, 0, .03), (-.05, .318, 0, .016), (-.09, .328, 0, .012)], GLASS_D, mode="sub", blend=.01),
          box("level", [0, .36, 0], [.3, .09, .3], GLASS_D, mode="sub")]
    return ("Mass: turned round body with a long waisted neck. Cut: thin-walled hollow; lip pinched in at both sides to a trefoil spout. Added: high loop handle blended in, foot ring.",
            T("jug", ["pitcher", "ewer", "glass jug", "carafe"], {"Glass": {"material": "clear_glass"}}, mount="surface", setting=("home", "tavern")), [L("Glass", sh, .08)])


@design("kitchen/cauldron_tripod", 2)
def cauldron_tripod():
    f = curve([(.10, .30), (.21, .33), (.28, .40), (.305, .47), (.29, .55), (.245, .61), (.228, .645), (.245, .675), (.27, .69)])
    pot = [body("Belly", f, COPPER, N=22), torus("Rim", [0, .69, 0], .262, .02, COPPER, blend=.008), bore("Inside", f, .018, .325, "#6c442b"),
           grp("Lugs", [box("plate", [.26, .622, 0], [.075, .05, .07], COPPER, round=.3), torus("eye", [.305, .625, 0], .028, .011, COPPER, rotate=[90, 0, 0])], mirror="x", blend=.006)]
    iron = [torus("Ring", [0, .385, 0], .278, .017, IRON)]
    path = [(.284, .405), (.292, .31), (.31, .19), (.34, .095), (.385, .034), (.432, .017), (.468, .028), (.48, .058), (.462, .078), (.442, .07)]
    for i, a in enumerate((90, 210, 330)):
        iron.append(grp(f"leg{i}", [spline(f"bar{j}", [(x, y, z, .017) for x, y in path], IRON, blend=.012 if j else 0) for j, z in enumerate((-.022, 0, .022))]
                                    + [ball("rivet", [.303, .385, 0], [.02, .028, .028], IRON)], rotate=[0, -a, 0]))
    half = [(.322, .625, 0), (.315, .57, .13), (.252, .502, .25), (.135, .462, .315)]
    wire = [(x, y, z, .012) for x, y, z in [(-x, y, z) for x, y, z in half] + [(0, .45, .332)] + half[::-1]]
    bail = grp("Bail", [spline("wire", wire, IRON), box("grip", [0, .45, .332], [.13, .034, .034], IRON, round=.8),
                        grp("hooks", [torus("hook", [.322, .625, 0], .02, .008, IRON)], mirror="x")])
    return ("Mass: round copper bowl resting in an iron ring riveted to three flat strap legs that curve out and curl at the foot. Cut: the hollow. Added: rolled rim, two lugs, a bail hanging down in front.",
            T("cauldron", ["cooking pot", "kettle", "tripod pot", "stew pot"], {"Copper": {"material": "copper"}, "Iron": {"material": "wrought_iron"}}, setting=("kitchen", "camp"),
              sockets={"stew": {"for": "stew", "at": [0, .6, 0], "size": .45}}), [L("Copper", pot, .35, 1), L("Iron", iron+[bail], .5, 1)])


@design("kitchen/cauldron_hanging", 1)
def cauldron_hanging():
    f = curve([(.055, 0), (.105, .02), (.14, .065), (.148, .11), (.132, .16), (.095, .195), (.088, .215), (.10, .24), (.115, .25)])
    pot = [body("Belly", f, BRONZE, N=22), torus("Rim", [0, .25, 0], .11, .01, BRONZE_L, blend=.004), bore("Inside", f, .011, .018, "#6d552c"),
           torus("Band", [0, .17, 0], .127, .005, BRONZE_L, blend=.002),
           grp("Ears", [torus("eye", [.123, .232, 0], .019, .0085, BRONZE, rotate=[90, 0, 0]), box("tab", [.108, .205, 0], [.022, .045, .03], BRONZE, round=.3)], mirror="x", blend=.004),
           arc("Bail", [0, .232, 0], .123, .0075, BRONZE_L)]
    links, n = chain("Chain", [0, .475, 0], .11, link=.045)
    bottom = .475-n
    iron = [links, torus("joint", [0, bottom-.008, 0], .018, .007, IRON, rotate=[90, 0, 0]),
            cyl("shank", [0, .488, 0], .007, .035, IRON), arc("hook", [-.022, .50, 0], .022, .007, IRON)]
    return ("Mass: round bronze belly, flared neck. Cut: the hollow. Added: rim, band, two eyes, half-ring bail, a short chain and hook above.",
            T("cauldron", ["hanging pot", "kettle", "cooking pot", "bronze pot"], {"Bronze": {"material": "bronze"}, "Iron": {"material": "wrought_iron"}}, mount="ceiling", setting=("kitchen", "camp"),
              sockets={"water": {"for": "water", "at": [0, .2, 0], "size": .17}}), [L("Bronze", pot, .3, 1), L("Iron", iron, .5, 1)])


@design("kitchen/quern_rotary", 1)
def quern():
    R = .25
    chips = lambda r, y, c: [box(f"facet{i}", [math.cos(a)*(r+.045), y, math.sin(a)*(r+.045)], [.1, .09, .2], c, mode="sub", rotate=[(i % 3-1)*14, -math.degrees(a), (i % 2)*16-8])
                             for i, a in enumerate([.4, 1.7, 2.9, 4.1, 5.4])]
    stone = [cyl("trough", [0, .055, 0], R+.055, .11, STONE, round=.2), *chips(R+.055, .02, STONE),
             cyl("well", [0, .11, 0], R+.012, .09, STONE_D, mode="sub", round=.1),
             cyl("bedstone", [0, .112, 0], R-.025, .11, STONE, round=.12), box("crack", [.1, .05, .3], [.006, .2, .1], STONE_D, mode="seam", blend=.006)]
    upper = [cyl("runner", [0, .225, 0], R-.035, .11, STONE, round=.14), *chips(R-.035, .285, STONE),
             cyl("eye", [0, .28, 0], .055, .09, STONE_D, mode="sub", round=.2),
             cyl("socket", [R-.05, .225, 0], .026, .09, STONE_D, axis="x", mode="sub")]
    spindle = [cyl("spindle", [0, .27, 0], .03, .22, OAK, round=.15)]
    handle = [cyl("handle", [R+.02, .225, 0], .022, .17, OAK_L, axis="x", round=.25)]
    return ("Mass: a trough ring holding the bed stone, the runner stone on it. Cut: trough well, the eye, the handle socket, chipped facets. Added: wooden spindle and side handle; the runner turns on the spindle.",
            T("quern", ["hand mill", "millstone", "grain mill", "grinder"], {"Stone": {"material": "stone"}, "Stone_upper": {"material": "stone"}, "Wood": {"material": "oak"}, "Wood_upper": {"material": "oak"}},
              setting=("kitchen", "farm"), parts={"upper": {"layers": ["Stone_upper", "Wood_upper"], "joint": "spin", "pivot": [0, .225, 0], "axis": [0, 1, 0]}}),
            [L("Stone", stone, .95), L("Stone_upper", upper, .95), L("Wood", spindle), L("Wood_upper", handle)])


@design("religious/patera", 1)
def patera():
    f = curve([(.075, .016), (.11, .026), (.14, .05), (.152, .07), (.156, .082)])
    foot = curve([(.082, 0), (.076, .012), (.068, .022)])
    loop = grp("Handles", [torus("loop", [0, 0, 0], .038, .0095, BRONZE_L), box("half", [.04, 0, 0], [.09, .05, .12], BRONZE_L, mode="intersect")], at=[.153, .076, 0], mirror="x", blend=.005)
    boss = turned("Boss", [(.052, .024), (.042, .033), (.032, .048), (.018, .056), (0, .059)], BRONZE_L, blend=.006)
    sh = [body("Dish", f, BRONZE, N=14), body("Foot", foot, BRONZE, N=6, blend=.006), bore("Inside", f, .011, .03, "#7c6134", N=14), boss,
          torus("Rim", [0, .082, 0], .152, .0085, BRONZE_L, blend=.003), torus("circle", [0, .0305, 0], .078, .0035, BRONZE_L), loop]
    return ("Mass: shallow turned dish on a foot. Cut: the hollow. Added: rolled rim, raised centre boss, an engraved circle as a low ridge, two loop handles (mirror x).",
            T("patera", ["offering bowl", "libation dish", "sacrificial bowl", "dish"], {"Bronze": {"material": "bronze", "finish": ["polished"]}}, mount="surface", setting=("shrine",)),
            [L("Bronze", sh, .3, 1)])


@design("bath/strigil_set", 1)
def strigils():
    cx, cy, R = 0, .28, .055
    def scraper(n, x, z, top, tilt, side):
        # grip from the ring down, then a scoop blade curving out to the side
        blade = grp("blade", [horn("curve", [0, 0, 0], .082, .008, .027, 200, 362, .026, BRONZE_L, round=.2),
                              horn("channel", [0, 0, 0], .075, .003, .012, 196, 358, .014, "#6d552c", mode="sub")], at=[-.068, -.135, 0])
        blade["children"][1]["at"] = [0, 0, .012]
        return grp(n, [torus("eye", [0, 0, 0], .016, .0065, BRONZE, rotate=[90, 0, 0]),
                       cyl("grip", [0, -.072, 0], .0095, .115, BRONZE), cyl("collar", [0, -.022, 0], .0135, .014, BRONZE_L, round=.4), cyl("collar2", [0, -.115, 0], .0135, .014, BRONZE_L, round=.4),
                       blade], at=[x, top, z], rotate=[0, 0, tilt], **({"size": 1}))
    a = scraper("strigil_a", -.045, .008, cy-.04, -11, -1)
    b = scraper("strigil_b", -.004, -.008, cy-.053, 2, 1)
    flask = grp("flask", [torus("eye", [0, .0, 0], .015, .006, BRONZE, rotate=[90, 0, 0]),
                          cyl("strap_l", [0, 0, 0], .006, .1, BRONZE) | {}, cyl("neck", [0, -.085, 0], .017, .05, BRONZE_L),
                          torus("lip", [0, -.062, 0], .019, .0075, BRONZE_L), ball("belly", [0, -.155, 0], [.108, .108, .108], BRONZE_L, blend=.014)],
                at=[.052, cy-.042, 0], rotate=[0, 0, 14])
    flask["children"][1] = cyl("stem", [0, -.04, 0], .0065, .06, BRONZE)
    ring_ = [torus("Ring", [cx, cy, 0], R, .0085, BRONZE_L, rotate=[90, 0, 0]), box("staple", [0, cy+R+.004, 0], [.018, .026, .024], BRONZE, round=.3)]
    return ("Mass: a bronze ring carrying two strigils and a round oil flask. Cut: the channel down each curved blade. Added: grips with collars, hanging eyes, flask neck and lip.",
            T("strigil", ["bath scraper", "bath set", "oil flask", "scraper"], {"Bronze": {"material": "bronze"}}, mount="wall", setting=("bath",)),
            [L("Bronze", ring_+[a, b, flask], .3, 1)])


# ---------------------------------------------------------------- round 3: one thing per asset
PARCH, ROPE, TAGC = "#d9c79c", "#8c6c3c", "#cdb983"


@design("containers/bottle_glass_square", 3)
def bottle_square():
    w, h = .15, .31
    sh = [box("body", [0, h/2, 0], [w, h, w], GLASS, round=.16),
          turned("neck", [(.062, h-.015), (.044, h+.018), (.035, h+.04), (.034, h+.082)], GLASS, blend=.02),
          torus("lip", [0, h+.082, 0], .042, .017, GLASS, blend=.006),
          cyl("bore", [0, h+.05, 0], .022, .14, GLASS_D, mode="sub"),
          box("inside", [0, h/2+.008, 0], [w-.026, h-.028, w-.026], GLASS_D, round=.16, mode="sub")]
    return ("Mass: square body. Cut: hollow with thin walls. Added: short neck blended on, thick rolled lip.",
            T("bottle", ["square bottle", "glass bottle", "flask", "vial"], {"Glass": {"material": "clear_glass"}}, mount="surface", setting=("home", "shop"), scale=2),
            [L("Glass", sh, .08)])


@design("containers/bottle_glass_round", 1)
def bottle_round():
    cy, R, t = .095, .115, .012
    sh = [ball("body", [0, cy, 0], 2*R, GLASS), box("flat", [0, -.1, 0], [.4, .2, .4], GLASS, mode="sub"),
          cyl("neck", [0, .25, 0], .028, .12, GLASS, blend=.025), torus("lip", [0, .31, 0], .033, .011, GLASS, blend=.005),
          grp("inside", [ball("hollow", [0, cy, 0], 2*(R-t), GLASS_D), box("floor", [0, .214, 0], [.4, .4, .4], GLASS_D, mode="intersect")], mode="sub"),
          cyl("bore", [0, .27, 0], .018, .14, GLASS_D, mode="sub")]
    return ("Mass: a sphere with a flat foot. Cut: hollow with thin walls. Added: slim neck blended on, rolled lip.",
            T("bottle", ["round bottle", "glass bottle", "flask", "vial"], {"Glass": {"material": "clear_glass"}}, mount="surface", setting=("home", "shop"), scale=2),
            [L("Glass", sh, .08)])


@design("bath/strigil", 2)
def strigil():
    cx, cy = .13, .35
    loop = grp("Handle", [box("o", [0, .11, 0], [.092, .22, .028], BRONZE, round=.45), box("slot", [0, .105, 0], [.046, .16, .1], BRONZE, round=.45, mode="sub")])
    sh = [loop, cyl("neck", [0, .27, 0], .017, .15, BRONZE, blend=.012),
          cyl("collar", [0, .228, 0], .027, .018, BRONZE_L, round=.4), cyl("collar2", [0, .318, 0], .025, .016, BRONZE_L, round=.4),
          horn("blade", [cx, cy, 0], .162, .016, .066, 12, 180, .046, BRONZE_L, round=.25, blend=.008),
          horn("channel", [cx, cy, .026], .149, .001, .04, 18, 174, .044, "#6d552c", mode="sub")]
    return ("Mass: one bronze piece: a slotted loop handle, a neck and a crescent blade. Cut: the slot and the hollow channel along the blade. Added: two collars.",
            T("strigil", ["bath scraper", "scraper", "skin scraper"], {"Bronze": {"material": "bronze"}}, mount="held", setting=("bath",), scale=2),
            [L("Bronze", sh, .3, 1)])


@design("bath/aryballos", 1)
def aryballos():
    cy, R = .098, .105
    sh = [ball("belly", [0, cy, 0], 2*R, BRONZE_L), box("flat", [0, -.1, 0], [.4, .2, .4], BRONZE_L, mode="sub"),
          cyl("neck", [0, .215, 0], .03, .06, BRONZE_L, blend=.02), torus("lip", [0, .245, 0], .036, .012, BRONZE_L, blend=.006),
          torus("girth", [0, cy, 0], R-.001, .004, BRONZE),
          grp("ears", [torus("eye", [.052, .205, 0], .018, .009, BRONZE, rotate=[90, 0, 0])], mirror="x", blend=.008),
          cyl("bore", [0, .22, 0], .016, .1, "#6d552c", mode="sub")]
    bar = lambda n, a, b: S("cylinder", n, [0, 0, 0], [.02, 1, .02], BRONZE) | {"from": a, "to": b, "radius": .0095, "round": 1}
    stirrup = [bar("left", [-.064, .205, 0], [-.032, .305, 0]), bar("top", [-.032, .305, 0], [.032, .305, 0]), bar("right", [.032, .305, 0], [.064, .205, 0])]
    for x in stirrup:
        del x["at"], x["size"]
    cord = [torus("tie", [0, .305, 0], .014, .0085, ROPE, rotate=[0, 0, 90]),
            spline("cord", [(x, y, z, .0085) for x, y, z in ((0, .312, .012), (.02, .29, .035), (.042, .245, .046), (.062, .195, .075), (.074, .14, .085), (.078, .10, .08))], ROPE),
            ball("knot", [.078, .10, .08], [.028, .028, .028], ROPE),
            turned("tassel", [(.018, .036), (.015, .066), (.007, .096)], ROPE) | {"at": [.079, .066, .08]}]
    return ("Mass: round flask with a flat foot. Cut: the neck bore. Added: rolled lip, a girth ridge, two ears (mirror x) carrying a stirrup handle, a short cord knotted on it with a tassel.",
            T("flask", ["oil flask", "aryballos", "bath flask", "bottle"], {"Bronze": {"material": "bronze"}, "Rope": {"material": "rope"}},
              mount="surface", setting=("bath",), scale=2, contents=["oil"]), [L("Bronze", sh+stirrup, .3, 1), L("Rope", cord, .9)])


@design("writing/scroll_rolled", 1)
def scroll():
    y0, H, R = .058, .26, .058
    paper = [cyl("roll", [0, y0+H/2, 0], R, H, PARCH, round=.04),
             grp("turns", [torus("t", [0, 0, 0], .037, .0035, ROPE)], at=[0, y0+H/2, 0], repeat=lin(ny=2, sy=H), mode="sub"),
             box("sheet_edge", [.052, y0+H/2, .03], [.006, H+.1, .03], ROPE, rotate=[0, 60, 0], mode="seam", blend=.006),
             grp("tag", [box("leaf", [0, 0, 0], [.046, .066, .008], TAGC, round=.1), box("line", [0, .004, .004], [.03, .006, .004], ROPE, mode="sub")],
                 at=[.02, y0+H/2-.075, R+.008], rotate=[0, 0, 14])]
    knob = [(.012, 0), (.026, .008), (.028, .022), (.014, .036), (.017, .044), (.04, .05), (.04, .062)]
    wood = [turned("knob_low", knob, OAK), turned("knob_top", [(r, 2*y0+H-y) for r, y in knob[::-1]], OAK),
            cyl("rod", [0, y0+H/2, 0], .016, H+.02, OAK_D)]
    cord = [torus("wrap", [0, y0+H/2, 0], R+.004, .0065, RED), torus("wrap2", [0, y0+H/2+.013, 0], R+.003, .006, RED),
            ball("knot", [0, y0+H/2+.006, R+.008], [.026, .022, .018], RED),
            spline("string", [(0, y0+H/2, R+.008, .006), (.012, y0+H/2-.03, R+.014, .006), (.022, y0+H/2-.05, R+.01, .006)], RED)]
    return ("Mass: one tight parchment roll on a wooden rod with turned knobs. Cut: rolled turns at both ends, the sheet's edge as a seam. Added: a doubled tie with a knot and a hanging tag.",
            T("scroll", ["rolled scroll", "book", "manuscript", "papyrus"], {"Paper": {"material": "parchment"}, "Wood": {"material": "oak"}, "Cord": {"material": "rope"}},
              mount="surface", setting=("library", "office")), [L("Paper", paper, .9), L("Wood", wood, .5), L("Cord", cord, .9)])


@design("writing/stylus_bronze", 1)
def stylus():
    sh = [box("spatula", [0, .026, 0], [.056, .052, .013], BRONZE, cone=.62, round=.12),
          cyl("shaft", [0, .15, 0], .0095, .21, BRONZE, blend=.006),
          S("polygon", "grip", [0, .142, 0], [.028, .09, .028], BRONZE, points=8),
          grp("collars", [cyl("c", [0, 0, 0], .0165, .009, BRONZE_L, round=.5)], at=[0, .142, 0], repeat=lin(ny=2, sy=.095)),
          cyl("neck_bead", [0, .058, 0], .0145, .01, BRONZE_L, round=.6), cyl("bead2", [0, .242, 0], .013, .008, BRONZE_L, round=.6),
          turned("point", [(.0105, .25), (.008, .272), (.0025, .297), (0, .302)], BRONZE_L)]
    return ("Mass: a turned bronze rod. Point at the top, flat flared spatula at the foot; an eight-sided grip between two collars.",
            T("stylus", ["writing stylus", "pen", "writing tool"], {"Bronze": {"material": "bronze"}}, mount="held", setting=("office", "school"), scale=2),
            [L("Bronze", sh, .3, 1)])


@design("town/puteal", 13)
def puteal():
    """ro_p2's drum, grooves and socket; new garlands: one quadrant built, mirrored round."""
    sys.path.insert(0, str(ROOT/"tools/designs"))
    import ro_p2
    ro_p2.puteal()
    spec = ro_p2.OUT["puteal"][1]
    M, MD = ro_p2.MARBLE, ro_p2.MARBLE_D
    keep = [x for x in spec["layers"][0]["shapes"] if not x["name"].startswith(("leaf", "knot"))]
    Ro, end, dip = .392, .655, .17
    def at(t, out=0):
        r = .027+.031*math.sin(math.pi*t); a = math.pi/2*t; y = end-dip*4*t*(1-t); d = Ro+r*.55+out
        return d*math.sin(a), y, d*math.cos(a), r
    swag = [spline("roll", [at(i/8) for i in range(9)], M)]
    for i in range(9):
        t = .1+.1*i; x, y, z, r = at(t); up = 1 if i % 2 else -1
        slope = math.degrees(math.atan(-dip*4*(1-2*t)/(Ro*math.pi/2)))
        # leaves point to the middle from both ties, alternately above and below the midline
        lean = slope - 90*(1 if t <= .5 else -1) + up*17*(1 if t <= .5 else -1)
        a = math.pi/2*t; d = Ro+r*1.5-.022+(.005 if up > 0 else 0)
        swag.append(grp(f"leaf{i}", [almond("l", [0, 0, 0], .026+r*.1, .062, .03, M if up > 0 else MD), box("rib", [0, 0, .016], [.006, .08, .012], MD, mode="sub")],
                        at=[d*math.sin(a), y+up*r*.38, d*math.cos(a)], rotate=[0, 90*t, lean]))
    def knot(n, a):
        return grp(n, [cyl("rosette", [0, .715, Ro+.008], .026, .034, M, axis="z"),
                       ball("petal", [0, .715, Ro+.012], [.034, .034, .026], M, repeat=rad(7, .034, "z")),
                       ball("eye", [0, .715, Ro+.03], .03, MD),
                       grp("loop", [cyl("o", [0, 0, 0], .032, .026, M, axis="z"), cyl("i", [0, 0, 0], .015, .08, MD, axis="z", mode="sub")], at=[.034, .657, Ro+.045], size=1),
                       box("band", [0, .69, Ro+.004], [.02, .05, .02], M),
                       ball("tie", [0, .655, Ro+.055], [.036, .044, .034], M),
                       box("tail", [.033, .555, Ro+.006], [.03, .19, .022], M, rotate=[0, 0, 10])], rotate=[0, a, 0])
    garland = grp("Garland", swag+[knot("knot_front", 0), knot("knot_side", 90)], mirror="xz")
    spec["layers"][0]["shapes"] = keep+[garland]
    about = "Carved marble well head. Mass: hollow drum between a moulded base and a heavy rim. Cut: open shaft, six rope grooves. Repeats: dentils; one quarter of the garland mirrored into four swags of nine leaves each, tied with bows under rosettes."
    return about, spec["tags"], spec["layers"]


if __name__ == "__main__":
    for name in sys.argv[1:] or D:
        path, n, f = D[name]
        about, tags, layers = f()
        p = ROOT/"roman/props"/path/"candidates"/f"c{n:02d}.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print(path, f"c{n:02d}")
