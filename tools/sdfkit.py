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
