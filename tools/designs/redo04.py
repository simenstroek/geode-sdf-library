"""REDO04: everyday, food and vehicles redo (beach ball ... bus).
Usage: python tools/designs/redo04.py [type[:cNN] ...]   (writes candidates/cNN.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

DIRS = {"beach_ball": "everyday/props/toys/beach_ball", "smartphone": "everyday/props/tech/smartphone", "soda_can": "food/props/food/soda_can",
        "star": "everyday/props/decor/star", "cardboard_box": "everyday/props/containers/cardboard_box", "saw": "everyday/props/tools/saw",
        "tape_roll": "everyday/props/tools/tape_roll", "alarm_clock": "everyday/props/household/alarm_clock", "honey_pot": "food/props/food/honey_pot",
        "birdcage": "everyday/props/decor/birdcage", "truck": "vehicles/props/vehicles/truck", "bus": "vehicles/props/vehicles/bus"}
FUN = {}
def design(t, c):
    def f(fn): FUN.setdefault(t, {})[c] = fn; return fn
    return f
def r4(v): return round(float(v), 5)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def old(t):
    """The present tags: what the game depends on."""
    return json.loads((ROOT / DIRS[t] / "meta.json").read_text(encoding="utf-8"))["tags"]
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def spl(n, pts, c, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}

def plane(n, normal, point, c, big, **k):
    """Intersect cutter: keeps the side of the plane through `point` that lies against `normal`."""
    l = math.hypot(*normal); nx, ny, nz = (q/l for q in normal)
    ctr = [p-v*big/2 for p, v in zip(point, (nx, ny, nz))]
    return box(n, P(*ctr), [r4(big)]*3, c, rotate=P(-math.degrees(math.asin(max(-1, min(1, ny)))), math.degrees(math.atan2(nx, nz)), 0), mode="intersect", **k)
def poly(n, pts, z0, z1, c, **k):
    """Convex outline [(x, y)] (either winding) extruded from z0 to z1."""
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; w, h = max(xs)-min(xs), max(ys)-min(ys); big = 2.2*max(w, h, z1-z0)
    kids = [box("body", P((max(xs)+min(xs))/2, (max(ys)+min(ys))/2, (z0+z1)/2), P(w, h, z1-z0), c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        if abs(dx) < 1e-6 or abs(dy) < 1e-6: continue
        ang = math.degrees(math.atan2(-dx, dy)); l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l
        kids.append(box(f"edge{i}", P((a[0]+b[0])/2-nx*big/2, (a[1]+b[1])/2-ny*big/2, (z0+z1)/2), P(big, big, big), c, rotate=[0, 0, r4(ang)], mode="intersect"))
    return grp(n, kids, **k)
def rrect(n, w, h, r, z0, z1, c, at=(0, 0, 0), rd=0, **k):
    """Rectangle w x h (x-y) with corner radius r, extruded from z0 to z1."""
    z, d = (z0+z1)/2, z1-z0
    return grp(n, [box("wide", P(0, 0, z), P(w, h-2*r, d), c), box("tall", P(0, 0, z), P(w-2*r, h, d), c),
                   *[cyl(f"corner{i}", P(sx*(w/2-r), sy*(h/2-r), z), r4(r), r4(d), c, axis="z", round=rd) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]], at=P(*at), **k)

# ================================================================ BEACH BALL
@design("beach_ball", "c02")
def beach_ball():
    R = .2; WHITE, RED, YEL, BLUE, GROOVE = "#f4f2ea", "#e0362c", "#f6c21c", "#2182d6", "#d9d5c8"
    def gore(n, a, col, rr, gap):
        # a 60 degree slice of a sphere, its two cut faces drawn back by `gap` for the welded seam
        planes = [plane(f"side{s}", (cs(a+s*120), 0, -sn(a+s*120)), (cs(a+s*120)*-gap, 0, -sn(a+s*120)*-gap), col, 3*R) for s in (-1, 1)]
        return grp(n, [ball("skin", [0, 0, 0], r4(2*rr), col), *planes])
    cap = lambda n, col, rr, r, s: grp(n, [ball("skin", [0, 0, 0], r4(2*rr), col), cyl("disc", [0, s*R, 0], r, .08, col, mode="intersect")])
    core = [ball("core", [0, 0, 0], r4(2*R-.008), GROOVE)]
    white = core + [gore(f"w{i}", i*120+60, WHITE, R, .0016) for i in range(3)]
    col = [gore(f"g{i}", i*120, c, R+.0002, .0016) for i, c in enumerate((RED, YEL, BLUE))]
    # pole patches and the valve, a short stopper in its collar, on a white gore near the top
    white += [cap("top_patch", WHITE, R+.0022, .037, 1), cap("foot_patch", WHITE, R+.0022, .037, -1)]
    va, vt = 30, 33          # azimuth, degrees from the top
    u = (sn(vt)*sn(va), cs(vt), sn(vt)*cs(va)); at = lambda d: P(*(q*d for q in u))
    white += [rod("valve_collar", at(R-.008), at(R+.004), .017, "#dcd9cf", .5), rod("valve_stem", at(R), at(R+.012), .0085, "#b9b6ae", .25),
              rod("valve_plug", at(R+.009), at(R+.0145), .0105, "#d5d2c8", .5)]
    tilt = lambda k: [grp("tilted", [grp("turned", k, rotate=[0, -25, 0])], at=[0, R+.0022, 0], rotate=[24, 0, 0])]
    about = "Mass: a 40 cm ball of six welded gores, white between red, yellow and blue. Cut: a seam groove between all gores. Added: a round patch at each pole, a valve with collar and stopper. Tipped toward the front so the top patch shows."
    return about, old("beach_ball"), [L("Plastic", tilt(white), .35), L("Plastic_panels", tilt(col), .35)]

# ================================================================ SMARTPHONE
@design("smartphone", "c02")
def smartphone():
    W, H, D, R = .0755, .152, .0088, .012; y = H/2+.0004
    FRAME, BACK, DARK, GLASS, LENS = "#c2c8d2", "#5b7cb0", "#14161b", "#0d121c", "#1a2740"
    zf, zb = D/2, -D/2
    body = [rrect("frame", W, H, R, zb+.0006, zf-.0006, FRAME),
            rrect("back", W-.0022, H-.0022, R-.0011, zb, zb+.002, BACK),
            rrect("lip", W-.0012, H-.0012, R-.0006, zf-.002, zf, FRAME),
            rrect("glass_seat", W-.004, H-.004, R-.002, zf-.0012, zf+.01, DARK, mode="sub")]
    # antenna breaks in the frame, port, speaker holes, earpiece slit
    body += [box("antenna", [0, .058, 0], [W+.01, .0012, .0052], "#565c66", mode="sub") | {"mode": "seam", "blend": .0005}]
    body += [box("antenna_low", [0, -.058, 0], [W+.01, .0012, .02], "#565c66", mode="seam", blend=.0005)]
    body += [rrect_y("port", .0105, .0034, .0017, -H/2, .009, DARK)]
    body += [cyl("speaker", [.0185, -H/2, 0], .0011, .008, DARK, mode="sub", repeat=lin(5, 1, 1, .0036, 0, 0)),
             cyl("mic", [-.0185, -H/2, 0], .0011, .008, DARK, mode="sub", repeat=lin(5, 1, 1, .0036, 0, 0))]
    # side keys, each in its shallow seat
    def key(n, side, yy, ln): return [rrect_x(n, .0042, ln, .002, side*(W/2+.0002), .0022, "#aab0bb", yy)]
    body += [*key("power", 1, .024, .022), *key("vol_up", -1, .034, .014), *key("vol_down", -1, .016, .014), *key("switch", -1, .051, .007)]
    # camera island: a raised rounded square, two lens barrels, flash and sensor
    ix, iy = .0165, .0505
    body += [rrect("island", .033, .034, .009, zb-.0022, zb+.001, "#7493c4", at=(ix, iy, 0)),
             rrect("island_step", .030, .031, .0078, zb-.0028, zb-.0018, "#6483b6", at=(ix, iy, 0))]
    lens = []
    for i, (lx, ly) in enumerate(((ix+.0068, iy+.0075), (ix+.0068, iy-.0075))):
        body += [grp(f"barrel{i}", [cyl("o", [0, 0, 0], .0064, .0026, "#b9bfca", axis="z", round=.25), cyl("i", [0, 0, -.001], .0048, .003, DARK, axis="z", mode="sub")], at=P(lx, ly, zb-.0036))]
        lens += [ball(f"lens{i}", P(lx, ly, zb-.0031), [.0094, .0094, .0036], LENS), ball(f"glint{i}", P(lx-.0014, ly+.0016, zb-.0047), [.0022, .0022, .001], "#7f9cd6")]
    body += [cyl("flash", P(ix-.0075, iy+.007, zb-.0029), .0032, .0012, "#f3e3b0", axis="z", round=.3),
             cyl("sensor", P(ix-.0075, iy-.0065, zb-.0029), .0022, .0012, DARK, axis="z", round=.3)]
    # the glass: inset, black, with a pill shaped cut-out for the front camera and a soft slanting reflection
    zg = zf-.0001
    screen = [rrect("glass", W-.0046, H-.0046, R-.0023, zf-.0016, zg, GLASS),
              rrect("island_hole", .0215, .0072, .0036, zf-.01, zf+.01, GLASS, at=(0, H/2-.0105, 0), mode="sub"),
              poly("reflect", [(-.031, .012), (-.031, .03), (.006, .068), (.019, .068)], zg-.0004, zg+.00012, "#1d2a40"),
              poly("reflect_thin", [(-.031, .002), (-.031, .007), (.028, .068), (.0232, .068)], zg-.0004, zg+.00012, "#18233a")]
    body += [rrect("front_island", .021, .0067, .0033, zf-.0019, zf-.0002, "#05060a", at=(0, H/2-.0105, 0)),
             ball("selfie", P(.0062, H/2-.0105, zf-.0003), [.004, .004, .0012], "#24365c"),
             rrect("earpiece", .012, .0016, .0008, zf-.001, zf+.0003, "#3b4049", at=(0, H/2-.0017, 0))]
    wrap = lambda k: [grp("phone", k, at=[0, y, 0])]
    about = "Mass: a slim rounded slab, a metal-coloured frame with a lip. Cut: glass seat, antenna lines, charging port, speaker and microphone holes. Added: inset black glass with a camera pill, four side keys, a raised camera island with two lens barrels, flash and sensor."
    return about, old("smartphone"), [L("Plastic", wrap(body), .35), L("Clear_glass_screen", wrap(screen + lens), .05)]
def rrect_y(n, w, d, r, y, depth, c):
    """A stadium-shaped hole up into the bottom edge."""
    return grp(n, [box("mid", [0, 0, 0], [w-2*r, depth, d], c), cyl("end", [w/2-r, 0, 0], r, depth, c, mirror="x")], at=P(0, y, 0), mode="sub")
def rrect_x(n, d, ln, r, x, t, c, y):
    """A stadium-shaped key standing out of a side."""
    return grp(n, [box("mid", [0, 0, 0], [t, ln-d, d], c), *[cyl(f"end{i}", [0, s*(ln/2-d/2), 0], d/2, t, c, axis="x", round=.15) for i, s in enumerate((1, -1))]], at=P(x, y, 0))

# ================================================================== SODA CAN
@design("soda_can", "c02")
def soda_can():
    RED, RED_D, AL, AL_L, AL_D = "#d4222a", "#a5141f", "#c3c8cf", "#e4e7ea", "#878d96"
    R = .033
    torus = lambda n, y, ro, t, c: grp(n, [cyl("o", [0, 0, 0], ro, t, c, round=1), cyl("i", [0, 0, 0], ro-t, .02, c, mode="sub")], at=[0, y, 0])
    body = [lathe("sleeve", [0, .0575, 0], [[.0262, -.0535], [.0303, -.0505], [.0327, -.0465], [R, -.042], [R, .040], [.0326, .044], [.0302, .0495], [.0281, .0535]], RED),
            # silver foot: chime and the ring it stands on
            lathe("foot", [0, .0052, 0], [[.0232, -.0052], [.0256, -.004], [.0270, -.0015], [.0262, .0052]], AL),
            ball("dish", [0, -.0085, 0], [.044, .032, .044], AL_D, mode="sub"),
            # silver neck and the double seamed rim
            lathe("neck", [0, .1135, 0], [[.02815, -.003], [.0270, .0005], [.0268, .0045]], AL),
            torus("seam_rim", .1189, .0286, .0031, AL_L), cyl("rim_wall", [0, .1176, 0], .0270, .0034, AL),
            cyl("countersink", [0, .122, 0], .0246, .0092, AL_D, mode="sub", round=.1),
            cyl("lid_panel", [0, .1170, 0], .0222, .0022, AL, round=.5),
            torus("panel_bead", .11805, .0198, .0012, AL_L)]
    # the opening: a raised score line round a teardrop, still shut
    ytop = .1181
    body += [grp("mouth", [cyl("o", [0, 0, .0105], .0083, .0012, AL_L, round=.4), cyl("i", [0, 0, .0105], .0071, .01, AL_L, mode="sub")], at=[0, ytop, 0]),
             cyl("mouth_field", [0, ytop-.0002, .0105], .0071, .0008, "#aeb4bc", round=.3)]
    # pull tab: a flat loop lying over the back half, its nose on the mouth, riveted in the middle
    tab = [box("plate", [0, 0, -.0045], [.0128, .0018, .019], AL_L), cyl("heel", [0, 0, -.014], .0064, .0018, AL_L, round=.3), cyl("nose", [0, 0, .005], .0064, .0018, AL_L, round=.3),
           cyl("loop_hole", [0, 0, -.0095], .0040, .01, AL_D, mode="sub"), box("loop_hole_mid", [0, 0, -.0078], [.008, .01, .0034], AL_D, mode="sub")]
    body += [grp("tab", tab, at=[0, ytop+.0022, 0], rotate=[-3, 0, 0]), ball("rivet", [0, ytop+.0028, 0], [.0064, .0026, .0064], AL_L), cyl("rivet_foot", [0, ytop+.001, 0], .0026, .0024, AL)]
    about = "Mass: a turned aluminium can, plain red with silver foot, neck and top. Cut: dished base, countersunk lid. Added: double-seamed rim, lid bead, scored mouth, pull tab with its loop and rivet."
    return about, old("soda_can"), [L("Aluminium", body, .28, 1)]

# ====================================================================== STAR
@design("star", "c02")
def star():
    Y1, Y2, Y3 = "#ffd024", "#ffe050", "#f8bc12"
    R, r, tz, iz, h = .212, .094, .017, .024, .058
    cy = R*cs(36)+.004
    pt = lambda a, rr, z: (rr*cs(a), rr*sn(a), z)
    def face(n, A, B, C, c):
        u = [b-a for a, b in zip(A, B)]; v = [b-a for a, b in zip(A, C)]
        nn = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        if nn[2]*A[2] < 0: nn = [-q for q in nn]
        return plane(n, nn, A, c, .5, blend=.003)
    arms = []
    for k in range(5):
        a = 90+72*k; T = pt(a, R, tz); I0, I1 = pt(a-36, r, iz), pt(a+36, r, iz)
        cut = .009       # the tip is rounded off and capped with a button
        def lerp(p, q, t): return tuple(p[j]+(q[j]-p[j])*t for j in range(2))
        e0, e1 = lerp(T, I0, cut/(R-r)), lerp(T, I1, cut/(R-r))
        O = pt(a+180, .006, 0)
        kids = [poly("foot", [O[:2], I0[:2], e0, e1, I1[:2]], -h-.004, h+.004, Y1)]
        for s in (1, -1):
            A = (0, 0, s*h); Tz = (T[0], T[1], s*tz)
            for j, I in enumerate((I0, I1)):
                kids.append(face(f"face{s}{j}", A, Tz, (I[0], I[1], s*iz), Y2 if j == 0 else Y3))
        arms.append(grp(f"arm{k}", kids))
        m = pt(a, R-.010, 0)
        arms.append(ball(f"tip{k}", P(m[0], m[1], 0), P(.0125, .0125, 2*tz+.001), Y2, blend=.004))
    about = "Mass: a fat five-point star, puffed to a point in the middle of each face. Cut: ten flat facets a side that meet in crisp ridges and valleys. Added: rounded button tips. Stands on two points."
    return about, old("star"), [L("Gold", [grp("star", arms, at=[0, r4(cy), 0])], .3, 1)]

# ============================================================= CARDBOARD BOX
@design("cardboard_box", "c02")
def cardboard_box():
    W, H, D, t = .40, .29, .30, .009
    KR, KR_L, KR_D, CUT, TAPE, TAPE_E = "#c4945a", "#d3a56c", "#9c7040", "#8a6136", "#a8844e", "#c7a773"
    walls = [box("shell", [0, H/2, 0], [W, H, D], KR, round=.012),
             box("hollow", [0, H/2+t+.05, 0], [W-2*t, H+.1, D-2*t], KR_D, mode="sub"),
             # creases: the glued corner lap, the bottom folds
             box("lap", [-W/2+.03, H/2, -D/2], [.003, H+.1, .012], KR_D, mode="seam", blend=.002),
             box("bottom_fold", [0, .008, 0], [W+.1, .0028, D+.1], KR_D, mode="seam", blend=.0018),
             # corrugated cut edge at the rim
             cyl("flute_f", [0, H, D/2-t/2], .0024, .022, CUT, mode="sub", repeat=lin(42, 1, 1, .009, 0, 0)),
             grp("flutes_side", [cyl("flute", [0, H, 0], .0024, .022, CUT, repeat=lin(1, 1, 31, 0, 0, .009))], at=[W/2-t/2, 0, 0], mode="sub", mirror="x"),
             cyl("flute_b", [0, H, -D/2+t/2], .0024, .022, CUT, mode="sub", repeat=lin(42, 1, 1, .009, 0, 0)),
             # hand holes in the ends
             grp("hand", [box("mid", [0, 0, 0], [.04, .034, .066], CUT), cyl("end", [0, 0, .033], .017, .04, CUT, axis="x", mirror="z")], at=[W/2, H*.70, 0], mode="sub", mirror="x"),
             box("floor_slit", [0, t, 0], [W-.03, .012, .004], CUT, mode="sub")]
    # tape: along the bottom and up both ends, and a torn half on the front
    walls += [grp("tape_end", [box("strip", [0, .045, 0], [.0022, .09, .062], TAPE),
                              *[poly_z(f"tear{i}", z, .09, .0022, TAPE) for i, z in enumerate((-.022, 0, .022))]], at=[W/2+.0006, 0, 0], mirror="x"),
              box("tape_bottom", [0, .0012, 0], [W, .0024, .062], TAPE),
              box("tape_shine", [W/2+.0014, .042, .012], [.0012, .078, .006], TAPE_E, mirror="x"),
              # this way up: two plain raised arrows
              grp("arrow", [box("stem", [0, 0, 0], [.012, .036, .003], KR_D), poly("head", [(-.017, .017), (.017, .017), (0, .042)], -.0015, .0015, KR_D),
                            box("base", [0, -.027, 0], [.03, .007, .003], KR_D)], at=[W/2-.065, H*.60, D/2+.0004], repeat=lin(2, 1, 1, .046, 0, 0))]
    # the four flaps: each hangs on its crease and stands open at its own angle
    def flap(n, hinge, turn, lean, width, length, colour, tape=False):
        k = [box("leaf", [0, length/2, 0], [width, length, t], colour, round=.01),
             cyl("flutes", [0, length, 0], .0024, .03, CUT, mode="sub", repeat=lin(int((width-.012)/.009), 1, 1, .009, 0, 0)),
             box("crease", [0, .007, 0], [width+.02, .0026, t+.001], KR_D, mode="seam", blend=.0018)]
        if tape:
            k += [box("tape", [0, length-.022, 0], [.062, .046, t+.0018], TAPE), box("shine", [.014, length-.022, 0], [.006, .044, t+.003], TAPE_E)]
        return grp(n, [grp("leaning", k, rotate=[r4(lean), 0, 0])], at=P(*hinge), rotate=[0, turn, 0])
    top = H-.001
    flaps = [flap("front", (0, top, D/2-t/2), 0, 62, W-.008, .147, KR_L, True),
             flap("back", (0, top, -D/2+t/2), 180, 16, W-.008, .147, KR_L, True),
             flap("right", (W/2-t/2, top, 0), 90, 28, D-.026, .140, KR),
             flap("left", (-W/2+t/2, top, 0), -90, 22, D-.026, .140, KR)]
    tg = old("cardboard_box")
    tg["parts"]["flaps"].update(pivot=[0, r4(top), r4(D/2-t/2)])
    about = "Mass: an open corrugated carton, 40 x 29 x 30 cm. Cut: hollow inside, hand holes in the ends, fluted cut edges, creases, the bottom flap slit. Added: four flaps standing open at different angles, parcel tape with torn ends, two raised this-way-up arrows."
    return about, tg, [L("Cardboard", walls, .92), L("Cardboard_flaps", flaps, .92)]
def poly_z(n, z, y, t, c):
    """A tooth of torn tape standing on the end of a box (in the y-z plane)."""
    return grp(n, [box("t", [0, 0, 0], [t, .0156, .0156], c, rotate=[45, 0, 0])], at=[0, y, z])

# ======================================================================= SAW
@design("saw", "c02")
def saw():
    ST, ST_L, ST_D, WD, WD_L, WD_D, BR, BR_D = "#b9c0c8", "#d6dbe0", "#737a84", "#a9642c", "#c07a3a", "#7c441c", "#d6a83a", "#8a6a1c"
    y0 = .0125                     # tooth line
    x0, x1 = -.262, .128           # toe, heel
    tz = .0042                     # blade thickness
    blade = [poly("plate", [(x0, y0), (x1, y0), (x1+.02, .128), (x1-.03, .128), (x0, .062)], -tz/2, tz/2, ST),
             cyl("hang_hole", [x0+.024, .038, 0], .0068, .02, ST_D, axis="z", mode="sub")]
    pitch = .0125; n = int((x1-x0-.004)/pitch)
    tooth = [(-pitch*.52, .0012), (pitch*.52, .0012), (pitch*.36, -.0122)]
    for s in (0, 1):                       # set teeth: every other one bent to its side
        m = len(range(s, n, 2))
        blade.append(grp(f"teeth{s}", [poly("tooth", tooth, -tz/2, tz/2, ST_L)], at=P(x0+.004+pitch*(s+(m-1))+pitch/2, y0, (s*2-1)*.0013), repeat=lin(m, 1, 1, 2*pitch, 0, 0)))
    blade += [poly("ground_edge", [(x0+.002, y0+.001), (x1, y0+.001), (x1, y0+.012), (x0+.002, y0+.0075)], -tz/2-.0003, tz/2+.0003, ST_L)]
    # the handle: a closed wooden grip behind the heel, with two horns, built flat and rounded
    w = .026
    def piece(nm, pts, c=WD, th=w, **k): return poly(nm, pts, -th/2, th/2, c, **k)
    def hole(nm, a, b, r, c):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); ux, uy = -dy/l*r, dx/l*r
        return grp(nm, [piece("mid", [(a[0]+ux, a[1]+uy), (b[0]+ux, b[1]+uy), (b[0]-ux, b[1]-uy), (a[0]-ux, a[1]-uy)], c, .06),
                        cyl("a", [a[0], a[1], 0], r, .06, c, axis="z"), cyl("b", [b[0], b[1], 0], r, .06, c, axis="z")], mode="sub", blend=.005)
    def cut(nm, x, y, r, bl=.003): return cyl(nm, [x, y, 0], r, .06, WD_L, axis="z", mode="sub", blend=bl)
    handle = [piece("body", [(.092, .040), (.142, .029), (.214, .029), (.237, .050), (.240, .112), (.218, .150), (.182, .163), (.130, .156), (.092, .106)]),
              piece("horn_top", [(.190, .162), (.232, .174), (.252, .176), (.252, .162), (.222, .134), (.190, .134)]),
              piece("horn_low", [(.200, .029), (.246, .014), (.267, .012), (.266, .026), (.232, .060), (.200, .060)]),
              cyl("tip_top", [.250, .169, 0], .0072, w, WD, axis="z", round=.4), cyl("tip_low", [.264, .019, 0], .0072, w, WD, axis="z", round=.4),
              cut("scoop_top", .256, .141, .0225), cut("scoop_low", .262, .050, .0245),
              hole("grip_hole", (.193, .070), (.182, .118), .0205, WD_D),
              cut("finger1", .2105, .083, .0072, .004), cut("finger2", .2065, .106, .0072, .004),
              box("kerf", [.11, .08, 0], [.075, .125, tz+.001], WD_D, mode="sub"),
              piece("carve", [(.103, .048), (.140, .040), (.155, .064), (.154, .130), (.130, .142), (.104, .110)], WD_D, w+.001, mode="seam", blend=.0022),
              ]
    screws = []
    for i, (x, y) in enumerate(((.117, .060), (.142, .056), (.133, .098), (.146, .128))):
        screws += [grp(f"screw{i}", [cyl("head", [0, 0, 0], .0078, w+.0036, BR, axis="z", round=.12), box("slot", [0, 0, 0], [.016, .0026, w+.01], BR_D, rotate=[0, 0, 35+50*i], mode="sub")], at=[x, y, 0])]
    # shift the whole saw so it is centred on x and stands on y = 0
    shift = lambda k: [grp("saw", k, at=[.0, -.0003, 0])]
    about = "Mass: a tapering steel blade with a straight sloped back and a closed wooden grip with two horns. Cut: hang hole, finger grooves and thumb rest, carved line on the cheek, blade kerf. Added: thirty set teeth bent to both sides, ground edge, four slotted brass screws."
    return about, old("saw"), [L("Steel", shift(blade + screws), .3, 1), L("Wood_handle", shift(handle), .55)]

# ================================================================= TAPE ROLL
def ring_y(n, ro, ri, y0, y1, c, rd=0, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, y1-y0, c, round=rd), cyl("i", [0, 0, 0], ri, y1-y0+.05, c, mode="sub")], at=P(0, (y0+y1)/2, 0), **k)
def strip(n, pts, y0, y1, t, c):
    """A thin upright band along (x, z) points."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz)
        out.append(box(f"{n}{i}", P((a[0]+b[0])/2, (y0+y1)/2, (a[1]+b[1])/2), P(l, y1-y0, t), c, rotate=[0, r4(-math.degrees(math.atan2(dz, dx))), 0]))
        out.append(cyl(f"{n}_j{i}", P(b[0], (y0+y1)/2, b[1]), r4(t/2), r4(y1-y0), c))
    return out
