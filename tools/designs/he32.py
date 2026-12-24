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
from people import Person, Tube, Coat, V, unit as un, basis, hair_cap, put as place_
from beasts import A, Head, foreleg, hindleg, trunk, back, muscle, lock as fur
from he01 import curl
from he03 import resample
import sh06
from he01 import rot, euler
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
    wood += [turned([grp("barges", [barge_carved("barge", sl, a, H, YE, RX, m=5)], mirror="z")]), turned([grp("dragons", [dragon("head", [0, YE+H+.03, RX-.08], 1.18)], mirror="z")]), turned([box("ridge_cap", [0, YE+H+.18, 0], [.26, .07, 2*RX-.3], WL, bevel=.02)])]
    # porch: boarded passage, arched door, open bay on two carved posts
    over = box("above_roof", R(np.array([0, YE, E])+np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])*9.98), [20, 20, 20], W, mode="intersect", rotate=[a, 0, 0]); pe, ph, py = 1.58, 1.80, 2.46
    q = gable_roof("porch_roof", pe, ph, py, 1.0, ZP+.40, barge=(False, False), crest=False, p=.27, w=.27); tile.append(grp("porch_tiles", [*q[0], over])); wood.append(grp("porch_ridge", [*q[1], over]))
    psl = math.hypot(pe, ph); pa = math.degrees(math.atan2(ph, pe))
    wood += [barge_carved("porch_barge", psl, pa, ph, py, ZP+.40, .34, 3, .09), dragon("porch_dragon", [0, py+ph+.02, ZP+.34], .95),
             grp("porch", [box("walls", [0, (Y0+2.92)/2, (2.2+ZF)/2], [2*PX, 2.92-Y0, ZF-2.2], W), box("planks", [0, 1.5, 0], [.012, 4, 20], G, repeat=lin(9, 1, 1, .25), **J2()), box("planks_side", [0, 1.5, 2.95], [20, 4, .012], G, repeat=lin(1, 1, 5, 0, 0, .25), **J2()), box("room", [0, 1.4, 2.4], [2*PX-.32, 2.3, 1.68], WD, mode="sub"), door(0, 3, WD, 3.4, mode="sub")]),
             grp("porch_gable", [poly("t", [(-pe+.22, 0), (pe-.22, 0), (0, ph-.27)], .14, WD), box("planks", [0, 1, 0], [.012, 4, 1], G, repeat=lin(9, 1, 1, .24), **J2(.022)), cyl("arch", [0, -.02, 0], .62, 1, WD, axis="z", mode="sub")], at=[0, 2.78, ZP]),
             grp("arch_trim", [cyl("o", [0, 2.76, ZP+.02], .72, .20, WL, axis="z"), cyl("i", [0, 2.76, ZP], .60, 1, WL, axis="z", mode="sub"), box("up", [0, 2.76+1, ZP], [4, 2, 2], WL, mode="intersect")]),
             grp("bosses", [curl_disc("boss", .15, WL, .10, 1.5, 90)], at=[0, 3.70, ZP+.09]),
             box("porch_beam", [0, 2.70, ZP], [2*PX+.62, .20, .22], WL, bevel=.03), grp("side_beam", [box("b", [PX+.02, 2.70, 3.6], [.18, .20, 1.5], WL, bevel=.03)], mirror="x"),
             grp("posts", [lathe("post", [PX+.02, 0, ZP], [[.17, .26], [.17, .52], [.13, .58], [.165, .68], [.135, .80], [.150, 1.15], [.150, 1.55], [.130, 1.96], [.165, 2.06], [.13, 2.16], [.175, 2.34], [.19, 2.62]], WL), grp("flutes", [box("f", [0, 1.38, 0], [.035, .98, .035], DK, repeat=rad(8, .148))], at=[PX+.02, 0, ZP], mode="sub"), pp_brace(PX+.02, ZP)], mirror="x")]
    jamb = ribbons("jamb", chain(4, lambda s, t: (hw+.205+s*.105, Y0+.12+(sp-Y0-.05)*t), .025, a=.80, rings=[2], ring=.60), lambda u, v, h: (u, v, ZF+.085+h), WL, [box("planed", [0, 0, ZF+.115-.4], [9, 9, .8], WL)], gap=.32)
    wood += [grp("case", [box("jamb", [hw+.205, (Y0+sp)/2+.08, ZF+.03], [.35, sp-Y0+.16, .12], WD), jamb], mirror="x"), grp("arch_band", [door(.24, .15, WL, ZF+.05), door(0, 1, WL, ZF, mode="sub"), box("up", [0, sp+1.0, ZF], [4, 2.0, 2], WL, mode="intersect"), grp("line", [door(.15, .05, DK, ZF+.13), door(.10, 1, DK, ZF, mode="sub")], mode="sub")])]
    for x in [y for y in wood if y["name"] == "porch_dragon"][0]["children"]:
        if x["name"] == "brow": x["points"] = x["points"][:-1]; x["points"][-1][3] = .024; x["points"][-2][3] = .036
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
    XW, HWL, Z1, E, H, YE, ZR = 2.05, 1.02, 3.05, 2.80, 2.20, 2.42, 3.42; a = math.degrees(math.atan2(H, E)); sl = math.hypot(E, H); top = YE+H
    yr = lambda x: YE+H*(1-abs(x)/E)
    # dry stone walls, two faces of through-coursed stones and a fill
    stone = [grp("walls", [box("fill", [XW, .46, 0], [.42, .88, 2*Z1-.2], ST_D), *stones("out", -Z1, Z1, XW+.17, 0, 3, .34, rng, depth=.34, w=(.46, .86), face="x"), *stones("in", -Z1, Z1, XW-.17, 0, 3, .34, rng, depth=.34, w=(.46, .86), face="x")], mirror="x"),
             box("fill_back", [0, .46, -Z1+.27], [2*XW, .88, .36], ST_D), *stones("back", -XW-.1, XW+.1, -Z1+.13, 0, 3, .34, rng, depth=.34, w=(.5, .9)), *stones("back_in", -XW+.3, XW-.3, -Z1+.42, 0, 3, .34, rng, depth=.30, w=(.6, 1.0))]
    # frames: posts on the walls, wall plates, tie beams, king posts, rafters
    zs = [2.80-1.40*i for i in range(5)]; Yp = yr(XW)-.22
    post = [box("pad", [XW, 1.03, 0], [.36, .08, .36], WD, bevel=.02), cyl("post", [XW, (1.02+Yp)/2, 0], .115, Yp-1.0, WL), cyl("collar", [XW, Yp-.18, 0], .145, .10, W, round=.3),
            spl("brace_long", [(XW, Yp-.66, .06, .062), (XW, Yp-.34, .18, .060), (XW, Yp-.02, .46, .062)], W, mirror="z")]
    fr = [grp("posts", [grp("p", post, repeat=lin(1, 1, 5, 0, 0, 1.40))], mirror="x"), box("plate", [XW, Yp+.02, 0], [.22, .20, 2*ZR-.16], WL, bevel=.03, mirror="x"),
          box("tie", [0, Yp+.18, 0], [2*XW+.56, .20, .19], W, bevel=.03, repeat=lin(1, 1, 5, 0, 0, 1.40)), box("king", [0, (Yp+top)/2+.06, 0], [.17, top-Yp-.30, .16], WL, bevel=.02, repeat=lin(1, 1, 5, 0, 0, 1.40)),
          grp("rafters", [grp("tilt", [box("rafter", [sl/2, -.17, 0], [sl-.05, .15, .13], WL, bevel=.02)], at=[0, top, 0], rotate=[0, 0, -a], repeat=None)], mirror="x"), box("ridge_beam", [0, top-.26, 0], [.18, .20, 2*ZR-.16], W, bevel=.03), box("purlin", [XW*.52, yr(XW*.52)-.32, 0], [.15, .17, 2*ZR-.16], W, bevel=.03, mirror="x"),
          grp("front_struts", [spl("strut", [(.10, Yp+.40, 2.80, .066), (.42, Yp+.62, 2.80, .062), (.80, Yp+.96, 2.80, .066)], W), spl("knee", [(XW-.03, Yp-.62, 2.80, .070), (XW-.22, Yp-.24, 2.80, .066), (XW-.66, Yp+.12, 2.80, .070)], W)], mirror="x")]
    fr[4] = grp("rafters", [grp("tilt", [box("rafter", [sl/2, -.17, 0], [sl-.05, .15, .13], WL, bevel=.02, repeat=lin(1, 1, 5, 0, 0, 1.40))], at=[0, top, 0], rotate=[0, 0, -a])], mirror="x")
    # boarded back gable above the stones
    fr.append(grp("back_gable", [box("low", [0, (1.0+Yp+.2)/2, 0], [2*XW, Yp-.8, .09], W), poly("tri", [(-E+.42, 0), (E-.42, 0), (0, H*(E-.42)/E)], .09, W, at=[0, YE+.16, 0]), box("joints", [0, 2.6, 0], [.012, 9, 1], G, mode="seam", blend=.022, repeat=lin(17, 1, 1, .25))], at=[0, 0, -2.90]))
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
KX, AMP = math.pi/.40, .150
def beast_path():
    """Spine of one beast in the plane of the field (centre 0, 0), tail to neck. The other beast is it turned half round."""
    tail = [(-.755, .110, .016), (-.750, .170, .018), (-.690, .200, .021), (-.620, .180, .027), (-.572, .110, .036), (-.540, .020, .048), (-.500, -.070, .055)]
    wave = [(x, AMP*math.cos(KX*x), .055) for x in np.linspace(-.43, .42, 27)]
    return [*tail, *wave, (.500, -.158, .056), (.585, -.135, .058), (.655, -.070, .060), (.690, .010, .062)]
