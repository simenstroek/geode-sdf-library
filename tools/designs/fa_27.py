"""Fantasy batch FA27: market stalls, fireplace, stone shelf, lectern, confessional.  python tools/designs/fa_27.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

SOOT, SOOT_L = "#2f2a26", "#443c34"
RED, GREEN, APPLE, PEAR, CABBAGE, PUMPKIN, BREAD = "#8c2b2b", "#47684f", "#a83a2c", "#b9a23c", "#6f8f4a", "#c2702a", "#b98545"


def beam(n, a, b, s, c=OAK, **k):
    """Square timber from a to b, both in one of the planes x = const or z = const."""
    d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(v*v for v in d)); mid = [(p+q)/2 for p, q in zip(a, b)]
    if abs(d[0]) < 1e-6: return box(n, mid, [s, s, l], c, rotate=[math.degrees(math.atan2(-d[1], d[2])), 0, 0], round=.12, **k)
    return box(n, mid, [l, s, s], c, rotate=[0, 0, math.degrees(math.atan2(d[1], d[0]))], round=.12, **k)


def awning(yr, zr, ye, ze, hw, sag, ov, folds, c2, h=.11, pitch=.2, nm="front", t=.04, valance=True):
    """Cloth slope from the ridge (yr, zr) to the eave (ye, ze): sags between the rafters at x = +-hw, with fold ribs and a scalloped valance.
    Stripes of c2 are a second shell 6 mm proud, clipped to every other scallop width (the preview shows no paint mode)."""
    a = math.atan((yr-ye)/(ze-zr)); l = math.hypot(yr-ye, ze-zr); R = hw*hw/(2*sag)+sag/2; W = 2*(hw+ov)
    n = round(W/pitch); p = W/n; m = n//2                               # n odd: cells 1, 3, 5 ... are coloured, symmetric about x = 0
    y = lambda x, r=R, s=sag: r-s-math.sqrt(r*r-x*x)
    band = lambda ys, d, ro, ri, cy, z, col: [box("band", [0, ys[0], z], [W, ys[1], d], col), cyl("o", [0, cy, z], ro, d+.1, col, axis="z", mode="intersect"),
                                              cyl("i", [0, cy, z], ri, d+.2, col, axis="z", mode="sub")]
    cut = lambda yy, z, sy, sz: grp("cells", [box("cell", [0, 0, 0], [p, sy, sz], c2)], at=[0, yy, z], repeat=lin(nx=m, sx=2*p), mode="intersect")
    shell = lambda col, g: band((-sag/2, sag+t+.02), l+g, R+t/2+g, R-t/2-g, R-sag, 0, col)
    sheet = shell(CANVAS, 0)
    for i, (x, z0, z1, r) in enumerate(folds):
        sheet.append({"name": f"fold{i}", "brush": "cylinder", "from": [x*p, y(x*p)+.004, z0*l/2], "to": [x*p*1.02, y(x*p*1.02)+.004, z1*l/2], "radius": r*.7, "color": CANVAS, "round": 1, "blend": .07})
    pose = {"at": [0, (yr+ye)/2, (zr+ze)/2], "rotate": [math.degrees(a), 0, 0]}
    out = [grp(f"cloth_{nm}", sheet, **pose), grp(f"stripes_{nm}", shell(c2, .006)+[cut(0, 0, 1, l+1)], **pose)]
    if valance:
        s2 = sag*math.cos(a); R2 = hw*hw/(2*s2)+s2/2; yc = ye-s2+R2; z = ze - (.5 if ze > zr else -.5)*sag*abs(math.sin(a)); top = y(W/2, R2, s2)
        vb = lambda col, g: band((ye+(top-s2-h)/2, top+s2+h+.04), .045+2*g, R2+h, R2-.02-g, yc, z, col)
        out += [grp(f"valance_{nm}", vb(CANVAS, 0)), grp(f"valstripes_{nm}", vb(c2, .006)+[cut(ye, z, .9, .3)])]
        out += [cyl(f"scallop{nm}{i}", [x, yc-math.sqrt((R2+h)**2-x*x)+.012, z], p*.47, .052 if i % 2 else .04, c2 if i % 2 else CANVAS, axis="z", mirror="x")
                for i, x in ((i, -W/2+(i+.5)*p) for i in range(n)) if x > -.01]
    return out


def crate(n, at, w, h, d, turn=0, c=PLANK):
    return grp(n, [box("body", [0, h/2, 0], [w, h, d], c, round=.04), box("hollow", [0, h*.75, 0], [w-.06, h, d-.06], OAK_D, mode="sub"),
                   grp("slats", [box("gap", [0, 0, 0], [w+.1, .016, d+.1], OAK_D)], at=[0, h/2, 0], repeat=lin(ny=2, sy=h/3), mode="seam", blend=.012),
                   grp("corners", [box("post", [w/2-.02, h/2+.005, d/2-.02], [.055, h+.01, .055], OAK)], mirror="xz")], at=at, rotate=[0, turn, 0])


def heap(n, at, r, c, pts, leaf=False):
    """Round produce: one fruit per point (x, y, z in radii), a stalk hollow on each."""
    return grp(n, [grp(f"f{i}", [ball("body", [0, 0, 0], [2*r, 1.85*r, 2*r], c), ball("eye", [0, r, 0], [.5*r, .45*r, .5*r], OAK_D, mode="sub", blend=r*.15),
                                 cyl("stalk", [r*.05, r*.8, 0], r*.12, r*.5, OAK)], at=[x*r, y*r, z*r], rotate=[9*(i % 3)-9, 47*i, 8*(i % 2)]) for i, (x, y, z) in enumerate(pts)], at=at)


PILE = [(-1.5, 0, -.8), (.4, 0, -1), (1.7, .1, .2), (-.3, .1, .7), (-1.7, 0, .9), (-.6, 1.2, -.2), (.8, 1.2, .2)]


def loaf(n, at, turn, l=.26):
    return grp(n, [ball("crust", [0, .05, 0], [l, .11, .13], BREAD),
                   grp("slashes", [box("cut", [0, .11, 0], [.016, .03, .14], "#8a5a2c", rotate=[0, 35, 0])], repeat=lin(nx=3, sx=l*.24), mode="sub")], at=at, rotate=[0, turn, 0])


def stall_counter():
    hw, zf, zb, ct = 1.0, .42, -.42, .92
    wood = [box("counter", [0, .47, 0], [2.04, .82, .8], PLANK),
            grp("boards", [box("gap", [0, .45, 0], [.014, 1, .9], OAK_D)], repeat=lin(nx=12, sx=.17), mode="seam", blend=.012),
            grp("end_boards", [box("gap", [0, .45, 0], [2.2, 1, .014], OAK_D)], repeat=lin(nz=4, sz=.17), mode="seam", blend=.012),
            box("sill", [0, .09, 0], [2.14, .1, .9], OAK, round=.1), box("rail", [0, .82, 0], [2.12, .09, .88], OAK, round=.1),
            box("top", [0, ct-.02, .06], [2.3, .075, 1.02], OAK_L, round=.12),
            grp("top_boards", [box("gap", [0, ct+.02, .06], [2.5, .05, .012], OAK_D)], repeat=lin(nz=3, sz=.27), mode="seam", blend=.01),
            box("mid_stile", [0, .45, .41], [.09, .78, .05], OAK, round=.1),
            grp("braces", [beam("brace", [.07, .14, .415], [.93, .77, .415], .075),], mirror="x"),
            grp("end_brace", [beam("brace", [1.035, .14, -.36], [1.035, .77, .36], .07)], mirror="x"),
            grp("posts", [box("post", [hw, 1.13, zf], [.11, 2.0, .11], OAK, round=.12)], mirror="x"),
            grp("back_posts", [box("post", [hw, 1.19, zb], [.11, 2.14, .11], OAK, round=.12)], mirror="x"),
            grp("feet", [box("foot", [hw, .075, 0], [.16, .15, .99], OAK_D, round=.15)], mirror="x")]
    yr, zr, ye, ze, be, bz = 2.52, -.12, 2.1, .72, 2.22, -.62
    for s, (y1, z1) in enumerate(((ye, ze), (be, bz))):
        wood.append(grp(f"rafter{s}", [beam("r", [hw, yr-.07, zr], [hw, y1-.065, z1], .085)], mirror="x"))
    wood += [grp("gable", [beam("tie", [hw, 2.1, -.55], [hw, 2.1, .62], .09), beam("king", [hw, 2.1, zr], [hw, 2.48, zr], .08),
                           beam("knee_f", [hw, 1.7, .42], [hw, 2.08, .08], .07), beam("knee_b", [hw, 1.7, -.42], [hw, 2.08, -.08], .07),
                           beam("knee_x", [.62, 2.01, zf], [.97, 1.66, zf], .07)], mirror="x"),
             cyl("ridge_pole", [0, yr-.11, zr], .045, 2.22, OAK_D, axis="x", round=.2),
             cyl("front_pole", [0, 1.99, zf], .045, 2.2, OAK_D, axis="x", round=.2), cyl("back_pole", [0, 2.11, zb], .045, 2.2, OAK_D, axis="x", round=.2),
             grp("hangers", [box("h", [hw, 2.02, .6], [.06, .1, .06], OAK_D)], mirror="x")]
    cloth = awning(yr, zr, ye, ze, hw, .07, .14, [(-3, -1, 1, .022), (-1, -.3, 1, .028), (1, -1, .6, .02), (3, -.6, 1, .026)], RED)
    cloth += awning(yr, zr, be, bz, hw, .07, .14, [(-3, -1, .9, .022), (1, -.7, 1, .025)], RED, nm="back", valance=False)
    cloth += [cyl("ridge_wrap", [0, yr-.058, zr], .045, 1.0, CANVAS, axis="x", round=.5, blend=.02)]
    y = ct+.015
    goods = [heap("apples", [-.66, y+.17, .2], .07, APPLE, PILE), heap("cabbages", [.02, y+.085, .02], .095, CABBAGE, [(-1.1, 0, 0), (.9, 0, -.4), (.2, 0, 1.3)]),
             loaf("loaf_a", [.66, y+.1, .12], 20), loaf("loaf_b", [.7, y+.1, .28], -35), loaf("loaf_c", [.68, y+.17, .2], 75)]
    wood += [crate("apple_crate", [-.66, y, .2], .46, .17, .34, 8), box("apple_bed", [-.66, y+.08, .2], [.36, .06, .26], STRAW)]
    basket = [lathe("basket", [.68, y+.07, .2], [[.19, -.07], [.24, 0], [.26, .07]], ROPE), ball("well", [.68, y+.17, .2], [.45, .14, .45], "#8d7040", mode="sub"),
              grp("weave", [box("w", [0, 0, 0], [.6, .012, .6], "#8d7040")], at=[.68, y+.05, .2], repeat=lin(ny=2, sy=.045), mode="seam", blend=.012)]
    return ("Mass: boarded counter box; four posts. Added: frame rails, diagonal braces, gable rafters, sagging two-slope canvas (ring shell) with fold ribs and scalloped valances, stripes painted. "
            "Repeats: boards as seams. Mirror: posts, braces, rafters.",
            [L("Wood", wood), L("Cloth", cloth, .95), L("Accent", goods, .7), L("Straw", basket, .9)])


def stall_table():
    hw, zb, zf, th = .82, -.42, .34, .84
    wood = [box("top", [0, th, 0], [1.9, .07, .98], OAK_L, round=.12),
            grp("planks", [box("gap", [0, th+.03, 0], [2.2, .06, .012], OAK_D)], repeat=lin(nz=4, sz=.2), mode="seam", blend=.012),
            grp("legs", [box("leg", [hw, th/2, .36], [.1, th, .1], OAK, round=.12)], mirror="x"),
            grp("poles", [box("back", [hw, 1.2, zb], [.095, 2.4, .095], OAK, round=.2), box("front", [hw, 1.0, zf+.06], [.085, 2.0, .085], OAK, round=.2)], mirror="x"),
            grp("apron", [box("long", [0, th-.08, .36], [1.66, .09, .045], OAK)], mirror="z"),
            grp("short", [box("end", [hw, th-.08, 0], [.045, .09, .76], OAK)], mirror="x"),
            grp("stretch", [box("end", [hw, .2, 0], [.06, .06, .82], OAK_D)], mirror="x"), box("back_stretch", [0, .2, zb], [1.66, .06, .06], OAK_D),
            grp("rafters", [beam("rafter", [hw, 2.36, -.48], [hw, 1.93, .66], .08), beam("knee", [hw, 1.85, zb], [hw, 2.17, -.04], .065)], mirror="x"),
            cyl("back_pole", [0, 2.24, zb], .042, 1.84, OAK_D, axis="x"), cyl("front_pole", [0, 1.84, zf+.06], .042, 1.84, OAK_D, axis="x")]
    cloth = awning(2.44, -.52, 2.0, .7, hw, .085, .12, [(-3, -1, 1, .022), (-1, -.9, .4, .02), (1, -.2, 1, .03), (3, -1, .8, .022)], GREEN, h=.13, pitch=.26)
    cloth += [cyl("back_roll", [0, 2.415, -.52], .045, 1.75, CANVAS, axis="x", round=.5, blend=.02)]
    y = th+.03
    wood += [grp("low_shelf", [box("board", [0, .215, -.04], [1.68, .045, .19], PLANK, round=.1)], repeat=lin(nz=3, sz=.215)),
             crate("crate_low", [-.38, .23, .0], .56, .34, .44, 12), crate("crate_right", [.42, .23, -.04], .5, .2, .42, -9), crate("crate_up", [.44, .425, -.04], .42, .18, .36, 14),
             crate("tray", [-.52, y-.005, .08], .52, .1, .42, -7)]
    goods = [heap("pears", [-.52, y+.08, .08], .06, PEAR, PILE), heap("low_fruit", [-.38, .52, .0], .085, APPLE, PILE[:5]),
             heap("pumpkins", [.0, y+.09, -.05], .11, PUMPKIN, [(-.4, 0, -.6), (1.5, -.15, .9)])]
    pot = lambda n, x, z, s: grp(n, [lathe("body", [0, .12, 0], [[.06, -.12], [.11, -.06], [.11, .02], [.055, .08], [.07, .12]], CLAY), cyl("mouth", [0, .24, 0], .045, .1, OAK_D, mode="sub"),
                                     cyl("band", [0, .085, 0], .113, .018, "#7e4a2e", mode="seam", blend=.01)], at=[x, y-.003, z], rotate=[0, s, 0])
    goods += [pot("jar_a", .5, -.12, 0), pot("jar_b", .7, .12, 40), pot("jar_c", .45, .22, 10)]
    return ("Mass: open plank table on four legs. Added: tall back and lower front poles, rafters and knees, a single lean-to canvas (ring shell) with fold ribs, deep scalloped valance, painted stripes; crates, produce, jars. Mirror: frame.",
            [L("Wood", wood), L("Cloth", cloth, .95), L("Accent", goods, .7)])


def pointed(n, a, R, ys, y0, grow, z, d, c, x=0, **k):
    """Pointed arch prism: half width a, arc radius R from springing ys, straight down to y0."""
    return grp(n, [cyl("arc_r", [a-R, ys, z], R+grow, d, c, axis="z"), cyl("arc_l", [R-a, ys, z], R+grow, d, c, axis="z", mode="intersect"),
                   box("upper", [0, ys+R, z], [4*R, 2*R, d+.1], c, mode="intersect"),
                   box("jambs", [0, (y0+ys+.01)/2, z], [2*(a+grow), ys+.01-y0, d], c)], at=[x, 0, 0], **k)


def segmental(n, a, rise, ys, y0, grow, z, d, c, **k):
    R = (a*a+rise*rise)/(2*rise); cy = ys+rise-R
    return grp(n, [cyl("arc", [0, cy, z], R+grow, d, c, axis="z"), box("clip", [0, ys+rise, z], [2*(a+grow), 2*(rise+grow), d+.1], c, mode="intersect"),
                   box("jambs", [0, (y0+ys+.02)/2, z], [2*(a+grow), ys+.02-y0, d], c)], **k)


def fireplace_carved():
    y0 = .1; a, rise, ys = .56, .3, .76
    stone = [box("hearth", [0, .05, .44], [2.2, .1, .88], STONE_D, round=.1),
             grp("hearth_joints", [box("j", [0, .05, .44], [.016, .2, 1.0], JOINT)], repeat=lin(nx=4, sx=.45), mode="seam", blend=.012),
             box("hearth_row", [0, .05, .66], [2.4, .2, .016], JOINT, mode="seam", blend=.012)]
    body = [box("surround", [0, .76, .21], [1.66, 1.32, .42], STONE),
            segmental("opening", a, rise, ys, y0, 0, .33, .5, SOOT_L, mode="sub"),
           ]
    mould = grp("arch_mould", [segmental("o", a, rise, ys, y0, .085, .43, .06, STONE_L), segmental("i", a, rise, ys, y0-.05, .0, .43, .2, STONE_L, mode="sub"),
                               grp("groove", [segmental("go", a, rise, ys, y0, .055, .465, .03, STONE_D), segmental("gi", a, rise, ys, y0-.05, .032, .465, .2, STONE_D, mode="sub")], mode="sub")])
    keystone = box("keystone", [0, 1.13, .44], [.12, .17, .08], STONE_L, round=.15)
    jambs = grp("jambs", [box("foot", [.86, .2, .28], [.36, .2, .56], STONE_D, round=.06), box("base", [.86, .33, .27], [.32, .07, .54], STONE_L, round=.3),
                          grp("shaft", [box("pier", [.86, .68, .25], [.29, .66, .5], STONE),
                                        box("panel", [.86, .66, .5], [.17, .5, .05], STONE_D, mode="sub"),
                                        box("flute", [.86, .66, .48], [.05, .42, .04], STONE_L, round=.5)]),
                          box("neck", [.86, 1.03, .27], [.32, .05, .54], STONE_L, round=.3),
                          grp("corbel", [box("block", [.86, 1.19, .26], [.27, .28, .52], STONE),
                                         cyl("bite", [.86, 1.02, .58], .14, .5, STONE_D, axis="x", mode="sub"),
                                         cyl("volute", [.86, 1.25, .49], .085, .27, STONE_L, axis="x"),
                                         cyl("eye_groove", [.86, 1.25, .49], .05, .5, STONE_D, axis="x", mode="seam", blend=.016),
                                         box("rib", [.86, 1.16, .5], [.07, .16, .08], STONE_L, round=.5, blend=.02)])], mirror="x")
    frieze = [box("lintel", [0, 1.47, .24], [2.02, .3, .48], STONE),
              box("panel", [0, 1.47, .49], [1.36, .22, .06], STONE_D, mode="sub"),
              box("end_panel", [.86, 1.47, .49], [.22, .22, .06], STONE_D, mode="sub", mirror="x")]
    Z = .464
    relief = [grp("rosette", [cyl("o", [0, 1.47, Z], .105, .04, STONE_L, axis="z", round=.3), cyl("i", [0, 1.47, Z], .075, .2, STONE_D, axis="z", mode="sub"),
                              grp("petals", [ball("p", [0, 0, 0], [.04, .062, .04], STONE_L)], at=[0, 1.47, Z-.002], repeat=rad(6, .038, "z")), ball("boss", [0, 1.47, Z+.01], .042, STONE_L)]),
              grp("foliage", [horn("vine_a", [.23, 1.445, Z], .105, .035, .03, 20, 165, .045, STONE_L), horn("vine_b", [.425, 1.495, Z], .105, .033, .03, 200, 345, .045, STONE_L),
                              horn("coil", [.57, 1.465, Z], .07, .028, .016, -150, 25, .045, STONE_L), ball("bud", [.56, 1.455, Z], .045, STONE_L),
                              almond("leaf_a", [.19, 1.43, Z], .026, .055, .04, STONE_L, rotate=[0, 0, 55]), almond("leaf_b", [.3, 1.425, Z], .022, .048, .04, STONE_L, rotate=[0, 0, -40]),
                              almond("leaf_c", [.45, 1.515, Z], .022, .048, .04, STONE_L, rotate=[0, 0, -60]), ball("berry", [.37, 1.53, Z], .036, STONE_L),
                              ball("berry2", [.64, 1.53, Z], .032, STONE_L)], mirror="x"),
              grp("end_flower", [ball("p", [0, 0, 0], [.055, .055, .045], STONE_L)], at=[.86, 1.47, Z], repeat=rad(4, .045, "z"), mirror="x"),
              ball("end_boss", [.86, 1.47, Z+.012], .04, STONE_L, mirror="x")]
    mantel = [box("bed_mould", [0, 1.645, .26], [2.1, .05, .52], STONE_L, round=.4), box("cove", [0, 1.695, .27], [2.16, .06, .56], STONE_D),
              box("shelf", [0, 1.765, .31], [2.3, .09, .64], STONE_L, round=.1),
              grp("shelf_joints", [box("j", [0, 1.765, .31], [.012, .2, .8], JOINT)], repeat=lin(nx=2, sx=.76), mode="seam", blend=.012),
              box("chip", [1.15, 1.81, .63], [.09, .09, .09], STONE_D, rotate=[35, 45, 20], mode="sub")]
    soot = [box("back", [0, .62, .06], [1.2, 1.06, .1], SOOT),
            grp("bricks", [box("bed", [0, 0, .11], [1.3, .014, .03], "#1c1916")], at=[0, .6, 0], repeat=lin(ny=7, sy=.13), mode="sub"),
            grp("heads", [box("head", [0, 0, .11], [.014, .13, .03], "#1c1916")], at=[0, .535, 0], repeat=lin(nx=4, ny=4, sx=.29, sy=.26), mode="sub")]
    iron = [grp("dogs", [box("post", [.3, .27, .66], [.055, .36, .055], IRON, round=.2), ball("knob", [.3, .48, .66], .09, IRON_L, blend=.015),
                         box("foot", [.3, .125, .66], [.19, .06, .08], IRON, round=.4, blend=.03), box("curl", [.3, .34, .685], [.05, .05, .06], IRON_L, round=.8, blend=.02),
                         box("bar", [.3, .2, .42], [.045, .045, .5], IRON), box("rear_leg", [.3, .15, .22], [.05, .12, .05], IRON)], mirror="x"),
            box("crossbar", [0, .2, .56], [.6, .035, .035], IRON)]
    log = lambda n, p, q, r: {"name": n, "brush": "cylinder", "from": p, "to": q, "radius": r, "color": OAK_D, "round": .12, "blend": 0}
    logs = [log("log_a", [-.42, .28, .3], [.4, .28, .37], .065), log("log_b", [-.36, .28, .48], [.42, .29, .42], .058), log("log_c", [-.24, .37, .46], [.27, .38, .3], .052),
            log("stub", [.2, .36, .39], [.3, .48, .37], .025)]
    fire = [flame("fire", [-.02, .38, .38], .34), flame("fire_side", [-.2, .32, .39], .22)]
    return ("Mass: surround slab on a jointed hearth slab. Cut: segmental arched firebox with sooted brick back, sunk jamb and frieze panels. Added: stepped arch moulding, keystone, scroll corbels, "
            "rosette and mirrored foliage, moulded mantel, andirons, logs, flame.",
            [L("Stone", stone+[grp("Surround", body), mould, keystone, jambs, grp("Frieze", frieze)]+relief+mantel, .9), L("Brick", soot, .95), L("Metal", iron, .5, .8), L("Wood", logs), L("Flame", fire, .5)])


def shelf_stone_carved():
    Z = .232
    frieze = [box("block", [0, .41, .115], [1.42, .34, .23], STONE),
              box("panel", [0, .41, .235], [1.28, .24, .05], STONE_D, mode="sub")]
    mouldings = [box("foot_bead", [0, .235, .125], [1.46, .04, .25], STONE_L, round=.5),
                 box("bead", [0, .595, .13], [1.46, .035, .26], STONE_L, round=.5), box("cove", [0, .635, .14], [1.5, .05, .28], STONE),
                 box("cove_cut", [0, .612, .3], [1.6, .05, .05], STONE_D, mode="sub", rotate=[45, 0, 0]),
                 box("slab", [0, .7, .17], [1.6, .085, .34], STONE_L, round=.12),
                 box("slab_joint", [.23, .7, .17], [.01, .2, .5], JOINT, mode="seam", blend=.01),
                 box("chip_l", [-.8, .745, .34], [.07, .07, .07], STONE_D, rotate=[35, 45, 20], mode="sub"),
                 box("chip_r", [.62, .745, .34], [.04, .04, .04], STONE_D, rotate=[35, 50, 20], mode="sub")]
    z = .222
    relief = [grp("medallion", [almond_ring("oval", [0, .41, z], .072, .1, .022, .05, STONE_L), ball("cabochon", [0, .41, z-.008], [.1, .14, .075], STONE_L)]),
              grp("scrolls", [horn("s_a", [.2, .395, z], .09, .028, .026, -10, 160, .045, STONE_L), horn("s_b", [.35, .425, z], .09, .026, .026, 170, 345, .045, STONE_L),
                              horn("coil_in", [.19, .39, z], .048, .022, .012, 160, 330, .045, STONE_L), horn("s_c", [.5, .405, z], .085, .025, .02, 0, 170, .045, STONE_L),
                              horn("coil_end", [.53, .4, z], .055, .023, .012, -175, 20, .045, STONE_L), ball("bud_a", [.205, .385, z], .036, STONE_L),
                              ball("bud_b", [.53, .4, z], .038, STONE_L), almond("leaf_a", [.29, .48, z], .02, .042, .04, STONE_L, rotate=[0, 0, -55]),
                              almond("leaf_b", [.435, .34, z], .02, .042, .04, STONE_L, rotate=[0, 0, -65])], mirror="x")]
    corbels = grp("corbels", [box("block", [.57, .12, .1], [.15, .22, .2], STONE),
                              cyl("bite", [.57, .0, .24], .11, .4, STONE_D, axis="x", mode="sub"),
                              cyl("volute", [.57, .155, .185], .062, .15, STONE_L, axis="x"),
                              cyl("eye", [.57, .155, .185], .034, .4, STONE_D, axis="x", mode="seam", blend=.012),
                              cyl("tail", [.57, .042, .05], .042, .15, STONE_L, axis="x", blend=.02),
                              box("rib", [.57, .09, .09], [.045, .12, .07], STONE_L, round=.6, blend=.02),
                              box("cap", [.57, .218, .12], [.19, .03, .25], STONE_L, round=.3),
                              ], mirror="x")
    return ("Mass: frieze block under a slab. Cut: sunk panel, cove chamfer. Added: beads, moulded slab, mirrored scroll relief round an oval medallion, two scroll corbels. Back flat on z = 0.",
            [L("Stone", [grp("Frieze", frieze)]+mouldings+relief+[corbels], .85)])


def lectern_gothic():
    D = "#3c2819"
    W, H = .42, .36
    wood = [box("step", [0, .045, 0], [.64, .09, .56], OAK_D, round=.08), box("base", [0, .125, 0], [.56, .08, .48], OAK, round=.1),
            box("base_bead", [0, .18, 0], [.51, .035, .43], OAK_L, round=.5)]
    body = [box("core", [0, .54, 0], [W, .72, H], OAK)]
    body += [pointed("niche_front", .135, .2, .63, .27, 0, H/2, .07, D, mode="sub"),
             grp("niche_sides", [grp("turn", [pointed("niche", .11, .165, .64, .27, 0, 0, .07, D)], at=[W/2, 0, 0], rotate=[0, 90, 0])], mirror="x", mode="sub"),
             pointed("niche_back", .135, .2, .63, .27, 0, -H/2, .04, D, mode="sub")]
    zf = H/2-.028
    tracery = [box("mullion", [0, .52, zf], [.028, .5, .028], OAK_L), box("bar", [0, .66, zf], [.13, .028, .028], OAK_L, round=.3),
               grp("trefoil", [ball("lobe", [0, .0, 0], [.055, .055, .032], OAK_L)], at=[0, .66, zf], repeat=rad(4, .06, "z")),
               grp("lights", [grp("o", [pointed("a", .062, .09, .5, .27, 0, zf, .026, OAK_L, x=.068), pointed("b", .044, .066, .5, .2, 0, zf, .2, OAK_L, x=.068, mode="sub")])], mirror="x")]
    side = grp("side_tracery", [grp("turn", [box("mullion", [0, .5, 0], [.026, .46, .026], OAK_L), ball("eye", [0, .74, 0], [.055, .055, .03], OAK_L),
                                             grp("lights", [pointed("a", .05, .075, .56, .27, 0, 0, .026, OAK_L, x=.055), pointed("b", .033, .05, .56, .2, 0, 0, .2, OAK_L, x=.055, mode="sub")], mirror="x")],
                                    at=[W/2-.028, 0, 0], rotate=[0, 90, 0])], mirror="x")
    cols = grp("colonnettes", [cyl("shaft", [W/2, .53, H/2], .03, .68, OAK_L), box("foot", [W/2, .23, H/2], [.085, .08, .085], OAK, round=.15),
                               cyl("ring_low", [W/2, .33, H/2], .042, .03, OAK, round=.4), cyl("ring_mid", [W/2, .66, H/2], .042, .03, OAK, round=.4),
                               box("capital", [W/2, .855, H/2], [.085, .07, .085], OAK, round=.15)], mirror="xz")
    wood += [grp("Body", body)]+tracery+[side, cols,
             box("neck", [0, .9, 0], [.52, .04, .46], OAK, round=.3), box("cornice", [0, .945, 0], [.58, .06, .5], OAK_L, round=.15),
             grp("cheeks", [box("fill", [0, 1.14, 0], [.52, .36, .44], OAK),
                            grp("under", [box("half", [0, -.5, 0], [1, 1, 1.4], OAK)], at=[0, 1.14, 0], rotate=[25, 0, 0], mode="intersect"),
                            grp("panel", [box("p", [.262, 1.04, -.03], [.03, .1, .26], D)], mirror="x", mode="sub")])]
    T = 25; desk = lambda n, k: grp(n, k, at=[0, 1.155, 0], rotate=[T, 0, 0])
    wood.append(desk("desk", [box("board", [0, 0, 0], [.68, .05, .6], OAK_L, round=.12),
                              grp("boards", [box("j", [0, .025, 0], [.008, .03, .7], D)], repeat=lin(nx=3, sx=.19), mode="seam", blend=.006),
                              box("ledge", [0, .035, .285], [.68, .06, .045], OAK, round=.3)]))
    leather = [desk("cover", [box("cover", [0, .036, .02], [.54, .024, .39], LEATHER, round=.2), cyl("spine", [0, .03, .02], .022, .4, LEATHER_D, axis="z")])]
    pages = [desk("pages", [grp("leaf", [box("stack", [.128, .061, .02], [.24, .036, .355], PARCH, round=.2), cyl("swell", [.09, .058, .02], .028, .355, PARCH, axis="z", blend=.03),
                                         cyl("gutter", [0, .1, .02], .022, .5, "#b7a478", axis="z", mode="sub", blend=.02),
                                         box("leaves", [.25, .061, .02], [.03, .007, .4], "#b7a478", mode="sub"),
                                         grp("lines", [box("line", [.135, .082, 0], [.16, .012, .012], "#6d5c46")], at=[0, 0, .02], repeat=lin(nz=5, sz=.055), mode="sub")], mirror="x"),
                            box("ribbon", [.012, .072, .12], [.022, .012, .24], VELVET)])]
    return ("Mass: square panelled body on a stepped base, wedge cheeks under a sloped desk. Cut: a pointed niche in each face. Added: tracery in the niches, corner colonnettes, ledge and open book. Mirror: sides and corners.",
            [L("Wood", wood, .7), L("Leather", leather, .6), L("Accent", pages, .9)])


def screen_confessional():
    D, z = "#3c2819", 0
    bays = [(0, .2, .3, 1.56), (.55, .17, .26, 1.5)]        # x, half width, arc radius, springing
    wall = [box("wall", [0, 1.07, z], [1.56, 1.86, .1], OAK)]
    for i, (x, a, R, ys) in enumerate(bays):
        k = {"mirror": "x"} if x else {}
        wall.append(grp(f"opening{i}", [pointed("o", a, R, ys, 1.04, 0, z, .4, D, x=x)], mode="sub", **k))
    wall.append(grp("panel_cuts", [box("p", [0, .5, .06], [.34, .6, .05], D, repeat=lin(nx=3, sx=.55)), box("b", [0, .5, -.06], [.34, .6, .04], D, repeat=lin(nx=3, sx=.55))], mode="sub"))
    frames = []
    for i, (x, a, R, ys) in enumerate(bays):
        k = {"mirror": "x"} if x else {}
        frames.append(grp(f"arch{i}", [grp("o", [pointed("a", a, R, ys, 1.0, .045, z, .14, OAK_L, x=x), pointed("b", a, R, ys, .9, 0, z, .5, OAK_L, x=x, mode="sub")])], **k))
        bars = lambda n, t: grp(n, [box("bar", [0, 0, 0], [.022, 1.12, .034], OAK_L, repeat=lin(nx=10, sx=.1))], at=[x, 1.43, z], rotate=[0, 0, t])
        frames.append(grp(f"lattice{i}", [bars("a", 38), bars("b", -38), pointed("clip", a, R, ys, 1.02, .01, z, .1, OAK_L, x=x, mode="intersect")], **k))
        frames.append(grp(f"tracery{i}", [cyl("o", [x, ys+.02, z], .085, .05, OAK_L, axis="z"), cyl("i", [x, ys+.02, z], .058, .2, OAK_L, axis="z", mode="sub"),
                                          grp("foil", [ball("p", [0, 0, 0], [.045, .045, .036], OAK_L)], at=[x, ys+.02, z], repeat=rad(4, .034, "z"))], **k))
    linen = grp("linenfold", [grp("folds", [cyl("rib", [.042, .5, .034], .014, .4, OAK_L, round=1, blend=.02), cyl("edge", [.096, .5, .033], .012, .46, OAK, round=1, blend=.02)], mirror="x"),
                              cyl("mid", [0, .5, .037], .017, .44, OAK_L, round=1, blend=.02),
                              grp("ends", [box("cap", [0, .73, .034], [.25, .03, .028], OAK_L, round=.4), ball("drop", [0, .7, .038], [.05, .07, .035], OAK_L, blend=.015)], at=[0, 0, 0]),
                              box("foot", [0, .27, .034], [.25, .03, .028], OAK_L, round=.4)], at=[0, 0, 0], repeat=lin(nx=3, sx=.55))
    posts = grp("posts", [grp(f"p{i}", [box("shaft", [0, h/2+.1, 0], [.095, h, .17], OAK, round=.08), box("foot", [0, .19, 0], [.12, .14, .2], OAK_D, round=.1),
                                        box("band", [0, .95, 0], [.12, .045, .2], OAK_L, round=.3), box("collar", [0, h+.1, 0], [.125, .05, .19], OAK_L, round=.3),
                                        box("flute", [0, h*.5+.5, .085], [.025, h*.5-.2, .03], D, mode="sub"),
                                        S("cube", "spire", [0, h+.21, 0], [.085, .17, .085], OAK, cone=.9), ball("finial", [0, h+.3, 0], .055, OAK_L)], at=[x, 0, 0])
                          for i, (x, h) in enumerate([(.275, 2.02), (.815, 1.88)])], mirror="x")
    rails = [box("plinth", [0, .06, -.14], [1.8, .12, .56], OAK_D, round=.08), box("sill", [0, .155, 0], [1.66, .07, .17], OAK, round=.2),
             box("mid_rail", [0, .945, 0], [1.66, .09, .17], OAK_L, round=.25), box("top_rail", [0, 1.94, 0], [1.66, .09, .15], OAK, round=.15),
             grp("crest", [box("leaf", [0, 2.02, 0], [.04, .08, .05], OAK_L, round=.5), ball("bud", [0, 2.07, 0], .042, OAK_L, blend=.015)], at=[.545, 0, 0], repeat=lin(nx=5, sx=.095), mirror="x")]
    def tri(n, grow, d, c):
        a = math.degrees(math.atan2(.34, .28))
        return grp(n, [box("fill", [0, 2.18, 0], [.6, .46, d], c),
                       grp("slopes", [box("half", [.5, 0, 0], [1, 2, 1], c)], at=[.28-grow, 1.97, 0], rotate=[0, 0, 90-a], mode="sub", mirror="x")])
    gable = [tri("gable", 0, .1, OAK),
             grp("rake", [beam("r", [.31, 1.97, 0], [0, 2.35, 0], .055, OAK_L), ball("crocket", [.215, 2.14, 0], .06, OAK_L, blend=.015), ball("crocket2", [.11, 2.27, 0], .055, OAK_L, blend=.015)], mirror="x"),
             cyl("apex", [0, 2.38, 0], .022, .12, OAK_L), ball("apex_ball", [0, 2.45, 0], .065, OAK_L),
             grp("rose", [cyl("o", [0, 2.1, .05], .095, .03, OAK_L, axis="z"), cyl("i", [0, 2.1, .05], .068, .2, D, axis="z", mode="sub"),
                          grp("foil", [ball("p", [0, 0, 0], [.04, .04, .032], OAK_L)], at=[0, 2.1, .052], repeat=rad(6, .04, "z")), ball("eye", [0, 2.1, .058], .03, OAK_L)])]
    wings = grp("wings", [grp("cheek", [box("board", [.815, .66, -.22], [.07, 1.12, .36], OAK),
                                        cyl("sweep", [.815, 1.22, -.42], .29, .3, D, axis="x", mode="sub"),
                                        box("panel", [.85, .56, -.22], [.04, .6, .2], D, mode="sub")]),
                          cyl("scroll", [.815, 1.19, -.115], .065, .085, OAK_L, axis="x"), box("arm", [.815, .83, -.34], [.11, .06, .14], OAK_L, round=.4)], mirror="x")
    seat = [box("kneeler", [0, .19, -.31], [.6, .14, .18], OAK, round=.1), box("pad", [0, .28, -.31], [.54, .05, .16], VELVET, round=.6)]
    ledge = [box("elbow_ledge", [0, .97, -.1], [.46, .04, .12], OAK_L, round=.3), grp("brk", [box("b", [.18, .9, -.08], [.045, .11, .08], OAK)], mirror="x")]
    return ("Mass: one screen slab on a plinth. Cut: three pointed openings, sunk lower panels both faces. Added: arch mouldings, diagonal lattice with quatrefoil roundels, linenfold, pinnacled posts, "
            "crocketed gable with rose, cresting, rear cheeks, kneeler and elbow ledge.",
            [L("Wood", [grp("Screen", wall)]+frames+[linen, posts, wings]+rails+gable+seat[:1]+ledge, .7), L("Cloth", seat[1:], .9)])


DIRS = {"stall_counter": "props/market", "stall_table": "props/market", "fireplace_carved": "architecture/interior", "shelf_stone_carved": "architecture/interior",
        "lectern_gothic": "props/religious", "screen_confessional": "props/religious"}
if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        about, layers = globals()[i]()
        p = ROOT/"fantasy"/DIRS[i]/i/"candidates/c01.json"
        p.write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, p.relative_to(ROOT).as_posix())
