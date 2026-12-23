"""Batch SK40: electronics boxes and two sensors. Run: python tools/designs/sk_40.py [type ...] (writes the next free cNN.json)."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from scifi_kit import *
from panel_lines import follow

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"
GREEN = "#6fe07a"   # status lamps: the network_unit brief asks for green
LINE = "#62686f"


def cbox(n, at, w, h, d, ch, c, b=.006, **k):
    """Box with all twelve edges chamfered by `ch`."""
    s = ch*2**.5
    return grp(n, [box("block", [0, 0, 0], [w, h, d], c),
                   box("ch_z", [w/2, h/2, 0], [s, s, d+1], c, mode="sub", rotate=[0, 0, 45], mirror="xy", blend=b),
                   box("ch_x", [0, h/2, d/2], [w+1, s, s], c, mode="sub", rotate=[45, 0, 0], mirror="yz", blend=b),
                   box("ch_y", [w/2, 0, d/2], [s, h+1, s], c, mode="sub", rotate=[0, 45, 0], mirror="xz", blend=b)], at=at, **k)

def guards(n, at, w, h, d, ch, t, reach, c=FRAME):
    """Eight corner caps wrapping three faces: the body grown by t, kept only near the corner."""
    rx, ry, rz = reach
    return grp(n, [grp("cap", [cbox("grown", [0, 0, 0], w+2*t, h+2*t, d+2*t, ch+t*.6, c),
                               box("near", [w/2, h/2, d/2], [2*rx, 2*ry, 2*rz], c, mode="intersect", round=.25)], mirror="xyz")], at=at)

def cut(n, at, size, c=HULL_D, **k): return box(n, at, size, c, mode="sub", round=k.pop("round", .12), **k)
def disc(n, at, r, h, c, axis="z", **k): return cyl(n, at, r, h, c, axis=axis, round=k.pop("round", .12), **k)
def socket(n, x, y, z, r, out=1):
    """Round connector standing on a face that looks along +z (out=1) or -z; z is that face."""
    return [disc(n+"_nut", [x, y, z+out*.008], r, .024, STEEL), disc(n+"_ring", [x, y, z+out*.022], r*.72, .024, FRAME),
            disc(n+"_pin", [x, y, z+out*.032], r*.36, .016, DARK)]
def seams(n, kids, d=.006): return grp(n, kids, mode="seam", blend=d, chamfer=True)
def side(x, ys, zs): return [(x, -ys, -zs), (x, -ys, zs), (x, ys, zs), (x, ys, -zs)]
def topf(y, xs, zs): return [(-xs, y, -zs), (xs, y, -zs), (xs, y, zs), (-xs, y, zs)]


def avionics_box():
    w, h, d, ch, t = .70, .40, .48, .045, .018
    cy = h/2+t; f = d/2
    body = grp("case", [cbox("shell", [0, 0, 0], w, h, d, ch, HULL),
        cut("front_well", [0, 0, f], [.60, .31, .07]),                     # floor at f-.035
        cut("fin_bed", [0, h/2, -.01], [.44, .05, .34]),                   # floor at h/2-.025
        cut("grip_bay", [w/2, -.01, 0], [.08, .15, .28], mirror="x"),
        cut("rear_bay", [0, -.03, -f], [.44, .20, .08]),
        seams("side_line", [follow("s", side(w/2, h/2-ch, f-ch), [.035, .05, .035, .05], corner=.03, cut=[2], mirror="x", c=LINE)])], at=[0, cy, 0])
    fins = grp("heat_fins", [box("fin", [0, h/2-.012, -.01], [.022, .05, .31], HULL_L, round=.2, repeat=lin(nx=8, sx=.055))], at=[0, cy, 0])
    z = f-.035
    face = [box("screen_bezel", [-.15, .025, z+.012], [.25, .21, .032], FRAME, round=.2), cut("screen_cut", [-.15, .025, z+.03], [.20, .16, .03], FRAME),
            box("key_block", [.055, .01, z+.008], [.09, .27, .024], FRAME, round=.2), box("bay_hood", [.20, -.075, z+.016], [.16, .12, .042], FRAME, round=.2),
            cut("bay_mouth", [.20, -.085, z+.04], [.12, .07, .04], DARK)]
    metal = [box("switch", [.055, .11, z+.026], [.05, .022, .03], STEEL, round=.3, repeat=lin(ny=5, sy=.05)),
             box("breaker", [.20, .07, z+.014], [.022, .09, .034], STEEL, round=.3, repeat=lin(nx=4, sx=.038)),
             *socket("s1", -.22, -.115, z, .028), *socket("s2", -.11, -.115, z, .028),
             *socket("r1", -.12, -.03, -f+.04, .048, -1), *socket("r2", .02, -.03, -f+.04, .048, -1), *socket("r3", .15, -.03, -f+.04, .034, -1),
             grp("studs", [bolt("b", [.275, .125, z], .012, mirror="xy")])]
    handles = [box("grip", [w/2-.008, -.01, 0], [.028, .03, .25], ACCENT, round=.5, mirror="x"),
               box("grip_post", [w/2-.03, -.01, .10], [.05, .03, .03], STEEL, round=.3, mirror="xz")]
    return ("Avionics box. One chamfered case with a sunk instrument face (screen in a bezel, switch column, breakers, hooded connector mouth, two sockets), "
            "a bay of heat fins sunk in the lid, recessed side grips, a rear connector bay, and eight corner guards it stands on. Base on y=0, front +z.",
            [L("Hull", [body, fins], .5, .5), L("Frame", [guards("corner_guards", [0, cy, 0], w, h, d, ch, t, (.11, .09, .10)), grp("face", face, at=[0, cy, 0])], .6, .6),
             L("Metal", [grp("fit", metal, at=[0, cy, 0])], .35, 1), L("Glass", [box("screen", [-.15, cy+.025, z+.014], [.21, .17, .012], GLASS)], .1, 0),
             L("Accent", [grp("grips", handles, at=[0, cy, 0])], .6, 0)])


def control_unit_rugged():
    w, h, d = .34, .36, .86
    cy = h/2+.025
    main = grp("main", [cbox("shell", [0, 0, -.04], w, h, .70, .055, HULL_L),
        *[cut(f"vent{i}", [w/2, -.035, -.25+i*.055], [.07, .17, .024], HULL_D) for i in range(6)],
        *[cut(f"vent_l{i}", [-w/2, -.035, -.25+i*.055], [.07, .17, .024], HULL_D) for i in range(6)],
        cut("hatch_well", [0, h/2, .13], [.17, .036, .17]),
        seams("lines", [follow("top", topf(h/2, w/2-.055, .0+.33)[:], [.03, .03, .03, .03], inside=(0, 0, 0), corner=.02, c=LINE, t=.05) | {"at": [0, h/2, -.13], "rotate": [-90, 0, 0]}])
        ], at=[0, cy, 0])
    main["children"].pop()   # the top carries the spine instead of a line
    main["children"].append(seams("side_lines", [box("cover", [w/2, .10, .12], [.1, .09, .28], LINE, round=.2, mirror="x"),
                                                  box("step", [w/2, .10, -.16], [.1, .045, .34], LINE, round=.2, mirror="x")]))
    head = grp("head", [cbox("collar", [0, 0, .35], .39, .41, .16, .035, FRAME),
                        cut("face_well", [0, 0, .43], [.27, .29, .07], DARK)], at=[0, cy, 0])
    tail = grp("tail", [cbox("cap", [0, 0, -.39], .37, .39, .09, .035, FRAME), cut("rear_bay", [0, 0, -.435], [.24, .22, .07], DARK)], at=[0, cy, 0])
    z = .395
    hull_top = [box("spine", [0, h/2+.012, -.17], [.19, .045, .32], HULL, round=.25), cut("spine_slot", [0, h/2+.035, -.17], [.07, .03, .22], HULL_D),
                box("hatch", [0, h/2-.012, .13], [.15, .026, .15], HULL, round=.3)]
    metal = [disc("dial_ring", [-.065, .075, z+.012], .055, .03, STEEL), cut("dial_eye", [-.065, .075, z+.03], [.07, .07, .03], STEEL, round=1),
             disc("knob", [.07, .10, z+.022], .026, .05, STEEL, repeat=lin(ny=2, sy=.07)),
             box("toggle", [.0, -.035, z+.016], [.02, .045, .035], STEEL, round=.4, repeat=lin(nx=4, sx=.05)),
             *socket("s1", -.07, -.10, z, .034), *socket("s2", .07, -.10, z, .034),
             *socket("r1", -.05, .02, -.40, .044, -1), *socket("r2", .065, -.04, -.40, .03, -1),
             grp("face_bolts", [bolt("b", [.148, .158, .428], .012, mirror="xy")])]
    rails = [box("skid", [.11, -h/2-.008, -.04], [.055, .04, .62], FRAME, round=.3, mirror="x")]
    acc = [box("handle", [0, h/2+.085, -.17], [.035, .03, .28], ACCENT, round=.5)]
    posts = [box("handle_post", [0, h/2+.055, -.055], [.03, .075, .032], STEEL, round=.2), box("handle_post2", [0, h/2+.055, -.285], [.03, .075, .032], STEEL, round=.2)]
    return ("Control unit. A long chamfered case between a deep instrument collar (dark sunk face with a glass dial, knobs, toggles, two connectors) and a rear "
            "connector cap; six vent slots per flank, a raised top spine carrying a carry handle, a bolted hatch well, two skid rails. Base on y=0, front +z.",
            [L("Hull", [main, grp("top", hull_top, at=[0, cy, 0])], .5, .4), L("Frame", [head, tail, grp("skids", rails, at=[0, cy, 0])], .6, .6),
             L("Metal", [grp("fit", metal+posts, at=[0, cy, 0])], .35, 1), L("Glass", [disc("dial", [-.065, cy+.075, z+.016], .04, .012, GLASS)], .1, 0),
             L("Accent", [grp("h", acc, at=[0, cy, 0])], .6, 0)])


def instrument_case():
    w, h, d, ch, t = .52, .36, .22, .04, .022
    cy = h/2+t; f = d/2
    body = grp("case", [cbox("shell", [0, 0, 0], w, h, d, ch, HULL, .01),
        cut("front_well", [0, 0, f], [.42, .27, .044]),                    # floor f-.022
        cut("port_bay", [w/2, 0, 0], [.07, .17, .13], mirror="x"),
        cut("back_bay", [0, -.015, -f], [.34, .22, .05]),
        seams("part_line", [box("half", [0, 0, -.5-.035], [2, 2, 1], LINE)])], at=[0, cy, 0])
    z = f-.022
    face = [box("screen_bezel", [-.07, .035, z+.012], [.25, .18, .032], FRAME, round=.2), cut("screen_cut", [-.07, .035, z+.033], [.20, .135, .032], FRAME),
            box("meter_bezel", [.135, .065, z+.01], [.10, .08, .028], FRAME, round=.2), cut("meter_cut", [.135, .065, z+.028], [.07, .05, .026], FRAME),
            *[box(f"louvre{i}", [.085+i*.028, -.092, z+.006], [.012, .065, .022], FRAME, round=.4) for i in range(4)]]
    metal = [disc("button", [.135, .0, z+.012], .014, .032, STEEL, repeat=lin(nx=3, sx=.036)), disc("button2", [.135, -.038, z+.012], .014, .032, STEEL, repeat=lin(nx=3, sx=.036)),
             box("plate_latch", [-.11, -.092, z+.01], [.11, .035, .028], STEEL, round=.3),
             *[s for x in (1,) for s in socket("rear", 0, -.04, -f+.025, .032, -1)],
             box("post", [.11, h/2+.03, 0], [.042, .085, .05], STEEL, round=.2, mirror="x"),
             grp("ports", [grp("port", [disc("nut", [w/2-.028, .035, 0], .032, .025, STEEL, axis="x"), disc("pin", [w/2-.014, .035, 0], .016, .02, DARK, axis="x"),
                                        disc("nut2", [w/2-.028, -.045, 0], .026, .025, STEEL, axis="x")], mirror="x")])]
    door = [box("battery_door", [0, .04, -f+.018], [.30, .07, .022], HULL_L, round=.2),
            box("back_fin", [0, -.065, -f+.015], [.022, .09, .035], HULL_L, round=.3, repeat=lin(nx=6, sx=.048))]
    handle = [box("grip", [0, h/2+.085, 0], [.27, .042, .048], ACCENT, round=.6)]
    return ("Portable instrument. A chamfered case split by a parting line, sunk face with a screen in a bezel, a small meter window, two button rows, speaker "
            "slats and a latch; connector bays in both flanks, battery door and fins in the back, top carry handle, eight rubber bumpers it stands on. Base on y=0, front +z.",
            [L("Hull", [body, grp("back", door, at=[0, cy, 0])], .5, .5), L("Frame", [grp("face", face, at=[0, cy, 0])], .6, .6),
             L("Rubber", [guards("bumpers", [0, cy, 0], w, h, d, ch, t, (.09, .09, .085), RUBBER)], .9, 0),
             L("Metal", [grp("fit", metal, at=[0, cy, 0])], .35, 1),
             L("Glass", [box("screen", [-.07, cy+.035, z+.015], [.21, .145, .012], GLASS), box("meter", [.135, cy+.065, z+.01], [.08, .06, .012], GLASS)], .1, 0),
             L("Accent", [grp("h", handle, at=[0, cy, 0])], .6, 0)])


def laptop_rugged():
    w, d, th = .42, .30, .046
    y = .008+th/2
    base = grp("base", [cbox("shell", [0, 0, 0], w, th, d, .012, HULL, .003),
        cut("key_well", [0, th/2, -.028], [.35, .016, .15]),               # floor th/2-.008
        cut("pad_well", [0, th/2, .095], [.12, .008, .065]),
        cut("port_bay", [w/2, -.002, -.03], [.03, .022, .14], mirror="x")], at=[0, y, 0])
    ky = y+th/2-.008+.004
    keys = [box(f"row{i}", [0, ky, -.082+i*.033], [.022, .012, .025], FRAME, round=.25, repeat=lin(nx=12, sx=.027)) for i in range(3)]
    keys += [box("row3", [-.108, ky, .017], [.022, .012, .025], FRAME, round=.25, repeat=lin(nx=4, sx=.027)),
             box("space", [.0, ky, .017], [.075, .012, .025], FRAME, round=.25),
             box("row3r", [.108, ky, .017], [.022, .012, .025], FRAME, round=.25, repeat=lin(nx=4, sx=.027)),
             box("pad", [0, y+th/2-.004, .095], [.105, .006, .052], FRAME, round=.3)]
    hy, hz = y+th/2+.008, -d/2+.012
    LH = .285
    lid = grp("lid", [cbox("shell", [0, LH/2, 0], w, LH, .026, .009, HULL, .002),
        cut("screen_well", [0, LH/2+.004, .013], [.355, .225, .016]),
        grp("back_panel", [box("plate", [0, LH/2, -.015], [.30, .19, .012], HULL, round=.2),
                           box("clip_c", [.15, LH/2+.095, -.015], [.07, .07, .05], HULL, mode="sub", rotate=[0, 0, 45], mirror="x")]),
        cut("rib", [0, LH/2, -.021], [.18, .03, .01])], at=[0, hy, hz], rotate=[-16, 0, 0])
    glass = grp("g", [box("screen", [0, LH/2+.004, .006], [.36, .23, .006], GLASS)], at=[0, hy, hz], rotate=[-16, 0, 0])
    lidguard = grp("lid_guards", [grp("c", [cbox("grown", [0, 0, 0], w+.022, LH+.022, .042, .016, RUBBER, .002),
                                            box("near", [w/2, LH/2, 0], [.10, .10, .2], RUBBER, mode="intersect", round=.2),
                                            box("hollow", [0, 0, 0], [w-.04, LH-.04, .2], RUBBER, mode="sub")], at=[0, LH/2, 0])],
                   at=[0, hy, hz], rotate=[-16, 0, 0])
    lc = lidguard["children"][0]; lidguard["children"] = [grp("c4", [grp("one", lc["children"], mirror="xy")], at=lc["at"])]
    metal = [disc("hinge", [.13, hy, hz], .016, .07, STEEL, axis="x", mirror="x"),
             disc("port", [w/2-.014, y-.002, -.07], .007, .012, STEEL, axis="x", mirror="x"),
             box("jack", [w/2-.014, y-.002, -.01], [.012, .012, .05], STEEL, round=.2, mirror="x"),
             disc("handle_post", [.085, y, d/2+.016], .011, .045, STEEL, mirror="x"),
             box("lid_latch", [.12, y+.006, d/2+.002], [.035, .02, .012], STEEL, round=.3, mirror="x")]
    grip = [box("grip", [0, y, d/2+.04], [.21, .026, .026], ACCENT, round=.7)]
    return ("Rugged laptop, open. Chamfered base with a sunk key deck, touch pad and side port bays; lid on two barrel hinges, leaning back 16 degrees, with a "
            "framed dark screen and a raised back cover; rubber corner guards on base and lid, front carry handle. Base on y=0, user side +z.",
            [L("Hull", [base, lid], .5, .5), L("Frame", keys, .7, .2),
             L("Rubber", [guards("base_guards", [0, y, 0], w, th, d, .012, .008, (.05, .05, .05), RUBBER), lidguard], .9, 0),
             L("Metal", metal, .35, 1), L("Glass", [glass], .1, 0), L("Accent", grip, .6, 0)])


def network_unit():
    w, h, d, ch = .54, .085, .42, .016
    y1, y2 = .012+h/2, .012+h*1.5+.014
    mid = (y1+y2)/2; H = y2-y1+h; f = d/2
    def unit(n, yy, top):
        kids = [cbox("shell", [0, 0, 0], w, h, d, ch, HULL, .004),
                cut("lamp_bay", [0, 0, f], [.32, .052, .044], DARK),
                cut("side_bay", [w/2, 0, -.01], [.04, .044, .20], HULL_D, mirror="x"),
                cut("rear_bay", [0, 0, -f], [.36, .055, .06], HULL_D)]
        if top:
            kids.append(seams("lid_line", [follow("t", topf(h/2, w/2-ch, f-ch), [.05, .025, .05, .025], corner=.02, open=[0, 2], c=LINE, t=.03)], .004))
        return grp(n, kids, at=[0, yy, 0])
    spacer = box("spacer", [0, mid, 0], [w-.05, .03, d-.05], DARK)
    z = f-.022
    cover = grp("cover", [box("plate", [0, y2+h/2+.004, -.02], [.24, .018, .22], HULL_L, round=.2),
                          box("corner", [.12, y2+h/2+.004, .09], [.09, .1, .09], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x"),
                          box("corner_b", [.12, y2+h/2+.004, -.13], [.05, .1, .05], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x")])
    lamps, metal = [], []
    for k, yy in enumerate((y1, y2)):
        lamps.append(box(f"lamp{k}", [-.02 if k else .02, yy, z+.005], [.018, .024, .014], GREEN, round=.3, repeat=lin(nx=7 if k else 6, sx=.033)))
        metal += [*socket(f"a{k}", -.10, yy, -f+.03, .022, -1), *socket(f"b{k}", -.03, yy, -f+.03, .022, -1),
                  box(f"port{k}", [.08, yy, -f+.025], [.09, .035, .02], STEEL, round=.2),
                  box(f"slat{k}", [w/2-.022, yy, -.01], [.016, .03, .016], STEEL, round=.3, repeat=lin(nz=5, sz=.034), mirror="x")]
    metal += [disc("cap_screw", [w/2-.035, mid+H/2+.012, d/2-.035], .014, .012, STEEL, axis="y", mirror="x"),
              disc("cap_screw_b", [w/2-.035, mid+H/2+.012, -d/2+.035], .014, .012, STEEL, axis="y", mirror="x"),
              disc("cover_screw", [.085, y2+h/2+.014, .035], .009, .01, STEEL, axis="y", mirror="x"),
              disc("cover_screw_b", [.085, y2+h/2+.014, -.085], .009, .01, STEEL, axis="y", mirror="x")]
    g = guards("corner_guards", [0, mid, 0], w, H, d, ch, .012, (.085, 1, .085))
    g["children"][0]["children"].append(box("waist", [w/2, 0, d/2], [.3, .018, .3], FRAME, mode="sub"))
    return ("Stacked network unit. Two flat chamfered units on a recessed spacer, tied by four notched corner guards that wrap top, bottom and both faces; each "
            "front has a dark lamp bay with green lamps, side bays with slats, rear sockets; a clipped raised cover on top. Base on y=0, front +z.",
            [L("Hull", [unit("lower", y1, False), unit("upper", y2, True), cover], .5, .5), L("Frame", [g, spacer], .6, .6),
             L("Metal", metal, .35, 1), L("Light", lamps, .3, 0)])


def server_rack():
    w, h, d = .68, .90, .60
    cy = h/2+.02; f = d/2
    plates = [cbox("roof", [0, h/2-.04, 0], w, .08, d, .022, HULL), cbox("plinth", [0, -h/2+.04, 0], w, .08, d, .022, HULL)]
    core = grp("core", [box("body", [0, 0, -.02], [w-.10, h-.12, d-.10], HULL_D, round=.02),
                        cut("tray_hi", [w/2-.05, .18, -.02], [.05, .24, .36], DARK, mirror="x"),
                        cut("tray_lo", [w/2-.05, -.17, -.02], [.05, .30, .36], DARK, mirror="x"),
                        cut("rear_bay", [0, .10, -f+.03], [.44, .36, .08], DARK)])
    roof_lid = grp("lid", [box("plate", [0, h/2+.006, -.01], [w-.22, .024, d-.18], HULL_L, round=.25),
                           box("clip", [(w-.22)/2, h/2+.006, (d-.18)/2-.01], [.08, .1, .08], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x")])
    posts = grp("posts", [box("post", [w/2-.035, 0, f-.035], [.085, h-.02, .085], FRAME, round=.2, mirror="xz"),
                          box("post_notch", [w/2, 0, f], [.035, h-.24, .035], FRAME, mode="sub", rotate=[0, 45, 0], mirror="xz")])
    drawers, fins, metal, lamps = [], [], [], []
    pitch = (h-.18)/6
    for i in range(6):
        y = -h/2+.09+pitch*(i+.5)
        drawers.append(grp(f"drawer{i}", [cbox("front", [0, 0, f-.05], w-.15, pitch-.012, .10, .012, HULL_L, .003),
                                          cut("vent_bay", [-.07, 0, f], [.33, pitch-.052, .036], DARK)], at=[0, y, 0]))
        fins.append(box(f"fins{i}", [-.07, y, f-.012], [.012, pitch-.042, .016], HULL, round=.3, repeat=lin(nx=12, sx=.027)))
        metal.append(box(f"latch{i}", [.175, y, f+.004], [.07, .044, .024], STEEL, round=.25))
        lamps.append(disc(f"lamp{i}", [.232, y, f+.002], .009, .012, LIGHT))
    for i, y in enumerate((.18, -.17)):
        drawers.append(grp(f"tray{i}", [box("tray", [w/2-.068, y, -.02], [.03, .17 if i == 0 else .22, .30], HULL, round=.2, mirror="x"),
                                        cut("tray_slot", [w/2-.052, y+.03, -.02], [.03, .03, .20], HULL, mirror="x")]))
    psu = [box("psu", [-.09, .10, -f+.07], [.20, .30, .06], HULL, round=.1), box("psu_fin", [.10, .10, -f+.06], [.018, .30, .07], HULL, round=.3, repeat=lin(nx=5, sx=.04))]
    metal += [box("handle", [w/2-.035, .19, f+.045], [.028, .27, .026], STEEL, round=.6, mirror="x"),
              box("handle_lo", [w/2-.035, -.19, f+.045], [.028, .27, .026], STEEL, round=.6, mirror="x"),
              *[box(f"foot{i}", [w/2-.035, y, f+.022], [.028, .03, .05], STEEL, round=.2, mirror="x") for i, y in enumerate((.31, .07, -.07, -.31))],
              *socket("p1", -.13, .16, -f+.04, .034, -1), *socket("p2", -.05, .16, -f+.04, .034, -1)]
    feet = [box("foot_pad", [w/2-.08, -h/2-.008, f-.08], [.11, .024, .11], RUBBER, round=.3, mirror="xz")]
    return ("Server rack. Chamfered roof and plinth on four notched corner posts; six drawer units with finned vent bays, latches and lamps; long front handles; "
            "two recessed cassette bays in each side, a rear power bay with finned supply, a clipped raised roof lid. Base on y=0, front +z.",
            [L("Hull", [grp("u", plates+[core, roof_lid]+drawers+fins+psu, at=[0, cy, 0])], .5, .5), L("Frame", [grp("p", [posts], at=[0, cy, 0])], .6, .6),
             L("Metal", [grp("m", metal, at=[0, cy, 0])], .35, 1), L("Rubber", [grp("r", feet, at=[0, cy, 0])], .9, 0), L("Light", [grp("l", lamps, at=[0, cy, 0])], .3, 0)])


def projector_octagon():
    def octa(n, width, z0, z1, c, **k):
        return grp(n, [box("a", [0, 0, 0], [width, width, z1-z0], c), box("b", [0, 0, 0], [width, width, z1-z0+.2], c, mode="intersect", rotate=[0, 0, 45])], at=[0, 0, (z0+z1)/2], **k)
    def facet(n, i, r, z, tilt, size, c, off=0, **k):
        """Box on the i-th facet: outer normal tipped `tilt` degrees outward from +z; its centre sits `off` along that normal from (r, z)."""
        s, co = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        return grp(n, [box("f", [0, r+s*off, z+co*off], size, c, rotate=[-tilt, 0, 0], **k)], rotate=[0, 0, i*45])
    zf, ze, rf, re = .66, .54, .34, .56
    tilt = math.degrees(math.atan((zf-ze)/(re-rf)))
    rm, zm = (rf+re)/2, (zf+ze)/2
    dish = [octa("slab", 1.12, .44, zf, HULL_L)]
    dish += [facet(f"slope{i}", i, rm, zm, tilt, [1.4, .5, .3], HULL_L, .15) | {"mode": "sub", "blend": .012} for i in range(8)]
    dish += [facet(f"pocket{i}", i, rm+.005, zm, tilt, [.19, .15, .05], HULL_D, round=.25) | {"mode": "sub"} for i in range(8)]
    dish += [disc("well", [0, 0, zf], .25, .14, FRAME, mode="sub", round=0)]
    lens_ring = [grp("ring", [disc("o", [0, 0, .625], .22, .11, FRAME), disc("i", [0, 0, .66], .155, .12, DARK, mode="sub")]),
                 grp("ring2", [disc("o", [0, 0, .60], .13, .08, FRAME), disc("i", [0, 0, .65], .095, .08, DARK, mode="sub")])]
    plate = grp("rear_plate", [octa("p", .86, 0, .08, HULL), octa("step", .66, .06, .13, HULL, blend=.008),
                               octa("back_step", .5, -.02, .02, HULL_D, mode="sub")])
    hub = grp("hub", [disc("tube", [0, 0, .29], .17, .36, HULL_D, round=.04), disc("root", [0, 0, .145], .23, .05, HULL_D, blend=.02),
                      disc("neck", [0, 0, .425], .25, .06, HULL_D, blend=.025),
                      disc("cool", [0, 0, .215], .215, .024, HULL_D, blend=.008), disc("cool2", [0, 0, .265], .215, .024, HULL_D, blend=.008),
                      disc("cool3", [0, 0, .315], .215, .024, HULL_D, blend=.008)])
    struts = [grp(f"strut{i}", [box("bar", [0, .245, .27], [.07, .055, .36], HULL, round=.2),
                                box("shoe", [0, .26, .12], [.11, .09, .05], HULL, round=.2, blend=.012)], rotate=[0, 0, 45+90*i]) for i in range(4)]
    bolts = [grp(f"plate_bolts{i}", [disc("n", [0, .375, .09], .022, .035, STEEL)], rotate=[0, 0, i*45]) for i in range(8)]
    bolts += [grp(f"ring_bolts{i}", [disc("n", [0, .19, .684], .014, .02, STEEL)], rotate=[0, 0, 22.5+i*45]) for i in range(8)]
    lens = [ball("lens", [0, 0, .575], [.20, .20, .11], GLASS)]
    up = .56   # lift so the dish stands clear; axis stays along z
    return ("Field emitter. Octagonal faceted head with eight sunk facet bays and a deep double-ringed lens, carried on a finned hub and four struts from a "
            "stepped octagonal mounting plate (rear face flat on z=0, hollowed centre). Faces +z, axis through the origin.",
            [L("Hull", [plate, hub, *struts, grp("head", dish)], .45, .5), L("Frame", lens_ring, .6, .7), L("Metal", bolts, .35, 1), L("Glass", lens, .08, 0)])


def sensor_post_dual():
    foot = grp("foot", [lathe("base", [0, .05, 0], [[.185, -.05], [.185, -.012], [.155, .004], [.10, .018], [.085, .05]], HULL),
                        cyl("neck", [0, .16, 0], .06, .14, HULL, blend=.016), cyl("collar", [0, .215, 0], .095, .04, HULL, round=.15, blend=.006),
                        cyl("saddle", [0, .245, 0], .11, .03, HULL, round=.15)])
    w, h, d, cy = .34, .52, .26, .51
    body = grp("head", [cbox("shell", [0, 0, 0], w, h, d, .045, HULL_L, .008),
        cut("face_well", [0, 0, d/2], [.25, .43, .04], HULL_D),
        cut("rear_bay", [0, -.06, -d/2], [.20, .24, .07], HULL_D),
        *[cut(f"slot{i}", [-w/2, .08-i*.05, 0], [.06, .02, .16], HULL_D) for i in range(4)],
        seams("lines", [box("lid", [0, h/2-.085, 0], [1, .2, 1], LINE) , box("lid2", [0, h/2, 0], [.16, .24, 1], LINE, round=.1)], .005)], at=[0, cy, 0])
    z = d/2-.02
    barrels, glass, metal = [], [], []
    for i, y in enumerate((cy+.105, cy-.105)):
        barrels.append(grp(f"barrel{i}", [disc("seat", [0, y, z+.015], .098, .045, FRAME), disc("tube", [0, y, z+.05], .082, .09, FRAME, blend=.008),
                                          disc("lip", [0, y, z+.095], .092, .028, FRAME, round=.3), disc("bore", [0, y, z+.11], .062, .08, DARK, mode="sub", round=0)]))
        glass.append(ball(f"lens{i}", [0, y, z+.062], [.128, .128, .06], GLASS))
    metal += [grp("face_bolts", [bolt("b", [.098, .187, z], .012, mirror="xy")], at=[0, cy, 0]),
              *socket("s1", -.04, cy-.04, -d/2+.035, .032, -1), *socket("s2", .045, cy-.11, -d/2+.035, .024, -1),
              *[disc(f"anchor{i}", [.142*math.cos(math.radians(a)), .059, .142*math.sin(math.radians(a))], .018, .02, STEEL, axis="y") for i, a in enumerate((45, 135, 225, 315))],
              cyl("aerial_socket", [.215, cy+.16, -.02], .027, .09, STEEL, round=.2), cyl("whip", [.215, cy+.40, -.02], .011, .42, STEEL, round=.5),
              ball("tip", [.215, cy+.61, -.02], .038, STEEL)]
    radio = [box("radio", [.19, cy+.05, -.02], [.075, .17, .12], FRAME, round=.15), box("radio_rib", [.228, cy+.05, -.02], [.014, .12, .025], FRAME, round=.3, repeat=lin(nz=3, sz=.038))]
    hood = [box("visor", [0, cy+.228, d/2+.035], [.25, .026, .11], FRAME, round=.3, rotate=[10, 0, 0])]
    return ("Dual sensor post. A chamfered head with two stacked lens barrels in a sunk face under a visor, a side radio with whip aerial, vent slots, "
            "rear connector bay and a lid line, on a necked neck and bolted round foot. Base on y=0, lenses face +z.",
            [L("Hull", [foot, body], .45, .5), L("Frame", barrels+radio+hood, .6, .7), L("Metal", metal, .35, 1), L("Glass", glass, .08, 0)])


TYPES = {"electronics/avionics_box": avionics_box, "electronics/control_unit_rugged": control_unit_rugged, "electronics/instrument_case": instrument_case,
         "electronics/laptop_rugged": laptop_rugged, "electronics/network_unit": network_unit, "electronics/server_rack": server_rack,
         "sensors/projector_octagon": projector_octagon, "sensors/sensor_post_dual": sensor_post_dual}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        key = t if "/" in t else next(k for k in TYPES if k.endswith("/"+t))
        d = PARTS / key / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = TYPES[key]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(key, f"c{num:02}")
