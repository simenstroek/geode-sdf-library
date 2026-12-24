"""HE13 heroes: broken sun stone, stepped shrine, lion and serpent spouts, clay tree of life, painted retablo.
Usage: python tools/designs/he13.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)
Radial repeats about z: local +y points outward, the first copy is at the top."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, almond, L
from he01 import Field, view, round_y, drape, spl, frame, curl, R
from he02 import rod, lens, scaled
from he08 import tags, clean
from he11 import visage
TMP = ROOT / "_scratch/he13"
def pol(cx, cy, r, a): return cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a))
def plane(n, p, nn, c, **k):
    """Cut away everything beyond the plane through p with normal nn."""
    nn = np.array(nn, float); nn /= np.linalg.norm(nn); up = (0, 1, 0) if abs(nn[1]) < .9 else (0, 0, 1)
    return box(n, R(np.array(p)+nn*1.5), [5, 5, 3], c, rotate=frame(nn, up), mode="sub", **k)
def tri(n, w, h, d, c, z=0, y=0, **k):
    """Upright triangle, base 2w at y, apex h above it, depth d about z."""
    l = math.hypot(w, h); nx, ny = h/l, w/l
    return grp(n, [box("stock", [0, h/2, 0], [2*w, h, d], c), box("side", [w/2+nx, h/2+ny, 0], [2, 8, d+1], c, rotate=[0, 0, math.degrees(math.atan2(ny, nx))], mode="sub", mirror="x")], at=[0, y, z], **k)
def sector(n, r0, r1, a, d, c, R0, z=0, **k):
    """Piece of a ring, half angle a, seen from a group that sits R0 from the ring's centre."""
    s = math.radians(a)
    return grp(n, [cyl("o", [0, -R0, 0], r1, d, c, axis="z"), cyl("i", [0, -R0, 0], r0, d+1, c, axis="z", mode="sub"),
                   box("cut", [math.cos(s)*1, -R0-math.sin(s)*1, 0], [2, 6, d+1], c, rotate=[0, 0, -a], mode="sub", mirror="x"), box("up", [0, 0, 0], [2*r1*math.sin(s)+.02, 2*(r1-r0)+.1, d+1], c, mode="intersect")], at=[0, 0, z], **k)


# ---------------------------------------------------------------- sun stone
def sun_stone():
    C, CL, D, FL = "#968f7e", "#aaa28e", "#544f45", "#7d7667"
    cy = .80; zf = .215
    P = lambda a, d, t=0, z=0: plane(f"break{a}", (d*math.cos(math.radians(a)), cy+d*math.sin(math.radians(a)), z), (math.cos(math.radians(a)), math.sin(math.radians(a)), t), C, blend=.012)
    stone = [box("boulder", [0, cy, -.02], [2, 2, .47], C), P(97, .76, -.16), P(66, .86, .22), P(27, .78, -.34), P(-6, .87, .20), P(-46, .86, -.30), P(-136, .84, .30), P(-166, .86, -.2), P(171, .86, .24), P(134, .73, -.30)]
    q = lambda n, a, d, z, t: plane(n, (d*math.cos(math.radians(a)), cy+d*math.sin(math.radians(a)), z), (math.cos(math.radians(a)), math.sin(math.radians(a)), t), C, blend=.010)
    stone += [q("chip1", 42, .655, zf, 1.5), q("chip2", -62, .745, zf, 1.1), q("chip3", 160, .745, zf, 1.0), q("chip4", -115, .75, zf, 1.4), q("ledge", -28, .755, zf, 1.9), q("chip5", 112, .735, zf, .9), q("back1", 40, .10, -.255, -4.2), q("back2", 165, .06, -.255, -5), q("back3", -75, .16, -.255, -3.4), q("back4", 105, .40, -.255, -1.7), q("back5", -20, .42, -.255, -1.6), q("back6", -140, .45, -.255, -1.5)]
    f = 1.58; m, p, z, E_, zm = visage(CL, D, CL, wide=1.10, jaw=1.12, eyes="open", mouth="shut", nose=1.12, lip=1.18, LID=CL, EYE=C, brow=1.2)
    band = [grp("headband", [S("cylinder", "roll", [0, .243, -.006], [.246, .050, .200], CL, round=.3), S("cylinder", "line", [0, .243, 0], [1, .024, 1], D, mode="seam", blend=.004),
                             *[box(f"plait{i}", [.022+.044*i, .243, .09], [.007, .06, .10], D, mode="sub", rotate=[0, 12*i, 24], mirror="x") for i in range(3)]]),
            grp("jewel", [cyl("disc", [0, .246, .096], .030, .040, CL, axis="z", round=.3), cyl("ring", [0, .246, .116], .019, .012, D, axis="z", mode="sub"), ball("bead", [0, .246, .110], [.022, .022, .018], CL)]),
            tri("jewel_ray", .021, .040, .05, CL, z=.066, y=.268),
            grp("ear", [cyl("spool", [.140, .118, .012], .038, .070, CL, axis="z", round=.25), cyl("dish", [.140, .118, .048], .026, .022, D, axis="z", mode="sub"), cyl("plug", [.140, .118, .034], .013, .03, CL, axis="z", round=.4), box("drop", [.137, .046, .008], [.034, .062, .05], CL, round=.35), box("lappet", [.139, .188, .004], [.036, .060, .05], CL, round=.3), box("lappet_cut", [.139, .188, .03], [.012, .034, .02], D, mode="sub", round=.4)], mirror="x")]
    face = grp("face", scaled([*m, *p, *band], f), at=[0, cy-.240, zf-.042])
    pol_ = lambda n, kids, k, r, turn=0: grp(n, [grp("wheel", kids, repeat=rad(k, r, "z"))], at=[0, cy, zf], rotate=[0, 0, turn])
    ringz = lambda n, r1, r0, h, c, rd=.1: grp(n, [cyl("o", [0, cy, zf], r1, 2*h, c, axis="z", round=rd), cyl("i", [0, cy, zf], r0, 1, c, axis="z", mode="sub")])
    bowl = cyl("sunk_field", [0, cy, zf+.02], .312, .115, FL, axis="z", mode="sub")
    rings = [ringz("ring", .350, .306, .062, CL, .25), ringz("ring_out", .428, .404, .040, CL, .2), cyl("bead_floor", [0, cy, zf-.0], .404, .012, FL, axis="z") if False else ball("bead", [0, cy, zf+.004], [.040, .040, .062], CL, repeat=rad(28, .377, "z"))]
    big = pol_("great_rays", [tri("ray", .094, .315, .130, CL, y=-.01), tri("ray_sunk", .060, .205, .05, D, z=.070, y=.016, mode="sub"), tri("ray_heart", .030, .120, .110, CL, y=.024), ],
               4, .425)
    small = pol_("small_rays", [tri("ray", .076, .235, .100, CL, y=-.01), tri("ray_sunk", .044, .140, .04, D, z=.054, y=.016, mode="sub")], 4, .425, 45)
    R0 = .54
    slab_ = lambda nm: [sector(nm, .440, .640, 10.6, .110, CL, R0), sector("sunk", .458, .620, 8.7, .05, D, R0, z=.058, mode="sub")]
    fret = pol_("fret_panels", [*slab_("panel"), box("bar_a", [0, -.052, 0], [.106, .022, .104], CL), box("bar_b", [.046, -.008, 0], [.022, .100, .104], CL), box("bar_c", [.004, .042, 0], [.106, .022, .104], CL), box("bar_d", [-.040, .018, 0], [.022, .050, .104], CL), box("bar_e", [-.018, -.004, 0], [.052, .022, .104], CL)], 4, R0, 22.5)
    eye_ = pol_("eye_panels", [*slab_("panel"), cyl("disc", [0, .004, 0], .056, .104, CL, axis="z", round=.1), cyl("disc_cut", [0, .004, .052], .036, .036, D, axis="z", mode="sub"), ball("pupil", [0, .004, .030], [.036, .036, .040], CL)], 4, R0, -22.5)
    tips = pol_("tips", [ball("drop", [0, .012, 0], [.050, .070, .090], CL), ball("drop_side", [.054, -.004, 0], [.040, .052, .080], CL, mirror="x", rotate=[0, 0, -9])], 8, .672, 22.5)
    motif = grp("motif", [*rings, big, small, fret, eye_, tips])
    lost = [q("lost_corner", 50, .53, zf, .75), q("lost_corner2", 26, .66, zf, .9), q("lost_edge", -142, .66, zf, .9)]
    k = lambda n, pts, r=.012: spl(n, [(x, y, zf+.012, rr) for x, y, rr in pts], D, 0, mode="sub", curvature=0)
    crack = []
    for n, pts in [("crack", [(.52, 1.27, .024), (.44, 1.20, .020), (.43, 1.12, .018), (.35, 1.07, .015), (.33, .985, .012)]), ("crack_low", [(-.60, .28, .02), (-.52, .36, .016), (-.50, .44, .013), (-.42, .50, .010)])]:
        s = spl(n, [(x, y, zf+.02, r) for x, y, r in pts], D, 0, mode="sub"); s["curvature"] = 0; crack.append(s)
        s = spl(n+"_deep", [(x, y, zf-.012, r) for x, y, r in pts], D, 0, mode="sub"); s["curvature"] = 0; crack.append(s)
    whole = [grp("stone", [*stone, bowl]), motif, face, *lost, *crack]
    whole = [grp("carving", whole, at=[0, 0, 0]), box("ground", [0, -1.0, 0], [4, 2.0, 4], C, mode="sub")]
    return ("Mass: one thick boulder split by about twenty tilted planes on all sides. Cut: a sunk round field; corners broken off through the finished carving, two cracks. "
            "Relief, all as radial repeats: face ring, 28 beads, thin ring, four great and four small rays with a nested heart, eight ring-sector panels in two motifs (fret, eye), eight leaf tips. In the middle a full human sun face with plaited headband, jewel and ear spools, mirror x. An invented design.",
            tags("carving", ["sun stone", "calendar stone", "aztec sun", "carved boulder", "sun disc", "ancient stone"], "ground", {"Stone": {"material": "basalt", "finish": ["carved"], "condition": ["broken", "weathered"]}}, depicts="sun", setting=["ruins"]), [L("Stone", whole, .85)])


