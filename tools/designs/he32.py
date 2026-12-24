"""HE32 showpieces: Norse mead hall, boathouse, Odin on his high seat, Thor with his goats; Celtic beast lintel and horse head corbel.
Usage: python tools/designs/he32.py [type ...]   (writes candidates/cNN.json; NUM holds the numbers)
`barge_carved` gable boards with a ring chain, `raven` a carved perching raven, `goat` a harnessed goat, `carved_face` a bearded wooden face on a Person,
`strand` tapering relief strands clipped flat, `gridscoops` rows of adze scoops on a flat face."""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from he31 import *
from he31 import leaves
import people as pp
from people import Person, Tube, V, unit as un, basis, put as place_
from beasts import Head, foreleg, hindleg, trunk, back, muscle, lock as fur
import sh06
from he01 import rot
WOODM = {"material": "oak", "finish": ["carved"]}


# ================================================================ mead hall
def barge_carved(n, sl, a, H, y0, x, w=.40, m=7, t=.10):
    """Carved gable board on the ridge-along-z frame at z = x: one side, mirrored. sl slope length, a its angle."""
    ln = sl*1.10
    pl = ribbons("plait", chain(m, lambda s, q: (.42+(sl*.90-.42)*q, -.115+s*.105), .026, a=.80, rings=[i for i in range(1, m) if i % 2], ring=.66), lambda u, v, h: (u, v, t/2+.004+h), WL, [box("planed", [sl/2, -.1, t/2+.030-.2], [9, 9, .4], WL)], gap=.32)
    return grp(n, [grp("turn", [box("board", [ln/2, -.115, 0], [ln, w, t], WD), box("cap", [ln/2, .115, 0], [ln+.04, .075, t+.12], WL, bevel=.015), box("lip", [ln/2, -.295, .02], [ln, .05, t+.04], W, bevel=.012), pl], at=[0, y0+H, x], rotate=[0, 0, -a]),
                   box("half", [5, y0+H/2, x], [10, 2*H+4, 1], W, mode="intersect")], mirror="x")


