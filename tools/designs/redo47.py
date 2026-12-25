"""REDO 47: genie, fairy, wizard, alien, skeleton, dragon statue, lamb.
Usage: python tools/designs/redo47.py [name ...]   (writes the candidate; no name: all)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import Person, Coat, Tube, SDF, V, T, rod, basis, spl, unit, save, put, bigger, snap, lens, ribbon, oval_lathe, ik
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from redo01 import torso_part, dressed, hs
from redo07 import Kid, child_head, softfold, stitch, tier, flip, flat, soft, animal_out, ARM, LEG
from redo10 import poly
from redo18 import over_, eye_pair
from redo22 import adult_head, adult_brows, spot
from redo30 import line, cuts, facing
m_ = dict(mirror="x"); shade, tone = B.shade, B.tone
DE, AN = "everyday/props/decor/", "everyday/props/animals/"; side_ = B.side
from animal_kit import patches
CER = {"material": "ceramic", "finish": ["painted"]}
def ov(n, prof, c, d=.060, **kw): return grp(n, [oval_lathe("o", prof, d, c)], rotate=[0, 90, 0], **kw)      # an oval ring round the head, longer from front to back


# ================================================================ genie
def genie():
    SK, LIP, SW, SW2, VE, VD, TU, TD, GO, GD, SA, HA = "#b87a52", "#a05a48", "#e2679f", "#f08dba", "#6d4099", "#4d2a72", "#f1ebdd", "#dcd2bd", "#dcae4a", "#a97c2a", "#efa23c", "#2b211f"
    P = Person(1.80, "m", 1.24, head_size=1.10, pelvis=dict(at=(0, 0), drop=.040, rot=(0, -6, 0)), chest=(-3, 2, 0), head=(2, 8, 2), shrug=dict(L=(.026, .004, .010), R=(-.026, .004, .010)),
               hands=dict(R=dict(at=(.010, 1.190, .262), fwd=(1, .20, -.30), palm=(-.25, -.10, -1), pose="rest"), L=dict(at=(-.012, 1.205, .195), fwd=(-1, .72, -.05), palm=(0, -.05, -1), pose="rest")), elbows=dict(R=(-.35, -1, .5), L=(.35, -1, .5)))
    # folded arms: the joints set by hand, the forearms lying across each other on the chest
    for q, el_, wr, fw, pa in (("R", (-.236, 1.135, .118), (.062, 1.205, .232), (1, .26, -.44), (-.42, -.10, -1)), ("L", (.240, 1.130, .098), (-.045, 1.158, .166), (-1, .74, -.16), (-.10, .05, -1))):
        P.J["elbow"+q], P.J["wrist"+q] = V(el_), V(wr); h = P.hand_[q]; P.hand_[q] = (V(wr), basis(V(fw), V(pa)), h[2], h[3])
    head, HF, z = adult_head(SK, "#4a2c17", LIP, "m", nose=1.20, nose_w=1.25, wide=1.06, jaw=1.04, smile=2.3, lash=.2, lips=.95)
    body = P.torso(SK, 0, hips=False); skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *body, *[P.arm_tube(q, 0).shape("arm"+q, SK, .02) for q in "LR"], *P.hand("L", SK), *P.hand("R", SK)]
    # the swirl: a thick rope of smoke in painted clay, from the spout up into the waist, three strands wound about it
    pc = P.pelvis_[0]; path = [(.395, .330, .02, .040), (.440, .430, .045, .058), (.330, .560, .100, .088), (.110, .640, .085, .118), (-.055, .735, .010, .136), (-.045, .840, -.012, .140), (0, .940, -.004, .138), (0, 1.02, 0, .120)]
    t = Tube(path); sw = [t.shape("core", SW), put("Hips", P.pelvis_[1], pc, [ball("hips", [0, .015, 0], [.400, .240, .285], SW)], blend=.07)]
    for i in range(4):
        pts = []
        for u in np.linspace(.035, .84, 16):
            q = t.at(u); a = 90*i+430*u; p, _ = t.on(u, a, -q[3]*.30); pts.append((*p, max(.012, q[3]*.46)))
        sw.append(spl(f"strand{i}", pts, SW2 if i % 2 else SW, .012))
    # sash: cloth wound five times, a knot at the side, two ends
    Fs = Coat(bigger(torso_part(P, SA, .0, ("Pelvis", "Waist")), .010), (pc[0], pc[2])); sash = []; y0 = pc[1]+.045
    for i, (dy, tx, tz, r) in enumerate(((-.040, .010, .012, .024), (-.018, -.012, .016, .023), (.006, .014, -.010, .025), (.030, -.010, -.016, .022), (.046, .008, .010, .019))):
        az = np.linspace(0, 360, 17); sash.append(Fs.lay(f"wind{i}", [(a, y0+dy+tx*math.cos(math.radians(a))+tz*math.sin(math.radians(a))) for a in az], r, SA if i % 2 else shade(SA, .93), lift=-.002, blend=.003))
    k0 = V(Fs.at(52, y0, .024)[0][0]); o_ = unit(V(math.sin(math.radians(52)), 0, math.cos(math.radians(52)))); ac = V(o_[2], 0, -o_[0])
    sash += [ball("knot", R(k0), [.075, .066, .058], SA, rotate=[0, 52, 12]), ribbon("end1", [k0, k0+o_*.035+V(0, -.07, 0)+ac*.02, k0+o_*.045+V(0, -.17, 0)+ac*.035, k0+o_*.020+V(0, -.265, 0)+ac*.05], .062, SA, across=ac, r=.0135, blend=.008), ribbon("end2", [k0, k0+o_*.030+V(0, -.06, 0)-ac*.035, k0+o_*.030+V(0, -.14, 0)-ac*.06, k0+o_*.010+V(0, -.20, 0)-ac*.065], .054, shade(SA, .93), across=ac, r=.0135, blend=.008)]
    # vest: the body a little larger, open in front, cut out for the arms, gold along its edges
    vb = torso_part(P, VE, .013, ("Chest", "Waist")); W = P.J["waist"]; low = y0+.02
    op = lambda g, c: grp("open", [ball("neck", [0, 1.455, -.015], [.236+2*g, .20+2*g, .250+2*g], c), poly("opening", [(-.112-g, 1.50), (.112+g, 1.50), (.128+g, 1.33), (.088+g, 1.0), (-.088-g, 1.0), (-.128-g, 1.33)], 0, 1, c)])
    hole = lambda g, c: [put("arm"+q, basis(P.J["elbow"+q]-P.J["shoulder"+q], (0, 0, 1)), P.J["shoulder"+q]+V((.055 if q == "L" else -.055), -.035, .0), [ball("o", [0, 0, 0], [.200+2*g, .300+2*g, .215+2*g], c)]) for q in "LR"]
    cutlow = box("low", [0, low-.5, 0], [2, 1, 2], VE, mode="sub")
    vest = [grp("Vest", [*vb, {**op(0, VD), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, VD)], cutlow]),
            grp("Edge", [*bigger(vb, .006, GO), grp("where", [op(.016, GO), *hole(.012, GO)], mode="intersect"), {**op(0, GO), "mode": "sub"}, *[{**h, "mode": "sub"} for h in hole(0, GO)], cutlow])]
    # head: moustache, small beard, brows
    be = [spl("moustache", [(.008, .272, z(.008, .272)+.012, .022), (.060, .268, z(.06, .268)+.016, .031), (.125, .238, z(.125, .238)+.018, .027), (.185, .235, z(.175, .235)+.026, .020), (.222, .275, z(.18, .235)+.022, .015), (.205, .312, z(.18, .24)+.030, .011)], HA, .004, **m_),
          spl("goatee", [(0, .128, z(0, .128)-.004, .034), (0, .060, .345, .068), (0, -.020, .372, .062), (.004, -.090, .402, .036), (.012, -.140, .436, .012)], HA, .01), spl("chin_hair", [(.0, .050, .345, .050), (.070, .075, .315, .040), (.125, .125, .255, .018)], HA, .03, **m_)]
    hair = [P.headgrp("Beard", be), P.headgrp("Brows", [adult_brows(HA, z, 1.8, -.7, .010)])]
    # turban: long cloth wound over a full bulb, the turns crossing above the brow
    C, D = V(0, .905, -.050), V(.525, .345, .570); tb = [ball("bulb", R(C), R(2*D), TU)]
    def turn(n, y, tilt, lean, r, c, sink=.35, a0=0):
        M = rot((tilt, 0, lean)); pts = []; rr = math.sqrt(max(.02, 1-(y/D[1])**2))
        for a in np.radians(np.linspace(a0, a0+360, 17)):
            d = M@V(D[0]*rr*math.sin(a), y, D[2]*rr*math.cos(a)); q = d/np.linalg.norm(d/D); pts.append((*(C+q*(1-0*sink)-unit(q)*r*sink), r))
        return spl(n, pts, c, .006)
    tb += [turn("t0", -.215, -4, 0, .068, TU), turn("t1", -.120, -6, 14, .078, TD), turn("t2", -.110, -6, -15, .078, TU), turn("t3", .010, -10, 19, .080, TU), turn("t4", .020, -10, -20, .080, TD), turn("t5", .135, -14, 16, .078, TU), turn("t6", .150, -14, -17, .076, TD), turn("t7", .245, -16, 6, .070, TU), ball("crown", [0, 1.245, -.12], [.40, .20, .40], TU, blend=.02),
           ribbon("tail", [(.05, .74, -.56), (.07, .54, -.555), (.05, .30, -.47), (.075, .06, -.52), (.085, -.10, -.60)], .20, TU, r=.045, blend=.02)]
    th = lambda n, k: P.headgrp(n, [grp("tip", [grp("d", k, at=[0, -.70, 0])], at=[0, .70, 0], rotate=[-5, 0, 0])])
    turban = [th("Turban", tb)]; jw = R(C+V(0, .030, D[2]+.010))
    gem = th("Gem", [ball("gem", R(V(jw)+V(0, 0, .030)), [.120, .165, .080], "#2fa27c", round=0)]); setg = th("Setting", [ball("plate", jw, [.190, .240, .070], GO), *[ball(f"bead{i}", R(V(jw)+V(.098*math.sin(a), .122*math.cos(a), .012)), .040, GO) for i, a in enumerate(np.linspace(0, 2*math.pi, 11)[:-1])]])
    # gold: earrings, cuffs; the lamp
    gold = [setg, P.headgrp("Earrings", [grp("ring", [cyl("o", [0, 0, 0], .062, .034, GO, axis="x", round=.5), cyl("i", [0, 0, 0], .034, .2, GO, axis="x", mode="sub")], at=[.318, .295, -.010], rotate=[0, -15, 0], **m_)])]
    for q in "LR":
        ta = P.arm_tube(q, 0); gold += [ta.band(f"cuff{q}", .885, .058, .0075, GO, round=.3), ta.band(f"rim{q}a", .845, .012, .0115, GD, round=.6), ta.band(f"rim{q}b", .925, .012, .0115, GD, round=.6)]
    lx = -.030; lamp = [grp("bowl", [lathe("bowl", [lx, 0, 0], [[.132, 0], [.140, .010], [.134, .024], [.082, .042], [.058, .064], [.066, .082], [.135, .112], [.192, .155], [.208, .195], [.186, .232], [.134, .262], [.104, .272]], GO),
                          spl("spout", [(lx+.13, .165, 0, .090), (lx+.250, .188, .004, .062), (lx+.335, .235, .010, .044), (lx+.395, .290, .016, .040), (lx+.428, .328, .020, .046)], GO, .03), spl("spout_in", [(lx+.405, .300, .017, .024), (lx+.440, .350, .022, .037)], GD, 0, mode="sub"),
                          box("line", [lx, .222, 0], [2, .003, 2], GD, mode="seam", blend=.0045)]),
            grp("Petals", [grp("petal", [ball("leaf", [0, 0, 0], [.074, .135, .034], GO), box("vein", [0, 0, .017], [.006, .085, .012], GD, mode="sub")], at=[0, .111, .139], rotate=[60, 0, 0])], at=[lx, 0, 0], repeat=rad(10, 0)),
            lathe("lid", [lx, 0, 0], [[.112, .262], [.120, .272], [.112, .286], [.086, .308], [.046, .326], [.022, .334], [.016, .344], [.032, .358], [.034, .372], [.022, .388], [.003, .400]], GO),
            spl("handle", [(lx-.200, .215, 0, .024), (lx-.290, .262, 0, .021), (lx-.360, .240, 0, .020), (lx-.375, .165, 0, .019), (lx-.310, .115, 0, .018), (lx-.215, .135, 0, .020), (lx-.170, .155, 0, .022)], GO), spl("thumb_rest", [(lx-.305, .262, 0, .020), (lx-.345, .305, 0, .016), (lx-.325, .335, 0, .013), (lx-.300, .318, 0, .011)], GO, .008)]
    lay = {"Metal": [grp("Lamp", lamp), *gold], "Ceramic_swirl": sw, "Ceramic": [grp("Skin", skin)], "Ceramic_clothes": [*vest, grp("Sash", sash)], "Ceramic_turban": turban, "Ceramic_hair": hair, "Ceramic_gem": [gem]}
    save(DE+"genie_figure", "c02", "Painted figure of a smiling genie who rises with folded arms from the spout of a brass lamp. Mass: a broad posed upper body that ends in a thick pink swirl, a rope of four strands wound about one core. The vest is the body a little larger, open in front. Cut: vest opening and arm holes, lids, mouth, spout. Added: turban of eight crossing turns with a green jewel, wound sash with a knot, cuffs, earrings, curled moustache; lamp with leaves, lid and looped handle. Not mirrored: the arms are folded.",
         T("figurine", ["genie", "lamp", "djinn"], {n: ({"material": "brass", **({"finish": ["painted"]})} if n == "Metal" else CER) for n in lay}, setting=["home"], depicts="genie"), [L(n, q, *((.3, .85) if n == "Metal" else (.3,))) for n, q in lay.items()])
    a = P.on("head", (0, .655, -.05)); f_ = P.head_[1][:, 2]; spot(DE+"genie_figure", "c02", a, .74*P.hs, [f_[0], 0, f_[2]])


# ================================================================ fairy
def regrip(P, q, grip, along, r, fwd, arm, pole):
    """A fist round a stick for a child's figure: hand, wrist and elbow placed from the grip."""
    Lh = P.hand_[q][2]; m = 1 if q == "L" else -1; D = unit(along); F = unit(V(fwd)-D*(V(fwd)@D)); X = -m*D; Z = np.cross(X, F); M = np.column_stack([X, F, Z]); wr = V(grip)-M@V(0, .47, .082+r/Lh)*Lh
    S0 = P.J["shoulder"+q]; P.J["elbow"+q], st = ik(S0, wr, arm[0], arm[1], pole); P.J["wrist"+q] = wr; P.hand_[q] = (wr, M, Lh, dict(grip=grip, along=along, r=r, fwd=fwd)); print("grip", q, round(st, 2)); return D
