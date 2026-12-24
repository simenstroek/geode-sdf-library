"""Maori, batch 2: meeting house pieces, pendants, paddles, bailer, bench, float, boxes, gourds, kete.  python tools/designs/ma02.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, ring, L
from he01 import spl
from he02 import W, WD, WM, smooth, offset, scaled, spiral
from he05 import WL, TAG_EYE, coil, meander, ridge, boss, flat_face
from ma01 import lathe, tube, lens, neck_cord, FLAX, FLAXD, BONE, BONED

CARVED = {"material": "lumber", "finish": ["carved"]}
def rnd(v): return round(float(v), 4)
def disc(n, x, y, r, c, d=.2, **k): return cyl(n, [x, y, 0], r, d, c, axis="z", **k)
def sline(n, pts, c, **k):
    """pts (x, y, z, r)."""
    return spl(n, [(x, y, z, r) for x, y, z, r in pts], c, **k)
def S2(n, x1, y1, x2, y2, r, t, z, hand=-1, a0=180, turns=1.6, line=True, notch=False, mid=None):
    """Two raised spirals joined into one S strand: from the eye of the first out, across, into the second."""
    a = coil(x1, y1, r, r*.1, turns, a0, hand, t, t*.6, z); b = coil(x2, y2, r, r*.1, turns, a0+180, hand, t, t*.6, z)
    if mid is None:
        p, q = a[0], b[0]; mid = [((p[0]*2+q[0])/3, (p[1]*2+q[1])/3, z, t*1.15), ((p[0]+q[0]*2)/3, (p[1]+q[1]*2)/3, z, t*1.15)]
    path = a[::-1]+mid+b; m = len(a)
    return ridge(n, path, z, line=[(0, m-2), (m+len(mid)+2, len(path))] if line else (), notch=(m-2, m+len(mid)+2) if notch else ())
def shell_tags(extra=None): return {"Wood": CARVED, "Shell": TAG_EYE, **(extra or {})}
def head(n, f, g, at, pitch=.07, tongue=(.26, .38), wide=1.25):
    F, sh = flat_face(f, g, pitch=pitch, wide=wide, tongue=tongue, fine=False)
    return grp(n, F, at=at), grp(n+"_eyes", sh, at=at)

# ---------------------------------------------------------------- roof boards
A, AY, BW, X1, BT = 32.0, 1.36, .36, 1.50, .11
def boards(figure):
    ta = math.tan(math.radians(A)); Ln = X1/math.cos(math.radians(A))+.25
    zf = BT/2-.028; z = zf+.006
    body = box("plank", [(Ln-.3)/2, -BW/2, 0], [Ln+.3, BW, BT], W, round=.02)
    field = grp("field", [box("sunk", [(Ln+.08)/2, -BW/2, BT/2], [Ln, BW-.085, .056], WM)], mode="sub", mirror="z")
    ym = -BW/2
    if not figure:
        rel = S2("a", .42, ym, .80, ym, .10, .032, z, hand=1, a0=90, notch=True)+S2("b", 1.24, ym, 1.62, ym, .10, .032, z, hand=1, a0=90, notch=True)
        rel += [boss("k0", 1.02, ym+.07, zf, .045, .07), boss("k1", 1.02, ym-.07, zf, .045, .07), boss("k2", .22, ym-.075, zf, .038, .07)]
        holes = [(.61, ym+.085, .036), (.61, ym-.085, .036), (1.43, ym+.085, .036), (1.43, ym-.085, .036)]
    else:
        rel = []
        for i, x in enumerate((.42, .93, 1.44)):
            rel += [cyl(f"o{i}", [x, ym, zf], .118, .06, WL, axis="z", round=.2), cyl(f"oi{i}", [x, ym, zf+.03], .070, .06, WM, axis="z", mode="sub"), boss(f"eye{i}", x, ym, zf, .046, .07)]
        for i, x in enumerate((.675, 1.185, 1.68)):
            rel += ridge(f"bar{i}", [(x-.11, ym+.10, z, .022), (x-.02, ym+.075, z, .030), (x, ym, z, .032), (x+.02, ym-.075, z, .030), (x+.11, ym-.10, z, .022)], z)
        holes = [(x, ym+s*.075, .028) for x in (.60, 1.11) for s in (1, -1)]
    relief = grp("relief", rel, mirror="z")
    pierce = grp("pierce", [cyl(f"h{i}", [x, y, 0], r, 1, WD, axis="z") for i, (x, y, r) in enumerate(holes)], mode="sub")
    edge = [box("edge_line", [0, -.024, 0], [9, .014, 1], WD, mode="seam", blend=.01), box("edge_line2", [0, -BW+.024, 0], [9, .014, 1], WD, mode="seam", blend=.01)]
    tilted = grp("board", [body, field, *edge, relief, pierce], at=[0, AY, 0], rotate=[0, 0, -A])
    return grp("Boards", [tilted, box("extent", [X1/2, 1.2, 0], [X1, 2.4, 1], W, mode="intersect")], mirror="x")

def bargeboards_maihi():
    h, e = head("Koruru", .64, .016, [0, AY-.40, .03])
    wood = [boards(False), box("neck", [0, AY-.14, -.01], [.34, .34, .12], W, round=.1), h]
    about = "Mass: two heavy planks (maihi) meeting at the apex, lower ends cut plumb. Cut: a sunk field on both faces, holes right through between the carving, edge lines. Added: raised S strands ending in double spirals, notched in the middle, ringed bosses; a koruru face over the joint. Mirror x (boards), carving mirrored in z."
    tags = {"schema": 1, "is": "bargeboard", "depicts": "ancestor_face", "aka": ["maihi", "koruru", "gable boards", "meeting house roof", "carved gable"], "mount": "roof", "layers": shell_tags()}
    return "architecture/roofs", about, tags, [L("Wood", wood, .6), L("Shell", [e], .25)]

def gable_tekoteko():
    y0 = AY-.55
    post = [box("post", [0, y0+.55, 0], [.30, 1.10, .15], W, round=.12), box("plinth", [0, y0+.06, .01], [.36, .13, .20], W, round=.15)]
    top, te = head("Top", .46, .013, [0, AY+.45, .03], pitch=.055, tongue=(.22, .34))
    mid, me = head("Mid", .38, .012, [0, AY-.06, .07], pitch=.05, tongue=(.24, .42))
    z = .085
    arms = []
    arms += ridge("arm", [(.165, AY+.47, .04, .040), (.19, AY+.36, .07, .042), (.12, AY+.31, z, .036), (.03, AY+.33, z+.02, .028)], z)
    for i, (dy, dx) in enumerate(((.048, .0), (.012, -.012), (-.024, .0))):
        arms.append(sline(f"finger{i}", [(.07, AY+.325+dy*.6, z+.02, .016), (.025+dx, AY+.325+dy, z+.035, .014)], WL))
    low = S2("koru", .085, AY-.20, .085, AY-.40, .058, .024, .082, hand=-1, a0=180, line=False, mid=[(.012, AY-.30, .082, .028)])
    fig = grp("figure", arms+low, mirror="x")
    wood = [boards(True), *post, top, mid, fig]
    about = "Mass: two maihi planks with a post standing at the apex. Cut: sunk fields, holes through the boards, rings. Added on the boards: ringed discs with bosses between bowed bars. The tekoteko is a stacked figure: a head with tongue, arms folded to three-fingered hands, a second head below and paired spirals at the foot. Mirror x."
    tags = {"schema": 1, "is": "gable", "depicts": "ancestor_figure", "aka": ["tekoteko", "gable figure", "meeting house roof", "carved gable", "bargeboards"], "mount": "roof", "layers": shell_tags()}
    return "architecture/roofs", about, tags, [L("Wood", wood, .6), L("Shell", [grp("Eyes", [te, me])], .25)]

# ---------------------------------------------------------------- threshold
def threshold_paepae():
    d, bd = .11, .09
    sill = [box("sill", [0, .055, 0], [2.24, .11, .42], WM, round=.12)]
    beam = [box("beam", [0, .27, 0], [1.44, .34, 2*bd], W, round=.03), box("end", [.82, .42, 0], [.40, .64, 2*d], W, round=.04, mirror="x")]
    field = grp("field", [box("beam_field", [0, .265, bd], [1.20, .25, .06], WM, mirror="x"), box("end_field", [.82, .42, d], [.32, .54, .06], WM, mirror="x")], mode="sub", mirror="z")
    run = S2("run", .16, .265, .46, .265, .09, .030, bd-.022, hand=1, a0=90, notch=True)+[boss("m", 0, .265, bd-.03, .048, .07), boss("g0", .60, .34, bd-.03, .030, .07), boss("g1", .60, .19, bd-.03, .030, .07)]
    end = S2("up", .82, .555, .82, .285, .11, .032, d-.022, hand=-1, a0=180, mid=[(.73, .46, d-.022, .036), (.82, .42, d-.022, .038), (.91, .38, d-.022, .036)])
    lines = [box("cap_line", [.82, .72, 0], [.46, .014, 1], WD, mode="seam", blend=.01, mirror="x")]
    rel = grp("relief", [grp("half", run+end, mirror="x")], mirror="z")
    about = "Mass: a sill slab carrying a low carved beam with a taller block at each end, one timber. Cut: sunk fields on both faces, cap lines. Added: raised double-spiral strands, notched along the beam, ringed bosses. Mirror x and z."
    tags = {"schema": 1, "is": "threshold", "aka": ["paepae", "carved sill", "doorstep", "carved beam", "meeting house porch"], "mount": "ground", "layers": {"Wood": CARVED}}
    return "architecture/doors", about, tags, [L("Wood", [grp("Paepae", beam+[field]+lines+[rel]), *sill], .6)]

# ---------------------------------------------------------------- wall panel
def panel_poupou():
    w, H, T = 1.0, 2.24, .18; zr = T/2; zf = zr-.04; z = zf+.008
    slab_ = box("slab", [0, H/2, 0], [w, H, T], W)
    field = box("field", [0, H/2, zr], [w-.11, H-.12, .08], WM, mode="sub")
    rel = S2("top", .255, 1.92, .255, 1.38, .16, .048, z, hand=-1, a0=180, notch=True)
    rel += S2("low", .255, .86, .255, .32, .16, .048, z, hand=1, a0=180, notch=True)
    for i, (x, y, r) in enumerate([(.40, 1.66, .048), (.10, 1.62, .040), (.40, .60, .048), (.10, .58, .040), (.11, 1.13, .056), (.37, 1.12, .066), (.075, 2.09, .030), (.425, 2.11, .030), (.075, .13, .030), (.425, .13, .030)]):
        rel.append(boss(f"b{i}", x, y, zf+.004, r, .075))
    spine = [box("spine", [0, H/2, zf], [.075, H-.10, .07], WL, round=.3), box("groove", [0, H/2, zr], [.014, H-.14, .04], WD, mode="sub"),
             box("cross", [.036, H/2, zr], [.05, .014, .05], WD, rotate=[0, 0, 32], mode="sub", repeat=lin(ny=16, sy=.125))]
    spine = grp("Spine", spine[:2]+[grp("notches", [spine[2]], mirror="x")])
    back = [box("plank", [.17, 0, -zr], [.012, 9, .02], WD, mode="seam", blend=.008, mirror="x")]
    wood = [grp("Panel", [slab_, field]+back), grp("Carving", rel, mirror="x"), spine]
    about = "Mass: one thick slab, flush ends so that panels stand side by side. Cut: a sunk field inside a plain rim, plank lines on the back. Added: two tiers of great S strands ending in double spirals, notched across the middle, ringed bosses in the gaps, a notched spine down the centre. Mirror x."
    tags = {"schema": 1, "is": "wall", "aka": ["poupou", "carved panel", "meeting house wall", "whakairo", "wall carving"], "mount": "ground", "layers": {"Wood": CARVED},
            "sockets": {"left": {"joins": "wall", "at": [-w/2, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [w/2, 0, 0], "dir": [1, 0, 0]}}}
    return "architecture/walls", about, tags, [L("Wood", wood, .6)]

# ---------------------------------------------------------------- window
def window_surround():
    T = .16; zr = T/2; zf = zr-.032; z = zf+.006
    posts = box("post", [.565, .54, 0], [.25, .92, T], W, round=.02, mirror="x")
    lintel = box("lintel", [0, 1.12, 0], [1.60, .30, T+.03], W, round=.03)
    sill = [box("sill", [0, .055, 0], [1.54, .11, .27], W, round=.15), box("sill_top", [0, .112, .02], [1.44, .02, .20], WL, round=.2)]
    bars = [box("jamb", [.425, .54, 0], [.045, .90, .09], WL, mirror="x"), box("mullion", [0, .54, 0], [.075, .90, .09], WL), box("head_rail", [0, .955, 0], [.86, .05, .09], WL), box("foot_rail", [0, .14, 0], [.86, .05, .09], WL)]
    field = grp("field", [box("post_field", [.57, .53, zr], [.18, .76, .064], WM, mirror="x"), box("lintel_field", [.48, 1.12, zr+.015], [.56, .22, .064], WM, mirror="x")], mode="sub", mirror="z")
    lr = S2("l", .32, 1.12, .62, 1.12, .078, .026, zf+.021, hand=1, a0=90)
    pr = S2("p", .57, .72, .57, .50, .066, .022, z, hand=-1, a0=180, line=False, mid=[(.52, .63, z, .024), (.57, .61, z, .025), (.62, .59, z, .024)])
    pr += S2("q", .57, .34, .57, .23, .040, .017, z, hand=1, a0=180, line=False, mid=[(.57, .285, z, .018)])+[boss("pb", .57, .86, zf, .040, .06), boss("lb", .47, 1.19, zf+.014, .026, .06), boss("lb2", .47, 1.05, zf+.014, .026, .06)]
    rel = grp("relief", [grp("half", lr+pr, mirror="x")], mirror="z")
    h, e = head("Pare", .42, .012, [0, .93, .045], pitch=.055, tongue=(.24, .30))
    wood = [grp("Frame", [posts, lintel, *bars, field, rel]), *sill, h]
    about = "Mass: two posts and a lintel round an opening, a deep sill, inner jambs and a mullion. Cut: sunk fields on both faces of posts and lintel. Added: raised double spirals and bosses in the fields, a carved face over the middle of the lintel. Mirror x, carving also z."
    tags = {"schema": 1, "is": "window", "depicts": "ancestor_face", "aka": ["carved window", "window frame", "matapihi", "meeting house window"], "mount": "opening",
            "cut": {"shape": "rect", "at": [0, .06, 0], "size": [1.12, 1.06]}, "layers": shell_tags()}
    return "architecture/windows", about, tags, [L("Wood", wood, .6), L("Shell", [e], .25)]

# ---------------------------------------------------------------- pendants
PB, PBD = "#eee0bc", "#a8854c"
def pendant_pekapeka():
    wing = grp("wing", [ball("blade", [.047, .150, 0], [.118, .245, .09], PB), disc("bite_low", .118, .070, .030, PB, mode="sub"), disc("bite_top", .058, .272, .032, PB, mode="sub"),
                        disc("slot", .044, .216, .0095, PBD, mode="sub"), disc("slot2", .056, .228, .0085, PBD, mode="sub"), disc("slot3", .032, .208, .008, PBD, mode="sub"),
                        disc("notch_low", .028, .088, .017, PB, mode="sub")], mirror="x")
    eyes = grp("eyes", [disc("ring", .040, .056, .036, PB, .2), disc("hole", .040, .056, .016, PBD, .3, mode="sub")], mirror="x")
    flat = box("slab", [0, .16, 0], [.4, .5, .034], PB, mode="intersect", round=0)
    crown = [disc("crown", 0, .257, .027, PB, .034), disc("eye_hole", 0, .258, .010, PBD, .2, mode="sub")]
    feather = [sline("rim", [(x, y, .018, .010) for x, y in ((.062, .235), (.085, .185), (.088, .125), (.070, .085))], PBD, mode="sub", mirror="xz")]
    bodyb = [ball("body", [0, .158, 0], [.078, .185, .066], PB, blend=.003), ball("head", [0, .068, 0], [.070, .060, .060], PB, blend=.008),
             lathe("snout", [0, .008, 0], [[0, 0], [.012, .014], [.020, .034], [.022, .056]], PB, blend=.008)]
    lines = [box(f"band{i}", [0, y, .03], [.09, .007, .03], PBD, mode="sub", rotate=[0, 0, 0]) for i, y in enumerate((.098, .114))]
    nostril = disc("nose", .013, .045, .0065, PBD, .2, mode="sub", mirror="x")
    piece = grp("Pekapeka", [grp("flatpart", [wing, eyes, *crown, flat, *feather]), *bodyb, *lines, nostril])
    about = "Mass: a flat bone plate in two curved wings, a raised body and head down the middle. Cut: bites that leave hooked wing tips, curved slots at the shoulders, rim grooves, two ringed eyes pierced through, cord hole. Added: body swelling, snout, flax cord. Mirror x."
    tags = {"schema": 1, "is": "pendant", "depicts": "bat", "aka": ["pekapeka", "bat pendant", "bone necklace", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return "props/jewellery", about, tags, [L("Bone", [piece], .28), neck_cord(0, .258, .40)]

def pendant_manaia():
    def s(n, pts, **k): return sline(n, [(x, y, 0, r) for x, y, r in pts], PB, **k)
    spine = s("spine", [(-.008, .222, .030), (-.036, .185, .027), (-.020, .142, .029), (.022, .112, .034), (.046, .068, .034), (.026, .030, .028), (-.018, .022, .022), (-.046, .045, .018), (-.040, .076, .013), (-.016, .078, .010)])
    crown = [disc("crown", -.006, .240, .040, PB), s("beak", [(.004, .262, .022), (.038, .256, .019), (.058, .232, .014), (.052, .208, .010)]),
             s("jaw", [(-.004, .212, .016), (.024, .204, .012), (.036, .188, .010)]), s("crest", [(-.03, .262, .016), (-.055, .252, .012), (-.060, .232, .010)])]
    arm = [s("hand", [(-.015, .140, .018), (.020, .158, .015), (.050, .150, .013), (.060, .172, .011), (.042, .180, .010)]),
           s("thumb", [(.030, .155, .011), (.050, .128, .010), (.040, .118, .010)]),
           s("elbow", [(-.025, .150, .020), (-.058, .134, .015), (-.064, .108, .012), (-.046, .098, .010)]),
           s("fin", [(.045, .070, .020), (.070, .092, .012), (.064, .112, .010)])]
    slab_ = box("slab", [0, .14, 0], [.4, .5, .040], PB, mode="intersect", round=.35)
    eye = [disc("eye", -.004, .242, .0125, PBD, mode="sub"), disc("cord", -.010, .268, .006, PBD, mode="sub")]
    def g(n, pts, w=.010): return sline(n, [(x, y, .0225, w) for x, y in pts], PBD, mode="sub", mirror="z")
    carve = [g("brow", spiral(-.004, .242, .027, .022, .7, 20, 1)), g("flow", [(-.024, .195), (-.028, .165), (-.008, .135), (.022, .112), (.042, .075), (.028, .038), (-.008, .027), (-.030, .042)]),
             g("r0", [(.006, .095), (.028, .108)], .010), g("r1", [(.020, .078), (.044, .090)]), g("r2", [(.028, .062), (.052, .070)]), g("r3", [(.028, .046), (.052, .048)])]
    piece = grp("Manaia", [spine, *crown, *arm, slab_, *eye, *carve])
    about = "Mass: a side-on manaia as one flat openwork plate: bird head with hooked beak, S body ending in a curl, clawed hand and elbow hooking back to leave pierced gaps. Cut: eye, flowing and notched grooves on both faces. Added: flax cord. Not symmetric."
    tags = {"schema": 1, "is": "pendant", "depicts": "manaia", "aka": ["manaia", "bone carving necklace", "guardian pendant", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return "props/jewellery", about, tags, [L("Bone", [piece], .28), neck_cord(-.008, .264, .40)]

# ---------------------------------------------------------------- paddles
P1, P2 = "#9a5a32", "#5c301a"
def grip(c, y=.045):
    return [sline("tee", [(-.070, y+.016, 0, .020), (-.030, y-.012, 0, .030), (0, y-.010, 0, .034), (.030, y-.012, 0, .030), (.070, y+.016, 0, .020)], c),
            lathe("neck", [0, y-.01, 0], [[.040, 0], [.028, .04], [.024, .09]], c)]
def paddle_plain():
    y0 = .93
    prof = [[0, y0], [.028, y0+.03], [.048, y0+.09], [.088, y0+.20], [.108, y0+.33], [.103, y0+.45], [.080, y0+.56], [.045, y0+.66], [0, y0+.74]]
    blade = grp("Blade", [lathe("outline", [0, 0, 0], prof, P1), *lens(.040, P1, R=.34, y=y0+.37, h=.9)])
    rib = sline("rib", [(0, y0-.06, .0, .026), (0, y0+.15, .006, .018), (0, y0+.62, 0, .010)], P1, mirror="z")
    shaft = cyl("shaft", [0, (.04+y0+.05)/2, 0], .024, y0+.05-.04, P1)
    about = "Mass: a long leaf blade with a lens cross section, a round shaft and a flared crescent grip. Added: a low midrib on both faces that dies into the blade. Mirror x."
    tags = {"schema": 1, "is": "paddle", "aka": ["hoe", "waka paddle", "canoe paddle", "oar"], "mount": "held", "layers": {"Wood": {"material": "lumber", "finish": ["polished"]}}}
    return "props/travel", about, tags, [L("Wood", [grp("Paddle", [blade, rib, shaft, *grip(P1)])], .45)]

def paddle_carved():
    y0 = .90
    prof = [[0, y0], [.035, y0+.03], [.085, y0+.10], [.122, y0+.22], [.135, y0+.36], [.122, y0+.49], [.090, y0+.60], [.048, y0+.69], [0, y0+.77]]
    t, R_ = .044, .36
    zs = lambda x: math.sqrt(R_*R_-x*x)-(R_-t/2)
    blade = grp("Blade", [lathe("outline", [0, 0, 0], prof, W), *lens(t, W, R=R_, y=y0+.39, h=.95)])
    def strand(n, pts, r, c=WL): return sline(n, [(x, y, zs(x)-r*.35, r) for x, y in pts], c, mirror="xz")
    car = []
    for i, (x, y, r) in enumerate([(.064, y0+.215, .042), (.067, y0+.345, .048), (.052, y0+.475, .038)]):
        car.append(strand(f"sp{i}", spiral(x, y, r, .006, 1.5, 180 if i % 2 == 0 else 0, -1 if i % 2 == 0 else 1), .0115))
    car += [strand("join0", [(.022, y0+.215), (.035, y0+.28), (.085, y0+.29), (.115, y0+.345)], .0105), strand("join1", [(.019, y0+.345), (.025, y0+.41), (.07, y0+.43), (.090, y0+.475)], .0105),
            strand("tip", [(.016, y0+.55), (.040, y0+.56), (.042, y0+.60), (.022, y0+.615)], .0105), strand("root", [(.018, y0+.10), (.055, y0+.13), (.062, y0+.16), (.040, y0+.165)], .0105)]
    rib = sline("rib", [(0, y0-.08, .004, .030), (0, y0+.2, .016, .020), (0, y0+.68, .002, .010)], WL, mirror="z")
    shaft = cyl("shaft", [0, (.04+y0+.05)/2, 0], .025, y0+.05-.04, W)
    bands = grp("bands", [cyl("band", [0, .50, 0], .033, .030, WL, round=.4, repeat=lin(ny=9, sy=.082)), cyl("ringcut", [0, .541, 0], .05, .012, WD, mode="seam", blend=.008, repeat=lin(ny=9, sy=.082))])
    wrap = [cyl("collar", [0, y0-.03, 0], .040, .055, WL, round=.35), cyl("collar_cut", [0, y0-.03, 0], .06, .012, WD, mode="seam", blend=.008)]
    knob = [boss("knob", 0, .040, 0, .032, .085)]
    about = "Mass: a broad leaf blade with a lens cross section on a round shaft with a crescent grip. Added: midrib, raised spirals and joining strands on both faces, raised bands along the shaft, a collar at the blade root, a ringed boss on the grip. Mirror x and z."
    tags = {"schema": 1, "is": "paddle", "aka": ["hoe", "carved paddle", "ceremonial paddle", "waka paddle", "oar"], "style": ["ornate"], "mount": "held", "layers": {"Wood": CARVED}}
    return "props/travel", about, tags, [L("Wood", [grp("Paddle", [blade, rib, shaft, bands, *wrap, *grip(W), *knob, *car])], .45)]

# ---------------------------------------------------------------- bailer
def bailer_tata():
    c, ci, cr = "#8f5530", "#5f341b", "#a86a3c"
    out = [ball("out", [0, .165, -.03], [.32, .33, .70], c), box("top", [0, .065, 0], [1, .19, 1], c, mode="intersect"), box("mouth", [0, .15, -.20], [1, .5, .80], c, mode="intersect", blend=.008)]
    hollow = ball("inside", [0, .185, -.03], [.275, .325, .635], ci, mode="sub", blend=.004)
    rim = grp("rim", [grp("band", [ball("o", [0, .165, -.03], [.338, .348, .718], cr), ball("i", [0, .165, -.03], [.268, .318, .628], cr, mode="sub")]),
                      box("strip", [0, .155, -.20], [1, .028, .80], cr, mode="intersect")])
    thwart = box("thwart", [0, .160, -.075], [.305, .034, .055], cr, round=.3)
    bar = [sline("handle", [(0, .155, -.355, .024), (0, .205, -.29, .022), (0, .232, -.17, .023), (0, .230, -.05, .025), (0, .218, .03, .028)], cr),
           box("strut", [0, .195, -.075], [.036, .085, .040], cr, round=.3)]
    about = "Mass: a deep half ellipsoid, flat rimmed, cut off square at the front to make the scoop mouth. Cut: the hollow. Added: a thick rim, a thwart across it and a handle bar rising from the closed end over the inside, carried on a short strut. Mirror x."
    tags = {"schema": 1, "is": "bailer", "aka": ["tata", "canoe bailer", "scoop", "wooden scoop", "boat bailer"], "mount": "held", "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}}}
    return "props/travel", about, tags, [L("Wood", [grp("Tata", out+[hollow]), rim, thwart, *bar], .55)]

PART1 = ["bargeboards_maihi", "threshold_paepae", "panel_poupou", "gable_tekoteko", "window_surround", "pendant_pekapeka", "pendant_manaia", "paddle_plain", "paddle_carved", "bailer_tata"]
ALL = PART1
def folder(n): return next(p.parent for p in (ROOT / "maori").rglob("type.json") if p.parent.name == n)

if __name__ == "__main__":
    memo = ROOT / "_scratch/ma02/numbers.json"; nums = json.load(open(memo)) if memo.exists() else {}
    for n in sys.argv[1:] or ALL:
        d = folder(n) / "candidates"; d.mkdir(parents=True, exist_ok=True)
        if n not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[n] = f"c{i:02d}"
        _, about, tags, layers = globals()[n]()
        json.dump({"about": about, "tags": tags, "layers": layers}, open(d / f"{nums[n]}.json", "w"), indent=1)
        print(n, nums[n])
    json.dump(nums, open(memo, "w"))
