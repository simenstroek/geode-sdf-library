"""HE27 showpiece statues: moai, colossal head, chacmool, large tiki, terracotta head, bronze leopard.
Usage: python tools/designs/he27.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Each stands in one material. `Skin2` is Hide with oval cylinders; `eye`, `chip`, `pits`, `shell` lie on any surface. Small work is built enlarged in a group of size < 1."""
import json
from beasts import *
from sdfkit import S
from he08 import tags
from he02 import lens, spiral, smooth, offset, scaled
from he05 import face as whakairo_face, meander, Skin, W, WD, WM, WL
from he13 import plane
from he15 import double
from he01 import view, round_y
from he04 import inflate
M = dict(mirror="x")

class Skin2(Hide):
    def one(s, x, P):
        if x.get("brush") == "cylinder" and "size" in x:
            Q = P*1.
            if x.get("mirror"): Q[:, 0] = abs(Q[:, 0])
            Q = Q-A(x["at"])
            if "rotate" in x: Q = Q @ rot(x["rotate"])
            h = A(x["size"])/2; Q = Q[:, [1, 0, 2]] if x.get("axis") == "x" else Q[:, [0, 2, 1]] if x.get("axis") == "z" else Q
            return np.maximum((np.hypot(Q[:, 0]/h[0], Q[:, 2]/h[2])-1)*min(h[0], h[2]), abs(Q[:, 1])-h[1])
        return super().one(x, P)
def around(zc=0, x0=0, far=2.4): return lambda az, y: (A([x0+far*math.sin(math.radians(az)), y, zc+far*math.cos(math.radians(az))]), A([-math.sin(math.radians(az)), 0, -math.cos(math.radians(az))]))
def on(F, v, p, off=0):
    P, N = F.hits([v(*p)]); return P[0]+N[0]*off, N[0]
def eye(n, F, v, p, a, LID, EYE, DK, tilt=0, slim=1, sink=.05, open_=1, iris=True, mirror="x"):
    """Carved eye, half width a: raised almond lid, sunk opening, ball with a drilled ring."""
    q, nn = on(F, v, p, -sink*a); f = a/.040; T_ = rot(frame(nn, (0, 1, 0))) @ rot([0, 0, tilt]); s = lambda *k: [x*f for x in k]
    k = [lens("lid", s(0, 0, 0), .040*f, .0225*f*slim, .0205*f, LID), lens("opening", s(0, -.0010, .014), .0325*f, .0135*f*slim*open_, .020*f, DK, mode="sub"), ball("eyeball", s(0, -.001, -.0005), s(.060, .046*slim, .0325), EYE)]
    if iris: k.append(grp("iris", [cyl("o", s(0, -.001, .015), .0095*f, .016*f, DK, axis="z"), cyl("i", s(0, -.001, .015), .0055*f, .03*f, EYE, axis="z", mode="sub")], mode="sub"))
    return grp(n, k, at=R(q), rotate=euler(T_), **({"mirror": mirror} if mirror else {}))
def chip(n, F, v, p, size, turn, c, deep=.0, blend=.004):
    """A flake knocked off: a turned block centred `deep` below the skin."""
    q, _ = on(F, v, p, -deep); return box(n, R(q), size, c, rotate=turn, mode="sub", blend=blend)
def pits(n, F, v, pts, c, flat=.7, blend=.006):
    """Weather holes: (u, y, width)."""
    out = []
    for i, (u, y, w) in enumerate(pts):
        q, nn = on(F, v, (u, y)); out.append(ball(f"{n}{i}", R(q), R([w*(1, 1.3, .85)[i % 3], w, w*flat]), c, mode="sub", blend=blend, rotate=frame(nn, (0, 1, 0))))
    return out
def cutline(n, F, v, pts, w, c, deep=None, **k): return groove(n, F, v, pts, w, c, deep, **k)
def loop(cx, cy, r, m=12, sq=1): return [(cx+r*math.cos(2*math.pi*i/m), cy+r*sq*math.sin(2*math.pi*i/m)) for i in range(m+2)]
def rod_strap(): return box("strap", [.160, .225, .575], [.158, .060, .035], "#c4b594", round=.5, mirror="x")
def ground(c, y=0): return box("ground", [0, y-5, 0], [20, 10, 20], c, mode="sub")