def hall_mead():
    wood, tile, stone = [], [], []; rng = random.Random(32); J2 = lambda b=.024: dict(mode="seam", blend=b)
    LX, WZ, Y0, YW, E, H, YE = 4.25, 2.35, .36, 2.80, 3.02, 3.75, 2.02; RX = 4.72
    a = math.degrees(math.atan2(H, E)); sl = math.hypot(E, H); turned = lambda x: grp("along", x, rotate=[0, 90, 0])
    PX, ZF, ZP = 1.18, 3.42, 4.18; hw, sp = .72, 1.92                                  # porch half width, door plane, post line; door half width, spring
    door = lambda g, d, c, z=0, **k: archshape("doorway", hw+g, Y0-.02, sp, d, c, z, **k)
    # hall: a boarded box, hollow inside, the doorway cut through it
    wood.append(grp("hall", [box("walls", [0, (Y0+YW)/2, 0], [2*LX, YW-Y0, 2*WZ], W), box("planks", [0, 1.5, 0], [.012, 4, 20], G, repeat=lin(33, 1, 1, .25), **J2()), box("planks_side", [0, 1.5, 0], [20, 4, .012], G, repeat=lin(1, 1, 17, 0, 0, .27), **J2()),
                             box("room", [0, 2, 0], [2*LX-.36, 4, 2*WZ-.36], WD, mode="sub"), box("way", [0, 1.4, 2.4], [1.7, 2.3, 1], WD, mode="sub"), *[box(f"light{i}", [x, 1.72, 0], [.46, .42, 20], "#231711", mode="sub", mirror="x") for i, x in enumerate((1.98, 3.42))]]))
    tri = [poly("t", [(-WZ, 0), (WZ, 0), (0, WZ*H/E)], .18, WD), box("planks", [0, 1, 0], [.012, 7, 1], G, repeat=lin(17, 1, 1, .27), **J2(.026)), poly("smoke_eye", [(-.34, 2.02), (.34, 2.02), (0, 2.46)], 1, "#231711", mode="sub")]
    th = np.linspace(.2, 2*math.pi+.2, 61); knot = [((.40+.15*math.cos(3*(q-math.pi/2)))*math.cos(q), 1.18+(.40+.15*math.cos(3*(q-math.pi/2)))*math.sin(q), .046) for q in th]; knot[-1] = knot[0]
    rg = [(.40*math.cos(q), 1.18+.40*math.sin(q), .038) for q in np.linspace(.35, 2*math.pi+.35, 31)]; rg[-1] = rg[0]
    gab = [grp("tri", tri), box("tie", [0, .06, .09], [2*WZ+.24, .22, .20], WL, bevel=.025), box("collar", [0, 1.92, .10], [1.02, .14, .16], WL, bevel=.02), box("king", [0, .33, .10], [.17, .46, .13], WL, bevel=.02), *[box(f"stud{i}", [x, h/2, .10], [.15, h, .12], WL, bevel=.02, mirror="x") for i, (x, h) in enumerate(((1.45, .98), (.80, 1.72)))],
           ribbons("knot", [knot, rg], lambda u, v, h: (u, v, .10+h), WL, [box("planed", [0, 1, -.27], [9, 9, .8], WL)], gap=.28)]
    wood.append(grp("gables", [grp("turned", gab, at=[LX-.02, YW-.02, 0], rotate=[0, 90, 0])], mirror="x"))
    fr = [cyl("corner", [LX, (Y0+YW)/2, WZ], .16, YW-Y0, WL), *[box(f"stud{i}", [x, (Y0+YW)/2, WZ+.03], [.17, YW-Y0, .14], WL, bevel=.02) for i, x in enumerate((1.32, 2.68))], *[box(f"end_stud{i}", [LX+.03, (Y0+YW)/2, z], [.14, YW-Y0, .17], WL, bevel=.02) for i, z in enumerate((1.36,))],
          box("sill", [2.75, Y0+.10, WZ+.05], [3.1, .20, .16], WD, bevel=.02), box("sill_end", [LX+.05, Y0+.10, 1.2], [.16, .20, 2.4], WD, bevel=.02), box("rail", [2.75, 1.32, WZ+.04], [2.9, .13, .12], WL, bevel=.02), box("rail_end", [LX+.04, 1.32, 1.2], [.12, .13, 2.3], WL, bevel=.02), box("head", [2.75, 2.06, WZ+.04], [2.9, .11, .12], WL, bevel=.02),
          *[grp(f"shutter{i}", [box("leaf", [0, 0, 0], [.25, .50, .05], WD), box("joint", [0, 0, 0], [.012, 1, 1], G, **J2(.014)), box("bar", [0, .13, .03], [.25, .05, .03], WL), box("bar2", [0, -.13, .03], [.25, .05, .03], WL)], at=[x, 1.70, WZ+.03]) for i, x in enumerate((1.62, 2.34, 3.06, 3.79))]]
    wood.append(grp("frame", fr, mirror="xz"))
    # roof posts stand inside, two rows
    wood.append(grp("aisle", [cyl("post", [0, 2.0, 0], .13, 3.5, WL, repeat=lin(4, 1, 1, 2.1)), box("plate", [0, 3.66, 0], [2*LX, .20, .20], W)], at=[0, 0, 1.25], mirror="z"))
    # great roof
    r = gable_roof("roof", E, H, YE, -RX, RX, barge=(False, False), crest=False, p=.34, w=.31, t=.065); tile.append(turned(r[0])); wood.append(turned(r[1]))
    wood += [turned([grp("barges", [barge_carved("barge", sl, a, H, YE, RX)], mirror="z")]), turned([grp("dragons", [dragon("head", [0, YE+H+.03, RX-.08], 1.18)], mirror="z")]), turned([box("ridge_cap", [0, YE+H+.18, 0], [.26, .07, 2*RX-.3], WL, bevel=.02)])]
    # porch: boarded passage, arched door, open bay on two carved posts
    over = box("above_roof", R(np.array([0, YE, E])+np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])*9.98), [20, 20, 20], W, mode="intersect", rotate=[a, 0, 0]); pe, ph, py = 1.58, 1.80, 2.46
    q = gable_roof("porch_roof", pe, ph, py, 1.0, ZP+.40, barge=(False, False), crest=False, p=.27, w=.27); tile.append(grp("porch_tiles", [*q[0], over])); wood.append(grp("porch_ridge", [*q[1], over]))
    psl = math.hypot(pe, ph); pa = math.degrees(math.atan2(ph, pe))
    wood += [barge_carved("porch_barge", psl, pa, ph, py, ZP+.40, .34, 4, .09), dragon("porch_dragon", [0, py+ph+.02, ZP+.34], .80),
             grp("porch", [box("walls", [0, (Y0+2.92)/2, (2.2+ZF)/2], [2*PX, 2.92-Y0, ZF-2.2], W), box("planks", [0, 1.5, 0], [.012, 4, 20], G, repeat=lin(9, 1, 1, .25), **J2()), box("planks_side", [0, 1.5, 2.95], [20, 4, .012], G, repeat=lin(1, 1, 5, 0, 0, .25), **J2()), box("room", [0, 1.4, 2.4], [2*PX-.32, 2.3, 1.68], WD, mode="sub"), door(0, 3, WD, 3.4, mode="sub")]),
             grp("porch_gable", [poly("t", [(-pe+.22, 0), (pe-.22, 0), (0, ph-.27)], .14, WD), box("planks", [0, 1, 0], [.012, 4, 1], G, repeat=lin(9, 1, 1, .24), **J2(.022)), cyl("arch", [0, -.02, 0], .62, 1, WD, axis="z", mode="sub")], at=[0, 2.78, ZP]),
             grp("arch_trim", [cyl("o", [0, 2.76, ZP+.02], .72, .20, WL, axis="z"), cyl("i", [0, 2.76, ZP], .60, 1, WL, axis="z", mode="sub"), box("up", [0, 2.76+1, ZP], [4, 2, 2], WL, mode="intersect")]),
             grp("bosses", [curl_disc("boss", .15, WL, .10, 1.5, 90)], at=[0, 3.70, ZP+.09]),
             box("porch_beam", [0, 2.70, ZP], [2*PX+.62, .20, .22], WL, bevel=.03), grp("side_beam", [box("b", [PX+.02, 2.70, 3.6], [.18, .20, 1.5], WL, bevel=.03)], mirror="x"),
             grp("posts", [lathe("post", [PX+.02, 0, ZP], [[.17, .26], [.17, .52], [.13, .58], [.165, .68], [.135, .80], [.150, 1.15], [.150, 1.55], [.130, 1.96], [.165, 2.06], [.13, 2.16], [.175, 2.34], [.19, 2.62]], WL), grp("flutes", [box("f", [0, 1.38, 0], [.035, .98, .035], DK, repeat=rad(8, .148))], at=[PX+.02, 0, ZP], mode="sub"), pp_brace(PX+.02, ZP)], mirror="x")]
    jamb = ribbons("jamb", chain(5, lambda s, t: (hw+.205+s*.105, Y0+.12+(sp-Y0-.05)*t), .025, a=.80, rings=[1, 2, 3, 4], ring=.60), lambda u, v, h: (u, v, ZF+.085+h), WL, [box("planed", [0, 0, ZF+.115-.4], [9, 9, .8], WL)], gap=.32)
    wood += [grp("case", [box("jamb", [hw+.205, (Y0+sp)/2+.08, ZF+.03], [.35, sp-Y0+.16, .12], WD), jamb], mirror="x"), grp("arch_band", [door(.24, .15, WL, ZF+.05), door(0, 1, WL, ZF, mode="sub"), box("up", [0, sp+1.0, ZF], [4, 2.0, 2], WL, mode="intersect"), grp("line", [door(.15, .05, DK, ZF+.13), door(.10, 1, DK, ZF, mode="sub")], mode="sub")])]
    layers, mats, parts = leaves(hw-.02, sp+hw-.05-Y0, Y0+.02, ZF-.09, arch=(sp, hw-.025), n=3)
    # a small gabled closet on the +x end
    c0, c1, cw, ch = LX, 5.28, .86, 1.90; q = gable_roof("closet_roof", 1.14, .92, 1.84, c0-.02, c1+.24, barge=(False, True), crest=False, p=.23, w=.25)
    tile.append(turned(q[0])); wood += [turned(q[1]), grp("closet", [box("walls", [(c0+c1)/2, (Y0+2.05)/2, 0], [c1-c0, 2.05-Y0, 2*cw], W), box("planks", [4.8, 1.4, 0], [.012, 4, 9], G, repeat=lin(4, 1, 1, .25), **J2()), box("planks_end", [5, 1.4, 0], [9, 4, .012], G, repeat=lin(1, 1, 6, 0, 0, .27), **J2())]), turned([grp("closet_gable", [poly("t", [(-cw, 0), (cw, 0), (0, .72)], .14, WD)], at=[0, 2.02, c1-.06])]),
             cyl("closet_post", [c1, (Y0+2.05)/2, cw], .085, 2.05-Y0, WL, mirror="z"), box("closet_sill", [c1+.02, Y0+.08, 0], [.14, .16, 2*cw+.1], WD, bevel=.02), out_("closet_window", [slit("w", .26, .34)], 90, c1+.01, at=(0, 1.42, 0))]
    # footing: long squared stones, the floor inside is their fill
    stone += [box("floor", [0, .17, 0], [2*LX+.02, .36, 2*WZ+.02], ST_D), box("porch_floor", [0, .15, 3.2], [2*PX+.1, .32, 2.3], ST_D), box("closet_floor", [4.7, .16, 0], [1.2, .33, 2*cw], ST_D),
              grp("front_back", stones("f", .0, LX+.16, WZ+.05, 0, 2, .175, rng, depth=.24, w=(.42, .78), skip=((-1, 1.1, 9),)), mirror="xz"), grp("ends", stones("e", .0, WZ+.02, LX+.05, 0, 2, .175, rng, depth=.24, w=(.42, .78), face="x"), mirror="xz"),
              grp("porch_side", stones("p", 2.5, ZP+.20, PX+.06, 0, 2, .165, rng, depth=.24, w=(.42, .70), face="x"), mirror="x"), *stones("pf", -PX-.16, PX+.16, ZP+.18, 0, 2, .165, rng, depth=.22, w=(.45, .75)), *stones("cl", -cw-.1, cw+.1, c1+.04, 0, 2, .17, rng, depth=.22, w=(.4, .7), face="x"), grp("cs", stones("cs", LX+.1, c1+.1, cw+.03, 0, 2, .17, rng, depth=.2, w=(.4, .6)), mirror="z"),
              box("step", [.04, .09, ZP+.52], [1.9, .18, .50], ST, round=.14), box("post_pad", [PX+.02, .30, ZP], [.46, .14, .46], ST_L, round=.15, mirror="x")]
    zc = -.75; sh = lambda l: [grp("mead_hall", l, at=[-.25, 0, zc])]
    for l in layers: l["shapes"] = sh(l["shapes"])
    for p in parts.values(): p["pivot"] = R(np.array(p["pivot"])+[-.25, 0, zc])
    about = ("A chieftain's hall. Mass: a long boarded box on a stone footing under one very high shingled roof, with a gabled porch in the middle of the long side and a small closet on the right end. Cut: the room is hollowed and empty but for two rows of roof posts, the arched double door, lights, a smoke eye in each gable. Repeats: boards as seams, shingles, posts, studs mirrored both ways. "
             "Added: gable boards with a carved ring chain, a trefoil knot in each gable, plaited door jambs, two fluted porch posts, dragon heads on both ridge ends and the porch, shutters. Two plank door leaves have layers of their own.")
    return about, tags("hall", ["mead hall", "great hall", "viking hall", "longhouse", "chieftain's hall", "feast hall"], "ground", {"Wood": OAKC, "Shingles": {"material": "lumber", "condition": ["weathered"]}, "Stone": STN, **mats}, style=["dragon"], setting=["town", "castle"], parts=parts,
                       sockets={"smoke": {"for": "smoke", "at": R([LX+.05-.25, YW+2.16, zc]), "dir": [1, 0, 0], "size": .4}, "smoke_left": {"for": "smoke", "at": R([-LX-.05-.25, YW+2.16, zc]), "dir": [-1, 0, 0], "size": .4}}), \
        [L("Wood", sh(wood), .75), L("Shingles", sh(tile), .85), L("Stone", sh(stone), .9), *layers]
