"""Fantasy batch FA03: tables and desks.  python tools/designs/fa_03.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from fantasy_kit import *
from sdfkit import almond

ROOT = pathlib.Path(__file__).parents[2] / "fantasy/props/furniture"
SEAM = OAK_D


def seam(n, at, size, **k): return box(n, at, size, SEAM, mode="seam", blend=k.pop("blend", .009), **k)
def cut(n, at, size, c=OAK, **k): return box(n, at, size, c, mode="sub", **k)
def xcyl(n, at, r, w, c=OAK, **k): return cyl(n, at, r, w, c, axis="x", **k)
def zcyl(n, at, r, w, c=OAK, **k): return cyl(n, at, r, w, c, axis="z", **k)


def top(n, W, D, T, y, ends=.13, ch=.032):
    """Plank top, upper face at y: seams to breadboard ends, chamfered lip, a knocked corner."""
    m = y - T/2; inner = W - 2*ends
    return grp(n, [box("slab", [0, m, 0], [W, T, D], OAK_L, round=.04),
                   seam("breadboard", [0, m, 0], [inner, T*3, D+.3]),
                   seam("planks_mid", [0, m, 0], [inner, T*3, D*.24]),
                   seam("planks_out", [0, m, D*.04], [inner, T*3, D*.66]),
                   cut("lip_long", [0, y, D/2], [W+.3, ch, ch], OAK_L, rotate=[45, 0, 0], mirror="z"),
                   cut("lip_end", [W/2, y, 0], [ch, ch, D+.3], OAK_L, rotate=[0, 0, 45], mirror="x"),
                   cut("knock", [W/2, y, D/2], [.09, .09, .09], OAK_L, rotate=[35, 45, 20]),
                   cut("split", [-W/2, y, D*.09], [.2, .03, .012], OAK_D, rotate=[0, 6, 0])])


def wedged(n, x, y, z=0, h=.075):
    """A through tenon standing out of a face at x (toward +x) with its wedge."""
    return grp(n, [box("tenon", [x+.045, y, z], [.13, h, .045], OAK, round=.06),
                   box("wedge", [x+.07, y+.012, z], [.032, h*2.2, .062], OAK_L, rotate=[0, 0, 5], round=.08)])


def pegs(n, pts, d=.035, **k):
    return grp(n, [zcyl(f"peg{i}", p, d/2, .03, IRON, round=.3) for i, p in enumerate(pts)], **k)


def turned_pull(n, at, c=BRASS):
    return lathe(n, at, [[.016, -.015], [.011, -.002], [.026, .01], [.022, .022], [0, .03]], c, rotate=[90, 0, 0])


def table_trestle():
    W, D = 2.05, .95; X = W/2-.3; L_ = .80
    end = grp("foot_end", [
        grp("sole", [box("block", [0, .06, 0], [.15, .12, L_], OAK, round=.06),
                     xcyl("under", [0, -.670, 0], .709, .4, mode="sub"),
                     xcyl("cove", [0, .135, L_/2-.11], .07, .4, mode="sub", mirror="z"),
                     cut("nose", [0, .12, L_/2], [.3, .05, .05], rotate=[45, 0, 0], mirror="z")]),
        grp("frame", [box("board", [0, .365, 0], [.1, .53, .58], OAK),
                      xcyl("waist", [0, .365, .29+.30-.15], .30, .4, mode="sub", mirror="z"),
                      cut("vee_top", [0, .63, 0], [.4, .25, .25], OAK_D, rotate=[45, 0, 0]),
                      cut("vee_low", [0, .11, 0], [.4, .23, .23], OAK_D, rotate=[45, 0, 0]),
                      seam("lap", [0, .365, .28], [.3, .8, .56], rotate=[47, 0, 0], blend=.007)]),
        grp("cleat", [box("block", [0, .645, 0], [.14, .07, .74], OAK, round=.06),
                      cut("under", [0, .61, .37], [.3, .065, .065], rotate=[45, 0, 0], mirror="z")]),
        xcyl("boss", [.055, .365, 0], .075, .03, OAK_D, round=.15)], at=[X, 0, 0])
    wood = [top("Top", W, D, .085, .755), grp("Ends", [end, wedged("tenon", X+.05, .365)], mirror="x"),
            grp("stretcher", [box("beam", [0, .365, 0], [2*X, .12, .065], OAK, round=.06),
                              cut("arris", [0, .425, .0325], [2*X-.3, .022, .022], rotate=[45, 0, 0], mirror="z")])]
    return "Mass: plank top, two end frames cut from one profile (waisted board, V notches), stretcher with wedged through tenons. Mirrored in x.", [L("Wood", wood, .75)]


def pedestal(scroll):
    """Four-footed carved pedestal up to y .63; feet on the diagonals."""
    def arm():
        foot = [box("foot", [.31, .065, 0], [.42, .09, .15], OAK, round=.08),
                box("pad", [.455, .03, 0], [.13, .06, .17], OAK, round=.12)]
        brace = grp("brace", [box("block", [.19, .26, 0], [.24, .32, .095], OAK),
                              zcyl("sweep", [.37, .43, 0], .245, .4, mode="sub"),
                              zcyl("eye", [.135, .19, .05], .032, .05, OAK_D, mode="sub")])
        k = [grp("sole", foot + [cut("step", [.36, .125, 0], [.03, .04, .3])]), brace,
             box("knee", [.135, .125, 0], [.11, .05, .12], OAK_D, round=.1)]
        if scroll:
            k.append(grp("scroll", [zcyl("roll", [.47, .105, 0], .075, .13, round=.12),
                                    grp("turn", [zcyl("o", [.47, .105, 0], .052, .3), zcyl("i", [.47, .105, 0], .033, .5, mode="sub"),
                                                 cut("mid", [.47, .105, 0], [.2, .2, .09])], mode="sub"),
                                    zcyl("eye", [.47, .105, .062], .016, .02, OAK_L, mirror="z")]))
        else:
            k.append(grp("toe", [box("nose", [.47, .10, 0], [.10, .06, .13], OAK_L, round=.15),
                                 cut("chisel", [.52, .13, 0], [.06, .06, .3], OAK_L, rotate=[0, 0, 45])]))
        return k
    return grp("Pedestal", [
        box("post", [0, .34, 0], [.21, .58, .21], OAK, round=.04),
        cut("flute_x", [0, .40, .105], [.05, .28, .035], OAK_D, mirror="z"),
        cut("flute_z", [.105, .40, 0], [.035, .28, .05], OAK_D, mirror="x"),
        box("base", [0, .12, 0], [.27, .07, .27], OAK_L, round=.08),
        box("capital", [0, .55, 0], [.27, .05, .27], OAK_L, round=.08),
        grp("Arms_x", [grp("arm", arm())], mirror="x"),
        grp("Arms_z", [grp("arm", arm(), rotate=[0, -90, 0])], mirror="z"),
        grp("bearers", [box("bx", [0, .605, 0], [.86, .06, .12], OAK_D, round=.08), box("bz", [0, .605, 0], [.12, .06, .86], OAK_D, round=.08)])],
        rotate=[0, 45, 0])


def disc(n, x, z, r, y0, y1, c, **k): return cyl(n, [x, (y0+y1)/2, z], r, y1-y0, c, **k)


def continent(n, discs, bays):
    """Land of blended discs with bays bitten out, on a lower shelf of shallow water following the same coast."""
    land = [disc(f"land{i}", x, z, r, .66, .84, PARCH, blend=.03) for i, (x, z, r) in enumerate(discs)]
    land += [disc(f"bay{i}", x, z, r, .70, .80, PARCH, mode="sub") for i, (x, z, r) in enumerate(bays)]
    land.append(box("level", [0, .7455, 0], [2, .019, 2], PARCH, mode="intersect"))
    shelf = [disc(f"shelf{i}", x, z, r+.028, .66, .84, "#8f9a8a", blend=.03) for i, (x, z, r) in enumerate(discs)]
    shelf += [disc(f"cove{i}", x, z, r-.022, .70, .80, "#8f9a8a", mode="sub") for i, (x, z, r) in enumerate(bays)]
    shelf.append(box("level", [0, .741, 0], [2, .01, 2], "#8f9a8a", mode="intersect"))
    return grp(n+"_shelf", shelf), grp(n, land)


def table_round_map():
    R = .77
    wood = [grp("Top", [lathe("drum", [0, .68, 0], [[R-.08, -.06], [R-.035, -.045], [R-.03, .025], [R, .04], [R, .065], [R-.02, .075]], OAK),
                        cyl("well", [0, .775, 0], R-.085, .08, OAK_D, mode="sub"),
                        grp("channel", [cyl("o", [0, .67, 0], R+.05, .062, OAK_D), cyl("i", [0, .67, 0], R-.054, .2, OAK_D, mode="sub")], mode="sub")]),
            grp("eggs", [ball("egg", [0, 0, 0], [.048, .058, .048], OAK_L)], at=[0, .67, 0], repeat=rad(56, R-.043, "y")),
            grp("darts", [grp("d", [cyl("dart", [0, 0, 0], .008, .064, OAK)], repeat=rad(56, R-.043, "y"))], at=[0, .67, 0], rotate=[0, 180/56, 0]),
            grp("rim_bead", [cyl("o", [0, .75, 0], R-.035, .018, OAK_L, round=.3), cyl("i", [0, .75, 0], R-.062, .2, OAK_L, mode="sub")]),
            pedestal(False)]
    wshelf, west = continent("west", [(-.30, -.10, .17), (-.22, -.28, .12), (-.40, .06, .12), (-.27, .14, .11), (-.14, -.05, .10), (-.43, -.24, .09), (-.20, .27, .065)],
                             [(-.52, -.08, .085), (-.06, -.19, .085), (-.37, .23, .075), (-.30, -.39, .055)])
    eshelf, east = continent("east", [(.27, -.22, .15), (.40, -.08, .12), (.16, -.34, .10), (.20, -.07, .10), (.33, .07, .09), (.46, -.28, .08), (.12, .12, .055)],
                             [(.11, -.19, .07), (.50, .04, .09), (.33, -.38, .07), (.25, .16, .045)])
    path = [(-.34, -.18), (-.28, -.11), (-.31, -.02), (-.23, .05), (-.25, .17), (-.29, .30)]
    west["children"] += [{"name": f"river{i}", "brush": "cylinder", "from": [p[0], .756, p[1]], "to": [q[0], .756, q[1]], "radius": .009, "round": 1, "color": "#4f6468", "mode": "sub", "blend": 0}
                         for i, (p, q) in enumerate(zip(path, path[1:]))]
    ridge = grp("ridge", [lathe(f"peak{i}", [x, .752+h/2, z], [[h*1.15, -h/2], [h*.55, -h*.05], [0, h/2]], "#8a7150", blend=.018) for i, (x, z, h) in enumerate(
        [(-.45, -.21, .026), (-.415, -.225, .036), (-.375, -.215, .048), (-.335, -.232, .040), (-.29, -.232, .052), (-.25, -.258, .034), (-.215, -.285, .026)])])
    star = [almond("ns", [0, 0, 0], .02, .11, .02, BRASS, rotate=[90, 0, 0]), almond("ew", [0, 0, 0], .018, .085, .018, BRASS, rotate=[90, 90, 0]),
            grp("diag", [almond("a", [0, 0, 0], .016, .068, .016, EARTH, rotate=[90, 0, 0]), almond("b", [0, 0, 0], .016, .068, .016, EARTH, rotate=[90, 90, 0])], rotate=[0, 45, 0]),
            cyl("hub", [0, .008, 0], .022, .012, EARTH, round=.3)]
    rose = grp("compass", [grp("ring", [cyl("o", [0, -.004, 0], .078, .014, EARTH), cyl("i", [0, 0, 0], .064, .1, EARTH, mode="sub")]), *star], at=[.37, .746, .39])
    mp = [cyl("sea", [0, .735, 0], R-.082, .012, "#b9a578"), wshelf, eshelf, west, east, ridge, rose]
    return "Mass: lathed round top with a closed egg-and-dart row in a channel, four-footed pedestal. Map: two continents on shallow shelves, a ridge, a river, a compass star.", [L("Wood", wood, .7), L("Accent", mp, .9)]


def table_x_legs():
    W, D = 1.95, .95; X = W/2-.28; yc = .35
    a = math.degrees(math.atan2(.56, .67))
    leg = lambda n, s, x, c: box(n, [x, .335, 0], [.085, 1.0, .11], c, rotate=[s*a, 0, 0], round=.03)
    cross = grp("cross", [leg("a", 1, 0, OAK), leg("b", -1, .004, OAK_L), box("clip", [0, .335, 0], [1, .67, 2], OAK, mode="intersect"),
                          seam("lap", [0, yc, 0], [.3, 1.0, .11], rotate=[a, 0, 0], blend=.008)], at=[X, 0, 0])
    end = [cross,
           grp("cleat", [box("block", [X, .64, 0], [.12, .075, .80], OAK, round=.06), cut("under", [X, .60, .40], [.3, .07, .07], rotate=[45, 0, 0], mirror="z")]),
           wedged("tenon", X+.04, yc, h=.08)]
    wood = [top("Top", W, D, .085, .755), grp("Ends", end, mirror="x"),
            grp("stretcher", [box("beam", [0, yc, 0], [2*X, .11, .07], OAK, round=.06),
                              cut("arris", [0, yc+.055, .035], [2*X-.3, .022, .022], rotate=[45, 0, 0], mirror="z")])]
    metal = [grp("Pins", [xcyl("pin", [X+.045, yc+.09, 0], .02, .03, IRON, round=.4)], mirror="x"),
             grp("Nails", [ball("nail", [X+.06, .645, .25], [.035, .035, .035], IRON, mirror="z")], mirror="x")]
    return "Mass: plank top on two half-lapped crossed leg pairs cut flat at floor and cleat; stretcher with wedged tenons. Mirrored in x.", [L("Wood", wood, .75), L("Metal", metal, .5, 1)]


def turned_leg():
    return grp("leg", [
        box("head", [0, .60, 0], [.11, .19, .11], OAK, round=.05),
        cyl("bead_top", [0, .50, 0], .058, .022, OAK_L, round=.4),
        lathe("vase", [0, .36, 0], [[.032, -.14], [.040, -.11], [.070, -.06], [.076, -.02], [.062, .03], [.034, .08], [.030, .11], [.045, .135]], OAK),
        cyl("bead_low", [0, .222, 0], .050, .022, OAK_L, round=.4),
        cyl("collar", [0, .20, 0], .040, .03, OAK),
        box("block", [0, .13, 0], [.11, .12, .11], OAK, round=.05),
        lathe("bun", [0, .04, 0], [[.035, -.04], [.052, -.018], [.050, .008], [.028, .032]], OAK)])


def table_turned_legs():
    W, D = 1.65, .88; X, Z = .70, .33; zf = Z+.035
    legs = turned_leg(); legs["at"] = [X, 0, Z]
    apron = grp("apron", [box("frame", [0, .60, 0], [2*X, .17, 2*zf-.01], OAK),
                          seam("outline", [.33, .60, zf], [.56, .12, .06], blend=.012, mirror="x"),
                          seam("field", [.33, .60, zf], [.49, .065, .03], blend=.007, mirror="x"),
                          seam("end_panel", [X, .60, 0], [.05, .10, .46], mirror="x"),
                          seam("back_panel", [0, .60, -zf], [1.1, .10, .05]),
                          box("mould", [0, .508, 0], [2*X-.1, .028, 2*zf+.012], OAK_D, round=.2)])
    wood = [top("Top", W, D, .07, .755, ends=.11), apron, grp("Legs", [legs], mirror="xz"),
            grp("stretcher", [box("end", [X, .13, 0], [.075, .065, 2*Z], OAK, round=.1, mirror="x"),
                              box("middle", [0, .13, 0], [2*X, .065, .075], OAK, round=.1),
                              cut("arris", [0, .163, .0375], [.8, .018, .018], rotate=[45, 0, 0], mirror="z")])]
    metal = [grp("Pulls", [grp("pull", [zcyl("plate", [.33, .60, zf+.001], .034, .012, BRASS, round=.3), turned_pull("knob", [.33, .60, zf+.02])])], mirror="x"),
             grp("Nails", [ball("n", [X, .64, Z+.056], [.03, .03, .02], IRON, mirror="x")])]
    return "Mass: plank top, apron box with two sunk drawer outlines, four turned legs with beads (one, mirrored), low H stretcher.", [L("Wood", wood, .7), L("Metal", metal, .4, 1)]


def table_octagon():
    d = 1.66
    def octa(n, y, size, h, c, **k): return S("polygon", n, [0, y, 0], [size, h, size], c, points=8, rotate=[0, 22.5, 0], **k)
    A = math.cos(math.radians(22.5))          # polygon size is corner to corner
    def tri(n, pts, c, inset=.004):
        """Flat triangular inlay wedge (x, z points), its sides drawn in so a crisp joint shows round it."""
        kids = [box("stock", [0, .7505, 0], [1.4, .007, 1.4], c)]
        for i in range(3):
            p, q, r = pts[i], pts[(i+1) % 3], pts[(i+2) % 3]
            ex, ez = q[0]-p[0], q[1]-p[1]; l = math.hypot(ex, ez); nx, nz = ez/l, -ex/l
            if nx*(r[0]-p[0])+nz*(r[1]-p[1]) > 0: nx, nz = -nx, -nz
            kids.append(box(f"side{i}", [(p[0]+q[0])/2-nx*(1+inset), .7505, (p[1]+q[1])/2-nz*(1+inset)], [2, .1, 4], c, mode="intersect",
                            rotate=[0, math.degrees(math.atan2(-nz, nx)), 0]))
        return grp(n, kids)
    tip, v = .535, .23
    vx, vz = v*math.cos(math.radians(22.5)), v*math.sin(math.radians(22.5))
    star = grp("star", [grp("ray", [tri("light", [(0, 0), (tip, 0), (vx, vz)], OAK_L), tri("dark", [(0, 0), (vx, -vz), (tip, 0)], OAK_D)], repeat=rad(8, 0, "y"))])
    band = grp("band", [octa("o", .7505, 1.29/A, .007, OAK_L), octa("i", .7505, 1.13/A, .1, OAK_L, mode="sub"),
                        grp("mitres", [box("mitre", [0, 0, 0], [.008, .1, .2], OAK_D)], at=[0, .75, 0], rotate=[0, 22.5, 0], repeat=rad(8, .62/A, "y"), mode="sub")])
    tp = grp("Top", [octa("slab", .722, d, .065, OAK_L, round=.03),
                     octa("field", .755, d-.20, .016, OAK, mode="sub"),
                     octa("panel", .7445, d-.19, .007, OAK), band, star])
    apron = grp("apron", [octa("drum", .655, d-.12, .075, OAK),
                          grp("groove", [octa("o", .653, d, .018, OAK_D), octa("i", .653, d-.165, .1, OAK_D, mode="sub")], mode="sub")])
    wood = [tp, apron, octa("mould", .681, d-.045, .022, OAK_L, round=.2), octa("mould_low", .663, d-.085, .016, OAK_D), octa("bed", .625, d-.62, .03, OAK_D), pedestal(True)]
    return "Mass: eight-sided top with raised rim and inlay cut as seams, grooved apron, pedestal on four scroll feet (one arm, mirrored).", [L("Wood", wood, .65)]


def square_legs(X, Z, H):
    return [grp("Legs", [grp("leg", [box("post", [0, H/2, 0], [.085, H, .085], OAK, round=.06),
                                     seam("collar", [0, H-.29, 0], [.2, .07, .2], blend=.008),
                                     cut("waist", [0, .045, .046], [.2, .02, .02], rotate=[45, 0, 0], mirror="z")], at=[X, 0, Z])], mirror="xz"),
            grp("stretchers", [box("end", [X, .17, 0], [.05, .07, 2*Z], OAK, round=.1, mirror="x"),
                               box("back", [0, .17, -Z*.35], [2*X, .07, .05], OAK, round=.1)])]


def desk_body(W, D, drawers):
    """Desk to a top at .77: square legs, stretchers, apron with drawers (list of (x, width))."""
    X, Z = W/2-.09, D/2-.085; zf = Z+.032
    cuts = [seam(f"drawer{i}", [x, .65, zf], [w, .105, .05], blend=.012) for i, (x, w) in enumerate(drawers)]
    wood = [top("Top", W, D, .055, .77, ends=.1, ch=.022), grp("apron", [box("frame", [0, .65, 0], [2*X, .14, 2*zf], OAK)] + cuts),
            *square_legs(X, Z, .715)]
    pulls = [grp(f"pull{i}", [box("plate", [x, .65, zf+.001], [.10, .028, .012], BRASS, round=.5), turned_pull("knob", [x, .65, zf+.016])]) for i, (x, w) in enumerate(drawers)]
    nails = grp("Nails", [ball("n", [X, .65, zf+.043-.032], [.03, .03, .022], IRON, mirror="x")])
    return wood, pulls + [nails], zf


def desk_pigeonholes():
    W, D = 1.45, .76
    wood, metal, _ = desk_body(W, D, [(-.40, .38), (0, .36), (.40, .38)])
    hz, hd = -.22, .26; front = hz+hd/2
    body = grp("Hutch", [box("case", [0, .925, hz], [1.30, .32, hd], OAK),
                         cut("side_hi", [.46, 1.03, hz+.03], [.28, .065, hd], OAK_D, mirror="x"),
                         cut("side_mid", [.46, .94, hz+.03], [.28, .085, hd], OAK_D, mirror="x"),
                         cut("tall", [.235, .965, hz+.03], [.12, .19, hd], OAK_D, mirror="x"),
                         cut("centre", [0, .965, hz+.03], [.29, .19, hd], OAK_D),
                         cut("low", [0, .822, hz+.03], [.59, .06, hd], OAK_D),
                         seam("little_drawer", [.46, .835, front], [.27, .095, .05], mirror="x"),
                         box("rest", [.46, .985, hz], [.28, .018, hd-.02], OAK_L, mirror="x"),
                         box("upright", [.46, 1.03, hz-.005], [.018, .07, hd-.03], OAK_L, mirror="x")])
    cheek = grp("Cheeks", [grp("cheek", [box("board", [.667, .945, -.19], [.04, .36, .34], OAK, round=.05),
                                         xcyl("sweep", [.667, 1.115, .055], .21, .2, mode="sub"),
                                         xcyl("nose", [.667, .80, -.02], .035, .04, round=.2)])], mirror="x")
    wood += [body, cheek, box("cap", [0, 1.105, -.235], [1.42, .04, .28], OAK_L, round=.15),
             box("cap_bed", [0, 1.078, -.235], [1.37, .02, .25], OAK_D)]
    metal += [grp("Small_pulls", [turned_pull("knob", [.46, .835, front+.012])], mirror="x")]
    metal.append(grp("Key", [cyl("shank", [0, 0, 0], .012, .17, BRASS, axis="x"),
                             grp("bow", [cyl("o", [-.10, 0, 0], .034, .022, BRASS), cyl("i", [-.10, 0, 0], .018, .1, BRASS, mode="sub")]),
                             box("bit", [.065, 0, .022], [.03, .022, .035], BRASS)], at=[.36, .78, .09], rotate=[0, -20, 0]))
    return "Mass: desk on square legs with three sunk drawers; hutch is one block with compartments cut in, swept side cheeks, cap board. Mirrored.", [L("Wood", wood, .7), L("Metal", metal, .4, 1)]


def desk_slant():
    W, D = .92, .68; y0 = .76; ya, yb, zb = .89, 1.11, -D/2+.15
    zm, ym = (D/2+zb)/2, (ya+yb)/2; run, rise = D/2-zb, yb-ya; ang = math.degrees(math.atan2(rise, run)); ln = math.hypot(run, rise)
    n = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))   # (z, y) of the slope normal
    off = lambda d: [0, ym+n[1]*d, zm+n[0]*d]
    case = grp("Box", [box("case", [0, (y0+yb)/2, 0], [W, yb-y0, D], OAK),
                       cut("slope", off(.25), [W+.2, .5, ln+.5], OAK_D, rotate=[ang, 0, 0]) ,
                       box("ledge", [0, yb-.1, -D/2+.075], [W, .2, .15], OAK),
                       seam("front_board", [0, .825, D/2], [W-.14, .07, .06]),
                       seam("side_board", [W/2, .83, -.02], [.06, .08, D-.2], mirror="x")])
    lid = grp("lid", [box("leaf", off(.014), [W-.05, .028, ln-.015], OAK_L, round=.08),
                      seam("field", off(.03), [W-.20, .05, ln-.14], rotate=[ang, 0, 0], blend=.012)])
    lid["children"][0]["rotate"] = [ang, 0, 0]
    lip = box("stop", [0, ya+.002, D/2], [W+.012, .032, .035], OAK_D, round=.2)
    base = box("mould", [0, y0, 0], [W+.04, .035, D+.04], OAK_D, round=.2)
    side = grp("side", [
        grp("foot", [box("block", [0, .055, 0], [.12, .11, .66], OAK, round=.08),
                     xcyl("under", [0, -.670, 0], .709, .4, mode="sub"),
                     xcyl("cove", [0, .125, .235], .065, .4, mode="sub", mirror="z")]),
        grp("board", [box("slab", [0, .42, 0], [.075, .66, .50], OAK),
                      xcyl("waist", [0, .42, .25+.51-.11], .51, .4, mode="sub", mirror="z"),
                      grp("lancet", [grp("point", [xcyl("a", [0, .50, -.07], .13, .4, OAK_D), xcyl("b", [0, .50, .07], .13, .4, OAK_D, mode="intersect")]),
                                     cut("cap", [0, .41, 0], [.4, .18, .12], OAK_D)], mode="sub")]),
        xcyl("rosette", [.042, .27, 0], .065, .025, OAK_L, round=.2),
        xcyl("boss", [.058, .27, 0], .028, .03, OAK_D, round=.4)], at=[.36, 0, 0])
    ends = grp("Sides", [side, wedged("tenon_low", .395, .17, h=.065)], mirror="x")
    wood = [case, lid, lip, base, ends,
            box("rail_low", [0, .17, 0], [.72, .085, .055], OAK, round=.08),
            box("rail_high", [0, .57, -.05], [.72, .11, .045], OAK, round=.08)]
    metal = [grp("Hinges", [grp("hinge", [xcyl("knuckle", [.28, yb+.012, zb], .024, .11, IRON, round=.3),
                                          xcyl("pin", [.28, yb+.012, zb], .015, .14, IRON_L),
                                          box("strap", off_h(ang, ym, zm, -ln/2+.07, .032), [.045, .014, .13], IRON, rotate=[ang, 0, 0], round=.3)])], mirror="x"),
             turned_pull("lock", [0, .825, D/2+.012], IRON)]
    return "Mass: writing box cut by a tilted plane, framed lid, on two waisted side boards with a lancet hole and shaped feet; wedged rails. Mirrored.", [L("Wood", wood, .7), L("Metal", metal, .45, 1)]


def off_h(ang, ym, zm, along, d):
    """Point on the slant lid: `along` down the slope from its middle, d above it."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [.28, ym-s*along+c*d, zm+c*along+s*d]


