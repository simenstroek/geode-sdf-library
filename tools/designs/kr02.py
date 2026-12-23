"""Korean pack, batch kr02: bracket, papered door, chests, soban tables, screen, padlocked box.  python tools/designs/kr02.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *

RW, RW_L, RW_D = "#7a3f24", "#8f5030", "#4a2416"      # red-brown lacquered wood
PW, PW_L, PW_D = "#b98d5a", "#c79c68", "#8c6840"      # pale pine
BR, BR_L, BR_D = "#b08d3f", "#c4a255", "#6e561f"      # brass

def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}
def tags(is_, mount, layers, **k): return {"schema": 1, "is": is_, "mount": mount, "layers": layers, **k}
def disc(n, at, w, h, t, c, **k): return S("cylinder", n, at, [w, t, h], c, rotate=[90, 0, 0], **k)     # oval facing +z

# ---------------------------------------------------------------- bracket
def arm(n, y, L_, h, w, c, turn):
    """Bracket arm: y = its underside, lower end corners swept up in a quarter curve with a small step."""
    r = h*.78; x = L_/2-r
    profile = grp("end_profile", [box("core", [0, y+h/2, 0], [2*x, h+.02, w+.1], c), box("upper", [0, y+r+(h-r)/2, 0], [L_, h-r, w+.1], c),
                                  cyl("sweep", [x, y+r, 0], r, w+.1, c, axis="z", mirror="x")], mode="intersect")
    return grp(n, [box("beam", [0, y+h/2, 0], [L_, h, w], c), profile,
                   box("step", [L_/2, y+r, 0], [.05, .035, w+.1], PW_D, mode="sub", mirror="x"),
                   box("groove", [0, y+h-.028, w/2], [L_-.16, .012, .012], PW_D, mode="sub", mirror="z")], rotate=[0, turn, 0])

def soro(n, x, y, h, c):
    """Small bearing block: tapered foot, square head, notched for the arm above."""
    return grp(n, [grp("block", [box("head", [0, h*.66, 0], [.17, h*.68, .17], c), box("foot", [0, h*.18, 0], [.17, h*.36, .17], c, rotate=[180, 0, 0], cone=.28)], at=[x, y, 0])], mirror="x")

def bracket_gongpo():
    s = [box("post", [0, .12, 0], [.23, .24, .23], PW_D, round=.03),
         box("capital_foot", [0, .285, 0], [.36, .09, .36], PW, rotate=[180, 0, 0], cone=.24),
         box("capital_head", [0, .375, 0], [.36, .095, .36], PW_L, round=.02),
         box("capital_slot", [0, .44, 0], [.155, .07, .5], PW_D, mode="sub"), box("capital_slot2", [0, .44, 0], [.5, .07, .155], PW_D, mode="sub")]
    for t, (y, L_) in enumerate(((.39, .70), (.595, 1.00))):
        for turn in (0, 90):
            s += [arm(f"arm{t}_{turn}", y, L_, .162, .175, PW if t else PW_L, turn)]
            s += [grp(f"soro{t}_{turn}", [soro("s", L_/2-.09, y+.16, .048, PW_L if t else PW)], rotate=[0, turn, 0])]
    s += [box("hub", [0, .62, 0], [.20, .40, .20], PW_D)]
    top = .80
    for turn in (0, 90):
        s.append(grp(f"beam_{turn}", [box("beam", [0, top+.105, 0], [1.40, .215, .20], PW_L if turn else PW, round=.02),
                                      box("check", [0, top+.095, .10], [1.2, .012, .014], PW_D, mode="sub", mirror="z"),
                                      grp("end_grain", [box("o", [.70, top+.105, 0], [.016, .15, .13], PW_D), box("i", [.70, top+.105, 0], [.05, .11, .09], PW_D, mode="sub")], mode="sub", mirror="x")], rotate=[0, turn, 0]))
    s.append(box("lap", [0, top+.215, 0], [.20, .1, .20], PW_D, mode="seam", blend=.01))
    about = ("Mass: column stub, a tapered capital block (judu), two tiers of crossing arms and two long crossing beams on top. Cut: capital slots, swept and stepped arm ends, "
             "grooves along the arms, end-grain frames on the beam ends, lap joint seam. Repeats: small bearing blocks at every arm end. Symmetry: x and z.")
    return about, tags("bracket", "surface", {"Wood": {"material": "pine"}}, aka=["gongpo", "dougong", "roof bracket", "column capital"], setting=["palace", "shrine"]), [L("Wood", s, .7)]

# ---------------------------------------------------------------- papered door
def door_lattice_paper():
    W, H, f, dp = 1.10, 2.06, .09, .075
    iw, b = W-2*f, .036
    wood = [box("stile", [W/2-f/2, H/2, 0], [f, H, dp], PW, round=.04, mirror="x"),
            box("rail_top", [0, H-f/2, 0], [iw+.02, f, dp-.006], PW_L, round=.03), box("rail_bottom", [0, f*.65, 0], [iw+.02, f*1.3, dp-.006], PW_L, round=.03),
            grp("bead", [box("o", [0, (f*1.3+H-f)/2, dp/2], [iw+.03, H-f*2.3+.03, .016], PW_D), box("i", [0, (f*1.3+H-f)/2, dp/2], [iw-.02, H-f*2.3-.02, .1], PW_D, mode="sub")], mode="sub")]
    n = 8; p = iw/(n+1)
    wood.append(box("upright", [0, H/2, .006], [b, H-.12, .036], PW, repeat=lin(n, 1, 1, p, 0, 0)))
    y0, y1 = f*1.3, H-f
    for nm, cy, m in (("low", y0+.215, 4), ("middle", 1.07, 4), ("top", y1-.215, 4)):
        wood.append(box(f"cross_{nm}", [0, cy, .002], [iw+.02, b, .030], PW_L, repeat=lin(1, m, 1, 0, .098, 0)))
    paper = [box("sheet", [0, H/2, -.018], [iw+.05, H-.14, .014], "#f4ecd6")]
    metal = [grp("pull", [disc("plate", [0, 0, dp/2+.004], .062, .11, .014, BR_D, round=.2),
                          grp("ring", [disc("o", [0, -.03, dp/2+.022], .078, .078, .016, "#3d3a35"), disc("i", [0, -.03, dp/2+.022], .046, .046, .1, "#3d3a35", mode="sub")]),
                          ball("staple", [0, .008, dp/2+.014], [.03, .03, .03], BR)], at=[W/2-f/2, 1.08, 0], mirror="x")]
    about = ("Mass: a frame of two stiles and two rails (deeper bottom rail) with a paper sheet set behind. Repeats: eight uprights, and three dense bands of cross rails (top, middle, bottom). "
             "Cut: bead groove round the opening. Added: two ring pulls on oval plates. Mirrored in x.")
    return about, tags("door", "opening", {"Wood": {"material": "pine"}, "Paper": {"material": "paper"}, "Metal": {"material": "iron"}}, aka=["lattice door", "paper door", "hanji door", "sliding door"],
                       setting=["home", "palace"], parts={"leaf": {"layers": ["Wood", "Paper", "Metal"], "joint": "hinge", "pivot": [-.55, 0, 0], "axis": [0, 1, 0]}}), [L("Wood", wood, .7), L("Paper", paper, .95), L("Metal", metal, .4, 1)]

# ---------------------------------------------------------------- blanket chest
def corner_plates(n, W, y0, y1, D, leg, proud, c):
    """Brass corner plates on all eight corners of a box: a slightly larger box, kept only near the corners, inner corner scooped."""
    cy, H = (y0+y1)/2, y1-y0
    pieces = []
    for i, y in enumerate((y0, y1)):
        s = 1 if i == 0 else -1
        d = leg*1.15
        pieces.append(grp(f"corner{i}", [box("c", [W/2, y, D/2], [2*leg, 2*leg, 2*leg], c),
                                         ball("scoop_front", [W/2-leg, y+s*leg, D/2], [d]*3, c, mode="sub"), ball("scoop_side", [W/2, y+s*leg, D/2-leg], [d]*3, c, mode="sub"),
                                         ball("scoop_top", [W/2-leg, y, D/2-leg], [d]*3, c, mode="sub")], mirror="xz"))
    return grp(n, [grp("all", pieces), box("skin", [0, cy, 0], [W+2*proud, H+2*proud, D+2*proud], c, mode="intersect", round=.01)])

def chest_bandaji():
    W, D, y0, y1 = 1.00, .48, .19, .80
    seam = .485; fw = .80
    hole = lambda: box("flap_recess", [0, (seam+y1-.03)/2, D/2], [fw, y1-.03-seam, .09], RW_D, mode="sub")
    body = [box("carcass", [0, (y0+y1)/2, 0], [W, y1-y0, D], RW, round=.012), hole(),
            box("top_board", [0, y1+.022, 0], [W+.03, .05, D+.03], RW_L, round=.08),
            box("lower_panel", [0, (y0+seam)/2, D/2], [fw, seam-y0-.07, .018], RW_D, mode="seam", blend=.009),
            box("end_panel", [W/2, (y0+y1)/2, 0], [.02, y1-y0-.12, D-.12], RW_D, mode="sub", mirror="x"),
            box("back_joint", [0, seam, -D/2], [W+.1, .012, .02], RW_D, mode="seam", blend=.008)]
    # stand: scalloped apron and bracket feet
    sh, sw, sd = .20, W+.05, D+.04
    front = grp("front_opening", [box("gap", [0, .02, 0], [.70, .14, 1], RW_D), cyl("lobe", [.17, .075, 0], .075, 1, RW_D, axis="z", mirror="x"), cyl("lobe_end", [.31, .07, 0], .05, 1, RW_D, axis="z", mirror="x"),
                                  cyl("cusp_keep", [0, .095, 0], .035, 1, RW_D, axis="z")], mode="sub")
    sides = grp("side_opening", [box("gap", [0, .02, 0], [2, .14, .26], RW_D), cyl("lobe", [0, .085, .07], .065, 2, RW_D, axis="x", mirror="z")], mode="sub")
    body.append(grp("stand", [box("board", [0, sh/2, 0], [sw, sh, sd], RW, round=.02), front, sides,
                              box("waist", [0, sh-.012, 0], [sw+.05, .032, sd+.05], RW_L, round=.3)]))
    flap = [box("flap", [0, (seam+y1-.03)/2, D/2-.022], [fw-.012, y1-.042-seam, .05], RW_L, round=.03),
            grp("flap_panel", [box("o", [.215, (seam+y1-.03)/2, D/2+.003], [.33, .20, .02], RW_D), box("i", [.215, (seam+y1-.03)/2, D/2], [.30, .17, .1], RW_D, mode="sub")], mode="sub", mirror="x")]
    fz = D/2+.008
    metal = [corner_plates("corners", W, y0, y1+.047, D, .11, .009, BR),
             corner_plates("top_corners", W+.03, y1-.003, y1+.047, D+.03, .10, .006, BR),
             grp("straps", [box("strap", [0, 0, 0], [.17, .045, .018], BR, round=.1), disc("tip", [-.085, 0, 0], .065, .065, .018, BR), ball("nail", [-.085, 0, .009], [.024, .024, .016], BR_D),
                            ball("nail2", [.035, 0, .009], [.024, .024, .016], BR_D), box("wrap", [.082, 0, -.07], [.018, .045, .14], BR)], at=[W/2-.083, .50, fz], repeat=lin(1, 3, 1, 0, .11, 0), mirror="x"),
             grp("stand_plates", [box("foot_plate", [W/2-.035, .045, sd/2], [.09, .07, .012], BR, round=.1)], mirror="x")]
    wing = lambda n, x, y, w, h, a: grp(n, [disc("w", [0, 0, 0], w, h, .020, BR_L, round=.2), disc("eye", [w*.16, 0, .012], w*.3, h*.3, .012, BR_D, mode="sub")], at=[x, y, 0], rotate=[0, 0, a])
    butterfly = grp("butterfly", [grp("wings", [wing("upper", .085, .042, .20, .11, 30), wing("lower", .062, -.045, .13, .085, -35)], mirror="x"),
                                  disc("body", [0, -.005, .008], .036, .17, .026, BR, round=.4), ball("head", [0, .085, .008], [.04, .04, .03], BR),
                                  grp("feeler", [box("f", [.028, .122, 0], [.014, .065, .012], BR, rotate=[0, 0, -32])], mirror="x")], at=[0, seam, fz+.004])
    lock = [box("plate", [0, y1-.075, D/2+.008], [.17, .17, .018], BR, round=.05),
            box("notch", [.085, y1-.075, D/2+.008], [.05, .045, .1], BR, mode="sub", mirror="x"),
            box("plate_tongue", [0, y1-.175, D/2+.008], [.09, .06, .018], BR, round=.3),
            box("hasp", [0, y1-.04, D/2+.022], [.045, .19, .018], BR_L, round=.2),
            box("hasp_top", [0, y1+.05, D/2-.03], [.045, .016, .12], BR_L, round=.2),
            box("lock_bar", [0, y1-.115, D/2+.04], [.13, .04, .045], BR_D, round=.3),
            ball("nails", [.058, y1-.02, D/2+.018], [.026, .026, .018], BR_D, mirror="x"), ball("nails_low", [.058, y1-.13, D/2+.018], [.026, .026, .018], BR_D, mirror="x")]
    hinge = [butterfly]
    about = ("Mass: a plank carcass with an overhanging top board on a separate stand. Cut: recess for the drop flap (upper half of the front), sunk panels, scalloped apron leaving bracket feet. "
             "Parts: the flap hinges at its lower edge. Added: corner plates, three straps each end, a butterfly plate over the flap joint, lock plate and hasp. Mirrored in x.")
    m = {"material": "brass"}
    return about, tags("chest", "ground", {"Wood": {"material": "lumber", "finish": ["lacquered"], "hollow": True}, "Metal": {"material": "brass", "hollow": True}, "Wood_flap": {"material": "lumber", "finish": ["lacquered"]}, "Metal_flap": m},
                       aka=["bandaji", "blanket chest", "trunk", "cabinet"], setting=["home", "bedroom"], parts={"flap": {"layers": ["Wood_flap", "Metal_flap"], "joint": "hinge", "pivot": [0, seam, D/2], "axis": [1, 0, 0]}}), \
        [L("Wood", body, .35), L("Metal", metal+lock, .3, 1), L("Wood_flap", flap, .35), L("Metal_flap", hinge, .3, 1)]

# ---------------------------------------------------------------- medicine chest
def chest_medicine():
    W, D, y0, y1 = .98, .36, .18, .88
    iy0, iy1 = y0+.03, y1-.03; px, py = .228, (iy1-iy0)/4; fz = D/2
    cell = lambda i, j: ((i-1.5)*px, iy0+(j+.5)*py)
    drawers = [(i, j) for i in range(4) for j in range(4) if not (i in (1, 2) and j in (1, 2))]
    dw, dh = px-.022, py-.024
    body = [box("carcass", [0, (y0+y1)/2, 0], [W, y1-y0, D], RW, round=.012)]
    for i, j in drawers:
        x, y = cell(i, j)
        body.append(box(f"slot{i}{j}", [x, y, fz], [px-.012, py-.014, .08], RW_D, mode="sub"))
    body.append(box("door_recess", [0, iy0+2*py, fz], [2*px-.012, 2*py-.014, .08], RW_D, mode="sub"))
    body.append(box("end_panel", [W/2, (y0+y1)/2, 0], [.02, y1-y0-.12, D-.10], RW_D, mode="sub", mirror="x"))
    # top board with upturned ends
    ty = y1+.025
    body.append(box("top_board", [0, ty, 0], [1.08, .05, D+.07], RW_L, round=.04))
    r = .20
    body.append(grp("flange", [box("block", [.57, ty+.04, 0], [.18, .13, D+.07], RW_L), cyl("sweep", [.47, ty+.025+r, 0], r, 1, RW, axis="z", mode="sub"), box("cut_low", [.57, ty-.075, 0], [.3, .1, 1], RW, mode="sub")], mirror="x"))
    body.append(box("top_inlay", [0, ty+.025, 0], [.86, .02, D-.04], RW_D, mode="seam", blend=.008))
    sh, sw, sd = .19, W+.05, D+.04
    front = grp("front_opening", [box("gap", [0, .015, 0], [.72, .13, 1], RW_D), cyl("lobe", [.20, .07, 0], .065, 1, RW_D, axis="z", mirror="x"), cyl("lobe_mid", [0, .06, 0], .05, 1, RW_D, axis="z"),
                                  cyl("lobe_end", [.33, .06, 0], .045, 1, RW_D, axis="z", mirror="x")], mode="sub")
    sides = grp("side_opening", [box("gap", [0, .015, 0], [2, .13, .18], RW_D), cyl("lobe", [0, .08, .05], .045, 2, RW_D, axis="x", mirror="z")], mode="sub")
    body.append(grp("stand", [box("board", [0, sh/2, 0], [sw, sh, sd], RW, round=.02), front, sides, box("waist", [0, sh-.012, 0], [sw+.045, .03, sd+.045], RW_L, round=.3)]))
    wd, md = [], []
    for i, j in drawers:
        x, y = cell(i, j)
        wd.append(grp(f"drawer{i}{j}", [box("front", [x, y, fz-.035], [dw, dh, .075], RW_L, round=.04),
                                        grp("bead", [box("o", [x, y, fz+.004], [dw-.028, dh-.028, .016], RW_D), box("i", [x, y, fz], [dw-.05, dh-.05, .1], RW_D, mode="sub")], mode="sub")]))
        md += [disc(f"rose{i}{j}", [x, y, fz+.006], .062, .062, .012, BR_D, round=.3), ball(f"knob{i}{j}", [x, y, fz+.02], [.042, .042, .034], BR_L)]
    cy = iy0+2*py; hh = 2*py-.024; hw = px-.014
    layers, parts = [], {}
    for nm, s in (("left", -1), ("right", 1)):
        x = s*(hw/2+.003)
        door = [box("leaf", [x, cy, fz-.035], [hw, hh, .07], RW_L, round=.02),
                grp("field", [box("o", [x, cy, fz], [hw-.055, hh-.06, .03], RW_D), box("i", [x, cy, fz], [hw-.085, hh-.09, .1], RW_D, mode="sub")], mode="sub"),
                box("raised", [x, cy, fz-.001], [hw-.11, hh-.115, .016], RW, round=.15)]
        hx = s*(hw-.006)
        iron = [box("hinge", [hx, cy+hh*.34, fz+.004], [.05, .035, .016], BR, round=.2), box("hinge_low", [hx, cy-hh*.34, fz+.004], [.05, .035, .016], BR, round=.2),
                disc("pull_plate", [s*.038, cy, fz+.006], .056, .095, .014, BR, round=.3),
                grp("pull_ring", [disc("o", [s*.038, cy-.028, fz+.022], .052, .06, .014, BR_L), disc("i", [s*.038, cy-.028, fz+.022], .026, .032, .1, BR_L, mode="sub")]),
                ball("pull_boss", [s*.038, cy+.002, fz+.016], [.024, .024, .024], BR_D)]
        layers += [L(f"Wood_door_{nm}", door, .35), L(f"Metal_door_{nm}", iron, .3, 1)]
        parts[f"door_{nm}"] = {"layers": [f"Wood_door_{nm}", f"Metal_door_{nm}"], "joint": "hinge", "pivot": [round(s*hw, 3), round(cy, 3), fz], "axis": [0, 1, 0]}
    metal = [grp("foot_corners", [box("c", [sw/2-.03, sh-.045, sd/2], [.08, .05, .012], BR, round=.1), box("side", [sw/2, sh-.045, sd/2-.03], [.012, .05, .07], BR)], mirror="x"),
             box("tip_band", [.515, ty-.002, D/2+.035], [.11, .042, .014], BR, round=.1, mirror="x"),
             ball("tip_nail", [.515, ty-.002, D/2+.044], [.026, .026, .016], BR_D, mirror="x")]
    parts["drawers"] = {"layers": ["Wood_drawers", "Metal_drawers"], "joint": "slide", "pivot": [0, round(cy, 3), 0], "axis": [0, 0, 1]}
    w = {"material": "lumber", "finish": ["lacquered"]}; b = {"material": "brass"}
    tl = {"Wood": {**w, "hollow": True}, "Metal": b, "Wood_drawers": w, "Metal_drawers": b}
    for x in layers: tl[x["name"]] = w if x["name"].startswith("Wood") else b
    about = ("Mass: a shallow carcass on a stand, top board with upturned ends. Cut: twelve drawer openings and the door opening, beads on the drawer fronts, fielded doors, sunk end panels, scalloped apron, concave sweep of the top ends. "
             "Parts: twelve drawers, two small doors. Added: brass knobs on round plates, door hinges and ring pulls, plates on the top ends and feet.")
    return about, tags("cabinet", "ground", tl, aka=["yakjang", "medicine chest", "apothecary cabinet", "drawers", "chest of drawers"], setting=["home", "shop"], parts=parts), \
        [L("Wood", body, .35), L("Metal", metal, .3, 1), L("Wood_drawers", wd, .35), L("Metal_drawers", md, .3, 1), *layers]

# ---------------------------------------------------------------- soban
def runners(x, z, c):
    return [box("runner", [x, .016, 0], [.04, .032, 2*z+.07], c, round=.15, mirror="x")]

def soban_square():
    W, D, top = .54, .44, .31
    def octa(n, w, d, y, h, cut, c, **k):
        a = (w+d)/math.sqrt(2)-cut*math.sqrt(2)/1.0
        return grp(n, [box("slab", [0, y, 0], [w, h, d], c), box("cut_a", [0, y, 0], [a, h+.01, 2], c, rotate=[0, 45, 0], mode="intersect"),
                       box("cut_b", [0, y, 0], [a, h+.01, 2], c, rotate=[0, -45, 0], mode="intersect")], **k)
    s = [octa("top", W, D, top-.022, .044, .05, RW_L), octa("tray", W-.05, D-.05, top+.004, .032, .042, RW, mode="sub"),
         octa("edge_groove", W+.02, D+.02, top-.024, .007, .042, RW_D, mode="seam", blend=.005)]
    ax, az = .205, .16; ya = top-.072
    def apron_x():
        return grp("apron_long", [box("board", [0, ya, az], [2*ax, .062, .022], RW),
                                  cyl("scallop", [0, ya-.052, az], .03, .1, RW_D, axis="z", mode="sub", repeat=lin(5, 1, 1, .066, 0, 0)),
                                  box("bead", [0, ya+.004, az+.011], [2*ax-.06, .008, .008], RW_D, mode="sub")], mirror="z")
    def apron_z():
        return grp("apron_short", [box("board", [ax, ya, 0], [.022, .062, 2*az], RW),
                                   cyl("scallop", [ax, ya-.052, 0], .03, .1, RW_D, axis="x", mode="sub", repeat=lin(1, 1, 3, 0, 0, .072))], mirror="x")
    s += [apron_x(), apron_z()]
    leg = [spl("shank", [[-.012, .262, 0, .030], [.026, .225, 0, .033], [.022, .17, 0, .023], [-.004, .12, 0, .0165], [-.004, .075, 0, .016], [.022, .046, 0, .019]], RW),
           box("head", [-.004, .25, 0], [.05, .06, .05], RW, round=.15),
           grp("scroll", [cyl("wheel", [.042, .062, 0], .033, .036, RW_L, axis="z", round=.25),
                          grp("curl", [cyl("o", [.042, .062, 0], .022, .1, RW_D, axis="z"), cyl("i", [.042, .062, 0], .013, .2, RW_D, axis="z", mode="sub"), box("skin", [.042, .062, 0], [.1, .1, .022], RW_D, mode="sub")], mode="sub")]),
           box("toe", [.022, .037, 0], [.048, .022, .04], RW, round=.3)]
    s.append(grp("legs", [grp("leg", leg, at=[ax, 0, az], rotate=[0, -45, 0])], mirror="xz"))
    s += runners(ax+.018, az+.018, RW)
    about = ("Mass: a thin top with cut corners. Cut: the sunk tray leaving a raised rim, groove in the edge, scalloped lower edge of the apron boards, curled scroll in each foot. "
             "Added: four S-curved legs turned to the corners, standing on two runners. Symmetry: x and z.")
    return about, tags("table", "ground", {"Wood": {"material": "lumber", "finish": ["lacquered"]}}, aka=["soban", "tray table", "low table", "dining tray"], setting=["home", "kitchen"]), [L("Wood", s, .3)]

def soban_round():
    top = .32; R = .28
    s = [lathe("top", [0, top, 0], [[R-.02, -.046], [R-.004, -.04], [R-.006, -.026], [R+.004, -.016], [R+.004, -.006], [R-.006, .002]], RW_L),
         cyl("tray", [0, top+.006, 0], R-.026, .034, RW, mode="sub"),
         ring("tray_line", top-.015, top-.008, R-.052, R-.06, RW_D, mode="sub")]
    ya = top-.075; ra = .225
    apron = grp("apron", [cyl("o", [0, ya, 0], ra, .072, RW), cyl("i", [0, ya, 0], ra-.022, .2, RW_D, mode="sub"),
                          grp("scallops", [cyl("c", [0, 0, 0], .034, .08, RW_D, axis="z")], at=[0, ya-.052, 0], repeat=rad(16, ra), mode="sub"),
                          grp("cusps", [cyl("c", [0, 0, 0], .013, .08, RW_D, axis="z")], at=[0, ya-.03, 0], repeat=rad(16, ra), mode="sub"),
                          ring("bead", ya+.008, ya+.018, ra+.02, ra-.006, RW_D, mode="sub")])
    s.append(apron)
    # tiger leg: heavy shoulder swelling out, thin bent-in shin, paw with toes
    paw = grp("paw", [ball("pad", [.034, .058, 0], [.07, .056, .06], RW_L), box("toe_cut", [.07, .048, .011], [.04, .045, .007], RW_D, mode="sub", mirror="z"),
                      box("sole", [.03, .014, 0], [.2, .03, .2], RW_D, mode="sub")])
    leg = [spl("shank", [[-.004, .262, 0, .034], [.044, .236, 0, .038], [.048, .19, 0, .03], [.006, .135, 0, .018], [-.008, .095, 0, .017], [.012, .058, 0, .022]], RW),
           paw,
           spl("claw_curl", [[.052, .212, 0, .017], [.078, .196, 0, .012], [.072, .172, 0, .01]], RW)]
    d = (ra-.012)/math.sqrt(2)
    s.append(grp("legs", [grp("leg", leg, at=[d, 0, d], rotate=[0, -45, 0])], mirror="xz"))
    s += runners(d+.026, d+.026, RW)
    about = ("Mass: a turned round top with a rounded edge over a ring apron. Cut: the sunk tray leaving a raised rim, a fine inner ring, sixteen scallops with cusps round the apron, toe grooves. "
             "Added: four tiger legs (swelling shoulder, bent-in shin, paw) on two runners. Symmetry: x and z.")
    return about, tags("table", "ground", {"Wood": {"material": "lumber", "finish": ["lacquered"]}}, aka=["soban", "tray table", "round table", "low table"], setting=["home", "kitchen"]), [L("Wood", s, .3)]

# ---------------------------------------------------------------- folding screen
def screen_folding():
    pw, H, f, dp = .46, 1.80, .048, .05
    iw = pw-2*f; a = 24; wc, wl, wd = "#80482b", "#95593a", "#5a311f"
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    fy0, fy1 = .45, 1.53; my = (fy0+fy1)/2; b = .026
    def bar(n, x0, y0, x1, y1, mir="x"):
        k = {"mirror": mir} if mir else {}
        return box(n, [(x0+x1)/2, (y0+y1)/2, .004], [abs(x1-x0)+b, abs(y1-y0)+b, .026], wl, **k)
    def fret(kind):
        h = (fy1-fy0)/2; x1, x2 = .062, .122; out = []
        half = []                       # one quarter: x >= 0, v >= 0 measured from the middle; mirrored in x and y
        if kind == 0:
            half = [(x1, .0, x1, .14), (x1, .14, x2, .14), (x2, .06, x2, .27), (0, .06, x1, .06), (x2, .06, iw/2, .06), (0, .22, x1, .22), (x1, .22, x1, .40), (x1, .34, x2, .34),
                    (x2, .34, x2, .46), (0, .31, 0, .46), (0, .46, x2, .46), (x2, .21, iw/2, .21), (0, 0, 0, .06), (0, .46, 0, h), (x2, .40, iw/2, .40)]
        else:
            half = [(0, 0, x2, 0), (x2, 0, x2, .11), (x1, .08, x1, .24), (0, .16, x1, .16), (x1, .24, iw/2, .24), (x2, .17, iw/2, .17), (0, .16, 0, .34), (0, .30, x2, .30),
                    (x2, .30, x2, .43), (x1, .38, x1, h), (x1, .38, x2, .38), (0, .46, x1, .46), (x2, .11, iw/2, .11)]
        for i, (xa, va, xb, vb) in enumerate(half):      # upper half only: turned 180 degrees it is the lower half
            out.append(bar(f"f{i}", xa, va, xb, vb, "x" if (xa+xb) > 0 else None))
        return [grp("fret", out, at=[0, my, 0], repeat=rad(2, 0, "z"))]
    layers, tl, parts, hinges = [], {}, {}, []
    for i in range(4):
        turn = a if i % 2 == 0 else -a
        px = (i-1.5)*pw*ca
        wood = [box("stile", [pw/2-f/2, H/2, 0], [f, H, dp], wc, round=.08, mirror="x"),
                *[box(f"rail{j}", [0, y, 0], [iw+.01, f, dp-.006], wc) for j, y in enumerate((.135, fy0-f/2, fy1+f/2, H-f/2))],
                box("low_board", [0, .28, -.004], [iw+.01, .28, .026], wl),
                box("top_board", [0, 1.66, -.004], [iw+.01, .18, .026], wl),
                grp("low_carving", [box("field", [0, .28, .012], [iw-.07, .19, .016], wd), box("lozenge", [0, .28, .012], [.10, .10, .1], wd, rotate=[0, 0, 45], mode="sub")], mode="sub"),
                box("lozenge_boss", [0, .28, .008], [.052, .052, .018], wc, rotate=[0, 0, 45]),
                ball("scroll_low", [.085, .28, .004], [.07, .04, .022], wc, mirror="x"),
                grp("top_carving", [box("field", [0, 1.66, .012], [iw-.05, .105, .016], wd)], mode="sub"),
                grp("cloud", [ball("mid", [0, 1.662, .004], [.07, .07, .024], wl),
                              grp("curl", [disc("o", [0, 0, 0], .062, .055, .018, wl), disc("i", [0, 0, 0], .024, .020, .1, wd, mode="sub")], at=[.072, 1.652, .006], mirror="x"),
                              ball("tail", [.125, 1.668, .004], [.05, .028, .018], wl, mirror="x")]),
                box("skirt_cut", [0, 0, 0], [iw-.05, .14, .2], wd, mode="sub"),
                *fret(i % 2)]
        cloth = [box("silk", [0, my, -.015], [iw+.02, fy1-fy0+.02, .012], "#2b2524")]
        g = lambda kids: [grp("panel", kids, at=[round(px, 4), 0, 0], rotate=[0, turn, 0])]
        nw, nc = f"Wood_{i+1}", f"Cloth_{i+1}"
        layers += [L(nw, g(wood), .4), L(nc, g(cloth), .9)]
        tl[nw] = {"material": "lumber", "finish": ["lacquered"]}; tl[nc] = {"material": "silk"}
        if i:
            jx = (i-2)*pw*ca; jz = (-1 if i % 2 else 1)*pw/2*sa
            parts[f"panel_{i+1}"] = {"layers": [nw, nc], "joint": "hinge", "pivot": [round(jx, 3), 0, round(jz, 3)], "axis": [0, 1, 0]}
            hinges += [cyl(f"hinge{i}_{j}", [round(jx, 4), y, round(jz, 4)], .019, .09, BR, round=.15) for j, y in enumerate((.33, .99, 1.65))]
    layers.append(L("Metal", hinges, .35, 1)); tl["Metal"] = {"material": "brass"}
    about = ("Mass: four framed leaves standing in a zigzag. Each: stiles running down as feet, four rails, a carved cloud panel on top, a tall fretwork field over dark silk, a carved lozenge panel below. "
             "Cut: sunk carving fields. Repeats: two fret patterns alternate, each mirrored in x and y. Added: brass hinge knuckles at the three joints.")
    return about, tags("screen", "ground", tl, aka=["folding screen", "byeongpung", "room divider", "partition"], setting=["home", "palace"], parts=parts), layers

# ---------------------------------------------------------------- padlocked box
def strongbox_padlocked():
    W, D, H, seam = .36, .24, .23, .153; wc, wl = "#84462a", "#96552f"
    body = [box("box", [0, seam/2, 0], [W, seam, D], wc, round=.015), box("foot_line", [0, .022, 0], [W+.1, .004, D+.1], RW_D, mode="seam", blend=.003)]
    lid = [box("lid", [0, (seam+H)/2+.001, 0], [W, H-seam-.002, D], wl, round=.02),
           box("panel", [0, H, 0], [W-.07, .006, D-.06], RW_D, mode="seam", blend=.004)]
    def plates(n, y_edge, s, lo, hi):
        leg = .042
        return grp(n, [grp("corner", [box("c", [W/2, y_edge, D/2], [2*leg, 2*leg, 2*leg], BR), ball("scoop_front", [W/2-leg, y_edge+s*leg, D/2], [leg*1.1]*3, BR, mode="sub"),
                                       ball("scoop_side", [W/2, y_edge+s*leg, D/2-leg], [leg*1.1]*3, BR, mode="sub"), ball("scoop_top", [W/2-leg, y_edge, D/2-leg], [leg*1.1]*3, BR, mode="sub")], mirror="xz"),
                       box("skin", [0, (lo+hi)/2, 0], [W+.008, hi-lo, D+.008], BR, mode="intersect", round=.01)])
    nail = lambda n, x, y, z: ball(n, [x, y, z], [.012, .012, .012], BR_D, mirror="x")
    metal = [plates("corners", 0, 1, 0, seam-.003), nail("nail", W/2-.022, .018, D/2+.003),
             grp("mid_strap", [box("s", [W/2, .085, 0], [.01, .03, .15], BR_D, round=.2)], mirror="x"),
             grp("side_pull", [cyl("o", [0, 0, 0], .034, .011, BR_D, axis="x"), cyl("i", [0, 0, 0], .022, .1, BR_D, axis="x", mode="sub"), box("half", [0, -.03, 0], [.1, .06, .1], BR_D, mode="intersect"),
                               ball("boss", [-.001, 0, .028], [.02, .02, .02], BR), ball("boss2", [-.001, 0, -.028], [.02, .02, .02], BR)], at=[W/2+.009, .098, 0], mirror="x"),
             box("hasp_low", [0, .118, D/2+.003], [.07, .06, .012], BR, round=.15),
             box("staple", [0, .112, D/2+.018], [.022, .026, .030], BR_D, round=.2)]
    top = [plates("corners", H, -1, seam+.003, H+.004), nail("nail", W/2-.022, H-.018, D/2+.003),
           box("hasp_plate", [0, .19, D/2+.003], [.075, .06, .012], BR, round=.15),
           box("hasp", [0, .150, D/2+.014], [.034, .08, .012], BR_L, round=.2),
           nail("hasp_nail", .026, .205, D/2+.009),
           grp("handle", [grp("bail", [disc("o", [0, 0, 0], .16, .12, .016, BR_D), disc("i", [0, 0, 0], .128, .09, .1, BR_D, mode="sub"), box("half", [0, .05, 0], [.3, .1, .1], BR_D, mode="intersect")], at=[0, H+.004, .0], rotate=[-62, 0, 0]),
                          cyl("boss", [.071, H+.008, 0], .017, .02, BR, round=.3, mirror="x")])]
    z = D/2+.033
    lock = [box("case", [0, .085, z], [.19, .056, .036], BR, round=.12),
            box("face_line", [0, .085, z+.018], [.165, .036, .008], BR_D, mode="seam", blend=.004),
            cyl("post", [.077, .122, z], .0105, .045, BR_L, mirror="x"),
            cyl("shackle", [0, .142, z], .0105, .165, BR_L, axis="x", round=.4),
            ball("keyhole_boss", [0, .083, z+.019], [.028, .028, .012], BR_L), box("keyhole", [0, .081, z+.025], [.007, .018, .012], "#2b2b2b", mode="sub")]
    w = {"material": "lumber", "finish": ["lacquered"]}; b = {"material": "brass"}
    about = ("Mass: a small box split into body and lid. Cut: parting gap, sunk line round the lid panel, keyhole. Added: scooped brass corner plates, side drop pulls, top bail handle, "
             "hasp over the joint and a Korean bar padlock (case, two posts and sliding bar). Mirrored in x and z.")
    return about, tags("chest", "surface", {"Wood": {**w, "hollow": True}, "Metal": {**b, "hollow": True}, "Wood_lid": w, "Metal_lid": b, "Metal_lock": b},
                       aka=["strongbox", "lockbox", "money box", "coffer", "padlock"], setting=["home", "shop"],
                       parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, seam, -D/2], "axis": [1, 0, 0]},
                              "lock": {"layers": ["Metal_lock"], "joint": "loose"}}), \
        [L("Wood", body, .35), L("Metal", metal, .3, 1), L("Wood_lid", lid, .35), L("Metal_lid", top, .3, 1), L("Metal_lock", lock, .28, 1)]


DIRS = {"bracket_gongpo": "architecture/brackets", "door_lattice_paper": "architecture/doors", "chest_bandaji": "props/furniture", "chest_medicine": "props/furniture",
        "table_soban_square": "props/furniture", "table_soban_round": "props/furniture", "screen_folding": "props/furniture", "strongbox_padlocked": "props/containers"}
FUN = {"table_soban_square": soban_square, "table_soban_round": soban_round}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        about, tg, layers = FUN.get(i, globals().get(i))()
        p = ROOT/"korean"/DIRS[i]/i/"candidates"/"c01.json"; p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
