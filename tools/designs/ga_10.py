"""Quality redo: light willow_tree and maple_tree, jumpsuit, tights, stockings, handkerchief, locket, veil.
Usage: python tools/designs/ga_10.py [id ...] [a|b]     a writes candidate c02, b writes c03; the two trees have one version, c04.
The trees are written for one quarter and mirrored to four."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from ga_08 import *

# ---------------------------------------------------------------- trees (metres)
# A mirror costs nothing: a point is folded into the one quarter that is written. A repeat of a group is cheap in the file, but every
# copy is measured at every point near the group, so here it only stacks the leaves of one strand.
def quarters(name, kids, turn, lean):
    """One quarter (x and z positive) mirrored to four; turned and leaning, so that the mirror planes face no viewer."""
    return grp(name, [grp("quarter", kids, mirror="xz")], rotate=[lean[0], turn, lean[1]])
def willow_light(kind):
    W_ = .14; leaf_shape = ball       # the turns 32.6 and 66.5 below were picked so that the coarse check for loose parts finds none: it takes single leaf tips for loose ones
    g = np.random.default_rng(5); BR, BR2, BR3 = "#6b4a33", "#4a3222", "#7b5940"; LT, MD, DK, YG = "#86b34c", "#699a3c", "#46732e", "#9dc560"
    tr = [(.05, -.2, 0, .46), (.02, .35, 0, .40), (-.06, 1.1, .02, .33), (.02, 1.9, .02, .31), (.12, 2.5, 0, .32)]
    wood = [spl("trunk", tr, BR), *[spl(f"root{i}", [(.02+.18*math.sin(q), .55, .18*math.cos(q), .20), (.02+.48*math.sin(q), .16, .48*math.cos(q), .15), (.02+l*math.sin(q+.2), .0, l*math.cos(q+.2), .08)], BR, .16) for i, (q, l) in enumerate(((.3, .95), (1.5, .85), (2.5, .9), (3.7, 1.0), (4.6, .85), (5.5, .9)))]]
    P0 = Cloth(list(wood)); ty = [p[1] for p in tr]
    wood += [spl("limb_"+k, v, BR, .10) for k, v in {"l": [(.05, 2.35, 0, .27), (-.45, 3.2, .05, .21), (-1.0, 4.4, .15, .16), (-1.0, 6.4, 0, .07)], "r": [(.15, 2.35, 0, .25), (.65, 3.1, -.10, .20), (1.15, 4.2, -.15, .15), (1.2, 6.3, -.1, .06)],
             "f": [(-.6, 3.45, .06, .15), (-.35, 4.3, .75, .12), (-.1, 5.2, 1.35, .08)], "b": [(.75, 3.3, -.12, .15), (.5, 4.4, -.85, .12), (.1, 5.5, -1.3, .08)], "m": [(-.9, 4.2, .12, .13), (-.3, 5.6, .0, .10), (.05, 7.2, .0, .06)]}.items()]
    def strand(n, p, d, ln, c):
        """Hanging from p, leaning a little to d: two crossed pairs of slender leaves, stacked by a repeat."""
        st = .27; m = max(3, round(ln/st)); q = g.uniform(0, 1.57); w = g.uniform(.17, .21)
        up_ = unit((-d[0]*.06, 1, -d[1]*.06)); z = V(math.sin(q), 0, math.cos(q)); return put(n, basis(up_, unit(z-up_*(z@up_))), p-up_*st*(m-1)/2, [leaf_shape("leaf", [w*.36, -.15, 0], [.150, .47, W_], c, rotate=[0, 0, 29], **M), leaf_shape("leaf2", [0, -.015, w*.36], [W_, .47, .150], c, rotate=[-29, 0, 0], mirror="z")], repeat=lin(1, m, 1, 0, st, 0))
    # tiers of boughs in the quarter: number, reach, height of the arch, length of the strands, colours
    sets = [("A", 32.6, (2, -3), [(1, .55, 7.65, 1.9, LT, MD), (2, 2.35, 6.35, 2.7, MD, LT), (3, 3.65, 4.35, 2.9, LT, MD)]), ("B", 66.5, (-3, 2), [(1, 1.45, 7.10, 2.3, MD, LT), (2, 3.10, 5.35, 3.0, YG, MD), (3, 3.80, 3.65, 2.5, MD, LT), (1, 1.9, 4.6, 2.6, DK, DK)])]
    leaf, boughs = [], []
    for nm, turn, lean, tiers in sets:
        lk, bk_ = [], []
        for k, (n, r0, y0, ln, c1, c2) in enumerate(tiers):
            for i in range(n):
                q = math.radians(90*(i+.5+g.uniform(-.14, .14))/n); r = r0*g.uniform(.93, 1.07); y = y0+g.uniform(-.25, .25); d = (math.sin(q), math.cos(q)); o = V(d[0], 0, d[1]); sd = V(d[1], 0, -d[0])
                tip = r*o+V(0, y, 0); root = o*r*.20+V(0, y-.95, 0); mid = o*r*.62+V(0, y-.10, 0); end = tip+o*.40-V(0, .42, 0); b = f"{k}{i}"; bg = [(*root, .07), (*mid, .055), (*tip, .040)]
                bk_.append(spl("bough"+b, bg, BR3)); lk.append(spl("arch"+b, [(*(mid-o*.2), .11), (*(tip+V(0, .0, 0)), .15), (*(end-V(0, .2, 0)), .12)], c2))
                for j, (p_, q_) in enumerate(((mid-o*.30-V(0, .06, 0), tip-o*.10+V(0, .02, 0)), (tip-o*.12+V(0, .03, 0), end+o*.03-V(0, .10, 0)))):      # leaves lie along the arch, on the flat part and down the bend
                    ax = unit(p_-q_); l = np.linalg.norm(q_-p_); m = max(2, round(l/.24)); lk.append(put(f"top_leaves{b}{j}", basis(ax, V(0, 1, 0)-ax*ax[1]), mix(p_, q_, .5)+V(0, .03, 0), [leaf_shape("leaf", [.09, -.10, .01], [.16, .46, .13], c1, rotate=[0, 0, 27], **M), leaf_shape("leaf2", [0, -.02, .06], [.14, .40, .12], c2, rotate=[-14, 0, 0])], repeat=lin(1, m, 1, 0, l/m, 0)))
                for j, (f, s_, l, c) in enumerate(((1.0, .02, 1.0, c1), (.93, .25, .86, c1), (.90, -.25, .93, c2), (.66, .22, .80, c2), (.62, -.22, .72, c1))):
                    u = mix(mid, tip, (f-.62)/.38) if f < 1 else end; l = min(ln*l*g.uniform(.9, 1.1), u[1]-.55-g.uniform(0, .7)); p_ = u+sd*s_*g.uniform(.9, 1.1)+V(0, .04, 0); lk.append(strand(f"strand{b}{j}", V(max(.2, p_[0]), p_[1], max(.2, p_[2])), d, l, c))
        leaf.append(quarters("Plumes"+nm, lk, turn, lean)); boughs.append(quarters("Boughs"+nm, bk_, turn, lean))
    leaf.append(grp("Inner_crown", [ball("inner", [0, 6.3, 0], [2.0, 1.7, 2.0], DK), ball("inner2", [.4, 5.5, .2], [2.0, 1.1, 1.8], DK, blend=.3)]))
    wood_ = [grp("Trunk", [*wood, *bark(P0, 5, .45, 2.25, BR2, 3, .040, ((ty, [p[0] for p in tr]), (ty, [p[2] for p in tr]))), box("ground", [0, -1, 0], [9, 2, 9], BR2, mode="sub")]), *boughs]
    about = "Weeping willow. Wood: a short leaning trunk with furrowed bark and flared roots, forked into limbs. Symmetry: the boughs and their plumes are written for one quarter and mirrored to four, in two sets of tiers that are turned and lean differently, so that no mirror plane shows. Repeats: a strand is two crossed pairs of slender leaves, stacked. Two greens, gaps between the plumes, a small plain inner crown."
    return tree_out("willow_tree", ["willow", "weeping willow"], about, wood_, leaf, "willow")

def maple_light(kind):
    g = np.random.default_rng(9); BR, BR2 = "#7a5d45", "#523c2c"; GI, G1, G2, Y1, Y2, O1, O2 = "#2d4c1a", "#537f28", "#6f962f", "#a3a733", "#c9ab38", "#d98a35", "#cf6428"
    tr = [(.0, -.2, 0, .34), (.0, .4, 0, .28), (.04, 1.3, .02, .235), (.0, 2.3, 0, .22), (.02, 3.6, 0, .20), (0, 6.0, 0, .08)]
    wood = [spl("trunk", tr, BR), *[spl(f"root{i}", [(.12*math.sin(q), .50, .12*math.cos(q), .15), (.36*math.sin(q), .14, .36*math.cos(q), .11), (l*math.sin(q), .0, l*math.cos(q), .06)], BR, .12) for i, (q, l) in enumerate(((.5, .70), (1.7, .62), (2.9, .72), (4.1, .64), (5.3, .70)))]]
    P0 = Cloth(list(wood)); ty = [p[1] for p in tr]
    boughs = [spl(f"bough{i}", [(.02, y, .02, .11), (.42*r*math.sin(q), y+.35*h, .42*r*math.cos(q), .08), (r*math.sin(q), y+h, r*math.cos(q), .045)], BR) for i, (q, y, r, h) in enumerate(((.45, 1.75, 2.3, .95), (1.15, 1.95, 2.2, 1.0), (.8, 2.5, 1.8, 1.5)))]
    # the crown: clumps in even spread over a quarter of a ball, some further out than others
    CY, RX, RY = 5.0, 2.75, 2.70; cl = []
    for y, n, r in ((-.86, 1, .80), (-.55, 3, .86), (-.12, 3, .98), (.30, 3, .95), (.66, 2, .92), (.93, 1, .85)):
        for i in range(n): q = math.radians(90*(i+.5+g.uniform(-.18, .18))/n); w = math.sqrt(1-y*y); o = g.uniform(.94, 1.10); cl.append((RX*w*math.sin(q)*o, CY+RY*(y+g.uniform(-.09, .09))*o, RX*w*math.cos(q)*o, r*g.uniform(.92, 1.08)))
    balls = [ball(f"clump{i}", R(c[:3]), [2*c[3], 1.7*c[3], 2*c[3]], GI) for i, c in enumerate(cl)]; inner = [ball("inner", [0, CY, 0], [5.2, 5.2, 5.2], GI)]
    F = SDF([*inner, *balls]); P = g.uniform(V(0, 1.4, 0), V(4.6, 9.2, 4.6), (40000, 3)); P = P[abs(F(P)) < .35]
    gr = lambda P: (lambda q: q/np.linalg.norm(q, axis=1)[:, None])(np.stack([F(P+v)-F(P-v) for v in np.eye(3)*.01], 1))
    for _ in range(7): P = P-gr(P)*(F(P)*.8)[:, None]
    P = P[(abs(F(P)) < .02) & (P[:, 0] > .10) & (P[:, 2] > .10)]; keep = []; gap = .675
    for i, p in enumerate(P):
        if not keep or ((P[keep]-p)**2).sum(1).min() > gap*gap: keep.append(i)
    P = P[keep]; N = gr(P); leaf = []; hot = [V(*c[:3])+unit((c[0], 1.4, c[2]))*c[3] for c in cl[1::4]]
    for i, (p, n) in enumerate(zip(P, N)):
        t = .26*n[1]+.10*(p[1]-4.5)/3+g.uniform(-.13, .13)+.60*max(0, 1-min(np.linalg.norm(p-h) for h in hot)/.95); c = [G1, G2, Y1, Y2, O1, O2][int(np.clip((t+.12)/.17, 0, 5))]
        # a leaf lies like a roof tile: its middle on the clump, its tip hanging outward
        out = unit((n[0], 0, n[2])) if math.hypot(n[0], n[2]) > .05 else V(0, 0, 1); ax = unit(n*.75+V(0, .55, 0)*(1 if n[1] > -.3 else 0)+g.normal(0, .12, 3)); z = unit(out-ax*(out@ax)); z = unit(z+unit(np.cross(ax, z))*g.uniform(-.45, .45)); x = np.cross(ax, z); s = g.uniform(1.08, 1.32); o = p+ax*.09
        L_ = lambda q, l, h, r: (*(o+(x*math.sin(q)+z*math.cos(q))*l*s+ax*h), r*s)
        # one line from lobe to lobe through the palm: five points, each thin at its tip
        leaf.append(spl(f"leaf{i}", [L_(-1.95, .50, -.06, .035), L_(-1.2, .05, .06, .150), L_(-1.0, .70, -.07, .035), L_(-.6, .10, .07, .155), L_(0, .88, -.11, .035), L_(.6, .10, .07, .155), L_(1.0, .70, -.07, .035), L_(1.2, .05, .06, .150), L_(1.95, .50, -.06, .035)], c, curvature=0))
    print("leaves in a quarter", len(P))
    wood_ = [grp("Trunk", [*wood, *bark(P0, 5, .40, 1.95, BR2, 4, .030, ((ty, [p[0] for p in tr]), (ty, [p[2] for p in tr]))), box("ground", [0, -1, 0], [9, 2, 9], BR2, mode="sub")]), quarters("Boughs", boughs, 25, (0, 0))]
    about = f"Maple in early autumn. Wood: a straight trunk with furrowed bark and flared roots, boughs that fan out into the crown. Symmetry: the round crown is written for one quarter and mirrored to four, turned so that no mirror plane faces a viewer. Over a plain dark inner crown of clumps lie {len(P)} leaves a quarter, each one line that runs from point to point through the palm: five points, overlapping like tiles, green in the shade and yellow to orange at the ends of some clumps."
    return tree_out("maple_tree", ["maple", "autumn tree", "fall tree"], about, wood_, [quarters("Crown", [*inner, *balls, *leaf], 25, (2, -2))], "wood")

# ---- clothes: helpers (decimetres)
CLEAR, CLR = {"Plastic": .55}, "#cfd8dc"
def clip_hanger(y, w, hy=1.5):
    """Clear bar frame with its lower bar at y, a wooden middle and a steel hook. -> plastic, wood, steel."""
    pl = [rod("bar_low", (-w, y, 0), (w, y, 0), .085, CLR, round=1), rod("bar_top", (-w, y+.46, 0), (w, y+.46, 0), .085, CLR, round=1), rod("end", (w, y, 0), (w, y+.46, 0), .085, CLR, round=1, **M)]
    wd = [grp("block", [poly("p", [(-.66, y+.28), (.66, y+.28), (.66, y+.52), (.46, y+.62), (.16, y+.74), (-.16, y+.74), (-.46, y+.62), (-.66, y+.52)], -.20, .20, WO), box("groove", [0, y+.38, 0], [3, .02, 3], "#8f6238", mode="seam", blend=.018), box("bevel", [0, y+.74, .20], [3, .12, .12], WO, mode="sub", rotate=[45, 0, 0], mirror="z")])]
    pts = [(0, .66), (0, 1.0), (.12, 1.16), (.34, 1.36), (.30, 1.68), (.02, 1.84), (-.28, 1.70), (-.36, 1.46)]; f = hy/1.5
    st = [spl("hook", [(x*f, y+.66+(q-.66)*f, 0, .062) for x, q in pts], ST), ball("tip", [-.36*f, y+.66+.80*f, 0], [.17]*3, ST), cyl("collar", [0, y+.77, 0], .12, .10, ST, round=.3)]
    return pl, wd, st
def flat_tube(n, rows, c, g=0, blend=.45):
    """A softly filled tube of flat section along a line in the x-y plane: rows (x, y, z, half width, half depth). Three cords side by side."""
    q = curve([(r[0], r[1], 0, 0) for r in rows], 9)[:, :2]; k = [i*9 for i in range(len(rows)-1)]+[len(q)-1]; t = [unit(q[min(len(q)-1, i+2)]-q[max(0, i-2)]) for i in k]; out = []
    for j, f in enumerate((0, 1, -1)): out.append(spl(f"{n}{j}", [(x+f*(w-d)*u[1]*-1, y+f*(w-d)*u[0], z, d*(1 if f == 0 else .97)+g) for (x, y, z, w, d), u in zip(rows, t)], c, blend if j else 0))
    return out
FOOT = [(.10, -3.55, .52, .34), (-.02, -4.05, .55, .37), (-.42, -4.52, .50, .36), (-.95, -4.92, .42, .33)]
def sock(x, y, top, zf=1., ln=1.):
    """Rows of a hanging sock, its foot turned to -x: top rows (y, half width, half depth) then ankle, heel, toe."""
    return [(x, y+a, .0, w, d) for a, w, d in top]+[(x+a, y+b+top[-1][0]+3.0, .0, w, d*zf) for a, b, w, d in FOOT]
def blades(n, x0, m, pitch, y0, y1, c, at=(0, 0, 0), turn=0, blend=.02):
    """Knitted ribs: upright sheets whose crossing with the surface is pressed in, a groove each."""
    return grp(n, [box("rib", [x0, (y0+y1)/2, 0], [.012, y1-y0, 4], c, repeat=lin(m, 1, 1, pitch, 0, 0))], at=at, rotate=[0, 0, turn], mode="seam", blend=blend)

# ---------------------------------------------------------------- stockings
def stockings(kind):
    a = kind == "a"; C, CD, CL, IN = ("#5a3a55", "#3b2338", "#694663", "#33202f") if a else ("#6d4093", "#432459", "#7c4da4", "#3a2150"); YE = "#e2b23c"; B = 5.05; X = .82
    top = [(.05, .66, .34), (-1.2, .66, .35), (-2.4, .58, .34)] if a else [(.05, .60, .44), (-1.2, .60, .46), (-2.4, .52, .43)]
    rows = sock(0, B, top, 1 if a else 1.15); body = flat_tube("leg", rows, C); hx, hy = .33, B+top[-1][0]-.72
    heel = ball("heel", [hx, hy, 0], [.78, .84, .70 if a else .82], C, blend=.30); full = [*body, heel]; tc = C if a else YE
    reg = lambda n, x, y, sx, sy, t: box(n, [x, y, 0], [sx, sy, 4], C, rotate=[0, 0, t]); foot_y = B+top[-1][0]-.6
    kids = [*full, over_("Toe_cap", full, [reg("t", -1.30, foot_y-1.62, 1.1, 1.6, -45)], .035, CL if a else YE, .03), over_("Heel_cap", full, [S("cylinder", "h", [hx+.20, hy-.08, 0], [1.0, 4, 1.0], C, axis="z")], .035, CL if a else YE, .03)]
    knit = [blades("ribs_leg", 0, 9, .155, B-2.95, B-.6, CD, blend=.022), blades("ribs_foot", 0, 7, .155, -.75, .75, CD, at=(-.42, foot_y-1.02, 0), turn=-46, blend=.020)]
    if a:       # two columns of cable, front and back: one crossing, stacked
        d = .355; kids += [*knit, grp("Cables", [grp("cable", [spl("under", [(.12, -.17, d-.03, .062), (0, 0, d-.03, .058), (-.12, .17, d-.03, .062)], C), spl("over", [(-.12, -.17, d, .062), (0, 0, d+.05, .070), (.12, .17, d, .062)], CL)], at=[.27, B-1.72, 0], repeat=lin(1, 7, 1, 0, .34, 0))], mirror="xz")]
    else:
        for i in range(5): kids.append(over_(f"Stripe{i}", full, [box("s", [0, B-.98-.50*i, 0], [4, .25, 4], YE)], .035, YE, .02))
        kids += [over_("Stripe_foot", full, [reg("s", -.40, foot_y-1.0, .26, 1.8, -45)], .035, YE, .02), knit[0]]
    kids += [spl("instep_fold", [(-.42, foot_y-.10, .22, .03), (-.18, foot_y-.28, .37, .055), (.10, foot_y-.34, .33, .03)], C, .06), spl("instep_fold2", [(-.40, foot_y-.36, .24, .03), (-.10, foot_y-.50, .37, .05), (.15, foot_y-.52, .33, .03)], C, .06)]
    cf = over_("Cuff", body, [box("c", [0, B-.26, 0], [4, .72, 4], C)], .085, CL, .04, [blades("ribs", 0, 13, .108, B-.75, B+.6, CD, blend=.02)])
    hol = {**grp("hollow", bigger(body, -.10, IN)), "mode": "sub"}; cut = box("mouth", [0, B+.10+5, 0], [6, 10, 6], IN, mode="sub", blend=.02)
    one = grp("Stocking", [*kids, cf, hol, cut], at=[.13, 0, 0], repeat=lin(2, 1, 1, 2*X, 0, 0)); pl, wd, st = clip_hanger(B+.10, 1.75)
    about = "Pair of knee-high stockings hung from a clear bar hanger, empty but softly filled out. Mass: a tube of flat section that turns into heel, instep and toe. Repeats: one stocking placed twice; " + ("cable columns, one crossing stacked and mirrored to front and back; " if a else "") + "ribs as repeated grooves. Laid on, the knit's own surface a step proud: folded cuff, heel and toe caps" + ("" if a else ", stripes") + ". Cut: hollow with an open mouth. Added: folds at the instep, hanger with wooden middle and steel hook."
    return out_("stockings", ["long socks", "stocking"]+([] if a else ["striped stockings"]), about, {"Cotton": {"material": "cotton", "hollow": True}, "Plastic": "plastic", "Wood": "wood", "Steel": "steel"}, {"Cotton": ([one], .95), "Plastic": (pl, .15), "Wood": (wd, .55), "Steel": (st, .3, 1)}, ["home", "bedroom"], .1, "wall", -.02, CLEAR)

# ---------------------------------------------------------------- tights
def tights(kind):
    a = kind == "a"; C, CD, CL, IN = ("#38383d", "#1c1c20", "#45454b", "#1a1a1d") if a else ("#a3283a", "#6b1624", "#b53a4b", "#5e1420")
    if a:       # folded over the bar: the seat in front with the waistband at its lower edge, the legs behind
        B = 6.75; seat = [box("seat", [0, B-1.72, .22], [3.15, 3.60, .60], C, round=.85)]; bend = grp("bend", [cyl("roll", [0, B-.06, -.04], .36, 3.0, C, axis="x", round=.5)])
        legs = []
        for i, (x, z, dx) in enumerate(((-.72, -.24, 0), (.96, -.30, .05))):
            r = [(x*.98, B-.05, z, .76, .28), (x, B-1.8, z, .74, .31), (x+dx, B-3.7, z+.06, .64, .33), (x+dx, B-4.35, z+.10, .56, .34)]; q = [(x+dx+u, B-1.10+v, z+.14, w, d) for u, v, w, d in FOOT]; legs += [grp(f"Leg{i}", [*flat_tube("leg", [*r, *q], C), ball("heel", [x+dx+.33, B-4.82, z+.12], [.78, .84, .70], C, blend=.30)])]
        F0 = Cloth(seat); fr = F0.fr
        fl = folds(F0, [(fr, [(-1.15, B-.3), (-1.05, B-1.3), (-1.18, B-2.4)], .10), (fr, [(1.05, B-.3), (1.20, B-1.4), (1.05, B-2.6)], .10), (fr, [(-.45, B-.2), (-.55, B-.9), (-.42, B-1.7)], .08), (fr, [(.50, B-1.2), (.42, B-2.0), (.55, B-2.9)], .08)], C)
        F = Cloth([*seat, *fl]); seam = [F.line("seat_seam", fr, [(.02, B-.1), (0, B-1.0), (.03, B-2.2), (.02, B-3.2)], .040, CD, .006, .03, 4, mode="sub"), F.line("gusset", fr, [(-.34, B-.02), (-.16, B-.9), (.02, B-1.5)], .024, CD, .004, .02, 3, mode="sub"), F.line("gusset2", fr, [(.36, B-.02), (.19, B-.9), (.03, B-1.5)], .024, CD, .004, .02, 3, mode="sub")]
        band = over_("Waistband", seat, [box("b", [0, B-3.36, 0], [6, .44, 4], C)], .055, CL, .04, [blades("ribs", 0, 25, .135, B-3.7, B-3.1, CD, blend=.022)]); feet = []
        for i, (x, z, dx) in enumerate(((-.72, -.24, 0), (.96, -.30, .05))):
            lg = legs[i]["children"]; X = x+dx; feet += [over_(f"Toe{i}", lg, [box("t", [X-1.44, B-1.10-5.36, 0], [1.1, 1.6, 4], C, rotate=[0, 0, -45])], .03, CL, .03), *[spl(f"instep{i}{j}", [(X-.44, B-4.62-.26*j, z+.34, .03), (X-.16, B-4.80-.26*j, z+.50, .055), (X+.14, B-4.85-.26*j, z+.46, .03)], C, .06) for j in range(2)], *[spl(f"ankle{i}{j}", [(X-.42, B-4.05-.24*j, z+.30, .03), (X, B-4.12-.24*j, z+.43, .05), (X+.42, B-4.02-.24*j, z+.30, .03)], C, .06) for j in range(1)]]
        cloth = [grp("Tights", [grp("seat", [*seat, bend, *fl], blend=0), *legs, *seam, band, *feet])]; low = B-1.10-4.92-.42; pl, wd, st = clip_hanger(B+.02, 1.95)
        what = "folded once over the bar: the seat hangs in front with its seams and the ribbed waistband at the lower edge, the two legs with their feet come out behind it"
    else:       # full length, hung by the waistband
        B = 9.1; hip = ovals("hip", [(B, 1.20, .48, 0), (B-.6, 1.30, .56, 0), (B-1.6, 1.44, .63, -.02), (B-2.3, 1.42, .60, -.02)], C, .45); legs = []
        for i, sg in enumerate((1, -1)):
            X = sg*.92; q = [(X+u, B-3.95+v, .06, w, d) for u, v, w, d in FOOT]; legs += [*flat_tube(f"leg{i}", [(sg*.70, B-1.9, 0, .72, .50), (sg*.80, B-3.6, .02, .64, .47), (X, B-5.2, .04, .54, .42), (X, B-6.6, .04, .50, .38), *q], C), ball(f"heel{i}", [X+.33, B-7.68, .06], [.78, .84, .72], C, blend=.30)]
        full = [*hip, *legs]; F0 = Cloth(full); fr, bk = F0.fr, F0.bk
        fl = folds(F0, [(fr, [(sg*x0, B-y0), (sg*x1, B-y1), (sg*x2, B-y2)], .085) for sg in (1, -1) for x0, y0, x1, y1, x2, y2 in ((.10, 2.5, .55, 2.75, 1.1, 2.6), (.30, 4.7, .75, 4.9, 1.2, 4.75), (.35, 5.1, .80, 5.28, 1.25, 5.1), (.50, 7.15, .9, 7.28, 1.32, 7.1))]+[(bk, [(sg*.15, B-2.6), (sg*.6, B-2.85), (sg*1.15, B-2.7)], .085) for sg in (1, -1)]+[(bk, [(sg*.35, B-4.8), (sg*.8, B-5.0), (sg*1.25, B-4.85)], .085) for sg in (1, -1)], C)
        seam = [F0.line("seat_front", fr, [(0, B-.3), (0, B-1.4), (0, B-2.3)], .036, CD, .005, .02, 3, mode="sub"), F0.line("seat_back", bk, [(0, B-.3), (0, B-1.4), (0, B-2.3)], .036, CD, .005, .02, 3, mode="sub")]
        band = over_("Waistband", hip, [box("b", [0, B-.02, 0], [6, .56, 4], C)], .06, CL, .04, [blades("ribs", 0, 21, .125, B-.6, B+.8, CD, blend=.022)]); hol = {**grp("hollow", bigger(hip, -.10, IN)), "mode": "sub"}
        toes = [over_(f"Toe{i}", legs[i*4:i*4+4], [box("t", [sg*.92-1.30, B-3.95-5.22, 0], [1.1, 1.6, 4], C, rotate=[0, 0, -45])], .03, CL, .03) for i, sg in enumerate((1, -1))]
        cloth = [grp("Tights", [*full, *fl, *seam, band, *toes, hol, box("mouth", [0, B+.20+5, 0], [6, 10, 6], IN, mode="sub", blend=.02)])]; low = B-3.95-4.92-.42; pl, wd, st = clip_hanger(B+.28, 1.75)
        for sg in (1, -1): wd.append(box(f"clip{sg}", [sg*1.0, B+.12, 0], [.34, .62, 1.10], WO, round=.15))
        what = "hung full length by the ribbed waistband: hips and two legs that end in feet"
    about = f"Tights on a clear bar hanger, empty but softly filled out, {what}. Mass: tubes of flat section that turn into heel, instep and toe. Cut: seams, ribs of the waistband as one repeated groove. Laid on: waistband and toe caps, the knit's own surface a step proud. Added: soft folds at instep and ankle, hanger with wooden middle and steel hook."
    return out_("tights", ["pantyhose", "leggings", "stockings with a seat"], about, {"Cotton": {"material": "cotton", "hollow": True}, "Plastic": "plastic", "Wood": "wood", "Steel": "steel"}, {"Cotton": (cloth, .9), "Plastic": (pl, .15), "Wood": (wd, .55), "Steel": (st, .3, 1)}, ["home", "bedroom"], .1, "wall", -low, CLEAR)

# ---------------------------------------------------------------- jumpsuit
def jumpsuit(kind):
    a = kind == "a"; N, ND, NL, IN, BR = ("#43587f", "#26344f", "#4d638c", "#2c3a55", "#b9bdc0") if a else ("#d9752b", "#8f4413", "#e2853d", "#9c4f1c", "#c4c8cc"); t = .10; dy = 6.3
    rows = [(5.9, 2.06, 1.04, 0), (7.1, 2.10, 1.08, 0), (8.2, 2.02, 1.05, .02), (10.2, 2.14, 1.11, .04), (11.3, 2.16, 1.08, .04), (12.1, 1.98, .96, 0), (12.6, 1.62, .78, -.05)]
    if not a: rows[1:3] = [(7.2, 2.08, 1.08, 0), (8.3, 1.84, .98, .02)]
    torso = [*ovals("body", rows, N), *shoulders(dy, N), ball("chest", [.95, 11.2, .52], [1.7, 1.9, .90], N, blend=.35, **M)]
    lx = (1.04, 1.08, 1.12, 1.16, 1.18); leg = spl("leg", [(x, y, z, r) for x, y, z, r in zip(lx, (6.3, 4.8, 3.1, 1.3, -.6), (0, .02, .06, .05, .04), (1.0, .98, .90, .86, .84))], N, .18, **M)
    mass = [*torso, leg]; C0 = Cloth(mass); fr, bk = C0.fr, C0.bk; half_ = lambda L_: [{**x, **M} for x in L_]
    fl = half_([C0.line(f"fold{i}", v, q, w, N, -w*.50, w, 2, fade=True) for i, (v, q, w) in enumerate(((fr, [(1.95, 10.9), (1.70, 10.0), (1.55, 9.0)], .12), (fr, [(1.60, 8.35), (1.1, 8.15), (.6, 8.25)], .10), (fr, [(.30, 5.95), (.85, 5.6), (1.5, 5.6)], .11), (fr, [(.55, 3.55), (1.05, 3.25), (1.7, 3.35)], .11), (fr, [(.55, 3.0), (1.1, 2.78), (1.75, 2.9)], .10), (fr, [(.65, .95), (1.15, .75), (1.75, .85)], .10),
        (bk, [(1.7, 11.0), (1.25, 10.1), (1.1, 8.9)], .13), (bk, [(1.5, 8.4), (1.0, 8.2), (.5, 8.3)], .11), (bk, [(.4, 4.7), (.95, 4.45), (1.6, 4.6)], .11), (bk, [(.55, 3.3), (1.1, 3.05), (1.7, 3.2)], .11)))])
    body = [*mass, *fl]; C = Cloth(body); T_ = Tube([(1.74, 12.42, -.10, .66), (2.30, 11.30, -.06, .69), (2.74, 9.9, .06, .63), (3.08, 8.5, .22, .56), (3.36, 7.10, .40, .50)])
    k = [T_.shape("sleeve", N), *[T_.ring(f"crease{i}", u, r_, N, a0, a1, lift=-r_*.55, slant=sn, m=5, fade=True, blend=r_) for i, (u, r_, a0, a1, sn) in enumerate(((.20, .10, 40, 230, .06), (.46, .12, 60, 250, .04), (.53, .12, 80, 270, -.03), (.60, .11, 100, 280, .04), (.80, .10, 30, 200, -.03)))]]; e, d = T_.at(1), T_.dir(1)
    sl = [grp("Sleeve", [*k, open_("end", T_, N)], blend=.08, **M)]; trims = [grp("Cuff", [rod("band", T_.at(.93)[:3], e[:3]+d*.02, e[3]+.07, NL, round=.12), rod("bore", e[:3]-d*1.2, e[:3]+d*.5, e[3]-.07, IN, mode="sub")], **M)]
    snap_ = lambda n, o, e, r_, **k: grp(n, [cyl("disc", [0, 0, 0], r_, .08, BR, axis="z", round=.4)], at=o, rotate=e, **k); side = lambda n, o, e, r_: grp(n, [snap_("s", o, e, r_)], **M)
    p, n = T_.on(.965, 200, .07); btn = [side("cuff_snaps", R(p), euler(basis((0, 1, 0), n)), .095)]; o, e = C.frame(fr, (1.10, 10.90), .14); btn.append(side("flap_snaps", o, e, .095)); seams = [T_.ring("armhole", .07, .028, ND, 0, 360, lift=0, m=11, mode="sub", blend=.015, **M)]
    g_ = lambda n, v, pts, w, m=2, **k: C.line(n, v, pts, w, ND, .004, .02, m, mode="sub", **k)
    seams += [g_("side_seam", C.rt, [(0, 10.9), (0, 8.4), (0, 6.2), (0, 3.4), (0, .1)], .028, **M), g_("hip_pocket", fr, [(1.35, 7.42), (1.62, 6.8), (1.86, 6.15)], .036, **M), g_("hip_stitch", fr, [(1.24, 7.42), (1.51, 6.78), (1.75, 6.12)], .018, **M), *[g_(f"inseam{i}", v, [(.12, 5.3), (.25, 3.6), (.34, 1.8), (.38, .1)], .024, **M) for i, v in enumerate((fr, bk))],
              g_("seat", bk, [(0, 7.5), (0, 6.4), (0, 5.45)], .030), g_("yoke_back", bk, [(0, 11.45), (.8, 11.45), (1.55, 11.45)], .034, **M), g_("crotch", fr, [(0, 6.05), (0, 5.7), (0, 5.4)], .030)]
    lay = lambda n, reg, rise, c=N, cuts=(), b=.04: over_(n, mass, reg, rise, c, b, cuts); fr_ = lambda n, y, w, h, z=2: box(n, [1.10, y, z], [w, h, 4], N, round=.04, **M); st_ = lambda n, y, w, h, z=2: box(n, [1.10, y, z], [w, h, 4], ND, mode="seam", blend=.014, **M)
    flap = lambda n, g_: poly(n, [(.38-g_, 11.24+g_), (.38-g_, 10.86-g_), (.46-g_, 10.76-g_), (1.74+g_, 10.76-g_), (1.82+g_, 10.86-g_), (1.82+g_, 11.24+g_)], .0, 4, N, **M)
    low_ = [fr_("pocket", 10.28, 1.36, 1.50), fr_("back_pocket", 5.95, 1.30, 1.36, -2), box("placket", [.05 if a else 0, 9.05, 2], [.56, 6.2, 4], N)]; cuts_ = [st_("stitch", 10.28, 1.24, 1.40), st_("stitch_back", 5.95, 1.18, 1.24, -2)]
    if a:       # hidden buttons: a placket down to the crotch, a waist seam
        patches = [lay("Laid_on", [*low_, box("waist", [0, 7.72, 0], [9, .30, 9], N)], .075, N, [*cuts_, box("placket_stitch", [-.15, 9.05, 2], [.022, 7, 4], ND, mode="seam", blend=.016)]), lay("Flaps", [flap("flap", 0)], .145, NL, [st_("stitch_flap", 11.0, 1.32, .38)])]; o, e = C.frame(fr, (.05, 11.94), .10); btn.append(snap_("top_snap", o, e, .115))
    else:       # a zip and a belt with a buckle
        patches = [lay("Laid_on", low_, .075, N, [*cuts_, box("tape_edge", [0, 9.05, 2], [.34, 9, 4], ND, mode="seam", blend=.022)]), lay("Flaps_belt", [flap("flap", 0), box("belt", [0, 7.78, 0], [9, .50, 9], N)], .145, NL, [st_("stitch_flap", 11.0, 1.32, .38), *[box(f"line{q}", [0, 7.78+q*.17, 0], [9, .02, 9], ND, mode="seam", blend=.016) for q in (1, -1)]])]
        for i, (v, x) in enumerate(((fr, 1.25), (bk, .9))): o, e = C0.frame(v, (x, 7.78), .15); patches.append(grp(f"Loop{i}", [box("loop", [0, 0, 0], [.24, .76, .16], N, round=.25)], at=o, rotate=e)); patches[-1] = grp(f"Loops{i}", [patches[-1]], **M)
        zf = lambda y: float(C0.at(fr, [(0, y)], .09)[0][0][2]); ys = (6.4, 7.3); btn.append(grp("Zip", [spl("spine", [(0, y, zf(y), .055) for y in (6.15, 7.4, 8.6, 9.8, 10.9, 11.95)], BR), box("gaps", [0, 9.05, 1.2], [1, .045, 1.6], "#7d8186", mode="sub", repeat=lin(1, 40, 1, 0, .15, 0))])); o, e = C.frame(fr, (0, 7.78), .20)
        btn += [grp("Buckle", [box("frame", [0, 0, 0], [.98, .66, .13], BR, round=.3), box("window", [.05, 0, 0], [.60, .40, 1], BR, mode="sub", round=.1), box("prong", [.02, 0, .03], [.80, .10, .10], BR, round=.4)], at=o, rotate=e)]; o, e = C.frame(fr, (0, 11.70), .15); btn.append(grp("Zip_pull", [box("slider", [0, .06, 0], [.22, .26, .12], BR, round=.3), box("tab", [0, -.24, .02], [.15, .40, .07], BR, round=.4)], at=o, rotate=e))
    # neck and folded collar
    vee = grp("neck_cut", [poly("v", [(0, 12.02), (.80, 13.35), (.80, 14.4), (-.80, 14.4), (-.80, 13.35)], .0, 4, IN), S("cylinder", "neck_hole", [0, 13.95, -.14], [1.62, 2.0, 1.30], IN)], mode="sub", blend=.02)
    skin = {**grp("skin", bigger(torso, .155, NL)), "mode": "intersect", "blend": .05}
    collar = grp("Collar", [grp("front", [poly("leaf1", [(.03, 12.06), (1.02, 11.74), (1.36, 12.62), (1.24, 13.2), (1.15, 14), (.03, 14)], .0, 4, NL)], **M), grp("rear", [box("fall", [0, 13.45, -1.6], [2.62, 1.72, 3.2], NL), S("cylinder", "corner", [0, 14.05, -1.6], [3.1, 6, 3.1], NL, axis="z", mode="intersect", blend=.1)], blend=.02), skin])
    cw = grp("collar_neck", [poly("v", [(0, 12.10), (.76, 13.25), (.76, 14.4), (-.76, 14.4), (-.76, 13.25)], .0, 4, NL), S("cylinder", "neck_hole", [0, 13.95, -.14], [1.50, 2.2, 1.18], NL)], mode="sub", blend=.04); Cs = Cloth(torso)
    P, _ = Cs.at(lambda x, z: ((x, 20, z), (0, -1, 0)), [(.80*math.sin(q), -.14+.68*math.cos(q)) for q in np.radians(np.linspace(62, 298, 11))], .13); roll = spl("collar_roll", [(*p_, .10) for p_ in P], NL, .06)
    cst = [Cs.line("collar_stitch", fr, [(.14, 12.13), (.95, 11.86), (1.24, 12.60), (1.14, 13.05)], .014, ND, .158, .01, 1, mode="sub", **M)]
    hollow = {**grp("hollow", [*bigger(torso, -t, IN), *bigger([leg], -t, IN), *bigger([T_.shape("arm", IN, **M)], -t, IN)]), "mode": "sub"}
    hems = over_("Hems", [leg], [box("h", [0, .20, 0], [9, .42, 9], N)], .035, NL, .03, [box("stitch", [0, .36, 0], [9, .02, 9], ND, mode="seam", blend=.014)])
    suit = grp("Suit", [*body, *sl, *seams, *patches, hems, hollow, vee, box("floor", [0, -5, 0], [20, 10, 20], ND, mode="sub", blend=.02)]); bar, hook = hanger(dy)
    about = ("Blue work" if a else "Orange") + " jumpsuit on a wooden hanger, one piece from collar to hems, empty but softly filled out. Mass: a torso of rounded-oval section with sloping shoulders that runs into two straight legs, two bent sleeves. Cut: hollow with the inside showing, V at the neck, seams, slanted hip pockets, stitching. Laid on, the cloth's own surface a step proud: " + ("covered placket, waist band" if a else "zip tape, belt with loops") + ", chest pockets with flaps, back pockets, hems, folded collar. Added: folds at armpits, waist, knees and elbows, cuffs, " + ("snaps" if a else "zip teeth and pull, buckle, snaps") + ", the hanger."
    return out_("jumpsuit", ["boiler suit", "coveralls", "one piece suit"], about, {"Cotton": {"material": "cotton", "hollow": True}, "Wood": "wood", "Steel": "steel"}, {"Cotton": ([suit, *trims, grp("Collar_set", [collar, roll, *cst, cw, {**grp("hollow2", bigger(torso, -t, IN)), "mode": "sub"}])], .85), "Wood": (bar, .55), "Steel": ([*hook, *btn], .3, 1)}, ["home", "shop"], .1, "wall")

# ---------------------------------------------------------------- handkerchief, folded in four, lying
def handkerchief(kind):
    a = kind == "a"; W, W2, W3, TAN = "#f3f1ec", "#e6e3dc", "#d5d1c8", "#c4a878"; s = 1.95; t = .052 if a else .060; kids = []; r = np.random.default_rng(2)
    def lines(t, clip):
        """Two bands of five tan lines, woven in: strips of the sheet's own shape, a hair proud."""
        return [grp("Stripes", [box("line", [0, .12, s/2-.52], [s-.01, .5, .028], TAN, repeat=lin(1, 1, 5, 0, 0, .085)), box("line2", [s/2-.52, .12, 0], [.028, .5, s-.01], TAN, repeat=lin(5, 1, 1, .085, 0, 0)), *clip])]
    hem = lambda y: box("hem_stitch", [0, y, 0], [s-.17, 1.2, s-.17], W3, mode="seam", blend=.012)
    # local frame: the free corner is +x +z, the folds are at -x and -z; the whole is turned so that the free corner faces the viewer
    for i in range(4):
        d = (3-i); off = (.0, .055, -.03, .03)[i], (.0, -.03, .05, .02)[i]; rot_ = (0, 2.6, -1.8, .4)[i]; y = t*(i+.5)
        if a:
            sh = [box("sheet", [0, 0, 0], [s, t, s], W if i % 2 else W2, round=.02)]; clip = [box("proud", [0, 0, 0], [9, t+.020, 9], TAN, mode="intersect")]
        else:       # a shell between two drums: every sheet curls up a little, the upper ones more, so the layers part at the free corner
            Rb = (70, 30, 19, 12)[i]; q = V(-.39, 0, -.39); e_ = V(3, 0, -3); bend = lambda n, dy, m: rod(n, q-e_+V(0, Rb+dy, 0), q+e_+V(0, Rb+dy, 0), Rb, W if i % 2 else W2, mode=m, blend=.012)
            sh = [box("square", [0, .12, 0], [s, .40, s], W if i % 2 else W2), bend("over", -t/2, "intersect"), bend("under", t/2, "sub")]; clip = [{**bend("proud", -t/2, "intersect"), "color": TAN, "blend": 0}, {**bend("proud2", t/2+.010, "sub"), "color": TAN, "blend": 0}]
        kids.append(grp(f"Sheet{i}", [*sh, hem(0), *(lines(t, clip) if i == 3 else [])], at=[off[0], y, off[1]], rotate=[0, rot_, 0]))
    H = 4*t; fold = lambda n, x, w: grp(n, [cyl("roll", [-s/2+.01, H/2, 0], w/2, s-.03, W, axis="z", round=.15)])
    kids += [fold("Fold", 0, H*1.02), grp("Fold2", [cyl("roll", [0, t, -s/2+.01], t*1.02, s-.03, W2, axis="x", round=.15), cyl("roll2", [0, 3*t, -s/2+.01], t*1.02, s-.03, W, axis="x", round=.15)])]
    body = grp("Handkerchief", [grp("turned", kids, rotate=[0, -45, 0]), box("floor", [0, -5, 0], [20, 10, 20], W3, mode="sub")])
    about = "White cotton handkerchief folded in four, lying flat with its free corner to the viewer. Mass: four square sheets a little out of line, " + ("flat" if a else "each cut from a thin shell between two drums, so that it curls up and the layers part at the free corner") + ", joined by rolled folds along the two back edges. Seams: a hem line on every sheet and two bands of five tan lines that cross near the free corner."
    return out_("handkerchief", ["hanky", "hankie", "pocket square"], about, {"Cotton": {"material": "cotton", "hollow": True}}, {"Cotton": ([body], .95)}, ["home", "bedroom"], .1, "surface")

