"""EV2 b02: observatory, pet store, pharmacy, post office, power plant, roller coaster, toy store.
Usage: python tools/designs/ev2_b02.py [type ...]   (writes candidates/c01.json)"""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ev2_b01 import *
from ev2_b01 import S, box, cyl, lathe, grp, lin, rad, L, face, rod, poly, P, r4, GLASS, GLINT, DARKIN
from sdfkit import ball

B = "everyday/architecture/buildings/"
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}
def torus(n, at, ro, tube, c, **k):
    """A round ring lying flat (pet bed, bowl rim)."""
    return grp(n, [cyl("o", [0, 0, 0], ro, 2*tube, c, round=.7), cyl("i", [0, 0, 0], ro-1.7*tube, 3*tube, c, mode="sub")], at=at, **k)
def bowl(n, at, r0, r1, h, c, **k):
    return grp(n, [lathe("o", [0, 0, 0], [[r0, -h/2], [r1, h/2], [0, h/2+.001]], c), cyl("i", [0, h/2, 0], r1-.06, h*1.3, c, mode="sub", round=.2)], at=at, **k)


def shop_base(b, HW, ZF, ZB, H, wall, layer, coping, mortar=None, rows=14):
    cuts = shell(b, -HW+.06, HW-.06, ZB, ZF, .08, H, wall, layer, coping=coping)
    if mortar:
        b.add(layer, box("courses", P(0, H/2, (ZF+ZB)/2), P(2*HW+.2, .02, ZF-ZB+.2), mortar, mode="seam", blend=.014, repeat=lin(1, rows, 1, 0, H/(rows+1), 0)))
    return cuts