def shell(c, Rr, t, h=4):
    """A wide thin sheet, bent back a little to both sides, its middle on z 0."""
    return grp("sheet", [cyl("o", [0, 0, -Rr], Rr+t/2, h, c), cyl("i", [0, 0, -Rr], Rr-t/2, h+1, c, mode="sub")], mode="intersect")
def wing(n, lobes, veins, spots, c, c2, c3, t=.021, Rr=1.0, rim=.015):
    """A wing in its own plane, root at 0: soft lobes cut out of a bent sheet; rim and veins stand proud on both faces."""
    zz = lambda x: math.sqrt(Rr*Rr-x*x)-Rr; out = lambda g, c: [spl(f"lobe{i}", [(x, y, zz(x), q-g) for x, y, q in L_], c, .012 if i else 0) for i, L_ in enumerate(lobes)]
    k = [grp("skin", [*out(.004, c), shell(c, Rr, t)]), grp("rim", [*out(0, c2), {**grp("in", out(rim, c2)), "mode": "sub"}, shell(c2, Rr, t+.016)])]
    k += [spl(f"vein{i}", [(x, y, zz(x), q) for x, y, q in v], c2, .004) for i, v in enumerate(veins)]
    k += [grp("spots", [*[S("cylinder", f"spot{i}", [x, y, 0], [a, 1, b], c3, rotate=[90, 0, 0]) if not w else grp(f"spot{i}", [S("cylinder", "s", [0, 0, 0], [a, 1, b], c3, axis="z")], at=[x, y, 0], rotate=[0, 0, w]) for i, (x, y, a, b, w) in enumerate(spots)], shell(c3, Rr, t+.007)])]
    return grp(n, k)
def fairy():
    SK, LIP, HA, HG, D1, D2, D3, PK, PD, YE, GR, W1, W2, W3 = "#80503a", "#ad5552", "#2c2227", "#171115", "#7a4bb8", "#9666cf", "#b58be2", "#ee7fb0", "#c9558b", "#f5cf5a", "#6fa65a", "#a9d8ee", "#4f9cc6", "#f3a5cb"
    k = .665; P = Kid(k, .240, pelvis=dict(at=(.006, 0), drop=.012, rot=(0, -8, 4)), chest=(-4, 4, -5), head=(-3, 12, 7), feet=dict(L=dict(at=(.040, .075), yaw=14), R=dict(at=(-.062, -.090), yaw=-22, heel=42)), knees=dict(R=(-.15, 0, 1)),
            hands=dict(L=dict(at=(.22, .86, .16), fwd=(0, 0, 1), palm=(-1, 0, 0), pose="rest"), R=dict(at=(-.265, .705, .040), fwd=(-.86, .10, .30), palm=(.10, -1, .15), pose="rest")), elbows=dict(L=(.8, -1, -.3), R=(-.3, -.8, -.8)))
    o_, Mf = P.foot_["R"]; P.foot_["R"] = (o_+V(0, .027, 0), Mf); P.J["ankleR"] = P.J["ankleR"]+V(0, .027, 0); P.J["kneeR"], _ = ik(P.J["hipR"], P.J["ankleR"], .385*k, .365*k, V(-.15, 0, 1))      # on tiptoe, its toes on the floor
    G = V(.268, .905, .175); Dw = regrip(P, "L", G, (.30, 1, .10), .0125, (.10, .15, 1), (.262*k, .235*k), (.8, -1, -.3))
    head, F, z = child_head(SK, "#5b3a22", LIP, lash=1.2, smile=1.5); head.append(spl("ear_tip", [(.352, .440, -.030, .040), (.392, .520, -.060, .030), (.440, .600, -.100, .011)], SK, .03, **m_))
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *[x for x in P.torso(SK, 0) if x["name"][:4] in ("Ches", "delt")]]
    for q in "LR": skin += [P.arm_tube(q, 0, [x*k for x in ARM]).shape("arm"+q, SK, .02), *P.hand(q, SK), P.leg_tube(q, 0, [x*k for x in LEG]).shape("leg"+q, SK, 0)]
    # slippers with a turned-up toe and a leaf-shaped tongue
    sl = []
    for q in "LR":
        a, _ = P.shoe(q, PK, None, toe=.012); m = 1 if q == "L" else -1; a[0]["children"] += [grp("throat", [ball("mouth", [0, .104, .010], [.074, .070, .120], PD)], mode="sub", blend=.004), ball("bobble", [m*-.006, .062, .208], .030, YE)]; sl += a
        t = P.leg_tube(q, 0, [x*k for x in LEG]); sl += [t.wrap("ribbon"+q, .975, .84, 1.1, .0105, PK, lift=.002, a0=30 if q == "L" else -150)]
    sl.append(box("ground", [0, -1, 0], [4, 2, 4], PD, mode="sub"))
    # bodice: heart-shaped neckline, seams; the skirt: three rounds of petals cut from bells, each ring two layers that overlap
    body = [x for x in P.torso(D1, .0065) if x["name"][:4] != "delt"]; W = P.J["waist"]; Cc = Coat(body, (W[0], W[2])); wy = W[1]+.004; nk = P.on("chest", (0, .250, 0)); M = P.chest_[1]
    top = [put("over", M, nk, [box("over", [0, .50-.012, 0], [1, 1, 1], D1), S("cylinder", "heart", [.036, -.012, .3], [.088, 1, .060], D1, axis="z", mode="sub", **m_)])]
    bod = [grp("Bodice", [*body, {**top[0], "mode": "sub"}, box("low", [0, wy-.5, 0], [1, 1, 1], D1, mode="sub"), *[stitch(Cc, f"seam{a}", [(a*.8, wy+.02), (a, wy+.06), (a*1.3, wy+.10), (a*1.6, wy+.145)], .0022, shade(D1, .6)) for a in (30, -30, 150, -150)]])]
    bod += [spl("strap"+q, [(*p, .0105) for p in snap(SDF(skin[1:]), [P.on("chest", (s*x, y, z_)) for x, y, z_ in ((.080, .238, .085), (.090, .290, .072), (.094, .328, .020), (.092, .326, -.04), (.088, .270, -.085), (.082, .225, -.10))], .001)], D2) for q, s in (("L", 1), ("R", -1))]
    yb = wy+.012
    def bell(g, c, r1, y1, cv=.0, inner=False):
        pr = []
        for u in np.linspace(1.03, 0, 9): pr.append([.070+(r1-.070)*(u**.80)+cv*max(0, u-.72)**2*6+g, yb+(y1-yb)*u])
        return [[q[0], q[1]] for q in pr]
    def ringp(n, m, a0, c, r1, y1, g, a, th=.023, cv=.012):
        h = yb-y1; out = lathe("out", [0, 0, 0], bell(g, c, r1, y1, cv), c); inn = lathe("in", [0, 0, 0], [[max(.02, r-th), y+(-.030 if i == 0 else .002 if i == 8 else 0)] for i, (r, y) in enumerate(bell(g, c, r1, y1, cv))], shade(c, .62))
        pet = grp("petals", [grp("p", [cyl("arc", [a-(a*a+h*h)/(2*a), 0, 0], (a*a+h*h)/(2*a), .6, c, axis="z", **m_)], at=[0, yb-.10*h, .32])], rotate=[0, a0, 0], repeat=rad(m, 0), mode="intersect", blend=.006)
        vein = grp("veins", [grp("v", [box("b", [0, yb-.50*h, .3], [.0016, .70*h, .6], shade(c, .72)), *[box(f"s{sg}", [sg*.018, yb-.56*h, .3], [.0016, .28*h, .6], shade(c, .72), rotate=[0, 0, sg*18]) for sg in (1, -1)]])], rotate=[0, a0, 0], repeat=rad(m, 0), mode="seam", blend=.0034)
        return grp(n, [out, pet, {**inn, "mode": "sub"}, vein])
    rings = [ringp("low_a", 6, 0, D1, .182, wy-.232, .0, .098), ringp("low_b", 6, 30, D2, .182, wy-.222, .011, .092), ringp("mid_a", 6, 14, D2, .160, wy-.160, .024, .086), ringp("mid_b", 6, 44, D3, .160, wy-.150, .034, .082), ringp("top", 7, 5, D3, .128, wy-.090, .047, .066, cv=.02)]
    skirt = grp("Petal_skirt", [cyl("root", [0, yb-.022, 0], .082, .060, D1), *rings], at=R([W[0], 0, W[2]+.002])); [r_.update(at=[0, 0, 0]) for r_ in rings]
    belt = []; az = np.linspace(0, 360, 21)
    for j in (0, 1): belt.append(Cc.lay(f"stem{j}", [(a, wy+.016+.0065*math.cos(math.radians(5*a)+math.pi*j)) for a in az], .0100, GR if j else shade(GR, .85), lift=[.005+.006*math.sin(math.radians(5*a)+math.pi*j) for a in az]))
    fa, fr = Cc.frame(22, wy+.016, .016); belt += [grp("Flower", [grp("petal", [ball("p", [0, .022, .002], [.030, .038, .016], PK)], repeat=rad(5, 0, "z")), ball("eye", [0, 0, .008], [.022, .022, .018], YE)], at=fa, rotate=fr), *[grp(f"leaf{sg}", [lens("l", (sg*.036, -.004, -.002), .026, .012, .012, GR, rotate=[0, 0, sg*-14])], at=fa, rotate=fr) for sg in (1, -1)]]
    # hair: combed from a middle parting up into two round puffs of short curls
    cap = [ball("cap", [0, .640, -.075], [.805, .810, .920], HA), ball("nape", [0, .40, -.20], [.66, .52, .54], HA, blend=.08), ball("face_cut", [0, .350, .440], [.655, .870, .740], HA, mode="sub", blend=.02), box("low", [0, -.32, 0], [2, 1, 2], HA, mode="sub", blend=.02), ball("ear_cut", [.42, .40, .0], [.22, .30, .24], HA, mode="sub", blend=.02, **m_)]
    pf = V(.370, 1.085, -.095); C0 = V(0, .62, -.075); FC = SDF(cap); comb = []; d1 = unit(pf-C0)
    for i, a in enumerate((26, 48, 70, 94, 118, 144, 170, 196)):
        d0 = unit(V(.03, math.sin(math.radians(a)), math.cos(math.radians(a)))) if a < 180 else unit(V(.10, -.25, -1)); pts = []
        for u in np.linspace(.04, .80, 6): d = unit(d0*(1-u)+d1*u+V(.10, 0, 0)*math.sin(math.pi*u)); q, nn = FC.hits([C0+d*1.6], [-d]); pts.append((*(q[0]+nn[0]*.004), .0135))
        comb.append(spl(f"comb{i}", pts, HG, .010, mode="sub", **m_))
    part = [spl("parting", [(0, *q) for q in ((.88, .345, .012), (1.005, .20, .012), (1.052, -.03, .012), (1.01, -.28, .012), (.88, -.44, .012))], HG, .006, mode="sub")]
    curls = [ball("puff", R(pf), [.400, .390, .400], HA)]; g = np.random.default_rng(5)
    for i in range(24):
        y = 1-2*(i+.5)/24; a = i*2.39996+g.uniform(-.25, .25); d = V(math.sqrt(1-y*y)*math.cos(a), y, math.sqrt(1-y*y)*math.sin(a))
        if d@d1 < -.72: continue
        u = unit(np.cross(d, V(.3, 1, .2)))*(1 if i % 2 else -1); w = np.cross(d, u); s_ = g.uniform(.055, .080); q = g.uniform(.040, .054); t0 = g.uniform(0, 6.28)
        curls.append(spl(f"curl{i}", [(*(pf+d*(.178+.016*j*(1 if j < 4 else .6))+(u*math.cos(t0+1.45*j)+w*math.sin(t0+1.45*j))*s_*(1-.17*j)), q*(1, 1, .92, .75, .45)[j]) for j in range(5)], HA if i % 3 else "#3a2e35", .010))
    tie = put("tie", basis(d1, (0, 0, 1)), pf-d1*.195, [cyl("band", [0, 0, 0], .150, .060, YE, round=.5)]); tie["mirror"] = "x"
    _d = unit(d1+V(-.10, -.10, .62)); tf = FC.hits([C0+_d*1.6], [-_d])[0][0]+_d*.030; bud = grp("Bud", [grp("petal", [ball("p", [0, .055, 0], [.075, .095, .045], PK)], repeat=rad(5, 0, "z")), ball("eye", [0, 0, .018], [.058, .058, .05], YE)], at=R(tf), rotate=euler(basis(V(0, 1, 0)-_d*_d[1], _d)), **m_)
    hair = [P.headgrp("Hair", [grp("Cap", [*cap, *comb, *part]), grp("Puff", curls, **m_), tie, bud]), P.headgrp("Brows", [adult_brows(HA, z, 1.0, .1, -.070)])]
    # wings
    o = P.on("chest", (0, .235, -.098)); up_ = wing("upper", [[(0, 0, .030), (.115, .125, .070), (.255, .265, .115), (.375, .385, .118), (.455, .480, .070)], [(.10, .075, .040), (.260, .130, .080), (.375, .215, .082)]],
        [[(0, 0, .016), (.12, .165, .014), (.27, .345, .012), (.42, .515, .010)], [(.02, .01, .015), (.17, .165, .013), (.33, .310, .011), (.485, .405, .010)], [(.02, 0, .014), (.17, .105, .012), (.32, .185, .011), (.445, .220, .010)], [(.17, .165, .012), (.27, .215, .011), (.415, .300, .010)]], [(.365, .415, .070, .105, -42), (.405, .315, .055, .080, -58), (.340, .125, .060, .036, 12)], W1, W2, W3)
    lo_ = wing("lower", [[(0, 0, .028), (.090, -.060, .056), (.195, -.145, .096), (.250, -.250, .080), (.262, -.350, .034), (.285, -.400, .014)]],
        [[(0, 0, .014), (.10, -.045, .012), (.21, -.095, .011), (.280, -.130, .010)], [(0, 0, .014), (.10, -.085, .012), (.21, -.205, .011), (.262, -.345, .010)], [(.10, -.085, .012), (.15, -.18, .011), (.185, -.255, .010)]], [(.225, -.155, .066, .046, -30), (.205, -.245, .046, .080, 10)], W3, PD, W1)
    wings = [grp("Wings", [grp("u", [up_], rotate=[-6, 13, 0]), grp("l", [lo_], at=[0, -.030, -.010], rotate=[6, 16, 24])], at=R(o), rotate=euler(P.chest_[1]), **m_), ball("root", R(o), [.090, .110, .050], W2, blend=.01)]
    Mw = basis(Dw, (0, 0, 1)); st = G+Dw*.290
    wand = [rod("stick", G-Dw*.105, G+Dw*.25, .0125, "#f3efe6", round=.4), ball("butt", R(G-Dw*.108), .036, YE), *[rod(f"ring{i}", G+Dw*a, G+Dw*(a+.014), .0175, YE, round=.5) for i, a in enumerate((.075, .215))],
            put("Star", Mw, st, [S("polygon", "star", [0, 0, 0], [.166, .028, .166], YE, points=5, star=.38, round=.3, rotate=[90, 0, 0]), ball("boss", [0, 0, 0], [.056, .056, .044], "#ffe58f")])]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_hair": hair, "Ceramic_dress": [grp("Slippers", sl), *bod, skirt, *belt], "Ceramic_wings": wings, "Ceramic_wand": wand}
    save(DE+"fairy_figure", "c02", "Painted figure of a young fairy in a light step, a star wand raised in one hand, the other held out: dark skin, black hair in two round puffs. Mass: a posed child body; the skirt five rounds of pointed petals cut out of bells one over the other, wings of soft lobes cut from a bent sheet. Cut: heart-shaped neckline, petals, veins of the petals, parting and combed lines, lids, mouth. Added: raised rim and veins on both faces of the wings, curls of the puffs, stem belt with a flower, slippers with ribbons. Mirror: wings, hair.",
         T("figurine", ["fairy", "pixie"], {n: CER for n in lay}, setting=["home"], depicts="fairy"), [L(n, q, .3) for n, q in lay.items()])
    a = P.on("head", (0, .600, -.05)); f_ = P.head_[1][:, 2]; spot(DE+"fairy_figure", "c02", a, .80*P.hs, [f_[0], 0, f_[2]])