def lintel_beast():
    C, CL, CD, FL = sh06.C, sh06.CL, sh06.CD, sh06.FL; D, fl, cy = .30, .084, .63
    slab = [box("block", [0, cy, 0], [1.80, .66, D], C, round=.02), box("field", [0, cy, D/2], [1.64, .51, 2*(D/2-fl)], FL, mode="sub"), box("foot", [.74, .157, 0], [.31, .312, D-.012], C, round=.025, mirror="x"),
            box("joint", [.74, .306, 0], [.4, .022, .4], CD, mode="seam", blend=.016, mirror="x"), *sh06.chips("c", 0, cy, 0, 1.80, .66, D, 12, 13, .05), *sh06.chips("l", -.74, .157, 0, .31, .312, D-.012, 5, 14, .045), *sh06.chips("r", .74, .157, 0, .31, .312, D-.012, 5, 15, .045)]
    A_ = beast_path(); B_ = [(-x, -y, r) for x, y, r in A_]; TOP = .036
    plane = lambda t, b=.008: box("planed", [0, 0, t-.2], [3, 3, .4], CL, mode="intersect", blend=b)
    bodies = grp("bodies", [ribbons("strands", [A_, B_], lambda u, v, h: (u, v, .002+h), CL, [box("planed", [0, 0, TOP-.2], [3, 3, .4], CL)], gap=.20, soft=.008)])
    seg = lambda n, pts, w=.0095: spl(n, [(x, y, TOP+.001, w) for x, y in pts], CD, .002, mode="sub")
    wv = lambda a, b: [(x, AMP*math.cos(KX*x)) for x in np.linspace(a, b, 7)]
    lines = [seg("spine0", wv(-.095, .095)), seg("spine1", [*wv(.315, .42), (.47, -.155)]), seg("spine2", wv(-.40, -.31))]
    # head turned back over the other beast's hump: skull, brow, long jaws that close on it, pointed ear, tongue
    H = [strand("skull", [(.692, -.010, .058), (.706, .060, .062), (.685, .115, .062)]), strand("upper_jaw", [(.690, .130, .056), (.620, .172, .042), (.540, .200, .034), (.470, .206, .033), (.425, .212, .030), (.408, .182, .016)], blend=.012), strand("lower_jaw", [(.700, .040, .050), (.640, .020, .036), (.570, .022, .029), (.505, .020, .026), (.462, .028, .022), (.440, .052, .012)], blend=.012)]
    H = [{**x, "points": [[*q[:2], .024, q[3]] for q in x["points"]]} for x in H]
    ear = [strand("ear", [(.730, .120, .030), (.762, .175, .034), (.772, .232, .012)])]
    legs = [strand("thigh", [(-.520, -.020, .060), (-.450, .020, .050), (-.375, .015, .034), (-.330, -.020, .026)], blend=.01), *[strand(f"toe{i}", p) for i, p in enumerate(([(-.345, -.005, .022), (-.300, -.015, .020), (-.272, -.040, .012)], [(-.345, -.015, .022), (-.325, -.055, .019), (-.335, -.085, .012)]))],
            strand("arm", [(.300, -.120, .040), (.255, -.160, .034), (.190, -.185, .027)], blend=.01), *[strand(f"claw{i}", p) for i, p in enumerate(([(.200, -.180, .022), (.140, -.180, .019), (.105, -.165, .012)], [(.205, -.185, .022), (.150, -.215, .018), (.110, -.222, .012)]))]]
    zt = TOP+.016; cut = lambda n, pts, w=.0095: spl(n, [(x, y, zt+.001, w) for x, y in pts], CD, .002, mode="sub")
    det = [almond("socket", [.668, .118, zt], .040, .024, .030, CD, mode="sub", rotate=[0, 0, 62]), ball("eye", [.668, .117, zt-.012], [.034, .034, .034], CL), ball("nostril", [.440, .214, zt], [.028, .024, .03], CD, mode="sub"), cut("jaw_line", [(.745, .075), (.720, .035), (.680, .020), (.640, .024)]), cut("lip", [(.610, .152), (.555, .176), (.500, .190)], .0085), cut("ear_cut", [(.748, .155), (.760, .185), (.767, .212)])]
    teeth = [strand(f"tooth{i}", [(x, y, .015), (x-.006, y+d, .010)]) for i, (x, y, d) in enumerate(((.585, .160, -.045), (.520, .182, -.045), (.600, .045, .045), (.545, .040, .042)))]
    own = [grp("legs", [grp("raise", legs), plane(TOP-.008)]), grp("ear", [grp("raise", ear), plane(TOP)]), grp("head", [grp("raise", [*H, *teeth]), plane(zt), *det])]
    turn2 = lambda n, k, **q: [grp(n+"_a", k, **q), grp(n+"_b", k, rotate=[0, 0, 180], **q)]
    moat = lambda ps: [{**x, "points": [[*q[:3], q[3]+.011] for q in x["points"]], "blend": 0, "color": CD} for x in ps]
    cl = [grp("moat", [*moat(H[1:]), box("depth", [0, 0, .5+.010], [3, 3, 1], CD, mode="intersect")])]
    carve = grp("Carving", [bodies, *turn2("moat", cl, mode="sub"), *turn2("line", [{**x, "mode": "add"} for x in lines], mode="sub"), *turn2("beast", own)], at=[0, cy, fl])
    about = ("Mass: a deep lintel block on two short square feet. Cut: a sunk field, joints over the feet, chips on the edges. Left standing: two long beasts, each the other turned half round. Their flat bodies swing across the field in big S-bends, over and under each other; each neck turns up and back at the end of the field, and the open jaws close on the other's back. "
             "Heads have a drilled eye, a pointed ear, teeth and a lip line; fore and hind legs end in split paws in the gaps, tails curl through under the necks.")
    return about, tags("lintel", ["beast lintel", "interlace lintel", "door lintel", "carved lintel", "celtic beasts", "carved stone beam"], "wall", {"Stone": sh06.STONE, "Moss": {"material": "moss"}}, depicts="beast", **sh06.CEL), \
        [L("Stone", [*slab, carve], .92), sh06.moss([(-.80, .012, .13, .12, .04, .05), (.68, .012, .13, .09, .04, .05), (.45, cy+.328, -.02, .2, .022, .13)])]