# ---------------------------------------------------------------- stepped shrine
def temple_step():
    C, C2, J, DK = "#a39b86", "#b3aa93", "#5d5749", "#6f6857"
    def courses(ys, x, z0, z1, pitch, col=J):
        """Bond as seams: beds as thin lines, heads as staggered bars, on fronts and sides."""
        k = [box(f"bed{i}", [0, y, 0], [20, .5, 20], col, mode="seam", blend=.020) for i, y in enumerate([])]
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            o = pitch/2*(i % 2); n = 2*math.ceil(x/pitch/2)+1; m = 2*math.ceil((z1-z0)/2/pitch/2)+1
            k += [box(f"course{i}", [0, (a+b)/2, 0], [20, b-a, 20], col, mode="seam", blend=.018)] if i % 2 == 0 else []
            k += [grp(f"heads{i}", [box("h", [0, 0, 0], [pitch, b-a, 20], col, repeat=lin(n, 1, 1, 2*pitch, 0, 0))], at=[o, (a+b)/2, 0], mode="seam", blend=.018),
                  grp(f"side_heads{i}", [box("h", [0, 0, 0], [20, b-a, pitch], col, repeat=lin(1, 1, m, 0, 0, 2*pitch))], at=[0, (a+b)/2, (z0+z1)/2+o], mode="seam", blend=.018)]
        return k
    def tier(n, w, z0, z1, ys, pitch, batter=0, c=C):
        h = ys[-1]-ys[0]; b = [box("body", [0, (ys[0]+ys[-1])/2, (z0+z1)/2], [w, h, z1-z0], c, round=.02)]
        if batter:
            a = math.degrees(math.atan2(batter, h)); ym = (ys[0]+ys[-1])/2
            b += [box("batter_x", [w/2-batter/2+2*math.cos(math.radians(a)), ym+2*math.sin(math.radians(a)), 0], [4, 12, 20], c, rotate=[0, 0, a], mode="sub", mirror="x"),
                  box("batter_f", [0, ym+2*math.sin(math.radians(a)), z1-batter/2+2*math.cos(math.radians(a))], [20, 12, 4], c, rotate=[-a, 0, 0], mode="sub"),
                  box("batter_b", [0, ym+2*math.sin(math.radians(a)), z0+batter/2-2*math.cos(math.radians(a))], [20, 12, 4], c, rotate=[a, 0, 0], mode="sub")]
        return grp(n, [*b, *courses(ys, w, z0, z1, pitch)])
    slab = lambda n, w, z0, z1, y0, y1, c=C2, rd=.12, pitch=None: grp(n, [box("slab", [0, (y0+y1)/2, (z0+z1)/2], [w, y1-y0, z1-z0], c, round=rd), *([grp("joints", [box("j", [0, (y0+y1)/2, 0], [pitch, 2, 20], J, repeat=lin(3, 1, 1, 2*pitch, 0, 0))], mode="seam", blend=.016),
                                                       grp("joints_z", [box("j", [0, (y0+y1)/2, (z0+z1)/2], [20, 2, pitch], J, repeat=lin(1, 1, 3, 0, 0, 2*pitch))], mode="seam", blend=.016)] if pitch else [])])
    base = [tier("terrace_low", 5.30, -2.95, 1.45, [0, .36, .70], .80), slab("terrace_edge", 5.38, -2.99, 1.49, .66, .80, C2, .15),
            tier("terrace_high", 4.30, -2.50, .98, [.78, 1.12, 1.44, 1.74], .74, .16), slab("floor", 4.34, -2.52, 1.00, 1.70, 1.94, C2, .12, .86)]
    # framed sunk panels with a carved ring on the high terrace, both sides of the stair and round the sides
    def panel(n, at, yaw=0, **k): return grp(n, [box("field", [0, 0, .10], [.92, .52, .30], DK, mode="sub")], at=at, rotate=[-9 if not yaw else 0, yaw, 0], **k)
    disc = lambda n, x, z, y, yaw, **k: grp(n, [box("plaque", [0, 0, 0], [.94, .56, .16], C2, round=.12), box("sunk", [0, 0, .08], [.80, .42, .07], DK, mode="sub"), cyl("ring", [0, 0, .02], .185, .15, C2, axis="z", round=.1), cyl("ring_cut", [0, 0, .10], .125, .08, DK, axis="z", mode="sub"), cyl("boss", [0, 0, .03], .065, .14, C2, axis="z", round=.3),
                                                box("bar", [.305, 0, .02], [.075, .34, .13], C2, mirror="x")], at=[x, y, z], rotate=[-8.5, yaw, 0], **k)
    base += [disc("plaque_front", 1.50, .925, 1.24, 0, mirror="x"), disc("plaque_back", 1.15, -2.445, 1.24, 180, mirror="x"), grp("plaques_side", [disc("plaque_a", 2.095, -1.55, 1.24, 90), disc("plaque_b", 2.095, .02, 1.24, 90)], mirror="x")]
    # stair
    n = 8; rise = 1.94/n; run = .235; z0 = .98
    steps = [box(f"step{i}", [0, rise*(n-1-i)/2+.0, z0+run*(i+.5)-.10], [1.44, rise*(n-1-i), run+.24], C if i % 2 else C2, round=.03) for i in range(n-1)]
    ang = math.degrees(math.atan2(rise, run)); zt, zb = z0, z0+run*(n-1)
    cheek = grp("cheek", [box("stock", [.86, 1.02, 1.75], [.30, 2.04, 1.94], C2, round=.05), plane("rake", (0, 2.10, z0+.12), (0, run, rise), C2), box("rake_line", [.86, 0, 0], [.17, 9, 9], J, mode="seam", blend=.018)], mirror="x")
    foot = [grp("stair_block", [box("cube", [.86, .20, zb+.16], [.38, .40, .40], C2, round=.1), cyl("scroll", [1.05, .20, zb+.16], .135, .10, J, axis="x", mode="seam", blend=.018), ball("scroll_eye", [1.05, .20, zb+.16], [.08, .11, .11], C2)], mirror="x")]
    # shrine
    zc = -1.10; F_ = zc+.98
    door = [box("door", [0, 1.94+.80, zc+.55], [1.10, 1.60, 1.50], "#4a4437", mode="sub")]
    house = grp("shrine", [slab("plinth", 3.02, zc-1.08, zc+1.08, 1.92, 2.18, C2, .15), tier("walls", 2.72, zc-.94, zc+.94, [2.16, 2.55, 2.93, 3.31, 3.68], .62), *door])
    jambs = grp("jambs", [box("pier", [.77, 2.93, F_+.04], [.42, 1.50, .34], C2, round=.06), box("pier_foot", [.77, 2.22, F_+.06], [.52, .20, .42], C2, round=.12), box("pier_cap", [.77, 3.56, F_+.06], [.52, .16, .42], C2, round=.12), box("pier_sunk", [.77, 2.90, F_+.23], [.20, .90, .08], DK, mode="sub")], mirror="x")
    lintel = grp("lintel", [box("beam", [0, 3.60, F_+.02], [1.60, .26, .30], C2, round=.06), box("beam_line", [0, 3.60, 0], [9, .12, 9], J, mode="seam", blend=.014)])
    fr = 3.66
    entab = [slab("cornice_low", 3.02, zc-1.09, zc+1.09, fr, fr+.14, C2, .2), box("frieze", [0, fr+.28, zc], [2.80, .32, 1.96], DK),
             grp("fret_front", [grp("fret", [box("a", [-.10, .0, 0], [.07, .26, .09], C2), box("b", [0, .095, 0], [.26, .07, .09], C2), box("c", [.095, .02, 0], [.07, .20, .09], C2), box("d", [.04, -.055, 0], [.16, .06, .09], C2)])], at=[0, fr+.28, zc+.985], repeat=lin(7, 1, 1, .385, 0, 0)),
             box("dentil_side", [1.41, fr+.28, zc], [.08, .22, .17], C2, repeat=None, mirror="x"),
             grp("side_blocks", [box("block", [1.41, 0, 0], [.09, .22, .20], C2, repeat=lin(1, 1, 5, 0, 0, .385)), box("block_cut", [1.46, 0, 0], [.05, .10, .09], DK, mode="sub", repeat=lin(1, 1, 5, 0, 0, .385))], at=[0, fr+.28, zc], mirror="x"),
             grp("back_blocks", [box("block", [0, 0, 0], [.20, .22, .09], C2, repeat=lin(7, 1, 1, .385, 0, 0))], at=[0, fr+.28, zc-.985]),
             slab("cornice_high", 3.16, zc-1.16, zc+1.16, fr+.43, fr+.62, C2, .2, .78)]
    y = fr+.62
    crest = []
    for i, (w, d) in enumerate([(2.44, 1.50), (1.90, 1.24), (1.34, .98), (.78, .74)]):
        crest.append(grp(f"crest{i}", [box("block", [0, y+.19, zc], [w, .40, d], C2 if i % 2 else C, round=.10), *([grp("heads", [box("h", [.0, 0, 0], [w/3, 2, 9], J)], at=[0, y, 0], mode="seam", blend=.016)] if i < 3 else [])])); y += .37
    y0 = fr+.62
    crest += [box("crest_cap", [0, y+.05, zc], [.94, .13, .88], C2, round=.2),
              grp("niche_front", [grp("bay", [box("bay", [0, y0+.50, zc+.42], [.86, 1.02, .86], C2, round=.05), cyl("bay_top", [0, y0+1.00, zc+.42], .43, .86, C2, axis="z")]), grp("hole", [box("h", [0, y0+.52, zc+.86], [.56, .84, .44], "#4a4437"), cyl("ht", [0, y0+.94, zc+.86], .28, .44, "#4a4437", axis="z")], mode="sub"),
                                  box("sill", [0, y0+.06, zc+.62], [.98, .12, .62], C2, round=.15)])]
    # sun mask in the niche
    mm, pp, *_ = visage(C2, J, C2, wide=1.08, jaw=1.10, eyes="open", mouth="shut", nose=1.2, lip=1.2, LID=C2, EYE=C)
    crest.append(grp("niche_head", scaled([*mm, *pp, S("cylinder", "band", [0, .246, 0], [.250, .056, .210], C2, round=.3), cyl("spool", [.120, .11, .0], .034, .07, C2, axis="z", round=.3, mirror="x"), box("neck", [0, 0, -.03], [.15, .10, .10], C2, round=.3)], 2.2), at=[0, y0+.24, zc+.74]))
    chips = [plane("chip1", (2.60, .74, 1.40), (1, .9, .8), C), plane("chip2", (-2.62, .74, -2.90), (-1, .8, -.7), C), box("chip3", [-2.18, 1.96, 1.02], [.34, .16, .22], C, rotate=[20, 38, 12], mode="sub"), box("chip4", [1.60, fr+.64, zc+1.18], [.30, .14, .20], C, rotate=[16, -40, 9], mode="sub")]
    whole = [*base, *steps, cheek, *foot, house, jambs, lintel, *entab, *crest, *chips]
    T, T2 = "#a95f3c", "#6b3320"
    bz = .42; by = 1.93
    pot = [grp("brazier", [lathe("body", [0, by+.25, 0], [[.17, -.26], [.165, -.22], [.115, -.16], [.095, -.10], [.12, -.03], [.185, .05], [.215, .13], [.222, .19], [.245, .215], [.245, .25]], T), lathe("bowl", [0, by+.45, 0], [[0, -.17], [.09, -.15], [.16, -.06], [.185, .08]], T2, mode="sub"),
                          box("slot", [0, by+.07, 0], [.05, .10, .05], T2, mode="sub", repeat=rad(6, .165)), ball("stud", [0, by+.36, 0], [.06, .06, .05], T, repeat=rad(10, .215))], at=[0, 0, bz])]
    return ("Mass: two terraces (the upper one battered) with projecting edge slabs, a shrine block on a plinth, and a four-step roof crest. Cut: doorway recess, arched niche, sunk panels; masonry bond as seams that run round all faces, broken corners. "
            "Repeats: fret frieze, frieze blocks, plaques. Added: eight-step stair between raked cheeks with scroll blocks, door piers and lintel, a mask in the niche, a clay brazier. Mirror x.",
            tags("temple", ["shrine", "stepped temple", "pyramid temple", "maya temple", "aztec temple", "altar"], "ground", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["weathered", "chipped"]}, "Terracotta": {"material": "terracotta"}}, setting=["ruins", "shrine"],
                 sockets={"incense": {"for": "smoke", "at": [0, by+.42, bz], "size": .30}}), [L("Stone", whole, .88), L("Terracotta", pot, .7)])