# ================================================================ wizard
def star5(n, r, d, c, **k): return grp(n, [S("polygon", "star", [0, 0, 0], [2*r, d, 2*r], c, points=5, star=.5, round=.12, rotate=[90, 0, 0])], **k)
def wizard():
    from people import skirt
    from sdfkit import crystal
    SK, LIP, RO, RD, RL, GO, GD, HA, HD, WO, WD, LE, LD, SHO, CR = "#e6b395", "#c37f6e", "#34569c", "#22386c", "#5f86c9", "#dfb552", "#a9812f", "#e9e5dc", "#cfcac0", "#7c5a3c", "#563c27", "#7a4d2f", "#54331f", "#5b4636", "#63c7b8"
    P = Person(1.74, "m", .98, head_size=1.08, pelvis=dict(at=(0, 0), drop=.012, rot=(0, -4, 1)), chest=(3, -6, 1), head=(4, -10, -3), feet=dict(L=dict(at=(.120, .150), yaw=16), R=dict(at=(-.120, .085), yaw=-18)),
               hands=dict(L=dict(grip=(.375, 1.235, .250), along=(-.02, 1, .02), r=.0215, fwd=(-.45, .10, 1)), R=dict(at=(-.305, 1.120, .270), fwd=(-.42, .42, .80), palm=(.35, .85, -.30), pose="open")), elbows=dict(L=(.9, -.8, -.4), R=(-.8, -.8, -.5)))
    P.report(); k = P.k; head, HF, z = adult_head(SK, "#4d86a8", LIP, "m", nose=1.38, nose_w=1.22, wide=1.0, jaw=.98, smile=1.9, lash=.1, age=.9, lips=.85)
    skin = [P.headgrp("Head", head, blend=.004), *P.neck(SK), *P.hand("L", SK), *P.hand("R", SK), *[P.arm_tube(q, -.004).shape("arm"+q, SK) for q in "LR"]]
    pc = P.pelvis_[0]; W = P.J["waist"]
    # robe: the body a little larger, a long skirt with deep folds, bell sleeves that hang from the wrists
    body = torso_part(P, RO, .022, ("Chest", "Waist", "Pelvis", "deltoid")); Fs = Coat(body, (0, 0)); yb = pc[1]+.075
    sk = skirt("Skirt", RO, (0, yb, 0, .180, .142), (0, .040, .012, .350, .318), 13, (.017, .078), 1.12, 6, .060, RD, inner=.034, drift=10, mids=(.33, .68)); sk["children"].append(box("waist", [0, pc[1]+.032+1, 0], [3, 2, 3], RO, mode="sub"))
    folds = [softfold(Fs, f"f{i}", q, .020, RO, .16) for i, q in enumerate(([(58, 1.30), (76, 1.20), (70, 1.10)], [(-58, 1.30), (-78, 1.21), (-66, 1.11)], [(150, 1.32), (164, 1.20), (158, 1.09)], [(206, 1.30), (194, 1.20), (204, 1.09)]))]
    robe = [grp("Body", [*body, *folds]), sk, over_("Hem", sk["children"][:-3], [box("w", [0, .064, 0], [2, .047, 2], GO)], .006, GO, .004)]
    for q, m in (("L", 1), ("R", -1)):
        a, e, w = (P.J[x+q] for x in ("shoulder", "elbow", "wrist")); d = unit(w-e); G = V(0, -1, 0); full = [(*a, .078*k), (*(a+(e-a)*.5), .084*k), (*(e+G*.012), .092*k), (*(e+d*.13+G*.034), .108*k), (*(w-d*.005+G*.062), .124*k), (*(w+d*.09+G*.078), .130*k)]
        t = Tube(full); c_ = w+d*.012+G*.062; nn = unit(d+V(0, .16, 0)); solid = [t.shape("sleeve"+q, RO), spl("tip"+q, [(*(w-d*.05+G*.12), .050), (*(w+d*.0+G*.185), .040), (*(w+d*.03+G*.225), .024)], RO, .05)]
        solid += [t.ring(f"fold{q}{i}", u, r_, RO, a0, a1, lift=-r_*.55, slant=sl, m=6, fade=True, blend=r_*1.1) for i, (u, a0, a1, r_, sl) in enumerate(((.30, 60, 250, .018, .10), (.42, 90, 280, .020, -.06), (.55, -70, 110, .020, .10), (.66, 70, 260, .022, .10), (.76, -60, 120, .020, .06)))]
        end = hs("end", c_, nn, RO); bore = {**spl("bore"+q, [(*(e+d*.09+G*.030), .070), (*(w+G*.060), .104), (*(w+d*.12+G*.076), .114)], RD), "mode": "sub"}; bt = {**spl("bore_tip"+q, [(*(w-d*.02+G*.12), .034), (*(w+d*.03+G*.165), .026), (*(w+d*.10+G*.18), .024)], RD, .03), "mode": "sub"}
        robe += [grp("Sleeve"+q, [*solid, end, bore, bt]), grp("Cuff"+q, [*bigger(solid[:2], .006, GO), hs("a", c_+nn*.002, nn, GO), hs("b", c_-nn*.026, -nn, GO), {**bore, "color": GD}, {**bt, "color": GD}])]
    # cowl: a hood lying on the back and round the neck
    cow = lambda a, dy=0, g=0: P.on("chest", ((.098+g)*math.sin(a), .372-.040*math.cos(a)+dy, -.026+(.092+g)*math.cos(a)))
    robe.append(grp("Hood", [spl("roll", [(*cow(a), .030) for a in np.radians(np.linspace(-180, 180, 13))], RL), 
                             spl("bag", [(*P.on("chest", (0, .350, -.135)), .062), (*P.on("chest", (.0, .260, -.170)), .068), (*P.on("chest", (0, .170, -.160)), .046), (*P.on("chest", (0, .105, -.145)), .016)], RL, .035), spl("bag_l", [(*P.on("chest", (.075, .345, -.105)), .040), (*P.on("chest", (.055, .260, -.150)), .036), (*P.on("chest", (.015, .180, -.165)), .020)], RL, .018), spl("bag_r", [(*P.on("chest", (-.075, .345, -.105)), .040), (*P.on("chest", (-.055, .260, -.150)), .036), (*P.on("chest", (-.015, .180, -.165)), .020)], RL, .018)]))
    # belt, pouch, shoes
    ub = torso_part(P, LE, .026, ("Pelvis", "Waist")); by = .052; belt = [P.belt(ub, LE, by, .046, .010)]; Fb = Coat(bigger(ub, .010), (pc[0], pc[2])); Y = pc[1]+by
    bz = Fb.frame(0, Y, .003); belt_g = [grp("Buckle", [cyl("o", [0, 0, 0], .040, .016, GO, axis="z", round=.3), cyl("i", [0, 0, .006], .026, .012, GD, axis="z"), box("pin", [.004, 0, .008], [.056, .009, .009], GO, round=.5)], at=bz[0], rotate=bz[1])]
    pa, _ = Fb.frame(-52, Y-.075, .030); belt.append(grp("Pouch", [ball("bag", [0, -.012, 0], [.110, .130, .080], LE), box("neck", [0, .052, -.004], [.070, .040, .046], LE, round=.6, blend=.02), spl("cord", [(.040*math.sin(a), .046, -.004+.028*math.cos(a), .0100) for a in np.radians(np.linspace(0, 360, 9))], GO), *[spl(f"pleat{i}", [(x*.7, .040, .022, .010), (x*1.1, .010, .036, .010), (x*1.3, -.030, .036, .010)], LD, .010, mode="sub") for i, x in enumerate((-.026, 0, .026))]], at=pa, rotate=[0, -52, 0]))
    shoe = []
    for q in "LR": a, b = P.shoe(q, SHO, "#33261d", toe=.030); shoe += a
    # beard in long wavy locks down to the belt, two layers; moustache; long hair
    FF = SDF([*body]); chin = P.on("head", (0, 0, .30)); hd = lambda *p: P.on("head", p)
    def bz_(x, y, r):
        q = float(FF.hits([[x, y, 1.5]], [[0, 0, -1]])[0][0, 2])+r*.55; f = np.clip((chin[1]+.02-y)/.12, 0, 1); return q*f+max(q, hd(0, -.02, .36)[2])*(1-f)
    g = np.random.default_rng(4); be = [spl("fill", [(*hd(0, .06, .20), .058), (*hd(0, -.18, .27), .062), (0, chin[1]-.16, bz_(0, chin[1]-.16, .03), .052), (0, chin[1]-.30, bz_(0, chin[1]-.30, .03), .030)], HA)]
    for row, (As, bot, wd, rr, dz) in enumerate((((-84, -62, -40, -18, 6, 28, 50, 72, 86), 1.020, .098, .0245, 0), ((-52, -30, -8, 14, 36, 56), 1.110, .066, .0220, .020))):
        for i, a in enumerate(As):
            w = math.radians(a); y0_ = .355-.225*math.cos(w); d = V(math.sin(w), 0, math.cos(w)); q = HF.hits([V(0, y0_, .0)+d*1.4], [-d])[0][0]; p0 = V(hd(*(q-d*.02))); p1 = V(hd(*(q*V(1.06, 1, 1)+V(0, -.17, .03+row*.05)))); tip = bot+.10*abs(math.sin(w))+g.uniform(-.03, .05); sg = 1 if (i+row) % 2 else -1; n_ = 4; pts = [(*p0, rr*.6), (*p1, rr)]
            for j in range(1, n_+1):
                u = j/n_; y = p1[1]+(tip-p1[1])*u; x = wd*math.sin(w)*(1.02-.70*u**1.5)+sg*.013*math.sin(math.pi*(1.5*u+.35*(i % 3))+.3); r = rr*(1.10 if u < .5 else 1.10-1.2*(u-.5)) if j < n_ else .0125; z_ = bz_(x, y, rr)+dz*(1-.5*u); z_ = max(z_, p1[2]*(1-u)**2+z_*(1-(1-u)**2)); pts.append((x, y, z_, r))
            be.append(spl(f"lock{row}{i}", pts, HD if (i+row) % 2 else HA, .006))
    for sg in (1, -1): be.append(spl(f"moustache{sg}", [(*hd(sg*.012, .272, z(.012, .272)+.014), .0100), (*hd(sg*.075, .262, z(.075, .262)+.020), .0125), (*hd(sg*.145, .190, z(.145, .19)+.034), .0125), (*hd(sg*.200, .060, z(.17, .13)+.060), .0110), (*hd(sg*.205, -.090, .400), .0105), (*hd(sg*.245, -.210, .400), .0100)], HA, .003))
    ha = [ball("cap", [0, .640, -.090], [.755, .740, .860], HA), ball("nape", [0, .30, -.215], [.66, .66, .50], HA, blend=.06), ball("face_cut", [0, .385, .440], [.640, .900, .700], HA, mode="sub", blend=.02)]
    for i, az in enumerate((66, 86, 110, 134, 158, 182, 206, 230, 254, 276, 294)):
        w = math.radians(az); e_ = 1+.10*(-1)**i; b_ = 6*(-1)**i; pt = lambda y, rx, rz, da=0: (rx*math.sin(w+math.radians(da)), y, -.08+rz*math.cos(w+math.radians(da))); bk = max(0, -math.cos(w))
        ha.append(spl(f"lock{i}", [(*pt(.72, .318, .380), .050), (*pt(.50, .366, .418, b_), .076*e_), (*pt(.26, .385, .405, -b_), .084*e_), (*pt(.02, .420, .420+.06*bk, b_*.9), .076*e_), (*pt(-.20, .445, .470+.14*bk, -b_*.8), .062), (*pt(-.40+.05*(i % 3), .480, .490+.20*bk, b_), .018)], HD if i % 2 else HA, .012))
    hair = [grp("Beard", be), P.headgrp("Hair", ha), P.headgrp("Brows", [grp("bushy", [spl("b", [(.050, .606, z(.050, .60)+.012, .022), (.108, .632, z(.108, .625)+.016, .029), (.182, .624, z(.18, .615)+.018, .024), (.248, .574, z(.24, .575)+.022, .012)], HA, 0, **m_)])])]
    # hat: a bent sheet for a brim, a tall cone that folds over near its tip
    Br = 1.75; brim = grp("Brim", [S("cylinder", "outline", [0, 0, 0], [1.84, 3, 1.80], RO), grp("sheet", [cyl("o", [0, -Br, 0], Br+.040, 5, RO, axis="z"), cyl("i", [0, -Br, 0], Br-.040, 6, RD, axis="z", mode="sub")], mode="intersect", blend=.02), S("cylinder", "hole", [0, 0, 0], [.70, 3, .82], RD, mode="sub")], at=[0, .870, -.075], rotate=[-13, 10, 0])
    edge = grp("Brim_edge", [S("cylinder", "outline", [0, 0, 0], [1.89, 3, 1.85], GO), S("cylinder", "in", [0, 0, 0], [1.76, 4, 1.72], GO, mode="sub"), grp("sheet", [cyl("o", [0, -Br, 0], Br+.055, 5, GO, axis="z"), cyl("i", [0, -Br, 0], Br-.055, 6, GO, axis="z", mode="sub")], mode="intersect", blend=.02)], at=[0, .870, -.075], rotate=[-13, 10, 0])
    ct = Tube([(0, .79, -.05, .415), (.0, 1.05, -.06, .335), (.015, 1.38, -.085, .255), (-.005, 1.68, -.13, .190), (-.070, 1.90, -.20, .145), (-.22, 2.045, -.29, .110), (-.42, 2.04, -.37, .075), (-.56, 1.90, -.41, .040), (-.60, 1.79, -.42, .018)])
    cone = grp("Cone", [S("cylinder", "flare", [0, .885, -.05], [.80, .10, .88], RO, round=.8, rotate=[-9, 0, 0]), {**ct.shape("cone", RO), "blend": .06}, *[ct.ring(f"crease{i}", u, r_, RO, a0, a1, lift=-r_*.45, slant=sl, m=7, fade=True, blend=r_) for i, (u, a0, a1, r_, sl) in enumerate(((.16, -80, 120, .040, .05), (.25, 100, 300, .042, -.05), (.36, -60, 160, .040, .06), (.46, 120, 330, .038, .05), (.54, -90, 150, .036, -.03), (.62, 40, 300, .032, .03)))]])
    hat = [P.headgrp("Hat", [brim, edge, cone])]
    def on_hat(u, a, kids, lift=0): p_, n_ = ct.on(u, a, lift); n_ = unit(n_+V(0, .18, 0)); return put("mark", basis(V(0, 1, 0), n_) if 0 else np.column_stack([np.cross(unit(V(0, 1, 0)-n_*n_[1]), n_), unit(V(0, 1, 0)-n_*n_[1]), n_]), p_, kids)
    dA = lambda ax: min(range(0, 360, 5), key=lambda a: -(ct.on(.2, a)[1]@V(*ax)))
    f0, l0, r0 = dA((0, 0, 1)), dA((1, 0, .25)), dA((-1, 0, .1)); b0 = dA((0, 0, -1))
    hat += [P.headgrp("Hat_marks", [spl("Band", [(.372*math.sin(a), .955+.065*math.cos(a), -.050+.395*math.cos(a), .034) for a in np.radians(np.linspace(0, 360, 17))], GO), on_hat(.215, f0, [grp("moon", [cyl("o", [0, 0, 0], .105, .060, GO, axis="z", round=.2), cyl("i", [.050, .020, 0], .085, .2, GO, axis="z", mode="sub")])], .006), *[on_hat(u, a, [star5("star", r_, .055, GO)], .004) for u, a, r_ in ((.26, l0, .075), (.40, f0+35, .058), (.20, r0, .068), (.33, r0-25, .050), (.24, b0, .080), (.42, b0+30, .055))]])]
    # staff: a crooked stick with knots, its roots closed round a crystal
    Gp, D = V(P.hand_["L"][3]["grip"]), unit(P.hand_["L"][3]["along"]); up = lambda u, x=0, zz=0: (*(Gp+D*u+V(x, 0, zz)), 0)
    sp = [(*(up(-1.225)[:3]), .024), (*(up(-1.02, .020, .010)[:3]), .026), (*(up(-.76, -.016, .012)[:3]), .024), (*(up(-.48, .018, -.008)[:3]), .027), (*(up(-.22, .004, .002)[:3]), .0235), (*(up(-.08)[:3]), .0215), (*(up(.08)[:3]), .0215), (*(up(.24, .004, .002)[:3]), .024), (*(up(.42, -.014, .008)[:3]), .028), (*(up(.52, .0, 0)[:3]), .034)]
    st = Tube(sp); top = V(sp[-1][:3]); staff = [st.shape("stick", WO), *[ball(f"knot{i}", R(st.on(u, a, .002)[0]), [.040, .052, .040], WO, blend=.016) for i, (u, a) in enumerate(((.13, 40), (.30, 170), (.44, 290), (.86, 100), (.24, 260)))], *[ball(f"eye{i}", R(st.on(u, a, .020)[0]), [.016, .024, .016], WD, blend=.006, mode="sub") for i, (u, a) in enumerate(((.13, 40), (.30, 170), (.44, 290)))],
        *[st.wrap(f"grain{i}", a, b, t_, .0100, WD, lift=.003, a0=c0, mode="sub", blend=.004) for i, (a, b, t_, c0) in enumerate(((.03, .38, .8, 0), (.42, .10, .7, 120), (.78, .97, .6, 60)))]]
    for i in range(5):
        a = math.radians(72*i+10); o_ = V(math.sin(a), 0, math.cos(a)); s_ = V(o_[2], 0, -o_[0]); h_ = 1+.14*(-1)**i
        staff.append(spl(f"root{i}", [(*(top+V(0, -.05, 0)+o_*.012), .020), (*(top+V(0, .020, 0)+o_*.046+s_*.012), .0190), (*(top+V(0, .085*h_, 0)+o_*.068+s_*.020), .0165), (*(top+V(0, .150*h_, 0)+o_*.056+s_*.012), .0140), (*(top+V(0, .195*h_, 0)+o_*.030-s_*.006), .0110)], WO if i % 2 else shade(WO, .9), .008))
    cry = [crystal("Crystal", R(top+V(0, .0, 0)), .043, .205, CR, rot=(0, 15, 0))]
    lay = {"Ceramic": [grp("Skin", skin)], "Ceramic_robe": [*robe, *shoe, *belt, *belt_g], "Ceramic_hat": hat, "Ceramic_hair": hair, "Ceramic_staff": staff, "Ceramic_crystal": cry}
    save(DE+"wizard_figure", "c02", "Painted figure of a tall old wizard, a gnarled staff in one hand, the other held out open. Mass: a posed body, the robe that body a little larger with a long skirt of deep uneven folds and bell sleeves that hang from the wrists; the hat a bent sheet for a wide brim and a tall cone that folds over at the tip. Cut: sleeves hollow, skirt hollow at the hem, brim, lids, mouth. Added: beard to the belt in two rows of wavy locks, hood on the back, belt with pouch, moon and stars, roots of the staff closed round a crystal. Not mirrored: the pose is not.",
         T("figurine", ["wizard", "magician", "sorcerer"], {n: CER for n in lay}, setting=["home"], depicts="wizard"), [L(n, [grp("Figure", q, at=[0, -.0, 0])], .3) for n, q in lay.items()])
    a = P.on("head", (0, .660, -.05)); f_ = P.head_[1][:, 2]; spot(DE+"wizard_figure", "c02", a, .75*P.hs, [f_[0], 0, f_[2]])


