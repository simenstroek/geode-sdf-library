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
from redo49 import out, strand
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
    rings = [spl(f"ring{k}", [(*p_(q)[:3], p_(q)[3]+.012) for q in (x-.0055, x, x+.0055)], N) for k, x in enumerate((.010, .034, .058, .082))]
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
    h.mass(ball("skull", [0, .035, .30], [.60, .34, .66], T_), ball("venom", [.215, -.045, .185], [.38, .33, .50], T_, blend=.07, **m_), spl("snout", [(0, .015, .48, .165), (0, -.005, .70, .140), (0, -.010, .850, .122)], T_, .07), ball("lip", [.085, -.050, .74], [.17, .19, .36], T_, blend=.05, **m_), ball("brow", [.165, .120, .50], [.13, .085, .34], T_, blend=.030, rotate=[4, 14, 0], **m_), spl("jaw", [(0, -.115, .20, .115), (0, -.125, .50, .105), (0, -.110, .800, .080)], T_, .03), ball("jaw_side", [.17, -.125, .20], [.28, .19, .50], T_, blend=.05, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.185, .050, .535), 66, 6, .066, .054, .050, -4, "#d99a35", T2, N, (.30, .92), .014, face=.36)
    # dark band through the eye to the corner of the jaw, a pale line on each side
    BF = B.Hide(mass); v = side(1); bandp = [(.62, -.005), (.50, .018), (.36, -.012), (.20, -.055), (.03, -.075)]
    mk = [*[B.mark(f"pale{s}", BF, v, [(z, y+s*.066) for z, y in bandp], [.020, .026, .028, .028, .012], PE, .009, **m_) for s in (1, -1)], B.mark("cheek_band", BF, v, bandp, [.026, .044, .050, .046, .022], D1, .012, **m_)]
    crown = [B.mark("crown", BF, over, [(.105, .43), (.135, .28), (.150, .10)], [.010, .040, .034], D1, .010, **m_), B.mark("snout_bar", BF, over, [(-.10, .62), (0, .635), (.10, .62)], [.010, .024, .010], D2, .008)]
    chin = [patches("chin", mass, [ball("c", [0, -.205, .45], [.90, .22, 1.30], C)], C, .008)]; mF = B.Hide(bigger(mass, .010))
    lips = solid([line("smile", mF, side(), [(.94, -.082), (.80, -.100), (.60, -.108), (.40, -.098), (.20, -.060)], .011, N, .018, 9, **m_), line("lip", mF, front, [(-.12, -.080), (0, -.074), (.12, -.080)], .010, N, .018, 5)])
    P1 = hF.hits([side()(.815, .022), side()(.735, -.012)])[0]; holes = [ball("nostril", R(P1[0]), [.045, .030, .040], N, **m_), ball("pit", R(P1[1]), [.050, .036, .044], N, **m_)]
    scale = solid([line("brow_line", hF, over, [(.060, .70), (.085, .55), (.080, .36)], .009, T2, .010, 6, **m_), line("mid_line", hF, over, [(0, .84), (0, .74), (0, .66)], .009, T2, .010, 4)])
    tongue = [spl("tongue", [(0, -.088, .86, .022), (0, -.088, 1.03, .020), (0, -.112, 1.16, .019)], TG), *[spl(f"fork{e}", [(0, -.110, 1.15, .017), (e*.035, -.118, 1.23, .015), (e*.085, -.095, 1.31, .012)], TG) for e in (1, -1)]]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .08
    Ls = [("Meat", [spl("flesh", [(*p[:3], max(.02, p[3]*.62)) for p in P[4:]], "#c98a86")], .6), ("Skin_tan", [grp("skin", [*body, *sk, H("Cuts", [*lips, *holes, *scale], mode="sub"), H("Head", ec, blend=.004), *blot, *rings])], .55), ("Skin_brown", [*dia, H("Marks", [grp("m", [*mk, *crown, *[ball(f"room{s}", R(eye_at(hF, (.185, .050, .535), 66, 6)[0]*V(s, 1, 1)), [.15, .118, .128], T_, mode="sub") for s in (1, -1)]])])], .55), ("Skin_belly", [grp("belly", [*belly, grp("plates", gr, mode="sub", blend=.006)]), H("Chin", [*chin, grp("lips", lips, mode="sub")])], .55), ("Skin_tongue", [H("Tongue", tongue)], .4), ("Horn", rattle, .45), ("Eyes", [H("Eyes", ey)], .10)]
    out("rattlesnake", "c02", "Rattlesnake in a heap of thick coils, the neck raised in an S, the rattle held up out of the middle. Drawn in units of 10 cm inside a shrunk group. Mass: one tapering tube on a computed path, a wide ring on the ground and a second turn that rests on it; the belly is the same path moved down. Added: diamonds along the back in three steps (pale edge, dark, lighter heart), each a piece of the body's own tube cut out by a four-sided prism square to the back, smaller blotches between them on the sides, dark tail rings, a rattle of eight horny beads. Head: broad arrow with venom cheeks and brow ridges, dark band through the eye. Cut: lips, nostrils, heat pits, belly plates, furrow of the rattle.",
        "rattlesnake", ["rattle snake", "rattler"], ["desert"], Ls, {"Meat": "meat", "Skin_tan": FUR("skin"), "Skin_brown": FUR("skin"), "Skin_belly": FUR("skin"), "Skin_tongue": "skin", "Horn": "horn", "Eyes": "obsidian"}, .115, ("Skin_belly",))
    head_spot(AN+"rattlesnake", "c02", V(at)+rot(ro)@(V(0, .170, .34)*ln), .60*ln, .115, facing(ro))