# ---------------------------------------------------------------- moai, 4.9 m
def statue_moai():
    C, G, G2 = "#9a8c70", "#5d5341", "#7d7059"; SC, SG = "#91452f", "#5b2a1d"; B, BG = "#5d5d59", "#474743"
    skull = [box("skull", [0, 3.24, -.10], [.98, 1.80, .82], C, round=.34), box("jaw", [0, 2.63, .02], [.94, .56, .92], C, round=.36, blend=.10), box("cheeks", [0, 3.02, .14], [.80, .80, .54], C, round=.4, blend=.10),
             box("chin", [0, 2.46, .44], [.60, .26, .34], C, round=.55, blend=.09), box("mouth_mass", [0, 2.72, .40], [.56, .24, .22], C, round=.7, blend=.08),
             box("brow", [0, 3.64, .285], [1.05, .25, .42], C, round=.45, blend=.05, rotate=[8, 0, 0]),
             box("socket", [.265, 3.405, .455], [.38, .25, .42], G, round=.45, blend=.02, mode="sub", rotate=[-10, 6, 0], **M), box("under_cheek", [.50, 2.93, .50], [.30, .60, .26], C, round=.8, blend=.10, mode="sub", rotate=[0, 38, 0], **M),
             box("temple", [.60, 3.86, .26], [.30, .5, .5], C, blend=.05, mode="sub", rotate=[0, 28, 0], **M)]
    nose = [box("nose", [0, 3.215, .435], [.215, .72, .34], C, round=.35, blend=.03, rotate=[-14, 0, 0]), ball("nose_tip", [0, 2.96, .60], [.27, .23, .28], C, blend=.05), ball("wing", [.150, 2.95, .515], [.21, .22, .27], C, blend=.03, **M)]
    F0 = Skin2(skull); F = Skin2(skull+nose)
    lips = [lay("upper_lip", F0, front, [(0, 2.775), (.12, 2.785), (.22, 2.765), (.285, 2.735)], [.052, .054, .046, .026], .004, C, .012, **M), lay("lower_lip", F0, front, [(0, 2.665), (.12, 2.660), (.22, 2.675), (.285, 2.710)], [.052, .052, .044, .024], .002, C, .012, **M)]
    head = [*skull, *nose, *lips, cutline("mouth_line", Skin2(skull+lips), front, [(-.32, 2.715), (-.16, 2.724), (0, 2.728), (.16, 2.724), (.32, 2.715)], .022, G, .026),
            cutline("nostril_hook", F, look((.15, 2.95, .55), 30, 0), [(-.075, -.075), (-.02, -.060), (.055, -.035), (.080, .035), (.040, .085)], .020, G, .020, **M),
            cutline("jaw_line", F0, side(), [(-.36, 2.62), (-.10, 2.47), (.18, 2.41), (.40, 2.40)], .022, G2, .012, blend=.02, **M)]
    ear = [box("ear", [.520, 3.12, -.13], [.17, 1.16, .30], C, round=.35), box("lobe", [.530, 2.72, -.11], [.20, .36, .34], C, round=.45, blend=.03)]
    fe = Skin2(ear); ear += [cutline("ear_rim", fe, side(), [(-.06, 2.98), (-.055, 3.30), (-.08, 3.56), (-.14, 3.62), (-.20, 3.55), (-.215, 3.25)], .024, G, .024), cyl("lobe_disc", [.63, 2.73, -.11], .085, .05, G2, axis="x", mode="sub"), cyl("lobe_pin", [.60, 2.73, -.11], .042, .08, C, axis="x")]
    torso = [box("torso", [0, 1.27, -.02], [1.38, 2.02, .80], C, round=.40), ball("belly", [0, .98, .22], [1.12, 1.05, .56], C, blend=.14), ball("breast", [.29, 1.72, .27], [.58, .40, .32], C, blend=.07, **M), box("neck", [0, 2.30, -.06], [.84, .5, .70], C, round=.5, blend=.14)]
    arm = [spl("arm", [(.52, 2.08, -.04, .15), (.70, 1.92, -.03, .185), (.765, 1.55, -.01, .165), (.755, 1.10, .04, .150), (.71, .80, .15, .135), (.57, .645, .32, .110), (.42, .610, .43, .090)], C, .02, **M), ball("palm", [.33, .62, .475], [.34, .235, .17], C, blend=.03, rotate=[0, 18, 0], **M)]
    fingers = [spl(f"finger{i}", [(.36, .69-.052*i, .530-.004*i, .036), (.20, .675-.046*i, .555, .035), (.045+.012*i, .665-.044*i, .545, .028)], C, .006, **M) for i in range(4)]
    T_ = torso+arm; Ft = Skin2(T_); Fb = Skin2(torso)
    body = [*T_, *fingers, cutline("collarbone", Ft, front, [(.10, 2.03), (.24, 2.06), (.42, 2.03), (.56, 1.93)], .024, G2, .018, blend=.015, **M), cutline("breast_line", Fb, front, [(.03, 1.66), (.14, 1.55), (.32, 1.515), (.50, 1.60)], .024, G2, .018, blend=.012, **M),
            cyl("nipple", [.30, 1.70, .425], .042, .05, C, axis="z", round=.4, **M), grp("navel", [cyl("ring", [0, .985, .49], .070, .08, C, axis="z", round=.3), cyl("pit", [0, .985, .54], .036, .08, G, axis="z", mode="sub")]),
            *[cutline(f"belt{i}", Fb, around(0), [(az, .445-.02*i+.0*az) for az in (0, 40, 75, 100, 140, 180)], .020, G, .018, **M) for i in (0, 3)],
            cutline("back_ring", Fb, back, loop(0, 1.52, .17), .026, G, .024), *[cutline(f"back_arc{i}", Fb, back, [(x*(.50+.10*i), .72+.12*i+.26*math.cos(x*1.5)) for x in (-1, -.6, -.2, .2, .6, 1)], .026, G, .024) for i in range(3)],
            cutline("spine", Fb, back, [(0, 2.20), (0, 2.0), (0, 1.78)], .026, G2, .020)]
    big = 1.15; hk = dict(at=R([0, 2.28*(1-big), 0]), size=big)
    chips = [box("chip_brow", [-.50, 3.70, .50], [.24, .20, .20], G2, rotate=[30, 40, 15], mode="sub", blend=.01), box("chip_ear", [.62, 2.50, -.02], [.20, .20, .24], G2, rotate=[25, 10, 35], mode="sub", blend=.01), box("chip_nose", [-.11, 2.86, .72], [.15, .11, .13], G2, rotate=[30, 20, 40], mode="sub", blend=.01), box("chip_chin", [.31, 2.36, .56], [.16, .15, .16], G2, rotate=[35, 20, 45], mode="sub", blend=.01)]
    whole = [grp("Head", [*head, grp("Ear", ear, mirror="x", blend=.01), *chips], **hk), grp("Body", body, blend=.05)]
    Fw = Skin2([grp("h", skull+nose, **hk), *torso, *arm])
    wear = [            chip("chip_shoulder", Fw, look((-.78, 1.95, 0), -50, 25), (0, 0), [.42, .26, .30], [20, 35, 30], G2, .0, .015), chip("chip_elbow", Fw, look((.8, .8, .1), 80, 0), (.02, -.05), [.24, .30, .20], [15, 35, 20], G2, -.03, .015),
            *pits("pit_front", Fw, front, [(-.40, 1.36, .10), (-.27, 1.27, .065), (-.46, 1.18, .055), (.18, 1.30, .06), (.44, 1.42, .085), (.16, 4.12, .08), (.29, 4.20, .05), (-.33, 3.10, .06), (-.17, 2.50, .05)], G2),
            *pits("pit_side", Fw, side(), [(.10, 1.62, .10), (-.03, 1.46, .06), (.05, 1.20, .07), (.24, 2.98, .06), (.14, 3.80, .08)], G2), *pits("pit_back", Fw, back, [(-.30, 3.6, .12), (-.16, 3.48, .07), (.22, 3.1, .09), (.30, 1.95, .10), (-.42, 1.25, .08)], G2),
            cutline("crack", Fw, front, [(-.60, 2.02), (-.44, 1.90), (-.47, 1.78), (-.32, 1.62), (-.34, 1.50)], [.020, .022, .018, .018, .010], G, .022, curvature=0)]
    prof = [[.50, -.32], [.555, -.27], [.585, -.14], [.592, 0], [.580, .14], [.545, .25], [.47, .31], [.30, .34], [.265, .37], [.265, .47], [.235, .53], [.15, .56]]
    hat = [lathe("topknot", [0, 4.40, .02], prof, SC), cyl("rim_line", [0, 4.195, .02], .7, .035, SG, mode="seam", blend=.022)]
    Fh = Skin2([lathe("t", [0, 4.40, .02], prof, SC)]); hat += [*pits("hole", Fh, around(.02), [(10, 4.42, .12), (24, 4.32, .07), (-22, 4.50, .08), (-38, 4.34, .11), (62, 4.45, .10), (82, 4.33, .07), (120, 4.45, .12), (170, 4.40, .10), (200, 4.52, .07), (250, 4.38, .12)], SG, .8), plane("chip_hat", (.36, 4.60, .40), (1, .8, .9), SG, blend=.015), plane("chip_hat2", (-.50, 4.56, .20), (-1, .9, .3), SG, blend=.015), box("seat", [0, 3.6, 0], [2, 1, 2], SC, mode="sub")]
    hat = [grp("Topknot", hat, at=R([0, 4.385-4.10*1.1, 0]), size=1.1)]
    ahu = [box("slab", [0, .18, .02], [2.16, .37, 1.52], B, round=.10), *[plane(f"dress{i}", p, n, BG, blend=.02) for i, (p, n) in enumerate((((1.02, .2, .72), (1, .3, .9)), ((-1.04, .2, .70), (-1, .1, 1.3)), ((-1.02, .2, -.70), (-1, .4, -.8)), ((1.04, .22, -.70), (1.2, .2, -1)), ((.5, .345, .76), (.15, 1, 1.1)), ((-.55, .34, .77), (-.2, .9, 1)), ((1.07, .33, .1), (1, .9, .1)), ((-1.07, .33, 0), (-1, .8, -.2)), ((0, .33, -.75), (.1, .8, -1))))], ground(B)]
    about = ("Mass: a tall block for the head on a narrow block for the torso, corners rounded, joined by a broad neck. Cut: deep sockets under the brow, hollow cheeks and temples, mouth line, hooked nostrils, ear rims, ring and arcs on the back, belt, navel. "
             "Added: overhanging brow, long nose with wings, thin lips, jutting chin, long ears with plugs, arms tight to the sides, long fingers meeting under the belly. Wear: flakes at brow, nose, ear, shoulder, pits in groups, one crack. A red scoria topknot and a dressed basalt slab are layers of their own.")
    ly = {"Stone": {"material": "stone", "finish": ["carved"], "condition": ["weathered", "chipped"]}, "Stone_topknot": {"material": "stone", "finish": ["carved"], "condition": ["weathered"]}, "Stone_slab": {"material": "basalt"}}
    return about, tags("statue", ["moai", "easter island head", "easter island statue", "rapa nui statue", "stone head", "monolith"], "ground", ly, depicts="ancestor", setting=["ruins"]), [L("Stone", [*whole, *wear, box("foot", [0, -.69, 0], [6, 2, 6], C, mode="sub")], .92), L("Stone_topknot", hat, .95), L("Stone_slab", ahu, .85)]


