"""Japanese set, batch C: pagoda, bell tower, fire watchtower.  python tools/designs/jp_C.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from sdfkit import _arc

VER, VER2, DTIM, ATIM, PTIM = "#b8432f", "#a03a29", "#5b3b28", "#8a6242", "#b58a5c"
PLA, TILE, TILE2, STN, STN2, DSTN = "#e6dfcd", "#6d7787", "#59626f", "#9a9c94", "#7d8079", "#5f635f"
BRZ, BRZ2, GOLD, IRON, STRAW = "#6f7f5f", "#5d6c50", "#c39a3c", "#3b3f45", "#d9bf7a"

def wedge(c):  # keeps |x| <= z
    s = 8.0*3; return box("hip_clip", [0, 0, s/math.sqrt(2)], [s, 40, s], c, mode="intersect", rotate=[0, 45, 0])

def yat(B, H, z):  # roof surface height above the eave at distance z from the ridge
    zc, yc, R = _arc(B, H, .06*math.hypot(B, H)); return yc-math.sqrt(R*R-(z-zc)**2)

def pyr(n, B, H, at, cut=None, pitch=.3, hip=.12):
    """Square tiled pyramid roof: one face repeated four times, four curved hip ridges."""
    sag = .06*math.hypot(B, H); zc, yc, R = _arc(B, H, sag); r2 = math.sqrt(2)
    face = slope("face", 2*B, B, H, TILE, TILE2, clip=[wedge(TILE)], mirror=None, pitch=pitch); face.pop("mirror")
    bar = grp("hip", [S("cylinder", "o", [0, yc, zc*r2], [2*(R+.03), hip*1.1, 2*(R+.03)*r2], TILE2, axis="x"), S("cylinder", "i", [0, yc, zc*r2], [2*(R-hip), hip+1, 2*(R-hip)*r2], TILE2, axis="x", mode="sub"),
                      box("extent", [0, H/2, B*r2/2], [1, H+4, B*r2], TILE2, mode="intersect"), box("upturn", [0, hip*.8+.07, B*r2-.14], [hip*1.15, hip, .5], TILE2, rotate=[-22, 0, 0]), cyl("hip_end", [0, hip*.8+.17, B*r2+.1], hip*.9, .12, TILE, axis="z", round=.1)], rotate=[0, 45, 0])
    face["children"] = [q for q in face["children"] if q["name"] != "roll_joints"]
    edge = [box("eave", [0, -.09, B-.07], [2*B-.6, .15, .13], TILE2), box("eave_lift", [B-.36, -.035, B-.07], [.74, .15, .132], TILE2, rotate=[0, 0, 9], mirror="x")]
    kids = [grp("Faces", [face, *edge], repeat=rad(4, 0)), grp("Hips", [bar], repeat=rad(4, 0))]
    if cut: kids.append(box("flat_top", [0, cut-10, 0], [30, 20, 30], TILE, mode="intersect"))
    return grp(n, kids, at=at)

def rafters(n, b, B, H, e, num, c, w=.09):
    """Rafter row under each of the four eaves, following the roof chord."""
    z0, z1 = b, B-.12; y0, y1 = yat(B, H, z0), yat(B, H, z1)
    dip = (y0+y1)/2-yat(B, H, (z0+z1)/2); y0, y1 = y0-dip-.09, y1-dip-.07
    a = math.degrees(math.atan2(y0-y1, z1-z0)); L_ = math.hypot(z1-z0, y0-y1); step = (2*B-.5)/(num-1)
    return grp(n, [grp("row", [box("rafter", [0, 0, 0], [w, .11, L_], c, rotate=[a, 0, 0])], at=[0, e+(y0+y1)/2, (z0+z1)/2], repeat=lin(num, 1, 1, step)),
                   wedge(c)], repeat=rad(4, 0))


def pagoda():
    wood, plaster, tile, metal, stone = [], [], [], [], []
    # podium
    stone += [box("Plinth_foot", [0, .07, 0], [4.9, .14, 4.9], DSTN, round=.05), box("Podium", [0, .35, 0], [4.6, .5, 4.6], STN),
              box("bed_joint", [0, 0, 0], [6, .76, 6], DSTN, mode="seam", blend=.035, chamfer=True),
              box("heads_x", [0, .35, 0], [.92, .8, 6], DSTN, mode="seam", blend=.035, chamfer=True, repeat=lin(3, 1, 1, 1.84)),
              box("heads_z", [0, .35, 0], [6, .8, .92], DSTN, mode="seam", blend=.035, chamfer=True, repeat=lin(1, 1, 3, 0, 0, 1.84)),
              box("Coping", [0, .69, 0], [4.9, .12, 4.9], DSTN, round=.12),
              grp("Steps", [box("step_low", [0, .12, 2.95], [1.7, .24, .5], STN2), box("step_mid", [0, .24, 2.65], [1.7, .48, .4], STN2), box("cheek", [.98, .24, 2.66], [.26, .48, .72], DSTN, round=.04, mirror="x"),
                            box("cheek_bevel", [.98, .52, 3.04], [.4, .34, .34], DSTN, mode="sub", rotate=[45, 0, 0], mirror="x")])]
    tiers = [  # floor y, half body, wall height, eave y, eave half, rise, cut above eave
        (.74, 1.50, 2.0, 3.07, 2.65, 1.35, .80),
        (3.85, 1.15, 1.55, 5.75, 2.25, 1.25, .80),
        (6.53, .85, 1.45, 8.33, 1.85, 1.50, None)]
    for i, (y, b, h, e, B, H, cut) in enumerate(tiers):
        T = f"T{i+1}_"; top = y+h; bay = 2*b/3; dw, dh = bay-.16, h*.74
        under = e+yat(B, H, b)-.06
        plaster.append(box(T+"wall", [0, (y+under)/2, 0], [2*b-.02, under-y, 2*b-.02], PLA))
        face = [cyl("posts", [0, (y+top)/2, b], .12 if i == 0 else .10, h, VER, repeat=lin(4, 1, 1, bay)),
                box("sill", [0, y+.09, b+.05], [2*b+.34, .18, .16], VER2), box("lintel", [0, y+dh+.10, b+.05], [2*b+.34, .13, .16], VER2), box("head", [0, top-.08, b+.04], [2*b+.42, .16, .18], VER),
                grp("door", [box("leaves", [0, y+dh/2+.06, b+.02], [dw, dh, .10], VER), box("parting", [0, y+dh/2+.06, b+.07], [.035, dh+.1, .06], DTIM, mode="sub"),
                             box("panels", [dw*.26, y+dh/2+.06, b+.07], [dw*.36, dh*.82, .09], VER2, mode="seam", blend=.03, mirror="x")]),
                grp("window", [box("frame", [0, y+dh*.62, b+.02], [bay-.22, dh*.5, .09], DTIM), box("hollow", [0, y+dh*.62, b+.07], [bay-.31, dh*.5-.1, .08], "#33261d", mode="sub"),
                               box("bar", [0, y+dh*.62, b+.045], [.035, dh*.5-.08, .045], ATIM, repeat=lin(4, 1, 1, (bay-.31)/4))], at=[bay, 0, 0], mirror="x"),
                # bracket sets on the four post heads
                grp("brackets", [box("daito", [0, top+.09, b+.04], [.24, .18, .26], VER, cone=0), box("arm_x", [0, top+.24, b+.08], [.56, .12, .14], VER2), box("arm_z", [0, top+.24, b+.18], [.12, .12, .46], VER2),
                                 box("blocks", [0, top+.35, b+.08], [.14, .10, .16], VER, repeat=lin(3, 1, 1, .21)), box("block_out", [0, top+.35, b+.36], [.14, .10, .14], VER)], repeat=lin(4, 1, 1, bay)),
                box("purlin", [0, top+.46, b+.10], [2*b+.5, .13, .16], VER), box("purlin_out", [0, top+.44, b+.38], [2*b+.7, .11, .13], VER2)]
        if i:  # upper storeys are seen from far below: leave off the finest cuts
            for p in face:
                if "children" in p: p["children"] = [q for q in p["children"] if q["name"] not in ("panels", "hollow", "block_out", "parting")]
            face = [q for q in face if q["name"] != "purlin_out"]
        wood.append(grp(T+"Faces", face, repeat=rad(4, 0)))
        wood.append(rafters(T+"Rafters", b, B, H, e, 13-2*i, DTIM))
        tile.append(pyr(T+"Roof", B, H, [0, e, 0], cut=cut))
        metal.append(grp(T+"WindBells", [box("cord", [B-.07, e-.16, B-.07], [.025, .2, .025], IRON), lathe("bell", [B-.07, e-.36, B-.07], [[.11, -.13], [.085, -.02], [.075, .08], [0, .13]], BRZ)], mirror="xz"))
        if i:
            d = b+.42
            wood += [box(T+"waist", [0, y-.3, 0], [2*b+.4, .48, 2*b+.4], DTIM), box(T+"deck", [0, y-.04, 0], [2*d+.1, .14, 2*d+.1], VER2),
                     grp(T+"Balcony", [box("rail_top", [0, y+.45, d], [2*d+.3, .09, .09], VER), box("rail_low", [0, y+.16, d], [2*d+.05, .07, .07], VER),
                                       box("balusters", [0, y+.23, d], [.08, .44, .08], VER, repeat=lin(5, 1, 1, d/2))], repeat=rad(4, 0))]
    # sorin: the bronze spire
    y0 = 8.33+1.50-.22
    metal += [box("roban", [0, y0+.17, 0], [.68, .3, .68], BRZ), box("roban_lip", [0, y0+.35, 0], [.8, .08, .8], GOLD),
              lathe("fukubachi", [0, y0+.52, 0], [[.3, -.14], [.27, 0], [.17, .1], [.08, .14]], BRZ),
              lathe("ukebana", [0, y0+.74, 0], [[.08, -.1], [.14, -.03], [.3, .06], [.27, .1]], GOLD),
              cyl("pole", [0, y0+1.5, 0], .06, 1.7, BRZ2),
              grp("rings", [cyl("rim", [0, 0, 0], .32, .08, BRZ, round=.2), cyl("bore", [0, 0, 0], .23, .3, BRZ, mode="sub"), box("spokes", [0, 0, 0], [.52, .04, .06], BRZ2, repeat=rad(2, 0)),
                            cyl("hub", [0, 0, 0], .1, .09, GOLD)], at=[0, y0+1.48, 0], repeat=lin(1, 9, 1, 0, .148)),
              grp("suien", [box("blade", [.14, 0, 0], [.26, .46, .05], GOLD), box("flame_cut", [.31, .09, 0], [.18, .18, .2], GOLD, mode="sub", rotate=[0, 0, 45], repeat=lin(1, 3, 1, 0, .15)),
                            box("flame_low", [.26, -.25, 0], [.25, .25, .2], GOLD, mode="sub", rotate=[0, 0, 45])], at=[0, y0+2.38, 0], repeat=rad(4, 0)),
              lathe("hoju", [0, y0+2.75, 0], [[.05, -.16], [.13, -.03], [.1, .07], [0, .16]], GOLD)]
    return ("Mass: stone podium, three square plaster cores diminishing upward. One face (posts, beams, door, lattice windows, brackets) repeated four times per storey; one rafter row and one tiled roof face likewise, clipped to 45 degrees. "
            "Upper storeys stand on balcony decks over the cut-off roof below. Sorin: roban, inverted bowl, lotus, pole with nine rings (one repeat), water flame, jewel.",
            [L("Wood", wood), L("Plaster", plaster, .9), L("Tile", tile, .7), L("Metal", metal, .4, 1), L("Stone", stone, .9)])


def shoro():
    # platform: battered fitted stone, paved coping, front steps
    stone = [box("Base", [0, .47, 0], [4.3, .94, 4.3], STN, cone=.1),
             grp("Joints", [box("bed", [0, .48, 2.1], [4.6, .035, .2], STN), box("h_low", [0, .24, 2.12], [.035, .48, .24], STN, repeat=lin(4, 1, 1, 1.02)), box("h_high", [0, .72, 2.08], [.035, .46, .24], STN, repeat=lin(3, 1, 1, 1.15))], mode="sub", repeat=rad(4, 0)),
             box("Coping", [0, .99, 0], [4.25, .16, 4.25], STN2, round=.05),
             box("paving_x", [0, 1.0, 0], [.85, .4, 6], DSTN, mode="seam", blend=.03, chamfer=True, repeat=lin(3, 1, 1, 1.7)),
             box("paving_z", [0, 1.0, 0], [6, .4, .85], DSTN, mode="seam", blend=.03, chamfer=True, repeat=lin(1, 1, 3, 0, 0, 1.7)),
             grp("Steps", [box("s1", [0, .13, 2.66], [1.5, .26, .46], STN2), box("s2", [0, .27, 2.4], [1.5, .54, .34], STN2), box("s3", [0, .40, 2.15], [1.5, .80, .34], STN2),
                           box("cheek", [.88, .30, 2.45], [.26, .60, .86], DSTN, mirror="x"), box("cheek_bevel", [.88, .72, 2.9], [.34, .56, .56], DSTN, mode="sub", rotate=[45, 0, 0], mirror="x")]),
             grp("Post_bases", [cyl("base", [1.5, 1.14, 1.5], .34, .18, DSTN, round=.2)], mirror="xz")]
    y0, y1 = 1.1, 4.85; a0, a1 = 1.5, 1.18
    half = lambda y: a0+(a1-a0)*(y-y0)/(y1-y0)
    wood = [{"name": "Posts", "brush": "cylinder", "from": [a0, y0, a0], "to": [a1, y1, a1], "radius": .2, "color": ATIM, "round": 0, "blend": 0, "mirror": "xz"},
            grp("Kerb_rail", [box("post", [1.97, 1.32, 0], [.13, .52, .13], DTIM, repeat=lin(1, 1, 4, 0, 0, 1.25)), box("top", [1.97, 1.55, 0], [.1, .09, 4.0], ATIM), box("mid", [1.97, 1.3, 0], [.07, .07, 3.85], ATIM)], mirror="x")]
    for nm, y, th, over in (("tie_low", 1.95, .2, .34), ("tie_high", 4.22, .26, .38)):
        a = half(y)
        wood.append(grp(nm, [box("beam_x", [0, y, a], [2*(a+over), th, .15], DTIM, mirror="z"), box("beam_z", [a, y+th*.45, 0], [.15, th, 2*(a+over)], DTIM, mirror="x"),
                             box("wedge_x", [a+.27, y+th/2+.03, a], [.08, .12, .09], PTIM, mirror="xz"), box("wedge_z", [a, y+th*.95+.03, a+.27], [.09, .12, .08], PTIM, mirror="xz")]))
    a = a1
    W, D, H, E, sag = 3.8, 2.0, 1.45, 5.0, .34
    zc, yc, R = _arc(D, H, sag); yc += E; ry = lambda z: yc-math.sqrt(R*R-(z-zc)**2)
    over_roof = lambda c, d: cyl("over_roof", [0, yc, zc], R+d, 1.0, c, axis="x", mode="sub", mirror="z")
    wood += [grp("Head_frame", [box("plate_x", [0, 4.84, a], [2*a+.9, .22, .34], ATIM, mirror="z"), box("plate_z", [a, 5.0, 0], [.30, .20, 2*a+1.0], ATIM, mirror="x")]),
             box("Bell_beam", [0, 4.74, 0], [2*a+.2, .26, .28], DTIM),
             grp("Brackets", [box("seat", [a, 4.52, a], [.5, .18, .5], PTIM, round=.05), box("arm_x", [a, 4.66, a], [.95, .13, .2], PTIM), box("arm_z", [a, 4.66, a], [.2, .13, .95], PTIM),
                              box("block_x", [a+.4, 4.76, a], [.16, .1, .24], ATIM), box("block_z", [a, 4.76, a+.4], [.24, .1, .16], ATIM)], mirror="xz"),
             # gable truss: tie, king post, braces, boards, all trimmed to the curved roof by one cut
             grp("Gable", [grp("truss", [box("tie", [0, 5.16, 0], [.18, .2, 2.6], DTIM), box("king", [0, 5.75, 0], [.16, 1.2, .18], DTIM), box("brace", [0, 5.56, .45], [.13, .13, 1.0], DTIM, rotate=[36, 0, 0], mirror="z"),
                                        box("boards", [-.07, 5.75, 0], [.07, 1.4, 2.6], PTIM), box("board_grooves", [-.03, 5.75, 0], [.05, 1.5, .025], DTIM, mode="sub", repeat=lin(1, 1, 7, 0, 0, .3)),
                                        over_roof(PTIM, .03)], at=[1.45, 0, 0])], mirror="x"),
             box("Ridge_beam", [0, E+H-.33, 0], [W-.3, .18, .18], DTIM),
             grp("Bargeboards", [grp("barge", [cyl("o", [0, yc, zc], R+.27, .1, DTIM, axis="x"), cyl("i", [0, yc, zc], R+.03, .5, DTIM, axis="x", mode="sub"),
                                               box("extent", [0, E+H/2, D/2], [1, H+2, D], DTIM, mode="intersect")], mirror="z"),
                                  grp("gegyo", [box("plate", [.07, E+H-.46, 0], [.1, .55, .46], PTIM), cyl("scallop", [.07, E+H-.72, .24], .17, .4, PTIM, axis="x", mode="sub", mirror="z"),
                                                S("polygon", "rosette", [.14, E+H-.36, 0], [.2, .07, .2], DTIM, axis="x", points=6)])], at=[W/2-.02, 0, 0], mirror="x")]
    rz0, rz1 = 1.0, D-.14; ra = math.degrees(math.atan2(ry(rz0)-ry(rz1), rz1-rz0))
    wood.append(grp("Rafters", [grp("r", [box("rafter", [0, 0, 0], [.1, .12, math.hypot(rz1-rz0, ry(rz0)-ry(rz1))], DTIM, rotate=[ra, 0, 0])], at=[0, ry((rz0+rz1)/2)-.17, (rz0+rz1)/2], repeat=lin(10, 1, 1, .38))], mirror="z"))
    tile = [gable_roof("Roof", W, D, H, TILE, TILE2, at=(0, E, 0), pitch=.29, ridge=.18, sag=sag, clip=[box("below_ridge", [0, H/2, D/2], [W+1, H+.6, D+1], TILE, mode="intersect")])]
    # bonsho, 15% up, pale aged bronze
    by, k = 3.2, 1.15
    B1, B2, B3, DARK = "#93a88a", "#758d70", "#b7b27a", "#4d5c49"
    Y = lambda v: by+v*k
    metal = [grp("Bonsho", [lathe("body", [0, by, 0], [[r*k, h*k] for r, h in [[.60, -.68], [.56, -.56], [.52, -.2], [.50, .25], [.44, .48], [.30, .62], [0, .68]]], B1),
                            cyl("mouth", [0, Y(-.55), 0], .47*k, .5*k, DARK, mode="sub"),
                            ring("lip", Y(-.66), Y(-.54), .65*k, .5*k, B2), ring("band_low", Y(-.35), Y(-.27), .585*k, .45*k, B3), ring("band_mid", Y(.04), Y(.11), .565*k, .45*k, B2), ring("band_high", Y(.39), Y(.46), .525*k, .4*k, B2),
                            grp("straps", [box("strap", [0, Y(.05), .51*k], [.09, .82*k, .08], B2)], repeat=rad(4, 0)),
                            grp("nipples", [ball("knob", [0, Y(.25), .495*k], .095, B3, repeat=lin(3, 3, 1, .15, .11))], repeat=rad(4, 0)),
                            grp("strike", [cyl("lotus", [.535*k, Y(-.14), 0], .2, .09, B3, axis="x", round=.2), ball("petals", [.535*k+.04, Y(-.14), 0], [.06, .1, .1], B2, repeat=rad(8, .135, "x")), ball("seed", [.535*k+.055, Y(-.14), 0], [.08, .15, .15], DARK)], mirror="x")]),
             grp("Ryuzu", [{"name": "loop", "preset": "torus", "at": [0, Y(.68)+.14, 0], "major": .14, "minor": .05, "axis": "z", "color": B2},
                           grp("dragon_head", [box("skull", [.2, Y(.68)+.05, 0], [.2, .13, .17], B2, round=.3), box("jaw", [.3, Y(.68)+.04, 0], [.12, .035, .2], DARK, mode="sub"), box("crest", [.16, Y(.68)+.13, 0], [.07, .12, .08], B2, rotate=[0, 0, 30])], mirror="x")]),
             box("hanger", [0, 4.56, 0], [.09, .3, .09], IRON), box("strap_iron", [0, 4.74, 0], [.14, .30, .32], IRON)]
    ly = Y(-.14)
    wood += [grp("Shumoku", [cyl("log", [1.38, ly, 0], .14, 1.35, PTIM, axis="x", round=.1), box("groove", [1.38, ly, 0], [.04, .5, .5], ATIM, mode="sub", repeat=lin(2, 1, 1, .5))]),
             box("Log_beam", [.3, 4.45, 0], [3.2, .16, .34], DTIM)]
    metal += [grp("Log_ropes", [box("ropes", [1.38, (ly+4.45)/2, .13], [.045, 4.45-ly, .045], "#8d7a48", repeat=lin(2, 1, 1, .9), mirror="z"),
                                grp("bands", [cyl("b", [0, 0, 0], .165, .08, IRON, axis="x")], at=[1.38, ly, 0], repeat=lin(2, 1, 1, .9)),
                                cyl("shoe", [.74, ly, 0], .155, .1, IRON, axis="x", round=.15)])]
    return ("Mass: battered stone platform with paving seams and a low rail on two sides, four splayed round posts (one, mirrored) with bracket blocks, tie beams passing through them. Curved gable tile roof, curved bargeboards and gegyo. "
            "Bonsho: lathe with hollow mouth, raised bands, boss knobs, lotus strike discs, dragon-head hanger. Striking log on four cords with iron bands.",
            [L("Wood", wood), L("Tile", tile, .7), L("Metal", metal, .4, 1), L("Stone", stone, .9)])


def hinomi():
    y0, y1, a0, a1 = .25, 7.2, 1.55, .80
    half = lambda y: a0+(a1-a0)*(y-y0)/(y1-y0)
    beam = lambda n, p, q, r, c: {"name": n, "brush": "cylinder", "from": p, "to": q, "radius": r, "color": c, "round": 0, "blend": 0}
    stone = [grp("Footings", [box("stone", [a0, .2, a0], [.9, .4, .9], STN, cone=.2, round=.08), box("chip", [a0+.46, .4, a0+.42], [.36, .3, .36], STN, mode="sub", rotate=[20, 45, 30]), box("pad", [a0, .06, a0], [1.05, .14, 1.0], DSTN, round=.1)], mirror="xz")]
    wood = [dict(beam("Posts", [a0, y0, a0], [a1, y1, a1], .182, ATIM), mirror="xz")]
    face = []
    ys = [.45, 2.75, 4.85, 6.85]
    for i, y in enumerate(ys):
        a = half(y); face.append(box(f"girt{i}", [0, y, a], [2*a+.62, .17 if i else .24, .15 if i else .22], DTIM))
    for i, (p, q) in enumerate(zip(ys, ys[1:])):
        a, b = half(p), half(q); cy, cz = p+(q-p)*a/(a+b), a+(b-a)*a/(a+b)
        face += [beam(f"brace_a{i}", [-a, p, a-.03], [b, q, b-.03], .082, PTIM), beam(f"brace_b{i}", [a, p, a+.03], [-b, q, b+.03], .082, PTIM),
                 box(f"cross_block{i}", [0, cy, cz+.08], [.24, .24, .1], DTIM, rotate=[0, 0, 45]), cyl(f"peg{i}", [0, cy, cz+.16], .045, .12, ATIM, axis="z")]
    wood.append(grp("Braced_faces", face, repeat=rad(4, 0)))
    # ladder up the front, through the deck hatch, tied back to the girts
    lz0, lz1, ly1 = 2.1, .98, 7.85; la = math.degrees(math.atan2(lz0-lz1, ly1)); LL = math.hypot(ly1, lz0-lz1)
    lz = lambda y: lz0-(lz0-lz1)*y/ly1
    wood.append(grp("Ladder", [box("stile", [.29, LL/2, 0], [.13, LL, .15], DTIM, mirror="x"), box("rung", [0, LL/2, 0], [.58, .08, .08], PTIM, repeat=lin(1, 20, 1, 0, .375))], at=[0, 0, lz0], rotate=[-la, 0, 0]))
    wood += [box(f"tie{i}", [.29, y, (half(y)+lz(y))/2], [.09, .11, lz(y)-half(y)+.08], DTIM, mirror="x") for i, y in enumerate(ys[1:])]
    # boarded skirt on the right side, following the lean of the posts
    wood.append(grp("Skirt", [box("boards", [0, 1.45, 0], [.08, 2.1, 2.7], ATIM), box("board_gaps", [.05, 1.45, 0], [.05, 2.3, .03], DTIM, mode="sub", repeat=lin(1, 1, 9, 0, 0, .3)),
                              box("batten", [.06, 1.45, 0], [.07, .12, 2.75], DTIM, repeat=lin(1, 2, 1, 0, 1.3)), box("drip", [.07, 2.56, 0], [.24, .08, 2.85], DTIM, rotate=[0, 0, -25])],
                    at=[half(.25)+.02, 0, 0], rotate=[0, 0, math.degrees(math.atan2(a0-a1, y1-y0))]))
    D = 1.3; Y = 7.36
    wood += [grp("Joists", [box("joist", [0, Y-.22, a1], [3.0, .18, .16], DTIM)], repeat=rad(4, 0)),
             grp("Knees", [box("knee", [.5, 6.85, 1.02], [.1, .1, .75], ATIM, rotate=[-42, 0, 0], mirror="x")], repeat=rad(4, 0)),
             grp("Deck", [box("planks", [0, Y-.06, 0], [2*D, .14, 2*D], PTIM), box("plank_gaps", [0, Y+.02, 0], [.025, .06, 2*D+.1], ATIM, mode="sub", repeat=lin(9, 1, 1, .27)), box("hatch", [0, Y, .92], [.82, .4, .6], DTIM, mode="sub")]),
             box("Hatch_lid", [0, Y+.26, .55], [.8, .6, .07], ATIM, rotate=[-14, 0, 0]),
             grp("Railing", [box("rail_top", [0, Y+.8, D-.08], [2*D+.2, .1, .1], DTIM), box("rail_mid", [0, Y+.46, D-.08], [2*D-.1, .07, .07], DTIM), box("kick", [0, Y+.1, D-.08], [2*D-.1, .12, .08], DTIM),
                             box("baluster", [0, Y+.4, D-.08], [.09, .8, .09], ATIM, repeat=lin(5, 1, 1, (2*D-.2)/4))], repeat=rad(4, 0)),
             box("Roof_posts", [a1-.02, (7.3+9.78)/2, a1-.02], [.2, 9.78-7.3, .2], ATIM, mirror="xz"),
             grp("Head", [box("head", [0, 9.63, a1-.02], [2*a1+.55, .18, .16], DTIM), box("head_low", [0, 9.36, a1-.02], [2*a1+.3, .09, .08], DTIM)], repeat=rad(4, 0)),
             box("Bell_beam", [0, 9.63, 0], [.18, .18, 1.7], DTIM)]
    E, B, H = 9.70, 1.6, 1.0
    wood.append(rafters("Rafters", .7, B, H, E, 9, DTIM, w=.08))
    tile = [pyr("Roof", B, H, [0, E, 0], pitch=.27, hip=.1), box("Cap", [0, E+H+.05, 0], [.42, .18, .42], TILE2), lathe("Jewel", [0, E+H+.29, 0], [[.08, -.18], [.18, -.02], [.14, .1], [0, .2]], TILE)]
    by, k = 8.8, 1.25
    Y_ = lambda v: by+v*k
    metal = [grp("Bell", [lathe("body", [0, by, 0], [[r*k, h*k] for r, h in [[.34, -.40], [.31, -.30], [.29, .02], [.26, .22], [.16, .33], [0, .36]]], "#93a88a"), cyl("mouth", [0, Y_(-.3), 0], .26*k, .36*k, "#4d5c49", mode="sub"),
                          ring("lip", Y_(-.40), Y_(-.32), .375*k, .28*k, BRZ2), ring("band", Y_(-.02), Y_(.03), .315*k, .25*k, GOLD), ring("band2", Y_(.17), Y_(.21), .295*k, .22*k, BRZ2),
                          cyl("strike", [0, Y_(-.2), .29*k], .1, .07, GOLD, axis="z", round=.2)]),
             {"name": "loop", "preset": "torus", "at": [0, Y_(.36)+.07, 0], "major": .1, "minor": .04, "axis": "z", "color": BRZ2},
             box("hanger", [0, (Y_(.36)+.14+9.58)/2, 0], [.07, 9.58-Y_(.36)-.12, .07], IRON),
             grp("Deck_straps", [box("s", [D-.02, Y-.06, D-.02], [.12, .18, .12], IRON)], mirror="xz")]
    wood += [grp("Mallet", [box("head", [0, 0, 0], [.16, .16, .36], PTIM), box("cord", [0, .49, 0], [.035, .9, .035], "#d9bf7a")], at=[.02, 8.62, .66]),
             box("Mallet_beam", [0, 9.45, .66], [2*a1, .1, .1], DTIM)]
    return ("Mass: four inward-leaning round posts (one, mirrored) on foundation stones. One face of girts and crossed braces repeated four times. Ladder leaning on the front. Plank deck on projecting joists with knee braces and railing, "
            "four short posts carrying a small tiled pyramid roof; bronze bell hung from a beam under it, mallet beside.",
            [L("Wood", wood), L("Tile", tile, .7), L("Metal", metal, .4, 1), L("Stone", stone, .9)])


IDS = {"pagoda_three_storey": pagoda, "belltower_shoro": shoro, "tower_hinomi": hinomi}
def write(ids):
    for i in ids:
        d = ROOT/"japanese/architecture/buildings"/i/"candidates"; d.mkdir(exist_ok=True)
        p = d/"c02.json"; about, layers = IDS[i]()
        json.dump({"about": about, "layers": layers}, open(p, "w", newline="\n"), indent=1); print(p)
if __name__ == "__main__": write(sys.argv[1:] or IDS)
