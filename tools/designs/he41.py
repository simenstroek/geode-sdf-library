"""HE41 Chinese showpiece kits: bracket sets (dougong) and the Chinese dragon.
Usage: python tools/designs/he41.py [type ...]   (writes candidates/cNN.json; reuses the number it made before; "dougong_painted" is dougong's second candidate)

Bracket kit (module: steps of .25 out, tiers .225 high, arms .10 x .15): arm(), dou(), ang(), turned(); colours come from a scheme (WOOD or PAINT).
Dragon kit: dhead() a head in the round looking along +z (kz squashes it for a frontal relief, turn it sideways and bury half for a profile),
dbody() scaled body along a path, dleg() leg with a five-clawed foot, cloud(), wisp(). All work in unit size: put them in a group with `size`."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame, curve
from sh23 import M, tags, bx, count, floor, eave_disc, drip_tile, sin, cos, OCH, OCH_D, OCH_L

CH = "chinese/architecture/"

# ================================================================ bracket kit
WOOD = dict(arm=("#885a3c", "#7a4e35", "#926344"), dou="#a57249", dou_d="#8c5d3e", beam="#7c5036", end="#a97c54", ang="#9a6844", cut="#644029", edge=None)
PAINT = dict(arm=("#3f7a62", "#355f8c", "#3f7a62"), dou="#355f8c", dou_d="#2b4d74", beam="#3f7a62", end="#8f2f26", ang="#355f8c", cut="#2f5c4a", edge="#ddd5c0")
AH, AW, DH, TIER, STEP = .15, .10, .10, .225, .25       # arm height and width, block height, tier pitch, step out
def turned(n, kids, **k): return grp(n, kids, rotate=[0, -90, 0], **k)      # local +x becomes +z, local +z becomes -x

def arm(n, half, y, P, tier=0, z=0, w=AW, x0=None, hook0=True, hook1=True, boss=.10, boss0=None, saddle=True):
    """A bracket arm along x, bottom at y, tips at +-half (or x0..half): the lower corners are quarter rounds, the top is cut down between its blocks and the crossing."""
    a = -half if x0 is None else x0; col = P["arm"][tier % 3]
    def body(nm, i, ww, c):
        r = AH*.88; k = [bx("bar", a+i, half-i, y+i, y+AH-i, z-ww/2, z+ww/2, c)]
        def hook(nn, x, s): return grp(nn, [bx("corner", *sorted((x-s*r, x+s*.2)), y-.2, y+i+r, z-.2, z+.2, c), cyl("round", [x-s*(r+i), y+i+r, z], r, .6, c, axis="z", mode="sub")], mode="sub")
        if hook1: k.append(hook("hook", half, 1))
        if hook0: k.append(hook("hook0", a, -1))
        if saddle:
            for s, e, b in ((1, half, boss), (-1, -a, boss0 or boss)):
                p, q = b, e-.165
                if q-p > .04: k.append(bx("saddle", *sorted((s*p, s*q)), y+AH-.040-i, y+AH+.1, z-.2, z+.2, P["cut"] if not P["edge"] else c, mode="sub"))
        return grp(nm, k)
    return [body(n, 0, w, col)] if not P["edge"] else [body(n, 0, w, P["edge"]), body(n+"_face", .014, w+.010, col)]

def dou(n, at, P, s=.150, h=DH, **k):
    """Bearing block: square cap over a tapered foot; the next arm sits .025 into it."""
    x, y, z = at; kids = [box("cap", [0, h*.73, 0], [s, h*.54, s], P["dou"], round=.06), box("foot", [0, h*.25, 0], [s*.96, h*.5, s*.96], P["dou_d"], cone=.27, rotate=[180, 0, 0])]
    if P["edge"]: kids.append(box("line", [0, h*.52, 0], [s+.006, .014, s+.006], P["edge"]))
    return grp(n, kids, at=R([x, y, z]), **k)
def ludou(P, s=.34, h=.22):
    """The big block on the column head, with a hollow neck and a cross slot for the first arms."""
    k = [box("base", [0, .02, 0], [s*.74, .04, s*.74], P["dou_d"], round=.05), box("foot", [0, .085, 0], [s*.98, .11, s*.98], P["dou_d"], cone=.27, rotate=[180, 0, 0]), box("cap", [0, .175, 0], [s, .09, s], P["dou"], round=.05)]
    if P["edge"]: k.append(box("line", [0, .134, 0], [s+.008, .016, s+.008], P["edge"]))
    return grp("Ludou", k)
def ang(n, z, y, P, ln=.31, w=.092, tilt=33):
    """Slanting beak from (y, z) out and down along +z: hollowed on top, its lip flared and cut off."""
    c = P["ang"]; h = .125
    k = [box("bar", [0, 0, ln/2-.06], [w, h, ln+.12], c), cyl("hollow", [0, .47+h/2-.055, ln*.66], .47, .5, c, axis="x", mode="sub"), box("under", [0, -h/2-.045, ln+.02], [.5, .09, .36], c, mode="sub", rotate=[-13, 0, 0]),
         box("end", [0, 0, ln+.25], [.5, .5, .5], P["end"], mode="sub", rotate=[-20, 0, 0])]
    return grp(n, k, at=R([0, y, z]), rotate=[tilt, 0, 0])
def nose(n, z, y, P, w=AW):
    """Head of the top timber beyond its block: a stepped, slanted end."""
    c = P["arm"][0]
    return grp(n, [bx("bar", -w/2, w/2, y, y+AH+.035, z-.05, z+.21, c), box("slant", [0, y+AH+.10, z+.215], [.4, .16, .34], P["end"], mode="sub", rotate=[38, 0, 0]), box("under", [0, y-.03, z+.225], [.4, .12, .26], P["end"], mode="sub", rotate=[-36, 0, 0])])
def beam(n, x0, x1, y, z, P, h=.19, w=.15, e0=True, e1=True):
    k = [bx("beam", x0, x1, y, y+h, z-w/2, z+w/2, P["beam"], .05)]
    if P["edge"]: k += [bx("line", x0, x1, y+d, y+d+.016, z-w/2-.005, z+w/2+.005, P["edge"]) for d in (.018, h-.034)]
    return k
T = [.16+TIER*i for i in range(4)]            # arm undersides of tier 1..3, then the beam underside
D = [t+AH-.002 for t in T]                    # block undersides

def _dougong(P):
    out = [ludou(P)]
    xs = {0: (.33, .52, .66), 1: (None, .43, .62), 2: (None, None, .55)}          # half lengths: plane (step out) -> tier
    arms, blocks = [], []
    for p, ls in xs.items():
        for t, l in enumerate(ls):
            if not l: continue
            k = arm(f"arm{p}{t}", l, T[t], P, t, boss=.32 if l > .5 else .10); bl = [dou(f"dou{t}", [l-.078, D[t], 0], P, mirror="x"), dou(f"dou{t}c", [0, D[t], 0], P)]
            if l > .5: bl.append(dou(f"dou{t}m", [.235, D[t], 0], P, mirror="x"))
            g = grp(f"plane{p}_{t}", k+bl, at=[0, 0, STEP*p]); arms.append(g if p == 0 else grp(f"both{p}_{t}", [g], mirror="z"))
    pro = [q for t, l in enumerate((.33, .58, .58)) for q in arm(f"out{t}", l, T[t]+(.004), P, t+1, w=AW+.006)]
    out += arms+[turned("Outward", pro), dou("tip1", [0, D[0], STEP], P, mirror="z"), dou("tip2", [0, D[1], 2*STEP], P, mirror="z")]
    out += [ang("beak1", 2*STEP-.02, T[1]+.045, P), ang("beak2", 2*STEP+.04, T[2]+.045, P, .27), nose("head", 2*STEP+.06, T[3]-.035, P)]
    out += beam("wall_beam", -.75, .75, T[3], 0, P)+[grp("mid_beams", [bx("mid_beam", -.75, .75, T[3], T[3]+.14, STEP-.05, STEP+.05, P["arm"][1])], mirror="z"), grp("eave_beams", beam("eave_beam", -.75, .75, T[3], 2*STEP, P), mirror="z")]
    return out

ABOUT_D = ("Three tiers of separate timbers on a big bearing block (.34 square, stands on the column head or the lintel). Each tier: arms along the wall crossing arms that step out .25, quarter-round ends, tops cut down between tapered blocks, the next arm let .025 into its blocks. "
           "Two slanting beaks and a stepped head in front (+z). Repeats: one plane mirrored front to back, blocks mirrored. It carries the eave beam (z .50), the wall beam (z 0) and the inner beam (z -.50), undersides at .835, tops at 1.025, cut flat at x +-.75: "
           "one set over every column and one in the middle of the 3 m bay (pitch 1.5 m) and the beams run through. dougong_corner has the same heights, arms and beams.")
AKA_D = ["dougong", "bracket set", "bracket cluster", "roof bracket", "eave bracket", "chinese bracket"]
def dougong():
    return ABOUT_D, tags("bracket", AKA_D, "surface", {"Wood": M("lumber")}, setting=["temple", "palace"]), [L("Wood", _dougong(WOOD), .7)]
def dougong_painted():
    return "Painted in green and blue with light edges. "+ABOUT_D, tags("bracket", AKA_D+["painted bracket"], "surface", {"Wood": M("lumber", finish=["painted"])}, setting=["temple", "palace"]), [L("Wood", _dougong(PAINT), .55)]

def dougong_corner():
    """Outer corner at +x +z; the walls run to -x and to -z."""
    P = WOOD; out = [ludou(P)]
    def side(s):     # arms along x at z = s*step (s = -1 for the turned copy)
        k = []
        for p, ls in {0: (.33, .52, .66), 1: (None, .43, .62), 2: (None, None, .55)}.items():
            for t, l in enumerate(ls):
                if not l: continue
                far = {0: (.33, .58, .58)[t], 1: .25+.17, 2: .50+.17}[p]
                kids = arm(f"arm{p}{t}", far, T[t]+(.004 if s < 0 else 0), P, t+(s < 0), x0=-l, w=AW+(.006 if s < 0 else 0), boss=.10, boss0=.32 if l > .5 else .10)
                kids += [dou(f"d{t}a", [-(l-.078), D[t], 0], P)]+([dou(f"d{t}m", [-.235, D[t], 0], P)] if l > .5 else [])+([dou(f"d{t}c", [0, D[t], 0], P)] if p else [])
                k.append(grp(f"plane{p}_{t}", kids, at=[0, 0, s*STEP*p]))
                if p and s: k.append(grp(f"inner{p}_{t}", arm(f"in{p}{t}", -STEP*p+.05, T[t]+(.004 if s < 0 else 0), P, t+(s < 0), x0=-l-.10*(p == 2), hook1=False, saddle=False)+[dou(f"i{t}a", [-(l+.10*(p == 2)-.078), D[t], 0], P)], at=[0, 0, -s*STEP*p]))
        k += [grp("beaks", [ang("beak1", 2*STEP-.02, T[1]+.045, P), ang("beak2", 2*STEP+.04, T[2]+.045, P, .27)], rotate=[0, 90, 0])]
        k += beam("wall_beam", -.75, .12, T[3], 0, P)+beam("eave_beam", -.75, 2*STEP+.20, T[3]+(.004 if s < 0 else 0), s*2*STEP, P, w=.15+(.006 if s < 0 else 0))+beam("inner_beam", -.75, -2*STEP+.075, T[3], -s*2*STEP, P)
        k += [bx('mid_beam', -.75, STEP+.05, T[3], T[3]+.14, s*STEP-.05, s*STEP+.05, P['arm'][1]), bx('mid_beam_in', -.75, -STEP+.05, T[3], T[3]+.14, -s*STEP-.05, -s*STEP+.05, P['arm'][1])]
        return k
    q2 = math.sqrt(2)
    diag = [*arm("diag0", .33*q2, T[0]+.006, P, 2, w=.112), *arm("diag1", .56*q2, T[1]+.006, P, 0, w=.112), *arm("diag2", .56*q2, T[2]+.006, P, 1, w=.112)]
    out += [grp("Along_x", side(1)), turned("Along_z", side(-1)), dou("centre", [0, D[0], 0], P), dou("centre1", [0, D[1], 0], P), dou("centre2", [0, D[2], 0], P)]
    for j, (p, t) in enumerate(((1, 0), (2, 1), (2, 2))): out += [dou(f"corner{j}", [STEP*p, D[t]+.003, STEP*p], P, .17)] + ([dou(f"incorner{j}", [-STEP*p, D[t], -STEP*p], P, .17)])
    out += [grp("Diagonal", [turned("arms", diag), ang("beak1", 2*STEP*q2-.02, T[1]+.05, P, .34, .108), ang("beak2", 2*STEP*q2+.04, T[2]+.05, P, .30, .108),
                             bx("hip_beam", -.085, .085, T[3]-.01, T[3]+.235, -.62, 2*STEP*q2+.30, P["dou_d"], .05)], rotate=[0, 45, 0])]
    about = ("Corner set of dougong, for the column at an outer corner: column axis at the origin, walls run to -x and -z, the outer corner looks to +x +z. Same big block, three tiers of the same height (arm undersides .16, .385, .61), same arms, blocks, beaks and beams as dougong. "
             "Arms of both walls cross at every step (.25 and .50 out), and a diagonal row of arms with two beaks carries the hip beam. Beams at z and x .50, 0 and -.50 lie at .835 to 1.025 and are cut flat at x -.75 and z -.75, where the next dougong (1.5 m from the corner axis) goes on.")
    return about, tags("bracket", ["corner dougong", "corner bracket", "bracket set", "bracket cluster", "eave corner bracket"], "surface", {"Wood": M("lumber")}, setting=["temple", "palace"]), [L("Wood", out, .7)]

def bracket_hanging_post():
    P = WOOD; y0 = .34; ty = [y0+.15, y0+.15+TIER, y0+.15+2*TIER]
    def wing(s):
        e = .003 if s < 0 else 0; w = AW+2*e; k = []
        for t, l in enumerate((.36, .56)):
            k += [grp(f"arm{t}", arm(f"arm{t}", l, ty[t]+e, P, t+(s < 0), x0=-.10, hook0=False, boss=.13, w=w)), dou(f"dou{t}", [l-.078, ty[t]+AH-.002, 0], P)]
        k += beam("top_beam", -.11, .84, ty[2]+e, 0, P, h=.20, w=.16+2*e)
        k += [bx("back_low", -.10, .56, ty[0]+.02, ty[0]+.15, -s*.13-.045, -s*.13+.045, P["cut"], .05), bx("back_high", -.10, .80, ty[1]-.01, ty[1]+.14, -s*.13-.05, -s*.13+.05, P["dou_d"], .05)]
        return k
    bud = [lathe("bud", [0, 0, 0], [[.0, 0], [.050, .006], [.095, .028], [.130, .065], [.147, .105], [.145, .145], [.125, .185], [.098, .212], [.088, .226], [.100, .240]], "#8a5c3c"),
           *[box(f"lobe{i}", [0, .10, 0], [.008, .23, .4], P["cut"], rotate=[0, 180/7*i, 0], mode="seam", blend=.014) for i in range(7)],
           cyl("collar", [0, .245, 0], .118, .030, P["dou"], round=.35), cyl("neck", [0, .275, 0], .085, .06, P["arm"][1]),
           grp("leaves", [ball("leaf", [0, 0, 0], [.055, .085, .030], P["dou"], rotate=[14, 0, 0])], at=[0, .210, 0], repeat=rad(7, .118))]
    lud = grp("Cap", [ludou(P, .30)], at=[0, .285, 0])
    post = [bx("post", -.068, .068, .28, ty[2]+.23, -.068, .068, P["arm"][2], .05), box("post_cap", [0, ty[2]+.235, 0], [.21, .05, .21], P["dou"], round=.08)]
    front = bx("angle_strip", -.036, .036, y0+.12, ty[2]+.21, .04, .165, P["dou"], .1)
    out = [grp("Bud", bud), lud, *post, grp("strip", [front], rotate=[0, 45, 0]), grp("Wing_x", wing(1)), turned("Wing_z", wing(-1))]
    about = ("A short post hangs from the corner where two eave beams meet, at the origin; the wings run to +x and +z. Post, square bearing block, lotus bud turned with fourteen cut flutes under a ring of leaves. Each wing: two arms with quarter-round ends that step out .36 and .56 on tapered blocks, "
             "their tops cut down so that a shadow gap shows between the tiers, and the eave beam on top (.16 x .20, flat end); two plain tie beams behind. One wing built, the other turned.")
    return about, tags("bracket", ["hanging post", "lotus post", "corner bracket", "dougong", "eave bracket", "chuihua post"], "ceiling", {"Wood": M("lumber", finish=["carved"])}, setting=["temple", "home"]), [L("Wood", out, .68)]


# ================================================================ dragon kit (unit size)
DR = dict(C=OCH, G="#6b4310", D=OCH_L, E="#e6b45a", F=OCH_D)          # skin, cuts, locks and scales, horn teeth and claws, dark ground
def flat_z(x, kz):
    """The same shapes with every z (places and sizes) times kz: a frontal head becomes a relief."""
    if isinstance(x, list): return [flat_z(q, kz) for q in x]
    y = dict(x)
    if "points" in y: y["points"] = [[a, b, round(c*kz, 4), r] for a, b, c, r in y["points"]]
    if "at" in y: y["at"] = [y["at"][0], y["at"][1], round(y["at"][2]*kz, 4)]
    if "children" in y:
        if "rotate" not in y: y["children"] = flat_z(y["children"], kz)
    elif isinstance(y.get("size"), list) and "rotate" not in y: y["size"] = [*y["size"][:2], round(y["size"][2]*max(kz, .55), 4)]
    return y
def lock(n, pts, r, P, b=.004, line=True, side=(1, 0, 0), **k):
    """A flame lock: thick at the root, one parting along it, the tip drawn out."""
    a = np.array(pts, float); rr = np.interp(np.linspace(0, 1, len(a)), (0, .35, .7, 1), (r*.8, r*1.1, r*.72, .010))
    out = [spl(n, [(*p, q) for p, q in zip(a, rr)], P["D"], b, **k)]
    if line: out.append(spl(n+"_line", [(*(p+np.array(side)*q*1.02), .012) for p, q in zip(a[:-1], rr)], P["G"], .003, mode="sub", **k))
    return out
def dhead(P, kz=1.0, mane="back", whisker=True, eye_out=0.):
    """Chinese dragon head looking along +z, skull at the origin, about 1 long, .45 wide without the mane; upper and lower jaw stand apart round a dark throat."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; X = dict(mirror="x"); B_ = lambda n, pts, c=C, b=0, **k: spl(n, pts, c, b, **k)
    k = [ball("cranium", [0, .06, -.02], [.42, .36, .46], C), B_("snout", [(0, .06, .12, .145), (0, .03, .34, .112), (0, .035, .54, .098)], C, .05), box("upper_jaw", [0, -.015, .36], [.29, .12, .50], C, round=.7, blend=.04),
         ball("cheek", [.140, -.09, .03], [.20, .32, .30], C, blend=.05, **X), B_("jaw", [(.140, -.20, .02, .085), (.128, -.275, .18, .068), (.095, -.285, .38, .058), (.0, -.262, .52, .056)], C, .03, **X), box("jaw_floor", [0, -.275, .26], [.22, .08, .44], C, round=.6, blend=.03),
         ball("nose", [0, .100, .585], [.25, .15, .17], C, blend=.03), ball("wing", [.092, .085, .580], [.135, .125, .15], C, blend=.02, **X),
         ball("socket", [.172, .105, .200], [.17, .135, .18], G, mode="sub", blend=.012, **X), ball("nostril", [.088, .100, .655], [.070, .060, .08], G, mode="sub", blend=.006, **X),
         box("throat", [0, -.14, .09], [.23, .20, .24], G, round=.4)]
    k += [ball("eyeball", [.150+eye_out, .102, .195+eye_out], [.125]*3, E, **X), ball("pupil", [.196+eye_out, .102, .235+eye_out], [.050]*3, G, **X),
          B_("lid", [(.10, .075, .285, .012), (.165, .045, .270, .019), (.215, .055, .175, .018), (.222, .085, .09, .012)], C, .006, **X),
          B_("brow", [(.035, .150, .320, .022), (.110, .190, .285, .040), (.190, .205, .205, .046), (.235, .175, .100, .036), (.262, .165, .0, .012)], D, .008, **X), *[ball(f"brow_curl{i}", p, [.095, .085, .095], D, blend=.006, **X) for i, p in enumerate(([.085, .235, .235], [.150, .255, .165]))],
          *[ball(f"bridge{i}", [0, .172-.018*i, .315+.085*i], [.15-.016*i, .070, .080], D, blend=.008) for i in range(3)],
          B_("lip", [(0, -.030, .640, .026), (.085, -.030, .610, .026), (.140, -.050, .50, .024), (.150, -.075, .36, .025), (.175, -.085, .22, .028), (.198, -.150, .130, .030), (.180, -.215, .200, .024), (.150, -.225, .32, .022), (.110, -.235, .45, .022), (0, -.222, .575, .022)], D, .006, **X)]
    k += [B_("fang", [(.108, -.035, .575, .033), (.112, -.110, .590, .026), (.104, -.175, .575, .010)], E, **X), B_("fang_low", [(.085, -.235, .500, .030), (.088, -.160, .520, .023), (.084, -.105, .505, .010)], E, **X),
          B_("incisor", [(.036, -.035, .615, .026), (.036, -.090, .620, .012)], E, **X), *[ball(f"molar{i}", [.138+.006*i, -.105, .43-.075*i], [.045, .085, .062], E, **X) for i in range(3)],
          B_("tongue", [(0, -.215, .14, .055), (0, -.205, .34, .055), (0, -.180, .50, .040), (0, -.135, .58, .018)], C)]
    if mane == "back":
        horns = [B_("horn", [(.090, .200, .06, .046), (.125, .320, -.03, .042), (.165, .440, -.15, .036), (.180, .530, -.31, .026), (.190, .640, -.42, .011)], E, .01, **X), B_("tine", [(.150, .400, -.10, .033), (.185, .510, -.08, .026), (.195, .600, -.13, .011)], E, .008, **X), B_("tine_front", [(.108, .280, .0, .030), (.120, .365, .055, .022), (.125, .430, .050, .010)], E, .006, **X)]
        ls = [((.17, .170, -.06), (.24, .235, -.20), (.27, .225, -.36), (.27, .290, -.52)), ((.19, .080, -.05), (.275, .110, -.19), (.31, .075, -.36), (.32, .125, -.53)), ((.20, -.02, -.04), (.285, -.015, -.17), (.32, -.065, -.33), (.33, -.03, -.50)),
              ((.19, -.12, -.02), (.270, -.14, -.14), (.30, -.205, -.28), (.31, -.190, -.44)), ((.17, -.21, .0), (.235, -.26, -.10), (.255, -.340, -.21), (.265, -.350, -.35))]
        beard = [((.13, -.29, .10), (.150, -.36, .05), (.150, -.46, .02)), ((.115, -.32, .23), (.130, -.40, .20), (.125, -.49, .15)), ((.085, -.32, .36), (.095, -.405, .345), (.090, -.50, .29)), ((.030, -.30, .48), (.032, -.39, .490), (.028, -.49, .44))]
        crest = [y for i, (yy, z) in enumerate(((.225, .06), (.200, -.08), (.13, -.20))) for y in [B_(f"crest{i}", [(0, yy, z, .045), (0, yy+.075, z-.07, .036), (0, yy+.105, z-.17, .012)], D, .008)]]
        ls = [(l, (.75, .3, 0)) for l in ls]
    else:         # a fan round the face, for reliefs
        horns = [B_("horn", [(.085, .200, .06, .046), (.130, .310, .05, .044), (.205, .400, .05, .038), (.235, .500, .04, .028), (.215, .600, .02, .011)], E, .01, **X), B_("tine", [(.180, .375, .06, .032), (.280, .430, .05, .026), (.355, .500, .02, .011)], E, .008, **X)]
        ls = []
        for a, l, bend in ((34, .60, 16), (13, .62, 15), (-9, .60, 14), (-31, .55, 12), (-53, .47, 8)):
            u = lambda q, t: (q*cos(a+t), q*sin(a+t)-.01, -.05+.06*(q < .4)); d = np.array([-sin(a), cos(a), 0])*.0+np.array([0, 0, 1.0]); ls.append(((u(.21, 0), u(.21+(l-.21)*.36, -4), u(.21+(l-.21)*.7, 2), u(l, bend)), d))
        beard = [((.115, -.31, .22), (.150, -.41, .16), (.130, -.52, .08)), ((.040, -.31, .42), (.055, -.42, .30), (.035, -.56, .12))]
        crest = [B_("crest", [(0, .23, .10, .05), (0, .33, .08, .040), (0, .43, .04, .012)], D, .01)]
    ear = [grp("ear", [ball("leaf", [0, .085, 0], [.115, .24, .060], C), ball("cup", [0, .075, .030], [.066, .165, .045], G, mode="sub")], at=[.200, .130, .02], rotate=[-20, 25, -58], **X)]
    k += [q for i, (l, d) in enumerate(ls) for q in lock(f"mane{i}", l, .050, P, side=d, **X)]+[q for i, l in enumerate(beard) for q in lock(f"beard{i}", l, .036, P, line=False, **X)]+crest+ear+horns
    if whisker: k.append(B_("whisker", [(.120, .055, .60, .028), (.215, .060, .60, .024), (.285, -.010, .52, .021), (.275, -.095, .42, .018), (.330, -.150, .34, .015), (.390, -.120, .30, .010)] if mane == "back" else
                         [(.120, .050, .58, .028), (.230, .075, .50, .025), (.330, -.015, .36, .024), (.370, -.150, .24, .022), (.470, -.230, .16, .020), (.560, -.170, .12, .013)], E, **X))
    return flat_z(k, kz) if kz != 1 else k

