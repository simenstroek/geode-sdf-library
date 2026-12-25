"""REDO 49: squirrel, hyena, moose, beaver; whale, stingray, crocodile.
Usage: python tools/designs/redo49.py [name ...]   (writes the candidate; no name: all)"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger, put
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line, locks, fin
from redo37 import gather, inside
from redo46 import relief, head_group, solid, hoofed, swell
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}


def out(d, cand, about, is_, aka, setting, layers, mats, size=1, floor=(), shift=(0, 0)):
    """layers: [(name, shapes, roughness)]; centred, drawn at 1/size of life; the layers in `floor` are cut flat at y 0.
    shift: (x, z) that puts right the middle where large cutters mislead `finish`."""
    layers = [(n, [grp(n, k), box("ground", [0, -3, 0], [16, 6, 16], "#8a8078", mode="sub")] if n in floor else k, r) for n, k, r in layers if k]
    Ls = B.finish([L(n, k, r) for n, k, r in layers])
    for l in Ls: g = l["shapes"][0]; g["at"] = R(V(*g["at"])+V(shift[0], 0, shift[1]))
    Ls = [{**l, "shapes": [grp(l["name"], l["shapes"], size=size)]} for l in Ls] if size != 1 else Ls
    save(AN+d, cand, about, T(is_, aka, mats, setting=setting), Ls)
def along(path, up=(1, 0, 0)):
    """Rays from inside a tube outward: (t 0..1, angle), angle 0 = `up`, 90 = cross(direction, up). For a path in the plane x = 0 with up +x: 90 is the back of a rising tail."""
    c = curve([[*p[:3]] for p in path], 14); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s /= s[-1]; g = lambda t: V(*[np.interp(t, s, c[:, i]) for i in range(3)])
    def f(t, ang):
        t = min(1, max(0, t)); k = unit(g(min(1, t+.03))-g(max(0, t-.03))); u = unit(V(*up)-k*(V(*up)@k)); r = np.cross(k, u); a = math.radians(ang); return g(t), u*math.cos(a)+r*math.sin(a), 1
    return f
def strand(n, F, v, pts, r, c, sink=.6, tip=.5, blend=.4):
    """A broad soft lock: rises out of the coat, its pointed end stands `tip` r off."""
    return B.lay(n, F, v, pts, [r*.62, r, r*.86, r*.24], [-r*1.0, -r*sink, -r*sink*.40, r*tip], c, r*blend)


# ================================================================ squirrel (1 unit = 10 cm)
def squirrel():
    C, C2, C3, W, N, HN, IN = "#cd7640", "#bd6936", "#d68550", "#f3e7d2", "#5a3a30", "#4a3b32", "#e0b394"
    core = [spl("trunk", [(0, .440, -.300, .400), (0, .620, -.230, .470), (0, .930, -.100, .420), (0, 1.220, .030, .325), (0, 1.420, .120, .270)], C), ball("belly", [0, .560, .060], [.74, .80, .62], C, blend=.14), ball("chest", [0, 1.10, .160], [.52, .62, .42], C, blend=.12)]
    neck = [spl("neck", [(0, 1.38, .10, .270), (.01, 1.56, .19, .250), (.02, 1.68, .27, .240)], C, .12)]
    legs, claws, dark = [], [], []
    for sg, dz in ((1, .05), (-1, -.05)):
        legs += [B.muscle(f"haunch{sg}", (sg*.270, .74, -.260+dz*.4), (sg*.440, .330, .170+dz), .42, .86, C, .11, long=1.16), ball(f"knee{sg}", [sg*.400, .420, .230+dz], [.30, .40, .34], C, blend=.10)]
        o = V(sg*.400, 0, .02+dz); a = math.radians(sg*11); d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); ft = [spl("sole", [(*(o+V(0, .085, -.10)), .085), (*(o+d*.24+V(0, .090, 0)), .088), (*(o+d*.46+V(0, .080, 0)), .092)], C2)]
        for i, (x, l) in enumerate(((-.095, .60), (-.050, .69), (0, .72), (.050, .69), (.095, .59))):
            b = o+q*x+d*.44; e = o+q*x*1.55+d*l; ft.append(spl(f"toe{i}", [(*(b+V(0, .078, 0)), .040), (*(b*.45+e*.55+V(0, .092, 0)), .041), (*(e+V(0, .044, 0)), .036)], C2, .022)); u = unit(e-b)
            claws.append(spl(f"claw{sg}{i}", [(*(e+u*.02+V(0, .046, 0)), .022), (*(e+u*.085+V(0, .024, 0)), .0105)], HN))
        dark.append(grp(f"foot{sg}", ft, blend=.05))
    # arms: elbows out and down, hands together before the chest
    for sg, dy in ((1, .012), (-1, -.012)):
        E_, W_ = (sg*.405, .960, .215), (sg*.135, 1.030+dy, .600)
        legs += [B.muscle(f"upper_arm{sg}", (sg*.235, 1.29, .10), E_, .22, .29, C, .07, long=1.22), spl(f"fore_arm{sg}", [(*E_, .122), (sg*.300, .955, .400, .108), (*W_, .070)], C, .06)]
        h = [ball("palm", R(V(W_)+V(-sg*.050, .015, .070)), [.135, .150, .165], C2)]
        for i, (y, z, l) in enumerate(((.080, .02, .13), (.036, .045, .155), (-.012, .045, .15), (-.056, .015, .12))):
            p = V(W_)+V(-sg*.045, .015+y*.75, .100); e = V(sg*.022, W_[1]+.020+y*1.05-.02, W_[2]+.13+z+l*.45); m = (p+e)/2+V(sg*.034, .012, .038); h.append(spl(f"finger{i}", [(*p, .036), (*m, .034), (*e, .027)], C2, .016))
            claws.append(spl(f"nail{sg}{i}", [(*e, .017), (*(e+V(-sg*.012, -.030, .036)), .0102)], HN))
        dark.append(grp(f"hand{sg}", h, blend=.035))
    at, ro, ln = (.030, 1.720, .060), (5, 17, -4), .800; h = B.Head(C)
    h.mass(ball("cranium", [0, .070, .290], [.600, .560, .640], C), ball("cheek", [.150, -.085, .410], [.350, .360, .440], C, blend=.08, **m_), ball("brow", [.120, .135, .480], [.220, .160, .280], C, blend=.07, **m_),
           spl("snout", [(0, .000, .50, .205), (0, -.050, .68, .150), (0, -.078, .820, .098)], C, .07), ball("lip", [.052, -.120, .770], [.130, .125, .190], C, blend=.03, **m_), spl("jaw", [(0, -.180, .40, .120), (0, -.195, .60, .082), (0, -.182, .700, .060)], C, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.180, .085, .480), 62, 6, .088, .080, .074, 4, "#2b1a14", W, "#4a2c20", (.96, .96), .012, face=.14)
    P, N_ = hF.hits([look((.180, .085, .480), 62, 6)(0, 0)]); P = P[0]
    pale = [patches("muzzle", mass, [ball("under", [0, -.265, .50], [.42, .25, .76], W), ball("lip", [.062, -.150, .790], [.190, .165, .270], W, **m_), ball("tip", [0, -.135, .860], [.17, .12, .16], W), ball("cheek", [.150, -.205, .56], [.17, .19, .40], W, **m_)], W, .010, blend=.05), *[patches(f"ring{s}", mass, [ball("ring", R(P*V(s, 1, 1)), [.265, .250, .270], W)], W, .010) for s in (1, -1)]]
    MF = B.Hide(bigger(mass, .010)); deep = [B.groove("smile", MF, side(), [(.850, -.158), (.79, -.176), (.71, -.180), (.62, -.150)], [.012, .013, .013, .011], N, .013, **m_), B.groove("lip_front", MF, front, [(0, -.150), (.030, -.162), (.070, -.162)], [.013, .013, .012], N, .013, **m_), B.groove("philtrum", MF, front, [(0, -.07), (0, -.11), (0, -.152)], [.008, .010, .010], N, .016)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.100, .072, .070], N), ball("nostril", [.028, -.004, .024], [.026, .022, .030], "#2e1a16", mode="sub", **m_)], at=[0, -.048, .905])]
    def ear(sg, r_):
        t = [spl(f"tuft{i}", [(x*.5, .24, -.02, .030), (x, .36, -.030, .034), (x*1.6, .47+.03*(i == 1), -.055, .026), (x*2.1, .56+.05*(i == 1), -.090, .011)], C2, .008) for i, x in enumerate((-.032, .004, .036))]
        return grp("ear", [spl("shell", [(0, -.06, 0, .100), (0, .07, 0, .118), (0, .19, -.008, .092), (0, .290, -.014, .042)], C), spl("cup", [(0, .02, .108, .060), (0, .10, .108, .088), (0, .20, .082, .058), (0, .27, .050, .020)], IN, .010, mode="sub"), *t], at=[sg*.195, .285, .190], rotate=r_, blend=.03)
    ears = [ear(1, [-6, 26, -16]), ear(-1, [-12, -30, 14])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .12
    # tail: up behind the back, over at the top and down again, laid with big locks that run to its end
    tp = [(0, .300, -.560, .150), (0, .330, -.830, .225), (0, .640, -1.045, .285), (.01, 1.100, -1.010, .300), (.02, 1.560, -.870, .320), (.03, 2.000, -.850, .335), (.04, 2.260, -1.080, .320), (.05, 2.180, -1.380, .265), (.05, 1.930, -1.500, .150)]
    tail = [spl("tail", tp, C, 0)]; TF = B.Hide(tail); tv = along(tp); hair = []; g = np.random.default_rng(4)
    for j, t in enumerate(np.linspace(.08, .86, 7)):
        rr = float(np.interp(t, (0, .3, .75, .95), (.095, .130, .140, .110)))
        for i in range(7):
            a = 360/7*(i+(j % 2)*.5)+g.uniform(-9, 9); l = .172*(1, .90, 1.10)[(i+j) % 3]; w = g.uniform(5, 12)*(1 if (i+j) % 2 else -1)
            hair.append(strand(f"tail{j}_{i}", TF, tv, [(t, a), (t+l*.34, a+w), (t+l*.68, a+w*.5), (min(.985, t+l), a-w*.7)], rr*g.uniform(.86, 1.12), (C, tone(C, C2, .55))[(i+j) % 2], .62, .40, .22))
    e = V(tp[-1][:3]); hair += [spl(f"end{i}", [(*(e+V(x*.5, .12, .06)), .070), (*(e+V(x, -.02, z*.6)), .080), (*(e+V(x*1.2, -.16, z+.02)), .058), (*(e+V(x*1.1, -.29-.03*i % .07, z*1.2+.06)), .013)], C, .03) for i, (x, z) in enumerate(((.07, .02), (-.075, .03), (0, -.08), (.01, .09)))]
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); tf, fd = [], []
    for sg in (1, -1):
        v = side(sg); j = .03*sg
        fd += [line(f"thigh{sg}", F, v, [(-.420+j, .92), (-.120+j, .930), (.140+j, .780), (.270+j, .600)], .034, C, .028, 9, blend=.05), line(f"arm{sg}", F, v, [(-.055, 1.27), (.010, 1.08), (.095, .90), (.24, .825)], .028, C, .022, 9, blend=.04)]
        tf += soft(f"ruff{sg}", F, v, [(-.08+j, 1.46, -.10, -.21), (.04-j, 1.36, -.09, -.22)], .075, C, .28, .8)+soft(f"flank{sg}", F, v, [(-.40+j, .98, -.10, -.21), (-.44-j, .70, -.11, -.20)], .080, C, .28, .8)
    bk = [(-.13, 1.36, -.01, -.24), (.12, 1.24, .02, -.24), (-.10, 1.02, -.02, -.25), (.15, .88, .02, -.24)]; tf += soft("back", F, back, bk, .080, C, .28, .8)
    bib = [patches("bib", [*core, *neck], [spl("run", [(.015, 1.52, .52, .175), (0, 1.30, .46, .200), (0, .95, .42, .230), (0, .58, .48, .280), (0, .24, .34, .220)], W), *[ball(f"lock{i}", R([sg*x, y, z]), [.10, .27, .30], W, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.185, 1.36, .30, 14), (.215, 1.14, .33, 12), (.265, .78, .36, 18)))]], W, .016, blend=.03)]
    BF = B.Hide([*core, *neck, *bib]); bib += soft("tuft", BF, front, [(-.080, 1.42, -.01, -.27), (.085, 1.38, .01, -.27), (.0, 1.24, .01, -.27), (-.11, .86, .01, -.27), (.10, .80, -.01, -.27), (-.01, .66, .0, -.27)], .080, W, .16, .55)
    Ls = [("Meat", inflate(core, -.075, "#a8443c"), .6), ("Fur_red", [grp("coat", [*coat, *tf, *fd, H("Head", [*ec, *ears], blend=.02), H("Lines", solid(deep), mode="sub")]), grp("limbs", dark), grp("tail", [*tail, *hair])], .85), ("Fur_cream", [grp("cream", bib), H("Face", [grp("pale", [*pale, *deep, *[ball(f"room{s}", R(P*V(s, 1, 1)), [.19, .175, .2], W, mode="sub") for s in (1, -1)]])])], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("squirrel", "c02", "Red squirrel sitting up, its hands held together before the chest, the head a little turned. Drawn in units of 10 cm inside a shrunk group. Mass: pear-shaped body on two big haunches and long flat feet, short arms with the elbows out; round head with a short snout, large dark eyes in pale rings. Tail: an S of a tube, higher than the head, covered in staggered rows of broad overlapping locks. Cut: ear bowls, mouth, nostrils, soft lines of thigh and arm. Added: cream bib with a pointed border, ear tufts, claws. Mirror: face; limbs differ a little.",
        "squirrel", ["chipmunk", "red squirrel"], ["forest"], Ls, {"Meat": "meat", "Fur_red": FUR(), "Fur_cream": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, .1, ("Fur_red", "Fur_cream", "Horn_claws"))
    head_spot(AN+"squirrel", "c02", V(at)+rot(ro)@(V(0, .235, .30)*ln), .56*ln, .1, facing(ro))


# ================================================================ hyena
def hyena():
    C, D, K, M, M2, N, HN, IN = "#cfae7c", "#5b463a", "#4a372d", "#a9713f", "#8f5c33", "#262120", "#3f3630", "#b99a80"; g = np.random.default_rng(8)
    core = B.trunk([(.600, .33, .140), (.585, .18, .165), (.565, .00, .160), (.540, -.18, .145), (.515, -.33, .130), (.500, -.44, .096)], [(.790, .27, .062), (.755, .11, .060), (.700, -.07, .056), (.645, -.26, .056), (.575, -.445, .052)], C, [(.480, .32, .092), (.452, .10, .100), (.440, -.10, .092), (.445, -.28, .070)], C, .055)
    legs, claws, J = gather(C, ((.078, .780, .20), (.116, .600, .365), (.112, .435, .220), (.092, .205, .268), (.094, 0, .300), (.055, -.045)), ((.080, .585, -.29), (.066, .505, -.455), (.118, .365, -.230), (.090, .185, -.455), (.093, 0, -.390), (-.070, .055)), .054, .052, dict(w=.094, l=.128, h=.056, claw=.014), dict(w=.086, l=.116, h=.052, claw=.013), HN, .038, .040)
    neck = [spl("neck", [(0, .670, .29, .165), (0, .770, .44, .134), (.006, .845, .56, .116)], C, .055), spl("throat", [(0, .565, .36, .106), (0, .680, .47, .098), (.006, .780, .575, .088)], C, .05), ball("nape", [0, .840, .38], [.17, .20, .30], C, rotate=[-32, 0, 0], blend=.06)]
    at, ro, ln = (.012, .872, .570), (9, 18, -3), .355; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .26], [.60, .52, .62], C), ball("cheek", [.180, -.070, .30], [.38, .46, .46], C, blend=.08, **m_), ball("brow", [.115, .145, .455], [.23, .15, .24], C, blend=.06, **m_),
           spl("muzzle", [(0, -.020, .44, .190), (0, -.050, .64, .158), (0, -.055, .820, .128)], C, .06), spl("bridge", [(0, .100, .48, .095), (0, .055, .66, .080), (0, .025, .840, .070)], C, .04), ball("flew", [.075, -.110, .730], [.165, .175, .32], C, blend=.03, **m_), spl("jaw", [(0, -.180, .28, .140), (0, -.215, .52, .100), (0, -.205, .725, .072)], C, .03))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.145, .078, .52), 36, 6, .072, .056, .050, 4, "#6b4526", C, "#1f1815", (.80, .90), .010, face=.38)
    dark = [patches("mask", mass, [ball("snout", [0, -.055, .860], [.52, .46, .42], D), ball("bridge", [0, .070, .640], [.20, .20, .42], D), ball("chin", [0, -.270, .62], [.26, .20, .40], D)], D, .010, blend=.05)]
    MF = B.Hide(bigger(mass, .010)); gr = [("lip", side(), [(.50, -.128), (.57, -.158), (.68, -.170), (.80, -.160), (.870, -.140)], [.008, .010, .011, .010, .008], m_), ("philtrum", front, [(0, .02), (0, -.06), (0, -.11), (0, -.158)], [.009]*4, {}), ("lip_front", front, [(0, -.156), (.045, -.176), (.105, -.168)], [.009, .010, .009], m_)]
    lip = [B.groove(n, MF, v, q, w, N, .015, **k) for n, v, q, w, k in gr]; deep = solid([B.groove(n, hF, v, q, [x*1.6 for x in w], N, .024, **k) for n, v, q, w, k in gr])
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.180, .125, .110], N), ball("bridge", [0, .032, -.034], [.130, .075, .10], N, blend=.018), ball("nostril", [.050, .000, .040], [.044, .036, .05], "#0b0908", mode="sub", **m_), box("cleft", [0, -.036, .05], [.009, .07, .03], "#0b0908", mode="sub")], at=[0, .005, .928])]
    ear = lambda sg, r_: grp("ear", [ball("shell", [0, .140, 0], [.330, .420, .115], C), ball("root", [0, -.030, -.01], [.220, .190, .160], C, blend=.04), ball("bowl", [0, .150, .070], [.258, .335, .130], IN, mode="sub", blend=.012), ball("back", [0, .150, -.040], [.300, .385, .066], K), ball("fold", [-sg*.060, .040, .036], [.055, .190, .055], C, blend=.02, rotate=[0, 0, -sg*14])], at=[sg*.235, .285, .185], rotate=r_, blend=.035)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    tp = [(0, .555, -.500, .036), (0, .520, -.560, .034), (.005, .430, -.590, .032), (.010, .345, -.588, .028)]; tail = [spl("tail", tp, C, .03)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); fd += relief(F, v, [([(.130, .720), (.095, .630), (.115, .540)], .018, .009), ([(-.160, .580), (-.130, .490), (-.160, .420)], .016, .009), ([(-.370, .550), (-.375, .460), (-.350, .380)], .014, .008)], C, f"fold{sg}_")
        tf += soft(f"ruff{sg}", F, v, [(.42, .740, -.055, -.095)], .034, C, .20, .7)
    F = B.Hide([*coat, *tf])
    # mane: stiff hair standing up from the crown to the middle of the back, in three staggered files
    sp = wrap([(.012, .90, .63), (.006, .840, .52), (0, .745, .36), (0, .66, .14), (0, .60, -.10)]); MF_ = B.Hide(coat); mane = []; k = 0
    Pm, _ = MF_.hits([sp(t, 0) for t in np.linspace(.03, .97, 9)]); mane.append(spl("crest", [(*(p+V(0, .004, 0)), q) for p, q in zip(Pm, (.022, .034, .040, .042, .042, .040, .036, .030, .018))], M2))
    for f, (a0, n_, sh) in enumerate(((0, 15, 0), (13, 14, .5), (-13, 14, .5))):
        ts = [(.02+(i+sh)*.92/15) for i in range(n_)]; Pm, Nm = MF_.hits([sp(t, a0) for t in ts]); Pn, _ = MF_.hits([sp(min(1, t+.05), a0) for t in ts])
        for i, (t, p, nn, q) in enumerate(zip(ts, Pm, Nm, Pn)):
            l = float(np.interp(t, (0, .2, .55, 1), (.075, .115, .110, .060)))*(1, .86, 1.10)[i % 3]*(.84 if f else 1); d = unit(unit(q-p)*.95+V(0, .75, 0)+nn*.12); r = .021
            mane.append(spl(f"mane{f}_{i}", [(*(p+nn*.004), r), (*(p+nn*.004+d*l*.45), r*.90), (*(p+nn*.004+d*l*.85), r*.62), (*(p+nn*.004+d*l*1.15), .0102)], (M, M2, tone(M, M2, .5))[(i+f) % 3], .012))
    tuft = [spl("tuft", [(.008, .380, -.590, .030), (.012, .300, -.585, .038), (.016, .225, -.570, .026), (.018, .170, -.556, .0102)], K), *[spl(f"tuft{i}", [(.008+x*.4, .400, -.590+z*.4, .018), (.012+x, .315, -.585+z, .022), (.016+x*.8, .235, -.570+z*.9, .0105)], K, .006) for i, (x, z) in enumerate(((.026, 0), (-.026, .004), (0, -.030)))]]
    # spots: dark, round to long, none like the next, thinning out to belly and legs
    done, st = [], []
    def spot(n, v, p, w, l, turn, rise=.0045):
        c3 = F.hits([v(*p)])[0][0]; r = max(w, l)/2
        if any(np.linalg.norm(c3-q) < (r+k_)*.92+.012 for q, k_ in done): return
        done.append((c3, r)); st.append(B.spot(n, F, v, p, (w, l), K, rise, turn))
    for sg in (1, -1):
        v = side(sg); i = 0; top = lambda z: float(np.interp(z, (-.45, -.26, -.07, .11, .27), (.585, .660, .720, .775, .800))); low = lambda z: float(np.interp(z, (-.45, -.25, 0, .2, .4), (.40, .43, .43, .45, .52)))
        for z0 in np.linspace(-.425, .345, 9):
            for u in (.12, .37, .62, .87):
                i += 1; z = z0+g.uniform(-.020, .020)+(.045 if u in (.37, .87) else 0); y = low(z)+(top(z)-low(z))*u+g.uniform(-.012, .012)-.012
                if z > .28 and u < .3: continue
                s = g.uniform(.028, .054)*(1.1 if u > .3 else .8); spot(f"spot{sg}_{i}", v, (z, y), s*g.uniform(.70, .95), s*g.uniform(1.0, 1.35), g.uniform(-35, 35))
        for i, (z, y, s) in enumerate(((.400, .690, .030), (.440, .770, .026), (.350, .560, .030), (.290, .480, .028), (.245, .400, .026), (-.300, .350, .030), (-.245, .400, .026), (-.360, .310, .024))): spot(f"limb{sg}_{i}", v, (z+(.04 if y < .45 and z > 0 else 0)*sg*.6, y), s*.8, s*1.1, 30*(-1)**i)
        q = "l" if sg > 0 else "r"
        for nm, ks, items in (("arm", ("f", "elb", "wri"), ((.40, 80), (.62, 40), (.80, 100), (1.0, 60))), ("leg", ("h", "sti", "hock"), ((.60, 110), (.82, 60)))):
            a, b = (V(J[ks[0]+q][k_]) for k_ in ks[1:]); lw = wrap([a, (a+b)/2, b, b+(b-a)*.25], up=(0, 0, 1))
            for i, (u, an) in enumerate(items): spot(f"{nm}{sg}_{i}", lw, (u*.8, sg*an), .021, .027, 20*(-1)**i, .004)
    for i, (x, y) in enumerate(((-.05, .60), (.045, .62), (.0, .54))): spot(f"chest{i}", front, (x, y), .024, .032, 20*(-1)**i)
    # dark feet: the paws and shins a tone darker, with a pointed border
    socks = []
    for q in J:
        a = V(J[q]["foot"]); w = V(J[q]["wri" if q[0] == "f" else "hock"]); y = .115
        socks.append(patches("sock_"+q, [x for x in legs if x["name"][:2] == q and x["name"].split("_")[1] in ("shank", "paw")], [box("s", R([a[0], y-.10, a[2]+.02]), [.22, .20, .34], D), *[ball(f"lock{i}", R([a[0]+.034*math.sin(t), y+.004, a[2]*.55+w[2]*.45-.015+.034*math.cos(t)]), [.050, .075+.02*(i % 2), .050], D) for i, t in enumerate(np.radians([20, 140, 260]))]], D, .005, blend=.010))
    Ls = [("Meat", inflate(core, -.026, "#a8443c"), .6), ("Fur_tawny", [grp("coat", [*coat, *tail, *tf, *fd, H("Lips", deep, mode="sub"), H("Head", [*ec, ear(1, [-6, 28, -30]), ear(-1, [-10, -20, 32])], blend=.006)])], .85), ("Fur_dark", [grp("dark", [*socks, *tuft, *st]), H("Face", [grp("mask", [*dark, *lip])])], .85), ("Hair_mane", mane, .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("hyena", "c02", "Spotted hyena standing in stride, the shoulders high and the back sloping to low hips, thick neck, the head forward and a little turned. Mass: deep chest and strong long forelegs, lower bent hind legs, true elbow, wrist, stifle and hock; broad skull with a heavy short muzzle and large round ears. Cut: ear bowls, lids, lips, nostrils, soft folds. Added: stiff mane in three staggered files from the crown to the middle of the back, dark spots of unlike size and turn on the coat, dark muzzle, feet and tail tuft. Mirror: face; legs, ears and spots differ left and right.",
        "hyena", ["hyaena", "laughing hyena", "spotted hyena"], ["desert"], Ls, {"Meat": "meat", "Fur_tawny": FUR(), "Fur_dark": FUR(), "Hair_mane": FUR("hair"), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, 1, ("Fur_tawny", "Fur_dark", "Horn_claws"))
    head_spot(AN+"hyena", "c02", V(at)+rot(ro)@(V(0, .215, .28)*ln), .54*ln, 1, facing(ro))


# ================================================================ moose
def palm_antler(k):
    """Left antler in metres, its root at 0: a short beam to the side, a cupped palm with points round its outer edge, a forked brow point. k: 0 or 1, small differences."""
    A1, A2 = "#d6bd97", "#b89b74"; Rr = .78; a = unit(V(.60, .74, -.30)); n = V(-.42, .30, .86); n = unit(n-a*(a@n)); b = np.cross(a, n); b = b if b[0] > 0 else -b; M = np.column_stack([b, a, np.cross(b, a)]); s_ = 1 if M[:, 2]@n > 0 else -1
    O = V(.640, .330, -.070); f = lambda x, y, up=0: O+b*x+a*y+n*(Rr-math.sqrt(Rr*Rr-x*x-y*y)+up)
    c = R(V(0, 0, s_*Rr)); plate = grp("palm", [ball("outer", c, 2*(Rr+.024), A1), ball("inner", c, 2*(Rr-.024), A1, mode="sub"), grp("outline", [S("cylinder", "wide", [.015, .060, 0], [.46, 1.2, .56], A1, axis="z"), S("cylinder", "neck", [-.03, -.190, 0], [.28, 1.2, .42], A1, axis="z", blend=.08)], mode="intersect", blend=.018)], at=R(O), rotate=euler(M), blend=.03)
    sh = [spl("beam", [(.0, -.03, 0, .050), (.110, .010, -.010, .047), (.260, .020, -.005, .047), (.400, .070, .000, .052), (*f(-.03, -.29, -.010), .046), (*f(-.02, -.17, -.022), .024)], A1), plate]
    for i, (th, l) in enumerate(((118, .17), (92, .22), (66, .20), (42, .23), (20, .19), (-4, .21), (-28, .15))):
        t = math.radians(th+(3 if k and i % 2 else 0)); l *= (1, .88 if i % 2 else 1.08)[k]; x, y = .015+.200*math.sin(t), .060+.250*math.cos(t); u = V(math.sin(t+.12), math.cos(t+.12)); q = lambda d, up: f(x, y)+(b*u[0]+a*u[1])*d+n*up
        sh.append(spl(f"point{i}", [(*q(-.045, -.006), .024), (*q(.02, .002), .033), (*q(l*.55, .030), .027), (*q(l, .080), .013)], A1, .022))
    sh += [spl("brow", [(.240, .020, .0, .040), (.290, .025, .110, .037), (.300, .080, .220, .029), (.280, .175, .290, .013)], A1, .03), spl("brow2", [(.295, .035, .130, .032), (.370, .060, .225, .026), (.400, .130, .290-.02*k, .0125)], A1, .025), ball("burr", [.050, -.015, 0], [.075, .140, .140], A2, blend=.012)]
    return sh
def moose():
    C, C2, P_, N, HF, IN, MU = "#8b684f", "#785843", "#b7a084", "#2c211d", "#3f352f", "#b99a80", "#97765d"
    body = B.trunk([(1.370, .50, .235), (1.340, .28, .310), (1.335, .00, .325), (1.370, -.30, .300), (1.420, -.57, .260), (1.420, -.76, .180)], [(1.705, .46, .110), (1.780, .25, .125), (1.690, -.02, .095), (1.640, -.32, .085), (1.620, -.60, .088), (1.520, -.80, .085)], C, [(1.140, .45, .145), (1.080, .14, .155), (1.120, -.20, .135), (1.230, -.52, .100)], None, .09)
    neck = [spl("neck", [(0, 1.500, .42, .265), (0, 1.590, .70, .215), (.012, 1.660, .92, .170)], C, .09), spl("throat", [(0, 1.290, .56, .185), (0, 1.420, .79, .160), (.012, 1.530, .960, .130)], C, .08), spl("mane", [(0, 1.800, .36, .080), (0, 1.810, .60, .080), (.010, 1.800, .82, .080)], C, .08)]
    legs, horn, J = hoofed(C, ((.120, 1.680, .28), (.190, 1.300, .555), (.186, 1.060, .360), (.155, .610, .410), (.148, .205, .420), (.148, 0, .490)), ((.150, 1.580, -.46), (.130, 1.390, -.795), (.205, 1.090, -.360), (.168, .690, -.750), (.156, .215, -.705), (.156, 0, -.620)), .088, .096, dict(r=.074, h=.115, horn=HF, cloven=True, turn=6), dict(r=.070, h=.110, horn=HF, cloven=True, turn=6), (.09, -.08, -.12, .10), .055)
    at, ro, ln = (.020, 1.690, .900), (24, 15, -2), .780; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .15], [.38, .38, .46], C), spl("topline", [(0, .120, .18, .140), (0, .120, .40, .120), (0, .110, .62, .118), (0, .045, .80, .130)], C, .05), spl("middle", [(0, -.030, .18, .150), (0, -.030, .45, .125), (0, -.030, .70, .125)], C, .05), ball("jowl", [.085, -.100, .20], [.16, .32, .36], C, blend=.05, **m_), spl("orbit", [(.125, .140, .16, .046), (.142, .152, .26, .046), (.118, .128, .38, .036)], C, .035, **m_),
           ball("nose", [0, -.040, .850], [.285, .340, .320], C, blend=.06), ball("wing", [.075, -.015, .900], [.150, .200, .200], C, blend=.04, **m_), spl("overhang", [(0, -.090, .80, .115), (0, -.165, .885, .098), (0, -.205, .915, .070)], C, .04), spl("jaw", [(0, -.150, .28, .085), (0, -.155, .52, .070), (0, -.200, .74, .062), (0, -.215, .800, .052)], C, .03))
    ep = ((.140, .105, .28), 62, 4); swell(h, *ep, .056, .30, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .058, .049, .040, 3, "#4a2c1a", C, "#1b1311", (1.0, .85), .010, face=.32)
    muz = [patches("muzzle", mass, [ball("m", [0, -.130, .940], [.46, .54, .34], MU, rotate=[-14, 0, 0]), ball("lip", [0, -.290, .76], [.26, .18, .34], MU)], MU, .009, blend=.06)]
    MF = B.Hide(bigger(mass, .009)); mo = [B.groove("mouth", MF, side(), [(.870, -.245), (.80, -.205), (.72, -.165), (.61, -.140)], [.012, .014, .014, .011], N, .015, **m_)]
    nost = [ball("nostril", R(hF.hits([look((.085, -.010, .92), 52, 8)(0, 0)])[0][0]), [.050, .080, .070], "#1d1512", mode="sub", rotate=[0, 40, -22], blend=.012, **m_)]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.05, 0, .048), (0, .08, 0, .078), (0, .21, -.010, .078), (0, .33, -.010, .042), (0, .390, -.004, .014)], C), spl("cup", [(0, .04, .072, .032), (0, .12, .076, .060), (0, .22, .064, .058), (0, .33, .034, .022)], IN, .008, mode="sub")], at=[sg*.135, .180, .010], rotate=r_, blend=.03)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07
    bell = [spl("bell", [(.014, 1.480, 1.000, .085), (.016, 1.340, 1.040, .062), (.018, 1.210, 1.060, .066), (.020, 1.090, 1.066, .046), (.022, 1.000, 1.066, .014)], C2, .05), spl("bell2", [(.045, 1.270, 1.050, .030), (.052, 1.160, 1.055, .034), (.050, 1.060, 1.060, .012)], C2, .012), spl("bell3", [(-.015, 1.300, 1.050, .030), (-.024, 1.180, 1.045, .034), (-.018, 1.090, 1.040, .012)], C2, .012)]
    tail = [spl("tail", [(0, 1.545, -.850, .055), (0, 1.480, -.920, .050), (.004, 1.380, -.930, .016)], C, .04)]
    coat = [*body, *neck, *legs, *sk]; F = B.Hide(coat); fd, tf = [], []
    for sg in (1, -1):
        v = side(sg); j = .015*sg
        fd += relief(F, v, [([(.170, 1.660), (.130, 1.470), (.190, 1.280), (.300, 1.130)], .032, .018), ([(.330, 1.640), (.430, 1.480), (.520, 1.330), (.560, 1.200)], .028, .015), ([(-.240, 1.560), (-.190, 1.370), (-.240, 1.200)], .030, .016), ([(-.610, 1.540), (-.610, 1.350), (-.580, 1.150)], .026, .014)], C, f"fold{sg}_")
        tf += soft(f"ruff{sg}", F, v, [(.720+j, 1.600, -.060, -.190), (.590+j, 1.480, -.060, -.190)], .062, C, .22, .7)
    HB = V(at)+rot(ro)@(V(0, .235, .130)*ln); left = palm_antler(0); right = [flip(x) for x in palm_antler(1)]
    ant = [grp("antler_l", left, at=R(HB+V(.050, 0, 0)), rotate=[-6, 12, 0]), grp("antler_r", right, at=R(HB-V(.050, 0, 0)), rotate=[-6, 12, 0])]
    hair = soft("poll", B.Hide(sk), inside(at, ro, ln, look((0, .2, .15), 0, 60)), [(-.050, .06, .0, -.14), (.045, .055, .0, -.15), (0, .02, .0, -.15)], .036, C2, .3, .6)
    for x in legs:
        if "dewclaws" in x["name"]: x["blend"] = .012; x["at"][2] = round(x["at"][2]+.030, 4)
    # pale legs from above wrist and hock down, the border in points
    pale = []
    for q in J:
        f_ = q[0] == "f"; j_ = V(J[q]["wri" if f_ else "hock"]); u_ = V(J[q]["elb" if f_ else "sti"]); y = .800 if f_ else .860; c = j_+(u_-j_)*(y-j_[1])/(u_[1]-j_[1]); w = .058 if f_ else .064; ft = V(J[q]["foot"])
        pale.append(patches("pale_"+q, [x for x in legs if x["name"][:2] == q and x["name"].split("_")[1] in ("forearm", "gaskin", "ham", "tendon", "joint", "cannon", "sinew", "pastern", "dewclaws")], [box("low", R([c[0], y/2-.05, (c[2]+ft[2])/2]), [.40, y+.02, .60], P_), *[ball(f"lock{i}", R(c+V(w*math.sin(t), -.02+.015*(-1)**i, (w if f_ else .115)*math.cos(t)-(0 if f_ else .045))), [.064, .20, .064 if f_ else .085], P_) for i, t in enumerate(np.radians([0, 60, 120, 180, 240, 300]))]], P_, .009, blend=.015))
    Ls = [("Venison", inflate(body, -.055, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, *tail, *bell, *tf, *fd, H("Cuts", solid([*mo, *nost]), mode="sub"), H("Head", [*ec, ear(1, [-16, 30, -62]), ear(-1, [-26, -14, 66])], blend=.006)]), *hair], .85), ("Fur_pale_legs", [grp("pale", pale), H("Face", [grp("muzzle", [*muz, *mo, *nost])])], .85), ("Antler", ant, .55), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("moose", "c02", "Bull moose standing on tall legs, a high hump over the shoulders, the long head carried low and forward and a little turned. Mass: deep short body, lean rump, true joints (shoulder blade, elbow, knee, stifle, hock, fetlock) on cloven hooves; long face with a swollen, overhanging nose, ears out to the side, a hanging dewlap. Antlers: each a cupped palm cut from a spherical shell, seven points round its outer edge, a forked brow point and a burr. Cut: lids, ears, nostrils, mouth, soft folds. Added: pale lower legs and muzzle, short tail. Mirror: face; the antlers differ a little.",
        "moose", ["elk", "bull moose"], ["forest"], Ls, {"Venison": "venison", "Fur_brown": FUR(), "Fur_pale_legs": FUR(), "Antler": "antler", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"}, shift=(.081, .393))
    head_spot(AN+"moose", "c02", V(at)+rot(ro)@(V(0, .200, .22)*ln), .36*ln, 1, facing(ro))


# ================================================================ beaver (1 unit = 50 cm)
def beaver():
    C, C2, C3, P_, SK, SKD, N, IV, HN = "#ad7644", "#93602f", "#bb8550", "#cfa878", "#6b5a52", "#54463f", "#2e2523", "#f0c67e", "#d9c9b0"
    core = [spl("trunk", [(0, .260, -.170, .270), (0, .390, -.130, .330), (0, .560, -.050, .300), (0, .730, .050, .235)], C), ball("belly", [0, .330, .040], [.60, .58, .50], C, blend=.10), ball("rump", [0, .230, -.200], [.60, .44, .52], C, blend=.08)]
    neck = [spl("neck", [(0, .700, .030, .235), (.004, .820, .080, .215), (.008, .900, .120, .200)], C, .08)]
    legs, skin, claws = [], [], []
    for sg, dz in ((1, .02), (-1, -.02)):
        legs += [B.muscle(f"haunch{sg}", (sg*.170, .420, -.140), (sg*.275, .170, .090+dz), .30, .48, C, .08, long=1.15)]
        o = V(sg*.235, 0, .110+dz); a0 = sg*20; ln_ = .330; k = [spl("heel", [(*(o+V(0, .060, -.06)), .060), (*(o+V(math.sin(math.radians(a0))*.10, .052, math.cos(math.radians(a0))*.10)), .062)], SK)]
        web = [cyl("sheet", [0, .022, 0], ln_*.86, .036, SKD, round=.3), box("fan", [0, 0, ln_*.6], [ln_*1.15, .2, ln_*1.3], SKD, mode="intersect"), *[box(f"side{s}", R([s*(.30*math.cos(math.radians(33))+.012), 0, -.30*math.sin(math.radians(33))]), [.60, .3, 1.4], SKD, mode="sub", rotate=[0, s*33, 0]) for s in (1, -1)]]
        skin.append(grp(f"web{sg}", web, at=R(o), rotate=[0, a0, 0]))
        for i, (a, l) in enumerate(((-31, .84), (-15, .97), (0, 1.0), (15, .96), (31, .82))):
            t = math.radians(a0+a); d = V(math.sin(t), 0, math.cos(t)); p = lambda u, y: o+d*ln_*l*u+V(0, y, 0); k.append(spl(f"toe{i}", [(*p(.12, .050), .036), (*p(.50, .046), .029), (*p(.80, .044), .028), (*p(1, .026), .024)], SK, .016)); claws.append(spl(f"claw{sg}{i}", [(*p(.99, .030), .016), (*p(1.10, .026), .014), (*p(1.19, .010), .0102)], HN))
        skin.append(grp(f"foot{sg}", k, blend=.02))
    for sg, dy in ((1, .015), (-1, -.020)):
        E_, W_ = (sg*.265, .535, .150), (sg*.130, .545+dy, .345); legs += [B.muscle(f"upper_arm{sg}", (sg*.170, .720, .060), E_, .16, .20, C, .05, long=1.25), spl(f"fore_arm{sg}", [(*E_, .084), (sg*.215, .530, .265, .076), (*W_, .054)], C, .04)]
        k = [ball("palm", R(V(W_)+V(-sg*.014, -.012, .042)), [.092, .074, .100], SK)]
        for i, (x, l) in enumerate(((.036, .090), (.012, .108), (-.014, .106), (-.038, .086))):
            p = V(W_)+V(-sg*.014+x, -.006, .070); e = p+V(x*.45-sg*.010, -.042, l); m = (p+e)/2+V(0, .026, .008); k.append(spl(f"finger{i}", [(*p, .021), (*m, .0205), (*e, .016)], SK, .008)); claws.append(spl(f"nail{sg}{i}", [(*e, .0125), (*(e+V(0, -.022, .022)), .0100)], HN))
        skin.append(grp(f"hand{sg}", k, blend=.012))
    at, ro, ln = (.010, .945, .010), (1, 14, -3), .480; h = B.Head(C)
    h.mass(ball("cranium", [0, .060, .27], [.68, .56, .66], C), ball("cheek", [.180, -.110, .36], [.42, .44, .50], C, blend=.08, **m_), ball("brow", [.125, .125, .480], [.24, .15, .26], C, blend=.07, **m_), spl("snout", [(0, .010, .48, .235), (0, -.010, .68, .205), (0, -.018, .810, .165)], C, .07), spl("bridge", [(0, .120, .50, .110), (0, .095, .70, .095), (0, .070, .850, .075)], C, .05), spl("jaw", [(0, -.220, .36, .160), (0, -.265, .56, .120), (0, -.265, .680, .095)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.180, .100, .52), 44, 8, .056, .052, .048, 0, "#2a1a13", C, "#2b1c16", (.95, .95), .010, face=.24)
    pads = [ball("pad", [.082, -.100, .855], [.215, .210, .220], P_, **m_), ball("between", [0, -.080, .880], [.12, .15, .15], P_, blend=.03), ball("chin", [0, -.330, .690], [.250, .130, .220], P_, blend=.02), ball("cheek_pale", [.170, -.160, .720], [.18, .20, .26], P_, blend=.05, **m_)]
    gape = lambda c: grp("gape", [ball("hole", [0, -.225, .840], [.200, .150, .300], c)], mode="sub", blend=.012)
    pc = [B.groove("philtrum", B.Hide([*mass, *pads]), front, [(0, .03), (0, -.06), (0, -.12), (0, -.18)], [.010]*4, N, .016), B.groove("smile", B.Hide([*mass, *pads]), front, [(.070, -.200), (.125, -.200), (.175, -.170), (.210, -.125)], [.008, .012, .011, .008], N, .016, **m_)]
    Pd = B.Hide([*mass, *pads]).hits([front(x, y) for x, y in ((.055, -.075), (.105, -.070), (.080, -.115), (.130, -.110))])[0]; dots = [ball(f"root{i}", R(p), [.020]*3, C2, mode="sub", **m_) for i, p in enumerate(Pd)]
    teeth = [box("tooth", [.0385, -.235, .865], [.070, .155, .042], IV, round=.45, rotate=[6, 0, 0], **m_)]; lining = [ball("lining", [0, -.225, .760], [.215, .165, .240], "#8d4a44")]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.205, .140, .120], N), ball("top", [0, .040, -.040], [.150, .080, .11], N, blend=.02), ball("nostril", [.060, -.006, .040], [.046, .040, .05], "#0c0908", mode="sub", **m_)], at=[0, .030, .955])]
    ear = grp("ear", [ball("shell", [0, .040, 0], [.185, .190, .090], C2), ball("bowl", [0, .048, .050], [.125, .130, .085], "#5a3b2a", mode="sub", blend=.010)], at=[.290, .245, .200], rotate=[-8, 36, -34], blend=.02, **m_)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07
    # tail: a flat paddle lying behind, crossed by a few furrows
    Tt = dict(at=[.020, .050, -.830], rotate=[2, 7, 0]); pad = [ball("paddle", [0, 0, 0], [.440, .090, .760], SK), spl("mid", [(0, .010, .34, .060), (0, .012, .10, .040), (0, .006, -.16, .026)], SK, .05)]; PF = B.Hide(pad); cr = []
    for s in (1, -1):
        for i, z in enumerate((-.42, -.28, -.14, 0, .14, .28)):
            pts = []
            for u in np.linspace(-1, 1, 15):
                x = u*.21; zz = z+s*x*1.0; pts.append((x, zz))
            pts = [(x, zz) for x, zz in pts if (x/.212)**2+(zz/.37)**2 < .98][::2]
            if len(pts) > 2: cr.append(B.lay(f"furrow{s}{i}", PF, over, pts, [.007]+[.0095]*(len(pts)-2)+[.007], .001, SKD, .004, mode="sub"))
    tail = [spl("root", [(0, .130, -.330, .105), (.006, .085, -.480, .088), (.012, .058, -.600, .064)], SK), grp("paddle", [*pad, *[fine(x["name"], [{k: v for k, v in x.items() if k != "mode"}], 2) | dict(mode="sub", blend=.004) for x in cr]], blend=.02, **Tt)]
    body = [*core, *neck, *legs]; coat = [*body, *sk]; F = B.Hide(coat); tf, fd = [], []
    for sg in (1, -1):
        v = side(sg); j = .015*sg; u = inside(at, ro, ln, side(sg))
        fd += [line(f"thigh{sg}", F, v, [(-.300+j, .500), (-.100+j, .520), (.080+j, .430), (.170+j, .290)], .022, C, .017, 9, blend=.032), line(f"arm{sg}", F, v, [(-.030, .700), (-.010, .580), (.060, .480), (.160, .440)], .019, C, .015, 9, blend=.028)]
        tf += soft(f"cheek{sg}", F, u, [(.30, -.06, -.17, -.24), (.38, -.22, -.13, -.22)], .036, C, .16, .8)
        tf += soft(f"flank{sg}", F, v, [(-.060+j, .760, -.070, -.140), (-.200+j, .640, -.070, -.140), (-.330-j, .460, -.055, -.140), (-.210, .400, -.060, -.130), (-.300+j, .280, -.050, -.120), (-.040, .330, -.050, -.120)], .050, C, .30, .8)
    tf += soft("back", F, back, [(-.09, .860, -.01, -.150), (.08, .800, .01, -.150), (-.03, .690, .0, -.155), (-.16, .600, -.02, -.150), (.15, .560, .02, -.150), (.0, .480, .0, -.155), (-.13, .370, -.01, -.14), (.12, .340, .01, -.14)], .052, C, .30, .8)
    CF = B.Hide([*core, *neck]); tf += soft("chest", CF, front, [(-.075, .770, -.01, -.15), (.080, .760, .01, -.15), (.000, .670, .0, -.15), (-.115, .450, -.01, -.14), (.110, .440, .01, -.14), (.000, .390, .0, -.150), (-.070, .270, .0, -.11), (.075, .260, .0, -.11)], .056, C, .14, .6)
    Ls = [("Meat", inflate(core, -.045, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, *tf, *fd, H("Gape", [ball("hole", [0, -.225, .840], [.200, .150, .300], N)], mode="sub"), H("Head", [*ec, ear], blend=.006)])], .85), ("Fur_pale", [H("Muzzle", [grp("pads", [*pads, *pc, *dots, gape("#8d4a44")])])], .85), ("Skin", [grp("limbs", skin), *tail, H("Mouth", [grp("in", [*lining, ball("room", [0, -.225, .900], [.180, .130, .22], "#6b3430", mode="sub")]), *nose])], .5), ("Ivory", [H("Teeth", teeth)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out("beaver", "c02", "Beaver sitting up, plump and hunched, small hands before the chest, the flat tail lying behind it. Drawn at twice life size inside a shrunk group. Mass: pear-shaped body on heavy haunches, broad head with a blunt snout, small round ears. Cut: mouth, lids, ear bowls, nostrils, whisker roots, crossed furrows over the paddle. Added: two big orange front teeth, pale whisker pads, webbed hind feet with five toes and claws, four-fingered hands, large soft tufts on chest, flank and back. Mirror: face; arms and feet differ a little.",
        "beaver", ["castor"], ["forest"], Ls, {"Meat": "meat", "Fur_brown": FUR(), "Fur_pale": FUR(), "Skin": "skin", "Ivory": "ivory", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, .5, ("Fur_brown", "Skin", "Horn_claws"))
    head_spot(AN+"beaver", "c02", V(at)+rot(ro)@(V(0, .205, .30)*ln), .60*ln, .5, facing(ro))


# ================================================================ whale
WHALE = .885
def whale():
    C, C2, W, WD, N = "#6f8fae", "#5f7e9d", "#e6e4da", "#a9a89f", "#2c3946"
    core = [spl("body", [(0, .720, 1.80, .200), (0, .705, 1.50, .345), (0, .690, 1.05, .470), (0, .690, .45, .545), (0, .710, -.12, .505), (.030, .770, -.68, .385), (.085, .895, -1.18, .245), (.160, 1.070, -1.60, .145), (.240, 1.245, -1.90, .090)], C)]
    head = [ball("rostrum", [0, .820, 1.42], [.700, .340, 1.18], C, blend=.10, rotate=[6, 0, 0]), spl("keel", [(0, .945, 1.72, .030), (0, .995, 1.46, .055), (0, 1.075, 1.02, .070), (0, 1.130, .72, .060)], C, .08), spl("guard", [(0, 1.110, 1.10, .055), (0, 1.150, .92, .080), (0, 1.150, .70, .060)], C, .07)]
    throat = [spl("throat", [(0, .590, 1.72, .220), (0, .500, 1.38, .330), (0, .440, .92, .415), (0, .430, .42, .425), (0, .500, -.05, .380)], C, .10), spl("jaw_side", [(.150, .600, 1.74, .085), (.265, .585, 1.45, .100), (.365, .570, 1.12, .110), (.420, .520, .86, .100)], C, .07, **m_)]
    base = [*core, *head, *throat]; F = B.Hide(base); s1 = side(1)
    # the long mouth line: level from the snout, then down in a bow before the eye
    def rim(q, y): a = math.radians(min(q, 90)); d = V(math.sin(a), 0, math.cos(a)); c = V(0, y, 1.30-max(0, q-90)/100); return c+d*3, -d
    mouth = [B.groove("mouth", F, rim, [(0, .728), (14, .730), (28, .735), (42, .742), (56, .750), (70, .756), (82, .760), (92, .760), (102, .752), (111, .732), (119, .694), (126, .636), (131, .566)], [.024]*11+[.021, .016], N, .029, **m_)]
    lip = [B.lay("lip", F, s1, [(1.78, .690), (1.55, .702), (1.30, .708), (1.08, .680), (.915, .590)], [.016, .030, .034, .032, .018], -.012, C, .030, **m_)]
    P, N_ = F.hits([look((.42, .665, .735), 80, 6)(0, 0)]); ec, ey = eye_pair(F, (.42, .665, .735), 78, 4, .060, .044, .039, -6, "#35281f", C2, "#28323c", (.85, .92), .012, face=.10)
    fold = [line("eye_fold", F, s1, [(.830, .738), (.755, .755), (.665, .738), (.600, .692)], .016, C, .013, 7, blend=.02, **m_), line("eye_fold2", F, s1, [(.800, .598), (.725, .594), (.650, .618)], .014, C, .011, 7, blend=.02, **m_)]
    blow = [ball("blowhole", [.034, 1.222, .900], [.030, .120, .150], N, mode="sub", rotate=[0, 16, 0], blend=.012, **m_)]
    # pale throat with a waving border, its pleats run from the chin to the navel
    wave = [(2.00, .640), (1.75, .635), (1.45, .615), (1.15, .585), (.92, .470), (.70, .430), (.45, .465), (.15, .420), (-.15, .440), (-.45, .400), (-.72, .400), (-1.00, .465), (-1.32, .560)]
    white = patches("throat", [core[0], *throat], [spl("where", [(0, y-.80, z, .80) for z, y in wave], W)], W, .010, blend=0)
    ax = wrap([(0, .640, 1.86), (0, .560, 1.45), (0, .540, .90), (0, .560, .35), (0, .610, -.20), (.015, .640, -.55)], up=(0, 1, .2)); PF = B.Hide(inflate([core[0], *throat], .010, W)); pl = []
    for i, a in enumerate((0, 13, 26, 39, 53, 67)):
        e = (.92, .96, .88, .80, .70, .58)[i]; b = (.035, .045, .06, .085, .13, .20)[i]; ts = np.linspace(b, e, 8)
        for sg in ((1, -1) if a else (1,)): pl.append(B.groove(f"pleat{i}{'' if sg > 0 else '_'}", PF, ax, [(t, 180-sg*a) for t in ts], [.008, *[.0155]*6, .008], WD, .022))
    # flippers: long, their knobbed front edge forward, tips on the ground
    A_, P_, B_ = (.230, -.06), (-.330, 1.130), (-.190, -.06); knobs = []
    for i, t in enumerate((.26, .43, .59, .74, .87)):
        a, p = V(*A_), V(*P_); d = p-a; n = unit(V(d[1], -d[0])); q = a+d*t+n*(4*t*(1-t)*.085*np.linalg.norm(V(*P_)-(V(*A_)+V(*B_))/2)-.020); knobs.append(ball(f"knob{i}", R([0, q[1], q[0]]), [.075, .105, .085], C2, blend=.030))
    flip_ = grp("flipper", [fin("blade", A_, P_, B_, .062, C2, .085, .05), *knobs], at=[.440, .420, .560], rotate=[0, 0, -110], blend=.05, **m_)
    dors = fin("dorsal", (-.560, 1.120), (-.930, 1.370), (-.860, 1.030), .045, C, .10, .12, blend=.05)
    fl = grp("fluke", [grp("half", [fin("blade", (.170, -.05), (-.470, .860), (-.270, -.05), .046, C2, .13, .12, rotate=[0, 0, -83])], **m_), ball("root", [0, .005, .02], [.17, .13, .46], C2, blend=.05)], at=[.250, 1.265, -1.900], rotate=[17, -14, 7], blend=.05)
    tb = [ball(f"bump{i}", R(p), [.055, .055, .060], C, blend=.022, **m_) for i, p in enumerate(F.hits([over(x, z) for x, z in ((.10, 1.76), (.19, 1.60), (.13, 1.44), (.24, 1.34), (.17, 1.18))])[0])]
    coat = [*base, dors, flip_, fl, *tb, *lip, *fold, *mouth, *blow]
    Ls = [("Meat", inflate(core, -.070, "#a8443c"), .6), ("Skin_blue", [grp("skin", [*coat, grp("lids", ec, blend=.01)])], .45), ("Skin_white", [grp("white", [white, *pl, *mouth])], .5), ("Obsidian_eyes", ey, .08)]
    out("whale", "c02", "Whale at rest on its belly, the size of a calf (4.3 m), drawn a little larger inside a shrunk group, the body in a slight bend with the tail lifted. Mass: one spindle, deepest behind the head, a flat broad snout over a wider lower jaw. Cut: long mouth line that bows down before the small eye, pleats along the pale throat, two blowholes, soft folds. Added: long flippers with a knobbed front edge, small back fin, broad fluke with a hollow rear edge and a notch, low bumps on the snout. The spout is a socket only. Mirror: head and flippers; the tail bends to one side.",
        "whale", ["blue whale", "humpback whale", "humpback"], ["harbour"], Ls, {"Meat": "meat", "Skin_blue": FUR("skin"), "Skin_white": FUR("skin"), "Obsidian_eyes": "obsidian"}, WHALE, ("Skin_blue", "Skin_white"), (0, .350))
    head_spot(AN+"whale", "c02", (0, .930, .860), .95, WHALE); socket("whale", "spout", dict(size=.09), (0, 1.215, .900), "water", WHALE)
def socket(d, n, extra, p, what, size):
    """An effect socket at p, in the drawing's own units."""
    import json
    f = ROOT/AN/d/"candidates/c02.json"; j = json.loads(f.read_text(encoding="utf8")); o = V(j["layers"][1]["shapes"][0]["children"][0]["at"]); j["tags"]["sockets"][n] = {"for": what, "at": R((V(p)+o)*size), **extra}; f.write_text(json.dumps(j, indent=1), encoding="utf8")


