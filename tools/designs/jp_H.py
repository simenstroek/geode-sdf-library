"""Japanese set, batch H (farm and early dwellings).  python tools/designs/jp_H.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from sdfkit import _arc

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST = "#9a9c94", "#7d8079", "#5f635f"
IRON = "#3b3f45"
TH, TH2, STRAW, EARTH, MOSS = "#b09a5e", "#8d7a48", "#d9bf7a", "#6b5338", "#6f8a45"
VERM, BAM, DARK = "#b8432f", "#a8a35a", "#2e241c"


def under(D, H, t, z):
    """y of the underside of slope(W, D, H, t=t) at z, relative to its eave level."""
    zc, yc, R = _arc(D, H, .06*math.hypot(D, H))
    return yc - math.sqrt((R+t)**2 - (z-zc)**2)


def surf(D, H, lift):
    """Top surface of a thatch course `lift` above the slope's circle: (height at z, slope in degrees at z)."""
    zc, yc, R = _arc(D, H, .06*math.hypot(D, H)); q = R-lift
    return (lambda z: yc - math.sqrt(q*q-(z-zc)**2)), (lambda z: math.degrees(math.asin((zc-z)/q))), (zc, yc, R)


STEP = .13
COURSE = ["#bda66c", "#a89156", "#917c49", "#7b6a3d"]
CUT = "#62532f"


def ridge_y(D, H, n=3): return surf(D, H, (n-1)*STEP)[0](0)


def thatch(W, D, H, eave, t=.2, n=3, ragged=True, ridge=.21):
    """Thatch gable, ridge along x: n thick courses stepping down and darker, ragged undercut lower edges with short straw
    grooves, a fat layered eave and a bound ridge roll."""
    courses = []
    for k in range(n):
        y, ang, (zc, yc, R) = surf(D, H, (n-1-k)*STEP)
        e, c, w = D*(k+1)/n, COURSE[k+4-max(n, 3)], W-.07*(n-1-k)
        a = math.radians(min(ang(e)+16, 75)); L_ = 2*D
        kids = [cyl("o", [0, yc, zc], R+t, w, c, axis="x", round=.02), cyl("i", [0, yc, zc], R-(n-1-k)*STEP, W+1, c, axis="x", mode="sub"),
                box("edge", [0, y(e)+math.sin(a)*L_/2, e-math.cos(a)*L_/2], [W+1, 2*H+1.6, L_], CUT, rotate=[math.degrees(a), 0, 0], mode="intersect")]
        if ragged and k < n-1:
            z1, z2 = e-.16, e-.34
            kids.append(grp("ragged", [cyl("notch_wide", [-.14, y(e)-.1, e], .14, .7, CUT, rotate=[ang(e), 0, 0]),
                                       cyl("notch_slim", [.17, y(e)-.1, e-.01], .085, .7, CUT, rotate=[ang(e), 0, 0]),
                                       box("straw_low", [.03, y(z1), z1], [.026, .07, .26], CUT, rotate=[ang(z1), 0, 0]),
                                       box("straw_high", [.3 if w > 3 else .22, y(z2), z2], [.022, .06, .18], CUT, rotate=[ang(z2), 0, 0])],
                             mode="sub", repeat=lin(max(2, int(w/.55)), 1, 1, .55)))
        courses.append(grp(f"course{k}", kids))
    y, ang, _ = surf(D, H, 0)
    lip = grp("lip", [box("bar", [0, -.14, -.09], [W+.08, .34, .24], COURSE[3], round=.5),
                      box("layers", [0, -.15, 0], [W+1, .018, .6], CUT, mode="seam", blend=.022, repeat=lin(1, 2, 1, 0, .11)),
                      grp("ragged", [cyl("notch_wide", [-.1, 0, .085], .085, .9, CUT), cyl("notch_slim", [.16, 0, .065], .05, .9, CUT)],
                          mode="sub", repeat=lin(int(W/.47), 1, 1, .47))], at=[0, y(D), D], rotate=[ang(D), 0, 0])
    top = ridge_y(D, H, n)
    return grp("Roof", [grp("Courses", courses, mirror="z"), grp("Eave", [lip], mirror="z"),
                        cyl("ridge_roll", [0, top, 0], ridge, W+.12, COURSE[2], axis="x", round=.35),
                        box("ties", [0, top, 0], [.1, 2.4*ridge, 2.4*ridge], DKW, mode="seam", blend=.04, repeat=lin(max(2, int(W/.7)), 1, 1, .7))], at=[0, eave, 0])


