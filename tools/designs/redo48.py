"""REDO 48: owl, hawk, crow, parrot, parakeet, seagull, swan, pelican.
Usage: python tools/designs/redo48.py [name ...]   (writes the candidate; no name: all)
`wing_rows` lays the rows of a folded wing in a frame of its own (s along the wing, t across it); `stump` is a sawn tree stump with bark, roots and rings."""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, rad, lathe, L
from people import rod, basis, spl, unit, V, T, put
from he01 import rot, euler, R
import beasts as B
from he04 import inflate
from animal_kit import patches
from redo07 import animal_out, flat
from redo13 import plate, plume, leg_bird
from redo18 import eye_pair
from redo30 import head_spot, facing
from redo45 import edged, two, alt, web_foot, talons
m_ = dict(mirror="x")
side, front, back, over, look, wrap, tone, shade = B.side, B.front, B.back, B.over, B.look, B.wrap, B.tone, B.shade
AN = "everyday/props/animals/"
FE = {"material": "feather", "hollow": True}
sn, cs = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))
FLESH = "#e2a894"
def ring_xz(n, r0, r1, y, h, c, at=(0, 0), **k):
    """A thin ring lying flat."""
    return grp(n, [cyl("o", [at[0], y, at[1]], r1, h, c), cyl("i", [at[0], y, at[1]], r0, h*2, c, mode="sub")], **k)
def stump(r, h, bark, wood, m=15, roots=((20, 1), (105, .9), (170, 1), (245, 1.1), (310, .85)), seed=3, at=(0, 0, 0)):
    """Sawn stump: bark in upright ridges, roots, a pale level top with year rings and a drying crack. Its top is at height h."""
    g = np.random.default_rng(seed); k = [cyl("core", [0, h/2, 0], r*.93, h+.2, bark)]
    for i in range(m):
        a = 360*(i+g.uniform(-.2, .2))/m; q = r*2*math.pi/m*g.uniform(.44, .60); w = g.uniform(-6, 6); f = g.uniform(.90, .96)
        k.append(spl(f"ridge{i}", [(r*f*1.10*sn(a), -.05, r*f*1.10*cs(a), q*1.15), (r*f*sn(a+w), h*.45, r*f*cs(a+w), q), (r*f*.98*sn(a-w*.4), h+.08, r*f*.98*cs(a-w*.4), q*.92)], (bark, shade(bark, .86), shade(bark, 1.10))[i % 3], q*.25))
    for i, (a, f) in enumerate(roots):
        q = r*.25*f; k.append(spl(f"root{i}", [(r*.86*sn(a), h*.60, r*.86*cs(a), q*.62), (r*.98*sn(a+3), h*.24, r*.98*cs(a+3), q), (r*1.20*f*sn(a+9), q*.10, r*1.20*f*cs(a+9), q*.90), (r*1.42*f*sn(a+16), -q*.25, r*1.42*f*cs(a+16), q*.55)], shade(bark, .95), q*.6))
    k += [box("ground", [0, -1, 0], [8*r, 2, 8*r], bark, mode="sub"), box("sawn", [0, h+.5, 0], [6*r, 1, 6*r], bark, mode="sub"), cyl("top", [r*.02, h-.03, r*.01], r*.86, .075, wood, round=.1)]
    k += [ring_xz(f"year{i}", r*x-.006, r*x+.006, h+.006, .016, shade(wood, .70), (r*.05, r*.03), mode="sub") for i, x in enumerate((.20, .40, .60))]
    k += [box("crack", [-r*.42, h, -r*.30], [r*.62, .05, .020], shade(wood, .5), rotate=[0, -38, 0], mode="sub")]
    return grp("Stump", k, at=at)
def wing_rows(Fw, root, ang, rows, x=-.05):
    """Rows of a folded wing seen from +x. root: (z, y) of the shoulder; ang: how far the wing's length points below the horizontal.
    rows: (name, s, [t ..], w, l, thick, [colours], edge colour or None, tilt, sink, fan, by); fan: how much each feather turns with its t; s may be a list."""
    al, pe = V(-cs(ang), -sn(ang)), V(sn(ang), -cs(ang)); s1 = side(1); out = []      # (z, y): along the wing, towards its front (lower) edge
    for n, s, ts, w, l, t, c, e, tilt, sink, fan, *by in rows:
        s = s if isinstance(s, list) else [s]*len(ts); rays = [s1(*(V(*root)+al*p+pe*q)) for p, q in zip(s, ts)]; fl = [V(by[1] if len(by) > 1 else x, *(al-pe*(fan*q))[::-1]) for q in ts]
        out += edged(n, Fw, rays, fl, w, l, t, c, e, tilt, sink, **({"by": by[0]} if by and by[0] else {})) if e else plume(n, Fw, rays, fl, w, l, t, c, tilt, sink)
    return out
def rows_on(n, F, table, flow, w, l, t, c, edge=None, tilt=6, sink=.5, amp=(1, .90)):
    """Staggered rows of broad feathers: table [(view function, height, [x ..])], flow(x) the way they point."""
    out = []
    for j, (v, y, xs) in enumerate(table):
        a = (f"{n}{j}_", F, [v(x, y) for x in xs], [flow(x) for x in xs], w, l, t, alt(c, len(xs), *amp))
        out += edged(*a, edge, tilt, sink) if edge else plume(*a, tilt, sink)
    return out
def split(groups, first):
    """Eye groups -> (iris only, the rest)."""
    a = [{**g, "children": g["children"][:1]} for g in groups]; b = [{**g, "children": g["children"][1:]} for g in groups]; return a, b


# ================================================================ owl (1 unit = 20 cm; the stump's top is y 0 until all is lifted by UP)
def owl():
    C, B1, B2, DK, LT, CR, BU, HO, UP = "#a07045", "#b38353", "#9a6c43", "#5e4029", "#dcbd8c", "#f3e6cc", "#dfc49a", "#3b322d", .46
    core = [ball("body", [0, .67, -.05], [.82, 1.12, .76], C, rotate=[14, 0, 0]), ball("breast", [0, .80, .13], [.76, .84, .58], C, blend=.12)]
    rear = [spl("rump", [(0, .44, -.26, .24), (0, .24, -.40, .15), (0, .12, -.46, .09)], C, .12)]
    th = [spl(f"thigh{q}", [(sg*.17, .42, .13, .19), (sg*.175, .20, .17, .125), (sg*.175, .09, .185, .085)], BU, .06) for q, sg in (("L", 1), ("R", -1))]
    at, ro = (0, 1.265, .10), (3, 15, 0)
    skull = [ball("skull", [0, .02, -.02], [.80, .64, .66], C), ball("nape", [0, -.10, -.08], [.70, .56, .58], C, blend=.10)]
    body = [*core, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .12; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # face: two shallow dishes with a dark scalloped ruff, a second ring and fine rays; the plane x = 0 cuts them where they meet
    RD = .232; dish = grp("dish", [ball("plate", [0, 0, 0], [2*RD, 2.26*RD, .20], DK), grp("ruff", [ball("tip", [0, 0, 0], [.074, .070, .080], shade(DK, 1.12))], at=[0, 0, .004], repeat=rad(19, RD*.99, "z")),
        ball("hollow", [0, 0, .515], [.98, 1.02, .98], CR, mode="sub"), ball("rise", [0, 0, 0], [.300, .312, .098], "#c08e58"), ball("inner", [0, 0, .515], [.955, .995, .955], CR, mode="sub"), cyl("ring", [0, 0, .035], .136, .040, "#c08e58", axis="z", round=.3), cyl("well", [0, 0, .060], .116, .040, CR, axis="z", mode="sub"),
        grp("rays", [box("ray", [0, 0, 0], [.0095, .062, .030], shade(BU, .88), rotate=[0, 0, 0])], at=[0, 0, .060], repeat=rad(20, .182, "z"), mode="sub")], at=[.158, .010, .292], rotate=[-2, 24, 0])
    face = [grp("Face", [dish], mirror="x")]
    hF = B.Hide([*skull, dish]); ec, ey = eye_pair(hF, (.158, .010, .292), 24, 2, .083, .080, .074, 0, "#f0a21e", CR, "#3a2a1f", (.60, .60), .030, face=.25); amber, dark = split(ey, 1)
    HM = B.Hide([*skull, grp("m", [dish], mirror="x")]); brow = [{**B.lay(n, HM, front, p, q, [x*.15 for x in q], CR, .008), **m_} for n, p, q in (("brow", [(.022, -.050), (.026, .045), (.058, .135), (.115, .215), (.175, .255)], [.010, .016, .020, .017, .010]), ("brow_in", [(.012, .060), (.024, .150), (.060, .240)], [.013, .018, .010]))]
    beak = [spl("upper", [(0, .000, .335, .040), (0, -.045, .398, .046), (0, -.105, .412, .032), (0, -.155, .388, .011)], "#d8b04e"), spl("lower", [(0, -.085, .345, .026), (0, -.128, .352, .012)], "#a98236"), ball("nostril", [.030, -.040, .405], [.014, .020, .020], "#5d4417", mode="sub", **m_)]
    cap = []
    for j, (v, y, xs) in enumerate(((over, .16, (-.11, .11)), (over, .05, (-.22, 0, .22)), (over, -.08, (-.12, .12)), (back, 1.50, (-.23, 0, .23)), (back, 1.42, (-.26, -.09, .09, .26)), (back, 1.29, (-.18, 0, .18)))):
        cap += edged(f"cap{j}_", F, [v(x+.01, y) for x in xs], [(x*.8, -.3 if v is over else -1, -1) for x in xs], .175, .21, .028, alt(B1, len(xs), 1, .88), DK, 1.5 if v is over else 5, .70 if v is over else .55, by=.12)
    # wings: broad and round, held close, their tips crossing over the tail
    wing = [ball("wing", [.345, .660, -.135], [.22, .56, 1.02], C, rotate=[-62, 0, 0], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.095, 1.06), 62
    fw = wing_rows(Fw, rt, an, [("primary", .52, [-.10, -.03, .04], .125, [.58, .58, .54], .032, [DK, shade(DK, 1.3), DK], LT, 0, .05, 0, .10, -.20),
        ("secondary", .43, [-.165, -.07, .025, .115], .130, [.36, .39, .39, .36], .032, alt(B2, 4, .92, .80), LT, 2, .15, .5),
        ("greater", .245, [-.185, -.08, .03, .14], .145, .285, .030, alt(B2, 4, 1.06, .94), LT, 5, .35, .5), ("median", .10, [-.13, -.01, .11], .155, .245, .030, alt(B1, 3, 1, .90), LT, 7, .30, .5), ("lesser", -.02, [-.05, .07], .155, .21, .028, alt(B1, 2, 1.08, 1), LT, 8, .35, .4)])
    fw += [ball("bend", [.330, .960, .080], [.20, .32, .28], C, rotate=[-30, 14, 4], blend=.05)]
    bk = rows_on("back", F, [(back, 1.10, (-.20, 0, .20)), (back, .97, (-.10, .10)), (back, .85, (-.20, 0, .20)), (back, .71, (-.10, .10)), (back, .57, (-.19, 0, .19)), (back, .44, (-.10, .10))], lambda x: (x*.1, -1, -.35), .20, .25, .028, B1, LT, 6, .4)
    # breast: buff feathers, each with a dark streak down its middle
    br = []
    for j, (y, xs, l) in enumerate(((.985, (-.24, -.08, .08, .24), .20), (.875, (-.30, -.155, 0, .155, .30), .21), (.755, (-.23, -.08, .08, .23), .22), (.635, (-.28, -.145, 0, .145, .28), .21), (.515, (-.20, -.07, .07, .20), .20), (.40, (-.06, .06), .18))):
        ry, fl = [front(x, y) for x in xs], [(x*.35, -1, -.05) for x in xs]
        br += plume(f"breast{j}_", F, ry, fl, .175, l, .028, alt(BU, len(xs), 1.05, .96), 6, .55)+plume(f"streak{j}_", F, [front(x*1.01, y-.045) for x in xs], fl, .036, l*.62, .024, DK, 6, -.62, bevel=1)
    feet, claws = [], []
    for q, sg in (("L", 1), ("R", -1)):
        o, ts = (sg*.175, .085, .215), [(.200, sg*38), (.225, sg*2), (.195, sg*-32)]; feet.append(ball("foot"+q, [o[0], .062, o[2]], [.20, .15, .20], BU, blend=.05))
        for i, (l, a) in enumerate([*ts, (.14, 180)]):
            d = V(sn(a), 0, cs(a)); P = lambda s_, y: R(V(o[0], y, o[2])+d*l*s_); feet += [spl(f"toe{q}{i}", [(*P(.1, .070), .046), (*P(.55, .068), .046), (*P(.95, .044), .040)], shade(BU, 1.03), .02), *([plate(f"tuft{q}{i}", P(.10, .108), d-V(0, .22, 0), (0, 1, 0), .072, .135, .026, shade(BU, .92))] if i < 3 else [])]
        claws += talons("talon"+q, o, ts, .052, .78, HO, .62)
        br += plume(f"shin{q}", F, [front(sg*.175+x, y) for x, y in ((-.06, .27), (.06, .27), (0, .20))], (0, -1, .1), .12, .16, .026, alt(BU, 3, 1.02, .92), 8, .5)+plume(f"trouser{q}", F, [side(sg)(z, y) for z, y in ((.20, .47), (.07, .46), (.16, .34), (.12, .22))], (0, -1, .05), .145, .19, .028, alt(BU, 4, .98, .90), 6, .5)
    tl = [y for i, (x, dy, sx, nx, l) in enumerate(((0, .012, 0, 0, .46), (.050, -.004, .08, .14, .45), (.095, -.022, .17, .30, .42))) for y in (plate(f"tail_end{i}", (x, .235+dy, -.37), (sx, -1, -.62), (nx, .62, -1), .140, l+.03, .026, LT, **({} if i == 0 else m_)), plate(f"tail{i}", (x, .235+dy, -.37), (sx, -1, -.62), (nx, .62, -1), .134, l, .034, shade(DK, (1.25, 1.05)[i % 2]), **({} if i == 0 else m_)))]
    tl += [plate("cover", (0, .37, -.36), (0, -1, -.5), (0, .5, -1), .22, .26, .032, B2), plate("cover_side", (.11, .37, -.33), (.08, -1, -.5), (.5, .5, -1), .18, .25, .032, B1, **m_)]
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"owl", "c02", "Brown owl sitting upright on a sawn stump, its big round head a little turned. Drawn in units of 20 cm inside a shrunk group. Mass: egg-shaped body leaning forward over the feet, broad head without a neck. Cut: the face is two shallow dishes scooped from dark plates, with fine rays, which meet in the middle; lids, nostrils, year rings and a crack in the stump. Added: scalloped ruff, cream brows and whiskers, small hooked beak; buff breast feathers each with a dark streak; round wings in rows of feathers with light edges, short tail; feathered feet with dark talons. Repeat: ruff and rays. Mirror: face, wings, tail.",
               "owl", ["barn owl", "hoot"], ["forest"], [("Meat", up(inflate(core, -.055, FLESH)), .6), ("Feather_brown", up([*core, *rear, *sk, *two(wing), *two(fw), *bk, *cap, *tl]), .85), ("Feather_cream_face", up([*th, *feet, *br, H("Face", [*face, *brow]), H("Lids", ec)]), .85), ("Horn_beak_claws", up([*claws, H("Beak", beak)]), .45), ("Eyes", up([H("Pupils", dark)]), .10), ("Amber_eyes", up([H("Iris", amber)]), .15), ("Wood_stump", [stump(.45, UP, "#7a5a3f", "#d2a873", at=(0, 0, .11))], .85)],
               {"Meat": "meat", "Feather_brown": FE, "Feather_cream_face": FE, "Horn_beak_claws": "horn", "Eyes": "obsidian", "Amber_eyes": "amber", "Wood_stump": "wood"}, .2)
    head_spot(AN+"owl", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .13, -.02), .76, .2, facing(ro))


