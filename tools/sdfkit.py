"""Tiny spec helpers for designs: every shape is hard-edged (blend 0, round 0) unless told otherwise."""
def S(brush, n, at, size, c, **k):
    # a turned shape repeats along its own turned axes: put the repeat (and mirror) on an unturned group instead
    if ("axis" in k or "rotate" in k) and "linear" in k.get("repeat", {}):
        g = {x: k.pop(x) for x in ("repeat", "mirror", "mode", "blend", "chamfer") if x in k}
        return grp(n, [S(brush, n, [0, 0, 0], size, c, **k)], at=at, **g)
    return {"name": n, "brush": brush, "at": list(at), "size": list(size) if not isinstance(size, (int, float)) else size,
            "color": c, "round": k.pop("round", 0), "blend": k.pop("blend", 0), **k}
def box(n, at, size, c, **k): return S("cube", n, at, size, c, **k)
def cyl(n, at, r, h, c, **k): return S("cylinder", n, at, [2*r, h, 2*r], c, **k)
def ball(n, at, d, c, **k): return S("sphere", n, at, d if isinstance(d, (list, tuple)) else [d]*3, c, **k)
def lathe(n, at, prof, c, **k): return {"name": n, "brush": "lathe", "at": list(at), "profile": prof, "color": c, "blend": 0, **k}
def grp(n, kids, at=(0, 0, 0), **k): return {"name": n, "at": list(at), "blend": k.pop("blend", 0), **k, "children": kids}
def lin(nx=1, ny=1, nz=1, sx=0, sy=0, sz=0): return {"linear": [nx, ny, nz], "steps": [sx, sy, sz]}
def rad(n, r, axis="y"): return {"radial": n, "radius": r, "axis": axis}
def ring(n, y0, y1, ro, ri, c, **k):
    return grp(n, [cyl("outer", [0, (y0+y1)/2, 0], ro, y1-y0, c, round=k.pop("round", 0)),
                   cyl("bore", [0, (y0+y1)/2, 0], ri, y1-y0+.2, c, mode="sub")], **k)
def L(n, shapes, rough=.8, metal=0): return {"name": n, "roughness": rough, "metallic": metal, "shapes": shapes}


