"""Grow sheet 23, rows 3-4: sixteen vehicles (real size, front +z). python tools/designs/gr_23b.py [id ...]"""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from gr_23a import side, plan, tumble, slab, clamp, wheels, Car, closed, hexa, mirrors, DK, BLK, CHR, GLS, RED, AMB, LENS
OUT.clear()
import gr_23a
gr_23a.BIG = 14.0      # its cutting planes are 9 m boxes, too short for cars over 4.5 m: they clip both ends


def long_side(n, pts, c, g=0, soft=0, BIG=32.0, **k):
    """gr_23a.side for a 12 m coach: its sloped planes must reach from end to end."""
    cz = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts); kids = [box("stock", [0, cy, cz], [BIG, BIG, BIG], c)]
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        dz, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dz, dy); nz, ny = dy/l, -dz/l
        if nz*((a[0]+b[0])/2-cz)+ny*((a[1]+b[1])/2-cy) < 0: nz, ny = -nz, -ny
        o = BIG/2-g
        kids.append(box(f"e{i}", P(0, (a[1]+b[1])/2-ny*o, (a[0]+b[0])/2-nz*o), [BIG, BIG, BIG], c, rotate=[round(math.degrees(math.atan2(nz, ny)), 3), 0, 0], mode="intersect", blend=soft))
    return grp(n, kids, **k)
def B(x0, x1, y0, y1, z0, z1, c, r=.03, n="b", **k):
    """Box from its faces with corners rounded on radius r."""
    sx, sy, sz = x1-x0, y1-y0, z1-z0
    return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(sx, sy, sz), c, round=round(min(1, 2*r/min(sx, sy, sz)), 3), **k)
def M(*shapes, n="pair", **k): return grp(n, list(shapes), mirror="x", **k)
def arches(zs, R, c=DK, y=None): return [cyl(f"arch{i}", P(0, R if y is None else y, z), R+.08, 6, c, axis="x", mode="sub") for i, z in enumerate(zs)]
def fender(z, R, x0, x1, c, t=.09, gap=.07, low=0, n="fender"):
    """Arched mudguard over a wheel, on the positive side."""
    xm, w = (x0+x1)/2, x1-x0
    return grp(n, [cyl("o", P(xm, R, z), R+gap+t, w, c, axis="x", round=.08), cyl("i", P(xm, R, z), R+gap, w+1, c, axis="x", mode="sub"),
                   B(x0-.1, x1+.1, -.5, R+low, z-R-1, z+R+1, c, 0, mode="sub")])
def swin(x, y0, y1, z0, z1, f=.04):
    """Side window on the face at +-x: (gaskets, panes)."""
    return (M(B(x-.04, x+.012, y0-f, y1+f, z0-f, z1+f, BLK, .05)), M(B(x-.04, x+.028, y0, y1, z0, z1, GLS, .03)))
def zwin(z, s, x0, x1, y0, y1, f=.04):
    """Window on an end face at z; s = +1 looks forward, -1 back."""
    return (B(x0-f, x1+f, y0-f, y1+f, min(z-s*.04, z+s*.012), max(z-s*.04, z+s*.012), BLK, .05),
            B(x0, x1, y0, y1, min(z-s*.04, z+s*.028), max(z-s*.04, z+s*.028), GLS, .03))
def paint(shapes, n="Steel", hollow=True): return layer(n, "steel", shapes, rough=.28, metal=.3, finish="painted", hollow=hollow)
def glass(shapes, n="Clear_glass"): return layer(n, "clear_glass", shapes)
def rubber(shapes, n="Rubber"): return layer(n, "rubber", shapes)
def lamps(shapes): return layer("Plastic_lamps", "plastic", shapes, rough=.15)
def trim(shapes, n="Plastic_trim"): return layer(n, "plastic", shapes, rough=.5)
def chrome(shapes, n="Aluminium"): return layer(n, "aluminium", shapes)
def door(t, sx, x, y0, y1, z0, z1, C, wy0, wz=None, th=.03):
    """Cab door standing proud of the wall at sx*x with its window: (layers, part)."""
    a, b = sorted([sx*(x-.02), sx*(x+th)]); wa, wb = sorted([sx*(x-.01), sx*(x+th+.018)])
    wz0, wz1 = wz or (z0+.1, z1-.1)
    ln, gn = f"Steel_door_{t}", f"Clear_glass_door_{t}"
    hx0, hx1 = sorted([sx*(x+th-.01), sx*(x+th+.04)])
    leaf = [grp("leaf", [B(a, b, y0, y1, z0, z1, C, .02), B(wa, wb, wy0-.035, y1-.065, wz0-.035, wz1+.035, hexa(C, .45), .03, mode="sub")]),
            B(hx0, hx1, wy0-.2, wy0-.13, z0+.1, z0+.3, DK, .02, n="handle")]
    pane = [B(wa, wb, wy0, y1-.1, wz0, wz1, GLS, .025)]
    return [paint(leaf, ln, False), glass(pane, gn)], part([ln, gn], "hinge", [sx*x, (y0+y1)/2, z1], [0, sx, 0])
def cabdoors(x, y0, y1, z0, z1, C, wy0, wz=None):
    ls, parts = [], {}
    for sx, t in ((1, "l"), (-1, "r")):
        l, p = door(t, sx, x, y0, y1, z0, z1, C, wy0, wz); ls += l; parts[f"door_{t}"] = p
    return ls, parts
def truck_mirrors(x, y, z, h=.45, stalk=DK, r=.035):
    return M(rod("a", (x-.08, y+h*.35, z-.05), (x+.22, y+h*.35, z+.1), r, stalk, round_=1), rod("b", (x-.08, y-h*.45, z-.05), (x+.22, y-h*.3, z+.1), r, stalk, round_=1),
             B(x+.14, x+.34, y-h/2, y+h/2, z+.04, z+.17, stalk, .05), n="mirrors")
def done(ls, wl, parts, **more): return ls+wl, {"parts": parts, "setting": ["road"], **more}


# ================================================================== demolition derby car
@piece("demolition_derby_car")
def demolition_derby_car():
    # 4.9 x 1.95 x 1.45 m: square old sedan, glass knocked out, roll cage, rust and primer patches, dents, welded doors
    C = "#8d8f8c"; RUST, PRIM = "#8a5436", "#b3ac9b"; R = .36
    s = Car(C, [(2.42, .42), (2.45, .80), (2.36, .92), (.85, 1.01), (-2.36, 1.02), (-2.45, .85), (-2.38, .40), (2.3, .34)],
            [(2.46, .93), (2.3, .965), (-2.3, .965), (-2.46, .93)], cab=[(.95, .94), (.32, 1.43), (-.95, 1.45), (-1.55, 1.01), (-1.55, .9)], roofw=(1.0, .88, 1.45, .70), soft=.05, csoft=.05,
            arches=((1.50, R, .45), (-1.40, R, .45)), side_win=([(.68, 1.09), (.28, 1.35), (-.28, 1.35), (-.28, 1.09)], [(-.40, 1.09), (-.40, 1.35), (-.94, 1.35), (-1.30, 1.09)]),
            screens=(((.93, .98), (.34, 1.42), 1.46), ((-.99, 1.42), (-1.50, 1.05), 1.32)))
    dents = [grp("dents", [ball("d1", [1.19, .80, 2.0], [.5, .5, .8], C), ball("d2", [-1.16, .70, -.1], [.46, .6, 1.0], C), ball("d3", [1.17, .72, -2.15], [.5, .5, .6], C),
                           ball("d4", [-.3, 1.14, 2.2], [.8, .34, .7], C), ball("d5", [.55, .84, -2.66], [.7, .5, .55], C)], mode="sub", blend=.05)]
    s.cuts = dents + [B(-.7, .7, .62, .85, 2.36, 2.6, BLK, .03, mode="sub"),
                      grp("seams", [B(-1.1, 1.1, .5, .94, z-.008, z+.008, hexa(C, .5), .004) for z in (.62, -.34, -1.05)], mode="seam", blend=.014)]
    inner = s.top(-.07, DK); inner["mode"] = "sub"
    wins = s.windows(DK, mode="sub")
    shell_ = grp("body", [s.low(), grp("cab", [s.top(), inner, wins]), B(-.8, .8, .72, 1.3, -1.35, .75, DK, .08, mode="sub")] + s.arch() + s.cuts)
    def patch(n, c, x0, x1, y0, y1, z0, z1):
        return grp(n, [grp("skin", [s.low(.006, c), B(-.8, .8, .72, 1.3, -1.35, .75, c, .08, mode="sub")] + s.arch() + dents), B(x0, x1, y0, y1, z0, z1, c, .12, mode="intersect")])
    patches = [patch("r1", RUST, .6, 1.2, .3, .78, -.28, .38), patch("r2", RUST, -1.2, -.6, .6, 1.2, .9, 1.6), patch("r3", RUST, -.1, .75, .85, 1.2, 1.25, 2.0),
               patch("r4", RUST, .6, 1.2, .72, 1.2, -2.6, -1.85), patch("p1", PRIM, .6, 1.2, .4, 1.2, -1.02, -.38), patch("p2", PRIM, -1.2, -.6, .4, 1.2, -1.02, .6),
               patch("p3", PRIM, -.75, .25, .9, 1.2, -2.5, -1.85), patch("r5", RUST, -1.2, -.45, .3, .62, 2.0, 2.7)]
    roofpatch = grp("roofrust", [grp("skin", [s.top(.006, RUST), s.top(-.03, RUST) | {"mode": "sub"}]), B(-.1, .8, 1.36, 1.6, -.75, -.1, RUST, .1, mode="intersect")])
    cage = [M(rod("a", (.66, .7, .55), (.60, 1.38, .22), .04, RUST, round_=1), rod("b", (.60, 1.38, .22), (.62, 1.38, -.82), .04, RUST, round_=1),
              rod("c", (.66, .7, -.34), (.61, 1.39, -.34), .045, RUST), rod("d", (.62, 1.38, -.82), (.66, .9, -1.4), .04, RUST, round_=1)),
            rod("x1", (-.6, 1.38, -.34), (.6, 1.38, -.34), .045, RUST), rod("x2", (-.62, .75, -.34), (.61, 1.38, -.34), .035, RUST), rod("x3", (-.6, 1.38, .22), (.6, 1.38, .22), .04, RUST),
            M(B(.2, .62, .68, .88, -.55, -.05, "#3a3632", .08), B(.2, .62, .7, 1.25, -.72, -.52, "#3a3632", .08), n="seats")]
    scoop = [grp("scoop", [B(-.32, .32, .94, 1.13, 1.2, 1.82, DK, .04), B(-.25, .25, 1.0, 1.09, 1.75, 1.95, BLK, .02, mode="sub")])]
    irons = [B(-.99, .99, .46, .66, 2.42, 2.60, "#5c4a3e", .05), B(-.99, .99, .46, .66, -2.60, -2.42, "#5c4a3e", .05),
             B(-.62, .62, .66, .81, 2.33, 2.38, "#5c4a3e", .01, repeat=lin(1, 3, 1, 0, .065, 0))] if False else [B(-.99, .99, .46, .66, 2.42, 2.60, "#6d5444", .05), B(-.99, .99, .46, .66, -2.60, -2.42, "#6d5444", .05)] + [B(-.7, .7, y-.018, y+.018, 2.34, 2.40, "#6d5444", .01) for y in (.68, .76)]
    lamp = [M(B(.72, .9, .66, .82, 2.38, 2.49, LENS, .03), B(.5, .84, .70, .86, -2.49, -2.40, "#8e2e28", .02))]
    wl, wp = wheels([(.83, 1.50, R, .27), (.83, -1.40, R, .27)], rim="#7c4a2c", kind="cap", metal="steel")
    ls = [paint([shell_]+patches+[roofpatch]), layer("Iron", "iron", cage+irons), trim(scoop+[B(-.6, .6, .24, .7, -2.0, 1.9, DK, .08, n="chassis")]), lamps(lamp)]
    return "Demolition derby car 4.9 m: old square sedan with all glass gone, roll cage inside, dented panels patched with rust and primer, hood scoop, bare iron bumpers", *done(ls, wl, wp)


