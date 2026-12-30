"""Grow sheet 21, rows 7-8. python tools/designs/gr_21d.py [id ...]"""
import pathlib, sys, math, random
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from animal_kit import patches, inflate
from he01 import euler
import numpy as np

def T(n, pts, c, blend=0, **k): return spl(n, [P(*p) for p in pts], c, blend=blend, **k)
def E(n, at, size, c, blend=0, **k): return ball(n, P(*at), P(*size), c, blend=blend, **k)
def along(a, b):
    """rotate that turns local x from a to b."""
    a, b = np.array(a, float), np.array(b, float); x = b-a; x /= np.linalg.norm(x)
    z = np.cross(x, [0, 1, 0]); z = z/np.linalg.norm(z) if np.linalg.norm(z) > 1e-6 else np.array([0, 0, 1.]); y = np.cross(z, x)
    return euler(np.column_stack([x, y, z]))

# ---------------------------------------------------------------- sheepskin
@piece("sheepskin")
def sheepskin():
    # sheepskin rug 1.05 x .68 m, pile 5 cm; neck end to -x
    W, W2 = "#f2e8d0", "#ece0c4"
    def pad(n, x, z, dx, dz, h=.05, a=0, c=W, b=.045): return E(n, (x, .006, z), (dx, h*1.7, dz), c, b, rotate=[0, a, 0])
    body = [pad("mid", .02, 0, .66, .40, .058), pad("chest", -.20, 0, .34, .35), pad("rump", .24, 0, .38, .44), pad("neck", -.40, -.01, .26, .17, .045, b=.03),
            pad("legfl", -.27, .22, .32, .11, .042, -46, b=.03), pad("legfr", -.26, -.22, .30, .11, .042, 42, b=.03), pad("legbl", .34, .23, .36, .14, .042, 38, b=.03), pad("legbr", .35, -.23, .34, .14, .042, -44, b=.03),
            pad("tail", .45, 0, .18, .13, .042, b=.03)]
    rnd = random.Random(4); locks = []
    ring_ = [(-.50, -.03), (-.47, .06), (-.36, .09), (-.31, .18), (-.35, .27), (-.39, .32), (-.29, .28), (-.20, .21), (-.11, .16), (0, .16), (.11, .17), (.22, .21), (.32, .28), (.43, .34), (.46, .27), (.40, .19), (.40, .11),
             (.52, .05), (.53, -.04), (.41, -.11), (.42, -.19), (.47, -.27), (.45, -.34), (.34, -.29), (.23, -.22), (.12, -.17), (0, -.16), (-.11, -.16), (-.20, -.21), (-.30, -.28), (-.39, -.31), (-.35, -.23), (-.31, -.16), (-.37, -.09), (-.47, -.09)]
    for i, (x, z) in enumerate(ring_):
        a = math.degrees(math.atan2(-z, x*.6))+rnd.uniform(-22, 22)
        locks.append(E(f"lock{i}", (x*.90, .006, z*.90), (rnd.uniform(.085, .11), .052, rnd.uniform(.06, .075)), W, .028, rotate=[0, a, 0]))
    tufts = [E(f"tuft{i}", (x, .046, z), (.14, .04, .09), W, .022, rotate=[0, a, 0]) for i, (x, z, a) in enumerate(((-.30, .04, 15), (-.20, -.08, -25), (-.08, .06, 30), (.0, -.07, -10), (.10, .05, -20), (.18, -.06, 25), (.28, .09, 30), (.31, -.10, -30), (-.42, -.01, 5), (.41, .02, -5), (-.27, .19, -46), (-.26, -.19, 42), (.33, .20, 38), (.34, -.20, -44), (-.14, .09, -5), (.08, -.02, 40)))]
    g = grp("fleece", [*body, *locks, *tufts, bx("floor", -.8, .8, -.2, 0, -.6, .6, W, mode="sub")])
    return "Sheepskin rug: cream fleece in the outline of the hide, neck, four leg flaps and tail, shaggy lobed edge", [layer("Wool", "wool", [g])], {"setting": ["home"]}

# ---------------------------------------------------------------- feather boa
@piece("feather_boa")
def feather_boa():
    # boa about 2 m long laid in an S, .9 x .8 m, 11 cm thick
    pts = [(-.30, -.27), (-.12, -.37), (.14, -.37), (.33, -.28), (.32, -.13), (.14, -.05), (-.10, -.01), (-.30, .07), (-.36, .20), (-.22, .32), (.04, .34), (.30, .27)]
    from he01 import curve
    q = curve([(x, 0, z) for x, z in pts], 30)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    at = lambda d: np.array([np.interp(d, s, q[:, 0]), np.interp(d, s, q[:, 2])])
    cols = ["#7a5ac0", "#d9428c", "#f2a23c", "#2f9fb0", "#d9428c", "#f2a23c", "#d9428c", "#2f9fb0"]
    total = s[-1]; seg = total/len(cols); out = []; rnd = random.Random(7)
    for i, c in enumerate(cols):
        kids = []
        for j in range(5):
            d = seg*(i+(j+.5)/5); p = at(d); t = at(min(total, d+.01))-at(max(0, d-.01)); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]])
            kids.append(E(f"core{j}", (p[0], .048, p[1]), (.11, .095, .10), c, .025, rotate=[0, math.degrees(math.atan2(-t[1], t[0])), 0]))
            for k, side in enumerate((1, -1)):
                v = n*side*.85+t*(.55 if j % 2 else -.25)+n*rnd.uniform(-.1, .1); v /= np.linalg.norm(v); e = p+v*rnd.uniform(.055, .07)
                yaw = math.degrees(math.atan2(-v[1], v[0])); lift = rnd.uniform(-8, 16)
                kids.append(E(f"lobe{j}{k}", (e[0], .040+(.012 if (j+k) % 2 else 0), e[1]), (.12, .052, .066), c, .018, rotate=[0, yaw, lift]))
            v = t*(.6)+n*(.5 if j % 2 else -.5); v /= np.linalg.norm(v)
            kids.append(E(f"top{j}", (p[0]+v[0]*.02, .088, p[1]+v[1]*.02), (.105, .046, .06), c, .02, rotate=[0, math.degrees(math.atan2(-v[1], v[0])), 14]))
        out.append(grp(f"seg{i}", kids))
    floor = bx("floor", -.8, .8, -.3, 0, -.8, .8, cols[0], mode="sub")
    return "Feather boa laid in an S: broad soft feather lobes along a cord, bands of purple, pink, orange and teal", [layer("Feather", "feather", [grp("boa", out+[floor])], rough=.9)], {"mount": "surface", "setting": ["home", "shop"]}

