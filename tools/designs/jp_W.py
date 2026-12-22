"""Japanese set, batch W (ogre ridge end, shachihoko, notice board, well curb).  python tools/designs/jp_W.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
TILE, TILE2, TILE_D, TILE_K = "#6d7787", "#59626f", "#454c57", "#2b2e33"
GOLD, GOLD_D, GOLD_L, DARK = "#c39a3c", "#8d6c28", "#dbb558", "#3b2a14"
DKW, AGW, PALE, IRON, ST, ST3, DKST = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45", "#9a9c94", "#7d8079", "#5f635f"


def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": 0, **k}


def noshi(z0, z1, widths, h, y=0, step=.36):
    """Stacked flat ridge tiles: one slab per course, narrowing upward, joints seamed and staggered."""
    zm, L_ = (z0+z1)/2, z1-z0; out = []
    for i, w in enumerate(widths):
        yc = y+h*i+h/2
        out += [box(f"course{i}", [0, yc, zm], [w, h+.004, L_], (TILE, TILE2)[i % 2], round=.08),
                box(f"lip{i}", [0, yc+h*.32, zm], [w+.035, h*.36, L_], (TILE2, TILE)[i % 2], round=.15),
                box(f"joint{i}", [0, yc, z0+step*(1.0 if i % 2 else .55)], [w+.2, h*1.02, .012], TILE_K, mode="seam", blend=.012,
                    repeat=lin(1, 1, 2 if L_ > 1.3 else 1, 0, 0, step*1.5))]
    return out


def roof_ridge_onigawara():
    ring_x = lambda n, ro, ri: grp(n, [cyl("o", [0, 0, 0], ro, .03, "#7c8794", axis="x"), cyl("i", [0, 0, 0], ri, .2, TILE_K, axis="x", mode="sub")])
    ring_z = lambda n, ro, ri, at: grp(n, [cyl("o", [0, 0, 0], ro, .025, TILE2, axis="z"), cyl("i", [0, 0, 0], ri, .2, TILE_K, axis="z", mode="sub")], at=at)
    H = .074
    ridge = noshi(-.73, .52, [.56, .52, .42, .46, .40], H, step=.34)
    ridge += [grp("circle_course", [ring_x("rim", .034, .020), cyl("dot", [0, 0, 0], .012, .034, "#7c8794", axis="x")], at=[.224, H*2.5, -.11], repeat=lin(1, 1, 13, 0, 0, .092))]
    ridge[-1] = grp("circles", [ridge[-1]], mirror="x")
    ridge += [box("cap_joint", [0, H*5+.05, -.03], [.34, .3, .012], TILE_K, mode="seam", blend=.014, repeat=lin(1, 1, 3, 0, 0, .32))]
    top = H*5
    cap = [cyl("cap_tile", [0, top+.035, -.12], .105, 1.26, TILE2, axis="z", round=.04),
           grp("collar_row", [cyl("collar", [0, 0, 0], .125, .07, TILE, axis="z", round=.12)], at=[0, top+.035, -.19], repeat=lin(1, 1, 4, 0, 0, .32))]
    back = grp("Back_cap", [box("panel", [0, H*2.5, -.74], [.60, H*5+.004, .05], TILE, round=.1), cyl("half_round", [0, H*5+.035, -.74], .135, .05, TILE, axis="z", round=.1),
                            ring_z("moulding", .095, .072, [0, H*5+.02, -.772]), box("sill", [0, .025, -.76], [.66, .05, .06], TILE2, round=.2),
                            box("band", [0, H*4.3, -.768], [.64, .035, .03], TILE2, round=.3)])
    Z = .60   # plate mid-plane; its face is at Z+.08
    plate = grp("Plate", [box("lower", [0, .27, Z], [.72, .54, .16], TILE_D, round=.03),
                          cyl("crown", [0, .50, Z], .36, .16, TILE_D, axis="z", round=.03),
                          box("arch_notch", [0, .0, Z], [.20, .10, .4], TILE_K, mode="sub", round=.4),
                          grp("field", [box("f_low", [0, .33, Z+.09], [.60, .42, .08], TILE_K), cyl("f_top", [0, .50, Z+.09], .30, .08, TILE_K, axis="z")], mode="sub"),
                          grp("studs", [ball("stud", [0, 0, 0], .045, TILE, repeat=rad(14, .332, "z"))], at=[0, .50, Z+.075]),
                          ])
    def curl(n, x, y, r, turn=1, z=Z+.055):
        """A lock: a tube wound inward as a spiral on a thin tile disc."""
        pts = []
        for k in range(12):
            t = k/11; a = math.radians(200-turn*470*t) if turn > 0 else math.radians(-20+470*t); q = r*(1-.78*t)
            pts.append((x+q*math.cos(a), y+q*math.sin(a), z+.03*t, r*(.27-.13*t)))
        return grp(n, [cyl("pad", [x, y, z-.05], r*1.02, .10, TILE, axis="z", round=.15), spl("lock", pts, "#7c8794")])
    locks = grp("Locks", [curl("low", .40, .14, .135), curl("mid", .42, .365, .105), curl("high", .39, .545, .082), curl("beard", .14, .105, .072, -1, Z+.085)], mirror="x")
    FACE, DEEP = "#7c8794", "#23272e"
    brow = grp("Brows", [box("brow", [.135, .625, Z+.09], [.25, .085, .13], FACE, round=.45, rotate=[0, 0, 24]),
                         box("brow_curl", [.25, .70, Z+.08], [.10, .065, .11], FACE, round=.5, rotate=[0, 0, 52]),
                         ball("eye", [.125, .525, Z+.065], [.15, .135, .15], "#c9ced6"),
                         ball("pupil", [.115, .52, Z+.145], .05, TILE_K),
                         ball("cheek", [.215, .40, Z+.05], [.17, .14, .15], FACE),
                         spl("moustache", [(.04, .40, Z+.12, .034), (.15, .345, Z+.12, .030), (.26, .355, Z+.11, .024), (.31, .43, Z+.10, .012)], TILE2),
                         box("frown", [.035, .625, Z+.14], [.016, .10, .09], DEEP, mode="sub", rotate=[0, 0, -20]),
                         box("lid", [.125, .592, Z+.13], [.17, .016, .08], DEEP, mode="sub", rotate=[0, 0, 24])], mirror="x")
    nose = grp("Nose", [ball("bridge", [0, .50, Z+.08], [.11, .17, .15], FACE), ball("tip", [0, .44, Z+.12], [.15, .11, .13], FACE),
                        ball("wing", [.072, .425, Z+.10], [.10, .085, .11], FACE, mirror="x"),
                        ball("nostril", [.052, .41, Z+.17], .045, TILE_K, mode="sub", mirror="x"),
                        box("wing_fold", [.112, .435, Z+.14], [.018, .11, .12], DEEP, mode="sub", rotate=[0, 0, 28], mirror="x"),
                        ball("third_eye", [0, .665, Z+.06], [.07, .09, .07], "#c9ced6")])
    mouth = grp("Mouth", [box("lips", [0, .245, Z+.075], [.46, .24, .11], FACE, round=.35),
                          box("gape", [0, .245, Z+.11], [.37, .14, .14], TILE_K, mode="sub", round=.25),
                          box("corner", [.205, .215, Z+.12], [.07, .03, .09], DEEP, mode="sub", rotate=[0, 0, 35], mirror="x"),
                          box("teeth_top", [0, .295, Z+.085], [.040, .050, .045], "#d8dbe0", round=.2, repeat=lin(5, 1, 1, .052, 0, 0)),
                          box("teeth_low", [0, .197, Z+.085], [.040, .045, .045], "#d8dbe0", round=.2, repeat=lin(5, 1, 1, .052, 0, 0)),
                          box("fang_top", [.155, .268, Z+.10], [.055, .11, .055], "#e8e9ec", cone=.9, rotate=[180, 0, 0], mirror="x"),
                          box("fang_low", [.155, .222, Z+.10], [.055, .10, .055], "#e8e9ec", cone=.9, mirror="x"),
                          box("chin", [0, .10, Z+.06], [.10, .07, .09], FACE, round=.5)])
    horns = grp("Horns", [spl("horn", [(.19, .72, Z+.02, .068), (.31, .84, Z+.05, .052), (.36, .97, Z+.08, .032), (.33, 1.08, Z+.11, .006)], "#b9bec8"),
                          {"name": "socket", "brush": "cylinder", "from": [.18, .71, Z+.02], "to": [.25, .775, Z+.035], "radius": .08, "color": TILE, "blend": 0, "round": .15}], mirror="x")
    # toribusuma: the round tile thrust out over the ogre's head
    bus = grp("Toribusuma", [cyl("saddle", [0, .88, Z-.06], .09, .16, TILE2, axis="z"),
                             {"name": "tube", "brush": "cylinder", "from": [0, .90, Z-.14], "to": [0, 1.04, Z+.24], "radius": .085, "color": TILE, "blend": 0, "round": .05},
                             grp("end", [cyl("rim", [0, 0, 0], .11, .07, TILE2, axis="z", round=.12), cyl("sink", [0, 0, .04], .08, .04, TILE_K, axis="z", mode="sub"),
                                         cyl("boss", [0, 0, .02], .04, .04, TILE, axis="z", round=.4), ball("pearl", [0, 0, .03], .024, TILE, repeat=rad(10, .06, "z"))],
                                 at=[0, 1.045, Z+.255], rotate=[-20, 0, 0])])
    about = ("Ridge end. Mass: five stacked noshi courses narrowing upward, joints seamed, a round cap tile row with repeated collars, back face cut flush. Front: an arched ogre tile plate with a sunk field and stud row, "
             "whorled fins mirrored at the feet, face of few masses (brows, ball eyes, nose, cheeks, open mouth with fangs), two tapered horns, and the toribusuma tube thrust out above.")
    return about, [L("Tile", ridge+cap+[back, plate, locks, brow, nose, mouth, horns, bus], .6)]


def roof_shachihoko():
    # saddle: a short ridge the fish grips
    saddle = [x for x in noshi(-.56, .56, [.62, .56, .50], .07, step=.36) if not x["name"].startswith("lip")]
    saddle += [cyl("cap_tile", [0, .215, 0], .10, 1.12, TILE_D, axis="z", round=.04),
               grp("collars", [cyl("collar", [0, 0, 0], .118, .06, TILE2, axis="z", round=.12)], at=[0, .215, 0], repeat=lin(1, 1, 4, 0, 0, .34)),
               grp("ends", [cyl("disc", [0, .105, .565], .11, .05, TILE, axis="z", round=.1), cyl("boss", [0, .105, .595], .05, .03, TILE2, axis="z", round=.4)], mirror="z")]
    path = [(.47, .20, .215), (.52, -.08, .205), (.73, -.22, .175), (.98, -.18, .135), (1.17, -.03, .095), (1.27, .09, .065)]
    body = spl("body", [(0, y, z, r) for y, z, r in path], GOLD)
    def scales(n, rho, m, off):
        return grp(n, [grp("one", [cyl("o", [0, 0, 0], .068, .7, DARK, axis="x"), cyl("i", [0, .028, 0], .068, .9, DARK, axis="x", mode="sub")],
                           at=[0, 0, 0], repeat=rad(m, rho, "x"))], at=[0, .83, .02], rotate=[off, 0, 0])
    cut = grp("Scale_cut", [scales("row_in", .20, 12, 0), scales("row_mid", .31, 19, 9), scales("row_out", .42, 25, 0), scales("row_far", .53, 31, 6),
                            spl("core", [(0, y, z, r-.016) for y, z, r in path], "#6b4c18", mode="sub"),
                            box("not_head", [0, .6, .60], [1, 1.0, .80], GOLD_D, mode="sub")], mode="sub")
    dorsal = []
    for i, (y, z, a) in enumerate([(.62, -.41, -112), (.81, -.42, -86), (1.00, -.34, -62), (1.15, -.20, -42), (1.28, -.05, -30)]):
        dorsal.append(box(f"spine{i}", [0, y, z], [.05, .17-.012*i, .14-.008*i], GOLD_L, cone=.85, rotate=[a, 0, 0]))
    # belly: a lighter strip on the inside of the arch, crossed by broad plates
    C = (.83, .02); inner = []
    for y, z, r in path:
        dy, dz = C[0]-y, C[1]-z; d = math.hypot(dy, dz); br = r*.68; off = r-br+.022
        inner.append((0, y+dy/d*off, z+dz/d*off, br))
    belly = grp("Belly", [spl("strip", inner, GOLD_L), box("plate_line", [0, 0, 0], [.6, .016, .6], DARK, mode="seam", blend=.016, repeat=rad(17, .30, "x"))], at=[0, 0, 0])
    belly["children"][1]["at"] = [0, C[0], C[1]]
    # a few scales catching the light
    lit = grp("Lit_scales", [ball(f"s{i}", [r-.012, y, z], [.03, .07, .075], "#f0cf6a") for i, (y, z, r) in enumerate([(.47, .04, .212), (.60, -.20, .19), (.80, -.26, .17), (.93, -.14, .148), (1.10, -.10, .11)])], mirror="x")
    def arc(n, R, t0, t1, a0, a1, depth, c):
        """sdfkit.horn with its two clip half planes as plain rotated boxes (fewer shapes)."""
        u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
        d = [q-p for p, q in zip(u(a0), u(a1))]; m = (t0-t1)/(d[0]**2+d[1]**2); o = [m*x for x in d]
        r = R-(t0+o[0]*u(a0)[0]+o[1]*u(a0)[1])
        half = lambda nm, a: box(nm, [-2*R*math.sin(math.radians(a)), 2*R*math.cos(math.radians(a)), 0], [4*R, 4*R, depth+1], c, rotate=[0, 0, a], mode="intersect")
        return grp(n, [cyl("outer", [0, 0, 0], R, depth, c, axis="z"), cyl("inner", [o[0], o[1], 0], r, depth+1, c, axis="z", mode="sub"), half("from", a0), half("to", a1-180)])
    def lobe(n, cz, cy, R, a0, a1, t0, t1):
        bx, by = R*.80*math.cos(math.radians(a0 if t0 > t1 else a1)), R*.80*math.sin(math.radians(a0 if t0 > t1 else a1))
        rays = []
        for j, f in enumerate((.2, .4, .6, .8)):
            q = math.radians(a0+(a1-a0)*f); ex, ey = R*.97*math.cos(q), R*.97*math.sin(q)
            rays.append(box(f"ray{j}", [(bx+ex)/2, (by+ey)/2, 0], [math.hypot(ex-bx, ey-by), .014, .4], DARK, mode="sub", rotate=[0, 0, math.degrees(math.atan2(ey-by, ex-bx))]))
        return grp(n, [grp("fin", [arc("web", R, t0, t1, a0, a1, .085, GOLD), *rays]), arc("rib", R+.012, .045, .03, a0, a1, .125, GOLD_L)], at=[0, cy, cz], rotate=[0, -90, 0])
    tail = [lobe("tail_front", .44, 1.27, .36, 70, 180, .015, .20), lobe("tail_back", -.24, 1.27, .34, 0, 112, .20, .015),
            cyl("tail_knot", [0, 1.27, .09], .085, .15, GOLD_L, axis="x", round=.35)]
    pect = grp("Pectorals", [grp("fan", [cyl("web", [0, 0, 0], .22, .036, GOLD, axis="x"),
                                          *[box(f"rib{j}", [0, .105*math.cos(math.radians(a_)), .105*math.sin(math.radians(a_))], [.062, .21, .022], GOLD_L, round=.3, rotate=[a_, 0, 0]) for j, a_ in enumerate((-55, -100, -145, -190))],
                                          box("half", [0, -.25, .10], [.3, .5, .6], GOLD_L, mode="sub", rotate=[-35, 0, 0]),
                                          grp("scallop", [cyl("bite", [0, 0, 0], .042, .3, GOLD_D, axis="x")], mode="sub", repeat=rad(17, .232, "x"))],
                                 at=[.245, .48, .06], rotate=[0, -22, -18])], mirror="x")
    head = grp("Head", [ball("skull", [0, .54, .30], [.45, .31, .36], GOLD),
                        ball("snout", [0, .515, .48], [.31, .17, .27], GOLD),
                        box("jaw", [0, .305, .40], [.31, .09, .36], GOLD, round=.6, rotate=[10, 0, 0]),
                        ball("throat", [0, .39, .28], [.34, .20, .24], "#6b4c18"),
                        ball("nose_pad", [0, .575, .59], [.20, .10, .10], GOLD_L),
                        ball("nostril", [.058, .585, .635], .042, DARK, mode="sub", mirror="x"),
                        box("gape", [0, .405, .53], [.40, .085, .24], DARK, mode="sub", round=.3, rotate=[6, 0, 0]),
                        spl("lip", [(0, .455, .605, .028), (.10, .455, .57, .028), (.17, .46, .46, .024), (.19, .45, .34, .014)], GOLD_L, mirror="x"),
                        spl("lip_low", [(0, .345, .575, .024), (.10, .355, .545, .024), (.165, .385, .45, .022), (.19, .44, .34, .014)], GOLD_L, mirror="x"),
                        box("fang", [.11, .43, .565], [.048, .10, .048], "#eee3c0", cone=.9, rotate=[180, 0, 0], mirror="x"),
                        box("tooth_mid", [0, .45, .595], [.032, .04, .03], "#eee3c0", cone=.6, rotate=[180, 0, 0], repeat=lin(3, 1, 1, .045, 0, 0)),
                        box("fang_low", [.125, .385, .535], [.042, .085, .042], "#eee3c0", cone=.9, mirror="x"),
                        ball("eye", [.155, .605, .405], .125, GOLD_L, mirror="x"),
                        ball("pupil", [.19, .61, .455], .055, DARK, mirror="x"),
                        spl("brow", [(.045, .645, .50, .030), (.14, .70, .465, .048), (.235, .685, .38, .034), (.27, .73, .29, .010)], GOLD, mirror="x"),
                        spl("horn", [(.12, .68, .30, .045), (.19, .80, .22, .033), (.20, .86, .11, .020), (.18, .90, .02, .006)], GOLD_L, mirror="x"),
                        spl("barbel", [(.10, .53, .59, .030), (.21, .50, .60, .024), (.29, .42, .52, .018), (.31, .42, .41, .012), (.29, .50, .37, .007)], GOLD_L, mirror="x"),
                        spl("gill", [(.17, .69, .20, .026), (.235, .55, .22, .032), (.23, .42, .20, .030), (.15, .32, .24, .018)], GOLD_L, mirror="x")])
    about = ("Castle shachihoko on a short ridge saddle. Mass: one tapering arched body (tiger head low and forward, tail thrown up over it). Cut: scale crescents repeated round the arch, kept to a shallow skin by a slimmer core. "
             "Split tail of two crescent lobes with ray grooves and a rib, five dorsal blades, fan pectoral fins with rays, open jaw with fangs, ball eyes, brows, horns, whiskers, gill collar. Saddle: flat ridge courses, cap tile with collars, round end tiles.")
    return about, [L("Metal", [body, cut, belly, lit, *dorsal, *tail, pect, head], .35, 1), L("Tile", saddle, .7)]


def kosatsu_board():
    PX = .98
    stone = [box("plinth", [0, .15, 0], [2.36, .30, 1.10], ST, round=.04),
             box("cap", [0, .315, 0], [2.44, .07, 1.18], ST3, round=.15),
             box("joint_x", [0, .14, 0], [.014, .27, 1.3], DKST, mode="seam", blend=.016, chamfer=True, repeat=lin(3, 1, 1, .62, 0, 0)),
             box("joint_z", [0, .14, 0], [2.6, .27, .014], DKST, mode="seam", blend=.016, chamfer=True),
             box("joint_cap", [.31, .32, 0], [.014, .12, 1.4], DKST, mode="seam", blend=.012, repeat=lin(3, 1, 1, .62, 0, 0)),
             box("step", [0, .075, .66], [.90, .15, .24], ST3, round=.08),
             grp("seats", [box("seat", [PX, .40, 0], [.34, .12, .34], DKST, round=.2)], mirror="x")]
    Y = .35
    fence = [grp("End_posts", [box("p", [1.14, Y+.23, .50], [.09, .46, .09], DKW, round=.08, mirror="z"), box("cap", [1.14, Y+.475, .50], [.115, .04, .115], AGW, round=.2, mirror="z"),
                               box("mid", [1.14, Y+.19, 0], [.06, .38, .06], DKW, round=.1),
                               box("rail_side", [1.14, Y+.33, 0], [.045, .06, 1.0], AGW, round=.15), box("rail_side_low", [1.14, Y+.15, 0], [.04, .05, 1.0], AGW, round=.15),
                               box("rail_front", [.80, Y+.33, .50], [.68, .06, .045], AGW, round=.15), box("rail_front_low", [.80, Y+.15, .50], [.68, .05, .04], AGW, round=.15),
                               box("front_post", [.47, Y+.21, .50], [.08, .42, .08], DKW, round=.1), box("cap_front", [.47, Y+.43, .50], [.105, .035, .105], AGW, round=.2),
                               box("cap_side", [1.14, Y+.395, 0], [.085, .035, .085], AGW, round=.2),
                               box("tenon", [1.215, Y+.33, .50], [.07, .035, .03], PALE, mirror="z"), box("tenon_front", [1.14, Y+.15, .575], [.03, .035, .07], PALE, mirror="z"),
                               box("tenon_in", [.41, Y+.33, .50], [.05, .03, .028], PALE), box("picket", [.80, Y+.19, .50], [.045, .38, .035], DKW, repeat=lin(3, 1, 1, .165, 0, 0))], mirror="x"),
             box("rail_back", [0, Y+.33, -.50], [2.28, .06, .045], AGW, round=.15), box("rail_back_low", [0, Y+.15, -.50], [2.28, .05, .04], AGW, round=.15),
             box("picket_back", [0, Y+.19, -.50], [.045, .38, .035], DKW, repeat=lin(11, 1, 1, .19, 0, 0))]
    frame = [grp("Posts", [box("post", [PX, 1.40, 0], [.15, 2.02, .15], AGW, round=.1),
                           box("shoe", [PX, .54, 0], [.18, .16, .18], IRON, round=.08),
                           horn("brace", [PX-.36, 1.98, 0], .34, .09, .05, 0, 90, .07, AGW),
                           box("arm", [PX, 2.36, 0], [.11, .10, .86], DKW, round=.08),
                           box("wedge", [PX+.11, 2.07, 0], [.06, .05, .09], PALE)], mirror="x"),
             box("head_beam", [0, 2.34, 0], [2.34, .11, .12], DKW, round=.08),
             box("top_tie", [0, 2.08, 0], [2.20, .09, .09], AGW, round=.08),
             box("rail_mid", [0, 1.47, -.01], [1.96, .08, .07], DKW, round=.08),
             box("rail_low", [0, .93, -.01], [1.96, .10, .09], DKW, round=.08),
             cyl("purlin", [0, 2.355, .37], .045, 2.36, AGW, axis="x", mirror="z"),
             box("king", [0, 2.50, 0], [.08, .24, .08], AGW, repeat=lin(3, 1, 1, .98, 0, 0)),
             box("ridge_beam", [0, 2.64, 0], [2.36, .08, .09], DKW)]
    def tablet(n, x, y, w, h, z, c, chars=(), **k):
        ink = [{**st, "name": f"ch{j}_{st['name']}", "at": [st["at"][0]+dx, st["at"][1]+dy, .018]} for j, (i, sz, dx, dy) in enumerate(chars[:2]) for st in brush_char("c", i, sz, (0, 0, 0), c="#26211d")["children"]]
        return grp(n, [*ink, box("board", [0, 0, 0], [w, h, .04], c, round=.03),
                       box("cut", [w/2, h/2, 0], [.18, .08, .2], c, rotate=[0, 0, -24], mode="sub", mirror="x"),
                       box("cap_l", [w/4-.004, h/2-.012, .008], [w/2+.02, .045, .07], DKW, rotate=[0, 0, -11], mirror="x", round=.15),
                       box("batten", [0, -h/2+.035, .025], [w+.05, .04, .02], AGW, round=.2),
                       cyl("peg", [w/2-.045, h/2-.12, .025], .016, .03, IRON, axis="z", round=.3, mirror="x"),
                       box("grain", [w/6, 0, .02], [.01, h+.2, .03], DKW, mode="seam", blend=.008)], at=[x, y, z], **k)
    boards = [tablet("edict_a", -.56, 1.78, .54, .50, .055, PALE, [(0, .21, .08, .03), (2, .13, -.13, -.08)]),
              tablet("edict_b", .06, 1.76, .60, .54, .06, "#c29a6a", [(3, .19, .12, .09), (1, .17, .12, -.13)]),
              tablet("edict_c", .65, 1.79, .48, .47, .055, "#a97f52", [(2, .18, .02, .05), (3, .12, -.02, -.13)]),
              tablet("edict_d", -.38, 1.22, .72, .40, .06, "#b98f5f", [(1, .18, .17, 0), (3, .14, -.14, .02)]),
              tablet("edict_e", .47, 1.165, .76, .40, .075, PALE, [(2, .17, .17, -.01), (0, .13, -.15, -.02)], rotate=[0, 0, -7]),
              grp("hanging", [{"name": f"cord{j}", "brush": "cylinder", "from": [.47, 1.485, .085], "to": [x, y, .10], "radius": .009, "color": "#d9bf7a", "blend": 0, "round": 0} for j, (x, y) in enumerate(((.20, 1.355), (.72, 1.29)))] +
                             [cyl("nail", [.47, 1.485, .07], .022, .11, IRON, axis="z", round=.3)])]
    D, H, ye = .60, .34, 2.39
    ang = math.degrees(math.atan2(H, D)); LEN = math.hypot(D, H)
    side = [box("deck", [0, 0, 0], [2.46, .05, LEN], "#66452f", round=.1),
            box("batten", [0, .032, .02], [.055, .032, LEN], "#73503a", round=.2, repeat=lin(9, 1, 1, .298, 0, 0)),
            box("course", [0, .0, LEN*.12], [2.7, .2, .014], DKW, mode="seam", blend=.014),
            box("eave_board", [0, -.012, LEN/2], [2.48, .085, .045], DKW, round=.15),
            box("rafter", [0, -.055, 0], [.05, .06, LEN-.04], DKW, repeat=lin(9, 1, 1, .285, 0, 0)),
            box("barge", [1.22, -.015, .0], [.055, .13, LEN+.04], DKW, round=.1, mirror="x")]
    roof = grp("Roof", [grp("slope", side, at=[0, ye+H/2+.03, D/2], rotate=[ang, 0, 0])], mirror="z")
    ridge = [box("ridge_board", [0, ye+H+.06, 0], [2.50, .09, .17], DKW, round=.15),
             cyl("ridge_pole", [0, ye+H+.12, 0], .045, 2.50, AGW, axis="x", round=.1),
             box("ridge_tie", [0, ye+H+.09, 0], [.06, .15, .21], IRON, round=.15, repeat=lin(4, 1, 1, .70, 0, 0)),
             grp("gegyo", [cyl("drop", [1.262, ye+H-.11, 0], .085, .035, AGW, axis="x", round=.2), box("neck", [1.262, ye+H-.02, 0], [.035, .12, .10], AGW),
                           cyl("eye", [1.285, ye+H-.11, 0], .03, .03, IRON, axis="x", round=.3)], mirror="x")]
    about = ("Kosatsuba. Mass: stone plinth with cap course and a step, joints seamed. Low timber fence round it, open at the front middle. Two heavy posts in seat stones with curved braces, tie beams and cross arms carrying purlins. "
             "Five blank edict boards of different widths with peaked caps, pegs and battens, on two rails. Gabled plank roof: one slope mirrored, deck, cover planks, rafters, bargeboards, pegged ridge, gable pendants.")
    return about, [L("Wood", fence+frame+boards+[roof]+ridge, .8), L("Stone", stone, .9)]


def well_igeta():
    G = .10; h = .18; c = .53; T = .15
    LONG, FLUSH = 2*(c+T/2+.12), 2*(c+T/2)
    def beam(n, axis, y, col, L_, hh=h):
        sx = axis == "x"
        return box(n, [0, y, c] if sx else [c, y, 0], [L_, hh-.01, T] if sx else [T, hh-.01, L_], col, round=.22, mirror="z" if sx else "x")
    # alternate courses run 12 cm past the corner, the others stop flush
    wood = [beam(f"front{i}", "x", G+h/2+h*i, (AGW, "#7c5638")[i % 2], LONG if i % 2 == 0 else FLUSH) for i in range(4)]
    wood += [beam(f"side{i}", "z", G+h+h*i, ("#96704a", AGW)[i % 2], LONG if i % 2 == 0 else FLUSH) for i in range(4)]
    wood += [beam("side_sill", "z", G+h/4, DKW, FLUSH, h/2), beam("front_top", "x", G+h*4+h/4, DKW, LONG, h/2)]
    def ringcut(n, axis):
        return grp(n, [cyl("o", [0, 0, 0], .050, .05, DKW, axis=axis), cyl("i", [0, 0, 0], .034, .2, DKW, mode="sub", axis=axis)])
    wood += [grp("rings_x", [grp("col", [ringcut("r", "x")], at=[LONG/2, G+h/2+h, c], repeat=lin(1, 2, 1, 0, 2*h, 0))], mirror="xz", mode="sub"),
             grp("rings_z", [grp("col", [ringcut("r", "z")], at=[c, G+h+h, LONG/2], repeat=lin(1, 2, 1, 0, 2*h, 0))], mirror="xz", mode="sub"),
             box("grain_a", [-.12, G+.075, 0], [.62, .006, 1.5], DKW, mode="seam", blend=.007, repeat=lin(1, 4, 1, 0, h, 0)),
             box("grain_b", [0, G+.215, .17], [1.5, .006, .55], DKW, mode="seam", blend=.007, repeat=lin(1, 4, 1, 0, h, 0))]
    top = G+h*4.5
    def cramp(n, at, axis):
        sz = lambda a, b, d: [a, b, d] if axis == "z" else [d, b, a]
        o = (lambda u, v: [u, v, 0]) if axis == "z" else (lambda u, v: [0, v, u])
        return grp(n, [box("bar", o(0, 0), sz(.032, .20, .022), IRON, round=.2), box("dog", o(0, 0), sz(.085, .03, .024), IRON, round=.2, repeat=lin(1, 2, 1, 0, -.18, 0))], at=at)
    wood += [grp("cramps_front", [cramp("a", [.34, G+h*2, c+T/2], "z")], mirror="xz"), grp("cramps_side", [cramp("b", [c+T/2, G+h*2.5, .30], "x")], mirror="xz")]
    def cover(n, x, z, dy=0, extra=(), **k):
        return grp(n, [box("leaf", [0, .025, 0], [.53, .05, 1.06], PALE, round=.06),
                       box("plank_joint", [0, .03, 0], [.012, .12, 1.3], DKW, mode="seam", blend=.012, chamfer=True, repeat=lin(2, 1, 1, .17, 0, 0)),
                       box("batten", [0, .068, .40], [.50, .045, .08], AGW, round=.15, mirror="z"),
                       box("grip_foot", [0, .075, .08], [.07, .065, .045], DKW, round=.15, mirror="z"),
                       box("grip", [0, .115, 0], [.06, .035, .25], DKW, round=.4),
                       cyl("nail", [.19, .092, .40], .016, .02, IRON, round=.3, mirror="xz"), *extra], at=[x, top+dy, z], **k)
    def turned(q):
        """Quarter turn about y written into the numbers (a rotated group inside the tilted one inflates the bounds)."""
        q = dict(q); x, y, z = q["at"]; q["at"] = [z, y, x]
        if "size" in q: q["size"] = [q["size"][2], q["size"][1], q["size"][0]]
        if "mirror" in q: q["mirror"] = {"x": "z", "z": "x"}.get(q["mirror"], q["mirror"])
        if "repeat" in q: q["repeat"] = {k: [v[2], v[1], v[0]] for k, v in q["repeat"].items()}
        if "children" in q: q["children"] = [turned(c_) for c_ in q["children"]]
        return q
    # one leaf shut on the left half; the other leans against the front, the right half open over the water
    wood += [cover("cover_a", -.285, 0),
             grp("cover_b", [turned(cover("leaf_b", 0, 0, -top-.025))], at=[-.17, G+.265, c+T/2+.085], rotate=[76, 0, 0])]
    # pail and rope coil on the shut leaf, a dipper laid across the corner of the open half
    px, pz, py = -.33, -.25, top+.05
    wood += [grp("pail", [cyl("tub", [0, .10, 0], .12, .20, "#c79c68"), cyl("hollow", [0, .15, 0], .097, .20, DKW, mode="sub"),
                          ring("hoop_low", .03, .062, .130, .11, IRON), ring("hoop_top", .14, .172, .130, .11, IRON),
                          box("ear", [.11, .22, 0], [.028, .085, .055], AGW, mirror="x"), cyl("handle", [0, .245, 0], .016, .25, DKW, axis="x", round=.3)], at=[px, py, pz], rotate=[0, 30, 0]),
             grp("coil", [ring("turn_low", 0, .042, .135, .085, "#d9bf7a", round=.5), ring("turn_top", .032, .072, .12, .075, "#c9ae69", round=.5)], at=[-.27, py, .22]),
             grp("dipper", [cyl("cup", [0, .05, 0], .075, .10, "#c79c68"), cyl("bowl", [0, .08, 0], .058, .10, DKW, mode="sub")], at=[.20, top, c]),
             {"name": "dipper_handle", "brush": "cylinder", "from": [.24, top+.06, c-.02], "to": [.57, top+.018, .22], "radius": .018, "color": AGW, "blend": 0, "round": .3}]
    A = 1.78
    stone = [box("apron", [0, G/2, 0], [A, G, A], ST, round=.04),
             box("apron_corners", [0, G/2, 0], [2.16, .4, 2.16], ST3, mode="intersect", rotate=[0, 45, 0]),
             grp("flag_joints", [box("jx", [.32, G, .80], [.016, .12, .40], DKST, mirror="x"), box("jz", [.80, G, .32], [.40, .12, .016], DKST, mirror="z")], mode="seam", blend=.016, chamfer=True),
             grp("gutter", [box("o", [0, G, 0], [1.66, .09, 1.66], DKST), box("i", [0, G, 0], [1.50, .2, 1.50], DKST, mode="sub")], mode="sub"),
             grp("spout", [box("lip", [-.46, .055, .845], [.18, .11, .20], ST3, round=.15), box("channel", [-.46, .11, .83], [.075, .09, .24], DKST, mode="sub")]),
             box("shaft_fill", [0, .40, 0], [.915, .62, .915], "#161d20"),
             box("water", [0, .73, 0], [.925, .05, .925], "#2f5563")]
    about = ("Igeta well curb. Mass: log frame of square beams, the two directions offset half a course; alternate courses run 12 cm past the corner, the others stop flush. Cut: growth rings on the long ends, grain lines. Iron dog cramps across the joints. "
             "One plank leaf shut, the other leaning against the front so the right half shows the water; pail and rope coil on the shut leaf, a dipper across the corner. Chamfered stone apron with flag joints, a gutter ring and a spout.")
    return about, [L("Wood", wood, .8), L("Stone", stone, .9)]


ALL = dict(roof_ridge_onigawara=("roofs", roof_ridge_onigawara), roof_shachihoko=("roofs", roof_shachihoko), kosatsu_board=("village", kosatsu_board), well_igeta=("village", well_igeta))
for i in sys.argv[1:] or ALL:
    cat, fn = ALL[i]; d = ROOT/"japanese/architecture"/cat/i
    n = max([int(p.stem[1:]) for p in (d/"candidates").glob("c*.json")], default=0)+1
    about, layers = fn()
    (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(d/"candidates"/f"c{n:02d}.json")
