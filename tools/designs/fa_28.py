"""Fantasy batch FA28: lion and gargoyle fountains, broken column, broken balustrade, ruined arch.  python tools/designs/fa_28.py [id ...]"""
import copy, json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/"tools"), str(ROOT/"tools/designs")]
from fantasy_kit import *
from fa_06 import sp, statue_gargoyle
from fa_09 import block_arch

C, CD, DARK, FRESH = STONE_L, STONE, "#6d6857", "#c4bea8"
WATER, FOAM = "#4f7f8c", "#8db4bc"


def scale(k, s):
    """A shape (and its children) scaled about its parent's origin."""
    k = copy.deepcopy(k)
    for f in ("at", "size"):
        if f in k: k[f] = [v*s for v in k[f]]
    for f in ("points", "profile"):
        if isinstance(k.get(f), list): k[f] = [[v*s for v in p] for p in k[f]]
    if "blend" in k: k["blend"] *= s
    if "repeat" in k:
        r = k["repeat"]
        if "steps" in r: r["steps"] = [v*s for v in r["steps"]]
        if "radius" in r: r["radius"] *= s
    if "children" in k: k["children"] = [scale(c, s) for c in k["children"]]
    return k


def chip(n, at, s, rot, c=FRESH):
    """One faceted bite: a turned cube (use inside a sub group)."""
    return box(n, at, [s, s, s] if not isinstance(s, (list, tuple)) else s, c, rotate=list(rot))


def ripples(at, r0, r1):
    x, y, z = at
    return [grp(f"ripple{i}", [cyl("o", [0, 0, 0], r, .02, FOAM, round=.3), cyl("i", [0, 0, 0], r-.025, .1, FOAM, mode="sub")], at=[x, y, z]) for i, r in enumerate((r0, r1))]


# ---------------------------------------------------------------- fountains
def lion_head():
    """Facing +z, origin mid skull: fifteen long S locks swept back and down the neck into one mane, a broad face in front."""
    def lock(n, pts, c=C, **k):
        return sp(n, [[x, y, z, r] for (x, y, z), r in zip(pts, (.036, .058, .056, .042, .014))], c, .03, **k)
    paths = [[(.035, .14, .09), (.062, .235, -.01), (.085, .17, -.16), (.045, .02, -.225), (.07, -.15, -.19)],
             [(.095, .12, .085), (.19, .185, -.01), (.175, .08, -.14), (.115, -.07, -.2), (.13, -.24, -.16)],
             [(.14, .065, .08), (.255, .075, -.01), (.215, -.04, -.12), (.15, -.18, -.165), (.16, -.33, -.11)],
             [(.15, -.01, .075), (.265, -.055, .0), (.215, -.15, -.085), (.145, -.27, -.11), (.165, -.41, -.07)],
             [(.14, -.085, .075), (.225, -.16, .03), (.175, -.25, -.025), (.115, -.35, -.02), (.14, -.46, .0)],
             [(.11, -.14, .07), (.14, -.235, .06), (.095, -.31, .025), (.06, -.39, .045), (.095, -.475, .055)],
             [(.035, -.21, .07), (.055, -.28, .065), (.02, -.34, .045), (.03, -.41, .05), (.02, -.49, .08)]]
    mane = [lathe("neck", [0, -.37, -.06], [[.25, -.21], [.19, -.16], [.125, -.05], [.12, .08], [.15, .2]], CD),
            ball("core", [0, -.02, -.07], [.37, .39, .28], CD, blend=.05)]
    mane += [lock(f"lock{i}", pts, C, mirror="x") for i, pts in enumerate(paths)]
    mane.append(lock("lock_back", [(0, .19, -.02), (.02, .17, -.18), (-.015, .01, -.235), (.015, -.17, -.21), (0, -.36, -.16)]))
    def strand(n, pts, **k):                 # a parting sunk along the outer side of a lock
        out = []
        for (x, y, z), r in list(zip(pts, (.036, .058, .056, .042, .014)))[1:]:
            d = (x, y+.02, z+.06); q = math.hypot(*d)
            out.append([x+d[0]/q*r, y+d[1]/q*r, z+d[2]/q*r, .012])
        return sp(n, out, "#7a7563", .01, mode="sub", **k)
    mane += [strand(f"strand{i}", pts, mirror="x") for i, pts in enumerate(paths)]
    face = [ball("skull", [0, .012, .035], [.26, .26, .22], C),
            ball("cheek", [.085, -.045, .085], [.11, .12, .12], C, blend=.03, mirror="x"),
            box("bridge", [0, .012, .175], [.068, .11, .07], C, round=.6, blend=.022),
            sp("brow", [[0, .05, .155, .028], [.055, .078, .158, .036], [.115, .052, .11, .022]], C, .018, mirror="x"),
            box("nose", [0, -.035, .218], [.108, .052, .055], C, round=.85, blend=.018),
            ball("pad", [.052, -.088, .18], [.122, .1, .112], C, blend=.008, mirror="x"),
            ball("socket", [.057, .022, .158], [.064, .036, .07], DARK, mode="sub", blend=.008, mirror="x"),
            ball("eye", [.056, .02, .13], [.04, .032, .032], C, mirror="x"),
            ball("pupil", [.056, .02, .147], [.014, .018, .012], DARK, mode="sub", mirror="x"),
            ball("nostril", [.032, -.04, .247], [.028, .018, .03], DARK, mode="sub", mirror="x"),
            box("philtrum", [0, -.09, .235], [.008, .075, .05], DARK, mode="sub"),
            ball("mouth", [0, -.152, .17], [.115, .075, .17], DARK, mode="sub", blend=.006),
            sp("jaw", [[.078, -.1, .06, .035], [.055, -.185, .13, .027], [0, -.195, .162, .033]], C, .015, mirror="x"),
            ball("throat", [0, -.15, .07], [.11, .09, .09], DARK),
            sp("tongue", [[0, -.17, .09, .03], [0, -.168, .165, .022]], CD, .008),
            sp("fang_up", [[.042, -.11, .2, .015], [.044, -.148, .2, .003]], FRESH, mirror="x"),
            grp("Ears", [ball("ear", [.162, .122, .082], [.094, .11, .055], C, blend=.035), ball("hollow", [.153, .11, .116], [.064, .08, .046], CD, mode="sub", blend=.02)], mirror="x")]
    return grp("Lion", [grp("Mane", mane), grp("Face", [scale(x, 1.12) for x in face], at=[0, .0, .01])])