# ================================================================ stingray
RAY = .925
def stingray():
    C, C2, W, WD, SP, SA, SA2, WO, WO2, N = "#7893a8", "#67829a", "#ece2d8", "#bcaea6", "#c3d3da", "#dcc596", "#cbb282", "#9a7650", "#7f5f3f", "#28323a"
    hump = [ball("body", [0, .030, -.030], [.440, .175, .900], C), ball("head", [0, .030, .185], [.370, .150, .515], C, blend=.05), spl("spine", [(0, .070, .16, .045), (0, .082, -.06, .045), (0, .062, -.28, .046), (0, .040, -.44, .042)], C, .05), ball("orbit", [.112, .088, .215], [.095, .080, .135], C, blend=.030, **m_)]
    # wings: each a shell between two cylinders, so that it dips and then rises to its tip; its outline two arcs
    def wing(sg, r, low, tip, c, a=0, b=0, cut=0):
        """a, b: how far the under and upper face move out; cut: outline smaller by."""
        x0 = .285; y0 = low+r; k = [S("cylinder", "under", [x0, y0, -.055], [2*(r+a), .960, 2*(r+a)], c, axis="z"), S("cylinder", "upper", [x0+.013, y0+.010, 0], [2*(r-.050+b), 1.5, 2*(r-.050+b)], c, axis="z", mode="sub")]
        def disc(n, p, q, sag, back_):
            p, q = V(*p), V(*q); e = q-p; l = np.linalg.norm(e); R_ = (l*l/4+sag*sag)/(2*sag); nr = V(e[1], -e[0])/l; nr = nr if nr@(V(.2, -.03)-(p+q)/2) > 0 else -nr; m = (p+q)/2+nr*(R_-sag); return cyl(n, R([m[0], 0, m[1]]), R_-cut, 3, c, mode="intersect", blend=.026)
        k += [disc("front_edge", (-.05, .440), (.655, -.085+tip), .062, 0), disc("rear_edge", (.655, -.085+tip), (.040, -.480), .085, 1), box("top", [.5, 1.0+y0-r*.25, 0], [3, 2, 3], c, mode="sub"), box("inner", [2.09+cut, 0, 0], [4, 4, 4], c, mode="intersect", blend=.02)]
        return k if sg > 0 else [flip(x) for x in k]
    wl = grp("wing_l", wing(1, .430, -.030, 0, C), rotate=[-3, 0, 0], blend=.045); wr = grp("wing_r", wing(-1, .520, -.030, .012, C), rotate=[2, 0, 0], blend=.045)
    fins = [B.muscle("pelvic", (.060, .010, -.430), (.135, -.004, -.560), .040, .110, C2, .020, out=(0, 1, 0), long=1.15, **m_)]
    tp = [(0, .040, -.420, .046), (.010, .050, -.560, .036), (.045, .085, -.760, .027), (.060, .150, -.960, .022), (.030, .225, -1.090, .018), (-.030, .300, -1.190, .0125)]
    tail = [spl("tail", tp, C2, .03)]; tail += [fin("tail_fin", (-.520, .070), (-.635, .150), (-.630, .070), .016, C2, .10, .10, at=[.012, 0, 0], blend=.012), spl("sting", [(.034, .098, -.700, .013), (.050, .134, -.770, .0125), (.062, .168, -.850, .0101)], C, .006)]
    body = [*hump, wl, wr]; F = B.Hide(body); hF = B.Hide(hump)
    ec, ey = eye_pair(hF, (.128, .102, .235), 62, 16, .031, .025, .022, 0, "#d3b35e", C2, "#222c35", (.62, .82), .006, face=.20)
    spir = [ball("spiracle", R(F.hits([over(.108, .128)])[0][0]), [.040, .036, .052], N, mode="sub", blend=.010, rotate=[0, 18, 0], **m_)]
    # pale spots, few near the middle, small and large mixed
    g = np.random.default_rng(12); done, st = [], []; TF = B.Hide([*body, *tail])
    while len(st) < 46:
        x, z = g.uniform(-.58, .58), g.uniform(-.42, .36); s_ = float(g.choice([.016, .022, .030, .038], p=[.3, .35, .25, .10]))
        if abs(x) > .60*(1-abs(z+.06)/.50)+.02 or (abs(x) < .20 and .08 < z < .32) or any(math.hypot(x-a, z-b) < (s_+q)*.5+.030 for a, b, q in done): continue
        done.append((x, z, s_)); st.append(B.spot(f"spot{len(st)}", F, over, (x, z), (s_*g.uniform(.9, 1.5), s_), SP, s_*.055, float(g.uniform(0, 180)), up=(0, 0, 1)))
    # underside: pale, with mouth, nostrils and five pairs of gill slits
    pale = [grp("pale_l", wing(1, .430, -.030, 0, W, a=.006, b=.030, cut=.020), rotate=[-3, 0, 0]), grp("pale_r", wing(-1, .520, -.030, .012, W, a=.006, b=.030, cut=.020), rotate=[2, 0, 0], blend=.01), patches("belly", hump[:2], [box("low", [0, -.480, -.03], [.9, .95, 1.3], W)], W, .006, blend=.02) | dict(blend=.045)]
    UF = B.Hide(pale); under = lambda x, z: (V(x, -4., z), V(0, 1., 0)); cu = [B.groove("mouth", UF, under, [(0, .270), (.040, .262), (.075, .245)], [.010, .010, .008], "#8d6a66", .012, **m_), *[B.groove(f"gill{i}", UF, under, [(.085+.006*i, .150-.042*i), (.110+.005*i, .144-.042*i), (.138+.002*i, .150-.042*i)], [.007, .009, .007], "#a08a84", .010, **m_) for i in range(5)], ball("nostril", R(UF.hits([under(.045, .305)])[0][0]), [.018, .02, .024], "#8d6a66", mode="sub", **m_)]
    Y = .520; T_ = lambda n, k: grp(n, k, at=[0, Y, 0], rotate=[-5, 0, 4])
    post = [lathe("pole", [0, .260, -.020], [[.036, -.245], [.033, -.10], [.030, .06], [.031, .150], [.034, .215]], WO), *[box(f"crack{i}", R([.034*math.sin(a), y, -.020+.034*math.cos(a)]), [.007, l, .016], WO2, mode="sub", rotate=[0, math.degrees(a), t], blend=.003) for i, (a, y, l, t) in enumerate(((.5, .22, .20, 2), (2.4, .30, .17, -3), (4.3, .20, .22, 2)))], cyl("cap", [0, .425, -.020], .046, .030, WO2, round=.3), cyl("collar", [0, .098, -.020], .043, .022, WO2, round=.3)]
    sand = [ball("mound", [0, 0, -.020], [.520, .170, .440], SA), ball("drift", [.120, .0, .060], [.300, .110, .260], SA, blend=.06), ball("drift2", [-.130, 0, -.110], [.280, .096, .260], SA, blend=.06), *[B.lay(f"ripple{i}", B.Hide([ball("m", [0, 0, -.02], [.520, .170, .440], SA)]), over, [(-.150+.02*i, z+.012), (-.05, z-.010), (.06, z+.012), (.150-.02*i, z-.004)], [.010, .014, .014, .010], -.002, SA, .012) for i, z in enumerate((.145, .092, -.115, -.165))]]
    Ls = [("Fish", [T_("fish", inflate(hump[:2], -.028, "#e09a8c"))], .6), ("Skin_blue", [T_("skin", [grp("coat", [*body, *fins, *tail, *spir]), grp("lids", ec)])], .45), ("Skin_white", [T_("pale", [grp("under", [*pale, *cu]), *st])], .5), ("Obsidian_eyes", [T_("eyes", ey)], .08), ("Wood", post, .8), ("Sand", [grp("sand", [*sand, box("ground", [0, -1, 0], [3, 2, 3], SA, mode="sub")])], .95)]
    out("stingray", "c02", "Stingray gliding on a little post that stands in a mound of sand. Mass: a low rounded body with raised eyes and a ridge down the back. Each wing is a shell between two cylinders, so that it dips and rises to its tip, with an outline of two arcs; the wings differ and the whole animal banks a little. Cut: spiracles, and on the pale underside mouth, nostrils and five pairs of gill slits. Added: pale spots of unlike size, small fins at the root of a long thin tail with a sting. Mirror: head; wings and tail differ.",
        "stingray", ["ray", "manta", "manta ray"], ["harbour"], Ls, {"Fish": "fish", "Skin_blue": FUR("skin"), "Skin_white": FUR("skin"), "Obsidian_eyes": "obsidian", "Wood": "driftwood", "Sand": "sand"}, RAY, shift=(-.060, .095))
    M = rot((-5, 0, 4)); head_spot(AN+"stingray", "c02", V(0, Y, 0)+M@V(0, .138, .200), .270, RAY)