# ---------------------------------------------------------------- locket (centimetres)
HEART = [(0, 0), (.38, .34), (.80, .76), (1.18, 1.22), (1.50, 1.72), (1.72, 2.22), (1.80, 2.68), (1.74, 3.06), (1.55, 3.37), (1.25, 3.56), (.92, 3.60), (.58, 3.50), (.28, 3.28), (0, 2.96)]
def heart_(n, g, d, c, **k):
    """Heart plate of depth d: the half heart is convex, its mirror makes the whole."""
    q = np.array(HEART); e = [unit((q[(i+1) % len(q)][1]-q[i][1], q[i][0]-q[(i+1) % len(q)][0])) for i in range(len(q)-1)]; out = []
    for i in range(len(q)):
        m = unit(e[max(0, i-1)]+e[min(len(e)-1, i)]); out.append(q[i]+m*g/max(.6, m@e[min(len(e)-1, i)]))
    out[0] = V(0, -g*1.35) if g > 0 else V(0, -g*1.35); out[-1] = V(0, HEART[-1][1]+g*1.2); out += [out[-1]+V(-.5, -.57), V(-.5, out[0][1])]       # past the middle, so that a blended edge leaves no crease there
    return grp(n, [poly("half", [tuple(x) for x in out], -d/2, d/2, c, **M)], **k)