# ---------------------------------------------------------------- boot
@piece("leather_boots")
def leather_boots():
    # one lace-up boot, 29 cm long, 23 cm high, toe to +z
    C, D, In, So, Lc, Br = "#a4623a", "#7e4628", "#3c241a", "#2f231d", "#4a2d1d", "#b09060"
    upper_ = grp("upper", [E("heel", (0, .072, -.078), (.102, .11, .118), C), T("ankle", [(0, .07, -.065, .050), (0, .135, -.068, .046), (0, .212, -.064, .050)], C, .02),
                           T("instep", [(0, .125, -.042, .036), (0, .080, .015, .040), (0, .055, .06, .040)], C, .02), E("vamp", (0, .048, .045), (.104, .072, .14), C, .025), E("toe", (0, .050, .092), (.110, .070, .11), C, .02),
                           bx("floor", -.2, .2, -.1, .032, -.3, .3, C, mode="sub"), bx("top", -.2, .2, .218, .4, -.3, .3, C, mode="sub"),
                           cyl("open", [0, .205, -.066], .039, .12, In, mode="sub", blend=.003),
                           grp("cap", [torus("l", [0, .02, .158], .085, .002, D)], mode="seam", blend=.004),
                           grp("counter", [bx("l", -.1, .1, 0, .12, -.078, -.074, D)], mode="seam", blend=.003),
                           ], blend=.015)
    collar = grp("collar", [cyl("o", [0, .210, -.064], .054, .030, D, round=.35), cyl("i", [0, .21, -.066], .040, .1, In, mode="sub")])
    tongue = T("tongue", [(0, .10, -.012, .017), (0, .17, -.030, .016), (0, .224, -.026, .015)], D, .006)
    welt = lambda n, y0, y1, g, c: grp(n, [E("h", (0, (y0+y1)/2, -.078), (.102+g, .3, .12+g), c), bx("m", -.043-g/2, .043+g/2, y0, y1, -.085, .07, c), E("b", (0, (y0+y1)/2, .072), (.116+g, .3, .155+g), c),
                                           bx("k", -.2, .2, y0, y1, -.3, .3, c, mode="intersect")])
    sole = [welt("mid", .020, .036, .006, So), welt("out", 0, .022, .012, So)]
    sole += [bx("arch", -.1, .1, -.01, .009, -.045, -.005, So, mode="sub"), grp("lugs", [bx("cut", -.02, .02, -.01, .012, -.006, .006, So, repeat=lin(1, 1, 8, 0, 0, .033))], at=[.062, 0, .0], mode="sub", mirror="x")]
    stitch = [welt("stitch", .034, .040, .010, Br)]
    # lace rows up the instep and shin
    rows = [(.096, .046), (.114, .024), (.134, .006), (.156, -.004), (.178, -.008), (.200, -.009)]
    laces, eyes = [], []
    for i, (y, z) in enumerate(rows):
        for s in (1, -1):
            eyes.append(E(f"eye{i}{s}", (s*.028, y, z-.009), (.012, .012, .009), Br))
            if i < len(rows)-1:
                y1, z1 = rows[i+1]
                laces.append(rod(f"x{i}{s}", (s*.028, y, z-.006), (-s*.028, y1, z1-.006), .0032, Lc, round_=1))
        laces.append(rod(f"h{i}", (-.028, y, z-.008), (.028, y, z-.008), .0028, Lc, round_=1))
    laces += [bent(f"bow{s}", [(0, .200, -.008), (s*.026, .214, .0), (s*.038, .196, .002), (s*.004, .198, -.005)], .0033, Lc, f=.01, seg=2) for s in (1, -1)]
    laces += [bent(f"end{s}", [(0, .198, -.006), (s*.016, .175, .006), (s*.022, .150, .014)], .0033, Lc, f=.01, seg=2) for s in (1, -1)]
    return "Brown leather lace-up boot: padded collar, crossed laces through eyelets, toe cap seam, welted lug sole", [layer("Leather", "leather", [upper_, tongue, collar], rough=.45),
        layer("Rubber", "rubber", sole), layer("Cotton", "cotton", laces+stitch), layer("Brass", "brass", eyes)], {"mount": "surface", "setting": ["home", "shop"], "is": "leather_boot"}

# ---------------------------------------------------------------- book
@piece("leather_book")
def leather_book():
    # journal 30 x 22 x 7.5 cm lying flat, spine to +z
    C, D, Pg, Pd = "#a05a32", "#7a3d1e", "#f4e8c4", "#cdb987"
    boards = [bx("bottom", -.15, .15, 0, .011, -.11, .10, C, round=.35), bx("top", -.15, .15, .064, .075, -.11, .10, C, round=.35),
              grp("spine", [cyl("r", [0, .0375, .086], .0375, .30, C, axis="x", round=.2), bx("front", -.2, .2, -.1, .2, .086, .3, C, mode="intersect")])]
    bands = [grp(f"band{i}", [cyl("o", [x, .0375, .086], .0402, .011, D, axis="x", round=.003), bx("front", x-.02, x+.02, -.01, .08, .086, .2, D, mode="intersect")]) for i, x in enumerate((-.115, -.058, .058, .115))]
    pages = [grp("block", [bx("p", -.142, .142, .010, .065, -.103, .088, Pg), grp("leaves", [bx("g", -.2, .2, -.0008, .0008, -.108, -.101, Pd)], at=[0, .024, 0], repeat=lin(1, 4, 1, 0, .010, 0), mode="seam", blend=.0015),
                           grp("leaves2", [bx("g", .1405, .144, -.0008, .0008, -.11, .09, Pd)], at=[0, .024, 0], repeat=lin(1, 4, 1, 0, .010, 0), mode="seam", blend=.0015)])]
    y = .0752
    frame_ = [grp("frame", [bx("o", -.132, .132, y-.002, y+.0015, -.092, .068, D, round=.001), bx("i", -.120, .120, 0, .2, -.080, .056, D, mode="sub")]),
              grp("inner", [bx("o", -.108, .108, y-.002, y+.001, -.068, .044, D), bx("i", -.103, .103, 0, .2, -.063, .039, D, mode="sub")]),
              grp("medal", [bx("diamond", -.026, .026, y-.002, y+.0022, -.038, .014, D, rotate=[0, 45, 0], round=.004), cyl("lobe", [.036, y, -.012], .010, .004, D), cyl("lobe2", [-.036, y, -.012], .010, .004, D),
                            cyl("lobe3", [0, y, .022], .010, .004, D), cyl("lobe4", [0, y, -.046], .010, .004, D), cyl("boss", [0, y+.001, -.012], .012, .006, C, round=.4)])]
    corners = [bx("corner", .120, .147, y-.002, y+.001, .066, .086, D, mirror="x"), bx("corner2", .120, .147, y-.002, y+.001, -.107, -.090, D, mirror="x")]
    return "Leather journal lying shut: tooled frame and medallion, rounded spine with raised bands, cream page edges", [layer("Leather", "leather", boards+bands+frame_+corners, rough=.5), layer("Paper", "paper", pages)], {"mount": "surface", "setting": ["home", "office"]}

