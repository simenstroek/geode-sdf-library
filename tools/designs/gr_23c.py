"""Grow sheet 23, rows 5-6: trucks, police, army and horse-drawn vehicles (real size, front +z). python tools/designs/gr_23c.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

BIG = 9.0
DK, BLK, CHR, TYRE, GLS, RED, AMB, LENS = "#2a2c30", "#17181b", "#c9ced3", "#2b2b2f", "#33424e", "#c0322c", "#e8952f", "#e8eef2"
def hexa(c, f): return "#" + "".join(f"{min(255, int(int(c[i:i+2], 16)*f)):02x}" for i in (1, 3, 5))


# ------------------------------------------------------------------ cutting planes
def side(n, pts, c, g=0, soft=0, **k):
    """Convex side outline [(z, y)] as half spaces running right across the car; g moves every face out, soft rounds the edges."""
    cz = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
    kids = [box("stock", [0, cy, cz], [BIG, BIG, BIG], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy)
        nz, ny = dy/l, -dz/l
        if nz*((a[0]+b[0])/2-cz)+ny*((a[1]+b[1])/2-cy) < 0: nz, ny = -nz, -ny
        o = BIG/2-g
        kids.append(box(f"e{i}", P(0, (a[1]+b[1])/2-ny*o, (a[0]+b[0])/2-nz*o), [BIG, BIG, BIG], c, rotate=[round(math.degrees(math.atan2(nz, ny)), 3), 0, 0], mode="intersect", blend=soft))
    return grp(n, kids, **k)
def plan(pts, c, g=0, soft=0):
    """Intersect planes for the plan outline: [(z, half width)] from nose to tail."""
    out = []
    zs = [p[0] for p in pts]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dz, dx = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dx)
        nx, nz = -dz/l, dx/l
        if nx < 0: nx, nz = -nx, -nz
        mz, mx = (a[0]+b[0])/2, (a[1]+b[1])/2; o = BIG/2-g
        for s in (1, -1):
            th = math.degrees(math.atan2(-nz, s*nx))
            out.append(box(f"p{i}{'r' if s > 0 else 'l'}", P(s*(mx-nx*o), .8, mz-nz*o), [BIG, BIG, BIG], c, rotate=[0, round(th, 3), 0], mode="intersect", blend=soft))
    out.append(box("ends", P(0, .8, (max(zs)+min(zs))/2), P(BIG, BIG, max(zs)-min(zs)+2*g), c, mode="intersect", blend=soft))
    return out
def tumble(y0, w0, y1, w1, c, g=0, soft=0):
    """Intersect planes for the leaning sides of a cabin: half width w0 at height y0, w1 at y1."""
    dx, dy = w1-w0, y1-y0; l = math.hypot(dx, dy); nx, ny = dy/l, -dx/l; o = BIG/2-g
    return [box(f"t{'r' if s > 0 else 'l'}", P(s*((w0+w1)/2-nx*o), (y0+y1)/2-ny*o, 0), [BIG, BIG, BIG], c, rotate=[0, 0, round(math.degrees(math.atan2(ny, s*nx)), 3)], mode="intersect", blend=soft) for s in (1, -1)]
def slab(n, a, b, w, c, t=.16, **k):
    """Box lying on the side-view line a-b (z, y), w wide: windscreens and rear windows."""
    dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy); nz, ny = dy/l, -dz/l
    if ny < 0: nz, ny = -nz, -ny
    return box(n, P(0, (a[1]+b[1])/2, (a[0]+b[0])/2), P(w, t, l), c, rotate=[round(math.degrees(math.atan2(nz, ny)), 3), 0, 0], round=min(.6, .1/min(w, l)), **k)
def xz(n, x, y, z, sx, sy, sz, c, r=.02, **k):
    return box(n, P(x, y, z), P(sx, sy, sz), c, round=round(min(1, 2*r/min(sx, sy, sz)), 3), **k)
def inter(shapes, n="only"):
    return grp(n, shapes, mode="intersect")


def clamp(pts, hw, c, g=0):
    """Exact bounds of an outline, so that the size is measured right and the build stays quick."""
    zz, yy = [p[0] for p in pts], [p[1] for p in pts]
    return bx("bounds", -hw-g, hw+g, min(yy)-g, max(yy)+g, min(zz)-g, max(zz)+g, c, mode="intersect", round=0)


# ------------------------------------------------------------------ wheels
def wheel(i, x, z, R, w, rim="#c9ccd1", kind="alloy", rr=.66, metal="aluminium", band=None, face=DK):
    s = 1 if x > 0 else -1; at = [x, R, z]
    tyre = [lathe("tyre", P(*at), [P(R*.74, -w/2), P(R*.93, -w*.47), P(R, -w*.30), P(R, w*.30), P(R*.93, w*.47), P(R*.74, w/2)], TYRE, axis="x"),
            cyl("bore", P(*at), R*rr, w+.1, BLK, axis="x", mode="sub"),
            cyl("groove", P(*at), R*1.2, w*.07, BLK, axis="x", mode="seam", blend=R*.04)]
    if band: tyre.append(grp("wall", [cyl("o", P(x+s*w*.49, R, z), R*(rr+.15), .024, band, axis="x"), cyl("i", P(x+s*w*.49, R, z), R*rr, .1, band, axis="x", mode="sub")]))
    ri = R*rr+.006
    m = [cyl("barrel", P(x-s*w*.06, R, z), ri, w*.72, rim, axis="x", round=.08), cyl("dish", P(x+s*w*.36, R, z), ri*.84, w*.42, face, axis="x", mode="sub")]
    fx = x+s*w*.22
    if kind == "alloy": m += [box(f"spoke{j}", P(fx, R, z), P(w*.14, ri*1.8, ri*.17), rim, rotate=[j*36+9, 0, 0]) for j in range(5)]
    elif kind == "star": m += [box(f"spoke{j}", P(fx, R, z), P(w*.14, ri*1.8, ri*.36), rim, rotate=[j*60, 0, 0]) for j in range(3)]
    elif kind == "aero": m += [cyl("cover", P(fx, R, z), ri*.86, w*.12, rim, axis="x")] + [box(f"slot{j}", P(fx+s*w*.07, R, z), P(w*.1, ri*1.4, ri*.16), face, rotate=[j*60+15, 0, 0], mode="sub") for j in range(3)]
    elif kind == "cap": m += [ball("cap", P(x+s*w*.17, R, z), P(w*.42, ri*1.2, ri*1.2), rim)]
    elif kind == "wood":
        m = [grp("felloe", [cyl("o", P(*at), ri, w*.8, rim, axis="x"), cyl("i", P(*at), ri*.84, w+.1, rim, axis="x", mode="sub")])]
        m += [rod(f"spoke{j}", (x, R-ri*.9*cs(j*30), z-ri*.9*sn(j*30)), (x, R+ri*.9*cs(j*30), z+ri*.9*sn(j*30)), .02, rim) for j in range(6)]
        m.append(cyl("boss", P(*at), ri*.2, w*1.1, "#c9a23a", axis="x", round=.3))
    if kind != "wood": m.append(cyl("hub", P(x+s*w*.27, R, z), ri*.2, w*.2, rim, axis="x", round=.4))
    rn, mn = f"Rubber_wheel_{i}", f"{metal.capitalize()}_wheel_{i}"
    fin = "painted" if metal in ("lumber", "steel") else None
    return [layer(rn, "rubber", tyre), layer(mn, metal, m, finish=fin)], {f"wheel_{i}": part([rn, mn], "spin", at, [1, 0, 0])}
def wheels(spots, **k):
    """spots: (x, z, R, w) for the positive side, each mirrored."""
    ls, parts = [], {}; i = 0
    for x, z, R, w in spots:
        for s in (1, -1):
            i += 1; a, p = wheel(i, s*x, z, R, w, **k); ls += a; parts.update(p)
    return ls, parts


# ------------------------------------------------------------------ the closed body
class Car:
    def __init__(s, paint, lower, lplan, cab=None, roofw=None, cplan=None, soft=.10, csoft=.08, arches=(), side_win=(), screens=(), blend=.03):
        s.paint, s.lower, s.lplan, s.cab, s.roofw, s.soft, s.csoft, s.arches, s.side_win, s.screens, s.blend = paint, lower, lplan, cab, roofw, soft, csoft, arches, side_win, screens, blend
        s.cplan = cplan
        s.cuts = []   # extra cutters of the paint
    def low(s, g=0, c=None):
        c = c or s.paint
        kids = [side("profile", s.lower, c, g, s.soft)] + plan(s.lplan, c, g, s.soft) + [clamp(s.lower, max(w for _, w in s.lplan), c, g)]
        return grp("lower", kids)
    def top(s, g=0, c=None):
        c = c or s.paint; y0, w0, y1, w1 = s.roofw
        kids = [side("profile", s.cab, c, g, s.csoft)] + tumble(y0, w0, y1, w1, c, g, s.csoft)
        if s.cplan: kids += plan(s.cplan, c, g, s.csoft)
        kids.append(clamp(s.cab, max(w0, w1)+.03, c, g))
        return grp("cabin", kids)
    def windows(s, c, grow=0, **k):
        out = [side(f"w{i}", w, c, grow, .012) for i, w in enumerate(s.side_win)]
        out += [slab(f"s{i}", a, b, w+2*grow, c) for i, (a, b, w) in enumerate(s.screens)]
        return grp("panes", out, **k)
    def arch(s, c=DK, extra=0):
        return [cyl(f"arch{i}", P(0, y, z), r+extra, 5, c, axis="x", mode="sub") for i, (z, y, r) in enumerate(s.arches)]
    def body(s, g=0, c=None, win=True, cuts=True, n="body"):
        c = c or s.paint; kids = [s.low(g, c)]
        if s.cab:
            t = s.top(g, c); t["blend"] = s.blend
            if win: t = grp("cabin_cut", [t, s.windows(hexa(s.paint, .55), mode="sub")], blend=s.blend)
            kids.append(t)
        kids += s.arch()
        if cuts: kids += s.cuts
        return grp(n, kids)
    def skin(s, n, c, region, g=.006, win=False):
        """A piece of the body's own surface, standing g proud, inside the region."""
        b = s.body(g, c, win=win, n="skin"); r = grp("region", region, mode="intersect")
        return grp(n, [b, r])
    def glass(s, c=GLS):
        return grp("glass", [s.top(-.022, c), s.windows(c, .006, mode="intersect")])
    def doors(s, outline, hw, pivot_z, name="Steel"):
        """Front doors as parts: returns (body shapes, glass shapes, layers, parts)."""
        def reg(g, c, sx, **k):
            zz, yy = [p[0] for p in outline], [p[1] for p in outline]
            return grp("region", [side("o", outline, c, g, .02), bx("half", min(sx*(hw-.13), sx*2), max(sx*(hw-.13), sx*2), 0, 3, min(zz)-.1, max(zz)+.1, c, mode="intersect")], **k)
        gap = hexa(s.paint, .45)
        body = grp("shell", [s.body(), reg(0, gap, 1, mode="sub"), reg(0, gap, -1, mode="sub")])
        gl = grp("panes", [s.glass(), reg(0, BLK, 1, mode="sub"), reg(0, BLK, -1, mode="sub")])
        ls, parts = [], {}
        for sx, t in ((1, "l"), (-1, "r")):
            door = grp("door", [s.body(), reg(-.007, gap, sx, mode="intersect")])
            pane = grp("pane", [s.glass(), reg(-.007, GLS, sx, mode="intersect")])
            z = pivot_z; y = (min(p[1] for p in outline)+max(p[1] for p in outline))/2
            ys = y
            hx = sx*(hw+.012); hz = min(p[0] for p in outline)+.16
            handle = rod("handle", (hx-sx*.015, s.hy, hz), (hx-sx*.015, s.hy, hz+.14), .022, CHR, round_=1)
            ls += [layer(f"Steel_door_{t}", "steel", [door, handle], rough=.28, metal=.3, finish="painted", hollow=True), layer(f"Clear_glass_door_{t}", "clear_glass", [pane])]
            parts[f"door_{t}"] = part([f"Steel_door_{t}", f"Clear_glass_door_{t}"], "hinge", [sx*(hw-.05), ys, z], [0, sx, 0])
        return [body], [gl], ls, parts


def paint_layer(shapes, n="Steel", hollow=True): return layer(n, "steel", shapes, rough=.28, metal=.3, finish="painted", hollow=hollow)
def mirrors(c, x, y, z, stalk=DK):
    return [grp("mirror", [rod("stalk", (x-.14, y-.04, z), (x+.05, y, z), .022, stalk), xz("cap", x+.09, y+.02, z, .17, .12, .10, c, .045)], mirror="x")]
