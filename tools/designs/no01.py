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

# ---------------------------------------------------------------- sword
def sword():
    Y = .022
    # outline: hilt at -x, point at +x
    x0, x1, xt = -.27, .34, .52
    w0, w1 = .048, .037
    body = [box("bar", [(x0+xt)/2, Y, 0], [xt-x0, .022, .11], STEEL, mode="add")]
    half = []
    half.append(edge("taper", (x0, w0), (x1, w1), (0, .5), STEEL, y=Y))
    # point: an ogive made of two straight bites
    pts = [(x1, w1), (.43, .023), (xt, .0)]
    half += [edge("tip_a", pts[0], pts[1], (.43, .5), STEEL, y=Y), edge("tip_b", pts[1], pts[2], (.5, .5), STEEL, y=Y)]
    bev = []
    for i, (p, q) in enumerate([((x0, w0), (x1, w1)), (pts[0], pts[1]), (pts[1], pts[2])]):
        for up in (True, False):
            bev.append(bevel(f"bevel{i}{'t' if up else 'b'}", p, q, (p[0], 1), Y+(.003 if up else -.003), 24, STEEL_L, up=up, B=.08))
    blade_half = grp("half", [box("bar", [(x0+xt)/2, Y, .04], [xt-x0, .022, .08], STEEL), *half, *bev,
                              box("clip_mid", [(x0+xt)/2, Y, -.5], [2, 1, 1], STEEL, mode="sub")], mirror="z")
    fuller = [box("fuller_top", [.04, Y+.012, 0], [.66, .012, .030], IRON_L, round=1, mode="sub"),
              box("fuller_bottom", [.04, Y-.012, 0], [.66, .012, .030], IRON_L, round=1, mode="sub")]
    blade = [grp("Blade", [blade_half, *fuller])]

    # curved lower guard (ends turned to the blade) and upper guard, lobed pommel
    def curved(n, x, R, t, halfspan, h):
        return grp(n, [cyl("o", [x+R, Y, 0], R, h, IRON, round=.08), cyl("i", [x+R+.0, Y, 0], R-t, h+.1, IRON, mode="sub"),
                       box("span", [x+.05, Y, 0], [.2, h+.05, 2*halfspan], IRON, mode="intersect", round=.0)])
    iron = [curved("Guard", x0-.022, .17, .030, .104, .044),
            box("guard_rib", [x0-.008, Y, 0], [.012, .048, .030], IRON_L, round=.3),
            curved("Upper_guard", -.425, .20, .026, .055, .044),
            grp("Pommel", [cyl("lobe_mid", [-.432, Y, 0], .028, .040, IRON_L, round=.45),
                           box("mid_base", [-.425, Y, 0], [.02, .040, .056], IRON_L, round=.1),
                           cyl("lobe_side", [-.423, Y, .034], .019, .036, IRON_L, round=.45, mirror="z"),
                           box("lobe_slot", [-.445, Y, .021], [.05, .1, .0055], IRON_D, mode="sub", mirror="z")]),
            cyl("rivet", [-.412, Y+.021, .032], .008, .008, STEEL, round=.5, mirror="z")]
    # grip: swelling leather core with a wrap of raised turns
    grip = [grp("Core", [S("cylinder", "core", [-.335, Y, 0], [.040, .14, .048], LEA_D, axis="x")]),
            grp("Turns", [S("cylinder", "turn", [0, 0, 0], [.044, .0125, .054], LEA, axis="x", round=.7)], at=[-.335, Y, 0], repeat=lin(7, 1, 1, .0182, 0, 0))]
    about = ("Mass: flat blade bar, curved lower and upper guards, grip, three-lobed pommel. Cut: straight taper and two-bite point, lenticular bevels on both faces, wide fuller both faces, slots parting the lobes. "
             "Repeat: leather turns on the grip, rivets. Symmetry: mirrored in z (lies flat along x). Joints: grip runs into both guards.")
    t = tags("sword", ["viking sword", "blade", "norse sword", "broadsword"], "held", {"Steel": "steel", "Iron": "iron", "Leather": "leather"})
    return about, t, [L("Steel", blade, .3, 1), L("Iron", iron, .45, 1), L("Leather", grip, .85)]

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
        kids = [box("slab", [xe, Y, .22], [.7, th, .44], col),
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
    web, steel, arc = axe_head(Y, xe, (.115, .265), (-.190, .180), (.038, .028), (-.036, .045), -.06, .030, .068, .022)
    for pl, col in ((web, IRON), (steel, STEEL_L)):
        pl["children"].append(box("tip_trim", [xe+.02, Y, .17], [.40, .2, .5], col, mode="intersect"))
    web["children"] += [cyl("pierce", [xe-.006, Y, .085], .013, .2, IRON_D, mode="sub"), engraving(Y, .022, arc, xe-.02, .12)]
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
             "Repeat: leather turns on the grip. Symmetry: none (one-sided head); lies flat, haft along x, edge toward +z.")
    t = tags("axe", ["bearded axe", "viking axe", "hatchet", "war axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber", "Leather": "leather"})
    return about, t, [L("Iron", [web, socket], .5, 1), L("Steel", [steel], .3, 1), L("Wood", haft, .75), L("Leather", wrap, .85)]