# ================================================================ alien
def alien():
    SK, S2, S3, EY, SU, SD, OR, OD, YE, GY = "#7fc45c", "#a9dc84", "#5fa345", "#17161f", "#dfe3e8", "#aab3bf", "#ee8740", "#b95f24", "#f6d45c", "#6d7685"
    k = .600; hs_ = .405; A, G_ = (.046, .045, .039, .044, .042), (.072, .064, .050, .056, .054)
    P = Kid(k, hs_, pelvis=dict(at=(-.012, 0), drop=.010, rot=(0, 0, -4)), chest=(-3, 4, 4), head=(-4, 6, -8), feet=dict(L=dict(at=(.098, .030), yaw=26), R=dict(at=(-.070, -.005), yaw=-14)), knees=dict(L=(.3, 0, 1)),
            hands=dict(L=dict(at=(.272, .800, .085), fwd=(.26, 1, .06), palm=(-.05, -.05, 1), pose="open"), R=dict(at=(-.205, .480, .050), fwd=(-.30, -.95, .20), palm=(.8, -.2, .15), pose="rest")), elbows=dict(L=(.9, -1, -.3), R=(-.6, -.1, -1)), arm=(.250, .245), lh=.215)
    # head: a wide round crown over a small chin, dark almond eyes in soft rims
    H = [ball("crown", [0, .620, -.030], [1.06, .800, .960], SK), ball("face", [0, .330, .050], [.700, .620, .700], SK, blend=.16), ball("chin", [0, .090, .150], [.300, .200, .280], SK, blend=.10), ball("cheek", [.180, .245, .230], [.240, .210, .220], SK, blend=.08, **m_)]
    F = SDF(H); z = lambda x, y: float(F.hits([[x, y, 1.6]], [[0, 0, -1]])[0][0, 2])
    kids, eyes = list(H), []
    for sg in (1, -1):
        q, n_ = F.hits([[sg*.215, .455, 1.6]], [[0, 0, -1]]); q, n_ = q[0], unit(n_[0]*.75+V(0, 0, .35)); M = np.column_stack([np.cross(unit(V(0, 1, 0)-n_*n_[1]), n_), unit(V(0, 1, 0)-n_*n_[1]), n_])@rot((0, 0, sg*13))
        kids.append(put(f"rim{sg}", M, q, [ball("rim", [0, 0, -.010], [.380, .315, .110], SK)], blend=.035)); kids.append(put(f"bed{sg}", M, q, [ball("bed", [0, 0, .030], [.318, .258, .110], S3)], mode="sub", blend=.012))
        eyes.append(put(f"eye{sg}", M, q, [ball("ball", [0, 0, -.006], [.312, .252, .130], EY), ball("light", R(rot((0, 0, -sg*13))@V(-.048, .052, .046)), [.064, .064, .026], "#f4f6f2"), ball("light2", R(rot((0, 0, -sg*13))@V(.050, -.040, .046)), [.032, .032, .022], "#8f97b5")]))
        kids.append(put(f"lid{sg}", M, q, [spl("lid", [(-.163, .015, .018, .012), (-.090, .102, .032, .018), (.0, .134, .038, .021), (.090, .102, .032, .018), (.163, .015, .018, .012)], SK)], blend=.014))
    w = .115; ym = lambda x: .178+.050*(x/w)**2; FH = SDF(H)
    kids += [spl("lower_lip", [(x, ym(x)-.026, z(x, ym(x)-.026)-.010, r_) for x, r_ in ((0, .024), (.05, .021), (.088, .013))], SK, .016, **m_), spl("mouth", [(x, ym(x), z(x, ym(x))+.002, r_) for x, r_ in ((0, .0105), (.04, .0110), (.08, .0110), (w, .0100))], "#35602b", .004, mode="sub", **m_), ball("dimple", [w+.018, ym(w)+.008, z(w+.018, ym(w))+.006], [.034, .052, .030], SK, blend=.024, mode="sub", **m_),
             ball("nose", [0, .300, z(0, .300)], [.090, .060, .040], SK, blend=.030), spl("nostril", [(.014, .284, z(.014, .284)+.014, .0100), (.024, .306, z(.024, .306)+.013, .0100)], "#35602b", 0, mode="sub", **m_)]
    # own marks: soft spots over the crown, little fins for ears, two feelers
    for i, (az, el_, r_) in enumerate(((18, 52, .056), (-10, 64, .072), (-34, 50, .046), (150, 40, .080), (190, 58, .060), (215, 30, .050), (105, 52, .056), (-100, 46, .064))):
        d = V(math.sin(math.radians(az))*math.cos(math.radians(el_)), math.sin(math.radians(el_)), math.cos(math.radians(az))*math.cos(math.radians(el_))); q, n_ = F.hits([V(0, .56, 0)+d*1.6], [-d]); kids.append(put(f"spot{i}", basis(V(0, 1, .01)-n_[0]*n_[0][1], n_[0]), q[0]-n_[0]*.006, [ball("spot", [0, 0, 0], [2*r_, 2*r_*.86, .036], S2)], blend=.004))
    kids.append(grp("Ear", [spl("fin", [(0, 0, 0, .070), (.060, .045, -.020, .062), (.125, .120, -.045, .034), (.155, .175, -.055, .014)], SK), ball("cup", [.066, .058, .040], [.105, .070, .080], S3, mode="sub", rotate=[0, 0, 48], blend=.012)], at=[.440, .430, -.040], blend=.035, **m_))
    fe = [spl("feeler", [(.170, .960, .040, .044), (.200, 1.060, .050, .030), (.260, 1.190, .040, .026), (.345, 1.290, .060, .025), (.420, 1.330, .110, .026)], SK, .03), ball("bud", [.445, 1.335, .130], .128, YE), *[ball(f"ring{i}", [x, y, zz], [.082, .034, .082], S2, rotate=[0, 0, a], blend=.004) for i, (x, y, zz, a) in enumerate(((.197, 1.050, .049, -18), (.232, 1.135, .043, -24)))]]
    kids += [grp("Feeler_l", fe), {**flip(grp("Feeler_r", fe, rotate=[0, 0, 0])), "rotate": [-7, 5, 4]}]
    skin = [P.headgrp("Head", kids, blend=.0), P.headgrp("Eyes", eyes), *P.neck(SK, .004)]
    # hands: three long fingers and a thumb with round pads
    for q in "LR":
        wr, M, Lh, h = P.hand_[q]; m = -1 if q == "L" else 1; op = h["pose"] == "open"; X = lambda *p_: (m*p_[0], *p_[1:]); c_ = 0 if op else 1
        fg = [spl(f"finger{i}", [X(x*.62, .30, 0, .078), X(x, .50, .004, .070), X(x*1.12+sp, .72, .020+.06*c_, .062), X(x*1.18+sp*1.9, .90*l, .04+.17*c_, .070), X(x*1.2+sp*2.1, .97*l, .05+.21*c_, .076)], SK, .03) for i, (x, sp, l) in enumerate(((.150, .055 if op else .01, .97), (0, .004, 1.06), (-.150, -.060 if op else -.01, .95)))]
        skin.append(put("Hand"+q, M, wr, [ball("palm", [0, .270, 0], [.430, .480, .210], SK), spl("wrist", [(0, -.18, 0, .125), (0, .14, 0, .120)], SK, .06), *fg, spl("thumb", [X(.12, .16, .02, .080), X(.27, .30, .06, .068), X(.35, .42, .09, .064), X(.39, .52, .10+.03*c_, .074)], SK, .04), ball("pad", X(.0, .27, .085), [.26, .28, .06], S2, blend=.02)], size=round(Lh, 5), blend=.02))
    # suit: the body a little larger; folds at the joints, orange rings, chest panel, belt, boots, a small pack on the back
    body = P.torso(SU, .010); suit, ring_ = [], []; Fs = Coat(body, (P.J["waist"][0], 0)); arms = []
    for q in "LR":
        ta = P.arm_tube(q, 0, [x*k*1.12 for x in A]); tl = P.leg_tube(q, 0, [x*k*1.12 for x in G_]); suit += [ta.shape("arm"+q, SU, .02), tl.shape("leg"+q, SU, .02)]
        for i, u in enumerate((.44, .50, .56)): suit.append(ta.ring(f"elbow{q}{i}", u, .0110, SU, 0, 360, lift=-.0045, m=9, blend=.006))
        for i, u in enumerate((.43, .49, .55)): suit.append(tl.ring(f"knee{q}{i}", u, .0120, SU, 0, 360, lift=-.0045, m=9, blend=.006))
        ring_ += [ta.band("cuff"+q, .975, .034, .007, OR, round=.4), ta.band("arm_line"+q, .22, .014, .0045, OR, round=.4)]
    W = P.J["waist"]; seam_ = [stitch(Fs, "front", [(0, y) for y in np.linspace(W[1]+.03, W[1]+.175, 5)], .0028, SD), stitch(Fs, "yoke", [(a, W[1]+.150+.012*math.cos(math.radians(a))) for a in range(-180, 181, 24)], .0026, SD)]
    suit = [grp("Suit", [*body, *suit, *seam_])]
    o, Mc = P.chest_; na = P.on("chest", (0, .352, -.014)); ring_.append(put("Collar", Mc@rot((10, 0, 0)), na, [lathe("o", [0, 0, 0], [[.066, -.036], [.080, -.026], [.084, -.006], [.079, .012], [.068, .019]], OR), cyl("line", [0, -.006, 0], .1, .003, OD, mode="seam", blend=.003), lathe("in", [0, 0, 0], [[.046, -.04], [.046, .03]], OD, mode="sub")]))
    pc = P.pelvis_[0]; ub = [x for x in P.torso(GY, .012) if x["name"] in ("Pelvis", "Waist")]; by = .040; ring_.append(P.belt(ub, GY, by, .032, .008)); Fb = Coat(bigger(ub, .008), (pc[0], pc[2]))
    ba, br = Fb.frame(0, pc[1]+by, .003); ring_ += [grp("Buckle", [cyl("o", [0, 0, 0], .027, .016, OR, axis="z", round=.35), cyl("i", [0, 0, .008], .015, .010, YE, axis="z", round=.5)], at=ba, rotate=br)]
    for a, w_ in ((62, .036), (-58, .044)):
        pa, pr = Fb.frame(a, pc[1]+by-.008, .010); ring_.append(grp(f"Pocket{a}", [box("box", [0, 0, 0], [w_, .046, .028], GY, round=.35), box("flap", [0, .013, .004], [w_+.004, .020, .028], SD, round=.4)], at=pa, rotate=[0, a, 0]))
    ca, cr = Fs.frame(20, W[1]+.108, .004); ring_.append(grp("Panel", [box("plate", [0, 0, 0], [.062, .046, .018], SD, round=.35), *[cyl(f"button{i}", [x, .009, .008], .0072, .012, c_, axis="z", round=.6) for i, (x, c_) in enumerate(((-.018, "#e2544d"), (0, YE), (.018, "#56b7d6")))], box("slot", [0, -.010, .010], [.042, .007, .006], GY, mode="sub", round=.5)], at=ca, rotate=cr))
    # pack
    bk = P.on("chest", (0, .165, -.150)); pack = put("Pack", Mc, bk, [box("case", [0, 0, 0], [.124, .150, .062], GY, round=.35), box("lid", [0, .040, 0], [1, .002, 1], EY, mode="seam", blend=.003), *[grp("tank", [cyl("t", [.036, .006, -.036], .029, .142, SU, round=.8), cyl("band", [.036, .006, -.036], .031, .016, OR, round=.3), cyl("valve", [.036, .084, -.036], .010, .018, OR, round=.4)], **m_)], ball("lamp", [0, .010, -.034], [.020, .020, .012], YE)])
    st = [spl("strap"+q, [(*p_, .0105) for p_ in snap(SDF(body), [P.on("chest", (s_*x, y, zz)) for x, y, zz in ((.070, -.022, .10), (.077, .115, .10), (.082, .205, .09), (.084, .290, .045), (.080, .312, -.02), (.072, .280, -.080), (.060, .200, -.11))], .002)], GY) for q, s_ in (("L", 1), ("R", -1))]
    boots = []
    for q in "LR":
        o_, M = P.foot_[q]; m = 1 if q == "L" else -1; tl = P.leg_tube(q, 0, [x*k*1.12 for x in G_]); up_ = [ball("heel", [0, .050, -.022], [.128, .110, .136], OR), spl("vamp", [(0, .070, .010, .058), (m*.003, .058, .070, .060), (m*.004, .046, .135, .055)], OR, .02), box("ground", [0, .5+.006, .05], [1, 1, 1], OR, mode="intersect")]
        boots.append(put("Boot"+q, M, o_, [grp("upper", up_), grp("sole", [*bigger(up_[:2], .009, GY), box("slab", [0, .015, .05], [1, .030, 1], GY, mode="intersect")]), grp("tread", [box("t", [0, 0, .05], [.3, .012, .012], GY, mode="add")])][:2], size=round(k*1.02, 5))); boots += [spl("shaft"+q, [(*tl.at(u)[:3], tl.at(u)[3]+.006) for u in (.82, .90, .985)], OR, .02), tl.band("boot_top"+q, .815, .028, .012, OD, round=.5)]
    lay = {"Ceramic": skin, "Ceramic_suit": [*suit, *ring_, pack, *st, *boots]}
    save(DE+"alien_figure", "c02", "Painted figure of a friendly little green alien who waves with one of its three-fingered hands. Mass: a big round head over a small chin on a slim child-like body; the suit is that body a little larger. Cut: beds of the large dark eyes, small smile, ear cups, seams. Added: soft rims and lids round the eyes, two feelers with yellow buds, pale spots on the crown, fingers with round pads; suit with ringed elbows and knees, orange collar, cuffs and boots, chest panel, belt pockets and a small pack with two tanks. Mirror: head; the pose is not.",
         T("figurine", ["alien", "martian", "extraterrestrial"], {n: CER for n in lay}, setting=["home"], depicts="alien"), [L(n, [grp("Figure", q, at=[0, -.0035, 0])], .3) for n, q in lay.items()])
    a = P.on("head", (0, .640, -.02)); f_ = P.head_[1][:, 2]; spot(DE+"alien_figure", "c02", a, 1.02*P.hs, [f_[0], 0, f_[2]])


