"""Celtic weapons, axes and jewellery.  python tools/designs/ce02.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
IRON, IRON_L, IRON_D, STEEL = "#565a5f", "#6e737a", "#3b3e42", "#9a9fa5"
BRZ, BRZ_L, BRZ_D = "#8a6d3a", "#a5884c", "#5e4a27"
GOLD, GOLD_L, GOLD_D = "#c39a3c", "#dcb75a", "#8c6b24"
WOOD, WOOD_D, LEA, LEA_D = "#7a4a2c", "#4a2f20", "#6d3f26", "#4a2a1a"

def tags(is_, aka, mount, layers, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k, "layers": {a: {"material": b} for a, b in layers.items()}}

def cut(n, p, q, side, c, B=1.0, D=1.0):
    """Cutter removing everything on the side of the line p -> q (x, y) where the point `side` lies."""
    dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
    if (side[0]-p[0])*nx+(side[1]-p[1])*ny < 0: nx, ny = -nx, -ny
    return box(n, [(p[0]+q[0])/2+nx*B/2, (p[1]+q[1])/2+ny*B/2, 0], [B, B, D], c, rotate=[0, 0, math.degrees(math.atan2(ny, nx))], mode="sub")

def bevel(n, p, q, out, z0, deg, c, B=.06, ext=.016):
    """Cutter whose face passes through the outline edge p -> q at z = z0 and leans in by deg towards +z."""
    dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
    if (out[0]-p[0])*nx+(out[1]-p[1])*ny < 0: nx, ny = -nx, -ny
    a = math.radians(deg)
    return grp(n, [box("face", [0, B/2*math.sin(a), z0+B/2*math.cos(a)], [l+ext, B, B], c, rotate=[-deg, 0, 0])],
               at=[(p[0]+q[0])/2, (p[1]+q[1])/2, 0], rotate=[0, 0, math.degrees(math.atan2(ny, nx))-90], mode="sub")

def blade(n, pieces, th, deg, c, cb, e=.0022):
    """Double-edged blade, mirrored in x and z. pieces: convex outline runs [(x, y)...] with x >= 0, bottom to top."""
    out = []
    for j, pts in enumerate(pieces):
        ya, yb = pts[0][1], pts[-1][1]; w = max(p[0] for p in pts)
        kids = [box("bar", [w/2+.005, (ya+yb)/2, th/4], [w+.01, yb-ya, th/2], c)]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            far = (1, (p[1]+q[1])/2-(q[0]-p[0])*.0)
            kids.append(cut(f"out{i}", p, q, far, c))
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            kids.append(bevel(f"bev{i}", p, q, (1, (p[1]+q[1])/2), e, deg, cb))
        out.append(grp(f"{n}{j}", kids, mirror="xz"))
    return out

def V(n, prof, c, **k):
    return lathe(n, [0, 0, 0], prof, c, **k)

# ---------------------------------------------------------------- spear heads
def spearhead_iron():
    pts_low = [(.011, .138), (.056, .194), (.031, .272)]
    pts_up = [(.031, .272), (.028, .340), (0, .452)]
    bl = blade("Blade", [pts_low, pts_up], .020, 19, IRON_L, STEEL)
    mid = [V("midrib", [[.0145, .12], [.0138, .19], [.0105, .29], [.0062, .38], [0, .445]], IRON_L)]
    sock = [V("socket", [[.031, .004], [.0285, .03], [.0235, .075], [.0178, .125], [.0148, .165]], IRON),
            cyl("mouth_ring", [0, .011, 0], .0345, .022, IRON_L, round=.25),
            cyl("collar", [0, .106, 0], .0272, .016, IRON_L, round=.5),
            cyl("collar_thin", [0, .124, 0], .0232, .008, IRON, round=.4),
            grp("band_groove", [cyl("o", [0, .034, 0], .05, .006, IRON_D), cyl("i", [0, .034, 0], .0262, .1, IRON_D, mode="sub")], mode="sub"),
            cyl("bore", [0, 0, 0], .0235, .09, IRON_D, mode="sub"),
            cyl("rivet", [0, .058, .0255], .008, .010, STEEL, axis="z", round=.4, mirror="z")]
    about = ("Mass: long waisted iron blade on a tapering socket. Cut: barbed shoulders and waist from straight cuts, diamond bevels on both faces, hollow socket mouth, one band groove. "
             "Added: midrib, mouth ring, two collars, rivet. Symmetry: blade mirrored in x and z, socket a lathe. Stands point up.")
    t = tags("spearhead", ["spear point", "iron spearhead", "lance head", "spear tip"], "held", {"Iron": "iron"}, setting=["battlefield"])
    return about, t, [L("Iron", sock + bl + mid, .4, 1)]

def spearhead_bronze():
    pts = [(.012, .150), (.046, .166), (.068, .196), (.076, .232), (.071, .272), (.055, .322), (.033, .378), (.014, .426), (0, .462)]
    bl = blade("Leaf", [pts], .022, 17, BRZ, BRZ_L)
    mid = [V("midrib", [[.019, .12], [.0175, .22], [.0125, .32], [.0070, .39], [0, .455]], BRZ_L)]
    sock = [V("socket", [[.030, .004], [.027, .045], [.022, .10], [.0195, .165]], BRZ),
            cyl("mouth_ring", [0, .012, 0], .0345, .024, BRZ_L, round=.3),
            cyl("lip_bead", [0, .034, 0], .031, .008, BRZ_L, round=.5),
            cyl("collar", [0, .128, 0], .0255, .010, BRZ_L, round=.5, repeat=lin(1, 2, 1, 0, .016, 0)),
            grp("loop", [cyl("o", [.033, .074, 0], .019, .014, BRZ_L, axis="z", round=.25), cyl("i", [.035, .074, 0], .0085, .1, BRZ_D, axis="z", mode="sub")], mirror="x"),
            cyl("boss", [0, .056, .024], .014, .010, BRZ_L, axis="z", round=.3, mirror="z"),
            cyl("boss_eye", [0, .056, .030], .006, .008, BRZ_D, axis="z", round=.5, mirror="z"),
            cyl("bore", [0, 0, 0], .0235, .09, BRZ_D, mode="sub")]
    about = ("Mass: broad curved leaf blade on a socket with two side loops (Bronze Age looped spearhead). Cut: leaf outline, diamond bevels, hollow mouth, loop eyes. "
             "Added: swelling midrib, mouth ring, collars, round bosses. Symmetry: mirrored in x and z. Stands point up.")
    t = tags("spearhead", ["spear point", "bronze spearhead", "leaf spearhead", "lance head"], "held", {"Bronze": "bronze"}, setting=["battlefield"])
    return about, t, [L("Bronze", sock + bl + mid, .35, 1)]

# ---------------------------------------------------------------- shield
def shield_oval():
    a, b, cy = .39, .625, .625
    def oval(n, ra, rb, z, th, c, **k):
        return S("cylinder", n, [0, cy, z], [2*ra, th, 2*rb], c, axis="z", **k)
    board = [oval("board", a-.01, b-.01, 0, .045, WOOD),
             box("plank_joint", [0, cy, .0235], [.008, 1.4, .016], WOOD_D, mode="sub", repeat=lin(6, 1, 1, .118, 0, 0), mirror="z")]
    # grain tone: two alternate planks set a little back and darker
    board += [box("dark_plank", [.059, cy, .0245], [.108, 1.4, .008], "#6b3f25", mode="sub", mirror="x"),
              box("dark_plank_o", [.295, cy, .0245], [.108, 1.4, .008], "#6b3f25", mode="sub", mirror="x")]
    rim = [grp("Rim", [oval("o", a, b, 0, .068, BRZ, round=.2), oval("i", a-.042, b-.042, 0, .2, BRZ_D, mode="sub")])]
    def rivets():
        out = []
        for i, t in enumerate([10, 32, 52, 70, 90]):
            x, y = (a-.021)*math.cos(math.radians(t)), (b-.021)*math.sin(math.radians(t))
            if t == 90: x = 0
            out.append(ball(f"rim_rivet{i}", [x, cy+y, .034], [.024, .024, .018], BRZ_L, mirror="x"))
            out.append(ball(f"rim_rivet_low{i}", [x, cy-y, .034], [.024, .024, .018], BRZ_L, mirror="x"))
        return out
    spine = [V("spindle", [[0, -.592], [.012, -.54], [.016, -.36], [.022, -.25], [.032, -.17], [.048, -.10], [.052, 0], [.048, .10], [.032, .17], [.022, .25], [.016, .36], [.012, .54], [0, .592]], BRZ_L)]
    spine[0]["at"] = [0, cy, .022]
    fit = [box("cross_strap", [0, cy, .025], [2*a-.05, .042, .014], BRZ, round=.2),
           cyl("flange", [0, cy, .028], .155, .022, BRZ, axis="z", round=.25),
           grp("flange_groove", [cyl("o", [0, cy, .040], .132, .012, BRZ_D, axis="z"), cyl("i", [0, cy, .040], .121, .1, BRZ_D, axis="z", mode="sub")], mode="sub"),
           *spine,
           ball("dome", [0, cy, .040], [.215, .215, .165], "#b89a5a"),
           grp("dome_ring", [cyl("o", [0, cy, .046], .113, .022, BRZ_D, axis="z", round=.4), cyl("i", [0, cy, .046], .096, .1, BRZ, axis="z", mode="sub")]),
           grp("boss_rivets", [ball("rivet", [0, 0, 0], .028, BRZ_L, repeat=rad(8, .142, "z"))], at=[0, cy, .040], rotate=[0, 0, 22.5]),
           ball("strap_rivet", [.20, cy, .034], .022, BRZ_L, mirror="x", repeat=lin(2, 1, 1, .09, 0, 0)),
           ball("spine_rivet", [0, cy+.30, .040], .022, BRZ_L), ball("spine_rivet_b", [0, cy-.30, .040], .022, BRZ_L),
           ball("spine_rivet_c", [0, cy+.45, .036], .020, BRZ_L), ball("spine_rivet_d", [0, cy-.45, .036], .020, BRZ_L)]
    back = [box("grip_batten", [0, cy, -.033], [.56, .07, .024], WOOD_D, round=.2),
            grp("handle", [box("post", [.075, 0, -.062], [.028, .04, .05], WOOD_D, mirror="x"), cyl("bar", [0, 0, -.085], .018, .19, WOOD_D, axis="x", round=.3)], at=[0, cy, 0])]
    about = ("Mass: tall oval plank board. Cut: plank joints and alternate planks set back on both faces. Added: bronze rim with rivets, spindle boss (long pointed rib swelling round a dome), "
             "riveted round flange and cross strap, grip on the back. Symmetry: mirrored in x. Stands upright facing +z.")
    t = tags("shield", ["oval shield", "celtic shield", "war shield", "wooden shield"], "held", {"Wood": "oak", "Metal": "bronze"}, setting=["battlefield"])
    return about, t, [L("Wood", board + back, .75), L("Metal", rim + fit + rivets(), .38, 1)]

# ---------------------------------------------------------------- dagger
def taper(n, y0, y1, w0, w1, d, c, round_=0, grow=0):
    """Flat piece between heights y0..y1, half width w0 -> w1, depth d, mirrored in x."""
    wm = max(w0, w1)+.01
    return grp(n, [box("bar", [wm/2, (y0+y1)/2, 0], [wm, y1-y0, d], c, round=round_), cut("side", (w0, y0), (w1, y1), (1, (y0+y1)/2), c)], mirror="x")

def lens(n, y0, y1, w0, w1, d, c):
    """Tapered piece with a pointed-oval cross section (the scabbard)."""
    def flat(z):
        pass
    wm = max(w0, w1)+.01
    R = (w0*w0+(d/2)**2)/d
    kids = [box("bar", [wm/2, (y0+y1)/2, 0], [wm, y1-y0, d], c), cut("side", (w0, y0), (w1, y1), (1, (y0+y1)/2), c),
            cyl("round_face", [0, (y0+y1)/2, R-d/2], R, y1-y0, c, mode="intersect"), cyl("round_back", [0, (y0+y1)/2, -(R-d/2)], R, y1-y0, c, mode="intersect")]
    return grp(n, kids, mirror="x")

def dagger_scabbard():
    wood = [V("grip", [[.021, .036], [.025, .050], [.029, .082], [.025, .114], [.021, .134]], WOOD)]
    wood += [cyl("turn", [0, .060, 0], .0245, .007, WOOD_D, mode="sub", round=.0) if False else
             grp("grip_grooves", [cyl("o", [0, .084, 0], .05, .0065, WOOD_D), cyl("i", [0, .084, 0], .0245, .1, WOOD_D, mode="sub")], mode="sub", repeat=lin(1, 4, 1, 0, .020, 0))]
    metal = [V("pommel", [[.018, 0], [.040, .007], [.047, .019], [.041, .028], [.024, .033], [.020, .042]], BRZ_L),
             cyl("grip_collar_low", [0, .043, 0], .028, .012, BRZ, round=.3),
             cyl("grip_collar_mid", [0, .066, 0], .032, .008, BRZ, round=.5),
             cyl("grip_collar_high", [0, .130, 0], .027, .012, BRZ, round=.3),
             box("guard", [0, .147, 0], [.140, .028, .048], BRZ_L, round=.25),
             # mouth mount of the scabbard
             lens("mouth", .162, .232, .055, .052, .048, BRZ),
             lens("mouth_band_a", .162, .176, .059, .058, .054, BRZ_L),
             lens("mouth_band_b", .220, .232, .056, .055, .052, BRZ_L),
             cyl("mouth_boss", [0, .198, .019], .019, .012, BRZ_L, axis="z", round=.3, mirror="z"),
             cyl("boss_eye", [0, .198, .026], .008, .008, BRZ_D, axis="z", round=.5, mirror="z"),
             grp("hanging_ring", [cyl("o", [.064, .205, 0], .021, .012, BRZ_L, axis="z", round=.3), cyl("i", [.067, .205, 0], .0105, .1, BRZ_D, axis="z", mode="sub")]),
             # chape
             lens("chape", .395, .482, .039, .012, .046, BRZ),
             lens("chape_lip", .390, .404, .0415, .039, .050, BRZ_L),
             box("chape_point_rib", [0, .442, .017], [.008, .07, .010], BRZ_L, round=.2, mirror="z"),
             ball("chape_knob", [0, .490, 0], [.030, .026, .030], BRZ_L)]
    collar = [lens("steel_neck", .158, .166, .030, .030, .022, IRON)]
    leather = [lens("sheath", .164, .405, .051, .034, .038, LEA),
               box("seam_rib", [0, .312, .018], [.007, .158, .006], LEA_D, round=.3, mirror="z")]
    about = ("Mass: flat tapering scabbard of pointed-oval section with the dagger in it. Cut: section from two arcs, grip grooves, ring eye. Added: dished pommel, turned wooden grip with collars, "
             "bar guard, riveted bronze mouth mount with hanging ring, chape with end knob. Symmetry: mirrored in x except the ring. Stands on the pommel, chape up.")
    t = tags("dagger", ["dagger in a sheath", "scabbard", "knife", "sheathed dagger"], "held", {"Wood": "lumber", "Bronze": "bronze", "Leather": "leather"}, setting=["battlefield"])
    return about, t, [L("Wood", wood, .7), L("Bronze", metal, .38, 1), L("Leather", leather, .85)]

# ---------------------------------------------------------------- axes
def circ(p, q, r):
    """Centre and radius of the circle through three points."""
    ax, ay = p; bx, by = q; cx, cy = r
    d = 2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return (ux, uy), math.hypot(ax-ux, ay-uy)

def disc(n, c3, th, col, grow=0, **k):
    (x, y), r = c3
    return cyl(n, [x, y, 0], r+grow, th, col, axis="z", **k)

def spline(n, pts, c):
    return {"name": n, "points": pts, "color": c, "blend": 0, "curvature": .8}

def axe_battle():
    HX = 0.0
    T, H, M = (.215, .835), (.150, .535), (.262, .690)
    nt, nb = (.030, .785), (.030, .690)
    edge_c = circ(T, M, H)
    top = circ(nt, (.118, .790), T)
    beard = circ(nb, (.122, .648), H)
    def plate(n, th, col, band):
        kids = [box("slab", [.17, (T[1]+H[1])/2, 0], [.30, T[1]-H[1], th], col),
                disc("edge_curve", edge_c, .2, col, grow=-.030 if band == "web" else 0, mode="intersect")]
        if band == "edge": kids.append(disc("inner", edge_c, .3, col, grow=-.034, mode="sub"))
        kids += [disc("top_hollow", top, .2, col, mode="sub"), disc("beard", beard, .2, col, mode="sub")]
        return grp(n, kids)
    web = plate("Web", .028, IRON, "web")
    ex, ey = edge_c[0]
    ring_ = lambda n, x, y, ro: grp(n, [cyl("o", [x, y, .0145], ro, .007, IRON_D, axis="z"), cyl("i", [x, y, .0145], ro-.0075, .1, IRON_D, axis="z", mode="sub")], mode="sub", mirror="z")
    web["children"] += [ring_("spiral_o", .150, .706, .034), ring_("spiral_i", .150, .706, .017),
                        grp("edge_line", [disc("o", edge_c, .007, IRON_D, grow=-.046), disc("i", edge_c, .1, IRON_D, grow=-.054, mode="sub"), box("span", [.19, .69, 0], [.16, .17, .1], IRON_D, mode="intersect")], at=[0, 0, .0145], mode="sub", mirror="z")]
    edge = plate("Edge", .018, STEEL, "edge")
    socket = [cyl("sleeve", [HX, .737, 0], .040, .112, IRON, round=.12),
              cyl("rim", [HX, .790, 0], .0435, .014, IRON_L, round=.3),
              cyl("rim_low", [HX, .684, 0], .0435, .014, IRON_L, round=.3),
              box("cheek", [.034, .737, 0], [.040, .094, .040], IRON, round=.15),
              V("spike", [[0, 0], [.012, .024], [.024, .060], [.024, .074]], IRON_L, rotate=[0, 0, -90])]
    socket[-1]["at"] = [-.070, .737, 0]
    haft = [spline("haft", [[0, .815, 0, .024], [0, .735, 0, .030], [-.012, .60, 0, .026], [.018, .44, 0, .025], [.026, .30, 0, .025], [-.002, .17, 0, .026], [-.050, .070, 0, .028], [-.078, .030, 0, .033]], WOOD),
            S("cylinder", "butt", [-.080, .030, 0], [.070, .040, .052], WOOD_D, rotate=[0, 0, -42], round=.4),
            cyl("top_end", [0, .826, 0], .027, .030, WOOD_D, round=.3)]
    about = ("Mass: bearded blade on a broad banded socket, short spike behind, long S-curved haft with a flared butt. Cut: hollow top, deep round beard and convex edge as arcs, three engraved rings. "
             "Steel edge is its own band. Symmetry: none in outline (one-sided), flat both faces alike. Stands head up, edge toward +x.")
    t = tags("axe", ["battle axe", "war axe", "celtic axe", "bearded axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber"}, setting=["battlefield"])
    big = lambda g: [grp("Head", g, at=[0, .737*(1-1.16), 0])] if False else g
    def big(kids, f=1.16):
        def sc(o):
            o = dict(o)
            if "at" in o: o["at"] = [o["at"][0]*f, (o["at"][1])*f, o["at"][2]]
            if "size" in o: o["size"] = [v*f for v in o["size"]]
            if "profile" in o: o["profile"] = [[a*f, b*f] for a, b in o["profile"]]
            if "children" in o: o["children"] = [sc(c) for c in o["children"]]
            return o
        return [grp("Head", [sc(o) for o in kids], at=[0, .737*(1-f), 0])]
    layers = [L("Iron", big([web, *socket]), .45, 1), L("Steel", big([edge]), .3, 1), L("Wood", haft, .75)]
    return about, t, [{**x, "shapes": [grp("Lift", x["shapes"], at=[0, .009, 0])]} for x in layers]

def axe_wood():
    yc = .635
    T, H, M = (.232, .690), (.205, .488), (.258, .590)
    edge_c = circ(T, M, H)
    nt, nb = (.030, .684), (.030, .592)
    top = circ(nt, (.130, .677), T); bot = circ(nb, (.135, .570), H)
    def wedge(n, col, band):
        kids = [box("slab", [.15, (T[1]+H[1])/2, 0], [.29, T[1]-H[1], .076], col),
                disc("edge_curve", edge_c, .2, col, grow=-.035 if band == "web" else 0, mode="intersect")]
        if band == "edge": kids.append(disc("inner", edge_c, .3, col, grow=-.039, mode="sub"))
        kids += [disc("top_hollow", top, .2, col, mode="sub"), disc("bottom_hollow", bot, .2, col, mode="sub")]
        # wedge section: thick at the eye, thin at the edge (seen from above)
        x0, z0, x1, z1 = .02, .038, .275, .004
        dx, dz = x1-x0, z1-z0; l = math.hypot(dx, dz); nx, nz = -dz/l, dx/l
        kids.append(box("taper", [(x0+x1)/2+nx*.05, yc, (z0+z1)/2+nz*.05], [l+.08, .3, .1], col, rotate=[0, math.degrees(math.atan2(-dz, dx)), 0], mode="sub", mirror="z"))
        return grp(n, kids)
    web, edge = wedge("Web", IRON, "web"), wedge("Edge", STEEL, "edge")
    socket = [box("eye_block", [0, yc, 0], [.086, .104, .074], IRON, round=.18),
              box("poll", [-.050, yc, 0], [.030, .078, .062], IRON, round=.12),
              box("lug", [0, yc-.052, 0], [.050, .040, .070], IRON, round=.3)]
    haft = [spline("haft", [[0, .715, 0, .026], [0, .63, 0, .028], [.004, .48, 0, .023], [-.006, .32, 0, .022], [-.016, .18, 0, .023], [-.012, .075, 0, .028], [-.006, .040, 0, .033]], WOOD),
            cyl("butt", [-.006, .024, 0], .036, .048, WOOD_D, round=.45),
            cyl("top_end", [0, .708, 0], .027, .040, WOOD, round=.15)]
    wedge_iron = [box("haft_wedge", [0, .731, 0], [.040, .010, .009], IRON_D)]
    about = ("Mass: heavy narrow felling wedge with a square hammer poll, stout nearly straight haft with a knob. Cut: concave cheeks of the outline, convex edge, wedge section thinning to the edge. "
             "Added: eye band, iron wedge in the haft end. Steel edge is its own band. Symmetry: mirrored in z. Stands head up, edge toward +x.")
    t = tags("axe", ["woodcutter's axe", "felling axe", "hatchet", "wood axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber"}, setting=["camp"])
    return about, t, [L("Iron", [web, *socket, *wedge_iron], .5, 1), L("Steel", [edge], .3, 1), L("Wood", haft, .75)]

# ---------------------------------------------------------------- torc
def torc():
    R, r, cy = .172, .026, .205
    gap = 25   # half angle of the opening at the top
    def pt(a, rr, z=0): return [rr*math.sin(math.radians(a)), cy+rr*math.cos(math.radians(a)), z]
    # two strands wound round the ring: a helix on a torus
    strands = []
    a0, a1 = gap+3, 360-gap-3
    turns_per_deg = 1/34.0
    for k in range(3):
        for half, (s0, s1) in enumerate([(a0, 92), (88, 182), (178, 272), (268, a1)]):
            m = int((s1-s0)/5.6)+1
            pts = []
            for i in range(m+1):
                a = s0+(s1-s0)*i/m; ph = 2*math.pi*(a*turns_per_deg+k/3)
                p = pt(a, R+.0130*math.cos(ph), .0130*math.sin(ph))
                pts.append([round(p[0], 5), round(p[1], 5), round(p[2], 5), .0145])
            strands.append(spline(f"strand{k}_{half}", pts, (GOLD, GOLD_L, GOLD)[k]))
    def terminal(n, a):
        sgn = 1 if a > 0 else -1
        # local +y runs along the ring towards the opening
        return grp(n, [cyl("neck", [0, -.030, 0], .0295, .016, GOLD_L, round=.35),
                       cyl("neck_b", [0, -.014, 0], .027, .016, GOLD_D, round=.2),
                       lathe("cup", [0, .012, 0], [[.028, -.022], [.030, -.008], [.040, .008], [.041, .018], [.034, .023]], GOLD),
                       ball("cap", [0, .030, 0], [.058, .024, .058], GOLD_L)],
                   at=pt(a, R), rotate=[0, 0, 90+a if False else (180-a if False else 0)])
    out = []
    for n, a in (("Terminal_r", gap+4), ("Terminal_l", -(gap+4))):
        g = terminal(n, a)
        # tangent towards the gap: for a>0 it is the direction of decreasing a
        g["rotate"] = [0, 0, (-a+90) if a > 0 else (-a-90)]
        out.append(g)
    bead = [ball("bead", pt(180, R), [.082, .088, .082], GOLD),
            grp("bead_rings", [cyl("ring", [.047, 0, 0], .034, .014, GOLD_L, axis="x", round=.5, mirror="x"),
                               cyl("ring_b", [.060, 0, 0], .030, .010, GOLD_D, axis="x", round=.4, mirror="x")], at=pt(180, R)),
            grp("bead_eye", [cyl("o", [0, 0, .040], .022, .012, GOLD_D, axis="z"), cyl("i", [0, 0, .040], .013, .1, GOLD_D, axis="z", mode="sub")], at=pt(180, R), mode="sub", mirror="z"),
            ball("bead_boss", [0, cy-R, .039], .018, GOLD_L, mirror="z")]
    about = ("Mass: open neck ring of three twisted gold strands (helices round a circle), cupped knob terminals at the opening, a bead at the bottom between collars. Cut: ring eye on the bead. "
             "Symmetry: the fittings mirrored; the twist runs one way. Stands on the bead facing +z, opening up.")
    t = tags("torc", ["neck ring", "gold torc", "necklace", "celtic collar"], "surface", {"Gold": "gold"}, scale=2)
    return about, t, [L("Gold", strands + out + bead, .28, 1)]

# ---------------------------------------------------------------- brooch
def brooch_gold():
    cy, ro, ri = .178, .150, .100
    rm = (ro+ri)/2
    def pt(a, rr, z=0): return [rr*math.sin(math.radians(a)), cy+rr*math.cos(math.radians(a)), z]
    def annulus(n, r1, r0, z, th, c, **k):
        return grp(n, [cyl("o", [0, cy, z], r1, th, c, axis="z", round=k.pop("round", 0)), cyl("i", [0, cy, z], r0, th+.1, c, axis="z", mode="sub")], **k)
    gap = box("gap", [0, cy-rm, 0], [.056, .09, .2], GOLD_D, mode="sub")
    body = [grp("Band", [annulus("flat", ro, ri, 0, .026, GOLD), annulus("outer_lip", ro, ro-.010, 0, .038, GOLD_L, round=.15),
                         annulus("inner_lip", ri+.010, ri, 0, .038, GOLD_L, round=.15), gap])]
    # relief: a running zigzag of bars between the two lips
    for a in range(38, 325, 13):
        if abs(a-360) < 20 or a < 20: continue
        i = (a-38)//13
        body.append(box(f"zig{i}", pt(a, rm, .0135), [.010, .034, .008], GOLD_L, rotate=[0, 0, -a+(38 if i % 2 else -38)], round=.2, mirror="z") if abs((a+180) % 360-180) > 16 else
                    box(f"zig{i}", pt(a, rm, .0), [.001, .001, .001], GOLD))
    body = [x for x in body if not (x.get("size") == [.001, .001, .001])]
    term = []
    for s, sx in (("r", 1), ("l", -1)):
        a = 180-sx*22
        c = pt(a, rm+.002)
        term += [cyl(f"pad_{s}", c, .040, .040, GOLD, axis="z", round=.12),
                 grp(f"bezel_{s}", [cyl("o", [c[0], c[1], .022], .034, .014, GOLD_L, axis="z", round=.3), cyl("i", [c[0], c[1], .022], .0255, .1, GOLD_D, axis="z", mode="sub")]),
                 cyl(f"back_boss_{s}", [c[0], c[1], -.021], .022, .008, GOLD_L, axis="z", round=.3)]
    amber = [ball(f"amber_{s}", [pt(180-sx*22, rm+.002)[0], pt(180-sx*22, rm+.002)[1], .022], [.054, .054, .034], "#c0661a") for s, sx in (("r", 1), ("l", -1))]
    crest = [box("crest", pt(0, ro-.016), [.056, .060, .042], GOLD_L, round=.15),
             grp("crest_eye", [cyl("o", pt(0, ro-.016, .021), .016, .010, GOLD_D, axis="z"), cyl("i", pt(0, ro-.016, .021), .008, .1, GOLD_D, axis="z", mode="sub")], mode="sub")]
    # the pin: from the head at upper right to its point at lower left, lying on the ring
    p1, p0 = (.135, cy+.125), (-.150, cy-.168)
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; l = math.hypot(dx, dy); ang = math.degrees(math.atan2(-dx, dy))
    def along(t, z=.031): return [p0[0]+dx*t, p0[1]+dy*t, z]
    pin = [grp("Pin", [lathe("shaft", [0, l/2, 0], [[0, -l/2], [.0085, -l/2+.045], [.0115, -l/2+.12], [.0125, l/2]], GOLD_L),
                       cyl("collar", [0, l-.088, 0], .0170, .012, GOLD, round=.4)], at=[p0[0], p0[1], .031], rotate=[0, 0, ang]),
           grp("Head", [box("plate", [0, 0, 0], [.076, .086, .022], GOLD, round=.06),
                        cut("flare_r", (.020, -.043), (.038, .043), (1, 0), GOLD), cut("flare_l", (-.020, -.043), (-.038, .043), (-1, 0), GOLD),
                        box("panel", [0, .004, .012], [.036, .056, .008], GOLD_D, mode="sub"),
                        box("leaf_stem", [0, .004, .009], [.007, .050, .006], GOLD_L),
                        box("leaf", [.009, .010, .009], [.006, .024, .006], GOLD_L, rotate=[0, 0, -40], mirror="x"),
                        box("top_lip", [0, .042, 0], [.084, .014, .030], GOLD_L, round=.2)], at=[p1[0]-.008, p1[1]-.010, .033], rotate=[0, 0, ang]),
           cyl("hinge", [along(.92)[0], along(.92)[1], .014], .017, .030, GOLD, axis="z", round=.2)]
    about = ("Mass: penannular ring with raised lips, gap at the bottom between two round terminals holding amber cabochons, a square crest on top, a long pin across with a flared head. "
             "Cut: the gap, bezels, crest eye, head panel. Repeat: zigzag relief round the band. Symmetry: ring mirrored, pin diagonal. Stands on the pin point and terminals.")
    t = tags("brooch", ["penannular brooch", "cloak pin", "gold brooch", "amber brooch"], "surface", {"Gold": "gold", "Amber": "gemstone"}, scale=3)
    lift = p0[1]-.004
    layers = [L("Gold", body + term + crest + pin, .3, 1), L("Amber", amber, .15)]
    return about, t, [{**x, "shapes": [grp("Lift", x["shapes"], at=[0, -lift, 0])]} for x in layers]

# ----------------------------------------------------------------
DIRS = {"spearhead_iron": "weapons", "spearhead_bronze": "weapons", "shield_oval": "weapons", "dagger_scabbard": "weapons",
        "axe_battle": "weapons", "axe_wood": "tools", "torc": "jewellery", "brooch_gold": "jewellery"}
if __name__ == "__main__":
    for arg in sys.argv[1:] or DIRS:
        id_, _, num = arg.partition(":")
        d = ROOT/"celtic/props"/DIRS[id_]/id_/"candidates"; d.mkdir(exist_ok=True)
        n = num or "c%02d" % (max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1)
        about, t, layers = globals()[id_]()
        (d/f"{n}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}))
        print(id_, n)