# ---------------------------------------------------------------- colossal head, 2.6 m
def head_olmec():
    C, G, G2 = "#827e75", "#403d36", "#67635a"
    core = [ball("boulder", [0, 1.36, -.06], [2.10, 2.48, 2.10], C), ball("jowl", [0, .70, .0], [1.98, 1.50, 1.90], C, blend=.25), box("base", [0, .30, -.05], [1.35, .60, 1.30], C, round=.5, blend=.25)]
    m = [ball("cheek", [.50, .86, .58], [.78, .70, .66], C, blend=.16, **M), ball("mouth_mass", [0, .60, .80], [1.12, .62, .50], C, blend=.14), ball("chin", [0, .24, .72], [.78, .38, .48], C, blend=.12), ball("brow_mass", [.30, 1.50, .80], [.80, .30, .34], C, blend=.10, **M),
         ball("socket", [.41, 1.245, 1.11], [.66, .36, .36], C, blend=.05, mode="sub", **M)]
    nose = [spl("bridge", [(0, 1.50, .90, .11), (0, 1.32, .97, .12), (0, 1.12, 1.03, .165), (0, 1.00, 1.07, .18)], C, .08), ball("wing", [.235, .945, 1.03], [.34, .30, .36], C, blend=.05, **M)]
    F0 = Skin2(core+m); F1 = Skin2(core+m+nose)
    lips = [lay("upper_lip", F0, front, [(0, .735), (.15, .765), (.34, .715), (.505, .575)], [.092, .108, .096, .050], .012, C, .02, **M), lay("lower_lip", F0, front, [(0, .478), (.17, .482), (.36, .505), (.495, .560)], [.105, .108, .088, .046], .010, C, .02, **M)]
    fr = [*core, *m, *nose, *lips, cutline("mouth", Skin2(core+m+lips), front, [(-.52, .560), (-.34, .605), (-.15, .632), (0, .612), (.15, .632), (.34, .605), (.52, .560)], [.022, .034, .040, .040, .040, .034, .022], G, .050),
          ball("nostril", [.165, .845, 1.115], [.15, .10, .16], G, mode="sub", blend=.01, **M), cutline("wing_line", F1, front, [(.26, 1.14), (.39, 1.05), (.43, .93), (.38, .835)], .024, G2, .022, blend=.014, **M),
          cutline("cheek_fold", F1, front, [(.46, .93), (.60, .80), (.68, .64), (.67, .48)], [.030, .036, .034, .026], G2, .024, blend=.03, **M), ball("philtrum", [0, .845, 1.09], [.11, .13, .12], C, mode="sub", blend=.02),
          eye("eye", F0, front, (.405, 1.235), .235, C, C, G, 4, 1.02, .10, 1.05, **M), lay("lid_fold", F0, front, [(.16, 1.30), (.29, 1.375), (.45, 1.385), (.62, 1.29)], [.028, .036, .036, .024], -.006, C, .01, **M),
          cutline("frown", F1, front, [(.075, 1.50), (.085, 1.42), (.060, 1.35)], .022, G2, .020, blend=.01, **M)]
    # helmet: thicker shells of the boulder, clipped
    fat = lambda g, *clip: [ball("round", [0, 1.36, -.06], [2.10+2*g, 2.48+2*g, 2.10+2*g], C), *clip]
    up = lambda y, a=0, n="edge": box(n, R([0, y+2, 0]), [6, 4, 6], C, mode="intersect", rotate=[a, 0, 0]); dn = lambda y, a=0: box("top", R([0, y-2, 0]), [6, 4, 6], C, mode="intersect", rotate=[a, 0, 0])
    cap = grp("Cap", fat(.045, up(1.60, -5)), blend=.0); band = grp("Band", [*fat(.115, up(1.555, -5), dn(1.865, -5)), *[grp(f"line{i}", [box("s", [0, y, 0], [6, .03, 6], G, rotate=[-5, 0, 0])], mode="seam", blend=.022) for i, y in enumerate((1.625, 1.795))]], blend=0)
    crest = grp("Crown_strap", [*fat(.095, box("w", [0, 2.2, 0], [.50, 2, 6], C, mode="intersect"), up(1.7, -5)), box("strap_line", [.17, 2.2, 0], [.03, 3, 6], G, mode="seam", blend=.022, **M)])
    cross = grp("Side_strap", [*fat(.080, box("w", [0, 2.2, -.12], [6, 2, .44], C, mode="intersect"), up(1.7, -5)), box("strap_line", [0, 2.2, -.12], [6, 3, .24], G, mode="seam", blend=.020)])
    flap = grp("Flap", [ball("round", [0, 1.36, -.06], [2.24, 2.62, 2.24], C), ball("jowl", [0, .70, 0], [2.13, 1.66, 2.04], C, blend=.25), box("w", [1, 1.10, .30], [2, 1.12, .34], C, mode="intersect", round=.15, rotate=[-6, 0, 0]), box("flap_line", [1, 1.10, .30], [3, .90, .20], G, mode="seam", blend=.020, rotate=[-6, 0, 0])], mirror="x")
    Fe = Skin2(core); q, nn = on(Fe, side(), (-.16, 1.10)); 
    ear = grp("Ear", [box("shell", [0, .06, 0], [.34, .62, .20], C, round=.55), cutline("ear_curl", Skin2([box("shell", [0, .06, 0], [.34, .62, .20], C, round=.55)]), front, [(-.07, -.02), (-.09, .16), (-.03, .26), (.06, .24), (.085, .12), (.03, .05)], .026, G, .030),
                      cyl("spool", [0, -.26, .04], .165, .20, C, axis="z", round=.22), cyl("dish", [0, -.26, .15], .115, .08, G2, axis="z", mode="sub"), cyl("stud", [0, -.26, .08], .050, .14, C, axis="z", round=.3)], at=R(q), rotate=frame(nn, (0, 1, 0)), mirror="x")
    Fh = Skin2(fat(.115)); em = []
    q, nn = on(Fh, front, (0, 1.76)); em.append(grp("Emblem", [box("plate", [0, .06, .0], [.60, .56, .16], C, round=.25), box("plate_line", [0, .06, 0], [.47, .43, 1], G, mode="seam", blend=.020, round=.2), box("bar", [0, -.075, .08], [.32, .075, .08], C, round=.4), *[box(f"claw{i}", [.115*i, .115, .08], [.075, .24, .08], C, round=.5, rotate=[0, 0, -9*i]) for i in (-1, 0, 1)]], at=R(q), rotate=frame(nn, (0, 1, 0))))
    for i, az in enumerate((33, 58)):
        q, nn = on(Fh, around(-.06), (az, 1.71+.0*i-.05*i)); em.append(grp(f"Disc{i}", [cyl("disc", [0, 0, 0], .118, .12, C, axis="z", round=.2), cyl("hole", [0, 0, .07], .048, .10, G, axis="z", mode="sub")], at=R(q), rotate=frame(nn, (0, 1, 0)), mirror="x"))
    # flat back with hanging braids
    bk = [box("flat_back", [0, 1, -2.02], [6, 6, 2.2], C, mode="sub", blend=.05), *[grp(f"braid{i}", [box("cord", [x, .86, -.90], [.16, 1.30, .16], C, round=.6), ball("knot", [x, .92, -.93], [.31, .275, .26], C, repeat=lin(1, 5, 1, 0, .235, 0)), ball("tassel", [x, .27, -.92], [.22, .26, .20], C)], blend=.006) for i, x in enumerate((-.54, -.18, .18, .54))]]
    whole = [grp("Face", fr), cap, band, crest, cross, flap, ear, *em, *bk]; Fw = Skin2([*core, *m, *fat(.10)])
    wear = [box("break_side", [-1.06, 2.16, .42], [.62, .66, .80], G2, rotate=[18, 24, 38], mode="sub", blend=.02), box("chip_jaw", [.70, .13, .62], [.52, .26, .42], G2, rotate=[24, 40, 12], mode="sub", blend=.02), box("chip_jaw2", [-.78, .10, .42], [.40, .34, .50], G2, rotate=[14, -25, -30], mode="sub", blend=.02), box("chip_nose", [.13, 1.03, 1.285], [.20, .13, .12], G2, rotate=[20, 25, 40], mode="sub", blend=.012),
            box("chip_band", [.93, 1.80, .62], [.20, .16, .24], G2, rotate=[30, 20, 40], mode="sub", blend=.012),
            *pits("dimple", Fw, around(-.06), [(-24, 2.12, .15), (-34, 2.25, .11), (24, 2.20, .13), (44, 2.05, .11), (74, 2.12, .15), (100, 2.02, .12), (-62, 1.02, .10), (57, .52, .11), (30, .36, .08)], G2, .55, .015),
            cutline("crack", Fw, front, [(-.86, 1.50), (-.74, 1.30), (-.79, 1.12), (-.66, .92), (-.71, .74), (-.60, .56)], [.022, .024, .020, .020, .018, .010], G, .024, curvature=0)]
    about = ("Mass: one basalt boulder, widest at the cheeks, sitting on its flat underside. Cut: eye sockets, nostrils, mouth line, folds beside nose and mouth, flat back. Added on the same surface: heavy brow, broad flat nose, full downturned lips, lidded eyes with drilled irises, ears with spools. "
             "The helmet is the boulder's own shape made thicker and clipped: cap, grooved band, two crossing straps, cheek flaps, a front plate with three claws, discs. Four braids on the back. Wear: one large break, flakes at the foot, ground dimples, a crack.")
    return about, tags("statue", ["olmec head", "colossal head", "giant stone head", "stone face", "boulder head", "monument"], "ground", {"Stone": {"material": "basalt", "finish": ["carved"], "condition": ["weathered", "chipped"]}}, depicts="head", setting=["ruins", "forest"]), [L("Stone", [*whole, *wear, ground(C, .04)], .85)]