def gable(x, D, H, t, eave, y0, hz, c, th=.14):
    """Board infill between the wall plate at y0 and the roof underside, both gable ends."""
    zc, yc, R = _arc(D, H, .06*math.hypot(D, H))
    return grp("Gables", [box("panel", [x, (y0+eave+H)/2, 0], [th, eave+H-y0, 2*hz], c),
                          cyl("cut_front", [x, eave+yc, zc], R+t-.05, th+.4, c, axis="x", mode="sub"),
                          cyl("cut_back", [x, eave+yc, -zc], R+t-.05, th+.4, c, axis="x", mode="sub"),
                          box("boards", [x, y0+.7, 0], [th+.3, 2.4, .03], DKW, mode="seam", blend=.025, repeat=lin(1, 1, 7, 0, 0, .3))], mirror="x")


def house_storehouse_raised():
    HX, HZ, FL, CH, NC = 1.55, 1.05, 1.87, .27, 7
    TOP = FL+CH*NC
    W, D, H, t = 4.3, 1.55, 1.6, .2
    eave = TOP+.1 - under(D, H, t, HZ)
    rt = eave+ridge_y(D, H)
    END = "#c9a06c"
    cy = FL+CH*NC/2
    logs = [box("Core", [0, (FL+TOP)/2, 0], [2*HX, TOP-FL, 2*HZ], DKW),
            grp("Logs_long", [cyl("log", [0, 0, 0], CH*.53, 2*HX+.56, AGW, axis="x")], at=[0, cy-CH/4, HZ], repeat=lin(1, NC, 1, 0, CH), mirror="z"),
            grp("Logs_side", [cyl("log", [0, 0, 0], CH*.53, 2*HZ+.56, "#7b5436", axis="z")], at=[HX, cy+CH/4, 0], repeat=lin(1, NC, 1, 0, CH), mirror="x"),
            grp("Ends_long", [cyl("grain", [HX+.28, 0, HZ], CH*.38, .05, END, axis="x")], at=[0, cy-CH/4, 0], repeat=lin(1, NC, 1, 0, CH), mirror="xz"),
            grp("Ends_side", [cyl("grain", [HX, 0, HZ+.28], CH*.38, .05, END, axis="z")], at=[0, cy+CH/4, 0], repeat=lin(1, NC, 1, 0, CH), mirror="xz")]
    door = [box("door_hole", [0, FL+.66, HZ+.12], [.92, 1.26, .4], DARK, mode="sub"),
            box("vent_hole", [0, FL+1.15, -HZ-.1], [.7, .34, .42], DARK, mode="sub"),
            box("vent_bars", [0, FL+1.15, -HZ], [.07, .4, .1], PALE, repeat=lin(3, 1, 1, .2)),
            box("vent_frame", [0, FL+1.15, -HZ-.13], [.9, .08, .1], DKW, repeat=lin(1, 2, 1, 0, .4)),
            box("leaf", [0, FL+.64, HZ-.01], [.90, 1.26, .12], PALE),
            box("leaf_split", [0, FL+.64, HZ+.06], [.02, 1.3, .1], DKW, mode="seam", blend=.022),
            cyl("hinge_posts", [.44, FL+.66, HZ+.09], .055, 1.36, IRON, mirror="x"),
            box("bar", [0, FL+.62, HZ+.19], [1.3, .11, .09], DKW, round=.3),
            box("bar_brackets", [.34, FL+.62, HZ+.12], [.1, .22, .12], IRON, mirror="x"),
            box("jamb", [.57, FL+.66, HZ+.07], [.16, 1.34, .30], DKW, mirror="x"),
            grp("Lintel", [box("beam", [0, FL+1.4, HZ+.1], [1.5, .22, .34], DKW, round=.1),
                           box("carving", [0, FL+1.4, HZ+.28], [.09, .09, .08], END, rotate=[0, 0, 45], mode="sub", repeat=lin(5, 1, 1, .24))]),
            box("sill", [0, FL+.05, HZ+.09], [1.35, .11, .36], DKW)]
    under_ = [grp("Posts", [lathe("post", [0, .84, 0], [[.29, -.79], [.26, 0], [.23, .76]], DKW)], repeat=lin(3, 1, 2, 1.45, 0, 1.9)),
              grp("Guards", [lathe("disc", [0, 1.48, 0], [[.36, -.11], [.48, -.04], [.48, .05], [.34, .12]], PALE)], repeat=lin(3, 1, 2, 1.45, 0, 1.9)),
              box("tie_long", [0, .62, .95], [3.55, .15, .11], AGW, mirror="z"),
              box("tie_cross", [0, .84, 0], [.11, .15, 2.55], AGW, repeat=lin(3, 1, 1, 1.45)),
              box("wedges", [1.73, .62, .95], [.07, .32, .15], PALE, mirror="xz"),
              box("bearers", [0, 1.64, .95], [3.8, .18, .24], DKW, mirror="z"),
              box("joists", [0, 1.70, 0], [.18, .14, 2.7], AGW, repeat=lin(5, 1, 1, .9)),
              box("Deck", [0, FL-.06, 0], [3.8, .12, 2.9], PALE),
              box("deck_boards", [0, FL, 0], [.02, .3, 3.2], AGW, mode="seam", blend=.022, repeat=lin(11, 1, 1, .34)),
              grp("Back_rail", [box("stanchion", [0, FL+.2, -1.37], [.09, .45, .09], DKW, repeat=lin(5, 1, 1, .9)),
                                box("rail", [0, FL+.44, -1.37], [3.8, .09, .11], AGW, round=.3)])]
    lean = 30
    ladder = grp("Ladder", [box("log", [0, 0, 0], [.52, 2.2, .26], AGW, round=.25),
                            grp("Notches", [box("notch", [0, 0, .15], [.7, .17, .17], DKW, rotate=[lean, 0, 0], repeat=lin(1, 5, 1, 0, .38))], mode="sub")],
                 at=[0, .97, 2.02], rotate=[-lean, 0, 0])
    z_end = W/2-.12
    chigi = grp("Chigi", [box("a", [z_end, rt+.2, 0], [.14, 1.5, .18], DKW, rotate=[40, 0, 0]),
                          box("b", [z_end-.11, rt+.2, 0], [.14, 1.5, .18], DKW, rotate=[-40, 0, 0])], mirror="x")
    katsuogi = grp("Katsuogi_row", [grp("Katsuogi", [lathe("log", [0, 0, 0], [[.09, -.45], [.15, -.2], [.15, .2], [.09, .45]], DKW)], at=[0, rt+.3, 0], rotate=[90, 0, 0])], repeat=lin(4, 1, 1, .72))
    zc, yc, R = _arc(D, H, .06*math.hypot(D, H))
    barge = grp("Barge", [cyl("o", [W/2-.14, eave+yc, zc], R+t+.1, .1, DKW, axis="x"), cyl("i", [W/2-.14, eave+yc, zc], R+t-.02, .5, DKW, axis="x", mode="sub"),
                          box("clip", [W/2-.14, eave+H/2, D/2-.08], [.2, H+1.4, D-.16], DKW, mode="intersect")], mirror="xz")
    bale = lambda n: [cyl(n, [0, 0, 0], .24, .78, STRAW, axis="x", round=.4),
                      box("bands", [0, 0, 0], [.035, .7, .7], DKW, mode="seam", blend=.035, repeat=lin(3, 1, 1, .23))]
    bales = [box("skid", [-.95, .05, -.62], [1.3, .1, 1.0], AGW),
             grp("Bales_low", bale("bale"), at=[-.74, .32, -.62], repeat=lin(1, 1, 2, 0, 0, .47)),
             grp("Bale_top", bale("bale"), at=[-.74, .72, -.62])]
    wood = logs + door + under_ + [ladder, gable(HX-.07, D, H, t, eave, TOP-.05, HZ-.02, AGW),
                                   box("plates", [0, TOP+.02, HZ], [W-.6, .16, .2], DKW, mirror="z"),
                                   box("ridge_beam", [0, eave+H-.42, 0], [W+.1, .18, .18], DKW), chigi, katsuogi, barge]
    stone = [grp("Pads", [lathe("pad", [0, .07, 0], [[.43, -.07], [.41, .02], [.32, .07]], ST)], repeat=lin(3, 1, 2, 1.45, 0, 1.9)),
             box("ladder_stone", [0, .06, 2.52], [.9, .12, .55], ST2, round=.3)]
    about = ("Takayuka storehouse. Mass: a core box on six heavy tapered posts with wedged tie beams, carrying bearers, joists and a plank deck. Azekura walls: "
             "one round log repeated up each wall with pale end grain, side courses offset half a course so the ends lap at the corners. Rat guards: one bevelled "
             "disc repeated. Door: hinge posts, bar in brackets, carved lintel. Back: barred vent and deck rail. Rice bales on a skid under the floor. "
             "Ladder: one notched log. Roof: three thick ragged thatch courses, fat layered eave, katsuogi and crossed chigi.")
    return about, [L("Wood", wood), L("Thatch", [thatch(W, D, H, eave, t)]+bales, .95), L("Stone", stone, .9)]