def pp_brace(x, z):
    """Curved knee brace from a porch post in to the beam."""
    return grp("brace", [cyl("o", [x-.56, 2.10, z], .56, .13, WL, axis="z"), cyl("i", [x-.62, 2.04, z], .50, 1, WL, axis="z", mode="sub"), box("q", [x-.24, 2.36, z], [.48, .52, 1], WL, mode="intersect")])


# ================================================================ boathouse
def boathouse_naust():
    rng = random.Random(7); TU, TU_L, TU_D, BK = "#6a7a40", "#76874a", "#5d6d38", "#4c3a26"
    XW, HWL, Z1, E, H, YE, ZR = 2.05, 1.02, 3.05, 2.86, 2.30, 1.80, 3.42; a = math.degrees(math.atan2(H, E)); sl = math.hypot(E, H); top = YE+H
    yr = lambda x: YE+H*(1-abs(x)/E)
    # dry stone walls, two faces of through-coursed stones and a fill
    stone = [grp("walls", [box("fill", [XW, .46, 0], [.42, .88, 2*Z1-.2], ST_D), *stones("out", -Z1, Z1, XW+.17, 0, 3, .34, rng, depth=.34, w=(.46, .86), face="x"), *stones("in", -Z1, Z1, XW-.17, 0, 3, .34, rng, depth=.34, w=(.46, .86), face="x")], mirror="x"),
             box("fill_back", [0, .46, -Z1+.27], [2*XW, .88, .36], ST_D), *stones("back", -XW-.1, XW+.1, -Z1+.13, 0, 3, .34, rng, depth=.34, w=(.5, .9)), *stones("back_in", -XW+.3, XW-.3, -Z1+.42, 0, 3, .34, rng, depth=.30, w=(.6, 1.0))]
    # frames: posts on the walls, wall plates, tie beams, king posts, rafters
    zs = [2.80-1.40*i for i in range(5)]; Yp = yr(XW)-.22
    post = [box("pad", [XW, 1.03, 0], [.36, .08, .36], WD, bevel=.02), cyl("post", [XW, (1.02+Yp)/2, 0], .115, Yp-1.0, WL), cyl("collar", [XW, Yp-.18, 0], .145, .10, W, round=.3),
            spl("brace_long", [(XW, 1.55, .06, .062), (XW, 1.80, .20, .060), (XW, Yp-.02, .46, .062)], W, mirror="z")]
    fr = [grp("posts", [grp("p", post, repeat=lin(1, 1, 5, 0, 0, 1.40))], mirror="x"), box("plate", [XW, Yp+.02, 0], [.22, .20, 2*ZR-.16], WL, bevel=.03, mirror="x"),
          box("tie", [0, Yp+.18, 0], [2*XW+.56, .20, .19], W, bevel=.03, repeat=lin(1, 1, 5, 0, 0, 1.40)), box("king", [0, (Yp+top)/2+.06, 0], [.17, top-Yp-.30, .16], WL, bevel=.02, repeat=lin(1, 1, 5, 0, 0, 1.40)),
          grp("rafters", [grp("tilt", [box("rafter", [sl/2, -.17, 0], [sl-.05, .15, .13], WL, bevel=.02)], at=[0, top, 0], rotate=[0, 0, -a], repeat=None)], mirror="x"), box("ridge_beam", [0, top-.26, 0], [.18, .20, 2*ZR-.16], W, bevel=.03), box("purlin", [XW*.52, yr(XW*.52)-.32, 0], [.15, .17, 2*ZR-.16], W, bevel=.03, mirror="x"),
          grp("front_struts", [spl("strut", [(.10, Yp+.40, 2.80, .066), (.42, Yp+.62, 2.80, .062), (.80, Yp+.96, 2.80, .066)], W), spl("knee", [(XW-.03, 1.52, 2.80, .070), (XW-.22, 1.86, 2.80, .066), (XW-.66, Yp+.12, 2.80, .070)], W)], mirror="x")]
    fr[4] = grp("rafters", [grp("tilt", [box("rafter", [sl/2, -.17, 0], [sl-.05, .15, .13], WL, bevel=.02, repeat=lin(1, 1, 5, 0, 0, 1.40))], at=[0, top, 0], rotate=[0, 0, -a])], mirror="x")
    # boarded back gable above the stones
    fr.append(grp("back_gable", [box("low", [0, (1.0+Yp+.2)/2, 0], [2*XW, Yp-.8, .09], W), poly("tri", [(-E+.42, 0), (E-.42, 0), (0, H*(E-.42)/E)], .09, W, at=[0, YE+.16, 0]), box("joints", [0, 2, 0], [.012, 9, 1], G, mode="seam", blend=.022, repeat=lin(17, 1, 1, .25))], at=[0, 0, -2.90]))
    # roof boards, then crossed gable boards with cut ends
    fr += [grp("deck", [grp("tilt", [box("boards", [sl/2, -.05, 0], [sl, .08, 2*ZR-.04], WD), box("joints", [0, -.05, 0], [12, 1, .012], G, mode="seam", blend=.018, repeat=lin(1, 1, 24, 0, 0, .28))], at=[0, top, 0], rotate=[0, 0, -a])], mirror="x")]
    cb = lambda s, z: grp(f"barge{s}", [box("board", [sl/2-.24, .10, 0], [sl+.62, .38, .10], WL, bevel=.012), box("line", [sl/2+.05, .10, .06], [sl-.25, .045, .05], DK, mode="sub", mirror=None), cyl("bite", [-.56, .30, 0], .13, 1, WL, axis="z", mode="sub"), cyl("bite2", [sl+.10, -.10, 0], .12, 1, WL, axis="z", mode="sub")], at=[0, top+.02, z], rotate=[0, 0, -a])
    half = lambda z, k: [cb(k, z), grp("other", [grp("turn", [cb(k+"b", 0)], at=[0, 0, z-.10*(1 if z > 0 else -1)], rotate=[0, 180, 0])])]
    fr += [grp("barge_front", half(ZR+.04, "f")), grp("barge_back", [grp("turned", half(ZR+.04, "g"), rotate=[0, 180, 0])]),
           grp("eave_log", [cyl("log", [E-.02, YE+.13, 0], .105, 2*ZR+.10, WL, axis="z", round=.1), grp("pegs", [box("peg", [E+.09, YE+.10, 0], [.07, .34, .09], WD, bevel=.015, repeat=lin(1, 1, 5, 0, 0, 1.40))])], mirror="x")]
    # turf in thick sods
    sw = [ball(f"swell{i}", R([u*sl, .22, z]), R([1.2, .24, w]), (TU, TU_L, TU)[i % 3], blend=.12) for i, (u, z, w) in enumerate(((.25, -2.6, 1.6), (.62, -1.9, 1.7), (.30, -.7, 1.7), (.74, -.1, 1.6), (.28, 1.2, 1.7), (.66, 1.9, 1.7), (.22, 2.7, 1.2), (.80, -2.9, 1.0)))]
    skin = [box("sod", [sl/2+.02, .13, 0], [sl+.02, .26, 2*ZR-.18], TU, round=.22), *sw, box("rows", [0, .3, 0], [.012, 2, 12], TU_D, mode="seam", blend=.045, repeat=lin(4, 1, 1, .80), ), *[box(f"ends{i}", [.40+.80*i, .3, .35*(i % 2)-.1], [.80, 2, .012], TU_D, mode="seam", blend=.045, repeat=lin(1, 1, 7, 0, 0, 1.10)) for i in range(5)], box("bark", [sl/2+.05, .0, 0], [sl+.1, .075, 2*ZR-.12], BK)]
    skin[1+len(sw)]["at"] = [2.0, .3, 0]
    turf = [grp("slopes", [grp("tilt", skin, at=[0, top, 0], rotate=[0, 0, -a]), box("half", [5, 3, 0], [10, 9, 20], TU, mode="intersect")], mirror="x"), *[ball(f"ridge_sod{i}", R([.03*(-1)**i, top+.20+.02*(i % 3), z]), R([.86, .34+.05*(i % 2), 1.02]), TU_L if i % 2 else TU, blend=.10) for i, z in enumerate(np.linspace(-2.92, 2.92, 8))]]
    grass = [clump(f"crown{i}", [x, top+.36, z], rng, 1.0, 4) for i, (x, z) in enumerate(((.1, -2.5), (-.12, -1.0), (.08, .4), (-.05, 1.5), (.1, 2.6)))]
    grass += [clump(f"eave{i}", R([s*x, yr(x)+.30, z]), rng, .9, 4) for i, (s, x, z) in enumerate(((1, 2.45, -2.4), (1, 2.35, -.3), (1, 2.5, 1.6), (1, 1.3, .9), (-1, 2.4, 2.3), (-1, 2.4, .2), (-1, 1.2, -1.4)))]
    # slipway: two sunk stringers and greased skids with a keel notch
    slip = [box("stringer", [.72, .055, .85], [.20, .11, 7.0], WD, bevel=.02, mirror="x"), grp("skids", [grp("skid", [cyl("log", [0, .125, 0], .105, 2.55, WL, axis="x", round=.1), cyl("keel", [0, .30, 0], .14, 1, W, axis="z", mode="sub"), box("flat", [0, -.5, 0], [4, 1, 4], WL, mode="sub")], repeat=lin(1, 1, 9, 0, 0, .82))], at=[0, 0, .85])]
    zc = -.42; sh = lambda l: [grp("boathouse", l, at=[0, 0, zc])]
    about = ("A naust: a shed for one ship, open towards the water, empty. Mass: two low dry-stone walls and a lower back wall carry a thick turf roof on timber frames. Repeats: five frames (posts on pads, tie beam, king post, rafters) mirrored in x, skids, sods. Cut: keel notches in the skids, cut ends of the crossed gable boards; board and sod joints are seams. "
             "Added: turf with swells and tufts held by eave logs on pegs, knee braces in the open front, a slipway of skids on two stringers that runs out to the water.")
    return about, tags("boathouse", ["boat shed", "naust", "boat house", "viking boathouse", "ship shed", "slipway"], "ground", {"Wood": {"material": "pine", "condition": ["weathered"]}, "Stone": STN, "Turf": {"material": "turf"}, "Grass": {"material": "grass"}}, setting=["harbour", "town"]), \
        [L("Wood", sh(fr+slip), .8), L("Stone", sh(stone), .9), L("Turf", sh(turf), .95), L("Grass", sh(grass), .9)]