# ---------------------------------------------------------------- chacmool, 1.5 m; modelled along z (feet to +z), turned so that the feet point to +x
def statue_chacmool():
    C, G, G2, RD, RF = "#c4b594", "#766a50", "#a29374", "#a1402e", "#b5684c"
    trunk_ = [spl("trunk", [(0, .33, .20, .150), (0, .385, .02, .155), (0, .46, -.18, .165), (0, .55, -.36, .165), (0, .60, -.44, .140)], C), ball("chest", [0, .53, -.34], [.56, .30, .34], C, blend=.05, rotate=[-32, 0, 0]), ball("seat", [0, .28, .18], [.44, .28, .36], C, blend=.05), box("block_below", [0, .27, -.20], [.34, .34, .62], C, round=.4, blend=.05)]
    arm = [spl("upper_arm", [(.20, .635, -.42, .098), (.285, .58, -.45, .100), (.315, .42, -.50, .086), (.315, .245, -.545, .080)], C, .02, **M), spl("forearm", [(.315, .240, -.54, .080), (.285, .315, -.36, .074), (.225, .43, -.17, .060), (.185, .515, -.05, .050)], C, .006, **M)]
    leg = [spl("thigh", [(.12, .30, .16, .125), (.155, .50, .32, .118), (.165, .655, .465, .095)], C, .03, **M), spl("shin", [(.165, .665, .475, .092), (.165, .48, .480, .088), (.160, .25, .450, .066)], C, .012, **M), ball("knee", [.166, .685, .495], [.18, .165, .17], C, blend=.02, **M)]
    foot = [box("foot", [.160, .200, .545], [.150, .090, .300], C, round=.8, **M), ball("instep", [.160, .225, .500], [.135, .130, .230], C, blend=.02, **M), S("cylinder", "sole", [.160, .165, .545], [.180, .040, .350], G2, round=.2, **M), rod_strap(), *[box(f"toe{i}", [.160+.029*(i-1.5), .222, .70], [.012, .08, .10], G, mode="seam", blend=.008, **M) for i in range(1, 3)]]
    F = Skin2(trunk_+arm+leg)
    hand_ = [spl(f"finger{i}", [(.195, .520+.026*i, -.075+.012*i, .024), (.186, .545+.026*i, .000, .024), (.150, .562+.024*i, .062, .019)], C, .003, **M) for i in range(3)]
    up_leg = wrap([(.12, .30, .16), (.155, .50, .32), (.165, .655, .465)], up=(0, 1, -1)); shin = wrap([(.165, .665, .475), (.165, .48, .480), (.160, .25, .450)], up=(0, 0, 1)); ua = wrap([(.285, .58, -.45), (.315, .42, -.50), (.315, .245, -.545)], up=(0, 0, -1))
    rg = lambda n, FF, v, t, r, off, c, **k: lay(n, FF, v, [(t, a) for a in range(0, 400, 40)], r, off, c, **M, **k)
    Fa, Fl, Fs = Skin2(arm[:1]), Skin2(leg[:1]), Skin2(leg[1:2])
    dress = [*[rg(f"armlet{i}", Fa, ua, .30+.10*i, .017, .004, C) for i in range(2)], rg("armlet_paint", Fa, ua, .35, .013, .003, RD, mode="sub"), *[rg(f"knee_band{i}", Fs, shin, .34+.09*i, .016, .004, C) for i in range(2)], rg("knee_paint", Fs, shin, .385, .013, .003, RD, mode="sub"), rg("anklet", Fs, shin, .88, .018, .004, C)]
    fr_ch = look((0, .56, -.32), 0, 52); Fc = Skin2(trunk_)
    bib = [lay("collar", Fc, fr_ch, [(0, -.025), (.07, -.005), (.14, .05), (.185, .13)], .022, .004, C, **M), cutline("collar_paint", Fc, fr_ch, [(0, -.075), (.085, -.050), (.165, .005), (.22, .09)], .014, RD, .012, **M)]
    q, nn = on(Fc, fr_ch, (0, -.105)); bib.append(grp("breastplate", [box("plate", [0, 0, 0], [.20, .105, .05], C, round=.2), box("wing", [.105, .012, 0], [.10, .070, .045], C, round=.3, rotate=[0, 0, 28], **M), box("field", [0, 0, .028], [.135, .055, .022], RD, mode="sub", round=.2), cyl("boss", [0, 0, .018], .021, .022, C, axis="z", round=.3)], at=R(q), rotate=frame(nn, (0, 1, 0))))
    prof = [[.075, -.050], [.120, -.045], [.150, -.020], [.163, .015], [.166, .050], [.158, .062]]
    bowl = grp("Bowl", [lathe("bowl", [0, .598, .015], prof, C), lathe("hollow", [0, .612, .015], [[.03, -.022], [.095, -.012], [.122, .012], [.130, .06]], RF, mode="sub"), cyl("bowl_line", [0, .628, .015], .3, .014, RD, mode="seam", blend=.011)])
    cloth = [box("apron", [0, .335, .335], [.115, .30, .05], C, round=.25, rotate=[-22, 0, 0]), box("apron_line", [0, .335, .350], [.070, .24, .06], RD, mode="seam", blend=.009, rotate=[-22, 0, 0]), rg("belt", Skin2(trunk_), wrap([(0, .33, .22), (0, .385, .02), (0, .46, -.18)]), .30, .020, .004, C)]; cloth[-1].pop("mirror")
    # head, chin at 0, headdress top at 1.25, set at .30 of that size, turned to look over the shoulder
    H = [box("face", [0, .40, .02], [.74, .82, .70], C, round=.55), box("jaw", [0, .17, .09], [.60, .34, .58], C, round=.6, blend=.08), ball("cheek", [.21, .32, .30], [.28, .28, .20], C, blend=.07, **M), box("brow", [0, .655, .31], [.68, .13, .20], C, round=.6, blend=.04), ball("socket", [.175, .520, .44], [.30, .19, .20], C, mode="sub", blend=.03, **M), ball("mouth_mass", [0, .19, .36], [.42, .24, .16], C, blend=.05)]
    F0 = Skin2(H); H += [box("nose", [0, .455, .405], [.115, .32, .16], C, round=.4, blend=.02, rotate=[-12, 0, 0]), ball("wing", [.070, .325, .425], [.13, .11, .14], C, blend=.02, **M), eye("eye", F0, front, (.175, .510), .118, C, C, G, 2, 1.05, .08, 1.1, **M),
          lay("upper_lip", F0, front, [(0, .232), (.08, .238), (.165, .205)], [.036, .038, .022], .006, C, .006, **M), lay("lower_lip", F0, front, [(0, .140), (.08, .142), (.160, .180)], [.040, .040, .022], .005, C, .006, **M), box("mouth", [0, .188, .45], [.29, .042, .16], RD, round=.6, mode="sub")]
    H += [box("hood", [0, .52, -.12], [.90, 1.00, .62], C, round=.25), box("cap", [0, .905, -.01], [.98, .36, .84], C, round=.14), box("cap_lines", [0, .905, 0], [3, .20, 3], G, mode="seam", blend=.016), box("cap_top", [0, 1.10, -.04], [.76, .16, .66], C, round=.2), *[grp(f"rosette{i}", [cyl("disc", [x, .905, .42], .098, .09, C, axis="z", round=.2), cyl("eye", [x, .905, .46], .050, .06, RD, axis="z", mode="sub")]) for i, x in enumerate((-.29, 0, .29))],
          grp("Side", [cyl("side_disc", [.49, .905, .02], .115, .10, C, axis="x", round=.2), cyl("side_eye", [.55, .905, .02], .060, .06, RD, axis="x", mode="sub"), box("ear_plate", [.455, .36, .06], [.17, .62, .36], C, round=.18), box("plate_field", [.54, .36, .06], [.05, .48, .23], RF, round=.15, mode="sub"), box("plate_bar", [.505, .36, .06], [.08, .34, .085], C, round=.3), cyl("plate_stud", [.455, .10, .245], .052, .05, C, axis="z", round=.3)], mirror="x"),
          box("hair_lines", [0, .30, -.42], [.03, .62, .12], G, mode="seam", blend=.018, repeat=lin(5, 1, 1, .16, 0, 0))]
    head = grp("Head", H, at=[0, .715, -.455], rotate=[0, -64, 0], size=.33); neck = spl("neck", [(0, .62, -.44, .115), (0, .77, -.455, .100)], C, .03)
    slab = [box("slab", [0, .078, .0], [.78, .160, 1.50], C, round=.10), box("slab_line", [0, .105, 0], [3, .012, 4], G, mode="seam", blend=.010)]
    slab += [plane(f"break{i}", p, n, G2, blend=.008) for i, (p, n) in enumerate((((.36, .12, .70), (.8, .5, 1)), ((-.37, .11, -.70), (-1, .35, -.8)), ((-.33, .14, .73), (-.5, 1, 1.0)), ((.375, .14, -.30), (1, 1.1, .1))))]
    body = [*trunk_, neck, *arm, *leg]
    wear = [box("chip_knee", [.235, .745, .53], [.10, .08, .10], G2, rotate=[30, 30, 40], mode="sub", blend=.006), box("chip_bowl", [-.13, .665, .10], [.09, .06, .09], G2, rotate=[20, 40, 30], mode="sub", blend=.005), cutline("crack", F, side(-1), [(-.44, .66), (-.40, .60), (-.42, .54), (-.35, .48)], [.010, .011, .010, .010], G, .010, curvature=0),
            *pits("pit", F, side(-1), [(-.47, .46, .035), (-.50, .38, .026), (.44, .52, .032), (.30, .42, .04)], G2), *pits("pit2", F, side(1), [(-.50, .50, .036), (.35, .46, .04), (.47, .40, .028)], G2)]
    whole = grp("Figure", [grp("Slab", slab), grp("Body", body), *foot, *cloth, *dress, *bib, bowl, *hand_, head, *wear], rotate=[0, 90, 0])
    about = ("Carved with its slab from one block; modelled along its length. Mass: a blended trunk that rises to the shoulders, thighs and shins folded up, arms propped on the elbows; mirrored but for the head, which looks out over the side. Cut: bowl, eye sockets, mouth, fields of breastplate, ear plates and rosettes. "
             "Added: square headdress with rosettes, bib, butterfly breastplate, armlets, knee bands, sandals, loincloth. Red paint survives only in the recesses: it is the colour of those cutters. Wear: broken slab corners, chips at knee and bowl, pits, a crack.")
    return about, tags("statue", ["chacmool", "chac mool", "reclining statue", "aztec statue", "maya statue", "toltec statue", "sacrificial altar"], "ground", {"Stone": {"material": "limestone", "finish": ["carved", "painted"], "condition": ["weathered", "chipped"]}}, depicts="human", setting=["ruins", "shrine"]), [L("Stone", [whole, ground(C)], .88)]