# ================================================================ skeleton
def digits(P, q, th=1.0):
    """Finger bones of the pose in people.py: per finger the points of its joints, in hand units."""
    from people import FINGERS, CURL, THUMB
    wr, M, Lh, h = P.hand_[q]; m = -1 if q == "L" else 1; pose = h.get("pose", "rest"); out = []
    for i, (n, x, r_, l) in enumerate(FINGERS):
        cu = CURL[pose][i]; sp = {"flat": .10, "open": .16, "rest": .05}[pose]*(1.5-i); p_ = V(x*1.10, .47, 0); J = [V(x*.62, .10, 0), p_]; phi = 0
        for a, fr in zip(cu, (.46, .30, .24)): phi += math.radians(a); p_ = p_+V(math.sin(sp)*math.cos(phi), math.cos(phi), math.sin(phi))*l*1.10*fr; J.append(p_)
        out.append((n, J))
    T_ = [V(*p_) for p_ in THUMB[pose]]; out.append(("thumb", [V(.09, .06, .02), T_[1], T_[2]*.98, T_[3]*1.04])); return [(n, [V(m*p_[0], p_[1], p_[2]) for p_ in J]) for n, J in out]
def boneline(n, J, r0, r1, c, waist=.62):
    """A row of small bones: thick at every joint, slim between."""
    pts = [(*J[0], r0)]
    for i, (a, b) in enumerate(zip(J, J[1:])):
        f = lambda t: r0+(r1-r0)*t; m = len(J)-1; q = f((i+.5)/m); e = f((i+1)/m); pts += [(*(a+(b-a)*.28), q*waist*1.1), (*(a+(b-a)*.62), q*waist), (*b, e*1.05)]
    return spl(n, pts, c)
def longbone(n, a, b, r, c, r0=1.6, r1=1.5, w=.30, side_=(1, 0, 0), bow=0.0, **k):
    """A long bone: slim shaft, both ends swollen into a pair of knuckles."""
    a, b = V(a), V(b); d = unit(b-a); l = np.linalg.norm(b-a); s_ = unit(V(side_)-d*(V(side_)@d)); f = np.cross(d, s_)
    g = [spl("shaft", [(*a, r*r0*.82), (*(a+d*l*.13+f*bow*.3), r*1.12), (*(a+d*l*.35+f*bow), r*.96), (*(a+d*l*.65+f*bow), r), (*(b-d*l*.13+f*bow*.3), r*1.15), (*b, r*r1*.82)], c)]
    for e, q, nm in ((a, r0, "head"), (b, r1, "foot")):
        if q > 1.2: g += [ball(f"{nm}{i}", R(e+s_*sg*r*q*.55), [r*q*1.75]*3, c, blend=r*.5) for i, sg in enumerate((1, -1))]
    return grp(n, g, **k)
