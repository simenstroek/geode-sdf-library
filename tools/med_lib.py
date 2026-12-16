"""Shared pieces for the Medieval hand designs: masonry, pointed arches, round walls, crenels."""
from render import ROOT
import json, math, subprocess, sys
from hand_batch4 import cube, rod, ball, layer
from hand_batch11 import around, around_point, ring
from render import GEODE, render

ROOT_M = ROOT / "medieval"
ST, ST2, ST3, DK = "#a39c8c", "#b7b09e", "#c9c2af", "#7f796c"
OAK, OAK2, OAK3 = "#6b4a2b", "#805b36", "#533820"


def spline(n, pts, c, **k):
    return {"name": n, "points": pts, "curvature": 1, "spline_behavior": "smooth", "color": c, **k}


def group(n, children, **k):
    return {"name": n, "at": k.pop("at", [0, 0, 0]), **k, "children": children}


def ashlar(n, x0, x1, y0, y1, z, c, step=0.4, block=0.9, depth=0.05):
    """Joint grooves on a flat face at depth z (cuts straddle the face)."""
    out, rows = [], int((y1 - y0) / step + 0.5)
    step = (y1 - y0) / rows
    for k in range(rows):
        if k:
            out.append(cube(f"{n}bed{k}", [(x0 + x1) / 2, round(y0 + k * step, 3), z], [x1 - x0 + 0.02, 0.028, depth], c, mode="sub", round=0))
        x, j = x0 + (block / 2 if k % 2 else block), 0
        while x < x1 - 0.12:
            out.append(cube(f"{n}hd{k}_{j}", [round(x, 3), round(y0 + (k + 0.5) * step, 3), z], [0.028, round(step, 3), depth], c, mode="sub", round=0))
            x, j = x + block, j + 1
    return out


def round_courses(n, r, y0, y1, c, step=0.4, per=14):
    """Bed and staggered head joints around a drum of radius r."""
    out, rows = [], int((y1 - y0) / step + 0.5)
    step = (y1 - y0) / rows
    for k in range(rows):
        if k:
            y = y0 + k * step
            out.append(ring(f"{n}bed{k}", y - 0.015, y + 0.015, r + 0.25, r - 0.035, c, mode="sub"))
        for i, a, p in around(per, r, round(y0 + (k + 0.5) * step, 3)):
            a2 = a + (180 / per if k % 2 else 0)
            out.append(cube(f"{n}hd{k}_{i}", around_point(r, a2, p[1]), [0.03, round(step, 3), 0.08], c, rotate=[0, a2, 0], mode="sub", round=0))
    return out


def pointed_void(n, x, base, spring, w, z0, z1, c, mode="sub"):
    """A pointed (equilateral) arched prism of half-width w, running from z0 to z1."""
    lancet = group(n + "a", [rod(n + "l", [x - w, spring, z0], [x - w, spring, z1], 2 * w, c),
                             rod(n + "r", [x + w, spring, z0], [x + w, spring, z1], 2 * w, c, mode="intersect"),
                             cube(n + "h", [x, spring + w, (z0 + z1) / 2], [2 * w, 2 * w, abs(z1 - z0) + 0.2], c, mode="intersect", round=0)])
    jamb = cube(n + "j", [x, (base + spring) / 2 + 0.005, (z0 + z1) / 2], [2 * w, spring - base + 0.01, abs(z1 - z0)], c, round=0)
    return group(n, [jamb, lancet], mode=mode)


def pointed_ring(n, x, spring, w, width, z, depth, c, joints=6):
    """Voussoir ring over a pointed void of half-width w, with radial joints."""
    z0, z1 = z - depth / 2, z + depth / 2
    kids = [rod(n + "l", [x - w, spring, z0], [x - w, spring, z1], 2 * w + width, c),
            rod(n + "r", [x + w, spring, z0], [x + w, spring, z1], 2 * w + width, c, mode="intersect"),
            cube(n + "h", [x, spring + 1.5 * (w + width), z], [4 * (w + width), 3 * (w + width), depth + 0.2], c, mode="intersect", round=0),
            pointed_void(n + "v", x, spring - 1, spring, w, z0 - 0.2, z1 + 0.2, c)]
    m = 2 * w + width / 2
    for side in (-1, 1):
        for i in range(joints + 1):
            a = math.radians(60 * i / joints)
            px = x + side * (w - m * math.cos(a)) * -1 if False else x - side * w + side * m * math.cos(a)
            kids.append(cube(f"{n}j{int(side > 0)}{i}", [round(px, 4), round(spring + m * math.sin(a), 4), z], [width + 0.16, 0.03, depth + 0.3], c,
                             rotate=[0, 0, round(side * math.degrees(a), 3)], mode="sub", round=0))
    return group(n, kids)


def parapet(n, r, y0, h, thick, c, gaps=10):
    """Crenellated parapet ring of outer radius r."""
    kids = [rod(n + "o", [0, y0, 0], [0, y0 + h, 0], r, c, round=0.02), rod(n + "i", [0, y0 - 1, 0], [0, y0 + h + 1, 0], r - thick, c, mode="sub")]
    for i, a, p in around(gaps, r - thick / 2, y0 + h):
        kids.append(cube(f"{n}g{i}", p, [2 * math.pi * r / gaps * 0.45, h * 0.95, thick * 3], c, rotate=[0, a, 0], mode="sub", round=0.02))
    return group(n, kids)


def run(types):
    for t, f in types.items():
        if len(sys.argv) > 1 and t.split("/")[-1] not in sys.argv[1:]:
            continue
        d = ROOT_M / t
        spec, sdf = d / "candidates" / "c11.json", d / "build" / "c11.sdf"
        sdf.parent.mkdir(exist_ok=True)
        json.dump(f(), open(spec, "w"), indent=1)
        b = subprocess.run([str(GEODE), "--build", str(spec), str(sdf)], capture_output=True, text=True)
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        print(t, b.returncode, (b.stderr or "")[:400], (v.stdout + v.stderr)[-400:])
        if b.returncode == 0:
            render(sdf, d / "img")