def house_drying_shed():
    PX, PZ = 2.15, 1.15
    W, D, H, t = 5.3, 1.8, 1.45, .2
    PT = 2.72
    eave = PT+.14 - under(D, H, t, PZ)
    RY = 2.44
    wood = [grp("Posts", [lathe("post", [0, (PT+.06)/2, 0], [[.17, -1.33], [.14, -.7], [.155, .2], [.12, .9], [.14, 1.33]], AGW)], repeat=lin(3, 1, 2, PX, 0, 2*PZ)),
            box("plates", [0, PT+.04, PZ], [W-.6, .2, .22], DKW, mirror="z", round=.1),
            box("ties", [0, PT-.06, 0], [.18, .18, 2*PZ+.5], DKW, repeat=lin(3, 1, 1, PX)),
            box("ridge_beam", [0, eave+H-.45, 0], [W+.05, .18, .18], DKW),
            box("king_posts", [0, (PT+eave+H-.45)/2, 0], [.16, eave+H-.45-PT, .16], DKW, repeat=lin(3, 1, 1, PX)),
            gable(PX, D, H, t, eave, PT, PZ, PALE),
            grp("Back_wall", [box("boards", [0, 1.37, -PZ-.02], [2*PX, 2.56, .1], PALE),
                              box("joints", [0, 1.37, -PZ], [.02, 3, .4], DKW, mode="seam", blend=.028, repeat=lin(14, 1, 1, .3)),
                              box("rails", [0, 1.37, -PZ-.09], [2*PX+.1, .12, .09], DKW, repeat=lin(1, 3, 1, 0, 1.0))]),
            grp("Side_walls", [box("boards", [PX, .75, 0], [.08, 1.3, 2*PZ], PALE),
                               box("joints", [PX, .75, 0], [.4, 1.5, .02], DKW, mode="seam", blend=.028, repeat=lin(1, 1, 7, 0, 0, .3)),
                               box("cap_rail", [PX, 1.44, 0], [.16, .13, 2*PZ], AGW, round=.2),
                               box("brace", [PX, 2.08, 0], [.09, .11, 2.45], AGW, rotate=[28, 0, 0])], mirror="x"),
            cyl("drying_rail", [0, RY, PZ+.19], .07, 2*PX+.6, BAM, axis="x"),
            box("rail_blocks", [0, RY, PZ+.11], [.14, .2, .14], DKW, repeat=lin(3, 1, 1, PX)),
            grp("Rake", [{"name": "handle", "brush": "cylinder", "from": [-.75, .14, -.62], "to": [-1.05, 2.05, -1.12], "radius": .035, "color": DKW, "blend": 0, "round": 0},
                         box("head", [-.75, .15, -.62], [.62, .09, .1], AGW),
                         box("teeth", [-.75, .11, -.55], [.05, .06, .2], DKW, repeat=lin(6, 1, 1, .11))])]
    def gourd(n, x, drop, k):
        v = lambda a: round(a*k, 3); y = RY-drop
        return grp(n, [lathe("body", [0, y, 0], [[0, v(-.32)], [v(.19), v(-.26)], [v(.23), v(-.11)], [v(.16), v(.03)], [v(.085), v(.09)], [v(.13), v(.17)], [v(.105), v(.25)], [.025, v(.31)]], "#c8a24a"),
                       cyl("cord", [0, (RY+y+v(.28))/2, 0], .022, RY-y-v(.28)+.06, DARK)], at=[x, 0, PZ+.22])
    def kaki(n, x, num, **k):
        ln = .2+num*.17
        return grp(n, [cyl("string", [0, RY-ln/2, 0], .016, ln, DARK),
                       ball("fruit", [0, RY-.2-(num-1)*.085, 0], [.16, .14, .16], "#d96c24", repeat=lin(1, num, 1, 0, .17))], at=[x, 0, PZ+.22], **k)
    corn = [cyl("cord", [0, RY-.14, 0], .025, .34, DARK),
            lathe("husk", [0, RY-.33, 0], [[.13, -.11], [.07, .02], [.04, .12]], STRAW),
            ball("cob_mid", [0, RY-.61, .03], [.14, .50, .14], "#d99a2b"),
            ball("cob_side", [.11, RY-.56, 0], [.13, .44, .13], "#c7861f", rotate=[0, 0, 17]),
            ball("cob_side2", [-.11, RY-.56, 0], [.13, .44, .13], "#c7861f", rotate=[0, 0, -17]),
            box("rows", [0, RY-.66, 0], [.6, .016, .6], "#8d5f18", mode="seam", blend=.016, repeat=lin(1, 5, 1, 0, .085))]
    hang = [kaki("Kaki_long", -1.86, 5), kaki("Kaki_short", -1.6, 3), kaki("Kaki_mid", -1.34, 4),
            gourd("Gourd_big", -.8, .72, 1.15), gourd("Gourd_small", -.35, .46, .8),
            grp("Corn", [grp("bunch", corn)], at=[.7, 0, PZ+.22], repeat=lin(2, 1, 1, .46)),
            gourd("Gourd_far", 1.75, .9, .95)]
    def sheaf(n, at, **k):
        return grp(n, [lathe("straw", [0, .66, 0], [[.33, -.66], [.22, -.4], [.13, -.06], [.17, .2], [.31, .5]], STRAW),
                       box("tips", [0, 1.18, 0], [.07, .24, .1], TH2, mode="sub", repeat=rad(9, .28)),
                       box("skirt", [0, .02, 0], [.07, .2, .1], TH2, mode="sub", repeat=rad(11, .31)),
                       box("stalks", [0, .66, 0], [.022, 1.4, .8], TH2, mode="seam", blend=.022, repeat=rad(5, .001)),
                       ball("rope", [0, .6, 0], [.09, .11, .09], "#8a6a35", repeat=rad(12, .145))], at=at, **k)
    basket = lambda n, x, z, r, fill: [grp(n, [lathe("body", [0, .33, 0], [[r*.75, -.27], [r, -.05], [r*1.04, .12], [r*.95, .27]], AGW),
                                               cyl("hollow", [0, .6, 0], r*.83, .34, DKW, mode="sub"),
                                               box("weave", [0, .26, 0], [2*r+.3, .02, 2*r+.3], DKW, mode="seam", blend=.025, repeat=lin(1, 4, 1, 0, .1)),
                                               ring("rim", .54, .63, r*1.04, r*.82, DKW, round=.2)], at=[x, 0, z]),
                                     grp(n+"_fill", [ball("heap", [0, .46, 0], [r*1.7, .22, r*1.7], fill), ball("fruit", [0, .57, 0], .17, fill, repeat=rad(5, r*.45))], at=[x, 0, z])]
    accent = hang + [grp("Sheaves", [sheaf("sheaf", [0, 0, 0])], at=[.82, 0, -.62], repeat=lin(2, 1, 1, .52)), sheaf("Sheaf_leaning", [1.55, .12, -.35], rotate=[-8, 0, 17]),
                     *basket("Basket_a", -1.45, .1, .45, "#d96c24"), *basket("Basket_b", -.55, .35, .36, "#c9b37a")]
    stone = [box("Floor", [0, .045, 0], [2*PX+.55, .09, 2*PZ+.55], EARTH, round=.1),
             grp("Pads", [box("pad", [0, .11, 0], [.46, .14, .46], ST, round=.3)], repeat=lin(3, 1, 2, PX, 0, 2*PZ)),
             box("kerb_long", [0, .09, PZ+.4], [.5, .18, .24], ST2, round=.35, mirror="z", repeat=lin(9, 1, 1, .54)),
             box("kerb_side", [PX+.4, .09, 0], [.24, .18, .46], ST2, round=.35, mirror="x", repeat=lin(1, 1, 5, 0, 0, .5))]
    about = ("Open-fronted farm shed. Mass: six natural posts (one turned profile repeated) with plates, ties and king posts under a thick three-course thatch gable. "
             "Board back wall and half-boarded side walls with a brace above. Front: a bamboo rail hung with persimmon strings, gourds of three sizes and corn, with a gap. "
             "Inside: rope-tied straw sheaves (one leaning), two woven baskets and a rake against the back wall, on packed earth with a stone kerb all round.")
    return about, [L("Thatch", [thatch(W, D, H, eave, t)], .95), L("Wood", wood), L("Accent", accent), L("Stone", stone, .9)]