def fountain_lion():
    def band(n, y0, y1, ro, ri, c, m, turn):
        kids = [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=.06), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.2, c, mode="sub")]
        return [grp(n, kids), grp(n+"_joints", [box("j", [0, (y0+y1)/2, 0], [.022, y1-y0+.04, ro-ri+.14], JOINT, repeat=rad(m, (ro+ri)/2))], rotate=[0, turn, 0], mode="seam", blend=.018)]
    basin = [cyl("floor", [0, .13, 0], 1.08, .2, STONE_D)] + band("Foot", 0, .17, 1.3, .98, STONE_D, 16, 0) + band("Wall", .16, .48, 1.2, 1.0, STONE, 16, 11) + band("Coping", .47, .61, 1.27, .95, C, 14, 4)
    basin.append(grp("chips", [chip("a", [1.27*math.sin(.6), .62, 1.27*math.cos(.6)], .09, (30, 45, 20)), chip("b", [-1.28, .6, .2], .08, (40, 20, 45)), chip("c", [-1.3*math.sin(.9), .17, 1.3*math.cos(.9)], .09, (20, 50, 40))], mode="sub"))
    ped = grp("Pedestal", [lathe("shaft", [0, .7, 0], [[.33, -.47], [.34, -.4], [.23, -.31], [.18, -.12], [.155, .12], [.175, .27], [.26, .37], [.27, .42]], C),
                           cyl("flute", [0, .68, 0], .028, .5, CD, mode="sub", repeat=rad(14, .185), blend=.008),
                           lathe("foot_torus", [0, .34, 0], [[.3, -.055], [.355, -.02], [.355, .02], [.28, .055]], C),
                           lathe("neck_ring", [0, 1.0, 0], [[.19, -.03], [.235, 0], [.2, .03]], C)])
    bowl = grp("Bowl", [lathe("bowl", [0, 1.22, 0], [[.24, -.14], [.4, -.09], [.54, -.01], [.62, .09], [.63, .12]], C),
                        grp("gadroons", [box("g", [0, 1.19, 0], [.018, .24, .26], JOINT, repeat=rad(20, .55))], mode="seam", blend=.022),
                        cyl("rim", [0, 1.375, 0], .68, .075, C, round=.3),
                        lathe("hollow", [0, 1.41, 0], [[0, -.18], [.35, -.15], [.52, -.06], [.57, .06]], CD, mode="sub"),
                        grp("rim_joints", [box("j", [0, 1.375, 0], [.016, .1, .16], JOINT, repeat=rad(10, .62))], mode="seam", blend=.012)])
    hy, hz = 1.87, 0
    lion = scale(lion_head(), 1.1); lion["at"] = [0, hy, hz]
    water = [cyl("pool", [0, .36, 0], 1.02, .24, WATER),           # top at .48
             cyl("upper", [0, 1.325, 0], .545, .09, WATER),        # top at 1.37
             sp("spout", [[0, hy-.18, .2, .028], [0, hy-.21, .31, .025], [0, hy-.32, .39, .023], [0, 1.36, .43, .026]], FOAM)]
    water += ripples((0, 1.372, .43), .06, .11)
    for side, nm in ((1, "r"), (-1, "l")):
        water += [sp(f"fall_{nm}", [[side*.55, 1.385, 0, .024], [side*.67, 1.41, 0, .025], [side*.715, 1.32, 0, .025], [side*.745, 1.0, 0, .025], [side*.76, .47, 0, .028]], FOAM)]
        water += [grp(f"rip_{nm}", ripples((side*.76, .482, 0), .08, .155))]
    return "Lion fountain, round plan. Mass: ringed basin of coping blocks, fluted baluster, bowl, one lion mask with pointed mane locks. Repeats: joints and flutes round y. Water: spout from the mouth, two falls, ripples.", \
        [L("Stone", basin + [ped, bowl, lion], .85), L("Water", water, .08)]


