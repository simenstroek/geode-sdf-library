"""REDO 59: unicorn, cougar, yak, llama; gazelle, warthog, orangutan, koala, polar_bear (c03).
Usage: python tools/designs/redo59.py [name ...]   (writes the candidate; no name: all)"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger
from he01 import rot, euler, R, curve
from he22 import leg, hleg
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line
from redo37 import gather, inside
from redo46 import relief, head_group, solid, hoofed, swell, ear_turn, cat_mouth, eye_rings, BEDS
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}
MEAT = "#a8443c"


def out(d, cand, about, is_, aka, setting, layers, mats, size=1, floor=(), shift=(0, 0), **tg):
    """layers: [(name, shapes, roughness)]; centred, drawn at 1/size of life; the layers in `floor` are cut flat at y 0."""
    layers = [(n, [grp(n, k), box("ground", [0, -3, 0], [16, 6, 16], "#8a8078", mode="sub")] if n in floor else k, r) for n, k, r in layers if k]
    Ls = B.finish([L(n, k, r) for n, k, r in layers])
    for l in Ls: g = l["shapes"][0]; g["at"] = R(V(*g["at"])+V(shift[0], 0, shift[1]))
    Ls = [{**l, "shapes": [grp(l["name"], l["shapes"], size=size)]} for l in Ls] if size != 1 else Ls
    save(d, cand, about, T(is_, aka, mats, setting=setting, **tg), Ls)


# ================================================================ unicorn (drawn as a horse, .84 of it in life)
def unicorn():
    C, HF, MZ, IN = "#f1ede6", "#d9b04a", "#e6c6c0", "#e9bdb8"
    RB = ["#e4576a", "#f08a4b", "#f3c94f", "#6fc07a", "#4fa3dc", "#8a74d6"]
    body = B.trunk([(1.10, .53, .195), (1.10, .30, .255), (1.09, .02, .268), (1.125, -.26, .258), (1.185, -.50, .240), (1.170, -.66, .155)], [(1.430, .34, .078), (1.385, .14, .078), (1.355, -.08, .092), (1.375, -.38, .108), (1.330, -.66, .080)], C, [(.915, .42, .11), (.880, .12, .115), (.945, -.22, .110)])
    neck = [spl("neck", [(0, 1.23, .42, .205), (.005, 1.47, .600, .160), (.014, 1.73, .690, .122), (.024, 1.90, .740, .098)], C, .06), spl("crest", [(0, 1.44, .30, .078), (.005, 1.70, .430, .078), (.014, 1.925, .575, .076), (.024, 2.015, .720, .070)], C, .06),
            spl("throat", [(0, 1.04, .57, .155), (.005, 1.28, .720, .118), (.014, 1.54, .790, .088), (.024, 1.73, .800, .078)], C, .06), ball("breast", [.098, 1.03, .640], [.22, .29, .20], C, blend=.03, **m_)]
    hf, hh = dict(r=.070, h=.090, horn=HF), dict(r=.066, h=.086, horn=HF); legs, horn = [], []
    for q, f, j, t, h in (("fl", B.foreleg, leg((.11, 1.40, .37), (.168, 1.08, .60), (.170, .915, .475), (.150, .905, .860), (.142, .560, .800), (.140, .425, .690)), .078, {**hf, "pitch": 58}), ("fr", B.foreleg, leg((-.11, 1.40, .35), (-.168, 1.05, .58), (-.168, .87, .40), (-.145, .50, .430), (-.140, .185, .425), (-.140, 0, .505)), .078, hf),
                          ("hl", B.hindleg, hleg((.14, 1.33, -.40), (.115, 1.17, -.68), (.185, .90, -.27), (.155, .565, -.520), (.148, .185, -.420), (.146, 0, -.330)), .088, hh), ("hr", B.hindleg, hleg((-.14, 1.33, -.44), (-.115, 1.17, -.72), (-.185, .90, -.38), (-.150, .575, -.780), (-.145, .190, -.800), (-.143, 0, -.715)), .088, hh)):
        a, b = f(q, j, t, C, C, h); legs += a; horn += b
    hind = [ball(f"croup{sg}", [sg*.125, 1.245, -.45], [.26, .35, .42], C, blend=.06) for sg in (1, -1)]
    h = B.Head(C)      # fine and dished, small square muzzle
    h.mass(spl("topline", [(0, .08, -.02, .115), (0, .110, .20, .125), (0, .050, .50, .078), (0, .012, .76, .066), (0, -.012, .90, .062)], C), spl("middle", [(0, -.05, .10, .13), (0, -.05, .35, .112), (0, -.058, .60, .074), (0, -.055, .86, .074)], C, .05),
           ball("jowl", [.076, -.105, .150], [.135, .38, .37], C, blend=.035, **m_), spl("jawbone", [(.070, -.225, .20, .044), (.050, -.170, .42, .040), (.032, -.128, .66, .034), (.018, -.120, .82, .034)], C, .03, **m_),
           spl("orbit", [(.105, .130, .16, .042), (.122, .148, .25, .044), (.100, .108, .35, .034)], C, .03, **m_), spl("cheekbone", [(.122, .015, .24, .034), (.098, -.004, .42, .024), (.068, -.014, .58, .016)], C, .025, **m_),
           ball("muzzle", [0, -.048, .870], [.195, .185, .190], C, blend=.05), ball("chin", [0, -.135, .835], [.110, .080, .130], C, blend=.02), ball("lip", [0, -.083, .925], [.155, .095, .110], C, blend=.03), ball("nose_wing", [.064, -.008, .915], [.074, .110, .100], C, blend=.03, rotate=[0, 0, 25], **m_))
    ep = ((.130, .090, .265), 62, 6); swell(h, *ep, .064, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .070, .056, .040, -5, "#5b8cc4", C, "#4a4048", (.60, .74), .010, face=.38)
    muz = [patches("muzzle", mass, [ball("d", [0, -.08, .990], [.46, .46, .34], MZ, rotate=[-20, 0, 0])], MZ, .008)]; MF = B.Hide(bigger(mass, .008)); h.F = MF; h.coat = []
    h.nostril((.072, -.006, .930), 50, (.036, .062), -28, "#8d6a68"); h.line("mouth", [(.970, -.096), (.915, -.104), (.84, -.102), (.75, -.086)], .0150, "#8d6a68", deep=.015); mz = h.coat
    ear = lambda n, x, r_: grp(n, [spl("shell", [(0, -.03, 0, .042), (0, .07, 0, .064), (0, .18, -.010, .052), (0, .275, -.002, .026), (0, .325, .006, .0120)], C), spl("cup", [(0, .035, .058, .026), (0, .09, .056, .048), (0, .18, .040, .036), (0, .265, .024, .013)], IN, .006, mode="sub")], at=[x, .190, -.005], rotate=r_, blend=.03)
    at, ro, ln = (.024, 1.965, .745), (48, 13, -2), .60; H = head_group(at, ro, ln)
    ears = [ear("ear_l", .080, ear_turn(ro, (.24, 1, .04), (.5, 0, 1))), ear("ear_r", -.080, ear_turn(ro, (-.20, 1, .10), (-.35, 0, 1)))]; sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    dock = [spl("dock", [(0, 1.330, -.700, .055), (0, 1.345, -.800, .050), (0, 1.260, -.880, .044)], C, .04)]
    coat = [*body, *hind, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for sg in (1, -1):
        v = side(sg)
        fd += relief(F, v, [([(.32, 1.35), (.46, 1.24), (.58, 1.11), (.60, 1.00)], .020, .015), ([(.17, 1.28), (.14, 1.14), (.19, .99), (.30, .90)], .026, .017), ([(-.19, 1.23), (-.145, 1.10), (-.18, .97)], .022, .014), ([(-.575, 1.28), (-.555, 1.10), (-.51, .95)], .019, .015), ([(-.32, 1.30), (-.29, 1.16), (-.24, 1.03)], .020, .011), ([(.33, 1.36), (.46, 1.47), (.57, 1.60), (.64, 1.72)], .018, .010)], C, f"fold{sg}_")
    # mane: broad wavy locks from the crest, falling to the left, in the order of the rainbow from brow to withers
    HB = lambda p: V(at)+rot(ro)@(V(p)*ln); nk = wrap([(0, 1.30, .30), (.005, 1.52, .500), (.014, 1.75, .620), (.022, 1.90, .690), tuple(HB((0, .02, .02)))]); hair = []; m = 21
    for i in range(m):
        t = .985-.047*i; c = RB[min(5, int(i*6/m))]; c = (c, tone(c, "#ffffff", .24), shade(c, .90))[i % 3]; w = .040*(1, .84, 1.12)[i % 3]; e = (150, 132, 164, 140)[i % 4]; s_ = .016*(1 if i % 2 else -1); d = .19-.05*i/m
        P = [(t, -14), (t+s_*.6, 12), (t-d*.16-s_*.5, 44), (t-d*.40+s_*1.3, 78), (t-d*.70-s_*1.1, 112), (t-d-(.03 if i % 4 == 2 else 0), e)]
        hair.append(B.lay(f"mane{i}", F, nk, P, [w*.60, w, w*1.05, w*.92, w*.66, .0105], [-.2*w, .45*w, .50*w, .55*w, .62*w, .5*w], c, .004))
    for i in range(9):      # some to the right
        t = .95-.105*i; c = RB[min(5, int(i*6/9))]; w = .038*(1, .86, 1.1)[i % 3]; s_ = .014*(-1)**i; hair.append(B.lay(f"mane_r{i}", F, nk, [(t, 8), (t+s_, -22), (t-.04-s_, -54), (t-.09+s_, -88), (t-.14, -114-10*(i % 2))], [w*.6, w, w, w*.74, .0105], [-.2*w, .35*w, .40*w, .45*w, .45*w], (c, tone(c, "#ffffff", .22))[i % 2], .004))
    for i, (P, c, w) in enumerate((([(-.01, .200, -.09), (-.045, .262, .02), (-.070, .232, .130), (-.112, .150, .215), (-.135, .060, .300)], RB[0], .030), ([(.012, .200, -.09), (.030, .266, .02), (.066, .236, .110), (.116, .165, .150), (.150, .090, .130)], RB[1], .029), ([(-.02, .205, -.08), (-.010, .272, .02), (-.028, .246, .125), (-.062, .180, .270), (-.078, .115, .400)], tone(RB[1], "#ffffff", .24), .026))): hair.append(spl(f"forelock{i}", [(*HB(q), w*k) for q, k in zip(P, (.8, 1.05, 1, .72, .36))], c, .003))
    tail = []
    for i, (x, z, l, q) in enumerate(((.108, .040, .66, .042), (.080, -.020, .52, .046), (.040, -.070, .42, .048), (-.004, -.088, .36, .048), (-.050, -.064, .42, .046), (-.090, -.014, .54, .044), (-.108, .050, .70, .040), (.056, .070, .60, .042), (.000, .060, .48, .044), (-.054, .080, .62, .042))):
        c = RB[min(5, i)] if i < 7 else tone(RB[(1, 3, 5)[i-7]], "#ffffff", .24); s_ = .036*(-1)**i
        tail.append(spl(f"tail{i}", [(x*.25, 1.350, -.780+z*.2, q*.66), (x*.62, 1.335, -.890+z*.6, q), (x*.95, 1.160, -.985+z, q*1.12), (x*1.20+s_*.3, .960, -.985+z*1.2+s_, q*1.08), (x*1.28-s_*.2, .760, -1.010+z*1.25-s_, q*.92), (x*1.15+.02, l+.09, -1.055+z*1.2+s_*.5, q*.52), (x+.03, l, -1.100+z*1.1, .0110)], c, .005))
    # horn: a cone wound by two strands
    k = 5.2; rr = lambda u: .47*(1-u)+.07*u; hl = lambda f, a0, u0, u1, m: [(rr(u)*.80*math.cos(a0+u*f), k*u, rr(u)*.80*math.sin(a0+u*f), max(.10, .25*(1-u)+.06)) for u in np.linspace(u0, u1, m)]
    hornk = [lathe("cone", [0, k/2, 0], [[.50, -k/2-.35], [rr(0), -k/2], [rr(.5), 0], [rr(1), k/2], [.03, k/2+.10]], HF), *[spl(f"wind{i}", hl(5*math.pi, i*2*math.pi/3, 0, .93, 26), (HF, "#e8c569", "#e0b954")[i], .03) for i in range(3)]]
    hp = HB((0, .175, .215)); hd = unit(V(math.sin(math.radians(ro[1]))*.72, 1, .72*math.cos(math.radians(ro[1])))); gold = [grp("horn", hornk, at=R(hp), rotate=euler(basis(hd, (0, 0, 1))), size=.1)]
    # the rock it stands on
    ST, ST2 = "#b6ab9c", "#a3988a"; g = np.random.default_rng(5); base = [S("cylinder", "slab", [0, -.075, 0], [.90, .15, 1.86], ST, round=.12)]
    for i in range(11): a = 2*math.pi*(i+.5*g.uniform(-.5, .5))/11; n_ = V(math.sin(a)/.45, 0, math.cos(a)/.93); n_ = unit(n_); q = 1/np.linalg.norm(V(n_[0]*1, 0, n_[2]*1)/V(1/.45, 1, 1/.93)); r_ = math.hypot(n_[0]*.45, n_[2]*.93)*g.uniform(.90, .97); base.append(box(f"facet{i}", R(n_*(r_+.5)+V(0, -.05, 0)), [1.4, 1, 1], ST2, mode="sub", blend=.012, rotate=euler(rot((0, math.degrees(math.atan2(n_[0], n_[2])), 0))@rot((-g.uniform(8, 26), 0, 0)))))
    base += [box("layer", [0, -.070, 0], [3, .30, 3], shade(ST2, .8), mode="seam", rotate=[1.5, 0, 2], blend=.010) if 0 else box("layer", [.0, .42, 0], [3, 1, 3], shade(ST2, .8), mode="seam", rotate=[1.2, 0, 2.5], blend=.011)]
    for i, (x, z, a, w) in enumerate(((.30, .72, 38, .5), (-.34, -.66, 28, .5), (-.36, .52, -62, .4))): base.append(box(f"ledge{i}", [x, .072, z], [w, .15, .34], ST2, mode="sub", blend=.012, rotate=[0, a, 0]))
    up_ = lambda k: [grp("up", k, at=[0, .15, 0])]
    Ls = [("Ceramic", up_([grp("coat", [*coat, *dock, H("Head", ears, blend=.006), H("Lids", ec, blend=.006), *fd, H("Muzzle_cuts", solid(mz), mode="sub")]), H("Muzzle", [grp("pink", [*muz, *mz])])]), .28), ("Ceramic_hooves", up_(horn), .28), ("Gold_horn", up_(gold), .22), ("Ceramic_mane", up_([*hair, *tail]), .28), ("Ceramic_eyes", up_([H("Eyes", ey)]), .10), ("Stone_base", up_([grp("rock", base, at=[0, 0, -.10])]), .8)]
    CR = {"material": "ceramic", "finish": ["painted"]}
    out("everyday/props/decor/unicorn", "c02", "Painted statue of a unicorn stepping forward on a flat rock, one foreleg raised, the neck arched and the chin drawn in. Mass: barrel, arched neck and legs as tapered masses on true joints (shoulder blade, elbow, knee, stifle, hock, fetlock); fine dished head with jowl and small soft muzzle. Horn: a cone wound by two golden strands. Added: long wavy mane, forelock and tail in thick locks that run through the rainbow from brow to withers. Cut: lids, ears, nostrils, mouth, soft folds between the muscles; the rock is a slab cut by tilted planes. No symmetry but the head's.",
        "figurine", ["unicorn", "unicorn statue"], ["home"], Ls, {"Ceramic": {**CR, "hollow": True}, "Ceramic_hooves": CR, "Gold_horn": "gold", "Ceramic_mane": CR, "Ceramic_eyes": CR, "Stone_base": "stone"}, size=.84, depicts="unicorn")
    head_spot("everyday/props/decor/unicorn", "c02", V(at)+V(0, .15, 0)+rot(ro)@(V(0, .150, .185)*ln), .37*ln, .84, facing(ro))


# ================================================================ cougar
def cougar():
    C, W, DK, N, HN = "#d3a06c", "#f3e9da", "#4d3a31", "#b8776a", "#4a423c"
    core = B.trunk([(.560, .36, .112), (.545, .21, .136), (.552, .00, .126), (.578, -.21, .112), (.602, -.38, .120), (.606, -.51, .090)], [(.690, .30, .046), (.664, .14, .046), (.654, -.07, .046), (.690, -.29, .052), (.668, -.49, .046)], C, [(.462, .32, .078), (.436, .11, .084), (.462, -.10, .068), (.516, -.30, .054)], C, .045)
    legs, claws, J = gather(C, ((.066, .700, .20), (.098, .545, .365), (.096, .412, .205), (.082, .200, .250), (.085, 0, .282), (-.075, .105)), ((.074, .672, -.31), (.066, .615, -.485), (.108, .432, -.255), (.082, .222, -.520), (.086, 0, -.450), (.100, -.085)), .050, .062, dict(w=.116, l=.142, h=.064, claw=.006), dict(w=.104, l=.136, h=.060, claw=.006), HN, .034, .038)
    neck = [spl("neck", [(0, .600, .30, .122), (-.003, .685, .430, .104), (-.010, .765, .530, .090)], C, .045), spl("throat", [(0, .520, .36, .092), (-.003, .605, .470, .080), (-.010, .695, .560, .070)], C, .045)]
    at, ro, ln = (-.014, .795, .535), (10, -19, 2), .232; h = B.Head(C)
    h.mass(ball("cranium", [0, .095, .27], [.66, .60, .66], C), ball("cheek", [.180, -.060, .34], [.38, .42, .42], C, blend=.08, **m_), ball("brow", [.128, .180, .480], [.24, .18, .24], C, blend=.07, **m_),
           spl("muzzle", [(0, -.050, .46, .190), (0, -.075, .700, .150)], C, .06), spl("bridge", [(0, .170, .52, .110), (0, .095, .69, .094), (0, .040, .815, .078)], C, .05), spl("jaw", [(0, -.165, .32, .145), (0, -.210, .58, .105)], C, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.158, .090, .60), 28, 6, .076, .052, .044, 10, "#c8b45a", C, "#2a1c16", (.62, .74), .010, face=.44)
    er = dict(at=[.262, .315, .190], rotate=[-6, 24, -30])
    ear = grp("ear", [ball("shell", [0, .090, 0], [.235, .300, .110], C), ball("root", [0, -.030, .01], [.220, .170, .140], C, blend=.03), ball("bowl", [0, .105, .066], [.165, .218, .110], "#ecd8c0", mode="sub", blend=.012)], blend=.03, **er, **m_)
    ear_back = grp("ear_back", [ball("back", [0, .102, -.026], [.222, .288, .086], DK), box("half", [0, .3, .10], [1, 1, .20], DK, mode="sub")], **er, **m_)
    pads = [ball("pad", [.086, -.105, .765], [.232, .205, .240], W, **m_), ball("between", [0, -.090, .805], [.12, .13, .15], W, blend=.03), ball("chin", [0, -.245, .655], [.260, .150, .240], W, blend=.025), ball("lip_side", [.165, -.145, .620], [.16, .17, .28], W, blend=.05, **m_)]
    pads += cat_mouth(mass, pads, W, [("philtrum", front, [(0, .02), (0, -.06), (0, -.115), (0, -.165)], .010, {}), ("smile", front, [(0, -.162), (.046, -.198), (.112, -.208), (.175, -.190), (.225, -.158)], .012, m_)], beds=BEDS[1:4], P0=(.085, -.10, .77))
    face = [patches("pale", mass, [ball("under_eye", [.150, -.030, .64], [.17, .090, .30], W, rotate=[0, 0, -20], **m_), ball("over_eye", [.130, .205, .57], [.13, .075, .24], W, rotate=[0, 0, 16], **m_), ball("jowl", [0, -.340, .36], [.50, .34, .66], W)], W, .007, blend=.03)]
    bars = [patches("bars", mass, [spl("bar", [(.120, .045, .760, .030), (.190, .015, .700, .046), (.245, -.060, .620, .050), (.265, -.150, .540, .020)], DK, **m_)], DK, .016, blend=.01)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.165, .098, .090], N), ball("point", [0, -.032, .004], [.078, .080, .074], N, blend=.025), ball("nostril", [.048, -.014, .034], [.040, .027, .036], "#5a302c", mode="sub", **m_)], at=[0, .016, .870], rotate=[-12, 0, 0])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .04
    tp = [(0, .655, -.530, .046), (0, .590, -.635, .042), (-.006, .420, -.735, .041), (-.018, .250, -.810, .042), (-.036, .150, -.920, .043), (-.056, .130, -1.050, .043), (-.072, .185, -1.165, .041), (-.080, .275, -1.215, .036)]
    tail = [spl("tail", tp, C, .040)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for sg in (1, -1):
        fd += relief(F, side(sg), [([(-.270, .665), (-.235, .570), (-.205, .480)], .016, .010), ([(.085, .610), (.070, .550), (.095, .490)], .015, .007), ([(.225, .690), (.300, .620), (.345, .540)], .014, .008), ([(-.470, .640), (-.465, .540), (-.430, .440)], .014, .008)], C, f"fold{sg}_")
    under = [patches("under", [*core, *neck, *[x for x in legs if x["name"][3:] in ("point", "triceps")]], [spl("belly", [(0, .400, .40, .082), (0, .355, .24, .080), (0, .340, .05, .080), (0, .375, -.14, .070), (0, .440, -.30, .046)], W), ball("chest", [0, .500, .490], [.190, .20, .20], W), ball("throat", [-.008, .620, .600], [.115, .20, .18], W), ball("chin", [-.016, .700, .610], [.13, .12, .16], W), *[ball(f"point{i}", [x, y, .47], [.040, .12, .16], W, rotate=[0, 0, t]) for i, (x, y, t) in enumerate(((.085, .55, -28), (-.088, .56, 28), (.062, .62, -20), (-.070, .635, 20)))]], W, .004, blend=.03)]
    for q, sg in (("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1)):
        f = q[0] == "f"; a, b = (V(J[q][k]) for k in (("elb", "wri") if f else ("sti", "hock"))); d = V(-sg*.044, 0, .006 if f else .022)
        under.append(patches("inner_"+q, [x for x in legs if x["name"] in (q+"_forearm", q+"_gaskin")], [spl("s", [(*(a+d*1.1), .036), (*(a*.45+b*.55+d), .028), (*(b*.95+a*.05+d*.8), .014)], W)], W, .005))
    tip = [spl("tail_tip", [(-.0735, .200, -1.176, .036), (-.077, .235, -1.200, .046), (-.081, .285, -1.218, .043), (-.084, .335, -1.225, .012)], DK)]
    Ls = [("Meat", inflate(core, -.022, MEAT), .6), ("Fur_tawny", [grp("coat", [*coat, H("Head", [*ec, ear], blend=.006), *tail, *fd])], .85), ("Fur_white", [*under, H("Face", face), H("Muzzle", pads)], .85), ("Fur_dark", [*tip, H("Marks", [*bars, ear_back])], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"cougar", "c02", "Cougar on a calm prowl: hips higher than the shoulders on long strong hind legs, small round head turned aside, a very long heavy tail that hangs and curls up at its dark end. Mass: slim trunk with tucked waist, true elbow, wrist, stifle and hock on broad paws; short face with rounded ears. Cut: ear bowls, lids, mouth, nostrils, whisker beds, soft folds between the muscles. Added: white muzzle, chin, brow spots, throat, chest, belly and inner legs proud of the coat; dark bars beside the muzzle, dark backs of the ears. Mirror: head; the legs stride.",
        "cougar", ["mountain lion", "puma"], ["mountain"], Ls, {"Meat": "meat", "Fur_tawny": FUR(), "Fur_white": FUR(), "Fur_dark": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, floor=("Fur_tawny", "Horn_claws"))
    head_spot(AN+"cougar", "c02", V(at)+rot(ro)@(V(0, .24, .29)*ln), .64*ln, 1, facing(ro))


# ================================================================ yak
def hang(n, F, sg, z, y, l, r, c, dz=0, sway=.012, lift=.35, low=.0, blend=.012):
    """A heavy lock that hangs from the flank: on the skin as long as there is any under it, then straight down."""
    P, x0 = [], None; T_ = (0, .30, .66, 1); H_ = [F.hits([side(sg)(z+dz*t, y-l*t)])[0][0] for t in T_]
    for i, (t, h_) in enumerate(zip(T_, H_)):
        ok = abs(h_[1]-(y-l*t)) < .02 and (x0 is None or abs(h_[0]-x0) < .11) and h_[0]*sg > .05; x0 = h_[0] if ok else x0-sg*low*l; P.append((x0+sg*r*(-.70, lift-.45, lift-.20, .30)[i], y-l*t, z+dz*t+sway*(0, 1, -.7, .4)[i], r*(.66, 1, .84, .24)[i]))
    return spl(n, P, c, blend)
def yak():
    C, T1, T2, T3, MZ, N, HF, HO, IN = "#7b5b45", "#7f5e47", "#6a4c39", "#93704f", "#b7a18a", "#3a2c27", "#40352f", "#cfc2a6", "#a07f66"; g = np.random.default_rng(4)
    body = B.trunk([(1.090, .56, .250), (1.070, .32, .330), (1.040, .00, .350), (1.060, -.32, .335), (1.110, -.60, .290), (1.090, -.80, .190)], [(1.500, .50, .120), (1.590, .26, .140), (1.460, -.02, .125), (1.345, -.32, .105), (1.350, -.62, .110), (1.240, -.84, .090)], C, [(.880, .46, .160), (.800, .08, .175), (.840, -.36, .160)], None, .09)
    neck = [spl("neck", [(0, 1.230, .52, .260), (0, 1.230, .78, .225), (.008, 1.215, .98, .180)], C, .09), spl("nape", [(0, 1.500, .40, .110), (0, 1.440, .68, .120), (.010, 1.370, .94, .110)], C, .08), spl("dewlap", [(0, .960, .58, .150), (0, 1.000, .80, .120), (.008, 1.050, .98, .090)], C, .08)]
    legs, horn, J = hoofed(C, ((.120, 1.360, .34), (.205, 1.040, .610), (.205, .800, .420), (.172, .430, .455), (.166, .160, .465), (.166, 0, .535)), ((.150, 1.270, -.46), (.130, 1.100, -.800), (.215, .800, -.420), (.178, .500, -.740), (.168, .165, -.695), (.168, 0, -.610)), .088, .092, dict(r=.080, h=.098, horn=HF, cloven=True, turn=6), dict(r=.075, h=.094, horn=HF, cloven=True, turn=6), (.07, -.07, -.09, .08), .055)
    skirt = [spl("skirt", [(.205, .860, .60, .130), (.265, .760, .30, .150), (.275, .730, -.05, .155), (.265, .750, -.40, .150), (.205, .860, -.76, .135)], C, .08, **m_)]
    at, ro, ln = (.010, 1.235, .940), (30, 17, -2), .560; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .14], [.54, .46, .46], C), spl("topline", [(0, .130, .16, .165), (0, .100, .42, .140), (0, .055, .68, .120), (0, .020, .84, .115)], C, .06), spl("middle", [(.050, -.030, .20, .160), (.040, -.045, .50, .125), (.040, -.055, .82, .115)], C, .05, **m_), ball("jowl", [.110, -.120, .22], [.19, .34, .40], C, blend=.05, **m_), spl("jaw", [(0, -.190, .32, .100), (0, -.180, .60, .085), (0, -.170, .82, .080)], C, .04), spl("orbit", [(.180, .130, .20, .056), (.200, .140, .31, .054), (.160, .105, .43, .042)], C, .04, **m_),
           ball("muzzle", [0, -.045, .880], [.360, .270, .230], C, blend=.05), ball("wing", [.090, .015, .920], [.140, .150, .150], C, blend=.04, **m_))
    ep = ((.190, .070, .33), 60, 4); swell(h, *ep, .062, .36, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .064, .050, .042, -2, "#5a3520", C, "#1d1412", (.80, .84), .010, face=.36)
    muz = [patches("muzzle", mass, [ball("ring", [0, -.050, .930], [.60, .50, .30], MZ, rotate=[-10, 0, 0]), ball("chin", [0, -.230, .82], [.30, .18, .28], MZ)], MZ, .010, blend=.03)]; MF = B.Hide(bigger(mass, .010))
    mo = [B.groove("mouth", MF, side(), [(.975, -.150), (.92, -.150), (.84, -.140), (.74, -.115)], [.013, .015, .015, .011], N, .018, **m_), B.groove("mouth_front", MF, front, [(-.120, -.150), (0, -.158), (.120, -.150)], [.014, .015, .014], N, .016)]
    nose = [patches("pad", [x for x in mass if x["name"] in ("muzzle", "wing", "topline")], [ball("n", [0, .035, 1.000], [.300, .165, .17], N), ball("n2", [0, -.050, 1.010], [.13, .13, .12], N)], N, .020, blend=.03)]; NF = B.Hide(bigger(mass, .020)); no = [ball("nostril", R(NF.hits([look((.095, .035, .92), 34, 6)(0, 0)])[0][0]), [.062, .050, .070], "#120d0c", mode="sub", rotate=[0, 30, 28], blend=.010, **m_)]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.06, 0, .050), (0, .08, 0, .078), (0, .22, -.010, .080), (0, .35, -.010, .046), (0, .410, -.004, .018)], C), spl("cup", [(0, .04, .074, .034), (0, .13, .078, .062), (0, .23, .066, .060), (0, .34, .036, .024)], IN, .008, mode="sub")], at=[sg*.225, .110, .030], rotate=r_, blend=.03)
    def hornk(sg, k):
        P = [(.130, .215, .080, .092), (.300, .235, .060, .088), (.530, .270, .070, .080), (.740, .420, .120, .070), (.835, .680, .150, .055), (.800, .940+k, .100, .036), (.715, 1.110+k, .010, .014)]
        return [spl("horn", [(sg*x, y, z, r) for x, y, z, r in P], HO), *[ball(f"ring{i}", [sg*x, y, z], [.030, 2.16*r, 2.16*r], shade(HO, .86), blend=.012, rotate=[0, 0, sg*t]) for i, (x, y, z, r, t) in enumerate(((.250, .230, .064, .089, 4), (.320, .238, .060, .087, 6), (.390, .245, .062, .085, 8)))]]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07; dock = [spl("dock", [(0, 1.270, -.860, .065), (0, 1.200, -.960, .058), (0, 1.050, -1.000, .055)], C, .05)]
    coat = [*body, *neck, *legs, *skirt, *sk]; F = B.Hide(coat); hair = []; TN = (T1, T2, T1, T3, T2)
    for sg in (1, -1):
        w = .012*sg; u = lambda a: float(g.uniform(-a, a))
        for i, z in enumerate(np.linspace(.66, -.80, 13)): e = min(1, (1-abs(z+.07)/.80)*2.2); hair.append(hang(f"low{sg}{i}", F, sg, z+w+u(.015), .800+.10*(1-e), .400+u(.05)+.04*(i % 2), .066*(1, .88, 1.1)[i % 3], TN[i % 5], dz=-.03+u(.02), sway=.018*(-1)**i))
        for i, z in enumerate(np.linspace(.60, -.76, 11)): hair.append(hang(f"mid{sg}{i}", F, sg, z-w+u(.015), 1.010+u(.02), .360+u(.05), .064*(1.1, .9, 1)[i % 3], TN[(i+2) % 5], dz=-.05+u(.02), sway=.016*(-1)**i))
        for i, z in enumerate((.50, .36, .20, .04, -.14, -.32, -.50, -.68)): hair.append(hang(f"up{sg}{i}", F, sg, z+w+u(.02), 1.215+u(.02)+(.05 if z > .1 else 0), .320+u(.04), .060*(1, .9, 1.1)[i % 3], TN[(i+1) % 5], dz=-.07, sway=.014*(-1)**i, lift=.25))
        for i, (z, y, dz, dy, r) in enumerate(((.40, 1.60, -.10, -.26, .062), (.24, 1.665, -.12, -.26, .066), (.08, 1.60, -.13, -.24, .062), (-.08, 1.50, -.14, -.21, .058), (.55, 1.52, -.07, -.27, .058), (-.30, 1.395, -.15, -.17, .054), (-.52, 1.39, -.15, -.17, .054))): hair.append(soft(f"hump{sg}{i}", F, side(sg), [(z+w, y, dz, dy)], r, TN[i % 5], .35, .22)[0])
        for i, (z, y, dz, dy) in enumerate(((.76, 1.42, -.03, -.24), (.70, 1.24, -.04, -.26), (.86, 1.26, -.02, -.22), (.78, 1.08, -.03, -.26), (.64, 1.03, -.03, -.27))): hair.append(soft(f"neck{sg}{i}", F, side(sg), [(z+w, y, dz, dy)], .056, TN[(i+1) % 5], .45, .22)[0])
    for i, (x, y, l) in enumerate(((-.13, 1.02, .34), (-.045, .985, .40), (.05, .985, .37), (.135, 1.02, .33), (0, 1.07, .26))): p = F.hits([front(x, y)])[0][0]; hair.append(spl(f"beard{i}", [(x, y, p[2]-.03, .044), (x*1.03+.01*(-1)**i, y-l*.35, p[2]-.035, .060), (x*1.0-.008*(-1)**i, y-l*.70, p[2]-.070, .050), (x*.9, y-l, p[2]-.090, .014)], TN[i % 5], .012))
    for i, (x, y, l) in enumerate(((-.17, 1.10, .40), (.17, 1.09, .42), (-.24, .90, .36), (.24, .91, .34), (-.10, .92, .40), (.10, .90, .42))): p = F.hits([back(x, y)])[0][0]; hair.append(spl(f"rump{i}", [(x, y, p[2]+.03, .044), (x*1.02, y-l*.35, p[2]-.008, .060), (x*1.03, y-l*.7, p[2]+.012, .052), (x, y-l, p[2]+.02, .014)], TN[i % 5], .012))
    tail = [spl(f"tail{i}", [(x*.2, 1.200, -.955+z*.2, q*.7), (x, 1.020, -1.030+z, q), (x*1.5, .800, -1.050+z*1.4, q*1.12), (x*1.4, .580, -1.045+z*1.4, q*.85), (x, l, -1.030+z, .015)], TN[i % 5], .012) for i, (x, z, l, q) in enumerate(((0, -.02, .36, .068), (.060, .01, .42, .060), (-.060, .01, .40, .060), (.030, -.060, .48, .054), (-.034, -.055, .44, .054), (0, .055, .46, .054)))]
    # curls on the brow, between the horns
    BF = B.Hide(sk); bv = inside(at, ro, ln, look((0, .16, .16), 0, 48)); curls = [soft(f"curl{i}", BF, bv, [(x, y, dx, dy)], r, TN[i % 5], .5, .3)[0] for i, (x, y, dx, dy, r) in enumerate(((-.10, .14, -.05, -.22, .040), (.10, .15, .05, -.22, .040), (-.035, .18, -.02, -.27, .042), (.045, .17, .02, -.26, .040), (0, .06, .01, -.24, .038), (-.09, .02, -.03, -.18, .034), (.09, .02, .03, -.18, .034)))]
    Ls = [("Beef", inflate(body, -.055, MEAT), .6), ("Fur_brown", [grp("coat", [*coat, *dock, H("Mouth", solid(mo), mode="sub"), H("Nostrils", no, mode="sub"), H("Head", [*ec, ear(1, [-20, 24, -98]), ear(-1, [-20, -24, 104])], blend=.008)])], .85), ("Hair_long_locks", [*hair, *tail, *curls], .9), ("Fur_pale_muzzle", [H("Muzzle", [grp("ring", [*muz, *mo, *no])])], .8), ("Skin_nose", [H("Nose", [grp("pad", [*nose, *no])])], .4), ("Horn", [H("Horns", [grp("horn_l", hornk(1, 0)), grp("horn_r", hornk(-1, .03))])], .4), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"yak", "c02", "Yak standing heavily, the broad head carried low and a little turned before a high shoulder hump. Mass: deep trunk with a hump, short strong legs on true joints with cloven hooves; wide forehead, square muzzle, ears out to the side. Added: the long coat as rows of heavy hanging locks, a skirt round flanks, chest and rump down to the knees, tufts on hump and neck, curls between the horns, a thick bushy tail; wide horns that leave the head sideways and curve up, ringed at the root; pale muzzle ring and dark nose. Cut: lids, ears, nostrils, mouth, hoof clefts. Locks and legs differ left and right.",
        "yak", ["ox"], ["mountain"], Ls, {"Beef": "beef", "Fur_brown": FUR(), "Hair_long_locks": FUR("hair"), "Fur_pale_muzzle": FUR(), "Skin_nose": "skin", "Horn": "horn", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"yak", "c02", V(at)+rot(ro)@(V(0, .200, .22)*ln), .50*ln, 1, facing(ro))


# ================================================================ llama
def llama():
    C, C2, BR, BR2, N, HF, IN = "#efe5d3", "#e4d7c0", "#a5673c", "#93592f", "#5b463c", "#4b3f38", "#dcb8a6"; g = np.random.default_rng(6)
    body = B.trunk([(1.000, .33, .160), (.980, .15, .200), (.975, -.05, .208), (.995, -.25, .200), (1.025, -.42, .160)], [(1.135, .25, .072), (1.120, .02, .078), (1.130, -.22, .086), (1.085, -.44, .076)], C, [(.880, .27, .115), (.850, .02, .120), (.885, -.24, .105)], None, .06)
    neck = [spl("neck", [(0, 1.060, .36, .155), (.002, 1.240, .465, .114), (.006, 1.440, .515, .094), (.010, 1.620, .530, .082)], C, .06), spl("throat", [(0, .960, .42, .110), (.002, 1.140, .520, .078)], C, .06)]
    legs, horn, J = hoofed(C, ((.075, 1.120, .20), (.108, .925, .345), (.108, .770, .230), (.090, .430, .262), (.086, .130, .262), (.086, 0, .302)), ((.090, 1.100, -.28), (.075, .990, -.470), (.124, .790, -.225), (.098, .465, -.462), (.090, .135, -.432), (.090, 0, -.378)), .053, .058, dict(r=.041, h=.052, horn=HF, cloven=True, turn=5), dict(r=.039, h=.050, horn=HF, cloven=True, turn=5), (.050, -.045, -.060, .055), .032)
    thick = []
    for q, sg in (("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1)):      # wool down to knee and hock
        a, b = (V(J[q][k]) for k in (("elb", "wri") if q[0] == "f" else ("sti", "hock"))); thick.append(spl(q+"_wool", [(*a, .088 if q[0] == "f" else .108), (*(a*.5+b*.5), .066 if q[0] == "f" else .074), (*(a*.18+b*.82), .040)], C, .03))
    at, ro, ln = (.012, 1.665, .515), (13, 21, -1), .305; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .16], [.46, .46, .50], C), spl("topline", [(0, .140, .14, .150), (0, .110, .38, .125), (0, .045, .64, .092), (0, .005, .86, .078)], C, .05), spl("middle", [(0, -.03, .20, .170), (0, -.045, .52, .120), (0, -.050, .84, .092)], C, .05), ball("jowl", [.095, -.110, .22], [.18, .32, .36], C, blend=.05, **m_), spl("jaw", [(0, -.170, .30, .090), (0, -.160, .56, .070), (0, -.150, .78, .058)], C, .04), spl("orbit", [(.150, .150, .20, .050), (.170, .160, .31, .050), (.140, .125, .42, .038)], C, .04, **m_),
           ball("upper_lip", [.044, -.050, .910], [.130, .165, .165], C, blend=.022, **m_), ball("lower_lip", [0, -.160, .850], [.135, .080, .160], C, blend=.022))
    ep = ((.165, .080, .34), 58, 4); swell(h, *ep, .082, .36, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .084, .066, .052, -4, "#3b2417", C, "#231814", (.95, .90), .012, face=.36)
    P, N_ = hF.hits([look(*ep)(u, .078) for u in (-.050, -.005, .042, .078)]); lash = [spl(f"lash{i}", [(*(p+n*.014), .018), (*(p+n*.055+V(0, .022, 0)), .015), (*(p+n*.092+V(0, .030, -.020+.012*i)), .010)], "#3a2a20", **m_) for i, (p, n) in enumerate(zip(P, N_))]
    cutl = [B.groove("split", hF, front, [(0, .040), (0, -.02), (0, -.070), (0, -.110)], [.010, .015, .018, .016], N, .030), B.groove("mouth", hF, side(), [(.965, -.115), (.90, -.125), (.80, -.118), (.70, -.095)], [.012, .015, .015, .012], N, .022, **m_), B.groove("nostril", hF, side(), [(.955, -.010), (.915, .020), (.865, .025)], [.014, .022, .014], "#3b2a24", .026, **m_)]
    nose = [patches("nose", [x for x in mass if x["name"] in ("upper_lip", "topline", "middle")], [ball("n", [0, .020, .965], [.17, .14, .13], N)], N, .010), ]
    def ear(sg, r_): x = lambda v: sg*v; return grp("ear", [spl("shell", [(0, -.05, 0, .066), (x(.022), .10, 0, .094), (x(.050), .30, -.012, .090), (x(.034), .48, -.016, .062), (x(-.040), .620, -.008, .024)], C), spl("cup", [(x(.006), .05, .086, .040), (x(.026), .14, .090, .072), (x(.050), .30, .070, .068), (x(.036), .46, .042, .044), (x(-.016), .575, .018, .014)], IN, .008, mode="sub")], at=[sg*.130, .240, .060], rotate=r_, blend=.03)
    ears = [ear(1, [-10, 16, -9]), ear(-1, [-16, -8, 13])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .035
    tail = [spl("tail", [(0, 1.075, -.500, .062), (0, 1.110, -.590, .068), (.004, 1.050, -.665, .064), (.008, .930, -.680, .024)], C, .03)]
    coat = [*body, *neck, *legs, *thick, *sk]; F = B.Hide(coat)
    # brown: saddle, rump and tail, a patch on the left shoulder side, one eye, one knee
    BL = [((.02, 1.120, -.36), (.62, .56, .46)), ((.12, 1.130, -.02), (.42, .42, .40)), ((-.13, 1.120, -.11), (.44, .34, .32)), ((.16, .930, -.40), (.30, .36, .30)), ((-.14, .900, -.46), (.24, .30, .24))]
    isb = lambda p: any((((V(p)-V(c))/(V(d)/2))**2).sum() < .98 for c, d in BL)
    tuf = {C: [], BR: []}
    def tuft(n, v, a, b, da, db, r, F_=F):
        p = F_.hits([v(a+da*.35, b+db*.35)])[0][0]; k = isb(p); i = len(tuf[C])+len(tuf[BR]); col = (BR, BR2, BR)[i % 3] if k else (C, C2, C)[i % 3]; tuf[BR if k else C].append(soft(f"{n}{i}_", F_, v, [(a, b, da, db)], r*(1, .88, 1.12)[i % 3], col, .22, .5)[0])
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = lambda a: float(g.uniform(-a, a))
        for y, zs, l, r in ((1.150, (.20, .07, -.06, -.19, -.32, -.44), .15, .050), (1.045, (.27, .14, .01, -.12, -.26, -.39, -.50), .16, .052), (.930, (.22, .09, -.05, -.18, -.31, -.43), .15, .050), (.850, (.15, .02, -.11), .13, .046)):
            for z in zs: tuft("body", v, z+j+u(.018), y+u(.015), -.030+u(.02), -l+u(.02), r)
        for z, y, l in ((.27, .900, .15), (.33, .980, .15), (-.27, .800, .16), (-.36, .770, .15), (.25, .760, .13), (-.40, .660, .12), (.255, .640, .11)): f = J["f"+("l" if sg > 0 else "r")] if z > 0 else J["h"+("l" if sg > 0 else "r")]; tuft("leg", v, z+(.6*(.05 if sg > 0 else -.045) if y < .7 and z > 0 else 0), y, -.012, -l, .042)
    nk = wrap([(0, 1.02, .34), (.002, 1.240, .465), (.006, 1.440, .515), (.010, 1.640, .533)])
    for i, t in enumerate((.90, .72, .54, .36, .18, .03)):
        for k in range(6 if t < .5 else 5): m = 6 if t < .5 else 5; a = 360*(k+.5*(i % 2))/m-180; tuft("neck", nk, t, a, -.19, 6*(-1)**k, .040+.008*(1-t))
    for x, y in ((-.07, 1.02), (.06, 1.01), (0, 1.09), (-.02, .93), (.075, .91), (-.10, .90)): tuft("chest", front, x, y, x*.1, -.15, .046)
    for x, y in ((-.09, 1.03), (.09, 1.02), (.0, .96), (-.13, .88), (.13, .87)): tuft("rump", back, x, y, x*.1, -.15, .046)
    TF = B.Hide(tail)
    top = [soft(f"crown{i}", B.Hide(sk), inside(at, ro, ln, look((0, .18, .14), 0, 55)), [(x, y, dx, dy)], .030, (C, C2)[i % 2], .5, .4)[0] for i, (x, y, dx, dy) in enumerate(((-.05, .10, -.03, -.20), (.05, .10, .03, -.21), (0, .13, 0, -.24)))]
    tl = [spl(f"tail{i}", [(x*.4, 1.100, -.560, .030), (x, 1.095, -.640+z, .042), (x*1.2, .980, -.690+z, .040), (x, l, -.690+z, .012)], (BR, BR2)[i % 2], .008) for i, (x, z, l) in enumerate(((.040, .01, .86), (-.040, .01, .88), (0, -.030, .83), (.004, .04, .90)))]
    low = [x for x in legs if x["name"][3:] in ("thigh", "ham", "blade", "triceps")]+[x for x in thick if x["name"][0] == "h"]
    brown = [patches("saddle", [*body, *low], [ball(f"b{i}", R(c), R(d), BR) for i, (c, d) in enumerate(BL)], BR, .011, blend=.03), *[{**x, "color": BR} for x in inflate(tail, .008, BR)], *tuf[BR], *tl]
    eyep = [patches("eye_patch", mass, [ball("p", [.20, .055, .33], [.30, .36, .40], BR), ball("p2", [.17, -.08, .30], [.26, .20, .24], BR)], BR, .010, blend=.03)]; PF = B.Hide(bigger(mass, .010))
    knee = [patches("knee", [x for x in legs if x["name"] in ("fr_joint", "fr_cannon", "fr_forearm")], [ball("k", R(V(J["fr"]["wri"])+V(-.01, 0, .03)), [.10, .13, .09], BR)], BR, .005)]
    Ls = [("Meat", inflate(body, -.040, MEAT), .6), ("Fur_cream", [grp("coat", [*coat, H("Cuts", solid(cutl), mode="sub"), H("Head", [*ec, *ears], blend=.008)]), *tuf[C], *top], .9), ("Fur_brown", [*brown, *knee, H("Face", [grp("patch", [*eyep, grp("eye_room", [ball("room", R(PF.hits([look(*ep)(0, 0)])[0][0]), [.17, .150, .19], BR)], mode="sub")])])], .9), ("Skin_nose", [H("Nose", [grp("n", [*nose, *cutl])])], .5), ("Hair_lashes", [H("Lashes", lash)], .8), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"llama", "c03", "Llama standing alert, long woolly neck straight up, the small head turned a little aside, banana ears raised. Mass: round trunk with a level back, thin legs on true joints with small two-toed feet, wool thick down to knee and hock; short wedge of a face with big lashed eyes. Added: the fleece as rows of large soft overlapping clumps, a brown saddle, rump and tail whose border runs out in clumps, a brown patch round one eye and on one knee. Cut: ear bowls, lids, split upper lip, mouth, slanting nostrils. No symmetry but the head's.",
        "llama", ["alpaca", "lama"], ["farm", "mountain"], Ls, {"Meat": "meat", "Fur_cream": FUR(), "Fur_brown": FUR(), "Skin_nose": "skin", "Hair_lashes": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"llama", "c03", V(at)+rot(ro)@(V(0, .220, .20)*ln), .44*ln, 1, facing(ro))


NAMES = ("unicorn", "cougar", "yak", "llama", "gazelle", "warthog", "orangutan", "koala", "polar_bear")
if __name__ == "__main__":
    for n in sys.argv[1:] or [n for n in NAMES if n in globals()]: globals()[n]()
