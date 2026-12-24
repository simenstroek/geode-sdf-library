"""HE10 heroes: Native American wooden mask, Benin plaque, Dogon-style granary door, ancestor figure, First Nations roofed figure post, beaver bowl.
Usage: python tools/designs/he10.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import Field, view, round_y, drape, spl
from he02 import smooth, on, rod, lens, scaled
from he04 import paint, stroke, ovoid, eye, brow, lips, BLACK, RED, GREEN
from he06 import aim, recolor
from he08 import tags, rh, wedge_nose, ear, head, foot, clean
TMP = ROOT / "_scratch/he10"
FR = view([0, 0, 0])
def zf(F): return lambda x, y: float(F.hit(*FR(x, y))[0][2])


# ---------------------------------------------------------------- calm wooden face mask
def mask_wood():
    W, D, D2, P = "#a5673a", "#2a150c", "#4c2615", "#7c3a26"
    mass = [ball("forehead", [0, .192, -.004], [.214, .218, .168], W), ball("jaw", [0, .124, .002], [.182, .248, .156], W, blend=.045), ball("chin", [0, .030, .044], [.070, .056, .054], W, blend=.03),
            ball("cheekbone", [.056, .132, .060], [.066, .062, .046], W, blend=.022, mirror="x"),
            ball("mouth_mass", [0, .078, .062], [.090, .064, .050], W, blend=.022),
            ball("socket", [.048, .178, .104], [.086, .064, .062], W, mode="sub", blend=.005, mirror="x"),
            ball("cheek_hollow", [.074, .084, .074], [.050, .080, .034], W, mode="sub", blend=.018, mirror="x")]
    F = Field(mass); z = zf(F)
    nose, zt = wedge_nose(z, .206, .112, 1.02, .003, .029, W, .005)
    parts = [nose, ball("tip", [0, .1150, zt-.011], [.028, .025, .027], W, blend=.007), ball("wing", [.0180, .1125, zt-.018], [.026, .023, .032], W, blend=.004, mirror="x"),
             ball("nostril", [.0120, .1010, zt-.011], [.012, .010, .020], D, mode="sub", mirror="x")]
    arch = [(.013, .184), (.022, .204), (.044, .2155), (.068, .211), (.089, .191), (.097, .170)]
    parts += [drape(F, "brow_ridge", FR, arch, [.007, .010, .011, .011, .009, .006], P, rise=.0050)]
    ex, ey = .049, .172; ze = z(ex, ey); eye_at = dict(at=[ex, ey, ze-.002], rotate=[-2, 19, 3], mirror="x")
    parts += [grp("lids", [lens("lid", [0, 0, 0], .0390, .0225, .0200, W)], **eye_at)]
    zm = z(0, .070)
    parts += [lens("upper_lip", [0, .0825, zm-.003], .0430, .0165, .0215, P), lens("lower_lip", [0, .0560, zm-.004], .0370, .0165, .0225, P),
              ball("under_lip", [0, .0375, zm+.018], [.050, .012, .026], W, mode="sub", blend=.006)]
    q = .0105; g = dict(sink=.0026, blend=.0008)
    lines = [ball("philtrum", [0, .0995, zm+.014], [.015, .022, .018], W, mode="sub", blend=.005), drape(F, "smile_line", FR, [(.031, .120), (.046, .104), (.057, .082), (.060, .062)], .0105, "#7a4526", sink=.0034, blend=.0012),
             drape(F, "forehead_v", FR, [(0, .226), (.014, .246), (.034, .268), (.050, .282)], q, D2, **g),
             drape(F, "forehead_arc", FR, [(0, .226), (.026, .2385), (.054, .2405), (.080, .227), (.098, .200)], q, D2, **g)]
    holes = [ball("hollow", [0, .160, -.030], [.172, .262, .150], D, mode="sub"),
             grp("eye_hole", [lens("slit", [0, -.0005, 0], .0310, .0100, .10, D)], mode="sub", **eye_at),
             lens("mouth", [0, .0695, zm-.01], .0350, .0095, .10, D, mode="sub"),
             box("back", [0, .15, .468], [1, 1, 1], W, mode="intersect"), cyl("tie_hole", [.097, .165, -.012], .0045, .2, D, axis="x", mode="sub", mirror="x")]
    whole = [*mass, *lines, *parts, *holes]
    about = ("Carved from one block. Mass: broad forehead dome blended into a narrower jaw, chin, cheekbones and mouth mound. Cut: deep eye sockets with a crisp brow edge, almond eye holes and mouth right through to the hollow back, cheek hollows, "
             "nostrils, smile lines, and a V line and an arc over the forehead. Added: wedge nose with wings, lids, two full lips, painted brows. Mirror x.")
    return about, tags("mask", ["wooden mask", "face mask", "carved mask", "native american mask", "human face"], "wall", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}}, depicts="face"), [L("Wood", whole, .4)]


# ---------------------------------------------------------------- Benin plaque
def plaque_benin():
    B, BL, BD, BB = "#9c783e", "#bb9450", "#46331a", "#7a5c30"
    w, h, t = .335, .45, .018
    def plate(n, g, d, zc, c, **k): return grp(n, [box("sheet", [0, h/2, zc], [w-2*g, h-2*g, d], c), cyl("notch", [w/2, 0, zc], .046+g, d+1, c, axis="z", mode="sub", mirror="x"), cyl("notch_top", [w/2, h, zc], .046+g, d+1, c, axis="z", mode="sub", mirror="x")], **k)
    leaf = lambda n, x, y, s: ball(n, [x, h/2+y, t], [*s, .011], BD, mode="sub", repeat=lin(5, 5, 1, .064, .075, 0))
    base = [plate("plate", 0, t, t/2, BB), grp("rim", [plate("rim_out", 0, .010, t+.001, B), plate("rim_in", .0105, 1, t, B, mode="sub")]),
            leaf("leaf_up", 0, .0155, (.0125, .026)), leaf("leaf_down", 0, -.0155, (.0125, .026)), leaf("leaf_right", .0155, 0, (.026, .0125)), leaf("leaf_left", -.0155, 0, (.026, .0125)),
            ball("rosette_eye", [0, h/2, t-.001], [.0095, .0095, .009], B, repeat=lin(5, 5, 1, .064, .075, 0)),
            cyl("nail_hole", [.105, h-.027, 0], .006, .2, BD, axis="z", mode="sub", mirror="x"), cyl("nail_hole_low", [.105, .027, 0], .006, .2, BD, axis="z", mode="sub", mirror="x")]
    zc = .036
    trunk = [ball("chest", [0, .278, zc], [.110, .088, .078], B), ball("belly", [0, .226, zc+.006], [.086, .096, .076], B, blend=.018), ball("hips", [0, .190, zc], [.104, .070, .080], B, blend=.018),
             spl("shoulders", [(0, .307, zc, .018), (.034, .304, zc, .0185), (.058, .294, zc, .0195)], B, .012, mirror="x"), ball("pectoral", [.026, .288, zc+.026], [.054, .036, .028], B, blend=.008, mirror="x")]
    F = Field(trunk)
    sash = [drape(F, "bead_strap", FR, [(.046, .306), (.026, .277), (0, .248), ], .0062, BL, rise=.0060), drape(F, "bead_strap_low", FR, [(0, .248), (.022, .228), (.040, .212)], .0062, BL, rise=.0060),
            ball("strap_boss", [0, .249, zc+.046], [.021, .021, .014], BL)]
    xh, yh, zs = .1120, .250, .052
    arm = [spl("arm", [(.058, .294, zc, .0195), (.078, .262, zc, .0175), (.086, .232, zc+.004, .0155), (.098, .240, zc+.012, .0140), (xh-.004, yh, zs-.002, .0110)], B, .004, mirror="x"),
           rod("bracelet", (.0925, .2355, zc+.0085), (.1000, .2415, zc+.0125), .0170, BL, round=.4, mirror="x"), rod("armlet", (.0705, .276, zc), (.0755, .266, zc), .0212, BL, round=.4, mirror="x")]
    hand = [grp("hand", [box("fist", [xh, yh, zs], [.030, .036, .028], B, round=.7), box("finger_cut", [xh, yh, zs+.018], [.05, .0032, .014], BD, mode="sub", repeat=lin(1, 3, 1, 0, .0092, 0)), rod("thumb", (xh-.013, yh+.008, zs+.010), (xh+.008, yh+.014, zs+.014), .0062, B)], mirror="x")]
    legs = [spl("leg", [(.027, .135, zc, .0215), (.029, .095, zc+.002, .0205), (.030, .068, zc-.002, .0145)], B, mirror="x"), rod("anklet", (.030, .073, zc-.002), (.030, .064, zc-.002), .0182, BL, round=.4, mirror="x"),
            grp("feet", scaled([foot(.060, .092, .058, 14, B, BD)], .5))]
    skirt = grp("skirt", [ball("cloth", [0, .128, zc], [.148, .215, .104], B), box("extent", [0, .1555, 0], [1, .101, 1], B, mode="intersect", blend=.003),
                          box("hem_band", [0, .118, 0], [1, .007, 1], BD, mode="seam", blend=.0030), box("mid_band", [0, .186, 0], [1, .007, 1], BD, mode="seam", blend=.0030),
                          grp("lozenges", [rh("loz", .0115, .0180, .2, BD)], at=[0, .152, zc+.055], repeat=lin(5, 1, 1, .0245, 0, 0), mode="seam", blend=.0030)])
    belt = [S("cylinder", "belt", [0, .206, zc+.002], [.108, .015, .090], BL, round=.5), grp("knot", [ball("bow", [-.058, .206, zc+.020], [.030, .026, .024], BL), spl("sash_end", [(-.060, .200, zc+.022, .008), (-.070, .168, zc+.022, .0095), (-.074, .132, zc+.016, .011)], BL, .004)])]
    collar = [S("cylinder", f"collar{i}", [0, .311+.0115*i, zc+.002+.001*i], [.082-.005*i, .0125, .080-.004*i], BL, round=.55) for i in range(3)]
    hd, z = head(B, BD, 1.04, "open", 1.15); recolor(grp("x", hd), {"#9c6740": BL})
    band = [S("cylinder", "cap_band", [0, .168, -.008], [.186, .046, .204], BL, round=.25), ball("cap", [0, .186, -.010], [.168, .118, .186], B),
            grp("cap_beads", [ball("bead", [0, 0, 0], [.020, .024, .018], B)], at=[0, .169, -.004], repeat=rad(20, .096)),
            box("cap_line", [.026, .24, 0], [.007, .10, .5], BD, mode="seam", blend=.005, mirror="x"), ball("cap_top", [0, .245, -.008], [.034, .030, .034], BL)]
    side = [grp("feather", [lens("vane", [0, 0, 0], .046, .0165, .022, BL), lens("quill", [0, 0, .010], .038, .0040, .02, BD, mode="sub")], at=[.097, .212, .004], rotate=[0, 0, 74], mirror="x"),
            spl("tassel", [(.091, .160, .030, .0115), (.099, .115, .034, .0115), (.096, .065, .034, .0125), (.092, .028, .030, .0135)], BL, mirror="x"),
            box("tassel_beads", [.096, .09, .03], [.05, .007, .08], BD, mode="seam", blend=.004, mirror="x", repeat=None)]
    top = grp("head", scaled([*hd, *band, grp("tassels", [side[1], *[box(f"bead_line{i}", [.096, .045+.030*i, .03], [.05, .005, .08], BD, mode="seam", blend=.0045, mirror="x") for i in range(4)]]), side[0]], .455), at=[0, .322, zc+.004])
    fig = grp("figure", [*legs, *trunk, *sash, skirt, *belt, *arm, *collar, top, box("front_half", [0, .25, .507], [2, 2, 1], B, mode="intersect")])
    spear = [cyl("shaft", [-xh, .210, zs], .0068, .33, BL), grp("blade", [lens("leaf", [0, 0, 0], .050, .0190, .0130, BL), box("midrib", [0, 0, .010], [.080, .0032, .02], BD, mode="seam", blend=.0025)], at=[-xh, .377, zs], rotate=[0, 0, 90]),
             cyl("socket", [-xh, .330, zs], .0100, .016, B, round=.4), lathe("spear_butt", [-xh, .050, zs], [[.0, -.020], [.0070, -.012], [.0115, .002], [.0085, .014], [0, .016]], BL)]
    staff = [cyl("staff_shaft", [xh, .205, zs], .0068, .32, BL), grp("loop", [cyl("ring", [0, 0, 0], .0245, .015, BL, axis="z", round=.3), cyl("eye", [0, .002, 0], .0125, .1, BD, axis="z", mode="sub")], at=[xh, .384, zs]),
             cyl("staff_collar", [xh, .354, zs], .0125, .009, B, round=.5), cyl("staff_collar2", [xh, .334, zs], .0100, .009, B, round=.5),
             grp("bells", [lathe("bell", [0, 0, 0], [[.0095, -.014], [.0085, -.004], [.0055, .006], [.003, .012]], BL)], at=[xh, .312, zs], repeat=lin(2, 1, 1, .026, 0, 0)), rod("cross_arm", (xh-.017, .324, zs), (xh+.017, .324, zs), .0050, BL),
             lathe("staff_butt", [xh, .050, zs], [[.0, -.020], [.0070, -.012], [.0115, .002], [.0085, .014], [0, .016]], BL)]
    tie = [box("strut", [xh, .062, .032], [.013, .013, .040], B, mirror="x"), box("strut_top", [xh, .340, .032], [.013, .013, .040], B, mirror="x")]
    whole = [grp("back_plate", base), *tie, *spear, *staff, *hand, fig]
    about = ("Cast bronze. Mass: a thin plate with its four corners bitten out by quarter circles and a raised rim. Cut: a field of four-leaf rosettes (four sunk leaves, each one repeated shape), nail holes. Added in high relief, cut flat at the plate: a palace attendant with a large head, "
             "beaded cap with side feathers and strings, stacked coral collar, crossed bead straps, patterned wrapper with a knotted sash, bracelets and anklets, holding a leaf-bladed spear and a ringed bell staff that stand free on struts. Figure mirrors in x, not the knot and the two staffs.")
    return about, tags("plaque", ["bronze plaque", "benin bronze", "wall relief", "palace plaque", "warrior relief"], "wall", {"Metal": {"material": "bronze", "finish": ["polished"], "hollow": True}}, depicts="warrior", setting=["palace"]), [L("Metal", whole, .38, .75)]


# ---------------------------------------------------------------- granary door
def door_granary():
    FC, FD, C, CD, CL, LK = "#6b4228", "#2c180d", "#8a5633", "#3a2011", "#a87044", "#5a3520"
    hw, H = .46, 1.16
    px, pz = .312, .088
    jamb = grp("jamb", [box("post", [hw-.05, H/2-.02, 0], [.10, H-.04, .24], FC, round=.12), box("line", [hw-.05, H/2, .12], [.030, .74, .012], FD, mode="sub", round=.1)], mirror="x")
    lintel = grp("lintel", [box("beam", [0, 1.095, 0], [2*hw+.08, .13, .27], FC, round=.14), box("pole_block", [px, 1.10, pz+.012], [.170, .165, .17], FC, round=.2),
                            grp("tooth", [box("v", [0, 0, 0], [.044, .044, .03], FD, rotate=[0, 0, 45])], at=[-.075, 1.095, .137], repeat=lin(8, 1, 1, .078, 0, 0), mode="sub"),
                            grp("tooth_back", [box("v", [0, 0, 0], [.044, .044, .03], FD, rotate=[0, 0, 45])], at=[0, 1.095, -.137], repeat=lin(9, 1, 1, .078, 0, 0), mode="sub"),
                            cyl("pole_hole", [px, 1.1, pz], .046, .5, FD, mode="sub")])
    sill = box("sill", [0, .045, .01], [2*hw+.04, .09, .28], FC, round=.14)
    keeper = grp("keeper", [box("block", [-.408, .665, .135], [.070, .115, .085], FC, round=.15), box("slot", [-.40, .665, .150], [.3, .046, .046], FD, mode="sub")])
    # leaf: a slab of two planks, sunk panels, reliefs left standing
    x0, x1, zt = -.350, .300, .092; tx = .062
    slab = [box("slab", [(x0+x1)/2, .568, .062], [x1-x0, .938, .06], C, round=.06), box("plank_joint", [-.028, .568, .062], [2, 2, 2], CD, mode="seam", blend=0) if False else grp("joint", [box("half", [-1.026, .568, 0], [2, 3, 2], CD)], mode="seam", blend=.006)]
    cx = (x0+x1)/2
    pan = lambda n, x, y, a, b: box(n, [x, y, zt], [a, b, .050], CD if False else "#6d4227", mode="sub", round=.06)
    panels = [pan("panel_top", tx, .800, .440, .330), pan("panel_left", cx-.198, .325, .164, .330), pan("panel_mid", cx, .325, .164, .330), pan("panel_right", cx+.198, .325, .164, .330)]
    r = lambda n, a, b, rr, **k: rod(n, (*a, .078), (*b, .078), rr, CL, round=.5, **k)
    fig = grp("ancestor", [grp("mirrored", [r("leg", (.016, -.050), (.027, -.095), .0135), r("shin", (.027, -.095), (.016, -.140), .0125), box("foot", [.020, -.147, .082], [.030, .016, .034], CL, round=.2),
                                            r("upper_arm", (.012, .040), (.038, .052), .0115), r("fore_arm", (.038, .052), (.034, .132), .0115), box("palm", [.034, .143, .080], [.024, .026, .026], CL, round=.3)], mirror="x"),
                           box("torso", [0, 0, .079], [.042, .110, .040], CL, round=.35), box("cloth", [0, -.048, .084], [.056, .034, .042], LK, round=.2),
                           ball("head", [0, .088, .086], [.044, .070, .050], CL), box("brow", [0, .094, .112], [.034, .010, .012], CL, round=.3), box("nose", [0, .078, .112], [.010, .034, .016], CL, round=.3)],
              at=[tx, .800, 0], repeat=lin(4, 1, 1, .108, 0, 0))
    cross = grp("cross", [grp("bars", [box("bar_a", [0, 0, .078], [.030, .42, .034], CL, rotate=[0, 0, 26]), box("bar_b", [0, 0, .078], [.030, .42, .034], CL, rotate=[0, 0, -26]), box("clip", [0, 0, .078], [.168, .334, .2], CL, mode="intersect")]),
                          rh("centre", .042, .056, .046, CL, at=[0, 0, .078]), rh("eye", .018, .026, .02, CD, at=[0, 0, .104], mode="sub"),
                          rh("side_loz", .020, .034, .036, CL, at=[.056, 0, .078], mirror="x"), rh("top_loz", .026, .028, .036, CL, at=[0, .118, .078]), rh("low_loz", .026, .028, .036, CL, at=[0, -.118, .078])],
                at=[cx, .325, 0], repeat=lin(2, 1, 1, .396, 0, 0))
    lz = lambda n, p, b=0, **k: spl(n, [(x, y, .078, q) for x, y, q in p], CL, b, **k)
    lizard = grp("lizard", [lz("body", [(0, .100, .016), (0, .060, .022), (0, .010, .031), (0, -.045, .021), (0, -.095, .013), (.012, -.145, .010)]), ball("head", [0, .118, .082], [.048, .066, .038], CL, blend=.008),
                            lz("fore_leg", [(.014, .050, .012), (.050, .040, .0115), (.056, .082, .0115)], .004, mirror="x"), lz("hind_leg", [(.014, -.030, .012), (.052, -.022, .0115), (.056, -.066, .0115)], .004, mirror="x"),
                            ball("eye", [.012, .124, .100], [.010, .010, .010], CD, mode="sub", mirror="x"), box("spine", [0, .02, .110], [.006, .15, .02], CD, mode="sub", round=.2)], at=[cx, .325, 0])
    pole = [cyl("pivot_pole", [px, .655, pz], .040, 1.21, C, round=.35), cyl("pole_ring", [px, 1.205, pz], .046, .030, CL, round=.4), grp("pole_cut", [cyl("lines", [px, 1.18, pz], .1, .008, CD)], mode="seam", blend=.005)]
    zig = grp("rail_cuts", [box("v", [0, 0, 0], [.028, .028, .02], CD, rotate=[0, 0, 45])], at=[cx+.075, .553, zt], repeat=lin(9, 1, 1, .046, 0, 0), mode="sub")
    battens = box("back_batten", [cx, .568, .026], [.600, .075, .036], C, round=.12, repeat=lin(1, 2, 1, 0, .60, 0))
    # carved lock on the leaf: a couple of ancestors above a sliding bolt
    lx, ly = -.262, .665
    lock = grp("lock", [box("case", [lx, ly, .125], [.118, .200, .080], LK, round=.12), box("line_up", [lx, ly+.060, .125], [2, .008, 2], CD, mode="seam", blend=.005), box("line_low", [lx, ly-.060, .125], [2, .008, 2], CD, mode="seam", blend=.005),
                        grp("couple_at", [grp("couple", [spl("bust", [(.029, .085, .125, .026), (.029, .135, .125, .0145)], LK, .004), ball("head", [.029, .168, .132], [.046, .070, .056], LK, blend=.004), box("nose", [.029, .164, .160], [.009, .030, .012], LK, round=.3), box("brow", [.029, .180, .157], [.034, .009, .012], LK, round=.3)], mirror="x")], at=[lx, ly, 0]),
                        grp("legs_at", [grp("legs", [box("leg", [.032, -.130, .118], [.036, .080, .062], LK, round=.15), box("foot", [.032, -.166, .128], [.042, .022, .078], LK, round=.25)], mirror="x")], at=[lx, ly, 0]),
                        box("bolt_way", [lx, ly, .150], [.4, .046, .046], FD, mode="sub")])
    bolt = grp("bolt", [box("bar", [-.300, ly, .150], [.310, .040, .040], CL, round=.12), box("grips", [-.168, ly, .172], [.010, .1, .014], CD, mode="sub", repeat=lin(3, 1, 1, .022, 0, 0)), ball("knob", [-.142, ly, .150], [.034, .056, .056], CL)])
    leaf = [*slab, *panels, fig, cross, lizard, zig, *pole, battens, lock]
    staple = grp("staple", [rod("bow", (-.055, 0, .096), (.003, 0, .096), .0085, "#4c4a48"), rod("end", (-.055, 0, .06), (-.055, 0, .096), .0085, "#4c4a48"), rod("end2", (.003, 0, .06), (.003, 0, .096), .0085, "#4c4a48")], at=[0, .565, 0], repeat=lin(1, 2, 1, 0, .858, 0))
    about = ("Small hatch as on Dogon granaries. Mass: a squat timber frame (two jambs, heavy lintel, sill) and a leaf of two planks joined with iron staples, turning on a pole that stands in the sill and rises through a hole in the lintel. Cut: sunk panels, zigzag rows, pole hole, bolt way. "
             "Repeats: four ancestors with raised arms (one figure), two crossed panels, tooth cuts. Added: a lizard, a lock case carved as an ancestor couple, a sliding bolt that runs into a keeper on the jamb. Not symmetric: pole right, lock left.")
    W_ = {"material": "lumber", "finish": ["carved"]}
    return about, tags("door", ["granary door", "dogon door", "carved door", "hatch", "shutter"], "opening", {"Wood": dict(W_), "Wood_leaf": dict(W_), "Metal_leaf": {"material": "iron"}, "Wood_bolt": {"material": "lumber"}},
                       cut={"shape": "rect", "at": [0, 0, 0], "size": [.82, 1.10]}, parts={"leaf": {"layers": ["Wood_leaf", "Metal_leaf"], "joint": "hinge", "pivot": [px, .09, pz], "axis": [0, 1, 0]}, "bolt": {"layers": ["Wood_bolt"], "joint": "slide", "pivot": [-.285, ly, .150], "axis": [1, 0, 0]}}), \
        [L("Wood", [jamb, lintel, sill, keeper], .8), L("Wood_leaf", leaf, .7), L("Metal_leaf", [staple], .6, .8), L("Wood_bolt", [bolt], .65)]


# ---------------------------------------------------------------- ancestor figure
def statue_ancestor():
    C, D, H, CL, CD, BS = "#7c4b30", "#22120b", "#38211a", "#8d5b38", "#3d2114", "#54321f"
    zt = -.012
    trunk = [ball("chest", [0, .402, zt], [.168, .140, .116], C), ball("waist", [0, .335, zt+.004], [.118, .190, .108], C, blend=.03), ball("belly", [0, .305, zt+.026], [.120, .120, .110], C, blend=.03), ball("hips", [0, .250, zt-.004], [.150, .110, .132], C, blend=.03),
             spl("neck", [(0, .43, zt, .036), (0, .52, zt+.012, .034)], C, .018), spl("shoulders", [(0, .450, zt-.006, .024), (.050, .448, zt-.004, .029), (.092, .432, zt, .033)], C, .02, mirror="x"),
             ball("pectoral", [.042, .420, zt+.040], [.086, .052, .044], C, blend=.012, mirror="x"), ball("shoulder_blade", [.044, .410, zt-.046], [.072, .082, .040], C, blend=.012, mirror="x")]
    F = Field(trunk); vb = view([0, 0, 0], 180); ry = round_y(zt+.01)
    carve = [drape(F, "spine", vb, [(0, .44), (0, .38), (0, .32), (0, .28)], .012, C, sink=.007, blend=.006, mirror=None), ball("navel", [0, .308, zt+.083], [.022, .022, .018], C, blend=.003), ball("navel_dot", [0, .308, zt+.094], [.009, .009, .010], D, mode="sub")]
    for i, y in enumerate((.392, .366, .340)):
        a, m = F.hit(*FR(0, y)); carve.append(rh(f"scar{i}", .0155-.001*i, .0115, .020, "#8d5b38", at=[0, y, float(a[2])-.003], rotate=[-math.degrees(math.asin(m[1])), 0, 0]))
    arm = [spl("arm", [(.094, .432, zt, .033), (.122, .388, zt-.008, .0300), (.130, .338, zt-.004, .0235), (.116, .312, .022, .0245), (.092, .298, .046, .0170)], C, .008, mirror="x"),
           rod("armlet", (.1165, .400, zt-.006), (.1200, .388, zt-.007), .0350, CL, round=.4, mirror="x"), rod("bracelet", (.1045, .3045, .034), (.0970, .3010, .041), .0225, CL, round=.4, mirror="x")]
    hand = [drape(F, "palm", ry, [(64, .296), (50, .299)], .0165, C, rise=.017, taper=False)]
    for i, (dy, a1) in enumerate([(.015, 27), (.005, 21), (-.005, 22), (-.015, 28)]):
        hand.append(drape(F, f"finger{i}", ry, [(56, .298+dy*.85), (42, .300+dy), (a1, .302+dy*1.05)], [.0088, .0080, .0070], C, rise=.0115, taper=False, blend=.0012))
    hand.append(drape(F, "thumb", ry, [(58, .308), (50, .322), (40, .330)], [.0088, .0085, .0075], C, rise=.0125, taper=False, blend=.003))
    kx, ky, kz = .056, .180, .026
    leg = [spl("thigh", [(.044, .250, zt-.004, .050), (.050, .215, .010, .049), (kx, ky, kz, .039)], C, .01, mirror="x"), spl("shin", [(kx, ky, kz, .039), (.057, .150, .006, .037), (.056, .118, -.008, .025)], C, .006, mirror="x"),
           ball("kneecap", [kx, ky-.004, kz+.030], [.046, .044, .030], C, blend=.010, mirror="x"), foot(.056, .064, -.006, 6, C, D)]
    cloth = grp("cloth", [ball("wrap", [0, .246, zt-.002], [.172, .150, .152], CL), spl("sleeve", [(.044, .262, zt-.004, .056), (.050, .215, .008, .056), (.055, .180, .022, .050)], CL, .02, mirror="x"), box("extent", [0, .2265, 0], [1, .087, 1], CL, mode="intersect", blend=.004), box("hem", [0, .194, 0], [1, .006, 1], CD, mode="seam", blend=.004)])
    panel = grp("panel", [box("strip", [0, .200, .0655], [.060, .112, .024], CL, round=.25), box("edge", [0, .156, .08], [.2, .006, .2], CD, mode="seam", blend=.004), grp("loz", [rh("d", .014, .016, .02, CD)], at=[0, .206, .0755], repeat=lin(1, 2, 1, 0, .036, 0), mode="sub")])
    belt = S("cylinder", "belt", [0, .268, zt+.004], [.166, .020, .150], CD, round=.5)
    neckring = [grp("necklace", [S("cylinder", "ring", [0, .013*i, .001*i], [.106-.012*i, .0145, .102-.012*i], CL, round=.55) for i in range(2)], at=[0, .474, zt+.004], rotate=[9, 0, 0])]
    hd, z = head(C, D, 1.0, "shut", 1.12); recolor(grp("x", hd), {"#9c6740": C})
    beard = grp("beard", [box("block", [0, -.004, .060], [.046, .050, .034], H, round=.3, cone=0) if False else spl("block", [(0, .014, .070, .017), (0, -.010, .074, .0145), (0, -.030, .076, .010)], H), box("comb", [.007, -.01, .09], [.0035, .08, .05], D, mode="seam", blend=.003, mirror="x")])
    hair = grp("hair", [ball("cap", [0, .138, -.016], [.182, .200, .206], H), S("cylinder", "hairline", [0, .092, .1], [.146, .330, .180], H, axis="z", mode="sub"), ball("ear_gap", [.086, .092, 0], [.08, .10, .09], H, mode="sub", mirror="x"), box("nape", [0, .160, 0], [.4, .23, .4], H, mode="intersect"),
                        *[box(f"comb{i}", [.018+.024*i, .15, 0], [.0045, .4, .5], D, mode="seam", blend=.0042, mirror="x") for i in range(3)]])
    crest = grp("crest", [S("cylinder", "ridge", [0, .150, -.018], [.250, .034, .235], H, axis="x", round=.35), box("above", [0, .25, -.02], [.2, .24, .21], H, mode="intersect", blend=.003), S("cylinder", "ridge_line", [0, .150, -.018], [.222, .3, .207], D, axis="x", mode="seam", blend=.0035)])
    band = grp("diadem", [spl("band", on(z, [(0, .186), (.028, .182), (.052, .166), (.069, .140)], .0110, -.0015), CL, mirror="x"), spl("side", [(.069, .140, z(.069, .140)-.0015, .0110), (.080, .128, .020, .0105), (.084, .130, -.02, .010)], CL, mirror="x")])
    bun = [ball("bun", [0, .120, -.118], [.076, .086, .060], H), ball("bun_pin", [0, .120, -.146], [.026, .026, .022], CL)]
    top = grp("head", scaled([*hd, beard, hair, crest, band, *bun], 1.0), at=[0, .484, zt+.018])
    base = [S("cylinder", "base", [0, .034, .012], [.236, .068, .236], BS, round=.10), grp("facets", [box("cut", [0, 0, 0], [.014, .040, .020], D, rotate=[0, 0, 0], round=.2)], at=[0, .034, .012], repeat=rad(14, .118), mode="sub")]
    whole = [*base, *trunk, *carve, *leg, cloth, panel, belt, *arm, *hand, *neckring, top]
    about = ("Carved from one log. Mass: narrow blended trunk with a full belly, sloping shoulders, short bent legs, a large head a third of the height. Cut: eye slits, sockets, nostrils, mouth, spine, combed hair lines, notched round base. "
             "Added: arms standing clear of the waist with hands laid on the belly, raised lozenge scars, wrapper with a front panel, belt, necklace, armlets, beard, diadem, hair crest and bun. Mirror x.")
    return about, tags("statue", ["ancestor figure", "carved figure", "wooden statue", "african statue", "fetish", "idol"], "ground", {"Wood": {"material": "lumber", "finish": ["carved", "polished"]}}, depicts="ancestor"), [L("Wood", [grp("figure", whole, at=[0, 0, -.012])], .42)]


# ---------------------------------------------------------------- roofed figure post
def post_house_figure():
    W, D, WR, WR2 = "#a6713f", "#4a2c17", "#8a6442", "#75543a"
    trunk = [cyl("trunk", [0, .90, 0], .37, 1.6, W), ball("belly", [0, .93, .16], [.66, .70, .56], W, blend=.08)]
    hm = [cyl("head_log", [0, 1.93, 0], .42, .94, W, round=.18), ball("face_mass", [0, 1.88, .13], [.76, .92, .66], W, blend=.08),
          spl("brow_ridge", [(0, 2.14, .40, .070), (.16, 2.22, .40, .080), (.30, 2.17, .31, .078), (.39, 2.03, .16, .05)], W, .05, mirror="x"),
          ball("socket", [.205, 2.02, .50], [.39, .29, .32], W, mode="sub", blend=.02, mirror="x"), ball("cheek", [.215, 1.83, .29], [.27, .23, .25], W, blend=.06, mirror="x"),
          spl("nose", [(0, 2.14, .41, .050), (0, 2.03, .515, .066), (0, 1.905, .590, .086)], W, .03), ball("nose_wing", [.086, 1.872, .505], [.14, .13, .18], W, blend=.03, mirror="x"),
          ball("mouth_mound", [0, 1.685, .30], [.58, .25, .28], W, blend=.07)]
    H = Field(hm); T = Field(trunk); z = zf(H)
    p, nn = H.hit(*FR(.190, 2.005))
    ey = eye(p, aim(nn, [.24, -.04, .96], .4), .132, .078, -6, W, iris=.92, sink=-.012, lid=False, cream="#e0c893")
    green = paint("eye_field", hm, [stroke(H, "field_top", FR, [(.075, 2.03, .055), (.19, 2.055, .080), (.31, 2.03, .075), (.37, 1.99, .05)]), stroke(H, "field_low", FR, [(.085, 1.985, .050), (.19, 1.945, .075), (.31, 1.955, .070), (.37, 1.98, .05)])], GREEN, .008)
    brows = paint("brows", hm, [brow(H, FR, [(-.02, 2.155, .050), (.08, 2.185, .056), (.19, 2.230, .060), (.30, 2.185, .055), (.385, 2.06, .028)], .035)], BLACK, .014)
    sd = view([0, 0, 0], 62)
    cheek_paint = paint("cheek_paint", hm, [stroke(H, "cheek_line", sd, [(.00, 1.90, .016), (.13, 1.87, .034), (.20, 1.76, .036), (.17, 1.63, .018)])], RED, .012)
    lip = lips(H, FR, [(0, 1.768), (.07, 1.772), (.17, 1.758), (.245, 1.712), (.245, 1.655), (.19, 1.622), (.10, 1.612), (0, 1.612)], [.030, .032, .031, .028, .028, .031, .033, .033], .026)
    mouth = [spl("mouth", [(x, y, z(x, y)-.002, r) for x, y, r in [(0, 1.690, .050), (.10, 1.692, .049), (.175, 1.690, .040), (.225, 1.684, .018)]], "#20100a", 0, mode="sub", mirror="x")]
    teeth = [box(f"tooth{i}", [x, 1.722+dy, z(x, 1.70)-.030], [.062, .062, .040], "#e0d0a4", round=.25, rotate=[0, a, 0], mirror="x") for i, (x, dy, a) in enumerate([(.034, 0, 4), (.101, -.002, 14), (.163, -.012, 26)])]
    cuts = [ball("nostril", [.064, 1.820, .580], [.058, .060, .08], RED, mode="sub", mirror="x")]
    ears = [grp("ear", [ball("shell", [.415, 2.06, .0], [.15, .32, .24], W), ball("bowl", [.480, 2.07, .025], [.10, .22, .15], RED, mode="sub", blend=.006)], mirror="x")]
    neck = cyl("neck_line", [0, 1.46, 0], 1, .034, D, mode="seam", blend=.022)
    lim = lambda n, pts, b=0: spl(n, [(R_*math.sin(math.radians(a)), y, R_*math.cos(math.radians(a)), r) for a, y, r, R_ in pts], W, b, mirror="x")
    arms = [lim("arm", [(92, 1.30, .125, .34), (80, 1.27, .140, .37), (74, 1.10, .125, .39), (68, .945, .115, .41), (50, .905, .100, .44), (30, .965, .088, .46)], .02)]
    hands = [ball("palm", [.150, 1.005, .475], [.19, .17, .11], W, blend=.02, mirror="x")] + [spl(f"finger{i}", [(.185-.012*i, 1.045-.036*i, .505, .0235), (.105, 1.075-.044*i, .530, .0225), (.040, 1.085-.047*i, .520, .0205)], W, .002, mirror="x") for i in range(4)]
    legs = [lim("thigh", [(108, .40, .16, .30), (84, .42, .17, .33), (58, .56, .165, .36), (36, .665, .150, .40)], .03), lim("shin", [(36, .665, .150, .40), (32, .46, .130, .39), (31, .24, .120, .39)], .02)]
    feet = [grp("feet", [box("foot", [.205, .225, .46], [.235, .15, .33], W, round=.6), box("toe_gap", [.205, .245, .62], [.016, .16, .16], D, mode="sub", repeat=lin(3, 1, 1, .058, 0, 0))], mirror="x")]
    # painted joints: black ovoids with a red eye on knees and shoulders
    def joint(n, F2, skin, ray, w, h):
        q, m = F2.hit(*ray); a = math.degrees(math.atan2(m[0], m[2])); mk = lambda nm, f, c, rise: paint(nm, skin, [ovoid("ov", q, w*f, h*f, c, .16, (0, a, 0))], c, rise, mirror=None) 
        return [grp(n, [mk("black", 1, BLACK, .010), mk("wood", .66, "#cf9c5c", .016), mk("eye", .36, RED, .022)], mirror="x")]
    unm = lambda xs: [{k: v for k, v in x.items() if k != "mirror"} for x in xs]
    LG = Field(legs); AR = Field(arms)
    ry = round_y(0)
    knees = joint("knee_joint", LG, unm(legs), ry(36, .67), .215, .200); shoulders = joint("shoulder_joint", AR, unm(arms), ry(78, 1.20), .200, .215)
    apron = grp("apron", [cyl("cloth", [0, .52, .0], .425, .66, "#8d2f24"), box("width", [0, .52, .4], [.20, 2, .8], "#8d2f24", mode="intersect", round=.05), box("hem", [0, .30, .42], [.6, .028, .05], BLACK, mode="seam", blend=.016), box("hem2", [0, .74, .42], [.6, .028, .05], BLACK, mode="seam", blend=.016)])
    belt = S("cylinder", "belt", [0, .80, .03], [.80, .075, .84], D, round=.4)
    back = [grp("back_plank", [box("back_post", [0, 1.35, -.27], [.60, 2.46, .22], WR, round=.06), box("back_joint", [0, 1.35, -.27], [.012, 4, 2], D, mode="seam", blend=.014)])]
    base = [box("base", [0, .08, .02], [1.08, .16, 1.10], WR2, round=.06), box("base_top", [0, .165, .02], [.94, .05, .96], WR, round=.1)]
    # roof
    e, rise = .86, .60; an = math.degrees(math.atan2(rise, e)); ln = math.hypot(rise, e); yr = 3.04
    roof = grp("slope", [grp("turned", [box("board", [0, 0, 0], [ln+.02, .055, .176], WR, round=.12, repeat=lin(1, 1, 6, 0, 0, .180)), grp("battens", [cyl("batten", [0, .034, 0], .034, ln+.05, WR2, axis="x", round=.4)], repeat=lin(1, 1, 5, 0, 0, .180))], at=[e/2, yr-rise/2, 0], rotate=[0, 0, -an]),
                         cyl("purlin", [.60, yr-.60*rise/e-.092, 0], .055, 1.16, W, axis="z", round=.2), box("plane", [2.0, 2.5, 0], [4.0, 4, 4], WR, mode="intersect")], mirror="x")
    ridge = [cyl("ridge_beam", [0, yr-.075, 0], .070, 1.20, W, axis="z", round=.2), cyl("ridge_pole", [0, yr+.050, 0], .058, 1.22, WR2, axis="z", round=.2),
             grp("saddle", [box("arm", [.085, yr+.055, 0], [.30, .055, .07], W, round=.2, rotate=[0, 0, -an])], mirror="x", repeat=None)]
    ridge[2] = grp("saddles", [grp("saddle", [box("arm", [.085, 0, 0], [.32, .055, .07], W, round=.2, rotate=[0, 0, -an])], mirror="x")], at=[0, yr+.070, 0], repeat=lin(1, 1, 3, 0, 0, .44))
    frame_ = [box("tie_beam", [0, 2.47, .13], [1.44, .12, .15], W, round=.12), box("tie_beam_back", [0, 2.47, -.27], [1.44, .12, .15], W, round=.12), box("king_post", [0, 2.70, .13], [.15, .50, .11], W, round=.1), box("king_post_back", [0, 2.70, -.27], [.15, .50, .11], W, round=.1)]
    whole = [grp("body", [*trunk, *arms, *hands]), belt, *legs, *knees, *shoulders, apron, *feet, grp("head", [*hm, *mouth, neck, *cuts, green, brows, cheek_paint]), ey, lip, *teeth, *ears, *back, *base, *frame_, roof, *ridge]
    about = ("Mass: a cedar log carved as a squatting figure with hands on its belly, in front of a plank post, on a stepped square base, under a small gable roof. Cut: eye sockets, grinning mouth, nostrils, ear bowls, neck line, toes. "
             "Added: hooked nose, brows, terraced eyes, lip ring, teeth, thick limbs and fingers; formline paint as thin relief clipped by the body (brows, eye fields, joints on knees and shoulders). Roof: king posts on two tie beams carry ridge and purlins, one board and one batten repeated along the slope, slope mirrored. Mirror x.")
    return about, tags("post", ["figure post", "house post", "totem pole", "carved post", "spirit house", "grave house"], "ground", {"Wood": {"material": "cedar", "finish": ["carved", "painted"]}}, depicts="human"), [L("Wood", whole, .72)]


# ---------------------------------------------------------------- beaver bowl
def bowl_beaver():
    W, WI, D, D2, IV = "#96592f", "#a96b3c", "#241510", "#4c2814", "#e6d6ac"
    hull = [ball("hull", [0, .090, -.035], [.240, .204, .400], W)]
    R_ = .56; cut = lambda n, dy, m, c, **k: cyl(n, [0, .122+dy+R_, -.035], R_, 1, c, axis="x", mode=m, **k)
    hullg = grp("hull", [*hull, box("foot_flat", [0, -.5, 0], [2, 1, 2], W, mode="sub"), cut("sheer", 0, "sub", WI), cut("rim_line", -.017, "seam", D2, blend=.0045)])
    hd = [ball("cranium", [0, .128, .180], [.138, .118, .130], W), ball("muzzle", [0, .112, .238], [.092, .074, .080], W, blend=.022), ball("cheek", [.040, .100, .212], [.076, .074, .080], W, blend=.018, mirror="x"),
          ball("chin", [0, .072, .214], [.074, .046, .070], W, blend=.014), ball("socket", [.052, .146, .236], [.062, .050, .054], W, mode="sub", blend=.008, mirror="x"),
          spl("brow_ridge", [(.014, .158, .222, .010), (.034, .167, .212, .012), (.054, .161, .196, .011), (.064, .146, .184, .009)], W, .008, mirror="x")]
    H = Field(hd); v = view([0, 0, 0], 32); c = view([0, 0, .19], 40)
    q, nn = H.hit(*view([.044, .147, .215], 34, 8)(0, 0))
    ey = eye(q, nn, .0205, .0140, -8, W, iris=.95, sink=-.003, lid=True, step=.0016, cream=IV)
    za = zf(H)
    nose = grp("nose", [ball("pad", [0, .134, za(0, .130)-.004], [.050, .032, .030], D), ball("nostril", [.0125, .131, za(0, .13)+.010], [.013, .013, .016], "#7a3426", mode="sub", mirror="x")])
    zl = za(0, .096)
    mouth = [spl("mouth", [(0, .088, zl-.002, .012), (.022, .088, za(.022, .09)-.002, .011), (.042, .096, za(.042, .096)-.002, .0095), (.058, .108, za(.058, .106)-.001, .005)], D, mode="sub", mirror="x")]
    lipl = [drape(H, "upper_lip", FR, [(0, .104), (.022, .104), (.044, .111), (.060, .119)], [.0065, .0065, .006, .005], W, rise=.004, blend=.002)]
    teeth = [grp("incisor", [box("tooth", [.0118, .078, zl-.003], [.0215, .046, .016], IV, round=.25), box("bevel", [.0118, .052, zl+.010], [.05, .02, .03], IV, rotate=[-35, 0, 0], mode="sub")], mirror="x")]
    whisk = [drape(H, f"whisker{i}", view([0, 0, 0], 48), [(-.142+.012*i+dx, y) for dx, y in [(0, .118-.012*i), (.020, .120-.013*i), (.040, .118-.015*i)]], [.003, .0042, .003], D2, sink=.003) for i in range(0)]
    ear_ = grp("ear", [ball("shell", [0, 0, 0], [.050, .044, .036], W), ball("bowl", [0, .001, .018], [.032, .028, .024], D2, mode="sub")], at=[.053, .178, .160], rotate=[-6, 28, -30], mirror="x")
    # forepaws hold a gnawed stick up to the teeth
    zk, yk = zl-.004, .048
    stick = grp("stick", [cyl("wood", [0, yk, zk], .0135, .270, "#c79a62", axis="x"), box("gnawed", [.095, yk, zk], [.030, .1, .1], "#e0bd86", mode="intersect") if False else box("gnaw", [.139, yk+.012, zk], [.030, .020, .06], "#e6c88f", rotate=[0, 0, -38], mode="sub", mirror="x"), box("gnaw_low", [.139, yk-.012, zk], [.030, .020, .06], "#e6c88f", rotate=[0, 0, 38], mode="sub", mirror="x")])
    fore = [spl("foreleg", [(.088, .078, .085, .030), (.093, .050, .135, .0255), (.080, .038, .180, .0205), (.058, .042, zk-.020, .0165)], W, .012, mirror="x"),
            grp("paw", [box("fist", [.052, yk, zk+.001], [.046, .043, .044], W, round=.75), box("toes", [.052, yk, zk+.022], [.0032, .1, .022], D2, mode="sub", repeat=lin(2, 1, 1, .0145, 0, 0))], mirror="x")]
    # haunch and shoulder: raised ovoids with formline cuts
    sk = [hull[0]]; G = Field(sk)
    def mark(n, zz, y, w, h, tilt):
        p, m = G.hit(*view([0, 0, 0], 90)(-zz, y)); a = math.degrees(math.atan2(m[0], m[2])); ang = (-math.degrees(math.asin(m[1])), a, tilt)
        ov = lambda nm, f, dy=0, **k: ovoid(nm, np.array(p)+np.array([0, dy, 0]), w*f, h*f, D2, .10, ang, **k)
        return grp(n, [paint("pad", sk, [ovoid("ov", p, w, h, W, .10, ang)], W, .0075, edge=.002), ov("line1", .80, mode="seam", blend=.0042), grp("eye", [paint("disc", sk, [ovoid("ov", np.array(p), w*.50, h*.50, D, .10, ang)], D, .0095)]), paint("pupil", sk, [ovoid("ov", np.array(p), w*.24, h*.26, WI, .10, ang)], WI, .0125)], mirror="x")
    marks = [mark("haunch", -.120, .072, .150, .098, -8), mark("shoulder", .040, .076, .112, .080, 6)]
    U = view([0, 0, 0], 90)
    ribs = [drape(G, f"rib{i}", U, [(.045+.018*i-.006, .098), (.042+.018*i, .074), (.048+.018*i, .046)], [.003, .0048, .003], D2, sink=.0036) for i in range(2)]
    hind = [grp("hind_foot", [spl("sole", [(.078, .016, -.150, .017), (.092, .015, -.105, .017), (.098, .012, -.062, .015)], W), *[spl(f"toe{i}", [(.098+.010*(i-1), .012, -.066, .0095), (.099+.015*(i-1), .010, -.036, .0080)], W, .003) for i in range(3)], box("ground", [0, .5, 0], [2, 1, 2], W, mode="intersect")], mirror="x")]
    tail = [spl("tail_root", [(0, .100, -.205, .036), (0, .128, -.245, .032), (0, .148, -.280, .024)], W, .02),
            grp("tail", [ball("paddle", [0, 0, 0], [.140, .036, .190], W), grp("hatch_a", [box("line", [0, 0, 0], [.0028, .2, .5], D2, repeat=lin(9, 1, 1, .0235, 0, 0))], rotate=[0, 40, 0], mode="seam", blend=.0042), grp("hatch_b", [box("line", [0, 0, 0], [.0028, .2, .5], D2, repeat=lin(9, 1, 1, .0235, 0, 0))], rotate=[0, -40, 0], mode="seam", blend=.0042)],
                at=[0, .172, -.345], rotate=[20, 0, 0])]
    hollow = ball("hollow", [0, .120, -.040], [.204, .188, .350], WI, mode="sub")
    whole = [hullg, *hd, *tail, *hind, *fore, *marks, hollow, *lipl, *mouth, ey, nose, *teeth, ear_, stick]
    about = ("Feast bowl carved from one block. Mass: an egg-shaped hull, its rim cut by a large cylinder so that it rises to both ends, blended into a broad beaver head and a flat raised tail. Cut: the hollow, a line under the rim, eye sockets, mouth, ears, cross-hatched tail, "
             "ovoid formlines on the sides. Added: big incisors, nose, lidded eyes, hind feet, forepaws holding a gnawed stick. Mirror x.")
    return about, tags("bowl", ["beaver bowl", "feast dish", "animal bowl", "carved bowl", "wooden bowl", "grease dish"], "surface", {"Wood": {"material": "wood", "finish": ["carved", "polished"]}}, depicts="beaver"), [L("Wood", scaled(whole, .78), .45)]


TYPES = {"mask_wood": "native_american/props/masks", "plaque_benin": "african/props/decor", "door_granary": "african/architecture/doors", "statue_ancestor": "african/props/statues",
         "post_house_figure": "first_nations/architecture/posts", "bowl_beaver": "first_nations/props/kitchen"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump({"about": about, "tags": tg, "layers": clean(layers)}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t], str(TYPES[t]) + "/" + t)
    json.dump(nums, open(memo, "w"))