# ---- shapes with a construction trick behind them ----
import math
def horn(n, centre, R, t0, t1, a0, a1, depth, c, **k):
    """Tapering curved beam (axis z): a disc minus an off-centre disc, clipped to angles a0..a1 (degrees, span < 180).
    R is the outer radius, t0/t1 the thickness at a0/a1."""
    u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    d = [q-p for p, q in zip(u(a0), u(a1))]; m = (t0-t1)/(d[0]**2+d[1]**2); o = [m*x for x in d]
    r = R-(t0+o[0]*u(a0)[0]+o[1]*u(a0)[1])
    half = lambda nm, a: grp(nm, [box("half", [0, 2*R, 0], [4*R, 4*R, depth+1], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [cyl("outer", [0, 0, 0], R, depth, c, axis="z", round=k.pop("round", 0)), cyl("inner", [o[0], o[1], 0], r, depth+1, c, axis="z", mode="sub"),
                   half("from", a0), half("to", a1-180)], at=centre, **k)
def almond(n, at, a, b, depth, c, grow=0, **k):
    """Pointed-oval prism (axis z), half width a, half height b: one cylinder folded by its mirror."""
    R = (a*a+b*b)/(2*a); g = {x: k.pop(x) for x in ("repeat", "mode", "mirror", "rotate", "blend", "chamfer") if x in k}
    return grp(n, [cyl("arc", [a-R, 0, 0], R+grow, depth, c, axis="z", mirror="x", **k)], at=at, **g)
def almond_ring(n, at, a, b, w, depth, c, **k):
    return grp(n, [almond("o", [0, 0, 0], a, b, depth, c, grow=w, round=.03), almond("i", [0, 0, 0], a, b, depth+1, c, mode="sub")], at=at, **k)
def crystal(n, at, r, h, c, rot=(0, 0, 0), **k):
    """Six-sided crystal standing on `at`, its tip cut by a four-sided pyramid."""
    return grp(n, [S("polygon", "shaft", [0, h/2, 0], [2*r, h, 2*r], c, points=6), box("tip", [0, h/2, 0], [4.6*r, h, 4.6*r], c, cone=.97, mode="intersect")], at=at, rotate=list(rot), **k)
RUNES = [[(0, 0, 0, 1), (.2, .28, -45, .5), (.2, -.05, -45, .5)], [(-.18, 0, 0, 1), (.18, 0, 0, 1), (0, 0, 40, .5)], [(0, 0, 0, 1), (-.17, .3, 40, .45), (.17, .3, -40, .45)],
         [(0, -.25, 0, .5), (-.17, .18, 35, .55), (.17, .18, -35, .55)], [(0, 0, 0, 1), (.0, .12, 60, .6), (0, -.2, 60, .6)]]
def rune(n, at, s, i, c, w=.13, d=.06, **k):
    """An invented angular glyph of height s, as grooves (default) or ribs, facing +Z."""
    return grp(n, [box(f"stroke{j}", [x*s, y*s, 0], [w*s, l*s, d], c, rotate=[0, 0, r]) for j, (x, y, r, l) in enumerate(RUNES[i % 5])], at=at, mode=k.pop("mode", "sub"), **k)
def ashlar(n, w, ys, counts, z, c, j=.035, d=.05):
    """Irregular coursing cut in both faces (+-z): one bed cutter per course line, one repeated head cutter per course."""
    kids = [box(f"bed{i}", [0, y, z], [w+.1, j, 2*d], c, mirror="z") for i, y in enumerate(ys[1:-1])]
    for i, m in enumerate(counts):
        if m > 0: kids.append(grp(f"heads{i}", [box("head", [0, 0, z], [j, ys[i+1]-ys[i], 2*d], c, mirror="z")], at=[0, (ys[i]+ys[i+1])/2, 0], repeat=lin(m, 1, 1, w/(m+.5 if i % 2 else m+1), 0, 0)))
    return grp(n, kids, mode="sub")
def plinth(n, w, h, d, c, ch=.12, y=0):
    """Slab with its top edges bevelled front and back."""
    return grp(n, [box("block", [0, y+h/2, 0], [w, h, d], c), box("bevel", [0, y+h, d/2], [w+.2, ch, ch], c, mode="sub", rotate=[45, 0, 0], mirror="z")])


# ---- Japanese roofs, rope ----
def _arc(D, H, sag):
    """Circle through ridge (z 0, y H) and eave (z D, y 0), sagging: (centre z, centre y, R)."""
    c = math.hypot(D, H); R = c*c/(8*sag)+sag/2
    return D/2+H/c*(R-sag), H/2+D/c*(R-sag), R
def slope(n, W, D, H, c, c2=None, sag=None, t=.07, pitch=.24, roll=.05, course=.30, tiles=True, clip=None, mirror="z", discs=True, **k):
    """One curved roof slope facing +z (mirrored to -z): ridge along x at height H above `at`, eave D out at y 0.
    A shell between two cylinders, tile rolls = one ring repeated along x, course joints = one cut repeated round the arc.
    tiles=False: a plain shell (thatch, shingle, bark; give it t=.2 to .4). clip: extra intersect shapes. `at` is the eave level."""
    sag = sag or .06*math.hypot(D, H); zc, yc, R = _arc(D, H, sag); c2 = c2 or c; far = D+1
    nx = max(1, round(W/pitch)); p = W/nx; m = max(3, round(2*math.pi*R/course))
    ringx = lambda nm, ro, ri, w, col, **q: grp(nm, [cyl("o", [0, yc, zc], ro, w, col, axis="x"), cyl("i", [0, yc, zc], ri, w+1, col, axis="x", mode="sub", **q)])
    kids = [ringx("shell", R+t, R, W, c)]
    if tiles:
        rolls = ringx("roll", R+.01, R-roll, p*.42, c2, blend=roll*.6, chamfer=True); rolls["repeat"] = lin(nx, 1, 1, p, 0, 0); kids += [rolls]
        kids += [box("courses", [0, yc, zc], [W+1, .018, .05], c2, mode="sub", repeat=rad(m, R, "x")), box("roll_joints", [0, yc, zc], [W+1, .018, .018], c2, mode="sub", repeat=rad(m, R-roll, "x"))]
    kids += [box("extent", [0, H/2, D/2], [W+.2, H+4, D], c, mode="intersect"), *(clip or [])]
    if tiles and discs:
        kids += [grp("eave_discs", [cyl("disc", [0, -.02, D], p*.27, .07, c2, axis="z", round=.1), *[]], repeat=lin(nx, 1, 1, p, 0, 0)), *(clip or [])]
    return grp(n, kids, mirror=mirror, **k)
def gable_roof(n, W, D, H, c, c2=None, ridge=.16, **k):
    """Tiled two-slope roof: W along the ridge (x), D half depth, H rise, eave level at `at`. Ridge of three stacked courses with end tiles."""
    at = k.pop("at", (0, 0, 0)); c2 = c2 or c
    return grp(n, [slope("Slopes", W, D, H, c, c2, **k), box("ridge_low", [0, H+ridge*.15, 0], [W, ridge*.9, ridge*1.5], c2, round=.05), box("ridge_mid", [0, H+ridge*.75, 0], [W+.02, ridge*.35, ridge*1.7], c, round=.1),
                   cyl("ridge_roll", [0, H+ridge*1.1, 0], ridge*.42, W+.06, c2, axis="x", round=.1),
                   grp("end_tile", [cyl("face", [W/2+.03, H+ridge*.75, 0], ridge*1.15, .10, c2, axis="x", round=.1), cyl("boss", [W/2+.09, H+ridge*.75, 0], ridge*.55, .06, c, axis="x", round=.4)], mirror="x")], at=at)
def hip_roof(n, A, B, H, c, c2=None, hip=.11, top=0, **k):
    """Tiled four-slope roof over a rectangle of half sizes A (x) >= B (z), rise H, eave level at `at`. A == B: a pyramid (pagoda tier).
    top > 0 cuts it flat at that fraction of B (a tier with a storey standing on it). Curved hip ridges with raised ends."""
    at = k.pop("at", (0, 0, 0)); c2 = c2 or c; e = A-B; S_ = 4*A; q = S_/math.sqrt(2); sag = k.pop("sag", None) or .07*math.hypot(B, H)
    wz = box("hip_clip", [0, 0, q-e], [S_, 40, S_], c, mode="intersect", rotate=[0, 45, 0]); wx = box("hip_clip", [0, 0, q], [S_, 40, S_], c, mode="intersect", rotate=[0, 45, 0])
    zc, yc, R = _arc(B, H, sag); r2 = math.sqrt(2)
    bar = lambda nm, up, w, col: grp(nm, [S("cylinder", "o", [0, yc, zc*r2], [2*(R+.02), w, 2*(R+.02)*r2], col, axis="x"), S("cylinder", "i", [0, yc, zc*r2], [2*(R-up), w+1, 2*(R-up)*r2], col, axis="x", mode="sub"),
                                          box("extent", [0, H/2, B*r2/2+.03], [1, H+4, B*r2+.06], col, mode="intersect")])
    hips = grp("Hips", [grp("hip", [bar("bar", hip, hip*1.1, c2), cyl("end", [0, hip*.9, B*r2+.02], hip*.85, .09, c2, axis="z", round=.1)], at=[e, 0, 0], rotate=[0, 45, 0])], mirror="xz")
    kids = [slope("Front_back", 2*A, B, H, c, c2, sag=sag, clip=[wz], **k), grp("Sides", [slope("side", 2*B, B, H, c, c2, sag=sag, clip=[wx], mirror=None, **k)], at=[0, 0, 0]), hips]
    kids[0] = grp("FB", [kids[0]]); side = kids[1]["children"][0]; side.pop("mirror", None)
    kids[1] = grp("Sides", [grp("turned", [side], at=[e, 0, 0], rotate=[0, 90, 0])], mirror="x")
    if top: kids += [box("flat_top", [0, H*(1-top)-10, 0], [40, 20, 40], c, mode="intersect")]
    elif e > .05: kids += [box("ridge_low", [0, H+hip*.3, 0], [2*e+.2, hip*1.6, hip*2], c2, round=.05), cyl("ridge_roll", [0, H+hip*1.2, 0], hip*.6, 2*e+.3, c2, axis="x", round=.1),
                          grp("end_tile", [cyl("face", [e+.14, H+hip*.8, 0], hip*1.4, .10, c2, axis="x", round=.1), cyl("boss", [e+.2, H+hip*.8, 0], hip*.7, .06, c, axis="x", round=.4)], mirror="x")]
    return grp(n, kids, at=at)
def rope(n, half, sag, r, c, tassels=0, **k):
    """Shimenawa: a sagging twisted straw rope from (-half, 0) to (half, 0): one tilted lobe repeated round a circle, clipped. Optional straw tassels."""
    R = half*half/(2*sag)+sag/2; m = round(2*math.pi*R/(r*.95)); yc = R-sag
    kids = [grp("Twist", [grp("strands", [ball("lobe", [0, 0, 0], [r*1.5, r*2.7, r*2.1], c, rotate=[0, 0, 38])], at=[0, yc, 0], repeat=rad(m, R, "z")),
                          box("clip", [0, -R, 0], [2*half, 2*R, 6*r], c, mode="intersect")])]
    for i in range(tassels):
        x = half*(-1+2*(i+1)/(tassels+1)); y = yc-math.sqrt(R*R-x*x)
        kids += [grp(f"tassel{i}", [lathe("straw", [0, -r*3.4, 0], [[r*1.15, -r*2.4], [r*.9, 0], [r*.45, r*1.7], [r*.5, r*2.4]], c), box("cuts", [0, -r*4.6, 0], [r*.12, r*2.6, r*.3], c, mode="sub", repeat=rad(8, r*1.05)), cyl("tie", [0, -r*1.9, 0], r*.7, r*.35, c, round=.4)], at=[x, y, 0])]
    return grp(n, kids, **k)


KANJI_STROKES = None
def brush_char(n, i, s, at, c="#383b36", d=.03, **k):
    """Brush character i (0 ten, 1 yama, 2 mizu, 3 kokoro) of height about s, flat strokes facing +z. mode="sub" carves it."""
    global KANJI_STROKES
    if KANJI_STROKES is None:
        import json, pathlib
        spec = json.load(open(pathlib.Path(__file__).parent.parent / "japanese/props/statues/stone_monument_sekihi/candidates/c07.json"))
        slab = [x for l in spec["layers"] for x in l["shapes"] if x["name"] == "Slab"][0]["children"]
        KANJI_STROKES = {x["name"]: x["children"] for x in slab if x["name"].startswith("char")}
    f = s/.31
    return grp(n, [{**x, "at": [x["at"][0]*f, x["at"][1]*f, 0], "size": [x["size"][0]*f, x["size"][1]*f, d], "color": c} for x in KANJI_STROKES[f"char{i}"]], at=at, **k)