def dbody(path, P, hand=1, z=0., step=1.0, t0=.1, fin=1.45, belly=1.15, tuft=True, fl=0.):
    """Scaled body in the xy plane, relief towards +z: path (x, y, r). hand: the back lies left (1) or right (-1) of the direction of travel, belly plates on the other edge. z: axis of the thick part, fl: level of the ground (the thin tail lies on it)."""
    C, G, D, E = P["C"], P["G"], P["D"], P["E"]; rm = max(q[2] for q in path); b = spl("body", [(x, y, min(z+.45*(rm-r), max(z, fl+.7*r)), r) for x, y, r in path], C); cv = np.array(curve(b["points"])); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv[:, :2], axis=0), axis=1))]
    def at(t):
        p = np.array([np.interp(t, s, cv[:, j]) for j in range(4)]); q = np.array([np.interp(t+.02, s, cv[:, j])-np.interp(t-.02, s, cv[:, j]) for j in range(2)]); q /= np.linalg.norm(q)
        return p, np.array([*q, 0]), np.array([-q[1], q[0], 0])*hand
    def plate(n, t, a, w, l, th, c, lift, tilt):
        p, d, o = at(t); r = p[3]; nn = o*sin(a)+np.array([0, 0, 1])*cos(a); return ball(n, R(p[:3]+nn*r*lift), R([w*r, l*r, th*r]), c, rotate=frame(nn, -d, tilt))
    out = [b]; end = s[-1]; t = t0; i = 0
    while t < end-.16:
        r = at(t)[0][3]
        for a in (((-22, 14, 50) if i % 2 else (-4, 32, 68)) if r > .085 else ((-14, 34) if i % 2 else (10, 60)) if r > .05 else (15,)): out.append(plate(f"scale{i}_{a}", t, a, .80 if r > .05 else 1.3, 1.25, .34, D if i % 2 else C, .93, 17))
        t += step*r; i += 1
    t = t0
    while t < end-.22: r = at(t)[0][3]; out.append(plate(f"belly{t:.2f}", t, -58, 1.02, 1.42, .32, E, .92, 15)); t += belly*r
    t = t0+.04; i = 0
    while t < end-.10:
        p, d, o = at(t); r = p[3]; h = max(r, .06); q = p[:3]+np.array([0, 0, r*.35]); out.append(spl(f"fin{i}", [(*(q+o*r*.85-d*h*.10), h*.36), (*(q+o*(r+h*.38)+d*h*.22), h*.25), (*(q+o*(r+h*.62)+d*h*.75), .010)], E)); t += fin*h; i += 1
    if tuft:
        p, d, o = at(end-.01); q = p[:3]+np.array([0, 0, .02])
        for j, (a, l) in enumerate(((-48, .17), (-8, .25), (34, .20))):
            v, w = d*cos(a)+o*sin(a), d*cos(a+30)+o*sin(a+30); out += lock(f"tail{j}", [q-d*.05, q+v*l*.5, q+v*l*.5+w*l*.55], .042, P, side=(0, 0, 1))
    return out
