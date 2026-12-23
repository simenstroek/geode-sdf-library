"""Batch P08, FORM RULE 17: panel lines that follow the shape. Starts from each part's spec.json and replaces only the panel work.
python tools/designs/sk_p08.py [type ...]   writes the next free candidates/cNN.json.
Left alone (lines already follow): wall_window_octagon, corner_edge_y, corner_round_cover."""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import box, cyl, grp
from scifi_kit import DARK
from panel_lines import follow
from sk_24 import turn, span

PARTS = ROOT / "scifi_kitbash/parts"


def find(x, name):
    for c in x:
        if c["name"] == name: return c
        r = find(c.get("children", []), name)
        if r: return r


def parent(x, name):
    for c in x:
        if c["name"] == name: return x
        r = parent(c.get("children", []), name)
        if r is not None: return r


def seam(n, kids, d=.009):
    return grp(n, kids, mode="seam", blend=d)


def rect(x0, x1, y0, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def fol(n, pts, margin, t=.07, **k): return follow(n, pts, margin, t=t, c=DARK, inside=(0, 0, -1), **k)


def armour_cap_pyramid(h):
    # shoulder joint turns up a short neck into a hatch that tapers with the front shoulder facet
    face = [(-.199, 0, .48), (.199, 0, .48), (.076, .41, .182), (-.076, .41, .182)]
    low = find(h, "waist")["children"][0]
    hatch = follow("hatch", face, [.075, .042, .1, .042], corner=.03, inside=(0, 0, .2), t=.06, c=DARK)
    h.remove(find(h, "hatch_line"))
    find(h, "waist")["children"] = [low, hatch, span("neck", (-.055, .055), (-.05, .11), (.3, .7), DARK, blend=.025)]


def plate_hex_long(h):
    # cover parallel to the raised middle and its 45 degree corner notches; two lines run down over its edge to the lip
    find(h, "cover_line")["children"] = [fol("cover", rect(-.28, .28, -.29, .29, .178), [.105, .115, .105, .115], corner=.07),
                                         span("run_down", (-.06, .06), (-.6, -.15), (.13, .3), DARK, blend=.03)]
    find(h, "end_joint")["children"] = find(h, "end_joint")["children"][:1]


def shield_radiation(h):
    # top cover: parallel to the pad, 45 degrees past the bolts, its lower edge concentric with the round insert
    find(h, "covers")["children"] = [fol("cover", rect(-.045, .305, .08, .395, .241), 0, corner=.09),
                                     cyl("round_insert", [.13, 0, .241], .212, .2, DARK, axis="z", mode="sub", blend=.02)]
    # one line parallel to the foot and the pad side, over the pad's edge onto the leaf
    find(h, "low_cover")["children"] = [fol("lower", rect(.012, .62, -.66, -.27, .241), 0, corner=.045)]


def panel_six_plates(h):
    find(h, "hatch")["children"] = [fol("cover", rect(-.491, -.009, -.491, .491, .085), [.12, .085, .3, .085], corner=.07)]
    # one straight line at the tall cover's height, over the wide plate from side to side; ends stay in the 18 mm joints
    # plain boxes: follow()'s long edge cutters coarsen the size gate on a flat tile
    tab = grp("tab", [box("t", [.25, .19, .098], [.13, .06, .2], DARK),
                      box("end", [.315, .22, .098], [.042, .042, .3], DARK, mode="sub", rotate=[0, 0, 45]),
                      box("end_l", [.185, .22, .098], [.042, .042, .3], DARK, mode="sub", rotate=[0, 0, 45])], mode="sub", blend=.008)
    find(h, "step")["children"] = [span("band", (.005, .495), (.19, .495), (.063, .133), DARK), tab]
    h.remove(find(h, "lower"))


def armour_hex(h):
    r = .14 / math.cos(math.radians(30))
    pts = [(r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), .108) for a in range(0, 360, 60)]
    find(h, "hatch_line")["children"] = [fol("cover", pts, 0, t=.05, corner=.025, tabs=[(1, .5, .09, .025)]),
                                         span("run_down", (-.045, .045), (-.296, -.1), (.083, .16), DARK, blend=.025)]


def armour_trapezoid(h):
    face = [(-.3032, -.222, .108), (.3032, -.222, .108), (.1572, .222, .108), (-.1572, .222, .108)]
    find(h, "hatch_line")["children"] = [fol("cover", face, [.05, .095, .25, .095], t=.05, corner=.035)]


def corner_armoured_three(h):
    # each plate: one line square from the pocket over the lapped edge onto the next face, one square from the pocket to the foot
    for k in range(3):
        g = find(h, "panel" + "_t"*k)
        a = turn(span("a", (-.27, .34), (-.6, -.22), (.075, .175), DARK), k)
        g["children"] = [a]


def corner_block_chamfer(h):
    # per face an octagon parallel to the face's edges and chamfers, joined to the next face by a band square over the chamfer
    q, t = -.16, .14
    face = grp("field", [box("sq", [q, q, t], [.21, .21, .1], DARK),
                         box("clip", [q, q, t], [.198, .198, .2], DARK, mode="intersect", rotate=[0, 0, 45], blend=.015)])
    band = span("band", (q, 1), (q-.042, q+.042), (q, 1), DARK, blend=.022)
    kids = [turn(face, k) for k in range(3)] + [turn(band, k) for k in range(3)]
    host = parent(h, "panel")
    i = host.index(find(h, "panel"))
    host[i] = seam("panel", kids, .008)
    for n in ("panel_t", "panel_t_t"): host.remove(find(h, n))


if __name__ == "__main__":
    todo = {f.__name__: f for f in (armour_cap_pyramid, plate_hex_long, shield_radiation, panel_six_plates, armour_hex,
                                     armour_trapezoid, corner_armoured_three, corner_block_chamfer)}
    for n in sys.argv[1:] or todo:
        d = PARTS / ("corners" if n.startswith("corner") else "panels") / n
        spec = json.loads((d / "spec.json").read_text())
        todo[n](next(l for l in spec["layers"] if l["name"] == "Hull")["shapes"])
        num = max([int(p.stem[1:]) for p in (d / "candidates").glob("c*.json")], default=0) + 1
        (d / "candidates" / f"c{num:02}.json").write_text(json.dumps(spec, indent=1))
        print(n, f"c{num:02}")
