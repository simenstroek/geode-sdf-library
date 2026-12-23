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
        add.append(grp(f"flange{i}", [cyl("disc", [0, 0, FT/2], FR, FT, HULL_L, axis="z", round=.12)], blend=.012, **k))
        cut.append(grp(f"bore{i}", [cyl("bore", [0, 0, .03], .8*R, .09, HULL_D, axis="z"),
                                    grp("holes", [cyl("hole", [0, 0, FT], .015, .05, HULL_D, axis="z")], repeat=rad(8, BC, "z"))], mode="sub", blend=.004, **k))
        bolts.append(grp(f"nuts{i}", [cyl("nut", [0, 0, -.006], .0136, .02, STEEL, axis="z", round=.25)], repeat=rad(8, BC, "z"), **k))
    return add, cut, bolts

def pipe_cross():
    y = .34; o = [0, y, 0]
    add, cut, bolts = weld_ends([([.3, y, 0], "+x"), ([-.3, y, 0], "-x"), ([0, y+.3, 0], "+y"), ([0, .04, 0], "-y")])
    # soft only where arm meets arm; shoulders, hub faces and collars are machined: crisp
    body = [cyl("across", o, R, .64, HULL, axis="x"), cyl("up", o, R, .64, HULL, axis="y", blend=.015),
            cyl("swell_x", o, .1, .3, HULL, axis="x", round=.12), cyl("swell_y", o, .1, .3, HULL, axis="y", round=.12, blend=.018),
            cyl("hub", o, .135, .21, HULL, axis="z", round=.1, blend=.006),
            cyl("pocket", [0, y, .105], .105, .024, HULL, axis="z", mode="sub", blend=.003, mirror="z"),
            cyl("boss", [0, y, .09], .06, .06, HULL_L, axis="z", round=.1, blend=.005, mirror="z"),
            cyl("collar_x", [.245, y, 0], .1, .03, HULL_L, axis="x", round=.15, mirror="x"),
            grp("collar_y", [cyl("c", [0, .245, 0], .1, .03, HULL_L, axis="y", round=.15, mirror="y")], at=o)]
    return "Four-way cross, one casting with machined faces: small fillets where the arms meet, crisp hub, shoulders and collars, flanges welded on, a drain plug.", [
        L("Hull", [grp("casting", body+add+cut)], .5, .7), L("Metal", bolts, .4, .9),
        L("Accent", [S("polygon", "plug", [0, y, .126], [.05, .02, .05], BRONZE, points=6, axis="z", round=.2)], .5, .6)]

if __name__ == "__main__":
    d = pathlib.Path(__file__).parents[2]/"scifi_kitbash/parts/pipes/pipe_cross/candidates"
    a, l = pipe_cross(); (d/"c91.json").write_text(json.dumps({"about": a, "layers": l}, indent=1))