def chassis(hw, y0, y1, z0, z1): return bx("chassis", -hw, hw, y0, y1, z0, z1, DK, round=.1)
def pack(layers, wl, wp, extra=None, more=None):
    return layers+wl, {"parts": {**wp, **(extra or {})}, "setting": ["road"], **(more or {})}
def closed(s, hw_door, door, R, tw, spots, trim, lamps, steel=(), rim="#c9ccd1", kind="alloy", pivot=None, metal="aluminium", band=None, rubber=(), glass_extra=(), extra_layers=(), hy=None):
    s.hy = hy or max(p[1] for p in door)*.55+.02 if door else 0
    if hy: s.hy = hy
    if door:
        body, gl, dl, dp = s.doors(door, hw_door, pivot if pivot is not None else max(p[0] for p in door))
    else: body, gl, dl, dp = [s.body()], [s.glass()], [], {}
    wl, wp = wheels(spots, rim=rim, kind=kind, metal=metal, band=band)
    ls = [paint_layer(body+list(steel)), layer("Clear_glass", "clear_glass", gl+list(glass_extra)), layer("Plastic_trim", "plastic", list(trim), rough=.5), layer("Plastic_lamps", "plastic", list(lamps), rough=.15), *dl]
    if rubber: ls.append(layer("Rubber_trim", "rubber", list(rubber)))
    ls += list(extra_layers)
    return ls+wl, {"parts": {**wp, **dp}, "setting": ["road"]}
def region(x0, x1, y0, y1, z0, z1, c, r=.02, **k):
    return xz("r", (x0+x1)/2, (y0+y1)/2, (z0+z1)/2, x1-x0, y1-y0, z1-z0, c, r, **k)
def pair(x0, x1, y0, y1, z0, z1, c, r=.02, rotate=None):
    """Two mirrored region boxes."""
    b = xz("r", (x0+x1)/2, (y0+y1)/2, (z0+z1)/2, x1-x0, y1-y0, z1-z0, c, r)
    if rotate: b["rotate"] = rotate
    return grp("pair", [b], mirror="x")
def seam(outline, paint, d=.012):
    return side("seam", outline, hexa(paint, .55), 0, 0, mode="seam", blend=d)




# ------------------------------------------------------------------ helpers for trucks and wagons
def hull(n, outline, hw, c, soft=.04, **k):
    """Convex side outline [(z, y)], 2*hw wide, edges rounded."""
    zz, yy = [p[0] for p in outline], [p[1] for p in outline]
    return grp(n, [side("o", outline, c, 0, soft), xz("w", 0, (min(yy)+max(yy))/2, (min(zz)+max(zz))/2, 2*hw, max(yy)-min(yy)+.001, max(zz)-min(zz)+.001, c, soft, mode="intersect")], **k)
def arch(z, y, r, c=DK): return cyl("arch", [0, y, z], r, 6, c, axis="x", mode="sub")
def fender(z, y, ri, ro, x0, x1, c, low=0.0, front=9, **k):
    """Half ring over a wheel, on both sides."""
    return grp("fender", [grp("one", [cyl("o", P((x0+x1)/2, y, z), ro, x1-x0, c, axis="x", round=.12), cyl("i", P((x0+x1)/2, y, z), ri, 2, c, axis="x", mode="sub"),
                                     bx("keep", x0-.1, x1+.1, y+low, y+ro+.1, z-ro-.1, z+min(front, ro+.1), c, mode="intersect")])], mirror="x", **k)
def sidewin(z0, z1, y0, y1, hw, c):
    """A window in a flat side, both sides: (pocket for the paint, glass)."""
    return (grp("pk", [bx("p", hw-.04, hw+.1, y0, y1, z0, z1, DK, round=.08)], mirror="x", mode="sub"),
            grp("gl", [bx("g", hw-.05, hw-.014, y0-.004, y1+.004, z0-.004, z1+.004, GLS)], mirror="x"))
def facewin(x0, x1, y0, y1, z, front=1, mirror=None):
    """A window in a front (front=1) or back (-1) face at z."""
    a = grp("pk", [bx("p", x0, x1, y0, y1, *sorted((z-.04*front, z+.1*front)), DK, round=.08)], mode="sub")
    g = grp("gl", [bx("g", x0-.004, x1+.004, y0-.004, y1+.004, *sorted((z-.05*front, z-.014*front)), GLS)])
    if mirror: a["mirror"] = g["mirror"] = "x"
    return a, g
def screen(a, b, w, t=.06):
    """Raked windscreen along the side line a-b of a face: (pocket, glass)."""
    dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy); nz, ny = dy/l, -dz/l
    if nz < 0: nz, ny = -nz, -ny
    cut = slab("sc", a, b, w, DK, t=.08); cut["mode"] = "sub"
    off = lambda p: (p[0]-nz*.026, p[1]-ny*.026)
    return cut, slab("gl", off(a), off(b), w+.008, GLS, t=.036)
def doors(paint, hw, z0, z1, y0, y1, win, hinge_z=None, metal="steel"):
    """Front doors set in a flat side: (pockets, layers, parts). win = (z0, z1, y0, y1) or None."""
    cut = grp("doorway", [bx("p", hw-.05, hw+.1, y0, y1, z0, z1, hexa(paint, .5), round=.03)], mirror="x", mode="sub")
    ls, parts = [], {}
    for s, t in ((1, "l"), (-1, "r")):
        X = lambda a, b: sorted((s*a, s*b))
        d = [bx("leaf", *X(hw-.045, hw+.008), y0+.018, y1-.018, z0+.018, z1-.018, paint, round=.03),
             bx("handle", *X(hw, hw+.035), y0+(y1-y0)*.40, y0+(y1-y0)*.40+.05, z0+.08, z0+.24, DK, round=.4)]
        gl = None
        if win:
            a, b, c, e = win
            d.insert(1, bx("hole", *X(hw-.03, hw+.1), c, e, a, b, DK, mode="sub", round=.06))
            gl = layer(f"Clear_glass_door_{t}", "clear_glass", [bx("pane", *X(hw-.044, hw-.006), c-.004, e+.004, a-.004, b+.004, GLS)])
        ls.append(layer(f"Steel_door_{t}", "steel", d, rough=.3, metal=.3, finish="painted", hollow=True))
        if gl: ls.append(gl)
        parts[f"door_{t}"] = part([f"Steel_door_{t}"]+([f"Clear_glass_door_{t}"] if gl else []), "hinge", [s*hw, (y0+y1)/2, z1 if hinge_z is None else hinge_z], [0, s, 0])
    return cut, ls, parts
def road(spots, **k):
    k.setdefault("rim", "#8d9298"); return wheels(spots, **k)
def woodwheels(spots, wood="#9a5f34", iron="#3f3c3a", t=.045):
    """spots: (x, z, R) for the positive side: felloe, iron tyre, spokes and hub."""
    ls, parts = [], {}; i = 0
    for x, z, R in spots:
        for s in (1, -1):
            i += 1; at = P(s*x, R, z)
            ringx = lambda n, ro, ri, w, c: grp(n, [cyl("o", at, ro, w, c, axis="x"), cyl("i", at, ri, w+.1, c, axis="x", mode="sub")])
            wd = [ringx("felloe", R-.02, R-.085, t*1.3, wood)]+[box(f"spoke{j}", at, P(t*.8, 2*(R-.06), t*.75), wood, rotate=[j*30+15, 0, 0], round=.4) for j in range(6)]
            wd += [cyl("hub", at, R*.15, t*3.6, wood, axis="x", round=.3), cyl("cap", P(s*(x+t*1.9), R, z), R*.07, t*.8, iron, axis="x", round=.3)]
            ls += [layer(f"Wood_wheel_{i}", "lumber", wd), layer(f"Iron_wheel_{i}", "iron", [ringx("tyre", R, R-.03, t*1.45, iron)])]
            parts[f"wheel_{i}"] = part([f"Wood_wheel_{i}", f"Iron_wheel_{i}"], "spin", at, [1, 0, 0])
    return ls, parts
def steel(shapes, n="Steel", hollow=True): return paint_layer(shapes, n, hollow)
def trim(shapes, n="Plastic_trim"): return layer(n, "plastic", shapes, rough=.5)
def lamps_(shapes, n="Plastic_lamps"): return layer(n, "plastic", shapes, rough=.15)
def glass_(shapes): return layer("Clear_glass", "clear_glass", shapes)
def done(about, layers, parts, **more): return about, layers, {"parts": parts, "setting": ["road"], **more}
def head(x, y, z, r, c=LENS): return grp("head", [cyl("h", [x, y, z], r, .08, c, axis="z", round=.35)], mirror="x")
def lbox(n, x, y, z, sx, sy, sz, c, r=.02): return grp(n, [xz("b", x, y, z, sx, sy, sz, c, r)], mirror="x")


def rsec(n, y, w, h, rr, z, ln, c, **k):
    """Rounded rectangle (w x h, corner radius rr) drawn out along z: canvas tilts and folding hoods."""
    return grp(n, [bx("wide", -w/2, w/2, y-h/2+rr, y+h/2-rr, z-ln/2, z+ln/2, c), bx("tall", -w/2+rr, w/2-rr, y-h/2, y+h/2, z-ln/2, z+ln/2, c),
                   *[cyl(f"c{i}", P(sx*(w/2-rr), y+sy*(h/2-rr), z), rr, ln, c, axis="z") for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]], **k)


# ================================================================== mail truck
@piece("mail_truck")
def mail_truck():
    # 4.5 x 2.0 x 2.45 m: short snub nose, raked screen, tall square cargo box, red and blue stripe
    W, BL, R_ = "#eef0ee", "#2751a8", "#c6322d"; R = .36; F, B = 1.45, -1.40
    cab = hull("cab", [(1.80, .55), (1.42, 2.14), (1.2, 2.22), (.6, 2.22), (.6, .55)], .96, W, .07)
    nose = hull("nose", [(2.28, .52), (2.28, 1.02), (2.12, 1.14), (1.45, 1.28), (1.2, 1.28), (1.2, .52)], .93, W, .09)
    box_ = hull("cargo", [(.75, .55), (.75, 2.42), (-2.22, 2.42), (-2.22, .55)], 1.0, W, .07)
    sc, sg = screen((1.80, 1.36), (1.47, 2.06), 1.64)
    wf, wg = sidewin(1.02, 1.38, 1.32, 2.02, .96, W)
    dc, dl, dp = doors(W, 1.0, -.02, .72, .62, 2.12, (.08, .62, 1.38, 2.02), hinge_z=.72)
    body = grp("body", [box_, cab, nose, arch(F, R, .45), arch(B, R, .45), sc, wf, dc,
                        bx("grille", -.48, .48, .72, 1.02, 2.2, 2.4, DK, mode="sub", round=.1),
                        grp("rear_door", [bx("s", -.75, .75, .7, 2.2, -2.3, -2.19, BL)], mode="seam", blend=.02)])
    stripe = [grp("red", [bx("r", .996, 1.006, 1.12, 1.21, -2.18, -.05, R_)], mirror="x"), grp("red2", [bx("r", .957, .967, 1.12, 1.21, .80, 1.2, R_)], mirror="x")]
    blue = [grp("blue", [bx("b", .996, 1.008, .99, 1.09, -2.18, -.05, BL), bx("sign", .996, 1.008, 1.45, 2.05, -1.55, -.75, BL)], mirror="x"),
            grp("blue2", [bx("b", .957, .969, .99, 1.09, .80, 1.2, BL)], mirror="x")]
    env = [grp("envelope", [bx("e", 1.004, 1.018, 1.58, 1.92, -1.40, -.90, W), rod("v1", (1.018, 1.90, -1.39), (1.018, 1.73, -1.15), .012, BL), rod("v2", (1.018, 1.73, -1.15), (1.018, 1.90, -.91), .012, BL)], mirror="x")]
    tr = [xz("bumper_f", 0, .55, 2.30, 2.06, .20, .22, DK, .05), xz("bumper_r", 0, .55, -2.27, 2.0, .18, .2, DK, .05), chassis(.6, .36, .6, -2.1, 2.1),
          xz("slat", 0, .87, 2.205, .94, .03, .03, "#9aa0a6", .01, repeat=lin(1, 3, 1, 0, .085, 0))]
    tr += [grp("mirror", [rod("s", (.9, 1.75, 1.6), (1.12, 1.75, 1.72), .024, DK), rod("s2", (.93, 1.35, 1.75), (1.12, 1.42, 1.72), .024, DK), xz("m", 1.14, 1.60, 1.73, .09, .38, .12, DK, .035)], mirror="x")]
    lm = [head(.70, .93, 2.27, .09), lbox("blink", .70, .73, 2.27, .2, .1, .07, AMB), lbox("tail", .86, .95, -2.23, .12, .3, .05, RED), lbox("top", .5, 2.34, 1.22, .14, .08, .06, AMB)]
    w, wp = road([(.86, F, R, .24), (.86, B, R, .26)], kind="cap")
    return done("White mail truck 4.5 m: snub nose, big raked windscreen, tall square cargo box with red and blue stripes and an envelope sign; cab doors open",
                [steel([body]), steel(stripe, "Steel_red"), steel(blue+env, "Steel_blue"), glass_([sg, wg]), trim(tr), lamps_(lm), *dl, *w], {**wp, **dp})


