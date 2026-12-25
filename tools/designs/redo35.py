"""REDO35: police car, fire truck, go kart, ufo, windmill, igloo; chicken coop, doghouse, volcano, sand castle, camping tent, puzzle.
Usage: python tools/designs/redo35.py name ...   (writes candidates/cNN.json)
Radial repeat: the copy's outward direction is local +z for axis y and x, local +y for axis z."""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo17 import P, r5, sn, cs, bx, cylx, cyly, cylz, oval, rod, bent, sweep, torus
import redo03 as car
from redo03 import poly, lower, green, skin, span

FUN, DIRS = {}, {}
def design(path, c="c02"):
    def f(fn):
        DIRS[fn.__name__] = path; FUN[fn.__name__] = (c, fn); return fn
    return f
def meta(n): return json.loads((ROOT/DIRS[n]/"meta.json").read_text(encoding="utf-8"))["tags"]
def tags(n, layers, parts=None, hollow=(), painted=(), **extra):
    m = meta(n); t = {k: m[k] for k in ("schema", "is", "aka", "setting", "mount", "sockets") if k in m}
    t["layers"] = {}
    for k, v in layers.items():
        d = {"material": v}
        if k in hollow: d["hollow"] = True
        if k in painted: d["finish"] = ["painted"]
        t["layers"][k] = d
    if parts: t["parts"] = parts
    t.update(extra)
    return t
def spin(layers, pivot, axis=(1, 0, 0)): return {"layers": layers, "joint": "spin", "pivot": P(*pivot), "axis": list(axis)}
def hinge(layers, pivot, axis=(0, 1, 0)): return {"layers": layers, "joint": "hinge", "pivot": P(*pivot), "axis": list(axis)}
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items() if v is not None}
    return [clean(v) for v in x] if isinstance(x, (list, tuple)) else x

# ====================================================================== wheels
TYRE, TYRE_D = "#2b2d31", "#17181b"
def wheel(x, y, z, R, W, hub="#c9ced4", dark="#3a3e45", spokes=5, grooves=3):
    """Lean wheel on the x axis; the outer face looks away from x = 0."""
    sx = 1 if x > 0 else -1; h = W/2; ri = R*.66
    prof = [P(ri, -h), P(R*.86, -h*.99), P(R*.965, -h*.82), P(R, -h*.5), P(R, h*.5), P(R*.965, h*.82), P(R*.86, h*.99), P(ri, h)]
    tyre = [lathe("tyre", P(x, y, z), prof, TYRE, rotate=[0, 0, 90]), cyl("bore", P(x, y, z), r5(ri), r5(W+.1), TYRE_D, axis="x", mode="sub")]
    if grooves:
        tyre.append(grp("treads", [grp("ring", [cyl("o", [0, 0, 0], R*1.1, W*.09, TYRE_D, axis="x"), cyl("i", [0, 0, 0], R*.955, W, TYRE_D, axis="x", mode="sub")],
                                       repeat=lin(grooves, 1, 1, W*.24, 0, 0))], at=P(x, y, z), mode="sub"))
    f = x+sx*h*.72
    st = [cyl("barrel", P(x, y, z), r5(ri*1.03), r5(W*.86), hub, axis="x", round=.04),
          cyl("dish", P(x+sx*h*.95, y, z), r5(ri*.80), r5(W*.62), dark, axis="x", mode="sub"),
          cyl("dish_in", P(x-sx*h*.95, y, z), r5(ri*.80), r5(W*.5), dark, axis="x", mode="sub"),
          grp("spokes", [box("spoke", [0, 0, 0], P(W*.14, ri*.62, ri*.22), hub, round=.3)], at=P(f-sx*W*.07, y, z), repeat=rad(spokes, r5(ri*.45), "x")),
          cyl("hub", P(f, y, z), r5(ri*.30), r5(W*.18), hub, axis="x", round=.3),
          cyl("cap", P(f+sx*W*.11, y, z), r5(ri*.12), r5(W*.09), dark, axis="x", round=.5)]
    return tyre, st
def wheels(layers, parts, spots, **k):
    for i, (x, y, z, R, W) in enumerate(spots, 1):
        layers[f"Rubber_wheel_{i}"], layers[f"Steel_wheel_{i}"] = wheel(x, y, z, R, W, **k)
        parts[f"wheel_{i}"] = spin([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], (x, y, z))

ROUGH = {"clear_glass": (.08, .1), "rubber": (.8, 0), "plastic": (.25, 0), "steel": (.35, .2), "aluminium": (.3, .45), "leather": (.6, 0), "cloth": (.85, 0), "synthetic": (.7, 0),
         "lumber": (.75, 0), "wood": (.75, 0), "roof_tile": (.7, 0), "straw": (.9, 0), "brick": (.85, 0), "stone": (.85, 0), "canvas": (.85, 0), "snow": (.6, 0), "scoria": (.95, 0), "basalt": (.6, 0),
         "sand": (.95, 0), "cardboard": (.6, 0), "plywood": (.7, 0)}
def pack(layers, mats): return [L(n, s, *ROUGH.get(mats[n], (.7, 0))) for n, s in layers.items()]

# ====================================================================== POLICE CAR
NAVY, WHITE, DARK, BLACK, GLASS, CHR, SEAT = "#232b3d", "#eef0f2", "#31353c", "#181a1e", "#56748c", "#c3c9cf", "#3c414a"
@design("vehicles/props/vehicles/police_car", "c03")
def police_car():
    ZW, WR, TX = car.ZW, car.WR, car.TX
    def body(d, c, cg, n="body", end=None, **k):
        g = green(d, cg); g["blend"] = .028
        return grp(n, [lower(d, c, end), g], **k)
    st = [body(0, NAVY, WHITE, "shell")]
    st += [cyl(f"arch{i}", P(.93, WR, z), .388, .70, BLACK, axis="x", mode="sub", blend=.01, mirror="x") for i, z in enumerate(ZW)]
    st.append(grp("hollows", [body(-.048, DARK, DARK, end="m"), grp("rooms", [span("room", -1, 1, .42, 1.7, -1.22, .98, DARK), span("boot", -.70, .70, .60, 1.2, -2.05, -1.60, DARK)], mode="intersect")], mode="sub"))
    st.append(car.windows(0, BLACK, mode="sub"))
    st.append(grp("leaf_holes", [car.door_poly(.006, DARK, 1), lower(-.047, DARK, "m", mode="sub") if False else {**lower(-.047, DARK, "m"), "mode": "sub"}], mode="sub", mirror="x"))
    st.append(grp("front_recesses", [grp("holes", [poly("head", car.HEAD, "xy", BLACK, depth=car.FRONT), poly("grille", car.GRILLE, "xy", BLACK, depth=car.FRONT), poly("intake", car.INTAKE, "xy", BLACK, depth=car.FRONT)]),
                                      {**lower(-.036, BLACK, "f"), "mode": "sub"}], mode="sub", mirror="x"))
    st.append(grp("tail_recess", [poly("tail", car.TAIL, "xy", BLACK, depth=car.REAR), {**lower(-.028, BLACK, "r"), "mode": "sub"}], mode="sub", mirror="x"))
    st.append(skin("rear_door_white", .004, WHITE, poly("o", [(-.93, .355), (-.262, .355), (-.262, 1.0), (-1.21, 1.02)], "zy", WHITE, x=(.5, 1.3)), "m",
                   minus=[cyl("arch_keep", P(.93, WR, ZW[1]), .43, .9, BLACK, axis="x")], mirror="x"))
    st.append(grp("rear_door_joint", [poly("upper", [(-1.25, .79), (-.262, .79), (-.262, 1.459), (-.95, 1.432), (-1.36, 1.022)], "zy", BLACK),
                                      poly("low", [(-.95, .355), (-.262, .355), (-.262, .80), (-1.22, .80)], "zy", BLACK)], mode="seam", blend=.016, chamfer=True))
    st.append(span("hood_joint", -.68, .68, .5, 1.3, 1.03, 2.13, BLACK, mode="seam", blend=.011, chamfer=True))
    st.append(span("boot_joint", -.6, .6, .8, 1.3, -2.4, -1.6, BLACK, mode="seam", blend=.011, chamfer=True))
    st.append(span("bumper_joint", -1.2, 1.2, .0, .53, -1.80, 1.80, BLACK, mode="seam", blend=.012, chamfer=True))
    st.append(span("sill", .74, .898, .235, .34, ZW[1]+.40, ZW[0]-.40, BLACK, round=.35, mirror="x"))
    st.append(span("tray", -.50, .50, .19, .27, -.72, .86, "#2b2e33", round=.25))
    st += [rod(f"axle{i}", (-TX, WR, z), (TX, WR, z), .042, DARK) for i, z in enumerate(ZW)]
    st += [rod("exhaust", (-.40, .22, .6), (-.40, .22, -1.62), .03, "#8b929a"), span("muffler", -.58, -.18, .17, .30, -2.02, -1.55, "#6c737b", round=.7),
           rod("tailpipe", (-.44, .24, -1.95), (-.44, .27, -2.26), .04, CHR, rd=.1)]
    layers = {"Steel": st}
    for name, sx in (("Steel_door_l", 1), ("Steel_door_r", -1)):
        panel = grp("panel", [body(0, WHITE, WHITE, end="m"), {**car.door_poly(0, WHITE, sx, .014), "mode": "intersect"}, body(-.048, DARK, DARK, "inner", end="m", mode="sub"),
                              poly("front_side", car.W_F, "zy", BLACK, 0, mode="sub")])
        x0, x1 = sorted((sx*.885, sx*.925))
        shield = grp("shield", [poly("gold", [(.12, .59), (.27, .66), (.26, .80), (-.02, .80), (-.03, .66)], "zy", "#e2b22c", 0, x=(x0, x1)),
                                poly("blue", [(.12, .635), (.225, .685), (.22, .765), (.02, .765), (.015, .685)], "zy", "#2f4f9e", 0, x=tuple(sorted((sx*.90, sx*.933)))),
                                cyl("boss", P(sx*.93, .715, .12), .037, .012, "#e2b22c", axis="x")], at=[0, 0, .20])
        layers[name] = [panel, shield, span("handle", *sorted((sx*.842, sx*.884)), .906, .936, -.18, -.03, CHR, round=.8),
                        span("belt", *sorted((sx*.855, sx*.892)), .965, .99, -.24, .86, BLACK, round=.4),
                        rod("mirror_stalk", (sx*.80, 1.015, .755), (sx*.955, 1.055, .74), .026, BLACK),
                        grp("mirror", [box("housing", [0, 0, 0], [.20, .125, .13], NAVY, round=.75), box("face_cut", [0, 0, -.085], [.17, .095, .07], BLACK, mode="sub", round=.4),
                                       box("face", [0, 0, -.045], [.16, .086, .018], "#9fb6c8", round=.3)], at=[sx*1.015, 1.078, .74], rotate=[0, sx*-8, 0])]
    layers["Clear_glass"] = [grp("panes", [green(-.012, GLASS), {**green(-.030, GLASS), "mode": "sub"}, car.windows(.012, GLASS, mode="intersect")])]
    seat = lambda n, x: grp(n, [span("cushion", x-.23, x+.23, .41, .56, -.24, .21, SEAT, round=.35), box("back", P(x, .80, -.28), [.46, .54, .13], SEAT, rotate=[-13, 0, 0], round=.45),
                               box("headrest", P(x, 1.14, -.36), [.22, .16, .10], SEAT, rotate=[-8, 0, 0], round=.6)])
    layers["Cloth_seats"] = [seat("seat_l", .37), seat("seat_r", -.37),
                             grp("bench", [span("cushion", -.70, .70, .41, .60, -1.03, -.66, SEAT, round=.35), box("back", P(0, .80, -1.09), [1.42, .50, .16], SEAT, rotate=[-17, 0, 0], round=.4)])]
    mf, mr = car.FRONT, car.REAR
    rubber = [span("dash", -.78, .78, .76, .985, .70, 1.0, DARK, round=.35),
              grp("steering", [cyl("o", [0, 0, 0], .175, .04, BLACK, axis="z", round=.7), cyl("i", [0, 0, 0], .136, .2, BLACK, axis="z", mode="sub", blend=.012),
                               box("spoke", [0, 0, 0], [.30, .034, .026], BLACK), cyl("boss", [0, 0, 0], .055, .045, DARK, axis="z", round=.4)], at=[.37, .945, .58], rotate=[18, 0, 0]),
              rod("column", (.37, .945, .58), (.37, .86, .76), .03, BLACK),
              grp("grille_bars", [span("bar", 0, .33, -.009, .009, 2.08, 2.19, "#3a3e44", round=.3)], at=[0, .638, 0], repeat=lin(1, 3, 1, 0, .042, 0)),
              span("intake_bar", -.5, .5, .39, .43, 2.08, 2.19, "#3a3e44", round=.3)]
    # push bumper: two uprights, two cross tubes, stays to the body
    rubber += [grp("push_bar", [rod("upright", (.34, .28, 2.34), (.34, .76, 2.35), .037, BLACK), rod("stay", (.34, .36, 2.34), (.34, .36, 2.16), .034, BLACK),
                                rod("stay_top", (.34, .68, 2.34), (.34, .68, 2.12), .026, BLACK), rod("wing", (.34, .66, 2.34), (.66, .64, 2.26), .028, BLACK),
                                rod("wing_low", (.34, .42, 2.34), (.66, .42, 2.26), .028, BLACK), rod("wing_end", (.66, .40, 2.26), (.66, .66, 2.26), .028, BLACK),
                                rod("wing_stay", (.66, .53, 2.26), (.66, .53, 2.08), .024, BLACK)], mirror="x"),
               rod("cross", (-.36, .72, 2.35), (.36, .72, 2.35), .033, BLACK), rod("cross_low", (-.36, .46, 2.35), (.36, .46, 2.35), .033, BLACK)]
    layers["Rubber_bumper"] = rubber
    lens, red = "#e8f2fa", "#c4201f"
    layers["Plastic_lights"] = [skin("lens", -.012, lens, poly("head", car.HEAD, "xy", lens, -.008, depth=mf), "f", mirror="x"),
                                skin("tail", -.004, red, poly("o", car.TAIL, "xy", red, -.008, depth=mr), "r", mirror="x"),
                                grp("projector", [cyl("p", P(.57, .652, 2.135), .036, .10, "#fffbe4", axis="z", round=.3)], mirror="x"),
                                skin("plate_front", .014, "#dfe3e6", span("p", -.2, .2, .545, .60, 1.8, 2.5, "#dfe3e6", round=.2), "f")]
    Y = 1.515; Z = -.36
    layers["Plastic_lightbar"] = [span("base", -.62, .62, Y-.03, Y+.045, Z-.15, Z+.15, BLACK, round=.3),
                                  span("red", .13, .58, Y+.03, Y+.15, Z-.125, Z+.125, "#e0261f", round=.55), span("blue", -.58, -.13, Y+.03, Y+.15, Z-.125, Z+.125, "#1f5fe0", round=.55),
                                  span("middle", -.14, .14, Y+.03, Y+.13, Z-.11, Z+.11, "#e8ecf0", round=.3),
                                  grp("caps", [span("cap", .57, .63, Y+.02, Y+.135, Z-.135, Z+.135, BLACK, round=.45)], mirror="x"),
                                  grp("ribs", [span("rib", .34, .365, Y+.03, Y+.162, Z-.135, Z+.135, CHR, round=.2)], mirror="x"),
                                  grp("feet", [span("foot", .42, .50, Y-.07, Y, Z-.09, Z+.09, BLACK, round=.2)], mirror="x"),
                                  rod("aerial", (.0, 1.40, -1.20), (0, 1.66, -1.30), .012, BLACK), ball("aerial_tip", [0, 1.66, -1.30], .035, BLACK), ball("aerial_foot", [0, 1.415, -1.205], [.05, .04, .09], BLACK)]
    parts = {}
    wheels(layers, parts, [(s*TX, WR, z, WR, .225) for z in ZW for s in (1, -1)], hub="#b7bec5")
    parts["door_l"] = hinge(["Steel_door_l"], (.89, .65, .91)); parts["door_r"] = hinge(["Steel_door_r"], (-.89, .65, .91), (0, -1, 0))
    mats = {n: ("rubber" if n.startswith("Rubber") else "steel") for n in layers}
    mats.update({"Clear_glass": "clear_glass", "Plastic_lights": "plastic", "Plastic_lightbar": "plastic", "Cloth_seats": "cloth"})
    hol = [n for n in mats if n == "Steel" or n.startswith("Steel_door") or n.startswith("Rubber_wheel")]
    about = ("Police saloon: navy body with white roof, pillars and doors. Mass: lower body and glasshouse, each cut out by large curved surfaces. Cut: wheel arches, hollow cabin and boot, windows, door openings, lamp and grille recesses, panel seams. "
             "Added: light bar with red and blue lamps, push bumper, mirrors, plain shield on the front doors, seats, steering wheel, aerial, underside with exhaust. Six-part wheels. No lettering or crest.")
    return about, tags("police_car", mats, parts, hol, [n for n in mats if mats[n] == "steel" and "wheel" not in n]), pack(layers, mats)

