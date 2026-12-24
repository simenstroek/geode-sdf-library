"""SH26: Chinese instruments and furniture, then stools, ceramics, religious, containers, decor, swords.
Usage: python tools/designs/sh26.py [type ...]   (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, almond, L
from kr01 import nspline, turned, spl
from he16 import up

FUN, TYPES, SC = {}, {}, {"gong_hand": .95, "sticks_fortune": .96, "knot_tassel": .96, "jar_ginger": .93}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "chinese/props/"+p; FUN[t] = fn; return fn
    return f
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def part(layers, joint="loose", pivot=None, axis=None):
    d = {"layers": layers, "joint": joint}
    if pivot: d["pivot"] = P(*pivot)
    if axis: d["axis"] = axis
    return d
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def B(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, round=rd, **k)
def sp(n, pts, c, **k): return spl(n, [P(*p) for p in pts], c, **k)
def torus(n, c, u, v, R, r, col, k=12, a0=0, a1=360):
    pts = []
    for i in range(k+1):
        a = a0+(a1-a0)*i/k
        pts.append(P(*[c[j]+R*(cs(a)*u[j]+sn(a)*v[j]) for j in range(3)], r))
    return spl(n, pts, col)
def curl(n, cx, cy, z, r0, a0, hand, t, col, turns=1.15, tail=(), k=10):
    pts = [P(x, y, z, t) for x, y in tail]
    for i in range(k):
        u = i/(k-1); a = a0+hand*360*turns*u; r = r0*(1-.7*u)
        pts.append(P(cx+r*cs(a), cy+r*sn(a), z, t*(1-.12*u)))
    return spl(n, pts, col)

RW, RW_L, RW_D = "#6e3522", "#8a4a2e", "#3d1b10"      # rosewood
BR, BR_L, BR_D = "#b08d3f", "#cfa954", "#6e5420"
RED, RED_D = "#a93326", "#6d1c15"

# ------------------------------------------------------------------ erhu
@design("instruments/erhu")
def erhu():
    W, WL, WD = "#5f2a1c", "#7c3c27", "#30120b"
    dy = .14
    body = [cyl("drum", [0, 0, 0], .072, .154, W, axis="z"), cyl("collar_b", [0, 0, -.062], .08, .028, WL, axis="z", round=.3), cyl("collar_f", [0, 0, .062], .08, .028, WL, axis="z", round=.3),
            cyl("mouth", [0, 0, -.085], .058, .04, WD, axis="z", mode="sub")]
    drum = grp("Drum", up(body, 1.3), at=[0, dy, 0])
    wood = [drum,
            box("foot", [0, .024, .0], [.23, .048, .16], W, round=.4), box("foot_cut", [0, 0, 0], [.09, .032, .2], WD, mode="sub", round=.6),
            rod("neck", (0, .05, 0), (0, .80, 0), .017, W),
            sp("head", [(0, .77, 0, .018), (0, .825, 0, .019), (.012, .865, 0, .021), (.045, .885, 0, .022), (.075, .868, 0, .02), (.078, .842, 0, .014)], W, blend=.006),
            ball("tip", [.078, .84, 0], [.036, .036, .04], WL),
            ball("nut", [0, .235, 0], [.05, .026, .05], WL)]
    for i, y in enumerate((.73, .625)):
        wood += [rod(f"peg{i}", (-.07, y, 0), (.085, y, 0), .0125, WL), ball(f"knob{i}", [.098, y, 0], [.042, .036, .036], W),
                 cyl(f"knob_cap{i}", [-.07, y, 0], .018, .016, WD, axis="x", round=.3), cyl(f"collar{i}", [.066, y, 0], .0165, .012, WD, axis="x")]
    brass = [ring("rim", .066, .088, .071, .05, BR_L, round=.3), ]
    brass = [grp("face", [cyl("o", [0, 0, 0], .087, .02, BR_L, axis="z", round=.3), cyl("i", [0, 0, .008], .066, .02, BR_D, axis="z", mode="sub")], at=[0, dy, .105])]
    skin = [cyl("skin", [0, dy, .102], .068, .012, "#8d7a55", axis="z")]
    for i, x in enumerate((-.012, .012)):
        skin.append(ball(f"dot{i}", [x*2.4, dy+.033, .107], [.012, .012, .006], "#4a3a22"))
    ST = "#d9cfb4"
    strings = [box("bridge", [0, dy, .115], [.05, .018, .02], WL, round=.2)]
    strs = [rod("s0", (-.01, .755, .02), (-.011, dy, .123), .0065, ST), rod("s1", (.01, .65, .02), (.011, dy, .123), .0065, ST),
            rod("tail0", (-.011, dy, .123), (-.008, .05, .07), .0065, ST), rod("tail1", (.011, dy, .123), (.008, .05, .07), .0065, ST),
            torus("qianjin", (0, .53, .02), (1, 0, 0), (0, 0, 1), .022, .0075, "#7a2a1e")]
    a, b = (-.2, .016, .14), (.19, .69, .07)
    d = [q-p for p, q in zip(a, b)]; ln = math.hypot(d[0], d[1]); nx, ny = d[1]/ln, -d[0]/ln
    off = lambda p, s: (p[0]+nx*s, p[1]+ny*s, p[2])
    at = lambda t: tuple(p+q*t for p, q in zip(a, d))
    bow = [rod("stick", a, b, .0105, "#a5683a"), rod("frog", at(.03), at(.14), .019, WD), ball("butt", P(*a), [.03, .03, .03], "#a5683a"),
           sp("tip", [(*at(.97), .0105), (*at(1.0), .011), (*off(at(1.035), .02), .0095)], "#a5683a")]
    hair = [rod("hair", off(at(.09), .03), off(at(.985), .022), .0085, "#e8dfc6"), rod("h0", at(.09), off(at(.09), .033), .009, "#e8dfc6"), rod("h1", at(.99), off(at(.99), .024), .009, "#e8dfc6")]
    about = "Mass: a small drum resonator lying front to back on a carved foot, a long neck rod through it with a curled head, two big side pegs. Added: brass mouth ring, python-skin face, two strings over a bridge with the loop that gathers them, and the bow leaning across."
    return about, tags("erhu", ["chinese fiddle", "two string fiddle", "violin", "fiddle", "huqin"], "held",
                       {"Wood": M("lumber", "lacquered"), "Brass": M("brass"), "Skin": M("leather"), "Silk_strings": M("silk"), "Wood_bow": M("bamboo"), "Hair_bow": M("horsehair")},
                       parts={"bow": part(["Wood_bow", "Hair_bow"])}, setting=["home", "town"]), [L("Wood", wood, .4), L("Brass", brass, .35, 1), L("Skin", skin, .6), L("Silk_strings", strs+strings, .5), L("Wood_bow", bow, .45), L("Hair_bow", hair, .7)]

# ------------------------------------------------------------------ gong in a frame
def gong(cx, cy, R, z=0):
    BZ, BL, BD = "#8a7440", "#b89c55", "#56462a"
    return [cyl("face", [cx, cy, z], R, .03, BZ, axis="z", round=.3),
            grp("rim", [cyl("o", [0, 0, 0], R, .07, BD, axis="z", round=.3), cyl("i", [0, 0, 0], R-.022, .2, BD, axis="z", mode="sub")], at=[cx, cy, z-.022]),
            cyl("dome", [cx, cy, z+.014], R*.67, .022, BL, axis="z", round=.5),
            grp("groove", [cyl("o", [0, 0, 0], R*.72, .016, BD, axis="z"), cyl("i", [0, 0, 0], R*.67, .1, BD, axis="z", mode="sub")], at=[cx, cy, z+.018], mode="sub"),
            ball("boss", [cx, cy, z+.022], [R*.36, R*.36, R*.26], BL, blend=.012)]

@design("instruments/gong_stand")
def gong_stand():
    C, CL, CD = "#7d2a1f", "#933628", "#4c150f"
    H = 1.08
    fr = [grp("side", [B("post", .405, .465, .05, H, -.03, .03, C, .12),
                       B("sled", .39, .48, 0, .06, -.2, .2, C, .2), B("sled_cut", .3, .6, -.01, .022, -.11, .11, CD, .5, mode="sub"),
                       B("sled_top", .395, .475, .055, .085, -.12, .12, CL, .3),
                       grp("brace", [B("b1", .41, .46, .08, .14, .02, .105, CL, .3), B("b2", .41, .46, .13, .2, .02, .078, CL, .3), B("b3", .41, .46, .19, .28, .02, .048, CL, .3),
                                     ball("curl1", [.435, .14, .1], [.05, .05, .04], C), ball("curl2", [.435, .205, .072], [.05, .045, .035], C)], mirror="z"),
                       B("inner_brace", .355, .41, .15, .27, -.018, .018, CL, .3), ball("inner_curl", [.36, .2, 0], [.05, .06, .04], C)], mirror="x"),
          B("low_rail", -.41, .41, .12, .175, -.025, .025, C, .15),
          B("beam", -.47, .47, H, H+.07, -.038, .038, C, .12), B("crest", -.24, .24, H+.06, H+.1, -.034, .034, CL, .3),
          grp("end", [sp("horn", [(.44, H+.035, 0, .036), (.51, H+.042, 0, .033), (.555, H+.07, 0, .029), (.575, H+.105, 0, .022)], C, blend=.01)], mirror="x")]
    cy, R = .56, .34
    cords = [grp("loop", [rod("v", (.155, cy+R-.045, 0), (.155, H-.06, 0), .011, BR_D), ball("eye", [.155, cy+R-.045, 0], [.04, .04, .05], BR)], mirror="x"),
             rod("bar", (-.165, H-.06, 0), (.165, H-.06, 0), .011, BR_D), grp("hang", [rod("h", (.13, H-.06, 0), (.13, H+.015, 0), .01, BR_D)], mirror="x")]
    a, b = (.62, .045, .17), (.47, .57, .045)
    lp = lambda t: tuple(p+(q-p)*t for p, q in zip(a, b))
    mal = [rod("handle", lp(.08), b, .017, "#8a5a34"), ball("cap", P(*b), [.042, .042, .042], "#8a5a34")]
    head = [ball("pad", P(a[0], a[1]+.012, a[2]), [.11, .115, .11], "#a8382a"), ring("tie", a[1]+.05, a[1]+.068, .04, .01, "#d8c49a", round=.3)]
    head[1] = cyl("tie", P(*lp(.11)), .028, .03, "#d8c49a", rotate=[-13, 0, 16])
    about = "Mass: a red lacquered frame, two posts on sledge feet under a beam with turned-up ends. Added: stepped carved braces, low rail, raised crest, a bronze gong with turned-back rim and central boss on two loops, a padded mallet leaning on the post."
    return about, tags("gong", ["chinese gong", "gong stand", "temple gong", "bronze gong"], "ground",
                       {"Wood": M("lumber", "lacquered"), "Bronze_gong": M("bronze", hollow=True), "Brass_gong": M("brass"), "Wood_mallet": M("lumber"), "Cloth_mallet": M("cloth")},
                       parts={"gong": part(["Bronze_gong", "Brass_gong"], "hinge", [0, H-.02, 0], [1, 0, 0]), "mallet": part(["Wood_mallet", "Cloth_mallet"])}, setting=["temple", "town"]), \
        [L("Wood", fr, .35), L("Bronze_gong", gong(0, cy, R), .4, 1), L("Brass_gong", cords, .35, 1), L("Wood_mallet", mal, .5), L("Cloth_mallet", head, .9)]

@design("instruments/gong_hand")
def gong_hand():
    cy = R = .145
    g = gong(0, cy, R)
    g[1] = grp("rim", [cyl("o", [0, 0, 0], R, .055, "#56462a", axis="z", round=.3), cyl("i", [0, 0, 0], R-.016, .2, "#56462a", axis="z", mode="sub")], at=[0, cy, -.018])
    for i in (-1, 1): g.append(cyl(f"eye{i}", [i*.07, cy+.112, 0], .009, .2, "#2c2416", axis="z", mode="sub"))
    CO = "#8c5630"
    top = .43
    cord = [grp("side", [rod("c", (.07, cy+.112, .022), (.008, top, .006), .0075, CO), rod("pin", (.07, cy+.112, .024), (.07, cy+.112, -.02), .0075, CO), ball("knot", [.07, cy+.112, .024], [.022, .022, .02], CO)], mirror="x"),
            torus("wrap", (0, top-.004, 0), (1, 0, 0), (0, 0, 1), .014, .008, "#6e3d20")]
    W = "#7a4428"
    grip = [rod("bar", (-.045, top+.012, 0), (.045, top+.012, 0), .013, W), grp("ends", [torus("eye", (.055, top+.014, 0), (1, 0, 0), (0, 1, 0), .017, .01, W)], mirror="x"), ball("mid", [0, top+.012, 0], [.035, .035, .035], W)]
    a, b = (0.008, cy-.008, .08), (.185, .014, .14)
    mal = [ball("head", P(*a), [.062, .062, .062], "#8a5030"), rod("handle", a, b, .0135, W), ball("end", P(*b), [.032, .028, .032], W),
           cyl("neck", P(*[p+(q-p)*.2 for p, q in zip(a, b)]), .0175, .022, "#4d2715", rotate=[-18, 0, 50])]
    about = "Mass: a small bronze gong standing on its rim, turned-back edge and raised centre boss. Added: two cords through holes up to a carved wooden grip with curled ends, and the wooden beater resting against the boss."
    return about, tags("gong", ["hand gong", "small gong", "chinese gong", "percussion"], "held",
                       {"Bronze": M("bronze", hollow=True), "Rope": M("rope"), "Wood": M("lumber"), "Wood_mallet": M("lumber")},
                       parts={"mallet": part(["Wood_mallet"])}, setting=["temple", "town"]), [L("Bronze", g, .4, 1), L("Rope", cord, .8), L("Wood", grip, .45), L("Wood_mallet", mal, .45)]

# ------------------------------------------------------------------ clappers
@design("instruments/clapper_wood")
def clapper_wood():
    W, WL = "#7b4426", "#9a5c34"
    def slab(n, x, z, ang):
        return grp(n, [box("board", [0, 0, 0], [.125, .46, .036], W, round=.12), box("face", [0, -.01, .019], [.095, .40, .006], WL, round=.1),
                       cyl("hole", [0, .185, 0], .018, .2, "#2a140a", axis="z", mode="sub")], at=[x, .2450, z], rotate=[0, 0, ang])
    wa = slab("left", -.092, .024, -15)
    wb = slab("right", .092, -.024, 15)
    hx, hy = .092-.185*sn(15), .245+.185*cs(15)
    h1, h2 = (-hx, hy, .024), (hx, hy, -.024)
    hc = math.dist(h1, h2)/2; u = [(q-p)/(2*hc) for p, q in zip(h1, h2)]
    Rr = .078; drop = math.sqrt(Rr*Rr-hc*hc); c = (0, hy+drop, 0)
    brass = [torus("ring", c, u, (0, 1, 0), Rr, .0105, BR, 24)]
    about = "Two flat hardwood slats leaning against each other in a narrow tent, each with a raised face and a hole near the top, tied by one brass ring through both holes."
    return about, tags("clapper", ["wooden clappers", "paiban", "percussion", "clacker", "instrument"], "held", {"Wood": M("lumber", "polished"), "Brass": M("brass")}, scale=2, setting=["home", "town"]), \
        [L("Wood", [wa], .45), L("Wood_b", [wb], .45), L("Brass", brass, .35, 1)]

def clapper_wood_one():
    about, tg, layers = clapper_wood()
    return about, tg, [L("Wood", layers[0]["shapes"]+layers[1]["shapes"], .45), layers[2]]
FUN["clapper_wood"] = clapper_wood_one

# ------------------------------------------------------------------ drum
@design("instruments/drum_red")
def drum_red():
    HIDE, HIDE_D = "#e3d2a8", "#c9b488"
    y0, y1 = .30, .78
    ym = (y0+y1)/2
    f = lambda y: .325-.075*((y-ym)/((y1-y0)/2))**2
    shell_ = [turned("barrel", f, y0, y1, "#b4301f")]
    heads = [grp(n, [cyl("skin", [0, 0, 0], f(y0)+.012, .045, HIDE, round=.35)], at=[0, y, 0]) for n, y in (("top", y1+.012), ("bot", y0-.0))]
    heads += [ring("top_hoop", y1-.045, y1+.015, f(y1-.02)+.012, .15, HIDE_D, round=.25), ring("bot_hoop", y0-.01, y0+.045, f(y0+.02)+.012, .15, HIDE_D, round=.25)]
    brass = [ball("nail", [0, y, 0], [.032, .032, .032], BR_L, repeat=rad(30, r4(f(y)+.012))) for y in (y1-.02, y0+.022)]
    brass.append(grp("handles", [almond("plate", [0, 0, 0], .05, .075, .024, BR), ball("boss", [0, .022, .012], [.04, .04, .032], BR_L),
                                 torus("ring", (0, -.035, .022), (1, 0, 0), (0, 1, 0), .052, .012, BR_D)], at=[0, ym+.02, f(ym)+.006]))
    h = brass.pop()
    hs = []
    for i, a in enumerate((-58, 58, 180)):
        hs.append(grp(f"handle{i}", [h], rotate=[0, a, 0]))
    brass += hs
    W, WD = "#5c2a1a", "#381509"
    stand = [ring("cradle", .235, .29, .285, .215, W, round=.25),
             grp("legs", [rod("leg", (.165, .262, .165), (.235, .022, .235), .033, W), ball("foot", [.238, .03, .238], [.09, .06, .09], WD),
                          box("knee", [.165, .235, .165], [.085, .07, .085], W, round=.3)], mirror="xz"),
             grp("str_x", [rod("s", (-.21, .1, .21), (.21, .1, .21), .022, W)], mirror="z"), grp("str_z", [rod("s", (.21, .1, -.21), (.21, .1, .21), .022, W)], mirror="x")]
    top = y1+.012+.022
    def stick(n, sx, z0, z1, lift):
        a, b = (sx*-.2, top+.013+lift, z0), (sx*.2, top+.013+lift, z1)
        return [rod(n, a, b, .015, "#b98d5a"), ball(n+"_tip", P(*b), [.052, .04, .052], "#b98d5a"), ball(n+"_end", P(*a), [.032, .032, .032], "#b98d5a")]
    about = "Mass: a red lacquered barrel with cream hide heads, on a four-legged wooden stand with a ring cradle. Added: two rows of brass nails holding the hides, two ring handles on brass plates, two loose drum sticks lying crossed on the head."
    return about, tags("drum", ["chinese drum", "red drum", "war drum", "festival drum", "tanggu"], "ground",
                       {"Wood": M("lumber", "lacquered", hollow=True), "Hide": M("rawhide", hollow=True), "Brass": M("brass"), "Wood_stand": M("lumber"), "Wood_stick_left": M("lumber"), "Wood_stick_right": M("lumber")},
                       parts={"stick_left": part(["Wood_stick_left"]), "stick_right": part(["Wood_stick_right"])}, setting=["town", "temple"]), \
        [L("Wood", shell_, .3), L("Hide", heads, .7), L("Brass", brass, .35, 1), L("Wood_stand", stand, .45), L("Wood_stick_left", stick("l", 1, .12, -.08, 0), .5), L("Wood_stick_right", stick("r", -1, .09, -.11, .025), .5)]

# ------------------------------------------------------------------ guqin
@design("instruments/guqin")
def guqin():
    BK, BK_L = "#1d1a1b", "#332e2e"
    W = lambda y: 1.14*nspline([(0, .072), (.1, .078), (.3, .087), (.55, .092), (.8, .097), (.98, .105), (1.1, .098), (1.2, .092)])(y)
    ys = [0+1.2*i/12 for i in range(13)]
    body = [grp("plank", [lathe("turned", [0, 0, 0], [P(W(y), y) for y in ys], BK)], at=[0, 0, 0]),
            box("front_cut", [0, .6, .18], [.6, 1.4, .3], BK, mode="sub"), box("back_cut", [0, .6, -.172], [.6, 1.4, .3], BK_L, mode="sub")]
    for n, y, h in (("neck", .93, .13), ("waist", .36, .15)):
        body.append(grp(n, [cyl("bite", [.135, y, 0], .065, .4, BK, axis="z")], mode="sub", mirror="x"))
        body[-1] = grp(n, [S("cylinder", "bite", [W(y)+.045, y, 0], [.13, .3, h*1.3], BK, rotate=[90, 0, 0])], mode="sub", mirror="x")
    body += [box("head_round", [0, 1.215, 0], [.05, .05, .2], BK, mode="sub", rotate=[0, 0, 45]), box("tail_notch", [0, 0, 0], [.055, .09, .2], BK, mode="sub", round=.7)]
    wood = [box("yueshan", [0, 1.1, .037], [.168, .022, .022], "#5c2f1c", round=.2), box("longyin", [0, .085, .034], [.12, .018, .016], "#5c2f1c", round=.2),
            box("tail_cap", [0, .045, .026], [.1, .03, .012], "#5c2f1c", round=.3),
            grp("feet", [cyl("base", [.038, .28, -.045], .022, .05, "#5c2f1c", axis="z", round=.2)], mirror="x"),
            grp("pegs", [cyl("peg", [0, 1.12, -.043], .0105, .05, "#7a4428", axis="z", round=.3)], repeat=lin(7, 1, 1, .022, 0, 0))]
    ST = "#e6dcc0"
    strs = []
    for i in range(7):
        k = i-3
        strs.append(rod(f"s{i}", (k*.021, 1.11, .052), (k*.0145, .085, .044), .0036, ST))
        strs.append(rod(f"t{i}", (k*.021, 1.11, .052), (k*.021, 1.135, .02), .0036, ST))
    pearl = []
    ylen = lambda u: 1.1-u*1.015
    for i, u in enumerate((1/8, 1/6, 1/5, 1/4, 1/3, 2/5, 1/2, 3/5, 2/3, 3/4, 4/5, 5/6, 7/8)):
        y = ylen(u)
        x = -min(W(y), .09)+.012 if not (.87 < y < .99 or .29 < y < .43) else -.064
        d = .024 if i == 6 else .018 if i in (3, 9) else .0145
        pearl.append(cyl(f"hui{i}", [x, y, .0285], d/2, .008, "#e8ebe2", axis="z", round=.3))
    tas = []
    for i, x in enumerate((-.05, .05)):
        tas += [rod(f"cord{i}", (x*.8, 1.12, -.062), (x*1.3, 1.0, -.052), .006, "#a3261c"), lathe(f"tassel{i}", [x*1.3, .90, -.052], [[.02, 0], [.022, .03], [.012, .08], [.007, .1]], "#a3261c")]
    about = "Mass: a long thin black lacquer board standing head up, its sides bitten in at the neck and waist, the tail notched. Added: the two bridges, seven strings, thirteen pearl markers, seven pegs and two goose feet behind, two red tassels."
    return about, tags("guqin", ["chinese zither", "zither", "qin", "string instrument", "lute"], "held",
                       {"Wood": M("lumber", "lacquered", hollow=True), "Wood_fittings": M("lumber"), "Silk_strings": M("silk"), "Shell": M("shell"), "Silk_tassels": M("silk")}, setting=["home", "palace"]), \
        [L("Wood", body, .25), L("Wood_fittings", wood, .4), L("Silk_strings", strs, .5), L("Shell", pearl, .2), L("Silk_tassels", tas, .8)]

# ------------------------------------------------------------------ medicine cabinet
@design("furniture/cabinet_apothecary_chinese")
def cabinet_apothecary():
    C, CL, CD = "#6d3f25", "#82502f", "#3a2011"
    W, D, y0, y1 = .9, .42, .11, .96
    n = 4
    x0, x1, b0, t0 = -W/2+.045, W/2-.045, y0+.035, y1-.03
    cw, ch = (x1-x0)/n, (t0-b0)/n
    car = [B("case", -W/2, W/2, y0, y1, -D/2, D/2, C, .02),
           B("well", x0, x1, b0, t0, -D/2+.03, D/2+.1, CD, mode="sub"),
           grp("shelves", [box("sh", [0, (b0+t0)/2, .0], [x1-x0+.02, .026, D-.015], C)], repeat=lin(1, n+1, 1, 0, ch, 0)),
           grp("stiles", [box("st", [0, (b0+t0)/2, 0], [.026, t0-b0, D-.015], C)], repeat=lin(n+1, 1, 1, cw, 0, 0)),
           B("top", -W/2-.035, W/2+.035, y1-.005, y1+.04, -D/2-.02, D/2+.03, CL, .12),
           B("top_under", -W/2-.015, W/2+.015, y1-.025, y1, -D/2-.01, D/2+.012, C, .2),
           B("base_rail", -W/2-.012, W/2+.012, y0-.012, y0+.028, -D/2-.008, D/2+.012, CL, .2),
           grp("feet", [B("foot", W/2-.085, W/2+.008, 0, y0, D/2-.085, D/2+.008, C, .08), cyl("foot_curve", [W/2-.098, .0, D/2], .042, .2, CD, axis="z", mode="sub")], mirror="xz"),
           B("apron", -W/2+.06, W/2-.06, .068, y0, D/2-.03, D/2-.004, C, .1),
           grp("apron_cut", [cyl("c", [.19, .055, D/2], .028, .2, CD, axis="z")], mode="sub", mirror="x"),
           B("apron_mid", -.19, .19, .062, .075, D/2-.02, D/2+.02, CD, mode="sub"),
           grp("side_panel", [B("p", W/2-.012, W/2+.03, b0+.02, t0-.03, -D/2+.05, D/2-.05, CD, .03)], mode="sub", mirror="x")]
    dw, dh = cw-.03, ch-.03
    cx, cy = 0, (b0+t0)/2
    rep = lin(n, n, 1, cw, ch, 0)
    dr = [grp("drawers", [box("tray", [0, 0, -.002], [cw-.024, ch-.024, D-.052], C), box("front", [0, 0, D/2-.022], [dw+.012, dh+.012, .032], CL, round=.08),
                          box("field_cut", [0, 0, D/2-.004], [dw-.03, dh-.03, .012], CD, mode="sub"), box("field", [0, 0, D/2-.012], [dw-.048, dh-.048, .012], CL, round=.1)],
              at=[cx, cy, 0], repeat=rep)]
    hw = [grp("pulls", [cyl("plate", [0, 0, D/2-.003], .027, .012, BR, axis="z", round=.3), ball("knob", [0, 0, D/2+.01], [.03, .03, .028], "#3c342a"),
                        ball("pin", [0, 0, D/2+.024], [.012, .012, .01], BR_L)], at=[cx, cy, 0], repeat=rep)]
    about = "Mass: a square hardwood case under an overhanging top, on bracket feet with a shaped apron. Cut: sixteen drawer bays between shelves and stiles, sunk side panels. Added: sixteen drawers with stepped fronts and brass plate pulls."
    return about, tags("cabinet", ["apothecary cabinet", "medicine chest", "drawers", "chest of drawers", "herb cabinet"], "ground",
                       {"Wood": M("lumber", "lacquered", hollow=True), "Wood_drawers": M("lumber", "lacquered", hollow=True), "Brass_drawers": M("brass")},
                       parts={"drawers": part(["Wood_drawers", "Brass_drawers"], "slide", [0, cy, 0], [0, 0, 1])}, setting=["home", "shop"]), \
        [L("Wood", car, .45), L("Wood_drawers", dr, .4), L("Brass_drawers", hw, .35, 1)]

# ------------------------------------------------------------------ carved chest
@design("furniture/chest_carved_chinese")
def chest_carved():
    C, CL, CD = "#6f2f1f", "#96492e", "#44180e"
    W, D, y0, ys, y1 = .9, .46, .09, .40, .535
    body = [B("case", -W/2, W/2, y0, ys, -D/2, D/2, C, .02),
            B("base_rail", -W/2-.018, W/2+.018, y0-.012, y0+.035, -D/2-.018, D/2+.018, CL, .2),
            grp("feet", [B("foot", W/2-.11, W/2+.012, 0, y0, D/2-.09, D/2+.012, C, .08), cyl("curve", [W/2-.125, 0, D/2], .05, .2, CD, axis="z", mode="sub")], mirror="xz"),
            B("apron", -W/2+.09, W/2-.09, .055, y0, D/2-.022, D/2+.006, C, .2),
            B("panel", -W/2+.075, W/2-.075, y0+.065, ys-.035, D/2-.014, D/2+.05, CD, .03, mode="sub"),
            grp("side", [B("p", W/2-.012, W/2+.03, y0+.06, ys-.04, -D/2+.06, D/2-.06, CD, .03)], mode="sub", mirror="x"),
            B("well", -W/2+.035, W/2-.035, y0+.06, ys+.1, -D/2+.035, D/2-.035, CD, mode="sub")]
    def flower(n, x, y, z, r):
        return grp(n, [cyl("eye", [0, 0, .004], r*.34, .014, CL, axis="z", round=.3), grp("pet", [ball("p", [0, 0, 0], [r*.75, r*.75, .018], CL)], repeat=rad(6, r4(r*.66), "z"))], at=P(x, y, z))
    zf = D/2-.012
    rel = [flower("f0", -.225, .265, zf, .052), flower("f1", .225, .23, zf, .052), flower("f2", 0, .2, zf, .045)]
    for i, (cx, cy, r, a0, h, tl) in enumerate(((-.115, .215, .05, 200, -1, [(-.21, .19), (-.17, .17)]), (.11, .265, .05, 20, -1, [(.2, .29), (.17, .31)]),
                                               (-.30, .20, .036, 60, 1, [(-.23, .23)]), (.31, .275, .036, 240, 1, [(.24, .26)]),
                                               (-.10, .31, .026, 180, -1, [(-.2, .31), (-.15, .325)]), (.11, .175, .026, 0, -1, [(.2, .18), (.16, .165)]))):
        rel.append(curl(f"v{i}", cx, cy, zf, r, a0, h, .0105, CL, 1.05, tl))
    for i, (x, y, a) in enumerate(((-.32, .28, 40), (-.16, .285, -55), (.32, .19, 40), (.165, .2, -60), (-.05, .285, 75), (.05, .17, 75), (-.29, .165, -70), (.29, .32, -70))):
        rel.append(grp(f"leaf{i}", [almond("l", [0, 0, 0], .015, .036, .016, CL)], at=P(x, y, zf), rotate=[0, 0, a]))
    body += rel
    body.append(grp("panel_frame", [grp("o", [B("a", -W/2+.052, W/2-.052, y0+.046, ys-.016, D/2-.008, D/2+.012, CL, .1), B("b", -W/2+.072, W/2-.072, y0+.062, ys-.032, D/2-.05, D/2+.05, CD, mode="sub")])]))
    def corners(y, h, c=BR):
        return grp(f"corner{int(y*1000)}", [box("plate", [W/2-.024, y, D/2-.024], [.056, h, .056], c, round=.06),
                                           cyl("nf", [W/2-.056, y, 0], .012, 1, BR_D, axis="z", mode="sub"), cyl("ns", [0, y, D/2-.056], .012, 1, BR_D, axis="x", mode="sub"),
                                           ball("stud", [W/2-.022, y, D/2+.004], [.016, .016, .012], BR_L), ball("stud2", [W/2+.004, y, D/2-.022], [.012, .016, .016], BR_L)], mirror="xz")
    br = [corners(.125, .075), corners(.355, .07),
          grp("lockplate", [box("p", [0, 0, 0], [.09, .1, .014], BR, round=.1), S("cylinder", "low", [0, -.05, 0], [.09, .014, .07], BR, rotate=[90, 0, 0]),
                            box("slot", [0, -.035, .012], [.012, .04, .02], BR_D, mode="sub")], at=[0, ys-.05, D/2+.008]),
          grp("handles", [grp("h", [ball("e0", [0, .0, .055], [.03, .045, .045], BR), ball("e1", [0, .0, -.055], [.03, .045, .045], BR),
                                    sp("bail", [(.008, 0, .055, .011), (.022, -.05, .045, .011), (.024, -.062, 0, .011), (.022, -.05, -.045, .011), (.008, 0, -.055, .011)], BR_D)], at=[W/2+.004, .29, 0])], mirror="x")]
    lid = [B("lid", -W/2, W/2, ys+.003, y1, -D/2, D/2, C, .04), B("lid_lip", -W/2-.014, W/2+.014, ys+.004, ys+.03, -D/2-.012, D/2+.014, CL, .3),
           B("top_frame", -W/2+.03, W/2-.03, y1-.008, y1+.012, -D/2+.03, D/2-.03, CL, .1), B("top_field", -W/2+.055, W/2-.055, y1-.004, y1+.05, -D/2+.055, D/2-.055, CD, mode="sub"),
           B("front_line", -W/2+.06, W/2-.06, ys+.052, ys+.1, D/2-.008, D/2+.02, CD, .2, mode="sub")]
    top = []
    for i, (cx, cy, r, a0, h, tl) in enumerate(((-.11, .02, .075, 200, -1, [(-.30, -.03), (-.23, -.07)]), (.11, -.02, .075, 20, -1, [(.30, .03), (.23, .07)]),
                                               (-.27, .05, .048, 250, -1, [(-.2, .09)]), (.27, -.05, .048, 70, -1, [(.2, -.09)]))):
        top.append(curl(f"w{i}", cx, -cy, 0, r, a0, h, .012, CL, 1.1, [(x, -y) for x, y in tl]))
    lid.append(grp("top_relief", top+[grp("f", [ball("p", [0, 0, 0], [.04, .04, .022], CL)], repeat=rad(6, .034, "z")), ball("e", [0, 0, 0], [.03, .03, .026], CL)], at=[0, y1-.002, 0], rotate=[-90, 0, 0]))
    bl = [corners(.437, .06), corners(.508, .05),
          grp("hasp", [box("s", [0, 0, 0], [.055, .1, .016], BR_L, round=.3), ball("tip", [0, -.052, 0], [.055, .04, .016], BR_L), ball("pin", [0, -.035, .012], [.022, .03, .018], BR_D), ball("hinge", [0, .045, .006], [.07, .022, .022], BR)], at=[0, ys+.025, D/2+.022])]
    about = "Mass: a hardwood chest on bracket feet under a deep lid. Cut: sunk front, side and lid-top fields, the inside. Added: carved flowers and scrolling stems on front and lid, brass corner plates, shield lock plate with a hasp, side drop handles."
    return about, tags("chest", ["carved chest", "treasure chest", "trunk", "blanket chest", "storage box"], "ground",
                       {"Wood": M("lumber", "lacquered", hollow=True), "Brass": M("brass", hollow=True), "Wood_lid": M("lumber", "lacquered", hollow=True), "Brass_lid": M("brass", hollow=True)},
                       parts={"lid": part(["Wood_lid", "Brass_lid"], "hinge", [0, ys, -D/2], [1, 0, 0])}, setting=["home", "palace"]), \
        [L("Wood", body, .35), L("Brass", br, .35, 1), L("Wood_lid", lid, .35), L("Brass_lid", bl, .35, 1)]

# ------------------------------------------------------------------ altar table
@design("furniture/table_altar")
def table_altar():
    C, CL, CD = "#602a1a", "#7e3d26", "#38150b"
    W, D, H = 1.8, .46, .92
    top = [B("top", -W/2, W/2, H-.07, H, -D/2, D/2, C, .08),
           B("panel_line", -W/2+.2, W/2-.2, H-.006, H+.02, -D/2+.06, D/2-.06, CD, mode="sub"), B("panel", -W/2+.214, W/2-.214, H-.02, H-.001, -D/2+.074, D/2-.074, CL),
           B("edge_line", -W, W, H-.042, H-.03, D/2-.006, D/2+.1, CD, mode="sub"),
           grp("ends", [sp("flange_f", [(W/2-.06, H-.035, D/2-.035, .033), (W/2+.01, H-.022, D/2-.035, .034), (W/2+.052, H+.025, D/2-.035, .032), (W/2+.066, H+.085, D/2-.035, .026)], C),
                        sp("flange_b", [(W/2-.06, H-.035, -D/2+.035, .033), (W/2+.01, H-.022, -D/2+.035, .034), (W/2+.052, H+.025, -D/2+.035, .032), (W/2+.066, H+.085, -D/2+.035, .026)], C),
                        B("board", W/2-.02, W/2+.035, H-.06, H+.01, -D/2+.03, D/2-.03, C, .2),
                        rod("roll", (W/2+.058, H+.06, -D/2+.02), (W/2+.058, H+.06, D/2-.02), .026, CL), rod("web", (W/2+.02, H-.03, 0), (W/2+.056, H+.055, 0), .018, C)], mirror="x")]
    lx, lz = .62, D/2-.06
    legs = [grp("leg", [B("post", lx-.038, lx+.038, .06, H-.06, lz-.028, lz+.028, C, .18), B("bead", lx-.008, lx+.008, .08, H-.1, lz+.022, lz+.036, CL, .5)], mirror="xz"),
            grp("shoes", [B("sled", lx-.055, lx+.055, 0, .065, -D/2+.01, D/2-.01, C, .2), B("lift", lx-.1, lx+.1, -.01, .022, -.09, .09, CD, .5, mode="sub")], mirror="x"),
            B("apron", -lx, lx, H-.155, H-.06, lz-.012, lz+.016, CL, .03, mirror="z"),
            B("apron_end", lx, lx+.17, H-.12, H-.06, lz-.012, lz+.016, CL, .1, mirror="xz"),
            B("apron_bead", -lx, lx, H-.155, H-.138, lz-.004, lz+.026, C, .4, mirror="z")]
    # cloud-head spandrels on both sides of each leg
    sc = []
    for side, x0 in ((-1, lx-.036), (1, lx+.036)):
        pts = lambda *q: [(x0+side*x, H-.15+y) for x, y in q]
        sc += [B(f"web{side}", min(x0, x0+side*.075), max(x0, x0+side*.075), H-.215, H-.15, lz-.008, lz+.012, CL, .25),
               curl(f"cloud{side}", x0+side*.075, H-.185, lz+.002, .042, 90, -side, .0175, CL, 1.0, pts((0, -.11), (.012, -.06))),
               curl(f"cloud_b{side}", x0+side*.135, H-.165, lz+.002, .024, 90, -side, .0135, CL, .9, pts((.07, -.004)))]
    legs.append(grp("spandrels", sc, mirror="xz"))
    # pierced end panels between front and back legs
    pz = lz-.02
    panel = [B("frame", lx-.018, lx+.018, .15, .64, -pz, pz, CL, .1),
             B("open", lx-.1, lx+.1, .185, .605, -pz+.032, pz-.032, CD, .12, mode="sub")]
    fretwork = [torus("ring", (lx, .395, 0), (0, 0, 1), (0, 1, 0), .095, .019, CL, 16)]
    for i, a in enumerate((45, 135, 225, 315)):
        fretwork.append(rod(f"spoke{i}", (lx, .395+.09*sn(a), .09*cs(a)), (lx, .395+.205*(1 if sn(a) > 0 else -1), pz*.92*(1 if cs(a) > 0 else -1)), .017, CL))
    fretwork += [ball("boss", [lx, .395, 0], [.04, .075, .075], C), rod("v", (lx, .2, 0), (lx, .59, 0), .014, CL), rod("h", (lx, .395, -pz), (lx, .395, pz), .014, CL)]
    legs.append(grp("end_panels", [grp("pf", panel), *fretwork, B("str_hi", lx-.02, lx+.02, .66, .70, -lz, lz, C, .2)], mirror="x"))
    about = "Mass: a long narrow hardwood top whose ends roll upward, on two pairs of inset legs standing on floor runners. Added: aprons with cloud-head spandrels beside every leg, a sunk top panel, and a pierced fretwork panel between the legs at each end."
    return about, tags("table", ["altar table", "long table", "sideboard", "console table", "chinese table"], "ground", {"Wood": M("lumber", "lacquered", "carved")}, setting=["home", "temple"]), \
        [L("Wood", top+legs, .3)]

# ------------------------------------------------------------------ canopy bed
@design("furniture/bed_canopy")
def bed_canopy():
    C, CL, CD = "#6a2c1b", "#8c4329", "#3a160c"
    hx, hz = 1.04, .66
    base = [B("deck", -hx-.04, hx+.04, .40, .50, -hz-.04, hz+.04, C, .08), B("waist", -hx+.01, hx-.01, .34, .41, -hz+.01, hz-.01, CD),
            B("apron", -hx, hx, .24, .355, -hz, hz, CL, .03),
            B("apron_hollow_x", -hx+.12, hx-.12, .0, .29, -1, 1, CD, .25, mode="sub"), B("apron_hollow_z", -2, 2, .0, .29, -hz+.12, hz-.12, CD, .25, mode="sub"),
            grp("legs", [B("leg", hx-.13, hx+.005, .05, .36, hz-.13, hz+.005, C, .25), B("hoof", hx-.17, hx+.025, 0, .08, hz-.17, hz+.025, C, .45),
                         curl("knee_f", hx-.17, .25, hz-.012, .045, 0, -1, .019, CL, 1.0, [(hx-.06, .33), (hx-.1, .3)])], mirror="xz"),
            grp("cloud", [curl("c", .085, .262, hz-.006, .034, 180, -1, .016, C, 1.0, [(.0, .25)])], mirror="x"),
            B("edge_line", -hx-.1, hx+.1, .44, .455, hz+.028, hz+.2, CD, mode="sub")]
    mat = [B("mat", -hx+.075, hx-.075, .49, .515, -hz+.075, hz-.075, "#c9a864", .2)]
    T = 2.02
    px = [hx-.04, .56]
    posts = [grp("corner", [rod("p", (hx-.04, .48, hz-.04), (hx-.04, T, hz-.04), .036, C), ball("foot", [hx-.04, .515, hz-.04], [.12, .06, .12], CL),
                            rod("pb", (hx-.04, .48, -hz+.04), (hx-.04, T, -hz+.04), .036, C), ball("footb", [hx-.04, .515, -hz+.04], [.12, .06, .12], CL)], mirror="x"),
             grp("front", [rod("p", (.62, .48, hz-.04), (.62, T, hz-.04), .032, C), ball("foot", [.62, .515, hz-.04], [.11, .06, .11], CL)], mirror="x")]
    def lattice(n, u0, u1, y0, y1, axis, w):
        """Railing from u0 to u1: two rails, stiles and interlocked rectangles, in the plane z=w (axis x) or x=w (axis z)."""
        def bx(nm, a, b, c, d, t=.046, col=CL):
            return B(nm, a, b, c, d, w-t/2, w+t/2, col, .12) if axis == "x" else B(nm, w-t/2, w+t/2, c, d, a, b, col, .12)
        span = u1-u0; m = max(1, round(span/.5)); cw = span/m; h = y1-y0
        k = [bx("top", u0, u1, y1-.03, y1+.035, .062, C), bx("bottom", u0, u1, y0, y0+.048, .056, C)]
        def rp(nm, x0_, x1_, c_, d_, t=.046, col=CL):
            q = bx(nm, x0_, x1_, c_, d_, t, col); q["repeat"] = lin(m, 1, 1, cw, 0, 0) if axis == "x" else lin(1, 1, m, 0, 0, cw); return q
        q = bx("stile", (u0+u1)/2-.025, (u0+u1)/2+.025, y0, y1, .058, C); q["repeat"] = lin(m+1, 1, 1, cw, 0, 0) if axis == "x" else lin(1, 1, m+1, 0, 0, cw); k.append(q)
        mu = (u0+u1)/2; my = (y0+y1)/2; s = .044; a, b = mu-cw/2, mu+cw/2
        k += [rp("ra", mu-.1, mu+.1, my+.07, my+.07+s), rp("rb", mu-.1, mu+.1, my-.07-s, my-.07), rp("rc", mu-.1, mu-.1+s, my-.1, my+.1), rp("rd", mu+.1-s, mu+.1, my-.1, my+.1),
              rp("l", a, mu-.08, my-s/2, my+s/2), rp("r", mu+.08, b, my-s/2, my+s/2), rp("u", mu-s/2, mu+s/2, my+.09, y1), rp("d", mu-s/2, mu+s/2, y0, my-.09)]
        return grp(n, k)
    rails = [lattice("back", -hx+.04, hx-.04, .56, .98, "x", -hz+.04),
             grp("sides", [lattice("side", -hz+.04, hz-.04, .56, .98, "z", hx-.04)], mirror="x"),
             grp("front_rails", [lattice("fr", .62, hx-.04, .56, .98, "x", hz-.04)], mirror="x")]
    # canopy: frieze of pierced panels under a moulded cornice
    def frieze(n, half, axis, w):
        def put(a, b, c, d, t, col, nm, **k):
            return B(nm, a, b, c, d, w-t/2, w+t/2, col, **k) if axis == "x" else B(nm, w-t/2, w+t/2, c, d, a, b, col, **k)
        m = 5 if half > .8 else 3; cw = 2*half/m
        k = [put(-half, half, T-.21, T+.02, .046, CL, "board")]
        for i in range(m):
            u = -half+cw*(i+.5)
            k.append(put(u-cw/2+.04, u+cw/2-.04, T-.17, T-.035, .2, CD, f"hole{i}", mode="sub"))
        for i in range(m):
            u = -half+cw*(i+.5); cy = T-.102
            o = (lambda du, dy: (u+du, cy+dy, w)) if axis == "x" else (lambda du, dy: (w, cy+dy, u+du))
            ax = (1, 0, 0) if axis == "x" else (0, 0, 1)
            k += [torus(f"o{i}", (o(0, 0)), ax, (0, 1, 0), .052, .018, CL), rod(f"h{i}", o(-cw/2+.03, 0), o(cw/2-.03, 0), .016, CL), rod(f"v{i}", o(0, -.085), o(0, .085), .016, CL)]
        k += [put(-half, half, T-.225, T-.195, .06, C, "sill"), put(-half, half, T-.02, T+.025, .06, C, "lintel")]
        return grp(n, k)
    can = [frieze("ff", hx-.04, "x", hz-.04), frieze("fb", hx-.04, "x", -hz+.04), grp("fs", [frieze("s", hz-.04, "z", hx-.04)], mirror="x"),
           B("cornice", -hx-.035, hx+.035, T+.02, T+.075, -hz-.035, hz+.035, C, .12), B("crown", -hx-.075, hx+.075, T+.07, T+.125, -hz-.075, hz+.075, CL, .35),
           B("cap", -hx-.04, hx+.04, T+.12, T+.16, -hz-.04, hz+.04, C, .2), B("roof_sink", -hx+.08, hx-.08, T+.135, T+.3, -hz+.08, hz-.08, C, mode="sub")]
    # hanging spandrels under the frieze at the posts
    sp_ = []
    for x0, side in ((hx-.07, -1), (.595, -1), (.645, 1)):
        sp_.append(curl(f"cl{int(x0*100)}{side}", x0+side*.065, T-.285, hz-.04, .042, 90, side, .019, CL, 1.0, [(x0, T-.42), (x0+side*.01, T-.33)]))
        sp_.append(rod(f"sb{int(x0*100)}{side}", (x0, T-.235, hz-.04), (x0+side*.15, T-.215, hz-.04), .022, CL))
    can.append(grp("spandrels", sp_, mirror="x"))
    can.append(grp("front_drop", [curl("d", -.0, T-.27, hz-.04, .04, 90, 1, .018, CL, 1.0, [(.2, T-.215), (.09, T-.23)])], mirror="x"))
    about = "Mass: a broad low platform bed on hoof feet under a flat canopy carried by six posts. Added: cloud-carved apron and knees, a woven mat in the frame, lattice railings on back, ends and front corners, a pierced frieze all round, a stepped cornice and curled brackets under it."
    return about, tags("bed", ["canopy bed", "four poster bed", "chinese bed", "wedding bed"], "ground", {"Wood": M("lumber", "lacquered", "carved"), "Cane": M("reed")}, setting=["home", "palace"]), \
        [L("Wood", base+posts+rails+can, .35), L("Cane", mat, .8)]

for f in ("sh26b.py",):
    if (pathlib.Path(__file__).parent/f).exists(): exec((pathlib.Path(__file__).parent/f).read_text(encoding="utf-8"))

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh26/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in sys.argv[1:] or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        if t in SC:
            f = SC[t]; layers = [{**l, "shapes": up(l["shapes"], f)} for l in layers]
            for q in tg.get("sockets", {}).values(): q["at"] = P(*[v*f for v in q["at"]]); q["size"] = r4(q["size"]*f)
            for q in tg.get("parts", {}).values():
                if "pivot" in q: q["pivot"] = P(*[v*f for v in q["pivot"]])
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t], end=" ")
    mine.write_text(json.dumps(nums))