def locket(kind):
    a = kind == "a"; G, GD, GL, WD, WD2 = "#e0ae3c", "#9a6c17", "#edc45c", "#7a4a2c", "#5a341d"; RED = "#b01f33"
    plump = lambda n, g, d, c: grp(n, [grp("puff", [ball("middle", [0, 1.55, 0], [3.4+2*g, 4.3+2*g, d], c), ball("lobe", [.80, 2.25, 0], [2.3+2*g, 3.2+2*g, d*.98], c, rotate=[0, 0, -24], blend=.55, **M)]), {**heart_("inside", g, 3, c), "mode": "intersect", "blend": .08}])
    hrt = [heart_("rim", .12, .52, G), heart_("step", -.10, .66, GD), plump("Puffed", -.16, 1.36, GL), box("parting", [0, 1.8, 0], [9, 9, .02], GD, mode="seam", blend=.035)]
    if a: hrt.insert(1, heart_("bead", .02, .60, GL))
    hinge = grp("hinge", [cyl("barrel", [1.95, 2.45, 0], .15, 1.05, GL, round=.2), box("cuts", [1.95, 2.45, 0], [1, .03, 1], GD, mode="sub", repeat=lin(1, 2, 1, 0, .35, 0))]); clasp = box("clasp", [-1.93, 2.45, 0], [.26, .46, .30], GL, round=.4)
    ring_ = lambda n, r, w, c, at, rot=(0, 0, 0): grp(n, [spl("o", [(r*math.sin(q), r*math.cos(q), 0, w) for q in np.linspace(0, 2*math.pi, 11)], c)], at=at, rotate=list(rot))
    bail = [ring_("jump_ring", .30, .10, G, [0, 3.38, 0]), grp("bail", [lathe("drop", [0, 4.30, 0], [[.13, -.68], [.23, -.35], [.36, .15], [.38, .42], [.24, .62], [.05, .68]], GL), box("flutes", [0, 4.30, 0], [.05, 1.0, .05], GD, mode="sub", repeat=rad(10, .37)), cyl("eye", [0, 4.62, 0], .16, 2, GD, axis="x", mode="sub")])]
    oval = lambda n, rot: spl(n, [((.20*math.sin(q)) if rot == 0 else 0, .34*math.cos(q), 0 if rot == 0 else .20*math.sin(q), .085) for q in np.linspace(0, 2*math.pi, 9)], G if rot == 0 else GL)
    def chain(n, p, q):
        p, q = V(p), V(q); l = np.linalg.norm(q-p); m = max(1, round(l/1.0)); y = unit(q-p); z = V(0, 0, 1) if abs(y[2]) < .9 else V(1, 0, 0); z = unit(z-y*(z@y))
        return put(n, basis(y, z), (p+q)/2, [grp("links", [oval("flat", 0), grp("next", [oval("edge", 1)], at=[0, l/m/2, 0])], repeat=lin(1, m, 1, 0, l/m, 0))])
    if a:       # a turned stand with a cross bar; the chain lies in a groove on the bar and hangs down in a V
        zf = .74; hy = 3.0; P0 = (.18, hy+4.75, zf); P1 = (2.75, 12.55, zf); BY = 12.75
        ch = [grp("Chain", [chain("side", (.17, hy+4.62, zf), (2.72, 12.35, zf))], **M), grp("Turn", [chain("over", (2.80, 12.60, .70), (2.80, 13.30, .05))], **M), chain("top_run", (-2.6, 13.30, 0), (2.6, 13.30, 0))]
        wood = [lathe("base", [0, .55, 0], [[2.9, -.55], [3.0, -.40], [3.0, -.05], [2.7, .12], [2.55, .16], [1.2, .32], [.75, .55]], WD), box("base_line", [0, .30, 0], [9, .03, 9], WD2, mode="seam", blend=.05), lathe("post", [0, 6.8, 0], [[.52, -6.2], [.62, -5.7], [.40, -5.2], [.34, 0], [.40, 4.6], [.58, 5.1], [.46, 5.5]], WD), cyl("bar", [0, BY, 0], .46, 7.4, WD, axis="x", round=.2), grp("end", [lathe("knob", [0, 0, 0], [[.46, -.25], [.66, .0], [.60, .30], [.0, .55]], WD, rotate=[0, 0, -90])], at=[3.75, BY, 0], **M), *[cyl(f"ring{y}", [0, y, 0], .56, .16, WD2, round=.4) for y in (1.55, 11.7)]]
        gold = [*ch, grp("Locket", [*hrt, hinge, clasp, *bail], at=[0, hy, zf])]; what = "hanging from a turned wooden stand with a cross bar"; cut = []
    else:       # a leaning neck-shaped board; the chain lies on it, the locket rests against it
        tl = 14; F = lambda x, y, z: (x, y, z); hy = 2.2; zf = 1.05
        brd = grp("Board", [poly("lower", [(-3.6, 0), (3.6, 0), (4.1, 3.6), (3.9, 6.2), (2.9, 7.7), (1.5, 8.6), (-1.5, 8.6), (-2.9, 7.7), (-3.9, 6.2), (-4.1, 3.6)], -.4, .4, WD), S("cylinder", "neck", [0, 9.9, 0], [3.0, .8, 5.6], WD, axis="z", blend=.9), box("edge_line", [0, 5, .4], [9, 20, .02], WD2, mode="seam", blend=.03)])
        ch = [grp("Chain", [chain("side", (.17, hy+4.62, .62), (1.42, 11.2, .62)), chain("over", (1.55, 11.3, .50), (1.55, 11.9, -.45))], **M), chain("back_run", (-1.2, 12.05, -.45), (1.2, 12.05, -.45))]
        lean = lambda n, k: grp(n, k, at=[0, .35, .8], rotate=[-tl, 0, 0]); wood = [lean("Leaning", [brd]), grp("Foot", [box("sole", [0, .30, .0], [7.6, .60, 4.6], WD, round=.15), box("lip", [0, .75, 1.75], [6.6, .5, .5], WD, round=.2)]), grp("Strut", [rod("strut", (0, .4, -1.9), (0, 6.6, -1.05), .42, WD2, round=.2)])]
        gem = grp("Stone", [lathe("collet", [0, 0, 0], [[.52, -.2], [.50, .10], [.40, .16]], GL, rotate=[90, 0, 0])], at=[0, 2.05, .66]); gold = [lean("On_board", [*ch, grp("Locket", [*hrt, hinge, clasp, *bail, gem], at=[0, hy, zf])])]; what = "resting on a leaning, neck-shaped wooden board, a red stone in its middle"; cut = [lean("Red", [ball("stone", [0, hy+2.05, zf+.76], [.78, .78, .42], RED)])]
    about = "Gold heart locket on a chain, " + what + ". Drawn in centimetres. Mass: half a heart, a convex plate, mirrored; a rim, a step and a puffed heart front and back. Cut: the parting line where it opens, hinge joints, flutes of the bail. Repeats: a pair of links, one flat and one on edge, stacked along each straight run of chain. Added: hinge, clasp, jump ring, bail."
    return out_("locket", ["heart locket", "necklace", "pendant"], about, {"Gold": {"material": "gold", "hollow": True}, "Wood": "wood", **({} if a else {"Glass": "glass"})}, {"Gold": (gold, .28, 1), "Wood": (wood, .5), **({} if a else {"Glass": (cut, .1)})}, ["home", "bedroom"], .01, "surface")