# ================================================================ hawk (1 unit = 40 cm; the stump's top is y 0 until all is lifted by UP)
def hawk():
    C, B1, B2, DK, LT, CR, SP, RU, YE, UP = "#8a6242", "#92694a", "#7a5438", "#4e3727", "#c79c6c", "#eed9b4", "#8a4f2c", "#bf5a30", "#efb52e", .40
    core = [ball("body", [0, .77, -.09], [.55, .56, 1.04], C, rotate=[-66, 0, 0]), ball("breast", [0, .90, .045], [.54, .68, .46], C, blend=.10)]
    neck = [spl("neck", [(0, 1.08, .00, .245), (0, 1.25, .065, .185), (0, 1.36, .100, .160)], C, .10)]
    rear = [spl("rump", [(0, .52, -.23, .18), (0, .37, -.34, .115), (0, .29, -.40, .070)], C, .10)]
    th = [spl(f"thigh{q}", [(sg*.135, .64, .05+dz*.4, .165), (sg*.145, .43, .075+dz*.7, .118), (sg*.140, .27, .03+dz, .062)], CR, .05) for q, sg, dz in (("L", 1, -.03), ("R", -1, .03))]
    at, ro = (0, 1.445, .150), (2, -26, 0)
    skull = [ball("skull", [0, 0, -.015], [.268, .250, .335], C), ball("face", [0, -.022, .080], [.200, .190, .200], C, blend=.04), ball("nape", [0, -.060, -.080], [.262, .250, .250], C, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    bib = patches("bib", [*core, neck[0], *th], [ball("chest", [0, .86, .34], [.44, .82, .52], CR), ball("belly", [0, .52, .24], [.40, .42, .50], CR), *th], CR, .006, blend=.03)
    # breast: cream, a band of dark drops across the belly, fine streaks above
    br = []
    for j, (y, xs, l) in enumerate(((1.13, (-.12, 0, .12), .17), (1.02, (-.185, -.062, .062, .185), .18), (.90, (-.125, 0, .125), .18), (.79, (-.19, -.064, .064, .19), .18), (.68, (-.125, 0, .125), .17), (.57, (-.06, .06), .16))):
        ry, fl = [front(x, y) for x in xs], [(x*.4, -1, -.08) for x in xs]; br += plume(f"breast{j}_", F, ry, fl, .140, l, .022, alt(CR, len(xs), 1, .91), 6, .45)
        if j < 2: br += plume(f"streak{j}_", F, [front(x, y-.05) for x in xs], fl, .026, l*.55, .020, SP, 6, -.60, bevel=1)
        else: br += plume(f"drop{j}_", F, [front(x+.012*(-1)**i, y-.070) for i, x in enumerate(xs)], [V(*f)+V(.12*(-1)**i, 0, 0) for i, f in enumerate(fl)], [.046+.008*(i % 2) for i in range(len(xs))], [.088-.012*(i % 2) for i in range(len(xs))], .021, shade(SP, .85), 6, -.72, bevel=1)
    for q, sg, dz in (("L", 1, -.03), ("R", -1, .03)):
        br += plume(f"trouser{q}", F, [*(front(sg*x, y) for x, y in ((.09, .46), (.20, .46), (.145, .35))), *(side(sg)(z+dz, y) for z, y in ((.12, .50), (.00, .48), (.06, .36), (.17, .62), (.06, .62), (-.05, .61)))], [(0, -1, -.06)]*6+[(0, -1, .05)]*3, .115, .17, .022, alt("#dcab78", 9, 1, .90), 6, .5)
    # hood: brown rows that run from the crown over the nape
    hd = rows_on("nape", F, [(back, 1.485, (-.06, .06)), (back, 1.41, (-.12, 0, .12)), (back, 1.33, (-.17, -.06, .06, .17)), (back, 1.22, (-.12, 0, .12))], lambda x: (x*.4, -1, -.25), .115, .165, .022, B1, DK, 2.5, .62)
    for sg in (1, -1): hd += edged(f"neck{sg}_", F, [side(sg)(z, y) for z, y in ((.06, 1.30), (-.03, 1.22), (.09, 1.20))], (0, -1, -.15), .115, .17, .022, alt(B1, 3, .96, 1.05), DK, 5, .5)
    # wings: long and narrow, the shoulder high
    wing = [ball("wing", [.248, .765, -.185], [.16, .40, 1.06], C, rotate=[-62, 0, 0], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.060, 1.165), 62
    fw = wing_rows(Fw, rt, an, [("primary", .60, [-.055, .000, .055], .100, [.60, .60, .56], .028, [DK, shade(DK, .78), DK], None, 0, .05, -.4, 0, -.16),
        ("secondary", .47, [-.120, -.045, .030, .100], .102, [.36, .38, .38, .35], .028, alt(B2, 4, .86, .74), LT, 2, .15, .4),
        ("greater", .275, [-.135, -.055, .025, .110], .115, .275, .026, alt(B2, 4, 1.02, .90), LT, 5, .30, .4), ("median", .13, [-.110, -.015, .080], .125, .235, .026, alt(B1, 3, 1, .90), LT, 7, .28, .4), ("lesser", .01, [-.060, .040], .130, .20, .024, alt(B1, 2, 1.1, 1), LT, 8, .30, .3)])
    fw += [ball("bend", [.248, 1.045, .055], [.13, .28, .22], C, rotate=[-30, 14, 4], blend=.04)]
    bk = rows_on("back", F, [(back, 1.10, (-.19, -.065, .065, .19)), (back, 1.00, (-.12, 0, .12)), (back, .89, (-.18, -.06, .06, .18)), (back, .77, (-.12, 0, .12)), (back, .65, (-.06, .06))], lambda x: (x*.1, -1, -.42), .140, .20, .024, B2, LT, 5, .4)
    # tail: a narrow fan of rust-red feathers, each with a dark band near its pale tip
    tl = []
    for i, (x, dy, sx, nx, l) in enumerate(((0, .012, 0, 0, .60), (.034, .000, .055, .10, .60), (.066, -.014, .115, .22, .585), (.094, -.032, .185, .36, .56))):
        p, d, n, g = V(x, .40+dy, -.315), unit(V(sx, -1, -.78)), V(nx, .78, -1), {} if i == 0 else m_
        tl += [plate(f"tail_tip{i}", p, d, n, .112, l+.030, .018, CR, **g), plate(f"tail{i}", p, d, n, .106, l, .030, shade(RU, (1, .87)[i % 2]), **g), box(f"band{i}", R(p+d*(l-.075)), [.107, .036, .036], DK, rotate=euler(np.column_stack([np.cross(unit(n-d*(n@d)), d), unit(n-d*(n@d)), d])), **g)]
    tl += [plate("cover", (0, .50, -.285), (0, -1, -.70), (0, .7, -1), .16, .25, .028, B1), plate("cover_side", (.085, .49, -.265), (.06, -1, -.70), (.5, .7, -1), .14, .24, .028, B2, **m_), *plume("vent", F, [front(0, .44)], (0, -1, -.7), .20, .20, .026, CR, 2, .5)]
    # head: flat crown, straight brow, short hooked beak out of a yellow cere
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.09, .012, .085), 62, 3, .039, .031, .031, -4, "#d99430", shade(C, .82), "#33241a", (.66, .66), .004, face=.35)
    brow = [spl("brow", [(.040, .044, .160, .014), (.070, .054, .130, .021), (.092, .061, .075, .022), (.100, .058, .015, .012)], C, .022, **m_)]
    beak = [grp("upper", [spl("hook", [(0, -.006, .185, .052), (0, -.012, .240, .046), (0, -.040, .288, .031), (0, -.085, .300, .017), (0, -.110, .292, .010)], "#dba636", .02), box("gape", [0, -.150, .160], [1, .180, .240], "#dba636", mode="sub", rotate=[4, 0, 0])]), spl("tip", [(0, -.044, .291, .0315), (0, -.087, .302, .0195), (0, -.114, .293, .0115)], "#4b4542"), spl("lower", [(0, -.058, .150, .030), (0, -.064, .210, .024), (0, -.070, .252, .012)], "#c08f2e")]
    cere = [ball("cere", [0, -.008, .172], [.112, .116, .110], YE), B.muscle("gape_edge", (.042, -.052, .110), (.034, -.052, .195), .018, .018, YE, .004, **m_), ball("nostril", [.046, .006, .208], [.018, .015, .022], "#7a5412", mode="sub", **m_)]
    legs, claws = [], []
    for q, sg, dz, tu in (("L", 1, -.03, 12), ("R", -1, .03, -4)):
        an_, ts = (sg*.145, .075, .065+dz), [(.200, sg*44+tu), (.245, sg*4+tu), (.200, sg*-36+tu)]
        a, _ = leg_bird("leg"+q, (sg*.140, .30, .02+dz), an_, .042, ts, YE, YE, 6, .62, .86, .005, 1.0); legs += a; claws += talons("talon"+q, an_, ts, .042, .72, "#2c2826")
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"hawk", "c02", "Red-tailed hawk standing slim and upright on a sawn stump, its flat-browed head turned to its right. Drawn in units of 40 cm inside a shrunk group. Mass: narrow body leaning back, small head without much neck, feathered thighs over bare yellow shanks. Added: a cream front as a proud patch with rows of feathers, streaks above and a band of dark drops across the belly; rows of brown feathers with dark edges over the nape, light edges on back and wing coverts; long dark flight feathers; tail a narrow rust-red fan with a dark band and pale tips; straight brow, yellow cere and beak with a dark hook; scaled shanks, hooked talons. Cut: gape, nostrils, lids, rings and crack of the stump. Mirror: wings, tail, face.",
               "hawk", ["falcon", "bird of prey"], ["forest"], [("Poultry", up(inflate(core, -.045, FLESH)), .6), ("Feather", up([*body, *sk, bib, *br, *hd, *two(wing), *two(fw), *bk, *tl, H("Head", [*brow, *ec])]), .85), ("Skin", up([*legs, H("Cere", cere)]), .6), ("Horn", up([*claws, H("Beak", beak)]), .45), ("Eyes", up([H("Eyes", ey)]), .10), ("Wood", [stump(.36, UP, "#75573e", "#cfa36c", 13, ((35, 1), (120, 1.1), (200, .9), (285, 1.05)), 8, (0, 0, .07))], .85)],
               {"Poultry": "poultry", "Feather": FE, "Skin": "skin", "Horn": "horn", "Eyes": "obsidian", "Wood": "wood"}, .4)
    head_spot(AN+"hawk", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .046, -.015), .312, .4, facing(ro))