# ---------------------------------------------------------------- spoon
@piece("wooden_spoon")
def wooden_spoon():
    # cooking spoon 31 cm, bowl 6.6 x 9 cm, lying flat, bowl to +z
    C, In = "#d39a5e", "#bd8248"
    bowl = grp("bowl", [E("out", (0, .024, .102), (.084, .048, .112), C), bx("top", -.1, .1, .022, .2, 0, .2, C, mode="sub"), E("in", (0, .026, .108), (.069, .036, .095), In, mode="sub", blend=.001)])
    handle = grp("handle", [fine("h", [T("h", [(0, .017, .060, .0075), (0, .013, .02, .0065), (0, .009, -.07, .0085), (0, .009, -.150, .0125)], C)], 10),
                            E("end", (0, .009, -.152), (.028, .015, .036), C, .008), cyl("hole", [0, .009, -.156], .0052, .06, In, mode="sub"),
                            E("keep", (0, .022, .108), (.069, .036, .095), In, mode="sub")])
    return "Wooden cooking spoon: hollowed oval bowl, swelling handle with a hanging hole", [layer("Wood", "lumber", [bowl, handle], rough=.55)], {"mount": "surface", "setting": ["kitchen"]}

# ---------------------------------------------------------------- bowl
@piece("wooden_bowl")
def wooden_bowl():
    # turned bowl 26 cm wide, 11.5 cm high
    C, In, Lip = "#b87840", "#cf9258", "#dca56a"
    body = shell("body", [[.052, 0], [.062, .004], [.090, .016], [.113, .038], [.127, .066], [.131, .092], [.128, .116]], .013, C, floor=.018, inside=In)
    rim = torus("rim", [0, .116, 0], .1215, .007, Lip)
    foot = grp("fg", [torus("t", [0, .008, 0], .070, .002, "#80502a")], mode="seam", blend=.003)
    return "Turned wooden bowl: round belly, thick wall, rounded lip and a foot, empty", [layer("Wood", "lumber", [grp("turned", [body, rim, foot])], rough=.4)], {"mount": "surface", "setting": ["kitchen", "home"]}

# ---------------------------------------------------------------- horses
def horse(c, mane_c, hoof_c, raised=False, flowing=False):
    """A horse facing -x, withers about .50, in metres of a 65 cm figure; feet at y = .075 (or hoof bottoms there). Returns (body, mane, hooves, eyes)."""
    def u(x, y, z, r=None): return (-x, y, z) if r is None else (-x, y, z, r)
    def S_(n, pts, col, b=.02, **k): return T(n, [u(*p) for p in pts], col, b, **k)
    body = [S_("barrel", [(.115, .395, 0, .080), (.0, .378, 0, .074), (-.13, .400, 0, .082)], c, 0), E("chest", u(.12, .385, 0), (.15, .17, .145), c, .03), E("rump", u(-.135, .415, 0), (.17, .165, .15), c, .035),
            S_("neck", [(.12, .41, 0, .072), (.185, .50, 0, .050), (.230, .585, 0, .034)], c, .035),
            S_("skull", [(.226, .610, 0, .047), (.266, .578, 0, .041), (.312, .528, 0, .027), (.336, .502, 0, .028)], c, .016), E("jaw", u(.248, .562, 0), (.076, .090, .062), c, .014),
            S_("ear", [(.222, .635, .022, .014), (.216, .668, .028, .010), (.214, .690, .030, .004)], c, .006, mirror="z") if False else S_("earl", [(.222, .630, .022, .014), (.214, .662, .033, .012), (.212, .680, .037, .005)], c, .006),
            S_("earr", [(.222, .630, -.022, .014), (.214, .662, -.033, .012), (.212, .680, -.037, .005)], c, .006)]
    legs, hooves = [], []
    for s, fx, bx_ in ((1, .018, -.012), (-1, -.022, .018)):
        z = s*.050
        if raised and s == 1:
            F = [(.125, .37, z, .040), (.205, .285, z, .023), (.245, .245, z, .016), (.215, .165, z, .0135)]; hx, hy = .207, .148
        else:
            x = .150+fx*1.6; F = [(.122, .37, z, .040), (x, .245, z, .022), (x+.012, .13, z, .0145), (x+.02, .095, z, .0145)]; hx, hy = x+.024, .075
        x = -.205+bx_
        H = [(-.135, .40, z*1.05, .058), (-.11, .29, z*1.1, .034), (x-.015, .215, z, .020), (x, .125, z, .0145), (x+.012, .095, z, .0145)]; kx = x+.016
        legs += [S_(f"fleg{s}", F, c, .018), S_(f"hleg{s}", H, c, .02), E(f"knee{s}", u(*F[1][:3]), (.046, .048, .042), c, .012), E(f"hock{s}", u(*H[2][:3]), (.047, .05, .040), c, .012)]
        hooves += [lathe(f"fhoof{s}", [-hx, hy, z], [[.025, 0], [.022, .016], [.016, .030]], hoof_c), lathe(f"hhoof{s}", [-kx, .075, z], [[.025, 0], [.022, .016], [.016, .030]], hoof_c)]
    eyes = [E("eye", u(.262, .592, .038), (.017, .017, .014), "#1c120c"), E("eye2", u(.262, .592, -.038), (.017, .017, .014), "#1c120c")]
    if flowing:
        mane = [S_(f"lock{i}", p, mane_c, .008) for i, p in enumerate((
            [(.228, .645, 0, .017), (.180, .650, 0, .014), (.135, .628, 0, .005)], [(.205, .605, 0, .022), (.145, .610, .006, .017), (.085, .565, .012, .005)],
            [(.180, .545, 0, .023), (.115, .545, -.006, .018), (.060, .495, -.012, .005)], [(.155, .495, 0, .022), (.095, .485, .008, .016), (.050, .440, .014, .005)],
            [(.235, .645, 0, .012), (.265, .625, .012, .009), (.275, .595, .02, .004)]))]
        tail = [S_("tail0", [(-.195, .45, 0, .028), (-.29, .485, 0, .038), (-.345, .41, 0, .038), (-.33, .30, 0, .026), (-.375, .22, 0, .006)], mane_c, .012),
                S_("tail1", [(-.24, .46, .01, .022), (-.305, .40, .03, .025), (-.285, .31, .035, .014), (-.30, .26, .045, .005)], mane_c, .01)]
    else:
        mane = [grp("crest", [S_("m", [(.217, .648, 0, .019), (.180, .590, 0, .026), (.130, .505, 0, .026), (.085, .455, 0, .012)], mane_c, 0),
                              grp("cuts", [bx("c", -.0025, .0025, -.06, .06, -.05, .05, hoof_c, repeat=lin(9, 1, 1, .024, 0, 0))], at=[-.150, .56, 0], rotate=[0, 0, 48], mode="seam", blend=.006)]),
                S_("forelock", [(.224, .648, 0, .018), (.248, .630, 0, .013), (.265, .603, 0, .006)], mane_c, .006)]
        tail = [S_("tail0", [(-.200, .45, 0, .020), (-.270, .465, 0, .030), (-.300, .39, 0, .034), (-.285, .29, 0, .022), (-.305, .235, 0, .007)], mane_c, .01)]
    return body+legs, mane+tail, hooves, eyes