# ================================================================== flying car
@piece("flying_car")
def flying_car():
    # 4.8 x 3.2 x 1.7 m: silver wedge coupe on landing feet, two ducted fans at the rear sides, twin fins with a tail wing
    C, C2 = "#9db2cc", "#3e5578"
    s = Car(C, [(2.35, .55), (2.34, .70), (2.0, .80), (.8, 1.02), (-2.25, 1.10), (-2.35, .75), (-2.15, .40), (2.1, .42)],
            [(2.38, .62), (2.0, .82), (1.2, .92), (-1.9, .92), (-2.36, .80)], cab=[(.95, .92), (.0, 1.42), (-.55, 1.45), (-1.45, 1.05), (-1.45, .9)], roofw=(1.0, .80, 1.45, .55), soft=.09, csoft=.08,
            arches=(), side_win=([(.52, 1.09), (.02, 1.35), (-.42, 1.37), (-.42, 1.09)], [(-.52, 1.09), (-.52, 1.36), (-1.0, 1.15), (-1.0, 1.09)]),
            screens=(((.86, .97), (.04, 1.41), 1.26), ((-.72, 1.39), (-1.32, 1.12), .9)))
    s.cuts = [B(-.66, .66, .56, .70, 2.28, 2.6, BLK, .03, mode="sub"), grp("lines", [B(x-.006, x+.006, .9, 1.3, .95, 2.4, BLK, .003) for x in (-.38, .38)], mode="seam", blend=.012)]
    body = s.body()
    belly = s.skin("belly", C2, [B(-1.2, 1.2, 0, .66, -2.6, 2.7, C2, .02)], .007)
    pods = [M(B(.80, 1.22, .34, .56, .45, 1.25, C, .09), B(.86, 1.16, .39, .52, 1.2, 1.33, CHR, .03), n="pods")]
    wings = [M(B(.8, 1.20, .70, .84, -1.85, -1.05, C, .06), n="stubs")]
    X, Y, Z = 1.50, .80, -1.50
    duct = M(grp("duct", [cyl("o", P(X, Y, Z), .48, .66, C, axis="z", round=.25), cyl("i", P(X, Y, Z), .37, 1.2, C2, axis="z", mode="sub")]),
             grp("lip", [cyl("o", P(X, Y, Z+.33), .44, .08, CHR, axis="z", round=.3), cyl("i", P(X, Y, Z+.33), .37, .3, CHR, axis="z", mode="sub")]), n="ducts")
    stator = M(B(X-.39, X+.39, Y-.025, Y+.025, Z-.22, Z-.14, DK, .01), B(X-.025, X+.025, Y-.39, Y+.39, Z-.22, Z-.14, DK, .01), n="stator")
    fins = [M(box("fin", [.66, 1.38, -1.98], [.07, .76, .46], C, rotate=[-28, 0, 0], round=.3), n="fins"),
            B(-1.08, 1.08, 1.43, 1.50, -2.22, -1.90, C, .025, n="wing")]
    feet = [M(rod("f", (.55, .48, 1.4), (.66, .04, 1.45), .05, DK), rod("r", (.55, .48, -1.4), (.66, .04, -1.45), .05, DK),
              B(.54, .80, 0, .07, 1.32, 1.60, DK, .03), B(.54, .80, 0, .07, -1.60, -1.32, DK, .03), n="feet")]
    lamp = [s.skin("head", LENS, [M(B(.32, .74, .60, .70, 2.1, 2.6, LENS, .02))], .009), s.skin("tail", RED, [B(-.72, .72, .86, .96, -2.7, -2.22, RED, .02)], .009),
            M(B(1.02, 1.12, .41, .50, 1.29, 1.36, AMB, .02), n="marks")]
    ls = [paint([body, belly]+pods+wings+[duct]+fins), glass([s.glass()]), trim(feet+[stator]+mirrors(C, .84, 1.05, .6)), lamps(lamp)]
    parts = {}
    for sx, t, i in ((1, "l", 1), (-1, "r", 2)):
        fan = [cyl("hub", P(sx*X, Y, Z), .10, .26, "#c9ced3", axis="z", round=.4)]
        fan += [box(f"blade{j}", P(sx*X, Y, Z+.03), [.10, .78, .04], "#8b9097", rotate=[0, 0, j*36], round=.4) for j in range(5)]
        ls.append(chrome(fan, f"Aluminium_fan_{i}")); parts[f"fan_{t}"] = part([f"Aluminium_fan_{i}"], "spin", [sx*X, Y, Z], [0, 0, 1])
    return "Flying car 4.8 m: silver-blue wedge coupe with two ducted fans at the rear, front pods, twin canted fins with a tail wing, standing on four feet", ls, {"parts": parts, "setting": ["road"]}


# ================================================================== dune buggy
@piece("dune_buggy")
def dune_buggy():
    # 3.5 x 2.1 x 1.9 m: exposed fat wheels, orange nose and rear shell, grey tube roll cage, two bucket seats
    C, T, K = "#ef7c18", "#a9b0b7", "#26272a"
    nose = grp("nose", [side("p", [(1.72, .55), (1.74, .78), (1.45, .95), (.52, 1.16), (.45, .55)], C, 0, .08),
                        B(-.52, .52, .4, 1.3, .4, 1.8, C, .2, mode="intersect")])
    sides = M(B(.50, .68, .50, .86, -.75, .60, C, .08), B(.52, .80, .50, .66, .45, .85, C, .07), n="sides")
    rear = grp("rear", [side("p", [(-.72, .60), (-.72, 1.05), (-1.05, 1.16), (-1.68, .98), (-1.68, .75)], C, 0, .08), B(-.62, .62, .4, 1.4, -1.8, -.6, C, .15, mode="intersect")])
    fend = M(fender(1.22, .42, .62, 1.02, C, .06, .07, .12), fender(-1.2, .48, .66, 1.06, C, .06, .07, .15), rod("s1", (.45, .8, 1.25), (.66, .93, 1.22), .035, C), rod("s2", (.5, .95, -1.2), (.7, 1.05, -1.2), .035, C), n="fenders")
    floor = [B(-.6, .6, .40, .52, -1.45, 1.55, K, .03, n="floor"), M(rod("axle_f", (0, .42, 1.22), (.85, .42, 1.22), .05, K), rod("axle_r", (0, .48, -1.2), (.85, .48, -1.2), .06, K),
             rod("arm_f", (.3, .55, .9), (.75, .42, 1.22), .035, K), rod("arm_r", (.4, .6, -.8), (.75, .48, -1.2), .04, K), rod("shock", (.55, .45, -1.2), (.55, .95, -1.05), .055, K), n="axles"),
             B(-.34, .34, .48, .86, -1.55, -1.0, "#44474c", .08, n="engine"), M(cyl("pipe", P(.3, .72, -1.66), .07, .34, "#6d7075", axis="z"), n="pipes"),
             B(-.56, .56, .86, 1.04, .40, .56, K, .05, n="dash")]
    def tube(a, b, r=.042): return rod("t", a, b, r, T, round_=1)
    cage = [M(tube((.62, .55, .52), (.58, 1.12, .48)), tube((.58, 1.12, .48), (.50, 1.78, .05)), tube((.50, 1.78, .05), (.52, 1.82, -.72)), tube((.52, 1.82, -.72), (.62, .55, -.72)),
              tube((.52, 1.82, -.72), (.55, 1.0, -1.55)), tube((.62, .60, .52), (.62, .60, -.72), .035), tube((.61, .9, -.72), (.58, 1.12, .48), .032), tube((.55, 1.0, -1.55), (.55, .55, -1.55)),
              tube((.25, .5, 1.80), (.55, .5, 1.50)), tube((.25, .5, 1.80), (.25, .72, 1.78), .032), n="cage"),
            tube((-.50, 1.78, .05), (.50, 1.78, .05)), tube((-.52, 1.82, -.72), (.52, 1.82, -.72)), tube((-.55, 1.0, -1.55), (.55, 1.0, -1.55)), tube((-.55, 1.45, -.72), (.55, 1.45, -.72), .035),
            tube((-.25, .5, 1.80), (.25, .5, 1.80)), tube((-.25, .72, 1.78), (.25, .72, 1.78), .032), tube((-.50, 1.79, .0), (.52, 1.82, -.68), .03)]
    seats = [M(B(.08, .48, .52, .72, -.42, .05, K, .07), box("back", [.28, 1.02, -.50], [.40, .72, .16], K, rotate=[-12, 0, 0], round=.6),
               M if False else box("head", [.28, 1.36, -.57], [.26, .2, .14], "#4a4d52", rotate=[-12, 0, 0], round=.7), n="seats"),
             torus("steer", [.28, 1.08, .24], .16, .024, K, axis="z", rotate=[-22, 0, 0]) if False else grp("wheel_s", [torus("rim", [0, 0, 0], .16, .026, K, axis="z"), B(-.15, .15, -.015, .015, -.015, .015, K, .005)], at=[.28, 1.08, .2], rotate=[-20, 0, 0]),
             rod("column", (.28, 1.08, .2), (.28, .92, .48), .025, K)]
    lamp = [M(cyl("l", P(.31, .99, 1.475), .085, .03, LENS, axis="z", round=.3), n="eyes"), M(B(.36, .54, .86, .94, -1.74, -1.64, RED, .02), n="tails")]
    rims = [M(cyl("h", P(.31, .99, 1.40), .12, .13, K, axis="z", round=.3), rod("st", (.31, .9, 1.36), (.31, .99, 1.4), .04, K), n="cans")]
    wl, wp = wheels([(.86, 1.22, .42, .32), (.90, -1.20, .48, .40)], rim="#aeb3b9", kind="star", rr=.55)
    ls = [paint([nose, sides, rear, fend], hollow=True), layer("Steel_cage", "steel", cage), trim(floor+rims), layer("Leather", "leather", seats), lamps(lamp)]
    return "Orange dune buggy 3.5 m: open tube roll cage, two bucket seats, round headlamps on a short nose, exposed fat wheels, rear engine", *done(ls, wl, wp)


