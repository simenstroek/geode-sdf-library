"""REDO 30: wolf, pig, shark, turtle, rat, dress, worm, chocolate bar.
Usage: python tools/designs/redo30.py [name ...]   (writes the candidate; no name: all)
Small things are drawn larger inside one group with `size` per layer."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, snap
from he01 import rot, euler, R, curve
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, soft
from redo18 import eye_pair, ovals, Cloth, over_, button4
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}
def head_spot(d, c, p, width, size=1, front_=None):
    """Where a hat sits: p and width in the drawing's own units, before `finish` centred it."""
    f = ROOT/d/f"candidates/{c}.json"; j = json.loads(f.read_text(encoding="utf8")); g = j["layers"][1]["shapes"][0]; o = V((g if size == 1 else g["children"][0])["at"])
    j["tags"]["sockets"] = {"head": {"takes": "head", "at": R((V(p)+o)*size), "size": round(width*size, 4), **({"front": R(front_)} if front_ else {})}}; f.write_text(json.dumps(j, indent=1), encoding="utf8")
def line(n, F, v, pts, w, c, deep, m=9, **k):
    """A groove that keeps to a curved surface: the given points with more between them, narrow at both ends."""
    q = curve([(*p, 0, .02) for p in pts], 12); t = np.linspace(0, len(q)-1, m).round().astype(int); u = np.linspace(0, 1, m)
    return B.groove(n, F, v, [tuple(q[i][:2]) for i in t], [w*float(np.interp(x, (0, .18, .82, 1), (.55, 1, 1, .55))) for x in u], c, deep, **k)
def cuts(shapes):
    """Grooves of a head as one solid, to be taken out of the body it is blended into."""
    return [{k: v for k, v in x.items() if k != "mode"} for x in shapes]
def facing(ro): return [math.sin(math.radians(ro[1])), 0, math.cos(math.radians(ro[1]))]
def locks(pts, w, l, d, c="#000000", n="lock"):
    """Pointed ends for the border of a patch: (x, y, z, turn about z or (rx, ry, rz)) each a slender ball."""
    return [ball(f"{n}{i}", R(p[:3]), [w, l, d], c, rotate=list(p[3]) if isinstance(p[3], (tuple, list)) else [0, 0, p[3]]) for i, p in enumerate(pts)]


def fin(n, A, P, B_, t, c, bulge=.05, sag=.06, **k):
    """Fin or flipper in the plane x = 0: front root A, tip P, rear root B as (z, y); a flat lens t thick to each side, a bulging front edge, a hollow rear edge."""
    A, P, B_ = V(*A), V(*P), V(*B_); m = (A+B_)/2; ax = P-m; ln = np.linalg.norm(ax); ch = np.linalg.norm(A-B_)
    def circ(a, b, s_, inner):
        e = b-a; l = np.linalg.norm(e); nr = V(-e[1], e[0])/l; nr = nr if nr@(inner-(a+b)/2) > 0 else -nr; r_ = (l*l/4+s_*s_)/(2*s_); return r_, (a+b)/2+nr*(r_-s_)
    r1, c1 = circ(A, P, bulge*ln, B_); r2, c2 = circ(P, B_, sag*ln, 2*(P+B_)/2-m)
    a1, a2 = 1.50*ln, .78*ch; R1, R2 = (a1*a1+t*t)/(2*t), (a2*a2+t*t*1.2)/(2*t*1.1)
    foil = grp("foil", [box("slab", [0, 0, 0], [2.2*t, 1.98*ln, 1.5*ch+.5*ln], c, round=.0), ball("s1", [R1-t, 0, 0], 2*R1, c, mode="intersect"), ball("s2", [t-R1, 0, 0], 2*R1, c, mode="intersect"), cyl("c1", [R2-1.1*t, 0, 0], R2, 3*ln, c, mode="intersect"), cyl("c2", [1.1*t-R2, 0, 0], R2, 3*ln, c, mode="intersect")], at=R([0, m[1], m[0]]), rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])
    return grp(n, [foil, S("cylinder", "front_edge", [0, c1[1], c1[0]], [2*r1, 1, 2*r1], c, axis="x", mode="intersect", blend=t*.8), S("cylinder", "rear_edge", [0, c2[1], c2[0]], [2*r2, 1, 2*r2], c, axis="x", mode="sub", blend=t*.25), box("root", R([0, *((m+ax*.42)[::-1])]), [1, 1.04*ln, 4], c, mode="intersect", blend=t*.7, rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])], **k)


# ================================================================ wolf
def wolf():
    G, D, D2, W, WS, N, HN = "#a5a7ab", "#6b6d73", "#7b7d83", "#dfd6c5", "#c9bda8", "#221c1b", "#3a332f"
    core = B.trunk([(.545, .255, .112), (.530, .13, .132), (.535, .0, .126), (.560, -.14, .110), (.580, -.26, .104), (.590, -.345, .080)], [(.692, .20, .050), (.680, .06, .050), (.672, -.10, .048), (.670, -.24, .050), (.635, -.365, .048)], G, [(.425, .24, .072), (.415, .10, .078), (.455, -.06, .066), (.510, -.20, .050)], G, .045)
    legs, claws, JJ = [], [], {}; paw = dict(w=.086, l=.118, h=.050, toes=4, claw=.010, turn=4, horn=HN)
    for n, sg, dz in (("fl", 1, .035), ("fr", -1, -.025)):
        JJ[n] = dict(top=(sg*.052, .690, .155), sho=(sg*.076, .535, .285), elb=(sg*.084, .415, .165), wri=(sg*.074, .195, .198+dz), foot=(sg*.076, 0, .222+dz)); a, b = B.foreleg(n, JJ[n], .0375, G, paw=paw, blend=.030); legs += a; claws += b
    for n, sg, dz in (("hl", 1, -.045), ("hr", -1, .035)):
        JJ[n] = dict(hip=(sg*.058, .635, -.225), but=(sg*.050, .575, -.375), sti=(sg*.090, .425, -.190+dz*.3), hock=(sg*.074, .205, -.400+dz), foot=(sg*.076, 0, -.352+dz)); a, b = B.hindleg(n, JJ[n], .0400, G, paw={**paw, "w": .080, "l": .110}, blend=.032); legs += a; claws += b
    at, ro, ln = (.012, .800, .425), (7, 14, -2), .300
    neck = [spl("neck", [(0, .590, .20, .125), (0, .680, .315, .116), (.006, .765, .420, .092)], G, .05), spl("throat", [(0, .470, .285, .092), (0, .570, .385, .092), (.006, .690, .455, .070)], G, .05)]
    h = B.Head(G)
    h.mass(ball("cranium", [0, .065, .23], [.56, .47, .58], G), ball("cheek", [.165, -.070, .22], [.32, .40, .42], G, blend=.07, **m_), ball("brow", [.105, .140, .430], [.20, .13, .22], G, blend=.06, **m_),
           spl("muzzle", [(0, -.030, .40, .150), (0, -.060, .62, .112), (0, -.068, .85, .088)], G, .05), spl("bridge", [(0, .085, .46, .075), (0, .018, .68, .058), (0, -.004, .90, .050)], G, .04), ball("flew", [.052, -.110, .760], [.125, .140, .36], G, blend=.03, **m_),
           spl("jaw", [(0, -.150, .26, .115), (0, -.185, .50, .070), (0, -.175, .78, .046)], G, .025))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.135, .075, .50), 34, 6, .064, .046, .040, 9, "#dba43c", G, "#231a17", (.80, .92), .010, face=.40)
    # face: pale cheeks, muzzle sides and brow spots; the dark bridge and forehead stay
    pale = [patches("cheeks", mass, [ball("side", [.225, -.120, .36], [.34, .26, .40], W, **m_), ball("jowl", [.255, -.085, .22], [.24, .22, .30], W, rotate=[-18, 0, 0], **m_), ball("lip", [.120, -.130, .68], [.20, .150, .56], W, **m_), ball("under", [0, -.235, .55], [.34, .16, .90], W), ball("tip", [0, -.115, .90], [.22, .130, .22], W)], W, .010, blend=.012),
            patches("brow_spot", mass, [ball("s", [.100, .190, .505], [.105, .055, .14], W, rotate=[0, 0, 16], **m_)], W, .012, blend=0)]
    PF = B.Hide(bigger(mass, .010)); lip = [B.groove("lip", PF, side(), [(.50, -.143), (.58, -.155), (.66, -.158), (.80, -.148), (.90, -.125)], [.007, .010, .011, .010, .008], N, .016, **m_), B.groove("philtrum", PF, front, [(0, -.055), (0, -.09), (0, -.135)], [.008, .009, .008], N, .012)]
    pale += []; faceW = [grp("pale", [*pale, *lip])]
    ears = lambda c, i, **w: grp("ear", [spl("shell", [(0, -.07, 0, .110), (0, .08, 0, .128), (0, .22, -.008, .098), (0, .34, -.014, .050), (0, .42, -.016, .018)], c), spl("cup", [(0, .02, .130, .070), (0, .10, .128, .100), (0, .22, .100, .074), (0, .345, .054, .024)], i, .010, mode="sub"), box("back", [0, .2, -.250], [1, 1.4, .36], c, mode="sub", blend=.03)], at=[.185, .245, .150], rotate=[-6, 20, -15], blend=.035, **m_, **w)
    hF = B.Hide(mass); deep = cuts([B.groove("lip_deep", B.Hide(mass), side(), [(.51, -.146), (.58, -.155), (.66, -.158), (.80, -.148), (.91, -.125)], [.014, .017, .019, .018, .016], N, .030, **m_), B.groove("philtrum_deep", B.Hide(mass), front, [(0, -.05), (0, -.09), (0, -.140)], [.013, .014, .013], N, .022)]); h.coat += [*ec, ears(G, "#cdbfae")]
    h.coat += [*[{**x, **m_} for x in soft("earlock", hF, side(), [(.16, .13, -.17, -.10)], .060, G, .5)]]
    ruffW = [{**x, **m_} for x in soft("whisker", hF, side(), [(.33, -.02, -.22, -.15), (.35, -.14, -.21, -.18), (.40, -.22, -.18, -.17)], .070, W, .75, .4)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.118, .088, .095], N), ball("bridge", [0, .024, -.030], [.090, .055, .09], N, blend=.015), ball("nostril", [.032, .002, .036], [.032, .026, .04], "#080505", mode="sub", **m_), box("cleft", [0, -.03, .045], [.008, .06, .03], "#080505", mode="sub")], at=[0, -.012, .945])]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .045
    tp = [(0, .640, -.375, .042), (0, .610, -.450, .056), (.006, .500, -.510, .068), (.012, .385, -.535, .066), (.018, .285, -.535, .046), (.022, .215, -.520, .016)]
    tail = [spl("tail", tp, G, .03)]
    base = [*core, *neck, *legs]; coat = [*base, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    # dark saddle and tail end
    sad = patches("saddle", [*core, *neck, *[x for x in legs if any(k in x["name"] for k in ("thigh", "blade"))]], [spl("top", [(0, .84, .33, .080), (0, .775, .20, .118), (0, .755, .04, .118), (0, .745, -.12, .112), (0, .735, -.26, .104), (0, .69, -.40, .075)], D), *[{**x, **m_} for x in locks([(.098, .690, .215, (26, 0, 12)), (.108, .672, .115, (26, 0, 10)), (.106, .664, .010, (26, 0, 10)), (.100, .664, -.095, (26, 0, 10)), (.094, .660, -.200, (26, 0, 10))], .10, .145, .100, D)]], D, .007, blend=.030)
    tipd = [spl("tail_end", [(.012, .385, -.538, .040), (.016, .320, -.542, .058), (.020, .245, -.535, .046), (.024, .170, -.515, .014)], D, 0), *[spl(f"tail_lock{i}", [(.014+x*.6, .395, -.538+z*.6, .016), (.016+x, .345, -.540+z, .022), (.020+x*.9, .270, -.538+z*.9, .018), (.022+x*.5, .205, -.528+z*.5, .0101)], D, .010) for i, (x, z) in enumerate(((.045, .01), (-.045, .01), (.02, -.05), (-.02, -.05), (0, .045)))]]
    for sg in (1, -1):
        v = side(sg); j = .012*sg
        tf += soft(f"ruff{sg}", F, v, [(.385+j, .755, -.075, -.115), (.300+j, .760, -.085, -.120), (.410, .660, -.070, -.120), (.315-j, .650, -.080, -.125), (.220+j, .640, -.080, -.120)], .040, G, .55, .5)
        tf += soft(f"flank{sg}", F, v, [(.09+j, .56, -.085, -.10), (-.03-j, .58, -.085, -.09), (-.14+j, .60, -.085, -.09)], .036, G, .18, .7)
        tf += soft(f"ham{sg}", F, v, [(-.350, .585, -.035, -.105), (-.340, .490, -.030, -.095)], .032, G, .60)
        tf += soft(f"elbow{sg}", F, v, [(.125+(.012 if sg > 0 else -.008), .455, -.055, -.075)], .028, G, .7)
        tw += soft(f"belly{sg}", F, v, [(z+j, y, -.090, -.022) for z, y in ((.08, .385), (-.01, .402))], .026, W, .5)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1))
    tf += soft("tailtuft", F, tt, [(.22, 0, .22, 5), (.30, 62, .22, -6), (.30, -62, .22, 6), (.36, 180, .20, 0)], .032, G, .35, .6)
    tf += soft("nape", F, back, [(-.045, .80, -.02, -.10), (.055, .80, .02, -.10)], .036, D, .4)
    # pale: chest bib, belly, legs, all proud of the same skin with pointed borders
    low = lambda q: [x for x in legs if x["name"][:2] == q and not any(k in x["name"] for k in ("blade", "point", "thigh"))]
    white = [patches("bib", [*core, *neck, *[x for x in legs if "point" in x["name"]]], [ball("throat", [.01, .66, .56], [.20, .30, .22], W), ball("chest", [0, .53, .42], [.20, .30, .20], W), spl("under", [(0, .40, .32, .075), (0, .335, .16, .080), (0, .365, -.02, .075), (0, .44, -.20, .070)], W), *locks([(.085, .52, .40, 14), (-.085, .52, .40, -14), (.065, .43, .38, 10), (-.065, .43, .38, -10), (.10, .62, .47, 10), (-.09, .62, .47, -10)], .060, .17, .16, W)], W, .007, blend=.012)]
    for q, sg, y, p0, p1 in (("fl", 1, .335, JJ["fl"]["elb"], JJ["fl"]["wri"]), ("fr", -1, .335, JJ["fr"]["elb"], JJ["fr"]["wri"]), ("hl", 1, .325, JJ["hl"]["sti"], JJ["hl"]["hock"]), ("hr", -1, .325, JJ["hr"]["sti"], JJ["hr"]["hock"])):
        p0, p1 = V(p0), V(p1); d = unit(p1-p0); c = p0+(p1-p0)*(p0[1]-y)/(p0[1]-p1[1]); M = basis(-d, (0, 0, 1)); rr = .034 if q[0] == "f" else .044
        cone = [box("s", R(c+d*.2), [.20, .40, .20], W, rotate=euler(M)), box("foot", [c[0], .10, p1[2]+.02], [.14, .24, .32], W), *[ball(f"lock{i}", R(c+M@V(rr*math.sin(a), .004*(-1)**i, rr*math.cos(a))), [.040, .115, .040], W, rotate=euler(M)) for i, a in enumerate(np.radians([20, 80, 140, 200, 260, 320]))]]
        white.append(patches("leg_"+q, low(q), cone, W, .006, blend=.010))
    WF = B.Hide([*coat, *white[:1]]); white += soft("tuft", WF, front, [(-.075, .640, -.004, -.115), (.085, .640, .004, -.115), (.005, .620, .004, -.125), (-.050, .520, .004, -.110), (.055, .520, -.004, -.110), (.002, .490, 0, -.105)], .040, W, .55, .45)
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", h.coat[len(mass):], blend=.004), *tf]), sad, *tipd], .85), ("Fur_white", [grp("white", [*white, *tw]), H("Face", [*faceW, *ruffW])], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"wolf", "c02", "Grey wolf standing, calm, the head carried just above the line of the back and a little turned. Mass: narrow deep chest, tucked belly, straight back; blended muscles over true joints on long legs (shoulder blade, elbow, wrist; thigh, stifle, hock); head a wedge with a flat brow, long muzzle and upright ears. Cut: ears, lids, lips, nostrils. Added: dark saddle, pale bib, belly, legs and cheeks as proud patches of the body's own surface with pointed borders; large tufts for ruff, flank, elbow and thigh; bushy hanging tail. Mirror: head; the legs stride.",
               "wolf", ["timber wolf", "grey wolf"], ["forest", "mountain"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"wolf", "c02", V(at)+rot(ro)@(V(0, .20, .30)*ln), .55*ln, 1, facing(ro))


