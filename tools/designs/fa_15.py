"""Fantasy batch FA15: tall storage furniture. python tools/designs/fa_15.py [type ...] writes the next free candidate."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from fantasy_kit import *

def wood(s): return L("Wood", s, .75)
def iron(s): return L("Iron", s, .5, .8)
def brass(s): return L("Brass", s, .4, .9)
def leather(s): return L("Leather", s, .7)
def paper(s): return L("Paper", s, .9)
def glass(s): return L("Glass", s, .15)
def pots(s): return L("Terracotta", s, .55)

# ---- carpentry ----
def field(n, x, y, zb, w, h, d=.014, c=OAK_L):
    """Bevelled raised field on a face looking +z, its back at zb."""
    return box(n, [x, y, zb+d/2], [w, d, h], c, rotate=[90, 0, 0], cone=.07)
def recess(n, x, y, z, w, h, d=.016, c=OAK_D):
    return box(n, [x, y, z], [w, h, 2*d], c, mode="sub", blend=.01, chamfer=True)
def panel(n, x, y, z, w, h, c=OAK_L):
    """Inset panel with a bevelled field in the face at z: add after the board it is cut in."""
    return [recess(n+"_cut", x, y, z, w, h), field(n+"_field", x, y, z-.02, w-.055, h-.055, .018, c)]
def side_panels(n, hw, zc, spans, depth):
    """Panels in both end faces x = +-hw; spans = [(y, height)], depth = panel width along z."""
    k = []
    for i, (y, h) in enumerate(spans):
        k += [box(f"cut{i}", [hw, y, zc], [.032, h, depth], OAK_D, mode="sub", blend=.01, chamfer=True, mirror="x"),
              box(f"field{i}", [hw-.011, y, zc], [h-.055, .018, depth-.055], OAK_L, rotate=[0, 0, -90], cone=.07)]
        k[-1] = grp(f"field{i}m", [k[-1]], mirror="x")
    return k
def cornice(n, w, d, y, zc=0, o=.07):
    """Moulded cornice sitting on height y: bead, chamfered cove, top board; .14 high."""
    f = zc+d/2
    cove = grp("cove", [box("block", [0, y+.062, zc+o*.3], [w+1.5*o, .07, d+.6*o], OAK),
                        box("front", [0, y+.027, f+.75*o], [w+1, .072, .072], OAK_D, mode="sub", rotate=[45, 0, 0]),
                        box("end", [w/2+.75*o, y+.027, zc], [.072, .072, d+1], OAK_D, mode="sub", rotate=[0, 0, 45], mirror="x")])
    return grp(n, [box("bead", [0, y+.015, zc+.01], [w+.04, .03, d+.02], OAK_L, round=.3), cove,
                   box("top", [0, y+.118, zc+o/2], [w+2*o, .044, d+o], OAK_L, round=.1),
                   box("chip", [w/2+o, y+.14, f+o], [.05, .03, .06], OAK_D, mode="sub", rotate=[20, 35, 30])])
def feet(n, w, d, h=.13, zc=0):
    """Base moulding and bracket feet: a slab with arches cut through front-back and end-end."""
    return grp(n, [box("slab", [0, h/2, zc], [w+.07, h, d+.05], OAK),
                   box("arch_front", [0, 0, zc], [w-.3, h*1.15, d+1], OAK_D, mode="sub", round=.45),
                   box("arch_side", [0, 0, zc], [w+1, h*1.15, d-.22], OAK_D, mode="sub", round=.45),
                   box("lip", [0, h+.012, zc], [w+.09, .03, d+.07], OAK_L, round=.3),
                   box("chip", [-w/2-.05, h*.1, zc+d/2+.04], [.06, .04, .06], OAK_D, mode="sub", rotate=[25, 40, 10])])
def boards(n, w, y, h, z, m=7):
    """Board joints in a back face at z (seam)."""
    return grp(n, [box("j", [0, y, z], [.012, h, .03], OAK_D)], repeat=lin(nx=m, sx=w/(m+1)), mode="seam", blend=.008)
def knob(n, x, y, z, r=.028):
    return grp(n, [cyl("rose", [0, 0, .004], r, .008, IRON, axis="z"), ball("knob", [0, 0, r*1.1], r*1.4, IRON_L), cyl("neck", [0, 0, r*.5], r*.35, r, IRON, axis="z")], at=[x, y, z])
def ring_pull(n, at, r=.028):
    return grp(n, [ball("boss", [0, r*.8, .008], r*.8, BRASS), grp("ring", [cyl("o", [0, 0, .008], r, .012, BRASS, axis="z"), cyl("i", [0, 0, .008], r*.65, .05, BRASS, axis="z", mode="sub")])], at=at)

# ---- books ----
RED, GREEN, TAN, NAVY, BROWN, DARK = "#7a2e27", "#46583f", "#92714a", "#384560", "#6d3f2a", "#4e2c1e"
# (thickness, height, depth, tone)
SETS = [[(.055, .27, .2, RED), (.045, .25, .19, TAN), (.065, .29, .21, BROWN), (.04, .24, .18, NAVY), (.05, .265, .2, DARK)],
        [(.06, .24, .19, GREEN), (.05, .285, .21, DARK), (.045, .26, .2, RED), (.07, .25, .18, TAN)],
        [(.045, .28, .2, NAVY), (.045, .28, .2, NAVY), (.06, .235, .19, BROWN), (.038, .22, .17, RED), (.055, .27, .2, GREEN), (.042, .25, .19, TAN)]]
def run(n, k, x, y, z, flip=False):
    """Upright books from x rightwards, fronts at z. Returns (group, width)."""
    s = SETS[k][::-1] if flip else SETS[k]; cx, out = 0, []
    for i, (t, h, d, c) in enumerate(s):
        out.append(box(f"b{i}", [cx+t/2, h/2, -d/2-(i % 3)*.008], [t, h, d], c, round=.16)); cx += t+.003
    out.append(box("bands", [cx/2, .115, 0], [cx+.05, .12, .05], BRASS, mode="seam", blend=.006))
    return grp(n, out, at=[x, y, z]), cx
def leaners(n, x, y, z, a=17, side=1):
    """Two books leaning on whatever ends at x (side 1: it is left of them; -1: right)."""
    ta, sa, ca = math.tan(math.radians(a)), math.sin(math.radians(a)), math.cos(math.radians(a))
    out, cx = [], None
    for i, (t, h, d, c) in enumerate([(.05, .27, .2, BROWN), (.045, .25, .19, GREEN)]):
        cx = .24*ta+t/2*ca-h/2*sa if cx is None else cx+(t+.05)/2/ca+.002
        out.append(box(f"l{i}", [side*cx, h/2*ca+t/2*sa, -d/2], [t, h, d], c, round=.16, rotate=[0, 0, side*a]))
    return grp(n, out, at=[x, y, z])
def stack(n, x, y, z, k=0):
    """Books lying flat, page edges showing: returns (leather, paper) groups."""
    s = [[(.24, .05, .19, BROWN, 6), (.22, .045, .18, RED, -5), (.19, .04, .16, GREEN, 9)], [(.23, .055, .18, DARK, -7), (.2, .045, .17, TAN, 8)]][k]
    l, p, cy = [], [], 0
    for i, (w, h, d, c, a) in enumerate(s):
        o = [box("cover", [0, 0, 0], [w, h, d], c, round=.12), box("slot_f", [.012, 0, d/2], [w, h-.018, .03], PARCH, mode="sub"), box("slot_e", [w/2, 0, .008], [.03, h-.018, d], PARCH, mode="sub")]
        l.append(grp(f"f{i}", o, at=[0, cy+h/2, -d/2], rotate=[0, a, 0]))
        p.append(box(f"pages{i}", [.004, cy+h/2, -d/2], [w-.02, h-.018, d-.018], PARCH, rotate=[0, a, 0])); cy += h
    return grp(n, l, at=[x, y, z]), grp(n+"_p", p, at=[x, y, z])

# ---- vessels ----
def jar(form, n, at, c, lid=OAK_D):
    """Three turned forms: 0 squat pot, 1 tall jar, 2 bellied crock."""
    p = [[[0, 0], [.05, .004], [.062, .04], [.058, .08], [.035, .095], [.042, .11], [0, .113]],
         [[0, 0], [.045, .004], [.048, .08], [.046, .13], [.028, .15], [.033, .17], [0, .173]],
         [[0, 0], [.04, .004], [.066, .05], [.07, .09], [.045, .135], [.05, .15], [0, .153]]][form]
    h = p[-2][1]
    return grp(n, [lathe("body", [0, h/2, 0], [[r, y-h/2] for r, y in p], c), cyl("lid", [0, h+.008, 0], p[-2][0]*.72, .022, lid, round=.2)], at=at)
def bottle(form, n, at, c, hi):
    """Potion bottle: liquid belly below, paler glass neck above, cork. Returns (glass group, cork)."""
    r, neck = [(.058, .19), (.048, .215), (.065, .17)][form]
    belly = [[[0, 0], [.6*r, .004], [r, .05], [.9*r, .085], [.55*r, .11], [0, .112]], [[0, 0], [.8*r, .004], [r, .03], [.75*r, .09], [.4*r, .13], [0, .132]],
             [[0, 0], [.75*r, .004], [r, .03], [.92*r, .06], [.5*r, .085], [0, .087]]][form]
    top = belly[-1][1]-.012
    g = grp(n, [lathe("liquid", [0, .07, 0], [[a, y-.07] for a, y in belly], c), lathe("neck", [0, (top+neck)/2, 0], [[.45*r, (top-neck)/2], [.24*r, -(neck-top)/6], [.24*r, (neck-top)/2-.014], [.34*r, (neck-top)/2]], hi)], at=at)
    return g, cyl(n+"_cork", [at[0], at[1]+neck+.012, at[2]], .015, .03, PLANK, round=.2)

# ================= types =================
def bookshelf_iron():
    W, D, H = 1.42, .42, 1.9
    xp, zp = W/2, D/2
    ys = [.17, .58, .99, 1.40, 1.81]
    w, m, lt, pg = [], [], [], []
    for i, y in enumerate(ys):
        w.append(box(f"shelf{i}", [0, y, 0], [W-.02, .05, D-.03], OAK if i % 2 else OAK_L, round=.08))
    w += [grp("ends", [box("end", [xp-.012, .99, 0], [.026, 1.66, D-.1], OAK_D), grp("j", [box("j", [xp, .99, 0], [.05, 1.7, .012], JOINT)], repeat=lin(nz=2, sz=.11), mode="seam", blend=.008)], mirror="x"),
          grp("back", [box("panel", [0, .99, -zp+.03], [W-.04, 1.66, .026], OAK_D), boards("joints", W, .99, 1.7, -zp+.015, 8), boards("joints_in", W, .99, 1.7, -zp+.045, 8)])]
    posts = grp("posts", [box("post", [xp, .99, zp], [.075, 1.9, .06], IRON, round=.1), box("cap", [xp, 1.95, zp], [.095, .03, .08], IRON_L, round=.2),
                          cyl("foot", [xp, .025, zp], .045, .05, IRON_L, round=.25), cyl("ankle", [xp, .06, zp], .026, .05, IRON),
                          grp("rivets", [ball("r", [0, 0, zp+.03], [.032, .032, .022], IRON_L)], at=[xp, .99, 0], repeat=lin(ny=5, sy=.41))], mirror="x")
    back_posts = grp("back_posts", [box("post", [xp, .99, zp], [.075, 1.9, .06], IRON, round=.1), box("cap", [xp, 1.95, zp], [.095, .03, .08], IRON_L, round=.2),
                                    cyl("foot", [xp, .025, zp], .045, .05, IRON_L, round=.25), cyl("ankle", [xp, .06, zp], .026, .05, IRON)], at=[0, 0, -2*zp], mirror="x")
    rails = grp("rails", [grp("side", [box("strap", [0, 0, 0], [.03, .06, D], IRON), ball("r", [.015, 0, .1], .03, IRON_L), ball("r2", [.015, 0, -.1], .03, IRON_L)], at=[xp+.02, .99, 0], repeat=lin(ny=5, sy=.41))], mirror="x")
    m += [posts, back_posts, rails]
    front = D/2-.06
    # (left run, its flip, stack variant, leaning side, right run)
    plan = [(1, False, 1, 1, 2), (2, True, 0, -1, 0), (0, True, 1, -1, 1), (0, False, 0, 1, 2)]
    for i, (a, flip, sk, side, b) in enumerate(plan):
        y = ys[i]+.025; x0 = -W/2+.055+[0, .02, .005, .03][i]
        g, wa = run(f"runL{i}", a, x0, y, front, flip); lt.append(g)
        g2, wb = run(f"runR{i}", b, 0, y, front, not flip); xr = W/2-.055-wb-[.02, 0, .03, .01][i]; g2["at"][0] = xr; lt.append(g2)
        if side == 1:
            lt.append(leaners(f"lean{i}", x0+wa, y, front, 16+i, 1)); sx = x0+wa+.34
        else:
            lt.append(leaners(f"lean{i}", xr, y, front, 18-i, -1)); sx = x0+wa+.17
        s, p = stack(f"stack{i}", sx, y, front-.01, sk); lt.append(s); pg.append(p)
    return "Iron-bound bookshelf: four square iron posts with caps, feet and rivets, strapped ends, five plank shelves, board back; runs of varied spines, two leaning and a flat stack on each shelf, arranged differently each time.", [
        wood(w), iron(m), leather(lt), paper(pg)]

def bookcase_carved():
    W, D, H = 1.66, .42, 2.05          # H: under the cornice
    front = D/2
    body = [box("block", [0, (H+.1)/2+.0, -.01], [W, H-.1, D-.02], OAK),
            box("bay", [.375, 1.215, .05], [.65, 1.47, D], OAK_D, mode="sub", mirror="x"),
            *side_panels("ends", W/2, -.02, [(1.22, 1.4), (.3, .28)], D-.14),
            boards("back_joints", W, 1.07, 1.8, -D/2, 8), boards("inner_joints", W, 1.22, 1.45, -.16, 9)]
    shelves = [box(f"shelf{i}", [.375, y, -.005], [.66, .036, D-.09], OAK_L, round=.12, mirror="x") for i, y in enumerate((.86, 1.22, 1.58))]
    waist = [box("waist", [0, .46, .02], [W+.07, .05, D+.06], OAK_L, round=.25), box("waist_bead", [0, .425, .015], [W+.04, .024, D+.03], OAK_D)]
    base = [box("plinth", [0, .055, .02], [W+.11, .11, D+.08], OAK_D), box("plinth_lip", [0, .12, .015], [W+.07, .03, D+.05], OAK_L, round=.3),
            box("chip", [W/2+.06, .11, front+.06], [.06, .05, .06], OAK_D, mode="sub", rotate=[25, 40, 15])]
    drawers = grp("drawer", [box("front", [0, 0, 0], [.66, .25, .04], OAK, round=.06), recess("cut", 0, 0, .02, .56, .17), field("field", 0, 0, .0, .50, .115, .024)], at=[.375, .275, front], mirror="x")
    pil = grp("pilasters", [box("shaft", [W/2-.055, 1.215, front], [.1, 1.47, .045], OAK, round=.05),
                            box("groove", [W/2-.055, 1.2, front+.024], [.042, 1.15, .03], OAK_D, mode="sub", round=.9),
                            grp("drops", [almond("leaf", [0, 0, 0], .019, .055, .02, OAK_L), ball("bud", [0, -.075, 0], .026, OAK_L)], at=[W/2-.055, 1.22, front+.012], repeat=lin(ny=6, sy=.17)),
                            box("base", [W/2-.055, .52, front+.006], [.125, .07, .07], OAK_L, round=.15), box("capital", [W/2-.055, 1.91, front+.006], [.125, .055, .07], OAK_L, round=.15),
                            box("ped", [W/2-.055, .285, front+.008], [.11, .28, .05], OAK, round=.08), almond("ped_leaf", [W/2-.055, .285, front+.034], .026, .09, .016, OAK_L)], mirror="x")
    mid = grp("mid_post", [box("post", [0, 1.215, front-.01], [.09, 1.47, .045], OAK, round=.05), box("bead", [0, 1.215, front+.015], [.022, 1.4, .02], OAK_L, round=.5)])
    frieze = [box("frieze", [0, 2.015, .012], [W+.02, .15, D+.01], OAK),
              recess("frieze_cut", 0, 2.015, front+.017, W-.22, .10, .014),
              grp("rosettes", [grp("ring", [cyl("o", [0, 0, 0], .04, .016, OAK_L, axis="z"), cyl("i", [0, 0, 0], .024, .05, OAK_L, axis="z", mode="sub")]), ball("eye", [0, 0, 0], [.026, .026, .022], OAK_L),
                               almond("leaf", [.078, 0, 0], .034, .017, .014, OAK_L)], at=[-.0375, 2.015, front+.008], repeat=lin(nx=9, sx=.15)),
              grp("corner", [box("block", [0, 0, 0], [.11, .13, .03], OAK_L, round=.1), ball("boss", [0, 0, .018], [.055, .055, .025], OAK)], at=[W/2-.05, 2.015, front+.018], mirror="x")]
    lt, pg = [], []
    y1, y2, y3, y4 = .495, .878, 1.238, 1.598; fz = .14
    for n, k, x, y, flip in (("a", 0, -.69, y1, False), ("b", 2, .08, y1, True), ("c", 1, -.45, y2, False), ("d", 0, .40, y3, True), ("e", 2, -.69, y3, False), ("f", 1, .08, y4, True)):
        g, wd = run("run_"+n, k, x, y, fz, flip); lt.append(g)
        if n in "af": lt.append(leaners("lean_"+n, x+wd, y, fz, 18, 1))
    for n, x, y, k in (("p", .5, y2, 0), ("q", -.36, y4, 1), ("r", .5, y1, 1)):
        s, p = stack("stack_"+n, x, y, fz-.01, k); lt.append(s); pg.append(p)
    cups = grp("cups", [lathe("cup", [0, .07, 0], [[.035, -.07], [.012, -.05], [.009, -.005], [.03, .015], [.038, .07]], BRASS)], at=[.52, y4, .06], repeat=lin(nx=3, sx=.095))
    body += shelves + [drawers, pil, mid] + waist + frieze
    return "Carved bookcase: two open bays with four shelves each behind fluted and leaf-carved pilasters, carved rosette frieze and moulded cornice, two bevelled drawers over a plinth, panelled ends, board back; a few books and three brass cups.", [
        wood(body+base+[cornice("cornice", W+.02, D+.02, 2.085, .01)]),
        brass([cups, grp("pulls", [ring_pull("pull", [0, 0, 0], .034)], at=[.375, .265, front+.022], mirror="x")]), leather(lt), paper(pg)]

def cabinet_apothecary():
    W, D, Du = 1.62, .52, .34
    front = D/2; zu = -D/2+Du/2; fu = -D/2+Du
    lower = [box("block", [0, .52, 0], [W, .80, D], OAK),
             box("hole_mid", [.21, .39, front], [.39, .18, .34], "#2a1d14", mode="sub"),
             *side_panels("ends", W/2, 0, [(.52, .66)], D-.12), boards("back", W, .52, .9, -D/2, 8),
             box("counter", [0, .945, .015], [W+.1, .055, D+.07], OAK_L, round=.2), box("counter_bead", [0, .905, .01], [W+.05, .026, D+.035], OAK_D),
             box("chip", [-W/2-.05, .97, front+.05], [.06, .04, .06], OAK_D, mode="sub", rotate=[30, 40, 10])]
    def drawer(n, at, w, h, **k):
        return grp(n, [box("front", [0, 0, .0], [w, h, .036], OAK, round=.08), field("field", 0, 0, .012, w-.06, h-.05, .016)], at=at, **k)
    def fit(n, at, **k):
        holder = grp("holder", [box("plate", [0, 0, 0], [.11, .048, .008], BRASS, round=.1), box("card", [0, 0, .006], [.082, .028, .008], BRASS, mode="sub")], at=[0, .022, .03])
        return grp(n, [holder, ring_pull("pull", [0, -.028, .028], .024)], at=at, **k)
    Z = front+.012
    top_x, top_w = .39, .37
    wd = [grp("top_row", [drawer("d", [0, 0, 0], top_w, .13)], at=[0, .80, Z], repeat=lin(nx=4, sx=top_x)),
          grp("col_left", [drawer("d", [0, 0, 0], .39, .18)], at=[-.21, .39, Z], repeat=lin(ny=3, sy=.19)),
          drawer("d_high", [.21, .58, Z], .39, .18), drawer("d_low", [.21, .20, Z], .39, .18),
          # one drawer pulled out, with its tray
          grp("tray", [box("sides", [0, -.008, -.10], [.35, .145, .22], OAK_L), box("inside", [0, .04, -.10], [.31, .15, .18], OAK_D, mode="sub")], at=[.21, .39, Z+.12]),
          drawer("open", [.21, .39, Z+.13], .39, .18)]
    door = grp("doors", [box("leaf", [0, 0, 0], [.36, .56, .036], OAK, round=.04), *panel("p", 0, 0, .018, .25, .45),
                         box("hinge", [.185, .17, .012], [.022, .07, .03], OAK_D)], at=[.605, .39, Z], mirror="x")
    pulls = [grp("top_fit", [fit("f", [0, 0, 0])], at=[0, .80, Z], repeat=lin(nx=4, sx=top_x)),
             grp("left_fit", [fit("f", [0, 0, 0])], at=[-.21, .39, Z], repeat=lin(ny=3, sy=.19)),
             fit("fit_high", [.21, .58, Z]), fit("fit_low", [.21, .20, Z]), fit("fit_open", [.21, .39, Z+.13])]
    # upper: three arched bays
    y0, y1 = .97, 2.02
    def bay(n, x, w, spring, rise):
        R = (w*w/4+rise*rise)/(2*rise)
        return grp(n, [box("opening", [0, (y0+spring)/2, 0], [w, spring-y0, Du], OAK_D),
                       grp("arch", [cyl("disc", [0, spring+rise-R, 0], R, Du, OAK_D, axis="z"), box("clip", [0, spring+rise/2, 0], [w, rise, Du+.1], OAK_D, mode="intersect")])],
                   at=[x, 0, zu+.04], mode="sub")
    upper = [box("block", [0, (y0+y1)/2, zu], [W-.06, y1-y0, Du], OAK), bay("bay_mid", 0, .60, 1.82, .13), grp("bay_sides", [bay("bay_side", .545, .39, 1.81, .12)], mirror="x", mode="sub"),
             box("bay_shelf_mid", [0, 1.30, zu+.02], [.62, .03, Du-.04], OAK_L), box("bay_shelf_mid2", [0, 1.585, zu+.02], [.62, .03, Du-.04], OAK_L),
             box("bay_shelf_a", [.545, 1.36, zu+.02], [.41, .03, Du-.04], OAK_L, mirror="x"), box("bay_shelf_b", [.545, 1.61, zu+.02], [.41, .03, Du-.04], OAK_L, mirror="x"),
             *side_panels("uends", (W-.06)/2, zu, [(1.49, .86)], Du-.1), boards("uback", W, 1.49, 1.04, -D/2, 8), boards("uback_in", W, 1.45, .9, zu-Du/2+.04, 10),
             grp("frieze_bosses", [ball("boss", [0, 0, 0], [.05, .05, .03], OAK_L), almond("leaf", [.06, -.005, -.004], .035, .013, .014, OAK_L), almond("leaf2", [-.06, -.005, -.004], .035, .013, .014, OAK_L)], at=[.325, 1.955, fu+.004], mirror="x")]
    c1, c2, c3 = "#b9ab8b", "#7f8a72", "#8b6b4d"
    pt = []
    z = zu+.07
    for i, (f, x, y, c, nx, sx) in enumerate([(2, -.63, y0, c1, 2, .13), (1, -.50, 1.375, c3, 2, .11), (0, -.56, 1.625, c2, 3, .12), (0, -.14, y0, c2, 2, .15), (1, .19, y0, c1, 1, 0),
                                               (0, 0, 1.315, c1, 4, .135), (2, -.1, 1.60, c2, 2, .16), (1, .18, 1.60, c3, 1, 0), (1, .52, y0, c1, 2, .12), (2, .56, 1.375, c2, 2, .15), (0, .49, 1.625, c3, 2, .13)]):
        pt.append(grp(f"jars{i}", [jar(f, "jar", [0, 0, 0], c)], at=[x, y-.004, z+(i % 3)*.02], repeat=lin(nx=nx, sx=sx)))
    return "Apothecary cabinet: deep base with a row of four drawers over two columns of labelled ring-pull drawers (one pulled open) and two panelled side doors; above, three arched bays with shelves of lidded jars under a moulded cornice.", [
        wood(lower+wd+[door]+upper+[feet("feet", W, D, .12), cornice("cornice", W-.06, Du, y1, zu)]),
        brass(pulls), iron([grp("door_knobs", [knob("k", 0, 0, 0, .024)], at=[.47, .42, Z+.018], mirror="x")]), pots(pt)]

def cabinet_glazed():
    W, D, Du = 1.16, .52, .36
    front = D/2; zu = -D/2+Du/2+.02; fu = zu+Du/2
    lower = [box("block", [0, .50, 0], [W, .76, D], OAK), *side_panels("ends", W/2, 0, [(.50, .62)], D-.12), boards("back", W, .5, .86, -D/2, 6),
             box("counter", [0, .905, .012], [W+.1, .05, D+.07], OAK_L, round=.2), box("counter_bead", [0, .865, .008], [W+.05, .028, D+.035], OAK_D),
             box("chip", [W/2+.05, .93, front+.05], [.06, .04, .06], OAK_D, mode="sub", rotate=[30, 40, 10])]
    Z = front+.012
    drw = grp("drawers", [box("front", [0, 0, 0], [.50, .15, .036], OAK, round=.07), recess("cut", 0, 0, .018, .43, .095, .01), field("field", 0, 0, .006, .39, .062, .016)], at=[.265, .765, Z], mirror="x")
    door = grp("doors", [box("leaf", [0, 0, 0], [.505, .52, .036], OAK, round=.03), *panel("p", 0, 0, .018, .35, .37)], at=[.26, .405, Z], mirror="x")
    y0, y1 = .93, 2.02
    upper = [box("block", [0, (y0+y1)/2, zu], [W-.08, y1-y0, Du], OAK), box("hollow", [0, 1.45, zu+.06], [W-.2, .96, Du], OAK_D, mode="sub"),
             box("shelf1", [0, 1.27, zu+.0], [W-.18, .028, Du-.08], OAK_L), box("shelf2", [0, 1.60, zu+.0], [W-.18, .028, Du-.08], OAK_L),
             *side_panels("uends", (W-.08)/2, zu, [(1.47, .9)], Du-.1), boards("uback", W, 1.47, 1.08, zu-Du/2, 6)]
    dz = fu+.012
    ow, oh = .375, .83
    frame = grp("glazed_doors", [box("leaf", [0, 0, 0], [.515, .98, .04], OAK, round=.03),
                                 box("opening", [0, -.02, 0], [ow, oh, .2], OAK_D, mode="sub"),
                                 grp("head", [cyl("disc", [0, .34, 0], .16, .2, OAK_D, axis="z"), box("clip", [0, .43, 0], [.3, .09, .3], OAK_D, mode="intersect")], mode="sub")], at=[.262, 1.47, dz], mirror="x")
    bars = lambda n, a: grp(n, [grp("set", [box("bar", [0, 0, 0], [.014, 1.3, .012], IRON_L)], repeat=lin(nx=7, sx=.125))], rotate=[0, 0, a])
    lattice = grp("lattice", [bars("up", 32), bars("down", -32), box("clip", [0, -.005, 0], [ow+.02, oh+.04, .1], IRON_L, mode="intersect")], at=[.262, 1.45, dz-.006], mirror="x")
    pane = box("pane", [0, 1.45, zu-Du/2+.062], [W-.21, .95, .012], "#1f2a2e")
    lt, pg, pt = [], [], []
    bz = dz-.06
    for n, k, x, y in (("a", 1, -.46, 1.614), ("b", 0, .12, .992), ("c", 2, .14, 1.284)):
        g, _ = run("run_"+n, k, x, y, bz); lt.append(g)
    s, p = stack("stack", -.22, 1.284, bz, 0); lt.append(s); pg.append(p)
    for i, (f, x, y, c, nx) in enumerate([(2, -.3, .99, "#b9ab8b", 3), (1, -.43, 1.284, "#7f8a72", 1), (0, .28, 1.614, "#b9ab8b", 3)]):
        pt.append(grp(f"jars{i}", [jar(f, "jar", [0, 0, 0], c)], at=[x, y-.004, bz-.09], repeat=lin(nx=nx, sx=.15)))
    lower_hw = [grp("drawer_knobs", [knob("k", 0, 0, 0)], at=[.265, .765, Z+.02], mirror="x"),
                grp("door_locks", [box("plate", [0, 0, .004], [.03, .11, .008], IRON, round=.5), ball("grip", [0, 0, .022], [.028, .06, .03], IRON_L)], at=[.05, .43, Z+.018], mirror="x"),
                grp("upper_knobs", [knob("k", 0, 0, 0, .024)], at=[.04, 1.42, dz+.02], mirror="x"),
                grp("low_hinges", [grp("pair", [box("h", [0, 0, 0], [.022, .08, .03], IRON)], repeat=lin(ny=2, sy=.34))], at=[.516, .405, Z+.012], mirror="x"),
                grp("up_hinges", [grp("pair", [box("h", [0, 0, 0], [.022, .08, .026], IRON)], repeat=lin(ny=2, sy=.6))], at=[.52, 1.47, dz+.014], mirror="x")]
    return "Glazed cabinet: lead diamond lattice doors with arched heads over dark glass, books and jars on the shelves behind, two drawers and two panelled doors below a moulded waist, bracket feet, panelled ends and board back.", [
        wood(lower+[drw, door]+upper+[frame, feet("feet", W, D, .12), cornice("cornice", W-.08, Du, y1, zu)]),
        iron(lower_hw+[lattice]), glass([pane]), leather(lt), paper(pg), pots(pt)]

def wardrobe():
    W, D, H = 1.3, .60, 2.02
    front = D/2
    body = [box("block", [0, (H+.11)/2, -.015], [W, H-.11, D-.03], OAK),
            *side_panels("ends", W/2, -.02, [(1.42, 1.04), (.50, .60)], D-.17), boards("back", W, 1.07, 1.9, -D/2, 7),
            box("front_gap", [0, 1.09, front-.02], [1.14, 1.72, .05], "#2a1d14", mode="sub")]
    dw, dh = .562, 1.71
    def outline(n, w, y0, y1, rise, z, d, c, **k):
        """Arched panel: a rectangle up to y1 with a shouldered arc of `rise` on top."""
        cw = w*.74; R = (cw*cw/4+rise*rise)/(2*rise)
        return grp(n, [box("rect", [0, (y0+y1)/2, z], [w, y1-y0, d], c),
                       grp("cap", [cyl("disc", [0, y1+rise-R, z], R, d, c, axis="z"), box("clip", [0, y1+rise/2-.004, z], [cw, rise+.008, d+.05], c, mode="intersect")])], **k)
    door = [box("leaf", [0, 0, 0], [dw, dh, .045], OAK, round=.015),
            outline("cut_up", .41, -.08, .63, .12, .022, .032, OAK_D, mode="sub", blend=.01, chamfer=True),
            box("cut_low", [0, -.49, .022], [.41, .56, .032], OAK_D, mode="sub", blend=.01, chamfer=True),
            outline("field_up", .34, -.045, .60, .095, .012, .022, OAK_L),
            field("field_low", 0, -.49, .006, .345, .495, .022),
            grp("relief", [almond("petal", [0, 0, 0], .03, .085, .016, OAK, repeat=rad(4, .098, "z")),
                           grp("ring", [cyl("o", [0, 0, 0], .055, .018, OAK, axis="z"), cyl("i", [0, 0, 0], .035, .06, OAK, axis="z", mode="sub")]),
                           ball("boss", [0, 0, 0], [.045, .045, .036], OAK)], at=[0, .34, .025]),
            grp("relief_low", [almond("o", [0, 0, 0], .065, .15, .016, OAK), almond("i", [0, 0, 0], .03, .11, .06, OAK, mode="sub"), ball("boss", [0, 0, 0], [.035, .09, .025], OAK)], at=[0, -.49, .03])]
    doors = grp("doors", door, at=[dw/2+.004, 1.09, front], mirror="x")
    stiles = grp("stiles", [box("stile", [W/2-.035, 1.09, front-.012], [.075, 1.76, .045], OAK_L, round=.08), box("flute", [W/2-.035, 1.09, front+.012], [.02, 1.6, .025], OAK_D, mode="sub", round=.9)], mirror="x")
    rails = [box("top_rail", [0, 1.985, front-.008], [W+.01, .075, .045], OAK_L, round=.08), box("bot_rail", [0, .195, front-.008], [W+.01, .075, .045], OAK_L, round=.08)]
    hw = [grp("handles", [box("plate", [0, 0, .004], [.038, .26, .008], IRON, round=.6), cyl("bar", [0, -.01, .042], .013, .17, IRON_L, round=.6),
                          box("post", [0, .055, .022], [.018, .018, .04], IRON), box("post2", [0, -.075, .022], [.018, .018, .04], IRON)], at=[.05, 1.08, front+.022], mirror="x")]
    hinges = [grp(f"hinge{i}", [cyl("knuckle", [0, 0, 0], .016, .13, IRON), ball("tip", [0, .075, 0], .028, IRON_L), box("strap", [-.07, 0, -.002], [.13, .035, .012], IRON)], at=[dw+.008, y, front+.022], mirror="x") for i, y in enumerate((.50, 1.68))]
    return "Wardrobe: two tall doors with carved arched panels (petal rosette above, pointed boss below), iron handles and strap hinges, fluted stiles, panelled ends, board back, moulded cornice and bracket feet.", [
        wood(body+rails+[stiles, doors, feet("feet", W, D, .14), cornice("cornice", W, D, H, 0, .08)]), iron(hw+hinges)]

def shelf_potions():
    W = 1.0; zb = -.17
    ys = [.11, .47, .80, 1.12]; deps = [.34, .30, .26, .22]
    # side boards: stepped, deeper below, with scrolled shoulders
    side = [box("s0", [0, .25, zb+.17], [.04, .50, .34], OAK), box("s1", [0, .64, zb+.15], [.04, .34, .30], OAK), box("s2", [0, .97, zb+.13], [.04, .34, .26], OAK), box("s3", [0, 1.26, zb+.11], [.04, .26, .22], OAK),
            cyl("sc0", [0, .50, zb+.30], .045, .04, OAK_L, axis="x"), cyl("sc1", [0, .81, zb+.26], .042, .04, OAK_L, axis="x"), cyl("sc2", [0, 1.14, zb+.22], .042, .04, OAK_L, axis="x"), cyl("sc3", [0, 1.39, zb+.14], .08, .04, OAK_L, axis="x"),
            cyl("cove0", [0, .60, zb+.36], .06, .2, OAK_D, axis="x", mode="sub"), cyl("cove1", [0, .91, zb+.32], .06, .2, OAK_D, axis="x", mode="sub"), cyl("cove2", [0, 1.24, zb+.28], .06, .2, OAK_D, axis="x", mode="sub"),
            box("toe", [0, 0, zb+.14], [.2, .09, .18], OAK_D, mode="sub", round=.6)]
    w = [grp("sides", side, at=[W/2, 0, 0], mirror="x")]
    for i, (y, d) in enumerate(zip(ys, deps)):
        w.append(box(f"shelf{i}", [0, y, zb+d/2-.004], [W-.02, .034, d-.02], OAK_L, round=.15))
    w += [box("apron", [0, .065, zb+.31], [W-.03, .07, .02], OAK),
          grp("back", [box("panel", [0, .72, zb+.012], [W-.02, 1.3, .024], OAK_D), boards("joints", W, .72, 1.34, zb+.024, 6), boards("joints_b", W, .72, 1.34, zb, 6)]),
          grp("crest", [box("base", [0, 1.36, 0], [W-.02, .10, .028], OAK), cyl("hump", [0, 1.30, 0], .20, .028, OAK, axis="z"),
                        cyl("ear", [.33, 1.405, 0], .065, .028, OAK, axis="z", mirror="x"),
                        cyl("dip", [.22, 1.50, 0], .085, .2, OAK_D, axis="z", mode="sub", mirror="x"), cyl("dip2", [.43, 1.47, 0], .055, .2, OAK_D, axis="z", mode="sub", mirror="x"),
                        box("low", [0, 1.2, 0], [1.2, .22, .2], OAK_D, mode="sub")], at=[0, 0, zb+.02])]
    br = [grp("emblem", [grp("ring", [cyl("o", [0, 0, 0], .045, .016, BRASS, axis="z"), cyl("i", [0, 0, 0], .028, .05, BRASS, axis="z", mode="sub")]), ball("eye", [0, 0, 0], [.038, .038, .026], BRASS),
                          almond("points", [0, 0, -.003], .014, .07, .01, BRASS)], at=[0, 1.42, zb+.036])]
    cols = [("#6e3a7a", "#b69fc0"), ("#2f6b45", "#9dbfa6"), ("#8a2f2c", "#cda49c"), ("#3a4f86", "#a5b0cc"), ("#96662c", "#cfb98f")]
    gl, corks = [], []
    step = .135
    for i, (y, d) in enumerate(zip(ys, deps)):
        for j in range(3):
            form = (i+j) % 3; c, hi = cols[(2*i+j) % 5]
            x = -.3375+j*step+[0, .012, -.012, .006][i]; z = zb+d*.56+[0, .018, -.012][j]*(1 if i % 2 else -1)
            g, k = bottle(form, "b", [0, 0, 0], c, hi)
            rep = lin(nx=2, sx=3*step)
            gl.append(grp(f"bottles{i}{j}", [g], at=[x+1.5*step, y+.015, z], repeat=rep))
            k["at"] = [0, k["at"][1], 0]
            corks.append(grp(f"corks{i}{j}", [k], at=[x+1.5*step, y+.015, z], repeat=rep))
    return "Potion shelf: four open shelves between stepped side boards with scroll shoulders, deepest at the bottom, scalloped crest with a brass rosette, board back, rows of round coloured bottles in three forms.", [
        wood(w+corks), brass(br), glass(gl)]

def dresser_crockery():
    W, D, Du = 1.44, .56, .32
    front = D/2; zb = -D/2; zu = zb+Du/2
    lower = [box("block", [0, .48, 0], [W, .72, D], OAK), *side_panels("ends", W/2, 0, [(.48, .58)], D-.12), boards("back", W, .48, .8, zb, 8),
             box("counter", [0, .87, .02], [W+.12, .06, D+.08], OAK_L, round=.18), box("counter_joint", [0, .9, .07], [W+.3, .03, .012], JOINT, mode="seam", blend=.008),
             box("chip", [-W/2-.06, .895, front+.06], [.07, .05, .07], OAK_D, mode="sub", rotate=[30, 40, 10])]
    Z = front+.012
    drw = grp("drawers", [box("front", [0, 0, 0], [.64, .14, .036], OAK, round=.08), recess("cut", 0, 0, .018, .57, .09, .009), field("field", 0, 0, .006, .53, .06, .016)], at=[.34, .735, Z], mirror="x")
    door = grp("doors", [box("leaf", [0, 0, 0], [.64, .49, .036], OAK, round=.03), grp("planks", [box("j", [0, 0, .018], [.012, .6, .03], OAK_D)], repeat=lin(nx=3, sx=.155), mode="seam", blend=.008),
                         box("ledge", [0, .2, .022], [.6, .065, .016], OAK_L, round=.1), box("ledge2", [0, -.2, .022], [.6, .065, .016], OAK_L, round=.1)], at=[.34, .395, Z], mirror="x")
    def strap(n, y):
        return grp(n, [box("leaf", [-.13, 0, 0], [.26, .04, .012], IRON, round=.2), cyl("tip", [-.265, 0, 0], .032, .012, IRON, axis="z"), cyl("knuckle", [.012, 0, .004], .017, .1, IRON),
                       ball("nail", [-.265, 0, .008], .022, IRON_L), ball("nail2", [-.14, 0, .006], .022, IRON_L), ball("nail3", [-.04, 0, .006], .022, IRON_L)], at=[.65, y, Z+.035], mirror="x")
    y0, y1 = .90, 1.98
    wavy = lambda: [box("side", [0, 1.44, zu-.01], [.05, y1-y0, Du-.02], OAK),
                    cyl("belly", [0, 1.20, zu+.09], .09, .05, OAK, axis="x"),
                    cyl("neck", [0, 1.40, zu+.23], .13, .2, OAK_D, axis="x", mode="sub"), cyl("neck2", [0, 1.02, zu+.21], .08, .2, OAK_D, axis="x", mode="sub"),
                    cyl("head", [0, 1.78, zu+.09], .09, .05, OAK, axis="x"), cyl("neck3", [0, 1.63, zu+.21], .08, .2, OAK_D, axis="x", mode="sub")]
    upper = [grp("sides", wavy(), at=[W/2-.06, 0, 0], mirror="x"),
             box("shelf1", [0, 1.27, zu-.02], [W-.13, .034, Du-.07], OAK_L, round=.1), box("shelf2", [0, 1.58, zu-.02], [W-.13, .034, Du-.07], OAK_L, round=.1),
             grp("back", [box("panel", [0, 1.44, zb+.016], [W-.13, y1-y0, .03], OAK_D), boards("joints", W, 1.44, 1.2, zb+.031, 9), boards("joints_b", W, 1.44, 1.2, zb+.001, 9)]),
             grp("valance", [box("board", [0, 1.91, 0], [W-.13, .15, .03], OAK),
                             cyl("mid", [0, 1.745, 0], .14, .1, OAK_D, axis="z", mode="sub"), cyl("s1", [.27, 1.80, 0], .06, .1, OAK_D, axis="z", mode="sub", mirror="x"),
                             cyl("s2", [.48, 1.76, 0], .12, .1, OAK_D, axis="z", mode="sub", mirror="x")], at=[0, 0, zb+Du-.05]),
             box("plate_rail1", [0, 1.30, zu+.07], [W-.13, .02, .02], OAK_D), box("plate_rail2", [0, 1.61, zu+.07], [W-.13, .02, .02], OAK_D)]
    c1, c2, c3, c4 = "#b9ab8b", "#7f8a72", "#8b5a3c", "#c9bfa4"
    pt = []
    def plate(n, at, r, c):
        return grp(n, [lathe("dish", [0, 0, 0], [[r*.55, -.016], [r*.66, -.008], [r, .008], [r*1.0, .016]], c, axis="z"), cyl("well", [0, 0, .022], r*.7, .022, c, axis="z", mode="sub", round=.4)], at=at, rotate=[-9, 0, 0])
    pz = zb+.07
    pt += [grp("plates_a", [plate("p", [0, 0, 0], .12, c4)], at=[-.34, 1.717, pz], repeat=lin(nx=2, sx=.29)), plate("plate_b", [.02, 1.697, pz], .1, c2),
           grp("plates_c", [plate("p", [0, 0, 0], .105, c1)], at=[.36, 1.392, pz], repeat=lin(nx=2, sx=.235))]
    jz = zu+.01
    for i, (f, x, y, c, nx, sx) in enumerate([(1, .34, 1.597, c2, 2, .14), (2, .55, 1.597, c1, 1, 0), (2, -.47, 1.287, c1, 1, 0), (0, -.25, 1.287, c3, 3, .14), (1, .09, 1.287, c4, 1, 0),
                                               (0, -.47, y0, c4, 1, 0), (2, -.3, y0, c3, 1, 0), (1, .5, y0, c2, 1, 0), (0, .34, y0, c1, 1, 0)]):
        pt.append(grp(f"jars{i}", [jar(f, "jar", [0, 0, 0], c)], at=[x, y-.004, jz+(.05 if y == y0 else 0)], repeat=lin(nx=nx, sx=sx)))
    hw = [grp("drawer_knobs", [knob("k", 0, 0, 0, .03)], at=[.34, .735, Z+.02], mirror="x"), strap("hinge_hi", .555), strap("hinge_lo", .235),
          grp("latches", [box("plate", [0, 0, .004], [.035, .12, .008], IRON, round=.6), cyl("grip", [0, 0, .028], .014, .08, IRON_L, round=1),
                          box("post", [0, 0, .014], [.016, .02, .028], IRON)], at=[.07, .41, Z+.018], mirror="x")]
    return "Kitchen dresser: plank cupboard with two bevelled drawers and two ledged doors on long iron strap hinges, wide counter; above, shaped sides, scalloped valance, plate shelves with standing plates and lidded jars, board back.", [
        wood(lower+[drw, door]+upper+[feet("feet", W, D, .13), cornice("cornice", W-.07, Du, y1, zu)]), iron(hw), pots(pt)]

TYPES = ["bookcase_carved", "cabinet_apothecary", "cabinet_glazed", "wardrobe", "shelf_potions", "bookshelf_iron", "dresser_crockery"]
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        about, layers = globals()[t]()
        d = ROOT / "fantasy/props/storage" / t / "candidates"
        n = next(i for i in range(1, 99) if not (d / f"c{i:02d}.json").exists())
        json.dump({"about": about, "layers": layers}, open(d / f"c{n:02d}.json", "w"), indent=1)
        print(t, f"c{n:02d}")