@piece("wooden_toy_horse")
def wooden_toy_horse():
    # rocking horse 80 cm on its rockers, 70 cm to the ears; head to -x
    C, D, K = "#d29a60", "#a76c3c", "#7a4826"
    body, mane, hooves, eyes = horse(C, D, K)
    saddle = [grp("saddle", [grp("skin", inflate(body[:3], .006, D)), bx("cut", -.055, .095, .36, .52, -.2, .2, D, mode="intersect", round=.035)]),
              grp("pommel", [E("p", (-.045, .468, 0), (.035, .035, .08), D), E("q", (.085, .478, 0), (.04, .036, .10), D)])]
    joints = [grp("shoulder", [torus("j", [-.122, .385, .074], .050, .0025, K, axis="z")], mode="seam", blend=.004, mirror="z"),
              grp("haunch", [torus("j", [.135, .405, .074], .056, .0025, K, axis="z")], mode="seam", blend=.004, mirror="z")]
    R = .72
    rock = [grp("rocker", [cyl("o", [0, R, 0], R, .030, D, axis="z", round=.1), cyl("i", [0, R, 0], R-.042, .06, D, axis="z", mode="sub"), bx("keep", -.39, .39, 0, .2, -.02, .02, D, mode="intersect")], at=[0, 0, .067], mirror="z"),
            bx("slatf", -.215, -.135, .038, .062, -.075, .075, C, round=.004), bx("slatb", .165, .245, .040, .064, -.075, .075, C, round=.004)]
    tips = [cyl("knob", [s*.385, R-math.sqrt((R-.021)**2-.385**2), .067], .023, .036, K, axis="z", round=.3, mirror="z") for s in (1, -1)]
    tips[1]["name"] = "knob2"
    pegs = [cyl("peg", [s*.19, .052 if s < 0 else .054, .084], .007, .006, K, axis="z", mirror="z") for s in (1, -1)]; pegs[1]["name"] = "peg2"
    return "Carved wooden rocking horse: jointed legs on two curved rockers, saddle, notched mane and tail", [layer("Wood", "lumber", [grp("horse", body+joints), *rock[1:]], rough=.55),
        layer("Oak", "oak", [*mane, *saddle, rock[0], *tips], rough=.55), layer("Wood_dark", "lumber", hooves+eyes+pegs, rough=.4)], {"setting": ["home"], "depicts": "horse"}

@piece("glass_figurine_horse")
def glass_horse():
    # glass figure about 19 cm long, 17 cm high, one foreleg raised; head to -x
    G = "#cfe2ea"
    body, mane, hooves, eyes = horse(G, "#e4f1f5", "#b9d3de", raised=True, flowing=True)
    k = .27
    lift = lambda sh: grp("g", [grp("s", sh, at=[0, -.075, 0])], size=k)
    return "Clear glass horse walking with one foreleg raised, flowing mane and tail", [layer("Clear_glass", "clear_glass", [lift(body+mane+hooves)]), layer("Obsidian", "obsidian", [lift(eyes)])], {"mount": "surface", "setting": ["home", "shop"], "depicts": "horse"}

# ---------------------------------------------------------------- duck decoy
@piece("wooden_duck")
def wooden_duck():
    # mallard decoy 37 cm long, 20 cm high; head to -x
    Br, Gy, Wg, Dk, Gr, Ye, Wh, Bl = "#7c3f2a", "#c9bda6", "#9a8770", "#4f3d31", "#1f6b45", "#e6b93a", "#f1ede2", "#2e62a8"
    core = [E("breast", (-.075, .068, 0), (.160, .138, .150), Gy), E("mid", (.0, .064, 0), (.230, .130, .168), Gy, .05), E("rear", (.082, .070, 0), (.170, .095, .130), Gy, .045),
            T("tail", [(.11, .075, 0, .038), (.162, .096, 0, .022), (.200, .122, 0, .007)], Gy, .03)]
    floor = bx("floor", -.4, .4, -.2, .006, -.3, .3, Gy, mode="sub")
    body = grp("body", core+[floor])
    breast = grp("breastg", [patches("bre", core, [E("s", (-.125, .045, 0), (.14, .165, .21), Br)], Br, .0015, blend=0), bx("floor", -.4, .4, -.2, .006, -.3, .3, Br, mode="sub")])
    tailc = patches("tl", core, [E("s", (.19, .11, 0), (.11, .09, .16), Dk)], Dk, .0016, blend=0)
    def wing(n, s): return grp(n, [E("w", (.035, .090, s*.064), (.215, .070, .050), Wg, 0, rotate=[0, s*7, 6]), T("tip", [(.08, .10, s*.062, .018), (.135, .112, s*.043, .012), (.185, .125, s*.018, .005)], Dk, .008)])
    wings = [wing("wingl", 1), wing("wingr", -1)]
    spec = [E(f"spec{s}", (.088, .088, s*.079), (.055, .026, .016), Bl, rotate=[0, s*12, 14]) for s in (1, -1)]
    bar = [E(f"bar{s}", (.090, .073, s*.079), (.062, .010, .016), Wh, rotate=[0, s*12, 14]) for s in (1, -1)]
    head = [grp("headg", [E("skull", (-.112, .174, 0), (.090, .076, .068), Gr), T("neck", [(-.085, .095, 0, .044), (-.100, .130, 0, .030), (-.110, .166, 0, .031)], Gr, .018),
                          E("brow", (-.128, .182, 0), (.055, .046, .05), Gr, .015)])]
    collar = torus("collar", [-.099, .132, 0], .030, .0052, Wh, rotate=[0, 0, -14])
    bill = [grp("bill", [E("up", (-.170, .164, 0), (.075, .022, .036), Ye, 0, rotate=[0, 0, 9]), E("base", (-.148, .167, 0), (.035, .030, .036), Ye, .012),
                         bx("mouth", -.24, -.14, .1602, .1618, -.05, .05, "#8a6416", mode="seam", blend=.002)]), E("nail", (-.204, .160, 0), (.012, .010, .015), Dk)]
    eyes = [E(f"eye{s}", (-.131, .185, s*.030), (.012, .012, .010), "#120c08") for s in (1, -1)]
    return "Carved and painted mallard decoy: green head, white neck ring, chestnut breast, folded wings with a blue patch", [layer("Wood", "lumber", [body, breast, tailc, *wings, *spec, *bar, *head, collar, *bill], rough=.45, finish="painted"),
        layer("Obsidian", "obsidian", eyes)], {"mount": "surface", "setting": ["home", "shop"], "depicts": "duck"}

