"""Clothes standing as if worn by nobody (the tie lies flat). python tools/designs/ev_16.py [id ...] [cNN]."""
from ev_11 import *

def oval(n, at, w, h, d, c, **k): return S("cylinder", n, at, [w, h, d], c, **k)
def fold(n, at, dim, c, rot=0, **k):
    """A soft shallow dent."""
    return ball(n, at, dim, c, mode="sub", blend=.014, rotate=[0, 0, rot], **k)
def sleeve(n, a, b, r0, c, dark, cuff=None, r1=None):
    """Tube from shoulder a to wrist b, open and dark at the end."""
    d = [q-p for p, q in zip(a, b)]; l = math.hypot(*d); u = [x/l for x in d]
    at = lambda t: [p+t*x for p, x in zip(b, u)]
    k = [rod("tube", a, b, r0, c, round=.3), ball("shoulder", a, 2*r0, c)]
    if cuff: k.append(rod("cuff", at(-.05), b, r0+.008, cuff))
    k.append(rod("bore", at(-.07), at(.05), r0*.72, dark, mode="sub"))
    return grp(n, k)

def t_shirt():
    c, rib, dk = "#22a7a0", "#f4f2ea", "#0e4a49"
    body = [oval("torso", [0, .31, 0], .40, .62, .15, c, round=.1), ball("shoulders", [0, .60, 0], [.43, .13, .15], c),
            grp("sl", [sleeve("s", [.15, .58, 0], [.30, .43, 0], .068, c, dk, rib)], mirror="x"),
            oval("hem", [0, .03, 0], .412, .045, .162, rib, round=.3),
            oval("collar", [0, .645, .005], .21, .06, .14, rib, round=.3), oval("neck", [0, .69, .005], .165, .2, .10, dk, mode="sub"),
            oval("waist_hole", [0, 0, 0], .34, .2, .11, dk, mode="sub"),
            fold("f1", [-.09, .17, .08], [.035, .24, .035], c, 25), fold("f2", [.11, .26, .078], [.03, .2, .03], c, -35), fold("f3", [.04, .12, -.08], [.035, .22, .035], c, 15)]
    return thing("t_shirt", ["shirt", "tee", "top"], "Plain teal T-shirt with white collar, cuffs and hem, hollow.", [("Cotton", "cotton", body)], hollow=("Cotton",), setting=("home", "shop"))

def trousers(y_top, y_leg, lx, rtop, rend, c, dk, stitch, cuffs):
    """Waistband top at y_top; legs end at y_leg. Returns cloth shapes."""
    s = [oval("waist", [0, y_top-.05, 0], .37, .10, .19, c, round=.15), oval("hips", [0, y_top-.16, 0], .39, .20, .20, c, round=.3),
         grp("leg", [lathe("l", [lx, (y_leg+y_top-.14)/2, 0], [[rend, -(y_top-.14-y_leg)/2], [rtop, (y_top-.14-y_leg)/2]], c),
                     ring("cuff", y_leg, y_leg+cuffs, rend+.009, rend-.02, stitch, at=[lx, 0, 0]),
                     cyl("bore", [lx, y_leg, 0], rend-.022, .14, dk, mode="sub")], mirror="x"),
         box("gap", [0, y_leg, 0], [.022, 2*(y_top-.30-y_leg), .5], dk, mode="sub", round=.6),
         oval("open", [0, y_top, 0], .31, .14, .13, dk, mode="sub"),
         span("band", -.24, .24, y_top-.065, y_top-.052, -.2, .2, stitch, mode="seam", blend=.006),
         span("fly", -.006, .006, y_top-.24, y_top-.06, .06, .2, stitch, mode="seam", blend=.006),
         cyl("front_pocket", [.19, y_top-.05, .1], .09, .14, stitch, axis="z", mode="seam", blend=.006, mirror="x"),
         grp("back_pocket", [box("p", [.085, y_top-.17, -.098], [.105, .11, .022], c, round=.25), box("lip", [.085, y_top-.125, -.104], [.11, .018, .022], stitch)], mirror="x"),
         fold("f1", [lx+.02, y_leg+.22, rend+.012], [.10, .03, .035], c, 14), fold("f2", [-lx-.01, y_leg+.27, rend+.014], [.10, .03, .035], c, -18)]
    return s

