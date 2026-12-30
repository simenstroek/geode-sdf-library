"""Grow list sheet 15 rows 7-8 (kitchen tools and pans) and the police badge again."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

ST, SD, SL, BK = "#c6cacf", "#9aa0a6", "#dde0e3", "#2e3033"
KIT = {"mount": "surface", "setting": ["kitchen"]}
def steel(shapes, name="Stainless_steel", **k): return layer(name, "stainless_steel", shapes, **k)
def disc(n, c_, r, z0, z1, col, **k): return cyl(n, [c_[0], c_[1], (z0+z1)/2], r, z1-z0, col, axis="z", **k)
def G(n, shapes, at=(0, 0, 0), yaw=0): return grp(n, shapes, at=list(at), rotate=[0, yaw, 0])
def rrect(n, w, d, y0, y1, r, col, **k):
    """Slab of w x d with round corners in plan."""
    ym, h = (y0+y1)/2, y1-y0
    return grp(n, [box("a", [0, ym, 0], [w, h, d-2*r], col), box("b", [0, ym, 0], [w-2*r, h, d], col), cyl("c", [w/2-r, ym, d/2-r], r, h, col, mirror="xz")], **k)
def strap(n, a, b, w, t, col, **k):
    """Flat bar from a to b, its wide side up."""
    dx, dy, dz = (b[i]-a[i] for i in range(3)); L = math.sqrt(dx*dx+dy*dy+dz*dz)
    return grp(n, [box("bar", [0, 0, 0], [L+t, t, w], col, rotate=[0, 0, math.degrees(math.atan2(dy, math.hypot(dx, dz)))], round=.5)],
               at=P(*[(a[i]+b[i])/2 for i in range(3)]), rotate=[0, math.degrees(math.atan2(-dz, dx)), 0], **k)


@piece("garlic_press")
def garlic_press():
    # 18 cm long, lying on its side: perforated end of the hopper to the front, hinge left, two grips to the right
    hx, hy = -.042, .023
    holes = [(0, 0)] + [(.0075*cs(a), .0075*sn(a)) for a in range(0, 360, 60)] + [(.0147*cs(a), .0147*sn(a)) for a in range(15, 375, 30)]
    hopper = grp("hopper", [disc("cup", (hx, hy), .023, -.006, .030, ST, round=.08), disc("lip", (hx, hy), .0245, -.008, -.002, SL),
                            disc("bore", (hx, hy), .019, -.02, .024, SD, mode="sub"),
                            *[disc(f"h{i}", (hx+x, hy+y), .0026, .015, .045, BK, mode="sub") for i, (x, y) in enumerate(holes)]])
    low = [spl("grip", [[hx+.015, .013, .020, .0095], [.012, .012, .016, .0065], [.052, .011, .022, .0085], [.092, .011, .026, .0095]], ST, blend=.004),
           strap("tongue", [-.088, hy, .004], [hx-.012, hy, .014], .012, .022, ST)]
    plunger = [disc("ram", (hx, hy), .0172, -.020, -.008, SL, round=.15), disc("stem", (hx, hy), .007, -.027, -.018, ST)]
    up_ = [spl("grip", [[-.082, .016, -.008, .008], [-.045, .020, -.032, .0095], [.010, .014, -.030, .0068], [.092, .011, -.048, .0095]], ST, blend=.004),
           *plunger]
    pin = [cyl("pin", [-.084, hy, .001], .0062, .033, SD, round=.2), cyl("cap", [-.084, hy+.017, .001], .0038, .004, SL, round=.5)]
    return ("Garlic press 18 cm lying on its side: perforated hopper, plunger, two swelling grips on a rivet hinge",
            [steel([G("low", [hopper, *low, *pin])]), steel([G("lever", up_)], "Stainless_steel_lever")],
            {**KIT, "parts": {"lever": part(["Stainless_steel_lever"], "hinge", [-.084, hy, .001], [0, 1, 0])}})


@piece("bottle_opener")
def bottle_opener():
    # 17 cm long, flat: slim handle with a hanging hole, broad rounded loop head with the catch tooth
    T = .008
    def flat(n, pts, y0, y1, col, soft=.004, **k):   # pts (x, z)
        q = [(x, -z) for x, z in pts]
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        return grp(n, [poly("p", q, y0, y1, col, soft=soft)], rotate=[-90, 0, 0], **k)
    handle = [flat("shaft", [(-.072, -.012), (.006, -.0095), (.006, .0095), (-.072, .012)], 0, T, ST, soft=.001),
              cyl("butt", [-.072, T/2, 0], .012, T, ST, round=.2)]
    head = [flat("neck", [(-.004, -.0095), (.022, -.026), (.022, .026), (-.004, .0095)], 0, T, ST),
            flat("body", [(.020, -.027), (.040, -.029), (.076, -.014), (.076, .014), (.040, .029), (.020, .027)], 0, T, ST, soft=.009),
            cyl("nose", [.069, T/2, 0], .016, T, ST, round=.2)]
    opening = flat("gap", [(.022, -.012), (.043, -.0185), (.064, -.010), (.064, .010), (.043, .0185), (.022, .012)], -.01, .03, SD, soft=.007, mode="sub")
    tooth = [flat("tooth", [(.017, -.007), (.031, -.0045), (.031, .0045), (.017, .007)], 0, T, ST, soft=.002)]
    cut = [cyl("hole", [-.071, 0, 0], .0055, .1, SD, mode="sub"), rrect("panel", .056, .011, T-.0016, T+.01, .0054, SD, mode="sub", at=[-.026, 0, 0])]
    body = grp("opener", [grp("outer", [*handle, *head, opening], blend=0), *tooth, *cut])
    return "Bottle opener 17 cm: flat steel handle with a hole, rounded loop head with a catch tooth", [steel([G("all", [body], (-.001, 0, 0), 0)])], KIT


@piece("pizza_cutter")
def pizza_cutter():
    # 23 cm: wheel 9 cm lying flat at the left, fork, finger guard, round handle with a hanging loop
    y = .014; wx = -.075
    wheel = [lathe("blade", [wx, y, 0], [[.040, -.0022], [.0452, -.0004], [.0452, .0004], [.040, .0022]], SL),
             cyl("face", [wx, y+.002, 0], .030, .0016, ST, round=.3)]
    fork = [grp("fork", [strap("arm", [wx, y+.0048, 0], [-.022, y+.0048, 0], .014, .0036, ST), strap("armb", [wx, y-.0048, 0], [-.022, y-.0048, 0], .014, .0036, ST),
                         box("yoke", [-.024, y, 0], [.014, .014, .018], ST, round=.3), cyl("rivet", [wx, y, 0], .0065, .0145, SD, round=.3),
                         cyl("boss", [wx, y+.007, 0], .0035, .003, SL, round=.5)])]
    guard = [box("guard", [-.014, y, 0], [.008, .024, .046], ST, round=.35), strap("wing", [-.014, y, .020], [-.022, y, .034], .012, .006, ST, mirror="z")]
    grip = [lathe("grip", [0, y, 0], [[.0095, -.012], [.012, -.008], [.0122, .050], [.0135, .086], [.0135, .096], [.009, .100]], ST, axis="x"),
            cyl("collar", [-.009, y, 0], .0128, .005, SD, axis="x", round=.3),
            grp("groove", [torus("g", [0, y, 0], .0134, .0012, SD, axis="x")], at=[.075, 0, 0]),
            bent("loop", [(.094, y, -.0075), (.116, y, -.0075), (.116, y, .0075), (.094, y, .0075)], .0028, ST, f=.008)]
    return ("Pizza cutter 23 cm: flat cutting wheel in a fork, finger guard, round steel handle with a hanging loop",
            [steel([G("body", [*fork, *guard, *grip], (-.0, 0, 0))]), steel([G("w", wheel)], "Stainless_steel_wheel")],
            {**KIT, "parts": {"wheel": part(["Stainless_steel_wheel"], "spin", [wx, y, 0], [0, 1, 0])}})


@piece("measuring_spoons")
def measuring_spoons():
    # four spoons fanned from one ring: bowls 52, 43, 34, 27 mm, about 17 x 12 cm together
    ring_at = (.060, .014, -.045)
    out = [torus("ring", [ring_at[0]+.009, ring_at[1], ring_at[2]-.007], .015, .0026, SD)]
    for i, (d, x, z) in enumerate([(.056, -.070, -.012), (.046, -.028, .036), (.036, .022, .045), (.029, .068, .034)]):
        r = d/2; h = r*.78
        bowl = shell(f"bowl{i}", [[r*.42, 0], [r*.72, h*.16], [r*.92, h*.5], [r, h]], .0028, ST, at=(x, 0, z), inside=SL)
        lip = torus(f"lip{i}", [x, h-.001, z], r-.0012, .0019, SL)
        u = (ring_at[0]-x, ring_at[2]-z); L = math.hypot(*u); u = (u[0]/L, u[1]/L)
        a = (x+u[0]*(r-.001), h-.0014, z+u[1]*(r-.001)); b = (ring_at[0], ring_at[1]-.001+.0028*i*.3, ring_at[2])
        out += [bowl, lip, strap(f"arm{i}", list(a), list(b), .0085+d*.04, .0034, ST),
                cyl(f"eye{i}", [b[0], b[1], b[2]], .0065, .0034, ST, round=.3)]
    return "Four measuring spoons fanned out on one ring", [steel([G("all", out, (.004, 0, 0))])], KIT


@piece("sieve")
def sieve():
    # bowl 18 cm across, 8 cm deep, with wire handle: 36 cm; the mesh is a thin darker bowl with a few crossing wires
    R, H = .09, .082
    prof = [[.022, 0], [.050, .008], [.072, .027], [.085, .052], [.089, H]]
    bowl = grp("mesh", [shell("bowl", prof, .0042, "#8c9298", inside="#a2a7ac"),
                        grp("weave", [box("wx", [-.077, H/2, 0], [.0022, H*3, .3], "#6f757b", repeat=lin(12, 1, 1, .014, 0, 0)),
                                      box("wz", [0, H/2, -.077], [.3, H*3, .0022], "#6f757b", repeat=lin(1, 1, 12, 0, 0, .014))], mode="seam", blend=.0012)])
    frame = [torus("rim", [0, H, 0], R, .0048, SL), torus("band", [0, .030, 0], .0735, .0022, ST),
             bent("handle", [(.089, H, -.012), (.135, H, -.012), (.160, H+.002, -.019), (.268, H+.002, -.019), (.278, H+.002, 0), (.268, H+.002, .019), (.160, H+.002, .019), (.135, H, .012), (.089, H, .012)], .0042, SL, f=.014),
             bent("hook", [(-.088, H, -.016), (-.116, H, -.011), (-.116, H, .011), (-.088, H, .016)], .0036, SL, f=.01)]
    return "Kitchen sieve 36 cm: mesh bowl, steel rim, long wire handle and a resting hook", [steel([G("m", [bowl], (-.08, 0, 0))], "Stainless_steel_mesh"), steel([G("f", frame, (-.08, 0, 0))])], KIT


@piece("salad_spinner")
def salad_spinner():
    # clear bowl 26 cm, slotted white basket, clear lid with a white drive disc and crank: 22 cm high
    W, CL = "#f1f2ee", "#d5e6ea"
    bowl = [shell("bowl", [[.092, 0], [.104, .006], [.118, .050], [.128, .140]], .0045, CL), torus("lipb", [0, .139, 0], .128, .0042, CL)]
    basket = [grp("basket", [shell("tub", [[.076, .014], [.090, .022], [.104, .070], [.112, .136]], .0045, W),
                             box("slot", [0, .076, 0], [.011, .074, .3], W, mode="sub", round=.9, repeat=rad(12, 0))]),
              torus("top", [0, .134, 0], .109, .0045, W)]
    lid = [grp("lid", [lathe("skirt", [0, 0, 0], [[.131, .141], [.131, .152], [.112, .165], [.075, .172]], CL), lathe("under", [0, 0, 0], [[.122, .130], [.122, .149], [.108, .159], [.072, .166]], CL, mode="sub"),
                       cyl("open", [0, .17, 0], .066, .05, CL, mode="sub")])]
    drive = [cyl("plate", [0, .172, 0], .074, .016, W, round=.35), cyl("hub", [0, .186, 0], .030, .014, W, round=.4)]
    crank = [strap("arm", [0, .196, 0], [.084, .196, .024], .026, .012, W), cyl("boss", [0, .194, 0], .017, .014, W, round=.4),
             cyl("stem", [.084, .210, .024], .011, .03, W), lathe("knob", [.084, .222, .024], [[.016, 0], [.024, .005], [.024, .014], [.016, .019]], W)]
    return ("Salad spinner: clear bowl, slotted basket, lid with a crank and knob; empty",
            [layer("Clear_glass", "clear_glass", bowl), layer("Plastic_basket", "plastic", basket), layer("Clear_glass_lid", "clear_glass", lid), layer("Plastic_lid", "plastic", drive), layer("Plastic_crank", "plastic", crank)],
            {**KIT, "parts": {"lid": part(["Clear_glass_lid", "Plastic_lid"], "loose"), "basket": part(["Plastic_basket"], "spin", [0, .075, 0], [0, 1, 0]), "crank": part(["Plastic_crank"], "spin", [0, .19, 0], [0, 1, 0], on="lid")}})


@piece("juicer")
def juicer():
    # electric citrus juicer 30 cm: steel motor base on a flared foot, black ring, clear collar, ribbed cone, spout to the front left
    CL = "#cfdde1"
    base = grp("base", [lathe("foot", [0, 0, 0], [[.098, 0], [.099, .012], [.086, .030], [.080, .060], [.079, .175]], ST),
                        grp("arch", [cyl("a", [0, .028, .1], .030, .08, SD, axis="z"), box("b", [0, .0, .1], [.060, .056, .08], SD)], mode="sub", at=[0, 0, 0]),
                        torus("seam", [0, .040, 0], .0845, .0016, SD, mode="sub")])
    soles = [box("sole", [.055, .005, .055], [.04, .01, .04], BK, round=.3, mirror="xz")]
    black = [cyl("band", [0, .184, 0], .082, .020, BK, round=.1)]
    collar = [shell("cup", [[.080, .192], [.089, .205], [.092, .262]], .005, CL, floor=.008), torus("lip", [0, .262, 0], .091, .0048, CL)]
    spout = [grp("spout", [box("trough", [0, .196, .100], [.032, .016, .050], ST, rotate=[22, 0, 0], round=.25), box("groove", [0, .204, .108], [.018, .014, .066], SD, rotate=[22, 0, 0], mode="sub")], rotate=[0, -28, 0])]
    cone = [grp("reamer", [lathe("dome", [0, 0, 0], [[.050, .244], [.046, .262], [.036, .285], [.022, .302], [.006, .312]], SL),
                           box("flute", [0, .29, .047], [.0075, .1, .022], SD, mode="sub", round=.8, rotate=[-33, 0, 0], repeat=rad(14, 0))]),
            cyl("plate", [0, .244, 0], .070, .008, ST, round=.3), cyl("post", [0, .22, 0], .016, .05, ST), ball("tip", [0, .311, 0], .013, SL)]
    return ("Electric citrus juicer 32 cm: steel motor base, clear juice collar, ribbed reamer cone and a spout; empty",
            [steel([base]), layer("Plastic", "plastic", [*soles, *black]), layer("Clear_glass_cup", "clear_glass", collar), steel(spout, "Stainless_steel_spout"), steel(cone, "Stainless_steel_reamer")],
            {**KIT, "parts": {"reamer": part(["Stainless_steel_reamer"], "spin", [0, .25, 0], [0, 1, 0]), "cup": part(["Clear_glass_cup", "Stainless_steel_spout"], "loose")}})


@piece("ice_cream_scoop")
def ice_cream_scoop():
    # 22 cm: round bowl 7 cm, neck, two sprung grip arms joined at the end, sweeper blade in the bowl
    bx_, r = .075, .035; h = .034
    bowl = shell("bowl", [[.010, 0], [.023, .005], [.032, .018], [r, h]], .004, ST, at=(bx_, 0, 0), inside=SL, floor=.005)
    lip = torus("lip", [bx_, h-.001, 0], r-.0018, .0024, SL)
    sweeper = grp("sweep", [torus("arc", [0, 0, 0], .027, .0022, SD, axis="x"), box("half", [0, .03, 0], [.02, .06, .08], SD, mode="sub")], at=[bx_, h-.001, 0])
    y = .016
    neck = [rod("neck", [bx_-r+.004, y+.004, 0], [.005, y, 0], .0065, ST), ball("knuckle", [.008, y, 0], .019, ST), cyl("pin", [.008, y+.008, 0], .005, .007, SL, round=.4)]
    arms = [spl("arm", [[.008, y, .004, .0058], [-.020, y, .013, .0052], [-.065, y, .023, .0055], [-.108, y, .027, .0062]], ST, mirror="z"),
            spl("inner", [[.004, y, .002, .0035], [-.040, y, .007, .0035], [-.096, y, .019, .0035]], SD, mirror="z"),
            rod("end", [-.108, y, -.027], [-.108, y, .027], .0058, ST, round_=1), rod("spring", [-.092, y, -.022], [-.092, y, .022], .0032, SD)]
    return ("Ice cream scoop 22 cm: round bowl with a sweeper blade, neck with a pivot, sprung two-arm grip",
            [steel([G("s", [bowl, lip, *neck, *arms], (.001, 0, 0))]), steel([G("w", [sweeper], (.001, 0, 0))], "Stainless_steel_sweeper")],
            {**KIT, "parts": {"sweeper": part(["Stainless_steel_sweeper"], "hinge", [bx_, h, 0], [0, 0, 1])}})


@piece("cookie_cutter")
def cookie_cutter():
    # star 10 cm across, 3 cm tall strip with a rolled top edge, open both ways
    def pts(R, r): return [((R if i % 2 == 0 else r)*math.cos(math.radians(90+36*i)), (R if i % 2 == 0 else r)*math.sin(math.radians(90+36*i))) for i in range(10)]
    def offset(p, w):   # inward by w (negative: outward)
        lines = []
        for a, b in zip(p, p[1:]+p[:1]):
            d = (b[0]-a[0], b[1]-a[1]); l = math.hypot(*d); n = (-d[1]/l, d[0]/l); lines.append(((a[0]+n[0]*w, a[1]+n[1]*w), d))
        out = []
        for i in range(len(p)):
            (a, d), (b, e) = lines[i-1], lines[i]; t = ((b[0]-a[0])*e[1]-(b[1]-a[1])*e[0])/(d[0]*e[1]-d[1]*e[0]); out.append((a[0]+d[0]*t, a[1]+d[1]*t))
        return out
    def star(n, p, z0, z1, col, **k):
        kids = [poly(f"ray{i}", [p[(2*i-1) % 10], p[2*i], p[(2*i+1) % 10]], z0, z1, col) for i in range(5)]
        inner = [p[i] for i in (1, 3, 5, 7, 9)]
        kids.append(poly("core", [(x*1.02, y*1.02) for x, y in inner], z0, z1, col))
        return grp(n, kids, **k)
    base = pts(.052, .025)
    wall = grp("wall", [star("out", base, 0, .030, ST), star("in", offset(base, .0021), -.01, .045, SD, mode="sub")], rotate=[-90, 0, 0])
    lip = grp("lip", [star("out", offset(base, -.0011), .027, .031, SL), star("in", offset(base, .0028), .02, .04, SL, mode="sub")], rotate=[-90, 0, 0])
    return "Star cookie cutter 10 cm: a bent steel strip with a rolled top edge", [steel([G("c", [wall, lip], (0, 0, .005))])], KIT


@piece("cookie_sheet")
def cookie_sheet():
    # 42 x 29 cm, rim 2.6 cm with a rolled lip
    A = "#c3c6c9"
    tray = grp("tray", [rrect("outer", .400, .270, 0, .022, .022, A), rrect("inner", .378, .248, .006, .1, .015, "#d2d5d7", mode="sub")])
    lip = grp("lip", [rrect("out", .422, .292, .019, .027, .030, SL), rrect("in", .384, .254, -.01, .1, .017, SL, mode="sub")])
    return "Baking sheet 42 x 29 cm: flat tray with a low wall and a rolled rim; empty", [layer("Aluminium", "aluminium", [tray, lip])], KIT


@piece("muffin_tin")
def muffin_tin():
    # 36 x 27 cm, twelve cups 6.8 cm across and 3.4 cm deep, raised outer rim
    A, D = "#a7abaf", "#8b9095"; H = .036; s = .082
    cups = grp("cups", [shell("cup", [[.025, 0], [.028, .004], [.0375, H-.002]], .0033, D, floor=.004)], at=[-1.5*s, 0, -s])
    cups["repeat"] = lin(4, 1, 3, s, 0, s)
    holes = grp("holes", [cyl("h", [0, H, 0], .0345, .03, D, mode="add")], at=[-1.5*s, 0, -s])
    holes["repeat"] = lin(4, 1, 3, s, 0, s); holes["mode"] = "sub"
    plate = grp("plate", [rrect("p", .360, .272, H-.006, H, .020, A), holes])
    rim = grp("rim", [rrect("o", .366, .278, H-.008, H+.005, .023, A), rrect("i", .348, .260, 0, .1, .015, A, mode="sub")])
    return "Muffin tin with twelve cups, 37 x 28 cm; empty", [layer("Steel", "steel", [plate, rim, cups])], KIT


@piece("cake_pan")
def cake_pan():
    # round 24 cm pan, 6 cm deep, rolled rim
    pan = shell("pan", [[.108, 0], [.112, .004], [.118, .060]], .004, "#9ea2a6", floor=.005, inside="#b4b8bb")
    return "Round cake pan 24 cm, 6 cm deep, rolled rim; empty", [layer("Steel", "steel", [pan, torus("lip", [0, .0595, 0], .119, .0045, SL), torus("foot", [0, .009, 0], .1128, .0014, "#8c9094")])], KIT


@piece("pie_dish")
def pie_dish():
    # glass dish 28 cm, 5 cm deep, ribbed wall and scalloped rim
    CL, C2 = "#cbe2e6", "#e2f0f2"
    dish = grp("dish", [shell("d", [[.098, 0], [.106, .006], [.130, .044]], .0058, CL, floor=.007),
                        box("rib", [0, .026, .1345], [.009, .03, .02], CL, mode="sub", round=.9, rotate=[30, 0, 0], repeat=rad(30, 0))])
    rim = [torus("lip", [0, .044, 0], .1315, .0048, C2), ball("scallop", [0, .044, .1345], [.022, .011, .016], C2, repeat=rad(30, 0))]
    rimg = grp("rimg", [*rim, cyl("bore", [0, .044, 0], .1255, .05, C2, mode="sub")])
    return "Glass pie dish 29 cm with a ribbed wall and scalloped rim; empty", [layer("Clear_glass", "clear_glass", [dish, rimg])], KIT


@piece("wok")
def wok():
    # 36 cm round iron wok 11 cm deep, two riveted loop handles
    C, CI = "#8f918f", "#a3a5a2"
    pan = shell("pan", [[.050, 0], [.085, .007], [.125, .028], [.157, .058], [.178, .104]], .005, C, floor=.0055, inside=CI)
    lip = torus("lip", [0, .1035, 0], .1765, .0042, "#b4b6b3")
    ear = grp("ears", [bent("loop", [(.172, .098, -.050), (.196, .122, -.044), (.208, .140, -.022), (.208, .140, .022), (.196, .122, .044), (.172, .098, .050)], .0062, SL, f=.022),
                       strap("lug", [.166, .088, .048], [.176, .104, .050], .020, .008, ST, mirror="z"),
                       ball("rivet", [.164, .090, .048], .010, SD, mirror="z")])
    other = grp("ear2", [ear], rotate=[0, 180, 0])
    return "Wok 42 cm across the handles: deep round bowl, two loop handles riveted on; empty", [layer("Steel", "steel", [G("w", [pan, lip, ear, other], (0, 0, 0), 25)])], KIT


@piece("saucepan")
def saucepan():
    # 17 cm pan 11 cm deep, lid with an arched grip, long handle rising to the back right
    pan = shell("pan", [[.080, 0], [.086, .008], [.086, .112]], .0045, ST, floor=.008, inside=SD)
    body = [pan, torus("lip", [0, .112, 0], .0865, .0038, SL), torus("base", [0, .014, 0], .0862, .0014, SD),
            box("plate", [.087, .092, 0], [.008, .028, .034], ST, round=.3), ball("rivet", [.092, .092, .009], .008, SL, mirror="z"),
            spl("handle", [[.088, .092, 0, .0085], [.125, .112, 0, .007], [.170, .130, 0, .0085], [.232, .146, 0, .0105]], ST, blend=.003)]
    end = grp("eye", [box("h", [.228, .146, 0], [.014, .05, .008], BK)])
    body = [*body[:-1], grp("h", [body[-1], cyl("hole", [.226, .146, 0], .0045, .06, SD, mode="sub")])]
    lid = [lathe("lid", [0, 0, 0], [[.089, .114], [.089, .119], [.070, .127], [.035, .133], [.004, .135]], SL), torus("ridge", [0, .1205, 0], .080, .0022, ST),
           bent("grip", [(-.030, .130, 0), (-.026, .157, 0), (.026, .157, 0), (.030, .130, 0)], .0055, ST, f=.016),
           cyl("foot", [.030, .132, 0], .010, .006, ST, round=.3, mirror="x")]
    return ("Saucepan 17 cm with its lid on: straight steel pot, long riveted handle; empty inside",
            [steel([G("b", body, (-.06, 0, .025), 25)]), steel([G("l", lid, (-.06, 0, .025), 25)], "Stainless_steel_lid")],
            {**KIT, "parts": {"lid": part(["Stainless_steel_lid"], "loose")}})


@piece("pressure_cooker")
def pressure_cooker():
    # 24 cm pot, 26 cm high with the lid: two-part black handle to the right, helper handle left, weight valve
    pot = [shell("pot", [[.100, 0], [.110, .012], [.112, .150]], .005, ST, floor=.01, inside=SD), torus("lip", [0, .149, 0], .113, .0045, SL), torus("base", [0, .022, 0], .1112, .0015, SD)]
    low = [box("long", [.170, .139, 0], [.135, .016, .036], BK, round=.45), box("root", [.114, .137, 0], [.030, .026, .056], BK, round=.3),
           grp("helper", [box("h", [-.135, .137, 0], [.052, .018, .086], BK, round=.45), box("gap", [-.138, .137, 0], [.022, .05, .048], BK, round=.5, mode="sub")])]
    lid = [lathe("lid", [0, 0, 0], [[.117, .152], [.117, .164], [.098, .174], [.060, .183], [.006, .188]], SL), torus("edge", [0, .158, 0], .1165, .0042, ST)]
    top = [box("long", [.162, .171, 0], [.150, .020, .034], BK, round=.45), box("root", [.092, .174, 0], [.050, .024, .050], BK, round=.35), box("tail", [.236, .167, 0], [.03, .017, .032], BK, round=.5),
           cyl("vfoot", [0, .190, 0], .019, .008, BK, round=.3), cyl("vstem", [0, .202, 0], .008, .024, BK), lathe("weight", [0, .208, 0], [[.011, 0], [.018, .006], [.018, .018], [.011, .023]], BK),
           cyl("safety", [-.052, .184, .032], .013, .018, BK, round=.3)]
    red = [cyl("pin", [.094, .188, 0], .008, .010, "#b5473a", round=.4)]
    yaw = 18; at = (-.05, 0, .016)
    return ("Pressure cooker 24 cm: steel pot and locking lid, long black two-part handle, helper handle, weight valve and safety pin",
            [steel([G("p", pot, at, yaw)]), layer("Plastic", "plastic", [G("ph", low, at, yaw)], finish="polished"), steel([G("l", lid, at, yaw)], "Stainless_steel_lid"),
             layer("Plastic_lid", "plastic", [G("t", top, at, yaw)]), layer("Plastic_pin", "plastic", [G("r", red, at, yaw)])],
            {**KIT, "parts": {"lid": part(["Stainless_steel_lid", "Plastic_lid", "Plastic_pin"], "loose")}})


@piece("police_badge")
def police_badge():
    # shield badge 7.4 x 8.6 cm standing on its soft point: raised rim, domed star in a ring, two curved ribbons, pin behind
    S1, S2, S3 = "#cdd1d6", "#a6adb5", "#e6e9ec"; CY = .043
    W = [(0, .0012), (.003, .0075), (.008, .0150), (.014, .0218), (.021, .0272), (.029, .0311), (.037, .0330), (.047, .0334)]
    def top(x):   # gently waved: raised middle, shallow dips, soft shoulder points
        t = abs(x)/.036
        return .0805+.0048*max(0, 1-(t/.55)**2)+.0050*max(0, (t-.55)/.45)**1.6
    def shield(n, f, z0, z1, c, **k):
        s = lambda pts: [(x*f, CY+(y-CY)*f) for x, y in pts]
        low = [poly(f"low{i}", s([(-a, y0), (a, y0), (b, y1+.0002), (-b, y1+.0002)]), z0, z1, c) for i, ((y0, a), (y1, b)) in enumerate(zip(W, W[1:]))]
        xs = [-.037+.074*i/20 for i in range(21)]
        cols = [poly(f"col{i}", s([(a, .046), (b+.0001, .046), (b+.0001, top(b)), (a, top(a))]), z0, z1, c) for i, (a, b) in enumerate(zip(xs, xs[1:]))]
        R = .042; cuts = [disc(f"waist{sg}", (sg*(.0305+R)*f, CY+(.062-CY)*f), R*f, z0-.003, z1+.003, c, mode="sub") for sg in (1, -1)]
        return grp(n, [*low, grp("upper", [*cols, *cuts])], **k)
    plate = grp("shield", [shield("plate", 1.0, -.0045, .0025, S1), shield("field", .87, .0004, .02, S2, mode="sub")])
    back = shield("floor", .9, -.0035, .0006, S2)
    oy = .0445
    def ray(i):
        R, r, B = .0168, .0062, .05
        kite = poly("kite", [(0, -.0015), (r*sn(36), r*cs(36)), (0, R), (-r*sn(36), r*cs(36))], 0, .0062, S3)
        cuts = []
        for sg in (1, -1):
            a = sg*34
            cuts.append(box(f"slope{sg}", [B/2*sn(a), .008, .0054+B/2*cs(a)], [B, B, B], S3, rotate=[0, a, 0], mode="sub"))
        return grp(f"ray{i}", [kite, *cuts], at=[0, oy, 0], rotate=[0, 0, 72*i])
    star = [ray(i) for i in range(5)] + [torus("ring", [0, oy, .0012], .0199, .0015, S3, axis="z")]
    def ribbon(n, centre_y, R, half, up_):
        a = math.degrees(math.asin(half/R)); cy = centre_y-up_*R
        band = grp(n, [disc("o", (0, cy), R+.0046, 0, .0028, S3), disc("i", (0, cy), R-.0046, -.01, .02, S3, mode="sub"),
                       box("keep", [0, centre_y, .001], [2*half, .035, .02], S3, mode="intersect")])
        ex = half; ey = cy+up_*math.sqrt(R*R-half*half)
        tail = grp(n+"_tails", [box("tail", [ex+.0024, ey-up_*.0034, .0009], [.0085, .0072, .0018], S1, rotate=[0, 0, -up_*a]),
                                box("notch", [ex+.0075, ey-up_*.0048, .001], [.0042, .0042, .02], S1, rotate=[0, 0, 45-up_*a], mode="sub")], mirror="x")
        return [tail, band]
    bands = [*ribbon("upper", .0712, .050, .0215, 1), *ribbon("lower", .0183, .040, .0170, -1)]
    pin = [box("clasp", [0, .050, -.0055], [.030, .009, .004], S2, round=.4)]
    return ("Police badge 8.6 cm: silver shield with a raised rim, ridged five pointed star in a ring, two curved blank ribbons",
            [layer("Steel", "steel", [plate, back, *star, *bands, *pin], rough=.3, metal=.7)], {"mount": "surface", "aka": ["badge", "sheriff badge"]})


run(__file__)