# ================================================================= pet store
def pet_store():
    D = B+"pet_store"
    WO, WOL, WOD, CREAM, SAND = "#a8763f", "#c99a5c", "#7d5429", "#ead9ae", "#d8bd8e"
    b = Bag(); HW, ZF, ZB, H = 3.9, 1.3, -3.4, 4.55
    cuts = shop_base(b, HW, ZF, ZB, H, SAND, "Plaster", "#b8945f")
    display(b, cuts, 1.10, 1.98, ZF, 4.25, 2.34, WOD, back="#8b7258", depth=1.0, mullions=0)
    part = door(b, cuts, -2.28, ZF, 1.10, 2.35, WO, WOD, transom_h=.55)
    shopfront(b, 2*HW+.06, ZF, 4.28, WO, WOL, WOD, sign=CREAM, pil=.52, fascia_h=.78)
    riser(b, 1.10, ZF, 4.25, .14, .79, WO, WOD)
    b.add("Lumber", box("mid_post", P(-1.29, 1.75, ZF+.06), [.22, 3.2, .14], WO), box("head_rail", P(0, 3.22, ZF+.07), [6.8, .12, .16], WOL))
    # gable with a paw print on top of the cornice
    y = 4.66
    b.add("Lumber", grp("pediment", [poly("gable", [(-1.7, y), (1.7, y), (0, y+1.05)], ZF-.12, ZF+.14, WO),
                                     poly("field", [(-1.28, y+.14), (1.28, y+.14), (0, y+.90)], ZF+.02, ZF+.3, CREAM, mode="sub")]),
          poly("rake_back", [(-1.3, y+.12), (1.3, y+.12), (0, y+.92)], ZF-.05, ZF+.04, CREAM))
    paw = [cyl("pad", P(0, y+.34, ZF+.05), .17, .08, WOD, axis="z", round=.3), ball("pad_l", P(-.09, y+.29, ZF+.04), [.2, .18, .12], WOD), ball("pad_r", P(.09, y+.29, ZF+.04), [.2, .18, .12], WOD)]
    paw += [ball(f"toe{i}", P(x, y+yy, ZF+.05), [.14, .17, .1], WOD) for i, (x, yy) in enumerate(((-.27, .48), (-.10, .62), (.10, .62), (.27, .48)))]
    b.add("Lumber", grp("paw", paw))
    # ---- shelves in the window
    back = ZF-1.0; zg = ZF-.48
    for i, sy in enumerate((1.62, 2.42)):
        b.add("Lumber", box(f"shelf{i}", P(1.10, sy, zg-.06), [4.25, .08, .82], "#8f9aa0"))
    # top: bags and jars of food
    for i, (x, c, h) in enumerate(((-.7, "#d9863f", .50), (-.15, "#5a9a6a", .42), (.42, "#c94f45", .52), (1.0, "#4f87b8", .40), (1.55, "#e0b23e", .50), (2.15, "#8a6bb0", .44), (2.72, "#d9863f", .50))):
        b.add("Paper", box(f"bag{i}", P(x, 2.46+h/2, zg), [.36, h, .22], c, round=.25), box(f"bagfold{i}", P(x, 2.46+h+.02, zg), [.30, .07, .08], c),
              cyl(f"baglabel{i}", P(x, 2.46+h*.48, zg+.11), .11, .02, "#f4ecd8", axis="z"))
    # middle: two fish tanks and a bird cage between
    def tank(n, x, w, h):
        b.add("Plastic", box(f"{n}_water", P(x, 1.66+h/2, zg), P(w, h, .46), "#4fb0c8"), box(f"{n}_lid", P(x, 1.66+h+.03, zg), P(w+.07, .07, .52), "#2f3a40"),
              box(f"{n}_foot", P(x, 1.69, zg+.005), P(w+.05, .08, .50), "#2f3a40"), box(f"{n}_gravel", P(x, 1.76, zg+.012), P(w-.02, .08, .46), "#d9c08a"))
        for i, (fx, fy, c, s) in enumerate(((-.27, .34, "#f08a2c", 1), (.14, .44, "#f4d23c", -1), (.26, .22, "#e85a3c", 1))):
            fx *= w/1.0; fy *= h/.6
            b.add("Plastic", ball(f"{n}_fish{i}", P(x+fx, 1.66+fy, zg+.23), [.17, .10, .06], c),
                  poly(f"{n}_tail{i}", [(x+fx-s*.06, 1.66+fy), (x+fx-s*.15, 1.66+fy+.07), (x+fx-s*.15, 1.66+fy-.07)], zg+.215, zg+.25, c))
        for i, fx in enumerate((-.38, .40)):
            b.add("Plastic", ball(f"{n}_weed{i}", P(x+fx*w, 1.90, zg+.22), [.07, .36, .06], "#3f8a4a"), ball(f"{n}_weedb{i}", P(x+fx*w+.07, 1.85, zg+.22), [.06, .24, .06], "#5aa35a"))
    tank("tank_l", -.15, 1.15, .60); tank("tank_r", 2.38, 1.15, .60)
    cx = 1.12
    b.add("Steel", grp("cage", [cyl("base", [0, 1.71, 0], .34, .09, "#c9a23a"), cyl("bar", [0, 2.00, 0], .014, .52, "#c9a23a", repeat=rad(14, .31)),
                                torus("hoop", [0, 2.26, 0], .34, .025, "#c9a23a"), lathe("dome", [0, 2.33, 0], [[.33, -.07], [.26, .01], [.12, .05], [0, .07]], "#c9a23a")], at=P(cx, 0, zg)))
    b.add("Plastic", ball("bird", P(cx, 1.99, zg+.20), [.18, .23, .18], "#f4d23c"), ball("bird_head", P(cx, 2.14, zg+.24), .13, "#f4d23c"),
          box("beak", P(cx, 2.13, zg+.32), [.04, .04, .07], "#e8862c"), box("perch", P(cx, 1.87, zg), [.6, .04, .04], "#8a5a30"))
    # floor: cat tree, rabbit and puppy toys, bone
    fl = .81
    b.add("Cloth", grp("cat_tree", [box("foot", [0, .06, 0], [.62, .10, .42], "#d8c3a0", round=.2), cyl("post", [-.16, .36, 0], .07, .56, "#c9a878"),
                                    cyl("post2", [.18, .24, 0], .07, .32, "#c9a878"), box("deck_lo", [.20, .42, 0], [.34, .07, .34], "#d8c3a0", round=.3),
                                    box("deck_hi", [-.17, .66, 0], [.40, .07, .34], "#d8c3a0", round=.3)], at=P(-.55, fl, zg)))
    def pet(n, x, c, ears, s=1.0):
        k = [ball("body", [0, .17*s, 0], [.34*s, .34*s, .30*s], c), ball("head", [0, .41*s, .06*s], .24*s, c), ball("muzzle", [0, .37*s, .17*s], [.12*s, .09*s, .08*s], "#f6f0e2"),
             ball("nose", [0, .39*s, .215*s], .04*s, "#3a2a24"), ball("eye", [.055*s, .45*s, .165*s], .035*s, "#2a1e1a", mirror="x"), ball("paw", [.08*s, .04*s, .15*s], [.10*s, .08*s, .14*s], "#f6f0e2", mirror="x")]
        if ears == "up": k.append(ball("ear", [.07*s, .62*s, .03*s], [.08*s, .26*s, .06*s], c, mirror="x"))
        else: k.append(ball("ear", [.13*s, .40*s, .05*s], [.08*s, .20*s, .12*s], "#7a4a2a", mirror="x"))
        b.add("Cloth", grp(n, k, at=P(x, fl, zg+.12)))
    pet("rabbit", .25, "#e8e2d6", "up"); pet("puppy", 1.15, "#c98a4a", "down", 1.15); pet("kitten", 2.05, "#8d8f94", "up", .75)
    b.add("Plastic", grp("bone", [cyl("shaft", [0, .09, 0], .055, .40, "#f2ead4", axis="x"), ball("end_a", [.21, .14, 0], .14, "#f2ead4", mirror="x"), ball("end_b", [.21, .04, 0], .14, "#f2ead4", mirror="x")], at=P(2.75, fl, zg+.1)))
    # ---- beds and bowls on the pavement
    zp = ZF+.55
    b.add("Cloth", torus("bed", P(-.45, .34, zp), .55, .19, "#d9a878"), cyl("bed_pad", P(-.45, .24, zp), .34, .14, "#f0d9b0", round=.4))
    b.add("Terracotta", bowl("bowl_food", P(.75, .29, zp), .32, .42, .30, "#c46a4a"))
    b.add("Terracotta", ball("kibble", P(.75, .31, zp), [.56, .14, .56], "#8a5a30"))
    b.add("Terracotta", bowl("bowl_water", P(1.82, .29, zp), .34, .44, .30, "#a88ac4"))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=WOL, zs=(-.3, -2.1))
    pavement(b, 2*HW+.5, ZF-.4, ZF+1.2)
    pavement(b, 2*HW+.3, ZB-.2, ZF-.4); b.d["Concrete"][-1]["name"] = "pavement_back"
    roof_units(b, H-.34, [(-1.6, -1.9, 1.0, .8), (1.4, -1.1, .7, .6)])
    mats = {"Plaster": "plaster", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Plastic": "plastic", "Cloth": "cloth", "Paper": "paper", "Terracotta": "terracotta", "Steel": "steel", "Steel_roof": "steel"}
    tg = tags("pet_store", ["pet store", "pet shop", "animal shop"], mats, parts={"door": part}, hollow=("Plaster", "Concrete", "Steel_roof", "Paper"))
    write(D, "c01", "Pet store: honey wood shopfront with a paw gable and cream sign, deep window with food bags, fish tanks, bird cage, cat tree and toy pets; bed and bowls on the pavement.", tg, b.layers())


# ================================================================= pharmacy
def pharmacy():
    D = B+"pharmacy"
    BRICK, MORT, ST, STD, SG, SGL, SGD, GREEN = "#a5503d", "#d2b09a", "#d6cfbd", "#b7af9c", "#8c9c8a", "#b2c0ac", "#66756a", "#2fae62"
    b = Bag(); HW, ZF, ZB, H = 4.0, 1.3, -3.4, 4.9
    cuts = shop_base(b, HW, ZF, ZB, H, BRICK, "Brick", ST, MORT, 17)
    display(b, cuts, .95, 1.90, ZF, 3.95, 2.20, SG, back="#5f6a60", depth=.9, mullions=0, frame_layer="Lumber")
    part = door(b, cuts, -2.20, ZF, 1.16, 2.35, SG, SGD, transom_h=.80)
    # end piers, standing above the parapet, stone base, band and caps
    for s in (-1, 1):
        x = s*(HW-.34); n = int(s > 0)
        b.add("Brick", grp(f"pier{n}", [box("shaft", P(x, 2.8, ZF+.05), [.66, 5.4, .24], BRICK),
                                        box("beds", P(x, 2.8, ZF+.17), [.8, .02, .06], MORT, mode="seam", blend=.014, repeat=lin(1, 17, 1, 0, .29, 0))]))
        b.add("Concrete", box(f"pbase{n}", P(x, .34, ZF+.08), [.80, .42, .34], ST), box(f"pband{n}", P(x, 4.10, ZF+.09), [.82, .22, .38], ST),
              box(f"pcap{n}", P(x, 5.54, ZF+.03), [.82, .20, .40], ST), box(f"pcap2{n}", P(x, 5.68, ZF+.03), [.66, .10, .28], STD))
    b.add("Concrete", box("cornice", P(0, 4.10, ZF+.11), [2*HW-1.3, .18, .34], ST), box("cornice2", P(0, 3.96, ZF+.07), [2*HW-1.3, .12, .22], STD),
          box("parapet_cap", P(0, 5.05, ZF-.06), [2*HW-1.2, .16, .34], ST))
    b.add("Brick", grp("parapet", [box("wall", P(0, 4.94, ZF-.09), [2*HW-1.2, .14, .2], BRICK)]))
    # sage frame across door and window, pale blank sign over the window
    b.add("Lumber", box("post_l", P(-2.95, 2.0, ZF+.06), [.20, 3.75, .14], SG), box("post_m", P(-1.27, 2.0, ZF+.06), [.24, 3.75, .14], SG), box("post_r", P(3.08, 2.0, ZF+.06), [.20, 3.75, .14], SG),
          box("head", P(.07, 3.83, ZF+.07), [6.25, .14, .18], SGL), box("sign_rim", P(.95, 3.42, ZF+.04), [4.05, .66, .10], SGL), box("sign", P(.95, 3.42, ZF+.08), [3.75, .46, .06], "#eef0e6"),
          box("fan_back", P(-2.20, 3.14, ZF+.01), [1.22, .74, .06], "#35423a"))
    riser(b, .95, ZF, 4.05, .14, .77, SG, SGD)
    def cross(n, x, y, z, s, depth=.09):
        return grp(n, [box("v", [0, 0, 0], P(s*.34, s, depth), GREEN, round=.1), box("h", [0, 0, 0], P(s, s*.34, depth*1.01), GREEN, round=.1),
                       box("iv", [0, 0, depth*.5], P(s*.14, s*.78, .03), "#8fe3ab"), box("ih", [0, 0, depth*.5], P(s*.78, s*.14, .032), "#8fe3ab")], at=P(x, y, z))
    b.add("Plastic", cross("door_cross", -2.20, 3.16, ZF+.09, .58))
    # projecting sign by the right pier
    b.add("Steel", rod("arm_hi", (HW-.3, 3.6, ZF+.15), (HW-.3, 3.6, ZF+.85), .035, "#3b4046"), rod("arm_lo", (HW-.3, 2.9, ZF+.15), (HW-.3, 2.9, ZF+.85), .035, "#3b4046"))
    b.add("Plastic", box("hang_case", P(HW-.3, 3.25, ZF+.58), [.14, .72, .62], "#eef0e6", round=.1),
          grp("hang_cross_r", [box("v", [0, 0, 0], [.06, .50, .17], GREEN), box("h", [0, 0, 0], [.062, .17, .50], GREEN)], at=P(HW-.22, 3.25, ZF+.58)),
          grp("hang_cross_l", [box("v", [0, 0, 0], [.06, .50, .17], GREEN), box("h", [0, 0, 0], [.062, .17, .50], GREEN)], at=P(HW-.38, 3.25, ZF+.58)))
    # shelves full of boxes and bottles
    zg = ZF-.42
    cols = ["#e8e2d2", "#5a9aa8", "#e3a63a", "#f2f0ea", "#6fae78", "#c96a52", "#9fc3d6", "#d9c9a0"]
    levels = (.80, 1.32, 1.84, 2.36)
    for j, y in enumerate(levels):
        if j: b.add("Lumber", box(f"shelf{j}", P(.95, y-.03, zg-.1), [3.95, .06, .72], "#cfd4cc"))
        x, i = -.83, 0
        while x < 2.55:
            k = (i*5+j*3) % 8; bottle = (i*3+j) % 4 == 1
            if bottle:
                h = .24+.04*((i+j) % 3)
                b.add("Plastic", cyl(f"bot{j}_{i}", P(x, y+h/2, zg), .085, h, cols[k], round=.25), cyl(f"cap{j}_{i}", P(x, y+h+.035, zg), .045, .08, "#f4f4f0" if k != 3 else "#3f8a5a")); w = .22
            else:
                w = .22+.05*((i*7+j) % 3); h = .20+.05*((i*3+2*j) % 4)
                b.add("Paper", box(f"box{j}_{i}", P(x, y+h/2, zg), P(w, h, .24), cols[k], round=.06),
                      box(f"lab{j}_{i}", P(x, y+h*.55, zg+.12), P(w*.72, h*.30, .02), "#f6f4ec" if k not in (0, 3) else "#4f8a70"))
            x += w/2+.19; i += 1
    # mortar and pestle on the parapet
    b.add("Concrete", box("plinth", P(0, 5.20, ZF-.05), [.9, .2, .40], ST),
          grp("mortar", [lathe("o", [0, 0, 0], [[.22, -.40], [.17, -.28], [.38, -.12], [.47, .12], [.47, .28], [.54, .30], [.54, .40], [0, .401]], ST),
                         cyl("i", [0, .40, 0], .40, .5, STD, mode="sub", round=.4)], at=P(0, 5.68, ZF-.05)))
    b.add("Concrete", rod("pestle", (-.05, 5.75, ZF-.05), (.55, 6.38, ZF-.05), .09, STD, 1), ball("pestle_knob", P(.57, 6.40, ZF-.05), .24, STD))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=SGL, zs=(-.3, -2.1))
    pavement(b, 2*HW+.5, ZF-.4, ZF+.8)
    pavement(b, 2*HW+.3, ZB-.2, ZF-.4); b.d["Concrete"][-1]["name"] = "pavement_back"
    roof_units(b, H-.34, [(1.6, -1.9, 1.0, .8), (-1.4, -.7, .7, .6)])
    mats = {"Brick": "brick", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": "wood", "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Plastic": "plastic", "Paper": "paper", "Steel": "steel", "Steel_roof": "steel"}
    tg = tags("pharmacy", ["pharmacy", "chemist", "drugstore", "apothecary"], mats, parts={"door": part}, hollow=("Brick", "Concrete", "Steel_roof", "Paper"))
    write(D, "c01", "Pharmacy: red brick with stone-capped end piers, sage shopfront, green cross over the door and on a hanging sign, window of four shelves of boxes and bottles, mortar and pestle on the parapet.", tg, b.layers())


# ================================================================= toy store
def toy_store():
    D = B+"toy_store"
    BL, BLL, BLD, RED, REDD, YEL, CREAM = "#3f74b0", "#6c9ac8", "#2b5482", "#c4483c", "#8e2f28", "#f0c33c", "#f6ecd2"
    b = Bag(); HW, ZF, ZB, H = 3.9, 1.3, -3.4, 4.55
    cuts = shop_base(b, HW, ZF, ZB, H, "#e9d9b4", "Plaster", BL)
    display(b, cuts, 1.10, 1.98, ZF, 4.25, 2.34, BL, back="#7a5a48", depth=1.0, mullions=0)
    part = door(b, cuts, -2.28, ZF, 1.10, 2.35, RED, REDD, transom_h=.55)
    shopfront(b, 2*HW+.06, ZF, 4.28, BL, BLL, BLD, sign=YEL, pil=.52, fascia_h=.82)
    riser(b, 1.10, ZF, 4.25, .14, .79, BL, BLD)
    b.add("Lumber", box("riser_panel", P(1.10, .46, ZF+.11), [3.6, .30, .06], YEL), box("mid_post", P(-1.29, 1.75, ZF+.06), [.22, 3.2, .14], BL), box("head_rail", P(0, 3.22, ZF+.07), [6.8, .12, .16], BLL))
    for s in (-1, 1):
        for j, y in enumerate((.42, 3.98)):
            b.add("Lumber", box(f"redblock{j}{int(s > 0)}", P(s*(HW-.23), y, ZF+.13), [.62, .62, .18], RED), box(f"redin{j}{int(s > 0)}", P(s*(HW-.23), y, ZF+.23), [.34, .34, .05], REDD))
    awning_on(b, -1.08, 3.28, 3.40, ZF+.04, RED, "#f7e7a8", depth=.75, drop=.42, w=.36)
    for a in b.d["Steel"]: a["radius"] = .05
    # ---- toys
    zg = ZF-.45; fl = .81
    b.add("Lumber", box("shelf", P(1.10, 1.70, zg-.2), [4.25, .08, .62], "#b88a52"))
    def bear(n, x, y, z, c, lc, s=1.0, bow=None):
        k = [ball("body", [0, .24, 0], [.42, .44, .34], c), ball("belly", [0, .22, .12], [.26, .28, .14], lc), ball("head", [0, .60, .02], [.40, .36, .34], c),
             ball("muzzle", [0, .54, .18], [.19, .14, .12], lc), ball("nose", [0, .57, .245], [.07, .05, .05], "#32221c"), ball("eye", [.085, .65, .165], .05, "#22160f", mirror="x"),
             ball("ear", [.15, .75, 0], [.15, .15, .09], c, mirror="x"), ball("earin", [.15, .75, .035], [.08, .08, .05], lc, mirror="x"),
             ball("arm", [.22, .29, .07], [.13, .28, .15], c, mirror="x"), ball("leg", [.14, .09, .17], [.17, .17, .28], c, mirror="x"), ball("sole", [.14, .09, .30], [.11, .11, .05], lc, mirror="x")]
        if bow: k.append(grp("bow", [box("knot", [0, 0, 0], [.07, .07, .06], bow), ball("wing", [.09, 0, 0], [.14, .10, .06], bow, mirror="x")], at=[0, .43, .13]))
        b.add("Cloth", grp(n, k, at=P(x, y, z), size=s) if False else grp(n, k, at=P(x, y, z)))
    bear("bear_a", -.40, fl, zg+.1, "#b8803f", "#e8c99a", bow=RED)
    bear("bear_b", .60, fl, zg+.15, "#8a5a34", "#d9b183")
    bear("bear_c", 2.62, fl, zg+.1, "#e6d5b4", "#f8efdd", bow=BL)
    bear("bear_d", -.55, 1.74, zg, "#d98a9a", "#f6d9dc")
    bear("bear_e", 2.70, 1.74, zg, "#d9a441", "#f3dda2", bow="#3f8a5a")
    # rocket, spinning top, ball, ring stacker, toy blocks, pull train
    b.add("Plastic", grp("rocket", [lathe("body", [0, .52, 0], [[.13, -.34], [.19, -.12], [.19, .10], [.13, .28], [0, .44]], "#f4f2ea"), lathe("nose", [0, .86, 0], [[.115, -.05], [.07, .05], [0, .12]], RED),
                                    ball("port", [0, .52, .17], [.17, .17, .09], "#4fa8d8"), cyl("nozzle", [0, .14, 0], .11, .10, "#55606a"),
                                    poly("fin", [(.14, .10), (.34, .02), (.34, .14), (.17, .40)], -.035, .035, RED), poly("fin2", [(-.14, .10), (-.34, .02), (-.34, .14), (-.17, .40)], -.035, .035, RED)], at=P(.20, 1.70, zg)))
    b.add("Plastic", ball("ball", P(1.55, fl+.24, zg+.25), .46, RED), cyl("ball_band", P(1.55, fl+.24, zg+.25), .236, .10, YEL), cyl("ball_dot", P(1.55, fl+.46, zg+.25), .08, .05, BL))
    b.add("Plastic", cyl("stack_base", P(1.22, 1.78, zg), .26, .08, BL), lathe("stack_cone", P(1.22, 2.10, zg), [[.04, -.30], [.03, .28], [0, .30]], "#f4f2ea"))
    for i, (r, c) in enumerate(((.24, RED), (.205, "#e8862c"), (.17, YEL), (.135, "#4f9e5a"), (.10, "#7a5ab0"))):
        b.add("Plastic", torus(f"stack{i}", P(1.22, 1.87+i*.105, zg), r, .06, c))
    b.add("Plastic", lathe("top", P(2.02, 2.02, zg), [[0, -.28], [.05, -.22], [.27, 0], [.24, .07], [.06, .14], [.05, .30], [0, .31]], "#4f9e5a"), torus("top_band", P(2.02, 2.02, zg), .28, .035, YEL))
    def block(n, at, s, c, c2, mark, turn=0, layer="Lumber"):
        k = [box("cube", [0, 0, 0], [s, s, s], c, round=.08), box("frame", [0, 0, s/2], [s*.74, s*.74, .04], c2)]
        z = s/2+.025
        if mark == "disc": k.append(cyl("m", [0, 0, z], s*.24, .04, c, axis="z"))
        elif mark == "tri": k.append(poly("m", [(-s*.27, -s*.2), (s*.27, -s*.2), (0, s*.27)], z-.02, z+.02, c))
        else: k.append(box("m", [0, 0, z], [s*.34, s*.34, .04], c, rotate=[0, 0, 45]))
        k += [box("side", [s/2, 0, 0], [.04, s*.74, s*.74], c2, mirror="x"), box("topf", [0, s/2, 0], [s*.74, .04, s*.74], c2), box("backf", [0, 0, -s/2], [s*.74, s*.74, .04], c2)]
        b.add(layer, grp(n, k, at=P(*at), rotate=[0, turn, 0]))
    block("wb_a", (1.0, fl+.16, zg+.2), .32, RED, CREAM, "disc", 12)
    block("wb_b", (2.10, fl+.16, zg+.2), .32, BL, CREAM, "tri", -10)
    block("wb_c", (2.08, fl+.46, zg+.2), .26, "#4f9e5a", CREAM, "dia", 20)
    b.add("Plastic", grp("train", [box("boiler", [-.1, .17, 0], [.34, .18, .20], RED, round=.4), box("cab", [.14, .22, 0], [.22, .30, .24], BL), box("roof", [.14, .40, 0], [.28, .06, .28], YEL),
                                   cyl("funnel", [-.18, .32, 0], .045, .14, YEL), cyl("wheel", [-.16, .07, .12], .07, .06, "#3a3a40", axis="z"), cyl("wheel_b", [.12, .07, .12], .07, .06, "#3a3a40", axis="z")], at=P(.05, fl, zg+.42)))
    # ---- big toy blocks and a ball stacked on the cornice
    y = 4.62
    block("roof_a", (-.82, y+.50, ZF-.10), 1.0, RED, CREAM, "disc", 8)
    block("roof_b", (.36, y+.50, ZF-.14), 1.0, BL, CREAM, "tri", -6)
    block("roof_c", (-.22, y+1.40, ZF-.12), .84, YEL, CREAM, "dia", 14)
    b.add("Plastic", ball("roof_ball", P(1.45, y+.40, ZF-.05), .80, "#4f9e5a"), cyl("roof_ball_band", P(1.45, y+.40, ZF-.05), .41, .18, CREAM),
          ball("roof_top", P(-1.75, y+.30, ZF-.05), .56, YEL), cyl("roof_top_band", P(-1.75, y+.30, ZF-.05), .287, .12, RED))
    side_back(b, cuts, -HW+.06, HW-.06, ZB, H, frame=BLL, zs=(-.3, -2.1), door_color=RED)
    pavement(b, 2*HW+.5, ZF-.4, ZF+.9)
    pavement(b, 2*HW+.3, ZB-.2, ZF-.4); b.d["Concrete"][-1]["name"] = "pavement_back"
    roof_units(b, H-.34, [(-1.6, -1.9, 1.0, .8), (1.4, -1.5, .7, .6)])
    mats = {"Plaster": "plaster", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": {"material": "wood", "finish": ["painted"]}, "Clear_glass_door": "clear_glass",
            "Clear_glass": "clear_glass", "Plastic": "plastic", "Cloth": "cloth", "Canvas": "canvas", "Steel": "steel", "Steel_roof": "steel"}
    tg = tags("toy_store", ["toy store", "toy shop", "toys"], mats, parts={"door": part}, hollow=("Plaster", "Concrete", "Steel_roof", "Canvas"))
    write(D, "c01", "Toy store: blue shopfront with red corner blocks, yellow sign and striped awning, window of teddy bears, rocket, ring stacker, ball and blocks, red door, giant toy blocks on the cornice.", tg, b.layers())


# ================================================================= observatory
def observatory():
    D = B+"observatory"
    W, WD, GR, GRD, DK, BLUE, ST = "#e8e4d8", "#c9c4b4", "#8d949c", "#5d636b", "#2a2e36", "#56627c", "#cdbfa4"
    b = Bag(); R, Y0, DR = 5.5, 6.1, 5.4
    def turned(n, ang, kids, **k): return grp(n, kids, rotate=[0, ang, 0], **k)
    b.add("Concrete", lathe("plinth", [0, .35, 0], [[6.15, -.35], [6.15, .05], [5.85, .12], [5.75, .35], [0, .351]], ST))
    drum = [cyl("shell", [0, 3.15, 0], R, 5.1, W)]
    for a in range(0, 180, 30):
        drum.append(turned(f"seam{a}", a+15, [box("s", [0, 3.3, 0], [.035, 4.2, 14], WD)], mode="seam", blend=.03))
    cuts = []
    for i, a in enumerate((58, -100, 140)):
        cuts.append(turned(f"wcut{i}", a, [box("h", [0, 3.5, R], [1.1, 1.3, .7], DK)]))
    drum.append(grp("openings", cuts, mode="sub"))
    b.add("Plaster", grp("drum", drum))
    for i, a in enumerate((58, -100, 140)):
        b.add("Steel", turned(f"wframe{i}", a, [grp("ring", [box("o", [0, 3.5, R-.08], [1.24, 1.44, .2], GRD), box("i", [0, 3.5, R], [.92, 1.12, .8], GRD, mode="sub")]),
                                               box("mv", [0, 3.5, R-.14], [.08, 1.14, .1], GRD), box("mh", [0, 3.5, R-.14], [.94, .08, .102], GRD)]))
        b.add("Clear_glass", turned(f"wpane{i}", a, [box("p", [0, 3.5, R-.24], [1.0, 1.2, .06], GLASS)]))
    # ---- ring band and rail under the dome
    b.add("Steel", lathe("band", [0, Y0-.12, 0], [[5.45, -.40], [5.78, -.34], [5.78, .06], [5.60, .12], [5.60, .28], [0, .281]], GR),
          box("bolt", [0, Y0-.26, 0], [.16, .22, .10], GRD, repeat=rad(28, 5.79, "y")))
    b.add("Steel", cyl("deck", [0, Y0+.17, 0], 5.3, .10, DK))
    # ---- dome with its slit
    dome = [ball("out", [0, Y0, 0], 2*DR, W), box("lower", [0, Y0-5, 0], [13, 10.2, 13], W, mode="sub")]
    for i, a in enumerate((20, 50, 80, 110, 140, 170)):
        dome.append(turned(f"mer{i}", a, [box("s", [0, Y0+3.2, 0], [.045, 6.4, 13], WD)], mode="seam", blend=.035))
    dome += [ball("in", [0, Y0, 0], 2*DR-.6, DK, mode="sub"), box("slit", [0, Y0+4.6, 3.3], [3.5, 9.0, 9.0], DK, mode="sub")]
    b.add("Steel_dome", grp("dome", dome))
    for s in (-1, 1):
        x = s*2.05
        b.add("Steel_dome", grp(f"rib{int(s > 0)}", [cyl("o", [x, Y0, 0], 5.42, .66, "#f4f1e8", axis="x", round=.02), cyl("i", [x, Y0, 0], 4.75, 1.2, DK, axis="x", mode="sub"),
                                                     box("keep", [x, Y0+4.0, 2.2], [1.2, 7.8, 8.4], "#f4f1e8", mode="intersect"),
                                                     grp("joints", [box("j", [x, Y0, 0], [.9, .05, 13], GR, rotate=[a, 0, 0]) for a in (-25, -55, -85, 70)], mode="seam", blend=.04)]))
        b.add("Steel", box(f"stop{int(s > 0)}", [x, 9.98, -2.0], [.8, .5, .5], GR, round=.15, rotate=[-52, 0, 0]))
    b.add("Steel_dome", box("cross_bar", [0, 10.32, -2.0], [4.1, .34, .42], GR, rotate=[-40, 0, 0]))
    # ---- telescope on a fork, pointing up and out through the slit
    el = 36; dy, dz = math.sin(math.radians(el)), math.cos(math.radians(el))
    py, pz = 7.7, -.2
    at = lambda t: P(0, py+dy*t, pz+dz*t)
    def seg(n, t0, t1, r, c, **k): return {"name": n, "brush": "cylinder", "from": at(t0), "to": at(t1), "radius": r, "color": c, "round": .06, "blend": 0, **k}
    b.add("Steel_scope", seg("tail", -2.0, -1.2, .80, GRD), seg("tube", -1.4, 4.8, 1.05, "#aeb4bc"), seg("collar", 1.0, 1.5, 1.22, GRD),
          grp("hood", [seg("o", 4.6, 6.6, 1.38, GRD), seg("i", 5.7, 7.2, 1.10, DK, mode="sub")]), seg("lip", 6.35, 6.62, 1.48, GR) if False else grp("lip", [seg("o", 6.30, 6.66, 1.50, GR), seg("i", 6.0, 7.0, 1.10, DK, mode="sub")]),
          seg("finder", 1.2, 4.0, .22, DK) if False else {"name": "finder", "brush": "cylinder", "from": [1.2, py+dy*1.2+.6, pz+dz*1.2-.4], "to": [1.2, py+dy*4.0+.6, pz+dz*4.0-.4], "radius": .2, "color": DK, "blend": 0},
          cyl("finder_arm", [1.0, py+dy*2.4+.5, pz+dz*2.4-.35], .09, .5, GRD, axis="x"))
    n_ = at(5.75)
    b.add("Clear_glass", ball("lens", n_, [2.1, 2.1, .7], "#3f8fd6", rotate=[-el, 0, 0]), ball("glint", P(-.35, n_[1]+.55+dy*.12, n_[2]-.55+dz*.12), [.34, .5, .2], "#d8f0ff", rotate=[-el, 0, 0]))
    b.add("Steel_scope", cyl("axle", [0, py, pz], .36, 3.3, GRD, axis="x"), box("yoke", [1.45, 7.0, pz], [.35, 1.9, .9], GR, round=.2, mirror="x"),
          box("cradle", [0, 6.45, pz], [3.2, .45, 1.3], GR, round=.15), cyl("pier", [0, 6.3, pz], .9, .5, GRD))
    # ---- entrance porch and steps
    b.add("Plaster", grp("porch", [box("o", [0, 2.0, 5.45], [2.2, 2.9, .9], W), box("i", [0, 1.75, 6.0], [1.3, 2.3, .9], DK, mode="sub")]))
    b.add("Concrete", box("hood", [0, 3.58, 5.62], [2.6, .28, 1.0], ST, round=.1), box("hood2", [0, 3.78, 5.52], [2.3, .14, .8], ST),
          box("jamb", [.73, 1.85, 5.93], [.20, 2.5, .18], ST, mirror="x"), box("landing", [0, .36, 6.15], [2.6, .72, 1.0], ST),
          box("step1", [0, .26, 6.80], [2.6, .52, .34], ST), box("step2", [0, .17, 7.12], [2.6, .34, .34], ST), box("step3", [0, .08, 7.44], [2.6, .16, .34], ST))
    b.add("Wood_door", grp("door", [box("leaf", [0, 1.83, 5.62], [1.28, 2.24, .1], BLUE), box("p1", [0, 2.4, 5.68], [.86, .8, .06], "#44506a", mode="sub"), box("p2", [0, 1.3, 5.68], [.86, .8, .06], "#44506a", mode="sub"),
                                    box("plate", [.44, 1.82, 5.69], [.10, .3, .05], "#d9b451"), ball("knob", [.44, 1.85, 5.76], .14, "#d9b451")]))
    mats = {"Plaster": "plaster", "Concrete": "concrete", "Steel": "steel", "Steel_dome": "steel", "Steel_scope": "steel", "Clear_glass": "clear_glass", "Wood_door": {"material": "wood", "finish": ["painted"]}}
    parts = {"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.64, 1.83, 5.62], "axis": [0, 1, 0]},
             "dome": {"layers": ["Steel_dome"], "joint": "spin", "pivot": [0, Y0, 0], "axis": [0, 1, 0]}}
    tg = tags("observatory", ["observatory", "telescope dome", "planetarium"], mats, parts=parts, hollow=("Plaster", "Steel_dome", "Steel", "Steel_scope"), setting=("town",))
    write(D, "c01", "Observatory: round white drum on a stone plinth, grey ring band, hemisphere dome with slit and two raised ribs, great telescope on a fork pointing out with a blue lens, hooded door and steps.", tg, b.layers())


# ================================================================= post office
def post_office():
    D = B+"post_office"
    BR, MORT, ST, STD, BL, BLD, WH = "#b4664a", "#d8bba2", "#e2dac6", "#c2b8a0", "#3d6fae", "#2b5288", "#f2efe4"
    b = Bag(); HW, ZF, ZB = 5.8, 3.0, -3.8
    zc = (ZF+ZB)/2; dp = ZF-ZB
    cuts = shell(b, -HW, HW, ZB, ZF, .1, 8.05, BR, "Brick", roof="#7d8288", coping=None)
    b.add("Brick", box("courses", P(0, 4.0, zc), P(2*HW+.2, .02, dp+.2), MORT, mode="seam", blend=.016, repeat=lin(1, 22, 1, 0, .33, 0)))
    def ringband(n, y, h, out, c=ST):
        b.add("Concrete", grp(n, [box("o", P(0, y, zc), P(2*HW+2*out, h, dp+2*out), c), box("i", P(0, y, zc), P(2*HW-.3, h+.5, dp-.3), c, mode="sub")]))
    ringband("base", .55, .95, .14); ringband("base_cap", 1.08, .14, .20, STD); ringband("string", 4.35, .22, .10)
    ringband("frieze", 6.95, .34, .08, STD); ringband("cornice", 7.22, .24, .28); ringband("cornice_lip", 7.38, .10, .36)
    b.add("Concrete", grp("cap", [box("o", P(0, 8.12, zc), P(2*HW+.18, .18, dp+.18), ST), box("i", P(0, 8.1, zc), P(2*HW-.36, .5, dp-.36), ST, mode="sub")]))
    # quoins
    for i, (x, z) in enumerate(((-HW, ZF), (HW, ZF), (-HW, ZB), (HW, ZB))):
        sx, sz = (1 if x < 0 else -1), (-1 if z > 0 else 1)
        for j, (w, y, n) in enumerate(((.82, 1.42, 10), (.54, 1.71, 9))):
            yy = y+(n-1)*.29
            b.add("Concrete", box(f"quoin{i}_{j}", P(x+sx*(w/2-.07), yy, z+sz*(w/2-.07)), P(w, .25, w), ST, repeat=lin(1, n, 1, 0, .58, 0)))
    # windows
    def upper(turn, x, z, nm):
        window(b, cuts, turn, x, 5.65, z, 1.0, 1.65, frame=BL, sill=ST, bars=2, name=nm, sill_layer="Concrete", frame_layer="Lumber")
    def arched(turn, x, z, nm, w=1.15, h=1.45, y=2.35):
        put = lambda kids, **k: face(nm, x, y, z, turn, kids, **k)
        top = h/2
        cuts.append(put([box("h", [0, 0, 0], P(w, h, .5), DARKIN), cyl("a", P(0, top, 0), w/2, .5, DARKIN, axis="z")]))
        b.add("Lumber", put([grp("ring", [box("o", P(0, 0, -.09), P(w+.02, h, .1), BL), cyl("oa", P(0, top, -.09), w/2+.01, .1, BL, axis="z"),
                                          box("i", P(0, 0, -.09), P(w-.16, h-.14, .5), BL, mode="sub"), cyl("ia", P(0, top, -.09), w/2-.08, .5, BL, axis="z", mode="sub")]),
                             box("mv", P(0, .2, -.1), P(.06, h+.6, .07), BL), box("mh", P(0, top, -.1), P(w-.08, .07, .072), BL), box("mh2", P(0, -.12, -.1), P(w-.08, .06, .068), BL)]))
        b.add("Clear_glass", put([box("p", P(0, 0, -.17), P(w-.06, h, .04), GLASS), cyl("pa", P(0, top, -.17), w/2-.03, .04, GLASS, axis="z"),
                                  box("glint", P(-w*.2, .1, -.142), P(w*.09, h*.6, .008), GLINT, rotate=[0, 0, -28])]))
        b.add("Concrete", put([grp("arch", [cyl("o", P(0, top, .02), w/2+.22, .12, ST, axis="z"), cyl("i", P(0, top, .02), w/2+.02, .5, ST, axis="z", mode="sub"),
                                            box("half", P(0, top+1.2, .02), P(3, 2.4, .5), ST, mode="intersect")]),
                               box("key", P(0, top+w/2+.14, .06), [.24, .36, .14], STD), box("sill", P(0, -h/2-.06, .07), P(w+.36, .14, .24), ST)]))
    for i, x in enumerate((-4.2, -2.3, 0, 2.3, 4.2)): upper(0, x, ZF, f"uf{i}")
    for i, x in enumerate((-4.2, -2.35, 2.35, 4.2)): arched(0, x, ZF, f"lf{i}", w=1.05)
    for i, x in enumerate((-3.9, -1.3, 1.3, 3.9)):
        upper(180, x, ZB, f"ub{i}"); arched(180, x, ZB, f"lb{i}")
    for i, z in enumerate((1.3, -.4, -2.1)):
        upper(90, HW, z, f"ur{i}"); upper(-90, -HW, z, f"ul{i}"); arched(90, HW, z, f"lr{i}", w=.95); arched(-90, -HW, z, f"ll{i}", w=.95)
    # ---- entrance porch
    cuts.append(box("door_hole", P(0, 2.25, ZF), [1.9, 2.3, .7], DARKIN))
    cuts.append(cyl("fan_hole", P(0, 3.40, ZF), .95, .7, DARKIN, axis="z"))
    b.add("Concrete", grp("porch", [box("o", P(0, 2.85, ZF+.18), [2.85, 3.5, .5], ST), box("i", P(0, 2.2, ZF+.2), [1.9, 2.4, 1.2], STD, mode="sub"),
                                    cyl("ia", P(0, 3.40, ZF+.2), .95, 1.2, STD, axis="z", mode="sub"), box("panel", P(1.20, 2.6, ZF+.45), [.20, 2.3, .06], STD, mode="sub"),
                                    box("panel_l", P(-1.20, 2.6, ZF+.45), [.20, 2.3, .06], STD, mode="sub")]),
          box("pil_base", P(1.20, 1.2, ZF+.36), [.52, .5, .36], ST, mirror="x"), box("pil_cap", P(1.20, 4.45, ZF+.36), [.54, .18, .36], STD, mirror="x"),
          box("entab", P(0, 4.75, ZF+.25), [3.15, .36, .66], ST), box("entab_lip", P(0, 4.98, ZF+.30), [3.4, .12, .80], ST),
          box("keystone", P(0, 4.40, ZF+.46), [.34, .50, .16], STD))
    part_l = {"layers": ["Wood_door"], "joint": "hinge", "pivot": [-.95, 2.2, 2.92], "axis": [0, 1, 0]}
    part_r = {"layers": ["Wood_door_r"], "joint": "hinge", "pivot": [.95, 2.2, 2.92], "axis": [0, 1, 0]}
    for s, lay in ((-1, "Wood_door"), (1, "Wood_door_r")):
        x = s*.47
        b.add(lay, grp(f"leaf{int(s > 0)}", [box("slab", P(x, 2.2, ZF-.08), [.93, 2.3, .1], BL), box("g1", P(x, 2.65, ZF-.02), [.64, 1.1, .06], BLD, mode="sub"),
                                             box("g2", P(x, 1.55, ZF-.02), [.64, .65, .06], BLD, mode="sub"), box("field", P(x, 1.55, ZF-.045), [.40, .40, .03], BL),
                                             box("glaz", P(x, 2.65, ZF-.04), [.54, .98, .02], "#86aacc"), box("bar", P(x, 2.65, ZF-.025), [.56, .05, .02], BL), box("barv", P(x, 2.65, ZF-.025), [.05, 1.0, .022], BL),
                                             box("handle", P(s*.10, 2.0, ZF-.0), [.07, .4, .07], "#d9b451")]))
    b.add("Lumber", box("transom", P(0, 3.42, ZF-.03), [1.92, .12, .16], BLD),
          grp("fan", [cyl("o", P(0, 3.45, ZF-.08), .96, .1, BL, axis="z"), cyl("i", P(0, 3.45, ZF-.08), .82, .5, BL, axis="z", mode="sub"), box("half", P(0, 4.45, ZF-.08), [2.4, 2.0, .5], BL, mode="intersect")]),
          box("spoke", P(0, 3.83, ZF-.08), [.06, .78, .08], BL), box("spoke_l", P(-.27, 3.71, ZF-.08), [.06, .76, .07], BL, rotate=[0, 0, 45]), box("spoke_r", P(.27, 3.71, ZF-.08), [.06, .76, .072], BL, rotate=[0, 0, -45]))
    b.add("Clear_glass", grp("fanpane", [cyl("o", P(0, 3.45, ZF-.16), .94, .04, GLASS, axis="z"), box("half", P(0, 4.45, ZF-.16), [2.4, 2.0, .5], GLASS, mode="intersect")]))
    # ---- steps with cheek walls
    for i in range(5):
        h = 1.05-.21*i
        b.add("Concrete", box(f"step{i}", P(0, h/2, ZF+.62+.34*i), P(2.6, h, .42), ST if i % 2 == 0 else STD))
    for s in (-1, 1):
        n = int(s > 0)
        b.add("Concrete", poly(f"cheek{n}", [(0, 0), (1.9, 0), (1.9, .55), (.5, 1.35), (0, 1.35)], -.17, .17, ST, at=P(s*1.48, 0, ZF+.1), rotate=[0, -90, 0]),
              box(f"newel{n}", P(s*1.48, .42, ZF+2.12), [.46, .84, .42], ST), ball(f"newel_ball{n}", P(s*1.48, 1.0, ZF+2.12), .34, STD))
        b.add("Steel", box(f"lamp_arm{n}", P(s*1.2, 3.35, ZF+.55), [.08, .08, .3], "#3b4046"))
        b.add("Lamp", box(f"lamp{n}", P(s*1.2, 3.25, ZF+.76), [.24, .38, .24], "#f8e3a0", round=.2))
        b.add("Steel", box(f"lamp_cap{n}", P(s*1.2, 3.49, ZF+.76), [.32, .10, .32], "#3b4046"))
    # ---- crest with an envelope
    b.add("Concrete", box("crest", P(0, 8.55, ZF-.05), [2.8, .75, .34], ST), cyl("crest_top", P(0, 8.85, ZF-.05), .78, .34, ST, axis="z"),
          box("crest_foot", P(0, 8.28, ZF-.05), [3.2, .22, .42], STD), box("crest_wing", P(1.45, 8.45, ZF-.05), [.34, .44, .40], STD, mirror="x"))
    ez = ZF+.15
    b.add("Lumber", box("envelope", P(0, 8.78, ez), [1.20, .76, .1], BL), box("letter", P(0, 8.78, ez+.04), [1.04, .60, .06], WH),
          box("flap_l", P(-.25, 8.90, ez+.075), [.62, .055, .03], BLD, rotate=[0, 0, -31]), box("flap_r", P(.25, 8.90, ez+.075), [.62, .055, .032], BLD, rotate=[0, 0, 31]))
    # ---- mail box on the pavement
    mx, mz = 3.6, ZF+1.5
    b.add("Steel", cyl("foot", P(mx, .24, mz), .38, .22, "#2b3440"), cyl("pillar", P(mx, .95, mz), .33, 1.3, BL), cyl("collar", P(mx, 1.62, mz), .39, .12, BLD),
          lathe("cap", P(mx, 1.82, mz), [[.40, -.15], [.36, -.02], [.22, .09], [0, .14]], BL), ball("cap_knob", P(mx, 1.98, mz), .14, BLD),
          box("slot_hood", P(mx, 1.38, mz+.33), [.36, .08, .10], BLD), box("slot", P(mx, 1.30, mz+.32), [.30, .05, .06], "#14181e"), box("plate", P(mx, .95, mz+.32), [.28, .34, .05], WH))
    for x in (-3.9, -2.4):
        b.add("Terracotta", lathe("planter%d" % int(-x), P(x, .38, mz-.55), [[.24, -.24], [.36, .24], [0, .241]], "#c4a077"))
        b.add("Moss", ball("shrub%d" % int(-x), P(x, .90, mz-.55), [.74, .70, .74], "#5c7f3f"))
    side = [cuts]
    pavement(b, 2*HW+.9, ZF-.3, ZF+2.5)
    b.d["Concrete"][-1]["name"] = "pavement_front"
    pavement(b, 2*HW+.7, ZB-.45, ZF-.3, h=.12)
    b.d["Concrete"][-1]["name"] = "pavement_back"
    roof_units(b, 7.72, [(-3.0, -1.6, 1.3, 1.0), (2.6, -.4, .9, .8)])
    mats = {"Brick": "brick", "Concrete": "concrete", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Wood_door": {"material": "wood", "finish": ["painted"]},
            "Wood_door_r": {"material": "wood", "finish": ["painted"]}, "Clear_glass": "clear_glass", "Steel": "steel", "Steel_roof": "steel", "Lamp": "lamp", "Terracotta": "terracotta", "Moss": "moss"}
    tg = tags("post_office", ["post office", "mail office", "postal building"], mats, parts={"door_left": part_l, "door_right": part_r}, hollow=("Brick", "Concrete", "Steel_roof", "Steel"), setting=("town",))
    write(D, "c01", "Post office: two-storey brick block with stone quoins, base, string course and cornice, stone porch with blue double door and fanlight up five steps, arched lower windows, envelope crest, blue mail box.", tg, b.layers())


# ================================================================= power plant
def power_plant():
    D = B+"power_plant"
    CO, COD, BR, BRD, MORT, RED, WH, ST, STD, RF, DK, FR = "#cbc5b3", "#a9a392", "#a4563a", "#7e3f2b", "#c49a82", "#bf4a38", "#eee9dc", "#a7adb3", "#6c737b", "#7a8086", "#333a42", "#565d66"
    b = Bag()
    b.add("Concrete", box("ground", [0, .35, 0], [56, .7, 40], "#a8a398"),
          box("joints", [0, .7, 0], [.1, .14, 42], "#8b877d", mode="sub", repeat=lin(7, 1, 1, 7, 0, 0)), box("joints_z", [0, .7, 0], [58, .14, .1], "#8b877d", mode="sub", repeat=lin(1, 1, 5, 0, 0, 7)))
    # ---- cooling tower: a waisted shell on slanted legs, open at the top
    cx, cz, y0 = -15.0, -3.0, .6
    outer = [[11.0, 1.6], [9.6, 6], [8.0, 12], [7.1, 17], [6.9, 21], [7.3, 25], [7.9, 28.5]]
    inner = [[r-.55, y] for r, y in outer]
    inner[0] = [10.45, 1.4]; inner[-1] = [7.35, 29.5]
    b.add("Concrete_tower", grp("tower", [lathe("shell", [0, 0, 0], [[11.0, 1.55]]+outer[1:]+[[0, 28.51]], CO), lathe("hole", [0, 0, 0], inner, "#6f6a5e", mode="sub"),
                                          cyl("floor_cut", [0, 1.5, 0], 10.4, 1.0, "#6f6a5e", mode="sub")], at=[cx, y0, cz]))
    b.add("Concrete_tower", lathe("lip", [cx, y0+28.4, cz], [[8.2, -.35], [8.25, .2], [0, .201]], COD) if False else grp("lip", [cyl("o", [0, 0, 0], 8.25, .6, COD), cyl("i", [0, 0, 0], 7.3, 1.2, "#6f6a5e", mode="sub")], at=[cx, y0+28.5, cz]),
          grp("foot", [cyl("o", [0, 0, 0], 11.3, .5, COD), cyl("i", [0, 0, 0], 10.3, 1.0, COD, mode="sub")], at=[cx, y0+1.6, cz]),
          grp("legs", [rod("leg_a", (0, -1.55, 11.2), (1.5, .15, 10.75), .3, COD), rod("leg_b", (0, -1.55, 11.2), (-1.5, .15, 10.75), .3, COD)], at=[cx, y0+1.6, cz], repeat=rad(16, 0, "y")),
          grp("basin", [cyl("o", [0, 0, 0], 11.9, .5, COD), cyl("i", [0, 0, 0], 11.3, 1.0, COD, mode="sub")], at=[cx, y0+.3, cz]))
    # ---- boiler hall in brick
    hx, hz, HW, HD, HH = 8.0, -4.0, 9.0, 7.5, 13.0
    top = .7+HH
    cuts = []
    def tall(turn, x, y, z, w, h, nm):
        put = lambda kids: face(nm, x, y, z, turn, kids)
        cuts.append(put([box("h", [0, 0, 0], [w, h, .9], DK)]))
        b.add("Steel_frame", put([grp("ring", [box("o", [0, 0, -.2], [w+.04, h+.04, .3], FR), box("i", [0, 0, 0], [w-.36, h-.36, 1.2], FR, mode="sub")]),
                                  box("mv", [0, 0, -.24], [.14, h-.3, .16], FR), box("mh", [0, h*.18, -.24], [w-.3, .14, .162], FR), box("mh2", [0, -h*.18, -.24], [w-.3, .14, .158], FR)]))
        b.add("Clear_glass", put([box("p", [0, 0, -.38], [w-.2, h-.2, .08], GLASS), box("glint", [-w*.2, 0, -.33], [w*.1, h*.6, .02], GLINT, rotate=[0, 0, -20])]))
        b.add("Concrete", put([box("sill", [0, -h/2-.14, .1], [w+.4, .28, .5], COD), box("lintel", [0, h/2+.18, .08], [w+.4, .36, .36], COD)]))
    zf, zb = hz+HD, hz-HD
    for i, x in enumerate((-6.3, -2.1, 2.1, 6.3)):
        tall(0, hx+x, 8.6, zf, 2.2, 6.0, f"wf{i}"); tall(180, hx+x, 7.4, zb, 2.2, 8.0, f"wb{i}")
    for i, z in enumerate((-4.2, 0, 4.2)):
        tall(90, hx+HW, 8.0, hz+z, 2.2, 7.0, f"wr{i}"); tall(-90, hx-HW, 8.0, hz+z, 2.2, 7.0, f"wl{i}")
    b.add("Brick", grp("hall", [box("block", [hx, .7+HH/2-.05, hz], [2*HW, HH+.1, 2*HD], BR), box("well", [hx, top, hz], [2*HW-.9, 1.6, 2*HD-.9], RF, mode="sub"), grp("openings", cuts, mode="sub")]),
          box("courses", [hx, 7.2, hz], [2*HW+.6, .05, 2*HD+.6], BRD, mode="seam", blend=.05, repeat=lin(1, 16, 1, 0, .75, 0)),
          box("pilaster_f", [hx, 7.2, zf+.12], [.8, 13.0, .34], BRD, repeat=lin(5, 1, 1, 4.2, 0, 0)), box("pilaster_b", [hx, 7.2, zb-.12], [.8, 13.0, .34], BRD, repeat=lin(5, 1, 1, 4.2, 0, 0)),
          box("pil_side", [hx+HW+.12, 7.2, hz], [.34, 13.0, .8], BRD, repeat=lin(1, 1, 4, 0, 0, 4.2)), box("pil_side_l", [hx-HW-.12, 7.2, hz], [.34, 13.0, .8], BRD, repeat=lin(1, 1, 4, 0, 0, 4.2)))
    def rect(n, x0, x1, z0, z1, y, h, out, c, lay="Concrete"):
        b.add(lay, grp(n, [box("o", [(x0+x1)/2, y, (z0+z1)/2], [x1-x0+2*out, h, z1-z0+2*out], c), box("i", [(x0+x1)/2, y, (z0+z1)/2], [x1-x0-.9, h+1, z1-z0-.9], c, mode="sub")]))
    rect("cornice", hx-HW, hx+HW, zb, zf, top-.1, .55, .45, COD)
    rect("plinthband", hx-HW, hx+HW, zb, zf, 1.3, 1.2, .25, COD)
    # roof rail and roof plant
    for n_, z in (("f", zf-.6), ("b", zb+.6)):
        b.add("Steel", box(f"rail_{n_}", [hx, top+1.3, z], [2*HW-1.0, .14, .14], STD), box(f"rail2_{n_}", [hx, top+.7, z], [2*HW-1.0, .1, .1], STD),
              box(f"post_{n_}", [hx, top+.55, z], [.14, 1.6, .14], STD, repeat=lin(10, 1, 1, 1.87, 0, 0)))
    for n_, x in (("l", hx-HW+.6), ("r", hx+HW-.6)):
        b.add("Steel", box(f"rail_{n_}", [x, top+1.3, hz], [.14, .14, 2*HD-1.0], STD), box(f"rail2_{n_}", [x, top+.7, hz], [.1, .1, 2*HD-1.0], STD),
              box(f"post_{n_}", [x, top+.55, hz], [.14, 1.6, .14], STD, repeat=lin(1, 1, 7, 0, 0, 2.3)))
    ry = top-.8
    b.add("Steel", box("plant", [hx-3.5, ry+1.2, hz+2.0], [7.0, 2.4, 4.0], ST, round=.04), box("plant_louvre", [hx-3.5, ry+1.2, hz+4.0], [6.0, .14, .2], DK, mode="sub", repeat=lin(1, 4, 1, 0, .42, 0)),
          box("plant_lid", [hx-3.5, ry+2.5, hz+2.0], [7.3, .22, 4.3], STD), cyl("drum", [hx-4.0, ry+1.0, hz-3.6], 1.1, 6.0, ST, axis="x", round=.2),
          box("drum_saddle", [hx-4.0, ry+.3, hz-3.6], [.5, .8, 2.0], STD, repeat=lin(2, 1, 1, 3.6, 0, 0)),
          cyl("vent", [hx-7.2, ry+2.6, hz-.8], .22, 5.2, STD, repeat=lin(3, 1, 1, .7, 0, 0)), box("vent_tie", [hx-6.5, ry+4.4, hz-.8], [1.8, .2, .2], STD))
    # ---- two striped chimneys rising through the roof
    sockets = {"steam": {"for": "steam", "at": [cx, y0+28.8, cz], "size": 14.0}}
    for i, (x, z, H) in enumerate(((hx+1.6, hz-1.0, 31.0), (hx+6.0, hz-2.6, 29.0))):
        y = ry; k = 0
        b.add("Concrete", box(f"chim_base{i}", [x, ry+1.0, z], [3.6, 2.0, 3.6], COD, round=.05))
        hsec = (H-(ry+2.0))/7.0
        y = ry+2.0
        for j in range(7):
            r = 1.35-.05*j
            b.add("Brick_chimney", cyl(f"ch{i}_{j}", [x, y+hsec/2, z], r, hsec+.02, RED if j % 2 == 0 else WH))
            y += hsec
        b.add("Steel", grp(f"crown{i}", [cyl("o", [0, 0, 0], 1.24, .6, DK), cyl("i", [0, 0, 0], .8, 1.4, "#15181c", mode="sub")], at=[x, y-.1, z]),
              grp(f"walk{i}", [cyl("o", [0, 0, 0], 1.75, .18, STD), cyl("i", [0, 0, 0], 1.0, .6, STD, mode="sub")], at=[x, y-1.8, z]))
        b.add("Brick_chimney", cyl(f"flue{i}", [x, y-1.0, z], .9, 1.8, "#2a2220", mode="sub"))
        sockets[f"smoke_{i+1}"] = {"for": "smoke", "at": [r4(x), r4(y+.2), r4(z)], "size": 1.6}
    # ---- front sheds with pitched tin roofs
    def shed(n, x, z, w, d, h, c=BR):
        b.add("Brick", grp(f"{n}_walls", [box("block", [x, .7+h/2, z], [w, h, d], c), box("door_hole", [x, .7+1.3, z+d/2], [w*.42, 2.6, .6], DK, mode="sub")]),
              box(f"{n}_ribs", [x, .7+h/2, z], [.08, h+.2, d+.2], BRD, mode="seam", blend=.05, repeat=lin(max(2, int(w/1.0)), 1, 1, w/max(2, int(w/1.0)), 0, 0)))
        b.add("Steel_door", box(f"{n}_door", [x, 1.98, z+d/2-.22], [w*.42+.04, 2.58, .14], FR), box(f"{n}_slats", [x, 2.0, z+d/2-.14], [w*.42, .06, .06], DK, repeat=lin(1, 6, 1, 0, .4, 0)))
        b.add("Steel_roof", box(f"{n}_roof", [x, .7+h+.22, z+.1], [w+.5, .28, d+.8], STD, rotate=[7, 0, 0]),
              grp(f"{n}_ribs_r", [box("r", [0, .2, 0], [.14, .14, d+.8], "#5c636b", repeat=lin(int(w/.9), 1, 1, .9, 0, 0))], at=[x, .7+h+.22, z+.1], rotate=[7, 0, 0]))
    for i, x in enumerate((1.6, 5.4, 9.2)):
        shed(f"shed{i}", x, zf+2.6, 3.5, 5.0, 4.2)
    shed("shed_r", 15.5, zf+1.0, 6.0, 4.6, 5.4, "#96503a")
    # steps to the middle shed, roof boxes, bins and drums
    for i in range(3):
        b.add("Concrete", box(f"step{i}", [5.4, .7+.14*(3-i), zf+5.4+.5*i], [2.6, .28*(3-i), .55], COD))
    b.add("Steel", cyl("bin", [12.3, 1.6, zf+4.2], .75, 1.9, FR, round=.1), cyl("bin_lid", [12.3, 2.6, zf+4.2], .82, .18, DK),
          cyl("drum1", [-1.6, 1.45, zf+5.0], .55, 1.5, "#4f6f8f", round=.08), cyl("drum2", [-2.9, 1.45, zf+5.3], .55, 1.5, "#8a5a3a", round=.08),
          box("hatch", [14.0, .75, zf+6.0], [1.4, .14, 1.4], STD, repeat=lin(3, 1, 1, 2.2, 0, 0)))
    # ---- two big elbow pipes from the hall's right wall into the ground
    for i, (z, r, out, yy) in enumerate(((hz+2.2, 1.05, 22.4, 10.2), (hz-1.6, 1.05, 24.8, 11.6))):
        x0 = hx+HW
        b.add("Steel_pipe", rod(f"pipe_h{i}", (x0-.3, yy, z), (out-1.6, yy, z), r, ST, .05), spl(f"elbow{i}", [(out-1.6, yy, z, r), (out-.47, yy-.47, z, r), (out, yy-1.6, z, r)], ST),
              rod(f"pipe_v{i}", (out, yy-1.6, z), (out, .6, z), r, ST, .05))
        for j, yf in enumerate((2.2, 5.2, yy-2.0)):
            b.add("Steel_pipe", cyl(f"flange{i}_{j}", [out, yf, z], r+.18, .28, STD))
        b.add("Steel_pipe", cyl(f"flange_w{i}", [x0+.25, yy, z], r+.2, .3, STD, axis="x"), cyl(f"flange_e{i}", [out-1.7, yy, z], r+.18, .28, STD, axis="x"))
    # ---- fence round the tower side
    def fence(n, a, c_, cnt):
        ax, az = a; bx, bz = c_
        mx, mz = (ax+bx)/2, (az+bz)/2; L_ = math.hypot(bx-ax, bz-az); ang = math.degrees(math.atan2(-(bz-az), bx-ax))
        b.add("Steel_fence", grp(n, [box("top", [0, 1.7, 0], [L_, .16, .16], FR), box("low", [0, .6, 0], [L_, .14, .14], FR), box("post", [0, 1.0, 0], [.18, 2.0, .18], FR, repeat=lin(cnt, 1, 1, L_/cnt, 0, 0)),
                                    box("end", [L_/2, 1.0, 0], [.3, 2.2, .3], DK, mirror="x")], at=[mx, .6, mz], rotate=[0, ang, 0]))
    fence("fence_front", (-27.2, 13.0), (-5.0, 13.0), 20); fence("fence_left", (-27.2, 13.0), (-27.2, -18.5), 28); fence("fence_back", (-27.2, -18.5), (-2.0, -18.5), 22)
    # transformer yard at the back right
    for i, x in enumerate((16.0, 21.0)):
        b.add("Steel", box(f"trafo{i}", [x, 2.2, -15.0], [3.0, 3.0, 2.6], "#7f8b86", round=.08), box(f"fins{i}", [x, 2.0, -13.55], [.16, 2.4, .5], "#68736f", repeat=lin(7, 1, 1, .4, 0, 0)),
              cyl(f"bush{i}", [x, 4.3, -15.0], .2, 1.4, DK, repeat=lin(3, 1, 1, .8, 0, 0)), cyl(f"insul{i}", [x, 4.4, -15.0], .36, .14, "#d8d2c0", repeat=lin(3, 1, 1, .8, 0, 0)))
    mats = {"Concrete": "concrete", "Concrete_tower": "concrete", "Brick": "brick", "Brick_chimney": "brick", "Clear_glass": "clear_glass", "Steel_frame": "steel", "Steel": "steel",
            "Steel_door": "steel", "Steel_roof": "steel", "Steel_pipe": "steel", "Steel_fence": "iron"}
    tg = tags("power_plant", ["power plant", "power station", "cooling tower", "factory"], mats, sockets=sockets,
              hollow=("Concrete_tower", "Brick", "Brick_chimney", "Steel", "Steel_pipe", "Steel_door"), setting=("town",))
    write(D, "c01", "Power plant: waisted concrete cooling tower on slanted legs, brick boiler hall with tall windows and two striped chimneys, three tin-roofed sheds, elbow pipes, fence and transformers on one ground slab.", tg, b.layers())


# ================================================================= roller coaster
def roller_coaster():
    D = B+"roller_coaster"
    TR, TRD, SUP, WOOD, WOODD, OR, ORD, NAVY, YEL = "#c9ced6", "#8e96a2", "#5d6878", "#b98a52", "#8f6434", "#f29a22", "#c46a10", "#27324a", "#ffd23c"
    RED = "#d2483a"
    b = Bag()
    def smooth(e): return e*e*(3-2*e)
    def line(p0, p1, n, ease=True):
        return [(p0[0]+(p1[0]-p0[0])*i/n, p0[1]+(p1[1]-p0[1])*(smooth(i/n) if ease else i/n), p0[2]+(p1[2]-p0[2])*i/n) for i in range(n+1)]
    def turn(cx, z0, z1, y0, y1, d, n):
        r = (z1-z0)/2; zm = (z0+z1)/2
        return [(cx+d*abs(r)*math.sin(math.pi*i/n), y0+(y1-y0)*smooth(i/n), zm-r*math.cos(math.pi*i/n)) for i in range(n+1)]
    pieces = []
    pieces.append(("station", line((-13, 3.0, 11), (15, 3.0, 11), 3)))
    pieces.append(("turn_a", turn(15, 11, -9, 3.0, 3.6, 1, 10)[:]))           # front to back, right end
    pieces.append(("lift", [(15, 3.6, -9), (11, 4.2, -9), (6, 6.8, -9), (-4, 13.0, -9), (-13, 18.6, -9), (-16, 19.6, -9)]))
    pieces.append(("turn_top", turn(-16, -9, -2.5, 19.6, 18.6, -1, 8)))
    loopx, R = 0.0, 6.4
    pieces.append(("drop", [(-16, 18.6, -2.5), (-13.5, 17.2, -2.7), (-9, 7.0, -3.0), (-6.5, 3.0, -3.2), (-4, 2.2, -3.4)]))
    lp = []
    N = 20
    for i in range(N+1):
        t = 2*math.pi*i/N
        x = -4+8*i/N + R*math.sin(t)*(1-.10*(1-math.cos(t))/2)
        lp.append((x, 2.2+R*.95*(1-math.cos(t)), -3.4+3.2*i/N))
    pieces.append(("loop", lp))
    pieces.append(("out", [(4, 2.2, -.2), (8, 2.6, -.2), (13, 6.4, -.2), (17, 5.0, -.2)]))
    pieces.append(("turn_b", turn(17, -.2, 4.8, 5.0, 5.0, 1, 6)))
    pieces.append(("hills", [(17, 5.0, 4.8), (12, 3.4, 4.8), (6, 7.6, 4.8), (0, 3.0, 4.8), (-6, 6.4, 4.8), (-12, 3.2, 4.8), (-17, 3.0, 4.8)]))
    pieces.append(("turn_c", turn(-17, 4.8, 11, 3.0, 3.0, -1, 7)[:]))
    pieces.append(("back_in", [(-17, 3.0, 11), (-15, 3.0, 11), (-13, 3.0, 11)]))
    def norm(v):
        l = math.sqrt(sum(c*c for c in v)) or 1
        return tuple(c/l for c in v)
    W = .85
    ties = []
    for nm, pts in pieces:
        sides, downs = [], []
        for i, p in enumerate(pts):
            a, c = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]
            t = norm(tuple(c[k]-a[k] for k in range(3)))
            if nm == "loop": sd = (0, 0, -1)
            else:
                sd = norm((-t[2], 0, t[0]))
            sides.append(sd)
            # down = toward the underside of the track (away from the riders)
            dn = (sd[1]*t[2]-sd[2]*t[1], sd[2]*t[0]-sd[0]*t[2], sd[0]*t[1]-sd[1]*t[0])
            if nm != "loop" and dn[1] > 0: dn = tuple(-c for c in dn)
            if nm == "loop":
                dn = (t[1], -t[0], 0) if True else dn
                if i == 0 or i == len(pts)-1: dn = (0, -1, 0)
                elif t[0] < 0: pass
            downs.append(norm(dn))
        # loop: travelling +x at the bottom, the underside points out of the circle
        rails = [[tuple(p[k]+s*W*sides[i][k] for k in range(3)) for i, p in enumerate(pts)] for s in (-1, 1)]
        spine = [tuple(p[k]+.75*downs[i][k] for k in range(3)) for i, p in enumerate(pts)]
        for j, r in enumerate(rails):
            b.add("Steel_track", spl(f"rail_{nm}_{j}", [(*q, .2) for q in r], TR))
        b.add("Steel_track", spl(f"spine_{nm}", [(*q, .38) for q in spine], RED))
        # ties every ~1.3 m along the piece
        acc = .6
        for i in range(len(pts)-1):
            p, q = pts[i], pts[i+1]; l = math.dist(p, q)
            while acc < l:
                f = acc/l
                mix = lambda u: tuple(u[i][k]*(1-f)+u[i+1][k]*f for k in range(3))
                c, sd, dn = mix(pts), norm(mix(sides)), norm(mix(downs))
                sp = tuple(c[k]+.75*dn[k] for k in range(3))
                ties.append((c, sd, sp))
                acc += 1.45
            acc -= l
    for i, (c, sd, sp) in enumerate(ties):
        a = tuple(c[k]-(W+.05)*sd[k] for k in range(3)); z = tuple(c[k]+(W+.05)*sd[k] for k in range(3))
        b.add("Steel_track", rod(f"tie{i}", a, z, .11, TRD))
        b.add("Steel_track", rod(f"web{i}", sp, c, .13, TRD))
    # ---- supports
    pads = []
    def post(n, x, y, z, lay="Steel", r=.34, c=SUP):
        b.add(lay, rod(n, (x, .2, z), (x, y, z), r, c, .1)); pads.append((x, z))
    def aframe(n, x, y, z, spread, r=.3):
        for j, s in enumerate((-1, 1)):
            b.add("Steel", rod(f"{n}_{j}", (x, .2, z+s*spread), (x, y, z+s*.25), r, SUP, .1)); pads.append((x, z+s*spread))
    # lift hill: a wooden trestle
    def lift_y(x):
        pts = pieces[2][1]
        for (x0, y0, _), (x1, y1, _) in zip(pts, pts[1:]):
            if x1 <= x <= x0: return y0+(y1-y0)*(x0-x)/(x0-x1)
        return pts[-1][1]
    xs = [11.5, 8, 4.5, 1, -2.5, -6, -9.5, -13, -16]
    for i, x in enumerate(xs):
        y = lift_y(x)-.75
        for j, s in enumerate((-1, 1)):
            b.add("Lumber", rod(f"bent{i}_{j}", (x, .2, -9+s*(1.0+y*.09)), (x, y, -9+s*.6), .26, WOOD, .05)); pads.append((x, -9+s*(1.0+y*.09)))
        b.add("Lumber", box(f"cap{i}", P(x, y-.1, -9), [.45, .4, 2.2], WOODD))
        for k in range(1, int(y/4)+1):
            h = k*4.0
            if h < y-1.0:
                half = (1.0+y*.09)-(.4+y*.09)*(h-.2)/(y-.2)
                b.add("Lumber", box(f"girt{i}_{k}", P(x, h, -9), P(.3, .3, 2*half+.3), WOODD))
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, s in enumerate((-1, 1)):
            h0, h1 = lift_y(x0)-.75, lift_y(x1)-.75
            off = lambda y_, h: -9+s*((1.0+(h+.75-.75)*.09)-(.4+h*.09)*(y_-.2)/(h-.2))
            for k in range(int(h0/4)+1):
                ya, yb = max(k*4.0, .4), min(k*4.0+4.0, h0-.1)
                if yb-ya < 1.5: continue
                b.add("Lumber", rod(f"brace{i}_{j}_{k}", (x0, ya, off(ya, h0)), (x1, min(yb, h1-.1), off(min(yb, h1-.1), h1)), .2, WOOD, 0))
    # other supports: steel
    for i, (x, y, z) in enumerate(((-13.5, 15.6, -2.7), (-9.6, 6.6, -3.0), (15, 2.0, -9), (20, 2.1, -6.5), (25, 2.4, 1), (20, 2.2, 8.5),
                                   (-20, 18.6, -5.75), (13, 5.4, -.2), (19.5, 4.2, 2.3), (6, 6.8, 4.8), (-6, 5.6, 4.8),
                                   (12, 2.6, 4.8), (0, 2.2, 4.8), (-12, 2.4, 4.8), (-20.1, 2.2, 7.9))):
        near = min(ties, key=lambda t: math.hypot(t[2][0]-x, t[2][2]-z)+abs(t[2][1]-y)*.3)[2]
        post(f"post{i}", r4(near[0]), r4(near[1]), r4(near[2]))
    for i, x in enumerate((-10, -2, 6, 13)):
        post(f"st_post{i}", x, 2.2, 11)
    # loop supports: two tall legs leaning in to the crown of the loop, and two at its sides
    top = 2.2+R*.95*2+.75
    for j, z in enumerate((-6.6, 3.0)):
        b.add("Steel", rod(f"loop_leg{j}", (0, .2, z), (0, top, -1.8+(z+1.8)*.12), .36, SUP, .1)); pads.append((0, z))
    b.add("Steel", rod("loop_head", (0, top-.15, -2.5), (0, top-.15, -1.1), .36, SUP, .2), rod("loop_tie", (0, 8.5, -4.45), (0, 8.5, .9), .2, SUP))
    for j, (x, z) in enumerate(((-7.0, -1.9), (7.0, -1.6))):
        pass
    aframe("turn_top_frame", -18.2, 17.6, -5.75, 3.4)
    for i, (x, z) in enumerate(sorted(set((round(x, 2), round(z, 2)) for x, z in pads))):
        b.add("Concrete", box(f"pad{i}", P(x, .2, z), [1.1, .4, 1.1], "#b7b2a6", round=.08))
    # ---- station: deck, rails, roof
    b.add("Lumber", box("deck", P(1, 1.95, 13.1), [23, .35, 2.4], WOOD), box("deck_gaps", P(1, 2.13, 13.1), [.05, .1, 2.5], WOODD, mode="sub", repeat=lin(20, 1, 1, 1.1, 0, 0)),
          box("deck_beam", P(1, 1.65, 13.1), [23.1, .3, 2.0], WOODD), box("deck_post", P(1, 1.0, 14.0), [.35, 1.6, .35], WOODD, repeat=lin(9, 1, 1, 2.8, 0, 0)),
          box("deck_post_in", P(1, 1.0, 12.3), [.35, 1.6, .35], WOODD, repeat=lin(9, 1, 1, 2.8, 0, 0)),
          box("fence_top", P(1, 3.25, 14.2), [22.6, .2, .2], RED), box("fence_bar", P(1, 2.65, 14.2), [.18, 1.2, .18], RED, repeat=lin(21, 1, 1, 1.12, 0, 0)))
    for i in range(6):
        b.add("Lumber", box(f"stair{i}", P(13.0+.5*i, (2.1-.35*i)/2, 13.3), P(.55, 2.1-.35*i, 1.8), WOOD if i % 2 else WOODD))
    b.add("Steel", cyl("roof_post", P(1, 4.45, 14.1), .16, 4.8, "#eee9dc", repeat=lin(4, 1, 1, 6.6, 0, 0)), cyl("roof_post_b", P(1, 3.55, 9.3), .16, 6.7, "#eee9dc", repeat=lin(4, 1, 1, 6.6, 0, 0)))
    b.add("Steel", box("eave_f", P(1, 6.85, 14.1), [21, .25, .3], TRD), box("eave_b", P(1, 6.85, 9.3), [21, .25, .3], TRD))
    for i in range(14):
        x = -9.4+1.6*i
        for j, (z, a) in enumerate(((13.1, 17), (10.3, -17))):
            b.add("Canvas", box(f"roof{i}_{j}", P(x, 7.35, z+(.0)), [1.6, .14, 3.0], RED if i % 2 == 0 else "#f4ecd4", rotate=[a, 0, 0]))
    b.add("Canvas", box("ridge", P(1, 7.8, 11.7), [22.6, .3, .4], YEL, round=.3))
    # ---- the train: five cars climbing the lift hill
    slope = math.degrees(math.atan2(6.2, -10))  # direction of travel on the middle of the lift
    ang = math.atan2(13.0-6.8, 10.0)
    for i in range(5):
        x = .9-2.9*math.cos(ang)*i*1.0 + 2.0
        x = 2.8-2.75*math.cos(ang)*i
        y = lift_y(x)
        col = OR
        k = [box("floor", [0, .42, 0], [2.4, .34, 2.1], NAVY, round=.3), box("tub", [0, .90, 0], [2.3, .80, 2.0], col, round=.35),
             box("well", [-.05, 1.40, 0], [1.6, .9, 1.55], NAVY, mode="sub"), box("stripe", [0, .84, 1.0], [2.0, .16, .06], YEL, mirror="z"),
             box("seat", [.55, 1.45, .42], [.28, .95, .62], NAVY, round=.3, mirror="z"), box("headrest", [.56, 2.0, .42], [.3, .34, .40], ORD, round=.4, mirror="z"),
             cyl("lapbar", [-.35, 1.45, 0], .09, 1.7, TR, axis="z"), cyl("wheel", [.7, .24, .98], .24, .22, "#20242c", axis="z", mirror="z"), cyl("wheel_b", [-.7, .24, .98], .24, .22, "#20242c", axis="z", mirror="z")]
        if i == 4:
            k += [box("nose", [-1.35, .82, 0], [.8, .62, 1.8], col, round=.8), ball("lamp_", [-1.74, .86, .5], .24, "#fff2c0", mirror="z")]
        b.add("Steel_train", grp(f"car{i}", k, at=P(x, y+.05, -9), rotate=[0, 0, r4(-math.degrees(ang))]))
    mats = {"Steel_track": "steel", "Steel": "steel", "Lumber": {"material": "lumber", "finish": ["painted"]}, "Concrete": "concrete", "Canvas": "canvas", "Steel_train": {"material": "steel", "finish": ["painted"]}}
    tg = tags("roller_coaster", ["roller coaster", "rollercoaster", "coaster", "theme park ride"], mats, hollow=("Steel_track", "Steel", "Steel_train"), setting=("town",))
    write(D, "c01", "Roller coaster: red-spined silver track with a wooden-trestle lift hill, high turn and drop, a full loop, two camelback hills and a covered station; five orange cars climb the lift.", tg, b.layers())


if __name__ == "__main__":
    ALL = {f.__name__: f for f in (pet_store, pharmacy, toy_store, observatory, post_office, power_plant, roller_coaster)}
    for n in sys.argv[1:] or ALL: ALL[n]()