def jeans():
    c, dk, st = "#3567b0", "#14294d", "#e8a13c"
    s = trousers(1.0, 0, .108, .10, .074, c, dk, st, .045)
    br = [cyl("button", [0, .968, .096], .018, .02, "#e0ac40", axis="z", round=.3), ball("rivet", [.11, .93, .08], .022, "#e0ac40", mirror="x")]
    return thing("jeans", ["pants", "trousers", "denim"], "Blue jeans with orange stitching, pockets, brass button and turned-up hems.",
                 [("Cotton", "cotton", s), ("Brass_button", "brass", br)], hollow=("Cotton",), setting=("home", "shop"))

def shorts():
    c, dk, st = "#e5672f", "#6b2a12", "#fbe2b8"
    s = trousers(.44, 0, .108, .10, .098, c, dk, st, .032)[:-2]
    for x in s:
        if x["name"] == "gap": x["size"][1] = .26
    cord = [rod(f"c{i}", [0, .40, .095], [sx*.045, .29, .108], .009, "#fffaf0") for i, sx in enumerate((-1, 1))]+[ball("knot", [0, .40, .096], .03, "#fffaf0"), ball("tip", [.045, .29, .108], .025, "#fffaf0", mirror="x")]
    return thing("shorts", ["short pants", "swim shorts"], "Orange shorts with cream hems, pockets and a white drawstring.", [("Cotton", "cotton", s+cord)], hollow=("Cotton",), setting=("home", "shop"))

def jacket():
    c, dk, trim, steel = "#f0b323", "#5b3d07", "#39424e", "#c8d0d8"
    s = [oval(f"puff{i}", [0, .11+.12*i, 0], .42+.006*i, .14, .23+.002*i, c, round=.8) for i in range(4)]
    s += [ball("shoulders", [0, .52, 0], [.47, .17, .23], c), oval("hem", [0, .035, 0], .41, .07, .215, trim, round=.3),
          grp("sl", [sleeve("s", [.17, .50, 0], [.29, .12, .01], .073, c, dk, trim),
                     *[ring(f"quilt{i}", 0, .012, .09, .068, dk, at=[.17+.12*t, .50-.38*t, .01*t], rotate=[0, 0, 17.5], mode="sub") for i, t in enumerate((.3, .62))]], mirror="x"),
          oval("collar", [0, .575, .005], .23, .085, .17, trim, round=.3), oval("neck", [0, .64, .015], .17, .12, .12, dk, mode="sub"),
          grp("hood", [ball("o", [0, .66, -.075], [.29, .27, .21], c), ball("i", [0, .675, .02], [.20, .19, .18], dk, mode="sub")]),
          oval("waist_hole", [0, 0, 0], .34, .14, .15, dk, mode="sub"),
          box("pocket", [.11, .22, .11], [.014, .11, .06], trim, rotate=[0, 0, 24], mode="seam", blend=.009, mirror="x")]
    z = [span("zip", -.012, .012, .04, .52, .09, .128, steel, round=.3), box("pull", [0, .49, .128], [.028, .055, .016], steel, round=.3)]
    return thing("jacket", ["coat", "puffer jacket", "hoodie"], "Yellow puffer jacket with a hood, quilted rows, grey cuffs and a steel zip.",
                 [("Synthetic", "synthetic", s), ("Steel_zip", "steel", z)], hollow=("Synthetic",), setting=("home", "shop"))

def suit_jacket():
    c, dk, lap = "#35466b", "#0f1526", "#4a5f8f"
    s = []
    s += [oval("skirt", [0, .17, 0], .42, .34, .21, c, round=.08), oval("waist", [0, .38, 0], .39, .16, .20, c, round=.3), oval("chest", [0, .55, 0], .43, .28, .21, c, round=.35),
          ball("shoulders", [0, .66, 0], [.50, .15, .19], c), grp("sl", [sleeve("s", [.20, .64, 0], [.285, .17, .01], .066, c, dk, lap)], mirror="x"),
          oval("neck", [0, .75, 0], .17, .14, .12, dk, mode="sub"), oval("waist_hole", [0, 0, 0], .35, .14, .14, dk, mode="sub"),
          grp("vee", [box("v", [0, .66, .12], [.135, .135, .09], dk, rotate=[0, 0, 45])], mode="sub"),
          box("vee_low", [0, .57, .115], [.07, .11, .07], dk, mode="sub", round=.5),
          box("front", [0, .26, .11], [.014, .52, .05], dk, mode="sub"),
          box("cut_away", [0, .0, .11], [.10, .10, .08], dk, mode="sub", rotate=[0, 0, 45]),
          grp("lapel", [box("low", [.062, .575, .096], [.055, .23, .03], lap, rotate=[0, 0, -28]), box("up", [.108, .70, .075], [.07, .075, .04], lap, rotate=[0, 0, 22])], mirror="x"),
          grp("flap", [box("f", [.12, .24, .098], [.11, .032, .025], lap)], mirror="x"), box("breast", [.115, .52, .10], [.08, .018, .025], lap),
          box("hanky", [.115, .545, .098], [.05, .035, .022], "#f4f2ea"),
          span("back_seam", -.004, .004, 0, .70, -.2, -.05, dk, mode="seam", blend=.006),
          fold("f1", [-.10, .37, .11], [.12, .028, .035], c, 18), fold("f2", [.08, .40, -.11], [.14, .028, .035], c, -15)]
    b = [cyl(f"button{i}", [.028, y, .108], .022, .02, "#d9b36a", axis="z", round=.3) for i, y in enumerate((.42, .31))]
    return thing("suit_jacket", ["suit", "blazer"], "Navy suit jacket with lapels, pocket flaps, a white handkerchief and two buttons, hollow.",
                 [("Wool", "wool", s), ("Plastic_buttons", "plastic", b)], hollow=("Wool",), setting=("home", "shop"))