# ---------------------------------------------------------------- wall block with a round sunk field
def block(w, h, t, c, d, chips, r=0, fl=None):
    k = [box("block", [0, h/2, t/2], [w, h, t], c, round=.14)]
    if r: k += [cyl("sunk_field", [0, h/2, t], r, .050, fl, axis="z", mode="sub"), cyl("field_line", [0, h/2, t], r+.028, .1, d, axis="z", mode="seam", blend=.007)]
    return grp("wall_block", [*k, *[box(f"chip{i}", a, s, c, rotate=o, mode="sub") for i, (a, s, o) in enumerate(chips)]])


# ---------------------------------------------------------------- lion spout
def spout_lion():
    C, CL, G, E = "#a19a8b", "#aca595", "#625c50", "#b6af9f"
    mass = [ball("cranium", [0, .055, .08], [.40, .38, .36], C), ball("cheek", [.115, -.030, .10], [.20, .26, .26], C, blend=.05, mirror="x"),
            ball("muzzle", [0, -.020, .27], [.250, .165, .28], C, blend=.05), spl("nose_bridge", [(0, .125, .20, .050), (0, .075, .30, .044), (0, .038, .385, .040)], C, .04),
            box("maw", [0, -.115, .16], [.255, .26, .30], C, round=.7, blend=.045), ball("whisker_pad", [.060, -.046, .350], [.142, .124, .140], C, blend=.014, mirror="x"),
            spl("cheekbone", [(.10, .005, .245, .030), (.155, .020, .175, .042), (.185, .0, .09, .045)], C, .035, mirror="x"),
            spl("brow", [(.030, .118, .250, .026), (.080, .160, .232, .036), (.140, .150, .182, .035), (.180, .100, .130, .025)], C, .020, mirror="x"),
            ball("forehead_lobe", [.055, .190, .175], [.12, .11, .10], C, blend=.03, mirror="x"),
            spl("jaw", [(.145, -.150, .04, .060), (.118, -.225, .16, .050), (.062, -.245, .275, .044), (0, -.246, .305, .046)], C, .03, mirror="x"), ball("jaw_floor", [0, -.232, .15], [.23, .075, .34], C, blend=.03)]
    F = Field(mass); cy_ = round_y(.13); side = view([0, 0, 0], 90); both = lambda p, q, s=0: side(p, q) if s else cy_(p, q)
    nose = [ball("nose", [0, .038, .412], [.126, .060, .070], C, blend=.012), ball("nose_wing", [.040, .026, .404], [.058, .056, .062], C, blend=.010, mirror="x")]
    lip = drape(F, "lip", both, [(0, -.092), (25, -.096), (50, -.092), (-.235, -.082, 1), (-.175, -.090, 1), (-.130, -.115, 1), (-.112, -.150, 1), (-.130, -.188, 1), (-.175, -.206, 1), (-.235, -.212, 1), (50, -.215), (25, -.218), (0, -.220)], .0185, C, rise=.017, taper=False, blend=.012)
    mouth = grp("mouth", [cyl("corner", [0, -.150, .145], .040, 1, G, axis="x"), box("upper", [0, -.128, .39], [1, .078, .50], G, rotate=[-4, 0, 0]), box("lower", [0, -.172, .39], [1, .078, .50], G, rotate=[4, 0, 0])], mode="sub", blend=.006)
    throat = [cyl("throat", [0, -.150, .14], .062, .20, "#39342c", axis="z", mode="sub", blend=.01)]
    ve = view([.088, .070, .2], 32, 4); ec, en = F.hit(*ve(0, 0)); fr = frame(en, [0, 1, 0])
    eye = [ball("socket", R(ec+en*.006), [.112, .084, .060], G, mode="sub", blend=.010, mirror="x", rotate=fr), ball("eyeball", R(ec-en*.020), [.082, .082, .082], E, mirror="x"),
           grp("pupil", [cyl("ring", [0, 0, 0], .017, .2, G, axis="z")], at=R(ec), rotate=fr, mirror="x", mode="seam", blend=.0055),
           drape(F, "lid_upper", ve, [(-.058, -.020), (-.036, .024), (0, .040), (.038, .026), (.064, -.004)], [.0100, .0115, .0125, .0115, .0100], CL, rise=.013, blend=.004),
           drape(F, "lid_lower", ve, [(-.058, -.020), (-.028, -.036), (.010, -.040), (.042, -.026), (.064, -.004)], [.0100, .0100, .0105, .0100, .0100], CL, rise=.009, blend=.004)]
    H = Field(mass+nose+[lip]); vm = view([.075, -.03, .3], 50); top = view([0, .15, .15], 0, 45)
    cuts = [ball("nostril", [.036, .022, .436], [.040, .024, .046], G, mode="sub", blend=.004, mirror="x", rotate=[0, 0, 30]), drape(H, "philtrum", view([0, 0, 0]), [(0, .004), (0, -.030), (0, -.068)], .0105, G, sink=.010, taper=False, mirror=None)]
    for i, y in enumerate((.028, .002, -.024)):
        cuts.append(drape(H, f"whisker{i}", vm, [(-.044, y-.012), (0, y+.004), (.045, y+.010), (.080, y+.018)], .0100, G, sink=.0075, blend=.002))
    cuts += [drape(H, "furrow", top, [(0, -.075), (0, -.02), (0, .05), (0, .11)], .0115, G, sink=.010, blend=.003, mirror=None), drape(H, "furrow_side", top, [(.030, -.035), (.050, .010), (.095, .035), (.145, .010)], .0105, G, sink=.009, blend=.003),
             drape(H, "nose_fold", view([.05, .05, .3], 48), [(-.075, .015), (-.045, .040), (-.010, .040)], .0100, G, sink=.007, blend=.002), drape(H, "cheek_fold", side, [(-.250, -.030), (-.180, -.020), (-.115, -.045), (-.085, -.110), (-.100, -.180)], .0110, G, sink=.010, blend=.003)]
    ear = grp("ear", [ball("shell", [0, 0, 0], [.140, .150, .080], C), ball("bowl", [0, -.006, .042], [.090, .100, .074], G, mode="sub", blend=.006), spl("inner", [(-.030, -.040, .020, .012), (-.018, 0, .018, .011), (.004, .026, .014, .010)], C, .006)], at=[.170, .205, .085], rotate=[-14, 26, -36], mirror="x", blend=.015)
    fang = lambda n, p, c=E: spl(n, p, c, 0, mirror="x")
    teeth = [fang("fang_up", [(.072, -.088, .352, .0235), (.077, -.140, .366, .0190), (.074, -.196, .356, .0100)]), fang("fang_low", [(.050, -.212, .305, .0200), (.052, -.165, .318, .0160), (.050, -.125, .316, .0100)]),
             ball("incisor", [.018, -.104, .388], [.032, .048, .030], E, mirror="x"), ball("incisor2", [.045, -.102, .378], [.028, .044, .028], E, mirror="x")]
    for i, z in enumerate((.300, .255, .210)): teeth += [ball(f"molar_up{i}", [.094+.006*i, -.100-.003*i, z], [.030, .052, .040], E, mirror="x"), ball(f"molar_low{i}", [.086+.008*i, -.203, z-.01], [.030, .050, .038], E, mirror="x")]
    tongue = [spl("tongue", [(0, -.205, .14, .040), (0, -.196, .25, .040), (0, -.205, .335, .038), (0, -.250, .372, .034), (0, -.290, .368, .024)], CL, .0), spl("tongue_side", [(.018, -.203, .16, .034), (.020, -.197, .25, .034), (.018, -.206, .333, .032), (.012, -.252, .366, .028)], CL, .012, mirror="x"),
              spl("tongue_groove", [(0, -.160, .18, .012), (0, -.152, .26, .012), (0, -.165, .350, .012), (0, -.215, .408, .011)], G, .004, mode="sub")]
    # mane: S-curled locks in two rows
    def lock(s, c): return [spl("lock", [(0, -.06*s, -.006, .036*s), (.004*s, 0, .012, .042*s), (-.008*s, .055*s, .012, .036*s), (.014*s, .100*s, .002, .018*s)], c, .004),
                            *[spl(f"strand{i}", [(x*s, -.05*s, .043*s, .010), ((x+.003)*s, 0, .061*s, .010), ((x-.007)*s, .045*s, .056*s, .010), ((x*.4)*s, .078*s, .046*s, .010)], G, .002, mode="sub") for i, x in enumerate((-.015, .015))]]
    mane = [grp("mane_back", [grp("locks", lock(1.08, C), repeat=rad(17, .255, "z"))], at=[0, 0, -.004]), grp("mane_front", [grp("ring", [grp("locks", lock(.92, CL), repeat=rad(14, .205, "z"))], rotate=[0, 0, 11])], at=[0, 0, .058])]
    collar = cyl("mane_root", [0, 0, .02], .225, .10, C, axis="z", round=.4)
    hd = [grp("beast", [*mass, *nose, lip, mouth, *throat, *eye, *cuts, ear, *teeth, *tongue])]
    T, Hc = .20, .405
    whole = [block(.80, .80, T, C, G, [([.41, .81, .21], [.12, .08, .08], [22, 20, 42]), ([-.41, .10, .21], [.05, .16, .05], [6, 40, 8]), ([-.41, .81, .21], [.07, .06, .09], [30, 20, -40])], .362, "#857e70"), grp("head", [collar, *mane, *hd], at=[0, Hc, T-.022])]
    return ("Mass: a square block with a round sunk field; a lion's head of blended masses (cranium, cheeks, muzzle, whisker pads, brows, jaw). Cut: open mouth as one wedge with a bored throat for the water, eye sockets, nostrils, whisker, forehead and cheek lines draped on the surface, a gutter down the tongue. "
            "Repeats: two rows of curled mane locks round the head. Added: fangs, teeth, lids, eyeballs, round ears. Mirror x. Flat back at z 0.",
            tags("spout", ["lion head", "lion spout", "fountain head", "gargoyle", "wall fountain", "stone lion"], "wall", {"Stone": {"material": "limestone", "finish": ["carved"], "condition": ["chipped"]}}, depicts="lion", setting=["town", "garden"],
                 sockets={"spout": {"for": "water", "at": [0, Hc-.128, T+.26], "dir": [0, -.35, .94], "size": .06}}), [L("Stone", whole, .82)])


