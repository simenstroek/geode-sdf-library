"""HE54: lobed arch, Swahili door frame and door; feathered serpent head, rain god mask, jaguar relief, serpent balustrade, baroque arch, twisted capital, scrolled iron gate.
Usage: python tools/designs/he54.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
`leaf` is the carved leaf of the set: a bent, tapered strand with a groove down its back. `vine_leaf` lays it by angle."""
import json
from beasts import *
from sdfkit import S, almond, rad, lin, lathe
from he08 import tags, rh
from he01 import curl, spl
from he27 import Skin2, on, around, eye as carved_eye
from he28 import volute
from sh06 import sp
from ar05 import trap
from sh13 import bx
ROOT = pathlib.Path(__file__).resolve().parents[2]
TYPES, FUN = {}, {}
def design(p):
    def deco(f):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = f; return f
    return deco
M = dict(mirror="x")
cs = lambda a: math.cos(math.radians(a)); sn = lambda a: math.sin(math.radians(a))
def leaf(n, x, y, a, l, w, z, c, g, bend=25, line=True, **k):
    """Carved leaf: starts at (x, y), runs l long at angle a (degrees) and bends by `bend`. w: half width."""
    pts, p, st = [], (x, y), l/4
    for i, r in enumerate((.42, .92, 1.0, .66, .0)):
        pts.append((*p, z, max(.010, w*r))); b = a+bend*i/4; p = (p[0]+st*cs(b), p[1]+st*sn(b))
    out = [spl(n, pts, c, **k)]
    if line: out.append(spl(n+"_rib", [(q[0], q[1], z+q[3]+.0065, .0105) for q in pts[:4]], g, mode="sub", **k))
    return out
def swirl(n, cx, cy, r, a0, hand, t, z, c, lead=(), turns=1.3, t1=None, core=.2, per=10):
    return spl(n, [(x, y, z, w) for x, y, w in sp(cx, cy, r, turns, a0, hand, t, lead=lead, t1=t1 or t*.8, core=core, per=per)], c)
def rosette(n, x, y, r, z, c, g, petals=8, d=.05):
    p = 2*math.pi*r*.62/petals
    return grp(n, [ball("petal", [0, 0, 0], R([p*.92, r*.74, d]), c, repeat=rad(petals, r*.60, "z")), ball("heart", [0, 0, d*.15], R([r*.50, r*.50, d*1.2]), c)], at=R([x, y, z]))


# ================================================================ PART 1
LIME = {"material": "limestone", "finish": ["carved"], "condition": ["chipped"]}
CO, CO_L, CO_D, CO_J = "#d0c2a2", "#ddd0b4", "#ab9b7a", "#8a7b5e"

