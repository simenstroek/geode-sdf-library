"""HE46 Indian doorway, door, jharokha, chhatri, marble dome, peacock panel, tiered temple roof, makara spout.
Usage: python tools/designs/he46.py [type ...]   (writes the candidate number in NUM)

New here: vine() a running scroll border, foils()/arch() a round nine-lobed arch with an ogee tip, lens() a leaf with a cut vein, flower()."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from sh29 import (RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS, CARVED, M, tags, bx, disc, turned, sq, octa, sin, cos, count, R, r4, pointed, cx, ringz)
from sh32 import spl, spiral, polar, bud, dome, lotus_cap, post_col
from beasts import Hide, lay, groove, front, side, over, look, unit
from he01 import frame
from he41 import clean
from he16 import up as up_
def up(x, f):
    """he16.up, but the number of corners of a polygon stays."""
    if isinstance(x, list): return [up(q, f) for q in x]
    k = x.get("children"); n = x.get("points"); y = up_({a: b for a, b in x.items() if a != "children" and not (a == "points" and isinstance(n, int))}, f)
    if isinstance(n, int): y["points"] = n
    if k is not None: y["children"] = up(k, f)
    return y
X, Z, XZ = dict(mirror="x"), dict(mirror="z"), dict(mirror="xz")

# ---------------------------------------------------------------- shared carving, all facing +z
def lens(n, x, y, ln, wd, a, c, cd, th=.05, z=0.):
    """Leaf lying on a face, its root at (x, y), pointing along a (0: +x, 90: up), with a cut vein."""
    return grp(n,
               [ball("l", [0, r4(ln/2), 0], R([wd, ln, th]), c), box("v", [0, r4(ln*.46), r4(th*.52)], R([wd*.16, ln*.72, th*.36]), cd, mode="sub")], at=R([x, y, z]), rotate=[0, 0, r4(a-90)])
def frond(n, x, y, ln, a, hand, c, z=0., w=None, k=3, fan=34, flat=1.):
    """Carved leaf of k plump lobes fanning from one root, tips bent towards hand (1: left)."""
    w = w or ln*.15; out = []
    for i in range(k):
        b = a+fan*(i-(k-1)/2); l = ln*(1 if i == (k-1)//2+(hand > 0)*0 or k == 1 else .78); p = lambda t, tw: (x+l*t*cos(b+hand*tw), y+l*t*sin(b+hand*tw))
        out.append(spl(f"{n}_{i}", [(*p(0, 0), z, w*.55), (*p(.36, -6), z, w), (*p(.72, 4), z, w*.85), (*p(1, 20), z, .010)], c))
    return out
def curl2(n, x, y, r, a0, hand, turns, w, c, z=0., lead=(), r1=.28, m=10):
    """Flat scroll from its rim inwards, after the points `lead`."""
    N = max(6, int(turns*m)); rr = lambda i: r*(1-(1-r1)*i/N); an = lambda i: a0+hand*360*turns*i/N
    return spl(n, [(p, q, z, w*.9) for p, q in lead]+[(x+rr(i)*cos(an(i)), y+rr(i)*sin(an(i)), z, w*(1-.25*i/N)) for i in range(N+1)], c)
def flower(n, x, y, r, c, cd, m=8, z=0., th=.05):
    """Open blossom: m petals round a sunk eye with a boss."""
    w = 2*r*.62*math.tan(math.pi/m)*1.02
    return grp(n, [cyl("disc", [0, 0, 0], r4(r*.62), r4(th*.7), cd, axis="z"), ball("petal", [0, 0, 0], R([w, r*.80, th]), c, repeat=rad(m, r4(r*.60), "z")), cyl("ring", [0, 0, r4(th*.15)], r4(r*.30), r4(th*.95), cd, axis="z", round=.2), ball("eye", [0, 0, r4(th*.45)], R([r*.40, r*.40, th*.7]), c)], at=R([x, y, z]))
def vine(n, ln, hw, k, c, cd, z=0., w=.017, th=.05):
    """Running scroll along y, centred on the origin, ln long, half width hw, k whole waves: a waving stem, a curl with a bud in every hollow, leaves in the corners. Ends run on."""
    P = ln/k; h = P/2; A = hw*.70; r = min(hw*.62, h*.42); pts = [(-A*math.sin(math.pi*u/h), u-ln/2, z, w) for u in np.linspace(0, ln, k*8+1)]
    unit = []
    for i, s in enumerate((1, -1)):
        yc = -h/2+i*h; a = lambda d: d if s > 0 else 180-d
        unit += [curl2(f"curl{i}", s*hw*.26, yc+h*.04, r, a(225), -s, 1.1, w*.9, c, z, lead=[(-s*hw*.10, yc-h*.47)], r1=.46), ball(f"bud{i}", R([s*hw*.26, yc+h*.04, z]), R([r*.66, r*.66, th]), c),
                 *frond(f"leaf{i}", s*hw*.18, yc-h*.47, hw*.66, a(8), s, c, z, hw*.13, 2, 50)]
    return grp(n, [spl("stem", pts, c), grp("curls", unit, repeat=lin(1, k, 1, 0, r4(P), 0))])

# ---------------------------------------------------------------- shared: the round cusped arch
def foils(Ax, Ay, y0, m, t1=73.):
    """m lobe centres a flank at even spacing on an ellipse, from the springing up; also their spacing."""
    t = np.linspace(0, math.radians(t1), 400); p = np.c_[Ax*np.cos(t), y0+Ay*np.sin(t)]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.linspace(s[-1]*.04, s[-1], m); return [(float(np.interp(a, s, p[:, 0])), float(np.interp(a, s, p[:, 1]))) for a in q], s[-1]*.96/(m-1)
def arch(n, Ax, Ay, y0, m, d, c, g=0., jamb=None, ybot=0., z=0., tip=.17, t1=73., **k):
    """Prism (along z, d deep) of a round arch with m lobes a flank and an ogee tip; g grows it. jamb: half width of the straight sides."""
    pts, st = foils(Ax, Ay, y0, m, t1); r = st*.575+g; top = pts[-1][1]+st*.44; s = tip*1.42
    kids = [S("cylinder", "core", R([0, y0, 0]), R([2*(Ax+.03+g*.8), d, 2*(Ay+.03+g*.8)]), c, axis="z")]
    kids += [cyl(f"lobe{i}", R([x, y, 0]), r4(r), d, c, axis="z", mirror="x") for i, (x, y) in enumerate(pts)]
    kids.append(grp("tip", [box("dia", R([0, top+g*1.1, 0]), R([s+g*.6, s+g*.6, d]), c, rotate=[0, 0, 45]), cyl("hollow", R([tip*.98+g*.5, top+tip*.98+g*1.4, 0]), r4(tip*.86), d+1, c, axis="z", mode="sub", mirror="x")]))
    kids.append(bx("fill", -.12, .12, top-.35, top, -d/2, d/2, c))
    if jamb: kids.append(bx("legs", -jamb-g, jamb+g, ybot, y0, -d/2, d/2, c))
    return grp(n, kids, at=R([0, 0, z]), **k)

# ================================================================ PART 1
def doorway_cusped_red():
    C, D, E, J = RED, RED_D, RED_L, RED_J; W, H, F = 1.30, 2.90, 1.00; Ht = 2.60; h = .345; q = (.70, .87, 1.36, 4)
    a = lambda n, g, z0, z1, c, jamb=None, **k: arch(n, *q, z1-z0, c, g=g, jamb=jamb, ybot=-.2, z=(z0+z1)/2, **k)
    body = [bx("frame", -W, W, 0, H, -h, h, C, .01), bx("band_v", 1.055, 1.245, -.1, H-.055, h-.035, h+.2, D, 0, mode="sub", **XZ), bx("band_h", -1.245, 1.245, Ht+.055, H-.055, h-.035, h+.2, D, 0, mode="sub", **Z),
            bx("step", -F, F, -.1, Ht, h-.040, h+.2, C, 0, mode="sub", **Z), bx("step2", -F+.035, F-.035, -.1, Ht-.035, h-.075, h+.2, D, 0, mode="sub", **Z), a("opening", 0, -1, 1, C, .80, mode="sub")]
    v = vine("v", 2.34, .095, 6, E, J, th=.046)
    face = [grp("vine_side", [v], at=[1.15, 1.55, h-.030], **X), grp("vine_top", [vine("t", 2.12, .095, 6, E, J, th=.046)], at=[0, 2.75, h-.030], rotate=[0, 0, 90]), flower("corner", 1.15, 2.75, .095, E, J, 8, h-.030)]
    face[2]["mirror"] = "x"
    face.append(grp("border_foot", [bx("block", 1.0, W, 0, .375, .2, h, C, 0), bx("sunk", 1.06, 1.24, .06, .315, h-.012, 1, D, 0, mode="sub"), flower("f", 1.15, .1875, .080, E, J, 8, h-.016, .036)], **X))
    # mouldings of the arch: a broad band and a thin bead on its edge
    face += [grp("arch_band", [a("o", .060, .2, .300, C), bx("up", -1, 1, 1.24, 2.56, 0, 1, C, mode="intersect"), a("i", -.002, -1, 1, C, .80, mode="sub")]),
             grp("arch_bead", [a("o", .024, .2, .325, E), bx("up", -1, 1, 1.24, 2.56, 0, 1, E, mode="intersect"), a("i", -.004, -1, 1, E, .80, mode="sub")])]
    st = [(.962*cos(t), 1.36+1.135*sin(t)) for t in (4, 13, 24, 35, 46, 57, 68, 78, 85)]
    sp = [spl("stem", [(x, y, 0, .017) for x, y in st], E), flower("rose", .795, 2.385, .125, E, J, 10, 0, .055),
          curl2("s0", .490, 2.468, .076, -20, 1, 1.35, .016, E, lead=[(.70, 2.13), (.665, 2.25), (.60, 2.36)]), curl2("s1", .270, 2.520, .040, -30, 1, 1.05, .014, E, lead=[(.46, 2.36), (.36, 2.45)]),
          curl2("s2", .890, 2.105, .070, 120, -1, 1.35, .016, E, lead=[(.74, 2.085), (.80, 2.17)]), curl2("s3", .930, 1.900, .036, 130, -1, 1.05, .013, E, lead=[(.85, 1.90), (.88, 1.93)]),
          *[ball(f"b{i}", [x, y, 0], [r, r, .05], E) for i, (x, y, r) in enumerate(((.490, 2.468, .05), (.270, 2.520, .03), (.890, 2.105, .045), (.930, 1.900, .028)))],
          spl("stalk", [(.735, 2.09, 0, .015), (.775, 2.19, 0, .015), (.79, 2.30, 0, .015)], E),
          *[q_ for i, (x, y, ln, an, hd, k_, w_) in enumerate(((.640, 2.335, .165, 78, -1, 3, .026), (.895, 2.455, .105, 58, 1, 3, .021), (.785, 2.235, .125, 22, 1, 2, .024), (.555, 2.315, .125, 158, -1, 2, .022), (.855, 1.965, .105, 28, 1, 2, .021), (.905, 1.770, .105, 62, 1, 2, .019), (.945, 1.62, .10, 88, 1, 1, .018), (.225, 2.475, .10, 150, -1, 2, .018), (.70, 2.46, .10, 100, -1, 2, .02))) for q_ in frond(f"f{i}", x, y, ln, an, hd, E, 0, w_, k_)]]
    face.append(grp("Spandrel", [grp("carving", sp, at=[0, 0, .278]), a("clear", .058, -1, 1, D, mode="sub"), bx("field", 0, .966, 1.2, 2.566, 0, 1, D, 0, mode="intersect")], **X))
    # jambs: a slim pilaster with beads, cap and foot
    face += [grp("jambs", [bx("strip", .80, .965, 0, 1.24, .2, .295, C, 0), bx("bead0", .80, .835, .2, 1.16, .28, .322, E, .3), bx("bead1", .925, .960, .2, 1.16, .28, .315, E, .3), bx("bead2", .862, .898, .2, 1.16, .28, .308, D, .3),
                           bx("cap0", .785, .975, 1.140, 1.175, .2, .325, E, .3), bx("cap1", .790, .970, 1.170, 1.225, .2, .315, C, .1), bx("cap2", .775, .985, 1.220, 1.270, .2, .338, E, .15),
                           bx("foot", .785, .985, 0, .20, .2, .338, C, .04), bx("foot_line", .79, .98, .195, .235, .2, .325, E, .3)], **X)]
    sh = body+[grp("Faces", face, mirror="z")]
    about = ("Mass: one red sandstone frame 2.6 x 2.9 x .69 m. Cut right through: a round arch of nine lobes (four a flank and an ogee tip) on straight jambs, 1.6 wide. Cut in both faces: a sunk border and a stepped, sunk spandrel field. Carved: a running vine with curls, buds and leaves round the border, a blossom in each corner, a moulded band and bead that follow the lobes, spandrels with a big blossom and a stem of scrolls, slim jamb pilasters with caps and feet. Both faces alike; the wall's cut runs behind the border.")
    return about, tags("door", ["cusped arch", "scalloped arch", "mughal arch", "red sandstone doorway", "archway", "palace gate"], "opening", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"], cut={"shape": "rect", "at": [0, 0, 0], "size": [2.30, 2.75]}), [L("Stone", sh, .8)]

BRONZE, BRONZE_L, BRONZE_D = "#8a6d3a", "#a5854a", "#5e4926"
def door_panelled_indian():
    C, D, E, J = "#70432a", "#4a2c1b", "#8a5735", "#3a2215"; W, H, F, Ft, h = .90, 2.60, .62, 2.31, .345; bm = (.69+.855)/2; bt = (Ft+.07+H-.045)/2
    fr = [bx("frame", -W, W, 0, H, -h, h, C, .012), bx("opening", -F, F, -.1, Ft, -1, 1, C, 0, mode="sub"), bx("band_v", .69, .855, -.1, H-.045, h-.035, 1, D, 0, mode="sub", **XZ), bx("band_h", -.855, .855, Ft+.07, H-.045, h-.035, 1, D, 0, mode="sub", **Z),
          bx("rebate", -F-.030, F+.030, -.1, Ft+.030, h-.045, 1, C, 0, mode="sub", **Z), bx("groove", -F-.050, F+.050, -.1, Ft+.050, h-.012, 1, C, 0, mode="sub", **Z)]
    wv = vine("v", 2.08, .078, 6, E, J, w=.0145, th=.044)
    face = [grp("vine_side", [wv], at=[r4(bm), 1.40, h-.030], **X), grp("vine_top", [vine("t", 1.50, .078, 4, E, J, w=.0145, th=.044)], at=[0, r4(bt), h-.030], rotate=[0, 0, 90]), flower("corner", bm, bt, .080, E, J, 8, h-.030)]
    face[2]["mirror"] = "x"
    face.append(grp("border_foot", [bx("block", F+.050, W, 0, .375, .2, h, C, 0), bx("sunk", .695, .850, .06, .315, h-.012, 1, D, 0, mode="sub"), flower("f", bm, .1875, .066, E, J, 8, h-.016, .036)], **X))
    face += [grp("beads", [bx("v", F-.004, F+.024, 0, Ft+.024, h-.075, h-.030, E, .4, mirror="x"), bx("h", -F, F, Ft-.004, Ft+.024, h-.075, h-.030, E, .4)])]
    fr += [grp("Faces", face, mirror="z"), bx("stop", F-.030, F+.01, 0, Ft+.01, -.02, .088, C, .05, mirror="x"), bx("stop_top", -F-.01, F+.01, Ft-.030, Ft+.01, -.02, .088, C, .05)]
    # leaves: x .004 .. .615, hung in the front half of the frame
    x0, x1, y0, y1, zb, zf = .003, .614, .008, 2.304, .090, .205; n = 4; rl = .115; pw = x1-x0-.19; ph = (y1-y0-rl*(n+1))/n; pt = ph+rl; xm, ym = (x0+x1)/2+.0, (y0+y1)/2; up = lin(1, n, 1, 0, r4(pt), 0)
    def leaf(sg):
        x0, x1 = (.003, .614) if sg > 0 else (-.614, -.003); xm = (x0+x1)/2
        w = [bx("slab", x0, x1, y0, y1, zb, zf, C, .02), box("sink", R([xm, ym, zf]), R([pw, ph, .10]), D, mode="sub", repeat=up), box("sink_back", R([xm, ym, zb]), R([pw, ph, .040]), D, mode="sub", repeat=up),
             box("lip", R([xm, ym, zf]), R([pw+.036, ph+.036, .026]), E, mode="sub", repeat=up)]
        w.append(grp("fields", [grp("f", [box("raised", [0, 0, 0], R([pw-.05, .034, ph-.05]), C, cone=.14)], at=[0, 0, r4(zf-.050+.014)], rotate=[90, 0, 0])], at=R([xm, ym, 0]), repeat=up))
        rails = lin(1, n+1, 1, 0, r4(pt), 0)
        # carved straps on the rails, tips pointed over the stiles
        w.append(grp("straps", [bx("bar", -.215, .215, -.026, .026, 0, .022, E, .15), box("point", [.215, 0, .011], [.0368, .0368, .022], E, rotate=[0, 0, 45], mirror="x"), box("cut", [0, 0, .024], [.34, .010, .012], J, mode="sub"), ball("lozenge", [0, 0, .016], [.085, .040, .026], E)], at=R([xm, ym, zf-.004]), repeat=rails))
        w.append(grp("hinge_line", [bx("groove", sg*.579-.004, sg*.579+.004, .13, 2.18, zf-.012, zf+.1, J, 0)], mode="sub"))
        m = [grp("bosses", [grp("boss", [turned("b", [(0, 0), (.098, .001), (.100, .008), (.092, .016), (.078, .018), (.074, .026), (.066, .030), (.055, .031), (.050, .034), (.049, .046), (.043, .060), (.030, .072), (.014, .078), (0, .079)], BRONZE_L), ball("bead", [0, .018, 0], [.020, .018, .020], BRONZE, repeat=rad(14, .085))], at=[0, 0, r4(zf-.022)], rotate=[90, 0, 0])], at=R([xm, ym, 0]), repeat=up)]
        for i, dx in enumerate((-.262, .262)): m.append(grp(f"studs{i}", [ball("s", [0, 0, 0], [.040, .040, .034], BRONZE_L), cyl("rose", [0, 0, -.004], .027, .012, BRONZE, axis="z")], at=R([xm+dx, ym, zf]), repeat=rails))
        if sg > 0:
            w += [bx("cover", -.026, .034, y0, y1, zf-.006, zf+.030, E, .25), ball("lozenges", R([.004, ym, zf+.027]), [.040, .110, .026], C, repeat=lin(1, 17, 1, 0, .130, 0))]
        return w, m
    wr, mr = leaf(1); wl, ml = leaf(-1)
    about = ("Mass: a teak frame 1.8 x 2.6 x .69 m round an opening 1.24 x 2.31, and two leaves each cut from one plank slab. Cut: a border band in both faces of the frame, four square panels in each leaf, sunk on front and back with a stepped lip and a bevelled raised field. Carved: a running vine with curls, buds and leaves in the band, a blossom in the corners. Added: straps with pointed ends on the rails, a cover strip with a row of leaf bosses on the right leaf, a turned bronze boss in every panel and studs on every rail end. The leaves are parts that swing on their outer edges.")
    lay = {"Wood": CARVED("teak"), "Wood_leaf_l": CARVED("teak"), "Wood_leaf_r": CARVED("teak"), "Bronze_leaf_l": M("bronze"), "Bronze_leaf_r": M("bronze")}
    parts = {"leaf_l": {"layers": ["Wood_leaf_l", "Bronze_leaf_l"], "joint": "hinge", "pivot": [-.614, 0, .09], "axis": [0, 1, 0]}, "leaf_r": {"layers": ["Wood_leaf_r", "Bronze_leaf_r"], "joint": "hinge", "pivot": [.614, 0, .09], "axis": [0, 1, 0]}}
    return about, tags("door", ["double door", "carved wooden door", "palace door", "studded door", "panelled door", "haveli door"], "opening", lay, setting=["palace", "home", "temple"], cut={"shape": "rect", "at": [0, 0, 0], "size": [1.55, 2.47]}, parts=parts), \
        [L("Wood", fr, .65), L("Wood_leaf_l", wl, .65), L("Wood_leaf_r", wr, .65), L("Bronze_leaf_l", ml, .3, 1), L("Bronze_leaf_r", mr, .3, 1)]

def lattice(n, w, h, t, c, p=.13, b=.030):
    """Pierced screen of crossing bars, w x h, centred on the origin, t thick, facing z."""
    k = int((w+h)/p*1.0)+1; ln = (w+h)*1.0
    return grp(n, [*[grp(f"d{a}", [box("bar", [0, 0, 0], R([ln, b, t]), c, repeat=lin(1, k, 1, 0, r4(p*.7071), 0))], rotate=[0, 0, a]) for a in (45, -45)], ball("knot", [0, 0, 0], R([b*2.0, b*2.0, t*1.35]), c, repeat=lin(int(w/p)+1, int(h/p)+1, 1, p, p, 0)),
                   box("clip", [0, 0, 0], R([w, h, t*2]), c, mode="intersect")])
def jharokha():
    C, D, E, J = BUFF, BUFF_D, BUFF_L, BUFF_J; zf = .76; xc = .74; fl = .99
    sh = [turned("bowl", [(0, .20), (.10, .205), (.19, .235), (.30, .29), (.40, .36), (.475, .44), (.515, .53), (.52, .62), (0, .621)], D)]
    # ribs of the bowl: one lobe a spline down the bowl
    tab = [(.10, .215), (.21, .25), (.32, .31), (.42, .39), (.485, .48), (.515, .57), (.52, .62)]
    sh.append(grp("bowl_ribs", [spl(f"rib{i}", [(*polar(r-.012, a, y), .075*r/.52+.004) for r, y in tab], C) for i, a in enumerate((8.18, 24.55, 40.9, 57.3, 73.6, 90))], mirror="x"))
    sh += [turned("drop", [(0, 0), (.018, .008), (.030, .030), (.022, .052), (.050, .066), (.072, .095), (.066, .125), (.040, .142), (.040, .156), (.098, .172), (.098, .196), (.070, .212), (.12, .235), (0, .236)], E),
           cyl("s0", [0, .630, 0], .56, .075, E, round=.1), bx("s1", -.64, .64, .660, .735, -.1, .64, C), bx("s2", -.74, .74, .730, .790, -.1, .74, E, .15), bx("s3", -.70, .70, .785, .850, -.1, .70, D),
           bx("s4", -.86, .86, .845, .925, -.1, .87, C, .03), bx("floor", -.90, .90, .920, fl, -.1, .91, E, .08)]
    tooth = lambda n, **k: grp(n, [ball("t", [0, .80, .815], [.085, .125, .07], C), ball("b", [0, .735, .815], [.034, .05, .034], E)], **k)
    sh += [tooth("fringe", repeat=lin(17, 1, 1, .100, 0, 0)), grp("fringe_side", [grp("t", [tooth("u", repeat=lin(8, 1, 1, .100, 0, 0))], at=[-.01, 0, .43], rotate=[0, 90, 0])], mirror="x")]
    sh += [grp("drops", [grp("d", [bud("b", 0, .05, .13, E)], at=[.80, .85, .81], rotate=[180, 0, 0])], mirror="x")]
    # columns, parapet, back
    sh += [grp("cols", [post_col("front", xc, fl, 2.10, zf, .066, C, E), post_col("back", xc, fl, 2.10, .09, .062, C, E)], mirror="x"), bx("back", -.72, .72, fl-.02, 2.6, -.1, .06, D)]
    def rail(n, w):
        return [bx("low", -w/2, w/2, fl-.01, fl+.075, -.045, .045, E, .1), bx("top", -w/2, w/2, 1.405, 1.475, -.060, .060, E, .2), bx("under", -w/2, w/2, 1.36, 1.41, -.040, .040, C, .1),
                bx("end", w/2-.09, w/2, fl, 1.40, -.036, .036, C, 0, mirror="x"), grp("jali", [lattice("l", w-.16, .31, .040, C, .115, .026)], at=[0, 1.215, 0])]
    sh += [grp("rail_front", rail("f", 1.40), at=[0, 0, zf+.01]), grp("rails_side", [grp("r", rail("s", .62), at=[xc+.01, 0, .425], rotate=[0, 90, 0])], mirror="x")]
    # arches under the curved eave: all clipped by its inside
    Ro, yc = 1.222, 1.598; inside = lambda c: cyl("under_eave", [0, yc, .5], Ro-.03, 3, c, axis="z", mode="intersect")
    af = lambda n, g, z0, z1, c, **k: arch(n, .47, .32, 2.10, 3, z1-z0, c, g=g, z=(z0+z1)/2, tip=.10, t1=70, **k)
    as_ = lambda n, g, d, c, **k: arch(n, .165, .27, 2.10, 2, d, c, g=g, tip=.075, t1=62, **k)
    front = [bx("slab", -.80, .80, 2.075, 2.82, .70, .82, C), bx("legs", -.60, .60, 2, 2.12, 0, 2, D, mode="sub"), af("cut", 0, .3, 1.2, D, mode="sub"), grp("rim", [af("o", .040, .6, .845, E), af("i", 0, 0, 2, E, mode="sub"), bx("l", -.7, .7, 2.12, 2.9, .6, 1, E, mode="intersect")])]
    side = [bx("slab", -.41, .40, 2.075, 2.72, -.06, .06, C), as_("cut", 0, 1, D, mode="sub"), grp("rim", [as_("o", .034, .165, E), as_("i", 0, 1, E, mode="sub"), bx("l", -.33, .33, 2.12, 2.9, 0, 1, E, mode="intersect")])]
    sp = [flower("rose", .60, 2.40, .066, E, J, 8, .82, .036), curl2("sc", .385, 2.585, .040, -30, 1, 1.05, .012, E, .82, lead=[(.54, 2.45), (.47, 2.515)]), curl2("sc2", .235, 2.655, .026, -30, 1, 1., .011, E, .82, lead=[(.36, 2.60), (.29, 2.625)]), *frond("lf", .47, 2.535, .10, 75, -1, E, .82, .016, 2, 40), *frond("lg", .640, 2.32, .11, 262, 1, E, .82, .017, 2, 30)]
    sh.append(grp("Arches", [*front, grp("sides", [grp("s", side, at=[xc, 0, .425], rotate=[0, 90, 0])], mirror="x"), grp("spandrel", sp, mirror="x"), bx("ceiling", -.76, .76, 2.60, 2.9, -.1, .78, D), inside(C)]))
    ring = lambda n, r0, r1, z0, z1, c: grp(n, [disc("o", 0, yc, r1, z0, z1, c), disc("i", 0, yc, r0, z0-1, z1+1, D, mode="sub"), bx("clip", -1.09, 1.09, 2.13, 3, -1, 2, c, mode="intersect")])
    eave = [ring("shell", Ro-.045, Ro+.025, -.1, 1.02, C), ring("lip", Ro-.062, Ro+.045, .975, 1.055, E), ring("rib0", Ro, Ro+.045, .52, .58, E), ring("rib1", Ro, Ro+.040, .06, .12, E)]
    sh += [grp("Eave", eave), grp("consoles", [spl("c", [(xc, 2.10, .80, .045), (xc, 2.24, .86, .042), (xc, 2.38, .93, .040), (xc, 2.47, .955, .040)], E)], mirror="x")]
    # drum and half dome against the wall
    sh += [turned("drum", [(0, 2.45), (.76, 2.451), (.76, 2.90), (0, 2.901)], C), turned("cornice", [(0, 2.885), (.79, 2.886), (.835, 2.91), (.835, 2.945), (.80, 2.965), (0, 2.966)], E),
           grp("leaves", [ball("leaf", [0, 2.80, 0], [.080, .150, .045], E, repeat=rad(40, .762))]),
           dome("dome", 2.955, .54, .845, 24, E, J, mid=.36), lotus_cap("cap", 3.455, .33, .12, 16, C, E),
           turned("finial", [(0, 3.55), (.075, 3.56), (.055, 3.60), (.105, 3.635), (.105, 3.655), (.05, 3.68), (.045, 3.695), (.072, 3.725), (.062, 3.76), (.030, 3.80), (.012, 3.84), (0, 3.86)], E)]
    sh = [grp("all", sh), bx("wall_side", -2, 2, -1, 5, -2, 0, D, 0, mode="sub")]
    about = ("Hanging window box, back flat on z 0, 2.2 wide, 3.9 high, 1.05 deep. Mass: half a ribbed bowl with a turned drop, a corbel of moulded slabs stepping out, a floor slab with a fringe of hanging buds. On it four turned columns, a parapet with pierced screens on three sides, and three cusped arches: a wide one in front, a small one on each side. Added: a bow shaped eave curved over the front like a bamboo roof, on two consoles, a drum with a leaf ring and half a ribbed dome with a lotus cap and finial against the wall. Open inside; the back is a plain slab.")
    return about, tags("window", ["jharokha", "oriel window", "window balcony", "bay window", "palace window", "balcony"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "home", "town"]), [L("Stone", sh, .75)]

K6 = math.cos(math.radians(30))
def hexa(n, y0, y1, ap, c, **k):
    """Six sided slab, flat sides facing +-z, ap: distance from the axis to a side."""
    q = {x: k.pop(x) for x in ("round",) if x in k}
    return grp(n, [S("polygon", "h", [0, 0, 0], R([2*ap/K6, y1-y0, 2*ap/K6]), c, points=6, **q)], at=R([0, (y0+y1)/2, 0]), rotate=[0, 30, 0], **k)
def six(n, shapes, **k):
    """The same shapes, drawn on the front side, on all six sides."""
    return [grp(f"{n}{i}", [grp("t", shapes, rotate=[0, a, 0])], **m, **k) for i, (a, m) in enumerate(((0, Z), (60, XZ)))]
def corners6(n, shapes, r, y=0., **k):
    """The same shapes on all six corners, facing out."""
    return [grp(f"{n}{i}", [grp("t", shapes, at=R(polar(r, a, y)), rotate=[0, a, 0])], **m, **k) for i, (a, m) in enumerate(((30, XZ), (90, X)))]
def chhatri():
    C, D, E, J = RED, RED_D, RED_L, RED_J; ap = 1.30; rc = ap/K6; fl = .56
    sh = [hexa("step", 0, .12, 1.80, D), hexa("step_top", .115, .165, 1.755, E), hexa("die", .16, .44, 1.67, C), hexa("lip0", .43, .475, 1.72, D), hexa("lip", .470, fl, 1.78, E)]
    sh += six("panel", [bx("sunk", -.70, -.06, .215, .390, 1.645, 1.9, D, 0, mode="add"), bx("sunk2", .06, .70, .215, .390, 1.645, 1.9, D, 0)], mode="sub")
    sh += six("panel_field", [bx("f", .11, .65, .250, .355, 1.6, 1.664, C, .1, mirror="x"), flower("fl", 0, .3025, .050, E, J, 6, 1.672, .03)])
    # paving joints: a small hexagon and lines to the corners
    sh += [hexa("pave", fl-.2, fl+.2, .62, J, mode="seam", blend=.010)]+[grp(f"pj{i}", [bx("j", 0, 2, fl-.1, fl+.1, -2, 2, J, 0)], rotate=[0, a, 0], mode="seam", blend=.010) for i, a in enumerate((0, 60, 120))]
    col = [post_col("c", 0, fl-.01, 2.32, 0, .100, C, E), ball("leaf", [0, 1.03, 0], [.055, .17, .040], C, repeat=rad(10, .092)), ball("leaf_top", [0, 1.89, 0], [.050, .12, .036], C, repeat=rad(10, .084)), cyl("band", [0, 1.42, 0], .100, .045, C, round=.4)]
    sh += corners6("col", col, rc)
    af = lambda n, g, d, c, **k: arch(n, .455, .36, 2.36, 3, d, c, g=g, tip=.11, t1=70, z=ap, **k)
    hs = rc/2
    face = [grp("wall", [bx("slab", -hs, hs, 2.27, 3.02, ap-.075, ap+.075, C, 0), bx("mouth", -.575, .575, 2.2, 2.38, 0, 3, D, 0, mode="sub"), af("cut", 0, 1, D, mode="sub")]),
            grp("rim", [af("o", .045, .205, E), bx("up", -hs, hs, 2.38, 3.0, 0, 3, E, 0, mode="intersect"), af("i", 0, 1, E, mode="sub")]),
            grp("spandrel", [flower("rose", .545, 2.815, .080, E, J, 8, ap+.075, .04), curl2("sc", .345, 2.905, .044, -30, 1, 1.1, .013, E, ap+.075, lead=[(.47, 2.75), (.42, 2.83)]), *frond("lf", .605, 2.70, .13, 268, 1, E, ap+.075, .018, 2, 30), *frond("lg", .235, 2.905, .09, 170, -1, E, ap+.075, .015, 2, 40)], mirror="x")]
    sh += six("arch", face)
    sh += corners6("pier", [bx("p", -.095, .095, 2.29, 3.02, -.12, .115, C, .04), bx("sunk", -.050, .050, 2.42, 2.90, .100, .3, D, 0, mode="sub"), ball("drop", [0, 2.66, .100], [.055, .32, .04], E)], rc)
    # deep eave on brackets
    sh += [hexa("beam", 2.99, 3.075, 1.42, E), hexa("beam_low", 2.955, 2.995, 1.385, D)]
    e0, e1, a0, a1 = 2.985, 3.34, 2.08, 1.20; an = math.degrees(math.atan2(e1-e0, a0-a1)); ln = math.hypot(e1-e0, a0-a1); q = lambda sg: grp(f"side{sg}", [bx("k", -2.6 if sg > 0 else -.004, .004 if sg > 0 else 2.6, 2.7, 3.5, -2.6, 2.6, D, 0)], rotate=[0, 30*sg, 0], mode="intersect")
    sh += six("eave", [grp("slab", [bx("s", -1.3, 1.3, -.055, 0, -.05, ln, C, 0), bx("lip", -1.3, 1.3, -.075, .014, ln-.06, ln, E, .1), box("joints", [0, 0, ln/2], [.012, .024, 2], J, mode="sub", repeat=lin(3, 1, 1, .60, 0, 0)), bx("course", -2, 2, -.012, .012, ln*.50, ln*.50+.012, J, 0, mode="sub")], at=[0, e1, a1], rotate=[r4(an), 0, 0]), q(1), q(-1)])
    sh += corners6("hip", [spl("roll", [(0, e1-.005, a1/K6-.03, .030), (0, (e0+e1)/2-.005, (a0+a1)/2/K6, .030), (0, e0-.012, a0/K6-.035, .032)], E), ball("tip", [0, e0+.005, a0/K6-.030], [.10, .10, .12], C)], 0)
    br = [bx("b0", -.045, .045, 2.80, 3.03, .08, .24, C, .1), bx("b1", -.045, .045, 2.89, 3.04, .20, .42, E, .1), cyl("r0", [0, 2.82, .20], .060, .105, E, axis="x", round=.15), cyl("r1", [0, 2.92, .40], .052, .105, C, axis="x", round=.15)]
    sh += corners6("bracket", br, rc)
    # drum with a carved frieze
    sh += [hexa("core", 3.05, 3.30, 1.20, D), hexa("drum_foot", 3.28, 3.36, 1.33, E), hexa("drum", 3.33, 3.62, 1.26, C), hexa("drum_cap", 3.60, 3.655, 1.30, D), hexa("drum_top", 3.650, 3.715, 1.345, E)]
    sh += six("frieze_cut", [box("p", [0, 3.485, 1.26], [.20, .175, .04], D, repeat=lin(5, 1, 1, .262, 0, 0))], mode="sub")
    sh += six("frieze", [box("dia", [0, 3.485, 1.246], [.090, .090, .030], E, rotate=[0, 0, 45], repeat=lin(5, 1, 1, .262, 0, 0)), ball("knob", [0, 3.485, 1.26], [.05, .05, .05], C, repeat=lin(5, 1, 1, .262, 0, 0))])
    # dome of coursed stone
    prof = [(1.03, 3.70), (1.105, 3.80), (1.165, 3.92), (1.185, 4.04), (1.160, 4.16), (1.090, 4.28), (.98, 4.39), (.85, 4.50), (.69, 4.60), (.50, 4.685), (.30, 4.75)]
    dm = [turned("shell", [(0, 3.69)]+[(r, y) for r, y in prof]+[(0, 4.79)], C)]
    dm += [grp(f"m{i}", [bx("j", 0, 1.4, 3.6, 4.9, -1.4, 1.4, J, 0)], rotate=[0, 15*i, 0], mode="seam", blend=.010) for i in range(12)]+[bx("course", -1.4, 1.4, y0, y1, -1.4, 1.4, J, 0, mode="seam", blend=.010) for y0, y1 in ((3.86, 4.04), (4.21, 4.37), (4.51, 4.63))]
    sh += [grp("Dome", dm), turned("dome_foot", [(0, 3.70), (1.07, 3.701), (1.115, 3.725), (1.115, 3.755), (1.07, 3.78), (0, 3.786)], E),
           grp("dome_leaves", [ball("leaf", [0, 3.835, 0], [.130, .17, .045], E, repeat=rad(44, 1.115))])]
    sh += [lotus_cap("cap", 4.665, .50, .17, 16, E, C), turned("finial", [(0, 4.80), (.12, 4.81), (.085, 4.85), (.145, 4.885), (.145, 4.915), (.060, 4.945), (.052, 4.965), (.105, 4.995), (.105, 5.015), (.045, 5.04), (.065, 5.07), (.052, 5.11), (.022, 5.17), (0, 5.23)], E)]
    about = ("Red sandstone kiosk, six sided, 3.8 m across the eave and 4.7 m high, open and empty. Mass: a moulded plinth with sunk panels, a paved floor, six turned columns with leaf rings, six walls cut by cusped arches with an ogee tip. Added: carved spandrels, corner piers with brackets, a deep sloping eave with joints and a lip, a drum with a carved frieze, a smooth swelling dome cut into stone courses, a ring of leaves at its foot, a lotus cap and a turned finial. Built as a front and a side bay, mirrored.")
    return about, tags("chhatri", ["kiosk", "domed pavilion", "gazebo", "cenotaph", "domed canopy", "red pavilion"], "ground", {"Stone": CARVED("sandstone")}, setting=["palace", "fortress", "temple"]), [L("Stone", up(sh, .9), .8)]

# ================================================================ PART 2
def face8(n, shapes, **k):
    """The same shapes, drawn on the front side, on all eight sides."""
    return [grp(f"{n}{i}", [grp("t", shapes, rotate=[0, a, 0])], **m, **k) for i, (a, m) in enumerate(((0, Z), (90, X), (45, XZ)))]
def dome_marble():
    C, D, E, J = MAR, MAR_D, MAR_L, "#a8a193"; k8 = math.cos(math.radians(22.5)); oc = lambda n, y0, y1, ap, c, **q: octa(n, y0, y1, ap/k8, c, **q); N = 28
    ym, Rm = 3.95, 5.05
    # eight sided foot
    sh = [oc("foot0", 0, .28, 5.32, D), oc("foot1", .27, .42, 5.20, E), oc("die", .40, 1.30, 5.06, C), oc("cap0", 1.28, 1.40, 5.14, D), oc("cap1", 1.39, 1.60, 5.26, E)]
    sh += face8("band_cut", [bx("b", -1.98, 1.98, .52, 1.20, 5.00, 6, J, 0)], mode="sub")
    sh += face8("band", [grp("zig", [box("up", [0, .52, 5.0], [.62, .62, .13], C, rotate=[0, 0, 45], repeat=lin(5, 1, 1, .79, 0, 0)), box("down", [0, 1.20, 5.0], [.42, .42, .09], E, rotate=[0, 0, 45], repeat=lin(4, 1, 1, .79, 0, 0)), bx("clip", -1.98, 1.98, .50, 1.21, 4.8, 5.3, C, 0, mode="intersect")]),
                       ball("bud", [0, .72, 5.055], [.17, .26, .10], E, repeat=lin(5, 1, 1, .79, 0, 0))])
    sh += [turned("ring", [(0, 1.58), (4.96, 1.581), (5.06, 1.64), (5.09, 1.72), (5.05, 1.80), (4.93, 1.86), (0, 1.861)], C), turned("ring2", [(0, 1.84), (4.80, 1.841), (4.86, 1.90), (4.83, 1.97), (4.70, 2.0), (0, 2.001)], E)]
    # swelling gores: each a fat spline down a meridian, only its back showing; a raised rib in every furrow
    ts = np.r_[np.linspace(-25.5, 0, 5), np.linspace(12, 74, 7)]; fl = .25
    def off(t, d):                               # the profile moved inwards by d; (radius from the axis, height)
        h = 5.0 if t < 0 else 4.10; r, y = Rm*cos(t), ym+h*sin(t); n = np.array([cos(t)/Rm, sin(t)/h]); n /= np.hypot(*n); return r-n[0]*d, y-n[1]*d
    core = [turned("core", [(0, 1.70)]+[off(t, .24) for t in ts]+[(0, 7.80)], C)]
    sh += [grp("Gores", core+[grp("g", [spl(f"g{i}", [(*polar(off(t, w)[0], 360*(i+.5)/N, off(t, w)[1]), w) for t in ts for w in (max(.42, fl*Rm*cos(t)), )], C) for i in range(N//4)], mirror="xz"), bx("flat", -7, 7, 0, 1.75, -7, 7, C, 0, mode="sub")]),
           grp("ribs", [spl(f"r{i}", [(*polar(off(t, .085)[0], 360*i/N, off(t, .085)[1]), .055+.035*cos(t)) for t in ts], E) for i in range(N//4+1)], mirror="xz")]
    # pointed leaves standing at the foot, one on every gore
    rr_ = lambda y, l: Rm*math.sqrt(1-((y-ym)/5.0)**2)+l; yl = np.linspace(1.80, 3.40, 7); half, hh = .425, .82
    shell = lambda n, l, c: turned(n, [(0, 1.799)]+[(rr_(y, l), float(y)) for y in yl]+[(0, 3.401)], c); win = lambda n, g, c, **k: almond(n, [0, 2.50, 4.6], half-g, hh-g*1.9, 1.6, c, **k)
    leaf = [grp("face", [shell("s", .045, C), win("w", 0, C, mode="intersect")]), grp("edge", [shell("s", .095, E), win("w", 0, E, mode="intersect"), win("in", .085, E, mode="sub")]), spl("vein", [(0, y, rr_(y, .04), w) for y, w in ((1.9, .05), (2.3, .055), (2.7, .045), (3.05, .03))], E)]
    sh.append(grp("leaves", [grp(f"lf{i}", leaf, rotate=[0, r4(360*(i+.5)/N), 0]) for i in range(N//4)], mirror="xz"))
    # lotus skirt and the ribbed flare above it
    fp = [(2.32, 7.70), (2.02, 7.84), (1.66, 8.04), (1.32, 8.30), (1.02, 8.58), (.78, 8.88), (.60, 9.18), (.50, 9.44)]
    sh += [turned("flare", [(0, 7.58), (2.25, 7.60)]+[(r-.02, y+.02) for r, y in fp]+[(0, 9.47)], C), grp("flare_ribs", [spl(f"f{i}", [(*polar(r-.02, 360*(i+.5)/N, y+.03), .125*r/1.7+.028) for r, y in fp], E) for i in range(N//4)], mirror="xz")]
    sh.append(grp("skirt", [spl(f"s{i}", [(*polar(r, 360*i/N, y), w) for r, y, w in ((1.98, 7.82, .12), (2.28, 7.66, .22), (2.58, 7.52, .27), (2.86, 7.40, .20), (3.04, 7.41, .10), (3.12, 7.48, .03))], C if i % 2 else E) for i in range(N//4+1)], mirror="xz"))
    sh.append(turned("collar", [(0, 9.38), (.56, 9.385), (.64, 9.44), (.64, 9.52), (.54, 9.58), (0, 9.581)], E))
    q = [(0, 9.55), (.46, 9.555), (.50, 9.60), (.40, 9.68), (.26, 9.74), (.24, 9.80), (.42, 9.88), (.50, 10.0), (.42, 10.12), (.24, 10.19), (.19, 10.24), (.33, 10.29), (.33, 10.35), (.17, 10.40), (.16, 10.46), (0, 10.461)]
    q2 = [(0, 10.44), (.16, 10.445), (.27, 10.53), (.31, 10.63), (.26, 10.73), (.14, 10.80), (.12, 10.84), (.22, 10.88), (.22, 10.93), (.11, 10.97), (.10, 11.02), (.17, 11.10), (.18, 11.18), (.14, 11.30), (.085, 11.45), (.05, 11.65), (.03, 11.85), (0, 11.95)]
    about = ("Great onion dome of white marble, 10.6 m across the foot and 12 m high, to be set on a hall. Mass: an eight sided moulded foot with a sunk zigzag band, a round double ring, a swelling dome of 28 shallow gores with a raised rib in every furrow. Added: a pointed leaf at the foot of every gore, a lotus skirt with lifted tips, a ribbed flare that sweeps up to a collar and a gilded finial of globes and rings. One quarter is built and mirrored; flat underneath.")
    return about, tags("dome", ["onion dome", "marble dome", "mausoleum dome", "taj mahal dome", "palace dome", "mughal dome"], "roof", {"Marble": M("marble", finish=["carved"], hollow=True), "Brass": M("brass", finish=["gilded"], hollow=True)}, setting=["palace", "temple"]), [L("Marble", sh, .4), L("Brass", [turned("k0", q, "#b98f3c"), turned("k1", q2, "#b98f3c")], .25, 1)]

def roof_temple_tiers():
    C, D, E, J = "#c9ab87", "#8f7254", "#d8bd9a", "#6d5540"
    def lvl(n, y0, y1, a, c, p=.07, cone=0., rd=0.):
        """Square slab of half size a, with two steps out towards the middle of every side."""
        q = dict(cone=cone) if cone else {}; w1, w2 = a*.62, a*.34; b = lambda m, x, z: box(m, R([0, (y0+y1)/2, 0]), R([2*x, y1-y0, 2*z]), c, round=rd, **q)
        return [b(n, a, a), b(n+"x1", a+p, w1), b(n+"z1", w1, a+p), b(n+"x2", a+2*p, w2), b(n+"z2", w2, a+2*p)]
    sh = [*lvl("base", 0, .20, 1.42, C, .06), *lvl("base_line", .19, .235, 1.38, D, .06), *lvl("frieze", .23, .40, 1.42, C, .06), *lvl("eave_low", .39, .45, 1.50, E, .065), *lvl("eave", .445, .575, 1.60, C, .07, .035)]
    n = 7; y = .57; hs = [1.42, 1.29, 1.16, 1.03, .90, .77, .64]
    for i, a in enumerate(hs):
        sh += lvl(f"neck{i}", y-.02, y+.10, a-.13, D, .062-.004*i)+lvl(f"plate{i}", y+.095, y+.145, a-.015, E, .066-.004*i)+lvl(f"tier{i}", y+.14, y+.235, a, C, .066-.004*i, .07)
        y += .230
    top = y       # 2.18
    # a gabled dormer in the middle of every side, a horseshoe window over a niche between two posts
    def dormer(s, yb, zb):
        b = lambda nm, x0, x1, y0_, y1_, z1, c, rd=0, **k: bx(nm, x0*s, x1*s, yb+y0_*s, yb+y1_*s, zb-.7, zb+z1*s, c, rd, **k)
        hy = yb+.60*s
        horseshoe = lambda nm, r, d, c, **k: grp(nm, [disc("o", 0, hy, r*s, zb-.7, zb+d*s, c), box("tip", R([0, hy+r*s*.78, zb-.35+d*s/2]), R([r*s*.95, r*s*.95, .7+d*s]), c, rotate=[0, 0, 45])], **k)
        return [b("sill", -.36, .36, 0, .06, .13, E), b("cell", -.30, .30, .05, .40, .06, C), b("niche", -.13, .13, .06, .32, 1, J, mode="sub"), bx("dark", -.2*s, .2*s, yb, yb+.36*s, zb-.3, zb-.065, J), b("post", .17, .27, .05, .36, .11, E, .1, mirror="x"), b("lintel", -.36, .36, .345, .41, .14, C), b("lintel_top", -.31, .31, .405, .45, .10, D),
                b("wing", -.28, .28, .44, .53, .08, C), b("wing_top", -.21, .21, .52, .60, .08, C), horseshoe("arch", .205, .115, E), grp("arch_cut", [disc("o", 0, hy, .125*s, zb+.04*s, zb+1, J)], mode="sub"),
                ball("boss", R([0, hy, zb+.045*s]), R([.15*s, .15*s, .09*s]), E), ball("ear", R([.225*s, yb+.475*s, zb+.085*s]), R([.13*s, .13*s, .07*s]), E, mirror="x"), ball("crown", R([0, hy+.365*s, zb+.05*s]), R([.085*s, .13*s, .085*s]), E)]
    sh += [grp(f"side{i}", [grp("t", [grp("low", dormer(.80, .800, 1.505)), grp("kudu", [disc("d", 0, 1.915, .095, .4, .940, E), box("tip", [0, 1.985, .67], [.095, .095, .54], E, rotate=[0, 0, 45]), disc("e", 0, 1.915, .055, .925, 1.2, J, mode="sub"), ball("f", [0, 1.915, .925], [.07, .07, .04], E)])], rotate=[0, a, 0])], **m) for i, (a, m) in enumerate(((0, Z), (90, X)))]
    fz = lambda nm, x, z_, k: grp(nm, [box("d", R([x, .315, z_]), [.085, .085, .026], E, rotate=[0, 0, 45], repeat=lin(k, 1, 1, .155, 0, 0)), ball("k", R([x, .315, z_+.012]), [.042, .042, .03], D, repeat=lin(k, 1, 1, .155, 0, 0))])
    sh += [grp(f"frieze{i}", [grp("t", [fz("mid", 0, 1.54, 6), grp("ends", [fz("e", 1.15, 1.42, 3), fz("e2", .685, 1.48, 2)], mirror="x")], rotate=[0, a, 0])], **m) for i, (a, m) in enumerate(((0, Z), (90, X)))]
    # small horseshoe bosses along the plates
    for i in (1, 3, 5):
        a, yy = hs[i], .57+.230*i; sh += [grp(f"buds{i}{j}", [grp("t", [grp("b", [disc("d", 0, yy+.185, .052, a-.15, a*.965+.022, E), disc("e", 0, yy+.185, .028, a*.965+.008, a+.05, J, mode="sub"), ball("f", R([0, yy+.185, a*.965+.008]), [.034, .034, .02], E)], at=[r4(a*.80), 0, 0])], rotate=[0, an, 0])], **XZ) for j, an in enumerate((0, ))]
    # bell, fluted cushion stone, brass pot
    bell = [(0, top-.02), (.60, top-.019), (.62, top+.02), (.60, top+.05), (.50, top+.08), (.43, top+.14), (.40, top+.21), (.385, top+.27), (.33, top+.31), (.25, top+.335), (0, top+.336)]
    sh += [turned("bell", bell, C), ball("petal", [0, r4(top+.135), 0], [.115, .19, .06], E, repeat=rad(20, .435)), turned("neck", [(0, top+.30), (.24, top+.301), (.22, top+.36), (.24, top+.42), (0, top+.421)], D)]
    am = top+.53
    sh += [turned("amalaka_core", [(0, am-.13), (.28, am-.129), (.40, am-.05), (.41, am+.03), (.32, am+.12), (0, am+.13)], D), S("sphere", "amalaka", [0, r4(am), 0], [.125, .275, .25], E, repeat=rad(24, .325)), turned("seat", [(0, am+.10), (.22, am+.101), (.27, am+.135), (.24, am+.17), (.15, am+.19), (0, am+.191)], C)]
    k = am+.18; q = [(0, k), (.13, k+.001), (.15, k+.02), (.10, k+.05), (.085, k+.07), (.15, k+.10), (.195, k+.15), (.205, k+.20), (.18, k+.255), (.12, k+.30), (.075, k+.32), (.07, k+.335), (.12, k+.35), (.12, k+.37), (.07, k+.39), (.085, k+.43), (.08, k+.47), (.055, k+.53), (.03, k+.61), (0, k+.70)]
    about = ("Stepped roof of a temple hall, 3.4 m square and 3.6 m high, for a hall of kit walls. Mass: a frieze and a wide eave slab, then seven thin tiers that shrink evenly, each a dark neck, a plate and a slab with sloping sides; every slab steps out twice towards the middle of each side. Added: on each side a gabled dormer with a niche between posts and a horseshoe window, small horseshoe bosses on the tiers, a row of lozenges on the frieze. Top: a round bell with petals, a neck, a fluted cushion stone and a brass pot finial. Same on all four sides; flat underneath.")
    return about, tags("roof", ["temple roof", "stepped roof", "pyramid roof", "temple tower", "tiered roof", "phamsana"], "roof", {"Stone": M("sandstone", finish=["carved"], hollow=True), "Brass": M("brass", hollow=True)}, setting=["temple"]), [L("Stone", sh, .8), L("Brass", [turned("kalash", q, BRASS)], .25, 1)]

def panel_peacock():
    C, D, E, J = RED, RED_D, RED_L, RED_J; u = .0017; Pt = lambda x, y: ((x-451)*u, (806-y)*u); zg = .058       # drawn over the picture, 588 px wide = 1 m
    W, H, w = .5, 1.195, .062
    sh = [bx("slab", -W, W, 0, H, 0, zg, D), grp("frame", [bx("o", -W, W, 0, H, 0, .125, C, .02), bx("i", -W+w, W-w, w, H-w, -.1, 1, C, 0, mode="sub"), bx("lip", -W+w-.014, W-w+.014, w-.014, H-w+.014, .108, 1, E, 0, mode="sub"),
          *[grp(f"mitre{i}", [box("j", [0, 0, .125], [.2, .005, .012], J)], at=[(W-w/2), y, 0], rotate=[0, 0, a], mirror="x", mode="sub") for i, (y, a) in enumerate(((w/2, -45), (H-w/2, 45)))]])]
    def ln(n, pts, c, z=zg, k=1., **q): return spl(n, [(*Pt(x, y), z, r*u*k) for x, y, r in pts], c, **q)
    def oval(n, x, y, a, b, rot, d, c, z=zg, **q): return ball(n, R([*Pt(x, y), z]), R([a*u, b*u, d]), c, rotate=[0, 0, rot], **q)
    # train: every feather runs from the rump to a curl; two finer lines lie beside it
    F = [("a", [(520, 585), (560, 460), (510, 335), (425, 262)], 447, 192, 40, 190, -1, 1.25), ("b", [(530, 580), (572, 450), (556, 345), (508, 255)], 536, 208, 32, 185, -1, 1.2), ("c", [(540, 575), (585, 430), (578, 335)], 577, 268, 20, 200, -1, 1.1),
         ("d", [(545, 580), (602, 450), (606, 360)], 630, 300, 33, 200, -1, 1.2), ("e", [(550, 585), (615, 490), (636, 420)], 664, 378, 29, 205, -1, 1.2), ("f", [(555, 590), (620, 525), (648, 485)], 674, 452, 27, 215, -1, 1.2),
         ("g", [(550, 598), (610, 565), (638, 550)], 668, 529, 27, 200, -1, 1.2), ("h", [(540, 606), (580, 590)], 618, 602, 25, 160, -1, 1.15),
         ("i", [(515, 580), (538, 470), (468, 365), (390, 300)], 375, 258, 33, 240, -1, 1.2), ("j", [(508, 570), (518, 480), (478, 395)], 432, 368, 23, 50, 1, 1.15), ("k", [(502, 580), (514, 510), (488, 440)], 450, 442, 25, 50, 1, 1.15), ("l", [(480, 585), (510, 545)], 490, 498, 14, -20, 1, 1.),
         ("m", [(440, 640), (540, 650), (598, 712), (640, 752)], 678, 736, 21, 235, 1, 1.15), ("n", [(480, 628), (560, 632), (612, 668)], 646, 677, 23, 210, 1, 1.15), ("o", [(455, 645), (525, 655), (545, 695)], 573, 725, 25, 185, 1, 1.15), ("p", [(430, 645), (475, 662), (487, 692)], 514, 708, 24, 185, 1, 1.1)]
    sh += [oval("fan", 548, 440, 175, 370, -12, .050, D), oval("fan_low", 560, 520, 170, 170, 0, .050, D), oval("fan_foot", 520, 655, 190, 75, -20, .046, D)]
    for t, path, cx_, cy_, r, a0, hd, tn in F:
        big = r > 16; ww = 9.5 if big else 7; x, y = Pt(cx_, cy_); q = np.array(path, float); n = len(q); z = zg+.020
        sh.append(curl2("feather_"+t, x, y, r*u, a0, hd, tn, ww*u, E, z, lead=[Pt(*p) for p in path], r1=.42)); sh.append(ball("eye_"+t, R([x, y, z]), R([r*.78*u, r*.78*u, .044]), C))
        if not big: continue
        d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.c_[-d[:, 1], d[:, 0]]; end = np.array([cx_+r*cos(a0-hd*52)*1.02, cy_-r*sin(a0-hd*52)*1.02])
        for k, o in enumerate((14, -14)):
            pts = [(*(q[i]+nn[i]*o*(.35+.65*i/(n-1))), 6.2) for i in range(n)]
            if (o > 0) == (hd > 0): pts[-1] = (*(q[-1]*.45+end*.55), 6.2); pts.append((*end, 5.8))
            sh.append(ln(f"barb_{t}{k}", pts, C, zg+.013))
    # legs, then the body over them
    sh += [ln("leg0", [(352, 640, 24), (364, 685, 15), (352, 728, 9), (347, 752, 9)], C, zg+.014), ln("leg1", [(414, 630, 30), (430, 684, 16), (416, 724, 9), (409, 750, 9)], E, zg+.016)]
    for i, (x, y, tips) in enumerate(((347, 752, ((302, 760), (322, 765), (372, 764))), (409, 750, ((380, 763), (408, 766), (446, 757))))):
        sh += [ln(f"toe{i}{j}", [(x, y, 9), ((x+a)/2, (y+b)/2-5, 8.5), (a, b, 6)], (C, E)[i], zg+.014) for j, (a, b) in enumerate(tips)]
    bz = zg+.006
    body = [oval("trunk", 402, 580, 300, 168, -13, .150, C, bz), oval("breast", 318, 548, 158, 212, 12, .160, C, bz, blend=.02), ln("neck", [(300, 505, 58), (322, 440, 41), (348, 392, 31), (346, 358, 28), (318, 348, 27)], C, bz+.018, blend=.02), oval("head", 304, 360, 92, 60, 28, .100, C, bz+.016, blend=.012),
            oval("tail", 505, 602, 130, 52, -8, .090, C, bz, blend=.02)]
    sh.append(grp("Bird", body))
    zt = bz+.055
    sh += [ln("beak", [(278, 378, 17), (258, 394, 12), (240, 408, 6.5)], E, bz+.030), ln("beak_low", [(280, 394, 11), (262, 407, 8), (248, 415, 6)], D, bz+.026), oval("eye_rim", 296, 354, 27, 18, 25, .022, E, bz+.063), oval("eye", 296, 354, 13, 12, 0, .022, J, bz+.069)]
    for i, (x, y, r) in enumerate(((272, 312, 13), (293, 290, 15), (320, 284, 15), (347, 296, 13))):
        q = lambda t: (318+(x-318)*t, 338+(y-338)*t); sh.append(ln(f"plume{i}", [(*q(0), 6), (*q(.45), 8), (*q(.85), r), (*q(1.05), r*.55)], (C, E)[i % 2], bz+.016+.006*(i % 2), .95)); sh.append(oval(f"plume_dot{i}", *q(.86), 10, 15, math.degrees(math.atan2(338-y, x-318))-90, .020, J, bz+.016+.006*(i % 2)+r*u*.93))
    # collar rows on the neck
    for i, (x, y, a, r) in enumerate(((347, 392, 62, 33), (330, 430, 58, 41), (309, 472, 70, 50))):
        c_, s_ = cos(a-90), sin(a-90); sh.append(spl(f"collar{i}", [((x-451)*u+c_*k*r*u, (806-y)*u+s_*k*r*u, bz+.012+math.sqrt(max(0, 1-k*k*.95))*r*u, .0105) for k in (-.96, -.7, -.35, 0, .35, .7, .96)], E))
    # wing: a cushion with overlapping scales, quills at its tip
    wx, wy, wa, wb, wr, wd = 415, 560, 214, 128, -18, .120; wz = bz+.038
    sh += [oval("wing_edge", wx, wy, wa+16, wb+16, wr, wd*.90, E, wz-.002), oval("wing", wx, wy, wa, wb, wr, wd, D, wz)]
    sh += [ln(f"quill{i}", q, E, bz+.056) for i, q in enumerate((((478, 555, 9), (520, 580, 9), (556, 597, 6)), ((470, 578, 9), (510, 597, 9), (545, 606, 6)), ((455, 597, 9), (490, 610, 8), (525, 612, 6))))]
    sc = []
    for i in range(8):
        for j in range(-3, 4):
            a, b = -88+25*i, 27*j+(13.5 if i % 2 else 0); e = (a/(wa/2))**2+(b/(wb/2))**2
            if e > .80 or a > 72: continue
            z = wd/2*math.sqrt(1-e); X_, Y_ = a*cos(wr)-b*sin(wr), a*sin(wr)+b*cos(wr); nn = np.array([a/(wa/2)**2/u, b/(wb/2)**2/u, z/(wd/2)**2]); nn /= np.linalg.norm(nn)
            sc.append(ball(f"scale{i}{j}", R([(wx-451+X_)*u, (806-wy)*u+Y_*u, wz+z]), R([31*u, 28*u, .024]), (E, C)[i % 2], rotate=R([math.degrees(-math.asin(nn[1])), math.degrees(math.atan2(nn[0], nn[2]))-12, wr])))
    sh.append(grp("Scales", sc))
    # leaf scroll at the foot, cusped corner pieces at the top
    x, y = Pt(252, 722); sh += [curl2("scroll", x, y, 27*u, 80, 1, 1.2, 9*u, E, zg+.016, lead=[Pt(325, 690), Pt(285, 685)], r1=.42), ball("scroll_eye", R([x, y, zg+.016]), R([.032, .032, .036]), C)]
    for i, (px, py, l, a, hd, k_) in enumerate(((262, 680, .10, 150, -1, 3), (222, 752, .095, 95, 1, 3), (290, 748, .05, 170, 1, 1))): sh += frond(f"fl{i}", *Pt(px, py), l, a, hd, E, zg+.010, .019, k_)
    k0, k1 = W-w, H-w; R0 = .262; m = (k0-.300, k1-.300)
    def corner(n, g, z1, c): return grp(n, [bx("b", k0-.30, k0+.01, k1-.30, k1+.01, 0, z1, c), disc("bite", *m, R0+g, -1, 1, c, mode="sub"), *[disc(f"foil{i}", m[0]+R0*cos(a), m[1]+R0*sin(a), .036+g, -1, 1, c, mode="sub") for i, a in enumerate((8, 26.5, 45, 63.5, 82))]])
    lf = [q_ for i, (a, l) in enumerate(((187, .25), (205, .17), (225, .12), (245, .17), (263, .25))) for q_ in frond(f"cl{i}", k0-.012, k1-.012, l, a, (1, 1, 0, -1, -1)[i], E, .080, .0155, 1)]
    sh.append(grp("Corners", [corner("rim", 0, .102, E), grp("sunk", [corner("s", .013, 1, E), bx("above", -1, 1, 0, 2, .080, 2, E, 0, mode="intersect")], mode="sub"), grp("leaves", [*lf, grp("clip", [corner("c", .010, .3, E)], mode="intersect")]), bx("in", 0, k0+.005, 0, k1+.005, 0, .2, D, 0, mode="intersect")], mirror="x"))
    sh.append(bx("back", -1, 1, -1, 2, -1, 0, D, 0, mode="sub"))
    about = ("Red sandstone relief 1.0 x 1.2 m, back flat on z 0. Mass: a slab with a raised mitred frame. Carved from the sunk ground in several depths: a peacock walking to the left, a full round body, neck with three collars, crest of four plumes, a wing covered in overlapping scales with quills; its train fans up and back in sixteen feathers that end in curls, each with finer lines beside it. A leaf scroll at the foot, cusped corner pieces with leaves at the top. Not symmetric.")
    return about, tags("relief", ["peacock panel", "carved panel", "wall relief", "stone carving", "bas relief"], "wall", {"Stone": CARVED("sandstone")}, setting=["palace", "temple"], depicts="peacock"), [L("Stone", sh, .8)]

def spout_makara():
    C, D, E, J = "#c4ab8a", BUFF_D, "#d6bf9d", "#7d6549"
    V = lambda *a: np.array(a, float)
    def s_(n, pts, c=C, b=.01, **k): q = spl(n, pts, c, **k); q["blend"] = b; return q
    block = [grp("Block", [bx("b", -.235, .235, 0, .66, 0, .165, C, .03), bx("bed", -.195, .195, .040, .62, .150, .3, D, 0, mode="sub")]), grp("bead", [bx("o", -.200, .200, .035, .625, .10, .163, E, 0), bx("i", -.178, .178, .057, .603, 0, 1, D, 0, mode="sub")])]
    neck = s_("neck", [(0, .355, .10, .195), (0, .375, .24, .200), (0, .385, .36, .185)], C, 0)
    head = [ball("skull", [0, .425, .385], [.355, .370, .400], C), ball("forehead", [0, .530, .430], [.250, .175, .270], C, blend=.05), ball("cheek", [.105, .320, .375], [.205, .285, .300], C, blend=.05, **X),
            s_("snout", [(0, .465, .50, .120), (0, .432, .64, .092), (0, .442, .77, .080), (0, .492, .885, .076)], C, .05), s_("upper", [(.070, .360, .46, .058), (.066, .372, .62, .048), (.056, .392, .76, .044), (.040, .430, .87, .046)], C, .03, **X), ball("nose", [0, .520, .905], [.185, .125, .130], C, blend=.03), ball("nose_wing", [.066, .520, .900], [.085, .100, .110], C, blend=.02, **X),
            s_("jaw", [(.095, .285, .38, .085), (.088, .195, .54, .060), (.070, .140, .70, .048), (.036, .125, .815, .046)], C, .04, **X), s_("chin", [(0, .245, .40, .090), (0, .155, .58, .062), (0, .118, .78, .046)], C, .04)]
    F = Hide(head+[neck])
    mouth = s_("mouth", [(0, .305, .40, .050), (0, .285, .52, .066), (0, .268, .66, .084), (0, .272, .80, .105), (0, .290, .95, .125)], J, .008, mode="sub")
    bore = cyl("bore", [0, .305, .20], .034, .60, "#4d3d2c", axis="z", mode="sub")
    sh = [*block, grp("Head", [neck, {**head[0], "blend": .02}, *head[1:], mouth])]
    out = []
    # lips, palate folds, gums and teeth
    out += [s_("lip_up", [(.128, .275, .425, .016), (.132, .322, .475, .020), (.112, .338, .58, .018), (.103, .352, .70, .018), (.088, .385, .82, .018), (.050, .415, .905, .017), (0, .425, .925, .016)], E, .006, **X),
            s_("lip_low", [(.128, .275, .425, .016), (.128, .232, .50, .020), (.112, .190, .62, .018), (.086, .165, .74, .018), (.045, .158, .845, .017), (0, .156, .862, .016)], E, .006, **X)]
    for i, (x, y, z, l, r) in enumerate(((.102, .335, .56, .045, .017), (.097, .343, .635, .048, .017), (.092, .355, .71, .045, .016), (.074, .385, .845, .105, .024))): out.append(s_(f"tooth_up{i}", [(x, y+(.040 if i == 3 else .012), z-(.010 if i == 3 else 0), r*.8), (x*.98, y-l*.45, z+.006, r*.85), (x*.95, y-l, z-(.012 if i == 3 else -.004), .010)], "#ece0c6", 0, **X))
    for i, (x, y, z, l, r) in enumerate(((.108, .205, .585, .042, .015), (.098, .183, .665, .045, .016), (.072, .168, .775, .085, .021))): out.append(s_(f"tooth_low{i}", [(x, y-.026, z-.002, r*.8), (x*.97, y+l*.5, z+.006, r*.85), (x*.95, y+l, z+.002, .010)], "#ece0c6", 0, **X))
    # tongue: two rolls with a channel between them, over the lip and down
    out += [grp("Tongue", [s_("roll", [(.024, .222, .40, .036), (.028, .205, .54, .038), (.030, .186, .68, .040), (.032, .182, .80, .040), (.031, .165, .885, .038), (.026, .105, .925, .033), (.015, .050, .915, .022), (.006, .030, .895, .012)], E, .012, **X), s_("channel", [(0, .262, .40, .016), (0, .247, .54, .016), (0, .229, .68, .016), (0, .222, .81, .014), (0, .200, .895, .011)], D, .008, mode="sub"), s_("tip", [(0, .172, .860, .026), (0, .150, .905, .031), (0, .100, .925, .031), (0, .055, .912, .023), (0, .030, .893, .011)], E, .015)])]
    # nostrils, wrinkles over the snout, folds of the cheek
    out += [ball("nostril", [.062, .540, .952], [.048, .042, .060], J, mode="sub", blend=.010, **X), s_("nostril_rim", [(.030, .528, .966, .012), (.044, .566, .952, .014), (.078, .570, .935, .014), (.098, .540, .930, .012), (.092, .508, .940, .010)], C, .006, **X)]
    for i, z in enumerate((.600, .645, .690)): out.append(groove(f"wrinkle{i}", F, over, [(-.075, z+.022), (-.045, z), (0, z-.008), (.045, z), (.075, z+.022)], .0085, D, .009))
    sd = side(1)
    out += [groove("fold0", F, sd, [(.37, .245), (.385, .315), (.425, .372), (.50, .398)], .010, D, .010, **X), groove("fold1", F, sd, [(.335, .235), (.345, .325), (.390, .405), (.46, .435)], .010, D, .010, **X), groove("snout_line", F, sd, [(.60, .425), (.70, .425), (.80, .462), (.855, .485)], .008, D, .008, **X)]
    # eye
    v = look([.13, .475, .47], 62, 6); (p,), (nn,) = F.hits([v(0, 0)]); fr = frame(nn, (0, 1, 0))
    out += [grp("Eye", [ball("bed", [0, 0, -.004], [.120, .086, .040], D), ball("eyeball", [0, .001, .004], [.070, .058, .056], E), cyl("iris", [0, .001, .034], .0125, .016, J, axis="z", mode="sub"),
                        s_("lid_up", [(-.062, -.012, .004, .010), (-.034, .026, .019, .0135), (.006, .036, .024, .0145), (.040, .018, .017, .012), (.066, -.014, .002, .010)], C, .003), s_("lid_low", [(-.060, -.014, .004, .010), (-.026, -.033, .015, .0115), (.016, -.035, .016, .0115), (.064, -.015, .002, .010)], C, .003)], at=R(p), rotate=fr, **X),
            s_("brow", [(.046, .545, .585, .016), (.098, .575, .545, .026), (.150, .555, .470, .028), (.172, .500, .395, .020), (.168, .455, .360, .012)], E, .008, **X), s_("brow2", [(.040, .580, .550, .012), (.090, .608, .495, .018), (.135, .592, .425, .017), (.155, .545, .365, .011)], C, .008, **X)]
    # ears: hollowed leaves; horns; a crest of tufts between them
    ear = grp("Ear", [ball("leaf", [0, .110, 0], [.150, .250, .092], C), s_("point", [(0, .130, -.006, .040), (.004, .200, -.010, .030), (.010, .250, -.014, .019), (.015, .290, -.018, .010)], C, .05), ball("root", [0, .005, -.005], [.110, .110, .100], C, blend=.02), ball("hollow", [0, .115, .042], [.098, .205, .085], D, mode="sub", blend=.004), s_("fold", [(-.010, .035, .012, .016), (-.012, .100, .010, .014), (-.002, .165, .008, .010)], E, .004)], at=[.160, .500, .270], rotate=[-14, 38, -32], **X)
    out.append(ear)
    out += [s_("horn", [(.070, .580, .330, .044), (.080, .655, .290, .037), (.090, .715, .235, .028), (.092, .745, .185, .014)], E, .004, **X)]+[cyl(f"horn_ring{i}", R(q), r, .014, D, axis="y", round=.4, **X) for i, (q, r) in enumerate((((.0745, .622, .312), .0435),))]
    for i, x in enumerate((0, .034)): out += [s_(f"crest{i}{j}", [(x, y0+.0, z0, .020), (x*1.1, y0+.045, z0-.045, .022), (x*1.15, y0+.045, z0-.095, .010)], (C, E)[(i+j) % 2], .003, **(X if x else {})) for j, (y0, z0) in enumerate(((.590, .440), (.585, .375), (.565, .305), (.545, .240)))]
    # mane: two rows of locks that fan out behind the jaw, and a beaded band before them
    def ringpt(a, rr, z): return (rr*sin(a)*1.0, .385-(0 if a < 90 else 0)+rr*cos(a)*1.02, z)
    for j, (a0, a1, n, r0, r1, z0, z1, w) in enumerate(((62, 180, 9, .175, .278, .325, .205, .025), (70, 172, 8, .165, .235, .350, .262, .021))):
        for i in range(n):
            a = a0+(a1-a0)*i/(n-1); k = {} if a > 179 else X; tw = 7
            out.append(s_(f"mane{j}{i}", [(*ringpt(a, r0, z0), w*.7), (*ringpt(a+1, r0*.45+r1*.55, z0*.6+z1*.4), w), (*ringpt(a+tw*.6, r1*.93, z0*.25+z1*.75), w*.85), (*ringpt(a+tw, r1*1.02, z1-.012), .010)], (C, E)[(i+j) % 2], .003, **k))
    rnd = lambda a, z: (V(3*sin(a), .385+3*cos(a), z), V(-sin(a), -cos(a), 0)); zb = .372
    out.append(lay("band", F, rnd, [(a, zb-.0) for a in (88, 105, 125, 145, 165, 180)], .014, .003, D, **X)); P_, N_ = F.hits([rnd(a, zb) for a in np.linspace(92, 180, 10)])
    out += [ball(f"bead{i}", R(p_+n_*.012), .023, E, **(X if i < 9 else {})) for i, (p_, n_) in enumerate(zip(P_, N_))]
    sh += out+[bore, bx("back", -1, 1, -1, 2, -1, 0, D, 0, mode="sub")]
    about = ("Water spout in the shape of a makara head, sandstone, back flat on z 0, looking along +z. Mass: a wall block with a sunk, beaded face, a thick neck, skull, cheeks and a long snout with an upturned nose, a dropped lower jaw. Cut: the open mouth and a bore from the back of the block into the throat for the water. Carved: lidded eyes under double brows, hollow pointed ears, ringed horns with a crest of tufts, a mane of locks in two rows behind a beaded band, wrinkles, lips, teeth and fangs, and a tongue with a channel that hangs over the lip and leads the water off. Mirrored in x.")
    return about, tags("spout", ["makara", "water spout", "gargoyle", "beast head", "dragon spout", "fountain head"], "wall", {"Stone": CARVED("sandstone")}, setting=["temple", "palace"], depicts="makara", sockets={"water": {"for": "water", "at": [0, .305, .44], "dir": [0, -.15, 1], "size": .068}}), [L("Stone", sh, .8)]

# ================================================================ writing
IA = "indian/architecture/"
TYPES = {"doorway_cusped_red": "doors", "door_panelled_indian": "doors", "jharokha": "windows", "chhatri": "buildings", "dome_marble": "roofs", "panel_peacock": "reliefs", "roof_temple_tiers": "roofs", "spout_makara": "carvings"}
NUM = {}
def main(args):
    for t in args or TYPES:
        about, tg, layers = globals()[t]()
        d = ROOT/IA/TYPES[t]/t/"candidates"/f"{NUM.get(t, 'c01')}.json"; d.parent.mkdir(exist_ok=True)
        json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d, "w"), indent=1); print(t, sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    print()
if __name__ == "__main__": main(sys.argv[1:])
