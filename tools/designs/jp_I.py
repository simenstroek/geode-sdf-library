"""Japanese set, batch I (tomb, ice house, dance stage).  python tools/designs/jp_I.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *
from sdfkit import _arc

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST, VOID = "#9a9c94", "#7d8079", "#5f635f", "#2e312f"
EARTH, EARTH2, MOSS, MOSS2 = "#6b5338", "#59452f", "#6f8a45", "#5f7a3b"
VERM, IRON, GOLD, STRAW, WHITE = "#b8432f", "#3b3f45", "#c39a3c", "#d9bf7a", "#e6dfcd"


def rock(n, at, size, c, cuts, rot=(0, 0, 0), face=None):
    """A block with some edges knocked off by tilted planes. cuts: (edge axis, side, side, bite, angle)."""
    w, h, d = size; half = (w/2, h/2, d/2)
    kids = [box("block", [0, 0, 0], size, c)]
    for i, (ax, a, b, s, ang) in enumerate(cuts):
        k = "xyz".index(ax); u, v = [j for j in range(3) if j != k]
        p = [0, 0, 0]; p[u] = a*half[u]; p[v] = b*half[v]
        sz = [s, s, s]; sz[k] = max(size)*2
        r = [0, 0, 0]; r[k] = ang
        kids.append(box(f"bite{i}", p, sz, c, mode="sub", rotate=r))
    if face:
        rx, ry = face; t = math.radians
        nx, ny, nz = math.sin(t(ry))*math.cos(t(rx)), -math.sin(t(rx)), math.cos(t(ry))*math.cos(t(rx))
        off = d/2 - .07 + 2
        kids.append(box("facet", [nx*off, ny*off, nz*off], [4, 4, 4], c, mode="sub", rotate=[rx, ry, 0]))
    return grp(n, kids, at=at, rotate=list(rot))


T = .15   # turf thickness
TURF_A, TURF_B = "#748f47", "#506a37"


def surf(masses, x, z):
    """Height of the turf surface over (x, z): masses are flattened balls (cx, cz, w, full height, d) centred on the ground."""
    return max((h/2+T)*math.sqrt(max(0, 1-((x-cx)/(w/2+T))**2-((z-cz)/(d/2+T))**2)) for cx, cz, w, h, d in masses)


def mound(masses, earth_cuts, turf_cuts, tongues, gullies, lip=()):
    """Earth core and a turf shell over it: overlapping flattened masses, softly blended."""
    tongues = [(x*.81, max(z, -3.0), l, w, a) for x, z, l, w, a in tongues]
    below = lambda: box("below", [0, -2, 0], [14, 4, 14], EARTH, mode="sub")
    ms = lambda grow, cols: [ball(f"mass{i}", [cx, 0, cz], [w+2*grow, h+2*grow, d+2*grow], cols[i % len(cols)], blend=.35) for i, (cx, cz, w, h, d) in enumerate(masses)]
    earth = grp("Earth", ms(0, [EARTH, EARTH2]) + earth_cuts + [below()])
    turf = ms(T, [TURF_A, TURF_B])
    turf += [grp("hollow", ms(0, [EARTH]), mode="sub")]
    turf += [ball(f"tongue{i}", [x, 0, z], [l, .34, w], TURF_B if i % 2 else TURF_A, rotate=[0, a, 0], blend=.3) for i, (x, z, l, w, a) in enumerate(tongues)]
    turf += turf_cuts
    for i, path in enumerate(gullies):
        pts = [(x, surf(masses, x, z)-.02, z) for x, z in path]
        turf += [{"name": f"gully{i}_{k}", "brush": "cylinder", "from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b], "radius": r, "color": EARTH, "round": 1, "blend": .08, "mode": "sub"}
                 for k, (a, b, r) in enumerate(zip(pts, pts[1:], (.16, .27)))]
    turf += [ball(f"lip{i}", at, size, TURF_A if i % 2 else TURF_B, blend=.2) for i, (at, size) in enumerate(lip)]
    return [earth, grp("Turf", turf + [below()])]


def clumps(masses, spots):
    """Grass: one narrow leaning blade repeated five times round a point."""
    return [grp(f"grass{i}", [lathe("blade", [0, .2, 0], [[.055, -.24], [.07, -.04], [.012, .28]], "#8ea653" if i % 2 else "#a0ad5c", rotate=[24, 0, 8])],
                at=[x, surf(masses, x, z)-.24, z], repeat=rad(5, .09)) for i, (x, z) in enumerate(spots)]


def buried(masses, spots):
    """Half-sunk boulders: a block with one edge and one face sliced by tilted planes."""
    cut = [[("z", 1, 1, .34, 38)], [("z", -1, 1, .3, 55)], [("x", 1, 1, .3, 40)]]
    return [rock(f"sunk{i}", [x, max(surf(masses, x, z)-h*.3, h*.45), z], [w, h, d], ST2 if i % 2 else DKST, cut[i % 3], rot=(rx, ry, rz), face=(-22, 14 if i % 2 else -16))
            for i, (x, z, w, h, d, rx, ry, rz) in enumerate(spots)]


def kofun_entrance():
    Z = .55   # the cut face of the mound
    M = [(0, -1.45, 5.5, 4.7, 4.5), (-1.75, -.9, 3.8, 3.3, 3.4), (1.9, -1.35, 3.6, 2.9, 3.5), (.55, -2.35, 4.3, 3.3, 3.1)]
    passage = lambda: box("passage", [0, .85, Z-1.2], [1.9, 1.9, 4.2], "#101211", mode="sub")
    slant = lambda n, z, c: box(n, [0, 1.5, z+3], [12, 9, 6], c, mode="sub", rotate=[-14, 0, 0])
    bite = lambda n, x, y, z, d: ball(n, [x, y, z], d, EARTH, mode="sub")
    ground = mound(M, [passage(), slant("front_cut", Z+.05, EARTH)],
                   [passage(), slant("lip_cut", Z-.2, TURF_B), bite("bite_a", -2.35, 1.35, .5, [1.1, .8, .9]), bite("bite_b", 2.1, 1.05, .45, [.9, .9, .8]), bite("bite_c", -1.0, 2.25, -.05, [.9, .5, .7])],
                   [(-3.45, -.5, 1.5, .7, 18), (3.35, -1.9, 1.6, .8, -30), (-2.5, -3.2, 1.7, .9, 45), (1.5, -4.2, 1.2, 1.1, 75)],
                   [[(-1.0, -1.9), (-2.3, -1.9), (-3.4, -1.8)], [(1.0, -1.7), (2.2, -1.0), (3.2, -.55)]])
    # forecourt: an irregular earth plate
    ground += [grp("Forecourt", [box("plate", [0, .06, 1.45], [4.4, .12, 2.1], EARTH2, round=.2), cyl("lobe_l", [-1.9, .055, 1.3], 1.0, .11, EARTH2), cyl("lobe_r", [1.8, .065, 1.75], .85, .12, EARTH2),
                                 cyl("lobe_f", [-.35, .05, 2.3], .75, .1, EARTH2), cyl("notch", [1.0, .1, 2.85], .5, .4, EARTH2, mode="sub")]),
               *clumps(M, [(-2.7, -.8), (2.7, -1.1), (1.7, -2.3)])]
    cuts = lambda a, b: [("z", a, 1, .34, 38), ("x", 1, 1, b, 50)]
    stone = [rock("upright_l", [-1.0, .93, Z+.15], [.66, 1.86, .8], ST, [("z", -1, 1, .3, 30), ("y", -1, 1, .2, 45), ("x", 1, 1, .2, 40)], face=(-5, -10)),
             rock("upright_r", [1.0, .93, Z+.15], [.7, 1.86, .76], ST2, [("z", 1, 1, .24, 55), ("y", 1, 1, .24, 40), ("x", 1, 1, .16, 50)], face=(-6, 12)),
             rock("Lintel", [0, 2.19, Z+.1], [3.2, .72, 1.2], ST, [("z", -1, 1, .66, 30), ("z", 1, 1, .46, 58), ("x", 1, 1, .4, 40), ("z", 1, -1, .3, 35), ("y", -1, 1, .34, 40)], rot=(0, 0, -2), face=(16, 6)),
             grp("Passage_lining", [box("side", [.87, .85, Z-1.65], [.24, 1.7, 3.0], ST2, mirror="x"),
                                    box("back", [0, .85, Z-3.22], [1.9, 1.75, .2], "#0b0c0c"),
                                    box("roof", [0, 1.78, Z-1.6], [1.95, .24, 3.0], DKST),
                                    box("joints", [0, .55, Z-1.1], [2.4, .56, .7], VOID, mode="seam", blend=.04, repeat=lin(1, 1, 3, 0, 0, 1.3)),
                                    box("bed", [0, 0, Z-1.6], [2.4, 1.8, 3.6], VOID, mode="seam", blend=.035)]),
             box("cap_a", [.1, surf(M, 0, -1.0)-.18, -1.0], [1.9, .42, .8], ST2, round=.12, rotate=[5, 7, -4]),
             box("cap_b", [-.45, surf(M, -.45, -2.25)-.2, -2.25], [1.35, .4, .75], DKST, round=.14, rotate=[-12, -18, 6]),
             rock("r1", [1.82, .74, Z+.14], [1.05, 1.5, .82], ST, cuts(1, .26), rot=(0, -8, -4), face=(-12, 16)),
             rock("r2", [2.58, .42, Z+.34], [.62, .86, .66], ST2, cuts(-1, .2), rot=(0, 20, 5), face=(-18, -12)),
             rock("r_top", [1.78, 1.7, Z-.05], [.6, .48, .55], DKST, cuts(-1, .2), rot=(0, 8, -12), face=(-24, 8)),
             rock("l1", [-1.72, .56, Z+.2], [.8, 1.14, .8], ST2, cuts(-1, .24), rot=(0, 12, 3), face=(-10, -18)),
             rock("l1_top", [-1.82, 1.5, Z+.02], [1.0, .78, .72], ST, cuts(1, .3), rot=(0, -6, 7), face=(-22, 10)),
             rock("l2", [-2.68, .34, Z+.42], [.95, .7, .72], DKST, cuts(1, .2), rot=(0, -24, -5), face=(-20, -14)),
             rock("Fallen_slab", [1.95, .42, 1.9], [1.35, .28, 1.75], ST, [("y", 1, 1, .5, 40), ("y", -1, -1, .3, 50), ("x", 1, 1, .14, 45)], rot=(4, 24, 13)),
             box("wedge_a", [2.22, .16, Z+.66], [.36, .32, .34], DKST, round=.12, rotate=[8, 35, 20]),
             box("wedge_b", [-2.2, .15, Z+.68], [.42, .3, .34], ST, round=.12, rotate=[-6, -25, -18]),
             box("Threshold", [0, .14, Z+.35], [1.5, .2, .55], ST2, round=.18),
             grp("Flags", [box("flag", [0, 0, 0], [.72, .12, .56], DKST, round=.15)], at=[-.05, .12, 1.75], rotate=[0, 6, 0], repeat=lin(2, 1, 2, .8, 0, .66))]
    stone += buried(M, [(-3.0, -1.1, .9, .7, .7, 8, 25, 10), (2.95, -1.4, .7, .55, .6, -10, -40, -8), (-1.6, -3.5, .75, .6, .6, 0, 60, 12)])
    about = ("Kofun passage tomb mouth. Mass: a low wide mound of four blended flattened earth masses under a .15 m turf shell; two uprights carry one lintel boulder. "
             "Cut: sloping broken front with an irregular turf lip, two erosion gullies, a deep stone-lined passage ending in black. "
             "Added: passage capstones breaking the turf, graded boulders with small wedge stones, half-sunk boulders, grass clumps (one blade repeated), irregular forecourt, fallen closing slab.")
    return about, [L("Stone", stone, .92), L("Ground", ground, 1)]


def himuro_ice_house():
    Z = .6
    M = [(0, -1.45, 5.6, 4.8, 4.5), (-1.67, -.8, 3.6, 3.7, 3.2), (1.76, -1.0, 3.5, 3.5, 3.4), (.3, -2.45, 4.4, 3.2, 3.1)]
    chamber = lambda: box("chamber", [0, .9, Z-.9], [1.6, 1.9, 2.4], "#101211", mode="sub")
    slant = lambda n, z, c: box(n, [0, 1.5, z+3], [12, 9, 6], c, mode="sub", rotate=[-7, 0, 0])
    ground = mound(M, [chamber(), slant("front_cut", Z+.02, EARTH)],
                   [chamber(), slant("lip_cut", Z-.12, TURF_B), ball("bite_a", [-2.7, 1.2, .6], [1.1, .9, .9], EARTH, mode="sub")],
                   [(-3.45, -.6, 1.5, .7, 18), (3.35, -1.9, 1.6, .8, -30), (-2.4, -3.3, 1.7, .9, 45)],
                   [[(-1.0, -1.8), (-2.2, -1.5), (-3.2, -1.2)], [(1.1, -1.9), (2.3, -2.2), (3.2, -2.3)]],
                   lip=[([-1.4, 2.12, Z-.85], [1.9, .8, 1.9]), ([-.2, 2.25, Z-.95], [2.0, .7, 2.0]), ([1.2, 2.12, Z-.8], [2.1, .8, 1.8])])
    ground += [grp("Floor", [box("plate", [0, .05, 1.6], [2.9, .1, 2.5], EARTH2, round=.2), cyl("lobe_l", [-1.6, .045, 1.3], .7, .09, EARTH2),
                             box("drain", [0, .1, 2.1], [.3, .12, 2.6], VOID, mode="sub")]),
               *clumps(M, [(-2.5, -.9), (2.6, -1.1)])]
    # battered retaining wall: one mass, fitted joints cut as seams
    def joints():
        kids = [box("beds", [0, .22, Z-.1], [6, .44, 2], ST2, mode="seam", blend=.045, repeat=lin(1, 4, 1, 0, .88))]
        for i, (w, x0, a) in enumerate(((.74, .1, 9), (.58, -.2, -12), (.66, .28, 7), (.52, 0, -8), (.7, -.1, 10))):
            kids.append(grp(f"heads{i}", [box("head", [0, 0, 0], [w, .44, 2], ST2, rotate=[0, 0, a])], at=[x0, .22+.44*i, Z-.1], mode="seam", blend=.045, repeat=lin(int(4.6/w/2)+2, 1, 1, 2*w)))
        return kids
    face = grp("Retaining_wall", [box("mass", [0, 1.12, Z-.05], [4.5, 2.24, .8], ST),
                                  box("batter", [0, 1.1, Z+.72], [6, 3.4, .5], ST, mode="sub", rotate=[-9, 0, 0]),
                                  box("shoulder", [2.55, 2.45, Z], [1.6, 1.3, 2], ST, mode="sub", mirror="x", rotate=[0, 0, 24]),
                                  *joints(),
                                  box("doorway", [0, .9, Z], [1.66, 1.9, 2], VOID, mode="sub")])
    coping = [box("cap", [.0, 2.3, Z-.18], [.78, .2, .72], DKST, round=.2, repeat=lin(4, 1, 1, .82)),
              box("lintel_stone", [0, 2.03, Z+.08], [2.2, .36, .66], DKST, round=.12)]
    # approach walls stepping down toward the viewer
    approach = grp("Approach", [box("high", [1.45, .66, Z+.72], [.56, 1.32, 1.0], ST),
                                box("low", [1.45, .39, Z+1.72], [.52, .78, 1.0], ST),
                                box("beds", [1.45, .2, Z+1.2], [1, .39, 4], ST2, mode="seam", blend=.04, repeat=lin(1, 2, 1, 0, .78)),
                                box("heads", [1.45, .2, Z+1.0], [1, .39, .5], ST2, mode="seam", blend=.04),
                                box("heads2", [1.45, .59, Z+.75], [1, .39, .6], ST2, mode="seam", blend=.04),
                                box("cap_high", [1.45, 1.38, Z+.72], [.68, .18, 1.02], ST2, round=.25),
                                box("cap_low", [1.45, .83, Z+1.73], [.64, .16, .98], ST2, round=.25),
                                box("end_post", [1.45, .42, Z+2.4], [.58, .84, .42], ST2, round=.2)], mirror="x")
    stone = [face, *coping, approach,
             box("Sill", [0, .12, Z+.3], [1.7, .2, .5], DKST, round=.1),
                          box("drain_edge", [.23, .11, 2.3], [.14, .1, 2.1], ST, round=.2, mirror="x")]
    stone += buried(M, [(-3.0, -1.0, .85, .65, .7, 8, 25, 10), (3.0, -1.2, .75, .6, .6, -10, -40, -8), (-1.7, -3.4, .7, .55, .6, 0, 60, 12)])
    wood = [grp("Frame", [box("jamb", [.72, .97, Z+.16], [.22, 1.62, .42], DKW, mirror="x", round=.06),
                          box("head", [0, 1.73, Z+.19], [1.9, .24, .46], DKW, round=.06),
                          box("peg", [.72, 1.73, Z+.43], [.09, .09, .08], PALE, mirror="x")]),
            grp("Door", [box("leaf", [0, .9, Z+.08], [1.24, 1.5, .16], AGW),
                         box("planks", [0, .9, Z+.16], [.248, 2, .08], DKW, mode="seam", blend=.026, repeat=lin(3, 1, 1, .496)),
                         box("ledge", [0, .48, Z+.17], [1.2, .14, .07], PALE),
                         box("ledge_top", [0, 1.34, Z+.17], [1.2, .14, .07], PALE)])]
    # ice on a small sled beside the door, wrapped in straw
    sled = [box("runner", [0, .14, .24], [1.0, .08, .08], DKW, mirror="z", round=.3),
            box("deck", [0, .22, 0], [.86, .08, .62], AGW),
            box("bale", [-.21, .43, 0], [.38, .34, .52], STRAW, round=.3),
            box("bale_top", [-.05, .73, 0], [.5, .28, .46], STRAW, round=.35, rotate=[0, 12, 0]),
            box("ties", [-.21, .55, 0], [.14, .8, .7], "#8d7a48", mode="seam", blend=.035),
            box("ice", [.24, .43, 0], [.36, .34, .44], "#bfdbe6", round=.06)]
    wood += [grp("Sled", sled, at=[.62, .02, Z+1.15], rotate=[0, 68, 0]),
             grp("Straw_vent", [lathe("bundle", [0, 0, 0], [[.36, -.35], [.27, .05], [.14, .22], [.19, .36], [0, .5]], STRAW),
                                box("stalks", [0, 0, 0], [.035, 1.2, 1], "#8d7a48", mode="seam", blend=.035, repeat=rad(6, .001)),
                                cyl("binding", [0, .2, 0], .19, .09, DKW, round=.3)], at=[.0, surf(M, 0, -1.5)+.22, -1.5])]
    metal = [grp("Straps", [box("strap", [-.2, 0, 0], [.86, .09, .05], IRON, round=.1), cyl("pintle", [-.64, 0, 0], .06, .2, IRON),
                            cyl("nail", [-.2, 0, .03], .028, .04, IRON, axis="z", repeat=lin(3, 1, 1, .27))], at=[0, .925, Z+.18], repeat=lin(1, 2, 1, 0, .41)),
             grp("Pull", [box("hasp", [.38, .93, Z+.18], [.17, .24, .05], IRON, round=.1),
                          grp("ring", [cyl("o", [.38, .87, Z+.23], .12, .05, IRON, axis="z"), cyl("i", [.38, .87, Z+.23], .075, .2, IRON, axis="z", mode="sub")])])]
    about = ("Himuro ice house. Mass: a low wide mound of four blended flattened earth masses under a turf shell that laps over one battered fitted-stone retaining wall. "
             "Cut: erosion gullies, broken turf edges, the doorway into a black chamber, a drain channel running out at the front. "
             "Wing walls mirrored; ledged plank door with iron straps; straw-packed vent; sled of straw-wrapped ice; half-sunk boulders and grass clumps.")
    return about, [L("Ground", ground, 1), L("Stone", stone, .92), L("Wood", wood, .8), L("Metal", metal, .4, 1)]


def straw_rope(at):
    lobe = lambda: ball("lobe", [0, 0, 0], [.13, .23, .17], STRAW, rotate=[0, 0, 38])
    mid = grp("mid", [lobe()], repeat=lin(17, 1, 1, .09))
    end = grp("end", [grp("run", [lobe()], repeat=lin(18, 1, 1, .09))], at=[1.55, .08, 0], rotate=[0, 0, 6])
    return grp("Shimenawa", [mid, grp("sides", [end], mirror="x")], at=at)


def stage_kagura():
    FL = 1.0                 # deck top
    PX, PZ = 2.45, 1.85      # post lines
    PT = FL+3.1              # post top
    A, B, H = 2.85, 2.2, 1.5
    BY = PT+.42              # top of the eave beams
    eave = BY+.08
    roof = hip_roof("Roof", A, B, H, "#6d7787", "#59626f", at=(0, eave, 0), pitch=.3, course=.36)
    deck = [box("deck", [0, FL-.07, 0], [5.5, .14, 4.3], PALE),
            box("boards", [0, FL, 0], [.34, .3, 5], AGW, mode="seam", blend=.025, repeat=lin(8, 1, 1, .68)),
            box("fascia_fb", [0, FL-.21, 2.1], [5.56, .2, .16], DKW, mirror="z"),
            box("fascia_side", [2.7, FL-.21, 0], [.16, .2, 4.36], DKW, mirror="x"),
            grp("Short_posts", [cyl("stub", [0, .44, 0], .13, .66, AGW)], repeat=lin(5, 1, 3, 1.28, 0, 1.95)),
            ]
    # one corner: post, stepped bracket, arms
    corner = grp("Corners", [box("post", [PX, (FL+PT)/2, PZ], [.26, PT-FL, .26], VERM, round=.08),
                             box("block", [PX, PT+.04, PZ], [.46, .2, .46], DKW),
                             box("arm_x", [PX-.12, PT+.2, PZ], [.9, .13, .18], VERM),
                             box("arm_z", [PX, PT+.2, PZ-.1], [.18, .13, .84], VERM),
                             box("brace_x", [PX-.32, PT-.42, PZ], [.66, .12, .14], VERM, rotate=[0, 0, -45]),
                             box("brace_z", [PX, PT-.42, PZ-.32], [.14, .12, .66], VERM, rotate=[-45, 0, 0])], mirror="xz")
    beams = [box("beam_fb", [0, BY-.07, PZ], [2*PX+.3, .16, .2], DKW, mirror="z"),
             box("beam_side", [PX, BY-.08, 0], [.2, .15, 2*PZ+.3], DKW, mirror="x"),
             box("front_tie", [0, PT-.2, PZ], [2*PX, .2, .16], VERM),
             box("rafter_tails", [0, eave-.06, B-.3], [.09, .09, .52], PALE, mirror="z", repeat=lin(11, 1, 1, .44)),
             box("rafter_sides", [A-.3, eave-.06, 0], [.52, .09, .09], PALE, mirror="x", repeat=lin(1, 1, 7, 0, 0, .5))]
    # railing: sides and the front either side of the steps
    RY = FL+.5
    rail = [grp("Rail_side", [box("top", [PX+.08, RY, 0], [.11, .1, 2*PZ+.55], VERM, round=.2), box("mid", [PX+.08, FL+.25, 0], [.07, .07, 2*PZ], VERM),
                              box("balusters", [PX+.08, FL+.24, 0], [.09, .48, .09], DKW, repeat=lin(1, 1, 6, 0, 0, .6))], mirror="x"),
            grp("Rail_front", [box("top", [1.83, RY, PZ+.14], [1.5, .1, .11], VERM, round=.2), box("mid", [1.8, FL+.25, PZ+.14], [1.3, .07, .07], VERM),
                               box("newel", [1.14, FL+.3, PZ+.14], [.16, .62, .16], VERM), box("balusters", [1.8, FL+.24, PZ+.14], [.09, .48, .09], DKW, repeat=lin(2, 1, 1, .5))], mirror="x")]
    steps = grp("Steps", [box("tread0", [0, .72, 2.33], [1.9, .12, .34], PALE), box("tread1", [0, .48, 2.63], [1.9, .12, .34], PALE), box("tread2", [0, .24, 2.93], [1.9, .12, .34], PALE),
                          grp("stringer", [box("plank", [0, 0, 0], [.14, .32, 1.35], DKW, rotate=[38.7, 0, 0])], at=[1.02, .5, 2.6], mirror="x")])
    BK = -PZ-.02             # board wall centre; faces at BK +- .05
    back = grp("Back_wall", [box("boards", [0, (FL+PT-.3)/2, BK], [2*PX, PT-.3-FL, .1], "#c9a86a"),
                             box("joints", [0, 2.3, BK], [.34, 4, .5], AGW, mode="seam", blend=.022, repeat=lin(7, 1, 1, .68)),
                             box("rails", [0, FL+1.55, BK-.08], [2*PX, .13, .08], DKW, repeat=lin(1, 3, 1, 0, 1.3)),
                             grp("Rear_door", [box("leaf", [0, FL+.82, BK-.07], [.9, 1.6, .06], AGW), box("split", [0, FL+.82, BK-.1], [.02, 1.7, .06], DKW, mode="seam", blend=.022),
                                               box("jamb", [.52, FL+.85, BK-.1], [.13, 1.7, .14], DKW, mirror="x"), box("head", [0, FL+1.73, BK-.1], [1.3, .15, .14], DKW)], at=[1.0, 0, 0])])
    wood = deck + [corner, *beams, *rail, steps, back]
    # carved pine on the back panel, clipped to the front face so nothing shows behind
    Zp = BK+.08
    limb = lambda n, a, b, r: {"name": n, "brush": "cylinder", "from": [a[0], a[1], Zp], "to": [b[0], b[1], Zp], "radius": r, "color": "#6e4a30", "round": 1, "blend": 0}
    def pad(n, x, y, w):
        return grp(n, [ball("crown", [0, 0, 0], [w, w*.54, .14], "#3f5c34"), box("flat", [0, -w*.21, 0], [w+.2, w*.34, 1], "#3f5c34", mode="sub"),
                       ball("mid", [.06*w, w*.12, .06], [w*.7, w*.3, .12], "#5d8047"), ball("top", [-.05*w, w*.21, .1], [w*.4, w*.18, .1], "#7a9c55")], at=[x, y, Zp])
    pine = grp("Pine", [limb("trunk", (-.45, FL+.12), (-.1, FL+1.05), .2), limb("trunk2", (-.1, FL+1.05), (-.45, FL+1.9), .16), limb("trunk3", (-.45, FL+1.9), (.1, FL+2.45), .11),
                        limb("bough_r", (-.12, FL+1.1), (1.4, FL+1.45), .09), limb("bough_l", (-.4, FL+1.7), (-1.6, FL+1.85), .08), limb("bough_low", (-.25, FL+.75), (-1.5, FL+.95), .07),
                        pad("p_top", .15, FL+2.45, 1.8), pad("p_left", -1.55, FL+1.95, 1.6), pad("p_right", 1.45, FL+1.55, 1.9), pad("p_low", -1.55, FL+1.02, 1.35),
                        box("face_clip", [0, 2.5, BK+.04+.5], [2*PX-.1, 5, 1], "#3f5c34", mode="intersect")])
    # big drum on a trestle, stage left
    drum = grp("Drum", [grp("body", [lathe("shell", [0, 0, 0], [[.46, -.36], [.57, -.15], [.6, 0], [.57, .15], [.46, .36]], "#8c3326")], at=[0, .92, 0], rotate=[90, 0, 0]),
                        cyl("skin", [0, .92, 0], .45, .76, WHITE, axis="z"),
                        box("studs", [0, .92, .33], [.06, .06, .08], IRON, repeat=rad(14, .5, "z")),
                        box("legs", [.42, .38, 0], [.12, .9, .14], DKW, mirror="x", rotate=[0, 0, 22]),
                        box("foot", [0, .05, 0], [1.4, .1, .5], DKW)], at=[-1.6, FL, -.7], rotate=[0, 28, 0])
    wood.append(drum)
    accent = [pine, straw_rope([0, PT-.3, PZ+.1])]
    stone = [grp("Pads", [box("pad", [0, .23, 0], [.42, .12, .42], ST, round=.3)], repeat=lin(5, 1, 3, 1.28, 0, 1.95)),
             box("step_stone", [0, .08, 3.22], [2.3, .16, .42], ST2, round=.15),
             grp("Base", [box("slab", [0, .11, 0], [5.9, .22, 4.6], DKST, round=.08),
                          box("joints_x", [0, .1, 0], [.74, .5, 6], VOID, mode="seam", blend=.035, repeat=lin(4, 1, 1, 1.48)),
                          box("joints_z", [0, .1, 0], [7, .5, .77], VOID, mode="seam", blend=.035, repeat=lin(1, 1, 3, 0, 0, 1.54))])]
    about = ("Kagura-den. Mass: plank deck on a grid of short posts (one repeated), four tall corner posts with one stepped bracket (mirrored xz) carrying eave beams and a hipped tile roof with short eaves and rafter tails. "
             "Cut: board joints, bracket arm ends, needle grooves. Railing on the sides and front, front steps, back board wall with a carved pine, straw rope with paper streamers, gilt fittings.")
    return about, [L("Wood", wood, .8), L("Tile", [roof], .6), L("Stone", stone, .9), L("Accent", accent, .7)]


TABLE = {f.__name__: f for f in (kofun_entrance, himuro_ice_house, stage_kagura)}
if __name__ == "__main__":
    for i in sys.argv[1:] or TABLE:
        d = ROOT/"japanese/architecture/buildings"/i/"candidates"
        n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
        about, layers = TABLE[i]()
        json.dump({"about": about, "layers": layers}, open(d/f"c{n:02d}.json", "w", newline="\n"), indent=1)
        print(i, f"c{n:02d}")
