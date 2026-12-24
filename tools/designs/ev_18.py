"""Scarecrow and hot air balloon. python tools/designs/ev_18.py [id ...] [cNN]."""
from ev_11 import *

def tuft(n, at, d, c, k=7, l=.17, r=.022):
    """A bunch of straw from `at` along direction d."""
    d = [x/math.hypot(*d) for x in d]; out = [ball("knot", at, r*3.4, c)]
    for i in range(k):
        a = 2*math.pi*i/k; o = [math.cos(a)*.42, 0, math.sin(a)*.42] if abs(d[1]) > .7 else [0, math.cos(a)*.42, math.sin(a)*.42]
        ll = l*(1.15 if i % 2 else .85)
        out.append(rod(f"s{i}", at, [p+(u+v)*ll for p, u, v in zip(at, d, o)], r, "#f4cf4a" if i % 2 else c))
    return grp(n, out)

def scarecrow():
    wood, shirt, jeans, sack, straw, ink = "#8a5a30", "#d8453a", "#3f67a8", "#e2c08a", "#e6b52f", "#2b1d16"
    w = [rod("post", [0, 0, -.04], [0, 1.45, -.04], .055, wood), rod("bar", [-.66, 1.25, -.04], [.66, 1.25, -.04], .045, wood)]
    cl = [S("cylinder", "torso", [0, 1.07, 0], [.42, .50, .25], shirt, round=.3), ball("shoulders", [0, 1.28, 0], [.52, .17, .23], shirt),
          grp("sleeve", [rod("s", [.18, 1.27, -.02], [.55, 1.245, -.03], .085, shirt, round=.4)], mirror="x"),
          grp("leg", [rod("l", [.09, .86, 0], [.14, .34, .02], .085, jeans, round=.3)], mirror="x"),
          S("cylinder", "hips", [0, .84, 0], [.40, .14, .25], jeans, round=.3), S("cylinder", "belt", [0, .90, 0], [.44, .055, .27], "#7a5a2a", round=.3),
          box("patch1", [.09, 1.05, .12], [.11, .11, .03], "#f2b824", rotate=[0, 0, 12]), box("patch2", [-.1, 1.19, .115], [.09, .09, .03], "#3f9a5a", rotate=[0, 0, -15]),
          box("patch3", [.125, .55, .095], [.09, .1, .03], "#d8453a", rotate=[0, 0, -8]), box("patch4", [-.4, 1.25, .06], [.1, .1, .03], "#f2b824"),
          *[ball(f"button{i}", [0, y, .128], .038, "#fff3d8") for i, y in enumerate((1.22, 1.11, 1.0))],
          ball("head", [0, 1.55, 0], [.34, .36, .31], sack), ball("tie", [0, 1.385, 0], [.2, .06, .2], "#8a5a30"),
          ball("eye", [.065, 1.57, .148], [.052, .062, .03], ink, mirror="x"), box("nose", [0, 1.52, .158], [.05, .05, .04], "#e0702a", rotate=[0, 0, 45]),
          ball("cheek", [.108, 1.50, .128], [.05, .035, .03], "#e8806a", mirror="x")]
    pts = [(-.08, 1.49, .14), (-.04, 1.46, .152), (0, 1.45, .155), (.04, 1.46, .152), (.08, 1.49, .14)]
    cl += [rod(f"smile{i}", a, b, .01, ink) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    st = [tuft("hand_r", [.56, 1.245, -.03], (1, -.15, 0), straw), tuft("hand_l", [-.56, 1.245, -.03], (-1, -.15, 0), straw),
          tuft("foot_r", [.14, .34, .02], (.1, -1, 0), straw), tuft("foot_l", [-.14, .34, .02], (-.1, -1, 0), straw),
          tuft("neck_f", [0, 1.37, .07], (0, -.8, .5), straw, 6, .11, .018),
          grp("hair", [rod("h", [.14, 1.62, 0], [.23, 1.50, .02], .022, straw), rod("h2", [.14, 1.63, .05], [.24, 1.55, .09], .022, straw), rod("h3", [.13, 1.62, -.07], [.2, 1.50, -.1], .022, straw)], mirror="x"),
          grp("hat", [cyl("brim", [0, 0, 0], .28, .04, straw, round=.4), lathe("crown", [0, .1, 0], [[.17, -.1], [.15, .04], [.11, .1], [0, .12]], straw),
                      ring("band", .02, .075, .178, .12, "#8a3a8a")], at=[0, 1.70, 0], rotate=[0, 0, -9])]
    return thing("scarecrow", ["straw man"], "Friendly scarecrow on a wooden cross: straw hat, sack head, patched red shirt, straw hands and feet.",
                 [("Wood", "lumber", w), ("Cloth", "cloth", cl), ("Straw", "straw", st)], setting=("farm", "garden"))

def hot_air_balloon():
    red, yel, wick, dk, rope, steel = "#e8423a", "#ffd23f", "#b9813f", "#7d5326", "#e8d9b0", "#aab4bd"
    prof = [[.75, -3.3], [1.5, -2.45], [2.8, -.8], [3.3, .8], [3.05, 2.0], [2.1, 2.95], [1.0, 3.35], [0, 3.45]]
    y = 6.9
    gores = lambda n, c, turn: grp(n, [lathe("skin", [0, y, 0], [[r+.04 if r else 0, h] for r, h in prof], c),
                                       grp("wedges", [grp("w", [box("b", [0, y, 0], [.95, 8, 4.4], c)], repeat=rad(6, 2.2))], mode="intersect", rotate=[0, turn, 0])])
    env = [lathe("envelope", [0, y, 0], prof, yel), gores("red", red, 0),
           ring("skirt", 3.4, 3.85, .86, .66, "#2f7fd0"), ring("belt", 7.55, 7.9, 3.38, 2.6, "#2f7fd0"), ball("cap", [0, 10.3, 0], [1.3, .4, 1.3], "#2f7fd0"),
           cyl("mouth", [0, 3.7, 0], .62, 1.2, "#5a1f1a", mode="sub")]
    basket = [box("tub", [0, .6, 0], [1.6, 1.2, 1.6], wick, round=.12), box("inside", [0, .9, 0], [1.3, 1.3, 1.3], dk, mode="sub"),
              box("weave", [0, .6, 0], [2, .06, 2], dk, mode="seam", blend=.05, repeat=lin(1, 4, 1, 0, .22, 0)),
              grp("rim", [box("o", [0, 1.18, 0], [1.76, .22, 1.76], dk, round=.3), box("i", [0, 1.18, 0], [1.3, 1, 1.3], dk, mode="sub")]),
              grp("posts", [box("p", [.77, .6, .77], [.2, 1.2, .2], dk, round=.3)], mirror="xz")]
    rp = [grp("ropes", [rod("r", [.74, 1.2, .74], [.55, 3.6, .55], .1, rope)], mirror="xz")]
    bn = [grp("bars", [rod("b", [.64, 2.45, .64], [0, 2.45, 0], .1, steel)], mirror="xz"), cyl("burner", [0, 2.62, 0], .3, .45, steel, round=.2),
          ring("nozzle", 2.8, 3.02, .24, .14, "#4a525a"), grp("tank", [cyl("t", [.45, .72, .45], .2, .9, "#d8dde2", round=.6)], mirror="xz")]
    return thing("hot_air_balloon", ["balloon", "air balloon"], "Red and yellow striped hot air balloon with ropes, burner and wicker basket.",
                 [("Synthetic", "synthetic", env), ("Wicker", "wicker", basket), ("Rope", "rope", rp), ("Steel", "steel", bn)], hollow=("Synthetic",),
                 sockets={"flame": {"for": "fire", "at": [0, 3.02, 0], "size": .4}}, setting=("town",))

if __name__ == "__main__":
    a = sys.argv[1:]
    for f, pack in ((scarecrow, "everyday/props/garden"), (hot_air_balloon, "vehicles/props/vehicles")):
        if f.__name__ in a or not [n for n in a if not n[1:].isdigit()]: write({f.__name__: f}, [f.__name__], pack=pack)
