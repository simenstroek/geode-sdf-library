"""Batch 35, scifi_kitbash tools. Usage: python tools/designs/sk_35.py [type ...]  (writes the next candidate of each).
Everything mounts on sk_29's tool_disc() and reaches out along +z; side profiles are drawn in (z, y)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import box, cyl, grp, lin, rad
from scifi_kit import *
from sk_02 import zc, zring, zl, torus
from sk_29 import DIR, tool_disc, xc, rod, bar, ang, ram, layers, fan
from panel_lines import follow

COPPER = BRONZE


def cut(n, at, size, c=HULL, **k): return box(n, at, size, c, mode="sub", **k)


def prism(n, pts, w, c, x=0, **k):
    """Convex (z, y) polygon, `w` thick in x: a box less one half-space per edge."""
    zs, ys = [p[0] for p in pts], [p[1] for p in pts]
    mz, my = sum(zs)/len(pts), sum(ys)/len(pts)
    turns = [(b[0]-a[0])*(d[1]-b[1])-(b[1]-a[1])*(d[0]-b[0]) for a, b, d in zip(pts, pts[1:]+pts[:1], pts[2:]+pts[:2])]
    assert all(t > 0 for t in turns) or all(t < 0 for t in turns), (n, "not convex", turns)
    kids = [box("stock", [x, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2], [w, max(ys)-min(ys)+.02, max(zs)-min(zs)+.02], c)]
    for i, a in enumerate(pts):
        b = pts[(i+1) % len(pts)]
        l = math.dist(a, b); nz, ny = (b[1]-a[1])/l, -(b[0]-a[0])/l
        if nz*((a[0]+b[0])/2-mz)+ny*((a[1]+b[1])/2-my) < 0: nz, ny = -nz, -ny
        kids.append(cut(f"side{i}", [x, (a[1]+b[1])/2+ny*.5, (a[0]+b[0])/2+nz*.5], [w+.1, 1, l+1], c, rotate=[ang(a, b), 0, 0], blend=.006))
    return grp(n, kids, **k)


def lines(n, *kids, d=.012):
    return {"name": n, "at": [0, 0, 0], "mode": "seam", "chamfer": True, "blend": d, "color": DARK, "children": list(kids)}


def face(n, x, pts, **k):
    """follow() on the face at x of a prism with profile pts."""
    zs, ys = [p[0] for p in pts], [p[1] for p in pts]
    k.setdefault("t", .08)
    return follow(n, [(x, y, z) for z, y in pts], inside=(x-.05 if x > 0 else x+.05, sum(ys)/len(ys), sum(zs)/len(zs)), **k)


def cable(n, pts, r, c=RUBBER):
    return {"name": n, "points": [[*p, r] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0}


# ---- winch ----
def cable_drum():
    Z, R = .48, .335
    frame = [(.06, -.29), (.53, -.10), (.53, .10), (.06, .27)]
    side = [prism("plate", frame, .06, HULL, x=.335),
            xc("bearing", .34, 0, Z, .11, .085, HULL_L, blend=.035, round=.1),
            prism("window", [(.14, -.19), (.36, -.085), (.36, .07), (.14, .18)], .2, HULL, x=.335, mode="sub", blend=.012),
            xc("foot_boss", .335, -.22, .14, .055, .075, HULL, blend=.02),
            lines("frame_line", face("rim", .365, frame, margin=.028, corner=.03, open=[1], t=.05), d=.007)]
    back = [box("back", [0, -.01, .065], [.70, .52, .055], HULL, round=.12, blend=.015),
            zc("neck", .03, .07, .13, HULL_L, blend=.015),
            lines("back_line", follow("cover", [(-.35, -.27, .0925), (.35, -.27, .0925), (.35, .25, .0925), (-.35, .25, .0925)], margin=.06, corner=.05, cut=[2], inside=(0, 0, .05), t=.02), d=.008)]
    disc, heads = tool_disc()
    frames = grp("frames", side, mirror="x")
    flange_ = grp("flanges", [xc("disc", .27, 0, Z, R, .10, HULL_L, round=0),
                              box("rim_faces", [.27, 0, Z], [.07, 1, 1], HULL_L, mode="intersect", blend=.016, chamfer=True),
                              xc("recess", .312, 0, Z, R-.048, .066, HULL_D, mode="sub", blend=.006),
                              xc("hub", .272, 0, Z, .10, .06, HULL_L, round=.1, blend=.026),
                              grp("spokes", [box("spoke", [.272, .185, 0], [.058, .22, .05], HULL_L, blend=.044)], at=[0, 0, Z], repeat=rad(6, 0, "x"), blend=.044)], mirror="x")

    def winding(n, x0, x1, ro):
        k = max(2, round((x1-x0)/.05)); p = (x1-x0)/k
        prof = [[ro-.03, x0]]
        for i in range(k): prof += [[ro, x0+p*(i+.5)], [ro-.03, x0+p*(i+1)]]
        return {"name": n, "brush": "lathe", "at": [-(x0+x1)/2, 0, Z], "rotate": [0, 0, 90], "profile": [[r, h-(x0+x1)/2] for r, h in prof], "color": FRAME, "blend": 0}
    wound = [winding("wound_a", -.045, .24, .25), winding("wound_b", -.24, -.04, .275)]
    end = [cable("lead", [[-.04, .25, .55], [-.04, .16, .72], [-.04, -.04, .80], [-.04, -.24, .81], [-.04, -.36, .81]], .027, FRAME),
           torus("eye", .065, .025, "z", STEEL, at=(-.04, -.46, .81)),
           cyl("ferrule", [-.04, -.37, .81], .04, .09, STEEL, round=.25)]
    pins = [xc("axle", 0, 0, Z, .045, .80, STEEL), grp("caps", [xc("cap", .395, 0, Z, .07, .035, STEEL), xc("nut", .42, 0, Z, .034, .03, STEEL)], mirror="x"),
            xc("tie_bar", 0, -.22, .14, .028, .70, STEEL),
            grp("back_bolts", [cyl("nut", [.25, .18, .095], .022, .02, STEEL, axis="z", round=.25)], mirror="xy")]
    return ("Winch drum on the standard tool disc (back z=0). A back plate and two cast cradle plates carry a flanged drum on a through axle; "
            "two layers of wound cable, the loose end dropping off the front to a swaged eye; a tie bar between the cradles.",
            layers([disc, grp("back_plate", back), frames, flange_], [], [heads, *pins, *end[1:]], [*wound, end[0]]))


# ---- shared motor for auger and cutter head ----
def motor():
    """One-piece drum motor z .04 .. .50 with a saddle box; returns (casting, fittings)."""
    R = .21
    body = [zc("neck", .03, .09, .13, HULL_L, blend=.015), zc("drum", .08, .42, R, HULL, round=.08, blend=.015),
            zc("collar", .40, .47, R+.025, HULL_L, round=.12, blend=.004), zc("lip", .465, .52, .14, HULL_L, round=.12, blend=.004),
            zring("groove_ring", .355, .37, R+.05, R-.012, HULL_D, mode="sub"),
            # saddle: the drum grown, kept inside a panel, so it bends with the motor
            grp("saddle", [zc("grown", .10, .33, R+.022, HULL_L), box("keep", [0, .2, .21], [.22, .3, .21], HULL_L, mode="intersect", round=.1)], blend=.006),
            box("top_box", [0, .235, .20], [.14, .07, .15], HULL_L, round=.18, blend=.008),
            grp("side_cover", [zc("grown", .11, .34, R+.016, HULL_L), box("keep", [.2, -.02, .215], [.3, .17, .18], HULL_L, mode="intersect", round=.3)], blend=.005, mirror="x"),
            lines("drum_lines", box("belly", [0, -.22, .215], [.20, .2, .19], DARK, round=.3),
                  box("back_ring", [0, 0, -.03], [.6, .6, .22], DARK), d=.01),
            lines("top_line", box("lid", [0, .28, .195], [.09, .06, .095], DARK, round=.25), d=.007)]
    bolts = [grp("cover_bolts", [xc("nut", R+.016, .03, .15, .018, .016, STEEL), xc("nut2", R+.016, -.07, .28, .018, .016, STEEL)], mirror="x"),
             grp("collar_bolts", [zc("nut", .462, .485, .015, STEEL)], repeat=rad(8, R-.01, "z"))]
    hose = [cable("hose", [[.075, .24, .18], [.17, .27, .17], [.245, .17, .15], [.27, .04, .14], [.215, -.02, .13]], .022),
            xc("gland", .21, -.02, .13, .035, .04, STEEL)]
    return body, bolts+hose[1:], hose[:1]


def drill_auger():
    body, bolts, hose = motor()
    disc, heads = tool_disc(*body)
    z0, z1, pitch, turns, per = .58, 1.30, .27, 2.5, 9
    n = int(turns*per)
    core_r = lambda z: .12-.07*min(1, max(0, (z-z0)/(z1-z0)))
    def helix(name, off, tube, c):
        pts = []
        for i in range(n+1):
            a = 2*math.pi*i/per; z = z0+pitch*i/per; f = i/n
            r = core_r(z)+off*(1-.45*f)
            pts.append([round(-r*math.sin(a), 4), round(r*math.cos(a), 4), round(z, 4), round(tube*(1-.3*f), 4)])
        return {"name": name, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": .034}
    core = [zc("socket", .50, .62, .13, HULL_D, round=.1),
            zl("shaft", [[.12, .56], [.10, .75], [.08, 1.0], [.05, 1.30], [.045, 1.34]], HULL_D, blend=.01)]
    flight = grp("screw", [*core, *[helix(f"web{i}", off, .019, HULL_L) for i, off in enumerate((.016, .044, .072))],
                           helix("edge", .100, .021, HULL_D)])
    tip = [zl("pilot", [[.075, 1.30], [.07, 1.36], [0, 1.56]], STEEL),
           ]
    return ("Auger drill on the standard tool disc (back z=0). A one-piece drum motor with collar, saddle cover and side covers, a hose into its side; "
            "a tapering twisted screw flight grown out of a conical shaft with a hardened pilot point.",
            layers([disc], [flight], [heads, *bolts, grp("tip", tip)], hose))


def drill_roadheader():
    body, bolts, hose = motor()
    disc, heads = tool_disc(*body)
    C, R = .86, .35
    # +az turns +y toward -x (as rotate z does); polar 0 is the front pole
    on = lambda az, pol, r: [-r*math.sin(math.radians(az))*math.sin(math.radians(pol)), r*math.cos(math.radians(az))*math.sin(math.radians(pol)), C+r*math.cos(math.radians(pol))]
    spiral = lambda pol: 1.0*(pol-8)
    pts = [on(spiral(p), p, R) for p in (17, 36, 58, 82, 106, 128)]      # a chain of capsules: a sub spline left slivers
    gap = [{"name": f"gap{i}", "brush": "cylinder", "from": u, "to": v, "radius": .032, "round": 1, "color": DARK, "blend": 0} for i, (u, v) in enumerate(zip(pts, pts[1:]))]
    head = [zc("spindle", .50, .62, .12, HULL_D, round=.1),
            grp("ball", [{"name": "ball", "brush": "sphere", "at": [0, 0, C], "size": [2*R]*3, "color": HULL, "blend": 0},
                         cut("rear", [0, 0, C-.55], [1, 1, .6], HULL),
                         grp("gaps", [grp("gap_one", gap, repeat=rad(3, 0, "z"))], mode="sub", blend=.008),
                         zc("waist", C-.06, C-.035, .5, DARK, mode="seam", blend=.014)])]
    picks = []
    for i, (pol, off) in enumerate(((22, 62), (42, 40), (42, 85), (64, 28), (64, 60), (64, 92), (88, 40), (88, 75), (110, 55), (110, 95))):
        cone = {"name": "cone", "brush": "lathe", "at": [0, R+.012, 0], "profile": [[.042, -.045], [.038, -.01], [.026, .01], [.02, .025], [.007, .072], [0, .085]], "color": STEEL, "blend": 0}
        picks.append({"name": f"pick{i}", "at": [0, 0, C], "rotate": [0, 0, spiral(pol)+off], "blend": 0, "children": [grp("lat", [cone], rotate=[90-pol, 0, 0])]})
    ring3 = grp("picks", [grp("third", picks, repeat=rad(3, 0, "z"))])
    nose = zl("centre", [[.06, C+R-.05], [.05, C+R+.02], [0, C+R+.11]], STEEL)
    return ("Cutter head on the standard tool disc (back z=0). A one-piece drum motor as on the auger; a ball head split by three spiral gaps "
            "into lobes, each set with conical picks, on a short spindle.",
            layers([disc], [grp("cutter", head)], [heads, *bolts, ring3, nose], hose))


# ---- core drill ----
def drill_core_barrel():
    prof = [(.07, -.19), (.50, -.19), (.58, -.12), (.58, .17), (.52, .23), (.07, .23)]
    housing = [zc("neck", .03, .09, .13, HULL_L, blend=.015),
               prism("block", prof, .44, HULL, blend=.015),
               cut("edge_x", [.22, .02, .58], [.09, .8, .09], HULL, rotate=[0, 45, 0], mirror="x", blend=.015),
               box("side_box", [.235, .0, .30], [.06, .19, .24], HULL_L, round=.2, blend=.008, mirror="x"),
               box("roof", [0, .245, .25], [.24, .05, .28], HULL_L, round=.15, blend=.006),
               zc("boss", .56, .63, .17, HULL_L, round=.12, blend=.006),
               lines("side_line", face("side", .22, prof, margin=[.05, .045, .045, .045, .05, .06], open=[0], corner=.035, t=.03), d=.01),
               lines("roof_line", box("lid", [-.01, .28, .235], [.15, .08, .17], DARK, round=.25), d=.007),
               lines("belly_line", box("hatch", [0, -.2, .30], [.27, .1, .27], DARK, round=.2), d=.01)]
    disc, heads = tool_disc(*housing)
    stages = [zc("stage_a", .60, .84, .135, HULL_L, round=.05), zc("gland_a", .80, .87, .157, HULL, round=.12, blend=.003),
              zc("stage_b", .86, 1.06, .105, HULL_L, round=.05), zc("gland_b", 1.02, 1.085, .125, HULL, round=.12, blend=.003),
              zc("stage_c", 1.08, 1.27, .078, HULL_L, round=.05), zc("gland_c", 1.23, 1.29, .096, HULL, round=.12, blend=.003),
              zc("bore", 1.0, 1.5, .045, DARK, mode="sub", blend=.004)]
    bit = grp("bit", [zring("crown", 1.28, 1.37, .075, .045, STEEL),
                      grp("teeth", [box("tooth", [0, .06, 1.385], [.028, .03, .05], STEEL, round=.1)], repeat=rad(8, 0, "z"))])
    loops = [grp("loops", [cable("loop", [[.07, .25, .14], [.09, .34, .17], [.10, .37, .28], [.09, .33, .40], [.07, .25, .43]], .022)], mirror="x"),
             cable("belly", [[.24, -.06, .22], [.30, -.13, .24], [.27, -.24, .33], [.18, -.24, .42], [.12, -.165, .45]], .024)]
    glands = [grp("top_glands", [cyl("a", [.07, .28, .14], .034, .04, STEEL, round=.25), cyl("b", [.07, .28, .43], .034, .04, STEEL, round=.25)], mirror="x"),
              xc("side_gland", .27, -.06, .22, .036, .04, STEEL), cyl("belly_gland", [.12, -.19, .45], .035, .035, STEEL, round=.25)]
    bolts = [grp("face_bolts", [cyl("nut", [.14, .135, .585], .02, .025, STEEL, axis="z")], mirror="x"),
             grp("box_bolts", [xc("nut", .268, .06, .22, .016, .012, STEEL), xc("nut2", .268, -.06, .38, .016, .012, STEEL)], mirror="x")]
    return ("Telescoping core drill on the standard tool disc (back z=0). A cast block motor housing with side gear boxes and cable loops; "
            "a three-stage tapering barrel with a gland at each step, hollow, ending in a toothed core crown.",
            layers([disc], [grp("barrel", stages)], [heads, *bolts, *glands, bit], loops))


# ---- twin drums ----
def drum_cutter():
    Z, Y = .74, -.14
    plate = [(.13, -.12), (.74, -.27), (.88, -.18), (.88, -.05), (.60, .34), (.13, .34)]
    cheek = [prism("plate", plate, .085, HULL_L, x=.54),
             xc("boss", .545, Y, Z, .14, .11, HULL, blend=.015, round=.1),
             xc("pivot", .545, .20, .25, .09, .11, HULL, blend=.012, round=.1),
             lines("cheek_line", face("rim", .5825, plate, margin=[.05, .04, .04, .045, .045, .05], corner=.04, open=[5], t=.05), d=.01)]
    hood = [(.13, .14), (.66, .14), (.66, .24), (.56, .34), (.13, .34)]
    bridge = [prism("hood", hood, 1.04, HULL, blend=.012),
              box("coupler", [0, .06, .11], [.50, .40, .09], HULL, round=.15, blend=.02),
              zc("neck", .03, .09, .13, HULL_L, blend=.015),
              lines("hood_line", follow("lid", [(-.52, .34, .13), (.52, .34, .13), (.52, .34, .56), (-.52, .34, .56)], margin=[.05, .09, .065, .09], corner=.04, cut=[2], inside=(0, 0, .3), t=.03),
                    box("over", [.24, .30, .62], [.22, .2, .26], DARK, round=.2), d=.012),
              lines("nose_line", follow("strip", [(-.52, .34, .56), (.52, .34, .56), (.52, .24, .66), (-.52, .24, .66)], margin=[.025, .11, .025, .11], corner=.02, inside=(0, .2, .3), t=.02), d=.008)]
    disc, heads = tool_disc()

    def cone_(n, at, **k): return {"name": n, "brush": "lathe", "at": at, "profile": [[.036, -.045], [.03, -.01], [.018, .02], [0, .07]], "color": STEEL, "blend": 0, **k}
    drum = [xc("core", .245, Y, Z, .20, .40, HULL_D, round=.1),
            grp("end_rings", [xc("ring", .05, Y, Z, .23, .035, HULL, round=.25), xc("ring2", .44, Y, Z, .23, .035, HULL, round=.25)]),
            grp("rows_a", [grp("row", [cone_("pick", [.245, .235, 0])], repeat=lin(nx=3, sx=.135))], at=[0, Y, Z], repeat=rad(10, 0, "x")),
            grp("rows_b", [grp("turn", [grp("row", [cone_("pick", [.2475, .235, 0])], repeat=lin(nx=2, sx=.135))], rotate=[18, 0, 0])], at=[0, Y, Z], repeat=rad(10, 0, "x"))]
    drums = grp("drums", drum, mirror="x")
    pins = [xc("shaft", 0, Y, Z, .06, 1.24, STEEL),
            grp("caps", [xc("cap", .61, Y, Z, .10, .03, STEEL), xc("nut", .63, Y, Z, .045, .035, STEEL), xc("pcap", .605, .20, .25, .062, .025, STEEL)], mirror="x"),
            grp("hood_bolts", [cyl("nut", [.40, .345, .22], .022, .02, STEEL, round=.25), cyl("nut2", [.40, .345, .44], .022, .02, STEEL, round=.25)], mirror="x")]
    return ("Twin drum cutter on the standard tool disc (back z=0). A coupler plate and one-piece hood join two side cheeks; a through shaft "
            "carries two pick drums side by side, rows staggered; bolted bearing caps outside each cheek.",
            layers([disc, grp("cheeks", cheek, mirror="x"), grp("bridge", bridge)], [drums], [heads, *pins]))


# ---- rivet tool ----
def rivet_tool():
    prof = [(.07, -.08), (.37, -.08), (.41, -.04), (.41, .07), (.36, .115), (.12, .115), (.07, .07)]
    body = [zc("neck", .03, .08, .09, HULL_L, blend=.012),
            prism("shell", prof, .17, HULL, blend=.012),
            cut("edge", [.085, .115, .24], [.05, .05, .6], HULL, rotate=[0, 0, 45], mirror="x", blend=.012),
            box("rail", [0, .122, .24], [.07, .032, .22], HULL_L, round=.2, blend=.006),
            box("screen_frame", [.085, .025, .27], [.025, .085, .12], HULL_L, round=.2, blend=.005, mirror="x"),
            cut("screen_well", [.10, .025, .27], [.02, .055, .088], DARK, mirror="x", blend=.003),
            lines("rear_line", face("rear", .085, prof, margin=[.02, .02, .02, .022, .022, .022, .02], corner=.014, open=[0], t=.02), d=.005),
            zc("nose_a", .40, .47, .08, HULL_L, round=.15, blend=.004), zc("nose_b", .465, .53, .056, HULL_L, round=.15, blend=.004)]
    disc, heads = tool_disc(*body)
    nose = [zl("anvil", [[.035, .52], [.03, .56], [.02, .575], [.018, .62], [.012, .635]], STEEL), zc("eye", .62, .65, .007, DARK, mode="sub"),
            zring("knurl", .485, .505, .066, .05, STEEL)]
    grip = [rod("fore_grip", (.355, -.12), (.355, -.27), .034, RUBBER, round=.3),
            prism("pistol", [(.13, -.07), (.23, -.07), (.19, -.27), (.09, -.27)], .07, RUBBER, blend=0)]
    frame = [rod("grip_collar", (.355, -.07), (.355, -.125), .044, HULL_D), rod("grip_cap", (.355, -.265), (.355, -.295), .04, HULL_D),
             box("heel", [0, -.285, .14], [.085, .04, .12], HULL_D, round=.3),
             box("guard_low", [0, -.165, .25], [.025, .016, .10], HULL_D, round=.3), box("guard_front", [0, -.12, .295], [.025, .10, .016], HULL_D, round=.3)]
    trigger = [box("trigger", [0, -.11, .235], [.028, .08, .026], ACCENT, rotate=[12, 0, 0], round=.45)]
    lamp = [box("bar", [.09, .025, .252+.018*i], [.006, .036, .011], "#fff0c0", mirror="x") for i in range(3)]
    bolts = [grp("side_bolts", [xc("nut", .086, .03, .375, .016, .012, STEEL)], mirror="x")]
    return ("Powered rivet tool on the standard tool disc (back z=0). Cast housing with a top rail, a lit status screen each side and a stepped nose "
            "with a setting anvil; rubber fore grip and pistol grip with guard and trigger.",
            layers([disc], [grp("furniture", frame)], [heads, *nose, *bolts], grip, trigger) + [L_("Light", lamp)])


def L_(n, s): return {"name": n, "roughness": .4, "metallic": 0, "shapes": s}


# ---- shears ----
def shear_jaws():
    P1, P2 = (.66, .11), (.66, -.14)        # jaw pivots (z, y)
    base = [zc("neck", .03, .11, .15, HULL_L, blend=.015), zc("slew", .10, .18, .23, HULL_L, round=.2, blend=.006),
            zc("slew_top", .185, .24, .205, HULL, round=.15, blend=.003)]
    bp = [(.22, -.21), (.50, -.21), (.60, -.10), (.60, .08), (.44, .21), (.22, .21)]
    block = [prism("block", bp, .36, HULL, blend=.012),
             cut("edge_y", [.18, .21, .4], [.07, .07, .8], HULL, rotate=[0, 0, 45], mirror="x", blend=.012),
             box("top_cap", [0, .22, .31], [.22, .08, .17], HULL_L, round=.2, blend=.02)]
    cp = [(.40, -.22), (.68, -.24), (.78, -.14), (.78, .13), (.66, .23), (.40, .16)]
    cheeks = grp("cheeks", [box("cheek", [.14, -.005, .59], [.075, .44, .38], HULL_L, round=.12), cut("nose", [.14, .24, .78], [.2, .17, .17], HULL_L, rotate=[45, 0, 0])], mirror="x")
    disc, heads = tool_disc(*base)

    from panel_lines import inset
    W = .17

    def taper_cuts():       # both side faces close in toward the tip: half width .085 at z .9, .045 at 1.42
        t = math.atan(.04/.52); nx, nz = math.cos(t), math.sin(t)
        return cut("side_taper", [.065+.1*nx, 0, 1.16+.1*nz], [.2, 1.2, .9], HULL_L, rotate=[0, -math.degrees(t), 0], mirror="x", blend=.006)

    def pocket(n, *polys):  # a sunk side panel each face: the jaw's own outline moved in
        return grp(n, [prism(f"p{i}", inset(q, [m]*len(q) if not isinstance(m, list) else m), .2, HULL_D, x=.145) for i, (q, m) in enumerate(polys)],
                   mode="sub", mirror="x", blend=.008)

    def chamfer(n, a, b, c=HULL_L):  # 45 degrees off both corners of the back edge a -> b
        l = math.dist(a, b)
        return grp(n, [box("bevel", [W/2, 0, 0], [.05, .05, l+.02], c, rotate=[0, 0, 45], mirror="x")],
                   at=[0, (a[1]+b[1])/2, (a[0]+b[0])/2], rotate=[ang(a, b), 0, 0], mode="sub", blend=.004)

    up_shank = [(.57, .05), (1.02, .09), (1.02, .26), (.60, .24), (.55, .17)]
    up_hook = [(.98, .09), (1.28, -.02), (1.18, .20), (.98, .26)]
    up_tip = [(1.28, -.02), (1.42, -.17), (1.36, .02), (1.18, .20)]
    upper = grp("upper_jaw", [prism("shank", up_shank, W, HULL_L), prism("hook", up_hook, W, HULL_L, blend=.008), prism("tip", up_tip, W, HULL_L, blend=.006),
                              chamfer("back_b", (.98, .26), (1.18, .20)), chamfer("back_c", (1.18, .20), (1.36, .02)),
                              taper_cuts(),
                              pocket("side_pocket", ([(.78, .125), (1.01, .13), (1.01, .215), (.78, .207)], 0), ([(.99, .13), (1.23, .04), (1.165, .165), (.99, .217)], 0))])
    lp = [(.57, -.24), (1.30, -.31), (1.34, -.25), (.95, -.158), (.57, -.07)]
    lower = grp("lower_jaw", [prism("jaw", lp, W, HULL_L), chamfer("belly", (.57, -.24), (1.30, -.31)), taper_cuts(),
                              pocket("side_pocket", ([(.76, -.228), (1.25, -.275), (.95, -.192), (.76, -.15)], 0))])

    # bolted cutter strips along the biting edges, their teeth pointing across the gap
    def strip(n, a, b, w, up):  # a -> b is the jaw's edge (z, y); up = +1: the strip's teeth point up
        l = math.dist(a, b); d = ang(a, b)
        kids = [box("strip", [0, -up*.014, 0], [w, .046, l], FRAME, round=.08),
                grp("teeth", [box("tooth", [0, up*.01, 0], [w-.03, .036, .036], FRAME, rotate=[45, 0, 0])], repeat=lin(nz=int(l/.085), sz=.075))]
        kids.append(grp("bolts", [xc("nut", w/2, -up*.016, 0, .012, .016, STEEL)], mirror="x", repeat=lin(nz=max(2, int(l/.12)), sz=.11)))
        at = [0, (a[1]+b[1])/2, (a[0]+b[0])/2]
        return grp(n, kids, at=at, rotate=[d, 0, 0])
    strips = [strip("cut_low", (.80, -.122), (1.27, -.233), .13, 1), strip("cut_up", (.76, .067), (1.00, .088), .165, -1)]
    hubs = grp("discs", [xc("disc_up", .205, P1[1], P1[0], .12, .07, HULL, round=.15), xc("disc_low", .205, P2[1], P2[0], .12, .07, HULL, round=.15),
                         xc("ring_up", .245, P1[1], P1[0], .075, .03, HULL_L, round=.15), xc("ring_low", .245, P2[1], P2[0], .075, .03, HULL_L, round=.15)], mirror="x")
    f, s = ram("ram", (.32, .32), (.76, .28), .05)
    lugs = [box("lug", [.05, .285, .32], [.03, .10, .11], HULL, round=.3, mirror="x"),
            box("jaw_lug", [.05, .255, .75], [.03, .09, .09], HULL_L, round=.3, mirror="x")]
    hose = grp("hoses", [cable("hose", [[.10, .25, .28], [.17, .34, .30], [.22, .28, .40], [.24, .15, .43], [.215, .02, .42], [.17, -.02, .43]], .026),
                         ], mirror="x")
    glands = [grp("glands", [xc("g", .185, -.02, .43, .04, .03, STEEL), cyl("h", [.095, .25, .28], .04, .04, STEEL, round=.25)], mirror="x"),
              grp("pins", [xc("pa", .255, P1[1], P1[0], .033, .045, STEEL), xc("pb", .255, P2[1], P2[0], .033, .045, STEEL)], mirror="x")]
    return ("Hydraulic shears on the standard tool disc (back z=0). A rotary base carries a block with two cheek plates; tapered, pocketed hooked upper and "
            "lower jaws with bolted toothed cutter strips on two big pivot discs, a ram over the top and a hose down each side.",
            layers([disc, grp("body", block), cheeks, upper, lower, hubs], [grp("ram", [f, *lugs]), *strips], [heads, *s, *glands], [hose]))


# ---- suction foot ----
def suction_lifter():
    P = .24
    top = [zc("neck", .03, .09, .12, HULL_L, blend=.015), box("base", [0, 0, .105], [.26, .24, .07], HULL, round=.2, blend=.015),
           grp("ears", [prism("ear", [(.09, -.10), (P, -.075), (P+.07, 0), (P, .075), (.09, .10)], .05, HULL, x=.095)], mirror="x", blend=.02)]
    disc, heads = tool_disc(*top)
    low = [xc("tongue", 0, 0, P, .085, .135, HULL_L, round=.15),
           box("tongue_web", [0, 0, P+.09], [.135, .15, .13], HULL_L, round=.2, blend=.02),
           zc("hub_neck", P+.12, .43, .09, HULL_L, round=.1, blend=.025),
           zc("hub", .40, .50, .17, HULL, round=.12, blend=.02), zc("hub_cap", .49, .53, .115, HULL_L, round=.2, blend=.004),
           zc("groove", .445, .46, .4, DARK, mode="seam", blend=.01)]
    zr = .47
    leg = [prism("arm", [(.42, .10), (.47, .10), (.62, .34), (.62, .42), (.54, .42), (.42, .18)], .085, HULL_L),
           zc("seat", .58, .66, .075, HULL_L, round=.2, blend=.02)]
    for sh in leg: sh.setdefault("blend", .02)
    leg[1]["at"][1] = .38
    cup = [zc("plate", .65, .70, .145, HULL, round=.25), zc("cap", .63, .66, .09, HULL, round=.2, blend=.01)]
    lip = [zl("lip", [[.128, .69], [.132, .72], [.155, .765], [.16, .785]], RUBBER), zc("hollow", .73, .83, .128, DARK, mode="sub", blend=.008)]
    for sh in cup: sh["at"][1] = .38
    for sh in lip: sh["at"][1] = .38
    cups = fan("cups", 4, [grp("cup", cup)], 45)
    lips = fan("lips", 4, [grp("lip", lip)], 45)
    legs = fan("legs", 4, [grp("leg", leg)], 45)
    pins = [xc("pin", 0, 0, P, .036, .30, STEEL), grp("caps", [xc("cap", .132, 0, P, .055, .025, STEEL)], mirror="x"),
            fan("leg_bolts", 4, [zc("nut", .66, .685, .022, STEEL)], 45)]
    pins[-1]["children"][0]["children"][0]["at"][1] = .38
    hose = fan("vacuum", 4, [cable("hose", [[0, .07, .50], [0, .12, .60], [0, .24, .63], [0, .30, .66]], .018)], 45)
    return ("Suction foot on the standard tool disc (back z=0). A clevis knuckle and pin carry a cast hub with four forged arms, each to a bolted "
            "suction cup with a rubber lip, and a vacuum hose to every cup.",
            layers([disc, grp("swivel", low), legs, cups], [], [heads, *pins], [lips, hose]))


# ---- torch ----
def torch_plasma():
    prof = [(.19, -.075), (.40, -.075), (.47, -.04), (.47, .055), (.41, .10), (.24, .10), (.19, .06)]
    body = [zc("neck", .03, .08, .09, HULL_L, blend=.012), zc("handle", .07, .21, .062, HULL_D, round=.1, blend=.01),
            zc("handle_collar", .075, .10, .08, HULL_L, round=.2, blend=.003),
            prism("head", prof, .13, HULL, blend=.01),
            cut("edge", [.065, .10, .33], [.04, .04, .6], HULL, rotate=[0, 0, 45], mirror="x", blend=.008),
            box("strap", [0, .105, .32], [.08, .028, .14], HULL_L, round=.2, blend=.004),
            lines("side_line", face("side", .065, prof, margin=[.022, .022, .022, .022, .022, .022, .022], corner=.016, cut=[3], tabs=[(0, .5, .08, .016)], t=.02), d=.005),
            zc("chin", .46, .53, .056, HULL_L, round=.12, blend=.004)]
    disc, heads = tool_disc(*body)
    nozzle = [zring("ribs", .52, .545, .056, .03, STEEL), zc("stem", .50, .60, .038, STEEL),
              zl("copper", [[.06, .57], [.062, .63], [.05, .645]], COPPER), zl("tip", [[.048, .64], [.042, .70], [.022, .745]], COPPER),
              zc("orifice", .715, .80, .011, DARK, mode="sub")]
    glow = [zc("arc", .70, .752, .008, "#bfe3f2", round=.5)]
    sensor = [rod("probe", (.20, .12), (.40, .12), .019, RUBBER, x=0, round=.5)]
    probe_feet = [box("clip", [0, .11, .235], [.05, .035, .03], HULL_D, round=.3)]
    hose = [cable("lead", [[0, -.02, .09], [0, -.13, .11], [0, -.17, .24], [0, -.15, .38], [0, -.075, .43]], .022, COPPER)]
    glands = [cyl("gland_a", [0, -.085, .43], .033, .04, STEEL, round=.25), rod("gland_b", (.085, -.04), (.10, -.085), .033, STEEL)]
    bolts = [grp("side_bolts", [xc("nut", .066, .045, .26, .014, .012, STEEL), xc("nut2", .066, -.02, .41, .014, .012, STEEL)], mirror="x"),
             xc("knob", .075, .0, .34, .03, .03, DARK)]
    return ("Plasma torch head on the standard tool disc (back z=0). A collared grip tube carries an angular one-piece head with a top strap and "
            "probe; ribbed neck, copper nozzle and tip, and a supply lead looping underneath from gland to gland.",
            layers([disc], [grp("probe", sensor+probe_feet)], [heads, *nozzle, *glands, *bolts], hose) + [L_("Light", glow)])


if __name__ == "__main__":
    types = {f.__name__: f for f in (cable_drum, drill_auger, drill_core_barrel, drill_roadheader, drum_cutter, rivet_tool, shear_jaws, suction_lifter, torch_plasma)}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, lay = types[t]()
        json.dump({"about": about, "layers": lay}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