def house_tateana():
    def tier(n, r0, y0, y1, r1, c, k):
        mid = (y0+y1)/2; yb = y0+.46; rb = r0-.05-(r0-.05-r1)*(yb-y0-.22)/(y1-y0-.22)
        return grp(n, [lathe("cone", [0, mid, 0], [[r0-.22, y0-mid], [r0, y0+.13-mid], [r0-.03, y0+.24-mid], [r1, y1-mid]], c),
                       cyl("notch_wide", [0, y0+.05, 0], .12, .4, CUT, mode="sub", repeat=rad(k, r0)),
                       cyl("notch_slim", [0, y0+.05, 0], .07, .4, CUT, mode="sub", rotate=[0, 8, 0], repeat=rad(k-7, r0)),
                       box("straw_low", [0, y0+.26, 0], [.032, .26, 9], CUT, mode="seam", blend=.035, repeat=rad(k, .001)),
                       box("straw_high", [0, y0+.66, 0], [.028, .2, 9], CUT, mode="seam", blend=.03, rotate=[0, 6, 0], repeat=rad(k-5, .001)),
                       ring("binding", yb, yb+.09, rb+.07, rb-.1, "#6b5430", round=.4)])
    tiers = [tier("tier_low", 2.78, .34, 1.8, 1.65, COURSE[2], 27), tier("tier_mid", 2.22, 1.15, 2.65, 1.02, COURSE[1], 22),
             tier("tier_top", 1.58, 2.0, 3.55, .34, COURSE[0], 17)]
    cutter = lambda: box("doorway", [0, .75, 2.2], [1.24, 1.5, 2.2], "#17120e", mode="sub")
    PW, PD, PH, pt = 2.0, 1.3, .8, .16
    pe = 1.66 - under(PD, PH, pt, .9)
    porch = grp("Porch", [grp("turned", [thatch(PW, PD, PH, 0, pt, n=2, ridge=.15)], rotate=[0, 90, 0])], at=[0, pe, 2.6])
    vent = thatch(1.35, .8, .5, 4.0, .12, n=1, ragged=False, ridge=.12)
    vent["name"] = "Vent_roof"
    wood = [grp("Frame", [lathe("post", [.76, .75, 0], [[.19, -.75], [.16, 0], [.18, .75]], AGW, mirror="x")], at=[0, 0, 3.3]),
            grp("Frame_back", [lathe("post", [.72, .75, 0], [[.15, -.75], [.13, .75]], DKW, mirror="x")], at=[0, 0, 2.45]),
            box("lintel", [0, 1.55, 3.3], [2.15, .28, .32], DKW, round=.2),
            box("lintel_back", [0, 1.55, 2.45], [1.8, .18, .2], DKW, round=.2),
            box("purlins", [.74, 1.57, 2.85], [.18, .17, 1.2], AGW, mirror="x", round=.2),
            box("gable_post", [0, 1.98, 3.3], [.15, .6, .15], AGW),
            box("threshold", [0, .09, 3.3], [1.6, .18, .24], DKW, round=.3),
            grp("Mat", [box("hanging", [0, 1.22, 3.3], [1.16, .46, .07], STRAW),
                        cyl("roll", [0, .97, 3.31], .12, 1.2, "#bfa161", axis="x", round=.3),
                        box("reeds", [0, 1.12, 3.33], [.02, .9, .4], TH2, mode="seam", blend=.022, repeat=lin(9, 1, 1, .13))]),
            box("vent_posts", [.34, 3.72, .26], [.11, .75, .11], DKW, mirror="xz"),
            box("vent_sill", [0, 3.98, .26], [.9, .1, .1], DKW, mirror="z"),
            grp("Smoke_poles", [box("pole", [0, 0, 0], [.11, 1.7, .11], PALE, rotate=[0, 0, 44], round=.3)], at=[0, 3.5, 0], repeat=rad(7, .28)),
            ring("Lashing", 3.56, 3.72, .3, .12, "#8a6a35", round=.4)]
    thatch_l = [grp("Cone", tiers+[cutter()]), porch, vent]
    ground = [grp("Bank", [lathe("ring", [0, .25, 0], [[3.45, -.25], [3.35, -.02], [3.1, .2], [2.85, .25]], EARTH), cutter()]),
              cyl("floor", [0, .05, 0], 2.7, .1, "#54422d"),
              box("path", [0, .045, 3.4], [1.45, .09, 1.0], "#7a6445", round=.2)]
    lump = lambda n, d, c: ball(n, [0, 0, 0], d, c)
    moss = [grp("Moss", [grp("big", [lump("m", [.85, .2, .55], MOSS)], at=[0, .47, 0], repeat=rad(7, 3.02)),
                         grp("small", [lump("m", [.45, .16, .36], "#7f9a4c")], at=[0, .44, 0], rotate=[0, 23, 0], repeat=rad(9, 3.13)),
                         cutter()])]
    def boulder(n, sz, c, num, rr, turn, tilt):
        w, h, d = sz
        return grp(n, [ball("rock", [0, 0, 0], [w, h, d], c), box("facet", [0, -h*.14, 0], [w*.86, h, d*.86], c, rotate=[tilt, 24, tilt*.6], mode="intersect")],
                   at=[0, h*.43, 0], rotate=[0, turn, 0], repeat=rad(num, rr))
    stone = [grp("Ring_stones", [boulder("large", [.8, .56, .6], ST2, 7, 3.38, 9, 12), boulder("medium", [.56, .42, .46], ST, 9, 3.45, 31, -14),
                                 boulder("small", [.36, .26, .32], DKST, 13, 3.5, 2, 18)]),
             box("door_gap", [0, .5, 3.5], [1.5, 1, 1.4], EARTH, mode="sub"),
             box("step", [0, .1, 3.68], [1.1, .18, .45], ST, round=.3)]
    about = ("Jomon pit house. Mass: three stacked turned thatch courses with thick ragged lips, short straw seams and a binding ring each, in a low earth bank "
             "with moss lumps. Cut: one deep doorway. Entrance: a gabled thatch porch on heavy posts and lintel with a half rolled reed mat. Top: crossed lashed "
             "poles poking through under a small smoke-vent roof. Partly sunk boulders of three sizes ring the bank.")
    return about, [L("Thatch", thatch_l, .95), L("Wood", wood), L("Ground", ground, .95), L("Moss", moss, .95), L("Stone", stone, .9)]


TABLE = {f.__name__: f for f in (house_storehouse_raised, house_drying_shed, house_tateana)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/buildings"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
