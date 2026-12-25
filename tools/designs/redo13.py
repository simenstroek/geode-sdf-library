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
    tuf = soft("bib", FO, front, [(x, y, x*.10, -.17) for y, xs in ((.80, (-.14, .16)), (.70, (-.22, -.02, .20)), (.615, (-.27, -.135, .0, .135, .27))) for x in xs], .072, O, .12, .8)
    wt = soft("vest", FW, front, [(x, y, x*.05, -.10) for y, xs in ((.45, (-.19, -.03, .15)),) for x in xs], .060, WH, .15, .8)
    # wings, folded over the back, tips crossing the rump
    wing = [ball("wing", [.290, .745, -.115], [.18, .40, .74], C2, rotate=[-27, -9, 12], blend=.02, **m_)]; Fw = B.Hide([*coat, *wing]); s1 = side(1); dn = lambda k: V(-.16, -k, -1); fw = [B.lay("bend", Fw, s1, [(.075, .965), (.135, .880), (.155, .770), (.135, .670), (.080, .590)], [.055, .078, .084, .076, .055], [-.022, -.026, -.026, -.026, -.026], C, .02)]
    fw += plume("primary", Fw, [s1(-.20, y) for y in (.555, .600, .645)], [dn(.30), dn(.36), dn(.42)], .090, [.56, .545, .52], .026, [W2, shade(W2, .85), W2], -5, -.35)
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


ONE = dict(chicken=chicken, bird=bird)
def main(names):
    for n in names or list(ONE): ONE[n]()
if __name__ == "__main__": main(sys.argv[1:])