@design("african/architecture/arches/arch_lobed")
def arch_lobed():
    W2, H, d = 1.38, 2.74, .28; imp = .80; px, py = 1.22, 2.58; fl = .055
    cusp = [(.78, imp), (.79, 1.17), (.72, 1.52), (.545, 1.81), (.28, 2.00)]
    tip = 2.31
    lob = []
    for a, b in zip(cusp, cusp[1:]):
        a, b = np.array(a), np.array(b); ch = np.linalg.norm(b-a); r = .60*ch; u = (b-a)/ch; nn = np.array([-u[1], u[0]])   # to the inside
        lob.append((*((a+b)/2+nn*math.sqrt(r*r-ch*ch/4)), r))
    def opening(n, g, z0, z1, c, **k):
        """The lobed shape grown by g, between z0 and z1, from the impost up."""
        dz, zm = z1-z0, (z0+z1)/2
        kids = [trap(f"t{i}", 2*(xa+g*.6), 2*(xb+g*.6), ya-(.012 if i else 0), yb+.012, dz, c, z=zm) for i, ((xa, ya), (xb, yb)) in enumerate(zip(cusp, cusp[1:]))]
        kids += [cyl(f"lobe{i}", R([x, y, zm]), r+g, dz, c, axis="z", **M) for i, (x, y, r) in enumerate(lob)]
        # the ogee point: a block bitten by two circles through the last cusp and the tip
        p, q = np.array([.28+g*.75, 2.0+g*.62]), np.array([0, tip+1.7*g]); Rr = np.linalg.norm(q-p)*.80; mid = (p+q)/2; e = (q-p)/np.linalg.norm(q-p); no = np.array([-e[1], e[0]])
        if no[0] < 0: no = -no
        cc = mid+no*math.sqrt(Rr*Rr-(np.linalg.norm(q-p)/2)**2)
        kids.append(grp("point", [bx("b", -p[0], p[0], 1.9, q[1], z0, z1, c), cyl("bite", R([*cc, zm]), Rr, dz+.2, c, axis="z", mode="sub", **M)]))
        return grp(n, kids+[bx("sill", -2, 2, imp, 5, z0-.1, z1+.1, c, mode="intersect")], **k)
    body = [bx("mass", -W2, W2, 0, H, -d, d, CO, .05), bx("ledge", .70, W2+.012, imp-.095, imp, -d-.012, d+.012, CO_L, .2, **M), grp("low_hole", [bx("low", -.755, .755, -1, imp-.10, -1, 1, CO_D)], mode="sub")]
    gap = bx("gap", -.695, .695, -1, imp+.02, -1, 1, CO_D, mode="sub")
    zf = d-fl
    # front face; the group is mirrored to the back
    f = [bx("rim_o", -px-.075, px+.075, imp-.02, py+.075, .10, d+.012, CO_L, .06), bx("rim_step", -px-.035, px+.035, imp-.1, py+.035, d-.015, 1, CO_D, mode="sub"), bx("field", -px, px, imp-.1, py, .05, 1, CO_D, mode="sub")]
    body.append(bx("sink", -px, px, imp+.0, py, zf, 1, CO_D, mode="sub", mirror="z"))
    f = [grp("panel", f+[bx("foot", -2, 2, imp, 5, -1, 1, CO, mode="intersect")])]
    f += [opening("a1", .135, .1, d-.002, CO_L), opening("a2", .100, d-.030, 1, CO_D, mode="sub"), opening("a3", .062, .1, d-.012, CO_L), opening("a4", .030, d-.040, 1, CO_D, mode="sub")]
    v = []; z = zf+.006; t = .021
    # roundel in the corner
    cx, cy, r = .965, 2.325, .185
    v += [grp("roundel", [cyl("o", [0, 0, 0], r, .080, CO_L, axis="z", round=.25), cyl("i", [0, 0, .05], r-.040, .075, CO_D, axis="z", mode="sub")], at=[cx, cy, zf]), rosette("rose", cx, cy, .130, zf+.018, CO_L, CO_D, 10, .055)]
    # stem along the top into the middle
    v += [swirl("top1", .635, 2.42, .105, 0, 1, t, z, CO_L, lead=[(.79, 2.25), (.765, 2.33)]), swirl("top2", .40, 2.455, .080, 180, -1, t, z, CO_L, lead=[(.53, 2.24), (.40, 2.25), (.33, 2.34)]),
          swirl("top3", .205, 2.505, .050, 0, 1, t*.9, z, CO_L, lead=[(.29, 2.37), (.27, 2.43)], turns=1.0)]
    v += leaf("l1", .50, 2.29, 78, .24, .036, z, CO_L, CO_D, 30)+leaf("l2", .55, 2.265, 5, .22, .036, z, CO_L, CO_D, 30)+leaf("l3", .30, 2.42, 85, .14, .026, z, CO_L, CO_D, 45)+leaf("l4", .765, 2.42, 65, .15, .028, z, CO_L, CO_D, 40)+leaf("l5", .36, 2.235, 160, .16, .030, z, CO_L, CO_D, -45)
    # down the side
    v += [swirl("s1", 1.085, 2.00, .095, 90, -1, t, z, CO_L, lead=[(.86, 1.99), (.93, 2.09), (1.02, 2.115)]), swirl("s2", 1.075, 1.675, .095, 180, 1, t, z, CO_L, lead=[(1.17, 1.90), (1.06, 1.83), (.985, 1.77)]),
          swirl("s3", 1.110, 1.375, .080, 0, -1, t, z, CO_L, lead=[(1.03, 1.58), (1.13, 1.535), (1.185, 1.46)]), swirl("s4", 1.115, 1.10, .072, 180, 1, t, z, CO_L, lead=[(1.18, 1.30), (1.09, 1.245), (1.045, 1.17)]),
          swirl("s5", 1.100, .895, .062, 0, -1, t, z, CO_L, lead=[(1.09, 1.03), (1.155, .98)], turns=1.1)]
    v += leaf("m1", .90, 1.97, 285, .20, .036, z, CO_L, CO_D, 25)+leaf("m2", 1.185, 1.87, 262, .15, .026, z, CO_L, CO_D, -25)+leaf("m3", .995, 1.76, 250, .17, .034, z, CO_L, CO_D, 40)+leaf("m4", 1.045, 1.56, 265, .15, .030, z, CO_L, CO_D, 30)\
        +leaf("m5", 1.19, 1.29, 262, .13, .024, z, CO_L, CO_D, -25)+leaf("m6", 1.075, 1.24, 262, .12, .026, z, CO_L, CO_D, 25)+leaf("m7", 1.02, .84, 100, .17, .026, z, CO_L, CO_D, -20)+leaf("m8", 1.19, 1.62, 262, .13, .022, z, CO_L, CO_D, -20)
    faces = grp("faces", f+[grp("vine", v, **M)], mirror="z")
    joints = [bx(f"j{i}", x0, x1, y-.005, y+.005, -1, 1, CO_J, mode="seam", blend=.014, chamfer=True, **M) for i, (x0, x1, y) in enumerate(((.5, 2, imp-.05-.045), (px+.078, 2, 1.86)))]
    chips = [box(f"chip{i}", R(p), R(s), CO_D, rotate=R(a), mode="sub") for i, (p, s, a) in enumerate((((1.39, 1.87, .28), (.09, .10, .07), (20, 35, 40)), ((-1.39, 2.76, .27), (.14, .10, .12), (30, 20, 40)), ((-.73, .02, .29), (.13, .10, .08), (35, 25, 15)), ((1.40, .60, .27), (.07, .16, .07), (10, 45, 12)),
             ((1.0, 2.76, -.28), (.22, .07, .08), (40, 0, 8)), ((-1.39, .80, -.28), (.08, .12, .08), (15, 40, 30)), ((1.38, .0, -.27), (.12, .10, .12), (35, 40, 0)), ((-1.40, 1.3, .28), (.06, .20, .06), (5, 45, 6))))]
    rng = np.random.default_rng(5); pore = []
    for i in range(20):
        zz = [1, -1][i % 2]; x = rng.uniform(.80, 1.34)*[1, -1][i//2 % 2]; y = rng.uniform(.06, .64) if i < 13 else rng.uniform(1.0, 2.5); x = x if i < 13 else math.copysign(rng.uniform(1.315, 1.36), x)
        w = rng.uniform(.018, .040); pore.append(ball(f"pore{i}", R([x, y, zz*d]), R([w*1.4, w, w*.9]), CO_J, mode="sub", rotate=[0, 0, float(rng.integers(0, 90))]))
    about = ("Mass: a square stone frame on two plain piers. Cut: a many-lobed opening that ends in an ogee point (one circle per lobe), the same outline grown four times as stepped mouldings, a sunk spandrel field inside a moulded border. "
             "Added: roundel with a rosette in each corner, a vine of curls and grooved leaves down to the impost ledge. Joints at the imposts and in the border; chips and coral pores. Mirror x, both faces alike.")
    return about, tags("arch", ["lobed arch", "cusped arch", "scalloped arch", "carved archway", "swahili arch", "coral stone arch"], "opening", {"Stone": LIME}, cut={"shape": "rect", "at": [0, 0, 0], "size": [2.16, 2.52]}, setting=["home", "palace"]), \
        [L("Stone", body+[faces, opening("hole", 0, -1, 1, CO_D, mode="sub"), gap, *joints, *chips, *pore], .92)]


WD, WD_L, WD_D = "#85593a", "#9a6a46", "#4f3120"
TEAK = {"material": "teak", "finish": ["carved"]}
DW, DH = 1.28, 2.08                                        # what stands in the frame: the door
def fret(n, at, pitch, w, l, m, z, c, along="y", hand=1, b=.026, h=.05):
    """Row of m square hooks, each a bar bent four times. One repeated box a bar."""
    u, v = w/2-b/2, l/2-b/2; q = [(-u, 0, b, l), (0, v, w, b), (u, .0+b*.0, b, l), ((w/2-b/2)/2, -v, w/2+b/2, b), (0, -.13*l, b, l*.62)]
    out = []
    for i, (x, y, a, d_) in enumerate(q):
        x *= hand; X, Y, A_, D_ = (x, y, a, d_) if along == "y" else (y, x, d_, a)
        rep = lin(1, m, 1, 0, pitch, 0) if along == "y" else lin(m, 1, 1, pitch, 0, 0)
        out.append(box(f"{n}{i}", R([at[0]+X, at[1]+Y, z]), R([A_, D_, h]), c, round=.12, repeat=rep))
    return out

@design("african/architecture/doors/doorframe_swahili")
def doorframe_swahili():
    ow, oh = DW/2+.01, DH+.01; d = .31; i1 = ow+.185; b0, b1 = i1+.055, i1+.055+.265; W2 = b1+.045; H = 2.86
    t0 = H-.045-.255                                       # underside of the top band
    zo, zi = d, d-.085                                     # outer order in front, inner order set back
    body = [bx("outer", i1, W2, 0, H, -zo, zo, WD, .02, **M), bx("head", -W2, W2, oh+.185, H, -zo, zo, WD, .02), bx("inner", ow, i1+.02, 0, oh+.2, -zi, zi, WD, .02, **M), bx("inner_head", -i1, i1, oh, oh+.2, -zi, zi, WD, .02)]
    zb = zo-.045                                           # ground of the carved bands
    cuts = [bx("side_band", b0, b1, .045, H-.045, zb, 1, WD_D, mode="sub", **M), bx("top_band", -b1, b1, t0, H-.045, zb, 1, WD_D, mode="sub"),
            bx("frieze", -i1+.02, i1-.02, oh+.255, t0-.055, zb-.02, 1, WD_D, mode="sub"), bx("fret_v", ow+.030, i1-.030, .50, oh+.155, zi-.035, zo-.0, WD_D, mode="sub", **M), bx("fret_h", -i1+.030, i1-.030, oh+.030, oh+.155, zi-.035, zo, WD_D, mode="sub")]
    beads = [bx("bead_in", i1-.004, i1+.036, 0, oh+.21, zo-.03, zo+.014, WD_L, .35, **M), bx("bead_in_h", -i1-.036, i1+.036, oh+.18, oh+.22, zo-.03, zo+.014, WD_L, .35), bx("bead_out", W2-.034, W2, 0, H, zo-.03, zo+.014, WD_L, .3, **M), bx("bead_top", -W2, W2, H-.034, H, zo-.03, zo+.014, WD_L, .3),
             bx("shelf", -i1-.03, i1+.03, t0-.055, t0-.012, zo-.05, zo+.030, WD_L, .3)]
    foot = [bx("block", ow-.0, i1+.0, 0, .30, zi-.1, zi+.050, WD, .08, **M), bx("ring1", ow, i1, .315, .365, zi-.1, zi+.055, WD_L, .5, **M), bx("ring2", ow, i1, .375, .405, zi-.1, zi+.030, WD, .4, **M), bx("ring3", ow, i1, .415, .480, zi-.1, zi+.055, WD_L, .5, **M)]
    fz = zi-.035+.018
    fr = [grp("fret_side", fret("k", (ow+.0925, (.51+oh+.02)/2), .1985, .112, .172, 8, fz, WD_L), **M)]
    n = 7; p = (2*ow-.02)/n; fr += fret("h", (0, oh+.0925), p, .112, p-.024, n, fz, WD_L, "x")
    fr.append(grp("corner", [box("tile", [0, 0, 0], [.112, .112, .05], WD_L, round=.12), box("sunk", [0, 0, .02], [.076, .076, .03], WD_D, mode="sub"), ball("bud", [0, 0, .008], [.052, .052, .04], WD_L)], at=R([ow+.0925, oh+.0925, fz]), **M))
    # running vine of the outer band: a wave with a curl and a flower in each bend
    v = []; z = zb+.008; xm = (b0+b1)/2; m = 9; y0, y1 = .10, t0+.0; q = (y1-y0)/m; a = .086
    wave = [(xm+a*math.sin(math.pi*(k/4))*(1 if k % 8 else 1), y0+q*(k/4), z, .019) for k in range(4*m+1)]
    v.append(spl("stem", wave, WD_L))
    for k in range(m):
        s = 1 if k % 2 else -1; yy = y0+q*(k+.5)            # the wave bends to -s*... on this step
        side_ = 1 if k % 2 == 0 else -1; x = xm-side_*.030
        v.append(swirl(f"curl{k}", x, yy, .092, 0 if side_ > 0 else 180, side_, .017, z, WD_L, turns=1.05, core=.50, per=9))
        v.append(rosette(f"rose{k}", x, yy-.004, .042, z+.004, WD_L, WD_D, 5, .034))
        for u in (1, -1): v += leaf(f"lf{k}{u}", xm-side_*.015, yy+u*q*.43, 90+side_*(90-u*-22), .118, .021, z, WD_L, WD_D, u*side_*25)
    vt = []; ym = (t0+H-.045)/2; xe = xm; m = 4; q = xe/m
    vt.append(spl("stem", [(q*(k/4), ym-a*math.sin(math.pi*(k/4)), z, .019) for k in range(4*m+1)], WD_L))
    for k in range(m):
        side_ = -1 if k % 2 == 0 else 1; yy = ym-side_*.030; x = q*(k+.5)
        vt.append(swirl(f"curl{k}", x, yy, .092, 90*side_, -side_, .017, z, WD_L, turns=1.05, core=.50, per=9)); vt.append(rosette(f"rose{k}", x, yy, .042, z+.004, WD_L, WD_D, 5, .034))
        for u in (1, -1):
            if k < m-1 or u < 0: vt += leaf(f"lf{k}{u}", x+u*q*.43, ym-side_*.015, -side_*90-side_*u*22*-1, .118, .021, z, WD_L, WD_D, -u*side_*25)
    # corner flower where the bands meet
    vt.append(rosette("corner", xm, ym+.005, .098, z+.006, WD_L, WD_D, 8, .05))
    # frieze: large scrolls in pairs beside a middle flower
    fy = (oh+.255+t0-.055)/2; zz = zb-.02+.012; h = (t0-.055-oh-.255)/2; fv = [grp("mid", [rosette("r", 0, fy, .100, zz+.006, WD_L, WD_D, 8, .06)])]
    fm = []
    for k in range(3):
        x = .245+.215*k; s = 1 if k % 2 else -1
        fm += [swirl(f"f{k}", x, fy, .088, 90*s+180, s, .019, zz, WD_L, lead=[(x-.155, fy+s*.055), (x-.075, fy+s*-.0+s*.092*-0+s*.098)] if 0 else (), turns=1.15, core=.42, per=9), rosette(f"fr{k}", x, fy, .034, zz+.004, WD_L, WD_D, 5, .034)]
        fm += leaf(f"fl{k}", x-.107, fy-s*.085, 90*s, .165, .024, zz, WD_L, WD_D, -30*s)
    fv.append(grp("pairs", fm, **M))
    front_ = grp("faces", cuts and [*beads, *foot, *fr, grp("vine_side", v, **M), grp("vine_top", vt, **M), *fv], mirror="z")
    joints = [bx("mitre", W2-.4, W2+.1, t0-.021, t0-.015, -1, 1, WD_D, mode="seam", blend=.006, chamfer=True, **M)] if 0 else []
    about = ("An open carved door frame that takes the Swahili double door (opening 1.30 x 2.09). Mass: two jambs and a head in two steps, the inner one set back. Cut: sunk bands round the outside, along the head and round the opening. "
             "Added: a running vine with a curl and flower in every bend, a frieze of scrolls beside a middle flower, a square hooked fret round the opening, three-ring feet with plain blocks, beaded edges. Mirror x, front and back alike.")
    return about, tags("doorway", ["door frame", "carved door frame", "swahili door frame", "zanzibar doorway", "wooden portal", "door surround"], "opening", {"Wood": TEAK}, cut={"shape": "rect", "at": [0, 0, 0], "size": R([2*(i1+.13), H-.16])}, setting=["home", "palace"]), \
        [L("Wood", body+[grp("sunk", [{k_: v_ for k_, v_ in c.items() if k_ != "mode"} for c in cuts], mode="sub", mirror="z"), front_]+joints, .65)]


@design("african/architecture/doors/door_swahili")
def door_swahili():
    X, H = DW/2, DH; fw = .115; d = .27; sill = .085; ix = X-fw; iy = H-fw
    fr = [bx("jamb", ix, X, 0, H, -d, d, WD, .03, **M), bx("head", -X+.004, X-.004, iy, H, -d+.004, d-.004, WD, .03), bx("sill", -X+.004, X-.004, 0, sill, -d+.004, d-.004, WD, .04),
          bx("stop", ix-.030, ix+.01, sill-.01, iy+.01, -.02+.0, -.02+.045, WD_D, **M)] if 0 else [bx("jamb", ix, X, 0, H, -d, d, WD, .03, **M), bx("head", -ix-.02, ix+.02, iy, H, -d+.006, d-.006, WD, .02), bx("sill", -ix-.02, ix+.02, 0, sill, -d+.006, d-.006, WD, .02)]
    # inner edge moulding of the frame, in front, and the pegged joints
    fr += [grp("face", [bx("bead_v", ix+.012, ix+.040, sill+.0, iy+.040, d-.01, d+.012, WD_L, .35, **M), bx("bead_h", -ix-.040, ix+.040, iy+.012, iy+.040, d-.01, d+.012, WD_L, .35), cyl("peg", [X-.042, H-.05, d], .015, .024, WD_D, axis="z", **M), cyl("peg_low", [X-.042, .045, d], .015, .024, WD_D, axis="z", **M)], mirror="z")]
    zl0, zl1 = -.02, .045; gap = .004; y0, y1 = sill-.004, iy+.004; lw = ix+.004
    ym = (y0+y1)/2; pw = lw/3; tones = [WD, "#7d5235", "#8b5e3d"]
    leaves = {}
    for nm, s in (("left", -1), ("right", 1)):
        w = [bx(f"plank{i}", *sorted((s*(pw*i+.002), s*(pw*(i+1)-(.002 if i < 2 else 0)))), y0, y1, zl0, zl1, tones[(i+(s > 0)) % 3], .10) for i in range(3)]
        w += [bx("core", *sorted((s*.002, s*(lw-.001))), y0+.001, y1-.001, zl0+.004, zl1-.022, WD_D)]
        # back: three ledges with a chamfer
        w += [bx("ledge", *sorted((s*.045, s*(lw-.035))), ym-.055, ym+.055, zl0-.045, zl0+.004, WD_L, .2, repeat=lin(1, 3, 1, 0, .74, 0))]
        bosses = [ball("dome", R([s*(lw+.045)/2+.0, ym, zl1+.004]), [.066, .066, .062], "#b8923f", repeat=lin(3, 5, 1, .148, .385, 0)), cyl("collar", R([s*(lw+.045)/2, ym, zl1+.002]), .040, .014, "#a07c33", axis="z", round=.3, repeat=lin(3, 5, 1, .148, .385, 0)),
                  cyl("clench", R([s*(lw+.045)/2, ym, zl0-.047]), .016, .014, "#a07c33", axis="z", round=.3, repeat=lin(3, 3, 1, .148, .74, 0))]
        leaves[nm] = (w, bosses)
    # centre post, fixed to the right leaf and covering the joint: carved blocks and leaf cups in turn
    m = 5; P = (y1-y0-.06)/m; zc = zl1+.022; yb = y0+.03; post = [bx("strip", -.052, .052, y0+.004, y1-.004, zl1-.010, zl1+.022, WD_D, .1)]
    for j in range(m):
        yy = yb+P*j; b0, b1 = yy+.115, yy+P-.045; hb = b1-b0; bm = (b0+b1)/2
        post += [bx(f"blk{j}", -.068, .068, b0, b1, zl1, zc+.040, WD, .16), bx(f"pan{j}", -.046, .046, b0+.024, b1-.024, zc+.022, 1, WD_D, mode="sub")]
        if j % 2: post += [almond(f"seed{j}", R([0, bm, zc+.018]), .026, hb/2-.036, .040, WD_L), *[bx(f"bar{j}{k}", -.044, .044, bm+k*hb*.21-.006, bm+k*hb*.21+.006, zc+.0, zc+.036, WD_L, .3) for k in (-1, 1)]]
        else: post += [rh(f"loz{j}", .040, hb/2-.030, .034, WD_L, at=R([0, bm, zc+.018])), rh(f"loz_in{j}", .024, hb/2-.062, .05, WD_D, at=R([0, bm, zc+.030]), mode="sub"), ball(f"bud{j}", R([0, bm, zc+.024]), [.034, .050, .040], WD_L)]
        post += [bx(f"collar{j}", -.070, .070, b1-.002, b1+.018, zl1, zc+.048, WD_L, .45), bx(f"foot{j}", -.070, .070, b0-.018, b0+.002, zl1, zc+.048, WD_L, .45)]
        # cup of leaves between two blocks
        c0, c1 = yy-.030, b0-.014
        if j == 0: c0 = yy-.018
        post += [ball(f"petal{j}", R([0, c0+(c1-c0)*.52, zc+.008]), R([.036, (c1-c0)*1.02, .064]), WD_L), spl(f"petal_o{j}", [(.020, c0+.006, zc+.006, .012), (.036, c0+(c1-c0)*.45, zc+.010, .018), (.060, c1-.012, zc+.014, .013)], WD_L, **M)]
    leaves["right"][0].append(grp("post", post))
    lay_ = [L("Wood", fr, .7)]
    for nm in ("left", "right"): lay_ += [L(f"Wood_{nm}", leaves[nm][0], .65), L(f"Metal_{nm}", leaves[nm][1], .35, 1)]
    about = ("Swahili double door in a plain pegged frame; the outside (1.28 x 2.08) fits the opening of the carved Swahili door frame. Mass: a deep frame with a sill. Two leaves of three planks each, with ledges behind. Repeats: brass bosses, 3 by 5 a leaf, their clenched ends behind. "
             "Added: a carved centre post on the right leaf that covers the joint: sunk blocks with slats or a seed, cups of leaves between them. Leaves are parts and swing inwards.")
    lm = {"Wood": {"material": "teak"}}
    for nm in ("left", "right"): lm[f"Wood_{nm}"] = {"material": "teak", "finish": ["carved"]} if nm == "right" else {"material": "teak"}; lm[f"Metal_{nm}"] = {"material": "brass"}
    parts = {f"leaf_{nm}": {"layers": [f"Wood_{nm}", f"Metal_{nm}"], "joint": "hinge", "pivot": R([s*(lw-.01), ym, zl0]), "axis": [0, 1, 0]} for nm, s in (("left", -1), ("right", 1))}
    return about, tags("door", ["double door", "studded door", "swahili door", "zanzibar door", "wooden door", "brass studded door"], "opening", lm, parts=parts, cut={"shape": "rect", "at": [0, 0, 0], "size": R([DW-.11, DH-.055])}, setting=["home", "palace"]), lay_


# ---------------------------------------------------------------- Latin American stone
SG, SL, SD, SE = "#a59c86", "#b7ae97", "#565044", "#cfc7ad"
def MST(*cond): return {"material": "stone", "finish": ["carved"], **({"condition": list(cond)} if cond else {})}
RUINS = dict(setting=["ruins", "temple"])
TOWN = dict(setting=["town", "home"])
def coil(n, at, ang, r, d, c, g, turns=1.6, w=.02, start=0, hand=1, core=.30, **k):
    """Round boss (axis = local z) with one smooth spiral groove round a raised eye."""
    m = int(turns*14); pts = []
    for i in range(m+1):
        t = i/m; a = math.radians(start)+hand*2*math.pi*turns*t; q = r*(1.04-(1.04-core)*t); pts.append((q*math.cos(a), q*math.sin(a), d/2+w*.15, max(.0105, w*(1-.25*t))))
    return grp(n, [cyl("boss", [0, 0, 0], r, d, c, axis="z", round=.35), spl("spiral", pts, g, w*.3, mode="sub")], at=R(at), rotate=ang, **k)
def feather(n, l, w, th, c, g, barbs=3, **k):
    """Stone feather: a pointed leaf standing on its root (y 0) along +y, broad face +z, with a cut quill and slanting barbs."""
    kids = [ball("pillow", [0, l*.46, 0], [w*1.30, l*1.24, th], c), almond("vane", [0, l/2, 0], w/2, l/2, th*2, c, mode="intersect"), box("quill", [0, l*.44, th*.47], [.020, l*.80, th*.34], g, mode="sub", round=.4)]
    kids += [box(f"barb{i}", R([w*.25, l*(.30+.20*i), th*.48]), R([w*.46, .013, th*.42]), g, mode="sub", rotate=[0, 0, 48], mirror="x") for i in range(barbs)]
    return grp(n, kids, **k)

@design("latin_american/architecture/carvings/head_serpent_feathered")
def head_serpent_feathered():
    C, CL, G, E = SG, SL, SD, SE; cy = .70
    skull = [ball("cranium", [0, .800, .50], [.60, .52, .70], C), spl("snout", [(0, .79, .60, .200), (0, .765, .84, .170), (0, .735, 1.06, .140)], C, .07), box("upper_jaw", [0, .690, .86], [.47, .19, .72], C, round=.75, blend=.04),
             ball("cheek", [.185, .60, .46], [.27, .46, .42], C, blend=.05, **M), ball("orbit", [.150, .860, .68], [.24, .24, .44], C, blend=.05, **M), box("lower_jaw", [0, .385, .78], [.46, .165, .84], C, round=.5, blend=.04, rotate=[-3, 0, 0]), box("maw", [0, .53, .62], [.36, .30, .54], C, round=.3, blend=.02)]
    F = Skin2(skull); sd = side()
    # mouth: long, low, with a round corner, a little wider in front
    mouth = grp("mouth", [cyl("corner", [0, .545, .575], .062, 1.4, G, axis="x"), box("mid", [0, .548, 1.02], [1.4, .125, .90], G), box("roof", [0, .570, 1.02], [1.4, .125, .90], G, rotate=[-3, 0, 0]), box("floor", [0, .525, 1.02], [1.4, .125, .90], G, rotate=[3.5, 0, 0])], mode="sub", blend=.01)
    core = [box("palate", [0, .56, .74], [.30, .26, .56], "#7a7261", round=.1)]
    # lips: a broad band round the open mouth, with a second fold outside it
    lip_p = [(0, .628, 1.226), (.115, .626, 1.222), (.200, .628, 1.170), (.234, .640, 1.05), (.240, .648, .90), (.248, .640, .74), (.266, .612, .60), (.272, .545, .535), (.264, .478, .585), (.246, .447, .72), (.236, .436, .90), (.224, .432, 1.05), (.172, .440, 1.165), (.085, .446, 1.205), (0, .448, 1.210)]
    lip = [spl("lip", [(*p, r) for p, r in zip(lip_p, (.042, .042, .042, .038, .034, .034, .036, .038, .036, .034, .033, .033, .034, .034, .034))], CL, .008, **M)]
    fold = [lay("fold", F, sd, [(1.10, .735), (.92, .728), (.74, .722), (.58, .688), (.475, .610), (.465, .500), (.54, .405), (.70, .368), (.92, .358)], [.014, .026, .029, .031, .033, .033, .031, .027, .013], .006, C, .008, **M)]
    fang = lambda n, p, c=E: spl(n, p, c, 0, **M)
    teeth = [fang("fang", [(.150, .640, 1.180, .052), (.152, .545, 1.205, .046), (.146, .465, 1.195, .032), (.138, .405, 1.165, .011)]), fang("fang2", [(.200, .640, 1.000, .050), (.204, .540, 1.010, .043), (.202, .470, .990, .029), (.198, .420, .955, .011)]),
             fang("incisor", [(.048, .63, 1.205, .036), (.048, .575, 1.215, .032), (.048, .550, 1.212, .022)]), fang("low_fang", [(.100, .440, 1.150, .036), (.100, .520, 1.160, .029), (.100, .565, 1.150, .012)])]
    teeth += [ball(f"molar_up{i}", R([.206+.006*i, .596-.002*i, .885-.082*i]), [.066, .092, .072], E, **M) for i in range(4)]+[ball(f"molar_low{i}", R([.206+.006*i, .478+.004*i, .900-.082*i]), [.066, .088, .072], E, **M) for i in range(4)]
    chin = [box("chin", [0, .370, 1.170], [.30, .150, .115], CL, round=.6, blend=.01), box("chin_strap", [0, .385, 1.005], [.500, .190, .085], CL, round=.45), ball("chin_bead", [.0, .345, 1.225], [.11, .085, .06], E), *[box(f"chin_cut{i}", [0, .385, 1.005+.026*i], [.6, .30, .010], G, mode="seam", blend=.007) for i in (-1, 1)]]
    # nose: two round nostrils looking forward on the end of the snout, ridges behind them
    nose = [ball("nose", [0, .845, 1.085], [.34, .165, .23], C, blend=.05), spl("nostril", [(.080, .885, 1.00, .062), (.084, .885, 1.090, .070), (.086, .880, 1.155, .058)], C, .02, **M), spl("hole", [(.088, .884, 1.13, .032), (.090, .884, 1.26, .034)], G, mode="sub", **M),
            box("lip_split", [0, .72, 1.25], [.016, .22, .14], G, mode="sub"), *[ball(f"ridge{i}", R([0, .935+.022*i, .935-.095*i]), R([.23+.03*i, .085, .100]), C, blend=.012) for i in range(3)]]
    Fn = Skin2(skull+nose[:2]+[nose[1]])
    # eye: ball in a sunk ring, under a brow band that runs back into a great curl
    q, nn = on(F, sd, (.735, .845)); ang = frame(unit(A([.93, .16, .26])), (0, 1, 0)); q = A([.236, .842, .740])
    eye_ = [grp("eye", [cyl("ring", [0, 0, -.010], .110, .100, CL, axis="z", round=.5), cyl("pit", [0, 0, .060], .078, .070, G, axis="z", mode="sub"), ball("ball", [0, 0, .008], [.132, .132, .110], E), grp("iris", [cyl("o", [0, 0, .06], .036, .05, G, axis="z"), cyl("i", [0, 0, .06], .021, .2, E, axis="z", mode="sub")], mode="sub")], at=R(q), rotate=ang, **M)]
    brow = [spl("brow", [(.095, .900, .985, .018), (.150, .940, .885, .036), (.212, .960, .755, .045), (.262, .940, .610, .048), (.296, .865, .510, .048), (.312, .770, .445, .046), (.318, .690, .375, .040)], CL, .008, **M),
            spl("under", [(.215, .735, .985, .013), (.262, .728, .85, .028), (.286, .745, .70, .032), (.300, .790, .585, .028), (.302, .850, .545, .014)], C, .008, **M),
            grp("curl", [coil("volute", [0, 0, 0], [0, 0, 0], .165, .125, CL, G, turns=1.75, w=.021, start=215, hand=-1)], at=[.292, .905, .335], rotate=frame(unit(A([.96, .15, .10])), (0, 1, 0)), **M)]
    snarl = [groove(f"snarl{i}", Fn, sd, [(1.12, .790+.036*i), (1.03, .800+.034*i), (.94, .782+.032*i), (.87-.02*i, .775+.030*i)], .012, G, .011, **M) for i in range(2)]
    crown = [groove("crown", F, look((0, .95, .60), 0, 80), [(.075, .20), (.080, .05), (.120, -.12), (.105, -.26)], .012, G, .011, **M)]
    # ruff: two rings of feathers round the neck, leaning back
    neck = [cyl("neck", [0, cy, .175], .345, .35, C, axis="z", round=.12), cyl("collar", [0, cy, .300], .372, .085, CL, axis="z", round=.6)]
    ruff = [grp("back_ring", [grp("turn", [feather("f", .440, .300, .110, C, G)], rotate=[-7, 0, 0])], at=[0, cy, .090], repeat=rad(12, .255, "z"), rotate=[0, 0, 15]), grp("front_ring", [grp("turn", [feather("f", .400, .280, .110, CL, G)], rotate=[-14, 0, 0])], at=[0, cy, .205], repeat=rad(12, .245, "z"))]
    tongue = []
    chips = [box(f"chip{i}", R(p), R(s_), G, rotate=R(a), mode="sub") for i, (p, s_, a) in enumerate((((-.25, .33, .74), (.10, .06, .05), (20, 30, 15)),))]
    solid = ruff+neck+[grp("head", [*skull, *nose[:2], *fold, mouth, *core, *nose[2:], *lip, *eye_, *brow, *snarl, *crown, *teeth, *chin, *chips]), box("flat_back", [0, .5, -1], [4, 4, 2], C, mode="sub")]
    about = ("The great feathered serpent's head that juts from a temple wall; flat behind on z = 0. Mass: cranium, long snout, cheeks and lower jaw blended as one stone. Cut: long mouth with a round corner, nostrils, snarl lines. Added: lips as a band round the mouth with a second fold, four curved fangs, molars, "
             "ringed eye under a brow that ends in a big curl, strapped chin. Repeats: two rings of pointed feathers round the neck, leaning back to the wall. Mirror x.")
    return about, tags("carving", ["serpent head", "feathered serpent", "quetzalcoatl head", "snake head", "aztec carving", "temple carving", "stone head"], "wall", {"Stone": MST("chipped")}, depicts="serpent", **RUINS), [L("Stone", solid, .85)]


@design("latin_american/architecture/carvings/mask_rain_god")
def mask_rain_god():
    C, CL, G, E = "#a09886", "#b0a893", "#524d42", "#bdb59f"; Z = .16
    slab = [grp("slab", [box("plate", [0, .60, Z/2], [1.20, 1.20, Z], "#928a78", round=.12), box("corners", [0, .60, Z/2], [1.20, 1.20, 1.20], "#928a78", round=.11, mode="intersect")]), *[box(f"nick{i}", R(p_), R(q), "#7f7868", rotate=R(a), mode="sub") for i, (p_, q, a) in enumerate((((.61, .93, .17), (.07, .13, .07), (25, 40, 18)), ((-.61, .30, .17), (.06, .17, .06), (-20, 45, -15)), ((-.32, 1.215, .17), (.17, .05, .07), (45, 15, 6)), ((.46, -.01, .17), (.13, .06, .06), (40, -15, 9))))]]
    X = 0
    # face: a broad shallow mass with cheeks, set on the plate
    face = [box("face", [0, .43, .185], [.66, .66, .20], C, round=.75), ball("cheek", [.185, .34, .24], [.30, .30, .20], C, blend=.05, **M), ball("temple", [.215, .60, .22], [.28, .30, .22], C, blend=.05, **M), ball("bridge", [0, .56, .26], [.16, .40, .18], C, blend=.05)]
    # goggles
    gz = .315; gx, gy = .182, .530
    goggles = [grp("goggle", [cyl("ring", [0, 0, 0], .118, .150, CL, axis="z", round=.45), cyl("step", [0, 0, .078], .090, .040, G, axis="z", mode="sub"), cyl("inner", [0, 0, .030], .088, .085, E, axis="z", round=.5)], at=[gx, gy, gz], **M),
               cyl("eye_hole", [gx, gy, gz+.03], .054, .30, "#1f1d19", axis="z", round=0, mode="sub", **M)]
    brow = [grp("brow", [spl("plate", [(.060, .672, .325, .030), (.140, .700, .330, .038), (.230, .692, .315, .038), (.310, .655, .275, .030)], CL), spl("line", [(.095, .690, .372, .0115), (.160, .712, .378, .0125), (.230, .704, .364, .0115)], G, mode="sub")], **M), ball("brow_bead", [0, .712, .325], [.085, .085, .080], E), cyl("bead_ring", [0, .712, .310], .052, .03, C, axis="z", round=.4)]
    nose = [spl("nose", [(0, .665, .325, .034), (0, .580, .350, .044), (0, .480, .385, .052), (0, .420, .400, .060)], CL, .02), ball("tip", [0, .400, .410], [.135, .115, .125], CL, blend=.02), ball("wing", [.064, .392, .375], [.090, .085, .100], CL, blend=.015, **M), ball("nostril", [.050, .356, .405], [.038, .040, .050], G, mode="sub", **M)]
    # lip: one thick band over the mouth that curls round at both ends
    lp = [(0, .300, .345, .048), (.110, .300, .345, .048), (.205, .284, .335, .048), (.275, .232, .310, .046), (.282, .160, .295, .042), (.232, .110, .290, .038), (.172, .110, .290, .032)]
    ln = [(0, .302, .399, .0125), (.110, .302, .399, .0125), (.205, .287, .389, .0125), (.274, .232, .362, .0120), (.281, .160, .343, .0115), (.236, .112, .334, .0110)]
    maw = [box("maw", [0, .175, .270], [.44, .20, .16], G, round=.5), box("maw_deep", [.165, .180, .36], [.13, .10, .22], "#2a2722", round=.6, mode="sub", **M)]
    mouth = maw+[grp("lip", [spl("band", lp, CL), spl("line", ln, G, mode="sub"), ball("notch", [0, .352, .390], [.05, .03, .05], G, mode="sub")], **M)]
    fangs = [grp("fang", [spl("f", [(.128, .280, .325, .040), (.128, .195, .345, .040), (.150, .110, .345, .032), (.200, .055, .330, .023), (.245, .045, .310, .011)], E), spl("fl", [(.128, .270, .372, .0110), (.129, .195, .390, .0115), (.150, .118, .383, .0110)], G, mode="sub")], **M)]
    tz = .345
    tongue = [box("tongue", [0, .130, tz], [.150, .330, .110], CL, round=.35), box("t_field", [0, .125, tz+.060], [.108, .27, .030], G, mode="sub", round=.1), box("t_bar", [0, .118, tz+.045], [.026, .23, .030], E, round=.4), box("t_steps", [0, .150, tz+.044], [.100, .022, .030], E, round=.3, repeat=lin(1, 3, 1, 0, .070, 0)), cyl("t_eye", [0, .035, tz+.044], .034, .034, E, axis="z", round=.3), cyl("t_eye_h", [0, .035, tz+.07], .014, .05, G, axis="z", mode="sub")]
    # headband: two rolls with a row of square beads between, bowed forward like a hat brim
    def band(n, y, r, h, c, d=.0, **k): return grp(n, [S("cylinder", "o", [0, y, .10], [2*r, h, .62+d], c, round=.35), box("front", [0, y, .60], [2, 1, 1.0], c, mode="intersect")], **k)
    beads = [box(f"bead{i}", R([.355*math.sin(math.radians(a)), .800, .10+.300*math.cos(math.radians(a))]), [.056, .066, .050], E, round=.3, rotate=[0, a, 0]) for i, a in enumerate((0,))]
    bx_ = []
    for i in range(6):
        x = .029+.0585*i; zz = .10+.302*math.sqrt(1-(x/.362)**2); sl = math.degrees(math.atan2(.302**2*x, .362**2*(zz-.10))); bx_.append(box(f"bead{i}", R([x, .800, zz-.006]), [.047, .064, .050], E, round=.3, rotate=R([0, sl, 0]), **M))
    hat = [band("crown", .800, .350, .16, G), band("roll_low", .740, .375, .052, CL, .05), band("roll_top", .862, .385, .056, CL, .07), *bx_]
    # five upright plume tablets
    plume = []
    for i, (x, a, h) in enumerate(((0, 0, .235), (.142, -8, .230), (.272, -17, .220))):
        k = [box("tab", [0, h/2, 0], [.118, h, .11], CL, cone=-.0) if 0 else trap("tab", .100, .132, 0, h, .11, CL), box("sink", [0, h*.62, .055], [.078, h*.52, .035], G, mode="sub"), box("inner", [0, h*.68, .030], [.044, h*.30, .050], E, round=.12), box("bar", [0, h*.20, .055], [.090, .014, .030], G, mode="sub"), box("bar2", [0, h*.43, .040], [.050, .020, .040], E, round=.2)]
        plume.append(grp(f"plume{i}", k, at=[x, .872-.012*i, (.235, .225, .190)[i]], rotate=[0, 0, a], **({} if i == 0 else M)))
    # ear pieces: scroll, tablet, ring with a hanging drop
    ex = .462; ez = Z+.045
    ear = [spl("scroll", [(x, y, ez+.01, w) for x, y, w in sp(ex+.012, .800, .072, 1.35, 215, -1, .026, lead=[(ex-.092, .665), (ex-.078, .705)], t1=.020, core=.18, per=12)], CL), ball("scroll_eye", [ex+.012, .800, ez+.012], [.038, .038, .06], E),
           box("tab1", [ex, .640, ez], [.185, .115, .100], CL, round=.25), box("tab1_sink", [ex, .640, ez+.055], [.135, .070, .040], G, mode="sub", round=.2), box("tab1_in", [ex, .640, ez+.030], [.094, .036, .050], E, round=.35), box("tab2", [ex, .562, ez-.008], [.165, .040, .095], C, round=.35), box("gap", [ex, .697, ez+.01], [.150, .030, .09], C, round=.3),
           grp("ring", [cyl("o", [0, 0, 0], .108, .110, CL, axis="z", round=.3), cyl("i", [0, 0, .04], .060, .10, G, axis="z", mode="sub"), box("open", [0, -.10, .03], [.105, .16, .12], G, mode="sub")], at=[ex, .425, ez]),
           box("drop1", [ex, .370, ez+.005], [.082, .130, .085], E, round=.2), box("drop1_s", [ex, .392, ez+.050], [.046, .046, .030], G, mode="sub"), trap("drop2", .150, .090, .175, .305, .10, CL, z=ez) if 0 else grp("drop2", [trap("t", .150, .092, 0, .125, .095, CL), box("v", [0, .035, .05], [.013, .075, .03], G, mode="sub", repeat=lin(3, 1, 1, .040, 0, 0))], at=[ex, .185, ez]), box("drop3", [ex, .160, ez], [.160, .050, .105], C, round=.35)]
    solid = slab+[grp("head", face+goggles[:1]+goggles[1:]), *brow, *nose, *mouth, *fangs, *tongue, *hat, *plume, grp("ears", ear, **M), box("flat_back", [0, .5, -1], [4, 4, 2], G, mode="sub")]
    about = ("A wall plaque with the goggle-eyed rain god. Mass: a round-cornered plate, a broad low face blended with cheeks and temples. Cut: deep eye holes through ringed goggles, corners of the mouth, lines in lip and brow. Added: goggles, brow plates, broad nose, a lip band that curls round at its ends, two long bent fangs, a patterned tongue, "
             "a bowed headband of two rolls with square beads, five plume tablets, and ear pieces (scroll, tablet, ring with a drop). Mirror x, flat behind.")
    return about, tags("mask", ["rain god", "tlaloc mask", "god mask", "aztec mask", "goggle eyed god", "temple carving", "stone plaque"], "wall", {"Stone": MST("chipped")}, **RUINS), [L("Stone", solid, .85)]


# ================================================================ PART 2
def spiral_line(cx, cy, r, turns, a0, hand, core=.18, per=11): return [(x, y) for x, y, _ in sp(cx, cy, r, turns, a0, hand, .01, core=core, per=per)]

@design("latin_american/architecture/carvings/relief_jaguar")
def relief_jaguar():
    C, CL, G, E = "#aaa28f", "#b3ab97", "#57524a", "#bdb59f"; W, H, Z, zf = 1.46, .96, .20, .10
    X = lambda px: (px-348)*.00262; Y = lambda py: (540-py)*.00262
    slab = [grp("slab", [box("plate", [0, H/2, Z/2], [W, H, Z], "#a19985", round=.18), box("corners", [0, H/2, Z/2], [W, H, W], "#a19985", round=.10, mode="intersect"), box("field", [0, H/2+.005, .5+zf], [W-.165, H-.160, 1.0], "#827b6a", round=.05, mode="sub", blend=.012),
            *[box(f"nick{i}", R(p_), R(q), "#8b8371", rotate=R(a), mode="sub") for i, (p_, q, a) in enumerate((((.73, .60, .20), (.05, .10, .06), (20, 45, 10)), ((-.735, .36, .20), (.05, .08, .07), (-15, 40, -12)), ((-.30, .965, .20), (.12, .04, .05), (45, 10, 5)), ((.36, -.004, .20), (.10, .04, .05), (40, -12, 6)), ((.655, .74, .205), (.03, .09, .04), (10, 40, 5)), ((-.10, .895, .205), (.10, .03, .04), (40, 5, -4)), ((.05, .078, .205), (.08, .03, .035), (40, 8, 5))))]])]
    q = lambda n, pts, z, b=.03, c=C, **k: spl(n, [(X(x), Y(y), z+(d[0] if d else 0), r*.00262) for x, y, r, *d in pts], c, b, **k)
    z = .165
    far = [q("fore_far", [(262, 352, 38), (228, 392, 27), (212, 420, 22), (184, 446, 17), (160, 464, 15)], .140, .02), q("hind_far", [(432, 372, 36), (440, 412, 25), (446, 440, 18), (424, 466, 15), (408, 482, 15)], .135, .02)]
    body = [q("trunk", [(278, 335, 50), (330, 342, 56), (395, 340, 50), (450, 336, 50), (490, 342, 52)], z, .05), ball("chest", R([X(312), Y(348), z]), [.31, .35, .21], C, blend=.05), ball("rump", R([X(492), Y(346), z]), [.29, .33, .21], C, blend=.05),
            q("neck", [(290, 330, 46), (250, 312, 44, .01), (218, 296, 42, .02)], z, .05),
            q("fore", [(316, 372, 42, .02), (322, 414, 32, .02), (306, 452, 22, .02), (292, 482, 20, .02)], z, .035), q("hind", [(500, 372, 46, .02), (532, 410, 34, .02), (556, 436, 23, .02), (546, 462, 18, .02), (536, 484, 18, .02)], z, .035)]
    head = [ball("skull", R([X(212), Y(275), .185]), R([.245, .225, .215]), C, blend=.04), q("muzzle", [(188, 284, 30, .035), (160, 288, 25, .035), (138, 290, 22, .03)], z, .035), q("jaw", [(222, 325, 26, .02), (188, 345, 17, .03), (160, 348, 15, .03), (146, 342, 13, .03)], z, .02)]
    tail = [q("tail", [(520, 322, 19), (560, 318, 18), (582, 288, 18), (572, 256, 17), (540, 238, 16), (500, 238, 15), (460, 252, 14), (420, 262, 14), (388, 254, 13), (375, 234, 12), (386, 216, 12), (402, 216, 12), (405, 228, 11)], .140, .012)]
    beast = far+body+head+tail; F = Skin2(beast)
    on2 = lambda pts: [(X(a), Y(b)) for a, b in pts]
    ln = lambda n, pts, w=.0085: groove(n, F, front, on2(pts), w, G, .009)
    def ring_(n, x, y, r, w=.0085): return lay(n, F, front, [(X(x)+r*cs(30*i), Y(y)+r*sn(30*i)) for i in range(14)], .0105, .003, G, .002, mode="sub")
    def whirl(n, x, y, r, a0, hand, turns=1.9): return groove(n, F, front, spiral_line(X(x), Y(y), r, turns, a0, hand), .0095, G, .010)
    # mouth: an open wedge with teeth
    mouth = [q("maw", [(132, 318, 11, .09), (160, 320, 13, .09), (186, 318, 9, .09), (200, 312, 5, .08)], z, .004, G, mode="sub"), q("maw_low", [(140, 326, 9, .09), (164, 328, 9, .09)], z, .004, G, mode="sub")]
    lip = [q("lip", [(128, 306, 6, .070), (150, 305, 7, .082), (180, 303, 7, .082), (202, 306, 7, .076), (208, 318, 6, .070), (190, 330, 6, .070), (164, 338, 6, .066), (144, 336, 6, .056)], z, .006, CL)]
    teeth = [q("fang", [(145, 306, 7, .066), (146, 320, 5.5, .068), (147, 328, 3.9, .064)], z, 0, E), q("fang_low", [(156, 338, 6, .056), (155, 326, 5, .060), (154, 319, 3.9, .058)], z, 0, E), *[ball(f"tooth{i}", R([X(164+10*i), Y(313), z+.060]), [.022, .032, .030], E) for i in range(3)]]
    nose = [ball("nose", R([X(128), Y(280), z+.050]), [.055, .058, .080], CL, blend=.012), ball("nostril", R([X(124), Y(284), z+.092]), [.026, .020, .03], G, mode="sub")]
    ex, ey = X(190), Y(266)
    eye_ = [grp("eye", [almond("lid", [0, 0, 0], .050, .028, .06, CL, rotate=[0, 0, 90], round=.2) if 0 else grp("lid", [almond("a", [0, 0, 0], .030, .052, .055, CL, round=.25)], rotate=[0, 0, 90]), grp("open", [almond("b", [0, 0, .03], .019, .038, .04, G)], rotate=[0, 0, 90], mode="sub"), ball("ball", [0, 0, .006], [.040, .036, .044], E), cyl("pupil", [0, 0, .03], .0075, .03, G, axis="z", mode="sub")], at=R([ex, ey, .278]), rotate=[0, -10, -14])]
    brow = [q("brow", [(168, 258, 7, .080), (186, 246, 9, .100), (212, 246, 9, .102), (228, 258, 7, .092)], z, .008, CL)]
    ear = [grp("ear", [ball("shell", [0, 0, 0], [.130, .130, .130], C), ball("cup", [.002, -.004, .072], [.072, .076, .070], G, mode="sub")], at=R([X(262), Y(249), .175]), rotate=[0, 0, 0])]
    paws = []
    for i, (px, py, zz, w) in enumerate(((152, 474, .150, 1), (280, 488, .190, 1.1), (396, 490, .142, 1), (520, 489, .190, 1.1))):
        cx, cy_ = X(px), Y(py)+.004
        k = [ball("pad", [0, 0, 0], R([.150*w, .078*w, .110]), C)]+[ball(f"toe{j}", R([-.058*w+.036*w*j, -.010+.004*j, .022]), R([.046*w, .060*w, .090]), CL, blend=.004) for j in range(4)]+[ball(f"claw{j}", R([-.066*w+.036*w*j, -.024+.004*j, .062]), [.016, .020, .026], E) for j in range(4)]
        paws.append(grp(f"paw{i}", k, at=R([cx, cy_, zz])))
    # carved coat: whirls on shoulder and haunch, rings, bands
    coat = [whirl("shoulder", 322, 330, .078, 100, 1), whirl("haunch", 497, 330, .080, 60, -1), whirl("knee", 310, 392, .040, 200, 1, 1.4), whirl("hip", 520, 388, .040, 20, -1, 1.4),
            ring_("r1", 386, 320, .030), ring_("r2", 398, 357, .030), ring_("r3", 240, 297, .024, .008), ring_("r4", 238, 402, .026, .008), ring_("r5", 432, 404, .026, .008),
            ln("edge1", [(292, 302), (276, 330), (274, 362), (290, 392)]), ln("edge2", [(462, 298), (452, 326), (456, 358), (472, 390)]), ln("band1", [(352, 304), (386, 298), (420, 300), (446, 306)]), ln("band2", [(356, 384), (386, 386), (420, 382), (448, 374)]), ln("band3", [(414, 322), (430, 330), (440, 344), (436, 362)]), ln("band4", [(352, 366), (366, 346), (366, 330), (356, 316)]),
            ln("leg1", [(302, 430), (318, 436), (334, 428)]), ln("leg2", [(292, 452), (306, 460), (322, 454)]), ln("leg3", [(534, 436), (550, 446), (568, 438)]), ln("leg4", [(196, 428), (206, 440), (222, 444)]), ln("leg5", [(430, 436), (446, 446), (460, 440)]),
            ln("ruff", [(240, 270), (246, 300), (240, 330), (224, 352)]), ln("cheek", [(214, 296), (222, 310), (218, 328)]), ln("snout", [(140, 296), (156, 296), (172, 292)], .007)]
    tl = [ln(f"tail{i}", p_, .008) for i, p_ in enumerate((((566, 304), (582, 308), (596, 302)), ((560, 252), (566, 240), (562, 226)), ((508, 250), (506, 238), (500, 226)), ((452, 266), (448, 254), (440, 244))))]
    solid = slab+[grp("jaguar", beast+coat+tl+mouth), *lip, *teeth, grp("nose_", nose), *eye_, *brow, *ear, *paws, box("flat_back", [0, .5, -1], [4, 4, 2], G, mode="sub")]
    about = ("A stone wall panel with a jaguar walking to the left in high relief. Mass: a round-cornered slab; trunk, chest, rump, neck, skull and four jointed legs blended as one body. Cut: the sunk field that leaves a frame, open jaws, whirls on shoulder and haunch, rings and bands on the coat (each laid on the skin), chipped edges. "
             "Added: lip, fangs, brow, lidded eye, round ear, toes with claws, tail curling over the back.")
    return about, tags("relief", ["jaguar relief", "jaguar carving", "big cat relief", "stone panel", "temple relief", "aztec carving"], "wall", {"Stone": MST("chipped")}, depicts="jaguar", **RUINS), [L("Stone", solid, .85)]


@design("latin_american/architecture/stairs/balustrade_serpent")
def balustrade_serpent():
    C, CL, G, E = SG, SL, SD, SE; w = .20                    # half width: the side walls of the kit's temple stairs are .40 thick
    Zb, Zf = -1.0, 1.02
    plinth = [box("plinth", [0, .115, .01], [.52, .23, 2.02], "#988f7a", round=.06), box("ledge", [0, .245, .01], [.47, .05, 2.0], C, round=.3),
              *[box(f"pj{i}", R([0, .10, z]), [1, .27, .010], G, mode="seam", blend=.013, chamfer=True) for i, z in enumerate((-.42, .12, .55))]]
    path = [(0, 1.235, -1.16, .222), (0, 1.235, -.95, .222), (0, 1.232, -.74, .224), (0, 1.170, -.52, .226), (0, 1.005, -.355, .222), (0, .790, -.235, .214), (0, .610, -.085, .206), (0, .520, .100, .200), (0, .505, .30, .195)]
    body = [spl("body", path, C)]
    # belly plates: two bands that follow the underside
    pp = np.array(path, float); c = pp[:, 1:3]; tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; dn = np.column_stack([-tg[:, 1], tg[:, 0]]); 
    off = lambda o, r, a=0, b=8: [(0, *(c[i]+dn[i]*o), r) for i in range(a, b)]
    band = [grp("belly", [spl("b1", off(.130, .192), C), spl("b2", off(.225, .170), CL), spl("b3", off(.300, .140, 0, 7), C)])]
    fill = [box("core", [0, .62, -.72], [.30, .76, .58], "#857d6a"), spl("core_curve", [(0, .82, -.62, .15), (0, .62, -.47, .15), (0, .42, -.30, .14), (0, .37, -.05, .11)], "#857d6a"), box("core_low", [0, .36, -.10], [.30, .22, 1.0], "#857d6a")]
    # stepped fret block below the body, both sides
    fz0, fz1 = -1.0, -.50; hb = .115
    fret_ = [box("f_block", [0, .535, -.780], [.42, .57, .46], C, round=.10), box("f_sink", [w+.03, .537, -.800], [.10, .43, .355], "#6d6657", mode="sub", mirror="x", round=.05)]
    fx = w-.02
    def rib(n, z0, z1, y0, y1): return box(n, R([fx, (y0+y1)/2, (z0+z1)/2]), R([.075, y1-y0, z1-z0]), CL, round=.25, mirror="x")
    hook = [spl("hook", [(fx+.004, .27+(y-.27)*.86, -1+(z+1)*.92, r) for z, y, r in ((-.965, .425, .036), (-.86, .425, .036), (-.70, .428, .036), (-.635, .455, .036), (-.622, .54, .036), (-.622, .68, .036), (-.640, .765, .036), (-.71, .790, .036), (-.83, .785, .036), (-.895, .745, .036), (-.905, .66, .035), (-.895, .575, .034), (-.835, .545, .033), (-.770, .560, .032), (-.755, .625, .031), (-.790, .655, .031), (-.815, .640, .030))], CL, mirror="x")]
    fret_ += hook
    # scales in staggered rows over the back
    F = Skin2(body); wr = wrap([p[:3] for p in path]); cc = curve(pp, 14)[:, :3]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cc, axis=0), axis=1))]; sl /= sl[-1]
    t0, n = .072, 17; rays, ups = [], []
    for j in range(n):
        t = t0+.0515*j; k = min(len(cc)-2, int(np.searchsorted(sl, t))); d = cc[k]-cc[k+1]; d = d/np.linalg.norm(d)
        for a in ((0, 40, 80) if j % 2 else (20, 60, 100)):
            rays.append(wr(t, a)); ups.append([0, d[1], d[2]])
    P, N = F.hits(rays); sc = []
    for i, (p_, nn, u) in enumerate(zip(P, N, ups)):
        mid = abs(p_[0]) < .01; k = {} if mid else M
        sc.append(ball(f"scale{i}", R(p_+nn*.004), [.160, .185, .066], CL if i % 5 else C, rotate=frame(nn, u, 14), **k))
    # head
    Z = .22
    skull = [ball("cranium", [0, .605, .36], [.44, .44, .46], C), spl("snout", [(0, .650, .42, .150), (0, .655, .62, .130), (0, .660, .84, .105)], C, .05), box("upper", [0, .620, .68], [.36, .13, .56], C, round=.6, blend=.03, rotate=[-7, 0, 0]), ball("cheek", [.105, .47, .36], [.24, .40, .38], C, blend=.04, **M),
             box("jaw", [0, .345, .66], [.37, .120, .64], C, round=.5, blend=.03), box("tongue_bed", [0, .43, .55], [.24, .16, .40], "#6d6657", round=.3)]
    H_ = Skin2(skull); sd = side()
    mouth = grp("mouth", [cyl("corner", [0, .452, .455], .036, 1.4, G, axis="x"), box("floor", [0, .455, .86], [1.4, .090, .82], G, rotate=[2, 0, 0]), box("mid", [0, .490, .90], [1.4, .10, .80], G, rotate=[-6, 0, 0]), box("roof", [0, .505, .88], [1.4, .10, .86], G, rotate=[-10.5, 0, 0])], mode="sub", blend=.008)
    lp = [(0, .604, .972, .026), (.080, .602, .965, .026), (.150, .598, .915, .026), (.176, .582, .80, .025), (.184, .556, .66, .026), (.192, .520, .53, .028), (.200, .455, .432, .030), (.192, .405, .50, .027), (.184, .392, .66, .025), (.178, .390, .82, .025), (.146, .392, .935, .026), (.080, .394, .972, .026), (0, .394, .978, .026)]
    lip = [spl("lip", lp, CL, .006, **M)]
    folds = [lay(f"fold{i}", H_, sd, [(.40+.0*i, .600+.012*i), (.345-.045*i, .540+.01*i), (.330-.052*i, .455), (.345-.048*i, .375-.012*i), (.415-.03*i, .325-.012*i)], [.010, .020, .023, .020, .010], .004, C, .005, **M) for i in range(3)]
    tooth = lambda n, x, y0, y1, z, r: spl(n, [(x, y0, z, r), (x, (y0+y1)/2, z+.006, r*.72), (x, y1, z, .0105)], E, 0, **M)
    teeth = [tooth("up_fang", .128, .600, .435, .925, .034), tooth("up_front", .045, .600, .510, .960, .026), tooth("low_front", .045, .400, .490, .950, .024), tooth("low_fang", .140, .395, .530, .845, .030)]
    for i in range(4): teeth += [tooth(f"up{i}", .158+.004*i, .575-.016*i, .470-.004*i, .785-.078*i, .031-.002*i)]
    for i in range(3): teeth += [tooth(f"low{i}", .158+.004*i, .392, .488-.012*i, .748-.078*i, .028-.002*i)]
    nose = [ball("nose", [0, .735, .885], [.25, .125, .17], C, blend=.03), ball("wing", [.070, .755, .890], [.115, .115, .135], CL, blend=.012, **M), ball("hole", [.082, .762, .955], [.050, .044, .06], G, mode="sub", **M), *[ball(f"ridge{i}", R([0, .775+.012*i, .775-.075*i]), R([.17+.02*i, .060, .078]), C, blend=.008) for i in range(3)]]
    ang = frame(unit(A([.95, .20, .22])), (0, 1, 0))
    eye_ = [grp("eye", [cyl("ring", [0, 0, -.012], .078, .085, CL, axis="z", round=.5), cyl("pit", [0, 0, .045], .056, .055, G, axis="z", mode="sub"), ball("ball", [0, 0, .004], [.094, .094, .080], E), cyl("iris", [0, 0, .045], .017, .04, G, axis="z", mode="sub")], at=[.172, .680, .565], rotate=ang, **M)]
    brow = [spl("brow", [(.085, .755, .735, .016), (.135, .790, .650, .028), (.175, .800, .555, .033), (.200, .775, .455, .033), (.212, .715, .380, .028)], CL, .006, **M), spl("lid", [(.165, .605, .740, .011), (.186, .600, .640, .020), (.200, .612, .535, .020), (.208, .660, .450, .012)], C, .006, **M),
            grp("ear", [coil("volute", [0, 0, 0], [0, 0, 0], .094, .105, CL, G, turns=1.5, w=.015, start=20, hand=1)], at=[.190, .800, .275], rotate=frame(unit(A([.97, .18, .05])), (0, 1, 0)), **M), ball("crest", [0, .815, .33], [.26, .11, .28], C, blend=.02)]
    head = grp("head", [*skull, *nose[:2], *folds, mouth, *nose[2:], *lip, *eye_, *brow, *teeth])
    solid = [grp("snake", [*body, *band, *fill, *fret_, *sc, box("end", [0, 1, -3], [4, 6, 4], C, mode="sub")]), *plinth, head]
    about = ("The end of a stair's side wall as a great serpent; .40 thick like the side walls of the kit's temple stairs, its flat end at z = -1 set against them, head to the front. Mass: a thick body that leaves the wall level, arches down and runs out into the head at the foot, on a jointed plinth. "
             "Added: staggered overlapping scales laid on the back, belly bands along the underside, a fret block with a squared spiral on both sides, head with ringed eyes, ear curls, lip band and pointed teeth. Cut: wedge mouth, cheek folds, nostrils. Mirror x.")
    return about, tags("balustrade", ["serpent balustrade", "stair end", "snake railing", "serpent stair", "temple stair wall", "snake statue", "maya serpent"], "ground", {"Stone": MST("weathered")}, depicts="serpent", **RUINS), [L("Stone", solid, .85)]


