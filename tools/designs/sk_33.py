"""scifi_kitbash actuators, batch 33: forged links, cylinders, hinge, rotary joint. Run: python tools/designs/sk_33.py [id ...]
Kit sizes (from damper_plain): pin dia .08 along x, eye drum dia .20 x .11; a fork has a .12 gap, cheeks .05 (x .06 to .11).
Sunk pockets are smaller copies of the shape they sit on, so every line is parallel to an edge or concentric with a hub."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, grp, lin, rad, lathe
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, BRONZE, bolt
from sk_06 import ang, dist, lerp, pin, layers

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/actuators"


def bar(n, p, q, r0, r1, w, c, x=0, **k):
    """Flat bar with round ends, pin p -> q = (y, z), end radii r0 / r1, thickness w: straight tangent sides."""
    L_ = dist(p, q); f = math.asin((r0-r1)/L_); R = max(r0, r1); o = (r0*math.cos(f)+r1*math.cos(f))/2+.3*math.cos(f); m = lerp(p, q, .5)
    kids = [box("web", [0, 0, 0], [w, 2*R, L_], c),
            box("side", [0, o, (r0+r1)/2*math.sin(f)], [w+.1, .6, L_+2*R], c, mode="sub", rotate=[math.degrees(f), 0, 0], mirror="y"),
            cyl("end_p", [0, 0, -L_/2], r0, w, c, axis="x"), cyl("end_q", [0, 0, L_/2], r1, w, c, axis="x")]
    return grp(n, kids, at=[x, m[0], m[1]], rotate=[ang(p, q), 0, 0], **k)


def pocket(n, p, q, r0, r1, x, c, m=.028, hp=0, hq=0, depth=.015, clear=()):
    """Sunk field on the face at +x (and -x) of a bar: the bar shrunk by m, kept `hp` / `hq` clear of the pins (concentric)."""
    kids = [bar("field", p, q, r0-m, r1-m, depth*2, c, x=x)]
    kids += [cyl("clear", [x, e[0], e[1]], h, .2, c, axis="x", mode="sub") for e, h in ((p, hp), (q, hq), *clear) if h]
    return grp(n, [grp("one", kids)], mode="sub", blend=0, mirror="x")


def hub(n, p, r, x0, x1, c, **k):
    """Boss on a pin, from x0 to x1, both sides."""
    return cyl(n, [(x0+x1)/2, p[0], p[1]], r, x1-x0, c, axis="x", mirror="x", round=.08, **k)


def pins(n, p, half, M, F, bush=True):
    """Kit pin (dia .08) through cheeks whose outer faces are at x = +-half, with a bush in the .12 gap."""
    M += pin(n, p, .04, half)
    if bush: F.append(cyl(n+"_bush", [0, p[0], p[1]], .06, .122, FRAME, axis="x", round=.1))


def eye(n, p, H, F, M, extra=(), c=HULL):
    """The damper's eye: drum .20 x .11, cap, pin; `extra` is cast with it."""
    y, z = p
    H.append(grp(n, [cyl("drum", [0, y, z], .1, .11, c, axis="x", round=.14), *extra]))
    F.append(cyl(n+"_cap", [0, y, z], .072, .12, FRAME, axis="x", round=.1))
    M.append(cyl(n+"_pin", [0, y, z], .04, .135, STEEL, axis="x", round=.2))


def fork(n, y, d, H, F, M, extra=(), c=HULL):
    """Forked end on the pin at height y, body on side d (+1 above, -1 below); `extra` is cast with it."""
    b = y+d*.14
    H.append(grp(n, [grp("cheeks", [bar("cheek", (y, 0), (b, 0), .085, .1, .05, c, x=.085)], mirror="x"),
                     box("bridge", [0, b, 0], [.22, .07, .19], c, round=.15, blend=.016),
                     cyl("boss", [.11, y, 0], .062, .016, c, axis="x", round=.1, blend=.006, mirror="x"), *extra]))
    pins(n, (y, 0), .118, M, F)