# ====================================================================== FIRE TRUCK
RED, RED_D, FWHITE, ALU, ALU_D = "#cf2b22", "#8e1b15", "#f1f1ee", "#c6ccd2", "#8d959d"
@design("vehicles/props/vehicles/fire_truck", "c03")
def fire_truck():
    WZ = (3.0, -1.55, -2.85); R = .54; X = 1.07
    arches = [cylx(f"arch{i}", .7, 1.6, R+.09, BLACK, y=R, z=z, mode="sub", mirror="x") for i, z in enumerate(WZ)]
    flares = [grp(f"flare{i}", [cylx("o", 1.15, 1.262, R+.17, DARK, y=R, z=z), cylx("i", .5, 1.6, R+.085, DARK, y=R, z=z, mode="sub"), bx("up", 0, 2, R-.02, 3, z-1, z+1, DARK, mode="intersect")], mirror="x") for i, z in enumerate(WZ)]
    # cab: shell, hollow, windows, doors
    cab = [grp("shell", [bx("block", -1.24, 1.24, .72, 2.74, 1.22, 4.0, RED, round=.16),
                         bx("roof_paint", -1.3, 1.3, 2.38, 2.9, 1.0, 4.1, FWHITE, mode="intersect") if False else bx("brow_cut", -1.5, 1.5, 2.44, 3.0, 4.02, 4.4, RED, mode="sub"),
                         box("rake", [0, 2.75, 4.12], [3, 1.3, .26], RED, rotate=[-7, 0, 0], mode="sub"),
                         bx("hollow", -1.15, 1.15, .95, 2.62, 1.32, 3.89, "#3a3033", mode="sub"),
                         grp("screen_hole", [bx("h", .05, 1.08, 1.66, 2.36, 3.6, 4.4, BLACK, mode="sub")], mirror="x", mode="sub"),
                         grp("side_holes", [bx("front_win", 1.0, 1.4, 1.66, 2.34, 2.70, 3.68, BLACK, mode="sub"), bx("rear_win", 1.0, 1.4, 1.66, 2.34, 1.46, 2.30, BLACK, mode="sub")], mirror="x", mode="sub"),
                         bx("back_win", -.8, .8, 1.8, 2.3, 1.0, 1.4, BLACK, mode="sub")]), *[a for a in arches[:1]],
           bx("front_door_line", .9, 1.6, .9, 2.42, 2.55, 3.76, RED_D, mode="seam", blend=.022, mirror="x"),
           bx("rear_door_line", .9, 1.6, .9, 2.42, 1.36, 2.46, RED_D, mode="seam", blend=.022, mirror="x")]
    roof = [grp("white_roof", [bx("block", -1.252, 1.252, .72, 2.752, 1.21, 4.012, FWHITE, round=.16), bx("top", -2, 2, 2.43, 3, 0, 5, FWHITE, mode="intersect"),
                               bx("brow_cut", -1.5, 1.5, 2.44, 3.0, 4.03, 4.4, FWHITE, mode="sub"), box("rake", [0, 2.75, 4.132], [3, 1.3, .26], FWHITE, rotate=[-7, 0, 0], mode="sub")])]
    trim = [grp("handles", [rod("h1", (1.27, 1.38, 2.66), (1.27, 1.38, 2.9), .025, ALU), rod("h2", (1.27, 1.38, 1.46), (1.27, 1.38, 1.7), .025, ALU),
                            rod("grab", (1.28, 1.0, 2.505), (1.28, 2.2, 2.505), .028, ALU), bx("stub", 1.22, 1.28, 1.05, 1.11, 2.48, 2.53, ALU), bx("stub2", 1.22, 1.28, 2.1, 2.16, 2.48, 2.53, ALU)], mirror="x"),
            grp("step", [bx("s", .95, 1.3, .60, .70, 1.45, 2.3, ALU_D, round=.1), bx("s2", .95, 1.3, .48, .58, 1.55, 2.2, ALU, round=.1), bx("hang", 1.0, 1.1, .55, .75, 1.6, 1.68, DARK), bx("hang2", 1.0, 1.1, .55, .75, 2.07, 2.15, DARK)], mirror="x"),
            # big mirrors
            grp("mirrors", [rod("arm", (1.2, 2.2, 3.82), (1.5, 2.18, 3.96), .028, DARK), rod("arm2", (1.2, 1.55, 3.9), (1.5, 1.6, 3.96), .028, DARK), rod("post", (1.5, 1.55, 3.96), (1.5, 2.22, 3.96), .025, DARK),
                            bx("head", 1.42, 1.62, 1.66, 2.12, 3.90, 4.02, BLACK, round=.3), bx("glass", 1.445, 1.595, 1.70, 2.08, 3.885, 3.92, "#9fb6c8", round=.2)], mirror="x")]
    # stripe
    stripe = [bx("stripe_cab", 1.225, 1.256, 1.34, 1.52, 1.23, 3.9, FWHITE, mirror="x"), bx("stripe_body", 1.215, 1.262, 1.34, 1.52, -3.96, .20, FWHITE, mirror="x"),
              bx("stripe_front", -1.1, 1.1, 1.34, 1.52, 3.97, 4.014, FWHITE), bx("stripe_low", 1.215, 1.26, .80, .86, -3.96, .2, FWHITE, mirror="x")]
    # body with shutter lockers
    body = [bx("block", -1.23, 1.23, .72, 2.26, -4.0, .22, RED, round=.05)] + [a for a in arches[1:]]
    lockers = [(-.80, .20-.06, .80, 2.14), (-2.18, -.92, 1.62, 2.14), (-3.90, -3.50, .80, 2.14), (-3.42, -2.30, 1.62, 2.14)]
    for i, (z0, z1, y0, y1) in enumerate(lockers):
        body.append(bx(f"locker{i}", 1.17, 1.4, y0, y1, z0, z1, RED_D, mode="sub", mirror="x"))
        nsl = max(2, round((y1-y0)/.12))
        stripe_cut = []
        body.append(grp(f"shutter{i}", [bx("slat", 1.14, 1.195, -(y1-y0)/nsl*.42, (y1-y0)/nsl*.42, z0-.01, z1+.01, "#c8352b", round=.3)], at=[0, r5((y0+y1)/2), 0], repeat=lin(1, nsl, 1, 0, (y1-y0)/nsl, 0)))
        body.append(grp(f"shutter{i}m", [body[-1]], at=[0, 0, 0], mirror="x") if False else grp(f"shutter{i}b", [bx("slat", -1.195, -1.14, -(y1-y0)/nsl*.42, (y1-y0)/nsl*.42, z0-.01, z1+.01, "#c8352b", round=.3)], at=[0, r5((y0+y1)/2), 0], repeat=lin(1, nsl, 1, 0, (y1-y0)/nsl, 0)))
        trim.append(grp(f"pull{i}", [rod("bar", (1.235, y0+.09, z0+.1), (1.235, y0+.09, z1-.1), .022, ALU), rod("stub", (1.18, y0+.09, z0+.14), (1.235, y0+.09, z0+.14), .018, ALU), rod("stub2", (1.18, y0+.09, z1-.14), (1.235, y0+.09, z1-.14), .018, ALU),
                                     bx("rim", 1.20, 1.248, y1-.0, y1+.05, z0-.02, z1+.02, ALU, round=.2)], mirror="x"))
    body += [bx("pump_recess", 1.18, 1.4, .82, 2.14, .26-.06, .2, RED, mode="sub") if False else bx("rear_door", -.95, .95, .95, 2.1, -4.2, -3.95, RED_D, mode="sub"),
             grp("rear_slats", [bx("slat", -.96, .96, -.055, .055, -3.985, -3.94, "#c8352b", round=.3)], at=[0, 1.525, 0], repeat=lin(1, 9, 1, 0, .128, 0))]
    # pump house between cab and body
    pump = [bx("house", -1.2, 1.2, .72, 2.26, .2, 1.24, RED, round=.04),
            grp("panel", [bx("plate", 1.18, 1.232, .86, 2.14, .28, 1.14, ALU, round=.06), bx("rim", 1.19, 1.246, .84, .90, .26, 1.16, ALU_D), bx("rim_top", 1.19, 1.246, 2.12, 2.18, .26, 1.16, ALU_D)], mirror="x"),
            grp("dials", [grp("d", [cylx("bezel", 1.21, 1.27, .105, DARK, y=1.86, z=0, round=.15), cylx("face", 1.25, 1.28, .082, FWHITE, y=1.86, z=0), rod("needle", (1.282, 1.86, 0), (1.282, 1.915, .025), .011, RED)], at=[0, 0, .46]),
                          grp("d2", [cylx("bezel", 1.21, 1.27, .105, DARK, y=1.86, z=0, round=.15), cylx("face", 1.25, 1.28, .082, FWHITE, y=1.86, z=0), rod("needle", (1.282, 1.86, 0), (1.282, 1.90, -.045), .011, RED)], at=[0, 0, .72]),
                          grp("d3", [cylx("bezel", 1.21, 1.26, .07, DARK, y=1.86, z=0, round=.15), cylx("face", 1.24, 1.27, .052, FWHITE, y=1.86, z=0)], at=[0, 0, .96])], mirror="x"),
            grp("valves", [cylx("cap_big", 1.2, 1.34, .15, ALU_D, y=1.12, z=.54, round=.2), cylx("cap_hub", 1.3, 1.37, .07, DARK, y=1.12, z=.54),
                           cylx("outlet", 1.2, 1.33, .09, "#d9a520", y=1.12, z=.94, round=.2), cylx("outlet2", 1.2, 1.30, .09, "#2f5fc0", y=1.44, z=.94, round=.2),
                           grp("knobs", [cylx("stem", 1.21, 1.31, .022, ALU_D), cylx("knob", 1.29, 1.34, .058, "#d9a520", round=.4)], at=[0, 1.55, .56], repeat=lin(1, 1, 3, 0, 0, .14))], mirror="x"),
            grp("ledge", [bx("l", 1.0, 1.3, .66, .76, .24, 1.2, ALU_D, round=.1)], mirror="x")]
    chassis = [bx("frame", .35, .62, .52, .80, -4.0, 3.9, "#24272b", mirror="x"), *[rod(f"axle{i}", (-.95, R, z), (.95, R, z), .085, "#24272b") for i, z in enumerate(WZ)],
               *[bx(f"diff{i}", -.6, .6, R-.02, .72, z-.12, z+.12, "#24272b", round=.2) for i, z in enumerate(WZ)],
               grp("tank", [cylz("t", .0, 1.6, .27, "#3a3f45", x=.86, y=.55, round=.2), bx("strap", .57, 1.15, .28, .84, .35, .43, ALU_D, round=.4), bx("strap2", .57, 1.15, .28, .84, 1.15, 1.23, ALU_D, round=.4)], mirror="x"),
               grp("rear_step", [bx("s", -1.22, 1.22, .62, .74, -4.3, -3.98, ALU_D, round=.1), bx("tread", -1.15, 1.15, .73, .76, -4.27, -4.0, ALU)])]
    # ladder turntable and cradle
    turn = [cyly("ring", 2.24, 2.36, .55, "#3a3f45", z=-3.30, round=.1), cyly("drum", 2.34, 2.52, .42, ALU_D, z=-3.30, round=.1),
            grp("cheek", [bx("c", .43, .53, 2.45, 2.90, -3.66, -3.28, RED, round=.1), cylx("pin", .4, .58, .07, ALU, y=2.72, z=-3.47, round=.2)], mirror="x"),
            bx("cradle_bar", -.6, .6, 2.66, 2.76, .48, .62, DARK), grp("cradle_post", [bx("p", .48, .60, 2.22, 2.74, .5, .6, DARK)], mirror="x"),
            grp("roof_rail", [rod("r", (1.12, 2.40, -2.55), (1.12, 2.40, .1), .03, ALU), rod("p1", (1.12, 2.2, -2.5), (1.12, 2.4, -2.5), .026, ALU), rod("p2", (1.12, 2.2, -1.2), (1.12, 2.4, -1.2), .026, ALU), rod("p3", (1.12, 2.2, .05), (1.12, 2.4, .05), .026, ALU)], mirror="x")]
    bumper = [bx("bar", -1.27, 1.27, .60, 1.0, 3.96, 4.34, CHR, round=.25), bx("slot", -.5, .5, .72, .88, 4.26, 4.5, DARK, mode="sub"),
              grp("corner", [bx("c", 1.05, 1.28, .58, 1.02, 3.7, 4.1, CHR, round=.3), cylz("tow", 4.3, 4.39, .06, DARK, x=.86, y=.80)], mirror="x")]
    grille = [bx("surround", -.66, .66, 1.02, 1.32, 3.96, 4.05, CHR, round=.15), bx("mouth", -.58, .58, 1.06, 1.28, 4.0, 4.2, DARK, mode="sub"),
              grp("bars", [bx("b", -.6, .6, -.012, .012, 3.99, 4.04, CHR)], at=[0, 1.17, 0], repeat=lin(1, 3, 1, 0, .065, 0)),
              grp("wiper", [rod("arm", (.15, 1.68, 3.99), (.7, 1.92, 3.98), .018, BLACK)], mirror="x"), rod("screen_post", (0, 1.62, 3.98), (0, 2.40, 3.92), .03, RED)]
    layers = {"Steel": [grp("Cab", cab), *roof, grp("Body", body), grp("Pump", pump), *chassis, *turn, *flares, *trim, *stripe, grp("Bumper", bumper), grp("Front", grille)]}
    # glass panes
    layers["Clear_glass"] = [grp("screen", [bx("p", .03, 1.10, 1.64, 2.38, 3.90, 3.935, GLASS)], mirror="x"),
                             grp("sides", [bx("f", 1.17, 1.205, 1.64, 2.36, 2.68, 3.70, GLASS), bx("r", 1.17, 1.205, 1.64, 2.36, 1.44, 2.32, GLASS)], mirror="x"),
                             bx("back", -.82, .82, 1.78, 2.32, 1.245, 1.275, GLASS)]
    seat = lambda n, x, z: grp(n, [bx("base", x-.27, x+.27, .94, 1.25, z-.22, z+.22, DARK, round=.2), bx("cush", x-.28, x+.28, 1.22, 1.36, z-.23, z+.25, SEAT, round=.4), box("back", P(x, 1.68, z-.25), [.54, .72, .14], SEAT, rotate=[-9, 0, 0], round=.4), box("head", P(x, 2.1, z-.31), [.28, .2, .11], SEAT, round=.5)])
    layers["Cloth_seats"] = [seat("driver", .65, 3.0), seat("mate", -.65, 3.0), seat("crew_l", .65, 1.65), seat("crew_r", -.65, 1.65)]
    layers["Rubber_bumper"] = [bx("dash", -1.16, 1.16, 1.36, 1.62, 3.50, 3.92, BLACK, round=.3), bx("dash_leg", -.35, .35, .94, 1.4, 3.55, 3.9, DARK),
                               grp("steering", [cyl("o", [0, 0, 0], .25, .05, BLACK, round=.7), cyl("i", [0, 0, 0], .20, .2, BLACK, mode="sub"), box("spoke", [0, 0, 0], [.44, .03, .045], BLACK), cyl("boss", [0, 0, 0], .07, .06, DARK, round=.3)], at=[.65, 1.69, 3.38], rotate=[-38, 0, 0]),
                               rod("column", (.65, 1.69, 3.38), (.65, 1.45, 3.62), .045, BLACK),
                               grp("flaps", [bx("flap", .82, 1.2, .28, .72, -3.66, -3.61, BLACK)], mirror="x")]
    # hose reel on the body roof, and a coil of suction hose on the front bumper
    HOSE = "#d8c9a0"
    reel = [grp("drum", [cylx("core", -.45, .45, .13, HOSE)] , at=[0, 2.52, -.35])]
    reel += [grp("coils", [torus("coil", [0, 0, 0], .2, .055, HOSE, "x")], at=[0, 2.52, -.35], repeat=lin(8, 1, 1, .108, 0, 0)),
             grp("coils_out", [torus("coil", [0, 0, 0], .28, .048, "#cbbb90", "x")], at=[0, 2.52, -.35], repeat=lin(7, 1, 1, .108, 0, 0)),
             sweep("tail", [(.40, 2.56, -.08, .045), (.75, 2.5, .05, .045), (1.0, 2.32, .08, .045), (1.25, 2.27, .1, .045), (1.31, 2.1, .12, .045), (1.31, 1.44, .2, .045)], HOSE, sub=4)]
    layers["Rubber_hose"] = reel
    layers["Steel"] += [grp("reel_frame", [cylx("flange", .46, .52, .36, ALU_D, y=2.52, z=-.35, round=.1), cylx("hub", .5, .58, .09, RED, y=2.52, z=-.35, round=.2), bx("foot", .45, .53, 2.22, 2.52, -.5, -.2, DARK)], mirror="x"),
                        rod("crank", (.56, 2.52, -.35), (.66, 2.66, -.35), .022, ALU), rod("crank_knob", (.66, 2.66, -.35), (.76, 2.66, -.35), .032, BLACK)]
    # ladder: two sections
    lad = [grp("rails", [bx("rail", .34, .42, 2.78, 2.90, -3.75, 1.55, ALU, round=.15), bx("top_rail", .34, .42, 3.04, 3.10, -3.6, 1.5, ALU, round=.3),
                         bx("end", .34, .42, 2.78, 2.84, 1.5, 1.6, ALU)], mirror="x"),
           grp("posts", [grp("p", [bx("post", -.415, -.355, -.14, .14, -.03, .03, ALU), bx("post2", .355, .415, -.14, .14, -.03, .03, ALU)])], at=[0, 2.95, -1.05], repeat=lin(1, 1, 8, 0, 0, .70)),
           grp("rungs", [cylx("rung", -.37, .37, .026, ALU_D)], at=[0, 2.84, -1.075], repeat=lin(1, 1, 18, 0, 0, .29)),
           grp("fly", [bx("rail", .24, .30, 2.93, 3.01, -2.2, 2.45, ALU_D, round=.2)], mirror="x"),
           grp("fly_rungs", [cylx("rung", -.26, .26, .022, ALU)], at=[0, 2.97, .10], repeat=lin(1, 1, 16, 0, 0, .29)),
           cylx("pivot_bar", -.44, .44, .06, ALU_D, y=2.76, z=-3.47), bx("foot", -.40, .40, 2.72, 2.84, -3.75, -3.3, ALU_D, round=.1),
           cylz("nozzle", 2.38, 2.66, .075, CHR, y=2.98, round=.2), bx("nozzle_bar", -.28, .28, 2.93, 3.01, 2.36, 2.46, ALU_D)]
    layers["Aluminium_ladder"] = lad
    bar = [bx("base", -.95, .95, 2.73, 2.80, 3.35, 3.72, BLACK, round=.3), bx("red", .30, .92, 2.79, 2.96, 3.38, 3.69, "#e0261f", round=.5), bx("red2", -.92, -.30, 2.79, 2.96, 3.38, 3.69, "#e0261f", round=.5),
           bx("clear", -.30, .30, 2.79, 2.93, 3.40, 3.67, "#e8ecf0", round=.3), grp("ribs", [bx("rib", .60, .63, 2.79, 2.975, 3.37, 3.70, CHR, round=.2)], mirror="x"),
           grp("rear_beacon", [cyly("base", 2.24, 2.34, .10, BLACK, x=1.05, z=-3.82), cyly("lamp", 2.33, 2.50, .08, "#e0261f", x=1.05, z=-3.82, round=.6)], mirror="x")]
    layers["Plastic_lightbar"] = bar
    layers["Plastic_lights"] = [grp("head", [bx("box", .72, 1.14, 1.05, 1.32, 3.95, 4.04, CHR, round=.2), cylz("l1", 4.0, 4.07, .085, "#fdf6d8", x=.83, y=1.185, round=.3), cylz("l2", 4.0, 4.07, .085, "#fdf6d8", x=1.03, y=1.185, round=.3),
                                             bx("blink", .76, 1.10, .94, 1.01, 3.96, 4.05, "#ffab2a", round=.3)], mirror="x"),
                                grp("tail", [bx("box", .98, 1.19, .84, 1.60, -4.04, -3.97, CHR, round=.2), bx("stop", 1.01, 1.16, 1.30, 1.55, -4.07, -4.0, "#c4201f", round=.3), bx("turn", 1.01, 1.16, 1.09, 1.27, -4.07, -4.0, "#ffab2a", round=.3), bx("rev", 1.01, 1.16, .89, 1.06, -4.07, -4.0, "#eee7e2", round=.3)], mirror="x"),
                                grp("marker", [bx("m", 1.22, 1.27, 2.16, 2.22, -3.8, -3.66, "#ffab2a", round=.4), bx("m2", 1.22, 1.27, 2.16, 2.22, -.3, -.16, "#ffab2a", round=.4)], mirror="x")]
    parts = {}
    wheels(layers, parts, [(s*X, R, z, R, .36) for z in WZ for s in (1, -1)], hub="#d3d8dd", spokes=6)
    parts["ladder"] = hinge(["Aluminium_ladder"], (0, 2.72, -3.47), (1, 0, 0))
    mats = {n: ("rubber" if n.startswith("Rubber") else "steel") for n in layers}
    mats.update({"Clear_glass": "clear_glass", "Plastic_lights": "plastic", "Plastic_lightbar": "plastic", "Cloth_seats": "cloth", "Aluminium_ladder": "aluminium"})
    hol = [n for n in mats if n == "Steel" or n.startswith("Rubber_wheel")]
    about = ("Fire engine: cab-over crew cab with white roof, pump house, locker body with roll shutters. Cut: hollow cab with windows, wheel arches, lockers. Repeated: shutter slats, rungs, hose coils. "
             "Added: ladder of two sections on a turntable, hose reel, pump panel with dials and valves, chrome bumper, mirrors, lamps, light bar, seats and steering wheel, chassis with tanks. No lettering.")
    return about, tags("fire_truck", mats, parts, hol, ["Steel"]), pack(layers, mats)