CR, CR_L, CR_D, CR_J = "#c6baa0", "#d6ccb4", "#a2977f", "#6e6450"      # the colonial stone of the kit
@design("latin_american/architecture/arches/arch_baroque")
def arch_baroque():
    W2, Rr, ys, d = 1.56, 1.0, 1.50, .27; ck = 3.06; H = 3.30
    body = [bx("pier", Rr, W2, .30, ys, -d, d, CR, .02, **M), bx("wall", -W2, W2, ys-.01, ck+.02, -d, d, CR, .02), cyl("hole", [0, ys, 0], Rr, 2, CR_D, axis="z", mode="sub"), bx("hole_low", -Rr, Rr, -1, ys+.01, -1, 1, CR_D, mode="sub")]
    base = [bx("plinth", Rr-.07, W2+.05, 0, .26, -d-.07, d+.07, CR_D, .08, **M), bx("torus", Rr-.05, W2+.035, .25, .32, -d-.05, d+.05, CR_L, .7, **M), bx("fillet", Rr-.02, W2+.012, .315, .355, -d-.02, d+.02, CR, .2, **M)]
    imp = [bx("neck", Rr-.025, W2+.012, ys-.235, ys-.200, -d-.025, d+.025, CR_L, .5, **M), bx("cap1", Rr-.035, W2+.015, ys-.115, ys-.060, -d-.035, d+.035, CR, .3, **M), bx("cap2", Rr-.070, W2+.035, ys-.065, ys+.0, -d-.07, d+.07, CR_L, .15, **M)]
    corn = [bx("c1", -W2-.012, W2+.012, ck-.03, ck+.03, -d-.02, d+.02, CR_L, .3), bx("c2", -W2-.035, W2+.035, ck+.025, ck+.10, -d-.055, d+.055, CR, .5), bx("c3", -W2-.075, W2+.075, ck+.095, H, -d-.10, d+.10, CR_L, .08)]
    # one face, mirrored to the back
    def disc(n, r, z0, z1, c, **k): return cyl(n, [0, ys, (z0+z1)/2], r, z1-z0, c, axis="z", **k)
    av = [disc("a1", 1.375, .1, d+.045, CR_L), disc("a2", 1.325, d+.012, 1, CR_D, mode="sub"), disc("a3", 1.295, .1, d+.032, CR), disc("a4", 1.175, d+.010, 1, CR_D, mode="sub"), disc("a5", 1.150, .1, d+.024, CR_L), disc("a6", Rr, -1, 1, CR_D, mode="sub"),
          bx("upper", -2, 2, ys, 4, -1, 1, CR, mode="intersect")]
    av += [grp(f"vj{i}", [box("j", [0, 1.2, 0], [.009, .7, 2], CR_J)], at=[0, ys, 0], rotate=[0, 0, a], mode="seam", blend=.012, chamfer=True) for i, a in enumerate((-72, -52, -32, 32, 52, 72))]
    z = d+.012; f = [grp("archivolt", av)]
    f.append(grp("pier_panel", [bx("p_rim", Rr+.085, W2-.085, .45, ys-.33, d-.02, d+.018, CR_L, .2), bx("p_sink", Rr+.120, W2-.120, .485, ys-.365, d-.012, 1, CR_D, mode="sub"), bx("p_in", Rr+.165, W2-.165, .53, ys-.41, d-.03, d+.010, CR, .2)], **M))
    # spandrel: a great curl in the corner, one arm of leaves to the keystone and one down
    t = .032; v = [swirl("great", 1.205, 2.715, .165, 60, 1, t, z, CR_L, lead=[(1.47, 2.30), (1.465, 2.47), (1.44, 2.66), (1.385, 2.80)], turns=1.55, t1=.024), ball("great_eye", R([1.205, 2.715, z+.006]), [.085, .085, .080], CR_L),
         swirl("arm_top", .845, 2.835, .085, 200, -1, .026, z, CR_L, lead=[(1.09, 2.58), (.99, 2.62), (.85, 2.70)] if 0 else [(1.10, 2.905), (1.00, 2.82), (.90, 2.735), (.80, 2.745)], turns=1.2),
         swirl("arm_low", 1.385, 2.165, .070, 30, 1, .024, z, CR_L, lead=[(1.45, 2.38), (1.475, 2.28)], turns=1.1)]
    v += leaf("s2", .755, 2.775, 165, .27, .050, z, CR_L, CR_D, -45)+leaf("s3", .80, 2.905, 178, .24, .040, z, CR_L, CR_D, 30)+leaf("s4", .92, 2.745, 215, .20, .042, z, CR_L, CR_D, -45)+leaf("s1", 1.00, 2.84, 75, .15, .034, z, CR_L, CR_D, 60)
    v += leaf("s5", 1.45, 2.60, 228, .24, .048, z, CR_L, CR_D, -40)+leaf("s6", 1.46, 2.42, 222, .22, .046, z, CR_L, CR_D, -35)+leaf("s7", 1.445, 2.15, 275, .24, .044, z, CR_L, CR_D, -30)+leaf("s8", 1.36, 2.115, 262, .21, .040, z, CR_L, CR_D, -35)+leaf("s9", 1.40, 2.80, 75, .17, .036, z, CR_L, CR_D, 55)+leaf("s10", 1.115, 2.595, 205, .23, .046, z, CR_L, CR_D, 40)
    f.append(grp("spandrel", v, **M))
    # keystone: a tapering console leaning out, acanthus with two curls
    y0, h = Rr+ys-.09, ck-(Rr+ys)+.10; kz = d+.10; kl = kz+.006
    k = [trap("block", .33, .50, 0, h, .50, CR, z=kz-.25), trap("rim_sink", .25, .41, .050, h-.045, .06, CR_D, z=kz+.015, mode="sub")]
    lz = kz-.010
    kv = [swirl("volute", .108, h-.150, .074, 100, -1, .024, lz+.012, CR_L, lead=[(.022, .16), (.030, .30), (.040, h-.16), (.066, h-.085)], turns=1.35, core=.2), ball("eye", R([.108, h-.150, lz+.02]), [.045, .045, .07], CR_L)]
    kv += leaf("k1", .030, .250, 62, .19, .034, lz+.008, CR_L, CR_D, -45)+leaf("k2", .030, .150, 60, .17, .032, lz+.010, CR_L, CR_D, -45)+leaf("k3", .025, .175, 285, .15, .030, lz+.012, CR_L, CR_D, 35)
    key = grp("keystone", [grp("lean", k+[grp("carving", kv, **M), *leaf("mid", 0, .30, 90, .24, .036, lz+.018, CR_L, CR_D, 0), *leaf("drop", 0, .215, 270, .17, .036, lz+.022, CR_L, CR_D, 0)], at=[0, y0, 0], rotate=[5, 0, 0])])
    cap = [bx("k1", -.30, .30, ck-.035, ck+.035, 0, d+.20, CR_L, .3), bx("k2", -.335, .335, ck+.03, ck+.12, 0, d+.245, CR, .5), bx("k3", -.385, .385, ck+.115, H+.055, 0, d+.295, CR_L, .08)]
    faces = grp("faces", f+[key]+cap, mirror="z")
    joints = [box(f"j{i}", R(p), R(s_), CR_J, mode="seam", blend=.011, chamfer=True, **M) for i, (p, s_) in enumerate((([1.28, .84, 0], [.62, .009, 1]), ([1.0, H-.06, 0], [.009, .32, 1])))]
    chips = [box(f"chip{i}", R(p), R(s_), CR_D, rotate=R(a), mode="sub") for i, (p, s_, a) in enumerate((((1.62, .24, .34), (.10, .08, .08), (30, 35, 20)), ((-1.60, H, .37), (.16, .05, .06), (40, 20, 5)), ((-.93, .0, .34), (.10, .08, .07), (30, 40, 0))))]
    about = ("A free-standing baroque arch of dressed stone. Mass: two panelled piers on moulded plinths, a wall over them. Cut: a round opening 2.0 wide and 2.5 high; the archivolt is one disc cut back in five steps, with radial joints. "
             "Added: moulded imposts, a cornice that breaks forward over the keystone, a keystone leaning out with acanthus leaves and two curls, in each corner a great curl with leaves along both arms. Mirror x, front and back alike.")
    return about, tags("arch", ["baroque arch", "stone archway", "carved arch", "colonial arch", "church arch", "gateway"], "ground", {"Stone": {"material": "limestone", "finish": ["carved"]}}, **TOWN), [L("Stone", body+base+imp+corn+[faces]+joints+chips, .85)]