# ---------------------------------------------------------------- paper hat
def half(n, normal, point, c, B=1.2, **k):
    """Half space behind the plane through point with outward normal."""
    m = np.array(normal, float); m /= np.linalg.norm(m); t = np.cross([0, 0, 1], m); t = t/np.linalg.norm(t) if np.linalg.norm(t) > 1e-6 else np.array([1., 0, 0]); z = np.cross(t, m)
    return box(n, P(*(np.array(point)-m*B/2)), [B, B, B], c, rotate=euler(np.column_stack([t, m, z])), mode="intersect", **k)

@piece("paper_hat")
def paper_hat():
    # newspaper hat 38 cm wide, 23 cm high, 13 cm deep at the opening
    Pa, Pb, Ink = "#f1ecde", "#e2dcc8", "#98948a"
    W, H, D, t = .19, .23, .068, .007
    def pyr(n, off, c, y0=0, y1=.4):
        kids = [bx("stock", -W-.014, W+.014, y0, min(y1, H+.014), -D-.006, D+.006, c)]
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            m = np.array([sx/W, 1/H, sz/D]); m /= np.linalg.norm(m)
            kids.append(half(f"p{i}", m, np.array([0, H, 0])+m*off, c))
        return grp(n, kids)
    def sheet(n, out, inn, c, y0=0, y1=.4, cut=()):
        a = pyr("o", out, c, y0, y1); b = pyr("i", inn, c, -.05, .4); b["mode"] = "sub"
        return grp(n, [a, b, *cut])
    crown = sheet("crown", 0, -t, Pa)
    band = sheet("band", .0035, -t, Pb, 0, .046)
    flap = sheet("flap", .002, -t, Pb, 0, .4, cut=[poly("side", [(.028, -.01), (.20, -.01), (.0, .232)], -.2, .2, Pb, mode="intersect")])
    def mark(n, x0, x1, y0, y1): return sheet(n, .0017, -.002, Ink, y0, y1, cut=[bx("k", x0, x1, 0, .4, 0, .2, Ink, mode="intersect")])
    marks = [mark("photo", -.085, -.040, .066, .108), mark("head", -.072, -.012, .122, .133)]+[mark(f"line{i}", -.022, -.006, .062+i*.015, .068+i*.015) for i in range(4)]+[mark("head2", -.11, -.04, .052, .058), mark("photo2", .050, .085, .064, .096)]+[mark(f"col{i}", .022, .062-i*.008, .106+i*.015, .112+i*.015) for i in range(3)]
    return "Folded newspaper hat: pointed crown with a centre crease, folded side flap, turned-up band, open underneath", [layer("Paper", "paper", [crown, band, flap, *marks])], {"mount": "surface", "setting": ["home"], "sockets": {"worn": {"fits": "head", "at": [0, .01, 0], "size": .16}}}

# ---------------------------------------------------------------- paper dolls
@piece("paper_doll")
def paper_doll():
    # chain of five paper dolls, 46 cm long, 15 cm high, 9 mm thick card, folded in a zigzag
    C, C2 = "#f6ddc0", "#eecfae"
    z0, z1 = -.0045, .0045
    def doll(girl, c):
        kids = [cyl("head", [0, .122, 0], .0235, .009, c, axis="z"), bx("neck", -.007, .007, .092, .104, z0, z1, c)]
        if girl:
            kids += [poly("top", [(-.016, .068), (.016, .068), (.012, .098), (-.012, .098)], z0, z1, c), poly("skirt", [(-.036, .034), (.036, .034), (.013, .074), (-.013, .074)], z0, z1, c),
                     poly("legr", [(.006, 0), (.022, 0), (.018, .04), (.003, .04)], z0, z1, c), poly("legl", [(-.022, 0), (-.006, 0), (-.003, .04), (-.018, .04)], z0, z1, c)]
        else:
            kids += [poly("torso", [(-.018, .046), (.018, .046), (.015, .098), (-.015, .098)], z0, z1, c),
                     poly("legr", [(.018, 0), (.034, 0), (.018, .054), (.0, .054)], z0, z1, c), poly("legl", [(-.034, 0), (-.018, 0), (0, .054), (-.018, .054)], z0, z1, c)]
        kids += [poly("armr", [(.008, .080), (.050, .066), (.052, .078), (.010, .097)], z0, z1, c), poly("arml", [(-.050, .066), (-.008, .080), (-.010, .097), (-.052, .078)], z0, z1, c)]
        return kids
    a = 17; step = 2*.050*cs(a); out = []; z = 0
    for i in range(5):
        s = 1 if i % 2 == 0 else -1
        out.append(grp(f"doll{i}", doll(i in (1, 2, 3), C if i % 2 == 0 else C2), at=P((i-2)*step, 0, s*.050*sn(a)/2), rotate=[0, s*a*.6, 0]))
    return "Chain of five paper dolls holding hands, cut from folded card", [layer("Paper", "paper", out)], {"mount": "surface", "setting": ["home", "school"]}