@design("tape_roll", "c02")
def tape_roll():
    TP, TP_L, TP_D, KR, KR_D, IN = "#ddc27c", "#f1e2ae", "#b59750", "#a5763f", "#7d5528", "#ece7da"
    R, H = .055, .048
    core = [ring_y("tube", .0392, .0352, 0, H+.0012, KR, .12), ring_y("liner", .03545, .0344, .0012, H, IN),
            ring_y("glue_line", .03775, .0369, H, H+.0022, KR_D, mode="seam", blend=.0005),
            box("spiral_joint", [0, H/2, -.0355], [.0012, .075, .006], "#bdb6a4", rotate=[0, 0, 38], mode="seam", blend=.0005)]
    tape = [ring_y("wound", R, .039, .0007, H, TP, .14)]
    # the winding: fine grooves on both faces, the inner and outer wraps paler
    for i, r in enumerate((.0418, .0455, .049, .0522)):
        tape.append(ring_y(f"wrap{i}", r, r-.0006, -.02, H+.02, TP_D, mode="seam", blend=.0005))
    tape += [ring_y("gloss_top", .0537, .0515, H-.0004, H+.0003, TP_L), ring_y("band", R+.0004, R-.002, H*.62, H*.74, TP_L)]
    # the peeled end: it leaves the roll at the front and swings out, its grip folded over
    pts = [(R*cs(a), R*sn(a)) for a in (122, 108, 96)]
    pts = [(x*.996, z*.996) for x, z in pts] + [(.010, .0562), (.021, .0578), (.031, .0612), (.040, .0662), (.047, .0705)]
    tape += strip("tail", pts, .0007, H, .0016, TP_L)
    tape += strip("fold", [(.047, .0705), (.057, .0762)], .0007, H, .0028, "#caa85a")
    tape += [box("tear", [.0575, H*f, .0765], [.0075, .0075, .012], TP_D, rotate=[0, 0, 45], mode="sub") for f in (.0, .25, .5, .75, 1.0)]
    turn = lambda k: [grp("roll", k, at=[-.002, 0, -.009])]
    about = "Mass: a flat-lying roll of parcel tape on a cardboard tube. Cut: the winding lines on both faces, a spiral joint inside the tube, a torn zigzag end. Added: the peeled tail swinging off the roll with its folded grip."
    return about, old("tape_roll"), [L("Cardboard_core", turn(core), .9), L("Plastic", turn(tape), .2)]

