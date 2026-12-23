"""Form-rule rework (copy of sk_13.py): arm links, housings and eyes are one-piece castings, tool-standard wrist discs, no colour marks.
scifi_kitbash actuators, batch 13. Arms and hand: flange on z = 0, reaching +z, joints pinned along x, move in y-z.
Dampers stand on the lower eye; the rail lies along x on y = 0. Run: python tools/designs/sk_r13.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, grp, lin, rad
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, BRONZE, ACCENT, WHITE, bolt, clip_plate, eye
from sk_06 import ang, dist, lerp, lug, pin, piston as _piston, hose, layers

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/actuators"


def piston(a, b, r, H, M, A, **k):
    _piston(a, b, r, H, M, [], **k)  # no colour mark on the barrel


def link(n, p, q, w, d_end, d_mid, c, ends=(), pocket=True):
    """One cast link p -> q: waisted web (deep d_end at the pins, d_mid half way); `ends` are bosses, ears and slots in the
    link's own frame (z along the link, pins at z = -+length/2)."""
    ln = dist(p, q); m = lerp(p, q, .5); s = (d_end-d_mid)/2; R = ((ln/2)**2+s*s)/(2*s)
    kids = [box("stock", [0, 0, 0], [w, d_end, ln], c, round=.25),
            cyl("waist", [0, d_mid/2+R, 0], R, w+.1, c, axis="x", mode="sub", mirror="y"), *ends]
    if pocket: kids.append(box("recess", [w/2, 0, 0], [.022, d_mid*.45, ln*.3], c, mode="sub", round=.45, mirror="x"))
    return grp(n, kids, at=[0, m[0], m[1]], rotate=[ang(p, q), 0, 0])


def tool_disc(n, z0, c, bolts=None):
    """Tool standard disc: dia .36 x .04 from z0 to z0 + .04, 8 holes on a .29 circle; `bolts`: list to put heads on its +z face."""
    if bolts is not None:
        bolts.append(grp(n+"_bolts", [cyl("nut", [0, 0, z0+.046], .02, .018, STEEL, axis="z", round=.25)], repeat=rad(8, .145, "z")))
    return grp(n, [cyl("disc", [0, 0, z0+.02], .18, .04, c, axis="z", round=.06),
                   grp("holes", [cyl("hole", [0, 0, z0+.02], .015, .1, c, axis="z")], repeat=rad(8, .145, "z"), mode="sub")])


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

def wrist(place, H, F):
    """Arm side of the wrist: neck filleted into the arm's tool disc (z .075 to .115)."""
    d = tool_disc("arm_disc", .075, FRAME)
    F.append(grp("wrist_neck", [cyl("neck", [0, 0, .062], .056, .056, FRAME, axis="z"), {**d, "blend": .01}], **place))