# ---------------------------------------------------------------- serpent spout
def spout_serpent():
    C, CL, G, E = "#8b9084", "#999e90", "#4e5349", "#b3b4a2"
    mass = [ball("neck", [0, -.01, .02], [.44, .46, .30], C), ball("cranium", [0, .075, .13], [.36, .29, .36], C, blend=.04),
            spl("snout_top", [(0, .125, .22, .070), (0, .090, .34, .062), (0, .085, .45, .058), (0, .130, .535, .050), (0, .190, .550, .036)], C, .05), spl("snout_side", [(.085, .030, .16, .078), (.078, .020, .30, .066), (.060, .025, .42, .056), (.040, .045, .490, .045)], C, .04, mirror="x"),
            spl("brow", [(.045, .150, .315, .026), (.095, .185, .255, .038), (.150, .180, .165, .042), (.190, .125, .080, .034)], C, .018, mirror="x"),
            box("maw", [0, -.100, .13], [.300, .24, .24], C, round=.7, blend=.04), spl("jaw", [(.150, -.130, .04, .066), (.128, -.200, .17, .052), (.082, -.222, .32, .044), (0, -.215, .405, .046)], C, .03, mirror="x"), ball("jaw_floor", [0, -.205, .20], [.25, .075, .42], C, blend=.03)]
    F = Field(mass); cy_ = round_y(.13); side = view([0, 0, 0], 90); both = lambda p, q, s=0: side(p, q) if s else cy_(p, q)
    lip = drape(F, "lip", both, [(0, -.004), (14, -.012), (-.400, -.030, 1), (-.300, -.046, 1), (-.200, -.050, 1), (-.130, -.070, 1), (-.104, -.105, 1), (-.130, -.142, 1), (-.200, -.165, 1), (-.300, -.180, 1), (18, -.182), (0, -.182)], .0205, CL, rise=.018, taper=False, blend=.010)
    mouth = grp("mouth", [cyl("corner", [0, -.105, .150], .040, 1, G, axis="x"), box("upper", [0, -.078, .45], [1, .110, .64], G, rotate=[-5, 0, 0]), box("lower", [0, -.128, .45], [1, .100, .64], G, rotate=[4, 0, 0])], mode="sub", blend=.006)
    throat = cyl("throat", [0, -.105, .14], .068, .20, "#2f332c", axis="z", mode="sub", blend=.01)
    ve = view([.115, .085, .2], 48, 3); ec, en = F.hit(*ve(0, 0)); fr = frame(en, [0, 1, 0])
    eye = [ball("socket", R(ec+en*.004), [.122, .110, .056], G, mode="sub", blend=.008, mirror="x", rotate=fr), ball("eyeball", R(ec-en*.018), [.094, .094, .094], E, mirror="x"),
           grp("pupil", [cyl("ring", [0, 0, 0], .021, .2, G, axis="z", mode="add")], at=R(ec), rotate=fr, mirror="x", mode="seam", blend=.0065),
           drape(F, "lid_upper", ve, [(-.066, -.010), (-.044, .036), (0, .054), (.044, .036), (.068, -.012)], [.0105, .0130, .0145, .0130, .0105], CL, rise=.016, blend=.003), drape(F, "lid_lower", ve, [(-.066, -.010), (-.038, -.044), (.004, -.054), (.044, -.040), (.068, -.012)], [.0105, .0115, .0120, .0115, .0105], CL, rise=.011, blend=.003)]
    # curled nostrils and curled brow ends
    nos = [curl("nostril_scroll", [.066, .078, .470], [-8, 62, 0], .052, .056, CL, G, turns=1.15, w=.0105, start=200, mirror="x", blend=.010), spl("snout_roll", [(0, .165, .545, .036), (0, .205, .520, .031), (0, .216, .478, .026), (0, .188, .452, .020)], CL, .006),
           curl("brow_scroll", [.196, .170, .085], [-14, 58, 0], .066, .062, CL, G, turns=1.25, w=.0115, start=150, mirror="x", blend=.006), ]
    H = Field([*mass, lip]); vm = view([.075, .0, .32], 74); sd = side
    cuts = [drape(H, "snout_line", sd, [(-.200, .010), (-.290, .022), (-.375, .020), (-.420, .035)], .0110, G, sink=.010, blend=.003), drape(H, "snout_line2", sd, [(-.255, .066), (-.320, .062), (-.385, .062)], .0105, G, sink=.009, blend=.003),
            drape(H, "cheek_fold", sd, [(-.185, -.018), (-.120, -.030), (-.075, -.070), (-.070, -.125), (-.100, -.175)], .0115, G, sink=.0105, blend=.003), drape(H, "jaw_line", sd, [(-.110, -.222), (-.200, -.232), (-.300, -.238), (-.370, -.232)], .0110, G, sink=.010, blend=.003)]
    # scale plates down the crown, each overlapping the next
    crown = []; tp = Field(mass); top = view([0, .2, .15], 0, 60)
    for i, (b, w) in enumerate([(.100, .125), (.040, .115), (-.020, .100), (-.078, .082), (-.130, .064)]):
        p, nn = tp.hit(*top(0, b)); a = frame(nn, [0, 0, 1]); p[0] = 0
        crown.append(grp(f"plate{i}", [ball("plate", [0, 0, .006], [w, w*.95, .046], CL), ball("rib", [0, w*.10, .030], [w*.20, w*.55, .018], G, mode="sub")], at=R(p), rotate=[a[0]-10, a[1], a[2]]))
    fang = lambda n, p, c=E: spl(n, p, c, 0, mirror="x")
    teeth = [fang("fang_up", [(.058, -.018, .440, .0250), (.066, -.080, .452, .0205), (.064, -.140, .428, .0150), (.058, -.180, .394, .0100)]), fang("fang_low", [(.066, -.175, .355, .0200), (.070, -.125, .366, .0155), (.068, -.082, .356, .0100)])]
    for i, z in enumerate((.365, .305, .245, .190)): teeth += [ball(f"tooth_up{i}", [.082+.008*i, -.055-.005*i, z], [.032, .062-.006*i, .042], E, mirror="x", rotate=[14, 0, 0])]
    for i, z in enumerate((.290, .235, .185)): teeth += [ball(f"tooth_low{i}", [.094+.007*i, -.162, z], [.030, .050, .038], E, mirror="x")]
    tongue = [spl("tongue", [(0, -.170, .12, .038), (0, -.158, .26, .038), (0, -.160, .36, .036), (0, -.172, .440, .032)], CL), spl("tongue_side", [(.020, -.168, .14, .030), (.022, -.157, .26, .030), (.020, -.160, .36, .028), (.018, -.172, .440, .026), (.032, -.205, .500, .021), (.050, -.255, .515, .017), (.066, -.290, .500, .010)], CL, .010, mirror="x"),
              spl("tongue_groove", [(0, -.120, .16, .012), (0, -.112, .27, .012), (0, -.118, .36, .012), (0, -.134, .44, .012)], G, .003, mode="sub")]
    hd = grp("beast", [*mass, lip, mouth, throat, *eye, *cuts, *nos, *crown, *teeth, *tongue])
    def feather(s, c): return [lens("vane", [0, .02*s, 0], .100*s, .036*s, .026, c, rotate=[0, 0, 90]), lens("quill", [0, .035*s, .026], .070*s, .0075, .020, G, rotate=[0, 0, 90], mode="sub"),
                               box("barb", [.020*s, .030*s, .026], [.040*s, .0095, .026], G, rotate=[0, 0, 40], mode="sub", mirror="x"), box("barb2", [.020*s, -.004*s, .026], [.046*s, .0095, .026], G, rotate=[0, 0, 40], mode="sub", mirror="x")]
    ruff = [grp("ruff_back", [grp("tilt", [grp("feathers", feather(1.18, C), rotate=[14, 0, 0])], repeat=rad(16, .290, "z"))], at=[0, 0, .012]),
            grp("ruff_front", [grp("ring", [grp("tilt", [grp("feathers", feather(.95, CL), rotate=[20, 0, 0])], repeat=rad(14, .218, "z"))], rotate=[0, 0, 12.86])], at=[0, 0, .066])]
    collar = cyl("ruff_root", [0, 0, .015], .245, .10, C, axis="z", round=.4)
    T, Hc = .20, .46
    whole = [block(.88, .92, T, C, G, [([.45, .93, .21], [.11, .08, .08], [20, 24, 40]), ([-.45, .30, .21], [.05, .18, .05], [4, 42, -5])]), grp("head", [collar, *ruff, hd], at=[0, Hc, T-.004])]
    # sunk step corners on the block
    whole[0]["children"] += [grp("corner_steps", [box("s1", [.385, .825, .20], [.07, .12, .05], G), box("s2", [.345, .855, .20], [.15, .06, .05], G)], mode="sub", mirror="x"), grp("corner_steps_low", [box("s1", [.385, .095, .20], [.07, .12, .05], G), box("s2", [.345, .065, .20], [.15, .06, .05], G)], mode="sub", mirror="x")]
    return ("Mass: a wall block; a feathered serpent's head of blended masses (neck, crown, long snout turned up at the tip, heavy brow, jaw). Cut: open mouth as one wedge with a bored throat for the water, sockets, lines draped along the snout and jaw, scroll grooves, a gutter down the tongue. "
            "Repeats: two rows of ribbed feathers round the neck. Added: hooked fangs, teeth, forked tongue, scrolls at nostril and brow, overlapping crown plates. Mirror x. Flat back at z 0.",
            tags("spout", ["serpent head", "feathered serpent", "dragon head", "fountain head", "gargoyle", "stone snake"], "wall", {"Stone": {"material": "stone", "finish": ["carved"], "condition": ["chipped"]}}, depicts="serpent", setting=["ruins"],
                 sockets={"spout": {"for": "water", "at": [0, Hc-.095, T+.33], "dir": [0, -.3, .95], "size": .07}}), [L("Stone", whole, .82)])


