"""EX06: five redos (woldo, travois, willow backrest, cedar cape, salmon stone) and 13 Korean props.
Usage: python tools/designs/ex06.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import R, spl
from he02 import spiral
from ex03 import M, tags, V, rod, aim, chunk, prism
from sdfkit import ring

OUT = {}
def design(path):
    def f(fn): OUT[path] = fn; return fn
    return f
def sp(n, pts, r, c, blend=0, **k): return spl(n, [(*p, r) for p in pts], c, blend, **k)
def floor(c, s=12.0): return box("floor", [0, -s/2, 0], [s, s, s], c, mode="sub")
def zd(n, x, y, z, r, t, c, **k): return cyl(n, [x, y, z], r, t, c, axis="z", **k)
NA, FN, KO = "native_american/props/", "first_nations/props/", "korean/props/"


# ================================================================ Part 1: redos
@design(KO+"weapons/polearm_woldo")
def woldo():
    ST, EDGE, DK, GO, GOD, RED, LAC = "#9aa1a9", "#d3d8dd", "#5f666e", "#c9a040", "#8a6a28", "#c23324", "#7a2a1e"
    shaft = [cyl("shaft", [0, .90, 0], .033, 1.66, LAC), box("rings", [0, .34, 0], [.2, .016, .2], "#4c170f", mode="seam", blend=.01, repeat=lin(1, 4, 1, 0, .09, 0))]
    wrap = [cyl("wrap", [0, .86, 0], .042, .40, "#262020"), box("turns", [0, .86, 0], [.2, .012, .2], "#5a4a40", mode="seam", blend=.008, repeat=lin(1, 8, 1, 0, .046, 0))]
    iron = [cyl("butt", [0, .11, 0], .048, .09, "#565a5f", round=.3), lathe("spike", [0, .035, 0], [[.002, -.035], [.038, .035]], "#565a5f")]
    gold = [cyl("ferrule_lo", [0, .64, 0], .046, .045, GO), cyl("ferrule_hi", [0, 1.09, 0], .046, .045, GO), cyl("socket", [0, 1.69, 0], .052, .15, GO, round=.15)]
    # convex edge = one disc, concave back = another disc taken away: two clean arcs meeting in a swept-back point
    def plate(n, c, t, grow, back):
        return grp(n, [zd("belly", -.245, 2.17, 0, .50-grow, t, c), zd("back", -.79, 2.21, 0, .70+back, t+.1, c, mode="sub"),
                       box("foot", [0, 2.35, 0], [1.4, 1.06, .2], c, mode="intersect")])
    spike = prism("spike", [(-.04, 2.10), (-.275, 2.315), (-.03, 2.245)], .024, ST)
    blade = [plate("edge_plate", EDGE, .022, 0, 0), plate("flat", ST, .040, .062, .014), spike,
             grp("fuller", [zd("o", -.245, 2.17, 0, .50-.105, .06, DK), zd("i", -.245, 2.17, 0, .50-.128, .2, DK, mode="sub"),
                            box("span", [.14, 2.17, 0], [.4, .44, .3], DK, mode="intersect")], mode="seam", blend=.009),
             prism("tang", [(-.085, 1.74), (.055, 1.74), (.04, 1.90), (-.10, 1.90)], .040, ST)]
    # dragon head swallowing the blade: jaws up both sides of the root, teeth, eyes, horns swept down
    gold += [ball("skull", [0, 1.775, 0], [.20, .14, .12], GO),
             spl("jaw_front", [(.05, 1.76, 0, .052), (.11, 1.83, 0, .038), (.13, 1.90, 0, .026), (.165, 1.925, 0, .018)], GO, .01),
             spl("jaw_back", [(-.06, 1.76, 0, .050), (-.125, 1.82, 0, .034), (-.14, 1.885, 0, .022), (-.12, 1.91, 0, .016)], GO, .01),
             ball("brow", [.055, 1.815, .052], [.075, .04, .045], GO, mirror="z"), ball("eye_socket", [.048, 1.782, .062], [.052, .044, .04], GOD, mode="sub", mirror="z"),
             ball("eye", [.048, 1.782, .050], [.034, .034, .032], "#2b1a10", mirror="z"), ball("nostril", [.125, 1.88, .022], [.02, .02, .02], GOD, mode="sub", mirror="z"),
             box("lip_line", [.085, 1.775, .06], [.10, .012, .05], GOD, mode="sub", rotate=[0, 0, 42], mirror="z"),
             spl("horn", [(-.04, 1.80, .045, .022), (-.12, 1.74, .045, .018), (-.165, 1.66, .04, .011)], GO, mirror="z"),
             spl("mane", [(.0, 1.76, .05, .022), (-.05, 1.69, .06, .019), (-.045, 1.63, .06, .011)], GO, mirror="z")]
    tass = [grp("tassel", [lathe("skirt", [0, 0, 0], [[.005, 1.36], [.115, 1.375], [.10, 1.45], [.066, 1.56], [.045, 1.615], [0, 1.63]], RED),
                           grp("strands", [box("slot", [0, 0, 0], [.012, .27, .09], "#8a1f16")], at=[0, 1.40, 0], repeat=rad(18, .112), mode="sub")]),
            cyl("knot", [0, 1.615, 0], .060, .045, "#8a1f16", round=.6)]
    return ("Mass: a flat steel plate with a convex cutting edge (one disc) and a concave back (another disc cut away), one clean back spike, bevel and fuller; a gilt dragon-head collar with jaws up both faces of the root, a red tassel, a long lacquered shaft with wrapped grip and iron butt.",
            tags("polearm", ["woldo", "glaive", "guandao", "halberd", "moon blade", "crescent blade"], {"Wood": M("lumber", finish=["lacquered"]), "Cloth": M("cloth"), "Iron": M("iron"), "Brass": M("brass"), "Steel": M("steel"), "Silk": M("silk")}, mount="held", setting=["battlefield", "palace"]),
            [L("Wood", shaft, .3), L("Cloth", wrap, .85), L("Iron", iron, .5, .8), L("Brass", gold, .3, .9), L("Steel", blade, .28, .85), L("Silk", tass, .65)])


@design(NA+"vehicles/travois")
def travois():
    WD, WDD, CORD, HIDE, HD, FUR, RD, BL, CR = "#a8743f", "#7a5230", "#e0c48e", "#c9a876", "#9a7648", "#5d3f2a", "#a63a2b", "#2f6f96", "#e8dcc0"
    # apex high at the back (-z), ends spread wide on the ground in front: a big A
    Z0, Z1, W, H = 1.75, -1.20, 1.12, .80
    A = lambda s, t: V(s*W*(1-t), .055+(H-.055)*t+(.035 if s > 0 else -.015)*t, Z0+(Z1-Z0)*t)
    poles = [rod(f"pole{i}", A(s, 0), A(s, 1.14), .060, WD, round=.35) for i, s in enumerate((1, -1))]
    T0, T1 = .24, .64
    poles += [rod(f"bar{i}", A(1, t)+V(.09, .025, 0), A(-1, t)+V(-.09, .025, 0), .046, WDD, round=.35) for i, t in enumerate((T0, T1))]
    cx = (A(1, 1)+A(-1, 1))/2
    poles += [rod("prop", (0, .02, cx[2]+.02), (0, cx[1]-.09, cx[2]+.02), .052, WDD),
              spl("fork_a", [(0, cx[1]-.16, cx[2]+.02, .046), (.10, cx[1]-.02, cx[2]+.02, .034), (.13, cx[1]+.12, cx[2]+.02, .030)], WDD),
              spl("fork_b", [(0, cx[1]-.16, cx[2]+.02, .046), (-.10, cx[1]-.02, cx[2]+.02, .034), (-.13, cx[1]+.12, cx[2]+.02, .030)], WDD)]
    P = lambda t, f: A(-1, t)*(1-f)+A(1, t)*f+V(0, .045, 0)
    web = []
    for i, f in enumerate((.16, .33, .5, .67, .84)): web.append(rod(f"long{i}", P(T0, f), P(T1, f), .025, CORD))
    for i, t in enumerate((.315, .39, .465, .54)): web.append(rod(f"cross{i}", P(t, 0), P(t, 1), .025, CORD))
    wraps = [grp(f"wrap{s}{i}", [cyl("w", [0, 0, 0], .078, .11, CORD, round=.4), box("turns", [0, 0, 0], [.3, .012, .3], HD, mode="seam", blend=.012, repeat=lin(1, 3, 1, 0, .033, 0))], at=R(A(s, t)), rotate=aim(A(s, 1)-A(s, 0))) for i, t in enumerate((T0, T1, .965)) for s in (1, -1)]
    wraps.append(ball("apex_tie", R((A(1, 1)+A(-1, 1))/2), [.19, .17, .19], CORD))
    mats = {"Wood": M("lumber"), "Rawhide_lashing": M("rawhide")}
    return ("A travois: two long poles crossed and lashed at the raised front, resting there on a low forked prop, spreading wide to their ends on the ground; a webbed rawhide platform is lashed across them.",
            tags("travois", ["drag sled", "pole sled", "pack frame", "dog travois", "horse sledge"], mats, setting=["camp", "road"]),
            [L("Wood", poles, .75), L("Rawhide_lashing", web+wraps, .85)])

@design(NA+"furniture/backrest_willow")
def backrest():
    W1, W2, CORD, H1, H2, H3 = "#c29560", "#8a5a34", "#7a3d27", "#5b3b27", "#43291a", "#7a5236"
    y0, z0, y1, z1 = .06, .30, 1.17, -.17
    d = V(0, y1-y0, z1-z0); ln = float(np.linalg.norm(d)); d /= ln; nn = V(0, -d[2], d[1])
    at = lambda s, x=0, o=0: V(x, y0, z0)+d*s+nn*o
    half = lambda s: .43-.21*(s/ln)
    rods = [rod(f"rod{i}", at(.02+i*(ln-.04)/21, -half(.02+i*(ln-.04)/21)-.012), at(.02+i*(ln-.04)/21, half(.02+i*(ln-.04)/21)+.012), .0215, W1 if i % 3 else "#a5743f", round=.5) for i in range(22)]
    rods += [rod(f"seat{i}", (-.44, .024, .335+i*.049), (.44, .024, .335+i*.049), .024, W1 if i % 2 else "#a5743f", round=.5) for i in range(11)]
    cords = [sp(f"cord{i}", [R(at(0, f*.42, .020)), R(at(ln/2, f*.31, .021)), R(at(ln, f*.20, .020))], .015, CORD) for i, f in enumerate((-.62, .62))]
    cords += [sp("edge", [R(at(0, .432, .004)), R(at(ln*.5, .327, .006)), R(at(ln, .222, .004))], .026, CORD, mirror="x"),
              sp("seat_cord", [(.29, .044, .32), (.29, .044, .83)], .016, CORD, mirror="x"), sp("seat_edge", [(.445, .028, .32), (.445, .028, .83)], .026, CORD, mirror="x")]
    apex = at(ln+.03, 0, -.075)
    def pole(n, f, extra): f = V(*f); u = (apex-f)/np.linalg.norm(apex-f); return rod(n, f, apex+u*extra, .032, W2, round=.3)
    cords += [grp("lash", [cyl("turn", [0, 0, 0], .066, .024, CORD, round=.5)], at=R(apex), repeat=lin(1, 3, 1, 0, .03, 0))]
    poles = [pole("front_r", (.40, 0, -.06), .22), pole("front_l", (-.40, 0, -.06), .22), pole("back", (0, 0, -.70), .20)]
    T = aim(d, (0, 0, 1)); rn = random.Random(4)
    def pad(n, s, x, o, w, h, t, c, **k): return ball(n, R(at(s, x, o)), [w, h, t], c, rotate=T, **k)
    # the hide: one soft blanket over the top, hanging in a rounded fold front and back, ragged with legs
    top = [rod("fold", at(ln+.01, -.20, .0), at(ln+.01, .20, .0), .085, H1, round=.95),
           box("front", R(at(ln-.22, 0, .050)), [.50, .46, .075], H1, rotate=T, round=.55, blend=.05),
           box("back", R(at(ln-.14, 0, -.065)), [.46, .34, .065], H1, rotate=T, round=.55, blend=.05),
           pad("hump", ln-.10, .03, .07, .34, .24, .11, H1, blend=.06)]
    for n, s, x, w, h in (("leg_r", ln-.44, .22, .13, .26), ("leg_l", ln-.47, -.21, .13, .24), ("belly", ln-.42, .01, .24, .18), ("side_r", ln-.24, .235, .11, .30), ("side_l", ln-.27, -.23, .11, .28)):
        top.append(pad(n, s, x, .048, w, h, .065, H1, blend=.04))
    def tuft(n, p, rot, c, sc=1.0): return ball(n, R(p), [.062*sc, .135*sc, .048*sc], c, rotate=rot, blend=.006)
    k = 0
    for row in range(6):
        s = ln-.02-row*.085; m = 6 if row % 2 else 7
        for j in range(m):
            x = (j-(m-1)/2)*.078+rn.uniform(-.015, .015)
            top.append(tuft(f"tuft{k}", at(s+rn.uniform(-.02, .02), x, .080+(.022 if row < 3 and abs(x) < .15 else 0)), T, (H2, H3, H1)[(k*7) % 3], rn.uniform(.85, 1.1))); k += 1
    for j in range(9):
        a = (j-4)*.052; top.append(ball(f"crest{j}", R(at(ln+.075, a, .02+rn.uniform(-.01, .01))), [.085, .085, .085], (H1, H3)[j % 2], blend=.02))
    seat = [box("seat_hide", [0, .072, .60], [.60, .065, .40], H1, round=.7), ball("seat_soft", [.04, .075, .62], [.46, .11, .34], H1, blend=.05)]
    for n, x, z, sx, sz, a in (("sl1", .29, .76, .22, .10, -35), ("sl2", -.29, .76, .20, .10, 35), ("sl3", .31, .45, .20, .09, 25), ("sl4", -.30, .44, .19, .09, -25)):
        seat.append(ball(n, [x, .065, z], [sx, .055, sz], H1, rotate=[0, a, 0], blend=.035))
    for i in range(22):
        x = (i % 6-2.5)*.09+rn.uniform(-.02, .02)+(.045 if (i//6) % 2 else 0); z = .47+(i//6)*.085+rn.uniform(-.02, .02)
        seat.append(ball(f"st{i}", [x, .114+(.014 if abs(x) < .15 else 0), z], [.06, .046, .125], (H2, H3, H1)[(i*5) % 3], rotate=[0, rn.uniform(-25, 25), 0], blend=.006))
    s_ = ln-.34
    cords.append(sp("tie_top", [R(at(s_, -half(s_)-.01, .0)), R(at(s_, -.21, .10)), R(at(s_, 0, .135)), R(at(s_, .21, .10)), R(at(s_, half(s_)+.01, .0))], .015, "#d8b27a"))
    cords += [ball(f"knot_top{i}", R(at(s_, f*half(s_), .012)), [.055, .055, .055], "#d8b27a") for i, f in enumerate((-1, 1))]
    for i, z in enumerate((.50, .72)):
        cords.append(sp(f"tie_seat{i}", [(-.445, .035, z), (-.27, .105, z), (0, .135, z), (.27, .105, z), (.445, .035, z)], .015, "#d8b27a"))
        cords += [ball(f"knot_seat{i}", [.445, .04, z], [.055, .05, .055], "#d8b27a", mirror="x")]
    t = tags("backrest", ["willow backrest", "back rest", "lazy back", "camp chair", "tipi furniture"], {"Wood": M("wood"), "Wood_frame": M("wood"), "Rope": M("sinew"), "Fur": M("fur", hollow=True)}, setting=["camp", "home"])
    return ("A tapering mat of willow rods strung on cords with bound edges, rising from a flat seat mat and leaning on a lashed tripod; a plain shaggy buffalo hide draped over the top and another on the seat, both lashed on with rawhide cords.", t,
            [L("Wood", rods, .65), L("Wood_frame", poles, .75), L("Rope", cords, .85), L("Fur", [grp("top_hide", top), grp("seat", seat)], .97)])


@design(FN+"clothing/cloak_cedar")
def cape():
    C1, C2, C3, CD, FUR, FUR2, ST = "#b4804b", "#9a6638", "#c9995f", "#63401f", "#3f2a1d", "#63442e", "#5a3d28"
    rn = random.Random(5)
    stand = [box("foot_x", [0, .035, 0], [.56, .07, .11], ST, round=.2), box("foot_z", [0, .035, 0], [.11, .07, .46], ST, round=.2), cyl("post", [0, .60, 0], .034, 1.14, ST),
             box("yoke", [0, 1.02, 0], [.84, .06, .065], ST, round=.3), cyl("peg", [.40, 1.02, 0], .046, .055, ST, axis="x", round=.3, mirror="x"), cyl("cap", [0, 1.175, 0], .048, .03, ST, round=.4)]
    def ang(f, t): o = float(np.interp(t, [0, .28, .6, 1], [14, 27, 44, 58])); return o+(360-2*o)*f
    def path(a, t, k=1.0, hem=.40):
        """t 0 at the neck .. 1 at the hem; a = 0 front (+z). Neck, sloping shoulder, then nearly straight fall."""
        a = math.radians(a)
        ys = [1.14, 1.08, 1.00, .76, hem]; rx = [.065, .17, .315, .355, .43]; rz = [.065, .095, .125, .165, .235]; ts = [0, .14, .28, .58, 1]
        y = float(np.interp(t, ts, ys)); x = float(np.interp(t, ts, rx))*k*math.sin(a); z = float(np.interp(t, ts, rz))*k*math.cos(a)
        return (x, y, z)
    def strand(n, f, k, hem, r, c):
        sway = rn.uniform(-2.5, 2.5)
        return spl(n, [(*path(ang(f, t)+sway*(t**2), t, k, hem), r*(1 if t < .99 else .7)) for t in (0, .14, .28, .42, .60, .80, 1)], c, 0)
    strands = []
    n = 44
    for i in range(n):
        f = i/(n-1); back = (1-math.cos(math.radians(ang(f, 1))))/2
        strands.append(strand(f"s{i}", f, 1.0, .50-.19*back+rn.uniform(-.055, .055), .0185, (C1, C2, C1, C3)[i % 4]))
    for i in range(n-1):
        f = (i+.5)/(n-1); back = (1-math.cos(math.radians(ang(f, 1))))/2
        strands.append(strand(f"u{i}", f, .93, .54-.18*back+rn.uniform(-.05, .05), .0165, CD if i % 3 == 0 else C2))
    rows = []
    for i, (t, c) in enumerate(((.37, CD), (.415, "#d8b27a"), (.67, CD), (.715, "#d8b27a"))):
        rows.append(spl(f"row{i}", [(*path(ang(j/20, t), t, 1.050, .40), .0145) for j in range(21)], c, 0))
    fur = []
    for i in range(20):
        a = 360*(i+.5)/20; p = path(a, .085, 1.12)
        fur.append(ball(f"collar{i}", R(p), [.085, .072, .085], FUR if i % 3 else FUR2, blend=.012))
        fur.append(ball(f"lock{i}", R(path(a+5, .15, 1.13)), [.040, .075, .040], FUR2 if i % 3 else FUR, blend=.008))
    fur.append(spl("trim", [(*path(ang(0, t), t, 1.03, .48), .027) for t in (.1, .28, .45, .62, .80, .96)], FUR)); fur.append(spl("trim_r", [(*path(ang(1, t), t, 1.03, .48), .027) for t in (.1, .28, .45, .62, .80, .96)], FUR))
    ties = [spl("tie", [(*path(ang(1, .24), .24, 1.06), .014), (0, .985, .145, .013)], "#d8b27a"), spl("tie_b", [(*path(ang(0, .24), .24, 1.06), .014), (0, .985, .145, .013)], "#d8b27a"), ball("knot", [0, .985, .145], [.046, .040, .040], "#d8b27a"),
            spl("tail", [(0, .985, .145, .013), (.035, .90, .165, .012), (.03, .83, .175, .012)], "#d8b27a"), spl("tail2", [(0, .985, .145, .013), (-.03, .91, .17, .012), (-.045, .86, .175, .012)], "#d8b27a")]
    t = tags("cloak", ["cedar bark cape", "cape", "bark clothing", "woven cape", "shawl", "mannequin"], {"Wood": M("wood"), "Cloth": M("bark"), "Fur": M("fur"), "Rope": M("rope")}, setting=["village", "home"])
    return ("An open-fronted cape of long shredded cedar bark strands in two depths hung over the shoulders of a T stand, held by twined rows, with a fur collar, fur-edged front, a neck tie and an uneven hem longer at the back.", t,
            [L("Wood", stand, .7), L("Cloth", strands+rows, .9), L("Fur", fur, .95), L("Rope", ties, .85)])


@design("celtic/props/statues/salmon_knowledge")
def salmon():
    ST, STD, FISH, FD, FL, MOSS, NUT = "#6f6e68", "#3f3e39", "#c2bba6", "#4f4b40", "#d8d1bb", "#6d7f3c", "#a87a44"
    zf = .165
    def chop(n, x, y, nx, ny, nz=0):
        nrm = V(nx, ny, nz)/np.linalg.norm(V(nx, ny, nz)); return box(n, R(V(x, y, 0 if not nz else nz*.19)+nrm*1.5), [3, 3, 3], ST, mode="sub", rotate=aim(nrm))
    slab = [box("core", [0, .54, -.005], [.94, 1.12, .37], ST, round=.22), chop("top_l", -.30, .97, -.55, 1), chop("top_r", .23, 1.0, .8, 1), chop("top", 0, 1.06, -.10, 1),
            chop("left_hi", -.425, .68, -1, .10), chop("left_lo", -.42, .25, -1, -.16), chop("right_hi", .41, .74, 1, .20), chop("right_lo", .445, .30, 1, -.07),
            chop("back_a", -.15, .72, -.5, .15, -1), chop("back_b", .2, .4, .45, -.1, -1), chop("back_c", 0, .9, .05, .7, -1), chop("back_d", 0, .2, -.15, -.2, -1),
            box("face", [0, .5, zf+.5], [2, 2, 1], ST, mode="sub"), floor(ST, 4)]
    cx, cy, Rr = -.01, .535, .225
    def P(a, dr=0): return (cx+(Rr+dr)*math.cos(math.radians(a)), cy+(Rr+dr)*math.sin(math.radians(a)))
    angs = [62, 90, 125, 165, 205, 245, 280, 310, 332]; rads = [.092, .104, .108, .100, .086, .068, .048, .032, .027]
    body = [spl("body", [(*P(a), zf, r) for a, r in zip(angs, rads)], FISH)]
    hp = P(62); ang = 62-90     # head frame: +x forward (clockwise), +y towards the back
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def H(x, y): return (hp[0]+x*ca-y*sa, hp[1]+x*sa+y*ca)
    def hspl(n, pts, c, blend=0, **k): return spl(n, [(*H(x, y), zf, r) for x, y, r in pts], c, blend, **k)
    body += [hspl("skull", [(-.03, .0, .090), (.055, .004, .070), (.115, .006, .044), (.165, .004, .024)], FISH, .02),
             hspl("kype", [(-.01, -.052, .038), (.07, -.052, .027), (.135, -.050, .019), (.175, -.040, .017), (.186, -.012, .012)], FISH, .006),
             box("relief", [0, .5, zf], [2, 2, .104], FISH, mode="intersect", blend=.03)]
    zt = zf+.052
    def line(n, pts, c=FD, r=.0105, sink=.0085): return spl(n, [(x, y, zt+r-sink, r) for x, y in pts], c, mode="sub")
    grooves = [line("mouth", [H(.20, -.020), H(.15, -.028), H(.09, -.027), H(.035, -.018)], r=.012, sink=.014),
               line("gill", [H(-.005, .075), H(-.048, .045), H(-.064, -.002), H(-.050, -.050), H(-.008, -.078)], r=.014, sink=.015),
               line("cheek", [H(.012, .048), H(-.016, .022), H(-.022, -.012), H(-.004, -.040)], r=.010, sink=.006),
               line("lateral", [P(a, .004) for a in (100, 140, 180, 220, 260, 295, 320)], r=.010, sink=.006)]
    k = 0
    for i, a in enumerate(range(104, 300, 17)):
        w = float(np.interp(a, angs, rads))
        for f in ((-.56, 0.0, .56) if i % 2 == 0 else (-.29, .29)):
            if abs(f) < .01 and i % 2 == 0: continue
            dr = f*w; h_ = w*.25; u = 5.5*.225/(.225+dr)
            grooves.append(line(f"scale{k}", [P(a-u*.2, dr+h_), P(a+u*.8, dr+h_*.6), P(a+u*1.1, dr), P(a+u*.8, dr-h_*.6), P(a-u*.2, dr-h_)], r=.0095, sink=.0065)); k += 1
    ex, ey = H(.062, .022)
    eye = [cyl("eye_ring", [ex, ey, zt-.002], .030, .022, FL, axis="z", round=.5), cyl("eye_in", [ex, ey, zt+.012], .020, .016, FD, axis="z", mode="sub"), ball("pupil", [ex, ey, zt+.001], [.024, .024, .022], FD)]
    def fin(n, pts, rays, t=.066):
        kids = [prism(f"web{i}", tri, t, FL) for i, tri in enumerate(pts)]
        kids = [dict(x, at=[x.get("at", [0, 0, 0])[0], x.get("at", [0, 0, 0])[1], zf]) for x in kids]
        for i, (p, q) in enumerate(rays): kids.append(spl(f"ray{i}", [(*p, zf+t/2+.004, .010), (*q, zf+t/2+.004, .010)], FD, mode="sub"))
        return grp(n, kids)
    def F(n, a0, a1, dr, tip_a, tip_dr):
        q = [P(a0, dr), P(a1, dr), P(tip_a, tip_dr)]
        return fin(n, [q], [(P(a0+(a1-a0)*f, dr*1.08 if dr > 0 else dr*1.08), P(tip_a+(f-.5)*3, tip_dr+(-.022 if tip_dr > 0 else .022))) for f in (.45,)])
    fins = [F("dorsal", 128, 170, .070, 170, .205), F("adipose", 258, 280, .030, 286, .110), F("pectoral", 76, 108, -.060, 126, -.180), F("pelvic", 164, 194, -.066, 212, -.170), F("anal", 244, 272, -.034, 288, -.140)]
    T0 = P(329); up_ = P(356, .175); mid = P(352, .004); low = P(358, -.150); a_ = P(326, .034); b_ = P(326, -.034)
    fins.append(fin("tail", [[a_, up_, mid], [a_, mid, b_], [b_, mid, low]], [(P(334, .016), P(351, .125)), (P(334, -.016), P(352, -.108))]))
    deco = []
    def carve(n, pts, r=.013, sink=.012): deco.append(spl(n, [(x, y, zf+r-sink, r) for x, y in pts], STD, mode="sub"))
    for n, (x, y, hand, a0) in enumerate(((-.300, .880, 1, -30), (.300, .855, -1, 210), (-.295, .165, -1, 40), (.295, .165, 1, 140))):
        carve(f"spiral{n}", spiral(x, y, .085, .010, 2.0, a0, hand, 12))
    carve("top_wave", [(-.165, .935), (-.082, .975), (0, .940), (.082, .975), (.165, .930)])
    carve("base_line", [(-.165, .120), (-.08, .155), (0, .115), (.08, .155), (.165, .120)])
    nuts = []
    for i, (x, y) in enumerate(((-.01, .560), (-.052, .495), (.032, .495))):
        nuts += [ball(f"nut{i}", [x, y, zf+.004], [.064, .074, .050], NUT), ball(f"husk{i}", [x, y+.030, zf+.008], [.070, .034, .052], FD)]
    nuts.append(spl("twig", [(-.052, .525, zf+.004, .012), (-.01, .605, zf+.004, .012), (.032, .525, zf+.004, .012)], FD))
    moss = [ball(f"moss{i}", [x, y, z], s, MOSS) for i, (x, y, z, s) in enumerate(((-.36, .035, .12, [.20, .10, .16]), (-.23, .02, .17, [.14, .07, .10]), (.35, .03, .10, [.18, .09, .17]), (.38, .02, -.08, [.16, .08, .18]), (-.31, .03, -.14, [.20, .08, .14])))]
    moss.append(floor(MOSS, 4))
    return ("Mass: a thick rough stone with one flat dressed front. Added in low relief: a salmon curled head-first, with hooked lower jaw, gill cover, eye, scales, dorsal, adipose, pectoral, pelvic and anal fins and a broad forked tail; hazelnuts inside the curl. Cut: corner spirals and border lines.",
            tags("statue", ["salmon of knowledge", "carved stone", "fish carving", "salmon", "standing stone", "relief"], {"Stone": M("granite", finish=["carved"]), "Stone_relief": M("granite", finish=["carved"]), "Moss": M("moss")}, depicts="salmon", setting=["forest", "shrine"]),
            [L("Stone", slab+deco, .9), L("Stone_relief", [grp("fish", body+grooves), *eye, *fins, *nuts], .75), L("Moss", moss, .95)])


# ================================================================ Part 2: Korea
from kr01 import nspline, turned


def K(is_, aka, mats, mount="ground", **k): return tags(is_, aka, mats, mount=mount, **k)
GRAN, GRAN2, GRAN3, GMOSS = "#a5a39a", "#8f8d84", "#77766e", "#6f7f3a"


@design(KO+"statues/statue_guardian_official")
def official():
    C, D, E = "#a9a79d", "#7f7d74", "#55544e"
    base = [box("plinth", [0, .09, 0], [.92, .18, .72], GRAN2, round=.04), box("step", [0, .22, 0], [.76, .10, .58], C, round=.05),
            box("band", [0, .12, 0], [.93, .02, .73], E, mode="seam", blend=.012)]
    body = [box("robe", [0, .75, 0], [.66, .98, .46], C, round=.42, cone=.10), box("torso", [0, 1.30, -.01], [.66, .44, .42], C, round=.60, blend=.07),
            box("hem", [0, .31, 0], [.70, .09, .50], C, round=.25),
            box("fold_f", [.11, .62, .25], [.022, .70, .07], D, mode="sub", round=.5, rotate=[0, 0, 3], mirror="x"),
            box("fold_b", [.12, .80, -.25], [.022, .9, .07], D, mode="sub", round=.5, mirror="x"),
            box("sash", [0, .99, 0], [.8, .03, .6], D, mode="seam", blend=.022), box("sash2", [0, 1.06, 0], [.8, .03, .6], D, mode="seam", blend=.022)]
    arms = [spl("arm", [(.30, 1.40, -.02, .115), (.36, 1.18, .02, .12), (.29, 1.07, .18, .105), (.09, 1.20, .27, .068)], C, .035, mirror="x"),
            spl("sleeve", [(.34, 1.17, .05, .09), (.25, .96, .20, .085), (.17, .78, .22, .045)], C, .06, mirror="x"),
            box("cuff", [.135, 1.19, .265], [.04, .17, .17], D, mode="seam", blend=.016, rotate=[0, 0, -18], mirror="x")]
    hands = [ball("hand", [.058, 1.215, .285], [.11, .12, .11], C, mirror="x"),
             box("fingers", [.03, 1.215, .345], [.09, .012, .04], D, mode="sub", mirror="x", repeat=lin(1, 3, 1, 0, .034, 0))]
    tablet = [box("hol", [0, 1.335, .315], [.11, .50, .045], "#bdbbb0", round=.12, rotate=[-4, 0, 0])]
    head = [cyl("neck", [0, 1.52, 0], .105, .12, C), ball("skull", [0, 1.69, 0], [.34, .40, .33], C),
            box("jaw", [0, 1.61, .045], [.26, .16, .24], C, round=.7, blend=.04),
            box("brow", [0, 1.745, .155], [.25, .035, .05], C, round=.7, blend=.015),
            ball("socket", [.066, 1.712, .162], [.085, .042, .05], D, mode="sub", mirror="x", blend=.008),
            ball("lid", [.066, 1.708, .137], [.07, .032, .035], C, mirror="x"), box("lid_line", [.066, 1.705, .158], [.064, .008, .02], E, mode="sub", mirror="x"),
            spl("nose", [(0, 1.74, .158, .019), (0, 1.66, .190, .028)], C, .012),
            ball("nostril_wing", [.024, 1.654, .172], [.036, .030, .034], C, blend=.008, mirror="x"),
            box("mouth", [0, 1.608, .168], [.10, .012, .05], E, mode="sub", round=.5),
            ball("lip", [0, 1.590, .148], [.085, .028, .045], C, blend=.008),
            spl("moustache", [(.012, 1.625, .172, .012), (.075, 1.600, .152, .011), (.095, 1.56, .135, .010)], D, mirror="x"),
            spl("beard", [(0, 1.56, .148, .040), (0, 1.49, .175, .032), (0, 1.41, .200, .012)], D, .01),
            ball("ear", [.172, 1.685, .0], [.055, .12, .07], C, mirror="x"), ball("ear_in", [.198, 1.688, .012], [.03, .06, .03], D, mode="sub", mirror="x")]
    hat = [cyl("hat_band", [0, 1.855, -.01], .185, .085, D, round=.15), box("band_line", [0, 1.855, -.01], [.6, .014, .6], E, mode="seam", blend=.01),
           box("crown", [0, 1.96, -.02], [.30, .18, .27], C, round=.45, cone=-.05),
           box("front_plate", [0, 1.95, .12], [.17, .20, .045], C, round=.25), box("ridge", [0, 1.955, .148], [.018, .17, .03], D, repeat=lin(3, 1, 1, .045)),
           box("back_wall", [0, 2.02, -.09], [.30, .20, .09], D, round=.3),
           cyl("pin", [0, 1.93, -.02], .022, .50, D, axis="x", round=.3), ball("pin_end", [.25, 1.93, -.02], [.06, .06, .06], D, mirror="x")]
    moss = [ball("m_shoulder", [.27, 1.47, -.05], [.20, .075, .22], GMOSS, blend=.02), ball("m_shoulder2", [.20, 1.49, -.10], [.15, .08, .14], GMOSS, blend=.04),
            ball("m_hat", [-.07, 2.105, -.09], [.17, .06, .12], GMOSS), ball("m_base", [-.34, .185, .24], [.30, .09, .22], GMOSS), ball("m_base2", [.38, .06, .31], [.22, .13, .16], GMOSS),
            ball("m_hem", [.24, .33, .20], [.20, .10, .12], GMOSS), ball("m_back", [-.12, .55, -.22], [.20, .30, .07], GMOSS)]
    t = K("statue", ["stone official", "tomb guardian", "munin seok", "stone scholar", "guardian statue", "tomb statue"], {"Stone": M("granite", finish=["carved"]), "Moss": M("moss")}, depicts="court_official", setting=["shrine", "graveyard"])
    return ("A Korean tomb official in granite: blocky robed body on a two-step plinth, wide sleeves meeting at the chest, both hands holding a tall tablet, a calm carved face with beard, a court hat with ribbed front and side pins; patches of moss.", t,
            [L("Stone", base+body+arms+hands+tablet+head+hat, .92), L("Moss", moss, .98)])


@design(KO+"monuments/totem_sotdae_birds")
def sotdae():
    W1, W2, W3, BEAK, ROPE = "#8a6440", "#a57c4e", "#5e4029", "#c9953f", "#cdb06a"
    poles, ducks, ties = [], [], []
    for i, (x, z, h, yaw, lean, col) in enumerate(((0, 0, 3.55, 20, 0, W2), (-.62, -.18, 2.85, -150, 2.5, W1), (.60, .12, 2.35, -25, -3, W1))):
        top = V(x-math.sin(math.radians(lean))*h, h, z)
        poles.append(spl(f"pole{i}", [(x, .0, z, .075), ((x+top[0])/2+.025, h*.45, z-.015, .060), (top[0], h, z, .048)], col))
        c = W2 if i != 1 else W1
        body = [ball("body", [-.02, .20, 0], [.56, .27, .26], c), ball("breast", [.13, .21, 0], [.28, .28, .24], c, blend=.05),
                spl("tail", [(-.22, .23, 0, .085), (-.37, .30, 0, .045), (-.47, .38, 0, .018)], c, .03),
                spl("neck", [(.17, .25, 0, .085), (.26, .38, 0, .050), (.23, .50, 0, .045), (.28, .57, 0, .050)], W3, .025),
                ball("head", [.31, .585, 0], [.15, .11, .11], W3, blend=.02),
                spl("beak", [(.36, .575, 0, .034), (.45, .555, 0, .025), (.51, .538, 0, .019)], BEAK),
                ball("eye", [.33, .605, .052], [.032, .032, .022], "#1c140e", mirror="z"),
                spl("wing_cut", [(.08, .29, .135, .014), (-.08, .24, .142, .014), (-.26, .26, .09, .012)], W3, mode="sub", mirror="z"),
                spl("wing_cut2", [(.02, .22, .140, .012), (-.12, .18, .132, .012), (-.24, .22, .09, .011)], W3, mode="sub", mirror="z"),
                box("saddle", [.0, .075, 0], [.12, .09, .12], W3, round=.2)]
        ducks.append(grp(f"duck{i}", body, at=R(top+V(0, -.03, 0)), rotate=[0, yaw, 0]))
        ties.append(grp(f"rope{i}", [cyl("turn", [0, 0, 0], .080, .05, ROPE, round=.5)], at=R(V(x, 0, z)*.2+top*.8+V(.008, 0, 0)), repeat=lin(1, 3, 1, 0, .052, 0)))
    rn = random.Random(8); stones = []
    for i, (x, z, s) in enumerate(((0, .20, .30), (.24, -.08, .28), (-.22, .14, .26), (-.16, -.16, .28), (-.62, .02, .30), (-.80, -.30, .25), (-.48, -.34, .24), (.62, .30, .27), (.72, .02, .27), (.46, -.06, .23), (.05, -.24, .24), (-.40, -.05, .22), (.30, .20, .22))):
        stones.append(chunk(f"stone{i}", (x, s*.32, z), (s*1.15, s*.8, s), rn.choice([GRAN, GRAN2, GRAN3]), rn, cuts=6, rot=rn.uniform(0, 180)))
    mound = [ball("mound", [0, 0, -.02], [1.85, .22, .90], "#66543a"), floor("#66543a")]
    t = K("totem", ["sotdae", "bird pole", "duck pole", "village guardian poles", "spirit poles", "wooden ducks"], {"Wood": M("log"), "Wood_birds": M("wood", finish=["carved"]), "Rope": M("straw"), "Stone": M("stone"), "Earth": M("earth")}, depicts="duck", setting=["village"])
    return ("Three slim, slightly crooked poles of different heights, each topped by a carved wooden duck with S-neck and grooved wings facing its own way, bound with straw rope, footed in a heap of field stones.", t,
            [L("Wood", poles, .85), L("Wood_birds", ducks, .75), L("Rope", ties, .95), L("Stone", stones, .92), L("Earth", mound, .98)])


@design(KO+"workshop/shop_potter_kiln")
def kiln():
    CL, CL2, CL3, BR, BR2, DARK, EARTH = "#b9814f", "#a36c40", "#c99562", "#8e4f34", "#6f3b27", "#221813", "#7d6848"
    xs = [1.62, .52, -.58, -1.68]; base = [.14, .42, .70, .98]
    earth = [box(f"terrace{i}", [x, base[i]/2, 0], [1.14, base[i], 1.72], EARTH, round=.06) for i, x in enumerate(xs)]
    earth += [box("apron", [2.42, .06, .0], [.62, .12, 1.30], EARTH, round=.3), box("end", [-2.42, .50, 0], [.42, 1.0, 1.4], EARTH, round=.15)]
    earth += [box(f"kerb{i}{j}", [x-.38+.38*j, base[i]-.05, .86], [.34, .13, .14], (GRAN2, GRAN3, GRAN)[(i+j) % 3], round=.35) for i, x in enumerate(xs) for j in range(3)]
    domes, ribs, doors = [], [], []
    for i, x in enumerate(xs):
        y = base[i]; c = (CL, CL2)[i % 2]
        domes.append(grp(f"chamber{i}", [ball("dome", [0, 0, 0], [1.24, 1.42, 1.40], c),
                                        box("above_ground", [0, .75, 0], [1.6, 1.5, 1.8], c, mode="intersect"),
                                        box("side_door", [.02, .17, .65], [.34, .38, .34], DARK, mode="sub"), cyl("side_arch", [.02, .36, .65], .17, .34, DARK, axis="z", mode="sub"),
                                        ball("spy", [-.30, .42, .50], [.11, .11, .24], DARK, mode="sub")], at=[x, y, -.04]))
        doors.append(grp(f"door{i}", [grp("arch", [cyl("o", [0, .36, 0], .25, .12, BR, axis="z"), cyl("i", [0, .36, 0], .168, .3, BR, axis="z", mode="sub"), box("half", [0, .50, 0], [.6, .28, .3], BR, mode="intersect"),
                                                  box("joint", [0, .36, 0], [.6, .014, .3], BR2, mode="seam", blend=.01, repeat=rad(4, .001, "z"))]),
                                    box("jamb", [.21, .19, 0], [.085, .36, .12], BR, mirror="x"), box("jamb_line", [.21, .19, 0], [.12, .014, .2], BR2, mode="sub", mirror="x", repeat=lin(1, 3, 1, 0, .10, 0)),
                                    box("sill", [0, .03, .01], [.54, .065, .16], BR2)], at=[x+.02, y, .66]))
        ribs.append(grp(f"rib{i}", [ball("o", [0, 0, 0], [1.29, 1.47, 1.45], CL3), ball("i", [0, 0, 0], [1.18, 1.36, 1.34], CL3, mode="sub"),
                                     box("slice", [0, .75, 0], [.10, 1.5, 2], CL3, mode="intersect")], at=[x-.55, y, -.04]))
    fire = [grp("firebox", [ball("dome", [0, 0, 0], [.90, 1.12, 1.10], CL2), box("above", [0, .6, 0], [1.2, 1.2, 1.4], CL2, mode="intersect"), box("face", [.62, .4, 0], [.5, 1.6, 1.6], CL2, mode="sub"),
                            box("mouth", [.30, .12, 0], [.55, .26, .34], DARK, mode="sub"), cyl("mouth_top", [.30, .25, 0], .17, .55, DARK, axis="x", mode="sub")], at=[2.16, .12, 0])]
    mouth = [grp("mouth_arch", [grp("arch", [cyl("o", [0, .25, 0], .27, .13, BR, axis="x"), cyl("i", [0, .25, 0], .17, .3, BR, axis="x", mode="sub"), box("half", [0, .42, 0], [.3, .34, .7], BR, mode="intersect"),
                                             box("joint", [0, .25, 0], [.3, .014, .7], BR2, mode="seam", blend=.01, repeat=rad(4, .001, "x"))]),
                               box("jamb", [0, .12, .22], [.13, .25, .095], BR, mirror="z")], at=[2.42, .12, 0])]
    chim = [grp("chimney", [lathe("stack", [0, 0, 0], [[.24, .9], [.22, 1.35], [.17, 1.95], [.155, 2.22]], BR), cyl("collar", [0, 2.22, 0], .20, .09, BR2), cyl("flue", [0, 2.2, 0], .10, .5, DARK, mode="sub"),
                            box("course", [0, 1.6, 0], [.7, .018, .7], BR2, mode="seam", blend=.016, repeat=lin(1, 7, 1, 0, .16, 0))], at=[-2.42, 0, -.12])]
    t = K("kiln", ["climbing kiln", "pottery kiln", "noborigama", "dragon kiln", "potter's oven", "pottery workshop"], {"Earth": M("earth"), "Clay": M("clay", hollow=True), "Brick": M("brick")},
          sockets={"flame": {"for": "fire", "at": [2.30, .14, 0], "size": .28}, "smoke": {"for": "smoke", "at": [-2.42, 2.27, -.12], "size": .2}}, setting=["village", "workshop"])
    return ("A climbing kiln: four clay chamber domes stepping up earth terraces, ribs between them, a brick-arched side door in each, a fire box with an arched mouth at the foot and a brick chimney at the top. Unlit: fire and smoke sockets.", t,
            [L("Earth", earth, .98), L("Clay", domes+fire+ribs, .92), L("Brick", doors+mouth+chim, .85)])


@design(KO+"garden/stand_jars_jangdokdae")
def jangdok():
    base = [box("fill", [0, .12, 0], [2.60, .24, 2.06], GRAN3, round=.02)]
    rn = random.Random(12)
    def course(n, y, h, W, D):
        out = []
        for side, (ln, fixed, axis) in enumerate(((W, D/2, "x"), (W, -D/2, "x"), (D, W/2, "z"), (D, -W/2, "z"))):
            cuts = [-ln/2]
            while cuts[-1] < ln/2-.45: cuts.append(cuts[-1]+rn.uniform(.32, .52))
            cuts.append(ln/2)
            for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
                m = (a+b)/2; w = b-a-.018; c = (GRAN, GRAN2, "#99978d")[(i+side) % 3]
                at = [m, y, fixed] if axis == "x" else [fixed, y, m]; sz = [w, h-.012, .17] if axis == "x" else [.17, h-.012, w]
                out.append(box(f"{n}{side}_{i}", at, sz, c, round=.22))
        return out
    base += course("lo", .065, .13, 2.64, 2.10)+course("hi", .19, .12, 2.58, 2.04)
    base += [box(f"flag{i}{j}", [-.90+.60*i+(.07 if j % 2 else -.07), .25, -.72+.48*j], [.57, .05, .45], (GRAN, "#99978d", "#b0aea4")[(i+j) % 3], round=.12) for i in range(4) for j in range(4)]
    base += [box("step", [0, .065, 1.20], [.70, .13, .30], GRAN, round=.2)]
    moss = [ball(f"moss{i}", [x, y, z], d, GMOSS) for i, (x, y, z, d) in enumerate(((-1.28, .04, .90, [.24, .12, .22]), (1.20, .03, 1.05, [.34, .09, .14]), (1.30, .05, -.70, [.14, .14, .30]), (-.80, .03, -1.06, [.40, .08, .14])))]
    moss.append(floor(GMOSS))
    t = K("terrace", ["jangdokdae", "jar terrace", "onggi terrace", "stone platform", "jar stand"], {"Stone": M("granite"), "Moss": M("moss")}, setting=["village", "home"])
    return ("The bare stone terrace for onggi jars: a low platform faced with two courses of dressed stones, paved with flags, a step in front and a little moss. The jars are assets of their own.", t,
            [L("Stone", base, .92), L("Moss", moss, .98)])


# ---------------------------------------------------------------- trees
def needle_pad(n, at, rx, rz, c, c2, rn):
    """A flat cloud of pine needles: several small tufted clumps side by side with gaps."""
    spots = [(0, .03, 0, 1.0)]+[(rx*.70*math.cos(a), rn.uniform(-.04, .02), rz*.70*math.sin(a), rn.uniform(.70, .90)) for a in (math.radians(j*90+45+rn.uniform(-15, 15)) for j in range(4))]
    out = []
    for j, (x, y, z, s) in enumerate(spots):
        r = min(rx, rz)*.60*s; col = (c, c2)[j % 2]
        out.append(grp(f"{n}_{j}", [ball("heart", [0, 0, 0], [r*1.55, r*.66, r*1.55], col),
                                    ball("needles", [0, 0, 0], [r*.32, r*.34, r*.80], col, rotate=[-6, 0, 0], repeat=rad(9, r*.70)),
                                    ball("top", [0, r*.24, 0], [r*.32, r*.32, r*.68], "#6f9440" if j % 3 == 0 else c2, rotate=[-22, 14, 0], repeat=rad(5, r*.40))],
                       at=R(V(*at)+V(x, y, z)), rotate=[round(rn.uniform(-7, 7), 1), round(rn.uniform(0, 90), 1), round(rn.uniform(-7, 7), 1)]))
    return out


@design(KO+"plants/tree_pine_twisted")
def pine():
    BK, BKD, G1, G2 = "#b4633a", "#7a3f27", "#3f6631", "#527a35"
    rn = random.Random(31)
    trunk = [spl("bole", [(0, 0, 0, .27), (-.04, .35, .02, .20), (-.38, .95, .05, .175), (-.20, 1.60, -.02, .16), (.42, 2.10, -.05, .14), (.48, 2.75, .05, .125), (-.05, 3.20, .05, .10), (-.12, 3.75, 0, .075), (.12, 4.05, 0, .05)], BK, .06)]
    for i, a in enumerate((15, 130, 250)):
        a = math.radians(a); h = V(math.sin(a), 0, math.cos(a))
        trunk.append(spl(f"root{i}", [(*(h*.08+V(0, .30, 0)), .14), (*(h*.38+V(0, .08, 0)), .09), (*(h*.66+V(0, .02, 0)), .04)], BKD, .08))
    br = [[(-.33, 1.05, .04, .10), (-.95, 1.45, .15, .075), (-1.55, 1.55, .20, .05)],
          [(.33, 2.05, -.05, .095), (.95, 2.20, .10, .07), (1.55, 2.50, .15, .045)],
          [(.42, 2.75, .04, .085), (-.10, 2.75, -.65, .06), (-.55, 3.05, -.90, .045)],
          [(.05, 3.12, .05, .08), (-.70, 3.20, .35, .055), (-1.20, 3.55, .45, .04)],
          [(-.08, 3.40, .03, .07), (.55, 3.65, .30, .05), (.95, 3.75, .35, .035)],
          [(-.20, 1.60, -.02, .08), (.05, 1.85, .60, .055), (.35, 2.00, .95, .04)]]
    for i, p in enumerate(br): trunk.append(spl(f"limb{i}", p, BK, .04))
    trunk.append(spl("stub", [(-.38, .95, .05, .10), (-.20, 1.10, .30, .06), (-.14, 1.22, .38, .04)], BKD, .03))
    furrows = [spl(f"furrow{i}", [(x+dx, y, z+dz, .020) for x, y, z, dx, dz in p], BKD, mode="sub") for i, p in enumerate((
        [(-.04, .35, .02, .05, .20), (-.38, .95, .05, -.02, .175), (-.20, 1.60, -.02, .08, .15)],
        [(-.38, .95, .05, -.175, -.03), (-.20, 1.60, -.02, -.15, .06), (.42, 2.10, -.05, -.07, .12)],
        [(.42, 2.10, -.05, .14, .04), (.48, 2.75, .05, .12, .05), (-.05, 3.20, .05, .03, .10)]))]
    pads = [((-1.57, 1.61, .21), .55, .45), ((1.57, 2.56, .16), .58, .48), ((-.57, 3.11, -.91), .55, .45), ((-1.21, 3.61, .41), .52, .42), ((.96, 3.81, .35), .55, .45), ((.36, 2.06, .96), .45, .38), ((.12, 4.10, .0), .72, .60)]
    crown = []
    for i, (p, rx, rz) in enumerate(pads): crown += needle_pad(f"pad{i}", p, rx, rz, G1, G2, rn)
    t = K("tree", ["pine tree", "twisted pine", "red pine", "korean pine", "bonsai pine", "sonamu"], {"Bark": M("pine"), "Leaf": M("leaf")}, setting=["forest", "garden"])
    return ("An old red pine: an S-bent orange trunk with dark furrows on three spreading roots, forking into crooked limbs, each carrying a flat cloud-like pad built of several small needle tufts with gaps.", t,
            [L("Bark", trunk+furrows+[floor(BK)], .93), L("Leaf", crown, .75)])


@design(KO+"plants/tree_plum_blossom")
def plum():
    BK, BKD, P1, P2, P3, HEART = "#4a3630", "#2e211e", "#f2a9bd", "#f8d3dc", "#e07b9a", "#f0c23a"
    rn = random.Random(9)
    wood, tips = [], []
    def chain(n, pts, rs):
        for i in range(len(pts)-1): wood.append(spl(f"{n}{i}", [(*pts[i], rs[i]), (*pts[i+1], rs[i+1])], BK, .012))
    mains = [("bole", [(0, 0, 0), (.10, .45, .02), (-.08, .80, 0), (.04, 1.10, -.02)], [.24, .17, .155, .14]),
             ("a", [(.04, 1.10, -.02), (-.45, 1.38, .08), (-.55, 1.85, .10), (-1.05, 2.10, .18), (-1.30, 2.55, .15)], [.11, .085, .068, .045, .02]),
             ("b", [(.04, 1.10, -.02), (.50, 1.45, -.05), (.52, 1.95, -.15), (.98, 2.22, -.12), (1.12, 2.68, -.20)], [.11, .082, .064, .045, .02]),
             ("c", [(.04, 1.10, -.02), (.00, 1.70, .10), (.22, 2.05, .25), (.08, 2.55, .22), (.25, 2.95, .25)], [.10, .08, .062, .042, .02]),
             ("d", [(-.08, .80, 0), (-.05, 1.20, -.48), (-.35, 1.70, -.62), (-.28, 2.20, -.82)], [.085, .06, .042, .02]),
             ("e", [(.10, .45, .02), (.42, .80, .35), (.90, .98, .48), (1.12, 1.35, .60)], [.085, .06, .04, .018])]
    for n, pts, rs in mains: chain(n, pts, rs)
    d = {n: pts for n, pts, _ in mains}
    twigs = [(d["a"][1], (-.98, 1.50, .25)), (d["a"][2], (-.25, 2.30, .12)), (d["a"][3], (-1.58, 2.10, .05)), (d["a"][3], (-.90, 2.52, .38)), (d["b"][1], (1.08, 1.50, .15)), (d["b"][2], (.20, 2.42, -.35)),
             (d["b"][3], (1.52, 2.28, .08)), (d["b"][3], (.72, 2.62, -.05)), (d["c"][1], (-.30, 2.02, .42)), (d["c"][2], (.68, 2.38, .45)), (d["c"][3], (-.28, 2.85, .12)), (d["d"][2], (-.78, 1.95, -.70)), (d["d"][1], (.40, 1.55, -.68)), (d["e"][2], (1.40, .95, .62))]
    for i, (a, b) in enumerate(twigs):
        mid = (V(*a)+V(*b))/2+V(rn.uniform(-.08, .08), rn.uniform(-.02, .14), rn.uniform(-.08, .08))
        chain(f"twig{i}_", [a, R(mid), b], [.034, .024, .016]); tips += [V(*b), mid]
    for n, pts, _ in mains[1:]: tips += [V(*pts[-1]), V(*pts[-2]), (V(*pts[-1])+V(*pts[-2]))/2]
    flowers, hearts, buds, stems = [], [], [], []
    k = 0
    for i, p in enumerate(tips):
        for j in range(2 if i % 2 else 1):
            q = p+(V(rn.uniform(-.04, .04), rn.uniform(.0, .045), rn.uniform(.0, .04)) if j else V(rn.uniform(-.03, .03), rn.uniform(-.015, .035), rn.uniform(-.035, .0)))
            az = rn.uniform(-55, 55)+(180 if q[2] < -.2 else 0); el = rn.uniform(20, 70); s = rn.uniform(.85, 1.15)
            s *= 1.12
            flowers.append(grp(f"fl{k}", [ball("petal", [0, 0, 0], [.082*s, .030*s, .082*s], (P1, P2, P1, P3)[k % 4], repeat=rad(5, .050*s)), ball("c", [0, .016, 0], [.044*s, .034*s, .044*s], HEART)], at=R(q), rotate=[el, az, 0])); k += 1
        for j in range(1):
            q = p+V(rn.uniform(-.13, .13), rn.uniform(-.10, .10), rn.uniform(-.10, .10))
            stems.append(spl(f"stem{i}_{j}", [(*p, .017), (*q, .016)], BKD)); buds.append(ball(f"bud{i}_{j}", R(q), [.060, .066, .060], P3 if j else P1))
    roots = [spl(f"root{i}", [(0, .22, 0, .12), (x*.6, .06, z*.6, .075), (x, .015, z, .035)], BK, .06) for i, (x, z) in enumerate(((.45, .18), (-.42, .25), (-.05, -.48)))]
    t = K("tree", ["plum tree", "plum blossom", "blossom tree", "maehwa", "apricot blossom", "flowering tree"], {"Bark": M("bark"), "Flower": M("flower"), "Flower_bud": M("flower")}, setting=["garden", "forest"])
    return ("A flowering plum: a short kinked dark trunk on three roots splitting into angular zigzag limbs and twigs, scattered with five-petalled pink blossoms with yellow hearts and small round buds.", t,
            [L("Bark", [grp("wood", wood+roots)]+stems+[floor(BK)], .93), L("Flower", flowers, .7), L("Flower_bud", buds, .7)])


@design(KO+"toys/swing_wooden")
def swing():
    W, WD, WL, ROPE, RD, BL, YE, CR = "#7a4a2c", "#4a2f20", "#b98d5a", "#d2b06a", "#b8362a", "#2f62a0", "#e2ac2c", "#e9e0c8"
    X, H = 1.15, 3.85
    poles = [spl("pole", [(X+.12, 0, 0, .12), (X, H*.5, 0, .095), (X-.02, H+.16, 0, .08)], W, mirror="x"),
             rod("brace_f", (X+.06, 1.15, .02), (X+.14, .04, .82), .065, WD, mirror="x"), rod("brace_b", (X+.06, 1.15, -.02), (X+.14, .04, -.82), .065, WD, mirror="x"),
             rod("foot", (X+.14, .055, -.95), (X+.14, .055, .95), .058, WD, mirror="x"),
             rod("beam", (-X-.38, H, 0), (X+.38, H, 0), .085, W, round=.25), rod("tie_beam", (-X, H-.36, 0), (X, H-.36, 0), .048, WD),
             rod("knee", (X-.04, H-.72, 0), (X-.42, H-.34, 0), .048, WD, mirror="x"), ball("cap", [X-.02, H+.20, 0], [.19, .13, .19], WD, mirror="x")]
    ropes = [spl("rope", [(.33, H, 0, .040), (.35, H*.55, .0, .040), (.33, .76, 0, .040)], ROPE, mirror="x"),
             grp("turns", [cyl("t", [0, 0, 0], .115, .065, ROPE, axis="x", round=.5)], at=[.33, H, 0], mirror="x", repeat=lin(2, 1, 1, .075)),
             ball("knot", [.33, .72, 0], [.12, .13, .12], ROPE, mirror="x"), spl("end", [(.33, .72, 0, .036), (.36, .55, .02, .026), (.37, .46, .02, .040)], ROPE, mirror="x")]
    board = [box("board", [0, .70, 0], [.96, .075, .30], WL, round=.2), box("plank_line", [0, .70, 0], [1.1, .2, .012], WD, mode="seam", blend=.012), box("notch", [.33, .70, .165], [.09, .2, .08], WD, mode="sub", mirror="x", round=.4)]
    def strip(n, x, c, ln, sw, w=.11):
        return grp(n, [box("over", [0, H+.005, 0], [w, .20, .21], c, round=.45),
                       spl("fall", [(0, H-.02, .10, .036), (sw*.3, H-ln*.45, .13, .044), (sw, H-ln, .11, .040)], c, .02),
                       spl("fall2", [(.045, H-.02, .10, .026), (.06+sw*.5, H-ln*.4, .125, .034), (.07+sw*1.3, H-ln*.78, .11, .030)], c, .02)], at=[x, 0, 0])
    cloth = [strip(f"cloth{i}", x, c, ln, sw) for i, (x, c, ln, sw) in enumerate(((-.90, RD, 1.25, -.07), (-.68, YE, .95, .03), (.66, BL, 1.10, -.03), (.90, RD, 1.40, .08), (-.08, CR, .50, -.05), (.10, BL, .62, .05)))]
    t = K("swing", ["geune", "rope swing", "tall swing", "village swing", "festival swing", "playground swing"], {"Wood": M("lumber"), "Rope": M("rope"), "Wood_board": M("lumber"), "Cloth": M("silk")},
          parts={"swing": {"layers": ["Wood_board", "Rope"], "joint": "hinge", "pivot": [0, H, 0], "axis": [1, 0, 0]}}, setting=["village"])
    return ("A tall festival swing: two tapered poles braced front and back on ground sills, a crossbar with tie beam and knees, two thick ropes down to a wide footboard, and coloured silk streamers tied over the crossbar.", t,
            [L("Wood", poles+[floor(W)], .8), L("Rope", ropes, .92), L("Wood_board", board, .7), L("Cloth", cloth, .6)])


@design(KO+"toys/board_yutnori")
def yut():
    CL, BORD, INK, RD, BL = "#e2d2a8", "#8e2f28", "#3a2a20", "#c2362a", "#2f5f9e"
    N, S_ = .42, .165
    mat = [box("cloth", [0, .008, 0], [N, .016, N], CL, round=.25), box("border", [0, .0155, 0], [N-.012, .006, N-.012], BORD), box("inner", [0, .0165, 0], [N-.056, .012, N-.056], CL),
           box("stitch", [0, .02, 0], [N-.064, .02, N-.064], "#b59a66", mode="seam", blend=.0025)]
    pts = []
    for i in range(6):
        v = -S_+2*S_*i/5
        pts += [(v, -S_), (v, S_)]
        if 0 < i < 5: pts += [(-S_, v), (S_, v)]
    diag = [(S_*f, S_*f) for f in (-.667, -.333, .333, .667)]+[(S_*f, -S_*f) for f in (-.667, -.333, .333, .667)]
    ink = []
    corners = [(-S_, -S_), (-S_, S_), (S_, -S_), (S_, S_), (0, 0)]
    for i, (x, z) in enumerate(pts+diag+[(0, 0)]):
        big = any(abs(x-a) < 1e-6 and abs(z-b) < 1e-6 for a, b in corners)
        ink.append(cyl(f"dot{i}", [x, .0232, z], .024 if big else .0130, .006, (BL if (x, z) == (0, 0) else RD) if big else INK, round=.2))
        if big: ink += [cyl(f"ring{i}", [x, .0262, z], .0155, .005, CL), cyl(f"core{i}", [x, .0277, z], .0085, .005, BL if (x, z) == (0, 0) else RD)]
    ink += [box("path_h", [0, .0230, S_], [2*S_, .003, .006], INK, mirror="z"), box("path_v", [S_, .0230, 0], [.006, .003, 2*S_], INK, mirror="x"),
            box("path_d", [0, .0229, 0], [2.83*S_, .003, .006], INK, rotate=[0, 45, 0]), box("path_d2", [0, .0229, 0], [2.83*S_, .003, .006], INK, rotate=[0, -45, 0])]
    t = K("game_board", ["yutnori", "yut board", "board game", "korean game", "game mat", "new year game"], {"Cloth": M("cloth"), "Cloth_paint": M("cloth", finish=["painted"])}, mount="surface", setting=["home"])
    return ("The yutnori board alone: a square cloth with a red border and the ring and two diagonals of stations painted on it, large ringed ones at the corners and centre. Sticks and pieces are assets of their own.", t,
            [L("Cloth", mat, .9), L("Cloth_paint", ink, .85)])


@design(KO+"instruments/drum_big_stand")
def drum():
    RD, RDD, GO, GOD, GR, BL, SK, CR, YE = "#b23527", "#7a2119", "#d0a53c", "#8f6c22", "#2f7a5a", "#2c5590", "#e6d3a6", "#efe6cc", "#e4ab2a"
    cy, Rr, D = 1.45, .66, .66
    prof = [[Rr*.93, -D/2], [Rr, -D*.36], [Rr*1.07, -D*.15], [Rr*1.09, 0], [Rr*1.07, D*.15], [Rr, D*.36], [Rr*.93, D/2]]
    barrel = [lathe("barrel", [0, cy, 0], prof, RD, axis="z"),
              grp("flames", [ball("f", [0, 0, 0], [.14, .34, .09], GR)], at=[0, cy, 0], repeat=rad(12, Rr*1.07, "z")),
              grp("flames2", [ball("f", [0, 0, 0], [.07, .20, .14], YE)], at=[0, cy, 0], repeat=rad(12, Rr*1.075, "z"))]
    hoops = [grp("hoop", [zd("o", 0, cy, D/2-.01, Rr*.99, .09, GO, round=.3), zd("i", 0, cy, D/2-.01, Rr*.80, .5, GO, mode="sub")], mirror="z")]
    heads = [zd("skin", 0, cy, D/2-.005, Rr*.84, .06, SK, mirror="z")]
    studs = [grp("studs", [ball("s", [0, 0, 0], [.065, .065, .065], GOD)], at=[0, cy, D/2+.035], repeat=rad(24, Rr*.895, "z"), mirror="z")]
    def disc_(n, r, c, z): return zd(n, 0, cy, D/2+z, r, .02, c)
    def comma(n, a, c):
        def P(r, t): t = math.radians(t+a); return (r*math.cos(t), cy+r*math.sin(t), D/2+.045)
        return grp(n, [spl("tail", [(*P(.035, -20), .030), (*P(.11, 0), .095), (*P(.155, 55), .068), (*P(.19, 110), .038), (*P(.215, 150), .014)], c), box("flat", [0, cy, D/2+.04], [.8, .8, .035], c, mode="intersect")])
    def face(): return [disc_("ring_green", .40, GR, .026), disc_("ring_cream", .335, CR, .029), disc_("field", .295, CR, .032),
                        grp("swirl", [comma("c0", 90, YE), comma("c1", 210, BL), comma("c2", 330, RD)])]
    X = .98
    side = [box("post", [X, 1.22, 0], [.15, 2.14, .17], RD, round=.12), box("post_line", [X, 1.22, .09], [.035, 1.7, .03], GO), box("cap", [X, 2.31, 0], [.23, .07, .25], GO, round=.2),
            box("foot", [X, .11, 0], [.26, .22, 1.00], RD, round=.18), box("toe", [X, .09, .52], [.30, .18, .14], GO, round=.35), box("heel", [X, .09, -.52], [.30, .18, .14], GO, round=.35),
            rod("strut_f", (X, .72, .05), (X, .2, .40), .055, RDD), rod("strut_b", (X, .72, -.05), (X, .2, -.40), .055, RDD), box("boss", [X, .26, 0], [.21, .10, .24], GO, round=.3)]
    frame_ = [grp("side", side, mirror="x"),
              box("top_beam", [0, 2.19, 0], [2.20, .17, .15], RD, round=.15), box("top_line", [0, 2.19, .08], [1.80, .045, .03], GO),
              box("low_beam", [0, .50, 0], [1.90, .13, .12], RD, round=.15), box("low_line", [0, .50, .062], [1.70, .035, .02], GO),
              box("cradle", [.42, .72, 0], [.20, .40, .30], RD, round=.25, mirror="x"), box("cradle_cap", [.42, .90, 0], [.28, .07, .36], GO, round=.3, mirror="x"),
              grp("hang", [cyl("o", [0, 0, 0], .07, .05, GOD, axis="z"), cyl("i", [0, 0, 0], .03, .2, GOD, axis="z", mode="sub")], at=[0, cy+Rr*1.09+.02, 0]),
              lathe("finial", [0, 2.30, 0], [[.10, -.03], [.06, .03], [.13, .12], [.09, .22], [.015, .31]], GO)]
    head = [spl("neck", [(1.02, 2.19, 0, .095), (1.22, 2.22, 0, .085), (1.33, 2.38, 0, .080)], GR, .02), ball("skull", [1.38, 2.43, 0], [.27, .20, .20], GR, blend=.03),
            spl("snout", [(1.42, 2.46, 0, .075), (1.56, 2.47, 0, .050), (1.64, 2.53, 0, .038)], GR, .02), spl("jaw", [(1.36, 2.35, 0, .055), (1.50, 2.33, 0, .040), (1.60, 2.36, 0, .022)], GR, .015),
            spl("tongue", [(1.42, 2.39, 0, .030), (1.56, 2.40, 0, .026), (1.66, 2.43, 0, .016)], RD),
            spl("horn", [(1.34, 2.50, .06, .034), (1.22, 2.63, .08, .026), (1.08, 2.67, .08, .012)], GO, mirror="z"),
            spl("mane", [(1.28, 2.42, .08, .040), (1.14, 2.45, .10, .030), (1.06, 2.40, .09, .013)], YE, mirror="z"),
            ball("eye", [1.44, 2.48, .088], [.075, .075, .055], CR, mirror="z"), ball("pupil", [1.455, 2.48, .112], [.035, .035, .03], "#1a120c", mirror="z"),
            spl("fang", [(1.56, 2.45, .030, .018), (1.57, 2.39, .030, .010)], CR, mirror="z")]
    dragons = [grp("dragon_r", head), grp("dragon_l", [grp("turn", head, rotate=[0, 180, 0])])]
    tass = [spl("cord", [(1.55, 2.36, 0, .022), (1.56, 2.05, 0, .022)], BL, mirror="x"), ball("bead", [1.56, 2.02, 0], [.10, .08, .10], GO, mirror="x"),
            lathe("tassel", [1.56, 1.72, 0], [[.085, 0], [.065, .18], [.035, .28], [0, .29]], RD, mirror="x")]
    t = K("drum", ["great drum", "court drum", "temple drum", "festival drum", "geongo", "war drum"], {"Wood": M("lumber", finish=["painted"], hollow=True), "Wood_frame": M("lumber", finish=["painted"]), "Leather": M("leather", hollow=True), "Leather_paint": M("leather", finish=["painted"]), "Brass": M("brass", hollow=True), "Silk": M("silk")},
          setting=["palace", "shrine"])
    return ("A great court drum: a swelling red barrel painted with flame leaves, gilt hoops with studs, skin heads with a three-colour swirl in painted rings, hung in a red and gold frame on long feet with dragon heads at the beam ends, tassels and a lotus finial. No beaters.", t,
            [L("Wood", barrel, .3), L("Wood_frame", frame_+dragons, .35), L("Leather", heads, .8), L("Leather_paint", [grp("front", face()), grp("back", [grp("turn", face(), rotate=[0, 180, 0])])], .7), L("Brass", hoops+studs, .3, .85), L("Silk", tass, .6)])


@design(KO+"instruments/bells_pyeonjong")
def bells():
    RD, GO, GR, BZ, BZD, CR, WH = "#a8341f", "#cfa23a", "#2f7a5a", "#9a7a3e", "#5f4a24", "#e9e0c8", "#efe9da"
    X, Y1, Y2 = 1.22, 1.92, 1.19
    side = [box("post", [X, 1.28, 0], [.12, 1.90, .13], RD, round=.15), box("post_band", [X, 1.55, 0], [.15, .06, .16], GO, round=.2, repeat=lin(1, 2, 1, 0, .73, 0)),
            box("sill", [X, .10, 0], [.50, .20, .46], RD, round=.18), box("sill_trim", [X, .19, 0], [.54, .045, .50], GO, round=.2)]
    frame_ = [grp("side", side, mirror="x")]
    for i, y in enumerate((Y1, Y2)):
        frame_ += [box(f"beam{i}", [0, y, 0], [2.66 if i == 0 else 2.44, .12, .11], RD, round=.2), box(f"beam_line{i}", [0, y, .058], [2.2, .03, .02], GO)]
    frame_ += [box("board", [0, Y1+.14, 0], [2.30, .10, .06], GR, round=.2), grp("crest", [cyl("s", [0, 0, 0], .09, .065, GR, axis="z")], at=[0, Y1+.185, 0], repeat=lin(12, 1, 1, .19)), box("low_beam", [0, .30, 0], [2.40, .09, .09], RD, round=.2)]
    lion = [ball("haunch", [-.06, .33, 0], [.34, .28, .30], CR), ball("chest", [.07, .38, 0], [.27, .34, .27], CR, blend=.05), ball("head", [.11, .59, 0], [.27, .25, .26], CR, blend=.02),
            grp("mane", [ball("curl", [0, 0, 0], [.09, .10, .10], GR)], at=[.07, .59, 0], repeat=rad(9, .125, "x")),
            ball("muzzle", [.225, .555, 0], [.13, .10, .16], CR, blend=.015), box("mouth", [.28, .53, 0], [.10, .016, .11], BZD, mode="sub"),
            ball("eye", [.215, .63, .065], [.05, .05, .045], "#2b1a10", mirror="z"), ball("nose", [.285, .575, 0], [.045, .04, .06], BZD),
            spl("foreleg", [(.11, .40, .10, .058), (.17, .24, .11, .050)], CR, .02, mirror="z"), ball("paw", [.20, .225, .11], [.13, .08, .11], CR, mirror="z"),
            ball("hindpaw", [.02, .23, .15], [.18, .09, .09], CR, mirror="z"), spl("tail", [(-.21, .33, 0, .045), (-.25, .52, 0, .036), (-.17, .62, 0, .055)], GR, .01)]
    lions = [grp("lion_r", lion, at=[X+.06, -.02, .0]), grp("lion_l", [grp("turn", lion, rotate=[0, 180, 0])], at=[-X-.06, -.02, 0])]
    duck = [ball("body", [0, 2.31, 0], [.32, .18, .17], WH), ball("breast", [.07, 2.32, 0], [.17, .18, .16], WH, blend=.03), spl("tail", [(-.12, 2.33, 0, .05), (-.24, 2.41, 0, .015)], WH, .02),
            spl("neck", [(.10, 2.35, 0, .048), (.15, 2.45, 0, .036), (.13, 2.52, 0, .040)], WH, .02), ball("head", [.155, 2.53, 0], [.11, .09, .09], WH, blend=.015),
            spl("beak", [(.19, 2.525, 0, .027), (.27, 2.50, 0, .013)], "#d98a2a"), ball("eye", [.17, 2.545, .042], [.025, .025, .02], "#1c140e", mirror="z"),
            spl("wing", [(.05, 2.36, .085, .014), (-.08, 2.32, .09, .013), (-.17, 2.36, .045, .011)], GR, mirror="z"), box("stem", [0, 2.23, 0], [.07, .09, .07], RD)]
    ducks = [grp("duck_r", duck, at=[X, 0, 0]), grp("duck_l", [grp("turn", duck, rotate=[0, 180, 0])], at=[-X, 0, 0])]
    bronze, cords = [], []
    prof = [[.104, 0], [.115, .07], [.114, .16], [.100, .26], [.075, .325], [.040, .355], [0, .365]]
    for i, y in enumerate((Y1, Y2)):
        by = y-.50
        for k in range(8):
            x = -.98+.28*k
            bronze.append(grp(f"bell{i}{k}", [lathe("body", [0, 0, 0], prof, BZ), lathe("inside", [0, 0, 0], [[.080, -.06], [.085, .06], [.068, .22], [0, .29]], BZD, mode="sub"),
                                             ring("band_lo", .035, .065, .130, .10, BZ, round=.5), ring("band_hi", .235, .262, .119, .085, BZ, round=.5),
                                             grp("bosses", [ball("b", [0, 0, 0], [.036, .036, .036], GO)], at=[0, .185, 0], repeat=rad(8, .108)),
                                             cyl("strike", [0, .105, .110], .036, .022, GO, axis="z", round=.4)], at=[x, by, 0]))
            bronze.append(grp(f"loop{i}{k}", [cyl("o", [0, 0, 0], .048, .045, BZD, axis="z"), cyl("i", [0, 0, 0], .022, .2, BZD, axis="z", mode="sub")], at=[x, by+.395, 0]))
            cords.append(cyl(f"cord{i}{k}", [x, y-.055, 0], .020, .05, "#a8341f"))
    t = K("bells", ["pyeonjong", "bell rack", "bronze bells", "court bells", "chime bells", "musical instrument"], {"Wood": M("lumber", finish=["painted"]), "Wood_carved": M("lumber", finish=["painted", "carved"]), "Bronze": M("bronze", hollow=True), "Rope": M("silk")}, setting=["palace", "shrine"])
    return ("A Korean bell chime: sixteen bronze bells with bands, bosses and a striking disc hung by loops in two rows of eight from a red frame with gilt lines and a scalloped crest, white ducks on the post tops and squatting lions carrying the posts. No mallet.", t,
            [L("Wood", frame_, .35), L("Wood_carved", lions+ducks, .45), L("Bronze", bronze, .35, .85), L("Rope", cords, .7)])


@design(KO+"vehicles/cart_ox_korean")
def cart():
    W, W2, WD, WL, IR = "#8a5a34", "#9c6a40", "#4a2f20", "#b98d5a", "#4f5358"
    R_, ax = .62, -.25
    def wheel(n, z):
        return grp(n, [zd("disc", 0, 0, 0, R_-.045, .13, W),
                       box("plank", [0, 0, 0], [2, .016, .5], WD, mode="seam", blend=.016, repeat=lin(1, 4, 1, 0, .27, 0)),
                       grp("holes", [ball("h", [0, 0, 0], [.16, .30, .5], WD)], at=[0, 0, 0], repeat=rad(2, .33, "z"), mode="sub")], at=[ax, R_, z])
    wheels = [wheel("wheel_l", .72), wheel("wheel_r", -.72)]
    tyres = [grp(f"tyre{i}", [zd("o", 0, 0, 0, R_, .15, IR, round=.15), zd("i", 0, 0, 0, R_-.065, .5, IR, mode="sub")], at=[ax, R_, z]) for i, z in enumerate((.72, -.72))]
    tyres += [zd("hub_band", ax, R_, .86, .12, .05, IR, round=.3, mirror="z"), grp("nails", [ball("n", [0, 0, 0], [.055, .055, .05], IR)], at=[ax, R_, .80], repeat=rad(10, R_-.095, "z"), mirror="z")]
    hubs = [zd("hub", ax, R_, .80, .155, .14, WD, round=.2, mirror="z"), zd("pin", ax, R_, .90, .062, .08, WL, round=.3, mirror="z")]
    bed = [box(f"plank{i}", [-.20, .80, -.44+.22*i], [1.95, .08, .212], (W, W2, WL)[i % 3], round=.1) for i in range(5)]
    bed += [box("side", [-.20, .80, .575], [2.05, .14, .09], WD, mirror="z"), box("rail", [-.20, 1.08, .575], [2.05, .08, .075], W, mirror="z"),
            box("stake", [.62, .94, .575], [.075, .36, .075], WD, mirror="z"), box("stake_m", [-.20, .94, .575], [.075, .36, .075], WD, mirror="z"), box("stake_b", [-1.12, .94, .575], [.075, .36, .075], WD, mirror="z"),
            box("tail", [-1.19, .86, 0], [.09, .20, 1.22], WD), box("head", [.79, .86, 0], [.09, .20, 1.22], WD),
            box("block", [ax, .73, .42], [.26, .14, .16], WD, mirror="z")]
    shafts = [rod("shaft", (-1.25, .77, .40), (.82, .77, .40), .060, W, mirror="z"), rod("shaft_f", (.72, .775, .40), (2.02, .34, .34), .058, W, mirror="z"),
              rod("yoke", (1.92, .385, -.66), (1.92, .385, .66), .066, WD, round=.3),
              spl("bow", [(1.92, .38, .27, .028), (1.94, .17, .21, .028), (1.94, .09, .13, .028), (1.94, .17, .05, .028), (1.92, .38, .02, .028)], WL, mirror="z")]
    t = K("cart", ["ox cart", "wagon", "farm cart", "handcart", "dalguji"], {"Wood": M("lumber"), "Wood_wheels": M("lumber"), "Iron_wheels": M("iron")},
          parts={"wheels": {"layers": ["Wood_wheels", "Iron_wheels"], "joint": "spin", "pivot": [ax, R_, 0], "axis": [0, 0, 1]}}, setting=["farm", "village", "road"])
    return ("A bare ox cart without its ox or load: two solid plank wheels with iron tyres and nails, a plank bed with rails and stakes, two shafts sloping down to a yoke resting on its neck bows.", t,
            [L("Wood", bed+shafts+[zd("axle", ax, R_, 0, .075, 1.62, WD)], .8), L("Wood_wheels", wheels+hubs, .75), L("Iron_wheels", tyres, .5, .8)])


@design(KO+"tableware/tray_tea")
def tea():
    W, WL, WD, BR = "#7a4a2c", "#96603a", "#4a2f20", "#c09a45"
    tray = [box("base", [0, .026, 0], [.52, .026, .34], W, round=.1), box("rim", [0, .052, 0], [.55, .036, .37], W, round=.2), box("well", [0, .072, 0], [.49, .064, .31], WD, mode="sub"),
            box("board", [0, .040, 0], [.47, .006, .29], WL), box("board_line", [0, .043, 0], [.43, .03, .25], WD, mode="seam", blend=.004),
            box("foot", [.19, .008, 0], [.07, .018, .30], WD, round=.2, mirror="x"), box("grip", [.278, .052, 0], [.06, .018, .13], WD, mode="sub", mirror="x", round=.4)]
    brass = [box("corner", [.262, .071, .172], [.045, .006, .045], BR, round=.2, mirror="xz")]
    t = K("tray", ["tea tray", "serving tray", "wooden tray", "korean tea tray", "tea set tray"], {"Wood": M("lumber", finish=["lacquered"]), "Brass": M("brass")}, mount="surface", setting=["home"])
    return ("The bare tea tray of the set: a lacquered wooden tray with a raised rim, hand grips, two feet and brass corner plates. Teapot, cooling bowl and cups are assets of their own.", t,
            [L("Wood", tray, .3), L("Brass", brass, .35, .8)])


@design(KO+"food/bibimbap_stone")
def bibimbap():
    STN, STD, RICE, SP, SPD, CAR, SPR, SPRY, MUSH, MUSHD, ZU, ZUS, BEEF, BEEFD, EGG, YOLK, RED, SES, W = "#55575a", "#34363a", "#efe9d8", "#2f6b2c", "#4a8a38", "#e8761f", "#ece6c2", "#d9c34a", "#8a5a38", "#5a3822", "#a9c95a", "#3f7a34", "#6e3420", "#4a2012", "#fbf8ec", "#f4a81c", "#b82a1c", "#f6efd0", "#8a5a34"
    bowl = [lathe("pot", [0, 0, 0], [[.0, .030], [.135, .031], [.150, .040], [.190, .080], [.213, .130], [.222, .185], [.218, .196]], STN),
            lathe("inside", [0, 0, 0], [[0, .062], [.12, .068], [.165, .098], [.188, .14], [.196, .186], [.20, .24]], STD, mode="sub"),
            ring("lip", .176, .202, .230, .192, STN, round=.6), cyl("line", [0, .155, 0], .25, .006, STD, mode="seam", blend=.006)]
    base = [cyl("board", [0, .018, 0], .262, .036, W, round=.25), cyl("seat", [0, .040, 0], .150, .020, STD, mode="sub")]
    rice = [ball("mound", [0, .150, 0], [.385, .10, .385], RICE)]
    rn = random.Random(3)
    def P(a, r, y=0): a = math.radians(a); return V(r*math.sin(a), .197-.45*r*r+y, r*math.cos(a))
    def pile(n, a0, c, c2, kind, m):
        out = []
        for i in range(m):
            a = a0+rn.uniform(-17, 17); r = .068+(i % 4)*.030+rn.uniform(-.006, .006); lift = .005+(.014 if i % 3 == 0 else 0)
            p = P(a, r, lift); col = c if i % 3 else c2
            yaw = a+rn.uniform(-14, 14)
            if kind == "stick": out.append(box(f"{n}{i}", R(p), [.017, .017, .100], col, rotate=[rn.uniform(-6, 6), yaw, 45], round=.3))
            elif kind == "leaf": out.append(ball(f"{n}{i}", R(p), [.052, .030, .072], col, rotate=[rn.uniform(-15, 15), yaw+rn.uniform(-25, 25), rn.uniform(-20, 20)]))
            elif kind == "sprout":
                d = V(math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw)))*.045; q = V(d[2], 0, -d[0])*.3
                out += [spl(f"{n}{i}", [(*(p-d), .010), (*(p+q+V(0, .006, 0)), .0105), (*(p+d), .010)], col), ball(f"{n}h{i}", R(p+d), [.028, .022, .030], SPRY)]
            elif kind == "coin": out.append(grp(f"{n}{i}", [cyl("skin", [0, 0, 0], .034, .014, ZUS, round=.2), cyl("flesh", [0, .003, 0], .026, .016, col, round=.2)], at=R(p+V(0, (i % 4)*.004, 0)), rotate=[rn.uniform(8, 22), yaw, 0]))
            else: out.append(box(f"{n}{i}", R(p), [.040, .022, .060], col, rotate=[rn.uniform(-12, 12), yaw+rn.uniform(-30, 30), rn.uniform(-12, 12)], round=.45))
        return out
    veg = pile("spinach", 0, SP, SPD, "leaf", 14)+pile("carrot", 51.4, CAR, "#f08c2a", "stick", 16)+pile("sprout", 102.8, SPR, "#f4f0d8", "sprout", 11)+pile("mush", 154.2, MUSH, MUSHD, "slice", 14)+pile("zuc", 205.6, ZU, "#bcd66a", "coin", 10)
    beef = pile("beef", 257.1, BEEF, BEEFD, "slice", 16)
    kim = pile("radish", 308.5, "#eee6cf", "#f6f1e0", "stick", 16)
    egg = [ball("white", [0, .207, 0], [.17, .030, .16], EGG), ball("white_a", [.05, .206, .035], [.09, .024, .085], EGG, blend=.02), ball("white_b", [-.055, .205, -.03], [.085, .022, .09], EGG, blend=.02),
           ball("yolk", [.008, .226, .008], [.072, .052, .072], YOLK)]
    sauce = [spl("paste", [(-.035, .222, .055, .014), (-.065, .230, .020, .019), (-.050, .225, -.025, .012)], RED)]
    seeds = [ball(f"seed{i}", [x, y, z], [.010, .007, .015], SES, rotate=[0, i*50, 0]) for i, (x, y, z) in enumerate(((.035, .2255, -.028), (-.01, .2235, -.052), (.058, .2235, .022), (-.02, .2255, .042), (.04, .2245, .045)))]
    t = K("bibimbap", ["stone bowl", "dolsot bibimbap", "rice bowl", "korean food", "mixed rice", "meal"], {"Stone": M("stone", hollow=True), "Wood": M("lumber"), "Food_rice": M("rice"), "Food": M("vegetable"), "Food_beef": M("meat"), "Food_egg": M("food"), "Food_sauce": M("food")},
          mount="surface", scale=2, sockets={"steam": {"for": "steam", "at": [0, .25, 0], "size": .2}}, setting=["home", "tavern"])
    return ("A thick dark stone bowl on its wooden stand, filled with rice topped by seven sorted wedges: spinach, carrot sticks, bean sprouts, mushroom slices, zucchini rounds, beef and white radish, with a fried egg, red pepper paste and sesame in the middle.", t,
            [L("Stone", bowl, .55), L("Wood", base, .7), L("Food_rice", rice, .85), L("Food", veg+kim, .55), L("Food_beef", beef, .5), L("Food_egg", egg+seeds, .35), L("Food_sauce", sauce, .3)])


def main(names):
    made = ROOT / "_scratch/ex06/made.json"; got = json.loads(made.read_text()) if made.exists() else {}
    items = []
    for path, fn in OUT.items():
        short = path.split("/")[-1]
        if names and short not in names: continue
        d = ROOT / path; (d / "candidates").mkdir(exist_ok=True)
        n = got.get(short)
        if not n:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            n = got[short] = f"c{i:02d}"
        about, t, layers = fn()
        t = json.loads(json.dumps(t))
        used = {l["name"] for l in layers}; t["layers"] = {k: v for k, v in t["layers"].items() if k in used}
        (d / "candidates" / f"{n}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, default=float), encoding="utf-8")
        items.append(f"{path}:{n}")
    made.write_text(json.dumps(got))
    print(" ".join(items))



if __name__ == "__main__":
    main(sys.argv[1:])