# ================================================================ carved lintel
def strand(n, pts, c=None, blend=.0): return spl(n, [(x, y, 0, r) for x, y, r in pts], c or sh06.CL, blend)
def beast_paths():
    """One beast in the plane of the field (centre 0, 0): body, legs, tail, jaws. The other is it turned half round."""
    kx = math.pi/.30; amp = .142
    body = [(x, amp*math.cos(kx*x), float(np.interp(x, (-.45, -.2, .2, .45), (.047, .043, .043, .041)))) for x in np.linspace(-.45, .45, 31)]
    tail = [(-.70, .060, .012), (-.735, .125, .016), (-.700, .188, .019), (-.630, .186, .022), (-.585, .120, .027), (-.560, .040, .034), (-.505, .045, .044)]
    neck = [(.505, .088, .041), (.565, .146, .043), (.640, .160, .046), (.700, .125, .050)]
    body = [(x, y, r) for x, y, r in body]; q = [*tail[:-1], *[p for p in body if p[0] > -.47], *neck]
    return q
def lintel_beast():
    C, CL, CD, FL = sh06.C, sh06.CL, sh06.CD, sh06.FL; D, fl, cy = .30, .088, .63; zf = fl
    slab = [box("block", [0, cy, 0], [1.80, .66, D], C, round=.02), box("field", [0, cy, D/2], [1.62, .50, 2*(D/2-fl)], FL, mode="sub"), box("foot", [.74, .157, 0], [.31, .312, D-.012], C, round=.025, mirror="x"),
            box("joint", [.74, .306, 0], [.4, .022, .4], CD, mode="seam", blend=.016, mirror="x"), *sh06.chips("c", 0, cy, 0, 1.80, .66, D, 12, 13, .05), *sh06.chips("l", -.74, .157, 0, .31, .312, D-.012, 5, 14, .045), *sh06.chips("r", .74, .157, 0, .31, .312, D-.012, 5, 15, .045)]
    A_ = beast_paths(); B_ = [(-x, -y, r) for x, y, r in A_]; TOP = .056
    put = lambda u, v, h: (u, cy+v, fl+.004+h)
    bodies = ribbons("bodies", [A_, B_], put, CL, [box("planed", [0, cy, fl+TOP-.2], [3, 3, .4], CL)], gap=.26, soft=.006)
    line = [spl(f"back_line{i}", [(x, .142*math.cos(math.pi/.30*x), TOP+.002, .0095) for x in np.linspace(a, b, 7)], CD, .002, mode="sub") for i, (a, b) in enumerate(((-.385, -.215), (-.085, .085), (.215, .385)))]
    # head: skull, long upper jaw and lower jaw closing on the other beast's tail root; ear; legs with toes
    H = [strand("skull", [(.690, .120, .056), (.722, .062, .062), (.712, .010, .054)]), strand("upper_jaw", [(.700, .020, .046), (.640, -.020, .038), (.575, -.028, .032), (.535, -.052, .024), (.532, -.082, .014)], blend=.012), strand("lower_jaw", [(.735, .010, .040), (.728, -.065, .034), (.690, -.125, .028), (.640, -.152, .022), (.605, -.140, .012)], blend=.012),
         strand("ear", [(.735, .100, .026), (.765, .150, .030), (.768, .205, .012)])]
    legs = [strand("arm", [(.530, .098, .040), (.500, .165, .030), (.440, .190, .024), (.400, .205, .020)]), *[strand(f"toe{i}", p) for i, p in enumerate(([(.415, .200, .016), (.375, .222, .015), (.345, .214, .010)], [(.420, .195, .016), (.385, .190, .015), (.362, .172, .010)]))],
            strand("thigh", [(-.500, .040, .050), (-.545, -.040, .046), (-.500, -.125, .032), (-.440, -.170, .025), (-.40, -.200, .020)]), *[strand(f"claw{i}", p) for i, p in enumerate(([(-.415, -.192, .016), (-.375, -.222, .015), (-.345, -.214, .010)], [(-.42, -.188, .016), (-.385, -.186, .015), (-.362, -.168, .010)]))]]
    zt = TOP+.012
    det = [grp("eye_ring", [cyl("hole", [.716, .062, zt], .030, .030, CD, axis="z")], mode="sub"), ball("eye", [.716, .062, zt-.008], [.040, .040, .026], CL), spl("nostril", [(.548, -.050, zt, .010), (.552, -.064, zt, .010)], CD, mode="sub"), spl("cheek", [(.690, .100, zt+.002, .0095), (.668, .060, zt+.002, .0095), (.668, .020, zt+.002, .0095)], CD, .002, mode="sub"), spl("ear_cut", [(.752, .140, zt, .010), (.764, .185, zt, .010)], CD, mode="sub")]
    side_ = grp("own", [grp("head", [grp("raise", H), box("planed", [.6, 0, zt-.2], [3, 3, .4], CL, mode="intersect", blend=.006), *det]), grp("legs", [grp("raise", legs), box("planed", [0, 0, TOP-.012-.2], [3, 3, .4], CL, mode="intersect", blend=.006)])])
    two = [grp("beast_a", [side_], at=[0, cy, fl+.002]), grp("beast_b", [side_], at=[0, cy, fl+.002], rotate=[0, 0, 180])]
    ln = [grp("line_a", line, at=[0, cy, fl]), grp("line_b", line, at=[0, cy, fl], rotate=[0, 0, 180])]
    carve = grp("Carving", [bodies, *[{**x, "mode": "sub"} for x in ln], *two])
    about = ("Mass: a deep lintel block on two short square feet. Cut: a sunk field with a square rim, joints over the feet, chips on the edges. Left standing: two long beasts, each the other turned half round. Their bodies swing across the field in three big bends, over and under each other; each neck turns back at the end of the field and its open jaws close on the hip of the other. "
             "Heads have a drilled eye, ear, cheek line and two jaws; fore and hind legs end in toes in the gaps along the rim.")
    return about, tags("lintel", ["beast lintel", "interlace lintel", "door lintel", "carved lintel", "celtic beasts", "carved stone beam"], "wall", {"Stone": sh06.STONE, "Moss": {"material": "moss"}}, depicts="beast", **sh06.CEL), \
        [L("Stone", [*slab, carve], .92), sh06.moss([(-.80, .012, .13, .12, .04, .05), (.68, .012, .13, .09, .04, .05), (.45, cy+.328, -.02, .2, .022, .13)])]