# ---------------------------------------------------------------- tree of life
def tree_of_life():
    C, CL, CD, D = "#b06a43", "#c27c50", "#944f30", "#5e2c1a"
    W = .0125
    def loop(n, cx, cy, r): return spl(n, [(*pol(cx, cy, r, 180+360*i/10), 0, W) for i in range(11)], C, .007, mirror="x")
    loops = {"low_in": (.086, .222, .055), "low_out": (.190, .243, .050), "mid_in": (.082, .350, .056), "mid_out": (.186, .358, .051), "top": (.068, .470, .052)}
    base = [lathe("base", [0, .05, 0], [[.104, -.05], [.110, -.046], [.112, -.038], [.109, -.031], [.099, -.027], [.090, -.018], [.074, -.003], [.058, .014], [.046, .034], [.038, .056], [.034, .075]], C),
            spl("trunk", [(0, .09, 0, .035), (0, .16, 0, .031), (0, .25, 0, .026), (0, .36, 0, .021), (0, .46, 0, .016), (0, .535, 0, .013)], C, .008)]
    base += [grp("roots", [grp("root", [spl("r", [(0, .122, -.048, .010), (.004, .075, -.022, .0115), (-.004, .045, .000, .0115), (.004, .026, .018, .010)], CL, .003)], repeat=rad(7, .068))]),
             grp("foot_cuts", [ball("leaf_cut", [0, .046, 0], [.017, .036, .020], D, repeat=rad(7, .0665))], rotate=[0, 180/7, 0], mode="sub")]
    tree = [grp("frame", [*base, *[loop(k, *v) for k, v in loops.items()]])]
    parts = []
    def leaf(n, x, y, a, s=1, c=CL): 
        return grp(n, [rod("stalk", (-.040*s, 0, 0), (-.012*s, 0, 0), .0058, C), grp("blade", [almond("edge", [0, 0, 0], .0185*s, .034*s, .05, c, rotate=[0, 0, 90]), ball("pillow", [0, 0, 0], [.080*s, .050*s, .024], c, mode="intersect", blend=.002)]), box("rib", [.001*s, 0, .0130], [.048*s, .0036, .010], D, mode="sub", mirror="z")], at=[x, y, 0], rotate=[0, 0, a], mirror="x")
    def on_loop(k, a, s=1, off=.040, c=CL):
        cx, cy, r = loops[k]; x, y = pol(cx, cy, r+off*s, a); parts.append(leaf(f"leaf_{k}_{a}", x, y, a, s, c))
    for k, a, s in [("low_out", -100, 1.05), ("low_out", -64, 1.15), ("low_out", -28, 1.2), ("low_out", 6, 1.15), ("mid_out", -32, .85), ("mid_out", 40, 1.2), ("mid_out", 74, 1.2), ("top", 14, 1.1), ("top", 48, 1.25), ("top", 84, 1.1), ("low_in", -80, 1.1)]: on_loop(k, a, s)
    def flower(n, x, y, r, m=6, z=0, d=.018, mir="x", cent=.0): 
        kids = [grp("petal", [ball("p", [0, 0, 0], [r*.80, r*1.05, d], CL), box("p_cut", [0, -r*.05, d/2], [r*.10, r*.60, d*.45], D, mode="sub", mirror="z")], repeat=rad(m, r*.62, "z")), ball("eye", [0, 0, 0], [r*.70, r*.70, d*1.7], CD), cyl("eye_ring", [0, 0, 0], r*.17, 1, D, axis="z", mode="seam", blend=.0022)]
        return grp(n, kids, at=[x, y, z], **({"mirror": mir} if mir else {}))
    parts += [flower("crown_flower", 0, .575, .038, 6, d=.022, mir=None), flower("side_flower", *pol(*loops["mid_out"][:2], .082, 2), .032, 6, d=.020)]
    for i, (y, z, r) in enumerate([(.222, .030, .021), (.350, .024, .019), (.462, .019, .017)]): parts.append(flower(f"trunk_rosette{i}", 0, y, r, 6, z=z, d=.013, mir="z"))
    parts += [ball("tie_low", [.138, .233, 0], [.026, .034, .036], CD, mirror="x", rotate=[0, 0, -12]), ball("tie_mid", [.135, .354, 0], [.026, .034, .036], CD, mirror="x"), ball("tie_up", [.075, .412, 0], [.034, .024, .036], CD, mirror="x", rotate=[0, 0, 6]), ball("tie_side", [.188, .300, 0], [.034, .024, .036], CD, mirror="x")]
    # buds on short curled stems inside the upper loops
    def bud(n, k, a, s=1):
        cx, cy, r = loops[k]; p0 = pol(cx, cy, r, a); p1 = pol(cx, cy, r*.45, a+25); 
        return grp(n, [rod("stem", (*p0, 0), (*p1, 0), .0068, C), ball("bud", [*pol(cx, cy, r*.12, a+40), 0], [.034*s, .034*s, .026], CL, blend=.003), ball("bud_cap", [*pol(cx, cy, r*.12, a+40), 0], [.013, .013, .032], CD),
                       *[box(f"bud_cut{j}", [*pol(cx, cy, r*.12, a+40), 0], [.0035, .05, .05], D, rotate=[0, 0, 60*j], mode="seam", blend=.0022) for j in range(0)]], mirror="x")
    parts += [bud("bud_top", "top", 250), bud("bud_mid", "mid_in", 255), bud("bud_low", "low_out", 265)]
    # a bird on the lowest loop and one in the outer middle loop
    def bird(n, x, y, s, flip=1):
        k = [ball("body", [0, .0, 0], [.050, .032, .030], CL, rotate=[0, 0, 22]), ball("head", [.021, .021, 0], [.024, .023, .022], CL, blend=.006), rod("beak", (.030, .021, 0), (.043, .018, 0), .0046, CD), spl("tail", [(-.016, -.007, 0, .010), (-.034, -.018, 0, .010)], CL, .004),
             ball("wing", [-.005, .002, .013], [.034, .019, .013], CD, rotate=[0, 0, 24], mirror="z"), ball("eye", [.025, .024, .0095], [.0055, .0055, .005], D, mirror="z"), rod("leg", (0, -.012, 0), (.001, -.034, 0), .0062, C)]
        g = grp("b", scaled(k, s)); 
        if flip < 0: g["rotate"] = [0, 180, 0]
        return grp(n, [g], at=[x, y, 0], mirror="x")
    parts += [bird("bird_low", .087, .205, 1.0), bird("bird_mid", .185, .343, .92, -1)]
    return ("Clay candlestick-like tree, modelled by hand. Mass: a turned flared foot and a tapering trunk; five round loops of rolled clay on each side, blended where they touch. Cut: veins in leaves and petals, leaf-shaped holes between the roots. "
            "Repeats: petals, roots. Added: leaves on stalks round the outside, six-petal flowers, rosettes on the trunk front and back, buds and birds in the loops. Mirror x, nearly the same front and back.",
            tags("sculpture", ["tree of life", "clay tree", "folk art", "ornament", "ceramic tree", "decoration"], "surface", {"Terracotta": {"material": "terracotta"}}, depicts="tree", setting=["home", "market"]), [L("Terracotta", [*tree, *parts], .75)])