# ================================================================ pig
def pig():
    from he22 import leg, hleg, gather
    C, C2, SN, IN, HF, CR = "#efb1a5", "#e39f93", "#e08f86", "#dc958a", "#6b5346", "#d8958a"
    core = B.trunk([(.505, .30, .175), (.490, .12, .212), (.480, -.08, .220), (.492, -.28, .208), (.515, -.42, .160)], [(.640, .26, .098), (.660, .06, .100), (.668, -.14, .100), (.645, -.34, .100), (.575, -.465, .080)], C, [(.385, .24, .118), (.360, .05, .135), (.355, -.14, .132), (.405, -.30, .100)], C, .06)
    hf = dict(r=.044, h=.052, horn=HF, cloven=True, turn=6)
    fl, fr = (B.foreleg("f"+q, leg((sg*.095, .640, .17), (sg*.152, .470, .315), (sg*.158, .325, .200), (sg*.142, .180, .222+dz), (sg*.140, .080, .220+dz), (sg*.143, 0, .254+dz)), .062, C, C, hf) for q, sg, dz in (("l", 1, .030), ("r", -1, -.030)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.110, .600, -.27), (sg*.085, .500, -.475), (sg*.165, .365, -.255+dz*.3), (sg*.135, .200, -.430+dz), (sg*.133, .085, -.412+dz), (sg*.137, 0, -.372+dz)), .066, C, C, hf) for q, sg, dz in (("l", 1, -.040), ("r", -1, .040)))
    legs, horn = gather(fl, fr, hl, hr)
    for x in legs:                                     # pigs stand on thick straight shanks
        if x["name"].endswith(("_cannon", "_pastern", "_gaskin")): x["points"] = [[*p[:3], round(p[3]*(1.12 if "gaskin" in x["name"] else 1.24), 4)] for p in x["points"]]
    for q, sg, dz in (("l", 1, .030), ("r", -1, -.030)): legs.append(spl("thick"+q, [(sg*.156, .330, .220+dz*.3, .062), (sg*.147, .235, .226+dz*.7, .050), (sg*.141, .150, .222+dz, .044), (sg*.140, .080, .224+dz, .040)], C, .025))
    for q, sg, dz in (("l", 1, -.040), ("r", -1, .040)): legs.append(spl("thickh"+q, [(sg*.158, .330, -.310+dz*.5, .072), (sg*.142, .245, -.380+dz*.8, .052), (sg*.134, .160, -.418+dz, .042), (sg*.133, .085, -.408+dz, .039)], C, .025))
    at, ro, ln = (.012, .580, .330), (13, 13, -2), .400
    neck = [spl("neck", [(0, .540, .24, .185), (.005, .555, .335, .150)], C, .07), spl("crest", [(0, .640, .20, .105), (.006, .655, .31, .092)], C, .06), ball("jowl", [.006, .440, .375], [.25, .18, .20], C, blend=.05), *[ball(f"ham{sg}", [sg*.115, .495, -.360], [.225, .33, .30], C, blend=.06) for sg in (1, -1)]]
    h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .20], [.62, .56, .62], C), ball("cheek", [.185, -.120, .24], [.36, .46, .50], C, blend=.09, **m_), ball("brow", [.135, .165, .385], [.22, .15, .26], C, blend=.06, **m_),
           spl("snout", [(0, -.010, .40, .205), (0, -.065, .62, .158), (0, -.085, .86, .138)], C, .07), spl("jaw", [(0, -.225, .28, .150), (0, -.250, .52, .098), (0, -.232, .755, .066)], C, .035), ball("lipcheek", [.110, -.135, .60], [.17, .17, .34], C, blend=.05, **m_))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.185, .095, .47), 44, 4, .060, .046, .040, 4, "#6b4a35", C, "#8a4a45", (.90, .92), .010, face=.35)
    hF = B.Hide(mass); top = look((0, .1, .5), 0, 55)
    ears = lambda tw: [spl("shell", [(0, -.06, -.01, .115), (0, .08, -.015, .158), (0, .215, -.010, .160), (.004, .335, .030, .122), (.010, .400, .105, .076), (.016, .395, .185, .026)], C), spl("cup", [(0, .02, .130, .080), (0, .10, .128, .126), (0, .200, .124, .128), (.004, .290, .130, .092), (.010, .325, .160, .050), (.014, .330, .200, .018)], IN, .014, mode="sub"), box("back", [0, .2, -.38], [1, 1.6, .52], C, mode="sub", blend=.03)]
    h.coat += [*ec, grp("ear", ears(0), at=[.215, .235, .130], rotate=[-2, 24, -26], blend=.045, **m_)]
    deep = [line("smile", hF, side(), [(.800, -.175), (.70, -.190), (.58, -.194), (.48, -.176), (.415, -.125)], .0125, "#8a4a45", .018, 11, **m_)]
    deep += [line(f"wrinkle{i}", hF, top, [(-x, y+.012), (0, y-.012), (x, y+.012)], .014, C2, .008, 7) for i, (x, y) in enumerate(((.082, -.125), (.082, -.195)))]
    disc = grp("disc", [S("cylinder", "pad", [0, 0, 0], [.335, .110, .285], SN, axis="z", round=.55), ball("face", [0, 0, .030], [.300, .250, .085], SN, blend=.015), S("cylinder", "rim", [0, 0, -.038], [.345, .035, .295], C, axis="z", round=.8, blend=.012), ball("nostril", [.062, .004, .075], [.062, .094, .105], "#8d4b47", mode="sub", rotate=[0, 0, -10], blend=.010, **m_), spl("cleft", [(0, .115, .062, .010), (0, .06, .078, .012), (0, .02, .080, .010)], CR, .010, mode="sub")], at=[0, -.078, .975], rotate=[-7, 0, 0], blend=.012)
    h.coat.append(disc); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    # tail: one and a half turns of a corkscrew
    tl = [(0, .600, -.490, .021), (0, .628, -.535, .017)]+[(.030*math.sin(a), .628+.034*math.cos(a)-.034+.034*1.0, -.548-.0105*a, r) for a, r in zip(np.linspace(0, 2*math.pi*1.45, 12), np.linspace(.0150, .0102, 12))]
    tail = [spl("tail", tl, C2, .015)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fold = []
    g = lambda n, v, pts, w, dp, bl=2.0: line(n, F, v, pts, w, C, dp, 8, blend=w*bl)
    ridge = lambda n, v, pts, w: B.lay(n, F, v, pts, [w*q for q in ((.6, 1, 1, .6) if len(pts) == 4 else (.6, 1, .6))], [-w*q for q in ((.75, .62, .62, .75) if len(pts) == 4 else (.75, .62, .75))], C, w*1.1)
    for n, sg, d, e in (("l", 1, .03, -.04), ("r", -1, -.03, .04)):
        v = side(sg)
        fold += [ridge(n+"_neck1", v, [(.285, .690), (.300, .610), (.292, .515), (.255, .430)], .030), ridge(n+"_neck2", v, [(.215, .670), (.225, .600), (.210, .520)], .026), g(n+"_elbow", v, [(.085, .440), (.095, .375), (.135, .318), (.195, .290)], .015, .016), g(n+"_ham", v, [(-.130, .530), (-.120, .440), (-.150, .360), (-.215, .305)], .018, .017)]
    fold += [g("ham_line", back, [(0, .52), (0, .44), (0, .36)], .013, .016)]
    animal_out(AN+"pig", "c02", "Pink pig standing, the head low and a little turned. Mass: one long heavy barrel with a level back and hanging belly, thick hams and shoulders, short legs on true joints; head a deep wedge with heavy cheeks. Cut: cloven hooves, nostrils, lids, ears, smile, soft folds behind the jowl, round elbow and ham and across the snout. Added: snout disc with its rim, ears that rise and fold forward, a corkscrew tail. Mirror: head; the legs stride.",
               "pig", ["hog", "sow", "swine", "piggy", "boar"], ["farm"], [("Pork", inflate(core, -.030, "#d9857c"), .6), ("Skin_pink", [grp("coat", [*coat, *fold, H("Lines", cuts(deep), mode="sub", blend=.003), H("Head", h.coat[len(mass):], blend=.006), *tail])], .6), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Pork": "pork", "Skin_pink": FUR("skin"), "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"pig", "c02", V(at)+rot(ro)@(V(0, .20, .26)*ln), .64*ln, 1, facing(ro))


# ================================================================ shark
def shark():
    G, G2, W, W2, GU, ST, IV = "#8296a6", "#6c8091", "#ebeae3", "#d5d5cf", "#a8605f", "#a19d95", "#f6f2e4"
    yb = .62; rows_ = [(1.310, .050, .046, .050), (1.225, .038, .100, .105), (1.06, .012, .168, .172), (.82, .0, .236, .226), (.50, .0, .296, .268), (.18, .0, .312, .280), (-.14, .004, .282, .248), (-.46, .012, .212, .184), (-.74, .022, .140, .124), (-.96, .030, .088, .084), (-1.13, .034, .060, .062)]
    def body(c, g=0): return [spl(f"body{i}", [(0, yb+m+f*max(0, h-w*.92), z, w*(1 if f == 0 else .92)+g) for z, m, h, w in rows_], c, .10 if i else 0) for i, f in enumerate((0, 1, -1))]
    jaw = [spl("jaw", [(0, yb-.120, .70, .150), (0, yb-.170, .86, .122), (0, yb-.184, 1.020, .088), (0, yb-.186, 1.135, .058)], G, .035), spl("jaw_side", [(.09, yb-.130, .74, .110), (.078, yb-.168, .89, .086), (.040, yb-.182, 1.08, .060)], G, .035, **m_)]
    base = [*body(G), *jaw]; F = B.Hide(base); s1 = side(1)
    # the mouth: one flat lens under the snout, its corners higher than the front
    mo, tilt, hx, hy, hz = V(0, yb-.102, .930), 7, .42, .056, .330
    gape = lambda c: ball("gape", R(mo), [2*hx, 2*hy, 2*hz], c, rotate=[tilt, 0, 0], mode="sub", blend=.008)
    teeth, Mt = [], rot((tilt, 0, 0))
    for up in (1, -1):
        for i in range(-11, 12):
            a = math.radians((i+(0 if up > 0 else .5))*10.4)
            if abs(a) > math.radians(113): continue
            d = Mt@V(math.sin(a), 0, math.cos(a)); h = hy*.8
            for _ in range(4):                        # the edge of its own jaw at the height of the gum
                lo, hi = 0, .6; g = Mt@V(0, up*(h+.012), 0)
                for _ in range(30): q = (lo+hi)/2; lo, hi = (q, hi) if F((mo+g+d*q)[None])[0] < 0 else (lo, q)
                p = d*(lo-.024); l = Mt.T@p; t = 1-(l[0]/hx)**2-(l[2]/hz)**2; h = hy*math.sqrt(max(.0, t))
            if t <= .03: continue
            f = (1, .90)[i % 2]*(1-.42*abs(a/1.97)**2)*(1 if up > 0 else .86); H = .060*f; w = .046*f
            M = Mt@basis((0, -up, 0), (math.sin(a), 0, math.cos(a))); teeth.append({"name": f"tooth{'ud'[up < 0]}{i}", "brush": "prism", "at": R(mo+p+Mt@V(0, up*(h+.012-H*.5), 0)), "size": R([w, H, .019]), "color": IV, "round": 0, "blend": 0, "rotate": euler(M)})
    palate = [ball("lining", R(mo+V(0, 0, -.03)), [.36, .15, .40], GU)]
    fins = [fin("dorsal", (.33, .84), (-.150, 1.245), (-.20, .86), .048, G, .07, .10, blend=.045), fin("dorsal2", (-.64, .735), (-.835, .865), (-.80, .735), .020, G, .06, .10, blend=.02), fin("anal", (-.70, .530), (-.895, .415), (-.86, .535), .020, G, .06, .10, blend=.02),
            fin("tail_up", (-1.00, .660), (-1.450, 1.150), (-1.23, .640), .036, G, .11, .10, blend=.03), fin("tail_low", (-1.00, .650), (-1.350, .260), (-1.23, .670), .036, G, .11, .10, blend=.03),
            ball("keel", [.050, yb+.035, -1.02], [.075, .034, .34], G, blend=.03, **m_)]
    pect = fin("pectoral", (.17, -.02), (-.285, .510), (-.170, -.02), .044, G2, .11, .07, at=[.185, yb-.150, .400], rotate=[0, 0, -119], blend=.03, **m_)
    pelv = fin("pelvic", (.09, -.02), (-.110, .170), (-.075, -.02), .024, G2, .07, .08, at=[.085, yb-.155, -.420], rotate=[0, 0, -140], blend=.02, **m_)
    # white underside: the body's own skin, its border a slow wave that climbs behind the mouth and behind the fins
    wave = [(1.40, .010), (1.20, -.010), (1.02, -.020), (.86, -.022), (.66, -.075), (.46, -.120), (.24, -.075), (.02, -.110), (-.20, -.105), (-.42, -.045), (-.62, -.050), (-.82, -.015), (-1.00, -.020), (-1.10, -.060)]
    low = grp("where", [spl("w", [(0, yb+y-.60, z, .60) for z, y in wave[i:i+5]], W, .02) if False else spl(f"w{i}", [(0, yb+y-.60, z, .60) for z, y in wave], W) for i in (0,)])
    white = patches("belly", base, [low["children"][0]], W, .009)
    slit = lambda k: [line(f"gill{i}", F, s1, [(.590-.052*i, yb+.135-.004*i), (.560-.052*i, yb+.045), (.565-.052*i, yb-.055), (.600-.052*i, yb-.135+.006*i)], .0145, "#46545f", .021*k, 9, **m_) for i in range(5)]
    nost = [ball("nostril", R(F.hits([look((.05, yb+.0, 1.20), 38, -12)(0, 0)])[0][0]), [.040, .016, .030], "#46545f", mode="sub", rotate=[0, 30, 14], **m_)]
    P, N = F.hits([look((.10, yb+.062, 1.065), 74, 8)(0, 0)]); P, N = P[0], N[0]; Me = np.column_stack([np.cross(unit(V(0, 1, 0)-N*N[1]), N), unit(V(0, 1, 0)-N*N[1]), N]); E = lambda k, **w: put("eye", Me, P, k, **m_, **w)
    rim = E([S("cylinder", "ring", [0, 0, -.004], [.088, .034, .082], G2, axis="z", round=.8), S("cylinder", "hole", [0, 0, .02], [.066, .06, .060], "#2b343b", axis="z", mode="sub")], blend=.012)
    eyes = [E([ball("ball", [0, 0, -.010], [.068, .062, .052], "#131619"), ball("light", [.011, .014, .012], [.013, .013, .009], "#f2f5f7")])]
    lip = [B.lay("upper_lip", F, s1, [(.80, yb-.012), (.90, yb-.030), (1.00, yb-.046), (1.08, yb-.058)], [.012, .018, .018, .012], -.008, W, .014, **m_)]
    # stone: a low rock whose top takes the belly
    rock = [B.boulder("rock", (0, 0, .06), (.66, .40, .92), ST, cuts=16, seed=5, soft=.012, c2="#8f8b84"), *[{**x, "mode": "sub"} for x in body(ST, .002)]]
    Ls = [("Fish", [*inflate(body(G), -.045, "#e09a8c"), *[gape(GU)]], .6), ("Skin_grey", [grp("grey", [*base, *fins, pect, pelv, gape(GU), *slit(1), *nost, rim])], .4), ("Skin_white", [grp("white", [white, gape(GU), *slit(1), *nost]), ], .4), ("Skin_gums", palate, .5), ("Ivory_teeth", teeth, .3), ("Obsidian_eyes", eyes, .08), ("Stone_base", [grp("base", rock)], .85)]
    animal_out(AN+"shark", "c02", "A white shark on a rock that takes its belly. Mass: one spindle body of oval section with a pointed snout and a narrow tail root. Cut: the mouth as one flat lens under the snout, its corners raised to a grin, five gill slits, nostrils. Added: two rows of flat triangular teeth, fins as flat lenses with a bulging front and a hollow rear edge, crescent tail with side keels, calm dark eyes in a low ring, the white underside as a proud skin with a waving border. Mirror: everything but the fins on the middle line.",
               "shark", ["great white"], ["harbour"], Ls, {"Fish": "fish", "Skin_grey": FUR("skin"), "Skin_white": FUR("skin"), "Skin_gums": "skin", "Ivory_teeth": "ivory", "Obsidian_eyes": "obsidian", "Stone_base": "stone"})
    head_spot(AN+"shark", "c02", (0, yb+.115, 1.02), .32)


# ================================================================ turtle (drawn in units of 10 cm)
def turtle():
    G, G2, GL, PL, PL2, RIM, GR, BE, PA = "#93a062", "#7c8a50", "#59653a", "#96803f", "#a48d4a", "#86713a", "#514525", "#cdb878", "#ddd0a0"
    y0 = 1.02
    dome = lambda c, g=0: [ball("front", [0, y0-.18, .42], R(V(5.10, 3.60, 5.10)+2*g), c), ball("rear", [0, y0-.18, -1.05], R(V(3.50, 2.90, 4.60)+2*g), c, blend=.9)]
    D = B.Hide(dome(PL)); flat_ = lambda c, y=y0-.02: box("flat", [0, y+3, 0], [12, 6, 12], c, mode="intersect")
    ha, xa, xb = [2.42, 1.32, .16, -1.00, -2.12], [1.02, 1.12, 1.10, .98, .80], [1.95, .74, .78, .74, .60, 1.08]; hb = [3.33, 1.92, .74, -.44, -1.58, -3.45]
    def shrink(pts, g):
        """The same convex outline, every edge g further in."""
        P = [V(p) for p in pts]; n = len(P); cen = sum(P)/n; L_ = []
        for i in range(n):
            a, b = P[i], P[(i+1) % n]; d = unit(b-a); nr = V(-d[1], d[0]); nr = nr if nr@(cen-a) > 0 else -nr; L_.append((a+nr*g, d))
        out = []
        for i in range(n): (p, d), (q, e) = L_[i-1], L_[i]; t = np.linalg.solve(np.column_stack([d, -e]), q-p); out.append(tuple(p+d*t[0]))
        return out
    def plate(n, pts, c, **k):
        pts = shrink(pts, .045); cen = sum(V(p) for p in pts)/len(pts); kids = [*dome(c, .10), ]
        for i in range(len(pts)):
            a, b = V(pts[i]), V(pts[(i+1) % len(pts)]); d = unit(b-a); nr = V(-d[1], d[0]); nr = -nr if nr@(cen-a) > 0 else nr; m = (a+b)/2+nr*4
            kids.append(box(f"edge{i}", R([m[0], y0+2, m[1]]), [8, 9, 14], c, mode="sub", rotate=[0, round(-math.degrees(math.atan2(nr[1], nr[0])), 3), 0], blend=.10))
        return grp(n, kids, **k)
    shell = [grp("dome", dome(GR))]
    for i in range(5): shell.append(plate(f"back{i}", [(xb[i], hb[i]), (xa[i], ha[i]), (xb[i+1], hb[i+1]), (-xb[i+1], hb[i+1]), (-xa[i], ha[i]), (-xb[i], hb[i])], (PL, PL2)[i % 2]))
    for i in range(4): shell.append(grp(f"side{i}", [plate("p", [(xa[i], ha[i]), (xb[i+1], hb[i+1]), (xa[i+1], ha[i+1]), *([(1.18, -3.92), (3.6, -3.92)] if i == 3 else [(3.6, ha[i+1]*1.22-.10)]), (3.6, 4.94 if i == 0 else ha[i]*1.22-.10)], (PL2, PL)[i % 2])], **m_))
    # rim: twelve plates a side, each lying on the edge of the dome and overlapping the next a little less than its own length
    def edge(a, y=y0+.05):
        d = V(math.sin(a), 0, math.cos(a)); lo, hi = 0, 6
        for _ in range(36): q = (lo+hi)/2; lo, hi = (q, hi) if D((V(0, y, -.3)+d*q)[None])[0] < 0 else (lo, q)
        return V(0, y, -.3)+d*lo
    fine_ = np.linspace(0, math.pi, 400); E_ = np.array([edge(a) for a in fine_]); O_ = np.gradient(E_, axis=0); O_ = np.stack([-O_[:, 2], 0*O_[:, 0], O_[:, 0]], 1); O_ /= np.linalg.norm(O_, axis=1)[:, None]; O_ *= np.sign((O_*(E_-V(0, y0, -.3))).sum(1))[:, None]; E_ = E_+O_*.40; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]; N_ = 12; rim = []
    for i in range(N_):
        t0, t1 = L_[-1]*i/N_, L_[-1]*(i+1)/N_; g = lambda t: V(*[np.interp(t, L_, E_[:, k]) for k in range(3)]); a, b = g(t0), g(t1); tan = unit(b-a); out = unit(np.cross(V(0, 1, 0), tan)); out = out if out@((a+b)/2-V(0, y0, -.3)) > 0 else -out
        w = .92-.10*math.cos(2*math.pi*i/N_); M = basis(unit(V(0, 1, 0)*.93+out*.36), out); rim.append(put(f"rim{i}", M, (a+b)/2-out*.26+V(0, -.10, 0), [box("plate", [0, 0, 0], [np.linalg.norm(b-a)-.030, .30, w], (RIM, "#907a40")[i % 2], round=.55)], **m_))
    plast = [grp("plastron", [ball("belly", [0, .72, .10], [4.30, 1.44, 5.30], PA), box("ground", [0, -2, 0], [12, 4, 12], PA, mode="sub"), box("mid", [0, .3, 0], [.02, 2, 8], "#b3a674", mode="seam", blend=.03), *[box(f"cross{i}", [0, .3, z], [8, 2, .02], "#b3a674", mode="seam", blend=.03) for i, z in enumerate((1.5, .4, -.7))]])]
    # soft parts
    trunk = [ball("trunk", [0, .82, .05], [4.3, 1.10, 5.4], G)]
    neck = [spl("neck", [(0, .92, 1.9, .66), (.01, 1.10, 2.75, .62), (.04, 1.42, 3.45, .56), (.07, 1.66, 3.90, .50)], G, .2)]
    at, ro, ln = (.075, 1.735, 3.62), (7, 13, -3), 1.62; h = B.Head(G)
    h.mass(ball("skull", [0, .015, .36], [.70, .62, .82], G), ball("cheek", [.150, -.090, .36], [.36, .38, .54], G, blend=.07, **m_), ball("brow", [.150, .130, .53], [.24, .17, .34], G, blend=.06, **m_),
           spl("beak", [(0, -.005, .56, .235), (0, -.050, .74, .170), (0, -.110, .875, .098), (0, -.160, .905, .060)], G, .05), spl("jaw", [(0, -.180, .34, .185), (0, -.220, .58, .140), (0, -.225, .765, .085)], G, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.21, .055, .60), 56, 3, .108, .080, .062, -6, "#4d3a20", G, "#4a5230", (.92, .95), .010, face=.12)
    beak = [patches("beak", mass, [ball("b", [0, -.10, .93], [.62, .40, .46], BE), ball("j", [0, -.27, .80], [.50, .22, .44], BE)], BE, .012, blend=.02)]
    bF = B.Hide(bigger(mass, .010)); mouth = lambda F_, w: line("mouth", F_, side(), [(.900, -.172), (.82, -.165), (.70, -.150), (.56, -.143), (.46, -.138), (.38, -.112)], w, "#4c4a2c", w*1.5, 11, **m_); nost = ball("nostril", R(hF.hits([look((.04, .0, .8), 18, 12)(0, 0)])[0][0]), [.030, .026, .05], "#4c4a2c", mode="sub", **m_)
    top = look((0, .10, .36), 0, 78); ck = look((.2, -.02, .36), 84, 6)
    scale = [line("s_front", hF, top, [(0, .32), (0, .24), (0, .165)], .010, GL, .011, 5), line("s_back", hF, top, [(0, -.155), (0, -.27), (0, -.38)], .010, GL, .011, 6), *[line(f"s{i}", hF, top, p, .010, GL, .011, 8, **m_) for i, p in enumerate(([(0, .165), (.060, .135), (.120, .05)], [(.120, .05), (.125, -.04), (.075, -.125), (0, -.155)], [(.060, .135), (.120, .215)], [(.120, .05), (.215, .045)], [(.085, -.115), (.165, -.175), (.200, -.27), (.195, -.38)], [(.165, -.175), (.250, -.150)]))],
             *[line(f"c{i}", hF, ck, p, .010, GL, .011, 8, **m_) for i, p in enumerate(([(.050, .150), (.035, .06), (.060, -.04), (.115, -.115)], [(.040, .045), (.12, .035), (.20, .055)]))]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .18
    limbs, blades = [], []
    for q, sg, sp, fw, root in (("L", 1, (.84, -.150, -.30), (.42, 0, 1), (1.80, .64, 1.75)), ("R", -1, (-.90, -.150, -.06), (-.18, 0, 1), (-1.80, .64, 1.75))):
        M = basis(sp, fw); mir = 1 if sg > 0 else -1; blades.append(put("flipper"+q, M, root, [fin("blade", (.74, .10), (-1.05, 3.05), (-.52, .10), .185, G, .17, .07)], blend=.12))
        limbs.append(spl("shoulder"+q, [(sg*1.0, .66, 1.75, .50), R([*(V(root)+M@V(0, .15, .10)), .34]), R([*(V(root)+M@V(0, .85, .16)), .245]), R([*(V(root)+M@V(0, 1.7, .02)), .18])], G, .22))
    for q, sg, a, b in (("L", 1, (1.15, .62, -2.35), (2.25, .17, -3.55)), ("R", -1, (-1.15, .62, -2.35), (-2.45, .17, -3.25))): limbs += [spl("hip"+q, [(sg*.8, .70, -1.9, .50), (*a, .40), R([*(V(a)*.5+V(b)*.5), .25])], G, .2), B.muscle("paddle"+q, V(a)*.62+V(b)*.38, b, .30, .98, G, .14, out=(0, 1, 0), long=1.45)]
    tail = [spl("tail", [(0, .62, -2.5, .34), (0, .40, -3.1, .22), (0, .22, -3.65, .10)], G, .15)]
    coat = [*trunk, *neck, *sk, *limbs, *blades, *tail]; F = B.Hide(coat); scutes = []
    for q, sg, sp, fw, root in (("L", 1, (.84, -.150, -.30), (.42, 0, 1), (1.80, .64, 1.75)), ("R", -1, (-.90, -.150, -.06), (-.18, 0, 1), (-1.80, .64, 1.75))):
        M = basis(sp, fw); w = lambda u, v: tuple((V(root)+M@V(0, v, u))[[0, 2]])
        lead = lambda v: float(np.interp(v, (.1, .8, 1.5, 2.2, 2.7, 3.0), (.74, .72, .50, .02, -.48, -.90))); trail = lambda v: float(np.interp(v, (.1, 1.0, 2.0, 3.0), (-.52, -.55, -.72, -1.05)))
        mid = lambda v: lead(v)*.52+trail(v)*.48
        scutes.append(line("edge"+q, F, over, [w(mid(v), v) for v in (.55, 1.1, 1.7, 2.25, 2.7)], .034, GL, .040, 12))
        scutes += [line(f"plate{q}{i}", F, over, [w(mid(v), v), w(lead(v+.10)-.03, v+.10)], .030, GL, .034, 5) for i, v in enumerate((.75, 1.15, 1.55, 1.92, 2.26, 2.56))]
        scutes += [line(f"small{q}{i}", F, over, [w(mid(v), v), w(trail(v+.12)+.05, v+.12)], .028, GL, .030, 5) for i, v in enumerate((.95, 1.42, 1.88, 2.32))]
    fl = box("ground", [0, -2, 0], [16, 4, 16], G, mode="sub")
    Ls = [("Meat", [ball("meat", [0, 1.02, .1], [3.6, 1.3, 4.4], "#a8443c")], .6), ("Skin_green", [grp("skin", [*coat, *scutes, H("Lines", cuts([*scale, mouth(hF, .017), nost]), mode="sub", blend=.02), H("Eyelids", ec, blend=.02), fl])], .55), ("Horn_shell", [grp("shell", [grp("carapace", [*shell, flat_(GR)]), *rim]), *plast], .4), ("Horn_beak", [H("Beak", [*beak, mouth(bF, .013), nost])], .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    animal_out(AN+"turtle", "c02", "Sea turtle resting on its belly, the head raised and a little turned, long front flippers spread. Drawn in units of 10 cm inside a shrunk group. Mass: a low dome that narrows to the back, flat belly plate, thick neck, head with a hooked beak, flippers as flat lenses with a bulging front edge. Added: five back plates and four a side, each the dome's own surface a little higher and cut out by its straight edges, twelve rim plates a side. Cut: mouth, lids, lines between the scales of head and flippers. Mirror: shell and head; the flippers differ.",
               "turtle", ["sea turtle", "terrapin"], ["harbour"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Horn_shell": "horn", "Horn_beak": "horn", "Obsidian_eyes": "obsidian"}, .1)
    head_spot(AN+"turtle", "c02", V(at)+rot(ro)@(V(0, .17, .38)*ln), .66*ln, .1, facing(ro))


# ================================================================ rat (drawn in units of 5 cm)
def rat():
    C, C2, PA, SK, SK2, SD, CL = "#a3835f", "#8b6d4d", "#d3c1a6", "#e6ac9f", "#d99a8e", "#b9756d", "#efe2d2"
    core = [spl("trunk", [(0, .800, .85, .470), (0, .845, .30, .585), (0, .855, -.45, .690), (0, .800, -1.20, .690), (0, .660, -1.80, .470)], C), spl("topline", [(0, 1.080, .55, .330), (0, 1.265, -.15, .380), (0, 1.300, -.80, .390), (0, 1.090, -1.45, .380)], C, .20)]
    neck = [spl("neck", [(0, .900, .60, .500), (.01, .985, 1.05, .440), (.02, 1.020, 1.35, .380)], C, .16)]
    legs, skin = [], []
    def digits(n, o, yaw, fan, r0, l, palm):
        """Thin hand or foot: palm, spread fingers with a knuckle, small pale claws."""
        k = [ball("palm", R(palm[0]), R(palm[1]), SK)]
        for i, (a, f, x) in enumerate(fan):
            d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); b = V(x, 0, palm[0][2]+palm[1][2]*.30); q = lambda t, y: b+d*l*f*t+V(0, y, 0)
            k.append(spl(f"finger{i}", [(*q(0, .075), r0), (*q(.42, .105), r0*.92), (*q(.78, .062), r0*.82), (*q(1, .045), r0*.62)], SK, .025)); k.append(spl(f"claw{i}", [(*q(.97, .050), r0*.50), (*q(1.22, .022), .0125)], CL, .004))
        return grp(n, k, at=R(o), rotate=[0, yaw, 0])
    for q, sg, dz in (("L", 1, .10), ("R", -1, -.10)):
        w = V(sg*.440, .205, 1.02+dz); e = V(sg*.560, .430, .55+dz*.4)
        legs += [B.muscle("shoulder"+q, (sg*.33, .98, .55), (sg*.53, .48, .60+dz*.3), .34, .62, C, .14, long=1.20), spl("fore"+q, [(*e, .185), (*(e*.55+w*.45), .150), (*w, .098)], C, .08)]
        skin += [spl("wrist"+q, [(*(w-V(0, -.03, .05)), .080), (*(w+V(0, -.10, .06)), .068)], SK, .02), digits("hand"+q, w+V(0, -.195, .10), sg*8, [(-34, .82, -.075), (-11, 1.0, -.030), (11, 1.0, .030), (34, .82, .075)], .043, .30, ((0, .085, 0), (.215, .115, .235)))]
        h = V(sg*.610, .110, -1.02-dz)
        legs += [B.muscle("haunch"+q, (sg*.36, 1.00, -1.30-dz*.5), (sg*.66, .46, -.72-dz*.7), .60, 1.10, C, .16, long=1.25), spl("shin"+q, [(sg*.64, .40, -.78-dz, .24), (sg*.63, .26, -1.00-dz, .155), (*h, .110)], C, .10)]
        skin += [spl("sole"+q, [(*(h+V(0, -.015, -.04)), .090), (*(h+V(sg*.03, -.030, .30)), .078), (*(h+V(sg*.07, -.030, .55)), .085)], SK, .02), digits("foot"+q, h+V(sg*.08, -.110, .62), sg*10, [(-30, .70, -.085), (-13, .98, -.045), (2, 1.05, 0), (17, .98, .045), (36, .72, .085)], .046, .36, ((0, .085, 0), (.250, .120, .270)))]
    at, ro, ln = (.022, 1.030, .985), (11, 12, -4), 1.62; h = B.Head(C)
    h.mass(ball("cranium", [0, .040, .27], [.56, .52, .66], C), ball("cheek", [.130, -.065, .30], [.30, .36, .44], C, blend=.07, **m_), ball("brow", [.115, .105, .47], [.18, .12, .24], C, blend=.06, **m_),
           spl("snout", [(0, -.010, .46, .200), (0, -.055, .66, .143), (0, -.085, .84, .092), (0, -.090, .925, .064)], C, .06), ball("lip", [.042, -.108, .865], [.112, .112, .180], C, blend=.03, **m_), spl("jaw", [(0, -.170, .38, .120), (0, -.182, .60, .076), (0, -.170, .765, .046)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.17, .070, .515), 58, 10, .062, .056, .052, 0, "#2c1912", C, "#57392a", (.98, .98), .008, face=.10)
    ear = lambda c, i, **w: grp("ear", [ball("shell", [0, .170, 0], [.330, .400, .095], c), ball("root", [0, -.010, -.01], [.150, .170, .110], c, blend=.05), ball("bowl", [0, .180, .062], [.262, .330, .125], i, mode="sub", blend=.012), ball("fold", [.030, .060, .030], [.055, .150, .050], c, blend=.02)], at=[.205, .215, .185], rotate=[-12, 38, -24], blend=.02, **m_, **w)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.092, .072, .070], SD), ball("nostril", [.026, -.004, .024], [.024, .022, .034], "#7a4440", mode="sub", **m_), box("cleft", [0, -.026, .03], [.008, .05, .03], "#7a4440", mode="sub")], at=[0, -.072, .982])]
    deep = [line("smile", hF, side(), [(.945, -.128), (.86, -.158), (.74, -.160), (.65, -.135)], .0095, "#6b4a3c", .014, 9, **m_), B.groove("philtrum", hF, front, [(0, -.10), (0, -.125), (0, -.150)], [.008, .009, .008], "#6b4a3c", .012), *[ball(f"whisker{i}", R(hF.hits([side()(z, y)])[0][0]), [.018]*3, "#6b4a3c", **m_) for i, (z, y) in enumerate(((.80, -.075), (.86, -.090), (.76, -.105), (.83, -.120)))]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .14
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg); j = .04*sg
        o = .10*sg; tf += [line(f"thigh{sg}", F, v, [(-1.18-o, 1.30), (-.66-o, 1.14), (-.36-o, .84), (-.40-o, .52)], .060, C, .052, 9, blend=.11), line(f"arm{sg}", F, v, [(.30+o*.5, 1.12), (.17+o*.5, .88), (.22+o*.5, .64), (.38+o*.5, .47)], .046, C, .040, 9, blend=.09)]
        tf += soft(f"haunch{sg}", F, v, [(-1.62, .66, -.12, -.30), (-1.40+j, .56, -.12, -.28)], .100, C, .30, .8)
    tf += soft("rump", F, back, [(-.16, .98, -.02, -.28), (.17, .96, .02, -.28)], .095, C, .22, .8)
    pale = [patches("belly", [*core, *neck], [ball("a", [0, .20, -.35], [1.10, .74, 2.6], PA), ball("chest", [0, .45, 1.20], [.70, .66, .90], PA), *[ball(f"lock{i}", [sg*x, y, z], [.18, .42, .24], PA, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.30, .66, 1.16, 16), (.40, .52, .30, 30), (.44, .50, -.05, 30), (.44, .50, -.42, 30)))]], PA, .022, blend=.05),
            H("Throat", [patches("chin", mass, [ball("under", [0, -.230, .56], [.30, .17, .84], PA), ball("tip", [0, -.150, .86], [.10, .075, .16], PA)], PA, .009, blend=.02)])]
    # tail: thick at the root, once round the right side of the body, ringed all the way
    tp = [(0, .600, -1.95, .195), (.04, .400, -2.36, .165), (.24, .205, -2.72, .148), (.62, .142, -2.86, .138), (1.02, .124, -2.62, .122), (1.24, .110, -2.12, .106), (1.31, .098, -1.52, .092), (1.29, .086, -.92, .078), (1.20, .074, -.36, .064), (1.06, .062, .12, .050), (.95, .052, .42, .034)]
    cv = curve(tp, 20); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); tail = [spl("tail", tp, SK2, .02)]; u, i = .34, 0
    while u < sl[-1]-.12:
        q, d = at_(u), unit(at_(u+.02)[:3]-at_(u-.02)[:3]); g = q[3]*.52; tail.append(rod(f"ring{i}", q[:3]-d*g*.5, q[:3]+d*g*.5, q[3]+.020-.008*u/sl[-1], SK2, round=.55)); u += q[3]*.98+.030; i += 1
    fl = box("ground", [0, -2, 0], [16, 4, 16], SK, mode="sub")
    Ls = [("Meat", inflate(core, -.11, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, H("Lines", cuts(deep), mode="sub"), H("Eyelids", ec, blend=.02), *tf])], .85), ("Fur_pale", pale, .85), ("Skin_ears_tail", [H("Face", [ear(SK, SK2), *nose]), grp("limbs", [*skin, *tail, fl])], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    animal_out(AN+"rat", "c02", "Brown rat on all fours, the back arched, the head forward and a little turned, its long tail laid close round the body. Drawn in units of 5 cm inside a shrunk group. Mass: pear-shaped trunk, heavy haunches, folded thin limbs, head a long wedge that ends in a pink nose. Bare skin is a layer of its own: large thin cupped ears, hands with four fingers, long feet with five toes, a tail of overlapping rings. Cut: ear bowls, lids, mouth, nostrils. Added: pale belly and throat with a tufted border, a few large tufts. Mirror: head; the legs stride.",
               "rat", ["pet rat"], ["garden"], Ls, {"Meat": "meat", "Fur_brown": FUR(), "Fur_pale": FUR(), "Skin_ears_tail": "skin", "Obsidian_eyes": "obsidian"}, .05)
    head_spot(AN+"rat", "c02", V(at)+rot(ro)@(V(0, .155, .33)*ln), .54*ln, .05, facing(ro))


# ================================================================ dress (drawn in decimetres)
def dress():
    C, CI, CD, W, WD = "#cf5a7c", "#a34361", "#983d59", "#f3eadb", "#cdbfa9"; t = .10; yw = 6.72
    torso = [*ovals("bodice", [(6.2, 1.30, .98, .0), (7.0, 1.32, 1.00, .0), (7.7, 1.50, 1.12, .03), (8.45, 1.70, 1.22, .06), (9.15, 1.62, 1.08, .02), (9.75, 1.42, .86, -.05)], C), spl("shoulder", [(.40, 10.42, -.12, .36), (.95, 10.32, -.12, .37), (1.45, 10.05, -.12, .36)], C, .28, **m_), ball("bust", [.72, 8.45, .72], [1.35, 1.25, 1.10], C, blend=.35, **m_), ball("blade", [.70, 9.0, -.55], [1.35, 1.6, .95], C, blend=.35, **m_)]
    # skirt: an oval cone with folds that start as small gathers under the band and open to the hem; the inside is the same surface, a cloth's thickness smaller
    g = np.random.default_rng(11); a0, b0, a1, b1 = 1.30, .99, 2.62, 1.98; q = lambda u: u*.72+.28*u*u; ax = lambda u: (a0+(a1-a0)*q(u), b0+(b1-b0)*q(u)); Y = lambda u: yw-u*(yw+.0)
    dd = .36; core = grp("cone", [{**lathe("half", [dd, yw/2, 0], [R([ax(u)[1]-.09-.44*u, Y(u)-yw/2]) for u in (1.08, 1, .8, .6, .4, .2, 0, -.05)], C), **m_}])
    folds, nf = [], 15
    for i in range(nf):
        th = 2*math.pi*(i+g.uniform(-.16, .16))/nf; k = g.uniform(.84, 1.16); sw = g.uniform(-.05, .05); pts = []
        for u, rr in ((-.02, .115), (.16, .150), (.42, .250), (.72, .370), (1.0, .465), (1.06, .480)):
            a, b = ax(u); rr = rr*(k if u > .1 else 1); w = th+sw*u; o = -rr*(.92-.42*min(1, u)); pts.append(((a+o)*math.sin(w), Y(u), (b+o)*math.cos(w), rr))
        folds.append(spl(f"fold{i}", pts, C, .16))
    for i in range(nf):                                   # short gathers between them, gone after a hand's width
        th = 2*math.pi*(i+.5+g.uniform(-.1, .1))/nf; l = g.uniform(.16, .30); folds.append(spl(f"gather{i}", [((ax(u)[0]-rr*.65-dp)*math.sin(th), Y(u), (ax(u)[1]-rr*.65-dp)*math.cos(th), rr) for u, rr, dp in ((-.02, .105, 0), (l*.5, .105, .0), (l, .070, .11))], C, .07))
    skirt_ = [core, *folds]; hem = lambda c, y=0.0: box("hem_cut", [0, y-5, 0], [20, 10, 20], c, mode="sub", blend=.02); top = box("top_cut", [0, yw+4.98, 0], [9, 10, 9], C, mode="sub")
    inner = [bigger([core], -t-.02, CI)[0], *bigger(folds[:nf], -t-.02, CI)]
    stitch_ = [box("hem_line", [0, .34, 0], [9, .012, 9], CD, mode="seam", blend=.022)]
    skirt_g = grp("Skirt", [*skirt_, *stitch_, {**grp("inside", inner), "mode": "sub"}, hem(C), top])
    # puff sleeves: gathered into the armhole and into the cuff
    sl_, cuffs, bores = [], [], []
    for sg in (1, -1):
        S0, E0 = V(sg*1.34, 9.72, -.08), V(sg*2.28, 8.78, .04); d = unit(E0-S0); ln = np.linalg.norm(E0-S0); M = basis(d, (0, 0, 1)); prof = [(-.12, .46), (.05, .60), (.28, .80), (.52, .88), (.76, .80), (.93, .60), (1.0, .50)]
        rad_ = lambda u: float(np.interp(u, [p[0] for p in prof], [p[1] for p in prof])); mid = (S0+E0)/2; pf = lambda e: [R([max(.02, rr-.085+e), (u-.5)*ln]) for u, rr in prof]
        kids = [put("core", M, mid, [lathe("puff", [0, 0, 0], pf(0), C)])]
        for i in range(13):
            th = 2*math.pi*(i+g.uniform(-.15, .15))/13; k = g.uniform(.85, 1.15); kids.append(spl(f"gather{i}", [(*(S0+d*ln*u+M@V(math.sin(th+tw)*(rad_(u)-rr*.55), 0, math.cos(th+tw)*(rad_(u)-rr*.55))), rr) for u, rr, tw in ((-.06, .085, 0), (.14, .120, .02), (.36, .150*k, .05), (.62, .150*k, .05), (.86, .115, .02), (1.0, .085, 0))], C, .075))
        sl_.append(grp("Sleeve"+"LR"[sg < 0], kids, blend=.03))
        cuffs.append(grp("Cuff"+"LR"[sg < 0], [rod("band", E0-d*.06, E0+d*.27, .605, W, round=.22), rod("line", E0+d*.035, E0+d*.045, .7, WD, mode="seam", blend=.016), rod("line2", E0+d*.175, E0+d*.185, .7, WD, mode="seam", blend=.016)]))
        bores += [put("bore", M, mid, [lathe("puff", [0, 0, 0], pf(-.09), CI)]), rod("open", E0-d*.3, E0+d*.8, .455, CI), rod("arm", S0-d*.55, S0+d*.4, .43, CI)]
    F = Cloth(torso); fr, bk = F.fr, F.bk
    hollow = {**grp("hollow", [*bigger(torso, -t, CI), *bores, box("waist", [0, 6.2, 0], [.1, .1, .1], CI)]), "mode": "sub"}
    nz, na, nb = .02, 1.02, .92                         # neck hole: an oval seen from above, deeper in front
    neck = lambda c, e=0: grp("neck_hole", [S("cylinder", "front", [0, 10.66, .95], [2*(1.00+e), 2.1, 2*(1.14+e)], c, axis="z"), S("cylinder", "back", [0, 10.66, -1.09], [2*(1.00+e), 2.1, 2*(.52+e)], c, axis="z", blend=.04)], mode="sub", blend=.02)
    # collar: two round leaves, the bodice's own surface lifted; it lies lower in front than behind
    gap = lambda sg, w: box("gap", [-sg*3+sg*w, 10, 0], [6, 9, 9], W, mode="sub", blend=.16)
    leaf = lambda sg: over_(f"Collar{sg}", torso, [grp("where", [S("cylinder", "front", [0, 10.66, 1.40], [2*1.46, 3.0, 2*1.66], W, axis="z"), S("cylinder", "back", [0, 10.66, -1.55], [2*1.46, 3.0, 2*1.06], W, axis="z", blend=.12), gap(sg, .04)])], .085, W, .035)
    collar = [grp("Collar", [leaf(1), leaf(-1), neck(W), {**hollow, "name": "hollow2"}])]
    # waistband in the trim colour, with a stitched line along both edges
    band = [grp("Waistband", [*[{**x} for x in bigger(torso, .115, W)], box("strip", [0, yw+.16, 0], [9, .46, 9], W, mode="intersect", blend=.05), *[box(f"line{i}", [0, yw+y, 0], [9, .008, 9], WD, mode="seam", blend=.016) for i, y in enumerate((.02, .30))], {**grp("in", bigger(torso, -t, CI)), "mode": "sub"}])]
    # seams, darts, gathers above the band, folds at the arm
    ln_ = lambda n, v, p, w=.024: F.line(n, v, p, w, CD, .004, .02, 4, mode="sub")
    seams = [*[ln_(f"dart{sg}", fr, [(sg*.62, 6.95), (sg*.66, 7.4), (sg*.70, 7.85), (sg*.72, 8.2)]) for sg in (1, -1)], *[ln_(f"back_dart{sg}", bk, [(sg*.66, 6.95), (sg*.70, 7.5), (sg*.72, 8.2)]) for sg in (1, -1)], ln_("placket", bk, [(.14, 6.95), (.14, 7.8), (.14, 8.8), (.14, 10.1)], .030)]
    pull = [F.line(n, v, p, w, C, -w*.62, w*.9, 3, fade=True) for n, v, p, w in (("p5", bk, [(1.15, 9.2), (.95, 8.9), (.86, 8.5)], .10), ("p6", bk, [(-1.15, 9.2), (-.95, 8.9), (-.86, 8.5)], .10))]
    bts, thr, bh = [], [], []
    for i, y in enumerate((9.36, 8.85, 8.34, 7.83, 7.32)):
        o, e = F.frame(bk, (0, y), .03); b, h = button4(f"button{i}", o, e, .125, W, WD); bts.append(b); thr.append(h)
    U = lambda n, k: [grp(n, k, size=.1)]
    bodice = grp("Bodice", [grp("torso", [*torso, *pull]), *sl_, *seams, hollow, neck(C), box("low", [0, yw-5, 0], [20, 10, 20], C, mode="sub")], blend=.0)
    save("everyday/props/clothing/dress", "c02", "Cotton summer dress, empty but filled out as if worn, drawn in decimetres. Mass: a fitted bodice of oval section, an oval cone for the skirt. The skirt's folds begin as small gathers under the waistband and open to the hem; the inside is the same surface a cloth's thickness smaller, so the hem runs in waves. Puff sleeves gathered into armhole and cuff. Cut: hollow bodice and sleeves, round neck, darts, placket, stitched hem. Laid on: round two-leaf collar and waistband as the dress's own surface a little proud, five buttons down the back.",
         T("dress", ["frock", "gown"], {"Cotton": {"material": "cotton", "hollow": True}, "Plastic_buttons": "plastic"}, setting=["home", "shop"]), [L("Cotton", U("Dress", [skirt_g, bodice, *cuff_bore(cuffs, bores), *collar, *band, *thr]), .85), L("Plastic_buttons", U("Buttons", bts), .35)])
def cuff_bore(cuffs, bores): return [grp(c["name"], [*c["children"], {**bores[3*i+1], "mode": "sub"}]) for i, c in enumerate(cuffs)]


# ================================================================ worm (drawn in centimetres)
def worm():
    C, CD, CS, CH, MO = "#df8f86", "#b9665f", "#eaa892", "#e27a78", "#7c3a3a"
    path = [(-3.70, .20, -6.35, .150), (-2.75, .30, -6.75, .265), (-1.10, .38, -6.60, .355), (.75, .41, -5.75, .395), (1.75, .42, -4.15, .415), (1.15, .43, -2.45, .425), (-.75, .43, -1.25, .430), (-2.10, .44, .20, .435), (-1.95, .45, 2.05, .445), (-.45, .47, 3.25, .455), (.70, .58, 4.05, .450), (.95, 1.02, 4.85, .440), (.72, 1.62, 5.30, .425), (.50, 2.12, 5.62, .420), (.40, 2.40, 6.02, .410)]
    cv = curve(path, 24); cv = cv[np.r_[True, np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1) > 1e-6]]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; ln = sl[-1]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); dir_ = lambda u: unit(at_(min(ln, u+.06))[:3]-at_(max(0, u-.06))[:3])
    grid = np.linspace(0, ln, 40); base = spl("body", [(*at_(u)[:3], at_(u)[3]*.93) for u in grid], CD)
    s0, s1 = ln*.655, ln*.745; k = [base]; u, i = .10, 0                     # the saddle sits a quarter of the way down from the head
    while u < ln-.18:
        q, d = at_(u), dir_(u); w = max(.17, q[3]*.80)
        if not s0-.05 < u < s1+.05: k.append(rod(f"ring{i}", q[:3]-d*w*.46, q[:3]+d*w*.46, q[3]*(1.0+.012*(i % 2)), C, round=.42, blend=.012))
        u += w; i += 1
    us = np.linspace(s0, s1, 7); k.append(spl("saddle", [(*at_(x)[:3], at_(x)[3]*(1.02 if j in (0, 6) else 1.15)) for j, x in enumerate(us)], CS, .02))
    for j, x in enumerate(np.linspace(s0+.32, s1-.32, 4)): q, d = at_(x), dir_(x); k.append(rod(f"saddle_line{j}", q[:3]-d*.006, q[:3]+d*.006, q[3]*1.6, tone(CS, CD, .35), mode="seam", blend=.022))
    # the front end: smooth, blunt, the small lobe above the mouth pulled forward
    h, d = at_(ln)[:3], unit(V(-.06, -.02, 1)); M = basis((0, 1, 0), d); P_ = lambda x, y, z: h+M@V(x, y, z)
    head = [spl("face", [(*at_(ln-.28)[:3], .430), (*P_(0, 0, -.05), .435), (*P_(0, -.01, .22), .400)], C, .03), ball("lobe", R(P_(0, .08, .40)), [.60, .52, .52], C, blend=.14, rotate=euler(M)), ball("lip", R(P_(0, -.18, .34)), [.52, .34, .46], C, blend=.08, rotate=euler(M)), *[ball(f"cheek{sg}", R(P_(sg*.235, -.075, .42)), [.24, .19, .22], C, blend=.10, rotate=euler(M)) for sg in (1, -1)]]
    F = B.Hide(head); fv = lambda x, y: (P_(x, y, 3), -(M@V(0, 0, 1.)))
    head += [line("smile", F, fv, [(-.235, -.035), (-.150, -.125), (0, -.165), (.150, -.125), (.235, -.035)], .024, MO, .034, 11), *[B.spot(f"blush{sg}", F, fv, (sg*.285, -.080), (.125, .095), CH, .010) for sg in (1, -1)]]
    eyes, rims = [], []
    for sg in (1, -1):
        p, n = F.hits([fv(sg*.150, .130)]); p, n = p[0], unit(n[0]*.6+d*.4); E = np.column_stack([np.cross(unit(V(0, 1, 0)-n*n[1]), n), unit(V(0, 1, 0)-n*n[1]), n])
        rims.append(put(f"rim{sg}", E, p, [S("cylinder", "ring", [0, 0, 0], [.225, .070, .255], CD, axis="z", round=.8)], blend=.03)); eyes.append(put(f"eye{sg}", E, p, [ball("ball", [0, 0, .010], [.180, .210, .150], "#17100f"), ball("light", [.034, .048, .068], [.050, .050, .034], "#f8f5ef")]))
    fl = box("ground", [0, -5.005, 0], [30, 10, 30], C, mode="sub")
    Ls = B.finish([L("Meat", [spl("core", [(*at_(u)[:3], at_(u)[3]*.62) for u in np.linspace(.4, ln-.2, 24)], "#a8443c")], .6), L("Skin", [grp("worm", [*k, grp("Head", [*head, *rims], blend=.02), fl])], .42), L("Eyes", eyes, .06)])
    Ls = [{**l, "shapes": [grp(l["name"], l["shapes"], size=.01)]} for l in Ls]
    save(AN+"worm", "c02", "Earthworm at its true size, about 13 cm across its bends, drawn in centimetres. Mass: one tapering body laid in an S on the ground, its front end raised. Added: a row of rounded rings over a darker core, wider where the body is thicker, a smooth pale saddle a quarter of the way down, a blunt head with a lobe above the mouth. Cut: smile, faint lines in the saddle. Two small shiny eyes. No symmetry.",
         T("worm", ["earthworm"], {"Meat": "meat", "Skin": FUR("skin"), "Eyes": "obsidian"}, setting=["garden"]), Ls)
    head_spot(AN+"worm", "c02", P_(0, .27, .16), .64, .01, R(d*V(1, 0, 1)))


