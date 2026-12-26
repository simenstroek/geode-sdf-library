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
from redo46 import relief, head_group, solid, hoofed, swell, ear_turn, cat_mouth, eye_rings, eye_at, band, BEDS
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


relief_ = relief
def relief(F, v, items, c, n="fold"):
    """Valleys between the muscles, broad and shallow, so that they read as form and not as a carved line."""
    return relief_(F, v, [(p, w*1.7, d*.55) for p, w, d in items], c, n)
def clump(n, F, v, a, b, da, db, r, c, off=(-1.0, -.74, -.46, -.04, .34), size=None, blend=.35):
    """One soft clump of wool or fur from root to tip in the ray function v; None where it would slip off its limb. size: the length it should have in metres."""
    w = 0 if size else .05*(1 if int(1000*abs(a)) % 2 else -1); T_ = (0, .28, .55, .80, 1); x = B.lay(n, F, v, [(a+da*t+w*db*math.sin(math.pi*t), b+db*t-w*da*math.sin(math.pi*t)) for t in T_], [r*q for q in (.62, .96, 1, .80, .34)], [r*q for q in off], c, r*blend)
    l = np.linalg.norm(np.diff(np.array(x["points"])[:, :3], axis=0), axis=1); q = size or math.hypot(da, db); return x if l.max() < .28*q*1.75 and l.sum() < q*1.45 else None