def axe_broad():
    Y = .046
    xe = .42
    web, steel, arc = axe_head(Y, xe, (.200, .350), (-.240, .290), (.050, .028), (-.050, .028), -.09, .060, .078, .026)
    web["children"] += [engraving(Y, .026, arc, xe, .20),
                        grp("tri", [cyl("h", [0, 0, 0], .014, .2, IRON_D), cyl("h2", [-.026, 0, -.032], .010, .2, IRON_D), cyl("h3", [.026, 0, -.032], .010, .2, IRON_D)], at=[xe, Y, .18], mode="sub")]
    socket = grp("Socket", [cyl("sleeve", [0, 0, 0], .046, .11, IRON_L, axis="x", round=.08),
                            cyl("rim", [.052, 0, 0], .049, .014, STEEL, axis="x", round=.3, mirror="x"),
                            box("poll", [0, 0, -.042], [.066, .064, .03], IRON_L, round=.15),
                            box("lang", [-.09, .028, 0], [.09, .012, .018], IRON_L, round=.2),
                            cyl("nail", [-.115, .032, 0], .010, .012, STEEL, round=.4)], at=[xe, Y, 0])
    haft = [spline("haft", [[xe+.092, Y, 0, .028], [xe, Y, 0, .030], [.20, Y, -.008, .027], [0, Y, -.004, .026], [-.22, Y, .012, .027], [-.44, Y, .010, .029], [-.55, Y, .006, .032]], WOOD),
            box("butt_cut", [-.60, Y, 0], [.07, .1, .1], WOOD_D, mode="sub")]
    collar = [cyl("butt_collar", [-.548, Y, .0062], .034, .028, IRON_D, axis="x", round=.15),
              cyl("mid_collar", [-.30, Y, .0135], .030, .012, IRON_D, axis="x", round=.3, repeat=lin(2, 1, 1, .045, 0, 0))]
    about = ("Mass: wide fan head on a long haft. Cut: heel and toe bitten as matching arcs, long convex edge, engraved arc and three pierced holes, haft end sawn flat. Steel edge welded on as its own band; iron collars. "
             "Symmetry: head nearly symmetric about the haft station, haft not; lies flat along x, edge toward +z.")
    t = tags("axe", ["broad axe", "dane axe", "battle axe", "great axe"], "held", {"Iron": "iron", "Steel": "steel", "Wood": "lumber"})
    return about, t, [L("Iron", [web, socket, *collar], .5, 1), L("Steel", [steel], .3, 1), L("Wood", haft, .75)]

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
    blade = [leaf(Y, pts, .024, 20, IRON_L, STEEL_L),
             S("cylinder", "midrib", [.055, Y, 0], [.028, .25, .020], STEEL, axis="x"),
             grp("rib_point", [lathe("point", [0, 0, 0], [[.010, -.04], [.006, .02], [.0, .055]], STEEL)], at=[.18, Y, 0], rotate=[0, 0, -90])]
    sock = [grp("Socket", [lathe("tube", [0, 0, 0], [[.034, -.090], [.030, -.070], [.026, .0], [.019, .065], [.012, .10]], IRON),
                           cyl("mouth_ring", [0, -.090, 0], .0345, .016, STEEL, round=.3),
                           cyl("mouth_bead", [0, -.070, 0], .033, .007, IRON_L, round=.5),
                           cyl("band_low", [0, -.005, 0], .030, .008, STEEL, round=.4),
                           cyl("band_high", [0, .012, 0], .029, .008, STEEL, round=.4),
                           cyl("bore", [0, -.10, 0], .025, .09, "#232528", mode="sub")], at=[-.115, Y, 0], rotate=[0, 0, -90]),
            grp("Studs", [cyl("stud", [0, 0, 0], .0085, .008, STEEL_L, round=.5, repeat=lin(3, 1, 1, .022, 0, 0))], at=[-.150, Y+.028, 0]),
            cyl("peg", [-.165, Y, .029], .007, .012, IRON_D, axis="z", round=.3, mirror="z")]
    about = ("Mass: angular leaf blade on a flaring socket tube. Cut: diamond-section bevels both faces, hollow socket mouth. Added: midrib, collars, studs and peg heads. "
             "Symmetry: blade mirrored in z, socket turned about its axis (lathe). Lies flat along x.")
    t = tags("spearhead", ["spear point", "lance head", "spear tip", "viking spearhead"], "surface", {"Iron": "iron"})
    return about, t, [L("Iron", sock + blade, .4, 1)]