# ================================================================ horse head corbel
def corbel_horse():
    C, CL, G_, E = "#96938a", "#a39f95", "#5f5c54", "#aaa699"
    top = [box("slab", [0, .925, .275], [.62, .12, .55], CL, round=.10), box("ovolo", [0, .845, .235], [.52, .05, .46], C, round=.5), box("fillet", [0, .805, .210], [.46, .04, .40], C, round=.05), *sh06.chips("c", 0, .925, .275, .62, .12, .55, 6, 5, .05, C)]
    from he02 import spiral as spi
    plate = [box("plate", [0, .43, .055], [.54, .86, .11], C, round=.03), grp("niche", [cyl("round", [0, .46, .11], .225, .07, G_, axis="z"), box("low", [0, .28, .11], [.45, .38, .07], G_)], mode="sub"), *sh06.chips("p", 0, .43, .055, .54, .86, .11, 5, 9, .04, C)]
    roll = grp("Roll", [cyl("roll", [0, .115, .20], .095, .42, CL, axis="x", round=.08), box("root", [0, .115, .12], [.36, .15, .14], C, round=.1), cyl("bands", [.080, .115, .20], .3, .022, G_, axis="x", mode="seam", blend=.011, mirror="x"),
                        grp("ends", [spl("curl", [(.212, .115+y, .20+x, .0125) for x, y in spi(0, 0, .074, .012, 1.8, 200, 1, 9)], G_, .003, mode="sub")], mirror="x")])
    # arched neck out of the plate, head hanging from its crest
    neck = [spl("neck", [(0, .20, .13, .125), (0, .36, .16, .150), (0, .52, .21, .148), (0, .610, .31, .132), (0, .620, .385, .110)], C), spl("crest", [(0, .34, .10, .10), (0, .56, .12, .115), (0, .690, .22, .078), (0, .705, .33, .055)], C, .05), spl("throat", [(0, .20, .22, .09), (0, .34, .28, .085), (0, .47, .345, .080)], C, .05)]
    h = Head(C)
    h.mass(spl("topline", [(0, .08, -.02, .150), (0, .095, .20, .155), (0, .055, .50, .108), (0, .015, .80, .092), (0, -.02, .93, .080)], C), spl("middle", [(0, -.05, .10, .17), (0, -.05, .35, .150), (0, -.055, .62, .100), (0, -.06, .88, .098)], C, .05),
           ball("jowl", [.095, -.095, .160], [.165, .38, .38], C, blend=.03, **M), spl("jawbone", [(.090, -.225, .20, .052), (.064, -.175, .42, .050), (.042, -.140, .68, .045), (.022, -.135, .84, .045)], C, .035, **M),
           spl("orbit", [(.130, .150, .16, .050), (.148, .160, .25, .052), (.122, .120, .35, .044)], C, .03, **M), spl("cheekbone", [(.150, .010, .24, .040), (.124, -.005, .42, .030), (.088, -.012, .58, .022)], C, .025, **M),
           ball("muzzle", [0, -.050, .900], [.250, .220, .220], C, blend=.05), ball("chin", [0, -.155, .860], [.135, .090, .150], C, blend=.02), ball("lip", [0, -.090, .960], [.190, .105, .120], C, blend=.03))
    h.nostril((.088, -.005, .955), 48, (.052, .080), -28, c=G_, rim=C); h.line("mouth", [(1.02, -.108), (.94, -.114), (.86, -.112), (.76, -.090)], .020, G_, deep=.020)
    H2 = h.F; az, el = 58, 26; ev = look((.150, .110, .300), az, el); d = A([math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el))]); ep = on(H2, ev, (0, 0))[0]
    arc = lambda n, y, z, r: spl(n, [(-.098, -.012, -.030, r*.6), (-.055, y*.72, z*.75, r), (0, y, z, r*1.1), (.055, y*.72, z*.75, r), (.098, -.004, -.030, r*.6)], CL, .004)
    h.coat += [ball("socket", R(ep+d*.012), [.215, .150, .080], C, mode="sub", blend=.030, rotate=frame(d, (0, 1, 0)), **M),
               grp("eye", [ball("ball", [0, 0, -.040], [.170, .125, .130], E), cyl("pupil", [0, .004, .03], .024, .05, G_, axis="z", mode="sub"), arc("lid_up", .062, .022, .021), arc("lid_low", -.055, .016, .017)], at=R(ep), rotate=frame(d, (0, 1, 0)), **M),
               lay("brow", H2, ev, [(-.140, .020), (-.075, .098), (.010, .118), (.095, .088), (.140, .030)], [.012, .022, .027, .022, .012], .000, CL, .018, **M),
               groove("temple", H2, side(), [(.44, .060), (.54, .030), (.66, .030)], .014, G_, .013, **M), groove("forehead", H2, over, [(0, .30), (.0, .42), (0, .60)], .014, G_, .012)]
    h.ear((.105, .190, .00), (-4, 26, -16), .30, .150, inner=G_, c=CL)
    pitch, yaw, ln, at0 = 42, 6, .54, (0, .600, .365); F = Skin2(neck); g = "#5f5c54"
    fl = lock("forelock", [(0, .17, -.05), (0, .255, .07), (0, .235, .22), (0, .175, .37)], .062, CL, .020, (0, .7, .7))+lock("forelock_side", [(.05, .17, -.03), (.092, .235, .08), (.085, .205, .19), (.045, .165, .28)], .048, C, .018, (.3, .7, .6), **M)
    h.coat += [{**x, "color": G_} if x["name"].endswith("_line") else x for x in fl]; hd = h.place(at0, [0, 0, 0], ln, .03)["coat"]; hd[0]["rotate"] = euler(rot([0, yaw, 0]) @ rot([pitch, 0, 0]))
    # mane: big combed locks that fall from the crest down both sides, forelock between the ears
    mane = []
    for i, (z0, y0, z1, y1, z2, y2, z3, y3) in enumerate(((.33, .725, .285, .640, .270, .540, .300, .455), (.25, .740, .205, .640, .195, .520, .225, .415), (.17, .700, .140, .590, .140, .465, .170, .360), (.12, .600, .105, .500, .115, .390, .150, .300))):
        p = [(z0, y0), (z1, y1), (z2, y2), (z3, y3)]; rr = .046; mane += [fur(f"mane{i}", F, side(), p, rr, CL if i % 2 else C, .45, -.006, **M)]
        mane += [groove(f"mane_line{i}{j}", Skin2(neck+mane[-1:]), side(), [(z+d, y) for z, y in p[:3]]+[(z3+d*.4, y3+.03)], .0110, G_, .011, **M) for j, d in enumerate((-.014, .014))]
    about = ("Mass: a wall plate with a round-topped sunk niche, a moulded block on top, a scrolled roll as foot; an arched neck grows out of the plate and a horse's head hangs from its crest, looking down over the roll. Cut: nostrils, mouth, eye sockets, jaw and temple lines, ear cups, two combed lines in each lock, spirals in the ends of the roll, chips on the block. "
             "Added: four broad mane locks a side, forelock, lidded eyes with drilled rings. The head turns a little to its left; back flat at z 0.")
    return about, tags("corbel", ["horse head", "bracket", "horse corbel", "stone bracket", "stone horse head", "wall support"], "wall", {"Stone": sh06.STONE}, depicts="horse", **sh06.CEL), [L("Stone", [*plate, roll, grp("Horse", [grp("Neck", neck), *mane]), *hd, *top], .88)]