def dleg(n, pts, aim, P, r=.105, z=.03, cl=.17, elbow=None, thumb=1):
    """Leg in relief: haunch, shank, ankle and a palm with five hooked claws. pts: hip, knee, ankle, palm in xy. aim: which way the palm points (degrees)."""
    h, kn, an, pa = [np.array([*p, z+dz]) for p, dz in zip(pts, (0, .035, .045, .05))]; C, D, E = P["C"], P["D"], P["E"]
    k = [spl(n, [(*h, r*1.25), (*((h+kn)/2), r*1.06), (*kn, r*.80), (*an, r*.56), (*pa, r*.62)], C, .02), ball(n+"_palm", R(pa), [r*1.65, r*1.65, r*1.25], C, blend=.02)]
    for j, da in enumerate((-66, -24, 16, 56, 142*1)):
        a = aim+da*thumb; l = cl*(.8 if j == 4 else 1); b = 20*(1 if da < 0 else -1)*thumb; f = lambda q, g, dz: (*(pa[:2]+np.array([cos(a+g), sin(a+g)])*q), z+dz)
        k.append(spl(f"{n}_claw{j}", [(*f(r*.55, 0, .055), r*.40), (*f(l*.72, 0, .080), r*.36), (*f(l*1.12, b*.5, .060), r*.24), (*f(l*1.42, b*1.3, .02), .010)], E))
    for j, q in enumerate((.12, .42, .72)):
        d = (kn-h)/np.linalg.norm(kn-h); m = h+(kn-h)*q; rr = r*(1.25-.45*q); o = np.array([-d[1], d[0], 0])*(.35 if j % 2 else -.30); nn = np.array([0, 0, .9])+o; nn /= np.linalg.norm(nn)
        k.append(ball(f"{n}_scale{j}", R(m+nn*rr*.93), R([rr*1.25, rr*1.35, rr*.34]), D, rotate=frame(nn, -d, 16)))
    if elbow is not None:
        v = np.array([cos(elbow), sin(elbow), 0]); w = np.array([cos(elbow+28), sin(elbow+28), 0]); k += lock(n+"_flame", [kn-v*r*.3, kn+v*r*1.6, kn+v*r*1.7+w*r*1.5], r*.46, P, side=(0, 0, 1))
    return k