def spear():
    Y = .030
    pts = [(.80, .016), (.905, .066), (1.135, 0)]
    blade = [leaf(Y, pts, .024, 16, IRON_L, STEEL_L), S("cylinder", "midrib", [.905, Y, 0], [.030, .27, .022], STEEL, axis="x")]
    sock = [grp("Socket", [lathe("tube", [0, 0, 0], [[.030, -.09], [.028, -.04], [.022, .04], [.015, .09]], IRON),
                           cyl("mouth_ring", [0, -.088, 0], .034, .020, STEEL, round=.3),
                           cyl("neck_ring", [0, .035, 0], .027, .012, STEEL, round=.4)], at=[.72, Y, 0], rotate=[0, 0, -90]),
            cyl("peg", [.66, Y, .029], .008, .012, IRON_D, axis="z", round=.3, mirror="z"),
            grp("Butt", [cyl("shoe", [0, 0, 0], .028, .07, IRON, axis="x", round=.15), cyl("shoe_ring", [.035, 0, 0], .030, .012, STEEL, axis="x", round=.4)], at=[-.94, Y, 0])]
    wood = [cyl("shaft", [-.145, Y, 0], .0235, 1.56, WOOD, axis="x", round=.05),
            cyl("grain_ring", [-.22, Y, 0], .0245, .012, WOOD_D, axis="x", round=.4, repeat=lin(2, 1, 1, .24, 0, 0))]
    about = ("Mass: long round ash shaft, narrow leaf blade on a socket, iron butt shoe. Cut: blade outline and diamond bevels. Added: midrib, collars, pegs, two grip rings. "
             "Symmetry: blade mirrored in z. Lies flat along x.")
    t = tags("spear", ["lance", "pike", "viking spear", "polearm"], "held", {"Iron": "iron", "Wood": "lumber"})
    return about, t, [L("Iron", sock + blade, .4, 1), L("Wood", wood, .75)]

