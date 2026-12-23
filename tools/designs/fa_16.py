"""Fantasy batch FA16: throne, carved and velvet armchair, gothic settle, buttoned bench, church pew, daybed.  python tools/designs/fa_16.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from fantasy_kit import *

VELVET_D, LINEN, LINEN_D = "#5c1721", "#c8bb98", "#ab9e7d"


def spl(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "color": c, "blend": 0, "curvature": 1, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "round": 1, "blend": k.pop("blend", 0), **k}
def side(n, kids, at, **k): return grp(n, kids, at=at, rotate=[0, -90, 0], **k)   # local x = world z (front positive)


def pad(n, at, w, h, d, c, c2, rows=3, cols=4, mx=.09, my=.09, bulge=.018, rot=(0, 0, 0), pipe=True, plump=False, crisp=False):
    """Upholstered pad facing local +z: rounded box swollen by a clipped ellipsoid, piping, and a diamond grid of
    dents with a button in each and creases between neighbours. rows 0: plain."""
    ex, ey, ez = w*1.7, h*1.7, d+2*bulge
    z = lambda x, y: max(d/2, ez/2*math.sqrt(max(0, 1-(2*x/ex)**2-(2*y/ey)**2)))
    k = [box("slab", [0, 0, 0], [w, h, d], c, round=.55),
         grp("swell", [ball("dome", [0, 0, 0], [ex, ey, ez], c), box("clip", [0, 0, 0], [w-.03, h-.03, ez+.1], c, mode="intersect", round=.1)], blend=.02)]
    if rows:
        sx = (w-2*mx)/(cols-1); sy = (h-2*my)/(rows-1) if rows > 1 else 0
        P = {(i, j): (-w/2+mx+i*sx/1, -h/2+my+j*sy) for j in range(rows) for i in range(cols) if not (j % 2 and i == cols-1)}
        P = {q: (x+(sx/2 if q[1] % 2 else 0), y) for q, (x, y) in P.items()}
        cr, de, bu = [], [], []                  # one half built, mirrored in x
        if plump:                               # a raised puff in every diamond
            for (i, j), (x, y) in P.items():
                m = x+sx/2
                if (i+1, j) in P and m > -.001:
                    k.append(ball(f"puff{i}_{j}", [m, y, z(m, y)-.014], [sx*.72, min(sy*1.15, 2*(h/2-abs(y))), .05], c, blend=.006 if crisp else .022, **({"mirror": "x"} if m > .001 else {})))
        for (i, j), (x, y) in P.items():       # creases to the next row
            for q in ((i, j+1), (i+(1 if j % 2 else -1), j+1)):
                if q in P:
                    u, v = P[q]
                    if x+u > 0: cr.append(rod(f"crease{i}_{j}_{q[0]}", [x, y, z(x, y)+.006], [u, v, z(u, v)+.006], .008 if crisp else .01 if plump else .007, c))
        for (i, j), (x, y) in P.items():
            if x > -.001:
                m = {"mirror": "x"} if x > .001 else {}
                de.append(ball(f"dent{i}_{j}", [x, y, z(x, y)+.008], [.085, .085, .062] if plump and not crisp else [.055, .055, .045], c, mode="sub", blend=.03 if plump and not crisp else .024, **m))
                bu.append(ball(f"button{i}_{j}", [x, y, z(x, y)-(.022 if plump else .017)], [.024, .024, .018], c2, **m))
        k += [grp("creases", cr, mirror="x", mode="sub", blend=.008 if crisp else .03 if plump else .02)]+de+bu
    if pipe:
        a, b, f, r = w/2-.012, h/2-.012, d/2-.012, .009
        k += [grp("pipe_h", [rod("p", [-a, b, f], [a, b, f], r, c2), rod("q", [-a, -b, f], [a, -b, f], r, c2)]),
              grp("pipe_v", [rod("p", [a, -b, f], [a, b, f], r, c2)], mirror="x")]
    return grp(n, k, at=at, rotate=list(rot))


def scroll(n, at, R, w, c, turn=True, c2=None):
    """Volute: a drum with a spiral groove in both faces and a boss. Faces +-x (turn) or +-z."""
    c2 = c2 or OAK_D
    cut = grp("groove", [cyl("o", [0, 0, 0], R*.72, .03, c2, axis="z"), cyl("i", [R*.08, -R*.05, 0], R*.52, .1, c2, axis="z", mode="sub"),
                         box("open", [R*.5, -R*.5, 0], [R, R*.55, .1], c2, mode="sub")], at=[0, 0, w/2])
    cut2 = {**cut, "name": "groove_b", "at": [0, 0, -w/2], "mode": "sub"}; cut["mode"] = "sub"
    return grp(n, [cyl("drum", [0, 0, 0], R, w, c, axis="z", round=.15), cut, cut2, ball("boss", [R*.05, -R*.03, 0], [R*.45, R*.45, w+.025], c)],
               at=at, **({"rotate": [0, 90, 0]} if turn else {}))


def turned(n, at, h, r, c, **k):
    """Turned leg of height h standing on `at`: ball foot, collar, baluster, square top block."""
    b = h*.24; t = h-b
    prof = [[r*.45, 0], [r*.8, t*.07], [r*.5, t*.14], [r*.78, t*.19], [r*.55, t*.25], [r*1.0, t*.5], [r*.82, t*.68], [r*.55, t*.85], [r*.9, t*.92], [r*.7, t]]
    return grp(n, [lathe("turning", [0, t/2, 0], [[p, q-t/2] for p, q in prof], c), box("block", [0, h-b/2, 0], [r*2, b, r*2], c, round=.08)], at=at, **k)


def rosettes(n, at, count, step, r, c=OAK_D):
    """Cutter: a row of sunk rings on a face at local z = 0."""
    return grp(n, [grp("one", [cyl("o", [0, 0, 0], r, .03, c, axis="z"), cyl("i", [0, 0, 0], r*.55, .1, c, axis="z", mode="sub")])], at=at, repeat=lin(count, sx=step), mode="sub")


def arc(n, x, y, R, t, d, gap, c, open_=110):
    """C-scroll in the x-y plane: a ring with a wedge-shaped gap facing `gap` degrees, a ball on each end."""
    u = lambda a, q: (q*math.cos(math.radians(a)), q*math.sin(math.radians(a)))
    h = 1.6*R*math.tan(math.radians(open_/2))
    k = [cyl("o", [0, 0, 0], R, d, c, axis="z", round=.2), cyl("i", [0, 0, 0], R-t, d+.1, c, axis="z", mode="sub"),
         S("prism", "gap", [*u(gap, .8*R), 0], [2*h, d+.1, 1.6*R], c, mode="sub", rotate=[0, 0, 0])]
    k[-1] = grp("wedge", [box("w", [R, 0, 0], [2*R, 2*R*math.sin(math.radians(open_/2)), d+.1], c)], rotate=[0, 0, gap], mode="sub")
    for i, a in enumerate((gap-open_/2-4, gap+open_/2+4)):
        k.append(ball(f"end{i}", [*u(a, R-t/2), 0], [t*1.5, t*1.5, d+.012], c))
    return grp(n, k, at=[x, y, 0])


def leaf(n, at, a, b, c, rot, **k):
    return S("sphere", n, at, [a, b, .03], c, rotate=[0, 0, rot], **k)


def throne():
    W, D, B = .40, .30, .33        # front post x, half depth, rear post x
    post = [box("front_post", [W, .42, D], [.10, .60, .10], OAK, round=.08, mirror="x"),
            box("rear_post", [B, .82, -D], [.095, 1.56, .095], OAK, round=.08, mirror="x"),
            box("post_panel", [B, 1.12, -D+.05], [.052, .74, .034], OAK_D, mode="sub", mirror="x")]
    drop = grp("LeafDrop", [leaf("l1", [0, 1.38, 0], .046, .12, OAK_L, 0), leaf("l2", [0, 1.25, 0], .046, .11, OAK_L, 0), 
                             rod("stem", [0, .80, 0], [0, 1.40, 0], .008, OAK_L)], at=[B, 0, -D+.04], mirror="x")
    paw = grp("paw", [ball("pad", [0, .055, .02], [.13, .11, .15], OAK), grp("toes", [ball("toe", [0, .03, .085], [.042, .06, .05], OAK, blend=.008)], repeat=lin(3, sx=.042), blend=.008),
                      lathe("ankle", [0, .13, 0], [[.04, -.05], [.036, -.01], [.062, .02], [.052, .05]], OAK)], at=[W, 0, D], mirror="x")
    rear_foot = box("rear_foot", [B, .08, -D], [.12, .16, .13], OAK_D, round=.2, mirror="x")
    apron = grp("Apron", [box("front", [0, .34, D], [2*W-.08, .22, .06], OAK),
                          cyl("scoop", [.2, .19, D], .09, .2, OAK_D, axis="z", mode="sub", mirror="x"),
                          box("field", [0, .37, D+.04], [.64, .13, .04], OAK_D, mode="sub"),
                          ball("drop", [0, .235, D], [.14, .11, .055], OAK)])
    swag = grp("Swag", [leaf(f"l{i}", [x, y, D+.022], .085, .046, OAK_L, a, mirror="x") for i, (x, y, a) in enumerate(((.05, .343, 6), (.115, .355, 18), (.175, .377, 30), (.228, .405, 42)))]
               + [ring_z("knot", [0, .345, D+.025], .038, .018, d=.035)])
    sides = [box("side_rail", [.36, .35, 0], [.06, .2, 2*D], OAK, mirror="x"), box("back_low", [0, .35, -D], [2*B, .2, .05], OAK),
             box("seat_board", [0, .455, .01], [2*W+.04, .05, 2*D+.08], OAK_L, round=.12)]
    arms = grp("Arm", [spl("bar", [(B, .82, -.28, .036), (.385, .70, -.13, .03), (.41, .675, .04, .032), (.415, .715, .18, .038), (.415, .70, .26, .036)], OAK_L),
                       spl("support", [(W, .46, .19, .042), (.44, .53, .23, .03), (.40, .61, .17, .028), (.415, .70, .20, .036)], OAK),
                       scroll("ram", [.418, .675, .285], .075, .095, OAK_L)], mirror="x")
    frame = [box("back_board", [0, 1.02, -D-.005], [2*B, 1.02, .045], OAK_D),
             box("rail_low", [0, .60, -D+.01], [2*B, .09, .08], OAK),
             box("rail_top", [0, 1.50, -D+.005], [2*B, .12, .085], OAK_L, round=.25),
             grp("stiles", [box("s", [.265, 1.03, -D+.04], [.035, .82, .05], OAK_L, round=.4)], mirror="x"),
             grp("back_carve", [box("field", [0, 1.02, -D-.03], [.46, .78, .03], OAK_D, mode="sub")]),
             grp("finial", [box("cap", [0, 1.605, 0], [.115, .035, .115], OAK_L),
                            lathe("spire", [0, 1.71, 0], [[.03, -.105], [.022, -.08], [.052, -.045], [.048, -.02], [.018, .01], [.032, .035], [.014, .065], [.022, .085], [0, .095]], OAK_L)], at=[B, 0, -D], mirror="x")]
    shell = [rod(f"rib{i}", [0, 1.585, .012], [l*math.sin(math.radians(a)), 1.585+l*math.cos(math.radians(a)), 0], .03, OAK_L, blend=.006, **({"mirror": "x"} if a else {}))
             for i, (a, l) in enumerate(((0, .19), (28, .175), (56, .148), (84, .115)))]
    crest = grp("Crest", shell + [ball("hinge", [0, 1.57, .025], [.10, .085, .07], OAK), 
                                  grp("scrolls", [arc("big", .175, 1.615, .09, .036, .065, -55, OAK_L), arc("small", .268, 1.575, .052, .024, .058, 120, OAK_L)], mirror="x")], at=[0, 0, -D])
    leather = [pad("Seat", [0, .505, .035], .68, 2*D-.02, .065, LEATHER, LEATHER_D, rows=0, bulge=.035, rot=(-90, 0, 0)),
               pad("Back", [0, 1.03, -D+.05], .47, .78, .09, LEATHER, LEATHER_D, rows=4, cols=3, mx=.09, my=.12, bulge=.022, pipe=False, plump=True, crisp=True)]
    nails = [studs("nails_seat", [0, .468, D+.05], 13, .058, r=.011, c=BRASS), studs("nails_back", [0, .618, -D+.055], 9, .056, r=.01, c=BRASS)]
    return ("Grand high-backed throne. Mass: four posts, tall back, seat box. Cut: post panels, scalloped apron. Crest: shell between C-scrolls; leaf drops and swag; S arms with ram scrolls; plump buttoned leather. Mirror x.",
            [L("Wood", post+[drop, paw, rear_foot, apron, swag]+sides+[arms]+frame+[crest]), L("Leather", leather, .6), L("Metal", nails, .4, 1)])

def ring_z(n, at, ro, ri, d=.03, c=OAK_L):
    return grp(n, [cyl("o", [0, 0, 0], ro, d, c, axis="z", round=.2), cyl("i", [0, 0, 0], ri, d+.1, c, axis="z", mode="sub")], at=at)


def arch_cut(n, w, y0, ys, depth, c, **k):
    """Round-headed opening: width w, sill y0, springing ys."""
    return grp(n, [cyl("head", [0, ys, 0], w/2, depth, c, axis="z"), box("jamb", [0, (y0+ys)/2, 0], [w, ys-y0, depth], c)], **k)


def armchair_carved():
    W, D = .34, .27
    posts = [turned("front_leg", [W, 0, D], .44, .05, OAK, mirror="x"),
             lathe("arm_post", [W, .56, D-.01], [[.042, -.11], [.024, -.085], [.045, -.02], [.022, .065], [.036, .11]], OAK, mirror="x"),
             box("rear_post", [W-.02, .68, -D], [.085, 1.36, .085], OAK, round=.06, mirror="x"),
             grp("post_cap", [box("cap", [0, 1.375, 0], [.115, .035, .115], OAK_L, round=.3), box("neck", [0, 1.345, 0], [.092, .03, .092], OAK_D)], at=[W-.02, 0, -D], mirror="x"),
             grp("studded", [grp("sq", [box("d", [0, 0, 0], [.03, .03, .02], OAK_D, rotate=[0, 0, 45])], at=[0, .98, -D+.047], repeat=lin(ny=6, sy=.105))], at=[W-.02, 0, 0], mirror="x", mode="sub")]
    chip = lambda n, y, z, m, sx: grp(n, [box("d", [0, 0, 0], [.038, .038, .022], OAK_D, rotate=[0, 0, 45])], at=[0, y, z], repeat=lin(m, sx=sx), mode="sub")
    rails = [box("apron_f", [0, .385, D], [2*W-.05, .10, .05], OAK_L), box("apron_b", [0, .385, -D], [2*W-.07, .10, .045], OAK),
             box("apron_s", [W-.01, .385, 0], [.045, .10, 2*D], OAK, mirror="x"),
             rosettes("apron_rings", [0, .385, D+.025], 7, .08, .024),
             box("stretch_s", [W-.01, .13, 0], [.045, .06, 2*D], OAK_D, mirror="x"), box("stretch_f", [0, .13, D], [2*W-.05, .075, .045], OAK_L, round=.15),
             chip("chips", .13, D+.024, 9, .062),
             box("stretch_b", [0, .13, -D], [2*W-.07, .055, .04], OAK_D),
             box("seat_board", [0, .448, .01], [2*W+.06, .035, 2*D+.07], OAK_L, round=.2)]
    zf = .022     # panel face
    arcade = grp("Panel", [box("board", [0, .915, 0], [2*W-.09, .45, 2*zf], OAK),
                           arch_cut("mid", .23, .73, .995, .032, OAK_D, at=[0, 0, zf], mode="sub"),
                           arch_cut("side", .105, .73, 1.01, .032, OAK_D, at=[.20, 0, zf], mode="sub", mirror="x"),
                           grp("colonnettes", [rod("shaft", [0, .74, 0], [0, 1.0, 0], .017, OAK_L), box("cap", [0, 1.005, 0], [.048, .026, .03], OAK_L), box("base", [0, .735, 0], [.048, .026, .03], OAK_L)],
                               at=[.131, 0, zf], mirror="x"),
                           grp("rosette", [grp("petals", [S("sphere", "p", [0, 0, 0], [.036, .066, .026], OAK_L)], repeat=rad(8, .045, "z")),
                                           ball("boss", [0, 0, .006], [.04, .04, .026], OAK_L)], at=[0, .99, zf-.012]),
                           grp("leaves", [rod("stem", [0, .74, 0], [0, .91, 0], .008, OAK_L), leaf("a", [.04, .80, 0], .085, .04, OAK_L, 35, mirror="x"),
                                          leaf("b", [.035, .87, 0], .07, .034, OAK_L, 45, mirror="x")], at=[0, 0, zf-.012]),
                           grp("side_leaves", [rod("stem", [0, .74, 0], [0, .98, 0], .007, OAK_L), leaf("a", [0, 1.0, 0], .038, .08, OAK_L, 0),
                                               leaf("b", [.022, .89, 0], .03, .065, OAK_L, -35), leaf("c", [-.022, .82, 0], .03, .065, OAK_L, 35)], at=[.20, 0, zf-.012], mirror="x")],
                 at=[0, 0, -D])
    back = [arcade, box("rail_mid", [0, .66, -D], [2*W-.09, .08, .055], OAK), box("rail_high", [0, 1.17, -D], [2*W-.09, .08, .06], OAK),
            grp("fan", [cyl("disc", [0, 1.13, 0], .26, .055, OAK_L, axis="z", round=.1), box("keep", [0, 1.36, 0], [.6, .32, .2], OAK_L, mode="intersect"),
                        cyl("inner", [0, 1.21, .03], .175, .03, OAK_D, axis="z", mode="sub")], at=[0, 0, -D]),
            grp("flutes", [grp(f"f{i}", [rod("r", [.045, 0, 0], [.17, 0, 0], .016, OAK_L)], at=[0, 1.215, -D+.014], rotate=[0, 0, a]) for i, a in enumerate((8, 35, 62, 90, 118, 145, 172))]),
            grp("hub", [cyl("h", [0, 1.215, 0], .05, .05, OAK, axis="z", round=.3), ball("b", [0, 1.215, .025], [.035, .035, .025], OAK_L)], at=[0, 0, -D])]
    arms = grp("Arm", [spl("bar", [(W-.02, .75, -D, .036), (W, .668, -.11, .028), (W, .662, .08, .03), (W, .705, D, .038)], OAK_L),
                       scroll("roll", [W, .678, D+.035], .058, .09, OAK_L)], mirror="x")
    seat = pad("Seat", [0, .488, .03], 2*W-.11, 2*D-.04, .055, LEATHER, LEATHER_D, rows=0, bulge=.016, rot=(-90, 0, 0))
    nails = [studs("nails_f", [0, .448, D+.048], 11, .06, r=.012, c=BRASS)]
    return ("Square oak armchair. Mass: posts and rails. Turned front legs and arm supports, curved arms. Back: one carved arcade panel with rosette and leaves under a fan crest. Cut: arches, chip carving. Mirror x.",
            [L("Wood", posts+rails+back+[arms]), L("Leather", [seat], .6), L("Metal", nails, .4, 1)])

def armchair_velvet():
    GILT, GILT_D = "#a8843f", "#7d612c"
    legs = [spl("front_leg", [(.27, .34, .25, .05), (.33, .27, .31, .046), (.30, .17, .29, .027), (.285, .08, .28, .022), (.32, .028, .32, .028)], GILT, mirror="x"),
            ball("front_foot", [.32, .025, .325], [.075, .05, .085], GILT_D, mirror="x"),
            spl("rear_leg", [(.25, .34, -.23, .045), (.26, .22, -.25, .03), (.28, .10, -.29, .023), (.30, .022, -.34, .024)], GILT_D, mirror="x")]
    seatf = [box("frame", [0, .34, .02], [.62, .11, .54], GILT, round=.45),
             cyl("bow", [0, .34, .11], .24, .11, GILT) if False else S("cylinder", "bow", [0, .34, .16], [.54, .11, .32], GILT, round=.25),
             box("moulding", [0, .34, .33], [.5, .022, .05], GILT_D, mode="sub"),
             grp("apron_shell", [ball("shell", [0, .31, .31], [.12, .075, .06], GILT),
                                 grp("c", [ring_z("r", [.085, .31, .305], .033, .017, d=.04, c=GILT)], mirror="x"),
                                 rod("flute", [0, .285, .345], [0, .34, .34], .006, GILT_D, mode="sub")])]
    def shield(n, w, depth, grow, c, **k):
        return grp(n, [box("body", [0, .26, 0], [w+2*grow, .42+2*grow, depth], c, round=.3),
                       S("cylinder", "crown", [0, .45, 0], [w+2*grow, depth, .30+2*grow], c, axis="x") if False else
                       S("cylinder", "crown", [0, .46, 0], [w+2*grow, depth, .28+2*grow], c, rotate=[90, 0, 0]),
                       cyl("waist", [w/2+.17-grow, .10, 0], .18, depth+.1, c, axis="z", mode="sub", mirror="x")], **k)
    frame = shield("frame", .47, .075, .045, GILT)
    back = grp("BackFrame", [frame, shield("rebate", .47, .06, 0, GILT_D, mode="sub") | {"at": [0, 0, .045]},
                             grp("bead", [shield("o", .47, .03, .024, GILT_D), shield("i", .47, .2, .016, GILT_D, mode="sub")], at=[0, 0, .033], mode="sub"),
                             grp("crest", [ball("shell", [0, .675, 0], [.11, .09, .07], GILT),
                                           grp("flutes", [rod("f", [0, .64, .034], [.028, .715, .028], .006, GILT_D)], mode="sub", mirror="x"),
                                           grp("curls", [ring_z("c1", [.08, .652, 0], .034, .016, d=.06, c=GILT), ring_z("c2", [.135, .632, 0], .022, .009, d=.055, c=GILT)], mirror="x")])],
               at=[0, .52, -.24], rotate=[-9, 0, 0])
    stays = [spl("stay", [(.21, .36, -.23, .036), (.20, .50, -.245, .03), (.20, .64, -.265, .032)], GILT, mirror="x")]
    arms = [spl("arm", [(.245, .76, -.28, .032), (.31, .66, -.14, .026), (.335, .635, .02, .026), (.34, .65, .14, .034), (.34, .63, .19, .03)], GILT, mirror="x"),
            spl("arm_post", [(.29, .37, .14, .036), (.335, .46, .17, .027), (.33, .55, .12, .024), (.34, .65, .14, .03)], GILT, mirror="x"),
            grp("curl", [scroll("s", [.34, .628, .185], .042, .062, GILT, c2=GILT_D)], mirror="x")]
    seat = pad("Seat", [0, .435, .03], .57, .50, .085, VELVET, VELVET_D, rows=0, bulge=.035, rot=(-90, 0, 0))
    bpad = grp("BackPad", [pad("p", [0, .31, .025], .41, .50, .055, VELVET, VELVET_D, rows=5, cols=3, mx=.08, my=.07, bulge=.022, pipe=False),
                           S("cylinder", "top", [0, .50, .02], [.41, .06, .25], VELVET, rotate=[90, 0, 0], round=.6, blend=.02)], at=[0, .52, -.24], rotate=[-9, 0, 0])
    armpads = grp("ArmPad", [spl("p", [(.317, .68, -.09, .033), (.335, .668, 0, .042), (.34, .68, .09, .034)], VELVET)], mirror="x")
    return ("Louis-style gilt armchair. Mass: serpentine seat frame, shield back with waisted sides. Cut: rebate, bead groove, shell flutes. Mirror x; tapered splines for the bent legs and arms.",
            [L("Gilt", legs+seatf+[back]+stays+arms, .45, .6), L("Cloth", [seat, bpad, armpads], .9)])


def end_board(n, x, t, H, c=OAK, top_r=.075, depth=.5):
    """Settle / pew end: side profile (local x = z) with a swept concave front, arm roll and top roll."""
    f, b = depth/2, -depth/2; arm = .66; R = (H-top_r-arm)
    k = [box("body", [0, (H-top_r)/2, 0], [depth, H-top_r, t], c, round=.04),
         cyl("sweep", [f, H-top_r-.02, 0], 1, t+.1, OAK_D, axis="z") | {"size": [2*(depth-2*top_r-.0), t+.1, 2*R], "mode": "sub"},
         box("front_cut", [f+.2, H, 0], [.4, .5, t+.1], OAK_D, mode="sub") if False else cyl("nick", [f+.03, arm-.14, 0], .07, t+.1, OAK_D, axis="z", mode="sub"),
         cyl("arm_roll", [f-.035, arm-.01, 0], .07, t+.035, OAK_L, axis="z", round=.2),
         cyl("top_roll", [b+top_r, H-top_r, 0], top_r, t+.035, OAK_L, axis="z", round=.2),
         box("foot", [0, .045, 0], [depth+.06, .09, t+.05], OAK_D, round=.15),
         cyl("foot_arch", [0, 0, 0], .09, t+.2, OAK_D, axis="z", mode="sub")]
    for nm, cx, cy, r in (("eye_a", f-.035, arm-.01, .045), ("eye_t", b+top_r, H-top_r, .05)):
        k.append(grp(nm, [grp("g", [cyl("o", [0, 0, 0], r, .025, OAK_D, axis="z"), cyl("i", [0, 0, 0], r*.6, .1, OAK_D, axis="z", mode="sub")], at=[cx, cy, (t+.035)/2], mirror=None) | {},
                          grp("h", [cyl("o", [0, 0, 0], r, .025, OAK_D, axis="z"), cyl("i", [0, 0, 0], r*.6, .1, OAK_D, axis="z", mode="sub")], at=[cx, cy, -(t+.035)/2])], mode="sub"))
    for g in k[-2:]:
        for q in g["children"]: q.pop("mirror", None)
    return side(n, k, [x, 0, 0])


def pointed(n, w, y0, ys, depth, c, **k):
    """Lancet opening: width w, sill y0, springing ys."""
    a = grp("head", [cyl("a", [-w/2, ys, 0], w, depth, c, axis="z"), cyl("b", [w/2, ys, 0], w, depth, c, axis="z", mode="intersect"),
                     box("keep", [0, ys+w, 0], [2*w, 2*w, depth+.1], c, mode="intersect")])
    return grp(n, [a, box("jamb", [0, (y0+ys)/2, 0], [w, ys-y0+.004, depth], c)], **k)


def settle_gothic():
    X = .70
    ends = [end_board("EndL", -X, .07, 1.45), end_board("EndR", X, .07, 1.45)]
    zb = -.19
    back = [box("back", [0, .86, zb], [2*X, .92, .05], OAK),
            box("top_rail", [0, 1.30, zb], [2*X, .085, .085], OAK_L, round=.15),
            box("mid_rail", [0, .57, zb+.01], [2*X, .09, .07], OAK_L, round=.1),
            grp("arches", [pointed("a", .21, .66, 1.05, .05, OAK_D, at=[0, 0, 0])], at=[0, 0, zb+.028], repeat=lin(5, sx=.262), mode="sub"),
            grp("folds", [rod("mid", [0, .68, 0], [0, 1.09, 0], .019, OAK_L), rod("s", [.056, .68, -.006], [.056, 1.07, -.006], .012, OAK_L), rod("t", [-.056, .68, -.006], [-.056, 1.07, -.006], .012, OAK_L)],
                at=[0, 0, zb+.006], repeat=lin(5, sx=.262)),
            grp("back_planks", [box("p", [0, 0, 0], [.014, 1.0, .03], JOINT)], at=[0, .86, zb-.025], repeat=lin(6, sx=.22), mode="seam", blend=.01),
            grp("trefoils", [cyl("o", [0, 0, 0], .026, .03, OAK_D, axis="z")], at=[0, 1.215, zb+.025], repeat=lin(4, sx=.262), mode="sub")]
    seat = [box("seat", [0, .44, .03], [2*X, .055, .46], OAK_L, round=.35),
            grp("apron", [box("board", [0, .355, .21], [2*X, .13, .035], OAK),
                          grp("scallops", [cyl("s", [0, 0, 0], .075, .2, OAK_D, axis="z")], at=[0, .27, .21], repeat=lin(6, sx=.23), mode="sub")]),
            box("back_stretcher", [0, .14, zb], [2*X, .09, .045], OAK_D)]
    return ("Gothic settle. Mass: two shaped end boards, panelled back, plank seat. Cut: five lancet panels, trefoil holes, scalloped apron. Repeats: panels and folds.",
            [L("Wood", ends+back+seat)])


def bench_tufted():
    W, D = .62, .20
    wood = [turned("Leg", [W, 0, D], .40, .055, OAK, mirror="xz"),
            box("apron_f", [0, .365, D], [2*W, .07, .05], OAK_L, mirror="z"),
            box("apron_s", [W, .365, 0], [.05, .07, 2*D], OAK_L, mirror="x"),
            rosettes("rings_f", [0, .365, D+.025], 7, .155, .021), rosettes("rings_b", [0, .365, -D-.025], 7, .155, .021),
            box("leg_ring", [W, .365, D+.055], [.035, .035, .02], OAK_D, mode="sub", rotate=[0, 0, 45]),
            box("leg_ring_l", [-W, .365, D+.055], [.035, .035, .02], OAK_D, mode="sub", rotate=[0, 0, 45]),
            box("deck", [0, .41, 0], [2*W+.12, .03, 2*D+.12], OAK_D, round=.3)]
    seat = pad("Seat", [0, .48, 0], 2*W+.1, 2*D+.1, .11, LEATHER, LEATHER_D, rows=3, cols=8, mx=.085, my=.11, bulge=.02, rot=(-90, 0, 0))
    seat["children"] = [c for c in seat["children"] if not c["name"].startswith("pipe")]
    piping = grp("Piping", [rod("long", [-W-.04, .525, D+.04], [W+.04, .525, D+.04], .01, LEATHER_D, mirror="z"), rod("short", [W+.04, .525, -D-.04], [W+.04, .525, D+.04], .01, LEATHER_D, mirror="x")])
    nails = [grp("nails_f", [ball("n", [0, 0, 0], .022, BRASS)], at=[0, .436, D+.05], repeat=lin(27, sx=.05), mirror="z"),
             grp("nails_s", [ball("n", [0, 0, 0], .022, BRASS)], at=[W+.05, .436, 0], repeat=lin(nz=8, sz=.05), mirror="x")]
    return ("Buttoned bench. Mass: turned legs, apron frame, deep leather pad. Cut: diamond tufting, apron rings. Repeats: nail rows. Mirror xz.",
            [L("Wood", wood), L("Leather", [seat, piping], .55), L("Metal", nails, .4, 1)])


def pew_kneeler():
    X = .86
    ends = [end_board("EndL", -X, .07, 1.08, top_r=.07, depth=.46), end_board("EndR", X, .07, 1.08, top_r=.07, depth=.46)]
    zb = -.17
    back = [box("back", [0, .76, zb], [2*X, .46, .04], OAK),
            box("top_rail", [0, .985, zb], [2*X, .065, .08], OAK_L, round=.4),
            grp("back_planks", [box("p", [0, 0, 0], [.014, .6, .03], JOINT)], at=[0, .76, zb-.02], repeat=lin(5, sx=.3), mode="seam", blend=.01),
            grp("panels", [grp("field", [box("o", [0, 0, 0], [.46, .29, .03], OAK_D), box("i", [0, 0, 0], [.39, .22, .1], OAK_D, mode="sub")])], at=[0, .77, zb+.02], repeat=lin(3, sx=.55), mode="sub"),
            grp("raised", [box("r", [0, 0, 0], [.36, .19, .02], OAK_L, round=.3)], at=[0, .77, zb+.02], repeat=lin(3, sx=.55))]
    seat = [box("seat", [0, .44, .02], [2*X, .05, .43], OAK_L, round=.45),
            box("seat_rail", [0, .39, .17], [2*X, .06, .03], OAK),
            side("mid_leg", [box("b", [0, .21, 0], [.34, .42, .055], OAK), cyl("w", [.24, .22, 0], .11, .2, OAK_D, axis="z", mode="sub"), cyl("w2", [-.24, .22, 0], .11, .2, OAK_D, axis="z", mode="sub"),
                             box("foot", [0, .035, 0], [.40, .07, .10], OAK_D, round=.2)], [0, 0, 0])]
    knee = [box("runner", [X-.14, .03, .42], [.07, .06, .46], OAK_D, round=.2, mirror="x"),
            box("tie", [X-.07, .045, .2], [.16, .05, .07], OAK_D, mirror="x"),
            box("knee_leg", [X-.14, .10, .60], [.06, .16, .15], OAK, round=.1, mirror="x"),
            box("knee_mid", [0, .10, .60], [.06, .20, .15], OAK, round=.1),
            box("knee_rail", [0, .10, .60], [2*X-.28, .05, .04], OAK_D),
            box("knee_board", [0, .185, .60], [2*X-.14, .035, .19], OAK_L, round=.3)]
    cushion = pad("Kneeler", [0, .227, .60], 2*X-.2, .15, .045, VELVET, VELVET_D, rows=0, bulge=.01, rot=(-90, 0, 0))
    return ("Church pew with kneeler. Mass: two shaped ends, plank seat, three fielded back panels, low padded kneeler joined by floor runners. Repeats: panels. Mirror x.",
            [L("Wood", ends+back+seat+knee), L("Cloth", [cushion], .9)])


def daybed():
    X, D = .79, .33
    wood = [turned("Foot", [X, 0, D], .24, .068, OAK_D, mirror="xz"),
            box("rail_f", [0, .29, D], [2*X+.08, .15, .07], OAK, mirror="z"),
            box("rail_s", [X, .29, 0], [.07, .15, 2*D], OAK, mirror="x"),
            box("deck", [0, .355, 0], [2*X, .04, 2*D], OAK_D),
            box("lip", [0, .37, D+.015], [2*X+.1, .03, .065], OAK_L, round=.5, mirror="z"),
            grp("lozenge", [box("o", [0, 0, 0], [.062, .062, .03], OAK_D, rotate=[0, 0, 45]), box("i", [0, 0, 0], [.028, .028, .1], OAK_D, mode="sub", rotate=[0, 0, 45])], at=[0, .285, D+.035], repeat=lin(11, sx=.128), mode="sub"),
            cyl("drop", [0, .23, D+.005], .105, .065, OAK, axis="z", round=.2), ring_z("drop_ring", [0, .235, D+.04], .055, .032), ball("drop_eye", [0, .235, D+.04], [.035, .035, .03], OAK_L)]
    def end(n, top, R, **k):
        """S-curved end at +x: a board swept by a big cylinder on each face, a roll with a volute on top."""
        y0 = .34; h = top-y0; Ri = (h*h+.0144)/.24; Ro = (.5625*h*h+.0049)/.14
        kids = [box("board", [X+.04, y0+h/2, 0], [.26, h, 2*D+.03], OAK),
                cyl("in", [X+.05-Ri, top, 0], Ri, 1, OAK_D, axis="z", mode="sub"),
                cyl("out", [X+.10+Ro, y0+.25*h, 0], Ro, 1, OAK_D, axis="z", mode="sub")]
        return grp(n, [grp("swept", kids), cyl("roll", [X+.10, top, 0], R*.9, 2*D+.03, OAK_L, axis="z"),
                       scroll("volute", [X+.10, top, D+.02], R, .06, OAK_L, turn=False),
                       scroll("volute_b", [X+.10, top, -D-.02], R, .06, OAK_L, turn=False)], **k)
    low = end("LowEnd", .66, .085, rotate=[0, 180, 0]); high = end("HighEnd", .90, .105)
    sweep = grp("Back", [box("board", [.36, .62, 0], [.92, .52, .05], OAK), cyl("swoop", [-.15, 1.50, 0], 1.108, .2, OAK_D, axis="z", mode="sub")], at=[0, 0, -D-.005])
    rail = spl("back_rail", [(x, 1.5-math.sqrt(1.108**2-(x+.15)**2)+.006, -D-.005, .034) for x in (-.1, .12, .34, .54, .70, .82)], OAK_L)
    cushion = pad("Mattress", [-.01, .455, .005], 2*X-.13, 2*D-.04, .15, LINEN, LINEN_D, rows=3, cols=5, mx=.14, my=.13, bulge=.028, rot=(-90, 0, 0), plump=True)
    bolster = grp("Bolster", [cyl("body", [0, 0, 0], .115, 2*D-.07, LINEN, axis="z", round=.3),
                              grp("end", [ring_z("piping", [0, 0, D-.045], .106, .086, d=.022, c=LINEN_D), ball("button", [0, 0, D-.035], [.042, .042, .03], LINEN_D)]),
                              grp("end_b", [ring_z("piping", [0, 0, -D+.045], .106, .086, d=.022, c=LINEN_D), ball("button", [0, 0, -D+.035], [.042, .042, .03], LINEN_D)])], at=[.66, .645, 0])
    return ("Daybed. Mass: low couch frame on turned feet, two S-swept ends with rolled volutes (one taller), one sweeping back curve. Cut: lozenge band, end sweeps. Full buttoned mattress and bolster.",
            [L("Wood", wood+[low, high, sweep, rail]), L("Cloth", [cushion, bolster], .9)])


TYPES = {"throne_tufted": throne, "armchair_carved": armchair_carved, "armchair_velvet": armchair_velvet, "settle_gothic": settle_gothic,
         "bench_tufted": bench_tufted, "pew_kneeler": pew_kneeler, "daybed": daybed}

if __name__ == "__main__":
    reg = ROOT/"_scratch/fa16/cands.json"; done = json.load(open(reg)) if reg.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT/"fantasy/props/furniture"/t/"candidates"; d.mkdir(exist_ok=True)
        if t not in done:
            done[t] = next(f"c{i:02d}" for i in range(1, 99) if not (d/f"c{i:02d}.json").exists())
        about, layers = TYPES[t]()
        json.dump({"about": about, "layers": layers}, open(d/f"{done[t]}.json", "w"), indent=1)
        json.dump(done, open(reg, "w"))
        print(t, done[t])
