"""Grow sheet 27, rows 5-6: small creatures. python tools/designs/gr_27c.py [id ...]
Each is designed about ten units long, head to +z, feet on y = 0, and scaled to life size by K."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from beasts import bounds
from he01 import spl, R

ROUGHS = dict(horn=.38, skin=.5, silk=.45, obsidian=.1, felt=.95, fur=.9)

def done(about, K, mats, head, width, setting=("forest",)):
    lo = [min(bounds(s)[0][i] for s in mats.values()) for i in range(3)]
    hi = [max(bounds(s)[1][i] for s in mats.values()) for i in range(3)]
    off = [0, -lo[1], -(lo[2]+hi[2])/2]
    out = [layer(m.capitalize(), m, [grp(m, [grp("m", s, at=R(off))], size=K)], rough=ROUGHS[m]) for m, s in mats.items()]
    at = [round((head[i]+off[i])*K, 6) for i in range(3)]
    return about, out, {"setting": list(setting), "sockets": {"head": {"takes": "head", "at": at, "size": round(width*K, 6)}}}

def B(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=blend, **k)
def seg(n, a, b, ra, rb, c, blend=.04, **k): return spl(n, [[*a, ra], [*b, rb]], c, blend, **k)
def limb(n, pts, rad_, c, cols=None, mirror="x", knob=0):
    """Jointed limb: straight tapering pieces between the joints pts, radii rad_ (one per joint). knob: balls on the inner joints."""
    kids = [seg(f"{n}{i}", a, b, rad_[i], rad_[i+1], cols[i] if cols else c) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    if knob: kids += [B(f"{n}k{i}", p, 2*rad_[i]*knob, cols[i] if cols else c, .08) for i, p in enumerate(pts[1:-1], 1)]
    return grp(n, kids, **({"mirror": mirror} if mirror else {}))
def patch(n, at, d, cutters, c, rise=.07, **k):
    """Skin of the ellipsoid (at, d), `rise` proud, in colour c where the cutters pass."""
    return grp(n, [B("skin", at, [q+2*rise for q in d], c), grp("cut", cutters, mode="intersect")], **k)
def both(n, shapes): return grp(n, shapes, mirror="x")
def wing(n, c, vein, at, rot_, w, l, t=.16, veins=(-.28, 0, .28)):
    """Flat oval wing along its local z (root at -z), a few raised veins on top."""
    kids = [B("blade", (0, 0, 0), (w, t, l), c)]
    for i, v in enumerate(veins):
        kids.append(spl(f"vein{i}", [[v*w*.1, t*.42, -l*.49, .11], [v*w*.75, t*.5, -l*.08, .09], [v*w*1.05, t*.36, l*.33, .07]], vein, .02))
    return grp(n, kids, at=R(at), rotate=list(rot_))

# ------------------------------------------------------------------ flies
@piece("fruit_fly")
def fruit_fly():
    # real: 3 mm from face to abdomen tip
    C, D, L, W, V, E = "#d39545", "#6b4726", "#c2863c", "#d8d3c4", "#8a7358", "#c23226"
    body = [B("thorax", (0, 4.1, .4), (3.5, 3.5, 4.2), C), B("scutellum", (0, 5.1, -1.3), (2.0, 1.2, 1.6), C, .3),
            B("head", (0, 4.2, 3.0), (2.9, 2.5, 1.9), C, .15), seg("beak", (0, 3.4, 3.4), (0, 2.1, 3.8), .42, .3, L, .2)]
    for i, (z, y, w, col) in enumerate([(-2.0, 3.9, 3.0, C), (-2.9, 3.75, 3.35, L), (-3.45, 3.68, 3.2, D), (-4.1, 3.6, 2.85, C), (-4.6, 3.52, 2.45, D), (-5.2, 3.45, 1.8, L), (-5.75, 3.4, 1.0, D)]):
        body.append(B(f"ring{i}", (0, y, z), (w, w*.86, 1.25), col, .06))
    body.append(both("feelers", [seg("stub", (.3, 4.6, 3.8), (.42, 4.5, 4.45), .24, .2, L), seg("bristle", (.42, 4.55, 4.45), (1.1, 5.2, 5.0), .13, .11, D)]))
    body += [limb("leg_f", [(.9, 3.0, 1.6), (2.4, 3.3, 3.0), (3.1, 1.2, 4.0), (3.8, .16, 5.1)], [.36, .27, .19, .15], C),
             limb("leg_m", [(1.0, 2.9, .4), (3.2, 3.5, .5), (4.2, 1.3, .3), (5.4, .16, .5)], [.36, .27, .19, .15], C),
             limb("leg_h", [(.9, 2.9, -.7), (2.7, 3.4, -2.5), (3.4, 1.4, -3.9), (4.3, .16, -5.2)], [.38, .28, .19, .15], C)]
    wings = [both("wings", [wing("w", W, V, (2.0, 6.05, -3.1), (-7, 154, 9), 2.9, 7.6)])]
    eyes = [both("eyes", [B("eye", (1.22, 4.45, 3.3), (1.35, 2.0, 1.8), E)])]
    return done("Fruit fly 3 mm: tan body with banded abdomen, big red eyes, two clear wings held back", .0003, {"horn": body, "silk": wings, "obsidian": eyes}, (0, 5.2, 3.0), 2.9, ("kitchen", "garden"))

@piece("horsefly")
def horsefly():
    # real: 20 mm body
    C, D, P_, W, V, G, S_ = "#77736a", "#46423b", "#b3ad94", "#b9b9b2", "#4d4436", "#4f9a6a", "#7c2f3c"
    body = [B("thorax", (0, 4.3, .4), (4.3, 3.9, 4.6), C), B("scutellum", (0, 5.35, -1.6), (2.6, 1.4, 1.8), C, .3),
            B("head", (0, 4.2, 3.0), (3.6, 3.0, 1.9), D, .1), seg("beak", (0, 3.0, 3.4), (0, 1.5, 4.1), .55, .18, D, .2)]
    for i, (z, y, w, col) in enumerate([(-2.1, 4.0, 4.3, C), (-3.0, 3.85, 4.5, P_), (-3.5, 3.82, 4.4, D), (-4.4, 3.7, 3.9, P_), (-4.9, 3.65, 3.6, D), (-5.8, 3.55, 2.6, P_), (-6.3, 3.5, 1.9, D)]):
        body.append(B(f"ring{i}", (0, y, z), (w, w*.72, 1.4), col, .05))
    body += [patch(f"stripe{i}", (0, 4.3, .4), (4.3, 3.9, 4.6), [box("s", R((x, 6.2, .2)), [.36, 2.2, 3.6], P_)], P_, .05) for i, x in enumerate((-.85, 0, .85))]
    body.append(both("feelers", [seg("stub", (.35, 4.9, 3.8), (.7, 5.0, 4.7), .3, .24, D), seg("tip", (.7, 5.0, 4.7), (1.1, 4.6, 5.4), .2, .13, D)]))
    body += [limb("leg_f", [(1.1, 3.0, 1.8), (2.8, 3.4, 3.1), (3.5, 1.3, 4.0), (4.5, .2, 5.0)], [.48, .36, .25, .2], D),
             limb("leg_m", [(1.3, 2.9, .4), (4.0, 3.6, .3), (5.0, 1.4, 0), (6.4, .2, -.1)], [.48, .36, .25, .2], D),
             limb("leg_h", [(1.1, 2.9, -.8), (3.4, 3.5, -2.9), (4.1, 1.5, -4.4), (5.3, .2, -5.8)], [.5, .38, .25, .2], D)]
    wings = [both("wings", [wing("w", W, V, (2.7, 6.45, -3.3), (-6, 150, 11), 3.5, 8.6, .2)])]
    E, ED = (1.4, 4.55, 3.25), (2.05, 2.5, 2.05)
    eyes = [both("eyes", [B("eye", E, ED, G), patch("band", E, ED, [box("s", [1.4, 4.85, 3.3], [3, .42, 3], S_, rotate=[0, 0, -14])], S_),
                         patch("band2", E, ED, [box("s", [1.4, 3.95, 3.3], [3, .3, 3], S_, rotate=[0, 0, -14])], S_)])]
    return done("Horsefly 2 cm: stout grey striped body, very large green banded eyes, veined wings held in a V", .0017, {"horn": body, "silk": wings, "obsidian": eyes}, (0, 5.6, 3.0), 3.9, ("farm", "forest"))

@piece("mayfly")
def mayfly():
    # real: body 18 mm, with tails about 30 mm
    C, D, L, W, V = "#b59f62", "#7a6638", "#d8c98e", "#c9cdd0", "#6f6a58"
    body = [B("thorax", (0, 3.6, 1.0), (1.9, 2.1, 3.0), C), B("hump", (0, 4.3, .8), (1.3, 1.2, 1.8), D, .3), B("head", (0, 3.7, 2.9), (1.6, 1.4, 1.3), C, .2)]
    pts = [(3.55, -.3), (3.45, -1.05), (3.4, -1.8), (3.45, -2.55), (3.6, -3.3), (3.85, -4.0), (4.2, -4.65), (4.6, -5.25), (5.05, -5.8)]
    for i, (y, z) in enumerate(pts):
        w = 1.4-i*.09
        body.append(B(f"ring{i}", (0, y, z), (w, w, 1.15), L if i % 2 else C, .05))
        body.append(B(f"band{i}", (0, y+.06+.02*i, z-.36), (w*.98, w*.98, .34), D, .02))
    body += [seg("tail_mid", (0, 5.0, -5.8), (0, 8.0, -10.2), .14, .1, D), both("tails", [spl("tail", [[.2, 5.0, -5.8, .15], [1.1, 6.2, -8.2, .12], [2.6, 7.0, -10.0, .1]], D, .02)]),
             both("feelers", [seg("f", (.35, 4.2, 3.3), (1.2, 5.4, 4.6), .14, .1, D)]),
             limb("leg_f", [(.5, 3.0, 2.0), (1.8, 3.4, 3.4), (2.8, 1.4, 4.8), (3.8, .14, 6.2)], [.28, .2, .14, .13], L),
             limb("leg_m", [(.6, 2.9, 1.0), (2.4, 3.2, .9), (3.2, 1.2, 1.0), (4.2, .14, 1.5)], [.28, .2, .14, .13], L),
             limb("leg_h", [(.5, 2.9, .2), (2.0, 3.0, -1.4), (2.7, 1.2, -2.2), (3.6, .14, -3.1)], [.28, .2, .14, .13], L)]
    # tall wings: flat in the y-z plane, leaning a little apart and back
    def up_wing(n, at, rot_, h, l):
        kids = [B("blade", (0, 0, 0), (.26, h, l), W)]
        for i, v in enumerate((-.25, .02, .28)):
            kids.append(both(f"vein{i}", [spl("v", [[.08, -h*.47, v*l*.08, .12], [.11, -h*.05, v*l*.7, .09], [.08, h*.34, v*l*.85, .08]], V, .02)]))
        return grp(n, kids, at=R(at), rotate=list(rot_))
    wings = [both("wings", [up_wing("fore", (1.05, 8.0, -.6), (-22, 0, -11), 8.6, 3.2), up_wing("hind", (.95, 5.4, -.8), (-48, 0, -22), 3.6, 1.8)])]
    eyes = [both("eyes", [B("eye", (.68, 4.0, 3.05), (.85, .95, .9), "#3a3324")])]
    return done("Mayfly 3 cm with tails: slender ringed body rising at the back, upright veined wings, three long tails", .0017, {"horn": body, "silk": wings, "obsidian": eyes}, (0, 4.4, 2.9), 1.6, ("forest", "garden"))

# ------------------------------------------------------------------ parasites
@piece("flea")
def flea():
    # real: 2.5 mm, flattened from the sides
    C, D, L = "#96461f", "#5e2a14", "#cb7a2c"
    body = [B("thorax", (0, 4.2, .9), (2.5, 3.9, 3.4), C), B("head", (0, 3.8, 3.3), (1.9, 2.8, 2.7), C, .25),
            B("snout", (0, 3.0, 4.2), (1.3, 1.6, 1.2), C, .4), B("belly", (0, 3.8, -1.9), (2.4, 3.8, 4.6), C, .2)]
    for i, (z, y, h, w) in enumerate([(0, 4.65, 4.0, 2.75), (-.85, 4.75, 4.45, 3.0), (-1.7, 4.75, 4.65, 3.15), (-2.55, 4.7, 4.55, 3.1), (-3.4, 4.6, 4.15, 2.85), (-4.15, 4.5, 3.5, 2.4), (-4.8, 4.45, 2.6, 1.7)]):
        body.append(B(f"plate{i}", (0, y, z), (w, h, 1.35), D if i % 2 else C, .04))
    body += [both("comb", [seg("tooth", (.7, 3.0-.02*i, 4.3-i*.4), (.75, 2.2, 4.15-i*.4), .17, .12, D) for i in range(4)]),
             both("feeler", [seg("f", (.85, 4.3, 3.3), (1.1, 3.6, 2.6), .22, .2, D)]),
             seg("beak", (0, 2.6, 4.3), (0, 1.3, 4.6), .25, .15, D, .2),
             limb("leg_f", [(.6, 2.8, 2.4), (1.5, 1.6, 2.7), (1.7, 1.5, 3.9), (2.2, .2, 4.6)], [.55, .42, .27, .19], L),
             limb("leg_m", [(.7, 2.7, .9), (1.8, 1.7, .2), (2.1, 1.4, 1.2), (2.7, .2, 1.5)], [.6, .45, .27, .19], L),
             limb("leg_h", [(.8, 3.0, -.3), (1.7, 2.0, 1.0), (2.2, 4.1, -2.7), (2.5, 1.7, -3.6), (3.1, .2, -4.9)], [.75, .62, .45, .28, .19], L)]
    eyes = [both("eyes", [B("eye", (.86, 4.2, 3.75), .65, "#1b0f0a")])]
    return done("Flea 2.5 mm: narrow tall brown body in plates, small head with a comb, long folded jumping legs", .00025, {"horn": body, "obsidian": eyes}, (0, 4.7, 3.4), 1.9, ("home", "farm"))

@piece("louse")
def louse():
    # real: 3 mm, flattened from above
    C, D, L = "#dcc29a", "#b08c62", "#e9d6b4"
    body = [B("thorax", (0, 2.2, 1.2), (3.0, 1.7, 2.6), C), B("neck", (0, 2.2, 2.5), (1.5, 1.2, 1.4), C, .3), B("head", (0, 2.2, 3.7), (2.0, 1.45, 2.2), C, .25),
            B("core", (0, 2.3, -2.4), (3.3, 1.7, 5.6), C, .3)]
    for i, (z, w) in enumerate([(-.4, 3.2), (-1.3, 4.0), (-2.2, 4.45), (-3.1, 4.4), (-4.0, 3.8), (-4.8, 2.8)]):
        body.append(B(f"ring{i}", (0, 2.3, z), (w, 1.85, 1.3), L if i % 2 else C, .03))
        body.append(both(f"lobe{i}", [B("knob", (w*.47, 2.2, z-.15), (.8, .75, .9), C, .08), B("pore", (w*.33, 3.0, z), (.34, .3, .34), D, .03)]))
    body += [B(f"back{i}", (0, 3.08-.02*i, z), (1.5, .35, .42), D, .05) for i, z in enumerate((-1.3, -2.2, -3.1))]
    body.append(both("feelers", [limb("f", [(.75, 2.3, 4.3), (1.6, 2.2, 4.8), (2.3, 1.7, 5.0)], [.3, .26, .22], C, mirror=None, knob=1.2)]))
    for i, pts in enumerate([[(1.0, 2.0, 1.9), (2.8, 2.3, 2.7), (3.8, 1.0, 3.4), (3.8, .26, 4.4), (2.9, .24, 4.7)],
                             [(1.2, 2.0, 1.1), (3.3, 2.3, 1.1), (4.5, 1.0, 1.0), (5.0, .26, 1.9), (4.3, .24, 2.4)],
                             [(1.1, 2.0, .2), (3.0, 2.3, -.9), (4.2, 1.0, -1.7), (5.0, .26, -1.3), (4.6, .24, -.5)]]):
        body.append(limb(f"leg{i}", pts, [.55, .48, .4, .26, .16], C, cols=[C, L, C, D], knob=1.08))
    eyes = [both("eyes", [B("eye", (.87, 2.5, 3.8), .5, "#3a2a1c")])]
    return done("Louse 3 mm: pale flat body, small head, scalloped oval abdomen, six short hooked legs", .0003, {"horn": body, "obsidian": eyes}, (0, 2.9, 3.7), 2.0, ("home",))

@piece("bed_bug")
def bed_bug():
    # real: 5 mm, flat and oval
    C, D, L, H = "#9a4524", "#56230f", "#b86a30", "#7d3319"
    body = [B("core", (0, 2.0, -2.0), (4.6, 1.6, 5.4), H)]
    for i, (z, w, h) in enumerate([(-.2, 5.0, 1.8), (-.95, 6.0, 2.05), (-1.75, 6.55, 2.2), (-2.55, 6.6, 2.2), (-3.35, 6.1, 2.05), (-4.1, 5.0, 1.8), (-4.75, 3.4, 1.4)]):
        body.append(B(f"ring{i}", (0, 2.05, z), (w, h, 1.3), D if i % 2 else C, .02))
    body += [B("thorax", (0, 1.95, 1.0), (3.4, 1.6, 2.2), C, .2), both("collar", [B("flange", (1.45, 1.95, 1.3), (1.7, .7, 1.8), H, .2)]),
             B("shield", (0, 2.6, .5), (1.7, .7, 1.6), D, .15),
             B("head", (0, 1.85, 2.7), (1.75, 1.3, 1.9), H, .2), seg("snout", (0, 1.7, 3.2), (0, 1.1, 4.1), .55, .32, C, .25),
             limb("feeler", [(.6, 2.2, 3.3), (1.8, 2.6, 4.2), (2.9, 1.9, 5.0), (3.9, 1.2, 5.3)], [.23, .2, .15, .13], L),
             limb("leg_f", [(1.0, 1.5, 1.4), (2.8, 2.2, 2.5), (3.4, .9, 3.2), (4.2, .18, 4.1)], [.38, .3, .21, .17], L),
             limb("leg_m", [(1.2, 1.5, .2), (3.9, 2.3, .2), (4.7, .9, -.2), (5.8, .18, -.3)], [.38, .3, .21, .17], L),
             limb("leg_h", [(1.1, 1.5, -.8), (3.6, 2.2, -2.8), (4.3, 1.0, -4.0), (5.2, .18, -5.6)], [.4, .3, .21, .17], L)]
    eyes = [both("eyes", [B("eye", (.82, 2.15, 2.85), .55, "#170b07")])]
    return done("Bed bug 5 mm: flat broad oval abdomen in bands, winged collar, small head, thin legs", .0005, {"horn": body, "obsidian": eyes}, (0, 2.6, 2.7), 1.75, ("bedroom", "home"))

@piece("mite")
def mite():
    # real: red velvet mite, 3.5 mm
    C, D, L = "#d8321f", "#a5211a", "#e2503a"
    body = [B("rear", (0, 4.2, -2.0), (6.4, 4.6, 5.6), C), both("shoulder", [B("lobe", (1.3, 4.5, -.6), (3.4, 3.6, 3.8), C, .5)]),
            B("front", (0, 3.6, 1.3), (4.0, 3.0, 3.0), C, .35), B("head", (0, 2.9, 3.1), (1.9, 1.6, 2.0), D, .3),
            grp("furrow", [spl("line", [[-3.0, 5.6, .0, .22], [0, 6.3, -1.2, .22], [3.0, 5.6, .0, .22]], C, .25)], mode="sub", blend=.3),
            limb("palp", [(.55, 2.7, 3.8), (1.0, 2.6, 4.7), (.7, 1.5, 5.1)], [.36, .3, .2], D, knob=1.1)]
    for i, pts in enumerate([[(1.3, 2.9, 2.2), (2.7, 3.4, 3.7), (3.3, 1.9, 4.9), (3.6, .24, 6.2)],
                             [(1.6, 2.9, 1.2), (4.0, 4.0, 1.9), (5.1, 2.0, 2.3), (6.4, .24, 3.0)],
                             [(1.8, 2.9, -.2), (4.6, 3.9, -1.2), (5.7, 1.9, -1.7), (6.9, .24, -2.0)],
                             [(1.6, 2.9, -1.4), (3.7, 3.8, -3.6), (4.5, 1.9, -4.9), (5.2, .24, -6.4)]]):
        body.append(limb(f"leg{i}", pts, [.55, .44, .34, .23], C, cols=[D, C, L], knob=1.15))
    eyes = [both("eyes", [B("eye", (1.35, 4.3, 2.55), .42, "#2a0806")])]
    return done("Red velvet mite 3.5 mm: plump velvety red body, tiny mouthparts, eight jointed legs", .00027, {"felt": body, "obsidian": eyes}, (0, 3.6, 3.1), 1.9, ("garden", "forest"))

@piece("aphid")
def aphid():
    # real: 3 mm, pear-shaped
    C, D, L, Y = "#9cc83e", "#78a42c", "#bedc62", "#8fae38"
    body = [B("rump", (0, 4.6, -1.7), (4.8, 4.2, 5.6), C), B("waist", (0, 4.0, .9), (3.0, 2.7, 3.4), C, 1.0),
            B("head", (0, 3.6, 2.9), (2.2, 2.0, 2.0), C, .5), seg("tail", (0, 4.5, -4.2), (0, 4.7, -5.5), .65, .2, D, .4),
            seg("beak", (0, 3.0, 3.3), (0, 1.5, 3.0), .36, .17, Y, .2)]
    body += [patch(f"line{i}", (0, 4.6, -1.7), (4.8, 4.2, 5.6), [box("s", [0, 5.6, z], [6, 4, .2], L)], L, .03) for i, z in enumerate((-3.4, -2.5, -1.6, -.7))]
    body += [both("cornicle", [seg("tube", (1.2, 5.9, -3.0), (2.1, 7.7, -4.4), .34, .2, D, .15)]),
             spl("feeler", [[.55, 4.3, 3.5, .2], [1.5, 6.3, 4.6, .15], [3.4, 7.9, 5.4, .12]], Y, .02, mirror="x"),
             limb("leg_f", [(.8, 3.2, 2.1), (2.5, 3.8, 3.2), (3.3, 1.5, 4.3), (4.2, .15, 5.2)], [.4, .26, .17, .15], Y),
             limb("leg_m", [(1.0, 3.2, .8), (3.8, 4.4, .6), (4.9, 1.7, .5), (6.4, .15, .7)], [.4, .26, .17, .15], Y),
             limb("leg_h", [(1.1, 3.2, -.4), (3.6, 4.6, -2.6), (4.6, 2.0, -4.2), (5.8, .15, -6.0)], [.4, .26, .17, .15], Y)]
    eyes = [both("eyes", [B("eye", (.98, 3.95, 3.3), .65, "#141a0a")])]
    return done("Aphid 3 mm: plump pear-shaped green body, long thin legs and feelers, two tubes on the back", .00028, {"skin": body, "obsidian": eyes}, (0, 4.5, 2.9), 2.2, ("garden",))

@piece("earwig")
def earwig():
    # real: 16 mm with the pincers
    C, D, T, Y, P_ = "#5a2b18", "#341709", "#8d6232", "#cf9a3c", "#7a2e14"
    body = [B("head", (0, 2.1, 4.4), (1.9, 1.35, 1.9), P_), B("neck", (0, 2.0, 3.6), (1.0, .9, 1.0), D, .15), B("shield", (0, 2.2, 2.7), (2.1, 1.3, 1.7), D, .1),
            B("thorax", (0, 1.9, 1.3), (1.9, 1.3, 2.4), C, .2)]
    for i, (z, w) in enumerate([(-.3, 2.0), (-1.05, 2.15), (-1.8, 2.25), (-2.55, 2.25), (-3.3, 2.15), (-4.0, 2.0), (-4.65, 1.7)]):
        body.append(B(f"ring{i}", (0, 1.95+.05*i, z), (w, w*.66, 1.15), D if i % 2 else C, .03))
    body += [both("cover", [B("elytron", (.53, 2.5, 1.05), (1.15, .75, 2.7), T, .03)]),
             both("pincer", [spl("claw", [[.55, 2.25, -4.8, .42], [1.6, 2.6, -6.0, .34], [1.45, 2.9, -7.2, .24], [.3, 3.0, -7.9, .1]], P_, .08),
                             seg("tooth", (1.2, 2.5, -5.7), (.5, 2.5, -6.0), .2, .1, P_)]),
             both("feeler", [spl("f", [[.5, 2.5, 5.0, .17], [1.8, 3.1, 6.4, .14], [3.4, 2.3, 7.4, .12]], T, .03)] + [B(f"bead{i}", p, .42, T, .03) for i, p in enumerate([(1.0, 2.8, 5.55), (1.8, 3.1, 6.4), (2.6, 2.8, 6.95)])]),
             both("jaw", [seg("j", (.4, 1.7, 5.1), (.2, 1.3, 5.8), .28, .14, D)]),
             limb("leg_f", [(.6, 1.5, 2.5), (1.9, 2.3, 3.2), (2.4, .9, 3.9), (3.0, .17, 4.8)], [.36, .27, .2, .16], Y),
             limb("leg_m", [(.7, 1.5, 1.3), (2.6, 2.3, 1.0), (3.2, .9, .6), (4.2, .17, .6)], [.36, .27, .2, .16], Y),
             limb("leg_h", [(.7, 1.5, .2), (2.3, 2.4, -1.4), (2.9, 1.0, -2.6), (3.7, .17, -3.9)], [.38, .29, .2, .16], Y)]
    eyes = [both("eyes", [B("eye", (.85, 2.35, 4.6), .55, "#120804")])]
    return done("Earwig 16 mm: long flat brown body, short leathery wing covers, curved pincers, yellow legs", .00108, {"horn": body, "obsidian": eyes}, (0, 2.7, 4.4), 1.9, ("garden", "forest"))

# ------------------------------------------------------------------ many legs
def wig(z, amp, per, ph=0):
    "a gently winding spine: sideways place and unit heading at z"
    k = 2*math.pi/per; x = amp*math.sin(k*z+ph); dx = amp*k*math.cos(k*z+ph); l = math.hypot(dx, 1)
    return x, (dx/l, 1/l)
def out(x, z, h, side, along, y):
    "a point `side` out to the right and `along` forward of the spine point"
    return (x+h[1]*side+h[0]*along, y, z-h[0]*side+h[1]*along)
def yaw(h): return [0, round(math.degrees(math.atan2(h[0], h[1])), 2), 0]

@piece("centipede")
def centipede():
    # real: 9 cm
    C, D, Y, O = "#8e3a1c", "#6a2812", "#d49a3e", "#a5481f"
    body = []; legs = []; n = 19; step = .86
    for i in range(n):
        z = 7.6-i*step; x, h = wig(z, 1.1, 13.0, .6)
        w = 1.75*(1 if 1 < i < 15 else .9 if i < 17 else .75)
        body.append(B(f"ring{i}", (x, 1.15, z), (w, .95, 1.22), D if i % 2 else C, .02, rotate=yaw(h)))
        back = -.15-.75*(i/n)**1.5
        for s in (1, -1):
            knee = out(x, z, h, s*1.6, back*.5, 1.45); foot = out(x, z, h, s*(2.25+.25*(i % 2)), back*1.5, .17)
            legs += [seg(f"thigh{i}{s}", out(x, z, h, s*.6, 0, 1.05), knee, .24, .2, Y), seg(f"shin{i}{s}", knee, foot, .2, .11, Y)]
    hz = 8.55; x, h = wig(hz, 1.1, 13.0, .6)
    body.append(B("head", out(x, hz, h, 0, 0, 1.25), (1.95, 1.15, 1.8), O, .05, rotate=yaw(h)))
    tz = 7.6-(n-1)*step; tx, th = wig(tz, 1.1, 13.0, .6)
    eyes = []
    for s in (1, -1):
        body += [spl(f"feeler{s}", [[*out(x, hz, h, s*.55, .7, 1.3), .2], [*out(x, hz, h, s*1.6, 2.1, 1.6), .15], [*out(x, hz, h, s*2.9, 2.6, .7), .11]], O, .03),
                 spl(f"fang{s}", [[*out(x, hz, h, s*.75, -.1, .9), .3], [*out(x, hz, h, s*1.15, .8, .7), .22], [*out(x, hz, h, s*.35, 1.3, .65), .1]], D, .05),
                 spl(f"tail{s}", [[*out(tx, tz, th, s*.4, -.3, 1.15), .26], [*out(tx, tz, th, s*1.1, -1.8, 1.2), .19], [*out(tx, tz, th, s*1.5, -3.2, .15), .12]], O, .03)]
        eyes.append(B(f"eye{s}", out(x, hz, h, s*.72, .35, 1.6), .38, "#1a0a05"))
    return done("Centipede 9 cm: flat winding body of 19 plates, one pair of yellow legs on each, long feelers and tail legs", .0042, {"horn": body+legs, "obsidian": eyes}, out(x, hz, h, 0, 0, 1.8), 1.95)

@piece("millipede")
def millipede():
    # real: 7 cm
    C, D, L = "#6e5244", "#48342b", "#ac5134"
    body = []; legs = []; n = 30; step = .46
    for i in range(n):
        z = 7.0-i*step; x, h = wig(z, .8, 15.0, 2.2)
        w = 2.2*(1 if 1 < i < 24 else .93 if i < 2 else 1-(i-23)*.08)
        y = .65+w/2
        body.append(B(f"ring{i}", (x, y, z), (w, w, .78), D if i % 2 else C, .02, rotate=yaw(h)))
        fwd = .22*math.sin(i*.9)
        for s in (1, -1):
            knee = out(x, z, h, s*w*.56, fwd*.5, .72)
            legs += [seg(f"a{i}{s}", out(x, z, h, s*w*.22, 0, .95), knee, .17, .15, L), seg(f"b{i}{s}", knee, out(x, z, h, s*(w*.56+.22), fwd, .13), .15, .12, L)]
    hz = 7.5; x, h = wig(hz, .8, 15.0, 2.2)
    body.append(B("head", out(x, hz, h, 0, 0, 1.6), (2.0, 1.85, 1.35), D, .04, rotate=yaw(h)))
    eyes = []
    for s in (1, -1):
        body.append(spl(f"feeler{s}", [[*out(x, hz, h, s*.55, .5, 1.6), .2], [*out(x, hz, h, s*1.2, 1.4, 1.5), .17], [*out(x, hz, h, s*1.6, 1.8, .2), .14]], L, .03))
        eyes.append(B(f"eye{s}", out(x, hz, h, s*.82, .32, 2.0), .42, "#0d0807"))
    return done("Millipede 7 cm: long round body of dark glossy rings, very many short red legs, short feelers", .0043, {"horn": body+legs, "obsidian": eyes}, out(x, hz, h, 0, 0, 2.4), 2.0)

@piece("pill_bug")
def pill_bug():
    # real: woodlouse, 15 mm
    C, D, L = "#6c6570", "#4c4751", "#958c98"
    def plate(i, z, w, h, z0, z1, c):
        dome = lambda n, gw, col, **k: B(n, (0, .9, z), (w+gw, 2*h+gw, 5.2), col, **k)
        return grp(f"plate{i}", [dome("dome", 0, c), box("cut", R((0, 4.4, (z0+z1)/2)), R((12, 7.6, z1-z0)), c, mode="intersect", blend=.12)])
    body = [B("under", (0, 1.7, -.2), (4.6, 2.2, 8.4), D)]
    zs = [2.45, 1.45, .45, -.55, -1.55, -2.55, -3.45]; ws = [5.8, 6.4, 6.7, 6.8, 6.6, 6.1, 5.3]; hs = [3.2, 3.6, 3.85, 3.9, 3.75, 3.4, 2.85]
    for i, (z, w, h) in enumerate(zip(zs, ws, hs)):
        body.append(plate(i, z, w, h, z-.55, z+.55, C))
        body.append(plate(f"rim{i}", z, w+.22, h+.08, z-.58, z-.34, L))
    body += [B("tail", (0, 1.7, -4.3), (3.9, 3.0, 2.2), C, .05), B("head", (0, 2.0, 3.75), (4.0, 2.7, 2.2), D, .1), B("brow", (0, 2.75, 3.55), (3.6, 1.7, 1.9), C, .2)]
    for i, z in enumerate(zs):
        body.append(limb(f"leg{i}", [(1.7, 1.5, z), (3.3, 1.35, z+.1), (3.9, .2, z+(3-i)*.12)], [.4, .3, .18], D))
    body.append(limb("feeler", [(.9, 1.9, 4.5), (2.2, 2.2, 5.6), (3.6, 1.4, 5.9), (4.5, .3, 6.4)], [.3, .25, .2, .15], L, knob=1.15))
    eyes = [both("eyes", [B("eye", (1.55, 2.5, 4.45), .6, "#0e0c0f")])]
    return done("Pill bug 15 mm: high grey dome of overlapping plates, small head, seven pairs of short legs", .0014, {"horn": body, "obsidian": eyes}, (0, 3.2, 3.8), 4.0, ("garden", "forest"))

# ------------------------------------------------------------------ grubs
@piece("silkworm")
def silkworm():
    # real: 6 cm
    C, L, D, H, G = "#ece5cd", "#f4efdd", "#4b463c", "#8d8470", "#d6c9a4"
    body = []; dots = []
    zs = [3.9, 3.0, 2.1, 1.15, .15, -.85, -1.85, -2.85, -3.8, -4.65]
    ws = [2.35, 2.75, 2.8, 2.6, 2.55, 2.65, 2.65, 2.6, 2.35, 1.9]
    ys = [2.15, 2.25, 2.2, 1.9, 1.8, 1.85, 1.85, 1.85, 1.85, 1.6]
    for i, (z, w, y) in enumerate(zip(zs, ws, ys)):
        body.append(B(f"ring{i}", (0, y, z), (w, w*.95, 1.5), L if i % 2 else C, .09))
        if 0 < i < 9: dots.append(B(f"dot{i}", (w*.485, y-.15, z), (.2, .42, .36), D, mirror="x"))
    body += [B("horn_base", (0, 2.5, -4.6), (.8, .8, .8), C, .3), seg("tail_horn", (0, 2.5, -4.6), (0, 3.45, -5.1), .3, .14, H, .15),
             B("head", (0, 1.75, 4.85), (1.65, 1.6, 1.2), H, .05), B("face", (0, 1.55, 5.3), (1.0, .9, .6), D, .15)]
    for i, z in enumerate((3.5, 2.7, 1.9)):
        body.append(limb(f"foot{i}", [(.6, 1.3, z), (1.0, .65, z+.1), (.95, .14, z+.25)], [.34, .22, .13], G))
    for i, z in enumerate((-.4, -1.4, -2.4, -3.4, -4.6)):
        body.append(limb(f"proleg{i}", [(.6, 1.3, z), (.85, .34, z)], [.55, .34], C))
    eyes = [both("eyes", [B("eye", (.55, 2.0, 5.3), .3, "#12100c")])]
    return done("Silkworm 6 cm: plump cream caterpillar in rings, grey head, side spots, small tail horn, stubby feet", .0055, {"skin": body+dots, "obsidian": eyes}, (0, 2.55, 4.85), 1.65, ("farm",))

@piece("maggot")
def maggot():
    # real: 12 mm
    C, L, D = "#e6cf98", "#efdcaa", "#4a2f1c"
    body = []
    zs = [4.3, 3.6, 2.75, 1.85, .9, -.1, -1.1, -2.1, -3.0, -3.8, -4.45]
    ws = [.95, 1.45, 1.95, 2.35, 2.65, 2.85, 2.95, 2.9, 2.75, 2.45, 1.85]
    for i, (z, w) in enumerate(zip(zs, ws)):
        body.append(B(f"ring{i}", (0, w*.46, z), (w, w*.92, 1.4 if i else 1.2), L if i % 2 else C, .11))
    body += [B("tip", (0, .42, 4.85), (.7, .65, .8), C, .25), B("end", (0, .85, -4.9), (1.2, 1.1, .7), C, .2)]
    mouth = [both("hooks", [seg("hook", (.13, .42, 5.1), (.17, .2, 5.55), .17, .1, D)]), both("pores", [B("pore", (.3, 1.0, -5.18), .34, D)])]
    return done("Maggot 12 mm: soft cream grub in rings, pointed head end with two dark hooks, blunt tail", .0012, {"skin": body, "horn": mouth}, (0, 1.0, 4.3), .95, ("farm",))

# ------------------------------------------------------------------ spiders
@piece("tarantula")
def tarantula():
    # real: 13 cm leg span (design unit 1 cm)
    C, D, T, F = "#4d3426", "#241a15", "#c08a52", "#7a5636"
    body = [B("front", (0, 2.6, .9), (3.8, 2.2, 4.0), F), B("cap", (0, 3.2, .7), (2.8, 1.5, 3.0), D, .15),
            B("waist", (0, 2.5, -1.3), (1.4, 1.2, 1.2), D, .2), B("abdomen", (0, 3.3, -3.6), (4.4, 3.5, 5.0), C, .15, rotate=[12, 0, 0]),
            B("crown", (0, 4.3, -3.7), (2.8, 1.8, 3.4), F, .4)]
    body += [patch(f"ray{i}", (0, 3.2, .7), (2.8, 1.5, 3.0), [box("s", [0, 4.0, .4], [.24, 2, 4], T, rotate=[0, a, 0])], T, .06) for i, a in enumerate((-55, 0, 55))]
    body += [both("jaws", [B("chelicera", (.55, 2.3, 2.9), (1.0, 1.3, 1.5), D, .1), seg("fang", (.6, 1.9, 3.4), (.4, .95, 3.3), .28, .12, D)]),
             limb("palp", [(1.0, 2.2, 2.4), (1.7, 3.0, 3.6), (1.9, 1.7, 4.6), (2.0, .42, 5.3)], [.46, .42, .38, .34], D, cols=[D, T, D], knob=1.1)]
    for i, (hip, knee, ankle, foot) in enumerate([((1.2, 2.3, 1.9), (3.0, 4.6, 3.8), (3.9, 2.0, 5.3), (4.6, .42, 6.8)),
                                                   ((1.5, 2.3, 1.1), (4.0, 4.7, 1.8), (5.6, 2.0, 2.4), (6.9, .42, 3.2)),
                                                   ((1.5, 2.3, .2), (4.0, 4.5, -.7), (5.5, 2.0, -1.5), (6.8, .42, -2.3)),
                                                   ((1.2, 2.3, -.6), (3.0, 4.5, -2.8), (3.9, 2.2, -4.7), (4.8, .42, -6.8))]):
        lerp = lambda a, b, t: tuple(a[k]+(b[k]-a[k])*t for k in range(3))
        pts = [hip, lerp(hip, knee, .75), knee, lerp(knee, ankle, .3), lerp(knee, ankle, .8), ankle, lerp(ankle, foot, .35), foot]
        body.append(limb(f"leg{i}", pts, [.55, .52, .54, .46, .42, .45, .38, .4], D, cols=[F, T, D, C, T, D, C]))
    eyes = [both("eyes", [B("eye", (.3, 3.45, 2.45), .34, "#080605"), B("eye2", (.75, 3.2, 2.45), .26, "#080605")])]
    return done("Tarantula 13 cm across: heavy brown spider, eight thick legs banded tan and black, two palps, dark fangs", .01, {"fur": body, "obsidian": eyes}, (0, 3.7, 1.8), 3.0, ("forest", "desert"))

@piece("black_widow")
def black_widow():
    # real: 35 mm leg span, body 12 mm (design: span about 16)
    C, D, Re = "#39353f", "#2b2830", "#dd3024"
    A_, AD = (0, 5.4, -3.0), (5.4, 5.2, 5.8)
    body = [B("abdomen", A_, AD, C), B("waist", (0, 3.9, -.3), (1.2, 1.1, 1.6), D, .2), B("front", (0, 3.5, 1.3), (2.8, 2.0, 3.0), D, .2), B("face", (0, 3.4, 2.6), (1.7, 1.5, 1.3), C, .2),
            patch("spot_top", A_, AD, [B("o", (0, 8.1, -2.6), (1.7, 2.4, 2.8), Re)], Re, .06),
            patch("spot_rear", A_, AD, [B("o", (0, 6.3, -5.9), (1.4, 2.2, 1.8), Re)], Re, .06),
            both("jaws", [seg("fang", (.4, 3.0, 2.9), (.3, 1.9, 3.4), .38, .17, D)]),
            limb("palp", [(.8, 3.2, 2.5), (1.5, 3.4, 3.8), (1.7, 1.9, 4.5)], [.3, .24, .24], C, knob=1.15)]
    for i, pts in enumerate([[(.9, 3.3, 2.1), (2.9, 6.0, 4.1), (4.2, 3.2, 5.8), (5.6, .18, 7.6)],
                             [(1.1, 3.3, 1.5), (4.2, 5.6, 2.2), (5.8, 2.6, 3.2), (7.6, .18, 4.0)],
                             [(1.1, 3.3, .8), (4.0, 5.0, -.6), (5.4, 2.4, -1.4), (6.8, .18, -2.0)],
                             [(.9, 3.3, .3), (3.8, 6.6, -1.6), (5.3, 3.4, -4.6), (6.4, .18, -7.6)]]):
        body.append(limb(f"leg{i}", pts, [.4, .28, .22, .17], C, knob=1.15))
    eyes = [both("eyes", [B("eye", (.36, 3.95, 3.02), .36, "#5a5560")])]
    return done("Black widow 35 mm across: glossy black round abdomen with red marks, long thin legs", .0022, {"horn": body, "obsidian": eyes}, (0, 4.3, 1.9), 2.8, ("home", "desert"))

run(__file__)