# ================================================================== milk truck
@piece("milk_truck")
def milk_truck():
    # 4.6 x 2.0 x 2.5 m: old round delivery van, narrow rounded bonnet, swelling fenders, cream over tan
    CR, TN, CH = "#f1e9d2", "#d9bd7e", CHR; R = .38; F, B = 1.62, -1.38
    def whole(c):
        van = hull("van", [(1.05, .62), (1.05, 2.0), (.82, 2.44), (.3, 2.52), (-1.9, 2.5), (-2.2, 2.3), (-2.25, .62)], .98, c, .24)
        bonnet = hull("bonnet", [(2.22, .62), (2.20, 1.12), (1.95, 1.34), (1.0, 1.52), (.8, 1.52), (.8, .62)], .50, c, .25, blend=.04)
        return [van, bonnet, arch(F, R, .46), arch(B, R, .46)]
    cuts = [facewin(.04, .76, 1.60, 2.10, 1.05, mirror=True), sidewin(.42, .86, 1.52, 2.10, .98, CR), sidewin(-.20, .06, 1.45, 2.10, .98, CR), sidewin(.12, .36, 1.45, 2.10, .98, CR)]
    groove = grp("doorline", [bx("a", .9, 1.1, .7, 2.28, -.26, -.25, DK), bx("b", .9, 1.1, .7, 2.28, .085, .095, DK), bx("c", .9, 1.1, .7, 2.28, .385, .395, DK)], mode="seam", blend=.014, mirror="x")
    top = grp("upper", [*whole(CR), bx("clip", -2, 2, 1.36, 4, -3, 3, CR, mode="intersect"), *[c[0] for c in cuts], groove])
    low = grp("lower", [*whole(TN), bx("clip", -2, 2, 0, 1.36, -3, 3, TN, mode="intersect"), groove])
    fend = [fender(F, R, .45, .62, .46, 1.0, TN, low=-.02), fender(B, R, .45, .58, .9, 1.02, TN)]
    run_ = [lbox("board", .82, .46, .12, .34, .08, 2.0, TN, .03)]
    ch = [grp("grille", [rod("bar", (0, .70, 2.235), (0, 1.14, 2.21), .022, CH, repeat=lin(5, 1, 1, .12, 0, 0))]),
          bent("bumper", [(1.0, .50, 2.12), (.7, .50, 2.36), (-.7, .50, 2.36), (-1.0, .50, 2.12)], .055, CH, f=.2), rod("irons", (.5, .50, 2.36), (.4, .62, 1.9), .03, DK, mirror="x"),
          rod("bumper_r", (-.9, .66, -2.23), (.9, .66, -2.23), .055, CH, round_=1), rod("mid", (0, 1.62, 1.05), (0, 2.08, 1.05), .018, CH),
          grp("mirror", [rod("s", (.94, 1.6, 1.0), (1.14, 1.78, 1.1), .022, CH), ball("m", [1.15, 1.82, 1.11], [.09, .18, .14], CH)], mirror="x")]
    belt = [grp("belt", [bx("b", .978, .992, 1.34, 1.39, -2.0, .8, "#c9a86a")], mirror="x")]
    lm = [grp("eye", [ball("housing", [.66, 1.02, 2.0], [.26, .26, .28], TN)], mirror="x")]
    lens = [head(.66, 1.02, 2.13, .09), lbox("tail", .78, .95, -2.25, .10, .18, .06, RED)]
    tr = [chassis(.55, .38, .7, -2.1, 2.0), rod("axle", (-.85, R, F), (.85, R, F), .05, DK), rod("axle2", (-.85, R, B), (.85, R, B), .05, DK)]
    w, wp = road([(.84, F, R, .22), (.84, B, R, .24)], kind="cap", rim=CR, band="#e9dfc4")
    return done("Old milk truck 4.6 m: rounded cream body over a tan lower half, narrow rounded bonnet with chrome grille bars, swelling fenders, running boards, split windscreen",
                [steel([top]), steel([low, *fend, *run_, *lm, *belt], "Steel_tan"), glass_([c[1] for c in cuts]), layer("Aluminium_chrome", "aluminium", ch, rough=.2, metal=.9), trim(tr), lamps_(lens), *w], wp)


# ================================================================== armored truck
@piece("armored_truck")
def armored_truck():
    # 6.9 x 2.45 x 3.0 m: truck bonnet, upright armoured cab and strongbox, tiny windows, roof vents
    G = "#6a7486"; D = "#4b5360"; R = .55; F, B = 2.35, -2.05
    nose = hull("nose", [(3.32, .9), (3.30, 1.60), (3.0, 1.80), (1.95, 1.98), (1.7, 1.98), (1.7, .9)], .80, G, .10)
    cab = hull("cab", [(2.05, .85), (2.05, 1.95), (1.82, 2.76), (.55, 2.78), (.55, .85)], 1.12, G, .06)
    strong = hull("strong", [(.62, .85), (.62, 3.0), (-3.35, 3.0), (-3.35, .85)], 1.22, G, .07)
    sc, sg = screen((2.02, 2.05), (1.85, 2.66), .92); 
    sc = grp("two", [sc], mode="sub"); sg = grp("two", [sg])
    for q, x in ((sc, .5), (sg, .5)):
        q["at"] = [x, 0, 0]; q["mirror"] = "x"
    ports = [sidewin(-1.05, -.65, 2.15, 2.50, 1.22, G), sidewin(-2.85, -2.45, 2.15, 2.50, 1.22, G)]
    bw = facewin(-.45, -.1, 2.1, 2.45, -3.35, -1, mirror=True)
    dc, dl, dp = doors(G, 1.12, .66, 1.70, 1.0, 2.64, (.82, 1.55, 2.02, 2.46), hinge_z=1.70)
    body = grp("body", [strong, cab, nose, arch(F, R, .68), arch(B, R, .68), sc, *[p[0] for p in ports], bw[0], dc,
                        grp("lines", [bx("a", 1.1, 1.3, 1.0, 2.8, -.12, -.10, D), bx("b", 1.1, 1.3, 1.0, 2.8, -1.75, -1.73, D), bx("c", 1.1, 1.3, 1.72, 1.74, -3.3, .5, D)], mode="seam", blend=.02, mirror="x"),
                        grp("rear", [bx("m", -.008, .008, .9, 2.85, -3.45, -3.3, D)], mode="seam", blend=.02)])
    plates = [grp("vents", [cyl("v", [0, 3.02, -.6], .34, .08, G, round=.2), cyl("v2", [0, 3.02, -2.1], .34, .08, G, round=.2)]),
              fender(F, R, .66, .80, .72, 1.18, D, low=.05)]
    tr = [xz("bumper", 0, .82, 3.36, 2.36, .34, .28, D, .06), xz("bumper_r", 0, .8, -3.42, 2.3, .24, .2, D, .05), chassis(.7, .55, 1.0, -3.2, 3.2),
          lbox("step", 1.12, .62, 1.15, .28, .10, 1.0, D, .03), lbox("tank", 1.04, .82, -.3, .36, .46, 1.0, "#8a9099", .05),
          xz("grille", 0, 1.33, 3.31, 1.14, .58, .08, DK, .02), xz("slat", 0, 1.33, 3.355, 1.1, .045, .04, "#7b8390", .01, repeat=lin(1, 5, 1, 0, .11, 0)),
          grp("mirror", [rod("s", (1.08, 2.45, 2.0), (1.34, 2.45, 2.12), .035, D), rod("s2", (1.08, 1.85, 2.05), (1.34, 1.95, 2.12), .035, D), xz("m", 1.36, 2.2, 2.12, .10, .6, .18, DK, .04)], mirror="x")]
    lm = [head(.93, 1.02, 3.49, .10), lbox("blink", .70, 1.02, 3.49, .14, .10, .06, AMB), lbox("top", .75, 2.83, 1.80, .2, .12, .12, AMB, .04), lbox("tail", 1.0, 1.1, -3.37, .16, .3, .06, RED)]
    w, wp = road([(1.04, F, R, .36), (1.04, B, R, .42)], kind="star", rim=D, rr=.56, metal="steel")
    return done("Grey armoured cash truck 6.9 m: heavy bonnet with a slatted grille, upright cab, tall riveted strongbox with small square ports and roof vents; cab doors open",
                [steel([body, *plates]), glass_([sg, *[p[1] for p in ports], bw[1]]), trim(tr), lamps_(lm), *dl, *w], {**wp, **dp})


# ================================================================== swat truck
@piece("swat_truck")
def swat_truck():
    # 6.0 x 2.6 x 3.0 m: black armoured personnel van, sloped faces, leaning sides, bull bar, roof hatch and lamp disc
    K, K2 = "#474b55", "#33363d"; R = .56; F, B = 1.85, -1.85
    nose = hull("nose", [(2.82, .85), (2.82, 1.45), (2.55, 1.68), (1.45, 1.84), (1.2, 1.84), (1.2, .85)], .98, K, .09)
    lower = hull("lower", [(1.75, .72), (1.75, 1.75), (-2.85, 1.75), (-2.85, .72)], 1.22, K, .07)
    upper = grp("upper", [side("o", [(1.72, 1.65), (1.20, 2.55), (.9, 2.62), (-2.8, 2.62), (-2.85, 1.65)], K, 0, .06)]+tumble(1.65, 1.22, 2.62, 1.06, K, 0, .06)+[bx("b", -1.22, 1.22, 1.6, 2.62, -2.9, 1.8, K, mode="intersect")])
    sc, sg = screen((1.63, 1.80), (1.28, 2.41), .86)
    sc["at"] = P(.45, sc["at"][1], sc["at"][2]); sg["at"] = P(.45, sg["at"][1], sg["at"][2])
    sc, sg = grp("two", [sc], mode="sub", mirror="x"), grp("two", [sg], mirror="x")
    wins = [(z-.21, z+.21) for z in (.72, -.25, -1.35, -2.25)]
    wc = [grp("pk", [bx("p", 1.08, 1.4, 1.92, 2.27, a, b, DK, round=.1)], mode="sub", mirror="x") for a, b in wins]
    wg = [grp("gl", [box("g", P(1.135, 2.095, (a+b)/2), P(.035, .36, b-a+.01), GLS, rotate=[0, 0, 9.4])], mirror="x") for a, b in wins]
    body = grp("body", [lower, upper, nose, arch(F, R, .68), arch(B, R, .68), sc, *wc,
                        grp("lines", [bx(f"l{i}", .9, 1.4, .85, 2.45, z, z+.016, K2) for i, z in enumerate((.22, 1.22, -.78, -1.82))], mode="seam", blend=.022, mirror="x"),
                        grp("rear", [bx("m", -.008, .008, .8, 2.5, -3.0, -2.8, K2)], mode="seam", blend=.022)])
    extra = [fender(F, R, .66, .82, .80, 1.27, K, low=.1), fender(B, R, .66, .82, 1.0, 1.27, K, low=.1),
             cyl("hatch", [0, 2.66, -.7], .46, .10, K, round=.2), grp("disc", [cyl("d", [.1, 3.02, -.1], .30, .10, K, axis="z", round=.3), cyl("dent", [.1, 3.02, -.04], .2, .06, K2, axis="z", mode="sub")]),
             cyl("post", [.1, 2.68, -.1], .07, .18, K), lbox("rail", .85, 2.70, -1.9, .07, .07, 1.3, K2), lbox("leg", .85, 2.64, -1.4, .07, .1, .07, K2), lbox("leg2", .85, 2.64, -2.45, .07, .1, .07, K2),
             lbox("handle", 1.245, 1.55, .38, .05, .06, .2, K2), lbox("handle2", 1.245, 1.55, -.62, .05, .06, .2, K2)]
    tr = [xz("bumper", 0, .80, 2.86, 2.3, .36, .26, K2, .06), grp("bull", [rod("u", (.72, .65, 3.05), (.72, 1.58, 2.98), .05, K2, round_=1), rod("u2", (.26, .65, 3.05), (.26, 1.58, 2.98), .05, K2, round_=1)], mirror="x"),
          rod("cross", (-.9, 1.55, 2.985), (.9, 1.55, 2.985), .05, K2, round_=1), rod("cross2", (-.9, 1.12, 3.01), (.9, 1.12, 3.01), .045, K2, round_=1), lbox("tie", .72, 1.1, 2.9, .08, .08, .3, K2),
          xz("grille", 0, 1.25, 2.81, 1.0, .42, .08, "#17181b", .02), xz("slat", 0, 1.25, 2.855, .96, .04, .03, "#53565e", .01, repeat=lin(1, 3, 1, 0, .12, 0)),
          lbox("board", 1.22, .66, 0, .36, .10, 2.2, K2, .04), xz("bumper_r", 0, .72, -2.95, 2.4, .2, .3, K2, .05), chassis(.7, .55, .9, -2.7, 2.6),
          grp("mirror", [rod("s", (1.1, 1.95, 1.6), (1.42, 2.05, 1.72), .04, K2), xz("m", 1.45, 2.05, 1.72, .10, .42, .2, K2, .04)], mirror="x")]
    lm = [head(.80, 1.35, 2.83, .11), lbox("blink", .82, 1.56, 2.79, .14, .08, .08, AMB), lbox("tail", .98, 1.2, -2.86, .14, .26, .06, RED), lbox("top", .72, 2.66, 1.0, .2, .12, .14, "#3566c8", .04)]
    w, wp = road([(1.07, F, R, .40), (1.07, B, R, .40)], kind="star", rim="#3a3d43", rr=.55, metal="steel")
    return done("Black police tactical truck 6 m: armoured body with leaning sides and small square windows, sloped bonnet, bull bar, running boards, roof hatch and round searchlight",
                [steel([body, *extra]), glass_([sg, *wg]), trim(tr), lamps_(lm), *w], wp)