# =============================================================== ALARM CLOCK
@design("alarm_clock", "c02")
def alarm_clock():
    RED, RED_D, ST, ST_L, ST_D, FACE, INK = "#d5312c", "#9c1c1a", "#b8bfc8", "#e2e6ea", "#6c737e", "#f6f1e2", "#1d1e22"
    cy, R = .083, .062
    def disc(n, z0, z1, r, c, rd=0, **k): return cyl(n, [0, cy, (z0+z1)/2], r, z1-z0, c, axis="z", round=rd, **k)
    def tor(n, z, ro, t, c, **k): return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=1), cyl("i", [0, 0, 0], ro-t, .05, c, axis="z", mode="sub")], at=[0, cy, z], **k)
    case = [disc("drum", -.027, .024, R, RED, .28),
            disc("face_well", .013, .05, .0525, RED_D, mode="sub"),
            disc("back_panel", -.05, -.0235, .047, RED_D, mode="sub"), disc("back_plate", -.0258, -.02, .045, RED, .2),
            disc("seam", -.014, -.0125, .08, RED_D, mode="seam", blend=.0009)]
    face = [disc("dial", .0122, .0152, .0528, FACE),
            box("minute_mark", [0, cy, .0153], [.0009, .0034, .0008], INK, repeat=rad(60, .0475, "z")),
            box("hour_mark", [0, cy, .0154], [.0028, .0105, .001], INK, repeat=rad(12, .0428, "z")),
            box("quarter_mark", [0, cy, .0155], [.0044, .0125, .0012], INK, repeat=rad(4, .0418, "z")),
            ring_z("alarm_dial", .0128, .0118, cy-.019, .0153, .0008, "#c9a648"),
            box("alarm_hand", [-.0045, cy-.0225, .0157], [.0016, .011, .0008], "#c9a648", rotate=[0, 0, -52]),
            cyl("alarm_pin", [0, cy-.019, .0157], .0018, .0015, INK, axis="z")]
    def hand(n, ang, ln, tail, w, z, c):
        return grp(n, [poly("blade", [(-w/2, -tail), (w/2, -tail), (w*.28, ln), (-w*.28, ln)], -.0006, .0006, c)], at=[0, cy, z], rotate=[0, 0, -ang])
    steel = [tor("bezel", .0222, .0602, .0085, ST_L), tor("bezel_in", .0208, .0538, .0028, ST),
             hand("hour", 305, .028, .007, .0055, .0176, INK), hand("minute", 58, .042, .009, .004, .0192, INK), hand("second", 212, .044, .013, .0018, .0206, RED),
             cyl("boss", [0, cy, .0196], .0046, .009, INK, axis="z", round=.3), cyl("cap", [0, cy, .0245], .0022, .002, ST_L, axis="z", round=.5),
             disc("arbor_hole", .0145, .0175, .0034, ST_D)]
    # two bells, each on its post, tipped outward; a screw on top
    def bell(n, s):
        k = [grp("dome", [ball("o", [0, 0, 0], [.063, .058, .050], ST_L), ball("i", [0, -.0035, 0], [.056, .054, .043], ST_D, mode="sub"),
                          box("cut", [0, -.05, 0], [.1, .1, .1], ST, mode="sub")], at=[0, 0, 0]),
             cyl("lip", [0, .0018, 0], .0318, .0036, ST, round=.6, repeat={"linear": [1, 1, 1], "steps": [0, 0, 0]}) if False else ring_y("lip", .0322, .0278, 0, .004, ST, .5),
             cyl("post", [0, .004, 0], .0042, .05, ST, round=.2), cyl("washer", [0, .0302, 0], .0085, .003, ST, round=.4),
             ball("screw", [0, .0332, 0], [.0095, .0075, .0095], ST_L)]
        return grp(n, k, at=P(s*.0425, cy+.0675, 0), rotate=[0, 0, -s*34])
    steel += [bell("bell_r", 1), bell("bell_l", -1)]
    # hammer between the bells, the carrying handle over them
    steel += [rod("hammer_stem", (0, cy+R-.004, 0), (0, cy+R+.026, 0), .0026, ST), cyl("hammer", [0, cy+R+.028, 0], .0062, .019, ST_D, axis="x", round=.35),
              cyl("hammer_collar", [0, cy+R+.0015, 0], .0065, .005, ST_D, round=.3)]
    hy = cy+R+.043
    pts = [(-.056, cy+R+.026), (-.052, cy+R+.047), (-.040, cy+R+.058), (-.02, cy+R+.0625), (.02, cy+R+.0625), (.040, cy+R+.058), (.052, cy+R+.047), (.056, cy+R+.026)]
    steel += [rod(f"handle{i}", (a[0], a[1], 0), (b[0], b[1], 0), .0038, ST_L, 1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    # feet: two splayed legs with ball ends, a little behind them
    for s in (1, -1):
        steel += [rod(f"foot{s}", (s*.033, cy-.048, .004), (s*.053, .0075, .012), .0058, ST, .2), ball(f"toe{s}", P(s*.0535, .0075, .0122), .015, ST_L),
                  cyl(f"collar{s}", P(s*.0345, cy-.052, .0045), .0085, .007, ST_D, rotate=[0, 0, r4(s*24)], round=.3),
                  rod(f"leg_back{s}", (s*.024, cy-.052, -.012), (s*.034, .006, -.030), .0045, ST_D, .5)]
    # the back: two wing keys, the setting knob, four screws
    def key(n, x, y, a):
        return grp(n, [cyl("pin", [0, 0, -.006], .0032, .012, ST, axis="z"), grp("wing", [cyl("o", [.0062, 0, 0], .0068, .0032, ST_L, axis="z", mirror="x", round=.3), cyl("i", [.0064, 0, 0], .0028, .02, ST, axis="z", mode="sub", mirror="x")], at=[0, 0, -.0135], rotate=[0, 0, a])], at=P(x, y, -.0255))
    steel += [key("wind_clock", .022, cy+.012, 20), key("wind_bell", -.022, cy+.012, -35),
              cyl("set_knob", [0, cy-.022, -.0295], .0085, .008, ST, axis="z", round=.2), cyl("set_grip", [0, cy-.022, -.0335], .0022, .003, ST_D, axis="z", repeat=rad(10, .0072, "z")),
              *[cyl(f"screw{i}", P(.036*cs(a), cy+.036*sn(a), -.026), .0028, .0016, ST_D, axis="z", round=.3) for i, a in enumerate((45, 135, 225, 315))],
              box("back_slot", [0, cy+.033, -.026], [.016, .0032, .004], INK)]
    about = "Mass: a round enamelled drum with a turned-in steel bezel. Cut: dial well, recessed back, case seam. Added: paper dial with sixty raised marks and an alarm dial, three hands, two hollow bells on posts, hammer, carrying handle, splayed ball feet, winding keys, setting knob and screws."
    return about, old("alarm_clock"), [L("Enamel", case, .3), L("Paper", face, .85), L("Steel", steel, .28, 1)]
def ring_z(n, ro, ri, y, z, t, c):
    return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z"), cyl("i", [0, 0, 0], ri, t+.01, c, axis="z", mode="sub")], at=P(0, y, z))

# ================================================================= HONEY POT
@design("honey_pot", "c02")
def honey_pot():
    GL, GL_D, GL_L, HO, HO_L, INSIDE = "#d98a1c", "#a8620f", "#eca52c", "#ffc62a", "#ffe071", "#8a4f10"
    BEE, DARK, WING = "#ffd020", "#2a1d12", "#e8f0f8"
    pot = [lathe("body", [0, .057, 0], [[.036, -.057], [.043, -.054], [.058, -.040], [.066, -.014], [.064, .010], [.054, .032], [.042, .044], [.040, .050], [.0465, .055], [.047, .057]], GL),
           ring_y("foot", .0445, .034, 0, .008, GL_D, .5), ring_y("lip", .0495, .036, .1085, .118, GL_L, .8),
           ring_y("neck_bead", .0445, .036, .0985, .104, GL_D, .9),
           lathe("hollow", [0, .070, 0], [[0, -.058], [.040, -.055], [.055, -.035], [.058, -.012], [.052, .012], [.0355, .032], [.0355, .06]], INSIDE, mode="sub"),
           ring_y("belly_groove", .09, .02, .0205, .022, GL_D, mode="seam", blend=.0012)]
    # poured-honey relief: a collar at the shoulder with rounded drips of unequal length running down
    prof = [(.0, .0360), (.017, .0552), (.043, .0655), (.067, .0645), (.089, .0545), (.101, .0432)]
    def rr(y):
        for (a, ra), (b, rb) in zip(prof, prof[1:]):
            if a <= y <= b: return ra+(rb-ra)*(y-a)/(b-a)
        return prof[-1][1]
    drips = [ring_y("collar", .0478, .037, .090, .1015, HO, .9),
             lathe("cap", [0, .0905, 0], [[.0555, -.0045], [.0553, 0], [.0492, .006], [.0430, .010]], HO)]
    K = 8
    for i, (a, low, w) in enumerate(((104, .062, .0088), (140, .050, .0082), (170, .052, .0085), (218, .073, .007), (262, .046, .009), (305, .066, .008), (345, .034, .0085), (33, .072, .0078), (68, .045, .0085))):
        ys = [.092, (.092+low)/2, low+.004]
        pts = [(K*(rr(y)-w*.28)*cs(a), K*y, K*(rr(y)-w*.28)*sn(a), K*w*f) for y, f in zip(ys, (.95, .55, .68))]
        drips.append(grp(f"drip{i}", [spl("run", pts, HO, blend=.01)], size=1/K, blend=.003))
        drips.append(ball(f"bead{i}", P((rr(low)-w*.1)*cs(a), low, (rr(low)-w*.1)*sn(a)), [w*1.75, w*2.1, w*1.75], HO, blend=.004))
    pot += drips + [lathe("hollow_again", [0, .070, 0], [[0, -.058], [.040, -.055], [.055, -.035], [.058, -.012], [.052, .012], [.0355, .032], [.0355, .06]], INSIDE, mode="sub")]
    # a patch of comb on the front, under the drips
    cells = [(0, .043), (-.0138, .035), (.0138, .035)]
    for i, (x, y) in enumerate(cells):
        belly = .0662 if y > .036 else .0645
        z = math.sqrt(belly**2-x*x)
        pot.append(grp(f"cell{i}", [S("polygon", "o", [0, 0, 0], [.0158, .006, .0158], HO_L, points=6, axis="z"), S("polygon", "i", [0, 0, .0012], [.0102, .006, .0102], GL_D, points=6, axis="z", mode="sub")],
                       at=P(x, y, z-.0012), rotate=[r4((.038-y)*520), r4(math.degrees(math.asin(x/rr(y)))), 0]))
    # lid: a shallow dome with a turned rim, the bee sitting on it
    lid = [cyl("plug", [0, .1145, 0], .0345, .013, GL_D, round=.1), cyl("flange", [0, .1215, 0], .0495, .008, GL, round=.6),
           lathe("dome", [0, .1305, 0], [[.043, -.006], [.038, .001], [.026, .007], [.012, .0095], [0, .010]], GL_L),
           ring_y("dome_ring", .033, .029, .131, .1345, GL_D, .7)]
    bee = [ball("abdomen", [0, 0, -.0095], [.0235, .0215, .029], BEE), ball("thorax", [0, .0016, .0062], [.019, .018, .017], DARK),
           *[grp(f"stripe{i}", [ball("o", [0, 0, -.0095], [.0243, .0223, .0298], DARK), box("cut", [0, 0, z], [.05, .05, .0042], DARK, mode="intersect")]) for i, z in enumerate((-.0085, -.0165))],
           ball("sting", [0, 0, -.0245], [.0055, .0055, .007], DARK),
           ball("head", [0, .0028, .0185], [.0175, .017, .0145], DARK), ball("face", [0, .0012, .0232], [.0125, .0105, .007], BEE),
           ball("eye", [.0052, .0052, .0235], [.0062, .007, .005], "#140c06", mirror="x"), ball("glint", [.0045, .0068, .0259], [.0019, .0019, .0014], "#ffffff", mirror="x"),
           rod("feeler", (.0032, .0095, .022), (.0085, .0195, .027), .0011, DARK, 1, mirror="x"), ball("feeler_tip", [.0088, .0202, .0274], .0042, DARK, mirror="x"),
           rod("leg_f", (.005, -.004, .009), (.0125, -.0112, .013), .0016, DARK, 1, mirror="x"), rod("leg_m", (.006, -.006, -.001), (.0145, -.0112, -.002), .0016, DARK, 1, mirror="x"),
           rod("leg_b", (.006, -.006, -.012), (.0135, -.0112, -.019), .0016, DARK, 1, mirror="x"),
           grp("wing", [ball("w", [.0145, 0, -.006], [.027, .0028, .0165], WING, rotate=[0, 28, 0]), ball("vein", [.0135, .0012, -.0052], [.019, .0012, .0022], "#b4c4d6", rotate=[0, 28, 0])], at=[.002, .0115, .002], rotate=[0, 0, 24], mirror="x")]
    lid.append(grp("bee", bee, at=[0, .1508, .002], rotate=[-4, 18, 0]))
    tg = old("honey_pot")
    about = "Mass: a turned golden pot on a foot ring, hollow, with a rolled lip. Cut: a belly groove. Added: a poured-honey collar with nine drips of unequal length, three comb cells on the front; a loose domed lid with a modelled bee on it."
    return about, tg, [L("Ceramic", [grp("pot", pot, size=.9)], .18), L("Ceramic_lid", [grp("lid", lid, size=.9)], .2)]

# ================================================================== BIRDCAGE
@design("birdcage", "c02")
def birdcage():
    B, B_L, B_D = "#d9aa3a", "#f0cb62", "#9a7422"
    WD, WD_D = "#a8743e", "#7a5028"
    Y, Y_D, Y_L, OR, EYE = "#ffd61e", "#e8a90c", "#ffe96a", "#ee8420", "#1c130a"
    R, y0, ys = .165, .058, .335           # cage radius, wall foot, shoulder
    w = .0036
    def hoop(n, y, ro, t, h, c=B): return ring_y(n, ro, ro-t, y-h/2, y+h/2, c, .5)
    brass = [  # the pan under the cage
            lathe("pan", [0, .032, 0], [[.170, -.020], [.184, -.012], [.186, .016], [.181, .030]], B),
            cyl("pan_well", [0, .075, 0], .170, .052, B_D, mode="sub"),
            hoop("pan_lip", .060, .187, .016, .010, B_L), hoop("pan_foot", .016, .188, .018, .010, B_L),
            cyl("bun", [.118, .0095, .118], .0165, .019, B_D, round=.6, mirror="xz"),
            *[ball(f"boss{i}", P(.186*cs(a), .038, .186*sn(a)), [.014, .014, .014], B_L) for i, a in enumerate(range(15, 360, 30))],
            # pull-out tray front
            box("drawer", [0, .037, .1825], [.11, .028, .012], B_L, round=.15), rod("pull", (-.016, .038, .192), (.016, .038, .192), .0042, B_D, 1),
            cyl("floor", [0, y0-.006, 0], .171, .008, B_D)]
    # wires: a full round of uprights, domed on top
    N = 32
    wires = [cyl("wire", [0, (y0+ys)/2-.004, 0], w, ys-y0+.008, B, repeat=rad(N, R))]
    door_a = 90
    brass += [grp("uprights", wires),
              grp("doorway_cut", [box("c", [0, .165, R], [.104, .165, .08], B_D, mode="add")], mode="sub") if False else box("door_gap", [0, .161, R], [.098, .168, .07], B_D, mode="sub")]
    brass += [hoop("hoop_foot", y0+.002, R+.006, .012, .012, B_L), hoop("hoop_mid", .158, R+.0045, .009, .0075) ]
    # the frieze at the shoulder: two hoops and a ring of small circles between them
    brass += [hoop("hoop_a", ys-.028, R+.006, .012, .009, B_L), hoop("hoop_b", ys+.006, R+.006, .012, .009, B_L)]
    for i in range(24):
        a = 360*(i+.5)/24
        brass.append(grp(f"curl{i}", [cyl("o", [0, 0, 0], .0188, .0062, B, axis="z"), cyl("i", [0, 0, 0], .0124, .02, B, axis="z", mode="sub")], at=P(R*cs(a), ys-.011, R*sn(a)), rotate=[0, r4(90-a), 0]))
    # the dome: sixteen half hoops through the crown
    top = .465
    for i in range(N//2):
        a = 180*i/(N//2)
        brass.append(grp(f"rib{i}", [S("cylinder", "o", [0, 0, 0], [2*(R+w), 2*w, 2*(top-ys+w)], B, axis="z"), S("cylinder", "i", [0, 0, 0], [2*(R-w), .03, 2*(top-ys-w)], B, axis="z", mode="sub"),
                                     box("upper", [0, .25, 0], [.5, .5, .1], B, mode="intersect")], at=[0, ys, 0], rotate=[0, a, 0]))
    brass += [hoop("hoop_dome", ys+.088, .1215, .009, .008),
              # crown cap, finial and hanging hook
              lathe("cap", [0, top+.006, 0], [[.046, -.012], [.040, -.002], [.022, .006], [.012, .016], [.016, .024], [.006, .034]], B_L),
              hoop("cap_rim", top-.006, .049, .02, .008, B), cyl("stem", [0, top+.047, 0], .0065, .02, B_D),
              grp("hook", [cyl("o", [0, 0, 0], .034, .011, B_L, axis="z", round=.5), cyl("i", [0, 0, 0], .0235, .03, B_L, axis="z", mode="sub"),
                           box("open", [-.03, -.022, 0], [.052, .038, .05], B_L, mode="sub")], at=[0, top+.083, 0]),
              ball("hook_tip", [-.0285, top+.0815, 0], .0135, B_L)]
    # the door: an arched frame with its own bars, two hinge knuckles and a latch
    z = R+.004
    door = [rod("jamb", (.048, .078, z), (.048, .205, z), .0065, B_L, .5, mirror="x"), rod("sill", (-.048, .080, z), (.048, .080, z), .0065, B_L, .5),
            grp("arch", [cyl("o", [0, 0, 0], .0545, .013, B_L, axis="z", round=.3), cyl("i", [0, 0, 0], .0415, .03, B_L, axis="z", mode="sub"), box("up", [0, .05, 0], [.14, .1, .05], B_L, mode="intersect")], at=[0, .205, z]),
            rod("door_bar", (.0, .080, z), (.0, .252, z), .0032, B), rod("door_bar_s", (.024, .080, z), (.024, .248, z), .0032, B, mirror="x"),
            rod("door_rail", (-.048, .158, z), (.048, .158, z), .0038, B), rod("door_rail2", (-.048, .205, z), (.048, .205, z), .0038, B),
            cyl("knuckle", [-.0505, .105, z+.001], .0085, .022, B_D, round=.3), cyl("knuckle2", [-.0505, .188, z+.001], .0085, .022, B_D, round=.3),
            box("latch", [.049, .15, z+.007], [.028, .009, .006], B_D, round=.2), ball("latch_knob", [.038, .15, z+.012], .010, B_D)]
    brass += door
    # seed cups and the swing hung from the crown
    for s in (1, -1):
        brass += [grp(f"cup{s}", [lathe("o", [0, 0, 0], [[.016, -.016], [.024, -.008], [.027, .016]], B_L), cyl("i", [0, .012, 0], .021, .026, B_D, mode="sub"), hoop("rim", .016, .029, .007, .006, B_L),
                                  box("arm", [s*.028, .004, 0], [.02, .008, .012], B)], at=[s*(R-.036), .128, .03])]
    brass += [rod("cord", (.04, .295, -.055), (.02, top-.012, 0), .0024, B_D, 1), rod("cord2", (-.04, .295, -.055), (-.02, top-.012, 0), .0024, B_D, 1),
              rod("crown_tie", (-.03, top-.012, 0), (.03, top-.012, 0), .004, B_D)]
    wood = [rod("perch", (-R, .158, 0), (R, .158, 0), .0095, WD, .15), rod("swing_bar", (-.052, .295, -.055), (.052, .295, -.055), .0075, WD_D, .3),
            cyl("peg", [R+.0055, .158, 0], .0135, .006, WD_D, axis="x", mirror="x", round=.3)]
    # the canary, side on to the viewer, sitting on the perch
    bird = [ball("body", [0, .040, -.004], [.056, .060, .074], Y, rotate=[-24, 0, 0]), ball("breast", [0, .034, .012], [.047, .049, .046], Y_L, blend=.012),
            ball("head", [0, .074, .020], [.042, .041, .041], Y, blend=.008),
            S("cylinder", "beak", [0, .0715, .0455], [.015, .020, .015], OR, axis="z", round=.1) | {"brush": "lathe", "profile": [[.0078, -.008], [.004, .003], [0, .010]], "axis": None},
            ball("eye", [.0176, .079, .030], [.0075, .0085, .0085], EYE, mirror="x"), ball("glint", [.021, .081, .032], .0026, "#ffffff", mirror="x"),
            ball("wing", [.0245, .043, -.012], [.013, .034, .052], Y_D, rotate=[-20, 0, 0], mirror="x"),
            ball("wing_tip", [.019, .032, -.038], [.009, .016, .032], Y_D, rotate=[-16, 0, 0], mirror="x"),
            box("tail", [0, .019, -.054], [.022, .0075, .056], Y_D, rotate=[-26, 0, 0], round=.3), box("tail_split", [0, .006, -.082], [.004, .03, .022], Y_D, rotate=[-26, 0, 0], mode="sub"),
            ball("crest", [0, .093, .014], [.014, .012, .02], Y_D, blend=.006),
            rod("shin", (.012, .022, .004), (.012, .008, .003), .0032, OR, 1, mirror="x"), rod("toe_f", (.012, .009, .002), (.014, .004, .0125), .0028, OR, 1, mirror="x"),
            rod("toe_b", (.012, .009, .002), (.012, .003, -.0095), .0028, OR, 1, mirror="x")]
    for q in bird:
        if q["name"] == "beak": q.pop("axis"); q.pop("size"); q.pop("round"); q["at"] = [0, .072, .046]; q["rotate"] = [90, 0, 0]
    feather = [grp("canary", [grp("big", bird, size=1.28)], at=[-.062, .1615, .012], rotate=[0, 52, 0])]
    about = "Mass: a round brass cage on a footed pan, a domed crown of wires. Cut: the doorway out of the uprights, the pan's well. Added: thirty-two uprights and sixteen dome hoops, frieze of curls between two bands, arched door with hinges and latch, pull tray, crown finial and hook, seed cups, wooden perch and swing, a canary."
    return about, old("birdcage"), [L("Brass", brass, .3, 1), L("Wood", wood, .7), L("Feather", feather, .85)]

# ============================================================= VEHICLE KIT
def side_view(n, pts, hw, c, **k):
    """Convex outline [(z, y)] extruded across the width (x = -hw..hw)."""
    return grp(n, [poly("profile", pts, -hw, hw, c)], rotate=[0, -90, 0], **k)
def top_view(n, hw, z0, z1, r, c, y0=-.5, y1=4.5, **k):
    return grp(n, [rrect("plan", 2*hw, z1-z0, r, y0-(y0+y1)/2, y1-(y0+y1)/2, c)], at=P(0, (y0+y1)/2, (z0+z1)/2), rotate=[90, 0, 0], **k)
def slab(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def side_hole(n, z, y, w, h, r, c, x=0, depth=4, **k):
    """A rounded rectangle cut along x."""
    return grp(n, [rrect("h", w, h, r, -depth/2, depth/2, c)], at=P(x, y, z), rotate=[0, 90, 0], **({"mode": "sub"} | k))
def wheel(i, x, z, R, W, dual=False):
    s = 1 if x > 0 else -1
    TY, TY_D, RIM, RIM_D, HUB = "#24262a", "#141518", "#c3c8cf", "#5a606a", "#8d939c"
    tyre = [cyl("tyre", [0, 0, 0], R, W, TY, axis="x", round=.22), cyl("bore", [0, 0, 0], R*.64, W+.2, TY_D, axis="x", mode="sub"),
            grp("sidewall", [cyl("o", [0, 0, 0], R*.82, W+.02, TY_D, axis="x"), cyl("i", [0, 0, 0], R*.80, W+.1, TY_D, axis="x", mode="sub")], mode="seam", blend=.008)]
    lines = (-.29, -.13, .13, .29) if dual else (-.19, 0, .19)
    for j, f in enumerate(lines):
        tyre.append(grp(f"tread{j}", [cyl("o", [0, 0, 0], R+.05, .016, TY_D, axis="x"), cyl("i", [0, 0, 0], R-.02, .05, TY_D, axis="x", mode="sub")], at=P(f*W, 0, 0), mode="sub"))
    if dual: tyre.append(grp("gap", [cyl("o", [0, 0, 0], R+.05, .055, TY_D, axis="x"), cyl("i", [0, 0, 0], R*.86, .08, TY_D, axis="x", mode="sub")], mode="sub"))
    tyre.append(grp("lugs", [box("lug", [0, 0, 0], [r4(W*.22), .05, .028], TY_D)], mode="sub", repeat=rad(28, r4(R), "x"), at=P(W*.43, 0, 0)))
    tyre.append(grp("lugs_in", [box("lug", [0, 0, 0], [r4(W*.22), .05, .028], TY_D)], mode="sub", repeat=rad(28, r4(R), "x"), at=P(-W*.43, 0, 0)))
    o = s*W/2
    rim = [cyl("barrel", [0, 0, 0], R*.655, W*.84, RIM, axis="x", round=.06),
           cyl("dish", [r4(o), 0, 0], R*.55, W*.52, RIM_D, axis="x", mode="sub", round=.15),
           cyl("back_dish", [r4(-o), 0, 0], R*.5, W*.35, RIM_D, axis="x", mode="sub"),
           cyl("disc", [r4(s*W*.16), 0, 0], R*.555, .04, RIM, axis="x"),
           grp("holes", [cyl("hole", [0, 0, 0], R*.095, .09, "#26292e", axis="x")], at=P(s*W*.17, 0, 0), mode="sub", repeat=rad(8, r4(R*.385), "x")),
           grp("flange", [cyl("o", [0, 0, 0], R*.655, .035, RIM, axis="x", round=.8), cyl("i", [0, 0, 0], R*.565, .1, RIM, axis="x", mode="sub")], at=P(s*W*.41, 0, 0)),
           cyl("hub", [r4(s*W*.24), 0, 0], R*.23, W*.2, HUB, axis="x", round=.2), cyl("cap", [r4(s*W*.36), 0, 0], R*.12, W*.1, RIM, axis="x", round=.6),
           grp("nuts", [cyl("nut", [0, 0, 0], R*.033, .05, RIM, axis="x", round=.3)], at=P(s*W*.35, 0, 0), repeat=rad(8, r4(R*.175), "x"))]
    return [L(f"Rubber_wheel_{i}", [grp("wheel", tyre, at=P(x, R, z))], .9), L(f"Steel_wheel_{i}", [grp("wheel", rim, at=P(x, R, z))], .35, 1)]

# ===================================================================== TRUCK
@design("truck", "c03")
def truck():
    BLUE, BLUE_D, GREY, GREY_D, GREY_L, FR, FR_D, IN = "#2f72c8", "#1f4f94", "#aeb6c0", "#6d757f", "#d6dbe1", "#3b4149", "#23272d", "#3c4450"
    RB, RB_D, AMB, RED, LAMP = "#25282d", "#15171a", "#ffa51e", "#d8251f", "#fff6cf"
    HW, ZB, ZF, YB, YT, WZ, R = 1.15, 1.30, 3.27, .84, 2.82, 2.36, .50
    prof = lambda d: [(ZB+d, YB+d), (ZF-.05-d, YB+d), (ZF-d, 1.0+d), (ZF-d, 1.62), (3.05-d, 2.56-d*.5), (2.82-d, YT-d), (ZB+d, YT-d)]
    def shell(d, c, **k):
        return grp("shell", [side_view("side", prof(d), HW, c), top_view("plan", HW-d, ZB+d, ZF+.02-d, max(.3-d, .08), c, mode="intersect"),
                             rrect("front", 2*(HW-d), YT-YB+.4-2*d, max(.24-d, .06), 0, 6, c, at=(0, (YT+YB-.4)/2, 0), mode="intersect")], **k)
    tilt = -12.1; wy = 2.09; wz = ZF-(wy-1.62)*.215
    def screen(n, w, h, r, z0, z1, c, **k):
        return grp(n, [rrect("p", w, h, r, z0, z1, c)], at=P(0, wy, wz), rotate=[tilt, 0, 0], **k)
    door_cut = lambda c, **k: slab("door_gap", .7, 1.4, .97, 2.58, 1.52, 2.83, c, mirror="x", **k)
    arches = lambda c: cyl("arch", [0, R, WZ], .61, 3, c, axis="x", mode="sub")
    body = [shell(0, BLUE), shell(.055, IN, mode="sub"),
            screen("screen_cut", 2.02, .88, .13, -.3, .3, RB, mode="sub"),
            slab("rear_win", -.55, .55, 1.95, 2.4, ZB-.1, ZB+.1, RB, mode="sub", round=.05),
            door_cut(IN, mode="sub"), arches(FR_D),
            # cab floor, seats and dashboard shelf
            slab("floor", -1.08, 1.08, 1.08, 1.18, 1.35, 3.0, IN),
            grp("seat", [box("cushion", [0, 1.4, 1.85], [.55, .16, .55], "#4a5a78", round=.25), box("back", [0, 1.78, 1.55], [.55, .72, .16], "#4a5a78", round=.25),
                         box("head", [0, 2.24, 1.53], [.28, .2, .12], "#3c4a66", round=.4), box("base", [0, 1.26, 1.85], [.3, .18, .3], FR)], at=[.55, 0, 0], mirror="x"),
            slab("dash", -1.06, 1.06, 1.42, 1.66, 2.86, 3.14, FR),
            rod("column", (.55, 1.4, 2.9), (.55, 1.72, 2.6), .04, FR_D),
            grp("steering", [cyl("o", [0, 0, 0], .23, .04, FR_D, round=.8), cyl("i", [0, 0, 0], .19, .1, FR_D, mode="sub"), box("spoke", [0, 0, 0], [.4, .025, .045], FR_D)], at=[.55, 1.74, 2.57], rotate=[-48, 0, 0]),
            # panel lines, grille well, lamp wells, roof ribs
            slab("cab_step_line", -1.3, 1.3, 1.66, 1.672, 2.9, 3.5, BLUE_D) | {"mode": "seam", "blend": .012},
            slab("roof_line", -.75, .75, 2.7, 2.95, 1.55, 2.6, BLUE_D, round=.1) | {"mode": "seam", "blend": .012},
            grp("grille_well", [rrect("g", 1.34, .42, .08, -.07, .07, FR_D)], at=[0, 1.34, ZF], mode="sub"),
            grp("lamp_well", [rrect("g", .30, .24, .07, -.06, .06, FR_D)], at=[.87, 1.17, ZF], mode="sub", mirror="x"),
            # grille slats
            box("slat", [0, 1.34, ZF-.05], [1.3, .045, .045], GREY_L, round=.3, repeat=lin(1, 4, 1, 0, .1, 0)),
            box("slat_post", [0, 1.34, ZF-.055], [.05, .42, .04], GREY_L),
            # sun visor
            grp("visor", [box("v", [0, 0, 0], [2.06, .045, .25], BLUE_D, round=.4)], at=[0, 2.62, 3.07], rotate=[14, 0, 0]),
            # fender flares over the front wheels
            grp("flare", [cyl("o", [0, R, WZ], .71, .09, FR_D, axis="x"), cyl("i", [0, R, WZ], .61, .2, FR_D, axis="x", mode="sub"),
                          slab("up", -.2, .2, .84, 2, WZ-1, WZ+1, FR_D, mode="intersect")], at=[1.14, 0, 0], mirror="x"),
            # chassis
            slab("rail", .36, .50, .66, .92, -3.12, 3.0, FR, mirror="x"),
            box("cross", [0, .78, -.9], [.8, .12, .12], FR_D, repeat=lin(1, 1, 5, 0, 0, .95)),
            cyl("axle_f", [0, R, WZ], .085, 1.75, FR_D, axis="x"), cyl("axle_m", [0, R, -1.15], .1, 1.6, FR_D, axis="x"), cyl("axle_r", [0, R, -2.4], .1, 1.6, FR_D, axis="x"),
            ball("diff_m", [0, R, -1.15], [.36, .34, .34], FR), ball("diff_r", [0, R, -2.4], [.36, .34, .34], FR),
            rod("shaft", (0, .66, 1.9), (0, R, -2.4), .055, GREY_D), box("gearbox", [0, .72, 2.1], [.5, .34, .8], FR_D, round=.3),
            box("engine", [0, .82, 2.72], [.74, .34, .5], FR, round=.2),
            box("spring", [.43, .6, -1.15], [.09, .08, .9], FR_D, mirror="x"), box("spring_r", [.43, .6, -2.4], [.09, .08, .9], FR_D, mirror="x"),
            # fuel tank with straps, air tank
            box("tank", [.83, .72, .55], [.55, .48, .98], GREY, round=.35), box("strap", [.83, .72, .25], [.57, .50, .06], FR_D, round=.35, repeat=lin(1, 1, 2, 0, 0, .6)),
            cyl("filler", [.95, .985, .8], .06, .07, FR_D, round=.3),
            cyl("air_tank", [-.82, .72, .72], .17, .72, GREY_D, axis="z", round=.3), cyl("air_tank2", [-.82, .72, .0], .17, .5, GREY_D, axis="z", round=.3),
            # exhaust stack behind the cab
            rod("pipe_low", (-.45, .74, 1.19), (-.92, .9, 1.19), .065, GREY_D, 1), rod("stack", (-.92, .86, 1.19), (-.92, 2.93, 1.19), .075, GREY_D, .2),
            cyl("muffler", [-.92, 1.75, 1.19], .105, .9, GREY, round=.2), cyl("stack_mouth", [-.92, 2.95, 1.19], .05, .08, FR_D, mode="sub")]
    # doors: the same skin, their own windows, handle recess and window surround
    def door(s):
        return [grp("door", [shell(0, BLUE), slab("only", min(s*.9, s*1.4), max(s*.9, s*1.4), .985, 2.565, 1.535, 2.815, BLUE_D, mode="intersect"),
                             shell(.05, IN, mode="sub"), arches(FR_D),
                             side_hole("window", 2.17, 2.07, 1.02, .72, .11, RB, x=s*1.15, depth=.6),
                             side_hole("handle_well", 1.82, 1.52, .26, .1, .045, BLUE_D, x=s*1.19, depth=.11),
                             slab("handle", s*1.125-.02, s*1.125+.02, 1.50, 1.54, 1.72, 1.92, GREY_L, round=.4),
                             slab("crease", s*1.15-.05, s*1.15+.05, 1.34, 1.35, 1.4, 3.0, BLUE_D, mode="seam", blend=.01)])]
    glass = [screen("windscreen", 2.1, .95, .15, -.045, -.03, "#4c6f8c"),
             slab("win", 1.098, 1.112, 1.68, 2.46, 1.62, 2.72, "#4c6f8c", mirror="x"),
             slab("back_glass", -.6, .6, 1.9, 2.45, ZB+.028, ZB+.042, "#4c6f8c")]
    seal = [grp("screen_seal", [rrect("o", 2.07, .93, .15, -.045, .006, RB_D), rrect("i", 1.95, .81, .10, -.3, .3, RB_D, mode="sub")], at=P(0, wy, wz), rotate=[tilt, 0, 0]),
            grp("door_seal", [rrect("o", 1.07, .77, .13, -.012, .012, RB_D), rrect("i", .97, .67, .09, -.1, .1, RB_D, mode="sub")], at=[1.135, 2.07, 2.17], rotate=[0, 90, 0], mirror="x")]
    for x, a in ((.12, 62), (-.78, 62)):
        seal.append(grp(f"wiper{x}", [rod("arm", (x, -.38, 0), (x+.34, -.08, 0), .014, RB_D, 1), rod("blade", (x+.12, -.22, 0), (x+.55, .06, 0), .02, RB_D, 1), ball("pivot", P(x, -.385, 0), .06, RB_D)], at=P(0, wy, wz), rotate=[tilt, 0, 0]))
    # mirrors on tube arms
    seal += [rod("arm_top", (1.1, 2.42, 2.92), (1.36, 2.3, 3.14), .022, RB_D, 1, mirror="x"), rod("arm_low", (1.1, 1.66, 2.92), (1.36, 1.74, 3.14), .022, RB_D, 1, mirror="x"),
             rod("arm_post", (1.36, 1.72, 3.14), (1.36, 2.32, 3.14), .022, RB_D, 1, mirror="x"), box("mirror_case", [1.40, 2.05, 3.14], [.2, .46, .11], RB, round=.35, mirror="x"),
             box("mirror_face", [1.40, 2.05, 3.078], [.15, .39, .02], "#b9d4e6", round=.3, mirror="x"),
             slab("mudflap", .72, 1.14, .32, 1.0, -3.02, -2.98, RB, mirror="x"),
             slab("side_guard", 1.08, 1.14, .80, .88, -.6, 1.05, RB, mirror="x"), slab("side_guard2", 1.08, 1.14, .56, .64, -.55, .0, RB, mirror="x"),
             slab("guard_post", 1.07, 1.11, .54, 1.2, -.42, -.36, RB, mirror="x")]
    bumper = [box("bumper", [0, .78, 3.24], [2.34, .34, .26], RB, round=.3), slab("bumper_cut", -.62, .62, .72, .86, 3.33, 3.5, RB_D, mode="sub"),
              slab("plate", -.34, .34, .73, .85, 3.30, 3.345, "#dfe3e8"), slab("intake", -.55, .55, .65, .675, 3.3, 3.5, RB_D, mode="sub"),
              box("step", [1.0, .60, 2.98], [.32, .07, .24], RB, mirror="x"), box("step_hanger", [1.0, .7, 2.9], [.06, .2, .06], RB_D, mirror="x"),
              box("step_back", [1.0, .62, 1.66], [.32, .07, .24], RB, mirror="x"), box("step_back_h", [.93, .75, 1.66], [.06, .26, .2], RB_D, mirror="x"),
              slab("under_bar", -1.12, 1.12, .56, .72, -3.30, -3.16, RB), slab("bar_post", .38, .5, .6, .92, -3.22, -3.08, RB, mirror="x")]
    lamps = [ball("lens", [.87, 1.17, ZF-.055], [.19, .19, .08], LAMP, mirror="x"), grp("lens_ring", [cyl("o", [0, 0, 0], .112, .04, GREY_L, axis="z", round=.4), cyl("i", [0, 0, 0], .09, .1, GREY_L, axis="z", mode="sub")], at=[.87, 1.17, ZF-.045], mirror="x"),
             box("indicator", [1.0, .82, 3.365], [.17, .13, .04], AMB, round=.3, mirror="x"), box("fog", [.78, .82, 3.365], [.17, .11, .035], LAMP, round=.35, mirror="x"),
             box("marker", [.0, YT+.015, 2.66], [.11, .05, .09], AMB, round=.4, repeat=lin(3, 1, 1, .72, 0, 0)),
             box("side_marker", [1.17, 1.16, -1.8], [.035, .07, .14], AMB, round=.4, mirror="x"),
             box("tail_lamp", [.86, .64, -3.31], [.34, .11, .035], RED, round=.25, mirror="x"), box("tail_amber", [1.04, .64, -3.315], [.09, .11, .035], AMB, round=.25, mirror="x"),
             box("tail_white", [.68, .64, -3.315], [.07, .11, .035], LAMP, round=.25, mirror="x")]
    # the flat bed: planked floor, ribbed drop sides, a slatted headboard
    BF, ZR, ZH = 1.30, -3.25, 1.08
    bed = [slab("floor", -1.21, 1.21, 1.14, BF, ZR, ZH, GREY_D),
           box("plank", [0, BF, -1.08], [.012, .03, 4.2], FR, mode="seam", blend=.01, repeat=lin(9, 1, 1, .24, 0, 0)),
           box("bearer", [0, 1.04, -1.05], [2.3, .22, .11], FR, repeat=lin(1, 1, 6, 0, 0, .8)), slab("sub_rail", .36, .50, .92, 1.16, ZR+.1, ZH-.1, FR, mirror="x"),
           slab("edge", 1.18, 1.24, 1.12, 1.33, ZR, ZH, BLUE_D, mirror="x"),
           slab("side", 1.13, 1.19, BF, 1.83, ZR+.09, ZH-.1, GREY, mirror="x"),
           slab("side_rail", 1.11, 1.22, 1.80, 1.87, ZR+.09, ZH-.1, BLUE, round=.3, mirror="x"),
           box("rib", [1.2, 1.56, -1.14], [.035, .42, .07], GREY_L, round=.2, repeat=lin(1, 1, 7, 0, 0, .55), mirror="x"),
           slab("panel_joint", 1.1, 1.3, BF, 1.8, -1.10, -1.08, FR, mode="seam", blend=.016, mirror="x"),
           slab("corner_post", 1.11, 1.23, BF, 1.9, ZR, ZR+.11, BLUE_D, round=.15, mirror="x"),
           slab("front_post", 1.11, 1.23, BF, 2.36, ZH-.12, ZH, BLUE_D, round=.15, mirror="x"),
           slab("head_low", -1.14, 1.14, BF, 1.84, ZH-.08, ZH-.02, GREY),
           slab("head_top", -1.14, 1.14, 2.27, 2.36, ZH-.1, ZH, BLUE, round=.3),
           box("head_bar", [0, 2.06, ZH-.05], [.05, .46, .045], GREY_L, repeat=lin(11, 1, 1, .19, 0, 0)),
           # wheel guards
           grp("guard", [cyl("o", [0, R, -1.15], .60, .5, FR_D, axis="x"), cyl("i", [0, R, -1.15], .56, .7, FR_D, axis="x", mode="sub"), slab("up", -.4, .4, .84, 2, -2.2, 0, FR_D, mode="intersect")], at=[.93, 0, 0], mirror="x"),
           grp("guard_r", [cyl("o", [0, R, -2.4], .60, .5, FR_D, axis="x"), cyl("i", [0, R, -2.4], .56, .7, FR_D, axis="x", mode="sub"), slab("up", -.4, .4, .84, 2, -3.4, -1.4, FR_D, mode="intersect")], at=[.93, 0, 0], mirror="x"),
           cyl("hinge_knuckle", [.62, BF, ZR-.012], .035, .2, FR, axis="x", mirror="x")]
    gate = [slab("gate", -1.105, 1.105, BF+.01, 1.82, ZR-.01, ZR+.055, GREY), slab("gate_rail", -1.105, 1.105, 1.80, 1.87, ZR-.025, ZR+.07, BLUE, round=.3),
            slab("press", -.95, -.08, 1.40, 1.70, ZR-.05, ZR+.005, GREY_D, mode="sub", round=.12), slab("press2", .08, .95, 1.40, 1.70, ZR-.05, ZR+.005, GREY_D, mode="sub", round=.12),
            box("latch", [1.06, 1.68, ZR-.03], [.07, .16, .045], FR_D, round=.3, mirror="x"),
            cyl("knuckle", [.35, BF+.012, ZR-.012], .032, .24, FR_D, axis="x", mirror="x")]
    layers = [L("Steel", body, .4, .3), L("Steel_door_l", door(1), .4, .3), L("Steel_door_r", door(-1), .4, .3), L("Clear_glass", glass, .05)]
    spots = ((.99, WZ, .34, False), (-.99, WZ, .34, False), (.93, -1.15, .46, True), (-.93, -1.15, .46, True), (.93, -2.4, .46, True), (-.93, -2.4, .46, True))
    for i, (x, z, W, dual) in enumerate(spots):
        layers += wheel(i+1, x, z, R, W, dual)
    layers += [L("Rubber_bumper", bumper, .8), L("Steel_bed", bed, .5, .3), L("Steel_tailgate", gate, .5, .3), L("Rubber_trim", seal, .85), L("Plastic_lights", lamps, .2)]
    tg = old("truck")
    for i, (x, z, W, dual) in enumerate(spots): tg["parts"][f"wheel_{i+1}"]["pivot"] = [x, R, z]
    tg["parts"]["door_l"]["pivot"] = [1.15, 1.77, 2.815]; tg["parts"]["door_r"]["pivot"] = [-1.15, 1.77, 2.815]
    tg["parts"]["tailgate"]["pivot"] = [0, BF, ZR]
    about = "Mass: a cab-over lorry: one rounded cab skin, a ladder chassis, a flat drop-side bed. Cut: hollow cab, inset windows with seals, door openings, wheel arches, grille and lamp wells. Added: seats and wheel, slatted grille, visor, flares, mirrors, wipers, stack, tanks, ribbed bed with headboard and tailgate, six spoked wheels with treaded tyres."
    return about, tg, layers

# ======================================================================= BUS
@design("bus", "c03")
def bus():
    YEL, YEL_D, WHITE, DK, DK_D, IN, FL, SEAT, GREY = "#f5b81c", "#bd860c", "#eef0ec", "#2c323b", "#171a1f", "#8d9096", "#4a4e55", "#2f5ea8", "#b9bfc6"
    RB, AMB, RED, LAMP, GL, ST_L = "#25282d", "#ffa51e", "#d8251f", "#fff6cf", "#55788f", "#d3d8de"
    HW, ZB, ZF, YB, YT, R = 1.25, -5.0, 5.0, .36, 2.80, .54
    FZ, RZ = 2.80, -2.75
    prof = lambda d: [(ZB+d, .45+d), (ZF-.02-d, .45+d), (ZF+.02-d, 1.25), (ZF-.10-d, 2.52), (ZF-.28-d, YT-d), (ZB+.12+d, YT-d), (ZB+d, 2.6)]
    def shell(d, c, **k):
        return grp("shell", [side_view("side", prof(d), HW, c), top_view("plan", HW-d, ZB+d, ZF+.02-d, max(.34-d, .1), c, mode="intersect"),
                             rrect("front", 2*(HW-d), YT-YB-2*d, max(.26-d, .08), ZB-.5, ZF+.5, c, at=(0, (YT+YB)/2, 0), mode="intersect")], **k)
    band = lambda y0, y1, c, **k: grp("band", [shell(0, c), slab("cut", -2, 2, y0, y1, ZB-1, ZF+1, c, mode="intersect")], **k)
    inner = lambda d, c: top_view("inner", HW-d, ZB+d, ZF-.17, .34-d, c, y0=.36+d, y1=YT-d, mode="sub")
    # openings
    wz = [-4.14+1.06*i for i in range(7)]          # seven side bays
    win = lambda n, x, z, w, y0, y1, c, depth=.5: side_hole(n, z, (y0+y1)/2, w, y1-y0, .1, c, x=x, depth=depth)
    def row(n, x, i0, i1, c):
        return grp(n, [win("w", 0, 0, .94, 1.45, 2.34, c, .5) | {"mode": "add"}], at=P(x, 0, (wz[i0]+wz[i1-1])/2), repeat=lin(1, 1, i1-i0, 0, 0, 1.06), mode="sub")
    def windows(c):
        return [row("win_r", -HW, 0, 7, c), row("win_l", HW, 0, 3, c), row("win_l2", HW, 5, 7, c),
                win("driver_win", -HW, 3.93, 1.18, 1.32, 2.38, c), win("cab_win_l", HW, 3.08, .60, 1.45, 2.34, c),
                grp("front_screen", [rrect("p", 2.22, 1.24, .16, -.4, .4, c)], at=[0, 1.78, ZF], rotate=[-4.6, 0, 0], mode="sub"),
                grp("rear_screen", [rrect("p", 1.86, .66, .14, -.3, .3, c)], at=[0, 1.95, ZB], mode="sub")]
    ARCH = lambda c: [cyl("arch_f", [0, .55, FZ], .67, 3.2, c, axis="x", mode="sub"), cyl("arch_r", [0, .55, RZ], .67, 3.2, c, axis="x", mode="sub")]
    door_z0, door_z1 = 3.52, 4.60
    door_gap = slab("door_gap", .7, 1.5, .48, 2.44, door_z0-.012, door_z1+.012, IN, mode="sub")
    body = [band(YB, 1.38, YEL), band(1.38, 2.44, DK), band(2.44, YT+.1, WHITE),
            slab("band_joint", -2, 2, 1.38, 2.44, ZB-1, ZF+1, DK_D, mode="seam", blend=.014),
            inner(.06, IN), *windows(DK_D), door_gap,
            # floor, wheel housings
            slab("floor", -1.2, 1.2, .56, .66, -4.9, 3.5, FL), slab("front_floor", -1.2, .65, .56, .66, 3.4, 4.85, FL), slab("step", .65, 1.2, .46, .54, door_z0, door_z1, DK),
            *[cyl(f"housing{i}", [s*.92, .55, z], .76, .52, FL, axis="x") for i, (s, z) in enumerate(((1, FZ), (-1, FZ), (1, RZ), (-1, RZ)))],
            slab("under_clip", -1.3, 1.3, -1, .45, ZB-.1, ZF+.1, FL, mode="sub"),
            # seats: cushion, back and grab rail, in rows
            *[grp(f"seats{i}", [slab("cushion", -.24, .24, 1.0, 1.1, -.22, .22, SEAT, round=.3), slab("back", -.24, .24, 1.05, 1.72, -.27, -.17, SEAT, round=.3),
                                slab("grab", -.2, .2, 1.74, 1.8, -.24, -.19, AMB, round=.6), slab("leg", -.06, .06, .62, 1.02, -.08, .04, GREY)],
                  at=[x, 0, 0], repeat=lin(1, 1, 7, 0, 0, .9)) for i, x in enumerate((.82, -.82))],
            slab("driver_seat", -.96, -.44, 1.02, 1.14, 3.55, 4.0, DK), slab("driver_back", -.96, -.44, 1.08, 1.85, 3.45, 3.57, DK), slab("driver_base", -.8, -.6, .6, 1.05, 3.65, 3.85, GREY),
            slab("dash", -1.14, .55, .66, 1.28, 4.55, 4.86, DK),
            grp("steering", [cyl("o", [0, 0, 0], .25, .045, DK_D, round=.8), cyl("i", [0, 0, 0], .2, .1, DK_D, mode="sub"), box("spoke", [0, 0, 0], [.45, .03, .05], DK_D)], at=[-.7, 1.42, 4.34], rotate=[-40, 0, 0]),
            rod("column", (-.7, 1.1, 4.62), (-.7, 1.42, 4.34), .045, DK_D),
            rod("pole", (.66, .6, 3.45), (.66, 2.72, 3.45), .028, AMB, 1), rod("pole2", (.55, .6, -.15), (.55, 2.72, -.15), .028, AMB, 1),
            *ARCH(DK_D),
            # window pillar seals, the middle exit drawn as a double door
            slab("exit_frame", 1.16, 1.262, .52, 2.40, -1.55, -.15, DK), slab("exit_gap", 1.2, 1.35, .56, 2.36, -.865, -.835, DK_D, mode="sub"),
            win("exit_win_a", HW+.02, -1.20, .52, 1.05, 2.26, DK_D, depth=.18), win("exit_win_b", HW+.02, -.50, .52, 1.05, 2.26, DK_D, depth=.18),
            # access hatches, engine louvres, sign box and lamp wells
            box("hatch", [1.25, .84, .55], [.1, .56, 1.0], YEL_D, mode="seam", blend=.016), box("hatch2", [1.25, .84, 1.6], [.1, .56, .8], YEL_D, mode="seam", blend=.016),
            box("hatch3", [-1.25, .84, .3], [.1, .56, 1.3], YEL_D, mode="seam", blend=.016), box("hatch4", [-1.25, .84, -4.15], [.1, .7, .9], YEL_D, mode="seam", blend=.016),
            box("louvre", [-1.25, .66, -4.15], [.08, .035, .72], DK_D, mode="sub", repeat=lin(1, 5, 1, 0, .09, 0)),
            box("rear_louvre", [0, .74, ZB], [1.5, .04, .09], DK_D, mode="sub", repeat=lin(1, 5, 1, 0, .1, 0)),
            box("rear_hatch", [0, .98, ZB], [1.8, .72, .1], YEL_D, mode="seam", blend=.016),
            slab("sign_well", -.9, .9, 2.47, 2.70, ZF-.19, ZF+.2, DK_D, mode="sub", round=.1),
            # roof: two air units with vents and two hatches
            grp("aircon", [box("unit", [0, YT+.07, 0], [1.6, .2, 1.9], WHITE, round=.35), box("vent", [0, YT+.18, .45], [1.2, .04, .06], GREY, mode="sub", repeat=lin(1, 1, 5, 0, 0, .13)),
                           box("lid", [0, YT+.18, -.5], [.9, .03, .6], GREY, mode="seam", blend=.014)], at=[0, 0, -1.9]),
            box("tank_cover", [0, YT+.05, 1.3], [1.5, .15, 1.3], WHITE, round=.4),
            box("roof_hatch", [0, YT+.015, 3.3], [.8, .07, .8], GREY, round=.3), box("roof_hatch2", [0, YT+.015, -3.9], [.8, .07, .8], GREY, round=.3),
            # frame and axles
            slab("rail", .4, .56, .40, .60, -4.8, 4.7, DK, mirror="x"), box("cross", [0, .48, .1], [1.0, .1, .12], DK, repeat=lin(1, 1, 5, 0, 0, 1.0)),
            cyl("axle_f", [0, R, FZ], .08, 1.9, DK, axis="x"), cyl("axle_r", [0, R, RZ], .11, 1.8, DK, axis="x"), ball("diff", [0, R, RZ], [.44, .4, .4], DK),
            rod("shaft", (0, .5, -4.2), (0, R, RZ), .07, GREY), box("engine", [0, .56, -4.3], [1.0, .42, .9], DK, round=.25),
            box("tank", [.8, .42, .5], [.5, .26, 1.3], GREY, round=.3), rod("exhaust", (-.7, .42, -4.3), (-.7, .42, -5.02), .065, GREY, .1)]
    glass = [slab("side_l_a", 1.192, 1.206, 1.42, 2.37, -4.68, -1.57, GL), slab("side_l_b", 1.192, 1.206, 1.42, 2.37, -.13, 2.75, GL), slab("cab_l", 1.192, 1.206, 1.42, 2.37, 2.76, 3.35, GL),
             slab("side_r", -1.206, -1.192, 1.42, 2.37, -4.68, 3.28, GL), slab("driver", -1.206, -1.192, 1.3, 2.4, 3.32, 4.55, GL),
             slab("exit_a", 1.215, 1.227, 1.03, 2.28, -1.47, -.93, GL), slab("exit_b", 1.215, 1.227, 1.03, 2.28, -.77, -.23, GL),
             grp("windscreen", [rrect("p", 2.28, 1.30, .18, -.06, -.045, GL)], at=[0, 1.78, ZF], rotate=[-4.6, 0, 0]),
             slab("rear", -.97, .97, 1.6, 2.30, ZB+.038, ZB+.052, GL),
             *[grp(f"door_glass{i}", [rrect("p", .46, 1.54, .08, -.007, .007, GL)], at=[1.218, 1.49, z], rotate=[0, 90, 0]) for i, z in enumerate((3.79, 4.33))]]
    # front door: two folding leaves in one layer, tall glass in each
    door = [grp("leaves", [shell(0, DK), slab("only", .9, 1.6, .50, 2.425, door_z0, door_z1, DK, mode="intersect"), slab("inside", -1.195, 1.195, .3, 2.6, 3, 5, DK_D, mode="sub")]),
            slab("kick", 1.2, 1.256, .52, .66, door_z0+.02, door_z1-.02, YEL),
            *[win(f"leaf_win{i}", HW, z, .42, .74, 2.24, DK_D, depth=.4) for i, z in enumerate((3.79, 4.33))],
            slab("split", 1.1, 1.5, .5, 2.43, 4.046, 4.074, DK_D, mode="sub"),
            rod("handle_a", (1.265, 1.0, 3.99), (1.265, 1.7, 3.99), .018, ST_L, 1), rod("handle_b", (1.265, 1.0, 4.13), (1.265, 1.7, 4.13), .018, ST_L, 1)]
    skirt = lambda n, z0, z1: slab(n, 1.225, 1.262, .45, .60, z0, z1, RB, mirror="x")
    rubber = [skirt("skirt_front", 4.62, 4.70), skirt("skirt_mid", RZ+.72, FZ-.72), skirt("skirt_back", -4.68, RZ-.72),
              grp("screen_seal", [rrect("o", 2.30, 1.32, .2, -.02, .03, DK_D), rrect("i", 2.14, 1.16, .13, -.3, .3, DK_D, mode="sub"), box("mid", [0, 0, .005], [.035, 1.2, .03], DK_D)], at=[0, 1.78, ZF], rotate=[-4.6, 0, 0]),
              grp("flare", [cyl("o", [0, .55, 0], .75, .07, RB, axis="x"), cyl("i", [0, .55, 0], .66, .2, RB, axis="x", mode="sub"), slab("up", -.2, .2, .45, 2, -1, 1, RB, mode="intersect")], at=[1.235, 0, FZ]),
              grp("flare2", [cyl("o", [0, .55, 0], .75, .07, RB, axis="x"), cyl("i", [0, .55, 0], .66, .2, RB, axis="x", mode="sub"), slab("up", -.2, .2, .45, 2, -1, 1, RB, mode="intersect")], at=[-1.235, 0, FZ]),
              grp("flare3", [cyl("o", [0, .55, 0], .75, .07, RB, axis="x"), cyl("i", [0, .55, 0], .66, .2, RB, axis="x", mode="sub"), slab("up", -.2, .2, .45, 2, -1, 1, RB, mode="intersect")], at=[1.235, 0, RZ]),
              grp("flare4", [cyl("o", [0, .55, 0], .75, .07, RB, axis="x"), cyl("i", [0, .55, 0], .66, .2, RB, axis="x", mode="sub"), slab("up", -.2, .2, .45, 2, -1, 1, RB, mode="intersect")], at=[-1.235, 0, RZ]),
              slab("front_bumper", -1.05, 1.05, .45, .68, ZF-.1, ZF+.07, RB, round=.3), slab("rear_bumper", -1.05, 1.05, .45, .66, ZB-.08, ZB+.1, RB, round=.3),
              slab("plate_f", -.3, .3, .50, .63, ZF+.04, ZF+.08, ST_L), slab("plate_r", -.3, .3, .49, .62, ZB-.09, ZB-.05, ST_L),
              slab("sign", -.86, .86, 2.49, 2.68, ZF-.20, ZF-.13, "#3a2c14")]
    for x, a in ((.62, 0), (-.5, 0)):
        rubber.append(grp(f"wiper{x}", [rod("arm", (x, -.62, .03), (x-.3, -.2, .03), .016, DK_D, 1), rod("blade", (x-.56, -.34, .03), (x-.04, -.07, .03), .022, DK_D, 1), ball("pivot", P(x, -.625, .02), .07, DK_D)], at=[0, 1.78, ZF], rotate=[-4.6, 0, 0]))
    # the hanging front mirrors
    rubber += [*[rod(f"mirror_arm{k}", (k*.98, 2.55, 4.72), (k*1.40, 2.62, 5.18), .045, RB, 1) for k in (1, -1)], *[rod(f"mirror_drop{k}", (k*1.40, 2.62, 5.18), (k*1.43, 1.86, 5.23), .05, RB, 1) for k in (1, -1)],
               *[box(f"mirror_case{k}", [k*1.43, 1.93, 5.23], [.2, .46, .12], RB, round=.25) for k in (1, -1)], *[box(f"mirror_face{k}", [k*1.43, 1.93, 5.19], [.15, .39, .07], "#b9d4e6", round=.2) for k in (1, -1)]]
    lamps = [grp("cluster", [box("pod", [0, 0, 0], [.42, .19, .05], DK_D, round=.45), ball("main", [-.07, 0, .022], [.14, .14, .06], LAMP), ball("small", [.08, 0, .022], [.10, .10, .05], LAMP)], at=[.80, .86, ZF+.012], mirror="x"),
             box("indicator", [1.07, .86, ZF-.045], [.1, .16, .07], AMB, round=.5, mirror="x"),
             box("marker_f", [.95, 2.62, ZF-.13], [.12, .06, .05], AMB, round=.5, mirror="x"),
             box("tail_red", [.96, 1.12, ZB+.005], [.16, .26, .05], RED, round=.4, mirror="x"), box("tail_amber", [.96, .87, ZB+.005], [.16, .14, .05], AMB, round=.4, mirror="x"),
             box("tail_white", [.96, .74, ZB+.005], [.14, .07, .05], LAMP, round=.3, mirror="x"),
             box("brake_high", [0, 2.56, ZB+.03], [.5, .06, .06], RED, round=.4),
             grp("side_markers", [box("m", [0, 0, 0], [.03, .08, .16], AMB, round=.4, repeat=lin(1, 1, 2, 0, 0, 5.6))], at=[1.262, .74, -1.3], mirror="x")]
    layers = [L("Steel", body, .4, .3), L("Steel_door", door, .4, .3), L("Clear_glass", glass, .05)]
    spots = ((1.06, FZ), (-1.06, FZ), (1.0, RZ), (-1.0, RZ))
    for i, (x, z) in enumerate(spots):
        layers += wheel(i+1, x, z, R, .34 if i < 2 else .46, i >= 2)
    layers += [L("Rubber_trim", rubber, .85), L("Plastic_lights", lamps, .2)]
    tg = old("bus")
    for i, (x, z) in enumerate(spots): tg["parts"][f"wheel_{i+1}"]["pivot"] = [x, R, z]
    tg["parts"]["door"]["pivot"] = [1.22, 1.46, door_z0]
    about = "Mass: a flat-fronted city bus, one rounded skin: yellow sides, dark window band, white roof. Cut: hollow inside, inset windows with seals, split windscreen, wheel arches, door opening, hatches, engine louvres, sign box. Added: belt and skirt trim, seats, driver's place, poles, hanging mirrors, wipers, lamp pods, roof units, folding front door, four spoked wheels, frame underneath."
    return about, tg, layers

# ======================================================================
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
if __name__ == "__main__":
    for t in (sys.argv[1:] or list(FUN)):
        t, _, only = t.partition(":")
        for c, fn in FUN[t].items():
            if only and c != only: continue
            about, tg, layers = fn()
            json.dump({"about": about, "tags": tg, "layers": layers}, open(ROOT / DIRS[t] / "candidates" / f"{c}.json", "w"), indent=1)
            print(t, c, sum(count(s) for l in layers for s in l["shapes"]), "shapes")