# ================================================================== quad bike
@piece("atv")
def atv():
    # 2.1 x 1.2 x 1.25 m: red quad with knobby wheels, black seat, handlebar, tube racks front and rear
    C, K = "#d62a22", "#232427"; R = .32
    fend = M(fender(.66, R, .26, .62, C, .07, .09, .10), fender(-.62, R, .26, .62, C, .07, .09, .08), n="fenders")
    front = grp("front", [side("p", [(.95, .52), (.98, .76), (.82, .90), (.36, 1.0), (.22, .6), (.5, .48)], C, 0, .07), B(-.38, .38, .3, 1.2, 0, 1.2, C, .14, mode="intersect")])
    tank = B(-.22, .22, .66, .98, -.02, .42, C, .13, n="tank")
    rear = B(-.34, .34, .60, .84, -.92, -.30, C, .09, n="tail")
    seat = [B(-.18, .18, .76, .96, -.72, .08, K, .09, n="seat")]
    frame = [B(-.24, .24, .26, .68, -.58, .50, "#3a3c40", .08, n="engine"), M(rod("axle_f", (0, R, .66), (.46, R, .66), .045, K), rod("axle_r", (0, R, -.62), (.46, R, -.62), .05, K),
             B(.2, .50, .34, .40, -.30, .34, K, .025), rod("strut", (.2, .7, .6), (.34, R, .66), .035, K), rod("rs", (.2, .72, -.55), (.3, R, -.62), .035, K), n="under"),
             B(-.10, .10, .55, .80, -.62, -.45, K, .03, n="mid"), B(-.2, .2, .4, .72, .45, .9, K, .07, n="nose_under")]
    def tube(a, b, r=.026): return rod("t", a, b, r, K, round_=1)
    racks = [M(tube((.40, .95, .48), (.40, .95, 1.05)), tube((.40, .99, -.45), (.40, .99, -1.08)), tube((.38, .95, .55), (.36, .74, .6)), tube((.38, .99, -.55), (.34, .78, -.6)),
               tube((.40, .95, 1.05), (.30, .72, 1.0)), tube((.18, .48, 1.08), (.18, .80, 1.06), .035), n="rails"),
             tube((-.4, .95, 1.05), (.4, .95, 1.05)), tube((-.4, .95, .78), (.4, .95, .78), .02), tube((-.4, .95, .50), (.4, .95, .50), .02), tube((-.4, .99, -1.08), (.4, .99, -1.08)),
             tube((-.4, .99, -.80), (.4, .99, -.80), .02), tube((-.4, .99, -.50), (.4, .99, -.50), .02), tube((0, .99, -1.08), (0, .99, -.50), .02), tube((-.18, .8, 1.06), (.18, .8, 1.06), .035),
             tube((-.18, .58, 1.09), (.18, .58, 1.09), .03)]
    bars = [rod("stem", (0, .9, .36), (0, 1.14, .24), .045, K), M(rod("bar", (0, 1.14, .24), (.28, 1.20, .18), .026, K, round_=1), rod("grip", (.28, 1.20, .18), (.46, 1.20, .12), .038, K, round_=1), n="handle"),
            B(-.14, .14, 1.06, 1.20, .22, .36, C, .06, n="cap")]
    lamp = [M(B(.14, .32, .72, .82, .93, 1.02, LENS, .035), B(.18, .32, .70, .78, -.945, -.90, RED, .02), n="lamps")]
    wl, wp = wheels([(.47, .66, R, .25), (.47, -.62, R, .29)], rim="#4a4d52", kind="star", rr=.56)
    ls = [paint([fend, front, tank, rear, bars[-1]], hollow=True), layer("Leather", "leather", seat), layer("Steel_frame", "steel", frame+racks+bars[:-1], finish="painted", hollow=True), lamps(lamp)]
    return "Red quad bike 2.1 m: four fat wheels under arched guards, long black seat, raised handlebar, black tube racks and front bumper", *done(ls, wl, wp)


# ================================================================== golf buggy
@piece("golf_buggy")
def golf_buggy():
    # 2.4 x 1.25 x 1.85 m: white open cart, cream roof on four posts, cream bench, windscreen, golf bag rack behind
    W, CR, K = "#eef0ee", "#e9ddc0", "#2a2c30"; R = .23
    cowl = grp("cowl", [side("p", [(1.20, .28), (1.22, .52), (1.02, .74), (.62, .92), (.56, .28)], W, 0, .1), B(-.56, .56, .2, 1.0, .5, 1.3, W, .2, mode="intersect"),
                        cyl("arch", P(0, R, .86), R+.05, 4, K, axis="x", mode="sub")])
    rear = grp("rear", [B(-.60, .60, .28, .78, -1.12, -.22, W, .13), cyl("arch", P(0, R, -.74), R+.05, 4, K, axis="x", mode="sub")])
    sill = M(B(.44, .60, .26, .38, -.3, .62, W, .04), fender(.86, R, .42, .63, W, .06, .04, .02), fender(-.74, R, .42, .63, W, .06, .04, .02), n="sills")
    floor = [B(-.52, .52, .24, .32, -.4, .7, K, .02, n="floor"), M(rod("ax_f", (0, R, .86), (.5, R, .86), .035, K), rod("ax_r", (0, R, -.74), (.5, R, -.74), .04, K), n="axles"),
             B(-.56, .56, .20, .34, 1.14, 1.27, K, .05, n="bumper"), B(-.56, .56, .72, .92, .50, .66, K, .05, n="dash"),
             grp("steer", [torus("rim", [0, 0, 0], .15, .022, K, axis="z"), B(-.14, .14, -.014, .014, -.014, .014, K, .004)], at=[.26, 1.02, .34], rotate=[-35, 0, 0]),
             rod("column", (.26, 1.02, .34), (.26, .86, .56), .025, K)]
    posts = [M(rod("f", (.52, .80, .62), (.52, 1.78, .45), .028, K), rod("r", (.54, .72, -.66), (.52, 1.78, -.60), .028, K), rod("rail", (.55, .80, -.62), (.55, 1.08, -.50), .025, K),
               rod("rail2", (.55, 1.08, -.50), (.55, 1.0, -.25), .025, K), n="posts")]
    roof = grp("roof", [B(-.64, .64, 1.76, 1.88, -.80, .66, CR, .07)])
    seats = [B(-.52, .52, .72, .88, -.46, -.02, CR, .07, n="seat"), box("back", [0, 1.10, -.52], [1.04, .36, .14], CR, rotate=[-10, 0, 0], round=.8), B(-.50, .50, .6, .76, -.5, -.08, "#3a3c40", .04, n="base")]
    seats += [B(-.012, .012, .80, 1.35, -.62, .02, hexa(CR, .7), .004, mode="seam", blend=.015)]
    bags = [B(-.5, .5, .42, .52, -1.34, -1.05, K, .03, n="tray"), M(rod("u", (.45, .46, -1.3), (.45, 1.0, -1.18), .025, K), n="rack"), rod("strap", (-.45, .92, -1.2), (.45, .92, -1.2), .028, K),
            rod("tie", (.45, .9, -1.19), (.53, .9, -.64), .022, K), rod("tie2", (-.45, .9, -1.19), (-.53, .9, -.64), .022, K)]
    screen = [box("pane", [0, 1.36, .55], [1.02, .84, .028], "#a9c2cc", rotate=[-9.5, 0, 0], round=.3)]
    lamp = [M(ball("l", [.33, .56, 1.16], [.16, .12, .1], LENS), B(.40, .54, .58, .70, -1.15, -1.09, RED, .02), n="lamps")]
    wl, wp = wheels([(.52, .86, R, .19), (.53, -.74, R, .2)], rim="#d8dbde", kind="cap", metal="aluminium", rr=.62)
    ls = [paint([cowl, rear, sill], hollow=True), layer("Plastic_roof", "plastic", [roof]), layer("Leather", "leather", seats), trim(floor+posts+bags), layer("Clear_glass", "clear_glass", screen), lamps(lamp)]
    return "White golf buggy 2.4 m: cream roof on four posts, cream bench seat, upright windscreen, small wheels, bag rack at the back", *done(ls, wl, wp)


# ================================================================== hearse
@piece("hearse")
def hearse():
    # 6.2 x 2.0 x 1.8 m: black, very long flat bonnet, long high rear roof in dull vinyl, landau bars, big chrome grille
    C, V = "#2e313a", "#5a5c63"; R = .38
    s = Car(C, [(3.08, .45), (3.10, .98), (2.98, 1.06), (1.25, 1.14), (-3.05, 1.14), (-3.12, .9), (-3.05, .42), (2.9, .34)],
            [(3.11, .92), (2.9, .98), (-2.9, .98), (-3.13, .93)], cab=[(1.45, 1.05), (.72, 1.68), (.2, 1.80), (-2.90, 1.83), (-3.06, 1.14), (-3.06, 1.0)], roofw=(1.12, .93, 1.82, .76), soft=.055, csoft=.09,
            arches=((2.05, R, .47), (-1.85, R, .47)), side_win=([(1.04, 1.21), (.62, 1.58), (.16, 1.62), (.16, 1.21)], [(.03, 1.21), (.03, 1.62), (-.72, 1.63), (-.72, 1.21)]),
            screens=(((1.38, 1.14), (.78, 1.65), 1.55), ((-2.93, 1.66), (-3.03, 1.28), 1.1)))
    s.cuts = [B(-.56, .56, .60, .98, 3.0, 3.3, BLK, .03, mode="sub"), grp("gaps", [B(-1.2, 1.2, .45, 1.12, z-.007, z+.007, BLK, .003) for z in (1.15, -.02, -1.15)], mode="seam", blend=.013)]
    vinyl = grp("vinyl", [grp("skin", [s.top(.008, V), s.windows(V, .05, mode="sub")]), B(-1.2, 1.2, 1.64, 2.1, -3.2, .62, V, .01, mode="intersect")])
    rearroof = grp("rearroof", [grp("skin", [s.top(.008, V), s.windows(V, .05, mode="sub")]), B(-1.2, 1.2, 1.16, 2.1, -3.2, -.86, V, .02, mode="intersect")])
    def bar(sx):
        pts = [(1.30, -1.15), (1.36, -1.45), (1.52, -1.75), (1.62, -2.15), (1.68, -2.55), (1.60, -2.75)]
        def xx(y): return sx*(.93-(y-1.12)*.243+.03)
        return [rod("s", (xx(a[0]), a[0], a[1]), (xx(b[0]), b[0], b[1]), .028, CHR, round_=1) for a, b in zip(pts, pts[1:])] + [ball("end", P(xx(y), y, z), .12, CHR) for y, z in (pts[0], pts[-1])]
    grille = [B(-.57, .57, .59, .99, 2.88, 3.07, "#9ea5ac", .02, n="grille")] + [B(x-.014, x+.014, .62, .96, 3.04, 3.11, CHR, .008) for x in (-.44, -.33, -.22, -.11, 0, .11, .22, .33, .44)]
    chrome_ = grille + [B(-1.01, 1.01, .42, .58, 3.04, 3.22, CHR, .07, n="bumper_f"), B(-1.0, 1.0, .46, .60, -3.22, -3.04, CHR, .06, n="bumper_r"),
                        s.skin("waist", CHR, [B(-1.2, 1.2, .72, .755, -2.9, 2.9, CHR, .006)], .008), s.skin("rail", CHR, [B(-1.2, 1.2, 1.125, 1.155, -3.0, 1.2, CHR, .006)], .012)] + bar(1) + bar(-1)
    chrome_ += mirrors(CHR, .94, 1.24, 1.05, CHR)
    lamp = [M(B(.64, .93, .74, .93, 3.02, 3.13, LENS, .03), B(.66, .91, .60, .70, 3.02, 3.12, AMB, .02), B(.80, .97, .70, 1.08, -3.15, -3.06, RED, .025), n="lamps")]
    door_ = [(1.12, .45), (1.12, 1.20), (.66, 1.66), (.09, 1.70), (.09, .45)]
    ls, tags = closed(s, .98, door_, R, .26, [(.84, 2.05, R, .26), (.84, -1.85, R, .26)], [B(-.6, .6, .26, .7, -2.6, 2.7, DK, .08, n="chassis")], lamp, steel=[], rim="#d5d9dd", kind="cap", band="#e8e6e0", hy=1.0,
                      extra_layers=[chrome(chrome_), layer("Leather", "leather", [vinyl, rearroof], rough=.75)])
    return "Black hearse 6.2 m: long bonnet with upright chrome grille, long high rear roof in grey vinyl with S-shaped chrome landau bars, whitewall wheels; front doors open", ls, tags


