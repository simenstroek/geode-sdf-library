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
    b.add("Clear_glass", ball("lens", n_, [2.1, 2.1, .7], "#3f8fd6", rotate=[-el, 0, 0]), ball("glint", P(-.35, n_[1]+.35+dy*.34, n_[2]-.25+dz*.34), [.4, .4, .16], "#d8f0ff", rotate=[-el, 0, 0]))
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
            "Wood_door_r": {"material": "wood", "finish": ["painted"]}, "Clear_glass": "clear_glass", "Steel": "steel", "Steel_roof": "steel", "Lamp": "clear_glass", "Terracotta": "terracotta", "Moss": "moss"}
    tg = tags("post_office", ["post office", "mail office", "postal building"], mats, parts={"door_left": part_l, "door_right": part_r}, hollow=("Brick", "Concrete", "Steel_roof", "Steel"), setting=("town",))
    write(D, "c01", "Post office: two-storey brick block with stone quoins, base, string course and cornice, stone porch with blue double door and fanlight up five steps, arched lower windows, envelope crest, blue mail box.", tg, b.layers())


if __name__ == "__main__":
    ALL = {f.__name__: f for f in (pet_store, pharmacy, toy_store, observatory, post_office)}
    for n in sys.argv[1:] or ALL: ALL[n]()