# ================================================================ crocodile
def crocodile():
    C, C2, Y_, YD, IV, MO, TG, HN = "#84985a", "#64793f", "#e2d59a", "#bfb074", "#f3ecd8", "#b06a5e", "#cf8d7e", "#4b4a38"
    trunk = [spl("trunk", [(0, .285, .72, .125), (0, .275, .48, .155), (0, .270, .20, .190), (0, .270, -.12, .200), (0, .265, -.42, .178), (0, .255, -.66, .145)], C), ball("flank", [.105, .245, .03], [.330, .280, 1.16], C, blend=.08, **m_), ball("neck_side", [.075, .265, .62], [.200, .200, .44], C, blend=.07, **m_)]
    tp = [(0, .255, -.62, .148), (.020, .225, -.92, .128), (.085, .190, -1.22, .106), (.215, .155, -1.50, .084), (.400, .120, -1.70, .062), (.600, .090, -1.785, .043), (.760, .070, -1.775, .026), (.870, .056, -1.735, .012)]
    tail = [spl("tail", tp, C, .06), spl("tail_low", [(x, y-.030*q, z, w*.86) for (x, y, z, w), q in zip(tp[:-2], (1, 1, 1, 1, .8, .4))], C, .05)]
    legs, claws = [], []
    def leg_(n, pts, foot, yaw, toes, r, l, tc):
        legs.append(spl(n, pts, C, .055)); a0 = math.radians(yaw); f = V(*foot); w = V(*pts[-1][:3]); legs.append(spl(n+"_palm", [(*w, pts[-1][3]), (*((w+f)/2+V(0, .006, 0)), pts[-1][3]*.98), (*f, r*1.7)], C, .03))
        for i, (a, q) in enumerate(toes):
            t = a0+math.radians(a); d = V(math.sin(t), 0, math.cos(t)); p = lambda u, y: f+d*l*q*u+V(0, y-f[1], 0)
            legs.append(spl(f"{n}_toe{i}", [(*p(.05, .034), r*1.1), (*p(.45, .036), r), (*p(.80, .024), r*.92), (*p(1, .016), r*.75)], C, .012)); claws.append(spl(f"{n}_claw{i}", [(*p(.97, .019), r*.58), (*p(1.18, .017), r*.48), (*p(1.36, .006), .0102)], HN))
    for sg, dz in ((1, .055), (-1, -.055)):
        leg_(f"arm{sg}", [(sg*.150, .270, .43, .095), (sg*.300, .255, .400+dz*.4, .080), (sg*.385, .205, .385+dz*.8, .066), (sg*.405, .115, .435+dz, .054), (sg*.415, .062, .475+dz, .044)], (sg*.428, .038, .530+dz), sg*24, ((-52, .72), (-25, .95), (0, 1.0), (25, .92), (50, .72)), .021, .140, C2)
        leg_(f"leg{sg}", [(sg*.120, .270, -.45, .115), (sg*.280, .265, -.390-dz*.5, .105), (sg*.395, .215, -.375-dz*.9, .082), (sg*.410, .125, -.470-dz, .062), (sg*.405, .066, -.525-dz, .050)], (sg*.428, .040, -.440-dz), sg*20, ((-34, .88), (-11, 1.0), (12, 1.0), (36, .82)), .024, .175, C2)
    # head: a broad wedge, upper and lower jaw apart, both blended into the cheeks
    at, ro, ln = (.006, .290, .740), (-3, 9, 0), .720
    skull = [ball("skull", [0, .045, .13], [.440, .230, .48], C), ball("cheek", [.150, -.030, .12], [.220, .250, .380], C, blend=.05, **m_), ball("table", [0, .105, .150], [.270, .130, .300], C, blend=.03), spl("snout", [(0, .055, .30, .085), (0, .030, .52, .068), (0, .020, .72, .062), (0, .022, .900, .060)], C, .05), spl("maxilla", [(.115, .005, .26, .075), (.092, -.002, .48, .062), (.072, -.004, .68, .058), (.066, -.002, .86, .056)], C, .035, **m_), ball("tip", [0, .012, .905], [.235, .130, .170], C, blend=.03), ball("nose", [0, .078, .900], [.120, .060, .120], C, blend=.03), ball("orbit", [.108, .150, .245], [.110, .120, .190], C, blend=.030, **m_), spl("brow_ridge", [(.095, .135, .34, .022), (.066, .092, .46, .018), (.052, .080, .58, .012)], C, .025, **m_)]
    GA = 7.5; Mj = rot((GA, 0, 0)); hg = V(0, -.075, .100); J_ = lambda p: tuple(hg+Mj@(V(*p)-hg))
    jaw = [spl("jaw", [(*J_((0, -.115, .08)), .080), (*J_((0, -.112, .34)), .056), (*J_((0, -.104, .62)), .044), (*J_((0, -.100, .86)), .044)], C, .04), spl("jaw_side", [(*J_((.135, -.105, .10)), .080), (*J_((.104, -.104, .36)), .056), (*J_((.076, -.100, .62)), .044), (*J_((.052, -.098, .84)), .043)], C, .03, **m_)]
    mass = [*skull, *jaw]; UF, DF = B.Hide(skull), B.Hide(jaw); hF = B.Hide(mass)
    ec, ey = eye_pair(hF, (.128, .165, .262), 58, 10, .036, .031, .025, 6, "#dba93a", C2, "#25281a", (.32, 1.0), .008, face=.22)
    nost = [ball("nostril", [.030, .108, .912], [.026, .034, .040], "#2c321e", mode="sub", rotate=[0, 20, 0], blend=.006, **m_)]
    smile = [B.groove("corner", hF, side(), [(.330, -.092), (.255, -.098), (.185, -.070), (.130, -.030)], [.016, .016, .014, .008], "#4b4a2e", .022, **m_), B.groove("jowl", hF, side(), [(.020, .070), (.035, -.030), (.075, -.120)], [.010, .014, .010], C2, .010, blend=.02, **m_)]
    mouth = [ball("palate", [0, -.030, .55], [.170, .040, .72], MO), ball("floor", R(J_((0, -.085, .50))), [.150, .040, .74], MO, rotate=[GA, 0, 0]), ball("tongue", R(J_((0, -.066, .42))), [.110, .040, .50], TG, rotate=[GA, 0, 0], blend=.012), ball("throat", [0, -.075, .22], [.22, .08, .22], MO, blend=.02)]
    teeth = []
    def tooth(n, p, up, h, w): teeth.append(spl(n, [(p[0], p[1]-up*.014, p[2], w), (p[0]*1.01, p[1]+up*h*.35, p[2], w*.78), (p[0]*1.0, p[1]+up*h*.95, p[2]+.004, .0040)], IV, **m_))
    for i, (z, h) in enumerate(((.36, .026), (.440, .040), (.515, .030), (.590, .052), (.665, .032), (.735, .042), (.810, .056), (.872, .034))):
        x = UF.hits([side(1)(z, -.022)])[0][0][0]; tooth(f"up{i}", (x-.017, -.040-.012*(i % 2 == 0), z), -1, h, .012+.10*h)
    for i, (z, h) in enumerate(((.40, .024), (.480, .034), (.555, .026), (.700, .034), (.775, .064), (.842, .030))):
        q = J_((0, -.076, z)); x = DF.hits([side(1)(q[2], q[1])])[0][0][0]; tooth(f"low{i}", (x-.017, q[1]+.014, q[2]), 1, h, .012+.10*h)
    for n, x, y, up, h in (("fu0", .030, -.036, -1, .040), ("fu1", .078, -.034, -1, .028), ("fl0", .036, None, 1, .034)):
        if y is None: q = J_((0, -.078, .88)); y = q[1]+.012; z = DF.hits([front(x, q[1])])[0][0][2]-.020
        else: z = UF.hits([front(x, -.020)])[0][0][2]-.018
        tooth(n, (x, y, z), up, h, .012+.10*h)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    core = [*trunk, *tail]; coat = [*core, *legs, *sk]; F = B.Hide(coat)
    # yellow belly, throat and lower jaw side, crossed by wide plates
    pale = patches("belly", [*trunk, *tail, *[x for x in sk if x["name"].startswith(("skull", "cheek", "jaw"))]], [spl("w", [(.115, .050, 1.46, .125), (.085, .030, 1.26, .135), (.040, .010, 1.02, .170), (0, -.080, .62, .245), (0, -.110, .20, .300), (0, -.110, -.22, .300), (0, -.060, -.60, .240), (.020, .010, -.92, .160), (.085, .010, -1.22, .135), (.215, .010, -1.50, .108), (.400, .010, -1.70, .082), (.600, .002, -1.785, .062)], Y_)], Y_, .015, blend=0)
    BF = B.Hide(inflate(core, .015, Y_)); under = lambda x, z: (V(x, -4., z), V(0, 1., 0)); pl = [B.groove(f"plate{i}", BF, under, [(-.17, z+.012), (-.06, z), (.06, z), (.17, z+.012)], [.009, .011, .011, .009], YD, .008) for i, z in enumerate(np.linspace(.62, -.56, 10))]
    # back plates: keeled, higher behind, in four rows on the trunk and two on the tail that meet in one
    sp = wrap([(0, .28, .72), (0, .27, .20), (0, .27, -.12), (0, .265, -.42), *[p[:3] for p in tp]]); sc, rays, spec = [], [], []
    cv = curve([[0, .28, .72], [0, .27, .20], [0, .27, -.12], [0, .265, -.42], *[list(p[:3]) for p in tp]], 14); LN = float(np.linalg.norm(np.diff(cv, axis=0), axis=1).sum())
    t = .030; i = 0
    while t < .965:
        body_ = t < .46; s_ = float(np.interp(t, (0, .12, .34, .5, .75, 1), (.70, .96, 1.0, .84, .62, .36))); l = .098*s_
        rows_ = ((13, 1.0), (37, .92), (61, .72)) if t < .40 and i % 2 == 0 else ((13, 1.0), (37, .92)) if body_ else (((18, 1.0),) if t < .74 else ((0, 1.05),))
        if not (.075 < t < .115):
            for a, q in rows_:
                for sg in ((1, -1) if a else (1,)): e = 1+.10*math.sin(i*2.3+a+sg); spec.append((t+(.006 if a == 37 else 0), sg*a, l*q*e, s_*q*e, body_)); rays += [sp(t+(.006 if a == 37 else 0), sg*a), sp(min(1, t+(.006 if a == 37 else 0)+.02), sg*a)]
        t += l*1.22/LN; i += 1
    Pp, Np = F.hits(rays)
    for i, (t, a, l, s_, b_) in enumerate(spec):
        p, n, k = Pp[2*i], Np[2*i], unit(Pp[2*i]-Pp[2*i+1]); k = unit(k-n*(k@n)); h = (.050 if b_ else .066)*s_*(1.15 if a == 0 else 1); w = (.074 if b_ else .060)*s_
        up = unit(n+k*(-.20)); M = np.column_stack([np.cross(up, unit(k-up*(k@up))), up, unit(k-up*(k@up))]); sc.append({"name": f"scute{i}", "brush": "prism", "at": R(p+n*(h*.5-.020*s_)), "size": R([w, h, l]), "color": C2, "round": .12, "blend": .006, "rotate": euler(M)})
    # darker bands down the sides and over the tail
    bands = []; CF = B.Hide(core)
    for sg in (1, -1):
        for i, (t, a0, a1, w) in enumerate(((.13, 62, 104, .030), (.20, 66, 108, .036), (.27, 64, 106, .038), (.34, 62, 100, .032), (.47, 40, 108, .036), (.545, 34, 112, .036), (.62, 32, 112, .034), (.69, 30, 112, .031), (.755, 24, 112, .028), (.82, 20, 112, .025), (.88, 16, 110, .022))): t += .009*sg; bands.append(B.mark(f"band{sg}{i}", CF, sp, [(t, sg*a0), (t+.006, sg*(a0+a1)/2), (t-.004, sg*a1)], [w*.7, w, w*.35], C2, .005))
    fd = [line(f"neck_fold{sg}", F, side(sg), [(.735, .355), (.715, .270), (.745, .175)], .016, C, .011, 7, blend=.022) for sg in (1, -1)]
    Ls = [("Meat", inflate(trunk[:1], -.035, "#a8443c"), .6), ("Skin_green", [grp("skin", [*coat, *fd, H("Cuts", solid([*nost, *smile]), mode="sub"), H("Head", ec, blend=.004), *sc, *bands])], .7), ("Skin_belly", [grp("belly", [pale, *pl])], .7), ("Skin_mouth", [H("Mouth", mouth)], .5), ("Ivory_teeth", [H("Teeth", [fine("teeth", teeth, 4)])], .35), ("Horn_claws", claws, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out("crocodile", "c02", "Crocodile lying low on four splayed legs, in stride, the mouth slightly open and the long tail curving to one side. Mass: flat broad trunk, tapering tail, a wedge of a head with an upper and a lower jaw apart. Cut: smile, nostrils, lids, belly plates, folds. Added: eyes and nostrils on raised bumps, uneven teeth along both jaws, keeled back plates in rows (four and six on the trunk, two and then one along the tail) that grow smaller, darker bands, yellow belly and chin, five toes in front and four behind. Mirror: head; legs and tail are not symmetric.",
        "crocodile", ["alligator", "caiman", "croc"], ["forest"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_belly": FUR("skin"), "Skin_mouth": "skin", "Ivory_teeth": "ivory", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, 1, ("Skin_green", "Skin_belly", "Horn_claws"), (.007, .067))
    head_spot(AN+"crocodile", "c02", V(at)+rot(ro)@(V(0, .212, .170)*ln), .36*ln, 1, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("squirrel", "hyena", "moose", "beaver", "whale", "stingray", "crocodile")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