def scroll(n, x, y, r, hand, start, tail, P, z=.01, th=.16, turns=1.25):
    """Cloud curl: a round boss with a deep spiral, and a drawn-out tail (points in xy)."""
    pts = [(r*(1.02-.72*i/9)*cos(start+hand*360*turns*i/9), r*(1.02-.72*i/9)*sin(start+hand*360*turns*i/9), th/2+.006, r*.17*(1-.25*i/9)) for i in range(10)]
    k = [grp(n, [cyl("boss", [0, 0, 0], r, th, P["C"], axis="z", round=.3), spl("spiral", pts, P["G"], .004, mode="sub")], at=R([x, y, z]))]
    if tail: m = len(tail); k.append(spl(n+"_tail", [(*p, z, max(.010, r*.52*(1-i/(m-1))+.010)) for i, p in enumerate(tail)], P["C"], 0))
    return k
def cloud(n, x, y, s, P, turn=0, tail=True, **k):
    """Lucky cloud: two curls that turn towards each other, a round lobe over them, a tail below."""
    q = [*scroll("curl_l", -.105, 0, .095, 1, -60, None, P), *scroll("curl_r", .105, 0, .095, -1, 240, None, P), *scroll("curl_top", 0, .115, .088, 1, 200, None, P)]
    if tail: q += [spl("tail", [(.02, -.04, .03, .070), (-.05, -.13, .03, .055), (-.20, -.17, .03, .042), (-.34, -.12, .03, .015)], P["C"])]
    return grp(n, q, at=R([x, y, 0]), size=s, rotate=[0, 0, turn], **k)