# ================================================================ carved figures
def gridscoops(n, at, turn, w, h, nx, ny, c, d=.05, deep=.010, **k):
    """Rows of shallow adze scoops on a flat face that looks along local z."""
    a, b = w/nx, h/ny; r = ((a*.62)**2+deep**2)/(2*deep)
    return grp(n, [ball("scoop", [0, 0, 0], [a*1.22, b*1.22, d], c, repeat=lin(nx, ny, 1, a, b, 0))], at=at, rotate=turn, mode="sub", **k)
def bearded(P, C, CL, DKC, long=1.0, one_eyed=False, hair=True, band=True):
    """Carved head on a Person: broad face, drilled eyes, moustache, long beard in locks with cut partings, hair to the shoulders. one_eyed: the right eye is shut under a scar."""
    f = P.face(C, age=.8, nose=1.15, nose_w=1.2, brow=2.2, jaw=1.05, wide=1.04, lip=CL, eye=DKC, dark=DKC, white=CL, eye_h=1.05, ears=False)[0]; k = f["children"]; z = P.zf
    if one_eyed:
        eye_ = [x for x in k if x["name"] == "Eye"][0]; i = k.index(eye_); ey = eye_["at"]; left = {x: v for x, v in eye_.items() if x != "mirror"}
        shut = grp("Shut_eye", [ball("lid", [0, 0, -.030], [.200, .120, .135], C), spl("slit", [(-.080, .010, .012, .010), (-.030, -.018, .036, .013), (.030, -.018, .036, .013), (.080, .006, .012, .010)], DKC, .003, mode="sub")], at=[-ey[0], ey[1], ey[2]], rotate=[0, -14, 0], blend=.012)
        k[i:i+1] = [left, shut]; k[:] = [x for x in k if x["name"] not in ("iris_r", "lash")]
        k += [spl("lash", [(ey[0]-.072, ey[1]+.004, ey[2]+.014, .010), (ey[0]-.030, ey[1]+.030, ey[2]+.034, .012), (ey[0]+.026, ey[1]+.031, ey[2]+.024, .012), (ey[0]+.070, ey[1]+.008, ey[2]-.002, .010)], DKC), spl("scar", [(-.100, .700, z(-.10, .70)+.004, .011), (-.135, .600, z(-.135, .60)+.012, .014), (-.165, .400, z(-.165, .40)+.012, .013), (-.170, .330, z(-.17, .33)+.004, .010)], DKC, .004, mode="sub")]
    m = dict(mirror="x"); L_ = long; lk = lambda n, pts, c, b=.012: spl(n, pts, c, b, **m); cut_ = lambda n, pts: spl(n, pts, DKC, .004, mode="sub", **m)
    beard = [spl("chin", [(0, .13, z(0, .13)+.004, .060), (0, .0, .365, .125), (0, -.20*L_, .405, .125), (0, -.45*L_, .425, .095), (0, -.70*L_, .43, .020)], C)]
    for i, (x, y0, y1) in enumerate(((.080, .16, -.64), (.170, .20, -.48), (.245, .27, -.28))):
        zz = z(min(x, .2), max(y0, .15)); beard += [lk(f"beard{i}", [(x, y0, zz-.01, .050), (x*1.15, .02+.05*i, .35-.05*i, .092-.006*i), (x*1.05, y1*.45*L_, .395-.045*i, .082), (x*.76, y1*.8*L_, .425-.04*i, .054), (x*.45, y1*L_, .435-.035*i, .014)], CL if i % 2 else C),
                                                         cut_(f"part{i}", [(x*.62, .06+.05*i, .470-.055*i, .014), (x*.62, -.12+.05*i, .515-.05*i, .018), (x*.52, y1*.62*L_+.03, .500-.04*i, .015)])]
    beard += [lk("sideburn", [(.285, .50, .03, .036), (.280, .36, .10, .050), (.240, .22, .18, .058)], C, .02), lk("moustache", [(.012, .272, z(.012, .272)+.020, .034), (.075, .248, z(.075, .25)+.030, .046), (.150, .165, z(.14, .19)+.040, .038), (.195, .03, .335, .030), (.205, -.08, .345, .012)], CL, .006), cut_("moustache_line", [(.050, .270, z(.05, .27)+.060, .010), (.115, .220, z(.115, .22)+.070, .013), (.165, .130, z(.14, .19)+.070, .011)])]
    out = [f, P.headgrp("Beard", beard), P.headgrp("Brows", [spl("eyebrow", [(.040, .592, z(.04, .588)+.012, .022), (.120, .632, z(.12, .62)+.012, .030), (.210, .622, z(.21, .61)+.008, .026), (.275, .575, z(.25, .575)-.01, .013)], CL, .004, **m)])]
    if hair:
        mane = [*hair_cap(C, DKC, grow=.050, line=.84, temple=.30, back=.05, part=0, strands=5)]
        mane += [spl("back", [(0, .55, -.38, .16), (0, .25, -.40, .18), (0, -.05, -.38, .15)], C, .03)]
        for i, (x, zz) in enumerate(((.310, .02), (.345, -.13), (.300, -.27), (.140, -.42))): mane += [lk(f"mane{i}", [(x*.95, .62, zz, .070), (x*1.10, .34, zz-.01, .088), (x*1.18, .04, zz+.01, .080), (x*1.10, -.18, zz+.06, .050), (x*1.18, -.30, zz+.09, .014)], CL if i % 2 else C, .010)]
        for i, (x, zz) in enumerate(((.402, .03), (.440, -.13), (.375, -.33))): mane.append(cut_(f"mane_cut{i}", [(x*.96, .44, zz, .014), (x*1.07, .18, zz, .018), (x*1.06, -.08, zz+.03, .014)]))
        out.append(P.headgrp("Mane", mane))
    if band: out.append(P.headgrp("Band", [S("cylinder", "o", [0, .765, -.075], [.78, .085, .94], CL, round=.25), S("cylinder", "i", [0, .765, -.075], [.60, .3, .76], CL, mode="sub"), ball("boss", [0, .770, .385], [.12, .12, .08], CL), *[box(f"n", [0, .765, -.075], [.030, .2, 2], DKC, mode="seam", blend=.010, repeat=rad(9, .0001))][:0]]))
    return out