def arm(E, W, upper, welder=False):
    H, F, M, Ru, A = [], [], [], [], []
    Sh = (0, .34)
    H.append(clip_plate("base", .46, .46, .06, .08, HULL, bevel=.015))
    M.append(bolt("base_bolts", (.165, .165, .06), .024, mirror="xy"))
    F.append(cyl("race", [0, 0, .09], .17, .07, FRAME, axis="z", round=.08))
    F.append(cyl("gap", [0, 0, .13], .15, .03, DARK, axis="z"))
    H.append(grp("shoulder", [cyl("turret", [0, 0, .175], .175, .07, HULL, axis="z", round=.2),
                              grp("cheeks", [lug("cheek", (0, .19), Sh, .056, .23, HULL, x=.108, rq=.118)], mirror="x", blend=.022)]))
    # elbow ram inside the bend; its ears are cast into the links
    a0, a = lerp(Sh, E, .44), side(Sh, E, .44, -.15)
    b0, b = lerp(E, W, .5), side(E, W, .5, -.12)
    ears = lambda nm, p, q: grp(nm, [grp("pair", [lug("ear", p, q, .032, .07, HULL, x=.04)], mirror="x")], blend=.014)
    l = dist(Sh, E)/2
    up = link("link", Sh, E, .14, .2, .12, upper, ends=[
        cyl("boss_shoulder", [0, 0, -l], .1, .158, upper, axis="x", round=.08, blend=.022),
        cyl("boss_elbow", [0, 0, l], .085, .154, upper, axis="x", round=.08, blend=.022)])
    H.append(grp("upper", [up, {**ears("ear_low", a0, a), "children": [grp("pair", [lug("ear", a0, a, .032, .07, upper, x=.04)], mirror="x")]}]))
    l = dist(E, W)/2
    fore = link("link", E, W, .17, .16, .095, HULL_L, ends=[
        box("elbow_slot", [0, 0, -l], [.152, .3, .2], HULL_L, mode="sub"),
        cyl("cheek_eye", [.101, 0, -l], .094, .05, HULL_L, axis="x", round=.08, mirror="x", blend=.018),
        box("cheek_arm", [.101, 0, -l+.09], [.05, .14, .18], HULL_L, round=.3, mirror="x", blend=.018),
        cyl("boss_wrist", [0, 0, l], .074, .17, HULL_L, axis="x", round=.08, blend=.018),
        box("wrist_slot", [0, 0, l], [.104, .2, .17], HULL_L, mode="sub")])
    H.append(grp("fore", [fore, {**ears("ear_high", b0, b), "children": [grp("pair", [lug("ear", b0, b, .032, .07, HULL_L, x=.04)], mirror="x")]}]))
    H.append(hub("shoulder_hub", Sh, .122, .134))
    H.append(hub("elbow_hub", E, .097, .124, .04))
    F.append(cyl("wrist_drum", [0, *W], .06, .11, FRAME, axis="x", round=.1))
    H.append(hub("wrist_hub", W, .072, .083, .032))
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
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    wrist(place, H, F)
    k = lambda y, z: (y*1.34, .167+(z-.1)*1.34)  # hand a third larger than the neck; .167 clears the two discs
    def seg(n, p, q, w, h, c):
        l = dist(p, q)/2; m = lerp(p, q, .5)
        return grp(n, [box("web", [0, 0, 0], [w*.85, h*.66, 2*l], c, round=.2),
                       cyl("end_p", [0, 0, -l], h*.6, w, c, axis="x", round=.1, blend=.012),
                       cyl("end_q", [0, 0, l], h*.5, w, c, axis="x", round=.1, blend=.012)], at=[0, *m], rotate=[ang(p, q), 0, 0])
    finger = grp("finger", [seg("prox", k(.065, .175), k(.135, .255), .094, .075, HULL),
                            seg("dist", k(.135, .255), k(.072, .37), .086, .062, HULL_L),
                            box("pad", [0, *k(.051, .365)], [.098, .044, .11], RUBBER, round=.12)], mirror="y")
    ky, kz = k(.065, .175)
    d = tool_disc("tool_disc", .115, HULL, M)
    M[-1].update(place)
    H.append(grp("gripper", [d, box("palm", [0, 0, .202], [.188, .21, .11], HULL, round=.25, blend=.014),
                             cyl("ears", [0, ky, kz], .046, .188, HULL, axis="x", round=.1, mirror="y", blend=.018),
                             box("jaw_slot", [0, 0, .29], [.12, .11, .09], HULL, mode="sub", round=.2),
                             box("cover", [0, 0, .2], [.3, .1, .06], DARK, mode="seam", blend=.005, round=.3)], **place))
    H.append(grp("fingers", [finger], **place))
    M.append(grp("knuckles", [cyl("pin", [0, ky, kz], .024, .22, STEEL, axis="x", round=.2, mirror="y"),
                              cyl("mid", [0, *k(.135, .255)], .022, .12, STEEL, axis="x", round=.2, mirror="y")], **place))
    return layers(H=H, F=F, M=M, Ru=Ru)


