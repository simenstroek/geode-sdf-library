"""Grow list, sheet 3, rows 7-8: landmarks, places on base plates, globe, tunnel, poles, junkyard, roof, two trees. Front +z, metres."""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
from trees01 import Tree, sphere, UP
from gr_03b import slab, tri
from gr_06a import done, orchard
import grow_kit
from people import V, unit
import numpy as np
grow_kit.OUT.clear()

DARK = "#3d3833"


def turn(n, kids, x, y, z, ry=0, **k): return grp(n, kids, at=P(x, y, z), **({"rotate": [0, round(ry, 3), 0]} if ry else {}), **k)


def stacked(shapes, cell, pre="c"):
    """Shapes in groups by place, so the renderer can pass over the far ones."""
    cells = {}
    for s in shapes:
        at = s.get("at") or s.get("from") or [0, 0, 0]
        cells.setdefault((int(at[0]//cell), int(at[2]//cell)), []).append(s)
    return [grp(f"{pre}{i}", v) for i, v in enumerate(cells.values())]


# ------------------------------------------------------------------------------------------------ Colosseum
def ellipse(a, b, n):
    """n bays of equal arc length: (x, z, turn so local +z points out, chord, middle angle in degrees)."""
    T = [i*math.tau/2000 for i in range(2001)]; S_ = [0]
    for p, q in zip(T, T[1:]): S_.append(S_[-1]+math.hypot(a*(math.cos(q)-math.cos(p)), b*(math.sin(q)-math.sin(p))))
    def t_at(s):
        k = next(i for i, v in enumerate(S_) if v >= s-1e-9); return T[k]
    out = []
    for i in range(n):
        t0, t1, t = (t_at(S_[-1]*(i+f)/n) for f in (0, 1, .5))
        p0, p1 = (a*math.cos(t0), b*math.sin(t0)), (a*math.cos(t1), b*math.sin(t1))
        x, z = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; dx, dz = p1[0]-p0[0], p1[1]-p0[1]
        out.append((x, z, math.degrees(math.atan2(dz, -dx)), math.hypot(dx, dz), math.degrees(t)))
    return out


def arch_holes(y, w, h, c, z0=-5, z1=3):
    r = w/2
    return [bx("hole", -r, r, y, y+h-r, z0, z1, c, mode="sub"), cyl("round", [0, y+h-r, (z0+z1)/2], r, z1-z0, c, axis="z", mode="sub")]


@piece("colosseum")
def colosseum():
    # 188 x 156 m, outer wall 48 m: three storeys of arches and an attic; half the outer ring has fallen
    C, C2, CR, IN, SEAT, SEAT2 = "#cdb08a", "#bfa07a", "#dcc7a4", "#8a7258", "#b59a78", "#a68b6b"
    outer, inner, seats, arena = [], [], [], []
    bays = ellipse(94, 78, 44)
    kept = [i for i, q in enumerate(bays) if 130 <= q[4] % 360 <= 325]
    for i in kept:
        x, z, ry, L, _ = bays[i]; h = L/2+.35
        kids = [bx("wall", -h, h, 0, 47.2, -3, 0, C if i % 2 else "#c9ab85")]
        for y in (0, 11.2, 22.8): kids += arch_holes(y+(0 if y == 0 else 1.4), 7.0, 8.2 if y == 0 else 8.0, IN)
        kids += [bx("cornice", -h, h, y, y+1.3, -3.2, .8, CR) for y in (10.0, 21.4, 33.0)]
        kids += [bx("top", -h, h, 46.6, 48, -3.4, .9, CR), bx("window", -1.3, 1.3, 37.5, 41.5, -4.5, 1, DARK, mode="sub")]
        kids += [bx("half_column", -L/2-.8, -L/2+.8, 0, 46.8, -.5, .7, CR)]
        outer.append(turn(f"bay{i}", kids, x, 0, z, ry))
    for end, sgn in ((kept[0], 1), (kept[-1], -1)):   # the brick buttresses where the ring breaks off
        x, z, ry, L, _ = bays[end]
        outer.append(turn("buttress", [poly("wedge", [(sgn*L/2, 0), (sgn*(L/2+11), 0), (sgn*(L/2+2), 44), (sgn*L/2, 47)][::sgn], -3, .2, "#b88f6c")], x, 0, z, ry))
    for i, (x, z, ry, L, t) in enumerate(ellipse(84, 68, 44)):
        h = L/2+.35; top = 33 if 120 <= t % 360 <= 335 else 30.5
        kids = [bx("wall", -h, h, 0, top, -2.6, 0, C2 if i % 2 else "#b89872")]
        for y in (0, 11.2, 21.6): kids += arch_holes(y+(0 if y == 0 else 1.2), 6.0, 8.0 if y == 0 else 7.2, IN)
        kids += [bx("cornice", -h, h, y, y+1.1, -2.8, .5, CR) for y in (10.0, 20.4)]
        inner.append(turn(f"ring{i}", kids, x, 0, z, ry))
        if i % 2 == 0 and 135 <= t % 360 <= 320: inner.append(turn("spoke", [bx("spoke_wall", -1, 1, 0, 9.5, -.5, 10.5, C2)], x, 0, z, ry))
    for k in range(5):
        f = k/4; hh = 26-f*22
        for i, (x, z, ry, L, t) in enumerate(ellipse(75.5-f*29, 59.5-f*29, 22)):
            seats.append(turn(f"seat{k}_{i}", [bx("step", -L/2-.8, L/2+.8, 0, hh, -3.6, 3.6, SEAT if k % 2 else SEAT2)], x, 0, z, ry))
    for i, (x, z, ry, L, t) in enumerate(ellipse(60, 44, 24)):   # radial walls of the fallen seating
        if i % 2: seats.append(turn("radial", [bx("radial_wall", -1, 1, 0, 14.5, -13, 16, "#bda27e")], x, 0, z, ry))
    for k in range(-6, 7):
        z = k*4.3; w = 46*math.sqrt(max(0, 1-(z/30)**2))
        arena.append(bx("floor", -w, w, 0, 1.2, z-2.2, z+2.2, "#c2a880"))
        if abs(k) < 5 and k % 2 == 0: arena += [bx("cellar_wall", -w*.85, w*.25, 1, 4.6, z-1, z+1, "#9d8466")]
    arena.append(bx("boards", 14, 40, 1, 2.2, -14, 14, "#a98a62"))
    return "Colosseum 188 x 156 m: elliptical ring of arcades, half the outer wall (48 m) still standing with its buttressed ends, stepped seating, arena with cellar walls", [
        layer("Stone", "stone", stacked(outer, 50)), layer("Stone_inner", "stone", stacked(inner, 50)), layer("Stone_seats", "stone", stacked(seats, 45)), layer("Sand", "sand", arena)], {"setting": ["town"], "is": "colosseum"}


# ------------------------------------------------------------------------------------------------ Stonehenge
@piece("stonehenge")
def stonehenge():
    # sarsen ring 33 m across, stones 4.1 m with lintels; five trilithons 6 to 7.3 m in a horseshoe open to the front
    r = random.Random(4); G = ("#b0ada4", "#a3a097", "#bbb7ac", "#999690")
    def stone(n, x, z, ry, w, h, d, c, lean=0, y=-.1):
        kids = [bx("block", -w/2, w/2, 0, h, -d/2, d/2, c, round=.35)]
        for s in (-1, 1):
            kids.append(box("chip", [s*(w/2+.35), h*r.uniform(.55, 1.0), r.uniform(-.2, .2)], [.9, h*.45, d*2], c, rotate=[0, 0, s*r.uniform(8, 20)], mode="sub", round=.1))
        kids.append(box("face", [r.uniform(-.4, .4), h*r.uniform(.2, .7), r.choice((-1, 1))*(d/2+.42)], [w*1.2, h*.4, 1.0], c, rotate=[r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(-30, 30)], mode="sub", round=.1))
        g = grp(n, kids, at=P(x, y, z)); g["rotate"] = [round(lean, 2), round(ry, 2), 0]; return g
    stones = []
    for i in range(30):
        a = math.radians(i*12); x, z = 16*math.sin(a), 16*math.cos(a)
        stones.append(stone(f"sarsen{i}", x, z, i*12+r.uniform(-4, 4), r.uniform(1.95, 2.3), 4.3, r.uniform(1.1, 1.35), G[i % 4]))
    for i in range(30):   # lintels over neighbours, several lost
        if i in (6, 7, 11, 16, 17, 18, 23, 26): continue
        a = math.radians(i*12+6); x, z = 15.95*math.sin(a), 15.95*math.cos(a)
        stones.append(turn(f"lintel{i}", [bx("beam", -1.68, 1.68, 0, .85, -.6, .6, G[(i+1) % 4], round=.18)], x, 4.02, z, i*12+6))
    for k, (ang, h) in enumerate(((180, 7.2), (116, 6.3), (244, 6.3), (58, 5.6), (302, 5.6))):
        a = math.radians(ang); cx, cz = 7.6*math.sin(a), 7.6*math.cos(a); tx, tz = math.cos(a), -math.sin(a)
        for s in (-1, 1):
            stones.append(stone(f"tri{k}_{s}", cx+s*1.55*tx, cz+s*1.55*tz, ang, 2.3, h, 1.45, G[(k+s) % 4]))
        stones.append(turn(f"tri_lintel{k}", [bx("beam", -2.9, 2.9, 0, 1.1, -.75, .75, G[k % 4], round=.22)], cx, h-.3, cz, ang))
    for i in range(16):   # bluestones
        a = math.radians(i*22.5+9)
        if abs(math.degrees(a)) % 360 < 30 or math.degrees(a) % 360 > 330: continue
        stones.append(stone(f"blue{i}", 11.8*math.sin(a), 11.8*math.cos(a), math.degrees(a), .9, r.uniform(1.6, 2.3), .6, "#6f747a"))
    for i, (x, z, ry, lx) in enumerate(((2.5, 3.0, 20, 4.2), (-3.5, 10.5, 70, 2.6), (6.5, 20, -35, 3.6), (-13, 17, 10, 2.4))):
        stones.append(turn(f"fallen{i}", [bx("slab", -lx/2, lx/2, 0, .8, -.9, .9, G[i], round=.3)], x, 0, z, ry))
    grass = [lathe("turf", [0, 0, 0], [[23, 0], [22.8, .2], [22.2, .32]], "#748a48"), lathe("altar_earth", [0, .3, 0], [[6, 0], [5.6, .05]], "#8a8456")]
    return "Stonehenge: ring of sarsens with lintels (some fallen), bluestones, five trilithons in a horseshoe, turf", [layer("Stone", "stone", stones), layer("Grass", "grass", grass)], {"setting": ["ruins"]}


# ------------------------------------------------------------------------------------------------ pyramid
@piece("pyramid")
def pyramid_():
    # Egyptian pyramid, base 230 m, 143 m high: stepped courses, smooth casing left at the top, doorway, fallen blocks
    r = random.Random(2); A, H_ = 115.0, 143.0; C = ("#cfb183", "#c6a678", "#d5b98c")
    stone = []; n = 26; top = 112.0; hh = top/n
    for i in range(n):
        h = A*(1-i*hh/H_); stone.append(bx(f"course{i}", -h, h, i*hh, (i+1)*hh+.01, -h, h, C[i % 3], round=.5))
    h0 = A*(1-top/H_)-1.0
    cap = [box("casing", [0, (top+H_)/2, 0], [2*h0+4, H_-top, 2*h0+4], "#e2cfa6", cone=.985)]
    for k, x in enumerate((-18, -9, 1, 12, 21)):   # the casing's ragged lower edge
        for s in (-1, 1):
            d = h0+1.6
            cap.append(bx("ragged", x-4.5, x+4.5, top-2-r.uniform(0, 5), top+2, s*d-1.8, s*d+1.8, "#e2cfa6"))
            cap.append(bx("ragged2", s*d-1.8, s*d+1.8, top-2-r.uniform(0, 5), top+2, x-4.5, x+4.5, "#e2cfa6"))
    face_z = lambda y: A*(1-y/H_)
    y = 2*hh; z = face_z(y)
    door_ = [bx("porch", -11, 11, y, y+17, z-22, z+1.5, "#bd9d70"), bx("way", -4, 4, y, y+10, z-10, z+5, DARK, mode="sub")]
    door_ = [grp("entrance", door_+[box("gable_cut", [s*11, y+17, z], [14, 9, 60], "#bd9d70", rotate=[0, 0, -s*35], mode="sub") for s in (-1, 1)])]
    door_ += [bx(f"lintel{s}", s*4-4.3, s*4+4.3, y+11.2, y+13.6, z-.5, z+2.6, "#dcc59a") for s in (0,)]
    door_ += [box("gable_stone", [s*3.4, y+15, z+1.6], [9.5, 2.6, 2.4], "#dcc59a", rotate=[0, 0, -s*35]) for s in (-1, 1)]
    for k in range(4): door_.append(bx("stair", -9, 9, 0, y-k*y/4, z+k*4-1, z+(k+1)*4, C[k % 3], round=.4))
    rubble = []
    for i in range(34):
        x = max(-108, min(-55, r.gauss(-82, 14))); z_ = A+r.uniform(-1.5, 2); s = r.uniform(3, 6.5)
        rubble.append(box(f"block{i}", P(x, s*.4, z_), [s*1.3, s*.85, s], C[i % 3], rotate=[r.uniform(-12, 12), r.uniform(0, 90), r.uniform(-12, 12)], round=.5))
    return "Egyptian pyramid 230 m: stepped limestone courses, smooth casing at the top, entrance with gable stones and stair, fallen blocks", [
        layer("Sandstone", "stone", stone+door_+rubble, hollow=True), layer("Limestone", "stone", cap)], {"setting": ["desert"], "is": "pyramid"}


# ------------------------------------------------------------------------------------------------ Empire State Building
@piece("empire_state_building")
def empire_state_building():
    # 443 m to the tip: base 129 x 57 m, setbacks, shaft with a recessed middle on both long sides, mast and antenna
    S1, S2, CR, W, M = "#c9bca6", "#beb09a", "#ddd3c0", "#4f5860", "#a9b0b6"
    stone, mast = [], []
    def tier(n, hx, hz, y0, y1, c, pitch=7.6, bay=0):
        kids = [bx("mass", -hx, hx, y0, y1, -hz, hz, c)]
        for axis, half, other in (("x", hx, hz), ("z", hz, hx)):
            k = int((2*half-4)/pitch); start = -(k-1)*pitch/2
            for i in range(k):
                u = start+i*pitch
                for s in (-1, 1):
                    if axis == "x": kids.append(bx("strip", u-1.8, u+1.8, y0+2.5, y1-3, s*other-1.4, s*other+1.4, W, mode="sub"))
                    else: kids.append(bx("strip", s*other-1.4, s*other+1.4, y0+2.5, y1-3, u-1.8, u+1.8, W, mode="sub"))
        if bay:
            kids += [bx("recess", -bay, bay, y0, y1+1, s*hz-4, s*hz+4, "#a99c88", mode="sub") for s in (-1, 1)]
            kids += [bx("inner_strip", x-1.7, x+1.7, y0+2, y1-2, s*(hz-4)-1.3, s*(hz-4)+1.3, W, mode="sub") for s in (-1, 1) for x in (-bay+4, 0, bay-4)]
        stone.append(grp(n, kids))
        stone.append(bx(n+"_coping", -hx-.8, hx+.8, y1-.5, y1+2, -hz-.8, hz+.8, CR) if not bay else grp(n+"_coping", [bx("c", -hx-.8, hx+.8, y1-.5, y1+2, -hz-.8, hz+.8, CR)]+[bx("r", -bay, bay, y1-1, y1+3, s*hz-4, s*hz+4, CR, mode="sub") for s in (-1, 1)]))
    tier("base", 64.5, 28.5, 0, 22, S2)
    for y in (6.5, 13, 19): stone.append(bx("band", -65, 65, y, y+1.4, -29, 29, CR))
    stone.append(bx("portal", -9, 9, 0, 17, 27, 30.5, CR)); stone.append(grp("doorway", [bx("leaf", -6, 6, 0, 13, 29.5, 31.2, W)]))
    tier("lower", 52, 27, 22, 80, S1)
    for s in (-1, 1):
        stone.append(grp(f"wing{s}", [bx("w", s*40-12, s*40+12, 79, 104, -23, 23, S2)]+[bx("v", s*40+dx-1.7, s*40+dx+1.7, 82, 100, z-1.3, z+1.3, W, mode="sub") for dx in (-7.6, 0, 7.6) for z in (-23, 23)]+[bx("e", s*52-1.3, s*52+1.3, 82, 100, dz-1.7, dz+1.7, W, mode="sub") for dz in (-15.2, -7.6, 0, 7.6, 15.2)]))
    tier("middle", 39, 24, 80, 122, S1, bay=13)
    tier("shaft", 31, 22, 122, 268, S1, bay=13)
    tier("upper", 27, 19.5, 268, 300, S2, bay=11)
    tier("crown", 22, 16, 300, 320, S1)
    tier("deck", 16, 12.5, 320, 332, CR, pitch=6.5)
    mast += [bx("foot", -10, 10, 332, 344, -10, 10, M), bx("neck", -7, 7, 343, 374, -7, 7, "#8e99a3")]
    for s in (-1, 1):
        mast += [poly(f"fin{s}", [(s*6, 334), (s*13.5, 334), (s*7, 372), (s*6, 372)][::s], -2, 2, M), turn("fin_z", [poly("f", [(6, 334), (13.5, 334), (7, 372), (6, 372)], -2, 2, M)], 0, 0, 0, -90*s)]
    mast += [bx("glaze", x-1.3, x+1.3, 346, 371, -7.6, 7.6, W) for x in (-3, 3)]
    mast += [lathe("dome", [0, 373, 0], [[9, 0], [8.8, 4], [7, 9], [4.4, 13], [3.2, 18]], M), cyl("ring", [0, 374, 0], 9.8, 3, CR),
             lathe("antenna", [0, 390, 0], [[3.2, 0], [2.6, 18], [2.4, 19], [2.3, 36], [1.8, 37], [1.6, 53]], "#868d94"), cyl("collar", [0, 408, 0], 3.8, 2.5, M), cyl("collar2", [0, 426, 0], 3.0, 2.5, M)]
    return "Empire State Building 443 m: five-storey base, stepped setbacks, limestone shaft with window strips and recessed centre, mooring mast and antenna", [
        layer("Stone", "stone", stone, hollow=True), layer("Aluminium", "aluminium", mast, hollow=True)], {"setting": ["town"], "is": "empire_state_building"}


# ------------------------------------------------------------------------------------------------ miniatures
def plate(side, top, c, earth=None):
    h = side/2
    out = [bx("plate", -h, h, 0, top, -h, h, c, round=.006)]
    if earth: out = [bx("earth", -h, h, 0, top-.025, -h, h, earth, round=.006), bx("turf", -h, h, top-.028, top, -h, h, c, round=.006)]
    return out


def leaf_tree(x, z, y, s, c, c2, r):
    """Small solid broadleaf tree about 1.4 s high."""
    trunk = lathe("trunk", [x, y-.005, z], [[.13*s, 0], [.08*s, .15*s], [.07*s, .7*s]], "#7a5638")
    balls = [ball("c0", P(x, y+.92*s, z), .72*s, c)]
    for i in range(5):
        a = i*math.tau/5+r.random(); balls.append(ball(f"c{i+1}", P(x+.25*s*math.cos(a), y+s*(.78+.3*(i % 2)), z+.25*s*math.sin(a)), r.uniform(.42, .52)*s, c2 if i % 2 else c, blend=.04*s))
    balls.append(ball("top", P(x, y+1.22*s, z), .45*s, c2, blend=.04*s))
    return [trunk], [grp("crown", balls)]


def fir(x, z, y, s, c):
    """Small solid conifer s high: one turned outline with four tiers of boughs."""
    pr = [(.03, 0), (.04, .17), (.30, .18), (.13, .36), (.24, .38), (.09, .56), (.18, .58), (.06, .76), (.12, .78), (.008, 1.0)]
    return [cyl("trunk", [x, y+s*.09, z], .05*s, .2*s, "#6e4b30")], [lathe("fir", [x, y-.002, z], [[P(a*s)[0], P(b*s)[0]] for a, b in pr], c)]


@piece("miniature_city")
def miniature_city():
    # model city on a 2 m plate: towers, low brick blocks, streets, a few cars
    r = random.Random(8); base, roads, walls_, glass, brick, roofs, cars = plate(2.0, .08, "#8d8f91"), [], [], [], [], [], []
    for u in (-.56, -.14, .28, .70):
        roads += [bx("road_x", -.985, .985, .078, .084, u-.05, u+.05, "#585c61"), bx("road_z", u-.05, u+.05, .078, .085, -.985, .985, "#585c61")]
    def block(x, z, w, h, c, win, into, floor=.07, y=.078, piers=True):
        into.append(bx("core", x-w/2+.012, x+w/2-.012, y, y+h, z-w/2+.012, z+w/2-.012, win))
        k = max(2, int(h/floor))
        for i in range(k+1):
            yy = y+i*(h-.022)/k; into.append(bx("floor", x-w/2, x+w/2, yy, yy+.024, z-w/2, z+w/2, c))
        if piers:
            for dx in (-1, 1):
                for dz in (-1, 1): into.append(bx("corner", x+dx*(w/2-.014)-.016, x+dx*(w/2-.014)+.016, y, y+h, z+dz*(w/2-.014)-.016, z+dz*(w/2-.014)+.016, c))
            into += [bx("mid", x-.011, x+.011, y, y+h, z-w/2+.002, z+w/2-.002, c), bx("mid2", x-w/2+.002, x+w/2-.002, y, y+h, z-.011, z+.011, c)]
    def cap(x, z, w, y):
        roofs.append(bx("cap", x-w*.3, x+w*.12, y-.004, y+.035, z-w*.25, z+w*.2, "#b9bcbf"))
        roofs.append(cyl("vent", [x+w*.27, y+.012, z+w*.2], .022, .03, "#9ea2a6"))
    # glass tower with a spire
    block(-.35, -.35, .27, .80, "#aebccb", "#506a86", glass); block(-.35, -.35, .20, .12, "#aebccb", "#506a86", glass, y=.878, floor=.05); cap(-.35, -.35, .14, .998)
    glass.append(rod("spire", [-.35, .99, -.35], [-.35, 1.22, -.35], .011, "#d5d9dd"))
    # setback tower
    block(-.77, -.14 - .21, .26, .42, "#d3c3a6", "#6c6154", walls_); block(-.77, -.35, .19, .24, "#d3c3a6", "#6c6154", walls_, y=.498); block(-.77, -.35, .12, .13, "#d3c3a6", "#6c6154", walls_, y=.736, floor=.04)
    walls_ += [lathe("crown", [-.77, .862, -.35], [[.05, 0], [.03, .05], [.011, .09]], "#c2b394"), rod("needle", [-.77, .93, -.35], [-.77, 1.08, -.35], .011, "#c9ccd0")]
    for x, z, w, h, c, wn, into in ((.07, -.35, .24, .60, "#c3ccd4", "#5a6f85", glass), (.49, -.35, .24, .48, "#bdc6ce", "#4f6580", glass), (-.35, -.77, .24, .52, "#c9ced3", "#66788a", glass),
                                    (.07, -.77, .22, .34, "#d8d0bf", "#605a52", walls_), (.84, -.35, .2, .26, "#b5654c", "#4a3f3a", brick), (-.77, -.77, .22, .24, "#d8d0bf", "#605a52", walls_),
                                    (.49, -.77, .2, .28, "#cfc6b4", "#5e574f", walls_), (-.77, .07, .24, .2, "#b06049", "#46393a", brick), (-.35, .07, .22, .36, "#d8cdb6", "#5f574d", walls_),
                                    (.07, .07, .22, .22, "#c8b8a0", "#5c5248", walls_), (.49, .07, .24, .34, "#c4735a", "#48403c", brick), (.84, .07, .2, .17, "#a9b7a4", "#47524a", walls_),
                                    (-.77, .49, .24, .13, "#c77d55", "#45383a", brick), (-.35, .49, .24, .18, "#d9cfbb", "#5a534a", walls_), (.07, .49, .24, .12, "#b5654c", "#46393a", brick), (.84, -.77, .2, .16, "#b5654c", "#4a3f3a", brick)):
        block(x, z, w, h, c, wn, into, piers=h > .2); cap(x, z, w, .078+h)
    for x, z, c, along in ((.3, .52, "#c2483a", "z"), (.26, .74, "#e2b43c", "x"), (-.45, .28, "#3f79b0", "x"), (.72, .42, "#e8e6e0", "z"), (-.58, .80, "#55905c", "z"), (.55, .72, "#d9d6cf", "x")):
        w, d = (.11, .06) if along == "x" else (.06, .11)
        cars += [bx("car", x-w/2, x+w/2, .09, .12, z-d/2, z+d/2, c, round=.012), bx("cab", x-w*.28, x+w*.28, .115, .145, z-d*.28, z+d*.28, "#40505c", round=.012),
                 bx("tyres", x-w/2+.01, x+w/2-.01, .08, .096, z-d/2+.006, z+d/2-.006, "#26282a")]
    for x, z in ((.49, .49), (.8, .55), (.55, .86), (.86, .86), (-.02, .86), (-.3, .84)):
        t, c = leaf_tree(x, z, .078, .1, "#5d8a43", "#6e9a4c", r); roofs += t+c
    return "Model city on a 2 m plate: glass towers, a setback tower with needle, brick blocks, streets and cars", [
        layer("Stone_base", "stone", base), layer("Gravel_roads", "gravel", roads), layer("Concrete", "concrete", walls_), layer("Glass", "plastic", glass), layer("Brick", "brick", brick),
        layer("Concrete_roofs", "concrete", roofs), layer("Plastic_cars", "plastic", cars)], {"mount": "surface", "is": "miniature_city"}


def house(L, x, z, ry, w, d, h, rh, wall, roof, y, along="x", dorm=0, floors=2):
    """Small model house: walls with sunk windows and a door on its front (+z), gable roof. along: the ridge. L: dict of lists."""
    W = "#4b5560"
    body = [bx("walls", -w/2, w/2, 0, h, -d/2, d/2, wall, round=.004)]
    if along == "z": body.append(tri("gable", w/2, h-.002, h+rh, -d/2, d/2, wall))
    for f in range(floors):
        yy = .035+f*(h-.02)/floors
        n = max(2, int(w/.1))
        for i in range(n):
            u = -w/2+(i+.5)*w/n
            for s in (-1, 1):
                if not (f == 0 and s == 1 and i == 0): body.append(bx("win", u-.022, u+.022, yy, yy+.065, s*d/2-.012, s*d/2+.012, W, mode="sub"))
        for s in (-1, 1):
            for v in ((-d*.22, d*.22) if d > .22 else (0,)):
                body.append(bx("win_side", s*w/2-.012, s*w/2+.012, yy, yy+.065, v-.022, v+.022, W, mode="sub"))
    u = -w/2+.5*w/max(2, int(w/.1))
    body.append(bx("door_hole", u-.028, u+.028, -.01, .095, d/2-.012, d/2+.02, "#6b4630", mode="sub"))
    if along == "x": body.append(turn("gable", [tri("t", d/2, h-.002, h+rh, -w/2, w/2, wall)], 0, 0, 0, 90))
    L["walls"].append(turn("house", body, x, y, z, ry))
    L["wood"].append(turn("door", [bx("leaf", u-.027, u+.027, 0, .093, d/2-.016, d/2-.006, "#7a5034")], x, y, z, ry))
    half, long = (d/2, w) if along == "x" else (w/2, d)
    t = .022; k = rh/half
    cover = [slab("left", (-half-.025, h-.025*k), (0, h+rh), t, -long/2-.02, long/2+.02, roof), slab("right", (0, h+rh), (half+.025, h-.025*k), t, -long/2-.02, long/2+.02, roof),
             rod("ridge", [0, h+rh+t*.8, -long/2-.022], [0, h+rh+t*.8, long/2+.022], .014, "#8f4a36")]
    chim = [bx("chimney", -half*.55-.022, -half*.55+.022, h+rh*.2, h+rh+.07, -long*.3-.022, -long*.3+.022, "#a96a50"), bx("pot", -half*.55-.027, -half*.55+.027, h+rh+.062, h+rh+.084, -long*.3-.027, -long*.3+.027, "#8d8378")]
    extra = []
    if dorm:
        for i in range(dorm):
            v = -long*.18+i*long*.36 if dorm > 1 else long*.1
            L["walls"].append(turn("dormer", [turn("d", [bx("box", .0, half*.62, h+rh*.45, h+rh*.82, v-.035, v+.035, wall), bx("pane", half*.62-.012, half*.62+.012, h+rh*.52, h+rh*.75, v-.02, v+.02, W, mode="sub"),
                                                       bx("lid", -.01, half*.66, h+rh*.82, h+rh*.92, v-.045, v+.045, roof)], 0, 0, 0)], x, y, z, ry+(90 if along == "x" else 0)+(180 if along == "x" else 0)))
    L["roof"].append(turn("roof", cover, x, y, z, ry+(90 if along == "x" else 0)))
    L["brick"].append(turn("chim", chim, x, y, z, ry+(90 if along == "x" else 0)))


@piece("village_houses")
def village_houses():
    # model village on a 2 m plate: seven houses and a church tower round a cobbled square
    r = random.Random(5); L = dict(walls=[], roof=[], wood=[], brick=[]); Y = .08
    base = plate(2.0, Y, "#a49d92")
    square = [lathe("square", [0, .075, .05], [[.34, 0], [.34, .012]], "#8a8580")]
    C = ("#e9d6ac", "#e3c795", "#efe0bd", "#d9b98a"); R1, R2 = "#a9533c", "#96483a"
    house(L, -.66, .22, 90, .46, .30, .34, .17, C[0], R1, Y, "x", 2)
    house(L, -.30, .66, 0, .40, .32, .24, .19, C[1], R2, Y, "z", 0)
    house(L, .34, .66, 0, .44, .32, .26, .18, C[2], R1, Y, "x", 2)
    house(L, .68, .14, -90, .44, .30, .34, .18, C[1], R2, Y, "z")
    house(L, .55, -.46, -45, .46, .32, .36, .18, C[0], R1, Y, "x", 2)
    house(L, -.58, -.46, 45, .44, .30, .34, .18, C[2], R2, Y, "z")
    house(L, -.04, -.66, 0, .48, .30, .36, .17, C[3], R1, Y, "x", 2)
    tx, tz = .26, -.40
    tower = [bx("shaft", -.11, .11, 0, .74, -.11, .11, "#e2cfa8"), *[bx("arch", u-.022, u+.022, .57, .67, -.13, .13, DARK, mode="sub") for u in (-.042, .042)],
             *[bx("arch_side", -.13, .13, .57, .67, u-.022, u+.022, DARK, mode="sub") for u in (-.042, .042)], cyl("clock_hole", [0, .47, .11], .04, .03, "#f3eee2", axis="z", mode="sub")]
    L["walls"].append(turn("tower", tower+[bx("cornice", -.125, .125, .73, .76, -.125, .125, "#cdbb98"), bx("band", -.118, .118, .53, .55, -.118, .118, "#cdbb98")], tx, Y, tz))
    L["walls"].append(cyl("clock", [tx, Y+.47, tz+.1], .036, .018, "#f3eee2", axis="z"))
    L["roof"].append(pyramid_shape(tx, tz, .135, Y+.755, Y+1.07, "#5d636d"))
    L["brick"].append(rod("finial", [tx, Y+1.04, tz], [tx, Y+1.16, tz], .011, "#c9a24a"))
    well = [shell("well", [[.07, 0], [.07, .07]], .018, "#9b948a", at=(-.02, Y, .12))]
    well += [rod("post", [-.02+s*.06, Y, .12], [-.02+s*.06, Y+.17, .12], .011, "#7a5638") for s in (-1, 1)]
    well.append(turn("well_roof", [slab("a", (-.085, .165), (0, .22), .016, -.06, .06, "#a9533c"), slab("b", (0, .22), (.085, .165), .016, -.06, .06, "#a9533c")], -.02, Y, .12))
    green = []
    for x, z, s in ((-.86, .82, .2), (.86, .84, .17), (.88, -.78, .2), (-.87, -.82, .16), (.85, .55, .12), (-.86, -.1, .13)):
        t, c = leaf_tree(x, z, Y, s, "#5d8a43", "#6e9a4c", r); L["wood"] += t; green += c
    return "Model village on a 2 m plate: seven gabled houses with windows and chimneys round a square with a well and a church tower", [
        layer("Stone_base", "stone", base+square+well), layer("Plaster", "plaster", L["walls"]), layer("Terracotta_roofs", "terracotta", L["roof"]), layer("Brick", "brick", L["brick"]),
        layer("Wood", "lumber", L["wood"]), layer("Leaf", "leaf", green)], {"mount": "surface", "is": "village_houses"}


def pyramid_shape(x, z, a, y0, y1, c):
    return box("spire", P(x, (y0+y1)/2, z), P(2*a, y1-y0, 2*a), c, cone=.93)


@piece("park_with_trees")
def park_with_trees():
    # model park on a 2 m plate: four lawns, crossing paths, round square with a dry fountain, benches, lamps, trees
    r = random.Random(9); Y = .1; PATH = "#cfc3a6"
    base = [bx("plate", -1, 1, 0, Y-.012, -1, 1, PATH, round=.008), bx("edge", -1, 1, Y-.02, Y, -1, 1, "#ddd5c0", round=.006), bx("well", -.955, .955, Y-.012, Y+.1, -.955, .955, PATH, mode="sub")]
    lawns = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            lawns.append(grp("lawn", [bx("turf", min(sx*.11, sx*.93), max(sx*.11, sx*.93), Y-.02, Y+.012, min(sz*.11, sz*.93), max(sz*.11, sz*.93), "#749a46", round=.012),
                                      cyl("round_off", [0, Y, 0], .34, .2, PATH, mode="sub")]))
    stone = [shell("basin", [[.15, 0], [.17, .03], [.17, .075]], .028, "#b9b3a6", at=(0, Y-.014, 0), floor=.02),
             lathe("stem", [0, Y-.01, 0], [[.045, 0], [.025, .03], [.022, .12]], "#c4beb0"), lathe("bowl", [0, Y+.105, 0], [[.02, 0], [.075, .02], [.08, .04]], "#c4beb0"),
             lathe("tip", [0, Y+.14, 0], [[.018, 0], [.024, .025], [.011, .06]], "#c4beb0")]
    wood, iron, green, flowers = [], [], [], []
    for k, (x, z, ry) in enumerate(((-.135, .55, 90), (.135, -.55, -90), (.55, .135, 180), (-.55, -.135, 0))):
        wood.append(turn(f"bench{k}", [bx("seat", -.1, .1, .045, .068, -.028, .032, "#9a6a40"), bx("back", -.1, .1, .08, .135, -.044, -.022, "#9a6a40")], x, Y-.012, z, ry))
        iron.append(turn(f"legs{k}", [bx("leg", s*.075-.011, s*.075+.011, 0, .05, -.03, .03, "#3f4245") for s in (-1, 1)]+[bx("stay", s*.075-.011, s*.075+.011, .04, .12, -.044, -.022, "#3f4245") for s in (-1, 1)], x, Y-.012, z, ry))
    for x, z in ((.135, .4), (-.135, -.4), (.4, -.135), (-.4, .135)):
        iron += [rod("post", [x, Y-.02, z], [x, Y+.24, z], .011, "#3f4245"), ball("lamp", [x, Y+.255, z], .048, "#e8dcae")]
    for x, z, s in ((-.68, -.66, .36), (-.30, -.72, .27), (.66, -.68, .38), (.34, -.40, .24), (-.72, .10, .25), (.72, -.16, .28), (-.64, .66, .34), (.62, .60, .40), (.34, .76, .24), (-.32, .38, .20), (-.38, -.38, .22), (.78, .24, .2)):
        t, c = leaf_tree(x, z, Y+.008, s, "#4f7f38", "#659440", r); wood += t; green += c
    for i in range(28):
        x, z = r.choice((-1, 1))*r.uniform(.2, .86), r.choice((-1, 1))*r.uniform(.2, .86)
        green.append(ball(f"shrub{i}", [x, Y+.012, z], [.07, .05, .07], "#5c8a3c")) if i % 2 else flowers.append(ball(f"flower{i}", [x, Y+.015, z], [.05, .035, .05], ("#d9707a", "#e8c34e", "#efe9da")[i % 3]))
    return "Model park on a 2 m plate: four lawns, paths, a round fountain basin, benches, lamps and trees", [
        layer("Stone_base", "stone", base), layer("Stone", "stone", stone), layer("Grass", "grass", lawns), layer("Wood", "lumber", wood), layer("Iron", "iron", iron), layer("Leaf", "leaf", green), layer("Flower", "flower", flowers)], {"mount": "surface", "is": "park_with_trees"}


@piece("forest_patch")
def forest_patch():
    # model forest on a 2 m square of earth and turf: tall firs, round broadleaves, rocks, a log
    r = random.Random(12); Y = .17
    soil = plate(2.0, Y, "#66853f", "#7d583c")
    for s in (-1, 1):   # stones in the cut earth
        for i in range(6):
            u = -.82+i*.33+r.uniform(-.06, .06)
            soil += [ball("pebble", P(u, r.uniform(.04, .1), s*.992), [r.uniform(.07, .12), .05, .03], "#9a8a76"), ball("pebble", P(s*.992, r.uniform(.04, .1), u), [.03, .05, r.uniform(.07, .12)], "#9a8a76")]
    wood, firs, leaves = [], [], []
    spots = []
    while len(spots) < 30:
        x, z = r.uniform(-.82, .82), r.uniform(-.82, .82)
        if all(math.hypot(x-a, z-b) > .26 for a, b in spots): spots.append((x, z))
        elif r.random() < .002: break
    for i, (x, z) in enumerate(spots):
        back = .5-z*.4
        if i % 5 in (1, 3): t, c = leaf_tree(x, z, Y, (.30+.18*back)*r.uniform(.85, 1.15), "#5c8c35", "#749e3e", r); leaves += c
        else: t, c = fir(x, z, Y, (.42+.34*back)*r.uniform(.8, 1.2), ("#2f5a3a", "#3a6840", "#335f34")[i % 3]); firs += c
        wood += t
    rocks, shrubs = [], []
    for i in range(14):
        x, z = r.uniform(-.92, .92), r.uniform(-.92, .92)
        if i % 2: rocks.append(box("rock", P(x, Y+.012, z), [r.uniform(.06, .12), .06, .08], "#8f8c84", round=.3, rotate=[10, r.uniform(0, 90), 8]))
        else: shrubs.append(ball("bush", P(x, Y+.015, z), [.1, .07, .1], "#4f7a32"))
    wood += [rod("log", [-.2, Y+.03, .9], [.18, Y+.03, .82], .035, "#80573a"), cyl("stump", [.55, Y+.025, .88], .045, .06, "#80573a")]
    return "Model forest on a 2 m block of earth: firs and broadleaf trees, rocks, bushes and a fallen log", [
        layer("Soil", "soil", soil), layer("Log", "log", wood), layer("Leaf_fir", "leaf", stacked(firs, .7)), layer("Leaf", "leaf", stacked(leaves, .7)+shrubs), layer("Stone", "stone", rocks)], {"mount": "surface", "is": "forest_patch"}


# ------------------------------------------------------------------------------------------------ globe
# (latitude, longitude, angular radius) in degrees
LAND = {
 "north_america": [(66,-152,8),(64,-140,8),(62,-125,10),(62,-112,10),(60,-98,9),(68,-105,6),(56,-122,8),(52,-108,11),(50,-92,11),(52,-72,9),(56,-64,5),(49,-68,5),(46,-80,8),(45,-95,11),(45,-112,11),(40,-120,6),(40,-102,11),(39,-88,11),(40,-78,7),(33,-83,7),(32,-97,9),(33,-111,8),(27,-81,3.2),(25,-103,6),(22,-100,5),(19,-101,4.5),(17,-93,4),(15,-88,3.5),(12,-85,3),(9,-82,2.2),(8.5,-79,1.8),(27,-112,2.5),(60,-157,5),(56,-160,2.5),(72,-82,5),(66,-72,5),(73,-95,4),(70,-115,6),(79,-82,4),(22,-79,1.8),(19,-71,1.8)],
 "south_america": [(8,-73,5),(6,-62,6),(3,-54,5),(-2,-60,10),(-5,-46,8),(-7,-39,5),(-6,-72,9),(-13,-65,11),(-12,-48,10),(-17,-43,6),(-22,-58,10),(-23,-47,6),(-24,-66,6),(-30,-56,6),(-32,-65,7),(-38,-64,6),(-43,-68,4.5),(-48,-70,3.6),(-52,-71,2.8),(-54,-68,2),(0,-77,4)],
 "africa": [(33,-4,4.5),(30,8,8),(28,22,8),(26,31,6),(20,-10,10),(18,6,12),(17,22,12),(16,32,9),(13,-12,6),(9,-5,7),(9,8,8),(8,22,11),(9,37,7),(9,46,4),(4,32,8),(0,18,9),(-2,30,9),(-4,37,4),(-9,23,10),(-12,35,6),(-17,22,8),(-20,30,7),(-25,21,7),(-30,23,5.5),(-30,28,4),(-20,47,3.2),(-16,48,2.4),(-23,45,2.4)],
 "europe": [(40,-4,4.5),(43,-1,3),(38,-6,2.6),(47,2,5),(51,10,6),(52,22,8),(56,35,10),(50,32,8),(42,13,2.2),(40,16,1.8),(44,11,2.6),(41,22,3),(38,22,2),(46,20,5),(54,-2,2.6),(52,-1,2.2),(57,-4,1.8),(53,-8,2),(62,9,3),(64,14,4),(68,20,4.5),(61,15,4.5),(58,14,2.6),(63,28,5),(66,36,6),(65,-19,2.6),(70,27,3)],
 "asia": [(62,48,11),(60,65,12),(62,85,13),(62,105,13),(62,122,13),(63,140,11),(65,160,9),(66,175,5),(57,158,4),(53,157,2.5),(70,90,7),(72,108,6),(50,55,10),(46,70,11),(47,88,12),(47,105,12),(48,122,10),(45,132,6),(40,112,9),(36,103,11),(33,88,11),(35,75,8),(32,62,8),(33,52,8),(38,42,6),(39,32,4.5),(30,45,6),(25,45,8),(20,48,6),(16,46,4),(23,56,3),(30,70,7),(24,78,7),(19,77,5.5),(13,78,4),(10,77,2.6),(27,90,6),(29,105,11),(31,116,7),(25,112,6),(22,100,6),(17,103,5),(13,101,3.5),(11,107,2.6),(5,102,2),(37,127,2.6),(40,128,2.4),
          (36,138,2.6),(34,133,1.8),(40,141,2),(43,143,2.2),(23.5,121,1.3),(8,81,1.5),(16,121,2),(8,125,2),(1,114,4.5),(0,102,2.4),(-3,104,2.2),(-7,110,1.8),(-7.5,113,1.4),(-2,121,2),(-5,141,3.5),(-4,136,2.6),(-7,146,2.6)],
 "australia": [(-22,118,6),(-28,119,6),(-19,130,6),(-25,133,9),(-31,135,4),(-22,143,8),(-29,146,8),(-36,146,3.5),(-14,133,3),(-14,143,2.4),(-42,147,1.6),(-38,176,1.8),(-42,173,1.8),(-44,170,1.6)],
}
DESERT = [(23,-1,7.5),(23,7,7),(22,15,8),(23,23,7.5),(22,29,6),(24,47,6),(19,50,4),(32,58,5),(42,62,6),(42,88,6),(42,103,6.5),(-24,128,8),(-27,138,5),(-23,121,4),(-22,22,4.5),(34,-112,4),(26,-104,3),(-23,-69,2.6),(-43,-69,2.5),(31,71,3)]
ICE = [(76,-40,9),(70,-38,8),(65,-44,4.5),(81,-45,6),(81,-30,5),(61,-45,2.2),(79,16,2.4),(80,60,2.4),(75,58,2),(76,100,3),(-90,0,20),(-76,0,8),(-74,45,9),(-72,90,10),(-74,135,10),(-76,-170,9),(-74,-110,10),(-70,-64,4),(-66,-62,2.6)]


@piece("earth_globe_planet")
def earth_globe_planet():
    # the Earth as a ball 1 m across, the Atlantic to the front, continents raised a little
    R, LON0 = .5, -30.0
    def patches(n, spots, c, lift):
        kids = []
        for i, (la, lo, rad_) in enumerate(spots):
            d = lo-LON0; p = (R*cs(la)*sn(d), R+R*sn(la), R*cs(la)*cs(d))
            kids.append(ball(f"p{i}", P(*p), round(2*R*math.radians(rad_)*1.06, 4), c, blend=.022))
        return grp(n, kids+[ball("skin", [0, R, 0], 2*(R+lift), c, mode="intersect", blend=.003)])
    sea = [ball("sea", [0, R, 0], 2*R, "#2e6da3")]
    land = [patches(k, v, "#6f9448" if k != "europe" else "#789a4c", .007) for k, v in LAND.items()]
    return "Globe of the Earth 1 m across: raised green continents, tan deserts, white Greenland and Antarctica", [
        layer("Plastic_sea", "plastic", sea, finish="painted"), layer("Plastic_land", "plastic", land, finish="painted"),
        layer("Plastic_desert", "plastic", [patches("desert", DESERT, "#c4ae72", .0085)], finish="painted"), layer("Plastic_ice", "plastic", [patches("ice", ICE, "#eef2f4", .0115)], finish="painted")], {"mount": "ground", "is": "earth_globe_planet"}


# ------------------------------------------------------------------------------------------------ railway tunnel
@piece("railway_tunnel")
def railway_tunnel():
    # single track tunnel as a cut block of hill, 11 x 9 m, brick portals 8.2 m high front and back, track through
    r = random.Random(3); A, SP = 2.5, 3.6
    BR, BR2, MORTAR, ST, ST2, IN = "#9c5541", "#8a4a39", "#c2ab93", "#b7b0a3", "#a39c90", "#4b403a"
    def arch(n, a, z0, z1, c, bottom=-1.0, **k):
        return grp(n, [bx("low", -a, a, bottom, SP, z0, z1, c), cyl("round", [0, SP, (z0+z1)/2], a, z1-z0, c, axis="z")], **k)
    brick, stone = [], []
    for s in (-1, 1):
        z0, z1 = sorted((s*2.5, s*3.4))
        wall = [bx("wall", -4.3, 4.3, 0, 7.5, z0, z1, BR)]
        wall += [bx("joint", -5, 5, y*.9-.06, y*.9+.06, s*3.4-.07, s*3.4+.07, MORTAR, mode="sub") for y in range(1, 9)]
        brick.append(grp("portal", wall+[arch("hole", A+.5, -9, 9, IN, mode="sub")]))
        za, zb = sorted((s*3.2, s*3.62))
        for i in range(13):
            t = math.radians(-90+180*(i+.5)/13)
            stone.append(box("voussoir", P((A+.33)*math.sin(t), SP+(A+.33)*math.cos(t), (za+zb)/2), [.62, .72 if i != 6 else 1.0, zb-za], ST if i % 2 else ST2, rotate=[0, 0, round(-math.degrees(t), 2)], round=.06))
        for x in (-1, 1):
            stone += [bx("jamb", x*(A+.33)-.36, x*(A+.33)+.36, j*.72+.02, (j+1)*.72-.02, za, zb, ST if j % 2 else ST2, round=.06) for j in range(5)]
            brick.append(bx("pilaster", x*3.95-.45, x*3.95+.45, 0, 7.55, *sorted((s*3.0, s*3.7)), BR2))
            stone += [bx("cap", x*3.95-.58, x*3.95+.58, 7.5, 7.9, *sorted((s*2.85, s*3.82)), ST, round=.08), bx("plinth", x*3.95-.55, x*3.95+.55, 0, .6, *sorted((s*3.0, s*3.82)), ST2, round=.08),
                      bx("impost", x*3.95-.55, x*3.95+.55, 3.45, 3.75, *sorted((s*3.0, s*3.8)), ST)]
            for k, h in enumerate((5.4, 3.9, 2.4, 1.0)):   # stepped wing walls
                zz = sorted((s*(3.3+k*.62), s*(3.3+(k+1)*.62)))
                brick.append(bx("wing", x*4.85-.4, x*4.85+.4, 0, h, *zz, BR if k % 2 else BR2))
                stone.append(bx("wing_cap", x*4.85-.52, x*4.85+.52, h-.02, h+.3, zz[0]-.02, zz[1]+.02, ST, round=.07))
        stone += [bx("string", -3.6, 3.6, 6.65, 6.9, *sorted((s*3.2, s*3.6)), ST2, round=.05), bx("coping", -3.6, 3.6, 7.45, 7.8, *sorted((s*2.85, s*3.65)), ST, round=.08)]
    hill = [grp("hill", [bx("core", -4.9, 4.9, 0, 6.9, -2.6, 2.6, "#94604a"), *[bx("joint", -5, 5, y*.9-.06, y*.9+.06, -3, 3, MORTAR, mode="sub") for y in range(1, 8)],
                         bx("fill", -4.7, 4.7, 0, 6.9, -2.6, 2.6, "#94604a"), arch("way", A+.25, -9, 9, IN, mode="sub")])]
    lining = [grp("lining", [arch("out", A+.3, -2.7, 2.7, IN, bottom=0), arch("in", A, -9, 9, IN, mode="sub")])]
    grass = [bx("turf", -4.9, 4.9, 6.85, 7.25, -2.7, 2.7, "#72924a", round=.15)]
    for i in range(38):
        x, z, d = r.uniform(-4.1, 4.1), r.uniform(-1.9, 1.9), r.uniform(.7, 1.6)
        grass.append(ball(f"bush{i}", P(x, 7.2, z), [d, d*r.uniform(.5, .8), d], ("#5f8440", "#6f9448", "#7c9a52")[i % 3], blend=.1))
    bed = [bx("ground", -5.3, 5.3, 0, .1, -5.9, 5.9, "#7d583c"), bx("ballast", -2.2, 2.2, .06, .24, -5.9, 5.9, "#8f8a82", round=.08)]
    for s in (-1, 1):
        for z0, z1 in ((3.3, 5.9), (-5.9, -3.3)): bed.append(bx("verge", *sorted((s*2.15, s*5.3)), .06, .22, z0, z1, "#6f8f44", round=.07))
    ties = [bx("tie", -1.3, 1.3, .2, .36, z-.14, z+.14, "#6b4a33", round=.02) for z in (-5.6+i*.62 for i in range(19))]
    rails = [bx("rail", s*.75-.07, s*.75+.07, .34, .52, -5.9, 5.9, "#7b7672") for s in (-1, 1)]
    return "Railway tunnel: brick portals with stone voussoir arch, pilasters, coping and stepped wing walls at both ends, bushy hill top, track through", [
        layer("Brick", "brick", brick+hill, hollow=True), layer("Stone", "stone", stone), layer("Brick_lining", "brick", lining), layer("Soil", "soil", bed), layer("Oak", "oak", ties), layer("Iron", "iron", rails), layer("Grass", "grass", grass)], {"is": "railway_tunnel", "setting": ["village"]}


# ------------------------------------------------------------------------------------------------ poles
@piece("telephone_pole")
def telephone_pole():
    # wooden pole 10 m: two crossarms with insulators, braces, transformer can, step pegs
    W, W2, IR, PO = "#8a6243", "#7a543a", "#6e7377", "#cfe0dc"
    wood = [lathe("pole", [0, 0, 0], [[.19, 0], [.17, 2], [.13, 9.9], [.11, 10.0]], W)]
    iron, ins = [], []
    for k, (y, h) in enumerate(((9.35, 1.35), (8.35, 1.15))):
        wood.append(bx("arm", -h, h, y-.08, y+.08, .1, .25, W2, round=.01))
        for s in (-1, 1):
            iron.append(rod("brace", [s*.62, y-.05, .2], [s*.07, y-.6, .14], .055, IR))
            for x in (h-.14, h-.55):
                iron.append(rod("pin", [s*x, y+.05, .175], [s*x, y+.2, .175], .05, IR))
                ins.append(lathe("insulator", [s*x, y+.16, .175], [[.075, 0], [.075, .05], [.05, .07], [.065, .12], [.03, .17]], PO))
        iron.append(cyl("bolt", [0, y, .26], .06, .06, IR, axis="z"))
    can = [lathe("can", [.34, 6.3, 0], [[.2, 0], [.24, .04], [.24, .78], [.21, .84], [.08, .9]], "#a7adb1"), cyl("rim", [.34, 7.08, 0], .255, .06, "#90979c"),
           bx("strap", .08, .2, 6.45, 6.57, -.07, .07, IR), bx("strap", .08, .2, 6.95, 7.07, -.07, .07, IR), bx("box", -.36, -.12, 6.6, 6.86, -.1, .12, "#8c9296", round=.04),
           rod("lead", [.34, 7.15, 0], [.34, 7.35, 0], .05, "#cfe0dc"), rod("wire", [.34, 7.3, 0], [.11, 8.3, .12], .03, "#3a3d40")]
    iron += [rod("peg", [0, y, 0], [s*.34, y, 0], .03, IR) for y, s in ((2.8, 1), (3.3, -1), (3.8, 1), (4.3, -1), (4.8, 1), (5.3, -1))]
    iron += [cyl("band", [0, y, 0], r_, .07, IR) for y, r_ in ((6.5, .165), (7.0, .162))]
    return "Telephone pole 10 m: two crossarms with ceramic insulators and braces, transformer can, climbing pegs", [
        layer("Wood", "log", wood), layer("Steel", "steel", iron+can), layer("Ceramic", "ceramic", ins)], {"setting": ["road", "village"], "is": "telephone_pole"}


@piece("radio_mast")
def radio_mast():
    # 25 m lattice mast on four footings, two rings of panel antennas, whip, guy wires to anchors
    ST, PN, CO = "#a9b1b8", "#e4e6e4", "#bdb9b0"
    W = lambda y: 2.3+(.7-2.3)*min(y, 16)/16
    levels = [.35, 3.4, 6.2, 8.8, 11.2, 13.4, 15.2, 16.8, 18.3, 19.8, 21.3]
    st, ant = [], []
    for sx in (-1, 1):
        for sz in (-1, 1):
            st.append(rod("leg", [sx*W(0), .3, sz*W(0)], [sx*W(16), 16, sz*W(16)], .14, ST))
            st.append(rod("leg_top", [sx*.7, 16, sz*.7], [sx*.7, 21.3, sz*.7], .13, ST))
    for i, (a, b) in enumerate(zip(levels, levels[1:])):
        for ang in (0, 90, 180, 270):
            u, v = W(a), W(b); d = (-1)**i
            st.append(turn("face", [rod("chord", [-v, b, v], [v, b, v], .09, ST), rod("diag", [-u*d, a, u], [v*d, b, v], .085, ST), rod("diag2", [u*d, a, u], [-v*d, b, v], .085, ST)], 0, 0, 0, ang))
    conc = [bx("foot", sx*W(0)-.5, sx*W(0)+.5, 0, .4, sz*W(0)-.5, sz*W(0)+.5, CO, round=.08) for sx in (-1, 1) for sz in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            a = (sx*8.6, .3, sz*8.6); st.append(rod("guy", list(a), [sx*.72, 15.2 if sz > 0 else 16.8, sz*.72], .14, "#8b9298"))
            conc.append(bx("anchor", a[0]-.45, a[0]+.45, 0, .4, a[2]-.45, a[2]+.45, CO, round=.08))
    for y, h, rr_ in ((19.4, 2.4, 1.55), (15.9, 1.7, 1.6)):
        for k, ang in enumerate((0, 120, 240)):
            ant.append(turn("panel", [bx("box", -.2, .2, y, y+h, rr_, rr_+.24, PN, round=.08), rod("back", [0, y+.35, rr_], [0, y+.35, .5], .08, ST), rod("back2", [0, y+h-.35, rr_], [0, y+h-.35, .5], .08, ST)], 0, 0, 0, ang))
    st += [bx("deck", -.95, .95, 21.2, 21.4, -.95, .95, ST), rod("whip", [0, 21.3, 0], [0, 25.2, 0], .12, ST), rod("whip2", [.7, 21.3, .7], [.7, 23.4, .7], .09, ST), rod("whip3", [-.7, 21.3, -.7], [-.7, 22.9, -.7], .09, ST)]
    st.append(turn("dish", [lathe("d", [0, 0, 0], [[.2, 0], [.55, .18], [.62, .28]], PN)], 0, 0, 0, 0))
    st[-1] = grp("dish", [lathe("bowl", [0, 0, 0], [[.2, 0], [.55, .16], [.62, .28]], PN)], at=[0, 12.3, 1.05], rotate=[90, 0, 0])
    st.append(rod("dish_arm", [0, 12.3, 1.1], [0, 12.3, .4], .11, ST))
    return "Radio mast 25 m: tapered lattice on concrete footings, two rings of panel antennas, whips, dish, guy wires to anchors", [
        layer("Steel", "steel", st, finish="painted"), layer("Plastic", "plastic", ant), layer("Concrete", "concrete", conc)], {"setting": ["road", "village"], "is": "radio_mast"}


# ------------------------------------------------------------------------------------------------ junkyard
def wreck(n, c, x, y, z, ry, wheels=True, lean=0, open_=False):
    """Car wreck 4.2 x 1.7 x 1.4 m: body with arches, cabin with window holes, lamps, bumpers."""
    body = grp("body", [bx("hull", -2.1, 2.1, .38, .98, -.85, .85, c, round=.14),
                        *([cyl("arch", [u, .34, 0], .43, 2.0, "#3a3532", axis="z", mode="sub") for u in (-1.35, 1.38)] if wheels else [])])
    cab = grp("cabin", [poly("shell", [(-1.15, .95), (.95, .95), (.5, 1.55), (-.75, 1.55)], -.8, .8, c, soft=.06),
                        poly("win_f", [(.18, 1.05), (.8, 1.05), (.47, 1.45), (.18, 1.45)], -1, 1, "#33393d", mode="sub"), poly("win_b", [(-.98, 1.05), (.04, 1.05), (.04, 1.45), (-.7, 1.45)], -1, 1, "#33393d", mode="sub"),
                        bx("screen", -.6, 1.5, 1.05, 1.45, -.66, .66, "#33393d", mode="sub")])
    kids = [body, cab, bx("seat", -.55, -.25, .9, 1.25, -.65, .65, "#5a4a40", round=.08)]
    kids += [bx("bumper", s*2.1-.09, s*2.1+.09, .45, .62, -.82, .82, "#9aa0a3", round=.05) for s in (-1, 1)]
    kids += [cyl("lamp", [2.09, .76, s*.55], .12, .08, "#e3ddc4", axis="x") for s in (-1, 1)]
    if wheels:
        for u in (-1.35, 1.38):
            for s in (-1, 1):
                kids += [cyl("tyre", [u, .36, s*.74], .37, .26, "#2b2d2f", axis="z", round=.3), cyl("hub", [u, .36, s*.88], .17, .06, "#9aa0a3", axis="z")]
    else: kids += [cyl("drum", [u, .55, s*.84], .19, .08, "#3a3532", axis="z") for u in (-1.35, 1.38) for s in (-1, 1)]
    if open_: kids.append(box("bonnet", [1.35, 1.35, 0], [1.2, .08, 1.55], c, rotate=[0, 0, 40], round=.3))
    g = grp(n, kids, at=P(x, y, z)); g["rotate"] = [lean, ry, 0]; return g


@piece("junkyard")
def junkyard():
    # 12 x 10 m corner of a scrapyard: sheet fence at the back and left, car wrecks, tyre stacks, drums, a fridge, scrap
    r = random.Random(7)
    ground = [bx("dirt", -6, 6, 0, .12, -5, 5, "#8a7560", round=.05)]
    fence = []
    for i in range(14):
        x = -5.6+i*.86; h = 2.1+r.uniform(-.15, .35)
        fence.append(bx("sheet", x-.44, x+.44, .1, h, -4.95+(i % 2)*.05, -4.83+(i % 2)*.05, ("#8f969a", "#7d8890", "#97705a", "#a2a7a6")[r.randrange(4)]))
        fence += [bx("rib", x+d-.045, x+d+.045, .1, h-.03, -5.02+(i % 2)*.05, -4.76+(i % 2)*.05, "#777e82") for d in (-.22, .22)]
    for i in range(10):
        z = -4.5+i*.86; h = 1.8+r.uniform(-.2, .3)
        fence.append(bx("side", -5.92, -5.8, .1, h, z-.44, z+.44, ("#8f969a", "#97705a", "#7d8890")[r.randrange(3)]))
        fence += [bx("side_rib", -5.99, -5.73, .1, h-.03, z+d-.045, z+d+.045, "#777e82") for d in (-.22, .22)]
    posts = [rod("post", [-5.82, .1, -4.86], [-5.82, 2.7, -4.86], .11, "#6b5a4a"), rod("post", [6.0-.12, .1, -4.86], [5.88, 2.6, -4.86], .11, "#6b5a4a"), rod("post", [-5.82, .1, 3.7], [-5.82, 2.3, 3.7], .11, "#6b5a4a")]
    cars = [wreck("red", "#b4503e", 2.9, .1, 2.6, -24), wreck("teal", "#5d8a8c", -3.6, .1, 2.2, 66, open_=True), wreck("white", "#c3bcab", -.9, -.26, -1.9, 8, wheels=False),
            wreck("blue", "#53718f", -.7, .74, -2.0, -14, wheels=False, lean=4), wreck("rust", "#96603f", 3.5, -.26, -2.8, 160, wheels=False)]
    tyres = []
    for x, z, n in ((-4.7, -3.5, 4), (5.0, -.2, 3), (4.3, -.9, 1), (.3, 1.0, 1)):
        for i in range(n): tyres.append(torus("tyre", [x+r.uniform(-.08, .08), .23+i*.23, z+r.uniform(-.08, .08)], .28, .13, "#2c2e30"))
    drums = []
    for x, z, c in ((-2.9, -3.9, "#c07a35"), (-2.2, -3.95, "#5e7a4a"), (5.2, 1.0, "#9b4a3a")):
        drums += [cyl("drum", [x, .55, z], .3, .9, c, round=.06), cyl("hoop", [x, .38, z], .325, .07, c), cyl("hoop", [x, .75, z], .325, .07, c)]
    drums.append(cyl("lying", [1.6, .4, .1], .3, .9, "#6d7f8d", axis="x", round=.06))
    fridge = [grp("fridge", [bx("case", -.35, .35, 0, 1.6, -.33, .33, "#d8d5c8", round=.06), bx("gap", -.4, .4, 1.1, 1.14, .29, .4, DARK, mode="sub"), bx("handle", .2, .27, .7, 1.0, .3, .39, "#9aa0a3")], at=[1.5, .08, -3.9], rotate=[0, 12, -6])]
    scrap = []
    for i in range(46):
        x, z = r.choice(((r.uniform(-.6, 2.4), r.uniform(-1.4, .6)), (r.uniform(-1.5, 1.2), r.uniform(2.6, 4.5)), (r.uniform(-5, -2.2), r.uniform(-3, -.6))))
        c = ("#8c6b55", "#7d8488", "#a0654a", "#6c7a86", "#9a948a")[i % 5]
        if i % 3 == 0: scrap.append(rod("pipe", [x-r.uniform(.2, .6), .18, z], [x+r.uniform(.2, .6), r.uniform(.15, .5), z+r.uniform(-.5, .5)], .07, c))
        elif i % 3 == 1: scrap.append(box("plate", P(x, .28, z), [r.uniform(.4, .9), .12, r.uniform(.3, .6)], c, rotate=[r.uniform(-12, 12), r.uniform(0, 180), r.uniform(-12, 12)], round=.1))
        else: scrap.append(box("chunk", P(x, .34, z), [r.uniform(.25, .45)]*3, c, rotate=[r.uniform(-30, 30), r.uniform(0, 90), r.uniform(-30, 30)], round=.3))
    scrap += [torus("wheel_rim", [2.2, .18, -.7], .24, .07, "#9aa0a3"), box("door_panel", [-5.55, .65, -1.2], [.12, 1.2, 1.1], "#5d8a8c", rotate=[0, 0, 12], round=.3)]
    return "Scrapyard corner 12 x 10 m: corrugated fence, car wrecks (two stacked), tyre stacks, oil drums, a dumped fridge and scrap", [
        layer("Soil", "soil", ground), layer("Steel_fence", "iron", fence+posts, hollow=True), layer("Steel_cars", "steel", cars, hollow=True, finish="painted", condition=None), layer("Rubber", "rubber", tyres),
        layer("Steel", "steel", drums+fridge, hollow=True), layer("Iron", "iron", stacked(scrap, 2.5))], {"is": "junkyard", "setting": ["town"]}


# ------------------------------------------------------------------------------------------------ roof
@piece("roof")
def roof():
    # red tiled gable roof for a house, 7.6 m wide, 9 m long, 3.3 m high, open timber trusses in both gables
    T1, T2, TL, TL2 = "#b98d5c", "#a87c4f", "#b8543a", "#a94a34"
    hw, eave, top, L = 3.8, .75, 3.15, 4.5
    k = (top-eave)/hw; deg = math.degrees(math.atan(k))
    wood, tiles = [], []
    for z in (-4.2, 0, 4.2):
        wood += [bx("tie", -hw+.1, hw-.1, eave-.3, eave-.04, z-.11, z+.11, T1, round=.02), bx("king", -.12, .12, eave-.1, top-.1, z-.1, z+.1, T2),
                 rod("strut", [-1.9, eave-.1, z], [-.05, top-1.0, z], .09, T2), rod("strut", [1.9, eave-.1, z], [.05, top-1.0, z], .09, T2),
                 rod("queen", [-1.9, eave-.1, z], [-1.9, eave+1.1, z], .09, T1), rod("queen", [1.9, eave-.1, z], [1.9, eave+1.1, z], .09, T1),
                 slab("rafter", (-hw+.05, eave-.21), (0, top-.2), .22, z-.1, z+.1, T1), slab("rafter", (0, top-.2), (hw-.05, eave-.21), .22, z-.1, z+.1, T1)]
    for s in (-1, 1):
        wood += [bx("plate", s*(hw-.45)-.12, s*(hw-.45)+.12, eave-.48, eave-.25, -L+.1, L-.1, T2, round=.02)]
        wood += [bx("post", s*(hw-.45)-.12, s*(hw-.45)+.12, 0, eave-.4, z-.12, z+.12, T2, round=.02) for z in (-4.2, 0, 4.2)]
        for f in (.35, .7): wood.append(bx("purlin", s*hw*(1-f)-.09, s*hw*(1-f)+.09, eave+(top-eave)*f-.2, eave+(top-eave)*f-.02, -L+.02, L-.02, T2))
    ex = hw+.3; ey = eave-.3*k
    tiles += [slab("deck", (-ex, ey), (0, top), .1, -L, L, "#8c3d2c"), slab("deck", (0, top), (ex, ey), .1, -L, L, "#8c3d2c")]
    run_, n = math.hypot(ex, top-ey), 5; ux, uy = ex/run_, (top-ey)/run_
    for s in (-1, 1):
        nx, ny = s*uy, ux
        for i in range(n):   # courses: each a plank of tiles whose lower edge stands proud
            d = (i+.5)*run_/n
            cx, cy = s*(ex-ux*d), ey+uy*d
            tiles.append(box("course", P(cx+nx*.17, cy+ny*.17, 0), [run_/n+.08, .08, 2*L], TL if i % 2 else TL2, rotate=[0, 0, round(-s*(deg-4), 3)]))
        for j in range(18):
            z = -L+.2+j*(2*L-.4)/17
            for i in range(n):
                d0, d1 = i*run_/n, (i+1)*run_/n+.04
                tiles.append(rod("tile", [s*(ex-ux*d0)+nx*.27, ey+uy*d0+ny*.27, z], [s*(ex-ux*d1)+nx*.2, ey+uy*d1+ny*.2, z], .13, TL if (i+j) % 5 else "#c2644a"))
    for i in range(20):
        z = -L+i*2*L/20
        tiles.append(rod("ridge", [0, top+.32, z+.02], [0, top+.29, z+2*L/20+.02], .17, "#b05038"))
    return "Tiled gable roof 7.6 x 9 m: rows of red pan tiles in courses, ridge tiles, open timber trusses on wall plates and short posts", [
        layer("Wood", "lumber", wood), layer("Terracotta", "terracotta", stacked(tiles, 2.3))], {"is": "roof"}


# ------------------------------------------------------------------------------------------------ trees
@piece("tree_plain")
def tree_plain():
    # broadleaf tree 6 m: straight trunk, round dense crown; leaves the game's oaktwig
    t = Tree(52, "#735338", "#805f42", "#533c2a")
    t.trunk([(0, -.08, 0, .40), (0, .22, 0, .28), (.02, .8, 0, .235), (-.02, 1.55, 0, .22), (0, 2.1, 0, .23)], 5, .12, .7)
    for i, (h, a, o, u, rr_) in enumerate(((1.75, .5, 1.75, 1.5, .16), (1.85, 1.75, 1.55, 1.75, .15), (1.75, 2.9, 1.8, 1.45, .16), (1.85, 4.1, 1.6, 1.7, .15), (1.8, 5.3, 1.7, 1.55, .16), (2.0, 2.3, .4, 2.9, .17))): t.limb(h, a, o, u, rr_, 0, .1)
    M = (0, 3.9, 0)
    for p in sphere(30, (0, 3.95, 0), (2.15, 1.75), -.6): t.spread("oaktwig", "meadow", t.branch(p, .11, end=.04), 1.08, M)
    return done(t, "Broadleaf tree 6 m: flared trunk, limbs forking at 2 m into a round crown; leaves oaktwig")


@piece("orange_tree")
def orange_tree():
    # 3.2 m, oranges among the leaves
    def fr(l, i, o):
        out = []
        for k, j in enumerate((-1, -6) if i % 3 == 0 else (-2,)):
            q = l[j]; side = unit(np.cross(o, UP)) if abs(o[1]) < .95 else V(1, 0, 0)
            c = q[:3]-UP*(q[3]+.055)+o*.02
            out += [ball(f"orange{i}_{k}", P(*c), .13, ("#f08c14", "#f59b22")[(i+k) % 2])]
        return out
    t, f = orchard(47, "oaktwig", "meadow", .55, fr)
    return done(t, "Orange tree 3.2 m: short trunk, limbs forking low, round crown hung with oranges; leaves oaktwig", f)



run(__file__)