# ---------------------------------------------------------------- helmet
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
    eye = dict(axis="z")
    spect = grp("Spectacles", [
        cyl("o", [0, Y0-.06, 0], R+.012, .2, STEEL), cyl("i", [0, Y0-.06, 0], R-.004, .3, STEEL, mode="sub"),
        grp("outline", [S("cylinder", "loop", [.049, Y0-.040, .12], [.106, .2, .092], STEEL, axis="z", mirror="x"),
                        box("bridge", [0, Y0-.02, .12], [.06, .03, .2], STEEL),
                        box("nose", [0, Y0-.072, .12], [.040, .115, .2], STEEL, round=0),
                        ], mode="intersect"),
        S("cylinder", "eye_hole", [.048, Y0-.040, .12], [.068, .2, .054], IRON_D, axis="z", mirror="x", mode="sub"),
        box("nose_flare", [.042, Y0-.125, .12], [.04, .08, .2], STEEL, rotate=[0, 0, -12], mirror="x", mode="sub")])
    nose = box("nose_ridge", [0, Y0-.062, R+.011], [.012, .10, .012], STEEL_L, round=.3)
    iron += [spect, nose,
             grp("Eye_rivets", [ball("rivet", [.089, Y0-.040, math.sqrt((R+.012)**2-.089**2)], .011, STEEL_L), ball("rivet2", [.018, Y0-.012, R+.012], .011, STEEL_L)], mirror="x")]
    # cheek plates: a side slice of a slightly smaller ring, tapering down to a rounded tip that sweeps forward
    cheek = grp("Cheeks", [grp("side", [
        cyl("o", [0, Y0-.08, 0], R+.008, .2, IRON_L), cyl("i", [0, Y0-.08, 0], R-.008, .3, IRON_L, mode="sub"),
        cyl("sweep", [.1, Y0-.012, .074], .158, .2, IRON_L, axis="x", mode="intersect"),
        box("under_brow", [.1, Y0-.11, 0], [.2, .2, .3], IRON_L, mode="intersect"),
        cyl("front_scoop", [.1, Y0-.108, .172], .122, .2, IRON_L, axis="x", mode="sub"),
    ])], mirror="x")
    cheek_riv = grp("Cheek_rivets", [ball("r", [R+.006, Y0-.042, .030], .012, STEEL_L), ball("r2", [R+.006, Y0-.042, -.020], .012, STEEL_L)], mirror="x")
    # neck guard: the back of a flaring cone
    neck = grp("Neck_guard", [lathe("o", [0, Y0-.075, 0], [[R+.040, -.060], [R+.018, -.025], [R+.006, .025], [R+.004, .068]], IRON),
                              lathe("i", [0, Y0-.075, 0], [[R+.025, -.080], [R+.003, -.025], [R-.009, .025], [R-.012, .09]], IRON, mode="sub"),
                              box("back", [0, Y0-.08, -.135], [.4, .3, .20], IRON, mode="intersect"),
                              box("centre_cut", [0, Y0-.16, -.15], [.012, .06, .1], IRON, mode="sub")])
    iron += [cheek, cheek_riv, neck]
    about = ("Mass: rounded conical dome, hollow. Cut: eye holes and nose taper in the spectacle guard, scooped cheek plates, notched flaring neck guard. Added: brow, crest and side bands, rivets, knob. "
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
    t = tags("shield", ["round shield", "viking shield", "wooden shield", "buckler"], "held", {"Wood": "lumber", "Iron": "iron"})
    return about, t, [L("Wood", wood, .8), L("Iron", iron, .45, 1)]

def shield_painted():
    RED, CREAM, DARK = "#b4503a", "#e2cf9e", "#3a1f18"
    W, O = .030, .045
    strands = [(x, y, a, b) for x, y, a, b in [(.235, .165, .105, .085), (.235, -.165, .105, .085), (.235, 0, .100, .110), (.235, 0, .045, .270)]]
    def ring_paint(n, s, w, col, clip=None, top=0.0):
        x, y, a, b = s
        top = top or (.0215 if col == CREAM else .020)
        z, d = (top+.010)/2, top-.010
        kids = [S("cylinder", "o", [x, CY+y, z], [2*a+w, d, 2*b+w], col, axis="z"), S("cylinder", "i", [x, CY+y, z], [2*a-w, .2, 2*b-w], col, axis="z", mode="sub")]
        if clip: kids.append(box("clip", [clip[0], CY+clip[1], z], [.052, .052, .1], col, mode="intersect"))
        return grp(n, kids)
    paint = []
    for i, s in enumerate(strands):
        paint += [ring_paint(f"edge{i}", s, O, DARK), ring_paint(f"band{i}", s, W, CREAM)]
    # crossings: walk each strand, give it the top at every other one
    pts = lambda s, n=1440: [(s[0]+s[2]*math.cos(2*math.pi*k/n), s[1]+s[3]*math.sin(2*math.pi*k/n)) for k in range(n)]
    crosses = []
    for i in range(len(strands)):
        for j in range(i+1, len(strands)):
            x, y, a, b = strands[j]; P = pts(strands[i])
            f = [((px-x)/a)**2+((py-y)/b)**2-1 for px, py in P]
            for k in range(len(P)):
                if (f[k] < 0) != (f[k-1] < 0): crosses.append((i, j, P[k], k))
    over = {}
    for i in range(len(strands)):
        x, y, a, b = strands[i]
        mine = sorted([(math.atan2((c[2][1]-y)/b, (c[2][0]-x)/a), n) for n, c in enumerate(crosses) if i in c[:2]])
        for m, (_, n) in enumerate(mine):
            over.setdefault(n, i if m % 2 == 0 else (crosses[n][0]+crosses[n][1]-i))
    for n, (i, j, p, _) in enumerate(crosses):
        top = over[n]
        if top == i:  # j was painted later: put i back on top here
            paint += [ring_paint(f"over_edge{n}", strands[i], O, DARK, p, .0225), ring_paint(f"over{n}", strands[i], W, CREAM, p, .0235)]
    knot = [{**g, "mirror": "x"} for g in paint]
    wood = planks([RED, "#aa4a34", "#bc583d", "#a34531"], n=6) + handle() + knot
    straps = [box("strap_h", [0, CY, .0225], [2*RS-.06, .016, .008], IRON_D),
              box("strap_v", [0, CY, .0228], [.016, 2*RS-.06, .008], IRON_D),
              grp("Back_nails", [ball("nail", [.19, CY, -.069], .022, STEEL)], mirror="x")]
    iron = rim(14) + straps + boss(.084)
    about = ("Mass: round board of six red planks. Cut: plank gaps. Added: two mirrored painted interlace knots, barely raised, of cream rings with dark edges, over and under at each crossing. Added: iron rim with rivets, thin cross irons, boss, grip on the back. "
             "Symmetry: knot mirrored in x; stands upright facing +z.")
    t = tags("shield", ["painted shield", "viking shield", "round shield", "war shield"], "held",
             {"Wood": {"material": "lumber", "finish": ["painted"]}, "Iron": "iron"})
    return about, t, [L("Wood", wood, .7), L("Iron", iron, .45, 1)]

PIECES = {"sword": "weapons/sword", "axe_bearded": "weapons/axe_bearded", "axe_broad": "weapons/axe_broad", "spearhead": "weapons/spearhead", "spear": "weapons/spear",
          "helmet_cheek": "armour/helmet_cheek", "shield_plain": "weapons/shield_plain", "shield_painted": "weapons/shield_painted"}
if __name__ == "__main__":
    for i in sys.argv[1:] or PIECES:
        about, t, layers = globals()[i]()
        (ROOT/"norse/props"/PIECES[i]/"candidates/c01.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1))