def dress():
    c, dk, trim = "#d5366f", "#5d0f2e", "#fff3e0"
    s = [lathe("skirt", [0, .34, 0], [[.27, -.34], [.255, -.28], [.17, .0], [.11, .34]], c),
         lathe("bodice", [0, .83, 0], [[.11, -.17], [.135, -.01], [.14, .11], [.09, .17], [.06, .18]], c),
         ring("hem", 0, .045, .278, .2, trim), ring("sash", .645, .70, .126, .06, trim),
         grp("puff", [ball("p", [.15, .91, 0], [.15, .13, .14], c), ring("band", -.075, -.04, .052, .03, trim, at=[.185, .91, 0], rotate=[0, 0, 40]),
                      rod("bore", [.175, .90, 0], [.26, .80, 0], .036, dk, mode="sub")], mirror="x"),
         ring("collar", .985, 1.015, .098, .06, trim), cyl("neck", [0, 1.02, 0], .068, .10, dk, mode="sub"),
         cyl("under", [0, 0, 0], .20, .18, dk, mode="sub"),
         grp("folds", [ball("f", [0, .12, 0], [.055, .72, .055], c, mode="sub", blend=.012)], mode="sub", repeat=rad(9, .255)),
         ball("bow", [.035, .67, .13], [.07, .045, .035], trim, mirror="x"), ball("knot", [0, .67, .135], .035, trim),
         *[ball(f"button{i}", [0, y, z], .028, trim) for i, (y, z) in enumerate(((.91, .137), (.83, .138), (.75, .126)))]]
    return thing("dress", ["frock", "gown"], "Pink A-line dress with puff sleeves, white collar, sash and hem, hollow.", [("Cotton", "cotton", s)], hollow=("Cotton",), setting=("home", "shop"))

def necktie():
    c, st, dk = "#c4252f", "#ffd23f", "#8a1620"
    def blade(n, col, t, y):
        # outline: wide pointed end toward +z, narrow under the knot
        return grp(n, [box("stock", [0, y, .04], [.12, t, .56], col),
                       grp("sides", [box("side", [.10, y, .02], [.10, .1, .8], col, rotate=[0, 3.6, 0])], mirror="x", mode="sub"),
                       box("point", [0, y, .32-.3*2**.5], [.6, .1, .6], col, rotate=[0, 45, 0], mode="intersect")])
    s = [blade("blade", c, .02, .01)]
    s.append(grp("stripes", [grp("bars", [box("bar", [0, .012, 0], [.2, .022, .022], st, rotate=[0, 35, 0])], repeat=lin(1, 1, 5, 0, 0, .09), at=[0, 0, .04]), {**blade("clip", st, .06, .012), "mode": "intersect"}]))
    s += [grp("knot", [box("k", [0, .018, -.255], [.085, .036, .07], dk, round=.3), grp("taper", [box("t", [.075, .018, -.255], [.06, .1, .14], dk, rotate=[0, 14, 0])], mirror="x", mode="sub")]),
          grp("band", [box("b", [.022, .009, -.29], [.032, .018, .055], c, rotate=[0, 34, 0])], mirror="x"),
          box("fold", [0, .022, .10], [.006, .012, .34], dk, mode="seam", blend=.003)]
    return thing("necktie", ["tie", "neck tie"], "Red silk necktie with yellow diagonal stripes, lying flat.", [("Silk", "silk", s)], mount="surface", setting=("home", "shop"))

TYPES = {f.__name__: f for f in (t_shirt, jeans, shorts, jacket, suit_jacket, dress, necktie)}
if __name__ == "__main__": run(TYPES)
