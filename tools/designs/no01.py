"""Norse weapons, helmet and shields.  python tools/designs/no01.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
IRON, IRON_L, IRON_D, STEEL, STEEL_L = "#6d7278", "#8b9096", "#4c4f54", "#adb2b8", "#d0d4d8"
LEA, LEA_D, WOOD, WOOD_D = "#7a4527", "#54301c", "#96643c", "#5c3b26"

def keep(n, x, z, nx, nz, c, B=2.0, y=0):
    """Cutter removing everything on the (nx, nz) side of the line through (x, z), seen from above."""
    L_ = math.hypot(nx, nz); nx, nz = nx/L_, nz/L_
    return box(n, [x+nx*B/2, y, z+nz*B/2], [B, B, B], c, rotate=[0, math.degrees(math.atan2(nx, nz)), 0], mode="sub")
def edge(n, p, q, side, c, **k):
    """keep() for the line p -> q (x, z), cutting on the side of the point `side`."""
    dx, dz = q[0]-p[0], q[1]-p[1]; nx, nz = -dz, dx
    if (side[0]-p[0])*nx+(side[1]-p[1])*nz < 0: nx, nz = -nx, -nz
    return keep(n, p[0], p[1], nx, nz, c, **k)
def bevel(n, p, q, side, y, deg, c, length=None, B=.3, **k):
    """Sharpening bevel: a cutter whose face passes through the outline edge p -> q at height y and leans inwards by deg."""
    dx, dz = q[0]-p[0], q[1]-p[1]; nx, nz = -dz, dx; l = math.hypot(nx, nz); nx, nz = nx/l, nz/l
    if (side[0]-p[0])*nx+(side[1]-p[1])*nz < 0: nx, nz = -nx, -nz
    up = 1 if k.pop("up", True) else -1
    a = math.radians(deg); N = (nx*math.sin(a), up*math.cos(a), nz*math.sin(a))
    yaw = math.atan2(nx, nz); tilt = math.acos(N[1])
    at = [(p[0]+q[0])/2+N[0]*B/2, y+N[1]*B/2, (p[1]+q[1])/2+N[2]*B/2]
    return box(n, at, [(length or l+.02), B, B], c, rotate=[math.degrees(tilt), math.degrees(yaw), 0], mode="sub")

def tags(is_, aka, mount, layers, **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "setting": ["camp", "battlefield"], **k,
            "layers": {a: ({"material": b} if isinstance(b, str) else b) for a, b in layers.items()}}

def upright(layers, low, Y):
    """Stand a piece modelled flat (length x, edge +z, face +y) up: length +y, edge +x, face +z. low: its least x, Y: its mid height."""
    return [{**l, "shapes": [grp("Upright", l["shapes"], at=[0, -low, -Y], rotate=[90, 0, 90])]} for l in layers]

# ---------------------------------------------------------------- sword
def sword():
    Y = .022
    # outline: hilt at -x, point at +x
    x0, x1, xt = -.27, .34, .52
    w0, w1 = .058, .045
    body = [box("bar", [(x0+xt)/2, Y, 0], [xt-x0, .022, .13], STEEL, mode="add")]
    half = []
    half.append(edge("taper", (x0, w0), (x1, w1), (0, .5), STEEL, y=Y))
    # point: an ogive made of two straight bites
    pts = [(x1, w1), (.44, .029), (xt, .0)]
    half += [edge("tip_a", pts[0], pts[1], (.44, .5), STEEL, y=Y), edge("tip_b", pts[1], pts[2], (.5, .5), STEEL, y=Y)]
    bev = []
    for i, (p, q) in enumerate([((x0, w0), (x1, w1)), (pts[0], pts[1]), (pts[1], pts[2])]):
        for up in (True, False):
            bev.append(bevel(f"bevel{i}{'t' if up else 'b'}", p, q, (p[0], 1), Y+(.003 if up else -.003), 24, STEEL_L, up=up, B=.08))
    blade_half = grp("half", [box("bar", [(x0+xt)/2, Y, .04], [xt-x0, .022, .09], STEEL), *half, *bev,
                              box("clip_mid", [(x0+xt)/2, Y, -.5], [2, 1, 1], STEEL, mode="sub")], mirror="z")
    fuller = [box("fuller_top", [.035, Y+.0125, 0], [.67, .014, .038], "#585d63", round=.6, mode="sub"),
              box("fuller_bottom", [.035, Y-.0125, 0], [.67, .014, .038], "#585d63", round=.6, mode="sub")]
    blade = [grp("Blade", [blade_half, *fuller])]

    # curved lower guard (ends turned to the blade) and upper guard, lobed pommel
    def curved(n, x, R, t, halfspan, h):
        return grp(n, [cyl("o", [x+R, Y, 0], R, h, IRON, round=.04), cyl("i", [x+R+.0, Y, 0], R-t, h+.1, IRON, mode="sub"),
                       box("span", [x+.05, Y, 0], [.2, h+.05, 2*halfspan], IRON, mode="intersect", round=.0)])
    iron = [curved("Guard", x0-.022, .34, .030, .140, .046),
            box("guard_rib", [x0-.008, Y, 0], [.012, .048, .030], IRON_L, round=.3),
            curved("Upper_guard", -.425, .30, .028, .074, .048),
            grp("Pommel", [cyl("lobe_1", [-.458, Y, 0], .024, .046, IRON_L, round=.35),
                           box("base", [-.430, Y, 0], [.028, .044, .120], IRON_L, round=.15),
                           cyl("lobe_2", [-.446, Y, .033], .0185, .042, IRON_L, round=.35, mirror="z"),
                           cyl("lobe_3", [-.432, Y, .059], .0145, .038, IRON_L, round=.35, mirror="z"),
                           box("slot_a", [-.464, Y, .0205], [.050, .1, .006], IRON_D, mode="sub", rotate=[0, 14, 0]),
                           box("slot_b", [-.464, Y, -.0205], [.050, .1, .006], IRON_D, mode="sub", rotate=[0, -14, 0]),
                           box("slot_c", [-.452, Y, .0475], [.040, .1, .006], IRON_D, mode="sub", rotate=[0, 28, 0]),
                           box("slot_d", [-.452, Y, -.0475], [.040, .1, .006], IRON_D, mode="sub", rotate=[0, -28, 0])]),
            cyl("rivet", [-.412, Y+.023, .042], .008, .008, STEEL, round=.5, mirror="z")]
    # grip: swelling leather core with a wrap of raised turns
    grip = [grp("Core", [S("cylinder", "core", [-.335, Y, 0], [.040, .14, .048], LEA_D, axis="x")]),
            grp("Turns", [S("cylinder", "turn", [0, 0, 0], [.044, .0125, .054], LEA, axis="x", round=.7)], at=[-.335, Y, 0], repeat=lin(7, 1, 1, .0182, 0, 0))]
    about = ("Mass: flat blade bar, curved lower and upper guards, grip, five-lobed pommel. Cut: straight taper and two-bite point, lenticular bevels on both faces, wide fuller both faces, slots parting the lobes. "
             "Repeat: leather turns on the grip, rivets. Symmetry: mirrored in z (stands point up). Joints: grip runs into both guards.")
    t = tags("sword", ["viking sword", "blade", "norse sword", "broadsword"], "held", {"Steel": "steel", "Iron": "iron", "Leather": "leather"})
    return about, t, upright([L("Steel", blade, .3, 1), L("Iron", iron, .45, 1), L("Leather", grip, .85)], -.482, Y)

# ---------------------------------------------------------------- axes
def axe_head(Y, xe, T, H, nt, nb, cz, sag_t, sag_h, thick):
    """Flat head in the x-z plane. T, H: toe and heel tips; nt, nb: where the two side edges leave the neck (all x relative to the eye).
    The edge is one arc through both tips (centre at z = cz); each side is its chord, hollowed by an arc; the steel edge is its own band."""
    T, H, nt, nb = [(xe+p[0], p[1]) for p in (T, H, nt, nb)]
    cx = ((T[0]**2+(T[1]-cz)**2)-(H[0]**2+(H[1]-cz)**2))/(2*(T[0]-H[0])); R = math.hypot(T[0]-cx, T[1]-cz)
    mid = (xe, .12)
    def side(n, p, q, sag, col):
        c = math.dist(p, q)/2; r = (c*c+sag*sag)/(2*sag); mx, mz = (p[0]+q[0])/2, (p[1]+q[1])/2
        nx, nz = -(q[1]-p[1]), q[0]-p[0]; l = math.hypot(nx, nz); nx, nz = nx/l, nz/l
        if (mid[0]-mx)*nx+(mid[1]-mz)*nz > 0: nx, nz = -nx, -nz
        out = (mx+nx*(c*1.1), mz+nz*(c*1.1))
        return [edge(n+"_line", p, q, out, col, y=Y), cyl(n+"_hollow", [mx+nx*(r-sag), Y, mz+nz*(r-sag)], r, .2, col, mode="sub")]
    def plate(n, th, col, band):
        kids = [box("slab", [xe, Y, .26], [.8, th, .52], col),
                cyl("edge_curve", [cx, Y, cz], R-.028 if band == "iron" else R, .2, col, mode="intersect")]
        if band == "steel": kids.append(cyl("inner", [cx, Y, cz], R-.032, .3, col, mode="sub"))
        kids += side("toe", nt, T, sag_t, col) + side("heel", nb, H, sag_h, col)
        return grp(n, kids)
    return plate("Web", thick, IRON, "iron"), plate("Edge", thick*.78, STEEL_L, "steel"), (cx, cz, R)

def engraving(Y, th, c, span_at, span_size):
    cx, cz, R = c
    return grp("engraved", [cyl("o", [cx, Y, cz], R-.050, .006, IRON_D), cyl("i", [cx, Y, cz], R-.060, .2, IRON_D, mode="sub"),
                            box("span", [span_at, Y, cz+R-.07], [span_size, .05, .09], IRON_D, mode="intersect")], at=[0, th/2, 0], mode="sub")

def spline(n, pts, c, **k):
    return {"name": n, "points": pts, "color": c, "blend": 0, "curvature": .8, **k}

def axe_bearded():
    Y = .036
    xe = .29   # head station along the haft
    web, steel, arc = axe_head(Y, xe, (.095, .255), (-.255, .170), (.038, .028), (-.036, .046), -.06, .028, .086, .022)
    for pl, col in ((web, IRON), (steel, STEEL_L)):
        pl["children"].append(box("tip_trim", [xe-.045, Y, .17], [.40, .2, .5], col, mode="intersect"))
    web["children"] += [cyl("pierce", [xe-.006, Y, .085], .013, .2, IRON_D, mode="sub"), engraving(Y, .022, arc, xe-.04, .14)]
    socket = grp("Socket", [cyl("sleeve", [0, 0, 0], .036, .082, IRON_L, axis="x", round=.08),
                            cyl("rim", [.037, 0, 0], .0385, .012, STEEL, axis="x", round=.3, mirror="x"),
                            box("poll", [0, 0, -.032], [.055, .050, .024], IRON_L, round=.15)], at=[xe, Y, 0])
    web["children"].append(grp("engraved", [cyl("o", [xe+.010, Y, -.04], .176, .006, IRON_D), cyl("i", [xe+.010, Y, -.04], .168, .2, IRON_D, mode="sub"),
                                            box("span", [xe-.01, Y, .12], [.08, .05, .12], IRON_D, mode="intersect")], at=[0, .011, 0], mode="sub"))
    # haft: gentle S, the butt end turned back
    haft = [spline("haft", [[xe+.066, Y, 0, .022], [xe, Y, 0, .024], [.12, Y, -.006, .021], [-.04, Y, .006, .021], [-.17, Y, .014, .022], [-.29, Y, -.004, .024], [-.37, Y, -.036, .027]], WOOD),
            S("cylinder", "butt_knob", [-.372, Y, -.037], [.062, .030, .066], WOOD_D, rotate=[0, 28, 90], round=.35)]
    # grip wrap along the last bend
    def turns(n, p, q, m, r):
        dx, dz = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dz); yaw = math.degrees(math.atan2(-dz, dx))
        return grp(n, [cyl("turn", [0, 0, 0], r, l/m*.74, LEA, axis="x", round=.5, repeat=lin(m, 1, 1, l/m, 0, 0))], at=[(p[0]+q[0])/2, Y, (p[1]+q[1])/2], rotate=[0, yaw, 0])
    wrap = [turns("Wrap_a", (-.185, .0140), (-.29, -.004), 5, .0275), turns("Wrap_b", (-.292, -.005), (-.348, -.026), 3, .029)]
    about = ("Mass: flat bearded head, socket sleeve, curved haft. Cut: beard and toe bitten out as arcs, convex cutting edge, engraved arc line, pierced hole. Welded steel edge is its own band. "
             "Repeat: leather turns on the grip. Symmetry: none (one-sided head); stands haft down, head up, edge toward +x.")
    t = tags("axe", ["bearded axe", "viking axe", "hatchet", "war axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber", "Leather": "leather"})
    return about, t, upright([L("Iron", [web, socket], .5, 1), L("Steel", [steel], .3, 1), L("Wood", haft, .75), L("Leather", wrap, .85)], -.388, Y)

def axe_broad():
    Y = .046
    xe = .55
    web, steel, arc = axe_head(Y, xe, (.290, .375), (-.290, .375), (.050, .028), (-.050, .028), -.09, .085, .085, .028)
    web["children"] += [engraving(Y, .028, arc, xe, .32),
                        grp("tri", [cyl("h", [0, 0, 0], .014, .2, IRON_D), cyl("h2", [-.026, 0, -.032], .010, .2, IRON_D), cyl("h3", [.026, 0, -.032], .010, .2, IRON_D)], at=[xe, Y, .22], mode="sub")]
    socket = grp("Socket", [cyl("sleeve", [0, 0, 0], .046, .11, IRON_L, axis="x", round=.08),
                            cyl("rim", [.052, 0, 0], .049, .014, STEEL, axis="x", round=.3, mirror="x"),
                            box("poll", [0, 0, -.042], [.066, .064, .03], IRON_L, round=.15),
                            box("lang", [-.09, .028, 0], [.09, .012, .018], IRON_L, round=.2),
                            cyl("nail", [-.115, .032, 0], .010, .012, STEEL, round=.4)], at=[xe, Y, 0])
    haft = [spline("haft", [[xe+.092, Y, 0, .028], [xe, Y, 0, .030], [.30, Y, -.008, .027], [.06, Y, -.004, .026], [-.20, Y, .012, .027], [-.45, Y, .010, .029], [-.55, Y, .006, .032]], WOOD),
            box("butt_cut", [-.60, Y, 0], [.07, .1, .1], WOOD_D, mode="sub")]
    collar = [cyl("butt_collar", [-.548, Y, .0062], .034, .028, IRON_D, axis="x", round=.15),
              cyl("mid_collar", [-.30, Y, .0130], .030, .012, IRON_D, axis="x", round=.3, repeat=lin(2, 1, 1, .045, 0, 0))]
    about = ("Mass: wide fan head on a long haft. Cut: heel and toe bitten as matching arcs, long convex edge, engraved arc and three pierced holes, haft end sawn flat. Steel edge welded on as its own band; iron collars. "
             "Symmetry: head nearly symmetric about the haft station, haft not; stands head up, edge toward +x.")
    t = tags("axe", ["broad axe", "dane axe", "battle axe", "great axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber"})
    return about, t, upright([L("Iron", [web, socket, *collar], .5, 1), L("Steel", [steel], .3, 1), L("Wood", haft, .75)], -.566, Y)

# ---------------------------------------------------------------- spear heads
def leaf(Y, pts, th, deg, col, col_b):
    """Flat leaf blade mirrored in z, outline pts from the neck to the point (x, z>0); diamond section with a midrib."""
    xa, xb = pts[0][0], pts[-1][0]; wmax = max(p[1] for p in pts)
    kids = [box("bar", [(xa+xb)/2, Y, wmax/2+.01], [xb-xa, th, wmax+.02], col)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        kids.append(edge(f"out{i}", p, q, ((p[0]+q[0])/2, 1), col, y=Y))
    for up in (True, False):
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            if i:
                kids.append(bevel(f"bev{i}{int(up)}", p, q, (p[0], 1), Y+(.0025 if up else -.0025), deg, col_b, up=up, B=.1, length=math.dist(p, q)+.03))
    kids.append(box("clip_mid", [(xa+xb)/2, Y, -.5], [2, 1, 1], col, mode="sub"))
    return grp("Blade_half", kids, mirror="z")

def spearhead():
    Y = .034
    pts = [(-.02, .014), (.045, .058), (.235, .0)]
    pts = [(-.035, .012), (.008, .050), (.075, .048), (.155, .030), (.245, 0)]
    def midrib(at, h, r):
        return grp("midrib", [lathe("rib", [0, 0, 0], [[r, -h], [r*.85, 0], [r*.45, h*.65], [0, h]], STEEL)], at=at, rotate=[0, 0, -90])
    blade = [leaf(Y, pts, .024, 20, IRON_L, STEEL_L), midrib([.055, Y, 0], .14, .0135)]
    sock = [grp("Socket_body", [grp("Socket", [lathe("tube", [0, 0, 0], [[.034, -.090], [.030, -.070], [.026, .0], [.019, .065], [.012, .10]], IRON),
                           cyl("mouth_ring", [0, -.090, 0], .0345, .016, STEEL, round=.3),
                           cyl("mouth_bead", [0, -.070, 0], .033, .007, IRON_L, round=.5),
                           cyl("band_low", [0, -.005, 0], .030, .008, STEEL, round=.4),
                           cyl("band_high", [0, .012, 0], .029, .008, STEEL, round=.4),
                           cyl("bore", [0, -.10, 0], .025, .09, "#232528", mode="sub")], at=[-.115, Y, 0], rotate=[0, 0, -90]),
            *[grp(f"groove{i}", [cyl("o", [0, 0, 0], .05, .0075, IRON_D), cyl("i", [0, 0, 0], r, .1, IRON_D, mode="sub")], at=[x, Y, 0], rotate=[0, 0, -90], mode="sub")
              for i, (x, r) in enumerate([(-.170, .0255), (-.147, .0245), (-.124, .0235)])],
        ]),
            cyl("peg", [-.165, Y, .029], .007, .012, IRON_D, axis="z", round=.3, mirror="z")]
    about = ("Mass: angular leaf blade on a flaring socket tube. Cut: diamond-section bevels both faces, hollow socket mouth. Added: midrib, collars, engraved grooves and peg heads. "
             "Symmetry: blade mirrored in z, socket turned about its axis (lathe). Stands point up.")
    t = tags("spearhead", ["spear point", "lance head", "spear tip", "viking spearhead"], "surface", {"Iron": "iron"})
    return about, t, upright([L("Iron", sock + blade, .4, 1)], -.206, Y)

def spear():
    Y = .030
    k, x0 = 1.2, .72
    X = lambda x: x0+(x-x0)*k
    pts = [(X(.80), .016*k), (X(.905), .066*k), (X(1.135), 0)]
    blade = [leaf(Y, pts, .026, 18, IRON_L, STEEL_L),
             grp("midrib", [lathe("rib", [0, 0, 0], [[.0145, -.17], [.012, 0], [.0065, .10], [0, .16]], STEEL)], at=[X(.905), Y, 0], rotate=[0, 0, -90])]
    sock = [grp("Socket", [lathe("tube", [0, 0, 0], [[.030*k, -.09*k], [.028*k, -.04*k], [.022*k, .04*k], [.015*k, .09*k]], IRON),
                           cyl("mouth_ring", [0, -.088*k, 0], .034*k, .020*k, STEEL, round=.3),
                           cyl("neck_ring", [0, .035*k, 0], .027*k, .012*k, STEEL, round=.4)], at=[x0, Y, 0], rotate=[0, 0, -90]),
            cyl("peg", [.66, Y, .034], .009, .012, IRON_D, axis="z", round=.3, mirror="z"),
            grp("Butt", [cyl("shoe", [0, 0, 0], .030, .08, IRON, axis="x", round=.15), cyl("shoe_ring", [.04, 0, 0], .033, .014, STEEL, axis="x", round=.4)], at=[-.94, Y, 0])]
    wood = [cyl("shaft", [-.145, Y, 0], .025, 1.56, WOOD, axis="x", round=.05)]
    def binding(n, x, m):
        return grp(n, [cyl("core", [0, 0, 0], .029, m*.024, LEA_D, axis="x", round=.1),
                       grp("turns", [cyl("turn", [0, 0, 0], .033, .018, LEA, axis="x", round=.6)], repeat=lin(m, 1, 1, .024, 0, 0))], at=[x, Y, 0])
    leather = [binding("Binding_head", .50, 6), binding("Binding_grip", -.20, 9)]
    about = ("Mass: long round ash shaft, narrow leaf blade on a socket, iron butt shoe. Cut: blade outline and diamond bevels. Added: midrib, collars, pegs, two leather bindings. "
             "Symmetry: blade mirrored in z. Stands point up.")
    t = tags("spear", ["lance", "pike", "viking spear", "polearm"], "held", {"Iron": "iron", "Wood": "lumber", "Leather": "leather"})
    return about, t, upright([L("Iron", sock + blade, .4, 1), L("Wood", wood, .75), L("Leather", leather, .85)], -.98, Y)

# ---------------------------------------------------------------- helmet
def keep_xy(n, p, q, c):
    """Cutter removing what lies to the +x side of the line p -> q seen from the front (x, y)."""
    dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
    if nx < 0: nx, ny = -nx, -ny
    return box(n, [(p[0]+q[0])/2+nx*.1, (p[1]+q[1])/2+ny*.1, .13], [.2, l+.03, .2], c, rotate=[0, 0, math.degrees(math.atan2(ny, nx))], mode="sub")

def helmet_cheek():
    Y0 = .170      # brow band centre
    R = .122
    dome_prof = [[R, 0], [R-.002, .035], [R-.012, .072], [R-.035, .108], [R-.070, .134], [.022, .149], [0, .152]]
    inner = [[R-.014, -.03], [R-.016, .03], [R-.028, .068], [R-.055, .102], [R-.090, .122], [0, .134]]
    def shell(n, d, col, lift=0):
        return [lathe("outer", [0, 0, 0], [[r+d if r else 0, h+(d if i > 2 else 0)] for i, (r, h) in enumerate(dome_prof)], col),
                lathe("hollow", [0, 0, 0], inner, col, mode="sub")]
    iron = [grp("Dome", shell("d", 0, IRON), at=[0, Y0, 0]),
            grp("Crest_band", shell("c", .007, IRON_L)+[box("strip", [0, .1, 0], [.026, .4, .4], IRON_L, mode="intersect")], at=[0, Y0, 0]),
            grp("Side_band", shell("s", .006, IRON_L)+[box("strip", [0, .1, 0], [.4, .4, .024], IRON_L, mode="intersect")], at=[0, Y0, 0]),
            ring("Brow_band", Y0-.022, Y0+.014, R+.009, R-.012, IRON_L),
            lathe("knob", [0, Y0+.168, 0], [[.016, -.012], [.009, -.002], [.011, .008], [0, .022]], STEEL)]
    # rivets
    iron.append(grp("Brow_rivets", [ball("rivet", [0, 0, 0], .012, STEEL_L, repeat=rad(12, R+.009))], at=[0, Y0-.004, 0], rotate=[0, 15, 0]))
    def on_dome(n, h, rr, axis):
        a = [ball("r", [0, Y0+h, rr], .011, STEEL_L), ]
        if axis == "z": return grp(n, a, mirror="z")
        return grp(n, [ball("r", [rr, Y0+h, 0], .011, STEEL_L)], mirror="x")
    for i, (h, rr) in enumerate([(.045, R+.001), (.092, R-.020), (.130, R-.057)]):
        iron += [on_dome(f"crest_rivet{i}", h, rr, "z"), on_dome(f"side_rivet{i}", h, rr, "x")]
    # spectacle guard: the front of a ring, cut to two eye loops and a nose bar
    def shell_cut(n, ro, ri, kids, col=STEEL, **k):
        """A piece of the upright ring between radii ro and ri, cut to the front outline given by kids."""
        return grp(n, [cyl("o", [0, Y0-.07, 0], ro, .22, col), cyl("i", [0, Y0-.07, 0], ri, .3, col, mode="sub"), grp("outline", kids, mode="intersect")], **k)
    loop = lambda n, w, h, col=STEEL, **k: S("cylinder", n, [.049, Y0-.042, .12], [w, .2, h], col, axis="z", **k)
    spect = shell_cut("Spectacles", R+.013, R-.004, [loop("loop", .108, .090, mirror="x"), box("bridge", [0, Y0-.028, .12], [.06, .03, .2], STEEL)])
    spect["children"].append(loop("eye_hole", .068, .054, IRON_D, mirror="x", mode="sub"))
    lips = shell_cut("Eye_lips", R+.019, R+.006, [loop("o", .084, .070, STEEL), loop("i", .068, .054, STEEL, mode="sub")], STEEL, mirror="x")
    brows = shell_cut("Brows", R+.027, R+.006, [S("cylinder", "o", [.048, Y0-.056, .12], [.144, .2, .126], STEEL_L, axis="z"), S("cylinder", "i", [.048, Y0-.066, .12], [.134, .2, .094], STEEL_L, axis="z", mode="sub"),
                                               box("upper", [.055, Y0+.016, .12], [.11, .085, .3], STEEL_L, mode="intersect")], STEEL_L, mirror="x")
    # nose guard: a flat tapering tongue ending in a point
    def nose(n, z, d, w, top, waist, tip, col):
        half = grp("half", [box("bar", [w/2+.01, (top+tip)/2, z], [w+.02, top-tip, d], col),
                            keep_xy("side", (w, top), (w*.62, waist), col), keep_xy("point", (w*.62, waist), (0, tip), col),
                            box("mid", [-.1, (top+tip)/2, z], [.2, .4, .2], col, mode="sub")], mirror="x")
        return half
    nose_g = [nose("Nose", R+.014, .016, .025, Y0-.012, Y0-.102, Y0-.140, STEEL), nose("Nose_ridge", R+.022, .010, .010, Y0-.012, Y0-.096, Y0-.128, STEEL_L)]
    iron += [spect, lips, brows, *nose_g,
             grp("Eye_rivets", [ball("rivet", [.099, Y0-.042, math.sqrt((R+.012)**2-.099**2)], .012, STEEL_L)], mirror="x")]
    # cheek plates: a side slice of a slightly smaller ring, tapering down to a rounded tip that sweeps forward
    cheek = grp("Cheeks", [grp("side", [
        cyl("o", [0, Y0-.08, 0], R+.008, .2, IRON_L), cyl("i", [0, Y0-.08, 0], R-.008, .3, IRON_L, mode="sub"),
        cyl("sweep", [.1, Y0-.012, .074], .158, .2, IRON_L, axis="x", mode="intersect"),
        box("under_brow", [.1, Y0-.11, 0], [.2, .2, .3], IRON_L, mode="intersect"),
        cyl("front_scoop", [.1, Y0-.108, .172], .122, .2, IRON_L, axis="x", mode="sub"),
    ])], mirror="x")
    def cheek_lip(n, centre_z, centre_y, ro, ri, other):
        return grp(n, [cyl("o", [0, Y0-.08, 0], R+.014, .2, STEEL_L), cyl("i", [0, Y0-.08, 0], R+.002, .3, STEEL_L, mode="sub"),
                       grp("rim", [cyl("outer", [.1, centre_y, centre_z], ro, .2, STEEL_L, axis="x"), cyl("inner", [.1, centre_y, centre_z], ri, .3, STEEL_L, axis="x", mode="sub")], mode="intersect"),
                       box("side", [.1, Y0-.11, 0], [.2, .2, .3], STEEL_L, mode="intersect"), other], mirror="x")
    iron += [cheek_lip("Lip_back", .074, Y0-.012, .158, .146, cyl("front_scoop", [.1, Y0-.108, .172], .122, .2, STEEL_L, axis="x", mode="sub")),
             cheek_lip("Lip_front", .172, Y0-.108, .135, .122, cyl("sweep", [.1, Y0-.012, .074], .158, .2, STEEL_L, axis="x", mode="intersect"))]
    cheek_riv = grp("Cheek_rivets", [ball("r", [R+.006, Y0-.042, .030], .012, STEEL_L), ball("r2", [R+.006, Y0-.042, -.020], .012, STEEL_L)], mirror="x")
    # neck guard: the back of a flaring cone
    neck = grp("Neck_guard", [lathe("o", [0, Y0-.075, 0], [[R+.040, -.060], [R+.018, -.025], [R+.006, .025], [R+.004, .068]], IRON),
                              lathe("i", [0, Y0-.075, 0], [[R+.025, -.080], [R+.003, -.025], [R-.009, .025], [R-.012, .09]], IRON, mode="sub"),
                              box("back", [0, Y0-.08, -.135], [.4, .3, .20], IRON, mode="intersect")])
    iron += [cheek, cheek_riv, neck]
    about = ("Mass: rounded conical dome, hollow. Cut: eye holes in the spectacle guard with raised lips, arched brow ridges, a pointed tapering nose guard, scooped cheek plates, notched flaring neck guard. Added: brow, crest and side bands, rivets, knob. "
             "Symmetry: mirrored in x. Joints: bands lie over the dome, guards hang from the brow band. Stands on the cheek tips and neck guard.")
    t = tags("helmet", ["viking helmet", "spectacle helm", "helm", "armour"], "surface", {"Iron": "iron"})
    low = Y0-.165
    return about, t, [L("Iron", [grp("Helmet", iron)], .45, 1)]

# ---------------------------------------------------------------- shields
CY, RS = .45, .45
def disc(n, r, t, c, z=0, **k): return cyl(n, [0, CY, z], r, t, c, axis="z", **k)
def rim(rivets=16):
    return [grp("Rim", [disc("o", RS, .056, IRON, round=.25), disc("i", RS-.040, .2, IRON, mode="sub")]),
            grp("Rim_rivets", [ball("rivet", [0, 0, .028], .022, STEEL, mirror="z", repeat=rad(rivets, RS-.020, "z"))], at=[0, CY, 0])]
def boss(r):
    prof = [[r, 0], [r*.95, r*.34], [r*.74, r*.62], [r*.42, r*.80], [0, r*.87]]
    return [disc("boss_flange", r*1.48, .018, IRON_D, z=.026, round=.2),
            grp("Boss_dome", [lathe("dome", [0, 0, 0], prof, IRON_L), lathe("hollow", [0, -.012, 0], prof, IRON_D, mode="sub") ], at=[0, CY, .033], rotate=[90, 0, 0]),
            grp("Boss_collar", [disc("o", r+.012, .016, STEEL, z=.038, round=.4), disc("i", r-.006, .1, STEEL, z=.038, mode="sub")]),
            grp("Boss_rivets", [ball("rivet", [0, 0, 0], .024, STEEL, repeat=rad(8, r*1.27, "z"))], at=[0, CY, .037])]
def handle():
    return [box("grip", [0, CY, -.055], [.36, .045, .032], WOOD_D, round=.5),
            box("grip_end", [.20, CY, -.030], [.09, .058, .030], WOOD_D, round=.2, mirror="x")]
def planks(tones, n=8, gap=.009, r=RS-.022):
    p = 2*r/n
    kids = [box(f"plank{i}", [-r+p*(i+.5), CY, 0], [p-gap, 2*r, .036], tones[i % len(tones)]) for i in range(n)]
    kids.append(disc("round", r, .2, tones[0], mode="intersect"))
    return [grp("Planks", kids), disc("backing", r-.004, .020, WOOD_D)]

def shield_plain():
    wood = planks(["#a8743f", "#97653a", "#b4824c", "#8c5c34"]) + handle()
    straps = [box("strap_h", [0, CY, .022], [2*RS-.05, .046, .016], IRON_D),
              box("strap_v", [0, CY, .0225], [.046, 2*RS-.05, .016], IRON_D),
              grp("Nails_h", [ball("nail", [.19, CY, .030], .020, STEEL, repeat=lin(3, 1, 1, .095, 0, 0))], mirror="x"),
              grp("Nails_v", [ball("nail", [0, CY+.19, .030], .020, STEEL, repeat=lin(1, 3, 1, 0, .095, 0))]),
              ball("nail_vlow", [0, CY-.19, .030], .020, STEEL, repeat=lin(1, 3, 1, 0, .095, 0)),
              grp("Back_nails", [ball("nail", [.19, CY, -.069], .022, STEEL)], mirror="x")]
    iron = rim(16) + straps + boss(.098)
    about = ("Mass: round board of eight planks. Cut: gaps between planks. Added: iron rim, cross straps with nails, domed boss with flange and rivets, wooden grip across the back. "
             "Symmetry: mirrored front detail; stands upright facing +z.")
    t = tags("shield", ["round shield", "viking shield", "wooden shield", "buckler"], "held", {"Wood": "lumber", "Iron": {"material": "iron", "hollow": True}})
    return about, t, [L("Wood", wood, .8), L("Iron", iron, .45, 1)]

def shield_painted():
    RED, CREAM, DARK = "#b4503a", "#e2cf9e", "#3a1f18"
    mid = .215
    top = [(mid, 0), (.170, .065), (.140, .145), (.165, .250), (.232, .278), (.298, .225), (.292, .138), (.222, .105), (.150, .128), (.100, .172)]
    ctrl = [(.292, -.212), (.325, -.222), (.343, -.185), (.318, -.143)] + [(2*mid-x, -y) for x, y in reversed(top[1:])] + top
    def catmull(P, m=4):
        out = []
        for i in range(len(P)-1):
            a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
            for j in range(m):
                t = j/m
                out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
        return out+[P[-1]]
    path = catmull(ctrl)
    n = len(path)
    width = lambda i: min(1, .35+.65*i/(n*.22))
    def band(nm, i0, i1, r, col, zt):
        pts = [[round(path[i][0], 4), round(CY+path[i][1], 4), zt, round(r*width(i), 4)] for i in range(max(i0, 0), min(i1, n))]
        return grp(nm, [spline("path", pts, col, curvature=0) if False else {"name": "path", "points": pts, "color": col, "blend": 0, "curvature": 0},
                        box("flat", [.2, CY, (zt+.012)/2], [.5, 1, zt-.012], col, mode="intersect")])
    W, O = .030, .040
    paint = [band("edge", 0, n, O, DARK, .0208), band("body", 0, n, W, CREAM, .0220)]
    near = lambda p: min(range(n), key=lambda i: math.dist(path[i], p))
    # over at the neck crossing, and its opposite on the body at the tail crossing
    c1 = near((.150, .128)); c2 = min(range(near((2*mid-.140, -.145))-3, near((2*mid-.140, -.145))+4), key=lambda i: math.dist(path[i], (2*mid-.140, -.145)))
    for nm, c in (("over_head", c1), ("over_tail", c2)):
        paint += [band(nm+"_edge", c-4, c+5, O, DARK, .0232), band(nm, c-5, c+6, W, CREAM, .0244)]
    hx, hy = .088, CY+.182
    def dab(nm, x, y, w, h, ang, col, zt):
        return grp(nm, [S("cylinder", "d", [0, 0, 0], [w, zt-.012, h], col, rotate=[90, 0, 0])], at=[x, y, (zt+.012)/2], rotate=[0, 0, ang])
    paint += [dab("head_edge", hx, hy, .118, .092, -35, DARK, .0226), dab("head", hx, hy, .100, .074, -35, CREAM, .0250),
              box("mouth", [hx-.040, hy+.030, .024], [.060, .012, .006], DARK, rotate=[0, 0, -35]),
              dab("eye", hx+.006, hy-.004, .020, .020, 0, DARK, .0262)]
    knot = [{**g, "mirror": "x"} for g in paint]
    wood = planks([RED, "#aa4a34", "#bc583d", "#a34531"], n=6) + handle() + knot
    straps = [box("strap_h", [0, CY, .0185], [2*RS-.06, .012, .004], IRON_D),
              box("strap_v", [0, CY, .0186], [.012, 2*RS-.06, .004], IRON_D),
              grp("Back_nails", [ball("nail", [.19, CY, -.069], .022, STEEL)], mirror="x")]
    iron = rim(14) + straps + boss(.084)
    about = ("Mass: round board of six red planks. Cut: plank gaps. Added: a mirrored pair of painted S serpents, barely raised, cream with dark edges, each with a head and curled tail, crossing itself over and under. Added: iron rim with rivets, thin cross irons, boss, grip on the back. "
             "Symmetry: knot mirrored in x; stands upright facing +z.")
    t = tags("shield", ["painted shield", "viking shield", "round shield", "war shield"], "held",
             {"Wood": {"material": "lumber", "finish": ["painted"]}, "Iron": {"material": "iron", "hollow": True}})
    return about, t, [L("Wood", wood, .7), L("Iron", iron, .45, 1)]

PIECES = {"sword": "weapons/sword", "axe_bearded": "weapons/axe_bearded", "axe_broad": "weapons/axe_broad", "spearhead": "weapons/spearhead", "spear": "weapons/spear",
          "helmet_cheek": "armour/helmet_cheek", "shield_plain": "weapons/shield_plain", "shield_painted": "weapons/shield_painted"}
if __name__ == "__main__":
    for i in sys.argv[1:] or [p for p in PIECES if p != "shield_plain"]:
        about, t, layers = globals()[i]()
        (ROOT/"norse/props"/PIECES[i]/"candidates/c02.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1))