# ====================================================================== GO KART
BLUE, BLUE_D, KRED, STL, STL_D = "#2470cc", "#174a8a", "#cf3028", "#9aa1a9", "#474c54"
@design("vehicles/props/vehicles/go_kart")
def go_kart():
    TUBE = "#c9ced4"
    frame = [grp("side", [bent("rail", [(.27, .09, .86), (.30, .09, .45), (.42, .09, .2), (.42, .09, -.55), (.30, .09, -.82)], .026, TUBE, f=.12, seg=3),
                          rod("stub", (.28, .10, .66), (.47, .13, .66), .024, TUBE), ball("knuckle", [.45, .135, .66], .075, STL_D), rod("kingpin", (.45, .07, .66), (.45, .21, .66), .022, STL),
                          rod("spindle", (.45, .135, .66), (.58, .135, .66), .022, STL), rod("tie_arm", (.45, .11, .66), (.40, .11, .56), .017, STL_D), rod("tie", (.40, .11, .56), (.03, .17, .50), .014, STL),
                          bent("nerf", [(.40, .10, .40), (.66, .12, .34), (.66, .12, -.30), (.40, .10, -.36)], .022, TUBE, f=.09, seg=3),
                          rod("bearing", (.36, .155, -.62), (.44, .155, -.62), .06, STL_D, rd=.2), rod("bear_post", (.40, .09, -.62), (.40, .15, -.62), .03, STL_D)], mirror="x"),
             rod("cross_front", (-.30, .09, .84), (.30, .09, .84), .026, TUBE), rod("cross_mid", (-.34, .09, .38), (.34, .09, .38), .024, TUBE),
             rod("cross_seat", (-.42, .09, -.12), (.42, .09, -.12), .024, TUBE), rod("cross_rear", (-.40, .09, -.56), (.40, .09, -.56), .026, TUBE),
             rod("axle", (-.56, .155, -.62), (.56, .155, -.62), .024, STL),
             bent("rear_bumper", [(-.30, .09, -.80), (-.52, .20, -.95), (.52, .20, -.95), (.30, .09, -.80)], .028, STL_D, f=.08, seg=3),
             rod("bumper_mid", (-.16, .09, -.60), (-.16, .20, -.95), .02, STL_D), rod("bumper_mid2", (.16, .09, -.60), (.16, .20, -.95), .02, STL_D),
             bent("front_hoop", [(-.22, .09, .84), (-.30, .10, 1.0), (.30, .10, 1.0), (.22, .09, .84)], .022, STL_D, f=.07, seg=3)]
    floor = [bx("tray", -.26, .26, .062, .080, -.05, .84, "#59606a", round=.1), grp("holes", [cyly("h", -.1, .3, .02, STL_D, mode="sub")], at=[0, .07, .5], repeat=lin(4, 1, 4, .11, 0, .10), mode="sub")]
    steer = [rod("column", (0, .09, .66), (0, .52, .22), .022, STL), cylx("boss_low", -.06, .06, .028, STL_D, y=.13, z=.62),
             rod("col_post", (-.16, .09, .50), (0, .29, .44), .018, TUBE), rod("col_post2", (.16, .09, .50), (0, .29, .44), .018, TUBE)]
    pedals = [grp("pedal", [rod("arm", (.17, .09, .70), (.17, .25, .76), .017, STL), bx("plate", .12, .22, .20, .30, .755, .785, STL_D, round=.3)], mirror="x")]
    # engine on the right, behind
    ex = -.34
    engine = [bx("mount", ex-.14, ex+.14, .10, .13, -.55, -.18, STL_D), bx("case", ex-.12, ex+.12, .12, .28, -.52, -.24, STL, round=.25),
              bx("cyl_core", ex-.075, ex+.075, .27, .45, -.45, -.27, STL_D, round=.15),
              grp("fins", [bx("fin", -.11, .11, -.009, .009, -.12, .12, STL, round=.3)], at=[ex, .37, -.36], repeat=lin(1, 5, 1, 0, .038, 0)),
              bx("head", ex-.09, ex+.09, .455, .51, -.45, -.27, "#b7bec5", round=.3), cyly("plug", .50, .56, .022, "#eef0f2", x=ex, z=-.36), cyly("plug_cap", .545, .59, .03, BLACK, x=ex, z=-.36, round=.4),
              cylx("fly", ex-.175, ex-.11, .10, STL_D, y=.21, z=-.38, round=.15), cylx("pull", ex-.20, ex-.165, .035, BLACK, y=.21, z=-.38),
              bx("tank", ex-.12, ex+.10, .28, .40, -.24, -.10, KRED, round=.45), cyly("fuel_cap", .39, .43, .035, BLACK, x=ex-.02, z=-.17),
              sweep("exhaust", [(ex, .37, -.44, .032), (ex, .36, -.62, .032), (ex+.02, .33, -.75, .032), (ex+.06, .32, -.86, .034)], STL, sub=4),
              cylz("silencer", -.96, -.74, .062, "#b7bec5", x=ex+.08, y=.32, round=.3), cylz("pipe_hole", -1.0, -.92, .025, BLACK, x=ex+.08, y=.32, mode="sub"),
              rod("hanger", (ex+.08, .28, -.86), (-.16, .20, -.94), .014, STL_D)]
    cx = -.145
    chain = [cylx("drive", cx-.02, cx+.02, .052, STL_D, y=.19, z=-.36), cylx("sprocket", cx-.012, cx+.012, .11, STL, y=.155, z=-.62),
             grp("teeth", [box("tooth", [0, 0, 0], [.02, .022, .03], STL, round=.2)], at=[cx, .155, -.62], repeat=rad(14, .118, "x")),
             rod("shaft", (ex, .19, -.36), (cx, .19, -.36), .02, STL),
             rod("chain_top", (cx, .245, -.36), (cx, .275, -.62), .016, "#2a2d31"), rod("chain_bot", (cx, .14, -.36), (cx, .035, -.62), .016, "#2a2d31"),
             grp("chain_wrap", [cylx("o", -.016, .016, .128, "#2a2d31"), cylx("i", -.1, .1, .108, "#2a2d31", mode="sub"), bx("half", -.1, .1, -.2, .2, -.2, 0, "#2a2d31", mode="intersect")], at=[cx, .155, -.62])]
    disc = [cylx("brake", .20, .225, .095, STL, y=.155, z=-.62), bx("caliper", .185, .24, .20, .28, -.66, -.57, KRED, round=.3)]
    steel = frame + floor + steer + pedals + engine + chain + disc
    plastic = [grp("nose", [bx("block", -.54, .54, .055, .19, .93, 1.12, BLUE, round=.4), box("slope", [0, .28, 1.10], [1.3, .12, .3], BLUE_D, rotate=[20, 0, 0], mode="sub"),
                            bx("notch", -.24, .24, -.1, .5, .8, 1.0, BLUE_D, mode="sub")]),
               grp("nose_stay", [rod("s", (.30, .10, .99), (.34, .11, .96), .03, BLACK)], mirror="x"),
               # front fairing with a plain number plate
               grp("fairing", [box("panel", [0, .34, .68], [.30, .035, .40], BLUE, rotate=[52, 0, 0], round=.5),
                               box("tip", [0, .19, .82], [.26, .05, .14], BLUE, rotate=[25, 0, 0], round=.5),
                               cyl("plate", P(0, .354, .698), .095, .03, "#f4c324", rotate=[52, 0, 0], round=.2)]),
               rod("fair_stay", (0, .09, .74), (0, .28, .70), .02, BLACK),
               grp("pod", [bx("p", .47, .66, .065, .22, -.30, .34, BLUE, round=.45), box("front_cut", [.6, .16, .36], [.4, .3, .2], BLUE_D, rotate=[0, 35, 0], mode="sub"),
                           bx("band", .655, .668, .12, .17, -.18, .18, "#f2f4f6", round=.3)], mirror="x")]
    seat = [grp("shell", [bx("o", -.23, .23, .09, .62, -.46, .08, KRED, round=.55), bx("i", -.175, .175, .165, 1.0, -.385, .2, "#a5231d", mode="sub", round=.55),
                          box("front_slope", [0, .62, .02], [.8, .5, .70], KRED, rotate=[38, 0, 0], mode="sub")]),
            box("back_pad", [0, .39, -.375], [.20, .30, .035], "#e14b3f", rotate=[-8, 0, 0], round=.6), box("seat_pad", [0, .17, -.20], [.24, .035, .26], "#e14b3f", round=.6)]
    rubber_grip = [grp("steering", [torus("rim", [0, 0, 0], .135, .024, BLACK, "z"), box("spoke", [0, 0, 0], [.25, .032, .018], STL_D, round=.3), box("spoke_low", [0, -.065, 0], [.032, .13, .018], STL_D, round=.3),
                                    cyl("boss", [0, 0, 0], .04, .045, STL_D, axis="z", round=.3)], at=[0, .53, .21], rotate=[42, 0, 0])]
    layers = {"Plastic": plastic, "Steel": steel, "Leather_seat": seat, "Rubber_grip": rubber_grip}
    parts = {}
    wheels(layers, parts, [(.58, .135, .66, .135, .15), (-.58, .135, .66, .135, .15), (.62, .155, -.62, .155, .22), (-.62, .155, -.62, .155, .22)], hub="#d3d8dd", grooves=2)
    mats = {n: ("rubber" if n.startswith("Rubber") else "steel") for n in layers}
    mats.update({"Plastic": "plastic", "Leather_seat": "leather"})
    hol = [n for n in mats if n.startswith("Rubber_wheel")]
    about = ("Low blue racing kart on a bare tube frame: rails, stubs with tie rods, rear axle, nose and side bars. Red bucket seat (a shell cut hollow and cut down in front), steering wheel on its column, "
             "single-cylinder engine with cooling fins, chain to a toothed sprocket, silencer, brake disc, two pedals, nose, fairing with a blank plate, side pods, four fat wheels.")
    return about, tags("go_kart", mats, parts, hol + ["Plastic"]), pack(layers, mats)

