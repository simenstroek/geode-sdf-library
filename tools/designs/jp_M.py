"""Japanese set, batch M (wedded rocks, islet shrine, hill stair).  python tools/designs/jp_M.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
ST, ST2, DKST, STL, MOSS, EARTH = "#9a9c94", "#7d8079", "#5f635f", "#aaaca2", "#6f8a45", "#6b5338"
AGW = "#8a6242"
STRAW, STRAW2, VERM, DKW, PALE, PLASTER, TILE, TILE2, GOLD = "#d9bf7a", "#b09a5e", "#b8432f", "#5b3b28", "#b58a5c", "#e6dfcd", "#6d7787", "#59626f", "#c39a3c"


def plane(n, d, y, yaw, tilt, c):
    """Cuts off everything beyond a plane d out from the y axis (toward yaw, from +z to +x) at height y, leaning back by tilt."""
    a, t, S_ = math.radians(yaw), math.radians(tilt), 9
    nv = (math.cos(t)*math.sin(a), math.sin(t), math.cos(t)*math.cos(a))
    p = (d*math.sin(a), y, d*math.cos(a))
    return box(n, [round(p[i]+nv[i]*S_/2, 4) for i in range(3)], [S_]*3, c, mode="sub", rotate=[90-tilt, yaw, 0])

def facet(n, y0, y1, faces, c, grow=0, top=None, **k):
    """One rock mass: a block whose sides (yaw, distance, tilt) are big planes; top = (tilt_x, tilt_z) slants the top off."""
    R = max(f[1] for f in faces)*1.7; h = y1-y0; ym = (y0+y1)/2
    kids = [box("block", [0, ym, 0], [2*R, h, 2*R], c)]
    kids += [plane(f"face{i}", d+grow, ym, yw, t, c) for i, (yw, d, t) in enumerate(faces)]
    if top: kids.append(box("top", [0, y1+1.5, 0], [9, 3, 9], c, mode="sub", rotate=[top[0], 0, top[1]]))
    return grp(n, kids, **k)

def reach(faces, ang):
    """Distance from the axis to the surface toward ang (degrees), ignoring tilt."""
    return min(d/math.cos(math.radians(ang-y)) for y, d, _ in faces if math.cos(math.radians(ang-y)) > .1)

def under(): return box("ground_cut", [0, -2, 0], [20, 4, 20], DKST, mode="sub")
def cap(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": [round(v, 3) for v in a], "to": [round(v, 3) for v in b], "radius": r, "color": c, "round": 1, "blend": 0, **k}
def reach_y(faces, ang, y, ym):
    """Distance to the surface of a facet() mass toward ang at height y (ym = its mid height)."""
    return min((d-(y-ym)*math.tan(math.radians(t)))/math.cos(math.radians(ang-w)) for w, d, t in faces if math.cos(math.radians(ang-w)) > .2)
def crack(n, yaw, y, d, tilt, roll, L_, c, w=.11):
    """A deep two-part V groove in the face at (yaw, distance d, tilt), running up at roll from vertical."""
    return grp(n, [grp("face", [box("lower", [0, -L_*.22, 0], [w, L_*.6, w], c, rotate=[0, 45, 7]),
                                box("upper", [.03, L_*.25, -.015], [w*.7, L_*.55, w*.7], c, rotate=[0, 45, -19])], at=[0, y, d], rotate=[-tilt, 0, roll])], rotate=[0, yaw, 0], mode="sub")
def ledge(n, yaw, y, d, c): # takes the upper part off one side, leaving a shelf at y
    a = math.radians(yaw)
    return box(n, [round((d+.8)*math.sin(a), 3), y+.6, round((d+.8)*math.cos(a), 3)], [1.6, 1.2, 1.6], c, mode="sub", rotate=[-7, yaw, 5])
def chip(n, yaw, y, d, size, c):
    a = math.radians(yaw)
    return box(n, [round(d*math.sin(a), 3), y, round(d*math.cos(a), 3)], [size]*3, c, mode="sub", rotate=[38, yaw, 41])
def moss(n, at, r, top=(0, 0), h=.14):
    """Paints an irregular moss patch on the upward face at `at`."""
    return grp(n, [S("polygon", "a", [0, 0, 0], [2*r, h, 1.5*r], MOSS, points=7, mode="paint"), S("polygon", "b", [r*.7, 0, r*.3], [1.2*r, h, 1.3*r], MOSS, points=5, mode="paint")],
               at=at, rotate=[top[0], 0, top[1]], mode="paint")
def boulder(n, at, size, turn, c):
    w, h, d = size
    return grp(n, [box("core", [0, h*.4, 0], [w, h, d], c, round=.35),
                   plane("p0", w*.4, h*.5, 70, 28, c), plane("p1", d*.4, h*.5, 200, 20, c), plane("p2", w*.42, h*.55, 310, 38, c)], at=at, rotate=[0, turn, 0])
def rope_loop(n, at, R, r, c):
    """Twisted rope ring lying flat: one tilted lobe repeated round a circle."""
    m = round(2*math.pi*R/(r*1.05))
    return grp(n, [grp("lobes", [ball("lobe", [0, -R, 0], [r*1.5, r*2, r*2.7], c, rotate=[0, 40, 0])], repeat=rad(m, .001, "z"))], at=at, rotate=[90, 0, 0])


def rocks_meoto_iwa():
    bx, sx = -1.1, 1.55
    base = [(8, .92, 10), (70, 1.02, 17), (126, .86, 6), (185, .9, 14), (250, 1.12, 24), (318, .96, 8)]
    peak = [(30, .72, 9), (98, .66, 5), (152, .76, 15), (214, .68, 7), (280, .8, 13), (340, .7, 4)]
    step = [(-5, .62, 6), (65, .66, 3), (150, .7, 10), (232, .72, 16), (300, .6, 8)]
    sm = [(-15, .68, 16), (48, .72, 24), (112, .62, 10), (175, .66, 20), (236, .7, 12), (305, .74, 30)]
    lean, y1, y2 = 8, 2.25, 1.1
    R1 = sum(reach_y(peak, a, y1, 2.4) for a in range(0, 360, 30))/12+.04
    R2 = sum(reach_y(sm, a, y2, .85) for a in range(0, 360, 30))/12+.04
    cx = bx-math.sin(math.radians(lean))*y1
    seat = lambda n, x, y, R, c: ring(n, y-.14, y+.14, 2.2, R-.05, c, at=[x, 0, 0], mode="sub")
    big = grp("Great_rock", [
        grp("Body", [facet("foot", -.1, 2.0, base, ST2, top=(-9, 17), at=[bx, 0, 0]),
                     facet("peak", .8, 4.0, peak, ST2, top=(14, -31), at=[bx, 0, 0], rotate=[0, 0, 0]) ]),
        facet("ledge", -.1, 1.05, step, ST, at=[bx-.62, 0, .66]),
        grp("Cuts", [ledge("shelf", 100, 1.45, .72, ST2), chip("chip0", 40, 1.95, 1.0, .42, ST2), chip("chip1", -60, .85, 1.12, .5, ST2), chip("chip2", 110, 2.9, .72, .3, ST2),
                     crack("crack0", 8, 1.15, .93, 10, -28, 1.9, DKST), crack("crack1", 30, 2.95, .66, 9, 34, 1.3, DKST), crack("crack2", 70, .8, 1.04, 17, 58, 1.1, DKST)], at=[bx, 0, 0], mode="sub"),
        seat("seat", cx, y1, R1, ST2),
        moss("moss0", [bx+.25, 1.95, .05], .5, (-9, 17)), moss("moss1", [bx-.95, 1.05, .75], .3)])
    # lean the peak about its own foot
    pk = big["children"][0]["children"][1]; pk["at"] = [0, 0, 0]
    big["children"][0]["children"][1] = grp("Leaning", [pk], at=[bx, 0, 0], rotate=[0, 0, lean])
    small = grp("Small_rock", [facet("foot", -.1, 1.65, sm, ST, top=(-10, -16)), facet("hump", .2, 1.95, [(w+31, d*.72, t+14) for w, d, t in sm], ST, top=(12, 8), at=[.14, 0, -.06]),
                               grp("Cuts", [ledge("shelf", 20, .62, .62, ST), chip("chip", 75, 1.5, .66, .3, ST), crack("crack", -15, .85, .66, 16, 22, 1.3, ST2)], mode="sub"),
                               seat("seat", 0, y2, R2, ST), moss("moss", [.14, 1.93, -.06], .28, (12, 8))], at=[sx, 0, 0])
    low = lambda n, at, r, h, turn, c: facet(n, -.1, h, [(turn+i*90+(i % 2)*23, r*(1-.18*(i % 3)), 18+12*(i % 2)) for i in range(4)], c, top=(14 if turn % 2 else -12, 17), at=at)
    lows = [low("low_front", [.2, 0, .5], .6, .42, 25, DKST), low("low_left", [-2.15, 0, -.05], .55, .7, 7, DKST), low("low_right", [2.25, 0, .35], .4, .32, 50, DKST),
            low("low_back", [.3, 0, -.45], .72, .6, 63, ST2)]
    stone = [big, small, *lows, under()]

    r = .17
    p = (cx+R1+.02, y1, .1); q = (sx-R2-.02, y2, .1)
    dx, dy = q[0]-p[0], q[1]-p[1]; half = math.hypot(dx, dy)/2+.06; ang = math.degrees(math.atan2(dy, dx)); mid = [(p[0]+q[0])/2, (p[1]+q[1])/2, .1]
    sag = .42; R = half*half/(2*sag)+sag/2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    straw = [rope_loop("Loop_great", [cx, y1, 0], R1, .15, STRAW), rope_loop("Loop_small", [sx, y2, 0], R2, .13, STRAW),
             rope("Shimenawa", half, sag, r, STRAW, at=mid, rotate=[0, 0, ang])]
    for i, u in enumerate((-.62, -.31, 0, .31, .62)):
        lx = u*half; ly = (R-sag)-math.sqrt(R*R-lx*lx); at = [round(mid[0]+lx*ca-ly*sa, 3), round(mid[1]+lx*sa+ly*ca-.02, 3), .1+(.08 if i % 2 else 0)]
        if i % 2:   # paper streamer: three stepped leaves
            straw.append(grp(f"Shide{i}", [box("leaf0", [0, -.22, .06], [.13, .2, .035], PLASTER), box("leaf1", [.07, -.38, .06], [.13, .18, .035], PLASTER),
                                          box("leaf2", [.0, -.53, .06], [.13, .18, .035], PLASTER)], at=at))
        else:
            straw.append(grp(f"Tassel{i}", [lathe("straw", [0, -.45, 0], [[.14, -.3], [.11, 0], [.055, .2], [.065, .36]], STRAW2),
                                            box("strands", [0, -.64, 0], [.022, .3, .4], STRAW, mode="sub", repeat=rad(6, .11)),
                                            cyl("tie", [0, -.24, 0], .09, .06, STRAW, round=.3)], at=at))
    tx, tz, ty = bx-.62, .66, 1.04
    torii = [grp("Torii", [box("plinth", [0, .05, 0], [1.0, .14, .36], DKW, round=.05), cyl("post", [.34, .56, 0], .068, .93, VERM, mirror="x"),
                           box("nuki", [0, .78, 0], [.98, .09, .075], VERM), box("strut", [0, .9, 0], [.09, .18, .06], VERM),
                           box("kasagi", [0, 1.04, 0], [1.18, .1, .135], VERM), box("cap", [0, 1.12, 0], [1.28, .07, .18], DKW)], at=[tx, ty, tz])]
    about = ("Wedded rocks. Mass: tall rock of a broad foot, a leaning peak and a low front ledge; small rock of two humped masses, each side a tilted plane. "
             "Cut: V cracks, shelves, broken corners, a seat for each rope. Moss painted on the flats. Rope: twisted lobes round each rock and a deep-sagging twist "
             "with three straw tassels and two paper streamers. Torii on the ledge.")
    return about, [L("Stone", stone, .9), L("Straw", straw, .9), L("Wood", torii, .7)]


def shrine_islet():
    lo = [(0, 1.85, 9), (55, 2.0, 17), (118, 1.72, 6), (178, 1.92, 13), (240, 2.02, 22), (305, 1.76, 8)]
    mid = [(28, 1.66, 7), (92, 1.52, 12), (148, 1.7, 4), (212, 1.46, 15), (268, 1.72, 6), (332, 1.55, 9)]
    top = [(-8, 1.56, 5), (44, 1.33, 3), (92, 1.5, 7), (150, 1.28, 2), (196, 1.6, 6), (250, 1.42, 4), (312, 1.66, 9)]
    H = 3.0
    masses = [(lo, -.1, 1.15), (mid, .7, 2.25), (top, 1.9, H)]
    surf = lambda a, y: max(reach_y(f, a, y, (y0+y1)/2) for f, y0, y1 in masses if y0-.05 <= y <= y1+.05)
    n, a0, da = 15, -18, 11.5
    A = [a0+i*da for i in range(n)]; Y = [H*(i+1)/n for i in range(n)]
    RM = [surf(a, y-.05)+.08 for a, y in zip(A, Y)]
    pol = lambda a, r, y: [round(r*math.sin(math.radians(a)), 3), round(y, 3), round(r*math.cos(math.radians(a)), 3)]
    # headroom: one cut per three steps, so the rock rises as a wall on the inner side
    cuts = [box(f"walk{j}", pol(A[j*3+1], min(RM[j*3:j*3+3])-.22+.6, Y[j*3]+.7), [2.55*math.radians(da)*3*.92, 1.4, 1.2], DKST, mode="sub", rotate=[0, A[j*3+1], 0]) for j in range(5)]
    steps = [box(f"Step{i}", pol(A[i], RM[i], Y[i]-.12), [[.52, .44, .6, .48][i % 4], .24, .72], [ST, STL, ST][i % 3], round=.22, rotate=[0, A[i]+[3, -4, 0, 5, -2][i % 5], 0]) for i in range(n)]
    rail, prev = [], None
    for i in (1, 4, 7, 10, 13):
        foot = pol(A[i], RM[i]+.26, Y[i]-.14); head = [foot[0], Y[i]+.5, foot[2]]
        rail.append(cap(f"post{i}", foot, head, .045, DKW))
        if prev: rail.append(cap(f"cord{i}", [prev[0], prev[1]-.07, prev[2]], [head[0], head[1]-.07, head[2]], .024, STRAW2))
        prev = head
    rock = grp("Islet", [grp("Masses", [facet("base", -.1, 1.15, lo, ST2, top=(-6, 9)), facet("middle", .7, 2.25, mid, ST, top=(8, -7)), facet("cap", 1.9, H, top, ST2)]),
                         *cuts, crack("crack0", 0, .9, 1.83, 9, 24, 1.7, DKST, .15), crack("crack1", 92, 2.2, 1.5, 7, -33, 1.4, DKST, .13),
                         chip("chip0", 27, 2.95, 1.6, .4, ST2), chip("chip1", -35, 1.1, 2.05, .55, ST2)])
    big = [boulder("rock0", pol(165, 2.0, -.05), [1.3, 1.25, 1.1], 20, ST2), boulder("rock1", pol(218, 2.1, -.05), [1.0, .75, 1.2], 75, DKST),
           boulder("rock2", pol(262, 2.0, -.05), [1.4, 1.45, 1.2], 140, ST), boulder("rock3", pol(52, 2.5, -.05), [.8, .5, .7], 33, DKST)]
    foot = a0-15; fr = RM[0]+.02; tat = pol(foot, fr, 0)
    stone = [rock, *steps, *big, box("landing", pol(foot, fr, .07), [.72, .16, 1.55], ST, round=.15, rotate=[0, foot, 0]),
             box("shrine_base", [.2, H+.09, -.2], [1.5, .22, 1.25], STL, round=.04), under()]
    turf = [facet("Turf", H-.09, H+.05, top, MOSS, grow=.07),
            *[ball(f"hang{i}", pol(a, reach_y(top, a, H, 2.45)+.02, H-.08), [.6, .3, .26], MOSS, rotate=[0, a, 0]) for i, a in enumerate((-30, 20, 100, 205, 292))],
            facet("Ledge_turf", 1.08, 1.2, [(w, d*.96, t) for w, d, t in lo], MOSS, top=(-6, 9))]
    pad = lambda nm, at, r: lathe(nm, at, [[0, -.09], [r*.8, -.08], [r, -.02], [r*.62, .1], [0, .17]], MOSS)
    P = [(-.95, H-.05, .3), (-1.12, H+.45, .34), (-1.4, H+.8, .3), (-1.35, H+1.22, .22)]
    pine = [grp("Trunk", [cap(f"trunk{i}", a, b, .12-.028*i, DKW) for i, (a, b) in enumerate(zip(P, P[1:]))] +
                [cap("limb_a", P[1], (-.85, H+.85, .8), .045, DKW), cap("limb_b", P[2], (-1.75, H+.95, -.05), .045, DKW)]),
            pad("pad0", [-1.35, H+1.33, .22], .46), pad("pad1", [-.85, H+.9, .82], .33), pad("pad2", [-1.8, H+1.0, -.08], .38), pad("pad3", [-1.15, H+1.05, -.3], .3)]
    fy = H+.2; wy = fy+.82
    wood = [grp("Hall", [box("floor", [0, fy+.05, 0], [1.3, .1, 1.02], DKW),
                         box("walls", [0, fy+.45, -.05], [1.04, .72, .76], PLASTER),
                         cyl("post", [.54, fy+.45, .36], .065, .78, VERM, mirror="x"), cyl("post_back", [.54, fy+.45, -.44], .065, .78, VERM, mirror="x"),
                         box("side_rail", [.53, fy+.42, -.04], [.05, .07, .8], VERM, mirror="x", repeat=lin(1, 2, 1, 0, .26, 0)),
                         box("back_rail", [0, fy+.42, -.44], [1.08, .07, .05], VERM, repeat=lin(1, 2, 1, 0, .26, 0)),
                         box("back_stud", [0, fy+.45, -.44], [.06, .72, .04], VERM, repeat=lin(3, 1, 1, .27)),
                         box("doorway", [0, fy+.4, .34], [.58, .6, .1], VERM),
                         box("leaf_line", [0, fy+.4, .39], [.02, .56, .06], DKW, mode="sub"),
                         box("panel", [.14, fy+.4, .39], [.18, .44, .04], DKW, mode="sub", mirror="x"),
                         box("head_beam", [0, wy, -.04], [1.26, .12, .96], VERM),
                         grp("gable", [box("tri", [0, wy+.24, -.04], [1.14, .44, .9], PLASTER),
                                       box("cut_front", [0, wy+.57, .12], [2, .5, 1.6], PLASTER, mode="sub", rotate=[40, 0, 0]),
                                       box("cut_back", [0, wy+.57, -.20], [2, .5, 1.6], PLASTER, mode="sub", rotate=[-40, 0, 0])]),
                         box("rafter", [0, wy+.07, .5], [.06, .07, .22], VERM, repeat=lin(8, 1, 1, .19)),
                         lathe("bell", [0, wy-.19, .5], [[.085, -.1], [.075, 0], [.04, .07], [0, .09]], GOLD), box("bell_cord", [0, wy-.08, .5], [.025, .1, .025], DKW),
                         box("offering_box", [0, fy+.2, .53], [.42, .2, .2], AGW),
                         box("coin_slots", [0, fy+.3, .53], [.34, .06, .028], DKW, mode="sub", repeat=lin(1, 1, 3, 0, 0, .06))], at=[.2, 0, -.2])]
    wood += rail
    wood.append(grp("Torii", [cyl("post", [0, .72, .58], .08, 1.44, VERM, mirror="z"), box("nuki", [0, 1.05, 0], [.09, .12, 1.55], VERM),
                              box("strut", [0, 1.21, 0], [.07, .22, .11], VERM), box("kasagi", [0, 1.37, 0], [.16, .13, 1.78], VERM), box("cap", [0, 1.47, 0], [.22, .09, 1.9], DKW)],
                    at=[tat[0], .12, tat[2]], rotate=[0, foot, 0]))
    tile = [gable_roof("Roof", 1.55, .72, .5, TILE, TILE2, at=(.2, wy+.02, -.24), pitch=.17, roll=.035, course=.2, ridge=.09, t=.055, sag=.05)]
    about = ("Rock islet shrine. Mass: three faceted masses with an irregular flat top, boulders banked at the foot. Cut: a walk let into the rock so it rises inside "
             "the stair, two V cracks, broken corners. Stair: 15 thin slabs with a rope rail. Top: turf hanging over the edge, a leaning pine, a small hall; torii at the landing.")
    return about, [L("Stone", stone, .9), L("Ground", turf+pine[1:], .95), L("Wood", wood+[pine[0]], .7), L("Tile", tile, .6)]


def stairs_ishidan():
    N, rise, turn, run, W = 9, .21, 45, .48, 1.9
    R = N*run/math.radians(turn)
    ox, oz = R-R*(1-math.cos(math.radians(turn)))/2, R*math.sin(math.radians(turn))/2
    def polar(a, dr=0):
        t = math.radians(a)
        return [round(-R+ox+(R+dr)*math.cos(t), 3), round(oz-(R+dr)*math.sin(t), 3)]
    stone, mossy, earth = [], [], []
    for i in range(N):
        a = turn*(i+.5)/N; y = rise*(i+1); x, z = polar(a)
        dep = run+[.16, .26, .1, .2][i % 4]; skew = [2.5, -3, 1, -1.5, 3.5][i % 5]
        stone.append(box(f"Tread{i}", [x, y/2, z], [W+[.04, -.03, .08][i % 3], y, dep], [ST, STL, ST][i % 3], round=.07, rotate=[0, a+skew, 0]))
        stone.append(box(f"joint{i}", [polar(a, [-.38, .22, -.05, .4][i % 4])[0], y, polar(a, [-.38, .22, -.05, .4][i % 4])[1]], [.028, .14, .9], DKST, mode="sub", rotate=[0, a+skew+6, 0]))
        cx, cz = polar(a-1.6, (W/2-.22)*(1 if i % 2 else -1))
        mossy.append(moss(f"moss{i}", [cx, y, cz], .2+.05*(i % 3), h=.07))
    stone += mossy
    def cheek(nm, a, side, top, w, ln, c, k):
        x, z = polar(a, side*(W/2+w/2-.14))
        return grp(nm, [box("block", [0, top/2, 0], [w, top, ln], c, round=.42),
                        box("facet", [-side*w*.5, top+.12, k*ln*.3], [w, .36, ln*1.4], c, mode="sub", rotate=[14*k, 11*k, side*27])], at=[x, 0, z], rotate=[0, a+9*k, 0])
    for side, nm, fs in ((1, "Outer", (.06, .22, .4, .53, .71, .9)), (-1, "Inner", (.09, .27, .39, .57, .76, .91))):
        for i, f in enumerate(fs):
            y = rise*(N*f+1)+[.34, .2, .44, .16, .3, .24][(i+2*(side > 0)) % 6]
            stone.append(cheek(f"{nm}{i}", turn*f, side, round(y, 2), [.66, .5, .76, .46, .6, .54][(i+(side < 0)*3) % 6], [.86, .66, 1.0, .6, .92, .76][(i+(side > 0)) % 6],
                               [ST2, DKST, ST2, ST][(i+(side > 0)*2) % 4], 1 if i % 2 else -1))
        # soft bank: overlapping humps, turf painted over their tops
        humps, paint = [], []
        for i, f in enumerate((.1, .34, .58, .8, .97)):
            h = rise*(N*f+1)*[.95, 1.1, .92, 1.06, .98][(i+(side < 0)) % 5]; x, z = polar(turn*f, side*(W/2+.6+.08*(i % 2)))
            humps.append(ball(f"hump{i}", [x, 0, z], [1.15+.2*(i % 2), 2*h, 1.45], EARTH, blend=.22))
            paint.append(ball(f"turf{i}", [x+side*.06, h, z], [1.25, h*1.15, 1.35], MOSS, mode="paint"))
        earth.append(grp(f"{nm}_bank", humps+paint))
        for i, f in enumerate((.3, .72) if side > 0 else (.14, .55, .88)):
            h = rise*(N*f+1)*.8; x, z = polar(turn*f, side*(W/2+.78))
            earth.append(grp(f"{nm}_grass{i}", [box("blade", [0, .15, 0], [.07, .42, .03], MOSS if i % 2 else "#86a352", cone=.8, rotate=[24, 0, 0], round=.3)], at=[x, h, z], repeat=rad(9, .09)))
    for side, nm in ((1, "Lantern_outer"), (-1, "Lantern_inner")):
        x, z = polar(-3, side*(W/2+.2))
        stone.append(grp(nm, [box("foot", [0, .1, 0], [.6, .2, .6], DKST, round=.12), box("shaft", [0, .53, 0], [.3, .7, .3], STL, round=.08),
                              box("table", [0, .93, 0], [.54, .12, .54], ST, round=.15), box("light_box", [0, 1.17, 0], [.42, .38, .42], STL, round=.04),
                              box("window_fb", [0, 1.18, 0], [.22, .22, .6], "#2b2624", mode="sub"), box("window_side", [0, 1.18, 0], [.6, .22, .22], "#2b2624", mode="sub"),
                              box("cap", [0, 1.48, 0], [.76, .26, .76], ST2, cone=.55, round=.06), ball("knob", [0, 1.66, 0], [.17, .2, .17], ST2)], at=[x, 0, z]))
    x, z = polar(turn)
    stone.append(grp("Back_facing", [box("wall", [0, .98, -.14], [W+.7, 1.96, .36], ST2, round=.05),
                                     box("beds", [0, .98, -.3], [W+1, .035, .16], DKST, mode="sub", repeat=lin(1, 3, 1, 0, .5, 0)),
                                     box("heads_a", [0, .73, -.3], [.035, .5, .16], DKST, mode="sub", repeat=lin(3, 2, 1, .72, 1.0, 0)),
                                     box("heads_b", [.34, 1.23, -.3], [.035, .5, .16], DKST, mode="sub", repeat=lin(3, 2, 1, .66, 1.0, 0))], at=[x, 0, z], rotate=[0, turn, 0]))
    stone.append(under()); earth.append(under())
    about = ("Hill stair curving 45 degrees. Mass: 9 worn treads of differing depth and skew, each with one joint and moss in an inner corner. Cheeks: six rounded "
             "boulders a side, each its own size, bedded in soft turfed banks with grass clumps. Foot: two stone lanterns. Back: coursed stone facing.")
    return about, [L("Stone", stone, .9), L("Ground", earth, .95)]


DIRS = {"rocks_meoto_iwa": "garden", "shrine_islet": "shrine", "stairs_ishidan": "garden"}
for name in sys.argv[1:] or DIRS:
    d = ROOT/"japanese/architecture"/DIRS[name]/name/"candidates"
    about, layers = globals()[name]()
    n = 1+max([int(p.stem[1:]) for p in d.glob("c*.json")], default=0)
    (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(name, f"c{n:02}")