# ---------------------------------------------------------------- retablo
def figure(robe, trim, shawl, apron, fine=True, skin="#c98f62", hair="#2a1c16", hold=None, crown=None):
    """Small painted figure, height 1, facing +z."""
    K = "#1d1512"
    k = [lathe("robe", [0, 0, 0], [[.200, 0], [.205, .02], [.190, .12], [.160, .30], [.125, .48], [.108, .57], [.122, .66], [.128, .72], [.095, .78], [.045, .81]], robe),
         box("fold", [0, .20, 0], [.014, .60, .03], K, mode="sub", repeat=rad(10, .188)) if False else cyl("hem", [0, .055, 0], .212, .050, trim, round=.3),
         grp("apron", [lathe("a", [0, 0, 0], [[.212, .09], [.182, .22], [.146, .40], [.124, .56]], apron), box("w", [0, .3, .5], [.150, 2, 1], apron, mode="intersect"), box("bar", [0, .16, .5], [1, .035, 1], trim, mode="seam", blend=.006)]),
         cyl("belt", [0, .565, 0], .122, .040, trim, round=.4),
         grp("shawl", [ball("s", [0, .655, 0], [.330, .250, .270], shawl), box("low", [0, 1.06, 0], [1, .90, 1], shawl, mode="intersect"), box("v", [0, .74, .16], [.085, .085, .2], robe, rotate=[0, 0, 45], mode="sub")]),
         rod("sleeve", (.138, .690, .0), (.160, .560, .045), .052, shawl, mirror="x"), rod("forearm", (.160, .560, .045), (.055, .585, .150), .044, robe, mirror="x"), rod("cuff", (.080, .580, .131), (.062, .584, .144), .050, trim, round=.4, mirror="x"),
         ball("hand", [.030, .592, .168], [.070, .060, .060], skin, mirror="x"), cyl("neck", [0, .80, .005], .042, .08, skin),
         ball("hair", [0, .905, -.018], [.205, .230, .200], hair), spl("x", [(0, 0, 0, 1)], hair) if False else ball("hair_fall", [.072, .820, -.020], [.090, .190, .110], hair, mirror="x"),
         ball("face", [0, .885, .030], [.158, .196, .160], skin), ball("nose", [0, .878, .112], [.028, .044, .030], skin), ball("eye", [.034, .900, .100], [.030, .020, .018], K, mirror="x"), box("brow", [.034, .922, .098], [.038, .008, .016], K, mirror="x", rotate=[0, 0, -6]), ball("mouth", [0, .842, .098], [.042, .014, .018], "#9c2f24"), ball("cheek", [.046, .866, .088], [.032, .028, .018], "#d0774f", mirror="x")]
    if not fine: k = [x for x in k if x["name"] not in ("belt", "brow", "cheek")]
    return k+(hold or [])+(crown or [])