def cylinder_plain():
    H, F, M = [], [], []
    fork("fork_low", .1, 1, H, F, M, [cyl("neck", [0, .29, 0], .065, .05, HULL, blend=.016)])
    M.append(cyl("rod", [0, .41, 0], .045, .26, STEEL))
    M.append(S("polygon", "jam_nut", [0, .325, 0], [.14, .03, .14], STEEL, points=6))
    F.append(cyl("wiper", [0, .488, 0], .066, .035, FRAME, round=.2))
    for n, y, extra in (("gland_block", .56, [cyl("gland", [0, .505, 0], .085, .03, HULL, round=.1, blend=.008)]),
                        ("cap_block", .98, [])):
        kids = [box("block", [0, y, 0], [.28, .12, .28], HULL, round=.06),
                box("corner", [.14, y, .14], [.06, .2, .06], HULL, mode="sub", rotate=[0, 45, 0], mirror="xz"),
                box("field", [0, y, .14], [.13, .056, .02], HULL, mode="sub", round=.3),
                box("field_x", [.14, y, 0], [.02, .056, .13], HULL, mode="sub", round=.3, mirror="x"),
                cyl("port", [0, y, -.148], .042, .03, HULL, axis="z", round=.1, blend=.008),
                cyl("port_hole", [0, y, -.16], .022, .06, DARK, axis="z", mode="sub"), *extra]
        H.append(grp(n, kids))
    F.append(box("tube", [0, .77, 0], [.2, .32, .2], FRAME, round=.0))
    H.append(box("barrel", [0, .77, 0], [.21, .28, .21], HULL_L, round=.0))
    H[-1] = grp("barrel", [H[-1], box("edge", [.105, .77, .105], [.07, .5, .07], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="xz", blend=.02)])
    M.append(grp("tie_rods", [cyl("tie", [.108, .77, .108], .016, .52, STEEL, mirror="xz"),
                              S("polygon", "nut_top", [.108, 1.052, .108], [.052, .028, .052], STEEL, points=6, mirror="xz"),
                              S("polygon", "nut_low", [.108, .488, .108], [.052, .028, .052], STEEL, points=6, mirror="xz")]))
    eye("eye_high", (1.16, 0), H, F, M, [cyl("neck", [0, 1.07, 0], .06, .08, HULL, blend=.022),
                                        cyl("seat", [0, 1.043, 0], .085, .022, HULL, round=.15, blend=.008)])
    return layers(H=H, F=F, M=M)


def cylinder_heavy():
    H, F, M = [], [], []
    fork("fork_low", .1, 1, H, F, M, [cyl("neck", [0, .295, 0], .075, .06, HULL, blend=.018)])
    M.append(cyl("rod", [0, .37, 0], .055, .14, STEEL))
    # lower gland with the side-rod lugs, one forging
    H.append(grp("gland", [cyl("body", [0, .45, 0], .132, .11, HULL, round=.08),
                           cyl("nose", [0, .385, 0], .095, .04, HULL, round=.15, blend=.012),
                           box("lug", [.15, .46, 0], [.1, .07, .1], HULL, round=.25, mirror="x", blend=.02),
                           cyl("lug_boss", [.18, .46, 0], .055, .08, HULL, round=.1, mirror="x", blend=.012)]))
    H.append(grp("barrel", [cyl("tube", [0, .65, 0], .115, .34, HULL_L),
                            cyl("band", [0, .66, 0], .128, .06, HULL_L, round=.1, blend=.008),
                            box("clamp", [0, .66, .125], [.11, .08, .05], HULL_L, round=.2, blend=.012)]))
    F.append(cyl("weld_ring", [0, .51, 0], .122, .03, FRAME, round=.15))
    M.append(bolt("clamp_bolts", (.032, .66, .15), .016, mirror="x"))
    # armoured head: clipped block; raised field is the same outline, smaller
    def plate(n, w, h, d, ch, y, c, **k):
        s = ch*2**.5
        return [box(n, [0, y, 0], [w, h, d], c, round=.05, **k), box(n+"_clip", [w/2, y+h/2, 0], [s, s, d+.1], c, mode="sub", rotate=[0, 0, 45], mirror="x"),
                box(n+"_clip_low", [w/2, y-h/2, 0], [s, s, d+.1], c, mode="sub", rotate=[0, 0, 45], mirror="x")]
    H.append(grp("head", [*plate("block", .46, .19, .28, .05, .875, HULL),
                          grp("raised", plate("field", .36, .12, .31, .032, .875, HULL), blend=.006),
                          box("cap_step", [0, .975, 0], [.24, .03, .24], HULL, round=.2, blend=.014)]))
    M.append(cyl("side_rod", [.18, .64, 0], .032, .4, STEEL, mirror="x"))
    M.append(grp("rod_nuts", [S("polygon", "nut", [.18, .41, 0], [.085, .045, .085], STEEL, points=6, mirror="x")]))
    M.append(bolt("head_bolts", (.135, .875, .155), .018, mirror="x"))
    M.append(bolt("head_bolts_back", (.135, .875, -.175), .018, mirror="x"))
    fork("fork_high", 1.16, -1, H, F, M, [cyl("neck", [0, .99, 0], .085, .08, HULL, blend=.018)])
    return layers(H=H, F=F, M=M)


