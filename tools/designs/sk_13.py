"""scifi_kitbash actuators, batch 13. Arms and hand: flange on z = 0, reaching +z, joints pinned along x, move in y-z.
Dampers stand on the lower eye; the rail lies along x on y = 0. Run: python tools/designs/sk_13.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, grp, lin, rad
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, BRONZE, ACCENT, bolt, clip_plate, eye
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

def arm(E, W):
    H, F, M, Ru, A = [], [], [], [], []
    Sh = (0, .34)
    H.append(clip_plate("base", .46, .46, .06, .08, HULL, bevel=.015))
    M.append(bolt("base_bolts", (.165, .165, .06), .024, mirror="xy"))
    F.append(cyl("race", [0, 0, .09], .17, .07, FRAME, axis="z", round=.08))
    F.append(cyl("gap", [0, 0, .13], .15, .03, DARK, axis="z"))
    H.append(cyl("turret", [0, 0, .175], .175, .07, HULL, axis="z", round=.12))
    H.append(grp("shoulder", [lug("cheek", (0, .19), Sh, .056, .23, HULL, x=.108, rq=.12)], mirror="x"))
    H.append(link("upper", Sh, E, .14, .18, .135, HULL_L))
    F.append(cyl("shoulder_drum", [0, *Sh], .1, .162, FRAME, axis="x", round=.08))
    H.append(cyl("elbow_drum", [0, *E], .085, .156, HULL, axis="x", round=.1))
    H.append(hub("shoulder_hub", Sh, .122, .134))
    H.append(grp("elbow_fork", [lug("cheek", E, lerp(E, W, .42), .05, .15, HULL, x=.101)], mirror="x"))
    H.append(link("fore", lerp(E, W, .3), W, .156, .13, .095, HULL_L))
    H.append(hub("elbow_hub", E, .097, .124, .04))
    F.append(cyl("wrist_drum", [0, *W], .064, .17, FRAME, axis="x", round=.1))
    H.append(hub("wrist_hub", W, .072, .083, .032))
    # elbow ram inside the bend
    def off(p, q, t, d):
        m = lerp(p, q, t); u = ((q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q))
        return m, (m[0]-u[1]*d, m[1]+u[0]*d)
    a0, a = off(Sh, E, .44, .15)
    b0, b = off(E, W, .5, .12)
    H.append(grp("ram_brackets", [lug("low", a0, a, .032, .07, HULL, x=.04), lug("high", b0, b, .032, .07, HULL, x=.04)], mirror="x"))
    piston(a, b, .036, H, M, A)
    M.extend(pin("ram_a", a, .016, .056) + pin("ram_b", b, .016, .056))
    # cable: turret gland, behind the elbow, forearm gland
    m = lerp(E, W, .5); u = ((W[0]-E[0])/dist(E, W), (W[1]-E[1])/dist(E, W))
    top = (m[0]+u[1]*.05, m[1]-u[0]*.05)
    hose("cable", [(.045, .165, .17), (.045, .32, .2), (.045, E[0]+.08, E[1]-.22), (.045, E[0]+.19, E[1]-.02),
                   (.045, top[0]+.13, top[1]-.05), (.045, *top)], Ru, M, .022)
    A.append(box("label", [.07, *lerp(Sh, E, .42)], [.012, .07, .14], ACCENT, rotate=[ang(Sh, E), 0, 0]))
    return H, F, M, Ru, A

def tool_frame(W, T):
    a = math.radians(ang(W, T))
    return lambda y, z: (W[0]+y*math.cos(a)-z*math.sin(a), W[1]+y*math.sin(a)+z*math.cos(a))


def arm_gripper():
    E, W, T = (.55, .6), (.36, 1.08), (.08, 1.26)
    H, F, M, Ru, A = arm(E, W)
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    finger = grp("finger", [lug("prox", (.065, .175), (.135, .255), .07, .056, HULL),
                            lug("dist", (.135, .255), (.072, .37), .064, .044, HULL_L),
                            box("pad", [0, .058, .365], [.07, .03, .07], RUBBER, round=.1)], mirror="y")
    H.append(grp("gripper", [box("palm", [0, 0, .135], [.14, .2, .09], HULL, round=.08),
                             box("jaw_slot", [0, 0, .18], [.09, .09, .05], HULL_D, mode="sub"),
                             finger], **place))
    F.append(grp("wrist_neck", [cyl("neck", [0, 0, .07], .052, .06, FRAME, axis="z"), cyl("ring", [0, 0, .085], .068, .026, STEEL, axis="z", round=.2)], **place))
    M.append(grp("knuckles", [cyl("pin", [0, .065, .175], .018, .164, STEEL, axis="x", round=.2, mirror="y"),
                              cyl("mid", [0, .135, .255], .016, .09, STEEL, axis="x", round=.2, mirror="y")], **place))
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def arm_welder():
    E, W, T = (.6, .62), (.4, 1.08), (.1, 1.16)
    H, F, M, Ru, A = arm(E, W)
    place = {"at": [0, *W], "rotate": [ang(W, T), 0, 0]}
    H.append(grp("torch", [box("body", [0, 0, .155], [.1, .11, .17], HULL_L, round=.1),
                           box("panel", [.052, 0, .155], [.02, .06, .11], HULL_D, mode="sub"),
                           cyl("shroud", [0, 0, .265], .04, .07, HULL, axis="z", round=.1)], **place))
    F.append(grp("torch_neck", [cyl("neck", [0, 0, .06], .045, .05, FRAME, axis="z"), cyl("collar", [0, 0, .315], .03, .04, FRAME, axis="z", round=.15)], **place))
    f = tool_frame(W, T)
    pts = [(0, .32), (0, .39), (.035, .435)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        a, b = f(*p), f(*q)
        M.append({"name": f"tip{i}", "brush": "cylinder", "from": [0, *a], "to": [0, *b], "radius": .018-.004*i, "color": BRONZE, "round": .3, "blend": 0})
    A.append(grp("torch_band", [box("band", [0, 0, .1], [.108, .118, .02], ACCENT, round=.1)], **place))
    g = lerp(E, W, .72)
    hose("lead", [(.076, g[0], g[1]), (.13, g[0]+.04, g[1]+.06), (.14, *f(.09, .04)), (.11, *f(.06, .14)), (.048, *f(0, .17))], Ru, M, .016)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def hand_robot():
    H, F, M, Ru, A = [], [], [], [], []
    H.append(cyl("mount", [0, 0, .025], .17, .05, HULL_L, axis="z", round=.15))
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

    def digit(n, pts, x, w, hs):
        seg, knu = [], []
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            m = lerp(p, q, .5); h = hs[i]
            seg.append(box(f"seg{i}", [x, *m], [w, h, dist(p, q)-.012], HULL_L if i == 1 else HULL, rotate=[ang(p, q), 0, 0], round=.18))
            knu.append(cyl(f"knuckle{i}", [x, *p], h*.42, w*.82, FRAME, axis="x", round=.15))
        knu.append(box("core", [x, *lerp(pts[-2], pts[-1], .5)], [w*.4, .02, dist(pts[-2], pts[-1])], FRAME, rotate=[ang(pts[-2], pts[-1]), 0, 0]))
        knu += [box(f"tendon{i}", [x, *lerp(p, q, .5)], [w*.4, .022, dist(p, q)], FRAME, rotate=[ang(p, q), 0, 0]) for i, (p, q) in enumerate(zip(pts[:-2], pts[1:-1]))]
        return grp(n, seg), grp(n+"_joints", knu)

    pts = [(.012, .69), (.004, .79), (-.062, .842), (-.13, .825)]
    seg, knu = digit("finger", pts, 0, .052, (.056, .05, .044))
    for g, L_ in ((seg, H), (knu, F)):
        L_.append(grp(g["name"]+"_row", [g], repeat=lin(nx=4, sx=.064)))
    M.append(cyl("knuckle_rod", [0, *pts[0]], .012, .262, STEEL, axis="x", round=.2))
    tp = [(-.02, .575), (-.1, .65), (-.142, .735)]
    seg, knu = digit("thumb", tp, .15, .058, (.064, .052))
    H.append(seg); F.append(knu)
    H.append(box("thumb_root", [.135, -.01, .575], [.05, .07, .09], HULL, round=.2))
    M.append(cyl("thumb_pin", [.155, *tp[0]], .018, .07, STEEL, axis="x", round=.2))
    hose("lead", [(0, -.13, .3), (0, -.17, .39), (0, -.1, .5), (0, -.035, .575)], Ru, M, .018)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def eyes(low, high, H, F, M):
    for n, y, d in (("low", low, 1), ("high", high, -1)):
        H.append(eye(f"eye_{n}", .05, .11, at=(0, y, 0)))
        F.append(cyl(f"neck_{n}", [0, y+d*.1, 0], .064, .06, FRAME, round=.15))


def damper_plain():
    H, F, M, Ru, A = [], [], [], [], []
    eyes(.1, .78, H, F, M)
    M.append(cyl("rod", [0, .27, 0], .055, .24, STEEL))
    H.append(cyl("wiper", [0, .23, 0], .075, .045, HULL, round=.25))
    H.append(grp("barrel", [cyl("tube", [0, .49, 0], .112, .3, HULL, round=.04),
                            box("split", [0, .49, .11], [.012, .5, .08], DARK, mode="seam", blend=.005)]))
    H.append(cyl("cap_low", [0, .345, 0], .122, .045, HULL_L, round=.2))
    H.append(cyl("cap_high", [0, .635, 0], .122, .045, HULL_L, round=.2))
    F.append(cyl("gland", [0, .312, 0], .086, .03, FRAME, round=.15))
    F.append(cyl("head", [0, .675, 0], .095, .045, FRAME, round=.15))
    M.append(grp("rivets", [grp("ring", [cyl("rivet", [0, 0, 0], .013, .016, STEEL, axis="z", round=.4)], repeat=rad(6, .11, "y"))], at=[0, .49, 0], repeat=lin(ny=2, sy=.2)))
    A.append(cyl("mark", [0, .572, 0], .114, .022, ACCENT))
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
    turn = {"name": "turn", "preset": "torus", "at": [0, 0, 0], "major": .07, "minor": .014, "blend": .003, "color": FRAME, "rotate": [0, 0, 6]}
    F.append(grp("coil", [turn], at=[0, .58, 0], repeat=lin(ny=5, sy=.042)))
    A.append(cyl("adjuster", [0, .458, 0], .09, .02, ACCENT, round=.2))
    return layers(H=H, F=F, M=M, A=A)


def linear_rail():
    H, F, M, Ru, A = [], [], [], [], []
    H.append(grp("beam", [box("stock", [0, .125, 0], [1.3, .19, .2], HULL, round=.03),
                          box("channel", [0, .12, .1], [1.5, .09, .1], HULL_D, mode="sub", mirror="z"),
                          box("top_groove", [0, .22, .045], [1.5, .03, .025], HULL_D, mode="sub", mirror="z")]))
    A.append(box("strip", [0, .12, .052], [1.28, .02, .012], BRONZE, mirror="z"))
    H.append(grp("end_stop", [box("cap", [.65, .125, 0], [.04, .21, .22], HULL_L, round=.12)], mirror="x"))
    M.append(cyl("end_bolts", [.672, .19, .065], .018, .016, STEEL, axis="x", round=.3, mirror="xz"))
    x = .32
    block = grp("block", [box("body", [x, .15, 0], [.23, .3, .3], HULL, round=.05),
                          box("chamfer", [x, .3, .15], [.4, .09, .09], HULL, mode="sub", rotate=[45, 0, 0], mirror="z"),
                          box("edge", [x+.115, .15, .15], [.035, .5, .035], HULL, mode="sub", rotate=[0, 45, 0], mirror="z"),
                          box("edge_in", [x-.115, .15, .15], [.035, .5, .035], HULL, mode="sub", rotate=[0, 45, 0], mirror="z"),
                          box("panel", [x, .14, .15], [.14, .19, .024], HULL_D, mode="sub", mirror="z"),
                          box("parting", [x, .225, 0], [.4, .008, .5], DARK, mode="seam", blend=.006)])
    face = grp("face", [cyl("boss", [x, .11, .14], .042, .024, HULL_L, axis="z", round=.2),
                        box("latch", [x, .195, .14], [.09, .03, .022], FRAME, round=.3)], mirror="z")
    H.append(grp("carriages", [block, face], mirror="x"))
    H.append(grp("caps", [cyl("cap", [x, .302, 0], .055, .02, HULL_L, round=.3)], mirror="x"))
    M.append(grp("hardware", [S("polygon", "screw", [x, .11, .155], [.045, .02, .045], STEEL, points=6, axis="z", mirror="z"),
                              S("polygon", "top_screw", [x, .318, 0], [.05, .016, .05], STEEL, points=6)], mirror="x"))
    A.append(grp("marks", [box("mark", [x, .306, .085], [.14, .016, .022], ACCENT)], mirror="x"))
    return layers(H=H, F=F, M=M, A=A)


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
