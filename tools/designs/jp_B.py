"""Japanese statues, batch B.  python tools/designs/jp_B.py [kitsune|buddha|turtle ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
ST, ST2, DK, VM, MOSS, EARTH, EARTH2 = "#9a9c94", "#7d8079", "#5f635f", "#b8432f", "#6f8a45", "#6b5338", "#57432c"
TIM, AGED, PALE, TILE, TILE2, GOLD, IRON, PL = "#5b3b28", "#8a6242", "#b58a5c", "#6d7787", "#59626f", "#c39a3c", "#3b3f45", "#e6dfcd"

PL2, DR2 = "#b4b2a4", "#73766f"
def sp(n, pts, c, blend=0, **k):
    return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}

# ---------------- kitsune ----------------
def fox_chest(n, c, g, bl):
    """Chest and neck masses, grown by g (the bib reuses them)."""
    return [ball(n+"_chest", [0, .98, .10], [.42+2*g, .58+2*g, .40+2*g], c),
            sp(n+"_neck", [[0, 1.00, .08, .17+g], [0, 1.22, .13, .125+g], [0, 1.42, .15, .11+g]], c, blend=bl)]

def thigh_x(y, z):
    return .21+.12*math.sqrt(max(0, 1-((y-.60)/.22)**2-((z+.10)/.21)**2))
def chest_z(x, y):
    """Front of the bib (chest mass grown 2.2 cm)."""
    return .10+.222*math.sqrt(max(0, 1-(x/.232)**2-((y-.98)/.312)**2))
def tail():
    T = [(.05, .56, -.33, .11), (.17, .66, -.47, .16), (.22, .96, -.49, .225), (.18, 1.30, -.42, .18), (.14, 1.54, -.40, .11), (.13, 1.67, -.51, .075), (.13, 1.63, -.63, .052), (.13, 1.53, -.60, .028)]
    def groove(n, side, ang):
        pts = []
        for i in range(1, 6):
            (x, y, z, rr), a, b = T[i], T[i-1], T[i+1]
            ty, tz = b[1]-a[1], b[2]-a[2]; m = math.hypot(ty, tz); ny, nz = -tz/m, ty/m
            a_ = math.radians(ang+(i-3)*9)
            pts.append([round(x+side*rr*math.cos(a_), 3), round(y+rr*math.sin(a_)*ny, 3), round(z+rr*math.sin(a_)*nz, 3), [.008, .018, .026, .022, .014][i-1]])
        return sp(n, pts, ST2, mode="sub")
    return grp("Tail", [sp("brush", T, ST), *[groove(f"groove_{i}", sd, a) for i, (sd, a) in enumerate((sd, a) for sd in (1, -1) for a in (-48, 0, 48))]], blend=.015)
def kitsune():
    H = [0, 1.50, .18]   # head centre
    body = [ball("rump", [0, .62, -.16], [.50, .50, .56], ST),
            sp("back", [[0, .66, -.18, .22], [0, .90, -.04, .20], [0, 1.08, .06, .17]], ST, blend=.06),
            *[dict(s, blend=.05) for s in fox_chest("b", ST, 0, .06)],
            grp("Haunches", [ball("thigh", [.21, .60, -.10], [.24, .44, .42], ST2),
                             sp("shin", [[.25, .55, .06, .09], [.25, .44, .16, .07]], ST2, blend=.03),
                             ball("hindpaw", [.25, .44, .19], [.15, .11, .26], ST, blend=.02),
                             box("toes", [.25, .43, .32], [.012, .10, .07], ST, mode="sub", repeat=lin(2, 1, 1, .048)),
                             *[sp(f"lock{i}", [[round(thigh_x(y, z), 3), y, z, rr] for y, z, rr in pts], ST2, mode="sub") for i, pts in enumerate(
                                 [[(.72, .02, .012), (.72, -.09, .018), (.64, -.20, .006)], [(.63, .05, .012), (.61, -.07, .018), (.52, -.16, .006)]])]], mirror="x", blend=.015),
            grp("Chest_tuft", [sp("mid", [[0, .90, .245, .045], [0, .80, .265, .030], [0, .73, .255, .008]], ST)], blend=.012),
            # straight left leg, raised right paw on the jewel
            grp("Leg_left", [sp("leg", [[-.12, .95, .20, .085], [-.12, .66, .26, .062], [-.12, .45, .27, .056]], ST),
                             ball("paw", [-.12, .44, .30], [.16, .12, .22], ST, blend=.03),
                             box("toes", [-.12, .43, .41], [.012, .09, .07], ST, mode="sub", repeat=lin(2, 1, 1, .05))], blend=.02),
            grp("Leg_right", [sp("leg", [[.12, .95, .20, .085], [.13, .74, .30, .060], [.13, .63, .34, .054]], ST),
                              ball("paw", [.13, .625, .37], [.16, .11, .21], ST, blend=.03),
                              box("toes", [.13, .60, .48], [.012, .09, .07], ST, mode="sub", repeat=lin(2, 1, 1, .05))], blend=.02),
            grp("Head", [ball("skull", H, [.31, .27, .29], ST),
                         grp("cheeks", [ball("cheek", [.085, H[1]-.055, H[2]+.03], [.18, .13, .19], ST)], mirror="x", blend=.04),
                         sp("muzzle", [[0, H[1]-.02, H[2]+.08, .09], [0, H[1]-.055, H[2]+.20, .05], [0, H[1]-.06, H[2]+.30, .03]], ST, blend=.035),
                         ball("nose", [0, H[1]-.045, H[2]+.325], [.055, .045, .04], DK),
                         box("mouth", [0, H[1]-.085, H[2]+.24], [.30, .011, .22], DK, mode="sub", rotate=[4, 0, 0]),
                         ball("socket", [.082, H[1]+.025, H[2]+.135], [.085, .040, .08], DK, mode="sub", rotate=[0, 0, 22], mirror="x"),
                         grp("eyes", [ball("eye", [.076, H[1]+.022, H[2]+.11], [.055, .028, .04], GOLD, rotate=[0, 0, 22]),
                                      sp("brow", [[.032, H[1]+.042, H[2]+.135, .009], [.082, H[1]+.064, H[2]+.118, .017], [.132, H[1]+.072, H[2]+.072, .004]], ST2)], mirror="x"),
                         grp("locks", [sp("lock_up", [[.085, H[1]-.035, H[2]+.03, .062], [.155, H[1]-.072, H[2]-.02, .034], [.215, H[1]-.062, H[2]-.06, .002]], ST),
                                       sp("lock_low", [[.075, H[1]-.08, H[2]+.03, .050], [.13, H[1]-.135, H[2]-.01, .028], [.165, H[1]-.18, H[2]-.05, .002]], ST)], mirror="x", blend=.022),
                         grp("ears", [grp("ear", [box("slab", [0, 0, 0], [.21, .27, .085], ST, round=.04),
                                                  grp("trim", [box("t", [.149, .037, 0], [.2, .6, .3], ST, rotate=[0, 0, 22])], mirror="x", mode="sub"),
                                                  box("back_taper", [0, .06, -.098], [.4, .5, .11], ST, mode="sub", rotate=[13, 0, 0]),
                                                  grp("hollow", [box("h", [0, -.015, .045], [.13, .18, .065], VM),
                                                                 grp("trim2", [box("t", [.135, .037, .045], [.2, .5, .3], VM, rotate=[0, 0, 22])], mirror="x", mode="sub")], mode="sub")],
                                          at=[.115, H[1]+.185, H[2]-.03], rotate=[-6, 0, -17])], mirror="x")], blend=.025),
            tail()]
    seamc = DK
    plinth_ = [box("base", [0, .085, 0], [1.16, .17, 1.34], ST2, round=.04),
               box("base_joints", [0, .085, 0], [.56, .5, 2.0], seamc, mode="seam", blend=.014),
               box("die", [0, .245, 0], [.94, .15, 1.10], ST),
               box("die_joints", [0, .245, -.10], [2.0, .5, .46], seamc, mode="seam", blend=.012),
               box("panel", [0, .245, .55], [.48, .11, .06], DK, mode="sub"),
               box("characters", [0, .245, .525], [.045, .08, .025], ST, repeat=lin(5, 1, 1, .085), round=.2),
               box("cap", [0, .355, 0], [1.06, .07, 1.22], ST, round=.1),
               box("chip", [.59, .16, .68], [.17, .17, .17], ST, mode="sub", rotate=[35, 45, 20]),
               ]
    stone = plinth_ + body
    hem = lambda nm, g, c: [cyl(nm+"_hem", [0, 1.17, .30], .33-g, .8, c, axis="z"), cyl(nm+"_side", [0, 1.22, .36], .39-g, .8, c, axis="x", mode="intersect"),
                            box(nm+"_top", [0, 1.04, .30], [.7, .52-2*g, .8], c, mode="intersect")]
    VD = "#7e2a1e"
    accent = [grp("Bib", [*fox_chest("v", VM, .022, .06), grp("cutter", hem("cut", 0, VM), mode="intersect"),
                          grp("stitch", hem("st", .028, VD), mode="seam", blend=.014),
                          sp("fold", [[.045, 1.17, chest_z(.045, 1.17)+.012, .010], [.07, 1.02, chest_z(.07, 1.02)+.022, .030], [.085, .86, chest_z(.085, .86)+.017, .022]], VM, mode="sub", mirror="x")]),
              grp("Neck_band", [*fox_chest("w", VM, .02, .06), box("band", [0, 1.29, .10], [.6, .065, .7], VM, mode="intersect", round=.2)]),
              ball("knot_back", [0, 1.285, -.035], [.10, .07, .08], VM),
              sp("tie_end", [[.015, 1.28, -.045, .028], [.055, 1.21, -.09, .024], [.085, 1.11, -.115, .016]], VM, mirror="x"),
              ball("jewel", [.13, .475, .38], .185, VM),
              ring("jewel_band", .46, .49, .1, .07, GOLD, at=[.13, 0, .38])]
    return ("Mass: stepped plinth (base, step, die with a sunk panel on each face, cap) carrying a seated fox: rump, spine, chest and neck blended, haunches and ears mirrored, "
            "one straight foreleg, one raised onto the jewel. Cut: mouth, eye sockets, inner ears, toes, tail grooves. Bib = the chest masses grown 2 cm and clipped.",
            [L("Stone", stone, .9), L("Accent", accent, .6)])

# ---------------- buddha head ----------------
def face_z(x, y):
    """Front surface of cranium + jaw, to lay grooves on the face."""
    a = 1-(x/.62)**2-(y/.70)**2; b = 1-(x/.525)**2-((y+.25)/.475)**2
    return max(.62*math.sqrt(a) if a > 0 else 0, .08+.55*math.sqrt(b) if b > 0 else 0)
def buddha():
    def curls(n, y, r, k, half, d=.135):
        return grp(n, [ball("curl", [0, 0, 0], d, ST2, repeat=rad(k, r))], at=[0, y, 0], rotate=[0, 180/k if half else 0, 0])
    rows = [curls(f"row{i}", y, round(.62*math.sqrt(1-(y/.7)**2), 3), k, i % 2) for i, (y, k) in enumerate(
        [(-.10, 27), (.03, 28), (.16, 28), (.29, 26), (.42, 23), (.53, 18)])]
    hair = grp("Curls", [ball("cap", [0, 0, 0], [1.275, 1.43, 1.275], ST2), *rows,
        cyl("hairline", [0, -.12, .55], .555, .80, ST2, axis="z", mode="sub"),
        ball("ear_room", [.64, -.17, -.04], [.36, .84, .32], ST2, mode="sub", mirror="x"),
        box("nape", [0, -.67, -.1], [1.7, 1.0, 1.7], ST2, mode="sub")])
    def on(d, k=1.0):
        a = 1/math.sqrt((d[0]/.62)**2+(d[1]/.70)**2+(d[2]/.62)**2)*k
        return [round(v*a, 3) for v in d]
    crack = [[.04, 1.06, .04, .020], [.12, .93, .22, .040], [.14, .72, .30, .048], [*on((.33, .72, .46), 1.06), .040], [*on((.36, .54, .62), 1.05), .046],
             [*on((.62, .50, .52), 1.02), .052], [*on((.56, .24, .66), 1.0), .034], [*on((.64, .12, .60), 1.0), .032], [*on((.55, -.08, .70), 1.0), .028], [*on((.56, -.26, .60), .98), .007]]
    head = [ball("cranium", [0, 0, 0], [1.24, 1.40, 1.24], ST),
            ball("jaw", [0, -.25, .08], [1.05, .95, 1.10], ST, blend=.08),
            ball("chin", [0, -.53, .43], [.36, .19, .25], ST, blend=.10),
            cyl("neck", [0, -.85, -.06], .36, .75, ST, blend=.08),
            ring("fold1", -.80, -.775, .5, .338, ST2, at=[0, 0, -.06], mode="sub"),
            ring("fold2", -.93, -.905, .5, .338, ST2, at=[0, 0, -.06], mode="sub"),
            # closed eyes: shallow socket, soft almond lid, one groove
            ball("socket", [.235, .04, .63], [.36, .19, .17], ST, mode="sub", blend=.04, mirror="x"),
            ball("lid", [.232, .022, .528], [.31, .12, .125], ST, blend=.035, mirror="x"),
            sp("lid_line", [[.10, .012, .588, .008], [.17, -.008, .598, .010], [.25, -.012, .595, .010], [.355, .014, .555, .008]], DK, mode="sub", mirror="x"),
            # brow and nose in one arc
            sp("brow_nose", [[.43, .07, .46, .010], [.30, .172, .548, .022], [.15, .19, .605, .028], [.052, .11, .628, .032], [.012, -.02, .645, .040], [0, -.155, .678, .060]], ST, blend=.045, mirror="x"),
            grp("Nostrils", [ball("wing", [.055, -.175, .645], [.095, .072, .095], ST, blend=.025),
                             ball("hole", [.040, -.215, .69], [.042, .028, .05], DK, mode="sub")], mirror="x"),
            ball("upper_lip", [0, -.302, .612], [.34, .10, .145], ST, blend=.022),
            ball("lower_lip", [0, -.382, .596], [.28, .11, .15], ST, blend=.022),
            sp("parting", [[-.19, -.315, .628, .007], [-.09, -.347, .668, .012], [0, -.336, .678, .013], [.09, -.347, .668, .012], [.19, -.315, .628, .007]], DK, mode="sub"),
            ball("urna", [0, .235, .59], .075, ST2),
            grp("Ears", [ball("ear", [.595, -.13, -.04], [.14, .70, .29], ST),
                         ball("lobe", [.59, -.44, -.01], [.12, .30, .19], ST, blend=.06),
                         ball("hollow", [.675, -.08, -.02], [.11, .46, .17], ST2, mode="sub"),
                         ball("tragus", [.625, -.12, .03], [.07, .13, .08], ST, blend=.015)], mirror="x"),
            ball("ushnisha", [0, .755, -.04], [.60, .52, .60], ST2),
            hair,
            grp("Top_curls", [curls("t0", .82, .29, 15, 0, .125), curls("t1", .915, .245, 12, 1, .125), curls("t2", .995, .15, 8, 0, .12), ball("t3", [0, 1.04, 0], .12, ST2)], at=[0, 0, -.04]),
            sp("great_crack", crack, DK, mode="sub", curvature=0) if False else dict(sp("great_crack", crack, DK, mode="sub"), curvature=0),
            # the missing chunk: two flat faces knocked out of the temple
            box("chunk_a", [.49, .46, .40], [.36, .36, .36], "#aaaca2", mode="sub", rotate=[28, 38, 30]),
            box("chunk_b", [.56, .29, .35], [.28, .26, .30], "#aaaca2", mode="sub", rotate=[-10, 52, -24]),
            box("break_a", [0, -1.47, 0], [2, .7, 2], ST2, mode="sub", rotate=[10, 0, 13]),
            box("break_b", [.30, -1.36, .15], [.9, .5, 1.1], ST2, mode="sub", rotate=[-22, 25, -20]),
            box("break_c", [-.34, -1.34, -.2], [.7, .45, .8], ST2, mode="sub", rotate=[18, -30, 34])]
    fallen = grp("Fallen_head", head, at=[-.20, .33, 0], rotate=[-14, 18, 70])
    def block(n, at, size, rot, c):
        return grp(n, [box("stone", [0, 0, 0], size, c, round=.04), box("chip", [size[0]/2, size[1]/2, size[2]/2], [size[0]*.6]*3, c, mode="sub", rotate=[30, 40, 25]),
                       box("chip2", [-size[0]/2, size[1]/2, -size[2]/3], [size[1]*.7]*3, c, mode="sub", rotate=[45, 10, 45])], at=at, rotate=rot)
    stone = [fallen,
             block("block_a", [1.05, .10, .55], [.48, .36, .36], [14, 30, -18], ST2),
             block("block_b", [.95, .07, -.55], [.38, .30, .32], [-22, -40, 14], ST),
             block("block_c", [-.90, .08, .78], [.32, .28, .36], [16, 15, 26], ST),
             box("above_ground", [0, 3, 0], [8, 6, 8], ST, mode="intersect")]
    MS2 = "#5f7d3c"
    lump = lambda n, d, a, c=MOSS: ball(n, on(d, 1.04), [a, a*.8, a*.9], c, blend=.09)
    moss = grp("Moss", [ball("outer", [0, 0, 0], [1.37, 1.53, 1.37], MOSS),
                        ball("inner", [0, 0, 0], [1.19, 1.35, 1.19], MOSS, mode="sub"),
                        grp("patches", [lump("p0", (.70, .52, -.50), .44), lump("p1", (.62, .76, -.22), .30, MS2), lump("p2", (.84, .28, -.45), .30, MS2), lump("p3", (.55, .60, -.62), .24),
                                        lump("p5", (.82, .05, -.58), .20), lump("p7", (.64, .10, .66), .13)], mode="intersect")],
               at=[-.20, .33, 0], rotate=[-14, 18, 70])
    heap = lambda n, x, y, z, a, b, c, col=EARTH: ball(n, [x, y, z], [a, b, c], col, blend=.07)
    ground = [ball("patch", [-.05, -.02, .02], [2.45, .28, 1.85], EARTH),
              heap("rim_front", -.45, .03, .58, .85, .34, .42), heap("rim_front_r", .25, .02, .55, .70, .24, .40, EARTH2), heap("rim_back", -.50, .03, -.56, .90, .36, .40),
              heap("rim_back_r", .28, .01, -.60, .66, .22, .42, EARTH2), heap("rim_crown", -1.02, .02, .04, .44, .34, .80), heap("spit", .98, -.01, .12, .62, .16, .55),
              box("edge_cut_a", [1.45, 0, .55], [.6, 1, 1.0], EARTH2, mode="sub", rotate=[0, 38, 0]), box("edge_cut_b", [-1.35, 0, -.72], [.6, 1, 1.0], EARTH2, mode="sub", rotate=[0, 32, 0]),
              box("edge_cut_c", [.1, 0, 1.16], [1.0, 1, .5], EARTH2, mode="sub", rotate=[0, -12, 0]),
              box("above", [0, 1, 0], [5, 2, 5], EARTH, mode="intersect"),
              box("pebbles", [-.05, .09, .76], [.11, .09, .10], ST2, rotate=[20, 30, 15], round=.15), box("pebble_b", [1.12, .07, -.12], [.13, .10, .11], ST, rotate=[-14, 50, 22], round=.1),
              moss]
    return ("Mass: a head modelled upright (cranium, jaw, neck, ushnisha) then laid on its side as one group and clipped at ground level. Cut: closed-eye slits and sockets, "
            "lip parting, neck folds, cracks, tilted break planes. Curls: one ball repeated round each row. Face mirrored. Broken blocks and earth mound.",
            [L("Stone", stone, .92), L("Ground", ground, 1)])

# ---------------- turtle ----------------
def leg(n, x, z, step):
    s_ = 1 if x > 0 else -1
    return grp(n, [sp("limb", [[0, .44, 0, .25], [.14*s_, .30, step*.4, .255], [.20*s_, .18, step, .235]], ST),
                   ball("foot", [.22*s_, .10, step+.05], [.58, .32, .62], ST, blend=.05),
                   box("scales", [.2*s_, .25, step], [1.4, .085, 1.4], DK, mode="seam", blend=.022),
                   ball("claw", [.22*s_, .06, step+.37], [.11, .12, .19], DK, repeat=lin(3, 1, 1, .16)),
                   ], at=[x, 0, z], blend=.05)
def scaled(sh, k, o):
    """A shape or group shrunk by k about point o (top level), children about their own origin."""
    d = dict(sh)
    if "at" in d: d["at"] = [o[i]+(v-o[i])*k for i, v in enumerate(d["at"])]
    if "size" in d: d["size"] = [v*k for v in d["size"]]
    if "profile" in d: d["profile"] = [[a*k, b*k] for a, b in d["profile"]]
    if "blend" in d: d["blend"] *= k
    if "repeat" in d: d["repeat"] = {a: ([v*k for v in b] if a == "steps" else b*k if a == "radius" else b) for a, b in d["repeat"].items()}
    if "children" in d: d["children"] = [scaled(c, k, (0, 0, 0)) for c in d["children"]]
    return d
def turtle():
    Y, B = .54, .26                               # shell centre above the slab top, slab height
    dome = lambda n, size, c, **k: ball(n, [0, Y, -.05], size, c, **k)
    above = lambda c: box("above", [0, Y+1, 0], [3, 2, 3], c, mode="intersect")
    def tiles(n, d, c, outer=True, **k):
        h = lambda nm, rot, **q: S("polygon", nm, [0, 0, 0], [d, 2, d], c, points=6, rotate=[0, rot, 0], **q)
        cell = lambda nm, r: grp(nm, [h("hex", 30)], repeat=rad(6, r))
        return grp(n, [h("centre", 30), cell("ring1", .53), h("ring2", 30, repeat=rad(6, .918)), *([cell("ring3", 1.06)] if outer else [])], at=[0, Y+1.02, -.05], **k)
    rx, rz = .88, 1.12
    lobes = [ball(f"lobe{i}", [round(rx*math.sin(math.radians(a)), 3), 0, round(rz*math.cos(math.radians(a)), 3)], [.36, .15, .36], ST2) for i, a in enumerate((0, 22, 45, 68, 90))]
    nk = lambda dy, z: [0, Y+dy, z]
    turtle_ = [ball("belly", [0, Y, -.05], [1.56, .56, 1.96], ST2),
            leg("leg_front_right", .42, .60, .22), leg("leg_front_left", -.42, .60, -.02),
            leg("leg_back_right", .42, -.68, -.10), leg("leg_back_left", -.42, -.68, .12),
            grp("Shell", [dome("under", [1.74, 1.10, 2.20], DK), above(DK)]),
            grp("Plates", [dome("plate_dome", [1.82, 1.18, 2.28], ST), tiles("tiles", .56, ST, mode="intersect"), above(ST),
                           tiles("insets", .33, DK, outer=False, mode="seam", blend=.022)]),
            grp("Rim", [ball("disc", [0, Y, -.05], [1.92, .66, 2.40], ST2),
                        box("slab", [0, Y+.015, 0], [3, .15, 3], ST2, mode="intersect"),
                        grp("Scallops", lobes, at=[0, Y+.015, -.05], mirror="xz")]),
            grp("Neck_head", [sp("neck", [[*nk(-.06, .80), .27], [*nk(.08, 1.12), .235], [*nk(.27, 1.33), .22]], ST),
                              ball("head", nk(.36, 1.46), [.52, .44, .54], ST, blend=.05),
                              sp("beak", [[*nk(.37, 1.56), .19], [*nk(.34, 1.76), .11], [*nk(.27, 1.84), .065], [*nk(.20, 1.845), .022]], ST, blend=.035),
                              box("wrinkles", nk(.08, 1.11), [.7, .09, .7], ST2, mode="seam", blend=.03, rotate=[58, 0, 0]),
                              box("mouth", [0, Y+.285, 1.74], [.6, .024, .40], DK, mode="sub", rotate=[7, 0, 0]),
                              box("mouth_in", [0, Y+.285, 1.66], [.17, .04, .30], DK, round=.5),
                              ball("socket", [.215, Y+.43, 1.60], [.14, .11, .15], DK, mode="sub", mirror="x"),
                              ball("eye", [.178, Y+.428, 1.60], .095, DK, mirror="x"),
                              sp("brow", [[.08, Y+.50, 1.70, .028], [.185, Y+.50, 1.59, .042], [.21, Y+.45, 1.43, .014]], ST2, mirror="x")], blend=.04),
            sp("tail", [[0, Y, -1.02, .17], [0, Y-.20, -1.34, .10], [.14, Y-.34, -1.50, .032]], ST, blend=.03),
            grp("Cloth", [dome("drape", [1.89, 1.25, 2.35], PL2), box("band", [0, Y+.72, -.05], [3, 1.0, .80], PL2, mode="intersect"),
                          box("border", [0, Y+.74, -.05], [3, .93, .66], VM, mode="seam", blend=.02)]),
            grp("Saddle", [box("block", [0, Y+.52, -.05], [.90, .34, 1.02], ST2, round=.02),
                           ball("lotus_side", [.455, Y+.415, -.05], [.09, .17, .17], ST, repeat=lin(1, 1, 6, 0, 0, .17), mirror="x"),
                           box("lip", [0, Y+.70, -.05], [1.00, .08, 1.14], ST, round=.06)])]
    slab = [box("slab", [0, B/2, .06], [2.40, B, 3.30], DR2, round=.03),
            box("cut_a", [1.26, B, 1.55], [.6, .6, .9], DR2, mode="sub", rotate=[10, 40, 28]), box("cut_b", [-1.30, B, .60], [.4, .5, 1.1], DR2, mode="sub", rotate=[-8, -12, -34]),
            box("cut_c", [-.95, B, -1.62], [1.0, .5, .5], DR2, mode="sub", rotate=[30, 24, -8]), box("cut_d", [1.28, B, -.90], [.4, .6, 1.0], DR2, mode="sub", rotate=[6, -20, 40]),
            box("crack", [.62, B, -1.15], [.022, .5, 1.3], DK, mode="sub", rotate=[0, -38, 12])]
    body = slab + [grp("Turtle", turtle_, at=[0, B, 0])]

    y0 = Y+.75                                    # top of the saddle
    ey = y0+.80; D, H = .68, .40                  # eave height, roof half depth and rise
    wedge = grp("Gable", [box("tri", [0, .17, 0], [.64, .34, 1.0], AGED),
                          box("cut", [0, .735, .25], [1.0, 1.0, 3], AGED, mode="sub", rotate=[30, 0, 0], mirror="z")], at=[0, ey-.04, 0])
    wood = [box("sill", [0, y0+.05, 0], [.98, .10, 1.10], TIM, round=.02),
            box("walls", [0, y0+.41, -.02], [.66, .62, .74], PALE),
            box("side_panel", [.33, y0+.22, 0], [.05, .19, .54], AGED, mode="sub", mirror="x"),
            box("window", [.33, y0+.49, 0], [.08, .22, .40], "#2a1c14", mode="sub", mirror="x"),
            box("lattice_v", [.31, y0+.49, 0], [.03, .23, .028], TIM, mirror="x", repeat=lin(1, 1, 4, 0, 0, .09)),
            box("lattice_h", [.31, y0+.49, 0], [.03, .026, .41], TIM, mirror="x", repeat=lin(1, 2, 1, 0, .08)),
            box("back_panel", [.15, y0+.41, -.39], [.22, .50, .05], AGED, mode="sub", mirror="x"),
            box("door_recess", [0, y0+.37, .35], [.46, .52, .08], TIM, mode="sub"),
            box("doors", [.108, y0+.37, .315], [.20, .50, .04], AGED, mirror="x", round=.02),
            box("posts", [.36, y0+.42, .40], [.09, .66, .09], TIM, mirror="xz", round=.08),
            box("wall_plate_x", [0, y0+.76, .40], [.92, .09, .10], TIM, mirror="z"),
            box("wall_plate_z", [.36, y0+.76, 0], [.09, .09, .90], TIM, mirror="x"),
            wedge,
            grp("Rafters", [box("rafter", [0, 0, 0], [.04, .05, .24], AGED, repeat=lin(8, 1, 1, .128))], at=[0, ey-.015, .55], rotate=[30, 0, 0], mirror="z"),
            grp("Barge", [box("board", [0, 0, 0], [.055, .10, .80], TIM)], at=[.535, ey+H/2-.085, D/2], rotate=[31, 0, 0], mirror="xz")]
    tile = [gable_roof("Roof", 1.10, D, H, TILE, TILE2, at=(0, ey, 0), ridge=.085, pitch=.137, roll=.03, course=.17, t=.045, sag=.045)]
    metal = [grp("Door_fittings", [box("strap", [.15, y0+.52, .34], [.12, .04, .02], IRON, mirror="x", repeat=lin(1, 2, 1, 0, .30)),
                                   cyl("pull", [.04, y0+.37, .345], .028, .03, GOLD, axis="z", mirror="x")]),
             lathe("giboshi", [.28, ey+H+.16, 0], [[.055, -.06], [.04, -.02], [.065, .025], [0, .10]], GOLD, mirror="x")]
    def small(shapes):
        out = [scaled(x, .86, (0, y0, 0)) for x in shapes]
        for x in out: x["at"] = [x["at"][0], x["at"][1]+B, x["at"][2]] if "at" in x else [0, B, 0]
        return out
    return ("Mass: a low domed shell on a belly, four thick legs in a walking gait, short neck and hooked beak, all on a split rock slab. Cut: hexagon plates (a dome clipped by hex prisms), "
            "inset seams, leg scale seams, neck folds, mouth, saddle panels, side windows. A stone cloth and saddle carry the sill, posts, plates, rafters and a tiled gable roof.",
            [L("Stone", body, .9), L("Wood", small(wood), .8), L("Tile", small(tile), .7), L("Metal", small(metal), .4, 1)])

SPECS = {"turtle": ("statue_turtle_shrine", turtle), "kitsune": ("statue_kitsune", kitsune), "buddha": ("statue_buddha_head", buddha)}
def write(keys):
    for k in keys:
        d, f = SPECS[k]; about, layers = f()
        p = ROOT/"japanese/props/statues"/d/"candidates/c02.json"
        json.dump({"about": about, "layers": layers}, open(p, "w", newline="\n"), indent=1)
if __name__ == "__main__": write(sys.argv[1:] or SPECS)
