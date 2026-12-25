"""REDO 46: lion, leopard, elephant, dinosaur, zebra, donkey, deer.
Usage: python tools/designs/redo46.py [name ...]   (writes the candidate; no name: all)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import basis, spl, unit, V, save, T, bigger
from he01 import rot, euler, R, curve, frame
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import flat, flip, soft
from redo18 import eye_pair
from redo30 import head_spot, facing, line
from redo37 import gather, inside
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FUR = lambda m="fur": {"material": m, "hollow": True}


def out_(d, cand, about, is_, aka, setting, layers, mats, floor=()):
    """layers: [(name, shapes, roughness)]; centred, on y 0; nothing of the layers named in `floor` goes below it."""
    layers = [(n, [grp(n, k), box("ground", [0, -2, 0], [12, 4, 12], "#8a8078", mode="sub")] if n in floor else k, r) for n, k, r in layers if k]
    save(AN+d, cand, about, T(is_, aka, mats, setting=setting), B.finish([L(n, k, r) for n, k, r in layers]))
def relief(F, v, items, c, n="fold"):
    """Soft shallow valleys between the big muscles: (points, half width, depth)."""
    return [B.groove(f"{n}{i}", F, v, pts, [w*.6, *[w]*(len(pts)-2), w*.5], c, dp, blend=w*1.3) for i, (pts, w, dp) in enumerate(items)]
def head_group(at, ro, ln): return lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), size=ln, **w)
def cat_mouth(mass, pads, W, cut, dark="#4a2f2a", beds=(), P0=(.09, -.10, .80)):
    """Cuts of a cat's muzzle: the line under the nose, the smile, the whisker beds; taken out of the white pads."""
    PF = B.Hide([*mass, *pads]); out = [B.groove(n, PF, v, q, [w*x for x in np.interp(np.linspace(0, 1, len(q)), (0, .7, 1), (1, 1, .7))], dark, .016, **k) for n, v, q, w, k in cut]
    return out+[ball(f"whisker{i}", R(PF.hits([look(P0, 24)(x, y)])[0][0]), [.018]*3, "#6b5348", mode="sub", **m_) for i, (x, y) in enumerate(beds)]
BEDS = ((.005, .030), (.055, .036), (.020, -.010), (.072, -.006), (.045, -.046))