# ---------------------------------------------------------------- paper flowers
@piece("paper_flower")
def paper_flower():
    # bunch of paper roses 36 cm high
    Gn, Gd, Tie = "#8ba05c", "#6f8647", "#e2a896"
    def rose(n, at, c, ci, tilt):
        def petal(m, a, r, y, w, h, lean, col):
            cup = grp("c", [E("o", (0, 0, 0), (w, h, .020), col), E("i", (0, .003, -.009), (w*.86, h*.9, .016), col, mode="sub", blend=.002)], at=P(0, y, r), rotate=[lean, 0, 0])
            return grp(m, [cup], rotate=[0, a, 0])
        kids = [E("seat", (0, -.010, 0), (.056, .032, .056), c)]
        kids += [petal(f"o{i}", i*72, .033, .006, .058, .046, 38, c) for i in range(5)]
        kids += [petal(f"m{i}", i*90+36, .021, .013, .042, .042, 17, ci) for i in range(4)]
        kids += [petal(f"n{i}", i*120+10, .010, .018, .028, .036, 5, c) for i in range(3)]
        kids += [E("bud", (0, .016, 0), (.017, .032, .017), ci)]
        return grp(n, kids, at=list(at), rotate=list(tilt))
    pk, pk2, co, co2, cr, cr2, pc, pc2 = "#f2a9ac", "#e98e96", "#ee7f55", "#d9673f", "#f4e4ac", "#e8cf82", "#f7b08a", "#ea9468"
    specs = [((0, .262, .072), pk, pk2, (66, 0, 0)), ((-.082, .258, .040), pc, pc2, (54, -45, 0)), ((.084, .256, .040), co, co2, (54, 45, 0)),
             ((-.040, .322, .025), co, co2, (32, -20, 0)), ((.048, .320, .025), cr, cr2, (34, 25, 0)), ((.004, .350, -.038), pk, pk2, (-6, 0, 0)),
             ((-.095, .312, -.030), pk, pk2, (8, -90, 0)), ((.098, .310, -.030), pk, pk2, (8, 90, 0)), ((0, .285, -.082), pc, pc2, (48, 180, 0))]
    roses = [rose(f"rose{i}", p, c, ci, t) for i, (p, c, ci, t) in enumerate(specs)]
    core = [E("core", (0, .262, -.006), (.16, .10, .125), Gd)]
    stems = []
    for i, (p, *_) in enumerate(specs):
        x, y, z = p; bxz = (.034*math.sin(i*2.4), .027*math.cos(i*2.4))
        stems.append(rod(f"up{i}", (x*.85, y-.012, z*.85), (bxz[0]*.3, .125, bxz[1]*.3), .0045, Gn))
        stems.append(rod(f"low{i}", (bxz[0]*.3, .13, bxz[1]*.3), (-bxz[0]*1.5, .002, -bxz[1]*1.3), .0045, Gn))
    leaves = []
    for i, (a, b) in enumerate((((-.06, .23, .03), (-.135, .19, .05)), ((.06, .23, .03), (.140, .20, .045)), ((-.02, .22, .045), (-.055, .155, .085)), ((.03, .22, .045), (.065, .165, .085)),
                                  ((-.09, .27, -.02), (-.170, .285, -.01)), ((.09, .27, -.02), (.172, .28, -.015)), ((-.05, .33, -.04), (-.105, .395, -.05)), ((.055, .33, -.04), (.10, .40, -.045)), ((0, .23, -.06), (0, .18, -.13)))):
        mid = [(p+q)/2 for p, q in zip(a, b)]; l = math.dist(a, b)*1.15
        leaves.append(E(f"leaf{i}", mid, (l, .013, l*.48), Gn, rotate=along(a, b)))
        leaves.append(rod(f"twig{i}", (0, .25, 0), mid, .0042, Gn))
    tie = [cyl("wrap", [0, .122, 0], .021, .048, Tie, round=.15), torus("w1", [0, .134, 0], .021, .0035, Tie), torus("w2", [0, .112, 0], .021, .0035, Tie)]
    return "Bunch of paper roses in pink, coral and cream with cut leaves, green stems tied with a band", [layer("Paper", "paper", roses+core+leaves+stems+tie)], {"mount": "surface", "setting": ["home", "shop"]}