# ====================================================================== UFO
AL, AL_D, AL_L = "#c2c9d1", "#6f7883", "#dde2e8"
@design("vehicles/props/vehicles/ufo")
def ufo():
    hull = lathe("hull", [0, 1.0, 0], [P(0, -.34), P(.50, -.32), P(.62, -.25), P(1.05, -.17), P(1.56, -.06), P(1.62, -.02), P(1.62, .05), P(1.56, .09), P(1.15, .20), P(.86, .29), P(.82, .37), P(.74, .378), P(0, .384)], AL)
    st = [hull,
          cyl("cockpit", [0, 1.40, 0], .66, .30, AL_D, mode="sub"),
          grp("rim_groove", [cyl("o", [0, 0, 0], 1.75, .022, AL_D), cyl("i", [0, 0, 0], 1.585, .2, AL_D, mode="sub")], at=[0, 1.015, 0], mode="sub"),
          grp("seams", [box("s", [0, 0, 0], [.012, 1.2, 1.3], AL_D)], at=[0, 1.1, 0], repeat=rad(12, 1.30, "y"), mode="seam", blend=.014),
          grp("seams_low", [box("s", [0, 0, 0], [.012, .7, .9], AL_D)], at=[0, .72, 0], repeat=rad(8, 1.0, "y"), mode="seam", blend=.014),
          cyl("ring_seam", [0, 1.2, 0], 1.14, .5, AL_D, mode="seam", blend=.014),
          grp("collar", [cyl("o", [0, 1.385, 0], .80, .07, AL_L, round=.25), cyl("i", [0, 1.385, 0], .685, .2, AL_L, mode="sub")]),
          grp("rivets", [ball("r", [0, 0, 0], .045, AL_D)], at=[0, 1.42, 0], repeat=rad(16, .745, "y")),
          grp("studs", [cyl("base", [0, 0, 0], .06, .035, AL_D, round=.3), ball("top", [0, .02, 0], .07, AL_L)], at=[0, 1.215, 0], repeat=rad(12, 1.12, "y")),
          # under side: ring and emitter
          torus("under_ring", [0, .725, 0], .72, .055, AL_L, "y"), cyl("emitter_cup", [0, .66, 0], .42, .10, AL_D, mode="sub"),
          torus("inner_ring", [0, .70, 0], .28, .035, AL_L, "y")]
    st.append(grp("legs", [rod("strut", (0, .86, -.20), (0, .09, .14), .055, AL_L, rd=.3), rod("sleeve", (0, .86, -.20), (0, .50, -.015), .078, AL_D, rd=.2),
                           rod("brace", (0, .80, -.48), (0, .40, .0), .032, AL_D), ball("hip", [0, .86, -.20], .18, AL_D), ball("ankle", [0, .11, .13], .13, AL_D),
                           lathe("pad", [0, .045, .14], [P(0, -.047), P(.20, -.045), P(.21, -.02), P(.12, .02), P(.05, .05), P(0, .053)], AL_L),
                           box("fin", [0, .80, -.24], [.09, .16, .34], AL, round=.3)], at=[0, 0, 0], repeat=rad(3, 1.02, "y")))
    # seat and console under the dome
    seat = [cyl("floor", [0, 1.27, 0], .62, .05, AL_D), bx("base", -.11, .11, 1.27, 1.43, -.27, -.05, "#3a4048", round=.2),
            bx("cush", -.19, .19, 1.41, 1.50, -.32, .04, "#d8552e", round=.45), box("back", [0, 1.66, -.34], [.36, .42, .11], "#d8552e", rotate=[-10, 0, 0], round=.45), box("head", [0, 1.90, -.385], [.20, .14, .09], "#d8552e", round=.5),
            box("console", [0, 1.44, .34], [.62, .16, .20], "#3a4048", rotate=[24, 0, 0], round=.3), bx("leg", -.14, .14, 1.27, 1.42, .30, .40, "#3a4048"),
            grp("knobs", [ball("k", [0, 0, 0], .07, "#2fd17a")], at=[-.14, 1.535, .325], repeat=lin(3, 1, 1, .14, 0, 0)),
            rod("stick", (.18, 1.50, .28), (.19, 1.66, .20), .022, AL_L), ball("stick_knob", [.19, 1.67, .195], .08, "#e0261f")]
    st += seat
    dome = [lathe("dome", [0, 1.4, 0], [P(.70, -.03), P(.705, .10), P(.675, .30), P(.59, .50), P(.44, .66), P(.23, .76), P(0, .79)], "#a9d8ea"),
            lathe("inside", [0, 1.4, 0], [P(.672, -.08), P(.677, .10), P(.648, .29), P(.566, .48), P(.42, .635), P(.22, .733), P(0, .762)], "#a9d8ea", mode="sub")]
    cols = ("#ffd23a", "#ff5a46", "#46e0a0", "#48b8ff")
    lamps = [grp(f"lamps{i}", [cyl("bezel", [0, 0, 0], .085, .06, "#4a515b", axis="z", round=.3), ball("lamp", [0, 0, .028], [.12, .12, .09], c)],
                 at=[0, 1.015, 0], rotate=[0, i*22.5, 0], repeat=None) for i, c in enumerate(())]
    for i, c in enumerate(cols):
        lamps.append(grp(f"ring{i}", [grp("r", [cyl("bezel", [0, 0, 0], .085, .06, "#4a515b", axis="z", round=.3), ball("lamp", [0, 0, .03], [.12, .12, .09], c)], at=[0, 1.015, 0], repeat=rad(4, 1.615, "y"))], rotate=[0, i*22.5+11, 0]))
    lamps += [lathe("emitter", [0, .665, 0], [P(0, -.09), P(.10, -.075), P(.18, -.03), P(.20, .02), P(.20, .07)], "#7fe8ff")]
    layers = {"Aluminium": st, "Clear_glass": dome, "Plastic_lights": lamps}
    mats = {"Aluminium": "aluminium", "Clear_glass": "clear_glass", "Plastic_lights": "plastic"}
    about = ("Flying saucer on three legs. Mass: one lathed hull, sharp at the rim. Cut: cockpit well, rim groove, underside emitter cup; panel seams radial and in a ring. Added: dome collar with rivets, studs, "
             "sixteen rim lamps in four colours, underside rings and a glowing emitter, braced legs with round feet, and under the glass dome a seat and a small console.")
    return about, tags("ufo", mats, hollow=["Aluminium"]), pack(layers, mats)

