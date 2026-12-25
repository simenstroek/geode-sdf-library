"""REDO 13: chicken, horse, rabbit, bird, ring, rag doll, necktie.
Usage: python tools/designs/redo13.py [name ...]   (writes the candidate; no name: all)
Birds: `plume` lays flat round-ended feathers on a surface like roof tiles (root sunk, tip lifted), `leg_bird` a scaled shank with jointed toes and claws."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Coat, Tube, lens, skirt
from he01 import rot, euler, R
import beasts as B
from he16 import fine
from he04 import inflate
from animal_kit import patches, patch
from redo07 import animal_out, flat, flip, beast_eye, soft
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade


# ================================================================ feathers and bird legs
def plate(n, p, d, nn, w, l, t, c, bevel=.92, **k):
    """A flat feather from root p along d, its face towards nn: a thin board with round ends."""
    d = unit(d); nn = V(nn); y = unit(nn-d*(nn@d)); M = np.column_stack([np.cross(y, d), y, d])
    return box(n, R(V(p)+d*l*.5), [round(w, 4), round(t, 4), round(l, 4)], c, bevel=bevel, round=k.pop("round", .5), rotate=euler(M), **k)
def plume(n, F, rays, flow, w, l, t, c, tilt=9, sink=.6, **k):
    """Feathers on the skin of F, one per ray. flow: a world direction or one per ray; w, l, c: a value or one per feather; root `sink` t below the skin, tip lifted by `tilt` degrees."""
    m = len(rays); P, N = F.hits(rays); ev = lambda q: q if isinstance(q, list) else [q]*m; fl = flow if isinstance(flow, list) else [flow]*m; a = math.radians(tilt); out = []
    for i, (p, q, f, wi, li, ci) in enumerate(zip(P, N, fl, ev(w), ev(l), ev(c))):
        f = V(f); f = unit(f-q*(f@q)); d = f*math.cos(a)+q*math.sin(a); nn = q*math.cos(a)-f*math.sin(a)
        out.append(plate(f"{n}{i}", p-q*t*sink-f*li*.10, d, nn, wi, li, t, ci, **k))
    return out
def leg_bird(n, hock, ankle, r, toes, c, claw, rings=8, back=.55, tr=.8, curl=0, hind=.75):
    """Shank with overlapping scales from hock to ankle, a round hock, three toes in front and one behind, each with two joints and a claw. toes: (length, angle) x 3; heights are for a floor at y 0."""
    a, b = V(hock), V(ankle); l = np.linalg.norm(b-a); pr = []
    for i in range(rings): y = -l/2+l*i/rings; f = 1+.16*abs(2*i/rings-1)**2; pr += [[r*.96*f, y+.0004], [r*1.06*f, y+l/rings*.80]]
    M = basis(a-b, (0, 0, 1)); k = [put(n+"_shank", M, (a+b)/2, [lathe("scales", [0, 0, 0], pr, c)]), ball(n+"_hock", R(a), [r*2.7, r*3.2, r*2.9], c, blend=r*.4), ball(n+"_foot", R([b[0], r*1.0, b[2]]), [r*3.0, r*2.1, r*3.0], c, blend=r*.5)]; h = []
    o = V(b[0], 0, b[2]); q = r*tr
    for i, (ln, an) in enumerate([*toes, (toes[1][0]*back, 180)]):
        d = V(math.sin(math.radians(an)), 0, math.cos(math.radians(an))); hz = hind if i == 3 else 1; P = lambda s, y: R([*(o+d*ln*s+V(0, y, 0))])
        k.append(spl(f"{n}_toe{i}", [(*P(.05, r*1.0), q*hz), (*P(.30, q*1.35+curl), q*.88*hz), (*P(.62, q*.95), q*.80*hz), (*P(.90, q*.78), q*.74*hz)], c, r*.35))
        k += [ball(f"{n}_joint{i}{j}", P(s, q*y), [q*g*hz]*3, c, blend=q*.30) for j, (s, y, g) in enumerate(((.34, 1.25, 2.05), (.64, .98, 1.95), (.90, .84, 1.80)))]
        h.append(spl(f"{n}_claw{i}", [(*P(.92, q*.95), q*.55*hz), (*P(1.05, q*1.05), q*.46*hz), (*P(1.20, q*.45), q*.16)], claw, 0))
    return k, h


def chicken():
    """Drawn four times life size: 1.7 high."""
    C, G, W1, W2, TL, RD, LG = "#a9642f", "#c98440", "#8f4f26", "#653819", "#4a2a18", "#c5281f", "#dfa632"
    core = [ball("body", [0, .82, -.06], [.86, .80, 1.12], C, rotate=[-12, 0, 0]), ball("breast", [0, .82, .24], [.74, .74, .66], C, blend=.12)]
    neck = [spl("neck", [(0, .96, .22, .285), (.004, 1.18, .34, .205), (.012, 1.37, .395, .148), (.02, 1.47, .41, .135)], C, .12)]
    rear = [spl("saddle", [(0, 1.00, -.20, .26), (0, 1.09, -.47, .185), (0, 1.17, -.62, .110)], C, .12), ball("fluff", [0, .72, -.46], [.60, .54, .52], C, blend=.12), ball("vent", [0, .92, -.60], [.34, .40, .34], C, blend=.10)]
    thighs = [spl(f"thigh{q}", [(sg*.20, .66, .02+dz*.4, .205), (sg*.185, .47, .00+dz*.6, .130), (sg*.175, .375, -.035+dz, .070)], C, .06) for q, sg, dz in (("L", 1, .045), ("R", -1, -.045))]
    at, ro = (.022, 1.530, .435), (4, 13, 0)
    skull = [ball("skull", [0, 0, 0], [.255, .285, .320], C), ball("cheek", [0, -.055, .035], [.235, .200, .240], C, blend=.05)]
    body = [*core, *neck, *rear, *thighs]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .07; F = B.Hide([*body, *sk])
    # wings: a folded limb on the flank, then its feathers
    wing = [ball("wing", [.375, .895, -.09], [.20, .43, .80], C, rotate=[9, -4, 7], blend=.03, **m_)]; Fw = B.Hide([*body, *wing]); fw = []; s1 = side(1)
    fl = lambda up: V(.02, up, -1)
    fw += plume("flight", Fw, [s1(-.24, y) for y in (.735, .800, .865, .930)], [fl(.16), fl(.13), fl(.10), fl(.06)], [.125, .125, .125, .12], [.60, .575, .535, .48], .034, [W2, shade(W2, .88), W2, shade(W2, .88)], 1.5, .1)
    fw += plume("tertial", Fw, [s1(-.24, y) for y in (.985, 1.040)], fl(.02), .125, [.42, .36], .034, [W1, W2], 3, .15)
    fw += plume("greater", Fw, [s1(-.055, y) for y in (.715, .800, .885, .970, 1.050)], [fl(.20), fl(.14), fl(.10), fl(.04), fl(0)], .125, [.27, .28, .28, .28, .25], .032, [W1, shade(W1, 1.10)]*3, 7, .5)
    fw += plume("median", Fw, [s1(.105, y) for y in (.745, .835, .925, 1.015)], fl(.10), .125, .215, .032, [shade(W1, 1.14), shade(W1, 1.02)]*2, 9, .55)
    fw += plume("lesser", Fw, [s1(.225, y) for y in (.785, .880, .970)], fl(.05), .125, .185, .032, [shade(C, .98), shade(C, 1.08), shade(C, .98)], 9, .6)
    fw = [{**x, **m_} for x in fw]
    # tail: two leaves of feathers that meet in a ridge, short and upright
    tl = []
    for i, (el, ln, x, y, z) in enumerate(((76, .50, .024, 1.10, -.50), (64, .56, .040, 1.09, -.55), (52, .57, .056, 1.06, -.58), (40, .53, .072, 1.02, -.60), (27, .46, .088, .97, -.61))):
        e = math.radians(el); yaw = math.radians(7+5*i); d = V(math.sin(yaw)*math.cos(e), math.sin(e), -math.cos(e)*math.cos(yaw)); tl.append(plate(f"tail{i}", (x, y, z), d, (1, .10+.05*i, -.12), .165, ln, .036, (TL, shade(TL, 1.22))[i % 2], **m_))
    tl += [plate(f"tail_cover{i}", p, d, nn, .15, l, .036, c, **m_) for i, (p, d, nn, l, c) in enumerate((((.085, 1.10, -.44), (.12, .80, -.62), (1, .15, .1), .34, W2), ((.125, 1.03, -.50), (.20, .45, -.88), (1, .2, .1), .32, W2), ((.050, 1.17, -.38), (.05, .92, -.42), (1, .4, .2), .28, W1)))]
    # hackle: rows of slender feathers down the neck, longest on the shoulders
    nw = wrap([(0, .90, .16), (.004, 1.18, .34), (.012, 1.37, .395), (.022, 1.50, .42)], up=(0, 0, 1)); hk = []
    for j, (t, m, ln, w) in enumerate(((.40, 15, .27, .105), (.56, 14, .26, .094), (.72, 12, .23, .082), (.86, 10, .19, .072))):
        An = [360*(i+.5*(j % 2))/m for i in range(m)]; hk += plume(f"hackle{j}_", F, [nw(t, a) for a in An], (0, -1, .02), w, [ln*(1, .90, 1.06)[i % 3] for i in range(m)], .024, [(G, shade(G, .88), shade(G, 1.08))[(i+j) % 3] for i in range(m)], (1.5, 3, 5, 6)[j], .50, bevel=1)
    # breast, flank and saddle: broad round feathers in staggered rows
    bw = wrap([(0, .82, -.62), (0, .82, -.1), (0, .82, .56)], up=(0, 1, 0)); pl = []
    for j, (y, xs) in enumerate(((.87, (-.24, -.08, .08, .24)), (.745, (-.30, -.15, 0, .15, .30)), (.63, (-.21, -.07, .07, .21)))):
        pl += plume(f"breast{j}_", F, [front(x, y) for x in xs], [(x*.7, -1, -.1) for x in xs], .165, .205, .024, [(shade(C, 1.05), shade(C, .95))[(i+j) % 2] for i in range(len(xs))], 9, .6)
    for sg in (1, -1):
        v = side(sg); pl += plume(f"flank{sg}_", F, [v(z, y) for z, y in ((.30, .70), (.14, .625), (-.02, .600), (-.18, .600), (-.34, .635), (-.48, .720), (-.10, .72), (-.28, .75))], (0, -.55, -.8), .165, .22, .030, [shade(C, 1.05), shade(C, .92)]*4, 9, .6)
        pl += plume(f"leg{sg}_", F, [v(z+.045*sg, y) for z, y in ((.08, .52), (-.06, .52), (.01, .44))], (0, -1, -.15), .13, .16, .026, [shade(C, .94), shade(C, 1.04), shade(C, .98)], 8, .6)
    for j, (y, xs, ln) in enumerate(((.98, (-.10, .10), .24), (.86, (-.17, 0, .17), .24), (.74, (-.22, -.075, .075, .22), .22), (.62, (-.15, 0, .15), .19))):
        pl += plume(f"fluff{j}_", F, [back(x, y) for x in xs], [(x*.8, -1, -.25) for x in xs], .175, ln, .024, [(shade(C, 1.05), shade(C, .92))[(i+j) % 2] for i in range(len(xs))], 7, .6)
    pl += plume("saddle", F, [over(x, z) for x, z in ((0, -.10), (-.11, -.18), (.11, -.18), (0, -.28), (-.10, -.36), (.10, -.36), (0, -.45))], (0, .1, -1), .135, .25, .024, [G, shade(C, 1.05), shade(C, 1.05), shade(G, .9), C, C, W1], 8, .6)
    pl += plume("shoulder", F, [over(sg*x, z) for x, z in ((.20, -.02), (.29, .06), (.22, -.20), (.21, -.36)) for sg in (1, -1)], [(sg*k, 0, -1) for k in (.35, .5, .15, 0) for sg in (1, -1)], .15, .24, .024, [G, G, C, C, shade(C, 1.06), shade(C, 1.06), C, C], 6, .6)
    # head
    hF = B.Hide(skull); ec, ey = beast_eye(hF, (.10, .030, .055), 74, 4, .046, .037, .035, 0, "#e08a26", RD, "#5a1712", (.62, .62), .004); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    face = [ball("face", [.088, .004, .060], [.070, .165, .185], RD, **m_), *ec, ball("lobe", [.112, -.075, -.012], [.050, .095, .070], "#d9574a", blend=.008, **m_),
            B.muscle("wattle", (.042, -.085, .165), (.050, -.190, .150), .040, .100, RD, .02, **m_), ball("gape", [0, -.045, .140], [.130, .110, .120], RD, blend=.03)]
    comb = [B.muscle("comb_base", (0, .085, .165), (0, .165, -.085), .058, .100, RD, 0, long=1.2)]
    comb += [spl(f"point{i}", [(0, y, z, .030), (0, y+h*.55, z+dz*.5, .025), (0, y+h, z+dz, .014)], RD, .022) for i, (y, z, h, dz) in enumerate(((.105, .150, .055, .016), (.130, .095, .080, .010), (.142, .035, .092, -.004), (.142, -.025, .078, -.020), (.128, -.080, .050, -.034)))]
    beak = [spl("upper", [(0, .000, .125, .060), (0, .000, .190, .044), (0, -.018, .245, .026), (0, -.048, .272, .010)], LG), spl("lower", [(0, -.046, .125, .040), (0, -.052, .180, .030), (0, -.052, .228, .013)], shade(LG, .88), .004), ball("nostril", [.036, .016, .188], [.018, .014, .030], "#6b4513", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .045), ("R", -1, -.045)):
        a, b = leg_bird("leg"+q, (sg*.175, .375, -.035+dz), (sg*.170, .075, .030+dz), .036, [(.25, sg*48), (.30, sg*4), (.25, sg*-38)], LG, "#b98a4a"); legs += a; claws += b
    animal_out("everyday/props/animals/chicken", "c02", "Brown hen standing, her head a little turned. Drawn at four times life size inside a shrunk group. Mass: round body with a deep breast, neck and saddle blended into it, fluffy thighs, folded wings. Added: feathers as thin round-ended boards laid like roof tiles: golden hackle in four rows, breast and flanks, three rows of wing coverts over long dark flight feathers, a short upright tail of two leaves; small red comb with five points, face, wattles; scaled yellow shanks, toes with joints and claws. Cut: lids, nostrils. Mirror: wings, tail, head.",
               "chicken", ["hen", "farm chicken"], ["farm"], [("Poultry", inflate(core, -.060, "#e2a894"), .6), ("Feather", [*body, *sk, *wing, *fw, *tl, *hk, *pl], .85), ("Skin", [H("Face", [*face, grp("comb", comb)])], .55), ("Horn", [*legs, *claws, H("Beak", beak)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": {"material": "feather", "hollow": True}, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian"}, .25)


def bird():
    """Drawn ten times life size: a robin 1.35 high, bill to tail 1.75."""
    C, C2, W1, W2, O, WH, GY, LG = "#8a7150", "#7a6244", "#6e573b", "#4f3e2b", "#e0682a", "#e9e2d2", "#a9a596", "#8a5a42"
    core = [ball("body", [0, .70, .00], [.72, .74, .98], C, rotate=[-32, 0, 0]), ball("breast", [0, .74, .16], [.68, .68, .56], C, blend=.10)]
    rest = [spl("nape", [(0, .84, .06, .30), (0, 1.02, .16, .255)], C, .10), spl("rump", [(0, .66, -.24, .25), (0, .55, -.46, .155), (0, .50, -.60, .085)], C, .10), ball("belly", [0, .50, .04], [.52, .40, .60], C, blend=.10)]
    th = [spl(f"thigh{q}", [(sg*.135, .47, -.02, .115), (sg*.135, .345, -.055, .062), (sg*.135, .295, -.070, .040)], C, .05) for q, sg in (("L", 1), ("R", -1))]
    at, ro = (.0, 1.105, .215), (0, 16, 0)
    skull = [ball("skull", [0, 0, 0], [.480, .455, .500], C), ball("cheek", [0, -.055, .070], [.430, .330, .390], C, blend=.06), ball("brow", [0, .030, .150], [.290, .240, .250], C, blend=.05)]
    sk = flat(skull, at, ro, 1); sk[0]["blend"] = .08; coat = [*core, *rest, *th, *sk]; F = B.Hide(coat)
    breast = [ball("bib", [0, .815, .42], [.80, .62, .62], O, rotate=[-12, 0, 0]), *flat([ball("mask", [.075, -.055, .230], [.300, .330, .330], O, blend=.05, **m_), ball("chin", [0, -.16, .20], [.46, .26, .30], O, blend=.05)], at, ro, 1)]
    orange = patches("red_breast", [*core, *rest[:1], *sk], breast, O, .016, blend=.06)
    white = patches("belly_patch", [*core, *rest[1:], *th], [ball("a", [0, .44, .14], [.74, .56, .74], WH, rotate=[-25, 0, 0]), ball("b", [0, .40, -.30], [.40, .34, .60], WH)], WH, .009, blend=.10)
    bluish = patches("side_grey", [*core, *rest[:1]], [ball("s", [.30, .78, .225], [.24, .50, .22], GY, rotate=[-20, 0, 0]), ball("s2", [-.30, .78, .225], [.24, .50, .22], GY, rotate=[-20, 0, 0])], GY, .010, blend=0)
    FO = B.Hide(inflate([*core, rest[0], *sk], .016, O)); FW = B.Hide(inflate([*core, *rest[1:]], .009, WH))
    tuf = soft("bib", FO, front, [(x, y, x*.10, -.17) for y, xs in ((.80, (-.14, .16)), (.70, (-.22, -.02, .20)), (.615, (-.185, -.06, .07, .19))) for x in xs], .072, O, .12, .8)
    wt = soft("vest", FW, front, [(x, y, x*.05, -.10) for y, xs in ((.45, (-.19, -.03, .15)),) for x in xs], .060, WH, .15, .8)
    # wings, folded over the back, tips crossing the rump
    wing = [ball("wing", [.290, .745, -.115], [.18, .40, .74], C2, rotate=[-27, -9, 12], blend=.02, **m_)]; Fw = B.Hide([*coat, *wing]); s1 = side(1); dn = lambda k: V(-.16, -k, -1); fw = [B.lay("bend", Fw, s1, [(.075, .965), (.135, .880), (.155, .770), (.135, .670), (.080, .590)], [.055, .078, .084, .076, .055], [-.022, -.026, -.026, -.026, -.026], C, .02)]
    fw += plume("primary", Fw, [s1(-.20, y) for y in (.555, .600, .645)], [dn(.30), dn(.36), dn(.42)], .090, [.56, .545, .52], .026, [W2, shade(W2, .85), W2], -2, .05)
    fw += plume("secondary", Fw, [s1(-.17, y) for y in (.690, .745, .800)], [dn(.46), dn(.52), dn(.58)], .100, [.42, .37, .32], .026, [shade(W1, .92), W1, shade(W1, .92)], 2.5, .1)
    fw += plume("greater", Fw, [s1(z, y) for z, y in ((.035, .580), (.020, .655), (.000, .730), (-.020, .805), (-.05, .875))], dn(.42), .100, .235, .026, [W1, shade(C, .93)]*3, 7, .5)
    bars = plume("bar", Fw, [s1(z, y) for z, y in ((.035, .580), (.020, .655), (.000, .730), (-.020, .805))], dn(.42), .060, .252, .018, "#c9a873", 7, .1)
    fw += plume("median", Fw, [s1(z, y) for z, y in ((.145, .660), (.125, .750), (.100, .840), (.060, .915))], dn(.42), .105, .185, .026, [C, shade(C, 1.10)]*2, 8, .55)
    fw += plume("scapular", Fw, [s1(z, y) for z, y in ((.17, .86), (.10, .945))], dn(.5), .12, .19, .026, [shade(C, 1.06), shade(C, .96)], 8, .6)
    fw = [{**x, **m_} for x in fw+bars]
    mant = soft("mantle", F, back, [(x, y, x*.1, -.20) for y, xs in ((.98, (-.12, .10)), (.88, (-.21, -.01, .20)), (.77, (-.12, .11))) for x in xs], .075, C, .22, .7)
    tl = [plate(f"tail{i}", (x, .545+y, -.50), (sx, -.27, -1), (nx, 1, -.27), .115, ln, .028, c, **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln, c) in enumerate(((0, .020, 0, 0, .52, W1), (.030, .004, .045, .10, .54, W2), (.055, -.014, .095, .22, .55, shade(W2, 1.2)), (.080, -.036, .15, .34, .53, W2)))]
    tl += [plate("cover", (0, .60, -.40), (0, -.30, -1), (0, 1, -.3), .16, .30, .030, C2), plate("cover_side", (.055, .57, -.41), (.05, -.30, -1), (.4, 1, -.3), .13, .28, .030, shade(C2, .92), **m_)]
    # head
    hF = B.Hide(inflate(skull, .016, C)); ec, ey = beast_eye(hF, (.17, .045, .120), 58, 6, .060, .055, .053, 0, "#241710", O, "#3a1d12", (.88, .88), -.018, face=.15); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    bill = [spl("upper", [(0, -.012, .225, .062), (0, -.014, .295, .043), (0, -.022, .375, .024), (0, -.038, .440, .010)], "#3b332d"), spl("lower", [(0, -.052, .225, .044), (0, -.054, .300, .030), (0, -.052, .400, .010)], "#4d423a", .004), ball("nostril", [.034, .008, .290], [.014, .014, .032], "#15100d", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz in (("L", 1, .040), ("R", -1, -.030)):
        a, b = leg_bird("leg"+q, (sg*.135, .295, -.070), (sg*.145, .055, .010+dz), .0265, [(.185, sg*36), (.225, sg*4), (.185, sg*-26)], LG, "#4a3328", 7, .80, .86, .014, .95); legs += a; claws += b
    lids = [x for x in ec]
    animal_out("everyday/props/animals/bird", "c03", "Small songbird with a red breast standing alert, its head a little turned. Drawn at ten times life size inside a shrunk group. Mass: plump body leaning back, large round head without a neck, folded wings. Added: red face and breast, white belly and grey sides as proud patches of the body's own surface; feathers as thin round-ended boards laid like roof tiles (mantle, coverts with pale tips, long dark flight feathers), a tail of seven feathers, pointed bill, thin scaled legs whose toes grip. Cut: lids, nostrils. Mirror: wings, tail, head.",
               "bird", ["birdie", "robin", "sparrow", "songbird"], ["garden", "forest"], [("Meat", inflate(core, -.050, "#a8443c"), .6), ("Feather_brown", [*coat, *wing, *fw, *mant, *tl], .85), ("Feather_red_breast", [orange, *tuf, H("Lids", lids)], .85), ("Feather_white", [white, bluish, *wt], .85), ("Horn", [*legs, *claws, H("Bill", bill)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Feather_brown": {"material": "feather", "hollow": True}, "Feather_red_breast": {"material": "feather", "hollow": True}, "Feather_white": {"material": "feather", "hollow": True}, "Horn": "horn", "Eyes": "obsidian"}, .1)


# ================================================================ horse
def horse():
    C, H, H2, HF, M, K, WH = "#8d4a26", "#2b221d", "#3d3129", "#5a4c3f", "#35261f", "#6f3a1e", "#efe6d6"
    from he22 import leg, hleg, gather
    body = B.trunk([(1.08, .55, .20), (1.11, .30, .27), (1.09, .0, .300), (1.115, -.28, .290), (1.185, -.52, .25), (1.165, -.68, .16)], [(1.445, .37, .080), (1.415, .18, .080), (1.372, -.08, .10), (1.378, -.40, .112), (1.34, -.68, .080)], C, [(.89, .42, .11), (.86, .10, .13), (.905, -.22, .13)])
    neck = [spl("neck", [(0, 1.22, .42, .205), (.01, 1.45, .64, .158), (.035, 1.70, .80, .118), (.055, 1.86, .87, .092)], C, .06), spl("crest", [(0, 1.46, .36, .078), (.01, 1.70, .56, .075), (.035, 1.90, .745, .072), (.055, 1.97, .87, .070)], C, .06),
            spl("throat", [(0, 1.02, .58, .155), (.01, 1.26, .73, .118), (.035, 1.53, .84, .088), (.055, 1.69, .90, .080)], C, .06), ball("breast", [.098, 1.02, .650], [.22, .29, .20], C, blend=.03, **m_)]
    hf = dict(r=.070, h=.085, horn=HF); hh = dict(r=.066, h=.080, horn=HF)
    fl, fr = (B.foreleg("f"+q, leg((sg*.11, 1.40, .36), (sg*.168, 1.05, .59), (sg*.168, .87, .40), (sg*.145, .50, .445+dz), (sg*.14, .185, .455+dz*1.2), (sg*.14, 0, .535+dz*1.2)), .080, C, C, hf) for q, sg, dz in (("l", 1, .015), ("r", -1, -.055)))
    hl = B.hindleg("hl", hleg((.14, 1.33, -.42), (.115, 1.17, -.70), (.190, .90, -.29), (.158, .545, -.560), (.150, .205, -.465), (.148, .046, -.385)), .090, C, C, {**hh, "pitch": 38})
    hr = B.hindleg("hr", hleg((-.14, 1.35, -.42), (-.115, 1.19, -.70), (-.180, .92, -.36), (-.145, .565, -.725), (-.14, .185, -.700), (-.14, 0, -.615)), .090, C, C, hh)
    legs, horn = gather(fl, fr, hl, hr); hind = [ball(f"croup{sg}", [sg*.125, 1.255, -.47], [.27, .36, .42], C, blend=.06) for sg in (1, -1)]
    # head: long wedge, jowl, cheek bone, soft dark muzzle
    h = B.Head(C)
    h.mass(spl("topline", [(0, .08, -.02, .115), (0, .100, .20, .125), (0, .055, .50, .088), (0, .015, .80, .070), (0, -.02, .93, .062)], C), spl("middle", [(0, -.05, .10, .13), (0, -.05, .35, .115), (0, -.055, .62, .078), (0, -.06, .88, .076)], C, .05),
           ball("jowl", [.074, -.095, .150], [.135, .36, .37], C, blend=.035, **m_), spl("jawbone", [(.070, -.215, .20, .045), (.050, -.165, .42, .042), (.032, -.130, .68, .036), (.018, -.125, .84, .036)], C, .03, **m_),
           spl("orbit", [(.105, .130, .16, .042), (.120, .145, .25, .044), (.100, .108, .35, .036)], C, .03, **m_), spl("cheekbone", [(.122, .020, .24, .036), (.100, .000, .42, .026), (.070, -.012, .60, .018)], C, .025, **m_),
           ball("muzzle", [0, -.050, .900], [.200, .190, .200], C, blend=.05), ball("chin", [0, -.140, .865], [.110, .080, .130], C, blend=.02), ball("lip", [0, -.085, .955], [.155, .095, .110], C, blend=.03), ball("nose_wing", [.066, -.012, .945], [.075, .110, .105], C, blend=.03, rotate=[0, 0, 25], **m_))
    mass = list(h.coat); ec, ey = beast_eye(h.F, (.13, .088, .26), 66, 8, .060, .042, .035, -13, "#3a2114", C, "#1a120e", (1.25, .82), .010); h.coat += ec
    h.coat += [patches("muzzle_dark", mass, [ball("d", [0, -.10, 1.00], [.50, .50, .46], M, rotate=[-24, 0, 0])], M, .009), patches("blaze", mass[:1], [spl("b", [(0, .30, .13, .050), (0, .24, .25, .070), (0, .17, .42, .040), (0, .12, .62, .034), (0, .08, .76, .020)], WH)], WH, .010)]
    h.nostril((.074, -.008, .960), 50, (.038, .066), -28, rim=M); h.line("mouth", [(1.0, -.100), (.94, -.106), (.86, -.104), (.77, -.088)], .0165, "#140d0a", deep=.016)
    h.coat += [grp("ear", [spl("shell", [(0, -.03, 0, .040), (0, .07, 0, .060), (0, .17, -.010, .046), (0, .27, -.004, .010)], C), spl("cup", [(0, .035, .056, .026), (0, .09, .054, .046), (0, .17, .036, .032), (0, .245, .020, .008)], "#3f2a20", .006, mode="sub")], at=[.078, .190, -.005], rotate=ra, blend=.03) for ra in ([-4, 30, -12],)]
    h.coat += [{**flip(h.coat[-1]), "rotate": [-10, -12, 12]}]
    # the cheek bone's edge and a vein: soft
    h.coat += [B.groove("cheek_edge", h.F, side(), [(.33, -.030), (.46, -.052), (.60, -.060)], [.010, .014, .009], K, .009, blend=.014, **m_), B.groove("jowl_edge", h.F, side(), [(.17, -.265), (.30, -.215), (.345, -.120), (.325, -.030)], [.010, .014, .014, .008], K, .008, blend=.014, **m_)]
    at, ro, ln = (.060, 1.900, .885), (43, 18, -2), .62; hd = h.place(at, ro, ln)
    coat = [*body, *hind, *neck, *legs]; F = B.Hide(coat+hd["coat"]); s1, s2 = side(1), side(-1); lay_ = []
    # soft relief: the edges of the big muscles, a hint of ribs
    for n, v, d in (("l", s1, .06), ("r", s2, 0)):
        g = lambda nm, pts, w, dp: B.groove(n+nm, F, v, pts, [w*.7, *[w]*(len(pts)-2), w*.6], C, dp, blend=w*1.3)
        lay_ += [g("_shoulder", [(.33, 1.36), (.47, 1.24), (.59, 1.10), (.60, .99)], .020, .015), g("_blade", [(.17, 1.28), (.15, 1.14), (.20, .98), (.31, .88)], .026, .017), g("_flank", [(-.20, 1.23), (-.155, 1.08), (-.19, .93)], .022, .014),
                 g("_ham", [(-.585, 1.28), (-.565, 1.10), (-.52, .93), (-.53+d, .79)], .019, .016), g("_thigh", [(-.33, 1.30), (-.30, 1.16), (-.25, 1.03)], .020, .011), g("_neck", [(.40, 1.40), (.55, 1.50), (.68, 1.62), (.76, 1.72)], .018, .011)]
        lay_ += [B.groove(f"{n}_rib{i}", F, v, [(z+.01, 1.24), (z-.020, 1.12), (z-.030, 1.00), (z-.015, .90)], [.020, .026, .026, .018], C, .010, blend=.034) for i, z in enumerate((.065, -.03, -.125))]
    # black stockings: the leg's own surface a little proud, higher in front
    low = lambda q: [x for x in legs if x["name"][:2] == q and not any(k in x["name"] for k in ("blade", "triceps", "point", "thigh", "ham"))]
    socks = [patches("stocking_"+q, low(q), [box("s", [sx*.14, y-.5, z], [.30, 1.0, .52], H, rotate=[t, 0, 0])], H, .007, blend=0) for q, sx, y, z, t in (("fl", 1, .590, .45, 18), ("fr", -1, .590, .38, 18), ("hl", 1, .625, -.50, -20), ("hr", -1, .650, -.66, -20))]
    # mane, forelock, tail
    nk = wrap([(0, 1.36, .32), (.01, 1.58, .58), (.035, 1.80, .77), (.055, 1.93, .88)]); hair = [B.lay("mane_root", F, nk, [(t, -3) for t in (.02, .25, .5, .75, 1)], [.026, .040, .042, .040, .034], .012, H)]
    for i in range(13):
        t = .02+.080*i; w = (.040, .035, .043)[i % 3]; e = 100+17*math.sin(i*2.1); hair.append(B.lock(f"mane{i}", F, nk, [(t, 0), (t-.012, 32), (t-.045, 68), (t-.085-.022*(i % 2), e)], [w*.8, w, w*.85, w*.26], (H, H2)[i % 2], .30, .004, .004))
    HB = lambda p: h.world(p, at, ro, ln)
    for i, (x0, x1, l) in enumerate(((-.030, -.055, .30), (.030, .060, .33), (.0, .005, .40))): hair.append(spl(f"forelock{i}", [(*HB((x0*.6, .205, -.06)), .026), (*HB((x0, .250, .06)), .030), (*HB((x1, .232, .06+l*.55)), .023), (*HB((x1*1.2, .185, .06+l)), .008)], (H, H2, H)[i], .003))
    T_ = [spl("dock", [(0, 1.36, -.72, .055), (0, 1.35, -.82, .052), (0, 1.22, -.90, .052)], H)]
    for i, (x, z, l, q) in enumerate(((0, .02, .36, .062), (.048, .0, .44, .050), (-.048, .0, .40, .050), (.032, -.045, .52, .046), (-.032, -.050, .60, .046), (0, .055, .50, .044), (.062, .030, .62, .036), (-.058, .034, .66, .036))):
        T_.append(spl(f"tail{i}", [(x*.4, 1.35, -.81+z*.4, q*.7), (x, 1.12, -.925+z, q), (x*1.5, .82, -.945+z*1.4, q*1.05), (x*1.25+.02, l+.14, -.92+z, q*.75), (x*.9+.04, l, -.89+z, q*.20)], (H, H2)[i % 2], .004))
    Ls = [("Meat", inflate(body, -.045, "#a8443c"), .6), ("Fur_bay", [grp("coat", [*coat, *hd["coat"], *lay_]), *socks], .7), ("Hair_black_mane_tail", [*hair, *T_], .75), ("Horn_hooves", horn, .5), ("Obsidian_eyes", [grp("Eyes", ey, at=R(at), rotate=list(ro), size=ln)], .10)]
    animal_out("everyday/props/animals/horse", "c03", "Bay horse standing at rest, one hind hoof tipped on its toe, the head a little turned. Mass: barrel, arched neck and legs as tapered blended masses on real joints (shoulder blade, elbow, knee, stifle, hock, fetlock), croup and thigh, breast; head a long wedge with jowl, cheek bone, brow and soft muzzle. Cut: lids, ears, nostrils, mouth, shallow soft folds between the big muscles, hooves flat on the ground. Added: black stockings, dark muzzle and a white blaze as proud patches of the body's own surface; mane, forelock and tail as thick locks. No symmetry.",
               "horse", ["pony", "mare", "stallion", "foal", "steed"], ["farm"], Ls, {"Meat": "meat", "Fur_bay": {"material": "fur", "hollow": True}, "Hair_black_mane_tail": "hair", "Horn_hooves": "horn", "Obsidian_eyes": "obsidian"})


# ================================================================ rabbit
def rabbit():
    """Drawn five times life size: 1.7 to the ear tips."""
    C, C2, W, WS, PK = "#8f867b", "#7d746a", "#f3eee4", "#e4ddd0", "#d99c90"
    core = [spl("trunk", [(0, .390, -.46, .285), (0, .530, -.27, .355), (0, .585, -.03, .315), (0, .615, .19, .245)], C), spl("keel", [(0, .33, -.20, .22), (0, .42, .12, .215), (0, .54, .30, .205)], C, .08), spl("spine", [(0, .72, .10, .130), (0, .775, -.14, .150), (0, .715, -.40, .150)], C, .12)]
    neck = [spl("neck", [(0, .66, .20, .225), (.01, .80, .33, .200), (.02, .92, .42, .175)], C, .09)]; legs = []
    for q, sg, dz in (("L", 1, .035), ("R", -1, -.020)):
        legs += [B.muscle("blade"+q, (sg*.105, .74, .10), (sg*.165, .47, .24), .14, .27, C, .06), spl("fore"+q, [(sg*.155, .47, .20, .105), (sg*.145, .30, .285+dz*.5, .080), (sg*.125, .15, .345+dz, .062), (sg*.122, .08, .365+dz, .058)], C, .035), ball("elbow"+q, [sg*.170, .37, .135], [.12, .15, .14], C, blend=.04),
                 B.muscle("haunch"+q, (sg*.200, .54, -.42), (sg*.300, .275, -.11), .260, .50, C, .030, long=1.36), B.muscle("knee"+q, (sg*.285, .32, -.16), (sg*.305, .16, .015), .165, .22, C, .045, long=1.3),
                 spl("hock"+q, [(sg*.265, .105, -.50, .072), (sg*.285, .078, -.33, .064), (sg*.300, .070, -.12, .062), (sg*.306, .064, .03, .060)], C, .025)]
    at, ro = (.030, 1.010, .480), (6, 16, -3)
    skull = [ball("cranium", [0, .035, -.02], [.385, .385, .470], C), ball("cheek", [.090, -.080, .060], [.235, .255, .300], C, blend=.05, **m_), spl("bridge", [(0, .120, .070, .100), (0, .050, .200, .092), (0, -.010, .270, .078)], C, .05), ball("muzzle", [0, -.075, .205], [.255, .220, .240], C, blend=.05), ball("brow", [.112, .100, .075], [.130, .100, .190], C, blend=.04, **m_)]
    sk = flat(skull, at, ro, 1); sk[0]["blend"] = .07; coat = [*core, *neck, *legs, *sk]; F = B.Hide(coat); hF = B.Hide(skull); H = lambda n, k, **w: grp(n, k, at=R(at), rotate=list(ro), **w)
    ec, ey = beast_eye(hF, (.17, .050, .085), 68, 5, .062, .054, .048, -4, "#4a2a18", "#d8cfc2", "#2a1a12", (.72, .78), .006)
    # ears: a long scoop each, turned differently, lined with skin
    shell = [(0, -.05, 0, .052), (0, .10, .0, .078), (0, .30, -.020, .092), (0, .50, -.050, .072), (0, .640, -.080, .022)]; cup = [(0, .06, .070, .030), (0, .16, .078, .056), (0, .32, .066, .074), (0, .48, .022, .052), (0, .600, -.036, .016)]
    gr = lambda pts, g: [(*p[:3], max(.010, p[3]+g)) for p in pts]; E = ((.092, .175, -.095, [-14, 34, -9]), (-.092, .172, -.095, [-22, -10, 12]))
    ears = [grp(f"ear{i}", [spl("shell", shell, C), spl("cup", cup, C, .008, mode="sub")], at=[x, y, z], rotate=a, blend=.03) for i, (x, y, z, a) in enumerate(E)]
    lining = [grp(f"lining{i}", [spl("in", gr(cup, .012), PK), spl("hollow", gr(cup, -.010), PK, mode="sub"), spl("edge", gr(shell, -.007), PK, mode="intersect")], at=[x, y, z], rotate=a) for i, (x, y, z, a) in enumerate(E)]
    # white: muzzle, throat, belly, feet, tail
    pads = [ball("pad", [.052, -.088, .272], [.125, .115, .130], W, **m_), ball("chin", [0, -.155, .205], [.140, .090, .170], W, blend=.02), ball("under", [0, -.070, .290], [.085, .080, .090], W, blend=.015)]; PF = B.Hide(skull+pads)
    pads += [B.groove("split", PF, front, [(0, -.050), (0, -.080), (0, -.112)], [.010, .010, .010], "#8c5a50", .009), B.groove("smile", PF, front, [(0, -.112), (.030, -.130), (.066, -.128), (.095, -.108)], [.010, .010, .010, .010], "#8c5a50", .009, **m_)]
    pads += [ball(f"whisker{i}", R(PF.hits([look((.055, -.085, .27), 28)(x, y)])[0][0]), [.013]*3, "#a89482", mode="sub", **m_) for i, (x, y) in enumerate(((.0, .012), (.030, .018), (.016, -.016), (.044, -.008)))]
    nose = [ball("tip", [0, -.022, .338], [.070, .046, .048], PK), ball("point", [0, -.044, .336], [.032, .040, .038], PK, blend=.012), spl("slit", [(.012, -.034, .366, .010), (.026, -.022, .358, .010), (.034, -.006, .344, .010)], "#8a4e47", mode="sub", **m_)]
    white = [patches("bib", [*core, *neck], [patch("chest", (0, .52, .43), (.30, .74, .34)), patch("throat", (.02, .82, .50), (.27, .32, .30))], W, .011, blend=.05)]
    U = B.Hide([*core, *neck, *legs]); white += soft("tuft", U, front, [(-.070, .775, -.015, -.15), (.085, .77, .015, -.15), (.005, .735, .005, -.16), (-.075, .62, .01, -.15), (.080, .615, -.01, -.15), (.0, .55, .0, -.16)], .050, W, .36, .5)
    for q, sg, dz in (("L", 1, .035), ("R", -1, -.020)):
        a, _ = B.paw_("fore"+q, (sg*.122, 0, .400+dz), dict(w=.135, l=.190, h=.092, toes=4, claw=0, turn=5), W); b, _ = B.paw_("hind"+q, (sg*.312, 0, .080), dict(w=.145, l=.250, h=.092, toes=4, claw=0, turn=7), W); white += a+b
    tail = [ball("puff", [0, .345, -.770], [.220, .230, .210], W), ball("puff2", [.02, .420, -.765], [.165, .160, .160], W, blend=.05)]; TF = B.Hide(tail)
    white += [*tail, *soft("cotton", TF, back, [(-.030, .400, -.062, -.050), (.035, .405, .062, -.045), (.0, .455, .012, .055), (.0, .345, -.018, -.085), (-.035, .345, -.055, -.080), (.045, .340, .050, -.080), (-.040, .450, -.050, .030), (.050, .450, .045, .035)], .052, W, .25, .75)]
    # soft tufts of the coat
    tf = soft("nape", F, back, [(-.075, .985, -.03, -.17), (.075, .965, .03, -.17), (0, .915, 0, -.19)], .070, C, .25, .7)
    for sg in (1, -1):
        v = side(sg); tf += [B.groove(f"thigh{sg}", F, v, [(-.40, .735), (-.22, .690), (-.06, .575), (.035, .42), (.055, .28)], [.016, .026, .030, .028, .014], C, .020, blend=.035)]+soft(f"rump{sg}", F, v, [(-.66, .47, -.07, -.14), (-.66, .33, -.07, -.13)], .060, C, .5, .7)
    hc = [{**x, **m_} for x in soft("ruff", hF, side(), [(-.03, .000, -.12, -.09), (.00, -.095, -.12, -.09)], .048, C, .4)]
    animal_out("everyday/props/animals/rabbit", "c02", "Grey and white rabbit sitting, ears up and turned a little apart, the head a little to one side. Drawn at five times life size inside a shrunk group. Mass: arched trunk on big folded haunches, long hind feet flat on the ground, slender forelegs with elbow; egg-shaped head with full cheeks. Cut: ear scoops, lids, split lip, nose slits. Added: skin lining in the ears, white muzzle, bib, belly, paws and a tufted cotton tail, a few large soft tufts at cheek, nape, flank and rump. Mirror: head; paws and ears differ left and right.",
               "rabbit", ["bunny", "hare", "bunny rabbit"], ["garden", "forest"], [("Meat", inflate(core, -.050, "#a8443c"), .6), ("Fur_grey", [grp("coat", [*coat, H("Head", [*ec, *ears, *hc], blend=.010), *tf])], .85), ("Fur_white", [*white, H("Muzzle", pads)], .85), ("Skin_inner_ears", [H("Lining", lining), H("Nose", nose)], .55), ("Obsidian_eyes", [H("Eyes", ey)], .10)],
               {"Meat": "meat", "Fur_grey": {"material": "fur", "hollow": True}, "Fur_white": {"material": "fur", "hollow": True}, "Skin_inner_ears": "skin", "Obsidian_eyes": "obsidian"}, .2)


# ================================================================ ring (drawn in millimetres, the finger's axis along z)
def half(n, nn, d, c, big=30, **k):
    """Everything beyond the plane nn.p = d, to be cut away."""
    nn = unit(nn); M = basis(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); return box(n, R(nn*(d+big/2)), [big, big, big], c, rotate=euler(M), mode="sub", **k)
def brilliant(R_, tones, girdle=.26, table=.56, crown=34, pav=41):
    """Round brilliant cut, girdle at y 0: 8 kites, 8 stars and 16 halves on the crown, 8 mains and 16 halves below; every facet has its own tone."""
    sn, cs = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a)); g = girdle/2; top = g+(R_-R_*table)*math.tan(math.radians(crown)); k = [cyl("stone", [0, 0, 0], R_, 3*R_, tones[0])]; i = 0
    def ring_(n, m, a0, slope, r, y, up, tn):
        for j in range(m):
            a = a0+360*j/m; nn = V(sn(slope)*sn(a), cs(slope)*up, sn(slope)*cs(a)); k.append(half(f"{n}{j}", nn, sn(slope)*r+cs(slope)*y*up, tn[j % len(tn)]))
    ring_("half_up", 16, 11.25, crown+7, R_*cs(11.25), g, 1, (tones[2], tones[4], tones[1], tones[3])); ring_("kite", 8, 0, crown, R_, g, 1, (tones[3], tones[1], tones[4], tones[2])); ring_("star", 8, 22.5, 21, R_*table*cs(22.5), top, 1, (tones[5], tones[3]))
    ring_("half_low", 16, 11.25, pav+1.8, R_*cs(11.25), -g, -1, (tones[0], tones[2])); ring_("main", 8, 0, pav, R_, -g, -1, (tones[1], tones[0]))
    k.append(half("table", (0, 1, 0), top, tones[5])); return k, top
def ring():
    G, GD = "#e6b347", "#b98528"; cy = 10.75; RB = ("#a30f28", "#b5142f", "#c41a37", "#d02844", "#dd3c56", "#e4536a")
    lz = lambda n, pr, **k: lathe(n, [0, cy, 0], pr, G, rotate=[90, 0, 0], **k); q = 3.4
    band = [lz("outside", [[9.55, -q], [10.15, -2.2], [10.55, -1.3], [10.72, 0], [10.55, 1.3], [10.15, 2.2], [9.55, q]]), ball("shoulders", [0, cy+4.4, 0], [15.6, 15.4, 5.6], G, blend=1.6),
            lz("finger", [[9.7, -q-1], [9.15, -2.0], [8.95, -1.0], [8.90, 0], [8.95, 1.0], [9.15, 2.0], [9.7, q+1]], mode="sub", blend=.25)]
    band += [box(f"flank{sg}", [0, cy, sg*(1.62+10)], [60, 60, 20], G, rotate=[sg*2.6, 0, 0], mode="sub", blend=.75) for sg in (1, -1)]
    arm = [spl("arm", [(9.85, 14.1, 0, .40), (8.75, 17.3, 0, 1.00), (6.75, 20.6, 0, 1.12), (4.9, 23.0, 0, .92), (3.55, 24.55, 0, .56)], G, .9, **m_)]
    line = [spl(f"line{sg}", [(8.75, 17.9, sg*1.62, .16), (7.10, 20.8, sg*1.32, .20), (5.35, 23.1, sg*1.00, .16)], GD, .08, mode="sub", **m_) for sg in (1, -1)]
    bead = lambda n, r, y, t: grp(n, [lathe("o", [0, y, 0], [[r-t*.2, -t], [r+t*.75, -t*.6], [r+t, 0], [r+t*.75, t*.6], [r-t*.2, t]], G), cyl("i", [0, y, 0], r-t*.75, 4*t, G, mode="sub")], blend=.12)
    yg = 25.95; gem, top = brilliant(4.25, RB)
    base = [lathe("foot", [0, 21.55, 0], [[1.75, -1.6], [1.85, -.5], [2.30, .3], [2.75, .9], [2.6, 1.2]], G, blend=.35), cyl("seat", [0, 22.6, 0], 1.15, 2.6, GD, mode="sub", round=.1)]
    rails = [bead("rail_low", 2.75, 22.95, .36), bead("rail_high", 3.72, 24.55, .38)]; claws = []
    for i in range(4):
        a = math.radians(45+90*i); u = V(math.sin(a), 0, math.cos(a)); P = lambda r_, y, w: (*(u*r_+V(0, y, 0)), w)
        claws.append(spl(f"claw{i}", [P(2.05, 21.7, .62), P(3.10, 23.3, .56), P(4.18, 25.0, .54), P(4.52, 26.0, .55), P(4.30, 26.85, .54), P(3.72, 27.38, .44)], G, .14))
    save("everyday/props/clothing/ring", "c02", "Gold ring with a round red gem, true size (drawn in millimetres inside a shrunk group). Mass: one turned band, round outside, eased inside for the finger; it thickens to the shoulders and its flanks open upwards. Cut: finger hole, flanks, a fine line on each shoulder. Added: two arms that rise to the setting, a basket of two rails on a small foot, four claws that bend over the edge of the stone. Gem: brilliant cut, all 57 facets cut as planes. Mirror: arms.",
         T("ring", ["gold ring", "jewel ring", "engagement ring", "ruby ring"], {"Gold": "gold", "Ruby": "ruby"}, mount="surface", setting=["home"]),
         [L("Gold", [grp("Ring", [*band, *arm, *line, *base, *rails, *claws], size=.001)], .25, .9), L("Ruby", [grp("Gem", gem, at=[0, yg/1000, 0], size=.001)], .06, .1)])


# ================================================================ necktie (drawn in centimetres, lying on its back: loop at -z, point at +z)
def necktie():
    C, CD, N, CR = "#a81f2d", "#8a1823", "#22304f", "#e6dcc6"
    def strip(n, w0, w1, z0, z1, t, y, Rc, c, g=0, inset=0, extra=(), e=.16):
        """A tapering blade with a right-angled point, sagging from the knot to the ground: w0, w1 half widths at z0 and z1 (where the point begins to close)."""
        zt = z1+w1; top = y+t+g; ta = math.degrees(math.atan((w1-w0)/(z1-z0))); m = (z0+zt)/2
        k = [box("cloth", [0, y+5, m], [2*w1+2, 12, zt-z0], c), cyl("under", [0, y+Rc, zt], Rc, 60, c, axis="x", mode="intersect", blend=e), cyl("over", [0, y+Rc, zt], Rc-t-g, 80, c, axis="x", mode="sub", blend=e)]
        k += [box(f"side{sg}", [sg*(w0-inset+10*math.cos(math.radians(ta))), 5, z0+10*math.sin(math.radians(ta))*1], [20, 30, 160], c, rotate=[0, sg*ta, 0], mode="sub", blend=e) for sg in (1, -1)]
        k += [box("point", [0, 5, zt-inset*1.414-30*math.sqrt(2)], [60, 30, 60], c, rotate=[0, 45, 0], mode="intersect", blend=e)]
        return grp(n, [*k, *extra])
    def bars(n, z0, z1, step, w, c, off=0, an=40): return grp(n, [box(f"bar{i}", [0, 5, z0+off+step*i], [40, 40, w], c, rotate=[0, an, 0]) for i in range(int((z1-z0)/step)+1)], mode="intersect")
    y = .62; F_ = dict(w0=1.55, w1=4.35, z0=-1.5, z1=41.0, t=.62, y=y, Rc=420); dent = lambda g: [spl("dimple", [(0, 4.05+g, -.8, .62), (.05, 3.62+g, 1.6, .60), (.10, 3.40+g, 4.2, .40), (.12, 3.52+g, 6.6, .12)], CD if not g else C, .45, mode="sub")]
    pleat = [spl(f"pleat{sg}", [(sg*.86, 2.75, -.8, .50), (sg*.92, 2.55, 1.8, .42), (sg*1.02, 2.12, 5.0, .26), (sg*1.10, 1.75, 8.0, .10)], C, .55) for sg in (1, -1)]
    front = strip("Front", c=C, extra=[*pleat, *dent(0)], **F_)
    st = [strip(f"stripe_{q}", c=c, g=.045, inset=.03, e=.03, extra=[bars("bars", 6.5, 44, 7.6, w, c, off)], **F_) for q, c, w, off in (("navy", N, 1.30, 0), ("cream_a", CR, .32, 1.30), ("cream_b", CR, .32, -1.30))]
    B_ = dict(w0=1.10, w1=1.95, z0=-1.5, z1=34.0, t=.42, y=.12, Rc=420); turn = lambda n, k: grp(n, k, at=[.40, 0, 0], rotate=[0, 6.0, 0])
    back = turn("Back", [strip("Narrow", c=C, **B_), *[strip(f"stripe_{q}", c=c, g=.045, inset=.03, e=.03, extra=[bars("bars", 4, 36, 7.6, w, c, off)], **B_) for q, c, w, off in (("navy", N, 1.30, 0), ("cream_a", CR, .32, 1.30), ("cream_b", CR, .32, -1.30))]])
    keeper = grp("Keeper", [box("strap", [1.9, .33, 21], [5.0, .66, 1.3], C, round=.3), box("slot", [1.9, .38, 21], [4.5, .47, 3], CD, mode="sub")])
    # neck loop: a cone shell, and two boards that run tangent from it into the knot
    zc, r0, h, lean = -13.6, 6.15, 3.3, 9.0; za = -3.0; L_ = abs(zc-za); th = math.degrees(math.asin(r0/L_)); la = math.radians(lean); ln = math.sqrt(L_*L_-r0*r0); T_ = .50
    def loop(n, c, g, extra=()):
        t2 = T_/2+g; ys = (-h/2, h/2); rr = lambda y_, o: r0-y_*math.tan(la)+o; k = []
        k.append(grp("arc", [lathe("o", [0, h/2, zc], [[rr(a, t2), a] for a in ys], c), lathe("i", [0, h/2, zc], [[rr(a, -t2), a] for a in (-h/2-1, h/2+1)], c, mode="sub"),
                             grp("mouth", [box("w", [0, h/2, 20], [40, 10, 40], c)], at=[0, 0, zc+r0*math.sin(math.radians(th))], mode="sub")]))
        for sg in (1, -1):
            a = math.radians(th); nn = V(sg*math.cos(a), 0, math.sin(a)); al = V(-sg*math.sin(a), 0, math.cos(a)); up_ = V(0, math.cos(la), 0)-nn*math.sin(la); M = np.column_stack([np.cross(up_, al), up_, al]); p = V(0, h/2, zc)+nn*r0+al*(ln/2-.2)
            k.append(box(f"board{sg}", R(p), [2*t2, h/math.cos(la)+(0 if g else 0), ln+.5], c, rotate=euler(M)))
        return grp(n, [*k, *extra])
    def on_boards(w, off, c):
        out = []
        for sg in (1, -1):
            a = math.radians(th); nn = V(sg*math.cos(a), 0, math.sin(a)); al = V(-sg*math.sin(a), 0, math.cos(a)); M = np.column_stack([np.cross(V(0, 1, 0), al), V(0, 1, 0), al])@rot((sg*38, 0, 0))
            out.append(put(f"b{sg}", M, V(0, h/2, 0)+nn*r0+al*(4.2-sg*off), [box("b", [0, 0, 0], [4, 9, w], c)]))
        return out
    edge = [box("low", [0, -5+.02, zc], [60, 10, 60], C, mode="sub", blend=.16), box("high", [0, h+5-.03, zc], [60, 10, 60], C, mode="sub", blend=.16)]
    band = loop("Loop", C, 0, edge)
    lb = [loop(f"loop_{q}", c, .045, [grp("bars", [grp("bar", [box("b", [0, h/2, r0], [w, 9, 4], c, rotate=[0, 0, 38])], rotate=[0, a+off, 0]) for a in (97, 151, 209, 263)]+on_boards(w, off*r0*math.pi/180, c), at=[0, 0, zc], mode="intersect"), *[{**e, "color": c, "blend": .12} for e in edge]]) for q, c, w, off in (("navy", N, 1.30, 0), ("cream_a", CR, .32, 15), ("cream_b", CR, .32, -15))]
    # knot: a soft wedge, wide side to the loop, wrapped twice
    def knot_(g, c): return [box("body", [0, 1.95, -2.35], [5.3+2*g, 3.6+2*g, 4.4+2*g], c, round=.42), *[box(f"side{sg}", [sg*(2.30+g+5), 2, -2.3], [10, 9, 12], c, rotate=[0, sg*-13, 0], mode="sub", blend=.5) for sg in (1, -1)]]
    knot = grp("Knot", [*knot_(0, C), box("fold", [-.5, 2.2, -2.5], [9, 9, .02], CD, rotate=[0, 24, 0], mode="seam", blend=.13), spl("tuck", [(-1.5, 3.75, -.55, .20), (0, 3.95, -.25, .26), (1.5, 3.75, -.50, .20)], CD, .25, mode="sub")])
    ks = [grp(f"knot_{q}", [*knot_(.045, c), grp("bars", [box("b", [0, 2, z], [20, 12, w], c, rotate=[0, -34, 0]) for z in zs], mode="intersect")]) for q, c, w, zs in (("navy", N, 1.35, (-2.6,)), ("cream", CR, .30, (-1.35, -3.85)))]
    save("everyday/props/clothing/necktie", "c02", "A tied silk necktie lying on its back, the point towards the viewer. Drawn in centimetres inside a shrunk group. Mass: two tapering blades with right-angled points that sag from the knot to the ground, a wedge-shaped knot, a neck loop as a leaning cone shell with two boards running into the knot. Cut: dimple under the knot, fold of the knot, soft edges. Added: pleats beside the dimple, diagonal stripes standing a hair proud of blades, knot and loop, keeper strap round the narrow blade. No symmetry.",
         T("necktie", ["tie", "neck tie", "striped tie"], {"Silk": "silk"}, mount="surface", setting=["home", "shop", "office"]), [L("Silk", [grp("Tie", [back, keeper, front, *st, band, *lb, knot, *ks], at=[0, 0, -.12], size=.01)], .55)])


# ================================================================ rag doll (drawn ten times life size, sitting)
def rag_doll():
    SK, SD, HR, H2, BL, BD, PK, PD, WH, SH, YE = "#f0cda8", "#d9a87f", "#a65a2c", "#93491f", "#5f87ad", "#456a8e", "#d8707f", "#b9505f", "#f4eee2", "#6b4128", "#e5bd55"
    TH = "#7c4a33"; hc = V(0, 2.42, .04); hs = V(.66, .60, .56)
    head = [ball("head", R(hc), R(2*hs), SK), ball("cheeks", [0, 2.24, .12], [1.22, .74, .96], SK, blend=.10), ball("chin", [0, 2.02, .16], [.62, .44, .60], SK, blend=.12)]; F = SDF(head); fz = lambda x, y, up=0: (lambda q: R(q[0][0]+q[1][0]*up))(F.hits([[x, y, 3]], [[0, 0, -1]]))
    C_ = Coat(head, axis=(0, .0), out=1.5); face = []
    face += [patches("blush", head, [ball("b", [.335, 2.215, .56], [.235, .215, .30], "#e9938c", **m_)], "#e9938c", .014)]
    face += [grp("nose", [ball("n", [0, 0, 0], [.130, .115, .120], SD)], at=fz(0, 2.285, .02))]
    xs = np.linspace(-.23, .23, 8); my = lambda x: 2.075+1.75*x*x
    face += [spl(f"stitch{i}", [(*fz(x0+.013, my(x0+.013), -.002), .011), (*fz((x0+x1)/2, my((x0+x1)/2), .007), .014), (*fz(x1-.013, my(x1-.013), -.002), .011)], "#b03a3f") for i, (x0, x1) in enumerate(zip(xs[:-1], xs[1:]))]      # a smile in back stitch
    face += [spl(f"lash{i}", [(*fz(x0, y0, .004), .013), (*fz(x1, y1, .006), .011)], TH, **m_) for i, (x0, y0, x1, y1) in enumerate(((.150, 2.560, .115, 2.605), (.225, 2.585, .225, 2.642), (.300, 2.560, .338, 2.602)))]
    at, ro = C_.frame(24.5, 2.445, .012); btn = [grp("button", [lathe("disc", [0, 0, 0], [[.108, -.040], [.120, -.010], [.120, .020], [.108, .036]], "#2f3f5c", rotate=[90, 0, 0]), S("cylinder", "dish", [0, 0, .045], [.170, .036, .170], "#2f3f5c", axis="z", mode="sub", round=.2),
        *[cyl(f"hole{i}", [x, y, 0], .017, .3, "#141b29", axis="z", mode="sub") for i, (x, y) in enumerate(((.034, .034), (-.034, .034), (.034, -.034), (-.034, -.034)))]], at=at, rotate=ro, **m_)]
    thread = [grp("thread", [box("a", [0, .034, .026], [.090, .026, .020], "#5f7ba6", round=.5), box("b", [0, -.034, .026], [.090, .026, .020], "#5f7ba6", round=.5)], at=at, rotate=ro, **m_)]
    # stuffed body, arms, legs
    torso = [spl("torso", [(0, .42, -.10, .38), (0, .85, -.06, .36), (0, 1.35, -.02, .33), (0, 1.62, .00, .28)], SK), spl("neck", [(0, 1.60, .0, .21), (0, 1.95, .03, .20)], SK, .06)]; limbs, extra = [], []
    for q, sg in (("L", 1), ("R", -1)):
        dz = .05 if sg > 0 else -.04
        t = Tube([(sg*.27, .32, .05, .235), (sg*.34, .275, .55, .205), (sg*.41, .245, .95, .190), (sg*.455, .250, 1.24+dz, .175)], ref=(0, 1, 0)); limbs += [t.shape("leg"+q, SK, .05), t.ring("knee"+q, .56, .055, SD, lift=.030, mode="sub", blend=.05, m=11)]
        extra += [t.ring("knee_b"+q, .50, .035, SD, lift=.022, mode="sub", blend=.04, m=11), *[spl(f"sew{q}{i}", [(*t.on(u, sg*75, -.004)[0], .011), (*t.on(u+.022, sg*75, .006)[0], .013), (*t.on(u+.044, sg*75, -.004)[0], .011)], SD) for i, u in enumerate((.60, .67, .74))]]
        a = Tube([(sg*.38, 1.52, .0, .185), (sg*.66, 1.27, .10, .165), (sg*.88, 1.00, .26, .150), (sg*.965, .80, .40, .160), (sg*.985, .665, .485, .115)]); limbs += [a.shape("arm"+q, SK, .04), spl("thumb"+q, [(sg*.93, .86, .42, .075), (sg*.855, .80, .545, .068), (sg*.845, .755, .60, .055)], SK, .035)]
        extra += [spl(f"asew{q}{i}", [(*a.on(u, sg*-20, -.004)[0], .010), (*a.on(u+.018, sg*-20, .006)[0], .012), (*a.on(u+.036, sg*-20, -.004)[0], .010)], SD) for i, u in enumerate((.72, .78, .84, .90))]
        # felt boot, its sole to the front; white sock with a rolled edge
        extra += [t.band("sock"+q, .845, .20, .022, WH, round=.4), t.ring("sock_roll"+q, .795, .040, WH, lift=.006, m=11)]
        f = put("boot"+q, basis((sg*.10, 1, -.10), (sg*.10, .10, 1)), (sg*.470, .02, 1.36+dz), [spl("upper", [(0, .23, -.13, .215), (0, .26, .04, .225), (0, .52, .07, .195)], SH), ball("sole", [0, .355, .205], [.420, .745, .220], shade(SH, .70)),
                  spl("strap", [(-.215, .33, .0, .030), (-.13, .515, -.105, .030), (0, .575, -.115, .030), (.13, .515, -.105, .030), (.215, .33, .0, .030)], shade(SH, .72), .01), ball("clasp", [sg*.17, .46, -.090], [.085, .085, .075], YE)]); extra.append(f)
    # dress: gathered skirt, bodice, puffed sleeves, collar
    top, hem = (0, 1.16, -.04, .43, .40), (0, .33, .08, 1.02, .92); sk = skirt("Skirt", BL, top, hem, folds=19, r=(.035, .135), ease=.80, seed=5, depth=.05, under=BD, inner=.07, blend=.075)
    ruf = grp("Hem_band", [*bigger([sk], .020, PK), box("only", [0, .38, 0], [5, .10, 5], PK, mode="intersect")])
    bloom = [grp("Bloomers", [ball("seat", [0, .37, -.13], [1.02, .78, .98], WH), *[spl(f"leg{sg}", [(sg*.27, .32, .05, .275), (sg*.32, .285, .40, .265), (sg*.345, .272, .58, .225)], WH, .06) for sg in (1, -1)], *[spl(f"frill{sg}", [(*(V(sg*.355, .270, .655)+.235*V(math.cos(a), math.sin(a), 0)+V(0, 0, .018*math.sin(5*a))), .040) for a in np.linspace(0, 2*math.pi, 17)], WH, .03) for sg in (1, -1)],
        *[spl(f"crease{i}", [(x*1.02, .60, -.46, .018), (x*1.15, .38, -.625+abs(x)*.25, .030), (x*.95, .16, -.52, .018)], shade(WH, .86), .035, mode="sub") for i, x in enumerate((-.30, -.12, .08, .27))]])]
    bod = [spl("bodice", [(0, 1.05, -.06, .435), (0, 1.35, -.03, .405), (0, 1.60, .00, .325)], BL), *[spl(f"yoke{sg}", [(sg*.14, 1.60, 0, .235), (sg*.36, 1.545, .0, .205)], BL, .08) for sg in (1, -1)]]
    slv = []
    for q, sg in (("L", 1), ("R", -1)):
        a = Tube([(sg*.36, 1.54, .0, .220), (sg*.55, 1.38, .055, .262), (sg*.72, 1.20, .150, .245), (sg*.80, 1.095, .200, .190)]); slv += [a.shape("sleeve"+q, PK, .03), *[spl(f"gather{q}{i}", [(*a.on(u, an, l)[0], w) for u, l, w in ((.60, -.012, .020), (.78, .004, .032), (.93, .016, .030))], PD, .022, mode="sub") for i, an in enumerate(range(0, 360, 40))], a.band("cuff"+q, .97, .075, .032, WH, round=.5)]
        slv += [a.ring(f"check{q}{i}", u, .016, WH, lift=-.004, m=11) for i, u in enumerate((.30, .46, .62))]
    BF = Coat([*bod, *torso], axis=(0, 0), out=1.3)
    col = [grp("collar", [grp("leaf", [spl("fall", [(.03, 1.735, .275, .045), (.17, 1.725, .245, .070), (.285, 1.735, .10, .085), (.27, 1.755, -.10, .080), (.12, 1.770, -.245, .070), (0, 1.775, -.265, .060)], WH), spl("fall2", [(.075, 1.655, .345, .050), (.225, 1.645, .290, .070), (.360, 1.665, .11, .070), (.340, 1.690, -.13, .070), (.15, 1.705, -.305, .065), (0, 1.710, -.325, .060)], WH, .07)], **m_)])]
    # apron: the skirt's own surface a little proud, cut to a rounded sheet; bib, waistband, bow behind
    fsk = {**sk, "children": [x for x in sk["children"] if not (x["name"][:4] == "fold" and (x["points"][-1][2] < .30 or abs(x["points"][-1][0]) > .92))]}      # only the folds under the apron
    def sheet(n, g, c, w, y0, ins=0): return grp(n, [*bigger([fsk], g, c), box("front", [0, -.39, 1.5], [2*w-2*ins, 3, 3], c, mode="intersect"), S("cylinder", "round", [0, 1.17, 1.5], [2*(w*1.25-ins), 3.4, 2*(1.17-y0-ins)], c, axis="z", mode="intersect")])
    apron = [sheet("apron_edge", .034, PK, .60, .50), sheet("apron", .048, WH, .60, .50, .050)]
    bib = [grp("bib", [*bigger(bod[:1], .034, WH), box("sheet", [0, 1.30, .5], [.46, .40, 1], WH, bevel=.25, rotate=[0, 0, 0], mode="intersect")]), grp("waist", [*bigger(bod[:1], .085, PK), box("slab", [0, 1.12, 0], [2, .15, 2], PK, mode="intersect")])]
    bow = [grp("bow", [ball("knot", [0, 0, 0], [.13, .14, .13], PK), B.muscle("loop", (.05, .0, 0), (.30, .055, 0), .12, .21, PK, .02, out=(0, 0, 1), **m_), B.muscle("dent", (.12, .015, .07), (.27, .05, .07), .05, .09, PD, .02, out=(0, 0, 1), mode="sub", **m_), spl("end", [(.03, -.03, 0, .045), (.09, -.20, .015, .062), (.15, -.40, .04, .052)], PK, .01, **m_)], at=[0, 1.12, -.60], rotate=[10, 180, 0])]
    SF = Coat([*bigger([sk], .048)], axis=(0, 0), out=1.8); pt = []
    for i, (az, y, c, tw) in enumerate(((21, .76, PK, 6), (-20, .74, YE, -8))):
        o, e = SF.frame(az, y, .012); w = .235; dash = [box(f"dash{j}{k}", [((-1, 0, 1)[k]*.075, sg*(w/2-.024), .034) if j < 2 else (sg*(w/2-.024), (-1, 0, 1)[k]*.075, .034)][0], [.040, .014, .020] if j < 2 else [.014, .040, .020], TH) for j, sg in enumerate((1, -1, 1, -1)) for k in range(3)]
        pt.append(grp(f"patch{i}", [grp("p", [box("cloth", [0, 0, 0], [w, w, .066], c, round=.25), *dash], rotate=[0, 0, tw])], at=o, rotate=e))
    pb = [grp(f"dress_button{i}", [lathe("b", [0, 0, 0], [[.036, -.03], [.044, .0], [.036, .022]], YE, rotate=[90, 0, 0])], at=BF.frame(0, y, .038)[0], rotate=BF.frame(0, y, 0)[1]) for i, y in enumerate((1.245, 1.385))]
    # yarn hair: every strand runs from the parting to the bunch at the side
    sl = lambda a, b, t: (lambda w: (a*math.sin((1-t)*w)+b*math.sin(t*w))/math.sin(w))(math.acos(np.clip(a@b, -1, 1))); g_ = unit(V(.965, -.22, -.12)); hair = [ball("cap", R(hc+V(0, .03, -.05)), R(2*(hs+V(.035, .035, .03))), H2), ball("face_cut", [0, 2.22, .62], [1.20, 1.02, .98], H2, mode="sub")]
    m = 13
    for j in range(m):
        ph = math.radians(47+(212-47)*j/(m-1)); a = V(.03, math.sin(ph), math.cos(ph)); pts = []
        for t, o, w in zip((0, .22, .5, .78, 1), (.030, .055, .060, .055, .045), (.070, .088, .086, .072, .055)): d = sl(unit(a), g_, t); k_ = 1/np.linalg.norm(d/hs); pts.append((*(hc+d*(k_+o)), w))
        hair.append(spl(f"strand{j}", pts, (HR, H2)[j % 2] if j % 3 else shade(HR, 1.10), .004, **m_))
    for i, x in enumerate((-.27, -.165, -.055, .055, .165, .27)):
        l = (.0, .03, .0, .035, .01, .02)[i]; p = [fz(x*k, y, u) for k, y, u in ((1.06, 2.735-l*.5, .050), (1.18, 2.640-l, .030))]; hair.append(spl(f"fringe{i}", [(x*.55, 3.045, .20, .060), (x*.82, 2.930, .425, .070), (*p[0], .062), (*p[1], .046)], (HR, H2)[i % 2], .004))
    gp = hc+g_*(1/np.linalg.norm(g_/hs)+.05); bun = []; rng = np.random.default_rng(3); ax = unit(V(.62, -.78, .06)); u1 = unit(np.cross(ax, V(0, 0, 1))); u2 = np.cross(ax, u1)
    for i in range(11):
        an = 2*math.pi*i/8 if i < 8 else 2*math.pi*(i-8)/3+.4; rr = .16 if i < 8 else .055; s_ = u1*math.cos(an)+u2*math.sin(an); ln = .74+rng.uniform(-.07, .07); q = lambda f, o, w: (*(gp+ax*f*ln+s_*o+V(-.05*f*f, -.13*f*f, 0)), w)
        bun.append(spl(f"tail{i}", [q(0, rr*.45, .052), q(.22, rr*1.15, .072), q(.55, rr*1.38, .078), q(.85, rr*1.18, .072), q(1.0, rr*1.0, .056)], (HR, H2, shade(HR, 1.10))[i % 3], .004, **m_))
    tie = [put("tie", basis(ax, (0, 0, 1)), gp+ax*.035, [lathe("band", [0, 0, 0], [[.115, -.05], [.140, 0], [.115, .05]], PK)], **m_), grp("hair_bow", [ball("knot", [0, 0, 0], [.10, .10, .09], PK), *[B.muscle(f"loop{sg}", (sg*.03, .02, 0), (sg*.19, .08, 0), .08, .14, PK, .015, out=(0, 0, 1)) for sg in (1, -1)]], at=R(gp+ax*.03+V(.02, .06, .135)), rotate=[0, 25, 0], **m_)]
    up_ = lambda k, n: [grp(n, [*k, box("ground", [0, -2, 0], [9, 4, 9], SK, mode="sub")], at=[0, 0, -.03], size=.1)]
    save("everyday/props/toys/rag_doll", "c02", "Rag doll sitting with its legs out. Drawn at ten times life size inside a shrunk group. Mass: stuffed head, body, arms and legs as soft tapered tubes with creases at the joints, felt boots. Cloth: gathered skirt with real folds and a hem band, bodice, puffed sleeves gathered into cuffs, collar in two leaves; the apron is the skirt's own surface a little proud, with bib, waistband, bow, two sewn-on patches. Added: button eyes with holes and thread, stitched smile, seams with cross stitches, yarn hair in thick strands from the parting to two tied bunches. Mirror: face, hair.",
         T("doll", ["rag doll", "dolly", "cloth doll"], {"Cloth": "cloth", "Wool_hair": "wool", "Cloth_dress": "cloth", "Plastic_buttons": "plastic"}, setting=["bedroom", "home"]),
         [L("Cloth", up_([*head, *torso, *limbs, *face, *extra], "Doll"), .85), L("Wool_hair", up_([*hair, *bun], "Hair"), .9), L("Cloth_dress", up_([*bloom, sk, ruf, *bod, *slv, *col, *apron, *bib, *bow, *pt, *pb, *tie, *thread], "Dress"), .85), L("Plastic_buttons", up_(btn, "Buttons"), .3)])


ONE = dict(chicken=chicken, bird=bird, horse=horse, rabbit=rabbit, ring=ring, necktie=necktie, rag_doll=rag_doll)
def main(names):
    for n in names or list(ONE): ONE[n]()
if __name__ == "__main__": main(sys.argv[1:])