# ================================================================ lion
def lion():
    C, W, N, HN, M1, M2, M3 = "#dcab69", "#f2e4cb", "#8a5a50", "#4a3b33", "#a86c3a", "#7d4c2b", "#5c3823"
    core = B.trunk([(.800, .42, .185), (.772, .25, .210), (.780, .03, .190), (.803, -.20, .170), (.822, -.42, .168), (.822, -.57, .128)], [(.985, .34, .072), (.940, .16, .070), (.912, -.06, .068), (.930, -.32, .076), (.900, -.54, .068)], C, [(.635, .38, .125), (.612, .12, .122), (.650, -.12, .098), (.715, -.33, .080)], C, .07)
    legs, claws, J = gather(C, ((.095, 1.00, .24), (.154, .750, .44), (.150, .570, .260), (.132, .268, .312), (.136, 0, .352), (.050, -.075)), ((.105, .935, -.36), (.092, .860, -.56), (.156, .590, -.295), (.126, .290, -.580), (.130, 0, -.500), (-.095, .070)), .072, .073, dict(w=.172, l=.215, h=.100, claw=.007), dict(w=.158, l=.205, h=.094, claw=.007), HN, .050, .055)
    neck = [spl("neck", [(0, .84, .38, .190), (0, .97, .52, .180), (.010, 1.05, .64, .155)], C, .07)]
    at, ro, ln = (.012, 1.070, .610), (9, 12, -2), .445; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .28], [.62, .56, .66], C), ball("cheek", [.190, -.080, .34], [.38, .46, .46], C, blend=.08, **m_), ball("brow", [.135, .175, .490], [.24, .15, .26], C, blend=.07, **m_),
           spl("muzzle", [(0, -.060, .46, .210), (0, -.085, .80, .165)], C, .06), spl("bridge", [(0, .165, .52, .125), (0, .100, .72, .115), (0, .042, .900, .092)], C, .05), spl("jaw", [(0, -.190, .30, .165), (0, -.250, .66, .120)], C, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.160, .082, .60), 30, 6, .070, .044, .040, 12, "#d9a53f", C, "#2a1c16", (.66, .72), .010, face=.42)
    ear = lambda sg: grp("ear", [ball("shell", [0, .080, 0], [.270, .310, .120], C), ball("root", [0, -.030, .01], [.230, .170, .150], C, blend=.03), ball("bowl", [0, .100, .072], [.190, .225, .120], "#e8d3b0", mode="sub", blend=.012)], at=[.292, .335, .290], rotate=[-4, 24, -34], blend=.03, **m_)
    pads = [ball("pad", [.092, -.125, .865], [.250, .225, .260], W, **m_), ball("between", [0, -.105, .905], [.13, .14, .17], W, blend=.03), ball("chin", [0, -.300, .745], [.300, .185, .270], W, blend=.025), ball("beard", [0, -.355, .690], [.20, .20, .22], W, blend=.04), ball("lip_side", [.180, -.170, .710], [.17, .19, .30], W, blend=.05, **m_)]
    pads += cat_mouth(mass, pads, W, [("philtrum", front, [(0, .00), (0, -.08), (0, -.140), (0, -.196)], .010, {}), ("smile", front, [(0, -.192), (.050, -.228), (.120, -.240), (.185, -.222), (.235, -.185)], .012, m_)], beds=BEDS, P0=(.09, -.12, .87))
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.200, .105, .100], N), ball("point", [0, -.034, .006], [.090, .085, .080], N, blend=.03), ball("nostril", [.058, -.016, .036], [.048, .030, .040], "#3a2420", mode="sub", **m_)], at=[0, .010, .980], rotate=[-14, 0, 0])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .06
    tp = [(0, .880, -.600, .050), (0, .790, -.735, .040), (.010, .590, -.815, .034), (.020, .400, -.860, .031), (.030, .290, -.965, .028), (.036, .300, -1.085, .026)]
    tail = [spl("tail", tp, C, .05)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat)
    # mane: one mantle round face, neck and chest, then rows of big locks, the row at the face on top
    mantle = [ball("crown", [.025, 1.150, .655], [.400, .340, .300], M2), ball("ruff", [.025, 1.020, .640], [.500, .540, .300], M2, blend=.06), ball("neck", [0, .965, .455], [.530, .600, .460], M2, blend=.08), ball("chest", [0, .790, .575], [.380, .480, .330], M2, blend=.08), ball("shoulder", [.135, .800, .400], [.250, .440, .300], M3, blend=.06, **m_), ball("nape", [0, 1.030, .330], [.360, .280, .460], M2, blend=.08)]
    MF = B.Hide([*coat, *mantle]); hair = []; ax = wrap([(.055, 1.055, .820), (.020, 1.00, .600), (0, .93, .300), (0, .88, .020)]); g = np.random.default_rng(3)
    def row(n, t, As, l, r, cs, lift=.42, tip=.016):
        for i, a in enumerate(As):
            s_ = 1 if a >= 0 else -1; q = l*(1, .84, 1.14, .92)[i % 4]; k = abs(a); fall = s_*(34*math.sin(math.radians(k)))*(1 if k < 150 else .2); fall = max(-132, min(132, a+fall))-a if k < 132 else fall; w = 9*(1 if i % 2 else -1); r_ = r*(1, 1.12, .92)[i % 3]
            pts = [(t, a), (t+q*.30, a+fall*.25+w), (t+q*.62, a+fall*.65+w*.6), (t+q, a+fall-w*.6)]
            hair.append(B.lay(f"{n}{i}", MF, ax, pts, [r_*.60, r_*1.05, r_*.85, r_*.24], [-.50*r_, lift*.35*r_, lift*.55*r_, tip], cs[i % len(cs)], .010))
    row("back", .50, [-116, -96, -76, -55, -32, -9, 14, 37, 58, 79, 99, 119], .25, .050, (M3, M2, M3))
    row("mid", .27, [-136, -110, -86, -62, -38, -13, 11, 35, 60, 85, 110, 135], .27, .050, (M2, M3, M2))
    row("rim", .055, [-150, -124, -99, -76, -56, -9, 13, 59, 81, 104, 128, 152], .25, .043, (M1, M1, tone(M1, M2, .5)))
    for j, (y, xs, l, r, cs) in enumerate(((.675, (-.120, -.045, .035, .115), .125, .046, (M3,)), (.800, (-.165, -.085, .0, .085, .165), .20, .048, (M3, M2)), (.905, (-.200, -.120, -.040, .045, .125, .205), .21, .048, (M2, tone(M1, M2, .6))))):
        for i, x in enumerate(xs):
            q = l*(1, 1.16, .88)[(i+j) % 3]; w = .014*(1 if (i+j) % 2 else -1)
            hair.append(B.lay(f"chest{j}_{i}", MF, front, [(x, y), (x*.97+w, y-q*.32), (x*.88+w*.6, y-q*.66), (x*.72-w, y-q)], [r*.8, r*1.05, r*.85, r*.24], [-.45*r, .15*r, .24*r, .016], cs[i % len(cs)], .010))
    tp_ = look((.035, 1.215, .700), 12, 42)      # over the brow, between the ears
    for i, (x, y, dx, l, c) in enumerate(((-.088, -.055, -.030, .20, M1), (-.030, -.035, -.012, .22, tone(M1, M2, .5)), (.032, -.038, .014, .20, M1), (.090, -.060, .034, .21, tone(M1, M2, .5)))):
        hair.append(B.lay(f"brow{i}", MF, tp_, [(x, y), (x+dx*.4+.008, y+l*.33), (x+dx*.9, y+l*.68), (x+dx*1.2, y+l)], [.026, .044, .036, .011], [-.018, .008, .012, .014], c, .010))
    tuft = [spl("tuft", [(.034, .292, -1.010, .024), (.037, .300, -1.085, .046), (.040, .318, -1.165, .044), (.042, .345, -1.235, .012)], M3, 0), *[spl(f"tuft{i}", [(.036+x*.3, .296+y*.3, -1.045, .018), (.038+x, .304+y, -1.120, .024), (.042+x*.8, .325+y*.8+.01, -1.205, .012)], (M2, M3)[i % 2], .006) for i, (x, y) in enumerate(((.030, .012), (-.030, .014), (.006, -.030), (.0, .036)))]]
    tf, fd = [], []
    for sg in (1, -1):
        v = side(sg); j = .012*sg
        fd += relief(F, v, [([(.075+j, .93), (.060, .82), (.095, .70), (.170, .62)], .026, .015), ([(-.215, .90), (-.190+j, .78), (-.170, .67)], .026, .013), ([(-.470, .90), (-.485, .76), (-.455, .62)], .020, .011)], C, f"fold{sg}_")
    under = [patches("under", [*core, *[x for x in legs if x["name"][3:] in ("triceps",)]], [spl("belly", [(0, .500, .20, .115), (0, .490, .02, .105), (0, .545, -.16, .095), (0, .630, -.31, .070)], W)], W, .008, blend=.02)]
    Ls = [("Meat", inflate(core, -.035, "#a8443c"), .6), ("Fur_tawny", [grp("coat", [*coat, H("Head", [*ec, ear(1)], blend=.006), *tail, *tf, *fd])], .85), ("Fur_white", [*under, H("Muzzle", pads)], .85), ("Hair_mane", [grp("mantle", mantle), grp("locks", hair), *tuft], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    # the face stays free of the mantle: hollow it where the head comes through
    Ls[3][1][0]["children"].append(H("face_room", [ball("room", [0, -.02, .76], [.76, .90, .80], M1), ball("ear_room", [.340, .440, .450], [.31, .36, .36], M2, **m_)], mode="sub", blend=.02))
    out_("lion", "c02", "Male lion standing in stride, calm, the head high and a little turned. Mass: deep chest, straight back, tucked waist, heavy forelegs on big round paws, true elbow, wrist, stifle and hock; long broad face with a flat bridge, wide nose, deep chin and small round ears. Mane: one mantle round face, neck and chest under four rows of large overlapping locks, golden at the face, dark brown at shoulder and chest. Cut: ear bowls, lids, mouth, nostrils, whisker beds, soft folds between the muscles. Added: cream muzzle and belly, thin tail with a dark tuft. Mirror: head; mane and legs differ left and right.",
         "lion", ["big cat", "lioness", "king of the jungle"], ["desert"], Ls, {"Meat": "meat", "Fur_tawny": FUR(), "Fur_white": FUR(), "Hair_mane": FUR("hair"), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, ("Fur_tawny", "Fur_white", "Horn_claws"))
    head_spot(AN+"lion", "c02", V(at)+rot(ro)@(V(0, .23, .30)*ln), .95*ln, 1, facing(ro))


# ================================================================ leopard
def leopard():
    C, K, W, N, HN = "#e6b45e", "#2f2521", "#f6ecda", "#b9746a", "#4a423c"; g = np.random.default_rng(11)
    core = B.trunk([(.495, .35, .106), (.480, .21, .130), (.484, .00, .124), (.500, -.20, .112), (.518, -.38, .112), (.524, -.50, .084)], [(.622, .30, .046), (.598, .15, .046), (.580, -.06, .046), (.598, -.29, .050), (.582, -.48, .044)], C, [(.400, .32, .076), (.377, .11, .080), (.396, -.10, .068), (.442, -.30, .056)], C, .045)
    legs, claws, J = gather(C, ((.066, .632, .20), (.096, .478, .355), (.094, .355, .205), (.080, .165, .248), (.083, 0, .278), (.085, -.060)), ((.070, .600, -.31), (.060, .550, -.48), (.102, .378, -.255), (.081, .188, -.490), (.084, 0, -.430), (-.090, .075)), .047, .051, dict(w=.112, l=.138, h=.062, claw=.006), dict(w=.100, l=.132, h=.058, claw=.006), HN, .032, .036)
    neck = [spl("neck", [(0, .520, .30, .118), (0, .580, .425, .106), (.006, .632, .530, .092)], C, .045), spl("throat", [(0, .440, .34, .090), (0, .510, .455, .082), (.006, .590, .550, .070)], C, .045)]
    at, ro, ln = (.010, .655, .540), (8, 20, -3), .245; h = B.Head(C)
    h.mass(ball("cranium", [0, .080, .28], [.62, .54, .66], C), ball("cheek", [.185, -.070, .32], [.38, .42, .42], C, blend=.08, **m_), ball("brow", [.130, .170, .490], [.23, .16, .24], C, blend=.07, **m_),
           spl("muzzle", [(0, -.050, .46, .195), (0, -.070, .77, .150)], C, .06), spl("bridge", [(0, .155, .54, .110), (0, .090, .74, .092), (0, .040, .885, .076)], C, .05), spl("jaw", [(0, -.170, .30, .145), (0, -.215, .62, .100)], C, .05))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.158, .078, .60), 30, 6, .076, .052, .044, 12, "#a9b653", C, "#201917", (.66, .74), .010, face=.42)
    ear = lambda sg: grp("ear", [ball("shell", [0, .080, 0], [.250, .310, .110], C), ball("back", [0, .088, -.022], [.238, .300, .100], K), ball("root", [0, -.030, .01], [.220, .170, .140], C, blend=.03), ball("bowl", [0, .100, .066], [.176, .225, .110], "#ecd8c0", mode="sub", blend=.012)], at=[.240, .300, .200], rotate=[-8, 22, -26], blend=.03, **m_)
    pads = [ball("pad", [.086, -.105, .830], [.232, .205, .250], W, **m_), ball("between", [0, -.090, .870], [.12, .13, .16], W, blend=.03), ball("chin", [0, -.245, .710], [.260, .145, .250], W, blend=.025), ball("lip_side", [.170, -.145, .670], [.16, .17, .30], W, blend=.05, **m_)]
    pads += cat_mouth(mass, pads, W, [("philtrum", front, [(0, .02), (0, -.06), (0, -.115), (0, -.165)], .010, {}), ("smile", front, [(0, -.162), (.046, -.198), (.112, -.208), (.175, -.190), (.225, -.158)], .012, m_)], beds=BEDS[1:4], P0=(.085, -.10, .83))
    face = [patches("pale", mass, [ball("under_eye", [.180, -.022, .62], [.13, .055, .30], W, rotate=[0, 0, -22], **m_), ball("over_eye", [.140, .195, .57], [.17, .080, .24], W, rotate=[0, 0, 14], **m_), ball("jowl", [0, -.330, .40], [.50, .26, .60], W)], W, .010, blend=.012)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.160, .095, .090], N), ball("point", [0, -.030, .004], [.076, .078, .074], N, blend=.025), ball("nostril", [.047, -.014, .034], [.040, .027, .036], "#5a302c", mode="sub", **m_)], at=[0, .018, .945], rotate=[-12, 0, 0])]
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .04
    tp = [(0, .565, -.520, .044), (0, .500, -.620, .037), (.008, .345, -.715, .033), (.020, .205, -.790, .031), (.036, .140, -.900, .030), (.050, .175, -1.015, .029), (.055, .265, -1.075, .028), (.052, .345, -1.070, .018)]
    tail = [spl("tail", tp, C, .035)]; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); tf, fd, wt, st = [], [], [], []
    for sg in (1, -1):
        v = side(sg); 
        fd += relief(F, v, [([(-.255, .565), (-.225, .49), (-.200, .42)], .016, .008), ([(.085, .575), (.075, .50), (.105, .43)], .016, .008)], C, f"fold{sg}_")
    white = [patches("under", [*core, *neck, *[x for x in legs if x["name"][3:] in ("point", "triceps")]], [spl("belly", [(0, .345, .40, .080), (0, .300, .24, .078), (0, .285, .05, .078), (0, .315, -.14, .070), (0, .375, -.30, .046)], W), ball("chest", [0, .42, .48], [.15, .20, .18], W), ball("throat", [.008, .505, .60], [.15, .17, .18], W)], W, .006, blend=.05)]
    # rosettes: open rings in staggered rows along the flank, each with its own size, gap and turn
    zt = lambda z: (.52-z)/1.04; body = wrap([(0, .50, .52), (0, .50, 0), (0, .51, -.52)]); WF = B.Hide([*coat, *white])
    done = []
    def rosette(n, v, p, r, ex, two, sq=1.0):
        """v: ray function; p: centre; ex: what one metre is in its two numbers."""
        a0 = g.uniform(0, 360); parts = ([(a0, a0+128), (a0+176, a0+300)] if two else [(a0, a0+g.uniform(235, 285))])
        c3 = F.hits([v(*p)])[0][0]
        if any(np.linalg.norm(c3-q) < r+k+.009 for q, k in done): return
        done.append((c3, r))
        for i, (x, y) in enumerate(parts):
            m = 4 if two else 6; th = np.radians(np.linspace(x, y, m)); q = r*g.uniform(.88, 1.10, m); w = r*.31
            st.append(B.mark(f"{n}_{i}", F, v, [(p[0]+ex[0]*b*math.cos(t), p[1]+ex[1]*b*sq*math.sin(t)) for t, b in zip(th, q)], [w*.55, *(w*g.uniform(.8, 1.25, m-2)), w*.55], K, .006))
    def dot(n, F_, v, p, s, turn=0, rise=.006, to=None, c=K): (st if to is None else to).append(B.spot(n, F_, v, p, s, c, min(rise, max(s)*.16), turn))
    for sg in (1, -1):
        for j, (a, z0, m, dz, r) in enumerate(((28, .275, 8, .100, .029), (57, .228, 8, .100, .034), (86, .125, 6, .098, .031))):
            for i in range(m):
                z = z0-dz*i+.022*sg*(-1)**j+g.uniform(-.010, .010); al = a+g.uniform(-4, 4)
                rosette(f"ros{sg}{j}{i}", body, (zt(z), sg*al), r*g.uniform(.80, 1.18), (1/1.04, 330), i % 4 == (j+(sg > 0)) % 4)
        for i, (z, y, r) in enumerate(((-.415, .535, .028), (-.375, .470, .027), (-.455, .455, .024))): rosette(f"rump{sg}{i}", side(sg), (z+.01*sg, y), r, (1, 1), False)
        for i, (x, y) in enumerate(((.060, .500), (.075, .430), (.062, .365))): dot(f"rear{sg}{i}", F, back, (sg*x, y+.012*sg), (.026, .032))
        for i in range(8): z = .33-.105*i+.014*sg; dot(f"spine{sg}{i}", F, body, (zt(z), sg*(8+2*(i % 2))), (.021, .046))
        for i, (z, a) in enumerate(((.16, 112), (.075, 106), (-.01, 111), (-.095, 105), (-.18, 109), (.115, 128), (.03, 130), (-.06, 129), (-.145, 128))): dot(f"low{sg}{i}", WF, body, (zt(z+.012*sg), sg*a), (.036-.004*(i % 3), .025), 15*(-1)**i)
        # shoulder and thigh: solid spots, getting smaller down the leg
        for i, (z, y, s) in enumerate(((.300, .575, .038), (.345, .515, .036), (.285, .500, .036), (.225, .455, .034), (.315, .445, .033), (.262, .405, .031), (.205, .395, .028), (.300, .385, .026), (-.345, .455, .038), (-.410, .420, .036), (-.330, .395, .032), (-.275, .420, .032), (-.385, .355, .030), (-.450, .480, .032), (-.335, .340, .026))): dot(f"limb{sg}{i}", F, side(sg), (z+.008*sg, y+.006*sg), (s*g.uniform(.8, 1), s*g.uniform(.75, 1.05)), g.uniform(-40, 40))
        q = "l" if sg > 0 else "r"
        for nm, ks, items in (("arm", ("elb", "wri"), ((.30, 80), (.42, 25), (.50, 120), (.62, 70), (.76, 20), (.84, 115), (1.0, 60))), ("leg", ("sti", "hock"), ((.45, 120), (.55, 70), (.68, 25), (.76, 140), (.92, 85)))):
            jj = J[("f" if nm == "arm" else "h")+q]; a, b = (V(jj[k]) for k in ks); lw = wrap([a, (a+b)/2, b, b+(b-a)*.25], up=(0, 0, 1))
            for i, (u, an) in enumerate(items): dot(f"{nm}{sg}{i}", F, lw, (u*.8, sg*an), (.024-.0012*i, .020), 20*(-1)**i, .005)
        nk = wrap([(0, .53, .32), (0, .59, .44), (.006, .64, .54)])
        for i, (u, an, s) in enumerate(((.10, 30, .030), (.42, 22, .026), (.72, 32, .023), (.25, 66, .030), (.58, 64, .026), (.05, 96, .028), (.42, 100, .025), (.78, 88, .020))): dot(f"neck{sg}{i}", WF, nk, (u, sg*an), (s*.85, s*1.1), 30*(-1)**i)
    for i, (x, y, s) in enumerate(((-.052, .455, .022), (.030, .478, .020), (.058, .425, .024), (-.020, .410, .022), (.004, .525, .018))): dot(f"chest{i}", WF, front, (x, y), (s, s*1.25), 25*(-1)**i)
    TF = B.Hide(tail); ta = wrap([p[:3] for p in tp], up=(0, 0, -1)); st += [B.lay(f"tail_ring{i}", TF, ta, [(u, a) for a in range(0, 420, 60)], .022, -.016, K) for i, u in enumerate((.52, .62, .72, .81, .89))]
    for i, (u, a) in enumerate(((.10, 40), (.10, -60), (.18, 0), (.20, 95), (.21, -110), (.28, 45), (.29, -45), (.36, 0), (.38, 110), (.39, -110))): dot(f"tail{i}", TF, ta, (u, a), (.028, .034), 0, .005)
    st.append(spl("tail_tip", [(.0555, .292, -1.076, .024), (.054, .325, -1.073, .033), (.052, .365, -1.069, .027), (.050, .395, -1.060, .0101)], K))
    # face: rows of small dots over the brow, bars at the corner of the eye and on the cheek
    hs = []; top = look((0, .16, .32), 0, 50); FF = B.Hide([*mass]); HD = lambda n, v, p, s, t=0: dot(n, FF, v, p, s, t, .014, hs)
    for i, (x, y, s) in enumerate(((.040, -.045, .040), (.105, -.010, .042), (.028, .035, .044), (.095, .070, .046), (.160, .050, .042), (.035, .115, .048), (.115, .150, .050), (.045, .200, .050), (.170, .125, .042))):
        for sg in (1, -1): HD(f"brow{sg}{i}", top, (sg*(x+.006*sg), y+.010*sg), (s*.72, s), sg*20)
    for sg in (1, -1):
        ck = look((sg*.2, -.05, .34), sg*64, 0)
        hs.append(B.mark(f"eyebar{sg}", FF, ck, [(-sg*-.02, .105), (sg*.045, .085), (sg*.105, .040)], [0, .015, 0], K, .014))
        for i, (x, y) in enumerate(((-.03, .01), (.05, -.01), (.12, -.04), (-.02, -.075), (.06, -.095), (.13, -.13))): HD(f"cheek{sg}{i}", ck, (sg*x, y+.006*sg), (.048, .032), -sg*22)
    Ls = [("Meat", inflate(core, -.022, "#a8443c"), .6), ("Fur_yellow", [grp("coat", [*coat, H("Head", [*ec, ear(1)], blend=.006), *tail, *tf, *fd])], .85), ("Fur_white", [grp("white", white), H("Face", face), H("Muzzle", pads)], .85), ("Fur_black_rosettes", [grp("rosettes", st), H("Face_spots", hs)], .85), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_claws", claws, .45), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out_("leopard", "c02", "Leopard walking slowly, long and low, the small head turned to look. Mass: slim trunk with a hollow back, short strong legs in a wide stride, true elbow, wrist, stifle and hock, long tail that sweeps the ground and curls up; short muzzle, round ears, pale green eyes. Cut: ear bowls, lids, mouth, nostrils, whisker beds, soft folds. Added: rosettes as open rings of unlike size on the flanks, flat raised pieces on the coat itself; solid spots along the spine, on neck, legs, belly and face; rings and a black tip on the tail; white under the body. Mirror: head; legs and spots differ left and right.",
         "leopard", ["jaguar", "cheetah", "big cat", "panther"], ["forest"], Ls, {"Meat": "meat", "Fur_yellow": FUR(), "Fur_white": FUR(), "Fur_black_rosettes": FUR(), "Skin_nose": "skin", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, ("Fur_yellow", "Fur_white", "Horn_claws"))
    head_spot(AN+"leopard", "c02", V(at)+rot(ro)@(V(0, .23, .30)*ln), .62*ln, 1, facing(ro))


# ================================================================ elephant
def elephant():
    C, D, IV, NA = "#aba29a", "#8a817a", "#f1e7cf", "#d9cbb5"
    core = B.trunk([(1.93, .85, .58), (1.90, .40, .72), (1.87, -.15, .77), (1.93, -.70, .74), (1.98, -1.15, .62), (1.95, -1.42, .44)], [(2.38, .80, .30), (2.32, .35, .31), (2.33, -.15, .33), (2.44, -.65, .34), (2.28, -1.15, .34), (2.02, -1.48, .24)], C, [(1.52, .65, .40), (1.42, .15, .42), (1.43, -.35, .42), (1.55, -.85, .38)], C, .22)
    legs, nails, J = [], [], {}
    for q, sg, dz in (("fl", 1, .13), ("fr", -1, -.12)):
        P_ = [(.33, 2.10, .66, .37), (.41, 1.58, .74, .315), (.43, 1.12, .76+dz*.5, .245), (.425, .74, .78+dz*.8, .212), (.425, .38, .79+dz, .198), (.425, .20, .81+dz, .215)]
        J[q] = [(sg*x, y, z, w) for x, y, z, w in P_]; f = (sg*.425, .81+dz)
        legs += [spl(q+"_leg", J[q], C, .16), ball(q+"_elbow", [sg*.43, 1.26, .60+dz*.4], [.38, .46, .40], C, blend=.12), ball(q+"_knee", [sg*.425, .74, .84+dz*.8], [.38, .40, .36], C, blend=.10), ball(q+"_foot", [f[0], .13, f[1]+.03], [.52, .40, .58], C, blend=.08)]
    for q, sg, dz in (("hl", 1, -.14), ("hr", -1, .13)):
        P_ = [(.32, 1.95, -1.00, .47), (.40, 1.42, -.92+dz*.3, .345), (.41, 1.05, -1.00+dz*.5, .245), (.405, .70, -1.17+dz*.8, .198), (.405, .38, -1.17+dz, .190), (.405, .20, -1.13+dz, .208)]
        J[q] = [(sg*x, y, z, w) for x, y, z, w in P_]; f = (sg*.405, -1.12+dz)
        legs += [spl(q+"_leg", J[q], C, .16), ball(q+"_stifle", [sg*.42, 1.24, -.80+dz*.4], [.42, .56, .42], C, blend=.14), ball(q+"_heel", [sg*.405, .60, -1.26+dz*.9], [.30, .40, .28], C, blend=.10), ball(q+"_foot", [f[0], .13, f[1]+.03], [.48, .38, .56], C, blend=.08)]
    neck = [spl("neck", [(0, 2.08, .75, .54), (0, 2.18, 1.12, .47)], C, .16)]
    at, ro, ln = (.02, 2.20, 1.10), (0, 11, 0), 1.0; h = B.Head(C)
    tk = [(0, .10, .56, .310), (0, -.26, .770, .265), (0, -.68, .870, .212), (0, -1.10, .905, .172), (.005, -1.48, .900, .142), (.020, -1.78, .905, .120), (.055, -1.955, .985, .106), (.085, -1.960, 1.100, .096), (.10, -1.895, 1.175, .088)]
    h.mass(ball("cranium", [0, .24, .28], [.82, .90, .92], C), ball("dome", [.130, .455, .25], [.42, .50, .60], C, blend=.14, **m_), ball("face", [0, -.06, .36], [.76, .90, .70], C, blend=.12), ball("cheek", [.230, -.14, .30], [.34, .64, .54], C, blend=.10, **m_), spl("trunk", tk, C, .12),
           spl("sheath", [(.185, -.06, .60, .150), (.225, -.30, .72, .128), (.240, -.44, .790, .100)], C, .07, **m_), spl("jaw", [(0, -.34, .34, .20), (0, -.52, .54, .135), (0, -.585, .66, .080)], C, .07), spl("brow", [(.235, .10, .40, .10), (.275, .125, .52, .085), (.215, .09, .66, .07)], C, .08, **m_))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.24, .015, .50), 66, 4, .074, .049, .041, -8, "#7a4e26", C, "#4a3f39", (.72, .82), .012, face=.30)
    tt = wrap([p[:3] for p in tk], up=(0, 0, 1)); TF = B.Hide([x for x in mass if x["name"] == "trunk"]); cut = []
    us = [.155, .20, .245, .29, .335, .38, .425, .47, .515, .56, .605, .65, .695, .74, .785, .83, .875, .92]
    for i, u in enumerate(us):      # rings of the trunk: open at the back, a little uneven
        a = (76 if i < 5 else 118)+10*math.sin(i*2.3); w = .016 if u < .7 else .013; k = .006*(-1)**i
        cut.append(B.lay(f"ring{i}", TF, tt, [(u-k, -a), (u+k, -a*.55), (u, 0), (u+k, a*.55), (u-k, a)], [.010, w, w*1.1, w, .010], [.011, w*.25, w*.05, w*.25, .011], D, .012, mode="sub"))
    cut += [ball("nostril", [.10+.036, -1.880, 1.262], [.040, .052, .10], "#5b4a45", mode="sub"), ball("nostril_", [.10-.036, -1.884, 1.262], [.040, .052, .10], "#5b4a45", mode="sub")]
    HF = lambda n, v, pts, w, d: B.groove(n, hF, v, pts, w, D, d, blend=.012, **m_)
    ck = look((.24, .0, .50), 66, 0); cut += [HF("eye_fold", ck, [(-.100, -.055), (-.035, -.098), (.045, -.090), (.105, -.045)], [.010, .014, .014, .010], .012), HF("eye_fold2", ck, [(-.085, -.110), (.0, -.150), (.080, -.135)], [.010, .014, .010], .010), HF("lid_fold", ck, [(-.090, .060), (-.02, .100), (.070, .080)], [.010, .014, .010], .010), HF("mouth", side(), [(.40, -.44), (.52, -.445), (.62, -.475), (.70, -.52)], [.012, .017, .017, .012], .016)]
    # ears: a thin fan with a rolled upper and front edge, swept back; the lower lobe hangs
    def ear(sg):
        rim = [(.02, .30), (.16, .515), (.42, .585), (.70, .475), (.865, .215), (.860, -.090), (.740, -.350), (.545, -.590), (.380, -.720), (.250, -.655), (.150, -.420), (.050, -.200)]; zf = lambda x, y: .050-.20*(x-.35)**2-.05*(y+.1)**2
        k = [ball("fan", [.400, .100, .035], [1.02, .98, .110], C), ball("front", [.200, .020, .040], [.58, .96, .115], C, blend=.05), ball("lobe", [.385, -.330, .030], [.56, .84, .100], C, blend=.05, rotate=[0, 0, 12]), ball("outer", [.600, .000, .000], [.58, .86, .100], C, blend=.05, rotate=[0, 14, 0]),
             spl("roll", [(x, y, zf(x, y)+(.022 if y > .1 else 0), w) for (x, y), w in zip(rim, (.040, .052, .058, .054, .042, .032, .028, .027, .028, .027, .028, .034))], C, .035)]
        EF = B.Hide(k); vf = lambda x, y: (V(x, y, 3.), V(0, 0, -1.)); vb = lambda x, y: (V(x, y, -3.), V(0, 0, 1.))
        k += [B.groove(f"rib{i}", EF, vf, q, [.022, .042, .042, .018], C, .020, blend=.075) for i, q in enumerate(([(.17, .16), (.34, .26), (.52, .34), (.66, .36)], [(.20, .05), (.40, .07), (.58, .07), (.76, .05)], [(.17, -.07), (.33, -.16), (.49, -.24), (.63, -.30)], [(.13, -.17), (.22, -.32), (.30, -.46), (.35, -.60)]))]
        k += [B.groove(f"back_rib{i}", EF, vb, q, [.020, .040, .018], C, .018, blend=.075) for i, q in enumerate(([(.20, .12), (.45, .20), (.68, .22)], [(.22, -.04), (.42, -.20), (.56, -.36)]))]
        g_ = grp("ear", k, at=[.320, .130, .175], rotate=[-4, 38+(4 if sg > 0 else -5), -4], blend=.045); return g_ if sg > 0 else flip(g_)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .16; tusk = [spl("tusk", [(.240, -.455, .800, .070), (.275, -.62, .930, .070), (.300, -.775, 1.110, .058), (.312, -.845, 1.290, .042), (.314, -.850, 1.430, .027), (.310, -.830, 1.530, .012)], IV, **m_)]
    tl = [(0, 2.14, -1.60, .095), (0, 1.90, -1.80, .062), (.01, 1.45, -1.88, .046), (.03, 1.10, -1.90, .040)]; tail = [spl("tail", tl, C, .07)]
    coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); fd = []
    G_ = lambda n, v, pts, w, d: fd.append(B.groove(n, F, v, pts, [w*.5, *[w]*(len(pts)-2), w*.4], C if w > .03 else D, d, blend=w*(1.7 if w > .03 else 1.1)))
    for sg in (1, -1):
        v = side(sg); j = .03*sg; q = "l" if sg > 0 else "r"
        G_(f"shoulder{sg}", v, [(.30+j, 2.05), (.27, 1.78), (.33, 1.52), (.45, 1.34)], .042, .030); G_(f"shoulder_b{sg}", v, [(.18+j, 1.86), (.14, 1.66), (.19, 1.46)], .034, .020)
        G_(f"flank{sg}", v, [(-.42-j, 1.98), (-.50, 1.72), (-.58, 1.46), (-.66, 1.30)], .042, .030); G_(f"flank_b{sg}", v, [(-.28-j, 1.80), (-.34, 1.60), (-.42, 1.42)], .034, .018)
        G_(f"rump{sg}", v, [(-1.22, 1.90), (-1.27, 1.68), (-1.24, 1.44)], .032, .020)
        for p, ys, a0 in (("f"+q, (.90, .80, .69, .35), 0), ("h"+q, (.98, .88, .44, .35), 0)):
            lw = wrap([x[:3] for x in J[p][2:]], up=(0, 0, 1)); top_, bot = J[p][2][1], J[p][-1][1]
            for i, y in enumerate(ys):
                t = (top_-y)/(top_-bot); w = 80+12*(-1)**i; m = sg*18; G_(f"knee_{p}{i}", lw, [(t-.03, m-w), (t+.015*(-1)**i, m-w*.4), (t+.02, m+w*.4), (t-.025, m+w)], .024, .017)
        for p, rays in (("f"+q, (-54, -19, 17, 52)), ("h"+q, (-42, 0, 42))):
            f = next(x for x in legs if x["name"] == p+"_foot"); LF = B.Hide([x for x in legs if x["name"].startswith(p)]); c0 = V(f["at"])*V(1, 0, 1)+V(0, .090, 0)
            for i, a in enumerate(rays):
                a_ = math.radians(a+sg*7); d = V(math.sin(a_), .10, math.cos(a_)); nails.append(B.spot(f"nail_{p}{i}", LF, lambda x, y: (c0, unit(d), 1), (0, 0), (.122, .135) if a in (-19, 17, 0) else (.108, .120), NA, .020))
    tuft = [spl("tuft", [(.028, 1.14, -1.900, .040), (.034, 1.00, -1.905, .056), (.040, .82, -1.900, .044), (.044, .66, -1.885, .014)], "#4f4540"), *[spl(f"strand{i}", [(.030+x*.4, 1.10, -1.90+z*.4, .020), (.036+x, .92, -1.900+z, .028), (.044+x*1.1, .72-l, -1.885+z, .012)], "#4f4540", .008) for i, (x, z, l) in enumerate(((.035, .01, .02), (-.035, .0, .06), (0, -.035, -.02)))]]
    Ls = [("Meat", inflate(core, -.10, "#a8443c"), .6), ("Skin_grey", [grp("skin", [*coat, *tail, H("Head", [*ec, ear(1), ear(-1)], blend=.02), *fd, H("Folds", [{k: v for k, v in x.items() if k != "mode"} for x in cut], mode="sub", blend=.012)])], .8), ("Ivory_tusks", [H("Tusks", tusk)], .35), ("Horn_toenails", nails, .5), ("Hair_tail", tuft, .8), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out_("elephant", "c02", "African elephant walking slowly, trunk hanging and its tip curled forward, ears half spread. Mass: deep barrel with a dip behind the shoulder and a high croup, pillar legs with knee, heel and round foot; double domed head, cheeks, tusk sheaths and trunk as one blended body. Cut: rings of the trunk, a few deep folds at shoulder, flank, knees and round the eyes, mouth, nostrils, lids. Added: fan ears with a rolled upper edge, soft ribs and a hanging lobe; curved tusks, toenails (four in front, three behind), thin tail with a tuft. Mirror: face; ears, legs and folds differ left and right.",
         "elephant", ["baby elephant"], ["forest"], Ls, {"Meat": "meat", "Skin_grey": FUR("skin"), "Ivory_tusks": "ivory", "Horn_toenails": "horn", "Hair_tail": "hair", "Obsidian_eyes": "obsidian"}, ("Skin_grey", "Horn_toenails"))
    head_spot(AN+"elephant", "c02", V(at)+rot(ro)@V(0, .22, .30), .84, 1, facing(ro))


# ================================================================ dinosaur
def dinosaur():
    from people import lens
    C, D, Y, YD, IV, HN, MO, TG = "#83b358", "#5f8f45", "#e6dfa6", "#c3b981", "#f5eeda", "#5a5042", "#a34a48", "#d98482"
    core = B.trunk([(1.76, .60, .25), (1.58, .42, .345), (1.40, .14, .405), (1.32, -.18, .385), (1.30, -.48, .295)], [(1.90, .40, .16), (1.74, .10, .17), (1.60, -.22, .17), (1.50, -.52, .15)], C, [(1.44, .50, .26), (1.25, .24, .30), (1.13, -.06, .27)], C, .12)
    tp = [(0, 1.32, -.42, .330), (0, 1.24, -.80, .245), (.02, 1.13, -1.20, .172), (.065, 1.05, -1.58, .112), (.130, 1.07, -1.92, .064), (.190, 1.16, -2.17, .026)]; tail = [spl("tail", tp, C, .12)]
    neck = [spl("neck", [(0, 1.70, .52, .270), (0, 1.92, .66, .235), (.01, 2.12, .74, .220)], C, .10)]
    legs, claws, JJ = [], [], {}
    for q, sg, dz in (("l", 1, .15), ("r", -1, -.14)):
        x = lambda v: sg*v; hip, kn, hk, ft = (x(.24), 1.42, -.12), (x(.345), .86, .13+dz*.45), (x(.335), .40, -.20+dz*.9), (x(.350), .105, -.02+dz); JJ[q] = dict(hip=hip, kn=kn, hk=hk, ft=ft)
        legs += [B.muscle(q+"_thigh", hip, kn, .42, .66, C, .10, long=1.34), B.muscle(q+"_ham", (x(.25), 1.20, -.34), (x(.33), .74, -.02+dz*.6), .28, .40, C, .10, long=1.25), spl(q+"_shin", [(*kn, .175), (x(.345), .68, .02+dz*.6, .150), (x(.340), .52, -.11+dz*.8, .100), (*hk, .088)], C, .08), spl(q+"_calf", [(x(.342), .74, -.09+dz*.6, .10), (x(.338), .56, -.20+dz*.8, .055), (hk[0], .45, -.255+dz*.9, .050)], C, .05),
                 ball(q+"_hock", R(V(hk)+V(0, 0, -.015)), [.185, .220, .215], C, blend=.04), spl(q+"_foot", [(*hk, .082), (x(.343), .24, -.11+dz, .078), (*ft, .095)], C, .04)]
        for i, (a, l) in enumerate(((-30, .33), (2, .39), (33, .33))):
            a = math.radians(a+sg*8); d = V(math.sin(a), 0, math.cos(a)); f = V(ft); p = [f+d*.02, f+d*l*.45+V(0, .010, 0), f+d*l*.80+V(0, -.020, 0), f+d*l+V(0, -.040, 0)]
            legs.append(spl(f"{q}_toe{i}", [(*a_, w) for a_, w in zip(p, (.085, .076, .068, .056))], C, .03)); e = p[-1]
            claws.append(spl(f"{q}_claw{i}", [(*(e+d*.020+V(0, .018, 0)), .040), (*(e+d*.085+V(0, .006, 0)), .029), (*(e+d*.140+V(0, -.045, 0)), .0105)], HN))
        legs.append(spl(q+"_spur", [(ft[0]-sg*.055, .16, ft[2]-.07, .040), (ft[0]-sg*.095, .125, ft[2]-.115, .032)], C, .03)); claws.append(spl(q+"_spurclaw", [(ft[0]-sg*.095, .125, ft[2]-.115, .024), (ft[0]-sg*.125, .075, ft[2]-.150, .0105)], HN))
    arms = []
    for sg, up in ((1, .03), (-1, -.03)):
        a = [(sg*.24, 1.64, .55, .115), (sg*.335, 1.50, .60, .088), (sg*.355, 1.375, .635, .066), (sg*.325, 1.375+up, .770, .056), (sg*.290, 1.395+up*1.5, .865, .050)]; arms.append(spl(f"arm{sg}", a, C, .05)); w = V(a[-1][:3])
        for i, (dx, dy) in enumerate(((.045, .015), (-.030, .030))):
            t = w+V(sg*dx, dy-.010, .085); arms.append(spl(f"finger{sg}{i}", [(*w, .036), (*(w+V(sg*dx*.7, dy, .050)), .032), (*t, .026)], C, .015)); claws.append(spl(f"fclaw{sg}{i}", [(*t, .021), (*(t+V(sg*dx*.15, -.012, .040)), .016), (*(t+V(sg*dx*.2, -.050, .060)), .0101)], HN))
    # head: deep skull, square muzzle, brow ridges, jaw a little open in a smile
    at, ro, ln = (.012, 2.050, .680), (6, 13, 0), .98; h = B.Head(C)
    h.mass(ball("cranium", [0, .130, .20], [.46, .42, .52], C), spl("snout", [(0, .110, .34, .185), (0, .085, .60, .165), (0, .050, .820, .145)], C, .06), ball("lip", [.092, .000, .62], [.19, .20, .64], C, blend=.05, **m_), ball("tip", [0, .025, .870], [.300, .235, .230], C, blend=.04), ball("jowl", [.140, -.060, .16], [.25, .44, .36], C, blend=.07, **m_),
           spl("jaw", [(0, -.170, .16, .135), (0, -.215, .44, .115), (0, -.215, .70, .100), (0, -.205, .800, .085)], C, .05), ball("jaw_side", [.085, -.195, .50], [.16, .17, .66], C, blend=.05, **m_), spl("brow", [(.125, .270, .12, .050), (.165, .290, .24, .058), (.150, .250, .38, .048), (.105, .200, .50, .034)], C, .035, **m_), spl("nose_ridge", [(0, .245, .46, .036), (0, .225, .62, .040), (0, .180, .78, .034)], C, .04))
    mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.15, .155, .31), 62, 4, .066, .050, .042, 4, "#e2b23c", C, "#2c3320", (.50, .86), .012, face=.36)
    wedge = grp("mouth", [box("upper", [0, -.105-1, .22+1], [2, 2, 2], MO, round=0), grp("lower", [box("b", [0, 1, 1], [2, 2, 2.6], MO, round=0)], at=[0, -.112, .22], rotate=[9.5, 0, 0], mode="intersect")], mode="sub", blend=.012)
    hc = [B.groove("smile", hF, side(), [(.30, -.112), (.23, -.105), (.170, -.075), (.135, -.030)], [.018, .016, .014, .010], MO, .022, **m_), B.groove("jowl_fold", hF, side(), [(.045, .04), (.075, -.09), (.13, -.20)], [.010, .016, .010], D, .012, blend=.02, **m_)]
    h.nostril((.072, .115, .905), 42, (.052, .036), 24, "#26301c", el=22)
    nost = h.coat[len(mass):]; tongue = [spl("tongue", [(0, -.185, .27, .055), (0, -.180, .50, .062), (0, -.190, .69, .050)], TG), ball("groove", [0, -.115, .52], [.020, .06, .36], MO, mode="sub", blend=.02)]
    # teeth follow the edge of the jaws: found on the closed head's own surface at mouth height
    teeth = []
    def rim(y_, zs, xs, n, up):
        for i, z in enumerate(zs):
            y = y_(z)
            P = hF.hits([side(1)(z, y)])[0][0]; s_ = (1, .78, 1.12)[i % 3]; teeth.append(ball(f"{n}{i}", [P[0]-(.036 if up > 0 else .044), y+(.024 if up < 0 else 0), z], [.036*s_**.5, (.132 if up > 0 else .090)*s_, .042*s_**.5], IV, rotate=[up*6, 0, up*-6], **m_))
        for i, x in enumerate(xs):
            y = y_(.80); P = hF.hits([front(x, y)])[0][0]; teeth.append(ball(f"{n}f{i}", [x, y+(.024 if up < 0 else 0), P[2]-(.040 if up > 0 else .065)], [.040, (.120 if up > 0 else .088, .100)[i % 2], .036], IV, **m_))
    rim(lambda z: -.100, (.40, .475, .55, .625, .70, .775), (.035, .098), "up", 1); rim(lambda z: -.118-.167*(z-.22), (.50, .58, .66, .73), (.045,), "low", -1)
    H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .09
    body = [*core, *tail, *neck, *legs, *arms]; coat = [*body, *sk]; F = B.Hide(coat); fd = []
    for sg in (1, -1):
        v = side(sg); fd += relief(F, v, [([(.26, 1.62), (.20, 1.44), (.24, 1.24)], .030, .016), ([(-.40, 1.56), (-.46, 1.36), (-.40, 1.12)], .030, .020), ([(.40, 1.98), (.50, 1.80), (.50, 1.62)], .026, .014)], C, f"fold{sg}_")
    # belly: broad plates from the throat to under the tail
    ax = wrap([(0, 2.02, .72), (0, 1.80, .58), (0, 1.55, .36), (0, 1.36, .02), (0, 1.32, -.42), (0, 1.24, -.80), (.02, 1.13, -1.20), (.065, 1.05, -1.58)], up=(0, .5, -1)); BC = [*core, *tail, *neck]; BF = B.Hide(bigger(BC, .014))
    pat = patches("plates", BC, [spl("run", [(0, 1.93, .98, .125), (0, 1.72, .86, .165), (0, 1.44, .79, .200), (0, 1.16, .56, .225), (0, .97, .20, .215), (0, .95, -.16, .190), (0, 1.00, -.52, .150), (.015, .985, -.92, .110), (.040, .975, -1.30, .070), (.075, .960, -1.55, .030)], Y)], Y, .014, blend=0)
    pl = [B.lay(f"plate{i}", BF, ax, [(t, 180+a) for a in (-62, -32, 0, 32, 62)], [.012, .015, .016, .015, .012], .003, YD, .010, mode="sub") for i, t in enumerate(np.linspace(.055, .80, 13))]
    # back: a row of large scales, biggest over the hips, and a few darker bands
    sp = wrap([(0, 2.10, .70), (0, 1.90, .55), (0, 1.66, .30), (0, 1.45, 0), (0, 1.32, -.42), (0, 1.24, -.80), (.02, 1.13, -1.20), (.065, 1.05, -1.58), (.130, 1.07, -1.92)], up=(0, 1, -.6)); sc = []
    ts = np.linspace(.03, .97, 14); Ps, Ns = F.hits([sp(t, 0) for t in ts])
    for i, (p, n, t) in enumerate(zip(Ps, Ns, ts)):
        s_ = float(np.interp(t, (0, .15, .45, .8, 1), (.62, .80, 1.12, .70, .40))); a = Ps[min(i+1, 13)]-Ps[max(i-1, 0)]; y = unit(unit(n)+unit(a)*.55); M = np.column_stack([y, np.cross(V(1, 0, 0), y), V(1, 0, 0)]); M[:, 1] = np.cross(M[:, 2], M[:, 0])
        sc.append(lens(f"scale{i}", p+y*.028*s_, .135*s_, .088*s_, .075*s_, D, rotate=euler(M)))
    for sg in (1, -1):
        for i, (t, a0, a1, w) in enumerate(((.24, 20, 74, .030), (.34, 16, 82, .036), (.45, 18, 76, .036), (.555, 16, 84, .034), (.655, 18, 86, .030), (.75, 18, 92, .025), (.84, 20, 90, .019))):
            t += .012*sg; sc.append(B.mark(f"band{sg}{i}", F, sp, [(t, sg*a0), (t+.012, sg*(a0*.5+a1*.5)), (t-.008, sg*a1)], [w*1.1, w*1.7, 0], D, .010))
    Ls = [("Meat", inflate(core, -.06, "#a8443c"), .6), ("Skin_green", [grp("skin", [*coat, *fd, H("Head", ec, blend=.006)]), *sc], .7), ("Skin_belly", [grp("belly", [pat, *pl])], .7), ("Skin_mouth", [H("Mouth", tongue)], .5), ("Ivory_teeth", [H("Teeth", teeth)], .35), ("Horn_claws", claws, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    # cuts of the head act on the whole skin: hoist them out of their group
    ch = Ls[1][1][0]["children"]; ch += [H("Mouth_cut", [{k: v for k, v in wedge.items() if k not in ("mode", "blend")}], mode="sub", blend=.012), H("Head_cuts", [{k: v for k, v in x.items() if k != "mode"} for x in [*hc, *nost]], mode="sub", blend=.006)]
    out_("dinosaur", "c02", "Friendly green T-rex striding upright, tail out for balance, the big head a little turned with its mouth open in a smile. Mass: deep chest and belly, thick thighs, shin, hock and three-toed feet, tiny two-fingered arms, heavy tapering tail; deep skull with jowls, square muzzle and brow ridges. Cut: mouth as a wedge between the jaws, smile, nostrils, lids, soft folds. Added: teeth along both jaws, tongue, light belly plates from throat to tail, a row of large leaf-shaped scales down the back, darker bands, claws. Mirror: head; the legs stride.",
         "dinosaur", ["dino", "T-rex"], ["forest"], Ls, {"Meat": "meat", "Skin_green": FUR("skin"), "Skin_belly": FUR("skin"), "Skin_mouth": "skin", "Ivory_teeth": "ivory", "Horn_claws": "horn", "Obsidian_eyes": "obsidian"}, ("Skin_green", "Horn_claws"))
    head_spot(AN+"dinosaur", "c02", V(at)+rot(ro)@(V(0, .255, .24)*ln), .42*ln, 1, facing(ro))


# ================================================================ hoofed animals: shared small parts
def hoofed(C, fore, hind, t, th, hf, hh, st, bl=None):
    """Four legs from the joints of the +x side; st: the stride of fl, fr, hl, hr."""
    from he22 import leg, hleg
    legs, horn, J = [], [], {}
    for q, src, sg, dz in (("fl", fore, 1, st[0]), ("fr", fore, -1, st[1]), ("hl", hind, 1, st[2]), ("hr", hind, -1, st[3])):
        P_ = [(sg*x, y, z+dz*w) for (x, y, z), w in zip(src, (0, 0, .15, .6, 1, 1.05))]; f = q[0] == "f"; J[q] = (leg if f else hleg)(*P_)
        a, h = (B.foreleg if f else B.hindleg)(q, J[q], t if f else th, C, C, hf if f else hh, **({"blend": bl} if bl else {})); legs += a; horn += h
    return legs, horn, J
def eye_at(hF, at, az, el):
    P, N = hF.hits([look(at, az, el)(0, 0)]); return P[0], N[0]
def band(n, F, v, pts, w):
    """A stripe as a tube along the skin, to be clipped by `patches`: half width w per point, 0 = a pointed end."""
    return B.lay(n, F, v, pts, [max(.010, x) for x in w], [0 if x else -.011 for x in w], "#000000")
def ear_turn(ro, d, face):
    """The turn of an ear in its head's frame, from where its tip points and its bowl looks in the world."""
    return euler(rot(ro).T@basis(d, face))
def solid(cuts_): return [{k: v for k, v in x.items() if k != "mode"} for x in cuts_]
def swell(h, at, az, el, a, face, c):
    """The eyeball under the skin: a soft bulge just inside the lids that eye_pair will set there, so that they do not stand out as a ball."""
    P, N = eye_at(h.F, at, az, el); d = unit(N*(1-face)+V(math.sin(math.radians(az))*.8, .05, 1)*face); h.mass(ball("eye_swell", R(P-d*.80*a), 2.44*a, c, blend=.045, **m_))
def eye_rings(skin, P, at, ro, ln, d, hole, tip, c, rise):
    """Pale ring round each eye, on the surface where head and neck are one: d its size, hole the room for the lids, in head lengths."""
    M = rot(ro); out = []
    for sg in (1, -1):
        w = R(V(at)+M@(V(sg*P[0], P[1], P[2])*ln)); t = euler(M@rot((tip, 0, 0)))
        out.append(grp(f"eye_ring{sg}", [patches("ring", skin, [ball("r", w, R(V(d)*ln), c, rotate=t)], c, rise, blend=0), ball("eye_room", w, R(V(hole)*ln), c, mode="sub", blend=.003, rotate=t)]))
    return out
def leg_wrap(pts): return wrap(pts, up=(0, 0, 1))


# ================================================================ zebra
def zebra():
    C, K, HF, IN = "#f0ebe0", "#2d2928", "#5c5048", "#b9aca0"; g = np.random.default_rng(8)
    body = B.trunk([(.960, .48, .185), (.965, .26, .245), (.935, .0, .285), (.955, -.27, .280), (1.020, -.49, .235), (1.015, -.64, .155)], [(1.262, .34, .070), (1.215, .14, .072), (1.182, -.08, .088), (1.212, -.38, .100), (1.170, -.64, .078)], C, [(.800, .38, .100), (.745, .08, .125), (.775, -.20, .125)], None, .06)
    np_ = [(0, 1.07, .38, .195), (.008, 1.24, .57, .160), (.018, 1.41, .72, .128), (.028, 1.51, .78, .096)]
    neck = [spl("neck", np_, C, .06), spl("crest", [(0, 1.27, .32, .075), (.008, 1.425, .50, .075), (.018, 1.565, .66, .070), (.028, 1.62, .76, .064)], C, .06), spl("throat", [(0, .90, .51, .145), (.008, 1.10, .66, .116), (.018, 1.29, .775, .090), (.028, 1.40, .815, .082)], C, .06), ball("breast", [.086, .885, .565], [.20, .25, .18], C, blend=.03, **m_)]
    legs, horn, J = hoofed(C, ((.10, 1.215, .32), (.148, .915, .505), (.148, .755, .345), (.128, .435, .385), (.124, .165, .393), (.124, 0, .462)), ((.125, 1.155, -.38), (.105, 1.02, -.64), (.170, .785, -.27), (.142, .480, -.540), (.134, .170, -.512), (.134, 0, -.432)), .071, .080, dict(r=.062, h=.078, horn=HF), dict(r=.058, h=.074, horn=HF), (.045, -.060, -.075, .050))
    hind = [ball(f"croup{sg}", [sg*.115, 1.085, -.43], [.26, .34, .40], C, blend=.06) for sg in (1, -1)]
    h = B.Head(C)
    h.mass(spl("topline", [(0, .08, -.02, .120), (0, .110, .20, .135), (0, .070, .48, .098), (0, .025, .78, .078), (0, -.015, .92, .068)], C), spl("middle", [(0, -.05, .10, .14), (0, -.05, .35, .122), (0, -.055, .62, .086), (0, -.06, .87, .084)], C, .05),
           ball("jowl", [.080, -.100, .150], [.140, .38, .38], C, blend=.035, **m_), spl("jawbone", [(.070, -.220, .20, .046), (.052, -.170, .42, .044), (.036, -.140, .68, .040), (.020, -.135, .83, .038)], C, .03, **m_), spl("orbit", [(.110, .135, .16, .044), (.126, .150, .25, .046), (.106, .112, .35, .038)], C, .03, **m_),
           ball("muzzle", [0, -.055, .890], [.225, .205, .210], C, blend=.05), ball("chin", [0, -.150, .850], [.120, .085, .135], C, blend=.02), ball("lip", [0, -.090, .950], [.170, .105, .115], C, blend=.03), ball("nose_wing", [.072, -.016, .935], [.080, .112, .105], C, blend=.03, rotate=[0, 0, 25], **m_))
    swell(h, (.135, .092, .285), 62, 8, .066, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, (.135, .092, .285), 62, 8, .066, .046, .037, -13, "#4a2c1a", C, "#171210", (1.15, .78), .010, face=.38); h.coat = list(ec)
    muz = [patches("muzzle_dark", mass, [ball("d", [0, -.10, .985], [.50, .52, .44], K, rotate=[-24, 0, 0])], K, .010)]; MF = B.Hide(bigger(mass, .010))
    h.F = MF; k0 = len(h.coat); h.nostril((.080, -.012, .950), 50, (.042, .070), -28, "#0f0c0b"); h.line("mouth", [(1.0, -.104), (.94, -.112), (.86, -.112), (.76, -.094)], .0165, "#0f0c0b", deep=.018); muz_cut = h.coat[k0:]; h.coat = h.coat[:k0]
    ear = lambda n, c, i, a: grp(n, [spl("shell", [(0, -.03, 0, .048), (0, .07, 0, .074), (0, .18, -.010, .066), (0, .275, -.006, .034), (0, .315, -.004, .014)], c), spl("cup", [(0, .035, .066, .032), (0, .10, .066, .058), (0, .19, .050, .048), (0, .275, .026, .016)], i, .006, mode="sub")], at=[a[0], .190, -.010], rotate=a[1], blend=.03)
    ears = [ear("ear_l", C, IN, (.086, ear_turn((47, 16, -2), (.30, 1, -.02), (.75, 0, 1)))), ear("ear_r", C, IN, (-.086, ear_turn((47, 16, -2), (-.16, 1, -.12), (-.10, 0, 1))))]; h.coat += ears
    at, ro, ln = (.034, 1.560, .785), (47, 16, -2), .565; H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .05
    tl = [(0, 1.170, -.655, .050), (0, 1.150, -.745, .044), (0, 1.000, -.815, .038), (.006, .840, -.835, .034)]; tail = [spl("tail", tl, C, .03)]
    coat = [*body, *hind, *neck, *legs, *sk, *tail]; F = B.Hide([*body, *hind, *neck, *legs, *sk]); st, fd = [], []; bz = wrap([(0, .985, .62), (0, .985, 0), (0, .985, -.78)]); zt = lambda z: (.62-z)/1.40
    ST = lambda n, v, pts, w: st.append(band(n, F, v, pts, w))
    nk = wrap([(0, 1.10, .30), (.008, 1.25, .52), (.018, 1.42, .69), (.028, 1.53, .80), (.032, 1.60, .86)])
    for sg in (1, -1):
        j = .012*sg; q = "l" if sg > 0 else "r"; U = lambda s_: g.uniform(-s_, s_)
        # neck: across it, wide at the crest, thin at the throat
        for i, (u, w, a1) in enumerate(((.05, .027, 128), (.195, .028, 146), (.335, .026, 156), (.47, .024, 160), (.60, .021, 156), (.72, .018, 146), (.83, .016, 128), (.93, .013, 104))): u += j*.7; ST(f"neck{sg}{i}", nk, [(u, sg*1), (u-.012, sg*42), (u+.010+U(.008), sg*a1*.66), (u+.030, sg*a1)], [w, w*1.05, w*.75, 0])
        # flank: from the spine down, forward over the shoulder in front, bending over the haunch behind
        for i, (p, w) in enumerate((([(.300, 2), (.340, 40), (.400, 72), (.475, 94)], .026), ([(.205, 2), (.225, 40), (.270, 76), (.350, 106)], .027), ([(.110, 2), (.114, 45), (.135, 88), (.185, 128)], .026), ([(.018, 2), (.014, 46), (.030, 92), (.055, 140)], .026), ([(-.075, 2), (-.082, 46), (-.066, 92), (-.040, 142)], .026), ([(-.170, 2), (-.172, 44), (-.150, 86), (-.115, 132)], .026),
                                   ([(-.270, 2), (-.258, 38), (-.225, 76), (-.180, 116)], .027), ([(-.380, 2), (-.358, 34), (-.305, 66), (-.225, 98)], .029), ([(-.495, 3), (-.465, 34), (-.395, 60), (-.285, 86)], .030), ([(-.605, 4), (-.575, 34), (-.495, 56), (-.360, 77)], .030))):
            ST(f"flank{sg}{i}", bz, [(zt(z+j*(.8 if i % 2 else -.4)+U(.006)), sg*a) for z, a in p], [w*.85, w*1.05, w*.85, 0])
        # thigh and legs: round them, from behind to the front, lower in front
        jf, jh = J["f"+q], J["h"+q]; V_ = lambda k, d=(0, 0, 0): tuple(V(k)+V(sg*d[0], *d[1:])); hw = leg_wrap([(sg*.105, 1.16, -.47), (sg*.120, .97, -.45), (sg*.140, .78, -.36+.15*(jh["sti"][2]+.27)), V_(jh["hock"]), V_(jh["fet"])]); fw = leg_wrap([(sg*.125, 1.00, .42), V_(jf["elb"], (0, 0, .015)), V_(jf["wri"]), V_(jf["fet"])])
        for i, (u, a0, a1, w, d) in enumerate(((.045, 178, 84, .028, .085), (.135, 182, 62, .028, .085), (.225, 176, 40, .026, .075), (.310, 180, 18, .023, .060), (.388, 190, -4, .020, .046), (.458, 206, -24, .017, .034), (.520, 210, -38, .015, .024), (.578, 212, -46, .014, .014))):
            u += .010*sg; ST(f"thigh{sg}{i}", hw, [(u, sg*a0), (u+d*.10, sg*(a0*.68+a1*.32)), (u+d*.45, sg*(a0*.34+a1*.66)), (u+d, sg*a1)], [w*.7, w, w*.9, 0])
        for i, (u, a0, a1, w, d) in enumerate(((.080, 128, 14, .021, -.040), (.170, 150, 0, .020, -.030), (.260, 172, -18, .018, -.020), (.345, 190, -34, .016, -.012), (.425, 202, -46, .015, -.008), (.500, 208, -54, .0135, -.004), (.570, 210, -56, .013, 0))):
            u += .010*sg; ST(f"arm{sg}{i}", fw, [(u-d*.4, sg*a0), (u, sg*(a0*.66+a1*.34)), (u, sg*(a0*.33+a1*.67)), (u-d, sg*a1)], [0, w, w, 0])
        for nm, jj, a, us in (("fore", jf, "wri", (.03, .22, .41, .60, .79)), ("hind", jh, "hock", (.05, .23, .41, .59, .77))):      # below the knee: whole rings, a tilted disc each
            for i, u in enumerate(us): p0, p1 = V(jj[a]), V(jj["fet"]); st.append(ball(f"{nm}{sg}{i}", R(p0+(p1-p0)*(u+.03*sg)), [.17, .034-.002*i, .17], K, rotate=euler(basis(p0-p1, (0, 0, 1))@rot((9*(-1)**i+U(4), 0, 8*(-1)**(i+(sg > 0)))))))
        ST(f"chest{sg}", front, [(sg*.150, .90), (sg*.105, .965), (sg*.020, .985)], [0, .015, 0]); ST(f"chest_b{sg}", front, [(sg*.150, 1.015), (sg*.100, 1.065), (sg*.018, 1.085)], [0, .015, 0])
    ST("spine", over, [(.0, .22), (0, .0), (0, -.25), (0, -.50), (0, -.655)], [.012, .016, .017, .017, .012])
    # face: bars that run down the nose and round the cheek
    hs = []; HM = lambda n, v, p, w: hs.append(B.lay(n, hF, v, p, [max(.010, x) for x in w], [0 if x else -.011 for x in w], K)); top = look((0, .10, .42), 0, 78)
    for sg in (1, -1):
        for i, (p, w) in enumerate((([(.024, .300), (.028, .10), (.021, -.16), (.012, -.38)], .015), ([(.070, .260), (.080, .08), (.064, -.15), (.044, -.36)], .015))): HM(f"brow{sg}{i}", top, [(sg*x, y+.012*sg) for x, y in p], [0, w, w, 0])
        v = side(sg)
        for i, (p, w) in enumerate((([(.045, .150), (.030, .020), (.050, -.130), (.110, -.250)], .017), ([(.125, .080), (.110, -.020), (.130, -.140), (.190, -.230)], .017), ([(.215, .030), (.200, -.050), (.220, -.130), (.280, -.195)], .016), ([(.350, .060), (.310, -.020), (.320, -.105), (.375, -.165)], .015), ([(.455, .065), (.420, -.005), (.425, -.080), (.470, -.145)], .014), ([(.555, .055), (.530, -.010), (.530, -.070), (.570, -.125)], .013), ([(.645, .045), (.630, -.015), (.635, -.085)], .012))): HM(f"cheek{sg}{i}", v, [(z+.008*sg, y) for z, y in p], [0, *[w]*(len(p)-2), 0])
    # mane: a stiff upright brush, white and black in turn as on the neck
    mane = []; m = 17
    for i in range(m):
        t = i/(m-1); u = -.02+1.0*t; (o, d, _), (o2, d2, _) = nk(max(0, u), 0), nk(min(1, max(0, u)+.02), 0); p = F.hits([nk(max(0, u), 0)])[0][0]; l = .066+.070*math.sin(math.pi*min(1, t*.98+.08)); up = unit(unit(d)+V(0, .10, -.05)+V(0, 0, .30*t**3)); lean = .05*(-1)**i
        mane.append(B.muscle(f"mane{i}", p-up*.035, p+up*l*(1.05 if i % 3 else .95)+V(lean*.1, 0, 0), .056, .112, C if i % 2 else K, .003, out=(1, 0, 0), long=1.16))
    HB = lambda q: V(at)+rot(ro)@(V(q)*ln); mane += [spl(f"forelock{i}", [(*HB((x*.5, .235, -.08)), .017), (*HB((x, .268, .03)), .018), (*HB((x*1.3, .262, .14+.03*(i % 2))), .0101)], K, .004) for i, x in enumerate((-.055, -.02, .02, .055))]
    TF = B.Hide(tail); ta = wrap([p[:3] for p in tl], up=(0, 0, -1)); docks = [B.mark(f"dock{i}", TF, ta, [(u, -95), (u+.03, 0), (u, 95)], [0, .013, 0], K, .005) for i, u in enumerate((.30, .46, .62, .78))]
    brush = [spl("brush", [(.004, .885, -.832, .034), (.008, .76, -.845, .050), (.012, .60, -.840, .046), (.016, .44, -.820, .014)], K, .004), *[spl(f"strand{i}", [(.004+x*.4, .87, -.832+z*.4, .020), (.008+x, .72, -.845+z, .028), (.012+x*1.2, .56, -.838+z*1.2, .024), (.018+x*.7, l, -.815+z, .0102)], (K, "#3d3735")[i % 2], .004) for i, (x, z, l) in enumerate(((.034, .0, .42), (-.034, .004, .46), (.004, -.036, .40), (0, .034, .48)))]]
    Ls = [("Meat", inflate(body, -.045, "#a8443c"), .6), ("Fur_white", [grp("coat", [*coat, H("Head", h.coat, blend=.006), *fd, H("Muzzle_cuts", solid(muz_cut), mode="sub")])], .8), ("Fur_black_stripes", [patches("stripes", [*body, *hind, *neck, *legs], st, K, .007, blend=0), *docks, H("Face_stripes", [patches("face", mass, hs, K, .011, blend=0)]), H("Muzzle", [grp("dark", [*muz, *muz_cut])])], .8), ("Hair_mane", [*mane, *brush], .8), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out_("zebra", "c03", "Plains zebra standing with its weight on uneven legs, head a little turned, one ear aside. Mass: round barrel, thick short neck, blended muscles on true joints (shoulder blade, elbow, knee, stifle, hock, fetlock); long head with jowl and soft muzzle, broad round ears. Cut: lids, ears, nostrils, mouth, hooves flat on the ground. Added: every stripe a flat raised lens that follows the body: across the neck, down the flank, bending over the haunch towards the thigh, round the legs in thin rings, thick to thin, left and right unlike; dark muzzle; stiff upright mane in white and black tufts, tail brush. No symmetry but the head's.",
         "zebra", ["zebra foal"], ["farm"], Ls, {"Meat": "meat", "Fur_white": FUR(), "Fur_black_stripes": FUR(), "Hair_mane": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"zebra", "c03", V(at)+rot(ro)@(V(0, .145, .200)*ln), .40*ln, 1, facing(ro))


# ================================================================ donkey
def donkey():
    C, W, K, HF, IN = "#a59b92", "#ebe3d6", "#4b3d35", "#5f5349", "#d9cbbb"
    body = B.trunk([(.765, .40, .152), (.765, .22, .198), (.738, .0, .234), (.752, -.22, .228), (.805, -.40, .190), (.800, -.52, .126)], [(1.000, .26, .054), (.968, .08, .057), (.940, -.10, .068), (.966, -.31, .080), (.925, -.52, .062)], C, [(.640, .30, .082), (.585, .05, .106), (.606, -.18, .104)], None, .05)
    neck = [spl("neck", [(0, .850, .31, .152), (-.006, .975, .455, .124), (-.014, 1.085, .555, .094)], C, .05), spl("crest", [(0, 1.000, .26, .058), (-.006, 1.075, .400, .062), (-.014, 1.175, .530, .058)], C, .05), spl("throat", [(0, .715, .415, .112), (-.006, .865, .525, .090), (-.014, .990, .605, .074)], C, .05), ball("breast", [.066, .705, .455], [.15, .19, .14], C, blend=.03, **m_)]
    legs, horn, J = hoofed(C, ((.080, .965, .25), (.116, .730, .405), (.116, .600, .275), (.102, .345, .303), (.099, .132, .310), (.099, 0, .364)), ((.098, .925, -.30), (.082, .820, -.510), (.133, .630, -.215), (.111, .385, -.432), (.105, .135, -.410), (.105, 0, -.344)), .058, .065, dict(r=.050, h=.066, horn=HF), dict(r=.047, h=.062, horn=HF), (-.020, .070, .045, -.055), .034)
    h = B.Head(C)
    h.mass(spl("topline", [(0, .090, -.02, .135), (0, .115, .20, .150), (0, .070, .48, .112), (0, .025, .76, .092), (0, -.015, .90, .080)], C), spl("middle", [(0, -.05, .10, .155), (0, -.055, .35, .135), (0, -.060, .62, .102), (0, -.065, .85, .098)], C, .05),
           ball("jowl", [.086, -.105, .160], [.155, .42, .42], C, blend=.035, **m_), spl("jawbone", [(.076, -.235, .20, .050), (.058, -.185, .42, .048), (.040, -.155, .66, .046), (.022, -.150, .80, .044)], C, .03, **m_), spl("orbit", [(.118, .140, .16, .048), (.134, .155, .25, .050), (.114, .115, .36, .042)], C, .03, **m_),
           ball("muzzle", [0, -.060, .865], [.255, .225, .235], C, blend=.05), ball("chin", [0, -.165, .830], [.135, .095, .150], C, blend=.025), ball("lip", [0, -.095, .935], [.195, .115, .125], C, blend=.03), ball("nose_wing", [.082, -.018, .915], [.088, .115, .110], C, blend=.03, rotate=[0, 0, 25], **m_))
    ep = ((.140, .095, .290), 62, 8); swell(h, *ep, .064, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .064, .046, .036, -10, "#5a3820", W, "#1d1613", (1.15, .74), .008, face=.38); P, N = eye_at(hF, *ep)
    pale = [patches("muzzle_pale", mass, [ball("d", [0, -.09, .960], [.60, .60, .56], W, rotate=[-24, 0, 0])], W, .010)]
    MF = B.Hide(bigger(mass, .010)); h.F = MF; h.coat = []; h.nostril((.090, -.014, .925), 50, (.044, .072), -28, "#3a2f2b"); h.line("mouth", [(.985, -.112), (.925, -.122), (.84, -.122), (.74, -.104)], .0165, "#4a3a34", deep=.018); mz = h.coat
    def ear(n, x, r_): return [grp(n, [spl("shell", [(0, -.04, 0, .055), (0, .10, 0, .083), (0, .28, -.012, .086), (0, .46, -.014, .058), (0, .59, -.006, .022)], C), spl("cup", [(0, .05, .076, .034), (0, .14, .078, .064), (0, .29, .064, .068), (0, .45, .040, .040), (0, .555, .020, .014)], IN, .006, mode="sub")], at=[x, .200, .000], rotate=r_, blend=.03)]
    ears = ear("ear_l", .095, ear_turn((40, -15, 2), (.34, 1, .02), (.45, 0, 1)))+ear("ear_r", -.095, ear_turn((40, -15, 2), (-.50, 1, -.22), (-1.1, 0, 1)))
    tips = [grp(e["name"]+"_tip", [spl("t", [(0, .530, -.012, .046), (0, .565, -.008, .042), (0, .602, -.006, .028)], K)], at=e["at"], rotate=e["rotate"]) for e in ears]
    at, ro, ln = (-.018, 1.125, .565), (40, -15, 2), .485; H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .045
    tl = [(0, .925, -.535, .040), (0, .895, -.605, .034), (-.004, .760, -.650, .028), (-.008, .590, -.655, .024), (-.010, .480, -.645, .022)]; tail = [spl("tail", tl, C, .025)]
    bodyF = [*body, *neck, *legs]; coat = [*bodyF, *sk, *tail]; F = B.Hide([*bodyF, *sk]); fd = []
    for sg in (1, -1):
        v = side(sg); fd += relief(F, v, [([(.235, .960), (.275, .860), (.330, .765), (.375, .690)], .016, .009), ([(.085, .890), (.075, .770), (.130, .650)], .018, .010), ([(-.150, .880), (-.115, .770), (-.140, .660)], .018, .010), ([(-.410, .880), (-.400, .740), (-.385, .600)], .015, .009)], C, f"fold{sg}_")
        fd += [B.groove(f"rib{sg}{i}", F, v, [(z, .855), (z-.018, .77), (z-.010, .68)], [.014, .020, .014], C, .006, blend=.026) for i, z in enumerate((.015, -.055))]
    belly = [patches("belly", [*body, *[x for x in legs if x["name"][3:] in ("triceps", "point", "blade")]], [spl("b", [(0, .490, .42, .100), (0, .460, .24, .120), (0, .430, .05, .125), (0, .450, -.16, .125), (0, .540, -.34, .095)], W)], W, .006, blend=.02)]
    for q, sg in (("fl", 1), ("fr", -1), ("hl", 1), ("hr", -1)):      # pale inside of the upper legs
        f = q[0] == "f"; a, b = (V(J[q][k]) for k in (("elb", "wri") if f else ("sti", "hock"))); d = V(-sg*.050, 0, .010 if f else .030)
        belly.append(patches("inner_"+q, [x for x in legs if x["name"] in (q+"_forearm", q+"_gaskin")], [spl("s", [(*(a*.95+b*.05+d*1.2), .046), (*(a*.45+b*.55+d), .034), (*(b*.95+a*.05+d*.7), .016)], W)], W, .005))
    # the cross: a line down the spine, a bar over the shoulders, thin at its ends
    sh = wrap([(0, .80, .40), (0, .80, .0)]); cr = [band("spine", F, over, [(0, .30), (0, .10), (0, -.15), (0, -.38), (0, -.545)], [.018, .019, .018, .018, .014]), band("cross", F, sh, [(.42, -106), (.44, -70), (.46, -35), (.46, 0), (.46, 35), (.44, 72), (.40, 110)], [0, .015, .019, .021, .019, .015, 0])]
    cr = [patches("cross", [*body, *neck, *[x for x in legs if x["name"][3:] in ("blade", "triceps", "thigh", "ham", "point")]], cr, K, .006, blend=0)]
    TF = B.Hide(tail); cr.append(B.mark("tail_line", TF, back, [(0, .885), (-.004, .77), (-.008, .62)], [.012, .012, .010], K, .005))
    nk = wrap([(0, .86, .24), (-.006, .985, .42), (-.014, 1.10, .56), (-.018, 1.165, .63)]); mane = []; m = 15; D2 = "#5d4d43"
    for i in range(m):
        t = i/(m-1); p, n_ = F.hits([nk(t*.97, 0)]); p = p[0]; up = unit(unit(nk(t*.97, 0)[1])+V(0, .10, .12)); l = .048+.030*math.sin(math.pi*min(1, t*1.05+.10))+.007*(-1)**i
        mane.append(B.muscle(f"mane{i}", p-up*.028, p+up*l+V(.006*(-1)**i, 0, 0), .042, .092, (K, D2)[i % 2], .003, out=(1, 0, 0), long=1.16))
    HB = lambda q: V(at)+rot(ro)@(V(q)*ln); mane += [spl(f"forelock{i}", [(*HB((x*.5, .250, -.08)), .015), (*HB((x, .284, .04)), .016), (*HB((x*1.35, .278, .16+.04*(i % 2))), .0101)], (K, D2)[i % 2], .004) for i, x in enumerate((-.060, -.02, .022, .062))]
    brush = [spl("brush", [(-.010, .515, -.648, .024), (-.011, .430, -.645, .038), (-.012, .330, -.636, .034), (-.012, .235, -.622, .0105)], K, .004), *[spl(f"strand{i}", [(-.010+x*.4, .50, -.648+z*.4, .015), (-.011+x, .40, -.645+z, .021), (-.012+x*1.1, .29, -.635+z, .017), (-.012+x*.6, l, -.620+z, .0101)], (D2, K)[i % 2], .004) for i, (x, z, l) in enumerate(((.026, 0, .225), (-.026, .002, .245), (0, -.026, .215), (0, .024, .255)))]]
    Ls = [("Meat", inflate(body, -.036, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*coat, H("Head", [*ec, *ears], blend=.006), *fd, H("Muzzle_cuts", solid(mz), mode="sub")])], .85), ("Fur_white_muzzle_belly", [grp("under", belly), *eye_rings([*neck, *sk], P, at, ro, ln, (.200, .175, .225), (.110, .092, .125), 14, W, .004), H("Muzzle", [grp("pale", [pale[0], *mz])])], .85), ("Fur_dark_cross", [*cr, H("Ear_tips", tips)], .85), ("Hair_mane", [*mane, *brush], .8), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out_("donkey", "c03", "Grey donkey standing patiently, stocky and short in the leg, its big head turned a little aside, one long ear pricked and one swung out. Mass: deep barrel with a sagging belly, low thick neck, blended muscles on true joints; heavy head with deep jowl and square soft muzzle, very long ears. Cut: ears, lids, nostrils, mouth, soft folds, hooves flat on the ground. Added: pale muzzle, eye rings, belly and inner legs proud of the coat, dark cross along the spine and over the shoulders, short upright mane in tufts, ear tips, thin tail with a tuft. No symmetry but the head's.",
         "donkey", ["mule", "burro", "ass", "jackass"], ["farm"], Ls, {"Meat": "meat", "Fur_grey": FUR(), "Fur_white_muzzle_belly": FUR(), "Fur_dark_cross": FUR(), "Hair_mane": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"donkey", "c03", V(at)+rot(ro)@(V(0, .150, .195)*ln), .41*ln, 1, facing(ro))


# ================================================================ deer
def deer():
    C, W, N, HF, AT, AD, IN = "#bd8655", "#f3eadb", "#2a2320", "#3b322d", "#cdb491", "#a98a66", "#ecd9c6"
    body = B.trunk([(.800, .35, .115), (.792, .20, .156), (.788, .0, .160), (.808, -.20, .150), (.836, -.36, .142), (.835, -.47, .102)], [(.975, .23, .046), (.948, .06, .049), (.943, -.12, .051), (.962, -.31, .057), (.915, -.475, .050)], C, [(.692, .27, .070), (.668, .06, .076), (.702, -.18, .062), (.750, -.32, .046)], None, .045)
    neck = [spl("neck", [(0, .870, .27, .136), (.004, 1.010, .385, .104), (.010, 1.150, .470, .082), (.014, 1.250, .515, .070)], C, .045), spl("throat", [(0, .770, .360, .102), (.004, .915, .455, .080), (.010, 1.075, .520, .064), (.014, 1.190, .550, .056)], C, .045), ball("breast", [0, .765, .395], [.17, .20, .15], C, blend=.04)]
    legs, horn, J = hoofed(C, ((.060, .940, .20), (.088, .735, .335), (.087, .615, .220), (.076, .350, .250), (.073, .125, .257), (.073, 0, .296)), ((.076, .900, -.26), (.064, .805, -.455), (.100, .640, -.190), (.084, .395, -.430), (.078, .130, -.405), (.078, 0, -.352)), .043, .049, dict(r=.036, h=.056, horn=HF, cloven=True, turn=5), dict(r=.034, h=.054, horn=HF, cloven=True, turn=5), (.045, -.050, -.080, .055), .028)
    h = B.Head(C)
    h.mass(ball("cranium", [0, .085, .16], [.42, .42, .48], C), spl("topline", [(0, .110, .22, .165), (0, .070, .46, .125), (0, .015, .72, .092), (0, -.015, .88, .078)], C, .05), spl("middle", [(0, -.045, .20, .150), (0, -.060, .48, .110), (0, -.070, .82, .078)], C, .05), ball("jowl", [.085, -.095, .22], [.17, .32, .36], C, blend=.04, **m_), spl("jaw", [(0, -.150, .30, .080), (0, -.140, .56, .062), (0, -.125, .80, .054)], C, .04), spl("orbit", [(.140, .125, .18, .050), (.158, .140, .28, .050), (.130, .100, .39, .038)], C, .035, **m_), ball("muzzle", [0, -.045, .880], [.205, .185, .190], C, blend=.04))
    ep = ((.150, .080, .31), 58, 6); swell(h, *ep, .078, .38, C); mass = list(h.coat); hF = B.Hide(mass); ec, ey = eye_pair(hF, *ep, .078, .056, .046, -8, "#4a2c1a", W, "#1c1411", (1.15, .80), .010, face=.38); P, N_ = eye_at(hF, *ep)
    pale = [patches("muzzle_band", mass, [ball("band", [0, -.05, .870], [.40, .40, .190], W, rotate=[-12, 0, 0]), ball("chin", [0, -.215, .72], [.26, .17, .42], W)], W, .010, blend=.02)]
    MF = B.Hide(bigger(mass, .010)); pcut = [B.groove("mouth", MF, side(), [(.955, -.095), (.90, -.105), (.82, -.108), (.735, -.090)], [.012, .013, .013, .010], "#4a332a", .018, **m_)]
    nose = [grp("nose", [ball("pad", [0, 0, 0], [.170, .125, .105], N), ball("top", [0, .040, -.030], [.130, .070, .090], N, blend=.02), ball("nostril", [.050, .000, .044], [.034, .046, .030], "#0b0808", mode="sub", rotate=[0, 0, -24], **m_), box("cleft", [0, -.045, .046], [.008, .06, .03], "#0b0808", mode="sub")], at=[0, -.022, .950], rotate=[-8, 0, 0])]
    def ear(n, sg, r_): return grp(n, [spl("shell", [(0, -.05, 0, .060), (0, .10, 0, .112), (0, .28, -.010, .110), (0, .43, -.010, .060), (0, .53, -.004, .020)], C), spl("cup", [(0, .04, .098, .040), (0, .13, .104, .086), (0, .28, .086, .086), (0, .42, .046, .036), (0, .49, .022, .014)], IN, .008, mode="sub")], at=[sg*.170, .185, .060], rotate=r_, blend=.035)
    ears = [ear("ear_l", 1, [-6, 26, -58]), ear("ear_r", -1, [-14, -10, 60])]
    at, ro, ln = (.014, 1.290, .510), (22, 16, -1), .345; H = head_group(at, ro, ln); sk = flat(mass, at, ro, ln); sk[0]["blend"] = .035
    # antlers: each beam sweeps out and back, then forward; the points stand on it, unlike left and right
    def antler(sg, k):
        bm = [(.085, .230, .115, .062), (.120, .360, .050, .058), (.240, .560, -.060, .053), (.440, .800, -.080, .049), (.590, 1.050, .030, .043), (.615, 1.260, .220, .034), (.545, 1.400, .400, .014)]
        ti = [[(.130, .390, .035, .046), (.155, .500, .190, .038), (.150, .650, .300, .013)], [(.330, .680, -.075, .046), (.330, .860, .080, .038), (.300, 1.050, .190+.02*k, .014)], [(.530, .940, -.030, .043), (.640, 1.140, -.070, .035), (.680, 1.330+.03*k, -.030, .013)], [(.610, 1.170, .130, .036), (.720, 1.320, .200, .028), (.760, 1.450-.04*k, .310, .012)]]
        f = lambda p: [(sg*x, y, z, r_) for x, y, z, r_ in p]
        return [spl("beam", f(bm), AT), *[spl(f"tine{i}", f(p), AT, .022) for i, p in enumerate(ti)], ball("burr", [sg*.090, .250, .105], [.170, .070, .170], AD, blend=.012, rotate=[-18, 0, -sg*18])]
    ant = [grp("antler_l", antler(1, 0)), grp("antler_r", antler(-1, 1))]
    tail = [spl("tail", [(0, .925, -.500, .034), (0, .895, -.560, .036), (0, .815, -.590, .034), (.002, .740, -.590, .014)], C, .02)]; bodyF = [*body, *neck, *legs]; F = B.Hide([*bodyF, *sk]); fd = []
    for sg in (1, -1):
        v = side(sg); fd += relief(F, v, [([(.200, .930), (.240, .850), (.290, .770), (.320, .710)], .012, .007), ([(.065, .885), (.060, .780), (.105, .680)], .014, .008), ([(-.140, .895), (-.105, .800), (-.125, .710)], .014, .008), ([(-.365, .890), (-.360, .770), (-.345, .650)], .012, .007)], C, f"fold{sg}_")
    low = [x for x in legs if x["name"][3:] in ("triceps", "point", "ham", "thigh")]
    white = [patches("under", [*body, *[x for x in legs if x["name"][3:] == "triceps"]], [spl("b", [(0, .565, .28, .085), (0, .545, .08, .088), (0, .580, -.14, .082), (0, .660, -.30, .062)], W)], W, .005, blend=.02), patches("throat", neck, [ball("t", [.012, 1.150, .600], [.150, .215, .140], W)], W, .006, blend=.01),
             patches("rump", [*body, *low], [ball("r", [.052, .820, -.590], [.150, .250, .185], W, **m_), ball("d", [0, .700, -.560], [.150, .190, .200], W)], W, .006, blend=.02), spl("flag", [(0, .880, -.590, .022), (0, .800, -.612, .030), (.002, .725, -.606, .0115)], W)]
    Ls = [("Venison", inflate(body, -.026, "#a8443c"), .6), ("Fur_tan", [grp("coat", [*bodyF, *sk, *tail, H("Head", [*ec, *ears], blend=.006), *fd, H("Mouth", solid(pcut), mode="sub")])], .85), ("Fur_white_rump", [grp("white", white), *eye_rings([*neck, *sk], P, at, ro, ln, (.230, .205, .265), (.125, .110, .145), 12, W, .0035), H("Face", [grp("pale", [*pale, *pcut])])], .85), ("Antler", [H("Antlers", ant)], .55), ("Skin_nose", [H("Nose", nose)], .4), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [H("Eyes", ey)], .10)]
    out_("deer", "c02", "Slender stag standing alert in an easy stride, long neck up, head a little turned, ears spread. Mass: narrow deep chest, tucked belly, straight back, thin legs on true joints (shoulder blade, elbow, knee, stifle, hock, fetlock) with cloven hooves and dewclaws; fine wedge of a head with large leaf-shaped ears. Cut: ears, lids, nostrils, mouth, hoof clefts, soft folds. Added: antlers with burr, a beam that sweeps back and then forward and four points each, a little unlike; white throat, belly, rump, eye rings and muzzle band proud of the coat, short tail with a white underside. Mirror: head.",
         "deer", ["stag", "reindeer", "fawn", "red deer", "buck"], ["forest"], Ls, {"Venison": "venison", "Fur_tan": FUR(), "Fur_white_rump": FUR(), "Antler": "antler", "Skin_nose": "skin", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})
    head_spot(AN+"deer", "c02", V(at)+rot(ro)@(V(0, .20, .20)*ln), .40*ln, 1, facing(ro))


FUN = {k: v for k, v in list(globals().items()) if k in ("lion", "leopard", "elephant", "dinosaur", "zebra", "donkey", "deer")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
