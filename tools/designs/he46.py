"""HE46 Indian doorway, door, jharokha, chhatri, marble dome, peacock panel, tiered temple roof, makara spout.
Usage: python tools/designs/he46.py [type ...]   (writes the candidate number in NUM)

New here: vine() a running scroll border, foils()/arch() a round nine-lobed arch with an ogee tip, lens() a leaf with a cut vein, flower()."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from sh29 import (RED, RED_D, RED_L, RED_J, BUFF, BUFF_D, BUFF_L, BUFF_J, MAR, MAR_D, MAR_L, TEAK, TEAK_D, TEAK_L, BRASS, CARVED, M, tags, bx, disc, turned, sq, octa, sin, cos, count, R, r4, pointed, cx, ringz)
from sh32 import spl, spiral, polar, bud
from he41 import clean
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
    v = vine("v", 2.72, .095, 7, E, J, th=.046)
    face = [grp("vine_side", [v, bx("foot", -.2, .2, -1.6, -1.355, -1, 1, D, 0, mode="sub")], at=[1.15, 1.36, h-.030], **X), grp("vine_top", [vine("t", 2.12, .095, 6, E, J, th=.046)], at=[0, 2.75, h-.030], rotate=[0, 0, 90]), flower("corner", 1.15, 2.75, .095, E, J, 8, h-.030)]
    face[2]["mirror"] = "x"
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
    wv = vine("v", 2.42, .078, 7, E, J, w=.0145, th=.044)
    face = [grp("vine_side", [wv, bx("foot", -.2, .2, -1.6, -1.205, -1, 1, D, 0, mode="sub")], at=[r4(bm), 1.21, h-.030], **X), grp("vine_top", [vine("t", 1.50, .078, 4, E, J, w=.0145, th=.044)], at=[0, r4(bt), h-.030], rotate=[0, 0, 90]), flower("corner", bm, bt, .080, E, J, 8, h-.030)]
    face[2]["mirror"] = "x"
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