def raven(n, at, yaw, s, C, CL, DKC, head=20):
    """Carved raven on its perch, looking along +z; s: height."""
    m = dict(mirror="x"); b = [spl("body", [(0, .16, -.20, .10), (0, .34, -.10, .185), (0, .54, .02, .185), (0, .70, .09, .135)], C), spl("tail", [(0, .20, -.20, .10), (0, .06, -.38, .085), (0, -.06, -.52, .060)], C, .04), ball("thigh", [.09, .16, .02], [.13, .24, .17], C, blend=.04, **m), ball("throat", [0, .66, .15], [.20, .26, .18], C, blend=.04)]
    wing = [spl("wing", [(.150, .60, .05, .085), (.190, .42, -.06, .110), (.150, .20, -.26, .080), (.075, .02, -.48, .030)], CL, .008, **m), *[spl(f"feather{i}", [(.225+.03*(1-i), .55-.10*i, .06-.04*i, .015), (.285-.012*i, .37-.09*i, -.10-.03*i, .024), (.222-.03*i, .18-.06*i, -.29-.03*i, .018)], DKC, .003, mode="sub", **m) for i in range(3)], *[spl(f"chest{i}", [(.0, .50-.10*i, .250-.03*i, .018), (.05, .53-.10*i, .235-.03*i, .020), (.10, .57-.10*i, .175-.03*i, .012)], DKC, .003, mode="sub", **m) for i in range(3)]]
    h = [ball("skull", [0, 0, .01], [.25, .24, .29], C), spl("beak", [(0, .0, .10, .076), (0, .0, .20, .056), (0, -.025, .29, .034), (0, -.060, .335, .013)], CL, .015), spl("gape", [(0, -.030, .35, .011), (.040, -.032, .22, .012), (.105, -.020, .10, .011)], DKC, .002, mode="sub", **m), cyl("eye_o", [.110, .035, .085], .034, .09, DKC, axis="x", mode="sub", **m), ball("eye", [.106, .035, .085], [.036]*3, CL, **m)]
    feet = [spl(f"toe{i}", [(.085, .06, .03, .032), (.085+.035*i, .02, .11, .030), (.085+.055*i, -.02, .19, .020)], CL, .004, **m) for i in (-1, 0, 1)]
    return grp(n, [grp("body", [*b, *wing, *feet]), grp("head", h, at=[0, .84, .13], rotate=[8, head, 0], blend=.05)], at=R(at), rotate=[0, yaw, 0], size=s)