# ================================================================ chocolate bar: bar and sleeve of c03, a new foil (drawn in centimetres)
def chocolate_bar():
    D_ = "food/props/food/chocolate_bar"; j = json.loads((ROOT/D_/"candidates/c03.json").read_text(encoding="utf8"))
    paper = {"#c8a272": "#2f9c98", "#a58052": "#1f706f", "#d8b788": "#4bb3ad"}
    def dye(x): return {k: ([dye(q) for q in v] if k == "children" else paper.get(v, v) if k == "color" else v) for k, v in x.items()}
    FO, FL, FD = "#dfe4ea", "#f3f6f9", "#c3cad3"; g = np.random.default_rng(4); sl = math.degrees(math.atan2(.58, 5.7)); top = lambda z: 2.06+(z+1.2)*.58/5.7
    folds = []                                     # (point on the edge, point where the fold runs out, height, slope of its flat side, colour, way out)
    xs = -4.5; i = 0
    while xs < 4.6:
        h = g.uniform(.12, .27); l = g.uniform(1.8, 5.2); x = xs+h*1.4; folds.append((V(x, top(-1.9), -1.9), V(x+g.uniform(-1.1, 1.1), top(-1.2+l), -1.2+l), h, g.uniform(17, 34)*(1 if g.random() < .5 else -1), (FO, FL, FD)[i % 3], V(0, 1, 0))); xs += h*g.uniform(2.0, 3.0); i += 1
    for n in range(6):                             # others that cross them further back, running out both ways
        x, z = -3.5+n*1.4+g.uniform(-.2, .2), g.uniform(.1, 1.9); a = g.uniform(.2, 1.1)*(1 if n % 2 else -1); h, th, c_ = g.uniform(.07, .11), g.uniform(17, 26), (FL, FD, FO)[n % 3]
        for f in (1, -1): l = g.uniform(1.0, 2.2); d = V(math.cos(a), 0, math.sin(a))*f; p, q = V(x, top(z), z), V(x, 0, z)+d*l; q[1] = top(q[2]); folds.append((p, q, h, th*f, c_, V(0, 1, 0)))
    facets = [(x+g.uniform(-.3, .3), z+g.uniform(-.4, .4), g.uniform(2.0, 5.5)*g.choice([-1, 1]), g.uniform(-3.5, 3.5)) for x, z in ((-3.6, -.4), (-2.1, 1.2), (-.7, -.3), (.8, 1.5), (2.0, -.2), (3.5, .9), (-3.7, 2.2), (3.7, 2.6))]
    for sg in (1, -1):
        for n, y in enumerate((.30, .75, 1.20, 1.70)): y += g.uniform(-.1, .1); folds.append((V(sg*4.70, y, -2.9), V(sg*4.70, y+g.uniform(-.4, .4), g.uniform(.3, 2.2)), g.uniform(.08, .14), g.uniform(17, 32)*(-1)**n, (FD, FO, FL)[n % 3], V(sg, 0, 0)))
    def solid(e, c=None):
        """What the foil encloses, e inside its outer face: a low box with a sloping lid, its edges broken, every fold a tapering ridge."""
        k = [box("block", [0, 1.0-e/2, .4], [2*(4.70-e), 4-e, 8.6+6*e], c or FO), box("lid", [0, top(0)-e-2, 0], [12, 4, 14], c or FO, rotate=[-sl, 0, 0], mode="intersect"), *[box(f"bevel{sg}", R([sg*(4.70-e-.13), top(0)-e*.6-.13, 0]+V(-sg, -1, 0)*8.485), [24, 24, 24], c or FO, rotate=[0, 0, 45], mode="intersect") for sg in (1, -1)]]
        for n, (x, z, rx, rz) in enumerate(facets):          # the lid is crumpled: flat faces that lean this way and that
            M = rot((-sl+rx, 0, rz)); k.append(box(f"facet{n}", R(V(x, top(z)-e-.015, z)-M[:, 1]*12), [24, 24, 24], c or (FO, FL, "#d0d6de")[n % 3], rotate=euler(M), mode="intersect"))
        for n, (p, q, h, th, col, up_) in enumerate(folds):
            a = q-p; l = np.linalg.norm(a); t_ = math.radians(abs(th)); half = h/.58; s_ = 2*half/(math.cos(t_)+math.sin(t_)); M = basis(a, up_)@rot((0, th, 0))
            k.append({**box(f"fold{n}", R((p+q)/2-up_*(half-h+e)), R([s_, l, s_]), c or col, rotate=euler(M)), "cone": .96})
        return k
    # the torn edge: three slanting tears over the top, one down each side, and small notches of all sizes
    tear = [box("t0", [-3.1, 5.4, -4.45], [5.0, 7.6, 6.6], FD, rotate=[0, 9, 0]), box("t1", [.4, 5.4, -4.20], [4.4, 7.6, 6.6], FD, rotate=[0, -7, 0]), box("t2", [3.6, 5.4, -4.65], [4.6, 7.6, 6.6], FD, rotate=[0, 12, 0])]
    TF = B.Hide([dict(t) for t in tear]); zz = np.linspace(-2.2, .5, 271); edge = lambda x: float(zz[np.argmax(TF(np.stack([0*zz+x, 0*zz+2.1, zz], 1)) > 0)])
    for n in range(11): x = -3.85+n*.77+g.uniform(-.18, .18); q = g.uniform(.24, .66); tear.append(box(f"notch{n}", R([x, 5.4, edge(x)-q*.12]), R([q, 7.7, q*g.uniform(.8, 1.4)]), FD, rotate=[0, round(g.uniform(28, 62), 1), 0]))
    for sg in (1, -1):
        o = .10*sg; an = 36+2*sg; nr = V(0, -math.sin(math.radians(an)), math.cos(math.radians(an))); tear += [box(f"side{sg}", R(V(sg*5.0, 0, -2.35+o)-nr*4), [1.8, 12, 8], FD, rotate=[an, 0, 0])]
        for n, y in enumerate((.20, .66, 1.12)): q = g.uniform(.24, .44); tear.append(box(f"side_notch{sg}{n}", R([sg*5.0, y, -2.35+o+y*math.tan(math.radians(an))-q*.1]), R([1.8, q, q]), FD, rotate=[round(g.uniform(28, 62), 1), 0, 0]))
    tear.append(box("under", [0, 0, -5.6], [8.6, 3.4, 6.6], FD, rotate=[0, 4, 0]))
    foil = grp("foil", [box("slab", [0, 0, 0], [2.2*t, 1.98*ln, 1.5*ch+.5*ln], c, round=.0), ball("s1", [R1-t, 0, 0], 2*R1, c, mode="intersect"), ball("s2", [t-R1, 0, 0], 2*R1, c, mode="intersect"), cyl("c1", [R2-1.1*t, 0, 0], R2, 3*ln, c, mode="intersect"), cyl("c2", [1.1*t-R2, 0, 0], R2, 3*ln, c, mode="intersect")], at=R([0, m[1], m[0]]), rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])
    return grp(n, [foil, S("cylinder", "front_edge", [0, c1[1], c1[0]], [2*r1, 1, 2*r1], c, axis="x", mode="intersect", blend=t*.8), S("cylinder", "rear_edge", [0, c2[1], c2[0]], [2*r2, 1, 2*r2], c, axis="x", mode="sub", blend=t*.25), box("root", R([0, *((m+ax*.42)[::-1])]), [1, 1.04*ln, 4], c, mode="intersect", blend=t*.7, rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])], **k)