def desk_scribe():
    W, D = 1.45, .80
    wood, metal, _ = desk_body(W, D, [(-.29, .52), (.29, .52)])
    hz, hd = -.27, .23
    shelf = grp("Shelf", [box("case", [0, .875, hz], [1.28, .22, hd], OAK),
                          cut("bay_side", [.45, .86, hz+.02], [.30, .16, hd], OAK_D, mirror="x"),
                          cut("bay_mid", [0, .86, hz+.02], [.52, .16, hd], OAK_D)])
    cheek = grp("Cheeks", [grp("cheek", [box("board", [.655, .90, -.24], [.045, .27, .29], OAK, round=.05),
                                         xcyl("sweep", [.655, 1.05, -.035], .15, .2, mode="sub")])], mirror="x")
    wood += [shelf, cheek, box("cap", [0, .995, -.285], [1.36, .032, .24], OAK_L, round=.15),
             box("rail", [0, 1.02, -.39], [1.26, .045, .03], OAK, round=.2),
             grp("pen_tray", [box("tray", [.52, .785, .10], [.17, .035, .26], OAK_D, round=.15), cut("well", [.52, .805, .10], [.12, .03, .21], OAK_D)])]
    # open book: leather boards, two swelling leaves, a gutter and raised lines of writing
    pages = grp("Pages", [grp("leaves", [box("block", [.135, .802, 0], [.245, .032, .30], WAX, round=.2),
                                         cut("gutter", [0, .822, 0], [.04, .04, .4], PARCH, rotate=[0, 0, 45]),
                                         grp("lines", [box("line", [0, 0, 0], [.17, .008, .011], PARCH)], at=[.14, .819, -.01], repeat=lin(nz=6, sz=.038), mode="sub")], mirror="x")],
                at=[.02, 0, .10], rotate=[0, 6, 0])
    book = grp("Book", [box("boards", [0, .778, 0], [.56, .02, .34], LEATHER, round=.15)], at=[.02, 0, .10], rotate=[0, 6, 0])
    def pot(n, at, s, c): return lathe(n, at, [[.035*s, -.05*s], [.055*s, -.025*s], [.052*s, .015*s], [.026*s, .034*s], [.034*s, .05*s]], c)
    quill = lambda n, at, tilt, turn: grp(n, [cyl("shaft", [0, .12, 0], .011, .24, BONE, round=.6),
                                             S("sphere", "vane", [-.012, .22, 0], [.075, .22, .024], PARCH),
                                             cut("notch", [-.055, .20, 0], [.05, .012, .06], PARCH, rotate=[0, 0, 35])], at=at, rotate=[0, turn, tilt])
    ink = [pot("inkwell", [-.50, 1.06, -.28], 1.25, IRON_L), pot("jar_a", [.28, 1.05, -.28], .8, PEWTER), pot("jar_b", [.42, 1.045, -.29], .7, CLAY)]
    wood += [grp("casks", [lathe("cask", [.44, .826, -.24], [[.040, -.046], [.052, -.015], [.052, .015], [.040, .046]], OAK_L),
                           cyl("hoop", [.44, .826, -.24], .055, .016, OAK_D)])]
    scroll = [xcyl("roll", [-.45, .812, -.23], .032, .22, PARCH, round=.2), xcyl("roll2", [-.46, .812, -.29], .032, .19, WAX, round=.2)]
    paper = [pages, *scroll, quill("quill", [-.50, 1.08, -.28], 22, 0), quill("quill_b", [.29, 1.07, -.28], -12, 30)]
    metal += [pot("inkpot", [-.42, .806, .06], .72, IRON),
              grp("Knife", [box("blade", [0, 0, 0], [.03, .012, .16], PEWTER, round=.3), box("grip", [0, .004, .12], [.035, .025, .1], IRON, round=.6)], at=[.52, .796, .10], rotate=[0, 8, 0]), *ink]
    return "Mass: desk on square legs with two sunk drawers, low back shelf with three bays cut in; open book, ink pots, quills, scrolls.", [L("Wood", wood, .7), L("Leather", [book], .7), L("Accent", paper, .9), L("Metal", metal, .4, 1)]


TYPES = [table_trestle, table_round_map, table_x_legs, table_turned_legs, table_octagon, desk_pigeonholes, desk_slant, desk_scribe]
if __name__ == "__main__":
    for f in TYPES:
        if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]: continue
        d = ROOT / f.__name__ / "candidates"; d.mkdir(exist_ok=True)
        about, layers = f()
        json.dump({"about": about, "layers": layers}, open(d / ("c02.json" if f in (table_round_map, table_octagon) else "c01.json"), "w"), indent=1)