# ================================================================ unicorn (drawn as a horse, .84 of it in life)
def unicorn():
    C, HF, MZ, IN = "#f1ede6", "#d9b04a", "#e6c6c0", "#e9bdb8"
    RB = ["#e4576a", "#f08a4b", "#f3c94f", "#6fc07a", "#4fa3dc", "#8a74d6"]
    body = B.trunk([(1.10, .53, .195), (1.10, .30, .255), (1.09, .02, .268), (1.125, -.26, .258), (1.185, -.50, .240), (1.170, -.66, .155)], [(1.430, .34, .078), (1.385, .14, .078), (1.355, -.08, .092), (1.375, -.38, .108), (1.330, -.66, .080)], C, [(.915, .42, .11), (.880, .12, .115), (.945, -.22, .110)], None, .11)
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
           spl("orbit", [(.105, .130, .16, .042), (.122, .148, .25, .044), (.100, .108, .35, .034)], C, .03, **m_),
           ball("muzzle", [0, -.048, .870], [.195, .185, .190], C, blend=.05), ball("chin", [0, -.135, .835], [.110, .080, .130], C, blend=.02), ball("lip", [0, -.083, .925], [.155, .095, .110], C, blend=.03), ball("nose_wing", [.064, -.008, .915], [.074, .110, .100], C, blend=.03, rotate=[0, 0, 25], **m_))
    ep = ((.130, .090, .265), 62, 6); swell(h, *ep, .064, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .076, .062, .044, -20, "#5b8cc4", C, "#4a4048", (.60, .74), .010, face=.38)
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
    for i, (x, y1, z1, c) in enumerate(((.10, .02, -.10, RB[0]), (.02, .13, -.16, tone(RB[0], "#ffffff", .24)), (-.085, .03, -.12, RB[0]))): hair.append(spl(f"poll{i}", [(*HB((x*.2, .150, -.05)), .026), (*HB((x*.7, .215, -.07)), .034), (*HB((x*1.3, .13+y1*.3, -.15)), .034), (*HB((x*1.75, -.02+y1*.3, -.20+z1*.3)), .026), (*HB((x*1.9, -.17, -.20+z1*.4)), .012)], c, .004))
    tail = []
    for i, (x, z, l, q) in enumerate(((.108, .040, .66, .042), (.080, -.020, .52, .046), (.040, -.070, .42, .048), (-.004, -.088, .36, .048), (-.050, -.064, .42, .046), (-.090, -.014, .54, .044), (-.108, .050, .70, .040), (.056, .070, .60, .042), (.000, .060, .48, .044), (-.054, .080, .62, .042))):
        c = RB[min(5, i)] if i < 7 else tone(RB[(1, 3, 5)[i-7]], "#ffffff", .24); s_ = .036*(-1)**i
        tail.append(spl(f"tail{i}", [(x*.25, 1.350, -.780+z*.2, q*.66), (x*.62, 1.335, -.890+z*.6, q), (x*.95, 1.160, -.985+z, q*1.12), (x*1.20+s_*.3, .960, -.985+z*1.2+s_, q*1.08), (x*1.28-s_*.2, .760, -1.010+z*1.25-s_, q*.92), (x*1.15+.02, l+.09, -1.055+z*1.2+s_*.5, q*.52), (x+.03, l, -1.100+z*1.1, .0110)], c, .005))
    # horn: a cone wound by two strands
    k = 5.2; rr = lambda u: .40*(1-u)+.07*u; hl = lambda f, a0, u0, u1, m: [(rr(u)*.80*math.cos(a0+u*f), k*u, rr(u)*.80*math.sin(a0+u*f), max(.10, .21*(1-u)+.06)) for u in np.linspace(u0, u1, m)]
    hornk = [lathe("cone", [0, k/2, 0], [[.43, -k/2-.35], [rr(0), -k/2], [rr(.5), 0], [rr(1), k/2], [.03, k/2+.10]], HF), *[spl(f"wind{i}", hl(5*math.pi, i*2*math.pi/3, 0, .93, 26), (HF, "#e8c569", "#e0b954")[i], .03) for i in range(3)]]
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
    face = [patches("pale", mass, [ball("over_eye", [.130, .205, .57], [.13, .075, .24], W, rotate=[0, 0, 16], **m_), ball("jowl", [0, -.340, .36], [.50, .34, .66], W)], W, .007, blend=.03)]
    bars = [patches("bars", [x for x in [*mass, *pads] if x.get("mode") != "sub" and x["name"] not in ("cranium", "chin")], [ball("bar", [.232, -.040, .640], [.150, .200, .130], DK, rotate=[0, 0, -14], **m_)], DK, .012, blend=.01)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.165, .098, .090], N), ball("point", [0, -.032, .004], [.078, .080, .074], N, blend=.025), ball("nostril", [.048, -.014, .034], [.040, .027, .036], "#5a302c", mode="sub", **m_)], at=[0, .016, .870], rotate=[-12, 0, 0])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .04
    tp = [(0, .655, -.530, .046), (0, .590, -.635, .042), (-.006, .420, -.735, .041), (-.018, .250, -.810, .042), (-.036, .150, -.920, .043), (-.056, .130, -1.050, .043), (-.072, .185, -1.165, .041), (-.080, .275, -1.215, .036)]
    tail = [spl("tail", tp, C, .040)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    for sg in (1, -1):
        fd += relief(F, side(sg), [([(-.270, .665), (-.235, .570), (-.205, .480)], .016, .010), ([(.085, .610), (.070, .550), (.095, .490)], .015, .007), ([(.225, .690), (.300, .620), (.345, .540)], .014, .008), ([(-.470, .640), (-.465, .540), (-.430, .440)], .014, .008)], C, f"fold{sg}_")
    under = [patches("under", [*core, *neck, *[x for x in legs if x["name"][3:] in ("point", "triceps")]], [spl("belly", [(0, .400, .40, .082), (0, .355, .24, .080), (0, .340, .05, .080), (0, .375, -.14, .070), (0, .440, -.30, .046)], W), ball("chest", [0, .500, .490], [.190, .20, .20], W), ball("throat", [-.008, .620, .600], [.115, .20, .18], W), ball("chin", [-.016, .700, .610], [.13, .12, .16], W)], W, .004, blend=.06)]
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
        ok = abs(h_[1]-(y-l*t)) < .02 and (x0 is None or abs(h_[0]-x0) < .11) and h_[0]*sg > .05; x0 = h_[0] if ok else x0-sg*low*l; P.append((x0+sg*r*(-.70, lift-.45, lift-.20, .30)[i], y-l*t, z+dz*t+sway*(0, 1, -.7, .4)[i], r*(.80, 1, .92, .27)[i]))
    return spl(n, P, c, blend)
def yak():
    C, T1, T2, T3, MZ, N, HF, HO, IN = "#87664d", "#8b6a50", "#785843", "#977455", "#b7a18a", "#3a2c27", "#40352f", "#cfc2a6", "#a07f66"; g = np.random.default_rng(4)
    body = B.trunk([(1.090, .56, .250), (1.070, .32, .330), (1.040, .00, .350), (1.060, -.32, .335), (1.110, -.60, .290), (1.090, -.80, .190)], [(1.500, .50, .120), (1.590, .26, .140), (1.460, -.02, .125), (1.345, -.32, .105), (1.350, -.62, .110), (1.240, -.84, .090)], C, [(.880, .46, .160), (.800, .08, .175), (.840, -.36, .160)], None, .09)
    neck = [spl("neck", [(0, 1.230, .52, .260), (0, 1.230, .78, .225), (.008, 1.215, .98, .180)], C, .09), spl("nape", [(0, 1.500, .40, .110), (0, 1.440, .68, .120), (.010, 1.370, .94, .110)], C, .08), spl("dewlap", [(0, .960, .58, .150), (0, 1.000, .80, .120), (.008, 1.050, .98, .090)], C, .08)]
    legs, horn, J = hoofed(C, ((.120, 1.360, .34), (.205, 1.040, .610), (.205, .800, .420), (.172, .430, .455), (.166, .160, .465), (.166, 0, .535)), ((.150, 1.270, -.46), (.130, 1.100, -.800), (.215, .800, -.420), (.178, .500, -.740), (.168, .165, -.695), (.168, 0, -.610)), .088, .092, dict(r=.080, h=.098, horn=HF, cloven=True, turn=6), dict(r=.075, h=.094, horn=HF, cloven=True, turn=6), (.07, -.07, -.09, .08), .055)
    skirt = [spl("skirt", [(.205, .860, .60, .130), (.265, .760, .30, .150), (.275, .730, -.05, .155), (.265, .750, -.40, .150), (.205, .860, -.76, .135)], C, .08, **m_)]
    at, ro, ln = (.010, 1.235, .940), (30, 17, -2), .560; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .14], [.54, .46, .46], C), spl("topline", [(0, .130, .16, .165), (0, .100, .42, .140), (0, .055, .68, .120), (0, .020, .84, .115)], C, .06), spl("middle", [(.050, -.030, .20, .160), (.040, -.045, .50, .125), (.040, -.055, .82, .115)], C, .05, **m_), ball("jowl", [.110, -.120, .22], [.19, .34, .40], C, blend=.05, **m_), spl("jaw", [(0, -.190, .32, .100), (0, -.180, .60, .085), (0, -.170, .82, .080)], C, .04), spl("orbit", [(.180, .130, .20, .056), (.200, .140, .31, .054), (.160, .105, .43, .042)], C, .04, **m_),
           ball("muzzle", [0, -.045, .880], [.360, .270, .230], C, blend=.05), ball("wing", [.090, .015, .920], [.140, .150, .150], C, blend=.04, **m_))
    ep = ((.190, .070, .33), 60, 4); swell(h, *ep, .062, .36, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .068, .054, .042, -16, "#5a3520", C, "#1d1412", (.80, .84), .010, face=.36)
    muz = [patches("muzzle", mass, [ball("ring", [0, -.050, .930], [.60, .50, .30], MZ, rotate=[-10, 0, 0]), ball("chin", [0, -.230, .82], [.30, .18, .28], MZ)], MZ, .010, blend=.03)]; MF = B.Hide(bigger(mass, .010))
    mo = [B.groove("mouth", MF, side(), [(.975, -.150), (.92, -.150), (.84, -.140), (.74, -.115)], [.013, .015, .015, .011], N, .018, **m_), B.groove("mouth_front", MF, front, [(-.120, -.150), (0, -.158), (.120, -.150)], [.014, .015, .014], N, .016)]
    nose = [patches("pad", [x for x in mass if x["name"] in ("muzzle", "wing", "topline")], [ball("n", [0, .035, 1.000], [.300, .165, .17], N), ball("n2", [0, -.050, 1.010], [.13, .13, .12], N)], N, .020, blend=.03)]; NF = B.Hide(bigger(mass, .020)); no = [ball("nostril", R(NF.hits([look((.095, .035, .92), 34, 6)(0, 0)])[0][0]), [.062, .050, .070], "#120d0c", mode="sub", rotate=[0, 30, 28], blend=.010, **m_)]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.06, 0, .050), (0, .08, 0, .078), (0, .22, -.010, .080), (0, .35, -.010, .046), (0, .410, -.004, .018)], C), spl("cup", [(0, .04, .074, .034), (0, .13, .078, .062), (0, .23, .066, .060), (0, .34, .036, .024)], IN, .008, mode="sub")], at=[sg*.225, .110, .030], rotate=r_, blend=.03)
    def hornk(sg, k):
        P = [(.130, .215, .080, .092), (.290, .228, .062, .088), (.470, .262, .070, .081), (.630, .355, .098, .073), (.745, .515, .130, .063), (.795, .720, .140, .051), (.780, .930+k, .100, .035), (.715, 1.100+k, .020, .014)]
        return [spl("horn", [(sg*x, y, z, r) for x, y, z, r in P], HO), *[ball(f"ring{i}", [sg*x, y, z], [.030, 2.16*r, 2.16*r], shade(HO, .86), blend=.012, rotate=[0, 0, sg*t]) for i, (x, y, z, r, t) in enumerate(((.250, .230, .064, .089, 4), (.320, .238, .060, .087, 6), (.390, .245, .062, .085, 8)))]]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .07; dock = [spl("dock", [(0, 1.270, -.860, .065), (0, 1.200, -.960, .058), (0, 1.050, -1.000, .055)], C, .05)]
    coat = [*body, *neck, *legs, *skirt, *sk]; F = B.Hide(coat); hair = []; TN = (T1, T2, T1, T3, T2)
    for sg in (1, -1):
        w = .012*sg; u = lambda a: float(g.uniform(-a, a))
        for i, z in enumerate(np.linspace(.66, -.80, 14)): e = min(1, (1-abs(z+.07)/.80)*2.2); hair.append(hang(f"low{sg}{i}", F, sg, z+w+u(.015), .800+.10*(1-e), .440+u(.05)+.05*(i % 2), .060*(1, .88, 1.1)[i % 3], TN[i % 5], dz=-.03+u(.02), sway=.018*(-1)**i))
        for i, z in enumerate(np.linspace(.60, -.76, 11)): hair.append(hang(f"mid{sg}{i}", F, sg, z-w+u(.015), 1.010+u(.02), .420+u(.05), .058*(1.1, .9, 1)[i % 3], TN[(i+2) % 5], dz=-.05+u(.02), sway=.016*(-1)**i))
        for i, z in enumerate(np.linspace(.56, -.72, 10)): hair.append(hang(f"up{sg}{i}", F, sg, z+w+u(.015), 1.200+u(.02)+(.06 if z > .1 else 0), .380+u(.04), .056*(1, .9, 1.1)[i % 3], (C, T1, T2, C, T3)[(i+1) % 5], dz=-.07, sway=.014*(-1)**i, lift=.20))
        up = [(z, 1.335+(.10 if z > .02 else 0)+(.02 if z < -.4 else 0), -.10, -.27, .054) for z in (.50, .36, .22, .08, -.06, -.20, -.34, -.48, -.62)]+[(z, 1.550 if z > .1 else 1.500, -.10, -.23, .054) for z in (.52, .38, .24, .10, -.03)]+[(z, 1.655, -.09, -.20, .050) for z in (.36, .22, .08)]
        for i, (z, y, dz, dy, r) in enumerate([*up, (.76, 1.42, -.03, -.24, .052), (.70, 1.24, -.04, -.26, .052), (.86, 1.26, -.02, -.22, .050), (.78, 1.08, -.03, -.26, .052), (.64, 1.03, -.03, -.27, .054)]): hair.append(clump(f"tuft{sg}{i}", F, side(sg), z+w+u(.02), y+u(.02), dz, dy, r*(1, .88, 1.12)[i % 3], (C, T1, C, T2)[i % 4], blend=.25))
    for i, (x, y, l) in enumerate(((-.13, 1.02, .34), (-.045, .985, .40), (.05, .985, .37), (.135, 1.02, .33), (0, 1.07, .26))): p = B.Hide([*body, *neck, *skirt]).hits([front(x, y)])[0][0]; hair.append(spl(f"beard{i}", [(x, y, p[2]-.03, .044), (x*1.03+.01*(-1)**i, y-l*.35, p[2]-.035, .060), (x*1.0-.008*(-1)**i, y-l*.70, p[2]-.070, .050), (x*.9, y-l, p[2]-.090, .014)], TN[i % 5], .012))
    for i, (x, y, l) in enumerate(((-.17, 1.10, .40), (.17, 1.09, .42), (-.24, .90, .36), (.24, .91, .34), (-.10, .92, .40), (.10, .90, .42))): p = F.hits([back(x, y)])[0][0]; hair.append(spl(f"rump{i}", [(x, y, p[2]+.03, .044), (x*1.02, y-l*.35, p[2]-.008, .060), (x*1.03, y-l*.7, p[2]+.012, .052), (x, y-l, p[2]+.02, .014)], TN[i % 5], .012))
    tail = [spl(f"tail{i}", [(x*.2, 1.200, -.955+z*.2, q*.7), (x, 1.020, -1.030+z, q), (x*1.5, .800, -1.050+z*1.4, q*1.12), (x*1.4, .580, -1.045+z*1.4, q*.85), (x, l, -1.030+z, .015)], TN[i % 5], .012) for i, (x, z, l, q) in enumerate(((0, -.02, .36, .068), (.060, .01, .42, .060), (-.060, .01, .40, .060), (.030, -.060, .48, .054), (-.034, -.055, .44, .054), (0, .055, .46, .054)))]
    # curls on the brow, between the horns
    BF = B.Hide(sk); bv = inside(at, ro, ln, look((0, .16, .16), 0, 48)); curls = [soft(f"curl{i}", BF, bv, [(x, y, dx, dy)], r, TN[i % 5], .5, .3)[0] for i, (x, y, dx, dy, r) in enumerate(((-.10, .14, -.05, -.22, .040), (.10, .15, .05, -.22, .040), (-.035, .18, -.02, -.27, .042), (.045, .17, .02, -.26, .040), (0, .06, .01, -.24, .038), (-.09, .02, -.03, -.18, .034), (.09, .02, .03, -.18, .034)))]
    Ls = [("Beef", inflate(body, -.055, MEAT), .6), ("Fur_brown", [grp("coat", [*coat, *dock, H("Mouth", solid(mo), mode="sub"), H("Nostrils", no, mode="sub"), H("Head", [*ec, ear(1, [-20, 24, -98]), ear(-1, [-20, -24, 104])], blend=.008)])], .85), ("Hair_long_locks", [*[x for x in hair if x], *tail, *curls], .9), ("Fur_pale_muzzle", [H("Muzzle", [grp("ring", [*muz, *mo, *no])])], .8), ("Skin_nose", [H("Nose", [grp("pad", [*nose, *no])])], .4), ("Horn", [H("Horns", [grp("horn_l", hornk(1, 0)), grp("horn_r", hornk(-1, .03))])], .4), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"yak", "c02", "Yak standing heavily, the broad head carried low and a little turned before a high shoulder hump. Mass: deep trunk with a hump, short strong legs on true joints with cloven hooves; wide forehead, square muzzle, ears out to the side. Added: the long coat as rows of heavy hanging locks, a skirt round flanks, chest and rump down to the knees, tufts on hump and neck, curls between the horns, a thick bushy tail; wide horns that leave the head sideways and curve up, ringed at the root; pale muzzle ring and dark nose. Cut: lids, ears, nostrils, mouth, hoof clefts. Locks and legs differ left and right.",
        "yak", ["ox"], ["mountain"], Ls, {"Beef": "beef", "Fur_brown": FUR(), "Hair_long_locks": FUR("hair"), "Fur_pale_muzzle": FUR(), "Skin_nose": "skin", "Horn": "horn", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"yak", "c02", V(at)+rot(ro)@(V(0, .200, .22)*ln), .57*ln, 1, facing(ro))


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
    lash = [B.lay("lash", hF, look(*ep), [(-.062, .030), (-.020, .066), (.035, .070), (.080, .040), (.104, .012)], [.010, .015, .017, .015, .010], [.004, .010, .014, .014, .012], "#3a2a20", **m_)]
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
        p = F_.hits([v(a+da*.35, b+db*.35)])[0][0]; k = isb(p); i = len(tuf[C])+len(tuf[BR]); col = (BR, BR2, BR)[i % 3] if k else (C, C2, C)[i % 3]; q = clump(f"{n}{i}_", F_, v, a, b, da, db, r*(1, .88, 1.12)[i % 3]*1.12, col); q and tuf[BR if k else C].append(q)
    for sg in (1, -1):
        v = side(sg); j = .02*sg; u = lambda a: float(g.uniform(-a, a))
        for y, zs, l, r in ((1.165, (.21, .10, -.01, -.12, -.23, -.34, -.45), .15, .046), (1.080, (.27, .155, .045, -.065, -.175, -.285, -.395, -.50), .15, .048), (.985, (.21, .10, -.01, -.12, -.23, -.34, -.45), .15, .048), (.895, (.155, .045, -.065, -.175, -.285, -.395), .14, .046), (.825, (.10, -.01, -.12), .12, .042)):
            for z in zs: tuft("body", v, z+j+u(.018), y+u(.015), -.030+u(.02), -l+u(.02), r)
        for z, y, l in ((.27, .900, .15), (.33, .980, .15), (-.27, .800, .16), (-.36, .770, .15), (.25, .760, .13), (-.40, .660, .12), (.255, .640, .11)): f = J["f"+("l" if sg > 0 else "r")] if z > 0 else J["h"+("l" if sg > 0 else "r")]; tuft("leg", v, z+(.6*(.05 if sg > 0 else -.045) if y < .7 and z > 0 else 0), y, -.012, -l, .042)
    zc = lambda y: float(np.interp(y, (1.0, 1.10, 1.24, 1.44, 1.62), (.36, .43, .485, .520, .535)))
    for i, y in enumerate((1.560, 1.475, 1.390, 1.300, 1.205, 1.110)):
        m = (6, 6, 7, 7, 8, 8)[i]
        for k in range(m):
            az = 360*(k+.5*(i % 2)+.15*float(g.uniform(-1, 1)))/m
            if y < 1.25 and 120 < az % 360 < 240: continue
            v = lambda a_, y_: (lambda q: (V(.004+math.sin(math.radians(a_))*2, y_, zc(y_)+math.cos(math.radians(a_))*2), -V(math.sin(math.radians(a_)), 0, math.cos(math.radians(a_)))))(0)
            q = clump(f"neck{i}_{k}", F, v, az, y, 7*(-1)**k, -.135, .040*(1, .9, 1.1)[k % 3]+.010*(i/5), (C, C2, C)[(i+k) % 3], size=.15); q and tuf[C].append(q)
    for x, y in ((-.07, 1.02), (.06, 1.01), (0, 1.09), (-.02, .93), (.075, .91), (-.10, .90)): tuft("chest", front, x, y, x*.1, -.15, .046)
    for x, y in ((-.09, 1.03), (.09, 1.02), (-.13, .90), (.13, .89)): tuft("rump", back, x, y, x*.1, -.15, .046)
    TF = B.Hide(tail)
    top = [soft(f"crown{i}", B.Hide(sk), inside(at, ro, ln, look((0, .18, .14), 0, 55)), [(x, y, dx, dy)], .036, (C, C2)[i % 2], .05, .5)[0] for i, (x, y, dx, dy) in enumerate(((-.05, .10, -.03, -.20), (.05, .10, .03, -.21), (0, .13, 0, -.24)))]
    tl = [spl(f"tail{i}", [(x*.4, 1.100, -.560, .030), (x, 1.095, -.640+z, .042), (x*1.2, .980, -.690+z, .040), (x, l, -.690+z, .012)], (BR, BR2)[i % 2], .008) for i, (x, z, l) in enumerate(((.040, .01, .86), (-.040, .01, .88), (0, -.030, .83), (.004, .04, .90)))]
    low = [x for x in legs if x["name"][3:] in ("thigh", "ham", "blade", "triceps")]+[x for x in thick if x["name"][0] == "h"]
    brown = [patches("saddle", [*body, *low], [ball(f"b{i}", R(c), R(d), BR) for i, (c, d) in enumerate(BL)], BR, .011, blend=.03), *[{**x, "color": BR} for x in inflate(tail, .008, BR)], *tuf[BR], *tl]
    eyep = [patches("eye_patch", mass, [ball("p", [.20, .055, .33], [.30, .36, .40], BR), ball("p2", [.17, -.08, .30], [.26, .20, .24], BR)], BR, .010, blend=.03)]; PF = B.Hide(bigger(mass, .010))
    knee = [patches("knee", [x for x in legs if x["name"] in ("fr_joint", "fr_cannon", "fr_forearm")], [ball("k", R(V(J["fr"]["wri"])+V(-.01, 0, .03)), [.10, .13, .09], BR)], BR, .005)]
    Ls = [("Meat", inflate(body, -.040, MEAT), .6), ("Fur_cream", [grp("coat", [*coat, H("Cuts", solid(cutl), mode="sub"), H("Head", [*ec, *ears], blend=.008)]), *tuf[C], *top], .9), ("Fur_brown", [*brown, *knee, H("Face", [grp("patch", [*eyep, grp("eye_room", [ball("room", R(PF.hits([look(*ep)(0, 0)])[0][0]), [.158, .128, .17], BR)], mode="sub")])])], .9), ("Skin_nose", [H("Nose", [grp("n", [*nose, *cutl])])], .5), ("Hair_lashes", [H("Lashes", lash)], .8), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"llama", "c03", "Llama standing alert, long woolly neck straight up, the small head turned a little aside, banana ears raised. Mass: round trunk with a level back, thin legs on true joints with small two-toed feet, wool thick down to knee and hock; short wedge of a face with big lashed eyes. Added: the fleece as rows of large soft overlapping clumps, a brown saddle, rump and tail whose border runs out in clumps, a brown patch round one eye and on one knee. Cut: ear bowls, lids, split upper lip, mouth, slanting nostrils. No symmetry but the head's.",
        "llama", ["alpaca", "lama"], ["farm", "mountain"], Ls, {"Meat": "meat", "Fur_cream": FUR(), "Fur_brown": FUR(), "Skin_nose": "skin", "Hair_lashes": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"llama", "c03", V(at)+rot(ro)@(V(0, .220, .20)*ln), .44*ln, 1, facing(ro))


# ================================================================ gazelle
def gazelle():
    C, W, K, N, HF, HO, IN = "#cc9560", "#f5eee1", "#4a332a", "#2b2321", "#3b322d", "#6e6259", "#ecd3c2"
    body = B.trunk([(.655, .30, .094), (.645, .17, .124), (.642, .00, .124), (.660, -.18, .112), (.686, -.32, .112), (.690, -.41, .080)], [(.797, .20, .038), (.776, .05, .040), (.776, -.12, .042), (.796, -.27, .048), (.752, -.415, .040)], C, [(.566, .22, .056), (.549, .04, .060), (.588, -.16, .046), (.632, -.28, .034)], None, .075)
    neck = [spl("neck", [(0, .715, .235, .108), (-.002, .840, .320, .077), (-.006, .955, .368, .060), (-.010, 1.045, .385, .053)], C, .038), spl("throat", [(0, .640, .300, .080), (-.002, .755, .372, .062), (-.006, .880, .408, .048), (-.010, .985, .412, .043)], C, .038), ball("breast", [0, .635, .330], [.135, .16, .12], C, blend=.03)]
    legs, horn, J = hoofed(C, ((.050, .775, .175), (.073, .605, .285), (.072, .500, .185), (.062, .285, .213), (.060, .105, .218), (.060, 0, .250)), ((.063, .745, -.220), (.054, .665, -.390), (.084, .520, -.155), (.069, .325, -.372), (.064, .108, -.350), (.064, 0, -.304)), .036, .042, dict(r=.031, h=.050, horn=HF, cloven=True, turn=5), dict(r=.029, h=.048, horn=HF, cloven=True, turn=5), (-.050, .035, .055, -.060), .024)
    h = B.Head(C)
    h.mass(ball("cranium", [0, .085, .16], [.42, .42, .48], C), spl("topline", [(0, .115, .20, .155), (0, .080, .44, .118), (0, .015, .70, .084), (0, -.015, .87, .070)], C, .05), spl("middle", [(0, -.045, .20, .145), (0, -.060, .48, .105), (0, -.068, .82, .072)], C, .05), ball("jowl", [.082, -.095, .22], [.16, .31, .36], C, blend=.04, **m_), spl("jaw", [(0, -.150, .30, .078), (0, -.138, .56, .058), (0, -.122, .80, .048)], C, .04), spl("orbit", [(.140, .125, .19, .050), (.160, .140, .29, .050), (.130, .100, .40, .036)], C, .035, **m_), ball("muzzle", [0, -.045, .870], [.185, .170, .185], C, blend=.04))
    ep = ((.150, .080, .31), 58, 6); swell(h, *ep, .082, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .084, .064, .050, -6, "#3f2517", W, "#1c1411", (.95, .84), .010, face=.38); P, N_ = eye_at(hF, *ep)
    white = [patches("pale", mass, [spl("stripe", [(.170, .150, .30, .085), (.125, .080, .52, .055), (.080, .035, .70, .046), (.050, .000, .84, .040)], W, **m_), ball("muzzle", [0, -.060, .900], [.30, .22, .16], W), ball("chin", [0, -.205, .66], [.24, .16, .52], W)], W, .010, blend=.02)]; MF = B.Hide(bigger(mass, .010))
    dark = [patches("cheek", mass, [spl("line", [(.165, .000, .400, .026), (.135, -.030, .540, .036), (.100, -.045, .680, .032), (.078, -.050, .790, .010)], K, **m_)], K, .017, blend=.01), patches("nose_spot", mass, [spl("spot", [(0, .16, .50, .034), (0, .11, .66, .050), (0, .07, .78, .030)], K)], K, .014)]
    pcut = [B.groove("mouth", MF, side(), [(.945, -.092), (.89, -.102), (.81, -.104), (.725, -.086)], [.012, .013, .013, .010], "#4a332a", .018, **m_)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.150, .110, .100], N), ball("top", [0, .036, -.030], [.115, .065, .085], N, blend=.02), ball("nostril", [.044, .000, .042], [.030, .042, .030], "#0b0808", mode="sub", rotate=[0, 0, -24], **m_), box("cleft", [0, -.040, .044], [.008, .055, .03], "#0b0808", mode="sub")], at=[0, -.020, .935], rotate=[-8, 0, 0])]
    def ear(n, sg, r_): return grp(n, [spl("shell", [(0, -.05, 0, .052), (0, .10, 0, .092), (0, .30, -.010, .096), (0, .47, -.010, .056), (0, .60, -.004, .018)], C), spl("cup", [(0, .04, .084, .036), (0, .14, .088, .072), (0, .30, .074, .074), (0, .46, .040, .034), (0, .55, .020, .013)], IN, .008, mode="sub")], at=[sg*.170, .175, .050], rotate=r_, blend=.035)
    ears = [ear("ear_l", 1, [-10, 30, -50]), ear("ear_r", -1, [-4, -24, 56])]
    at, ro, ln = (-.010, 1.080, .378), (17, -20, 1), .282; H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .03
    def ringed(sg, k):      # lyre-shaped: back and apart, the tips forward again; rings to three quarters of its length
        p = [(.078, .200, .150, .064), (.095, .420, .075, .063), (.150, .700, -.030, .058), (.225, .980+k, -.075, .049), (.255, 1.230+k, -.010, .037), (.225, 1.440+k, .110, .024)]; q = curve(p, 14); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; o = [spl("horn", [(sg*x, y, z, r) for x, y, z, r in p], HO)]
        for i in range(11):
            u = .105+.088*i; c = V(*[np.interp(u, l, q[:, a]) for a in range(4)]); d = V(*[np.interp(u+.02, l, q[:, a]) for a in range(3)])-c[:3]; o.append(ball(f"ring{i}", R([sg*c[0], c[1], c[2]]), R([2.36*c[3], .044, 2.36*c[3]]), "#5d524a", blend=.012, rotate=euler(basis(V(sg*d[0], d[1], d[2]), (0, 0, 1)))))
        return o
    hrn = [grp("horn_l", ringed(1, 0)), grp("horn_r", ringed(-1, .02))]
    bodyF = [*body, *neck, *legs]; F = B.Hide([*bodyF, *sk]); fd = []; low = [x for x in legs if x["name"][3:] in ("triceps", "point", "ham", "thigh", "blade")]
    for sg in (1, -1): fd += relief(F, side(sg), [([(.165, .765), (.200, .700), (.240, .635), (.270, .580)], .010, .006), ([(-.300, .735), (-.295, .630), (-.280, .540)], .010, .006)], C, f"fold{sg}_")
    belly = [patches("under", [*body, *neck[2:], *[x for x in legs if x["name"][3:] in ("triceps", "point")]], [spl("b", [(0, .470, .31, .080), (0, .455, .20, .098), (0, .438, .04, .100), (0, .475, -.14, .096), (0, .550, -.27, .070)], W), spl("side", [(.10, .545, .16, .048), (.112, .545, .02, .056), (.100, .578, -.13, .046)], W, **m_)], W, .004, blend=.03),
             patches("rump", [*body, *low], [ball("r", [.040, .690, -.470], [.110, .240, .150], W, **m_), ball("d", [0, .590, -.440], [.110, .16, .16], W)], W, .005, blend=.02), patches("throat", neck[:2], [ball("t", [-.012, 1.010, .455], [.080, .13, .08], W)], W, .003)]
    for q, sg in (("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1)):
        f = q[0] == "f"; a, b = (V(J[q][k]) for k in (("elb", "wri") if f else ("sti", "hock"))); d = V(-sg*.030, 0, .004 if f else .016); belly.append(patches("inner_"+q, [x for x in legs if x["name"] in (q+"_forearm", q+"_gaskin")], [spl("s", [(*(a+d*1.1), .028), (*(a*.45+b*.55+d), .021), (*(b*.95+a*.05+d*.8), .010)], W)], W, .004))
    st = [band(f"stripe{sg}", F, side(sg), [(.215, .628), (.130, .640), (.010, .646), (-.110, .668), (-.185, .702)], [0, .034, .042, .036, 0]) for sg in (1, -1)]+[band(f"hip{sg}", F, back, [(sg*.070, .775), (sg*.082, .690), (sg*.080, .610)], [0, .013, 0]) for sg in (1, -1)]
    stripe = [patches("side_stripe", [*body, *low], st, K, .008, blend=0)]
    tail = [spl("tail", [(0, .755, -.435, .028), (0, .730, -.480, .025), (0, .660, -.505, .020)], C, .015)]; tuft = [spl("tuft", [(0, .695, -.500, .019), (0, .635, -.512, .026), (.003, .570, -.512, .022), (.005, .510, -.500, .0102)], K), spl("tuft2", [(.010, .670, -.506, .014), (.020, .600, -.518, .017), (.018, .535, -.512, .0102)], K, .004)]
    Ls = [("Venison", inflate(body, -.022, MEAT), .6), ("Fur_tan", [grp("coat", [*bodyF, *sk, *tail, H("Head", [*ec, *ears], blend=.006), *fd, H("Mouth", solid(pcut), mode="sub")])], .85), ("Fur_white", [grp("white", belly), *eye_rings([*neck, *sk], P, at, ro, ln, (.235, .215, .27), (.130, .118, .150), 12, W, .0030), H("Face", [grp("pale", [*white, *pcut])])], .85), ("Fur_dark_stripe", [*stripe, *tuft, H("Face_marks", dark)], .85), ("Horn", [H("Horns", hrn)], .5), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"gazelle", "c02", "Gazelle standing alert on thin straight legs, the slim neck upright, head turned aside, ears spread. Mass: narrow deep chest, tucked belly, level back, legs on true joints (shoulder blade, elbow, knee, stifle, hock, fetlock) with small cloven hooves; fine wedge of a head. Horns: lyre-shaped, back and then forward, a ring every few centimetres. Added: broad dark stripe along each flank over a white belly, white rump and inner legs, white and dark lines from eye to muzzle, all proud of the coat with crisp borders; short dark tail. Cut: ears, lids, nostrils, mouth, hoof clefts. Mirror: head; legs and horns differ a little.",
        "gazelle", ["antelope"], ["forest"], Ls, {"Venison": "venison", "Fur_tan": FUR(), "Fur_white": FUR(), "Fur_dark_stripe": FUR(), "Horn": "horn", "Skin_nose": "skin", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"gazelle", "c02", V(at)+rot(ro)@(V(0, .20, .20)*ln), .40*ln, 1, facing(ro))


# ================================================================ warthog
def warthog():
    C, D, SN, K, K2, HF, TU, IN = "#a59284", "#97857a", "#b89c91", "#54423a", "#6b5649", "#453a35", "#efe4c9", "#b89a8c"; g = np.random.default_rng(9)
    body = B.trunk([(.535, .34, .140), (.525, .18, .182), (.515, .00, .192), (.528, -.20, .182), (.558, -.38, .152), (.555, -.49, .100)], [(.715, .29, .064), (.700, .10, .060), (.680, -.10, .060), (.688, -.32, .064), (.640, -.48, .054)], C, [(.405, .25, .086), (.372, .00, .098), (.412, -.25, .078)], None, .05)
    neck = [spl("neck", [(0, .575, .34, .155), (.002, .605, .48, .138), (.006, .615, .60, .118)], C, .05), spl("throat", [(0, .470, .38, .110), (.002, .500, .52, .098)], C, .05)]
    legs, horn, J = hoofed(C, ((.072, .665, .20), (.108, .515, .350), (.108, .395, .240), (.090, .225, .268), (.087, .085, .274), (.087, 0, .306)), ((.080, .625, -.29), (.068, .545, -.465), (.116, .400, -.215), (.093, .262, -.425), (.088, .090, -.405), (.088, 0, -.360)), .046, .050, dict(r=.040, h=.052, horn=HF, cloven=True, turn=5), dict(r=.038, h=.050, horn=HF, cloven=True, turn=5), (.060, -.055, -.050, .070), .030)
    at, ro, ln = (.008, .640, .560), (31, 18, -2), .450; h = B.Head(C)
    h.mass(ball("cranium", [0, .070, .12], [.52, .44, .46], C), spl("face", [(.075, .110, .16, .130), (.065, .060, .42, .130), (.055, .005, .68, .115), (.045, -.030, .88, .105)], C, .06, **m_), ball("jowl", [.150, -.110, .22], [.24, .36, .42], C, blend=.06, **m_), spl("jaw", [(0, -.180, .28, .130), (0, -.165, .58, .110), (0, -.150, .82, .085)], C, .05),
           spl("brow", [(.110, .235, .12, .050), (.165, .215, .22, .056), (.170, .160, .34, .042)], C, .045, **m_), ball("tusk_root", [.150, -.060, .715], [.190, .200, .270], C, blend=.05, **m_), ball("snout", [0, -.035, .930], [.350, .275, .200], C, blend=.05))
    wart = [ball("wart_eye", [.300, .010, .330], [.225, .125, .150], C, blend=.030, rotate=[0, 18, -22], **m_), ball("wart_tip", [.385, -.025, .305], [.110, .070, .080], C, blend=.040, rotate=[0, 18, -22], **m_), ball("wart_nose", [.195, .085, .610], [.120, .110, .130], C, blend=.030, rotate=[0, 0, -30], **m_)]
    ep = ((.165, .130, .275), 48, 10); swell(h, *ep, .054, .36, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .058, .046, .036, -6, "#6b4326", C, "#1d1412", (.74, .84), .010, face=.40)
    cutl = [B.groove("mouth", hF, side(), [(.985, -.115), (.90, -.130), (.80, -.140), (.68, -.148)], [.012, .015, .015, .010], "#4b3a34", .022, **m_), *[B.groove(f"wrinkle{i}", hF, look((0, .1, .7), 0, 62), p, [w*.6, w, w*.6], D, .010, blend=.016, **m_) for i, (p, w) in enumerate((([(.020, .10), (.075, .115), (.130, .09)], .012), ([(.020, .01), (.080, .025), (.140, .0)], .012), ([(.020, -.08), (.070, -.065), (.120, -.085)], .011)))],
            B.groove("under_eye", hF, look(*ep), [(-.075, -.050), (0, -.078), (.075, -.050)], [.009, .013, .009], D, .010, blend=.014, **m_)]
    pad = [grp("snout_pad", [S("cylinder", "disc", [0, 0, 0], [.345, .075, .262], SN, round=.55, rotate=[90, 0, 0]), ball("lip", [0, .100, -.012], [.250, .085, .085], SN, blend=.03), ball("nostril", [.078, .006, .040], [.080, .100, .080], "#3a2a27", mode="sub", rotate=[0, 0, -18], blend=.010, **m_), box("dent", [0, -.02, .046], [.014, .15, .02], shade(SN, .8), mode="sub", blend=.014)], at=[0, -.030, 1.015], rotate=[-6, 0, 0])]
    def tusk(sg, k):
        f = lambda p: [(sg*x, y, z, r) for x, y, z, r in p]
        return [spl("upper", f([(.150, -.060, .720, .054), (.265, -.075, .775, .053), (.375, -.020, .820, .049), (.425, .110, .825, .041), (.400, .250+k, .800, .029), (.320, .360+k, .775, .0125)]), TU), spl("lower", f([(.150, -.125, .670, .034), (.235, -.120, .720, .033), (.300, -.050, .740, .027), (.310, .035, .735, .0115)]), shade(TU, .94)), ball("gum", [sg*.205, -.072, .745], [.100, .140, .140], D, rotate=[0, sg*20, 0])]
    t_l, t_r = tusk(1, 0), tusk(-1, -.03); gums = [t_l.pop(), t_r.pop()]
    ear = lambda sg, r_: grp("ear", [spl("shell", [(0, -.05, 0, .056), (0, .08, 0, .092), (0, .22, -.010, .096), (0, .35, -.010, .056), (0, .430, -.004, .018)], C), spl("cup", [(0, .04, .086, .036), (0, .12, .092, .072), (0, .23, .080, .072), (0, .34, .042, .032), (0, .40, .020, .012)], IN, .008, mode="sub")], at=[sg*.215, .215, .020], rotate=r_, blend=.035)
    H = head_group(at, ro, ln); sk = flat([*mass, *wart], at, ro, ln); sk[0]["blend"] = .05
    tl = [(0, .650, -.500, .030), (0, .690, -.560, .023), (.002, .800, -.590, .019), (.006, .930, -.590, .017), (.010, 1.030, -.580, .016)]; tail = [spl("tail", tl, C, .02)]; tuft = [spl(f"tuft{i}", [(.010, 1.000, -.582, .015), (.010+x, 1.050, -.590+z, .021), (.012+x*1.8, 1.105, -.605+z*1.6, .017), (.012+x*2.4, l, -.625+z*2, .0102)], (K, K2)[i % 2], .004) for i, (x, z, l) in enumerate(((.012, .006, 1.165), (-.012, .006, 1.150), (.002, -.014, 1.140), (0, .016, 1.175)))]
    coat = [*body, *neck, *legs, *sk, *tail]; F = B.Hide([*body, *neck, *legs, *sk]); fd = []
    for sg in (1, -1):
        v = side(sg); fd += relief(F, v, [([(.130, .680), (.105, .580), (.140, .470), (.200, .400)], .016, .010), ([(.330, .640), (.355, .540), (.330, .450)], .013, .009), ([(.400, .650), (.430, .560), (.410, .460)], .012, .008), ([(-.150, .640), (-.115, .530), (-.145, .430)], .016, .009), ([(-.370, .640), (-.365, .530), (-.345, .420)], .014, .008)], C, f"fold{sg}_")
        fd += [B.groove(f"rib{sg}{i}", F, v, [(z, .610), (z-.014, .535), (z-.008, .455)], [.016, .022, .016], C, .004, blend=.030) for i, z in enumerate((.040, -.020, -.080))]
    # mane: long bristles from the brow over the neck to the middle of the back, falling back and to both sides
    mane = []; zs = np.linspace(.650, -.200, 34); TF = B.Hide([*body, *neck, *sk])
    for i, z in enumerate(zs):
        p = TF.hits([over(.004, z)])[0][0]; sd = (1, -1, .45, -.75, .80, -.35)[i % 6]*(1, .9, 1.1, .95)[i % 4]; e = (1-.40*max(0, (.15-z)/.35))*(1, .86, 1.12, .94, 1.05)[i % 5]; q = .0175*(1, 1.15, .92)[i % 3]
        mane.append(spl(f"mane{i}", [(sd*.004, p[1]-.020, z+.016, q*.9), (sd*.018, p[1]+.032*e, z-.008, q), (sd*.054, p[1]+.040*e, z-.070*e, q*.90), (sd*.094, p[1]-.004*e, z-.140*e, q*.62), (sd*.120, p[1]-.070*e, z-.195*e, .0085)], (K, K2, K)[i % 3], .004))
    mane = [grp("mane", [{**x, "points": [R(V(q)*2.5) for q in x["points"]], "blend": x["blend"]*2.5} for x in mane], size=.4)]
    Ls = [("Pork", inflate(body, -.032, MEAT), .6), ("Skin_grey", [grp("hide", [*coat, H("Cuts", solid(cutl), mode="sub", blend=.004), H("Head", [*ec, *gums, ear(1, [-22, 30, -40]), ear(-1, [-28, -16, 46])], blend=.010), *fd])], .8), ("Skin_snout", [H("Snout", pad)], .5), ("Hair_mane", [*mane, *tuft], .85), ("Ivory_tusks", [H("Tusks", [grp("tusk_l", t_l), grp("tusk_r", t_r)])], .35), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out(AN+"warthog", "c02", "Warthog trotting to a halt, its thin tail straight up like an antenna, the big flat head turned a little. Mass: round barrel on short legs with true joints and cloven hooves, thick neck; long broad face with wide flat snout, two pairs of warts, eyes set high. Added: curved upper tusks and shorter lower ones out of thick gums, leaf ears, a mane of long dark bristles from the brow to the middle of the back that falls to both sides, tail tuft. Cut: nostrils, mouth, wrinkles across the nose, lids, ears, soft folds at neck, shoulder and ribs. Mirror: head; mane and legs differ.",
        "warthog", ["wild pig", "boar"], ["forest"], Ls, {"Pork": "pork", "Skin_grey": FUR("skin"), "Skin_snout": "skin", "Hair_mane": "hair", "Ivory_tusks": "ivory", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"warthog", "c02", V(at)+rot(ro)@(V(0, .225, .17)*ln), .50*ln, 1, facing(ro))


# ================================================================ orangutan
def hands(n, w, d, up, sg, c, big=1.0, curl=.05, thumb=1.0, nail="#4a3f3b"):
    """A long hand (or foot) from the wrist w: d where the fingers point, up its back; sg: the thumb's side in the hand's own x."""
    M = basis(up, d); f = big; P = lambda x, y, z: R(V(w)+M@(V(x, y, z)*f)); o = [spl("palm", [(*P(0, .004, -.030), .044*f), (*P(0, .006, .035), .050*f), (*P(0, .002, .085), .048*f)], c, 0), ball("back", P(0, 0, .072), R(V(.128, .070, .125)*f), c, blend=.02, rotate=euler(M))]
    for i, (x, l) in enumerate(((-.047, .92), (-.016, 1.04), (.016, 1.02), (.046, .88))): o.append(spl(f"finger{i}", [(*P(x, .002, .110), .0215*f), (*P(x*1.12, .010, .110+.062*l), .0205*f), (*P(x*1.16, .010-curl*.45, .110+.112*l), .0190*f), (*P(x*1.12, .004-curl, .110+.146*l), .0160*f)], c, .007))
    o.append(spl("thumb", [(*P(sg*.045, -.008, .030), .026*f), (*P(sg*.088, -.014, .066*thumb), .023*f), (*P(sg*.104, -.022, .112*thumb), .0175*f)], c, .014)); return grp(n, o)
def orangutan():
    O, O2, O3, SK, SL, SD = "#c9642f", "#b75827", "#d16f38", "#7d6a62", "#a08a7f", "#5d4d47"; g = np.random.default_rng(12)
    core = [spl("trunk", [(0, .210, -.130, .215), (0, .400, -.130, .262), (0, .630, -.090, .240), (0, .800, -.050, .190)], O), ball("belly", [0, .370, .030], [.540, .500, .460], O, blend=.10)]
    rest = [spl("shoulders", [(0, .890, -.040, .130), (.150, .865, -.030, .130), (.270, .785, -.010, .115)], O, .09, **m_), spl("neck", [(0, .860, -.060, .150), (.004, .980, .000, .140)], O, .08), ball("rump", [.130, .150, -.110], [.300, .300, .340], O, blend=.07, **m_)]
    A_ = {"L": (V(.300, .760, .000), V(.500, .420, .070), V(.430, .120, .345)), "R": (V(-.300, .760, .000), V(-.530, .455, .030), V(-.405, .385, .300))}; limbs, skin = [], []
    for q, sg in (("L", 1), ("R", -1)):
        s_, e, w = A_[q]; limbs += [ball("deltoid"+q, R(s_+V(sg*.020, -.050, 0)), [.230, .330, .260], O, blend=.07, rotate=[0, 0, sg*22]), spl("upper"+q, [(*s_, .110), (*(s_+(e-s_)*.55), .104), (*e, .092)], O, .06), spl("fore"+q, [(*e, .092), (*(e+(w-e)*.35), .098), (*(e+(w-e)*.72), .080), (*w, .056)], O, .05)]
        h_, k, a = V(sg*.140, .180, .020), V(sg*.385, .245, .245), V(sg*(.190 if sg > 0 else .165), .090, .400); limbs += [B.muscle("thigh"+q, h_, k, .200, .230, O, .06, long=1.32), spl("shin"+q, [(*k, .098), (*(k+(a-k)*.45), .092), (*a, .058)], O, .05)]
        skin.append(hands("foot"+q, a+V(sg*.010, -.020, .040), V(sg*.42, -.10, .90), V(sg*.40, .90, .02), -sg, SK, 1.12, .050, 1.15))
    skin += [hands("handL", V(.425, .075, .385), V(.05, -.10, .99), V(0, .99, .10), -1, SK, 1.18, .045), hands("handR", V(-.400, .368, .335), V(.12, -.56, .82), V(-.05, .82, .57), 1, SK, 1.18, .075)]
    # head: high dome of hair, bare face framed by two wide cheek pads
    at, ro, ln = (.004, 1.030, .070), (6, 11, 3), .350; h = B.Head(O)
    h.mass(ball("dome", [0, .150, -.080], [.760, .800, .800], O), ball("nape", [0, -.140, -.200], [.760, .700, .560], O, blend=.12), ball("temple", [.250, .020, -.040], [.420, .720, .420], O, blend=.10, **m_)); skull = list(h.coat)
    face = [ball("face", [0, .010, .190], [.560, .680, .440], SK), ball("flange", [.340, -.075, .130], [.460, .740, .215], SK, blend=.05, rotate=[0, 22, -5], **m_), spl("brow", [(0, .175, .375, .044), (.090, .180, .372, .050), (.175, .135, .335, .044)], SK, .045, **m_), ball("muzzle", [0, -.235, .345], [.500, .400, .440], SL, blend=.08), ball("chin", [0, -.390, .300], [.330, .180, .300], SL, blend=.06), spl("bridge", [(0, .100, .400, .036), (0, .010, .430, .040), (0, -.050, .470, .046)], SK, .04), ball("pouch", [0, -.560, .110], [.560, .420, .420], SK, blend=.08), ball("socket", [.108, .070, .480], [.165, .115, .150], SK, mode="sub", blend=.05, **m_)]
    FF = B.Hide(face); ec, ey = eye_pair(FF, (.108, .066, .36), 12, 0, .058, .043, .036, -5, "#7a4a26", SL, "#33261f", (.70, .78), .012, face=.55)
    mk = [spl("nose_wing", [(.016, -.046, .500, .026), (.058, -.052, .492, .030), (.078, -.095, .482, .026), (.050, -.124, .498, .022)], SK, .020, **m_)]; NF = B.Hide(face+mk); mk.append(B.lay("nostril", NF, front, [(.026, -.090), (.046, -.086), (.058, -.104)], [.013, .018, .013], 0, "#2e2421", .006, mode="sub", **m_))
    FL = B.Hide(face+mk); mk += [B.groove("mouth", FL, front, [(-.205, -.232), (-.165, -.272), (-.085, -.300), (0, -.308), (.085, -.300), (.165, -.272), (.205, -.232)], [.010, .014, .016, .016, .016, .014, .010], "#3a2c28", .018), B.lay("lower_lip", FL, front, [(0, -.342), (.080, -.334), (.150, -.304)], [.026, .024, .012], -.010, shade(SL, 1.04), .022, **m_)]
    mk += [B.groove(f"fold{i}", FL, front, p, [w*.6, w, w*.6], SD, w*.7, blend=.02, **m_) for i, (p, w) in enumerate((([(.085, -.040), (.155, -.090), (.225, -.180)], .014), ([(.050, .000), (.110, -.012), (.175, .015)], .011), ([(.030, .265), (.095, .275), (.170, .250)], .012), ([(.255, .230), (.262, .050), (.270, -.180)], .018), ([(0, -.470), (.110, -.462), (.200, -.420)], .016)))]
    mk += [B.lay(f"lid_light{i}", FL, front, p, .020, -.012, SL, .010, **m_) for i, p in enumerate(([(.045, .128), (.105, .140), (.170, .118)],))]
    H = head_group(at, ro, ln); sk = flat(skull, at, ro, ln); sk[0]["blend"] = .06; coat = [*core, *rest, *limbs, *sk]; F = B.Hide(coat); hair = []; TN = (O, O2, O, O3, O2); u = lambda a: float(g.uniform(-a, a))
    def put_(x): x and hair.append(x)
    HB = lambda p: V(at)+rot(ro)@(V(p)*ln); hv = lambda v: inside(at, ro, ln, v); HF_ = B.Hide(sk)
    # hair of the head: from a parting, over the temples, behind the cheek pads down to the shoulders
    for i, (P, w) in enumerate((([(.02, .54, -.02), (.21, .53, .05), (.42, .30, .06), (.55, -.02, .00), (.58, -.36, -.02)], .062), ([(.02, .55, -.14), (.24, .52, -.12), (.45, .24, -.10), (.55, -.12, -.12), (.56, -.52, -.10)], .066), ([(.02, .52, -.26), (.20, .46, -.32), (.40, .18, -.32), (.50, -.18, -.30), (.50, -.60, -.26)], .066), ([(.01, .53, .09), (.13, .52, .17), (.29, .40, .20), (.42, .20, .17), (.47, .02, .13)], .048))):
        for sg in (1, -1): j = .02*sg; put_(spl(f"mop{sg}{i}", [(*HB((sg*x+j*.5*k, y-.02*(k == 4)*(sg > 0), z)), w*ln*q) for k, ((x, y, z), q) in enumerate(zip(P, (.70, 1, 1.05, .85, .26)))], TN[(i+(sg > 0)) % 5], .010))
    for i, (x, l) in enumerate(((-.24, .30), (-.08, .36), (.08, .34), (.24, .30))): put_(spl(f"nape{i}", [(*HB((x*.7, .36, -.44)), .024), (*HB((x, .08, -.52)), .030), (*HB((x*1.2, -.22, -.52)), .028), (*HB((x*1.3, -.30-l, -.52)), .010)], TN[i], .010))
    for i, (x, y, l) in enumerate(((-.19, -.400, .30), (-.10, -.455, .34), (0, -.470, .38), (.10, -.455, .33), (.19, -.400, .29))): put_(spl(f"beard{i}", [(*HB((x*.9, y+.03, .33-abs(x)*.4)), .016), (*HB((x*1.05, y-l*.35, .375-abs(x)*.5)), .021), (*HB((x*1.05, y-l*.7, .36-abs(x)*.5)), .017), (*HB((x*.9, y-l, .33-abs(x)*.4)), .0065 if 0 else .010)], TN[(i+3) % 5], .008))
    # arms: long hair along them and, below, a hanging fringe
    for q, sg in (("L", 1), ("R", -1)):
        s_, e, w = A_[q]; aw = wrap([s_+V(-sg*.06, .05, 0), s_+(e-s_)*.5, e, e+(w-e)*.5, w], up=(0, 0, 1))
        for i, (t, a, l) in enumerate(((.05, 30, .30), (.05, 75, .32), (.06, 120, .32), (.05, 165, .30), (.26, 10, .28), (.25, 55, .30), (.27, 100, .30), (.26, 145, .28), (.27, 195, .26), (.47, 35, .22), (.47, 80, .24))): put_(clump(f"arm{q}{i}", F, aw, t, sg*(a+u(6)), l*(1+u(.12)), sg*5*(-1)**i, .042*(1, .88, 1.1)[i % 3], TN[i % 5], size=l*1.0))
        for i, (t, a, l) in enumerate(((.36, 120, .20), (.42, 165, .23), (.47, 200, .24), (.50, 130, .26), (.56, 175, .27), (.60, 110, .25), (.66, 160, .24), (.70, 200, .22), (.74, 105, .20), (.82, 150, .17), (.86, 90, .12))):
            P, N = F.hits([aw(t+u(.012), sg*a)]); P, N = P[0], N[0]; l = min(l, P[1]-.030); N = unit(N*V(1, .25, 1)); rr = .034*(1, 1.14, .9)[i % 3]
            if l > .07 and not (q == "R" and (i < 4 or a <= 130)): put_(spl(f"fringe{q}{i}", [(*(P-N*rr*.7), rr*.8), (*(P+N*.002+V(0, -l*.34, 0)), rr), (*(P-N*.010+V(0, -l*.68, .008*(-1)**i)), rr*.84), (*(P-N*.026+V(0, -l, 0)), .0102)], TN[(i+1) % 5], .010))
    for j, (y, xs, l) in enumerate(((.930, (-.22, -.11, 0, .11, .22), .26), (.760, (-.27, -.16, -.05, .06, .17, .27), .26), (.580, (-.24, -.12, 0, .12, .24), .26), (.400, (-.24, -.12, .0, .12, .24), .26))):
        for i, x in enumerate(xs): put_(clump(f"back{j}{i}", F, back, x+u(.012), y+u(.015), x*.12, -l*(1+u(.10)), .046*(1, .88, 1.1)[i % 3], TN[(i+2*j) % 5]))
    for j, (y, xs, l) in enumerate(((.760, (-.16, -.055, .055, .16), .27), (.640, (-.215, -.11, .0, .11, .215), .27), (.500, (-.23, -.165, -.055, .055, .165, .23), .25), (.360, (-.18, -.09, .0, .09, .18), .19))):
        for i, x in enumerate(xs): put_(clump(f"front{j}{i}", F, front, x+u(.012), y+u(.02), -x*.14, -l*(1+u(.12)), .034*(1, .86, 1.12)[(i+j) % 3], (O, O2, O)[(i+2*j) % 3], off=(-1.0, -.80, -.58, -.24, .16), blend=.6))
    for sg in (1, -1):
        for j, (az, el, rows_) in enumerate(((28, 20, ((-.02, .13, .24), (.07, .10, .26), (.15, .06, .26), (.03, -.04, .24), (.12, -.08, .24))), (88, 25, ((-.10, .14, .25), (-.01, .15, .27), (.08, .13, .25), (-.06, -.02, .25), (.04, -.02, .26))), (145, 20, ((-.10, .12, .26), (-.02, .14, .27), (.07, .12, .26))))):
            v = look((sg*.30, .76, -.01), sg*az, el)
            for i, (x, y, l) in enumerate(rows_): put_(clump(f"mantle{sg}{j}{i}", F, v, sg*x, y, sg*(.05 if az < 60 else .0), -l, .040*(1, .88, 1.1)[i % 3], TN[(i+j) % 5], off=(-1.0, -.72, -.45, -.06, .30)))
    for sg in (1, -1):
        for i, (x, y, l) in enumerate(((.24, .290, .13), (.32, .310, .15), (.41, .300, .16), (.28, .200, .12), (.36, .200, .13), (.45, .235, .14))): put_(clump(f"leg{sg}{i}", F, front, sg*x, y, sg*.01, -l, .034, TN[(i+1) % 5]))
        for i, (z, y, l) in enumerate(((.10, .320, .17), (-.02, .300, .19), (-.14, .330, .22), (.20, .290, .15), (-.14, .540, .20))): put_(clump(f"side{sg}{i}", F, side(sg), z, y, -.01, -l, .040, TN[i % 5]))
    fl = box("ground", [0, -2, 0], [9, 4, 9], SK, mode="sub")
    Ls = [("Meat", inflate(core, -.040, MEAT), .6), ("Fur_orange", [grp("coat", [*coat, *hair])], .88), ("Skin_face_hands", [H("Face", [*face, *mk, *ec]), grp("limbs", [*skin, fl])], .55), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out(AN+"orangutan", "c02", "Male orangutan sitting at ease, one very long arm resting on the ground, the other hand laid over its knee, the head a little tilted. Mass: pear-shaped trunk and belly, narrow sloping shoulders, long arms and short bent legs from joint to joint, long hands and hand-like feet with thumb and big toe apart. Bare skin is a layer of its own: face framed by two wide cheek pads, close-set calm eyes, small nose, broad muzzle with a quiet mouth, throat pouch. Added: shaggy hair in long locks from the crown over the shoulders, a hanging fringe under both arms, beard. Cut: lids, nostrils, mouth, folds. The pose is not symmetric.",
        "orangutan", ["ape"], ["forest"], Ls, {"Meat": "meat", "Fur_orange": FUR(), "Skin_face_hands": "skin", "Obsidian_eyes": "obsidian"}, floor=("Fur_orange",))
    head_spot(AN+"orangutan", "c02", V(at)+rot(ro)@(V(0, .260, -.02)*ln), .78*ln, 1, facing(ro))


# ================================================================ koala (1 unit = 42 cm)
def koala():
    C, C2, W, W2, NO, CL, BK, BK2, LF, LF2, IN = "#a2a4aa", "#8f9198", "#f0ece3", "#ded9ce", "#2f2c30", "#4a4442", "#9a7a58", "#7f6246", "#7c9a63", "#688653", "#d9b3ab"; g = np.random.default_rng(2)
    core = [spl("trunk", [(-.050, .500, -.100, .285), (-.055, .680, -.100, .305), (-.065, .900, -.050, .250), (-.075, 1.050, -.010, .205)], C)]; rest = [ball("rump", [.110, .420, -.140], [.340, .360, .400], C, blend=.08), ball("rump2", [-.210, .420, -.140], [.340, .360, .400], C, blend=.08), spl("shoulders", [(-.270, .930, .000, .130), (-.070, .990, -.030, .150), (.130, .930, .000, .130)], C, .09)]
    bp = curve([(-.040, .040, .370, .115), (.030, .400, .430, .102), (.160, .850, .460, .092), (.390, 1.300, .420, .080), (.620, 1.660, .330, .062), (.700, 1.790, .290, .054)], 14); by = lambda y: V(*[np.interp(y, bp[:, 1], bp[:, a]) for a in range(4)])
    paws, claws, limbs = [], [], []
    def paw(n, y, palm, turn, r_c, k=4, w=.040, step=.058):
        """Paw closed round the branch: palm on the side `palm`, toes round it in the sense `turn`, a claw on each."""
        p = by(y); d = unit(by(y+.05)[:3]-by(y-.05)[:3]); a = unit(V(palm)-d*(V(palm)@d)); b = np.cross(d, a)*turn; r_ = p[3]; o = [ball("palm", R(p[:3]+a*(r_+.045)), [.215, .235, .190], C, rotate=euler(basis(d, a)))]
        for i in range(k):
            c = p[:3]+d*step*(i-(k-1)/2); T_ = np.radians(np.linspace(8, 118, 4)); P = [(*(c+(a*math.cos(t)+b*math.sin(t))*(r_+w*.72)), w*q) for t, q in zip(T_, (1.1, 1.08, 1.0, .82))]; o.append(spl(f"toe{i}", P, C, .016)); t = math.radians(124); e = math.radians(158); claws.append(spl(f"{n}_claw{i}", [(*(c+(a*math.cos(t)+b*math.sin(t))*(r_+w*.95)), .021), (*(c+(a*math.cos((t+e)/2)+b*math.sin((t+e)/2))*(r_+w*.60)), .017), (*(c+(a*math.cos(e)+b*math.sin(e))*(r_+.004)), .0105)], CL))
        paws.append(grp(n, o)); return R(p[:3]+a*(r_+.075))
    wl = paw("paw_l", 1.02, (.9, .1, -.25), -1, 0); wr = paw("paw_r", .74, (-.9, 0, -.25), 1, 0); fl = paw("foot_l", .47, (.85, 0, -.35), -1, 0, w=.043); fr = paw("foot_r", .29, (-.85, 0, -.35), 1, 0, w=.043)
    for q, s_, e, w in (("L", V(.145, .930, .020), V(.400, .800, .170), V(*wl)), ("R", V(-.285, .930, .030), V(-.370, .640, .230), V(*wr))): limbs += [B.muscle("upper"+q, s_, e, .185, .215, C, .06, long=1.35), spl("fore"+q, [(*e, .098), (*(e+(w-e)*.5), .092), (*w, .078)], C, .05)]
    for q, h_, k, a in (("L", V(.120, .440, -.040), V(.400, .520, .230), V(*fl)), ("R", V(-.230, .420, -.040), V(-.430, .440, .220), V(*fr))): limbs += [B.muscle("thigh"+q, h_, k, .270, .310, C, .06, long=1.32), spl("shin"+q, [(*k, .125), (*(k+(a-k)*.5), .108), (*a, .086)], C, .05)]
    at, ro, ln = (-.095, 1.245, -.040), (4, -9, 5), .600; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .260], [.840, .740, .760], C), ball("cheek", [.240, -.090, .300], [.440, .480, .500], C, blend=.10, **m_), ball("muzzle", [0, -.140, .540], [.420, .360, .380], C, blend=.09), ball("brow", [.140, .190, .500], [.240, .180, .220], C, blend=.07, **m_)); mass = list(h.coat); hF = B.Hide(mass)
    ec, ey = eye_pair(hF, (.205, .055, .54), 26, 4, .062, .054, .046, -4, "#8a5a30", C, "#2a2526", (.62, .72), .012, face=.46)
    nose = [ball("pad", [0, -.030, .735], [.205, .340, .200], NO), ball("bridge", [0, .090, .690], [.165, .200, .170], NO, blend=.05), ball("tip", [0, -.130, .745], [.190, .150, .170], NO, blend=.05), ball("nostril", [.062, -.150, .815], [.052, .042, .060], "#100e10", mode="sub", rotate=[0, 0, 24], **m_)]
    white = [patches("chin", mass, [ball("c", [0, -.300, .600], [.46, .25, .44], W), ball("lip", [.110, -.205, .700], [.180, .130, .160], W, **m_)], W, .012, blend=.03)]; WF = B.Hide(bigger(mass, .012)); mo = [B.groove("mouth", WF, front, [(-.150, -.225), (-.080, -.252), (0, -.240), (.080, -.252), (.150, -.225)], [.012, .015, .014, .015, .012], "#4a3a3a", .020)]
    # ears: broad discs, their hollow full of long pale hair that hangs over the rim
    er = dict(at=[.400, .330, .180], rotate=[-4, 20, -38]); eg = [ball("shell", [0, .120, 0], [.460, .480, .170], C), ball("root", [0, -.060, .0], [.300, .220, .200], C, blend=.05), ball("bowl", [0, .130, .090], [.330, .350, .150], IN, mode="sub", blend=.02)]
    rim, tuf = [], []
    for i, a in enumerate(range(-152, 153, 19)): a += (0, 5, -4, 3, -6)[i % 5]; x, y = math.sin(math.radians(a)), math.cos(math.radians(a)); l = .066*(1, 1.55, .75, 1.25, .9)[i % 5]*(1.35 if a > 40 else 1); rim.append(spl(f"rim{i}", [(x*.150, .120+y*.160, .000, .046), (x*.215, .120+y*.225, .006, .050), (x*(.215+l*.65), .120+y*(.225+l*.65)-.006, .012, .036), (x*(.215+l), .120+y*(.225+l)-.022, .010, .013)], C, .055))
    for i, (x, y, dx, dy) in enumerate(((-.115, .045, -.050, .130), (-.050, .015, -.040, .190), (.010, .010, .010, .215), (.065, .015, .070, .190), (.115, .040, .130, .120), (.120, .000, .160, .020), (-.090, -.010, -.090, .040), (.085, -.030, .130, -.060))): tuf.append(spl(f"tuft{i}", [(x*.8, y, .040, .030), (x+dx*.35, y+dy*.35, .076, .044), (x+dx*.78, y+dy*.78, .084, .034), (x+dx*1.2, y+dy*1.18-.012, .078, .012)], (W, W2)[i % 2], .018))
    eg = [*eg[:2], *rim, eg[2]]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06; coat = [*core, *rest, *limbs, *sk]; F = B.Hide(coat); hair = []; u = lambda a: float(g.uniform(-a, a)); TN = (C, "#9b9da3", C)
    def put_(x, o=hair): x and o.append(x)
    for sg in (1, -1):
        for i, (x, y, dx, dy) in enumerate(((.22, .06, .10, -.20), (.30, -.10, .08, -.20), (.24, -.22, .04, -.17), (.36, .10, .06, -.22))): put_(soft(f"cheek{sg}{i}", B.Hide(sk), inside(at, ro, ln, look((0, 0, .26), sg*38, 0)), [(sg*(x-.16), y, sg*dx, dy)], .050, TN[i % 3], .3, .5)[0])
        for i, (z, y, l) in enumerate(((-.26, .86, .22), (-.12, .80, .20), (-.30, .62, .22), (-.18, .56, .20), (-.02, .52, .18), (.10, .44, .16), (-.30, .40, .17))): put_(clump(f"side{sg}{i}", F, side(sg), z, y, -.02, -l, .055, TN[i % 3]))
    for j, (y, xs) in enumerate(((1.000, (-.24, -.12, 0, .11)), (.820, (-.30, -.18, -.05, .08, .19)), (.640, (-.32, -.20, -.07, .06, .19)), (.460, (-.30, -.16, -.03, .10, .22)))):
        for i, x in enumerate(xs): put_(clump(f"back{j}{i}", F, back, x+u(.012), y+u(.015), x*.08, -.22*(1+u(.1)), .058*(1, .88, 1.1)[i % 3], TN[(i+j) % 3]))
    chest = [patches("bib", [*core, *rest, *[x for x in limbs if x["name"][:5] == "upper"]], [ball("b", [-.070, .960, .170], [.360, .34, .34], W), ball("b2", [-.060, .700, .240], [.300, .44, .30], W)], W, .010, blend=.05)]; CF = B.Hide(bigger([*core, *rest], .010)); ch = []
    for j, (y, xs, l) in enumerate(((1.040, (-.19, -.10, 0, .07), .17), (.930, (-.17, -.08, .02, .08), .17), (.810, (-.07, .02), .16))):
        for i, x in enumerate(xs): put_(clump(f"chest{j}{i}", CF, front, x, y, x*.1, -l, .044, (W, W2)[(i+j) % 2]), ch)
    # the branch: bark in long plates, a stub to sit on, a broken end, one leafy twig; screwed to a round foot
    br = [spl("branch", [tuple(p) for p in bp[::14]]+[tuple(bp[-1])], BK), spl("seat", [(.010, .235, .380, .080), (-.040, .190, .120, .088), (-.075, .165, -.160, .080), (-.095, .180, -.400, .066)], BK, .06), spl("stub", [(.300, 1.150, .440, .040), (.350, 1.200, .540, .034), (.372, 1.255, .590, .030)], BK, .03)]
    BF = B.Hide(br); bw = wrap([tuple(p[:3]) for p in bp[::10]]+[tuple(bp[-1][:3])], up=(0, 0, 1)); bark = [B.groove(f"bark{i}", BF, bw, [(t, a), (t+l*.5, a+9*(-1)**i), (t+l, a+3)], [.009, .012, .009], BK2, .012) for i, (t, a, l) in enumerate(((.04, 20, .16), (.07, 80, .18), (.05, -50, .15), (.10, 150, .20), (.08, -120, .18), (.30, 10, .10), (.44, 40, .10), (.45, -40, .12), (.66, 20, .16), (.70, 80, .18), (.68, -50, .15), (.74, 160, .16), (.72, -120, .17)))]
    br += bark+[box("cut_end", R(bp[-1][:3]+V(.03, .145, 0)), [.5, .24, .5], tone(BK, "#ffffff", .35), mode="sub", rotate=[8, 0, -24]), box("cut_seat", [-.10, .18, -.520], [.4, .4, .18], tone(BK, "#ffffff", .35), mode="sub", rotate=[8, 10, 0]), box("cut_stub", [.385, 1.300, .640], [.2, .1, .2], tone(BK, "#ffffff", .35), mode="sub", rotate=[40, 0, -18])]
    foot = [lathe("foot", [-.020, .050, .060], [[.500, -.050], [.520, -.030], [.520, .012], [.490, .040], [.470, .050]], "#8a6444"), cyl("line", [-.020, .100, .060], .420, .012, "#6d4d33", round=.1), S("cylinder", "top", [-.020, .100, .060], [.800, .020, .800], "#94704e", round=.05), ball("collar", [-.040, .100, .365], [.330, .090, .330], BK, blend=.02)]
    leaves = [spl("twig", [(.560, 1.560, .350, .026), (.660, 1.640, .260, .022), (.760, 1.690, .150, .018), (.830, 1.700, .040, .014)], BK2), spl("twig2", [(.660, 1.640, .260, .018), (.760, 1.640, .330, .015), (.850, 1.610, .370, .012)], BK2, .01)]; lv = []
    for i, (o, d) in enumerate((((.825, 1.700, .050), (.45, -.45, -.75)), ((.780, 1.695, .120), (.75, .45, .10)), ((.740, 1.680, .170), (-.25, .55, -.75)), ((.700, 1.660, .220), (.15, -.90, -.30)), ((.840, 1.612, .366), (.70, -.65, .30)), ((.780, 1.638, .335), (.20, -.75, .60)), ((.750, 1.640, .325), (.60, .60, .45)), ((.805, 1.698, .080), (.05, -.95, .10)))):
        o, d = V(*o), unit(V(*d)); lv.append(B.muscle(f"leaf{i}", o-d*.015, o+d*(.22+.03*(i % 3)), .046, .080, (LF, LF2)[i % 2], .0, out=unit(np.cross(np.cross(d, V(0, 1, .02)), d)), long=1.0))
    Ls = [("Meat", inflate(core, -.050, MEAT), .6), ("Fur_grey", [grp("coat", [*coat, *paws, H("Head", [*ec, grp("ear", eg, blend=.04, **er, **m_)], blend=.012), *hair])], .9), ("Fur_white", [*chest, *ch, H("Face", [grp("chin", [*white, *mo])]), H("Ear_tufts", [grp("tufts", tuf, **er, **m_)])], .9), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Wood", [grp("bough", br), grp("stand", foot), *leaves], .75), ("Leaf", lv, .6), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out(AN+"koala", "c02", "Koala sitting in the fork of a leaning bough and hugging it with all four paws, the big round head beside the wood and a little tilted. Mass: egg-shaped trunk and round rump, short thick limbs from joint to joint; broad face with full cheeks, large black spoon-shaped nose, small calm eyes. Added: broad ears with a fringe of locks and long white hair in the hollow, soft clumps down back and flanks, white bib and chin, toes round the bough with a claw on each. Stand: bough with bark cuts and sawn ends on a round wooden foot, a twig of long leaves. Mirror: head only.",
        "koala", ["koala bear"], ["forest"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Wood": "wood", "Leaf": "leaf", "Obsidian_eyes": "obsidian"}, size=.42, floor=("Wood",))
    head_spot(AN+"koala", "c02", V(at)+rot(ro)@(V(0, .215, .26)*ln), .78*ln, .42, facing(ro))


# ================================================================ polar bear (third version)
def polar_bear():
    W, W2, N, HN = "#f1ebdd", "#e9e1d0", "#2b2729", "#5a5048"; g = np.random.default_rng(3)
    core = B.trunk([(.800, .46, .235), (.780, .16, .300), (.790, -.18, .325), (.830, -.50, .305), (.830, -.74, .225)], [(1.080, .40, .150), (1.085, .16, .150), (1.080, -.12, .150), (1.120, -.42, .165), (1.080, -.68, .160), (.930, -.86, .115)], W, [(.600, .34, .160), (.560, .02, .190), (.580, -.34, .180)], W, .16)
    legs, claws = [], []; pw = dict(w=.285, l=.360, h=.120, toes=5, claw=.040, turn=5, horn=HN); J = {}
    for n, sg, dz in (("fl", 1, -.090), ("fr", -1, .130)):
        J[n] = dict(top=(sg*.150, 1.060, .24), sho=(sg*.250, .790, .50), elb=(sg*.262, .520, .235+dz*.3), wri=(sg*.240, .215, .350+dz), foot=(sg*.242, 0, .400+dz)); a, b = B.foreleg(n, J[n], .112, W, paw=pw, blend=.060); legs += a; claws += b
        e, w = V(J[n]["elb"]), V(J[n]["wri"]); legs += [ball(n+"_shoulder", R([sg*.215, .860, .340]), [.270, .540, .420], W, blend=.05, rotate=[-20, 0, sg*6]), spl(n+"_thick", [(*(e+V(0, .02, .06)), .132), (*(e*.5+w*.5), .122), (*w, .106), (*(w+V(0, -.11, .01)), .108)], W, .04), ball(n+"_elbow", R(e+V(0, -.005, -.075)), [.150, .200, .150], W, blend=.05)]
    for n, sg, dz in (("hl", 1, .110), ("hr", -1, -.100)):
        J[n] = dict(hip=(sg*.170, 1.010, -.44), but=(sg*.140, .820, -.76), sti=(sg*.285, .520, -.330+dz*.4), hock=(sg*.235, .245, -.690+dz), foot=(sg*.240, 0, -.560+dz)); a, b = B.hindleg(n, J[n], .116, W, paw={**pw, "w": .265, "l": .350, "claw": .034}, blend=.060); legs += a; claws += b
        k, w = V(J[n]["sti"]), V(J[n]["hock"]); legs += [ball(n+"_haunch", R([sg*.225, .770, -.520+dz*.2]), [.300, .600, .520], W, blend=.05, rotate=[16, 0, sg*5]), spl(n+"_back", [(sg*.215, .760, -.720+dz*.2, .150), (*(w*.55+V(sg*.215, .760, -.72+dz*.2)*.45+V(0, 0, -.005)), .118), (*(w+V(0, .02, -.02)), .085)], W, .06), spl(n+"_thick", [(*(k+V(-sg*.01, 0, -.06)), .150), (*(k*.45+w*.55), .118), (*w, .104), (*(w+V(0, -.12, .025)), .106)], W, .04)]
    neck = [spl("neck", [(0, .930, .42, .250), (-.004, 1.010, .62, .225), (-.012, 1.075, .80, .195)], W, .10), spl("throat", [(0, .720, .52, .165), (-.004, .830, .70, .150), (-.012, .930, .84, .130)], W, .08)]
    tail = [ball("tail", [0, .850, -.965], [.130, .190, .120], W, blend=.04, rotate=[-14, 0, 0])]
    at, ro, ln = (-.018, 1.120, .780), (9, -17, 2), .490; h = B.Head(W)
    h.mass(ball("cranium", [0, .080, .230], [.680, .600, .640], W), ball("cheek", [.200, -.075, .270], [.360, .480, .460], W, blend=.09, **m_), ball("forehead", [.085, .185, .430], [.300, .220, .280], W, blend=.10, **m_), spl("muzzle", [(0, -.060, .480, .205), (0, -.075, .680, .175), (0, -.075, .815, .150)], W, .05), spl("bridge", [(0, .140, .500, .110), (0, .075, .680, .096), (0, .035, .830, .082)], W, .07), ball("flew", [.075, -.130, .745], [.190, .200, .300], W, blend=.04, **m_), spl("jaw", [(0, -.200, .340, .140), (0, -.240, .580, .105), (0, -.240, .720, .078)], W, .035))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.150, .110, .56), 36, 6, .054, .047, .040, -6, "#4b2d1a", W, "#2a2322", (.80, .88), .012, face=.42)
    cutl = [B.groove("lip", hF, side(), [(.52, -.150), (.60, -.190), (.70, -.205), (.80, -.195), (.90, -.160)], [.012, .015, .016, .016, .014], N, .020, **m_), B.groove("lip_front", hF, front, [(0, -.150), (.045, -.178), (.095, -.186)], [.013, .015, .014], N, .018, **m_), B.groove("philtrum", hF, front, [(0, -.045), (0, -.095), (0, -.150)], [.010, .012, .010], N, .014)]
    ear = grp("ear", [ball("shell", [0, .060, 0], [.195, .215, .105], W), ball("cup", [0, .068, .050], [.118, .138, .085], "#b9a99a", mode="sub", blend=.012), ball("root", [0, -.035, 0], [.18, .15, .15], W, blend=.03)], at=[.290, .300, .130], rotate=[-8, 24, -38], blend=.03, **m_)
    nose = [ball("pad", [0, .010, .960], [.185, .130, .110], N), ball("bridge", [0, .052, .925], [.140, .075, .10], N, blend=.02), ball("nostril", [.048, .006, 1.004], [.046, .038, .050], "#0d0b0c", mode="sub", **m_), box("cleft", [0, -.040, 1.012], [.010, .080, .045], "#0d0b0c", mode="sub")]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06; coat = [*core, *legs, *neck, *tail, *sk]; F = B.Hide(coat); tf, fd = [], []; u = lambda a: float(g.uniform(-a, a))
    def put_(x): x and tf.append(x)
    for sg in (1, -1):
        v = side(sg); q = "l" if sg > 0 else "r"; Jf, Jh = J["f"+q], J["h"+q]
        fd += relief(F, v, [([(.110, .960), (.085, .840), (.100, .720), (.140, .600)], .040, .014), ([(-.235, .900), (-.215, .780), (-.225, .670), (-.250, .570)], .040, .014)], W, f"fold{sg}_")
        def fur_(n, z, y, dz, dy, rr, least=.45):
            if abs(F.hits([v(z+dz*.4, y+dy*.4)])[1][0][0]) > least: put_(clump(n, F, v, z, y, dz, dy, rr, W, off=(-1.0, -.70, -.38, .02, .36), blend=.45))
        for i, z in enumerate(np.linspace(.13, -.17, 6)): fur_(f"belly{sg}{i}", z+.01*sg, .590+u(.012), -.045, -.185+u(.02), .062*(1, .88, 1.1)[i % 3], .2)
        for i, z in enumerate(np.linspace(.09, -.13, 4)): fur_(f"flank{sg}{i}", z-.02*sg, .700+u(.015), -.050, -.190+u(.02), .062*(1.1, .92, 1)[i % 3])
        for j, y in enumerate((1.130, 1.010, .890, .775)):
            for i, z in enumerate((.76, .655, .55, .45)): fur_(f"ruff{sg}{j}{i}", z-.052*(j % 2)-.03*j+u(.01), y+.02*(i % 2)+u(.012), -.055, -.200, .060*(1, .9, 1.1)[(i+j) % 3])
        e, w = V(Jf["elb"]), V(Jf["wri"])
        for i, (t, dz) in enumerate(((-.25, -.085), (.12, -.075), (.45, -.062), (.75, -.050))): c = e+(w-e)*t; put_(clump(f"elbow{sg}{i}", F, v, c[2]+dz, c[1], -.045, -.150, .058, (W2, W)[i % 2]))
        k, w = V(Jh["sti"]), V(Jh["hock"])
        for i, (y, z) in enumerate(((.800, -.80), (.650, -.76), (.520, float(np.interp(.52, (w[1], .62), (w[2], -.70)))-.01), (.385, float(np.interp(.385, (w[1], .62), (w[2], -.70)))-.01))): put_(clump(f"ham{sg}{i}", F, v, z, y, -.035, -.155, .062, (W, W2)[i % 2]))
    CF = B.Hide([*core, *legs, *neck])
    for j, (y, xs) in enumerate(((.980, (-.13, -.045, .045, .13)), (.880, (-.17, -.085, 0, .085, .17)), (.780, (-.13, -.045, .045, .13)))):
        for i, x in enumerate(xs):
            if CF.hits([front(x, y-.07)])[1][0][2] > .35: put_(clump(f"chest{j}{i}", CF, front, x+u(.008), y+u(.01), x*.10, -.165, .055*(1, .9, 1.1)[(i+j) % 3], W, off=(-1.0, -.62, -.30, .04, .38), blend=.45))
    for i, (x, y) in enumerate(((-.16, 1.00), (.16, .99), (-.22, .80), (.21, .79), (-.08, .72), (.09, .71))): put_(clump(f"rump{i}", F, back, x, y, x*.1, -.20, .066, W))
    cheek = [{**x, **m_} for x in soft("cheek_lock", hF, side(), [(.20, .02, -.10, -.22), (.30, -.10, -.09, -.20), (.12, .14, -.10, -.22)], .078, W, .25, .8)]
    Ls = [("Meat", inflate(core, -.050, MEAT), .6), ("Fur_white", [grp("coat", [*coat, *fd, *tf, H("Head", [*ec, ear, *cheek], blend=.010), H("Cuts", solid(cutl), mode="sub", blend=.004)])], .9), ("Skin_nose", [H("Nose", nose)], .35), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .08)]
    out(AN+"polar_bear", "c03", "Polar bear walking slowly, the head carried a little above the shoulders and turned aside. Mass: heavy level body with shoulder and haunch as clear masses, true elbows, knees and heels in thick legs on huge flat paws; strong neck; broad skull with a forehead step, full cheeks, a short deep muzzle and small round ears set wide. Cut: ear cups, lids, lips, nostrils, soft valleys behind shoulder and before the thigh. Added: thick fur as large soft overlapping clumps at neck, chest, belly, elbows, knees and the back of the legs; black nose, short dark claws. Mirror: head; the legs stride.",
        "polar_bear", ["polar bear", "ice bear", "white bear"], ["mountain"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, floor=("Fur_white", "Horn_claws"))
    head_spot(AN+"polar_bear", "c03", V(at)+rot(ro)@(V(0, .245, .28)*ln), .66*ln, 1, facing(ro))


NAMES = ("unicorn", "cougar", "yak", "llama", "gazelle", "warthog", "orangutan", "koala", "polar_bear")
if __name__ == "__main__":
    for n in sys.argv[1:] or [n for n in NAMES if n in globals()]: globals()[n]()