def fountain_gargoyle():
    top = .82; e = .58                                        # ledge top, ledge front
    ped = grp("Pedestal", [box("plinth", [0, .09, .25], [1.3, .18, .5], STONE_D, round=.05),
                           box("body", [0, .45, .23], [1.18, .58, .44], STONE),
                           grp("panels", [box("front", [.44, .45, .46], [.18, .36, .06], CD), box("side", [.6, .45, .23], [.05, .36, .26], CD)], mirror="x", mode="sub"),
                           box("joint", [0, .45, .25], [1.4, .016, .6], JOINT, mode="seam", blend=.012),
                           box("neck", [0, .715, .25], [1.22, .05, .48], C, round=.2),
                           box("cap", [0, .775, e/2], [1.32, .09, e], C, round=.08),
                           box("cap_joint", [.34, .775, e/2], [.018, .2, .8], JOINT, mode="seam", blend=.014, mirror="x"),
                           grp("chips", [chip("a", [.66, .82, e], .1, (30, 45, 20)), chip("b", [-.66, .18, .5], .11, (45, 20, 40))], mode="sub")])
    cz = .5
    basin = grp("Basin", [lathe("bowl", [0, .38, cz], [[.4, -.38], [.42, -.31], [.3, -.25], [.32, -.18], [.53, -.04], [.64, .14], [.66, .32]], C),
                          grp("gadroons", [box("g", [0, .43, cz], [.018, .34, .28], JOINT, repeat=rad(14, .6))], mode="seam", blend=.022),
                          cyl("rim", [0, .715, cz], .71, .09, C, round=.25),
                          grp("rim_joints", [box("j", [0, .715, cz], [.018, .12, .2], JOINT, repeat=rad(10, .65))], mode="seam", blend=.014),
                          box("back_off", [0, .5, .42+1], [2, 2, 2], CD, mode="intersect"),
                          lathe("hollow", [0, .68, cz], [[0, -.26], [.36, -.23], [.54, -.1], [.6, .14]], CD, mode="sub"),
                          chip("nick", [.71*math.sin(.75), .76, cz+.71*math.cos(.75)], .08, (30, 40, 30), CD) | {"mode": "sub"}])
    wy = .66
    water = [grp("pool", [cyl("disc", [0, wy-.08, cz], .575, .16, WATER), box("clip", [0, wy, e+.6], [1.4, .8, 1.3], WATER, mode="intersect")])]
    g = {x["name"]: x for x in statue_gargoyle()[1][0]["shapes"] if x.get("name") in ("Beast", "Wings")}
    s, gz = .76, .34
    parts = []
    for n in ("Beast", "Wings"):
        k = copy.deepcopy(g[n]); k["at"] = [0, 0, 0]; k = scale(k, s); k["at"] = [0, 0, 0]
        parts.append(grp(n+"_on_ledge", [k], at=[0, top-.012, gz]))
    my, mz = top+.62, gz+.34
    water += [sp("spout", [[0, my, mz-.05, .02], [0, my-.02, mz+.09, .024], [0, my-.16, mz+.18, .023], [0, wy-.01, mz+.24, .028]], FOAM)]
    water += ripples((0, wy+.002, mz+.24), .075, .14)
    return "Gargoyle fountain, half-round on a wall block (back on z = 0). Mass: panelled pedestal with ledge, half bowl on a turned foot, crouching winged beast gripping the ledge. Water: spout from its mouth, two ripples.", \
        [L("Stone", [ped, basin] + parts, .88), L("Water", water, .08)]