# ================================================================== school bus
@piece("school_bus")
def school_bus():
    # 10.9 x 2.5 x 3.15 m: yellow body, long snout with grille, row of windows, black rub rails, red lamps over the screen
    Y, K = "#f6b514", "#222326"; R = .52
    box_ = grp("house", [B(-1.23, 1.23, .72, 3.12, -5.35, 3.35, Y, .30)] + arches((-3.15,), R, K))
    hood = grp("hood", [side("p", [(5.22, .75), (5.24, 1.55), (5.05, 1.74), (3.2, 2.02), (3.2, .75)], Y, 0, .12), B(-.86, .86, .5, 2.2, 3.2, 5.3, Y, .25, mode="intersect")] + arches((4.25,), R, K))
    fend = M(fender(4.25, R, .80, 1.22, Y, .16, .08, .05), n="fenders")
    wins, panes = [], []
    for i in range(10):
        z = -4.72 + i*.73
        g, p = swin(1.23, 1.92, 2.62, z-.29, z+.29, .045); wins.append(g); panes.append(p)
    g, p = swin(1.23, 1.92, 2.62, 2.55, 3.02, .045); wins.append(g); panes.append(p)
    for x0, x1 in ((.04, 1.02), (-1.02, -.04)):
        g, p = zwin(3.35, 1, x0, x1, 1.98, 2.60); wins.append(g); panes.append(p)
    for x0, x1 in ((.25, .95), (-.95, -.25), (-.18, .18)):
        g, p = zwin(-5.35, -1, x0, x1, 1.92, 2.55); wins.append(g); panes.append(p)
    rails = [M(B(1.19, 1.25, y-.045, y+.045, -5.12, 3.12, K, .02), n=f"rail{i}") for i, y in enumerate((1.02, 1.40, 1.74))]
    rails += [B(-.98, .98, y-.045, y+.045, -5.375, -5.30, K, .02) for y in (1.02, 1.74)]
    rails += [B(-.98, .98, 2.68, 2.99, 3.30, 3.385, K, .08, n="header")]
    grille = [B(-.52, .52, .98, 1.66, 5.18, 5.27, "#b8bdc2", .04, n="grille")] + [B(x-.025, x+.025, 1.03, 1.61, 5.24, 5.30, K, .01) for x in (-.36, -.18, 0, .18, .36)]
    lamp = [M(B(.62, .82, 2.73, 2.93, 3.36, 3.43, RED, .09), B(.36, .56, 2.73, 2.93, 3.36, 3.43, AMB, .09), B(.60, .80, 1.12, 1.30, 5.17, 5.26, LENS, .05), B(.84, 1.08, 1.0, 1.16, 4.72, 5.0, AMB, .06),
              B(.82, 1.06, 1.12, 1.36, -5.39, -5.31, RED, .06), B(.86, 1.06, 2.74, 2.94, -5.39, -5.31, RED, .09), n="lamps")]
    bumpers = [B(-1.24, 1.24, .60, .94, 5.16, 5.45, K, .08, n="bumper_f"), B(-1.25, 1.25, .62, .92, -5.52, -5.30, K, .08, n="bumper_r"),
               truck_mirrors(1.23, 2.15, 3.3, .55, K, .04), M(rod("s", (.8, 1.55, 4.7), (1.15, 1.95, 5.05), .035, K), cyl("m", P(1.16, 2.0, 5.07), .14, .09, K, axis="z", round=.5), n="hoodmirror"),
               B(-.6, .6, .5, .78, -4.8, 4.9, K, .06, n="chassis")]
    roof = [B(-.55, .55, 3.08, 3.19, -2.4, -1.7, "#d89d0f", .05, n="hatch"), B(-.55, .55, 3.08, 3.19, 1.2, 1.9, "#d89d0f", .05, n="hatch2")]
    dg = [B(-1.29, -1.215, .80, 2.68, z0, z0+.38, K, .02) for z0 in (2.20, 2.62)]
    dp = [B(-1.305, -1.22, 1.05, 2.58, z0+.06, z0+.32, GLS, .02) for z0 in (2.20, 2.62)]
    wl, wp = wheels([(1.04, 4.25, R, .34), (1.00, -3.15, R, .50)], rim="#35373b", kind="cap", metal="steel", rr=.6)
    ls = [paint([box_, hood, fend]+roof), glass(panes), rubber(wins+rails), trim(bumpers), chrome(grille), lamps(lamp),
          paint(dg, "Steel_door", False), glass(dp, "Clear_glass_door")]
    parts = {**wp, "door": part(["Steel_door", "Clear_glass_door"], "hinge", [-1.25, 1.7, 3.0], [0, 1, 0])}
    return "Yellow school bus 11 m: long snout with silver grille, black bumpers and three black side rails, row of small windows, red and amber lamps over the windscreen, folding door on the right", *done(ls, wl, parts)


# ================================================================== double decker bus
@piece("double_decker_bus")
def double_decker_bus():
    # 8.6 x 2.5 x 4.4 m: red, two rows of windows, cream band, bonnet beside the half cab, open rear platform with a pole
    C, CR, K = "#c4231f", "#efe8d8", "#232427"; R = .50
    lower = grp("lower", [B(-1.23, 1.23, .48, 2.55, -4.20, 3.20, C, .10)] + arches((-2.4, 3.05), R, K) +
                [B(.55, 1.5, .62, 2.30, -4.5, -3.25, hexa(C, .5), .04, mode="sub")])
    upper = B(-1.25, 1.25, 2.38, 4.40, -4.22, 4.05, C, .36, n="upper")
    bonnet = grp("bonnet", [B(-.72, .30, .62, 1.62, 3.0, 4.22, C, .16)])
    fend = M(fender(3.05, R, .80, 1.26, C, .12, .07, .06), n="fenders")
    wins, panes = [], []
    def add(pair_): wins.append(pair_[0]); panes.append(pair_[1])
    for i in range(7): add(swin(1.25, 2.98, 3.72, -3.98+i*1.11, -3.06+i*1.11))
    for i in range(5): add(swin(1.23, 1.38, 2.10, -3.05+i*1.11, -2.13+i*1.11))
    add(swin(1.23, 1.35, 2.15, 2.52, 3.0))
    for x0, x1 in ((.07, 1.0), (-1.0, -.07)): add(zwin(4.05, 1, x0, x1, 2.98, 3.70)); add(zwin(-4.22, -1, x0, x1, 2.98, 3.70))
    add(zwin(3.20, 1, .36, 1.12, 1.36, 2.16)); add(zwin(3.20, 1, -1.10, -.10, 1.72, 2.16)); add(zwin(-4.20, -1, -1.05, .35, 1.38, 2.10))
    band = [grp("band", [B(-1.265, 1.265, 2.44, 2.60, -4.235, 4.065, CR, .07)])]
    board = [B(-.55, .25, 2.64, 2.90, 4.02, 4.08, K, .02, n="board"), M(B(1.24, 1.268, 2.65, 2.9, .8, 1.8, CR, .006), n="plate")]
    grille = [B(-.56, .14, .70, 1.52, 4.18, 4.26, "#8d1a17", .08, n="grille")] + [B(x-.02, x+.02, .76, 1.46, 4.23, 4.29, CHR, .008) for x in (-.42, -.21, 0)] + [B(-.60, .18, 1.46, 1.54, 4.18, 4.29, CHR, .03)]
    pole = [rod("pole", (1.17, .6, -3.42), (1.17, 2.4, -3.42), .04, CHR), rod("rail", (1.17, .6, -4.14), (1.17, 2.4, -4.14), .04, CHR)]
    steps = [B(.6, 1.2, .50+i*.0, .74+i*.26, -3.95+i*.22, -3.70+i*.22, "#4a4d52", .02) for i in range(3)]
    lamp = [M(ball("h", [.86, 1.02, 3.66], [.26, .26, .2], LENS), B(.86, 1.08, .75, 1.0, -4.245, -4.18, RED, .04), n="lamps"), B(-.3, .3, 3.98, 4.16, 4.01, 4.08, "#e8e2cc", .03, n="dest")]
    bumpers = [B(-1.2, 1.2, .46, .64, 3.12, 3.34, K, .06, n="bumper_f"), B(-1.2, 1.2, .48, .66, -4.34, -4.16, K, .06, n="bumper_r"), B(-.7, .7, .36, .6, -3.9, 3.6, K, .08, n="chassis"),
               truck_mirrors(1.2, 2.0, 3.2, .4, K, .035)] + steps
    canL = [M(cyl("can", P(.86, 1.02, 3.58), .15, .18, C, axis="z", round=.3), n="cans")]
    wl, wp = wheels([(1.06, 3.05, R, .30), (1.00, -2.4, R, .48)], rim="#a5211d", kind="cap", metal="steel", rr=.62)
    ls = [paint([lower, upper, bonnet, fend]+canL), paint(band, "Steel_band"), glass(panes), rubber(wins+board[:1]), trim(bumpers+board[1:]), chrome(grille+pole), lamps(lamp)]
    return "Red double-decker bus 8.6 m: two rows of windows, cream band between the decks, bonnet with radiator beside the half cab, open rear platform with pole", *done(ls, wl, wp)