@design("latin_american/architecture/columns/capital_twisted")
def capital_twisted():
    C, CL, G, D = CR, CR_L, CR_J, CR_D; H = 1.40
    # twisted shaft: four thick strands
    hel = [spl(f"strand{i}", [(.163*cs(90*i+230*y), y, .163*sn(90*i+230*y), .142) for y in np.linspace(-.12, .68, 9)], C if i % 2 else "#cdc1a8", 0) for i in range(4)]
    shaft = [grp("shaft", [cyl("core", [0, .28, 0], .20, .56, D), *hel, box("cut", [0, .285, 0], [1, .57, 1], C, mode="intersect")])]
    neck = [cyl("fillet", [0, .575, 0], .305, .040, C, round=.2), cyl("torus", [0, .640, 0], .350, .105, CL, round=.9), cyl("fillet2", [0, .700, 0], .300, .040, C, round=.3)]
    bell = [lathe("bell", [0, .94, 0], [[.262, -.25], [.258, -.12], [.262, 0], [.280, .10], [.315, .19], [.365, .25]], D)]
    # lower leaves: eight, tips bent outwards; ry: points in (sideways, height, distance from the axis)
    def acan(n, y0, y1, r0, out, w, lobes=3):
        h = y1-y0; mid = [(0, y0-.01, r0, w*.55), (0, y0+h*.40, r0+.012, w*.72), (0, y0+h*.78, r0+.045, w*.62), (0, y1, r0+out*.62, w*.50), (0, y1-h*.03, r0+out*.95, w*.36), (0, y1-h*.15, r0+out*1.05, w*.18)]
        bl = .92 if lobes < 4 else 1
        k = [ball("blade", R([0, y0+h*.36*bl, r0+.012]), R([w*3.0, h*1.02*bl, .062]), C, rotate=[8, 0, 0]), spl("mid", mid, CL, .010), spl("rib", [(0, y0+.005, r0+w*.55-.004, .010), (0, y0+h*.40, r0+.012+w*.72-.003, .0115), (0, y0+h*.78, r0+.045+w*.60-.001, .0105)], "#ddd2ba", .003)]
        for i in range(lobes):
            a = y0+h*(.02+.70/lobes*i); f = 1-.10*i; q = .66/lobes*3
            k.append(spl(f"lobe{i}", [(w*.30, a, r0+.014+.004*i, w*.30*q), (w*.86*f, a+h*.13, r0+.026+.008*i, w*.44*q), (w*1.28*f, a+h*.235, r0+.034+.014*i, w*.34*q), (w*1.40*f, a+h*.295, r0+.056+.016*i, w*.17*q)], CL if i % 2 else "#cec2a9", .003, mirror="x"))
        return grp(n, k)
    low = grp("low_leaves", [acan("leaf", .705, .945, .262, .165, .070)], repeat=rad(8, 0.0001)) if 0 else grp("low_leaves", [grp(f"q{i}", [acan("leaf", .705, .945, .262, .165, .066)], rotate=[0, 45*i, 0]) for i in range(8)])
    high = grp("high_leaves", [grp(f"q{i}", [acan("leaf", .84, 1.095, .285, .135, .060, 3)], rotate=[0, 90*i, 0]) for i in range(4)])
    # corner curls on the diagonals: a stalk that rises, bends out and rolls up; built facing +z
    vy, vz, vr = 1.030, .475, .112
    roll = [coil("roll", [vy*0, 0, 0], [0, 90, 0], vr, .135, CL, G, turns=1.6, w=.016, start=95, hand=-1, core=.26)]
    def corner(i):
        stem = [spl("stalk", [(0, .80, .275, .050), (0, .92, .300, .058), (0, 1.03, .335, .062), (0, 1.115, .395, .058), (0, 1.128, .460, .040)], C), spl("stalk_line", [(.028, .84, .340, .0115), (.028, .95, .368, .0115), (.026, 1.03, .400, .0115)], G, mode="sub", mirror="x")]
        half = grp("rolls", [coil("roll", [0.030, vy, vz], [0, 90, 0], vr, .075, CL, G, turns=1.6, w=.015, start=95, hand=1, core=.26)], mirror="x")
        waist = cyl("waist", [0, vy, vz], vr*.86, .08, C, axis="x")
        tuck = [spl("tuck", [(0, .885, .33, .030), (0, .915, .40, .034), (0, .905, .47, .024), (0, .875, .50, .011)], CL)]
        return grp(f"corner{i}", stem+[half, waist]+tuck, rotate=[0, 45+90*i, 0])
    # small curls that meet under the flowers
    small = grp("small_curls", [grp(f"s{i}", [spl("c", [(x, y, .325+.10*max(0, y-1.0), w) for x, y, w in sp(.088, 1.085, .052, 1.2, 180-20, -1, .020, lead=[(.150, .90), (.120, .98), (.060, 1.03)] if 0 else [(.165, .90), (.150, .99)], t1=.015, core=.22, per=9)], CL, mirror="x")], rotate=[0, 90*i, 0]) for i in range(4)])
    # top slab: hollow-sided square with cut corners, three steps
    def slab(n, y0, y1, a, sag, cc, c, rd=.1):
        Q = (a*a+sag*sag)/(2*sag); return grp(n, [box("sq", [0, (y0+y1)/2, 0], R([2*a, y1-y0, 2*a]), c, round=rd), cyl("side", [0, (y0+y1)/2, 0], Q, 1, c, mode="sub", repeat=rad(4, a-sag+Q)), box("corner", [0, (y0+y1)/2, 0], R([2*cc, 2, 2*cc]), c, rotate=[0, 45, 0], mode="intersect")])
    ab = [slab("ab1", 1.150, 1.205, .455, .085, .565, C), slab("ab2", 1.200, 1.270, .485, .085, .605, D, .3), slab("ab3", 1.262, 1.400, .530, .085, .665, CL, .06)]
    fl = grp("flowers", [grp(f"fl{i}", [rosette("r", 0, 1.215, .088, .435, CL, D, 6, .07)], rotate=[0, 90*i, 0]) for i in range(4)])
    cut = [box("crack", [.20, 1.33, .45], [.009, .30, .5], G, mode="seam", blend=.010, chamfer=True), box("chip", [.47, 1.40, .47], [.10, .06, .10], D, mode="sub", rotate=[25, 45, 0]), box("chip2", [-.30, 1.27, .47], [.12, .05, .05], D, mode="sub", rotate=[40, 5, 8])]
    about = ("Top of a twisted column, 1.4 high; flat below, to stand on a twisted shaft .30 in radius. Mass: four thick strands turned round one another, a ring, a turned bell. Added: eight acanthus leaves with bent tips and four above them, on the diagonals stalks that roll up into paired curls, small curls and a flower in the middle of each side. "
             "Top: a hollow-sided square with cut corners in three steps. Alike on four sides.")
    return about, tags("capital", ["column top", "twisted column", "corinthian capital", "baroque column", "carved capital", "salomonic column"], "surface", {"Stone": {"material": "limestone", "finish": ["carved"]}}, **TOWN), [L("Stone", shaft+neck+bell+[low, high, *[corner(i) for i in range(4)], small, fl]+ab+cut, .85)]


