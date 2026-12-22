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