def statue_odin_throne():
    C, CL, CD, K = "#70462c", "#94633f", "#573521", "#2e1b11"
    g = V(-.40, 1.02, .30)
    P = Person(1.80, "m", 1.18, pelvis=dict(at=(0, -.02), drop=.425, rot=(-4, 0, 0)), chest=(2, 4, 2), head=(4, 16, -2), head_size=1.24, feet=dict(L=dict(ankle=(.185, .09, .44), yaw=14), R=dict(ankle=(-.175, .09, .36), yaw=-16)), knees=dict(L=(.25, 1, .6), R=(-.25, 1, .6)),
               hands=dict(R=dict(grip=g, along=(0, 1, 0), r=.026, fwd=(-.25, 0, 1)), L=dict(at=(.205, .665, .27), fwd=(-.05, -.30, 1), palm=(0, -1, -.25), pose="flat")), elbows=dict(R=(-1, -.8, -.2), L=(1, -.2, -.5)))
    P.report(); w = P.J["waist"]
    # robe: chest, sleeves, a lap and a falling front, cut by long folds
    tor = P.torso(C, .030); sl = {q: P.arm_tube(q, 0, r=[.082, .086, .080, .078, .074], over=-.03) for q in "LR"}
    lap = [Tube([P.leg_tube(q, 0, r=[.145, .135, .118, .108, .100]).at(u) for u in np.linspace(0, .97, 8)]).shape("over_leg"+q, C, .05) for q in "LR"]
    robe = [*tor, *[sl[q].shape("sleeve"+q, C, .03) for q in "LR"], *lap, ball("lap", [0, .53, .17], [.40, .22, .46], C, blend=.06), box("front", [0, .32, .33], [.34, .50, .22], C, round=.5, blend=.05), box("hem", [0, 1.155, 0], [4, 2, 4], C, mode="intersect", blend=.012)]
    F = Skin2([x for x in robe if x["name"] != "hem"]); fr = front; folds = []
    for i, (x, y0, x1) in enumerate(((-.235, .44, -.240), (-.120, .45, -.110), (-.025, .49, -.030), (.085, .46, .090), (.225, .44, .250))): folds.append(groove(f"fold{i}", F, fr, [(x, y0), ((x+x1)/2+.01, (y0+.2)/2+.03), (x1, .20), (x1, .13)], [.012, .021, .024, .022], K, .020, blend=.010))
    sd = side(); folds += [groove(f"thigh_fold{i}", F, sd, [(.02+.09*i, .66-.01*i), (.07+.10*i, .56), (.08+.11*i, .45)], [.010, .016, .010], K, .013, blend=.008, **M) for i in range(3)]
    hem = grp("hem_band", [*pp.bigger([x for x in robe if x["name"] in ("over_legL", "over_legR", "front")], .010, CL), box("band", [0, .185, 0], [2, .045, 2], CL, mode="intersect")])
    folds += [sl[q].ring(f"sleeve_fold{q}{i}", u, .014, C, a0=70+30*i, a1=270+30*i, slant=(.06, -.06)[i % 2], fade=True) for q in "LR" for i, u in enumerate((.52, .66, .80))]+[sl[q].cuff("cuff"+q, 1, .05, .010, CL, bore=.052, dark=K) for q in "LR"]
    belt = [P.belt(tor, CL, .125, .060, .016)]; f, a = Coat(tor, (w[0], w[2])).frame(4, .535+.045+.125, .022); belt.append(grp("buckle", [box("o", [0, 0, 0], [.095, .105, .030], CL, round=.35), box("i", [0, 0, .01], [.050, .060, .1], K, mode="sub", round=.2)], at=f, rotate=a))
    # cape over both shoulders, pinned on his right, its edge cut crisp
    ys = P.on("chest", (0, .33, 0)); cx, cy, cz = ys
    shell = pp.bigger([tor[0], *[x for x in tor if x["name"].startswith("deltoid")], *[Tube([sl[q].at(u) for u in (0, .15, .30, .45)]).shape("over"+q, C, .05) for q in "LR"]], .034, CL)
    low = lambda g, y: grp("hem_cut", [box("low", R([cx, cy+1-y, cz]), [3, 2, 3], CL, rotate=[0, 0, 0]), ], mode="intersect", blend=g)
    cape = grp("Cape", [*shell, ball("collar", R([cx, cy+.035, cz+.005]), [.36, .16, .33], CL, blend=.05), low(.008, .245)])
    KC = Skin2(shell); av = around(cz, cx); cf = [groove(f"cape_fold{i}", KC, front, [(cx-.135+.03*u[0], cy-.075+.03*u[1]), *q], [.010, .017, .019, .012], K, .014, blend=.008) for i, (u, q) in enumerate((((1, .3), [(cx-.03, cy-.075), (cx+.10, cy-.10), (cx+.22, cy-.15)]), ((1, -.3), [(cx-.05, cy-.115), (cx+.05, cy-.16), (cx+.15, cy-.225)]), ((.8, -.8), [(cx-.085, cy-.14), (cx-.03, cy-.19), (cx+.03, cy-.235)]), ((0, -1), [(cx-.13, cy-.15), (cx-.115, cy-.19), (cx-.10, cy-.235)])))]
    q, nn = on(KC, front, (cx-.135, cy-.075)); brooch = curl_disc("brooch", .052, CL, .05, 1.3, 90); brooch = grp("brooch", [brooch], at=R(q), rotate=frame(nn, (0, 1, 0)))
    cape["children"] += cf
    shoes = [x for q in "LR" for x in P.shoe(q, CD)[0]]
    head = bearded(P, C, CL, K, 1.05, one_eyed=True)
    # spear, butt on the base
    sx, sz = g[0], g[2]; spear = [spl("shaft", [(sx, -.01, sz, .028), (sx, .7, sz, .026), (sx, 1.40, sz, .026), (sx, 1.66, sz, .028)], CL), cyl("socket", [sx, 1.655, sz], .042, .10, CL, round=.2), cyl("ring", [sx, 1.60, sz], .048, .030, CD, round=.5),
              grp("blade", [grp("plate", [box("p", [0, .17, 0], [.4, .44, .034], CL), *[box(f"c{i}", [s*x, y, 0], [.30, .60, 1], CL, mode="sub", rotate=[0, 0, s*r]) for s in (-1, 1) for i, (x, y, r) in enumerate(((.168, .33, 13), (.200, -.12, -22)))]]), spl("rib", [(0, .0, 0, .024), (0, .2, 0, .023), (0, .34, 0, .014)], CL, .008)], at=[sx, 1.69, sz], rotate=[0, 25, 0])]
    # high seat: posts, boarded sides, tall back with a ring chain, ravens on the posts
    X, Zb, Zf = .40, -.30, .20; YB = 1.42
    seat = [box("seat", [0, .225, (Zb+Zf)/2], [2*X, .45, Zf-Zb+.06], CD, bevel=.02), box("back", [0, .78, Zb], [2*X, 1.24, .085], C, bevel=.015), cyl("back_top", [0, 1.32, Zb], .40, .085, C, axis="z"), box("post_back", [X, .72, Zb], [.13, 1.44, .14], CL, bevel=.02, mirror="x"), box("cap_back", [X, 1.455, Zb], [.17, .055, .18], CD, bevel=.012, mirror="x"),
            box("post_front", [X, .37, Zf], [.12, .74, .12], CL, bevel=.02, mirror="x"), grp("arm", [box("arm", [X, .72, (Zb+Zf)/2], [.10, .075, Zf-Zb], CL, bevel=.015), curl_at("arm_curl", [X, .735, Zf+.03], .072, .13, CL, K)], mirror="x"), box("side", [X, .36, (Zb+Zf)/2], [.05, .68, Zf-Zb], CD, mirror="x"), grp("back_line", [grp("o", [archshape("o", .335, .3, 1.32, .05, K, Zb+.05)]), archshape("i", .315, 0, 1.32, 1, K, Zb, mode="sub")], mode="sub"),
            *[grp(f"line{i}", [box("o", [0, y, (Zb+Zf)/2], [2*X+.3, .016, 1.2], K)], mode="sub") for i, y in enumerate(())]]
    zz = lambda s, t: (Zb+.10+(Zf-Zb-.20)*t, .30+s*.115); side_ = grp("side_carving", [ribbons("chain", chain(3, lambda s, t: (s*.17, (-.5+t)*.62), .026, a=.80, rings=[1, 2], ring=.66), lambda u, v, h: (u, v, h), CL, [box("planed", [0, 0, .022-.2], [3, 3, .4], CL)], gap=.30)], at=[X+.026, .36, (Zb+Zf)/2], rotate=[0, 90, 0])
    seat.append(grp("sides", [box("panel", [X, .235, (Zb+Zf)/2], [.06, .29, .43], K, mode="sub"), side_], mirror="x")); seat[-1] = grp("sides", [side_], mirror="x")
    backc = grp("back_carving", [ribbons("chain", chain(5, lambda s, t: (s*.20, (-.5+t)*.98), .032, a=.80, rings=[], ring=.62), lambda u, v, h: (u, v, h), CL, [box("planed", [0, 0, .026-.2], [3, 3, .4], CL)], gap=.30)], at=[0, .86, Zb-.043], rotate=[0, 180, 0])
    rav = [raven("raven_l", (X, 1.50, Zb+.01), -28, .36, C, CL, K, -24), raven("raven_r", (-X, 1.50, Zb+.01), 34, .36, C, CL, K, 20)]
    # base: a hewn block
    base = [box("base", [0, -.095, .10], [1.10, .19, 1.14], CD, bevel=.03), grp("base_line", [box("o", [0, -.145, .10], [2, .018, 2], K), box("i", [0, -.145, .10], [1.07, 1, 1.11], K, mode="sub")], mode="sub"), *[gridscoops(f"tool{i}", at, [0, t, 0], w_, .10, n, 1, CD, .05, .010) for i, (at, t, w_, n) in enumerate((([0, -.07, .10+.57+.015], 0, .98, 8), ([.55+.015, -.07, .10], 90, 1.02, 8), ([-.565, -.07, .10], -90, 1.02, 8), ([0, -.07, .10-.585], 180, .98, 8)))]]
    all_ = [*base, *seat, backc, *rav, grp("Robe", [*robe, *folds]), hem, *belt, cape, brooch, *shoes, P.hand("R", C)[0], P.hand("L", C)[0], *P.neck(C), *head, *spear]
    s = 1.20; about = ("A wooden god on his high seat, carved from dark oak. Mass: a seated posed body under a long robe; robe, lap and front are one blended mass clipped level at the hem, with long folds cut in at different depths. A short cape with a crisp edge, its folds fanning out from a disc brooch. Face: heavy brow, one open drilled eye, the other shut under a scar, moustache and a long beard in locks with cut partings. "
             "Right hand grips a spear that stands on the base, left hand rests on the knee. Seat: posts, curled arms, ring chains on the sides and back; a raven on each back post looks to him. Base with a row of adze scoops. The figure is not mirrored; the seat is.")
    return about, tags("statue", ["odin", "wotan", "norse god", "wooden god", "allfather", "viking idol", "seated god"], "ground", {"Wood": {"material": "oak", "finish": ["carved"], "condition": ["weathered"]}}, depicts="god", setting=["temple", "town"]), [L("Wood", [grp("Statue", all_, at=[0, .19*s, -.10*s], size=s)], .7)]
def statue_thor_goats_wood(): return statue_thor_goats(True)
def curl_at(n, at, r, d, C, g):
    """A volute seen from both sides, axis x."""
    from he02 import spiral as spi
    return grp(n, [cyl("boss", [0, 0, 0], r, d, C, axis="x", round=.25), *[spl(f"s{j}", [(j*(d/2+.002), y, z, .0105) for z, y in spi(0, 0, r*.76, r*.18, 1.3, 90, 1, 8)], g, .002, mode="sub") for j in (-1, 1)]], at=R(at))