# ================================================================== police van
@piece("police_van")
def police_van():
    # 5.7 x 2.0 x 2.65 m: long high-roof panel van, short sloped nose, blue side band, two light bars
    W, BL = "#eef0f3", "#2450ae"; R = .36; F, B = 1.95, -1.65
    low = hull("low", [(2.85, .48), (2.84, .92), (2.62, 1.14), (1.95, 1.38), (-2.83, 1.45), (-2.85, .48)], 1.0, W, .12)
    top = grp("top", [side("o", [(2.06, 1.28), (1.22, 2.28), (.75, 2.48), (-2.7, 2.48), (-2.85, 2.2), (-2.85, 1.28)], W, 0, .1)]+tumble(1.3, 1.0, 2.48, .90, W, 0, .1)+[bx("b", -1.0, 1.0, 1.2, 2.5, -2.86, 2.1, W, mode="intersect")])
    sc, sg = screen((1.98, 1.44), (1.33, 2.22), 1.70)
    def win(a, b, z0, z1):
        return (grp("pk", [bx("p", .9, 1.1, 1.52, 2.12, z0, z1, DK, round=.1)], mode="sub", mirror="x"),
                grp("gl", [box("g", P(.945, 1.82, (z0+z1)/2), P(.04, .62, z1-z0+.01), GLS, rotate=[0, 0, 4.8])], mirror="x"))
    cabw = [win(0, 0, .55, 1.22), win(0, 0, -.85, .20)]
    cabf = sidewin(1.30, 1.55, 1.52, 1.95, .96, W)
    body = grp("body", [low, top, arch(F, R, .45), arch(B, R, .45), sc, *[w[0] for w in cabw],
                        grp("lines", [bx("a", .8, 1.2, .6, 2.3, .38, .394, DK), bx("b", .8, 1.2, .6, 2.3, -1.04, -1.026, DK), bx("c", .8, 1.2, .6, 2.1, 1.34, 1.354, DK)], mode="seam", blend=.018, mirror="x"),
                        grp("rear", [bx("m", -.006, .006, .6, 2.35, -3.0, -2.8, DK)], mode="seam", blend=.018),
                        bx("grille", -.46, .46, .80, 1.02, 2.76, 3.0, DK, mode="sub", round=.2)])
    band = [grp("band", [bx("b", .995, 1.008, 1.08, 1.32, -2.75, 1.7, BL, round=.1)], mirror="x"), grp("band2", [bx("s", .995, 1.007, .96, 1.02, -2.75, 1.5, BL)], mirror="x"),
            bx("front", -.6, .6, 1.10, 1.17, 2.575, 2.64, BL)]
    star = [grp("badge", [cyl("d", [1.006, 1.2, .85], .11, .012, AMB, axis="x")], mirror="x")]
    tr = [xz("bumper", 0, .55, 2.80, 2.02, .26, .24, "#3a3d42", .09), xz("bumper_r", 0, .55, -2.85, 2.0, .2, .16, "#3a3d42", .05), chassis(.6, .28, .55, -2.6, 2.6),
          lbox("skirt", .99, .52, .15, .05, .14, 2.6, "#3a3d42"), xz("slat", 0, .91, 2.80, .88, .03, .04, CHR, .01, repeat=lin(1, 3, 1, 0, .065, 0)),
          fender(F, R, .44, .52, .93, 1.02, "#3a3d42"), fender(B, R, .44, .52, .93, 1.02, "#3a3d42"),
          lbox("bar_base", .33, 2.50, .55, .66, .06, .3, "#3a3d42"), lbox("bar_base2", .33, 2.50, -2.4, .66, .06, .3, "#3a3d42"),
          grp("mirror", [rod("s", (.95, 1.55, 1.75), (1.16, 1.62, 1.72), .03, DK), xz("m", 1.18, 1.64, 1.72, .12, .34, .16, DK, .05)], mirror="x")]
    red, blue = [], []
    for z in (.55, -2.4):
        blue.append(xz("b", .46, 2.60, z, .40, .15, .26, "#2c62d8", .06)); red.append(xz("r", -.46, 2.60, z, .40, .15, .26, RED, .06)); blue.append(xz("m", 0, 2.58, z, .46, .10, .22, W, .04))
    lm = [lbox("head", .72, .94, 2.79, .30, .16, .12, LENS, .06), lbox("tail", .93, 1.1, -2.83, .1, .5, .08, RED, .03)]
    dl_, dp_ = [], {}
    w, wp = road([(.87, F, R, .24), (.87, B, R, .24)], kind="star")
    return done("White police van 5.7 m: high-roof panel van with a short sloped nose, blue side band, gold round badge, red and blue light bars front and back",
                [steel([body]), steel(band, "Steel_blue"), steel(star, "Steel_gold"), glass_([sg, *[w_[1] for w_ in cabw]]), trim(tr), lamps_(lm+red+blue), *w], wp)


# ================================================================== army truck
@piece("army_truck")
def army_truck():
    # 6.9 x 2.45 x 2.95 m: long bonnet, separate front fenders, slat grille, small cab, canvas tilt over the bed, six wheels
    G, D, CV = "#5d6540", "#464d31", "#7a7453"; R = .57; F, M, B = 2.45, -1.25, -2.58
    nose = hull("nose", [(3.05, 1.0), (3.05, 1.82), (2.85, 1.94), (1.6, 2.04), (1.4, 2.04), (1.4, 1.0)], .62, G, .10)
    cab = hull("cab", [(1.55, 1.05), (1.55, 2.68), (1.35, 2.76), (.15, 2.76), (.15, 1.05)], 1.08, G, .08)
    sc, sg = facewin(.07, .94, 2.14, 2.56, 1.55, mirror=True)
    back = facewin(-.6, .6, 2.15, 2.5, .15, -1)
    dc, dl, dp = doors(G, 1.08, .24, 1.36, 1.15, 2.62, (.40, 1.20, 2.08, 2.52), hinge_z=1.36)
    body = grp("cabbody", [cab, nose, sc, back[0], dc])
    fend = [lbox("fender_top", .92, 1.56, F, .56, .10, 1.12, G, .04), grp("ff", [box("front", [.92, 1.34, 3.16], [.56, .10, .60], G, rotate=[48, 0, 0], round=.3), box("rear", [.92, 1.34, 1.74], [.56, .10, .60], G, rotate=[-48, 0, 0], round=.3)], mirror="x")]
    bed = [grp("bed", [bx("floor", -1.2, 1.2, 1.20, 1.34, -3.45, .02, G), bx("front", -1.2, 1.2, 1.3, 1.95, -.08, .02, G), lbox("wall", 1.16, 1.63, -1.72, .08, .66, 3.46, G),
                       bx("tail", -1.2, 1.2, 1.3, 1.95, -3.45, -3.36, G), lbox("stake", 1.22, 1.62, -.25, .05, .7, .1, D), lbox("stake2", 1.22, 1.62, -1.2, .05, .7, .1, D), lbox("stake3", 1.22, 1.62, -2.3, .05, .7, .1, D), lbox("stake4", 1.22, 1.62, -3.25, .05, .7, .1, D)])]
    z0, z1 = -3.45, .02; zm = (z0+z1)/2
    tilt = [grp("tilt", [rsec("o", 2.34, 2.40, 1.20, .42, zm, z1-z0, CV), rsec("i", 2.22, 2.28, 1.30, .38, zm, z1-z0+.2, D, mode="sub"), bx("cut", -2, 2, 1.90, 4, z0-1, z1+1, CV, mode="intersect")]),
            grp("ribs", [grp("rib", [rsec("o", 2.34, 2.43, 1.23, .435, 0, .07, CV), rsec("i", 2.22, 2.26, 1.30, .38, 0, .3, D, mode="sub"), bx("cut", -2, 2, 1.93, 4, -1, 1, CV, mode="intersect")], at=[0, 0, zm], repeat=lin(1, 1, 4, 0, 0, (z1-z0-.1)/3))]),
            bx("flap", -1.15, 1.15, 1.93, 2.86, z0+.03, z0+.07, CV, round=.2)]
    tr = [xz("bumper", 0, 1.02, 3.36, 2.42, .24, .20, D, .03), chassis(.55, .75, 1.22, -3.3, 3.3), xz("grille", 0, 1.48, 3.06, 1.0, .82, .08, DK, .02),
          grp("bars", [bx("b", -.035, .035, 1.10, 1.86, 3.08, 3.14, G)], repeat=lin(7, 1, 1, .135, 0, 0)),
          lbox("tank", .88, .90, .55, .44, .5, .85, D, .12), lbox("step", 1.08, .80, .95, .3, .07, .5, D), rod("axle", (-1.0, R, F), (1.0, R, F), .09, DK), rod("axle2", (-1.0, R, M), (1.0, R, M), .09, DK), rod("axle3", (-1.0, R, B), (1.0, R, B), .09, DK),
          lbox("spring", .55, .70, F, .12, .24, .3, DK), lbox("spring2", .55, .70, -1.9, .12, .24, 1.6, DK),
          grp("mirror", [rod("s", (1.02, 2.3, 1.55), (1.32, 2.4, 1.7), .035, DK), xz("m", 1.34, 2.3, 1.7, .08, .42, .2, D, .03)], mirror="x")]
    lm = [head(.80, 1.72, 3.04, .12), lbox("guard", .80, 1.62, 2.98, .28, .12, .1, G), lbox("tail", .9, 1.14, -3.43, .14, .12, .07, RED)]
    w, wp = road([(1.04, F, R, .36), (1.04, M, R, .36), (1.04, B, R, .36)], kind="star", rim=G, rr=.55, metal="steel")
    return done("Olive army truck 6.9 m: long bonnet with upright slat grille, separate fenders, small square cab, canvas tilt with hoops over an empty bed, six big wheels; cab doors open",
                [steel([body, *fend, *bed]), layer("Canvas_tilt", "canvas", tilt, hollow=True), glass_([sg, back[1]]), trim(tr), lamps_(lm), *dl, *w], {**wp, **dp})