# ---------------------------------------------------------------- standing tiki, 2.3 m
def statue_tiki_large():
    D, DD, DL = "#744629", "#2e1a10", "#8c5936"; tone_ = {W: D, WD: DD, WL: DL, WM: "#4e2e1b"}
    def dark(x): return [dark(q) for q in x] if isinstance(x, list) else {**x, **({"color": tone_.get(x["color"], x["color"])} if "color" in x else {}), **({"children": dark(x["children"])} if "children" in x else {})}
    y0, f = 1.475, .70
    base = [ball("skull", [0, .54, 0], [.96, 1.20, .84], W), box("jaw_block", [0, .34, .04], [.76, .62, .70], W, round=.5, blend=.12)]
    v = lambda u, y: round_y(0)(math.degrees(u/.42), y)
    H, shell = whakairo_face(base, v, g=.0165, wide=1.36, pitch=.066, tongue=(.25, .27), fine=False)
    s = Skin(base, v)
    H += [s.cut("cheek_scroll", [(.40, .66), (.44, .56)]+spiral(.56, .40, .135, .018, 2.2, 150, -1), .018), s.cut("fore1", smooth([(0, .80), (.12, .865), (.26, .90), (.42, .875)], 3), .018), s.cut("fore2", smooth([(0, .89), (.12, .950), (.25, .975), (.40, .945)], 3), .018),
          ball("topknot", [0, 1.17, -.06], [.40, .34, .38], WL, blend=.02), cyl("tie", [0, 1.065, -.05], .185, .075, W, round=.5), box("comb_lines", [0, 1.2, -.06], [.02, .5, .8], WD, mode="seam", blend=.018, repeat=lin(4, 1, 1, .085, 0, 0)),
          box("ear", [.475, .54, -.06], [.13, .34, .20], W, round=.6, blend=.02, **M), s.cut("back_scroll", [(math.pi*.42-u, y) for u, y in [(.06, .10), (.06, .40)]+spiral(.26, .56, .20, .02, 2.2, 180, -1)], .018)]
    body = [ball("chest", [0, 1.375, .0], [.68, .42, .42], W), ball("belly", [0, 1.17, .085], [.56, .52, .50], W, blend=.06), ball("hips", [0, .975, .0], [.60, .34, .44], W, blend=.06), spl("neck", [(0, 1.42, 0, .19), (0, 1.60, .02, .20)], W, .05)]
    leg = [spl("thigh", [(.145, .985, -.01, .155), (.255, .935, .09, .178), (.315, .815, .165, .145)], W, .03, **M), spl("shin", [(.315, .80, .165, .130), (.300, .66, .085, .120), (.265, .50, .045, .096)], W, .012, **M), ball("foot", [.268, .465, .150], [.225, .155, .36], W, blend=.012, **M), ball("buttock", [.155, .97, -.135], [.32, .32, .26], W, blend=.03, **M)]
    arm = [spl("arm", [(.24, 1.475, -.01, .125), (.385, 1.435, -.005, .135), (.470, 1.285, .0, .118), (.485, 1.135, .035, .102)], W, .02, **M), spl("forearm", [(.485, 1.130, .035, .100), (.410, 1.085, .175, .088), (.285, 1.115, .285, .072)], W, .006, **M)]
    B = body+leg+arm; k = Skin(B, view([0, 0, 0])); fin = [spl(f"finger{i}", [(.285, 1.150-.055*i, .295, .036), (.185, 1.185-.062*i, .335, .034), (.075, 1.195-.066*i, .338, .026)], WL, .004, **M) for i in range(3)]
    Kt = Skin(B, view([.265, .915, .10], 42, 4)); Ks = Skin(B, view([.42, 1.40, 0], 48, 14)); Kb = Skin(B, view([.165, .97, -.13], 180-18, 0)); Kc = Skin(body, view([0, 0, 0]))
    sp = lambda K, n, r, t, a, h, g=.0155, turns=1.55: K.cut(n, [p[:2] for p in double(0, 0, r, turns, a, h, g, per=10)], g, off=.001)
    marks = [sp(Kt, "thigh_spiral", .148, .016, 100, 1), sp(Ks, "shoulder_spiral", .108, .014, 60, -1, .0125), sp(Kb, "seat_spiral", .125, .014, 80, 1, .014),
             *[k.cut(f"toe{i}", [(.232+.050*i, .520), (.230+.053*i, .475), (.230+.055*i, .430)], .013) for i in range(2)], *[Kc.cut(f"rib{i}", [(.045, 1.335-.0*i+.055*i), (.13, 1.345+.055*i), (.22, 1.400+.045*i)], .0135) for i in range(2)]]
    Fa = Skin2(arm); fa = wrap([(.385, 1.435, -.005), (.470, 1.285, 0), (.485, 1.135, .035)], up=(0, 0, 1)); Fl = Skin2(leg[1:2]); sh = wrap([(.315, .80, .165), (.300, .66, .085), (.265, .50, .045)], up=(0, 0, 1))
    marks += [lay(f"arm_band{i}", Fa, fa, [(t, a) for a in range(0, 400, 40)], .015, .002, WD, mode="sub", **M) for i, t in enumerate((.60, .74))]+[lay(f"shin_band{i}", Fl, sh, [(t, a) for a in range(0, 400, 40)], .015, .002, WD, mode="sub", **M) for i, t in enumerate((.50, .64, .78))]
    maro = grp("Maro", [box("apron", [0, .765, .155], [.27, .48, .11], WL, round=.25, rotate=[4, 0, 0]), box("taper", [.215, .72, .2], [.2, .8, .8], WL, rotate=[0, 0, 9], mode="sub", **M), grp("chevrons", [box("stroke", [.055, .035, 0], [.026, .16, .06], WD, rotate=[0, 0, -56], **M)], at=[0, .72, .225], repeat=lin(1, 4, 1, 0, .085, 0), mode="sub")])
    Fb = Skin2(body); belt = [lay("belt", Fb, around(0), [(az, .985) for az in range(0, 400, 30)], .030, .006, WL)]
    post = [cyl("post", [0, .205, .02], .43, .41, W, round=.06), cyl("post_line", [0, .335, .02], .6, .026, WD, mode="seam", blend=.018), cyl("post_line2", [0, .075, .02], .6, .026, WD, mode="seam", blend=.018),
            grp("post_notches", [box("notch", [0, 0, 0], [.045, .30, .09], WD, rotate=[0, 0, 38])], at=[0, .205, .02], repeat=rad(16, .43), mode="sub"), box("post_clip", [0, 5, 0], [9, 10, 9], W, mode="intersect")]
    # the notches end between the two lines
    post = [post[0], grp("notched_band", [grp("n", [box("notch", [0, 0, 0], [.05, .40, .09], WD, rotate=[0, 0, 38])], at=[0, .205, .02], repeat=rad(16, .43)), box("extent", [0, .205, 0], [3, .20, 3], WD, mode="intersect")], mode="sub"), post[1], post[2]]
    wear = [box("split", [.12, .10, -.42], [.018, .9, .30], WD, mode="seam", blend=.012, rotate=[0, 0, 4]), box("chip_post", [-.36, .40, .28], [.16, .12, .16], WM, rotate=[25, 40, 15], mode="sub", blend=.008)]
    wood = dark([grp("Post", post+wear), grp("Body", [*B, *fin, *marks]), *belt, maro, grp("Head", H, at=[0, y0, .055], size=f)])
    about = ("Mass: a freed figure on the stump of its own log: big head, barrel chest and belly, arms cut clear of the sides, bent legs, one blended body, mirrored. Cut: eye beds, mouth, double spirals on thighs, shoulders and seat, scrolls on cheeks and back of the head, bands on arms and shins, notched band round the post. "
             "Added: brow, nose, lips, short tongue, topknot, three-fingered hands on the belly, belt and apron. Paua shell rings with a dark pupil sit in the eye beds.")
    return about, tags("statue", ["tiki", "tiki statue", "wooden idol", "ancestor figure", "maori carving", "totem"], "ground", {"Wood": {"material": "lumber", "finish": ["carved"], "condition": ["weathered"]}, "Shell": {"material": "shell", "finish": ["polished"]}}, depicts="ancestor", setting=["village"]), [L("Wood", wood, .55), L("Shell", [grp("Eyes", shell, at=[0, y0, .055], size=f)], .2)]