def goat(C, CL, K):
    """Sturdy he-goat facing +z, withers at .80, striding a little. In one list."""
    t = .062; h_ = dict(r=.058, h=.085, cloven=True, horn=CL)
    J = lambda s, dz: dict(top=(s*.06, .74, .22), sho=(s*.105, .59, .31), elb=(s*.105, .50, .20), wri=(s*.105, .30, .22+dz*.5), fet=(s*.105, .135, .21+dz), foot=(s*.105, 0, .235+dz))
    Q = lambda s, dz: dict(hip=(s*.075, .70, -.24), but=(s*.085, .64, -.38), sti=(s*.115, .50, -.20), hock=(s*.105, .30, -.375+dz*.6), fet=(s*.105, .135, -.34+dz), foot=(s*.105, 0, -.315+dz))
    legs = [foreleg("fl", J(1, .05), t, C, hoof=h_), foreleg("fr", J(-1, -.05), t, C, hoof=h_), hindleg("hl", Q(1, -.05), t, C, hoof=h_), hindleg("hr", Q(-1, .05), t, C, hoof=h_)]
    body = [*trunk([(.58, .28, .165), (.57, .08, .185), (.58, -.14, .185), (.62, -.31, .150)], [(.74, .22, .07), (.72, 0, .06), (.73, -.24, .07)], C), spl("neck", [(0, .62, .26, .145), (0, .76, .36, .118), (0, .90, .43, .092)], C, .05), *[x for a, _ in legs for x in a]]
    F = Skin2([x for x in body if "points" in x or x.get("brush") in ("sphere",)])
    pelt = [*[fur(f"flank{i}", F, side(), [(z, y), (z-.02, y-.09), (z-.045, y-.17)], .034, CL if i % 2 else C, .5, .010, **M) for i, (z, y) in enumerate(((.22, .52), (.10, .50), (-.02, .50), (-.13, .51)))], *[groove(f"hair{i}", F, side(), [(z, y), (z-.03, y-.07), (z-.035, y-.13)], .012, K, .011, **M) for i, (z, y) in enumerate(((.20, .68), (.08, .69), (-.04, .69), (-.16, .69), (-.28, .68)))],
            spl("chest_tuft", [(0, .62, .41, .055), (0, .52, .43, .050), (0, .42, .41, .014)], CL, .012), spl("tail", [(0, .70, -.42, .045), (0, .77, -.49, .042), (0, .84, -.49, .014)], CL, .015)]
    m = M; hd = [spl("skull", [(0, .0, .0, .30), (0, -.02, .35, .23), (0, -.07, .72, .150), (0, -.10, .95, .135)], C), ball("jowl", [0, -.18, .15], [.42, .42, .55], C, blend=.08), ball("eye_ridge", [.18, .10, .22], [.20, .18, .28], C, blend=.06, **m),
                 cyl("eye_hole", [.265, .07, .26], .075, .12, K, axis="x", mode="sub", **m), ball("eye", [.232, .07, .26], [.10, .11, .11], CL, **m), spl("mouth", [(0, -.165, 1.10, .024), (.09, -.170, .97, .024), (.14, -.14, .76, .022)], K, .004, mode="sub", **m), ball("nostril", [.075, -.055, 1.05], [.06, .05, .09], K, mode="sub", **m),
                 spl("beard", [(0, -.24, .70, .095), (0, -.46, .72, .090), (0, -.70, .64, .025)], CL, .03), grp("ear", [spl("shell", [(.24, .12, -.02, .08), (.46, .10, -.08, .095), (.66, .02, -.10, .025)], C), spl("cup", [(.34, .12, .02, .03), (.47, .10, .03, .05), (.58, .04, -.01, .025)], K, .01, mode="sub")], **m),
                 spl("horn", [(.11, .22, .05, .115), (.15, .55, -.03, .108), (.20, .80, -.28, .090), (.26, .84, -.60, .066), (.32, .66, -.84, .030)], CL, .015, **m), *[spl(f"horn_ring{i}", [(x-r*.75, y+.4*r, z+r*.95, .024), (x, y+r*.75, z+r*.75, .026), (x+r*.75, y+.4*r, z+r*.95, .024)], K, .005, mode="sub", **m) for i, (x, y, z, r) in enumerate(((.12, .36, .02, .115), (.145, .52, -.02, .11), (.165, .66, -.11, .10), (.20, .78, -.26, .092)))]]
    head = grp("Head", hd, at=[0, .955, .465], rotate=[30, 8, 0], size=.27, blend=.02)
    return [*body, *[x for _, b in legs for x in b], *pelt, head]


def thor(C, CL, K):
    gl, gr = V(.150, 1.015, .355), V(-.030, .815, .365); al = un(gl-gr)
    P = Person(1.80, "m", 1.28, pelvis=dict(at=(0, -.12), drop=.20, rot=(-4, 0, 0)), chest=(3, 4, 0), head=(4, 10, 0), head_size=1.26, feet=dict(L=dict(ankle=(.20, .47+.085, .30), yaw=16), R=dict(ankle=(-.20, .47+.085, .30), yaw=-16)), knees=dict(L=(.45, 1, .5), R=(-.45, 1, .5)),
               hands=dict(L=dict(grip=gl, along=al, r=.030, fwd=(-.8, .3, .5)), R=dict(grip=gr, along=al, r=.030, fwd=(.8, -.2, .6))), elbows=dict(L=(1, -.7, -.3), R=(-1, -.7, -.3)))
    P.report(); tor = P.torso(C, .024); w = P.J["waist"]
    sl = {q: P.arm_tube(q, .016) for q in "LR"}; short = {q: Tube([[*sl[q].at(u)[:3], r_] for u, r_ in ((0, .085), (.22, .090), (.42, .086))], sl[q].ref) for q in "LR"}
    legs = [P.leg_tube(q, .024).shape("leg"+q, C, .04) for q in "LR"]; kilt = [Tube([P.leg_tube(q, .050).at(u) for u in np.linspace(0, .46, 5)]).shape("kilt"+q, C, .05) for q in "LR"]
    body = [*tor, *legs, *kilt, ball("lap", [0, .82, .10], [.34, .20, .36], C, blend=.06), *[sl[q].shape("arm"+q, C, .03) for q in "LR"], *[short[q].shape("sleeve"+q, C, .02) for q in "LR"]]
    TF = Skin2(tor); body += [groove(f"tunic_fold{i}", TF, front, p_, [.012, .019, .012], K, .015, blend=.008) for i, p_ in enumerate(([(-.19, 1.17), (-.10, 1.08), (-.03, 1.03)], [(-.20, 1.08), (-.12, 1.00), (-.05, .97)], [(.19, 1.17), (.10, 1.09), (.04, 1.05)], [(-.17, .99), (-.11, .945), (-.05, .93)]))]
    trim = [*[short[q].band("sleeve_band"+q, .97, .040, .010, CL) for q in "LR"], *[sl[q].band("bracer"+q, .84, .085, .012, CL) for q in "LR"], *[P.leg_tube(q, .024).wrap("leg_wrap"+q, .60, .97, 4, .017, CL) for q in "LR"], P.belt(tor, CL, .105, .075, .018)]
    KT = Coat(tor, (w[0], w[2])); f, a = KT.frame(4, P.pelvis_[0][1]+.105, .024); trim.append(grp("buckle", [cyl("disc", [0, 0, 0], .066, .040, CL, axis="z", round=.3), cyl("ring", [0, 0, .02], .040, .03, K, axis="z", mode="seam", blend=.010)], at=f, rotate=a))
    shoes = [x for q in "LR" for x in P.shoe(q, CL)[0]]
    hat = P.headgrp("Hat", [lathe("cone", [0, 0, 0], [[.40, .70], [.435, .74], [.435, .82], [.40, .86], [.365, 1.02], [.285, 1.24], [.180, 1.47], [.085, 1.64], [.030, 1.70]], CL), cyl("rim_line", [0, .885, 0], .6, .034, K, mode="seam", blend=.026), cyl("rim_line2", [0, 1.02, 0], .6, .034, K, mode="seam", blend=.024)]); hat["children"] = [grp("tilt", hat["children"], at=[0, 0, -.07], rotate=[-5, 0, 0])]
    head = bearded(P, C, CL, K, .95, hair=False, band=False)+[P.headgrp("Mane", [spl("back", [(0, .60, -.34, .17), (0, .25, -.38, .18), (0, -.02, -.36, .12)], C), *[spl(f"mane{i}", [(x*.95, .62, z, .080), (x*1.1, .32, z-.01, .092), (x*1.16, .04, z+.02, .070), (x*1.2, -.10, z+.05, .018)], CL if i % 2 else C, .012, **M) for i, (x, z) in enumerate(((.315, -.02), (.310, -.20), (.16, -.38)))]])]
    M_ = basis(al, (0, 0, 1)); ham = [place_("Hammer", M_, gr, [spl("haft", [(0, -.13, 0, .034), (0, .15, 0, .030), (0, .42, 0, .031)], CL), ball("pommel", [0, -.15, 0], [.10, .075, .10], CL), box("head", [0, .50, 0], [.40, .175, .175], C, bevel=.030), *[box(f"collar{i}", [s*.135, .50, 0], [.036, .200, .200], CL, bevel=.014) for i, s in enumerate((-1, 1))], cyl("collar_low", [0, .400, 0], .058, .045, CL, round=.3),
                                                 curl("face", (0, .50, .088), [0, 0, 0], .060, .03, CL, K, turns=1.4, w=.013), curl("face_back", (0, .50, -.088), [0, 180, 0], .060, .03, CL, K, turns=1.4, w=.013)])]
    return [grp("Body", body), *trim, *shoes, P.hand("L", C)[0], P.hand("R", C)[0], *P.neck(C), *head, hat, *ham]