# ================================================================== tank
@piece("tank")
def tank():
    # 8.0 x 3.2 x 3.3 m: tracks with five road wheels, sloped hull, rounded turret with a long gun; turret turns
    G, D, K = "#5a6140", "#474d33", "#2e2f2b"
    def track(x):
        outline = [(-3.05, .95), (-2.45, 1.16), (2.55, 1.16), (3.08, .90), (2.25, 0), (-2.35, 0)]
        inner = [(-2.90, .90), (-2.42, 1.05), (2.52, 1.05), (2.90, .86), (2.20, .11), (-2.30, .11)]
        band = grp("band", [hull("o", outline, .28, K, .06), hull("i", inner, .5, K, .03, mode="sub"),
                            bx("link_top", -.4, .4, 1.13, 1.3, -.03, .03, DK, mode="sub", repeat=lin(1, 1, 23, 0, 0, .23)),
                            bx("link_low", -.4, .4, -.1, .03, -.03, .03, DK, mode="sub", repeat=lin(1, 1, 20, 0, 0, .236))])
        band["at"] = [x, 0, 0]; return band
    ls, parts = [], {}; i = 0
    for s in (1, -1):
        for z, y, r in ((-1.85, .46, .36), (-.95, .46, .36), (-.05, .46, .36), (.85, .46, .36), (1.75, .46, .36), (-2.58, .72, .27), (2.58, .72, .27)):
            i += 1; at = P(s*1.32, y, z); n = f"Steel_wheel_{i}"
            shp = [cyl("disc", at, r, .36, G, axis="x", round=.15), cyl("dish", P(s*1.53, y, z), r*.7, .16, D, axis="x", mode="sub"), cyl("hub", P(s*1.47, y, z), r*.3, .12, G, axis="x", round=.4)]
            ls.append(layer(n, "steel", shp, finish="painted")); parts[f"wheel_{i}"] = part([n], "spin", at, [1, 0, 0])
    hullb = [hull("tub", [(2.45, .45), (3.05, 1.12), (-3.05, 1.12), (-2.7, .45)], 1.08, G, .05),
             hull("deck", [(3.10, 1.15), (3.10, 1.28), (1.95, 1.68), (-2.85, 1.66), (-3.1, 1.40), (-3.1, 1.15)], 1.60, G, .05),
             lbox("bin", 1.36, 1.74, -1.95, .40, .18, 1.3, G, .04), lbox("bin2", 1.36, 1.72, .9, .40, .14, .9, G, .04),
             cyl("hatch", [.5, 1.70, 1.45], .30, .08, D, round=.2), cyl("hatch2", [-.5, 1.70, 1.45], .30, .08, D, round=.2),
             xz("engine", 0, 1.69, -2.3, 1.6, .06, 1.0, D, .01), xz("slot", 0, 1.73, -2.3, 1.5, .05, .08, K, .01, repeat=lin(1, 1, 4, 0, 0, .2)),
             lbox("lamp_box", 1.2, 1.55, 2.6, .22, .18, .18, G, .04), cyl("ring", [0, 1.70, -.15], 1.02, .12, D)]
    tur = [grp("shell", [xz("t", 0, 2.18, -.25, 2.10, .92, 2.20, G, .44), xz("flat", 0, 1.9, -.25, 3, .4, 3, G, .02, mode="sub") if False else bx("low", -2, 2, 1.74, 3, -3, 3, G, mode="intersect")]),
           xz("bustle", 0, 2.14, -1.45, 1.6, .48, .85, G, .12),
           cyl("mantlet", [0, 2.08, .96], .30, .42, D, axis="x", round=.25), rod("gun", (0, 2.08, .9), (0, 2.08, 4.25), .11, G), rod("gun_base", (0, 2.08, .9), (0, 2.08, 1.9), .17, G, .3),
           cyl("muzzle", [0, 2.08, 4.28], .17, .34, D, axis="z", round=.2), cyl("bore", [0, 2.08, 4.45], .08, .4, K, axis="z", mode="sub"),
           cyl("cupola", [-.45, 2.68, -.5], .34, .22, G, round=.2), cyl("cupola_lid", [-.45, 2.82, -.5], .24, .09, D, round=.3), cyl("hatch3", [.45, 2.65, -.3], .28, .09, D, round=.3),
           lbox("sight", .46, 2.68, .3, .24, .18, .3, D, .04), rod("antenna", (.7, 2.3, -1.6), (.7, 3.75, -1.6), .04, K, round_=1), cyl("ant_foot", [.7, 2.40, -1.6], .09, .2, D)]
    lm = [grp("eye", [cyl("l", [1.2, 1.55, 2.69], .06, .04, LENS, axis="z")], mirror="x")]
    tr = layer("Steel_tracks", "steel", [track(1.32), track(-1.32)], rough=.55, metal=.5)
    return ("Olive battle tank 8 m: two tracks with five road wheels a side, long sloped front plate, rounded turret with long gun, hatches, stowage bins and antenna; turret turns",
            [steel(hullb), steel(tur, "Steel_turret"), tr, lamps_(lm), *ls], {"parts": {**parts, "turret": part(["Steel_turret"], "spin", [0, 1.74, -.15], [0, 1, 0])}, "setting": ["battlefield"], "style": ["military"]})


# ================================================================== humvee
@piece("humvee")
def humvee():
    # 4.7 x 2.3 x 1.95 m (gun to 2.4): very wide and low, flat bonnet, upright split screen, sloped back, roof gun
    G, D = "#bda678", "#93805a"; R = .48; F, B = 1.62, -1.55
    nose = hull("nose", [(2.30, .75), (2.30, 1.18), (2.12, 1.28), (.85, 1.42), (.7, 1.42), (.7, .75)], .80, G, .07)
    cab = hull("cab", [(1.0, .62), (.92, 1.95), (-.8, 1.95), (-.8, .62)], 1.08, G, .06)
    rear = hull("rear", [(-.7, .62), (-.7, 1.95), (-1.5, 1.92), (-2.3, 1.42), (-2.32, .62)], 1.08, G, .06)
    sc, sg = facewin(.06, .94, 1.50, 1.86, .965, mirror=True)
    bw = sidewin(-1.50, -.98, 1.50, 1.82, 1.08, G)
    dc, dl, dp = doors(G, 1.08, .02, .88, .74, 1.90, (.14, .76, 1.45, 1.80), hinge_z=.88)
    d2 = sidewin(-.72, -.14, 1.45, 1.80, 1.08, G)
    body = grp("body", [cab, rear, nose, arch(F, R, .60), arch(B, R, .60), sc, bw[0], d2[0], dc,
                        grp("lines", [bx("a", 1.0, 1.2, .78, 1.9, -.83, -.815, D), bx("b", 1.0, 1.2, .78, 1.9, -.05, -.035, D)], mode="seam", blend=.018, mirror="x")])
    extra = [xz("hump", 0, 1.34, 1.55, .80, .12, 1.15, G, .05), fender(F, R, .56, .72, .76, 1.13, G, low=.28), fender(B, R, .56, .70, 1.0, 1.13, G, low=.28),
             xz("intake", 0, 1.42, 1.45, .46, .04, .55, D, .01), lbox("handle", 1.09, 1.22, -.65, .04, .05, .18, D)]
    gun = [cyl("ring", [0, 1.98, -.35], .52, .10, D, round=.2), cyl("hole", [0, 2.03, -.35], .40, .06, DK, mode="sub"), rod("post", (0, 1.9, -.05), (0, 2.22, -.05), .055, DK),
           xz("breech", 0, 2.28, -.05, .14, .16, .46, DK, .02), rod("barrel", (0, 2.30, .1), (0, 2.30, .95), .032, DK), lbox("shield", .25, 2.25, .12, .30, .30, .05, D, .02), xz("shield_low", 0, 2.14, .12, .24, .08, .05, D, .01),
           xz("ammo", .15, 2.20, -.1, .18, .18, .24, D, .02)]
    tr = [xz("bumper", 0, .68, 2.38, 2.0, .20, .16, D, .03), xz("bumper_r", 0, .7, -2.38, 2.1, .18, .14, D, .03), chassis(.7, .45, .75, -2.2, 2.3),
          xz("grille", 0, 1.00, 2.31, .92, .40, .06, DK, .02), grp("bars", [bx("b", -.035, .035, .80, 1.20, 2.32, 2.37, G)], repeat=lin(7, 1, 1, .1217, 0, 0)),
          rod("axle", (-.9, R, F), (.9, R, F), .08, DK), rod("axle2", (-.9, R, B), (.9, R, B), .08, DK), rod("antenna", (.95, 1.5, -2.2), (.95, 2.85, -2.2), .025, DK, round_=1), cyl("foot", [.95, 1.55, -2.2], .06, .2, DK),
          grp("mirror", [rod("s", (1.05, 1.45, .92), (1.28, 1.55, 1.05), .025, DK), xz("m", 1.30, 1.57, 1.05, .08, .28, .18, D, .03)], mirror="x")]
    lm = [head(.62, 1.04, 2.30, .10), lbox("blink", .72, 1.22, 2.22, .14, .07, .09, AMB), lbox("tail", .92, 1.05, -2.31, .12, .18, .06, RED)]
    w, wp = road([(.95, F, R, .34), (.95, B, R, .34)], kind="star", rim=G, rr=.55, metal="steel")
    return done("Sand-coloured military four-wheel drive 4.7 m: very wide and low, slotted grille, flat bonnet, upright split windscreen, sloped back, roof ring with a machine gun; front doors open",
                [steel([body, *extra]), steel(gun, "Steel_gun", hollow=False), glass_([sg, bw[1], d2[1]]), trim(tr), lamps_(lm), *dl, *w],
                {**wp, **dp, "gun": part(["Steel_gun"], "spin", [0, 1.95, -.35], [0, 1, 0])}, style=["military"])


# ================================================================== armored car
@piece("armored_car")
def armored_car():
    # 6.3 x 2.8 x 2.7 m: faceted six-wheeled scout car, boat nose, leaning sides, camouflage, small turret
    G, D, T_ = "#5c6342", "#39402c", "#8a7d55"; R = .62; Z = (1.75, .25, -1.95)
    def sh(g, c):
        low = hull("low", [(2.4, .68), (3.18, 1.30), (-3.12, 1.30), (-2.9, .68)], 1.0, c, .03)
        up = grp("up", [side("o", [(3.18, 1.24), (3.18, 1.34), (1.35, 2.02), (-2.65, 2.02), (-3.14, 1.75), (-3.12, 1.24)], c, g, .03)]+tumble(1.35, 1.36, 2.02, 1.0, c, g, .03)+
                 [bx("b", -1.36-g, 1.36+g, 1.24, 2.03+g, -3.2, 3.25, c, mode="intersect")])
        return grp("sh", [low, up, *[arch(z, R, .72) for z in Z]])
    def patches(c, spots): return grp("camo", [sh(.006, c), grp("where", [ball(f"b{i}", p, s, c) for i, (p, s) in enumerate(spots)], mode="intersect")])
    camo_d = patches(D, [((1.2, 1.7, 1.6), [.9, 1.0, 1.4]), ((-1.2, 1.5, .2), [1.0, .9, 1.3]), ((1.2, 1.4, -1.0), [1.0, .7, 1.1]), ((0, 1.9, -2.5), [1.6, .8, 1.1]), ((-.7, 1.6, 2.4), [1.4, .9, .9])])
    camo_t = patches(T_, [((1.25, 1.55, .3), [.8, .6, 1.0]), ((1.15, 1.75, -2.3), [.8, .7, .8]), ((-1.2, 1.6, -1.6), [.9, .7, 1.1]), ((.6, 1.55, 2.6), [1.0, .7, .7]), ((-.5, 2.0, .9), [1.1, .5, .9])])
    extra = [cyl("h1", [.5, 2.04, .95], .28, .08, D, round=.2), cyl("h2", [-.5, 2.04, .95], .28, .08, D, round=.2), xz("deck", 0, 2.04, -2.1, 1.3, .07, .8, D, .01),
             lbox("vis", .42, 1.90, 1.72, .34, .12, .24, D, .03), lbox("box", 1.2, 1.62, -.85, .16, .3, .6, G, .03), lbox("box2", 1.2, 1.62, .9, .16, .3, .5, G, .03)]
    tur = [lathe("t", [0, 0, -.55], [[.85, 1.98], [.82, 2.20], [.58, 2.50], [.35, 2.55]], G), xz("mant", 0, 2.28, .2, .5, .26, .3, D, .06), rod("gun", (0, 2.28, .2), (0, 2.28, 1.75), .065, D),
           cyl("lid", [-.2, 2.58, -.7], .26, .10, D, round=.3), lbox("launch", .7, 2.24, -.45, .2, .18, .4, D, .04), rod("antenna", (.45, 2.3, -1.0), (.45, 3.4, -1.0), .035, DK, round_=1)]
    tr = [chassis(.8, .48, .75, -2.7, 2.4)]+[rod(f"axle{i}", (-1.1, R, z), (1.1, R, z), .1, DK) for i, z in enumerate(Z)]
    lm = [head(.62, 1.30, 3.12, .09), lbox("tail", .7, 1.2, -3.12, .16, .12, .07, RED)]
    w, wp = road([(1.17, z, R, .42) for z in Z], kind="star", rim=G, rr=.55, metal="steel")
    return done("Camouflaged armoured car 6.3 m: angular boat-shaped hull on six big wheels, leaning side plates, hatches and a small round turret with a gun; turret turns",
                [steel([sh(0, G), *extra]), steel([camo_d], "Steel_dark"), steel([camo_t], "Steel_tan"), steel(tur, "Steel_turret"), trim(tr), lamps_(lm), *w],
                {**wp, "turret": part(["Steel_turret"], "spin", [0, 2.0, -.55], [0, 1, 0])}, style=["military"])


