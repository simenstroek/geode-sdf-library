"""Japanese set, batch O (seigaiha wall, river landing steps, harbour light).  python tools/designs/jp_O.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
ST, ST2, ST3, DKST, STL = "#9a9c94", "#8b8e86", "#7d8079", "#5f635f", "#aaaca2"
DKW, AGW, PALE, VERM = "#5b3b28", "#8a6242", "#b58a5c", "#b8432f"
SEAM, THATCH = "#4f534f", "#8d7a48"
JT = dict(mode="seam", blend=.035, chamfer=True)
TILE, TILE2, PAPER, BRONZE, GOLD, IRON, STRAW, MOSS = "#6d7787", "#59626f", "#e6dfcd", "#6f7f5f", "#c39a3c", "#3b3f45", "#d9bf7a", "#6f8a45"


def batter(n, y0, y1, z0, z1, width, c, **k):
    """Cutter for a battered +z face running from (y0, z0) to (y1, z1), overshooting both ends."""
    a = math.atan2(z0-z1, y1-y0); L_ = math.hypot(y1-y0, z0-z1)+.6; T = .6
    return box(n, [0, (y0+y1)/2+math.sin(a)*T/2, (z0+z1)/2+math.cos(a)*T/2], [width, L_, T], c, mode="sub", rotate=[-math.degrees(a), 0, 0], **k)


def wall_seigaiha():
    W = 3.0
    zf = lambda y: .41-.097*y                                   # battered face
    body = [box("core", [0, .72, 0], [W, 1.44, 1.0], ST), batter("batter", 0, 1.44, zf(0), zf(1.44), W+.4, ST, mirror="z")]
    def heads(n, y0, y1, x, m, step): return box(n, [x, (y0+y1)/2, 0], [.006, y1-y0, 1.4], SEAM, repeat=lin(m, 1, 1, step), **JT)
    joints = [box("bed_low", [0, .32, 0], [W+.4, .006, 1.4], SEAM, **JT), box("bed_high", [0, 1.24, 0], [W+.4, .006, 1.4], SEAM, **JT),
              heads("heads_low", .32, .47, .1, 4, .68), heads("heads_top", 1.24, 1.38, -.15, 4, .72)]
    pocket = box("band_slot", [0, .85, .55], [W+.4, .66, .6], SEAM, mode="sub", mirror="z")
    rows = []
    for k in range(4):                                         # step R/2, period 2R: true wave scales
        front = .37-.02*k; z = (front+.22)/2; d = front-.22
        groove = lambda nm, ro, ri: grp(nm, [cyl("o", [0, 0, front], ro, .11, SEAM, axis="z"), cyl("i", [0, 0, front], ri, .3, SEAM, axis="z", mode="sub")], mode="sub")
        scale = grp("scale", [cyl("disc", [0, 0, z], .36, d, (STL, ST)[k % 2], axis="z"), groove("groove_outer", .272, .215), groove("groove_inner", .15, .095)])
        rows.append(grp(f"row{k}", [scale], at=[-.105, .55+.18*k, 0], repeat=lin(4 if k % 2 else 5, 1, 1, .72)))
    band = grp("Seigaiha", rows+[box("band_clip", [0, .85, 0], [W, .66, 1.2], ST, mode="intersect")], mirror="z")
    frame = [box("sill_rail", [0, .5, zf(.5)-.06], [W, .07, .2], STL, round=.1, mirror="z"),
             box("head_rail", [0, 1.205, zf(1.2)-.05], [W, .07, .2], STL, round=.1, mirror="z"),
             box("stile", [-1.45, .85, .29], [.1, .68, .16], STL, round=.1, mirror="z")]
    pilaster = grp("Pilaster", [box("shaft", [0, .85, 0], [.3, 1.12, 1.0], ST2), batter("face", .29, 1.41, zf(.29)+.09, zf(1.41)+.09, .8, ST2, mirror="z"),
                                box("panel", [0, .85, zf(.85)+.09], [.14, .7, .07], ST3, mode="sub", mirror="z"),
                                box("cap_block", [0, 1.56, 0], [.3, .24, .94], STL, round=.2), box("cap_top", [0, 1.71, 0], [.24, .08, .6], ST, round=.4)], at=[1.35, 0, 0])
    tilts = [(-1.22, 12), (-.83, -9), (-.34, 6), (.02, -15), (.47, 10), (.83, -5), (1.24, 14)]
    foot = grp("Foot", [box("mass", [0, .16, 0], [W, .32, 1.1], ST3), batter("face", 0, .32, .52, .44, W+.4, ST3, mirror="z")]
               + [box(f"joint{i}", [x, .16, 0], [.006, .5, 1.5], SEAM, rotate=[0, 0, r], **JT) for i, (x, r) in enumerate(tilts)]
               + [box("chip_a", [-.6, .36, .5], [.4, .14, .14], ST3, mode="sub", rotate=[45, 0, 8]), box("chip_b", [.66, .36, .5], [.5, .14, .14], ST3, mode="sub", rotate=[45, 0, -6])])
    clip = box("cap_clip", [0, 1.75, 0], [W, .6, 1.0], ST2, mode="intersect")
    coping = grp("Coping", [box("bed_course", [0, 1.415, 0], [W, .07, .82], ST2, round=.1),
                            grp("Cap", [cyl("back", [0, 1.04, 0], .57, W, ST2, axis="x"), grp("ribs", [cyl("rib", [0, 1.04, 0], .6, .09, STL, axis="x")], repeat=lin(10, 1, 1, .3)), clip]),
                            cyl("ridge", [0, 1.63, 0], .055, W, STL, axis="x")])
    moss = [grp(f"clump{i}", [ball("a", [x, .012, .53], [w, .05, .12], MOSS), ball("b", [x+w*.3, .07, .506], [w*.35, .15, .035], MOSS, blend=.02), ball("c", [x-w*.25, .045, .515], [w*.25, .1, .035], "#5d7a3a", blend=.02)], mirror="z")
            for i, (x, w) in enumerate([(-1.15, .4), (-.2, .28), (.9, .46)])]
    about = ("Seigaiha terrace wall, 3 m module. Mass: battered ashlar core on a battered rough-fitted foot. Cut: batter planes, joints as seams, a pocket for the wave band on both faces. "
             "Repeats: one scale (disc with two deep ring grooves, three bands) per row; lower rows lap the upper ones; 0.58 m period. Trim: frame rails and stile, pilaster at one end, ribbed stone cap, moss.")
    return about, [L("Stone", [grp("Body", body+joints+[pocket]), band, grp("Frame", frame), foot, pilaster, coping], .92), L("Ground", moss, 1)]


def steps_gangi():
    stone = []
    N, rise, tread, back = 7, .2, .3, -1.55
    z0 = -.75                                                   # front of the top landing
    heads = [(.025, 2, .85), (-.1, 1, 0), (-.1, 2, .9), (.2, 1, 0), (.14, 2, .92), (.02, 1, 0), (-.04, 2, .88)]
    for i in range(N):
        top = 1.4-rise*i; zb = back if i == 0 else z0+tread*(i-1); zn = z0+tread*i; wet = i >= 5
        c = ("#55594f", "#62665c")[i % 2] if wet else (STL, ST)[i % 2]
        x, m, st = heads[i]; wx, wr = ((-.55, 2), (.4, 1.4), (-.15, 2.6), (.6, 1.2), (-.45, 1.8), (.25, 1.5), (-.5, 2.2))[i]
        kids = [box("block", [0, (top-.07)/2, (zb+zn)/2], [2.1, top-.07, zn-zb], "#4c5049" if wet else ST2),
                box("tread", [0, top-.04, (zb+zn+.05)/2], [2.1, .08, zn-zb+.05], c, round=.3),
                cyl("wear", [wx, top+wr-.032, zn-.05], wr, .5, c, axis="z", mode="sub"),
                box("joint", [x, top-.1, (zb+zn)/2], [.008, .24, zn-zb+.3], SEAM, repeat=lin(m, 1, 1, st), **JT)]
        if i == 0:   # fitted-stone quay back
            kids += [box("back_beds", [0, .66, back], [2.2, .006, .2], SEAM, repeat=lin(1, 3, 1, 0, .36), **JT),
                     box("back_heads_a", [.1, .48, back], [.006, .36, .2], SEAM, repeat=lin(3, 2, 1, .66, .72), **JT),
                     box("back_heads_b", [-.2, .84, back], [.006, .36, .2], SEAM, repeat=lin(3, 2, 1, .7, .72), **JT)]
        stone.append(grp(f"step{i}", kids))
    # cheek revetments, stepping down with the flight
    def tier(n, zb, zf_, h):
        d = zf_-zb; zm = (zb+zf_)/2
        return grp(n, [box("mass", [0, (h-.12)/2, zm], [.6, h-.12, d], ST),
                       batter("face", 0, h-.12, zf_, zf_-.1*(h-.12), 1.0, ST),
                       box("bed", [0, .3, zm], [.9, .006, d+.6], SEAM, repeat=lin(1, max(1, int((h-.2)/.34)), 1, 0, .34), **JT),
                       box("head_side", [0, h/2, zm-.18], [.9, h, .006], SEAM, **JT),
                       box("head_end", [.04, h/2, zm], [.006, h, d+.6], SEAM, **JT),
                       box("coping", [0, h-.06, zm-.04], [.6, .14, d+.02], STL, round=.5)])
    stone.append(grp("Cheeks", [grp("cheek", [tier("high", back, -.35, 1.66), tier("middle", -.4, .5, 1.1), tier("low", .45, 1.25, .58)], at=[1.33, 0, 0])], mirror="x"))
    jetty = grp("Jetty_stone", [box("bearer", [.62, .05, 1.62], [.3, .1, .56], ST3, round=.05, mirror="x"),
                                box("slab", [0, .13, 1.63], [1.8, .12, .66], STL, round=.3),
                                box("slab_joint", [.22, .13, 1.63], [.008, .3, .9], SEAM, **JT),
                                cyl("slab_wear", [-.3, 1.075, 1.85], .9, .5, STL, axis="z", mode="sub")])
    foot = box("post_stone", [1.28, .06, 1.5], [.56, .12, .5], ST3, round=.15, mirror="x")
    barn = lambda n, p, **k: grp(n, [ball("shell", [0, 0, 0], .06, "#c9c6b4", repeat=lin(3, 2, 1, .075, .055)), ball("odd", [.15, .03, 0], .045, "#b4b2a2")], at=p, **k)
    stone += [jetty, foot, barn("barnacles_cheek", [1.3, .11, 1.245], mirror="x"), barn("barnacles_step", [-.55, .23, .755])]
    weed = [grp(f"weed{i}", [ball("mat", [0, 0, -.02], [w, .05, .15], MOSS), ball("strand", [-w*.25, -.07, .045], [.09, .17, .05], "#566f38"), ball("strand2", [w*.2, -.05, .045], [.07, .12, .045], MOSS)], at=[x, y, z])
            for i, (x, y, z, w) in enumerate([(.55, .4, .79, .34), (-.3, .2, 1.09, .42), (.62, .2, 1.09, .2)])]
    iron = [grp("Mooring_ring", [box("staple", [-1.025, .93, .2], [.04, .12, .12], IRON, round=.2), ring("ring", -.014, .014, .085, .058, IRON, at=[-.99, .86, .2], rotate=[0, 0, 90])])]
    straw = [ring("wall_loop", -.022, .022, .125, .085, STRAW, at=[-.985, .71, .2], rotate=[0, 0, 90], round=.5)]
    wood, posts = [], ((1.28, 3, -5), (-1.28, -2, 3))
    for i, (px, rx, rz) in enumerate(posts):
        T = dict(at=[px, .08, 1.5], rotate=[rx, 0, rz])
        wood.append(grp(f"post{i}", [cyl("shaft", [0, .57, 0], .17, 1.14, AGW, round=.04),
                                     box("adze_a", [.13, 1.19, 0], [.24, .14, .5], PALE, mode="sub", rotate=[0, 0, -30]),
                                     box("adze_b", [-.14, 1.19, .02], [.24, .14, .5], PALE, mode="sub", rotate=[0, 0, 34]),
                                     box("check", [.03, .95, .17], [.016, .55, .09], DKW, mode="sub")], **T))
        iron.append(grp(f"band{i}", [ring("band", .96, 1.04, .185, .15, IRON)], **T))
        straw.append(grp(f"rope{i}", [grp("turns", [ring("turn", -.033, .033, .215, .16, STRAW, round=.5)], at=[0, .6, 0], repeat=lin(1, 4, 1, 0, .066)),
                                      *[{"name": n, "brush": "cylinder", "from": a, "to": b, "radius": .03, "color": "#c4a866", "round": 1, "blend": 0} for n, a, b in (("loop_l", [-.1, .56, .19], [-.065, .27, .215]), ("loop_r", [.1, .56, .19], [.065, .27, .215]), ("loop_low", [-.065, .27, .215], [.065, .27, .215]))]], **T))
    straw.append({"name": "tail", "brush": "cylinder", "from": [1.12, .6, 1.62], "to": [.88, .22, 1.7], "radius": .032, "color": STRAW, "round": 1, "blend": 0})
    straw.append(grp("Coil", [ring("outer", 0, .06, .19, .13, STRAW, round=.5), ring("inner", 0, .06, .135, .075, "#c4a866", round=.5), ring("top", .045, .1, .165, .105, STRAW, round=.5)], at=[.7, .185, 1.68]))
    basket = grp("basket", [lathe("body", [0, .17, 0], [[.15, -.17], [.21, -.05], [.23, .15]], "#c4a866"), cyl("hollow", [0, .27, 0], .19, .3, DKW, mode="sub"),
                            box("weave", [0, .14, 0], [.014, .3, .6], THATCH, mode="seam", blend=.018, repeat=rad(5, .001)),
                            ring("rim", .29, .34, .245, .19, STRAW, round=.4)])
    straw.append(grp("Baskets", [basket], at=[.22, 1.4, -1.15], repeat=lin(2, 1, 1, .56)))
    about = ("Gangi river landing. Mass: seven solid stone steps between two cheek revetments that step down in three tiers. Cut: off-centre worn dips, joints as seams on every face, fitted quay back, battered cheek faces. "
             "Lower two steps darker and wet with weed and barnacles. Added: jetty slab, two leaning adzed mooring posts with iron bands and rope loops, a mooring ring, baskets.")
    return about, [L("Stone", stone, .92), L("Ground", weed, 1), L("Wood", wood, .85), L("Straw", straw, .9), L("Metal", iron, .45, .8)]


def lighthouse_todai():
    # stone base: battered square, top at H
    H, b, t = 2.6, 1.55, 1.12
    face = lambda y: b+(t-b)*y/H
    four = lambda n, kids, r, **k: grp(n, [grp("side", kids, repeat=rad(4, r))], **k)
    a = math.atan2(b-t, H)
    cut = box("cut", [0, math.sin(a)*.4, math.cos(a)*.4], [4.4, H+1.2, .8], DKST, rotate=[-math.degrees(a), 0, 0])
    base = [box("mass", [0, H/2, 0], [2*b, H, 2*b], ST), four("batter", [cut], face(H/2), at=[0, H/2, 0], mode="sub")]
    base.append(box("beds", [0, 1.34, 0], [4, .008, 4], SEAM, repeat=lin(1, 5, 1, 0, .444), **JT))
    for n, y, x, m, step in [("heads_even", 1.118, .06, 2, .86), ("heads_odd", 1.562, -.02, 3, .7)]:
        base.append(grp(n, [box("fb", [x, y, 0], [.008, .444, 4], SEAM, repeat=lin(m, 3, 1, step, .888)),
                            box("lr", [0, y, -x], [4, .444, .008], SEAM, repeat=lin(1, 3, m, 0, .888, step))], **JT))
    # corner quoins, long and short in turn, standing 35 mm proud of the battered faces
    quoins = []
    for i in range(6):
        ym = .23+.444*i; inner_x, inner_z = [face(ym)-l for l in ((.62, .32) if i % 2 == 0 else (.32, .62))]
        quoins.append(box(f"quoin{i}", [(inner_x+1.8)/2, ym, (inner_z+1.8)/2], [1.8-inner_x, .41, 1.8-inner_z], (STL, ST)[i % 2], mirror="xz"))
    env = grp("envelope", [box("solid", [0, H/2, 0], [2*b+.2, H, 2*b+.2], ST), four("trim", [cut], face(H/2)+.035, at=[0, H/2, 0], mode="sub")], mode="intersect")
    base.append(grp("Quoins", quoins+[env]))
    # loopholes: a proud stone frame, then the hole through frame and wall
    fx = face(1.55)-.05
    base += [box("frame", [fx, 1.55, 0], [.22, .88, .7], STL, round=.08, mirror="x"), box("frame_back", [0, 1.55, -fx], [.7, .88, .22], STL, round=.08),
             box("loophole", [fx+.06, 1.55, 0], [.34, .62, .42], "#2b2624", mode="sub", mirror="x"), box("loophole_back", [0, 1.55, -fx-.06], [.42, .62, .34], "#2b2624", mode="sub")]
    # door recess and frame
    dy, dh = .62, 1.2
    base.append(box("door_cut", [0, dy+dh/2, 1.5], [.82, dh, .78], DKST, mode="sub"))
    stair = [box(f"step{i}", [0, (dy-.155*i)/2, 1.5+.25*i], [1.2-.0*i, dy-.155*i, .27], (STL, ST2)[i % 2], round=.04) for i in range(4)]
    stair += [box("cheek", [.72, .2, 1.85], [.22, .4, .9], ST3, round=.08, mirror="x"),
              box("lintel_stone", [0, dy+dh+.1, face(dy+dh+.1)-.08], [1.24, .2, .26], STL, round=.08)]
    def rock(n, x, z, w, yaw, c):
        return grp(n, [box("block", [0, .4*w, 0], [w, .8*w, w], c),
                       box("top", [.55*w, .85*w, 0], [1.2*w, .6*w, 2*w], c, mode="sub", rotate=[0, 0, -32]),
                       box("side", [0, .82*w, .6*w], [2*w, .55*w, 1.1*w], c, mode="sub", rotate=[28, 0, 0]),
                       box("corner", [.62*w, .4*w, .62*w], [.45*w, 2*w, 1.2*w], c, mode="sub", rotate=[0, 45, 9])], at=[x, 0, z], rotate=[0, yaw, 0])
    stair += [rock("rock_a", 1.45, 1.42, .86, 0, ST3), rock("rock_b", -1.48, 1.44, .7, -90, DKST)]
    cap = [box("cap_low", [0, H+.06, 0], [2*t+.16, .12, 2*t+.16], ST2), box("cap", [0, H+.18, 0], [2*t+.36, .14, 2*t+.36], STL, round=.04)]
    door = [box("leaf", [0, dy+dh/2, 1.16], [.82, dh, .08], AGW),
            box("planks", [0, dy+dh/2, 1.2], [.01, 1.4, .05], DKW, mode="seam", blend=.014, repeat=lin(5, 1, 1, .16)),
            box("batten", [0, dy+dh/2, 1.21], [.78, .08, .04], DKW, repeat=lin(1, 2, 1, 0, .7)),
            box("jamb", [.44, dy+dh/2, face(dy+dh/2)-.06], [.1, dh, .2], DKW, mirror="x")]
    pull = [ring("pull", -.012, .012, .07, .045, IRON, at=[0, 0, 0], rotate=[90, 0, 0])]
    pull = [grp("Pull", pull, at=[.2, dy+.6, 1.24])]
    # gallery deck
    D = H+.25; G = 1.45
    deck = [four("Brackets", [box("arm", [0, D+.02, -.12], [.12, .14, .5], DKW, repeat=lin(3, 1, 1, .8))], G-.2),
            box("deck", [0, D+.14, 0], [2*G, .11, 2*G], AGW),
            box("boards", [0, D+.14, 0], [.008, .3, 4], DKW, mode="seam", blend=.014, repeat=lin(9, 1, 1, .3)),
            four("Fascia", [box("fascia", [0, D+.11, -.04], [2*G+.02, .14, .08], DKW)], G)]
    R0 = D+.19
    rail = [four("Rail", [box("post", [.46, R0+.26, 0], [.08, .54, .08], VERM, repeat=lin(2, 1, 1, .92), mirror="x"),
                          box("top", [0, R0+.5, 0], [2*G-.06, .075, .09], VERM),
                          box("mid", [0, R0+.24, 0], [2*G-.14, .05, .05], VERM)], G-.09),
            grp("Corners", [box("post", [G-.09, R0+.3, G-.09], [.12, .62, .12], VERM, mirror="xz")])]
    knobs = grp("Knobs", [ball("knob", [G-.09, R0+.66, G-.09], .13, GOLD, mirror="xz")])
    # lantern room
    h, Y0, Y1 = .82, R0, R0+1.65
    frame = [grp("Corner_posts", [box("post", [h, (Y0+Y1)/2, h], [.16, Y1-Y0, .16], DKW, mirror="xz")]),
             four("Wall", [box("sill", [0, Y0+.2, 0], [2*h, .4, .09], AGW),
                           box("sill_boards", [0, Y0+.2, .04], [.01, .34, .05], DKW, mode="sub", repeat=lin(7, 1, 1, .22)),
                           box("sill_rail", [0, Y0+.43, .02], [2*h, .08, .13], DKW),
                           box("lintel", [0, Y1-.12, .01], [2*h, .13, .13], DKW),
                           box("lattice_v", [0, Y0+.95, .015], [.035, 1.06, .04], PALE, repeat=lin(7, 1, 1, .2)),
                           box("lattice_h", [0, Y0+.95, .02], [2*h-.14, .03, .04], PALE, repeat=lin(1, 4, 1, 0, .22)),
                           box("mullion", [0, Y0+.95, .02], [.08, 1.06, .07], DKW)], h),
             box("plate", [0, Y1, 0], [2*h+.3, .14, 2*h+.3], DKW),
             box("plate_hollow", [0, Y1, 0], [2*h-.3, .3, 2*h-.3], DKW, mode="sub")]
    frame.append(box("open_bay", [.39, Y0+.965, h], [.7, .995, .4], AGW, mode="sub"))
    GLOWC = "#f2a541"
    glass = [box("paper", [0, Y0+.94, 0], [2*h-.06, 1.16, 2*h-.06], PAPER),
             box("lit_inside", [0, Y0+.95, 0], [2*h-.22, 1.0, 2*h-.22], GLOWC, mode="sub"),
             box("opened_screen", [.39, Y0+.95, h], [.7, 1.0, .3], GLOWC, mode="sub")]
    lx, lz = .39, .5
    lamp = [cyl("foot", [lx, Y0+.47, lz], .17, .06, IRON), cyl("stem", [lx, Y0+.62, lz], .045, .3, IRON),
            lathe("bowl", [lx, Y0+.82, lz], [[.06, -.08], [.2, 0], [.23, .07]], BRONZE)]
    fire = [lathe("flame", [lx, Y0+1.05, lz], [[.1, -.2], [.17, -.07], [.08, .09], [0, .24]], "#ffb52e"),
            lathe("tongue", [lx-.09, Y0+.98, lz+.06], [[.06, -.1], [.075, -.02], [0, .16]], "#f07a22")]
    neck = box("neck", [0, Y1+.2, 0], [2*h-.1, .28, 2*h-.1], DKW)
    brackets = four("Bracket_blocks", [box("bearing", [0, Y1+.12, .03], [.15, .11, .18], AGW, repeat=lin(3, 1, 1, .72)),
                                       box("arm", [0, Y1+.215, .07], [.44, .09, .2], PALE, repeat=lin(3, 1, 1, .72)),
                                       box("cap_block", [0, Y1+.31, .1], [.15, .11, .3], AGW, repeat=lin(3, 1, 1, .72))], h)
    E = Y1+.39; RH = 1.0; A = 1.38
    under = [four("Rafters", [box("rafter", [0, E-.085, -.3], [.07, .08, .62], AGW, repeat=lin(9, 1, 1, .3))], A-.08),
             box("soffit", [0, E-.02, 0], [2*A-.2, .06, 2*A-.2], DKW)]
    roof = hip_roof("Roof", A, A, RH, TILE, TILE2, at=(0, E, 0), pitch=.22, roll=.04, course=.28, ridge=.1) if False else hip_roof("Roof", A, A, RH, TILE, TILE2, at=(0, E, 0), pitch=.23, roll=.04, course=.28)
    Ft = E+RH
    finial = [box("seat", [0, Ft+.02, 0], [.46, .18, .46], BRONZE, round=.08),
              lathe("jewel", [0, Ft+.36, 0], [[.12, -.25], [.08, -.18], [.2, -.06], [.19, .04], [.07, .14], [0, .26]], BRONZE),
              ring("finial_ring", Ft+.12, Ft+.17, .17, .05, GOLD)]
    about = ("Tomyodai. Mass: one battered square of fitted stone, a corbelled cap, a timber gallery, a square lantern room, a pyramid tile roof. "
             "Cut: four batter planes (one cutter turned four times), coursed joints as seams, the door recess, boarded sill grooves. "
             "Repeats: each lantern face, rail side, bracket and rafter row is built once and turned four times. Added: corner quoins, framed loopholes, bracket blocks, a lit lamp behind one opened screen, rock footings, entry stair, oil jar, rope coil, finial.")
    jar = [lathe("jar", [-1.0, .29, 2.12], [[.16, -.29], [.27, -.09], [.28, .05], [.16, .21], [.19, .27]], "#8a5a3c"), cyl("jar_lid", [-1.0, .58, 2.12], .2, .06, DKW, round=.3)]
    coil = [grp("Coil", [ring("outer", 0, .08, .25, .17, STRAW, round=.5), ring("inner", 0, .08, .18, .1, "#c4a866", round=.5), ring("top", .06, .13, .22, .14, STRAW, round=.5)], at=[1.02, 0, 2.15])]
    return about, [L("Stone", base+stair+cap, .92), L("Wood", door+deck+rail+frame+under+[neck, brackets], .85), L("Glass", glass, .3),
                   L("Tile", [roof], .7), L("Metal", pull+[knobs]+finial+lamp, .4, .8), L("Accent", fire, .5), L("Terracotta", jar, .8), L("Straw", coil, .9)]


DIRS = {"wall_seigaiha": "japanese/architecture/walls/wall_seigaiha", "steps_gangi": "japanese/architecture/water/steps_gangi",
        "lighthouse_todai": "japanese/architecture/water/lighthouse_todai"}

if __name__ == "__main__":
    for i in sys.argv[1:] or DIRS:
        d = ROOT/DIRS[i]/"candidates"; d.mkdir(exist_ok=True)
        n = max([int(p.stem[1:]) for p in d.glob("c*.json")] or [0])+1
        about, layers = globals()[i]()
        (d/f"c{n:02}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
        print(i, f"c{n:02}")