# ====================================================================== WINDMILL
BR, BR_D, BR_L, WW, WW_D, GR = "#a85238", "#6f3326", "#bd684a", "#ece9df", "#a9a698", "#2f6b4a"
@design("everyday/architecture/buildings/windmill")
def windmill():
    R0, R1, H = 3.0, 1.85, 9.3
    rr = lambda y: R0+(R1-R0)*y/H
    tower = [lathe("tower", [0, 0, 0], [P(R0, 0), P(R1, H)], BR),
             grp("courses", [grp("ring", [lathe("o", [0, 0, 0], [P(R0+.6, -.02), P(R0+.6, .02)], BR_D), lathe("i", [0, 0, 0], [P(rr(y)-.025, -.1), P(rr(y)-.025, .1)], BR_D, mode="sub")], at=[0, r5(y), 0], mode="add") for y in [ .9+.55*i for i in range(15)]], mode="sub")]
    def face(n, y, a, kids): return grp(n, kids, at=[0, y, 0], rotate=[0, a, 0])
    stone = [cyly("plinth", 0, .45, R0+.12, "#8d8a83", round=.08), cyly("plinth_in", -.1, .6, R0-.5, "#8d8a83", mode="sub")]
    def arch_cut(w, h, r, d, c): return [bx("o", -w/2, w/2, 0, h, r-d, r+1.2, c), cylz("a", r-d, r+1.2, w/2, c, y=h)]
    def arch_stone(w, h, r, c, t=.13):
        return [grp("frame", [bx("o", -w/2-t, w/2+t, 0, h, r-.4, r+.07, c), cylz("a", r-.4, r+.07, w/2+t, c, y=h), grp("i", [*arch_cut(w, h, r, 1.5, c)], mode="sub")])]
    lum, door, dframe = [], [], []
    doors = [("door", .0, 0, 1.1, 1.75), ("door_up", 4.12, 0, .9, 1.55)]
    wins = [(1.4, 90, .6, .8), (1.4, -90, .6, .8), (1.4, 180, .6, .8), (6.3, 0, .6, .8), (6.3, 90, .6, .8), (6.3, -90, .6, .8), (6.3, 180, .6, .8), (2.3, 45, .5, .65), (2.3, -45, .5, .65), (8.0, 45, .45, .55), (8.0, -135, .45, .55)]
    for n, y, a, w, h in doors:
        r = rr(y)
        tower.append(face(f"{n}_hole", y, a, arch_cut(w, h, r, .35, "#3a2620"))); tower[-1]["mode"] = "sub"
        dframe.append(face(f"{n}_frame", y, a, arch_stone(w, h, r-.04, WW)))
    for i, (y, a, w, h) in enumerate(wins):
        r = rr(y+h*.5)
        tower.append(face(f"win{i}_hole", y, a, arch_cut(w, h, r, .3, "#3a2620"))); tower[-1]["mode"] = "sub"
        dframe.append(face(f"win{i}_frame", y, a, arch_stone(w, h, r-.04, WW, .1)+[bx("mull", -.03, .03, 0, h+w/2, r-.24, r-.14, WW), bx("tran", -w/2, w/2, h*.6-.03, h*.6+.03, r-.24, r-.14, WW),
                                                              bx("sill", -w/2-.17, w/2+.17, -.12, .03, r-.3, r+.17, "#8d8a83"), bx("pane", -w/2-.02, w/2+.02, -.02, h+.02, r-.31, r-.23, "#35506a"),
                                                              cylz("pane_top", r-.31, r-.23, w/2+.02, "#35506a", y=h)]))
    for n, y, a, w, h in doors:
        r = rr(y)
        leaf = [bx("o", -w/2-.01, w/2+.01, .0, h, r-.27, r-.17, GR), cylz("a", r-.27, r-.17, w/2+.01, GR, y=h),
                grp("planks", [bx("j", -.012, .012, -.1, h+w, r-.19, r, "#1f4a33")], repeat=lin(4, 1, 1, w/4.4, 0, 0), mode="sub"),
                grp("bands", [bx("b", -w/2+.02, w/2-.12, -.035, .035, r-.19, r-.145, "#2a2c2e")], at=[0, h*.5, 0], repeat=lin(1, 2, 1, 0, h*.55, 0)),
                ball("knob", [w*.28, h*.55, r-.15], .09, "#c9a23a")]
        (door if n == "door" else lum).append(face(f"{n}_leaf", y, a, leaf))
    tower.append(cyly("inside", .2, 8.8, 1.3, "#5a3a2c", mode="sub"))
    # gallery: deck ring, braces, posts and rails
    GY = 4.12; RG = 3.45; N = 16
    deck = [grp("deck", [cyly("o", GY-.20, GY, RG, WW, round=.05), lathe("i", [0, 0, 0], [P(rr(GY-.3)-.05, GY-.4), P(rr(GY+.1)-.05, GY+.1)], WW, mode="sub")]),
            grp("boards", [bx("j", -.012, .012, GY-.02, GY+.2, -.6, .6, WW_D)], repeat=rad(32, 2.95, "y"), mode="seam", blend=.02),
            grp("braces", [rod("strut", (0, -1.35, -.90), (0, -.16, .0), .075, WW, rd=.1), rod("arm", (0, -.24, -1.05), (0, -.24, .10), .065, WW, rd=.1)], at=[0, GY, 0], repeat=rad(N, RG-.35, "y")),
            grp("posts", [rod("post", (0, -.02, 0), (0, 1.0, 0), .055, WW), ball("cap", [0, 1.02, 0], .16, WW)], at=[0, GY, 0], repeat=rad(N, RG-.12, "y")),
            torus("rail", [0, GY+.92, 0], RG-.12, .065, WW, "y"), torus("rail_mid", [0, GY+.5, 0], RG-.12, .04, WW, "y")]
    # cap
    CY = 9.3
    cap = [lathe("dome", [0, CY, 0], [P(2.18, 0), P(2.22, .2), P(2.14, .9), P(1.82, 1.55), P(1.25, 2.05), P(.55, 2.35), P(0, 2.42)], "#4d6b5c"),
           grp("boards", [bx("j", -.014, .014, CY+.25, CY+2.6, -.9, .9, "#35493f")], repeat=rad(18, 1.8, "y"), mode="seam", blend=.035),
           torus("curb", [0, CY+.1, 0], 2.18, .15, WW, "y"),
           lathe("finial", [0, CY+2.38, 0], [P(.17, -.05), P(.08, .12), P(.19, .3), P(.06, .48), P(.02, .75)], WW),
           # breast housing for the wind shaft
           bx("breast", -.68, .68, CY+.15, CY+1.35, 1.2, 2.45, "#4d6b5c", round=.2), box("breast_roof", [0, CY+1.38, 1.85], [1.55, .14, 1.4], WW, rotate=[12, 0, 0], round=.2),
           cylz("shaft", 2.2, 3.55, .24, "#4a3525", y=CY+.7, round=.1),
           grp("tail", [rod("beam", (.95, CY+.25, -1.7), (1.55, CY-.15, -3.3), .11, WW, rd=.1), rod("long", (1.5, CY-.1, -3.2), (.22, GY+.35, -3.72), .09, WW, rd=.1)], mirror="x"),
           rod("tail_pole", (0, CY+.3, -2.0), (0, GY+.25, -3.75), .13, WW, rd=.1), rod("tail_cross", (-1.55, CY-.15, -3.3), (1.55, CY-.15, -3.3), .10, WW, rd=.1),
           cylx("winch", -.42, .42, .15, "#4a3525", y=GY+.55, z=-3.70), grp("winch_side", [bx("s", .3, .42, GY-.05, GY+.75, -3.82, -3.58, WW)], mirror="x"),
           bx("tail_foot", -.45, .45, GY-.18, GY+.0, -3.85, -3.2, WW)]
    # sails: one built about the hub centre, pointing up, then turned four times
    HY, HZ = CY+.7, 3.62
    mid = 3.1
    def bars(n, y0, y1, a):
        m = max(1, round((y1-y0)/.42))
        return grp(n, [bx("edge", .91, 1.02, y0-mid, y1-mid, -.055, .055, "#8a5a32"), bx("inner", .46, .55, y0-mid, y1-mid, -.055, .055, "#8a5a32"),
                       grp("rows", [bx("bar", .05, .99, -.05, .05, -.05, .05, "#9b6a3e")], at=[0, (y0+y1)/2-mid, 0], repeat=lin(1, m+1, 1, 0, (y1-y0)/m, 0))],
                   at=[0, 0, 0], rotate=[0, a, 0])
    sail = [bx("stock", -.11, .11, .0-mid, 5.95-mid, -.10, .10, "#6e4426", round=.15), bars("lat1", 1.15, 2.78, 6), bars("lat2", 2.72, 4.38, 10), bars("lat3", 4.32, 5.95, 14)]
    sails = [grp("sails", sail, at=[0, HY, HZ], repeat=rad(4, mid, "z")),
             cylz("hub", HZ-.2, HZ+.28, .42, "#4a3525", y=HY, round=.15), cylz("hub_cap", HZ+.2, HZ+.42, .2, "#c9a23a", y=HY, round=.4)]
    canvas = [grp("furled", [sweep("roll", [(-.16, 1.2-mid, .07, .09), (-.19, 2.4-mid, .08, .12), (-.17, 3.8-mid, .08, .10), (-.19, 5.0-mid, .08, .12), (-.15, 5.8-mid, .07, .08)], "#e8dcc0", sub=3),
                             grp("ties", [bx("t", -.33, .04, -.025, .025, -.06, .23, "#8a7a5c", round=.3)], at=[0, 3.5-mid, 0], repeat=lin(1, 5, 1, 0, 1.05, 0))], at=[0, HY, HZ], repeat=rad(4, mid, "z"))]
    # rotate every sail quarter off the vertical
    for g in (sails[0], canvas[0]): g.pop("repeat")
    wrap = lambda g: grp(g["name"]+"_cross", [grp("turn", [grp("q", [{**g, "at": [0, mid, 0]}], repeat=None)], at=[0, 0, 0])])
    def cross(g):
        inner = {**g, "at": [0, 0, 0], "repeat": rad(4, mid, "z")}
        return grp(g["name"]+"_cross", [inner], at=[0, HY, HZ], rotate=[0, 0, 45])
    sails[0] = cross(sails[0]); canvas[0] = cross(canvas[0])
    layers = {"Brick": tower, "Stone": stone, "Lumber": deck+cap+dframe+lum, "Lumber_door": door, "Lumber_sails": sails, "Canvas_sails": canvas}
    mats = {"Brick": "brick", "Stone": "stone", "Lumber": "lumber", "Lumber_door": "lumber", "Lumber_sails": "lumber", "Canvas_sails": "canvas"}
    parts = {"sails": spin(["Lumber_sails", "Canvas_sails"], (0, HY, HZ), (0, 0, 1)), "door": hinge(["Lumber_door"], (-.55, 0, rr(0)-.2))}
    about = ("Dutch tower mill: round tapered brick tower with course grooves, arched doors at the ground and on the gallery, framed windows, white gallery on raking braces with posts and two rails, "
             "green boarded cap with a finial, wind shaft, tail beams down to a winch, four lattice sails in three twisted bays with furled cloth.")
    return about, tags("windmill", mats, parts, ["Brick"]), pack(layers, mats)

# ====================================================================== IGLOO
SN, SN_D, SN_L = "#eef4f9", "#a9c3da", "#fbfdff"
@design("everyday/architecture/buildings/igloo")
def igloo():
    R, H = 1.84, 2.18
    ys = [0, .36, .70, 1.02, 1.31, 1.57, 1.80, 1.98, 2.18]
    rr = lambda y: R*math.sqrt(max(0, 1-(y/(H+.03))**2.1))
    prof = [P(rr(0)-.03, -.12)]
    for a, b in zip(ys[:6], ys[1:7]):
        h = b-a
        prof += [P(rr(a)+.004, a+h*.2), P(rr(b)+.004, b-h*.2), P(rr(b)-.02, b)]
    prof += [P(rr(1.94)-.01, 1.93), P(.42, 2.14), P(0, H+.02)]
    dome = [lathe("dome", [0, 0, 0], prof, SN)]
    rng = random.Random(5)
    for i, (a, b) in enumerate(zip(ys[:-2], ys[1:-1])):
        rm = rr((a+b)/2); n = max(5, round(2*math.pi*rm/.62))
        dome.append(grp(f"heads{i}", [grp("r", [box("j", [0, 0, 0], [.022, b-a-.01, .34], SN_D)], at=[0, (a+b)/2, 0], repeat=rad(n, r5(rm+.02), "y"))], rotate=[0, r5((i*47) % (360/n)), 0], mode="seam", blend=.035, chamfer=True))
    # the courses climb: tilt the whole coursing a little
    body = grp("courses", dome, rotate=[0, 0, 2.2])
    TZ0, TZ1 = .9, 2.66
    def arch(n, r, z0, z1, hh, c, **k): return grp(n, [bx("o", -r, r, -.2, hh, z0, z1, c), cylz("a", z0, z1, r, c, y=hh)], **k)
    tunnel = arch("tunnel", .78, TZ0, TZ1, .45, SN)
    snow = [body, bx("floor_cut", -3, 3, -1, 0, -3, 3, SN, mode="sub"), tunnel,
            grp("rings", [grp("o", [bx("o", -.9, .9, -.2, .45, -.012, .012, SN_D), cylz("a", -.012, .012, .9, SN_D, y=.45)])], at=[0, 0, 2.02], repeat=lin(1, 1, 3, 0, 0, .38), mode="seam", blend=.035, chamfer=True),
            grp("vouss", [box("j", [0, 0, 0], [.02, .42, .9], SN_D)], at=[0, .45, 2.3], repeat=rad(7, .68, "z"), mode="seam", blend=.03, chamfer=True),
            bx("leg_joint", -1, 1, .22, .24, 1.8, 2.8, SN_D, mode="seam", blend=.03, chamfer=True),
            grp("hollow", [lathe("d", [0, 0, 0], [P(1.52, -.1), P(rr(.34)-.3, .34), P(rr(.96)-.3, .96), P(rr(1.47)-.28, 1.45), P(0, 1.72)], SN_D)], mode="sub"),
            arch("door", .50, .6, 2.72, .45, SN_D, mode="sub")]
    # snow heaped at the foot
    drifts = []
    for i in range(11):
        a = math.radians(38+i*28.5+rng.uniform(-6, 6)); r = R+rng.uniform(-.08, .0)
        drifts.append(oval(f"drift{i}", (r*math.sin(a), 0, r*math.cos(a)), rng.uniform(.7, 1.1), rng.uniform(.14, .26), rng.uniform(.45, .65), SN_L, rotate=[0, math.degrees(a), 0], blend=.06))
    drifts += [oval(f"door_drift{s}", (s*.88, 0, 2.12+.15*s), .5, .2, .8, SN_L, blend=.06) for s in (1, -1)]
    snow.append(grp("drifts", drifts, blend=.05))
    snow.append(bx("extent", -2.12, 2.12, -.5, 3, -2.1, 2.74, SN, mode="intersect"))
    snow += [bx("floor_cut3", -4, 4, -1, 0, -4, 4, SN, mode="sub"), bx("way", -.49, .49, 0, .5, 1.0, 2.72, SN_D, mode="sub")]
    layers = {"Snow": snow}
    about = ("Igloo of snow blocks: pillowy courses that lean in and climb a little, staggered joints in each, a crown stone, an arched tunnel built of rings and wedge blocks, "
             "a real opening into the hollow inside, drifts at the foot.")
    return about, tags("igloo", {"Snow": "snow"}, hollow=["Snow"]), pack(layers, {"Snow": "snow"})


