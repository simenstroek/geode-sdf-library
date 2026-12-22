"""Japanese set, batch S (stepping stones, tea garden gate, myojin torii, stone torii).  python tools/designs/jp_S.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERM, VERM_D, WHITE, GOLD, BRONZE = "#b8432f", "#6e2a1e", "#e6dfcd", "#c39a3c", "#6f7f5f"
DKW, AGW, PALE, BAMB, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#a8a35a", "#3b3f45"
ST, ST3, DKST, MOSS = "#9a9c94", "#7d8079", "#5f635f", "#6f8a45"


def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}
def moss(n, at, s=1.0):
    x, y, z = at
    return grp(n, [ball("a", [0, 0, 0], [.17*s, .075*s, .14*s], MOSS), ball("b", [.09*s, -.005, .05*s], [.11*s, .06*s, .1*s], "#5f7a3c"),
                   ball("c", [-.07*s, -.008, .07*s], [.09*s, .05*s, .09*s], "#819a52")], at=at)


def curved(n, yb, th, half, rise, depth, c, cut, **k):
    """Upswept lintel: underside at yb mid-span rising `rise` at +-half; ends cut at a slant, the top longer."""
    R = half*half/(2*rise); yc = yb+R; extra = k.pop("extra", [])
    return grp(n, [cyl("outer", [0, yc, 0], R, depth, c, axis="z"), cyl("inner", [0, yc, 0], R-th, depth+.4, c, axis="z", mode="sub"),
                   box("span", [0, yb+(rise+th)/2+.02, 0], [2*half+.3, rise+th+.14, depth+.04], c, mode="intersect"),
                   box("end_cut", [half+.14, yb+(rise+th)/2+.02, 0], [.3, rise+th+.3, depth+.3], cut, mode="sub", rotate=[0, 0, -24], mirror="x"), *extra], **k)


def stepping_stones():
    TOP, GR, GR2 = .11, "#c9c4b4", "#a39e90"
    # path stones edge to edge: (x, z, rx, rz, height above gravel, turn, colour, cut angles, raked rings)
    stones = [(-.36, .78, .25, .18, .085, 12, "#8d8f86", (20, 150, 265), False), (-.20, .36, .135, .125, .065, 40, "#a7a699", (80, 210, 320), True),
              (-.09, -.09, .24, .17, .10, -18, "#6c706a", (0, 115, 235), False), (-.15, -.40, .14, .11, .06, 25, "#9a9588", (55, 190, 300), False),
              (-.31, -.73, .14, .125, .08, -35, "#7d8079", (30, 160, 280), True)]
    bed = [box("bed", [0, TOP/2, 0], [2, TOP, 2], GR), box("furrow", [0, TOP+.004, 0], [2.2, .05, .05], GR2, mode="sub", rotate=[45, 0, 0], repeat=lin(1, 1, 16, 0, 0, .125))]
    for i, (x, z, rx, rz, *_, rings) in enumerate(stones):
        if not rings: continue
        bed.append(cyl(f"collar{i}", [x, TOP/2, z], .255, TOP, GR))
        for j, r in enumerate((.175, .228)): bed.append(ring(f"rake{i}_{j}", TOP-.022, TOP+.05, r+.016, r-.016, GR2, mode="sub", at=(x, 0, z)))
    bed.append(box("trim", [0, TOP/2, 0], [2, TOP+.1, 2], GR, mode="intersect"))
    out = []
    for i, (x, z, rx, rz, h, turn, c, cuts, _) in enumerate(stones):
        top = TOP+h; t = math.radians(turn)
        kids = [ball("dome", [0, TOP-.01, 0], [2.25*rx, 2.7*h, 2.25*rz], c), box("crown", [0, top/2, 0], [3*rx, top, 3*rz], c, mode="intersect", blend=.03),
                S("polygon", "outline", [0, TOP, 0], [2.15*rx, .4, 2.15*rz], c, points=7, round=.2, mode="intersect", blend=.02)]
        for j, a in enumerate(cuts):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); d = math.hypot(rx*u, rz*v)
            kids.append(grp(f"flank{j}", [box("plane", [d+.075, h+.015, 0], [.18, .18, .7], c, rotate=[0, 0, 40])], at=[0, TOP, 0], rotate=[0, -a, 0], mode="sub", blend=.025))
        out.append(grp(f"tobi{i}", kids, at=[x, 0, z], rotate=[0, turn, 0]))
    slab = grp("long_stone", [box("cut", [0, TOP+.02, 0], [.27, .10, 1.36], "#b0afa4", round=.12),
                              box("corner", [.15, TOP+.07, .68], [.14, .14, .2], ST, mode="sub", rotate=[0, 40, 25], blend=.015),
                              box("corner2", [-.14, TOP+.09, -.66], [.14, .10, .16], ST, mode="sub", rotate=[20, -35, 30], blend=.015),
                              box("worn", [-.19, TOP+.10, .1], [.1, .1, .5], ST, mode="sub", rotate=[0, 6, 45], blend=.02)], at=[.43, 0, -.04], rotate=[0, 6, 0])
    def cushion(n, x, z, turn):
        return grp(n, [ball("pad", [0, 0, 0], [.22, .065, .12], MOSS), ball("lobe", [.07, 0, .025], [.13, .05, .11], "#6a8440", blend=.03)], at=[x, TOP+.004, z], rotate=[0, turn, 0])
    greens = [cushion("moss_a", -.29, .625, 8), cushion("moss_b", -.03, .085, -22)]
    about = ("Tea-garden path tile, 2 x 2 m. Mass: gravel bed slab. Cut: parallel V furrows by one repeat (period 1/8 m, so tiles abut); two closed rings raked round two of the stones. "
             "Path: five domed stones of different size and tone in a gentle curve edge to edge, flanks cut by slanted planes then rounded; one long cut stone beside them. Soft moss cushions at two feet.")
    return about, [L("Ground", bed+greens, 1.0), L("Stone", out+[slab], .9)]


def gate_garden_wicket():
    PX, BARK, BARK2, BARK3, TRUNK, STRAW = .74, "#7a5c3c", "#916d47", "#664c33", "#aa8660", "#c9ad70"
    def post():
        return grp("Post", [lathe("trunk", [0, 1.04, 0], [[.105, -.96], [.085, -.74], [.079, -.2], [.084, .15], [.074, .55], [.072, .94]], TRUNK),
                            cyl("knot", [.078, .48, .025], .036, .045, DKW, axis="x", round=.3), cyl("knot2", [.015, 1.52, .068], .032, .05, DKW, axis="z", round=.3),
                            cyl("turn_low", [0, 1.652, 0], .095, .036, "#c9ad70", round=.4), cyl("turn_top", [0, 1.788, 0], .095, .036, "#c9ad70", round=.4),
                            box("check", [-.02, .75, .08], [.008, .5, .06], DKW, mode="seam", blend=.012, chamfer=True, rotate=[0, 0, 3])], at=[PX, 0, 0])
    frame = [grp("Posts", [post()]), grp("Post_left", [post()], at=[-2*PX, 0, 0]),
             box("nuki", [0, 1.72, 0], [1.90, .10, .06], DKW, round=.05),
             box("wedge", [PX+.11, 1.79, 0], [.035, .09, .085], PALE, mirror="x", rotate=[0, 0, -9]),
             grp("Arms", [box("udegi", [PX, 1.99, 0], [.09, .11, .98], DKW, round=.06), box("end_grain", [PX, 1.99, .492], [.062, .08, .012], PALE, mirror="z"),
                          box("king", [PX, 2.13, 0], [.08, .24, .09], AGW)], mirror="x"),
             cyl("purlin", [0, 2.075, .41], .045, 2.04, AGW, axis="x", mirror="z"),
             cyl("ridge_beam", [0, 2.25, 0], .055, 2.04, DKW, axis="x")]
    # roof: bark laid in three thick overlapping courses over a board deck, one slope mirrored
    D, H, ye = .66, .30, 2.07
    ang = math.degrees(math.atan2(H, D)); LEN = math.hypot(D, H); h = LEN/2
    def strips(n, z0, z1, y, W, off):
        m = round(W/.27); p = W/m
        return grp(n, [box("strip", [0, y, (z0+z1)/2], [p+.015, .035, z1-z0], BARK, round=.25, repeat=lin(m, 1, 1, p, 0, 0)),
                       box("over", [off, y+.028, (z0+z1)/2-.035], [p*.55, .035, z1-z0-.03], BARK2, round=.25, repeat=lin(m-1, 1, 1, p, 0, 0))])
    side = [box("deck", [0, -.02, -.02], [2.02, .035, LEN-.02], DKW),
            strips("low", h-.44, h+.05, .018, 2.16, .02), strips("top", -h+.01, h-.34, .075, 2.14, -.015),
            cyl("batten_low", [0, .085, h-.16], .026, 2.22, BAMB, axis="x", round=.2), cyl("batten_top", [0, .142, -h+.33], .026, 2.20, BAMB, axis="x", round=.2),
            box("cord", [0, .085, h-.16], [.03, .07, .075], "#3f281b", round=.3, repeat=lin(4, 1, 1, .55, 0, 0)),
            box("rafter", [0, -.065, .02], [.055, .06, LEN-.06], AGW, repeat=lin(8, 1, 1, .27, 0, 0)),
            box("barge", [1.04, .0, -.01], [.05, .14, LEN+.02], DKW, mirror="x")]
    roof = grp("Roof", [grp("slope", side, at=[0, ye+H/2, D/2], rotate=[ang, 0, 0])], mirror="z")
    ridge = [cyl("cap_log", [0, ye+H+.13, 0], .075, 2.2, BARK3, axis="x", round=.1),
             cyl("batten", [0, ye+H+.10, .11], .032, 2.24, BAMB, axis="x", round=.2, mirror="z"),
             grp("ties", [ring("t", -.022, .022, .088, .06, "#3f281b")], at=[0, ye+H+.13, 0], rotate=[0, 0, 90], repeat=lin(1, 4, 1, 0, .58, 0))]
    # half-height door: thick frame, two layers of crossing bamboo clipped to the opening
    DW, y0, y1 = 1.24, .26, 1.28; ym = (y0+y1)/2; iw, ih = DW-.18, y1-y0-.18
    def canes(n, a, z): return grp(n, [grp("set", [cyl("cane", [0, 0, 0], .026, 2.0, BAMB, rotate=[0, 0, a])], at=[0, ym, z], repeat=lin(9, 1, 1, .21, 0, 0)),
                                       box("clip", [0, ym, z], [iw+.04, ih+.04, .2], BAMB, mode="intersect")])
    door = [box("stile", [DW/2-.05, ym, 0], [.10, y1-y0, .085], PALE, round=.08, mirror="x"),
            box("rail", [0, y1-.05, 0], [DW, .10, .075], PALE, round=.08), box("rail_low", [0, y0+.05, 0], [DW, .10, .075], PALE, round=.08),
            cyl("pin", [PX-.12, y1-.05, .045], .016, .03, DKW, axis="z", mirror="x"), cyl("pin_low", [PX-.12, y0+.05, .045], .016, .03, DKW, axis="z", mirror="x")]
    bamboo = [canes("canes_a", 42, .018), canes("canes_b", -42, -.018)]
    iron = [
            grp("hinges", [box("strap", [-.54, y, 0], [.26, .045, .11], IRON, round=.1) for y in (y1-.05, y0+.05)] + [cyl("knuckle", [-.645, ym, 0], .026, y1-y0+.06, IRON)]),
            box("latch_bar", [.62, .92, .06], [.30, .045, .035], DKW, round=.2), box("keeper", [.69, .92, .065], [.04, .10, .05], IRON)]
    # straw lashings: lattice ends along both rails, post and beam joints
    lash = [box("lash_top", [-.06, y1-.05, 0], [.035, .125, .10], STRAW, round=.3, repeat=lin(5, 1, 1, .21, 0, 0)),
            box("lash_low", [.06, y0+.05, 0], [.035, .125, .10], STRAW, round=.3, repeat=lin(5, 1, 1, .21, 0, 0))]
    tablet = grp("name_tablet", [box("board", [0, 0, 0], [.125, .30, .035], PALE, round=.1), box("cap", [0, .165, .006], [.17, .035, .055], DKW, round=.2),
                                 spl("s0", [(-.025, .10, .02, .007), (.01, .085, .02, .012), (.02, .05, .02, .006)], "#2f241c"),
                                 spl("s1", [(.015, .035, .02, .011), (-.022, .005, .02, .009), (.0, -.03, .02, .007)], "#2f241c"),
                                 spl("s2", [(-.02, -.055, .02, .007), (.022, -.07, .02, .012), (-.012, -.11, .02, .006)], "#2f241c")], at=[PX, 1.20, .092])
    stone = [grp("bases", [lathe("base", [0, .07, 0], [[.19, -.07], [.20, -.02], [.165, .045], [.10, .07]], DKST), box("facet", [.25, .06, .05], [.16, .3, .5], DKST, mode="sub", rotate=[0, 12, 14])], at=[PX, 0, 0]),
             grp("bases_l", [lathe("base", [0, .07, 0], [[.18, -.07], [.21, -.02], [.17, .045], [.10, .07]], DKST), box("facet", [-.24, .06, -.06], [.16, .3, .5], DKST, mode="sub", rotate=[0, 25, -14])], at=[-PX, 0, 0]),
             grp("sill", [box("slab", [0, .065, 0], [1.14, .13, .34], ST, round=.06), box("joint", [.13, .065, 0], [.012, .3, .6], DKST, mode="seam", blend=.016, chamfer=True, rotate=[0, 8, 0]),
                          box("wear", [-.1, .17, .19], [.7, .06, .1], ST, mode="sub", rotate=[35, 0, 0])]),
             grp("step", [S("polygon", "stone", [0, .045, 0], [.82, .09, .50], ST3, points=7, round=.1), box("chip", [.4, .09, .1], [.14, .07, .4], ST3, mode="sub", rotate=[0, 25, -30])], at=[.06, 0, .47], rotate=[0, 9, 0])]
    greens = [moss("moss_a", [PX+.13, .02, -.14], 1.0), moss("moss_b", [-PX-.12, .02, .15], .9)]
    about = ("Roji wicket gate. Mass: two natural-log posts on boulder footings, tie beam with wedges, two cross arms carrying two purlins and a ridge beam. Roof: one slope mirrored, two tiers of long overlapping bark strips held by lashed bamboo battens over deck and rafters, "
             "bargeboards, bamboo battens tied over the ridge. Door: half height, thick pegged frame, two layers of crossing bamboo, iron hinge straps and a wood latch, straw lashings at rails and post joints, a small name tablet. Sill slab and a flat stepping stone.")
    return about, [L("Wood", frame+door+[roof, ridge[0], ridge[2], tablet], .8), L("Accent", bamboo+ridge[1:2]+iron+lash, .6), L("Stone", stone+greens, .9)]


def gate_torii_myojin():
    TILE, WHITE_P, STRAW = "#3b3f45", "#f0ede2", "#d9bf7a"
    x0, x1, y0, y1 = 1.62, 1.45, .25, 3.55
    px = lambda y: x0+(x1-x0)*(y-y0)/(y1-y0)
    lintels = [curved("shimaki", 3.55, .22, 2.02, .19, .34, VERM, VERM_D),
               curved("kasagi", 3.759, .17, 2.20, .23, .44, TILE, "#2b2e33"),
               curved("kasagi_cap", 3.921, .075, 2.24, .238, .52, "#59626f", TILE)]
    pillar = grp("pillar", [{"name": "shaft", "brush": "cylinder", "from": [x0, y0, 0], "to": [x1, y1+.05, 0], "radius": .19, "color": VERM, "blend": 0, "round": 0}])
    wood = [grp("Pillars", [pillar, ring("daiwa", 3.43, 3.54, .28, .12, VERM_D, at=[px(3.49), 0, 0], round=.1)], mirror="x"),
            box("nuki", [0, 2.82, 0], [3.90, .24, .17], VERM, round=.03),
            grp("end_cap", [box("sleeve", [1.90, 2.82, 0], [.14, .275, .205], BRONZE, round=.08), box("line", [1.855, 2.82, 0], [.016, .4, .4], IRON, mode="seam", blend=.012), cyl("rivet", [1.92, 2.82, .10], .028, .03, GOLD, axis="z", round=.4, mirror="z")], mirror="x"),
            grp("wedges", [box("wedge", [px(2.99)+s*.24, 3.00, 0], [.09, .16, .25], PALE, rotate=[0, 0, s*14]) for s in (-1, 1)], mirror="x"),
            box("strut", [0, 3.24, 0], [.20, .66, .15], VERM, round=.04),
            grp("tablet", [box("frame", [0, 3.25, .11], [.50, .62, .12], DKW, round=.05), box("field_cut", [0, 3.25, .19], [.34, .46, .1], DKW, mode="sub"),
                           box("corner", [.25, 3.56, .11], [.09, .09, .3], DKW, mode="sub", rotate=[0, 0, 45], mirror="x")])]
    footing = grp("Footing", [box("slab", [0, .07, 0], [.82, .14, .82], DKST, round=.05),
                              lathe("kamebara", [0, .27, 0], [[.37, -.13], [.385, -.07], [.34, .04], [.27, .11], [.22, .13]], WHITE),
                              ], at=[x0+.0, 0, 0])
    stone = [grp("Footings", [footing], mirror="x")]
    sleeve = grp("Sleeve", [ring("nemaki", .38, .92, .245, .15, TILE, round=.04), ring("moulding", .875, .945, .285, .2, "#2c2f34", round=.35), ring("lip", .94, .975, .252, .17, TILE, round=.2),
                            cyl("stud", [0, .66, .24], .035, .04, GOLD, axis="z", round=.4, mirror="z")], at=[px(.66), 0, 0], rotate=[0, 0, 2.95])
    accent = [grp("Sleeves", [sleeve], mirror="x"),
              box("gilt", [0, 3.25, .15], [.335, .455, .03], GOLD),
              grp("strokes", [spl(f"s{i}", [(x, y, .165, r*.8) for x, y, r in p], IRON) for i, p in enumerate([
                  [(0.04, 3.45, 0.008), (0.09, 3.43, 0.022), (0.085, 3.38, 0.01)],
                  [(0.1, 3.37, 0.016), (0.06, 3.31, 0.022), (0.085, 3.27, 0.008)],
                  [(0.05, 3.24, 0.02), (0.09, 3.21, 0.014), (0.08, 3.12, 0.022), (0.04, 3.07, 0.006)],
                  [(-0.1, 3.44, 0.022), (-0.05, 3.42, 0.012), (-0.075, 3.36, 0.018)],
                  [(-0.04, 3.34, 0.008), (-0.09, 3.28, 0.022), (-0.055, 3.22, 0.012), (-0.1, 3.16, 0.008)],
                  [(-0.06, 3.13, 0.008), (-0.085, 3.09, 0.022), (-0.035, 3.07, 0.01)],
              ])]),
              grp("fittings", [cyl("boss", [px(2.82), 2.82, .20], .05, .05, GOLD, axis="z", round=.4)], mirror="xz")]
    # shimenawa: one thick-bellied spline between the pillars, twisted by slanted cuts repeated round its arc
    half, sag, yr = px(2.45)-.02, .25, 2.52
    R = half*half/(2*sag)+sag/2; yc = yr-sag+R
    arc = lambda x: yc-math.sqrt(R*R-x*x)
    # three strands wound round the arc, belly-thick in the middle: a real twist
    def strand(k):
        pts = []
        for i in range(43):
            x = -half+2*half*i/42; r = .05+.05*math.cos(x/half*math.pi/2); t = 2*math.pi*(x/.55+k/3)
            pts.append([x, arc(x)+.55*r*math.cos(t), .07+.55*r*math.sin(t), .72*r])
        return spl(f"strand{k}", pts, ["#d9bf7a", "#c9ae69", "#b99d5c"][k])
    ropes = [grp("shimenawa", [strand(k) for k in range(3)]),
             grp("lashing", [ring("wrap", -.11, .11, .225, .17, STRAW), box("turns", [0, 0, 0], [.6, .016, .6], "#a8884a", mode="sub", repeat=lin(1, 3, 1, 0, .06, 0))], at=[px(2.5), arc(half)+.01, 0], mirror="x")]
    def shide(n, x):
        y = arc(x)-.05-.07*math.cos(x/half*math.pi/2)
        return grp(n, [box(f"fold{i}", [0, -.065-.125*i, 0], [.065, .185, .02], WHITE_P, rotate=[0, 0, a]) for i, a in enumerate((36, -36, 36))], at=[x, y, .09], mirror="x")
    def tassel(n, x, **k):
        y = arc(x)-.07-.07*math.cos(x/half*math.pi/2)
        return grp(n, [lathe("straw", [0, -.17, 0], [[.085, -.2], [.07, -.03], [.035, .1], [.045, .17]], STRAW),
                       box("cuts", [0, -.31, 0], [.014, .2, .3], "#a8884a", mode="sub", repeat=rad(6, .06))], at=[x, y+.02, .07], **k)
    ropes += [shide("shide_in", .27), shide("shide_out", .98), tassel("tassel_mid", 0), tassel("tassel_side", .62, mirror="x")]
    about = ("Myojin torii. Mass: two round pillars leaning in, on square slabs with white turtle-belly footings and black nemaki sleeves. Upswept shimaki and dark kasagi with its cap are three concentric arcs with slanted end cuts. "
             "Straight nuki with wedges, centre strut with framed gilt tablet. Sacred straw rope, belly-thick and twisted by slanted cuts, with paper streamers and straw tassels.")
    return about, [L("Wood", wood+lintels, .55), L("Stone", stone, .9), L("Accent", accent+ropes, .7)]


def gate_torii_stone():
    PX, C, C2, DARK, IRN, STRAW = 1.15, ST, "#8d8f87", DKST, "#41403e", "#b7a170"
    footing = grp("Footing", [box("slab", [0, .07, 0], [.80, .14, .80], ST3, round=.05),
                              lathe("drum", [0, .27, 0], [[.33, -.13], [.345, -.06], [.34, .06], [.30, .11], [.26, .13]], C2),
                              ring("collar", .39, .47, .255, .15, C, round=.15)], at=[PX, 0, 0])
    lean = lambda n, kids: grp(n, kids, at=[PX, 0, 0], rotate=[0, 0, 2.2])
    px = lambda y: PX-y*math.sin(math.radians(2.2))
    pillar = lean("Pillar", [lathe("shaft", [0, 1.65, 0], [[.21, -1.23], [.205, -.5], [.193, .4], [.175, 1.23]], C),
                             box("drum_joint", [0, 1.08, 0], [.7, .012, .7], DARK, mode="seam", blend=.022, chamfer=True),
                             box("drum_joint2", [0, 2.16, 0], [.7, .012, .7], DARK, mode="seam", blend=.022, chamfer=True)])
    # dedication: a sunk panel down the right pillar with four brush characters
    # cursive brush characters: one flowing stroke and one short flick each (x, y, radius)
    CH = [[[(-.04, .05, .006), (.035, .062, .013), (.005, .028, .007), (-.038, -.002, .012), (.025, .006, .009), (.032, -.03, .012), (-.02, -.06, .005)], [(.04, .032, .012), (.052, .006, .005)]],
          [[(.012, .066, .012), (-.012, .03, .008), (-.042, -.045, .012), (-.012, -.012, .006), (.018, .012, .012), (.03, -.025, .008), (.052, -.052, .011)], [(-.042, .042, .006), (-.02, .026, .012)]],
          [[(-.045, .045, .011), (.005, .048, .007), (.035, .058, .012), (.0, .012, .007), (-.03, -.018, .011), (.012, -.012, .007), (.04, -.032, .013), (.0, -.062, .005)], [(-.042, -.05, .012), (-.03, -.065, .006)]],
          [[(-.028, .062, .006), (-.04, .02, .012), (-.022, -.03, .009), (-.046, -.056, .006)], [(.008, .045, .007), (.045, .032, .012), (.006, .0, .007), (.035, -.018, .012), (.008, -.058, .005)]]]
    panel = lean("Dedication", [*[spl(f"ch{i}_{j}", [(x, 1.95-.21*i+y, .157, r) for x, y, r in st], "#383b36") for i, c in enumerate(CH) for j, st in enumerate(c)]])
    nuki = grp("Nuki", [box("beam", [0, 2.37, 0], [2.80, .22, .15], C2, round=.03),
                        grp("wedges", [box("wedge", [px(2.51)+s*.22, 2.51, 0], [.075, .13, .19], C, rotate=[0, 0, s*15]) for s in (-1, 1)], mirror="x")])
    lower = curved("Kasagi_low", 2.83, .17, 1.46, .11, .37, C2, C2)
    upper = curved("Kasagi_top", 2.99, .21, 1.60, .16, .48, C, C, extra=[
        box("broken_corner", [-1.66, 3.37, .22], [.42, .26, .34], "#aeb0a6", mode="sub", rotate=[28, -32, 34]),
        box("crack", [-.55, 3.11, 0], [.014, .5, .7], DARK, mode="seam", blend=.02, chamfer=True, rotate=[0, 0, 24])])
    cramps = grp("Iron_cramps", [box("bar", [0, 0, 0], [.20, .035, .03], IRN), box("leg", [.09, 0, -.008], [.035, .075, .034], IRN, mirror="x")], at=[-.55, 3.115, .246])
    cramp2 = grp("Cramp_low", [box("bar", [0, 0, 0], [.20, .035, .03], IRN), box("leg", [.09, 0, -.008], [.035, .075, .034], IRN, mirror="x")], at=[-.52, 3.045, .246])
    tablet = grp("Tablet", [box("stone", [0, 2.66, 0], [.36, .44, .19], C, round=.04), box("field", [0, 2.655, .11], [.24, .29, .07], "#767871", mode="sub"),
                            spl("t0", [(-.04, 2.75, .078, .01), (.01, 2.735, .078, .017), (.03, 2.69, .078, .008)], "#383b36"),
                            spl("t1", [(.035, 2.67, .078, .015), (-.035, 2.625, .078, .012), (.02, 2.57, .078, .016)], "#383b36")])
    seats = grp("Seat", [cyl("neck", [px(2.86), 2.85, 0], .22, .07, C2, round=.1)], mirror="x")
    chip = box("slab_chip", [1.55, .15, .40], [.36, .17, .30], "#aeb0a6", mode="sub", rotate=[22, 40, 8])
    def strand(k):
        pts = []
        for i in range(36):
            x = -1.08+2.16*i/35; y = 1.95+.15*(x/1.08)**2; t = 2*math.pi*(x/.3+k/2)
            pts.append([x, y+.016*math.cos(t), .016*math.sin(t), .022])
        return spl(f"strand{k}", pts, (STRAW, "#9c8a62")[k])
    def tuft(n, x, z, c):
        return grp(n, [grp("blades", [box("blade", [0, .09, 0], [.035, .19, .016], c, cone=.85, rotate=[24, 0, 0])], repeat=rad(7, .035))], at=[x, 0, z])
    rope_grass = [strand(0), strand(1), tuft("grass_a", -1.50, .38, "#7c8c48"), tuft("grass_b", -1.33, .47, "#8f9752"), tuft("grass_c", -.82, .36, "#7c8c48")]
    about = ("Stone shrine gate, aged. Mass: square slabs, drum footings, two entasis shafts leaning in with drum joints, a tie beam passing through them with wedges, two stacked upswept lintel courses with slanted ends, a stone tablet on the centre. "
             "Carved: a sunk dedication panel down one pillar. Wear: broken lintel and slab corners, a crack repaired with iron cramps, grass at one foot, a thin old straw rope.")
    return about, [L("Stone", [grp("Sides", [footing, pillar], mirror="x"), chip, box("panel_cut", [px(1.63), 1.63, .20], [.18, .88, .09], "#767871", mode="sub", rotate=[0, 0, 2.2]), panel, nuki, lower, upper, cramps, cramp2, tablet, seats]+rope_grass, .92)]


ALL = dict(stepping_stones=("garden", stepping_stones), gate_garden_wicket=("gates", gate_garden_wicket), gate_torii_myojin=("gates", gate_torii_myojin), gate_torii_stone=("gates", gate_torii_stone))
for i in sys.argv[1:] or ALL:
    cat, fn = ALL[i]; d = ROOT/"japanese/architecture"/cat/i
    n = max([int(p.stem[1:]) for p in (d/"candidates").glob("c*.json")], default=0)+1
    about, layers = fn()
    (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(d/"candidates"/f"c{n:02d}.json")