def arm_welder():
    E, W, T = (.6, .62), (.4, 1.08), (.1, 1.16)
    H, F, M, Ru, A = arm(E, W, HULL_L, welder=True)
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    wrist(place, H, F)
    d = tool_disc("tool_disc", .115, HULL, M)
    M[-1].update(place)
    H.append(grp("torch", [d, box("body", [0, 0, .22], [.14, .15, .14], HULL, round=.18, blend=.016),
                           cyl("nose", [0, 0, .29], .058, .03, HULL, axis="z", round=.1, blend=.014),
                           cyl("shroud", [0, 0, .32], .052, .045, HULL, axis="z", round=.1),
                           box("panel", [.072, 0, .22], [.02, .08, .08], HULL, mode="sub", round=.4)], **place))
    F.append(grp("torch_collar", [cyl("collar", [0, 0, .353], .046, .026, FRAME, axis="z", round=.15)], **place))
    M.append(grp("nozzle", [cyl("cup", [0, 0, .40], .044, .08, STEEL, axis="z", round=.1),
                            cyl("bore", [0, 0, .44], .03, .08, DARK, axis="z", mode="sub"),
                            cyl("tip", [0, 0, .43], .016, .08, BRONZE, axis="z"),
                            cyl("wire", [0, 0, .485], .009, .05, BRONZE, axis="z", round=.3)], **place))
    # wire feeder box on top of the forearm; the turret cable ends in it, the torch lead leaves it
    H.append(grp("feeder", [box("case", [0, .105, -.05], [.17, .11, .2], HULL, round=.2),
                            box("lid", [0, .185, -.05], [.3, .09, .15], DARK, mode="seam", blend=.006, round=.3),
                            cyl("spool", [.09, .11, -.05], .056, .03, FRAME, axis="x", round=.2),
                            cyl("spool_hub", [.108, .11, -.05], .022, .02, STEEL, axis="x", round=.2)],
                 at=[0, *lerp(E, W, .5)], rotate=[ang(E, W), 0, 0]))
    f = tool_frame(W, T)
    pts = [side(E, W, .7, .1), side(E, W, .86, .09), f(.19, -.05), f(.235, .08), f(.19, .2), f(.065, .23)]
    hose("lead", [(.045, *q) for q in pts], Ru, M, .017)
    F.append(clip("clip_lead", E, W, .86, .072))
    return layers(H=H, F=F, M=M, Ru=Ru)


