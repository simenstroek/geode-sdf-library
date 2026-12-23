"""Batch 37, scifi_kitbash controls, real human scale. Usage: python tools/designs/sk_37.py [type ...]  (writes the next candidate).
Standing things: base on y = 0; wall things: flat back on z = 0. `face(a)` is a frame on a face tipped `a` degrees up from +z."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, ball, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/controls"
GREEN = "#3f9a5a"   # lamp-button green: the palette has none and the type asks for one


def rb(n, at, size, r, c, **k): return box(n, at, size, c, round=min(1, r/(min(size)/2)), **k)
def cut(n, at, size, c=HULL, **k): return box(n, at, size, c, mode="sub", **k)
def face(n, a, at, kids, **k): return grp(n, kids, at=at, rotate=[-a, 0, 0], **k)
def lines(n, kids, d=.006): return {"name": n, "at": [0, 0, 0], "mode": "seam", "chamfer": True, "blend": d, "color": DARK, "children": kids}
def panel(n, pts, inside, m, d=.006, **k): return lines(n, [follow(n+"_o", pts, m, inside=inside, t=k.pop("t", .05), c=DARK, **k)], d)
def quad(z, x0, x1, y0, y1): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]     # a face looking along z
def side(x, z0, z1, y0, y1): return [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]     # a face looking along x
def nut(n, at, r=.008, c=STEEL, **k): return cyl(n, at, r, r, c, axis="z", round=.3, **k)
def button(n, x, y, r, c, **k):
    """(collar, cap) on a face at z = 0."""
    return (cyl(n+"_collar", [x, y, .006], r*1.35, .014, FRAME, axis="z", round=.2, **k), cyl(n+"_cap", [x, y, .017], r, .02, c, axis="z", round=.45, **k))
def screen(w, h, b=.028, x=0, y=0):
    """(bezel, glass) on a face at z = 0: a raised moulded frame with plain dark glass set inside it."""
    ch = min(w, h)*.1
    bezel = grp("bezel", [rb("frame", [x, y, .009], [w, h, .028], .012, FRAME), cut("window", [x, y, .02], [w-2*b, h-2*b, .05], DARK, round=.08, blend=.004)])
    return bezel, box("glass", [x, y, .004], [w-2*b+.006, h-2*b+.006, .008], GLASS)


def console_desk():
    a_d, a_s = 69.7, 20.6      # elevation of the deck's and the screen face's normals
    ud, us = math.radians(a_d), math.radians(a_s)
    def half(n, a, p, c):      # removes what is beyond the plane through (y, z) = p
        u = math.radians(a)
        return face(n, a, [0, p[0]+.5*math.sin(u), p[1]+.5*math.cos(u)], [box("h", [0, 0, 0], [1.2, 1.4, 1.0], c)], mode="sub", blend=.008)
    tray = grp("tray", [box("t", [0, .105, 0], [.68, .21, .54], HULL, round=.08), half("deck", a_d, (.10, .27), HULL)])
    head = grp("head", [box("h", [0, .265, -.115], [.68, .53, .31], HULL, round=.08), half("front", a_s, (.20, .0), HULL),
                        half("crown", 90-22, (.53, -.19), HULL)], blend=.012)
    well = face("kbd_well", a_d, [0, .151, .132], [rb("w", [-.07, -.005, 0], [.40, .17, .016], .006, DARK)], mode="sub", blend=.003)
    back = [cut("service", [0, .22, -.27], [.46, .26, .03], HULL_D, round=.1, blend=.006),
            box("vent", [0, .17, -.262], [.30, .014, .05], DARK, mode="sub", repeat=lin(ny=4, sy=.035))]
    m = .035      # margin of the sunk side panel: its outline is the desk's profile moved in
    def inner(n, a, p): return half(n, a, (p[0]-m*math.sin(math.radians(a)), p[1]-m*math.cos(math.radians(a))), HULL_D)
    def nick(n, y, z, d): return box(n, [0, y, z], [1.2, d, d], HULL, mode="sub", rotate=[45, 0, 0])
    low = grp("low", [box("t", [0, (m+.21)/2, (-.27+m+.21)/2], [1.2, .21-m, .48-m], HULL_D), inner("deck", a_d, (.10, .27)), nick("toe", m, .21, .034)])
    up = grp("up", [box("h", [0, (m+.53-m)/2, (-.27+m+.04)/2], [1.2, .53-2*m, .31-m], HULL_D), inner("front", a_s, (.20, .0)), inner("crown", 90-22, (.53, -.19)),
                    nick("top", .53-m, -.27+m, .05)])
    sides = grp("side_panel", [grp("outline", [low, up, nick("heel", m, -.27+m, .05)]), box("depth", [.378, .3, 0], [.1, 1, 1], HULL, mode="intersect")],
                mode="sub", mirror="x", blend=.004)
    nose = panel("lip", quad(.27, -.34, .34, 0, .10), (0, .05, 0), .022, .005, corner=.012)
    body = grp("shell", [tray, head, well, *back, sides, nose])
    fs = [0, .365, -.062]
    bez, glass = screen(.44, .27, .034, x=-.065)
    scr = face("screen", a_s, fs, [bez])
    softs = [button(f"soft{i}", .235, .085-i*.057, .016, c) for i, c in enumerate((HULL_L, HULL_L, HULL_L, ACCENT))]
    fd = [0, .151, .132]
    keys = face("keys", a_d, fd, [grp("g", [rb("key", [0, 0, .004], [.035, .032, .022], .006, HULL_L)], at=[-.07, -.02, 0], repeat=lin(8, 3, 1, .047, .045, 0)),
                                   grp("fn", [rb("k", [0, 0, .004], [.05, .022, .022], .006, FRAME)], at=[-.07, .085, 0], repeat=lin(6, 1, 1, .062, 0, 0))])
    stop = button("stop", .235, .04, .033, RED); go = button("go", .235, -.045, .022, HULL_L)
    big = face("big", a_d, fd, [stop[0], go[0]]); caps = face("big_caps", a_d, fd, [stop[1], go[1]])
    hinges = [box("latch", [.2, .045, .272], [.09, .034, .016], FRAME, round=.3, mirror="x")]
    feet = [box("foot", [.27, .0, .2], [.09, .03, .09], RUBBER, round=.25, mirror="x"), box("foot_b", [.27, .0, -.2], [.09, .03, .09], RUBBER, round=.25, mirror="x")]
    return ("Bench-top control console, base on y=0. One cast shell: sloped key deck with a sunk keyboard, a leaning screen head with a moulded bezel "
            "around plain dark glass, soft keys, two palm buttons, latches on the lip, a vented service hollow at the back, rubber feet.",
            [L("Hull", [body], .55, .5), L("Frame", [scr, big, *hinges], .6, .5), L("Glass", [face("glass", a_s, fs, [glass])], .1),
             L("Metal", [face("soft_collars", a_s, fs, [s[0] for s in softs]), face("soft_caps", a_s, fs, [s[1] for s in softs[:3]]), keys,
                         face("big_caps_go", a_d, fd, [go[1]])], .4, .6),
             L("Accent", [face("soft_accent", a_s, fs, [softs[3][1]]), face("stop_cap", a_d, fd, [stop[1]])], .5), L("Rubber", feet, .9)])


def emergency_box():
    plate = grp("plate", [clip_plate("p", .34, .50, .034, .04, HULL_D),
                          grp("holes", [cyl("cb", [.135, .215, .036], .018, .016, DARK, axis="z", mirror="xy")], mode="sub")])
    hood = grp("hood", [box("body", [0, .015, .10], [.26, .39, .16], HULL, round=.12),
                        cut("brow", [0, .21, .18], [.4, .11, .11], HULL, rotate=[45, 0, 0], blend=.012),
                        cut("cheek", [.13, 0, .18], [.07, .6, .07], HULL, rotate=[0, 45, 0], mirror="x", blend=.012),
                        cut("bay", [0, -.135, .19], [.17, .14, .14], FRAME, round=.12, blend=.01),
                        grp("cheeks", [grp("c", [box("k", [.108, -.122, .168], [.034, .116, .064], HULL, round=.1),
                                                 box("chamfer", [.108, -.064, .20], [.1, .042, .042], HULL, mode="sub", rotate=[45, 0, 0]),
                                                 box("chamfer_low", [.108, -.18, .20], [.1, .042, .042], HULL, mode="sub", rotate=[45, 0, 0])])],
                            mirror="x", blend=.012),
                        lines("lid", [follow("l", quad(.18, -.095, .095, -.04, .122), .012, inside=(0, 0, 0), t=.05, c=DARK, corner=.025, cut=[2])], .006)], blend=.012)
    lip = box("drip_lip", [0, -.055, .178], [.21, .028, .034], HULL_L, round=.3, blend=.006)
    lock = [cyl("escutcheon", [0, -.135, .125], .056, .024, STEEL, axis="z", round=.15), cyl("boss", [0, -.135, .14], .034, .022, FRAME, axis="z", round=.2)]
    handle = [box("t_bar", [0, -.135, .165], [.105, .032, .032], ACCENT, round=.8, rotate=[0, 0, 28]), cyl("stem", [0, -.135, .152], .014, .03, ACCENT, axis="z")]
    lamp = [cyl("lamp_seat", [0, .215, .075], .036, .02, FRAME, round=.2), ball("lens", [0, .222, .075], [.05, .045, .05], RED)]
    bolts = [bolt("plate_bolts", [.135, .215, .026], .012, mirror="xy"), nut("hood_bolts", [.07, .095, .182], .009, mirror="x")]
    hinge = grp("hinge", [cyl("knuckle", [.06, .128, .182], .009, .036, STEEL, axis="x", mirror="x")])
    return ("Emergency release box, flat back on z=0. Clipped backing plate, a one-piece cast hood with a chamfered brow and a removable lid, "
            "a deep bay with a turn handle on a steel escutcheon between two low guard cheeks cast onto the hood, a red lamp on top.",
            [L("Hull", [plate, grp("hood_all", [hood, lip])], .55, .5), L("Frame", [lock[1]], .6, .5), L("Metal", [lock[0], *bolts, hinge], .4, .8),
             L("Accent", handle, .5), L("Glass", lamp[1:], .15), L("Rubber", lamp[:1], .8)])


def joystick():
    base = grp("base", [rb("box", [0, .032, 0], [.20, .064, .23], .012, HULL),
                        cut("front", [0, .064, .115], [.3, .03, .03], HULL, rotate=[45, 0, 0], blend=.004),
                        cyl("collar", [0, .066, -.02], .066, .014, HULL_L, round=.25, blend=.005),
                        cyl("socket", [0, .07, -.02], .05, .03, DARK, mode="sub"),
                        lines("split", [box("s", [0, -.02, 0], [.4, .08, .5], DARK)], .004),
                        panel("top", [(-.1, .064, .10), (.1, .064, .10), (.1, .064, .055), (-.1, .064, .055)], (0, 0, 0), .006, .003, corner=.008)])
    boot = [lathe("bellows", [0, .098, -.02], [[.056, -.034], [.043, -.024], [.052, -.012], [.036, -.002], [.042, .008], [.027, .018], [.031, .026], [.019, .036]], RUBBER)]
    def tilt(n, kids): return grp(n, kids, at=[0, .12, -.02], rotate=[8, 0, 0])
    stem = tilt("stem", [cyl("rod", [0, .015, 0], .012, .06, STEEL, round=.2), cyl("ferrule", [0, .032, 0], .022, .016, STEEL, round=.2)])
    grip = tilt("grip", [lathe("handle", [0, .10, 0], [[.014, -.065], [.023, -.052], [.018, -.025], [.0205, .01], [.019, .045], [.018, .065]], RUBBER),
                         ball("palm", [0, .09, .008], [.042, .085, .042], RUBBER, blend=.012),
                         box("shelf", [0, .046, .012], [.052, .014, .062], RUBBER, round=.7, blend=.012),
                         rb("head", [0, .178, .0], [.058, .072, .056], .019, RUBBER, blend=.016),
                         box("face_cut", [0, .215, .04], [.1, .05, .05], RUBBER, mode="sub", rotate=[45, 0, 0], blend=.005)])
    trig = tilt("trigger", [box("trig", [0, .135, -.033], [.018, .046, .022], RED, round=.6, rotate=[-12, 0, 0])])
    n = [0, .2035, .0165]      # middle of the slanted face of the head
    btn = tilt("buttons", [face("f", 45, n, [cyl("red", [-.013, .0, .003], .0095, .012, RED, axis="z", round=.3)])])
    btn2 = tilt("buttons2", [face("f", 45, n, [cyl("steel", [.014, .007, .003], .0075, .012, STEEL, axis="z", round=.3), box("sq", [.012, -.009, .002], [.016, .012, .01], STEEL, round=.3)])])
    hat = tilt("hat", [cyl("post", [0, .218, -.008], .006, .02, STEEL), cyl("cap", [0, .23, -.008], .011, .01, STEEL, round=.4)])
    keys = [box("key", [.05, .066, .078], [.026, .012, .022], HULL_L, round=.3, mirror="x"), box("key_mid", [0, .066, .078], [.034, .012, .022], FRAME, round=.3)]
    knob = [cyl("trim_wheel", [.102, .034, .05], .022, .012, ACCENT, axis="x", round=.25)]
    feet = [cyl("foot", [.075, .0, .09], .016, .014, RUBBER, mirror="xz", round=.3)]
    screws = [cyl("screw", [.078, .064, -.09], .008, .007, STEEL, mirror="x", round=.3), cyl("screw_f", [.078, .064, .03], .008, .007, STEEL, mirror="x", round=.3)]
    return ("Joystick, base on y=0. Cast base box with a parting line and trim wheel, pleated rubber boot, a one-piece moulded 40 mm grip with "
            "palm shelf, thumb buttons on a slanted head, hat switch and red trigger.",
            [L("Hull", [base], .55, .5), L("Rubber", [*boot, grip, *feet], .85), L("Metal", [stem, btn2, hat, *keys, *screws], .4, .8),
             L("Accent", [trig, btn, *knob], .5)])


def panel_instrument():
    plate = grp("plate", [clip_plate("p", .62, .52, .038, .035, HULL, bevel=.008),
                          panel("col", quad(.038, .075, .31, -.26, .26), (0, 0, 0), [.028, .028, .028, .012], .006, corner=.03, cut=[1],
                                tabs=[(3, .5, .12, .016)])])
    pad = grp("pad", [rb("p", [-.11, .0, .04], [.33, .45, .022], .008, HULL_L)])
    bez, glass = screen(.27, .215, .03, -.11, .085)
    ring = [nut("screw", [-.11+sx*.119, .085+sy*.092, .072], .0065) for sx in (-1, 1) for sy in (-1, 1)]
    keys = grp("keys", [rb("k", [0, 0, .056], [.038, .032, .02], .006, FRAME)], at=[-.135, -.075, 0], repeat=lin(4, 1, 1, .052, 0, 0))
    keys2 = grp("keys2", [rb("k", [0, 0, .056], [.055, .026, .02], .006, HULL_D)], at=[-.175, -.15, 0], repeat=lin(2, 2, 1, .066, .04, 0))
    guard = rb("guard_key", [-.025, -.15, .062], [.05, .07, .03], .01, RUBBER)
    tog = grp("toggles", [cyl("ferrule", [0, 0, .045], .02, .016, STEEL, axis="z", round=.2), S("cylinder", "lever", [0, .017, .07], [.016, .058, .016], STEEL, rotate=[55, 0, 0], round=.3),
                          ball("tip", [0, .034, .094], [.022]*3, STEEL)], at=[.19, .17, 0], repeat=lin(2, 1, 1, .075, 0, 0))
    slot = grp("slots", [rb("s", [0, 0, .042], [.052, .12, .016], .006, DARK)], at=[.19, .02, 0], repeat=lin(2, 1, 1, .075, 0, 0))
    rock = grp("rockers", [box("r", [0, 0, .056], [.036, .044, .018], HULL_L, round=.25)], at=[.19, .02, 0], repeat=lin(2, 2, 1, .075, .056, 0))
    dial = [cyl("dial_seat", [.19, -.14, .044], .062, .016, FRAME, axis="z", round=.2)]
    knob = [cyl("knob", [.19, -.14, .068], .040, .038, ACCENT, axis="z", round=.2), box("grip_bar", [.19, -.14, .092], [.02, .072, .022], ACCENT, round=.5, rotate=[0, 0, -25])]
    bolts = [bolt("corners", [.275, .225, .036], .014, mirror="xy")]
    return ("Instrument panel, flat back on z=0. Bevelled plate with a raised instrument pad: screen in a screwed bezel with plain dark glass and key pad; "
            "beside it a column of toggles, rockers in slots and a rotary selector.",
            [L("Hull", [plate, pad], .55, .5), L("Frame", [grp("bz", [bez], at=[0, 0, .048]), keys, keys2, slot, *dial], .6, .5), L("Glass", [grp("g", [glass], at=[0, 0, .048])], .1),
             L("Metal", [*ring, tog, rock, *bolts], .35, .85), L("Rubber", [guard], .85), L("Accent", knob, .5)])


def panel_switches():
    plate = grp("plate", [clip_plate("p", .30, .46, .034, .03, HULL, bevel=.007),
                          panel("line", quad(.034, -.01, .15, -.23, .23), (0, 0, 0), [.022, .022, .022, .0], .005, corner=.025, cut=[1], open=[3])])
    col = grp("column", [rb("c", [-.062, 0, .044], [.11, .36, .032], .012, FRAME),
                         cut("lamp_w", [-.062, .11, .064], [.076, .09, .03], DARK, round=.3),
                         cut("vent_w", [-.062, .008, .064], [.076, .07, .03], DARK, round=.1),
                         cut("rock_w", [-.062, -.105, .064], [.076, .10, .03], DARK, round=.1)])
    lamp = rb("lens", [-.062, .11, .052], [.066, .08, .034], .016, LIGHT)
    blades = grp("blades", [box("b", [0, 0, 0], [.08, .014, .012], HULL_D, rotate=[35, 0, 0])], at=[-.062, .008, .056], repeat=lin(ny=3, sy=.022))
    rocker = [rb("rocker", [-.062, -.105, .058], [.064, .088, .022], .008, HULL_L), cut("dish", [-.062, -.085, .078], [.09, .06, .02], HULL_L, rotate=[-9, 0, 0])]
    vent = grp("vent", [rb("frame", [.066, .12, .042], [.092, .11, .022], .008, FRAME), cut("hole", [.066, .12, .055], [.07, .088, .026], DARK),
                        grp("s", [box("slat", [0, 0, 0], [.074, .010, .016], STEEL, rotate=[35, 0, 0])], at=[.066, .12, .046], repeat=lin(ny=5, sy=.018))])
    g, r = button("green", .066, .0, .027, GREEN), button("red", .066, -.105, .027, RED)
    face_ = lambda n, k: grp(n, k, at=[0, 0, .032])
    scr = [nut("screw", [-.062, .166, .061], .007), nut("screw_b", [-.062, -.167, .061], .007)]
    bolts = [bolt("corners", [.122, .2, .032], .012, mirror="xy")]
    return ("Switch panel, flat back on z=0. Narrow bevelled plate: a raised switch block with lamp lens, louvre and dished rocker; "
            "a slatted vent and green and red push buttons in collars beside it.",
            [L("Hull", [plate], .55, .5), L("Frame", [col, vent, face_("collars", [g[0], r[0]])], .6, .5), L("Light", [lamp], .3),
             L("Metal", [blades, *rocker, *scr, *bolts], .4, .8), L("Accent", [face_("caps", [g[1], r[1]])], .4)])


def pedals_pair():
    x = .17; P = [0, .095, .0]      # hinge axis
    def pedal(n, kids): return grp(n, kids, at=P, rotate=[-22, 0, 0])
    foot = grp("foot", [clip_floor(.13, .30),
                        rb("cheek", [.042, .068, 0], [.022, .09, .085], .006, FRAME, mirror="x", blend=.008),
                        cyl("boss", [.047, .095, 0], .03, .02, FRAME, axis="x", mirror="x", round=.15, blend=.006),
                        ])
    leg = pedal("leg", [rb("arm", [0, .045, -.002], [.042, .11, .028], .008, FRAME), cyl("knuckle", [0, 0, 0], .025, .062, FRAME, axis="x", round=.12, blend=.008)])
    pad = pedal("pad", [rb("plate", [0, .14, .012], [.125, .19, .022], .009, HULL_L),
                        cut("corner", [.0625, .235, 0], [.045, .045, .2], HULL_L, rotate=[0, 0, 45], mirror="x"),
                        rb("toe_lip", [0, .045, .03], [.11, .02, .034], .007, HULL_L, blend=.008),
                        box("slot", [0, .15, .025], [.082, .013, .016], DARK, mode="sub", round=.5, blend=.002, repeat=lin(ny=4, sy=.03)),
                        ])
    pin = [cyl("pin", [0, .095, 0], .011, .128, STEEL, axis="x", round=.15), cyl("head", [.064, .095, 0], .019, .008, STEEL, axis="x", round=.3)]
    # spring from the deck to the back of the pad
    spr = [{"name": "core", "brush": "cylinder", "from": [0, .02, -.11], "to": [0, .188, -.037], "radius": .008, "color": STEEL, "blend": 0},
           grp("coils", [cyl("c", [0, 0, 0], .019, .007, STEEL, round=.5)], at=[0, .104, -.0735], rotate=[23.5, 0, 0])]
    spr[1]["children"][0]["repeat"] = lin(ny=8, sy=.0135)
    lug = cyl("lug", [0, .028, -.11], .02, .016, STEEL, round=.3)
    screws = [cyl("screw", [.044, .022, .125], .010, .01, STEEL, mirror="x", round=.3), cyl("screw_b", [.044, .022, -.125], .010, .01, STEEL, mirror="x", round=.3)]
    bar = [cyl("torque_tube", [0, .024, .085], .019, .30, STEEL, axis="x"), box("clamp", [x-.062, .022, .085], [.022, .042, .052], FRAME, round=.3, mirror="x")]
    grips = [box("tread", [0, .002, .115], [.11, .012, .04], RUBBER, round=.3), box("tread_b", [0, .002, -.115], [.11, .012, .04], RUBBER, round=.3)]
    at = lambda n, k: grp(n, [grp("one", k, at=[x, 0, 0])], mirror="x")
    return ("Rudder pedal pair, base on y=0. Each a clipped floor deck with cast cheeks, a pin through both, a leg carrying a slotted tread pad "
            "with a heel lip, a return spring behind; the decks are tied by a torque tube.",
            [L("Frame", [at("feet", [foot, leg]), bar[1]], .6, .5), L("Hull", [at("pads", [pad])], .5, .6),
             L("Metal", [at("steel", [*pin, *spr, lug, *screws]), bar[0]], .4, .85), L("Rubber", [at("treads", grips)], .9)])


def clip_floor(w, d):
    return grp("deck", [rb("p", [0, .014, 0], [w, .028, d], .006, HULL_D),
                        cut("corner", [w/2, .014, d/2], [.042, .1, .042], HULL_D, rotate=[0, 45, 0], mirror="xz")])


def seat_pilot():
    B = [0, .46, -.17]; tilt = 13      # back pivot and recline
    def back(n, kids, **k): return grp(n, kids, at=B, rotate=[-tilt, 0, 0], **k)
    def ch(n, at, size, rot, **k): return box(n, at, size, HULL, mode="sub", rotate=rot, blend=.003, **k)
    pan = grp("pan_shell", [box("floor", [0, .37, .03], [.54, .07, .47], HULL),
                            grp("wing", [box("w", [.24, .43, .02], [.06, .09, .45], HULL), ch("front", [.24, .475, .245], [.2, .09, .09], [45, 0, 0]),
                                         ch("edge", [.27, .475, 0], [.03, .03, .8], [0, 0, 45])], mirror="x"),
                            ch("nose", [0, .405, .265], [.7, .05, .05], [45, 0, 0]), ch("chin", [0, .335, .265], [.7, .075, .075], [45, 0, 0]),
                            ch("keel", [.27, .335, 0], [.06, .06, .8], [0, 0, 45], mirror="x")])
    shoulder = 23.2                # the side of the shell turns in above the shoulders
    n_ = (math.cos(math.radians(shoulder)), math.sin(math.radians(shoulder)))
    shell = back("back_shell", [
        box("spine", [0, .385, -.075], [.54, .91, .09], HULL),
        grp("wing", [box("w", [.24, .29, .0], [.06, .48, .14], HULL),
                     ch("top", [.24, .475+.2*.62, .015+.2*.785], [.2, .4, .6], [51.7, 0, 0]),
                     ch("low", [.24, .10-.2*.59, .015+.2*.81], [.2, .4, .6], [-54, 0, 0]),
                     ch("lip", [.27, .29, .07], [.04, .8, .04], [0, 45, 0])], mirror="x"),
        ch("shoulder", [.21+.2*n_[0], .70+.2*n_[1], -.03], [.4, .8, .6], [0, 0, shoulder], mirror="x"),
        ch("back_edge", [.27, .38, -.12], [.05, 1.2, .05], [0, 45, 0], mirror="x"),
        ch("crown", [0, .84, -.12], [.8, .055, .055], [45, 0, 0]),
        ch("hip", [.27, -.07, -.075], [.11, .11, .3], [0, 0, 45], mirror="x"),
        ch("slot", [.085, .59, -.02], [.064, .024, .09], [0, 0, 0], mirror="x"),      # blind: the straps end inside the shell
        grp("edge_shoulder", [ch("e", [0, 0, 0], [.05, .34, .05], [0, 45, 0])], at=[.21, .70, -.12], rotate=[0, 0, shoulder], mode="sub", mirror="x"),
        ch("edge_bottom", [0, -.07, -.12], [.8, .05, .05], [45, 0, 0]),
        grp("edge_hip", [ch("e", [0, 0, 0], [.05, .2, .05], [0, 45, 0])], at=[.231, -.031, -.12], rotate=[0, 0, -45], mode="sub", mirror="x"),
        follow("recess", [(x, y, -.12) for x, y in ((-.235, .04), (.235, .04), (.235, .553), (.129, .80), (-.129, .80), (-.235, .553))],
               .042, inside=(0, .4, 0), corner=.012, t=.03, c=HULL_D, mode="sub", blend=.003),
        grp("spine_block", [box("b", [0, .41, -.11], [.11, .56, .034], HULL), ch("end_lo", [0, .13, -.127], [.2, .034, .034], [45, 0, 0]),
                            ch("end_hi", [0, .69, -.127], [.2, .034, .034], [45, 0, 0])]),
        lines("joint", [box("upper", [0, .83, -.07], [1, 1, .5], DARK)], .018) | {"chamfer": False}], blend=.02)
    def seat_shapes(h, c): return [rb("base", [0, .418, .045], [.42+2*h, .06+2*h, .42+2*h], .028+h, c), ball("swell", [0, .42, .07], [.40+2*h, .085+2*h, .36+2*h], c, blend=.03),
                                   rb("thigh", [.115, .43, .12], [.17+2*h, .055+2*h, .26+2*h], .027+h, c, mirror="x", blend=.018)]
    def back_shapes(h, c): return [rb("base", [0, .295, -.015], [.33+2*h, .54+2*h, .06+2*h], .028+h, c), ball("lumbar", [0, .17, -.01], [.34+2*h, .26+2*h, .10+2*h], c, blend=.035),
                                   ball("upper", [0, .42, -.012], [.32+2*h, .24+2*h, .085+2*h], c, blend=.035)]
    cush = [grp("seat_pad", [*seat_shapes(0, RUBBER), lines("stitch", [box("s", [0, .45, .5], [.012, .2, .9], DARK)], .006)]),
            back("back_pad", [grp("p", back_shapes(0, RUBBER))]),
            back("head_pad", [grp("p", [rb("base", [0, .715, -.02], [.24, .15, .07], .033, RUBBER), ball("swell", [0, .715, -.005], [.22, .13, .08], RUBBER, blend=.025)])])]
    c = HULL_D
    straps = back("harness", [grp("skin", [grp("grown", back_shapes(.007, c)),
                                           grp("cut", [box("shoulder", [.085, .405, .1], [.048, .35, .2], c, mirror="x"),
                                                       box("down", [.052, .14, .1], [.046, .20, .2], c, mirror="x", rotate=[0, 0, -20])], mode="intersect")]),
                              box("over", [.085, .576, -.01], [.048, .014, .07], c, mirror="x", rotate=[21, 0, 0])])
    lap = [grp("lap", [grp("grown", seat_shapes(.007, c)),
                       grp("cut", [box("across", [0, .53, -.045], [.44, .2, .05], c), box("crotch", [0, .53, .03], [.046, .2, .15], c)], mode="intersect")])]
    buckle = [cyl("buckle", [0, .468, -.045], .042, .026, STEEL, round=.25), cyl("release", [0, .483, -.045], .022, .014, ACCENT, round=.4)]
    pivot = grp("pivots", [cyl("cap", [.298, .43, -.15], .058, .024, FRAME, axis="x", round=.2), cyl("pin", [.314, .43, -.15], .022, .014, STEEL, axis="x", round=.3),
                           grp("n", [cyl("nut", [.311, 0, .0], .007, .008, STEEL, axis="x")], at=[0, .43, -.15], repeat=rad(6, .04, "x"))], mirror="x")
    arms = grp("arms", [rb("post", [.31, .54, -.15], [.05, .23, .085], .008, FRAME),
                        {"name": "gusset", "brush": "cube", "at": [.31, .585, -.095], "size": [.032, .13, .045], "rotate": [42, 0, 0], "color": FRAME, "round": .1, "blend": .02},
                        cyl("boss", [.31, .43, -.15], .05, .055, FRAME, axis="x", round=.1, blend=.015),
                        rb("beam", [.315, .645, .0], [.082, .068, .39], .012, FRAME, blend=.02)], mirror="x")
    armpad = grp("arm_pads", [rb("pad", [.315, .69, -.01], [.09, .036, .29], .017, RUBBER), ball("swell", [.315, .692, -.01], [.086, .046, .27], RUBBER, blend=.012)], mirror="x")
    grip = [cyl("grip_stem", [.315, .69, .17], .013, .03, STEEL), rb("grip", [.315, .742, .17], [.036, .09, .038], .017, RUBBER), cyl("grip_cap", [.315, .789, .17], .012, .012, RED, round=.5)]
    lever = [cyl("lever_rod", [.30, .34, .12], .009, .10, STEEL, axis="x"), cyl("lever_grip", [.355, .34, .12], .017, .075, ACCENT, axis="x", round=.45)]
    ped = grp("pedestal", [rb("column", [0, .21, -.01], [.30, .27, .28], .02, FRAME), rb("saddle", [0, .325, .0], [.38, .05, .36], .016, FRAME, blend=.018),
                           cut("waist", [.18, .19, -.01], [.09, .15, .18], FRAME, round=.3, mirror="x", blend=.008),
                           rb("carriage", [.17, .08, -.01], [.09, .07, .36], .014, FRAME, mirror="x", blend=.012)])
    rails = grp("rails", [box("rail", [.17, .03, .0], [.058, .045, .62], STEEL, round=.12), box("groove", [.201, .03, 0], [.02, .014, .7], DARK, mode="sub"),
                          box("foot", [.17, .009, .27], [.10, .018, .07], STEEL, round=.2), box("foot_b", [.17, .009, -.27], [.10, .018, .07], STEEL, round=.2),
                          cyl("screw", [.202, .02, .27], .011, .012, FRAME, round=.3), cyl("screw_b", [.202, .02, -.27], .011, .012, FRAME, round=.3)], mirror="x")
    tie = [box("tie", [0, .03, -.22], [.32, .024, .05], FRAME, round=.2), box("tie_f", [0, .03, .22], [.32, .024, .05], FRAME, round=.2)]
    return ("Pilot seat, base on y=0, seat surface about 0.46 m. Floor rails and pedestal, moulded hard shell pan and reclined back with bolsters and a "
            "stitched swollen cushion in it, head pad, five-point harness with round buckle, side pivots, padded arms (hand grips), recline lever.",
            [L("Hull", [pan, shell], .5, .4), L("Rubber", [*cush, armpad, grip[1]], .9), L("Frame", [straps, *lap, ped, arms, *tie, pivot], .65, .4),
             L("Metal", [rails, buckle[0], grip[0], lever[0]], .4, .85), L("Accent", [buckle[1], grip[2], lever[1]], .5)])


def terminal_folding():
    plate = grp("wall", [clip_plate("p", .34, .34, .032, .045, FRAME),
                         rb("boss", [0, -.08, .045], [.22, .12, .04], .012, FRAME, blend=.01)])
    arms = grp("brackets", [rb("arm", [.11, -.105, .09], [.036, .06, .16], .012, FRAME),
                            {"name": "brace", "brush": "cube", "at": [.11, -.135, .075], "size": [.022, .03, .17], "rotate": [-28, 0, 0], "color": FRAME, "round": .3, "blend": .014}], mirror="x")
    shelf = grp("shelf", [rb("deck", [0, -.11, .255], [.46, .05, .23], .012, HULL),
                          cut("front", [0, -.085, .37], [.6, .03, .03], HULL, rotate=[45, 0, 0], blend=.004),
                          cut("well", [-.045, -.083, .265], [.32, .016, .15], DARK, round=.1, blend=.003),
                          cyl("barrel_seat", [.12, -.088, .165], .022, .05, HULL, axis="x", mirror="x", blend=.008),
                          panel("lip", quad(.37, -.23, .23, -.135, -.098), (0, -.11, .25), .008, .004, corner=.008)])
    keys = [grp("keys", [rb("k", [0, 0, 0], [.022, .016, .022], .004, FRAME)], at=[-.045, -.089, .25], repeat=lin(10, 1, 3, .029, 0, .032)),
            rb("space", [-.045, -.089, .314], [.14, .016, .022], .004, FRAME)]
    keys3 = [box("enter", [.165, -.083, .235], [.05, .018, .05], HULL_L, round=.25), cyl("trackball_seat", [.165, -.084, .31], .03, .012, FRAME, round=.3)]
    tb = ball("trackball", [.165, -.078, .31], [.034]*3, STEEL)
    hinge = [cyl("barrel", [0, -.068, .165], .022, .18, STEEL, axis="x", round=.12), cyl("caps", [.147, -.068, .165], .019, .014, FRAME, axis="x", mirror="x", round=.3),
             rb("tongue", [0, -.04, .16], [.10, .05, .026], .008, FRAME, blend=.01)]
    bez, glass = screen(.40, .285, .034)
    def scr(n, kids): return grp(n, kids, at=[0, .12, .145], rotate=[-8, 0, 0])
    case = scr("case", [grp("c", [rb("back", [0, 0, -.018], [.41, .295, .044], .018, HULL), rb("hump", [0, -.01, -.047], [.26, .18, .03], .014, HULL, blend=.014),
                                   box("vent", [0, -.01, -.064], [.18, .012, .02], DARK, mode="sub", repeat=lin(ny=3, sy=.035))])])
    knobs = scr("side_keys", [box("key", [.208, .06, -.01], [.022, .034, .026], FRAME, round=.3, repeat=lin(ny=3, sy=.05))])
    lamp = scr("lamp", [cyl("l", [.15, -.126, .022], .007, .008, LIGHT, axis="z")])
    bolts = [bolt("wall_bolts", [.125, .125, .03], .013, mirror="xy")]
    latches = [box("latch", [.13, -.115, .372], [.07, .026, .014], FRAME, round=.3, mirror="x")]
    return ("Folding wall terminal, flat back on z=0. Bolted clipped wall plate, two cast brackets carry a keyboard shelf; the screen folds on a "
            "barrel hinge at the back of the shelf: moulded case with plain dark glass, vented back, side keys.",
            [L("Frame", [plate, arms, *keys, hinge[1], hinge[2], knobs, *latches, keys3[1]], .6, .5), L("Hull", [shelf, case, scr("bez", [bez])], .55, .5),
             L("Glass", [scr("glass", [glass])], .1), L("Metal", [hinge[0], tb, keys3[0], *bolts], .4, .85), L("Light", [lamp], .3)])


def throttle_quadrant():
    cy, R = -.03, .225
    drum = lambda n, r, w, c, **k: cyl(n, [0, cy, 0], r, w, c, axis="x", **k)
    house = grp("h", [box("block", [0, .11, 0], [.26, .20, .34], HULL), drum("crown", R, .4, HULL, mode="intersect", blend=.012),
                      grp("slots", [grp("s", [drum("o", R+.05, .02, DARK), drum("i", R-.055, .1, DARK, mode="sub"), box("len", [0, .2, 0], [.1, .4, .25], DARK, mode="intersect")],
                                        repeat=lin(2, 1, 1, .075, 0, 0))], mode="sub", blend=.004),
                      lines("end_f", [follow("e", quad(.17, -.13, .13, .02, .125), .016, inside=(0, .08, 0), t=.04, c=DARK, corner=.012, cut=[2])], .005),
                      lines("end_b", [follow("e", quad(-.17, -.13, .13, .02, .125), .016, inside=(0, .08, 0), t=.04, c=DARK, corner=.012, cut=[2])], .005)])
    ribs = grp("ribs", [grp("r", [drum("o", R+.008, .016, FRAME), drum("i", R-.02, .1, FRAME, mode="sub"), box("len", [0, .2, 0], [.1, .4, .325], FRAME, mode="intersect")],
                        repeat=lin(3, 1, 1, .075, 0, 0))])
    flange_ = grp("base", [rb("f", [0, .011, 0], [.30, .022, .39], .006, FRAME)])
    cheeks = grp("cheeks", [grp("c", [box("plate", [.134, .075, 0], [.014, .13, .29], HULL_L, round=.2), drum("arc", R-.035, .5, HULL_L, mode="intersect", blend=.004)])], mirror="x")
    sn = [cyl("nut", [.143, y, z], .010, .01, STEEL, axis="x", round=.3, mirror="x") for y, z in ((.04, .115), (.04, -.115), (.125, .10), (.125, -.10))]
    def lever(n, x, a):
        g = lambda nm, kids: grp(nm, kids, at=[x, cy+.03, 0], rotate=[a, 0, 0])
        stem = g(n+"_stem", [box("blade", [0, .19, 0], [.012, .14, .034], STEEL, round=.25), cyl("neck", [0, .262, 0], .015, .02, STEEL, round=.2)])
        h = g(n+"_grip", [cyl("bar", [0, .283, 0], .019, .068, RUBBER, axis="x", round=.25)])
        cap = g(n+"_cap", [cyl("end", [math.copysign(.038, x), .283, 0], .021, .012, ACCENT, axis="x", round=.3)])
        return stem, h, cap
    ls = [lever("l", -.0375, -20), lever("r", .0375, 14)]
    bolts = [cyl("screw", [.127, .024, .172], .011, .012, STEEL, mirror="xz", round=.3)]
    return ("Throttle quadrant, base on y=0. Cast housing with a curved crown, two lever slots between three raised guide ribs, bolted side cheeks, "
            "base flange; two levers at different settings with 38 mm T grips.",
            [L("Hull", [house, cheeks], .55, .5), L("Frame", [flange_, ribs], .6, .5), L("Metal", [ls[0][0], ls[1][0], *sn, *bolts], .4, .85),
             L("Rubber", [ls[0][1], ls[1][1]], .85), L("Accent", [ls[0][2], ls[1][2]], .5)])


if __name__ == "__main__":
    fs = (console_desk, emergency_box, joystick, panel_instrument, panel_switches, pedals_pair, seat_pilot, terminal_folding, throttle_quadrant)
    types = {f.__name__: f for f in fs}
    for t in sys.argv[1:] or types:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, lay = types[t]()
        json.dump({"about": about, "layers": [l for l in lay if l["shapes"]]}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
