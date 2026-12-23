"""Celtic jewellery, mirror, instruments, handbell, cauldron.  python tools/designs/ce03.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
BRZ, BRZ_L, BRZ_D = "#8a6d3a", "#b09355", "#55401f"
SIL, SIL_L, SIL_D = "#b4b8bc", "#cfd3d6", "#7d8287"
IRON, IRON_L, IRON_D = "#4c5055", "#666b71", "#2c2e31"
cos, sin, rd = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a)), lambda x: round(x, 4)

def tags(is_, aka, mount, layers, scale=1, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k, "layers": {a: {"material": b} for a, b in layers.items()}}
    if scale != 1: t["scale"] = scale
    return t

def torus(n, R, r, c, at=(0, 0, 0), face="z", **k):
    """Round-section ring: a turned disc with a rounded rim minus the turned hole. face z: stands facing front; y: lies flat."""
    ang = [-90 + 18*i for i in range(11)]
    out = [[rd(R + r*cos(a)), rd(r*sin(a))] for a in ang]
    inn = [[rd(R), rd(-1.6*r)]] + [[rd(R - r*cos(a)), rd(r*sin(a))] for a in ang] + [[rd(R), rd(1.6*r)]]
    kids = [lathe("outer", [0, 0, 0], out, c), lathe("hole", [0, 0, 0], inn, c, mode="sub")]
    if face == "z": kids = [grp("turn", kids, rotate=[90, 0, 0])]
    elif face == "x": kids = [grp("turn", kids, rotate=[0, 0, 90])]
    return grp(n, kids, at=at, **k)

def spl(n, pts, r, c, **k):
    return {"name": n, "color": c, "blend": 0, "curvature": 1, "spline_behavior": "smooth",
            "points": [[rd(p[0]), rd(p[1]), rd(p[2]), rd(p[3] if len(p) > 3 else r)] for p in pts], **k}

def rod(n, p, q, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": [rd(v) for v in p], "to": [rd(v) for v in q], "radius": r, "color": c, "round": k.pop("round", .3), "blend": 0, **k}

# ---------------------------------------------------------------- brooch
def brooch_ring():
    R, r, cy = .118, .0145, .134
    u = lambda a, rr=R, z=0: [rr*cos(a), cy + rr*sin(a), z]
    ring_ = grp("Ring", [torus("hoop", R, r, SIL, at=[0, cy, 0]),
                         box("gap", u(98), [.052, .07, .06], SIL, mode="sub", rotate=[0, 0, 8])])
    terms = []
    for i, a in enumerate((111, 85)):
        terms += [ball(f"knob{i}", u(a), .048, SIL_L), torus(f"collar{i}", .014, .0055, SIL_D, at=u(a + (10 if i == 0 else -10)), face="y", rotate=[0, 0, a + (10 if i == 0 else -10)])]
        terms += [cyl(f"eye{i}", u(a, z=.024), .0085, .006, SIL_D, axis="z", round=.4)]
    # pin: head wraps the hoop at 40 deg, shaft runs across the front to the lower left
    a = 40; h = u(a); tip = [-.135, cy - .122, .028]
    d = [tip[0]-h[0], tip[1]-h[1]]; l = math.hypot(*d); ux, uy = d[0]/l, d[1]/l
    rz = math.degrees(math.atan2(-ux, uy)) + 180
    head = grp("Head", [lathe("cuff", [0, 0, 0], [[.026, -.034], [.0265, -.02], [.030, .01], [.035, .03], [.033, .034]], SIL),
                        torus("lip", .033, .0055, SIL_L, at=[0, .032, 0], face="y"), torus("lip_low", .0265, .0048, SIL_L, at=[0, -.031, 0], face="y"),
                        torus("eye_ring", .015, .0045, SIL_D, at=[0, .002, .0295]), ball("eye_dot", [0, .002, .029], .012, SIL_D),
                        ball("dot", [.015, -.019, .0255], .009, SIL_D, mirror="x")], at=[h[0], h[1], .004], rotate=[0, 0, rz])
    s = [h[0] + ux*.02, h[1] + uy*.02, .022]; m = [h[0] + ux*.075, h[1] + uy*.075, .030]
    pin = [rod("neck", s, m, .0135, SIL), spl("shaft", [[*m, .0125], [(m[0]+tip[0])/2, (m[1]+tip[1])/2, .030, .0115], [*tip, .0101]], .012, SIL),
           torus("shaft_band", .0135, .0045, SIL_L, at=m, face="y", rotate=[0, 0, rz])]
    about = ("Penannular ring brooch. Mass: a round-section silver hoop. Cut: the gap at the top, engraved ring on the pin head. Added: two knob terminals with collars, "
             "the pin whose squared head wraps the hoop and whose tapering shaft crosses it to the lower left. Stands upright facing +z.")
    t = tags("brooch", ["ring brooch", "cloak pin", "penannular brooch", "clasp"], "surface", {"Silver": "silver"}, 3)
    return about, t, [L("Silver", [ring_, *terms, head, *pin], .28, 1)]

# ---------------------------------------------------------------- necklace
def necklace_amber():
    R = .215; cols = ["#c8661c", "#e2a02a", "#a8481a", "#d98422", "#edc04e", "#8e3614"]
    gap = 25; half = math.radians(180 - gap)*R
    n = 11; w = [1.0 - .5*(i/n) for i in range(n + 1)]   # bead 0 bottom centre, then each side
    span = w[0]/2 + sum(w[1:n]) + w[n]; unit = half/span*1.03
    bot = .058; cy = R + bot
    beads = []
    pos = 0
    for i in range(n + 1):
        L_ = w[i]*unit
        s = 0 if i == 0 else pos + L_/2
        pos = L_/2 if i == 0 else pos + L_
        dia = .100*w[i] + .002
        for side in ((0,) if i == 0 else (1, -1)):
            a = -90 + side*math.degrees(s/R)
            c = cols[(i*5 + (side > 0)*2 + 2) % len(cols)]
            x, y = R*cos(a), cy + R*sin(a)
            beads.append(ball(f"bead{i}_{side+1}", [x, y, 0], [dia, L_*1.22, dia], c, rotate=[0, 0, a]))
    top = lambda a, rr=R: [rr*cos(a), cy + rr*sin(a), 0]
    e = 90 - gap + 2
    clasp = [spl("tail_r", [top(e - 4), top(e + 5), top(84, R + .012)], .0102, BRZ_L),
             spl("tail_l", [top(184 - e), top(175 - e), top(100, R + .012)], .0102, BRZ_L),
             spl("hook", [top(84, R + .012), top(89, R + .036), top(96, R + .024), top(93, R - .006)], .0102, BRZ_L),
             torus("eye", .017, .0102, BRZ_L, at=top(97, R + .006)),
             torus("wrap_r", .0095, .0065, BRZ, at=top(e + 3), face="y", rotate=[0, 0, e + 3]),
             torus("wrap_l", .0095, .0065, BRZ, at=top(177 - e), face="y", rotate=[0, 0, 177 - e])]
    about = ("Graded string of polished amber beads, hung upright in a circle: barrel beads turned along the string, largest at the bottom, colours from honey to dark cherry, "
             "closed at the top by a bronze wire hook and eye. Symmetric in shape, not in colour.")
    t = tags("necklace", ["amber necklace", "beads", "bead string", "jewellery"], "surface", {"Amber": "amber", "Bronze": "bronze"}, 2)
    return about, t, [L("Amber", beads, .12), L("Bronze", clasp, .35, 1)]

# ---------------------------------------------------------------- mirror
def mirror_bronze():
    R = .108; cy = .262
    z = .008
    def band(n, x, y, ro, w=.0065, a0=None, a1=None, c=BRZ_L):
        kids = [cyl("o", [0, 0, 0], ro, .006, c, axis="z", round=.35), cyl("i", [0, 0, 0], ro - w, .05, c, axis="z", mode="sub")]
        if a0 is not None:
            m, half = (a0 + a1)/2, (a1 - a0)/2
            if half < 90:
                kids += [box("h1", [0, 0, 0], [.4, .4, .1], c, mode="sub", at_=None)] if False else []
            kids += [grp("open", [box("cut", [ro*1.2, 0, 0], [ro*1.8, ro*1.5, .05], c)], rotate=[0, 0, m + 180], mode="sub")]
        return grp(n, kids, at=[x, cy + y, z])
    deco = grp("Scrolls", [
        band("big", .044, -.022, .047, .0085, 0, 300),
        band("big_in", .050, -.028, .027, .007, 130, 420),
        cyl("big_eye", [.050, cy - .028, z], .0095, .007, BRZ_L, axis="z", round=.4),
        band("high", .037, .050, .029, .007, 40, 330),
        cyl("high_eye", [.037, cy + .050, z], .0085, .007, BRZ_L, axis="z", round=.4),
        ball("leaf", [.079, cy + .030, z - .001], [.018, .03, .008], BRZ_L, rotate=[0, 0, 20]),
    ], mirror="x")
    centre = [band("boss_ring", 0, .012, .021, .006), ball("boss", [0, cy + .012, z - .001], [.022, .022, .016], BRZ_L),
              ball("drop", [0, cy + .068, z - .001], [.018, .034, .008], BRZ_L), ball("base_leaf", [0, cy - .074, z - .001], [.022, .034, .008], BRZ_L)]
    disc = [cyl("plate", [0, cy, 0], R, .016, BRZ, axis="z", round=.15),
            torus("rim", R - .004, .0085, BRZ_L, at=[0, cy, 0]),
            torus("inner_line", R - .019, .0035, BRZ_L, at=[0, cy, .0075])]
    # handle: waisted openwork grip ending in a ring
    grip = grp("Grip", [box("bar", [0, .100, 0], [.052, .11, .018], BRZ, round=.2),
                        cyl("waist", [.052, .100, 0], .038, .05, BRZ, axis="z", mode="sub", mirror="x"),
                        box("slot", [0, .100, 0], [.006, .062, .05], BRZ_D, mode="sub", round=.9),
                        box("notch", [0, .100, .010], [.04, .004, .006], BRZ_D, mode="sub", repeat=lin(1, 3, 1, 0, .018, 0))])
    handle = [grip, torus("loop", .023, .0095, BRZ_L, at=[0, .0325, 0]),
              box("foot_collar", [0, .054, 0], [.04, .012, .024], BRZ_L, round=.5),
              box("neck_collar", [0, .148, 0], [.05, .014, .026], BRZ_L, round=.5),
              torus("scroll", .016, .0065, BRZ_L, at=[.024, .158, 0], mirror="x"),
              ball("scroll_eye", [.024, .158, 0], .013, BRZ_L, mirror="x")]
    about = ("Iron Age bronze hand mirror, engraved back to the front. Mass: a thin disc with a rolled rim and a cast grip. Cut: waisted grip with a slot and notches, scroll openings. "
             "Added: compass-drawn La Tene scrollwork in raised relief (mirrored in x), boss, collars, two junction scrolls and a hanging loop. Stands on the loop.")
    t = tags("mirror", ["bronze mirror", "hand mirror", "looking glass"], "surface", {"Bronze": "bronze"})
    return about, t, [L("Bronze", disc + [deco] + centre + handle, .28, 1)]

# ---------------------------------------------------------------- armband
def armband_spiral():
    R, r, y0, pitch = .140, .0125, .098, .033
    def spiral(cx, cy, a_start, sweep, r0, r1, z, n=22):
        out = []
        for i in range(n + 1):
            t = i/n; a = a_start + sweep*t; rr = r0 + (r1 - r0)*t
            out.append([cx + rr*cos(a), cy + rr*sin(a), z])
        return out
    # coil: azimuth 0 = front (+z); 2.9 turns rising
    coil = []
    a0, a1 = 14, 14 + 360*3 - 28
    N = 40
    for i in range(N + 1):
        t = i/N; a = a0 + (a1 - a0)*t
        coil.append([R*sin(a), y0 + 2.0*pitch*t + 0*t, R*cos(a)])
    helix = spl("coil", coil, r, BRZ_L)
    Z = R + .004
    s = .054
    # lower spiral hangs below the start of the coil, upper spiral stands above its end; both face the front
    lo_c = [.030, y0 - s + .012]; hi_c = [-.030, y0 + 2*pitch + s - .020]
    lo = spiral(lo_c[0], lo_c[1], 90, -760, s, .009, Z, 30)
    hi = spiral(hi_c[0], hi_c[1], -90, -760, s, .009, Z, 30)
    start, end = coil[0], coil[-1]
    lo_s = spl("spiral_low", [[*start[:3]], [lo_c[0] + .006, y0 - .002, Z]] + lo[1:], .0102, BRZ_L)
    hi_s = spl("spiral_high", [[*end[:3]], [hi_c[0] - .006, y0 + 2*pitch + .002, Z]] + hi[1:], .0102, BRZ_L)
    eyes = [ball("eye_lo", lo[-1], .026, BRZ_L), ball("eye_hi", hi[-1], .026, BRZ_L)]
    about = ("Spiral armband: one bronze rod coiled two and three quarter times round the arm, each end running out into a flat spiral disc on the front, one below, one above. "
             "A single bent wire with two knob ends. Stands on the lower spiral.")
    t = tags("armband", ["arm ring", "bracelet", "spiral bracelet", "torc"], "surface", {"Bronze": "bronze"}, 3)
    return about, t, [L("Bronze", [helix, lo_s, hi_s, *eyes], .3, 1)]

# ---------------------------------------------------------------- linked rings
def rings_linked():
    D, R, r, cy = .097, .066, .0118, .176
    rings = []
    for i in range(6):
        a = 90 + 60*i; tilt = 11 if i % 2 == 0 else -11
        at = [D*cos(a), cy + D*sin(a), 0]
        if i in (0, 1, 5):   # upper three: plain round rod
            ring_ = [torus("hoop", R, r, BRZ_L)]
            if i == 1: ring_ += [torus(f"bind{j}", r + .001, .0055, BRZ, at=[R*cos(b), R*sin(b), 0], face="y", rotate=[0, 0, b]) for j, b in enumerate((48, 60, 72))]
        else:                # lower three: flat punched band
            ring_ = [grp("band", [cyl("o", [0, 0, 0], R + .008, .020, BRZ, axis="z", round=.3), cyl("i", [0, 0, 0], R - .017, .08, BRZ, axis="z", mode="sub")]),
                     torus("rim_o", R + .004, .0048, BRZ_L, at=[0, 0, .008]), torus("rim_i", R - .013, .0048, BRZ_L, at=[0, 0, .008]),
                     grp("punch", [cyl("pr", [0, 0, 0], .0078, .007, BRZ_L, axis="z", round=.3), cyl("ph", [0, 0, .003], .0034, .008, BRZ_D, axis="z", mode="sub")], at=[0, 0, .011], repeat=rad(12, R - .0045, "z"))]
        rings.append(grp(f"ring{i}", [grp("tilt", ring_, rotate=[0, tilt, 0])], at=at, rotate=[0, 0, a]))
    about = ("Six cast bronze rings linked in a circle, each passing over one neighbour and under the other: three plain round rods (one with a wire binding) above, "
             "three flat punched bands with ring-and-dot marks below. Stands upright facing +z.")
    t = tags("rings", ["linked rings", "bronze rings", "chain of rings", "harness rings"], "surface", {"Bronze": "bronze"}, 3)
    return about, t, [L("Bronze", rings, .32, 1)]

# ---------------------------------------------------------------- bodhran
def bodhran():
    R = .205; cy = R + .004; W1, W2 = "#8a4a2a", "#5e3019"
    wood = [grp("shell", [cyl("o", [0, cy, -.006], R, .112, W1, axis="z", round=.08), cyl("i", [0, cy, -.006], R - .022, .3, W2, axis="z", mode="sub")]),
            torus("back_bead", R - .004, .0095, W2, at=[0, cy, -.056]),
            torus("mid_bead", R - .001, .0055, W2, at=[0, cy, -.022]),
            box("crossbar", [0, cy, -.05], [2*R - .03, .026, .018], W2, round=.3),
            box("crossbar_v", [0, cy, -.05], [.026, 2*R - .03, .018], W2, round=.3)]
    hide = [cyl("head", [0, cy, .052], R + .001, .016, "#ddcba2", axis="z", round=.35),
            grp("lap", [cyl("o", [0, cy, .040], R + .0045, .022, "#cbb586", axis="z", round=.2), cyl("i", [0, cy, .040], R - .006, .1, "#cbb586", axis="z", mode="sub"),
                        grp("scallop", [cyl("s", [0, 0, 0], .011, .05, "#cbb586", axis="y")], at=[0, cy, .028], mode="sub", repeat=rad(28, R + .003, "z"))])]
    iron = [grp("tacks", [ball("tack", [0, 0, 0], .017, "#6b6459")], at=[0, cy, .035], repeat=rad(28, R + .0035, "z"))]
    # beater laid slantwise on the head
    p, q = [-.015, cy + .045, .076], [.125, cy - .175, .076]
    B, B2 = "#8c4f2c", "#6b3a20"
    d = [q[0]-p[0], q[1]-p[1]]; l = math.hypot(*d); rz = math.degrees(math.atan2(d[0], -d[1]))
    beater = grp("Beater", [lathe("stick", [0, -l/2, 0], [[.001, -l/2 - .03], [.017, -l/2 - .022], [.022, -l/2], [.017, -l/2 + .022], [.010, -l/2 + .05], [.0085, 0], [.0105, l/2 - .05], [.013, l/2 - .025], [.001, l/2 + .0]], B),
                            ball("head", [0, 0, 0], [.048, .06, .044], B), torus("ring", .012, .0048, B2, at=[0, -.048, 0], face="y")],
                 at=[p[0], p[1], .074], rotate=[0, 0, rz])
    about = ("Irish frame drum. Mass: a shallow wooden hoop (bored cylinder) with a rawhide head lapped over its front edge and tacked round the side. Cut: open back, scalloped hide edge. "
             "Added: beads on the hoop, crossed hand bars inside the back, a double-ended turned beater lying on the head. Stands on its rim.")
    t = tags("drum", ["bodhran", "frame drum", "irish drum", "drum and beater"], "surface", {"Wood": "wood", "Rawhide": "rawhide", "Iron": "iron", "Wood_beater": "wood"})
    return about, t, [L("Wood", wood, .55), L("Rawhide", hide, .7), L("Iron", iron, .5, 1), L("Wood_beater", [beater], .35)]

# ---------------------------------------------------------------- horn
def horn_bronze():
    H = .78
    outer = [[.021, .050], [.0225, .12], [.0255, .28], [.030, .44], [.036, .55], [.044, .62], [.056, .675], [.073, .715], [.095, .745], [.118, .765], [.128, .775]]
    inner = [[.010, -.02], [.013, .10], [.017, .28], [.021, .44], [.027, .55], [.035, .62], [.047, .675], [.064, .715], [.087, .745], [.111, .766], [.126, .785]]
    body = [lathe("tube", [0, 0, 0], outer, BRZ), torus("bell_lip", .122, .0095, BRZ_L, at=[0, .772, 0], face="y"),
            lathe("mouthpiece", [0, 0, 0], [[.028, 0], [.034, .008], [.034, .016], [.022, .028], [.0175, .045], [.021, .060]], BRZ_L),
            lathe("bore", [0, 0, 0], inner, BRZ_D, mode="sub")]
    bands = []
    for i, (y, ro) in enumerate(((.105, .0222), (.305, .026), (.485, .0325))):
        bands += [grp(f"band{i}", [cyl("sleeve", [0, y, 0], ro + .006, .036, BRZ_L, round=.2),
                                   torus("edge_a", ro + .006, .0065, BRZ_L, at=[0, y + .019, 0], face="y"),
                                   torus("edge_b", ro + .006, .0065, BRZ_L, at=[0, y - .019, 0], face="y"),
                                   cyl("stud", [0, y, ro + .006], .0075, .008, BRZ_D, axis="z", round=.5)])]
    about = ("Long straight bronze war horn. Mass: one turned, flaring sheet tube, hollow from mouthpiece to bell. Cut: the bore. Added: rolled bell lip, "
             "three joint collars with studs, cup mouthpiece. Stands bell up.")
    t = tags("horn", ["bronze horn", "war horn", "trumpet", "carnyx"], "held", {"Bronze": "bronze"})
    return about, t, [L("Bronze", body + bands, .28, 1)]

# ---------------------------------------------------------------- bone whistle
def flute_bone():
    H = .40; BO, BO2, HOLE = "#dccfae", "#c4b38c", "#4a3a26"
    prof = [[.030, 0], [.040, .006], [.041, .022], [.031, .050], [.0255, .085], [.023, .16], [.0238, .25], [.026, .32], [.0305, .355], [.032, .385], [.028, .40]]
    body = [lathe("shaft", [0, 0, 0], prof, BO),
            cyl("bore_low", [0, .0, 0], .020, .09, HOLE, mode="sub"),
            cyl("bore_top", [0, .40, 0], .016, .07, HOLE, mode="sub"),
            box("window", [0, .338, .034], [.022, .024, .026], HOLE, mode="sub"),
            box("ramp", [0, .318, .040], [.022, .04, .020], BO2, mode="sub", rotate=[-28, 0, 0]),
            cyl("finger", [0, .185, .03], .0095, .03, HOLE, axis="z", mode="sub", repeat=lin(1, 6, 1, 0, .034, 0)),
            grp("lines", [cyl("o", [0, 0, 0], .06, .005, BO2), cyl("i", [0, 0, 0], .0285, .1, BO2, mode="sub")], at=[0, .048, 0], mode="sub"),
            grp("lines_top", [cyl("o", [0, 0, 0], .06, .004, BO2), cyl("i", [0, 0, 0], .029, .1, BO2, mode="sub")], at=[0, .365, 0], mode="sub", repeat=lin(1, 2, 1, 0, .012, 0))]
    about = ("Bone whistle flute from one long bone. Mass: a turned shaft swelling at both joint ends. Cut: hollow ends, voicing window with its sloped lip, six finger holes, "
             "scored rings. Stands mouthpiece up, holes to the front.")
    t = tags("whistle", ["bone flute", "bone whistle", "flute", "pipe"], "held", {"Bone": "bone"}, 2)
    return about, t, [L("Bone", body, .4)]

# ---------------------------------------------------------------- wooden whistles
def whistles_wood():
    HOLE = "#24160c"
    def whistle(n, H, r, c, c2, holes, at, ang):
        kids = [lathe("tube", [0, 0, 0], [[r*1.12, -H/2], [r*1.18, -H/2 + .03], [r, -H/2 + .045], [r*.93, 0], [r, H*.24], [r*1.04, H*.42], [r*.82, H/2]], c),
                cyl("foot_ring", [0, -H/2 + .038, 0], r*1.24, .010, c2, round=.4),
                cyl("joint", [0, H*.22, 0], r*1.26, .030, c2, round=.25),
                torus("joint_bead", r*1.2, .0058, c2, at=[0, H*.22 + .022, 0], face="y"),
                box("beak", [0, H/2, -r*1.35], [r*3, H*.16, r*2], c, mode="sub", rotate=[-30, 0, 0]),
                box("window", [0, H*.34, r], [r*.85, r*1.0, r*1.0], HOLE, mode="sub", round=.2),
                cyl("finger", [0, -H*.14, r], r*.30, r*1.4, HOLE, axis="z", mode="sub", repeat=lin(1, holes, 1, 0, H*.085, 0)),
                cyl("bore", [0, -H/2, 0], r*.68, .08, HOLE, mode="sub"),
                box("windway", [0, H/2, r*.25], [r*.9, .05, r*.3], HOLE, mode="sub")]
        return grp(n, kids, at=at, rotate=[0, 0, ang])
    a, b = 33, -36
    H1, H2 = .40, .35
    y1 = H1/2*cos(a) + .027*abs(sin(a)); y2 = y1 - .004
    w1 = whistle("Long", H1, .0245, "#6d3c22", "#8a5030", 6, [0, y1, .0], -a)
    w2 = whistle("Short", H2, .020, "#b98d5a", "#8f6538", 5, [.0, H2/2*cos(b) + .024*abs(sin(b)), .039], -b)
    about = ("Two wooden whistle pipes lying crossed, the long dark one behind the short pale one. Each: a turned tube with joint collar and foot ring. Cut: slanted beak, "
             "windway, voicing window, finger holes, bore. Stand in an X facing +z.")
    t = tags("whistle", ["wooden whistles", "pipes", "recorder", "flutes"], "surface", {"Wood": "wood", "Wood_small": "wood"})
    return about, t, [L("Wood", [w1], .45), L("Wood_small", [w2], .45)]

# ---------------------------------------------------------------- crotal bells
def bells_crotal():
    d = .118; R = d/2; SL = "#1e160c"
    def bell(n, at, rot):
        kids = [ball("shell", [0, 0, 0], d, BRZ),
                torus("girth", R - .001, .0065, BRZ_L, face="y"),
                ball("hollow", [0, 0, 0], d - .022, SL, mode="sub"),
                box("slit", [0, -R*.62, R*.7], [.012, R*1.0, R*1.0], SL, mode="sub"),
                box("slit_under", [0, -R, 0], [.012, R*.7, R*1.5], SL, mode="sub"),
                cyl("eyehole", [0, -R*.24, R], .0145, R, SL, axis="z", mode="sub"),
                cyl("boss", [0, R + .001, 0], .019, .014, BRZ_L, round=.4),
                torus("eye", .0165, .0075, BRZ_L, at=[0, R + .020, 0])]
        return grp(n, kids, at=at, rotate=rot)
    cy = R + .002
    mid = bell("mid", [0, cy, .022], [0, 0, 0])
    px, py = .098, cy + .040
    left = bell("left", [-px, py, -.004], [0, -22, -30]); right = bell("right", [px, py, -.004], [0, 22, 30])
    ry = .232; Rr, rr = .066, .012
    ring_ = [torus("ring", Rr, rr, BRZ_L, at=[0, ry, .004])]
    # links from each bell's eye up to the ring
    def eye(c, rz): return [c[0] - (R + .02)*sin(rz), c[1] + (R + .02)*cos(rz), c[2]]
    links = []
    for i, (c, rz) in enumerate((([0, cy, .022], 0), ([-px, py, -.004], -30), ([px, py, -.004], 30))):
        e = eye(c, rz)
        a = math.atan2(e[1] - ry, e[0] - 0); on = [Rr*math.cos(a), ry + Rr*math.sin(a), .004]
        m = [(e[0] + on[0])/2, (e[1] + on[1])/2, (e[2] + on[2])/2]
        ln = math.hypot(e[0]-on[0], e[1]-on[1])
        links.append(grp(f"link{i}", [box("o", [0, 0, 0], [.038, ln + .034, .018], BRZ, round=.9), box("i", [0, 0, 0], [.012, max(.008, ln - .002), .06], BRZ, round=.8, mode="sub")],
                         at=m, rotate=[0, 0, math.degrees(math.atan2(-(on[0]-e[0]), on[1]-e[1]))]))
    bind = [torus(f"wrap{j}", rr + .001, .0045, BRZ, at=[Rr*cos(a), ry + Rr*sin(a), .004], face="y", rotate=[0, 0, a]) for j, a in enumerate((52, 62, 72))]
    about = ("Three crotal bells (hollow globes with a girth flange) hung by links from one carrying ring. Cut: hollow shells, keyhole slits with round ends. "
             "Added: girth bead, boss and eye on each, links, wire wrap on the ring. Side bells mirrored outward; hangs upright.")
    t = tags("bell", ["crotal bells", "jingle bells", "rattle bells", "harness bells"], "surface", {"Bronze": "bronze"}, 2)
    return about, t, [L("Bronze", [mid, left, right, *ring_, *links, *bind], .28, 1)]

# ---------------------------------------------------------------- handbell (Irish quadrangular)
def handbell():
    H = .34; RIV = "#d0b070"
    def taper(n, wb, wt, db, dt, y0, y1, c, rnd=.012, **k):
        """Four-sided tapering block: a box cut by four leaning planes."""
        h = y1 - y0; ym = (y0 + y1)/2
        ax = math.degrees(math.atan2((wb - wt)/2, h)); az = math.degrees(math.atan2((db - dt)/2, h))
        xm = (wb + wt)/4; zm = (db + dt)/4
        kids = [box("core", [0, ym, 0], [wb, h, db], c)]
        for s in (1, -1):
            kids.append(box(f"sx{s}", [s*(xm + .2*cos(ax)), ym + .2*sin(ax), 0], [.4, 1.0, .8], c, rotate=[0, 0, s*ax], mode="sub"))
            kids.append(box(f"sz{s}", [0, ym + .2*sin(az), s*(zm + .2*cos(az))], [.8, 1.0, .4], c, rotate=[-s*az, 0, 0], mode="sub"))
        return grp(n, kids, **k)
    wb, wt, db, dt = .285, .185, .215, .125
    body = [taper("body", wb, wt, db, dt, 0, H, BRZ),
            box("shoulder", [0, H, 0], [wt + .002, .05, dt + .002], BRZ, round=.45),
            taper("lip", wb + .026, wb + .012, db + .026, db + .012, 0, .034, BRZ_L),
            taper("lip_line", wb - .001, wb - .009, db - .001, db - .009, .050, .064, BRZ_L),
            taper("inside", wb - .034, wt - .034, db - .034, dt - .034, -.03, H - .022, BRZ_D, mode="sub")]
    # lapped sheet seam on each narrow side, with rivet rows
    def xat(y): return wb/2 + (wt - wb)/2*(y/H)
    def zat(y): return db/2 + (dt - db)/2*(y/H)
    lean = math.degrees(math.atan2((wb - wt)/2, H)); leanz = math.degrees(math.atan2((db - dt)/2, H))
    body += [box("seam_strap", [xat(.19) , .19, 0], [.012, .29, .03], BRZ_L, rotate=[0, 0, lean], mirror="x")]
    body += [ball(f"riv_side{i}", [xat(y) + .006, y, 0], .017, RIV, mirror="x") for i, y in enumerate((.085, .155, .225, .295))]
    body += [ball(f"riv_front{i}_{j}", [x, y, zat(y) + .001], .016, RIV, mirror="x") for i, (x0, y) in enumerate(((.082, .092), (.052, .30))) for j, x in enumerate((x0, x0 - .045))]
    # engraved cross panel on the front: raised ring cross
    zc = zat(.19)
    body += [grp("cross", [torus("wheel", .037, .0062, BRZ_L), box("up", [0, -.006, 0], [.019, .128, .010], BRZ_L, round=.3),
                           box("arm", [0, .006, 0], [.100, .019, .010], BRZ_L, round=.3), ball("hub", [0, .006, .003], [.026, .026, .016], RIV)],
                 at=[0, .192, zc + .0015], rotate=[-leanz, 0, 0])]
    # loop handle
    y = H + .02
    handle = [box("foot", [0, H + .026, 0], [.17, .022, .052], BRZ_L, round=.5),
              spl("loop", [[-.056, y, 0, .017], [-.060, y + .065, 0, .0155], [-.066, y + .125, 0, .0155], [-.040, y + .175, 0, .0165], [0, y + .188, 0, .017],
                           [.040, y + .175, 0, .0165], [.066, y + .125, 0, .0155], [.060, y + .065, 0, .0155], [.056, y, 0, .017]], .016, BRZ_L),
              torus("knop", .016, .0085, RIV, at=[.058, H + .045, 0], face="y", mirror="x")]
    about = ("Early Irish handbell: four-sided sheet bell, wider than deep, tapering to a rounded shoulder, with a heavy loop handle. Cut: hollow body. "
             "Added: thickened lip and line above it, riveted side seams, rivet rows, a ringed cross on the front, handle foot and knops. Symmetric in x.")
    t = tags("handbell", ["bell", "church bell", "monk's bell", "saint's bell"], "surface", {"Bronze": "bronze"}, 2)
    return about, t, [L("Bronze", body + handle, .34, 1)]

# ---------------------------------------------------------------- cauldron
def cauldron():
    RO = .235; y_rim = .30
    def arc_r(y):  # globe belly: widest .235 at y .15
        pts = [(0, .0), (.012, .085), (.035, .145), (.065, .188), (.105, .222), (.150, .235), (.195, .228), (.235, .207), (.262, .192), (.30, .196)]
        for (y0, r0), (y1, r1) in zip(pts, pts[1:]):
            if y0 <= y <= y1: return r0 + (r1 - r0)*(y - y0)/(y1 - y0)
        return pts[-1][1]
    outer = [[.0, 0], [.085, .012], [.145, .035], [.188, .065], [.222, .105], [.235, .150], [.228, .195], [.207, .235], [.192, .262], [.196, .30]]
    inner = [[.0, .016], [.080, .028], [.135, .048], [.176, .076], [.207, .112], [.219, .150], [.212, .192], [.192, .228], [.176, .262], [.180, .33]]
    K = 1.22
    outer = [[a, rd(b*K)] for a, b in outer]; inner = [[a, rd(b*K)] for a, b in inner]
    brz = [lathe("bowl", [0, 0, 0], outer, BRZ)]
    brz += [grp("plate_joints", [grp("j", [cyl("o", [0, .105*K, 0], .4, .006, BRZ_D), cyl("i", [0, .105*K, 0], arc_r(.105) - .005, .2, BRZ_D, mode="sub")])], mode="sub")]
    brz += [torus("girth_strap", arc_r(.195) - .001, .007, BRZ_L, at=[0, .195*K, 0], face="y")]
    brz += [grp("rivets_low", [ball("r", [0, 0, 0], .019, BRZ_L)], at=[0, .118*K, 0], repeat=rad(22, arc_r(.118) - .002, "y")),
            grp("rivets_high", [ball("r", [0, 0, 0], .019, BRZ_L)], at=[0, .172*K, 0], repeat=rad(22, arc_r(.172) - .002, "y")),
            lathe("inside", [0, 0, 0], inner, BRZ_D, mode="sub")]
    iron = [grp("rim", [cyl("o", [0, .295+0.066, 0], .212, .034, IRON, round=.3), cyl("i", [0, .295+0.066, 0], .181, .1, IRON_D, mode="sub")]),
            grp("rim_studs", [ball("s", [0, 0, 0], .018, IRON_L)], at=[0, .295+0.066, 0], repeat=rad(18, .212, "y"))]
    # two lugs with ring handles, a forged bail and a chain
    lug = grp("lugs", [box("plate", [.212, .288, 0], [.028, .08, .07], IRON, round=.3),
                       torus("eye", .026, .0105, IRON_L, at=[.228, .335, 0], face="z"),
                       torus("ring", .040, .0105, IRON, at=[.238, .292, 0], face="x"),
                       ball("pin", [.230, .268, .022], .018, IRON_L)], mirror="x", at=[0, 0.066, 0])
    top = .545
    bail = [spl("bail", [[-.228, .340, 0], [-.222, .41, 0], [-.170, .49, 0], [-.085, .535, 0], [0, top, 0], [.085, .535, 0], [.170, .49, 0], [.222, .41, 0], [.228, .340, 0]], .0115, IRON),
            torus("bail_eye", .017, .0105, IRON_L, at=[0, top + .012, 0], face="x")]
    bail = [grp("bail_up", bail, at=[0, 0.066, 0])]
    links = []
    y = top + 0.066 + .050
    for i in range(2):
        face = "z" if i % 2 == 0 else "x"
        s = [.020, .0, .0]
        kids = [box("o", [0, 0, 0], [.050, .078, .021] if face == "z" else [.021, .078, .050], IRON, round=.9),
                box("i", [0, 0, 0], [.022, .050, .08] if face == "z" else [.08, .050, .022], IRON, round=.6, mode="sub")]
        links.append(grp(f"link{i}", kids, at=[0, y, 0]))
        y += .050
    hook = [torus("hang_ring", .028, .0105, IRON_L, at=[0, y + .012, 0], face="x" if False else "z")]
    about = ("Iron Age sheet-metal cauldron on its chain: a round-bottomed globe of riveted bronze plates with a forged iron rim. Cut: hollow bowl, plate joint. "
             "Added: two rows of rivets, girth strap, studded rim, two lugs with drop rings, an arched iron bail, three chain links and a hanging ring. Empty, socket for the stew.")
    t = tags("cauldron", ["cooking pot", "kettle", "hanging pot", "stew pot"], "ceiling", {"Bronze": "bronze", "Iron": "iron"},
             sockets={"stew": {"for": "stew", "at": [0, .29, 0], "size": .38}})
    return about, t, [L("Bronze", brz, .38, 1), L("Iron", iron + [lug] + bail + links + hook, .5, 1)]

ALL = {"brooch_ring": ("jewellery", brooch_ring), "necklace_amber": ("jewellery", necklace_amber), "mirror_bronze": ("household", mirror_bronze),
       "armband_spiral": ("jewellery", armband_spiral), "rings_linked": ("jewellery", rings_linked), "bodhran": ("instruments", bodhran),
       "horn_bronze": ("instruments", horn_bronze), "flute_bone": ("instruments", flute_bone), "whistles_wood": ("instruments", whistles_wood),
       "bells_crotal": ("instruments", bells_crotal), "handbell": ("religious", handbell), "cauldron": ("kitchen", cauldron)}

if __name__ == "__main__":
    for i in sys.argv[1:] or ALL:
        cat, fn = ALL[i]
        about, t, layers = fn()
        d = ROOT / "celtic/props" / cat / i / "candidates"; d.mkdir(exist_ok=True)
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, indent=1), encoding="utf-8")