def hand_robot():
    H, F, M, Ru, A = [], [], [], [], []
    nuts = []
    d = tool_disc("flange", 0, HULL, nuts)
    d["children"].append(cyl("socket", [0, 0, 0], .062, .05, DARK, axis="z", mode="sub"))
    M += nuts
    F.append(cyl("connector", [0, 0, .016], .043, .026, FRAME, axis="z"))
    M.append(grp("contacts", [cyl("contact", [0, 0, .004], .008, .008, BRONZE, axis="z")], repeat=rad(5, .022, "z")))
    cuff = lathe("cuff", [0, 0, .22], [[.114, -.19], [.104, -.14], [.114, -.08], [.132, 0], [.132, .08], [.118, .13], [.098, .19]], HULL, rotate=[90, 0, 0])
    H.append(grp("forearm", [d, {**cuff, "blend": .012},
                             cyl("shoulder", [0, 0, .385], .112, .05, HULL, axis="z", round=.08, blend=.012),
                             box("window", [.14, 0, .22], [.06, .1, .18], HULL, mode="sub", round=.5, mirror="x"),
                             cyl("gland_boss", [0, -.122, .285], .034, .05, HULL, axis="z", round=.15, blend=.012),
                             grp("hatch", [box("main", [0, .14, .2], [.13, .1, .19], HULL, round=.25),
                                           box("tab", [0, .14, .31], [.07, .1, .07], HULL, round=.25)], mode="seam", blend=.006)]))
    M.append(grp("hatch_screws", [cyl("screw", [.042, .128, .135], .01, .016, STEEL, round=.3, mirror="x", repeat=lin(nz=2, sz=.13))]))
    F.append(box("window_bar", [.108, 0, .22], [.02, .028, .2], FRAME, mirror="x"))
    F.append(cyl("wrist_ring", [0, 0, .425], .11, .035, FRAME, axis="z", round=.1))
    F.append(cyl("wrist_bellows", [0, 0, .452], .085, .04, RUBBER, axis="z", round=.2))
    H.append(grp("wrist_fork", [cyl("base", [0, 0, .478], .096, .028, HULL, axis="z", round=.1),
                                grp("cheeks", [lug("cheek", (0, .47), (0, .52), .035, .1, HULL, x=.09)], mirror="x", blend=.014)]))
    F.append(cyl("wrist_block", [0, 0, .52], .045, .15, FRAME, axis="x"))
    M.extend(pin("wrist_pin", (0, .52), .022, .108))
    H.append(grp("palm", [box("plate", [0, .008, .605], [.256, .09, .14], HULL, round=.3),
                          box("neck", [0, 0, .545], [.14, .066, .07], HULL, round=.2, blend=.016),
                          cyl("knuckle_bar", [0, .012, .665], .03, .25, HULL, axis="x", round=.2, blend=.016),
                          box("thumb_root", [.135, -.012, .575], [.05, .07, .09], HULL, round=.3, blend=.02),
                          box("cover_seat", [0, .056, .59], [.19, .03, .1], HULL, round=.25, blend=.008)]))
    M.append(cyl("cover_screws", [.074, .072, .59], .011, .014, STEEL, round=.3, mirror="x", repeat=lin(nz=2, sz=.066)))
    F.append(box("cable_clip", [0, -.14, .425], [.05, .08, .03], FRAME, round=.2))

    def digit(n, base, yaw, angles, lens, w):
        """Segments curling down from `base` (angles in degrees below level), a round knuckle at every joint."""
        q, seg = (0, 0), []
        for i, (a, ln) in enumerate(zip(angles, lens)):
            p, q = q, (q[0]-ln*math.sin(math.radians(a)), q[1]+ln*math.cos(math.radians(a)))
            h = .054-.006*i
            c = HULL_L if i == 1 else HULL; u = ((q[0]-p[0])/ln, (q[1]-p[1])/ln); at = lambda t: (p[0]+u[0]*t, p[1]+u[1]*t)
            seg += [grp(f"seg{i}", [box("web", [0, *lerp(p, q, .5)], [w*.84, h*.66, ln-.02], c, rotate=[a, 0, 0], round=.25),
                                    cyl("end_p", [0, *at(.02)], h*.47, w, c, axis="x", round=.1, blend=.01),
                                    cyl("end_q", [0, *at(ln-.02)], h*.44, w, c, axis="x", round=.1, blend=.01)]),
                    cyl(f"knuckle{i}", [0, *p], h*.6, w+.006, FRAME, axis="x", round=.15)]
        return grp(n, seg, at=list(base), rotate=[0, yaw, 0])

    for i, (x, yaw, curl, ln) in enumerate(((-.096, -9, (30, 78, 122), (.085, .068, .06)), (-.032, -3, (20, 66, 108), (.1, .08, .068)),
                                            (.032, 3, (10, 48, 88), (.106, .084, .07)), (.096, 10, (-4, 24, 56), (.098, .078, .066)))):
        H.append(digit(f"finger{i}", (x, .012, .69), yaw, curl, ln, .047))
    M.append(cyl("knuckle_rod", [0, .012, .69], .012, .262, STEEL, axis="x", round=.2))
    H.append(digit("thumb", (.155, -.025, .575), -24, (55, 14), (.11, .1), .056))
    M.append(cyl("thumb_pin", [.16, -.025, .575], .018, .075, STEEL, axis="x", round=.2))
    hose("lead", [(0, -.135, .315), (0, -.165, .42), (0, -.1, .5), (0, -.035, .575)], Ru, M, .018)
    return layers(H=H, F=F, M=M, Ru=Ru)


def eye_cast(n, y, d, extra, c=HULL):
    """Eye drum, neck and whatever grows from it in one casting; cap and pin separate. d: +1 the body is above, -1 below."""
    return grp(n, [cyl("drum", [0, y, 0], .1, .11, c, axis="x", round=.14),
                   cyl("neck", [0, y+d*.1, 0], .058, .07, c, blend=.022), *extra])


def eye_pins(y, F, M):
    F.append(cyl("eye_cap", [0, y, 0], .072, .12, FRAME, axis="x", round=.1))
    M.append(cyl("eye_pin", [0, y, 0], .04, .13, STEEL, axis="x", round=.2))