def hinge_heavy():
    H, F, M = [], [], []
    P, R = (.28, .26), .1
    k = P[0]+P[1]+R*2**.5      # the 45 degree edge y + z = k, tangent to the pin boss
    def slope(n, d, c, x=0):   # removes what lies above y + z = k - d
        o = (k-d)/2+.3/2**.5
        return box(n, [x, o, o], [.3, .6, 1.2], c, mode="sub", rotate=[45, 0, 0])
    cheek = [box("web", [.085, .27, .24], [.05, .48, .44], HULL), slope("edge", 0, HULL, .085),
             cyl("boss", [.085, P[0], P[1]], R, .05, HULL, axis="x")]
    body = [box("back", [0, .28, .035], [.5, .56, .07], HULL, round=.0),
            box("base", [0, .035, .25], [.5, .07, .5], HULL, round=.0),
            box("back_clip", [.25, .56, .035], [.085, .085, .2], HULL, mode="sub", rotate=[0, 0, 45], mirror="x"),
            box("base_clip", [.25, .035, .5], [.085, .2, .085], HULL, mode="sub", rotate=[0, 45, 0], mirror="x"),
            grp("cheeks", [grp("one", cheek)], mirror="x", blend=.022),
            cyl("boss_out", [.115, P[0], P[1]], .064, .018, HULL, axis="x", round=.1, mirror="x", blend=.008),
            # sunk triangle in each cheek: inset from the plates and the sloped edge, round the pin boss
            grp("field", [grp("one", [box("in", [.11, .29, .265], [.036, .37, .32], HULL_D), slope("edge", .05, HULL_D, .11)])],
                mode="sub", mirror="x"),
            cyl("pin_boss", [.098, P[0], P[1]], .084, .024, HULL, axis="x", mirror="x", blend=.012),
            # bolt seats: round counterbores
            cyl("seat_back", [.19, .47, .072], .036, .016, HULL, axis="z", mode="sub", mirror="x"),
            cyl("seat_back_low", [.19, .15, .072], .036, .016, HULL, axis="z", mode="sub", mirror="x"),
            cyl("seat_base", [.19, .072, .44], .036, .016, HULL, mode="sub", mirror="x"),
            cyl("seat_base_back", [.19, .072, .16], .036, .016, HULL, mode="sub", mirror="x")]
    H.append(grp("bracket", body))
    for n, at in (("b1", (.19, .47, .062)), ("b2", (.19, .15, .062))):
        M.append(bolt(n, at, .022, mirror="x"))
    for n, z in (("b3", .44), ("b4", .16)):
        M.append(grp(n, [cyl("head", [.19, .072, z], .022, .024, STEEL, round=.3),
                         S("polygon", "socket", [.19, .085, z], [.024, .02, .024], DARK, points=6, mode="sub")], mirror="x"))
    H.append(cyl("roller", [0, *P], .1, .115, HULL_L, axis="x", round=.14))
    F.append(cyl("roller_cap", [0, *P], .072, .122, FRAME, axis="x", round=.1))
    M += pin("pin", P, .04, .124)
    return layers(H=H, F=F, M=M)


