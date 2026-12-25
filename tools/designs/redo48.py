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
        grp("rays", [box("ray", [0, 0, 0], [.0095, .062, .030], shade(BU, .88), rotate=[0, 0, 0])], at=[0, 0, .034], repeat=rad(20, .182, "z"), mode="sub")], at=[.158, .010, .292], rotate=[-2, 24, 0])
    face = [grp("Face", [dish], mirror="x")]
    hF = B.Hide([*skull, dish]); ec, ey = eye_pair(hF, (.158, .010, .292), 24, 2, .083, .080, .074, 0, "#f0a21e", CR, "#3a2a1f", (.60, .60), .030, face=.25); amber, dark = split(ey, 1)
    HM = B.Hide([*skull, grp("m", [dish], mirror="x")]); brow = [{**B.lay(n, HM, front, p, q, [x*.15 for x in q], CR, .008), **m_} for n, p, q in (("brow", [(.022, -.050), (.026, .045), (.058, .135), (.115, .215), (.175, .255)], [.016, .026, .030, .026, .014]), ("brow_in", [(.012, .060), (.024, .150), (.060, .240)], [.022, .028, .014]), ("whisker", [(.030, -.060), (.040, -.115), (.075, -.175)], [.018, .028, .013]))]
    beak = [spl("upper", [(0, -.020, .345, .040), (0, -.055, .392, .040), (0, -.105, .398, .026), (0, -.145, .378, .011)], "#d8b04e"), spl("lower", [(0, -.085, .345, .026), (0, -.128, .352, .012)], "#a98236"), ball("nostril", [.030, -.040, .405], [.014, .020, .020], "#5d4417", mode="sub", **m_)]
    cap = []
    for j, (v, y, xs) in enumerate(((over, .20, (0,)), (over, .10, (-.13, .13)), (over, -.02, (-.22, 0, .22)), (over, -.14, (-.12, .12)), (back, 1.50, (-.23, 0, .23)), (back, 1.42, (-.26, -.09, .09, .26)), (back, 1.29, (-.18, 0, .18)))):
        cap += edged(f"cap{j}_", F, [v(x+.01, y) for x in xs], [(x*.8, -.3 if v is over else -1, -1) for x in xs], .175, .21, .028, alt(B1, len(xs), 1, .88), DK, 5, .55, by=.12)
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


FUN = {k: v for k, v in list(globals().items()) if k in ("owl", "hawk", "crow", "parrot", "parakeet", "seagull", "swan", "pelican")}
if __name__ == "__main__":
    for n in sys.argv[1:] or FUN: FUN[n]()