# ====================================================================== shared: shingled gable roof (ridge along z)
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [P(*q) for q in pts], "color": c, "blend": blend, "curvature": k.pop("curvature", 1), **k}
def shingle_roof(y_top, half, rise, length, rows, cols, tones, t=.035, over=.05):
    """Both slopes: ridge at height y_top, eaves `half` out and `rise` below. Rows of shingles with gaps, staggered; a board deck under them; ridge cap."""
    sl = math.hypot(half, rise); ang = math.degrees(math.atan2(rise, half)); rw = sl/rows; cw = length/cols
    kids = [bx("deck", 0, sl, -t, .004, -length/2+.015, length/2-.015, tones[1])]
    for i in range(rows):
        row = [bx("row", -(.012 if i else 0), rw+.02, 0, t*.6, -length/2, length/2, tones[i % 2], round=.15)]
        row.append(grp("slots", [bx("slot", rw*.15, rw+.2, -.001, .2, -.006, .006, tones[1])], at=[0, 0, r5(cw/4 if i % 2 else -cw/4)], repeat=lin(1, 1, cols+1, 0, 0, r5(cw)), mode="sub"))
        kids.append(grp(f"row{i}", row, at=[r5(i*rw), r5(.002), 0], rotate=[0, 0, 3.0]))
    cap = [rod("cap", (0, y_top+t*.9, -length/2-.005), (0, y_top+t*.9, length/2+.005), t*.95, tones[1], rd=.3)]
    return [grp("slopes", [grp("slope", kids, at=[0, y_top, 0], rotate=[0, 0, r5(-ang)])], mirror="x"), *cap]
def gable_block(n, halfw, y0, eave, peak, z0, z1, c, **k):
    """Wall block with a pointed top."""
    ang = math.degrees(math.atan2(peak-eave, halfw)); B = 6
    cut = lambda sx: box(f"cut{sx}", P(sx*sn(ang)*B/2, peak+cs(ang)*B/2, (z0+z1)/2), [B, B, B], c, rotate=[0, 0, r5(-sx*ang)], mode="sub")
    return grp(n, [bx("block", -halfw, halfw, y0, peak+.1, z0, z1, c), cut(1), cut(-1)], **k)

# ====================================================================== CHICKEN COOP
WAL, WAL_D, TRIM, ROOF, ROOF_D, INSIDE, STRAW = "#c48a4d", "#8a5b2e", "#8f5f33", "#c2402f", "#8f2c22", "#4a2f1c", "#e8c35a"
@design("everyday/architecture/buildings/chicken_coop")
def chicken_coop():
    Y0, EV, PK = .55, 1.36, 1.84; HW, HD, T = .62, .50, .05
    shell = [gable_block("walls", HW, Y0, EV, PK, -HD, HD, WAL),
             gable_block("inside", HW-T, Y0+T, EV-.02, PK-.07, -HD+T, HD-T, INSIDE, mode="sub"),
             # board joints
             grp("j_fb", [bx("j", -.007, .007, Y0+.02, PK+.1, -HD-.02, -HD+.012, WAL_D)], repeat=lin(9, 1, 1, .135, 0, 0), mode="sub"),
             grp("j_fb2", [bx("j", -.007, .007, Y0+.02, PK+.1, HD-.012, HD+.02, WAL_D)], repeat=lin(9, 1, 1, .135, 0, 0), mode="sub"),
             grp("j_side", [bx("j", -HW-.02, -HW+.012, Y0+.02, EV+.05, -.007, .007, WAL_D)], repeat=lin(1, 1, 7, 0, 0, .135), mode="sub"),
             grp("j_side2", [bx("j", HW-.012, HW+.02, Y0+.02, EV+.05, -.007, .007, WAL_D)], repeat=lin(1, 1, 7, 0, 0, .135), mode="sub"),
             grp("door_hole", [bx("o", -.37, -.03, Y0+.03, .93, .3, .7, INSIDE), cylz("a", .3, .7, .17, INSIDE, x=-.2, y=.93)], mode="sub"),
             bx("front_window", .10, .48, .88, 1.20, .3, .7, INSIDE, mode="sub"),
             bx("side_window", -.8, -.4, .90, 1.18, -.20, .20, INSIDE, mode="sub"),
             cylz("vent_f", .3, .7, .085, INSIDE, y=1.56, mode="sub"), cylz("vent_b", -.7, -.3, .085, INSIDE, y=1.56, mode="sub")]
    def frame(n, x0, x1, y0, y1, z0, z1, t=.035): return grp(n, [bx("o", x0-t, x1+t, y0-t, y1+t, z0, z1, TRIM, round=.1), bx("i", x0, x1, y0, y1, z0-.2, z1+.2, TRIM, mode="sub")])
    wood = [frame("win_frame", .10, .48, .88, 1.20, .49, .53),
            grp("side_frame", [bx("o", -HW-.03, -HW+.01, .865, 1.215, -.235, .235, TRIM, round=.1), bx("i", -1, 0, .90, 1.18, -.20, .20, TRIM, mode="sub")]),
            grp("door_frame", [bx("o", -.41, .01, Y0, .93, .49, .53, TRIM), cylz("a", .49, .53, .21, TRIM, x=-.2, y=.93),
                               grp("i", [bx("o", -.37, -.03, Y0-.1, .93, .3, .7, TRIM), cylz("a", .3, .7, .17, TRIM, x=-.2, y=.93)], mode="sub")]),
            torus("vent_rim_f", [0, 1.56, HD+.008], .10, .018, TRIM, "z"), torus("vent_rim_b", [0, 1.56, -HD-.008], .10, .018, TRIM, "z"),
            grp("corner", [bx("post", HW-.035, HW+.022, Y0-.03, EV-.01, HD-.035, HD+.022, TRIM, round=.15), bx("post_b", HW-.035, HW+.022, Y0-.03, EV-.01, -HD-.022, -HD+.035, TRIM, round=.15)], mirror="x"),
            grp("sill", [bx("fr", -HW-.035, HW+.035, Y0-.075, Y0+.012, HD-.05, HD+.035, TRIM, round=.15), bx("bk", -HW-.035, HW+.035, Y0-.075, Y0+.012, -HD-.035, -HD+.05, TRIM, round=.15)]),
            grp("sill_side", [bx("s", HW-.05, HW+.035, Y0-.07, Y0+.008, -HD, HD, TRIM, round=.1)], mirror="x"),
            # legs and braces
            grp("legs", [bx("front", HW-.11, HW-.02, .0, Y0, HD-.11, HD-.02, WAL_D, round=.1), bx("back", HW-.11, HW-.02, 0, Y0, -HD+.02, -HD+.11, WAL_D, round=.1),
                         rod("brace_a", (HW-.065, .08, HD-.065), (HW-.065, .46, -HD+.065), .022, TRIM), rod("brace_b", (HW-.065, .46, HD-.065), (HW-.065, .08, -HD+.065), .022, TRIM)], mirror="x"),
            rod("brace_back", (-HW+.065, .10, -HD+.065), (HW-.065, .44, -HD+.065), .022, TRIM), rod("brace_back2", (-HW+.065, .44, -HD+.065), (HW-.065, .10, -HD+.065), .022, TRIM),
            # ramp with cleats
            grp("ramp", [bx("plank", -.17, .17, -.022, .018, 0, 1.10, WAL, round=.1),
                         grp("cleats", [bx("cleat", -.165, .165, .012, .045, -.022, .022, WAL_D, round=.25)], at=[0, 0, .57], repeat=lin(1, 1, 8, 0, 0, .128)),
                         bx("joint", -.004, .004, .0, .05, -.1, 1.2, WAL_D, mode="seam", blend=.008)], at=[-.2, Y0+.015, HD+.02], rotate=[30.6, 0, 0])]
    # nest box on the +x side
    X0, X1 = HW-.01, HW+.34
    nest = [bx("box", X0, X1, .62, .93, -.36, .36, WAL, round=.04),
            box("top_cut", P((X0+X1)/2, .93+.5, 0), [1.0, 1.0, 1.2], WAL, rotate=[0, 0, -20], mode="sub") if False else box("top_cut", P(X0+.5*sn(20), .985+.5*cs(20), 0), [2, 1.0, 1.2], WAL, rotate=[0, 0, -20], mode="sub"),
            bx("cavity", X0+.04, X1-.04, .66, 1.1, -.32, .32, INSIDE, mode="sub"),
            grp("joints", [bx("j", X1-.012, X1+.02, .61, 1.0, -.006, .006, WAL_D)], repeat=lin(1, 1, 5, 0, 0, .135), mode="sub"),
            bx("plank_line", X0, X1+.02, .745, .757, -.4, .4, WAL_D, mode="seam", blend=.008)]
    shell.append(grp("nest", nest))
    wood += [rod("nest_brace", (X1-.06, .63, .30), (HW-.02, .40, .30), .022, TRIM), rod("nest_brace2", (X1-.06, .63, -.30), (HW-.02, .40, -.30), .022, TRIM)]
    cx, cy = (X0+X1)/2, .985-math.tan(math.radians(20))*(X1-X0)/2
    lid_wood = [grp("lid", [bx("board", -.20, .23, -.004, .032, -.39, .39, WAL, round=.12), grp("batten", [bx("b", -.16, .20, .028, .05, -.022, .022, TRIM, round=.2)], repeat=lin(1, 1, 3, 0, 0, .28))], at=[cx, r5(cy+.003), 0], rotate=[0, 0, -20])]
    lid_tile = [grp("lid_roof", [bx("sheet", -.205, .245, .046, .068, -.40, .40, ROOF, round=.2),
                                 grp("rows", [bx("r", -.008, .008, .056, .10, -.45, .45, ROOF_D)], at=[.02, 0, 0], repeat=lin(3, 1, 1, .13, 0, 0), mode="sub"),
                                 grp("cuts", [bx("c", -.3, .3, .056, .10, -.006, .006, ROOF_D)], repeat=lin(1, 1, 6, 0, 0, .125), mode="sub")], at=[cx, r5(cy+.003), 0], rotate=[0, 0, -20])]
    roof = shingle_roof(PK+.045, HW+.13, (HW+.13)*(PK-EV)/HW, 2*HD+.22, 6, 9, (ROOF, ROOF_D), .04)
    wire = [grp("bars_v", [bx("v", -.009, .009, .87, 1.21, .475, .495, "#9aa1a8")], at=[.29, 0, 0], repeat=lin(4, 1, 1, .085, 0, 0)),
            grp("bars_h", [bx("h", .09, .49, -.009, .009, .48, .50, "#9aa1a8")], at=[0, 1.04, 0], repeat=lin(1, 3, 1, 0, .085, 0)),
            grp("side_v", [bx("v", -HW+.005, -HW+.025, .89, 1.19, -.009, .009, "#9aa1a8")], at=[0, 0, 0], repeat=lin(1, 1, 3, 0, 0, .10)),
            bx("side_h", -HW+.008, -HW+.022, 1.031, 1.049, -.21, .21, "#9aa1a8")]
    rng = random.Random(3)
    straw = [oval("floor_straw", (-.18, Y0+.05, .26), .5, .11, .34, STRAW)]
    for i in range(16):
        x = rng.uniform(-.40, .0); z = rng.uniform(.18, .42); straw.append(rod(f"s{i}", (x, Y0+.08, z), (x+rng.uniform(-.14, .14), Y0+rng.uniform(.09, .15), z+rng.uniform(-.1, .12)), .008, "#f2d478" if i % 2 else STRAW))
    for i, (x, z) in enumerate(((-.34, .50), (-.27, .52), (-.12, .515), (-.06, .49))):
        straw.append(rod(f"hang{i}", (x, Y0+.07, z-.12), (x+rng.uniform(-.06, .06), Y0+rng.uniform(-.02, .03), z+.07), .010, "#f2d478"))
    layers = {"Lumber": shell, "Wood": wood, "Roof_tile": roof, "Straw": straw, "Wood_lid": lid_wood, "Roof_tile_lid": lid_tile, "Steel_wire": wire}
    mats = {"Lumber": "lumber", "Wood": "wood", "Roof_tile": "roof_tile", "Straw": "straw", "Wood_lid": "wood", "Roof_tile_lid": "roof_tile", "Steel_wire": "steel"}
    parts = {"lid": hinge(["Wood_lid", "Roof_tile_lid"], (X0, .99, 0), (0, 0, 1))}
    about = ("Board chicken coop on four braced legs: gabled house, hollow, with an arched door, wired windows and round vents, red shingled roof; ramp with cleats down from the door; "
             "nest box on the side with a sloped lid that lifts; straw inside.")
    return about, tags("chicken_coop", mats, parts, ["Lumber"]), pack(layers, mats)