# ================================================================ horse head corbel
def corbel_horse():
    C, CL, G_, E = "#96938a", "#a39f95", "#5f5c54", "#aaa699"
    top = [box("slab", [0, .915, .335], [.62, .13, .67], CL, round=.10), box("ovolo", [0, .830, .285], [.52, .05, .56], C, round=.5), box("fillet", [0, .785, .260], [.46, .05, .50], C, round=.05), *sh06.chips("c", 0, .915, .335, .62, .13, .67, 6, 5, .05, C)]
    from he02 import spiral as spi
    plate = [box("plate", [0, .43, .055], [.54, .86, .11], C, round=.03), grp("niche", [cyl("round", [0, .46, .11], .225, .07, G_, axis="z"), box("low", [0, .28, .11], [.45, .38, .07], G_)], mode="sub"), *sh06.chips("p", 0, .43, .055, .54, .86, .11, 5, 9, .04, C)]
    roll = grp("Roll", [cyl("roll", [0, .115, .20], .095, .42, CL, axis="x", round=.08), box("root", [0, .115, .12], [.36, .15, .14], C, round=.1), cyl("bands", [.080, .115, .20], .3, .022, G_, axis="x", mode="seam", blend=.011, mirror="x"),
                        grp("ends", [spl("curl", [(.212, .115+y, .20+x, .0125) for x, y in spi(0, 0, .074, .012, 1.8, 200, 1, 9)], G_, .003, mode="sub")], mirror="x")])
    # arched neck out of the plate, head hanging from its crest
    neck = [spl("neck", [(0, .20, .13, .125), (0, .36, .16, .150), (0, .52, .21, .148), (0, .625, .30, .122), (0, .640, .365, .100)], C), spl("crest", [(0, .34, .10, .10), (0, .56, .12, .115), (0, .690, .22, .078), (0, .705, .33, .055)], C, .05), spl("throat", [(0, .20, .22, .09), (0, .34, .28, .085), (0, .47, .345, .080)], C, .05)]
    h = Head(C)
    h.mass(spl("topline", [(0, .08, -.02, .150), (0, .095, .20, .155), (0, .055, .50, .108), (0, .015, .80, .092), (0, -.02, .93, .080)], C), spl("middle", [(0, -.05, .10, .17), (0, -.05, .35, .150), (0, -.055, .62, .100), (0, -.06, .88, .098)], C, .05),
           ball("jowl", [.095, -.095, .160], [.165, .38, .38], C, blend=.03, **M), spl("jawbone", [(.090, -.225, .20, .052), (.064, -.175, .42, .050), (.042, -.140, .68, .045), (.022, -.135, .84, .045)], C, .035, **M),
           spl("orbit", [(.130, .150, .16, .050), (.148, .160, .25, .052), (.122, .120, .35, .044)], C, .03, **M), spl("cheekbone", [(.150, .010, .24, .040), (.124, -.005, .42, .030), (.088, -.012, .58, .022)], C, .025, **M),
           ball("muzzle", [0, -.050, .900], [.250, .220, .220], C, blend=.05), ball("chin", [0, -.155, .860], [.135, .090, .150], C, blend=.02), ball("lip", [0, -.090, .960], [.190, .105, .120], C, blend=.03))
    h.nostril((.088, -.005, .955), 48, (.052, .080), -28, c=G_, rim=C); h.line("mouth", [(1.02, -.108), (.94, -.114), (.86, -.112), (.76, -.090)], .020, G_, deep=.020)
    H2 = h.F; ev = look((.155, .100, .26), 62, 10)
    h.coat += [ball("socket", R(on(H2, ev, (0, -.005), .010)[0]), [.17, .125, .07], G_, mode="sub", blend=.02, rotate=frame(on(H2, ev, (0, 0))[1], (0, 1, 0)), **M), carved_eye("eye", H2, ev, (0, -.004), .088, CL, E, G_, tilt=-14, slim=1.1, sink=.12),
               lay("brow", H2, ev, [(-.120, -.020), (-.060, .060), (.020, .082), (.110, .045), (.150, -.020)], [.016, .030, .034, .028, .014], .006, CL, .012, **M),
               groove("temple", H2, side(), [(.44, .060), (.54, .030), (.66, .030)], .014, G_, .013, **M), groove("jaw_line", H2, side(), [(.31, -.02), (.355, -.10), (.32, -.19), (.22, -.255)], .015, G_, .014, **M), groove("forehead", H2, over, [(0, .30), (.0, .42), (0, .60)], .014, G_, .012)]
    h.ear((.105, .190, .00), (-4, 26, -16), .30, .150, inner=G_, c=CL)
    pitch, ln, at0 = 47, .50, (0, .625, .335); hd = h.place(at0, [pitch, 0, 0], ln, .03)["coat"]; F = Skin2(neck)
    # mane: big combed locks that fall from the crest down both sides, forelock between the ears
    mane = []
    for i, (z0, y0, z1, y1, z2, y2, z3, y3) in enumerate(((.33, .725, .285, .640, .270, .540, .300, .455), (.25, .740, .205, .640, .195, .520, .225, .415), (.17, .700, .140, .590, .140, .465, .170, .360), (.12, .600, .105, .500, .115, .390, .150, .300))):
        p = [(z0, y0), (z1, y1), (z2, y2), (z3, y3)]; rr = .046; mane += [fur(f"mane{i}", F, side(), p, rr, CL if i % 2 else C, .45, .012, **M)]
        mane += [groove(f"mane_line{i}{j}", Skin2(neck+mane[-1:]), side(), [(z+d, y) for z, y in p[:3]]+[(z3+d*.4, y3+.03)], .0110, G_, .011, **M) for j, d in enumerate((-.014, .014))]
    w = lambda x, y, z: tuple(np.array(at0)+rot([pitch, 0, 0])@(np.array([x, y, z])*ln))
    fl = lock("forelock", [w(0, .19, -.03), w(0, .27, .08), w(0, .24, .22), w(0, .185, .36)], .034, CL, .011, (0, .7, .7))+lock("forelock_side", [w(.05, .19, -.02), w(.085, .25, .09), w(.085, .215, .21), w(.055, .165, .31)], .027, C, .010, (.3, .7, .6), **M)
    about = ("Mass: a wall plate with a round-topped sunk niche, a moulded block on top, a scrolled roll as foot; an arched neck grows out of the plate and a horse's head hangs from its crest, looking down over the roll. Cut: nostrils, mouth, eye sockets, jaw and temple lines, ear cups, two combed lines in each lock, spirals in the ends of the roll, chips on the block. "
             "Added: four broad mane locks a side, forelock, lidded eyes with drilled rings. Mirrored in x, back flat at z 0.")
    return about, tags("corbel", ["horse head", "bracket", "horse corbel", "stone bracket", "stone horse head", "wall support"], "wall", {"Stone": sh06.STONE}, depicts="horse", **sh06.CEL), [L("Stone", [*plate, roll, grp("Horse", [grp("Neck", neck), *mane]), *hd, *fl, *top], .88)]


N, C_ = "norse/", "celtic/architecture/"
TYPES = {"hall_mead": N+"architecture/buildings", "boathouse_naust": N+"architecture/buildings", "lintel_beast": C_+"doors", "corbel_horse": C_+"brackets", "statue_odin_throne": N+"props/statues", "statue_thor_goats": N+"props/statues"}
NUM = {"lintel_beast": "c02"}
if __name__ == "__main__":

    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/t/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1, default=float)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes", {l["name"]: sum(n(x) for x in l["shapes"]) for l in layers})
