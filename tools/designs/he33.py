"""HE33: Celtic showpieces after the reference sheet: passage tomb, tiered roundhouse, stone chapel, twin-towered gatehouse, lake house on piles, stone circle.
Usage: python tools/designs/he33.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar01 import spl, tags, R, wall_ends
from ar03 import STONES
from sh08 import SC, CL, J, DARK, IR, STONE, mats, rod, turn, heights, wall, block, tufts, planks, count, r3, sin, cos
from sh09 import gable_cut, THM
from he20 import rock

TYPES, FUN = {}, {}
def design(p):
    def f(fn): TYPES[fn.__name__] = "celtic/"+p; FUN[fn.__name__] = fn; return fn
    return f
W, WL, WD = "#7a5a3e", "#94724f", "#573f2b"
STR = ("#c4a56a", "#b08f58", "#d2b980")
MATC = ("#a3844f", "#977847", "#ad8e58")
GRS = ("#75883f", "#83964a", "#6b7d3c", "#90a054")
BLA = ("#8c9f50", "#9aac5c", "#84964a", "#a5b465")
EARTH = "#6b553c"


# ---------------------------------------------------------------- round thatch
def tier(n, r0, y0, r1, y1, seed, d=.13, lean=(0, 0), edge=1.0):
    """One lap of round thatch from its ragged lower edge (r0, y0) up to (r1, y1): a bulging mat, three sets of radial
    straw ribs clipped to swollen copies of it (so each set ends at another depth), two rings of hanging pointed straws."""
    r = random.Random(seed); h = y1-y0; dr = r0-r1; per = 2*math.pi*r0
    def shell(nm, g, e, c, **k):
        return lathe(nm, [0, r3(y0-e), 0], [R([r0-.16+g, 0]), R([r0-.02+g, .07]), R([r0+g, e+.13]), R([r0-.30*dr+g+.05, e+.38*h]), R([r1+.32*dr+g+.03, e+.70*h]), R([r1+g, e+h])], c, **k)
    kids = [shell("mat", 0, .03, MATC[seed % 3])]                          # edge: how far the ends hang
    for i, (p, w, g, e) in enumerate(((d*1.6, d*.6, .018, .09*edge), (d*2.3, d*.5, .034, .04*edge), (d*3.7, d*.6, .046, .15*edge))):
        m = max(9, round(per/p))
        kids.append(turn(f"ribs{i}", r.uniform(0, 40), [box("rib", [0, r3((y0+y1)/2-.1), 0], R([w, h+.7, dr+.75]), STR[(i+seed) % 3], repeat=rad(m, r3((r0+r1)/2+.05))), shell("skin", g, e, STR[(i+seed) % 3], mode="intersect")]))
    for i, (p, w, l) in enumerate(((d*2.2, d*1.05, .32*edge), (d*3.4, d*1.1, .44*edge))):
        kids.append(turn(f"ends{i}", r.uniform(0, 40), [box("straw", [0, r3(y0+.05-.13*edge*(.6+.5*i)), 0], [r3(w), l, .06], STR[(i+seed+1) % 3], cone=.7, rotate=[180, 0, 0], repeat=rad(max(9, round(per/p)), r3(r0-.045+.02*i)))]))
    return grp(n, kids, rotate=[r3(lean[0]), 0, r3(lean[1])])

def topknot(y, r, c="#8f7240"):
    """Bound tuft on the crown, its straws splaying out."""
    return [lathe("neck", [0, y, 0], [R([r*1.7, -.12]), R([r*1.2, .02]), R([r*.9, .12]), R([r*1.0, .24])], MATC[0]),
            grp("splay", [box("s", [0, r*1.9, 0], R([r*.5, r*2.7, r*.42]), STR[0], rotate=[17, 0, 0], cone=.25)], at=[0, r3(y+.10), 0], repeat=rad(8, r3(r*.62))),
            box("core", [0, r3(y+.22), 0], R([r*.9, r*2.6, r*.9]), c, rotate=[0, 20, 0])]

def gable_thatch(n, half, run, A, apex, seed, th=.2):
    """Small pitched thatch, ridge along x: two shaggy slopes with ribs of straw and hanging pointed ends, a rolled ridge."""
    out = []
    for q in (1, -1):
        k = [box("mat", R([0, th/2, run/2]), R([2*half, th, run]), MATC[seed % 3], round=.35)]
        for i, (p, w, l, u) in enumerate(((.20, .085, .97, .03), (.27, .07, .86, .055), (.37, .09, 1.03, .042))):
            k.append(box(f"rib{i}", R([.03*i-.03, th/2+u, run*l/2]), R([w, th, run*l]), STR[(i+seed) % 3], round=.1, repeat=lin(int((2*half-.06)/p), 1, 1, p, 0, 0)))
        for i, (p, l) in enumerate(((.21, .30), (.29, .38))):
            k.append(grp(f"end{i}", [box("s", [0, 0, 0], [.09, l, .06], STR[(i+1) % 3], cone=.7, rotate=[90+12, 0, 0])], at=R([.04*i, th*.55, run+.08]), repeat=lin(int((2*half-.08)/p), 1, 1, p, 0, 0)))
        out.append(grp(f"slope{q}", [grp("t", k, rotate=[0, 0 if q > 0 else 180, 0])], at=[0, apex, 0], rotate=[q*A, 0, 0]))
    out.append(cyl("ridge", [0, r3(apex+th*.72), 0], r3(th*.62), 2*half+.04, MATC[1], axis="x", round=.3))
    out.append(box("ridge_ties", [0, r3(apex+th*.74), 0], R([.05, th*1.5, th*1.5]), "#7d6236", round=.5, repeat=lin(3, 1, 1, r3(half*.75), 0, 0)))
    return grp(n, out)


# ---------------------------------------------------------------- coursed masonry as whole courses
def pile(n, X, Z, ys, seed, stone=.5, proud=3, x=0, z=0, fx=(-1, 1), fz=(-1, 1), jit=.018):
    """A rectangular mass of masonry: one block per course, each a little different in size and tone, its upright joints one repeated
    seam per direction, and proud odd stones let into the faces fx, fz."""
    r = random.Random(seed); out = []
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        h = b-a; y = (a+b)/2; g = r.uniform(-jit, jit); px, pz = stone*r.uniform(.8, 1.25), stone*r.uniform(.8, 1.25)
        out.append(box(f"c{i}", R([0, y, 0]), R([2*X+g, h+.004, 2*Z+g]), SC[(i*3+seed) % 4], round=.24 if h < 2*min(X, Z) else .05))
        mx, mz_ = max(1, int(2*X/px)), max(1, int(2*Z/pz))
        out.append(box(f"jx{i}", R([r.uniform(-.2, .2)*px, y, 0]), R([.02, h-.02, 2*Z+.5]), J, mode="seam", blend=.024, repeat=lin(mx, 1, 1, r3(px), 0, 0)))
        out.append(box(f"jz{i}", R([0, y, r.uniform(-.2, .2)*pz]), R([2*X+.5, h-.02, .02]), J, mode="seam", blend=.024, repeat=lin(1, 1, mz_, 0, 0, r3(pz))))
        for k in range(proud):
            w = stone*r.uniform(.6, 1.35); hh = h*r.uniform(.84, 1.0); c = r.choice(STONES)
            faces = [("x", s, Z) for s in fx]+[("z", s, X) for s in fz]
            ax, s, half = r.choices(faces, [f[2] for f in faces])[0]; u = r.uniform(-1, 1)*max(0, half-w/2-.01); t = R([r.uniform(-1.5, 1.5)])[0]
            out.append(box(f"p{i}_{k}", R([s*(X-.12), y, u] if ax == "x" else [u, y, s*(Z-.12)]), R([.29, hh, w] if ax == "x" else [w, hh, .29]), c, round=.34, rotate=[t, 0, 0] if ax == "x" else [0, 0, t]))
    return grp(n, out, at=[x, 0, z])
def arch(n, w, spring, d, c, z=0, x=0, y0=-.1, **k):
    return grp(n, [box("r", R([x, (y0+spring)/2, z]), R([w, spring-y0, d]), c), cyl("a", R([x, spring, z]), w/2, d, c, axis="z")], **k)
def voussoirs(n, w, spring, z, d, m, t=.3, c=(CL, SC[2], "#97958a"), x=0):
    out = []
    for j in range(m):
        a = 180*(j+.5)/m; rr = w/2+t/2
        out.append(box(f"{n}{j}", R([x+rr*cos(a), spring+rr*sin(a), z]), R([math.pi*rr/m-.012, t+.02*(j % 3), d]), c[j % 3], round=.18, rotate=[0, 0, r3(a-90)]))
    return out
def grass_foot(spots, seed=3):
    """Mossy grass at the foot of a wall: spots (x, z, length, 'x' or 'z')."""
    r = random.Random(seed); out = []
    for i, (x, z, ln, ax) in enumerate(spots):
        m = max(2, int(ln/.3))
        for k in range(m):
            u = -ln/2+ln*(k+.5)/m; w = r.uniform(.34, .56); h = r.uniform(.14, .34); d = r.uniform(.10, .18)
            out.append(ball(f"g{i}_{k}", R([x+u, h*.22, z-math.copysign(.03, z)] if ax == "x" else [x-math.copysign(.03, x), h*.22, z+u]), R([w, h, d] if ax == "x" else [d, h, w]), r.choice(("#707a40", "#656b3c", "#7c8250")), blend=.03))
    return out


# ================================================================ two-tiered roundhouse
@design("architecture/buildings")
def roundhouse_double():
    RW, HW = 3.5, 2.0; rn = random.Random(4)
    laps = [(4.40, 1.86, 3.55, 2.62, 1), (3.76, 2.40, 2.95, 3.22, .55), (3.14, 3.0, 2.0, 4.05, .55),
            (3.02, 3.74, 2.15, 4.62, 1.15), (2.40, 4.36, 1.0, 5.62, .55), (1.76, 5.36, .98, 6.10, 1.15), (1.18, 5.88, .16, 6.98, .55)]
    ln = [(.7, .5), (-.5, .6), (.4, -.6), (1.2, -1.2), (-.4, .5), (-1.4, -1.0), (.5, .5)]
    cone = [tier(f"lap{i}", *p[:4], seed=i+1, d=.082, lean=ln[i], edge=p[4]) for i, p in enumerate(laps)]
    cone.append(lathe("under", [0, 0, 0], [[4.05, 1.2], [4.02, 1.9], [2.2, 3.7], [.2, 5.3]], "#6d5630", mode="sub"))
    PA, PZ, A = 3.02, 4.95, 47                                         # porch: ridge height, front, pitch
    hw = 1.12; run = (hw+.32)/cos(A); depth = 1.35
    cone.append(grp("porch_gap", [box("r", [0, 1.4, 4.2], [2*hw-.1, 1.7, 2.4], "#6d5630"), grp("tri", [box("t", [0, 0, 0], [1.5, 1.5, 2.4], "#6d5630", rotate=[0, 0, 45])], at=[0, 1.95, 4.2])], mode="sub"))
    porch = grp("Porch", [grp("turned", [gable_thatch("pt", depth, run, A, PA, 2)], rotate=[0, 90, 0])], at=[0, 0, PZ-depth])
    thatch = [grp("Cone", cone), porch, grp("knot", topknot(6.92, .19))]
    # wall: woven panels between posts, two rails
    m = 40; seg = 2*math.pi*RW/m*1.08; gap = lambda c: box("door_gap", [0, 1, RW], [1.5, 4, 1.6], c, mode="sub")
    row = lambda nm, c, ph: turn(nm, ph, [grp("rows", [box("rod", [0, 0, 0], R([seg, .115, .07]), c, round=.6, repeat=rad(m, RW+.02))], at=[0, 1.0+(.0575 if ph else -.0575), 0], repeat=lin(1, 8, 1, 0, .23, 0))])
    wick = [grp("Wall", [cyl("core", [0, HW/2, 0], RW, HW, "#5f4830"), cyl("room", [0, HW/2+.1, 0], RW-.2, HW, "#3b2e20", mode="sub"), row("a", "#a5834f", 0), row("b", "#8f6f42", 180/m), gap("#5f4830")])]
    bare = lambda i, k: abs((360*i/k+180) % 360-180) > 16
    wood = [grp("frame", [cyl("post", [0, 1.02, 0], .085, 2.04, W, repeat=rad(18, RW+.08)), *[grp(f"rail{y}", [cyl("o", [0, y, 0], RW+.12, .1, WL, round=.4), cyl("i", [0, y, 0], RW-.02, 1, WL, mode="sub")]) for y in (.18, .78, 1.42)], gap(W)]),
            grp("plate", [cyl("o", [0, 1.98, 0], RW+.14, .16, WD), cyl("i", [0, 1.98, 0], RW-.16, 1, WD, mode="sub"), gap(WD)])]
    for i in range(18):                                                # splayed crooked props under the eave
        if not bare(i+.5, 18): continue
        a = 20*(i+.5); b = rn.uniform(-.1, .1); f = rn.uniform(-.06, .1)
        wood.append(turn(f"prop{i}", a, [spl("p", [(b, .02, 4.22+f, .085), (b*.6, .55, 3.98, .072), (0, 1.2, 3.83, .066), (0, 2.02, 3.8, .064)], rn.choice((W, WL, "#84643f"))), box("base", [b, -.2, 4.2], [1, .4, 1], W, mode="sub")]))
    # porch frame
    zf = PZ-.28; yt = PA-(hw-.12)*math.tan(math.radians(A))-.02
    wood += [cyl("pp", [hw-.14, yt/2, zf], .115, yt, W, mirror="x", round=.1), cyl("pp_in", [hw-.52, yt/2, zf-.05], .085, yt, WL, mirror="x", round=.1), cyl("pp_back", [hw-.14, yt/2, 3.62], .1, yt, WD, mirror="x"),
             cyl("tie", [0, yt+.02, zf], .1, 2*hw+.3, WL, axis="x", round=.3), cyl("collar", [0, yt+.45, zf], .06, 1.1, W, axis="x"), cyl("king", [0, yt+.5, zf], .065, 1.0, W), cyl("ridge_pole", [0, PA-.06, PZ-1.2], .075, 2.6, WD, axis="z"),
             cyl("plate_p", [hw-.12, yt+.04, 4.2], .085, 1.6, WD, axis="z", mirror="x")]
    wood += [grp(f"barge{q}", [cyl("pole", R([q*run/2+q*.02, -.06, 0]), .062, run+.1, WL, axis="x", round=.3)], at=[0, PA+.02, PZ-.06], rotate=[0, 0, r3(-q*A)]) for q in (-1, 1)]
    wood += [box("jamb", [.68, 1.0, RW+.02], [.17, 2.0, .34], WL, mirror="x", round=.1), box("lintel", [0, 2.0, RW+.02], [1.7, .2, .4], WL, round=.1),
             grp("floor", [box("f", [0, .07, 4.2], [1.72, .14, 1.35], WL, round=.05), box("j", [0, .1, 4.2], [.014, .4, 2], WD, mode="seam", blend=.02, repeat=lin(6, 1, 1, .27, 0, 0))])]
    leaf = [grp("leaf", [planks("p", 1.16, 1.78, .09, "#6e4d33", at=[.58, .13, 0], m=5), box("ledge", [.58, 1.02, .06], [1.04, .13, .05], W, round=.1, repeat=lin(1, 2, 1, 0, 1.05, 0))], at=[-.59, 0, RW-.06], rotate=[0, 62, 0])]
    earth = [cyl("floor", [0, .04, 0], RW-.1, .08, "#6b553c")]
    return ("Mass: a wide round house under a stepped cone of thatch: one steep great skirt of three laps, and two smaller cones standing proud of it one above the other. Every lap is a bulging mat with radial straw ribs of three depths and hanging pointed ends. "
            "Cut: the hollow under the roof, the porch opening. Repeats: ribs, woven wall rods, posts round the axis. Added: splayed crooked props under the eave, a gabled thatched porch on round posts, a plank leaf standing open, a bound straw top knot.",
            tags("roundhouse", ["round house", "iron age house", "thatched hut", "celtic house", "hut", "chieftain house"], "ground", mats(Thatch=THM, Wicker="wicker", Wood="oak", Wood_door="oak", Earth="soil"), style=["rustic"], setting=["home", "farm"],
                 parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-.59, 0, RW-.06]), "axis": [0, 1, 0]}}),
            [L("Thatch", thatch, .97), L("Wicker", wick, .9), L("Wood", wood, .8), L("Wood_door", leaf, .8), L("Earth", earth, .98)])


# ================================================================ crannog
@design("architecture/buildings")
def crannog():
    RD, T = 4.0, 2.05; F = T+.42; RW = 2.12; rn = random.Random(9); N = 14
    c = lambda r, a: (r*sin(a), r*cos(a))
    wood = []
    for i in range(N):
        a = 360*(i+.5)/N; x, z = c(RD-.24, a); top = F+rn.uniform(1.0, 1.16); q = rn.uniform(-.05, .05)
        wood += [rod(f"pile{i}", (x*(1.02+q*.3), 0, z*(1.02-q*.3)), (x, T+.12, z), .135, (W, WL, WD)[i % 3], round=.06), cyl(f"collar{i}", R([x, T-.06, z]), .175, .15, WD, round=.3)]
        xo, zo = c(RD-.05, a); wood += [cyl(f"rp{i}", R([xo, (F-.25+top)/2, zo]), .095, r3(top-F+.25), (WL, W)[i % 2], round=.12), cyl(f"rk{i}", R([xo, F+.06, zo]), .125, .12, WD, round=.4)]
        b = 360*(i+1.5)/N
        if i != N-1:                                                   # two sagging rails between posts, open at the front
            for k, (y, rr) in enumerate(((.86, .055), (.45, .05))):
                p0, p2 = c(RD-.05, a), c(RD-.05, b); pm = c((RD-.05)*cos(180/N)+.02, (a+b)/2); s = rn.uniform(.05, .11)
                wood.append(spl(f"rail{i}{k}", [(p0[0], F+y, p0[1], rr), (pm[0], F+y-s, pm[1], rr), (p2[0], F+y, p2[1], rr)], (WL, W, "#84643f")[(i+k) % 3]))
        p0, p2 = c(RD-.22, a), c(RD-.22, b)                            # braces: alternate directions, crooked
        y0, y1 = (.75, T-.12) if i % 2 else (T-.12, .75); pm = c((RD-.22)*cos(180/N), (a+b)/2)
        wood.append(spl(f"brace{i}", [(p0[0], y0, p0[1], .068), (pm[0], (y0+y1)/2+.12, pm[1], .062), (p2[0], y1, p2[1], .066)], (W, "#84643f")[i % 2]))
    for i in range(6):
        x, z = c(1.75, 60*i+30); wood.append(cyl(f"inner{i}", R([x, T/2+.05, z]), .14, T+.1, WD, round=.05))
    wood += [box("bearer", [0, T+.08, 0], [.2, .2, 7.3], WD, round=.15, repeat=lin(3, 1, 1, 1.75, 0, 0)), box("bearer_x", [0, T-.08, 0], [7.4, .18, .2], W, round=.15, repeat=lin(1, 1, 3, 0, 0, 1.6)),
             grp("ring", [S("polygon", "o", [0, T+.09, 0], [2*(RD-.08), .2, 2*(RD-.08)], W, points=N), S("polygon", "i", [0, T, 0], [2*(RD-.42), 1, 2*(RD-.42)], W, points=N, mode="sub")], rotate=[0, 0, 0]),
             cyl("joist", [0, T+.23, 0], .07, 7.5, WD, axis="x", repeat=lin(1, 1, 7, 0, 0, .98))]
    wood[-1] = grp("joists", [box("j", [0, T+.24, 0], [9, .13, .15], WD, repeat=lin(1, 1, 8, 0, 0, .92)), cyl("clip", [0, T+.2, 0], RD-.02, 1, WD, mode="intersect")])
    # deck: boards across, their ends uneven round the edge
    bx = []
    for i in range(25):
        x = -3.96+.33*i; hl = math.sqrt(max(.2, (RD+.10)**2-x*x))+.2
        bx.append(box(f"b{i}", R([x, F-.06+rn.uniform(-.012, .012), 0]), R([.318, .12, 2*hl]), rn.choice((WL, "#8a694a", "#9c7a56", "#82623f")), round=.08))
    wood.append(grp("Deck", [*bx, cyl("clip", [0, F, 0], RD+.07, 1, WD, mode="intersect"), box("edge", [0, F, 0], [.10, 1, .12], WD, mode="sub", rotate=[0, 0, 0], repeat=rad(19, RD+.06))]))
    # house wall: upright boards of uneven height and depth between posts
    m = 36; w = 2*math.pi*RW/m; H = 2.0; door = lambda cc: box("door_gap", [0, F+.9, RW], [1.0, 1.95, 1.4], cc, mode="sub")
    wall_ = [cyl("core", [0, F+H/2, 0], RW-.04, H, WD), cyl("room", [0, F+H/2+.1, 0], RW-.2, H, "#33271b", mode="sub")]
    for k, (cnt, ph, col, o) in enumerate(((12, 0, "#8d6b48", .02), (12, 10, "#7a5a3b", -.012), (12, 20, "#97754f", .008))):
        wall_.append(turn(f"boards{k}", ph, [box("bd", [0, F+H/2, 0], R([w-.03, H, .1]), col, round=.12, repeat=rad(cnt, RW+o))]))
    wall_ += [cyl("post", [0, F+H/2, 0], .085, H, W, repeat=rad(9, RW+.06)), grp("hoop", [cyl("o", [0, F+.16, 0], RW+.1, .13, W, round=.3), cyl("i", [0, F, 0], RW-.1, 2, W, mode="sub")]), door(WD)]
    wood += [grp("House", wall_), box("jamb", [.57, F+.94, RW-.02], [.16, 1.88, .3], WL, mirror="x", round=.1), box("lintel", [0, F+1.86, RW-.02], [1.36, .18, .34], WL, round=.1), box("sill", [0, F+.05, RW-.02], [1.1, .1, .36], W, round=.1)]
    E = F+1.82
    laps = [(2.78, E, 2.42, E+.62), (2.60, E+.5, 2.0, E+1.12), (2.22, E+1.0, 1.52, E+1.62), (1.72, E+1.5, .98, E+2.12), (1.16, E+2.0, .48, E+2.62), (.62, E+2.48, .12, E+3.0)]
    ln = ((.8, -.6), (-.6, .6), (.7, .7), (-.9, .2), (.4, -.9), (0, .8))
    roof = [tier(f"lap{i}", *p, seed=i+2, d=.07, edge=1 if i == 0 else .6) for i, p in enumerate(laps)]
    roof.append(lathe("under", [0, E, 0], [[2.55, -.5], [2.5, .05], [1.3, 1.35], [.1, 2.3]], "#6d5630", mode="sub"))
    thatch = [grp("Cone", roof), grp("knot", topknot(E+2.93, .16))]
    leaf = [grp("leaf", [planks("p", .98, 1.7, .08, "#6e4d33", at=[.49, F+.09, 0], m=4), box("ledge", [.49, F+.95, .055], [.88, .12, .05], W, round=.1, repeat=lin(1, 2, 1, 0, 1.0, 0))], at=[-.5, 0, RW-.05], rotate=[0, 55, 0])]
    return ("Mass: a round plank deck on a ring of round piles, a round board house in the middle under a domed cone of six thatch laps. Repeats: straw ribs, wall boards and posts round the axis, joists and bearers. "
            "Added: crooked braces between the piles, uneven deck boards, rail posts with two sagging rails, open at the front where a causeway or ladder arrives, a plank leaf standing open. Water is not modelled.",
            tags("crannog", ["lake house", "stilt house", "pile dwelling", "house on stilts", "lake dwelling", "water hut"], "ground", mats(Thatch=THM, Wood="oak", Wood_door="oak"), style=["rustic"], setting=["harbour", "home"],
                 parts={"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([-.5, F, RW-.05]), "axis": [0, 1, 0]}}),
            [L("Wood", wood, .8), L("Thatch", thatch, .97), L("Wood_door", leaf, .8)])


# ================================================================ stone chapel
@design("architecture/buildings")
def chapel_stone():
    X, Z, H, T = 1.7, 2.65, 2.6, .42; apex = 5.0; A = math.degrees(math.atan2(apex-H, X))
    dw, sp = .92, 1.45
    ys = heights(0, H, .215, 5); body = pile("walls", X, Z, ys, 5, .46, 4)
    gy = heights(H, apex, .215, 8)
    holes = [grp("room", [box("r", [0, 2.6, 0], [2*(X-T), 5, 2*(Z-T)], "#55524a")], mode="sub"), arch("doorway", dw, sp, 1.6, DARK, z=Z, mode="sub"),
             *[grp(f"win{i}", [arch("w", .3, 1.86, 2*X+1, DARK, y0=1.32)], at=[0, 0, z], rotate=[0, 90, 0], mode="sub") for i, z in enumerate((-1.5, 0, 1.5))],
             arch("east", .34, 1.95, 1.6, DARK, z=-Z, y0=1.25, mode="sub")]
    stone = [grp("Body", [body, *holes])]
    for s in (1, -1):
        g = pile("g", X, T/2, gy, 20+s, .42, 2, fx=(), jit=.01)
        stone.append(grp(f"gable{s}", [g, *gable_cut(SC[0], apex, H, X), box("slit", [0, 3.55, 0], [.17, .56, 2], DARK, mode="sub")], at=[0, 0, r3(s*(Z-T/2))]))
        stone += [box(f"slit_sill{s}", R([0, 3.2, s*Z]), [.46, .11, .16], CL, round=.25), box(f"slit_lin{s}", R([0, 3.9, s*Z]), [.48, .15, .13], CL, round=.2), box(f"slit_j{s}", R([.15, 3.55, s*(Z-.01)]), [.12, .56, .1], SC[2], round=.2, mirror="x")]
    # window and door dressings
    for z in (-1.5, 0, 1.5):
        for s in (1, -1):
            fr = [box("sill", [0, 1.27, 0], [.62, .13, .2], CL, round=.25), box("j", [.225, 1.6, 0], [.15, .54, .14], SC[2], round=.18, mirror="x"),
                  grp("head", [cyl("o", [0, 1.86, 0], .31, .15, CL, axis="z", round=.08), cyl("i", [0, 1.86, 0], .15, 1, CL, axis="z", mode="sub"), box("up", [0, 2.36, 0], [2, 1, 2], CL, mode="intersect"), box("jt", [0, 1.86, 0], [.02, 1, 1], J, mode="seam", blend=.02, rotate=[0, 0, 30], mirror="x")])]
            stone.append(grp(f"dress{z}{s}", fr, at=R([s*(X-.0), 0, z]), rotate=[0, s*90, 0]))
    stone.append(grp("east_dress", [box("sill", [0, 1.2, 0], [.66, .13, .2], CL, round=.25), box("j", [.245, 1.6, 0], [.15, .7, .14], SC[2], round=.18, mirror="x"), *voussoirs("v", .34, 1.95, 0, .15, 5, .16)], at=[0, 0, -Z]))
    stone += voussoirs("dv", dw, sp, Z-.02, .24, 9, .26)
    stone += [block(f"dj{s}{k}", R([s*(dw/2+.15+(.05 if k % 2 else 0)), .19+.36*k, Z-.02]), [.3+(.1 if k % 2 else 0), .34, .25], (CL, SC[2])[k % 2], k+s, .14, 1) for s in (-1, 1) for k in range(4)]
    stone += [block(f"q{sx}{sz}{k}", R([sx*(X-.13), .27+.33*k, sz*(Z-.13)]), [.36+(.16 if k % 2 else 0), .31, .36+(0 if k % 2 else .16)], (CL, "#97958a", SC[2])[k % 3], k*3+sx+sz, .13, .6) for sx in (-1, 1) for sz in (-1, 1) for k in range(7)]
    stone += [box("plinth_x", [X+.03, .1, 0], [.2, .22, 2*Z+.1], SC[3], round=.2, mirror="x"), box("plinth_z", [1.1, .1, Z+.03], [1.2, .22, .2], SC[3], round=.2, mirror="xz"), box("plinth_b", [0, .1, -Z-.03], [1.6, .22, .2], SC[3], round=.2),
              box("step", [0, .06, Z+.24], [1.4, .13, .6], CL, round=.2), box("floor", [0, .05, 0], [2*X-.4, .12, 2*Z-.3], SC[1])]
    # roof: rows of thick stone slates of uneven width, each row over the one below
    sl = math.hypot(apex-H, X)+.16; rows = 11; rn = random.Random(3); slate = []; hz = Z-.33; tone = ("#8b8d7e", "#959687", "#808375", "#999688")
    for s in (-1, 1):
        k = [box("bed", R([s*sl/2, .0, 0]), R([sl, .1, 2*hz+.1]), "#5c5e54")]
        st = sl/rows
        for i in range(rows):
            p = rn.uniform(.36, .46); u = s*(st*(i+.5)+.03)
            k.append(box(f"row{i}", R([u, .085, 0]), R([st+.1, .07, 2*hz]), tone[(i*3+s) % 4], round=.15, rotate=[0, 0, r3(s*6)]))
            k.append(box(f"j{i}", R([u, .1, rn.uniform(-.2, .2)]), R([st-.03, .2, .018]), "#4b4c44", mode="seam", blend=.022, repeat=lin(1, 1, int(2*hz/p)+1, 0, 0, r3(p))))
            for q in range(2):
                k.append(box(f"o{i}{q}", R([u+s*rn.uniform(0, .035), .1, rn.uniform(-hz+.25, hz-.25)]), R([st+.06, .075, rn.uniform(.28, .46)]), rn.choice(tone+("#868a70", "#a3a295")), round=.18, rotate=R([0, rn.uniform(-3, 3), s*6])))
        slate.append(grp(f"slope{s}", k, at=[0, apex-.02, 0], rotate=[0, 0, r3(-s*A)]))
    slate.append(cyl("ridge", [0, apex+.08, 0], .11, 2*hz, "#8d8a7e", axis="z", round=.1)); slate.append(box("ridge_j", [0, apex+.1, 0], [.5, .4, .02], "#4b4c44", mode="seam", blend=.022, repeat=lin(1, 1, 8, 0, 0, .58)))
    slate[-2:] = [grp("Ridge", slate[-2:])]
    for k in (-1, 1):                                                  # raised copings, kneelers, acorn finials
        z = k*(Z-.17)
        for s in (-1, 1):
            stone.append(grp(f"cope{s}{k}", [box("c", R([s*(sl/2+.02), .1, 0]), R([sl+.06, .24, .42]), CL, round=.12), box("j", R([s*sl/2, .1, 0]), [.02, .6, 1], J, mode="seam", blend=.022, repeat=lin(5, 1, 1, r3(sl/5), 0, 0))], at=[0, apex, r3(z)], rotate=[0, 0, r3(-s*A)]))
            stone.append(box(f"kneeler{s}{k}", R([s*(X+.02), H-.02, z]), [.36, .3, .46], CL, round=.12))
        stone += [box(f"apexs{k}", R([0, apex+.16, z]), [.4, .36, .46], CL, round=.12), lathe(f"fin{k}", R([0, apex+.33, z]), [[.11, 0], [.09, .08], [.17, .13], [.18, .22], [.14, .33], [.06, .42], [0, .47]], CL)]
    leaf = [grp("leaf", [grp("l", [planks("p", dw, sp+dw/2, .08, "#6b4a30", at=[dw/2, .12, 0], m=5), grp("top", [box("r", [dw/2, sp/2, 0], [dw, sp, 1], "#6b4a30"), cyl("a", [dw/2, sp, 0], dw/2, 1, "#6b4a30", axis="z")], mode="intersect")])], at=[-dw/2, 0, Z-.3], rotate=[0, 38, 0])]
    iron = [grp("straps", [grp("l", [box("s", [dw/2-.05, 1.0, .05], [dw-.16, .07, .03], IR, repeat=lin(1, 2, 1, 0, .85, 0)), ball("knob", [dw-.12, 1.0, .06], .09, IR)])], at=[-dw/2, 0, Z-.3], rotate=[0, 38, 0])]
    mo = L("Moss", grass_foot([(X+.13, -1.3, 2.3, "z"), (X+.13, 1.5, 2.0, "z"), (-X-.13, 0, 3.4, "z"), (1.2, Z+.13, .9, "x"), (-1.3, Z+.13, .7, "x"), (0, -Z-.13, 2.4, "x")])
           + tufts([(1.2, 3.5, -1.0, .3), (.75, 4.15, .9, .26), (1.45, 3.12, 1.3, .3), (-1.1, 3.62, .3, .3)], 6)["shapes"], 1)
    return ("Mass: a steep little gabled chapel of uneven stone courses, hollow. Cut: a round-headed west door, three small round-headed windows in each long side, an east window, a slit in each gable. "
            "Repeats: joints per course, slates per row. Added: dressed quoins, voussoirs and sills, raised gable copings on kneelers with acorn finials, thick stone slates in lapping rows, a plank door with irons standing ajar, moss at the foot.",
            tags("chapel", ["church", "stone church", "oratory", "monastery chapel", "small church", "kirk"], "ground", mats(Stone=STONE, Slate={"material": "slate", "condition": ["weathered", "mossy"]}, Wood_door="oak", Metal_door="wrought_iron", Moss="moss"), setting=["church", "town", "graveyard"],
                 parts={"door": {"layers": ["Wood_door", "Metal_door"], "joint": "hinge", "pivot": R([-dw/2, 0, Z-.3]), "axis": [0, 1, 0]}}),
            [L("Stone", stone, .93), L("Slate", slate, .85), L("Wood_door", leaf, .8), L("Metal_door", iron, .45, .8), mo])


# ================================================================ twin-towered gatehouse
@design("architecture/gates")
def gate_castle():
    HALF, GX, TW, TZ, TH = 4.25, 1.2, 1.08, 1.25, 4.9; tx = GX+TW; RT, RH = 1.0, 2.6
    dw, sp, WT = 2.1, 1.75, 1.5; stone, metal = [], []
    slit = lambda n, x, y, z, w, h: box(n, R([x, y, z]), [w, h, .9], DARK, mode="sub")
    for s in (-1, 1):
        ys = heights(0, TH, .27, 30+s)
        cuts = [slit("loop", 0, 1.75, TZ, .17, 1.15), slit("loop_x", 0, 1.98, TZ, .42, .15), slit("win", 0, 3.75, TZ, .28, .62), slit("bwin", 0, 3.75, -TZ, .28, .62), slit("bloop", 0, 1.75, -TZ, .17, 1.0),
                box("side", [s*TW, 3.75, 0], [.9, .62, .28], DARK, mode="sub"), box("court", [0, TH, 0], [2*TW-.72, .9, 2*TZ-.72], "#6d6a62", mode="sub")]
        stone.append(grp(f"Tower{s}", [pile("t", TW, TZ, ys, 30+s, .5, 3), *cuts], at=[s*tx, 0, 0]))
        t = []
        t += [box("string", [0, TH-.42, 0], [2*TW+.12, .13, 2*TZ+.12], SC[2], round=.2), box("court2", [0, TH, 0], [2*TW-.72, 1.5, 2*TZ-.72], "#6d6a62", mode="sub")]
        t = [grp("band", t), box("floor", [0, TH-.5, 0], [2*TW-.6, .14, 2*TZ-.6], SC[1])]
        px, pz = TW-.24, TZ-.24                                        # three merlons a side: corners and middles
        for i, (x, z, a, b) in enumerate([(sx*px, sz*pz, .54, .54) for sx in (-1, 1) for sz in (-1, 1)]+[(0, sz*(TZ-.17), .5, .36) for sz in (-1, 1)]+[(sx*(TW-.17), 0, .36, .56) for sx in (-1, 1)]):
            t += [block(f"m{i}", [x, TH+.18, z], [a, .4, b], SC[(i+s) % 4], 60+i+s*9, .12, 1), block(f"mc{i}", [x, TH+.44, z], [a+.07, .17, b+.07], (CL, "#97958a")[i % 2], 80+i+s*9, .28, 2)]
        for sz in (-1, 1):
            t += [box(f"ws{sz}", R([0, 3.38, sz*TZ]), [.6, .13, .18], CL, round=.25), box(f"wl{sz}", R([0, 4.14, sz*TZ]), [.62, .17, .15], CL, round=.2), box(f"wj{sz}", R([.21, 3.76, sz*(TZ-.01)]), [.14, .62, .12], SC[2], round=.2, mirror="x")]
        stone.append(grp(f"top{s}", t, at=[s*tx, 0, 0]))
        metal.append(grp(f"loop{s}", [box("side", [.12, 1.75, TZ+.02], [.06, 1.25, .07], "#6f4a38", mirror="x", round=.2), box("bar", [0, 1.75, TZ+.03], [.36, .06, .07], "#6f4a38", round=.2, repeat=lin(1, 2, 1, 0, 1.12, 0)),
                                      box("arm", [0, 1.98, TZ+.025], [.56, .06, .06], "#7a523e", round=.2, repeat=lin(1, 2, 1, 0, .21, 0)), box("mid", [0, 1.75, TZ-.1], [.04, 1.3, .04], "#5f3f30")], at=[s*tx, 0, 0]))
        # quoins
        stone += [grp(f"quoins{s}{sz}", [box("a", [0, 0, 0], [.44, .26, .3], CL, round=.18, repeat=lin(1, 8, 1, 0, .56, 0)), box("b", [0, .28, 0], [.3, .26, .44], "#97958a", round=.18, repeat=lin(1, 8, 1, 0, .56, 0))], at=R([s*tx+q*(TW-.12), 2.15, sz*(TZ-.12)])) for sz in (-1, 1) for q in (-1, 1)]
        # rampart stub: the joining wall, square end
        L_ = HALF-(tx+TW)
        stone.append(grp(f"stub{s}", [pile("w", (L_+.2)/2, RT/2-.01, heights(0, RH, .30, 40+s), 40+s, .46, 2, fx=()), box("sq", [s*(L_+.2)/2-s*5, 1, 0], [10, 6, 3], SC[0], mode="intersect")], at=R([s*(HALF-(L_+.2)/2), 0, 0])))
        stone += [grp(f"stubtop{s}", [box("cope", [0, RH+.05, 0], [L_, .14, RT-.02], CL, round=.05), block("m1", [s*(L_/2-.27), RH+.3, .3], [.5, .44, .36], SC[0], 5, .14, .5), block("m1c", [s*(L_/2-.29), RH+.56, .3], [.54, .14, .42], CL, 8, .25, .5),
                                      block("m2", [s*(L_/2-.27), RH+.3, -.3], [.5, .44, .36], SC[2], 6, .14, .5), block("m2c", [s*(L_/2-.29), RH+.56, -.3], [.54, .14, .42], CL, 9, .25, .5), box("sq", [s*L_/2-s*5, 3, 0], [10, 6, 3], SC[0], mode="intersect")], at=R([s*(HALF-L_/2), 0, 0]))]
    # curtain over the gate
    CH = 3.35
    stone.append(grp("Curtain", [pile("c", GX+.1, WT/2, heights(0, CH, .27, 51), 51, .48, 3, fx=()), arch("way", dw, sp, 4, "#5f5c54", mode="sub")]))
    for z in (WT/2, -WT/2): stone += [x | {"name": x["name"]+("f" if z > 0 else "b")} for x in voussoirs("v", dw, sp, z*.985, .26, 11, .32)]
    stone += [box("cwalk", [0, CH+.04, 0], [2*GX, .12, WT+.06], CL, round=.05), box("sill", [0, .03, 0], [dw+.2, .08, WT], SC[1])]
    for i, x in enumerate((-.8, 0, .8)):
        for sz in (-1, 1): stone += [block(f"cm{i}{sz}", R([x, CH+.27, sz*(WT/2-.17)]), [.46, .42, .36], SC[(i+sz) % 4], i+sz*3, .14, 1), block(f"cc{i}{sz}", R([x, CH+.53, sz*(WT/2-.17)]), [.52, .15, .43], CL, i+sz*5+9, .28, 1.5)]
    # leaves: framed, sunk panels, arched top
    zd = .32; doors, irons, parts = {}, {}, {}
    for nm, s in (("left", -1), ("right", 1)):
        c = "#6a4a36"; lw = dw/2-.015
        fr = [box("leaf", R([s*(lw/2+.012), 1.45, 0]), R([lw, 2.9, .13]), c), box("pan", R([s*(lw/2+.012), .62, .1]), R([lw-.26, .5, .12]), "#573b2a", mode="sub", repeat=lin(1, 3, 1, 0, .62, 0)),
              box("raise", R([s*(lw/2+.012), .62, .045]), R([lw-.42, .32, .07]), "#765440", cone=0, round=.15, repeat=lin(1, 3, 1, 0, .62, 0)), box("jt", R([s*(lw/2+.012), 1.45, -.08]), [.014, 4, .06], WD, mode="seam", blend=.018, repeat=lin(4, 1, 1, .24, 0, 0)),
              grp("arch", [box("r", [0, .88, 0], [dw, 1.74, 1], c), cyl("a", [0, sp, 0], dw/2+.03, 1, c, axis="z")], mode="intersect")]
        fr[1]["at"][1] = fr[2]["at"][1] = 1.0
        doors[nm] = [grp("door", fr, at=[0, .02, zd])]
        irons[nm] = [grp("irons", [box("strap", R([s*(lw/2+.10), 1.0, .075]), R([lw-.22, .075, .03]), IR, round=.1, repeat=lin(1, 2, 1, 0, .62, 0)), {"name": "ring", "preset": "torus", "at": R([s*.17, 1.12, .09]), "major": .085, "minor": .022, "axis": "z", "color": IR, "blend": 0}, ball("boss", R([s*.17, 1.21, .08]), .08, IR)], at=[0, .02, zd])]
        parts[f"{nm}_leaf"] = {"layers": [f"Wood_{nm}", f"Metal_{nm}"], "joint": "hinge", "pivot": R([s*dw/2, 0, zd]), "axis": [0, 1, 0]}
    f = TZ+.08
    mo = L("Moss", grass_foot([(s*tx, q*f, 1.7, "x") for s in (-1, 1) for q in (-1, 1)]+[(s*3.85, q*(RT/2+.06), .55, "x") for s in (-1, 1) for q in (-1, 1)])
           + tufts([(-tx+.45, TH-.32, TZ+.03, .4), (tx-.6, 3.36, TZ+.06, .3)], 5)["shapes"], 1)
    mt = mats(Stone=STONE, Metal={"material": "wrought_iron", "condition": ["rusted"]}, Moss="moss", Wood_left="oak", Wood_right="oak", Metal_left="wrought_iron", Metal_right="wrought_iron")
    return ("Mass: two square towers of uneven courses, a lower curtain with the arched gateway between them, a stub of the stone rampart (1.0 m thick, 2.6 m high) at each side ending flat and square. Cut: the arch, cross-shaped arrow loops, small square windows, the sunken tower tops. "
            "Repeats: joints per course, quoins, door panels. Added: capped merlons, string course, voussoirs, iron loop frames, two framed and panelled gate leaves, moss at the foot. Wall sockets at the ends.",
            tags("gatehouse", ["castle gate", "gate", "city gate", "castle entrance", "twin tower gate", "fortress gate"], "ground", mt, parts=parts, sockets=wall_ends(HALF), setting=["castle", "town"]),
            [L("Stone", stone, .93), L("Metal", metal, .6, .7), mo]+[L(f"Wood_{n}", doors[n], .75) for n in doors]+[L(f"Metal_{n}", irons[n], .45, .8) for n in irons])


# ================================================================ passage tomb
def blades(n, spots, seed=2):
    """Upright grass: rings of tapered blades, each spot (x, y, z, radius, count, height)."""
    r = random.Random(seed); return [box(f"{n}{i}", R([x, y, z]), R([.08*r.uniform(.9, 1.2), h, .075]), BLA[i % 4], cone=.5, repeat=rad(m, r3(rr))) for i, (x, y, z, rr, m, h) in enumerate(spots)]
@design("architecture/buildings")
def passage_tomb():
    rn = random.Random(12); R0, HM, ZC, ZF = 3.7, 3.08, -.6, 1.3       # mound radius, height, centre; plane of the front
    hy = lambda r: HM*max(0, 1-(r/R0)**2.4)**.80
    prof = lambda g: [R([R0*u+g, hy(R0*u)+(g if u < 1 else 0)]) for u in (1, .96, .9, .82, .72, .6, .48, .36, .24, .12)]+[[0, r3(HM+g+.01)]]
    front = lambda c, d=0: grp("front_cut", [box("f", R([0, 2, ZF+1.4]), [7.4, 5, 2.8], c), box("floor", R([0, 0, ZF+2.5]), [20, .9, 6], c, mode="sub")][:1], mode="sub")
    door = lambda c: box("door", [0, .8, ZF-1], [.96, 1.68, 4], c, mode="sub")
    # grass
    mass = [lathe("mound", [0, 0, ZC], prof(0), GRS[0])]
    for i in range(12):
        a = rn.uniform(0, 360); q = math.sqrt(rn.uniform(.0, .86)); rr = R0*q; s = rn.uniform(.8, 1.7)
        mass.append(ball(f"lump{i}", R([rr*.93*sin(a), hy(rr)-.21, ZC+rr*.93*cos(a)]), R([s, .5, s*rn.uniform(.7, 1)]), GRS[(0, 2, 0)[i % 3]], blend=.35))
    patches = []                                                       # overlapping rings of blades strewn over the mound, each lying on its slope
    for i in range(64):
        a = i*137.508+rn.uniform(-12, 12); rr = R0*.90*math.sqrt((i+.5)/64); z = ZC+rr*cos(a)
        if z > ZF+.3: continue
        t = math.degrees(math.atan2(hy(max(0, rr-.12))-hy(min(R0, rr+.12)), .24))
        k = 1 if rr < .7*R0 else .7; rs = (k*rn.uniform(.16, .3), k*rn.uniform(.38, .58)); patches.append(grp(f"patch{i}", [grp("lean", blades("b", [(rn.uniform(-.05, .05), -.03, rn.uniform(-.05, .05), q, int(2*math.pi*q/rn.uniform(.14, .2)), rn.uniform(.40, .54)) for q in rs], i), rotate=[r3(t), 0, 0])], at=R([rr*sin(a), hy(rr), z]), rotate=[0, r3(a), 0]))
    grass = [grp("Mound", [*mass, *patches, front(GRS[2]), door(GRS[2])])]
    for s in (-1, 1):                                                  # low banks falling away outside the wing walls
        bank = [ball("bank", R([s*2.25, .02, ZF+.3]), [2.4, .84, 2.7], GRS[0]), *[ball(f"bl{i}", R([s*rn.uniform(1.6, 2.9), rn.uniform(.12, .22), ZF+rn.uniform(.1, 1.2)]), R([rn.uniform(.6, 1.1), .24, rn.uniform(.6, 1)]), GRS[0], blend=.25) for i in range(5)],
                *blades("bb", [(s*2.25, .42, ZF+.3, .3, 13, .26), (s*2.3, .38, ZF+.3, .55, 23, .26), (s*2.25, .30, ZF+.3, .8, 33, .28), (s*2.25, .18, ZF+.3, 1.02, 41, .3)], 5+s), box("in", R([s*.3, 1, ZF+.6]), [1.9, 3, 4], GRS[1], mode="sub"), box("down", [0, -1, 0], [20, 2, 20], GRS[1], mode="sub")]
        grass.append(grp(f"Bank{s}", bank))
    earth = [grp("Skirt", [lathe("rim", [0, 0, ZC], [[R0+.22, 0], [R0+.16, .1], [R0-.1, .26], [0, .3]], EARTH), ball("court", [0, 0, ZF+1.0], [5.4, .22, 3.7], "#75603f"), *[ball(f"e{i}", R([(R0+.2)*sin(a), .02, ZC+(R0+.2)*cos(a)]), R([rn.uniform(1.1, 1.6), .22, rn.uniform(.35, .6)]), EARTH, blend=.15, rotate=[0, a, 0]) for i, a in enumerate(range(48, 330, 24))],
                             box("down", [0, -1, 0], [20, 2, 20], EARTH, mode="sub"), box("way", [0, .6, ZF-2.05], [.96, .98, 4], EARTH, mode="sub")]),
             grp("Lip", [lathe("m", [0, 0, ZC], prof(.05), EARTH), box("slice", R([0, 2, ZF-.09]), [7.4, 6.6, .30], EARTH, mode="intersect"), door(EARTH)])]
    # the front: dry stone rising with the mound, big rounded stones along its edge
    edge = lambda y: 2.92*max(.0, 1-(y/2.86)**1.8)**.60
    ys = [.0, .30, .55, .84, 1.08, 1.36, 1.62, 1.94, 2.18, 2.44, 2.72]; stone, quartz = [], []
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        w1 = edge((a+b)/2); x = -w1
        spans = [(-w1, -.52), (.52, w1)] if b < 1.65 else [(-w1, -1.2), (1.2, w1)] if b < 1.95 else [(-w1, w1)]
        for (x0, x1) in spans:
            if x1-x0 < .12: continue
            ws = []
            while sum(ws) < x1-x0: ws.append(rn.uniform(.32, .72))
            k = (x1-x0)/sum(ws); x = x0
            for i, w in enumerate(ws):
                w *= k; cx = x+w/2; x += w; rim = abs(cx)+w/2 > w1-.06 or j == 9; h = b-a+(.07 if rim else .0)
                st = box(f"s{j}_{len(stone)}", R([cx, (a+b)/2+(.05 if rim else 0), ZF+.03+rn.uniform(-.03, .05)+(.04 if rim else 0)]), R([w-.02, h-.015, .44]), rn.choice(STONES), round=.5 if rim else .3, rotate=R([rn.uniform(-3, 3), rn.uniform(-4, 4), rn.uniform(-3, 3)+(-math.copysign(9, cx) if rim and j not in (0, 9) else 0)]))
                if not rim and rn.random() < .2: quartz.append(st | {"color": "#dcdad0", "round": .45})
                else: stone.append(st)
    stone.append(grp("backing", [lathe("m", [0, 0, ZC], [[p[0]-.12, p[1]] for p in prof(-.04)[:-1]]+[[0, HM-.03]], "#5c594f"), box("slice", R([0, 2, ZF-.09]), [7.4, 6.6, .3], "#5c594f", mode="intersect"), door(DARK)]))
    # passage: slab-lined, dark, roofed
    stone += [grp("passage", [box("o", R([0, .92, ZF-1.35]), [1.4, 1.86, 2.4], "#6a675e"), box("i", R([0, .8, ZF-1.2]), [.94, 1.62, 2.5], "#3a3831", mode="sub"), box("j", R([0, .8, ZF-1.2]), [1.2, 1.9, .03], "#22211d", mode="seam", blend=.03, repeat=lin(1, 1, 4, 0, 0, .55))])]
    stone += [block(f"jm{s}{k}", R([s*(.66+(.05 if k % 2 else 0)), .2+.4*k, ZF+.04]), [.38+(.12 if k % 2 else 0), .385, .56], (CL, SC[2], SC[0])[(k+s) % 3], 4+k+s*3, .22, 3) for s in (-1, 1) for k in range(4)]
    from he15 import double
    lint = [box("slab", [0, 0, 0], [2.5, .42, .62], CL, round=.12), box("ch1", [1.25, .2, .3], [.4, .2, .3], CL, mode="sub", rotate=[10, 20, 35]), box("ch2", [-1.25, -.18, .32], [.3, .2, .3], CL, mode="sub", rotate=[20, -20, 30])]
    lint += [spl(f"sp{i}", [(x, y, .31, r) for x, y, r in double(cx, 0, .16, 1.15, 0, h, .017)], J, .004, mode="sub") for i, (cx, h) in enumerate(((-.62, 1), (0, -1), (.62, 1)))]
    stone.append(grp("Lintel", lint, at=[0, 1.80, ZF+.1], rotate=[0, 0, 1.6]))
    # wing walls stepping down along the forecourt
    for s in (-1, 1):
        n = 5; ln = 2.05
        for i in range(n):
            z = ZF+.28+ln*(i+.5)/n; top = (1.12 if s > 0 else .80)*(1-.62*(i+.3)/n); m = 3 if top > .62 else 2
            for k in range(m):
                stone.append(block(f"w{s}{i}{k}", R([s*(.93+.03*i+rn.uniform(-.02, .02)), top*(k+.5)/m, z+(.06 if k % 2 else -.04)]), R([.42+(.06 if k == m-1 else 0), top/m-.012, ln/n+(.02 if k < m-1 else -.03)]), CL if k == m-1 else rn.choice(STONES), 100+i*7+k+s*31, .32, 5))
    moss = tufts([(-1.75, .92, ZF+.24, .3), (1.9, .88, ZF+.24, .3), (.95, .98, ZF+.75, .3), (-1.0, .46, ZF+1.4, .28), (-2.4, .1, ZF+.4, .5), (.6, 2.1, ZF+.25, .3)], 8)
    return ("Mass: a round grass mound (a lathe with blended swells and rings of upright blades) cut off flat in front, on a skirt of bare earth. The front is a dry stone face rising with the curve of the mound, big rounded stones along its edge, some white quartz among the grey. "
            "Cut: the doorway and a slab-lined passage running into the mound, three double spirals in the long lintel. Added: jamb stones, two wing walls stepping down along a sunken forecourt, grass banks behind them.",
            tags("tomb", ["passage tomb", "burial mound", "barrow", "passage grave", "tumulus", "chambered cairn"], "ground", mats(Stone=STONE, Quartz="quartz", Earth="soil", Grass="grass", Moss="moss"), setting=["ruins", "graveyard"]),
            [L("Stone", stone, .93), L("Quartz", quartz, .6), L("Earth", earth, .98), L("Grass", grass, .97), moss])


# ================================================================ stone circle
@design("props/monuments")
def stone_circle():
    rn = random.Random(21); RS, RT = 3.35, 3.98; stone, moss = [], []
    from he15 import double
    sizes = [(.78, 1.95, .52), (.66, 1.75, .46), (.84, 2.2, .55), (.70, 1.9, .5), (.86, 2.25, .52), (.62, 1.68, .48), (.74, 2.05, .5)]
    cols = ("#99968b", "#a19e93", "#908d83", "#9b988a", "#95928a", "#a5a296", "#8c8a81")
    for i, (w, h, d) in enumerate(sizes):
        a = 360*i/7+rn.uniform(-3, 3); q = (-1)**i
        k = rock("s", [w, h, d], cols[i], 300+i, 8, [((q*w*.44, h*.27, 0), (q*1, .32, .1)), ((q*w*.30, h*.425, 0), (q*.75, 1, .1)), ((-q*w*.45, h*.30, 0), (-q*1.0, .3, -.1)), ((-q*w*.32, h*.41, 0), (-q*.8, 1, -.1)), ((0, h*.485, d*.2), (q*.12, 1, .5))], keep=(0, 0, 1), tight=.86, soft=.035)
        if i in (0, 3):
            zf = d/2-.045; k.append(cut_face(zf, cols[i])); k.append(spl("spiral", [(x, y+.12, zf, r) for x, y, r in double(0, 0, w*.30, 1.3, 90, q, .018)], "#55534c", .004, mode="sub"))
        stone.append(grp(f"Stone{i}", k, at=R([RS*sin(a), h/2-.05, RS*cos(a)]), rotate=R([rn.uniform(-5, 4), a+rn.uniform(-9, 9), rn.uniform(-5, 5)])))
        moss += [ball(f"m{i}{j}", R([(RS+rn.uniform(-.1, .1)+o*.28)*sin(a+t), .16, (RS+o*.28)*cos(a+t)]), R([.42, .2, .34]), rn.choice(GRS), blend=.05) for j, (t, o) in enumerate(((5, 1), (-6, -1), (-5.5, .8)))]
        b = a+360/14; c = turn(f"seat{i}", b, bench(i, rn) if i != 6 else stump(rn), at=R([RS*sin(b)*.97, 0, RS*cos(b)*.97])); stone.append(c)
    # flags: one great worn slab, two loose rings of smaller ones
    flags = [S("polygon", "hub", [0, .17, 0], [1.3, .16, 1.15], "#a5a297", points=7, round=.2, rotate=[0, 12, 1])]
    for r_, m, s in ((1.02, 8, .60), (1.72, 12, .56), (2.36, 9, .42)):
        for i in range(m):
            a = 360*(i+rn.uniform(-.18, .18))/m+r_*31; r = r_+rn.uniform(-.09, .09); w = s*rn.uniform(.8, 1.12)
            flags.append(S("polygon", f"f{m}_{i}", R([r*sin(a), .145+rn.uniform(-.01, .02), r*cos(a)]), R([w, .15, w*rn.uniform(.68, .95)]), rn.choice(("#96938a", "#8d8b82", "#a09d92", "#86847a")), points=rn.choice((5, 6, 7)), round=.22, rotate=R([rn.uniform(-2, 2), rn.uniform(0, 360), rn.uniform(-2, 2)])))
    earth = [lathe("rim", [0, 0, 0], [[RT, 0], [RT-.06, .08], [RT-.35, .13], [0, .15]], EARTH), *[ball(f"e{i}", R([(RT-.1)*sin(a), 0, (RT-.1)*cos(a)]), R([rn.uniform(.9, 1.4), .2, rn.uniform(.3, .5)]), EARTH, blend=.08, rotate=[0, a, 0]) for i, a in enumerate(range(0, 360, 24))], box("down", [0, -1, 0], [20, 2, 20], EARTH, mode="sub")]
    g = [lathe("turf", [0, .02, 0], [[RT-.28, 0], [RT-.34, .13], [RT-.8, .16], [0, .18]], GRS[0])]
    for i in range(26):
        a = rn.uniform(0, 360); r = (RT-.45)*math.sqrt(rn.uniform(.25, 1)); s = rn.uniform(.6, 1.2); g.append(ball(f"l{i}", R([r*sin(a), .15, r*cos(a)]), R([s, .16, s*.75]), GRS[(0, 2)[i % 2]], blend=.12, rotate=[0, r3(a), 0]))
    g += blades("b", [(rn.uniform(-.12, .12), .26, rn.uniform(-.12, .12), r, m, h) for r, m, h in ((3.70, 151, .24), (3.62, 131, .2), (3.54, 139, .26), (3.42, 113, .2), (3.28, 97, .22), (3.12, 83, .18), (2.94, 71, .2), (2.78, 61, .17))])
    return ("Mass: a low round turf on a ragged rim of earth. Seven standing stones, each a block of its own size cut by a dozen tilted planes with a worn pointed head, leaning a little; between them six low slab benches on block feet and one stump of a stone. "
            "Cut: a pecked double spiral on two stones. Added: a flagged middle, one great slab with loose rings of worn flags sunk in the grass, moss and grass at the feet.",
            tags("stone_circle", ["stone circle", "standing stones", "druid circle", "henge", "megaliths", "ritual circle"], "ground", mats(Stone={"material": "granite", "condition": ["weathered", "mossy"]}, Earth="soil", Grass="grass"), setting=["ruins", "forest"]),
            [L("Stone", [grp("Stones", [*stone, box("down", [0, -1, 0], [20, 2, 20], "#84827a", mode="sub")]), *flags], .93), L("Earth", earth, .98), L("Grass", [*g, *moss, box("down", [0, -1, 0], [20, 2, 20], GRS[0], mode="sub")], .97)])
def cut_face(zf, c): return box("face", [0, 0, r3(zf+1)], [4, 4, 2], c, mode="sub", blend=.02)
def bench(i, rn):
    w = rn.uniform(1.12, 1.3); c = ("#96938a", "#8d8b82", "#9c998e")[i % 3]; t = rn.uniform(-2, 2)
    return [grp("slab", [box("s", [0, .53, 0], R([w, .17, .5]), c, round=.2), *[box(f"c{q}", R([q*w/2, .60, .25*q]), [.3, .22, .16], c, mode="sub", rotate=[12, 40*q, 25], blend=.01) for q in (-1, 1)]], rotate=R([0, 0, t])),
            block("foot_l", R([-w*.31, .27, 0]), [.26, .46, .38], "#84827a", i, .2, 6), block("foot_r", R([w*.31, .27, 0]), [.28, .46, .36], "#7f7d75", i+7, .2, 6)]
def stump(rn):
    return [S("polygon", "top", [0, .42, 0], [.82, .16, .74], "#9c998e", points=7, round=.2), S("polygon", "foot", [0, .22, 0], [.56, .4, .5], "#84827a", points=6, round=.15)]


def main(args):
    nf = ROOT / "_scratch/he33/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        layers = [l for l in layers if l["shapes"]]
        for l in layers:                                               # nothing of moss reaches below the ground
            if l["name"] == "Moss": l["shapes"].append(box("ground", [0, -1, 0], [16, 2, 16], "#656b3c", mode="sub"))
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
