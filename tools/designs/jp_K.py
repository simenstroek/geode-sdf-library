"""Japanese set, batch K (memorial stone, road marker, sacred stump).  python tools/designs/jp_K.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE = "#5b3b28", "#8a6242", "#b58a5c"
ST, ST2, DKST, STL = "#9a9c94", "#7d8079", "#5f635f", "#aaaca2"
TILE, TILE2, STRAW, PAPER, VERM, GOLD, MOSS, EARTH = "#6d7787", "#59626f", "#d9bf7a", "#e6dfcd", "#b8432f", "#c39a3c", "#6f8a45", "#6b5338"
BARK, BARK2, HEART, VOID = "#8a6242", "#5b3b28", "#4a3626", "#241a12"


def waves(n, w, y0, y1, z0, z1, r, rows, c, c2):
    """Seigaiha band facing +z: rows of concentric scales, each lower row covering the one above; relief from z0 to z1."""
    m = int(w/(2*r))+2; step = (y1-y0)/rows
    zc, d = (z0+z1)/2, z1-z0
    kids = []
    for i in range(rows+1):                      # top row first
        y = y1-i*step-r*.4; k = m+(i % 2)
        for j, (q, col, mode, dd) in enumerate([(1, c, "add", d), (.74, c2, "sub", d+.004), (.42, c, "add", d)]):
            kids.append(cyl(f"r{i}_{j}", [0, y, zc], r*q, dd, col, axis="z", mode=mode, repeat=lin(k, 1, 1, 2*r)))
    kids.append(box("band", [0, (y0+y1)/2, zc], [w, y1-y0, d+.02], c, mode="intersect"))
    return grp(n, kids)


def glyph(n, s, i, c, at, rep):
    kids = [[(0, .3, .8, .13), (0, -.02, .13, .9), (-.2, -.25, .4, .13), (.22, -.2, .13, .35)],
            [(-.22, .1, .13, .7), (.1, .32, .5, .13), (.12, .0, .45, .13), (.1, -.3, .7, .13), (.12, -.15, .13, .4)]][i]
    return grp(n, [box(f"s{j}", [x*s, y*s, 0], [w*s, h*s, .045], c) for j, (x, y, w, h) in enumerate(kids)], at=at, mode="sub", repeat=rep)


def stone_monument_sekihi():
    T = .17                                       # slab half depth
    base = [plinth("Base", 1.75, .16, 2.3, DKST, ch=.07),
            box("base_joints", [0, .08, 0], [.585, .3, 2.5], VOID, mode="seam", blend=.018, repeat=lin(2, 1, 1, .59))]
    shell = grp("Shell", [ball("dome", [0, .38, 0], [1.4, .84, 1.68], ST2),
                          box("flat", [0, .0, 0], [3, .72, 3], ST2, mode="sub"),
                          S("polygon", "plates", [0, .65, 0], [.5, 1, .5], DKST, points=6, mode="seam", blend=.03, repeat=lin(3, 1, 4, .46, 0, .46)),
                          ball("rim", [0, .39, 0], [1.54, .17, 1.84], ST)])
    belly = box("belly", [0, .27, 0], [1.05, .24, 1.35], DKST, round=.1)
    foot = lambda nm, z, yaw: grp(nm, [grp("f", [box("paw", [0, 0, 0], [.32, .2, .42], ST, round=.3),
                                                 box("toes", [0, 0, .23], [.035, .3, .16], DKST, mode="sub", repeat=lin(3, 1, 1, .085))], at=[.66, .25, z], rotate=[0, yaw, 0])], mirror="x")
    head = grp("Head", [{"name": "neck", "points": [[0, .4, .66, .2], [0, .52, .9, .165], [0, .68, 1.04, .15]], "curvature": 1, "spline_behavior": "smooth", "color": ST2, "blend": 0},
                        ball("skull", [0, .72, 1.12], [.4, .32, .46], ST, blend=.04),
                        box("jaw_line", [0, .66, 1.32], [.6, .022, .3], VOID, mode="sub"),
                        ball("socket", [.15, .77, 1.24], .11, DKST, mode="sub", mirror="x"),
                        ball("eye", [.135, .768, 1.232], .065, STL, mirror="x"),
                        box("brow", [.14, .83, 1.22], [.13, .04, .14], ST2, rotate=[0, 0, -12], round=.3, mirror="x"),
                        ball("nostril", [.05, .75, 1.345], .035, VOID, mode="sub", mirror="x")])
    tail = {"name": "tail", "points": [[0, .36, -.72, .11], [.04, .29, -.96, .07], [.2, .23, -1.06, .025]], "curvature": 1, "spline_behavior": "smooth", "color": ST2, "blend": 0}
    turtle = [shell, belly, foot("Front_feet", .58, 30), foot("Back_feet", -.58, 140), head, tail]
    socket = [plinth("Socket", 1.26, .2, .6, ST, ch=.06, y=.72),
              box("socket_groove", [0, .82, 0], [1.4, .025, .7], DKST, mode="seam", blend=.016)]

    face = box("face_cut", [0, 1.95, T], [.74, 1.06, .1], STL, mode="sub", mirror="z")
    slab = grp("Slab", [box("body", [0, 1.94, 0], [1.08, 2.14, 2*T], ST, round=.02),
                        cyl("crown", [-.06, 1.55, 0], 1.48, 1, ST, axis="z", mode="intersect"),
                        box("chip_tl", [-.62, 2.86, 0], [.42, .5, 1], ST2, mode="sub", rotate=[0, 0, 33]),
                        box("chip_tr", [.58, 2.72, 0], [.26, .5, 1], ST2, mode="sub", rotate=[0, 0, -24]),
                        box("chip_l", [-.66, 1.72, 0], [.3, .9, 1], ST2, mode="sub", rotate=[0, 0, 7]),
                        box("chip_r", [.67, 2.2, 0], [.3, .8, 1], ST2, mode="sub", rotate=[0, 0, -6]),
                        box("chip_r2", [.62, 1.28, 0], [.2, .34, 1], ST2, mode="sub", rotate=[0, 0, 28]),
                        box("flake_a", [-.5, 2.35, .24], [.34, .5, .2], ST2, mode="sub", rotate=[0, 28, 18]),
                        box("flake_b", [.52, 1.6, -.24], [.34, .5, .2], ST2, mode="sub", rotate=[0, -28, -15]),
                        face,
                        box("band_cut", [0, 1.17, T], [.8, .36, .08], ST2, mode="sub", mirror="z")])
    carving = [grp("Waves", [waves("band", .8, .99, 1.35, T-.045, T-.004, .14, 3, STL, DKST)], mirror="z"),
               box("face_frame_lip", [0, 1.395, T-.01], [.82, .045, .05], STL, mirror="z"),
]
    slab["children"] += [glyph("title", .3, 0, VOID, [0, 1.96, T-.05], lin(1, 3, 1, 0, .34)),
                         glyph("side", .14, 1, VOID, [0, 1.95, T-.05], lin(2, 5, 1, .5, .19))]
    slab["children"] += [box("back_line", [0, 1.95, -T+.04], [.02, .92, .05], DKST, mode="sub", repeat=lin(3, 1, 1, .2))]
    crest = grp("Crest", [ring("halo", -.024, .024, .2, .165, ST2)
                          ], at=[0, 2.69, T], rotate=[90, 0, 0])
    moon = grp("Moon", [cyl("disc", [0, 0, 0], .13, .07, STL, axis="z"), cyl("bite", [0, .065, 0], .115, .2, DKST, axis="z", mode="sub")], at=[0, 2.69, T])
    about = ("Kifu memorial stone. Mass: a stepped plinth, a stone tortoise with a clipped dome shell, a socket block, one tall slab. "
             "Cut: arched and chipped slab outline, sunken dressed face and wave band both sides, inscription glyphs, shell plates and base joints as seams. "
             "Repeats: seigaiha scales per row, hex shell plates, two glyphs in grids. Mirror: feet, eyes. Added: crescent crest in a ring, lip moulding.")
    return about, [L("Stone", base+turtle+socket+[slab]+carving+[crest, moon], .92)]


def stone_waymarker():
    H = .23                                       # half width of the pillar
    ground = [cyl("earth", [0, .025, 0], .66, .05, EARTH, round=.3)]
    cob = lambda nm, s, r, m, col, y, yaw: grp(nm, [grp("c", [box("cobble", [0, 0, 0], s, col, round=.6)], repeat=rad(m, r))], at=[0, y, 0], rotate=[0, yaw, 0])
    cobbles = [cob("Cobbles_in", [.17, .11, .13], .44, 9, ST2, .07, 0), cob("Cobbles_out", [.14, .08, .1], .57, 13, DKST, .06, 9)]
    foot = [grp("Foot", [box("block", [0, .15, 0], [.68, .22, .68], ST2, round=.06, cone=.12),
                         box("bite", [.36, .28, .36], [.16, .16, .16], ST2, mode="sub", rotate=[35, 45, 0]),
                         box("joint", [0, .15, 0], [.016, .3, 1], DKST, mode="seam", blend=.016)]),
            box("seat", [0, .285, 0], [.52, .07, .52], ST, round=.1)]
    panel = lambda nm, **k: box(nm, [0, .76, H], [.34, .8, .08], STL, mode="sub", **k)
    pillar = grp("Pillar", [box("shaft", [0, .78, 0], [2*H, .96, 2*H], ST, round=.03),
                            panel("panel_fb", mirror="z"),
                            grp("sides", [box("panel_lr", [0, .76, H], [.34, .8, .08], STL, mirror="z")], rotate=[0, 90, 0], mode="sub")])
    cap = [box("neck", [0, 1.28, 0], [.4, .05, .4], DKST),
           box("cap", [0, 1.35, 0], [.56, .1, .56], ST, round=.08),
           box("pyramid", [0, 1.52, 0], [.52, .24, .52], STL, cone=.96),
           ball("jewel", [0, 1.655, 0], .09, ST2)]
    z = H-.03                                     # relief sits on the panel floor at H-.04
    HC = "#c4c3b4"
    hand = grp("Hand", [box("cuff", [-.125, 0, 0], [.055, .15, .045], ST2, round=.1),
                        box("palm", [-.045, -.005, 0], [.12, .12, .045], HC, round=.3),
                        box("index", [.065, .033, 0], [.16, .045, .045], HC, round=.7),
                        box("thumb", [-.015, .075, 0], [.1, .036, .04], HC, round=.7, rotate=[0, 0, 18]),
                        box("curled", [.015, -.027, .002], [.075, .029, .045], HC, round=.8, repeat=lin(1, 3, 1, 0, .032))], at=[.005, .99, z])
    pillar["children"] += [glyph("a", .19, 0, VOID, [0, .66, H-.045], lin(1, 1, 1)),
                           grp("back_writing", [glyph("c", .19, 1, VOID, [0, .84, H-.045], lin(1, 2, 1, 0, .28))], rotate=[0, 180, 0], mode="sub")]
    arrow = lambda nm, yaw: grp(nm, [grp("a", [box("shaft", [0, -.02, z], [.048, .3, .045], HC, round=.2),
                                               box("head", [.045, .082, z], [.042, .15, .045], HC, rotate=[0, 0, 45], mirror="x", round=.2)], at=[0, .86, 0])], rotate=[0, yaw, 0])
    band = lambda nm: grp(nm, [waves("band", .34, .36, .48, H-.042, H-.004, .085, 2, HC, DKST)], mirror="z")
    bands = [band("Waves_fb"), grp("Waves_sides", [band("Waves_lr")], rotate=[0, 90, 0])]
    stone = cobbles+foot+[pillar]+cap+[hand, arrow("Arrows", 90), arrow("Arrow_l", -90)]+bands
    about = ("Michishirube. Mass: a square shaft on a foot stone among cobbles, pyramid cap on a neck. Cut: sunken panel on all four faces, glyphs, cap groove and foot joint. "
             "Repeats: cobble rings, seigaiha scales. Added: pointing hand relief in front, arrows on the sides, jewel tip, earth pad.")
    return about, [L("Stone", stone, .92), L("Ground", ground, 1)]


def shrine_tree_stump():
    Y = 3.0
    def root(n, a, reach, r, start=.95):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        p = lambda d, y, rr, off=0: [s*d+c*off, y, c*d-s*off, rr]
        return {"name": n, "points": [p(.62, start, r*1.1), p(1.02, .34, r, .03), p(reach*.82, .12, r*.62, -.08), p(reach, .03, r*.22, .05)],
                "curvature": 1, "spline_behavior": "smooth", "color": BARK, "blend": .09}
    roots = [root("root0", 48, 1.7, .27), root("root1", 98, 1.6, .21, .7), root("root2", 148, 1.8, .29, 1.15),
             root("root3", 208, 1.7, .25, .8), root("root4", 262, 1.75, .28, 1.05), root("root5", 312, 1.6, .25)]
    shard = lambda n, a, y, h, w, t, lean: grp(n, [box("shard", [0, 0, .76], [w, h, t], BARK, cone=.96, rotate=[lean, 0, 0]),
                                                     box("split", [w*.3, h*.08, .7], [w*.55, h*.55, t*.8], PALE, cone=.97, rotate=[lean, 0, 5])], at=[0, y, 0], rotate=[0, a, 0])
    crown = [shard(f"shard{i}", *v) for i, v in enumerate([(178, 2.9, 1.5, .62, .24, -4), (140, 2.78, 1.0, .46, .22, 5), (222, 2.72, .9, .5, .2, 3),
                                                              (264, 2.82, .7, .4, .2, -6), (90, 2.62, .72, .42, .2, 6), (318, 2.66, .55, .5, .2, 3), (35, 2.56, .46, .4, .18, -5)])]
    trunk = grp("Trunk", [lathe("bole", [0, Y/2, 0], [[1.2, -1.5], [.99, -1.1], [.9, -.5], [.87, .3], [.91, 1.1], [.9, 1.5]], BARK),
                          *roots, *crown,
                          ball("moss_a", [-1.1, .35, .3], [.8, .6, .7], MOSS, mode="paint"), ball("moss_b", [.6, .3, -1.1], [.7, .5, .8], MOSS, mode="paint"),
                          box("break_a", [.35, 3.45, .7], [2.8, 1.2, 2.4], HEART, mode="sub", rotate=[20, 0, -14]),
                          box("break_b", [-.95, 3.25, .5], [1.2, .9, 1.6], HEART, mode="sub", rotate=[0, -20, 34]),
                          lathe("hollow", [0, 2.6, 0], [[0, -1.3], [.45, -1.0], [.62, -.2], [.66, .9], [.7, 1.6]], HEART, mode="sub"),
                          box("bark_lines", [0, 1.7, 0], [.085, 3.8, 4.4], BARK2, mode="seam", blend=.075, repeat=rad(9, .001)),
                          box("bark_fine", [0, 1.4, 0], [.02, 1.7, 4.4], BARK2, mode="seam", blend=.035, rotate=[0, 11, 0]),
                          box("bark_fine2", [0, 2.1, 0], [.02, 1.4, 4.4], BARK2, mode="seam", blend=.035, rotate=[0, 72, 0]),
                          ball("knot_hole", [-.82, 1.45, .42], [.24, .34, .24], VOID, mode="sub"),
                          box("door_niche", [0, 1.14, .95], [.78, 1.1, .6], VOID, mode="sub"),
                          box("floor", [0, -1, 0], [8, 2, 8], BARK, mode="sub")])
    # shrine doorway, z of its face about .92
    door = [box("sill", [0, .57, .9], [.98, .1, .34], AGW, round=.06),
            box("jamb", [.41, 1.14, .92], [.11, 1.08, .16], VERM, mirror="x", round=.06),
            box("lintel", [0, 1.68, .93], [1.06, .11, .18], VERM, round=.06),
            box("tie", [0, 1.53, .9], [.82, .07, .1], DKW),
            box("leaf", [.18, 1.06, .78], [.33, .9, .06], PALE, mirror="x"),
            box("leaf_boards", [0, 1.06, .81], [.11, .86, .05], DKW, mode="seam", blend=.016, repeat=lin(5, 1, 1, .115)),
            box("band", [.18, 1.06, .815], [.33, .055, .03], DKW, repeat=lin(1, 3, 1, 0, .34)),
            box("stud", [.05, 1.06, .835], [.04, .04, .03], GOLD, round=.5, mirror="x"),
            box("hood_bracket", [.46, 1.72, 1.02], [.09, .09, .5], AGW, mirror="x"),
            box("hood_plate", [.46, 1.79, 1.06], [.09, .07, .66], DKW, mirror="x"),
            grp("Gable_board", [box("tri", [0, 1.95, 1.22], [1.0, .5, .05], PALE),
                                box("cut", [.45, 2.2, 1.22], [1.2, .4, .2], PALE, mode="sub", rotate=[0, 0, -30], mirror="x")]),
            box("barge", [.28, 2.05, 1.41], [.68, .08, .06], DKW, rotate=[0, 0, -30], mirror="x"),
            box("king", [0, 1.95, 1.255], [.07, .34, .04], VERM)]
    hood = grp("Hood", [gable_roof("Roof", .66, .66, .38, TILE, TILE2, ridge=.085, pitch=.15, roll=.022, course=.17, t=.05)], at=[0, 1.8, 1.08], rotate=[0, 90, 0])
    steps = [box("step_top", [0, .25, 1.07], [1.14, .5, .32], ST, round=.04),
             box("step_mid", [0, .17, 1.33], [1.22, .34, .24], ST2, round=.04),
             box("step_low", [0, .09, 1.55], [1.3, .18, .24], ST, round=.04),
             box("step_joint", [.17, .3, 1.35], [.016, .8, 1.0], DKST, mode="seam", blend=.016),
             box("cheek", [.68, .2, 1.3], [.18, .4, .68], DKST, round=.1, mirror="x"),
             box("cheek_cap", [.68, .43, 1.08], [.24, .1, .3], ST, round=.2, mirror="x")]
    rocks = [grp(f"rock{i}", [box("b", [0, 0, 0], s, c, round=.18), box("cut", [s[0]*.45, s[1]*.55, 0], [s[0]*.6, s[1]*.6, 2], c, mode="sub", rotate=[0, 0, 35])], at=a, rotate=[0, r, 0])
             for i, (a, s, c, r) in enumerate([([-1.25, .13, 1.0], [.55, .34, .42], ST2, 30), ([1.2, .09, .6], [.4, .24, .34], DKST, -25), ([-1.75, .07, -.1], [.34, .18, .3], ST, 70), ([1.2, .11, -1.25], [.46, .28, .36], ST, 10)])]
    RY, R = 2.4, .93
    rope_ = grp("Shimenawa", [grp("strand", [ball("lobe", [0, 0, 0], [.11, .19, .15], STRAW, rotate=[0, 0, 42])], repeat=rad(62, R))], at=[0, RY, 0])
    shide = lambda n, a: grp(n, [grp("s", [box("p02", [0, -.25, 0], [.11, .13, .025], PAPER, repeat=lin(1, 2, 1, 0, .22)), box("p1", [.06, -.25, 0], [.11, .13, .025], PAPER)], at=[0, RY, R+.085])], rotate=[0, a, 0])
    tassel = lambda n, a: grp(n, [lathe("straw", [0, -.24, R+.06], [[.085, -.17], [.07, 0], [.03, .12], [.035, .18]], STRAW),
                                  box("tie", [0, -.14, R+.06], [.1, .03, .1], PALE)], at=[0, RY, 0], rotate=[0, a, 0])
    straw = [rope_, tassel("tassel_l", -34), tassel("tassel_r", 34)]
    paper = [shide("shide0", -17), shide("shide1", 17), shide("shide2", 75), shide("shide3", -75), shide("shide4", 180),
             ]
    about = ("Sacred stump. Mass: one flared lathe bole with six spline roots. Cut: hollow heart, two break planes leaving shards, bark fissures as seams, a knot hole, a door niche. "
             "Repeats: rope lobes round the trunk, bark fissures, door boards. Mirror: jambs, leaves, gable, steps' cheeks. Added: gabled tiled hood, stone steps, straw tassels, paper shide, rocks.")
    return about, [L("Wood", [trunk, *door], .85), L("Tile", [hood], .8), L("Stone", steps+rocks, .92), L("Straw", straw, .9), L("Accent", paper, .8)]


DIRS = {"stone_monument_sekihi": "japanese/props/statues/stone_monument_sekihi", "stone_waymarker": "japanese/props/statues/stone_waymarker",
        "shrine_tree_stump": "japanese/architecture/shrine/shrine_tree_stump"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
