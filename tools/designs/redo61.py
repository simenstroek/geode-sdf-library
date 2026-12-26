"""REDO 61: rattlesnake, iguana, tortoise, caterpillar; mole, groundhog, opossum, sloth, badger (c03).
Usage: python tools/designs/redo61.py [name ...]   (writes the candidate; no name: all)
Small animals are drawn larger inside one group with `size` per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger, put
from he01 import rot, euler, R, curve
import beasts as B
from he04 import inflate
from he16 import fine
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line, locks
from redo37 import gather, inside
from redo46 import relief, eye_at, swell, head_group, solid
from redo49 import out, strand, along as along_
from redo56 import legs4, nose_, mouth, sub
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}
class Path_:
    """A curve (x, y, z, radius): at(u), dir(u), u 0..1 along its length."""
    def __init__(s, pts, m=10): s.c = curve(pts, m); s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c[:, :3], axis=0), axis=1))]; s.L = s.l[-1]; s.l /= s.L
    def __call__(s, u): return V([np.interp(u, s.l, s.c[:, k]) for k in range(4)])
    def dir(s, u, e=.004): return unit(s(min(1, u+e))[:3]-s(max(0, u-e))[:3])


# ================================================================ rattlesnake (1 unit = 10 cm)
def rattlesnake():
    T_, T2, D1, D2, PE, C, CD, N, HN, TG = "#cdac7c", "#b8946a", "#6a4329", "#8f6240", "#ecd9af", "#f0e2bf", "#c9b083", "#2a1d15", "#dcb98a", "#a8323c"
    # the path from the rattle to the neck: up out of the middle, a wide thick ring on the ground, a second turn lying on its left half, then the neck
    P = [(.86, 1.50, -.42, .115), (.88, 1.10, -.48, .130), (.95, .66, -.62, .165), (1.22, .34, -.86, .225), (1.72, .29, -.84, .285), (2.12, .33, -.34, .325), (2.08, .36, .34, .355), (1.55, .38, .92, .375), (.75, .39, 1.22, .388), (-.15, .39, 1.34, .392), (-1.05, .39, 1.12, .392), (-1.66, .39, .52, .390), (-1.72, .39, -.26, .388), (-1.22, .39, -.94, .384),
         (-.42, .42, -1.12, .380), (.22, .58, -.72, .376), (.30, .82, -.02, .370), (-.12, .95, .58, .362), (-.84, 1.0, .70, .354), (-1.26, 1.05, .14, .344), (-.96, 1.12, -.46, .330), (-.40, 1.36, -.66, .310), (.02, 1.74, -.56, .290), (.16, 2.12, -.30, .266), (.13, 2.46, -.08, .242), (.05, 2.68, .15, .215)]
    # let the upper turn rest on the lower one: each of its points at the height where it just touches what lies under it
    P = V(P); low = curve(P[:15], 10)
    for i in range(16, 21):
        d2 = (low[:, 0]-P[i, 0])**2+(low[:, 2]-P[i, 2])**2; q = ((low[:, 3]+P[i, 3])*.965)**2; ok = d2 < q; P[i, 1] = max(P[i, 1], (low[ok, 1]+np.sqrt((q-d2)[ok])).max() if ok.any() else 0)
    dy = P[20, 1]-1.12; P[21:, 1] += dy*V(.9, .8, .7, .7, .7)
    p_ = Path_(P); un = float(p_.l[20*10]); gaze = V(math.sin(math.radians(10)), 0, math.cos(math.radians(10)))
    def dorsal(u):
        d = p_.dir(u); p = p_(u); w = np.clip((u-un)/(.55*(1-un)), 0, 1); o = unit(V(p[0]*.6, 0, p[2])+1e-6)*(1 if u > .12 else 0); up = (V(0, 1, 0)+o*.20)*(1-w)+V(-.1, .25, -1)*w
        if u < .13: up = up*(u/.13)+V(.3, .1, -1)*(1-u/.13)
        return unit(up-d*(up@d))
    body = [spl("body", P, T_)]
    us = np.r_[np.linspace(.06, un, 34), np.linspace(un, .995, 14)[1:]]; bl = [(*(p_(u)[:3]-dorsal(u)*p_(u)[3]*.13), p_(u)[3]*.975) for u in us]; belly = [spl("belly", bl, C)]
    # diamonds along the back: each a piece of the body's own tube, a little thicker, cut out by a four-sided prism that stands square on the back there
    dia, blot = [], []; u = .128; i = 0
    while u < .955:
        p = p_(u); r = p[3]; l = r*(1.92 if u < un else 1.75); du = l/p_.L; n, t = dorsal(u), p_.dir(u); M = basis(n, t)
        def tube(g, k=.62): return spl("tube", [(*p_(np.clip(u+q*du, 0, 1))[:3], p_(np.clip(u+q*du, 0, 1))[3]+g) for q in (-k, 0, k)], "#000000")
        for q, (w, ln, g, col) in enumerate(((1.66, 1.00, .010, PE), (1.44, .84, .018, D1), (.84, .46, .026, D2))):
            dia.append(grp(f"diamond{i}_{q}", [{**tube(g), "color": col}, S("polygon", "cut", R(p[:3]+n*r*.9), R([w*r, 1.9*r, ln*l]), col, points=4, rotate=euler(M), mode="intersect")]))
        X = np.cross(n, t); v = min(.98, u+du*.53); pv, nv, tv = p_(v), dorsal(v), p_.dir(v); Xv = np.cross(nv, tv)
        for s in (1 if u < un else (-1)**i,):
            a = math.radians(76); w = unit(nv*math.cos(a)+Xv*s*math.sin(a)); q = pv[3]; blot.append(ball(f"blot{i}{s}", R(pv[:3]+w*(q-.085)), R([.62*q, .20, .74*q]), D2, rotate=euler(basis(w, tv))))
        u += du*1.06; i += 1
    # dark rings on the tail, the rattle: a stack of loose horny rings, each gripping the next, smaller to the tip
    rings = [spl(f"ring{k}", [(*p_(q)[:3], p_(q)[3]+.012) for q in (x-w, x, x+w)], N) for k, (x, w) in enumerate(((.010, .0055), (.034, .0055), (.057, .005), (.078, .004)))]
    a0 = p_(.0); ax = unit(V(P[0][:3])-V(P[1][:3])+V(.05, .1, .02)); rat = []; h = -.02
    for k in range(8):
        w = .152*(1-.062*k); hh = .118*(1-.03*k); rat.append(lathe(f"bead{k}", [0, h+hh/2, 0], [R(q) for q in ([w*.60, -hh*.62], [w*.98, -hh*.36], [w, -hh*.05], [w*.80, hh*.22], [w*.92, hh*.34], [w*.55, hh*.62])], (HN, "#c9a273")[k % 2])); h += hh*.92
    rat.append(ball("button", [0, h+.015, 0], [.135, .15, .125], HN)); rattle = [put("rattle", basis(ax, (0, 0, 1)), a0[:3], [*rat, box("furrow", [0, .4, .16], [.020, 1.2, .060], "#a98052", mode="sub"), box("furrow_b", [0, .4, -.16], [.020, 1.2, .060], "#a98052", mode="sub")])]
    # belly plates across the front of the neck
    gr = []
    for k, u in enumerate(np.linspace(un+.02, .985, 19)):
        D = -dorsal(u); d = p_.dir(u); X = np.cross(d, D); r = p_(u)[3]*.975; o = p_(u)[:3]+D*p_(u)[3]*.13
        gr.append(spl(f"plate{k}", [(*(o+(D*math.cos(a)+X*math.sin(a))*(r+.007)-d*.03*(1-abs(a)/1.2)), q) for a, q in ((-1.1, .010), (-.6, .014), (0, .016), (.6, .014), (1.1, .010))], CD))
    # head: a broad arrow, much wider than the neck, flat on top, venom cheeks, square snout
    at, ro, ln = (.035, 2.735+dy*.7, .175), (9, 10, 0), .96; h = B.Head(T_)
    h.mass(ball("skull", [0, .035, .30], [.60, .34, .66], T_), ball("venom", [.215, -.045, .185], [.38, .33, .50], T_, blend=.07, **m_), spl("snout", [(0, .015, .48, .165), (0, -.005, .70, .140), (0, -.010, .850, .122)], T_, .07), ball("lip", [.085, -.050, .74], [.17, .19, .36], T_, blend=.05, **m_), ball("brow", [.142, .118, .48], [.13, .085, .40], T_, blend=.055, rotate=[6, 12, 0], **m_), spl("jaw", [(0, -.115, .20, .115), (0, -.125, .50, .105), (0, -.110, .800, .080)], T_, .03), ball("jaw_side", [.17, -.125, .20], [.28, .19, .50], T_, blend=.05, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.185, .050, .535), 66, 6, .066, .054, .050, -4, "#d99a35", T2, N, (.38, .92), .014, face=.36)
    # dark band through the eye to the corner of the jaw, a pale line on each side
    BF = B.Hide(mass); v = side(1); bandp = [(.62, -.005), (.50, .018), (.36, -.012), (.20, -.055), (.03, -.075)]
    mk = [*[B.mark(f"pale{s}", BF, v, [(z, y+s*.066) for z, y in ((.44, .008), *bandp[2:])], [.012, .026, .028, .012], PE, .009, **m_) for s in (1, -1)], B.mark("cheek_band", BF, v, bandp, [.026, .044, .050, .046, .022], D1, .012, **m_)]
    crown = [B.mark("crown", BF, over, [(.105, .43), (.135, .28), (.150, .10)], [.010, .040, .034], D1, .010, **m_)]
    chin = [patches("chin", mass, [ball("c", [0, -.205, .45], [.90, .22, 1.30], C)], C, .008)]; mF = B.Hide(bigger(mass, .010))
    lips = solid([line("smile", mF, side(), [(.94, -.082), (.80, -.100), (.60, -.108), (.40, -.098), (.20, -.060)], .011, N, .018, 9, **m_), line("lip", mF, front, [(-.12, -.080), (0, -.074), (.12, -.080)], .010, N, .018, 5)])
    P1 = hF.hits([side()(.815, .022), side()(.735, -.012)])[0]; holes = [ball("nostril", R(P1[0]), [.045, .030, .040], N, **m_), ball("pit", R(P1[1]), [.050, .036, .044], N, **m_)]
    scale = solid([line("brow_line", hF, over, [(.060, .70), (.085, .55), (.080, .36)], .009, T2, .010, 6, **m_), line("mid_line", hF, over, [(0, .84), (0, .74), (0, .66)], .009, T2, .010, 4)])
    tongue = [spl("tongue", [(0, -.088, .86, .022), (0, -.088, 1.03, .020), (0, -.112, 1.16, .019)], TG), *[spl(f"fork{e}", [(0, -.110, 1.15, .017), (e*.035, -.118, 1.23, .015), (e*.085, -.095, 1.31, .012)], TG) for e in (1, -1)]]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .08
    Ls = [("Meat", [spl("flesh", [(*p[:3], max(.02, p[3]*.62)) for p in P[4:]], "#c98a86")], .6), ("Skin_tan", [grp("skin", [*body, *sk, H("Cuts", [*lips, *holes, *scale], mode="sub"), H("Head", ec, blend=.004), *blot, *rings])], .55), ("Skin_brown", [*dia, H("Marks", [grp("m", [*mk, *crown, *[ball(f"room{s}", R(eye_at(hF, (.185, .050, .535), 66, 6)[0]*V(s, 1, 1)), [.15, .118, .128], T_, mode="sub") for s in (1, -1)]])])], .55), ("Skin_belly", [grp("belly", [*belly, grp("plates", gr, mode="sub", blend=.006)]), H("Chin", [*chin, grp("lips", lips, mode="sub")])], .55), ("Skin_tongue", [H("Tongue", tongue)], .4), ("Horn", rattle, .45), ("Eyes", [H("Eyes", ey)], .10)]
    out("rattlesnake", "c02", "Rattlesnake in a heap of thick coils, the neck raised in an S, the rattle held up out of the middle. Drawn in units of 10 cm inside a shrunk group. Mass: one tapering tube on a computed path, a wide ring on the ground and a second turn that rests on it; the belly is the same path moved down. Added: diamonds along the back in three steps (pale edge, dark, lighter heart), each a piece of the body's own tube cut out by a four-sided prism square to the back, smaller blotches between them on the sides, dark tail rings, a rattle of eight horny beads. Head: broad arrow with venom cheeks and brow ridges, dark band through the eye. Cut: lips, nostrils, heat pits, belly plates, furrow of the rattle.",
        "rattlesnake", ["rattle snake", "rattler"], ["desert"], Ls, {"Meat": "meat", "Skin_tan": FUR("skin"), "Skin_brown": FUR("skin"), "Skin_belly": FUR("skin"), "Skin_tongue": "skin", "Horn": "horn", "Eyes": "obsidian"}, .115, ("Skin_belly",))
    head_spot(AN+"rattlesnake", "c02", V(at)+rot(ro)@(V(0, .128, .36)*ln), .54*ln, .115, facing(ro))


# ================================================================ iguana (1 unit = 30 cm)
def iguana():
    G, G2, G3, GL, BD, Y_, YD, SP, N, HN, PA = "#7fb04c", "#6a9a3f", "#557f34", "#a3c878", "#6c6740", "#f0c655", "#d3a240", "#d9b072", "#2b2a1c", "#4a4335", "#bfd6b0"; g = np.random.default_rng(3)
    core = [spl("trunk", [(0, .640, .46, .175), (0, .600, .22, .228), (0, .540, -.10, .250), (0, .465, -.42, .226), (0, .400, -.72, .172)], G), spl("back", [(0, .740, .34, .110), (0, .720, .05, .120), (0, .640, -.28, .115), (0, .520, -.62, .095)], G, .08), ball("flank", [.085, .500, -.08], [.330, .360, .86], G, blend=.08, rotate=[14, 0, 0], **m_), spl("keel", [(0, .505, .42, .120), (0, .425, .12, .140), (0, .365, -.20, .130), (0, .350, -.50, .105)], G, .07)]
    neck = [spl("neck", [(0, .680, .44, .165), (.005, .800, .64, .142), (.012, .915, .82, .130)], G, .07), spl("nape", [(0, .790, .40, .080), (.005, .900, .58, .070), (.012, 1.000, .76, .066)], G, .06)]
    tp = [(0, .405, -.70, .165), (.015, .310, -1.05, .134), (.085, .215, -1.42, .110), (.270, .150, -1.78, .090), (.570, .108, -2.05, .072), (.930, .082, -2.12, .057), (1.260, .064, -1.94, .044), (1.480, .050, -1.60, .032), (1.560, .038, -1.20, .021), (1.520, .030, -.86, .0115)]
    tail = [spl("tail", tp, G, .06)]; tb = Path_(tp)
    legs, claws = [], []
    def leg_(n, pts, foot, yaw, toes, r, c, mus):
        legs.append(spl(n, pts, c, .05)); a, b, w, d_ = mus; legs.append(B.muscle(n+"_mus", a, b, w, d_, c, .05, out=(0, 1, 0), long=1.2)); a0 = math.radians(yaw); f = V(*foot); wr = V(*pts[-1][:3])
        legs.append(spl(n+"_palm", [(*wr, pts[-1][3]), (*((wr+f)/2+V(0, .008, 0)), pts[-1][3]*.95), (*f, r*1.65)], c, .025))
        for i, (a, l, bend) in enumerate(toes):
            t = a0+math.radians(a); d = V(math.sin(t), 0, math.cos(t)); q_ = V(d[2], 0, -d[0]); p = lambda u, y: f+d*l*u+q_*bend*l*u*u+V(0, y-f[1], 0)
            legs.append(spl(f"{n}_toe{i}", [(*p(.04, .036), r*1.10), (*p(.36, .046), r), (*p(.66, .030), r*.98), (*p(1, .022), r*.74)], c, .010)); claws.append(spl(f"{n}_claw{i}", [(*p(.96, .026), r*.62), (*p(1+.030/l, .032), r*.52), (*p(1+.075/l, .014), .0135)], HN))
    for sg, dz in ((1, .10), (-1, -.09)):
        leg_(f"arm{sg}", [(sg*.120, .640, .36, .115), (sg*.300, .585, .285+dz*.3, .100), (sg*.420, .490, .270+dz*.6, .082), (sg*.445, .300, .345+dz*.9, .066), (sg*.450, .125, .420+dz, .046)], (sg*.462, .046, .480+dz), sg*20,
             ((sg*-58, .150, 0), (sg*-28, .215, -sg*.1), (0, .245, 0), (sg*26, .225, sg*.1), (sg*56, .150, sg*.1)), .0235, G, ((sg*.150, .650, .34), (sg*.400, .510, .270+dz*.6), .20, .24))
        leg_(f"leg{sg}", [(sg*.100, .430, -.60, .130), (sg*.290, .430, -.500-dz*.4, .122), (sg*.450, .370, -.420-dz*.8, .092), (sg*.470, .215, -.560-dz, .068), (sg*.460, .090, -.665-dz, .046)], (sg*.478, .044, -.590-dz), sg*26,
             ((sg*-46, .140, 0), (sg*-22, .225, -sg*.05), (sg*2, .305, 0), (sg*24, .345, sg*.12), (sg*62, .190, sg*.1)), .0240, G, ((sg*.120, .450, -.61), (sg*.430, .390, -.430-dz*.8), .23, .29))
    # head: high and blunt, heavy jaw, the big round scale below the ear
    at, ro, ln = (.014, .990, .770), (3, 14, 0), .540; h = B.Head(G)
    h.mass(ball("skull", [0, .060, .24], [.46, .50, .60], G), ball("cheek", [.130, -.105, .24], [.30, .40, .44], G, blend=.07, **m_), spl("snout", [(0, .060, .44, .185), (0, .020, .68, .155), (0, -.010, .855, .125)], G, .06), ball("nose", [0, .060, .840], [.18, .14, .20], G, blend=.04), ball("brow", [.130, .185, .42], [.14, .11, .36], G, blend=.035, rotate=[8, 6, 0], **m_), spl("jaw", [(0, -.185, .22, .145), (0, -.160, .52, .120), (0, -.125, .800, .080)], G, .035), ball("jowl", [.140, -.200, .16], [.22, .28, .34], G, blend=.05, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.165, .085, .44), 74, 4, .062, .056, .050, 0, "#d58a35", G2, "#3b3f22", (.50, .72), .014, face=.20)
    BF = B.Hide(mass); v = side(1)
    disc = [B.spot("ear_drum", BF, v, (.115, .020), (.085, .110), "#8f9a62", .006, **m_), B.spot("shield", BF, v, (.150, -.165), (.215, .225), PA, .022, **m_), B.spot("shield_heart", B.Hide(inflate(mass, .020, G)), v, (.150, -.165), (.130, .140), "#d7e5c8", .010, **m_)]
    for i, (z, y, s_) in enumerate(((.300, -.170, .085), (.375, -.150, .070), (.290, -.080, .062), (.012, -.215, .080), (-.010, -.120, .070))): disc.append(B.spot(f"scale{i}", BF, v, (z, y), (s_*1.15, s_), GL, .010, **m_))
    lipz = np.linspace(.40, .86, 7); lips = [B.spot(f"lip_up{i}", BF, v, (z, -.030-.035*(z-.4)), (.062, .046), PA, .008, **m_) for i, z in enumerate(lipz)]+[B.spot(f"lip_low{i}", BF, v, (z-.02, -.118+.030*(z-.4)), (.064, .044), GL, .008, **m_) for i, z in enumerate(lipz)]
    LF = B.Hide(bigger(mass, .004)); mth = solid([line("smile", LF, v, [(.935, -.072), (.82, -.076), (.62, -.076), (.42, -.070), (.30, -.045)], .012, N, .020, 9, **m_), line("lip", LF, front, [(-.10, -.072), (0, -.070), (.10, -.072)], .011, N, .020, 5)])
    Pn = hF.hits([v(.880, .055)])[0][0]; nost = [ball("nostril", R(Pn), [.05, .038, .046], N, **m_)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05; M = rot(ro)
    # throat flap: a thin skin hanging from the chin to the chest, with a toothed front edge
    yw = lambda p: V(at)+M@(V(*p)*ln)
    fc, fr, fa, fb = V(.022, .735, .900), (56, 8, 0), .345, .225; fM = rot(fr)
    flap = grp("flap", [ball("sheet", [0, 0, 0], [.080, 2*fa, 2*fb], Y_), *[spl(f"crease{i}", [(s*.046, y*.8, .02, .010), (s*.043, y, .085, .013), (s*.030, y*1.08, .155-.5*y*y, .010)], YD, mode="sub", blend=.012) for i, y in enumerate((-.17, -.06, .05, .16)) for s in (1, -1)]], at=R(fc), rotate=list(fr))
    teeth = []
    for i, a in enumerate((44, 24, 5, -14, -33)):
        t = math.radians(a); e = V(0, fa*math.sin(t), fb*math.cos(t)); nr = unit(V(0, math.sin(t)/fa, math.cos(t)/fb)); q = lambda l, dn: R(fc+fM@(e+nr*l+V(0, -dn, 0))); teeth.append(spl(f"flap_tooth{i}", [(*q(-.030, 0), .026), (*q(.010, .004), .018), (*q(.036, .014), .0102)], YD))
    body = [*core, *neck, *legs]; coat = [*body, *tail, *sk]; F = B.Hide(coat)
    # crest from the nape to the middle of the tail: long soft spikes, highest on the neck, each leaning back
    line_ = [yw((0, .30, .22)), yw((0, .28, .02)), V(.008, 1.055, .66), V(.003, .980, .52), V(0, .870, .36), V(0, .845, .15), V(0, .800, -.08), V(0, .720, -.34), V(0, .600, -.62), V(.006, .480, -.92), V(.040, .350, -1.28), V(.150, .260, -1.60), V(.390, .195, -1.92)]
    lp = Path_([(*p, .02) for p in line_]); crest = []; rays = []; info = []; u = .035
    while u < .985:
        l = float(np.interp(u, (0, .06, .16, .30, .55, .75, 1), (.080, .150, .200, .165, .120, .075, .034)))*(1, .90, 1.06)[len(info) % 3]; info.append((u, l)); p = lp(u)[:3]; rays.append((p+V(0, 1.2, 0), V(0, -1., 0))); u += (.062+l*.23)/lp.L
    Pp, Np = F.hits(rays)
    for i, ((u, l), p) in enumerate(zip(info, Pp)):
        k = unit(lp.dir(u)+V(0, -.25, -1)*(1.2 if u < .5 else 0)); up = unit(V(0, 1, 0)-k*k[1]); w = .023*(.55+l*3.4)+.003; s = (-1)**i*.006; q = lambda a, b: p+up*a*l+k*b*l+V(s*a, 0, 0)
        crest.append(spl(f"spike{i}", [(*q(-.12, -.10), w), (*q(.35, .02), w*.86), (*q(.75, .26), w*.52), (*q(1.0, .52), .0105)], (SP, "#cfa164")[i % 2]))
    bands = []
    for i, (u, w) in enumerate(((.075, .012), (.155, .014), (.235, .016), (.320, .018), (.408, .019), (.498, .020), (.588, .020), (.678, .020), (.767, .020), (.855, .019), (.940, .018))):
        bands.append(spl(f"band{i}", [(*tb(q)[:3], tb(q)[3]+.008) for q in (u-w, u, u+w)], BD))
    # soft darker bars on the flank, folds of loose skin at neck, armpit and groin
    bars = [B.mark(f"bar{sg}{i}", F, side(sg), [(z+.02, y0), (z, (y0+y1)/2), (z-.05, y1)], [w*.4, w, .012], G2, .007) for sg in (1, -1) for i, (z, y0, y1, w) in enumerate(((.17, .74, .52, .036), (.02, .72, .47, .040), (-.14, .69, .43, .040), (-.30, .62, .40, .036)))]
    fd = [line(f"fold{sg}{i}", F, side(sg), pts, w, G3, w*.8, 8, blend=w*1.2) for sg in (1, -1) for i, (pts, w) in enumerate((([(.545, .865), (.505, .780), (.520, .680), (.580, .600)], .017), ([(.640, .930), (.610, .830), (.640, .740)], .013), ([(.215, .50), (.14, .42), (.03, .40)], .014), ([(-.33, .52), (-.40, .44), (-.38, .37)], .014)))]
    pale = patches("belly", core, [spl("w", [(0, .37, .52, .150), (0, .27, .12, .185), (0, .21, -.22, .180), (0, .22, -.60, .150)], GL)], GL, .008, blend=0)
    Ls = [("Meat", inflate(core[:1], -.045, "#a8443c"), .6), ("Skin_green", [grp("skin", [*coat, *fd, H("Cuts", [*mth, *nost], mode="sub"), H("Head", ec, blend=.004), *bars, *bands, pale])], .6), ("Skin_pale", [H("Scales", [grp("s", [*disc, *lips, grp("mouth", mth, mode="sub")])])], .5), ("Skin_flap", [flap, *teeth], .55), ("Horn_crest", crest, .55), ("Horn_claws", claws, .5), ("Eyes", [H("Eyes", ey)], .10)]
    out("iguana", "c02", "Green iguana up on its front legs, head high and a little turned, the long tail sweeping round to one side. Drawn in units of 30 cm. Mass: deep narrow trunk that sinks to the hips, high blunt head with heavy jowls, legs splayed with elbow and knee out, long thin toes of unlike length. Added: crest of soft spikes from nape to mid tail, longest on the neck, yellow throat flap with creases and a toothed edge, big round scale below the ear, rows of lip scales, dark rings on the tail, soft bars on the flank. Cut: mouth, nostrils, lids, folds of loose skin. Mirror: head; legs and tail are not symmetric.",
        "iguana", ["lizard", "green iguana"], ["forest"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_pale": "skin", "Skin_flap": "skin", "Horn_crest": "horn", "Horn_claws": "horn", "Eyes": "obsidian"}, .30, ("Skin_green", "Horn_claws"))
    head_spot(AN+"iguana", "c02", V(at)+M@(V(0, .205, .30)*ln), .45*ln, .30, facing(ro))


# ================================================================ tortoise (1 unit = 10 cm)
def tortoise():
    SK, SK2, SD, PL, P2, P3, GR, PA, PAD, HN, N = "#b6a782", "#a1916d", "#75684c", "#7c5f3a", "#b08a50", "#d6b571", "#4b3a25", "#dcc793", "#b39a66", "#d9c69c", "#2d261b"
    y0 = .74
    dome = lambda c, g=0: [ball("dome", [0, y0-.10, -.09], R(V(2.36, 2.84, 2.86)+2*g), c)]
    D = B.Hide(dome(PL)); flat_ = lambda c, y=y0-.02: box("flat", [0, y+3, 0], [12, 6, 12], c, mode="intersect")
    def shrink(pts, g):
        P = [V(p) for p in pts]; n = len(P); cen = sum(P)/n; L_ = []
        for i in range(n):
            a, b = P[i], P[(i+1) % n]; d = unit(b-a); nr = V(-d[1], d[0]); nr = nr if nr@(cen-a) > 0 else -nr; L_.append((a+nr*g, d))
        o = []
        for i in range(n): (p, d), (q, e) = L_[i-1], L_[i]; t = np.linalg.solve(np.column_stack([d, -e]), q-p); o.append(tuple(p+d*t[0]))
        return o
    def scute(n, pts, **k):
        """The upper two steps of a shell plate, like growth rings: brown, then a pale heart; each the dome a little larger, cut out by upright planes and a level one below."""
        o = []
        for q, (g, h, c, fl_) in enumerate(((.105, .088, P2, .30), (.205, .112, P3, .46))):
            pp = shrink(pts, g); cen = sum(V(p) for p in pp)/len(pp); kids = [*dome(c, h), box("low", [0, y0+fl_-1, 0], [5, 2, 5], c, mode="sub", blend=.03)]
            for i in range(len(pp)):
                a, b = V(pp[i]), V(pp[(i+1) % len(pp)]); d = unit(b-a); nr = V(-d[1], d[0]); nr = -nr if nr@(cen-a) > 0 else nr; m = (a+b)/2+nr*1.5
                if min(abs(a).max(), abs(b).max()) > 1.45: continue
                kids.append(box(f"e{i}", R([m[0], y0+1, m[1]]), [3, 5, 5], c, mode="sub", rotate=[0, round(-math.degrees(math.atan2(nr[1], nr[0])), 3), 0], blend=.03))
            o.append(grp(f"step{q}", kids))
        return grp(n, o, **k)
    xb = [.46, .40, .42, .41, .38, .42]; hb = [1.85, .74, .20, -.36, -.90, -2.0]; xa = .56; mid = [None, .47, -.08, -.63, None]; low = [1.9, .34, -.16, -.72, -2.1]
    lines, plates = [], []
    def cut_(a, b): a, b = V(a), V(b); m = (a+b)/2; d = b-a; lines.append(box(f"line{len(lines)}", R([m[0], 2, m[1]]), [np.linalg.norm(d)+.02, 5, .040], GR, rotate=[0, round(-math.degrees(math.atan2(d[1], d[0])), 3), 0]))
    for i in range(5):
        L1 = [(xb[i], hb[i])]+([(xa, mid[i])] if mid[i] is not None else [])+[(xb[i+1], hb[i+1])]; plates.append(scute(f"back{i}", [*L1, *[(-x, z) for x, z in L1[::-1]]]))
        for a, b in zip(L1, L1[1:]): cut_(a, b)
        if i < 4: cut_((-.02, hb[i+1]), (xb[i+1], hb[i+1]))
    for i in range(4):
        P_ = [(xa, mid[i]) if i else (xb[0], hb[0]), (xb[i+1], hb[i+1]), (xa, mid[i+1]) if i < 3 else (xb[5], hb[5]), (1.6, low[i+1]), (1.6, low[i])]; plates.append(grp(f"side{i}", [scute("p", P_)], **m_))
        if i < 3: cut_((xa, mid[i+1]), (1.6, low[i+1]))
    shell = [grp("base", [*dome(PL, .058), grp("lines", lines, mode="sub", mirror="x", blend=.02)]), *[{**x, "name": "core"} for x in dome(GR, .012)], *plates]
    # rim plates standing steeply on the edge, flared over the neck and the tail
    def edge(a, y=y0+.03):
        d = V(math.sin(a), 0, math.cos(a)); lo, hi = 0, 3
        for _ in range(36): q = (lo+hi)/2; lo, hi = (q, hi) if D((V(0, y, -.09)+d*q)[None])[0] < 0 else (lo, q)
        return V(0, y, -.09)+d*lo
    E_ = np.array([edge(a) for a in np.linspace(0, math.pi, 300)]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]; N_ = 11; rim = []
    for i in range(N_):
        g_ = lambda t: V(*[np.interp(t, L_, E_[:, k]) for k in range(3)]); a, b = g_(L_[-1]*i/N_), g_(L_[-1]*(i+1)/N_); tan = unit(b-a); o_ = unit(np.cross(V(0, 1, 0), tan)); o_ = o_ if o_@((a+b)/2-V(0, y0, -.09)) > 0 else -o_
        fl = .5+.5*math.cos(4*math.pi*(i+.5)/(2*N_)); fn = max(0, 1-i/2.2); M = basis(unit(V(0, 1, 0)-o_*(.30+.55*fl)), o_); lf = np.linalg.norm(b-a)
        rim.append(put(f"rim{i}", M, (a+b)/2+o_*(.022+.050*fl)+V(0, .02+.03*fl+.15*fn, 0), [box("plate", [0, 0, 0], [lf*(1.02+.13*fl)-.016, .40, .13], (PL, "#876843")[i % 2], round=.55), box("step", [0, .015, .030], [lf*.62, .22, .115], P2, round=.5)], **m_))
    plast = [grp("plastron", [ball("belly", [0, .66, -.05], [1.98, .62, 2.50], PA), box("up", [0, 1.75, 0], [6, 2, 6], PA, mode="sub"), box("mid", [0, .3, 0], [.012, 2, 8], PAD, mode="seam", blend=.018), *[box(f"cross{i}", [0, .3, z], [8, 2, .012], PAD, mode="seam", blend=.018) for i, z in enumerate((.62, .15, -.35, -.80))]])]
    # legs: columns with round soles, elbows turned out, the left front one a step ahead
    legs, claws, sc = [], [], []
    def leg_(n, pts, sole, r, yaw, toes, c=SK):
        legs.append(spl(n, pts, c, .06)); a0 = math.radians(yaw); legs.append(ball(n+"_foot", R(V(sole)+V(0, .11, .02)), [2.15*r, .24, 2.25*r], c, blend=.07))
        for i in range(toes):
            a = a0+math.radians((i-(toes-1)/2)*(96/toes)); d = V(math.sin(a), 0, math.cos(a)); p = V(sole)+d*r*1.02
            claws.append(spl(f"{n}_nail{i}", [(*(p+V(0, .085, 0)-d*.03), .046), (*(p+V(0, .072, 0)+d*.055), .040), (*(p+V(0, .030, 0)+d*.115), .020)], HN))
    fr_, hd = {}, {}
    for sg, dz in ((1, .13), (-1, -.11)):
        pt = [(sg*.52, .74, .74, .25), (sg*.86, .62, .92+dz*.6, .235), (sg*.93, .36, .96+dz, .205), (sg*.91, .12, 1.00+dz, .195)]; leg_(f"arm{sg}", pt, (sg*.91, 0, 1.00+dz), .205, sg*10, 5); fr_[sg] = pt
        pt = [(sg*.52, .70, -.78, .27), (sg*.80, .52, -.90-dz*.7, .245), (sg*.86, .28, -.99-dz, .205), (sg*.87, .10, -1.00-dz, .200)]; leg_(f"leg{sg}", pt, (sg*.87, 0, -1.00-dz), .205, sg*24, 4); hd[sg] = pt
    trunk = [ball("trunk", [0, .74, -.05], [1.96, .62, 2.36], SK)]
    neck = [spl("neck", [(0, .70, .80, .25), (.010, .76, 1.20, .215), (.026, .94, 1.56, .190), (.045, 1.12, 1.80, .175)], SK, .10), spl("collar", [(0, .70, .98, .275), (0, .715, 1.14, .250)], SK, .05)]
    at, ro, ln = (.048, 1.170, 1.700), (4, 15, -2), .66; h = B.Head(SK)
    h.mass(ball("skull", [0, .030, .30], [.60, .52, .70], SK), ball("cheek", [.150, -.060, .30], [.32, .36, .46], SK, blend=.07, **m_), ball("brow", [.140, .115, .46], [.22, .15, .32], SK, blend=.05, **m_), spl("snout", [(0, .010, .50, .215), (0, -.020, .70, .170), (0, -.055, .820, .125)], SK, .06), spl("jaw", [(0, -.165, .30, .160), (0, -.190, .56, .125), (0, -.185, .730, .085)], SK, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.185, .050, .545), 60, 4, .066, .058, .046, -8, "#3a2a18", SK2, N, (.95, .95), .012, face=.18)
    beak = [patches("beak", mass, [ball("b", [0, -.075, .90], [.52, .27, .42], HN), ball("j", [0, -.235, .87], [.50, .17, .46], HN)], "#8d7a55", .012, blend=.01)]
    bF = B.Hide(bigger(mass, .008)); mth = solid([line("mouth", bF, side(), [(.955, -.150), (.87, -.140), (.74, -.128), (.58, -.128), (.46, -.120), (.37, -.085)], .013, N, .022, 11, **m_), line("lip", bF, front, [(-.11, -.140), (0, -.158), (.11, -.140)], .012, N, .020, 5)]); Pn = hF.hits([front(.040, .010)])[0][0]; nost = [ball("nostril", R(Pn), [.036, .030, .05], N, **m_)]
    top = look((0, .05, .36), 0, 74); ck = look((.2, -.02, .34), 84, 6); hs = solid([line(f"s{i}", hF, top, p, .011, SD, .013, 7, **(m_ if p[0][0] or p[-1][0] else {})) for i, p in enumerate(([(0, .33), (0, .22), (0, .10)], [(0, .10), (.085, .05), (.105, -.06)], [(.105, -.06), (.06, -.15), (0, -.18)], [(.085, .05), (.155, .13)], [(.105, -.06), (.21, -.08)], [(0, -.18), (0, -.30)], [(.06, -.15), (.13, -.25)]))]
              +[line(f"c{i}", hF, ck, p, .011, SD, .013, 7, **m_) for i, p in enumerate(([(-.10, .06), (.00, .05), (.10, .09)], [(.00, .05), (.02, -.05), (.07, -.13)], [(.02, -.05), (.12, -.03)]))])
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07
    tail = [spl("tail", [(0, .66, -1.20, .15), (.02, .52, -1.46, .10), (.05, .40, -1.58, .045)], SK, .08)]
    body = [*trunk, *neck, *sk, *legs, *tail]; F = B.Hide(body)
    # wrinkles: soft rings across the neck, lower at the throat; folds where the legs come out
    nv = wrap(neck[0]["points"]); wr = [B.groove(f"wrinkle{i}", F, nv, [(t+.03*math.cos(math.radians(a))*(1 if i % 2 else .4)+.012*math.sin(a*.05+i*2), a) for a in A_], [.010, *[w]*(len(A_)-2), .010], SD, w*.8, blend=.022) for i, (t, w, A_) in enumerate(((.30, .022, range(-150, 151, 30)), (.42, .018, range(-100, 161, 26)), (.53, .020, range(-165, 101, 26)), (.65, .016, range(-120, 141, 26)), (.77, .015, range(-150, 91, 26))))]
    # big overlapping scales down the front of the fore legs, some on the hind ones
    for sg in (1, -1):
        for lst, rows_, nm in ((fr_[sg], ((.40, (-62, -22, 20, 62), .115), (.56, (-44, 0, 42), .120), (.70, (-64, -22, 20, 62), .105), (.83, (-42, 0, 42), .100)), "scale"), (hd[sg], ((.52, (30, 74, 118), .105), (.68, (50, 96), .100), (.82, (30, 74, 118), .092)), "hscale")):
            v = wrap([p[:3] for p in lst], up=(0, 0, 1))
            for j, (t, As, s_) in enumerate(rows_):
                for i, a in enumerate(As): k = (1, .84, 1.12)[(i+j) % 3]; sc.append(B.spot(f"{nm}{sg}{j}{i}", F, v, (t, a*(sg if v(t, 90)[1][0]*sg < 0 or True else 1)), (s_*k*1.65, s_*k*1.9), (SK2, "#b8aa86", SK2)[(i+j) % 3], .024))
    Ls = [("Meat", [ball("meat", [0, .92, -.05], [1.7, .8, 2.0], "#a8443c")], .6), ("Skin_tan", [grp("skin", [*body, *wr, H("Lines", [*hs, *mth, *nost], mode="sub", blend=.006), H("Eyelids", ec, blend=.01), *sc])], .75), ("Horn_shell", [grp("shell", [grp("carapace", [*shell, flat_(GR)]), *rim]), *plast], .45), ("Horn_beak", [H("Beak", [*beak, grp("cuts", [*mth, *nost], mode="sub")])], .45), ("Horn_claws", claws, .5), ("Eyes", [H("Eyes", ey)], .08)]
    out("tortoise", "c02", "Land tortoise walking, the high dome of its shell carried on four stumpy legs, neck out and head raised. Drawn in units of 10 cm inside a shrunk group. Mass: a steep dome cut flat below, flat belly plate, column legs with round soles. Added: five back plates and four a side, each in three steps like growth rings with a pale heart, all of them the dome's own surface cut by upright planes; steep rim plates that flare over neck and tail; big overlapping scales on the legs, blunt nails, horny beak. Cut: rings of wrinkles round the neck, lines between the head scales, mouth, lids, joints of the belly plate. Mirror: shell and head; the legs stride.",
        "tortoise", ["pet tortoise"], ["garden"], Ls, {"Meat": "meat", "Skin_tan": FUR("skin"), "Horn_shell": "horn", "Horn_beak": "horn", "Horn_claws": "horn", "Eyes": "obsidian"}, .1, ("Skin_tan", "Horn_claws"))
    head_spot(AN+"tortoise", "c02", V(at)+rot(ro)@(V(0, .195, .34)*ln), .56*ln, .1, facing(ro))


# ================================================================ caterpillar (1 unit = 1 cm)
def caterpillar():
    G, G2, G3, GL, Y_, YL, DK, OR, RD, N, CK = "#8cc152", "#7db145", "#4f7d2c", "#cfe39a", "#f6cf3d", "#fbe68a", "#3f6a26", "#e08a3c", "#d8412f", "#22301a", "#f0a08c"
    tb = Path_([(.10, .40, -2.42, .34), (.10, .46, -2.05, .42), (.06, .50, -1.60, .46), (.00, .54, -1.15, .48), (-.05, .74, -.74, .50), (-.06, 1.12, -.40, .52), (-.02, 1.34, .06, .53), (.05, 1.16, .52, .52), (.08, .82, .88, .50), (.06, .66, 1.28, .485), (.02, .74, 1.68, .46), (.00, .98, 2.02, .42)])
    n = 12; W_ = V([.80, .94, 1.0, 1.02, 1.0, 1.04, 1.06, 1.03, 1.0, .97, .95, .90]); W_ = W_/W_.sum(); cut_ = np.r_[0, np.cumsum(W_)]*.985
    seg, bel, spots, feet, legs = [], [], [], [], []; frames = []
    for i in range(n):
        u = (cut_[i]+cut_[i+1])/2; l = (cut_[i+1]-cut_[i])*tb.L; p, k, rr = tb(u)[:3], tb.dir(u, .02), tb(u)[3]*(1, 1.03, .985)[i % 3]; M = basis(k, (0, 0, 1) if abs(k[2]) < .5 else (0, 1, 0)); up = unit(V(0, 1, 0)-k*k[1]) if abs(k[1]) < .95 else V(0, 0, 1); M = basis(k, up); T3 = euler(M); frames.append((p, k, up, rr, l)); hm = float(np.clip((p[1]-.6)/.5, 0, 1)) if i < 9 else 0
        # a full ring in front, a smaller fold behind it: the crease between two segments is deep, the one inside a segment shallow
        seg += [ball(f"seg{i}", R(p+k*l*.10), R([2*rr*1.04, l*(1.12+.16*hm), 2*rr]), (G, G2)[i % 2], rotate=T3, blend=.035), ball(f"fold{i}", R(p-k*l*.30), R([1.92*rr, l*(.70+.12*hm), 1.86*rr]), (G, G2)[i % 2], rotate=T3, blend=.05)]
        bel.append(ball(f"under{i}", R(p+k*l*.06-up*rr*.38), R([1.70*rr, l*1.05, 1.28*rr]), GL, rotate=T3, blend=.05))
    F = B.Hide([*seg, *bel])
    for i, (p, k, up, rr, l) in enumerate(frames):
        X = np.cross(k, up); X = X if X[0] > 0 else -X; ray = lambda a, d=0.: (p+k*(l*.10+d), unit(up*math.cos(math.radians(a))+X*math.sin(math.radians(a))), 1)
        z = (.86, 1, 1.06)[(i*2) % 3]*(.80 if i in (0, n-1) else 1)
        for sg in (1, -1):
            a = sg*(58+3*(i % 2)); P, N_ = F.hits([ray(a), ray(sg*13)]); T3 = lambda nn: euler(basis(k-nn*(k@nn), nn)); cap = lambda nm, q, nn, w, h, rise, c: ball(nm, R(q-nn*(.10-rise)), R([w*1.22, h*1.22, .20]), c, rotate=T3(nn))
            spots += [cap(f"ring{sg}{i}", P[0], N_[0], .31*z, .29*z, .040, DK), cap(f"spot{sg}{i}", P[0], N_[0], .225*z, .205*z, .062, Y_)]
            if i % 2 == 0 and i < n-1: spots.append(cap(f"dot{sg}{i}", P[1], N_[1], .115, .115, .024, YL))
        # stumpy sucker feet under the hind part, slim pointed ones under the front three
        gy = p[1]-rr
        if i in (0, 1, 2, 3):
            for sg in (1, -1):
                b = p-up*rr*.45+X*sg*rr*.48; e = V(b[0]+sg*.05, .055, b[2]+(.03 if i else -.06)); feet += [spl(f"foot{sg}{i}", [(*b, .19), (*((b+e)/2), .140), (*(e+V(0, .07, 0)), .115), (*e, .140)], (G, G2)[i % 2], .06)]; legs.append(ball(f"sole{sg}{i}", R(e+V(0, -.005, 0)), [.31, .11, .31], G3))
        if i in (8, 9, 10):
            for sg in (1, -1):
                b = p-up*rr*.62+X*sg*rr*.42; h = (0, 0, .10)[i-8]; e = V(sg*.36+p[0], .045+h*.4, b[2]+.16); m = V(sg*.46+p[0], (b[1]+e[1])*.55, b[2]+.05); legs.append(spl(f"leg{sg}{i}", [(*b, .105), (*m, .080), (*((m+e)/2+V(sg*.0, 0, .03)), .058), (*e, .034)], OR))
    # tail: two soft lobes; head: a big round friendly one
    p, k, up, rr, l = frames[0]; seg += [ball(f"end{sg}", R(p-k*l*.42+V(sg*.10, .02, 0)), [.34, .40, .36], G2, blend=.08) for sg in (1, -1)]
    at, ro, ln = (.0, 1.16, 1.98), (-2, 12, 0), 1.16; h = B.Head(G); HC = "#9ccc5c"
    h.mass(ball("skull", [0, .060, .36], [.98, .94, .84], HC), ball("cheek", [.215, -.130, .44], [.54, .50, .56], HC, blend=.12, **m_), ball("chin", [0, -.230, .47], [.52, .34, .48], HC, blend=.10))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.200, .115, .60), 27, 10, .118, .128, .110, 0, "#3b2417", HC, N, (.80, .80), .010, face=.30)
    v = front; mth = solid([line("smile", hF, v, [(-.265, -.085), (-.19, -.175), (0, -.232), (.19, -.175), (.265, -.085)], .020, "#3a2a18", .030, 13)])
    cheek = [B.spot("blush", hF, v, (.352, -.075), (.130, .100), CK, .010, **m_)]
    crown = [B.spot("brow_dot", hF, look((0, .06, .36), 0, 62), (.0, .02), (.17, .13), Y_, .016), B.spot("crown_dot", hF, look((0, .06, .36), 0, 62), (.170, -.03), (.12, .10), Y_, .014, **m_)]
    def feeler(sg, q): return [spl(f"feeler{sg}", [(sg*.17, .40, .34, .052), (sg*.225, .60, .36, .042), (sg*.300, .78, .44+q, .037), (sg*.400, .90, .54+q, .036)], G3), ball(f"tip{sg}", R([sg*.425, .925, .565+q]), [.155, .165, .155], RD)]
    H = head_group(at, ro, ln); fe = [feeler(1, .03), feeler(-1, -.04)]
    Ls = [("Meat", [spl("flesh", [(*tb(u)[:3], tb(u)[3]*.60) for u in np.linspace(.04, .97, 12)], "#a9c46c")], .6), ("Skin_green", [grp("body", [*seg, *feet]), H("Head", [grp("h", [*mass, grp("cuts", mth, mode="sub", blend=.008)]), *ec, *[f[0] for f in fe]])], .5), ("Skin_pale", [grp("under", bel)], .5), ("Skin_yellow", [*spots, H("Dots", [*cheek, *crown])], .45), ("Skin_red", [*legs, H("Tips", [f[1] for f in fe])], .45), ("Eyes", [H("Eyes", ey)], .08)]
    out("caterpillar", "c02", "Friendly green caterpillar at its true size, 5 cm, walking with a hump in its back, the round head raised and smiling. Drawn in centimetres inside a shrunk group. Mass: twelve plump segments along a computed curve, each a full ring and a smaller fold, none quite like the next; paler belly rings. Added: yellow spots in dark rings down both sides, small pale dots on every second back, stumpy sucker feet behind, slim pointed ones under the front three segments, feelers with red tips, blushing cheeks. Cut: smile, lids. Mirror: face only.",
        "caterpillar", ["grub", "inchworm"], ["garden"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_pale": FUR("skin"), "Skin_yellow": "skin", "Skin_red": "skin", "Eyes": "obsidian"}, .01, ("Skin_red", "Skin_green"))
    head_spot(AN+"caterpillar", "c02", V(at)+rot(ro)@(V(0, .330, .36)*ln), .90*ln, .01, facing(ro))


# ================================================================ mole (1 unit = 10 cm)
def mole():
    C, C2, C3, PK, PK2, PD, HN, N, E1, E2, E3 = "#79717c", "#6b636e", "#5a535d", "#eda99f", "#e2958c", "#b9665f", "#f0e0c4", "#2b2226", "#86633f", "#755436", "#987350"; g = np.random.default_rng(12)
    core = [spl("trunk", [(0, .12, -.34, .33), (0, .42, -.22, .375), (0, .70, .02, .375), (.004, .86, .28, .315)], C), ball("shoulders", [0, .70, .14], [.90, .56, .56], C, blend=.10, rotate=[-20, 0, 0]), ball("chest", [0, .52, .26], [.62, .50, .40], C, blend=.10)]
    at, ro, ln = (.008, .900, .300), (9, 13, -2), .760; h = B.Head(C)
    h.mass(ball("skull", [0, .015, .22], [.62, .54, .66], C), ball("cheek", [.150, -.080, .32], [.36, .34, .46], C, blend=.08, **m_), spl("snout", [(0, -.010, .40, .205), (0, -.045, .62, .130), (0, -.060, .80, .088)], C, .08), spl("jaw", [(0, -.150, .32, .120), (0, -.150, .54, .070), (0, -.135, .665, .042)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass)
    snout = [spl("bare", [(0, -.055, .72, .090), (0, -.064, .83, .080), (0, -.066, .915, .080), (0, -.060, .985, .064)], PK), ball("tip", [0, -.055, .985], [.165, .135, .100], PK, blend=.02), *[ball(f"nostril{e}", [e*.034, -.050, 1.030], [.034, .040, .050], PD, mode="sub") for e in (1, -1)], spl("groove", [(0, -.115, 1.025, .010), (0, -.128, .95, .011), (0, -.137, .87, .010)], PD, mode="sub")]
    rimS = [spl(f"nose_fold{k}", [(x, -.066+.0*x+y, z, .0125) for x, y, z in ((-.080, .02, z0), (-.056, .062, z0-.01), (0, .083, z0-.014), (.056, .062, z0-.01), (.080, .02, z0))], PK2, .010) for k, z0 in enumerate((.840, .895))]
    ec, ey = eye_pair(hF, (.130, .060, .500), 48, 26, .034, .030, .027, 0, "#1d1514", C2, N, (.95, .95), .004, face=.12)
    mth = solid([line("smile", hF, side(), [(.700, -.118), (.62, -.128), (.53, -.128), (.45, -.100)], .012, N, .018, 8, **m_)])
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .10
    # arms: short, thick; hands: broad shovels turned outward, laid on the earth
    arms, hands, claws = [], [], []
    for sg, dz, dy in ((1, .06, 0), (-1, -.03, .03)):
        S_, W_ = V(sg*.30, .66, .24), V(sg*.500, .470+dy, .500+dz); arms += [B.muscle(f"arm{sg}", S_, W_, .32, .34, C, .07, long=1.10)]
        f = unit(V(sg*.42, -.34, .84)); nn = unit(V(sg*.42, .86, .14)); nn = unit(nn-f*(nn@f)); M = basis(f, nn); X = M[:, 0]; pm = W_+f*.13
        k = [put("palm", M, pm, [ball("pad", [0, 0, 0], [.340, .330, .150], PK)]), spl("cuff", [(*(W_-f*.05), .125), (*(W_+f*.05), .118)], PK, .03)]
        for i, (a, l) in enumerate(((-62, .150), (-29, .185), (0, .200), (28, .188), (58, .155))):
            t = math.radians(a); d = f*math.cos(t)+X*math.sin(t); b = pm+X*math.sin(t)*.075+f*.03; q = lambda u, y=0.: b+d*u+nn*y
            k.append(spl(f"finger{i}", [(*q(.03, .010), .054), (*q(l*.75, .022), .046), (*q(l, .012), .040)], PK, .020)); claws.append(spl(f"claw{sg}{i}", [(*q(l*.88, .020), .034), (*q(l+.09, .018), .029), (*q(l+.175, -.022), .014)], HN))
        # creases across the finger roots
        hands.append(grp(f"hand{sg}", k, blend=.02))
    body = [*core, *sk, *arms]; F = B.Hide(body)
    fd = [B.groove(f"fold{sg}{i}", F, side(sg), q, [w*.6, w, w, w*.5], C, w*.42, blend=w*2.2) for sg in (1, -1) for i, (q, w) in enumerate((([(.33, 1.08), (.29, .99), (.29, .90), (.34, .82)], .024), ([(-.02, 1.00), (-.05, .88), (-.02, .76), (.05, .66)], .026)))]
    vel = []                               # velvet: a few broad soft waves of the fur, hardly raised
    for sg in (1, -1): vel += soft(f"wave{sg}", F, side(sg), [(-.12, .90, -.15, -.13), (-.26, .72, -.10, -.15), (.02, .70, -.15, -.12)], .085, C, .02, .95)
    # the mound: fresh earth heaped up round the hole, crumbling outward in clods
    hill = [ball("heap", [0, -.10, -.06], [1.96, .98, 1.80], E1), ball("heap_b", [-.30, .06, -.42], [1.10, .74, .86], E1, blend=.14), ball("heap_c", [.36, .05, -.30], [1.00, .72, .94], E1, blend=.14), ball("lip_l", [.46, .15, .40], [.70, .52, .56], E1, blend=.12), ball("lip_r", [-.47, .16, .38], [.68, .56, .56], E1, blend=.12), ball("lip_f", [.02, .14, .56], [.64, .40, .44], E1, blend=.12)]
    HF = B.Hide(hill); clods = []; got = []
    for tr in range(900):
        a = g.uniform(0, 2*math.pi); u = g.uniform(.18, 1.0); z = u*.99; w = g.uniform(.085, .235)*(1.0-.25*u); x_, z_ = math.sin(a)*z*.97, math.cos(a)*z*.90-.04
        if any(math.hypot(x_-q[0], z_-q[1]) < (w+q[2])*.60 for q in got) or (abs(x_) < .38 and -.50 < z_ < .30) or (abs(abs(x_)-.52) < .24 and .38 < z_ < .90): continue
        got.append((x_, z_, w))
        if len(got) == 40: break
    P, N_ = HF.hits([over(x, z) for x, z, w in got])
    for i, ((x, z, w), p, nn) in enumerate(zip(got, P, N_)):
        if p[1] < .02: p = V(p[0], w*.22, p[2])
        clods.append(box(f"clod{i}", R(p+nn*w*.10), R([w*g.uniform(.9, 1.35), w*g.uniform(.62, .9), w*g.uniform(.8, 1.2)]), (E1, E2, E3)[i % 3], round=float(round(g.uniform(.55, .85), 3)), blend=w*.24, rotate=R(g.uniform(-38, 38, 3)+V(0, g.uniform(0, 180), 0))))
    cracks = [B.groove(f"crack{i}", HF, over, q, [.012, .020, .016, .010], "#5b3f28", .022, blend=.012) for i, q in enumerate((((.62, -.05), (.72, -.10), (.78, -.02), (.88, -.06)), ((-.60, -.10), (-.70, -.04), (-.80, -.12), (-.88, -.08)), ((.10, -.72), (.02, -.80), (.08, -.86), (.02, -.92))))]
    Ls = [("Meat", [spl("meat", [(0, .42, -.22, .30), (0, .70, .02, .31), (0, .86, .28, .25)], "#a8443c")], .6), ("Fur", [grp("coat", [*body, *vel, *fd, H("Cuts", mth, mode="sub"), H("Lids", ec, blend=.01)])], .95), ("Skin_pink", [*hands, H("Snout", [grp("s", [snout[0], snout[1], *rimS, *snout[2:]])])], .5), ("Horn_claws", claws, .45), ("Eyes", [H("Eyes", ey)], .08), ("Soil", [grp("mound", [*hill, *cracks, *clods])], .95)]
    out("mole", "c02", "Mole coming out of its heap of earth, both shovel hands laid on the rim, the pointed nose in the air and a little turned. Drawn in units of 10 cm inside a shrunk group. Mass: a thick round barrel of a body without a neck, heavy shoulders, a cone of a head that runs out in a bare pink snout. Added: broad hands turned outward with five thick fingers and long flat claws, tiny eyes, folds of skin across the nose, faint soft waves in the velvet; the mound from blended heaps with a raised rim and angular clods of unlike size. Cut: nostrils, mouth, soft folds behind head and shoulder, cracks in the earth. Mirror: head; hands differ a little.",
        "mole", ["moles", "digger"], ["garden"], Ls, {"Meat": "meat", "Fur": FUR(), "Skin_pink": "skin", "Horn_claws": "horn", "Eyes": "obsidian", "Soil": "soil"}, .098, ("Soil", "Fur"))
    head_spot(AN+"mole", "c02", V(at)+rot(ro)@(V(0, .175, .36)*ln), .63*ln, .098, facing(ro))


# ================================================================ groundhog (1 unit = 50 cm)
def groundhog():
    C, C2, C3, CR, CR2, F1, SK, SKD, N, IV, HN = "#b48555", "#a07347", "#c2966a", "#ead6ae", "#dcc498", "#8d6f52", "#54453c", "#443730", "#2a2220", "#f4ead0", "#d8c7a8"
    core = [spl("trunk", [(0, .225, -.110, .235), (0, .390, -.105, .275), (0, .590, -.060, .255), (0, .780, -.005, .210), (0, .900, .030, .182)], C), ball("belly", [0, .350, .045], [.520, .540, .460], C, blend=.09), ball("rump", [0, .190, -.150], [.540, .380, .440], C, blend=.08), ball("chest", [0, .690, .070], [.400, .380, .300], C, blend=.08)]
    neck = [spl("neck", [(0, .880, .020, .180), (.004, .980, .045, .172), (.008, 1.050, .070, .165)], C, .07)]
    legs, skin, claws = [], [], []
    for sg, dz in ((1, .03), (-1, -.02)):
        legs += [B.muscle(f"haunch{sg}", (sg*.150, .400, -.140), (sg*.245, .150, .060+dz), .27, .44, C, .08, long=1.16), ball(f"knee{sg}", [sg*.232, .200, .085+dz], [.180, .220, .190], C, blend=.06)]
        o = V(sg*.215, 0, .070+dz); a0 = sg*13; k = [spl("sole", [(*(o+V(0, .052, -.09)), .052), (*(o+V(math.sin(math.radians(a0))*.10, .050, .090)), .058), (*(o+V(math.sin(math.radians(a0))*.17, .046, .160)), .056)], SK)]
        for i, (a, l) in enumerate(((-24, .250), (-11, .290), (2, .300), (15, .282), (30, .225))):
            t = math.radians(a0+a*.8); d = V(math.sin(t), 0, math.cos(t)); q = lambda u, y: o+V(math.sin(math.radians(a0))*.06, 0, 0)+d*l*u+V(0, y, 0); k.append(spl(f"toe{i}", [(*q(.40, .046), .030), (*q(.74, .054), .029), (*q(1, .028), .024)], SK, .014)); claws.append(spl(f"claw{sg}{i}", [(*q(.98, .030), .0165), (*q(1.13, .026), .0135), (*q(1.25, .011), .0102)], HN))
        skin.append(grp(f"foot{sg}", k, blend=.018))
    for sg, dy in ((1, .018), (-1, -.012)):
        E_, W_ = (sg*.262, .610, .110), (sg*.092, .665+dy, .292); legs += [B.muscle(f"upper_arm{sg}", (sg*.165, .800, .040), E_, .155, .195, C, .05, long=1.22), spl(f"fore_arm{sg}", [(*E_, .080), (sg*.200, .618, .215, .070), (*W_, .047)], C, .04)]
        k = [ball("palm", R(V(W_)+V(-sg*.012, -.018, .034)), [.076, .078, .072], SK)]
        for i, (x, l) in enumerate(((.030, .062), (.010, .076), (-.011, .075), (-.031, .060))):
            p0 = V(W_)+V(-sg*.012+x, -.030, .056); e = p0+V(x*.35-sg*.012, -l, .012); m = (p0+e)/2+V(0, .006, .022); k.append(spl(f"finger{i}", [(*p0, .0185), (*m, .0175), (*e, .0140)], SK, .007)); claws.append(spl(f"nail{sg}{i}", [(*e, .0120), (*(e+V(0, -.026, -.004)), .0102)], HN))
        skin.append(grp(f"hand{sg}", k, blend=.010))
    at, ro, ln = (.010, 1.080, -.010), (-3, 19, 2), .420; h = B.Head(C)
    h.mass(ball("cranium", [0, .075, .28], [.600, .480, .660], C), ball("cheek", [.185, -.090, .34], [.380, .430, .480], C, blend=.08, **m_), ball("brow", [.125, .150, .470], [.220, .130, .280], C, blend=.06, **m_), spl("snout", [(0, .025, .48, .205), (0, .000, .68, .165), (0, -.010, .810, .135)], C, .06), spl("bridge", [(0, .150, .46, .100), (0, .105, .68, .084), (0, .070, .845, .066)], C, .05), spl("jaw", [(0, -.200, .34, .150), (0, -.225, .54, .110), (0, -.215, .665, .080)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.180, .110, .50), 52, 10, .058, .054, .050, 0, "#2a1a13", F1, "#2b1c16", (.95, .95), .010, face=.18)
    pads = [ball("pad", [.064, -.070, .838], [.190, .180, .200], CR, **m_), ball("between", [0, -.035, .872], [.150, .130, .130], CR, blend=.03), ball("flew", [.105, -.085, .720], [.150, .150, .260], CR, blend=.05, **m_), ball("chin", [0, -.252, .700], [.200, .120, .190], CR, blend=.02)]
    gape = lambda c: grp("gape", [ball("hole", [0, -.180, .800], [.130, .090, .240], c)], mode="sub", blend=.010); PF = B.Hide([*mass, *pads])
    pc = [B.groove("philtrum", PF, front, [(0, .00), (0, -.05), (0, -.12)], [.009]*3, N, .014), B.groove("smile", PF, front, [(.055, -.142), (.095, -.142), (.130, -.120), (.150, -.085)], [.008, .010, .010, .007], N, .014, **m_)]
    dots = [ball(f"root{i}", R(q), [.017]*3, C2, mode="sub", **m_) for i, q in enumerate(PF.hits([front(x, y) for x, y in ((.045, -.060), (.088, -.055), (.066, -.095), (.110, -.092))])[0])]
    teeth = [box("tooth", [.0265, -.196, .855], [.049, .110, .034], IV, round=.40, rotate=[5, 0, 0], **m_)]; lining = [ball("lining", [0, -.182, .735], [.150, .110, .190], "#8d4a44")]
    nose = [nose_(.150, .105, .095, N, (0, .040, .925))]
    ear = grp("ear", [ball("shell", [0, .040, 0], [.180, .175, .085], C2), ball("bowl", [0, .044, .048], [.120, .115, .080], "#6d4c34", mode="sub", blend=.010)], at=[.262, .225, .180], rotate=[-10, 40, -36], blend=.02, **m_)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    # tail: short, bushy, dark, lying behind to one side
    tp = [(0, .130, -.300, .080), (.030, .095, -.420, .086), (.085, .085, -.530, .088), (.150, .080, -.620, .066), (.200, .070, -.680, .022)]; tail = [spl("tail", tp, F1)]; TF = B.Hide(tail); tv = along_(tp); tuft = []; g = np.random.default_rng(6)
    for j, t in enumerate((.10, .32, .54, .74)):
        for i in range(6): a = 60*(i+(j % 2)*.5)+g.uniform(-10, 10); l = .30*(1, .85, 1.12)[(i+j) % 3]; tuft.append(strand(f"tail{j}{i}", TF, tv, [(t, a), (t+l*.35, a+7), (t+l*.7, a+3), (min(.985, t+l), a-8)], .036*g.uniform(.85, 1.15), (F1, "#7a5e45")[(i+j) % 2], .55, .55, .22))
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); tf, fd = [], []
    for sg in (1, -1):
        v = side(sg); j = .012*sg; u = inside(at, ro, ln, side(sg))
        fd += [line(f"thigh{sg}", F, v, [(-.200+j, .480), (-.090+j, .475), (.050+j, .400), (.130+j, .280)], .020, C, .013, 9, blend=.040), line(f"arm{sg}", F, v, [(-.045, .780), (-.030, .660), (.030, .560), (.120, .530)], .018, C, .014, 9, blend=.026)]
        tf += soft(f"cheek{sg}", F, u, [(.28, -.02, -.17, -.22), (.36, -.18, -.14, -.22), (.20, .10, -.17, -.14)], .036, C, .22, .7)
        tf += soft(f"flank{sg}", F, v, [(-.080+j, .860, -.050, -.140), (-.170+j, .720, -.050, -.140), (-.250-j, .560, -.045, -.140), (-.150, .520, -.050, -.130), (-.330+j, .420, -.030, -.130), (-.230-j, .330, -.045, -.120), (-.080, .300, -.045, -.120), (-.300, .240, -.040, -.110)], .046, C, .36, .8)
    tf += soft("back", F, back, [(-.075, .960, -.01, -.150), (.080, .900, .01, -.150), (-.02, .800, .0, -.155), (-.150, .700, -.02, -.150), (.140, .660, .02, -.150), (.0, .590, .0, -.155), (-.130, .470, -.01, -.14), (.125, .440, .01, -.14), (0, .360, 0, -.14)], .048, C, .36, .8)
    # cream front: from the chin to between the feet, its border in pointed locks
    front_ = [patches("bib", [*core, *neck], [spl("run", [(.012, .985, .30, .095), (0, .860, .28, .125), (0, .680, .30, .135), (0, .460, .34, .165), (0, .260, .33, .165), (0, .130, .27, .120)], CR), *[ball(f"lock{e}{i}", R([e*x, y, z]), [.070, .190, .22], CR, rotate=[0, 0, e*q]) for e in (1, -1) for i, (x, y, z, q) in enumerate(((.115, .800, .22, 16), (.140, .600, .24, 14), (.170, .430, .25, 16), (.165, .260, .26, 14)))]], CR, .011, blend=.02)]
    BF = B.Hide([*core, *neck, *front_]); front_ += soft("tuft", BF, front, [(-.050, .930, -.008, -.14), (.055, .900, .008, -.14), (.0, .800, .0, -.14), (-.075, .540, -.01, -.14), (.080, .525, .01, -.14), (.0, .450, .0, -.14), (-.085, .350, -.01, -.12), (.080, .335, .01, -.12), (.0, .260, .0, -.11)], .044, CR, .26, .5)
    Ls = [("Meat", inflate(core, -.042, "#a8443c"), .6), ("Fur", [grp("coat", [*coat, *tf, *fd, H("Gape", [ball("hole", [0, -.180, .800], [.130, .090, .240], N)], mode="sub"), H("Head", [*ec, ear], blend=.006)])], .85), ("Fur_dark", [grp("tail", [*tail, *tuft])], .85), ("Fur_cream", [grp("front", front_), H("Muzzle", [grp("pads", [*pads, *pc, *dots, gape("#8d4a44")])])], .85), ("Skin", [grp("limbs", skin), H("Mouth", [grp("in", [*lining, ball("room", [0, -.182, .860], [.125, .084, .19], "#6b3430", mode="sub")]), *nose])], .5), ("Ivory", [H("Teeth", teeth)], .35), ("Horn_claws", claws, .45), ("Eyes", [H("Eyes", ey)], .08)]
    out("groundhog", "c02", "Groundhog on the lookout: upright on its hind feet, chubby below and narrow at the neck, both hands held against the chest, the head turned a little and raised. Drawn at twice life size inside a shrunk group. Mass: pear-shaped body on low haunches, flat-crowned head with a blunt snout, small round ears far back. Added: cream front with a border of pointed locks, two front teeth, soft tufts on flank and back, a short dark tail in overlapping locks, hands with four hanging fingers, long hind feet with five toes. Cut: mouth, lids, ear bowls, nostrils, whisker roots, folds of thigh and arm. Mirror: face; limbs differ a little.",
        "groundhog", ["woodchuck", "marmot"], ["garden"], Ls, {"Meat": "meat", "Fur": FUR(), "Fur_dark": FUR(), "Fur_cream": FUR(), "Skin": "skin", "Ivory": "ivory", "Horn_claws": "horn", "Eyes": "obsidian"}, .5, ("Fur", "Fur_dark", "Skin", "Horn_claws"))
    head_spot(AN+"groundhog", "c02", V(at)+rot(ro)@(V(0, .220, .30)*ln), .66*ln, .5, facing(ro))


# ---- loose coats
def strewn(rows_, seed, jt, ja, both=True):
    """Roots (t, angle) for `B.shag`: rows (t, [angles from the top down one side]), every second one half a step on, all shaken so that no row shows."""
    g = np.random.default_rng(seed); o = []
    for j, (t, As) in enumerate(rows_):
        for sg in (1, -1) if both else (1,):
            for k_, a in enumerate(As):
                if a == 0 and sg < 0: continue
                o.append((t+(.5 if k_ % 2 else 0)*jt*1.6+g.uniform(-jt, jt), sg*a+g.uniform(-ja, ja)))
    return o
def pelt(n, F, v, roots, flow, r, tones, seed, vary=(.75, 1.3), blend=.012, fork=.34, bend=6, tip=.0106, up=.0):
    """Loose fur: long clumps that swell slowly out of the coat, bend a little and run out in a smooth point; a share of them (`fork`) splits into a second, shorter point beside the first."""
    g = np.random.default_rng(seed); T_ = (0, .24, .54, .81, 1); rays, meta = [], []
    for i, (a, b) in enumerate(roots):
        da, db = flow(a, b); k = g.uniform(*vary); w = bend*g.uniform(.4, 1)*(1 if g.random() < .5 else -1); q = r*g.uniform(.82, 1.16); c = tones(a, b, i)
        two = [(da*k, db*k, w, q, 0, c)]
        if g.random() < fork: sd = 1 if g.random() < .5 else -1; two.append((da*k*g.uniform(.66, .84), db*k*.8+sd*bend*g.uniform(1.5, 2.3), -w*.5, q*.70, sd*bend*.7, c))
        for dA, dB, wv, q_, o_, c_ in two: rays += [v(a+dA*t, b+o_+dB*t+wv*math.sin(math.pi*t*1.3)) for t in T_]; meta.append((q_, c_))
    P, N = F.hits(rays); out_ = []
    for i, (q, c) in enumerate(meta): out_.append(spl(f"{n}{i}", [(*(P[5*i+j]+N[5*i+j]*(q*o+(up if j == 4 else 0))), max(tip, q*f)) for j, (f, o) in enumerate(zip((.64, .98, .96, .62, .20), (-1.0, -.62, -.46, -.20, .02)))], c, blend))
    return out_
def digits(n, f, yaw, spec, r, c, hc, h=.034, claw=.45, sg=1):
    """Spread fingers from the middle of a hand on the ground: (angle, length) each, arched, with small claws. -> (skin, horn)"""
    k, o = [], []; f = V(*f); a0 = math.radians(yaw)
    for i, (a, l) in enumerate(spec):
        t = a0+math.radians(a*sg); d = V(math.sin(t), 0, math.cos(t)); p = lambda u, y: V(f[0], 0, f[2])+d*l*u+V(0, y, 0)
        k.append(spl(f"{n}_finger{i}", [(*p(.10, h), r*1.15), (*p(.48, h*1.15), r*1.02), (*p(.80, r*1.15), r*.98), (*p(1, r*.95), r*.86)], c, r*.5)); o.append(spl(f"{n}_claw{i}", [(*p(.97, r*1.2), r*.60), (*p(1+claw*r*2/l, r*1.05), r*.52), (*p(1+claw*r*4.6/l, .006), r*.22)], hc))
    return k, o


# ================================================================ opossum (1 unit = 50 cm)
def opossum():
    G, G2, G3, GW, W, W2, K, PK, PK2, PD, N, HN = "#aaa49c", "#c3beb5", "#918b84", "#e2ded5", "#f3eee4", "#ddd5c8", "#3b3533", "#eba79e", "#dd9087", "#b56a62", "#2a2020", "#efe3cf"
    core = B.trunk([(.318, .300, .108), (.338, .14, .146), (.352, -.05, .168), (.345, -.24, .160), (.318, -.375, .110)], [(.385, .25, .068), (.428, .09, .078), (.458, -.09, .086), (.440, -.27, .084), (.375, -.40, .064)], G, [(.250, .22, .085), (.235, .04, .105), (.240, -.14, .110), (.255, -.30, .088)], G, .06)
    lg, _, J = legs4(K, ((.060, .385, .190), (.100, .300, .305), (.112, .232, .215), (.106, .108, .262), (.112, 0, .290), (.045, -.040)), ((.070, .380, -.230), (.070, .330, -.370), (.132, .232, -.190), (.108, .120, -.352), (.116, 0, -.300), (-.045, .050)), .036, .037, dict(w=.06, l=.06, h=.04, claw=.01), dict(w=.06, l=.06, h=.04, claw=.01), HN, .028, .030)
    lg = [x for x in lg if not x["name"].endswith("_paw")]; up_ = [{**x, "color": G} for x in lg if x["name"].split("_")[1] in ("blade", "triceps", "point", "thigh", "ham")]; low_ = [x for x in lg if x["name"].split("_")[1] not in ("blade", "point", "triceps", "thigh", "ham")]
    hands, claws = [], []
    for n in ("fl", "fr", "hl", "hr"):
        f = V(J[n]["foot"]); sg = 1 if f[0] > 0 else -1; fz = f+V(0, 0, .012); w = J[n]["wri" if n[0] == "f" else "hock"]
        k = [spl("palm", [(*(V(w)*.42+f*.58+V(0, -.004, 0)), .0225), (*(fz+V(0, .027, -.022)), .028), (*(fz+V(0, .026, .016)), .031)], PK)]
        a, b = digits("f", fz, sg*10, ((-56, .072), (-26, .096), (2, .104), (30, .094), (60, .070)) if n[0] == "f" else ((-88, .068), (-24, .094), (0, .106), (24, .098), (48, .080)), .0145, PK, HN, .030, sg=sg); hands.append(grp("hand_"+n, [*k, *a], blend=.010)); claws += [{**x, "name": n+x["name"]} for x in b]
    neck = [spl("neck", [(0, .345, .270, .100), (.004, .372, .350, .076)], G, .05)]
    at, ro, ln = (.006, .376, .390), (11, 19, -3), .400; h = B.Head(W)
    h.mass(ball("skull", [0, .055, .20], [.460, .440, .560], W), ball("cheek", [.125, -.055, .26], [.290, .330, .440], W, blend=.07, **m_), ball("brow", [.085, .095, .400], [.170, .120, .240], W, blend=.05, **m_), spl("muzzle", [(0, -.005, .42, .150), (0, -.040, .64, .104), (0, -.062, .82, .072), (0, -.068, .930, .056)], W, .06), spl("jaw", [(0, -.125, .26, .100), (0, -.142, .52, .066), (0, -.132, .760, .044)], W, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.120, .062, .465), 48, 14, .046, .044, .041, 0, "#231613", W2, "#2b2220", (.95, .95), .012, face=.20)
    v = side(1); mth = solid([line("smile", hF, v, [(.900, -.104), (.80, -.112), (.66, -.112), (.50, -.104), (.38, -.068)], .0095, "#5a403c", .016, 10, **m_), line("lip", hF, front, [(-.045, -.106), (0, -.112), (.045, -.106)], .009, "#5a403c", .014, 4)])
    smoke = [B.mark("eye_shade", hF, look((.120, .062, .465), 48, 14), [(-.085, -.020), (-.030, .002), (.040, .006), (.105, .020)], [.006, .034, .036, .010], "#a0988f", .007, **m_)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.112, .088, .085], PK2), ball("bridge", [0, .024, -.036], [.080, .060, .08], PK2, blend=.015), ball("nostril", [.030, .002, .030], [.028, .026, .045], "#7c3f3a", mode="sub", **m_), box("cleft", [0, -.026, .038], [.008, .050, .03], PD, mode="sub")], at=[0, -.052, .975], rotate=[-6, 0, 0])]
    # ears: large thin black bowls on a pink root, a little ragged
    ear = [grp("ear", [ball("shell", [0, .120, 0], [.250, .275, .075], K), ball("root", [0, .010, 0], [.120, .110, .085], K, blend=.03), ball("bowl", [0, .128, .062], [.200, .220, .110], "#5b4a48", mode="sub", blend=.008), spl("fold", [(-.052, .060, .022, .012), (-.060, .130, .024, .013), (-.030, .195, .022, .010)], K, .012)], at=R([sg*.205, .185, .150]), rotate=[-12+2*sg, sg*30, -sg*30], blend=.02) for sg in (1, -1)]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); M = rot(ro)
    # tail: bare, ringed, sinking to the ground and curled up at its end
    tp = [(0, .345, -.400, .060), (.006, .290, -.515, .045), (.022, .190, -.640, .037), (.060, .100, -.765, .031), (.140, .046, -.870, .027), (.255, .034, -.905, .024), (.345, .032, -.835, .0215), (.345, .032, -.735, .019), (.262, .034, -.695, .017), (.205, .038, -.750, .015), (.225, .040, -.805, .012)]
    tail = [spl("tail", tp, PK)]; tb = Path_(tp); rg = []
    for k_, u in enumerate(np.linspace(.13, .84, 16)):
        q = tb(u); d = tb.dir(u); a = unit(np.cross(d, V(.2, 1, .1))); b = np.cross(d, a); rg.append(spl(f"ring{k_}", [(*(q[:3]+(a*math.cos(t)+b*math.sin(t))*(q[3]+.0080)), .0102) for t in np.linspace(0, 2*math.pi, 8)], PK2))
    body = [*core, *neck, *up_]; F = B.Hide(body); ax = wrap([(0, .345, .40), (0, .345, .20), (0, .345, 0), (0, .340, -.20), (0, .330, -.42)]); fl = lambda l, s_: (lambda a, b: (l, (1 if b > 0 else -1)*s_*min(1, abs(b)/40)))
    tn = lambda a, b, i: (G, G2, G3, G, GW)[(i*7+int(abs(b))) % 5] if abs(b) < 95 else (G2, GW, G)[i % 3]
    wool = pelt("lock", F, ax, strewn([(t, As) for t, As in ((.10, (18, 62, 104)), (.24, (0, 42, 84, 124)), (.38, (20, 64, 106)), (.52, (0, 42, 84, 126)), (.66, (20, 64, 106)), (.80, (0, 42, 84, 122)))], 5, .022, 6), fl(.265, 14), .034, tn, 3, up=.008)
    # long hair hanging at the lower edge of the flank, and round the root of the tail
    low = []; g = np.random.default_rng(7)
    for sg in (1, -1):
        zs = [z+g.uniform(-.012, .012) for z in np.linspace(.20, -.33, 8)]; P, N_ = F.hits([side(sg)(z, .245) for z in zs])
        for k_, (p, nn) in enumerate(zip(P, N_)): l = g.uniform(.75, 1.2); q = lambda o_, dn, bk, r_: (*(p+V(sg*o_, -dn*l, -bk*l)), r_); low.append(spl(f"hang{sg}{k_}", [q(-.030, -.030, 0, .030), q(-.010, .020, .016, .034), q(-.014, .058, .036, .024), q(-.020, .092, .056, .0105)], (G2, G, GW)[k_ % 3], .016))
    rumpv = [(.02, a) for a in range(0, 360, 60)]; tl = B.shag("rump", B.Hide([*body, spl("t", tp[:4], G, .02)]), along_(tp[:4]), [(.05+.06*(k_ % 2), a) for k_, (_, a) in enumerate(rumpv)], lambda a, b: (.34, 6), .030, [G2, G, G3], .15, .010, (.0, 4), 5, (.85, 1.2), .012)
    # white ruff: pointed locks that run from the cheeks back over the neck
    uf = inside(at, ro, ln, V) if False else None; BF = B.Hide([*body, *sk]); ruff = []
    for sg in (1, -1): u = inside(at, ro, ln, side(sg)); ruff += [B.lay(f"ruff{sg}{k_}", BF, u, [(z, y), (z-.08*l, y+dy*.3), (z-.17*l, y+dy*.7), (z-.27*l, y+dy)], [.034, .046, .036, .0105], [-.030, -.026, -.014, .006], (W, W2)[k_ % 2], .010) for k_, (z, y, dy, l) in enumerate(((.20, .10, .03, 1.0), (.22, .01, -.02, 1.15), (.20, -.08, -.06, 1.0), (.26, -.15, -.10, .95), (.30, .06, .0, .8), (.32, -.05, -.05, .85)))]
    fd = [B.groove(f"haunch{sg}", F, side(sg), [(-.085, .370), (-.075, .310), (-.105, .250)], [.010, .016, .010], G3, .010, blend=.026) for sg in (1, -1)]
    Ls = [("Meat", inflate(core[:1], -.035, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*body, *fd, *wool, *low, *tl])], .92), ("Fur_black", [grp("legs", low_), H("Ears", ear)], .85), ("Fur_white", [grp("face", [*sk, H("Cuts", mth, mode="sub")]), H("Lids", [*ec, *smoke]), *ruff], .85), ("Skin_pink", [*hands, grp("tail", [*tail, *[{**x, "mode": "sub", "blend": .003} for x in rg]]), H("Nose", nose)], .5), ("Horn_claws", [fine("claws", claws, 4)], .45), ("Eyes", [H("Eyes", ey)], .08)]
    out("opossum", "c02", "Opossum on the walk, its back arched and shaggy, the long white wedge of a face low and a little turned, the bare tail sinking to the ground and curled up at the end. Drawn at twice life size inside a shrunk group. Mass: deep trunk highest over the hips, thin black legs with true joints, a cone of a head. Added: loose overlapping locks of unlike length and tone, long hair at the lower edge of the flanks, a white ruff from the cheeks, large thin black ears, pink hands with five spread fingers and a hind thumb, pink nose. Cut: rings of the tail, ear bowls, mouth, nostrils, lids. Mirror: face; coat and stride are not.",
        "opossum", ["possum"], ["forest"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_black": FUR(), "Fur_white": FUR(), "Skin_pink": "skin", "Horn_claws": "horn", "Eyes": "obsidian"}, .5, ("Skin_pink", "Horn_claws"))
    head_spot(AN+"opossum", "c02", V(at)+M@(V(0, .205, .26)*ln), .45*ln, .5, facing(ro))


# ================================================================ sloth (1 unit = 47 cm)
def sloth():
    C, C2, C3, CD, W, W2, K, N, HN, WD, WD2, WD3, LF, LF2 = "#a8947a", "#bcaa90", "#927e65", "#7b6852", "#eedfc0", "#dcc9a5", "#5d4939", "#2c2320", "#e6d6b4", "#8a6a48", "#6e5238", "#c9a572", "#6f9a45", "#5c8539"
    # the stand: a slice of a log, a gnarled stem on it, and one long branch
    BY = 1.52; bp = [(-.90, 1.44, -.02, .098), (-.62, BY+.005, 0, .074), (-.25, BY-.010, .004, .066), (.15, BY+.004, -.004, .061), (.52, BY-.004, .002, .056), (.86, BY+.030, .010, .047), (1.00, BY+.062, .014, .040)]; bx = lambda x: float(np.interp(x, [q[0] for q in bp], [q[1] for q in bp]))
    stem = [spl("stem", [(-.80, .04, -.05, .170), (-.850, .25, -.045, .125), (-.900, .60, -.030, .108), (-.870, .95, -.045, .102), (-.910, 1.25, -.030, .104), (-.930, 1.50, -.020, .096), (-.960, 1.70, -.015, .078)], WD), spl("branch", bp, WD, .06), *[spl(f"root{i}", [(-.80, .20, -.05, .085), (-.80+dx*.45, .115, -.05+dz*.45, .062), (-.80+dx, .080, -.05+dz, .030)], WD, .05) for i, (dx, dz) in enumerate(((.33, .10), (.13, .28), (-.09, .15), (-.08, -.16), (.24, -.22)))], spl("stub", [(-.88, .92, -.03, .060), (-1.01, 1.02, .05, .044), (-1.06, 1.09, .09, .036)], WD, .03), spl("twig", [(.80, BY+.020, .01, .034), (.88, BY+.115, .055, .024), (.93, BY+.205, .085, .013)], WD, .02)]
    SF = B.Hide(stem); st = along_([q[:3] for q in stem[0]["points"]], up=(0, 0, 1)); bv = along_([q[:3] for q in bp], up=(0, 0, 1))
    bark = [B.groove(f"bark{i}", SF, st, [(t, a), (t+l*.35, a+5), (t+l*.7, a-4), (t+l, a+3)], [.010, .015, .014, .010], WD2, .012, blend=.010) for i, (t, a, l) in enumerate(((.10, 10, .24), (.22, 55, .26), (.16, -48, .28), (.42, 20, .24), (.50, -28, .26), (.52, 78, .25), (.14, 110, .30), (.46, 140, .28), (.18, 190, .30), (.50, 215, .26), (.30, 260, .30), (.70, 40, .20), (.72, -10, .18)))]
    bark += [B.groove(f"grain{i}", SF, bv, [(t, a), (t+.06, a+6), (t+.13, a)], [.0102, .013, .0102], WD2, .009, blend=.008) for i, (t, a) in enumerate(((.26, 20), (.40, -30), (.52, 24), (.60, -10), (.80, 14), (.34, 190), (.55, 170), (.72, 200)))]
    slab = [S("cylinder", "slab", [-.14, .055, 0], [1.74, .110, 1.02], WD2, round=.12), S("cylinder", "face", [-.14, .062, 0], [1.60, .112, .88], WD3, round=.10), *[grp(f"year{i}", [S("cylinder", "o", [0, 0, 0], [a, .03, b], "#a98452"), S("cylinder", "i", [0, 0, 0], [a-.030, .06, b-.030], "#a98452", mode="sub")], at=[-.14+.03*i, .124, .012*i]) for i, (a, b) in enumerate(((1.34, .72), (1.02, .54), (.68, .35)))]]
    # the body hangs like a hammock, belly up; from the hips on the left to the neck on the right
    cp = [(-.42, .950, .0, .150), (-.27, .865, .0, .205), (-.04, .800, .0, .232), (.18, .820, .0, .215), (.36, .895, .010, .175), (.47, .955, .030, .140)]
    core = [spl("trunk", cp, C), ball("belly", [-.06, .880, 0], [.60, .300, .420], C, blend=.08)]; neck = [spl("neck", [(.42, .930, .02, .150), (.53, .985, .060, .135), (.60, 1.005, .090, .130)], C, .06)]
    limbs, claws, paths = [], [], []
    for n, sg, a, b, w, r0 in (("armL", 1, (.29, .930, .115), (.150, 1.170, .245), (.330, 1.440, .115), 1), ("armR", -1, (.33, .930, -.115), (.585, 1.180, -.215), (.500, 1.440, -.115), 1), ("legL", 1, (-.36, .960, .105), (-.590, 1.165, .225), (-.420, 1.440, .118), .98), ("legR", -1, (-.34, .960, -.105), (-.150, 1.190, -.215), (-.230, 1.440, -.115), .98)):
        a, b, w = V(*a), V(*b), V(*w); by = bx(w[0]); w[1] = by-.080; m = b+(a+w-2*b)*.10; pts = [(*a, .118*r0), (*(a*.45+m*.55), .100*r0), (*m, .092*r0), (*(m*.45+w*.55), .080*r0), (*w, .066), (w[0], by-.012, sg*.108, .052)]
        limbs.append(spl(n, pts, C, .05)); paths.append((n, sg, pts[::-1])); br = .066
        # three long hooks over the branch
        for i, dx in enumerate((-.044, 0, .044)):
            x = w[0]+dx; R_ = br+.0165; claws.append(spl(f"{n}_claw{i}", [(x*.5+w[0]*.5, by-.020, sg*(R_+.030), .024), (x, by+R_*.62, sg*R_*.90, .0225), (x, by+R_*1.10, sg*R_*.05, .0195), (x, by+R_*.66, -sg*R_*.88, .0160), (x, by-R_*.22, -sg*R_*1.10, .0110)], HN)); limbs.append(ball(f"{n}_toe{i}", R([x, by-.020, sg*(R_+.032)]), [.056, .085, .070], C3, blend=.018))
    # head: round, turned out to the front, upright, a pale mask with dark stripes that droop from the eyes
    at, ro, ln = (.635, 1.010, -.010), (3, 12, -7), .400; h = B.Head(C)
    h.mass(ball("skull", [0, .040, .28], [.820, .760, .700], C), ball("face", [0, -.030, .46], [.620, .560, .420], C, blend=.10), ball("cheek", [.190, -.130, .420], [.330, .330, .380], C, blend=.08, **m_), spl("muzzle", [(0, -.070, .52, .180), (0, -.085, .640, .150), (0, -.085, .715, .115)], C, .07))
    mass = list(h.coat); hF = B.Hide(mass); E_ = (.165, .055, .560); ec, ey = eye_pair(hF, E_, 26, 6, .050, .047, .040, 0, "#2b1a13", K, "#241a16", (.95, .95), .016, face=.16); Pe = eye_at(hF, E_, 26, 6)[0]
    mask = [patches("mask", mass, [ball("m", [0, .010, .72], [.640, .500, .60], W), ball("low", [0, -.190, .70], [.520, .300, .50], W), ball("brow", [.120, .175, .66], [.260, .170, .34], W, **m_)], W, .012, blend=.03)]; MF = B.Hide(bigger(mass, .012))
    fv = front; stripes = [B.mark("stripe", MF, look((.165, .02, .45), 32, 0), [(-.080, .055), (-.005, .042), (.080, .000), (.165, -.075), (.215, -.150)], [.030, .066, .064, .052, .014], K, .012, **m_)]
    mth = solid([line("smile", MF, fv, [(-.225, -.110), (-.185, -.172), (-.095, -.208), (0, -.214), (.095, -.208), (.185, -.172), (.225, -.110)], .0125, "#4a3328", .020, 13), B.groove("philtrum", MF, fv, [(0, -.12), (0, -.17), (0, -.21)], [.009]*3, "#4a3328", .014)])
    nose = [nose_(.185, .115, .100, N, (0, -.052, .815))]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); body = [*core, *neck, *sk, *limbs]; F = B.Hide(body)
    TF = B.Hide([*core, *neck]); tv = along_([q[:3] for q in cp[::-1]], up=(0, 1, 0)); g = np.random.default_rng(21); hair = []; tone_ = (C, C2, C3, C)
    # hair falls to the ground: on the body from the belly down both sides, hanging free below the back
    rt = strewn([(t, As) for t, As in ((.10, (75, 128)), (.24, (46, 98, 150)), (.38, (72, 124, 176)), (.52, (50, 100, 150)), (.66, (76, 126, 178)), (.80, (50, 100, 150)), (.93, (80, 130)))], 2, .022, 7); P, N_ = TF.hits([tv(t, a) for t, a in rt])
    for k_, (p, nn) in enumerate(zip(P, N_)):
        l = g.uniform(.80, 1.25)*(.185 if nn[1] > -.55 else .140); sw = V(g.uniform(-.030, .030), 0, 0); dn = V(0, -1, 0); t_ = unit(dn-nn*(dn@nn)*(1 if nn[1] > -.2 else .5)); w = .053*g.uniform(.82, 1.15)
        hair.append(spl(f"hang{k_}", [(*(p-nn*w*.85-t_*.02), w*.72), (*(p-nn*w*.45+t_*l*.30+sw*.4), w), (*(p-nn*w*.10+t_*l*.62+dn*l*.06+sw), w*.72), (*(p+t_*l*.92+dn*l*.16-nn*w*.10+sw*1.3), .0110)], tone_[int(g.integers(4))], .024))
    LFs = B.Hide(limbs)
    for n, sg, pts in paths:
        lv = along_([q[:3] for q in pts], up=(1, 0, 0)); q_ = [(t+(.05 if i % 2 else 0)+g.uniform(-.02, .02), a+j*36+g.uniform(-9, 9)) for j, t in enumerate((.17, .36, .56)) for i, a in enumerate((0, 72, 144, 216, 288))]
        hair += B.shag(n+"_hair", LFs, lv, q_, lambda a, b: (.29, 8), .040, [C, C2, C3, C], -.05, .005, (.0, 9), 3+len(hair), (.8, 1.2), .020)
    # hair of the head: combed from the crown to the sides, framing the mask, and a tuft on top
    HF_ = B.Hide(sk); hv = lambda az, y: (V(at)+rot(ro)@(V(0, .04, .26)*ln), rot(ro)@unit(V(math.sin(math.radians(az))*math.cos(math.radians(y)), math.sin(math.radians(y)), math.cos(math.radians(az))*math.cos(math.radians(y)))), 1)
    for sg in (1, -1): hair += [B.lay(f"mane{sg}{i}", HF_, hv, [(sg*a, y), (sg*(a+da*.35), y-dy*.35), (sg*(a+da*.7), y-dy*.72), (sg*(a+da), y-dy)], [.024, .034, .027, .0108], [-.026, -.018, -.010, .010], (C, C2, C3)[i % 3], .012) for i, (a, y, da, dy) in enumerate(((16, 66, 28, 30), (52, 56, 18, 34), (70, 30, 6, 40), (84, 8, -2, 44), (100, 44, 8, 46), (112, 14, 4, 44), (76, -26, -10, 26), (140, 40, 6, 50), (150, 4, 4, 44)))]
    # leaves at the end of the branch
    def leaf(n, p, d, up_, l, w, c): d = unit(d); M = basis(d, up_); return put(n, M, V(*p)+d*l*.5, [ball("blade", [0, 0, 0], [w, l, .034], c), spl("vein", [(0, -l*.46, .014, .0102), (0, 0, .018, .0102), (0, l*.40, .012, .0102)], shade(c, .78), .004, mode="sub")])
    leaves = [leaf("leaf0", (.93, BY+.20, .085), (.25, .55, .5), (0, .3, 1), .20, .095, LF), leaf("leaf1", (.90, BY+.14, .065), (-.55, .55, .35), (0, .4, 1), .17, .085, LF2), leaf("leaf2", (.99, BY+.06, .014), (.9, .15, .35), (0, 1, .4), .19, .090, LF), leaf("leaf3", (.97, BY+.05, .014), (.45, -.6, .4), (0, .2, 1), .17, .080, LF2), leaf("leaf4", (-1.055, 1.08, .085), (-.4, .6, .5), (0, .3, 1), .15, .075, LF)]
    Ls = [("Meat", inflate(core[:1], -.045, "#a8443c"), .6), ("Fur", [grp("coat", [*body, *hair])], .95), ("Fur_face", [H("Face", [grp("mask", [*mask, *stripes, grp("cuts", mth, mode="sub")]), *ec])], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn", claws, .4), ("Eyes", [H("Eyes", ey)], .08), ("Wood", [grp("tree", [*stem, *bark]), grp("base", [*slab[:2], *[{**x, "mode": "sub"} for x in slab[2:]]])], .85), ("Leaf", leaves, .7)]
    out("sloth", "c02", "Sloth hanging below its branch by long hooked claws, belly up like a hammock, the round head turned out to the front and smiling. The branch grows from a gnarled stem on a slice of a log, so that the piece stands by itself. Drawn at twice life size inside a shrunk group. Mass: sagging trunk, four long limbs with elbow and knee turned out, three claws each hooked over the branch. Added: long hair that falls to the ground on body and limbs in overlapping locks of unlike length, pale mask with drooping dark eye stripes, a few leaves. Cut: smile, nostrils, lids, bark furrows, year rings of the slab. Mirror: face only.",
        "sloth", ["tree sloth", "sloths"], ["forest"], Ls, {"Meat": "meat", "Fur": FUR(), "Fur_face": FUR(), "Skin_nose": "skin", "Horn": "horn", "Eyes": "obsidian", "Wood": "wood", "Leaf": "leaf"}, .47, ("Wood",))
    head_spot(AN+"sloth", "c02", V(at)+rot(ro)@(V(0, .235, .30)*ln), .80*ln, .47, facing(ro))


# ================================================================ badger, third version: head of redo56's, another body and coat (1 unit = 73 cm)
def badger():
    G, G2, G3, W, K, N, HN = "#9a958d", "#aaa59d", "#89847d", "#efeae0", "#3a3532", "#1d1918", "#d5c6a8"; SZ = .73; g = np.random.default_rng(9)
    core = B.trunk([(.292, .235, .112), (.296, .10, .130), (.300, -.06, .138), (.302, -.22, .136), (.296, -.350, .108)], None, G)
    hull = [*core, spl("topline", [(.0, .358, .215, .080), (0, .380, .08, .080), (0, .388, -.08, .084), (0, .392, -.24, .088), (0, .345, -.372, .080)], G, .06), spl("broad", [(.055, .282, .215, .092), (.076, .278, .06, .096), (.080, .282, -.09, .098), (.076, .290, -.24, .100), (.050, .290, -.350, .086)], G, .06, **m_)]
    legs, claws, J = legs4(K, ((.078, .365, .130), (.128, .262, .268), (.136, .208, .160), (.122, .098, .215), (.128, 0, .240), (.050, -.045)), ((.080, .365, -.215), (.082, .300, -.350), (.142, .212, -.175), (.118, .112, -.345), (.126, 0, -.290), (-.045, .050)), .050, .050, dict(w=.112, l=.108, h=.054, claw=.060, turn=8), dict(w=.098, l=.114, h=.050, claw=.032, turn=12), HN, .032, .034)
    for x in claws: x["at"][1] += .017
    part_ = lambda x: x["name"].split("_")[1]; up_ = [{**x, "color": G} for x in legs if part_(x) in ("blade", "triceps", "point", "thigh", "ham")]; low_ = [x for x in legs if part_(x) not in ("blade", "triceps", "point", "thigh", "ham")]
    neck = [spl("neck", [(0, .315, .215, .118), (.004, .308, .330, .100)], G, .05)]
    at, ro, ln = (.010, .298, .335), (12, 17, -2), .345; h = B.Head(W)
    h.mass(ball("cranium", [0, .050, .24], [.60, .48, .66], W), ball("cheek", [.180, -.070, .26], [.36, .40, .46], W, blend=.08, **m_), spl("muzzle", [(0, -.030, .44, .172), (0, -.055, .66, .126), (0, -.058, .860, .092)], W, .06), spl("bridge", [(0, .075, .46, .090), (0, .025, .68, .066), (0, .005, .885, .056)], W, .04), ball("flew", [.055, -.095, .770], [.110, .110, .26], W, blend=.03, **m_), spl("jaw", [(0, -.150, .26, .120), (0, -.172, .52, .078), (0, -.160, .770, .054)], W, .03))
    mass = list(h.coat); BF = B.Hide(bigger(mass, .012)); ec, ey = eye_pair(BF, (.150, .070, .53), 42, 8, .052, .042, .036, 6, "#6a4425", K, "#0f0c0b", (.66, .86), .010, face=.36)
    st = [spl("stripe", [(.080, .020, .860, .030), (.108, .050, .700, .066), (.158, .080, .530, .092), (.225, .110, .330, .104), (.275, .120, .130, .115), (.300, .100, -.080, .125)], K, **m_)]
    stripe = [patches("stripes", mass, st, K, .012, blend=0)]
    cut = mouth(B.Hide(mass), [(.50, -.112), (.60, -.132), (.72, -.134), (.82, -.126), (.885, -.112)], [(0, -.118), (.040, -.132), (.090, -.122)], .0095, "#4a3733", .016, (-.03, -.075, -.118))
    nose = [nose_(.150, .110, .105, N, (0, .000, .945))]
    ears = [grp("ear", [ball("shell", [0, .050, 0], [.190, .200, .100], K), ball("cup", [0, .055, .055], [.125, .130, .085], "#5a4a45", mode="sub", blend=.010)], at=[.262, .215, .135], rotate=[-8, 34, -30], blend=.03, **m_)]
    tips = [grp("ear_tip", [spl("rim", [(-.080, .085, .012, .016), (-.045, .135, .012, .024), (0, .152, .010, .027), (.045, .135, .012, .024), (.080, .085, .012, .016)], W)], at=[.262, .215, .135], rotate=[-8, 34, -30], **m_)]
    H = head_group(at, ro, ln)
    body = [*hull, *neck, *up_]; F = B.Hide(body); ax = wrap([(0, .305, .37), (0, .305, .22), (0, .305, .06), (0, .305, -.12), (0, .305, -.38)]); sgn = lambda b: 1 if b > 0 else -1
    tn = lambda a, b, i: (G, G2, G3, G)[(i*5+int(abs(b))) % 4]
    # coat: pointed clumps that lie back and overlap like tiles laid by hand: short on neck and shoulder, long and loose low on the flank
    wool = pelt("short", F, ax, strewn([(t, As) for t, As in ((.07, (16, 50, 84)), (.23, (0, 34, 72, 108)), (.38, (18, 54, 90)))], 5, .022, 6), lambda a, b: (.230, sgn(b)*13), .032, tn, 3, up=.004)
    wool += pelt("long", F, ax, strewn([(t, As) for t, As in ((.50, (0, 36, 74)), (.62, (18, 56, 92)), (.74, (0, 38, 76)), (.85, (20, 58, 94)))], 6, .022, 6), lambda a, b: (.265, sgn(b)*15), .034, tn, 4, up=.007)
    low = []
    for s_ in (1, -1):
        zs = [z+g.uniform(-.014, .014) for z in (.090, .040, -.010, -.060, -.105, -.330)]; P, N_ = F.hits([side(s_)(z, .245+.018*(k_ % 2)) for k_, z in enumerate(zs)])
        for k_, (p, nn) in enumerate(zip(P, N_)):
            l = g.uniform(.75, 1.25)*(1.15 if k_ < 5 else .8); q = lambda o_, dn, bk, r_: (*(p+V(s_*o_, -dn*l, -bk*l)), r_)
            low.append(spl(f"flank{s_}{k_}", [q(-.028, -.030, 0, .036), q(-.012, .012, .026, .040), q(-.016, .050, .062, .028), q(-.028, .082, .098, .0110)], (G3, G, G2)[k_ % 3], .020))
    # tail: a bush of overlapping locks with a white end
    tp = [(0, .335, -.400, .052), (.006, .312, -.460, .058), (.018, .272, -.525, .056), (.032, .226, -.580, .044), (.042, .192, -.615, .020)]; tail = [spl("tail", tp, G, .04)]; TF = B.Hide(tail); tv = along_([q[:3] for q in tp]); bush, tipd = [], []
    for j, (t, l) in enumerate(((.10, .30), (.28, .30), (.46, .26))):
        for i in range(6): a = 60*(i+(j % 2)*.5)+g.uniform(-10, 10); q = l*(1, .82, 1.15)[(i+j) % 3]; (bush if j < 3 else tipd).append(strand(f"bush{j}{i}", TF, tv, [(t, a), (t+q*.35, a+6), (t+q*.7, a+2), (min(.985, t+q), a-7)], .030*g.uniform(.85, 1.15), (G, G2, G3)[(i+j) % 3] if j < 3 else W, .50, .12, .30))
    tipd.append(spl("tail_end", [(.024, .244, -.550, .034), (.034, .212, -.594, .058), (.041, .188, -.626, .040), (.047, .166, -.660, .0120)], W))
    white = [H("Face", [grp("face", [*mass, *cut])]), H("Ear_tips", tips)]
    under = [ball("chest", [0, .245, .285], [.210, .190, .170], K, blend=.04), spl("belly", [(0, .238, .24, .085), (0, .222, .08, .088), (0, .222, -.14, .088), (0, .238, -.30, .080)], K, .04)]
    Ls = [("Meat", inflate(core, -.030, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*body, *tail, *wool, *low, *bush])], .9), ("Fur_black", [grp("legs", [*under, *low_]), H("Stripes", [*stripe, *ec, *ears])], .85), ("Fur_white", [*white, *tipd], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Eyes", [H("Eyes", ey)], .10)]
    out("badger", "c03", "Badger on the move, stocky, its legs clear under the body, the long wedge of a head low and a little turned. Mass: a deep barrel with heavy shoulders and hindquarters, strong black legs with true elbow, wrist, stifle and hock, the front feet broad with long pale digging claws. Added: coat of pointed clumps of unlike length that lie back and overlap, short on the neck, long and loose low on the flank; a bushy tail with a white end; white face with a black band through each eye to the ear, small round white-tipped ears, black chest and belly. Cut: lids, lips, nostrils, ears. Mirror: face; hair and stride are not.",
        "badger", ["brock", "badgers"], ["forest"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_black": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Eyes": "obsidian"}, SZ, ("Fur_white", "Fur_black", "Fur_grey", "Horn_claws"))
    head_spot(AN+"badger", "c03", V(at)+rot(ro)@(V(0, .200, .30)*ln), .58*ln, SZ, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("rattlesnake", "iguana", "tortoise", "caterpillar", "mole", "groundhog", "opossum", "sloth", "badger")}
if __name__ == "__main__":
    for n in [a for a in sys.argv[1:]] or FUN: FUN[n]()
