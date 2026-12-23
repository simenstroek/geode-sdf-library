"""Panel job P10 (FORM RULE 17): access panel family. Starts from each spec.json: rim and door lines off, one feature per door.
Usage: python tools/designs/sk_p10.py [type ...]"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sdfkit import box
from scifi_kit import *
from sk_16 import clean
from sk_22 import DIR, slab, cut, line

OLD = {"frame_line", "door_line", "cover_line", "tall_line", "pressed"}

def strip(shapes):
    out = [s for s in shapes if s["name"] not in OLD]
    for s in out:
        if "children" in s: s["children"] = strip(s["children"])
    return out

def groove(n, x0, x1, y0, y1):
    """Seam cutter; a .001 thin one draws a single line. Starts above the back face, which stays flat."""
    return line(n, [box("g", [(x0+x1)/2, (y0+y1)/2, .11], [x1-x0, y1-y0, .2], DARK)])

# part -> {top-level group: [new children]}
FEATURES = {
    # raised field, corners clipped as the cover's, clear of levers and grip wells
    "panel_access_clamped": {"cover": [slab("field", .50, .28, .08, .112, .06, HULL_L, bev=.006, k=.003)]},
    # sunk field between the screw bosses
    "panel_access_handles": {"cover": [cut("field", .20, .38, .087, .045, HULL_L, k=.004)]},
    # inset outline of the door, even margin .04; it ends square against the latches
    "panel_access_recessed": {"door": [line("inset", [slab("in", .64, .34, 0, .2, .026, DARK, bev=0, k=0)])]},
    # one line from the latch cup, square to the top edge, over the bevels onto the frame
    "panel_access_flush": {g: [groove("latch_line", .2895, .2905, .06, .6)] for g in ("door", "frame")},
    # two joints square across the door, outboard of the tabs: end strips
    "panel_access_quarter_turn": {"door": [groove("end_lines", -.305, .305, -.5, .5)]},
    # tall raised field on the tall door, between the pull well and the screws
    "panel_access_split": {"door_tall": [slab("field", .125, .39, .045, .072, .03, HULL_L, bev=.005, k=.003, at=(.022, 0, 0))]},
}

if __name__ == "__main__":
    for t in sys.argv[1:] or FEATURES:
        spec = json.load(open(DIR / t / "spec.json"))
        for l in spec["layers"]:
            l["shapes"] = strip(l["shapes"])
        for name, kids in FEATURES[t].items():
            g, = [s for l in spec["layers"] for s in l["shapes"] if s["name"] == name]
            g["children"] += clean(kids)
        d = DIR / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        json.dump(spec, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