# ================================================================== tour bus
@piece("tour_bus")
def tour_bus():
    # 12.2 x 2.55 x 3.65 m: white coach, tall raked screen, one long black window band, blue swoosh at the back, drooping horn mirrors
    W, BL, K = "#f0f2f4", "#2463b8", "#232529"; R = .52
    prof = [(5.95, .45), (6.06, 1.35), (5.72, 3.15), (5.25, 3.52), (-5.85, 3.55), (-6.05, 3.30), (-6.05, .45)]
    def body(g, c, n="body"):
        return grp(n, [long_side("p", prof, c, g, .18), B(-1.27-g, 1.27+g, .3, 3.7, -6.1-g, 6.1+g, c, .22, mode="intersect")] + arches((4.1, -3.3), R, K))
    lines = grp("lines", [B(-1.4, 1.4, .5, 1.35, z-.012, z+.012, K, .004) for z in (-1.9, -.55, .8, 2.15)] + [B(-1.4, 1.4, 1.338, 1.362, -2.0, 2.2, K, .004)], mode="seam", blend=.022)
    band = [grp("glassband", [body(.012, GLS), long_side("w", [(-5.55, 1.98), (5.05, 1.70), (5.62, 1.72), (5.38, 3.02), (-5.1, 3.05)], GLS, 0, .06, mode="intersect")])]
    pillars = [grp("pillars", [body(.02, K), grp("set", [B(-1.5, 1.5, 1.6, 3.2, z-.035, z+.035, K, .01) for z in (-4.0, -2.55, -1.1, .35, 1.8, 3.25, 4.5)], mode="intersect"),
                               long_side("w", [(-5.55, 1.98), (5.05, 1.70), (5.62, 1.72), (5.38, 3.02), (-5.1, 3.05)], K, 0, 0, mode="intersect")])]
    screen = [slab("screen", (6.075, 1.42), (5.745, 3.14), 2.28, GLS, .07)]
    rim = [slab("frame", (6.055, 1.34), (5.735, 3.20), 2.42, K, .06)]
    rear = zwin(-6.05, -1, -.9, .9, 2.3, 2.95)
    stripe = [grp("swoosh", [body(.009, BL), grp("s", [box("a", [0, 1.38, -3.55], [3.2, .42, 2.5], BL, rotate=[38, 0, 0]), B(-1.6, 1.6, .50, .92, -5.9, -4.0, BL, .02),
                                                        box("b", [0, 1.38, -4.62], [3.2, .30, 2.3], BL, rotate=[38, 0, 0])], mode="intersect"),
                             B(-1.6, 1.6, .5, 1.95, -6.2, 0, BL, .01, mode="intersect")])]
    def horn_(sx):
        return [bent("arm", [(sx*1.05, 3.15, 5.55), (sx*1.38, 3.20, 6.15), (sx*1.45, 2.75, 6.42), (sx*1.45, 2.45, 6.42)], .06, W, f=.3), box("pod", [sx*1.45, 2.25, 6.42], [.22, .50, .18], K, round=.8)]
    roof = [B(-.8, .8, 3.50, 3.70, -1.2, 1.4, W, .09, n="ac"), B(-.55, .55, 3.50, 3.66, -4.2, -3.2, W, .07, n="hatch"), B(-.55, .55, 3.50, 3.64, 2.9, 3.6, W, .06, n="hatch2")]
    lamp = [M(B(.66, 1.08, .84, 1.04, 5.95, 6.075, LENS, .07), B(.96, 1.16, .9, 1.5, -6.09, -6.02, RED, .04), B(.45, .62, .62, .72, 5.96, 6.08, AMB, .03), n="lamps")]
    low = [B(-1.26, 1.26, .40, .70, 5.80, 6.12, "#cfd3d8", .12, n="bumper_f"), B(-.62, .62, .68, .98, 5.96, 6.08, K, .06, n="intake"), slab("blue", (6.06, 1.22), (6.04, 1.34), 2.0, BL, .06),
           B(-1.2, 1.2, .42, .66, -6.12, -5.9, K, .08, n="bumper_r"), B(-.7, .7, .36, .7, -5.0, 4.8, K, .08, n="chassis"), B(-1.25, -1.2, .6, 3.0, 4.62, 5.40, K, .02, n="doorframe")]
    wl, wp = wheels([(1.07, 4.1, R, .32), (1.02, -3.3, R, .48)], rim="#c9ced3", kind="alloy", rr=.6)
    ls = [paint([grp("body", [body(0, W), lines])]+stripe+roof+horn_(1)[:1]+horn_(-1)[:1]), glass(band+screen+[rear[1]]), rubber(pillars+rim+[rear[0]]), trim(low+horn_(1)[1:]+horn_(-1)[1:]), lamps(lamp),
          glass([B(-1.30, -1.22, .68, 2.9, 4.70, 5.32, "#3d4f5c", .02)], "Clear_glass_door")]
    return "White tour coach 12 m: tall raked windscreen, long black window band, blue swoosh stripes at the rear, mirrors hanging like horns from the front corners", *done(ls, wl, {**wp, "door": part(["Clear_glass_door"], "slide", [-1.26, 1.8, 5.0], [0, 0, -1])})


# ================================================================== caravan
@piece("caravan")
def caravan():
    # 7.0 x 2.3 x 2.75 m with the drawbar: white, rounded raked nose, twin axle, stripes, roof units, hitch and jockey wheel
    W, G, K = "#eeece6", "#8a9097", "#2c2e32"; R = .34
    prof = [(2.55, .55), (2.88, 1.15), (2.42, 2.40), (1.85, 2.66), (-2.55, 2.66), (-2.75, 2.40), (-2.72, .55)]
    def body(g, c):
        return grp("body", [side("p", prof, c, g, .22), B(-1.14-g, 1.14+g, .4, 2.8, -2.8-g, 2.95+g, c, .2, mode="intersect")] + [cyl(f"a{i}", P(0, R, z), R+.07, 5, K, axis="x", mode="sub") for i, z in enumerate((-.35, -1.12))])
    wins, panes = [], []
    for y0, y1, z0, z1 in ((1.55, 2.08, .75, 1.55), (1.68, 2.10, -.55, -.08), (1.85, 2.14, -1.18, -.92), (1.55, 2.12, -2.35, -1.55)):
        g, p = swin(1.14, y0, y1, z0, z1, .05); wins.append(g); panes.append(p)
    wins.append(slab("fg", (2.8275, 1.38), (2.54, 2.16), 1.78, "#c8cbcd", .07)); panes.append(slab("fp", (2.835, 1.46), (2.56, 2.18), 1.62, GLS, .08) if False else slab("fp", (2.829, 1.45), (2.566, 2.165), 1.62, GLS, .09))
    wins.append(B(-.7, .7, 1.6, 2.15, -2.765, -2.68, "#c8cbcd", .05)); panes.append(B(-.62, .62, 1.66, 2.09, -2.785, -2.68, GLS, .04))
    stripes = [grp("stripes", [body(.008, G), grp("s", [B(-1.4, 1.4, 1.02, 1.11, -2.9, 3.0, G, .005), B(-1.4, 1.4, 1.20, 1.245, -2.9, 3.0, G, .005), B(-1.4, 1.4, .55, .74, -2.9, 3.0, G, .005)], mode="intersect")])]
    flare = [M(fender(-.35, R, 1.06, 1.18, W, .07, .06, .06), fender(-1.12, R, 1.06, 1.18, W, .07, .06, .06), n="flares")]
    roof = [B(-.42, .42, 2.62, 2.86, -.25, .55, W, .1, n="ac"), B(-.3, .3, 2.62, 2.74, 1.15, 1.6, "#d6d8d8", .05, n="vent"), B(-.3, .3, 2.62, 2.74, -1.9, -1.4, "#d6d8d8", .05, n="vent2")]
    hatch = [grp("locker", [B(1.13, 1.155, .78, 1.0, 1.4, 1.95, "#dcdad4", .01)])]
    bar = [M(rod("a", (.75, .56, 2.4), (.05, .56, 3.85), .055, K, round_=1), n="aframe"), B(-.1, .1, .50, .64, 3.75, 4.08, K, .05, n="hitch"), rod("jp", (0, .2, 3.55), (0, .86, 3.55), .045, "#9aa0a6"),
           B(-.07, .07, .1, .24, 3.50, 3.60, "#9aa0a6", .02, n="fork"), rod("handle", (-.14, .86, 3.55), (.14, .86, 3.55), .028, K, round_=1), rod("cross", (-.4, .56, 3.12), (.4, .56, 3.12), .035, K),
           M(rod("leg", (.9, .58, -2.45), (.9, .03, -2.45), .035, "#9aa0a6"), B(.82, .98, 0, .05, -2.53, -2.37, "#9aa0a6", .015), n="steady"), B(-.8, .8, .42, .6, -2.5, 2.3, K, .05, n="chassis"),
           M(rod("ax", (0, R, -.35), (.95, R, -.35), .05, K), rod("ax2", (0, R, -1.12), (.95, R, -1.12), .05, K), rod("h", (.5, R, -.35), (.5, .5, -.35), .05, K), rod("h2", (.5, R, -1.12), (.5, .5, -1.12), .05, K), n="axles")]
    jw = [cyl("tyre", [0, .12, 3.55], .12, .08, K, axis="x", round=.4)]
    lamp = [M(B(.82, 1.0, .75, 1.15, -2.78, -2.69, RED, .04), B(.82, 1.0, 1.2, 1.36, -2.78, -2.69, AMB, .04), n="lamps"), B(-.35, .35, 2.30, 2.36, 2.44, 2.49, AMB, .02, n="mark") if False else M(B(.7, .92, .78, .90, 2.62, 2.76, LENS, .04), n="front")]
    leaf = [grp("leaf", [B(1.13, 1.165, .66, 2.34, .02, .62, "#e4e2dc", .03)]), B(1.155, 1.20, 1.38, 1.46, .08, .22, G, .02, n="handle")]
    dg = [B(1.14, 1.185, 1.68, 2.14, .14, .50, GLS, .05)]
    wl, wp = wheels([(1.02, -.35, R, .22), (1.02, -1.12, R, .22)], rim="#c9ced3", kind="alloy", rr=.62)
    ls = [paint([body(0, W)]+stripes+flare+roof+hatch), glass(panes), rubber(wins+jw), trim(bar), lamps(lamp), paint(leaf, "Steel_door", False), glass(dg, "Clear_glass_door")]
    return "White travel caravan 7 m: raked rounded nose with a wide window, door and four windows, grey stripes, twin axle, roof units, A-frame hitch with jockey wheel", *done(ls, wl, {**wp, "door": part(["Steel_door", "Clear_glass_door"], "hinge", [1.15, 1.5, .62], [0, 1, 0])}, setting=["road", "camp"])