def skeleton():
    BO, B2, DK, TO, GAP = "#ece3cb", "#dccfae", "#3a302b", "#f6f2e6", "#5a4a3e"
    P = Person(1.60, "m", 1.0, head_size=1.27, pelvis=dict(at=(.030, 0), drop=.022, rot=(0, 6, 7)), chest=(-2, -4, -8), head=(-3, 6, 9), feet=dict(L=dict(at=(.115, .020), yaw=20), R=dict(at=(-.205, .100), yaw=-34, heel=34, y=.046)), knees=dict(L=(.15, 0, 1), R=(-.55, 0, 1)),
               hands=dict(L=dict(at=(.395, 1.420, .085), fwd=(.20, 1, .04), palm=(-.10, -.05, 1), pose="open"), R=dict(at=(-.232, .960, .060), fwd=(.72, -.62, .22), palm=(.55, .30, -.35), pose="rest")), elbows=dict(L=(1, -1.0, -.1), R=(-1, .1, -.45)))
    P.report(); k = P.k; out = []; P.head_ = (P.head_[0]-V(0, .026, 0), P.head_[1])
    # skull
    sk = [ball("cranium", [0, .660, -.090], [.760, .700, .930], BO), ball("forehead", [0, .690, .130], [.620, .500, .480], BO, blend=.08), ball("face", [0, .430, .215], [.470, .380, .400], BO, blend=.07), ball("upper_jaw", [0, .315, .275], [.330, .190, .320], BO, blend=.05),
          spl("cheek", [(.130, .385, .400, .045), (.215, .400, .335, .046), (.285, .425, .205, .034), (.318, .455, .060, .030), (.325, .480, -.040, .034)], BO, .028, **m_), spl("brow", [(.052, .628, .398, .030), (.120, .668, .392, .036), (.195, .655, .355, .036), (.252, .590, .305, .033), (.266, .510, .285, .030)], BO, .030, **m_),
          ball("temple", [.390, .570, .190], [.160, .280, .300], BO, mode="sub", blend=.05, **m_), ball("behind_cheek", [.262, .375, .080], [.090, .150, .240], GAP, mode="sub", blend=.02, **m_)]
    FS = SDF(sk)
    sk += [grp("socket", [ball("hole", [0, 0, 0], [.216, .232, .260], DK)], at=[.140, .512, .405], rotate=[0, 12, 8], mode="sub", blend=.022, **m_),
           grp("nose", [ball("l", [.026, .388, .440], [.056, .120, .190], DK, rotate=[0, 0, 14], **m_), ball("t", [0, .425, .440], [.045, .080, .190], DK)], mode="sub", blend=.010)]
    zf = -1; arc = lambda x, dy: .300+.42*x*x+dy*0; Ze = lambda x: .300+.142*math.sqrt(max(0, 1-(x/.205)**2)) if abs(x) < .205 else .30
    teeth = []
    for i, x in enumerate((.022, .066, .107, .143, .170)):
        z_ = Ze(x); an = math.degrees(math.atan2(x*.142/.205**2, math.sqrt(max(.02, 1-(x/.205)**2)))); w_ = (.043, .041, .039, .036, .030)[i]; y0_ = .252+.95*x*x
        teeth += [box(f"up{i}", [x, y0_, z_-.004], [w_, .070-.004*i, .056], TO, round=.45, rotate=[-4, round(an, 1), 0], **m_), box(f"low{i}", [x, y0_-.066+.002*i, z_-.014], [w_*.96, .060-.004*i, .052], TO, round=.45, rotate=[4, round(an, 1), 0], **m_)]
    jaw = [spl("jaw", [(.284, .440, -.030, .034), (.280, .330, -.018, .040), (.256, .215, .035, .046), (.196, .150, .155, .050), (.105, .118, .285, .060), (0, .108, .335, .066)], BO, .02, **m_), ball("chin", [0, .070, .345], [.200, .100, .110], BO, blend=.04), spl("gum", [(0, .150, .392, .034), (.080, .154, .372, .034), (.150, .172, .318, .032), (.185, .190, .250, .028)], BO, .02, **m_)]
    pts = [spl("gum_up", [(0, .305, .420, .034), (.080, .311, .398, .034), (.150, .328, .344, .032), (.188, .340, .270, .028)], BO, .02, **m_)]
    lights = [grp("bead", [ball("eye", [.138, .505, .322], [.150, .160, .100], "#1d1816"), ball("glint", [.116, .540, .368], [.052, .052, .022], "#fbf7ea"), ball("glint2", [.160, .474, .366], [.026, .026, .016], "#cbbfa6")])]; lights = [*lights, grp("bead_r", [ball("eye", [-.138, .505, .322], [.150, .160, .100], "#1d1816"), ball("glint", [-.160, .540, .366], [.052, .052, .022], "#fbf7ea"), ball("glint2", [-.116, .474, .368], [.026, .026, .016], "#cbbfa6")])]
    out.append(P.headgrp("Skull", [grp("Upper", [*sk[:-2], pts[0], *sk[-2:]]), grp("Jaw", jaw), *teeth, *lights]))
    # spine: a core and a row of vertebrae, each a drum with a spur behind; along pelvis, waist, chest, neck
    pc, Mp = P.pelvis_; o, Mc = P.chest_; sp = [V(pc)+Mp@V(0, .020, -.062)*k, V(P.J["waist"])+V(0, .01, -.040), P.on("chest", (0, .090, -.062)), P.on("chest", (0, .200, -.078)), P.on("chest", (0, .300, -.066)), P.on("chest", (0, .390, -.034)), P.on("head", (0, .300, -.100)), P.on("head", (0, .420, -.100))]
    tb = Tube([(*q, .017) for q in sp]); out.append(tb.shape("spine", B2)); us = np.r_[np.linspace(.045, .335, 5), np.linspace(.405, .690, 6), np.linspace(.750, .905, 4)]
    for i, u in enumerate(us):
        r_ = (.036-.0010*i if i < 5 else .029-.0006*(i-5) if i < 11 else .0235); q = tb.at(u)[:3]; M = basis(tb.dir(u), (0, 0, 1)); h_ = .034 if i < 5 else .025 if i < 11 else .021
        kids = [S("cylinder", "drum", [0, 0, 0], [2*r_*1.12, h_, 2*r_*.95], BO, round=.5), spl("spur", [(0, 0, -r_*.7, .0130), (0, -.006, -r_*1.35, .0120), (0, -.018, -r_*1.95, .0105)], BO, .006)]
        if i < 5: kids.append(ball("wing", [0, 0, -r_*.75], [r_*3.4, .018, .022], BO, blend=.006))
        out.append(put(f"vertebra{i}", M, q, kids))
    # ribs: separate bent bones from the spine round to the breastbone, in the frame of the chest
    rib = []; x_ = lambda *v: tuple(a*k for a in v)
    for i, (y, w_, d_, dr, end) in enumerate(((.338, .082, .078, .030, .318), (.302, .112, .092, .044, .284), (.262, .132, .102, .054, .247), (.220, .143, .108, .060, .210), (.177, .148, .110, .062, .176), (.133, .146, .108, .056, .146), (.090, .136, .100, .044, None))):
        P_ = []
        for a in (172, 145, 112, 78, 48, 24):
            w = math.radians(a); t = (172-a)/148; P_.append((*x_(w_*math.sin(w)**.85, y-dr*math.sin(math.pi*min(1, t*.62))-.0*t, -.004+d_*math.cos(w)*(1.0 if a > 90 else 1.02)), .0150-.0012*(i == 0)))
        if end: P_.append((*x_(.018, end, .098-.012*(i == 0)), .0140))
        else: P_ = P_[:-1]; P_[-1] = (*P_[-1][:3], .0125)
        rib.append(spl(f"rib{i}", P_, BO, 0, **m_))
    rib += [grp("Breastbone", [box("top", R(V(0, .312, .090)*k), R(V(.070, .052, .030)*k), BO, round=.6), box("blade", R(V(0, .225, .101)*k), R(V(.046, .150, .028)*k), BO, round=.6, blend=.010), ball("tip", R(V(0, .140, .101)*k), R(V(.030, .050, .024)*k), BO, blend=.010)], rotate=[0, 0, 0])]
    # shoulder blades and collar bones
    for q, m in (("L", 1), ("R", -1)):
        S0 = Mc.T@(P.J["shoulder"+q]-o); f_ = lambda *v: tuple(V(m*v[0], v[1], v[2])*k); Q = (S0[0], S0[1], S0[2])
        rib += [spl("collar"+q, [(*f_(.024, .338, .088), .0190), (*f_(.075, .346, .092), .0145), (*f_(.130, .356, .055), .0150), (*(V(Q)+V(-m*.004, .022, -.004)), .0190)], BO),
                grp("blade"+q, [grp("plate", [ball("p", [0, 0, 0], [.118*k, .185*k, .026*k], BO), ball("cut", [m*.080*k, -.075*k, 0], [.104*k, .210*k, .1], BO, mode="sub", blend=.008)], at=R(f_(.106, .235, -.106)), rotate=[8, m*-24, m*14]), spl("ridge", [(*f_(.064, .272, -.124), .0110), (*f_(.115, .292, -.116), .0135), (*(V(Q)+V(0, .012, -.026)), .0170)], BO, .01), ball("cup", R(V(Q)+V(-m*.018, .0, -.004)), [.052, .062, .052], BO, blend=.02)], blend=0)]
    out.append(put("Ribcage", Mc, o, rib))
    # pelvis: two flared bowls, sacrum, the rings below
    pv = [grp("sacrum", [ball("s", [0, .020, -.066], [.092, .125, .052], BO), ball("tail", [0, -.050, -.070], [.036, .070, .030], BO, blend=.02), *[ball(f"pit{i}", [.022, .046-.028*i, -.094], [.013, .013, .02], B2, mode="sub", blend=.003, **m_) for i in range(3)]]),
          grp("wing", [grp("plate", [ball("o", [0, 0, 0], [.150, .172, .190], BO), ball("i", [-.018, .020, .012], [.128, .176, .172], BO, mode="sub", blend=.006), box("half", [.09, .010, -.010], [.18, .20, .185], BO, mode="intersect", rotate=[0, 0, -14], blend=.012)], at=[.072, .030, -.008], rotate=[10, 10, -16]),
                       spl("crest", [(.052, .066, -.078, .0165), (.100, .112, -.050, .0175), (.140, .112, .002, .0175), (.146, .080, .050, .0185), (.132, .040, .066, .0150)], BO, .012), ball("socket", [.093, -.045, .010], [.070, .074, .066], BO, blend=.025),
                       spl("ring", [(.088, -.035, .022, .0190), (.050, -.050, .062, .0165), (.014, -.066, .070, .0185), (.030, -.104, .046, .0160), (.058, -.136, .008, .0190), (.078, -.104, -.014, .0175), (.090, -.055, .0, .0190)], BO, .010), spl("root", [(.036, .040, -.060, .026), (.070, .020, -.040, .024), (.092, -.020, -.005, .028)], BO, .02)], **m_)]
    out.append(put("Pelvis", Mp, pc, [grp("scaled", pv, size=k)]))
    # arms and legs
    for q, m in (("L", 1), ("R", -1)):
        a, e, w = (P.J[x+q] for x in ("shoulder", "elbow", "wrist")); wr, M, Lh, h = P.hand_[q]; sx = M[:, 0]; ax = unit(np.cross(e-a, w-e)); d = unit(w-e)
        out += [longbone("upper_arm"+q, a+V(m*.006, 0, 0), e, .0185, BO, 1.55, 1.45, side_=ax), ball("shoulder_ball"+q, R(a), .062, BO)]
        s1 = unit(sx-d*(sx@d)); s0 = unit(ax-d*(ax@d)); s0 = s0 if s0@s1 > 0 else -s0
        for nm, sg, r_ in (("radius", 1, .0132), ("ulna", -1, .0122)): out.append(spl(nm+q, [(*(e+s0*sg*.018-d*(.016 if sg < 0 else -.012)), r_*1.55), (*(e+(w-e)*.16+s0*sg*.021), r_*.98), (*(e+(w-e)*.5+(s0+s1)*sg*.0135), r_*.92), (*(e+(w-e)*.84+s1*sg*.019), r_*1.02), (*(w+s1*sg*.015-d*.008), r_*1.45)], BO))
        hd_ = [ball(f"carpal{i}", [x, y, 0], [.135, .125, .125], BO if i % 2 else B2, blend=.004) for i, (x, y) in enumerate(((-.095, .02), (.0, .0), (.095, .02), (-.055, .105), (.055, .105)))]+[boneline(n, J_, .062, .046, BO, .66) for n, J_ in digits(P, q)]
        out.append(put("Hand"+q, M, wr, [grp("fine", hd_)], size=round(Lh*1.12, 5)))
        a, n_, w = (P.J[x+q] for x in ("hip", "knee", "ankle")); fw = unit(P.foot_[q][1][:, 2]); d = unit(n_-a); sd = unit(np.cross(fw, d)); tr = a+V(m*.050, -.004, -.006)
        out += [ball("hip_ball"+q, R(a), .066, BO), grp("thigh"+q, [spl("neck", [(*a, .022), (*(a+(tr-a)*.6+d*.012), .0205), (*(tr+d*.012), .029)], BO), {**longbone("t", tr+d*.03, n_-d*.018, .0225, BO, 1.1, 1.60, side_=sd, bow=-.010*m), "blend": .012}]),
                ball("knee_cap"+q, R(n_+unit(unit(n_-a)-unit(w-n_)+fw*.35)*.040), [.046, .052, .040], BO)]
        d2 = unit(w-n_); s2 = unit(np.cross(fw, d2)); s2 = s2 if s2[0]*m > 0 else -s2
        out += [longbone("shin"+q, n_+d2*.024, w-d2*.012, .0190, BO, 1.75, 1.25, side_=s2), spl("calf_bone"+q, [(*(n_+d2*.052+s2*.036-fw*.012), .0170), (*(n_+(w-n_)*.30+s2*.038-fw*.012), .0112), (*(n_+(w-n_)*.7+s2*.036-fw*.010), .0112), (*(w+s2*.028+d2*.004), .0180)], BO)]
        o_, Mf = P.foot_[q]; ft = [ball("ankle", [0, .070, .0], [.062, .056, .072], BO), ball("heel", [0, .034, -.040], [.054, .064, .078], BO, blend=.014), spl("arch", [(0, .040, -.020, .026), (m*.002, .058, .040, .025), (m*.004, .052, .066, .022)], B2, .010), ball("cuboid", [m*.024, .040, .040], [.038, .036, .048], BO, blend=.004)]
        for i, (x, z1, r_) in enumerate(((-.034, .205, .0150), (-.011, .204, .0118), (.010, .194, .0112), (.029, .180, .0108), (.046, .162, .0104))): ft.append(boneline(f"toe{i}", [V(m*x*.62, .050-.004*i, .062), V(m*x*1.12, .020, .062+(z1-.062)*.56), V(m*x*1.25, .024, .062+(z1-.062)*.80), V(m*x*1.30, .013, z1)], r_*1.12, r_, BO, .72))
        out.append(put("Foot"+q, Mf, o_, [grp("cut", [*ft, box("ground", [0, .502, .05], [1, 1, 1], BO, mode="intersect")])], size=round(k*1.04, 5)))
    lay = {"Ceramic": out}
    save(DE+"skeleton_figure", "c02", "Painted figure of a cheerful skeleton that waves, one hand on its hip and one foot out on its toes. Every bone is its own form: a skull with sockets, cheek arches, loose jaw and two rows of teeth in a grin; fifteen vertebrae with spurs; seven pairs of ribs with gaps between, bent round to the breastbone; shoulder blades, collar bones, flared pelvis with its rings; two bones in forearm and shin, finger and toe bones thick at each joint. Cut: sockets, nose, temples, the hollow of the pelvis. Mirror: skull, ribs, pelvis; the pose is not.",
         T("figurine", ["skeleton"], {n: CER for n in lay}, setting=["home"], depicts="skeleton"), [L(n, [grp("Figure", q)], .45) for n, q in lay.items()])
    a = P.on("head", (0, .690, -.06)); f_ = P.head_[1][:, 2]; spot(DE+"skeleton_figure", "c02", a, .76*P.hs, [f_[0], 0, f_[2]])


