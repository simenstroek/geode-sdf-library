"""Fantasy batch FA11: piers, columns, corbel, buttresses, braced post.  python tools/designs/fa_11.py [id ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *


def spl(n, pts, c, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def turned(n, kids, angles=(0, 90, 180, 270)): return grp(n, [grp(f"a{a}", json.loads(json.dumps(kids)), rotate=[0, a, 0]) for a in angles])
def square_base(n="Base", w=.82):
    """Square plinth, torus, hollow, small torus: ends at y = .5."""
    return grp(n, [box("plinth", [0, .11, 0], [w, .22, w], STONE_D, round=.06),
                   box("chip", [w/2, .22, w/2], [.09, .07, .09], STONE_D, mode="sub", rotate=[30, 45, 30]),
                   lathe("torus", [0, .29, 0], [[.3, -.075], [.355, -.04], [.37, 0], [.355, .04], [.31, .075]], STONE),
                   lathe("hollow", [0, .405, 0], [[.315, -.045], [.28, 0], [.29, .045]], STONE),
                   lathe("torus2", [0, .472, 0], [[.29, -.025], [.315, 0], [.285, .028]], STONE_L)])


def abacus(y1, w=.86):
    """Top slab ending at y1 over a smaller moulding."""
    return grp("Abacus", [box("under", [0, y1-.2, 0], [w-.14, .07, w-.14], STONE, round=.1),
                          box("slab", [0, y1-.09, 0], [w, .17, w], STONE_L, round=.06),
                          box("nick", [-w/2, y1, w*.18], [.07, .06, .1], STONE_L, mode="sub", rotate=[20, 30, 45])])


def leaf_small(h, w, out):
    """One curling leaf facing +z, foot at the origin: blended body, side lobes, overhanging tip, cut centre vein."""
    return [spl("body", [[0, 0, 0, w*.34], [0, h*.4, out*.15, w*.46], [0, h*.74, out*.45, w*.34], [0, h*.93, out*.95, w*.2]], STONE_L),
            spl("curl", [[0, h*.93, out*.95, w*.2], [0, h*.93, out*1.3, w*.18], [0, h*.8, out*1.4, w*.14]], STONE_L, blend=.02),
            ball("lobe", [w*.34, h*.34, out*.08], [w*.45, h*.34, w*.4], STONE_L, mirror="x", blend=.015),
            ball("lobe2", [w*.3, h*.62, out*.3], [w*.36, h*.26, w*.34], STONE_L, mirror="x", blend=.015),
            spl("vein", [[0, h*.1, w*.39, .01], [0, h*.4, out*.15+w*.5, .012], [0, h*.74, out*.45+w*.39, .011], [0, h*.92, out*.98+w*.24, .01]], JOINT, mode="sub", blend=.008)]


def leaf_row_small(n, y, r, count, a0, h, w, out):
    return grp(n, [grp(f"l{i}", [grp("leaf", leaf_small(h, w, out), at=[0, 0, r])], rotate=[0, a0+i*360/count, 0]) for i in range(count)], at=[0, y, 0])


def acanthus(R, w=.22, h=.3, t=.04):
    """Broad leaf shell curved round a bell of radius R-t, facing +z, foot at (0, 0, R): 5 lobes, three grooves, rolled lip."""
    ex = lambda dy: w/2*math.sqrt(max(0, 1-(dy/(h/2))**2))
    groove = lambda n, pts, **k: spl(n, [[x, y, math.sqrt((R+.006)**2-x*x), .01] for x, y in pts], JOINT, mode="sub", blend=.006, **k)
    return [cyl("outer", [0, h/2, 0], R, h+.1, STONE_L, axis="y"), cyl("inner", [0, h/2, 0], R-t, h+.2, STONE_L, mode="sub"),
            ball("outline", [0, h/2, R], [w, h, .3], STONE_L, mode="intersect"),
            cyl("notch_lo", [ex(-.03)+.004, h/2-.03, R], .027, .3, STONE_D, axis="z", mode="sub", mirror="x"),
            cyl("notch_hi", [ex(.06)+.004, h/2+.06, R], .027, .3, STONE_D, axis="z", mode="sub", mirror="x"),
            groove("mid", [(0, h*.08), (0, h*.45), (0, h*.82)]),
            groove("side_lo", [(.012, h*.1), (.04, h*.28), (.072, h*.36)], mirror="x"),
            groove("side_hi", [(.012, h*.36), (.034, h*.56), (.062, h*.66)], mirror="x"),
            spl("neck", [[0, h*.86, R-t/2, .024], [0, h*1.0, R+.02, .026], [0, h*.98, R+.058, .024]], STONE_L, blend=.02),
            cyl("lip", [0, h*.95, R+.062], .026, .14, STONE_L, axis="x", round=1, blend=.02)]


def acanthus_row(n, y, R, a0, tilt, w=.22, h=.3):
    """Eight leaves round the axis, leaning out by `tilt` about their feet."""
    kids = [{**x, "at": [x["at"][0], x["at"][1], x["at"][2]-R]} if "at" in x else {**x, "points": [[q[0], q[1], q[2]-R, q[3]] for q in x["points"]]} for x in acanthus(R, w, h)]
    return grp(n, [grp(f"l{i}", [grp("leaf", kids, at=[0, 0, R], rotate=[tilt, 0, 0])], rotate=[0, a0+i*45, 0]) for i in range(8)], at=[0, y, 0])


def volute(n, r, t):
    """Scroll disc in the x-y plane (axis z), spiral cut in both faces."""
    pts = [[(r*.78-r*.62*i/14)*math.cos(math.radians(100-i*40)), (r*.78-r*.62*i/14)*math.sin(math.radians(100-i*40)), t/2, .014] for i in range(15)]
    return [cyl("disc", [0, 0, 0], r, t, STONE_L, axis="z", round=.15), spl("spiral", pts, JOINT, mode="sub"),
            spl("spiral_b", [[x, y, -z, q] for x, y, z, q in pts], JOINT, mode="sub"), ball("eye", [0, 0, t/2], [r*.3, r*.3, .04], STONE_L, mirror="z")]


def pier_clustered():
    s = [grp("Base", [box("plinth", [0, .12, 0], [.86, .24, .86], STONE_D, round=.05),
                      box("step", [0, .31, 0], [.76, .14, .76], STONE, round=.05),
                      box("bevel", [0, .39, .39], [.9, .08, .08], STONE, mode="sub", rotate=[45, 0, 0], mirror="z"),
                      box("lip", [0, .405, 0], [.7, .05, .7], STONE_L, round=.2),
                      box("chip", [.43, .24, .43], [.1, .08, .1], STONE_D, mode="sub", rotate=[30, 45, 30])]),
         box("core", [0, 1.57, 0], [.42, 2.3, .42], STONE),
         box("head", [0, 2.48, 0], [.6, .5, .6], STONE, round=.02)]
    shaft = [cyl("shaft", [.24, 1.33, .24], .07, 1.86, STONE_L),
             lathe("foot", [.24, .49, .24], [[.098, -.06], [.1, -.03], [.075, 0], [.088, .035], [.07, .07]], STONE_L),
             lathe("cap", [.24, 2.24, .24], [[.07, -.07], [.072, -.02], [.11, .05], [.112, .08]], STONE_L),
             cyl("neck", [.24, 2.15, .24], .086, .035, STONE_L, round=.5)]
    s.append(turned("Shafts", shaft))

    def arch(n, a, ys, z, d, c, **k):          # pointed arch of half span a above ys: two cylinders
        return grp(n, [cyl("l", [a*.7, ys, z], a*1.7, d, c, axis="z"), cyl("r", [-a*.7, ys, z], a*1.7, d, c, axis="z", mode="intersect"),
                       box("upper", [0, ys+a*2, z], [a*4, a*4, d+.1], c, mode="intersect")], **k)
    face = [grp("Rib", [arch("outer", .2, 2.3, .31, .07, STONE_L),
                        grp("inner", [arch("hole", .145, 2.3, .31, .2, STONE_D), box("jambs", [0, 2.2, .31], [.29, .2, .2], STONE_D)], mode="sub"),
                        box("trim", [0, 2.0, .31], [.8, .6, .4], STONE_L, mode="sub")])]
    s.append(turned("Arches", face))
    niche = [box("recess", [0, 1.36, .21], [.22, 1.6, .09], STONE_D), arch("point", .11, 2.16, .21, .09, STONE_D),
             arch("tym", .145, 2.3, .3, .1, STONE_D), box("tym_low", [0, 2.2, .3], [.29, .2, .1], STONE_D)]
    s += [turned("Niches", [grp("n", niche, mode="sub")]) | {"mode": "sub"}]
    s += [box("drum_joint", [0, 1.38, 0], [1, .012, 1], JOINT, mode="seam", blend=.016),
          abacus(3.0, .84), box("band", [0, 2.76, 0], [.66, .06, .66], STONE_L, round=.25)]
    return "Clustered pier. Mass: square core, plinth, head block. Repeats: four corner shafts and four faces turned about y. Cut: pointed panels per face. Joints: drum seam.", [L("Stone", s)]


def column_foliate():
    s = [square_base(),
         cyl("shaft", [0, 1.33, 0], .25, 1.72, STONE),
         box("drum", [0, 1.32, 0], [1, .012, 1], JOINT, mode="seam", blend=.018),
         box("drum2", [0, .66, 0], [1, .01, 1], JOINT, mode="seam", blend=.01),
         lathe("necking", [0, 2.19, 0], [[.255, -.04], [.3, 0], [.265, .04]], STONE_L),
         lathe("bell", [0, 2.495, 0], [[.245, -.275], [.248, -.07], [.265, .1], [.33, .25], [.34, .275]], STONE),
         acanthus_row("Lower", 2.21, .29, 0, 7),
         acanthus_row("Upper", 2.37, .28, 22.5, 11),
         turned("Volutes", [grp("v", volute("v", .105, .08), at=[0, 2.67, .47], rotate=[0, 90, 0]),
                            spl("stalk", [[0, 2.5, .27, .03], [0, 2.66, .34, .03], [0, 2.765, .46, .025]], STONE_L)], (45, 135, 225, 315)),
         abacus(3.0)]
    return "Leaf-capital column. Mass: turned base, drum shaft, bell. Repeats: one leaf round two rows, one volute at four corners. Cut: leaf veins, spirals. Joints: drum seams.", [L("Stone", s)]


def column_twisted():
    R, y0, y1, turns = .245, .46, 2.34, 1.15
    s = [square_base(w=.76), cyl("shaft", [0, 1.4, 0], R, 1.88, STONE)]
    for i in range(6):
        pts = []
        for j in range(20):
            f = j/19; a = math.radians(i*60)+f*turns*2*math.pi; y = y0+.06+f*(y1-y0-.1)
            pts.append([(R+.022)*math.cos(a), y, -(R+.022)*math.sin(a), .066 if 0 < j < 19 else .03])
        s.append(spl(f"flute{i}", pts, STONE_D, mode="sub", blend=.012))
    s += [lathe("foot_ring", [0, .53, 0], [[.27, -.045], [.29, 0], [.26, .045]], STONE_L),
          lathe("necking", [0, 2.34, 0], [[.255, -.045], [.305, 0], [.265, .045]], STONE_L),
          lathe("bell", [0, 2.55, 0], [[.245, -.2], [.25, -.06], [.29, .09], [.36, .19], [.365, .21]], STONE),
          leaf_row_small("Leaves", 2.37, .235, 8, 0, .3, .16, .1),
          leaf_row_small("Tongues", 2.37, .22, 8, 22.5, .34, .11, .09),
          abacus(3.0, .82)]
    return "Twisted column. Mass: turned base, shaft, bell. Cut: six helical flutes. Repeats: leaves round the bell. Joints: at the mouldings.", [L("Stone", s)]


def corbel_scroll():
    hw = .19
    s = [box("back", [0, .5, .035], [.52, 1.0, .07], STONE_D, round=.03),
         box("back_bed", [0, .33, 0], [.6, .012, .2], JOINT, mode="seam", blend=.01),
         box("back_bed2", [0, .66, 0], [.6, .012, .2], JOINT, mode="seam", blend=.01)]
    # the S as one carved piece: (z, y) side profile extruded along x
    body = [box("spine", [0, .5, .2], [2*hw, .72, .3], STONE),
            cyl("hollow", [0, .2, .62], .35, 1, STONE, axis="x", mode="sub"),
            cyl("belly", [0, .66, .33], .2, 2*hw, STONE, axis="x"),
            cyl("heel", [0, .2, .17], .11, 2*hw, STONE, axis="x", blend=.04)]
    def spiral(n, cz, cy, r0, r1, a0, turns, d):
        pts = []
        for i in range(20):
            f = i/19; a = math.radians(a0+d*f*turns*360); r = r0+(r1-r0)*f
            pts.append([hw, cy+r*math.sin(a), cz+r*math.cos(a), .016 if i else .01])
        return spl(n, pts, JOINT, mode="sub", mirror="x")
    body += [spiral("spiral_top", .33, .66, .165, .035, 250, 1.6, -1), spiral("spiral_low", .17, .2, .085, .02, 90, 1.3, 1),
             spl("sweep", [[hw, .5, .27, .014], [hw, .42, .2, .016], [hw, .32, .17, .012]], JOINT, mode="sub", mirror="x"),
             ball("eye", [hw, .66, .33], [.05, .065, .065], STONE_L, mirror="x")]
    s.append(grp("Scroll", body))
    s += [grp("Roll", [cyl("roll", [0, .17, .22], .09, .44, STONE_L, axis="x", round=.15),
                       cyl("collar", [.08, .17, .22], .104, .04, STONE, axis="x", round=.4, mirror="x"),
                       cyl("boss", [.225, .17, .22], .05, .03, STONE, axis="x", round=.4, mirror="x")])]
    front = [[0, .79, .48, .065], [0, .68, .51, .1], [0, .54, .46, .085], [0, .43, .35, .06], [0, .33, .29, .045], [0, .25, .28, .035]]
    s += [grp("Leaf", [spl("blade", front, STONE_L),
                       spl("side", [[.07, .78, .49, .035], [.115, .66, .5, .04], [.1, .52, .43, .03], [.05, .4, .32, .024]], STONE_L, mirror="x", blend=.012),
                       spl("vein", [[x, y, z+r, .012] for x, y, z, r in front[1:]], JOINT, mode="sub", blend=.006)])]
    s += [grp("Slab", [box("m1", [0, .855, .27], [.48, .045, .54], STONE, round=.2),
                       box("m2", [0, .9, .29], [.54, .05, .58], STONE_L, round=.3),
                       box("top", [0, .99, .32], [.64, .14, .64], STONE_L, round=.04),
                       box("j", [.11, .99, .32], [.012, .2, .8], JOINT, mode="seam", blend=.009),
                       box("j2", [-.17, .99, .32], [.012, .2, .8], JOINT, mode="seam", blend=.009),
                       box("nick", [-.32, 1.06, .64], [.06, .05, .06], STONE_L, mode="sub", rotate=[30, 45, 30])])]
    return "Scroll corbel, back on z = 0. Mass: S side profile extruded. Cut: two spirals per side, leaf vein. Symmetry: x. Joints: slab and back seams.", [L("Stone", s)]


def coursed(n, x, w, y0, y1, z, d, h=.22, c=STONE, seed=1):
    """Coursed block of stone centred on (x, z): bed joints all round, head joints staggered on all four faces (two repeats)."""
    r = random.Random(seed); m = max(1, round((y1-y0)/h)); h = (y1-y0)/m
    kids = [box("body", [x, (y0+y1)/2, z], [w, y1-y0, d], c)]
    cuts = []
    if m > 1:
        frame = grp("frame", [box("o", [0, 0, 0], [w+.2, .022, d+.2], JOINT), box("i", [0, 0, 0], [w-.05, .1, d-.05], JOINT, mode="sub")])
        cuts.append(grp("beds", [frame], at=[x, (y0+y1)/2, z], repeat=lin(ny=m-1, sy=h)))
    for par, fx, fz in ((0, (-.14,), (.12,)), (1, (.2, -.3), (-.2,))):
        k = (m+1-par)//2
        if not k: continue
        heads = [box(f"f{i}", [x+f*w, 0, z+d/2], [.022, h, .045], JOINT) for i, f in enumerate(fx)]
        heads += [box(f"b{i}", [x-f*w, 0, z-d/2], [.022, h, .045], JOINT) for i, f in enumerate(fx)]
        heads += [box(f"s{i}", [x+w/2, 0, z+f*d], [.045, h, .022], JOINT) for i, f in enumerate(fz)]
        heads += [box(f"t{i}", [x-w/2, 0, z-f*d], [.045, h, .022], JOINT) for i, f in enumerate(fz)]
        mid = y0+h*(par+.5)+(k-1)*h
        cuts.append(grp(f"heads{par}", [grp("row", heads)], at=[0, mid, 0], repeat=lin(ny=k, sy=2*h)))
    kids.append(grp("cuts", cuts, mode="sub"))
    return grp(n, kids)


def weathering(n, x, w, y, z_back, z_front, h, lip=.05):
    """Sloped cap stone from z_back (height y+h) down to z_front, overhanging by lip."""
    D = z_front+lip-z_back; a = math.degrees(math.atan2(h-.06, D))
    return grp(n, [box("stone", [x, y+h/2, z_back+D/2], [w+2*lip, h, D], STONE_L, round=.02),
                   box("slope", [x, y+h+.5*math.cos(math.radians(a))-(h-.06)/2, z_back+D/2+.5*math.sin(math.radians(a))], [w+.4, 1, D*2], STONE_L, mode="sub", rotate=[a, 0, 0]),
                   box("mid", [x, y+h/2, z_back+D/2], [.016, h+.2, D+.2], JOINT, mode="seam", blend=.016),
                   box("course", [x, y+h*.5, z_back+D*.55], [w+.4, h+.4, .014], JOINT, mode="seam", blend=.014)])


def buttress_stepped():
    s = [coursed("Wall", 0, .7, .3, 2.76, -.27, .34, h=.246, seed=2),
         box("plinth_back", [0, .15, -.27], [.84, .3, .48], STONE_D, round=.06),
         box("plinth_front", [0, .15, .26], [.72, .3, .74], STONE_D, round=.06),
         grp("plinth_joints", [box("a", [.12, .15, .63], [.022, .32, .06], JOINT), box("b", [.36, .15, .25], [.06, .32, .022], JOINT, mirror="x")], mode="sub")]
    # long courses of the bonded edge stand .03 proud of the wall; the short ones are the wall itself
    s.append(grp("Quoins", [box("long", [.355, 0, -.27], [.05, .224, .342], STONE_L, round=.08)], at=[0, .3+.246*4.5, 0], mirror="x", repeat=lin(ny=5, sy=.492)))
    s += [box("top_l", [-.24, 2.88, -.27], [.44, .24, .4], STONE_L, round=.08), box("top_m", [.14, 2.885, -.27], [.3, .25, .4], STONE, round=.08),
          box("top_r", [.4, 2.875, -.28], [.2, .23, .38], STONE_L, round=.08),
          coursed("Stage1", 0, .56, .3, 1.02, .2, .64, h=.24, seed=3), weathering("Cap1", 0, .56, 1.02, -.12, .52, .3),
          coursed("Stage2", 0, .52, 1.02, 2.0, .09, .42, h=.245, seed=4), weathering("Cap2", 0, .52, 2.0, -.12, .3, .26),
          coursed("Stage3", 0, .48, 2.0, 2.36, -.02, .24, h=.18, seed=5), weathering("Cap3", 0, .48, 2.36, -.12, .1, .24)]
    return "Stepped buttress. Mass: toothed wall strip and three set-back stages. Repeats: courses, teeth. Cut: joints. Symmetry: mostly x.", [L("Stone", s)]


def buttress_flying():
    px, pw, pd = -1.38, .62, .62
    cx, cy, Ri = 1.75, -.6, 3.1; Ro = Ri+.25
    xa, xb = px+pw/2-.05, 1.65                                   # arch from the pier face to its cut end
    ya, yb = 1.78, 3.08                                          # underside of the coping at both ends
    a = math.degrees(math.atan2(yb-ya, xb-xa)); ln = math.hypot(xb-xa, yb-ya); u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    mid = ((xa+xb)/2, (ya+yb)/2)
    off = lambda t, q: [mid[0]+u[0]*t-u[1]*q, mid[1]+u[1]*t+u[0]*q]
    arch = [box("web", [(xa+xb)/2, 1.8, 0], [xb-xa, 3.0, .36], STONE),
            box("ring_proud", [(xa+xb)/2, 1.8, 0], [xb-xa, 3.0, .44], STONE_L),
            cyl("ring_clip", [cx, cy, 0], Ro, 1, STONE, axis="z", mode="sub")]
    ring_ = [box("body", [(xa+xb)/2, 1.8, 0], [xb-xa, 3.0, .44], STONE_L), cyl("outer", [cx, cy, 0], Ro, 1, STONE_L, axis="z", mode="intersect")]
    for i, t in enumerate(range(101, 170, 8)):
        c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
        ring_.append(box(f"joint{i}", [cx+(Ri+.14)*c, cy+(Ri+.14)*s_, 0], [.3, .022, .6], JOINT, rotate=[0, 0, t], mode="sub"))
    web = [box("web", [(xa+xb)/2, 1.8, 0], [xb-xa, 3.0, .36], STONE), cyl("over", [cx, cy, 0], Ro, 1, STONE, axis="z", mode="sub"),
           box("bed", [(xa+xb)/2+.2, 2.82, 0], [xb-xa, .022, .6], JOINT, mode="seam", blend=.018)]
    web += [box(f"head{i}", [x, y, 0], [.022, h, .6], JOINT, mode="seam", blend=.018) for i, (x, y, h) in enumerate([(1.2, 3.0, .34), (.8, 2.65, .34), (-.72, 2.05, .5)])]
    half = lambda m: box(m, off(0, -2)+[0], [6, 4, 2], STONE, rotate=[0, 0, a], mode="intersect")
    s = [grp("Arch", [grp("Ring", ring_), grp("Web", web),
                      cyl("intrados", [cx, cy, 0], Ri, 1, STONE_D, axis="z", mode="sub"), half("slope")])]
    cop = [box("coping", off(.02, .07)+[0], [ln+.06, .15, .54], STONE_L, rotate=[0, 0, a], round=.12)]
    cop += [box(f"cj{i}", off(t, .07)+[0], [.02, .3, .8], JOINT, rotate=[0, 0, a], mode="seam", blend=.022) for i, t in enumerate((-1.0, -.45, .1, .66, 1.22))]
    cop += [box("chip", off(.4, .15)+[.27], [.12, .06, .08], STONE_L, rotate=[20, 30, a+30], mode="sub")]
    s.append(grp("Coping", cop))
    gy, gh = 2.14, .56
    s += [box("plinth", [px, .15, 0], [pw+.16, .3, pd+.16], STONE_D, round=.06),
          grp("plinth_joints", [box("a", [px+.1, .15, (pd+.16)/2], [.022, .32, .06], JOINT, mirror="z")], mode="sub"),
          coursed("Pier", px, pw, .3, 2.02, 0, pd, h=.245, seed=7),
          box("cornice", [px, 2.08, 0], [pw+.12, .12, pd+.12], STONE_L, round=.15)]
    W, D = pw+.06, pd+.06
    ang = math.degrees(math.atan2(gh, W/2))
    def gable(n, lift, ww, dd, c, extra=()):
        def cut(m, sg):
            aa = math.radians(ang)
            return box(m, [px-sg*math.sin(aa)*1.0, gy+gh+lift-math.cos(aa)*1.0, 0], [3, 2, 2], c, rotate=[0, 0, -sg*ang], mode="intersect")
        return grp(n, [box("block", [px, gy+.5, 0], [ww, 1.0, dd], c), cut("r", 1), cut("l", -1), *extra])
    tri = grp("window", [S("prism", "tri", [0, 0, 0], [.2, .3, .18], JOINT, axis="z")], at=[px, gy+.2, D/2], mode="sub")
    s += [gable("Gable", -.06, pw, pd, STONE, [box("panel", [px, gy+.2, pd/2], [.09, .16, .08], JOINT, mode="sub", mirror="z"),
                                              box("point", [px, gy+.28, pd/2], [.064, .064, .08], JOINT, rotate=[0, 0, 45], mode="sub", mirror="z")]),
          gable("Roof", .06, pw+.16, pd+.1, STONE_D, [grp("under", [box("u", [px, gy+.5, 0], [pw+.3, 1.0, pd-.02], STONE_D),
                box("r", [px-math.sin(math.radians(ang)), gy+gh-.06-math.cos(math.radians(ang)), 0], [3, 2, 2], STONE_D, rotate=[0, 0, -ang], mode="intersect"),
                box("l", [px+math.sin(math.radians(ang)), gy+gh-.06-math.cos(math.radians(ang)), 0], [3, 2, 2], STONE_D, rotate=[0, 0, ang], mode="intersect")], mode="sub")]),
          box("ridge", [px, gy+gh+.03, 0], [.09, .09, pd+.14], STONE_L, round=.3),
          ball("finial", [px, gy+gh+.11, pd/2+.02], [.11, .13, .11], STONE_L)]
    return "Flying buttress. Mass: coursed pier with gable cap, half arch. Cut: intrados, radial joints. Trim: web and ring clipped to the slope; coping along it.", [L("Stone", s)]


def post_timber_braced():
    s = [box("post", [0, 1.335, 0], [.26, 2.67, .26], OAK, round=.1),
         grp("post_cracks", [box("c1", [.04, .85, .13], [.012, .7, .05], OAK_D, rotate=[0, 0, 1.5]), box("c2", [-.05, 1.9, .13], [.01, .4, .04], OAK_D, rotate=[0, 0, -2]),
                             box("c3", [.13, .5, -.03], [.05, .55, .012], OAK_D, rotate=[1.5, 0, 0]), box("c4", [-.03, .28, -.13], [.012, .5, .05], OAK_D),
                             box("foot_nick", [.13, 0, .13], [.09, .14, .09], OAK_D, rotate=[25, 45, 20])], mode="sub"),
         grp("Beam", at=[0, -.05, 0], kids=[box("beam", [0, 2.85, 0], [2.4, .27, .28], OAK_L, round=.08),
                      grp("cracks", [box("c1", [.55, 2.87, .14], [.9, .012, .05], OAK_D, rotate=[0, 0, 1]), box("c2", [-.75, 2.8, .14], [.6, .01, .04], OAK_D, rotate=[0, 0, -1.5]),
                                     box("c3", [-.3, 2.985, .03], [1.0, .05, .012], OAK_D), box("e1", [1.2, 2.88, .02], [.14, .015, .34], OAK_D, rotate=[0, 0, 8]),
                                     box("e2", [-1.2, 2.82, -.02], [.18, .018, .34], OAK_D, rotate=[0, 0, -6]), box("nick", [-1.2, 2.985, .14], [.12, .07, .09], OAK_D, rotate=[30, 30, 40])], mode="sub")])]
    brace = [grp("arc", [cyl("o", [.84, 1.82, 0], .84, .18, OAK, axis="z"), cyl("i", [.84, 1.82, 0], .69, .4, OAK, axis="z", mode="sub"),
                     box("quarter", [.42, 2.265, 0], [.84, .89, .4], OAK, mode="intersect")]),
             cyl("peg_low", [.17, 1.9, 0], .028, .24, OAK_D, axis="z", round=.3), cyl("peg_high", [.73, 2.6, 0], .028, .24, OAK_D, axis="z", round=.3)]
    s += [grp("Braces", brace, at=[0, -.05, 0], mirror="x"),
          cyl("peg_top", [.06, 2.8, 0], .032, .33, OAK_D, axis="z", round=.3), cyl("peg_top2", [-.06, 2.8, 0], .032, .33, OAK_D, axis="z", round=.3)]
    return "Braced timber post. Mass: post and cross beam. Symmetry: braces in x. Cut: checks, end splits. Added: pegs.", [L("Wood", s)]


if __name__ == "__main__":
    fs = [pier_clustered, column_foliate, column_twisted, corbel_scroll, buttress_flying, buttress_stepped, post_timber_braced]
    for f in fs:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        d = ROOT/"fantasy/architecture/columns"/f.__name__; (d/"candidates").mkdir(exist_ok=True)
        rec = ROOT/f"_scratch/fa11/{f.__name__}.n"                # remember which candidate number is ours
        if not rec.exists():
            i = 1
            while (d/f"candidates/c{i:02}.json").exists(): i += 1
            rec.write_text(f"c{i:02}")
        about, layers = f(); (d/f"candidates/{rec.read_text()}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(f.__name__, rec.read_text())