# ================================================================== fire engine with ladder
@piece("fire_engine_ladder")
def fire_engine_ladder():
    # 10 x 2.5 x 3.6 m: flat-fronted cab, red body with shutters and white band, long ladder on a turntable
    RD, W, AL = "#c9241f", "#eef0ee", "#c5cad0"; R = .55; F, B = 3.35, -2.55
    cab = hull("cab", [(4.85, .62), (4.85, 1.65), (4.66, 2.72), (4.4, 2.84), (1.7, 2.84), (1.7, .62)], 1.25, RD, .10)
    rear = hull("rear", [(1.55, .62), (1.55, 2.12), (-4.75, 2.12), (-4.75, .62)], 1.25, RD, .05)
    pump = hull("pump", [(1.75, .75), (1.75, 2.0), (1.45, 2.0), (1.45, .75)], 1.10, "#8d939a", .02)
    sc, sg = screen((4.82, 1.80), (4.69, 2.56), 1.10)
    for q in (sc, sg): q["at"] = P(.58, q["at"][1], q["at"][2])
    sc, sg = grp("two", [sc], mode="sub", mirror="x"), grp("two", [sg], mirror="x")
    cw = [sidewin(2.0, 2.55, 1.72, 2.48, 1.25, RD), sidewin(2.72, 3.22, 1.72, 2.48, 1.25, RD)]
    dc, dl, dp = doors(RD, 1.25, 3.42, 4.45, 1.05, 2.60, (3.56, 4.30, 1.72, 2.46), hinge_z=4.45)
    roof = grp("white_roof", [hull("o", [(4.68, 2.56), (4.42, 2.87), (1.69, 2.87), (1.69, 2.56)], 1.262, W, .08), hull("in", [(4.80, 1.8), (4.66, 2.72), (4.4, 2.84), (1.7, 2.84), (1.7, 1.8)], 1.25, W, .1, mode="sub")])
    body = grp("body", [cab, rear, arch(F, R, .66), arch(B, R, .66), sc, *[c[0] for c in cw], dc,
                        grp("shutters", [bx(f"s{i}", 1.19, 1.35, 1.28, 2.0, a, b, "#9d1c19") for i, (a, b) in enumerate(((.25, 1.3), (-1.05, .1), (-4.6, -3.45)))], mode="sub", mirror="x")])
    shut = [grp("doors", [bx(f"d{i}", 1.19, 1.225, 1.29, 1.99, a+.02, b-.02, AL) for i, (a, b) in enumerate(((.25, 1.3), (-1.05, .1), (-4.6, -3.45)))] +
                [bx(f"r{i}", 1.215, 1.237, 1.63, 1.655, a+.05, b-.05, "#7d848c", repeat=lin(1, 5, 1, 0, .13, 0)) for i, (a, b) in enumerate(((.25, 1.3), (-1.05, .1), (-4.6, -3.45)))], mirror="x")]
    band = [grp("band", [bx("b", 1.246, 1.265, .98, 1.18, -1.82, 2.62, W), bx("b2", 1.246, 1.265, .98, 1.18, -4.74, -3.28, W), bx("c", 1.246, 1.265, .98, 1.18, 4.05, 4.78, W)], mirror="x"), bx("front", -1.15, 1.15, 1.0, 1.18, 4.84, 4.868, W)]
    tr = [xz("bumper", 0, .66, 4.95, 2.5, .36, .36, CHR, .08), xz("bumper_r", 0, .66, -4.85, 2.5, .24, .3, CHR, .05), chassis(.8, .48, .8, -4.5, 4.7),
          xz("grille", 0, 1.42, 4.855, 1.2, .38, .06, "#777e86", .02), xz("slat", 0, 1.43, 4.895, 1.14, .04, .03, CHR, .01, repeat=lin(1, 4, 1, 0, .085, 0)),
          lbox("step", 1.15, .60, 1.0, .28, .10, 1.9, AL, .02), lbox("gauge", 1.11, 1.55, 1.6, .06, .55, .22, DK), rod("hose", (1.14, .95, 1.5), (1.14, .95, 1.72), .10, CHR),
          fender(F, R, .64, .74, 1.14, 1.28, DK), fender(B, R, .64, .74, 1.14, 1.28, DK),
          grp("mirror", [rod("s", (1.2, 2.55, 4.6), (1.5, 2.45, 4.9), .04, DK), xz("m", 1.52, 2.15, 4.9, .10, .6, .16, DK, .04), rod("s2", (1.52, 2.45, 4.9), (1.52, 2.2, 4.9), .035, DK)], mirror="x")]
    # ladder: rises slightly toward the front from a turntable at the back
    y0, y1, za, zb = 2.72, 3.22, -4.0, 4.6
    slope = (y1-y0)/(zb-za); Y = lambda z: y0+slope*(z-za)
    lad = [grp("sides", [rod("low", (.45, y0, za), (.45, y1, zb), .045, AL), rod("high", (.45, y0+.46, za), (.45, y1+.46, zb), .04, AL)], mirror="x")]
    n = 14; step = (zb-za-.2)/n
    for i in range(n+1):
        z = za+.1+i*step; lad.append(rod(f"rung{i}", (-.45, Y(z), z), (.45, Y(z), z), .028, AL))
        lad.append(grp(f"post{i}", [rod("p", (.45, Y(z), z), (.45, Y(z)+.46, z), .026, AL)]+([rod("x", (.45, Y(z), z), (.45, Y(z+step)+.46, z+step), .024, AL)] if i < n else []), mirror="x"))
    base = [cyl("turn", [0, 2.22, -3.6], .72, .24, W, round=.15), xz("pedestal", 0, 2.55, -3.75, 1.06, .50, .8, W, .10), lbox("cheek", .50, 2.85, -3.9, .14, .55, .7, W, .05)]
    rest = [rod("rest", (.45, 2.8, 2.6), (.45, Y(2.6), 2.6), .05, DK, mirror="x")]
    lm = [head(.90, .98, 4.87, .11), head(.62, .98, 4.87, .09), xz("lightbar", 0, 2.93, 3.9, 1.7, .14, .34, RED, .05), lbox("tail", 1.0, 1.55, -4.76, .2, .45, .06, RED)]
    w, wp = road([(1.04, F, R, .38), (1.04, B, R, .46)], kind="star", rim=CHR, rr=.58)
    return done("Red ladder fire engine 10 m: flat-fronted cab with white roof and red light bar, white band, roller shutters along the body, long aluminium ladder on a rear turntable that turns",
                [steel([body]), steel([roof, *band, *base], "Steel_white"), layer("Aluminium", "aluminium", lad), layer("Aluminium_shutters", "aluminium", shut+rest), steel([pump], "Steel_pump"), glass_([sg, *[c[1] for c in cw]]), trim(tr), lamps_(lm), *dl, *w],
                {**wp, **dp, "ladder": part(["Aluminium"], "spin", [0, 2.3, -3.6], [0, 1, 0])})


# ================================================================== street sweeper
@piece("street_sweeper")
def street_sweeper():
    # 5.2 x 2.4 x 2.8 m: small upright white cab with orange nose, tall orange hopper behind, two front brushes
    W, OR, G = "#eceee9", "#ee8420", "#53575e"; R = .46; F, B = 1.05, -1.70
    cab = hull("cab", [(2.35, .62), (2.35, 1.45), (2.10, 2.52), (1.85, 2.66), (.55, 2.66), (.55, .62)], 1.05, W, .10)
    hop = hull("hopper", [(.05, 1.15), (.05, 2.92), (-1.9, 2.92), (-2.60, 2.35), (-2.60, 1.15)], 1.10, OR, .22)
    mid = xz("tank", 0, 1.80, .20, 2.1, 1.75, .45, W, .08)
    sc, sg = screen((2.34, 1.48), (2.11, 2.44), 1.86)
    cw = sidewin(1.25, 2.0, 1.45, 2.36, 1.05, W)
    cwb = sidewin(.75, 1.10, 1.55, 2.36, 1.05, W)
    dc, dl, dp = doors(W, 1.05, 1.18, 2.08, .78, 2.46, (1.27, 1.96, 1.40, 2.36), hinge_z=2.08)
    body = grp("body", [cab, mid, arch(F, R, .56), sc, cwb[0], dc])
    orange = [grp("hop", [hop, arch(B, R, .58), grp("panel", [bx("r", 1.07, 1.2, 1.55, 2.55, -2.2, -.3, OR, round=.2)], mode="sub", mirror="x"), grp("lid", [bx("l", -1.3, 1.3, 2.30, 2.32, -2.8, -.9, "#b35f12")], mode="seam", blend=.03)]),
              grp("noseband", [hull("o", [(2.37, .60), (2.37, 1.28), (.9, 1.28), (.9, .60)], 1.065, OR, .08), arch(F, R, .57)])]
    br, parts = [], {}
    for s, t in ((1, "l"), (-1, "r")):
        x, z = s*.90, 2.62
        br.append(layer(f"Plastic_brush_{t}", "plastic", [lathe("bristle", [x, 0, z], [[.56, 0], [.50, .08], [.30, .24], [.26, .27]], "#8b8d86"),
                  box("gap", [x, 0, z], [1.3, .24, .035], "#4a4c48", mode="sub", rotate=[0, 0, 0]), box("gap2", [x, 0, z], [1.3, .24, .035], "#4a4c48", mode="sub", rotate=[0, 45, 0]),
                  box("gap3", [x, 0, z], [1.3, .24, .035], "#4a4c48", mode="sub", rotate=[0, 90, 0]), box("gap4", [x, 0, z], [1.3, .24, .035], "#4a4c48", mode="sub", rotate=[0, 135, 0]),
                  cyl("core", [x, .18, z], .24, .22, "#3a3c40", round=.2)], rough=.8))
        parts[f"brush_{t}"] = part([f"Plastic_brush_{t}"], "spin", [x, .2, z], [0, 1, 0])
    tr = [chassis(.6, .45, 1.2, -2.3, 2.0), xz("bumper", 0, .62, 2.36, 2.0, .2, .2, G, .06), xz("bumper_r", 0, 1.2, -2.50, 1.9, .22, .24, G, .03), rod("axle_f", (-.9, R, F), (.9, R, F), .08, DK), rod("axle_r", (-.9, R, B), (.9, R, B), .09, DK), rod("strut", (0, R, B), (0, 1.0, B), .12, DK),
          rod("arm", (.55, .7, 2.0), (.90, .28, 2.62), .07, G, mirror="x"), lbox("box", .86, .80, -.25, .44, .6, .85, G, .08), rod("pipe", (.75, .35, -.8), (.75, 1.3, -.8), .14, G, .2),
          xz("grille", 0, .92, 2.37, .8, .22, .06, DK, .02), grp("mirror", [rod("s", (1.0, 2.2, 2.1), (1.24, 2.2, 2.35), .03, DK), xz("m", 1.26, 1.9, 2.36, .09, .55, .16, DK, .04), rod("s2", (1.26, 2.2, 2.35), (1.26, 2.0, 2.36), .03, DK)], mirror="x")]
    lm = [lbox("head", .74, 1.08, 2.37, .28, .18, .08, LENS, .05), lbox("beacon", .65, 2.72, 1.6, .16, .18, .16, AMB, .06), lbox("beacon2", .75, 2.97, -1.6, .16, .16, .16, AMB, .06), lbox("tail", .88, 1.3, -2.61, .14, .3, .06, RED)]
    w, wp = road([(.94, F, R, .32), (.94, B, R, .38)], kind="star", rim="#b9bdc2")
    return done("Street sweeper 5.2 m: compact white cab with an orange nose, tall rounded orange dirt hopper, two wide round brushes at the front that spin; cab doors open",
                [steel([body]), steel(orange, "Steel_orange"), glass_([sg, cwb[1]]), trim(tr), lamps_(lm), *br, *dl, *w], {**wp, **dp, **parts})


# ------------------------------------------------------------------ wagons
def pole(n, a, b, r, c): return rod(n, a, b, r, c, round_=1)
def leaf(n, x, y, z, l, c): return grp(n, [bent("leaf", [(x, y+.10, z-l/2), (x, y, z-l/4), (x, y, z+l/4), (x, y+.10, z+l/2)], .025, c, f=.15)], mirror="x")