# ================================================================ dragon statue
def mirrored(shapes, n): return grp(n, shapes, **m_)
def dragon():
    from redo13 import plume
    ST, S2, S3, SW, SV, EY = "#9b978b", "#8b877b", "#b2ad9f", "#918d82", "#a6a296", "#4d4943"
    # trunk and neck: a deep chest, the neck in an S, the tail once round the feet
    body = [spl("trunk", [(0, .34, -.44, .27), (0, .52, -.32, .335), (0, .76, -.10, .315), (0, .96, .08, .275), (0, 1.06, .15, .235)], ST), ball("chest", [0, .92, .17], [.56, .56, .46], ST, blend=.10), spl("neck", [(0, 1.00, .13, .240), (0, 1.19, .255, .192), (0, 1.36, .215, .160), (0, 1.52, .090, .140), (0, 1.67, .055, .132), (0, 1.80, .165, .130)], ST, .06)]
    tl = [(0, .36, -.55, .230), (.05, .235, -.84, .190), (.26, .165, -1.06, .155), (.56, .135, -1.02, .128), (.77, .115, -.72, .108), (.83, .098, -.30, .092), (.77, .084, .12, .076), (.60, .070, .48, .062), (.34, .058, .73, .050), (.08, .055, .84, .040)]
    tt = Tube(tl, (0, 1, 0)); tail = [spl("tail", tl, ST, .08)]
    # legs, one side; the haunch folded, the front leg straight under the chest
    hl = [ball("haunch", [.285, .400, -.200], [.360, .640, .640], ST, rotate=[-24, 0, 0]), spl("shin", [(.375, .500, .080, .125), (.400, .330, .060, .100), (.405, .160, -.010, .082), (.405, .090, .060, .080)], ST, .05), ball("knee", [.360, .530, .080], [.190, .220, .200], ST, blend=.05)]
    fl = [ball("shoulder", [.225, .900, .120], [.270, .460, .360], ST, rotate=[14, 0, 0]), spl("arm", [(.250, .820, .120, .125), (.285, .620, .090, .102), (.265, .400, .200, .080), (.262, .210, .300, .070), (.262, .115, .330, .074)], ST, .05), ball("elbow", [.292, .640, .040], [.130, .170, .150], ST, blend=.04)]
    def paw(n, x, z, w, l, yaw, bl=.02):
        k = [ball("pad", [0, .060, 0], [w, .150, l*.80], ST)]; cl = []
        for i in range(4):
            u = (i-1.5)/1.5; X, Z = u*w*.40, l*(.50-.10*u*u); k.append(spl(f"toe{i}", [(X*.75, .075, l*.10, .050), (X, .088, Z*.72, .053), (X*1.14, .050, Z+.010, .046)], ST, .010))
            cl.append(spl(f"claw{i}", [(X*1.14, .072, Z+.034, .030), (X*1.18, .056, Z+.075, .022), (X*1.20, .018, Z+.105, .010)], S3))
        return [grp(n, k, at=[x, 0, z], rotate=[0, yaw, 0], blend=bl)], [grp(n+"_claws", cl, at=[x, 0, z], rotate=[0, yaw, 0])]
    p1, c1 = paw("hind_paw", .420, .150, .250, .330, 10); p2, c2 = paw("fore_paw", .272, .400, .230, .290, 5)
    F = B.Hide([*body, *tail, mirrored([*hl, *fl], "legs")])
    # belly plates: short drums stacked down the front, each standing out over the next one below
    ct = Tube([(0, .30, .02, .24), (0, .52, .09, .27), (0, .74, .17, .27), (0, .94, .205, .235), (0, 1.13, .265, .19), (0, 1.29, .265, .155), (0, 1.45, .170, .130), (0, 1.60, .090, .112), (0, 1.715, .120, .100)]); belly = []
    for i, u in enumerate(np.linspace(.075, .955, 14)):
        q = ct.at(u); d = ct.dir(u); f_ = unit(np.cross(V(1, 0, 0), d)); f_ = f_ if f_[2] > 0 else -f_; h = 1.32*ct.len*.0677; r_ = q[3]; w_ = float(np.interp(u, (0, .22, .50, .72, 1), (.130, .195, .205, .150, .112)))
        P_, _ = F.hits([(V(0, *(q[:3]+f_*1.5)[1:]), -f_)]); belly.append(put(f"plate{i}", basis(-d, f_)@rot((-9, 0, 0)), P_[0]-f_*(.098), [S("cylinder", "p", [0, 0, 0], [2*w_, h, .272], S3, round=.16)]))
    # large scales on neck, shoulder and haunch, one side and its mirror; a crest of blades from the head to the tail
    sc = plume("neck_scale", F, [B.wrap([(0, 1.02, .13), (0, 1.22, .22), (0, 1.40, .20), (0, 1.56, .12), (0, 1.70, .13)], up=(0, 0, -1))(t_, a_) for t_, a_ in ((.93, 52), (.80, 74), (.80, 36), (.66, 56), (.52, 78), (.52, 38), (.38, 58), (.24, 80), (.24, 42))] if 0 else [B.side(1)(z_, y_) for z_, y_ in ((.040, 1.660), (.020, 1.550), (.105, 1.535), (.090, 1.435), (.185, 1.415), (.145, 1.310), (.240, 1.290), (.140, 1.190), (.240, 1.165))], (0, -1, .10), [.105]*3+[.118]*4+[.130]*2, [.130]*3+[.145]*4+[.160]*2, .036, S2, tilt=10)
    sc += plume("shoulder_scale", F, [B.side(1)(z_, y_) for z_, y_ in ((.12, 1.075), (.04, .990), (.17, .985), (-.03, .890), (.10, .885), (.215, .880), (.045, .785), (.165, .780))], (0, -1, .05), .140, .180, .038, S2, tilt=9)
    sc += plume("haunch_scale", F, [B.side(1)(z_, y_) for z_, y_ in ((-.33, .600), (-.17, .565), (-.38, .490), (-.25, .475), (-.12, .465), (-.41, .375), (-.29, .365), (-.16, .355))], (0, -1, -.12), .150, .185, .038, S2, tilt=9)
    crest = []; bk = [(1.79, .0), (1.67, -.07), (1.54, -.06), (1.41, .02), (1.27, .06), (1.13, -.04), (.98, -.16), (.82, -.32), (.64, -.52)]
    def blade(n, p_, up_, along, h, l): return put(n, basis(up_, along)@rot((-16, 0, 0)), V(p_)+unit(up_)*h*.36, [box("b", [0, 0, 0], [.062, h, l], S3, cone=.97)])
    for i, (y, z_) in enumerate(bk):
        d = unit(V(0, *(V(*bk[min(i+1, 8)])-V(*bk[max(i-1, 0)])))); o_ = V(0, -d[2], d[1]); o_ = o_ if o_[2] < 0 else -o_; P_, _ = F.hits([(V(0, y, z_)+o_*1.2, -o_)]); f = (.60, .72, .82, .92, 1.0, 1.08, 1.12, 1.08, .98)[i]; crest.append(blade(f"blade{i}", P_[0], o_, -d, .270*f, .200*f))
    for i, u in enumerate((.12, .22, .32, .42, .515, .61, .70, .785, .865)):
        q = tt.at(u); d = tt.dir(u); f = .92-.62*u; crest.append(blade(f"tail_blade{i}", q[:3]+V(0, q[3]-.012, 0), (0, 1, 0), -d, .230*f, .190*f))
    e, d = tt.at(1)[:3], tt.dir(1); spade = put("Spade", basis(d, (0, 1, 0)), e+d*.085, [grp("leaf", [S("cube", "leaf", [0, -.02, 0], [.180, .180, .075], S3, rotate=[0, 0, 45], round=.12), box("notch", [0, -.165, 0], [.40, .13, .2], S3, mode="sub", rotate=[0, 0, 0]), box("ridge", [0, 0, .036], [.016, .20, .016], ST, round=.4)])])
    # head: broad kind muzzle, round brows, horns swept back, a fan of spikes behind the cheeks
    at, ro, ln = V(0, 1.870, .210), (9, 14, -3), .47; H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w)
    sk = [ball("skull", [0, .040, .10], [.62, .54, .64], ST), ball("cheek", [.185, -.080, .150], [.30, .34, .44], ST, blend=.07, **m_), spl("muzzle", [(0, .000, .26, .235), (0, -.030, .56, .190), (0, -.035, .80, .182)], ST, .07), spl("bridge", [(0, .150, .30, .130), (0, .085, .56, .105), (0, .075, .84, .095)], ST, .06), spl("jaw", [(0, -.170, .16, .165), (0, -.205, .48, .130), (0, -.185, .78, .120)], ST, .05), ball("lip", [.080, -.060, .860], [.200, .190, .200], ST, blend=.05, **m_),
          spl("brow", [(.095, .305, .390, .042), (.190, .335, .310, .054), (.280, .265, .200, .052), (.305, .160, .095, .036)], ST, .05, **m_), ball("nostril_bump", [.085, .120, .880], [.130, .110, .160], ST, blend=.035, **m_), ball("nose_horn", [0, .185, .800], [.080, .130, .130], ST, blend=.035)]
    hF = B.Hide(sk); ec, ey = eye_pair(hF, (.190, .130, .300), 52, 10, .098, .082, .068, 4, S3, ST, S2, (.72, .80), .016, face=.40)
    ey = [{**g_, "children": [x if x["name"] != "pupil" else {**x} for x in g_["children"]]} for g_ in ey]
    for g_ in ey:
        for x in g_["children"]:
            if x["name"] == "pupil":
                for y_ in x["children"]: y_["color"] = EY
    hc = [line("smile", hF, side_(1), [(.930, -.115), (.82, -.140), (.66, -.150), (.48, -.140), (.32, -.105), (.215, -.040)], .021, EY, .024, 11, **m_), B.groove("mouth_front", hF, B.front, [(0, -.120), (.05, -.116), (.10, -.110), (.145, -.108)], .020, EY, .022, **m_), grp("nostril", [ball("hole", [.100, .128, .950], [.050, .036, .070], EY, rotate=[0, 30, 20])], mode="sub", **m_)]
    hp = [(.165, .235, .030, .090), (.225, .400, -.060, .082), (.285, .545, -.210, .068), (.330, .620, -.420, .052), (.345, .625, -.620, .034), (.335, .580, -.780, .014)]; cv = curve(hp, 12); n_ = len(cv); horns = [spl("horn", hp, S3, **m_)]
    for i in range(8):
        j = int(5+i*(n_-22)/7); p_, d = cv[j], unit(cv[j+1][:3]-cv[j-1][:3]); horns.append(S("cylinder", f"ring{i}", R(p_[:3]), R([2*p_[3]+.018, .040, 2*p_[3]+.018]), S2, round=.5, rotate=euler(basis(d, (0, 0, 1))), **m_))
    fan = [grp("fan", [spl("ray0", [(.270, .080, -.02, .046), (.380, .120, -.14, .034), (.500, .170, -.27, .012)], S3), spl("ray1", [(.275, -.030, .00, .048), (.400, -.030, -.12, .036), (.530, -.030, -.25, .012)], S3), spl("ray2", [(.250, -.140, .04, .046), (.350, -.180, -.06, .034), (.450, -.230, -.17, .012)], S3)], **m_), spl("beard", [(.050, -.280, .66, .046), (.060, -.370, .64, .032), (.062, -.440, .58, .012)], S3, **m_)]
    # wings, half folded: arm, wrist with a thumb, three fingers and the skin between them, thick as stone
    Sh, Wr, T1, T2, T3, Bt = (0, 0), (.120, .640), (.900, .330), (.800, -.120), (.560, -.400), (.120, -.360)
    def sheet(n, pts, apex, a, b, sag, scal, t=.052, c=SW):
        a, b, p_ = V(a), V(b), V(apex); m = (a+b)/2; d = m-p_; l = np.linalg.norm(d); w = np.linalg.norm(a-b); Rr = w*w/(8*sag)+sag/2; ang = math.degrees(math.atan2(-d[0], d[1])); q = math.degrees(math.atan2(sag, l))
        k = [put("shell", rot((0, 0, ang)), (*p_, 0), [grp("tilt", [cyl("o", [0, 0, Rr], Rr+t/2, 4, c), cyl("i", [0, 0, Rr], Rr-t/2, 5, c, mode="sub"), box("back", [0, 0, -1.5+Rr*.6], [4, 5, 3], c, mode="intersect")], rotate=[-q, 0, 0])]), grp("field", poly("f", [tuple(x) for x in pts], -.20, .10, c)["children"], mode="intersect")]
        r_ = (w*w/4+scal*scal)/(2*scal); u = d-(a-b)/w*((a-b)/w@d); u = u/np.linalg.norm(u); o_ = m-u*(scal-r_); k.append(cyl("scallop", [*R(o_), 0], r_, 3, c, axis="z", mode="sub")); return grp(n, k)
    ex = lambda a, b, f: tuple(V(a)+(V(b)-V(a))*f); bone = lambda n, pts, c=SV: spl(n, [(x, y, z_, r_) for (x, y), z_, r_ in pts], c)
    wing_ = [sheet("skin1", [Wr, T1, T2], Wr, T1, T2, .050, .075), sheet("skin2", [Wr, T2, T3], Wr, T2, T3, .045, .070), sheet("skin3", [Wr, T3, Bt, Sh], Wr, T3, Bt, .050, .080),
             bone("arm", [(Sh, .0, .105), (ex(Sh, Wr, .35), .030, .078), (ex(Sh, Wr, .75), .030, .064), (Wr, .0, .070)]), bone("finger1", [(Wr, .0, .062), ((.520, .515), .022, .046), (T1, -.02, .022)]), bone("finger2", [(Wr, .0, .058), ((.500, .300), .030, .042), (T2, -.02, .022)]), bone("finger3", [(Wr, .0, .056), ((.370, .110), .026, .040), (T3, -.02, .022)]), ball("wrist", [*Wr, 0], [.160, .160, .140], SV, blend=.02), spl("thumb", [(*Wr, .01, .052), (.075, .735, .030, .038), (.010, .800, .055, .014)], S3)]
    X = unit(V(.40, -.02, -1)); Y = unit(V(.10, 1, 0)-X*(X@V(.10, 1, 0))); wings = [grp("Wings", [put("Wing", np.column_stack([X, Y, np.cross(X, Y)]), (.190, 1.020, -.110), wing_, size=.98)], **m_)]
    ground = lambda c=ST: box("ground", [0, -1, 0], [6, 2, 6], c, mode="sub")
    stone = [grp("Body", [*body, *tail, *[grp("side", [*hl, *fl, *p1, *p2], blend=.045, **m_)], *flat(sk, at, ro, ln), ground()]), grp("Claws", [mirrored([*c1, *c2], "claws"), ground(S3)]), grp("Belly", [*belly, ground(S3)]), mirrored(sc, "Scales"), *crest, grp("Tail_tip", [spade, ground(S3)])]
    stone[0]["children"] += [grp("Head_cuts", [grp("in", cuts([x for x in hc]), at=R(at), rotate=list(ro), size=ln)], mode="sub", blend=.004)]
    stone.append(H("Head_parts", [*horns, *fan]))
    stone[0]["children"].insert(-2, H("Eyelids", [*ec], blend=.012))
    lay = {"Stone": stone, "Stone_wings": wings, "Stone_eyes": [H("Eyes", ey)]}
    save("everyday/props/statues/dragon_statue", "c02", "Stone statue of a whole dragon that sits like a dog, friendly, its head a little turned. Mass: deep chest and trunk, a neck in an S, folded haunches, straight front legs, the tail laid once round the feet. Cut: smile, nostrils, lids, ground plane. Added: a stack of belly plates from throat to seat, each standing out over the next; large scales in rows only on neck, shoulder and haunch; a crest of crisp blades from the nape to the tail with its spade tip; ringed horns swept back, a fan of spikes behind the cheeks. Wings half folded: arm, thumb, three fingers, three hollow fields of thick skin with scalloped edges. Mirror: legs, scales, wings, head; not the tail.",
         T("dragon", ["dragon statue"], {n: {"material": "stone"} for n in lay}, setting=["home"], depicts="dragon"), [L(n, q, .85) for n, q in lay.items()])
    a = at+rot(ro)@(V(0, .265, .14)*ln); spot("everyday/props/statues/dragon_statue", "c02", a, .60*ln, facing(ro))


