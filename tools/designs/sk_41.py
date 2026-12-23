"""Batch SK41: frames that sit on a hull (back flat on z = 0, facing +z). Run: python tools/designs/sk_41.py [type ...] (writes the next free cNN.json)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, grp, lin, L
from scifi_kit import *

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/frames"
LINE, EMIT, RIM = "#62686f", "#fffbe6", "#fff0c0"


def octo(ch):
    """Clipped-corner rectangle prism along z, z0..z1."""
    def f(n, w, h, z0, z1, c, grow=0, **k):
        W, H, s = w+2*grow, h+2*grow, (ch+grow*.59)*2**.5
        zm, d = (z0+z1)/2, z1-z0
        return grp(n, [box("block", [0, 0, zm], [W, H, d], c),
                       box("clip", [W/2, H/2, zm], [s, s, d+1], c, mode="sub", rotate=[0, 0, 45], mirror="xy")], **k)
    return f

def rrect(r):
    """Rounded rectangle prism along z, z0..z1."""
    def f(n, w, h, z0, z1, c, grow=0, **k):
        W, H, R = w+2*grow, h+2*grow, max(r+grow, .01)
        zm, d = (z0+z1)/2, z1-z0
        return grp(n, [box("tall", [0, 0, zm], [W-2*R, H, d], c), box("wide", [0, 0, zm], [W, H-2*R, d], c),
                       cyl("corner", [W/2-R, H/2-R, zm], R, d, c, axis="z", mirror="xy")], **k)
    return f

def casting(outer, W, H, inner, w, h, d, c=HULL, bevel=.035, lip=.03, cuts=(), adds=(), seat=None, step=.014):
    """Frame body: front edge bevelled, sloped inner lip, optional seat (grow, floor z), flat back on z = 0."""
    kids = [outer("outline", W, H, -.15, d+.15, c),
            box("front", [0, 0, d-.5], [3, 3, 1], c, mode="intersect", blend=bevel, chamfer=True), *adds,
            inner("opening", w, h, -.4, d+.4, c, mode="sub", blend=lip, chamfer=True)]
    if seat:
        kids.append(inner("seat", w, h, seat[1], d+.4, c, grow=seat[0], mode="sub", blend=step, chamfer=True))
    return grp("casting", [*kids, *cuts, box("back", [0, 0, .5], [3, 3, 1], c, mode="intersect")])

def cbore(n, x, y, z, r=.016, c=HULL_D, **k):
    """(counterbore cutter, bolt on its floor) on the face z; mirror="xy" etc. goes on both."""
    return (cyl(n+"_cb", [x, y, z], r*1.6, .044, c, axis="z", mode="sub", round=.1, **k),
            bolt(n, [x, y, z-.022], r, **k))

def glass(shape, w, h, z=.008): return L("Glass", [shape("pane", w, h, z, z+.02, GLASS, grow=.025)], .08, 0)
def gasket(shape, w, h, z, width=.022):
    return L("Rubber", [grp("gasket", [shape("o", w, h, z-.006, z+.014, RUBBER, grow=width), shape("i", w, h, z-.1, z+.1, RUBBER, grow=-.004, mode="sub")])], .9, 0)
def lines(n, kids): return grp(n, kids, mode="seam", blend=.008, chamfer=True)
def joint(n, x0, x1, y0, y1): return lines(n, [box("j", [(x0+x1)/2, (y0+y1)/2, 0], [x1-x0, y1-y0, 2], LINE, mirror="xy")])


def frame_light_slot():
    W, H, w, h, d = 1.00, .40, .76, .17, .10
    o, i = rrect(.13), rrect(.06)
    pockets, bars, rims = [], [], []
    spots = [("top", .205, .1525, .24, .038, "xy"), ("end", .44, 0, .036, .12, "x")]
    for n, x, y, bw, bh, m in spots:
        pockets.append(box(n+"_pocket", [x, y, d], [bw+.024, bh+.016, .05], FRAME, mode="sub", round=.3, mirror=m))
        rims.append(box(n+"_rim", [x, y, d-.027], [bw+.008, bh+.002, .012], RIM, round=.4, mirror=m))
        bars.append(box(n+"_bar", [x, y, d-.020], [bw-.012, bh-.014, .016], EMIT, round=.6, mirror=m))
    cb, b = cbore("corner", .415, .134, d, .013, mirror="xy")
    body = casting(o, W, H, i, w, h, d, bevel=.028, lip=.022, seat=(.022, .065), cuts=[*pockets, cb,
                   joint("splits", .36, .8, 0, .5)])
    return ("Lit slot frame. One cast rounded frame, bevelled outer edge, sloped inner lip and seat step, glass set back; six light bars in sunk "
            "pockets (two top, two bottom, one each end), four bolts in counterbores, joint lines square to the ring. Mounts on a hull by the flat back on z=0.",
            [L("Hull", [body], .45, .5), L("Metal", [b], .35, 1), L("Light", rims+bars, .4, 0), glass(i, w, h), gasket(i, w, h, .065, .012)])


def frame_sleeve():
    W, H, ch, d, t = .90, .40, .09, .27, .045
    wall, hole = octo(ch), octo(ch-t*.59)
    w, h = W-2*t, H-2*t
    flange_ = octo(ch+.01)
    body = grp("casting", [
        flange_("flange", W+.10, H+.10, 0, .035, HULL_D),
        wall("sleeve", W, H, .01, d-.01, HULL, blend=.012),
        wall("lip", W, H, d-.06, d, HULL_L, grow=.012, blend=.004),
        hole("hole", w, h, -.4, d+.4, HULL, mode="sub", blend=.02, chamfer=True),
        # inner step at the mouth
        hole("mouth", w, h, d-.025, d+.4, HULL_L, grow=.012, mode="sub", blend=.006, chamfer=True),
        lines("girth", [box("rear", [0, 0, -.38], [3, 3, 1], LINE)]),
        # skin joints: square to the rims, from flange to lip
        lines("splits", [box("j", [0, .4, .5], [.52, .5, 2], LINE, mirror="y")]),
        box("flat", [0, 0, .5], [3, 3, 1], HULL_D, mode="intersect")])
    f = -h/2       # sleeve floor; the tread sits in a recess, its ribs flush with it
    pad = grp("floor_plate", [box("plate", [0, f-.016, .135], [.43, .016, .16], FRAME),
                              box("tread", [0, f-.006, .135], [.34, .012, .022], HULL_D, round=.2, repeat=lin(nz=3, sz=.048))])
    cuts, bolts = [], []
    for n, x, y, m in (("long", .22, .23, "xy"), ("side", .48, .09, "xy")):
        cuts.append(cyl(n+"_cb", [x, y, .035], .019, .03, FRAME, axis="z", mode="sub", round=.1, mirror=m))
        bolts.append(bolt(n, [x, y, .02], .012, mirror=m))
    body["children"][-1:-1] = [*cuts, box("tread_bed", [0, f, .135], [.44, .044, .17], FRAME, mode="sub")]
    return ("Slot sleeve. A long deep clipped-corner sleeve cast with its mounting flange: thickened front lip with an inner step, a girth line and skin "
            "joints square to the rims, a treaded plate on the inner floor, eight bolts in counterbores in the flange. Back flat on z=0.",
            [L("Hull", [body], .45, .5), L("Frame", [pad], .6, .7), L("Metal", bolts, .35, 1)])


def frame_tube_clamped():
    a, b, R, r, z = .405, .205, .11, .042, .066     # outer rail centre line: half width, half height, bend radius
    g, r2, z2 = .072, .020, .042                    # inner rail: inset from the outer one, radius, height
    o = rrect(R)
    sill = grp("sill", [o("o", 2*a, 2*b, 0, .028, HULL_D, grow=.052), o("i", 2*a, 2*b, -.2, .2, HULL_D, grow=-.102, mode="sub", blend=.008, chamfer=True)])
    def loop(n, a, b, R, r, z, c):
        elbow = grp("elbow", [{"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": R, "minor": r, "axis": "z", "color": c},
                              box("quadrant", [R, R, 0], [2*R, 2*R, 3*r], c, mode="intersect")], at=[a-R, b-R, z])
        return grp(n, [cyl("run_h", [0, b, z], r, 2*(a-R)+.004, c, axis="x", mirror="y"),
                       cyl("run_v", [a, 0, z], r, 2*(b-R)+.004, c, axis="y", mirror="x"),
                       grp("elbows", [elbow], mirror="xy")])
    def clamp(n, at, rot, m, s):
        """Built for a tube along x at the origin of the group (z = outer tube centre); s: which way (+-y) the inner rail lies."""
        kids = [cyl("saddle", [0, 0, 0], r+.016, .10, HULL_L, axis="x", round=.1),
                box("legs", [0, 0, -z/2], [.10, 2*(r+.016), z], HULL_L),
                cyl("saddle_in", [0, s*g, z2-z], r2+.012, .10, HULL_L, axis="x", round=.1),
                box("legs_in", [0, s*g, z2/2-z], [.10, 2*(r2+.012), z2], HULL_L),
                box("foot", [0, s*.0275, -z+.019], [.10, .245, .038], HULL_L, round=.1, blend=.008),
                cyl("cb", [0, -s*.074, -z+.038], .020, .032, HULL_D, axis="z", mode="sub", round=.1),
                cyl("cb2", [0, s*.128, -z+.038], .017, .032, HULL_D, axis="z", mode="sub", round=.1)]
        return grp(n, [grp("one", kids, at=at, rotate=[0, 0, rot])], mirror=m), \
               grp(n+"_bolts", [grp("one", [bolt("a", [0, -s*.074, -z+.022], .013), bolt("b", [0, s*.128, -z+.022], .011)], at=at, rotate=[0, 0, rot])], mirror=m)
    c1, b1 = clamp("clamp_long", [.18, b, z], 0, "xy", -1)
    c2, b2 = clamp("clamp_end", [a, 0, z], 90, "x", 1)
    return ("Tube frame with clamps. A double rail (a tube loop with a thinner one inside it, true elbows) on a flat sill, both held by six saddle clamps "
            "that wrap the two sections, each foot bolted in two counterbores. Back flat on z=0.",
            [L("Frame", [sill], .6, .7), L("Hull", [loop("tube", a, b, R, r, z, HULL), loop("rail", a-g, b-g, R-g, r2, z2, HULL), c1, c2], .45, .6),
             L("Metal", [b1, b2], .35, 1)])


def frame_window_armoured():
    W, H, w, h, d = .976, .776, .62, .44, .13
    o, i = octo(.14), octo(.075)
    cuts, bolts = [], []
    # corner blocks: the outer octagon (1.00 x .80) proud of the body, inner edge following the window, ends square to the frame's sides
    block = grp("corner_block", [octo(.15)("outer", 1.00, .80, 0, d+.028, HULL_L),
                                 i("window", w, h, -.4, .6, HULL_L, grow=.07, mode="sub", blend=.012, chamfer=True),
                                 box("corner", [.635, .585, .2], [.73, .83, .6], HULL_L, mode="intersect"),
                                 cyl("cb", [.375, .278, d+.028], .034, .044, HULL_D, axis="z", mode="sub", round=.1)], mirror="xy")
    bolts.append(bolt("corner", [.375, .278, d+.006], .022, mirror="xy"))
    ring_line = lines("ring", [o("inset", W, H, -.5, .5, LINE, grow=-.05)])
    cuts += [box("slot", [.415, 0, d], [.062, .26, .07], FRAME, mode="sub", round=.2, mirror="x", blend=.006),
             box("bar_bed", [0, -.315, d], [.34, .07, .032], HULL_D, mode="sub", round=.2, blend=.005), ring_line]
    body = casting(o, W, H, i, w, h, d, bevel=.04, lip=.035, seat=(.035, .07), cuts=cuts)
    latch = [box("insert", [.415, 0, d-.026], [.040, .235, .022], HULL_D, round=.3, mirror="x"),
             box("rib", [.415, 0, d-.014], [.016, .17, .014], STEEL, round=.4, mirror="x")]
    posts = [cyl("post", [.12, .325, d+.02], .016, .05, STEEL, axis="z", round=.1, mirror="x"),
             cyl("post_base", [.12, .325, d+.004], .026, .014, STEEL, axis="z", round=.2, mirror="x")]
    bar = [cyl("grip", [0, .325, d+.048], .018, .30, ACCENT, axis="x", round=.4)]
    low = [box("sill_plate", [0, -.315, d-.012], [.30, .044, .018], HULL_L, round=.2),
           bolt("sill_bolt", [.12, -.315, d-.006], .012, mirror="x")]
    return ("Armoured window frame. A heavy clipped-corner casting with a deep sloped lip and seat, glass set back on a gasket, four proud corner blocks "
            "with counterbored bolts, inserts in the side slots, a sill plate, a grab bar on the head and one line round the ring. Back flat on z=0.",
            [L("Hull", [body, block], .45, .5), L("Metal", bolts+posts+latch+low, .35, 1), L("Accent", bar, .6, 0), glass(i, w, h), gasket(i, w, h, .07, .012)])


def frame_window_clipped():
    W, H, w, h, d = 1.00, .80, .72, .52, .12
    o, i = octo(.15), octo(.085)
    cuts, bolts = [], []
    for n, x, y, m in (("top", .235, .358, "xy"), ("side", .458, .145, "xy")):
        cb, b = cbore(n, x, y, d, .013, mirror=m)
        cuts.append(cb); bolts.append(b)
    cuts += [joint("split_top", .09, .7, 0, .6),
             # lug beds: notches in the outer bevel, head and sides
             box("bed_head", [0, H/2, d], [.20, .075, .05], HULL_D, mode="sub", round=.1, mirror="y"),
             box("bed_side", [W/2, 0, d], [.075, .13, .05], HULL_D, mode="sub", round=.1, mirror="x")]
    body = casting(o, W, H, i, w, h, d, bevel=.05, lip=.028, seat=(.038, .072), cuts=cuts)
    lugs = [box("lug_head", [0, H/2-.022, d-.026], [.17, .044, .034], HULL_L, round=.15, mirror="y"),
            box("lug_side", [W/2-.022, 0, d-.026], [.044, .10, .034], HULL_L, round=.15, mirror="x")]
    return ("Window frame, clipped corners. A deep bevelled clipped-corner casting with a stepped gasket seat and sloped inner lip, glass set back, lugs in "
            "notches on all four sides, eight bolts in counterbores, split lines square to the head and sill. Back flat on z=0.",
            [L("Hull", [body, *lugs], .45, .5), L("Metal", bolts, .35, 1), glass(i, w, h), gasket(i, w, h, .072, .012)])


def frame_window_round():
    W, H, w, h, d = 1.00, .80, .74, .54, .10
    o, i = rrect(.15), rrect(.08)
    cuts, pins = [], []
    for n, x, y, pw, ph, m in (("head", 0, .31, .14, .056, "y"), ("side", .41, 0, .056, .14, "x")):
        cuts.append(box(n+"_port", [x, y, d], [pw, ph, .056], FRAME, mode="sub", round=.35, mirror=m, blend=.004))
        dx, dy = (.03, 0) if pw > ph else (0, .03)
        pins += [cyl(n+"_pin_a", [x-dx, y-dy, d-.022], .014, .024, STEEL, axis="z", round=.2, mirror=m),
                 cyl(n+"_pin_b", [x+dx, y+dy, d-.022], .014, .024, STEEL, axis="z", round=.2, mirror=m)]
    cb, b = cbore("corner", .395, .295, d, .012, mirror="xy")
    cuts += [cb, joint("splits", .20, .8, .14, .6)]
    # one rounded box, not the union in rrect: a chamfer on a union leaves ticks at the corners
    def whole(n, W, H, z0, z1, c, **k): return box(n, [0, 0, (z0+z1)/2], [W, z1-z0, H], c, axis="z", bevel=.15/(H/2), **k)
    body = casting(whole, W, H, i, w, h, d, bevel=.055, lip=.016, seat=(.026, .055), step=.003, cuts=cuts)
    return ("Window frame, round corners. A rounded frame with a broad sloped front face, crisp sloped lip and gasket step, glass set back, four sunk "
            "service ports with two contact pins each, corner bolts in counterbores and joint lines square to the ring. Back flat on z=0.",
            [L("Hull", [body], .45, .5), L("Metal", pins+[b], .35, 1), glass(i, w, h, .004), gasket(i, w, h, .055, .012)])


TYPES = {f.__name__: f for f in (frame_light_slot, frame_sleeve, frame_tube_clamped, frame_window_armoured, frame_window_clipped, frame_window_round)}

if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES:
        d = PARTS / t / "candidates"
        num = max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0) + 1
        about, layers = TYPES[t]()
        json.dump({"about": about, "layers": layers}, open(d / f"c{num:02}.json", "w"), indent=1)
        print(t, f"c{num:02}")
