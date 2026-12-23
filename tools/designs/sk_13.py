"""scifi_kitbash actuators, batch 13. Arms and hand: flange on z = 0, reaching +z, joints pinned along x, move in y-z.
Dampers stand on the lower eye; the rail lies along x on y = 0. Run: python tools/designs/sk_13.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, grp, lin, rad
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, BRONZE, ACCENT, WHITE, bolt, clip_plate, eye
from sk_06 import ang, dist, lerp, lug, pin, piston, hose, layers

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/actuators"


def link(n, p, q, w, d0, d1, c):
    """Boxed link p -> q (points (y, z)), depth d0 to d1, side recesses and a top seam."""
    ln = dist(p, q); m = lerp(p, q, .5); f = math.degrees(math.atan((d0-d1)/2/ln))
    return grp(n, [box("stock", [0, 0, 0], [w, d0, ln], c, round=.04),
                   box("taper", [0, (d0+d1)/4+.2, 0], [w+.2, .4, ln*1.5], c, mode="sub", rotate=[f, 0, 0], mirror="y"),
                   box("recess", [w/2, 0, 0], [.022, d1*.5, ln*.46], HULL_D, mode="sub", mirror="x"),
                   box("rib", [w/2-.008, 0, 0], [.012, d1*.18, ln*.34], FRAME, mirror="x"),
                   box("joint", [0, 0, ln*.29], [w+.2, .4, .02], DARK, mode="seam", blend=.006)],
               at=[0, m[0], m[1]], rotate=[ang(p, q), 0, 0])

def hub(n, p, r, x, t=.045):
    """Disc hub on both cheeks (inner face at +-x): disc, groove, centre, hex pin head."""
    y, z = p
    return grp(n, [cyl("disc", [x+t/2, y, z], r, t, HULL_L, axis="x", round=.16),
                   cyl("groove", [x+t, y, z], r*.72, .024, DARK, axis="x", mode="sub"),
                   cyl("centre", [x+t-.006, y, z], r*.52, .03, HULL, axis="x", round=.2),
                   S("polygon", "cap", [x+t+.016, y, z], [r*.55, .024, r*.55], STEEL, points=6, axis="x")], mirror="x")

def side(p, q, t, d):
    """Point at fraction t of p -> q, pushed d along local +y of a group rotated by ang(p, q)."""
    m, a = lerp(p, q, t), math.radians(ang(p, q))
    return (m[0]+d*math.cos(a), m[1]+d*math.sin(a))

def clip(n, p, q, t, d):
    return box(n, [.045, *side(p, q, t, d)], [.07, .06, .036], FRAME, rotate=[ang(p, q), 0, 0], round=.15)

def arm(E, W, upper, welder=False):
    H, F, M, Ru, A = [], [], [], [], []
    Sh = (0, .34)
    H.append(clip_plate("base", .46, .46, .06, .08, HULL, bevel=.015))
    M.append(bolt("base_bolts", (.165, .165, .06), .024, mirror="xy"))
    F.append(cyl("race", [0, 0, .09], .17, .07, FRAME, axis="z", round=.08))
    F.append(cyl("gap", [0, 0, .13], .15, .03, DARK, axis="z"))
    H.append(cyl("turret", [0, 0, .175], .175, .07, HULL, axis="z", round=.12))
    H.append(grp("shoulder", [lug("cheek", (0, .19), Sh, .056, .23, HULL, x=.108, rq=.12)], mirror="x"))
    H.append(link("upper", Sh, E, .14, .18, .135, upper))
    F.append(cyl("shoulder_drum", [0, *Sh], .1, .162, FRAME, axis="x", round=.08))
    H.append(cyl("elbow_drum", [0, *E], .085, .156, HULL, axis="x", round=.1))
    H.append(hub("shoulder_hub", Sh, .122, .134))
    if welder:  # one straight forearm, tapered both ways, forked over the elbow drum
        ln = dist(E, W); m = lerp(E, W, .5)
        g = math.degrees(math.atan(.046/ln)); f = math.degrees(math.atan(.04/ln))
        H.append(grp("fore", [box("stock", [0, 0, 0], [.252, .17, ln], HULL_L, round=.05),
                              box("taper_y", [0, .265, 0], [.5, .4, ln*1.5], HULL_L, mode="sub", rotate=[f, 0, 0], mirror="y"),
                              box("taper_x", [.303, 0, 0], [.4, .4, ln*1.5], HULL_L, mode="sub", rotate=[0, -g, 0], mirror="x"),
                              box("fork", [0, 0, -ln/2], [.16, .3, .22], HULL_D, mode="sub"),
                              cyl("boss", [.101, 0, -ln/2], .085, .05, HULL_L, axis="x", round=.1, mirror="x")],
                     at=[0, *m], rotate=[ang(E, W), 0, 0]))
    else:
        H.append(grp("elbow_fork", [lug("cheek", E, lerp(E, W, .42), .05, .15, HULL, x=.101)], mirror="x"))
        H.append(link("fore", lerp(E, W, .3), W, .156, .13, .095, HULL_L))
    H.append(hub("elbow_hub", E, .097, .124, .04))
    F.append(cyl("wrist_drum", [0, *W], .064, .17, FRAME, axis="x", round=.1))
    H.append(hub("wrist_hub", W, .072, .083, .032))
    # elbow ram inside the bend
    a0, a = lerp(Sh, E, .44), side(Sh, E, .44, -.15)
    b0, b = lerp(E, W, .5), side(E, W, .5, -.12)
    H.append(grp("ram_brackets", [lug("low", a0, a, .032, .07, HULL, x=.04), lug("high", b0, b, .032, .07, HULL, x=.04)], mirror="x"))
    piston(a, b, .036, H, M, A)
    M += [cyl("ram_a", [0, *a], .016, .13, STEEL, axis="x", round=.25), cyl("ram_b", [0, *b], .016, .13, STEEL, axis="x", round=.25)]
    # cable: turret gland, clipped along the back of the upper arm, over the elbow, clipped on the forearm
    u = lerp(side(Sh, E, 1, .12), side(E, W, 0, .12), .5); k = math.hypot(u[0]-E[0], u[1]-E[1])
    over = (E[0]+(u[0]-E[0])/k*.13, E[1]+(u[1]-E[1])/k*.13)
    run = [(.165, .17), (.235, .22), side(Sh, E, .33, .103), side(Sh, E, .72, .093), over]
    if welder: run += [side(E, W, .14, .12), side(E, W, .24, .12)]
    else: run += [side(E, W, .42, .085), side(E, W, .64, .1), side(E, W, .72, .052)]
    hose("cable", [(.045, *q) for q in run], Ru, M, .022)
    F.append(clip("clip_upper", Sh, E, .33, .09))
    F.append(clip("clip_upper_b", Sh, E, .72, .082) if welder else clip("clip_fore", E, W, .42, .072))
    return H, F, M, Ru, A

def tool_frame(W, T):
    a = math.radians(ang(W, T))
    return lambda y, z: (W[0]+y*math.cos(a)-z*math.sin(a), W[1]+y*math.sin(a)+z*math.cos(a))


def arm_gripper():
    E, W, T = (.55, .6), (.36, 1.08), (.08, 1.26)
    H, F, M, Ru, A = arm(E, W, WHITE)
    A.append(box("label", [.07, *lerp((0, .34), E, .42)], [.012, .07, .14], ACCENT, rotate=[ang((0, .34), E), 0, 0]))
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    k = lambda y, z: (y*1.34, .1+(z-.1)*1.34)  # hand a third larger than the neck
    finger = grp("finger", [lug("prox", k(.065, .175), k(.135, .255), .094, .072, HULL),
                            lug("dist", k(.135, .255), k(.072, .37), .086, .058, HULL_L),
                            box("pad", [0, *k(.051, .365)], [.098, .044, .11], RUBBER, round=.12)], mirror="y")
    H.append(grp("gripper", [box("palm", [0, 0, .148], [.188, .27, .12], HULL, round=.08),
                             box("jaw_slot", [0, 0, .208], [.12, .12, .06], HULL_D, mode="sub"),
                             finger], **place))
    F.append(grp("wrist_neck", [cyl("neck", [0, 0, .07], .058, .06, FRAME, axis="z"), cyl("ring", [0, 0, .085], .078, .028, STEEL, axis="z", round=.2)], **place))
    M.append(grp("knuckles", [cyl("pin", [0, *k(.065, .175)], .024, .22, STEEL, axis="x", round=.2, mirror="y"),
                              cyl("mid", [0, *k(.135, .255)], .022, .12, STEEL, axis="x", round=.2, mirror="y")], **place))
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def arm_welder():
    E, W, T = (.6, .62), (.4, 1.08), (.1, 1.16)
    H, F, M, Ru, A = arm(E, W, HULL_L, welder=True)
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    H.append(grp("torch", [box("body", [0, 0, .17], [.14, .15, .18], HULL_L, round=.1),
                           box("panel", [.072, 0, .17], [.02, .08, .12], HULL_D, mode="sub"),
                           cyl("shroud", [0, 0, .28], .056, .06, HULL, axis="z", round=.1)], **place))
    F.append(grp("torch_neck", [cyl("neck", [0, 0, .065], .055, .06, FRAME, axis="z"), cyl("collar", [0, 0, .318], .046, .03, FRAME, axis="z", round=.15)], **place))
    M.append(grp("nozzle", [cyl("cup", [0, 0, .37], .044, .09, STEEL, axis="z", round=.1),
                            cyl("bore", [0, 0, .415], .03, .08, DARK, axis="z", mode="sub"),
                            cyl("tip", [0, 0, .40], .016, .09, BRONZE, axis="z"),
                            cyl("wire", [0, 0, .46], .009, .05, BRONZE, axis="z", round=.3)], **place))
    A.append(grp("torch_band", [box("band", [0, 0, .105], [.148, .158, .022], ACCENT, round=.1)], **place))
    # wire feeder box on top of the forearm; the turret cable ends in it, the torch lead leaves it
    H.append(grp("feeder", [box("case", [0, .115, -.05], [.17, .11, .2], HULL, round=.1),
                            box("lid", [0, .19, -.05], [.3, .08, .15], DARK, mode="seam", blend=.006),
                            cyl("spool", [.09, .12, -.05], .06, .03, FRAME, axis="x", round=.2),
                            cyl("spool_hub", [.108, .12, -.05], .022, .02, STEEL, axis="x", round=.2)],
                 at=[0, *lerp(E, W, .5)], rotate=[ang(E, W), 0, 0]))
    f = tool_frame(W, T)
    pts = [side(E, W, .7, .11), side(E, W, .86, .095), (W[0]+.12, W[1]+.04), (W[0]+.03, W[1]+.17), f(.12, .17), f(.065, .17)]
    hose("lead", [(.045, *q) for q in pts], Ru, M, .017)
    F.append(clip("clip_lead", E, W, .86, .075))
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def hand_robot():
    H, F, M, Ru, A = [], [], [], [], []
    H.append(grp("mount", [cyl("flange", [0, 0, .025], .17, .05, HULL_L, axis="z", round=.15),
                           grp("holes", [cyl("bore", [0, 0, 0], .019, .03, DARK, axis="z")], repeat=rad(8, .135, "z"), mode="sub"),
                           cyl("socket", [0, 0, 0], .062, .05, DARK, axis="z", mode="sub")]))
    F.append(cyl("connector", [0, 0, .016], .043, .026, FRAME, axis="z"))
    M.append(grp("contacts", [cyl("contact", [0, 0, .004], .008, .008, BRONZE, axis="z")], repeat=rad(5, .022, "z")))
    M.append(grp("mount_bolts", [cyl("nut", [0, 0, .052], .013, .02, STEEL, axis="z", round=.3)], repeat=rad(8, .15, "z")))
    H.append(grp("forearm", [cyl("cuff", [0, 0, .22], .14, .36, HULL, axis="z", round=.06),
                             box("window", [.14, 0, .22], [.05, .11, .2], HULL_D, mode="sub", mirror="x"),
                             box("window_top", [0, .14, .2], [.11, .05, .16], HULL_D, mode="sub"),
                             box("split", [0, 0, .33], [.4, .4, .02], DARK, mode="seam", blend=.008)]))
    F.append(box("window_bar", [.11, 0, .22], [.02, .03, .2], FRAME, mirror="x"))
    H.append(box("rail", [0, .132, .15], [.04, .03, .22], HULL_L, round=.2))
    A.append(cyl("band", [0, 0, .07], .143, .025, ACCENT, axis="z"))
    F.append(cyl("wrist_ring", [0, 0, .41], .11, .04, FRAME, axis="z", round=.1))
    F.append(cyl("wrist_bellows", [0, 0, .445], .085, .05, RUBBER, axis="z", round=.2))
    H.append(grp("wrist_fork", [lug("cheek", (0, .45), (0, .52), .035, .1, HULL, x=.09)], mirror="x"))
    F.append(cyl("wrist_block", [0, 0, .52], .045, .15, FRAME, axis="x"))
    M.extend(pin("wrist_pin", (0, .52), .022, .108))
    H.append(grp("palm", [box("plate", [0, .008, .6], [.256, .09, .15], HULL, round=.1),
                          box("back", [0, .058, .595], [.2, .022, .11], HULL_L, round=.2),
                          box("lines", [.062, .06, .6], [.012, .1, .2], DARK, mode="seam", blend=.005, mirror="x")]))
    M.append(cyl("palm_bolts", [.08, .068, .595], .012, .016, STEEL, round=.3, mirror="x", repeat=lin(nz=2, sz=.07)))

    def digit(n, base, yaw, angles, lens, w):
        """Segments curling down from `base` (angles in degrees below level), a round knuckle at every joint."""
        q, seg = (0, 0), []
        for i, (a, ln) in enumerate(zip(angles, lens)):
            p, q = q, (q[0]-ln*math.sin(math.radians(a)), q[1]+ln*math.cos(math.radians(a)))
            h = .054-.006*i
            seg += [box(f"seg{i}", [0, *lerp(p, q, .5)], [w, h*.9, ln-.024], HULL_L if i == 1 else HULL, rotate=[a, 0, 0], round=.18),
                    cyl(f"knuckle{i}", [0, *p], h*.6, w+.006, FRAME, axis="x", round=.15)]
        return grp(n, seg, at=list(base), rotate=[0, yaw, 0])

    for i, (x, yaw, curl, ln) in enumerate(((-.096, -9, (30, 78, 122), (.085, .068, .06)), (-.032, -3, (20, 66, 108), (.1, .08, .068)),
                                            (.032, 3, (10, 48, 88), (.106, .084, .07)), (.096, 10, (-4, 24, 56), (.098, .078, .066)))):
        H.append(digit(f"finger{i}", (x, .012, .69), yaw, curl, ln, .047))
    M.append(cyl("knuckle_rod", [0, .012, .69], .012, .262, STEEL, axis="x", round=.2))
    H.append(digit("thumb", (.155, -.025, .575), -24, (55, 14), (.11, .1), .056))
    H.append(box("thumb_root", [.135, -.012, .575], [.05, .07, .09], HULL, round=.2))
    M.append(cyl("thumb_pin", [.16, -.025, .575], .018, .075, STEEL, axis="x", round=.2))
    hose("lead", [(0, -.13, .3), (0, -.17, .39), (0, -.1, .5), (0, -.035, .575)], Ru, M, .018)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def eyes(low, high, H, F, M):
    for n, y, d in (("low", low, 1), ("high", high, -1)):
        H.append(eye(f"eye_{n}", .05, .11, at=(0, y, 0)))
        F.append(cyl(f"neck_{n}", [0, y+d*.1, 0], .064, .06, FRAME, round=.15))


def damper_plain():
    H, F, M, Ru, A = [], [], [], [], []
    eyes(.1, .78, H, F, M)
    M.append(cyl("rod", [0, .29, 0], .052, .28, STEEL))
    H.append(cyl("wiper", [0, .22, 0], .075, .045, HULL, round=.25))
    H.append(grp("barrel", [cyl("tube", [0, .52, 0], .112, .24, HULL, round=.04),
                            box("split", [0, .767, 0], [.5, .5, .5], DARK, mode="seam", blend=.006)]))
    H.append(cyl("cap_low", [0, .405, 0], .122, .045, HULL_L, round=.2))
    H.append(cyl("cap_high", [0, .638, 0], .122, .045, HULL_L, round=.2))
    F.append(cyl("gland", [0, .37, 0], .086, .03, FRAME, round=.15))
    F.append(cyl("head", [0, .675, 0], .095, .045, FRAME, round=.15))
    M.append(grp("rivets", [grp("ring", [cyl("rivet", [0, 0, 0], .013, .016, STEEL, axis="z", round=.4)], repeat=rad(6, .11, "y"))], at=[0, .522, 0], repeat=lin(ny=2, sy=.145)))
    H.append(cyl("valve_boss", [0, .485, .112], .032, .028, HULL_L, axis="z", round=.2))
    M.append(S("polygon", "valve_nut", [0, .485, .135], [.042, .024, .042], STEEL, points=6, axis="z"))
    M.append(cyl("valve_stem", [0, .485, .155], .011, .024, BRONZE, axis="z", round=.3))
    A.append(cyl("mark", [0, .576, 0], .114, .022, ACCENT))
    return layers(H=H, F=F, M=M, A=A)


def shock_coil_slim():
    H, F, M, Ru, A = [], [], [], [], []
    eyes(.1, .82, H, F, M)
    M.append(cyl("rod", [0, .27, 0], .032, .26, STEEL))
    H.append(cyl("rod_seat", [0, .2, 0], .062, .1, HULL, round=.12))
    H.append(cyl("body", [0, .395, 0], .056, .15, HULL_L, round=.08))
    F.append(cyl("body_gland", [0, .317, 0], .066, .03, FRAME, round=.15))
    for n, y in (("low", .47), ("high", .69)):
        H.append(cyl(f"collar_{n}", [0, y, 0], .103, .035, HULL, round=.2))
    H.append(cyl("cap", [0, .723, 0], .07, .045, HULL_L, round=.15))
    M.append(cyl("core", [0, .58, 0], .036, .21, STEEL))
    turn = {"name": "turn", "preset": "torus", "at": [0, 0, 0], "major": .07, "minor": .015, "blend": .003, "color": ACCENT, "rotate": [0, 0, 6]}
    A.append(grp("coil", [turn], at=[0, .58, 0], repeat=lin(ny=5, sy=.042)))
    M.append(grp("adjuster", [cyl("ring", [0, 0, 0], .094, .034, STEEL, round=.1),
                             box("notch", [0, 0, 0], [.026, .1, .026], STEEL, mode="sub", repeat=rad(10, .094))], at=[0, .437, 0]))
    return layers(H=H, F=F, M=M, A=A)


def linear_rail():
    H, F, M, Ru, A = [], [], [], [], []
    o = -.06  # beam centre; end plate to the left, motor to the right
    H.append(grp("beam", [box("stock", [0, .125, 0], [1.2, .19, .2], HULL, round=.03),
                          box("channel", [0, .12, .1], [1.5, .09, .1], HULL_D, mode="sub", mirror="z"),
                          box("top_groove", [0, .22, .045], [1.5, .03, .025], HULL_D, mode="sub", mirror="z")], at=[o, 0, 0]))
    A.append(box("strip", [o, .12, .052], [1.18, .02, .012], BRONZE, mirror="z"))
    H.append(box("end_plate", [-.68, .125, 0], [.045, .23, .23], HULL_L, round=.12))
    M.append(cyl("end_bolts", [-.705, .125, .065], .018, .016, STEEL, axis="x", round=.3, mirror="z", repeat=lin(ny=2, sy=.13)))
    H.append(grp("motor", [box("case", [.615, .14, 0], [.17, .28, .25], HULL_L, round=.08),
                           box("fin", [.63, .28, 0], [.022, .05, .4], HULL_D, mode="sub", repeat=lin(nx=3, sx=.043)),
                           box("joint", [.74, .14, 0], [.34, .5, .5], DARK, mode="seam", blend=.006)]))
    F.append(cyl("motor_cap", [.712, .14, 0], .085, .03, FRAME, axis="x", round=.2))
    A.append(box("motor_mark", [.63, .2, .126], [.09, .025, .012], ACCENT))
    x = .3
    block = grp("block", [box("body", [x, .15, 0], [.23, .3, .3], HULL, round=.05),
                          box("chamfer", [x, .3, .15], [.4, .09, .09], HULL, mode="sub", rotate=[45, 0, 0], mirror="z"),
                          box("panel", [x, .14, .15], [.14, .19, .024], HULL_D, mode="sub", mirror="z")])
    face = grp("face", [cyl("boss", [x, .09, .14], .036, .024, HULL_L, axis="z", round=.2)], mirror="z")
    plate = grp("plate", [box("slab", [x, .315, 0], [.21, .034, .22], HULL_L, round=.15),
                          cyl("hole", [x+.068, .33, .072], .019, .04, DARK, mirror="z"),
                          cyl("hole_in", [x-.068, .33, .072], .019, .04, DARK, mirror="z")])
    plate["children"][1]["mode"] = plate["children"][2]["mode"] = "sub"
    H.append(grp("carriages", [grp("pair", [block, face, plate], mirror="x")], at=[o, 0, 0]))
    # drag chain: tray on the beam side, lower run, half loop, upper run back to the right carriage
    z = .19
    H.append(box("tray", [.16, .018, .14], [.68, .02, .13], FRAME))
    Ru.append(box("chain_low", [.21, .045, z], [.54, .022, .03], RUBBER))
    Ru.append(box("link_low", [.21, .045, z], [.042, .038, .046], RUBBER, round=.15, repeat=lin(nx=11, sx=.05)))
    Ru.append(grp("loop", [cyl("outer", [0, 0, 0], .079, .046, RUBBER, axis="z"), cyl("inner", [0, 0, 0], .041, .1, RUBBER, axis="z", mode="sub"),
                           box("half", [.1, 0, 0], [.2, .3, .2], RUBBER, mode="intersect")], at=[.47, .105, z]))
    Ru.append(box("chain_up", [.37, .165, z], [.22, .022, .03], RUBBER))
    Ru.append(box("link_up", [.37, .165, z], [.042, .038, .046], RUBBER, round=.15, repeat=lin(nx=4, sx=.05)))
    F.append(box("chain_bracket", [.27, .165, .165], [.05, .05, .08], FRAME, round=.15))
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


ABOUT = {
    "arm_gripper": "Wall or hull mounted robot arm with a two-finger gripper, for handling. Square bolted flange on z = 0, turret drum, shoulder fork, tapered boxed upper arm and forearm, disc hubs at shoulder, elbow and wrist, a ram inside the elbow, one cable from a turret gland to a forearm gland. Moves in y-z.",
    "arm_welder": "Welding arm of the same family: flange on z = 0, same joints and links, slim torch wrist with a bent bronze tip and a lead from the forearm to the torch. Moves in y-z.",
    "hand_robot": "Mechanical hand on a cuffed forearm: bolted round flange on z = 0, windowed cuff, pinned wrist fork, palm plate, four three-segment fingers and a two-segment thumb curled to grip, tendon lead under the wrist.",
    "damper_plain": "Plain damper: eye, chromed rod, wiper and gland, smooth riveted barrel with end caps, eye. Stands on the lower eye; pins along x.",
    "shock_coil_slim": "Slim coil-over: eyes, long rod, damper body, short spring between two collars near the top. Stands on the lower eye; pins along x.",
    "linear_rail": "Linear rail: grooved beam along x with end stops and two clamped sliding blocks carrying top mounting screws. Sits on y = 0; mounts by the beam underside.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": globals()[i]()}, open(out, "w"), indent=1)
        print(i, out.name)