# ================================================================ lamb (drawn at 1 / LAMB of life)
LAMB = .56
def lamb():
    from redo30 import head_spot
    W, W2, FC, IN, PK, HN, EYE = "#f1ebdf", "#e8e0d1", "#efe5d8", "#e3a49c", "#d98d88", "#6b594c", "#3d281a"
    body = B.trunk([(.575, .235, .098), (.570, .12, .118), (.568, -.03, .124), (.574, -.17, .120), (.592, -.275, .102), (.600, -.335, .072)], [(.672, .20, .042), (.664, .05, .042), (.664, -.12, .044), (.672, -.25, .046), (.645, -.335, .040)], W, [(.500, .20, .072), (.482, .03, .084), (.490, -.14, .078), (.530, -.26, .062)], blend=.035)
    neck = [spl("neck", [(0, .600, .225, .100), (.002, .700, .300, .084), (.006, .790, .345, .074)], W, .045), ball("brisket", [0, .520, .285], [.150, .17, .13], W, blend=.04)]
    core = B.trunk([(.575, .20, .090), (.570, .05, .100), (.572, -.10, .100), (.590, -.26, .080)], None, W)
    hf = dict(r=.0315, h=.044, horn=HN, cloven=True, turn=9)
    # long legs, a little splayed: one front foot ahead, the knees thick, the hocks closer together than the feet
    J = lambda sg, *q: dict(zip(("top", "sho", "elb", "wri", "fet", "foot"), [(sg*x, y, z_) for x, y, z_ in q])); K_ = lambda sg, *q: dict(zip(("hip", "but", "sti", "hock", "fet", "foot"), [(sg*x, y, z_) for x, y, z_ in q]))
    fl = B.foreleg("fl", J(1, (.060, .650, .14), (.088, .530, .262), (.092, .440, .175), (.090, .255, .222), (.112, .090, .238), (.118, 0, .268)), .0355, FC, FC, hf); fr = B.foreleg("fr", J(-1, (.060, .650, .14), (.088, .530, .255), (.092, .440, .160), (.084, .255, .160), (.100, .090, .150), (.106, 0, .176)), .0355, FC, FC, hf)
    hl = B.hindleg("hl", K_(1, (.070, .620, -.21), (.056, .550, -.345), (.096, .455, -.200), (.070, .295, -.352), (.096, .100, -.372), (.104, 0, -.342)), .0385, FC, FC, hf); hr = B.hindleg("hr", K_(-1, (.070, .620, -.21), (.056, .550, -.345), (.096, .455, -.170), (.072, .295, -.285), (.092, .100, -.262), (.098, 0, -.230)), .0385, FC, FC, hf)
    up = ("blade", "triceps", "point", "thigh", "ham"); alll = [*fl[0], *fr[0], *hl[0], *hr[0]]; legs = [x for x in alll if not x["name"].endswith(up)]; wl = [{**x, "color": W} for x in alll if x["name"].endswith(up)]; horn = [*fl[1], *fr[1], *hl[1], *hr[1]]
    for x in legs:
        if "dewclaws" in x["name"]: x["at"][2] += .010; x["blend"] = .004
    legs += [ball(f"knee{q}", R(p_), [.056, .070, .058], FC, blend=.014) for q, p_ in (("l", (.090, .258, .230)), ("r", (-.084, .258, .168)))]
    breeches = [B.muscle(f"sleeve{sg}", (sg*.088, .54, z_), (sg*.092, .400, z_-.035), .090, .120, W, .04) for sg, z_ in ((1, .225), (-1, .205))]+[B.muscle(f"breech{sg}", (sg*.085, .56, -.25), (sg*.090, .405, z_), .100, .150, W, .04) for sg, z_ in ((1, -.265), (-1, -.225))]
    tail = [spl("tail", [(0, .640, -.365, .032), (.004, .590, -.425, .036), (.012, .500, -.445, .038), (.020, .420, -.440, .030), (.022, .385, -.436, .016)], W, .02)]
    fleece = [*body, *neck, *wl, *breeches, *tail]
    # head: short and round, big eyes low at the sides, pink nose; ears straight out
    at, ro, ln = (.008, .850, .375), (15, 17, -4), .262; h = B.Head(FC)
    h.mass(ball("cranium", [0, .080, .17], [.60, .58, .58], FC), ball("cheek", [.130, -.085, .230], [.32, .34, .38], FC, blend=.08, **m_), ball("orbit", [.165, .075, .330], [.17, .19, .24], FC, blend=.07, **m_), spl("muzzle", [(0, -.030, .36, .190), (0, -.060, .56, .142), (0, -.072, .74, .118)], FC, .07), spl("bridge", [(0, .120, .36, .110), (0, .055, .58, .084), (0, .008, .755, .066)], FC, .05), ball("lip", [.048, -.118, .770], [.140, .130, .150], FC, blend=.035, **m_), spl("jaw", [(0, -.150, .24, .120), (0, -.182, .46, .082), (0, -.175, .700, .062)], FC, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.200, .070, .400), 56, 6, .076, .066, .054, -3, "#5a3a22", FC, "#2b1d18", (.86, .86), .010, face=.24)
    nose = patches("nose", mass, [ball("p", [0, .000, .845], [.165, .135, .13], PK), ball("p2", [0, -.060, .860], [.045, .12, .10], PK)], PK, .010)
    hc = [B.groove("nostril", hF, B.front, [(.022, -.040), (.044, -.024), (.058, -.002)], [.011, .015, .010], "#7d3f3c", .024, **m_), B.groove("philtrum", hF, B.front, [(0, -.045), (0, -.085), (0, -.122)], .0105, "#7d3f3c", .017), B.groove("mouth_front", hF, B.front, [(0, -.120), (.040, -.142), (.078, -.144)], .0115, "#7d3f3c", .018, **m_), line("mouth", hF, side_(1), [(.800, -.146), (.73, -.158), (.65, -.150), (.56, -.112)], .0115, "#7d3f3c", .018, 8, **m_)]
    ear = lambda rt: grp("ear", [spl("shell", [(0, -.05, 0, .070), (0, .10, 0, .115), (0, .27, -.010, .122), (0, .43, -.016, .075), (0, .53, -.014, .024)], FC), spl("cup", [(0, .03, .112, .050), (0, .13, .118, .088), (0, .27, .108, .092), (0, .41, .072, .050), (0, .48, .040, .020)], IN, .010, mode="sub"), box("back", [0, .24, -.300], [1, 1.6, .46], FC, mode="sub", blend=.03)], at=[.235, .165, .120], rotate=rt, blend=.035)
    ears = [ear([4, 20, -97]), flip(ear([10, 14, -108]))]
    G = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); M = rot(ro)
    # fleece: tight curls, each a short rope bent into a hook, in loose staggered rows
    g = np.random.default_rng(12); F = B.Hide(fleece); FB = B.Hide([x for x in fleece if x["name"] != "tail"]); view = B.wrap([(0, .600, .30), (0, .580, .0), (0, .610, -.355)]); LL = .66; wool = []
    def curl_(n, FF, v, a, b, sa, sb, r_):
        t0 = g.uniform(0, 360); s_ = 1 if g.random() < .5 else -1; T_ = [t0+s_*x for x in (0, 85, 170, 255)]; q = r_*g.uniform(.86, 1.16)
        return B.lay(n, FF, v, [(a+sa*f*math.cos(math.radians(t)), b+sb*f*math.sin(math.radians(t))) for t, f in zip(T_, (1, 1, .9, .45))], [q*.80, q, q*.94, q*.62], [-q*.42, -q*.22, -q*.12, q*.10], (W, W2)[int(g.random() < .4)], .009)
    rows_ = (0, 34, 66, 98, 130, 160)
    for j, a in enumerate(rows_):
        m = 9 if j < 5 else 3
        for sg in ((1,) if a == 0 else (1, -1)):
            for i in range(m): wool.append(curl_(f"curl{j}{sg}{i}", F, view, (i+(.28 if (j+(sg > 0)) % 2 else .74)+g.uniform(-.14, .14))/m*.98+.01, sg*(a+g.uniform(-6, 6)), .026/LL, 11.5, .0265))
    nk = B.wrap([(0, .60, .245), (0, .70, .310), (.006, .80, .355)], up=(0, .6, -1))
    for k_, (u, As) in enumerate(((.30, (0, 50, -50, 100, -100, 150, -150)), (.62, (26, -26, 80, -80, 130, -130, 180)), (.90, (0, 56, -56, 112, -112)))):
        for a in As: wool.append(curl_(f"neck{k_}{a}", F, nk, u+g.uniform(-.03, .03), a+g.uniform(-6, 6), .10, 15, .0245))
    for sg in (1, -1):
        for k_, (z_, y) in enumerate(((.235, .455), (.180, .470), (-.215, .470), (-.285, .455), (-.330, .500))): wool.append(curl_(f"leg{sg}{k_}", F, side_(sg), z_, y, .024, .024, .0235))
    for k_, (x, y) in enumerate(((.0, .57), (.012, .505), (.018, .44))): wool.append(curl_(f"tail{k_}", F, B.back, x, y, .018, .020, .0210))
    for k_, (x, y) in enumerate(((0, .625), (.045, .585), (-.048, .580), (.0, .545), (.052, .510), (-.050, .505), (.004, .475))): wool.append(curl_(f"chest{k_}", F, B.front, x, y, .026, .026, .0255))
    for k_, (x, y) in enumerate(((.058, .620), (-.055, .615), (.066, .545), (-.066, .540), (.062, .470), (-.060, .465))): wool.append(curl_(f"rump{k_}", FB, B.back, x, y, .024, .024, .0240))
    # a cap of curls between the ears
    poll = [ball("poll", R(V(at)+M@(V(0, .300, .075)*ln)), [.120, .080, .110], W, rotate=R(ro)), ball("poll_back", R(V(at)+M@(V(0, .150, -.080)*ln)), [.140, .140, .100], W, blend=.03)]; FP = B.Hide(poll); tp = B.look(V(at)+M@(V(0, .250, .060)*ln), ro[1], 42)
    for k_, (x, y) in enumerate(((-.034, -.004), (.034, -.006), (0, .010), (-.022, .040), (.024, .040), (.0, -.026))): wool.append(curl_(f"cap{k_}", FP, tp, x, y, .017, .017, .0190))
    tb_ = B.look(V(at)+M@(V(0, .200, -.060)*ln), 180+ro[1], 18)
    for k_, (x, y) in enumerate(((-.036, .034), (.034, .036), (0, .002), (-.040, -.022), (.040, -.020), (0, -.046))): wool.append(curl_(f"nape{k_}", FP, tb_, x, y, .018, .018, .0205))
    Ls = [("Lamb", inflate(core, -.012, "#c2605a"), .6), ("Wool_fleece", [grp("fleece", [*fleece, *poll, *wool])], .95), ("Skin_face", [grp("legs", [*legs, box("ground", [0, -2, 0], [9, 4, 9], FC, mode="sub")]), G("Head", [*mass, *ears, *ec, *hc]), G("Nose", [nose, *[{**x} for x in hc[:2]]])], .7), ("Horn_hooves", horn, .45), ("Obsidian_eyes", [G("Eyes", ey)], .10)]
    animal_out(AN+"lamb", "c02", "Young lamb on long, slightly splayed legs, its head turned and tilted. Mass: a short slim trunk high off the ground, thick knees, narrow hocks, short round head with a soft muzzle, a woolly hanging tail. Cut: ear cups, lids, nostrils, smile, cloven hooves. Added: tight curls, each a short rope bent into a hook, in loose staggered rows over back, sides, neck and thighs, and a cap of them between the ears; big ears straight out, pink inside; pink nose. Mirror: head; body, legs and fleece are not.",
               "lamb", ["baby sheep", "lambkin"], ["farm"], Ls, {"Lamb": "lamb", "Wool_fleece": {"material": "wool", "hollow": True}, "Skin_face": {"material": "skin", "hollow": True}, "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"}, size=LAMB)
    head_spot(AN+"lamb", "c02", V(at)+M@(V(0, .240, .20)*ln), .58*ln, LAMB, facing(ro))


ALL = dict(genie=genie, fairy=fairy, wizard=wizard, alien=alien, skeleton=skeleton, dragon=dragon, lamb=lamb)
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