def pearl(n, x, y, r, P, flames=(100, 40, 160)):
    k = [ball(n, [x, y, .03], [2*r, 2*r, 1.7*r], P["E"]), cyl(n+"_ring", [x, y, 0], r*.52, 2, P["G"], axis="z", mode="seam", blend=.012)]
    for j, a in enumerate(flames):
        p = lambda q, g: (x+q*cos(a+g), y+q*sin(a+g), .02); k.append(spl(f"{n}_flame{j}", [(*p(r*.9, -12), r*.34), (*p(r*1.5, 0), r*.26), (*p(r*2.1, 16), .010)], P["D"]))
    return k

def tile_end_dragon():
    P = DR; RO, sc = .20, .150
    plate = [cyl("disc", [0, 0, 0], RO, .075, OCH, axis="z", round=.12), cyl("field", [0, 0, .035], .152, .046, "#8a5614", axis="z", mode="sub"), grp("moulding", [cyl("o", [0, 0, .026], .156, .012, OCH_D, axis="z"), cyl("i", [0, 0, .026], .149, .1, OCH_D, axis="z", mode="sub")]),
             grp("rim_joints", [grp("ray", [box("j", [0, .178, .04], [.0025, .036, .2], "#7d5015")], repeat=None) if 0 else box("j", [0, 0, .12], [.0025, .5, .2], "#7d5015", rotate=[0, 0, 22.5*i]) for i in range(8)]+[cyl("keep", [0, 0, .1], .158, .5, OCH, axis="z", mode="sub")], mode="seam", blend=.0022)]
    path = [(.02, .30, .115), (.28, .27, .130), (.56, .13, .145), (.63, -.10, .150), (.44, -.27, .150), (.14, -.25, .150), (-.18, -.17, .148), (-.47, -.18, .142), (-.64, -.36, .130), (-.52, -.60, .116), (-.26, -.70, .100), (.04, -.735, .084), (.32, -.695, .066), (.54, -.56, .046), (.66, -.42, .026)]
    k = [grp("Body", dbody(path, P, 1, -.01, t0=.24, fl=-.03)), *dleg("fore", [(.50, .22), (.76, .24), (.80, .42), (.70, .56)], 105, P), *dleg("fore2", [(-.02, .06), (-.34, .03), (-.58, .13), (-.68, .30)], 100, P, elbow=200),
         *dleg("hind", [(-.10, -.24), (.02, -.46), (.24, -.50), (.36, -.47)], 5, P, r=.090, cl=.14), cloud("cloud0", -.79, -.12, .62, P, -80), cloud("cloud1", .72, -.32, .50, P, 100, tail=False)]
    k += [grp("Head", [grp("h", dhead(P, .50, "fan"), rotate=[-6, 0, 0])], at=[-.02, .47, .13], size=.80), *pearl("pearl", -.66, .62, .075, P, (150, 95))]
    body = plate+[grp("Dragon", [q for q in k if q]+[box("behind", [0, 0, -1.08], [4, 4, 2], P["G"], mode="sub")], at=[0, 0, .016], size=sc)]
    about = ("Mass: a thick glazed disc with a raised jointed rim, a moulding and a deep sunk field, standing on its edge. Relief: one dragon in an S that fills the field: face to the front in the upper half with horns, fan of flame locks, whiskers and beard; "
             "a body that keeps its thickness and tapers only at the tail, rows of tilted scales, belly plates on the inner edge, fin on the back, three legs in sight with five claws each, a flaming pearl, two clouds. Modelled 2 times life size.")
    return about, tags("tile_end", ["dragon tile", "eave tile", "roof tile end", "dragon medallion", "chinese plaque", "wadang"], "surface", {"Tile": M("roof_tile", finish=["glazed"])}, scale=2, setting=["temple", "palace"], depicts="dragon"), [L("Tile", [grp("Standing", body, at=[0, RO-.004, 0]), floor("#8a5614", 1)], .3)]

