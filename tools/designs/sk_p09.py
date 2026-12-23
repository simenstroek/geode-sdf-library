"""Batch P09 (FORM RULE 17): panel work only, on sensors, vents, the cooler housing and the armoured leg.
Each part starts from the candidate that equals its promoted spec.json; only the named seam groups are replaced.
usage: python tools/designs/sk_p09.py  (writes the next free candidate, prints it)"""
import copy, glob, json, math, os, re
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "scifi_kitbash", "parts")

def box(name, at, size, **k): return {"name": name, "brush": "cube", "at": at, "size": size, "blend": 0, **k}
def span(name, x, y, z, **k):                      # box from its ranges
    r = (x, y, z); return box(name, [round((a+b)/2, 4) for a, b in r], [round(b-a, 4) for a, b in r], **k)
def chamfer(axis, a, b, ca, cb, L, c=0):
    """45 degree cuts of leg L at the four corners of the rectangle ca+-a by cb+-b, seen along `axis`."""
    i = "xyz".index(axis); j, k = [n for n in (0, 1, 2) if n != i]; s = L*math.sqrt(2); out = []
    for sj in (-1, 1):
        for sk in (-1, 1):
            at = [c, c, c]; at[j] = ca+sj*a; at[k] = cb+sk*b
            size = [s, s, s]; size[i] = .5; rot = [0, 0, 0]; rot[i] = 45
            out.append(box(f"k{sj}{sk}", [round(v, 4) for v in at], [round(v, 4) for v in size], rotate=rot, mode="sub"))
    return out

def find(node, name):
    """(parent list, index) of every group or shape called `name`."""
    kids = node.get("children") or node.get("shapes") or node.get("layers") or []
    for i, c in enumerate(kids):
        if c.get("name") == name: yield kids, i
        else: yield from find(c, name)
def one(spec, name, seam=False):
    hits = [(l, i) for l, i in find(spec, name) if not seam or l[i].get("mode") == "seam"]; assert len(hits) == 1, (name, len(hits)); return hits[0]
def lines(spec, name, kids):
    """Give the seam group `name` new children (colour kept from the old ones)."""
    l, i = one(spec, name, True); g = l[i]
    col = g.get("color") or re.search(r"'color': '(#\w+)", str(g)).group(1)
    def paint(n):
        if n.get("brush"): n["color"] = col
        for c in n.get("children", []): paint(c)
    for c in kids: paint(c)
    g["children"] = kids; return g

def sensor_ball(s):
    # cheek cover: its sides take the blade's taper, its top goes round the boss
    old = [c for c in one(s, "cheek")[0][one(s, "cheek")[1]]["children"]]
    taper = [dict(copy.deepcopy(c), blend=0, at=[c["at"][0], c["at"][1], c["at"][2]+d]) for c, d in ((next(x for x in old if x["name"] == n), d) for n, d in (("taper", -.03), ("taper_b", .03)))]
    lines(s, "cover", [span("cover", (.31, .37), (.30, .47), (-.14, .10))] + taper +
          [{"name": "round_boss", "brush": "cylinder", "at": [.34, .57, -.02], "size": [.31, .2, .31], "axis": "x", "mode": "sub", "blend": 0}])
    # rear: round cover concentric with the ball, a strap over the crown that crosses the joint ring and ends on the window
    lines(s, "rear", [{"name": "cover", "brush": "cylinder", "at": [0, .555, -.3], "size": [.22, .24, .22], "axis": "z", "blend": 0},
                      span("strap", (-.045, .045), (.6, 1.0), (-.26, .17), blend=.025)])

def camera_block(s):
    # hatch outline with 45 degree corners, running on over the brow to the lens boss
    lines(s, "hatch_line", [span("cover", (-.135, .135), (.19, .29), (.062, .248))] + chamfer("y", .135, .093, 0, .155, .035, .24) +
          [span("strap", (-.065, .065), (.16, .6), (.2, .6), blend=.03)])

