"""Batch 29, scifi_kitbash tools. Usage: python tools/designs/sk_29.py [type ...]  (writes the next candidate of each).

Every tool starts with tool_disc() (the TOOL STANDARD face on z = 0) and reaches out along +z. Side profiles are drawn in (z, y)
and pivot about x."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, rad, horn, L
from scifi_kit import *
from sk_02 import zc, zring, zl, bend, torus

DIR = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/tools"


def tool_disc(*fused, extra=()):
    """(tool casting, steel bolt heads). The standard face: dia .36 x .04, flat on z = 0, 8 holes dia .03 on a .29 circle, first at
    the top. `fused` is cast in one piece with the disc (keep its blends clear of z = 0); `extra` follows the holes."""
    disc = grp("casting", [zc("disc", 0, .04, .18, HULL_L, round=.04), *fused,
                           grp("holes", [zc("hole", -.02, .06, .015, DARK)], mode="sub", repeat=rad(8, .145, "z")), *extra])
    heads = grp("disc_bolts", [zc("head", .022, .056, .019, STEEL, round=.2)], repeat=rad(8, .145, "z"))
    return disc, heads


def xc(n, x, y, z, r, w, c, **k):
    """Pin, hub or drum along x."""
    return cyl(n, [x, y, z], r, w, c, axis="x", round=k.pop("round", .2), **k)


def rod(n, a, b, r, c, x=0, round=.15, blend=0):
    """Cylinder between two (z, y) points in the plane x."""
    return {"name": n, "brush": "cylinder", "from": [x, a[1], a[0]], "to": [x, b[1], b[0]], "radius": r, "color": c, "blend": blend, "round": round}


def ang(a, b):
    """rotate-x angle that turns +z onto the direction a -> b, both (z, y)."""
    return -math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))


def bar(n, a, b, w, t, c, x=0, over=0, **k):
    """Flat bar w (x) by t between two (z, y) points, `over` longer at each end."""
    l = math.hypot(b[0]-a[0], b[1]-a[1]) + 2*over
    return box(n, [x, (a[1]+b[1])/2, (a[0]+b[0])/2], [w, t, l], c, rotate=[ang(a, b), 0, 0], round=k.pop("round", .25), **k)


def taper(n, a, b, w, t, cone, c, x=0, **k):
    """Bar from a to b (z, y) that narrows toward b."""
    l = math.hypot(b[0]-a[0], b[1]-a[1])
    return box(n, [x, (a[1]+b[1])/2, (a[0]+b[0])/2], [w, l, t], c, cone=cone, rotate=[ang(a, b)+90, 0, 0], round=k.pop("round", .3), **k)


def mix(a, b, f): return (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)


def ram(n, a, b, r, x=0):
    """Hydraulic cylinder from eye a to eye b: (one-piece barrel, steel parts)."""
    f = grp(n+"_body", [rod("barrel", a, mix(a, b, .58), r, HULL_D, x), rod("gland", mix(a, b, .54), mix(a, b, .63), r*1.25, HULL_D, x, blend=r*.25),
                        xc("eye", x, a[1], a[0], r*1.25, 2.3*r, HULL_D, blend=r*.3)])
    s = [rod(n+"_rod", mix(a, b, .5), b, r*.55, STEEL, x), xc(n+"_rod_eye", x, b[1], b[0], r*1.05, 1.9*r, STEEL),
         xc(n+"_pin_a", x, a[1], a[0], r*.55, 3.4*r, STEEL), xc(n+"_pin_b", x, b[1], b[0], r*.55, 3.2*r, STEEL)]
    return f, s


CRISP = {"neck", "slew", "collar", "eye", "probe_ring", "boss", "lower_boss", "boss_a", "boss_b", "blade", "adapter", "lip"}


def firm(sh):
    """FORM RULES 2: fillets stay small, machined shoulders, hub faces and cutting edges stay crisp."""
    if sh.get("mode") == "seam": return sh
    sh, crisp = dict(sh), sh.get("name") in CRISP
    if sh.get("blend"): sh["blend"] = round(min(sh["blend"]*.5, .004 if crisp else .022), 4)
    if sh.get("round"): sh["round"] = round(sh["round"]*(.3 if crisp else .55), 3)
    if "children" in sh: sh["children"] = [firm(c) for c in sh["children"]]
    return sh


def layers(hull, frame=(), metal=(), rubber=(), accent=()):
    return [L(n, [firm(x) for x in s], r, m) for n, s, r, m in (("Hull", hull, .45, .7), ("Frame", frame, .55, .7), ("Metal", metal, .35, 1),
                                                   ("Rubber", rubber, .9, 0), ("Accent", accent, .55, .2)) if s]


# ---- breaker ----
def breaker_hammer():
    # one forging: wide rear cap, waisted barrel, wide lower head, nose bush and accumulator boss
    body = [zc("neck", .03, .09, .12, HULL_L, blend=.02),
            box("cap", [0, 0, .15], [.38, .44, .17], HULL_L, round=.18, blend=.02),
            box("waist", [0, 0, .45], [.26, .30, .46], HULL, round=.3, blend=.05),
            box("head", [0, 0, .73], [.36, .40, .19], HULL_L, round=.18, blend=.05),
            cyl("acc_seat", [.14, 0, .43], .10, .07, HULL, axis="x", round=.1, blend=.03),
            box("boss_rear", [0, .21, .19], [.20, .07, .11], HULL, round=.3, blend=.03),
            box("boss_front", [0, .19, .70], [.19, .08, .10], HULL, round=.3, blend=.03),
            zc("bush", .80, .94, .095, HULL_L, round=.15, blend=.025),
            zc("bush_bore", .9, .98, .062, DARK, mode="sub", blend=.008)]
    disc, heads = tool_disc(*body)
    acc = grp("accumulator", [cyl("can", [.20, 0, .43], .115, .09, HULL_D, axis="x", round=.45),
                              cyl("lid", [.25, 0, .43], .06, .04, HULL_D, axis="x", round=.3, blend=.01)])
    chisel = grp("chisel", [zl("steel", [[.056, .91], [.056, 1.13], [.046, 1.18], [0, 1.30]], STEEL)])
    ties = [cyl("tie", [.158, .178, .50], .022, .66, STEEL, axis="z", mirror="xy"),
            cyl("nut_front", [.158, .178, .84], .036, .036, STEEL, axis="z", round=.15, mirror="xy"),
            cyl("nut_rear", [.158, .178, .25], .036, .036, STEEL, axis="z", round=.15, mirror="xy")]
    pin = [xc("retainer", 0, 0, .885, .024, .25, STEEL), xc("retainer_head", .13, 0, .885, .037, .025, STEEL),
           cyl("valve", [.28, 0, .43], .025, .04, STEEL, axis="x")]
    hose = grp("hoses", [grp("hose", [rod("up_a", (.19, .23), (.19, .29), .026, RUBBER),
                                      bend("bend_a", .06, .026, "x", [0, .29, .25], [-.05, 0, -.09], [.05, .09, 0], RUBBER),
                                      rod("run", (.25, .35), (.64, .35), .026, RUBBER),
                                      bend("bend_b", .06, .026, "x", [0, .29, .64], [-.05, 0, 0], [.05, .09, .09], RUBBER),
                                      rod("down_b", (.70, .29), (.70, .22), .026, RUBBER)], at=[.052, 0, 0])], mirror="x")
    nuts = [cyl("nut_a", [.052, .255, .19], .037, .04, STEEL, mirror="x", round=.25), cyl("nut_b", [.052, .24, .70], .037, .04, STEEL, mirror="x", round=.25)]
    return ("Hydraulic breaker on the standard tool disc (back z=0), reaching along +z. One forged housing with a wide rear cap, a waist and a "
            "wide lower head, held by four long tie bolts; a gas accumulator on one side, two hose loops, a tool bush with a retaining pin, a chisel.",
            layers([disc, acc], (), [heads, chisel, *ties, *pin, *nuts], [hose]))


# ---- buckets ----
def mouth_cut(a, b, c, blend=.012, w=2.0, h=1.0):
    """Cut everything above the (z, y) line a -> b (b further out in z)."""
    d = ang(a, b); l = math.hypot(b[0]-a[0], b[1]-a[1]); n = (-(b[1]-a[1])/l, (b[0]-a[0])/l)
    m = mix(a, b, .5)
    return box("mouth", [0, m[1]+n[1]*h/2, m[0]+n[0]*h/2], [w, h, 3], c, mode="sub", rotate=[d, 0, 0], blend=blend)


def bucket_digger():
    W, T, zc0, yc, R, lip = .84, .055, .58, -.42, .36, 1.18
    a, b = (.40, -.02), (1.16, -.60)
    floor = yc-R

    def solid(n, w, r, back, top, front, c, soft=1):
        return [xc(n+"_round", 0, yc, zc0, r, w, c, round=.05*soft), box(n+"_floor", [0, (floor+(R-r)+yc)/2, (zc0+front)/2], [w, yc-floor-(R-r)+.04, front-zc0], c, round=.04*soft),
                box(n+"_back", [0, (yc+top)/2, (back+1.0)/2], [w, top-yc, 1.0-back], c, round=.04*soft)]
    ears = [box("foot", [.17, -.045, .41], [.08, .06, .40], HULL, round=.3, blend=.03, mirror="x"),
            box("ear_a", [.17, -.01, .28], [.05, .09, .11], HULL, round=.2, blend=.025, mirror="x"),
            xc("boss_a", .17, .02, .28, .064, .055, HULL, blend=.015, mirror="x"),
            box("ear_b", [.17, -.01, .52], [.05, .09, .11], HULL, round=.2, blend=.025, mirror="x"),
            xc("boss_b", .17, .02, .52, .064, .055, HULL, blend=.015, mirror="x")]
    shell = grp("bucket_casting", [*solid("o", W, R, zc0-R, -.04, lip, HULL),
                                   grp("cavity", solid("i", W-2*T, R-T, zc0-R+T, -.04-T, lip+.2, HULL_D, 0), mode="sub", blend=.018),
                                   mouth_cut(a, b, HULL_L),
                                   bar("rim", (.45, -.09), (1.13, -.61), .068, .06, HULL_L, x=W/2-.028, blend=.015),
                                   bar("rim_l", (.45, -.09), (1.13, -.61), .068, .06, HULL_L, x=-(W/2-.028), blend=.015),
                                   *ears,
                                   box("blade", [0, floor+.03, lip-.02], [W+.02, .06, .15], HULL_L, round=.15, blend=.012),
                                   grp("adapters", [box("adapter", [0, floor+.035, lip+.04], [.095, .08, .11], HULL_L, round=.25)],
                                       repeat=lin(nx=5, sx=.185), blend=.015)])
    cheeks = grp("wear_plates", [box("plate", [W/2+.006, yc-.20, .86], [.035, .18, .46], HULL_D, round=.25)], mirror="x")
    skids = box("skid", [.24, floor-.006, .74], [.09, .035, .36], HULL_D, round=.3, mirror="x")
    teeth = grp("teeth", [box("tooth", [0, floor+.028, lip+.14], [.07, .17, .06], STEEL, cone=.75, rotate=[90, 0, 0], round=.06)], repeat=lin(nx=5, sx=.185))
    coupler = [zc("neck", .03, .17, .10, HULL_L, blend=.02),
               box("side", [.11, .005, .34], [.055, .12, .48], HULL_L, round=.3, blend=.02, mirror="x"),
               box("web", [0, .02, .25], [.20, .09, .24], HULL_L, round=.25, blend=.025),
               box("window", [.11, .0, .40], [.10, .045, .09], DARK, mode="sub", round=.5, blend=.01, mirror="x")]
    disc, heads = tool_disc(*coupler)
    pins = [xc("pin_a", 0, .02, .28, .032, .46, STEEL), xc("pin_b", 0, .02, .52, .032, .46, STEEL),
            grp("keepers", [xc("cap", .232, .02, .28, .046, .018, STEEL), xc("cap2", .232, .02, .52, .046, .018, STEEL)], mirror="x"),
            grp("cheek_bolts", [xc("nut", W/2+.026, yc-.20, .86, .022, .018, STEEL)], mirror="x", repeat=lin(nz=3, sz=.17))]
    return ("Digger bucket on the standard tool disc (back z=0). A two-pin coupler holds the bucket by two ear rows cast on its top; hollow "
            "one-piece shell with 5.5 cm walls, rim bars and a thick lip blade with five tooth adapters; bolted wear plates, skid strips, five teeth.",
            layers([disc, shell], [cheeks, skids], [heads, teeth, *pins]))


def bucket_clamshell():
    P, R, W, T, a = .62, .50, .66, .05, 17
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    w = lambda z, y: (P+z*ca-y*sa, z*sa+y*ca)          # half-frame (z from the pivot) -> world (z, y)
    half = grp("half", [xc("outer", 0, 0, 0, R, W, HULL, round=.06), xc("inner", 0, 0, 0, R-T, W-2*T, HULL_D, round=.08, mode="sub", blend=.012),
                        box("quarter", [0, R/2+.01, R/2], [1, R-.02, R], HULL_L, mode="intersect", blend=.012),
                        box("open_back", [0, R/2, 0], [W-2*T, R*.9, .24], HULL_D, mode="sub", round=.1, blend=.012),
                        xc("boss", W/2-.01, .05, .04, .085, .08, HULL_L, blend=.025, mirror="x"),
                        taper("rib_lip", (0, .02), (.45, .085), .055, .095, .45, HULL_L, x=W/2-.008, blend=.03, mirror="x"),
                        taper("rib_arc", (0, .02), (.30, .35), .055, .095, .45, HULL_L, x=W/2-.008, blend=.03, mirror="x"),
                        cyl("roll_side", [W/2-.022, .03, R/2], .037, R-.03, HULL_L, axis="z", round=.5, blend=.02, mirror="x"),
                        cyl("roll_lip", [0, .042, R-.04], .046, W+.03, HULL_L, axis="x", round=.35, blend=.02),
                        box("ear", [.05, R+.005, .14], [.035, .10, .11], HULL_L, round=.3, blend=.022, mirror="x")], at=[0, 0, P], rotate=[-a, 0, 0])
    teeth = grp("teeth_half", [grp("row", [box("tooth", [0, -.035, R-.05], [.065, .12, .05], STEEL, cone=.75, rotate=[180, 0, 0], round=.06)],
                                   repeat=lin(nx=4, sx=.17))], at=[0, 0, P], rotate=[-a, 0, 0])
    lug_p = w(.14, R+.035)
    f, s = ram("ram", (.27, .30), lug_p, .045)
    head = [zc("swivel", .03, .13, .11, HULL_L, blend=.02), zc("slew", .11, .17, .155, HULL_L, round=.25, blend=.015),
            box("block", [0, 0, .24], [.30, .32, .15], HULL, round=.25, blend=.035),
            box("crown", [0, .25, .25], [.17, .22, .09], HULL, round=.3, blend=.045, mirror="y"),
            bar("link", (.24, .0), (P, 0), .05, .14, HULL, x=W/2+.055, over=.065, blend=.012),
            bar("link_l", (.24, .0), (P, 0), .05, .14, HULL, x=-(W/2+.055), over=.065, blend=.012),
            box("yoke", [0, 0, .235], [W+.10, .11, .10], HULL, round=.25, blend=.035)]
    disc, heads = tool_disc(*head)
    pins = [xc("shaft", 0, 0, P, .040, W+.19, STEEL), grp("shaft_caps", [xc("cap", W/2+.09, 0, P, .062, .025, STEEL), xc("nut", W/2+.085, 0, .25, .038, .02, STEEL)], mirror="x")]
    return ("Clamshell bucket on the standard tool disc (back z=0). A one-piece swivel head with two side links down to one pivot shaft; two cast "
            "hollow quarter-round scoops with toothed lips swing on it, each driven by its own hydraulic cylinder from the head. Shown part open.",
            layers([disc, grp("halves", [half], mirror="y")], [grp("rams", [f], mirror="y")],
                   [heads, grp("teeth", [teeth], mirror="y"), grp("ram_rods", s, mirror="y"), *pins]))


# ---- grabs ----
def stem(hr, z1):
    """Cast neck and hub behind the fingers: swivel, ring, eight-sided hub of radius hr ending at z1."""
    return [zc("neck", .03, .13, .10, HULL_L, blend=.02), zc("slew", .11, .17, .14, HULL_L, round=.3, blend=.015),
            S("polygon", "hub", [0, 0, (.165+z1)/2], [2*hr, z1-.165, 2*hr], HULL, points=8, axis="z", round=.16, blend=.025)]


def fan(n, k, kids, turn=0, **kw):
    """k copies of `kids` about z (the kids are drawn at +y)."""
    return grp(n, [grp(n+"_one", kids, repeat=rad(k, 0, "z"), **kw)], rotate=[0, 0, turn], **kw)


def claw_heavy():
    pv, kn, tip = (.42, .23), (.70, .42), (1.08, .055)
    finger = [bar("upper", pv, kn, .13, .115, HULL_L, over=.02, round=.4),
              xc("root", 0, pv[1], pv[0], .068, .14, HULL_L, blend=.03),
              taper("lower", mix(kn, tip, -.04), tip, .125, .135, .6, HULL_L, blend=.035),
              xc("knee", 0, kn[1], kn[0], .08, .14, HULL_L, blend=.035),
              box("ram_lug", [0, .465, .65], [.055, .09, .10], HULL_L, round=.3, blend=.025),
              bar("pocket", mix(pv, kn, .25), mix(pv, kn, .75), .045, .05, HULL_D, x=.075, mode="sub", blend=.012, round=.5),
              bar("pocket_l", mix(pv, kn, .25), mix(pv, kn, .75), .045, .05, HULL_D, x=-.075, mode="sub", blend=.012, round=.5)]
    f, s = ram("ram", (.21, .29), (.65, .50), .034)
    ears = [box("ear", [.088, .20, .40], [.038, .13, .12], HULL, round=.35, mirror="x"),
            box("ram_ear", [.052, .235, .215], [.028, .11, .09], HULL, round=.35, mirror="x")]
    hub = [*stem(.21, .47), fan("ears", 4, ears, 45, blend=.025), zc("lower_boss", .45, .56, .095, HULL, round=.25, blend=.035),
           zc("eye", .55, .62, .05, HULL, round=.4, blend=.02), zc("groove", .275, .29, .5, DARK, mode="seam", blend=.008)]
    disc, heads = tool_disc(*hub)
    return ("Four-finger grab, closed, on the standard tool disc (back z=0). One cast hub with swivel neck and finger ears; four thick cast "
            "two-part fingers tapering to the tips on root pins, each pushed by its own cylinder to a lug at the knuckle.",
            layers([disc, fan("fingers", 4, finger, 45)], [fan("rams", 4, [f], 45)],
                   [heads, fan("pins", 4, [xc("a", 0, pv[1], pv[0], .03, .23, STEEL), xc("b", 0, kn[1], kn[0], .035, .17, STEEL), *s], 45)]))


def tine(n, zc0, yc, R, t_tip, t_root, a0, a1, width, c, soft=.018):
    """Soft tapering curved tine in the (z, y) plane, `width` thick in x (angle 0 = +z, 90 = +y): a disc less an off-centre disc,
    clipped to a0..a1, every edge rounded."""
    u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    d = [q-p for p, q in zip(u(a0), u(a1))]; m = (t_tip-t_root)/(d[0]**2+d[1]**2); o = [m*x for x in d]
    r = R-(t_tip+o[0]*u(a0)[0]+o[1]*u(a0)[1])
    half = lambda nm, a: grp(nm, [box("half", [0, 2*R, 0], [4*R, 4*R, width+1], c)], rotate=[0, 0, a], mode="intersect", blend=soft)
    return grp(n, [grp("arc", [cyl("outer", [0, 0, 0], R, width, c, axis="z", round=.35), cyl("inner", [o[0], o[1], 0], r, width+1, c, axis="z", mode="sub", blend=soft),
                               half("from", a0), half("to", a1-180)], at=[zc0, yc, 0])], rotate=[0, -90, 0])


def claw_orange_peel():
    n, pv, op = 5, (.42, .19), 7
    ca, sa = math.cos(math.radians(op)), math.sin(math.radians(op))
    turn = lambda z, y: (pv[0]+(z-pv[0])*ca-(y-pv[1])*sa, pv[1]+(z-pv[0])*sa+(y-pv[1])*ca)   # about the root pin, opening
    wedge = lambda nm, a: grp(nm, [box("half", [0, 1.5, .9], [3, 3, 1.4], HULL_L)], rotate=[0, 0, a], mode="intersect", blend=.008)
    def shell(c, out, z0, z1):
        return [zl("out", out, c), zl("in", [[.13, .37], [.29, .52], [.40, .72], [.38, .88], [.27, 1.01], [.11, 1.10], [0, 1.14]], DARK if c == STEEL else HULL_D, mode="sub"),
                wedge("side_a", 58), wedge("side_b", -58),
                box("band", [0, 0, (z0+z1)/2], [2, 2, z1-z0], c, mode="intersect")]
    out = [[.20, .40], [.36, .52], [.47, .72], [.45, .88], [.34, 1.02], [.18, 1.13], [0, 1.23]]
    hinge = lambda nm, kids: grp(nm, [grp("swing", kids, at=[0, -pv[1], -pv[0]])], at=[0, pv[1], pv[0]], rotate=[-op, 0, 0])
    lug = (.65, .485)
    peel = [hinge("peel", shell(HULL_L, out, .38, 1.07)),
            xc("root", 0, pv[1], pv[0], .065, .15, HULL_L, blend=.03),
            box("ram_lug", [0, turn(*lug)[1]-.02, turn(*lug)[0]], [.055, .09, .10], HULL_L, round=.3, blend=.025)]
    point = hinge("point", shell(STEEL, out, 1.065, 1.30))
    f, s = ram("ram", (.23, .30), turn(*lug), .034)
    ears = [box("ear", [.09, .17, .41], [.03, .11, .12], HULL, round=.35, mirror="x"),
            box("ram_ear", [.05, .245, .235], [.027, .11, .09], HULL, round=.35, mirror="x")]
    hub = [*stem(.21, .49), fan("ears", n, ears, blend=.022), zc("boss", .47, .60, .08, HULL, round=.3, blend=.035),
           zc("groove", .275, .29, .5, DARK, mode="seam", blend=.008)]
    disc, heads = tool_disc(*hub)
    return ("Orange-peel grab on the standard tool disc (back z=0). One cast hub with swivel neck; five curved shell tines on root pins, broad "
            "through the middle and drawn to hardened steel points, so they nearly close into a shell; each with its own hydraulic cylinder.",
            layers([disc, fan("tines", n, peel)], [fan("rams", n, [f])],
                   [heads, fan("points", n, [point]), fan("pins", n, [xc("a", 0, pv[1], pv[0], .027, .19, STEEL), *s])]))


def claw_three():
    n, pv, knee = 3, (.44, .16), (.70, .39)
    finger = [tine("finger", .74, .055, .355, .025, .09, 14, 168, .075, HULL_L, soft=.015),
              xc("root", 0, pv[1], pv[0], .05, .075, HULL_L, blend=.025),
              xc("knee", 0, knee[1], knee[0], .042, .075, HULL_L, blend=.025)]
    f, s = ram("ram", (.21, .23), knee, .034)
    ears = [box("ear", [.054, .145, .43], [.03, .10, .11], HULL, round=.35, mirror="x"),
            box("ram_ear", [.05, .19, .21], [.027, .11, .09], HULL, round=.35, mirror="x")]
    la, lb = (.56, .09), (.76, .36)
    link = [grp("link", [taper("shank", la, mix(la, lb, .55), .02, .045, .25, HULL_D), taper("shank_b", lb, mix(la, lb, .45), .02, .045, .25, HULL_D, blend=.008),
                         xc("eye_low", 0, la[1], la[0], .036, .03, HULL_D, blend=.016), xc("eye_high", 0, lb[1], lb[0], .036, .03, HULL_D, blend=.016)],
                at=[.052, 0, 0], mirror="x")]
    # pad on the inner face of the tip: the inner circle of tine() for these numbers
    u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    d = [q-p for p, q in zip(u(14), u(168))]; m = (.025-.09)/(d[0]**2+d[1]**2); o = [m*x for x in d]
    ri = .355-(.025+o[0]*u(14)[0]+o[1]*u(14)[1])
    on = lambda a: (.74+o[0]+(ri-.006)*u(a)[0], .055+o[1]+(ri-.006)*u(a)[1])
    pad = [bar("pad", on(17), on(34), .062, .024, RUBBER, round=.4)]
    collar = [zc("neck", .03, .12, .095, HULL_L, blend=.02), zc("collar", .11, .17, .15, HULL_L, round=.3, blend=.015),
              zc("drum", .165, .40, .115, HULL, round=.1, blend=.03), zc("lower", .39, .50, .14, HULL, round=.3, blend=.025),
              fan("ears", n, ears, blend=.022), zc("probe_tube", .48, .66, .056, HULL, round=.1, blend=.025),
              zc("probe_ring", .63, .70, .07, HULL, round=.3, blend=.012), zc("groove", .275, .29, .2, DARK, mode="seam", blend=.008)]
    disc, heads = tool_disc(*collar)
    point = grp("point", [zl("probe", [[.04, .68], [.035, .82], [.018, .86], [.012, .93], [0, .97]], STEEL)])
    return ("Three-finger claw on the standard tool disc (back z=0), a one-piece collar and drum with a centre probe. Three slim soft curved "
            "fingers on root pins with rubber grip pads, each with a cylinder to its knuckle and a twin forged link from the hub foot.",
            layers([disc, fan("fingers", n, finger)], [fan("rams", n, [f, *link])],
                   [heads, point, fan("pins", n, [xc("a", 0, pv[1], pv[0], .022, .15, STEEL), xc("b", 0, knee[1], knee[0], .02, .135, STEEL), xc("d", 0, lb[1], lb[0], .016, .15, STEEL),
                                                  xc("c", 0, .09, .56, .02, .13, STEEL), *s])], [fan("pads", n, pad)]))


# ---- clamp ----
def clamp_gripper():
    hz, hy, a = .36, .07, 14
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    w = lambda z, y: (hz+z*ca-y*sa, hy+z*sa+y*ca)
    # one casting: back plate, twin arm plates and the fixed lower jaw
    base = [box("backplate", [0, .0, .06], [.29, .24, .06], HULL, round=.3, blend=.015),
            bar("arm", (.06, .02), (hz, hy), .055, .115, HULL, x=.115, over=.035, blend=.03),
            bar("arm_l", (.06, .02), (hz, hy), .055, .115, HULL, x=-.115, over=.035, blend=.03),
            xc("hub", .115, hy, hz, .078, .06, HULL, blend=.02, mirror="x"),
            box("neck_low", [0, -.07, .24], [.19, .12, .34], HULL, round=.3, blend=.04),
            box("body", [0, -.105, .48], [.40, .095, .28], HULL, round=.2, blend=.035),
            box("tongue", [0, -.115, .66], [.36, .065, .18], HULL, round=.2, blend=.025),
            box("chin", [.22, -.11, .76], [.14, .2, .14], HULL, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.02),
            box("seat", [0, -.05, .60], [.33, .03, .23], HULL_D, mode="sub", round=.2, blend=.008)]
    disc, heads = tool_disc(*base)
    jaw = grp("upper_jaw", [box("plate", [0, -.005, .25], [.40, .075, .32], HULL_L, round=.2),
                            box("spine", [0, .035, .17], [.20, .075, .24], HULL_L, round=.4, blend=.04),
                            xc("knuckle", 0, 0, 0, .062, .165, HULL_L, blend=.035),
                            box("web", [0, 0, .06], [.165, .075, .14], HULL_L, round=.3, blend=.03),
                            box("corner", [.23, 0, .43], [.13, .2, .13], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.02),
                            box("ram_lug", [.045, .075, .20], [.025, .10, .09], HULL_L, round=.35, blend=.02, mirror="x")], at=[0, hy, hz], rotate=[-a, 0, 0])
    pads = [grp("pad_low", [box("pad", [0, -.052, .60], [.31, .03, .21], RUBBER, round=.2),
                            grp("ribs", [box("rib", [0, -.036, .60], [.31, .012, .024], RUBBER, round=.3)], repeat=lin(nz=4, sz=.05))]),
            grp("pad_up", [box("pad", [0, -.046, .29], [.31, .025, .21], RUBBER, round=.2),
                           grp("ribs", [box("rib", [0, -.061, .29], [.31, .012, .024], RUBBER, round=.3)], repeat=lin(nz=4, sz=.05))], at=[0, hy, hz], rotate=[-a, 0, 0])]
    f, s = ram("ram", (.11, .16), w(.20, .11), .033)
    ears = box("ram_foot", [.047, .125, .09], [.027, .11, .09], FRAME, round=.35, mirror="x")
    pins = [xc("hinge_pin", 0, hy, hz, .034, .30, STEEL), grp("caps", [xc("cap", .15, hy, hz, .05, .02, STEEL)], mirror="x"), *s]
    return ("Clamp gripper on the standard tool disc (back z=0). One casting of back plate, twin arm plates and flat lower jaw; a cast flat upper "
            "jaw swinging on the hinge pin, driven by a small cylinder; ribbed rubber pads on both.",
            layers([disc, jaw], [ears, f], [heads, *pins], pads))


# ---- magnet ----
def magnet_lift():
    S_, z0, z1 = .72, .74, .91
    # one casting: chamfered magnet body, raised deck and its stay lugs
    plate = [box("body", [0, 0, (z0+z1)/2], [S_, S_, z1-z0], HULL, round=.05),
             box("corner", [S_/2, S_/2, z0+.1], [.16, .16, .5], HULL, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=.045),
             box("edge_x", [S_/2, 0, z0], [.07, 1.2, .07], HULL, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.03),
             box("edge_y", [0, S_/2, z0], [1.2, .07, .07], HULL, mode="sub", rotate=[45, 0, 0], mirror="y", blend=.03),
             clip_plate("deck", .50, .50, .06, .12, HULL_L, at=(0, 0, z0-.045), blend=.035),
             zc("boss", z0-.12, z0-.01, .15, HULL_L, round=.3, blend=.045),
             fan("lugs", 4, [box("foot", [0, .265, z0-.04], [.085, .12, .08], HULL_L, round=.35),
                             box("lug", [.0, .265, z0-.055], [.065, .07, .09], HULL_L, round=.35, blend=.015)], 45, blend=.03),
             box("fin_y", [0, .272, z0-.018], [.022, .085, .05], HULL_L, round=.3, blend=.012, mirror="y", repeat=lin(nx=7, sx=.058)),
             box("fin_x", [.272, 0, z0-.018], [.085, .022, .05], HULL_L, round=.3, blend=.012, mirror="x", repeat=lin(ny=7, sy=.058))]
    face = [grp("pole_face", [clip_plate("pole", .59, .59, .045, .09, HULL_D, at=(0, 0, z1-.01)), zc("core", z1, z1+.055, .12, HULL_D, round=.15, blend=.008),
                              zring("ring_a", z1+.02, z1+.09, .185, .165, DARK, mode="sub"), zring("ring_b", z1+.02, z1+.09, .255, .235, DARK, mode="sub")])]
    hub = [zc("neck", .03, .16, .09, HULL_L, blend=.02), zc("slew", .14, .22, .135, HULL_L, round=.3, blend=.025),
           zc("post", .21, z0-.09, .085, HULL_L, round=.1, blend=.025),
           fan("ears", 4, [box("ear", [0, .125, .19], [.075, .09, .075], HULL_L, round=.4)], 45, blend=.02)]
    disc, heads = tool_disc(*hub)
    a, b = (.19, .14), (z0-.055, .265)
    stay = grp("stay", [rod("stay", a, b, .030, HULL_D), rod("sleeve", mix(a, b, .28), mix(a, b, .72), .045, HULL_D, blend=.012),
                        xc("eye_a", 0, a[1], a[0], .042, .05, HULL_D, blend=.012), xc("eye_b", 0, b[1], b[0], .046, .05, HULL_D, blend=.012)])
    cable = {"name": "cable", "points": [[0, y, z, .024] for y, z in ((.12, .18), (.24, .28), (.29, .45), (.25, .57), (.17, z0-.05))],
             "curvature": 1, "spline_behavior": "smooth", "color": RUBBER, "blend": 0}
    nuts = [rod("gland_a", (.17, .10), (.20, .15), .037, STEEL), cyl("gland_b", [0, .17, z0-.055], .037, .06, STEEL, axis="z", round=.3),
            grp("deck_bolts", [cyl("nut", [.18, 0, z0-.045], .024, .025, STEEL, axis="z", mirror="x"), cyl("nut2", [0, -.18, z0-.045], .024, .025, STEEL, axis="z")])]
    pins = fan("stay_pins", 4, [xc("a", 0, a[1], a[0], .02, .10, STEEL), xc("b", 0, b[1], b[0], .022, .10, STEEL)], 45)
    return ("Lifting magnet on the standard tool disc (back z=0). Cast swivel hub and post, four pinned stays to lugs on a thick soft-chamfered "
            "square magnet with cooling ribs round its raised back deck, a bolted pole face with ring grooves and a curved power cable.",
            layers([disc, grp("magnet", plate), *face], [fan("stays", 4, [stay], 45)], [heads, pins, *nuts, grp("pole_bolts", [cyl("bolt", [.215, .215, z1+.04], .03, .03, STEEL, axis="z", round=.15, mirror="xy")])], [cable]))


# ---- hopper ----
def hopper_scoop():
    W, T = .80, .045
    y0, y1 = -.42, .12
    a, b = (.52, y1), (.98, -.34)

    def duct(n, y, h, x, z, c, **k):
        return box(n, [0, y, .37], [x, h, z], c, cone=.30, rotate=[180, 0, 0], **k)
    # one welded pressing: scoop, rims, blade, funnel and its mouth frame
    shell = grp("hopper", [box("outer", [0, (y0+y1)/2, .60], [W, y1-y0, .80], HULL, round=.09),
                           box("chamfer", [0, y0, .20], [1.2, .20, .20], HULL, mode="sub", rotate=[45, 0, 0], blend=.04),
                           grp("cavity", [box("core", [0, (y0+y1)/2, .68], [W-2*T, y1-y0-2*T, .88], HULL_D, round=.08),
                                                  box("fold", [0, y0, .20], [1.2, .29, .29], HULL_D, mode="sub", rotate=[45, 0, 0])], mode="sub", blend=.018),
                           mouth_cut(a, b, HULL_L, blend=.015),
                           bar("rim", a, b, .065, .055, HULL_L, x=W/2-.028, over=.02, blend=.015), bar("rim_l", a, b, .065, .055, HULL_L, x=-(W/2-.028), over=.02, blend=.015),
                           *[g for i, (z, top) in enumerate(((.36, .03), (.51, .0), (.66, -.13))) for g in [box(f"press{i}", [W/2, (top-.34)/2, z], [.036, top+.34, .06], HULL_L, round=.9, blend=.016, mirror="x")]],
                           box("top_lip", [0, y1-.025, .515], [W+.015, .055, .065], HULL_L, round=.3, blend=.015),
                           box("blade", [0, y0+.027, .975], [W+.02, .055, .11], HULL_L, round=.15, blend=.012),
                           box("neck", [0, .14, .37], [.33, .09, .26], HULL, round=.2, blend=.045),
                           duct("flare", .28, .22, .46, .36, HULL, round=.1, blend=.03),
                           box("mouth_frame", [0, .42, .37], [.50, .08, .40], HULL_L, round=.2, blend=.018),
                           duct("bore", .29, .24, .38, .28, HULL_D, mode="sub", blend=.015), box("bore_low", [0, .10, .37], [.23, .22, .17], HULL_D, mode="sub", blend=.02),
                           box("bore_top", [0, .42, .37], [.40, .14, .30], HULL_D, mode="sub", round=.1, blend=.015)])
    mount = [zc("neck", .03, .13, .10, HULL_L, blend=.02), box("plate", [0, -.06, .15], [.44, .29, .07], HULL_L, round=.25, blend=.02),
             box("brace", [.17, -.06, .19], [.07, .22, .08], HULL_L, round=.3, blend=.02, mirror="x")]
    disc, heads = tool_disc(*mount)
    gate = [box("guide", [0, .15, .37], [.42, .045, .32], FRAME, round=.2),
            box("slot", [0, .15, .37], [.50, .022, .25], DARK, mode="sub")]
    slide = [box("blade", [.09, .15, .37], [.32, .016, .235], STEEL, round=.3), rod("stem", (.37, .15), (.37, .15), .001, STEEL)]
    slide = [slide[0], box("yoke", [.265, .15, .37], [.05, .03, .14], STEEL, round=.3)]
    handle = [cyl("grip", [.305, .15, .37], .024, .17, ACCENT, axis="z", round=.6)]
    pins = [grp("lip_bolts", [cyl("nut", [0, y0+.056, .99], .018, .02, STEEL)], repeat=lin(nx=6, sx=.13)),
            grp("mount_bolts", [cyl("nut", [.17, .045, .11], .022, .03, STEEL, axis="z"), cyl("nut2", [.17, -.165, .11], .022, .03, STEEL, axis="z")], mirror="x")]
    return ("Hopper scoop on the standard tool disc (back z=0). A braced back plate carries a one-piece welded hollow scoop with rounded folds, "
            "slanted mouth, rimmed cheeks and thick blade, three ribs pressed into each cheek, a flared feed funnel on top with a slide gate and handle at its neck.",
            layers([disc, shell], [grp("collar", gate)], [heads, *slide, *pins], (), handle))


if __name__ == "__main__":
    types = {f.__name__: f for f in (breaker_hammer, bucket_clamshell, bucket_digger, claw_heavy, claw_orange_peel, claw_three,
                                     clamp_gripper, magnet_lift, hopper_scoop)}
    for t in sys.argv[1:] or types:
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, lay = types[t]()
        json.dump({"about": about, "layers": lay}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