# ---------------------------------------------------------------- terracotta head, .5 m, modelled four times larger
def statue_nok_head():
    C, G, IN, FR, CL = "#ad6844", "#6e3c26", "#4a281b", "#cf9468", "#b8734d"
    m = [ball("skull", [0, 1.08, -.02], [1.12, 1.22, 1.18], C), ball("jaw", [0, .74, .06], [.88, .66, .88], C, blend=.12), ball("chin", [0, .50, .34], [.36, .20, .28], C, blend=.08), ball("mouth_mass", [0, .69, .44], [.50, .32, .30], C, blend=.08), cyl("neck", [0, .27, -.03], .33, .56, C, blend=.05),
         ball("eye_bed", [.235, 1.005, .60], [.42, .28, .20], C, mode="sub", blend=.05, **M), ball("cheekbone", [.27, .84, .40], [.26, .20, .20], C, blend=.07, **M)]
    F = Skin2(m)
    nose = [box("nose", [0, .955, .585], [.15, .34, .16], C, round=.6, blend=.04, rotate=[-14, 0, 0]), ball("wing", [.085, .835, .600], [.17, .14, .18], C, blend=.03, **M), ball("nostril", [.070, .790, .660], [.070, .060, .12], IN, mode="sub", **M)]
    lips = [lay("upper_lip", F, front, [(0, .735), (.08, .752), (.17, .725), (.225, .685)], [.050, .054, .042, .020], .010, C, .01, **M), lay("lower_lip", F, front, [(0, .625), (.09, .622), (.17, .640), (.220, .675)], [.054, .054, .040, .020], .010, C, .01, **M)]
    q, nn = on(F, front, (.235, 1.000)); T_ = rot(frame(nn, (0, 1, 0))) @ rot([0, 0, 5]); W_, HU, HD = .185, .085, .135
    ey = [grp("eye", [ball("bulge", [0, -.01, -.035], [.40, .27, .20], C, blend=0)], at=R(q), rotate=euler(T_), blend=.02, **M)]; Fe = Skin2(m+ey)
    tr = [(.052, 1.078), (.235, 1.094), (.425, 1.058), (.335, .955), (.238, .865), (.135, .958), (.052, 1.078), (.235, 1.094)]
    ey += [{**lay("triangle", Fe, front, tr, .021, .002, G, mode="sub", **M), "curvature": 0}, lay("upper_lid", Fe, front, [(.040, 1.100), (.14, 1.128), (.25, 1.133), (.36, 1.118), (.445, 1.070)], [.022, .030, .032, .030, .022], .006, C, .006, **M)]
    brow = [lay("brow", F, front, [(.055, 1.175), (.15, 1.235), (.28, 1.245), (.40, 1.195), (.475, 1.105)], [.026, .034, .036, .034, .024], .008, CL, **M)]
    # hair: a rolled hairline, a cap, buns
    Fh = around(-.02); FF = Skin2(m); hair = [grp("cap", [ball("cap", [0, 1.10, -.05], [1.20, 1.30, 1.22], C), box("cap_edge", [0, 2.36, -.10], [4, 2, 4], C, mode="intersect", rotate=[-17, 0, 0]), *[box(f"row{i}", [0, 1.1, -.05], [.02, 4, 4], G, mode="seam", blend=.026, rotate=[0, 15+30*i, 0]) for i in range(6)]], blend=0)]
    for i, (a, y) in enumerate(((0, 1.405), (17, 1.400), (34, 1.38), (51, 1.345), (67, 1.295), (82, 1.235))): q, nn = on(FF, Fh, (a, y), .015); hair.append(ball(f"curl{i}", R(q), [.170]*3, CL, blend=.004, **(M if a else {})))
    hair += [grp("temple_braid", [ball(f"plait{i}", [.575-.012*i, 1.10-.105*i, .175+.012*i], [.105, .135, .125], CL, blend=.006) for i in range(4)], mirror="x")]
    def bun(n, at, dirn, w, h, cut_=None):
        k = [ball("bun", [0, h*.40, 0], [w, h, w], C), cyl("tie", [0, h*.03, 0], w*.44, h*.13, CL, round=.6), *[box(f"comb{i}", [0, h*.60, 0], [.02, h*1.1, w*2], G, mode="seam", blend=.026, rotate=[0, 60*i+10, 0]) for i in range(3 if not cut_ else 0)], ball("knob", [0, h*.89, 0], [w*.34, h*.20, w*.34], CL)]
        if cut_: k = [k[0], k[1], box("break", [0, h*.18+1, 0], [3, 2, 3], FR, mode="sub", rotate=cut_), box("break2", [.12, h*.16+1, .1], [2, 2, 2], FR, mode="sub", rotate=[-20, 20, 14])]
        d = unit(dirn); return grp(n, k, at=R(at), rotate=frame(np.cross([1, 0, 0], d) if abs(d[0]) < .9 else [0, 0, 1], d))
    buns = [bun("Bun_top", (0, 1.70, -.02), (0, 1, .04), .48, .46), bun("Bun_left", (.37, 1.52, .06), (.62, 1, .12), .40, .38), bun("Bun_right", (-.37, 1.52, .06), (-.62, 1, .12), .40, .38, (12, 0, 14)), bun("Bun_back_l", (.30, 1.42, -.42), (.5, .75, -.8), .36, .34), bun("Bun_back_r", (-.30, 1.42, -.42), (-.5, .75, -.8), .36, .34)]
    qe, ne = on(F, side(), (-.02, .96)); ear = grp("Ear", [ball("shell", [0, 0, 0], [.18, .30, .15], C), ball("cup", [.0, .02, .07], [.085, .17, .09], G, mode="sub"), cyl("lobe_ring", [0, -.155, .02], .060, .08, CL, axis="z", round=.3), cyl("lobe_hole", [0, -.155, .06], .026, .16, IN, axis="z", mode="sub")], at=R(qe), rotate=frame(ne, (0, 1, 0)), mirror="x")
    Fn = Skin2([cyl("neck", [0, .27, -.03], .33, .56, C)]); beads = [lay(f"neck_ring{i}", Fn, around(-.03), [(a, y) for a in range(0, 400, 30)], .042, .012, CL) for i, y in enumerate((.405, .315))]
    beads.append(grp("neck_notches", [box("notch", [0, 0, 0], [.022, .30, .05], G)], at=[0, .36, -.03], repeat=rad(22, .385), mode="sub"))
    solid = [*m, *nose, *lips, cutline("mouth", Skin2(m+lips), front, [(-.21, .682), (-.1, .690), (0, .686), (.1, .690), (.21, .682)], [.018, .030, .034, .030, .018], IN, .05), *ey, *brow, *hair, *buns, ear, *beads]
    hollow = [grp("hollow", [ball("inside", [0, 1.06, -.03], [.84, .92, .86], IN), cyl("neck_bore", [0, .3, -.03], .225, 1.4, IN)], mode="sub"), cyl("pupil", [.238, 1.005, .5], .048, .5, IN, axis="z", mode="sub", **M), box("mouth_hole", [0, .686, .5], [.17, .036, .5], IN, round=.5, mode="sub")]
    wear = [box("neck_break", [.24, .015, .28], [.44, .36, .5], FR, rotate=[8, 24, 38], mode="sub", blend=.006), box("neck_break2", [-.26, -.03, .22], [.36, .22, .5], FR, rotate=[-6, -20, -24], mode="sub", blend=.006), box("neck_break3", [-.12, -.04, -.36], [.34, .30, .4], FR, rotate=[10, 0, 30], mode="sub", blend=.006), box("neck_break4", [.36, -.02, -.06], [.34, .24, .34], FR, rotate=[0, 12, -20], mode="sub", blend=.006),
            box("chip_brow", [-.40, 1.225, .50], [.14, .09, .12], FR, rotate=[20, 30, 35], mode="sub", blend=.004), cutline("crack", F, front, [(.46, .92), (.40, .80), (.42, .72), (.33, .60), (.34, .52)], [.014, .016, .014, .014, .010], G, .018, curvature=0)]
    about = ("Hollow clay head, broken off at the neck. Mass: skull, jaw and neck blended, then really hollowed: a ball and a bore, open below, and pierced through pupils and mouth. Cut: triangle round each eye, nostrils, combed grooves on the buns, partings, jagged neck edge in paler clay. "
             "Added: arched brows, lids, broad nose, full lips, a row of curls, temple braids, five tied buns (one snapped off to a stump), ears with rings, two notched neck rings. Modelled at four times the size and shrunk.")
    return about, tags("statue", ["nok head", "terracotta head", "clay head", "african sculpture", "bust", "ancient head"], "surface", {"Terracotta": {"material": "terracotta", "condition": ["broken", "chipped"]}}, depicts="head", setting=["ruins", "home"]), [L("Terracotta", [grp("Head", [*solid, *hollow, *wear, ground(C)], size=.25)], .85)]