# ====================================================================== DOGHOUSE
RD, RD_D, BL1, BL2, WHT = "#c8392e", "#8c241d", "#2f6fc0", "#21518f", "#f3efe2"
@design("everyday/props/garden/doghouse")
def doghouse():
    HW, HD, EV, PK, T = .44, .50, .74, 1.08, .045
    def arch(n, w, sp, z0, z1, c, y0=.0, **k): return grp(n, [bx("o", -w, w, y0, sp, z0, z1, c), cylz("a", z0, z1, w, c, y=sp)], **k)
    walls = [gable_block("walls", HW, .06, EV, PK, -HD, HD, RD),
             gable_block("inside", HW-T, .09, EV-.015, PK-.065, -HD+T, HD-T, "#5a2019", mode="sub"),
             grp("boards", [grp("j", [bx("o", -HW-.05, HW+.05, -.006, .006, -HD-.05, HD+.05, RD_D), bx("i", -HW+.011, HW-.011, -.1, .1, -HD+.011, HD-.011, RD_D, mode="sub")])], at=[0, .565, 0], repeat=lin(1, 8, 1, 0, .122, 0), mode="sub"),
             arch("door", .215, .42, .3, .8, "#5a2019", y0=.09, mode="sub")]
    trim = [grp("corner", [bx("f", HW-.035, HW+.02, .06, EV-.005, HD-.035, HD+.02, RD_D, round=.2), bx("b", HW-.035, HW+.02, .06, EV-.005, -HD-.02, -HD+.035, RD_D, round=.2)], mirror="x"),
            grp("door_trim", [arch("o", .265, .42, HD-.015, HD+.028, WHT, y0=.075), arch("i", .215, .42, .3, .8, WHT, y0=-.1, mode="sub")])]
    bone = [rod("shaft", (-.11, .80, HD+.032), (.11, .80, HD+.032), .030, WHT, rd=.2),
            grp("ends", [ball("u", [.115, .830, HD+.032], [.075, .072, .056], WHT), ball("l", [.115, .770, HD+.032], [.075, .072, .056], WHT, blend=.015)], mirror="x"),
            grp("nails", [ball("n", [.065, .80, HD+.062], .02, "#8a8f94")], mirror="x")]
    floor = [bx("deck", -HW-.035, HW+.035, .045, .095, -HD-.035, HD+.07, "#a8733f", round=.15),
             grp("planks", [bx("j", -.005, .005, .082, .12, -HD-.1, HD+.1, "#6e4824")], repeat=lin(6, 1, 1, .13, 0, 0), mode="sub"),
             grp("feet", [bx("f", HW-.09, HW+.01, 0, .06, HD-.08, HD+.04, "#6e4824", round=.2), bx("b", HW-.09, HW+.01, 0, .06, -HD-.01, -HD+.11, "#6e4824", round=.2)], mirror="x")]
    hw = HW+.12
    roof = shingle_roof(PK+.045, hw, hw*(PK-EV)/HW, 2*HD+.2, 5, 7, (BL1, BL2), .042)
    layers = {"Lumber": walls, "Lumber_roof": roof, "Lumber_trim": trim + bone, "Lumber_floor": floor}
    mats = {k: "lumber" for k in layers}
    about = ("Red board doghouse: hollow, with an open arched doorway in a white surround, a white bone over it, horizontal boards, blue shingled gable roof with a ridge roll, plank floor on four feet.")
    return about, tags("doghouse", mats, hollow=["Lumber"]), pack(layers, mats)