# ---------------------------------------------------------------- robot cat
@piece("robot_cat")
def robot_cat():
    # toy robot cat 32 cm high; body along x, head at -x turned to +z
    Si, Sd, Bk, Cy, Gn, Pu = "#c4c8cd", "#8d939b", "#22252b", "#52c8d8", "#6fd48a", "#8a6fb0"
    body = [grp("trunk", [E("chest", (-.040, .140, 0), (.130, .112, .108), Si), E("hip", (.075, .140, 0), (.115, .105, .104), Si, .025),
                          grp("seam1", [bx("l", -.001, .001, 0, .3, -.1, .1, Sd)], at=[.022, 0, 0], mode="seam", blend=.005)])]
    neck = [rod("neck", (-.072, .165, .0), (-.092, .215, .012), .028, Sd)]
    collar = [torus("collar", [-.082, .190, .006], .034, .008, Bk, rotate=[0, 0, 22]), torus("glowline", [-.081, .1995, .0075], .033, .0035, Cy, rotate=[0, 0, 22])]
    hc = (-.100, .262, .020)
    def h(x, y, z): return (hc[0]+x, hc[1]+y, hc[2]+z)
    head = [grp("skull", [E("s", hc, (.150, .122, .122), Si), E("cheek", h(0, -.024, .012), (.156, .068, .10), Si, .02),
                          grp("seam", [bx("l", -.0009, .0009, .03, .1, -.1, .1, Sd)], at=list(hc), mode="seam", blend=.004)])]
    ears, inner = [], []
    for s in (1, -1):
        for lst, c, z, k in ((ears, Si, 0, 1), (inner, Pu, .011, .62)):
            g = grp(f"ear{s}{len(lst)}", [poly("e", [(-.034*k, -.02*k), (.034*k, -.02*k), (.0, .052*k)], -.010*k, .010*k, c, soft=.006*k)], at=P(*h(s*.048, .062 if k == 1 else .060, z)), rotate=[0, 0, -s*24])
            lst.append(g)
    mask = grp("mask", [grp("skin", inflate(head[0]["children"][:2], .0022, Bk)), grp("reg", [E("l", h(.031, .002, .06), (.062, .056, .08), Bk), E("r", h(-.031, .002, .06), (.062, .056, .08), Bk, .012)], mode="intersect")])
    muzzle = [E("muzzle", h(0, -.034, .054), (.062, .038, .034), Si), E("nose", h(0, -.022, .071), (.016, .011, .010), Bk)]
    eyes, pup = [], []
    for s in (1, -1):
        eyes.append(torus(f"eye{s}", list(h(s*.033, .004, .0615)), .0165, .0042, Cy, axis="z", rotate_=None) if False else grp(f"eye{s}", [torus("t", [0, 0, 0], .0165, .0042, Cy, axis="z")], at=P(*h(s*.033, .004, .0600)), rotate=[0, s*24, 0]))
        pup.append(E(f"pup{s}", h(s*.0325, .004, .0590), (.022, .022, .010), "#0d1418", rotate=[0, s*24, 0]))
        pup.append(E(f"gl{s}", h(s*.029, .009, .0645), (.006, .006, .005), "#eef8fa"))
        eyes.append(cyl(f"earbtn{s}", list(h(s*.076, -.002, 0)), .022, .012, Sd, axis="x", round=.3))
        eyes.append(cyl(f"earlit{s}", list(h(s*.083, -.002, 0)), .012, .006, Cy, axis="x", round=.3))
    legs, discs, lit = [], [], []
    for i, (x, front) in enumerate(((-.070, True), (.085, False))):
        for s, dx in ((1, -.016), (-1, .020)):
            z = s*.052; n = f"{i}{'a' if s > 0 else 'b'}"
            a = (x, .135, z); b = (x+dx*.3+(0 if front else .022), .083, z+s*.006); c = (x+dx+(-.004 if front else .002), .030, z+s*.006)
            legs += [rod("up"+n, a, b, .019, Si, round_=1), rod("lo"+n, b, c, .0145, Si, round_=1), rod("piston"+n, b, c, .0165, Sd) if False else torus("ring"+n, [(b[0]+c[0])/2, (b[1]+c[1])/2, c[2]], .0145, .004, Sd),
                     grp("paw"+n, [E("p", (c[0]-.010, .012, c[2]), (.058, .040, .042), Si), bx("f", -1, 1, -.1, 0, -1, 1, Si, mode="sub")])]
            discs += [cyl("hipd"+n, [a[0], a[1], z+s*.010], .029, .022, Si, axis="z", round=.35), cyl("kneed"+n, [b[0], b[1], b[2]+s*.008], .019, .020, Sd, axis="z", round=.3)]
            lit.append(cyl("lit"+n, [a[0], a[1], z+s*.022], .014, .006, Gn, axis="z", round=.3))
    tail = [fine("tail", [T("t", [(.12, .165, 0, .014), (.175, .205, 0, .013), (.165, .275, 0, .012), (.145, .325, 0, .011)], Si)], 10)]
    rings = [torus(f"tr{i}", [x, y, 0], r, .0035, Bk, rotate=[0, 0, a]) for i, (x, y, r, a) in enumerate(((.160, .190, .0135, -48), (.176, .235, .0128, 0), (.165, .277, .012, 20)))]
    return "Silver robot cat: round head with black face plate and ringed eyes, pointed ears, jointed legs with round hips, banded tail up", [
        layer("Aluminium", "aluminium", body+head+ears+[muzzle[0]]+legs+discs+tail+neck, rough=.28),
        layer("Plastic", "plastic", [mask, muzzle[1], *collar, *rings, *pup], rough=.2), layer("Plastic_light", "plastic", eyes+lit+inner, rough=.25)], {"setting": ["home", "laboratory"], "depicts": "cat"}

# ---------------------------------------------------------------- clock radio
@piece("clock_radio")
def clock_radio():
    # wooden clock radio 30 x 16 x 11 cm
    Wd, Wk, Cr, Bk, Me, Sg = "#7b4a2c", "#5a321c", "#e6dabb", "#1f1d1b", "#b9bbb8", "#b9c4b0"
    case = [grp("case", [bx("shell", -.15, .15, .008, .160, -.055, .055, Wd, round=.4), bx("recess", -.135, .135, .023, .145, .047, .1, Wk, mode="sub", round=.2)])]
    feet = [bx("foot", .095, .125, 0, .012, -.042, .042, Wk, mirror="x", round=.003)]
    face = [bx("panel", -.132, .132, .026, .142, .040, .050, Cr, round=.2)]
    dial = [cyl("dial", [-.068, .085, .050], .048, .006, "#efe7cf", axis="z"), torus("bezel", [-.068, .085, .0525], .050, .0035, Me, axis="z")]
    ticks = [grp(f"tick{i}", [bx("t", -.0018, .0018, .034, .044, -.0012, .0012, Bk)], at=[-.068, .085, .0538], rotate=[0, 0, i*30]) for i in range(12)]
    hand = lambda n, a, l, w: grp(n, [bx("h", -w, w, -.006, l, -.0012, .0012, Bk)], at=[-.068, .085, .0548], rotate=[0, 0, a])
    hands = [hand("hour", 62, .026, .0026), hand("min", -52, .037, .0019), cyl("pin", [-.068, .085, .056], .005, .004, Bk, axis="z")]
    window = [bx("window", .000, .120, .090, .132, .046, .053, Bk, round=.003)]
    segs = [bx(f"seg{i}", x-.0075, x+.0075, .1095, .1125, .052, .054, Sg) for i, x in enumerate((.019, .041, .079, .101))] + [bx("colon", .058, .062, .102, .106, .052, .054, Sg), bx("colon2", .058, .062, .116, .120, .052, .054, Sg)]
    strip = [bx("scale", .004, .116, .072, .075, .048, .0515, Wk), bx("needle", .068, .071, .064, .083, .048, .0525, "#b0442e")]
    knobs = [grp(f"knob{i}", [cyl("k", [x, .047, .057], .0155, .018, Cr, axis="z", round=.2), cyl("cap", [x, .047, .067], .0105, .006, Me, axis="z", round=.2)]) for i, x in enumerate((.030, .100))]
    top = [bx("bar", -.070, .070, .159, .166, -.022, .022, Bk, round=.003), bx("btn", -.060, -.005, .163, .172, -.014, .014, Me, round=.003), bx("btn2", .005, .060, .163, .172, -.014, .014, Me, round=.003)]
    return "Wooden clock radio: round analogue dial, dark display with plain segments, two knobs and snooze bar", [layer("Wood", "lumber", case+feet, rough=.45), layer("Plastic", "plastic", face+dial[:1]+knobs),
        layer("Plastic_dark", "plastic", ticks+hands+window+segs+strip+top[:1]), layer("Steel", "steel", [dial[1], *top[1:]])], {"mount": "surface", "setting": ["home", "bedroom"]}