def damper_plain():
    H, F, M = [], [], []
    for y in (.1, .78): eye_pins(y, F, M)
    H.append(eye_cast("eye_low", .1, 1, [cyl("rod_boss", [0, .2, 0], .072, .04, HULL, round=.15, blend=.016)]))
    M.append(cyl("rod", [0, .29, 0], .052, .28, STEEL))
    F.append(cyl("wiper", [0, .228, 0], .07, .034, FRAME, round=.25))
    F.append(cyl("gland", [0, .375, 0], .09, .035, FRAME, round=.15))
    H.append(cyl("cap_low", [0, .41, 0], .122, .045, HULL_L, round=.15))
    # barrel, head and upper eye welded into one piece
    H.append(eye_cast("barrel", .78, -1, [
        cyl("tube", [0, .53, 0], .106, .22, HULL, round=.03),
        cyl("shoulder", [0, .628, 0], .122, .042, HULL, round=.1, blend=.004),
        lathe("dome", [0, .675, 0], [[.112, -.03], [.102, -.008], [.078, .014], [.06, .035]], HULL, blend=.012),
        cyl("valve_boss", [0, .485, .105], .034, .034, HULL, axis="z", round=.15, blend=.012)]))
    M.append(grp("bolts", [cyl("bolt", [0, 0, 0], .012, .016, STEEL, round=.4)], at=[0, .435, 0], repeat=rad(6, .109, "y")))
    M.append(S("polygon", "valve_nut", [0, .485, .133], [.042, .024, .042], STEEL, points=6, axis="z"))
    M.append(cyl("valve_stem", [0, .485, .153], .011, .024, BRONZE, axis="z", round=.3))
    return layers(H=H, F=F, M=M)


def shock_coil_slim():
    H, F, M = [], [], []
    for y in (.1, .82): eye_pins(y, F, M)
    H.append(eye_cast("eye_low", .1, 1, [lathe("seat", [0, .215, 0], [[.052, -.045], [.052, -.015], [.064, .012], [.064, .035]], HULL, blend=.012)]))
    M.append(cyl("rod", [0, .27, 0], .032, .26, STEEL))
    F.append(cyl("body_gland", [0, .318, 0], .068, .032, FRAME, round=.15))
    H.append(grp("body", [cyl("tube", [0, .395, 0], .056, .15, HULL_L, round=.04),
                          cyl("foot", [0, .34, 0], .066, .022, HULL_L, round=.1, blend=.01),
                          cyl("collar_low", [0, .47, 0], .103, .035, HULL_L, round=.15, blend=.016)]))
    H.append(eye_cast("cap", .82, -1, [
        cyl("collar", [0, .69, 0], .103, .035, HULL, round=.15),
        lathe("swell", [0, .722, 0], [[.082, -.02], [.066, -.002], [.058, .02]], HULL, blend=.012)]))
    M.append(cyl("core", [0, .58, 0], .036, .21, STEEL))
    turn = {"name": "turn", "preset": "torus", "at": [0, 0, 0], "major": .07, "minor": .015, "blend": .003, "color": FRAME, "rotate": [0, 0, 6]}
    M.append(grp("coil", [turn], at=[0, .58, 0], repeat=lin(ny=5, sy=.042)))
    M.append(grp("adjuster", [cyl("ring", [0, 0, 0], .094, .034, STEEL, round=.1),
                             box("notch", [0, 0, 0], [.026, .1, .026], STEEL, mode="sub", repeat=rad(10, .094))], at=[0, .437, 0]))
    return layers(H=H, F=F, M=M)