MB = dict(C="#d3d0c8", G="#8b877c", D="#dcd9d1", E="#e3e0d8", F="#aeaaa0")
def floor_dragon_medallion():
    P = MB; H = 1.0; sc = .74
    slab = [bx("slab", -H, H, 0, .20, -H, H, P["C"], .06), bx("inner", -.885, .885, .165, .5, -.885, .885, "#a9a59a", mode="sub"), grp("bead", [bx("o", -.855, .855, .10, .188, -.855, .855, P["C"]), bx("i", -.81, .81, 0, .5, -.81, .81, P["C"], mode="sub")]),
            bx("field", -.812, .812, .145, .5, -.812, .812, "#a9a59a", mode="sub")]
    slab += [grp("ring", [cyl("o", [0, .15, 0], .785, .075, P["C"]), cyl("i", [0, .16, 0], .748, .4, P["C"], mode="sub"), ], at=[0, 0, 0])]
    cr = [cloud("corner", 0, 0, .62, P, -45, tail=False), *[q for sx in (0,) for q in scroll("arm_a", .235, -.085, .062, -1, 150, [(.215, -.03), (.10, .0), (.0, .02)], P)], *scroll("arm_b", -.235, -.085, .062, 1, 30, [(-.215, -.03), (-.10, .0), (.0, .02)], P)]
    cr[0] = cloud("corner", 0, .02, .62, P, 0, tail=False)
    corner = grp("Corners", [grp("c", [grp("t", cr, rotate=[0, 0, -45])], at=[.625, .140, .625], rotate=[90, 0, 0])], mirror="xz")
    corner["children"][0]["rotate"] = [-90, 0, 0]; corner["children"][0]["children"][0]["rotate"] = [0, 0, -135]
    pol = lambda a, r: (r*cos(a), r*sin(a)); path = []
    for i in range(22):
        a = 84-15.6*i; q = i/21; rad_ = .665+.050*sin(4*(a-84)+20); rr = float(np.interp(q, (0, .12, .30, .62, .85, 1), (.118, .138, .150, .142, .095, .036))); path.append((*pol(a, rad_), rr))
    k = [grp("Body", dbody(path, P, 1, -.035, t0=.12)),
         *dleg("fore", [pol(46, .62), pol(40, .40), pol(62, .34), pol(75, .36)], 160, P, r=.095, cl=.13, elbow=-20), *dleg("fore2", [pol(22, .66), pol(8, .84), pol(-8, .87), pol(-17, .86)], -100, P, r=.080, cl=.10),
         *dleg("hind", [pol(-108, .62), pol(-112, .40), pol(-88, .36), pol(-72, .37)], 10, P, r=.095, cl=.13, elbow=170), *dleg("hind2", [pol(-140, .66), pol(-155, .84), pol(-170, .87), pol(-179, .86)], 95, P, r=.080, cl=.10),
         cloud("cloud", -.66, .50, .62, P, 40), *pearl("pearl", -.10, .0, .150, P, (180, 235, 300, 0, 60, 120))]
    k.append(grp("Head", [grp("h", dhead(P), rotate=[0, -90, 0])], at=[-.02, .60, -.02], rotate=[0, 0, 14], size=.62))
    drg = grp("Dragon", [grp("up", k, rotate=[-90, 0, 0])], at=[0, .140, 0], size=sc)
    joints = [bx("joint_x", -.004, .004, -.1, .6, -2, 2, P["G"], mode="seam", blend=.010), bx("joint_z", -2, 2, -.1, .6, -.004, .004, P["G"], mode="seam", blend=.010)]
    about = ("Four marble slabs, 2 x 2 m, let into a floor (top of the rim at .20). Cut: field sunk inside a stepped square rim, a round moulding, the cross joint through slabs and carving. Relief: one dragon runs round the ring after a flaming pearl in the middle, head in profile at the top, "
             "scaled body of even thickness that tapers into a tufted tail, fin outside, belly plates inside, four legs with five claws; a cloud of three curls with two arms in each corner (one, mirrored).")
    return about, tags("floor", ["dragon medallion", "carved floor", "dragon carving", "marble medallion", "paving"], "ground", {"Marble": M("marble", finish=["carved"])}, setting=["palace", "temple"], depicts="dragon"), [L("Marble", slab+[corner, drg, *joints, floor(P["C"], 4)], .6)]

