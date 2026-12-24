"""SH15: African buildings and a Latin American stone bridge from reference sheets (20 types).
Usage: python tools/designs/sh15.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar05 import tags, M, walls, rod

FUN, TYPES = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
def af(p): return design("african/architecture/"+p)
def r4(v): return round(float(v), 4)
def R(v): return [r4(x) for x in v]
def B(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def turn(n, a, kids, at=(0, 0, 0), **k): return grp(n, kids, at=R(at), rotate=[0, r4(a), 0], **k)
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def H_(m, **k): return {"material": m, "hollow": True, **k}
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def cylx(n, at, r, h, c, **k): return cyl(n, R(at), r4(r), r4(h), c, **k)

E, E_D, E_L = "#d29a6c", "#b0774b", "#deac80"                 # red-ochre earth
TAN, TAN_D, TAN_L = "#d0a06c", "#ac8050", "#dfb382"
DARK = "#33211a"
WD, WD_D, WD_L = "#7a4f30", "#53351f", "#99704a"
PALM = "#6b4a2e"
TH = ("#b39865", "#9a8054", "#c4ac7c"); THD = "#6b5433"
SG = ("#a29d91", "#8a857a", "#bdb5a3", "#a08c6c"); SGJ = "#514d44"
WH, WH_D, WH_L = "#ded2b8", "#bfae8d", "#eae0c9"
SAHEL = {"setting": ["home", "town"]}


# ---------------------------------------------------------------- stone helpers
def mirror_x(q):
    q = dict(q)
    if "at" in q: q["at"] = [-q["at"][0], q["at"][1], q["at"][2]]
    if "rotate" in q: q["rotate"] = [q["rotate"][0], -q["rotate"][1], -q["rotate"][2]]
    if "children" in q: q["children"] = [mirror_x(c) for c in q["children"]]
    return q
def sblock(n, x0, x1, y0, y1, z0, z1, seed, rh=.24, bw=.5, proud=1.0, c=SG[0]):
    """Fitted uneven courses on all four faces: a block with bed and head joints cut in, some stones standing proud."""
    r = random.Random(seed); rows = max(1, round((y1-y0)/rh))
    hs = [r.uniform(.75, 1.25) for _ in range(rows)]; k = (y1-y0)/sum(hs); ys = [y0]
    for h in hs: ys.append(ys[-1]+h*k)
    kids = [B("core", x0, x1, y0, y1, z0, z1, c, .02)]
    W, D, xm, zm = x1-x0, z1-z0, (x0+x1)/2, (z0+z1)/2
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        ym = (a+b)/2
        if j: kids.append(B(f"bed{j}", x0-.1, x1+.1, a-.004, a+.004, z0-.1, z1+.1, SGJ, mode="seam", blend=.028))
        nx = max(1, round(W/(bw*r.uniform(.8, 1.25)))); nz = max(1, round(D/(bw*r.uniform(.8, 1.25))))
        if nx > 1: kids.append(box(f"hx{j}", R([xm+r.uniform(-.12, .12), ym, zm]), R([.008, b-a, D+.2]), SGJ, mode="seam", blend=.028, repeat=lin(nx-1, 1, 1, r4(W/nx), 0, 0)))
        if nz > 1: kids.append(box(f"hz{j}", R([xm, ym, zm+r.uniform(-.12, .12)]), R([W+.2, b-a, .008]), SGJ, mode="seam", blend=.028, repeat=lin(1, 1, nz-1, 0, 0, r4(D/nz))))
        for q in range(int((W+D)*proud/1.5+r.random())):
            L_ = r.uniform(.6, .95)*bw; face = r.randrange(4); col = r.choice(SG[1:])
            if face < 2:
                x = r.uniform(x0+L_/2, x1-L_/2) if W > L_ else xm; z = z1-.07 if face == 0 else z0+.07
                kids.append(box(f"p{j}_{q}", R([x, ym, z]), R([min(L_, W), b-a-.035, .185]), col, round=.25))
            else:
                z = r.uniform(z0+L_/2, z1-L_/2) if D > L_ else zm; x = x1-.07 if face == 2 else x0+.07
                kids.append(box(f"p{j}_{q}", R([x, ym, z]), R([.185, b-a-.035, min(L_, D)]), col, round=.25))
    return grp(n, kids)
def capstones(n, x0, x1, y, z0, z1, seed, w=.42):
    r = random.Random(seed); out = []; x = x0; i = 0
    while x < x1-.05:
        e = min(x1, x+r.uniform(.7, 1.3)*w)
        if x1-e < .2: e = x1
        out.append(B(f"s{i}", x+.012, e-.012, y-.03, y+r.uniform(.1, .16), z0+r.uniform(-.02, .03), z1+r.uniform(-.03, .02), r.choice(SG), .3)); x = e; i += 1
    return grp(n, out)
def rings(n, y0, y1, rf, seed, h=.23, stone=.46, depth=.55, odd=1.0):
    """Courses of a round dry-stone wall: turned rings, head joints as radial seams, odd stones let in."""
    r = random.Random(seed); rows = max(1, round((y1-y0)/h)); hh = (y1-y0)/rows; out = []
    for i in range(rows):
        a, b = y0+i*hh, y0+(i+1)*hh; ro = rf((a+b)/2)+r.uniform(-.018, .018); ta, tb = rf(a)-rf((a+b)/2), rf(b)-rf((a+b)/2)
        m = max(8, round(2*math.pi*ro/(stone*r.uniform(.85, 1.2))))
        out.append(turn(f"{n}{i}", r.uniform(0, 40), [
            lathe("ring", [0, r4(a), 0], [R([ro+ta-.05, 0]), R([ro+ta*.6, .035]), R([ro+tb*.6, hh-.035]), R([ro+tb-.05, hh+.012])], "#9b968b"),
            box("heads", [0, r4((a+b)/2), 0], R([.012, hh+.1, depth]), SGJ, mode="seam", blend=.028, repeat=rad(m, R([ro-depth*.3])[0]))]))
        for q in range(int(2*math.pi*ro*odd/1.7)):
            out.append(turn(f"{n}o{i}_{q}", r.uniform(0, 360), [box("s", [0, r4((a+b)/2), r4(ro-.11)], R([r.uniform(.6, 1.0)*stone, hh-.035, .25]), r.choice(SG[1:]), round=.3)]))
    return out


# ---------------------------------------------------------------- thatch helpers
def straws(n, y, r, m, ln, c, phase=0.0, out=18, w=.075):
    """A ring of pointed straw bundles hanging from an eave of radius r."""
    return turn(n, phase, [grp("r", [box("s", R([0, y-ln*.34, r+ln*.34*math.tan(math.radians(out))]), R([w, ln, w*.6]), c, cone=.6, rotate=[180-out, 0, 0])], repeat=rad(m, 0))])
def rthatch(n, ys, rf, seed, out=.13, comb=.2, fr=.3, flare=18, hair=True):
    """Layered round thatch: a turned course per band (ys) with a hanging lip, combed by radial seams, the lip slit raggedly."""
    r = random.Random(seed); kids = []
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        h = b-a; ra, rm, rb = rf(a), rf((a+b)/2), rf(b); lip = fr*.45; re_ = ra+out
        c = TH[(i+seed) % 3]; m = max(9, int(2*math.pi*re_/comb))
        g = [lathe("course", [0, r4(a), 0], [R([max(.02, re_-.11), -lip]), R([re_+.015, -lip*.6]), R([re_, .05]), R([rm+out*.6, h*.55]), R([max(.02, rb+.01), h+.14])], c),
             box("comb", [0, r4(a+h*.45), 0], R([.008, h*1.3, .24]), THD, mode="seam", blend=.024, repeat=rad(m, R([max(.05, rm+out*.6-.03)])[0]))]
        if hair:
            for k, (p_, w, hh, dy) in enumerate(((.15, .045, lip*1.7, -lip), (.27, .06, lip*1.1, -lip*1.15))):
                g.append(box(f"slit{k}", R([0, a+dy, 0]), R([w, hh, .24]), THD, mode="sub", repeat=rad(max(9, int(2*math.pi*re_/p_)), R([re_-.04])[0])))
        kids.append(turn(f"{n}c{i}", r.uniform(0, 30), g))
    return grp(n, kids)
def cone_r(y0, r0, y1, r1): return lambda y: r0+(r1-r0)*min(1, max(0, (y-y0)/(y1-y0)))
def rep_(q, **k): q["repeat"] = lin(**k); return q
def slope(n, q, ridge_y, half, run, A, seed, tiers=3, z0=0.0):
    """One thatched roof slope falling toward q*z from the ridge: overlapping tiers, combed, with a ragged eave."""
    r = random.Random(seed); sl = run/math.cos(math.radians(A)); step = sl/tiers; kids = []
    for i in range(tiers):
        a, b = step*i-.08 if i else -.02, step*(i+1); y = .02*(tiers-i)
        c = TH[(i+seed) % 3]
        kids.append(B(f"mat{i}", -half, half, y-.08, y+.09, a, b, c, .45, rotate=None) if False else box(f"mat{i}", R([0, y, (a+b)/2]), R([2*half-.02*i, .17, b-a]), c, round=.4, rotate=[-3, 0, 0]))
        kids.append(box(f"comb{i}", R([r.uniform(-.06, .06), y+.07, (a+b)/2]), R([.008, .12, b-a+.05]), THD, mode="seam", blend=.022, repeat=lin(int(2*half/.19), 1, 1, .19, 0, 0)))
        for k, p in enumerate((.15, .23)):
            m = int((2*half-.1)/p)
            kids.append(box(f"fr{i}_{k}", R([r.uniform(-.03, .03), y+.01-.02*k, b+.01+.01*k]), [.075, r4(r.uniform(.26, .34)), .05], TH[(i+k+seed+1) % 3], cone=.6, rotate=[97+3*k, 0, 0]))
            rep_(kids[-1], nx=m, sx=p)
    for k, (p, ph, c) in enumerate(((.13, .3, TH[2]), (.19, 1.1, TH[1]), (.29, 2.3, THD))):
        kids.append(box(f"loose{k}", R([r.uniform(-.05, .05), .125+.006*k, sl*(.3+.2*k)]), [.038, r4(sl*(.3+.05*k)), .034], c, cone=.55, rotate=[90, 0, 0]))
        rep_(kids[-1], nx=int((2*half-.3)/p), ny=2, sx=p, sy=r4(sl*.42))
    kids.append(box("verge", R([0, 0, sl/2]), [.08, .24, .05], TH[2], cone=.65, rotate=[90, 30, 0], repeat=lin(1, 1, int(sl/.13), 0, 0, .13), mirror=None) if False else grp("verges", [grp("row", [box("v", R([half, .01, sl/2]), [.05, .26, .05], TH[1], cone=.65, rotate=[90, 28, 0])], repeat=lin(1, 1, int(sl/.17), 0, 0, .17))], mirror="x"))
    return turn(n, 0 if q > 0 else 180, [grp("tilt", kids, at=R([0, ridge_y, 0]), rotate=[A, 0, 0])])


# ---------------------------------------------------------------- earth helpers
def pa_cut(n, cx, hw, y0, spring, c, depth=8, k=.45, axis="z", tip=True, at_other=0.0):
    """Pointed arch cutter (through along z, or along x with axis='x'): two offset circles above a rectangle."""
    r = hw*(1+k); o = r-hw; rise = math.sqrt(r*r-o*o)
    head = [cyl("a", [r4(-o), r4(spring), 0], r4(r), depth, c, axis="z"), cyl("b", [r4(o), r4(spring), 0], r4(r), depth, c, axis="z", mode="intersect"),
            B("up", -hw-.1, hw+.1, spring, spring+rise+.1, -depth, depth, c, mode="intersect")]
    kids = [grp("head", head), B("leg", -hw, hw, y0, spring+.01, -depth/2, depth/2, c)]
    if tip: kids.append(box("tip", R([0, spring+rise-.09, 0]), R([.17, .17, depth]), c, rotate=[0, 0, 45]))
    g = grp(n, kids)
    return grp(n, [g], at=R([cx, 0, at_other]), mode="sub") if axis == "z" else grp(n, [turn("q", 90, [g])], at=R([at_other, 0, cx]), mode="sub")
def lumpy(n, seed, x0, x1, y0, y1, z, c, k=4, both=True, size=(.8, .55), proud=.022):
    r = random.Random(seed); out = []
    for s in ((1, -1) if both else (1,)):
        for i in range(k):
            w, h = size[0]*r.uniform(.6, 1.15), size[1]*r.uniform(.6, 1.2)
            out.append(ball(f"{n}{i}{'f' if s > 0 else 'b'}", R([x0+(x1-x0)*(i+r.uniform(.2, .8))/k, r.uniform(y0, y1), s*(z-.07+proud*r.uniform(.6, 1.2))]), R([w, h, .14]), c, blend=.07))
    return out
def plinth_rocks(n, x0, x1, y0, y1, z0, z1, seed, c):
    """A rough stone footing course: a block with big uneven joints."""
    r = random.Random(seed)
    kids = [B("p", x0, x1, y0, y1, z0, z1, c, .12)]
    kids += [box("h", R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([.01, y1-y0+.2, z1-z0+.2]), "#6e452c", mode="seam", blend=.035, rotate=[0, 0, 14], repeat=lin(max(1, int((x1-x0)/.46)), 1, 1, .46, 0, 0)),
             box("hz", R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0+.2, y1-y0+.2, .01]), "#6e452c", mode="seam", blend=.035, rotate=[-14, 0, 0], repeat=lin(1, 1, max(1, int((z1-z0)/.5)), 0, 0, .5)),
             box("b", R([(x0+x1)/2, y0+(y1-y0)*.55, (z0+z1)/2]), R([x1-x0+.2, .01, z1-z0+.2]), "#6e452c", mode="seam", blend=.03, rotate=[0, 0, .6])]
    return grp(n, kids)
def leaf(n, w, h, z, x=0, y=0, planks=4, c=WD):
    """A plank door leaf with two rails and a ring: wood kids."""
    return [grp(n, [B("leaf", x-w/2, x+w/2, y, y+h, z-.045, z+.045, c), box("pl", R([x, y+h/2, z+.045]), R([.008, h+.1, .03]), WD_D, mode="seam", blend=.018, repeat=lin(planks-1, 1, 1, r4(w/planks), 0, 0))]),
            grp(n+"rails", [box("r", R([x, y+h*.5, z+.05]), R([w-.08, .09, .045]), WD_D, repeat=lin(1, 2, 1, 0, r4(h*.55), 0), round=.1)]),
            ball(n+"ring", [r4(x+w*.28), r4(y+h*.5), r4(z+.08)], [.09, .09, .06], "#4a4c4f")]
def hinge(layers, x, z): return {"door": {"layers": layers, "joint": "hinge", "pivot": R([x, 0, z]), "axis": [0, 1, 0]}}


# ================================================================ the bridge
@design("latin_american/architecture/bridges/bridge_stone_colonial")
def bridge_stone_colonial():
    ST, STL, STD, J = "#aba390", "#c3bba7", "#938b79", "#57503f"
    X, W, lo, hi, x1 = 4.3, 1.55, 2.02, 2.72, .9
    a = math.atan2(hi-lo, X-x1)
    def prof(n, dy, xr, zw, c, y0=0):
        off = 2.0; xm, ym = (X+x1)/2, (hi+lo)/2+dy
        return grp(n, [B("b", -xr, xr, y0, hi+dy, -zw, zw, c), box("slope", R([xm+off*math.sin(a), ym+off*math.cos(a), 0]), R([math.hypot(X-x1, hi-lo)+1.6, 4, 2*zw+1]), c, rotate=[0, 0, r4(-math.degrees(a))], mode="sub", mirror="x")])
    def band(n, d0, d1, xr, z0, z1, c):
        return grp(n, [prof("up", d1, xr, z1, c, 1.0), grp("under", [prof("down", d0, xr+.3, z1+.3, c, .5)], mode="sub"), grp("gap", [B("g", -xr-1, xr+1, 0, 6, -z0, z0, c)], mode="sub")])
    cy, rr, XA = .25, 1.72, 3.55
    body = [prof("body", -.16, XA, W-.06, ST)]
    r = random.Random(3); rows = 8; rh = 2.6/rows
    for j in range(rows):
        ym = (j+.5)*rh
        if j: body.append(B(f"bed{j}", -X, X, j*rh-.004, j*rh+.004, -W-.1, W+.1, J, mode="seam", blend=.032))
        body.append(box(f"hx{j}", R([(.27 if j % 2 else 0)+r.uniform(-.05, .05), ym, 0]), R([.008, rh, 2*W+.2]), J, mode="seam", blend=.032, repeat=lin(13, 1, 1, .56, 0, 0)))
        body.append(box(f"hz{j}", R([0, ym, (.25 if j % 2 else 0)]), R([2*X, rh, .008]), J, mode="seam", blend=.032, repeat=lin(1, 1, 5, 0, 0, .56)))
    body.append(grp("arch_cut", [cyl("o", [0, cy, 0], rr, 6, STD, axis="z"), B("leg", -rr, rr, -1, cy, -3, 3, STD)], mode="sub"))
    stones = []
    for i in range(34):
        x = r.uniform(rr+.3, XA-.25)*r.choice((-1, 1)); j = r.randrange(5); z = r.choice((-1, 1))*(W-.12)
        stones.append(box(f"s{i}", R([x, (j+.5)*rh, z]), R([r.uniform(.3, .5), rh-.04, .16]), r.choice((STL, STD, "#b5a98c")), round=.2))
    ring = []
    n = 13; da = 180/n
    for i in range(n):
        t = da*(i+.5); key = i == n//2
        big = .5 if key else (.44 if i % 2 else .4)
        for q, sgn in enumerate((1, -1)):
            ring.append(grp(f"v{i}_{q}", [box("stone", R([0, rr+big/2-.01, 0]), R([2*(rr+big*.55)*math.tan(math.radians(da/2))-.035, big, .24]), STL if i % 2 else "#b7ad95", round=.08),
                                         box("l", R([rr*sin(da/2)+1.0*cos(da/2)-rr*sin(da/2)*0, 0, 0]), [.001, .001, .001], J) if False else cyl("bore", [0, 0, 0], rr, 1, STD, axis="z", mode="sub")],
                            at=R([0, cy, sgn*(W-.05)]), rotate=[0, 0, r4(90-t)]))
    spring = [grp("imposts", [B("imp", rr-.1, rr+.55, cy+0, cy+.2, -W-.14, W+.14, STL, .15), B("jamb", rr-.02, rr+.5, 0, cy+.01, -W-.04, W+.04, STD, .06)], mirror="x")]
    foot = [grp("plinths", [B("pl", rr-.04, XA+.1, 0, .24, -W-.12, W+.12, STD, .1), box("plj", [r4((rr+XA)/2), .12, 0], [.008, .3, 3.6], J, mode="seam", blend=.03, repeat=lin(4, 1, 1, .46, 0, 0))], mirror="x")]
    # corbelled deck ends over the end faces, and the string course
    corb = []
    for k, (dx, y0) in enumerate(((.24, 1.3), (.5, 1.52), (.76, 1.74))):
        corb.append(grp(f"c{k}", [B("c", XA-.2, XA+dx-.1, y0, y0+.23, -.18, .18, STL if k % 2 else ST, .2, repeat=lin(1, 1, 3, 0, 0, .98))], mirror="x"))
    deck_end = [band("slabend", -.3, -.02, X, 0, W+.06, ST), band("string", -.17, -.01, X, W-.4, W+.16, STL)]
    par = [band("parapet", -.05, .56, X, W-.32, W+.02, "#b4ab95"), band("coping", .55, .72, X+.04, W-.38, W+.09, STL),
           box("pj", [0, 2.6, 0], [.008, 2.2, 3.6], J, mode="seam", blend=.028, repeat=lin(13, 1, 1, .66, 0, 0)),
           grp("posts", [B("p", X-.3, X+.08, lo-.28, lo+.82, W-.37, W+.07, ST, .08), B("cap", X-.35, X+.13, lo+.8, lo+.98, W-.42, W+.12, STL, .3)], mirror="xz")]
    pave = [band("deck", -.1, .03, X, 0, W-.3, "#8f8775"),
            box("pvx", [0, 2.4, 0], [.008, 1.8, 2.6], J, mode="seam", blend=.028, repeat=lin(21, 1, 1, .4, 0, 0)),
            box("pvz", [.0, 2.4, 0], [9.2, 1.8, .008], J, mode="seam", blend=.028, repeat=lin(1, 1, 5, 0, 0, .46))]
    cw = []
    for sx in (-1, 1):
        cw.append(grp(f"cut{sx}", [box("nose", [0, .66, 0], [.78, 1.32, .78], ST, rotate=[0, 45, 0]), box("cap", [0, 1.55, 0], [.88, .5, .88], STL, rotate=[0, 45, 0], cone=.95),
                                  box("lip", [0, 1.32, 0], [.86, .12, .86], STL, rotate=[0, 45, 0]), box("bj", [0, .66, 0], [2, .008, 2], J, mode="seam", blend=.03, repeat=lin(1, 4, 1, 0, .31, 0))], at=[sx*2.58, 0, W-.06]))
    cuts = [grp("cutwaters", cw), turn("cutwaters_b", 180, cw)]
    about = ("Mass: a humped stone bridge on two abutments round one wide arch, built in visible courses. Arch: thirteen wedge stones on both faces, a taller keystone, projecting imposts. Deck: paving slabs in a grid between parapets with copings and end posts, a string course; "
             "the deck ends run out past the abutments on three stepped corbels. Added: pointed cutwaters with pyramid caps beside the arch on both faces.")
    return about, tags("bridge", ["stone bridge", "arch bridge", "footbridge", "humpback bridge", "colonial bridge"], "ground", {"Stone": H_("sandstone", condition=["weathered"]), "Stone_paving": H_("sandstone", condition=["worn"])}, setting=["town", "farm"]), \
        [L("Stone", [grp("mass", body), *stones, grp("ring", ring), *spring, *foot, *corb, *deck_end, grp("par", par), *cuts], .9), L("Stone_paving", [grp("p", pave)], .92)]


# ================================================================ PART 1: towers, granaries, stone
@af("buildings/tower_cone_eggs")
def tower_cone_eggs():
    prof = [(0, 1.98), (1.0, 1.9), (2.2, 1.68), (3.5, 1.38), (4.7, 1.04), (5.6, .74), (6.15, .46), (6.45, .22), (6.55, 0)]
    def rf(y):
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if y <= b: return ra+(rb-ra)*(y-a)/(b-a)
        return 0
    mud = [lathe("body", [0, 0, 0], [R([r, y]) for y, r in prof], TAN),
           lathe("plinth", [0, 0, 0], [[2.16, 0], [2.19, .1], [2.14, .3], [1.9, .36]], TAN_D, blend=.04)]
    r = random.Random(8)
    for i in range(16):
        y = r.uniform(.7, 4.6); az = r.uniform(25, 335)
        mud.append(turn(f"lump{i}", az, [ball("l", R([0, y, rf(y)-.15]), R([r.uniform(.6, 1.0), r.uniform(.4, .8), .3]), r.choice((TAN, TAN, TAN_L)), blend=.08)]))
    mud += [grp("porch", [B("p", -.55, .55, 0, 1.45, 1.55, 2.08, TAN_L, .08), box("pt", [0, 1.44, 1.815], [.76, .76, .53], TAN_L, rotate=[0, 0, 45], round=.06),
                          B("clip", -.6, .6, 0, 2.1, 1.0, 2.1, TAN_L, mode="intersect")], blend=.07),
            grp("door_cut", [B("o", -.36, .36, .05, 1.28, 1.5, 2.6, DARK), box("t", [0, 1.28, 2.05], [.51, .51, 1.1], DARK, rotate=[0, 0, 45])], mode="sub"),
            lathe("finial", [0, 6.45, 0], [[.24, 0], [.13, .14], [.19, .26], [.06, .38], [.09, .46], [0, .56]], TAN_D)]
    sticks = []
    for j, (y, m, ph, ln) in enumerate(((1.95, 9, 20, .72), (2.75, 9, 0, .68), (3.55, 8, 22, .62), (4.35, 7, 0, .56))):
        rr = rf(y)
        sticks.append(turn(f"row{j}", ph+10, [grp("r", [rod("s", (0, y, rr-.2), (0, y+.03, rr+ln*.75), .06, PALM, round=.2)], repeat=rad(m, 0))]))
    eggs = [turn("eggs", 22, [grp("r", [lathe("egg", [0, 5.35, rf(5.55)+.07], [[0, 0], [.13, .05], [.18, .18], [.165, .3], [.1, .42], [.04, .5], [0, .52]], "#e9e4d4")], repeat=rad(8, 0))])]
    cups = [turn("cups", 22, [grp("r", [ball("cup", [0, 5.36, r4(rf(5.55)+.01)], [.3, .16, .34], TAN_D)], repeat=rad(8, 0))])]
    wood = leaf("leaf", .74, 1.5, 1.66, planks=4, c=WD_D) 
    wood[0]["children"].append(grp("point", [B("clip", -.37, .37, 0, 1.3, 1, 2.4, WD_D, mode="intersect")], mode="add")) if False else None
    wood = [grp("door", [*wood, grp("trim", [B("o", -.36, .36, .0, 1.34, 1, 2.4, WD_D)], mode="intersect")])]
    about = ("Mass: a tall bullet-shaped mud tower turned from one curve, swelling lumps blended in, on a low ring plinth. Cut: a pointed doorway in a raised porch. Repeats: four rows of palm sticks, a ring of eight white eggs in mud cups under the point. Added: a turned finial, a plank door.")
    return about, tags("tower", ["mud tower", "conical tower", "egg tower", "shrine tower", "sahel tower"], "ground", {"Mud": H_("mud"), "Wood": M("log"), "Ceramic": M("ceramic"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], -.36, 1.66), setting=["town", "shrine"]), \
        [L("Mud", [*mud, *cups], .97), L("Wood", sticks, .85), L("Ceramic", eggs, .35), L("Wood_door", wood, .8)]


@af("buildings/granary_basket")
def granary_basket():
    X, Z, F, EV = 1.45, 1.05, 1.25, 3.05; A = 40
    r = random.Random(5); wood = []
    for i, x in enumerate((-X, 0, X)):
        for q, z in enumerate((-Z, Z)):
            wood += [rod(f"post{i}{q}", (x, 0, z), (x+r.uniform(-.04, .04), F+.05, z), .11, WD_D, round=.2)]
        wood.append(rod(f"joist{i}", (x, F-.05, -Z-.32), (x, F-.05, Z+.32), .095, WD, round=.2))
    wood += [grp("bearers", [rod("bz", (-X-.34, F+.09, Z), (X+.34, F+.09, Z), .09, WD_L, round=.2)], mirror="z"),
             B("floor", -X-.12, X+.12, F+.1, F+.24, -Z-.12, Z+.12, WD),
             B("walls", -X, X, F+.2, EV, -Z, Z, "#ad8a58", .01),
             box("slats_x", [0, (F+EV)/2+.1, 0], [.008, EV-F, 2*Z+.08], WD_D, mode="seam", blend=.028, repeat=lin(15, 1, 1, .19, 0, 0)),
             box("slats_z", [0, (F+EV)/2+.1, 0], [2*X+.08, EV-F, .008], WD_D, mode="seam", blend=.028, repeat=lin(1, 1, 11, 0, 0, .19)),
             grp("studs_f", [cyl("s", [0, (F+EV)/2+.1, Z+.02], .065, EV-F-.1, WD, repeat=lin(5, 1, 1, .72, 0, 0))], mirror="z"),
             grp("studs_s", [cyl("s", [X+.02, (F+EV)/2+.1, 0], .065, EV-F-.1, WD, repeat=lin(1, 1, 3, 0, 0, .7))], mirror="x")]
    for y in (F+.34, F+1.05, EV-.16):
        wood += [grp(f"rail_f{int(y*10)}", [rod("r", (-X-.2, y, Z+.085), (X+.2, y, Z+.085), .058, WD_L, round=.3)], mirror="z"),
                 grp(f"rail_s{int(y*10)}", [rod("r", (X+.085, y+.05, -Z-.2), (X+.085, y+.05, Z+.2), .058, WD_L, round=.3)], mirror="x")]
    hz = Z+.45; rise = hz*math.tan(math.radians(A)); apex = EV+rise-.22
    gable = [grp("gables", [B("g", X-.12, X-.02, EV-.05, apex, -Z, Z, "#9a7648"),
                            grp("cut", [box("c", R([X-.07, apex+.0, 0]), [.4, 6, 3], "#9a7648", rotate=[A, 0, 0], mode="add") if False else B("skip", 9, 9.1, 9, 9.1, 9, 9.1, WD)], mode="sub"),
                            box("gl", [r4(X-.07), 3.4, 0], [.2, 2.4, .008], WD_D, mode="seam", blend=.022, repeat=lin(1, 1, 9, 0, 0, .2))], mirror="x")]
    half_ = lambda nm, q: box(nm, R([X-.07, apex-.04+1.0/math.cos(math.radians(A)), 0]), [.6, 2.0, 6], "#9a7648", rotate=[q*A, 0, 0], mode="sub")
    gable = [grp("gables", [grp("g", [B("g", X-.12, X-.02, EV-.05, apex, -Z, Z, "#9a7648"), half_("a", 1), half_("b", -1)]),
                            box("gl", [r4(X-.07), 3.4, 0], [.2, 2.4, .008], WD_D, mode="seam", blend=.022, repeat=lin(1, 1, 9, 0, 0, .2))], mirror="x")]
    thatch = [slope("front", 1, apex+.12, X+.48, hz, A, 1), slope("back", -1, apex+.12, X+.48, hz, A, 2), rod("ridge", (-X-.46, apex+.19, 0), (X+.46, apex+.19, 0), .14, TH[1], round=.6)]
    ties = []
    for i, x in enumerate((-1.45, -.72, 0, .72, 1.45)):
        for q in (-1, 1):
            ties.append(rod(f"x{i}{q}", (x, apex-.02, q*.4), (x+.05*q, apex+.56, -q*.2), .04, WD_L, round=.3))
    about = ("Mass: a split-bamboo box on six posts with a floor on protruding joists and bearers. Cut: slat joints all round. Repeats: studs and three lashed rails on every side. Roof: two thick thatch slopes of three ragged tiers, a ridge roll, crossed pegs; boarded gables.")
    return about, tags("granary", ["bamboo granary", "raised granary", "grain store", "stilt store", "storehouse"], "ground", {"Wood": H_("log"), "Thatch": H_("thatch")}, setting=["farm", "home"]), \
        [L("Wood", [*wood, *gable, *ties], .85), L("Thatch", thatch, .97)]


@af("buildings/granary_pair")
def granary_pair():
    mud, th, st = [], [], []
    r = random.Random(4)
    for n, (cx, cz, R_, H, seed) in enumerate(((-1.28, 0, 1.2, 2.55, 3), (1.3, -.1, 1.04, 2.3, 7))):
        Y0 = .34
        prof = [[R_*.82, 0], [R_*.92, H*.12], [R_*.99, H*.3], [R_, H*.5], [R_*.96, H*.72], [R_*.86, H*.9], [R_*.74, H]]
        mud.append(lathe(f"pot{n}", [cx, Y0, cz], [R(p) for p in prof], TAN))
        for i in range(7):
            y = Y0+r.uniform(.4, H*.75); az = r.uniform(0, 360)
            mud.append(turn(f"l{n}_{i}", az, [ball("l", R([0, y, R_-.16]), R([r.uniform(.6, .9), r.uniform(.4, .7), .32]), r.choice((TAN, TAN_L)), blend=.07)], at=(cx, 0, cz)))
        for az, y in ((0 if n else 16, Y0+H*.45), (-68 if n == 0 else 66, Y0+H*.55)):
            mud.append(turn(f"win{n}{int(az)}", az, [box("frame", R([0, y, R_-.07]), [.44, .44, .2], TAN_D, round=.12), box("hole", R([0, y, R_]), [.27, .28, .6], DARK, mode="sub")], at=(cx, 0, cz)))
        st.append(grp(f"base{n}", [cyl("slab", [r4(cx), .28, r4(cz)], r4(R_*.86), .16, "#8a6b4a", round=.2),
                                   turn("kerb", 7, [grp("r", [box("k", R([0, .34, R_*.9]), [.3, .15, .24], "#a3825c", round=.45)], repeat=rad(int(R_*20), 0))], at=(cx, 0, cz)),
                                   turn("feet", 30, [grp("r", [ball("f", R([0, .11, R_*.74]), [.44, .27, .4], "#94734f")], repeat=rad(7, 0))], at=(cx, 0, cz))]))
        ye = Y0+H-.06; top = ye+R_*1.2
        ys = [ye, ye+R_*.3, ye+R_*.58, ye+R_*.85, top-.08]
        th.append(grp(f"roof{n}", [rthatch("t", ys, cone_r(ye, R_*1.02, top, .06), seed, out=.14, comb=.17, fr=.32), lathe("tip", [0, r4(top-.16), 0], [[.2, 0], [.09, .22], [.12, .34], [.05, .42], [.08, .52], [0, .6]], THD)], at=R([cx, 0, cz])))
    mud = [grp("pots", [*mud, *[turn(f"wc{n}_{k}", a, [B("h", -.135, .135, y-.14, y+.14, R_-.32, R_+.5, DARK)], at=(cx, 0, cz), mode="sub") for n, (cx, cz, R_, H) in enumerate(((-1.28, 0, 1.2, 2.55), (1.3, -.1, 1.04, 2.3)))
                                 for k, (a, y) in enumerate(((0 if n else 16, .34+H*.45), (-68 if n == 0 else 66, .34+H*.55)))]])]
    mud += [B("link", -.45, .5, .34, 2.0, -.45, .05, TAN, .3, blend=.08)]
    st += [B("linkbase", -.4, .4, .12, .36, -.42, .02, "#8a6b4a", .2)]
    about = ("Mass: two pot-bellied mud granaries of different size joined by a short wall, lumps blended into the plaster, on slabs carried by rounded stones with a kerb of small stones. Cut: small square windows in raised frames. Roofs: conical thatch in four ragged layers with knobbed tips.")
    return about, tags("granary", ["mud granaries", "twin granaries", "grain store", "round granary", "storehouse"], "ground", {"Mud": H_("mud"), "Stone": M("stone"), "Thatch": H_("thatch")}, setting=["farm", "home"]), \
        [L("Mud", mud, .97), L("Stone", st, .92), L("Thatch", th, .97)]


@af("buildings/tower_conical_stone")
def tower_conical_stone():
    H = 5.5; rf = lambda y: 2.05-.95*(y/H)**1.15
    st = [grp("shaft", [grp("courses", rings("c", 0, H, rf, 3, h=.24, stone=.44, odd=.9)), cyl("well", [0, H, 0], .72, 1.3, "#5b564c", mode="sub")])]
    r = random.Random(9)
    for i in range(15):
        a = 24*i+r.uniform(-4, 4); h = r.uniform(.1, .3) if i % 3 else .06
        st.append(turn(f"top{i}", a, [box("s", R([0, H+h/2-.06, .91]), R([.34, h+.1, .34]), r.choice(SG), round=.28)]))
    # low round buttress with a stair running up to it
    bx_, bz = 1.55, .85
    st.append(grp("buttress", rings("b", 0, 1.9, lambda y: .95-.08*y, 11, h=.235, stone=.4, depth=.4, odd=.7), at=[bx_, 0, bz]))
    st.append(grp("butcap", [cyl("c", [bx_, 1.92, bz], .82, .12, SG[2], round=.3), box("cj", [bx_, 1.92, bz], [.01, .3, 2], SGJ, mode="seam", blend=.026, repeat=lin(4, 1, 1, .4, 0, 0))]))
    for i in range(8):
        x = -.15+i*.25; y = (i+1)*.235
        st.append(B(f"fill{i}", x, x+.27, 0, y-.09, 1.6, 2.3, SG[1], .08))
        st.append(B(f"tread{i}", x-.05, x+.26, y-.1, y, 1.56, 2.38, ("#c9c1ae", "#b7af9d")[i % 2], .18))
    for k in range(1, 8):
        st.append(B(f"sbed{k}", -.3, 2.0, k*.235-.12, k*.235-.11, 2.2, 2.4, SGJ, mode="seam", blend=.03))
    st = [mirror_x(q) for q in st]
    about = ("Mass: a tapering round tower of dry stone courses, each its own turned ring with head joints, odd stones of other tones let in, an open top with uneven cap stones. Added: a low round stone buttress on the right with a flight of eight stone steps climbing to it.")
    return about, tags("tower", ["stone tower", "conical tower", "great enclosure tower", "zimbabwe tower", "dry stone tower"], "ground", {"Stone": H_("stone", condition=["weathered"])}, setting=["ruins", "town"]), \
        [L("Stone", st, .93)]


@af("buildings/enclosure_round")
def enclosure_round():
    H = 1.82; Ro = 3.35; T = .62; gap = .72
    rf = lambda y: Ro-.07*y
    courses_ = rings("c", 0, H, rf, 5, h=.23, stone=.45, depth=1.0, odd=.7)
    r = random.Random(12); inner = []
    for i in range(62):
        az = r.uniform(17, 343); j = r.randrange(8)
        inner.append(turn(f"in{i}", az, [box("s", R([0, (j+.5)*H/8, Ro-T+.08]), R([r.uniform(.3, .46), H/8-.035, .2]), r.choice(SG), round=.3)]))
    caps = []
    for i in range(42):
        a = 360*i/42+r.uniform(-1.5, 1.5)
        if abs((a+180) % 360-180) < 15: continue
        caps.append(turn(f"cap{i}", a, [box("s", R([0, H+.04, Ro-T/2-.07]), R([r.uniform(.4, .52), r.uniform(.14, .22), T+r.uniform(-.05, .06)]), r.choice(SG), round=.32, rotate=[0, r.uniform(-6, 6), 0])]))
    wall = [grp("ring", [grp("courses", courses_), cyl("bore", [0, H/2, 0], Ro-T-.07, H+1, "#6f6a5f", mode="sub"), B("gap", -gap, gap, -.5, H+1, 0, Ro+1, "#7d776a", mode="sub"),
                         box("inbeds", [0, H/2, 0], [8, .008, 8], SGJ, mode="seam", blend=.001, repeat=lin(1, 1, 1, 0, 0, 0))]), *inner, *caps]
    wall[0]["children"].pop()
    Ri = Ro-T-.07
    for j in range(1, 8):
        wall[0]["children"].insert(-1, cyl(f"ib{j}", [0, r4(j*H/8), 0], r4(Ri+.03), .032, SGJ, mode="sub"))
    for j in range(8):
        wall[0]["children"].insert(-1, turn(f"ih{j}", 7*j % 19, [box("s", [0, r4((j+.5)*H/8), r4(Ri)], [.02, r4(H/8), .07], SGJ, repeat=rad(42+j % 3*4, r4(Ri)))], mode="sub"))
    jz = math.sqrt((Ro-T/2-.06)**2-gap**2)
    for q in (-1, 1):
        for j in range(8):
            L_ = T+(.06 if j % 2 else -.02); wall.append(box(f"jamb{q}{j}", R([q*(gap+.17+(.03 if j % 2 else 0)), (j+.5)*H/8, jz+.01]), R([.36, H/8-.03, L_]), SG[(j+q) % 4], round=.28))
        wall.append(box(f"jambcap{q}", R([q*(gap+.2), H+.05, jz]), R([.5, .2, T+.08]), SG[2], round=.32, rotate=[0, q*12, 0]))
    about = ("Mass: a ring wall of dry stone courses, open to the front between squared jamb stones, stones standing proud inside and out, a row of thick cap stones.")
    return about, tags("enclosure", ["stone enclosure", "stone circle wall", "kraal", "round wall", "cattle pen"], "ground", {"Stone": H_("stone", condition=["weathered"])}, setting=["farm", "ruins"]), \
        [L("Stone", wall, .93)]


@af("buildings/terrace_stone_af")
def terrace_stone_af():
    st = [sblock("low", -1.1, 3.1, 0, 1.15, -1.6, 1.25, 21, .23, .48), sblock("mid", -3.1, 2.55, 0, 2.05, -1.6, .15, 22, .23, .48),
          sblock("back", -3.1, 1.4, 1.9, 3.0, -1.6, -.95, 23, .22, .46), sblock("left", -3.1, -1.05, 0, 1.55, 0, 1.0, 24, .22, .46)]
    st += [capstones("cap_back", -3.1, 1.4, 3.0, -1.62, -.93, 1), capstones("cap_mid", -1.0, 2.55, 2.02, -.22, .2, 2), capstones("cap_low", .9, 3.1, 1.13, .9, 1.3, 3),
           capstones("cap_left", -3.1, -1.05, 1.52, .62, 1.04, 4)]
    n = 7
    for i in range(n):
        x0 = -2.5+i*.47; y = (i+1)*1.15/n
        st.append(B(f"fill{i}", x0, x0+.5, 0, y-.11, 1.2, 1.9, SG[1], .08))
        st.append(B(f"tread{i}", x0-.07, x0+.47, y-.13, y, 1.16, 2.02, ("#c9c1ae", "#b7af9d")[i % 2], .18))
    st.append(grp("fillj", [*[B(f"f{i}", -2.5+i*.47, -2.0+i*.47, 0, (i+1)*1.15/n-.11, 1.84, 1.93, SG[i % 3], .1) for i in range(n)]]))
    for k in range(1, 5):
        st.append(B(f"sbed{k}", -2.6, .8, k*.23-.005, k*.23+.005, 1.8, 2.1, SGJ, mode="seam", blend=.03))
    st.append(sblock("landing", .78, 1.5, 0, 1.12, 1.15, 1.9, 25, .22, .4, .5))
    gr = []
    r = random.Random(2)
    for i, (x0, x1, y, z0, z1) in enumerate(((-3.0, 1.45, 2.05, -.98, .08), (1.35, 2.48, 2.05, -1.52, -.12), (-1.0, 3.02, 1.15, .14, .92), (-3.02, -1.1, 1.55, .12, .65))):
        gr.append(B(f"turf{i}", x0, x1, y-.02, y+.055, z0, z1, "#7d8044", .3))
        for k in range(int((x1-x0)*3)):
            gr.append(ball(f"tuft{i}_{k}", R([r.uniform(x0+.15, x1-.15), y+.04, r.uniform(z0+.12, z1-.12)]), R([r.uniform(.22, .4), .11, r.uniform(.2, .34)]), r.choice(("#8a8a4a", "#6f763c", "#94904f"))))
    about = ("Mass: three stepped stone terraces and a low left bastion, built in uneven courses with proud stones, a flight of seven stone steps running up along the front to a landing. Added: thick cap stones along the edges, grass on the flats.")
    return about, tags("terrace", ["stone terrace", "stepped terrace", "dry stone terrace", "zimbabwe ruins", "retaining wall"], "ground", {"Stone": H_("stone", condition=["mossy"]), "Grass": M("moss")}, setting=["farm", "ruins"]), \
        [L("Stone", [mirror_x(q) for q in st], .93), L("Grass", [mirror_x(q) for q in gr], 1.0)]


def pointed_merlons(n, xs, y, w, h, t, z, c, cc, axis="x"):
    """A merlon with a pointed head, repeated: square shank, turned square above."""
    out = []
    for i, x in enumerate(xs):
        k = [B("s", -w/2, w/2, 0, h*.68, -t/2, t/2, c, .06), grp("head", [box("d", R([0, h*.56, 0]), R([w*.72, w*.72, t]), cc, rotate=[0, 0, 45], round=.1), B("clip", -w, w, h*.56, h*2, -t, t, cc, mode="intersect")])]
        out.append(grp(f"{n}{i}", k, at=R([x, y, z])) if axis == "x" else turn(f"{n}{i}", 90, k, at=(z, y, x)))
    return grp(n, out)


@af("buildings/house_balcony_swahili")
def house_balcony_swahili():
    X, D, H = 2.75, 1.7, 6.0; zf = D
    pl = [B("body", -X, X, 0, H, -D, D, WH, .015), B("cornice", -X-.06, X+.06, H-.52, H-.38, -D-.06, D+.06, WH_L, .2), B("roof", -X+.28, X-.28, H-.3, H+1, -D+.28, D-.28, WH_D, mode="sub")]
    r = random.Random(3)
    for i in range(10):
        x = r.uniform(-X+.3, X-.3); y = r.uniform(.3, 1.4) if i < 6 else r.uniform(2, 5)
        pl.append(box(f"patch{i}", R([x, y, D]), R([r.uniform(.3, .8), r.uniform(.2, .5), .05]), WH_D, round=.8, mode="sub" if i % 2 else "add", blend=.02))
    def opening(n, x, y0, w, h, pointed, c=DARK):
        k = [B("o", x-w/2, x+w/2, y0, y0+h, D-.2, D+.4, c)]
        if pointed: k += [box("t", R([x, y0+h, D+.1]), R([w*.71, w*.71, .6]), c, rotate=[0, 0, 45])]
        return grp(n, k, mode="sub")
    ups = [-1.45, 0, 1.45]
    for i, x in enumerate(ups): pl.append(opening(f"up{i}", x, 3.14, .74, 1.45, True))
    for x in (-1.55, 1.55): pl.append(opening(f"win{int(x)}", x, 1.02, .74, 1.15, False))
    pl.append(opening("door", 0, .42, 1.0, 1.9, False))
    pl.append(grp("side_wins", [B("o", X-.2, X+.4, 3.5, 4.4, -.75, -.25, DARK, repeat=None)] if False else [B("a", X-.2, X+.4, 3.5, 4.4, -.75, -.25, DARK), B("b", X-.2, X+.4, 1.2, 2.0, .2, .7, DARK)], mirror="x", mode="sub"))
    pl.append(grp("back_wins", [B("a", -1.6, -1.0, 3.5, 4.5, -D-.4, -D+.2, DARK), B("b", 1.0, 1.6, 3.5, 4.5, -D-.4, -D+.2, DARK), B("c", -.3, .3, 1.1, 2.0, -D-.4, -D+.2, DARK)], mode="sub"))
    pl.append(B("panel", -1.0, 1.0, H-.34, H-.08, D-.04, D+.2, WH_D, mode="sub"))
    merl = [pointed_merlons("mf", [-2.45+.445*i for i in range(12)], H-.02, .3, .5, .26, D-.13, WH_L, WH_L),
            pointed_merlons("mb", [-2.45+.445*i for i in range(12)], H-.02, .3, .5, .26, -D+.13, WH_L, WH_L),
            grp("sides", [pointed_merlons("ms", [-1.1+.44*i for i in range(6)], H-.02, .3, .5, .26, X-.13, WH_L, WH_L, "z")], mirror="x")]
    wood, shut = [], []
    for i, x in enumerate(ups):
        wood.append(grp(f"sh{i}", [B("l", x-.4, x+.4, 3.14, 5.02, D-.17, D-.09, WD_D), box("seam", R([x, 4, D-.09]), [.008, 2.2, .06], "#2e1d12", mode="seam", blend=.018, repeat=lin(4, 1, 1, .17, 0, 0)),
                                   grp("shape", [B("a", x-.37, x+.37, 3.1, 4.59, D-1, D+1, WD_D), box("t", R([x, 4.59, D-.1]), [.525, .525, 1], WD_D, rotate=[0, 0, 45])], mode="intersect")]))
        wood.append(grp(f"fr{i}", [B("jamb", x+.36, x+.45, 3.14, 4.62, D-.03, D+.07, WD), ]))
        wood.append(B(f"jambl{i}", x-.45, x-.36, 3.14, 4.62, D-.03, D+.07, WD))
    for x in (-1.55, 1.55):
        wood.append(grp(f"w{int(x)}", [B("f", x-.45, x+.45, .95, 2.25, D-.06, D+.06, WD), B("h", x-.33, x+.33, 1.08, 2.12, D-1, D+1, WD, mode="sub")]))
        wood.append(grp(f"wg{int(x)}", [B("v", x-.03, x+.03, 1.05, 2.15, D-.08, D+.02, WD_L), B("h", x-.36, x+.36, 1.58, 1.64, D-.08, D+.02, WD_L), B("back", x-.36, x+.36, 1.05, 2.15, D-.19, D-.11, WD_D),
                                         box("sl", R([x, 1.6, D-.11]), [.008, 1.2, .05], "#2e1d12", mode="seam", blend=.016, repeat=lin(5, 1, 1, .13, 0, 0))]))
    wood.append(grp("dframe", [B("f", -.64, .64, .42, 2.5, D-.06, D+.09, WD), B("h", -.49, .49, 0, 2.32, D-1, D+1, WD, mode="sub")]))
    wood.append(B("dlintel", -.74, .74, 2.46, 2.62, D-.05, D+.12, WD_L, .1))
    # balcony
    zo = D+.72
    wood += [B("deck", -2.32, 2.32, 2.92, 3.08, D-.1, zo+.08, WD_L, .06), B("fascia", -2.36, 2.36, 2.8, 2.94, zo-.1, zo+.1, WD_D, .08),
             grp("brackets", [B("arm", -.075, .075, 2.66, 2.93, D-.05, zo-.04, WD_D), B("knee", -.075, .075, 2.42, 2.68, D-.05, D+.3, WD_D, .25)], repeat=lin(4, 1, 1, 1.45, 0, 0)),
             cyl("posts", [0, 4.14, r4(zo-.03)], .065, 2.14, WD, repeat=lin(4, 1, 1, 1.45, 0, 0)),
             B("rail", -2.24, 2.24, 3.86, 3.98, zo-.09, zo+.04, WD_L, .2), B("rail_lo", -2.24, 2.24, 3.17, 3.25, zo-.07, zo+.02, WD),
             box("balusters", [0, 3.54, r4(zo-.025)], [.055, .66, .055], WD, repeat=lin(27, 1, 1, .165, 0, 0)),
             grp("siderail", [B("r", 2.14, 2.24, 3.86, 3.98, D-.05, zo, WD_L), box("sb", [2.19, 3.54, r4(D+.35)], [.055, .66, .055], WD, repeat=lin(1, 1, 3, 0, 0, .19)), B("lo", 2.15, 2.23, 3.17, 3.25, D-.05, zo, WD)], mirror="x"),
             B("beam", -2.3, 2.3, 5.1, 5.24, zo-.12, zo+.06, WD_D, .1), B("wallplate", -2.3, 2.3, 5.45, 5.6, D-.05, D+.1, WD_D)]
    A = 24
    tile = [grp("roof", [box("slab", [0, 0, 0], [4.8, .09, 1.2], "#9a5c3c"), cyl("ribs", [0, .06, .0], .058, 1.22, "#ad6c46", axis="z", repeat=lin(24, 1, 1, .198, 0, 0)),
                         box("rows", [0, .08, 0], [5, .2, .008], "#6c3c26", mode="seam", blend=.02, repeat=lin(1, 1, 4, 0, 0, .27))], at=[0, r4(5.42), r4(D+.45)], rotate=[A, 0, 0]),
            B("ridge", -2.45, 2.45, 5.58, 5.74, D-.06, D+.14, "#8a5034", .4)]
    door = [grp("dl", [B("leaf", -.49, .49, .42, 2.32, D-.16, D-.07, WD), box("mid", [0, 1.4, r4(D-.07)], [.012, 2.3, .06], "#2e1d12", mode="seam", blend=.022)]),
            grp("boss", [box("b", [.24, 1.0, r4(D-.065)], [.3, .5, .04], WD_L, round=.1, repeat=lin(1, 2, 1, 0, .72, 0))], mirror="x"),
            grp("knobs", [ball("k", [.09, 1.35, r4(D-.04)], [.08, .08, .08], "#4a4c4f")], mirror="x")]
    base = [B("step1", -.75, .75, 0, .22, D-.1, D+.62, "#c4b495", .12), B("step2", -.65, .65, .2, .43, D-.1, D+.34, "#cfc0a2", .12),
            grp("plinth", [B("p", .72, X+.05, 0, .4, -D-.05, D+.05, "#c4b495", .1)], mirror="x"), B("plinth_back", -.8, .8, 0, .4, -D-.05, D-.3, "#c4b495", .1)]
    about = ("Mass: a plain white two-storey town house with a parapet of pointed merlons. Cut: three pointed doorways above, two windows and the door below, a sunk panel, patches of broken plaster. Added: a wooden balcony on brackets with posts, rails and balusters under a tiled pent roof, shutters, window grilles, a carved plank door on two steps.")
    return about, tags("house", ["swahili house", "town house", "balcony house", "stone town house", "coastal house"], "ground", {"Plaster": H_("plaster", condition=["cracked"]), "Wood": M("teak"), "Tile": M("roof_tile"), "Stone": M("limestone"), "Wood_door": M("teak", finish=["carved"])}, parts=hinge(["Wood_door"], -.49, D-.11), setting=["home", "town"]), \
        [L("Plaster", [grp("house", pl), *merl], .92), L("Wood", wood, .75), L("Tile", tile, .7), L("Stone", base, .9), L("Wood_door", door, .7)]


@af("walls/wall_plaster_merlons")
def wall_plaster_merlons():
    TOP = 2.6; r = random.Random(6); ST_, J = "#bfa27b", "#7c6244"
    core = [B("core", -1.5, 1.5, 0, TOP-.3, -.225, .225, ST_)]
    for j in range(8):
        y = j*.19
        if j: core.append(B(f"bed{j}", -1.6, 1.6, y-.004, y+.004, -.4, .4, J, mode="seam", blend=.028))
        core.append(box(f"h{j}", R([(.17 if j % 2 else 0)+r.uniform(-.04, .04), y+.095, 0]), [.008, .19, .7], J, mode="seam", blend=.028, repeat=lin(8, 1, 1, .375, 0, 0)))
    core.append(B("ends", -1.5, 1.5, -1, 4, -1, 1, ST_, mode="intersect"))
    pl = [B("skin", -1.5, 1.5, .52, TOP, -.25, .25, WH)]
    for i in range(30):
        x = -1.45+i*.1+r.uniform(-.04, .04); h = .16+.34*max(0, math.sin(x*2.3+1.1))+.22*max(0, math.sin(x*4.7))+r.uniform(-.06, .08)
        pl.append(box(f"bare{i}", R([x, .48+h*.5, 0]), R([r.uniform(.11, .2), h, .9]), WH_D, mode="sub", rotate=[0, 0, r4(r.uniform(-24, 24))]))
    for i, (x, y, w, h) in enumerate(((-.9, 1.55, .42, .22), (.35, 1.3, .5, .2), (1.08, 1.8, .3, .18))):
        for q, sg in enumerate((1, -1)):
            pl.append(grp(f"flake{i}_{q}", [box("a", R([x, y, sg*.29]), R([w, h, .11]), WH_D, rotate=[0, 0, 9]), box("b", R([x+w*.3, y-h*.5, sg*.29]), R([w*.55, h*.8, .11]), WH_D, rotate=[0, 0, -28]),
                                            box("c", R([x-w*.35, y+h*.3, sg*.29]), R([w*.4, h*.9, .11]), WH_D, rotate=[0, 0, 38])], mode="sub"))
    pl += [box("slits", [0, 1.98, 0], [.085, .34, .8], "#2e2116", mode="sub", repeat=lin(5, 1, 1, .6, 0, 0)),
           B("string", -1.5, 1.5, TOP-.06, TOP+.08, -.29, .29, WH_L, .1),
           B("ends", -1.5, 1.5, -1, 4, -1, 1, WH, mode="intersect")]
    merl = [grp("merlons", [B("s", -.18, .18, 0, .34, -.22, .22, WH_L, .08), cyl("h", [0, .32, 0], .18, .44, WH_L, axis="z", round=.15), box("t", [0, .47, 0], [.12, .12, .44], WH_L, rotate=[0, 0, 45])],
                at=[0, TOP+.06, 0], repeat=lin(6, 1, 1, .5, 0, 0))]
    about = ("Mass: a coral rubble core in small courses, .45 thick, under a white plaster skin .5 thick. Cut: the plaster has broken away along the foot in an uneven line and in flakes, showing the stonework; five arrow slits. Added: a string course and six round-headed merlons at .5 m pitch, so copies 3 m apart continue. Ends flat and square.")
    return about, tags("wall", ["plaster wall", "white wall", "fort wall", "crenellated wall", "swahili wall"], "ground", {"Stone": M("limestone"), "Plaster": M("plaster", condition=["cracked"])}, sockets=walls(), setting=["town", "castle"]), \
        [L("Stone", core, .93), L("Plaster", [grp("skin", pl), *merl], .92)]


def arcade(P, D_, T, spring, top, fx, hw, sx, shw, c, cl, cd, k=.4, back=True, floor=None):
    """A flat-roofed block, hollow, with pointed arches cut through: fx = front arch centres (width 2*hw), sx = side arch centres."""
    X = P
    m = [B("mass", -X, X, 0, top, -D_, D_, c, .02), B("room", -X+T, X-T, -.5, top-.5, -D_+T, D_-T, cd, mode="sub"), B("rooftop", -X+.22, X-.22, top-.2, top+1, -D_+.22, D_-.22, cl, mode="sub")]
    for i, x in enumerate(fx):
        cut = pa_cut(f"fa{i}", x, hw, -.5, spring, cd, depth=(2*D_+1) if back else 1.0, k=k, at_other=0 if back else D_)
        m.append(cut)
    for i, z in enumerate(sx): m.append(pa_cut(f"sa{i}", z, shw, -.5, spring, cd, depth=2*X+1, k=k, axis="x"))
    return m


@af("buildings/arcade_white")
def arcade_white():
    X, D, spring, top = 3.0, 1.75, 2.15, 3.95
    fx = [-1.82, 0, 1.82]; hw = .74; sx = [-.76, .76]; shw = .6
    m = arcade(X, D, .36, spring, top, fx, hw, sx, shw, WH, WH_L, WH_D, k=.3)
    trim = [B("cornice", -X-.09, X+.09, 3.45, 3.6, -D-.09, D+.09, WH_L, .2), B("cbore", -X+.2, X-.2, 3.2, 3.8, -D+.2, D-.2, WH_D, mode="sub")]
    piers = [(x, z) for x in (-2.82, -.91, .91, 2.82) for z in (-D+.18, D-.18)]+[(x, 0) for x in (-2.82, 2.82)]
    caps = []
    for i, (x, z) in enumerate(piers):
        caps.append(grp(f"cap{i}", [B("neck", -.24, .24, spring-.2, spring-.12, -.24, .24, WH_L, .2), B("abacus", -.25, .25, spring-.07, spring+.07, -.25, .25, WH_L, .15),
                                    B("base", -.25, .25, .16, .42, -.25, .25, WH_L, .12)], at=[x, 0, z]))
    pan = []
    for i, x in enumerate(fx):
        pan.append(grp(f"pan{i}", [B("o", x-.86, x+.86, spring+.1, 3.36, D-.035, D+.3, WH_D)], mode="sub"))
        pan.append(grp(f"panb{i}", [B("o", x-.86, x+.86, spring+.1, 3.36, -D-.3, -D+.035, WH_D)], mode="sub"))
    for i, x in enumerate(fx): pan.append(pa_cut(f"fre{i}", x, hw, -.5, spring, WH_D, depth=2*D+1, k=.3))
    rim = [grp("rimposts", [B("p", X-.24, X+.03, top-.1, top+.16, D-.24, D+.03, WH_L, .2)], mirror="xz")]
    floor = [B("floor", -X-.2, X+.2, 0, .18, -D-.2, D+.2, "#c9b99a", .05), B("fj", -.01, .01, .1, .3, -3, 3, "#8f8268", mode="seam", blend=.024, repeat=lin(8, 1, 1, .78, 0, 0)),
             B("fj2", -4, 4, .1, .3, -.01, .01, "#8f8268", mode="seam", blend=.024, repeat=lin(1, 1, 5, 0, 0, .74))]
    about = ("Mass: a flat-roofed white pavilion, hollow. Cut: three pointed arches through front and back, two through each side, sunk spandrel panels, the roof sunk inside a parapet. Added: bases, neck rings and abaci on every pier, a cornice, corner blocks, a paved floor slab.")
    return about, tags("arcade", ["white arcade", "pavilion", "loggia", "market arcade", "swahili arcade"], "ground", {"Plaster": H_("plaster"), "Stone": M("limestone")}, setting=["town", "market"]), \
        [L("Plaster", [grp("block", [*m, *pan]), grp("cornice", trim), *caps, *rim], .9), L("Stone", floor, .9)]


# ================================================================ PART 2
@af("buildings/hut_beehive_grass")
def hut_beehive_grass():
    Rr, H = 2.22, 3.15
    rf = lambda y: Rr*math.sqrt(max(0, 1-(y/H)**2))*.96+.02 if y < H else .02
    ys = [.02, .36, .68, .99, 1.28, 1.56, 1.83, 2.08, 2.31, 2.52, 2.71, 2.88, 3.03]
    dome = rthatch("t", ys, rf, 2, out=.09, comb=.15, fr=.22, flare=10)
    dw, dh = .66, 1.06
    cut = lambda c: grp("door_cut", [B("o", -dw, dw, -.5, dh, .6, 3.6, c), cyl("top", [0, dh, 2.1], dw, 3.0, c, axis="z")], mode="sub")
    inner = lathe("inside", [0, -.1, 0], [R([rf(0)-.42, 0]), R([rf(1.0)-.42, 1.1]), R([rf(2.0)-.4, 2.1]), [0, 2.75]], "#4a3820", mode="sub")
    def arch(n, z, ro, ri, c): return grp(n, [cyl("o", [0, dh, z], ro, .3, c, axis="z"), cyl("i", [0, dh, z], ri, 1, c, axis="z", mode="sub"), B("half", -2, 2, dh, 4, z-1, z+1, c, mode="intersect")])
    zf = rf(1.05)+.02
    rim = [arch("rim", zf, dw+.2, dw, "#b89a5e"), grp("jambs", [B("j", dw, dw+.2, 0, dh, zf-.15, zf+.15, "#b89a5e", .3)], mirror="x"),
           arch("rim2", zf+.08, dw+.11, dw+.02, "#d0b478"),
           grp("porch_sides", [B("p", dw, dw+.16, 0, dh, zf-.6, zf, "#a3864e", .2)], mirror="x"),
           box("ties", [0, dh, r4(zf+.12)], [.04, 1, .12], THD, mode="seam", blend=.001) if False else grp("ties", [B("t", dw-.01, dw+.22, .18, .25, zf-.17, zf+.17, "#8a6e40", .3, repeat=lin(1, 4, 1, 0, .27, 0))], mirror="x")]
    tip = [lathe("knot", [0, 3.02, 0], [[.34, 0], [.2, .16], [.13, .26], [.17, .34], [.15, .5], [0, .54]], TH[2]), cyl("band", [0, 3.29, 0], .2, .08, THD, round=.5)]
    about = ("Mass: one dome of grass thatch in twelve overlapping courses, each combed and hung with a ragged edge, hollow. Cut: an arched doorway. Added: a bound arched rim of rolled grass with ties, a top knot.")
    return about, tags("hut", ["grass hut", "beehive hut", "zulu hut", "thatched hut", "round hut"], "ground", {"Thatch": H_("thatch")}, setting=["home"]), \
        [L("Thatch", [grp("dome", [dome, cut("#5b4526"), inner]), *rim, *tip], .97)]


@af("buildings/hut_veranda")
def hut_veranda():
    RW, F = 1.95, .36; G, GD, RED = "#9c8468", "#7c684f", "#a4563a"; CL = "#c29069"
    dw, dh = .9, 1.85
    door_cut = lambda c: grp("door_cut", [B("o", -dw/2-.02, dw/2+.02, F, F+dh, 1.55, 3, c)], mode="sub")
    def wins(c, d=.25):
        return [turn(f"wincut{int(a)}", a, [B("o", -.2, .2, 1.3, 1.85, RW-d, RW+.5, c)], mode="sub") for a in (-48, 48, 180)]
    mud = [grp("drum", [cyl("w", [0, 1.45, 0], RW, 2.3, G), door_cut(GD), *wins(DARK)])]
    r = random.Random(2)
    red = [grp("band", [cyl("o", [0, .72, 0], RW+.035, .76, RED), cyl("i", [0, .72, 0], RW-.08, 1.2, RED, mode="sub"), door_cut(RED)])]
    base = [grp("deck", [lathe("p", [0, 0, 0], [[3.02, 0], [3.08, .1], [3.06, .28], [2.98, F]], CL),
                         box("seg", [0, .3, 0], [.012, .4, .7], E_D, mode="seam", blend=.026, repeat=rad(22, 2.9))]),
            B("step1", -.7, .7, 0, .24, 2.8, 3.38, CL, .15), B("step2", -.55, .55, 0, .12, 3.2, 3.68, TAN_D, .2)]
    wood = []
    for i in range(12):
        a = 15+30*i
        wood.append(turn(f"post{i}", a, [cyl("p", [0, 1.38, 2.72], .085, 2.08, WD, cone=.12), cyl("foot", [0, F+.08, 2.72], .13, .18, WD_D, round=.3), cyl("head", [0, 2.34, 2.72], .12, .14, WD_D, round=.3)]))
    wood.append(grp("plate", [cyl("o", [0, 2.45, 0], 2.8, .13, WD_D), cyl("i", [0, 2.45, 0], 2.64, .4, WD_D, mode="sub")]))
    wood.append(grp("rafters", [turn("q", 15, [grp("r", [rod("p", (0, 2.3, 1.85), (0, 2.5, 3.05), .06, WD_D)], repeat=rad(12, 0))])]))
    for a in (-48, 48, 180):
        wood.append(turn(f"win{int(a)}", a, [grp("f", [B("f", -.29, .29, 1.21, 1.94, RW-.09, RW+.07, WD), B("h", -.2, .2, 1.3, 1.85, RW-1, RW+1, WD, mode="sub")]),
                                             B("bar", -.03, .03, 1.28, 1.87, RW-.14, RW-.08, WD_D), B("bar2", -.21, .21, 1.55, 1.61, RW-.14, RW-.08, WD_D)]))
    wood.append(grp("dframe", [B("f", -dw/2-.13, dw/2+.13, F, F+dh+.13, 1.82, 2.02, WD_D), B("h", -dw/2, dw/2, F-.1, F+dh, 1, 3, WD_D, mode="sub")]))
    door = leaf("leaf", dw, dh, 1.86, y=F, planks=5)
    ys = [2.36, 2.76, 3.14, 3.5, 3.84, 4.16, 4.45, 4.74]
    rf = cone_r(2.36, 3.12, 4.86, .08)
    th = [grp("roof", [rthatch("t", ys, rf, 4, out=.15, comb=.19, fr=.34),
                       lathe("under", [0, 2.0, 0], [[3.05, 0], [2.6, .66], [1.6, 1.3], [0, 1.9]], THD, mode="sub")]),
          lathe("knot", [0, 4.72, 0], [[.26, 0], [.15, .2], [.19, .3], [.17, .48], [0, .52]], TH[2]), cyl("band", [0, 4.95, 0], .2, .07, THD, round=.4)]
    about = ("Mass: a round mud house with a red painted dado, on a wide round platform with two steps. Cut: a doorway and three small windows. Added: twelve turned posts with feet and heads, a ring beam and rafters, a conical thatch roof in seven ragged layers with a top knot, framed windows, a plank door.")
    return about, tags("house", ["round house", "veranda house", "rondavel", "thatched house", "round hut"], "ground", {"Mud": H_("mud"), "Plaster": H_("mud", finish=["painted"]), "Stone": H_("mud"), "Wood": M("log"), "Thatch": H_("thatch"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], -dw/2, 1.86), setting=["home"]), \
        [L("Mud", mud, .96), L("Plaster", red, .9), L("Stone", base, .93), L("Wood", wood, .82), L("Thatch", th, .97), L("Wood_door", door, .8)]


@af("buildings/house_oval_painted")
def house_oval_painted():
    e, Rw, H = 1.05, 1.78, 2.05; RED, RD, WHT = "#a9553a", "#83402c", "#e4d8bc"
    dx, dw, dh = .62, .9, 1.75
    door_cut = lambda c: grp("door_cut", [B("o", dx-dw/2, dx+dw/2, -.1, dh, Rw-.75, Rw+.5, c)], mode="sub")
    def stad(n, r, y0, y1, c): return grp(n, [B("m", -e, e, y0, y1, -r, r, c), grp("ends", [cyl("c", [e, (y0+y1)/2, 0], r, y1-y0, c)], mirror="x")])
    wall = [grp("wall", [stad("s", Rw, 0, H+.2, RED), stad("plinth", Rw+.06, 0, .48, RD), door_cut(DARK)]), B("sill", dx-.55, dx+.55, 0, .12, Rw-.1, Rw+.42, E, .2)]
    paint = []
    def teeth(n, y, h, w, pitch):
        # zigzag of two slanted bars, repeated along the flat sides and round the ends
        t = math.degrees(math.atan2(w/2, h)); ln = math.hypot(h, w/2)
        bars = lambda z: [box("a", R([-w/4, y, z]), R([.085, ln+.05, .05]), WHT, rotate=[0, 0, r4(-t)]), box("b", R([w/4, y, z]), R([.085, ln+.05, .05]), WHT, rotate=[0, 0, r4(t)])]
        out = []
        for q, x in enumerate((-.72, 0, .72)):
            out.append(grp(f"{n}b{q}", bars(Rw), at=[x, 0, 0]) if True else None)
            out[-1] = turn(f"{n}b{q}", 180, bars(Rw), at=(x, 0, 0))
            if not (x+w/2 > dx-dw/2-.05 and x-w/2 < dx+dw/2+.05): out.append(grp(f"{n}f{q}", bars(Rw), at=[x, 0, 0]))
        m = round(math.pi*Rw/pitch)
        for q, s in enumerate((1, -1)):
            for k in range(m):
                a = s*180*(k+.5)/m
                out.append(turn(f"{n}e{q}_{k}", a, bars(Rw), at=(s*e, 0, 0)))
        return out
    paint += teeth("z", 1.45, .56, .7, .72)
    for n_, y, th in (("hi", 1.82, .075), ("lo", 1.07, .075), ("base", .62, .05)):
        paint.append(grp(n_, [stad("o", Rw+.025, y-th/2, y+th/2, WHT), stad("i", Rw-.09, y-.2, y+.2, WHT), door_cut(WHT)]))
        paint[-1]["children"][1]["mode"] = "sub"
    paint.append(grp("dots", [grp("f", [box("d", [0, .66, r4(Rw)], [.14, .14, .05], WHT, rotate=[0, 0, 45], repeat=None)] if False else [box("d", [0, .66, r4(Rw)], [.13, .13, .05], WHT, rotate=[0, 0, 45])], at=[-.72, 0, 0], repeat=lin(7, 1, 1, .24, 0, 0))]))
    wood = [grp("frame", [B("f", dx-dw/2-.12, dx+dw/2+.12, 0, dh+.13, Rw-.16, Rw+.07, E_L), B("h", dx-dw/2+.02, dx+dw/2-.02, -.2, dh-.01, 0, 4, E_L, mode="sub")])]
    # hipped thatch: stadium tiers
    tiers = [(1.98, 2.36, 2.22, 1.86), (2.36, 2.72, 1.92, 1.52), (2.72, 3.08, 1.58, 1.16), (3.08, 3.4, 1.22, .8), (3.4, 3.7, .86, .42)]
    th = []
    r = random.Random(5)
    for i, (a, b, ra, rb) in enumerate(tiers):
        c = TH[i % 3]; h = b-a; ex = e
        ang = math.degrees(math.atan2(ra-rb, h+.12)); off = 1.0
        mid = [B("m", -ex, ex, a, b+.12, -ra, ra, c),
               grp("cut", [box("p", R([0, (a+b+.12)/2+off*math.sin(math.radians(ang)), (ra+rb)/2+off*math.cos(math.radians(ang))]), R([2*ex+.2, 2.0, 2.0]), c, rotate=[r4(-ang), 0, 0], mirror=None)] if False else
                          [box("p", R([0, (a+b+.12)/2+math.sin(math.radians(ang)), (ra+rb)/2+math.cos(math.radians(ang))]), R([2*ex+.3, 2.6, 2.0]), c, rotate=[r4(-ang), 0, 0])], mode="sub", mirror="z"),
               box("comb", R([r.uniform(-.05, .05), a+h/2, 0]), R([.008, h*1.3, 2*ra+.3]), THD, mode="sub" if False else "seam", blend=.022, repeat=lin(int(2*ex/.19), 1, 1, .19, 0, 0))]
        ends = grp("ends", [turn("t", 0, [lathe("l", [0, r4(a), 0], [R([ra-.06, -.02]), R([ra, .05]), R([(ra+rb)/2-.02, h*.55]), R([rb, h+.12])], c),
                                         box("ec", [0, r4(a+h*.45), 0], R([.008, h*1.2, .24]), THD, mode="seam", blend=.022, repeat=rad(int(2*math.pi*ra/.2), R([(ra+rb)/2])[0]))], at=(ex, 0, 0))], mirror="x")
        th += [grp(f"mid{i}", mid), ends]
        for q, s in enumerate((1, -1)):
            for k, (p, col) in enumerate(((.16, TH[(i+2) % 3]), (.23, TH[(i+1) % 3]))):
                th.append(box(f"fr{i}_{q}_{k}", R([r.uniform(-.03, .03), a-.04-.02*k, s*(ra-.02+.02*k)]), [.075, r4(r.uniform(.25, .33)), .05], col, cone=.6, rotate=[s*(162-8*k), 0, 0]))
                rep_(th[-1], nx=int(2*ex/p), sx=p)
        th.append(grp(f"lips{i}", [turn("l", 0, [lathe("lip", [0, r4(a), 0], [R([ra-.14, -.16]), R([ra+.02, -.09]), R([ra-.03, .05])], TH[(i+2) % 3]),
                                              box("slit", [0, r4(a-.15), 0], [.05, .22, .26], THD, mode="sub", repeat=rad(int(2*math.pi*ra/.17), R([ra-.04])[0]))], at=(ex, 0, 0))], mirror="x"))
    ridge = [B("ridge", -e-.2, e+.2, 3.66, 3.92, -.44, .44, TH[1], .7)]
    poles = [grp("poles", [rod("p", (-e-.35, 3.93, .3), (e+.35, 3.93, .3), .048, WD_L), rod("q", (-e-.35, 3.93, -.3), (e+.35, 3.93, -.3), .048, WD_L)])]
    poles += [rod(f"cross{i}", (x, 3.8, -.45), (x+.04, 4.06, .05), .042, WD) for i, x in enumerate((-1.15, -.42, .34, 1.1))]
    poles += [rod(f"cross_b{i}", (x, 3.8, .45), (x-.04, 4.06, -.05), .042, WD) for i, x in enumerate((-1.15, -.42, .34, 1.1))]
    about = ("Mass: a house with straight long walls and rounded ends in red earth on a darker plinth. Painted pattern: white zigzags between two bands and a row of diamonds, all the way round. Cut: an open doorway in a smooth surround. Roof: five hipped thatch layers following the oval, ragged eaves, a ridge with lashed poles.")
    return about, tags("house", ["oval house", "painted house", "thatched house", "hut", "village house"], "ground", {"Mud": H_("mud"), "Plaster": H_("plaster", finish=["painted"]), "Thatch": H_("thatch"), "Wood": M("log")}, setting=["home"]), \
        [L("Mud", [*wall, *wood], .95), L("Plaster", paint, .85), L("Thatch", [*th, *ridge], .97), L("Wood", poles, .85)]


@af("buildings/hut_stilts")
def hut_stilts():
    F, RW = 1.45, 1.42; RE_, RD_, RL = "#a88c60", "#6d5634", "#bda478"
    X, Z = 2.15, 1.85
    wood = [B("deck", -X, X, F-.11, F, -Z, Z, "#97774e"), box("planks", [0, F, 0], [.008, .1, 2*Z+.1], WD_D, mode="seam", blend=.022, repeat=lin(17, 1, 1, .25, 0, 0)),
            grp("edge", [B("e", -X-.04, X+.04, F-.16, F-.03, Z-.11, Z+.03, WD, .2)], mirror="z"), grp("edge_s", [B("e", X-.11, X+.03, F-.17, F-.04, -Z, Z, WD, .2)], mirror="x"),
            grp("bearers", [rod("b", (-X-.2, F-.22, 1.45), (X+.2, F-.22, 1.45), .09, WD_D)], mirror="z")]
    for i, x in enumerate((-1.85, -.55, .75, 1.9)):
        for q, z in enumerate((-1.45, 0, 1.45)):
            if q == 1 and i in (1, 2): continue
            wood.append(rod(f"post{i}{q}", (x, 0, z), (x, F-.1, z), .11, WD, round=.2))
    for i, (a, b) in enumerate((((-1.85, .15, 1.45), (-.55, 1.2, 1.45)), ((.75, 1.2, 1.45), (1.9, .15, 1.45)), ((-1.85, .15, -1.45), (-.55, 1.2, -1.45)), ((1.9, .15, -1.45), (.75, 1.2, -1.45)),
                                ((1.9, .15, 1.45), (1.9, 1.2, 0)), ((-1.85, .15, -1.45), (-1.85, 1.2, 0)))):
        wood.append(rod(f"brace{i}", a, b, .065, WD_D))
    az = 26; dw = .76; dh = 1.45
    door_cut = lambda c: turn("door_cut", az, [B("o", -dw/2, dw/2, F+.04, F+dh, .5, 2.4, c)], mode="sub")
    reeds = [grp("drum", [cyl("w", [0, F+.92, 0], RW, 1.86, RE_), box("slats", [0, F+.92, 0], [.008, 2, .2], RD_, mode="seam", blend=.03, repeat=rad(52, RW)), door_cut("#3c2c18"), cyl("in", [0, F+.95, 0], RW-.18, 1.7, "#3c2c18", mode="sub")]),
             grp("hoops", [grp(f"h{i}", [cyl("o", [0, y, 0], RW+.065, .09, RL, round=.5), cyl("i", [0, y, 0], RW-.06, .3, RL, mode="sub")]) for i, y in enumerate((F+.3, F+.46, F+1.2))]+[door_cut(RL)]),
             turn("jambs", az, [grp("j", [cyl("p", [dw/2+.04, F+dh/2, RW-.08], .07, dh+.1, RL)], mirror="x"), B("lintel", -dw/2-.12, dw/2+.12, F+dh, F+dh+.13, RW-.16, RW+.04, RL, .3)])]
    ys = [F+1.72, F+2.12, F+2.5, F+2.86, F+3.2, F+3.5]
    top = F+3.72
    th = [grp("roof", [rthatch("t", ys, cone_r(ys[0], 1.9, top, .1), 6, out=.15, comb=.17, fr=.36), lathe("under", [0, r4(F+1.4), 0], [[1.34, 0], [1.2, .5], [0, 1.4]], THD, mode="sub")]),
          lathe("knot", [0, r4(ys[-1]-.06), 0], [[.3, 0], [.15, .22], [.12, .34], [.2, .46], [.22, .58], [0, .6]], TH[1]),
          turn("crown", 0, [grp("r", [box("s", [0, r4(ys[-1]+.64), .15], [.07, .2, .07], THD, cone=.6, rotate=[25, 0, 0])], repeat=rad(8, 0))])]
    lx = 1.25; z0, z1 = 2.75, Z-.02
    lad = [grp("rails", [rod("r", (.42, .02, z0), (.42, F+.3, z1-.12), .07, WD_L)], mirror="x")]
    for i in range(5):
        u = (i+1)/6; lad.append(B(f"rung{i}", -.5, .5, u*F-.04, u*F+.04, z0+(z1-z0)*u-.11, z0+(z1-z0)*u+.11, WD_L, .2))
    ladder = [grp("ladder", lad, at=[lx, 0, 0])]
    about = ("Mass: a plank deck on ten stilts with braces and bearers, a round reed wall in close upright stalks bound by three hoops, hollow. Cut: a doorway facing front right. Roof: conical thatch in five ragged layers with a tied crown. Added: a ladder with five treads.")
    return about, tags("hut", ["stilt hut", "reed hut", "raised hut", "thatched hut", "house on stilts"], "ground", {"Wood": M("log"), "Rope": H_("wicker"), "Thatch": H_("thatch"), "Wood_ladder": M("log")}, parts={"ladder": {"layers": ["Wood_ladder"], "joint": "loose"}}, setting=["home"]), \
        [L("Wood", wood, .84), L("Rope", reeds, .9), L("Thatch", th, .97), L("Wood_ladder", ladder, .84)]


def vig(n, xs, y, z, c=PALM, out=.3, r=.07, mir=None):
    """Projecting beam ends on a +z face, with a little drip of mud under each."""
    return grp(n, [rod(f"v{i}", (x, y, z-.15), (x, y-.02, z+out), r, c, round=.2) for i, x in enumerate(xs)])


@af("buildings/house_stacked")
def house_stacked():
    blocks = [("tower", -1.9, .7, 0, 6.5, -2.6, -.2), ("mid_l", -3.2, -.7, 0, 4.4, -2.0, .9), ("mid_r", .2, 2.5, 0, 4.9, -2.2, .5),
              ("low_r", 1.0, 3.3, 0, 2.7, -.6, 2.0), ("low_f", -1.8, .7, 0, 2.15, .2, 2.45), ("low_b", -3.2, -1.2, 0, 2.9, -2.7, -1.2)]
    mud, rims, wood, plinth = [], [], [], []
    for i, (n, x0, x1, y0, y1, z0, z1) in enumerate(blocks):
        mud.append(B(n, x0, x1, y0, y1, z0, z1, (E, "#c98e62", "#d49f72")[i % 3], .02))
        plinth.append(plinth_rocks(f"pl{i}", x0-.07, x1+.07, 0, .42, z0-.07, z1+.07, 30+i, "#b87d54"))
        for k, (px, pz) in enumerate(((x0+.13, z0+.13), (x1-.13, z0+.13), (x0+.13, z1-.13), (x1-.13, z1-.13))):
            rims.append(box(f"{n}_knob{k}", R([px, y1+.26, pz]), [.22, .26, .22], E_L, round=.45))
    for i, (n, x0, x1, y0, y1, z0, z1) in enumerate(blocks):
        mud.append(grp(f"{n}_rim", [B("o", x0, x1, y1-.05, y1+.24, z0, z1, E_L, .12), B("i", x0+.2, x1-.2, y1-.2, y1+1, z0+.2, z1-.2, E_D, mode="sub")]))
    # windows and doors: (face z, x, y, w, h)
    wins = [(-.2, -1.35, 5.35, .26, .48), (-.2, -.45, 5.35, .26, .48), (.9, -2.75, 3.1, .3, .52), (.9, -1.55, 3.1, .3, .52), (.5, 1.75, 3.7, .3, .52),
            (2.0, 1.6, 1.25, .28, .48), (2.0, 2.2, 1.25, .28, .48), (2.0, 2.8, 1.25, .28, .48), (2.45, -1.2, .95, .26, .34), (2.45, -.1, .95, .26, .34), (.5, .95, 3.0, .62, 1.3), (2.45, .35, 1.2, .2, .24)]
    cuts, frames = [], []
    for i, (z, x, y, w, h) in enumerate(wins):
        cuts.append(B(f"w{i}", x-w/2, x+w/2, y, y+h, z-.22, z+.3, DARK, mode="sub"))
        wood.append(B(f"lin{i}", x-w/2-.09, x+w/2+.09, y+h-.01, y+h+.09, z-.08, z+.07, WD_D, .1))
    side = [(-3.2, -.2, 3.0), (-3.2, -1.2, 1.5), (3.3, .8, 1.4)]
    for i, (x, z, y) in enumerate(side):
        cuts.append(B(f"sw{i}", x-.25, x+.25, y, y+.46, z-.14, z+.14, DARK, mode="sub"))
        wood.append(B(f"slin{i}", x-.07, x+.07, y+.45, y+.55, z-.22, z+.22, WD_D, .1))
    wood += [vig("v_tower", [-1.5, -.9, -.3, .3], 6.05, -.2), vig("v_midl", [-2.85, -2.25, -1.65, -1.1], 3.95, .9), vig("v_midr", [.75, 1.4, 2.05], 4.45, .5),
             vig("v_lowr", [1.4, 2.0, 2.6, 3.0], 2.22, 2.0),
             grp("v_side", [turn("t", -90, [vig("s", [-1.4, -.6, .2], 3.95, 3.2)])])]
    wood += [grp("door", [B("l", .66, 1.24, 3.0, 4.3, .3, .37, WD), box("s", [.95, 3.6, .37], [.008, 1.6, .05], WD_D, mode="seam", blend=.018, repeat=lin(3, 1, 1, .15, 0, 0))])]
    door = leaf("leaf", .7, 1.45, 2.33, x=-.7, y=.1)
    cuts.append(B("maindoor", -1.06, -.34, .08, 1.55, 2.2, 2.8, DARK, mode="sub"))
    wood.append(B("mainlintel", -1.2, -.2, 1.55, 1.7, 2.38, 2.53, WD_D, .1))
    lumps_ = []
    r = random.Random(8)
    for i, (x0, x1, z, top) in enumerate(((-1.7, .5, 2.45, 2.0), (1.2, 3.1, 2.0, 2.4), (-3.0, -1.9, .9, 4.0), (.9, 2.3, .5, 4.6), (-1.6, .5, -.2, 6.0))):
        for k in range(3):
            lumps_.append(ball(f"l{i}_{k}", R([r.uniform(x0, x1), r.uniform(max(.7, top-2.0), top-.25), z-.06]), R([r.uniform(.5, .9), r.uniform(.35, .65), .16]), E, blend=.06))
    body = grp("body", [*mud, *lumps_, *cuts])
    about = ("Mass: six flat-roofed earth blocks of different heights stacked against one another, each with a sunk roof inside a parapet and corner knobs, on a rough stone footing. Cut: small windows, a roof-terrace door and a street door. Repeats: rows of projecting beam ends under the parapets, wooden lintels.")
    return about, tags("house", ["earth houses", "mud brick houses", "stacked houses", "kasbah house", "village block"], "ground", {"Mud": H_("mud"), "Stone": H_("adobe"), "Wood": M("log"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], -1.05, 2.33), setting=["home", "town"]), \
        [L("Mud", [body, *rims], .96), L("Stone", plinth, .95), L("Wood", wood, .85), L("Wood_door", door, .8)]


def sq_merlons(n, xs, y, z, w, h, t, c, axis="x"):
    out = [B(f"m{i}", x-w/2, x+w/2, y-.05, y+h, z-t/2, z+t/2, c, .2) if axis == "x" else B(f"m{i}", z-t/2, z+t/2, y-.05, y+h, x-w/2, x+w/2, c, .2) for i, x in enumerate(xs)]
    return grp(n, out)


@af("walls/wall_kasbah")
def wall_kasbah():
    X, TW, WH_, TH_ = 3.0, 1.3, 3.55, 4.85
    wall = [B("curtain", -X+1.0, X-1.0, 0, WH_, -.3, .3, E, .02), B("string", -X+1.0, X-1.0, WH_-.45, WH_-.34, -.36, .36, E_L, .2)]
    wall += lumpy("lu", 4, -1.6, 1.6, .9, 2.4, .3, E, 4, size=(.9, .7))
    slits = [grp("slits", [box("s", [0, 2.35, 0], [.11, .42, 1.2], DARK, repeat=lin(5, 1, 1, .66, 0, 0)), box("d", [0, 2.95, 0], [.1, .1, 1.2], E_D, rotate=[0, 0, 45], mode="sub", repeat=lin(15, 1, 1, .24, 0, 0))], mode="sub")]
    a = math.degrees(math.atan2(.17, TH_)); 
    def tower(q):
        x0, x1 = X-TW, X
        t = [B("shaft", x0, x1, 0, TH_, -.62, .62, E, .02),
             grp("bz", [box("c", R([(x0+x1)/2, TH_/2+1.0*.035, .62-.085+1.0]), [r4(TW+.6), r4(TH_+1.0), 2.0], E, rotate=[r4(-a), 0, 0])], mode="sub"),
             grp("bz2", [box("c", R([(x0+x1)/2, TH_/2+1.0*.035, -.62+.085-1.0]), [r4(TW+.6), r4(TH_+1.0), 2.0], E, rotate=[r4(a), 0, 0])], mode="sub"),
             grp("bx", [box("c", R([x0+.085-1.0, TH_/2+.035, 0]), [2.0, r4(TH_+1.0), 2.0], E, rotate=[0, 0, r4(-a)])], mode="sub")]
        head = [B("string", x0+.08, x1, TH_-.55, TH_-.42, -.57, .57, E_L, .2),
                grp("top", [B("o", x0+.12, x1, TH_-.1, TH_+.14, -.52, .52, E), B("i", x0+.34, x1-.22, TH_-.3, TH_+1, -.3, .3, E_D, mode="sub")]),
                sq_merlons("mf", [x0+.24, x0+.71, x1-.12], TH_+.14, .41, .24, .3, .22, E_L),
                sq_merlons("mb", [x0+.24, x0+.71, x1-.12], TH_+.14, -.41, .24, .3, .22, E_L),
                sq_merlons("ml", [0], TH_+.14, x0+.23, .26, .3, .22, E_L, "z"), sq_merlons("mr", [0], TH_+.14, x1-.11, .26, .3, .22, E_L, "z"),
                grp("win", [box("s", R([(x0+x1)/2, 3.55, 0]), [.14, .42, 2], DARK)], mode="sub"),
                grp("win2", [box("s", R([(x0+x1)/2, 3.95, 0]), [.1, .24, 2], DARK, repeat=lin(2, 1, 1, .44, 0, 0))], mode="sub")]
        g = grp("tw", [grp("shaft_g", t), *head])
        return g
    towers = [grp("towers", [tower(1)], mirror="x")]
    mer = sq_merlons("cm", [-1.32+.66*i for i in range(5)], WH_, 0, .36, .36, .5, E_L)
    caps = grp("mcaps", [box("c", [0, r4(WH_+.36), 0], [.24, .12, .44], E_L, round=.8, repeat=lin(5, 1, 1, .66, 0, 0))])
    body = grp("curtain_g", [*wall, *slits])
    plinth = [plinth_rocks("pw", -X+1.1, X-1.1, 0, .5, -.38, .38, 3, "#b87d54"), grp("pt", [plinth_rocks("p", X-TW-.08, X, 0, .56, -.7, .7, 5, "#b87d54")], mirror="x")]
    ends = lambda c: B("ends", -X, X, -1, 8, -2, 2, c, mode="intersect")
    about = ("Mass: a high curtain wall .6 thick between two half-square towers battered on their inner, front and back faces, flat and square at x +-3 so that copies in a row make whole towers. Cut: arrow slits, a row of little diamond holes, tower windows. Added: string courses, parapets, square merlons, a rough stone footing.")
    return about, tags("wall", ["kasbah wall", "city wall", "fortress wall", "earth wall with towers", "ramparts"], "ground", {"Mud": H_("adobe"), "Stone": M("adobe")}, sockets=walls(X), setting=["town", "fortress"]), \
        [L("Mud", [grp("all", [body, *towers, mer, caps, ends(E)])], .96), L("Stone", [grp("s", [*plinth, ends("#b87d54")])], .95)]


@af("buildings/arcade_earth")
def arcade_earth():
    X, D = 3.0, 1.6; H = 2.75
    floor = [B("floor", -X-.15, X+.15, 0, .24, -D-.1, D+.2, TAN, .04), B("fj", -.01, .01, .1, .4, -3, 3, E_D, mode="seam", blend=.024, repeat=lin(9, 1, 1, .7, 0, 0)), B("fj2", -4, 4, .1, .4, -.01, .01, E_D, mode="seam", blend=.024, repeat=lin(1, 1, 5, 0, 0, .7))]
    back = [B("back", -X+.05, X-.05, .2, 3.35, -D, -D+.42, E, .02), grp("sides", [B("s", X-.45, X-.05, .2, 3.35, -D+.3, -.55, E, .03)], mirror="x"),
            *lumpy("lu", 6, -2.5, 2.5, .7, 2.6, 0, E, 4, both=False, size=(1.0, .8)),
            B("niche", .15, 1.25, .2, 2.35, -D+.18, -D+1.0, E_D, mode="sub"), grp("niches", [box("n", [-1.55, 1.55, r4(-D+.42)], [.4, .55, .3], E_D, mode="sub")]),
            B("frame", .05, 1.35, 2.35, 2.55, -D+.3, -D+.5, E_L, .15)]
    for q, c in enumerate(back):
        if c["name"].startswith("lu"): c["at"][2] = r4(-D+.37)
    cols = []
    for i, x in enumerate((-2.62, -.9, .9, 2.62)):
        cols.append(grp(f"col{i}", [B("base", -.27, .27, .2, .42, -.27, .27, E_L, .15), lathe("shaft", [0, .4, 0], [[.21, 0], [.19, .8], [.17, 1.62], [.19, 1.7]], E),
                                    cyl("neck", [0, 2.14, 0], .23, .1, E_L, round=.3), B("c1", -.24, .24, 2.18, 2.34, -.22, .22, E, .1), B("c2", -.34, .34, 2.33, 2.49, -.24, .24, E_L, .1), B("c3", -.46, .46, 2.48, 2.64, -.26, .26, E, .1)], at=[x, 0, D-.32]))
    beams = [B("front_beam", -X+.02, X-.02, 2.62, 2.84, D-.56, D-.1, E_D, .06), grp("side_beam", [B("b", X-.42, X-.1, 2.62, 2.84, -D+.2, D-.4, E_D, .06)], mirror="x")]
    wood = [grp("corbels", [B("c", -.09, .09, 2.82, 3.0, D-.6, D+.1, "#8a5a38", .15, repeat=lin(17, 1, 1, .36, 0, 0))]),
            grp("side_ends", [grp("s", [rod("v", (X-.4, 2.93, 0), (X+.22, 2.92, 0), .07, PALM)], at=[0, 0, -.1], repeat=lin(1, 1, 7, 0, 0, .4))], mirror="x")]
    roof = [grp("roof", [B("slab", -X-.14, X+.14, 2.98, 3.36, -D-.08, D+.16, TAN_L, .14), B("top", -X+.12, X-.12, 3.24, 4, -D+.18, D-.1, TAN, mode="sub")]),
            B("fascia", -X-.08, X+.08, 2.96, 3.06, D-.1, D+.13, E_D, .2)]
    door = leaf("leaf", 1.06, 2.1, -D+.24, x=.7, y=.22, planks=5, c=WD_D)
    about = ("Mass: a flat-roofed earth veranda: paved floor, a back wall with short side returns, four round columns with three stepped bracket capitals carrying mud beams. Cut: a doorway niche, a small wall niche, the roof sunk inside its rim. Repeats: joist ends along the front and palm beams through the sides. Added: a plank door.")
    return about, tags("arcade", ["earth colonnade", "veranda", "portico", "market hall", "columned porch"], "ground", {"Mud": H_("mud"), "Stone": M("adobe"), "Wood": M("log"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], .17, -D+.24), setting=["town", "home"]), \
        [L("Mud", [grp("back_g", back), *cols, *beams, *roof], .96), L("Stone", floor, .95), L("Wood", wood, .85), L("Wood_door", door, .8)]


@af("buildings/tower_earth_square")
def tower_earth_square():
    H, b0, b1 = 5.7, 1.65, 1.3; a = math.degrees(math.atan2(b0-b1, H)); ar = math.radians(a)
    half = lambda y: b0-(b0-b1)*y/H
    def tilt(c): return box("t", R([(b0+b1)/2+1.0*math.cos(ar), H/2+1.0*math.sin(ar), 0]), [2.0, r4(H+1.2), 6], c, rotate=[0, 0, r4(a)], mode="sub")
    shaft = [B("core", -b0, b0, 0, H, -b0, b0, E, .02), grp("bx", [tilt(E)], mirror="x", mode="sub"), grp("bz", [turn("q", -90, [tilt(E)])], mirror="z", mode="sub")]
    r = random.Random(5)
    for i in range(16):
        y = r.uniform(.9, 4.2); q = 90*(i % 4)
        shaft.append(turn(f"lump{i}", q, [ball("l", R([r.uniform(-.8, .8), y, half(y)-.06]), R([r.uniform(.6, 1.0), r.uniform(.45, .8), .16]), r.choice((E, "#daa377")), blend=.06)]))
    for k, (q, y, x) in enumerate(((0, 3.45, .05), (90, 3.45, .0), (180, 3.45, 0), (270, 2.4, .2))):
        shaft.append(turn(f"win{k}", q, [B("o", x-.19, x+.19, y, y+.62, half(y)-.3, 3, DARK)], mode="sub"))
    shaft.append(B("door_cut", -.42, .42, .25, 1.72, half(.9)-.36, 3, DARK, mode="sub"))
    top = [grp("parapet", [B("o", -b1-.05, b1+.05, H-.1, H+.3, -b1-.05, b1+.05, E_L, .06), B("i", -b1+.27, b1-.27, H-.45, H+1, -b1+.27, b1-.27, E_D, mode="sub")])]
    xs = [-1.2+.48*i for i in range(6)]
    for q in (0, 90, 180, 270):
        top.append(turn(f"mer{q}", q, [sq_merlons("m", xs[:5] if True else xs, H+.3, b1-.09, .26, .34, .28, E_L)]))
    wood = []
    for q in (0, 90, 180, 270):
        y = 4.75; wood.append(turn(f"beams{q}", q, [rod(f"v{i}", (x, y, half(y)-.3), (x, y-.03, half(y)+.36), .08, PALM, round=.2) for i, x in enumerate((-.85, -.28, .28, .85))]))
    for q, y, x in ((0, 3.45, .05), (90, 3.45, 0), (180, 3.45, 0), (270, 2.4, .2)):
        wood.append(turn(f"w{q}", q, [B("lintel", x-.3, x+.3, y+.61, y+.72, half(y+.6)-.15, half(y+.6)+.07, WD_D, .1), B("shut", x-.2, x+.2, y, y+.63, half(y)-.24, half(y)-.17, WD), B("bar", x-.025, x+.025, y, y+.63, half(y)-.19, half(y)-.14, WD_D)]))
    zd = half(.9)-.2
    wood += [B("lintel", -.82, .82, 1.72, 1.9, half(1.8)-.2, half(1.8)+.13, WD_L, .1), grp("jambs", [B("j", .42, .52, .25, 1.72, zd-.05, half(1.0)+.04, WD_D, .1)], mirror="x")]
    door = leaf("leaf", .84, 1.47, zd, y=.25)
    plinth = [plinth_rocks("pl", -b0-.1, b0+.1, 0, .52, -b0-.1, b0+.1, 9, "#b87d54"), B("step", -.6, .6, 0, .27, b0, b0+.42, "#b87d54", .2)]
    plinth[0] = grp("pl_g", [plinth[0], B("dcut", -.42, .42, .26, 1.0, half(.3)-.36, 3, DARK, mode="sub")])
    about = ("Mass: a square earth tower battered on all four sides, soft lumps in its plaster. Cut: a doorway, a window in each face, the roof sunk behind the parapet. Repeats: five merlons a side, four palm beam ends a side. Added: stone footing and step, lintels, shutters, a plank door.")
    return about, tags("tower", ["mud tower", "earth tower", "watchtower", "kasbah tower", "square tower"], "ground", {"Mud": H_("adobe"), "Stone": H_("adobe"), "Wood": M("log"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], -.42, zd), setting=["town", "castle"]), \
        [L("Mud", [grp("shaft", shaft), *top], .96), L("Stone", plinth, .95), L("Wood", wood, .85), L("Wood_door", door, .8)]


@af("garden/well_roofed")
def well_roofed():
    ST_, STD_, STL_, J = "#c6b595", "#a8946f", "#d8cab0", "#7d6c4e"
    base = [B("slab", -1.7, 1.7, 0, .2, -1.5, 1.5, ST_, .08), B("j", -.01, .01, .05, .4, -2, 2, J, mode="seam", blend=.028, repeat=lin(5, 1, 1, .62, 0, 0)), B("j2", -2, 2, .05, .4, -.01, .01, J, mode="seam", blend=.028, repeat=lin(1, 1, 4, 0, 0, .66))]
    ring = [grp("curb", [lathe("o", [0, .18, 0], [[.92, 0], [.96, .08], [.93, .14], [.92, .56], [1.0, .62], [1.02, .7], [.98, .76]], STL_), cyl("bore", [0, .75, 0], .72, 1.3, STD_, mode="sub"),
                         box("vj", [0, .5, 0], [.01, .46, .4], J, mode="seam", blend=.028, repeat=rad(9, .92))])]
    base2 = [grp("floor", [cyl("f", [0, .24, 0], .8, .1, "#5d5138")])]
    wood = []
    for i, (x, z) in enumerate(((-1.3, -1.1), (1.3, -1.1), (-1.3, 1.1), (1.3, 1.1))):
        wood += [B(f"post{i}", x-.085, x+.085, .18, 2.55, z-.085, z+.085, WD, .15), B(f"foot{i}", x-.14, x+.14, .18, .52, z-.14, z+.14, WD_L, .15),
                 rod(f"knee{i}", (x, 1.85, z), (x-math.copysign(.5, x), 2.4, z), .06, WD_D), rod(f"kneez{i}", (x, 1.85, z), (x, 2.4, z-math.copysign(.45, z)), .06, WD_D)]
    wood += [grp("plates", [B("p", -1.65, 1.65, 2.42, 2.6, 1.02, 1.18, WD_D, .1)], mirror="z"), grp("ties", [B("t", 1.22, 1.38, 2.36, 2.52, -1.2, 1.2, WD_D, .1)], mirror="x"),
             grp("crossbar", [B("b", -1.33, 1.33, 1.82, 1.96, -.07, .07, WD_D, .15)]), grp("cposts", [B("c", 1.22, 1.38, .18, 1.95, -.08, .08, WD, .15)], mirror="x")]
    A = 34; hz = 1.55; apex = 2.55+1.1*math.tan(math.radians(A))+.02
    wood += [rod("ridgepole", (-1.6, apex-.12, 0), (1.6, apex-.12, 0), .08, WD_D),
             grp("king", [B("k", 1.23, 1.37, 2.5, apex-.1, -.07, .07, WD_D), rod("ra", (1.3, apex-.14, 0), (1.3, 2.52, 1.14), .065, WD), rod("rb", (1.3, apex-.14, 0), (1.3, 2.52, -1.14), .065, WD)], mirror="x")]
    roller = [rod("drum", (-.55, 1.89, 0), (.55, 1.89, 0), .15, WD_L, round=.15), grp("wraps", [cyl("w", [0, 1.89, 0], .172, .07, "#b0905c", axis="x", round=.5, repeat=lin(5, 1, 1, .08, 0, 0))]),
              grp("flanges", [cyl("f", [.58, 1.89, 0], .22, .09, WD_D, axis="x", round=.25)], mirror="x"), rod("crank", (.6, 1.89, 0), (1.52, 1.89, 0), .045, "#565a5f"),
              rod("arm", (1.49, 1.89, 0), (1.49, 1.62, 0), .045, "#565a5f"), rod("grip", (1.45, 1.62, 0), (1.7, 1.62, 0), .05, WD_L)]
    rope = [rod("fall", (.0, 1.86, .15), (.0, .9, .16), .04, "#b0905c"), ball("knot", [0, .92, .16], [.13, .17, .13], "#8f7246")]
    th = [slope("front", 1, apex+.02, 1.8, hz, A, 1), slope("back", -1, apex+.02, 1.8, hz, A, 2), rod("ridge", (-1.78, apex+.1, 0), (1.78, apex+.1, 0), .13, TH[1], round=.6)]
    about = ("Mass: a paved stone slab with a moulded round well curb, hollow. Added: four posts on blocks with knee braces, a windlass with crank and rope between two inner posts, a gabled roof frame under two thick ragged thatch slopes. Empty: water goes in the socket.")
    return about, tags("well", ["thatched well", "village well", "roofed well", "draw well", "windlass well"], "ground", {"Stone": H_("limestone"), "Wood": M("log"), "Wood_roller": M("log"), "Rope_fall": M("rope"), "Thatch": H_("thatch")},
                       sockets={"water": {"for": "water", "at": [0, .55, 0], "size": 1.4}}, parts={"roller": {"layers": ["Wood_roller"], "joint": "spin", "pivot": [0, 1.89, 0], "axis": [1, 0, 0]}}, setting=["farm", "town"]), \
        [L("Stone", [*base2, grp("slab", base), *ring], .9), L("Wood", wood, .83), L("Wood_roller", roller, .8), L("Rope_fall", rope, .9), L("Thatch", th, .97)]


@af("buildings/arcade_earth_arches")
def arcade_earth_arches():
    X, D, spring, top = 3.05, 1.6, 2.0, 3.75
    fx = [-1.87, 0, 1.87]; hw = .72; sx = [.12]; shw = .86
    m = arcade(X, D, .42, spring, top, fx, hw, sx, shw, E, TAN_L, E_D, k=.35, back=False)
    r = random.Random(12)
    lu = [ball(f"l{i}", R([r.uniform(-2.7, 2.7), r.uniform(3.0, 3.5), D-.06]), R([r.uniform(.5, .9), r.uniform(.3, .55), .16]), r.choice((E, "#daa377")), blend=.05) for i in range(9)]
    lu += [B("niche", -.62, .62, .2, 2.3, -D+.18, -D+.6, E_D, mode="sub")]
    caps = []
    for i, (x, z) in enumerate([(x, D-.21) for x in (-2.82, -.935, .935, 2.82)]+[(x, -D+.55) for x in (-2.84, 2.84)]):
        caps.append(grp(f"cap{i}", [B("abacus", -.3, .3, spring-.09, spring+.08, -.27, .27, E_L, .2), B("neck", -.25, .25, spring-.2, spring-.1, -.24, .24, E_D, .2), B("base", -.29, .29, .18, .44, -.26, .26, E_L, .15)], at=[x, 0, z]))
    floor = [B("floor", -X-.18, X+.18, 0, .22, -D-.12, D+.2, TAN, .1), B("fj", -.01, .01, .1, .4, -3, 3, E_D, mode="seam", blend=.024, repeat=lin(9, 1, 1, .72, 0, 0)), B("fj2", -4, 4, .1, .4, -.01, .01, E_D, mode="seam", blend=.024, repeat=lin(1, 1, 5, 0, 0, .7))]
    wood = [vig("spouts", [-.93, .93], 3.0, D, out=.34, r=.085), grp("lintel", [B("l", -.72, .72, 2.3, 2.48, -D+.3, -D+.5, WD_D, .1)])]
    door = leaf("leaf", 1.18, 2.1, -D+.24, y=.2, planks=5, c=WD_D)
    about = ("Mass: a thick flat-roofed earth block, hollow, soft lumps in its plaster. Cut: three pointed arches in front, a wide one in each side, a door niche in the back wall, the roof sunk inside its rim. Added: moulded imposts and bases on the piers, two palm beam ends, a paved floor, a plank door.")
    return about, tags("arcade", ["earth arcade", "mud arcade", "market arcade", "loggia", "arched hall"], "ground", {"Mud": H_("mud"), "Stone": M("adobe"), "Wood": M("log"), "Wood_door": M("oak")}, parts=hinge(["Wood_door"], -.59, -D+.24), setting=["town", "market"]), \
        [L("Mud", [grp("block", [*m, *lu]), *caps], .96), L("Stone", floor, .95), L("Wood", wood, .85), L("Wood_door", door, .8)]


# ----------------------------------------------------------------
PART1 = ["bridge_stone_colonial", "tower_cone_eggs", "granary_basket", "granary_pair", "tower_conical_stone", "enclosure_round", "terrace_stone_af", "house_balcony_swahili", "wall_plaster_merlons", "arcade_white"]
def main(args):
    if args == ["p1"]: args = PART1
    elif args == ["p2"]: args = [t for t in TYPES if t not in PART1]
    nf = ROOT / "_scratch/sh15/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        layers = [l for l in layers if l["shapes"]]
        tg["layers"] = {k: v for k, v in tg["layers"].items() if any(l["name"] == k for l in layers)}
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
