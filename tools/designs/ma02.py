"""Maori, batch 2: meeting house pieces, pendants, paddles, bailer, bench, float, boxes, gourds, kete.  python tools/designs/ma02.py [id ...]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, ring, almond, L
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
A, AY, BW, X1, BT = 32.0, 1.46, .44, 1.50, .11
def boards(figure):
    ta = math.tan(math.radians(A)); Ln = X1/math.cos(math.radians(A))+.25
    zf = BT/2-.028; z = zf+.006
    body = box("plank", [(Ln-.3)/2, -BW/2, 0], [Ln+.3, BW, BT], W, round=.02)
    field = grp("field", [box("sunk", [(Ln+.08)/2, -BW/2, BT/2], [Ln, BW-.085, .056], WM)], mode="sub", mirror="z")
    ym = -BW/2
    if not figure:
        rel = S2("a", .41, ym, .85, ym, .136, .040, z, hand=1, a0=90)+S2("b", 1.25, ym, 1.69, ym, .136, .040, z, hand=1, a0=90)
        rel += [boss("k0", 1.05, ym+.095, zf, .055, .07), boss("k1", 1.05, ym-.095, zf, .055, .07), boss("k2", .19, ym-.10, zf, .048, .07)]
        holes = [(.63, ym+.12, .038), (.63, ym-.12, .038), (1.47, ym+.12, .038), (1.47, ym-.12, .038)]
    else:
        rel = []
        for i, x in enumerate((.42, .93, 1.44)):
            rel += [cyl(f"o{i}", [x, ym, zf], .148, .06, WL, axis="z", round=.2), cyl(f"oi{i}", [x, ym, zf+.03], .092, .06, WM, axis="z", mode="sub"), boss(f"eye{i}", x, ym, zf, .062, .07)]
        for i, x in enumerate((.675, 1.185, 1.68)):
            rel += ridge(f"bar{i}", [(x-.11, ym+.10, z, .022), (x-.02, ym+.075, z, .030), (x, ym, z, .032), (x+.02, ym-.075, z, .030), (x+.11, ym-.10, z, .022)], z)
        holes = [(x, ym+s*.075, .028) for x in (.60, 1.11) for s in (1, -1)]
    relief = grp("relief", rel, mirror="z")
    pierce = grp("pierce", [cyl(f"h{i}", [x, y, 0], r, 1, WD, axis="z") for i, (x, y, r) in enumerate(holes)], mode="sub")
    edge = [box("edge_line", [0, -.024, 0], [9, .014, 1], WD, mode="seam", blend=.01), box("edge_line2", [0, -BW+.024, 0], [9, .014, 1], WD, mode="seam", blend=.01)]
    tilted = grp("board", [body, field, *edge, relief, pierce], at=[0, AY, 0], rotate=[0, 0, -A])
    return grp("Boards", [tilted, box("extent", [X1/2, 1.2, 0], [X1, 2.4, 1], W, mode="intersect")], mirror="x")

def bargeboards_maihi():
    h, e = head("Koruru", .70, .017, [0, AY-.46, .03])
    wood = [boards(False), box("neck", [0, AY-.14, -.01], [.38, .40, .12], W, round=.1), h]
    about = "Mass: two heavy planks (maihi) meeting at the apex, lower ends cut plumb. Cut: a sunk field on both faces, holes right through between the carving, edge lines. Added: raised S strands ending in double spirals, notched in the middle, ringed bosses; a koruru face over the joint. Mirror x (boards), carving mirrored in z."
    tags = {"schema": 1, "is": "bargeboard", "depicts": "ancestor_face", "aka": ["maihi", "koruru", "gable boards", "meeting house roof", "carved gable"], "mount": "roof", "layers": shell_tags()}
    return "architecture/roofs", about, tags, [L("Wood", wood, .6), L("Shell", [e], .25)]

def gable_tekoteko():
    y0 = AY-.55
    post = [box("post", [0, y0+.60, 0], [.42, 1.20, .16], W, round=.12), box("plinth", [0, y0+.06, .01], [.48, .14, .21], W, round=.15)]
    top, te = head("Top", .62, .015, [0, AY+.40, .03], pitch=.055, tongue=(.22, .34))
    mid, me = head("Mid", .50, .013, [0, AY-.16, .07], pitch=.05, tongue=(.24, .42))
    z = .12
    arms = []
    arms += ridge("arm", [(.23, AY+.48, .05, .055), (.265, AY+.34, .09, .058), (.17, AY+.27, z, .048), (.04, AY+.30, z+.02, .036)], z)
    for i, (dy, dx) in enumerate(((.048, .0), (.012, -.012), (-.024, .0))):
        arms.append(sline(f"finger{i}", [(.09, AY+.30+dy*.8, z+.02, .022), (.025+dx, AY+.30+dy*1.3, z+.04, .019)], WL))
    low = S2("koru", .11, AY-.25, .11, AY-.45, .068, .030, .09, hand=-1, a0=180, line=False, mid=[(.016, AY-.35, .09, .035)])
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
    mid = lambda y1, y2, k: [(.255-k*.15, y1-.13, z, .054), (.255-k*.03, (y1+y2)/2+.02, z, .060), (.255+k*.15, y2+.13, z, .054)]
    rel = S2("top", .255, 1.92, .255, 1.36, .162, .050, z, hand=-1, a0=180, mid=mid(1.92, 1.36, 1))
    rel += S2("low", .255, .88, .255, .32, .162, .050, z, hand=1, a0=0, mid=mid(.88, .32, -1))
    for i, (x, y, r) in enumerate([(.40, 1.66, .048), (.10, 1.62, .040), (.40, .60, .048), (.10, .58, .040), (.11, 1.13, .056), (.37, 1.12, .066), (.075, 2.09, .030), (.425, 2.11, .030), (.075, .13, .030), (.425, .13, .030)]):
        rel.append(boss(f"b{i}", x, y, zf+.004, r, .075))
    spine = [box("spine", [0, H/2, zf], [.075, H-.10, .07], WL, round=.3), box("groove", [0, H/2, zr], [.014, H-.14, .04], WD, mode="sub"),
             box("cross", [.034, H/2, zr], [.04, .010, .04], WD, rotate=[0, 0, 32], mode="sub", repeat=lin(ny=16, sy=.125))]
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
    wing = grp("wing", [ball("blade", [.052, .160, 0], [.125, .265, .10], PB), disc("bite_side", .135, .092, .034, PB, mode="sub"), disc("bite_top", .050, .296, .046, PB, mode="sub"),
                        disc("notch_neck", .036, .244, .019, PB, mode="sub"), almond("slit", [.043, .160, 0], .011, .062, .3, PBD, mode="sub", rotate=[0, 0, 4]),
                        almond("gap", [.058, .094, 0], .026, .0115, .3, PBD, mode="sub", rotate=[0, 0, 24])], mirror="x")
    eyes = grp("eyes", [disc("ring", .040, .055, .037, PB, .2), disc("hole", .040, .055, .019, PBD, .3, mode="sub")], mirror="x")
    flat = box("slab", [0, .16, 0], [.4, .5, .032], PB, mode="intersect", round=0)
    crown = [disc("crown", 0, .252, .027, PB, .032), disc("eye_hole", 0, .253, .010, PBD, .2, mode="sub")]
    bodyb = [ball("body", [0, .157, 0], [.072, .172, .070], PB, blend=.002), ball("head", [0, .066, 0], [.064, .064, .058], PB, blend=.008),
             lathe("snout", [0, .004, 0], [[0, 0], [.011, .014], [.019, .034], [.021, .056]], PB, blend=.008)]
    lines = [box(f"band{i}", [0, y, .034], [.09, .006, .02], PBD, mode="sub") for i, y in enumerate((.100, .118))]
    nostril = disc("nose", .012, .046, .0065, PBD, .2, mode="sub", mirror="x")
    piece = grp("Pekapeka", [grp("flatpart", [wing, eyes, *crown, flat]), *bodyb, *lines, nostril])
    about = "Mass: a flat bone plate in two curved wings, a raised body and head down the middle. Cut: bites that leave hooked wing tips, curved slots at the shoulders, two ringed eyes pierced through, cord hole. Added: body swelling, snout, flax cord. Mirror x."
    tags = {"schema": 1, "is": "pendant", "depicts": "bat", "aka": ["pekapeka", "bat pendant", "bone necklace", "amulet"], "mount": "held", "scale": 3, "layers": {"Bone": {"material": "bone", "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return "props/jewellery", about, tags, [L("Bone", [piece], .28), neck_cord(0, .254, .40)]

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
    def g(n, pts, w=.010): return sline(n, [(x, y, .0252, w) for x, y in pts], PBD, mode="sub", mirror="z")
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
    prof = [[0, y0], [.033, y0+.03], [.060, y0+.09], [.114, y0+.20], [.142, y0+.33], [.135, y0+.45], [.105, y0+.56], [.058, y0+.66], [0, y0+.74]]
    blade = grp("Blade", [lathe("outline", [0, 0, 0], prof, P1), *lens(.044, P1, R=.6, y=y0+.37, h=.9)])
    rib = sline("rib", [(0, y0-.06, .0, .026), (0, y0+.15, .006, .018), (0, y0+.62, 0, .010)], P1, mirror="z")
    shaft = cyl("shaft", [0, (.04+y0+.05)/2, 0], .030, y0+.05-.04, P1)
    about = "Mass: a long leaf blade with a lens cross section, a round shaft and a flared crescent grip. Added: a low midrib on both faces that dies into the blade. Mirror x."
    tags = {"schema": 1, "is": "paddle", "aka": ["hoe", "waka paddle", "canoe paddle", "oar"], "mount": "held", "layers": {"Wood": {"material": "lumber", "finish": ["polished"]}}}
    return "props/travel", about, tags, [L("Wood", [grp("Paddle", [blade, rib, shaft, *grip(P1)])], .45)]

def paddle_carved():
    y0 = .90
    prof = [[0, y0], [.040, y0+.03], [.102, y0+.10], [.150, y0+.22], [.168, y0+.36], [.150, y0+.49], [.110, y0+.60], [.058, y0+.69], [0, y0+.77]]
    t, R_ = .048, .70
    zs = lambda x: math.sqrt(R_*R_-x*x)-(R_-t/2)
    blade = grp("Blade", [lathe("outline", [0, 0, 0], prof, W), *lens(t, W, R=R_, y=y0+.39, h=.95)])
    def strand(n, pts, r, c=WL): return sline(n, [(x, y, zs(x)-r*.35, r) for x, y in pts], c, mirror="xz")
    car = []
    for i, (x, y, r) in enumerate([(.064, y0+.215, .042), (.067, y0+.345, .048), (.052, y0+.475, .038)]):
        car.append(strand(f"sp{i}", spiral(x*1.22, y, r*1.12, .006, 1.5, 180 if i % 2 == 0 else 0, -1 if i % 2 == 0 else 1), .0115))
    car += [strand("join0", [(0.0268, y0+.215), (0.0427, y0+.28), (0.1037, y0+.29), (0.1403, y0+.345)], .0105), strand("join1", [(0.0232, y0+.345), (0.0305, y0+.41), (0.0854, y0+.43), (0.1098, y0+.475)], .0105),
            strand("tip", [(0.0195, y0+.55), (0.0488, y0+.56), (0.0512, y0+.60), (0.0268, y0+.615)], .0105), strand("root", [(0.0220, y0+.10), (0.0671, y0+.13), (0.0756, y0+.16), (0.0488, y0+.165)], .0105)]
    rib = sline("rib", [(0, y0-.08, .004, .030), (0, y0+.2, .016, .020), (0, y0+.68, .002, .010)], WL, mirror="z")
    shaft = cyl("shaft", [0, (.04+y0+.05)/2, 0], .031, y0+.05-.04, W)
    bands = grp("bands", [cyl("band", [0, .50, 0], .040, .030, WL, round=.4, repeat=lin(ny=9, sy=.082)), cyl("ringcut", [0, .541, 0], .05, .012, WD, mode="seam", blend=.008, repeat=lin(ny=9, sy=.082))])
    wrap = [cyl("collar", [0, y0-.03, 0], .040, .055, WL, round=.35), cyl("collar_cut", [0, y0-.03, 0], .06, .012, WD, mode="seam", blend=.008)]
    knob = [boss("knob", 0, .040, 0, .032, .085)]
    about = "Mass: a broad leaf blade with a lens cross section on a round shaft with a crescent grip. Added: midrib, raised spirals and joining strands on both faces, raised bands along the shaft, a collar at the blade root, a ringed boss on the grip. Mirror x and z."
    tags = {"schema": 1, "is": "paddle", "aka": ["hoe", "carved paddle", "ceremonial paddle", "waka paddle", "oar"], "style": ["ornate"], "mount": "held", "layers": {"Wood": CARVED}}
    return "props/travel", about, tags, [L("Wood", [grp("Paddle", [blade, rib, shaft, bands, *wrap, *grip(W), *knob, *car])], .45)]

# ---------------------------------------------------------------- bailer
def bailer_tata():
    c, ci, cr = "#8f5530", "#5f341b", "#a86a3c"
    out = [ball("out", [0, .165, -.03], [.32, .33, .70], c), box("top", [0, .065, 0], [1, .19, 1], c, mode="intersect"), box("mouth", [0, -.197, -.076], [1, 1, .80], c, mode="intersect", blend=.008, rotate=[-40, 0, 0])]
    hollow = ball("inside", [0, .185, -.03], [.275, .325, .635], ci, mode="sub", blend=.004)
    rim = grp("rim", [grp("band", [ball("o", [0, .165, -.03], [.338, .348, .718], cr), ball("i", [0, .165, -.03], [.268, .318, .628], cr, mode="sub")]),
                      box("strip", [0, .155, -.20], [1, .028, .80], cr, mode="intersect")])
    thwart = box("thwart", [0, .160, -.075], [.305, .034, .055], cr, round=.3)
    bar = [box("beam", [0, .232, -.215], [.048, .040, .30], cr, round=.2), box("strut", [0, .200, -.078], [.050, .095, .046], cr, round=.2),
           box("heel", [0, .190, -.345], [.050, .085, .046], cr, round=.2, rotate=[-18, 0, 0])]
    about = "Mass: a deep half ellipsoid, flat rimmed, cut off square at the front to make the scoop mouth. Cut: the hollow. Added: a thick rim, a thwart across it and a handle bar rising from the closed end over the inside, carried on a short strut. Mirror x."
    tags = {"schema": 1, "is": "bailer", "aka": ["tata", "canoe bailer", "scoop", "wooden scoop", "boat bailer"], "mount": "held", "layers": {"Wood": {"material": "lumber", "finish": ["carved"]}}}
    return "props/travel", about, tags, [L("Wood", [grp("Tata", out+[hollow]), rim, thwart, *bar], .55)]

# ================================================================ part 2
from he03 import weave
RED, REDD, REDL = "#8c4c2e", "#4c2414", "#ab6840"
def poly(n, pts, r, c, curv=1, **k): return {**sline(n, [(x, y, z, r) for x, y, z in pts], c, **k), "curvature": curv}
def lid_parts(*layers): return {"lid": {"layers": list(layers), "joint": "loose"}}

def bench_carved():
    Lx, W_, y0, T = 1.44, .36, .075, .085; top = y0+T
    plank = grp("plank", [box("board", [0, y0+T/2, 0], [Lx, T, W_], RED, round=.06),
                          cyl("sides", [0, y0+T/2, 0], 1, 1, RED, mode="intersect")])
    plank["children"][1] = S("cylinder", "sides", [0, y0+T/2, 0], [2.30, 1, .74], RED, mode="intersect", blend=.008)
    plank["children"][0]["size"] = [Lx, T, .42]
    g = lambda n, x, z, l, a, w=.020: box(n, [x, top, z], [l, .036, w], REDD, rotate=[0, a, 0])
    cuts = []
    for i, x in enumerate((.135, .385)):     # panel borders (right half)
        cuts.append(box(f"border{i}", [x, top, 0], [.020, .036, .6], REDD))
    cuts += [box("border2", [.62, top, 0], [.020, .036, .6], REDD)]
    # middle: rows of chevrons
    for j, z in enumerate((-.095, -.033, .029, .091)):
        cuts += [g(f"ch{j}a", .034, z+.008, .078, 32, .018), g(f"ch{j}b", .098, z+.008, .078, -32, .018)]
    # second panel: pierced diamonds
    cuts += [g("d0", .2175, .0575, .165, 41), g("d1", .3025, .0575, .165, -41), g("d2", .2175, -.0575, .165, -41), g("d3", .3025, -.0575, .165, 41),
             box("pierce", [.26, y0+T/2, 0], [.078, .3, .078], REDD, rotate=[0, 45, 0]), box("tri", [.26, y0+T/2, .125], [.052, .3, .052], REDD, rotate=[0, 45, 0], mirror="z")]
    for j, x in enumerate((.43, .49, .55)):
        cuts += [g(f"end{j}a", x, .062, .15, 62, .018), g(f"end{j}b", x, -.062, .15, -62, .018)]
    zig = grp("side_zig", [box("z0", [.026, y0+T/2, .17], [.075, .018, .09], REDD, rotate=[0, 0, 36]), box("z1", [.078, y0+T/2, .17], [.075, .018, .09], REDD, rotate=[0, 0, -36])], at=[.29, 0, 0], repeat=lin(nx=6, sx=.104), mode="sub")
    carve = grp("carve", cuts+[zig], mode="sub", mirror="x")
    feet = [box("foot", [.56, .045, 0], [.10, .09, .29], RED, round=.12, mirror="x"), box("foot_notch", [.56, 0, 0], [.2, .05, .10], REDD, mode="sub", round=.3, mirror="x")]
    about = "Mass: one long plank, its long edges bowed, on two cross blocks. Cut: panel borders, rows of chevrons in the middle, pierced diamonds beside it, herringbone at the ends, a zigzag along the sides, a notch under each block. Mirror x."
    tags = {"schema": 1, "is": "bench", "aka": ["carved plank", "low seat", "carved board", "papa"], "mount": "ground", "layers": {"Wood": CARVED}}
    return "props/furniture", about, tags, [L("Wood", [grp("feet", feet), plank, carve], .65)]

def raft_float():
    c, c2, cd, T = "#7d5533", "#8e6440", "#3f2815", .06
    ws = [(-.190, .092, .76, .02), (-.095, .093, .90, -.015), (0, .093, .84, .012), (.095, .093, .93, -.01), (.190, .092, .72, .015)]
    planks = [box(f"plank{i}", [dx, T/2+(.004 if i % 2 else 0), z], [ln, T, w], c if i % 2 else c2, round=.12) for i, (z, w, ln, dx) in enumerate(ws)]
    outline = [S("cylinder", "ends", [0, T/2, 0], [.97, .3, .63], c, mode="intersect")]
    splits = grp("splits", [box(f"split{i}", [x, T/2, z], [.15, .2, .012], cd, rotate=[0, a, 0]) for i, (x, z, a) in enumerate([(.43, -.135, 4), (.44, .05, -5), (-.42, -.045, 6), (-.44, .14, -3), (.40, .16, 7), (-.43, -.16, -6)])], mode="sub")
    def lash(x):
        turns = grp("turns", [box("out", [0, T/2+.003, 0], [.020, T+.040, .50], "#b0905c", round=.5), box("in", [0, T/2+.003, 0], [.1, T+.002, .462], "#b0905c", mode="sub", round=.2)], repeat=lin(nx=3, sx=.022))
        return grp("lash", [turns], at=[x, 0, 0])
    cleats = grp("cleats", [box("stick", [.21, T+.034, .12], [.115, .026, .030], c2, round=.5, rotate=[0, 6, 0]), box("stick2", [.21, T+.034, -.12], [.115, .026, .030], c2, round=.5, rotate=[0, -8, 0])], mirror="x")
    about = "Mass: five planks of uneven length side by side, their ends clipped to one bowed outline. Cut: gaps between them, splits running in from the ends. Added: two rope lashings of three turns, a toggle stick under each turn end."
    tags = {"schema": 1, "is": "raft", "aka": ["float", "plank float", "mokihi", "fishing float", "lashed planks"], "mount": "water", "layers": {"Wood": {"material": "lumber"}, "Rope": {"material": "rope"}}}
    return "props/fishing", about, tags, [L("Wood", [grp("Planks", planks+outline+[splits]), cleats], .75), L("Rope", [lash(-.21), lash(.21)], .9)]

def rel_spiral(n, cx, cy, r, z, a0, hand, t=.0115, c=REDL, turns=1.6, **k):
    return sline(n, [(x, y, z, t*(1-.12*i/20)) for i, (x, y) in enumerate(spiral(cx, cy, r, r*.14, turns, a0, hand, 11))], c, **k)
def box_waka_huia():
    a, b, y0, y1 = .235, .135, .065, .245; yc = (y0+y1)/2
    body = [box("box", [0, yc, 0], [2*a, y1-y0, 2*b], RED, round=.03),
            box("front_field", [0, yc, b], [2*a-.055, y1-y0-.04, .024], REDD, mode="sub", mirror="z"),
            box("end_field", [a, yc, 0], [.024, y1-y0-.04, 2*b-.055], REDD, mode="sub", mirror="x"),
            box("cavity", [0, y1, 0], [2*a-.07, .28, 2*b-.07], REDD, mode="sub", round=.04)]
    z = b-.010
    front = [rel_spiral("big", .128, yc, .062, z, 180, -1), rel_spiral("small", .040, yc-.028, .034, z, 90, 1),
             sline("sweep", [(x, y, z, r) for x, y, r in ((.012, yc+.062, .011), (.045, yc+.028, .013), (.085, yc+.060, .012), (.128, yc+.063, .0115))], REDL),
             sline("tail", [(x, y, z, r) for x, y, r in ((.185, yc-.062, .010), (.200, yc-.020, .012), (.207, yc+.040, .011))], REDL)]
    mid = sline("spine", [(0, y0+.02, z, .013), (0, y1-.02, z, .013)], REDL)
    fr = grp("front", [grp("half", front, mirror="x"), mid], mirror="z")
    end = grp("ends", [grp("turned", [rel_spiral("e0", .042, yc+.018, .042, a-.010, 0, 1), rel_spiral("e1", -.042, yc-.022, .042, a-.010, 180, 1)], rotate=[0, 90, 0])], mirror="x")
    feet = [box("foot", [a-.032, .040, b-.030], [.064, .085, .06], RED, mirror="xz", round=.1), box("toe", [a-.012, .014, b-.030], [.062, .028, .06], RED, mirror="xz", round=.2),
            box("skirt", [0, y0+.004, 0], [2*a+.012, .022, 2*b+.012], REDL, round=.3), box("skirt_in", [0, y0, 0], [2*a-.08, .03, 2*b-.08], RED, mode="sub")]
    ly = y1+.024
    lid = [box("lid", [0, ly, 0], [2*a+.036, .048, 2*b+.036], RED, round=.12), box("lid_lip", [0, y1-.008, 0], [2*a-.076, .03, 2*b-.076], RED),
           box("lid_field", [0, ly+.024, 0], [2*a-.03, .020, 2*b-.03], REDD, mode="sub"),
           box("diamond", [0, ly+.014, 0], [.135, .016, .135], REDL, rotate=[0, 45, 0]), box("diamond_cut", [0, ly+.024, 0], [.092, .016, .092], REDD, rotate=[0, 45, 0], mode="sub")]
    yl = ly+.013
    top = [{**sline("lid_sp", [(x, yl, y, .0115) for x, y in spiral(.162, .050, .052, .008, 1.6, 180, -1, 11)], REDL), "mirror": "xz"},
           {**sline("lid_arm", [(x, yl, y, .0105) for x, y in ((.110, .050), (.095, .088), (.055, .110), (.012, .112))], REDL), "mirror": "xz"}]
    knob = [box("knob_base", [0, ly+.030, 0], [.085, .030, .055], REDL, round=.2), cyl("knob", [0, ly+.046, 0], .030, .085, RED, axis="x", round=.35)]
    about = "Mass: a square-cornered box on four stepped feet with a skirt, and a loose lid with a lip. Cut: cavity, a sunk field on every side and on the lid. Added: raised double spirals and sweeps in the fields, a framed diamond and a bar knob on the lid. Mirror x and z."
    tags = {"schema": 1, "is": "box", "aka": ["waka huia", "treasure box", "feather box", "carved chest", "jewellery box"], "style": ["ornate"], "mount": "surface",
            "layers": {"Wood": CARVED, "Wood_lid": CARVED}, "parts": lid_parts("Wood_lid")}
    return "props/containers", about, tags, [L("Wood", [grp("Body", body+[fr, end]), grp("Feet", feet)], .55), L("Wood_lid", [grp("Lid", lid+top+knob)], .55)]

def box_papahou():
    a, b, y0, y1 = .27, .16, 0, .17; yc = (y0+y1)/2+.004
    ell = lambda n, da, y, h, c, **k: S("cylinder", n, [0, y, 0], [2*(a+da), h, 2*(b+da)], c, **k)
    # arc length round the ellipse, from the front
    ts = [math.pi/2-2*math.pi*i/400 for i in range(401)]; acc = [0]
    for p, q in zip(ts, ts[1:]): acc.append(acc[-1]+math.hypot(a*(math.cos(q)-math.cos(p)), b*(math.sin(q)-math.sin(p))))
    P = acc[-1]
    def wall(u, y, off):
        u %= P; i = next(i for i in range(400) if acc[i+1] >= u); t = ts[i]+(ts[i+1]-ts[i])*(u-acc[i])/(acc[i+1]-acc[i])
        nx, nz = b*math.cos(t), a*math.sin(t); l = math.hypot(nx, nz)
        return (a*math.cos(t)+nx/l*off, y, b*math.sin(t)+nz/l*off)
    N = 6; step = P/N; car = []
    for i in range(N):
        u = i*step
        for j, (du, a0, hand) in enumerate(((-.047, 180, -1), (.047, 0, 1))):
            car.append(sline(f"w{i}_{j}", [(*wall(u+x, y, -.001), .0115) for x, y in spiral(du, yc, .046, .007, 1.55, a0, hand, 11)], REDL))
        car.append(sline(f"j{i}", [(*wall(u+x, y, -.001), .0105) for x, y in ((-.047, yc+.046), (0, yc+.018), (.047, yc+.046))], REDL))
        car.append(sline(f"v{i}", [(*wall(u+step/2, y, -.002), .012) for y in (y0+.03, yc, y1-.024)], REDL))
    body = [ell("wall", 0, (y0+y1)/2, y1-y0, RED, round=.04), ell("field", .03, yc, y1-y0-.052, REDD, mode="sub"), ell("core", -.011, yc, y1-y0-.046, REDD),
            ell("cavity", -.034, y1, 2*(y1-.028), REDD, mode="sub")]
    ly = y1+.024
    lid = [ell("lid", .012, ly, .048, RED, round=.2), ell("lip", -.037, y1-.008, .03, RED),
           grp("lid_field", [ell("o", -.014, ly+.024, .022, REDD), ell("i", -.026, ly+.024, .05, REDD, mode="sub")], mode="sub"),
           grp("diamond", [box("o", [0, 0, 0], [.15, .016, .15], REDL, rotate=[0, 45, 0]), box("i", [0, 0, 0], [.10, .05, .10], REDD, rotate=[0, 45, 0], mode="sub")], at=[0, ly+.026, 0])]
    yl = ly+.022
    top = [{**sline("lid_sp", [(x, yl, y, .0115) for x, y in spiral(.165, .034, .056, .008, 1.6, 180, -1, 11)], REDL), "mirror": "xz"},
           {**sline("lid_arm", [(x, yl, y, .0105) for x, y in ((.109, .034), (.092, .085), (.055, .112), (.012, .118))], REDL), "mirror": "xz"}]
    cord = [poly(f"cord{i}", [(x, y1-.055, b+.006), (x, y1-.01, b+.012), (x, ly+.020, b+.016), (x, ly+.030, b-.012), (x, ly+.025, b-.05)], .010, "#b0905c") for i, x in enumerate((-.016, .004))]
    cord.append(cyl("knot", [-.006, y1-.008, b+.018], .014, .05, "#8f7246", axis="x", round=.7))
    about = "Mass: an oval box with a loose lid. Cut: cavity, a sunk band round the wall, a ring groove and field on the lid. Added: paired spirals round the whole wall with ribs between, a framed diamond and spirals on the lid, a cord tie over the front."
    tags = {"schema": 1, "is": "box", "aka": ["papahou", "treasure box", "oval box", "carved box", "trinket box"], "style": ["ornate"], "mount": "surface",
            "layers": {"Wood": CARVED, "Wood_lid": CARVED, "Rope_lid": {"material": "rope"}}, "parts": lid_parts("Wood_lid", "Rope_lid")}
    return "props/containers", about, tags, [L("Wood", [grp("Body", body+car)], .5), L("Wood_lid", [grp("Lid", lid+top)], .5), L("Rope_lid", cord, .9)]

# ---------------------------------------------------------------- gourds
def smooth_prof(pts, m=4): return [(max(0, r), y) for r, y in smooth(pts, m)]
def radius_at(prof, y):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/max(1e-9, y1-y0)
    return prof[-1][0]
def on_gourd(prof, a, y, off):
    r = radius_at(prof, y)+off; return (r*math.sin(a), y, r*math.cos(a))
def thin(prof, n=21):
    idx = sorted({round(i*(len(prof)-1)/n) for i in range(n+1)}); out = []
    for i in idx:
        r, y = prof[i]
        if not out or y > out[-1][1]+.0005: out.append([rnd(r), rnd(y)])
    return out
def twist(n, path, off, r, turns, colors, m=None):
    """Two-strand twisted cord along path(t) -> (point, side vector, up vector), t 0..1."""
    m = m or int(turns*5); out = []
    for k, c in enumerate(colors):
        pts = []
        for i in range(m+1):
            t = i/m; p, s1, s2 = path(t); ph = 2*math.pi*turns*t+k*math.pi
            pts.append(tuple(p[j]+off*(math.cos(ph)*s1[j]+math.sin(ph)*s2[j]) for j in range(3)))
        out.append(poly(f"{n}{k}", pts, r, c))
    return out

def gourd_netted():
    G, GD = "#b3702f", "#6e3f16"; R1, R2 = "#c8ab74", "#a98b55"
    prof = smooth_prof([(0, 0), (.072, .004), (.122, .040), (.142, .105), (.132, .170), (.098, .222), (.056, .258), (.040, .290), (.038, .320), (.047, .342), (.046, .350)], 4)
    pl = thin(prof); body = [lathe("gourd", [0, 0, 0], pl, G), cyl("mouth", [0, .35, 0], .027, .09, GD, mode="sub")]
    y0, y1, N = .030, .225, 7; net = []
    for i in range(N):
        for h in (1, -1):
            net.append(poly(f"net{i}_{h+1}", [on_gourd(prof, 2*math.pi*(i+h*1.5*k/10)/N, y0+(y1-y0)*k/10, .005) for k in range(11)], .0100, R1 if h == 1 else R2))
    for j, y in enumerate((y0, y1)):
        net.append(poly(f"ring{j}", [on_gourd(prof, 2*math.pi*k/24, y, .006) for k in range(25)], .0115, R2))
    for k in (1, 2):               # knots where the cords cross
        y = y0+(y1-y0)*k/3; r = radius_at(prof, y)+.010
        net.append(cyl(f"knots{k}", [0, y, 0], .0135, .022, R2, round=.9, repeat=rad(N, r)) if False else grp(f"knots{k}", [ball("knot", [0, 0, 0], .030, R2)], at=[0, y, 0], repeat=rad(N, r), rotate=[0, 0 if k % 2 == 0 else 180/N, 0]))
    def handle(t):
        a = math.pi*t; r = radius_at(prof, y1)+.006
        x = -r*math.cos(a); y = y1+.225*math.sin(a)**.75
        return (x, y, 0), (0, 0, 1), (math.cos(a), -math.sin(a), 0)
    cord = twist("handle", handle, .0075, .0105, 9, (R1, R2))
    about = "Mass: one smooth lathe gourd with a short flared neck. Cut: the mouth. Added: a net of cords spiralling both ways between two rings, knots where they cross, a twisted rope handle over the top."
    tags = {"schema": 1, "is": "gourd", "aka": ["netted gourd", "water gourd", "calabash", "water bottle", "hue"], "mount": "ground",
            "layers": {"Gourd": {"material": "gourd", "hollow": True, "finish": ["polished"]}, "Rope": {"material": "rope"}}}
    return "props/containers", about, tags, [L("Gourd", [grp("Body", body)], .3), L("Rope", net+cord, .9)]

def gourd_carved():
    G, GD = "#b8742f", "#7c461c"
    prof = smooth_prof([(0, 0), (.070, .004), (.115, .038), (.132, .095), (.122, .150), (.090, .195), (.060, .232), (.058, .262), (.078, .295), (.079, .325), (.060, .358), (.030, .378), (0, .384)], 4)
    body = [lathe("gourd", [0, 0, 0], thin(prof), G)]
    def groove(n, pts, r=.0102, deep=.0042):     # pts (arc length from the panel middle at radius .125, y)
        return [sline(f"{n}_{q}", [(*on_gourd(prof, q*math.pi/2+u/.125, y, r-deep), r) for u, y in pts], GD, mode="sub") for q in range(4)]
    cuts = []
    for n, y in (("lo", .030), ("hi", .178)):
        cuts.append(poly(f"border_{n}", [on_gourd(prof, 2*math.pi*k/36, y, .0050) for k in range(37)], .0105, GD, mode="sub"))
    s1 = spiral(-.036, .116, .048, .006, 1.7, 90, 1, 12); s2 = spiral(.040, .092, .048, .006, 1.7, 270, 1, 12)
    cuts += groove("sp1", s1)+groove("sp2", s2)
    cuts += groove("flow1", [(-.084, .060), (-.070, .047), (-.040, .044), (-.010, .052), (.000, .072)])+groove("flow2", [(.084, .150), (.072, .164), (.040, .167), (.008, .158), (-.004, .138)])
    cuts += [sline(f"div{q}", [(*on_gourd(prof, q*math.pi/2+math.pi/4, y, .0050), .0102) for y in (.035, .07, .105, .14, .175)], GD, mode="sub") for q in range(4)]
    stem = [sline("stem", [(0, .372, 0, .020), (.002, .400, 0, .015), (.012, .424, 0, .012), (.032, .436, 0, .0105), (.048, .428, 0, .010)], "#8d6a35"), cyl("scar", [0, .378, 0], .026, .012, "#8d6a35", round=.5)]
    about = "Mass: one double-bulbed lathe gourd with its dried curled stem. Cut: two borders round the belly, four panels divided by lines, each with a pair of interlocking spirals and flowing lines, all following the surface."
    tags = {"schema": 1, "is": "gourd", "aka": ["carved gourd", "hue", "calabash", "decorated gourd", "bottle gourd"], "mount": "ground", "layers": {"Gourd": {"material": "gourd", "hollow": True, "finish": ["carved", "polished"]}}}
    return "props/containers", about, tags, [L("Gourd", [grp("Body", body+cuts), *stem], .3)]

# ---------------------------------------------------------------- woven things
def rrect(a, b, c):
    ex, ez, q = a-c, b-c, math.pi*c/2
    segs = [(ex, lambda d: (d, b, 0, 1)), (q, lambda d: (ex+c*math.sin(d/c), ez+c*math.cos(d/c), math.sin(d/c), math.cos(d/c))), (2*ez, lambda d: (a, ez-d, 1, 0)),
            (q, lambda d: (ex+c*math.cos(d/c), -ez-c*math.sin(d/c), math.cos(d/c), -math.sin(d/c))), (2*ex, lambda d: (ex-d, -b, 0, -1)),
            (q, lambda d: (-ex-c*math.sin(d/c), -ez-c*math.cos(d/c), -math.sin(d/c), -math.cos(d/c))), (2*ez, lambda d: (-a, -ez+d, -1, 0)),
            (q, lambda d: (-ex-c*math.cos(d/c), ez+c*math.sin(d/c), -math.cos(d/c), math.sin(d/c))), (ex, lambda d: (-ex+d, b, 0, 1))]
    P = sum(l for l, _ in segs)
    def at(u):
        u %= P
        for l, f in segs:
            if u <= l: return f(u)
            u -= l
        return segs[-1][1](segs[-1][0])
    return at, P
def prism_rr(n, y0, y1, a, b, c, col, **k):
    h = y1-y0; y = (y0+y1)/2
    return grp(n, [box("x", [0, y, 0], [2*a, h, 2*(b-c)], col), box("z", [0, y, 0], [2*(a-c), h, 2*b], col), cyl("corner", [a-c, y, b-c], c, h, col, mirror="xz")], **k)
def checks(n, w, h, s_, cols, t=.015):
    """A flat panel (x, y about the middle, face at z = 0) plaited at 45 degrees: flat squares, the two strip directions in two shades and heights."""
    m = int(math.hypot(w, h)/(2*s_))+2; k = .7071; out = []
    for i, (du, dv, q) in enumerate(((0, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1))):
        du, dv = (du-.5)*s_, (dv-.5)*s_
        out.append({"name": f"tile{i}", "brush": "cube", "at": [rnd((du-dv)*k), rnd((du+dv)*k), 0], "size": [rnd(s_*.88), rnd(s_*.88), t-.006*q], "rotate": [0, 0, 45],
                    "repeat": lin(nx=m, ny=m, sx=2*s_, sy=2*s_), "color": cols[q], "round": .12, "blend": 0})
    return grp(n, out+[box("clip", [0, 0, 0], [w, h, .06], cols[0], mode="intersect")])
def plait(n, a, b, c, y0, y1, s_, cols):
    y, h = (y0+y1)/2, y1-y0
    front = grp(n+"_fb", [checks("face", 2*a-c, h, s_, cols)], at=[0, y, b], mirror="z")
    side = grp(n+"_lr", [grp("turn", [checks("face", 2*b-c, h, s_, cols)], rotate=[0, 90, 0])], at=[a, y, 0], mirror="x")
    corners = cyl(n+"_corner", [a-c, y, b-c], c, h, cols[1], mirror="xz")
    return [front, side, corners]
def braid(n, a, b, c, y, cols, r=.0115, off=.008):
    at, P = rrect(a, b, c)
    def path(t):
        x, z, nx, nz = at(t*P); return (x, y, z), (nx, 0, nz), (0, 1, 0)
    return twist(n, path, off, r, round(P/.065), cols)
def arch_handle(n, x, y, z, rise, cols, r=.0105, off=.0078, lean=0):
    def path(t):
        a = math.pi*t; px = -x*math.cos(a); s = math.sin(a)**.7
        tx, ty = math.sin(a), math.cos(a)*(rise/x)*.8; l = math.hypot(tx, ty) or 1
        return (px, y+rise*s, z+lean*s), (0, 0, 1), (-ty/l, tx/l, 0)
    return twist(n, path, off, r, 8, cols)
KF = {"material": "fibre"}

def kete_plain():
    a, b, c, H = .235, .115, .030, .27; C1, C2, CD, CR = "#d2b86e", "#b0954f", "#76602f", "#d6bd7c"
    core = [prism_rr("outer", 0, H, a-.006, b-.006, c-.006, CD), prism_rr("inner", .03, H+.05, a-.028, b-.028, c-.02, CD, mode="sub")]
    strips = plait("w", a-.003, b-.003, c, .012, H-.004, .034, (C1, C2))
    rim = braid("rim", a-.008, b-.008, c-.008, H+.004, (CR, C2), .0115, .009)+braid("foot", a-.006, b-.006, c-.006, .013, (C2, C1), .012, .006)
    handles = arch_handle("front", .098, H-.02, b+.008, .175, (CR, C2))+arch_handle("back", .098, H-.02, -b-.008, .175, (CR, C2))
    about = "Mass: an open rounded-oblong bag, wider than deep. Cut: the inside. Added: flat flax strips plaited at 45 degrees all round in two shades, a twisted braid at rim and foot, two twisted handles."
    tags = {"schema": 1, "is": "basket", "aka": ["kete", "flax bag", "woven bag", "shopping basket", "flax kit"], "mount": "ground", "layers": {"Fibre": KF}}
    return "props/containers", about, tags, [L("Fibre", [grp("core", core), *strips, *rim, *handles], .9)]

def kete_patterned():
    a, b, c, H = .20, .095, .070, .31; CB, CB2, DK, CR = "#d6bc83", "#bfa36a", "#4f321d", "#dcc58e"
    core = [prism_rr("outer", .02, H, a, b, c, CB), prism_rr("base", 0, .05, a-.016, b-.016, c-.012, CB), prism_rr("inner", .035, H+.05, a-.022, b-.022, c-.016, CB2, mode="sub")]
    rows = [prism_rr("row", y, y+.006, a+.02, b+.02, c+.02, CB2) for y in (.034, .066, .256, .280)]
    core += [grp(f"rowcut{i}", [prism_rr("o", y, y+.006, a+.02, b+.02, c+.02, CB2), prism_rr("i", y-.01, y+.02, a-.004, b-.004, c-.004, CB2, mode="sub")], mode="sub") for i, y in enumerate((.040, .058, .250, .272))]
    at, P = rrect(a, b, c)
    def put(u, y, off=-.003):
        x, z, nx, nz = at(u); return (x+nx*off, y, z+nz*off)
    def line(n, pts, r=.0100, col=DK):
        out = []
        for (u0, y0), (u1, y1) in zip(pts, pts[1:]):
            m = max(2, int(math.hypot(u1-u0, y1-y0)/.034)); seg = [put(u0+(u1-u0)*i/m, y0+(y1-y0)*i/m) for i in range(m+1)]
            out.append(seg)
        flat = out[0]+[p for s_ in out[1:] for p in s_[1:]]
        return poly(n, flat, r, col, curv=0)
    N = 8; s_ = P/N; lo, hi = .092, .224; mid = (lo+hi)/2
    pat = [line("zig_up", [(i*s_/2, hi if i % 2 else lo) for i in range(2*N+1)]), line("zig_dn", [(i*s_/2, lo if i % 2 else hi) for i in range(2*N+1)])]
    for i in range(N):
        u = i*s_+s_/2
        pat.append(line(f"gem{i}", [(u, mid+.022), (u+.020, mid), (u, mid-.022), (u-.020, mid), (u, mid+.022)], .0100))
    for j, y in enumerate((.080, .236)): pat.append(line(f"band{j}", [(P*i/8, y) for i in range(9)], .0100))
    for j, y in enumerate((.048, .264)):
        pat.append(line(f"tooth{j}", [(P*i/48, y+(.007 if i % 2 else -.007)) for i in range(49)], .0100, "#7a532f"))
    rim = braid("rim", a-.004, b-.004, c-.004, H+.002, (CR, CB2), .0125, .009)
    handles = arch_handle("front", .082, H-.025, b+.006, .185, (CR, CB2), .012, .009)+arch_handle("back", .082, H-.025, -b-.006, .185, (CR, CB2), .012, .009)
    about = "Mass: a tall rounded bag drawn in at the foot. Cut: the inside, fine weft rows. Added: a woven band of crossing dark zigzags making a chain of diamonds, small diamonds inside, toothed borders, a braided rim, two twisted handles."
    tags = {"schema": 1, "is": "basket", "aka": ["kete whakairo", "patterned kete", "flax bag", "woven bag", "handbag"], "mount": "ground", "layers": {"Fibre": KF, "Fibre_pattern": KF}}
    return "props/containers", about, tags, [L("Fibre", [grp("core", core), *rim, *handles], .9), L("Fibre_pattern", pat, .9)]

def box_feathered():
    a, b, c, H = .215, .125, .028, .165; C1, C2, CD, CR = "#cca366", "#a57d45", "#6a4c24", "#d2ae72"
    core = [prism_rr("outer", 0, H, a-.006, b-.006, c, CD), prism_rr("inner", .025, H+.05, a-.03, b-.03, .012, CD, mode="sub")]
    body = plait("w", a-.003, b-.003, c, .010, H-.006, .032, (C1, C2))+braid("foot", a-.006, b-.006, c, .013, (C2, C1), .012, .006)+braid("lip", a-.008, b-.008, c, H-.010, (CR, C2), .011, .006)
    ly0, ly1 = H, H+.082
    lid = [prism_rr("top", ly0, ly1-.006, a+.004, b+.004, c+.004, CD)]
    lid += plait("lw", a+.006, b+.006, c, ly0+.010, ly1-.010, .026, (C1, C2))+braid("edge", a+.002, b+.002, c+.004, ly1-.006, (CR, C2), .012, .007)+braid("low_edge", a+.004, b+.004, c+.004, ly0+.008, (CR, C2), .011, .006)
    lid.append(grp("lid_weave", [grp("flat", [checks("face", 2*a-.01, 2*b-.01, .032, (C1, C2))], rotate=[-90, 0, 0])], at=[0, ly1-.006, 0]))
    lid += [poly("toggle_loop", [(-.014, ly0+.045, b+.02), (-.016, ly0-.012, b+.052), (0, ly0-.030, b+.056), (.016, ly0-.012, b+.052), (.014, ly0+.045, b+.02)], .0100, CR), cyl("toggle", [0, ly0-.010, b+.058], .012, .055, "#5a3a20", axis="x", round=.6)]
    def quill(n, col, size, y, out, tilt, nx_, nz_, off=0):
        front = grp(n+"_f", [grp("row", [ball("vane", [0, 0, 0], size, col, rotate=[-tilt, 0, 0])], repeat=lin(nx=nx_, sx=2*a/nx_))], at=[off, y, b+out], mirror="z")
        side = grp(n+"_s", [grp("row", [ball("vane", [0, 0, 0], [size[2], size[1], size[0]], col, rotate=[0, 0, tilt])], repeat=lin(nz=nz_, sz=2*b/nz_))], at=[a+out, y, off*.6], mirror="x")
        cor = grp(n+"_c", [grp("turn", [ball("vane", [0, 0, 0], size, col, rotate=[-tilt, 0, 0])], rotate=[0, 45, 0])], at=[a+out*.6, y, b+out*.6], mirror="xz")
        return [front, side, cor]
    dark = quill("long", "#5b4332", [.036, .135, .017], H-.045, .040, 42, 11, 6)
    mid = quill("mid", "#8d7357", [.028, .105, .018], H-.026, .040, 48, 10, 5, .017)
    pale = quill("down", "#e3d8c4", [.026, .060, .022], H-.008, .022, 45, 11, 6, -.006)
    about = "Mass: a woven oblong box with a loose woven lid. Cut: the inside. Added: flax strips plaited over and under on walls and lid in two shades, braided edges, a skirt of feathers in three layers hanging from under the lid (dark, brown, pale down), a loop and toggle at the front."
    tags = {"schema": 1, "is": "box", "aka": ["woven box", "feather box", "flax box", "trinket basket", "feathered basket"], "mount": "surface",
            "layers": {"Fibre": KF, "Feather": {"material": "feather"}, "Fibre_lid": KF}, "parts": lid_parts("Fibre_lid")}
    return "props/containers", about, tags, [L("Fibre", [grp("core", core), *body], .9), L("Feather", dark+mid+pale, .85), L("Fibre_lid", lid, .9)]

def box_bark():
    a, b, H = .20, .12, .30; B1, B2, B3, BDk, RP = "#7c5030", "#916140", "#5d3a22", "#2f1c10", "#bda070"
    body = [box("trunk", [0, H/2, 0], [2*a, H, 2*b], B1, round=.12),
            box("lean", [a+.085, H/2, 0], [.17, .5, .5], B1, rotate=[0, 0, -4.5], mode="sub", mirror="x"),
            box("cavity", [0, H, 0], [2*a-.08, .50, 2*b-.06], BDk, mode="sub", round=.1)]
    furrows = [(-.150, .09, .20, 2), (-.095, .20, .16, -3), (-.055, .07, .13, 4), (.050, .17, .24, -2), (.095, .08, .15, 3), (.145, .19, .18, -4), (-.010, .25, .08, 0)]
    body.append(grp("furrows", [sline(f"f{i}", [(x, y-h/2, b+.007, .010), (x+t*.003, y, b+.005, .0115), (x-t*.001, y+h/2, b+.007, .010)], B3) for i, (x, y, h, t) in enumerate(furrows)], mode="sub", mirror="z"))
    body.append(box("ridge", [-.12, .14, b], [.028, .24, .012], B2, round=.5, rotate=[0, 0, 2], mirror="z"))
    body.append(box("ridge2", [.115, .12, b], [.036, .17, .012], B3, round=.5, rotate=[0, 0, -3], mirror="z"))
    flaps = [box("flap", [a-.022, H*.46, 0], [.035, H*.90, 2*b+.022], B2, round=.25, rotate=[0, 0, 4.5], mirror="x"),
             box("flap_gap", [a, .15, 0], [.1, .012, .5], BDk, mode="seam", blend=.008, mirror="x")]
    pegs = grp("pegs", [box("peg", [a-.040, .085, b+.012], [.052, .022, .026], "#b58a55", round=.4, rotate=[0, 0, -12]), box("peg2", [a-.046, .175, b+.012], [.052, .022, .026], "#b58a55", round=.4, rotate=[0, 0, 10])], mirror="xz")
    lid = [box("cover", [0, H+.030, .008], [2*a+.07, .050, 2*b+.055], B2, round=.2), box("front_lip", [0, H+.004, b+.030], [2*a+.064, .085, .030], B1, round=.25, rotate=[-9, 0, 0]),
           box("back_lip", [0, H+.014, -b-.018], [2*a+.05, .060, .028], B1, round=.25),
           box("split", [-.07, H+.055, .03], [.20, .02, .010], BDk, mode="sub", rotate=[0, 5, 0]), box("split2", [.11, H+.055, -.05], [.17, .02, .010], BDk, mode="sub", rotate=[0, -7, 0]),
           box("bite", [a+.05, H+.03, b+.05], [.07, .2, .07], B3, mode="sub", rotate=[0, 38, 0]), box("bite2", [-a-.045, H-.02, b+.06], [.08, .1, .08], B3, mode="sub", rotate=[0, 0, 30]),
           box("sheet", [.02, H+.062, -.015], [2*a-.04, .022, 2*b-.03], B3, round=.4, rotate=[0, 2, -1])]
    def loop(n, x):
        return poly(n, [(x, -.0+.012, 0), (x, .010, b+.006), (x, H*.5, b+.010), (x, H-.04, b+.046), (x, H+.030, b+.052), (x, H+.072, b-.02), (x, H+.078, -.04), (x, H+.062, -b-.012), (x, H*.55, -b-.010), (x, .010, -b-.004), (x, .012, 0)], .0105, RP, curv=.5)
    cord = [loop("loop_a", .030), loop("loop_b", .052), cyl("knot", [.041, H*.52, b+.018], .022, .05, "#a8884f", axis="x", round=.7),
            sline("tail", [(.041, H*.52, b+.022, .011), (.020, H*.38, b+.02, .010), (.012, H*.27, b+.014, .010)], RP)]
    about = "Mass: a tapering box of thick bark sheets with folded end flaps and a loose overlapping bark cover. Cut: the inside, deep furrows, splits and broken corners. Added: raised bark ridges, wooden stitching pegs, a double cord tied round with a knot."
    tags = {"schema": 1, "is": "box", "aka": ["patua", "bark container", "bark box", "storage box", "bird preserving container"], "mount": "surface",
            "layers": {"Bark": {"material": "bark"}, "Bark_lid": {"material": "bark"}, "Rope": {"material": "rope"}}, "parts": lid_parts("Bark_lid")}
    return "props/containers", about, tags, [L("Bark", [grp("Body", body+flaps), pegs], .95), L("Bark_lid", [grp("Lid", lid)], .95), L("Rope", cord, .9)]

PART2 = ["bench_carved", "raft_float", "box_waka_huia", "box_papahou", "gourd_netted", "gourd_carved", "kete_plain", "kete_patterned", "box_feathered", "box_bark"]

PART1 = ["bargeboards_maihi", "threshold_paepae", "panel_poupou", "gable_tekoteko", "window_surround", "pendant_pekapeka", "pendant_manaia", "paddle_plain", "paddle_carved", "bailer_tata"]
ALL = PART1+PART2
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