def linear_rail():
    H, F, M, Ru, A = [], [], [], [], []
    o = -.06  # beam centre; end plate to the left, motor to the right
    H.append(grp("beam", [box("stock", [0, .125, 0], [1.2, .19, .2], HULL, round=.03),
                          box("channel", [0, .12, .1], [1.5, .09, .1], HULL_D, mode="sub", mirror="z"),
                          box("top_groove", [0, .22, .045], [1.5, .03, .025], HULL_D, mode="sub", mirror="z")], at=[o, 0, 0]))
    H.append(grp("end_stop", [box("plate", [-.68, .125, 0], [.045, .23, .23], HULL_L, round=.2),
                              cyl("buffer_boss", [-.65, .125, 0], .05, .04, HULL_L, axis="x", round=.1, blend=.012)]))
    F.append(cyl("buffer", [-.62, .125, 0], .03, .028, RUBBER, axis="x", round=.3))
    M.append(cyl("end_bolts", [-.705, .125, .065], .018, .016, STEEL, axis="x", round=.3, mirror="z", repeat=lin(ny=2, sy=.13)))
    H.append(grp("motor", [box("case", [.62, .14, 0], [.16, .28, .25], HULL_L, round=.25),
                           box("foot", [.545, .12, 0], [.05, .22, .22], HULL_L, round=.15, blend=.02),
                           cyl("cap_boss", [.695, .14, 0], .1, .035, HULL_L, axis="x", round=.1, blend=.016),
                           box("fin", [.63, .28, 0], [.022, .05, .4], HULL_L, mode="sub", repeat=lin(nx=3, sx=.043)),
                           cyl("gland_boss", [.62, .09, .128], .03, .03, HULL_L, axis="z", round=.15, blend=.01)]))
    F.append(cyl("motor_cap", [.722, .14, 0], .075, .026, FRAME, axis="x", round=.2))
    hose("motor_lead", [(.62, .09, .14), (.62, .09, .185), (.57, .14, .2), (.49, .165, .19)], Ru, M, .013)
    x = .3
    block = grp("block", [box("body", [x, .15, 0], [.23, .3, .3], HULL, round=.14),
                          box("chamfer", [x, .3, .15], [.4, .09, .09], HULL, mode="sub", rotate=[45, 0, 0], mirror="z"),
                          box("plate", [x, .315, 0], [.215, .034, .225], HULL, round=.12, blend=.016),
                          box("panel", [x, .14, .15], [.14, .17, .024], HULL, mode="sub", round=.5, mirror="z"),
                          cyl("boss", [x, .14, .138], .042, .024, HULL, axis="z", round=.15, mirror="z", blend=.01),
                          grp("holes", [cyl("hole", [x+.068, .33, .072], .019, .04, DARK, mirror="z"),
                                        cyl("hole_in", [x-.068, .33, .072], .019, .04, DARK, mirror="z")], mode="sub")])
    M.append(grp("nipples", [grp("pair", [cyl("nipple", [x, .14, .157], .015, .022, STEEL, axis="z", round=.3, mirror="z")], mirror="x")], at=[o, 0, 0]))
    H.append(grp("carriages", [grp("pair", [block], mirror="x")], at=[o, 0, 0]))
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
    return layers(H=H, F=F, M=M, Ru=Ru)


ABOUT = {
    "arm_gripper": "Wall or hull mounted robot arm with a two-finger gripper, for handling. Square bolted flange on z = 0, turret cast with its shoulder clevis, one-piece waisted upper arm and forked forearm with ram ears, disc hubs at shoulder, elbow and wrist, a ram inside the elbow, one cable from a turret gland to a forearm gland. The wrist carries a tool-standard disc (dia .36) with the gripper bolted to it. Moves in y-z.",
    "arm_welder": "Welding arm of the same family: flange on z = 0, same joints and links, tool-standard wrist disc (dia .36) carrying a cast torch with a bronze tip and a lead from the forearm round the disc to the torch. Moves in y-z.",
    "hand_robot": "Mechanical hand on a cuffed forearm: tool-standard disc (dia .36, 8 holes) on z = 0, swelling windowed cuff with a hatch, pinned wrist fork, palm plate, four three-segment fingers and a two-segment thumb curled to grip, tendon lead under the wrist.",
    "damper_plain": "Plain damper: eye, chromed rod, wiper and gland, bolted gland cap, barrel welded to its head and upper eye. Stands on the lower eye; pins along x.",
    "shock_coil_slim": "Slim coil-over: eyes, long rod, damper body, short spring between two collars near the top. Stands on the lower eye; pins along x.",
    "linear_rail": "Linear rail: grooved beam along x with a buffered end stop, cast motor housing and two cast carriages with tapped top plates. Sits on y = 0; mounts by the beam underside.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": globals()[i]()}, open(out, "w"), indent=1)
        print(i, out.name)
