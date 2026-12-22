"""Japanese set, batch N (climbing kiln, court ox carriage, river boat).  python tools/designs/jp_N.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, VERM, PLASTER = "#5b3b28", "#8a6242", "#b58a5c", "#b8432f", "#e6dfcd"
ST, DKST, STRAW, BAMBOO, GOLD, BRONZE, IRON, EARTH = "#9a9c94", "#5f635f", "#d9bf7a", "#a8a35a", "#c39a3c", "#6f7f5f", "#3b3f45", "#6b5338"


def kiln_noborigama():
    CLAY, CLAY2, BRICK, BRICK2, SOOT, EMBER = "#c09a72", "#a9835f", "#a85a40", "#8c4935", "#2b2624", "#e0621f"
    DZ, DY, N = 1.45, .55, 3            # spacing of the chambers up the slope
    Z0, Y0 = .95, .30                   # floor of the lowest chamber
    ang = math.degrees(math.atan2(DY, DZ)); step = math.hypot(DY, DZ)

    def chambers(n, kids):
        """One chamber, built upright, repeated up the slope (a tilted repeat of a counter-tilted group)."""
        return grp(n, [grp("row", [grp("one", kids, rotate=[-ang, 0, 0])], repeat=lin(1, 1, N, 0, 0, step))],
                   at=[0, Y0+DY, Z0-DZ], rotate=[ang, 0, 0])

    R, W = .80, 2.2
    above = lambda c: box("above_floor", [0, 1.0, 0], [6, 2.0, 4], c, mode="intersect")
    def arch(n, x, w, h, depth, c, **k):
        return grp(n, [box("jambs", [x, h/2, 0], [depth, h, w], c), cyl("head", [x, h, 0], w/2, depth, c, axis="x")], **k)
    hump = [cyl("vault", [0, .10, 0], R, W, CLAY, axis="x", round=.12), above(CLAY),
            arch("port_recess", W/2, .60, .50, .32, CLAY2, mode="sub"),
            box("patch_line", [0, .5, 0], [.012, 2, 2], CLAY2, mode="seam", blend=.02, repeat=lin(2, 1, 1, .42))]
    # brick: end arches, two straps over the hump, port surround and its bricked-up door, spy hole collar
    def strap(n, x, w, ro, c):
        return grp(n, [cyl("o", [x, .10, 0], ro, w, c, axis="x", round=.04), cyl("i", [x, .10, 0], R-.05, w+.2, c, axis="x", mode="sub"), above(c),
                       box("joints", [x, .10, 0], [w+.1, .02, .3], SOOT, mode="seam", blend=.016, repeat=rad(12, R, "x"))], mirror="x")
    port = grp("Port", [
        grp("surround", [arch("o", W/2+.02, .76, .50, .16, BRICK), arch("i", W/2+.02, .50, .50, .5, BRICK2, mode="sub"),
                         box("joints", [W/2+.02, .5, 0], [.4, .018, .2], SOOT, mode="seam", blend=.014, repeat=rad(10, .32, "x"))]),
        grp("door_fill", [arch("fill", W/2-.10, .50, .50, .12, BRICK2),
                          box("courses", [W/2-.1, .4, 0], [.3, .012, .8], SOOT, mode="seam", blend=.016, repeat=lin(1, 6, 1, 0, .13, 0)),
                          cyl("spy_hole", [W/2-.1, .52, 0], .065, .5, SOOT, axis="x", mode="sub")]),
        grp("spy_collar", [cyl("o", [W/2-.03, .52, 0], .11, .09, BRICK, axis="x", round=.1), cyl("i", [W/2-.03, .52, 0], .065, .4, SOOT, axis="x", mode="sub")]),
        box("sill", [W/2+.06, .03, 0], [.3, .09, .84], BRICK2, round=.1)], mirror="x")
    brick = [chambers("Chamber_brick", [strap("end_arch", W/2-.06, .20, R+.06, BRICK), strap("strap", .34, .16, R+.05, BRICK2), port])]

    # fire box at the foot: a low brick vault with the stoking mouth
    fz = 2.3
    fire = grp("Fire_box", [cyl("vault", [0, .02, 0], .70, 1.4, BRICK, axis="z", round=.08),
                            box("above", [0, 1.0, 0], [3, 2, 3], BRICK, mode="intersect"),
                            box("courses", [0, .4, 0], [2, .012, 2], SOOT, mode="seam", blend=.018, repeat=lin(1, 5, 1, 0, .16, 0)),
                            box("ribs", [0, .4, 0], [2, 2, .012], SOOT, mode="seam", blend=.018, repeat=lin(1, 1, 3, 0, 0, .4)),
                            grp("mouth", [box("jambs", [0, .15, .65], [.52, .42, .8], SOOT), cyl("head", [0, .36, .65], .26, .8, SOOT, axis="z")], mode="sub")], at=[0, 0, fz])
    rim = grp("Mouth_arch", [grp("o", [box("jambs", [0, .18, 0], [.80, .36, .16], BRICK2), cyl("head", [0, .36, 0], .40, .16, BRICK2, axis="z")]),
                             grp("i", [box("jambs", [0, .15, 0], [.52, .42, .5], SOOT), cyl("head", [0, .36, 0], .26, .5, SOOT, axis="z")], mode="sub"),
                             box("voussoirs", [0, .36, 0], [.018, .2, .4], SOOT, mode="seam", blend=.016, repeat=rad(10, .34, "z")),
                             box("key", [0, .73, .01], [.16, .18, .19], BRICK, cone=-.0, round=.08),
                             box("hearth_sill", [0, .03, .1], [1.0, .07, .36], BRICK2, round=.1)], at=[0, 0, fz+.70])

    # square chimney behind the top chamber
    cz = Z0-2*DZ-1.05
    chim = grp("Chimney", [box("shaft", [0, 2.3, cz], [.78, 2.3, .78], BRICK, cone=.10, round=.02),
                           box("courses", [0, 2.4, cz], [1.2, .012, 1.2], SOOT, mode="seam", blend=.018, repeat=lin(1, 10, 1, 0, .2, 0)),
                           box("collar", [0, 3.45, cz], [.86, .14, .86], BRICK2, round=.04),
                           box("cap", [0, 3.59, cz], [.72, .16, .72], BRICK, round=.02),
                           box("flue", [0, 3.6, cz], [.42, .8, .42], SOOT, mode="sub")])
    flue_foot = box("flue_foot", [0, 1.6, cz+.35], [1.2, .9, .9], BRICK2, round=.06)

    # the bank: one terrace per chamber
    bank = []
    for i, (z1, z0, h) in enumerate([(3.35, 1.65, .08), (1.68, .22, Y0), (.24, -1.23, Y0+DY), (-1.21, -3.55, Y0+2*DY)]):
        bank.append(box(f"terrace{i}", [0, h/2, (z0+z1)/2], [3.2-.1*i, h, z1-z0], EARTH if i % 2 else "#7a6142", round=.04 if h > .1 else .2))
    bank += [box("batter", [1.95, .9, 0], [.6, 3, 9], EARTH, mode="sub", rotate=[0, 0, 14], mirror="x"),
             box("edge_stone", [1.47, .1, 1.0], [.34, .24, .50], "#8a7452", round=.3, repeat=lin(1, 1, 3, 0, 0, .62), mirror="x")]

    # pots by the mouth
    def pot(n, at, s, c, c2):
        prof = [[.13*s, 0], [.22*s, .10*s], [.25*s, .28*s], [.18*s, .42*s], [.11*s, .47*s], [.14*s, .53*s]]
        h = .53*s
        return grp(n, [lathe("body", [0, h/2, 0], [[r, y-h/2] for r, y in prof], c),
                       cyl("mouth", [0, h, 0], .10*s, .22*s, SOOT, mode="sub"),
                       ring("band", .30*s, .335*s, .262*s, .2*s, c2)], at=at)
    pots = [pot("pot_tall", [.92, .06, 2.85], 1.25, "#7a5a3c", "#4e3b2a"), pot("pot_mid", [1.3, .06, 2.45], .95, "#5f6e62", "#404a42"),
            pot("pot_small", [.62, .06, 3.17], .65, "#96603e", "#6a422c"), pot("pot_left", [-1.15, .06, 2.9], .9, "#8b6a48", "#5a432e")]
    # split firewood stacked left of the fire box, embers in the mouth
    logs = grp("Firewood", [cyl("log", [0, .12, 0], .075, .72, AGW, axis="x", round=.08, repeat=lin(1, 1, 4, 0, 0, .155)),
                            cyl("log_mid", [0, .25, 0], .075, .72, PALE, axis="x", round=.08, repeat=lin(1, 1, 3, 0, 0, .155)),
                            cyl("log_top", [0, .38, 0], .075, .72, AGW, axis="x", round=.08, repeat=lin(1, 1, 2, 0, 0, .155)),
                            box("stake", [0, .28, .34], [.06, .48, .06], DKW, mirror="z")], at=[-1.0, .02, 2.2])
    embers = [box("ember_bed", [0, .06, fz+.45], [.46, .07, .4], EMBER, round=.4),
              box("billet", [.05, .14, fz+.66], [.09, .09, .5], DKW, rotate=[0, 14, 0], round=.2),
              box("billet2", [-.12, .11, fz+.64], [.08, .08, .46], AGW, rotate=[0, -18, 0], round=.2)]
    about = ("Noborigama climbing an earth bank from the fire box (+Z) to a square chimney. Mass: four earth terraces, one barrel-vault chamber with its axis across the slope, "
             "one low fire vault, one tapered chimney. Cut: side ports, spy holes, stoking mouth, flue, pot mouths. Repeats: one chamber (brick arches, straps, port) repeated up a tilted line; "
             "brick joints as seams. Mirror: chamber ends and straps. Added: pots, split firewood, embers.")
    return about, [L("Plaster", [chambers("Chambers", hump)], .92), L("Brick", brick+[fire, rim, chim, flue_foot], .9), L("Ground", bank, .97),
                   L("Ceramic", pots, .35), L("Accent", [logs]+embers, .8)]


def cart_gissha():
    LAC, LAC2, BLIND, TIE = "#503238", "#8a3b2c", BAMBOO, VERM
    R, WX, AY = 1.0, .93, 1.0           # wheel radius, wheel plane, axle height
    FY, TY = 1.16, 2.42                 # body floor and wall top
    HW, HL = .70, 1.05                  # body half width, half length

    # wheels (in a radial repeat about x, a copy's local z points outward)
    wheel = grp("Wheel", [
        grp("felloe", [cyl("o", [0, 0, 0], R, .13, DKW, axis="x", round=.06), cyl("i", [0, 0, 0], R-.13, .5, DKW, axis="x", mode="sub"),
                       box("felloe_joints", [0, 0, 0], [.3, .012, .18], IRON, mode="seam", blend=.018, repeat=rad(12, R-.065, "x"))]),
        box("spokes", [0, 0, 0], [.07, .055, .76], PALE, round=.2, repeat=rad(20, .50, "x")),
        cyl("hub", [.02, 0, 0], .19, .28, DKW, axis="x", round=.12),
        cyl("hub_nose", [.19, 0, 0], .11, .12, LAC2, axis="x", round=.15)], at=[WX, AY, 0], mirror="x")
    wheel_metal = grp("Wheel_metal", [
        grp("tyre_plates", [box("plate", [.075, 0, 0], [.03, .26, .10], IRON, round=.2, repeat=rad(14, R-.055, "x"))]),
        ring_x("hub_band", .14, .045, .212, .17, BRONZE),
        cyl("linchpin_cap", [.27, 0, 0], .065, .07, GOLD, axis="x", round=.35),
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
            box("weave", [0, 2.8, 0], [2.4, 1.2, .012], DKW, mode="seam", blend=.016, repeat=lin(1, 1, 13, 0, 0, .2))]
    boards = grp("Gable_boards", [vault("barge", RR+.08, RR-.11, .09, VERM, xe=XE+.02), flick("barge_tip", 0, .09, VERM)], at=[0, 0, RL/2], mirror="z")
    tymp = grp("Tympanum", [vault("fill", RR-.05, .2, 2*HL, LAC2), box("low", [0, 1.2, 0], [3, 2.36, 3], LAC2, mode="sub")])
    ridge = [box("ridge", [0, CY+RR+.05, 0], [.14, .08, RL+.06], DKW, round=.2)]

    # blinds hung in the two openings, rolled a little short so the floor shows
    blinds = grp("Blinds", [
        box("slats", [0, 1.89, HL-.07], [1.14, .062, .035], BLIND, repeat=lin(1, 13, 1, 0, .068, 0)),
        box("backing", [0, 1.89, HL-.10], [1.12, .86, .02], "#8f8a45"),
        box("cloth_band", [.34, 1.89, HL-.045], [.075, .88, .02], TIE, mirror="x"),
        cyl("roll", [0, 1.44, HL-.04], .05, 1.14, BLIND, axis="x", round=.2),
        lathe("tassel", [.34, 1.28, HL+.02], [[.055, -.10], [.04, .04], [.018, .10]], TIE, mirror="x")], mirror="z")
    crest = grp("Crest", [ring_x("rim", 0, .03, .17, .135, GOLD), cyl("boss", [0, 0, 0], .05, .035, GOLD, axis="x", round=.2),
                          box("petals", [0, 0, 0], [.025, .06, .06], GOLD, round=.6, repeat=rad(6, .092, "x"))],
                at=[HW-.02, 1.52, 0], mirror="x", repeat=lin(1, 1, 2, 0, 0, .92))

    # shafts: one gentle arc each, from under the body out to the yoke
    SR, SZ = 6.0, .6
    def sh(z):  # height of a shaft's centre line at z
        return FY-.09+SR-math.sqrt(SR*SR-max(0, z-SZ)**2)
    def seg(n, z0, z1):   # straight lengths along the arc (a clipped disc this large blows up the asset's bounds)
        y0, y1 = sh(z0), sh(z1)
        return box(n, [.52, (y0+y1)/2, (z0+z1)/2], [.11, .12, math.hypot(y1-y0, z1-z0)+.04], LAC, rotate=[-math.degrees(math.atan2(y1-y0, z1-z0)), 0, 0], mirror="x", round=.08)
    zs = [SZ, 1.35, 1.95, 2.5, 3.0, 3.55]
    shafts = [seg(f"shaft{i}", zs[i], zs[i+1]) for i in range(5)]+[box("shaft_rear", [.52, FY-.09, -.35], [.11, .12, 1.95], LAC, mirror="x", round=.05)]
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
    return about, [L("Wood", [wheel, body, *trim, *roof, boards, tymp, *ridge, *shafts, *yoke, stool], .45), L("Accent", [blinds], .8),
                   L("Metal", [wheel_metal, crest, *fit], .35, 1)]


def ring_x(n, x, w, ro, ri, c):
    return grp(n, [cyl("o", [x, 0, 0], ro, w, c, axis="x"), cyl("i", [x, 0, 0], ri, w+.2, c, axis="x", mode="sub")])


def boat_wasen():
    OAK, OAK2, DECK, COPPER = "#a9794c", "#8a5f3c", "#caa06c", "#c9794a"
    Y0 = .52                            # underside of the hull, on the trestles
    BM, PHI = .66, 23                   # half beam at mid height, flare of the sides
    T = math.tan(math.radians(PHI)); c_, s_ = math.cos(math.radians(PHI)), math.sin(math.radians(PHI))
    SX, SR, H = -.3, 15.0, .56          # sheer: lowest at SX, radius, gunwale height there
    # side facets: (x of pivot, half beam there, yaw)
    B1 = (.5, BM, 10); B2 = (1.7, BM-1.2*math.tan(math.radians(10)), 23)
    sheer = lambda x: H+(x-SX)**2/(2*SR)

    def sides(off, c):
        """The planes that shape the plan and flare, shifted inward by -off."""
        cuts = [grp(n, [box("plane", [0, -s_, c_], [9 if n == "mid" else 7, 5, 2], c, rotate=[PHI, 0, 0])], at=[px, .28, z+off], rotate=[0, yaw, 0])
                for n, (px, z, yaw) in (("mid", (0, BM, 0)), ("bow_a", B1), ("bow_b", B2))]
        return grp("Sides", cuts, mode="sub", mirror="z")
    def sheer_cut(c, dy=0): return cyl("sheer", [SX, H+SR+dy, 0], SR, 4, c, axis="z", mode="sub")
    def rake(n, x, y, ang, c, d):       # plane through (x, y) leaning ang from vertical; d = +1 bow, -1 stern
        a = math.radians(ang)
        return box(n, [x+d*math.cos(a), y-math.sin(a), 0], [2, 7, 4], c, mode="sub", rotate=[0, 0, -d*ang])
    def solid(c, grow=0, top=1.3):
        return [box("block", [0, top/2, 0], [6.6, top, 2.4], c), sides(grow, c), rake("stem_rake", 2.55, .12, 48, c, 1), rake("stern_rake", -2.92, .12, 24, c, -1)]

    hull = grp("Hull", [
        grp("shell", solid(OAK)+[sheer_cut(OAK),
                                 cyl("lap_low", [SX, H+SR, 0], SR+.40, 3, OAK2, axis="z", mode="seam", blend=.022),
                                 cyl("lap_high", [SX, H+SR, 0], SR+.22, 3, OAK2, axis="z", mode="seam", blend=.022),
                                 box("butts", [.2, .3, 0], [.012, .9, 2], OAK2, mode="seam", blend=.014, repeat=lin(3, 1, 1, 1.7, 0, 0))]),
        grp("hollow", [box("block", [0, .80, 0], [6.6, 1.44, 2.4], DECK), sides(-.075, DECK), rake("stem_rake", 2.45, .12, 48, DECK, 1), rake("stern_rake", -2.82, .12, 24, DECK, -1)], mode="sub"),
        box("floor_planks", [-.2, .08, 0], [4.6, .08, .012], OAK2, mode="seam", blend=.014, repeat=lin(1, 1, 5, 0, 0, .19))], at=[0, Y0, 0])

    gunwale = grp("Gunwale", solid(DKW, .05)+[cyl("band", [SX, H+SR, 0], SR+.05, 4, DKW, axis="z", mode="intersect"), sheer_cut(DKW, .045),
        grp("inner", [box("block", [0, .8, 0], [6.6, 2, 2.4], DKW), sides(-.09, DKW), rake("stem_rake", 2.45, .12, 48, DKW, 1), rake("stern_rake", -2.82, .12, 24, DKW, -1)], mode="sub")], at=[0, Y0, 0])
    def half(x, y):                     # outer half beam of the hull at (x, height y)
        if x < B1[0]: z = BM
        elif x < B2[0]: z = BM-(x-B1[0])*math.tan(math.radians(10))
        else: z = B2[1]-(x-B2[0])*math.tan(math.radians(23))
        return z+(y-.28)*T
    # thwarts: beams let through the planking, their ends standing proud
    beams = [box(f"thwart{i}", [x, Y0+sheer(x)-.11, 0], [.17, .09, 2*half(x, sheer(x)-.11)+.14], OAK2 if i != 1 else DKW, round=.08)
             for i, x in enumerate((-1.95, -.35, 1.35))]
    decks = [box("stern_deck", [-2.55, Y0+sheer(-2.55)-.13, 0], [.62, .07, 2*half(-2.55, sheer(-2.55)-.13)-.06], DECK),
             box("stern_cross", [-3.04, Y0+sheer(-3.0)-.05, 0], [.14, .13, 2*half(-3.0, H)+.16], DKW, round=.1),
             box("bow_deck", [2.28, Y0+sheer(2.28)-.12, 0], [.55, .06, 2*half(2.3, sheer(2.3)-.12)-.04], DECK)]
    stem = grp("Stem_post", [box("post", [0, 0, 0], [.13, 1.06, .12], DKW, round=.06), box("head", [0, .55, 0], [.16, .09, .15], DKW, round=.15)],
               at=[2.55+.40*math.tan(math.radians(48))-.01, Y0+.52, 0], rotate=[0, 0, -48])
    # sculling oar lying inside: two-piece loom, broad blade, handle peg
    oar = grp("Sculling_oar", [
        cyl("loom", [.55, 0, 0], .045, 2.3, DECK, axis="x", round=.1),
        box("blade", [-1.20, 0, 0], [1.35, .05, .17], PALE, round=.3),
        box("blade_rib", [-1.05, .028, 0], [1.1, .025, .04], AGW),
        box("scarf", [-.56, 0, 0], [.30, .11, .11], DKW, round=.2),
        cyl("lashing", [-.56, 0, 0], .075, .05, STRAW, axis="x", repeat=lin(3, 1, 1, .075, 0, 0)),
        cyl("handle", [1.58, .07, 0], .03, .20, DKW, round=.3),
        cyl("end_knob", [1.70, 0, 0], .055, .09, DKW, axis="x", round=.3)], at=[-.1, Y0+.50, .08], rotate=[0, -8, 1.5])

    # trestles: one, repeated
    zz = half(.0, 0)-.07
    trestles = [grp("Trestle", [box("bolster", [0, Y0-.07, 0], [.24, .14, 2*zz+.5], AGW, round=.06),
                    box("chock", [0, Y0+.03, zz+.11], [.20, .12, .16], DKW, rotate=[PHI, 0, 0], mirror="z"),
                    box("leg", [.13, (Y0-.12)/2, zz+.04], [.11, Y0-.08, .11], OAK2, rotate=[-9, 0, 9], mirror="xz"),
                    box("stretcher", [0, .17, 0], [.07, .08, 2*zz+.16], DKW)], at=[-.15, 0, 0], repeat=lin(2, 1, 1, 3.2))]

    # copper nail caps along the upper strake, one row per facet
    def nails(n, px, z, yaw, x0, x1, m):
        x = (x0+x1)/2; dy = .45+(sheer(x)-H)*.8-.28; c = math.cos(math.radians(yaw))
        return grp(n, [ball("nail", [(x-px)/c, dy, dy*T], .065, COPPER, repeat=lin(m, 1, 1, (x1-x0)/(m-1)/c))], at=[px, Y0+.28, z], rotate=[0, yaw, 0], mirror="z")
    caps = [nails("Nails_stern", 0, BM, 0, -2.5, -1.45, 4), nails("Nails_mid", 0, BM, 0, -1.05, .35, 5),
            nails("Nails_bow_a", *B1, .75, 1.45, 3), nails("Nails_bow_b", *B2, 1.95, 2.3, 2)]
    bands = [grp("Stem_band", [box("band", [0, .40, 0], [.15, .07, .14], COPPER), box("band2", [0, .60, 0], [.18, .05, .17], COPPER)], at=stem["at"], rotate=[0, 0, -48]),
             box("oar_pin", [-2.55, Y0+sheer(-2.55)+.03, .30], [.07, .16, .07], IRON, round=.2)]
    about = ("Wasen river boat, bow +X, on two trestles. Mass: one block. Cut: faceted plan and flared sides (planes mirrored in z), raked stem and stern, curved sheer, hollow. "
             "Joints: plank laps as two curved seams, butts and floor boards as seams. Added: gunwale, stem post, through thwarts, end decks, sculling oar, copper nail caps.")
    return about, [L("Wood", [hull, gunwale, *beams, *decks, stem, oar, *trestles], .75), L("Metal", caps+bands, .4, .9)]


DIRS = {"kiln_noborigama": "japanese/architecture/village/kiln_noborigama", "cart_gissha": "japanese/props/vehicles/cart_gissha",
        "boat_wasen": "japanese/props/vehicles/boat_wasen"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