# ================================================================ wolf
def wolf():
    G, D, D2, W, WS, N, HN = "#a5a7ab", "#6b6d73", "#7b7d83", "#dfd6c5", "#c9bda8", "#221c1b", "#3a332f"
    core = B.trunk([(.545, .255, .112), (.530, .13, .132), (.535, .0, .126), (.560, -.14, .110), (.580, -.26, .104), (.590, -.345, .080)], [(.692, .20, .050), (.680, .06, .050), (.672, -.10, .048), (.670, -.24, .050), (.635, -.365, .048)], G, [(.425, .24, .072), (.415, .10, .078), (.455, -.06, .066), (.510, -.20, .050)], G, .045)
    legs, claws, JJ = [], [], {}; paw = dict(w=.086, l=.118, h=.050, toes=4, claw=.010, turn=4, horn=HN)
    for n, sg, dz in (("fl", 1, .035), ("fr", -1, -.025)):
        JJ[n] = dict(top=(sg*.052, .690, .155), sho=(sg*.076, .535, .285), elb=(sg*.084, .415, .165), wri=(sg*.074, .195, .198+dz), foot=(sg*.076, 0, .222+dz)); a, b = B.foreleg(n, JJ[n], .0375, G, paw=paw, blend=.030); legs += a; claws += b
    for n, sg, dz in (("hl", 1, -.045), ("hr", -1, .035)):
        JJ[n] = dict(hip=(sg*.058, .635, -.225), but=(sg*.050, .575, -.375), sti=(sg*.090, .425, -.190+dz*.3), hock=(sg*.074, .205, -.400+dz), foot=(sg*.076, 0, -.352+dz)); a, b = B.hindleg(n, JJ[n], .0400, G, paw={**paw, "w": .080, "l": .110}, blend=.032); legs += a; claws += b
    at, ro, ln = (.012, .800, .425), (7, 14, -2), .300
    neck = [spl("neck", [(0, .590, .20, .125), (0, .680, .315, .116), (.006, .765, .420, .092)], G, .05), spl("throat", [(0, .470, .285, .092), (0, .570, .385, .092), (.006, .690, .455, .070)], G, .05)]
    h = B.Head(G)
    h.mass(ball("cranium", [0, .065, .23], [.56, .47, .58], G), ball("cheek", [.165, -.070, .22], [.32, .40, .42], G, blend=.07, **m_), ball("brow", [.105, .140, .430], [.20, .13, .22], G, blend=.06, **m_),
           spl("muzzle", [(0, -.030, .40, .150), (0, -.060, .62, .112), (0, -.068, .85, .088)], G, .05), spl("bridge", [(0, .085, .46, .075), (0, .018, .68, .058), (0, -.004, .90, .050)], G, .04), ball("flew", [.052, -.110, .760], [.125, .140, .36], G, blend=.03, **m_),
           spl("jaw", [(0, -.150, .26, .115), (0, -.185, .50, .070), (0, -.175, .78, .046)], G, .025))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.135, .075, .50), 34, 6, .064, .046, .040, 9, "#dba43c", G, "#231a17", (.80, .92), .010, face=.40)
    # face: pale cheeks, muzzle sides and brow spots; the dark bridge and forehead stay
    pale = [patches("cheeks", mass, [ball("side", [.225, -.120, .36], [.34, .26, .40], W, **m_), ball("jowl", [.255, -.085, .22], [.24, .22, .30], W, rotate=[-18, 0, 0], **m_), ball("lip", [.120, -.130, .68], [.20, .150, .56], W, **m_), ball("under", [0, -.235, .55], [.34, .16, .90], W), ball("tip", [0, -.115, .90], [.22, .130, .22], W)], W, .010, blend=.012),
            patches("brow_spot", mass, [ball("s", [.100, .190, .505], [.105, .055, .14], W, rotate=[0, 0, 16], **m_)], W, .012, blend=0)]
    PF = B.Hide(bigger(mass, .010)); lip = [B.groove("lip", PF, side(), [(.50, -.143), (.58, -.155), (.66, -.158), (.80, -.148), (.90, -.125)], [.007, .010, .011, .010, .008], N, .016, **m_), B.groove("philtrum", PF, front, [(0, -.055), (0, -.09), (0, -.135)], [.008, .009, .008], N, .012)]
    pale += []; faceW = [grp("pale", [*pale, *lip])]
    ears = lambda c, i, **w: grp("ear", [spl("shell", [(0, -.07, 0, .110), (0, .08, 0, .128), (0, .22, -.008, .098), (0, .34, -.014, .050), (0, .42, -.016, .018)], c), spl("cup", [(0, .02, .130, .070), (0, .10, .128, .100), (0, .22, .100, .074), (0, .345, .054, .024)], i, .010, mode="sub"), box("back", [0, .2, -.250], [1, 1.4, .36], c, mode="sub", blend=.03)], at=[.185, .245, .150], rotate=[-6, 20, -15], blend=.035, **m_, **w)
    hF = B.Hide(mass); deep = cuts([B.groove("lip_deep", B.Hide(mass), side(), [(.51, -.146), (.58, -.155), (.66, -.158), (.80, -.148), (.91, -.125)], [.014, .017, .019, .018, .016], N, .030, **m_), B.groove("philtrum_deep", B.Hide(mass), front, [(0, -.05), (0, -.09), (0, -.140)], [.013, .014, .013], N, .022)]); h.coat += [*ec, ears(G, "#cdbfae")]
    h.coat += [*[{**x, **m_} for x in soft("earlock", hF, side(), [(.16, .13, -.17, -.10)], .060, G, .5)]]
    ruffW = [{**x, **m_} for x in soft("whisker", hF, side(), [(.33, -.02, -.22, -.15), (.35, -.14, -.21, -.18), (.40, -.22, -.18, -.17)], .070, W, .75, .4)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.118, .088, .095], N), ball("bridge", [0, .024, -.030], [.090, .055, .09], N, blend=.015), ball("nostril", [.032, .002, .036], [.032, .026, .04], "#080505", mode="sub", **m_), box("cleft", [0, -.03, .045], [.008, .06, .03], "#080505", mode="sub")], at=[0, -.012, .945])]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .045
    tp = [(0, .640, -.375, .042), (0, .610, -.450, .056), (.006, .500, -.510, .068), (.012, .385, -.535, .066), (.018, .285, -.535, .046), (.022, .215, -.520, .016)]
    tail = [spl("tail", tp, G, .03)]
    base = [*core, *neck, *legs]; coat = [*base, *sk, *tail]; F = B.Hide(coat); tf, tw = [], []
    # dark saddle and tail end
    sad = patches("saddle", [*core, *neck, *[x for x in legs if any(k in x["name"] for k in ("thigh", "blade"))]], [spl("top", [(0, .84, .33, .080), (0, .775, .20, .118), (0, .755, .04, .118), (0, .745, -.12, .112), (0, .735, -.26, .104), (0, .69, -.40, .075)], D), *[{**x, **m_} for x in locks([(.098, .690, .215, (26, 0, 12)), (.108, .672, .115, (26, 0, 10)), (.106, .664, .010, (26, 0, 10)), (.100, .664, -.095, (26, 0, 10)), (.094, .660, -.200, (26, 0, 10))], .10, .145, .100, D)]], D, .007, blend=.030)
    tipd = [spl("tail_end", [(.012, .385, -.538, .040), (.016, .320, -.542, .058), (.020, .245, -.535, .046), (.024, .170, -.515, .014)], D, 0), *[spl(f"tail_lock{i}", [(.014+x*.6, .395, -.538+z*.6, .016), (.016+x, .345, -.540+z, .022), (.020+x*.9, .270, -.538+z*.9, .018), (.022+x*.5, .205, -.528+z*.5, .0101)], D, .010) for i, (x, z) in enumerate(((.045, .01), (-.045, .01), (.02, -.05), (-.02, -.05), (0, .045)))]]
    for sg in (1, -1):
        v = side(sg); j = .012*sg
        tf += soft(f"ruff{sg}", F, v, [(.385+j, .755, -.075, -.115), (.300+j, .760, -.085, -.120), (.410, .660, -.070, -.120), (.315-j, .650, -.080, -.125), (.220+j, .640, -.080, -.120)], .040, G, .55, .5)
        tf += soft(f"flank{sg}", F, v, [(.09+j, .56, -.085, -.10), (-.03-j, .58, -.085, -.09), (-.14+j, .60, -.085, -.09)], .036, G, .18, .7)
        tf += soft(f"ham{sg}", F, v, [(-.350, .585, -.035, -.105), (-.340, .490, -.030, -.095)], .032, G, .60)
        tf += soft(f"elbow{sg}", F, v, [(.125+(.012 if sg > 0 else -.008), .455, -.055, -.075)], .028, G, .7)
        tw += soft(f"belly{sg}", F, v, [(z+j, y, -.090, -.022) for z, y in ((.08, .385), (-.01, .402))], .026, W, .5)
    tt = wrap([p[:3] for p in tp], up=(0, 0, -1))
    tf += soft("tailtuft", F, tt, [(.22, 0, .22, 5), (.30, 62, .22, -6), (.30, -62, .22, 6), (.36, 180, .20, 0)], .032, G, .35, .6)
    tf += soft("nape", F, back, [(-.045, .80, -.02, -.10), (.055, .80, .02, -.10)], .036, D, .4)
    # pale: chest bib, belly, legs, all proud of the same skin with pointed borders
    low = lambda q: [x for x in legs if x["name"][:2] == q and not any(k in x["name"] for k in ("blade", "point", "thigh"))]
    white = [patches("bib", [*core, *neck, *[x for x in legs if "point" in x["name"]]], [ball("throat", [.01, .66, .56], [.20, .30, .22], W), ball("chest", [0, .53, .42], [.20, .30, .20], W), spl("under", [(0, .40, .32, .075), (0, .335, .16, .080), (0, .365, -.02, .075), (0, .44, -.20, .070)], W), *locks([(.085, .52, .40, 14), (-.085, .52, .40, -14), (.065, .43, .38, 10), (-.065, .43, .38, -10), (.10, .62, .47, 10), (-.09, .62, .47, -10)], .060, .17, .16, W)], W, .007, blend=.012)]
    for q, sg, y, p0, p1 in (("fl", 1, .335, JJ["fl"]["elb"], JJ["fl"]["wri"]), ("fr", -1, .335, JJ["fr"]["elb"], JJ["fr"]["wri"]), ("hl", 1, .325, JJ["hl"]["sti"], JJ["hl"]["hock"]), ("hr", -1, .325, JJ["hr"]["sti"], JJ["hr"]["hock"])):
        p0, p1 = V(p0), V(p1); d = unit(p1-p0); c = p0+(p1-p0)*(p0[1]-y)/(p0[1]-p1[1]); M = basis(-d, (0, 0, 1)); rr = .034 if q[0] == "f" else .044
        cone = [box("s", R(c+d*.2), [.20, .40, .20], W, rotate=euler(M)), box("foot", [c[0], .10, p1[2]+.02], [.14, .24, .32], W), *[ball(f"lock{i}", R(c+M@V(rr*math.sin(a), .004*(-1)**i, rr*math.cos(a))), [.040, .115, .040], W, rotate=euler(M)) for i, a in enumerate(np.radians([20, 80, 140, 200, 260, 320]))]]
        white.append(patches("leg_"+q, low(q), cone, W, .006, blend=.010))
    WF = B.Hide([*coat, *white[:1]]); white += soft("tuft", WF, front, [(-.075, .640, -.004, -.115), (.085, .640, .004, -.115), (.005, .620, .004, -.125), (-.050, .520, .004, -.110), (.055, .520, -.004, -.110), (.002, .490, 0, -.105)], .040, W, .55, .45)
    Ls = [("Meat", inflate(core, -.018, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*coat, H("Lips", deep, mode="sub"), H("Head", h.coat[len(mass):], blend=.004), *tf]), sad, *tipd], .85), ("Fur_white", [grp("white", [*white, *tw]), H("Face", [*faceW, *ruffW])], .85), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    animal_out(AN+"wolf", "c02", "Grey wolf standing, calm, the head carried just above the line of the back and a little turned. Mass: narrow deep chest, tucked belly, straight back; blended muscles over true joints on long legs (shoulder blade, elbow, wrist; thigh, stifle, hock); head a wedge with a flat brow, long muzzle and upright ears. Cut: ears, lids, lips, nostrils. Added: dark saddle, pale bib, belly, legs and cheeks as proud patches of the body's own surface with pointed borders; large tufts for ruff, flank, elbow and thigh; bushy hanging tail. Mirror: head; the legs stride.",
               "wolf", ["timber wolf", "grey wolf"], ["forest", "mountain"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"wolf", "c02", V(at)+rot(ro)@(V(0, .20, .30)*ln), .55*ln, 1, facing(ro))


# ================================================================ pig
def pig():
    from he22 import leg, hleg, gather
    C, C2, SN, IN, HF, CR = "#efb1a5", "#e39f93", "#e08f86", "#dc958a", "#6b5346", "#d8958a"
    core = B.trunk([(.505, .30, .175), (.490, .12, .212), (.480, -.08, .220), (.492, -.28, .208), (.515, -.42, .160)], [(.640, .26, .098), (.660, .06, .100), (.668, -.14, .100), (.645, -.34, .100), (.575, -.465, .080)], C, [(.385, .24, .118), (.360, .05, .135), (.355, -.14, .132), (.405, -.30, .100)], C, .06)
    hf = dict(r=.044, h=.052, horn=HF, cloven=True, turn=6)
    fl, fr = (B.foreleg("f"+q, leg((sg*.095, .640, .17), (sg*.152, .470, .315), (sg*.158, .325, .200), (sg*.142, .180, .222+dz), (sg*.140, .080, .220+dz), (sg*.143, 0, .254+dz)), .062, C, C, hf) for q, sg, dz in (("l", 1, .030), ("r", -1, -.030)))
    hl, hr = (B.hindleg("h"+q, hleg((sg*.110, .600, -.27), (sg*.085, .500, -.475), (sg*.165, .365, -.255+dz*.3), (sg*.135, .200, -.430+dz), (sg*.133, .085, -.412+dz), (sg*.137, 0, -.372+dz)), .066, C, C, hf) for q, sg, dz in (("l", 1, -.040), ("r", -1, .040)))
    legs, horn = gather(fl, fr, hl, hr)
    for x in legs:                                     # pigs stand on thick straight shanks
        if x["name"].endswith(("_cannon", "_pastern", "_gaskin")): x["points"] = [[*p[:3], round(p[3]*(1.12 if "gaskin" in x["name"] else 1.24), 4)] for p in x["points"]]
    for q, sg, dz in (("l", 1, .030), ("r", -1, -.030)): legs.append(spl("thick"+q, [(sg*.156, .330, .220+dz*.3, .062), (sg*.147, .235, .226+dz*.7, .050), (sg*.141, .150, .222+dz, .044), (sg*.140, .080, .224+dz, .040)], C, .025))
    for q, sg, dz in (("l", 1, -.040), ("r", -1, .040)): legs.append(spl("thickh"+q, [(sg*.158, .330, -.310+dz*.5, .072), (sg*.142, .245, -.380+dz*.8, .052), (sg*.134, .160, -.418+dz, .042), (sg*.133, .085, -.408+dz, .039)], C, .025))
    at, ro, ln = (.012, .580, .330), (13, 13, -2), .400
    neck = [spl("neck", [(0, .540, .24, .185), (.005, .555, .335, .150)], C, .07), spl("crest", [(0, .640, .20, .105), (.006, .655, .31, .092)], C, .06), ball("jowl", [.006, .440, .375], [.25, .18, .20], C, blend=.05), *[ball(f"ham{sg}", [sg*.115, .495, -.360], [.225, .33, .30], C, blend=.06) for sg in (1, -1)]]
    h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .20], [.62, .56, .62], C), ball("cheek", [.185, -.120, .24], [.36, .46, .50], C, blend=.09, **m_), ball("brow", [.135, .165, .385], [.22, .15, .26], C, blend=.06, **m_),
           spl("snout", [(0, -.010, .40, .205), (0, -.065, .62, .158), (0, -.085, .86, .138)], C, .07), spl("jaw", [(0, -.225, .28, .150), (0, -.250, .52, .098), (0, -.232, .755, .066)], C, .035), ball("lipcheek", [.110, -.135, .60], [.17, .17, .34], C, blend=.05, **m_))
    mass = list(h.coat); ec, ey = eye_pair(h.F, (.185, .095, .47), 44, 4, .060, .046, .040, 4, "#6b4a35", C, "#8a4a45", (.90, .92), .010, face=.35)
    hF = B.Hide(mass); top = look((0, .1, .5), 0, 55)
    ears = lambda tw: [spl("shell", [(0, -.06, -.01, .115), (0, .08, -.015, .158), (0, .215, -.010, .160), (.004, .335, .030, .122), (.010, .400, .105, .076), (.016, .395, .185, .026)], C), spl("cup", [(0, .02, .130, .080), (0, .10, .128, .126), (0, .200, .124, .128), (.004, .290, .130, .092), (.010, .325, .160, .050), (.014, .330, .200, .018)], IN, .014, mode="sub"), box("back", [0, .2, -.38], [1, 1.6, .52], C, mode="sub", blend=.03)]
    h.coat += [*ec, grp("ear", ears(0), at=[.215, .235, .130], rotate=[-2, 24, -26], blend=.045, **m_)]
    deep = [line("smile", hF, side(), [(.800, -.175), (.70, -.190), (.58, -.194), (.48, -.176), (.415, -.125)], .0125, "#8a4a45", .018, 11, **m_)]
    deep += [line(f"wrinkle{i}", hF, top, [(-x, y+.012), (0, y-.012), (x, y+.012)], .014, C2, .008, 7) for i, (x, y) in enumerate(((.082, -.125), (.082, -.195)))]
    disc = grp("disc", [S("cylinder", "pad", [0, 0, 0], [.335, .110, .285], SN, axis="z", round=.55), ball("face", [0, 0, .030], [.300, .250, .085], SN, blend=.015), S("cylinder", "rim", [0, 0, -.038], [.345, .035, .295], C, axis="z", round=.8, blend=.012), ball("nostril", [.062, .004, .075], [.062, .094, .105], "#8d4b47", mode="sub", rotate=[0, 0, -10], blend=.010, **m_), spl("cleft", [(0, .115, .062, .010), (0, .06, .078, .012), (0, .02, .080, .010)], CR, .010, mode="sub")], at=[0, -.078, .975], rotate=[-7, 0, 0], blend=.012)
    h.coat.append(disc); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    # tail: one and a half turns of a corkscrew
    tl = [(0, .600, -.490, .021), (0, .628, -.535, .017)]+[(.030*math.sin(a), .628+.034*math.cos(a)-.034+.034*1.0, -.548-.0105*a, r) for a, r in zip(np.linspace(0, 2*math.pi*1.45, 12), np.linspace(.0150, .0102, 12))]
    tail = [spl("tail", tl, C2, .015)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fold = []
    g = lambda n, v, pts, w, dp, bl=2.0: line(n, F, v, pts, w, C, dp, 8, blend=w*bl)
    ridge = lambda n, v, pts, w: B.lay(n, F, v, pts, [w*q for q in ((.6, 1, 1, .6) if len(pts) == 4 else (.6, 1, .6))], [-w*q for q in ((.75, .62, .62, .75) if len(pts) == 4 else (.75, .62, .75))], C, w*1.1)
    for n, sg, d, e in (("l", 1, .03, -.04), ("r", -1, -.03, .04)):
        v = side(sg)
        fold += [ridge(n+"_neck1", v, [(.285, .690), (.300, .610), (.292, .515), (.255, .430)], .030), ridge(n+"_neck2", v, [(.215, .670), (.225, .600), (.210, .520)], .026), g(n+"_elbow", v, [(.085, .440), (.095, .375), (.135, .318), (.195, .290)], .015, .016), g(n+"_ham", v, [(-.130, .530), (-.120, .440), (-.150, .360), (-.215, .305)], .018, .017)]
    fold += [g("ham_line", back, [(0, .52), (0, .44), (0, .36)], .013, .016)]
    animal_out(AN+"pig", "c02", "Pink pig standing, the head low and a little turned. Mass: one long heavy barrel with a level back and hanging belly, thick hams and shoulders, short legs on true joints; head a deep wedge with heavy cheeks. Cut: cloven hooves, nostrils, lids, ears, smile, soft folds behind the jowl, round elbow and ham and across the snout. Added: snout disc with its rim, ears that rise and fold forward, a corkscrew tail. Mirror: head; the legs stride.",
               "pig", ["hog", "sow", "swine", "piggy", "boar"], ["farm"], [("Pork", inflate(core, -.030, "#d9857c"), .6), ("Skin_pink", [grp("coat", [*coat, *fold, H("Lines", cuts(deep), mode="sub", blend=.003), H("Head", h.coat[len(mass):], blend=.006), *tail])], .6), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Pork": "pork", "Skin_pink": FUR("skin"), "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"pig", "c02", V(at)+rot(ro)@(V(0, .20, .26)*ln), .64*ln, 1, facing(ro))


# ================================================================ shark
def shark():
    G, G2, W, W2, GU, ST, IV = "#8296a6", "#6c8091", "#ebeae3", "#d5d5cf", "#a8605f", "#a19d95", "#f6f2e4"
    yb = .62; rows_ = [(1.310, .050, .046, .050), (1.225, .038, .100, .105), (1.06, .012, .168, .172), (.82, .0, .236, .226), (.50, .0, .296, .268), (.18, .0, .312, .280), (-.14, .004, .282, .248), (-.46, .012, .212, .184), (-.74, .022, .140, .124), (-.96, .030, .088, .084), (-1.13, .034, .060, .062)]
    def body(c, g=0): return [spl(f"body{i}", [(0, yb+m+f*max(0, h-w*.92), z, w*(1 if f == 0 else .92)+g) for z, m, h, w in rows_], c, .10 if i else 0) for i, f in enumerate((0, 1, -1))]
    jaw = [spl("jaw", [(0, yb-.120, .70, .150), (0, yb-.170, .86, .122), (0, yb-.184, 1.020, .088), (0, yb-.186, 1.135, .058)], G, .035), spl("jaw_side", [(.09, yb-.130, .74, .110), (.078, yb-.168, .89, .086), (.040, yb-.182, 1.08, .060)], G, .035, **m_)]
    base = [*body(G), *jaw]; F = B.Hide(base); s1 = side(1)
    # the mouth: one flat lens under the snout, its corners higher than the front
    mo, tilt, hx, hy, hz = V(0, yb-.102, .930), 7, .42, .056, .330
    gape = lambda c: ball("gape", R(mo), [2*hx, 2*hy, 2*hz], c, rotate=[tilt, 0, 0], mode="sub", blend=.008)
    teeth, Mt = [], rot((tilt, 0, 0))
    for up in (1, -1):
        for i in range(-11, 12):
            a = math.radians((i+(0 if up > 0 else .5))*10.4)
            if abs(a) > math.radians(113): continue
            d = Mt@V(math.sin(a), 0, math.cos(a)); h = hy*.8
            for _ in range(4):                        # the edge of its own jaw at the height of the gum
                lo, hi = 0, .6; g = Mt@V(0, up*(h+.012), 0)
                for _ in range(30): q = (lo+hi)/2; lo, hi = (q, hi) if F((mo+g+d*q)[None])[0] < 0 else (lo, q)
                p = d*(lo-.024); l = Mt.T@p; t = 1-(l[0]/hx)**2-(l[2]/hz)**2; h = hy*math.sqrt(max(.0, t))
            if t <= .03: continue
            f = (1, .90)[i % 2]*(1-.42*abs(a/1.97)**2)*(1 if up > 0 else .86); H = .060*f; w = .046*f
            M = Mt@basis((0, -up, 0), (math.sin(a), 0, math.cos(a))); teeth.append({"name": f"tooth{'ud'[up < 0]}{i}", "brush": "prism", "at": R(mo+p+Mt@V(0, up*(h+.012-H*.5), 0)), "size": R([w, H, .019]), "color": IV, "round": 0, "blend": 0, "rotate": euler(M)})
    palate = [ball("lining", R(mo+V(0, 0, -.03)), [.36, .15, .40], GU)]
    fins = [fin("dorsal", (.33, .84), (-.150, 1.245), (-.20, .86), .048, G, .07, .10, blend=.045), fin("dorsal2", (-.64, .735), (-.835, .865), (-.80, .735), .020, G, .06, .10, blend=.02), fin("anal", (-.70, .530), (-.895, .415), (-.86, .535), .020, G, .06, .10, blend=.02),
            fin("tail_up", (-1.00, .660), (-1.450, 1.150), (-1.23, .640), .036, G, .11, .10, blend=.03), fin("tail_low", (-1.00, .650), (-1.350, .260), (-1.23, .670), .036, G, .11, .10, blend=.03),
            ball("keel", [.050, yb+.035, -1.02], [.075, .034, .34], G, blend=.03, **m_)]
    pect = fin("pectoral", (.17, -.02), (-.285, .510), (-.170, -.02), .044, G2, .11, .07, at=[.185, yb-.150, .400], rotate=[0, 0, -119], blend=.03, **m_)
    pelv = fin("pelvic", (.09, -.02), (-.110, .170), (-.075, -.02), .024, G2, .07, .08, at=[.085, yb-.155, -.420], rotate=[0, 0, -140], blend=.02, **m_)
    # white underside: the body's own skin, its border a slow wave that climbs behind the mouth and behind the fins
    wave = [(1.40, .010), (1.20, -.010), (1.02, -.020), (.86, -.022), (.66, -.075), (.46, -.120), (.24, -.075), (.02, -.110), (-.20, -.105), (-.42, -.045), (-.62, -.050), (-.82, -.015), (-1.00, -.020), (-1.10, -.060)]
    low = grp("where", [spl("w", [(0, yb+y-.60, z, .60) for z, y in wave[i:i+5]], W, .02) if False else spl(f"w{i}", [(0, yb+y-.60, z, .60) for z, y in wave], W) for i in (0,)])
    white = patches("belly", base, [low["children"][0]], W, .009)
    slit = lambda k: [line(f"gill{i}", F, s1, [(.590-.052*i, yb+.135-.004*i), (.560-.052*i, yb+.045), (.565-.052*i, yb-.055), (.600-.052*i, yb-.135+.006*i)], .0145, "#46545f", .021*k, 9, **m_) for i in range(5)]
    nost = [ball("nostril", R(F.hits([look((.05, yb+.0, 1.20), 38, -12)(0, 0)])[0][0]), [.040, .016, .030], "#46545f", mode="sub", rotate=[0, 30, 14], **m_)]
    P, N = F.hits([look((.10, yb+.062, 1.065), 74, 8)(0, 0)]); P, N = P[0], N[0]; Me = np.column_stack([np.cross(unit(V(0, 1, 0)-N*N[1]), N), unit(V(0, 1, 0)-N*N[1]), N]); E = lambda k, **w: put("eye", Me, P, k, **m_, **w)
    rim = E([S("cylinder", "ring", [0, 0, -.004], [.088, .034, .082], G2, axis="z", round=.8), S("cylinder", "hole", [0, 0, .02], [.066, .06, .060], "#2b343b", axis="z", mode="sub")], blend=.012)
    eyes = [E([ball("ball", [0, 0, -.010], [.068, .062, .052], "#131619"), ball("light", [.011, .014, .012], [.013, .013, .009], "#f2f5f7")])]
    lip = [B.lay("upper_lip", F, s1, [(.80, yb-.012), (.90, yb-.030), (1.00, yb-.046), (1.08, yb-.058)], [.012, .018, .018, .012], -.008, W, .014, **m_)]
    # stone: a low rock whose top takes the belly
    rock = [B.boulder("rock", (0, 0, .06), (.66, .40, .92), ST, cuts=16, seed=5, soft=.012, c2="#8f8b84"), *[{**x, "mode": "sub"} for x in body(ST, .002)]]
    Ls = [("Fish", [*inflate(body(G), -.045, "#e09a8c"), *[gape(GU)]], .6), ("Skin_grey", [grp("grey", [*base, *fins, pect, pelv, gape(GU), *slit(1), *nost, rim])], .4), ("Skin_white", [grp("white", [white, gape(GU), *slit(1), *nost]), ], .4), ("Skin_gums", palate, .5), ("Ivory_teeth", teeth, .3), ("Obsidian_eyes", eyes, .08), ("Stone_base", [grp("base", rock)], .85)]
    animal_out(AN+"shark", "c02", "A white shark on a rock that takes its belly. Mass: one spindle body of oval section with a pointed snout and a narrow tail root. Cut: the mouth as one flat lens under the snout, its corners raised to a grin, five gill slits, nostrils. Added: two rows of flat triangular teeth, fins as flat lenses with a bulging front and a hollow rear edge, crescent tail with side keels, calm dark eyes in a low ring, the white underside as a proud skin with a waving border. Mirror: everything but the fins on the middle line.",
               "shark", ["great white"], ["harbour"], Ls, {"Fish": "fish", "Skin_grey": FUR("skin"), "Skin_white": FUR("skin"), "Skin_gums": "skin", "Ivory_teeth": "ivory", "Obsidian_eyes": "obsidian", "Stone_base": "stone"})
    head_spot(AN+"shark", "c02", (0, yb+.115, 1.02), .32)


# ================================================================ turtle (drawn in units of 10 cm)
def turtle():
    G, G2, GL, PL, PL2, RIM, GR, BE, PA = "#93a062", "#7c8a50", "#59653a", "#96803f", "#a48d4a", "#86713a", "#514525", "#cdb878", "#ddd0a0"
    y0 = 1.02
    dome = lambda c, g=0: [ball("front", [0, y0-.18, .42], R(V(5.10, 3.60, 5.10)+2*g), c), ball("rear", [0, y0-.18, -1.05], R(V(3.50, 2.90, 4.60)+2*g), c, blend=.9)]
    D = B.Hide(dome(PL)); flat_ = lambda c, y=y0-.02: box("flat", [0, y+3, 0], [12, 6, 12], c, mode="intersect")
    ha, xa, xb = [2.42, 1.32, .16, -1.00, -2.12], [1.02, 1.12, 1.10, .98, .80], [1.95, .74, .78, .74, .60, 1.08]; hb = [3.33, 1.92, .74, -.44, -1.58, -3.45]
    def shrink(pts, g):
        """The same convex outline, every edge g further in."""
        P = [V(p) for p in pts]; n = len(P); cen = sum(P)/n; L_ = []
        for i in range(n):
            a, b = P[i], P[(i+1) % n]; d = unit(b-a); nr = V(-d[1], d[0]); nr = nr if nr@(cen-a) > 0 else -nr; L_.append((a+nr*g, d))
        out = []
        for i in range(n): (p, d), (q, e) = L_[i-1], L_[i]; t = np.linalg.solve(np.column_stack([d, -e]), q-p); out.append(tuple(p+d*t[0]))
        return out
    def plate(n, pts, c, **k):
        pts = shrink(pts, .045); cen = sum(V(p) for p in pts)/len(pts); kids = [*dome(c, .10), ]
        for i in range(len(pts)):
            a, b = V(pts[i]), V(pts[(i+1) % len(pts)]); d = unit(b-a); nr = V(-d[1], d[0]); nr = -nr if nr@(cen-a) > 0 else nr; m = (a+b)/2+nr*4
            kids.append(box(f"edge{i}", R([m[0], y0+2, m[1]]), [8, 9, 14], c, mode="sub", rotate=[0, round(-math.degrees(math.atan2(nr[1], nr[0])), 3), 0], blend=.10))
        return grp(n, kids, **k)
    shell = [grp("dome", dome(GR))]
    for i in range(5): shell.append(plate(f"back{i}", [(xb[i], hb[i]), (xa[i], ha[i]), (xb[i+1], hb[i+1]), (-xb[i+1], hb[i+1]), (-xa[i], ha[i]), (-xb[i], hb[i])], (PL, PL2)[i % 2]))
    for i in range(4): shell.append(grp(f"side{i}", [plate("p", [(xa[i], ha[i]), (xb[i+1], hb[i+1]), (xa[i+1], ha[i+1]), *([(1.18, -3.92), (3.6, -3.92)] if i == 3 else [(3.6, ha[i+1]*1.22-.10)]), (3.6, 4.94 if i == 0 else ha[i]*1.22-.10)], (PL2, PL)[i % 2])], **m_))
    # rim: twelve plates a side, each lying on the edge of the dome and overlapping the next a little less than its own length
    def edge(a, y=y0+.05):
        d = V(math.sin(a), 0, math.cos(a)); lo, hi = 0, 6
        for _ in range(36): q = (lo+hi)/2; lo, hi = (q, hi) if D((V(0, y, -.3)+d*q)[None])[0] < 0 else (lo, q)
        return V(0, y, -.3)+d*lo
    fine_ = np.linspace(0, math.pi, 400); E_ = np.array([edge(a) for a in fine_]); O_ = np.gradient(E_, axis=0); O_ = np.stack([-O_[:, 2], 0*O_[:, 0], O_[:, 0]], 1); O_ /= np.linalg.norm(O_, axis=1)[:, None]; O_ *= np.sign((O_*(E_-V(0, y0, -.3))).sum(1))[:, None]; E_ = E_+O_*.40; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]; N_ = 12; rim = []
    for i in range(N_):
        t0, t1 = L_[-1]*i/N_, L_[-1]*(i+1)/N_; g = lambda t: V(*[np.interp(t, L_, E_[:, k]) for k in range(3)]); a, b = g(t0), g(t1); tan = unit(b-a); out = unit(np.cross(V(0, 1, 0), tan)); out = out if out@((a+b)/2-V(0, y0, -.3)) > 0 else -out
        w = .92-.10*math.cos(2*math.pi*i/N_); M = basis(unit(V(0, 1, 0)*.93+out*.36), out); rim.append(put(f"rim{i}", M, (a+b)/2-out*.26+V(0, -.10, 0), [box("plate", [0, 0, 0], [np.linalg.norm(b-a)-.030, .30, w], (RIM, "#907a40")[i % 2], round=.55)], **m_))
    plast = [grp("plastron", [ball("belly", [0, .72, .10], [4.30, 1.44, 5.30], PA), box("ground", [0, -2, 0], [12, 4, 12], PA, mode="sub"), box("mid", [0, .3, 0], [.02, 2, 8], "#b3a674", mode="seam", blend=.03), *[box(f"cross{i}", [0, .3, z], [8, 2, .02], "#b3a674", mode="seam", blend=.03) for i, z in enumerate((1.5, .4, -.7))]])]
    # soft parts
    trunk = [ball("trunk", [0, .82, .05], [4.3, 1.10, 5.4], G)]
    neck = [spl("neck", [(0, .92, 1.9, .66), (.01, 1.10, 2.75, .62), (.04, 1.42, 3.45, .56), (.07, 1.66, 3.90, .50)], G, .2)]
    at, ro, ln = (.075, 1.735, 3.62), (7, 13, -3), 1.62; h = B.Head(G)
    h.mass(ball("skull", [0, .015, .36], [.70, .62, .82], G), ball("cheek", [.150, -.090, .36], [.36, .38, .54], G, blend=.07, **m_), ball("brow", [.150, .130, .53], [.24, .17, .34], G, blend=.06, **m_),
           spl("beak", [(0, -.005, .56, .235), (0, -.050, .74, .170), (0, -.110, .875, .098), (0, -.160, .905, .060)], G, .05), spl("jaw", [(0, -.180, .34, .185), (0, -.220, .58, .140), (0, -.225, .765, .085)], G, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.21, .055, .60), 56, 3, .108, .080, .062, -6, "#4d3a20", G, "#4a5230", (.92, .95), .010, face=.12)
    beak = [patches("beak", mass, [ball("b", [0, -.10, .93], [.62, .40, .46], BE), ball("j", [0, -.27, .80], [.50, .22, .44], BE)], BE, .012, blend=.02)]
    bF = B.Hide(bigger(mass, .010)); mouth = lambda F_, w: line("mouth", F_, side(), [(.900, -.172), (.82, -.165), (.70, -.150), (.56, -.143), (.46, -.138), (.38, -.112)], w, "#4c4a2c", w*1.5, 11, **m_); nost = ball("nostril", R(hF.hits([look((.04, .0, .8), 18, 12)(0, 0)])[0][0]), [.030, .026, .05], "#4c4a2c", mode="sub", **m_)
    top = look((0, .10, .36), 0, 78); ck = look((.2, -.02, .36), 84, 6)
    scale = [line("s_front", hF, top, [(0, .32), (0, .24), (0, .165)], .010, GL, .011, 5), line("s_back", hF, top, [(0, -.155), (0, -.27), (0, -.38)], .010, GL, .011, 6), *[line(f"s{i}", hF, top, p, .010, GL, .011, 8, **m_) for i, p in enumerate(([(0, .165), (.060, .135), (.120, .05)], [(.120, .05), (.125, -.04), (.075, -.125), (0, -.155)], [(.060, .135), (.120, .215)], [(.120, .05), (.215, .045)], [(.085, -.115), (.165, -.175), (.200, -.27), (.195, -.38)], [(.165, -.175), (.250, -.150)]))],
             *[line(f"c{i}", hF, ck, p, .010, GL, .011, 8, **m_) for i, p in enumerate(([(.050, .150), (.035, .06), (.060, -.04), (.115, -.115)], [(.040, .045), (.12, .035), (.20, .055)]))]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .18
    limbs, blades = [], []
    for q, sg, sp, fw, root in (("L", 1, (.84, -.150, -.30), (.42, 0, 1), (1.80, .64, 1.75)), ("R", -1, (-.90, -.150, -.06), (-.18, 0, 1), (-1.80, .64, 1.75))):
        M = basis(sp, fw); mir = 1 if sg > 0 else -1; blades.append(put("flipper"+q, M, root, [fin("blade", (.74, .10), (-1.05, 3.05), (-.52, .10), .185, G, .17, .07)], blend=.12))
        limbs.append(spl("shoulder"+q, [(sg*1.0, .66, 1.75, .50), R([*(V(root)+M@V(0, .15, .10)), .34]), R([*(V(root)+M@V(0, .85, .16)), .245]), R([*(V(root)+M@V(0, 1.7, .02)), .18])], G, .22))
    for q, sg, a, b in (("L", 1, (1.15, .62, -2.35), (2.25, .17, -3.55)), ("R", -1, (-1.15, .62, -2.35), (-2.45, .17, -3.25))): limbs += [spl("hip"+q, [(sg*.8, .70, -1.9, .50), (*a, .40), R([*(V(a)*.5+V(b)*.5), .25])], G, .2), B.muscle("paddle"+q, V(a)*.62+V(b)*.38, b, .30, .98, G, .14, out=(0, 1, 0), long=1.45)]
    tail = [spl("tail", [(0, .62, -2.5, .34), (0, .40, -3.1, .22), (0, .22, -3.65, .10)], G, .15)]
    coat = [*trunk, *neck, *sk, *limbs, *blades, *tail]; F = B.Hide(coat); scutes = []
    for q, sg, sp, fw, root in (("L", 1, (.84, -.150, -.30), (.42, 0, 1), (1.80, .64, 1.75)), ("R", -1, (-.90, -.150, -.06), (-.18, 0, 1), (-1.80, .64, 1.75))):
        M = basis(sp, fw); w = lambda u, v: tuple((V(root)+M@V(0, v, u))[[0, 2]])
        lead = lambda v: float(np.interp(v, (.1, .8, 1.5, 2.2, 2.7, 3.0), (.74, .72, .50, .02, -.48, -.90))); trail = lambda v: float(np.interp(v, (.1, 1.0, 2.0, 3.0), (-.52, -.55, -.72, -1.05)))
        mid = lambda v: lead(v)*.52+trail(v)*.48
        scutes.append(line("edge"+q, F, over, [w(mid(v), v) for v in (.55, 1.1, 1.7, 2.25, 2.7)], .034, GL, .040, 12))
        scutes += [line(f"plate{q}{i}", F, over, [w(mid(v), v), w(lead(v+.10)-.03, v+.10)], .030, GL, .034, 5) for i, v in enumerate((.75, 1.15, 1.55, 1.92, 2.26, 2.56))]
        scutes += [line(f"small{q}{i}", F, over, [w(mid(v), v), w(trail(v+.12)+.05, v+.12)], .028, GL, .030, 5) for i, v in enumerate((.95, 1.42, 1.88, 2.32))]
    fl = box("ground", [0, -2, 0], [16, 4, 16], G, mode="sub")
    Ls = [("Meat", [ball("meat", [0, 1.02, .1], [3.6, 1.3, 4.4], "#a8443c")], .6), ("Skin_green", [grp("skin", [*coat, *scutes, H("Lines", cuts([*scale, mouth(hF, .017), nost]), mode="sub", blend=.02), H("Eyelids", ec, blend=.02), fl])], .55), ("Horn_shell", [grp("shell", [grp("carapace", [*shell, flat_(GR)]), *rim]), *plast], .4), ("Horn_beak", [H("Beak", [*beak, mouth(bF, .013), nost])], .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    animal_out(AN+"turtle", "c02", "Sea turtle resting on its belly, the head raised and a little turned, long front flippers spread. Drawn in units of 10 cm inside a shrunk group. Mass: a low dome that narrows to the back, flat belly plate, thick neck, head with a hooked beak, flippers as flat lenses with a bulging front edge. Added: five back plates and four a side, each the dome's own surface a little higher and cut out by its straight edges, twelve rim plates a side. Cut: mouth, lids, lines between the scales of head and flippers. Mirror: shell and head; the flippers differ.",
               "turtle", ["sea turtle", "terrapin"], ["harbour"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Horn_shell": "horn", "Horn_beak": "horn", "Obsidian_eyes": "obsidian"}, .1)
    head_spot(AN+"turtle", "c02", V(at)+rot(ro)@(V(0, .17, .38)*ln), .66*ln, .1, facing(ro))


# ================================================================ rat (drawn in units of 5 cm)
def rat():
    C, C2, PA, SK, SK2, SD, CL = "#a3835f", "#8b6d4d", "#d3c1a6", "#e6ac9f", "#d99a8e", "#b9756d", "#efe2d2"
    core = [spl("trunk", [(0, .800, .85, .470), (0, .845, .30, .585), (0, .855, -.45, .690), (0, .800, -1.20, .690), (0, .660, -1.80, .470)], C), spl("topline", [(0, 1.080, .55, .330), (0, 1.265, -.15, .380), (0, 1.300, -.80, .390), (0, 1.090, -1.45, .380)], C, .20)]
    neck = [spl("neck", [(0, .900, .60, .500), (.01, .985, 1.05, .440), (.02, 1.020, 1.35, .380)], C, .16)]
    legs, skin = [], []
    def digits(n, o, yaw, fan, r0, l, palm):
        """Thin hand or foot: palm, spread fingers with a knuckle, small pale claws."""
        k = [ball("palm", R(palm[0]), R(palm[1]), SK)]
        for i, (a, f, x) in enumerate(fan):
            d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); b = V(x, 0, palm[0][2]+palm[1][2]*.30); q = lambda t, y: b+d*l*f*t+V(0, y, 0)
            k.append(spl(f"finger{i}", [(*q(0, .075), r0), (*q(.42, .105), r0*.92), (*q(.78, .062), r0*.82), (*q(1, .045), r0*.62)], SK, .025)); k.append(spl(f"claw{i}", [(*q(.97, .050), r0*.50), (*q(1.22, .022), .0125)], CL, .004))
        return grp(n, k, at=R(o), rotate=[0, yaw, 0])
    for q, sg, dz in (("L", 1, .10), ("R", -1, -.10)):
        w = V(sg*.440, .205, 1.02+dz); e = V(sg*.560, .430, .55+dz*.4)
        legs += [B.muscle("shoulder"+q, (sg*.33, .98, .55), (sg*.53, .48, .60+dz*.3), .34, .62, C, .14, long=1.20), spl("fore"+q, [(*e, .185), (*(e*.55+w*.45), .150), (*w, .098)], C, .08)]
        skin += [spl("wrist"+q, [(*(w-V(0, -.03, .05)), .080), (*(w+V(0, -.10, .06)), .068)], SK, .02), digits("hand"+q, w+V(0, -.195, .10), sg*8, [(-34, .82, -.075), (-11, 1.0, -.030), (11, 1.0, .030), (34, .82, .075)], .043, .30, ((0, .085, 0), (.215, .115, .235)))]
        h = V(sg*.610, .110, -1.02-dz)
        legs += [B.muscle("haunch"+q, (sg*.36, 1.00, -1.30-dz*.5), (sg*.66, .46, -.72-dz*.7), .60, 1.10, C, .16, long=1.25), spl("shin"+q, [(sg*.64, .40, -.78-dz, .24), (sg*.63, .26, -1.00-dz, .155), (*h, .110)], C, .10)]
        skin += [spl("sole"+q, [(*(h+V(0, -.015, -.04)), .090), (*(h+V(sg*.03, -.030, .30)), .078), (*(h+V(sg*.07, -.030, .55)), .085)], SK, .02), digits("foot"+q, h+V(sg*.08, -.110, .62), sg*10, [(-30, .70, -.085), (-13, .98, -.045), (2, 1.05, 0), (17, .98, .045), (36, .72, .085)], .046, .36, ((0, .085, 0), (.250, .120, .270)))]
    at, ro, ln = (.022, 1.030, .985), (11, 12, -4), 1.62; h = B.Head(C)
    h.mass(ball("cranium", [0, .040, .27], [.56, .52, .66], C), ball("cheek", [.130, -.065, .30], [.30, .36, .44], C, blend=.07, **m_), ball("brow", [.115, .105, .47], [.18, .12, .24], C, blend=.06, **m_),
           spl("snout", [(0, -.010, .46, .200), (0, -.055, .66, .143), (0, -.085, .84, .092), (0, -.090, .925, .064)], C, .06), ball("lip", [.042, -.108, .865], [.112, .112, .180], C, blend=.03, **m_), spl("jaw", [(0, -.170, .38, .120), (0, -.182, .60, .076), (0, -.170, .765, .046)], C, .025))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.17, .070, .515), 58, 10, .062, .056, .052, 0, "#2c1912", C, "#57392a", (.98, .98), .008, face=.10)
    ear = lambda c, i, **w: grp("ear", [ball("shell", [0, .170, 0], [.330, .400, .095], c), ball("root", [0, -.010, -.01], [.150, .170, .110], c, blend=.05), ball("bowl", [0, .180, .062], [.262, .330, .125], i, mode="sub", blend=.012), ball("fold", [.030, .060, .030], [.055, .150, .050], c, blend=.02)], at=[.205, .215, .185], rotate=[-12, 38, -24], blend=.02, **m_, **w)
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.092, .072, .070], SD), ball("nostril", [.026, -.004, .024], [.024, .022, .034], "#7a4440", mode="sub", **m_), box("cleft", [0, -.026, .03], [.008, .05, .03], "#7a4440", mode="sub")], at=[0, -.072, .982])]
    deep = [line("smile", hF, side(), [(.945, -.128), (.86, -.158), (.74, -.160), (.65, -.135)], .0095, "#6b4a3c", .014, 9, **m_), B.groove("philtrum", hF, front, [(0, -.10), (0, -.125), (0, -.150)], [.008, .009, .008], "#6b4a3c", .012), *[ball(f"whisker{i}", R(hF.hits([side()(z, y)])[0][0]), [.018]*3, "#6b4a3c", **m_) for i, (z, y) in enumerate(((.80, -.075), (.86, -.090), (.76, -.105), (.83, -.120)))]]
    H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .14
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); tf = []
    for sg in (1, -1):
        v = side(sg); j = .04*sg
        o = .10*sg; tf += [line(f"thigh{sg}", F, v, [(-1.18-o, 1.30), (-.66-o, 1.14), (-.36-o, .84), (-.40-o, .52)], .060, C, .052, 9, blend=.11), line(f"arm{sg}", F, v, [(.30+o*.5, 1.12), (.17+o*.5, .88), (.22+o*.5, .64), (.38+o*.5, .47)], .046, C, .040, 9, blend=.09)]
        tf += soft(f"haunch{sg}", F, v, [(-1.62, .66, -.12, -.30), (-1.40+j, .56, -.12, -.28)], .100, C, .30, .8)
    tf += soft("rump", F, back, [(-.16, .98, -.02, -.28), (.17, .96, .02, -.28)], .095, C, .22, .8)
    pale = [patches("belly", [*core, *neck], [ball("a", [0, .20, -.35], [1.10, .74, 2.6], PA), ball("chest", [0, .45, 1.20], [.70, .66, .90], PA), *[ball(f"lock{i}", [sg*x, y, z], [.18, .42, .24], PA, rotate=[0, 0, sg*r_]) for sg in (1, -1) for i, (x, y, z, r_) in enumerate(((.30, .66, 1.16, 16), (.40, .52, .30, 30), (.44, .50, -.05, 30), (.44, .50, -.42, 30)))]], PA, .022, blend=.05),
            H("Throat", [patches("chin", mass, [ball("under", [0, -.230, .56], [.30, .17, .84], PA), ball("tip", [0, -.150, .86], [.10, .075, .16], PA)], PA, .009, blend=.02)])]
    # tail: thick at the root, once round the right side of the body, ringed all the way
    tp = [(0, .600, -1.95, .195), (.04, .400, -2.36, .165), (.24, .205, -2.72, .148), (.62, .142, -2.86, .138), (1.02, .124, -2.62, .122), (1.24, .110, -2.12, .106), (1.31, .098, -1.52, .092), (1.29, .086, -.92, .078), (1.20, .074, -.36, .064), (1.06, .062, .12, .050), (.95, .052, .42, .034)]
    cv = curve(tp, 20); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); tail = [spl("tail", tp, SK2, .02)]; u, i = .34, 0
    while u < sl[-1]-.12:
        q, d = at_(u), unit(at_(u+.02)[:3]-at_(u-.02)[:3]); g = q[3]*.52; tail.append(rod(f"ring{i}", q[:3]-d*g*.5, q[:3]+d*g*.5, q[3]+.020-.008*u/sl[-1], SK2, round=.55)); u += q[3]*.98+.030; i += 1
    fl = box("ground", [0, -2, 0], [16, 4, 16], SK, mode="sub")
    Ls = [("Meat", inflate(core, -.11, "#a8443c"), .6), ("Fur_brown", [grp("coat", [*coat, H("Lines", cuts(deep), mode="sub"), H("Eyelids", ec, blend=.02), *tf])], .85), ("Fur_pale", pale, .85), ("Skin_ears_tail", [H("Face", [ear(SK, SK2), *nose]), grp("limbs", [*skin, *tail, fl])], .5), ("Obsidian_eyes", [H("Eyes", ey)], .06)]
    animal_out(AN+"rat", "c02", "Brown rat on all fours, the back arched, the head forward and a little turned, its long tail laid close round the body. Drawn in units of 5 cm inside a shrunk group. Mass: pear-shaped trunk, heavy haunches, folded thin limbs, head a long wedge that ends in a pink nose. Bare skin is a layer of its own: large thin cupped ears, hands with four fingers, long feet with five toes, a tail of overlapping rings. Cut: ear bowls, lids, mouth, nostrils. Added: pale belly and throat with a tufted border, a few large tufts. Mirror: head; the legs stride.",
               "rat", ["pet rat"], ["garden"], Ls, {"Meat": "meat", "Fur_brown": FUR(), "Fur_pale": FUR(), "Skin_ears_tail": "skin", "Obsidian_eyes": "obsidian"}, .05)
    head_spot(AN+"rat", "c02", V(at)+rot(ro)@(V(0, .155, .33)*ln), .54*ln, .05, facing(ro))