# ---------------------------------------------------------------- ruins
def fluted(n, r, h, c, m=20, axis="y"):
    fc = r*.135
    k = [cyl("shaft", [0, 0, 0], r, h, c, axis=axis),
         cyl("flute", [0, 0, 0], fc, h+.3, CD, axis=axis, mode="sub", repeat=rad(m, r+fc*.35, axis))]
    return grp(n, k)


def column_broken():
    R = .3
    base = [box("plinth", [0, .11, 0], [.92, .22, .92], STONE, round=.05),
            lathe("torus", [0, .29, 0], [[.36, -.075], [.42, -.04], [.435, 0], [.42, .04], [.37, .075]], C),
            lathe("hollow", [0, .39, 0], [[.37, -.035], [.335, 0], [.345, .035]], STONE),
            lathe("torus2", [0, .455, 0], [[.34, -.038], [.375, -.01], [.37, .015], [.32, .038]], C),
            box("crack", [.2, .11, .46], [.014, .34, .14], JOINT, rotate=[0, 0, 24], mode="sub"),
            chip("pc1", [.46, .22, .46], .12, (30, 45, 20), STONE_D) | {"mode": "sub"},
            chip("pc2", [-.47, .2, .3], .09, (20, 30, 45), STONE_D) | {"mode": "sub"}]
    shaft = fluted("Shaft", R, 1.34, C); shaft["at"] = [0, 1.14, 0]                 # .47 .. 1.81
    breaks = grp("Break", [box("slant", [0, 2.11, 0], [1.4, .9, 1.4], FRESH, rotate=[8, 0, -17]),
                           chip("step", [-.27, 1.66, .2], [.36, .32, .4], (14, 28, -9)),
                           chip("b1", [.29, 1.55, .12], [.18, .2, .2], (35, 20, 40)),
                           chip("b2", [.02, 1.64, .31], [.14, .17, .15], (20, 45, 30)),
                           chip("b3", [.12, 1.66, -.29], .22, (40, 10, 35)),
                           chip("b4", [-.12, 1.82, -.06], .2, (45, 35, 15)),
                           chip("b5", [.1, 1.73, .04], .14, (15, 45, 45)),
                           chip("b6", [-.3, 1.58, -.08], .14, (30, 30, 40))], mode="sub")
    drum = grp("Fallen_drum", [grp("laid", [fluted("d", .24, .4, C, 18)], rotate=[0, 0, 90]),
                               grp("ends", [chip("e1", [.34, .06, 0], [.34, .7, .7], (12, 24, 18)), chip("e2", [.24, .2, .14], .2, (35, 45, 20)), chip("e3", [.22, -.1, -.22], .18, (20, 30, 45)),
                                            chip("e4", [-.24, .2, -.1], .16, (30, 30, 30))], mode="sub")], at=[.45, .218, .6], rotate=[0, 17, 0])
    def rock(n, at, s, rot):
        return grp(n, [box("core", [0, 0, 0], s, C), chip("f1", [s[0]*.55, s[1]*.5, s[2]*.2], s[0]*.6, (30, 45, 20)) | {"mode": "sub"},
                       chip("f2", [-s[0]*.5, s[1]*.55, -s[2]*.4], s[0]*.7, (45, 15, 35)) | {"mode": "sub"}, chip("f3", [-s[0]*.45, s[1]*.2, s[2]*.55], s[0]*.5, (15, 40, 45)) | {"mode": "sub"}], at=at, rotate=list(rot))
    frags = [rock("frag_a", [.0, .075, .54], [.22, .16, .17], (6, 30, -5)), rock("frag_b", [-.52, .06, .26], [.17, .13, .2], (0, -24, 8)),
             rock("frag_c", [-.55, .037, .4], [.1, .08, .11], (10, 50, 0))]
    return "Broken column. Mass: square plinth, mouldings, fluted shaft. Repeats: flutes. Cut: slanted ragged break in fresh stone. Added: a fallen fluted drum and three chunks.", \
        [L("Stone", base + [grp("Stump", [shaft, breaks]), drum] + frags, .82)]