# ================================================================ crow (1 unit = 20 cm)
def crow():
    C, W1, W2, DK, SH, LG = "#4f5873", "#68779f", "#566384", "#343b53", "#8697c0", "#66656c"
    core = [ball("body", [0, .84, -.06], [.66, .62, 1.22], C, rotate=[-17, 0, 0]), ball("breast", [0, .90, .22], [.62, .62, .62], C, blend=.12)]
    neck = [spl("neck", [(0, 1.00, .30, .27), (0, 1.17, .46, .205), (0, 1.29, .54, .175)], C, .12)]
    rear = [spl("rump", [(0, .76, -.42, .21), (0, .68, -.66, .135), (0, .64, -.80, .080)], C, .12), ball("vent", [0, .62, -.28], [.40, .30, .56], C, rotate=[-10, 0, 0], blend=.10)]
    th = [spl(f"thigh{q}", [(sg*.17, .68, .06+dz*.3, .175), (sg*.17, .49, .00+dz*.6, .115), (sg*.16, .385, -.052+dz, .068)], C, .06) for q, sg, dz in (("L", 1, .09), ("R", -1, -.09))]
    at, ro = (0, 1.350, .600), (4, 20, 0)
    skull = [ball("skull", [0, .005, -.02], [.300, .290, .380], C, rotate=[8, 0, 0]), ball("face", [0, -.030, .110], [.215, .205, .230], C, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .07; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # throat: long pointed feathers in three rows; smaller ones round the neck
    nw = wrap([(0, .92, .16), (0, 1.00, .30), (0, 1.17, .46), (0, 1.29, .54), (0, 1.38, .60)], up=(0, 0, 1))
    hk = []
    for j, (t, A_, ln) in enumerate(((.58, (-64, -43, -22, 0, 22, 43, 64), .22), (.68, (-74, -53, -32, -11, 11, 32, 53, 74), .20), (.78, (-60, -36, -12, 12, 36, 60), .18), (.88, (-48, -24, 0, 24, 48), .15))):
        hk += plume(f"throat{j}_", F, [nw(t, a) for a in A_], [(.30*math.sin(math.radians(a)), -1, .06) for a in A_], .074, [ln*(1, .84, 1.10)[i % 3] for i in range(len(A_))], .024, [(C, shade(C, 1.20), shade(C, .86))[(i+j) % 3] for i in range(len(A_))], (7, 7, 6, 5)[j], .50, bevel=1)
    hk = rows_on("breast", F, [(front, .82, (-.22, -.075, .075, .22)), (front, .72, (-.15, 0, .15))], lambda x: (x*.4, -1, -.25), .165, .20, .024, C, None, 4, .6, (1.10, .92))+hk
    # wings: glossy, long; the flight feathers lie over the tail
    wing = [ball("wing", [.290, .865, -.170], [.19, .46, 1.10], W2, rotate=[-20, -5, 10], blend=.04)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.30, .990), 21
    fw = wing_rows(Fw, rt, an, [("primary", .72, [-.085, -.030, .025, .080], .105, [.76, .74, .68, .60], .030, [DK, shade(DK, 1.35)]*2, None, -1, .05, -.2, 0, -.20),
        ("secondary", .60, [-.165, -.090, -.015, .060, .130], .105, [.40, .44, .45, .43, .39], .030, alt(W2, 5, .92, .76), DK, 1.5, .12, .25),
        ("greater", .335, [-.185, -.095, -.005, .085, .170], .120, .33, .028, alt(W1, 5, .92, .80), DK, 4.5, .35, .25), ("median", .165, [-.130, -.030, .070, .165], .130, .25, .028, alt(W1, 4, 1.02, .92), DK, 7, .30, .25), ("lesser", .035, [-.075, .030, .130], .135, .20, .026, alt(SH, 3, .92, .82), DK, 8, .35, .2)])
    fw += [ball("bend", [.262, .945, .215], [.15, .36, .26], W1, rotate=[-20, 20, 8], blend=.05)]
    mt = rows_on("mantle", F, [(over, .14, (-.10, .10)), (over, .03, (-.20, 0, .20)), (over, -.10, (-.10, .10)), (over, -.24, (-.19, 0, .19)), (over, -.38, (-.10, .10)), (over, -.52, (-.10, .10)), (over, -.64, (0,))], lambda x: (x*.3, -.3, -1), .175, .25, .026, W2, DK, 4, .45, (1, .86))
    fk = [x for sg in (1, -1) for x in plume(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.16, .70), (.02, .64), (-.14, .60), (-.32, .60))], (0, -.25, -1), .15, .24, .026, alt(C, 4, 1.10, .92), 4, .6)]
    tl = [plate(f"tail{i}", (x, .705+y, -.58), (sx, -.24, -1), (nx, 1, -.24), .135, ln, .030, shade(DK, (1.0, 1.35)[i % 2]), **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln) in enumerate(((0, .022, 0, 0, .78), (.044, .006, .055, .10, .78), (.084, -.013, .115, .22, .75), (.118, -.036, .185, .36, .70)))]
    tl += [plate("cover", (0, .785, -.50), (0, -.28, -1), (0, 1, -.28), .19, .32, .030, W2), plate("cover_side", (.095, .750, -.48), (.05, -.28, -1), (.5, 1, -.28), .17, .30, .030, C, **m_)]
    # head: heavy beak, straight along the ridge and bent only at the tip, bristles over the nostrils
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.11, .025, .085), 70, 4, .040, .036, .034, 0, "#8d6a44", C, "#171a24", (.62, .62), .003, face=.28)
    HB, HL = "#50535f", "#434650"
    beak = [grp("upper", [spl("ridge", [(0, .010, .150, .092), (0, .010, .270, .082), (0, -.002, .390, .061), (0, -.032, .490, .036), (0, -.066, .540, .014)], HB), spl("keel", [(0, .080, .170, .030), (0, .070, .290, .026), (0, .042, .410, .018)], HB, .03), box("gape", [0, -.205, .30], [1, .33, 1], HB, mode="sub", rotate=[4, 0, 0])]),
            grp("lower", [spl("jaw", [(0, -.032, .150, .078), (0, -.042, .280, .064), (0, -.056, .400, .042), (0, -.062, .480, .020)], HL), box("gape", [0, .125, .30], [1, .33, 1], HL, mode="sub", rotate=[4, 0, 0])]), spl("mouth", [(.066, -.037, .130, .012), (.060, -.045, .250, .012), (.040, -.054, .370, .011)], "#23252c", 0, **m_)]
    hB = B.Hide(beak[0]["children"][:2]); bris = [{**B.lay(f"bristle{i}", hB, side(1), [(.150, y), (.205, y-.004), (.265+.03*(i % 2), y-.014)], [.016, .014, .010], [0, .001, -.004], (DK, C)[i % 2], .004), **m_} for i, y in enumerate((.078, .050, .020))]
    crown = rows_on("crown", F, [(over, .47, (-.09, .05)), (back, 1.36, (-.12, 0, .12)), (back, 1.22, (-.16, -.05, .06, .17))], lambda x: (x*.2-.3, -.8, -1), .105, .15, .022, C, DK, 1, .75, (1.1, .95))
    legs, claws = [], []
    for q, sg, dz, tu in (("L", 1, .09, 6), ("R", -1, -.09, -8)):
        a, b = leg_bird("leg"+q, (sg*.16, .400, -.055+dz), (sg*.165, .072, .045+dz), .036, [(.250, sg*36+tu), (.310, sg*2+tu), (.255, sg*-32+tu)], LG, "#26252a", 8, .68, .80, .004, .95); legs += a; claws += b
    animal_out(AN+"crow", "c02", "Black crow in mid-step, its body nearly level, its head raised and turned a little, watching. Drawn in units of 20 cm inside a shrunk group. Mass: long low body, strong neck, flat head. Added: heavy straight beak with a ridge and bristles over its root; shaggy pointed throat feathers in three rows; folded wings in five rows whose blue-black grows lighter towards the shoulder, each feather with a dark edge; long flight feathers over a long tail; rows of feathers on back, crown and flanks; scaled grey legs, one ahead of the other, jointed toes with claws. Cut: the gape between the halves of the beak, lids. Mirror: wings, tail, face.",
               "crow", ["raven"], ["farm"], [("Poultry", inflate(core, -.050, FLESH), .6), ("Feather", [*body, *sk, *hk, *two(wing), *two(fw), *mt, *fk, *crown, *tl, H("Head", [*bris, *ec])], .55), ("Horn", [*legs, *claws, H("Beak", beak)], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Horn": "horn", "Eyes": "obsidian"}, .2)
    head_spot(AN+"crow", "c02", V(at)+rot(ro)@V(0, .080, -.030), .275, .2, facing(ro))


# ================================================================ parrot (1 unit = 25 cm; the top of the perch is y 0 until all is lifted by UP)
def grip(n, x, z, r, q, toes, c, claw, turn=0):
    """A foot that holds a bar along x (its top at y 0, its middle at z, radius r). toes: (offset in x at the tip, degrees round the bar: + forward, - back). q: half thickness of a toe."""
    k, h = [ball(n+"_pad", [x, q*.9, z], [q*4.6, q*2.6, q*4.2], c)], []
    for i, (dx, a) in enumerate(toes):
        P = lambda f, g, w: (x+dx*min(1, f*1.5), -r+(r+g)*cs(a*f), z+(r+g)*sn(a*f), w); k.append(spl(f"{n}_toe{i}", [P(.08, q*1.1, q*1.05), P(.36, q*1.05, q), P(.68, q*.85, q*.92), P(.94, q*.75, q*.82)], c, q*.4))
        k += [ball(f"{n}_joint{i}{j}", R(P(f, q*1.15, 0)[:3]), [q*w]*3, c, blend=q*.3) for j, (f, w) in enumerate(((.42, 2.10), (.72, 1.95)))]
        h.append(spl(f"{n}_claw{i}", [P(.95, q*.9, q*.66), P(1.13, q*1.05, q*.56), P(1.32, q*.45, q*.26)], claw))
    return k, h
def branch_bar(n, l, r, bark, wood, z=0, y=0, seed=2):
    """A length of branch along x with its top at y: bark in long ridges, sawn ends with a ring, a knot."""
    g = np.random.default_rng(seed); o = y-r; k = [cyl("core", [0, o, z], r*.93, l, bark, axis="x")]
    for i in range(9):
        a = 40*i+g.uniform(-6, 6); f = r*.80; k.append(spl(f"ridge{i}", [(x, o+f*cs(a+w), z+f*sn(a+w), r*g.uniform(.24, .32)) for x, w in ((-.6*l, -8), (-.2*l, g.uniform(-9, 9)), (.2*l, g.uniform(-9, 9)), (.6*l, 8))], (bark, shade(bark, .88), shade(bark, 1.1))[i % 3], r*.10))
    k += [box("sawn", [l*.5+1, o, z], [2, 4*r, 4*r], bark, mode="sub", mirror="x"), S("cylinder", "face", [0, o, z], [2*r*.84, l+.014, 2*r*.84], wood, axis="x", round=.04)]
    k += [{**grp("ring", [cyl("o", [l*.5+.006, o, z], r*.52, .012, shade(wood, .7), axis="x"), cyl("i", [l*.5+.006, o, z], r*.42, .03, wood, axis="x", mode="sub")], mode="sub"), **m_}]
    return grp(n, k)
def stand(h, r_base, c, r=.055, z=0, y1=0):
    """Turned foot and post of a perch, h high."""
    p = [[r_base, 0], [r_base, .050], [r_base*.95, .075], [r_base*.62, .092], [r_base*.56, .104], [r_base*.30, .128], [r*1.9, .165], [r*1.9, .195], [r*1.15, .215], [r, .27], [r, h*.55], [r*1.25, h*.60], [r*1.6, h*.62], [r*1.6, h*.66], [r*1.25, h*.68], [r, h*.73], [r*1.05, h-.10], [r*1.6, h-.075], [r*1.6, h]]
    return lathe("Stand", [0, 0, z], [R(q) for q in p], c, round=0)
def parrot():
    RD, RD2, YE, GN, BL, BL2, WH, BK, UP = "#d93226", "#b3231c", "#f2bd2c", "#4f9d4a", "#2f6fc4", "#244f9b", "#f3ece2", "#3a3638", .92
    core = [ball("body", [0, .52, -.075], [.54, .92, .56], RD, rotate=[17, 0, 0]), ball("breast", [0, .62, .045], [.50, .64, .44], RD, blend=.10)]
    neck = [spl("neck", [(0, .80, .01, .230), (0, .96, .040, .180), (0, 1.08, .075, .165)], RD, .08)]
    rear = [spl("rump", [(0, .30, -.215, .165), (0, .12, -.290, .110), (0, .00, -.330, .075)], RD, .10)]
    th = [spl(f"thigh{q}", [(sg*.135, .32, .02, .135), (sg*.140, .17, .035, .098), (sg*.140, .085, .025, .064)], RD, .05) for q, sg in (("L", 1), ("R", -1))]
    at, ro = (0, 1.150, .110), (4, 17, 0)
    skull = [ball("skull", [0, 0, -.02], [.360, .360, .430], RD), ball("face", [0, -.030, .085], [.290, .290, .250], RD, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .07; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # head: bare white cheek with three thin feather lines, huge beak
    cheek = patches("Cheek", skull, [ball("spot", [.17, -.010, .095], [.28, .235, .270], WH, mirror="x"), ball("low", [.15, -.095, .085], [.26, .190, .230], WH, mirror="x")], WH, .007, blend=.03); hC = B.Hide(inflate(skull, .007, WH))
    lines = [{**B.lay(f"line{i}", hC, side(1), p, .0100, -.0055, RD2), **m_} for i, p in enumerate(([(.170, -.036), (.120, -.052), (.065, -.050), (.010, -.024)], [(.165, -.078), (.120, -.094), (.065, -.092), (.012, -.066)], [(.155, -.120), (.115, -.134), (.065, -.132), (.030, -.115)]))]
    ec, ey = eye_pair(hC, (.12, .020, .085), 68, 4, .044, .040, .038, 0, "#f3e08a", WH, "#4a4038", (.52, .52), .003, face=.25)
    IV = "#f2e4c8"
    beak = [grp("upper", [spl("hook", [(0, .020, .165, .092), (0, .025, .245, .088), (0, -.015, .325, .072), (0, -.090, .362, .049), (0, -.165, .350, .027), (0, -.210, .322, .010)], IV), box("under", [0, -.205, .150], [1, .28, .270], IV, mode="sub", rotate=[-6, 0, 0], blend=.01)]),
            {**spl("edge", [(.062, -.050, .190, .018), (.058, -.058, .250, .018), (.036, -.085, .310, .014)], BK, .004), **m_}, ball("nostril", [.040, .092, .208], [.020, .018, .020], "#6b5f50", mode="sub", **m_)]
    jaw = [spl("lower", [(0, -.105, .140, .066), (0, -.135, .195, .062), (0, -.140, .250, .040), (0, -.122, .285, .018)], BK)]
    # wings: red shoulder, yellow band, blue flight feathers
    wing = [ball("wing", [.232, .560, -.150], [.16, .40, .92], RD, rotate=[-64, 0, 0], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.060, .885), 65; yb = wing_rows(Fw, rt, an, [
        ("primary", .56, [-.055, .000, .055], .098, [.58, .56, .50], .026, [BL2, shade(BL2, 1.18), BL2], None, 0, .05, -.3, 0, -.24), ("secondary", .42, [-.120, -.045, .030, .100], .100, [.36, .38, .37, .33], .026, alt(BL, 4, 1, .86), BL2, 2, .15, .4, .08),
        ("greater", .245, [-.135, -.055, .025, .105], .112, .265, .025, alt(YE, 4, 1, .93), GN, 5, .30, .4, .14)])
    fw = wing_rows(Fw, rt, an, [("median", .115, [-.110, -.015, .080], .125, .225, .025, alt(RD, 3, 1, .90), RD2, 7, .28, .4), ("lesser", -.005, [-.060, .040], .130, .19, .024, alt(RD, 2, 1.06, .98), RD2, 8, .30, .3)])
    fw += [ball("bend", [.235, .790, .055], [.13, .26, .21], RD, rotate=[-26, 14, 4], blend=.04)]
    bk = rows_on("back", F, [(back, .89, (-.15, 0, .15)), (back, .79, (-.075, .075)), (back, .69, (-.15, 0, .15)), (back, .58, (-.075, .075))], lambda x: (x*.1, -1, -.35), .145, .19, .024, RD, RD2, 5, .4)
    rb = rows_on("rump", F, [(back, .46, (-.14, 0, .14)), (back, .35, (-.07, .07)), (back, .24, (-.12, 0, .12))], lambda x: (x*.1, -1, -.42), .140, .18, .024, "#5a9bdc", BL, 5, .4)
    nk = rows_on("nape", F, [(back, 1.23, (-.06, .06)), (back, 1.12, (-.11, 0, .11)), (back, 1.03, (-.13, 0, .13)), (back, .98, (-.17, -.06, .06, .17))], lambda x: (x*.2, -1, -.25), .125, .165, .024, RD, RD2, 4, .5)
    br = rows_on("breast", F, [(front, .82, (-.13, 0, .13)), (front, .72, (-.17, -.06, .06, .17)), (front, .61, (-.12, 0, .12)), (front, .50, (-.17, -.06, .06, .17)), (front, .39, (-.12, 0, .12))], lambda x: (x*.4, -1, -.12), .135, .18, .022, RD, RD2, 4, .6)
    br += [x for q, sg in (("L", 1), ("R", -1)) for x in plume(f"trouser{q}", F, [front(sg*.10, .26), front(sg*.18, .26), side(sg)(.03, .27), front(sg*.14, .18)], (0, -1, -.05), .11, .14, .022, alt(RD, 4, 1, .88), 6, .5)]
    # tail: steps of long narrow feathers, red in the middle, blue at the sides
    tr, tb = [], []
    for i, (x, dz, sx, nx, l) in enumerate(((0, 0, 0, 0, 1.00), (.030, .010, .020, .12, .90), (.056, .024, .045, .28, .74), (.078, .040, .075, .48, .56))):
        p, d, n, g = (x, .12, -.330+dz), (sx, -1, -.20), (nx, .20, -1), {} if i == 0 else m_; (tr if i < 2 else tb).extend([plate(f"tail_edge{i}", p, d, n, .092, l+.016, .016, (RD2, BL2)[i > 1], bevel=1, **g), plate(f"tail{i}", p, d, n, .082, l, .026, (RD, shade(RD, .90), BL, "#5a9bdc")[i], bevel=1, **g)])
    feet, claws = [], []
    for q, sg in (("L", 1), ("R", -1)):
        a, b = grip("foot"+q, sg*.140, .02, .085, .026, [(sg*.055, 112), (sg*-.030, 118), (sg*.050, -105), (sg*-.035, -98)], "#8c8782", "#2e2a2a"); feet += [*a, spl(f"shank{q}", [(sg*.140, .115, .025, .048), (sg*.140, .040, .020, .046)], "#8c8782", .02)]; claws += b
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"parrot", "c02", "Scarlet macaw sitting upright on a branch perch, its very long tail hanging far below the branch, its head a little turned. Life size, drawn in units of 38 cm inside a shrunk group. Mass: slim upright body, big head. Added: bare white cheek as a proud patch with three thin lines of feathers; huge ivory upper beak hooked over a black lower one; wings in bands of red, yellow with green tips and blue; light blue rump; stepped tail, red in the middle, blue at the sides; feet with two toes forward and two back that grip the bar; the perch a branch with bark, sawn ends and a turned stand. Cut: the hollow under the hook, nostrils, lids, rings in the sawn ends. Mirror: wings, tail, face, bar ends.",
               "parrot", ["macaw", "lorikeet"], ["home"], [("Meat", up(inflate(core, -.045, FLESH)), .6), ("Feather_red", up([*body, *sk, *two(wing), *two(fw), *bk, *nk, *br, *tr, H("Lines", lines)]), .8), ("Feather_blue_yellow", up([*two(yb), *rb, *tb]), .8), ("Skin_cheek", up([H("Cheeks", [cheek, *ec])]), .6), ("Horn_beak_feet", up([*feet, *claws, H("Beak", [*beak, *jaw])]), .4), ("Obsidian_eyes", up([H("Eyes", ey)]), .10), ("Wood_perch", [stand(UP-.085, .40, "#8a5f3c", z=.02), *up([branch_bar("Bar", .96, .085, "#7d5b40", "#d2a873", .02)])], .8)],
               {"Meat": "meat", "Feather_red": FE, "Feather_blue_yellow": FE, "Skin_cheek": "skin", "Horn_beak_feet": "horn", "Obsidian_eyes": "obsidian", "Wood_perch": "wood"}, .38)
    head_spot(AN+"parrot", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .085, -.03), .32, .38, facing(ro))


# ================================================================ parakeet (1 unit = 10 cm; the top of the perch is y 0 until all is lifted by UP)
def dowel_perch(l, r, h, c, c2, z=0):
    """A turned rod with ball ends on a slim post and a square plinth; the rod's top is at height h."""
    k = [S("cylinder", "rod", [0, h-r, z], [2*r, l, 2*r], c, axis="x"), {**ball("knob", [l*.5+r*.4, h-r, z], [r*2.6, r*3.1, r*3.1], c2), **m_}, S("cylinder", "collar", [l*.5-r*.9, h-r, z], [r*2.5, r*.5, r*2.5], c2, axis="x", round=.3, mirror="x")]
    prof = [[r*2.6, .16], [r*2.6, .20], [r*1.5, .24], [r*1.0, .34], [r*.92, h*.42], [r*1.2, h*.47], [r*1.75, h*.50], [r*1.75, h*.54], [r*1.2, h*.57], [r*.92, h*.62], [r*.95, h-.30], [r*1.6, h-.24], [r*1.6, h-.15], [r*1.1, h-r]]
    k += [lathe("post", [0, 0, z], [R(q) for q in prof], c), box("plinth", [0, .055, z], [.86, .11, .74], c2, bevel=.08), box("step", [0, .13, z], [.62, .10, .52], c, bevel=.08)]
    return grp("Perch", k)
def parakeet():
    GR, G2, YE, YD, BK, BL, BL2, LB, UP = "#6cc23e", "#55a531", "#f6dc3e", "#d9bb2c", "#33352f", "#3f7fd0", "#2c5ea8", "#7fb4ea", 1.42
    core = [ball("body", [0, .43, -.055], [.52, .86, .54], GR, rotate=[19, 0, 0]), ball("breast", [0, .53, .055], [.49, .60, .44], GR, blend=.10)]
    neck = [spl("neck", [(0, .66, .02, .225), (0, .82, .055, .205)], GR, .10)]
    rear = [spl("rump", [(0, .22, -.215, .150), (0, .06, -.285, .100), (0, -.05, -.325, .066)], GR, .10)]
    th = [spl(f"thigh{q}", [(sg*.115, .25, .02, .115), (sg*.120, .12, .030, .078), (sg*.120, .065, .025, .050)], GR, .05) for q, sg in (("L", 1), ("R", -1))]
    at, ro = (0, .955, .090), (6, -20, -7)
    skull = [ball("skull", [0, 0, -.01], [.400, .400, .420], GR), ball("face", [0, -.050, .070], [.330, .300, .270], GR, blend=.06)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .09; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro)); RISE = .008
    ends = [ball(f"p{i}", R([.23*sn(a), .735-.02*(i % 2), .06+.23*cs(a)]), [.135, .17, .135], YE, blend=.012) for i, a in enumerate(360*(j+.5)/11 for j in range(11))]
    hood = patches("hood", [core[1], *neck, *sk], [ball("top", [0, 1.02, .08], [.72, .62, .72], YE), *ends], YE, RISE, blend=.02); FH = B.Hide(inflate([core[1], *neck, *sk], RISE, YE))
    # bars: black arcs round the back of the head, shorter towards the brow
    M = rot(ro); cen = V(at); bars = []
    for i, (h, a0, r_) in enumerate(((.150, 112, .013), (.095, 96, .015), (.035, 88, .017), (-.030, 84, .018), (-.095, 82, .019), (-.160, 80, .020))):
        A_ = np.linspace(a0, 360-a0, 9); rays = []
        for a in A_:
            d = V(sn(a), 0, cs(a)); o = V(0, h+.022*math.cos(math.radians(a-180)*2), -.02); rays.append((cen+M@(o+d*1.2), -(M@d)))
        P, N = FH.hits(rays); w = np.interp(np.arange(9), (0, 1.5, 6.5, 8), (.010, r_, r_, .010)); bars.append(spl(f"bar{i}", [(*(p+n*(-.35*q)), q) for p, n, q in zip(P, N, w)], BK))
    nb = [spl(f"nape_bar{j}", [(*(p-n*.006), q) for p, n, q in zip(*FH.hits([look((0, y, .05), a, 0)(0, 0) for a in A_]), (.011, .018, .021, .021, .021, .018, .011))], BK) for j, (y, A_) in enumerate(((.755, np.linspace(108, 252, 7)),))]
    hF = B.Hide(inflate(skull, RISE, YE)); ec, ey = eye_pair(hF, (.12, .035, .070), 64, 4, .049, .047, .045, 0, "#ece6d2", YE, "#5b5648", (.70, .72), .003, face=.25)
    def on(az, el): d = M@V(sn(az)*cs(el), sn(el), cs(az)*cs(el)); return lambda x, y: (cen+d*1.2, -d)
    marks = [q for sg in (1, -1) for q in (B.spot(f"cheek{sg}", FH, on(sg*52, -25), (0, 0), (.115, .082), BL, .010, sg*-24, up=M[:, 1]), B.spot(f"cheek_low{sg}", FH, on(sg*42, -35), (0, 0), (.062, .070), BL2, .013, sg*16, up=M[:, 1]),
        B.spot(f"throat{sg}0", FH, on(sg*12, -44), (0, 0), (.052, .056), BK, .011), B.spot(f"throat{sg}1", FH, on(sg*31, -45), (0, 0), (.052, .056), BK, .011))]
    beak = [spl("upper", [(0, -.008, .190, .042), (0, -.030, .240, .042), (0, -.082, .256, .028), (0, -.124, .238, .010)], "#e6c77a"), spl("lower", [(0, -.078, .190, .024), (0, -.098, .210, .012)], "#c9a75e")]
    cere = [{**ball("cere", [.024, .032, .208], [.066, .056, .058], LB), **m_}, ball("nostril", [.029, .036, .238], [.014, .014, .016], BL2, mode="sub", **m_)]
    # wings: black feathers with broad yellow borders make the bars
    wing = [ball("wing", [.222, .480, -.130], [.15, .38, .84], GR, rotate=[-61, 0, 0], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.070, .775), 61
    fw = wing_rows(Fw, rt, an, [("primary", .50, [-.040, .005, .050], .088, [.52, .50, .44], .024, [BK, "#4d5a45", BK], YD, 0, .05, -.35, .16, -.24), ("secondary", .37, [-.110, -.040, .030, .095], .096, [.32, .34, .33, .29], .024, ["#46513c", BK]*2, YE, 2, .15, .4, .22),
        ("greater", .225, [-.125, -.050, .025, .100], .100, .225, .023, BK, YE, 5, .30, .4, .28), ("median", .115, [-.110, -.030, .055], .105, .185, .022, BK, YE, 7, .28, .4, .30), ("lesser", .015, [-.070, .015, .090], .100, .155, .021, BK, YE, 8, .30, .3, .32)])
    fw += [ball("bend", [.200, .722, .030], [.11, .19, .17], GR, rotate=[-26, 14, 4], blend=.04)]
    bk = []
    for j, (y, xs) in enumerate(((.685, (-.10, 0, .10)), (.60, (-.055, .055)), (.51, (-.11, 0, .11)), (.42, (-.055, .055)))): bk += edged(f"back{j}_", F, [back(x, y) for x in xs], [(x*.1, -1, -.35) for x in xs], .105, .150, .022, BK, YE, 5, .4, by=.30)
    rb = rows_on("rump", F, [(back, .33, (-.10, 0, .10)), (back, .23, (-.055, .055)), (back, .13, (-.08, 0, .08))], lambda x: (x*.1, -1, -.42), .115, .15, .022, GR, G2, 5, .4)
    br = rows_on("breast", F, [(front, .60, (-.17, -.06, .06, .17)), (front, .51, (-.115, 0, .115)), (front, .42, (-.17, -.06, .06, .17)), (front, .33, (-.115, 0, .115)), (front, .24, (-.06, .06))], lambda x: (x*.4, -1, -.12), .125, .155, .020, GR, None, 3.5, .65, (1.05, .94))
    tl = []
    for i, (x, dz, sx, nx, l, c, e) in enumerate(((.012, 0, .004, .05, 1.02, BL, BL2), (.036, .010, .030, .18, .78, "#46a39a", BL2), (.058, .022, .060, .36, .58, "#5cb56a", YD), (.074, .036, .090, .55, .42, "#7cc65a", YD))):
        p, d, n = (x, .06, -.330+dz), (sx, -1, -.24), (nx, .24, -1); tl += [plate(f"tail_edge{i}", p, d, n, .078, l+.016, .014, e, bevel=1, **m_), plate(f"tail{i}", p, d, n, .068, l, .022, c, bevel=1, **m_)]
    feet, claws = [], []
    for q, sg in (("L", 1), ("R", -1)):
        a, b = grip("foot"+q, sg*.120, .02, .062, .021, [(sg*.045, 116), (sg*-.024, 122), (sg*.040, -108), (sg*-.028, -102)], "#a98f96", "#5a4a4e"); feet += [*a, spl(f"shank{q}", [(sg*.120, .090, .025, .036), (sg*.120, .030, .020, .034)], "#a98f96", .02)]; claws += b
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"parakeet", "c02", "Budgie sitting on a turned wooden perch, its head turned and cocked, its long blue tail hanging below the rod. Drawn in units of 10 cm inside a shrunk group. Mass: slim drop-shaped body, round head with hardly a neck. Added: yellow hood as a proud patch whose border is a ring of feather ends; seven black arcs round the back of the head; wing and back feathers black with broad yellow borders, so that the borders draw the bars; blue cheek patches and black throat spots, blue cere over a small tucked beak; tail in steps from long blue to short green feathers; feet with two toes forward and two back that grip the rod. Cut: nostrils, lids. Mirror: wings, tail, face, ends of the rod.",
               "parakeet", ["budgie", "budgerigar"], ["home"], [("Poultry", up(inflate(core, -.045, FLESH)), .6), ("Feather", up([*body, *sk, hood, *bars, *nb, *two(wing), *two(fw), *bk, *rb, *br, *tl, *marks, H("Head", ec)]), .8), ("Horn", up([*feet, *claws, H("Beak", [*beak, *cere])]), .45), ("Eyes", up([H("Eyes", ey)]), .10), ("Wood", [dowel_perch(.84, .062, UP, "#b98350", "#9a683c", .02)], .7)],
               {"Poultry": "poultry", "Feather": FE, "Horn": "horn", "Eyes": "obsidian", "Wood": "wood"}, .1)
    head_spot(AN+"parakeet", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .092, -.01), .365, .1, facing(ro))


# ================================================================ seagull (1 unit = 38 cm; the post's top is y 0 until all is lifted by UP)
def mooring_post(r, h, c, top, seed=5, at=(0, 0, 0)):
    """Weathered round post: upright splits of uneven length, a worn edge, a sawn top with rings and a star of cracks."""
    g = np.random.default_rng(seed); k = [lathe("post", [0, 0, 0], [[r*1.03, 0], [r*1.05, .04], [r*1.0, h*.5], [r*.985, h-.045], [r*.95, h-.012], [r*.90, h]], c)]
    for i in range(5): a = 72*i+g.uniform(-14, 14); k.append(spl(f"swell{i}", [(r*.80*sn(a), -.1, r*.80*cs(a), r*.27), (r*.79*sn(a+3), h*.5, r*.79*cs(a+3), r*.25), (r*.74*sn(a), h-.09, r*.74*cs(a), r*.23)], shade(c, (1.05, .93)[i % 2]), r*.12))
    for i in range(9):
        a = 40*i+g.uniform(-10, 10); y0, y1 = ((g.uniform(.30, .55)*h, h+.05), (-.05, g.uniform(.4, .7)*h), (g.uniform(.1, .2)*h, g.uniform(.7, .85)*h))[i % 3]
        k.append(box(f"split{i}", R([r*1.02*sn(a), (y0+y1)/2, r*1.02*cs(a)]), [.016, y1-y0, r*g.uniform(.22, .40)], shade(c, .52), rotate=R([g.uniform(-1, 1), a, 0]), mode="sub", bevel=.9))
    k += [cyl("sawn", [0, h-.02, 0], r*.86, .052, top, round=.06), *[ring_xz(f"year{i}", r*x-.005, r*x+.005, h+.006, .014, shade(top, .72), (r*.04, -r*.05), mode="sub") for i, x in enumerate((.18, .38, .58))]]
    k += [box(f"star{i}", R([r*(.04+l*.5*sn(a)), h+.004, r*(-.05+l*.5*cs(a))]), [.014, .044, r*l], shade(top, .5), rotate=[0, a, 0], mode="sub") for i, (a, l) in enumerate(((205, .75), (95, .62), (330, .70)))]
    return grp("Post", [*k, box("ground", [0, -1, 0], [4, 2, 4], c, mode="sub")], at=at)
def seagull():
    W, G, GD, BK, YE, RED, UP = "#f0efea", "#a3adba", "#8d98a7", "#34363c", "#f0b92e", "#d63a28", .46
    core = [ball("body", [0, .605, -.040], [.47, .45, .92], W, rotate=[-11, 0, 0]), ball("breast", [0, .645, .165], [.44, .44, .44], W, blend=.10), ball("paunch", [0, .530, -.10], [.36, .30, .56], W, blend=.10)]
    neck = [spl("neck", [(0, .74, .22, .190), (0, .88, .315, .138), (0, 1.00, .350, .122)], W, .10)]
    rear = [spl("rump", [(0, .57, -.34, .155), (0, .535, -.52, .095), (0, .52, -.62, .058)], W, .09)]
    th = [spl(f"thigh{q}", [(sg*.125, .47, .02+dz*.4, .120), (sg*.125, .36, .01+dz*.7, .070), (sg*.120, .30, -.005+dz, .040)], W, .05) for q, sg, dz in (("L", 1, .05), ("R", -1, -.02))]
    at, ro = (0, 1.075, .400), (3, 24, 0)
    skull = [ball("skull", [0, .010, -.01], [.232, .232, .290], W), ball("face", [0, -.014, .075], [.170, .165, .190], W, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .06; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # wings: quiet grey, white hems on the long feathers, black tips with white spots crossed over the tail
    wing = [ball("wing", [.196, .635, -.140], [.15, .34, .84], G, rotate=[-13, -5, 9], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.235, .730), 14
    pr = [plate(f"primary{i}", (.186-.004*i, .700-.034*i, -.37), (-.25, -.15, -1), (1, .55, -.33), .080, l, .024, (BK, shade(BK, 1.35))[i % 2]) for i, l in enumerate((.60, .55, .49, .42))]
    fw = wing_rows(Fw, rt, an, [("secondary", .46, [-.120, -.060, .000, .060, .112], .080, [.32, .345, .35, .33, .29], .024, alt(GD, 5, 1, .92), W, 1.5, .12, .25, .16),
        ("greater", .265, [-.112, -.050, .012, .075, .132], .086, .25, .022, alt(G, 5, .97, .90), shade(G, 1.18), 4, .35, .25), ("median", .135, [-.100, -.025, .050, .118], .096, .19, .022, alt(G, 4, 1.02, .95), shade(G, 1.2), 6, .32, .25), ("lesser", .035, [-.060, .020, .090], .100, .155, .020, alt(G, 3, 1.08, 1.02), shade(G, 1.22), 7, .36, .2)])
    fw += [ball("bend", [.182, .690, .150], [.11, .25, .19], G, rotate=[-14, 18, 8], blend=.04)]
    spots = [ball("spot", R(V(q["at"])+rot(q["rotate"])@V(0, 0, q["size"][2]*.5-.055)), [.040, .034, .050], W, rotate=q["rotate"], **m_) for q in pr[:3]]
    pad = patches("saddle", [*core[:2], rear[0]], [ball("back", [0, .84, -.13], [.50, .24, .66], G), *[ball(f"p{i}", R([x, .82, z]), [.10, .20, .11], G, blend=.02) for i, (x, z) in enumerate(((0, .20), (.10, .175), (-.10, .175), (.06, -.44), (-.06, -.44)))]], G, .006, blend=.02)
    mt = rows_on("mantle", F, [(over, .08, (-.07, .07)), (over, -.01, (-.14, 0, .14)), (over, -.11, (-.075, .075)), (over, -.21, (-.14, 0, .14)), (over, -.31, (-.070, .070))], lambda x: (x*.2, -.2, -1), .135, .18, .020, G, shade(G, 1.2), 3.5, .5, (1.0, .94))
    fk = [x for sg in (1, -1) for x in plume(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((-.12, .450), (-.24, .460))], (0, -.12, -1), .11, .17, .020, alt(W, 2, .97, .91), 1, .75)]
    tl = [plate(f"tail{i}", (x, .555+y, -.46), (sx, -.10, -1), (nx, 1, -.10), .094, ln, .022, shade(W, (1, .92)[i % 2]), **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln) in enumerate(((0, .014, 0, 0, .42), (.032, .004, .05, .10, .42), (.062, -.009, .105, .22, .405), (.088, -.025, .165, .36, .38)))]
    tl += [plate("cover", (0, .620, -.38), (0, -.18, -1), (0, 1, -.18), .13, .22, .022, W), plate("cover_side", (.066, .600, -.38), (.05, -.18, -1), (.5, 1, -.18), .12, .21, .022, shade(W, .95), **m_)]
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.08, .028, .072), 68, 4, .030, .027, .026, -3, "#f3e6a0", W, "#d9772a", (.50, .50), .003, face=.3)
    YL = shade(YE, .93)
    bill = [grp("upper", [spl("ridge", [(0, .002, .120, .052), (0, .002, .220, .046), (0, -.004, .310, .040), (0, -.026, .365, .026), (0, -.058, .378, .011)], YE), box("gape", [0, -.192, .22], [1, .33, 1], YE, mode="sub", rotate=[5, 0, 0], blend=.003)]),
            grp("lower", [spl("jaw", [(0, -.024, .120, .042), (0, -.032, .220, .037), (0, -.044, .290, .038), (0, -.044, .345, .017)], YL), box("gape", [0, .150, .22], [1, .33, 1], YL, mode="sub", rotate=[5, 0, 0], blend=.003)]),
            {**ball("red_dot", [.022, -.056, .290], [.036, .040, .056], RED), **m_}, {**spl("gape_line", [(.046, -.016, .112, .010), (.040, -.024, .205, .010), (.026, -.034, .300, .010)], "#8d5a1c"), **m_}, ball("nostril", [.036, .016, .215], [.020, .012, .040], "#8d5a1c", mode="sub", rotate=[4, 0, 0], **m_)]
    legs, claws = [], []
    for q, sg, dz, tu in (("L", 1, .05, 16), ("R", -1, -.02, -10)):
        a, b = web_foot("leg"+q, R(V(sg*.120, .315, -.005+dz)/.6), R(V(sg*.125, .054, .030+dz)/.6), .041, .335, 30, YE, shade(YE, .90), "#5a4a30", tu); legs += a; claws += b
    up = lambda k: [grp("Bird", k, at=[0, UP, 0])]
    animal_out(AN+"seagull", "c02", "Seagull standing on a sawn-off mooring post, looking to its left. Drawn in units of 38 cm inside a shrunk group. Mass: smooth boat-shaped body, full breast, round head on a short strong neck. Added: grey saddle as a proud patch, quiet grey wings in rows with lighter hems, long black primaries with white spots crossed over a white tail; strong yellow bill hooked at the tip with a red dot on each side; pale eyes in an orange rim; scaled yellow legs and webbed feet. Cut: the gape between the halves of the bill, nostrils, lids, the hollow front edge of the webs, splits, rings and star cracks in the post. Mirror: wings, tail, face.",
               "seagull", ["gull", "sea gull"], ["harbour"], [("Poultry", up(inflate(core, -.040, FLESH)), .6), ("Feather", up([*body, *sk, pad, *mt, *two(wing), *two(pr), *spots, *two(fw), *fk, *tl, H("Lids", ec)]), .8), ("Horn", up([grp("Legs", [*legs, *claws], size=.6), H("Bill", bill)]), .45), ("Eyes", up([H("Eyes", ey)]), .10), ("Wood", [mooring_post(.31, UP, "#8b7a66", "#c0aa8a", at=(0, 0, .07))], .9)],
               {"Poultry": "poultry", "Feather": FE, "Horn": "horn", "Eyes": "obsidian", "Wood": "wood"}, .38)
    head_spot(AN+"seagull", "c02", V(at)+V(0, UP, 0)+rot(ro)@V(0, .066, -.02), .212, .38, facing(ro))


# ================================================================ swan (1 unit = 50 cm)
def swan():
    W, W2, HEM, OR, BK = "#f3f1ea", "#e6e3da", "#cbc9c2", "#ee7a2c", "#34302f"
    core = [ball("body", [0, .42, -.18], [.94, .82, 1.62], W, rotate=[-3, 0, 0]), ball("breast", [0, .46, .36], [.76, .80, .72], W, blend=.18)]
    rear = [spl("rump", [(0, .48, -.72, .28), (0, .56, -.98, .165), (0, .61, -1.12, .090)], W, .14)]
    neck = [spl("neck", [(0, .56, .44, .270), (0, .82, .660, .172), (0, 1.12, .660, .122), (0, 1.42, .520, .103), (0, 1.70, .490, .096), (0, 1.88, .590, .096), (0, 1.925, .690, .100)], W, .16)]
    at, ro = (0, 1.915, .740), (20, 12, 0)
    skull = [ball("skull", [0, 0, -.01], [.225, .225, .330], W), ball("face", [0, -.018, .090], [.180, .180, .210], W, blend=.05)]
    body = [*core, *rear, *neck]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # wings: arched over the back like the halves of a heart; the feathers run back and up
    wing = [spl("arch", [(.31, .52, .26, .150), (.43, .74, .10, .165), (.46, .88, -.18, .160), (.40, .94, -.48, .130), (.28, .95, -.74, .085)], W, .05), ball("shield", [.415, .640, -.20], [.24, .66, 1.12], W, rotate=[9, -4, -10], blend=.10)]
    Fw = B.Hide([*body, *two(wing)]); rt, an = (.36, .66), -13
    fw = wing_rows(Fw, rt, an, [("primary", .82, [.045, .115, .185], .150, [.62, .56, .48], .036, alt(W2, 3, 1, .95), HEM, 0, .05, .2, .08, -.22),
        ("secondary", .66, [-.215, -.105, .005, .115, .225], .155, [.50, .54, .54, .50, .44], .036, alt(W, 5, 1, .94), HEM, 3, .12, .30, .08),
        ("greater", .40, [-.270, -.145, -.020, .105, .225], .170, .40, .034, alt(W, 5, .98, .92), HEM, 6, .35, .30, .08), ("median", .19, [-.200, -.065, .070, .200], .180, .32, .032, alt(W, 4, 1, .94), HEM, 8, .32, .30, .08), ("lesser", .02, [-.110, .030, .165], .180, .26, .030, alt(W, 3, 1.0, .95), HEM, 8, .36, .2, .08)])
    top = []        # the raised edge: long feathers that rise behind and lean towards the middle
    for i, (x, y, z, ln, e, c) in enumerate(((.42, .93, -.12, .42, .42, W), (.40, .97, -.30, .46, .40, W2), (.36, .98, -.48, .46, .36, W), (.29, .98, -.64, .42, .30, W2), (.21, .94, -.76, .36, .24, W))):
        d, n = (-.20-.05*i, e, -1), (.75-.10*i, .75, .30); top += [plate(f"crest_edge{i}", (x, y, z), d, n, .176, ln+.02, .024, HEM), plate(f"crest{i}", (x, y, z), d, n, .160, ln, .038, c)]
    top += edged("fore", Fw, [over(x, z) for x, z in ((.36, .24), (.42, .12), (.45, -.02))], [V(.05, .7, -1)]*3, .18, .28, .032, alt(W, 3, 1, .95), HEM, 5, .4, by=.08)
    inn = [plate(f"inner{i}", (x, y, z), (-.12, .20, -1), (-.8, .6, .1), .17, .36, .032, shade(W2, (1, .94)[i % 2])) for i, (x, y, z) in enumerate(((.285, .86, .04), (.300, .92, -.18), (.260, .93, -.40), (.190, .90, -.58)))]
    mt = rows_on("mantle", F, [(over, .20, (-.11, .11)), (over, .04, (-.20, 0, .20)), (over, -.14, (-.10, .10)), (over, -.32, (-.20, 0, .20)), (over, -.50, (-.10, .10)), (over, -.68, (0,))], lambda x: (x*.1, .02, -1), .22, .30, .032, W, HEM, 4, .5, (1, .95))
    br = rows_on("breast", F, [(front, .61, (-.19, 0, .19)), (front, .47, (-.30, -.10, .10, .30)), (front, .32, (-.22, 0, .22)), (front, .18, (-.30, -.10, .10, .30))], lambda x: (x*.5, -1, -.25), .20, .24, .028, W, HEM, 4, .45, (1, .96))+rows_on("vent", F, [(back, .62, (-.20, .20)), (back, .47, (-.24, -.08, .08, .24)), (back, .32, (-.16, 0, .16))], lambda x: (x*.2, .5, -1), .17, .24, .030, W, HEM, 7, .35, (1, .95))
    fk = [x for sg in (1, -1) for x in edged(f"flank{sg}_", F, [side(sg)(z, y) for z, y in ((.36, .34), (.16, .22), (-.06, .19), (-.28, .19), (-.50, .22), (-.70, .30), (.24, .42), (.02, .36), (-.22, .35), (-.46, .37), (-.70, .43))], (0, .06, -1), .20, .30, .030, alt(W, 11, .97, .92), HEM, 3, .6, by=.08)]
    tl = [q for i, (x, y, sx, nx, ln) in enumerate(((0, .030, 0, 0, .46), (.055, .010, .10, .12, .45), (.105, -.018, .21, .28, .41), (.140, -.052, .34, .46, .35))) for q in (plate(f"tail_edge{i}", (x, .60+y, -.98), (sx, .34, -1), (nx, 1, .34), .162, ln+.016, .022, HEM, **({} if i == 0 else m_)), plate(f"tail{i}", (x, .60+y, -.98), (sx, .34, -1), (nx, 1, .34), .148, ln, .036, shade(W, (1, .94)[i % 2]), **({} if i == 0 else m_)))]
    tl += [plate("cover", (0, .755, -.80), (0, .10, -1), (0, 1, .1), .22, .36, .034, W), plate("cover_side", (.12, .720, -.78), (.10, .10, -1), (.5, 1, .1), .20, .34, .034, W2, **m_)]
    # head: black mask and knob, orange bill
    hF = B.Hide(skull); ec, ey = eye_pair(hF, (.09, .020, .080), 66, 4, .031, .029, .027, 0, "#4a2f20", W, BK, (.78, .78), .003, face=.25)
    mask = patches("Mask", skull, [ball("front", [0, -.020, .190], [.24, .170, .150], BK), ball("strip", [.090, .010, .130], [.12, .044, .125], BK, mirror="x", rotate=[0, 0, 0])], BK, .006, blend=.02)
    knob = [spl("knob", [(0, .066, .128, .034), (0, .070, .178, .046), (0, .040, .220, .036)], BK, 0)]
    bill = [grp("upper", [spl("ridge", [(0, .002, .150, .070), (0, -.004, .250, .054), (0, -.022, .345, .048), (0, -.034, .405, .044)], OR), box("gape", [0, -.202, .26], [1, .33, 1], OR, mode="sub", rotate=[7, 0, 0])]), grp("lower", [spl("jaw", [(0, -.030, .150, .052), (0, -.042, .260, .042), (0, -.056, .365, .034)], shade(OR, .82)), box("gape", [0, .142, .26], [1, .33, 1], shade(OR, .82), mode="sub", rotate=[7, 0, 0])]),
            ball("nail", [0, -.018, .438], [.056, .050, .044], BK), {**ball("nostril", [.044, .018, .275], [.022, .026, .066], BK, rotate=[8, 0, 0]), **m_}, {**spl("edge", [(.056, -.040, .155, .011), (.050, -.052, .260, .011), (.044, -.066, .365, .010)], BK), **m_}]
    feet = [x for q, sg in (("L", 1), ("R", -1)) for k in web_foot("foot"+q, (sg*.27, .20, -.40), (sg*.31, .080, -.50), .044, .34, 29, "#4a4443", "#3b3635", "#24201f", 180-sg*22) for x in k]
    animal_out(AN+"swan", "c02", "White swan sitting at rest, its neck in an S, its wings arched over the back like a heart. Drawn in units of 50 cm inside a shrunk group. Mass: broad boat-shaped body, flat below where it sits, long tapering neck, small head bent down a little. Added: arched wings with five rows of feathers that run back and up, a raised edge of long feathers that lean in over the back, lighter rows on breast, back and flanks, all with fine grey hems; short pointed tail; black mask and knob over an orange bill with a black nail; dark webbed feet stretched out behind. Cut: the gape, lids, the shape of the webs, the level underside. Mirror: wings, tail, feet, face.",
               "swan", ["white swan"], ["garden"], [("Poultry", inflate(core, -.09, FLESH), .6), ("Feather_white", [*body, *sk, *mt, *br, *fk, *two([grp("Wing", [*wing])]), *two(fw), *two(top), *two(inn), *tl, H("Lids", ec)], .8), ("Horn_orange", [H("Bill", bill), H("Knob", [mask, *knob]), *feet], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather_white": FE, "Horn_orange": "horn", "Eyes": "obsidian"}, .5)
    head_spot(AN+"swan", "c02", V(at)+rot(ro)@V(0, .052, -.02), .218, .5, facing(ro))


# ================================================================ pelican (1 unit = 80 cm)
def pelican():
    W, W2, HEM, BK, OR, YE, CRM = "#f2f0e9", "#e4e1d8", "#c9c7c0", "#35363b", "#ee8a2c", "#f2bf3a", "#f0dca8"
    core = [ball("body", [0, .610, -.150], [.62, .60, .98], W, rotate=[-26, 0, 0]), ball("breast", [0, .690, .115], [.58, .60, .50], W, blend=.12), ball("paunch", [0, .480, -.09], [.50, .40, .60], W, blend=.12)]
    neck = [spl("neck", [(0, .82, .10, .220), (0, .99, .200, .140), (0, 1.14, .165, .098), (0, 1.29, .080, .084), (0, 1.42, .085, .082), (0, 1.50, .150, .086)], W, .12)]
    rear = [spl("rump", [(0, .47, -.47, .200), (0, .38, -.64, .125), (0, .345, -.74, .075)], W, .10)]
    th = [spl(f"thigh{q}", [(sg*.155, .42, .00+dz*.4, .150), (sg*.160, .29, -.01+dz*.7, .092), (sg*.155, .225, -.02+dz, .056)], W, .06) for q, sg, dz in (("L", 1, .045), ("R", -1, -.03))]
    at, ro = (0, 1.520, .200), (64, 0, 0)
    skull = [ball("skull", [0, 0, 0], [.205, .230, .250], W), ball("face", [0, .000, .090], [.165, .165, .180], W, blend=.05)]
    body = [*core, *neck, *rear, *th]; sk = flat(skull, at, ro, 1); sk[0]["blend"] = .05; F = B.Hide([*body, *sk]); H = lambda n, k: grp(n, k, at=R(at), rotate=list(ro))
    # bill: a long flat board with a ridge and a hooked nail, two thin jaw rods, the pouch slung between them
    LN = .80
    upper = [grp("board", [box("slab", [0, .004, .10+LN*.5], [.112, .052, LN], OR, bevel=.10, round=.6), *[box(f"taper{i}", [sg*.105, 0, .10+LN*.55], [.10, .3, LN*1.3], OR, mode="sub", rotate=[0, sg*-2.0, 0], blend=.01) for i, sg in enumerate((1, -1))]]),
             spl("ridge", [(0, .034, .100, .034), (0, .030, .300, .022), (0, .026, .600, .019), (0, .022, .860, .018)], shade(OR, 1.07), .012), spl("nail", [(0, .010, .865, .026), (0, -.002, .905, .026), (0, -.032, .922, .013)], RED_NAIL, .004), {**spl("gutter", [(.027, .040, .180, .010), (.024, .038, .500, .010), (.018, .036, .840, .010)], shade(OR, .72), mode="sub"), **m_}]
    jaw = [{**spl("jaw", [(.056, -.030, .080, .022), (.060, -.036, .300, .019), (.045, -.034, .600, .016), (.012, -.030, .860, .014)], shade(OR, .84)), **m_}]
    pouch = [spl("pouch", [(0, -.040, .070, .060), (0, -.086, .200, .098), (0, -.108, .370, .126), (0, -.098, .540, .098), (0, -.054, .710, .042), (0, -.034, .820, .016)], YE), box("level", [0, .170, .45], [1, .39, 2], YE, mode="sub")]
    FP = B.Hide(pouch[:1]); pw = wrap([(0, -.05, .07), (0, -.085, .30), (0, -.05, .78)]); pouch += [B.groove(f"fold{i}", FP, pw, [(.10+.03*(i % 2), a), (.34, a*1.0+(180-a)*.02), (.60, a+(180-a)*.10), (.84-.05*(i % 2), a+(180-a)*.25)], [.004, .007, .007, .004], shade(YE, .80), .006, blend=.004) for i, a in enumerate((112, 136, 160, 200, 224, 248))]
    skin = patches("Mask", skull, [ball("eye_skin", [.09, .012, .085], [.13, .115, .150], CRM, mirror="x"), ball("lore", [0, .010, .170], [.19, .115, .110], CRM)], YE, .005, blend=.02); hF = B.Hide(inflate(skull, .005, YE))
    ec, ey = eye_pair(hF, (.08, .020, .060), 70, 4, .027, .024, .023, 0, "#7a3b1e", YE, "#5a3a1c", (.62, .62), .003, face=.15)
    crest = [spl(f"crest{i}", [(x*.5, y, z+.05, .030), (x, y-.012, z-.030, .026), (x*1.5, y-.055-.02*(i % 2), z-.095, .018), (x*1.9, y-.120, z-.120-.02*(i % 2), .010)], shade(W, (1, .93)[i % 2]), .008) for i, (x, y, z) in enumerate(((0, 1.590, .085), (.030, 1.545, .060), (-.030, 1.550, .062), (.012, 1.500, .042), (-.022, 1.455, .036), (.030, 1.445, .036)))]
    # wings: white rows, black flight feathers
    wing = [ball("wing", [.275, .610, -.250], [.19, .44, .98], W, rotate=[-33, -4, 8], blend=.03)]; Fw = B.Hide([*body, *two(wing)]); rt, an = (.160, .850), 34
    pr = wing_rows(Fw, rt, an, [("primary", .72, [-.050, -.005, .040, .085], .092, [.46, .44, .40, .34], .028, [BK, shade(BK, 1.35)]*2, None, -1, .05, -.2, 0, -.26), ("secondary", .56, [-.150, -.082, -.014, .054, .118], .096, [.335, .36, .365, .35, .31], .028, alt(BK, 5, 1.45, 1.15), None, .5, .10, .25)])
    fw = wing_rows(Fw, rt, an, [("greater", .385, [-.175, -.095, -.015, .065, .140], .108, .32, .026, alt(W, 5, .98, .92), HEM, 3.5, .30, .25), ("median", .225, [-.140, -.050, .040, .125], .118, .26, .026, alt(W, 4, 1, .94), HEM, 5.5, .32, .25), ("middle", .105, [-.095, -.005, .085], .122, .21, .024, alt(W, 3, .97, .92), HEM, 7, .34, .25), ("lesser", -.005, [-.045, .045], .125, .18, .024, alt(W, 2, 1, .95), HEM, 8, .36, .2)])
    fw += [ball("bend", [.262, .800, .060], [.13, .30, .22], W, rotate=[-26, 16, 6], blend=.04)]
    bk = rows_on("back", F, [(back, .93, (-.09, .09)), (back, .85, (-.155, 0, .155)), (back, .76, (-.08, .08)), (back, .66, (-.155, 0, .155)), (back, .56, (-.09, .09))], lambda x: (x*.1, -.75, -.7), .165, .22, .026, W, HEM, 4.5, .45, (1, .94))
    br = rows_on("breast", F, [(front, .72, (-.21, -.07, .07, .21)), (front, .61, (-.14, 0, .14)), (front, .50, (-.20, -.07, .07, .20)), (front, .40, (-.07, .07))], lambda x: (x*.4, -1, -.2), .155, .20, .024, W, HEM, 3, .65, (1, .95))
    tl = [plate(f"tail{i}", (x, .435+y, -.56), (sx, -.40, -1), (nx, 1, -.40), .100, ln, .028, shade(W2, (1, .92)[i % 2]), **({} if i == 0 else m_)) for i, (x, y, sx, nx, ln) in enumerate(((0, .016, 0, 0, .36), (.036, .004, .09, .12, .355), (.070, -.012, .19, .26, .33), (.098, -.032, .30, .42, .29)))]
    tl += [plate("cover", (0, .525, -.48), (0, -.50, -1), (0, 1, -.5), .15, .24, .026, W), plate("cover_side", (.080, .500, -.47), (.07, -.50, -1), (.5, 1, -.5), .14, .23, .026, W2, **m_)]
    legs, claws = [], []
    for q, sg, dz, tu in (("L", 1, .045, 20), ("R", -1, -.03, -14)):
        a, b = web_foot("leg"+q, (sg*.155, .235, -.025+dz), (sg*.165, .072, .025+dz), .036, .270, 31, OR, shade(OR, .90), "#6d4a2a", tu); legs += a; claws += b
    animal_out(AN+"pelican", "c02", "White pelican at rest, its head drawn back so that the huge bill lies on its breast. Drawn in units of 80 cm inside a shrunk group. Mass: heavy leaning body, short legs, neck folded in an S, small head. Added: a long flat orange bill with a ridge and hooked nail, thin jaw rods and between them a yellow pouch with long folds; bare yellow skin round the eyes, ragged crest at the nape; white wings in rows with fine grey hems over black flight feathers; short tail; scaled orange legs and webbed feet. Cut: two gutters along the bill, the folds of the pouch, lids, the hollow front edge of the webs. Mirror: wings, tail, bill, face.",
               "pelican", ["water bird", "pouch bird"], ["harbour"], [("Poultry", inflate(core, -.055, FLESH), .6), ("Feather", [*body, *sk, *crest, *two(wing), *two(pr), *two(fw), *bk, *br, *tl], .8), ("Skin_pouch", [H("Pouch", [grp("Bag", pouch), skin, *ec])], .55), ("Horn", [*legs, *claws, H("Bill", [grp("Upper", upper), *jaw])], .45), ("Eyes", [H("Eyes", ey)], .10)],
               {"Poultry": "poultry", "Feather": FE, "Skin_pouch": "skin", "Horn": "horn", "Eyes": "obsidian"}, .8)
    head_spot(AN+"pelican", "c02", V(at)+V(0, .024, -.01), .205, .8)
RED_NAIL = "#d9542a"


FUN = {k: v for k, v in list(globals().items()) if k in ("owl", "hawk", "crow", "parrot", "parakeet", "seagull", "swan", "pelican")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