# ---------------------------------------------------------------- veil (decimetres), standing on its hem as if worn
def veil(kind):
    a = kind == "a"; W, W2, LC, LC2 = "#f4f3f1", "#dcdad8", "#fbfaf6", "#e8e4da"; PK, YC, GR = "#f3d9dc", "#e3b84e", "#8aa673"; top = 7.62
    prof = [(0.05, 2.62), (1.2, 2.34), (2.6, 1.98), (4.0, 1.62), (5.2, 1.34), (6.0, 1.17), (6.6, 1.08), (7.05, .92), (7.35, .66), (7.53, .36)]; R_ = lambda y: float(np.interp(y, [p[0] for p in prof], [p[1] for p in prof])); t = .085
    L0 = lambda n, g, c: lathe(n, [0, 0, 0], [[r+g, y] for y, r in ([(-.3, 2.68)]+prof[:-1] if g < 0 else [(-.05, 2.64)]+prof)]+[[0, top+g]], c); fold = []; g = np.random.default_rng(4)
    for i, az in enumerate(np.arange(40, 181, 14)):       # soft folds that start at the crown and grow towards the hem
        z = math.radians(az+g.uniform(-3, 3)); u = lambda y, k, r: (*(R_(y)+k-r)*V(math.sin(z), 0, math.cos(z))[[0]], y, (R_(y)+k-r)*math.cos(z), r); q = g.uniform(.8, 1.2); fold.append(spl(f"fold{i}", [u(6.9, -.05, .08), u(5.4, .06*q, .12), u(3.4, .15*q, .18), u(1.4, .23*q, .24), u(-.2, .29*q, .28)], W, .12, **M))
    tent = [L0("tent", 0, W), *fold]; face = lambda g_, c: grp("opening", [S("cylinder", "arch", [0, 6.05, 3], [2*(.86+g_), 6, 2*(1.22+g_)], c, axis="z"), poly("gap", [(-1.35-g_, -1), (1.35+g_, -1), (1.02+g_, 3.5), (.86+g_, 6.1), (-.86-g_, 6.1), (-1.02-g_, 3.5)], 0, 6, c)], mode="sub", blend=.02)
    inside = {**L0("inside", -t, W2), "mode": "sub"}; floor = box("floor", [0, -5, 0], [20, 10, 20], W2, mode="sub")
    C = Cloth(tent); lace = []
    def motif(n, o, e, s_, tw=0, c=LC, c2=LC2):
        """A lace flower: five petals round a button, on a scalloped disc."""
        return grp(n, [cyl("ground", [0, 0, -.02], .30, .05, c2, axis="z", round=.3), grp("petals", [ball("petal", [0, 0, 0], [.22, .28, .10], c, repeat=rad(5, .19, "z"))]), ball("eye", [0, 0, .03], [.15, .15, .10], c)], at=o, rotate=e, size=s_)
    ex = lambda y: float(np.interp(y, [0, 3.5, 6.1], [1.35, 1.02, .86]))
    ez = lambda v, y, lift: C.frame(C.az((0, 0)), (v, y), lift)
    for i, y in enumerate(np.linspace(.42, 6.0, 11) if a else []): az = math.degrees(math.asin(min(.99, (ex(y)+.10)/(R_(y)+.03)))); o, e = ez(az, y, .035); lace.append(grp(f"edge{i}", [motif("m", o, e, 1.0 if i % 2 else 1.22)], **M))
    for i, az in enumerate(np.linspace(46, 176, 11)): o, e = ez(az, .27, .035); lace.append(grp(f"hem{i}", [motif("m", o, e, (1.12 if i % 2 else .92) if a else .8)], **M))
    # a flat border under the flowers, along both edges of the opening and the hem
    border = grp("Border", [grp("where", [box("hem", [0, .22, 0], [9, .44, 9], LC), *( [grp("edge", [poly("e", [(1.30, -1), (1.72, -1), (1.36, 3.5), (1.10, 6.1), (.80, 6.1), (.95, 3.5)], 0, 5, LC)], **M)] if a else [])]), {**grp("skin", bigger(tent, .03, LC)), "mode": "intersect"}, face(-.01, LC2), {**L0("inside", -t-.02, W2), "mode": "sub"}, floor])
    fl = []; o_ = lambda x, y, z: V(x, y, z)
    def bloom(n, p, nrm, s_, c, c2=YC): return put(n, basis((0, 1, 0) if abs(unit(nrm)[1]) < .9 else (0, 0, -1), nrm), p, [ball("petal", [0, 0, 0], [.30, .34, .13], c, repeat=rad(5, .20, "z")), ball("petal2", [0, 0, .06], [.18, .22, .11], W, repeat=rad(5, .10, "z")), ball("eye", [0, 0, .11], [.15, .15, .12], c2)], size=s_)
    leaf_ = lambda n, p, nrm, tw, s_=1: put(n, basis((math.sin(tw), math.cos(tw), .01), nrm), p, [ball("leaf", [0, .19, 0], [.19, .44, .12], GR)], size=s_)
    if a:       # a crescent of flowers over the brow, on the edge of the veil
        F = SDF(tent)
        for i, q in enumerate((0, 20, 39, 57, 74)):
            q = math.radians(q); p = V(.93*math.sin(q), 6.05+1.32*math.cos(q), .5); z = R_(p[1]); p = V(p[0], p[1], math.sqrt(max(.03, z*z-p[0]**2))); p = snap(F, [p], .06)[0]; n = unit(V(p[0]*.8, (p[1]-6.1)*.55, p[2]+.35)); s_ = (1.25, 1.1, 1.0, .88, .75)[i]
            k = [bloom("bloom", p, n, s_, W if i % 2 == 0 else PK), leaf_("leaf", p-n*.02, n, q+1.2, s_), leaf_("leaf2", p-n*.02, n, q-1.2, s_)]; fl.append(grp(f"flower{i}", k, **(M if i else {})))
    else:       # a wreath all round the crown, a short second layer over the long one
        for i in range(8): q = math.pi*(i+.5)/8; y = 6.98+.10*math.cos(q); r = R_(y)+.09; p = V(r*math.sin(q), y, r*math.cos(q)); n = unit(V(p[0], .45, p[2])); fl.append(grp(f"flower{i}", [bloom("bloom", p, n, 1.0 if i % 2 else 1.18, PK if i % 2 else W), leaf_("leaf", p-n*.02, n, 1.35), leaf_("leaf2", p-n*.02, n, -1.35)], **M))
    layers = [grp("Veil", [*tent, inside, face(0, W2), floor])]
    if not a:
        sh = [{**L0("short", .16, W)}, *bigger(fold, .16, W)]; layers.append(grp("Upper_layer", [*sh, {**grp("under", bigger(tent, .04, W2)), "mode": "sub"}, inside, face(.05, W2), box("end", [0, 3.4-5, 0], [20, 10, 20], W2, mode="sub")]))
    mats = {"Silk": {"material": "silk", "hollow": True}, "Silk_lace": {"material": "silk", "hollow": True}, "Flower": "flower"}
    about = "Wedding veil standing on its hem, softly filled out as if worn, open in front. Mass: a turned bell from crown to hem with soft folds that grow downwards, one side mirrored. Cut: hollow, an arched opening for the face that widens to the hem. Laid on: a lace border, the veil's own surface a step proud, with lace flowers along " + ("the opening and the hem, and a crescent of small flowers over the brow." if a else "the hem; a second, shorter layer; a wreath of small flowers round the crown.")
    out = out_("veil", ["bridal veil", "wedding veil"], about, mats, {"Silk": (layers, .6), "Silk_lace": ([border, *lace], .8), "Flower": (fl, .7)}, ["home", "bedroom"], .1, "ground", 0, {"Silk": .45})
    out[1]["sockets"] = {"worn": {"fits": "head", "at": [0, .64, 0], "size": .20}}; return out

TYPES = {"willow_tree": ("nature", willow_light), "maple_tree": ("nature", maple_light), **{f.__name__: ("clothing", f) for f in (jumpsuit, tights, stockings, handkerchief, locket, veil)}}
if __name__ == "__main__":
    a = sys.argv[1:]; ks = [x for x in a if x in ("a", "b")] or ["a", "b"]
    for t in [x for x in a if x not in ("a", "b")] or TYPES:
        for k in ks[:1] if TYPES[t][0] == "nature" else ks:
            about, tg, layers = TYPES[t][1](k); d = ROOT/"everyday/props"/TYPES[t][0]/t/"candidates"; d.mkdir(exist_ok=True); c = "c04" if TYPES[t][0] == "nature" else {"a": "c02", "b": "c03"}[k]
            json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{c}.json", "w"), indent=1, default=float); print(t, c)
