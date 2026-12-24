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