# ================================================================ iguana (1 unit = 28 cm)
def iguana():
    G, G2, G3, GL, BD, Y_, YD, SP, N, HN, PA = "#7fb04c", "#6a9a3f", "#557f34", "#a3c878", "#5b5a38", "#e6b849", "#c9983a", "#d9b072", "#2b2a1c", "#4a4335", "#bfd6b0"; g = np.random.default_rng(3)
    core = [spl("trunk", [(0, .640, .46, .175), (0, .600, .22, .228), (0, .540, -.10, .250), (0, .465, -.42, .226), (0, .400, -.72, .172)], G), spl("back", [(0, .740, .34, .110), (0, .720, .05, .120), (0, .640, -.28, .115), (0, .520, -.62, .095)], G, .08), ball("flank", [.085, .500, -.08], [.330, .360, .86], G, blend=.08, rotate=[14, 0, 0], **m_), spl("keel", [(0, .505, .42, .120), (0, .425, .12, .140), (0, .365, -.20, .130), (0, .350, -.50, .105)], G, .07)]
    neck = [spl("neck", [(0, .680, .44, .170), (.005, .800, .62, .158), (.012, .900, .76, .148)], G, .07), spl("nape", [(0, .800, .40, .085), (.005, .925, .56, .082), (.012, 1.010, .72, .080)], G, .07)]
    tp = [(0, .405, -.70, .165), (.015, .310, -1.05, .134), (.085, .215, -1.42, .110), (.270, .150, -1.78, .090), (.570, .108, -2.05, .072), (.930, .082, -2.12, .057), (1.260, .064, -1.94, .044), (1.480, .050, -1.60, .032), (1.560, .038, -1.20, .021), (1.520, .030, -.86, .0115)]
    tail = [spl("tail", tp, G, .06)]; tb = Path_(tp)
    legs, claws = [], []
    def leg_(n, pts, foot, yaw, toes, r, c, mus):
        legs.append(spl(n, pts, c, .05)); a, b, w, d_ = mus; legs.append(B.muscle(n+"_mus", a, b, w, d_, c, .05, out=(0, 1, 0), long=1.2)); a0 = math.radians(yaw); f = V(*foot); wr = V(*pts[-1][:3])
        legs.append(spl(n+"_palm", [(*wr, pts[-1][3]), (*((wr+f)/2+V(0, .008, 0)), pts[-1][3]*.95), (*f, r*1.65)], c, .025))
        for i, (a, l, bend) in enumerate(toes):
            t = a0+math.radians(a); d = V(math.sin(t), 0, math.cos(t)); q_ = V(d[2], 0, -d[0]); p = lambda u, y: f+d*l*u+q_*bend*l*u*u+V(0, y-f[1], 0)
            legs.append(spl(f"{n}_toe{i}", [(*p(.04, .036), r*1.10), (*p(.36, .046), r), (*p(.66, .030), r*.98), (*p(1, .022), r*.74)], c, .010)); claws.append(spl(f"{n}_claw{i}", [(*p(.96, .026), r*.62), (*p(1+.030/l, .032), r*.52), (*p(1+.075/l, .010), .0102)], HN))
    for sg, dz in ((1, .10), (-1, -.09)):
        leg_(f"arm{sg}", [(sg*.120, .640, .36, .115), (sg*.300, .585, .285+dz*.3, .100), (sg*.420, .490, .270+dz*.6, .082), (sg*.445, .300, .345+dz*.9, .066), (sg*.450, .125, .420+dz, .046)], (sg*.462, .046, .480+dz), sg*20,
             ((sg*-58, .150, 0), (sg*-28, .215, -sg*.1), (0, .245, 0), (sg*26, .225, sg*.1), (sg*56, .150, sg*.1)), .0235, G, ((sg*.150, .650, .34), (sg*.400, .510, .270+dz*.6), .20, .24))
        leg_(f"leg{sg}", [(sg*.100, .430, -.60, .130), (sg*.290, .430, -.500-dz*.4, .122), (sg*.450, .370, -.420-dz*.8, .092), (sg*.470, .215, -.560-dz, .068), (sg*.460, .090, -.665-dz, .046)], (sg*.478, .044, -.590-dz), sg*26,
             ((sg*-46, .140, 0), (sg*-22, .225, -sg*.05), (sg*2, .305, 0), (sg*24, .345, sg*.12), (sg*62, .190, sg*.1)), .0240, G, ((sg*.120, .450, -.61), (sg*.430, .390, -.430-dz*.8), .23, .29))
    # head: high and blunt, heavy jaw, the big round scale below the ear
    at, ro, ln = (.014, .985, .715), (4, 14, 0), .435; h = B.Head(G)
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
    flap = grp("flap", [ball("sheet", [0, 0, 0], [.066, .500, .380], Y_, rotate=[-24, 0, 0]), ball("low", [0, -.120, .045], [.058, .270, .250], Y_, blend=.05, rotate=[-20, 0, 0]), *[spl(f"crease{i}", [(s*.044, .10-.01*i, .02+.05*i, .014), (s*.046, -.05, .015+.045*i, .015), (s*.034, -.17, .035+.030*i, .013)], YD, mode="sub", blend=.012) for i in range(-1, 3) for s in (1, -1)]], at=[.018, .735, .815], rotate=[0, 10, 0])
    teeth = [spl(f"flap_tooth{i}", [(*a, .022), (*(V(a)+V(.004, -.012, .040)), .014), (*(V(a)+V(.008, -.040, .068)), .0102)], G2) for i, a in enumerate(((.052, .800, .985), (.050, .735, .985), (.046, .670, .972), (.040, .605, .945), (.034, .548, .902)))]
    body = [*core, *neck, *legs]; coat = [*body, *tail, *sk]; F = B.Hide(coat)
    # crest from the nape to the middle of the tail: long soft spikes, highest on the neck, each leaning back
    line_ = [yw((0, .30, .22)), yw((0, .28, .02)), V(.008, 1.055, .66), V(.003, .980, .52), V(0, .870, .36), V(0, .845, .15), V(0, .800, -.08), V(0, .720, -.34), V(0, .600, -.62), V(.006, .480, -.92), V(.040, .350, -1.28), V(.150, .260, -1.60), V(.390, .195, -1.92)]
    lp = Path_([(*p, .02) for p in line_]); crest = []; rays = []; info = []; u = .035
    while u < .985:
        l = float(np.interp(u, (0, .06, .16, .30, .55, .75, 1), (.080, .150, .200, .165, .120, .075, .034)))*(1, .90, 1.06)[len(info) % 3]; info.append((u, l)); p = lp(u)[:3]; rays.append((p+V(0, 1.2, 0), V(0, -1., 0))); u += (.052+l*.17)/lp.L
    Pp, Np = F.hits(rays)
    for i, ((u, l), p) in enumerate(zip(info, Pp)):
        k = lp.dir(u); up = unit(V(0, 1, 0)-k*k[1]); w = .030*(.55+l*3.0)+.004; s = (-1)**i*.006; q = lambda a, b: p+up*a*l+k*b*l+V(s*a, 0, 0)
        crest.append(spl(f"spike{i}", [(*q(-.12, -.10), w), (*q(.35, .02), w*.86), (*q(.75, .26), w*.52), (*q(1.0, .52), .0105)], (SP, "#cfa164")[i % 2]))
    bands = []
    for i, (u, w) in enumerate(((.060, .016), (.135, .017), (.215, .019), (.300, .021), (.390, .022), (.482, .022), (.575, .023), (.668, .023), (.760, .022), (.850, .021), (.940, .020))):
        bands.append(spl(f"band{i}", [(*tb(q)[:3], tb(q)[3]+.008) for q in (u-w, u, u+w)], BD))
    # soft darker bars on the flank, folds of loose skin at neck, armpit and groin
    bars = [B.mark(f"bar{sg}{i}", F, side(sg), [(z+.02, y0), (z, (y0+y1)/2), (z-.05, y1)], [w*.4, w, .012], G2, .007) for sg in (1, -1) for i, (z, y0, y1, w) in enumerate(((.17, .74, .52, .036), (.02, .72, .47, .040), (-.14, .69, .43, .040), (-.30, .62, .40, .036)))]
    fd = [line(f"fold{sg}{i}", F, side(sg), pts, w, G3, w*.8, 8, blend=w*1.2) for sg in (1, -1) for i, (pts, w) in enumerate((([(.545, .900), (.500, .790), (.520, .680), (.580, .600)], .017), ([(.640, .930), (.610, .830), (.640, .740)], .013), ([(.215, .50), (.14, .42), (.03, .40)], .014), ([(-.33, .52), (-.40, .44), (-.38, .37)], .014)))]
    pale = patches("belly", core, [spl("w", [(0, .37, .52, .150), (0, .27, .12, .185), (0, .21, -.22, .180), (0, .22, -.60, .150)], GL)], GL, .008, blend=0)
    Ls = [("Meat", inflate(core[:1], -.045, "#a8443c"), .6), ("Skin_green", [grp("skin", [*coat, *fd, H("Cuts", [*mth, *nost], mode="sub"), H("Head", ec, blend=.004), *bars, *bands, pale]), *teeth], .6), ("Skin_pale", [H("Scales", [grp("s", [*disc, *lips, grp("mouth", mth, mode="sub")])])], .5), ("Skin_flap", [flap], .55), ("Horn_crest", crest, .55), ("Horn_claws", claws, .5), ("Eyes", [H("Eyes", ey)], .10)]
    out("iguana", "c02", "Green iguana up on its front legs, head high and a little turned, the long tail sweeping round to one side. Drawn in units of 28 cm. Mass: deep narrow trunk that sinks to the hips, high blunt head with heavy jowls, legs splayed with elbow and knee out, long thin toes of unlike length. Added: crest of soft spikes from nape to mid tail, longest on the neck, yellow throat flap with creases and a toothed edge, big round scale below the ear, rows of lip scales, dark rings on the tail, soft bars on the flank. Cut: mouth, nostrils, lids, folds of loose skin. Mirror: head; legs and tail are not symmetric.",
        "iguana", ["lizard", "green iguana"], ["forest"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_pale": "skin", "Skin_flap": "skin", "Horn_crest": "horn", "Horn_claws": "horn", "Eyes": "obsidian"}, .28, ("Skin_green", "Horn_claws"))
    head_spot(AN+"iguana", "c02", V(at)+M@(V(0, .235, .30)*ln), .44*ln, .28, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("rattlesnake", "iguana", "tortoise", "caterpillar", "mole", "groundhog", "opossum", "sloth", "badger")}
if __name__ == "__main__":
    for n in [a for a in sys.argv[1:]] or FUN: FUN[n]()
