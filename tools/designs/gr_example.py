"""Worked example for tools/grow_kit.py: a cup, a floor lamp and a box with a hinged lid."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


@piece("cup")
def cup():
    # real size 9 cm across, 7.5 cm high; empty, the drink is a socket
    C = "#f1efe9"
    bowl = shell("bowl", [[.024, 0], [.026, .006], [.034, .018], [.042, .042], [.045, .075]], .0035, C, floor=.008)
    # one half ring, cut off at the wall by the same bowl, so it never shows inside
    ear = grp("ear", [torus("ring", [.050, .045, 0], .0215, .0046, C, axis="z"), bx("keep", .042, .1, 0, .09, -.02, .02, C, mode="intersect")], blend=.003)
    return "Cup 9 cm wide, thin wall, foot ring, ear", [layer("Porcelain", "porcelain", [bowl, ear])], {"mount": "surface", "setting": ["kitchen"], "sockets": {"drink": {"for": "water", "at": [0, .062, 0], "size": .078}}}


@piece("lamp")
def lamp():
    # floor lamp 1.55 m: nothing thinner than 1% of that (.016), or it breaks up
    M, W, B = "#6b6258", "#efe6d2", "#fff3cf"
    stand = [lathe("foot", [0, 0, 0], [[.15, 0], [.15, .012], [.13, .022], [.03, .032], [.014, .05]], M), rod("pole", [0, .03, 0], [0, 1.30, 0], .013, M),
             cyl("collar", [0, .78, 0], .016, .03, M, round=.2), rod("spider", [0, 1.29, 0], [.172, 1.29, 0], .008, M, mirror="x")]
    shade = [shell("shade", [[.19, 1.24], [.135, 1.55]], .016, W, floor=-1)]
    trim = [ring("hem", 1.24, 1.258, .196, .180, "#cdbf9f"), ring("top", 1.534, 1.552, .141, .125, "#cdbf9f")]
    return "Floor lamp 1.55 m: weighted foot, pole, open drum shade on a spider, bulb inside", [layer("Steel", "steel", stand, finish="painted"), layer("Cloth_shade", "linen", shade+trim, rough=.9), layer("Lamp", "lamp", [ball("bulb", [0, 1.35, 0], .06, B), cyl("neck", [0, 1.31, 0], .014, .05, B)])], {"setting": ["home"]}


@piece("box")
def box_():
    # wooden box .40 x .26 x .22 with an open lid
    A, D, S_ = "#b88952", "#9c7040", "#8d9195"
    body = [bx("body", -.20, .20, 0, .14, -.13, .13, A, round=.02), bx("inside", -.187, .187, .012, .2, -.117, .117, D, mode="sub"),
            grp("finger_joints", [bx("line", .186, .188, -.02, .16, .12, .14, D)], mode="seam", blend=.0015, mirror="xz")]
    lid = [grp("lid", [bx("plate", -.20, .20, 0, .06, 0, .26, A, round=.02), bx("hollow", -.187, .187, -.05, .048, .013, .247, D, mode="sub")], at=[0, .142, -.13], rotate=[-105, 0, 0])]
    hinge = [cyl("hinge", [.12, .141, -.134], .006, .05, S_, axis="x", mirror="x")]
    return "Box: joined boards, hinged lid stands open", [layer("Wood", "lumber", body), layer("Wood_lid", "lumber", lid), layer("Steel", "steel", hinge)], {"mount": "surface", "parts": {"lid": part(["Wood_lid"], "hinge", [0, .141, -.134], [1, 0, 0])}}


# run(__file__)   # your script ends with this line; off here, because cup, lamp and box are finished pieces by now