def camera_hooded(s):
    # side cover follows the body's rear corners and runs under the hood; its top line turns up and over the back
    lines(s, "side_cover", [span("cover", (.14, .22), (.335, .505), (-.358, 0))] + chamfer("x", .179, .085, -.179, .42, .045, .18))
    g = one(s, "side_cover"); g[0][g[1]]["children"].append(span("over_back", (-.3, .3), (.505, .8), (-.2, 0), blend=.03, color=g[0][g[1]]["children"][0]["color"]))

def sensor_head_wide(s):
    # back of the centre block: panel with the face's corners, running over the top bevel to the hatch
    lines(s, "rear_cover", [span("plate", (-.17, .17), (.43, .68), (-.5, -.36))] + chamfer("z", .17, .125, 0, .555, .07, -.43) +
          [span("strap", (-.075, .075), (.66, 1.0), (-.5, -.2), blend=.035)])
    # pod lids: even margin on the flat top, one strap forward over the bevel onto the lens frame
    lines(s, "top_cover", [span("plate", (-.155, .155), (.16, .28), (-.17, .15))] + chamfer("y", .155, .16, 0, -.01, .04, .22) +
          [span("strap", (-.065, .065), (.17, .4), (.08, .4), blend=.03)])

def sensor_turret_multi(s):
    # pod side cover: corners as the pod's, and a strap up over the top edge to the centre block
    lines(s, "side_cover", [span("plate", (.075, .175), (-.145, .125), (-.21, .15))] + chamfer("x", .135, .18, -.01, -.03, .035, .125) +
          [span("strap", (-.3, .175), (.08, .4), (-.11, .05), blend=.03)])

def intake_scoop_louvre(s):
    # one casting joint right round the duct, parallel to the lip and flange
    g = one(s, "top_cover"); kids = g[0][g[1]]["children"]
    kids.append(span("joint", (-1.5, 1.5), (-1.5, 1.5), (.66, 2), color=kids[0]["color"]))

def cowl_opening(s):
    # two lines square to the flange and lip, over the top, the brow and underneath
    g = one(s, "cover_line"); kids = g[0][g[1]]["children"]
    kids.append(span("ribs", (-.39, .39), (-1, 1), (.03, 1), color=kids[0]["color"]))

def cooler_housing(s):
    # the stepped double outline ran under the ports: replaced by one joint behind them, parallel to the flange
    lines(s, "side_panel", [span("aft", (-1, 1), (-1, 1), (.12, 1.5))])

def leg_landing_armoured(s):
    # thigh hatch with the face's corners; a band crosses both long bevels onto the sides
    lines(s, "hatch_line", [span("plate", (-.135, .135), (-.215, .2), (.14, .24))] + chamfer("z", .135, .2075, 0, -.0075, .05, .19) +
          [span("band", (-.5, .5), (-.075, .035), (.05, .4), blend=.03)])

PARTS = {"sensors/sensor_ball": sensor_ball, "sensors/camera_block": camera_block, "sensors/camera_hooded": camera_hooded,
         "sensors/sensor_head_wide": sensor_head_wide, "sensors/sensor_turret_multi": sensor_turret_multi,
         "vents/intake_scoop_louvre": intake_scoop_louvre, "vents/cowl_opening": cowl_opening,
         "thermal/cooler_housing": cooler_housing, "landing/leg_landing_armoured": leg_landing_armoured}
BASE = {"sensors/sensor_ball": 4, "sensors/camera_block": 5, "sensors/camera_hooded": 5, "sensors/sensor_head_wide": 6,
        "sensors/sensor_turret_multi": 4, "vents/intake_scoop_louvre": 4, "vents/cowl_opening": 5,
        "thermal/cooler_housing": 3, "landing/leg_landing_armoured": 4}

if __name__ == "__main__":
    import sys
    for p, f in PARTS.items():
        if sys.argv[1:] and p.split("/")[1] not in sys.argv[1:]: continue
        d = os.path.join(ROOT, p, "candidates")
        s = json.load(open(os.path.join(d, f"c{BASE[p]:02}.json"))); f(s)
        n = 1 + max(int(re.search(r"c(\d+)\.json", x).group(1)) for x in glob.glob(os.path.join(d, "c*.json")))
        json.dump(s, open(os.path.join(d, f"c{n:02}.json"), "w"), indent=1); print(p, f"c{n:02}")
