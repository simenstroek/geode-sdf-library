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
    body = [bx("mass", -W2, W2, 0, H, -d, d, CO, .05), bx("ledge", .70, .86, imp-.095, imp, -d-.012, d+.012, CO_L, .2, **M), grp("low_hole", [bx("low", -.755, .755, -1, imp-.10, -1, 1, CO_D)], mode="sub")]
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