def ridge_corner_dragon():
    P = DR; Lq = .60; th = 25; tt = math.tan(math.radians(th)); y0 = .20; q2 = math.sqrt(2)       # eave line height y0, eaves from the front corner back at 45 degrees
    def ys(z): return y0-z*tt      # z <= 0: up the slope
    ln = Lq/cos(th)
    def tilt(n, x0, x1, off0, off1, c, z0=.0, z1=-Lq, **k): return grp(n, [bx("s", x0, x1, off0, off1, z1/cos(th), -z0/cos(th), c, **k)], at=[0, y0, 0], rotate=[th, 0, 0])
    rolls = grp("rolls", [grp("r", [cyl("roll", [0, .015, -.40], .072, .84, OCH, axis="z"), cyl("collar", [0, .015, -.345], .080, .035, OCH_L, axis="z", round=.2)], rotate=[th, 0, 0], at=[0, y0, 0]), eave_disc("disc", [0, y0+.012, .025], .092, OCH, OCH_D, OCH_L)], at=[.30, 0, 0], repeat=lin(2, 1, 1, .30, 0, 0))
    half = [grp("sl", [tilt("pan", -.1, Lq, -.075, 0, OCH_D), tilt("course", -.1, Lq, -.02, .014, OCH, .0, -.30), rolls, drip_tile("drip0", [.30, y0-.01, .005], .19, .18, OCH, OCH_D, OCH_L), drip_tile("drip1", [.60, y0-.01, .005], .19, .18, OCH, OCH_D, OCH_L),
                        grp("clip", [box("half", [.75, .3, 0], [1.5, 1.8, 3], OCH)], rotate=[0, 45, 0], mode="intersect"), bx("end", -.9, .60, -.6, 1.2, -.60, .2, OCH, mode="intersect")], rotate=[0, 45, 0])]
    # local half plane: x' >= -z' is world x >= 0; a turned box does it
    half[0]["children"][-2]["rotate"] = [0, -45, 0]
    slopes = grp("Slopes", [grp("right", half)], at=[0, 0, 0], mirror="x")
    pr = math.degrees(math.atan(tt/q2)); zb = -Lq*q2
    def tube(n, off, r, z0, z1, c): return cyl(n, [0, off, (z0+z1)/2], r, z1-z0, c, axis="z", round=.06)
    ridge = grp("Ridge", [bx("base", -.105, .105, -.05, .10, -1.2, -.20, OCH), bx("band", -.128, .128, .10, .135, -1.2, -.20, OCH_L, .15), bx("neck", -.095, .095, .135, .17, -1.2, -.20, OCH_D), tube("roll", .20, .105, -1.2, -.20, OCH), *[tube(f"collar{i}", .20, .114, z, z+.035, OCH_L) for i, z in enumerate((-.52, -.80))],
                          box("joints", [0, .1, -.505], [.6, .6, .006], "#7d5015", mode="seam", blend=.008)], at=[0, y0, 0], rotate=[pr, 0, 0])
    yb = y0-.02
    ped = [bx("block", -.125, .125, yb, yb+.21, -.30, -.03, OCH), bx("block_band", -.150, .150, yb+.21, yb+.25, -.325, .0, OCH_L, .15), bx("block_top", -.118, .118, yb+.25, yb+.285, -.30, -.03, OCH_D, .1), eave_disc("front_disc", [0, yb+.09, -.02], .100, OCH, OCH_D, OCH_L), drip_tile("corner_drip", [0, y0-.02, .02], .20, .19, OCH, OCH_D, OCH_L)]
    s = .47; hy, hz = yb+.60, -.12
    neck_p = [(0, yb+.24, -.165, .118), (0, yb+.36, -.20, .108), (0, yb+.48, -.20, .100), (0, hy-.02, -.15, .088)]
    neck = [spl("neck", neck_p, OCH)]
    for i, y in enumerate((.32, .385, .45, .515)):
        for a in ((35, 80, 125) if i % 2 else (58, 102, 150)):
            d = np.array([sin(a), .12, cos(a)]); neck.append(ball(f"nscale{i}{a}", R(np.array([0, yb+y, -.19])+d*.104), [.085, .095, .032], OCH_L if i % 2 else OCH, rotate=frame(d, (0, 1, 0), 15), mirror="x"))
    neck += [ball(f"nbelly{i}", [0, yb+.315+.062*i, -.092-.012*i+.006*(i == 3)], [.125, .085, .038], P["E"], rotate=[-14, 0, 0]) for i in range(4)]
    neck += [q for i, (a, y) in enumerate(((150, .30), (115, .285), (75, .28))) for q in lock(f"base_curl{i}", [(.10*sin(a), yb+y+.03, -.17+.10*cos(a)), (.135*sin(a), yb+y+.05, -.17+.135*cos(a)), (.150*sin(a), yb+y+.10, -.17+.150*cos(a))], .026, P, line=False, mirror="x")]
    head = grp("Head", dhead(P), at=[0, hy, hz], rotate=[4, 0, 0], size=s)
    out = [slopes, grp("RidgeCut", [ridge, bx("back", -.4, .4, -.2, 1.2, zb+.03, .2, OCH, mode="intersect")]), *ped, grp("Neck", neck), head]
    about = ("Eave corner of a hip roof: two tiled slopes (25 degrees, pitch .30, rolls .072 as on roof_grey_tile) meet under the hip ridge, which runs along z and ends at the corner in a square block with a disc and a dragon head. The eaves run back from the corner at 45 degrees on both sides: turn the piece 45 degrees to fit a square building; "
             "each eave is .60 long and cut square. One slope built and mirrored. Head in the round on a scaled neck: open jaws with fangs and tongue, eyes under a lumpy brow, branched horns, five flame locks a side, whiskers and beard.")
    return about, tags("roof_corner", ["dragon head", "hip ridge", "eave corner", "ridge dragon", "roof dragon", "chinese roof"], "roof", {"Tile": M("roof_tile", finish=["glazed"])}, setting=["temple", "palace"], depicts="dragon"), [L("Tile", [grp("All", out, at=[0, .0, .42])], .3)]

# ================================================================ writing
TYPES = {"dougong": "brackets", "dougong_corner": "brackets", "bracket_hanging_post": "brackets", "dougong_painted": "brackets", "tile_end_dragon": "roofs", "ridge_corner_dragon": "roofs", "floor_dragon_medallion": "floors"}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x if v is not None]
    return x.item() if isinstance(x, np.generic) else round(x, 5) if isinstance(x, float) else x
NUM = {"dougong": "c01", "dougong_painted": "c02", "dougong_corner": "c01", "bracket_hanging_post": "c02", "tile_end_dragon": "c02", "ridge_corner_dragon": "c01", "floor_dragon_medallion": "c01"}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/CH/TYPES[t]/t.replace("_painted", "")/"candidates"; d.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM[t]}.json", "w"), indent=1); print(t, NUM[t], sum(count(x) for l in layers for x in l["shapes"]), end="; ")
if __name__ == "__main__": main(sys.argv[1:])