# ---------------------------------------------------------------- bronze leopard, .8 m, modelled twice as large
def statue_leopard_bronze():
    C, G, CL = "#94713a", "#3d2d16", "#ab8746"; top = .09
    low = .86
    def Y(p): return (p[0], p[1]*low+top, *p[2:])
    trunk_ = [spl("barrel", [Y(p) for p in ((0, .80, .44, .205), (0, .775, .22, .228), (0, .775, -.05, .212), (0, .80, -.32, .205), (0, .80, -.50, .180))], C), spl("neck", [Y(p) for p in ((0, .87, .38, .200), (0, .95, .50, .190), (0, 1.02, .60, .180))], C, .06), ball("chest", list(Y((0, .74, .46))), [.32, .40, .30], C, blend=.06)]
    legs = []
    for sg, dz in ((1, .05), (-1, -.05)):
        j = {k: A(Y((sg*x, y, z))) for k, (x, y, z) in dict(top=(.085, .93, .30), sho=(.130, .70, .46), elb=(.150, .56, .33), wri=(.155, .28, .36+dz), foot=(.155, 0, .375+dz)).items()}; legs.append(foreleg(f"fore{sg}", j, .102, C, paw=dict(w=.215, l=.27, h=.115, toes=4, claw=.03, turn=5, horn=CL), blend=.04))
        j = {k: A(Y((sg*x, y, z))) for k, (x, y, z) in dict(hip=(.080, .90, -.36), but=(.100, .76, -.58), sti=(.155, .55, -.29), hock=(.155, .29, -.555-dz), foot=(.160, 0, -.475-dz)).items()}; legs.append(hindleg(f"hind{sg}", j, .108, C, paw=dict(w=.210, l=.27, h=.115, toes=4, claw=.03, turn=5, horn=CL), blend=.04))
    lm = [x for a, _ in legs for x in a]; claws = [x for _, b in legs for x in b]
    tail = [Y(p) for p in ((0, .86, -.60, .062), (0, .93, -.76, .056), (0, 1.14, -.86, .052), (0, 1.36, -.78, .050), (0, 1.43, -.60, .050), (0, 1.33, -.47, .052), (0, 1.22, -.52, .054))]
    h = Head(C); at, ro, ln = Y((0, 1.045, .50)), (3, 0, 0), .60
    h.mass(ball("cranium", [0, .10, .26], [.80, .70, .76], C), ball("cheek", [.21, -.06, .34], [.40, .48, .48], C, blend=.07, **M), box("muzzle", [0, -.03, .58], [.50, .34, .42], C, round=.6, blend=.07), ball("jaw", [0, -.235, .50], [.42, .17, .52], C, blend=.03), ball("brow", [.17, .26, .46], [.28, .15, .22], C, blend=.05, **M))
    h.coat += [grp("gape", [ball("gape", [0, -.165, .72], [.72, .15, .66], G)], mode="sub"), grp("teeth", [box("row", [0, -.155, .565], [.37, .15, .34], CL, round=.5), box("gaps", [0, -.155, .7], [.018, .4, .6], G, mode="seam", blend=.016, repeat=lin(5, 1, 1, .062, 0, 0)), box("gaps_side", [0, -.155, .56], [1, .4, .018], G, mode="seam", blend=.016, repeat=lin(1, 1, 4, 0, 0, .07)), box("bite", [0, -.160, .6], [1, .022, 1], G, mode="seam", blend=.016)])]
    h.coat += [spl("fang_up", [(.155, -.075, .730, .036), (.162, -.150, .755, .032), (.162, -.225, .740, .014)], CL, **M), spl("fang_low", [(.110, -.255, .710, .032), (.113, -.185, .735, .026), (.113, -.120, .730, .013)], CL, **M)]
    h.eye((.205, .105, .50), 30, .115, .098, -10, iris=CL, brow=1.0, rim=C, pupil=(.42, .42), bulge=.55, sink=.02)
    h.coat += [ball("nose", [0, .080, .785], [.22, .12, .12], C, blend=.012), ball("nostril", [.062, .062, .835], [.050, .040, .05], G, mode="sub", **M)]
    h.ear((.285, .315, .20), (-8, 20, -34), .24, .27, c=C, inner=G, kind="round")
    hF = h.F; wv = look((.16, -.03, .62), 58, 0)
    h.coat += [groove(f"whisker{i}", hF, wv, [(-.09, .075-.055*i), (.03, .070-.060*i), (.15, .080-.075*i)], .016, G, .018, **M) for i in range(3)]+[groove("brow_line", hF, look((0, .3, .4), 0, 50), [(.03, -.10), (.045, .02), (.03, .15)], .016, G, .018, **M)]
    hd = h.place(at, ro, ln, .04); head = hd["coat"]; ey = hd["eyes"]
    coat = trunk_+lm; F = Hide(coat); tw = wrap([Y(p) for p in ((0, .80, -.56), (0, .775, -.05), (0, .80, .50))]); rings = []
    def punch(n, FF, v, p, r, w, sx=1, m=9, **k):
        """A ring struck round p; sx widens it where the first coordinate is not in metres."""
        rings.append(groove(n, FF, v, [(p[0]+r*sx*math.cos(2*math.pi*i/m), p[1]+r*(57.3/.21 if sx != 1 else 1)*math.sin(2*math.pi*i/m)) for i in range(m+2)], w, G, w*1.1, **M))
    LEN = 1.06; i = 0
    for ang, ts in ((24, (.10, .235, .37, .505, .64, .775)), (57, (.04, .17, .305, .44, .575, .71, .85)), (90, (.10, .24, .375, .51, .645, .79)), (122, (.46, .59))):
        for t in ts: punch(f"ring{i}", F, tw, (t, ang), .050, .0125, 1/LEN); i += 1
    sv = side()
    for z, y in ((-.36, .66), (.40, .62), (.325, .50), (-.44, .50)): punch(f"leg_ring{i}", F, sv, (z, y*low+top), .040, .0115); i += 1
    fh = look((0, .3, .3), 0, 60); hr = []
    for u, y in ((.13, .02), (.22, -.10), (.0, .17)): q, nn = on(hF, fh, (u, y)); hr.append(ball("dot", R(q), [.05]*3, G, mode="sub", **M))
    head[0]["children"] += hr
    nk = wrap([Y(p) for p in ((0, .80, .28), (0, .95, .50), (0, 1.02, .60))]); Fn = Hide(trunk_); loop_ = lambda t: [(t, a) for a in range(0, 400, 30)]
    collar = [lay(f"collar{i}", Fn, nk, loop_(t), r, .006, CL) for i, (t, r) in enumerate(((.50, .026), (.585, .034), (.67, .026)))]
    cF = Hide(collar[1:2]+trunk_); tk = [(.585, a) for a in range(0, 360, 24)]; rays = [nk(*p) for p in tk]; P, N = cF.hits(rays)
    for a in (0, 38, 76): 
        q, nn = on(Fn, nk, (.50, 180-a), .040); q = q-A([0, .030, 0]); b = [ball("bell", [0, -.030, 0], [.085, .095, .085], CL), box("slit", [0, -.070, 0], [.2, .035, .016], G, mode="sub"), cyl("loop", [0, .022, 0], .018, .04, CL)]; collar.append(grp(f"Bell{a}", b, at=R(q), **(M if a else {})))
    tw2 = wrap([p[:3] for p in tail]); Ft = Hide([spl("tail", tail, C)]); tb = [lay(f"tail_ring{i}", Ft, tw2, [(t, a) for a in range(0, 400, 45)], .013, .002, G, mode="sub") for i, t in enumerate((.22, .36, .50, .64, .78))]
    base = [box("base", [0, top/2, -.045], [.62, top, 1.36], C, round=.12), box("base_line", [0, top*.5, 0], [3, .016, 3], G, mode="seam", blend=.012)]
    cat = grp("Leopard", [*coat, spl("tail", tail, C, .03), *head, *rings, *claws, *tb, *collar, *ey])
    about = ("Cast in one with its plate. Mass: barrel, neck, muscled legs on broad paws, one side a step ahead of the other, head with an open square muzzle, tail in a raised curl. Cut: ring punches in staggered rows that follow the flank, gape, whisker lines, ear bowls, bands on the tail. "
             "Added: fangs and tooth row, lidded eyes, leaf ears, three-cord collar with bells. Modelled at twice the size and shrunk.")
    return about, tags("statue", ["bronze leopard", "benin leopard", "panther statue", "big cat statue", "royal leopard", "brass leopard"], "ground", {"Bronze": {"material": "bronze", "finish": ["polished"], "hollow": True}}, depicts="leopard", setting=["palace"]), finish([L("Bronze", [grp("Cast", [*base, cat], size=.52)], .36, .9)])


TYPES = {"statue_moai": "latin_american", "head_olmec": "latin_american", "statue_chacmool": "latin_american", "statue_tiki_large": "maori", "statue_nok_head": "african", "statue_leopard_bronze": "african"}
if __name__ == "__main__":
    TMP = ROOT / "_scratch/he27"; memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True); nums = json.load(open(memo)) if memo.exists() else {}
    count = lambda x: sum(count(q) for q in x["children"]) if "children" in x else 1
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / "props/statues" / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t](); json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1)
        print(t, nums[t], sum(count(x) for l in layers for x in l["shapes"]))
    json.dump(nums, open(memo, "w"))