# ================================================================ dress (drawn in decimetres)
def dress():
    C, CI, CD, W, WD = "#cf5a7c", "#a34361", "#983d59", "#f3eadb", "#cdbfa9"; t = .10; yw = 6.72
    torso = [*ovals("bodice", [(6.2, 1.30, .98, .0), (7.0, 1.32, 1.00, .0), (7.7, 1.50, 1.12, .03), (8.45, 1.70, 1.22, .06), (9.15, 1.62, 1.08, .02), (9.75, 1.42, .86, -.05)], C), spl("shoulder", [(.40, 10.42, -.12, .36), (.95, 10.32, -.12, .37), (1.45, 10.05, -.12, .36)], C, .28, **m_), ball("bust", [.72, 8.45, .72], [1.35, 1.25, 1.10], C, blend=.35, **m_), ball("blade", [.70, 9.0, -.55], [1.35, 1.6, .95], C, blend=.35, **m_)]
    # skirt: an oval cone with folds that start as small gathers under the band and open to the hem; the inside is the same surface, a cloth's thickness smaller
    g = np.random.default_rng(11); a0, b0, a1, b1 = 1.30, .99, 2.62, 1.98; q = lambda u: u*.72+.28*u*u; ax = lambda u: (a0+(a1-a0)*q(u), b0+(b1-b0)*q(u)); Y = lambda u: yw-u*(yw+.0)
    dd = .36; core = grp("cone", [{**lathe("half", [dd, yw/2, 0], [R([ax(u)[1]-.09-.44*u, Y(u)-yw/2]) for u in (1.08, 1, .8, .6, .4, .2, 0, -.05)], C), **m_}])
    folds, nf = [], 15
    for i in range(nf):
        th = 2*math.pi*(i+g.uniform(-.16, .16))/nf; k = g.uniform(.84, 1.16); sw = g.uniform(-.05, .05); pts = []
        for u, rr in ((-.02, .115), (.16, .150), (.42, .250), (.72, .370), (1.0, .465), (1.06, .480)):
            a, b = ax(u); rr = rr*(k if u > .1 else 1); w = th+sw*u; o = -rr*(.92-.42*min(1, u)); pts.append(((a+o)*math.sin(w), Y(u), (b+o)*math.cos(w), rr))
        folds.append(spl(f"fold{i}", pts, C, .16))
    for i in range(nf):                                   # short gathers between them, gone after a hand's width
        th = 2*math.pi*(i+.5+g.uniform(-.1, .1))/nf; l = g.uniform(.16, .30); folds.append(spl(f"gather{i}", [((ax(u)[0]-rr*.65-dp)*math.sin(th), Y(u), (ax(u)[1]-rr*.65-dp)*math.cos(th), rr) for u, rr, dp in ((-.02, .105, 0), (l*.5, .105, .0), (l, .070, .11))], C, .07))
    skirt_ = [core, *folds]; hem = lambda c, y=0.0: box("hem_cut", [0, y-5, 0], [20, 10, 20], c, mode="sub", blend=.02); top = box("top_cut", [0, yw+4.98, 0], [9, 10, 9], C, mode="sub")
    inner = [bigger([core], -t-.02, CI)[0], *bigger(folds[:nf], -t-.02, CI)]
    stitch_ = [box("hem_line", [0, .34, 0], [9, .012, 9], CD, mode="seam", blend=.022)]
    skirt_g = grp("Skirt", [*skirt_, *stitch_, {**grp("inside", inner), "mode": "sub"}, hem(C), top])
    # puff sleeves: gathered into the armhole and into the cuff
    sl_, cuffs, bores = [], [], []
    for sg in (1, -1):
        S0, E0 = V(sg*1.34, 9.72, -.08), V(sg*2.28, 8.78, .04); d = unit(E0-S0); ln = np.linalg.norm(E0-S0); M = basis(d, (0, 0, 1)); prof = [(-.12, .46), (.05, .60), (.28, .80), (.52, .88), (.76, .80), (.93, .60), (1.0, .50)]
        rad_ = lambda u: float(np.interp(u, [p[0] for p in prof], [p[1] for p in prof])); mid = (S0+E0)/2; pf = lambda e: [R([max(.02, rr-.085+e), (u-.5)*ln]) for u, rr in prof]
        kids = [put("core", M, mid, [lathe("puff", [0, 0, 0], pf(0), C)])]
        for i in range(13):
            th = 2*math.pi*(i+g.uniform(-.15, .15))/13; k = g.uniform(.85, 1.15); kids.append(spl(f"gather{i}", [(*(S0+d*ln*u+M@V(math.sin(th+tw)*(rad_(u)-rr*.55), 0, math.cos(th+tw)*(rad_(u)-rr*.55))), rr) for u, rr, tw in ((-.06, .085, 0), (.14, .120, .02), (.36, .150*k, .05), (.62, .150*k, .05), (.86, .115, .02), (1.0, .085, 0))], C, .075))
        sl_.append(grp("Sleeve"+"LR"[sg < 0], kids, blend=.03))
        cuffs.append(grp("Cuff"+"LR"[sg < 0], [rod("band", E0-d*.06, E0+d*.27, .605, W, round=.22), rod("line", E0+d*.035, E0+d*.045, .7, WD, mode="seam", blend=.016), rod("line2", E0+d*.175, E0+d*.185, .7, WD, mode="seam", blend=.016)]))
        bores += [put("bore", M, mid, [lathe("puff", [0, 0, 0], pf(-.09), CI)]), rod("open", E0-d*.3, E0+d*.8, .455, CI), rod("arm", S0-d*.55, S0+d*.4, .43, CI)]
    F = Cloth(torso); fr, bk = F.fr, F.bk
    hollow = {**grp("hollow", [*bigger(torso, -t, CI), *bores, box("waist", [0, 6.2, 0], [.1, .1, .1], CI)]), "mode": "sub"}
    nz, na, nb = .02, 1.02, .92                         # neck hole: an oval seen from above, deeper in front
    neck = lambda c, e=0: grp("neck_hole", [S("cylinder", "front", [0, 10.66, .95], [2*(1.00+e), 2.1, 2*(1.14+e)], c, axis="z"), S("cylinder", "back", [0, 10.66, -1.09], [2*(1.00+e), 2.1, 2*(.52+e)], c, axis="z", blend=.04)], mode="sub", blend=.02)
    # collar: two round leaves, the bodice's own surface lifted; it lies lower in front than behind
    gap = lambda sg, w: box("gap", [-sg*3+sg*w, 10, 0], [6, 9, 9], W, mode="sub", blend=.16)
    leaf = lambda sg: over_(f"Collar{sg}", torso, [grp("where", [S("cylinder", "front", [0, 10.66, 1.40], [2*1.46, 3.0, 2*1.66], W, axis="z"), S("cylinder", "back", [0, 10.66, -1.55], [2*1.46, 3.0, 2*1.06], W, axis="z", blend=.12), gap(sg, .04)])], .085, W, .035)
    collar = [grp("Collar", [leaf(1), leaf(-1), neck(W), {**hollow, "name": "hollow2"}])]
    # waistband in the trim colour, with a stitched line along both edges
    band = [grp("Waistband", [*[{**x} for x in bigger(torso, .115, W)], box("strip", [0, yw+.16, 0], [9, .46, 9], W, mode="intersect", blend=.05), *[box(f"line{i}", [0, yw+y, 0], [9, .008, 9], WD, mode="seam", blend=.016) for i, y in enumerate((.02, .30))], {**grp("in", bigger(torso, -t, CI)), "mode": "sub"}])]
    # seams, darts, gathers above the band, folds at the arm
    ln_ = lambda n, v, p, w=.024: F.line(n, v, p, w, CD, .004, .02, 4, mode="sub")
    seams = [*[ln_(f"dart{sg}", fr, [(sg*.62, 6.95), (sg*.66, 7.4), (sg*.70, 7.85), (sg*.72, 8.2)]) for sg in (1, -1)], *[ln_(f"back_dart{sg}", bk, [(sg*.66, 6.95), (sg*.70, 7.5), (sg*.72, 8.2)]) for sg in (1, -1)], ln_("placket", bk, [(.14, 6.95), (.14, 7.8), (.14, 8.8), (.14, 10.1)], .030)]
    pull = [F.line(n, v, p, w, C, -w*.62, w*.9, 3, fade=True) for n, v, p, w in (("p5", bk, [(1.15, 9.2), (.95, 8.9), (.86, 8.5)], .10), ("p6", bk, [(-1.15, 9.2), (-.95, 8.9), (-.86, 8.5)], .10))]
    bts, thr, bh = [], [], []
    for i, y in enumerate((9.36, 8.85, 8.34, 7.83, 7.32)):
        o, e = F.frame(bk, (0, y), .03); b, h = button4(f"button{i}", o, e, .125, W, WD); bts.append(b); thr.append(h)
    U = lambda n, k: [grp(n, k, size=.1)]
    bodice = grp("Bodice", [grp("torso", [*torso, *pull]), *sl_, *seams, hollow, neck(C), box("low", [0, yw-5, 0], [20, 10, 20], C, mode="sub")], blend=.0)
    save("everyday/props/clothing/dress", "c02", "Cotton summer dress, empty but filled out as if worn, drawn in decimetres. Mass: a fitted bodice of oval section, an oval cone for the skirt. The skirt's folds begin as small gathers under the waistband and open to the hem; the inside is the same surface a cloth's thickness smaller, so the hem runs in waves. Puff sleeves gathered into armhole and cuff. Cut: hollow bodice and sleeves, round neck, darts, placket, stitched hem. Laid on: round two-leaf collar and waistband as the dress's own surface a little proud, five buttons down the back.",
         T("dress", ["frock", "gown"], {"Cotton": {"material": "cotton", "hollow": True}, "Plastic_buttons": "plastic"}, setting=["home", "shop"]), [L("Cotton", U("Dress", [skirt_g, bodice, *cuff_bore(cuffs, bores), *collar, *band, *thr]), .85), L("Plastic_buttons", U("Buttons", bts), .35)])