def retablo():
    RD, RD2, TE, OC, CR, GR, IN = "#a3402c", "#7f2c20", "#1f6f70", "#d79a3a", "#ecdcb4", "#4f8a4c", "#5b3a26"
    Zf = .075
    def opening(g, d, z, c, **k): return grp("opening", [box("bay", [0, .150, z], [.176+2*g, .180+2*g, d], c), cyl("lobe_mid", [0, .262, z], .050+g, d, c, axis="z"), cyl("lobe_side", [.055, .238, z], .033+g, d, c, axis="z", mirror="x")], **k)
    proud = lambda h, kids, n, m="x": grp(n, kids, at=[0, 0, Zf+h/2], **({"mirror": m} if m else {}))
    leaf = lambda n, x, y, a, b, r, c, d=.006, z=0: almond(n, [x, y, z], b, a, d, c, rotate=[0, 0, r-90])
    def rose(n, x, y, r, c, e, z=0, d=.008, m=5): return grp(n, [ball("petal", [0, 0, 0], [r*.98, r*.98, d*1.2], c, repeat=rad(m, r*.56, "z")), cyl("heart", [0, 0, d*.2], r*.36, d*1.2, e, axis="z", round=.3)], at=[x, y, z])
    body = [box("case", [0, .190, 0], [.300, .336, .150], RD, round=.02),
            grp("field", [box("f", [0, .183, Zf], [.274, .290, .006], TE), opening(.0125, 1, Zf, RD, mode="sub")]), grp("side_field", [box("f", [.150, .183, 0], [.006, .290, .118], TE)], mirror="x"),
            proud(.004, [grp("post_leaves", [leaf("up", .1135, .012, .0170, .0070, 52, OC), leaf("dn", .1235, -.008, .0170, .0070, 128, OC), ball("berry", [.1085, -.012, 0], [.0085, .0085, .012], CR)], at=[0, .144, 0], repeat=lin(1, 4, 1, 0, .046, 0)),
                         rose("spandrel_rose", .1135, .3015, .0170, "#c9432f", OC), leaf("spandrel_leaf", .079, .311, .0200, .0080, 8, OC), leaf("spandrel_leaf2", .118, .268, .0170, .0070, 80, OC), leaf("spandrel_leaf3", .047, .3185, .0140, .0052, -4, CR),
                         leaf("sill_leaf", .032, .0455, .0190, .0052, 0, OC), leaf("sill_leaf2", .076, .0455, .0190, .0052, 0, OC), ball("sill_berry", [.054, .0455, 0], [.008, .008, .012], CR), rose("corner_rose", .118, .0535, .0135, "#c9432f", OC)], "front_paint"),
            proud(.004, [rose("sill_rose", 0, .0455, .0085, "#c9432f", OC, m=6)], "sill_centre", None) if False else ball("sill_boss", [0, .0455, Zf+.002], [.014, .012, .012], "#c9432f"),
            grp("side_paint", [grp("turn", [grp("diamond", [box("d1", [0, 0, 0], [.066, .066, .0070], OC, rotate=[0, 0, 45]), box("d2", [0, 0, .001], [.050, .050, .0090], RD2, rotate=[0, 0, 45]), *[leaf(f"dl{i}", 0, 0, .001, .001, 0, OC) for i in range(0)], rose("d_rose", 0, 0, .0185, "#d4543a", OC, z=.004)]),
                                          grp("side_leaves", [leaf("a", .018, .066, .0220, .0085, 50, OC), leaf("b", .026, .105, .0200, .0080, 118, OC), leaf("c", .0, .108, .0230, .0080, 90, CR)], mirror="x")
                                          , grp("side_leaves_low", [leaf("a", .018, -.066, .0220, .0085, -50, OC), leaf("b", .026, -.105, .0200, .0080, -118, OC), leaf("c", .0, -.108, .0230, .0080, 90, CR)], mirror="x")], at=[.1535, .183, 0], rotate=[0, 90, 0])], mirror="x"),
            opening(0, .130, .012, IN, mode="sub")]
    body[-1]["children"] = body[-1]["children"]
    # inner back wall: planks and a painted glory behind the main figure
    back = [grp("planks", [box("p", [0, .165, -.0545], [.190, .25, .008], "#74502f"), box("gaps", [0, .165, -.050], [.0032, .4, .008], "#3a2417", mode="sub", repeat=lin(5, 1, 1, .034, 0, 0))]),
            grp("glory", [grp("ray", [tri("t", .0085, .024, .010, OC)], repeat=rad(14, .030, "z")), cyl("disc", [0, 0, .001], .034, .012, "#b9472f", axis="z"), cyl("ring", [0, 0, .003], .026, .012, OC, axis="z")], at=[0, .2215, -.046])]
    mould = [grp("foot", [box("low", [0, .009, 0], [.338, .018, .188], RD, round=.25), box("mid", [0, .022, 0], [.318, .012, .168], OC, round=.3)]), grp("cornice", [box("low", [0, .347, 0], [.316, .012, .166], OC, round=.3), box("top", [0, .360, 0], [.340, .018, .190], RD, round=.25)])]
    def scal(g, d, z, c, n): return grp(n, [cyl("mid", [0, .404, z], .052-g, d, c, axis="z"), cyl("sh", [.055, .394, z], .040-g, d, c, axis="z", mirror="x"), cyl("lo", [.103, .381, z], .032-g, d, c, axis="z", mirror="x"), box("fill", [0, .380, z], [.206, .036, d], c), box("base", [0, .868+g*.6, z], [1, 1, d+1], c, mode="intersect")])
    crest = [scal(0, .022, .060, RD, "crest"), scal(.0085, .027, .060, TE, "crest_field"),
             grp("crest_paint", [grp("tulip", [leaf("t_mid", 0, .418, .0250, .0085, 90, "#c9432f"), leaf("t_l", .0095, .413, .0220, .0070, 68, "#d9603f"), leaf("t_o", .0180, .406, .0190, .0060, 48, "#c9432f")], mirror="x"), ball("t_cup", [0, .392, 0], [.026, .018, .014], OC),
                                 grp("scrolls", [leaf("s1", .042, .413, .0220, .0095, 28, OC), leaf("s2", .037, .387, .0200, .0075, -8, OC), leaf("s3", .070, .399, .0170, .0070, 60, OC), leaf("s4", .075, .3835, .0190, .0068, 5, OC), leaf("s5", .108, .388, .0170, .0080, 35, OC), ball("s6", [.057, .403, 0], [.010, .010, .012], CR), ball("s7", [.092, .397, 0], [.009, .009, .012], CR)], mirror="x")], at=[0, 0, .0745])]
    wood = [grp("case", body), *back, *mould, *crest]
    flowers = [ball("posy_green", [0, .640, .185], [.150, .110, .090], GR), *[ball(f"posy{i}", [x, y, .222-.4*abs(x)], [.062, .062, .050], c) for i, (x, y, c) in enumerate([(0, .672, "#c9432f"), (.050, .645, CR), (-.050, .645, OC)])]]
    crown = [cyl("crown_band", [0, .985, -.005], .082, .045, OC, round=.3), ball("crown_pearl", [0, 1.018, -.005], [.038, .050, .038], OC, repeat=rad(7, .070))]
    basket = [lathe("basket", [0, .640, .200], [[.050, -.055], [.075, -.02], [.092, .025]], "#b08347"), *[ball(f"fruit{i}", [x, .680, z], .066, c) for i, (x, z, c) in enumerate([(.036, .222, "#c9432f"), (-.036, .222, OC), (0, .178, GR)])]]
    hat = [cyl("brim", [0, .965, 0], .185, .026, "#cdb06a", round=.5), lathe("hat", [0, 1.02, 0], [[.100, -.05], [.092, .02], [.070, .055], [0, .065]], "#cdb06a"), cyl("hatband", [0, .990, 0], .103, .026, "#a3402c", round=.3)]
    fl = .0590
    figs = [grp("lady", scaled(figure("#2f6fa0", OC, "#c9432f", CR, crown=crown, hold=flowers), .172), at=[0, fl, -.004]),
            grp("helper_left", scaled(figure("#7d2f4a", CR, OC, TE, fine=False, hold=basket), .118), at=[-.0605, fl, .022], rotate=[0, 14, 0]),
            grp("helper_right", scaled(figure("#3c7a55", OC, CR, "#a3402c", fine=False, hold=basket, crown=hat), .114), at=[.0605, fl, .022], rotate=[0, -14, 0])]
    return ("Painted wooden box shrine of the Andes and Mexico. Mass: one case with moulded foot and cornice boards. Cut: a deep niche with a five-lobed head, plank gaps in its back. "
            "Paint as thin raised relief on teal fields: leaf garlands, roses, nested diamonds on the sides, a tulip with scrolls in the scalloped crest. Added: a glory of rays, and three folk figures of painted paste: a crowned lady with flowers, two helpers with fruit baskets. Case mirrors in x, the helpers do not.",
            tags("shrine", ["retablo", "nicho", "shadow box", "altar box", "folk art box", "devotional box"], "surface", {"Wood": {"material": "wood", "finish": ["painted"], "hollow": True}, "Plaster": {"material": "plaster", "finish": ["painted"]}}, setting=["church", "home"]), [L("Wood", wood, .55), L("Plaster", figs, .55)])


A = "latin_american/architecture/"
TYPES = {"sun_stone": A+"carvings", "temple_step": A+"buildings", "spout_lion": A+"carvings", "spout_serpent": A+"carvings", "tree_of_life": "latin_american/props/decor", "retablo": "latin_american/props/religious"}

if __name__ == "__main__":
    memo = TMP / "numbers.json"; TMP.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        about, tg, layers = globals()[t]()
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        json.dump({"about": about, "tags": tg, "layers": clean(layers)}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        print(t, nums[t])
    json.dump(nums, open(memo, "w"))