def balustrade_broken():
    pitch = .3; xs_end = 1.08
    def baluster(n):
        return grp(n, [box("foot", [0, .19, 0], [.17, .07, .17], C, round=.08),
                       lathe("vase", [0, .47, 0], [[.05, -.25], [.078, -.22], [.05, -.18], [.094, -.09], [.082, .0], [.043, .12], [.046, .17], [.072, .2], [.05, .25]], C),
                       box("head", [0, .745, 0], [.155, .07, .155], C, round=.08)])
    bal = baluster("Balusters"); bal["at"] = [.9-2.5*pitch, 0, 0]; bal["repeat"] = lin(nx=6, sx=pitch)
    lone = grp("Lone", [baluster("b"), chip("nick", [.07, .8, .07], .08, (30, 45, 30), FRESH) | {"mode": "sub"}], at=[-1.04, 0, 0])
    plinth = grp("Plinth_rail", [box("base", [(-1.22+1.1)/2, .06, 0], [2.32, .12, .3], STONE, round=.06), box("step", [(-1.2+1.1)/2, .14, 0], [2.3, .05, .24], C, round=.15),
                                 box("j1", [.45, .08, 0], [.018, .3, .5], JOINT, mode="seam", blend=.014), box("j2", [-.45, .08, 0], [.018, .3, .5], JOINT, mode="seam", blend=.014),
                                 grp("break", [chip("c1", [-1.18, .15, .1], .12, (20, 40, 35)), chip("c2", [-1.19, .03, -.14], .1, (45, 25, 15)), chip("c3", [-1.19, .1, -.03], .08, (30, 45, 45))], mode="sub")])
    x0 = -.84
    rail = grp("Rail", [box("under", [(x0+1.1)/2, .805, 0], [1.1-x0, .06, .2], C, round=.1), box("coping", [(x0-.02+1.1)/2, .885, 0], [1.12-x0, .11, .29], C, round=.2),
                        box("j", [.27, .87, 0], [.016, .3, .5], JOINT, mode="seam", blend=.014),
                        grp("break", [chip("c0", [x0-.15, .87, 0], [.3, .34, .5], (0, 0, -34)), chip("c1", [x0+.04, .94, .13], .19, (30, 40, 25)), chip("c2", [x0+.03, .92, -.12], .18, (20, 30, 45)),
                                      chip("c3", [x0+.05, .79, .12], .08, (45, 20, 30)), chip("c4", [x0, .84, .03], .08, (35, 45, 15)), chip("c5", [x0+.13, .96, -.02], .14, (20, 50, 40)),
                                      chip("c6", [x0+.2, .95, .15], .09, (45, 40, 20))], mode="sub")])
    px = 1.28
    post = grp("Post", [box("plinth", [px, .09, 0], [.44, .18, .44], STONE, round=.05), box("shaft", [px, .59, 0], [.36, .84, .36], C),
                        grp("panels", [box("front", [px, .59, .18], [.22, .6, .05], CD, mirror="z"), box("side", [px+.18, .59, 0], [.05, .6, .22], CD)], mode="sub"),
                        box("neck", [px, 1.015, 0], [.39, .05, .39], C, round=.2), box("cap", [px, 1.085, 0], [.44, .1, .44], C, round=.08),
                        box("crown", [px, 1.15, 0], [.34, .05, .34], C, round=.3), chip("nick", [px-.22, 1.13, .22], .09, (30, 45, 20)) | {"mode": "sub"}])
    piece = grp("Fallen_baluster", [lathe("vase", [0, 0, 0], [[.05, -.25], [.078, -.22], [.05, -.18], [.094, -.09], [.082, .0], [.043, .12], [.046, .17], [.05, .2]], C, axis="x"),
                                    box("foot", [-.28, 0, 0], [.07, .17, .17], C, round=.08),
                                    grp("break", [chip("e1", [.2, .03, 0], .13, (20, 30, 40)), chip("e2", [.17, -.04, .06], .08, (40, 30, 20))], mode="sub")], at=[-.62, .092, .215], rotate=[0, 6, 0])
    block = grp("Fallen_rail", [box("core", [0, 0, 0], [.34, .11, .24], C, round=.12),
                                grp("break", [chip("a", [.2, .04, .05], .18, (25, 40, 30)), chip("b", [.18, -.03, -.12], .14, (45, 20, 35)), chip("c", [-.19, .07, .1], .12, (30, 45, 45))], mode="sub")],
                at=[-.97, .055, .22], rotate=[0, -14, 0])
    return "Broken balustrade, 3 m module: end post flush at x = +1.5 tiles. Mass: plinth rail, turned balusters (one repeat), moulded rail broken short, one lone baluster. Fallen baluster and rail piece.", \
        [L("Stone", [plinth, bal, lone, rail, post, piece, block], .82)]