def joint_rotary():
    H, F, M = [], [], []
    def zc(n, z0, z1, r, c, **k): return cyl(n, [0, 0, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    # back casing with its three ears (kit eye: .11 wide, pin .08), one casting
    ear = [bar("arm", (.17, .22), (.3, .08), .1, .078, .11, HULL), cyl("boss", [.058, .3, .08], .052, .016, HULL, axis="x", round=.15, mirror="x", blend=.006)]
    H.append(grp("casing", [zc("body", .17, .31, .245, HULL, round=.12),
                            zc("back_boss", .13, .19, .15, HULL, round=.15, blend=.02),
                            grp("ears", [grp("ear", ear, repeat=rad(3, 0, "z"))], blend=.024),
                            zc("back_hole", .1, .16, .07, HULL, mode="sub")]))
    M.append(grp("ear_pins", [grp("one", [cyl("pin", [0, .3, .08], .04, .145, STEEL, axis="x", round=.2)], repeat=rad(3, 0, "z"))]))
    F.append(zc("race", .3, .34, .225, DARK))
    F.append(zc("back_cap", .12, .15, .07, FRAME))
    # motor drum: a chamfered front rim; one sunk panel on the shell runs over the rim onto the face
    drum = grp("drum", [zc("shell", .33, .5, .28, HULL_L, round=.14),
                        zc("belt", .355, .385, .295, HULL_L, round=.2, blend=.006),
                        zc("seat", .47, .6, .205, HULL_L, mode="sub"),
                        grp("panels", [grp("one", [box("cut", [0, .28, .47], [.19, .09, .1], HULL_L), zc("keep", .3, .488, .268, HULL_L, mode="sub")],
                                           repeat=rad(4, 0, "z"))], rotate=[0, 0, 45], mode="sub", blend=.005)])
    H.append(drum)
    d = [zc("disc", .47, .53, .18, HULL, round=.04), zc("hub_bore", .49, .6, .06, DARK, mode="sub"),
         grp("holes", [cyl("hole", [0, .145, .53], .015, .09, DARK, axis="z")], repeat=rad(8, 0, "z"), mode="sub")]
    H.append(grp("tool_disc", d))
    F.append(zc("shaft", .47, .505, .038, FRAME))
    H.append(grp("terminal", [box("case", [.28, -.02, .25], [.09, .13, .11], HULL, round=.15),
                              box("lid", [.325, -.02, .25], [.02, .09, .075], HULL, round=.2, blend=.004)], rotate=[0, 0, -20]))
    M.append(grp("lid_screws", [cyl("screw", [.336, y, .25], .01, .012, STEEL, axis="x", round=.3) for y in (.02, -.06)], rotate=[0, 0, -20]))
    return layers(H=H, F=F, M=M)


def link_knee():
    H, F, M = [], [], []
    A, K, B = (.11, 0), (.53, .3), (.95, 0)
    u = lambda p, q, d: lerp(p, q, d/dist(p, q))
    def side(n, p, q, x, c, hp, hq):
        return [grp(n+"_plate", [bar("plate", p, q, .09, .09, .045, c, x=x)], mirror="x")]
    # lower link: cheeks outside (x .06 to .11), forked at the foot and at the knee
    H.append(grp("lower", [*side("a", A, K, .085, HULL, .1, .1),
                           hub("foot", A, .11, .06, .118, HULL, blend=.018), hub("knee", K, .11, .06, .118, HULL, blend=.018),
                           bar("web", u(A, K, .15), u(K, A, .15), .03, .03, .14, HULL, blend=.016),
                           pocket("field", A, K, .09, .09, .1075, HULL_D, m=.036, hp=.142, hq=.142)]))
    # upper link: a solid tongue in the knee, forked again at the head
    nk = u(K, B, .14)
    H.append(grp("upper", [cyl("tongue", [0, *K], .1, .11, HULL_L, axis="x", round=.1),
                           bar("shank", K, nk, .072, .072, .11, HULL_L),
                           grp("cheeks", [bar("cheek", u(K, B, .2), B, .09, .09, .045, HULL_L, x=.085)], mirror="x"),
                           bar("yoke", u(K, B, .17), u(K, B, .27), .075, .075, .215, HULL_L, blend=.02),
                           hub("head", B, .11, .06, .118, HULL_L, blend=.018),
                           pocket("field", K, B, .09, .09, .1075, HULL, m=.036, hp=.148, hq=.142)]))
    for n, p in (("foot", A), ("head", B)): pins(n, p, .118, M, F)
    pins("knee", K, .118, M, F, bush=False)
    F.append(grp("grooves", [cyl("ring", [.122, p[0], p[1]], .09, .014, FRAME, axis="x", mirror="x") for p in (A, K, B)]))
    return layers(H=H, F=F, M=M)


def link_parallel():
    H, F, M = [], [], []
    A, B = (.135, 0), (1.085, 0)
    C = lerp(A, B, .42)
    H.append(grp("frame", [grp("plates", [bar("plate", A, B, .13, .095, .055, HULL, x=.18)], mirror="x"),
                           hub("foot", A, .135, .148, .222, HULL, blend=.016), hub("head", B, .1, .148, .222, HULL, blend=.016),
                           cyl("foot_tube", [0, *A], .085, .32, HULL, axis="x", blend=.022),
                           cyl("foot_collar", [.135, *A], .105, .03, HULL, axis="x", round=.1, mirror="x", blend=.008),
                           cyl("mid_tube", [0, *C], .05, .32, HULL, axis="x", blend=.02),
                           cyl("mid_swell", [0, *C], .068, .11, HULL, axis="x", round=.08, blend=.012),
                           pocket("field", A, B, .13, .095, .2075, HULL_D, m=.042, hp=.17, hq=.138, depth=.018, clear=((C, .08),)),
                           cyl("mid_boss_in", [.147, *C], .082, .034, HULL, axis="x", round=.1, mirror="x", blend=.016),
                           cyl("mid_boss_out", [.203, *C], .062, .026, HULL, axis="x", round=.15, mirror="x", blend=.008)]))
    F.append(cyl("foot_bore", [0, *A], .06, .46, FRAME, axis="x", round=.05))
    M += pin("foot_pin", A, .04, .235)
    M += pin("head_pin", B, .04, .222)
    # spacers leave the kit's .12 gap in the middle of the head pin, so an eye drops straight in
    F.append(cyl("spacer", [.108, *B], .058, .09, FRAME, axis="x", round=.1, mirror="x"))
    M.append(cyl("grease", [0, C[0], .072], .016, .025, BRONZE, axis="z", round=.3))
    return layers(H=H, F=F, M=M)


def clamp_c_jointed():
    H, F, M, Ru = [], [], [], []
    A, B, C, D, E = (.105, .46), (.14, .04), (.44, -.2), (.74, .04), (.775, .46)
    for n, p, q, x, c in (("jaw_low", A, B, .085, HULL), ("back_low", B, C, .135, HULL_L), ("back_high", C, D, .085, HULL), ("jaw_high", D, E, .135, HULL_L)):
        m = lerp(p, q, .5)
        H.append(grp(n, [grp("plates", [bar("plate", p, q, .075, .075, .045, c, x=x)], mirror="x"),
                         grp("bosses", [cyl("boss", [x, y, z], .088, .052, c, axis="x", round=.08) for y, z in (p, q)], mirror="x", blend=.012),
                         cyl("spacer", [0, *m], .034, 2*x, c, axis="x", blend=.016),
                         pocket("field", p, q, .075, .075, x+.0225, HULL if c == HULL_L else HULL_D, m=.03, hp=.112, hq=.112)]))
    for n, p, half in (("p_a", A, .11), ("p_b", B, .16), ("p_c", C, .16), ("p_d", D, .16), ("p_e", E, .16)):
        M += pin(n, p, .03, half)
    for n, p, w in (("pad_low", A, .12), ("pad_high", E, .22)):
        F.append(cyl(n+"_core", [0, *p], .062, w, FRAME, axis="x", round=.1))
    Ru.append(box("tip_low", [0, A[0]+.062, A[1]], [.11, .04, .1], RUBBER, round=.3))
    Ru.append(box("tip_high", [0, E[0]-.062, E[1]], [.2, .04, .1], RUBBER, round=.3))
    return layers(H=H, F=F, M=M, Ru=Ru)


def actuator_knee():
    H, F, M = [], [], []
    A, K, B = (.11, 0), (.52, -.22), (.93, -.02)
    P, Q = (.27, .14), (.79, .14)
    u = lambda p, q, d: lerp(p, q, d/dist(p, q))
    frame = [grp("plates", [bar("low", A, K, .095, .085, .046, HULL, x=.083), bar("high", K, B, .085, .1, .046, HULL, x=.083)], mirror="x", blend=.035),
             hub("foot", A, .11, .06, .118, HULL, blend=.016), hub("knee", K, .075, .06, .114, HULL, blend=.012),
             cyl("knee_tube", [0, *K], .055, .13, HULL, axis="x", blend=.018),
             bar("web", u(A, K, .16), K, .028, .028, .13, HULL, blend=.016), bar("web_high", K, B, .028, .028, .13, HULL, blend=.016),
             # ears for the ram, cast on; gap .12
             grp("ears", [bar("ear_low", lerp(A, K, .42), P, .06, .068, .046, HULL, x=.083),
                          bar("ear_high", lerp(K, B, .66), Q, .06, .068, .046, HULL, x=.083)], mirror="x", blend=.022),
             # head: neck up into the driven disc
             box("head", [0, .99, -.01], [.215, .11, .17], HULL, round=.2, blend=.028),
             cyl("neck", [0, 1.045, 0], .08, .06, HULL, blend=.02),
             pocket("field_low", A, K, .095, .085, .106, HULL_D, m=.036, hp=.14, hq=.11),
             pocket("field_high", K, B, .085, .1, .106, HULL_D, m=.036, hp=.11, hq=.14)]
    H.append(grp("link", frame))
    H.append(grp("tool_disc", [cyl("disc", [0, 1.09, 0], .18, .04, HULL, round=.06),
                               grp("holes", [cyl("hole", [.145, 1.09, 0], .015, .1, DARK)], repeat=rad(8, 0, "y"), mode="sub"),
                               cyl("socket", [0, 1.11, 0], .06, .03, DARK, mode="sub")]))
    pins("foot", A, .118, M, F)
    M += pin("knee_pin", K, .03, .114)
    # the ram
    g = lerp(P, Q, .4)
    def rod(n, p, q, r, c, **k):
        return {"name": n, "brush": "cylinder", "from": [0, *p], "to": [0, *q], "radius": r, "color": c, "round": k.pop("round", .06), "blend": 0, **k}
    for n, p, to in (("ram_low", P, g), ("ram_high", Q, g)):
        H.append(grp(n+"_eye", [cyl("drum", [0, *p], .062, .11, HULL_L, axis="x", round=.12),
                                rod("neck", p, u(p, to, .09), .036, HULL_L, blend=.014)]))
        pins(n, p, .106, M, F, bush=False)
    H.append(grp("barrel", [rod("tube", g, u(Q, P, .08), .066, HULL_L), rod("cap", u(Q, P, .075), u(Q, P, .12), .077, HULL_L, round=.15, blend=.008),
                            rod("band", u(g, Q, .04), u(g, Q, .075), .073, HULL_L, round=.15, blend=.008)]))
    F.append(rod("gland", u(g, P, .03), u(g, Q, .02), .075, FRAME, round=.12))
    M.append(rod("rod", u(P, g, .07), g, .032, STEEL))
    return layers(H=H, F=F, M=M)


ABOUT = {
    "cylinder_plain": "Tie-rod hydraulic cylinder: forked rod end, chromed rod, square gland and cap blocks with pipe ports, square tube, four tie rods, eye at the top. Stands on its lower pin; pins along x, dia .08; eye .20 x .11, fork gap .12 (damper eye size).",
    "cylinder_heavy": "Armoured hydraulic cylinder: forged fork ends, gland with rod lugs, clamped barrel, clipped armoured head, two side rods. Stands on its lower pin; pins along x, dia .08, fork gap .12.",
    "hinge_heavy": "Heavy hinge bracket: back and base plates cast with two sloped cheeks, a roller (damper eye size) on a through pin. Base on y = 0, back on z = 0.",
    "joint_rotary": "Rotary joint: motor drum with a kit tool disc (dia .36, 8 holes on .29) facing +z, three pinned ears behind (.11 wide, pin .08; they fit a .12 fork), terminal box.",
    "link_knee": "Bent double link with three pinned joints: forked lower link, tongued and forked upper link. Stands on the foot pin; pins along x, dia .08, fork gap .12.",
    "link_parallel": "Parallel link: two forged side plates, foot and middle cross tubes, head pin with spacers leaving a .12 gap for an eye. Stands on the foot tube; pins along x.",
    "clamp_c_jointed": "C-shaped jaw of four hinged twin-plate links, pinned, with rubber pads on the two tips. Stands on its lower jaw, mouth to +z; joints along x.",
    "actuator_knee": "Knee joint: bent twin-plate link with a hydraulic ram across it. Forked foot (pin dia .08, gap .12) below, kit tool disc (dia .36) on the driven end above.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": globals()[i]()}, open(out, "w"), indent=1)
        print(i, out.name)