IR, IR_L = "#585a5f", "#74777e"
@design("latin_american/architecture/gates/gate_iron_scroll")
def gate_iron_scroll():
    w0, w1, yb, ym_, yt = .024, .905, .075, 1.02, 2.00; rr = .0175; b = .018; n = 4; p = (w1-w0)/n
    def leaf_(s):
        X = lambda x: s*x
        def bar(nm, x0, x1, y0, y1, h=b, c=IR, rd=.05): return bx(nm, *sorted((X(x0), X(x1))), y0, y1, -h, h, c, rd)
        def st(nm, pts, c=IR): return spl(nm, [(X(x), y, 0, r_) for x, y, r_ in pts], c)
        def scr(cx, cy, r0, a0, hand, turns=1.2, core=.30): return [(x, y, r_*.98) for x, y, r_ in sp(cx, cy, r0, turns, a0, hand, rr, t1=rr*.9, core=core, per=12)]
        out = [bar("stile_in", w0-.020, w0+.020, .03, yt+.03, .022), bar("stile_out", w1-.022, w1+.022, .03, yt+.03, .022), bar("rail_low", w0-.018, w1+.018, yb-.024, yb+.024, .020), bar("rail_mid", w0, w1, ym_-.022, ym_+.022, .020),
               bar("rail_top", w0-.020, w1+.040, yt-.004, yt+.036, .034, IR_L, .15), bar("rail_top2", w0, w1, yt-.060, yt-.032, .017)]
        for i in range(1, n): out.append(bar(f"bar{i}", w0+p*i-b, w0+p*i+b, yb, yt, b))
        # pairs of curls in every bay: hung from the top rail, standing on the bottom rail, small ones either side of the middle rail
        for i in range(n):
            cx = w0+p*(i+.5); g = p/2-b-.005; r0 = g*.47
            def pair(nm, y, up, k=1.0, arch=True):
                q = r0*k; e = g-q; half = [(x, y+up*(yy)) for x, yy in [(xx, yy_) for xx, yy_, _ in scr(e, -.118*k-.0, q, 0, -1, 1.15)]]
                pts = [(0, y-up*.004)]+[(g*.55, y-up*.016*k), (g*.90, y-up*.055*k)]+half
                full = [(-a, c_) for a, c_ in pts[::-1]]+pts[1:]
                return st(nm, [(cx+a, c_, rr) for a, c_ in full])
            out.append(pair(f"top{i}", yt-.062, 1)); out.append(pair(f"low{i}", yb+.026, -1))
            if i: out += [pair(f"mid_a{i}", ym_+.024, -1, .72), pair(f"mid_b{i}", ym_-.024, 1, .72)]
        # half hearts on the meeting stile, above and below the middle rail
        for u, nm in ((1, "heart_up"), (-1, "heart_low")):
            lead = [(w0+.030, ym_+u*.022), (w0+.105, ym_+u*.052), (w0+.150, ym_+u*.125), (w0+.118, ym_+u*.215), (w0+.050, ym_+u*.295)]
            c_ = [(x, y) for x, y, _ in scr(w0+.082, 0, .052, 180, -1, 1.2)]
            out.append(st(nm, [(x, y, rr) for x, y in lead]+[(x, ym_+u*(.375+y), rr) for x, y in c_]))
        # crest: one long S from the curl at the stile over the shoulder to the curl at the middle
        a_ = [(x, y) for x, y, _ in scr(.790, yt+.128, .078, -90, 1, 1.25, .28)]; c2 = [(x, y) for x, y, _ in scr(.205, yt+.140, .088, -90, -1, 1.25, .28)]
        out.append(st("crest", [(x, y, rr*1.1) for x, y in a_[::-1]]+[(x, y, rr*1.1) for x, y in ((.70, yt+.060), (.60, yt+.115), (.50, yt+.220), (.40, yt+.305), (.29, yt+.345), (.17, yt+.335), (.085, yt+.270), (.056, yt+.180), (.085, yt+.090), (.14, yt+.056))]+[(x, y, rr*1.1) for x, y in c2]))
        out.append(bar("crest_tie", .700, .800, yt+.028, yt+.062, .016, IR_L, .2)); out.append(bar("crest_tie2", .150, .245, yt+.028, yt+.066, .016, IR_L, .2))
        # knuckles that turn on the post's pins, collars where bars cross the middle rail
        for k, y in enumerate((.28, 1.72)): out.append(cyl(f"knuckle{k}", [X(w1+.050), y, 0], .030, .11, IR_L, round=.2)); out.append(bar(f"strap{k}", w1-.03, w1+.050, y-.028, y+.028, .012, IR_L, .2))
        for i in range(1, n): out.append(bar(f"collar{i}", w0+p*i-.030, w0+p*i+.030, ym_-.034, ym_+.034, .030, IR_L, .2))
        return out
    left, right = leaf_(-1), leaf_(1)
    # finial, and the strip that covers the gap: on the right leaf
    yf = yt+.030
    right += [bx("cover", -.012, .012, yb, yt-.01, .020, .034, IR_L, .2), bx("lock", .005, .125, ym_+.045-.17, ym_-.035, -.030, .030, IR_L, .12) if 0 else cyl("knob", [.024, ym_, .045], .030, .05, IR_L, axis="z", round=.5),
              lathe("finial", [0, yf+.30, 0], [[.030, -.31], [.026, -.20], [.020, -.05], [.020, .03], [.036, .055], [.036, .075], [.022, .095], [.024, .115], [.044, .165], [.036, .225], [.016, .310], [0, .375]], IR_L), cyl("fin_ring", [0, yf+.205, 0], .040, .030, IR, round=.5),
              spl("barb", [(.010, yf+.335, 0, .0165), (.055, yf+.330, 0, .0155), (.088, yf+.355, 0, .0130), (.092, yf+.395, 0, .0105)], IR_L, mirror="x")]
    xp = w1+.050+.050
    posts = [bx("post", xp-.030, xp+.030, 0, yt+.12, -.030, .030, IR, .06, **M), bx("foot", xp-.046, xp+.055, 0, .05, -.06, .06, IR_L, .1, **M), bx("cap", xp-.040, xp+.040, yt+.115, yt+.145, -.040, .040, IR_L, .2, **M), ball("ball", [xp, yt+.180, 0], [.088]*3, IR_L, **M)]
    posts += [grp("pins", [cyl("pin", [w1+.050, y, 0], .017, .19, IR) for y in (.28, 1.72)]+[bx(f"lug{i}", w1+.036, xp, y-.085-.012, y-.085+.012, -.020, .020, IR, .1) for i, y in enumerate((.28, 1.72))], **M)]
    lm = {"material": "wrought_iron"}; about = ("Garden gate of forged iron, two leaves between slim posts, 2.0 to the top rail. Each leaf: stiles, three rails and three square bars. Repeats: a pair of curls in every bay under the top rail, on the bottom rail and either side of the middle one. "
             "Added: half a heart above and below the middle of each leaf, a long S scroll as the crest, a spear finial and a cover strip on the right leaf, knuckles that turn on the pins of the posts.")
    parts = {f"leaf_{nm}": {"layers": [f"Metal_{nm}"], "joint": "hinge", "pivot": R([s*(w1+.050), 1.0, 0]), "axis": [0, 1, 0]} for nm, s in (("left", -1), ("right", 1))}
    return about, tags("gate", ["iron gate", "wrought iron gate", "garden gate", "scrolled gate", "double gate", "courtyard gate"], "ground", {"Metal": lm, "Metal_left": lm, "Metal_right": lm}, parts=parts, **TOWN), [L("Metal", posts, .5, .8), L("Metal_left", left, .5, .8), L("Metal_right", right, .5, .8)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/he54/numbers.json"; nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{t}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]), end="; ")
    nf.write_text(json.dumps(nums)); print()
if __name__ == "__main__":
    main(sys.argv[1:])