# ================================================================== delivery truck (walk-in step van)
@piece("delivery_truck")
def delivery_truck():
    # 6.7 x 2.3 x 3.1 m: pale grey walk-in van: tall flat front with two big screens, short snout, long tall cargo box
    C, K = "#c7ccd1", "#27292d"; R = .45
    cargo = grp("cargo", [B(-1.18, 1.18, .72, 3.10, -3.25, 1.45, C, .09)] + arches((-2.05,), R, K))
    cab = grp("cab", [side("p", [(1.4, .72), (2.72, .72), (2.74, 1.60), (2.48, 2.86), (2.2, 2.98), (1.4, 2.98)], C, 0, .08), B(-1.15, 1.15, .5, 3.2, 1.35, 2.9, C, .14, mode="intersect")] + arches((2.45,), R, K))
    snout = grp("snout", [side("p", [(2.6, .72), (3.32, .72), (3.34, 1.44), (3.18, 1.58), (2.6, 1.68)], C, 0, .07), B(-1.12, 1.12, .5, 1.8, 2.5, 3.4, C, .16, mode="intersect")] + arches((2.45,), R, K))
    ribs = [M(B(1.165, 1.195, .9, 2.95, z-.03, z+.03, C, .01), n=f"rib{i}") for i, z in enumerate((-3.0, -.6, 1.25))] + [M(B(1.165, 1.197, 1.28, 1.36, -3.1, 1.3, "#aeb4ba", .01), n="belt")]
    screens = [M(slab("g", (2.733, 1.73), (2.517, 2.77), 1.03, K, .06) | {"at": [.54, 2.25, 2.62]}, n="frames")]
    panes = [M(slab("p", (2.738, 1.80), (2.53, 2.71), .90, GLS, .08) | {"at": [.54, 2.255, 2.637]}, n="screens")]
    grille = [B(-.55, .55, .96, 1.40, 3.29, 3.37, K, .03, n="grille")] + [B(-.5, .5, y-.022, y+.022, 3.33, 3.40, CHR, .008) for y in (1.06, 1.18, 1.30)]
    lamp = [M(B(.68, .92, 1.08, 1.30, 3.28, 3.38, LENS, .08), B(.72, .88, .92, 1.02, 3.28, 3.38, AMB, .03), B(.92, 1.08, .9, 1.25, -3.29, -3.21, RED, .03), B(.5, .66, 2.98, 3.06, 2.2, 2.34, AMB, .02), B(.9, 1.06, 2.96, 3.04, -3.28, -3.2, RED, .02), n="lamps"),
            B(-.08, .08, 2.99, 3.07, 2.2, 2.34, AMB, .02, n="mid")]
    low = [B(-1.17, 1.17, .56, .88, 3.24, 3.45, K, .08, n="bumper_f"), B(-1.17, 1.17, .50, .70, -3.45, -3.20, K, .05, n="bumper_r"), B(-.55, .55, .42, .76, -3.1, 3.0, K, .06, n="chassis"),
           M(B(.9, 1.2, .48, .56, 1.45, 2.0, K, .02), B(.9, 1.0, .5, .76, 1.5, 1.95, K, .02), n="step"), truck_mirrors(1.14, 2.05, 2.4, .55, K, .032)]
    frame = [grp("rframe", [B(-1.02, 1.02, .88, 2.9, -3.285, -3.20, "#9aa1a8", .02)])]
    roll = [B(-.92, .92, .95, 2.82, -3.305, -3.25, C, .01, n="roll")] + [B(-.92, .92, y-.008, y+.008, -3.34, -3.28, K, .003, mode="seam", blend=.016) for y in (1.3, 1.68, 2.06, 2.44)] + [B(-.15, .15, 1.04, 1.10, -3.33, -3.28, K, .01, n="grab")]
    dl, dp = cabdoors(1.145, .88, 2.62, 1.55, 2.30, C, 1.78)
    wl, wp = wheels([(.99, 2.45, R, .28), (.96, -2.05, R, .42)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint([cargo, cab, snout]+ribs+frame), paint(roll, "Steel_door_rear", False), rubber(screens), glass(panes), trim(low+grille[:1]), chrome(grille[1:]), lamps(lamp)]+dl
    return "Pale grey walk-in delivery truck 6.7 m: tall flat face with two big windscreens above a short snout, high plain cargo box, sliding roll door at the back; cab doors open", *done(ls, wl, {**wp, **dp, "rear_door": part(["Steel_door_rear"], "slide", [0, 1.9, -3.3], [0, 1, 0])})


# ================================================================== semi truck with box trailer
@piece("semi_truck")
def semi_truck():
    # 16.5 x 2.6 x 4.1 m: maroon long-nose tractor (upright chrome grille, twin stacks, sleeper, tanks) and a plain box trailer
    C, T, K = "#8e1f2d", "#dfe1e3", "#242529"; R = .52
    hood = grp("hood", [side("p", [(7.90, 1.05), (7.90, 2.22), (7.72, 2.40), (5.75, 2.56), (5.75, 1.05)], C, 0, .10), B(-.74, .74, .8, 2.8, 5.7, 7.95, C, .2, mode="intersect")])
    fend = M(fender(7.10, R, .66, 1.26, C, .16, .10, .12), B(.70, 1.20, 1.0, 1.25, 5.75, 6.55, C, .08), n="fenders")
    cab = grp("cab", [side("p", [(4.55, 1.05), (5.90, 1.05), (5.90, 2.45), (5.62, 3.22), (5.3, 3.32), (4.55, 3.32)], C, 0, .08), B(-1.15, 1.15, .8, 3.5, 4.5, 6.0, C, .14, mode="intersect")])
    sleeper = B(-1.20, 1.20, 1.05, 3.62, 3.20, 4.62, C, .16, n="sleeper")
    fairing = grp("fairing", [side("p", [(3.22, 3.5), (5.2, 3.45), (4.45, 4.02), (3.6, 4.10), (3.22, 4.06)], C, 0, .12), B(-1.14, 1.14, 3.3, 4.3, 3.2, 5.3, C, .25, mode="intersect")])
    visor = B(-1.12, 1.12, 3.14, 3.28, 5.55, 5.88, T, .05, n="visor")
    wins, panes = [], []
    for x0, x1 in ((.04, 1.0), (-1.0, -.04)):
        wins.append(slab("f", (5.875, 2.49), (5.66, 3.09), x1-x0+.06, K, .06) | {"at": P((x0+x1)/2, 2.79, 5.766)}); panes.append(slab("p", (5.86, 2.55), (5.68, 3.04), x1-x0-.06, GLS, .085) | {"at": P((x0+x1)/2, 2.795, 5.772)})
    g, p = swin(1.20, 2.55, 3.05, 3.60, 4.10, .05); wins.append(g); panes.append(p)
    lines = [M(B(1.19, 1.212, 1.35, 3.3, 3.42, 3.47, hexa(C, .6), .005), B(1.19, 1.212, 1.35, 3.3, 4.34, 4.39, hexa(C, .6), .005), n="skirtline")]
    vents = [M(B(.72, .765, 1.55+i*.13, 1.61+i*.13, 6.0, 6.9, K, .012), n=f"vent{i}") for i in range(3)]
    grille = [B(-.56, .56, 1.02, 2.30, 7.84, 7.98, "#c4cad0", .08, n="grille"), B(-.46, .46, 1.12, 2.20, 7.95, 8.00, "#8c9298", .03, n="inner")] + [B(x-.02, x+.02, 1.12, 2.20, 7.97, 8.04, CHR, .008) for x in (-.36, -.24, -.12, 0, .12, .24, .36)]
    stacks = [M(cyl("s", P(1.20, 3.0, 4.66), .11, 2.9, CHR, round=.05), cyl("shield", P(1.20, 2.25, 4.66), .15, 1.0, "#aab0b6", round=.1), rod("br", (1.1, 2.9, 4.6), (1.2, 2.9, 4.66), .05, CHR), n="stacks")]
    tanks = [M(cyl("t", P(.96, .92, 5.05), .40, 1.25, "#c4cad0", axis="z", round=.2), cyl("band", P(.96, .92, 4.7), .42, .10, "#8c9298", axis="z"), cyl("band2", P(.96, .92, 5.4), .42, .10, "#8c9298", axis="z"),
               B(.9, 1.3, .48, .60, 5.75, 6.35, "#aab0b6", .03), B(.9, 1.25, .80, .90, 5.72, 6.28, "#aab0b6", .03), B(.9, 1.0, .5, .95, 5.72, 5.9, "#aab0b6", .02), n="tanks")]
    bumper = [B(-1.28, 1.28, .58, 1.04, 7.82, 8.20, "#c4cad0", .1, n="bumper")]
    lamp = [M(B(.84, 1.08, 1.36, 1.56, 7.45, 7.62, LENS, .07), B(.86, 1.06, 1.36, 1.56, 7.34, 7.47, AMB, .03), B(.25, .45, 3.30, 3.40, 5.45, 5.60, AMB, .03), B(.72, .92, 3.26, 3.36, 5.45, 5.58, AMB, .03),
              B(.9, 1.15, 1.68, 1.84, -8.36, -8.28, RED, .03), B(.3, .55, .78, .92, -8.36, -8.24, RED, .03), n="lamps")]
    cans = [M(B(.80, 1.12, 1.30, 1.60, 7.15, 7.52, C, .1), n="cans")]
    frame = [M(B(.42, .62, .82, 1.14, .9, 7.6, K, .03), n="rails"), B(-.6, .6, .8, 1.0, 1.4, 5.0, K, .04, n="cross"), B(-.8, .8, 1.12, 1.62, 1.75, 2.85, "#3b3d42", .06, n="fifth"),
             M(B(.78, 1.28, 1.14, 1.22, .95, 3.65, K, .03), n="guards"), M(rod("a1", (0, R, 7.10), (1.0, R, 7.10), .07, K), rod("a2", (0, R, 3.0), (1.0, R, 3.0), .08, K), rod("a3", (0, R, 1.55), (1.0, R, 1.55), .08, K),
             rod("sf", (.52, R, 7.1), (.52, 1.0, 7.1), .09, K), rod("sr", (.52, R, 3.0), (.52, 1.0, 3.0), .09, K), rod("sr2", (.52, R, 1.55), (.52, 1.0, 1.55), .09, K), n="axles"), truck_mirrors(1.16, 2.65, 5.65, .75, CHR, .05)]
    trailer = [B(-1.28, 1.28, 1.60, 4.05, -8.30, 2.90, T, .08, n="box")] + [B(-1.4, 1.4, 1.72, 3.93, z-.015, z+.015, K, .005, mode="seam", blend=.03) for z in (-6.9, -5.5, -4.1, -2.7, -1.3, .1, 1.5)]
    trailer_low = [M(B(1.22, 1.30, 1.58, 1.74, -8.3, 2.9, "#9aa1a8", .02), B(1.22, 1.30, 3.95, 4.07, -8.3, 2.9, "#9aa1a8", .02), n="edges")]
    under = [M(B(.45, .62, 1.36, 1.64, -8.0, .2, K, .03), rod("leg", (.85, 1.62, -.4), (.85, .08, -.4), .08, K), B(.70, 1.0, 0, .10, -.55, -.25, K, .03),
               rod("a4", (0, R, -5.75), (1.0, R, -5.75), .08, K), rod("a5", (0, R, -7.15), (1.0, R, -7.15), .08, K), rod("h4", (.52, R, -5.75), (.52, 1.4, -5.75), .09, K), rod("h5", (.52, R, -7.15), (.52, 1.4, -7.15), .09, K),
               rod("ug", (.9, 1.62, -8.22), (.9, .85, -8.22), .06, K), B(.82, 1.25, R+.1, R+.6, -7.98, -7.90, K, .02), n="under"), B(-1.2, 1.2, .74, .96, -8.33, -8.20, K, .05, n="bar"), B(-.6, .6, 1.3, 1.5, -.5, -.3, K, .03, n="xm")]
    rear = [B(-1.18, 1.18, 1.72, 3.92, -8.345, -8.28, "#cfd2d5", .02, n="doors")] + [B(x-.012, x+.012, 1.7, 3.95, -8.36, -8.31, K, .004) for x in (-.62, 0, .62)]
    dl, dp = cabdoors(1.15, 1.30, 3.12, 4.66, 5.52, C, 2.38)
    wl, wp = wheels([(1.05, 7.10, R, .34), (1.0, 3.0, R, .56), (1.0, 1.55, R, .56), (1.0, -5.75, R, .56), (1.0, -7.15, R, .56)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint([hood, fend, cab, sleeper, fairing]+lines+cans), paint([visor], "Steel_visor"), layer("Aluminium_trailer", "aluminium", trailer+trailer_low, rough=.45, hollow=True), paint(rear, "Steel_door_rear", False),
          glass(panes), rubber(wins+vents), chrome(grille+stacks+tanks+bumper), trim(frame+under), lamps(lamp)]+dl
    return "Maroon eighteen-wheeler 16.5 m: long nose with upright chrome grille, twin exhaust stacks, sleeper with roof fairing, fuel tanks, and a long plain white box trailer; cab doors open", *done(ls, wl, {**wp, **dp, "rear_door": part(["Steel_door_rear"], "hinge", [1.18, 2.8, -8.33], [0, 1, 0])})


# ------------------------------------------------------------------ flat-fronted cab (tanker, flatbed, car carrier)
def cabover(C, z0, z1, y0, y1, hw, R, az, sill=1.0):
    """Returns (paint, rubber, panes, grille/trim, chrome, lamps, door layers, door parts). z0 back, z1 front, y1 roof."""
    K = "#26282c"; h = y1-y0; wy = y0+h*.50; wt = y1-h*.13
    body = grp("cab", [side("p", [(z0, y0), (z1-.04, y0), (z1, y0+h*.40), (z1-.20, y1-.10), (z1-.45, y1), (z0, y1)], C, 0, .10), B(-hw, hw, y0-.2, y1+.2, z0, z1+.1, C, .2, mode="intersect"),
                       cyl("arch", P(0, R, az), R+.10, 6, K, axis="x", mode="sub")])
    za = lambda y: z1-.20*(y-(y0+h*.40))/(y1-.10-(y0+h*.40))
    frame = [slab("frame", (za(wy)-.012, wy), (za(wt)-.012, wt), hw*2-.22, K, .07)]
    panes = [M(slab("p", (za(wy+.06)-.006, wy+.06), (za(wt-.06)-.006, wt-.06), hw-.2, GLS, .08) | {"at": P(hw/2-.04, (wy+wt)/2, za((wy+wt)/2)-.006)}, n="panes")]
    low = [B(-hw*.62, hw*.62, y0+h*.07, y0+h*.33, z1-.08, z1+.035, K, .05, n="grille"),
           B(-hw-.01, hw+.01, y0-.28, y0+.06, z1-.30, z1+.14, "#8e959c", .10, n="bumper"), M(B(hw-.12, hw+.02, y0-.1, y0+.08, az+R+.14, z1-.15, K, .03), n="step"),
           truck_mirrors(hw-.02, wy+.15, z1-.25, .55, K, .04)]
    chrome_ = [B(-hw*.56, hw*.56, y-.022, y+.022, z1+.0, z1+.06, CHR, .008) for y in (y0+h*.13, y0+h*.20, y0+h*.27)]
    lamp = [M(B(hw-.42, hw-.14, y0-.16, y0+.0, z1+.08, z1+.17, LENS, .05), B(hw-.12, hw-.02, y0-.16, y0+.0, z1+.04, z1+.15, AMB, .03), n="head")]
    dl, dp = cabdoors(hw, y0+.14, y1-.18, z1-1.35, z1-.42, C, wy, (z1-1.25, z1-.52))
    return [body], frame, panes, low, chrome_, lamp, dl, dp


# ================================================================== tanker truck
@piece("tanker_truck")
def tanker_truck():
    # 13 x 2.55 x 3.7 m: silver flat-nosed tractor and a long polished tank with domed ends, catwalk and ladder
    C, T, K = "#b9c0c7", "#d3d8dd", "#26282c"; R = .52
    body, frame, panes, low, ch, lamp, dl, dp = cabover(C, 4.25, 6.45, .95, 3.25, 1.22, R, 5.35)
    tank = lathe("tank", [0, 2.35, -1.55], [[.55, -4.85], [.92, -4.74], [1.10, -4.48], [1.14, -4.2], [1.14, 4.2], [1.10, 4.48], [.92, 4.74], [.55, 4.85]], T, axis="z")
    rings = [cyl("ring", P(0, 2.35, z), 1.165, .09, "#aeb5bc", axis="z", round=.3) for z in (-5.6, -3.6, -1.55, .5, 2.5)]
    red = [grp("red", [cyl("o", P(0, 2.35, -1.55), 1.152, 8.4, RED, axis="z"), B(-1.3, 1.3, 1.98, 2.05, -5.75, 2.65, RED, .005, mode="intersect")])]
    hatches = [cyl("hatch", P(0, 3.50, z), .34, .12, "#8e959c", round=.2) for z in (-3.6, -1.55, .5)]
    walk = [B(-.34, .34, 3.44, 3.52, -5.0, 1.9, "#8e959c", .02, n="walk"), M(rod("rail", (.38, 3.72, -5.0), (.38, 3.72, 1.9), .045, "#c9ced3", round_=1), n="rails")]
    walk += [M(rod("post", (.38, 3.45, z), (.38, 3.72, z), .04, "#c9ced3"), n=f"post{i}") for i, z in enumerate((-5.0, -3.0, -1.0, 1.0, 1.9))]
    ladder = [M(rod("l", (.32, 1.2, -6.48), (.32, 3.6, -6.48), .045, "#8e959c"), rod("s", (.32, 3.6, -6.48), (.32, 3.50, -5.95), .045, "#8e959c"), rod("s2", (.32, 1.7, -6.48), (.32, 1.7, -6.2), .045, "#8e959c"), n="ladder")]
    ladder += [rod(f"rung{i}", (-.32, y, -6.48), (.32, y, -6.48), .032, "#8e959c") for i, y in enumerate((1.3, 1.65, 2.0, 2.35, 2.7, 3.05, 3.4))]
    under = [M(B(.42, .62, .82, 1.12, 1.6, 6.2, K, .03), B(.45, .66, 1.08, 1.34, -6.2, 1.2, K, .03), rod("sr", (.52, R, 2.9), (.52, 1.0, 2.9), .09, K), rod("sr2", (.52, R, 1.55), (.52, 1.0, 1.55), .09, K),
               rod("sf", (.52, R, 5.35), (.52, 1.0, 5.35), .09, K), rod("h4", (.52, R, -3.75), (.52, 1.15, -3.75), .09, K), rod("h5", (.52, R, -5.1), (.52, 1.15, -5.1), .09, K),
               rod("a1", (0, R, 5.35), (1.0, R, 5.35), .07, K), rod("a2", (0, R, 2.9), (1.0, R, 2.9), .08, K), rod("a3", (0, R, 1.55), (1.0, R, 1.55), .08, K), rod("a4", (0, R, -3.75), (1.0, R, -3.75), .08, K), rod("a5", (0, R, -5.1), (1.0, R, -5.1), .08, K),
               rod("leg", (.8, 1.35, .1), (.8, .08, .1), .08, K), B(.66, .94, 0, .1, -.04, .24, K, .03), B(.80, 1.26, R+.62, R+.70, -5.75, -3.1, K, .02), B(.80, 1.26, R+.62, R+.70, 1.0, 3.45, K, .02), n="under"),
             B(-.7, .7, 1.05, 1.34, 1.8, 2.7, "#3b3d42", .06, n="fifth")]
    under += [B(-.68, .68, 1.2, 1.52, z-.22, z+.22, K, .05, n=f"saddle{i}") for i, z in enumerate((-5.3, -3.6, -1.55, .5, 1.85))]
    low2 = [M(cyl("t", P(.94, .88, 4.0), .34, .9, "#aeb5bc", axis="z", round=.2), B(.9, 1.2, .62, .9, -2.6, -.9, "#8e959c", .07), B(.5, 1.0, .7, .86, -1.8, -1.6, K, .02), B(.5, .92, .84, 1.2, -1.8, -1.6, K, .02), n="boxes"),
            B(-1.2, 1.2, .72, .92, -6.45, -6.28, K, .05, n="bar"), M(rod("ug", (.8, 1.2, -6.2), (.8, .85, -6.35), .06, K), n="ug")]
    lamp += [M(B(.82, 1.12, .76, .90, -6.49, -6.42, RED, .03), B(.3, .5, 3.22, 3.32, 6.0, 6.12, AMB, .03), n="more")]
    defl = [B(-.7, .7, 3.20, 3.40, 4.6, 5.3, C, .09, n="roofbox")]
    wl, wp = wheels([(1.05, 5.35, R, .34), (1.0, 2.9, R, .54), (1.0, 1.55, R, .54), (1.0, -3.75, R, .54), (1.0, -5.1, R, .54)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint(body+defl), layer("Aluminium_tank", "aluminium", [tank]+rings, rough=.22, metal=.75, hollow=True), paint(red+hatches[:0], "Steel_stripe"), glass(panes), rubber(frame), trim(under+low+low2), chrome(ch+walk+ladder+hatches), lamps(lamp)]+dl
    return "Silver tanker truck 13 m: flat-nosed tractor pulling a long domed tank with hoops and a red line, catwalk with rails and hatches on top, rear ladder; cab doors open", *done(ls, wl, {**wp, **dp})


# ================================================================== flatbed truck
@piece("flatbed_truck")
def flatbed_truck():
    # 7.6 x 2.45 x 2.95 m: yellow flat-nosed cab, headboard rack with amber light bar, long flat steel deck, empty
    C, K = "#f3b515", "#26282c"; R = .48
    body, frame, panes, low, ch, lamp, dl, dp = cabover(C, 1.75, 3.65, .80, 2.70, 1.16, R, 2.75)
    deck = [B(-1.20, 1.20, 1.14, 1.30, -3.85, 1.45, "#8b9096", .02, n="deck")]
    deck += [B(x-.02, x+.02, 1.27, 1.34, -3.65, 1.3, "#6b7076", .008) for x in (-.72, -.36, 0, .36, .72)]
    rails = [M(B(1.14, 1.26, 1.10, 1.40, -3.85, 1.45, C, .03), n="side"), B(-1.26, 1.26, 1.06, 1.26, -3.95, -3.78, C, .04, n="tail")]
    head = [M(B(.98, 1.14, 1.2, 2.86, 1.50, 1.66, C, .03), B(.30, .40, 1.2, 2.8, 1.52, 1.64, C, .02), n="posts"), B(-1.14, 1.14, 2.74, 2.90, 1.50, 1.66, C, .04, n="top"), B(-1.14, 1.14, 2.05, 2.16, 1.52, 1.64, C, .03, n="mid")]
    bar = [B(-.74, .74, 2.68, 2.76, 2.55, 2.90, K, .03, n="barbase")]
    lamp += [B(-.70, .70, 2.75, 2.90, 2.60, 2.85, AMB, .06, n="lightbar"), M(B(.82, 1.12, .92, 1.06, -3.99, -3.90, RED, .02), n="tails")]
    under = [M(B(.40, .58, .72, 1.00, -3.6, 3.3, K, .03), B(.45, .56, .95, 1.18, -3.5, 1.3, K, .02), B(.82, 1.18, .60, 1.12, -.7, .7, "#8b9096", .07), B(.5, .9, .75, .9, -.3, .3, K, .02),
               rod("a1", (0, R, 2.75), (1.0, R, 2.75), .07, K), rod("a2", (0, R, -2.45), (1.0, R, -2.45), .08, K), rod("s1", (.5, R, 2.75), (.5, .9, 2.75), .08, K), rod("s2", (.5, R, -2.45), (.5, .9, -2.45), .08, K),
               fender(-2.45, R, .80, 1.18, K, .06, .07, .1), rod("fa", (.5, 1.0, -2.45), (.85, 1.05, -2.45), .05, K), n="under"),
             cyl("tank", [-.9, .72, 1.1], .26, .7, "#8b9096", axis="z", round=.2), rod("tb", (-.5, .75, 1.1), (-.9, .75, 1.1), .05, K), B(-1.1, 1.1, .66, .82, -3.92, -3.76, K, .04, n="bumper_r"), M(rod("d", (.5, .9, -3.6), (.8, .72, -3.82), .05, K), n="drop")]
    wl, wp = wheels([(1.0, 2.75, R, .30), (.96, -2.45, R, .46)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint(body+rails+head), layer("Steel_deck", "steel", deck, rough=.5, hollow=True), glass(panes), rubber(frame), trim(under+low+bar), chrome(ch), lamps(lamp)]+dl
    return "Yellow flatbed truck 7.6 m: flat-nosed cab with an amber light bar, tall headboard rack, long empty steel deck with yellow side rails; cab doors open", *done(ls, wl, {**wp, **dp})


# ================================================================== car carrier
@piece("car_carrier")
def car_carrier():
    # 13.4 x 2.6 x 3.95 m: blue flat-nosed tractor with an empty two-deck open rack, the upper deck reaching over the cab
    C, K, D = "#2566b4", "#26282c", "#8b9096"; R = .50
    body, frame, panes, low, ch, lamp, dl, dp = cabover(C, 4.2, 6.4, .80, 3.0, 1.22, R, 5.3)
    rack = []
    def beam(a, b, r=.08, n="t"): rack.append(M(rod("s", a, b, r, C), n=f"{n}{len(rack)}"))
    for y, z0, z1 in ((1.12, -6.5, 1.0), (2.66, -6.6, 3.9), (3.42, 3.7, 6.5)):
        rack.append(M(B(1.14, 1.28, y-.09, y+.09, z0, z1, C, .03), n=f"rail{len(rack)}"))
    for z in (-6.3, -3.2, -.7, 2.0, 3.8): beam((1.22, 1.05 if z < 1.5 else 1.2, z), (1.22, 2.66 if z < 3.7 else 3.42, z), .085, "post")
    beam((1.2, 1.12, -.7), (1.2, 2.66, -1.9), .06, "brace"); beam((1.2, 1.12, -6.3), (1.2, 2.66, -5.1), .06, "brace"); beam((1.2, 1.2, 2.0), (1.2, 2.66, .9), .06, "brace")
    beam((1.2, 2.66, 3.6), (1.2, 3.42, 4.1), .08, "step"); beam((1.2, 3.42, 6.3), (1.2, 2.95, 5.9), .06, "drop")
    beam((1.2, 1.12, 1.0), (1.2, 1.25, 2.1), .07, "goose")
    plates = []
    for y, z0, z1 in ((1.10, -6.5, 1.0), (2.64, -6.6, 3.9), (3.40, 3.7, 6.5)):
        plates.append(M(B(.45, 1.18, y-.02, y+.06, z0, z1, D, .02), n=f"track{len(plates)}"))
        zz = z0+.1
        while zz < z1:
            rack.append(rod("x", (-1.2, y-.05, zz), (1.2, y-.05, zz), .065, C)); zz += (z1-z0-.2)/max(1, round((z1-z0)/2.4))
        rack.append(rod("x", (-1.2, y-.05, z1-.1), (1.2, y-.05, z1-.1), .065, C))
    ramps = [M(box("ramp", [.8, .70, -6.95], [.66, .09, 1.2], D, rotate=[-42, 0, 0], round=.3), box("ramp2", [.8, 2.42, -6.92], [.66, .09, .8], D, rotate=[-35, 0, 0], round=.3), n="ramps")]
    under = [M(B(.40, .62, .72, 1.05, -6.3, 6.0, K, .03), rod("a1", (0, R, 5.3), (1.0, R, 5.3), .07, K), rod("a2", (0, R, 2.5), (1.0, R, 2.5), .08, K), rod("a4", (0, R, -3.9), (1.0, R, -3.9), .08, K), rod("a5", (0, R, -5.2), (1.0, R, -5.2), .08, K),
               rod("s1", (.52, R, 5.3), (.52, .9, 5.3), .09, K), rod("s2", (.52, R, 2.5), (.52, .9, 2.5), .09, K), rod("s4", (.52, R, -3.9), (.52, .9, -3.9), .09, K), rod("s5", (.52, R, -5.2), (.52, .9, -5.2), .09, K),
               B(.85, 1.26, .55, 1.0, -.6, 1.5, D, .07), B(.55, .9, .8, .95, .2, .7, K, .02), cyl("tank", P(.92, .80, 3.7), .30, .9, D, axis="z", round=.2), n="under"),
             B(-1.0, 1.0, .9, 1.15, 1.9, 3.1, "#3b3d42", .06, n="fifth")]
    hyd = [M(rod("c", (1.1, 1.15, -1.9), (1.1, 2.6, -2.9), .07, CHR), rod("c2", (1.1, 1.15, -4.4), (1.1, 2.6, -3.9), .07, CHR), n="rams")]
    lamp += [M(B(.85, 1.15, 1.02, 1.16, -6.62, -6.52, RED, .03), B(.3, .5, 2.98, 3.08, 6.0, 6.12, AMB, .03), n="more")]
    wl, wp = wheels([(1.05, 5.3, R, .34), (1.0, 2.5, R, .52), (1.0, -3.9, R, .52), (1.0, -5.2, R, .52)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint(body+rack), layer("Steel_deck", "steel", plates+ramps, rough=.5), glass(panes), rubber(frame), trim(under+low), chrome(ch+hyd), lamps(lamp)]+dl
    return "Blue car carrier 13 m: flat-nosed cab under an empty two-deck open rack with posts, braces, hydraulic rams and folded loading ramps; cab doors open", *done(ls, wl, {**wp, **dp})


# ================================================================== moving truck
@piece("moving_truck")
def moving_truck():
    # 7.6 x 2.45 x 3.35 m: white van cab with a sloping bonnet, big white box with an attic over the cab and one orange stripe
    W, O, K = "#eff0f1", "#ea6a1f", "#27292d"; R = .43
    nose = grp("nose", [side("p", [(1.0, .62), (3.72, .62), (3.76, 1.22), (3.58, 1.40), (2.62, 1.62), (1.0, 1.62)], W, 0, .10), B(-1.04, 1.04, .4, 1.9, .9, 3.9, W, .22, mode="intersect"),
                        cyl("arch", P(0, R, 2.75), R+.09, 6, K, axis="x", mode="sub")])
    cab = grp("cab", [side("p", [(1.0, 1.45), (2.80, 1.45), (2.15, 2.40), (1.85, 2.50), (1.0, 2.50)], W, 0, .09), B(-1.02, 1.02, 1.2, 2.7, .9, 3.0, W, .16, mode="intersect")])
    box_ = [B(-1.22, 1.22, 1.00, 3.35, -3.80, 1.25, W, .07, n="box"), B(-1.22, 1.22, 2.52, 3.35, 1.0, 2.35, W, .09, n="attic")]
    stripe = [M(B(1.19, 1.232, 2.05, 2.45, -3.72, -1.2, O, .008), box("slant", [1.211, 2.40, -1.02], [.042, .40, .72], O, rotate=[-38, 0, 0], round=.02), B(1.19, 1.232, 2.34, 2.72, -.86, 2.28, O, .008), n="stripe")]
    edges = [M(B(1.17, 1.245, .98, 1.12, -3.8, 1.25, "#9aa1a8", .02), B(1.17, 1.24, 3.26, 3.38, -3.8, 2.35, "#9aa1a8", .02), B(1.17, 1.24, 1.0, 3.37, -3.83, -3.72, "#9aa1a8", .02), n="edges")]
    screen = [slab("frame", (2.765, 1.56), (2.215, 2.36), 1.86, K, .07)]
    panes = [slab("pane", (2.745, 1.62), (2.24, 2.355), 1.72, GLS, .09)]
    grille = [B(-.58, .58, .90, 1.22, 3.70, 3.80, K, .05, n="grille")]
    ch = [B(-.52, .52, y-.022, y+.022, 3.75, 3.83, CHR, .008) for y in (1.0, 1.12)]
    lamp = [M(B(.64, .94, .96, 1.20, 3.66, 3.79, LENS, .06), B(.90, 1.02, .96, 1.20, 3.56, 3.70, AMB, .03), B(.98, 1.14, 1.15, 1.50, -3.85, -3.78, RED, .03), B(.95, 1.12, 3.14, 3.24, 2.30, 2.39, AMB, .02), n="lamps")]
    low = [B(-1.08, 1.08, .48, .80, 3.60, 3.88, "#8e959c", .10, n="bumper_f"), B(-1.18, 1.18, .60, .80, -4.02, -3.74, K, .05, n="step"), M(rod("h", (.8, .72, -3.85), (.8, 1.05, -3.7), .05, K), n="hang"),
           M(B(.40, .58, .60, 1.04, -3.6, 1.5, K, .03), B(.9, 1.1, .42, .62, 1.3, 2.2, K, .04), B(.5, 1.0, .5, .62, 1.6, 1.9, K, .02), rod("a1", (0, R, 2.75), (.95, R, 2.75), .06, K), rod("a2", (0, R, -2.35), (.95, R, -2.35), .08, K),
             rod("s1", (.5, R, 2.75), (.5, .8, 2.75), .08, K), rod("s2", (.5, R, -2.35), (.5, .8, -2.35), .08, K), n="chassis"), truck_mirrors(1.02, 1.85, 2.55, .42, K, .032)]
    frame = [B(-1.14, 1.14, 1.06, 3.20, -3.835, -3.74, "#9aa1a8", .02, n="rframe")]
    roll = [B(-1.04, 1.04, 1.14, 3.10, -3.86, -3.80, W, .01, n="roll")] + [B(-1.04, 1.04, y-.008, y+.008, -3.90, -3.83, K, .003, mode="seam", blend=.016) for y in (1.53, 1.92, 2.31, 2.70)] + [B(-.18, .18, 1.22, 1.29, -3.89, -3.84, K, .01, n="grab")]
    dl, dp = cabdoors(1.02, .78, 2.30, 1.20, 2.12, W, 1.62, (1.30, 2.02))
    wl, wp = wheels([(.92, 2.75, R, .28), (.96, -2.35, R, .44)], rim="#c9ced3", kind="star", rr=.6)
    ls = [paint([nose, cab]+box_), paint(stripe, "Steel_stripe"), paint(roll, "Steel_door_rear", False), rubber(screen), glass(panes), trim(low+grille), chrome(ch+edges+frame), lamps(lamp)]+dl
    return "White moving truck 7.6 m: van cab with sloped windscreen, big box with an attic over the cab and a stepped orange stripe, roll door and loading step at the back; cab doors open", *done(ls, wl, {**wp, **dp, "rear_door": part(["Steel_door_rear"], "slide", [0, 1.9, -3.3], [0, 1, 0])})


run(__file__)
