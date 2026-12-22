"""Japanese set, batch Q (bracket cluster, temple column, frog-leg strut, ranma).  python tools/designs/jp_Q.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, SHADE = "#5b3b28", "#8a6242", "#b58a5c", "#3f281b"
ST, ST3, DKST, IRON, BRONZE, GOLD = "#9a9c94", "#7d8079", "#5f635f", "#3b3f45", "#6f7f5f", "#c39a3c"


def seam(n, at, size, c=SHADE, b=.012, **k): return box(n, at, size, c, mode="seam", blend=b, chamfer=True, **k)


def masu(n, w, h, c, **k):
    """Bearing block standing on y 0: square upper part with a shadow joint, tapered (dished) lower part."""
    at = k.pop("at", (0, 0, 0))
    return grp(n, [box("top", [0, h*.71, 0], [w, h*.58, w], c, round=.03),
                   box("dish", [0, h*.23, 0], [w*.98, h*.46, w*.98], c, rotate=[180, 0, 0], cone=.16)], at=at, **k)


def arm(n, half, y, h, d, c, axis="x"):
    """Hijiki: straight arm, both lower end corners swept up in a quarter round, a peg near each end."""
    R = h*.8
    kids = [box("bar", [0, y+h/2, 0], [2*half, h, d], c),
            grp("sweep", [box("corner", [half, y, 0], [2*R, 2*R, d+.1], c), cyl("round", [half-R, y+R, 0], R, d+.2, c, axis="z", mode="sub")], mode="sub", mirror="x"),
            cyl("peg", [half*.66, y+h*.45, 0], .022, d+.03, SHADE, axis="z", mirror="x")]
    return grp(n, kids, rotate=[0, 90 if axis == "z" else 0, 0])


def bracket_cluster():
    column = grp("Column", [cyl("shaft", [0, .29, 0], .25, .58, DKW, round=.02),
                            ring("neck_band", .40, .46, .265, .23, AGW),
                            box("checks", [0, .2, 0], [.008, .36, .6], SHADE, mode="seam", blend=.012, chamfer=True, repeat=rad(3, 0))])
    daito = grp("Daito", [masu("block", .60, .38, AGW),
                          box("lip", [0, .38*.45, 0], [.8, .014, .8], SHADE, mode="seam", blend=.012)], at=[0, .55, 0])
    t1 = [arm("arm1_x", .62, .84, .20, .17, PALE), arm("arm1_z", .54, .84, .20, .17, PALE, "z"),
          grp("blocks1_x", [masu("b", .25, .20, AGW, at=[.47, 1.01, 0])], mirror="x"),
          grp("blocks1_z", [masu("b", .25, .20, AGW, at=[0, 1.01, .40])], mirror="z"),
          masu("block1_mid", .28, .20, AGW, at=[0, 1.01, 0])]
    t2 = [arm("arm2_x", .90, 1.18, .20, .17, PALE), arm("arm2_z", .70, 1.18, .20, .17, PALE, "z"),
          grp("blocks2_x", [masu("b", .25, .20, AGW, at=[.74, 1.35, 0])], mirror="x"),
          grp("blocks2_z", [masu("b", .25, .20, AGW, at=[0, 1.35, .54])], mirror="z"),
          masu("block2_mid", .28, .20, AGW, at=[0, 1.35, 0])]
    beam = grp("Eave_beam", [box("beam", [0, 1.63, 0], [2.02, .25, .22], DKW, round=.02),
                             box("top_moulding", [0, 1.70, 0], [2.2, .014, .4], SHADE, mode="seam", blend=.012),
                             grp("end_socket", [box("sink", [1.01, 1.62, 0], [.04, .14, .11], SHADE)], mode="sub", mirror="x")])
    tie = grp("Cross_tie", [box("tie", [0, 1.62, 0], [.15, .19, 1.44], AGW, round=.02),
                            grp("nose", [box("under", [0, 1.52, .74], [.3, .09, .2], AGW, rotate=[-35, 0, 0])], mode="sub", mirror="z")])
    about = ("Kumimono bracket set. Mass: column stub, dished daito, two tiers of crossed hijiki, small masu, eave beam with a cross tie. "
             "Each block carries the piece above in a notch; arm ends swept by one mirrored cutter; blocks mirrored.")
    return about, [L("Wood", [column, daito, *t1, *t2, beam, tie], .8)]


def column_temple():
    stone = [grp("Plinth", [box("slab", [0, .09, 0], [1.02, .18, 1.02], ST3, round=.04),
                            box("corner_chip", [.51, .18, .51], [.14, .09, .14], ST3, mode="sub", rotate=[0, 45, 0], mirror="xz"),
                            box("joint", [0, .09, 0], [.008, .3, 1.3], DKST, mode="seam", blend=.014, chamfer=True)]),
             grp("Carved_base", [lathe("cushion", [0, .34, 0], [[.43, -.17], [.45, -.11], [.43, -.02], [.35, .06], [.29, .09], [.29, .17]], ST),
                                 ball("petal_hollows", [0, .30, 0], [.13, .22, .10], DKST, mode="sub", repeat=rad(12, .465)),
                                 ring("collar_groove", .42, .445, .5, .28, DKST, mode="sub")])]
    wood = [lathe("shaft", [0, 2.02, 0], [[.215, -1.55], [.232, -.8], [.235, -.3], [.222, .5], [.195, 1.45]], DKW),
            box("checks", [0, 1.75, 0], [.007, 1.1, .6], SHADE, mode="seam", blend=.012, chamfer=True, repeat=rad(3, 0))]
    # penetrating beams on +-x, with swept noses and wedges
    def nuki(n, y, h, half):
        return grp(n, [box("beam", [0, y, 0], [2*half, h, .15], AGW, round=.02),
                       grp("nose", [box("corner", [half, y-h/2, 0], [.22, h, .3], AGW), cyl("curve", [half-.11, y+h*.16, 0], .11, .4, AGW, axis="z", mode="sub")], mode="sub", mirror="x"),
                       box("cheek_line", [0, y+h*.22, 0], [2*half+.2, .012, .3], SHADE, mode="seam", blend=.012),
                       box("wedge", [.29, y+h/2+.025, 0], [.16, .07, .09], PALE, rotate=[0, 0, -9], mirror="x")])
    wood += [nuki("Lower_nuki", 1.15, .24, .62), nuki("Head_nuki", 3.30, .26, .58),
             grp("Capital", [cyl("neck", [0, 3.56, 0], .19, .12, DKW),
                             masu("daito", .66, .42, AGW, at=[0, 3.60, 0]),
                             box("slot_x", [0, 4.02, 0], [.8, .22, .18], SHADE, mode="sub"),
                             box("slot_z", [0, 4.02, 0], [.18, .22, .8], SHADE, mode="sub")]),
             arm("Capital_arm", .60, 3.91, .22, .17, PALE)]
    metal = [grp("Foot_band", [ring("sleeve", .47, .76, .245, .19, BRONZE),
                               cyl("scallops", [0, .76, 0], .065, .7, BRONZE, axis="z", mode="sub", repeat=rad(4, 0)),
                               ring("rim", .47, .53, .262, .19, BRONZE),
                               ball("stud", [0, .61, 0], [.05, .05, .05], GOLD, repeat=rad(8, .246))]),
             grp("Neck_band", [ring("hoop", 3.06, 3.14, .217, .17, IRON), ring("hoop2", 3.46, 3.52, .212, .17, IRON)])]
    about = ("Temple column, 4 m. Mass: bevelled stone plinth, carved cushion base, swelling lathe shaft. Cut: lotus hollows, timber checks, beam noses. "
             "Two nuki pass through on +-x, locked by wedges; dished daito with a cross slot holds a bracket arm.")
    return about, [L("Stone", stone, .9), L("Wood", wood, .8), L("Metal", metal, .4, 1)]


def frog_leg_strut():
    D = .17; cx, cy, R = .76, .86, .56
    beam = grp("Beam", [box("beam", [0, .11, 0], [1.66, .22, .32], DKW, round=.03),
                        box("edge_line", [0, .165, 0], [2, .012, .5], SHADE, mode="seam", blend=.012),
                        box("low_line", [0, .055, 0], [2, .012, .5], SHADE, mode="seam", blend=.012),
                        grp("end_socket", [box("sink", [.83, .11, 0], [.05, .11, .16], SHADE)], mode="sub", mirror="x")])
    legs = grp("Legs", [box("body", [.36, .43, 0], [.72, .46, D], AGW),
                        cyl("outer_sweep", [cx, cy, 0], R, 1, AGW, axis="z", mode="sub"),
                        S("cylinder", "hollow", [0, .20, 0], [.84, 1, .62], AGW, rotate=[90, 0, 0], mode="sub"),
                        cyl("outer_bead", [cx, cy, 0], R+.04, 1, SHADE, axis="z", mode="seam", blend=.014),
                        S("cylinder", "inner_bead", [0, .20, 0], [.92, 1, .70], SHADE, rotate=[90, 0, 0], mode="seam", blend=.014),
                        grp("toe", [cyl("curl", [.66, .31, 0], .095, D+.02, AGW, axis="z", round=.08),
                                    ring_z("groove", [.66, .31], .062, .040, D, SHADE),
                                    cyl("eye", [.66, .31, 0], .018, D+.05, AGW, axis="z")])], mirror="x")
    carve = grp("Carving", [box("stem", [0, .26, 0], [.09, .12, .11], PALE),
                            grp("flower", [cyl("bloom", [0, .35, 0], .098, .13, PALE, axis="z", round=.1),
                                           box("petal_cuts", [0, .35, 0], [.014, .06, .4], SHADE, mode="sub", repeat=rad(8, .09, "z")),
                                           ring_z("heart_ring", [0, .35], .050, .034, .13, SHADE),
                                           cyl("heart", [0, .35, 0], .024, .16, GOLDW, axis="z", round=.3)]),
                            box("bud_link", [0, .47, 0], [.06, .09, .10], PALE),
                            grp("leaves", [almond("leaf", [0, 0, 0], .058, .15, .10, PALE), box("rib", [0, 0, 0], [.012, .2, .3], SHADE, mode="seam", blend=.012)], at=[.18, .285, 0], rotate=[0, 0, -62]),
                            cyl("tendril", [.33, .265, 0], .058, .10, PALE, axis="z"),
                            cyl("tendril_eye", [.33, .265, 0], .022, .4, SHADE, axis="z", mode="sub")], mirror="x")
    top = grp("Bearing", [box("pad", [0, .665, 0], [.46, .05, .22], DKW), masu("block", .34, .24, PALE, at=[0, .68, 0]),
                          box("slot", [0, .92, 0], [.5, .14, .14], SHADE, mode="sub")])
    about = ("Kaerumata. Mass: beam, one mirrored leg slab, bearing block. Cut: big cylinder gives the concave outer sweep, ellipse the hollow; bead grooves follow both curves; "
             "curled toes. Pierced centre: flower, leaves and tendrils bridging the hollow.")
    return about, [L("Wood", [beam, legs, carve, top], .8)]


GOLDW = "#c39a3c"
def ring_z(n, xy, ro, ri, d, c, **k):
    """Ring groove sunk into both faces of a +z disc of thickness d."""
    return grp(n, [grp("face", [cyl("o", [0, 0, 0], ro, .045, c, axis="z"), cyl("i", [0, 0, 0], ri, .2, c, axis="z", mode="sub")], at=[0, 0, d/2], mirror="z")], at=[xy[0], xy[1], 0], mode="sub", **k)


def ranma_panel():
    W, H, T, F = 1.82, .50, .10, .07
    frame = grp("Frame", [box("outer", [0, H/2, 0], [W, H, T], DKW, round=.015),
                          box("opening", [0, H/2, 0], [W-2*F, H-2*F, 1], DKW, mode="sub"),
                          box("bevel", [0, H/2, T/2], [W-2*F+.04, H-2*F+.04, .03], SHADE, mode="sub", mirror="z"),
                          box("mitre", [W/2-F/2, H-F/2, 0], [.008, .14, .3], SHADE, mode="seam", blend=.01, rotate=[0, 0, -45], mirror="x"),
                          box("mitre_low", [W/2-F/2, F/2, 0], [.008, .14, .3], SHADE, mode="seam", blend=.01, rotate=[0, 0, 45], mirror="x"),
                          cyl("peg", [W/2-F/2, F/2, 0], .014, T+.014, PALE, axis="z", mirror="x"),
                          cyl("peg_top", [W/2-F/2, H-F/2, 0], .014, T+.014, PALE, axis="z", mirror="x")])
    groove = lambda n, x, y, r: cyl(n, [x, y, 0], r, 1, SHADE, axis="z", mode="seam", blend=.014)
    above = lambda c: box("above_rail", [0, .55, 0], [2, 1, 1], c, mode="intersect")     # keeps y > .05
    swell = grp("Swell", [cyl("big", [-.07, .07, 0], .20, .078, AGW, axis="z", round=.06), cyl("small", [.18, .07, 0], .11, .062, AGW, axis="z", round=.06),
                          groove("g1", -.07, .07, .155), groove("g2", -.07, .07, .108), groove("g3", -.07, .07, .062), groove("g4", .18, .07, .068), above(AGW)])
    crest = [horn("crest", [-.055, .245, 0], .122, .022, .085, -35, 140, .086, PALE),
             horn("lip", [-.040, .238, 0], .070, .012, .045, -20, 150, .07, PALE),
             cyl("spray", [.085, .165, 0], .022, .075, PALE, axis="z"), cyl("spray2", [.115, .200, 0], .016, .065, PALE, axis="z"),
             box("spray_tie", [.085, .195, 0], [.085, .018, .045], PALE, rotate=[0, 0, 38])]
    cloud = grp("Cloud", [cyl("mid", [.17, .345, 0], .082, .09, PALE, axis="z", round=.08), cyl("left", [.085, .318, 0], .052, .08, PALE, axis="z", round=.08),
                          cyl("right", [.248, .322, 0], .058, .08, PALE, axis="z", round=.08), box("base", [.17, .295, 0], [.20, .05, .075], PALE),
                          groove("swirl1", .175, .340, .050), groove("swirl2", .165, .335, .022), groove("swirl3", .075, .312, .026), groove("swirl4", .255, .318, .030)])
    ties = [box("streak", [.04, .292, 0], [.10, .030, .055], AGW), box("streak_right", [.30, .322, 0], [.10, .030, .055], AGW),
            box("rail_tie", [.17, .425, 0], [.055, .03, .055], AGW), box("foot_tie", [.26, .13, 0], [.05, .03, .05], AGW)]
    unit = grp("Motif", [swell, *crest, cloud, *ties[:3]], repeat=lin(3, 1, 1, .56))
    ends = grp("End_fill", [box("streak", [-.815, .322, 0], [.09, .030, .055], AGW)])
    about = ("Ranma transom, 1.82 m, tiles sideways. Mass: mitred, pegged frame with a bevelled opening. Openwork: one wave-and-cloud motif repeated three times "
             "(swells with ring grooves, curling crest, swirled cloud), tied to frame and each other by thick bridges; both faces carved.")
    return about, [L("Wood", [frame, unit, ends], .75)]


ALL = {"bracket_cluster": ("columns", bracket_cluster), "column_temple": ("columns", column_temple),
       "frog_leg_strut": ("columns", frog_leg_strut), "ranma_panel": ("interior", ranma_panel)}
if __name__ == "__main__":
    for i in sys.argv[1:] or ALL:
        cat, f = ALL[i]; d = ROOT/"japanese/architecture"/cat/i
        about, layers = f()
        n = max(int(p.stem[1:]) for p in (d/"candidates").glob("c*.json"))+1
        (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02d}")