# ================================================================== horse carriage
@piece("horse_carriage")
def horse_carriage():
    # body 1.9 m, 3.9 m with shafts, 2.3 m high: open black buggy, leather seats, folding hood, two shafts
    K, BR, LE, IR = "#4a484f", "#a8633a", "#99572f", "#55524f"; RF, RR = .50, .66
    tub = grp("tub", [hull("o", [(.45, .80), (.45, 1.12), (-.95, 1.20), (-.95, .72), (.15, .72)], .62, K, .06), bx("in", -.55, .55, .82, 1.6, -.88, .38, K, mode="sub", round=.05)])
    front = [xz("floor", 0, .80, .72, 1.18, .07, .62, K, .02), xz("dash", 0, 1.04, 1.04, 1.18, .50, .06, K, .02), lbox("dside", .58, .88, .72, .05, .18, .62, K, .01)]
    mud = [fender(-.62, RR, RR+.04, RR+.10, .68, .90, K, low=.15), lbox("stay", .66, 1.02, -.62, .14, .05, .08, K)]
    seat = [xz("cushion", 0, 1.00, -.52, 1.08, .20, .62, LE, .08), box("back", [0, 1.34, -.86], [1.08, .55, .15], LE, rotate=[-8, 0, 0], round=.5), lbox("arm", .52, 1.20, -.62, .12, .16, .50, LE, .05),
            xz("bench_f", 0, .92, .10, 1.06, .2, .26, LE, .07)]
    hood = [grp("hood", [xz("o", 0, 1.90, -.55, 1.36, .50, 1.25, K, .24), xz("i", 0, 1.80, -.55, 1.24, .54, 1.5, DK, .22, mode="sub"), bx("cut", -1, 1, 1.86, 3, -2, 1, K, mode="intersect")]),
            grp("ribs", [rod("r", (.66, 1.91, 0), (-.66, 1.91, 0), .02, "#1c1b1e")], at=[0, .22, -.55], repeat=lin(1, 1, 1, 0, 0, 0)),
            xz("rear_flap", 0, 1.62, -1.13, 1.26, .66, .06, K, .02)]
    irons = [grp("irons", [pole("a", (.62, 1.18, -.86), (.64, 1.90, -1.08), .022, IR), pole("b", (.62, 1.18, -.82), (.64, 1.90, -.55), .022, IR), pole("c", (.62, 1.18, -.78), (.64, 1.90, .03), .022, IR)], mirror="x")]
    wood = [grp("shafts", [bent("s", [(.50, .66, .55), (.46, .74, 1.2), (.42, .55, 2.05), (.40, .42, 2.85)], .035, BR, f=.3)], mirror="x"), pole("bar", (-.52, .70, 1.05), (.52, .70, 1.05), .035, BR),
            pole("axle_f", (-.72, RF, .72), (.72, RF, .72), .035, BR), pole("axle_r", (-.82, RR, -.62), (.82, RR, -.62), .04, BR), pole("reach", (0, RF, .72), (0, RR, -.62), .04, BR)]
    iron = [leaf("sf", .42, RF+.05, .72, .55, IR), grp("sup", [pole("v", (.42, RF+.03, .72), (.42, .80, .72), .03, IR)], mirror="x"), leaf("sr", .50, RR+.02, -.62, .7, IR), grp("sup2", [pole("v", (.50, RR, -.62), (.50, .78, -.62), .03, IR)], mirror="x")]
    w1, p1 = woodwheels([(.72, .72, RF)], BR, t=.035)
    w2, p2 = woodwheels([(.82, -.62, RR)], BR, t=.04)
    w2 = [{**l, "name": l["name"].replace("wheel_1", "wheel_3").replace("wheel_2", "wheel_4")} for l in w2]
    p2 = {f"wheel_{i+3}": {**v, "layers": [n[:-1]+str(i+3) for n in v["layers"]]} for i, v in enumerate(p2.values())}
    return ("Open horse carriage, 3.9 m with its two shafts: black body with a dashboard, leather seats, folded-up hood on iron bows, thin spoked wheels, no horse",
            [layer("Lumber_body", "lumber", [tub, *front, *mud], finish="painted", hollow=True), layer("Leather", "leather", seat), layer("Canvas_hood", "canvas", hood, hollow=True),
             layer("Wood", "lumber", wood), layer("Iron", "iron", irons+iron), *w1, *w2], {"parts": {**p1, **p2}, "setting": ["road"], "style": ["ornate"]})


# ================================================================== stagecoach
@piece("stagecoach")
def stagecoach():
    # body 2.6 m, 5.2 m with the pole, 2.7 m high: red rounded coach on leather braces, roof rail, driver's seat, rear boot
    RD, TR, BR, LE, IR = "#9c2a22", "#d2a94a", "#93592c", "#6b4127", "#35332f"; RF, RR = .58, .80
    coach = hull("coach", [(.80, 1.30), (.90, 1.75), (.90, 2.32), (-.90, 2.32), (-.90, 1.75), (-.70, 1.15), (-.30, 1.00), (.35, 1.04)], .72, RD, .07)
    wins = [sidewin(z-.14, z+.14, 1.70, 2.14, .72, RD) for z in (.62, 0, -.62)]
    fw = facewin(-.5, .5, 1.78, 2.14, .90)
    body = grp("body", [coach, *[w[0] for w in wins], fw[0], grp("door", [bx("a", .6, .8, 1.14, 2.24, .30, .314, DK), bx("b", .6, .8, 1.14, 2.24, -.314, -.30, DK), bx("c", .6, .8, 1.14, 1.154, -.31, .31, DK)], mode="seam", blend=.02, mirror="x")])
    gold = [grp("trim", [bx("t", .715, .732, 1.55, 1.59, -.86, .86, TR), bx("u", .715, .732, 2.23, 2.26, -.88, .88, TR), bx("h", .72, .76, 1.45, 1.49, .10, .24, TR)], mirror="x")]
    roof = [xz("roof", 0, 2.34, 0, 1.56, .09, 1.92, BR, .04),
            grp("seatf", [xz("boot", 0, 1.55, 1.17, 1.20, .45, .55, RD, .05), xz("seat", 0, 1.83, 1.14, 1.26, .12, .50, LE, .05), xz("back", 0, 2.06, .95, 1.26, .36, .09, LE, .04)]),
            box("foot", [0, 1.52, 1.60], [1.18, .06, .46], BR, round=.3), box("dash", [0, 1.68, 1.85], [1.18, .40, .07], RD, rotate=[22, 0, 0], round=.3),
            box("rear_boot", [0, 1.42, -1.14], [1.16, .70, .50], LE, rotate=[18, 0, 0], round=.3)]
    rail = [grp("rail", [pole("top", (.70, 2.60, -.88), (.70, 2.60, .88), .022, IR), grp("posts", [pole("p", (.70, 2.36, 0), (.70, 2.60, 0), .02, IR)], repeat=lin(1, 1, 5, 0, 0, .44))], mirror="x"),
            pole("endf", (-.70, 2.60, .88), (.70, 2.60, .88), .022, IR), pole("endb", (-.70, 2.60, -.88), (.70, 2.60, -.88), .022, IR)]
    luggage = [xz("trunk", -.2, 2.49, -.35, .80, .24, .55, BR, .06), xz("case", .25, 2.46, .35, .65, .18, .50, LE, .06)]
    wood = [pole("axle_f", (-.82, RF, 1.05), (.82, RF, 1.05), .06, BR), pole("axle_r", (-.88, RR, -.90), (.88, RR, -.90), .07, BR), pole("pole", (0, RF, 1.05), (0, .50, 3.35), .055, BR),
            pole("reach", (0, RF, 1.05), (0, RR, -.90), .06, BR), pole("yoke", (-.42, .52, 3.25), (.42, .52, 3.25), .045, BR), pole("splinter", (-.62, RF+.06, 1.55), (.62, RF+.06, 1.55), .045, BR),
            grp("bolster", [xz("b", .48, .90, 1.05, .14, .66, .16, RD, .03), xz("r", .52, 1.0, -.90, .14, .50, .18, RD, .03)], mirror="x"), xz("bed_f", 0, 1.24, 1.12, 1.14, .20, .34, RD, .04)]
    braces = [grp("brace", [bent("b", [(.52, 1.22, -1.0), (.52, 1.02, -.45), (.52, 1.02, .35), (.50, 1.32, 1.05)], .045, LE, f=.3)], mirror="x"), grp("hang", [pole("h", (.50, 1.0, -.45), (.50, 1.14, -.45), .04, LE), pole("h2", (.50, 1.0, .35), (.50, 1.12, .35), .04, LE)], mirror="x")]
    w, p = woodwheels([(.88, 1.05, RF)], "#b4793a", t=.045)
    w2, p2 = woodwheels([(.94, -.90, RR)], "#b4793a", t=.05)
    w2 = [{**l, "name": l["name"].replace("wheel_1", "wheel_3").replace("wheel_2", "wheel_4")} for l in w2]
    p2 = {f"wheel_{i+3}": {**v, "layers": [n[:-1]+str(i+3) for n in v["layers"]]} for i, v in enumerate(p2.values())}
    return ("Red western stagecoach with its pole: rounded coach body with windows and doors slung on leather braces, driver's bench and footboard, railed roof with luggage, rear boot, big spoked wheels, no horses",
            [layer("Lumber_body", "lumber", [body, *roof[:1], roof[1], roof[3]], finish="painted", hollow=True), layer("Lumber_gold", "lumber", gold, finish="painted"),
             layer("Wood", "lumber", wood+[roof[2], luggage[0]]), layer("Leather", "leather", braces+[roof[4], luggage[1]]), layer("Iron", "iron", rail), *w, *w2], {"parts": {**p, **p2}, "setting": ["road"], "style": ["rustic"]})


# ================================================================== covered wagon
@piece("covered_wagon")
def covered_wagon():
    # box 3.0 m, 5.3 m with the tongue, 2.75 m high: plank box, white canvas arch on hoops, open ends
    WD, WD2, CV, IR = "#8a5c36", "#6e4628", "#e9e1cd", "#3a3836"; RF, RR = .52, .72
    boxb = grp("box", [bx("o", -.68, .68, .90, 1.55, -1.55, 1.35, WD, round=.02), bx("i", -.61, .61, .98, 2.0, -1.48, 1.28, WD2, mode="sub"),
                       grp("planks", [bx("a", .66, .7, 1.11, 1.125, -1.6, 1.4, WD2), bx("b", .66, .7, 1.33, 1.345, -1.6, 1.4, WD2)], mode="seam", blend=.022, mirror="x")])
    rim = [lbox("rail", .68, 1.55, -.10, .09, .07, 2.98, WD2), grp("stakes", [xz("s", .70, 1.22, -.10, .05, .64, .09, WD2, .01)], mirror="x", repeat=lin(1, 1, 4, 0, 0, .87))]
    seat = [box("footboard", [0, 1.02, 1.55], [1.28, .06, .46], WD, round=.2), xz("frontboard", 0, 1.16, 1.78, 1.28, .30, .06, WD, .01), xz("seat", 0, 1.62, 1.22, 1.36, .07, .34, WD2, .02), xz("toolbox", .82, 1.14, .1, .26, .30, .55, WD2, .02)]
    zm, L_ = -.12, 2.80
    def arch_(n, z, ln, w, h, c, iw, ih): return grp(n, [rsec("o", 1.88, w, h, .60*w/1.5, 0, ln, c), rsec("i", 1.80, iw, ih, .55, 0, ln+.3, DK, mode="sub"), bx("cut", -2, 2, 1.54, 4, -2, 2, c, mode="intersect")], at=[0, 0, z])
    canvas = [arch_("cover", zm, L_, 1.50, 1.62, CV, 1.36, 1.62), grp("hoops", [arch_("h", 0, .14, 1.57, 1.69, CV, 1.38, 1.60)], at=[0, 0, zm], repeat=lin(1, 1, 5, 0, 0, (L_-.2)/4))]
    run_ = [pole("axle_f", (-.82, RF, .90), (.82, RF, .90), .055, WD2), pole("axle_r", (-.86, RR, -1.05), (.86, RR, -1.05), .06, WD2), pole("reach", (0, RF, .9), (0, RR, -1.05), .055, WD2),
            xz("bol_f", 0, .76, .90, 1.0, .34, .14, WD2, .02), xz("bol_r", 0, .84, -1.05, 1.1, .20, .16, WD2, .02), pole("tongue", (0, RF, .90), (0, .36, 3.55), .06, WD),
            grp("hounds", [pole("h", (.45, RF, .9), (0, .45, 2.3), .04, WD2)], mirror="x"), pole("yoke", (-.45, .38, 3.45), (.45, .38, 3.45), .045, WD)]
    w, p = woodwheels([(.86, .90, RF)], "#9a6a3c", t=.05)
    w2, p2 = woodwheels([(.90, -1.05, RR)], "#9a6a3c", t=.05)
    w2 = [{**l, "name": l["name"].replace("wheel_1", "wheel_3").replace("wheel_2", "wheel_4")} for l in w2]
    p2 = {f"wheel_{i+3}": {**v, "layers": [n[:-1]+str(i+3) for n in v["layers"]]} for i, v in enumerate(p2.values())}
    return ("Pioneer covered wagon with its tongue: plank box with stakes, white canvas tilt on five hoops open at both ends, driver's bench and footboard, spoked wheels, empty, no oxen",
            [layer("Wood", "lumber", [boxb, *rim, *seat, *run_], hollow=True), layer("Canvas_tilt", "canvas", canvas), *w, *w2], {"parts": {**p, **p2}, "setting": ["road"], "style": ["rustic"]})


