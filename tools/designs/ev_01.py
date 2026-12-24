"""Everyday animals, the worked examples: cow, pig."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *

M = dict(mirror="x")
def cow():
    W, K, P, PD, H = "#f1ebdd", "#2b2725", "#e2a79b", "#c98579", "#4a4038"
    b = body(H=1.40, L=1.66, belly=.44, r=.335, t=.098, c=W, hoof=dict(r=.078, h=.095, horn=H, cloven=True), step=.16, sag=.03)
    neck = [spl("neck", [(0, 1.12, .52, .235), (0, 1.22, .80, .185), (0, 1.31, 1.00, .150)], W, .06), spl("dewlap", [(0, .80, .66, .10), (0, .95, .86, .075), (0, 1.12, 1.02, .070)], W, .06)]
    hips = [ball("hip_bone", [.215, 1.285, -.44], [.13, .10, .17], W, blend=.05, **M)]
    h = Head(K)
    h.mass(spl("topline", [(0, .06, .02, .17), (0, .075, .28, .175), (0, .03, .56, .135), (0, -.02, .82, .125)], K), spl("middle", [(0, -.07, .12, .16), (0, -.09, .40, .145), (0, -.10, .72, .125), (0, -.10, .86, .125)], K, .06), ball("jowl", [.085, -.12, .20], [.17, .34, .38], K, blend=.05, **M),
           spl("orbit", [(.15, .10, .22, .05), (.165, .10, .32, .05), (.13, .06, .42, .04)], K, .04, **M), ball("poll", [0, .17, .06], [.30, .15, .18], K, blend=.05), ball("muzzle", [0, -.075, .885], [.345, .27, .24], P, blend=.05), ball("chin", [0, -.19, .84], [.20, .10, .20], P, blend=.03))
    h.mass(patches("blaze", h.coat, [patch("star", (0, .22, .30), (.13, .30, .34)), patch("stripe", (0, .10, .62), (.10, .30, .60))], W, .010, blend=.05))
    h.nostril((.085, -.03, .98), 36, (.052, .042), 22, c="#5b2f2b"); h.line("mouth", [(.99, -.155), (.92, -.165), (.82, -.160), (.72, -.135)], .014, "#6b3a35", deep=.012)
    h.eye((.16, .10, .31), 64, .064, .050, -8, sink=.12, iris="#2a1a12", el=6, brow=.7); h.ear((.17, .11, .05), (0, 30, -92), .36, .19, inner=P)
    h.horn.append(spl("horn", [(.10, .17, .04, .050), (.22, .23, .04, .046), (.30, .33, .06, .034), (.31, .42, .08, .014)], "#d9cba8", **M))
    hd = h.place((0, 1.34, 1.00), (28, 0, 0), .53)
    under = [*b.coat, *neck, *hips]
    pt = patches("black", under, [patch("shoulder_l", (.32, 1.10, .42), (.56, .74, .62)), patch("shoulder_r", (-.32, 1.22, .30), (.60, .58, .50)), patch("rump_l", (.30, 1.18, -.46), (.60, .56, .66)), patch("rump_r", (-.32, 1.02, -.62), (.52, .72, .44)), patch("flank_l", (.36, .86, -.02), (.26, .26, .34)),
          patch("flank_r", (-.36, .90, -.16), (.30, .34, .40)), patch("collar", (.02, 1.20, .92), (.60, .56, .36)), patch("back", (-.05, 1.42, .02), (.36, .22, .34))], K, only=("barrel", "topline", "belly", "neck", "dewlap", "hip_bone", "fl_blade", "fr_blade", "fl_tri", "fr_tri", "fl_point", "fr_point", "hl_thigh", "hr_thigh", "hl_ham", "hr_ham"))
    udder = [ball("udder", [0, .585, -.34], [.30, .26, .36], P), *[spl(f"teat{i}", [(.065, .50, z, .022), (.070, .435, z, .017)], PD, .012, **M) for i, z in enumerate((-.27, -.41))]]
    tl = tail([(0, 1.27, -.80, .035), (0, 1.18, -.90, .028), (.01, .90, -.93, .022), (.02, .66, -.92, .020)], W, (.24, .045, K))
    return animal("cow", ["heifer", "moo cow", "cattle", "dairy cow", "calf"], "Standing dairy cow: long deep barrel on short legs with cloven hooves, hip bones, dewlap, broad head with pink muzzle, ears out to the side, short horns, udder; black patches in the white coat.",
                  "beef", b.core, [*under, *hd["coat"], *tl, pt], hd, b.horn, udder)
def pig():
    P, D, H = "#eeb3a6", "#d98f84", "#6a5248"
    b = body(H=.72, L=.94, belly=.30, r=.215, t=.062, c=P, hoof=dict(r=.040, h=.050, horn=H, cloven=True), step=.08, sag=.015)
    neck = [spl("neck", [(0, .47, .34, .205), (0, .48, .50, .170)], P, .06)]
    h = Head(P)
    h.mass(spl("topline", [(0, .06, .05, .30), (0, .05, .30, .27), (0, -.03, .60, .19), (0, -.07, .88, .150)], P), ball("cheek", [.17, -.12, .24], [.30, .42, .46], P, blend=.08, **M), spl("jaw", [(0, -.20, .30, .16), (0, -.20, .66, .105), (0, -.19, .80, .08)], P, .06), cyl("snout", [0, -.07, .98], .165, .12, D, axis="z", round=.35, blend=.02))
    h.F = Hide(h.coat); h.coat += [cyl("nostril", [.062, -.065, 1.04], .034, .10, "#8a4a45", axis="z", mode="sub", blend=.008, **M)]
    h.line("mouth", [(.90, -.215), (.78, -.225), (.62, -.20), (.50, -.15)], .016, "#9a564f", deep=.014); h.eye((.19, .10, .42), 50, .050, .046, -6, sink=.10, iris="#2a1a12", el=10, brow=.6)
    h.ear((.17, .26, .16), (38, 26, -26), .42, .30, inner=D)
    hd = h.place((0, .50, .50), (12, 0, 0), .40)
    curl = [spl("tail", [(0, .56, -.42, .018), (.03, .60, -.48, .016), (.0, .635, -.50, .015), (-.035, .60, -.505, .014), (-.01, .565, -.53, .013), (.03, .585, -.555, .011)], D, .012)]
    return animal("pig", ["hog", "sow", "swine", "piggy", "boar"], "Standing farm pig: round barrel on short legs with cloven trotters, heavy cheeks, flat snout disc with two nostrils, ears tipping forward, curled tail.",
                  "pork", b.core, [*b.coat, *neck, *hd["coat"], *curl], hd, b.horn, coat_material="skin", coat_name="Skin")
TYPES = {"cow": cow, "pig": pig}
if __name__ == "__main__": write(TYPES, sys.argv[1:])
