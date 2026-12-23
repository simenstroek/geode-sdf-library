"""Level pieces for the FORM RULES in _brief/SCIFI.md: what "one piece of material" looks like. Writes pipe_cross."""
import sys, json, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from sdfkit import *
from scifi_kit import *
R, FR, FT, BC = .08, .136, .04, .109                        # the set's pipe standard
AX = {"+x": [0, 90, 0], "-x": [0, -90, 0], "+y": [-90, 0, 0], "-y": [90, 0, 0], "+z": [0, 0, 0], "-z": [0, 180, 0]}

def weld_ends(ends):
    """(shapes to add, shapes to cut, bolts) for flanges forged onto pipes that stop at (at, dir). Put add + cut in the group of the pipe."""
    add, cut, bolts = [], [], []
    for i, (at, d) in enumerate(ends):
        k = dict(at=at, rotate=AX[d])
        add.append(grp(f"flange{i}", [cyl("disc", [0, 0, FT/2], FR, FT, HULL_L, axis="z", round=.12)], blend=.03, **k))
        cut.append(grp(f"bore{i}", [cyl("bore", [0, 0, .03], .8*R, .09, HULL_D, axis="z"),
                                    grp("holes", [cyl("hole", [0, 0, FT], .015, .05, HULL_D, axis="z")], repeat=rad(8, BC, "z"))], mode="sub", blend=.004, **k))
        bolts.append(grp(f"nuts{i}", [cyl("nut", [0, 0, -.006], .0136, .02, STEEL, axis="z", round=.25)], repeat=rad(8, BC, "z"), **k))
    return add, cut, bolts

def pipe_cross():
    y = .34; o = [0, y, 0]
    add, cut, bolts = weld_ends([([.3, y, 0], "+x"), ([-.3, y, 0], "-x"), ([0, y+.3, 0], "+y"), ([0, .04, 0], "-y")])
    body = [cyl("across", o, R, .64, HULL, axis="x"), cyl("up", o, R, .64, HULL, axis="y", blend=.03),
            cyl("swell_x", o, .1, .3, HULL, axis="x", round=.3, blend=.03), cyl("swell_y", o, .1, .3, HULL, axis="y", round=.3, blend=.03),
            cyl("hub", o, .13, .2, HULL, axis="z", round=.3, blend=.035),
            cyl("pocket", [0, y, .105], .092, .03, HULL, axis="z", round=.3, mode="sub", blend=.012, mirror="z"),
            cyl("boss", [0, y, .09], .056, .06, HULL, axis="z", round=.3, blend=.016, mirror="z")]
    return "Four-way cross, one casting: swelled arms run into a round hub with soft fillets, flanges forged on, a dished boss with a drain plug.", [
        L("Hull", [grp("casting", body+add+cut)], .5, .7), L("Metal", bolts, .4, .9),
        L("Accent", [S("polygon", "plug", [0, y, .126], [.05, .02, .05], BRONZE, points=6, axis="z", round=.2)], .5, .6)]

if __name__ == "__main__":
    d = pathlib.Path(__file__).parents[2]/"scifi_kitbash/parts/pipes/pipe_cross/candidates"
    a, l = pipe_cross(); (d/"c90.json").write_text(json.dumps({"about": a, "layers": l}, indent=1))