# ====================================================================== VOLCANO
@design("everyday/props/nature/volcano")
def volcano():
    prof = [(4.15, -.05), (3.75, .35), (3.0, 1.35), (2.3, 2.5), (1.8, 3.6), (1.48, 4.6), (1.36, 5.15), (1.1, 5.35), (0, 5.36)]
    def rs(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/max(y1-y0, 1e-6)
        return prof[-2][0]
    ROCK, ROCK_D, ROCK_L, DEEP = "#73574a", "#57423a", "#86695a", "#3a2019"
    rng = random.Random(11)
    def path(a, y, r_off, rad_, wob):
        return (( rs(y)+r_off)*math.sin(math.radians(a+wob)), y, (rs(y)+r_off)*math.cos(math.radians(a+wob)), rad_)
    cone = [lathe("cone", [0, 0, 0], [P(*q) for q in prof], ROCK)]
    N = 9; flows = []
    for i in range(N):
        a = i*360/N+rng.uniform(-9, 9)
        ridge_a = a+180/N+rng.uniform(-6, 6)
        top = rng.uniform(3.7, 4.6)
        ys_ = [top, top*.74, top*.5, top*.27, .12]
        cone.append(spl(f"ridge{i}", [path(ridge_a, y, -.17-.02*j, .15+.085*j, rng.uniform(-7, 7)) for j, y in enumerate(ys_)], ROCK_L if i % 2 else ROCK, blend=.28))
    gul = []
    for i in range(N):
        a = i*360/N+rng.uniform(-6, 6)
        ys_ = [5.45, 4.5, 3.4, 2.3, 1.2, rng.uniform(.0, .5)]
        wob = [rng.uniform(-11, 11) for _ in ys_]; wob[0] *= .3
        pts = [path(a, y, .14+.018*j, .22+.05*j, wob[j]) for j, y in enumerate(ys_)]
        gul.append(spl(f"gully{i}", pts, ROCK_D, blend=.22, mode="sub"))
        if i % 2 == 0: flows.append((i, a, ys_, wob))
        if i % 3 == 1:    # a side gully joining from halfway
            gul.append(spl(f"fork{i}", [path(a+19, 3.0, .13, .14, 0), path(a+11, 2.2, .12, .19, wob[3]*.5), path(a, 1.2, .13, .24, wob[4])], ROCK_D, blend=.18, mode="sub"))
    cone += gul
    # crater: open bowl, jagged rim
    cone.append(lathe("crater", [0, 0, 0], [P(0, 3.72), P(.45, 3.8), P(.72, 4.35), P(1.05, 5.0), P(1.38, 5.6), P(0, 5.7)], DEEP, mode="sub", blend=.12))
    for i in range(7):
        a = math.radians(i*51.4+rng.uniform(-14, 14))
        cone.append(box(f"notch{i}", P(1.2*math.sin(a), 5.35+rng.uniform(.0, .22), 1.2*math.cos(a)), P(rng.uniform(.5, .85), rng.uniform(.45, .8), .9), ROCK_D, rotate=[0, r5(math.degrees(a)), 45+rng.uniform(-15, 15)], mode="sub", blend=.08, round=.3))
    # boulders at the foot
    for i in range(16):
        a = math.radians(i*22.5+rng.uniform(-9, 9)); r = rng.uniform(3.75, 4.1); d = rng.uniform(.32, .72)
        c_ = ROCK_D if i % 3 else ROCK_L
        cone.append(box(f"rock{i}", P(r*math.sin(a), d*.24, r*math.cos(a)), P(d*1.25, d*.8, d), c_, rotate=[r5(rng.uniform(-28, 28)), r5(rng.uniform(0, 90)), r5(rng.uniform(-28, 28))], round=.65, blend=.03))
        cone.append(box(f"chip{i}", P((r+.04)*math.sin(a+.07), d*.3, (r+.04)*math.cos(a+.07)), P(d*.8, d*.75, d*.9), c_, rotate=[35, r5(rng.uniform(0, 90)), 20], round=.6, blend=.03))
    cone.append(bx("floor", -6, 6, -2, 0, -6, 6, ROCK_D, mode="sub"))
    lava = []
    for i, a, ys_, wob in flows:
        n = len(ys_)-(1 if i % 4 else 0)
        pts = [path(a, 5.0, -.20, .11, wob[0])]+[path(a, y, -.215-.059*j, .18+.045*j, wob[j]) for j, y in enumerate(ys_[1:n], 1)]
        q = pts[-1]; pts.append((q[0]*1.05, max(q[1]-.45, .06), q[2]*1.05, .05))
        col = "#d24a17" if i % 4 == 0 else "#a8361a"
        lava.append(spl(f"flow{i}", pts, col, blend=.06))
        if i % 4 == 0: lava.append(spl(f"branch{i}", [pts[2], path(a-10, 2.4, -.13, .13, wob[3]), path(a-17, 1.5, -.1, .10, wob[4])], col, blend=.06))
        lava.append(spl(f"spill{i}", [path(a, 5.02, -.22, .11, wob[0]), (.55*math.sin(math.radians(a)), 4.1, .55*math.cos(math.radians(a)), .2), (0, 3.78, 0, .3)], col, blend=.08))
    lava.append(cyl("pool", [0, 3.82, 0], .62, .16, "#e8641c", round=.5))
    lava.append(bx("above_ground", -6, 6, .01, 7, -6, 6, "#a8361a", mode="intersect"))
    layers = {"Scoria": cone, "Basalt_lava": lava}
    mats = {"Scoria": "scoria", "Basalt_lava": "basalt"}
    about = ("Scenery volcano: broad concave cone with nine uneven ridges and meandering gullies, open jagged crater, cooled lava running down the gullies with forks, boulders round the foot. No fire or smoke: sockets.")
    return about, tags("volcano", mats), pack(layers, mats)

# ====================================================================== SAND CASTLE
SA, SA_D, SA_L, SA_K = "#e2bd74", "#b08a4a", "#ecca86", "#8a6a36"
@design("everyday/props/nature/sand_castle")
def sand_castle():
    rng = random.Random(7)
    base = [lathe("mound", [0, 0, 0], [P(.72, 0), P(.69, .045), P(.62, .075), P(0, .085)], SA)]
    for i in range(13):
        a = math.radians(i*27.7+rng.uniform(-8, 8)); r = rng.uniform(.62, .70)
        base.append(oval(f"lobe{i}", (r*math.sin(a), .018, r*math.cos(a)), rng.uniform(.18, .32), rng.uniform(.06, .10), rng.uniform(.18, .30), SA, blend=.02))
    for i in range(34):
        a = rng.uniform(0, 6.283); r = rng.uniform(.58, .76)
        base.append(ball(f"crumb{i}", P(r*math.sin(a), .016, r*math.cos(a)), rng.uniform(.022, .048), SA_L if i % 2 else SA))
    base.append(bx("floor", -1.5, 1.5, -.5, 0, -1.5, 1.5, SA_D, mode="sub"))
    W = .40; WH = .36
    def wall(n, at, yaw, length, tilt):
        return grp(n, [bx("w", -length/2, length/2, 0, WH, -.06, .06, SA, round=.18),
                       bx("lip", -length/2, length/2, WH-.07, WH-.02, -.075, .075, SA, round=.4, blend=.012),
                       grp("notch", [bx("n", -.033, .033, WH-.012, WH+.3, -.2, .2, SA_D, round=.1)], repeat=lin(5, 1, 1, .12, 0, 0), mode="sub", blend=.01),
                       bx("slit", -.017, .017, .16, .25, .04, .2, SA_K, mode="sub", round=.3, rotate=[0, 0, 2])], at=P(*at), rotate=[0, yaw, tilt])
    walls = [wall("back", (0, .05, -W), 180, .8, 1.2), wall("left", (-W, .05, 0), -90, .8, -1.0), wall("right", (W, .05, 0), 90, .8, .8),
             wall("front_l", (-.28, .05, W), 0, .26, -1.5), wall("front_r", (.28, .05, W), 0, .26, 1.0)]
    def tower(n, x, z, h, r, tilt, yaw):
        k = [lathe("body", [0, 0, 0], [P(r*1.14, 0), P(r*1.10, .03), P(r*.93, h-.07), P(r*.92, h-.055)]+[P(r*1.05, h-.045), P(r*1.06, h+.045), P(r*1.0, h+.06), P(0, h+.061)], SA),
             cyl("hollow", [0, h+.07, 0], r*.66, .10, SA_D, mode="sub", round=.2),
             grp("notch", [box("n", [0, 0, 0], [r*.55, .085, r*.8], SA_D, round=.15)], at=[0, r5(h+.065), 0], repeat=rad(6, r5(r*.95), "y"), mode="sub", blend=.008),
             torus("band", [0, h*.6, 0], r*1.0, .014, SA, "y"),
             bx("slit", -.018, .018, h*.66, h*.83, r*.6, r*1.5, SA_K, mode="sub", round=.4),
             bx("slit2", r*.6, r*1.5, h*.3, h*.47, -.018, .018, SA_K, mode="sub", round=.4),
             bx("slit3", -r*1.5, -r*.6, h*.3, h*.47, -.018, .018, SA_K, mode="sub", round=.4),
             bx("slit4", -.018, .018, h*.3, h*.47, -r*1.5, -r*.6, SA_K, mode="sub", round=.4)]
        return grp(n, k, at=[x, .05, z], rotate=[tilt, yaw, -tilt*.6])
    towers = [tower("t_fl", -W, W, .55, .15, 1.6, 8), tower("t_fr", W, W, .50, .158, -1.4, -12), tower("t_bl", -W, -W, .57, .148, -1.0, 24), tower("t_br", W, -W, .53, .152, 1.2, -5)]
    # gatehouse with an arched gate
    def arch(n, w, sp, z0, z1, c, y0=0, **k): return grp(n, [bx("o", -w, w, y0, sp, z0, z1, c), cylz("a", z0, z1, w, c, y=sp)], **k)
    gate = [grp("gatehouse", [bx("block", -.17, .17, .04, .45, W-.09, W+.11, SA, round=.14),
                              grp("notch", [bx("n", -.028, .028, .425, .6, W-.2, W+.2, SA_D, round=.1)], repeat=lin(3, 1, 1, .11, 0, 0), mode="sub", blend=.008),
                              arch("rim", .125, .23, W+.09, W+.135, SA_L, y0=.05),
                              arch("gate_cut", .085, .22, W+.02, W+.4, SA_K, y0=.07, mode="sub"),
                              grp("planks", [bx("p", -.006, .006, .07, .31, W+.0, W+.03, SA_D)], repeat=lin(4, 1, 1, .04, 0, 0)),
                              grp("wins", [bx("w", -.016, .016, .345, .40, W+.07, W+.3, SA_K, round=.4)], repeat=lin(2, 1, 1, .15, 0, 0), mode="sub")])]
    # keep
    keep = [bx("plinth", -.24, .24, .05, .46, -.30, .16, SA, round=.14),
            grp("k_notch", [bx("n", -.032, .032, .43, .6, -.4, .3, SA_D, round=.1)], repeat=lin(4, 1, 1, .125, 0, 0), mode="sub", blend=.008),
            grp("k_notch_s", [bx("n", -.4, .4, .43, .6, -.032, .032, SA_D, round=.1)], at=[0, 0, -.07], repeat=lin(1, 1, 4, 0, 0, .125), mode="sub", blend=.008),
            grp("k_door", [arch("d", .055, .23, .10, .3, SA_K, y0=.12)], mode="sub"),
            grp("k_slits", [bx("w", -.015, .015, .28, .36, .1, .3, SA_K, round=.4)], repeat=lin(2, 1, 1, .28, 0, 0), mode="sub"),
            grp("upper", [lathe("drum", [0, 0, 0], [P(.175, .42), P(.15, .78), P(.172, .79), P(.175, .86), P(.16, .875), P(0, .876)], SA),
                          grp("notch", [box("n", [0, 0, 0], [.07, .075, .12], SA_D, round=.15)], at=[0, .875, 0], repeat=rad(8, .165, "y"), mode="sub", blend=.006),
                          bx("win", -.026, .026, .60, .70, .08, .3, SA_K, mode="sub", round=.4), bx("win_l", -.3, -.08, .60, .70, -.022, .022, SA_K, mode="sub", round=.4), bx("win_r", .08, .3, .60, .70, -.022, .022, SA_K, mode="sub", round=.4),
                          bx("win_b", -.022, .022, .60, .70, -.3, -.08, SA_K, mode="sub", round=.4),
                          lathe("turret", [0, 0, 0], [P(.11, .84), P(.098, 1.06), P(.112, 1.07), P(.112, 1.11), P(0, 1.111)], SA),
                          bx("t_win", -.017, .017, .94, 1.02, .05, .2, SA_K, mode="sub", round=.4),
                          lathe("spire", [0, 0, 0], [P(.135, 1.10), P(.12, 1.13), P(.05, 1.28), P(.018, 1.36), P(0, 1.37)], SA_L)], at=[0, 0, -.07], rotate=[0, 0, 1.3])]
    # shells
    def scallop(n, x, y, z, s_, yaw, pitch):
        return grp(n, [cyl("fan", [0, 0, 0], s_, s_*.34, "#f4d9c4", round=.5), bx("half", -s_*1.2, s_*1.2, -s_, s_, s_*.35, s_*1.3, "#f4d9c4", mode="sub"),
                       oval("hinge", (0, 0, s_*.36), s_*.9, s_*.26, s_*.36, "#e3b49a"),
                       grp("ribs", [bx("r", -s_*.045, s_*.045, s_*.11, s_, -s_*1.6, s_*.1, "#d99d85", round=.2)], at=[0, 0, 0], rotate=[0, 0, 0], mode="sub") if False else grp("ribs", [grp(f"r{j}", [bx("r", -s_*.05, s_*.05, s_*.08, s_, -s_*1.6, -s_*.05, "#d99d85")], at=[0, 0, s_*.32], rotate=[0, a, 0]) for j, a in enumerate((-55, -27, 0, 27, 55))], mode="sub")],
                   at=P(x, y, z), rotate=[pitch, yaw, 0])
    shells = [scallop("s1", -.22, .105, .60, .072, 20, 0), scallop("s2", .30, .102, .575, .056, -35, 0), scallop("s3", .60, .095, .10, .06, 100, 0), scallop("s4", -.56, .098, -.30, .064, -130, 0),
              scallop("s5", 0, .41, W+.128, .045, 0, 90), scallop("s6", .12, .096, -.60, .06, 165, 0)]
    stick = [rod("pole", (0, 1.33, -.07), (-.005, 1.60, -.07), .012, "#8a5c34"), ball("knob", [-.005, 1.60, -.07], .034, "#8a5c34")]
    flag = [grp("flag", [bx("a", .0, .09, -.055, .055, -.007, .007, "#d8362c"), box("b", [.125, -.004, .013], [.085, .10, .014], "#d8362c", rotate=[0, -18, 0]), box("c", [.195, -.01, .016], [.075, .09, .014], "#d8362c", rotate=[0, 14, 0]),
                        box("swallow", [.245, -.01, .012], [.05, .05, .1], "#d8362c", rotate=[0, 0, 45], mode="sub")], at=[-.002, 1.535, -.07])]
    layers = {"Sand": base+walls+towers+gate+keep, "Shell": shells, "Wood": stick, "Paper": flag}
    mats = {"Sand": "sand", "Shell": "shell", "Wood": "wood", "Paper": "paper"}
    about = ("Sand castle on a crumbly foot: square wall with crenels, four bucket-formed corner towers each a little askew, gatehouse with an arched gate, stepped keep with a turret and spire, "
             "scallop shells, a paper flag on a stick.")
    return about, tags("sand_castle", mats), pack(layers, mats)

# ====================================================================== CAMPING TENT
@design("everyday/props/camp/camping_tent")
def camping_tent():
    W, H = 1.12, 1.36
    TAN, GRN, GRN_D, BASE, POLE = "#d9cda4", "#5f8a3e", "#3f6330", "#2f4553", "#c9ced4"
    def vault(n, g, ct, cs_, **k):
        return grp(n, [S("cylinder", "fb", [0, 0, 0], [2*(H+g), 2*(W+g), 2*(W+g)], ct, axis="x"), S("cylinder", "sides", [0, 0, 0], [2*(W+g), 2*(W+g), 2*(H+g)], cs_, axis="z", mode="intersect"),
                       bx("ground", -2, 2, -2, 0, -2, 2, BASE, mode="sub")], **k)
    def hz(y, g=0): return (W+g)*math.sqrt(max(0, 1-(y/(H+g))**2))
    shell = [vault("outer", 0, TAN, GRN),
             # panels sag between the poles
             grp("sag_x", [oval("s", (hz(.62)+1.104, .66, 0), 2.2, 1.6, 1.5, GRN)], mirror="x", mode="sub", blend=.07),
             oval("sag_back", (0, .66, -hz(.62)-1.104), 1.5, 1.6, 2.2, TAN, mode="sub", blend=.07),
             vault("inner", -.035, "#b9ad87", "#7a9a5e", mode="sub"),
             grp("door", [bx("o", -.52, .52, .07, .34, .4, 1.6, GRN_D), S("cylinder", "a", [0, .34, 1.0], [1.04, 1.2, 1.3], GRN_D, axis="z")], mode="sub"),
             # seams round the foot and the middle of each panel
             bx("foot_seam", -2, 2, .15, .17, -2, 2, GRN_D, mode="seam", blend=.02),
             bx("mid_x", -2, 2, 0, 2, -.008, .008, GRN_D, mode="seam", blend=.016), bx("mid_z", -.008, .008, 0, 2, -2, .2, GRN_D, mode="seam", blend=.016)]
    band = grp("skirt", [vault("o", .012, BASE, BASE), vault("i", -.02, BASE, BASE, mode="sub"), bx("cut", -3, 3, .14, 3, -3, 3, BASE, mode="sub"), bx("door", -.52, .52, .05, .2, .5, 1.6, BASE, mode="sub")])
    ground = [bx("sheet", -W+.06, W-.06, 0, .03, -W+.06, W-.02, BASE, round=.2), bx("mat", -.66, -.06, .025, .085, -.7, .55, "#d8652f", round=.5), bx("pillow", -.58, -.14, .075, .15, -.66, -.44, "#f0e6cf", round=.6)]
    # rain fly: a cap over the top with scalloped hem
    fly = grp("fly", [vault("o", .085, GRN_D, GRN_D), vault("i", .045, GRN_D, GRN_D, mode="sub"),
                      bx("hem", -3, 3, -1, .98, -3, 3, GRN_D, mode="sub"),
                      grp("scallop_x", [cylx("c", -3, 3, .36, GRN_D, y=.84)], mode="sub"), grp("scallop_z", [cylz("c", -3, 3, .36, GRN_D, y=.84)], mode="sub")])
    fly_ties = [rod(f"tie{i}", (sx*hz(1.10, .05)*.98, 1.11, sz*hz(1.10, .05)*.98), (sx*hz(1.10, 0)*.97, 1.07, sz*hz(1.10, 0)*.97), .014, "#22262b") for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    # poles on the four creases
    def pole(n, sx, sz):
        pts = []
        for i in range(13):
            th = math.radians(i*15); y = (H+.018)*math.sin(th); t = (W+.018)*math.cos(th)
            pts.append((sx*t, max(y, .02), sz*t, .019))
        return spl(n, pts, POLE, curvature=1)
    poles = [pole("pole_a", 1, 1), pole("pole_b", 1, -1), ball("hub", [0, H+.035, 0], [.10, .06, .10], "#3a3f45"),
             grp("feet", [grp("f", [cyl("foot", [W+.01, .035, W+.01], .035, .07, "#3a3f45", round=.3)], mirror="x")], mirror="z")]
    pegs, ropes = [], []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        a = (sx*hz(.80, .02), .80, sz*hz(.80, .02)); b = (sx*1.27, .07, sz*1.27)
        ropes.append(rod(f"guy{i}", a, b, .011, "#e8e2d0"))
        pegs += [rod(f"peg{i}", (sx*1.24, .11, sz*1.24), (sx*1.32, .012, sz*1.32), .017, POLE), ball(f"eye{i}", [sx*1.24, .11, sz*1.24], .05, "#3a3f45")]
    a = (0, 1.0, -hz(1.0, .08)); ropes.append(rod("guy_back", a, (0, .07, -1.40), .011, "#e8e2d0")); pegs.append(rod("peg_back", (0, .11, -1.37), (0, .012, -1.46), .017, POLE))
    # the door flap, rolled and tied at the side of the opening
    def door_pt(x, y, r, out=.02):
        z = min(hz(y), W*math.sqrt(max(0, 1-(x/W)**2)) if False else 9)
        zx = math.sqrt(max(0, W*W*(1-(y/H)**2)-0)); return (x, y, zx+out, r)
    path = [door_pt(.55, .06, .062), door_pt(.57, .30, .072), door_pt(.545, .52, .07), door_pt(.44, .74, .064), door_pt(.27, .90, .052), door_pt(.06, .965, .032)]
    flap = [spl("roll", path, GRN, curvature=1),
            spl("roll_edge", [(p_[0]-.035, p_[1]+.005, p_[2]+.03, p_[3]*.45) for p_ in path], TAN, curvature=1)]
    for j, k_ in enumerate((1, 3)):
        x, y, z, r = path[k_]
        flap.append(grp(f"tie{j}", [torus("loop", [0, 0, 0], r+.008, .016, "#22262b", "y")], at=P(x, y, z+.004), rotate=[0, 0, 12 if k_ == 1 else 48]))
    layers = {"Synthetic": shell+[band]+ground+[fly]+fly_ties, "Aluminium_poles": poles+pegs, "Synthetic_flap": flap, "Rope": ropes}
    mats = {"Synthetic": "synthetic", "Aluminium_poles": "aluminium", "Synthetic_flap": "synthetic", "Rope": "rope"}
    parts = {"flap": hinge(["Synthetic_flap"], (.55, .4, 1.0))}
    about = ("Dome tent: two curved poles crossing, four cloth panels that sag between them in two colours, hollow with groundsheet, sleeping mat and pillow, arched door with the flap rolled aside and tied, "
             "rain fly over the top, guy ropes and pegs.")
    return about, tags("camping_tent", mats, parts), pack(layers, mats)

# ====================================================================== PUZZLE
@design("everyday/props/toys/puzzle", "c03")
def puzzle():
    C = .148                       # cell
    TAB, NECK, OFF, GAP = .025, .024, .020, .0036
    def outline(n, cx_, cz_, edges, inset, y0, y1, col):
        """edges: per side (+x, -x, +z, -z) "tab", "socket" or None."""
        h = C/2-GAP-inset; kids = [bx("square", -h, h, y0, y1, -h, h, col, round=0)]
        dirs = {"px": (1, 0), "nx": (-1, 0), "pz": (0, 1), "nz": (0, -1)}
        def knob(tag, ex, ez_, d, grow, **k):
            # a neck from the edge and a round head; d: +1 outwards of the cell edge, -1 inwards
            e = C/2; a, b = (e-.012, e+OFF) if d > 0 else (e-OFF, e+.012)
            hx, hz_ = ex*(e+d*OFF), ez_*(e+d*OFF)
            nw = NECK/2+grow
            neck = bx("neck", *( (min(ex*a, ex*b), max(ex*a, ex*b)) if ex else (-nw, nw)), y0 if not k else -.1, y1 if not k else .2, *((min(ez_*a, ez_*b), max(ez_*a, ez_*b)) if ez_ else (-nw, nw)), col)
            head = cyl("head", P(hx, (y0+y1)/2, hz_), r5(TAB+grow), r5((y1-y0) if not k else .3), col)
            return grp(tag, [neck, head], **k)
        for side, kind in edges.items():
            if kind == "tab": kids.append(knob("tab_"+side, *dirs[side], 1, -inset))
        for side, kind in edges.items():
            if kind == "socket": kids.append(knob("socket_"+side, *dirs[side], -1, GAP*1.6+inset, mode="sub"))
        return grp(n, kids, at=[cx_, 0, cz_])
    y0 = .016
    specs = [("red", -C/2, -C/2, {"px": "tab", "pz": "socket"}, "#e23b32", None),
             ("blue", C/2, -C/2, {"nx": "socket", "pz": "tab"}, "#2b72d6", None),
             ("yellow", -C/2, C/2, {"nz": "tab", "px": "socket"}, "#f6c21c", None),
             ("green", C/2, C/2, {"nx": "tab", "nz": "socket"}, "#35a84a", (.048, .058, -6))]
    pieces = []
    for n, x, z, edges, col, move in specs:
        g = grp(n, [outline("low", 0, 0, edges, 0, y0, y0+.016, col), outline("mid", 0, 0, edges, .0022, y0+.014, y0+.020, col), outline("top", 0, 0, edges, .0045, y0+.018, y0+.023, col)], at=[x, 0, z])
        if move: g = grp(n, [g], at=[0, 0, 0]) and grp(n, g["children"], at=[x+move[0], 0, z+move[1]], rotate=[0, move[2], 0])
        pieces.append(g)
    B = .232
    board = [bx("sheet", -B, B, 0, .017, -B, B, "#d9b98a", round=.1),
             grp("rim", [bx("o", -B, B, .012, .022, -B, B, "#a9845a", round=.15), bx("i", -B+.016, B-.016, -.1, .1, -B+.016, B-.016, "#a9845a", mode="sub")])]
    layers = {"Cardboard": board, "Plywood": pieces}
    mats = {"Cardboard": "cardboard", "Plywood": "plywood"}
    about = ("Four big jigsaw pieces, red, blue, yellow and green, each with a true round knob and socket and a stepped bevel, a clear gap round every one: three joined, the green one pushed out and turned, all on a rimmed board.")
    return about, tags("puzzle", mats), pack(layers, mats)


def count(l): return sum(count(s["children"]) if "children" in s else 1 for s in l)
def write(name):
    c, fn = FUN[name]
    about, tg, layers = fn()
    p = ROOT/DIRS[name]/"candidates"/f"{c}.json"
    p.write_text(json.dumps(clean({"about": about, "tags": tg, "layers": layers}), indent=1, default=float), encoding="utf-8")
    print(name, c, sum(count(l["shapes"]) for l in layers), "shapes")

if __name__ == "__main__":
    for n in sys.argv[1:]: write(n)
