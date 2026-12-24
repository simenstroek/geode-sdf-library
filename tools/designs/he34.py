"""HE34: Celtic showpieces: passage tomb with a soft turf mound, ruined abbey gable, carved gable boards, bronze knot knocker, carved font, two-faced stone figure.
Usage: python tools/designs/he34.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
`ragged` is a soft uneven turf edge along any path; `rows_wall` a broken wall whose courses each have their own ends; `lancet` a pointed-arch solid."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from ar01 import spl, tags, R
from ar03 import STONES
from sh08 import SC, CL, J, DARK, STONE, mats, turn, block, tufts, count, r3, sin, cos, heights
from sh07 import clump
import he33
from he30 import ribbons, chain
from he15 import double
from he16 import fine
from he02 import spiral
from he27 import Skin2, on, around, front, lay, groove
from he20 import rock

TYPES, FUN = {}, {}
def design(p):
    def f(fn): TYPES[fn.__name__] = "celtic/"+p; FUN[fn.__name__] = fn; return fn
    return f
TURF = ("#6f813c", "#788a43", "#667837")


# ================================================================ passage tomb
def ragged(n, pts, rn, out=(0, 0, 1), step=.2, size=(.34, .30, .44), hang=.12, blend=.07):
    """A soft uneven turf edge: lumps of different size along a path of (x, y, z), some hanging lower than others."""
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = 0; k = 0; res = []
    while u < s[-1]:
        p = np.array([np.interp(u, s, P[:, i]) for i in range(3)]); f = rn.uniform(.75, 1.3); d = rn.random()**2*hang
        res.append(ball(f"{n}{k}", R(p+np.array(out)*rn.uniform(-.06, .07)-np.array([0, d, 0])), R([size[0]*f*rn.uniform(1, 1.5), size[1]*rn.uniform(.7, 1.2)+d*1.3, size[2]*rn.uniform(.85, 1.1)]), TURF[rn.randrange(3)], blend=blend, rotate=R([0, 0, rn.uniform(-25, 25)])))
        u += step*f*rn.uniform(.85, 1.2); k += 1
    return res
@design("architecture/buildings")
def passage_tomb():
    about, tg, layers = he33.passage_tomb(); rn = random.Random(5)
    R0, HM, ZC, ZF = 3.7, 3.08, -.6, 1.3; hy = lambda r: HM*max(0, 1-(r/R0)**2.4)**.80
    prof = [R([R0*u, hy(R0*u)]) for u in (1, .97, .92, .84, .74, .62, .5, .38, .25, .12)]+[[0, HM+.01]]
    mass = [lathe("mound", [0, 0, ZC], prof, TURF[0])]
    for i in range(38):                                                # big low swells, no two alike
        a = i*137.5+rn.uniform(-22, 22); rr = R0*.93*math.sqrt((i+.6)/38); z = ZC+rr*cos(a); s = rn.uniform(1.0, 1.9)
        if z > ZF-.35: continue
        t = math.degrees(math.atan2(hy(max(0, rr-.2))-hy(min(R0, rr+.2)), .4))
        mass.append(grp(f"swell{i}", [ball("b", [0, 0, 0], R([s, rn.uniform(.30, .44), s*rn.uniform(.6, .95)]), TURF[(i*2+rn.randrange(2)) % 3], rotate=R([t, rn.uniform(-30, 30), 0]))], at=R([rr*sin(a), hy(rr)-.03, z]), rotate=[0, r3(a), 0], blend=.17))
    foot = [((R0-.02)*sin(a), .10, ZC+(R0-.02)*cos(a)) for a in range(62, 300, 6)]
    mass += ragged("foot", foot, rn, out=(0, 0, 0), step=.50, size=(.80, .34, .62), hang=.05, blend=.18)
    cut = [box("front", R([0, 2, ZF+1.35]), [8, 6, 2.8], TURF[2], mode="sub", blend=.05), box("door", [0, .8, ZF-1], [.96, 1.68, 4], TURF[2], mode="sub")]
    edge = lambda y: 2.92*max(.0, 1-(y/2.86)**1.8)**.60
    rim = [(-edge(y)-.10, y+.10, ZF+.10) for y in np.linspace(.1, 2.78, 14)]; rim = rim+[(0, 2.96, ZF+.10)]+[(-x, y, z) for x, y, z in rim[::-1]]
    roll = [spl("roll", [(x, y-.03, ZF-.13, .27) for x, y, z in rim[::2]], TURF[1], .16), spl("roll_back", [(x*.93, y*.97, ZF-.5, .24) for x, y, z in rim[2:-2:2]], TURF[0], .3)]
    mound = [grp("Mound", [grp("body", [*mass, *cut]), *roll, *ragged("lip", rim, rn, step=.27, size=(.40, .30, .46), hang=.22, blend=.11)])]
    for s in (-1, 1):                                                  # banks outside the wing walls
        bk = [ball("bank", R([s*2.2, .0, ZF+.32]), [2.3, .86, 2.5], TURF[1]), *[ball(f"b{i}", R([s*rn.uniform(1.6, 2.9), rn.uniform(.16, .30), ZF+rn.uniform(.2, 1.2)]), R([rn.uniform(.5, 1.0), .28, rn.uniform(.45, .9)]), TURF[i % 3], blend=.10) for i in range(6)],
              *ragged("be", [(s*1.14, .30, ZF+.4), (s*1.2, .22, ZF+1.0), (s*1.6, .10, ZF+1.42), (s*2.4, .08, ZF+1.4), (s*3.1, .08, ZF+.9), (s*3.35, .10, ZF+.2)], rn, out=(0, 0, 0), step=.36, size=(.46, .24, .46), hang=.03),
              box("in", R([0, 1, ZF+.6]), [2.1, 3, 4], TURF[2], mode="sub", blend=.03)]
        mound.append(grp(f"Bank{s}", bk))
    mound.append(box("down", [0, -1, 0], [20, 2, 20], TURF[2], mode="sub"))
    g = []
    def tuft(x, z, n, s):
        r = math.hypot(x, z-ZC)
        for k in range(n):
            a, b = x+rn.uniform(-.22, .22)*(k > 0), z+rn.uniform(-.2, .2)*(k > 0); r = math.hypot(a, b-ZC); g.append(clump(f"t{len(g)}", [a, hy(r)+.01, b], rn, s*rn.uniform(.75, 1.15), 4))
    def clump(n, at, rng, s, m):                                       # a thick tuft: broad pointed blades leaning out from one root
        q = rng.uniform(0, 70); m = 6; s = s*1.25
        return grp(n, [ball("root", [0, -.02, 0], R([.26*s, .16, .24*s]), TURF[1])]+[turn(f"b{i}", q+360*i/(m-1)+rng.uniform(-18, 18), [box("b", R([0, .13*s, .055*s]), R([.115*s, rng.uniform(.30, .46)*s*(1.2 if i == 0 else 1), .08*s]), ("#7f9147", "#889a4d", "#76883f")[i % 3], cone=.80, rotate=R([4 if i == 0 else rng.uniform(16, 34), 0, 0]))]) for i in range(m)], at=R(at))
    for x, z, n, s in ((-1.5, .15, 1, 1.2), (.75, -.35, 2, 1.25), (2.3, -1.4, 2, 1.1), (-.6, -1.9, 1, 1.2), (.9, -2.9, 1, 1.1), (-2.4, -1.4, 1, 1.1)): tuft(x, z, n, s)
    for x, y in ((-1.75, 2.12), (2.42, 1.42)): g.append(clump(f"r{len(g)}", [x, y+.08, ZF+.02], rn, .95, 4))
    for x, z, y in ((2.5, ZF+.9, .36), (-2.0, ZF+.8, .42)): g.append(clump(f"k{len(g)}", [x, y, z], rn, 1.0, 5))
    layers = [l for l in layers if l["name"] != "Grass"]+[L("Turf", mound, .97), L("Grass", g, .97)]
    [l.update(shapes=l["shapes"][:10]) for l in layers if l["name"] == "Moss"]
    tg = json.loads(json.dumps(tg)); tg["layers"].pop("Grass"); tg["layers"]["Turf"] = {"material": "turf"}; tg["layers"]["Grass"] = {"material": "grass"}
    return ("Mass: a round turf mound, one lathe with thirty low swells of different size blended into it, in three close greens; cut off flat in front, on a skirt of bare earth. A ragged roll of turf hangs over the edge of the stone front. The front is a dry stone face rising with the curve of the mound, white quartz among the grey. "
            "Cut: the doorway and a slab-lined passage running into the mound, three double spirals in the lintel. Added: jamb stones, two wing walls stepping down along a sunken forecourt, turf banks behind them, a few irregular grass tufts.", tg, layers)


# ================================================================ abbey ruin
def lancet(n, w, y0, sp, d, c, g=0, z=0, **k):
    """Pointed-arch solid, equilateral over a span w, grown by g all round."""
    o = lambda s: cyl(f"arc{s}", [s*w/2, sp, z], w+g, d, c, axis="z")
    return grp(n, [box("shaft", R([0, (y0+sp)/2+.01, z]), R([w+2*g, sp-y0+.02, d]), c), grp("head", [o(1), {**o(-1), "mode": "intersect"}, box("up", [0, sp+5, z], [20, 10, 20], c, mode="intersect")])], **k)
def rows_wall(n, rows, th, seed, stone=.62, proud=1, jit=.02):
    """Broken wall along x: rows of (y0, y1, x0, x1), a block per course with its own tone, repeated upright joints, some proud stones, chipped ends."""
    rn = random.Random(seed); out = []
    for i, (a, b, x0, x1) in enumerate(rows):
        h, y, w, cx = b-a, (a+b)/2, x1-x0, (x0+x1)/2; p = stone*rn.uniform(.8, 1.2)
        out += [box(f"c{i}", R([cx, y, 0]), R([w, h+.004, th+rn.uniform(-jit, jit)]), SC[(i*3+seed) % 4], round=.14),
                box(f"j{i}", R([cx+rn.uniform(-.3, .3)*p, y, 0]), R([.022, h-.03, 3]), J, mode="seam", blend=.026, repeat=lin(max(1, int(w/p)), 1, 1, r3(p), 0, 0))]
        for k in range(proud if w > 1.6 and i % 2 else 0):
            q = stone*rn.uniform(.6, 1.1); u = rn.uniform(x0+q/2, max(x0+q/2, x1-q/2))
            out.append(box(f"p{i}{k}", R([u, y, rn.choice((1, 1, -1))*(th/2-.12)]), R([q, h*.93, .30]), rn.choice(STONES), round=.25, rotate=R([0, 0, rn.uniform(-1.5, 1.5)])))
    return out
@design("architecture/buildings")
def abbey_ruin():
    rn = random.Random(3); W, SI, SP, TH = 2.7, 1.75, 4.25, .80; H0 = .10
    ys = heights(H0, 8.35, .50, 4); half, eave, apex = 3.0, 5.1, 8.75
    left = lambda y: -half if y < 4.7 else float(np.interp(y, (4.7, 5.0, 5.5, 6.1, 6.9, 7.3, 8.0, 8.4), (-2.95, -2.35, -2.2, -1.75, -1.45, -.80, -.62, -.05)))
    right = lambda y: half if y < eave else half*(apex-y)/(apex-eave)+.1
    rows = [(a, b, left((a+b)/2)+(rn.uniform(-.14, .14) if a > 4.7 else 0), right(a)) for a, b in zip(ys, ys[1:])]
    A = math.degrees(math.atan2(apex-eave, half)); body = rows_wall("g", rows, TH, 1)
    body += [box("slope", R([3*sin(A), apex+3*cos(A), 0]), [14, 6, 3], SC[0], mode="sub", rotate=[0, 0, r3(-A)]), box("bite", [-.05, 8.35, 0], [.6, .5, 2], SC[1], mode="sub", rotate=[0, 0, 28])]
    tr_c, fr = "#aaa699", "#a29e91"
    win = grp("hole", [lancet("through", W, SI, SP, 3, DARK), lancet("splay_f", W, SI-.10, SP, .36, SC[2], g=.15, z=TH/2), lancet("splay_b", W, SI-.10, SP, .36, SC[2], g=.15, z=-TH/2)], mode="sub")
    stone = [grp("Gable", [*body, win])]
    def band(n, g0, g1, z, d, c, y0=SP, m=0):
        k = [lancet("o", W, y0, SP, d, c, g=g1, z=z), lancet("i", W, y0-1, SP, d+1, c, g=g0, z=z, mode="sub")]
        if m: k.append(grp("joints", [box("j", R([s*(W/2-(W+.3)*cos(a)), SP+(W+.3)*sin(a), z]), [.9, .02, 2], J, rotate=[0, 0, r3(-s*a)]) for s in (1, -1) for a in np.linspace(0, 52, m)], mode="seam", blend=.022))
        return grp(n, k)
    stone += [band("voussoirs", .14, .46, 0, TH+.10, fr, m=6), band("hood", .46, .60, 0, TH+.34, CL)]
    stone += [box("hood_stop", [W/2+.53, SP-.06, 0], [.26, .26, TH+.42], CL, round=.2, mirror="x"), box("sill", [0, SI-.12, 0], [W+.62, .24, TH+.22], CL, round=.12),
              *[box(f"jq{s}{k}", R([s*(W/2+.30+(.08 if k % 2 else 0)), SI+.21+.417*k, 0]), R([.32+(.16 if k % 2 else 0), .40, TH+.05]), (CL, fr, SC[2])[(k+s) % 3], round=.12) for s in (-1, 1) for k in range(6)]]
    # jamb shafts with small capitals, front only where they are seen most
    shaft = lathe("shaft", [W/2+.07, 0, TH/2-.02], [R(p) for p in ((.115, SI), (.115, SI+.07), (.075, SI+.12), (.065, SP-.24), (.09, SP-.22), (.075, SP-.18), (.13, SP-.03), (.13, SP+.05))], tr_c, mirror="x")
    stone += [shaft, grp("arch_roll", [lancet("o", W, SP, SP, .13, tr_c, g=.135, z=TH/2-.02), lancet("i", W, SP-1, SP, 1, tr_c, g=.01, z=TH/2-.02, mode="sub")])]
    # intersecting tracery: from each mullion two arcs of the window's own radius, one part fallen out
    t, D = .068, .25; mx = W/6
    ring = lambda n, x: grp(n, [cyl("o", R([x, SP, 0]), W+t, D, tr_c, axis="z"), cyl("i", R([x, SP, 0]), W-t, 1, tr_c, axis="z", mode="sub"), box("up", [0, SP+3, 0], [20, 6.02, 2], tr_c, mode="intersect")])
    tr = [box("mullion", R([mx, (SI+SP)/2, 0]), R([2*t, SP-SI+.1, D]), tr_c, mirror="x"), *[ring(f"arc{i}", m+q*W) for i, (m, q) in enumerate(((mx, 1), (mx, -1), (-mx, 1), (-mx, -1)))],
          grp("lights", [grp("a", [cyl("o", [q*mx, SP-.52, 0], 2*mx+t*.8, D*.8, tr_c, axis="z"), cyl("i", [q*mx, SP-.52, 0], 2*mx-t*.8, 1, tr_c, axis="z", mode="sub"), box("up", [-q*mx, SP+.48, 0], [2*mx, 2, 2], tr_c, mode="intersect")]) for q in (1, -1)], repeat=lin(3, 1, 1, 2*mx, 0, 0)),
          grp("clip", [lancet("l", W, SI-.1, SP, 2, tr_c, g=.05)], mode="intersect"),
          grp("lost", [box("a", [mx+.02, 3.02, 0], [.5, .95, 1], fr, rotate=[0, 0, 24]), box("b", [mx+.35, 3.62, 0], [.62, .7, 1], fr, rotate=[0, 0, -18]), box("c", [.98, 4.18, 0], [.34, .8, 1], fr, rotate=[0, 0, 12])], mode="sub")]
    stone.append(grp("Tracery", tr))
    # coping on the whole slope, buttresses, plinth
    sl = math.hypot(half, apex-eave)
    stone.append(grp("coping", [box("c", R([sl*.57, .05, 0]), R([sl*.94, .20, TH+.26]), CL, round=.12), box("j", R([sl*.55, .1, 0]), [.02, .6, 2], J, mode="seam", blend=.024, repeat=lin(5, 1, 1, r3(sl/5.6), 0, 0))], at=[0, apex, 0], rotate=[0, 0, r3(-A)]))
    stone.append(box("kneeler", [half+.08, eave-.06, 0], [.46, .36, TH+.30], CL, round=.12))
    def buttress(n, x, z, a, top):
        k = [box("low", R([0, top*.30, .36]), R([.66, top*.6, .84]), SC[0], round=.06), box("high", R([0, top*.5, .20]), R([.62, top, .60]), SC[2], round=.06), box("bed", [0, top*.5, .3], [3, .02, 3], J, mode="seam", blend=.024, repeat=lin(1, int(top/.44), 1, 0, .44, 0)),
             box("cap1", R([0, top*.6+.02, .62]), [.74, .15, .50], CL, round=.15, rotate=[38, 0, 0]), box("cap2", R([0, top+.02, .27]), [.72, .16, .66], CL, round=.15, rotate=[34, 0, 0])]
        return turn(n, a, k, at=R([x, 0, z]))
    stone += [buttress("bxr", half-.05, 0, 90, 3.9), buttress("bzr", half-.36, -TH/2+.02, 180, 3.7), buttress("bzl", -half+.36, -TH/2+.02, 180, 3.3), buttress("bxl", -half+.05, 0, -90, 3.0)]
    stone.append(box("plinth", [0, .28, 0], [2*half+.16, .40, TH+.18], SC[3], round=.08))
    # nave arcade: one arch still standing between the respond and a clustered pier, the springer of the next broken off
    AW, ASP, ATH = 2.35, 2.35, .74; zc = .45+.30+AW/2; zp = zc+AW/2+.36
    top = lambda z: float(np.interp(z, (.4, 1.2, 2.0, 2.6, 3.4, 4.0, 4.4), (6.1, 5.75, 5.0, 4.95, 4.4, 3.5, 2.9)))
    ry = heights(ASP, 6.1, .46, 9); rw = []
    for a, b in zip(ry, ry[1:]):
        z1 = max((z for z in np.arange(.4, 4.45, .05) if top(z) >= (a+b)/2), default=.6)+rn.uniform(-.08, .1); rw.append((a, b, -z1, -.3))
    arc = lambda n, g0, g1, d, c: grp(n, [lancet("o", AW, ASP, ASP, d, c, g=g1), lancet("i", AW, ASP-1, ASP, d+1, c, g=g0, mode="sub"), grp("joints", [box("j", R([s*(AW/2-(AW+.1)*cos(a)), ASP+(AW+.1)*sin(a), 0]), [.9, .02, 2], J, rotate=[0, 0, r3(-s*a)]) for s in (1, -1) for a in np.linspace(9, 51, 5)], mode="seam", blend=.022)], at=R([-zc, 0, 0]))
    arcade = [grp("spandrel", [*rows_wall("a", rw, ATH, 7), lancet("open", AW, 0, ASP, 3, SC[2], mode="sub", at=R([-zc, 0, 0])), lancet("next", AW, 0, ASP, 3, SC[2], g=-.02, mode="sub", at=R([-zc-AW-.72, 0, 0]))]),
              arc("arch_outer", -.02, .28, ATH+.12, fr), arc("arch_inner", -.16, .02, ATH*.52, CL)]
    pier = lambda n, z, cl=(): grp(n, [box("base", [0, .16, 0], [1.02, .34, 1.02], SC[3], round=.08), box("base2", [0, .38, 0], [.9, .14, .9], CL, round=.3), cyl("core", [0, 1.2, 0], .30, 2.0, fr), cyl("shafts", [0, 1.2, 0], .155, 2.0, tr_c, repeat=rad(4, .27)),
             cyl("rings", [0, .50, 0], .20, .12, CL, round=.4, repeat=rad(4, .27)), lathe("bell", [0, 0, 0], [[.36, 1.95], [.40, 2.0], [.37, 2.04], [.42, 2.14], [.52, 2.24]], CL), box("abacus", [0, 2.29, 0], [.98, .16, .98], CL, round=.12), box("drum_j", [0, 1.22, 0], [3, .02, 3], J, mode="seam", blend=.02), *cl], at=R([-z, 0, 0]))
    arcade += [pier("pier", zp), pier("respond", .47)]
    stone.append(grp("Arcade", [grp("t", arcade, rotate=[0, 90, 0])], at=[-half+.42, 0, 0]))
    # low broken south wall
    rs = [(a, b, -(.3+max(.2, (2.75-(a+b)/2)*1.12)+rn.uniform(-.1, .12)), -.2) for a, b in zip(*(lambda q: (q, q[1:]))(heights(H0, 2.55, .40, 12)))]
    stone.append(grp("Low", [grp("t", rows_wall("s", rs, .72, 5), rotate=[0, 90, 0])], at=[half-.36, 0, 0]))
    # fallen stones
    fall = [(1.0, 1.35, .62, .40, .5, 20), (.35, 2.3, .5, .34, .42, 65), (1.55, 2.15, .46, .3, .38, 110), (-.7, 1.1, .5, .3, .4, 150), (2.3, 3.55, .56, .36, .44, 35), (-1.2, 4.35, .52, .34, .40, 80), (-.1, 3.5, .36, .26, .3, 10), (-3.6, 2.0, .5, .34, .4, 50), (.9, -1.2, .5, .32, .4, 25)]
    stone += [box(f"fallen{i}", R([x, .10+h*.36, z]), R([w, h, d]), STONES[i % 6], round=.16, rotate=R([rn.uniform(-14, 14), a, rn.uniform(-14, 14)])) for i, (x, z, w, h, d, a) in enumerate(fall)]
    # ground: low soft turf
    gr = [ball("g", [0, 0, 1.45], [7.6, .30, 6.3], TURF[0]), *[ball(f"g{i}", R([3.6*sin(a)*rn.uniform(.75, .92), .02, 1.45+3.0*cos(a)*rn.uniform(.75, .92)]), R([rn.uniform(1.3, 2.2), rn.uniform(.24, .34), rn.uniform(1.0, 1.7)]), TURF[i % 3], blend=.12) for i, a in enumerate(range(0, 360, 36))],
          *[ball(f"h{i}", R([rn.uniform(-2, 2), .10, rn.uniform(.8, 3.8)]), R([rn.uniform(.8, 1.4), .16, rn.uniform(.6, 1.1)]), TURF[i % 3], blend=.08) for i in range(7)], box("down", [0, -1, 0], [30, 2, 30], TURF[0], mode="sub")]
    ivy = ivy_on([[(2.62, .1), (2.55, 1.2), (2.72, 2.3), (2.45, 3.4), (2.62, 4.4), (2.1, 5.2)], [(2.72, 2.3), (2.25, 2.9), (2.1, 3.7)]], TH/2, rn)
    return ("Mass: the gable end of an abbey church, one block per course so that every course breaks off at its own place; the right slope keeps its coping, the left has fallen to the crown of the window. Cut: a tall pointed window with splays on both faces. In it intersecting tracery, arcs of the window's own radius rising from two mullions, with one part fallen out. "
            "Added: voussoirs, hood mould, jamb shafts, stepped buttresses; at left one standing pointed arch of the nave on a clustered pier with the springer of the next; at right a low broken wall. Fallen blocks in low turf, ivy with thick stems. Not symmetric.",
            tags("ruin", ["abbey ruin", "ruined church", "ruined abbey", "gothic window", "monastery ruin", "church ruin"], "ground", mats(Stone=STONE, Turf="turf", Ivy="ivy"), setting=["ruins", "church"]),
            [L(n, [grp("All", q, size=.9)], g) for n, q, g in (("Stone", stone, .93), ("Turf", gr, .97), ("Ivy", ivy, .9))])
def ivy_on(stems, z, rn):
    """Ivy on a wall face at z: thick stems and overlapping five-sided leaves tilted off the wall."""
    G = ("#4f6b34", "#5b783b", "#456030", "#678545"); out = []
    for i, st in enumerate(stems):
        out.append(spl(f"stem{i}", [(x, y, z+.02, .055-.03*k/len(st)) for k, (x, y) in enumerate(st)], "#5d4a34")); P = np.array(st, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        out += [ball(f"mat{i}{k}", R([x+rn.uniform(-.08, .08), y+.1, z]), R([rn.uniform(.42, .6), rn.uniform(.7, 1.0), .15]), G[2], blend=.08) for k, (x, y) in enumerate(st[1:])]
        for k in range(int(s[-1]/.105)):
            u = .15+k*.105; x, y = np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1]); w = rn.uniform(.26, .40)
            out.append(S("polygon", f"leaf{i}_{k}", R([x+rn.uniform(-.27, .27), y+rn.uniform(-.1, .1), z+.10+rn.uniform(0, .05)]), R([w, .055, w*1.1]), G[rn.randrange(4)], points=5, round=.15, rotate=R([90+rn.uniform(-32, 5), rn.uniform(-18, 18), rn.uniform(-30, 30)])))
    return out


# ================================================================ carved gable boards
def snail(n, at, r, d, c, g, turns=2.1, start=0, hand=1, w=.017, stem=()):
    """A disc with a deep spiral groove on the +z face (mirror the whole in z for the back)."""
    p = spiral(0, 0, r*.86, r*.16, turns, start, hand, 12); m = len(p)-1
    return grp(n, [cyl("disc", [0, 0, 0], r, d, c, axis="z", round=.12), spl("groove", [*[(x, y, d/2+.004, q) for x, y, q in stem], *[(x, y, d/2+.004, w*(1-.25*i/m)) for i, (x, y) in enumerate(p)]], g, .003, mode="sub")], at=R(at))
@design("architecture/roofs")
def gable_boards_spiral():
    C, CL_, D = "#7d4e30", "#96623c", "#3f2718"; A, HX, YA = 45, 1.16, 1.42                # pitch, half span, height where the centre lines meet
    LN = HX/cos(A); BW, BT = .27, .15; zf = BT/2-.030                                     # board length, width, thickness; sunk floor
    x0, x1 = .20, LN-.13; f = lambda x, y, h: (x, y, zf+h)
    warp = lambda s, t: (x0+(x1-x0)*t, s*(BW/2-.045))
    inter = ribbons("k", chain(6, warp, .0165, a=.78, ring=.80, rr=.0150), f, CL_, [box("top", [LN/2, 0, 0], [LN, BW-.05, BT-.008], CL_)], gap=.40)
    rake = [box("board", R([LN/2-.08, 0, 0]), R([LN+.24, BW, BT]), C, round=.05), box("field", R([(x0+x1)/2-.02, 0, zf+.10]), R([x1-x0+.10, BW-.062, .20]), D, mode="sub"), inter,
            box("cap", R([LN/2+.06, BW/2+.028, 0]), R([LN+.30, .062, .30]), CL_, round=.12), box("cap_low", R([LN/2+.06, BW/2-.012, 0]), R([LN+.22, .035, .22]), C, round=.1),
            box("lower_bead", R([LN/2-.1, -BW/2+.006, 0]), R([LN+.2, .034, BT+.03]), CL_, round=.2)]
    half = [grp("Rake", [grp("r", rake, at=[0, YA, 0], rotate=[0, 0, -A]), box("mid", [1.5, 1, 0], [3, 4, 2], C, mode="intersect")])]
    fx, fy = HX-.145, YA-HX-.075; half.append(snail("foot", [fx, fy, 0], .175, .20, CL_, D, start=120, hand=1, w=.0165))
    # arched collar tenoned into post and rake
    Rk = 2.2; cy = .52+.10-Rk; half.append(grp("collar", [cyl("o", [0, cy, 0], Rk, .13, C, axis="z"), cyl("i", [0, cy, 0], Rk-.135, 1, C, axis="z", mode="sub"), box("ext", [.42, .5, 0], [.84, 1, 1], C, mode="intersect"), box("under_board", R([-2.12+0, YA-2.12-.0, 0]), [20, 5.9, 1], C, mode="intersect", rotate=[0, 0, -A])]))
    half.append(cyl("peg", [.17, .56, 0], .020, .17, CL_, axis="z", round=.3))
    post = [box("post", [0, .92, 0], [.20, 1.16, .20], C, round=.06), box("head", [0, 1.36, 0], [.25, .46, .30], CL_, round=.06), box("head_cut", [.125, 1.10, .15], [.10, .12, .5], C, mode="sub", rotate=[0, 0, 45], mirror="x"),
            box("neck", [0, 1.61, 0], [.17, .10, .22], C, round=.1), box("neck_band", [0, 1.585, 0], [.27, .055, .32], CL_, round=.2), box("foot_band", [0, .37, 0], [.24, .06, .24], CL_, round=.2),
            cyl("peg", [0, .56, 0], .026, .235, CL_, axis="z", round=.3), cyl("peg2", [0, .82, 0], .022, .225, CL_, axis="z", round=.3), spl("post_s", [(x, y, .152, r) for x, y, r in double(0, 1.375, .088, .95, 90, 1, .0115, core=.2)], D, .003, mode="sub")]
    fin = snail("Finial", [0, 1.83, 0], .205, .19, CL_, D, turns=2.3, start=-90, w=.0185)
    shapes = [grp("Boards", [grp("half", half, mirror="x"), *post, fin], mirror="z")]
    lo = fy-.175
    return ("Mass: two inclined boards with a wide cap board on their upper edge, meeting a king post; an arched collar ties them. Cut: a sunk field in each board with a ring chain left standing, over and under without a break; spiral grooves in the discs at the feet and in the round finial, an S spiral in the post head. "
            "Added: beads, bands, pegs. Symmetry: one quarter built, mirrored in x and z, so the back is carved as well.",
            tags("gable", ["gable boards", "bargeboards", "carved gable", "roof gable", "gable ornament", "barge board"], "roof", mats(Wood={"material": "oak", "finish": ["carved"]}), setting=["home", "town"]),
            [L("Wood", [grp("All", shapes, at=R([0, -lo, 0]))], .75)])


# ================================================================ bronze door ring
@design("props/hardware")
def knocker_bronze_knot():
    B, BL_, BD = "#7f6339", "#97794a", "#40321d"; RP, YP = .100, .250; rr, Rr, zr = .0135, .0915, .049
    floor, topz = .012, .0205; yk = YP-.006                                              # eye of the ring
    f = lambda x, y, h: (x, YP+y, floor+h)
    rose = []
    for i in range(145):                                               # r swings four times in three turns; the outer peaks are drawn to points
        a = 6*math.pi*i/144; w = 4*a/3; q = math.cos(w); tri = 1-abs((w+math.pi) % (2*math.pi)-math.pi)/(math.pi/2)
        r = .0535+(.026*q if q < 0 else .0305*(.35*q+.65*tri)); rose.append((r*math.cos(a+math.pi/4), r*math.sin(a+math.pi/4), .0080))
    rose[-1] = rose[0]
    knot_ = ribbons("k", [rose], f, BL_, [cyl("top", [0, YP, 0], .2, 2*topz, BL_, axis="z")], gap=.40, step=.006, soft=.001)
    bronze = [grp("plate", [cyl("disc", [0, YP, .010], RP, .020, B, axis="z", round=.15), cyl("rim", [0, YP, .0125], RP, .025, BL_, axis="z", round=.35), cyl("field", [0, YP, floor+.05], RP-.0135, .10, BD, axis="z", mode="sub"), cyl("line", [0, YP, .03], RP-.0065, .0135, BD, axis="z", mode="seam", blend=.0014)]), knot_,
              ball("bead", [.0755*cos(0), YP, floor], [.017, .017, .016], BL_, mirror="x"), ball("bead2", [0, YP+.0755, floor], [.017, .017, .016], BL_), ball("bead3", [0, YP-.0755, floor], [.017, .017, .016], BL_),
              cyl("boss", [0, yk, .024], .029, .030, B, axis="z", round=.2),
              grp("eye", [cyl("tube", [0, yk, zr], .0265, .044, BL_, axis="x", round=.12), cyl("lip", [.0185, yk, zr], .0295, .008, BL_, axis="x", round=.35, mirror="x"), box("root", [0, yk, zr-.018], [.036, .046, .03], BL_, round=.2), cyl("bore", [0, yk, zr], rr*.99, .2, BD, axis="x", mode="sub")])]
    yb = yk-2*Rr
    bronze.append(grp("strike", [cyl("disc", [0, yb, .010], .038, .020, B, axis="z", round=.25), cyl("line", [0, yb, .02], .029, .02, BD, axis="z", mode="seam", blend=.0014)]))
    ring = [{"name": "ring", "preset": "torus", "at": R([0, yk-Rr, zr]), "major": 5*Rr, "minor": 5*rr, "axis": "z", "color": B, "blend": 0},
            grp("knob", [cyl("drum", [0, yb, zr], .0275, .044, B, axis="x", round=.12), cyl("lip", [.0225, yb, zr], .0315, .010, BL_, axis="x", round=.4, mirror="x"),
                         cyl("collar", [.034, yb+.002, zr], .021, .014, BL_, axis="x", round=.4, mirror="x"),
                         *[turn_x(f"s{a}", a, [spl("s", [(x, y, .0275, r) for x, y, r in double(0, 0, .0125, 1.0, 100, 1, .0024)], BD, .0006, mode="add")], [0, yb, zr]) for a in ()]]),
            grp("carving", [spl(f"s{k}", [(x, yb+.0278*math.sin((y+o)/.0278), zr+.0278*math.cos((y+o)/.0278), r) for x, y, r in double(0, 0, .0125, 1.0, 90, 1, .0024)], BD) for k, o in enumerate((0, .0290))], mode="sub", blend=.0006)]
    lo = yb-.038
    sh = lambda n, q: fine(n, [grp("s", q, at=[0, -lo, 0])], 5)
    return ("Mass: a round bronze plate and a thick ring. Cut: the plate's field is sunk round one unbroken knot strand with four pointed lobes, over and under in turn; the ring's knob has an S spiral. Added: a wide lipped eye that holds the ring, a small strike plate below. "
            "Symmetry: mirrored parts for lips and collars. The ring swings in its own layer. Back flat on z = 0.",
            tags("knocker", ["door knocker", "door ring", "ring handle", "door handle", "ring pull"], "wall", mats(Bronze={"material": "bronze"}, Bronze_ring={"material": "bronze"}), setting=["home", "church", "castle"],
                 parts={"ring": {"layers": ["Bronze_ring"], "joint": "hinge", "pivot": R([0, yk-lo, zr]), "axis": [1, 0, 0]}}),
            [L("Bronze", [sh("Plate", bronze)], .4, .85), L("Bronze_ring", [sh("Ring", ring)], .33, .85)])
def turn_x(n, a, kids, at): return grp(n, kids, at=R(at), rotate=[a, 0, 0])


# ================================================================ carved font
@design("props/religious")
def font_stone():
    C, CLT, D = "#908d80", "#a19e90", "#66645a"
    bowl = lambda t: (.205+.265*math.sin(t*math.pi/2)**.92, .275+.475*(1-math.cos(t*math.pi/2)))
    T = np.linspace(0, 1, 400); P = np.array([bowl(t) for t in T]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    dP = np.gradient(P, axis=0); N = np.column_stack([dP[:, 1], -dP[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None]
    foot = [(0, .0), (.335, .0), (.340, .02), (.340, .095), (.325, .112), (.29, .125), (.245, .155), (.215, .20), (.200, .245)]
    outer = lambda g: [R([r+g*n[0], y+g*n[1]]) for r, y, n in [(*P[i], N[i]) for i in np.linspace(12, 399, 13).astype(int)]]
    body = [lathe("Bowl", [0, 0, 0], [R(p) for p in foot[1:]]+outer(0), C), cyl("rim", [0, .835, 0], .505, .165, CLT, round=.10), cyl("rim_bead", [0, .748, 0], .486, .034, C, round=.45), cyl("neck_roll", [0, .262, 0], .235, .044, CLT, round=.6)]
    SM = .375; RM = float(np.interp(SM, s, P[:, 0]))
    def m(x, y, h):
        q = min(max(SM+y, 0), s[-1]); r, yy = (float(np.interp(q, s, P[:, k])) for k in (0, 1)); nr, ny = (float(np.interp(q, s, N[:, k])) for k in (0, 1)); a = x/RM*(1+.35*(RM/r-1))
        return ((r+h*nr)*math.sin(a), yy+h*ny, (r+h*nr)*math.cos(a))
    circ = lambda cx, cy, r, t, k=20: [(cx+r*math.cos(a), cy+r*math.sin(a), t) for a in np.linspace(0, 2*math.pi, k+1)]
    Q = .168; st = [circ(0, 0, Q, .0205, 28)]
    for k in range(3):                                                 # three coils whose tails meet and turn into one another
        a = 90+120*k; cx, cy = .083*cos(a), .083*sin(a); p = spiral(cx, cy, .055, .006, 1.7, a-105, 1, 12)
        st.append([(0, 0, .0165), (.030*cos(a-62), .030*sin(a-62), .0155), *[(x, y, .0155-.0035*i/len(p)) for i, (x, y) in enumerate(p)]])
    b = math.pi*RM/6                                                   # half way to the next roundel
    for q in (1, -1):                                                  # leafy scrolls between, above and below
        lead = [(b, q*.060, .012), (b-q*.0-.012, q*.105, .013)]; c = spiral(b-.042, q*.128, .033, .008, 1.2, -20*q, q, 10)
        st.append([*lead, *[(x, y, .0135) for x, y in c]]); st.append([(2*b-x, y, r) for x, y, r in st[-1]])
    st.append([(b, -.066, .011), (b, -.02, .024), (b, .02, .024), (b, .066, .011)])
    ang = 60; kids = [spl(f"c{i}", [(*m(x, y, .006), r) for x, y, r in p], CLT, .003) for i, p in enumerate(st)]
    carving = grp("Carving", [*[grp(f"panel{i}", kids, rotate=[0, ang*i, 0]) for i in range(6)], lathe("plane", [0, 0, 0], outer(.0195), CLT, mode="intersect", blend=.003)])
    rn = random.Random(4)
    basin = lathe("basin", [0, 0, 0], [[0, .46], [.12, .468], [.22, .50], [.295, .56], [.345, .64], [.372, .74], [.385, .86], [.39, .95]], D, mode="sub")
    wear = [ball(f"chip{i}", R([r*sin(a), y, r*cos(a)]), R([w, h, .10]), C, mode="sub", blend=.006, rotate=[0, a, t]) for i, (a, r, y, w, h, t) in enumerate(((66, .515, .925, .17, .07, 8), (148, .515, .925, .24, .08, -7), (262, .515, .925, .15, .07, 5), (-17, .515, .925, .13, .06, -8), (31, .345, .108, .16, .05, 5), (200, .345, .108, .2, .05, -5)))]
    stone = [grp("Font", [*body, carving, basin, *wear, box("ground", [0, -1, 0], [4, 2, 4], C, mode="sub")])]
    return ("Mass: one lathe, a round foot, a waist and a deep half-round bowl, under a heavy plain rim. Cut: the basin, a few chips. Raised: six roundels, a ring round three coils that run into one another, with paired scrolls and a bud between them, laid on the curve of the bowl and planed off by one larger copy of it. Repeats: one panel six times. Empty, with a socket for the water.",
            tags("font", ["stone basin", "baptismal font", "holy water font", "stone bowl", "water basin"], "ground", mats(Stone={"material": "stone", "finish": ["carved"], "condition": ["weathered"]}), sockets={"water": {"for": "water", "at": [0, .80, 0], "size": .74}}, setting=["church", "ruins"]),
            [L("Stone", stone, .92)])


# ================================================================ two-faced figure
@design("props/statues")
def statue_janus():
    C, CLT, D = "#8d8a7f", "#9a978b", "#55534b"; M = dict(mirror="x")
    torso = [box("torso", [0, .50, 0], [.58, .50, .37], C, round=.38), box("hips", [0, .24, 0], [.50, .34, .37], C, round=.22, blend=.04), ball("shoulder", [.22, .665, 0], [.24, .20, .34], C, blend=.05, **M), cyl("neck", [0, .74, 0], .125, .16, C, blend=.03)]
    Ft = Skin2(torso)
    def head(beard):
        mass = [ball("skull", [0, 1.02, .035], [.44, .46, .40], C), spl("jaw", [(0, .98, .13, .125), (0, .855, .175, .080), (0, .765, .205, .036)], C, .05), ball("cheek", [.085, .925, .125], [.17, .20, .15], C, blend=.04, **M)]
        F0 = Skin2(mass); k = [*mass]
        k += [ball("socket", [.088, .995, .235], [.150, .115, .09], C, mode="sub", blend=.022, **M)]; F = Skin2(k)
        k += [lay("brow", F0, front, [(.018, 1.030), (.060, 1.075), (.120, 1.080), (.172, 1.035), (.190, .985)], [.022, .023, .021, .018, .012], .005, CLT, .008, **M),
              spl("nose", [(0, 1.050, .232, .024), (0, .985, .250, .025), (0, .925, .268, .034)], CLT, .008), ball("wing", [.026, .918, .256], [.036, .034, .042], CLT, blend=.006, **M)]
        q, _ = on(F, front, (.090, .992), -.006)
        k += [grp("eye", [almond_("rim", .074, .044, .05, CLT), almond_("in", .058, .030, .2, D, mode="sub"), ball("ball", [0, 0, 0], [.094, .050, .040], CLT)], at=R(q), rotate=[-4, 16, -6], **M)]
        F2 = Skin2(mass)
        q, _ = on(F2, front, (0, .856), -.013)
        k += [grp("mouth", [almond_("lips", .062, .026, .026, CLT), almond_("open", .046, .0105, .2, D, mode="sub")], at=R(q), rotate=[8, 0, 0])]
        side_ = around(0)
        for i, az in enumerate((52, 66, 80)):                          # hair combed down the side in heavy strands, seen between the two faces
            k.append(lay(f"lock{i}", F0, side_, [(az, 1.12), (az, 1.06), (az, 1.00), (az, .90), (az+2, .82-.02*i)], [.024, .029, .031, .029, .016], .004, CLT, .003, **M))
        k.append(lay("band", F0, side_, [(a, 1.135-.0*a) for a in (0, 25, 50, 75, 95)], .021, .008, CLT, .004, **M))
        if beard: k += [groove(f"beard{i}", F2, front, [(x, .822), (x*.75, .79), (x*.45, .76)], .0105, D, .012, **M) for i, x in enumerate((.022, .056))]
        return k
    def arms():
        # one forearm lies under, the other over it, both hands flat on the opposite side
        def arm(s, y1, off, n):
            p = [(s*.215, .700), (s*.243, .585), (s*.225, .470), (s*.13, .462+(y1-.462)*.35), (-s*.02, .462+(y1-.462)*.75), (-s*.095, y1)]
            r = [.070, .066, .060, .050, .043, .040]; pts = []
            for (x, y), q in zip(p, r): h, nn = Ft.hits([front(x, y)]); pts.append((*(h[0]+nn[0]*(off if abs(x) < .2 else -.022)), q))
            z = pts[-1][2]; u = np.array([-s*.95, .28]); u /= np.linalg.norm(u); v = np.array([-u[1], u[0]])
            hand = [box("palm", R([-s*.125, y1+.012, z+.004]), [.085, .098, .062], CLT, round=.5, blend=.012, rotate=[0, 0, r3(math.degrees(math.atan2(u[1], u[0]*-s))*-s)])]
            for i, (o, l) in enumerate(((.038, .080), (.013, .092), (-.012, .088), (-.036, .070))):
                a = np.array([-s*.150, y1+.018])+v*o*(1 if s < 0 else -1); e = a+u*l; za = z+.010; ze = min(z, float(Ft.hits([front(*e)])[0][0][2])+.012); hand.append(spl(f"f{i}", [(*a, za, .0145), (*(a+u*l*.5), (za+ze)/2+.008, .0145), (*e, ze, .012)], CLT))
            return [grp(n, [spl("arm", pts, CLT, .012), *hand])], [spl(n+"_gap", [(x, y, z_+.0, q+.013) for x, y, z_, q in pts[3:]], C)]
        a, _ = arm(1, .500, .012, "arm_under"); b, gap = arm(-1, .590, .034, "arm_over")
        cuff = []
        return [grp("low", [*a, grp("gap", gap, mode="sub")], blend=.025), grp("over", b, blend=.018)]
    skin = around(0)
    belt = [grp("Belt", [box("b", [0, .335, 0], [.548, .088, .412], CLT, round=.25), box("line", [0, .335, 0], [2, .052, 2], D, mode="seam", blend=.006)]),]
    zig = [box("zig", [0, .335, .205], [.012, .052, .04], D, mode="sub", rotate=[0, 0, 38])]
    def front_low():
        k = [grp("buckle", [cyl("o", [0, .335, .205], .062, .05, CLT, axis="z", round=.2), spl("s", [(x, y, .232, r) for x, y, r in double(0, .335, .040, 1.0, 90, 1, .0105)], D, mode="sub")])]
        k += [spl("belt_end", [(.030, .30, .195, .026), (.052, .22, .200, .026), (.045, .15, .200, .030)], CLT), spl("belt_end2", [(-.022, .30, .195, .024), (-.045, .24, .198, .024), (-.055, .19, .198, .027)], CLT)]
        k.append(grp("torc", [lay("t", Skin2(torso), front, [(-.150, .775), (-.115, .705), (-.045, .672)], [.022, .024, .026], .012, CLT), lay("t2", Skin2(torso), front, [(.150, .775), (.115, .705), (.045, .672)], [.022, .024, .026], .012, CLT), *[ball(f"e{s}", R(on(Skin2(torso), front, (s*.040, .668), .020)[0]), .068, CLT) for s in (1, -1)]]))
        return k
    folds = lambda: [groove(f"fold{i}", Ft, front, [(x, .285-.03*(i % 2)), (x*1.03, .20), (x*(1.10-.04*(i % 3)), .13)], .0115, D, .010, blend=.004) for i, x in enumerate((-.205, -.125, .115, .165, .215))]
    sidefold = [box("sf", [.25, .18, 0], [.03, .24, .018], D, mode="sub", rotate=[0, 0, 0], repeat=lin(1, 1, 3, 0, 0, .085)), box("sf2", [-.25, .18, 0], [.03, .24, .018], D, mode="sub", repeat=lin(1, 1, 3, 0, 0, .085))]
    t = lambda n, k, a, **q: grp(n, k, rotate=[0, a, 0], **q)
    body = [*torso, t("cut_a", folds(), 0, mode="sub"), t("cut_b", folds(), 180, mode="sub"), *sidefold]
    for g in body:
        if g["name"].startswith("cut"):
            for x in g["children"]: x.pop("mode", None)
    tie = [grp("hem", [box("h", [0, .098, 0], [.54, .05, .41], CLT, round=.3)])]
    fig = [grp("Body", body), *belt, *tie, *[t(f"side{a}", [*arms(), *front_low()], a) for a in (0, 180)], t("Face_smooth", head(False), 0), t("Face_beard", head(True), 180), spl("crest", [(-.205, 1.12, 0, .026), (-.150, 1.205, 0, .030), (0, 1.262, 0, .032), (.150, 1.205, 0, .030), (.205, 1.12, 0, .026)], CLT, .004)]
    base = grp("Block", [grp("r", rock("r", [.74, .26, .60], "#7e7b71", 11, 9, tight=.92, soft=.012), at=[0, .02, 0]), box("down", [0, -1, 0], [4, 2, 4], C, mode="sub")])
    chips = [grp(f"chip{i}", [box("c", [0, 0, .5], [w, w*.8, 1], C)], mode="sub", blend=.012, at=R(p), rotate=q) for i, (p, q, w) in enumerate((([.30, .725, .02], [-45, 75, 10], .16), ([-.255, .10, .17], [20, -45, 0], .14)))]
    whole = [grp("Statue", [*fig, *chips], at=[0, .06, 0], size=.95), base]
    return ("Mass: one rounded block for hips and torso, a short neck, and two large heads back to back, each an egg drawn out to a pointed chin; all stands on a rough block. Cut: eye sockets, eye rims, mouths, folds of the tunic, a spiral in the buckle, chips. Raised: brow and nose in one T, forearms crossed one over the other with flat hands, a torc with round ends, a belt with hanging ends, strands of hair and a headband between the faces. "
            "One side is built and turned round; one face has a grooved beard, the other is smooth.",
            tags("statue", ["two-faced statue", "janus figure", "stone idol", "pagan idol", "celtic god", "two-headed statue"], "ground", mats(Stone={"material": "stone", "finish": ["carved"], "condition": ["weathered", "chipped"]}), depicts="god", setting=["ruins", "graveyard"]),
            [L("Stone", whole, .93)])
def almond_(n, a, b, d, c, **k):
    from sdfkit import almond
    return grp(n, [almond("a", [0, 0, 0], b, a, d, c, rotate=[0, 0, 90])], **k)


def main(args):
    nf = ROOT / "_scratch/he34/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        for l in layers:                                               # nothing of moss reaches below the ground
            if l["name"] == "Moss": l["shapes"].append(box("ground", [0, -1, 0], [16, 2, 16], "#656b3c", mode="sub"))
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}/{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
