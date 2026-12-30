"""Grow sheet 23, rows 1-2: sixteen cars (real size, front +z) and the feather boa again. python tools/designs/gr_23a.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
import numpy as np
from he01 import euler, curve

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
    arch_in = None   # half width inside which a low bonnet stays whole
    def arch(s, c=DK, extra=0):
        if s.arch_in: return [cyl(f"arch{i}", P(s.arch_in+.6, y, z), r+extra, 1.2, c, axis="x", mode="sub", mirror="x") for i, (z, y, r) in enumerate(s.arches)]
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


# ================================================================== sports car
@piece("sports_car")
def sports_car():
    # 4.5 x 1.95 x 1.2 m: wedge nose, cab forward of the middle, high haunches, side intakes
    C = "#d5261f"; R = .345
    s = Car(C, [(2.25, .24), (2.24, .42), (1.75, .64), (.85, .83), (-1.45, .99), (-2.17, .97), (-2.26, .6), (-2.12, .22), (1.98, .14)],
            [(2.26, .62), (1.9, .88), (1.2, .975), (-1.7, .975), (-2.27, .86)], cab=[(1.08, .72), (.02, 1.19), (-.45, 1.225), (-1.0, 1.17), (-2.0, .92), (-2.0, .7)], roofw=(.82, .84, 1.22, .55), soft=.12, csoft=.09,
            arches=((1.38, R, .40), (-1.28, R, .41)), side_win=([(.66, .88), (.05, 1.13), (-.45, 1.16), (-1.02, 1.06), (-.82, .93)],),
            screens=(((1.0, .80), (.08, 1.17), 1.28), ((-1.1, 1.14), (-1.6, 1.015), .9)))
    s.arch_in = .62
    s.cuts = [grp("intake", [ball("i", [.99, .60, -.68], [.24, .26, .72], BLK)], mirror="x", mode="sub", blend=.03),
              grp("mouths", [xz("m", .46, .27, 2.28, .50, .17, .3, BLK, .07)], mirror="x", mode="sub"), xz("mid", 0, .22, 2.3, .26, .07, .2, BLK, .03, mode="sub"),
              xz("tailcut", 0, .62, -2.32, 1.5, .24, .2, BLK, .05, mode="sub"),
              seam([(2.0, .5), (.95, .78), (.95, .9), (2.0, .62)], C) if False else grp("hoodline", [xz("h", .45, .9, 1.55, .012, .9, 1.0, BLK, .004)], mirror="x", mode="seam", blend=.01)]
    lamps = [s.skin("head", LENS, [grp("pair", [xz("l", .66, .62, 1.76, .17, .4, .52, LENS, .08, rotate=[0, 24, 0])], mirror="x")], .008),
             s.skin("tail", "#f04038", [pair(.45, .80, .77, .86, -2.6, -2.0, RED, .04)], .012)]
    trim = [s.skin("tailpanel", BLK, [region(-.9, .9, .72, .91, -2.6, -2.05, BLK, .03)], .004), xz("splitter", 0, .14, 2.02, 1.55, .05, .42, BLK, .02), xz("diffuser", 0, .24, -2.12, 1.4, .13, .2, BLK, .03),
            grp("skirt", [xz("k", .93, .19, .05, .08, .09, 1.75, BLK, .02)], mirror="x"), chassis(.62, .16, .55, -1.9, 1.9),
            grp("pipes", [cyl("p", [.28, .36, -2.22], .07, .16, CHR, axis="z")], mirror="x")] + mirrors(C, .93, .95, .72)
    door = [(.82, .3), (.82, .92), (.1, 1.13), (-.52, 1.15), (-.44, .3)]
    return ("Red mid-engined sports car 4.5 m: low wedge nose, swept windscreen, cabin set forward, high rear haunches with side air intakes, five-spoke wheels; doors open",
            *closed(s, .975, door, R, .28, [(.83, 1.38, R, .27), (.82, -1.28, .355, .31)], trim, lamps, hy=.80, steel=[xz("lip", 0, .99, -2.1, 1.55, .05, .17, C, .02)]))


# ================================================================== muscle car
@piece("muscle_car")
def muscle_car():
    # 4.9 x 1.96 x 1.32 m: long flat bonnet, short deck, fastback, two black stripes
    C = "#ee7a1c"; R = .36
    s = Car(C, [(2.42, .36), (2.45, .80), (2.36, .90), (.75, 1.0), (-1.7, 1.02), (-2.40, 1.0), (-2.47, .6), (-2.33, .30), (2.25, .28)],
            [(2.47, .92), (2.2, .975), (-2.2, .975), (-2.47, .9)], cab=[(.82, .92), (.10, 1.32), (-.72, 1.33), (-1.95, .99), (-1.95, .9)], roofw=(.98, .85, 1.33, .67), soft=.055, csoft=.06,
            arches=((1.52, R, .43), (-1.38, R, .43)), side_win=([(.45, 1.06), (.02, 1.25), (-.62, 1.26), (-.66, 1.06)], [(-.76, 1.06), (-.76, 1.25), (-1.3, 1.08), (-1.3, 1.06)]),
            screens=(((.76, .97), (.14, 1.31), 1.40), ((-.95, 1.26), (-1.72, 1.06), 1.2)))
    s.cuts = [xz("grille", 0, .67, 2.50, 1.76, .24, .2, BLK, .03, mode="sub"), xz("vent", 0, .40, 2.47, 1.0, .09, .14, BLK, .02, mode="sub")]
    stripes = [s.skin("stripes", BLK, [grp("two", [region(.14, .42, .84, 1.6, -2.6, 2.7, BLK, .005)], mirror="x")], .007, win=True),
               s.skin("rocker", BLK, [region(-1.2, 1.2, .40, .46, -.98, 1.1, BLK, .005)], .007)]
    lamps = [grp("eyes", [cyl("a", [.76, .67, 2.40], .085, .09, LENS, axis="z", round=.3), cyl("b", [.55, .67, 2.40], .085, .09, LENS, axis="z", round=.3)], mirror="x"),
             s.skin("tail", RED, [pair(.3, .85, .70, .86, -2.8, -2.3, RED, .02)], .008)]
    trim = [xz("slats", 0, .67, 2.385, 1.72, .025, .04, "#55595e", .01, repeat=lin(1, 3, 1, 0, .07, 0)), xz("bumper_f", 0, .50, 2.46, 1.94, .11, .16, CHR, .05), xz("bumper_r", 0, .55, -2.47, 1.94, .11, .16, CHR, .05),
            grp("scoop", [xz("sc", 0, 1.015, 1.35, .52, .11, .85, BLK, .045), xz("mouth", 0, 1.035, 1.8, .42, .05, .1, "#050506", .01, mode="sub")]),
            grp("spoiler", [xz("s", .7, 1.02, -2.27, .06, .12, .16, BLK, .02)], mirror="x"), xz("wing", 0, 1.09, -2.31, 1.76, .05, .24, BLK, .02), chassis(.6, .24, .7, -2.1, 2.0),
            grp("pipes", [cyl("p", [.55, .30, -2.42], .06, .2, CHR, axis="z")], mirror="x")] + mirrors(CHR, .94, 1.08, .55)
    door = [(.66, .40), (.66, 1.06), (.04, 1.27), (-.66, 1.28), (-.70, .40)]
    return ("Orange muscle car 4.9 m: very long flat bonnet with scoop, black double stripes, fastback roof, four round headlamps in a black grille, chrome bumpers and tail wing; doors open",
            *closed(s, .975, door, R, .3, [(.83, 1.52, R, .28), (.82, -1.38, R, .32)], trim+stripes, lamps, kind="star", rim="#b9bdc2", hy=.92))


# ================================================================== SUV
@piece("suv")
def suv():
    # 4.6 x 1.85 x 1.75 m: tall two-box, raked screen, upright tail, grey cladding, roof rails
    C = "#c3c8ce"; R = .37; G = "#4a4e54"
    s = Car(C, [(2.28, .46), (2.30, .88), (2.08, 1.01), (1.05, 1.16), (-2.22, 1.18), (-2.30, .95), (-2.25, .38), (2.10, .32)],
            [(2.31, .70), (2.05, .90), (1.6, .925), (-2.0, .925), (-2.31, .84)], cab=[(1.22, 1.05), (.38, 1.66), (-.3, 1.71), (-1.75, 1.67), (-2.27, 1.14), (-2.27, 1.0)], roofw=(1.12, .875, 1.70, .70), soft=.09, csoft=.09,
            arches=((1.40, R, .45), (-1.35, R, .45)), side_win=([(.82, 1.22), (.32, 1.57), (-.24, 1.60), (-.24, 1.22)], [(-.38, 1.22), (-.38, 1.60), (-1.25, 1.58), (-1.25, 1.22)], [(-1.38, 1.22), (-1.38, 1.57), (-1.72, 1.54), (-1.94, 1.26)]),
            screens=(((1.16, 1.12), (.45, 1.63), 1.46), ((-1.83, 1.60), (-2.19, 1.24), 1.3)))
    s.cuts = [xz("grille", 0, .80, 2.34, .84, .24, .16, BLK, .08, mode="sub"), seam([(-.31, .5), (-.31, 1.66), (-1.3, 1.62), (-1.25, .85), (-.95, .5)], C)]
    trim = [s.skin("cladding", G, [region(-1.2, 1.2, 0, .55, -2.6, 2.6, G, .01)], .012),
            s.skin("flares", G, [cyl("a", [0, R, 1.40], .53, 3, G, axis="x"), cyl("b", [0, R, -1.35], .53, 3, G, axis="x")], .022),
            xz("bar", 0, .80, 2.265, .80, .03, .05, CHR, .012), xz("bar2", 0, .73, 2.265, .72, .025, .05, CHR, .01), xz("emblem", 0, .80, 2.29, .16, .1, .04, CHR, .04),
            xz("intake", 0, .50, 2.28, 1.0, .16, .1, BLK, .05), chassis(.6, .25, .8, -2.0, 2.0),
            grp("rails", [bent("rail", [(.62, 1.66, .15), (.62, 1.79, -.1), (.62, 1.79, -1.45), (.62, 1.65, -1.72)], .028, DK, f=.12)], mirror="x")] + mirrors(C, .96, 1.22, .86)
    lamps = [s.skin("head", LENS, [grp("pair", [xz("l", .67, .90, 2.2, .42, .14, .5, LENS, .05, rotate=[0, 22, 0])], mirror="x")], .012),
             s.skin("tail", RED, [pair(.66, 1.0, .93, 1.22, -2.6, -2.12, RED, .05)], .012),
             s.skin("fog", "#dfe4e8", [pair(.62, .80, .48, .56, 2.0, 2.6, LENS, .03)], .02)]
    door = [(1.0, .5), (.98, 1.2), (.36, 1.63), (-.31, 1.66), (-.31, .5)]
    return ("Silver family SUV 4.6 m: tall two-box body, raked windscreen, three side windows, roof rails, grey wheel-arch and sill cladding; front doors open",
            *closed(s, .925, door, R, .27, [(.79, 1.40, R, .27), (.79, -1.35, R, .27)], trim, lamps, hy=1.05))


# ================================================================== pickup truck
@piece("pickup_truck")
def pickup_truck():
    # 5.35 x 1.97 x 1.86 m: double cab and an open load bed, black grille, side steps
    C = "#1f62c0"; R = .42
    s = Car(C, [(2.65, .62), (2.68, 1.10), (2.48, 1.22), (1.15, 1.32), (-2.62, 1.32), (-2.66, .62), (-2.55, .50), (2.50, .48)],
            [(2.70, .82), (2.4, .97), (-2.55, .975), (-2.68, .94)], cab=[(1.28, 1.22), (.62, 1.84), (.3, 1.87), (-.72, 1.85), (-.84, 1.78), (-.90, 1.2)], roofw=(1.28, .91, 1.86, .73), soft=.07, csoft=.085,
            arches=((1.75, R, .53), (-1.62, R, .53)), side_win=([(.95, 1.38), (.52, 1.75), (.12, 1.76), (.12, 1.38)], [(-.02, 1.38), (-.02, 1.76), (-.66, 1.75), (-.70, 1.38)]),
            screens=(((1.22, 1.34), (.66, 1.80), 1.52), ((-.87, 1.40), (-.86, 1.74), 1.35)))
    s.cuts = [xz("bed", 0, 1.35, -1.76, 1.72, 1.0, 1.56, "#232a36", .03, mode="sub"), xz("grille", 0, .93, 2.73, 1.16, .40, .2, BLK, .07, mode="sub"),
              seam([(-.06, .6), (-.06, 1.9), (-.80, 1.9), (-.84, .6)], C), grp("bedgap", [xz("g", 0, 1.0, -.93, 2.4, 1.4, .014, BLK, .005)], mode="seam", blend=.014),
              seam([(-2.45, .7), (-2.45, 1.28), (-2.8, 1.28), (-2.8, .7)], C)]
    trim = [s.skin("flares", DK, [cyl("a", [0, R, 1.75], .62, 3, DK, axis="x"), cyl("b", [0, R, -1.62], .62, 3, DK, axis="x")], .03),
            xz("slat", 0, .93, 2.64, 1.12, .055, .05, "#4a4e54", .02, repeat=lin(1, 3, 1, 0, .12, 0)), xz("emblem", 0, .93, 2.68, .2, .1, .04, CHR, .04),
            xz("bumper_f", 0, .63, 2.56, 1.86, .26, .26, DK, .09), xz("skid", 0, .54, 2.66, .9, .1, .1, CHR, .03), xz("bumper_r", 0, .62, -2.70, 1.9, .18, .2, DK, .06),
            grp("step", [xz("s", .99, .45, .08, .17, .07, 2.0, BLK, .03), rod("arm", (.6, .48, .7), (.95, .45, .7), .03, DK), rod("arm2", (.6, .48, -.6), (.95, .45, -.6), .03, DK)], mirror="x"),
            grp("bedrail", [xz("r", .92, 1.33, -1.76, .09, .05, 1.66, DK, .02)], mirror="x"), chassis(.55, .36, .9, -2.4, 2.5)] + mirrors(DK, 1.02, 1.42, .98)
    lamps = [s.skin("head", LENS, [pair(.62, 1.1, .94, 1.12, 2.4, 2.9, LENS, .05)], .012), s.skin("tail", RED, [pair(.80, 1.1, .90, 1.25, -2.9, -2.56, RED, .03)], .012)]
    door = [(1.14, .6), (1.12, 1.36), (.60, 1.80), (-.06, 1.81), (-.06, .6)]
    return ("Blue double-cab pickup truck 5.35 m: high bonnet, broad black grille, open load bed with tailgate, big arches, side steps; front doors open",
            *closed(s, .975, door, R, .31, [(.83, 1.75, R, .31), (.83, -1.62, R, .31)], trim, lamps, rim="#55595f", hy=1.22))


# ================================================================== minivan
@piece("minivan")
def minivan():
    # 5.1 x 1.98 x 1.76 m: one-box, short sloping nose, very long roof, sliding door rail
    C = "#c6b89a"; R = .35
    s = Car(C, [(2.55, .34), (2.55, .66), (2.12, .93), (1.35, 1.07), (-2.44, 1.14), (-2.55, .82), (-2.50, .34), (2.35, .25)],
            [(2.56, .66), (2.25, .92), (1.6, .98), (-2.3, .975), (-2.56, .88)], cab=[(1.85, .92), (.55, 1.67), (0, 1.75), (-1.85, 1.70), (-2.47, 1.12), (-2.47, .95)], roofw=(1.06, .93, 1.74, .74), soft=.13, csoft=.12,
            arches=((1.62, R, .42), (-1.50, R, .42)), side_win=([(1.36, 1.17), (.56, 1.60), (.08, 1.64), (.08, 1.17)], [(-.08, 1.17), (-.08, 1.64), (-1.12, 1.63), (-1.12, 1.17)], [(-1.26, 1.17), (-1.26, 1.62), (-1.90, 1.56), (-2.16, 1.20)]),
            screens=(((1.76, 1.03), (.66, 1.66), 1.52), ((-1.98, 1.63), (-2.40, 1.24), 1.35)))
    s.cuts = [seam([(.04, .38), (.04, 1.68), (-1.18, 1.68), (-1.18, .38)], C), grp("rail", [xz("r", .98, 1.07, -1.72, .07, .035, 1.0, BLK, .012)], mirror="x", mode="sub"),
              xz("grille", 0, .73, 2.60, .80, .14, .18, BLK, .06, mode="sub"), xz("air", 0, .42, 2.60, 1.1, .12, .18, BLK, .05, mode="sub")]
    trim = [s.skin("mouth", BLK, [region(-.40, .40, .66, .80, 2.2, 2.9, BLK, .06), region(-.55, .55, .36, .48, 2.2, 2.9, BLK, .05)], .008), xz("bar", 0, .73, 2.53, .72, .03, .06, CHR, .012), xz("emblem", 0, .76, 2.54, .14, .1, .05, CHR, .04), chassis(.62, .2, .8, -2.2, 2.2),
            grp("rails", [bent("rail", [(.64, 1.69, .1), (.64, 1.82, -.2), (.64, 1.81, -1.55), (.64, 1.67, -1.85)], .026, DK, f=.12)], mirror="x"),
            s.skin("sill", "#8d8370", [region(-1.2, 1.2, 0, .40, -1.05, 1.15, DK, .01)], .012)] + mirrors(C, 1.01, 1.17, 1.33)
    lamps = [s.skin("head", LENS, [grp("pair", [xz("l", .68, .82, 2.32, .28, .15, .75, LENS, .07, rotate=[0, 30, 0])], mirror="x")], .012),
             s.skin("tail", RED, [pair(.70, 1.1, .95, 1.30, -2.9, -2.32, RED, .06)], .012)]
    door = [(1.50, .4), (1.45, 1.15), (.56, 1.66), (.04, 1.68), (.04, .4)]
    return ("Champagne minivan 5.1 m: rounded one-box shape with short nose and long roof, sliding side door with its rail, three side windows, roof rails; front doors open",
            *closed(s, .98, door, R, .25, [(.85, 1.62, R, .25), (.85, -1.50, R, .25)], trim, lamps, hy=1.0))


# ================================================================== hatchback
@piece("hatchback")
def hatchback():
    # 3.8 x 1.68 x 1.52 m: short bonnet, tall rounded cabin, sawn-off tail
    C = "#f2c81c"; R = .31
    s = Car(C, [(1.90, .36), (1.90, .66), (1.55, .86), (1.05, .96), (-1.80, 1.05), (-1.90, .78), (-1.82, .28), (1.70, .24)],
            [(1.92, .50), (1.68, .74), (1.2, .83), (-1.6, .835), (-1.92, .72)], cab=[(1.22, .86), (.24, 1.48), (-.3, 1.53), (-1.22, 1.48), (-1.86, 1.04), (-1.86, .9)], roofw=(.98, .80, 1.52, .62), soft=.16, csoft=.13,
            arches=((1.22, R, .375), (-1.20, R, .375)), side_win=([(.82, 1.06), (.22, 1.39), (-.25, 1.42), (-.25, 1.06)], [(-.38, 1.06), (-.38, 1.42), (-1.10, 1.39), (-1.34, 1.08)]),
            screens=(((1.15, .94), (.32, 1.45), 1.30), ((-1.36, 1.42), (-1.80, 1.12), 1.05)))
    s.cuts = [xz("mouth", 0, .46, 1.95, .86, .20, .16, BLK, .09, mode="sub"), xz("slot", 0, .71, 1.95, .36, .06, .16, BLK, .025, mode="sub"), seam([(-.31, .4), (-.31, 1.48), (-1.2, 1.43), (-1.0, .8), (-.82, .4)], C)]
    trim = [s.skin("mouth", BLK, [region(-.40, .40, .37, .55, 1.6, 2.3, BLK, .085), region(-.20, .20, .66, .72, 1.6, 2.3, BLK, .025)], .008), xz("emblem", 0, .75, 1.87, .12, .09, .05, CHR, .04), chassis(.52, .2, .7, -1.6, 1.6),
            xz("spoiler", 0, 1.45, -1.35, 1.05, .05, .24, C, .02), rod("antenna", (0, 1.5, -.95), (0, 1.74, -1.14), .02, DK, round_=1)] + mirrors(C, .88, 1.08, .80)
    lamps = [s.skin("head", LENS, [grp("pair", [xz("l", .56, .735, 1.74, .26, .12, .55, LENS, .06, rotate=[0, 30, 0])], mirror="x")], .012),
             s.skin("tail", RED, [pair(.56, 1.0, .88, 1.16, -2.2, -1.66, RED, .08)], .012)]
    door = [(.92, .40), (.90, 1.04), (.24, 1.46), (-.31, 1.48), (-.31, .40)]
    return ("Yellow small hatchback 3.8 m: short sloping bonnet with big oval headlamps, tall rounded cabin, steep tailgate with a lip spoiler; front doors open",
            *closed(s, .835, door, R, .2, [(.72, 1.22, R, .21), (.72, -1.20, R, .21)], trim, lamps, hy=.92))


# ================================================================== mini car (classic)
@piece("mini_car")
def mini_car():
    # 3.05 x 1.44 x 1.36 m: upright little box, tiny wheels at the corners, round lamps, chrome oval grille
    C = "#c8261f"; R = .26
    s = Car(C, [(1.46, .30), (1.50, .62), (1.34, .74), (.66, .86), (-1.40, .88), (-1.52, .62), (-1.45, .23), (1.36, .22)],
            [(1.52, .50), (1.34, .68), (.9, .70), (-1.3, .70), (-1.53, .60)], cab=[(.70, .82), (.46, 1.31), (.30, 1.36), (-1.08, 1.36), (-1.24, 1.30), (-1.46, .82)], roofw=(.88, .68, 1.35, .59), soft=.09, csoft=.075,
            arches=((1.06, R, .32), (-1.02, R, .32)), side_win=([(.47, .95), (.33, 1.24), (-.27, 1.25), (-.27, .95)], [(-.40, .95), (-.40, 1.25), (-1.05, 1.24), (-1.22, .95)]),
            screens=(((.68, .91), (.48, 1.28), 1.13), ((-1.28, 1.20), (-1.41, .95), .95)), blend=.02)
    s.cuts = [grp("belt", [xz("b", 0, .885, -.1, 1.7, .012, 3.3, BLK, .003)], mode="seam", blend=.01)]
    trim = [ball("grille", [0, .55, 1.45], [.66, .25, .16], CHR), xz("slats", 0, .55, 1.53, .54, .018, .02, "#666a70", .006, repeat=lin(1, 3, 1, 0, .05, 0)),
            bent("bumper_f", [(.68, .33, 1.36), (.45, .33, 1.54), (-.45, .33, 1.54), (-.68, .33, 1.36)], .032, CHR, f=.15), bent("bumper_r", [(.66, .36, -1.40), (.45, .36, -1.55), (-.45, .36, -1.55), (-.66, .36, -1.40)], .032, CHR, f=.15),
            grp("overrider", [rod("o", (.34, .31, 1.555), (.34, .45, 1.555), .024, CHR, round_=1)], mirror="x"), chassis(.45, .18, .6, -1.3, 1.3),
            s.skin("drip", CHR, [region(-1, 1, 1.29, 1.31, -1.2, .42, CHR, .002)], .014)] + mirrors(CHR, .74, .98, .50, CHR)
    lamps = [grp("eye", [ball("l", [.50, .66, 1.42], [.21, .21, .16], LENS), grp("ring", [cyl("o", [.50, .66, 1.43], .125, .07, CHR, axis="z", round=.3), cyl("i", [.50, .66, 1.43], .093, .2, CHR, axis="z", mode="sub")])], mirror="x"),
             grp("blink", [ball("b", [.60, .46, 1.46], [.09, .07, .06], AMB)], mirror="x"), grp("tail", [xz("t", .60, .62, -1.49, .09, .18, .07, RED, .03)], mirror="x")]
    door = [(.64, .30), (.62, .90), (.40, 1.31), (-.33, 1.32), (-.33, .30)]
    return ("Classic red mini car 3 m: upright little body, tiny wheels pushed to the corners, round headlamps, chrome oval grille and bumpers; doors open",
            *closed(s, .70, door, R, .17, [(.615, 1.06, R, .17), (.615, -1.02, R, .17)], trim, lamps, kind="cap", hy=.80))


# ================================================================== smart car
@piece("smart_car")
def smart_car():
    # 2.7 x 1.57 x 1.56 m: two seats, egg profile, dark safety cell band and black roof
    C = "#eef0f1"; R = .30; G = "#4b4f56"
    s = Car(C, [(1.35, .36), (1.34, .66), (1.12, .86), (.72, .98), (-1.22, 1.08), (-1.36, .76), (-1.28, .27), (1.18, .25)],
            [(1.36, .48), (1.16, .70), (.7, .785), (-1.05, .785), (-1.36, .66)], cab=[(1.02, .86), (.22, 1.50), (-.35, 1.58), (-.95, 1.50), (-1.34, 1.02), (-1.34, .9)], roofw=(1.0, .765, 1.57, .60), soft=.18, csoft=.15,
            arches=((.93, R, .36), (-.93, R, .36)), side_win=([(.60, 1.08), (.16, 1.42), (-.28, 1.45), (-.55, 1.30), (-.52, 1.05)],),
            screens=(((.95, .96), (.28, 1.46), 1.18), ((-1.04, 1.40), (-1.30, 1.10), 1.0)))
    cell = [(.02, 1.62), (-.36, 1.62), (-.82, 1.35), (-.80, .74), (-.45, .38), (.62, .38), (.62, .50), (-.36, .50), (-.64, .80), (-.66, 1.30), (-.34, 1.50), (.02, 1.52)]
    band = []
    for i, (a, b) in enumerate((((.04, 1.55), (-.36, 1.55)), ((-.34, 1.56), (-.74, 1.31)), ((-.72, 1.34), (-.72, .76)), ((-.72, .78), (-.42, .44)), ((-.43, .44), (.66, .44)))):
        dz, dy = b[0]-a[0], b[1]-a[1]
        band.append(box(f"b{i}", P(0, (a[1]+b[1])/2, (a[0]+b[0])/2), P(2.2, .11, math.hypot(dz, dy)+.08), G, rotate=[round(-math.degrees(math.atan2(dy, dz)), 2), 0, 0]))
    s.cuts = [xz("mouth", 0, .53, 1.40, .62, .10, .16, BLK, .045, mode="sub"), xz("air", 0, .36, 1.40, .8, .09, .16, BLK, .04, mode="sub")]
    trim = [s.skin("cell", G, band, .008), s.skin("roof", BLK, [region(-.8, .8, 1.505, 1.9, -.95, .25, BLK, .02)], .01),
            s.skin("bumpers", G, [region(-1, 1, 0, .40, -1.6, 1.6, G, .01)], .012), s.skin("mouth", BLK, [region(-.30, .30, .49, .59, 1.0, 1.7, BLK, .045)], .008), chassis(.45, .2, .7, -1.1, 1.1),
            rod("antenna", (.3, 1.53, -.75), (.3, 1.78, -.9), .016, DK, round_=1)] + mirrors(C, .83, 1.10, .62)
    lamps = [s.skin("head", LENS, [grp("pair", [ball("l", [.52, .77, 1.19], [.23, .24, .46], LENS)], mirror="x")], .014),
             s.skin("tail", RED, [pair(.55, 1.0, .78, 1.08, -1.6, -1.18, RED, .1)], .012)]
    door = [(.74, .50), (.72, 1.08), (.18, 1.48), (-.36, 1.50), (-.62, 1.30), (-.60, .80), (-.34, .50)]
    return ("White two-seat city car 2.7 m: very short egg-shaped body, grey safety cell sweeping round the door, black roof, wheels at the corners; doors open",
            *closed(s, .785, door, R, .19, [(.67, .93, R, .19), (.67, -.93, R, .21)], trim, lamps, hy=.93))


# ================================================================== electric car
@piece("electric_car")
def electric_car():
    # 4.3 x 1.82 x 1.56 m: smooth one-bow profile, no grille, glass roofline flowing to a high tail, aero wheels
    C = "#1fa8b8"; R = .35
    s = Car(C, [(2.13, .34), (2.12, .60), (1.80, .82), (1.20, .98), (-2.00, 1.12), (-2.14, .82), (-2.06, .28), (1.95, .22)],
            [(2.15, .60), (1.85, .82), (1.3, .905), (-1.8, .905), (-2.15, .80)], cab=[(1.58, .84), (.35, 1.50), (-.3, 1.57), (-1.1, 1.51), (-2.08, 1.10), (-2.08, .9)], roofw=(1.02, .85, 1.56, .65), soft=.17, csoft=.14,
            arches=((1.40, R, .425), (-1.38, R, .425)), side_win=([(1.10, 1.10), (.36, 1.43), (-.25, 1.47), (-.25, 1.10)], [(-.38, 1.10), (-.38, 1.47), (-1.05, 1.42), (-1.55, 1.17), (-1.45, 1.12)]),
            screens=(((1.48, .96), (.45, 1.49), 1.40), ((-1.40, 1.40), (-1.95, 1.17), 1.05)))
    s.cuts = [xz("air", 0, .38, 2.18, 1.1, .11, .2, BLK, .05, mode="sub"), seam([(-.31, .4), (-.31, 1.52), (-1.1, 1.46), (-1.2, .9), (-.95, .4)], C)]
    trim = [s.skin("mouth", BLK, [region(-.52, .52, .34, .45, 1.8, 2.5, BLK, .05)], .014), s.skin("roof", BLK, [region(-.9, .9, 1.485, 1.9, -1.3, .28, BLK, .03)], .01), s.skin("sill", DK, [region(-1.1, 1.1, 0, .33, -2.4, 2.4, DK, .01)], .012),
            xz("spoiler", 0, 1.415, -1.36, 1.0, .05, .26, BLK, .02), chassis(.58, .2, .8, -1.8, 1.8),
            s.skin("strip", "#dff6f8", [region(-.45, .45, .735, .765, 1.6, 2.4, LENS, .005)], .008)] + mirrors(C, .96, 1.12, 1.06)
    lamps = [s.skin("head", LENS, [grp("pair", [xz("l", .62, .74, 1.96, .46, .085, .5, LENS, .035, rotate=[0, 26, 0])], mirror="x")], .012),
             s.skin("tail", RED, [region(-1.0, 1.0, 1.00, 1.07, -2.5, -1.85, RED, .02)], .01)]
    door = [(1.12, .40), (1.08, 1.08), (.36, 1.49), (-.31, 1.52), (-.31, .40)]
    return ("Teal electric car 4.3 m: smooth rounded one-box profile with no grille, slim lamps, black glass roof, flush aero wheels; front doors open",
            *closed(s, .905, door, R, .22, [(.785, 1.40, R, .23), (.785, -1.38, R, .23)], trim, lamps, kind="aero", hy=.94, rim="#c3c9cf"))


# ================================================================== rally car
@piece("rally_car")
def rally_car():
    # 4.4 x 1.82 x 1.55 m: hot hatch with flared arches, big rear wing, scoops, extra lamps, mud flaps, blue livery
    C = "#f0f1f2"; R = .33; B = "#1d5cc0"
    s = Car(C, [(2.18, .34), (2.20, .72), (1.85, .89), (.95, 1.0), (-2.03, 1.04), (-2.20, .74), (-2.10, .27), (2.02, .22)],
            [(2.22, .66), (1.95, .87), (-1.85, .88), (-2.22, .82)], cab=[(1.10, .90), (.28, 1.43), (-.25, 1.48), (-1.25, 1.42), (-1.92, 1.02), (-1.92, .9)], roofw=(1.02, .83, 1.47, .65), soft=.09, csoft=.09,
            arches=((1.38, R, .41), (-1.30, R, .41)), side_win=([(.68, 1.10), (.24, 1.36), (-.22, 1.38), (-.22, 1.10)], [(-.35, 1.10), (-.35, 1.38), (-1.14, 1.35), (-1.42, 1.11)]),
            screens=(((1.04, .98), (.36, 1.42), 1.36), ((-1.40, 1.36), (-1.84, 1.09), 1.1)))
    s.cuts = [xz("grille", 0, .72, 2.24, .76, .13, .16, BLK, .03, mode="sub"), xz("air", 0, .42, 2.24, 1.2, .22, .2, BLK, .05, mode="sub")]
    livery = [s.skin("flank", B, [grp("pair", [box("a", P(.9, .62, -.62), [.5, 1.3, .30], B, rotate=[-32, 0, 0]), box("b", P(.9, .62, -1.08), [.5, 1.3, .16], B, rotate=[-32, 0, 0]), xz("c", .9, .48, .35, .5, .14, 1.7, B, .01)], mirror="x")], .006, win=True),
              s.skin("hood", B, [grp("pair", [xz("h", .56, 1.0, 1.55, .17, .4, 1.5, B, .01, rotate=[0, 8, 0])], mirror="x")], .006),
              s.skin("flash", B, [region(.05, .45, 1.40, 1.7, -1.3, .25, B, .02)], .007, win=True)]
    trim = [s.skin("flares", C, [cyl("a", [0, R, 1.38], .50, 3, C, axis="x"), cyl("b", [0, R, -1.30], .50, 3, C, axis="x")], .035),
            xz("hood_scoop", 0, .985, 1.40, .44, .09, .50, C, .04), xz("mouth", 0, 1.0, 1.66, .34, .045, .06, BLK, .015), xz("roof_scoop", 0, 1.50, .02, .34, .09, .40, C, .04), xz("roof_mouth", 0, 1.505, .23, .24, .045, .05, BLK, .015),
            grp("wing", [xz("stay", .50, 1.50, -1.48, .06, .28, .14, BLK, .02), xz("plate", .78, 1.66, -1.56, .04, .22, .36, BLK, .012)], mirror="x"), xz("blade", 0, 1.66, -1.56, 1.56, .05, .30, BLK, .02),
            xz("splitter", 0, .24, 2.08, 1.66, .06, .34, BLK, .02), grp("flaps", [xz("f", .80, .30, 1.0, .24, .30, .03, RED, .01), xz("r", .80, .30, -1.68, .26, .32, .03, RED, .01)], mirror="x"),
            chassis(.55, .22, .75, -1.9, 1.9), cyl("pipe", [.45, .32, -2.16], .07, .2, CHR, axis="z")] + mirrors(B, .94, 1.12, .76)
    lamps = [s.skin("head", LENS, [pair(.46, .9, .74, .87, 1.9, 2.4, LENS, .05)], .012), s.skin("tail", RED, [pair(.55, 1.0, .84, 1.02, -2.5, -1.9, RED, .05)], .012),
             grp("pods", [cyl("can", [.42, .53, 2.22], .095, .12, DK, axis="z", round=.3), cyl("lens", [.42, .53, 2.28], .075, .03, "#f6efc8", axis="z", round=.3)], mirror="x")]
    door = [(.84, .36), (.80, 1.06), (.26, 1.41), (-.28, 1.43), (-.28, .36)]
    return ("White rally car 4.4 m with blue livery: flared arches, bonnet and roof scoops, tall rear wing, extra lamps in the bumper, red mud flaps; front doors open",
            *closed(s, .88, door, R, .24, [(.77, 1.38, R, .25), (.77, -1.30, R, .25)], trim+livery, lamps, rim="#e8eaec", hy=.96))


# ================================================================== stock car
@piece("stock_car")
def stock_car():
    # 5.0 x 2.0 x 1.33 m: low smooth racing saloon, skirts to the ground, blade spoiler, no doors, window net
    C = "#1f6b45"; R = .35
    s = Car(C, [(2.50, .22), (2.50, .48), (1.95, .76), (.95, .92), (-1.90, 1.02), (-2.45, 1.0), (-2.52, .55), (-2.38, .22), (2.34, .13)],
            [(2.53, .70), (2.2, .95), (1.4, 1.0), (-2.1, 1.0), (-2.53, .92)], cab=[(1.12, .80), (.14, 1.31), (-.62, 1.33), (-1.85, 1.0), (-1.85, .85)], roofw=(.96, .84, 1.32, .64), soft=.13, csoft=.11,
            arches=((1.50, R, .41), (-1.42, R, .41)), side_win=([(.58, 1.01), (.08, 1.23), (-.52, 1.24), (-.55, 1.01)], [(-.66, 1.01), (-.66, 1.24), (-1.2, 1.11), (-1.25, 1.02)]),
            screens=(((1.03, .90), (.20, 1.28), 1.36), ((-.86, 1.25), (-1.68, 1.05), 1.15)))
    s.cuts = [xz("grille", 0, .42, 2.56, .70, .09, .16, BLK, .04, mode="sub"), grp("air", [xz("a", .62, .27, 2.54, .42, .13, .18, BLK, .05)], mirror="x", mode="sub"), xz("mid", 0, .25, 2.56, .66, .14, .18, BLK, .04, mode="sub"),
              seam([(.9, .25), (.7, .98), (-.6, 1.02), (-.75, .25)], C)]
    trim = [grp("spoiler", [xz("blade", 0, 1.085, -2.40, 1.82, .17, .05, BLK, .015, rotate=[-20, 0, 0])]), grp("end", [xz("e", .90, 1.05, -2.34, .05, .13, .22, BLK, .012)], mirror="x"),
            s.skin("band", "#eef0ee", [region(-1.2, 1.2, .50, .56, -2.6, 2.7, LENS, .005)], .006, win=True), xz("splitter", 0, .14, 2.34, 1.72, .05, .36, BLK, .02), grp("skirt", [xz("k", .95, .17, .02, .10, .12, 2.1, C, .03)], mirror="x"),
            chassis(.6, .18, .7, -2.1, 2.1), rod("post", (0, .95, .99), (0, 1.29, .24), .012, DK),
            grp("net", [rod("v", (.855, 1.02, .40), (.73, 1.24, .12), .014, BLK), rod("v2", (.87, 1.0, .05), (.74, 1.25, -.10), .014, BLK), rod("v3", (.87, 1.0, -.35), (.74, 1.25, -.42), .014, BLK), rod("h", (.83, 1.09, .42), (.83, 1.09, -.54), .014, BLK), rod("h2", (.785, 1.17, .22), (.785, 1.17, -.54), .014, BLK)]),
            grp("pipes", [cyl("p", [.96, .24, -.55], .05, .3, CHR, axis="z")], mirror="x")]
    lamps = [s.skin("head", "#cfd6d8", [grp("pair", [xz("l", .66, .60, 2.22, .34, .10, .55, LENS, .048, rotate=[0, 34, 0])], mirror="x")], .007), s.skin("tail", RED, [pair(.34, .88, .70, .86, -2.8, -2.3, RED, .05)], .007)]
    return ("Green stock car 5 m: low smooth racing body with skirts near the ground, painted-on lamp stickers, window net, blade spoiler, black racing wheels; no opening doors",
            *closed(s, 1.0, None, R, .3, [(.85, 1.50, R, .3), (.85, -1.42, R, .3)], trim, lamps, rim="#3a3235"))


# ================================================================== 1920s saloon
def fender(z, R, c, x0, x1, back=-.62, front=.72, n="fender"):
    """Arched mudguard over a wheel at (z, R): a thick band of a circle, cut off below."""
    xm, w = (x0+x1)/2, x1-x0
    return grp(n, [cyl("o", [xm, R, z], R+.13, w, c, axis="x", round=.12), cyl("i", [xm, R, z], R+.055, w+.2, c, axis="x", mode="sub"),
                   box("keep", P(xm, R+1.0-R*.30, z+(front+back)/2*(R+.13)), P(w+.1, 2.0, (front-back)*(R+.13)+.12), c, mode="intersect")], mirror="x")

@piece("old_car")
def old_car():
    # about 4.1 x 1.75 x 1.86 m: 1920s two-door saloon, upright radiator, separate wings and running boards, dark roof
    C, K, ROOF = "#1d3f7c", "#17191f", "#2a2d33"; R = .41
    cabin = lambda g, c: grp("cab", [side("p", [(.62, .50), (.62, 1.22), (.50, 1.72), (-1.50, 1.74), (-1.66, 1.55), (-1.68, .80), (-1.50, .50)], c, g, .05)] + plan([(.66, .66), (.3, .72), (-1.7, .72)], c, g, .05))
    wins = [[(.40, 1.20), (.34, 1.60), (-.06, 1.60), (-.06, 1.20)], [(-.20, 1.20), (-.20, 1.60), (-.72, 1.60), (-.72, 1.20)], [(-.86, 1.20), (-.86, 1.60), (-1.42, 1.60), (-1.42, 1.20)]]
    def panes(c, g, **k): return grp("panes", [side(f"w{i}", w, c, g, .02) for i, w in enumerate(wins)] + [slab("front", (.60, 1.27), (.52, 1.64), 1.20+2*g, c, t=.22), xz("rear", 0, 1.43, -1.66, .80+2*g, .30+2*g, .24, c, .08)], **k)
    bonnet = grp("bonnet", [side("p", [(1.56, .60), (1.56, 1.14), (.55, 1.22), (.55, .60)], C, 0, .02)] + plan([(1.58, .31), (.55, .53)], C, 0, .13) + [grp("vents", [xz("v", .42, .90, .80, .2, .34, .022, BLK, .008, rotate=[0, 12, 0])], repeat=lin(1, 1, 7, 0, 0, .085), mode="seam", blend=.012) if False else
              grp("vents", [xz("v", 0, .90, 1.05, 1.4, .30, .022, BLK, .008)], repeat=lin(1, 1, 7, 0, 0, .09), mode="seam", blend=.012), xz("hinge", 0, 1.25, 1.0, .016, .14, 1.3, BLK, .005, mode="seam", blend=.01)])
    body = [grp("saloon", [cabin(0, C), panes(hexa(C, .6), 0, mode="sub"), grp("doorline", [side("d", [(.50, .62), (.50, 1.66), (-.78, 1.66), (-.78, .62)], BLK)], mode="seam", blend=.012)]), bonnet,
            cyl("cowl", [0, 1.06, .57], .03, 1.0, C, axis="x")]
    roof = [grp("roof", [side("p", [(.66, 1.70), (.58, 1.83), (-1.45, 1.87), (-1.70, 1.74), (-1.70, 1.68)], ROOF, 0, .06)] + plan([(.68, .70), (.3, .755), (-1.72, .755)], ROOF, 0, .06))]
    black = [fender(1.22, R, K, .58, .90, -.95, .78), fender(-1.15, R, K, .58, .90, -.70, .92, "rear_fender"),
             grp("board", [xz("b", .76, .42, .02, .30, .05, 1.50, K, .015), box("sweep", P(.74, .62, .80), [.26, .06, .56], K, rotate=[44, 0, 0], round=.3)], mirror="x"),
             grp("apron", [xz("a", .56, .53, .02, .12, .22, 1.7, K, .02)], mirror="x"), chassis(.45, .36, .66, -1.6, 1.55),
             rod("axle_f", (-.75, R, 1.22), (.75, R, 1.22), .035, K), rod("axle_r", (-.75, R, -1.15), (.75, R, -1.15), .035, K),
             grp("dumb", [rod("iron", (.3, .5, 1.55), (.3, .50, 1.96), .028, K)], mirror="x"), rod("bar", (-.62, 1.0, 1.70), (.62, 1.0, 1.70), .022, K), rod("post", (0, .5, 1.62), (0, 1.0, 1.70), .03, K)]
    radiator = [grp("rad", [side("p", [(1.66, .52), (1.66, 1.18), (1.60, 1.24), (1.53, 1.24), (1.53, .52)], CHR, 0, .02), bx("w", -.32, .32, 0, 2, 1.4, 1.8, CHR, mode="intersect", round=0), xz("core", 0, .86, 1.68, .50, .60, .1, BLK, .05, mode="sub")]),
                xz("bars", 0, .86, 1.63, .025, .60, .03, "#777c82", .008, repeat=lin(9, 1, 1, .055, 0, 0)), cyl("cap", [0, 1.27, 1.60], .045, .08, CHR, round=.4),
                rod("bumper", (-.86, .50, 1.98), (.86, .50, 1.98), .03, CHR), rod("bumper2", (-.86, .39, 1.98), (.86, .39, 1.98), .03, CHR), grp("ends", [rod("e", (.66, .38, 1.98), (.66, .51, 1.98), .03, CHR)], mirror="x"),
                grp("handle", [rod("h", (.735, 1.08, -.66), (.735, 1.08, -.52), .022, CHR, round_=1)], mirror="x")]
    lamps = [grp("lamp", [ball("shell", [.46, 1.0, 1.70], [.24, .24, .20], CHR), ball("lens", [.46, 1.0, 1.785], [.17, .17, .05], "#f4f1e2")], mirror="x"), grp("tail", [cyl("t", [.55, .80, -1.74], .06, .08, RED, axis="z", round=.3)], mirror="x")]
    wl, wp = wheels([(.77, 1.22, R, .15), (.77, -1.15, R, .15)], rim="#2a2d33", kind="alloy", rr=.66, metal="steel", band="#e6e0cf")
    spare, _ = wheel(5, .72, .52, .33, .12, rim="#2a2d33", metal="steel", band="#e6e0cf")
    spare_l = [{**spare[0], "name": "Rubber_spare"}, {**spare[1], "name": "Steel_spare"}]
    def lift(sh):
        for q in sh:
            if "children" in q: lift(q["children"])
            elif "at" in q: q["at"] = P(q["at"][0], q["at"][1]+.53, q["at"][2])
    for l in spare_l: lift(l["shapes"])
    ls = [paint_layer(body), layer("Leather_roof", "leather", roof, rough=.55), layer("Steel_black", "steel", black, rough=.3, metal=.3, finish="painted"), layer("Stainless_steel", "stainless_steel", radiator),
          layer("Clear_glass", "clear_glass", [grp("glass", [cabin(-.022, GLS), panes(GLS, .008, mode="intersect")])]), layer("Plastic_lamps", "plastic", lamps, rough=.2), *wl, *spare_l]
    return ("Navy 1920s saloon: upright chrome radiator and lamps, louvred bonnet, separate black wings and running boards, boxy cabin with dark roof, whitewall wheels and a spare on the side", ls, {"parts": wp, "setting": ["road"]})


# ================================================================== old timer: open tourer of the 1910s
@piece("old_timer_car")
def old_timer_car():
    # about 3.5 x 1.7 x 1.95 m: green open tourer, brass radiator and windscreen frame, wooden spoke wheels, folded hood
    C, K, BR, LE, HD = "#1f4a33", "#17191c", "#c9a23a", "#24262b", "#7a6248"; R = .42; xw = .74
    tub = grp("tub", [side("p", [(.52, .64), (.52, 1.22), (-1.32, 1.22), (-1.55, 1.05), (-1.45, .64)], C, 0, .06)] + plan([(.55, .56), (.1, .65), (-1.4, .65), (-1.56, .55)], C, 0, .09) +
              [xz("front_well", 0, 1.3, -.05, 1.10, 1.0, .62, LE, .08, mode="sub"), xz("rear_well", 0, 1.3, -.95, 1.10, 1.0, .68, LE, .08, mode="sub"), seam([(.16, .70), (.16, 1.4), (-.42, 1.4), (-.42, .70)], C), seam([(-.66, .70), (-.66, 1.4), (-1.18, 1.4), (-1.18, .70)], C)])
    bonnet = grp("bonnet", [side("p", [(1.30, .70), (1.30, 1.17), (.50, 1.22), (.50, .70)], C, 0, .02)] + plan([(1.32, .28), (.50, .46)], C, 0, .12) + [xz("hinge", 0, 1.23, .9, .016, .12, 1.0, K, .004, mode="seam", blend=.012), xz("latch", 0, .88, .9, 1.4, .014, .66, K, .004, mode="seam", blend=.012)])
    seats = [grp("seats", [xz("back1", 0, 1.18, -.34, 1.10, .50, .16, LE, .07), xz("seat1", 0, .86, -.12, 1.10, .14, .42, LE, .05), xz("back2", 0, 1.22, -1.28, 1.12, .52, .17, LE, .07), xz("seat2", 0, .86, -1.02, 1.12, .14, .45, LE, .05),
                           grp("tufts", [xz("t", 0, 1.3, -.8, .014, .5, 1.4, BLK, .004)], repeat=lin(5, 1, 1, .2, 0, 0), mode="seam", blend=.022)])]
    hoodf = [xz("fold0", 0, 1.33, -1.54, 1.40, .09, .40, HD, .04), xz("fold1", 0, 1.41, -1.57, 1.44, .09, .46, hexa(HD, .8), .04), xz("fold2", 0, 1.49, -1.55, 1.40, .09, .38, HD, .04),
             grp("iron", [rod("a", (.68, 1.12, -1.20), (.70, 1.46, -1.62), .022, K), rod("b", (.68, 1.12, -1.42), (.70, 1.38, -1.66), .022, K)], mirror="x")]
    black = [fender(1.22, R, K, .56, .86, -.85, .80), fender(-1.08, R, K, .58, .86, -.62, .88, "rear_fender"),
             grp("board", [xz("b", .74, .45, .02, .30, .05, 1.42, K, .015), box("sweep", P(.71, .63, .78), [.26, .05, .52], K, rotate=[44, 0, 0], round=.3)], mirror="x"),
             chassis(.40, .44, .70, -1.5, 1.45), rod("axle_f", (-.75, R, 1.22), (.75, R, 1.22), .035, K), rod("axle_r", (-.75, R, -1.08), (.75, R, -1.08), .035, K),
             rod("column", (.28, .9, .44), (.28, 1.38, .10), .022, K), torus("wheel", [.28, 1.39, .09], .17, .022, K, rotate=[-35, 0, 0]), box("spoke", P(.28, 1.39, .09), [.34, .022, .035], K, rotate=[-35, 0, 0]),
             rod("crank", (0, .60, 1.40), (0, .55, 1.62), .022, K), rod("crank2", (0, .55, 1.62), (-.14, .55, 1.62), .022, K)]
    brass = [grp("rad", [side("p", [(1.40, .62), (1.40, 1.20), (1.35, 1.28), (1.28, 1.28), (1.28, .62)], BR, 0, .025), bx("w", -.29, .29, 0, 2, 1.2, 1.5, BR, mode="intersect", round=0), xz("core", 0, .93, 1.43, .44, .50, .12, "#2b2418", .04, mode="sub")]),
             xz("bars", 0, .93, 1.355, .016, .50, .02, "#8a7230", .005, repeat=lin(8, 1, 1, .055, 0, 0)), cyl("cap", [0, 1.32, 1.34], .05, .09, BR, round=.4), ball("knob", [0, 1.39, 1.34], .075, BR),
             grp("screen", [rod("post", (.66, 1.14, .50), (.66, 1.95, .42), .027, BR), rod("arm", (.66, 1.55, .46), (.55, 1.12, .66), .016, BR)], mirror="x"),
             rod("top", (-.66, 1.93, .42), (.66, 1.93, .42), .03, BR), rod("mid", (-.66, 1.56, .456), (.66, 1.56, .456), .025, BR), rod("low", (-.66, 1.28, .49), (.66, 1.28, .49), .025, BR),
             grp("side_lamp", [xz("l", .64, 1.18, .60, .12, .17, .12, BR, .03), cyl("top", [.64, 1.29, .60], .04, .06, BR, round=.4)], mirror="x"), grp("lampstay", [rod("s", (.34, .82, 1.40), (.45, .98, 1.50), .022, BR)], mirror="x"),
             grp("handle", [rod("h", (.665, 1.08, -.34), (.665, 1.08, -.24), .018, BR, round_=1)], mirror="x"), rod("horn", (.60, 1.14, .30), (.74, 1.18, .46), .03, BR), ball("bulb", [.57, 1.13, .26], .10, BR)]
    glass = [box("pane", P(0, 1.745, .438), [1.28, .34, .022], GLS, rotate=[-5.6, 0, 0])]
    lamps = [grp("lamp", [ball("shell", [.47, 1.0, 1.51], [.23, .23, .19], BR), ball("lens", [.47, 1.0, 1.595], [.16, .16, .05], "#f4f1e2")], mirror="x")]
    wl, wp = wheels([(xw, 1.22, R, .10), (xw, -1.08, R, .10)], rim="#c08f4a", kind="wood", rr=.80, metal="lumber")
    ls = [paint_layer([tub, bonnet, xz("dash", 0, 1.14, .49, 1.16, .28, .08, C, .02)]), layer("Leather", "leather", seats, rough=.5), layer("Canvas_hood", "canvas", hoodf), layer("Steel_black", "steel", black, rough=.3, metal=.3, finish="painted"),
          layer("Brass", "brass", brass), layer("Clear_glass", "clear_glass", glass), layer("Plastic_lamps", "plastic", lamps, rough=.2), layer("Wood_box", "lumber", [xz("tool", .76, .58, -.30, .22, .22, .30, "#9a7040", .015)]), *wl]
    return ("Green open tourer of the 1910s: tall brass radiator, upright brass windscreen, buttoned black benches, folded canvas hood, black wings and running boards, wooden spoke wheels", ls, {"parts": wp, "setting": ["road"]})


# ================================================================== hot rod
@piece("hot_rod")
def hot_rod():
    # about 4.0 x 1.9 x 1.45 m: black chopped 30s coupe, open V8 with chrome, narrow grille, small front and huge rear wheels, flames
    C, K, FL, YE = "#1a1b20", "#101114", "#f08a1c", "#ffc22a"; Rf, Rr = .33, .45
    s = Car(C, [(.45, .42), (.45, 1.02), (-1.35, 1.04), (-1.75, .90), (-1.82, .62), (-1.60, .42)], [(.48, .52), (-.2, .66), (-1.5, .66), (-1.84, .55)],
            cab=[(.20, .96), (.12, 1.42), (-.90, 1.44), (-1.10, 1.32), (-1.14, .96)], roofw=(1.0, .65, 1.44, .58), cplan=None, soft=.07, csoft=.07,
            arches=((-1.20, Rr, .52),), side_win=([(.04, 1.10), (.02, 1.32), (-.46, 1.32), (-.48, 1.10)], [(-.60, 1.10), (-.60, 1.31), (-.88, 1.30), (-.92, 1.10)]),
            screens=(((.19, 1.06), (.13, 1.37), 1.08), ((-1.12, 1.14), (-1.11, 1.30), .7)))
    s.cuts = [seam([(.24, .5), (.24, 1.0), (.10, 1.38), (-.54, 1.38), (-.56, .5)], C, .014)]
    def tongue(n, c, z0, z1, y0, y1, th):
        kids = []
        for i, (z, y, L, a) in enumerate(((z0, y1, z0-z1, -4), (z0-.05, (y0+y1)/2, (z0-z1)*1.3, 3), (z0, y0, (z0-z1)*.85, 9))):
            kids.append(box(f"f{i}", P(.66, y+math.tan(math.radians(a))*L/2, z-L/2), [.5, th, L], c, rotate=[a, 0, 0], round=.3))
        kids.append(xz("root", .66, (y0+y1)/2, z0-.04, .5, y1-y0+th, .18, c, .08))
        return grp("pair", kids, mirror="x")
    flames = [s.skin("flame", FL, [tongue("a", FL, .46, -.45, .66, .90, .085)], .007), s.skin("core", YE, [tongue("b", YE, .46, -.22, .70, .86, .04)], .012)]
    frame = [grp("rails", [xz("r", .34, .44, .55, .10, .12, 2.6, K, .025)], mirror="x"), rod("axle_f", (-.72, Rf, 1.62), (.72, Rf, 1.62), .04, K), rod("axle_r", (-.70, Rr, -1.20), (.70, Rr, -1.20), .06, K),
             grp("spring", [rod("s", (.34, .44, 1.62), (.60, Rf, 1.62), .03, K)], mirror="x"), xz("floor", 0, .42, -.6, .9, .12, 2.2, K, .03), grp("seat", [xz("w", 0, .9, .40, 1.0, .25, .12, K, .04)])]
    engine = [xz("block", 0, .66, .98, .42, .34, .72, "#8d9298", .05), grp("heads", [box("h", P(.21, .84, .98), [.20, .16, .68], CHR, rotate=[0, 0, -38], round=.3), grp("covers", [box("c", P(.27, .91, .98), [.16, .05, .62], "#c3c8ce", rotate=[0, 0, -38], round=.5)])], mirror="x"),
              xz("blower", 0, .98, .98, .30, .18, .46, "#aab0b6", .06), xz("scoop", 0, 1.12, 1.0, .34, .12, .30, CHR, .05), xz("mouth", 0, 1.135, 1.16, .26, .06, .04, K, .015),
              grp("ribs", [xz("rb", 0, .98, .80, .34, .20, .035, CHR, .01)], repeat=lin(1, 1, 5, 0, 0, .09)), cyl("pulley", [0, .78, 1.40], .11, .08, CHR, axis="z", round=.2), cyl("belt", [0, .98, 1.33], .07, .07, K, axis="z")]
    for i in range(4):
        z = 1.24-i*.17
        engine.append(grp(f"header{i}", [bent("h", [(.26, .80, z), (.52, .72, z), (.62, .44, z-.22)], .035, CHR, f=.1, seg=2)], mirror="x"))
    engine.append(grp("pipe", [rod("p", (.62, .43, 1.10), (.66, .36, -.55), .062, CHR, round_=1), rod("bore", (.66, .36, -.50), (.662, .355, -.62), .04, K)], mirror="x"))
    grille = [grp("shell", [side("p", [(1.95, .42), (1.95, 1.0), (1.90, 1.08), (1.74, 1.08), (1.74, .42)], CHR, 0, .03)] + plan([(1.97, .25), (1.72, .30)], CHR, 0, .06) + [xz("core", 0, .74, 1.99, .36, .56, .12, K, .06, mode="sub")]),
              xz("bars", 0, .74, 1.925, .016, .56, .02, "#80858c", .005, repeat=lin(7, 1, 1, .05, 0, 0)), cyl("cap", [0, 1.11, 1.84], .035, .07, CHR, round=.3),
              grp("lampstay", [rod("s", (.27, .70, 1.80), (.44, .72, 1.80), .025, CHR)], mirror="x")]
    lamps = [grp("lamp", [ball("shell", [.47, .73, 1.80], [.19, .19, .21], CHR), ball("lens", [.47, .73, 1.90], [.14, .14, .05], "#f4f1e2")], mirror="x"), grp("tail", [ball("t", [.34, .80, -1.81], [.09, .09, .07], RED)], mirror="x")]
    roof = []
    wl1, wp1 = wheels([(.74, 1.62, Rf, .16)], rim=CHR, kind="cap", metal="stainless_steel", band=None)
    wl2 = []; wp2 = {}
    for i, sx in ((3, 1), (4, -1)):
        a, p = wheel(i, sx*.79, -1.20, Rr, .36, rim=CHR, kind="cap", metal="stainless_steel"); wl2 += a; wp2.update(p)
    ls = [paint_layer([s.body(), *flames]), layer("Clear_glass", "clear_glass", [s.glass()]), layer("Steel_frame", "steel", frame, rough=.5, finish="painted"), layer("Stainless_steel", "stainless_steel", engine+grille),
          layer("Plastic_lamps", "plastic", lamps, rough=.2), *wl1, *wl2]
    return ("Black hot rod: chopped 1930s coupe with orange and yellow flames, bare chromed V8 with blower and side pipes, narrow chrome grille, small front wheels and fat rear ones", ls, {"parts": {**wp1, **wp2}, "setting": ["road"]})


# ================================================================== dragster
@piece("dragster")
def dragster():
    # 7.4 m long: needle nose, spindly front wheels, driver ahead of a blown V8, giant slicks, high wing
    C, K = "#6a2fb0", "#17181b"; Rf, Rr = .29, .56
    hullk = [side("p", [(3.55, .22), (3.55, .32), (-.10, .80), (-1.35, .86), (-2.10, .66), (-2.10, .34), (-.5, .16), (3.45, .16)], C, 0, .02)] + plan([(3.60, .10), (1.8, .18), (-.10, .38), (-2.1, .36)], C, 0, .02)
    hull = grp("hull", hullk + [xz("cockpit", 0, 1.0, -.42, .46, .62, .70, K, .15, mode="sub"), seam([(1.2, .2), (1.2, .9), (1.19, .9), (1.19, .2)], C)])
    body = [hull, grp("cage", [bent("hoop", [(.26, .66, -.86), (.20, 1.26, -.92), (-.20, 1.26, -.92), (-.26, .66, -.86)], .035, C, f=.12), bent("front", [(.25, .66, -.05), (.17, 1.0, -.20), (-.17, 1.0, -.20), (-.25, .66, -.05)], .03, C, f=.1),
                              grp("bars", [rod("b", (.17, 1.0, -.20), (.18, 1.25, -.90), .028, C)], mirror="x")]),
            xz("pylon_f", 0, .22, 3.35, .14, .08, .40, C, .03), xz("wing_f", 0, .19, 3.44, 1.50, .07, .34, C, .02), grp("end_f", [xz("e", .76, .20, 3.45, .04, .17, .42, C, .012)], mirror="x"),
            xz("wing_r", 0, 2.02, -2.78, 1.75, .07, .66, C, .03, rotate=[9, 0, 0]), grp("end_r", [xz("e", .89, 1.99, -2.78, .05, .34, .76, C, .015)], mirror="x")]
    engine = [xz("block", 0, .80, -1.48, .46, .40, .68, "#868b91", .05), grp("heads", [box("h", P(.24, 1.0, -1.48), [.22, .18, .64], CHR, rotate=[0, 0, -36], round=.3)], mirror="x"),
              xz("blower", 0, 1.16, -1.48, .36, .22, .52, "#b0b6bc", .08), grp("ribs", [xz("rb", 0, 1.16, -1.66, .41, .24, .04, CHR, .012)], repeat=lin(1, 1, 5, 0, 0, .09)), xz("hat", 0, 1.35, -1.44, .34, .17, .36, "#3a3d42", .08), xz("mouth", 0, 1.36, -1.25, .26, .09, .05, K, .02),
              cyl("pulley", [0, 1.1, -1.12], .10, .07, CHR, axis="z", round=.2), cyl("diff", [0, .56, -2.12], .17, .5, "#868b91", axis="x", round=.3)]
    for i in range(4):
        z = -1.24-i*.16
        engine.append(grp(f"pipe{i}", [bent("p", [(.30, .98, z), (.52, .96, z-.04), (.62, 1.20, z-.22)], .042, CHR, f=.12, seg=2)], mirror="x"))
    frame = [rod("axle_r", (-.60, Rr, -2.12), (.60, Rr, -2.12), .07, K), rod("axle_f", (-.62, Rf, 2.45), (.62, Rf, 2.45), .03, K),
             grp("struts", [rod("a", (.30, .66, -2.05), (.34, 2.0, -2.74), .035, "#70757c"), rod("b", (.30, .62, -1.55), (.34, 2.0, -2.70), .028, "#70757c"), rod("c", (.33, 1.30, -2.38), (.30, .62, -2.10), .02, "#70757c"),
                            rod("wheelie", (.20, .50, -2.05), (.24, .14, -3.35), .028, "#70757c"), cyl("castor", [.24, .12, -3.35], .10, .07, K, axis="x", round=.3)], mirror="x"),
             grp("stay_f", [rod("s", (.05, .22, 3.3), (.05, .18, 3.5), .025, K)], mirror="x"), rod("chute", (-.26, .60, -2.38), (.26, .60, -2.38), .14, "#c9c7bd", round_=.5), rod("chute_arm", (0, .56, -2.1), (0, .60, -2.35), .05, K),
             xz("seat", 0, .66, -.62, .40, .10, .40, K, .03), rod("steer", (0, .72, -.12), (0, .86, -.30), .02, K), torus("swheel", [0, .87, -.31], .10, .02, K, axis="z"), ball("helmet_rest", [0, 1.05, -.86], [.3, .24, .16], K)]
    wl, wp = wheels([(.66, 2.45, Rf, .11)], rim=CHR, kind="alloy", rr=.72)
    for i, sx in ((3, 1), (4, -1)):
        a, p = wheel(i, sx*.80, -2.12, Rr, .46, rim=CHR, kind="aero", rr=.50); wl += a; wp.update(p)
    ls = [paint_layer(body, hollow=True), layer("Stainless_steel", "stainless_steel", engine), layer("Steel_frame", "steel", frame, rough=.45, finish="painted"), *wl]
    return ("Purple top dragster 7 m: long needle chassis with tiny front wing and spoked wheels, roll cage, blown chrome V8 with upswept pipes, huge rear slicks, tall wing on struts, wheelie bar", ls, {"parts": wp, "setting": ["road"]})


# ================================================================== formula one
@piece("formula_one_car")
def formula_one_car():
    # 5.4 x 2.0 x 1.05 m: open wheels, narrow nose, side pods, airbox behind the driver, front and rear wings
    C, K, W = "#d11f1f", "#17181b", "#eeeeea"; R = .34
    nose = grp("nose", [side("p", [(2.55, .24), (2.55, .36), (1.5, .58), (.35, .72), (.20, .72), (.20, .20), (1.4, .20)], C, 0, .06)] + plan([(2.62, .08), (1.2, .20), (.20, .36)], C, 0, .07))
    tubk = [side("p", [(.45, .14), (.45, .70), (-.95, .70), (-1.0, .14)], C, 0, .06)] + plan([(.48, .34), (-1.0, .34)], C, 0, .08)
    tub = grp("tub", tubk + [xz("cockpit", 0, .82, -.30, .44, .50, .74, K, .2, mode="sub")])
    pods = grp("pods", [grp("pod", [side("p", [(.30, .14), (.30, .55), (.05, .62), (-1.55, .34), (-1.55, .14)], C, 0, .10), bx("w", .26, .70, 0, 1, -1.7, .4, C, mode="intersect", round=.12),
                                      xz("inlet", .50, .42, .32, .30, .22, .16, K, .08, mode="sub"), ball("waist", [.82, .35, -1.35], [.45, .9, 1.2], C, mode="sub", blend=.08)])], mirror="x")
    cover = grp("cover", [side("p", [(-.62, .30), (-.62, 1.02), (-.90, 1.02), (-1.95, .52), (-2.15, .46), (-2.15, .25)], C, 0, .09)] + plan([(-.55, .23), (-1.2, .24), (-2.2, .09)], C, 0, .10) + [xz("intake", 0, .89, -.60, .19, .19, .24, K, .08, mode="sub")])
    wingf = [xz("main", 0, .12, 2.55, 1.90, .05, .38, C, .02), xz("flap", 0, .18, 2.45, 1.86, .045, .18, W, .018, rotate=[20, 0, 0]), grp("end", [xz("e", .95, .18, 2.52, .05, .20, .50, C, .015)], mirror="x"), grp("pylon", [xz("p", .09, .20, 2.48, .04, .14, .18, C, .012)], mirror="x")]
    wingr = [xz("blade", 0, .92, -2.45, 1.02, .06, .36, C, .022, rotate=[10, 0, 0]), xz("blade2", 0, 1.02, -2.58, 1.02, .045, .18, W, .018, rotate=[30, 0, 0]), grp("end", [xz("e", .53, .80, -2.48, .05, .52, .52, C, .018)], mirror="x"), xz("low", 0, .46, -2.45, 1.02, .045, .22, K, .018), rod("pylon", (0, .3, -2.2), (0, .93, -2.45), .04, K)]
    carbon = [xz("floor", 0, .11, -.45, 1.36, .06, 2.5, K, .02), xz("tail", 0, .30, -1.95, .36, .30, .60, K, .08), xz("diffuser", 0, .18, -2.20, .96, .20, .34, K, .03), chassis(.2, .12, .4, -2.2, .4),
              grp("arms_f", [rod("u", (.14, .46, 1.60), (.82, .44, 1.62), .022, K), rod("u2", (.16, .50, 1.15), (.82, .44, 1.62), .022, K), rod("l", (.12, .28, 1.62), (.82, .24, 1.62), .022, K), rod("l2", (.18, .24, 1.15), (.82, .24, 1.62), .022, K), rod("push", (.78, .28, 1.62), (.16, .56, 1.55), .02, K)], mirror="x"),
              grp("arms_r", [rod("u", (.14, .46, -1.60), (.78, .44, -1.72), .025, K), rod("u2", (.12, .46, -2.05), (.78, .44, -1.72), .025, K), rod("l", (.16, .24, -1.60), (.78, .25, -1.72), .025, K), rod("shaft", (.1, R, -1.72), (.78, R, -1.72), .04, "#55595f")], mirror="x"),
              grp("mirror", [rod("s", (.30, .66, .20), (.52, .76, .22), .018, K), xz("m", .57, .78, .22, .17, .09, .08, C, .035)], mirror="x"), torus("swheel", [0, .70, .00], .11, .025, K, axis="z"), xz("headrest", 0, .72, -.62, .40, .16, .16, K, .06), rod("antenna", (0, .68, .55), (0, .86, .55), .014, K)]
    trim = [xz("nose_stripe", 0, .50, 1.5, .10, .012, .5, W, .004, rotate=[10, 0, 0]), grp("flash", [xz("f", .69, .40, -.45, .03, .07, .9, W, .012)], mirror="x"), grp("flash2", [xz("f", .96, .24, 2.50, .06, .06, .34, W, .012)], mirror="x"), grp("flash3", [xz("f", .545, .90, -2.48, .03, .14, .34, W, .012)], mirror="x")]
    wl, wp = wheels([(.80, 1.62, R, .33)], rim="#2e3035", kind="aero", rr=.58)
    for i, sx in ((3, 1), (4, -1)):
        a, p = wheel(i, sx*.79, -1.72, .35, .40, rim="#2e3035", kind="aero", rr=.58); wl += a; wp.update(p)
    ls = [paint_layer([nose, tub, pods, cover, *wingf, *wingr, *trim], hollow=True), layer("Plastic_carbon", "plastic", carbon, rough=.45), *wl]
    return ("Red formula one car 5.4 m: slim raised nose and two-element front wing, open cockpit, sculpted side pods, engine cover with airbox, rear wing on end plates, four open fat tyres", ls, {"parts": wp, "setting": ["road"]})


# ================================================================== feather boa
@piece("feather_boa")
def feather_boa():
    # 2.2 m boa, 14 cm thick, laid in an S on .85 x .95 m: rings of one pointed, curved tuft, all swept the same way
    pts = [(-.27, -.36), (-.04, -.43), (.22, -.39), (.34, -.25), (.24, -.11), (.02, -.07), (-.21, -.02), (-.34, .13), (-.26, .30), (-.03, .37), (.20, .35), (.36, .29)]
    q = curve([(x, 0, z) for x, z in pts], 30)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; total = d[-1]
    at = lambda u: np.array([np.interp(u, d, q[:, 0]), .092, np.interp(u, d, q[:, 2])])
    V_, PI, OR, TE, YL = "#7256c8", "#da3a8e", "#f2922a", "#2a9fb4", "#f8c03a"
    cols = [V_, PI, YL, TE, V_, PI, OR, TE, OR, PI, TE]
    rings = int(total/.058); groups = [[] for _ in cols]
    def frame(u_, a_):
        a_ = a_/np.linalg.norm(a_); x = np.cross(a_, u_); x /= np.linalg.norm(x); z = np.cross(x, a_)
        return euler(np.column_stack([x, a_, z]))
    def tuft(k, name, p, t, r, L, lean, c):
        a1 = r+t*lean; a1 /= np.linalg.norm(a1); a2 = r*.42+t; a2 /= np.linalg.norm(a2)
        b0 = p+r*.016; b1 = b0+a1*.040*L; b2 = b1+a2*.045*L
        groups[k].append(box("a"+name, P(*((b0+b1)/2)), P(.060, .046*L, .025), c, cone=.32, rotate=frame(t, a1), blend=.008))
        groups[k].append(box("b"+name, P(*((b1+b2)/2-a2*.009)), P(.041, .054*L, .020), c, cone=.78, rotate=frame(t, a2), blend=.008))
    for i in range(rings):
        u = total*(i+.5)/rings; p = at(u); t = at(min(total, u+.012))-at(max(0, u-.012)); t /= np.linalg.norm(t)
        n = np.cross([0, 1, 0], t); up_ = np.array([0, 1., 0]); k = min(len(cols)-1, int(u/total*len(cols)))
        for j in range(6):
            ph = math.radians(j*60+i*31+14*math.sin(i*2.3+j))
            r = math.cos(ph)*n+math.sin(ph)*up_
            L = 1.0+.30*math.sin(i*3.1+j*1.7)
            tuft(k, f"{i}_{j}", p, t, r, L, .55+.25*math.sin(i*1.9+j*2.9), hexa(cols[k], 1.14) if j % 2 else cols[k])
    for j in range(5):   # the tail end, which would otherwise show the cord
        t = at(.012)-at(0); t /= np.linalg.norm(t); n = np.cross([0, 1, 0], t); ph = math.radians(j*72+18)
        tuft(0, f"end{j}", at(.01), -t, math.cos(ph)*n+math.sin(ph)*np.array([0, 1., 0]), 1.0, 1.1, cols[0])
    # the first ring of the far end points back so both ends close
    core = []
    m = 36
    for i in range(m):
        a, b = at(total*i/m), at(total*(i+1)/m); k = min(len(cols)-1, int((i+.5)/m*len(cols)))
        groups[k].insert(0, rod(f"core{i}", a, b, .041, cols[k], round_=1))
    boa = grp("boa", [grp(f"seg{i}", g) for i, g in enumerate(groups)] + [bx("floor", -.8, .8, -.3, 0, -.8, .8, cols[0], mode="sub")])
    return "Feather boa laid in an S: a cord ringed with pointed, curled tufts all swept one way, in bands of violet, pink, yellow, teal and orange", [layer("Feather", "feather", [boa], rough=.9)], {"mount": "surface", "setting": ["home", "shop"]}


run(__file__)