def arch_ruin():
    W, sp_, t, rw = .66, 1.92, .46, .32
    r = random.Random(11); R = W+rw
    s = block_arch(W, sp_, t, rw, n=11, seed=11, jambs=False, key=.1, wedge=True)
    h = sp_/8                                                    # course height, the same below and above the spring
    left = [1.74, 1.66, 1.7, 1.48, 1.4, 1.44, 1.28, 1.34, 1.46, 1.34, 1.22, .98, .72]
    right = [1.74, 1.7, 1.54, 1.58, 1.36, 1.28, 1.32, 1.42, 1.5, 1.26, 1.24, .9, .6]
    blocks, cuts = [], []
    for side, ext, nm in ((-1, left, "L"), (1, right, "R")):
        for i, x1 in enumerate(ext):
            y = h*(i+.5)
            if i < 8: x0 = W+.27                                 # behind the pier's own stones
            else:
                lo = max(0, h*i-sp_); x0 = math.sqrt(max(0, (R-.05)**2-lo*lo))
            if x1-x0 < .1: continue
            m = max(1, round((x1-x0)/r.uniform(.36, .5))); edges = [x0]+[x0+(x1-x0)*(j+r.uniform(-.15, .15))/m for j in range(1, m)]+[x1]
            for j, (a, b) in enumerate(zip(edges, edges[1:])):
                blocks.append(box(f"{nm}{i}_{j}", [side*(a+b)/2, y, r.uniform(-.012, .012)], [b-a-.018, h-.016, t-.04+r.choice([0, 0, .03, .05])], r.choice([STONE, STONE, C, STONE_D]), round=.14))
            if i % 2 == 0 or i > 8:
                cuts.append(chip(f"cut{nm}{i}", [side*(x1-.01), y+h*r.choice([.5, -.45]), r.choice([-1, 1])*r.uniform(.08, .24)], r.uniform(.14, .2), (r.uniform(20, 50), r.uniform(20, 50), r.uniform(20, 50))))
    # piers, mirrored: two stone sizes turn about, then base and impost
    for i, (w, c) in enumerate(((.25, STONE), (.29, C))):
        s.append(box(f"pier{i}", [W+w/2, h*3.5, 0], [w, h-.016, t+.12+.02*i], c, round=.1, mirror="x", repeat=lin(ny=4 if i == 0 else 3, sy=2*h)))
    s += [box("base", [W+.13, .1, 0], [.36, .2, t+.22], STONE_D, round=.08, mirror="x"),
          box("impost_lo", [W+.15, sp_-h*.72, 0], [.34, .08, t+.16], C, round=.15, mirror="x"),
          box("impost", [W+.15, sp_-h*.26, 0], [.4, .15, t+.26], C, round=.08, mirror="x"),
          box("pier_core", [W+.2, sp_/2, 0], [.3, sp_-.06, t-.09], JOINT, mirror="x")]
    # backing behind the joints, stepped inside the outline
    s += [box("back_low", [0, .5, 0], [2.6, .96, t-.1], JOINT), box("back_mid", [0, 1.45, 0], [2.0, .96, t-.1], JOINT), box("back_up", [0, 2.3, 0], [1.3, .9, t-.1], JOINT)]
    backs = s[-3:]; del s[-3:]
    masonry = grp("Masonry", backs+blocks+[cyl("ring_room", [0, sp_, 0], R-.06, t+.4, JOINT, axis="z", mode="sub"), box("door", [0, sp_/2, 0], [2*(W+.25), sp_, t+.4], JOINT, mode="sub")])
    crest = grp("Crest", [box("a", [-.3, 3.07, 0], [.5, .22, t], C, round=.12), box("b", [.17, 3.08, 0], [.4, .2, t-.03], STONE, round=.12),
                          box("c", [-.34, 3.28, 0], [.34, .18, t-.02], STONE_D, round=.14), box("bed", [0, 2.93, 0], [.8, .14, t-.1], JOINT),
                          chip("n1", [-.55, 3.38, .2], .2, (30, 45, 20)) | {"mode": "sub"}, chip("n2", [.4, 3.2, .24], .18, (45, 25, 35)) | {"mode": "sub"},
                          chip("n3", [-.14, 3.36, -.2], .15, (20, 35, 45)) | {"mode": "sub"}])
    def stone(n, at, size, rot, c=C):
        return grp(n, [box("core", [0, 0, 0], size, c, round=.08), chip("f1", [size[0]*.52, size[1]*.45, size[2]*.3], size[1]*.8, (30, 45, 20)) | {"mode": "sub"},
                       chip("f2", [-size[0]*.5, size[1]*.3, -size[2]*.5], size[1]*.7, (45, 20, 40)) | {"mode": "sub"}], at=at, rotate=list(rot))
    wedge = grp("Fallen_wedge", [grp("flat", [S("prism", "v", [0, 0, 0], [.36, .52, .3], C, round=.04), box("tip_off", [0, .27, 0], [.6, .24, .6], FRESH, mode="sub")], rotate=[90, 0, 0]),
                                 chip("n", [.17, .15, -.12], .13, (30, 45, 20)) | {"mode": "sub"}], at=[-1.0, .15, .46], rotate=[0, 65, 0])
    fallen = [wedge, stone("Fallen_a", [1.36, .1, .34], [.34, .21, .24], (0, 24, -4)), stone("Fallen_b", [1.68, .07, .37], [.2, .15, .18], (6, -30, 8), STONE),
              stone("Fallen_c", [-1.35, .08, -.32], [.3, .17, .22], (0, -18, 5), STONE)]
    return "Ruined round arch. Mass: ring of wedge stones, piers with imposts, coursed wings stepping down unevenly each side, crest stones. Cut: faceted bites at the broken ends. Fallen wedge and blocks.", \
        [L("Stone", s + [grp("Wings", [masonry, grp("breaks", cuts, mode="sub")]), crest] + fallen, .9)]


TYPES = {"fountain_lion": "props/street", "fountain_gargoyle": "props/street", "column_broken": "architecture/ruins",
         "balustrade_broken": "architecture/ruins", "arch_ruin": "architecture/ruins"}
if __name__ == "__main__":
    for n, cat in TYPES.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        d = ROOT/"fantasy"/cat/n; (d/"candidates").mkdir(exist_ok=True)
        rec = ROOT/f"_scratch/fa28/{n}.n"
        if not rec.exists():
            i = 1
            while (d/f"candidates/c{i:02}.json").exists(): i += 1
            rec.write_text(f"c{i:02}")
        about, layers = globals()[n](); (d/f"candidates/{rec.read_text()}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(n, rec.read_text())