# ================================================================== rickshaw
@piece("rickshaw")
def rickshaw():
    # hand-pulled: wheels 1.24 m, 2.9 m with shafts, 2.1 m high: red seat, black folding hood, two shafts and a cross bar
    K, RD, CR, BR, CH = "#514f57", "#a32e28", "#c24a38", "#6c3b25", "#c3c7cc"; R = .62; Z = -.25
    tub = grp("tub", [hull("o", [(.30, .70), (.30, 1.00), (-.55, 1.20), (-.66, .74), (-.2, .64)], .44, RD, .05), bx("in", -.37, .37, .86, 1.6, -.56, .36, K, mode="sub", round=.05)])
    floor = [box("floor", [0, .60, .50], [.80, .06, .50], BR, round=.2), grp("fside", [pole("s", (.40, .60, .72), (.40, .74, .22), .035, K)], mirror="x"), xz("lip", 0, .66, .74, .82, .14, .05, RD, .01)]
    seat = [xz("cushion", 0, .96, -.22, .74, .18, .50, CR, .08), box("back", [0, 1.30, -.52], [.78, .56, .14], CR, rotate=[-10, 0, 0], round=.6), lbox("side", .40, 1.12, -.34, .09, .24, .46, RD, .04)]
    hood = [grp("hood", [rsec("o", 1.80, 1.04, .50, .25, -.38, .94, K), rsec("i", 1.71, .93, .54, .23, -.38, 1.2, DK, mode="sub"), bx("cut", -1, 1, 1.78, 3, -2, 1, K, mode="intersect")]),
            grp("ribs", [grp("rib", [rsec("o", 1.80, 1.07, .53, .26, 0, .05, "#232226"), rsec("i", 1.71, .91, .54, .23, 0, .2, DK, mode="sub"), bx("cut", -1, 1, 1.78, 3, -1, 1, K, mode="intersect")], at=[0, 0, -.38], repeat=lin(1, 1, 4, 0, 0, .28))]),
            xz("flap", 0, 1.50, -.82, .96, .62, .05, K, .02)]
    bows = [grp("bows", [pole("a", (.47, 1.12, -.55), (.50, 1.80, -.82), .024, K), pole("b", (.47, 1.12, -.52), (.50, 1.80, -.36), .024, K), pole("c", (.47, 1.12, -.49), (.50, 1.80, .06), .024, K)], mirror="x")]
    shafts = [grp("shaft", [bent("s", [(.40, .66, -.30), (.40, .58, .60), (.38, .60, 1.10), (.36, .46, 1.95), (.36, .34, 2.20)], .032, K, f=.25)], mirror="x"), pole("cross", (-.36, .45, 1.95), (.36, .45, 1.95), .026, K),
              grp("foot", [pole("f", (.36, .36, 2.18), (.36, .02, 2.14), .022, BR)], mirror="x")]
    fend = [fender(Z, R, R+.03, R+.08, .50, .66, K, low=.12), grp("edge", [fender(Z, R, R+.075, R+.095, .645, .665, CH, low=.12)]), lbox("stay", .48, 1.12, Z-.2, .10, .05, .1, K)]
    run_ = [pole("axle", (-.64, R, Z), (.64, R, Z), .032, K), leaf("spring", .40, R+.02, Z, .5, K), grp("sup", [pole("v", (.40, R, Z), (.40, .72, Z), .028, K)], mirror="x")]
    ls, parts = [], {}
    for i, s in enumerate((1, -1), 1):
        x = s*.60; at = P(x, R, Z)
        ringx = lambda n, ro, ri, w, c: grp(n, [cyl("o", at, ro, w, c, axis="x"), cyl("i", at, ri, w+.1, c, axis="x", mode="sub")])
        ls += [layer(f"Rubber_wheel_{i}", "rubber", [ringx("tyre", R, R-.045, .055, TYRE)]),
               layer(f"Steel_wheel_{i}", "steel", [ringx("rim", R-.04, R-.07, .04, CH), *[box(f"spoke{j}", at, [.022, 2*(R-.055), .03], CH, rotate=[j*22.5, 0, 0]) for j in range(8)], cyl("hub", at, .065, .11, K, axis="x", round=.3)], rough=.3, metal=.6)]
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", at, [1, 0, 0])
    return ("Hand-pulled rickshaw 2.9 m: red padded seat in a red body, black folding hood on bows, two tall thin-spoked wheels with mudguards, long shafts with a cross bar",
            [layer("Lumber_body", "lumber", [tub, floor[2]], finish="painted", hollow=True), layer("Wood", "lumber", [floor[0]]), layer("Leather", "leather", seat), layer("Canvas_hood", "canvas", hood, hollow=True),
             layer("Steel", "steel", [*floor[1:2], *bows, *shafts, *fend, *run_], finish="painted"), *ls], {"parts": parts, "setting": ["road"], "aka": []})


# ================================================================== police motorcycle
@piece("police_motorcycle")
def police_motorcycle():
    # touring bike 2.45 x 1.0 x 1.5 m: big white fairing with screen, saddlebags, top box, lamps
    W, BL, K, CH = "#eceef1", "#2450ae", "#222327", "#c3c8ce"; R = .34; F, B = .84, -.78
    ls, parts = [], {}
    for i, (z, w) in enumerate(((F, .15), (B, .19)), 1):
        a, p = wheel(i, 0.0001, z, R, w, rim=CH, kind="alloy", rr=.68); ls += a; parts.update(p)
        m = ls[-1]; m["shapes"] += [cyl("disc", P(-w*.45, R, z), R*.45, .025, "#8a9096", axis="x")]
    white = [grp("fairing", [ball("nose", [0, .98, .58], [.66, .46, .40], W, blend=0), xz("wing", 0, .92, .50, .84, .28, .22, W, .10),
                             xz("dash", 0, 1.10, .47, .50, .14, .24, W, .07), ball("lower", [0, .80, .56], [.40, .30, .28], W, blend=.06)], blend=0),
             grp("tank", [ball("t", [0, .86, .14], [.38, .30, .66], W), ball("t2", [0, .84, .28], [.34, .30, .34], W, blend=.08)]),
             grp("fender_f", [cyl("o", [0, R, F], R+.085, .22, W, axis="x", round=.35), cyl("i", [0, R, F], R+.02, .4, W, axis="x", mode="sub"), box("keep", [0, R+.40, F-.02], [.4, .42, .90], W, mode="intersect", rotate=[8, 0, 0])]),
             grp("fender_r", [cyl("o", [0, R, B], R+.09, .26, W, axis="x", round=.3), cyl("i", [0, R, B], R+.02, .4, W, axis="x", mode="sub"), bx("keep", -.2, .2, R+.02, R+.5, B-.46, B+.30, W, mode="intersect")]),
             grp("bags", [xz("bag", .29, .66, -.92, .22, .34, .66, W, .09)], mirror="x"), xz("topbox", 0, 1.16, -1.04, .50, .28, .42, W, .10)]
    blue = [grp("stripe", [ball("s", [.255, .96, .60], [.17, .14, .44], BL)], mirror="x"), grp("bagline", [bx("l", .398, .410, .62, .70, -1.20, -.64, BL)], mirror="x"),
            grp("tankline", [ball("s", [.165, .87, .18], [.07, .09, .50], BL)], mirror="x")]
    black = [xz("seat", 0, .80, -.32, .30, .12, .52, K, .06), xz("pillion", 0, .89, -.66, .34, .13, .34, K, .06), box("rest", [0, 1.02, -.80], [.30, .22, .08], K, round=.6),
             xz("lid_seam", 0, 1.12, -1.04, .52, .035, .44, K, .015), grp("bagtop", [xz("t", .29, .84, -.92, .23, .05, .58, K, .02)], mirror="x"),
             rod("rack", (0, .98, -1.02), (0, .76, -.85), .04, K), xz("rear_frame", 0, .68, -.55, .22, .14, .62, K, .04),
             rod("down", (0, .72, .44), (0, .30, .28), .035, K), rod("cradle", (0, .30, .28), (0, .30, -.30), .035, K), rod("spine", (0, .80, .48), (0, .66, -.42), .045, K),
             rod("swing", (.13, .34, B), (.10, .40, -.22), .035, K, mirror="x"), rod("axle_r", (-.14, R, B), (.14, R, B), .025, K), rod("axle_f", (-.14, R, F), (.14, R, F), .025, K),
             grp("bars", [rod("h", (0, 1.13, .47), (.34, 1.16, .34), .022, K), rod("grip", (.33, 1.16, .34), (.48, 1.14, .30), .032, K, .5), rod("stalk", (.36, 1.16, .36), (.44, 1.30, .42), .016, K), xz("m", .45, 1.31, .42, .13, .08, .05, K, .02)], mirror="x"),
             grp("boards", [xz("b", .27, .30, .22, .16, .045, .30, K, .015), rod("p", (0, .30, .22), (.22, .30, .22), .025, K)], mirror="x"),
             rod("stand", (.10, .32, -.12), (.36, .012, -.20), .022, K, 1), cyl("foot", [.36, .012, -.20], .05, .024, K)]
    chrome = [grp("fork", [rod("f", (.11, R, F), (.11, .92, .60), .032, CH)], mirror="x"),
              xz("case", 0, .42, .00, .28, .26, .44, "#8d949b", .09), grp("jugs", [rod("j", (0, .46, .05), (0, .70, .18), .085, "#9aa1a8", .2), rod("j2", (0, .46, -.02), (0, .70, -.14), .085, "#9aa1a8", .2)]),
              grp("fins", [cyl("fin", [0, .60, .125], .11, .02, CH, rotate=[30, 0, 0]), cyl("fin2", [0, .60, -.085], .11, .02, CH, rotate=[-30, 0, 0])]),
              cyl("cover", [.15, .43, -.02], .12, .05, CH, axis="x", round=.4), cyl("air", [-.16, .57, .03], .11, .08, CH, axis="x", round=.4),
              grp("pipes", [bent("e", [(.12, .52, .22), (.19, .32, .30), (.21, .27, -.20), (.24, .34, -1.22)], .035, CH, f=.12)], mirror="x"),
              grp("mufflers", [rod("m", (.23, .31, -.55), (.25, .35, -1.28), .06, CH, .2)], mirror="x"),
              grp("guard", [bent("g", [(.08, .62, .42), (.32, .55, .42), (.32, .34, .40), (.08, .30, .36)], .022, CH, f=.08)], mirror="x"), rod("antenna", (.18, 1.0, -1.18), (.18, 1.60, -1.22), .013, K, 1)]
    screen_ = [grp("shield", [ball("o", [0, 1.18, .48], [.54, .62, .34], "#5b6b78"), ball("i", [0, 1.17, .45], [.51, .59, .31], "#5b6b78", mode="sub"), bx("keep", -.4, .4, 1.18, 1.52, .48, .80, "#5b6b78", mode="intersect")])]
    lm = [grp("headlamp", [cyl("ring", [0, .99, .775], .11, .07, CH, axis="z", round=.3), ball("l", [0, .99, .80], [.17, .17, .09], LENS)]),
          grp("spots", [ball("h", [.27, .86, .70], [.11, .11, .11], CH), ball("l", [.27, .86, .745], [.085, .085, .05], LENS)], mirror="x"),
          grp("blink", [ball("b", [.37, .96, .63], [.09, .08, .07], AMB)], mirror="x")]
    police = [ball("blue", [.40, 1.04, .57], [.10, .10, .10], "#2c62d8"), ball("red", [-.40, 1.04, .57], [.10, .10, .10], RED), lbox("tail", .29, .72, -1.255, .10, .09, .04, RED, .02), lbox("boxlamp", .16, 1.18, -1.255, .12, .08, .04, RED, .02),
              lbox("pod", .40, 1.00, .56, .07, .05, .08, K, .02)]
    return ("White police touring motorcycle 2.45 m: broad fairing with windscreen, red and blue lamps, blue stripes, saddlebags and top box, chrome engine and pipes",
            [steel(white), steel(blue, "Steel_blue"), layer("Clear_glass", "clear_glass", screen_), trim(black), layer("Aluminium_chrome", "aluminium", chrome, rough=.25, metal=.85), lamps_(lm+police), *ls],
            {"parts": parts, "setting": ["road"]})


run(__file__)