def statue_thor_goats(wood=False):
    C, CL, K, CD = ("#8d6034", "#a87842", "#3a2415", "#6d4726") if wood else ("#93733f", "#b08d50", "#3a2d1b", "#775d36")
    zg = 1.30
    team = grp("goats", [grp("g", goat(C, CL, K), at=[.36, 0, zg], rotate=[0, 6, 0])], mirror="x")
    # cart: floor, curled side boards, seat, axle and two wheels, pole and yoke
    ax, r = -.12, .43
    prof = lambda n, x, t, c, g, **k: grp(n, [box("plank", [x, .66, -.04], [t, .52-2*g, .92-2*g], c), cyl("sweep", [x, 1.08, .24], .42+g, 1, c, axis="x", mode="sub")], **k)
    cart = [box("floor", [0, .43, -.02], [.84, .09, 1.02], CD, bevel=.015), grp("side", [prof("board", .42, .075, C, 0), grp("field", [prof("in", .465, .05, K, .055)], mode="sub"), curl_at("curl_back", [.42, .93, -.45], .105, .11, CL, K), curl_at("curl_front", [.42, .70, .43], .080, .11, CL, K)], mirror="x"),
            box("back", [0, .68, -.47], [.80, .46, .07], C, bevel=.015), box("seat", [0, .60, -.24], [.78, .27, .44], CD, bevel=.02), cyl("axle", [0, r, ax], .055, 1.30, CD, axis="x"),
            grp("wheel", [grp("rim", [cyl("o", [0, 0, 0], r, .085, C, axis="x", round=.15), cyl("i", [0, 0, 0], r-.095, 1, C, axis="x", mode="sub")]), cyl("tyre_line", [0, 0, 0], r-.045, .2, K, axis="x", mode="seam", blend=.010), grp("spokes", [box("spoke", [0, 0, 0], [.055, .062, r-.08], CL, bevel=.012, repeat=rad(6, r*.5, "x"))]), cyl("hub", [.01, 0, 0], .098, .17, CL, axis="x", round=.25), cyl("cap", [.10, 0, 0], .050, .06, C, axis="x", round=.4)], at=[.575, r, ax], mirror="x"),
            spl("pole", [(0, .43, .40, .045), (0, .50, .80, .042), (0, .70, 1.25, .042), (0, .86, 1.62, .042), (0, .97, 1.72, .040)], CD), spl("yoke", [(0, .845, 1.56, .046), (.18, .865, 1.56, .044), (.36, .915, 1.56, .046), (.54, .88, 1.55, .040), (.60, .92, 1.55, .028)], CL, .01, mirror="x")]
    base = [box("base", [0, -.075, .52], [1.62, .15, 2.62], CD, bevel=.035), grp("base_line", [box("o", [0, -.105, .52], [3, .020, 4], K), box("i", [0, -.105, .52], [1.585, 1, 2.585], K, mode="sub")], mode="sub")]
    base += [gridscoops(f"tool{i}", at, [0, t, 0], w_, .075, n, 1, CD, .05, .011) for i, (at, t, w_, n) in enumerate((([0, -.052, .52+1.31+.014], 0, 1.44, 9), ([.81+.014, -.052, .52], 90, 2.44, 15), ([-.824, -.052, .52], -90, 2.44, 15), ([0, -.052, .52-1.324], 180, 1.44, 9)))]
    f = .172; mat = {"material": "oak", "finish": ["carved"]} if wood else {"material": "bronze"}; ly = "Wood" if wood else "Bronze"
    about = ("A small god in his goat cart. Mass: a bearded man in a tall cone hat sits in a two-wheeled cart and holds a short-hafted hammer across his chest with both hands; two goats stand before him under one yoke. All on one block. Repeats: spokes, base scoops; the goats, wheels and cart sides are one, mirrored in x, the god is posed. "
             "Cut: wheel openings, sunk side panels with curled ends, eyes, mouth, beard and hair partings, horn rings, cloven hooves. Added: belt disc, arm rings, leg wraps, big swept horns, flank locks.")
    return about, tags("figurine" if not wood else "statue", ["thor", "thunder god", "norse god", "thor's chariot", "goat chariot", "viking figurine", "hammer god"], "surface", {ly: mat}, depicts="god", setting=["temple", "home"]), [L(ly, [grp("Group", [*base, team, *cart, grp("Thor", thor(C, CL, K))], at=[0, .15*f, -.52*f], size=f)], .7 if wood else .42, 0 if wood else 1)]


N, C_ = "norse/", "celtic/architecture/"
TYPES = {"hall_mead": N+"architecture/buildings", "boathouse_naust": N+"architecture/buildings", "lintel_beast": C_+"doors", "corbel_horse": C_+"brackets", "statue_odin_throne": N+"props/statues", "statue_thor_goats": N+"props/statues", "statue_thor_goats_wood": N+"props/statues"}
NUM = {"lintel_beast": "c02", "statue_thor_goats_wood": "c02"}; DIR = {"statue_thor_goats_wood": "statue_thor_goats"}
if __name__ == "__main__":

    for t in sys.argv[1:] or TYPES:
        about, tg, layers = globals()[t](); d = ROOT/TYPES[t]/DIR.get(t, t)/"candidates"; d.mkdir(exist_ok=True); json.dump(clean({"about": about, "tags": tg, "layers": layers}), open(d/f"{NUM.get(t, 'c01')}.json", "w"), indent=1, default=float)
        n = lambda x: sum(n(q) for q in x["children"]) if "children" in x else 1
        print(t, NUM.get(t, "c01"), sum(n(x) for l in layers for x in l["shapes"]), "shapes", {l["name"]: sum(n(x) for x in l["shapes"]) for l in layers})
