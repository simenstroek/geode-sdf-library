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
from redo18 import eye_pair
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
    head_spot(AN+"wolf", "c02", V(at)+rot(ro)@(V(0, .20, .30)*ln), .50*ln, 1, facing(ro))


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
    head_spot(AN+"pig", "c02", V(at)+rot(ro)@(V(0, .20, .26)*ln), .60*ln, 1, facing(ro))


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
    # fins: a flat lens for the thickness, a bulging front edge, a hollow rear edge
    def fin(n, A, P, B_, t, c, bulge=.05, sag=.06, **k):
        A, P, B_ = V(*A), V(*P), V(*B_); m = (A+B_)/2; ax = P-m; ln = np.linalg.norm(ax); ch = np.linalg.norm(A-B_)
        def circ(a, b, s_, inner):
            e = b-a; l = np.linalg.norm(e); nr = V(-e[1], e[0])/l; nr = nr if nr@(inner-(a+b)/2) > 0 else -nr; r_ = (l*l/4+s_*s_)/(2*s_); return r_, (a+b)/2+nr*(r_-s_)
        r1, c1 = circ(A, P, bulge*ln, B_); r2, c2 = circ(P, B_, sag*ln, 2*(P+B_)/2-m)
        a1, a2 = 1.50*ln, .78*ch; R1, R2 = (a1*a1+t*t)/(2*t), (a2*a2+t*t*1.2)/(2*t*1.1)
        foil = grp("foil", [box("slab", [0, 0, 0], [2.2*t, 1.86*ln, 1.5*ch+.5*ln], c, round=.0), ball("s1", [R1-t, 0, 0], 2*R1, c, mode="intersect"), ball("s2", [t-R1, 0, 0], 2*R1, c, mode="intersect"), cyl("c1", [R2-1.1*t, 0, 0], R2, 3*ln, c, mode="intersect"), cyl("c2", [1.1*t-R2, 0, 0], R2, 3*ln, c, mode="intersect")], at=R([0, m[1], m[0]]), rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])
        return grp(n, [foil, S("cylinder", "front_edge", [0, c1[1], c1[0]], [2*r1, 1, 2*r1], c, axis="x", mode="intersect", blend=t*.30), S("cylinder", "rear_edge", [0, c2[1], c2[0]], [2*r2, 1, 2*r2], c, axis="x", mode="sub", blend=t*.25), box("root", R([0, *((m+ax*.92)[::-1])]), [1, 2*ln, 4], c, mode="intersect", rotate=[math.degrees(math.atan2(ax[0], ax[1])), 0, 0])], **k)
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
    head_spot(AN+"shark", "c02", (0, yb+.115, 1.02), .27)


FUN = dict(wolf=wolf, pig=pig, shark=shark)
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