def cuff_bore(cuffs, bores): return [grp(c["name"], [*c["children"], {**bores[3*i+1], "mode": "sub"}]) for i, c in enumerate(cuffs)]


# ================================================================ worm (drawn in centimetres)
def worm():
    C, CD, CS, CH, MO = "#df8f86", "#b9665f", "#eaa892", "#e27a78", "#7c3a3a"
    path = [(-3.70, .20, -6.35, .150), (-2.75, .30, -6.75, .265), (-1.10, .38, -6.60, .355), (.75, .41, -5.75, .395), (1.75, .42, -4.15, .415), (1.15, .43, -2.45, .425), (-.75, .43, -1.25, .430), (-2.10, .44, .20, .435), (-1.95, .45, 2.05, .445), (-.45, .47, 3.25, .455), (.70, .58, 4.05, .450), (.95, 1.02, 4.85, .440), (.72, 1.62, 5.30, .425), (.50, 2.12, 5.62, .420), (.40, 2.40, 6.02, .410)]
    cv = curve(path, 24); cv = cv[np.r_[True, np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1) > 1e-6]]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :3], axis=0), axis=1))]; ln = sl[-1]; at_ = lambda u: V(*[np.interp(u, sl, cv[:, i]) for i in range(4)]); dir_ = lambda u: unit(at_(min(ln, u+.06))[:3]-at_(max(0, u-.06))[:3])
    grid = np.linspace(0, ln, 40); base = spl("body", [(*at_(u)[:3], at_(u)[3]*.93) for u in grid], CD)
    s0, s1 = ln*.655, ln*.745; k = [base]; u, i = .10, 0                     # the saddle sits a quarter of the way down from the head
    while u < ln-.18:
        q, d = at_(u), dir_(u); w = max(.17, q[3]*.80)
        if not s0-.05 < u < s1+.05: k.append(rod(f"ring{i}", q[:3]-d*w*.46, q[:3]+d*w*.46, q[3]*(1.0+.012*(i % 2)), C, round=.42, blend=.012))
        u += w; i += 1
    us = np.linspace(s0, s1, 7); k.append(spl("saddle", [(*at_(x)[:3], at_(x)[3]*(1.02 if j in (0, 6) else 1.15)) for j, x in enumerate(us)], CS, .02))
    for j, x in enumerate(np.linspace(s0+.32, s1-.32, 4)): q, d = at_(x), dir_(x); k.append(rod(f"saddle_line{j}", q[:3]-d*.006, q[:3]+d*.006, q[3]*1.6, tone(CS, CD, .35), mode="seam", blend=.022))
    # the front end: smooth, blunt, the small lobe above the mouth pulled forward
    h, d = at_(ln)[:3], unit(V(-.06, -.02, 1)); M = basis((0, 1, 0), d); P_ = lambda x, y, z: h+M@V(x, y, z)
    head = [spl("face", [(*at_(ln-.28)[:3], .430), (*P_(0, 0, -.05), .435), (*P_(0, -.01, .22), .400)], C, .03), ball("lobe", R(P_(0, .08, .40)), [.60, .52, .52], C, blend=.14, rotate=euler(M)), ball("lip", R(P_(0, -.18, .34)), [.52, .34, .46], C, blend=.08, rotate=euler(M)), *[ball(f"cheek{sg}", R(P_(sg*.235, -.075, .42)), [.24, .19, .22], C, blend=.10, rotate=euler(M)) for sg in (1, -1)]]
    F = B.Hide(head); fv = lambda x, y: (P_(x, y, 3), -(M@V(0, 0, 1.)))
    head += [line("smile", F, fv, [(-.235, -.035), (-.150, -.125), (0, -.165), (.150, -.125), (.235, -.035)], .024, MO, .034, 11), *[B.spot(f"blush{sg}", F, fv, (sg*.285, -.080), (.125, .095), CH, .010) for sg in (1, -1)]]
    eyes, rims = [], []
    for sg in (1, -1):
        p, n = F.hits([fv(sg*.150, .130)]); p, n = p[0], unit(n[0]*.6+d*.4); E = np.column_stack([np.cross(unit(V(0, 1, 0)-n*n[1]), n), unit(V(0, 1, 0)-n*n[1]), n])
        rims.append(put(f"rim{sg}", E, p, [S("cylinder", "ring", [0, 0, 0], [.225, .070, .255], CD, axis="z", round=.8)], blend=.03)); eyes.append(put(f"eye{sg}", E, p, [ball("ball", [0, 0, .010], [.180, .210, .150], "#17100f"), ball("light", [.034, .048, .068], [.050, .050, .034], "#f8f5ef")]))
    fl = box("ground", [0, -5.005, 0], [30, 10, 30], C, mode="sub")
    Ls = B.finish([L("Meat", [spl("core", [(*at_(u)[:3], at_(u)[3]*.62) for u in np.linspace(.4, ln-.2, 24)], "#a8443c")], .6), L("Skin", [grp("worm", [*k, grp("Head", [*head, *rims], blend=.02), fl])], .42), L("Eyes", eyes, .06)])
    Ls = [{**l, "shapes": [grp(l["name"], l["shapes"], size=.01)]} for l in Ls]
    save(AN+"worm", "c02", "Earthworm at its true size, about 13 cm across its bends, drawn in centimetres. Mass: one tapering body laid in an S on the ground, its front end raised. Added: a row of rounded rings over a darker core, wider where the body is thicker, a smooth pale saddle a quarter of the way down, a blunt head with a lobe above the mouth. Cut: smile, faint lines in the saddle. Two small shiny eyes. No symmetry.",
         T("worm", ["earthworm"], {"Meat": "meat", "Skin": FUR("skin"), "Eyes": "obsidian"}, setting=["garden"]), Ls)
    head_spot(AN+"worm", "c02", P_(0, .27, .16), .64, .01, R(d*V(1, 0, 1)))