# ---------------------------------------------------------------- selfie stick
@piece("selfie_stick")
def selfie_stick():
    # extended selfie stick about 80 cm with a phone, leaning 25 degrees, held by the grip
    Bk, Bk2, Ss, Wh, Sc = "#26262a", "#3a3a40", "#c3c6ca", "#e9eaec", "#121418"
    grip = [cyl("grip", [0, .10, 0], .019, .19, Bk, round=.3), cyl("band", [0, .188, 0], .0205, .014, Bk2, round=.3)]
    cap = [torus("cap", [0, .009, 0], .0145, .005, Ss)]
    pole = [cyl("s1", [0, .295, 0], .0105, .22, Ss), cyl("c1", [0, .40, 0], .0125, .016, Ss, round=.2), cyl("s2", [0, .50, 0], .0083, .20, Ss), cyl("c2", [0, .595, 0], .0102, .014, Ss, round=.2), cyl("s3", [0, .66, 0], .0065, .13, Ss)]
    head = [cyl("neck", [0, .725, 0], .012, .032, Bk, round=.2), cyl("knob", [0, .742, 0], .016, .052, Bk2, axis="z", round=.25), cyl("wheel", [0, .742, -.030], .021, .012, Bk, axis="z", round=.3),
            bx("stem", -.010, .010, .745, .775, -.016, -.002, Bk, round=.003), bx("back", -.028, .028, .757, .86, -.019, -.005, Bk, round=.004),
            bx("lower", -.030, .030, .757, .7695, -.012, .012, Bk, round=.002), bx("upper", -.030, .030, .8445, .857, -.012, .012, Bk, round=.002)]
    phone = [bx("phone", -.076, .076, .770, .845, -.0055, .0055, Wh, round=.8)]
    screen = [bx("screen", -.058, .058, .778, .837, .003, .0066, Sc), cyl("homebtn", [.068, .8075, .0055], .0045, .002, "#8b8f95", axis="z"), bx("speaker", -.0685, -.0655, .796, .819, .004, .0064, "#8b8f95")]
    g = lambda n, sh: [grp(n, sh, rotate=[0, 0, -25], at=[-.17, .0085, 0])]
    return "Selfie stick: foam grip, telescoping steel pole, pivot clamp holding a phone", [layer("Foam", "foam", g("grip", grip), rough=.8), layer("Stainless_steel", "stainless_steel", g("pole", pole+cap)),
        layer("Plastic", "plastic", g("clamp", head)), layer("Plastic_phone", "plastic", g("phone", phone)), layer("Clear_glass", "clear_glass", g("screen", screen), rough=.1)], {"mount": "held", "setting": ["home", "street"]}

# ---------------------------------------------------------------- popcorn and soda
@piece("popcorn_and_soda")
def popcorn_and_soda():
    # tub 19 cm wide and 20 cm high with popcorn, lidded cup 22 cm with straw
    Rd, Wh, Pc, Pc2 = "#c8362f", "#f4f0e6", "#f6e7b4", "#efd58c"
    tx, cx = -.062, .080
    tub = shell("tub", [[.066, 0], [.096, .200]], .005, Wh, at=(tx, 0, 0), floor=.008)
    def stripes(n, x, z, r0, r1, h, c, k):
        g = grp(n, [lathe("o", [0, 0, 0], [[r0+.0012, .001], [r1+.0012, h-.001]], c), lathe("i", [0, 0, 0], [[r0-.002, -.01], [r1-.002, h+.01]], c, mode="sub"),
                    grp("keep", [box("s", [0, h/2, 0], [r1*math.pi/k*.95, h+.02, .07], c, repeat=rad(k, (r0+r1)/2))], mode="intersect")], at=[x, 0, z])
        return g
    rims = [torus("tubrim", [tx, .200, 0], .0955, .0042, Wh)]
    one = lambda n, at, a, c: grp(n, [E("a", (0, 0, 0), (.028, .024, .026), c), E("b", (.012, .007, .004), (.020, .019, .019), c, .004), E("d", (-.010, .008, -.006), (.019, .018, .020), c, .004), E("e", (.000, .012, .009), (.018, .017, .017), c, .004)], at=P(*at), rotate=P(*a))
    rnd = random.Random(11); kern = []
    for ring_, n, y in ((.076, 17, .205), (.052, 11, .224), (.027, 6, .241), (0, 1, .252)):
        for i in range(n):
            a = 2*math.pi*(i+rnd.random()*.35)/n
            kern.append(one(f"k{len(kern)}", (tx+ring_*math.cos(a), y+rnd.uniform(-.005, .006), ring_*math.sin(a)), (rnd.uniform(-35, 35), rnd.uniform(0, 360), rnd.uniform(-35, 35)), Pc2 if len(kern) % 5 == 2 else Pc))
    bed = [lathe("bed", [tx, 0, 0], [[.080, .172], [.090, .198], [.060, .222], [.012, .240]], Pc)]
    loose = [one("l1", (tx-.055, .012, .058), (0, 30, 0), Pc), one("l2", (tx+.040, .012, .070), (0, 140, 0), Pc), one("l3", (tx-.072, .012, .075), (0, 250, 0), Pc2)]
    cup = shell("cup", [[.040, 0], [.056, .160]], .004, Rd, at=(cx, 0, .030), floor=.006)
    band = [lathe("band", [cx, 0, .030], [[.0458, .056], [.0496, .090]], Wh), lathe("cut", [cx, 0, .030], [[.040, .04], [.046, .11]], Wh, mode="sub")]
    lid = [lathe("lid", [cx, 0, .030], [[.060, .158], [.060, .166], [.052, .169], [.049, .180], [.020, .184]], "#eeeae2"), torus("lidrim", [cx, .162, .030], .058, .0045, "#eeeae2")]
    s0, s1, s2 = (cx+.006, .175, .030), (cx+.022, .255, .030), (cx+.072, .282, .030)
    straw = [rod("straw1", s0, s1, .0055, Wh), rod("straw2", s1, s2, .0055, Wh), E("elbow", s1, (.012, .012, .012), Wh)]
    bands = []
    for i, (a, b, ts) in enumerate(((s0, s1, (.3, .55, .8)), (s1, s2, (.3, .62)))):
        for j, t in enumerate(ts):
            u0 = [a[q]+(b[q]-a[q])*(t-.06) for q in range(3)]; u1 = [a[q]+(b[q]-a[q])*(t+.06) for q in range(3)]
            bands.append(rod(f"red{i}{j}", u0, u1, .0064, Rd))
    return "Cinema snack: red and white striped tub heaped with popcorn, lidded soda cup with a bent striped straw, a few kernels beside", [
        layer("Paper", "paper", [tub, stripes("tubstripes", tx, 0, .066, .096, .200, Rd, 11), *rims, cup, grp("cupband", band)], rough=.5, finish="printed", hollow=True),
        layer("Vegetable", "vegetable", bed+kern+loose, rough=.8), layer("Plastic", "plastic", lid+straw+bands)], {"mount": "surface", "setting": ["home", "theatre"]}

run(__file__)
