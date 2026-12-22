"""Japanese set, batch N (climbing kiln, court ox carriage, river boat).  python tools/designs/jp_N.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, VERM, PLASTER = "#5b3b28", "#8a6242", "#b58a5c", "#b8432f", "#e6dfcd"
ST, DKST, STRAW, BAMBOO, GOLD, BRONZE, IRON, EARTH = "#9a9c94", "#5f635f", "#d9bf7a", "#a8a35a", "#c39a3c", "#6f7f5f", "#3b3f45", "#6b5338"
THATCH = "#8d7a48"


def kiln_noborigama():
    CLAY, CLAY2, BRICK, BRICK2, SOOT, EMBER = "#c09a72", "#a47c58", "#a85a40", "#8c4935", "#2b2624", "#e0621f"
    TURF, EARTH2, STONE = "#6f8a45", "#7a6142", "#8d8f86"
    Y0, Z0, DZ, DY = .42, .95, 1.45, .55          # floor and centre of the lowest chamber, spacing up the slope
    K = DY/DZ
    ground = lambda z: max(.08, Y0-.05+(Z0-z)*K)   # top of the earth bank

    def blob(n, at, size, c, **k): return ball(n, at, size, c, **k)
    plaster, brick = [], []
    # width, crown height, depth, sag offset: no two alike
    for i, (W, Hh, D, sx) in enumerate([(2.35, .98, 1.66, -.25), (2.12, 1.06, 1.54, .30), (1.94, .92, 1.62, -.05)]):
        y, z = Y0+i*DY, Z0-i*DZ; X = W/2
        kids = [blob("dome", [0, 0, 0], [W*1.6, 2*Hh, D], CLAY, blend=0),
                box("ends", [0, .9, 0], [W, 2.6, D+.4], CLAY, round=.22, mode="intersect"),
                blob("sag", [sx, Hh+.55, .06], [1.5, 1.30, 2.2], CLAY, mode="sub", blend=.16),
                blob("patch", [-.34+sx, Hh*.82, D*.30], [.62, .50, .55], CLAY2, mode="paint"),
                blob("soot", [X, Hh*.80, 0], [.50, .62, .42], "#5a463a", mode="paint", blend=.14),
                box("crack", [sx*.6+.2, Hh*.8, D*.25], [.018, .8, .9], SOOT, mode="seam", blend=.026, rotate=[0, 24, 33]),
                grp("port_recess", [box("jambs", [X, .18, 0], [.36, .60, .56], CLAY2), cyl("head", [X, .46, 0], .28, .36, "#4a3428", axis="x")], mode="sub", mirror="x"),
                cyl("spy_hole", [X-.18, .42, 0], .065, .5, SOOT, axis="x", mode="sub", mirror="x")]
        plaster.append(grp(f"Chamber_{i+1}", kids, at=[0, y, z]))
        brick.append(grp(f"Door_arch_{i+1}", [box("jambs", [X-.01, .13, 0], [.17, .66, .78], BRICK), cyl("head", [X-.01, .46, 0], .39, .17, BRICK, axis="x"),
                                              grp("inner", [box("jambs", [X, .13, 0], [.5, .68, .54], BRICK2), cyl("head", [X, .46, 0], .27, .5, BRICK2, axis="x")], mode="sub")],
                         at=[0, y, z], mirror="x"))

    # fire box at the foot with a wide glowing mouth
    fz = 2.3
    fire = grp("Fire_box", [cyl("vault", [0, .06, 0], .86, 1.40, BRICK, axis="z", round=.14),
                            box("above", [0, 1.1, 0], [3, 2.1, 3], BRICK, mode="intersect"),
                            box("courses", [0, .45, 0], [2.4, .012, 2], SOOT, mode="seam", blend=.018, repeat=lin(1, 5, 1, 0, .17, 0)),
                            blob("soot", [0, .92, .72], [.70, .50, .50], "#3f302a", mode="paint", blend=.16),
                            grp("mouth", [box("jambs", [0, .22, .62], [.74, .50, .9], "#6a2c14"), cyl("head", [0, .45, .62], .37, .9, "#6a2c14", axis="z")], mode="sub")], at=[0, 0, fz])
    rim = grp("Mouth_arch", [box("jambs", [0, .23, 0], [1.02, .46, .18], BRICK2), cyl("head", [0, .45, 0], .51, .18, BRICK2, axis="z"),
                             grp("inner", [box("jambs", [0, .22, 0], [.74, .50, .5], SOOT), cyl("head", [0, .45, 0], .37, .5, SOOT, axis="z")], mode="sub"),
                             box("voussoirs", [0, .45, 0], [.018, .2, .4], SOOT, mode="seam", blend=.018, repeat=rad(11, .45, "z")),
                             box("hearth_sill", [0, .05, .12], [1.2, .10, .40], BRICK, round=.1)], at=[0, 0, fz+.70])

    cz = Z0-2*DZ-1.02
    chim = grp("Chimney", [box("shaft", [0, 2.35, cz], [.78, 2.5, .78], BRICK, cone=.10, round=.03),
                           box("courses", [0, 2.5, cz], [1.2, .012, 1.2], SOOT, mode="seam", blend=.018, repeat=lin(1, 10, 1, 0, .2, 0)),
                           box("collar", [0, 3.55, cz], [.86, .14, .86], BRICK2, round=.08),
                           box("cap", [0, 3.69, cz], [.72, .16, .72], BRICK, round=.06),
                           blob("soot", [0, 3.7, cz], [1.3, .7, 1.3], "#4a342c", mode="paint", blend=.2),
                           box("flue", [0, 3.7, cz], [.42, .8, .42], SOOT, mode="sub")])

    # the earth bank: one slope, turf on its shoulders, a stone retaining wall and a flight of steps on +x
    tilt = math.degrees(math.atan(K))
    def under_slope(c, lift=0):     # keep what lies below the slope plane
        n = (math.sin(math.radians(tilt)), math.cos(math.radians(tilt)))   # (z, y) of the plane normal
        zc = -.5; yc = Y0-.05+(Z0-zc)*K+lift
        return box("slope_cut", [0, yc-4*n[1], zc-4*n[0]], [12, 8, 16], c, mode="intersect", rotate=[tilt, 0, 0])
    bank = [grp("Bank", [box("mass", [0, 1.2, -1.2], [3.5, 2.4, 5.2], EARTH, round=.12), under_slope(EARTH),
                         box("batter", [2.05, 1.0, -1.2], [.6, 4, 7], EARTH, mode="sub", rotate=[0, 0, 16], mirror="x"),
                         blob("turf_a", [-1.55, ground(-.4), -.4], [1.1, 1.3, 2.0], TURF, mode="paint"),
                         blob("turf_b", [-1.4, ground(-2.7), -2.7], [1.3, 1.5, 1.7], "#63793d", mode="paint")]),
            box("yard", [0, .06, 2.55], [3.5, .14, 2.3], EARTH2, round=.3),
            blob("tussock_a", [-1.55, ground(.3)-.04, .3], [.55, .34, .75], TURF),
            blob("tussock_b", [-1.45, ground(-1.7)-.04, -1.7], [.62, .40, .66], "#63793d"),
            grp("Retaining_wall", [box("mass", [1.72, 1.2, -1.25], [.34, 2.4, 4.6], STONE, round=.1), under_slope(STONE, -.1),
                                   box("beds", [1.72, 1.0, -1.25], [.6, .02, 5], SOOT, mode="seam", blend=.035, repeat=lin(1, 6, 1, 0, .34, 0)),
                                   box("heads", [1.72, 1.0, -1.25], [.6, 3, .02], SOOT, mode="seam", blend=.03, rotate=[14, 0, 0], repeat=lin(1, 1, 8, 0, 0, .58))]),
            grp("Steps", [grp("step", [box("tread", [0, 0, 0], [.40, .20, .34], "#a5a69c", round=.18)], rotate=[-tilt, 0, 0], repeat=lin(1, 1, 12, 0, 0, math.hypot(.36, .36*K)))],
                at=[1.38, ground(-1.0)-.02, -1.0], rotate=[tilt, 0, 0])]

    # lean shed roof on posts over the lowest chamber: open boards so the hump reads through
    pz0, pz1, h0, h1 = 1.75, .30, 2.02, 2.34
    pitch = math.degrees(math.atan((h1-h0)/(pz0-pz1)))
    shed = grp("Shed", [box("post_front", [1.45, h0/2, pz0], [.13, h0, .13], DKW, mirror="x", round=.1),
                        box("post_back", [1.45, (h1+.3)/2, pz1], [.13, h1-.3, .13], DKW, mirror="x", round=.1),
                        box("plate_front", [0, h0, pz0], [3.2, .12, .12], DKW, round=.1), box("plate_back", [0, h1, pz1], [3.2, .12, .12], DKW, round=.1),
                        grp("Boards", [box("rafter", [0, -.05, 0], [.08, .08, 1.80], AGW, repeat=lin(3, 1, 1, 1.4)),
                                       box("board", [0, .025, 0], [3.3, .05, .25], PALE, repeat=lin(1, 1, 5, 0, 0, .36))],
                            at=[0, (h0+h1)/2+.11, (pz0+pz1)/2], rotate=[pitch, 0, 0])])

    # pots, a drying board of raw bowls, shards
    def pot(n, at, s, c, c2):
        prof = [[.13*s, 0], [.22*s, .10*s], [.25*s, .28*s], [.18*s, .42*s], [.11*s, .47*s], [.14*s, .53*s]]
        h = .53*s
        return grp(n, [lathe("body", [0, h/2, 0], [[r, y-h/2] for r, y in prof], c),
                       cyl("mouth", [0, h, 0], .10*s, .22*s, SOOT, mode="sub")], at=at)
    pots = [pot("pot_tall", [1.35, .10, 2.35], 1.25, "#7a5a3c", "#4e3b2a"), pot("pot_mid", [1.42, .10, 3.0], .95, "#5f6e62", "#404a42"),
            grp("Drying_board", [box("bearer", [.32, .05, 0], [.09, .10, .42], DKW, mirror="x"), box("plank", [0, .12, 0], [.90, .05, .40], AGW, round=.1),
                                 grp("bowls", [lathe("bowl", [0, .05, 0], [[.05, -.05], [.085, -.01], [.095, .05]], "#b59b80"), cyl("hollow", [0, .09, 0], .072, .08, "#8f7864", mode="sub")],
                                     at=[0, .145, 0], repeat=lin(4, 1, 2, .215, 0, .2))], at=[.72, .12, 3.42]),
            box("shard_a", [-.45, .15, 3.5], [.16, .03, .11], "#96603e", rotate=[8, 25, 14]), box("shard_b", [-.22, .14, 3.42], [.10, .03, .13], "#7a5a3c", rotate=[-10, 70, 6])]
    logs = grp("Firewood", [cyl("log", [0, .10, 0], .085, .62, AGW, axis="x", round=.08, repeat=lin(1, 1, 5, 0, 0, .175)),
                            cyl("log_mid", [0, .25, 0], .085, .62, PALE, axis="x", round=.08, repeat=lin(1, 1, 4, 0, 0, .175)),
                            cyl("log_top", [0, .40, 0], .085, .62, AGW, axis="x", round=.08, repeat=lin(1, 1, 3, 0, 0, .175)),
                            ], at=[-1.22, .11, 2.45])
    flame = lambda n, x, h, c, dz: box(n, [x, .12+h/2, fz+dz], [.16, h, .12], c, cone=.9, round=.3)
    embers = [box("ember_bed", [0, .14, fz+.50], [.68, .10, .46], EMBER, round=.5),
              flame("flame_a", -.16, .46, "#f5932a", .52), flame("flame_b", .06, .58, "#ffc23a", .48), flame("flame_c", .22, .34, "#f5932a", .58),
              box("billet", [.12, .17, fz+.80], [.09, .09, .46], DKW, rotate=[0, 16, 0], round=.3)]
    about = ("Noborigama climbing an earth bank from the fire box (+Z) to a square chimney. Mass: three hand-built clay domes, each its own width and crown, sagged by a soft cut, on one sloped bank; a low brick fire vault. "
             "Cut: side doors, spy holes, wide stoking mouth, flue. Paint: patches, soot above doors and mouth, turf. Seams: cracks, voussoirs, brick and wall joints. "
             "Added: one brick arch per door, lean board shed over the first chamber, retaining wall and steps, firewood, pots, drying board, shards.")
    return about, [L("Plaster", plaster, .95), L("Brick", brick+[fire, rim, chim], .9), L("Ground", bank, .97), L("Wood", [shed, logs], .85),
                   L("Ceramic", pots, .4), L("Accent", embers, .7)]


def cart_gissha():
    LAC, LAC2, BLIND, TIE, CANE = "#5a3040", "#7a2f2f", BAMBOO, VERM, "#8a6a50"
    R, WX, AY = 1.0, .93, 1.0           # wheel radius, wheel plane, axle height
    FY, TY = 1.16, 2.42                 # body floor and wall top
    HW, HL = .70, 1.05                  # body half width, half length

    # wheels (in a radial repeat about x, a copy's local z points outward)
    wheel = grp("Wheel", [
        grp("felloe", [cyl("o", [0, 0, 0], R, .13, DKW, axis="x", round=.06), cyl("i", [0, 0, 0], R-.13, .5, DKW, axis="x", mode="sub"),
                       box("felloe_joints", [0, 0, 0], [.3, .022, .18], "#241c1a", mode="seam", blend=.032, repeat=rad(12, R-.065, "x"))]),
        box("spokes", [0, 0, 0], [.072, .062, .76], "#d6ab72", round=.2, repeat=rad(20, .50, "x")),
        cyl("hub", [.05, 0, 0], .23, .36, DKW, axis="x", round=.12),
        cyl("hub_nose", [.26, 0, 0], .14, .12, LAC2, axis="x", round=.15)], at=[WX, AY, 0], mirror="x")
    wheel_metal = grp("Wheel_metal", [
        grp("tyre_plates", [box("plate", [.075, 0, 0], [.03, .26, .10], IRON, round=.2, repeat=rad(14, R-.055, "x"))]),
        ring_x("hub_band", .17, .06, .252, .2, BRONZE),
        cyl("hub_cap", [.34, 0, 0], .095, .09, GOLD, axis="x", round=.35),
        ball("tyre_nail", [.092, 0, 0], .045, GOLD, repeat=rad(28, R-.055, "x"))], at=[WX, AY, 0], mirror="x")

    # body
    body = grp("Body", [
        box("shell", [0, (FY+TY)/2, 0], [2*HW, TY-FY, 2*HL], LAC, round=.015),
        box("front_opening", [0, 1.80, HL], [1.12, 1.02, .24], LAC2, mode="sub", mirror="z"),
        box("side_panel", [HW, 1.52, 0], [.07, .44, 1.80], LAC2, mode="sub", mirror="x"),
        box("window", [HW, 2.08, 0], [.20, .36, .74], LAC2, mode="sub", mirror="x")])
    trim = [box("sill_beam", [HW-.02, FY, 0], [.14, .14, 2*HL+.36], DKW, mirror="x", round=.08),
            box("floor_beam", [0, FY, HL+.05], [2*HW, .11, .14], DKW, mirror="z", round=.08),
            box("corner_post", [HW, 1.8, HL], [.11, 1.34, .11], LAC2, mirror="xz", round=.12),
            box("head_rail", [HW+.01, 2.34, 0], [.07, .10, 2*HL+.1], DKW, mirror="x"),
            box("lintel", [0, 2.36, HL+.02], [2*HW+.06, .12, .10], DKW, mirror="z"),
            box("window_frame_h", [HW+.03, 2.28, 0], [.06, .055, .86], AGW, mirror="x"),
            box("window_frame_s", [HW+.03, 1.88, 0], [.08, .06, .86], AGW, mirror="x"),
            box("window_lattice", [HW-.05, 2.08, 0], [.04, .36, .045], AGW, mirror="x", repeat=lin(1, 1, 6, 0, 0, .12)),
            box("front_rail", [0, 1.40, HL+.075], [2*HW+.1, .07, .07], LAC2, mirror="z", round=.2),
            box("step_board", [0, FY+.02, HL+.16], [2*HW-.1, .06, .30], AGW, mirror="z"),
            box("axle", [0, AY, 0], [2*WX+.1, .13, .15], DKW, round=.15)]

    # arched roof: a low vault along z, its eaves flicked up (karahafu), on a filled tympanum
    CY, RR, RL = 1.55, 1.30, 2.80       # arc centre height, outer radius, length
    XE = .78
    def vault(n, ro, ri, ln, c, xe=XE, **k):
        return grp(n, [cyl("o", [0, CY, 0], ro, ln, c, axis="z"), cyl("i", [0, CY, 0], ri, ln+.4, c, axis="z", mode="sub"),
                       box("half", [0, CY+1.5, 0], [2*xe, 3, ln+.2], c, mode="intersect")], **k)
    yE = CY+math.sqrt((RR-.05)**2-XE**2)   # underside of the arc at the eave
    def flick(n, z, depth, c):    # the karahafu kink: the eave turns up again at its end
        return box(n, [XE+.09, yE-.005, z], [.28, .08, depth], c, rotate=[0, 0, 14], mirror="x", round=.1)
    roof = [vault("roof_shell", RR+.03, RR-.07, RL, LAC), flick("eave_flick", 0, RL, LAC),
            grp("Weave_hoops", [vault("band", RR+.055, RR, RL-.12, CANE), box("pick", [0, 2.8, 0], [3, 2, .055], CANE, mode="intersect", repeat=lin(1, 1, 9, 0, 0, .30))]),
            grp("Weave_runs", [vault("band", RR+.045, RR, RL-.12, CANE, xe=XE-.05), box("pick", [0, 2.8, 0], [.05, 2, 4], CANE, mode="intersect", repeat=lin(5, 1, 1, .29, 0, 0))])]
    boards = grp("Gable_boards", [vault("barge", RR+.13, RR-.15, .15, VERM, xe=XE+.04), flick("barge_tip", 0, .15, VERM)], at=[0, 0, RL/2], mirror="z")
    tymp = grp("Tympanum", [vault("fill", RR-.05, .2, 2*HL, LAC2), box("low", [0, 1.2, 0], [3, 2.36, 3], LAC2, mode="sub")])
    ridge = [box("ridge", [0, CY+RR+.08, 0], [.16, .09, RL+.06], DKW, round=.2)]

    # blinds hung in the two openings, rolled a little short so the floor shows
    blinds = grp("Blinds", [
        box("slats", [0, 1.89, HL-.07], [1.14, .062, .035], BLIND, repeat=lin(1, 13, 1, 0, .068, 0)),
        box("backing", [0, 1.89, HL-.10], [1.12, .86, .02], "#8f8a45"),
        box("cloth_band", [.34, 1.89, HL-.045], [.075, .88, .02], TIE, mirror="x"),
        cyl("roll", [0, 1.44, HL-.04], .05, 1.14, BLIND, axis="x", round=.2),
        lathe("tassel", [.34, 1.28, HL+.02], [[.055, -.10], [.04, .04], [.018, .10]], TIE, mirror="x")])
    SILK = "#6b4a8a"
    curtain = grp("Rear_curtain", [box("cloth", [0, 1.82, -HL+.02], [1.14, .98, .05], SILK),
                                   cyl("folds", [0, 1.8, -HL-.035], .045, 1.2, SILK, mode="sub", repeat=lin(8, 1, 1, .15, 0, 0)),
                                   box("hem", [0, 1.40, -HL-.01], [1.16, .10, .05], "#d9bf7a"),
                                   cyl("cord", [.30, 1.86, -HL-.05], .022, .92, TIE, mirror="x"),
                                   ball("cord_knot", [.30, 1.66, -HL-.06], .09, TIE, mirror="x"),
                                   lathe("cord_tassel", [.30, 1.30, -HL-.06], [[.06, -.11], [.045, .04], [.02, .11]], TIE, mirror="x")])
    side_blind = grp("Side_blind", [box("slats", [HW+.05, 2.20, 0], [.03, .045, .76], BLIND, repeat=lin(1, 4, 1, 0, .05, 0)),
                                    cyl("roll", [HW+.065, 2.08, 0], .042, .78, BLIND, axis="z", round=.2),
                                    ball("knot", [HW+.10, 2.06, .24], .075, TIE, mirror="z"),
                                    lathe("tassel", [HW+.10, 1.90, .24], [[.05, -.11], [.038, .04], [.016, .12]], TIE, mirror="z")], mirror="x")
    crest = grp("Crest", [ring_x("rim", 0, .045, .235, .185, GOLD), cyl("boss", [0, 0, 0], .075, .05, GOLD, axis="x", round=.2),
                          box("petals", [0, 0, 0], [.035, .085, .10], GOLD, round=.6, repeat=rad(6, .13, "x"))],
                at=[HW+.02, 2.02, 0], mirror="x", repeat=lin(1, 1, 2, 0, 0, 1.40))
    corners = [box("corner_top", [HW+.01, 2.33, HL], [.15, .17, .15], GOLD, mirror="xz", round=.1),
               box("corner_foot", [HW+.01, FY+.05, HL], [.15, .19, .15], GOLD, mirror="xz", round=.1)]
    # rear mounting step
    step = grp("Rear_step", [box("top", [0, 1.06, 0], [.86, .09, .40], LAC2, round=.12), box("leg", [.34, .52, .12], [.09, 1.04, .08], LAC, mirror="xz", rotate=[-4, 0, 4]),
                             box("low_tread", [0, .52, -.13], [.74, .07, .20], LAC2, round=.12)], at=[0, 0, -1.39])

    # shafts: one gentle arc each, from under the body out to the yoke
    SR, SZ = 6.0, .6
    def sh(z):  # height of a shaft's centre line at z
        return FY-.09+SR-math.sqrt(SR*SR-max(0, z-SZ)**2)
    shafts = [{"name": "shaft", "points": [[.52, sh(z), z, .068] for z in (-1.32, -.4, .6, 1.5, 2.2, 2.8, 3.55)],
               "curvature": 1, "spline_behavior": "smooth", "color": LAC, "blend": 0, "mirror": "x"}]
    zy = 3.36; yy = sh(zy)+.09
    yoke = [cyl("yoke", [0, yy, zy], .062, 1.62, LAC, axis="x", round=.15),
            cyl("yoke_cord", [.52, yy, zy], .085, .05, STRAW, axis="x", round=.3, mirror="x")]
    # stool under the shafts
    sz = 2.75; top = sh(sz)-.035
    stool = grp("Stool", [box("top", [0, top-.05, 0], [1.42, .10, .44], LAC, round=.12),
                          box("leg", [.56, (top-.1)/2, .13], [.09, top-.08, .09], LAC2, rotate=[-6, 0, 5], mirror="xz"),
                          box("foot", [.60, .04, 0], [.14, .08, .56], LAC, mirror="x", round=.2),
                          box("apron", [0, top-.14, .13], [1.12, .09, .045], LAC2, mirror="z"),
                          box("stretcher", [0, .24, 0], [1.20, .07, .07], LAC)], at=[0, 0, sz])
    fit = [grp("Yoke_caps", [cyl("cap", [.83, yy, zy], .072, .08, GOLD, axis="x", round=.25)], mirror="x"),
           box("shaft_shoe", [.52, sh(3.52), 3.52], [.13, .13, .11], GOLD, rotate=[-29, 0, 0], mirror="x", round=.15),
           ball("gegyo", [0, CY+RR-.18, RL/2+.05], [.20, .24, .08], GOLD, mirror="z"),
           box("barge_plate", [XE-.12, CY+math.sqrt((RR-.01)**2-.66**2), RL/2+.04], [.15, .10, .03], GOLD, rotate=[0, 0, -31], mirror="xz")]
    about = ("Gissha court carriage, front +Z. Mass: one lacquered box on an axle, a low arched roof with flicked karahafu eaves. Cut: front and back openings, side windows, lower panels, wheel felloe bores. "
             "Repeats: 20 spokes, blind slats, roof weave seams, nails. Mirror: wheels, shafts, roof tips, blinds. Curved shafts are arcs clipped from discs, resting on a stool; yoke across their ends.")
    return about, [L("Wood", [wheel, body, *trim, *roof, boards, tymp, *ridge, *shafts, *yoke, stool, step], .45), L("Accent", [blinds, curtain, side_blind], .8),
                   L("Metal", [wheel_metal, crest, *corners, *fit], .35, 1)]


def ring_x(n, x, w, ro, ri, c):
    return grp(n, [cyl("o", [x, 0, 0], ro, w, c, axis="x"), cyl("i", [x, 0, 0], ri, w+.2, c, axis="x", mode="sub")])


def boat_wasen():
    OAK, OAK2, DECK, COPPER, BLACK = "#a9794c", "#8a5f3c", "#caa06c", "#d08a52", "#2e2320"
    Y0 = .56                                     # underside of the hull, on the cradle
    BM, PHI, RP, X0 = .66, 23, 10.6, -.6         # half beam at mid height, flare, plan radius, widest station
    T = math.tan(math.radians(PHI)); c_ = math.cos(math.radians(PHI))
    SX, SR, H = -.6, 11.0, .58                   # sheer: lowest point, radius, height there
    sheer = lambda x: H+(x-SX)**2/(2*SR)
    half = lambda x, y: RP/c_*math.sqrt(1-((x-X0)/RP)**2)-(RP/c_-BM)+(y-.28)*T   # outer half beam

    def sides(c, g):
        """Two leaning cylinders: their common part is a smoothly curved plan with flared sides."""
        off = RP/c_-BM-g
        return [S("cylinder", n, [X0, .28, -s_*off], [2*RP, 16, 2*RP], c, rotate=[s_*PHI, 0, 0], mode="intersect") for n, s_ in (("side_port", 1), ("side_starboard", -1))]
    def rake(n, x, y, ang, c, d):       # plane through (x, y) leaning ang from vertical; d = +1 bow, -1 stern
        a = math.radians(ang)
        return box(n, [x+d*math.cos(a), y-math.sin(a), 0], [2, 9, 4], c, mode="sub", rotate=[0, 0, -d*ang])
    def solid(c, g=0, cut=0):
        return [box("block", [-.1, .9, 0], [7.6, 1.8, 2.6], c), *sides(c, g), rake("stem_rake", 2.45-cut, .12, 48, c, 1), rake("stern_rake", -2.90+cut, .12, 20, c, -1)]
    def sheer_cut(c, dy=0): return cyl("sheer", [SX, H+SR+dy, 0], SR, 4, c, axis="z", mode="sub")
    def cavity(c, g):   # the inside stops short of stem and stern, which stay solid
        return [box("block", [-.17, .9, 0], [5.45, 1.8, 2.6], c), *sides(c, g)]
    def strake(n, c, grow, depth, inset, dy=0):
        return grp(n, solid(c, grow)+[cyl("band", [SX, H+SR, 0], SR+depth, 4, c, axis="z", mode="intersect"), sheer_cut(c, dy),
                                      grp("inner", cavity(c, -inset), mode="sub")], at=[0, Y0, 0])

    hull = grp("Hull", [
        grp("shell", solid(OAK)+[sheer_cut(OAK),
                                 cyl("lap_low", [SX, H+SR, 0], SR+.46, 3, BLACK, axis="z", mode="seam", blend=.04),
                                 box("stain_bow", [3.55, .6, 0], [1.5, 2, 2], BLACK, mode="paint", rotate=[0, 0, -48])]),
        grp("hollow", cavity(DECK, -.11), at=[0, .12, 0], mode="sub"),
        box("floor_planks", [-.2, .12, 0], [4.6, .08, .014], BLACK, mode="seam", blend=.016, repeat=lin(1, 1, 5, 0, 0, .19))], at=[0, Y0, 0])
    strakes = [strake("Upper_strake", OAK2, .045, .27, .09), strake("Gunwale", BLACK, .10, .085, .14, .0)]

    beams = [box(f"thwart{i}", [x, Y0+sheer(x)-.16, 0], [.20, .11, 2*half(x, sheer(x)-.16)+.24], c, round=.1)
             for i, (x, c) in enumerate(((-2.2, BLACK), (-.25, OAK2), (1.55, BLACK)))]
    decks = [box("stern_deck", [-2.55, Y0+sheer(-2.55)-.19, 0], [.62, .08, 2*half(-2.55, sheer(-2.55)-.19)-.08], DECK),
             box("bow_deck", [2.45, Y0+sheer(2.45)-.17, 0], [.80, .08, 2*half(2.6, sheer(2.6)-.17)-.06], DECK)]

    # copper nail caps along the lap of the upper strake
    nails = grp("Nail_caps", [ball(f"cap{i}", [x, Y0+sheer(x)-.18, half(x, sheer(x)-.18)+.045], .10, COPPER)
                              for i, x in enumerate((-2.3, -1.3, -.3, .7, 1.7, 2.6))], mirror="z")

    # raked stem and the tall stern post, both black, with copper bands
    a = math.radians(48); ytop = sheer(3.4)+.16; L_ = (ytop-.10)/math.cos(a)
    stem = grp("Stem_post", [box("post", [0, 0, 0], [.17, L_, .13], BLACK, round=.1)], at=[2.45+(ytop-.12-.10)/2*math.tan(a)+.02, Y0+(ytop+.10)/2, 0], rotate=[0, 0, -48])
    stem_band = grp("Stem_band", [box("band", [0, L_/2-.12, 0], [.20, .08, .16], COPPER), box("head", [0, L_/2, 0], [.21, .07, .17], COPPER, round=.3)], at=stem["at"], rotate=[0, 0, -48])
    stern = grp("Stern_post", [box("post", [0, .74, 0], [.17, 1.30, .17], BLACK, round=.1), box("head", [0, 1.43, 0], [.23, .10, .23], BLACK, round=.3)], at=[-2.96, Y0, 0], rotate=[0, 0, 7])

    # sculling oar resting on its pivot at the stern quarter, blade trailing outboard
    pivot = (-2.72, Y0+sheer(-2.72)+.14, .46)
    grip = (-1.45, Y0+1.30, .06); tip = (-3.08, Y0+sheer(-2.72)-.10, .76)
    def rod(n, p, q, r, c): return {"name": n, "brush": "cylinder", "from": list(p), "to": list(q), "radius": r, "color": c, "blend": 0, "round": .1}
    d = [q-p for p, q in zip(pivot, tip)]; ln = math.sqrt(sum(v*v for v in d))
    yaw = math.degrees(math.atan2(d[2], -d[0])); dip = math.degrees(math.asin(-d[1]/ln))
    oar = grp("Sculling_oar", [
        rod("loom", grip, pivot, .048, DECK), rod("shaft", pivot, tip, .055, DECK),
        box("blade", [tip[0]-.28*(-d[0]/ln), tip[1]-.28*(-d[1]/ln), tip[2]+.28*d[2]/ln], [.90, .05, .19], PALE, round=.3, rotate=[0, yaw, dip]),
        rod("handle", (grip[0], grip[1]-.14, grip[2]), (grip[0], grip[1]+.13, grip[2]), .032, BLACK),
        rod("lashing", grip, (grip[0]+.08, Y0+.16, grip[2]+.12), .022, STRAW),
        ball("lashing_wrap", [grip[0], grip[1], grip[2]], .13, STRAW),
        box("pivot_block", [pivot[0], pivot[1]-.12, pivot[2]], [.22, .14, .20], BLACK, round=.2)])

    FL = Y0+.16
    # fish net, folded, with its floats
    net = grp("Net", [box("fold_low", [0, .06, 0], [.66, .12, .56], "#5d6655", round=.5), box("fold_top", [.04, .15, -.02], [.54, .10, .46], "#6e7862", round=.5, rotate=[0, 14, 0]),
                      box("mesh", [0, .15, 0], [.014, .5, .9], BLACK, mode="seam", blend=.022, rotate=[0, 40, 0], repeat=lin(6, 1, 1, .11)),
                      cyl("float", [0, .17, .24], .05, .09, PALE, axis="x", round=.5, repeat=lin(4, 1, 1, .15))], at=[.62, FL, -.02])
    basket = grp("Fish_basket", [lathe("body", [0, .19, 0], [[.15, -.19], [.22, -.05], [.23, .06], [.18, .19]], STRAW),
                                 cyl("mouth", [0, .38, 0], .145, .24, THATCH, mode="sub"),
                                 box("weave", [0, .19, 0], [.6, .012, .6], THATCH, mode="seam", blend=.02, repeat=lin(1, 5, 1, 0, .07, 0)),
                                 ring("rim", .355, .40, .20, .15, THATCH)], at=[1.18, FL, .16])
    coil = grp("Rope_coil", [ring("turns", 0, .06, .22, .15, STRAW, repeat=lin(1, 3, 1, 0, .055, 0), round=.5)], at=[2.02, FL, 0])
    bailer = grp("Bailer", [box("scoop", [0, .07, 0], [.26, .14, .24], PALE, round=.15), box("hollow", [.05, .11, 0], [.28, .13, .19], OAK2, mode="sub"),
                            cyl("grip", [-.21, .12, 0], .025, .18, BLACK, axis="x")], at=[.14, FL, .20], rotate=[0, -25, 0])
    px0, px1, pz = -.8, 2.4, -.36; y0_, y1_ = 1.00, 1.39     # lies on the two forward thwarts
    pole = grp("Bamboo_pole", [rod("pole", (px0, y0_, pz), (px1, y1_, pz*.3), .035, BAMBOO)]
               + [ball(f"node{i}", [px0+(px1-px0)*t, y0_+(y1_-y0_)*t, pz*(1-.7*t)], .095, BAMBOO) for i, t in enumerate((.3, .72))])

    # woven mat canopy on bamboo hoops over the stern half
    CY_, CR = Y0+.55, .84
    base = Y0+sheer(-1.3)-.02
    def arch_(n, ro, ri, ln, c, extra=()):
        return grp(n, [cyl("o", [0, CY_, 0], ro, ln, c, axis="x"), cyl("i", [0, CY_, 0], ri, ln+.4, c, axis="x", mode="sub"),
                       box("above", [0, base+1, 0], [ln+.4, 2, 3], c, mode="intersect"), *extra], at=[-1.30, 0, 0])
    canopy = [arch_("Mat", CR+.035, CR-.015, 1.30, "#b59a5a",
                    [box("weave", [0, CY_+.6, 0], [.016, 1.4, 2], THATCH, mode="seam", blend=.022, repeat=lin(8, 1, 1, .15))]),
              arch_("Hoops", CR+.075, CR-.06, 1.42, BAMBOO, [box("pick", [0, base+1, 0], [.07, 3, 3], BAMBOO, mode="intersect", repeat=lin(3, 1, 1, .66))])]

    # heavy cradle: two log skids, two block saddles with wedges
    zz = half(0, 0)
    cradle = [cyl("skid", [-.15, .11, zz+.12], .11, 4.4, OAK2, axis="x", round=.2, mirror="z"),
              grp("Saddle", [box("sleeper", [0, .22, 0], [.34, .16, 2*zz+.56], OAK2, round=.1),
                             box("bolster", [0, Y0-.055, 0], [.30, .15, 2*zz+.36], AGW, round=.08),
                             box("wedge", [0, Y0+.07, zz+.05], [.24, .24, .22], DKW, rotate=[PHI+20, 0, 0], mirror="z", round=.08)],
                  at=[-.15, 0, 0], repeat=lin(2, 1, 1, 3.2))]
    about = ("Wasen river boat, bow +X, on a log cradle. Mass: one block. Cut: two leaning cylinders give the curved plan and flared sides; raked stem and stern, curved sheer, thick-walled hollow. "
             "Build: a proud upper strake and gunwale step out over the lower planking, lap and butt seams, copper nail caps, black-stained ends. "
             "Added: stem and stern posts, sculling oar lashed on its pivot, thwarts, decks, net with floats, fish basket, rope coil, bailer, bamboo pole, mat canopy on hoops.")
    return about, [L("Wood", [hull, *strakes, *beams, *decks, stem, stern, oar, pole, bailer, *cradle], .75), L("Straw", canopy+[basket, coil], .9),
                   L("Cloth", [net], .95), L("Metal", [nails, stem_band], .4, .9)]


DIRS = {"kiln_noborigama": "japanese/architecture/village/kiln_noborigama", "cart_gissha": "japanese/props/vehicles/cart_gissha",
        "boat_wasen": "japanese/props/vehicles/boat_wasen"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