# ================================================================ chocolate bar: bar and sleeve of c03, a new foil (drawn in centimetres)
def chocolate_bar():
    D_ = "food/props/food/chocolate_bar"; j = json.loads((ROOT/D_/"candidates/c03.json").read_text(encoding="utf8"))
    paper = {"#c8a272": "#2f9c98", "#a58052": "#1f706f", "#d8b788": "#4bb3ad"}
    def dye(x): return {k: ([dye(q) for q in v] if k == "children" else paper.get(v, v) if k == "color" else v) for k, v in x.items()}
    FO, FL, FD = "#dfe4ea", "#f3f6f9", "#c3cad3"; g = np.random.default_rng(4); sl = math.degrees(math.atan2(.58, 5.7)); top = lambda z: 2.06+(z+1.2)*.58/5.7
    folds = []                                     # (point on the edge, point where the fold runs out, height, slope of its flat side, colour, way out)
    xs = -4.5; i = 0
    while xs < 4.6:
        h = g.uniform(.12, .27); l = g.uniform(1.8, 5.2); x = xs+h*1.4; folds.append((V(x, top(-1.9), -1.9), V(x+g.uniform(-1.1, 1.1), top(-1.2+l), -1.2+l), h, g.uniform(17, 34)*(1 if g.random() < .5 else -1), (FO, FL, FD)[i % 3], V(0, 1, 0))); xs += h*g.uniform(2.0, 3.0); i += 1
    for n in range(12):                            # others that cross them, further back
        x, z = -4.0+n*.72+g.uniform(-.2, .2), g.uniform(-.2, 2.2); a = g.uniform(-1.2, 1.2)+(math.pi if n % 2 else 0); l = g.uniform(1.3, 2.8); d = V(math.cos(a), 0, math.sin(a)); p, q = V(x, top(z), z), V(x, 0, z)+d*l; q[1] = top(q[2]); folds.append((p, q, g.uniform(.07, .13), g.uniform(15, 28)*(1 if n % 3 else -1), (FL, FD, FO)[n % 3], V(0, 1, 0)))
    for sg in (1, -1):
        for n, y in enumerate((.30, .75, 1.20, 1.70)): y += g.uniform(-.1, .1); folds.append((V(sg*4.70, y, -2.9), V(sg*4.70, y+g.uniform(-.4, .4), g.uniform(.3, 2.2)), g.uniform(.08, .14), g.uniform(17, 32)*(-1)**n, (FD, FO, FL)[n % 3], V(sg, 0, 0)))
    def solid(e, c=None):
        """What the foil encloses, e inside its outer face: a low box with a sloping lid, its edges broken, every fold a tapering ridge."""
        k = [box("block", [0, 1.0-e/2, .4], [2*(4.70-e), 4-e, 8.6+6*e], c or FO), box("lid", [0, top(0)-e-2, 0], [12, 4, 14], c or FO, rotate=[-sl, 0, 0], mode="intersect"), *[box(f"bevel{sg}", R([sg*(4.70-e-.13), top(0)-e*.6-.13, 0]+V(-sg, -1, 0)*8.485), [24, 24, 24], c or FO, rotate=[0, 0, 45], mode="intersect") for sg in (1, -1)]]
        for n, (x, z, rx, rz) in enumerate(facets):          # the lid is crumpled: flat faces that lean this way and that
            M = rot((-sl+rx, 0, rz)); k.append(box(f"facet{n}", R(V(x, top(z)-e-.015, z)-M[:, 1]*12), [24, 24, 24], c or (FO, FL, "#d0d6de")[n % 3], rotate=euler(M), mode="intersect"))
        for n, (p, q, h, th, col, up_) in enumerate(folds):
            a = q-p; l = np.linalg.norm(a); t_ = math.radians(abs(th)); half = h/.58; s_ = 2*half/(math.cos(t_)+math.sin(t_)); M = basis(a, up_)@rot((0, th, 0))
            k.append({**box(f"fold{n}", R((p+q)/2-up_*(half-h+e)), R([s_, l, s_]), c or col, rotate=euler(M)), "cone": .96})
        return k
    # the torn edge: three slanting tears over the top, one down each side, and small notches of all sizes
    tear = [box("t0", [-3.1, 5.4, -4.45], [5.0, 7.6, 6.6], FD, rotate=[0, 9, 0]), box("t1", [.4, 5.4, -4.20], [4.4, 7.6, 6.6], FD, rotate=[0, -7, 0]), box("t2", [3.6, 5.4, -4.65], [4.6, 7.6, 6.6], FD, rotate=[0, 12, 0])]
    for n in range(13): x = -4.4+n*.735+g.uniform(-.18, .18); q = g.uniform(.22, .62); tear.append(box(f"notch{n}", R([x, 5.4, -1.02+g.uniform(-.10, .16)]), R([q, 7.6, q*g.uniform(.8, 1.5)]), FD, rotate=[0, round(g.uniform(25, 65), 1), 0]))
    for sg in (1, -1):
        o = .25*sg; tear += [box(f"side{sg}", [sg*4.9, .6, -5.25+o], [1.7, 5.0, 6.0], FD, rotate=[-14 if sg > 0 else -20, 0, 0])]
        for n, y in enumerate((.25, .72, 1.12, 1.52)): q = g.uniform(.24, .42); tear.append(box(f"side_notch{sg}{n}", R([sg*4.9, y, -2.30+o+(y-.6)*.30+g.uniform(-.08, .08)]), R([1.7, q, q]), FD, rotate=[round(g.uniform(25, 65), 1), 0, 0]))
    tear.append(box("under", [0, 0, -5.4], [8.2, 3.2, 6.6], FD, rotate=[0, 5, 0]))
    foil = grp("foil", [grp("sheet", [grp("outer", solid(0)), {**grp("inner", solid(.115, FD)), "mode": "sub"}, box("bed", [0, .09, .9], [9.2, .18, 6.6], FD)]), *[{**t, "mode": "sub"} for t in tear], box("floor", [0, -5, 0], [30, 10, 30], FD, mode="sub"), box("rear", [0, 0, 9.0], [30, 30, 10], FD, mode="sub")], size=.01)
    Ls = []
    for l in j["layers"]:
        if l["name"] == "Aluminium": l = {**l, "shapes": [foil], "roughness": .30, "metallic": .75}
        if l["name"] == "Paper": l = {**l, "shapes": [dye(x) for x in l["shapes"]]}
        Ls.append(l)
    save(D_, "c04", "Mass: a slab of bevelled squares in a paper sleeve, the foil one thin sheet close round the bar. Cut: a bite with tooth scallops, the sleeve's mouth and fold lines; the foil is a low box with a sloping lid less the same shape a millimetre smaller, torn off along an uneven line. Added: every fold of the foil is one tapering ridge, repeated on its inside, so that the torn edge zigzags like a folded sheet.",
         j["tags"], Ls)


FUN = dict(wolf=wolf, pig=pig, shark=shark, turtle=turtle, rat=rat, dress=dress, worm=worm, chocolate_bar=chocolate_bar)
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
