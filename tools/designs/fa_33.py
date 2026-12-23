"""Fantasy batch FA33: backpack, rope coil, waterskin, bedroll, watering can, hand bell.  python tools/designs/fa_33.py [id ...]"""
import json, math, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/"tools"))
from sdfkit import *
from fantasy_kit import *

STITCH, ROPE_C, ROPE_D, BLANKET, BLANKET_D, TIN, TIN_D = "#c2a477", "#b79a68", "#8a6c42", "#b9ac8c", "#8c8066", "#858b8c", "#5d5a55"
BRASS_D = "#7d612c"

def spline(n, pts, r, c): return {"name": n, "points": [[round(v, 4) for v in p]+[r] for p in pts], "color": c, "blend": 0}

def torus(n, at, R, r, c, axis="z", **k):
    return grp(n, [cyl("o", [0, 0, 0], R+r, 2*r, c, axis=axis, round=1), cyl("i", [0, 0, 0], R-r, 6*r, c, axis=axis, mode="sub")], at=at, **k)

def ering(n, at, ry, rz, t, w, c, keep=None, **k):
    """Flat strap bent to an ellipse in y-z (width w along x, thickness t); keep = intersect boxes."""
    return grp(n, [S("cylinder", "o", [0, 0, 0], [2*ry+t, w, 2*rz+t], c, axis="x", round=.15), S("cylinder", "i", [0, 0, 0], [2*ry-t, w+.05, 2*rz-t], c, axis="x", mode="sub"), *(keep or [])], at=at, **k)

def buckle(n, at, w, h, c=BRASS, **k):
    return grp(n, [box("frame", [0, 0, 0], [w, h, .012], c, round=.6), box("window", [0, 0, 0], [w-.016, h-.016, .05], c, round=.4, mode="sub"),
                   cyl("bar", [0, 0, 0], .005, w-.008, c, axis="x", round=.8), box("pin", [0, -h*.22, .007], [.007, h*.56, .007], c, round=.8)], at=at, **k)


# ---- backpack ----
def body(g, c=LEATHER):
    """The sack, grown by g: a soft upright mass sagging into a fuller belly. Every strap and the flap are cut from grown copies."""
    return [box("sack", [0, .265, -.005], [.30+2*g, .42+2*g, .19+2*g], c, round=.85),
            ball("belly", [0, .112, .004], [.345+2*g, .245+2*g, .232+2*g], c, blend=.08)]

def shell(n, g, clips, c=LEATHER, **k):
    return grp(n, body(g, c)+[box(f"clip{i}", at, size, c, mode="intersect", **q) for i, (at, size, q) in enumerate(clips)], **k)

def pocket_side():
    c = LEATHER
    return grp("side_pockets", [box("bag", [.175, .125, .0], [.095, .19, .15], c, round=.65),
                                grp("lid", [box("lid", [.183, .2, .0], [.11, .085, .168], LEATHER, round=.55),
                                            box("under", [.175, .12, 0], [.2, .12, .3], LEATHER, mode="sub")]),
                                box("tab", [.236, .15, 0], [.012, .09, .024], LEATHER_D, round=.4)], mirror="x")

def backpack_leather():
    sack = body(0) + [
        ball("dent_side", [-.19, .31, .06], [.08, .14, .1], LEATHER, mode="sub", blend=.045),
        ball("dent_side2", [.19, .3, -.05], [.07, .12, .1], LEATHER, mode="sub", blend=.045),
        ball("dent_back", [.02, .1, -.145], [.2, .05, .07], LEATHER, mode="sub", blend=.04),
        box("back_panel", [0, .26, -.11], [.21, .27, .1], LEATHER_D, round=.3, mode="seam", blend=.006),
        pocket_side(),
        grp("front_pocket", [box("bag", [0, .108, .112], [.225, .165, .085], LEATHER, round=.6),
                             box("lid", [0, .178, .118], [.236, .06, .092], LEATHER, round=.55),
                             box("lid_stitch", [0, .18, .14], [.2, .03, .1], STITCH, round=.3, mode="seam", blend=.004)]),
        grp("straps_low", [box("strap", [.068, .115, .153], [.03, .2, .014], LEATHER_D, round=.3),
                           box("riser", [.068, .235, .12], [.03, .1, .02], LEATHER_D, round=.3, rotate=[-30, 0, 0]),
                           box("keeper", [.068, .1, .157], [.042, .018, .014], LEATHER_D, round=.4),
                           box("foot", [.068, .025, .12], [.032, .03, .08], LEATHER_D, round=.4)], mirror="x"),
        ering("shoulder", [.078, .235, -.103], .17, .066, .018, .048, LEATHER_D, [box("back_only", [0, 0, -.1], [.2, .6, .2], LEATHER_D, mode="intersect")], mirror="x"),
        grp("handle", [torus("loop", [0, 0, 0], .043, .012, LEATHER_D), box("upper", [0, .05, 0], [.2, .1, .1], LEATHER_D, mode="intersect")], at=[0, .478, -.045]),
    ]
    flap_clip = ([0, .43, .06], [.29, .29, .26], {"round": .22})
    flap = [grp("flap", body(.014)+[box("region", *flap_clip[:2], LEATHER, mode="intersect", **flap_clip[2]), grp("inside", body(-.004), mode="sub")]),
            shell("hem", .0155, [([0, .43, .06], [.262, .262, .5], {"round": .22})], STITCH, mode="seam", blend=.0045),
            grp("straps", [shell("band", .022, [([.068, .42, .11], [.03, .34, .22], {})], LEATHER_D), grp("hollow", body(.008), mode="sub")], mirror="x")]
    metal = [grp("buckles", [buckle("b", [.068, .258, .12], .05, .042),
                             buckle("low", [.068, .065, .163], .044, .03),
                             ball("rivet", [.068, .305, .108], .016, BRASS)], mirror="x"),
             grp("studs", [ball("s", [.245, .175, 0], .018, BRASS)], mirror="x")]
    about = ("Mass: a soft sack and sagging belly, flat on its base. Added: two side pockets (one, mirrored) and a front pocket with lids, shoulder loops on the back, hauling loop. "
             "Trim: flap and its two straps are grown copies of the sack clipped to shape, so they follow its curve. Seams: stitched hem, back panel. Cut: soft dents.")
    tags = {"schema": 1, "is": "backpack", "aka": ["rucksack", "knapsack", "pack", "travel bag"], "setting": ["camp", "road"], "mount": "ground",
            "layers": {"Leather": {"material": "leather", "condition": ["worn"], "hollow": True}, "Leather_flap": {"material": "leather", "condition": ["worn"]}, "Metal": {"material": "brass", "condition": ["tarnished"]}},
            "parts": {"flap": {"layers": ["Leather_flap"], "joint": "hinge", "pivot": [0, .48, -.07], "axis": [1, 0, 0]}}}
    return about, tags, [L("Leather", sack, .7), L("Leather_flap", flap, .65), L("Metal", metal, .4, 1)]


# ---- rope coil ----
def strands(n, path, r, turns=None):
    """Two-strand twisted rope along dense points `path` (spline pair). turns: whole number for a closed loop."""
    s = [0]
    for a, b in zip(path, path[1:]): s.append(s[-1]+math.dist(a, b))
    total = s[-1]; turns = turns or total/(r*8.5); m = max(4, round(turns*5)); out = [[], []]; j = 0
    def at(l):
        l = min(max(l, 0), total); i = 0
        while i < len(s)-2 and s[i+1] < l: i += 1
        f = (l-s[i])/((s[i+1]-s[i]) or 1); return [a+(b-a)*f for a, b in zip(path[i], path[i+1])]
    for k in range(m+1):
        l = total*k/m; q = at(l); a, b = at(l-.005), at(l+.005); t = [y-x for x, y in zip(a, b)]; tl = math.hypot(*t) or 1; t = [v/tl for v in t]
        side = [-t[2], 0, t[0]]; sm = math.hypot(*side) or 1; side = [v/sm for v in side]
        up = [t[1]*side[2]-t[2]*side[1], t[2]*side[0]-t[0]*side[2], t[0]*side[1]-t[1]*side[0]]
        for h, o in enumerate(out):
            ph = 2*math.pi*turns*k/m+h*math.pi
            o.append([q[i]+r*.4*(math.cos(ph)*side[i]+math.sin(ph)*up[i]) for i in range(3)])
    return [spline(f"{n}_{h}", o, round(r*.68, 4), ROPE_C if h == 0 else "#a3875a") for h, o in enumerate(out)]

def rope_coil():
    r = .024
    def ell(cx, cz, a, b, yaw, y, tilt, phase):
        pts = []
        for k in range(73):
            t = 2*math.pi*k/72+phase; u, v = a*math.cos(t), b*math.sin(t); c, s_ = math.cos(yaw), math.sin(yaw)
            x, z = u*c-v*s_, u*s_+v*c
            pts.append([cx+x, y+tilt*math.cos(t-phase*2), cz+z])
        return pts
    loops = [(0, 0, .235, .2, .1, r, .001, 0), (.018, .012, .2, .175, 1.2, r*1.3, .006, 2), (-.012, .006, .225, .185, -.35, r*2.55, .012, 4),
             (.012, -.014, .205, .19, .7, r*3.6, .014, 1), (-.008, -.004, .215, .17, -.1, r*4.7, .016, 3)]
    rope = []
    for i, (cx, cz, a, b, yaw, y, tilt, ph) in enumerate(loops):
        p = ell(cx, cz, a, b, yaw, y, tilt, ph); ln = sum(math.dist(u, v) for u, v in zip(p, p[1:]))
        rope.append(grp(f"loop{i}", strands("s", p, r, round(ln/(r*8.5)))))
    # one end wrapped round the bundle at the -x side, the other lying out in front
    wrap = [[-.212+.02*math.sin(t*.5), .062+.075*math.sin(t), .0+.07*math.cos(t)+.012*t] for t in [2*math.pi*k/40*1.12-math.pi/2 for k in range(41)]]
    wrap = [[p[0], max(p[1], r), p[2]] for p in wrap]
    way = [[.205, .085, .02], [.262, .05, .11], [.25, r, .19], [.19, r, .26], [.2, r, .31], [.27, r, .325]]
    fine = []
    p = [way[0]]+way+[way[-1]]
    for i in range(1, len(p)-2):
        a, b, c, d = p[i-1:i+3]
        for k in range(10):
            t = k/10; fine.append([max(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3), r) for j in range(3)])
    fine.append(way[-1])
    rope += [grp("wrap", strands("w", wrap, r*.95)), grp("tail", strands("t", fine, r))]
    def end(n, a, b):
        d = [y-x for x, y in zip(a, b)]; l = math.hypot(*d); u = [v/l for v in d]
        pt = lambda s, side=0, up=0: [b[0]+u[0]*s-u[2]*side, max(b[1]+up, .009), b[2]+u[2]*0+u[2]*s+u[0]*side]
        return grp(n, [{"name": "whip", "brush": "cylinder", "from": pt(-.035), "to": pt(.002), "radius": r*1.12, "color": ROPE_D, "round": .3, "blend": 0},
                       *[spline(f"fray{i}", [pt(0), pt(.028, s*.55, v*.5), pt(.055, s, v)], .0095, ROPE_C) for i, (s, v) in enumerate(((0, 0), (.026, -.01), (-.027, -.01), (.008, .014)))]])
    rope += [end("end_out", way[-2], way[-1]), end("end_tuck", wrap[-3], wrap[-1])]
    about = "Mass: five loose elliptical loops of two-strand twisted rope, each its own size, turn and tilt, stacked and overlapping. Added: one end wrapped round the bundle, one lying out on the ground, both whipped and frayed."
    tags = {"schema": 1, "is": "rope", "aka": ["rope coil", "coil of rope", "cord"], "setting": ["harbour", "ship", "camp"], "mount": "surface",
            "layers": {"Rope": {"material": "rope", "condition": ["worn"]}}}
    return about, tags, [L("Rope", rope, .95)]


# ---- waterskin ----
SKIN = [(.263, .212, -.006), (.205, .166, -.046)]          # belly, heavy bottom: width, height, centre y

def skin(g, c=LEATHER):
    (w, h, y), (w2, h2, y2) = SKIN
    return [ball("belly", [0, y, 0], [w+2*g, h+2*g, .108+2*g], c), ball("heavy", [0, y2, 0], [w2+2*g, h2+2*g, .104+2*g], c, blend=.03),
            ball("shoulder", [0, .09, 0], [.082+2*g, .16+2*g, .062+2*g], c, blend=.08),
            cyl("neck", [0, .18, 0], .026+g, .08, c, round=.4, blend=.035)]

def waterskin():
    lean, th, thread = -32, math.radians(32), "#966b42"
    # lowest point of the two leaning lower ellipses (with the ridge) goes to y 0
    cy = max(math.hypot((w/2+.009)*math.sin(th), (h/2+.009)*math.cos(th))-y*math.cos(th) for w, h, y in SKIN)
    seam_ridge = grp("ridge", skin(.009, LEATHER_D)+[box("slab", [0, .05, 0], [.5, .5, .014], LEATHER_D, mode="intersect"),
                                                     box("under_neck", [0, .41, 0], [.5, .4, .1], LEATHER_D, mode="sub")])
    # thread bars: a shell 2.5 mm over the ridge, kept only where slanted radial slivers cross it
    stitches = grp("stitches", skin(.0113, thread)+[box("slab", [0, .05, 0], [.5, .5, .019], thread, mode="intersect"),
                   grp("bars", [box("bar", [0, 0, 0], [.006, .12, .06], thread, rotate=[0, 40, 0])], repeat=rad(30, .125, "z"), mode="intersect"),
                   box("under_neck", [0, .34, 0], [.5, .4, .1], thread, mode="sub")])
    fold = lambda n, x, y, z, ln, a: ball(n, [x, y, z], [.02, ln, .028], LEATHER, rotate=[0, 0, a], mode="sub", blend=.017)
    cord = "#a08358"
    leather = skin(0) + [
        fold("fold1", -.036, .065, .054, .15, -27), fold("fold2", .034, .08, .05, .11, 24), fold("fold3", .006, .06, -.057, .13, 7),
        seam_ridge, stitches,
        *[torus(f"wrap{i}", [0, .172+i*.0088, 0], .0275, .0048, cord, "y") for i in range(5)],
        *[{"name": f"tail{i}", "brush": "cylinder", "from": [.004, .185, .03], "to": to, "radius": .0042, "color": cord, "round": 1, "blend": 0}
          for i, to in enumerate(([-.012, .13, .042], [.022, .138, .042]))],
        cyl("mouth", [0, .22, 0], .032, .016, LEATHER_D, round=.4),
        grp("lug", [torus("loop", [0, 0, 0], .016, .0065, LEATHER_D)], at=[.124, -.03, 0]),
        grp("strap", [S("cylinder", "o", [0, 0, 0], [.15, .02, .24], LEATHER_D, axis="z", round=.2), S("cylinder", "i", [0, 0, 0], [.122, .08, .212], LEATHER_D, axis="z", mode="sub"),
                      box("right_half", [.078, 0, 0], [.156, .4, .1], LEATHER_D, mode="intersect")], at=[.09, .072, 0], rotate=[0, 0, 13]),
        box("strap_neck", [.056, .186, 0], [.075, .012, .02], LEATHER_D, round=.4, rotate=[0, 0, -8]),
    ]
    stopper = [lathe("plug", [0, .243, 0], [[0, -.025], [.019, -.022], [.022, .0], [.027, .006], [.027, .02], [.02, .026], [0, .028]], OAK_L)]
    place = lambda n, kids: [grp(n, kids, at=[0, round(cy, 4), 0], rotate=[0, 0, lean])]
    about = "Mass: a slumped pear, heavy round bottom drawn up through a narrow shoulder into the neck. Trim: seam ridge and its slanted thread bars are grown copies of the body clipped to it. Cut: soft folds from the neck. Added: wrapped cord, strap and lug, loose wooden stopper."
    tags = {"schema": 1, "is": "waterskin", "aka": ["water flask", "canteen", "wineskin", "leather bottle"], "setting": ["camp", "road"], "mount": "surface",
            "contents": ["water"],
            "layers": {"Leather": {"material": "leather", "condition": ["worn"], "hollow": True}, "Wood": {"material": "wood"}},
            "parts": {"stopper": {"layers": ["Wood"], "joint": "loose"}}}
    return about, tags, [L("Leather", place("skin", leather), .65), L("Wood", place("stopper", stopper), .8)]


# ---- bedroll ----
def bedroll():
    cy, W = .11, .62
    half = [(.104, -.31), (.118, -.292), (.124, -.245), (.11, -.195), (.101, -.17), (.101, -.155), (.112, -.13), (.125, -.08), (.129, 0)]
    prof = half+[(r, -x) for r, x in half[-2::-1]]
    roll = lambda n, g, dy, dz, c: lathe(n, [0, cy+dy, dz], [[r+g, x] for r, x in prof], c, axis="x")
    fg, fy, fz, hem_c = .018, -.004, .008, "#96896c"
    flap = grp("outer_edge", [roll("skin", fg, fy, fz, BLANKET), box("above", [0, cy+.2-.022, 0], [.8, .4, .5], BLANKET, mode="intersect", round=.02)])
    hem = grp("hem", [roll("skin", fg+.005, fy, fz, hem_c), box("band", [0, cy-.016, .1], [.8, .022, .2], hem_c, mode="intersect", round=.5)])
    # folds: long shallow creases running out from each strap along the surface, deepest at the strap, fading out
    def at_x(x): 
        x = -abs(x)
        for (r0_, x0), (r1, x1) in zip(prof, prof[1:]):
            if x0 <= x <= x1: return r0_+(r1-r0_)*(x-x0)/(x1-x0)
        return prof[0][0]
    def point(x, a, lift):
        t = math.radians(a); r = at_x(x); on = math.sin(t)*(r+fg)+fy > -.02
        r, dy, dz = (r+fg, fy, fz) if on else (r, 0, 0)
        return [round(x, 4), round(cy+dy+(r+lift)*math.sin(t), 4), round(dz+(r+lift)*math.cos(t), 4)]
    def fold(n, sx, side, a0, a1, ln):
        x0, x1 = .165+side*.022, .165+side*(.022+ln)
        return {"name": n, "brush": "cylinder", "from": point(sx*x0, a0, .0035), "to": point(sx*x1, a1, .0095), "radius": .0095, "round": 1,
                "color": BLANKET, "mode": "sub", "blend": .014}
    folds = [(1, 56, 72, .11), (-1, 100, 82, .095), (1, 20, 4, .085), (-1, 46, 58, .12), (-1, 135, 120, .07), (1, -38, -46, .075), (-1, -28, -14, .08)]
    # spiral end: half rings with shifted centres; outer turns slightly oval and looser
    p, r0 = .028, .013
    turn = lambda i: (r0+i*p/2, 1 if i % 2 == 0 else -1, -p*1.08/4 if i % 2 == 0 else p*1.08/4)
    clip = lambda up: box("h", [0, up*.1985, 0], [1, .4, .5], BLANKET_D, mode="intersect")
    disc = lambda n, rr, k, d: S("cylinder", n, [0, 0, 0], [2*rr, d, 2*rr*k], BLANKET_D, axis="x")
    spiral = []
    for i in range(7):
        rr, up, z = turn(i); k = 1.08; w = .0042+.0002*i*i/2; d = .072-.004*i
        spiral.append(grp(f"turn{i}", [disc("o", rr+w, k, d), disc("i", rr-w, k, d+.1) | {"mode": "sub"}, clip(up)], at=[W/2, cy, z]))
    # inner layers sit 1 and 2 cm deeper, the step following the spiral
    for lv in (2, 4):
        for i in (lv, lv+1):
            rr, up, z = turn(i)
            spiral.append(grp(f"step{lv}_{i}", [disc("d", rr, 1.08, .02 if lv == 4 else .022), clip(up)], at=[W/2-(.01 if lv == 4 else 0), cy, z]))
    ground = box("ground", [0, -.2, 0], [1, .4, .6], BLANKET, mode="sub")
    cloth = [roll("roll", 0, 0, 0, BLANKET), flap, hem,
             *[fold(f"fold{i}_{int(sx > 0)}", sx, *f) for sx in (1, -1) for i, f in enumerate(folds) if not (sx < 0 and i in (4, 5))],
             grp("spiral", spiral, mode="sub", mirror="x"), ground]
    ro, oy, oz = .122, -.004, .01
    a = math.radians(32); bz, by = oz+ro*math.cos(a), cy+oy+ro*math.sin(a)
    straps = grp("strap", [grp("band", [cyl("o", [0, cy+oy, oz], ro, .04, LEATHER, axis="x", round=.2), cyl("i", [0, cy+oy, oz], .098, .1, LEATHER, axis="x", mode="sub"),
                                         box("ground", [0, -.2, 0], [.2, .4, .5], LEATHER, mode="sub")]),
                           box("tail", [0, cy-.008, oz+ro+.002], [.028, .085, .012], LEATHER_D, round=.3, rotate=[-4, 0, 0]),
                           box("keeper", [0, by-.05, bz+.007], [.05, .016, .016], LEATHER_D, round=.4, rotate=[-22, 0, 0])], at=[.165, 0, 0], mirror="x")
    metal = grp("buckles", [buckle("b", [0, 0, 0], .06, .05)], at=[.165, by, bz+.004], rotate=[-32, 0, 0], mirror="x")
    about = "Mass: a rolled blanket along x, one lathe swelling three times and pinched at the straps, flat where it rests. Added: the thick outer blanket edge along the whole length, two buckled straps. Cut: soft uneven folds from the straps; a stepped, loosening spiral in both ends."
    tags = {"schema": 1, "is": "bedroll", "aka": ["blanket roll", "sleeping roll", "rolled blanket", "sleeping bag"], "setting": ["camp", "road"], "mount": "ground",
            "layers": {"Cloth": {"material": "wool", "condition": ["worn"]}, "Leather": {"material": "leather"}, "Metal": {"material": "brass", "condition": ["tarnished"]}}}
    return about, tags, [L("Cloth", cloth, .95), L("Leather", [straps], .65), L("Metal", [metal], .4, 1)]


# ---- watering can ----
def watering_can():
    R, H = .115, .27
    a, b = (-.085, .06), (-.305, .292)           # spout foot and tip in x-y
    dx, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dy); u = (dx/ln, dy/ln); ang = math.degrees(math.atan2(-dx, dy))
    P = lambda s: [a[0]+u[0]*s, a[1]+u[1]*s, 0]
    body_ = [cyl("can", [0, H/2, 0], R, H, TIN, round=.04),
             torus("foot_seam", [0, .012, 0], R, .011, TIN_D, "y"), torus("mid_seam", [0, .2, 0], R-.001, .006, TIN_D, "y"), torus("lip", [0, H, 0], R-.002, .01, TIN_D, "y"),
             cyl("cavity", [0, H/2+.02, 0], R-.012, H, TIN_D, mode="sub"),
             box("side_seam", [0, .14, R], [.04, .24, .06], TIN_D, rotate=[0, 0, 0], mode="seam", blend=.005),
             grp("cover", [cyl("plate", [0, H-.004, 0], R-.004, .014, TIN), box("half", [-.11, H, 0], [.22, .2, .3], TIN, mode="intersect"),
                           ]),
             cyl("cover_edge", [0, H-.001, 0], .007, 2*R-.014, TIN_D, axis="z", round=.6),
             lathe("spout", P(ln/2), [[.032, -ln/2], [.026, -ln*.22], [.019, ln*.2], [.0165, ln/2]], TIN, rotate=[0, 0, ang]),
             torus_at("collar", P(.04), .03, .007, ang),
             {"name": "brace", "brush": "cylinder", "from": [-.1, .22, 0], "to": P(ln*.64), "radius": .009, "color": TIN_D, "round": .4, "blend": 0},
             grp("rose", [lathe("cone", [0, .026, 0], [[.017, -.03], [.022, -.012], [.04, .012], [.052, .024], [.052, .034]], TIN),
                          torus("rim", [0, .06, 0], .049, .006, TIN_D, "y"),
                          grp("holes", [cyl("c", [0, .062, 0], .006, .028, "#2c2b28"),
                                        grp("in", [cyl("h", [0, .062, 0], .0055, .028, "#2c2b28")], repeat=rad(6, .018)),
                                        grp("out", [cyl("h", [0, .062, 0], .0055, .028, "#2c2b28")], repeat=rad(11, .035))], mode="sub")],
                 at=P(ln-.004), rotate=[0, 0, ang]),
             # top handle: a flat strap arching over the can; back handle: a D strap on the +x side
             grp("top_handle", [S("cylinder", "o", [0, 0, 0], [.214, .032, .25], TIN_D, axis="z", round=.15), S("cylinder", "i", [0, 0, 0], [.186, .1, .222], TIN_D, axis="z", mode="sub"),
                                box("up", [0, .1, 0], [.3, .2, .1], TIN_D, mode="intersect")], at=[.0, H, 0]),
             grp("back_handle", [S("cylinder", "o", [0, 0, 0], [.17, .032, .226], TIN_D, axis="z", round=.15), S("cylinder", "i", [0, 0, 0], [.142, .1, .198], TIN_D, axis="z", mode="sub"),
                                 box("out", [.064, 0, 0], [.13, .4, .1], TIN_D, mode="intersect")], at=[R-.01, .16, 0]),
             grp("rivets", [ball("r", [.108, H-.02, .0], .016, IRON_L)], mirror="x"),
             ball("dent", [.05, .09, .15], [.11, .1, .07], TIN, mode="sub", blend=.035)]
    face = P(ln+.064)
    about = "Mass: a hollow open-topped tin can with a half cover. Added: rolled seams, tapered spout with brace and perforated rose (holes in two rings), arched top handle and D back handle, all one metal."
    tags = {"schema": 1, "is": "watering_can", "aka": ["watering pot", "garden can", "sprinkling can"], "setting": ["garden", "farm"], "mount": "surface",
            "layers": {"Metal": {"material": "tin", "condition": ["weathered", "dented"]}},
            "sockets": {"fill": {"for": "water", "at": [0, .22, 0], "size": .2},
                        "rose": {"for": "water", "at": [round(v, 3) for v in face], "dir": [round(u[0], 3), round(u[1], 3), 0], "size": .09}}}
    return about, tags, [L("Metal", body_, .55, 1)]

def torus_at(n, at, R, r, ang):
    return grp(n, [torus("t", [0, 0, 0], R, r, TIN_D, "y")], at=at, rotate=[0, 0, ang])


# ---- hand bell ----
def hand_bell():
    prof = [[.087, .0], [.09, .008], [.078, .02], [.064, .045], [.055, .08], [.049, .11], [.04, .128], [.022, .136], [0, .138]]
    mid = .069
    bell = [lathe("bell", [0, mid, 0], [[r, y-mid] for r, y in prof], BRASS),
            lathe("inside", [0, mid-.006, 0], [[.078, -.075], [.075, -.06], [.064, -.04], [.052, -.015], [.045, .02], [.038, .045], [.02, .056], [0, .058]], BRASS_D, mode="sub"),
            torus("lip", [0, .011, 0], .0855, .006, BRASS, "y"), torus("band", [0, .036, 0], .0675, .0045, BRASS_D, "y"), torus("band2", [0, .1, 0], .0505, .004, BRASS_D, "y"),
            cyl("crown", [0, .14, 0], .027, .016, BRASS, round=.35), cyl("ferrule", [0, .158, 0], .019, .026, BRASS, round=.2), torus("ferrule_bead", [0, .17, 0], .019, .0045, BRASS_D, "y"),
            cyl("cap", [0, .294, 0], .013, .016, BRASS, round=.3), torus("ring", [0, .315, 0], .015, .0055, BRASS, "z"),
            cyl("staple", [0, .122, 0], .007, .022, BRASS_D, round=.5)]
    handle = [lathe("grip", [0, .229, 0], [[.014, -.062], [.016, -.048], [.0115, -.035], [.0135, -.012], [.021, .025], [.022, .042], [.017, .056], [.01, .064]], OAK)]
    clapper = [cyl("rod", [0, .072, 0], .0055, .094, IRON, round=.6), ball("knob", [0, .024, 0], .036, IRON), torus("eye", [0, .116, 0], .007, .003, IRON, "x")]
    about = "Mass: a flared lathed bell, hollowed by a second lathe. Added: moulded bands, crown, ferrule, turned wooden handle with cap and ring, a swinging clapper inside."
    tags = {"schema": 1, "is": "hand_bell", "aka": ["bell", "school bell", "town crier bell", "service bell"], "setting": ["school", "town", "tavern"], "mount": "surface",
            "layers": {"Metal": {"material": "brass", "condition": ["tarnished"]}, "Wood": {"material": "wood", "finish": ["varnished"]}, "Metal_clapper": {"material": "iron"}},
            "parts": {"clapper": {"layers": ["Metal_clapper"], "joint": "hinge", "pivot": [0, .118, 0], "axis": [1, 0, 0]}}}
    return about, tags, [L("Metal", bell, .35, 1), L("Wood", handle, .6), L("Metal_clapper", clapper, .5, 1)]


ALL = [(backpack_leather, "travel"), (rope_coil, "travel"), (waterskin, "travel"), (bedroll, "travel"), (watering_can, "household"), (hand_bell, "decor")]

if __name__ == "__main__":
    for f, cat in ALL:
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]: continue
        about, tags, layers = f()
        d = ROOT/"fantasy/props"/cat/f.__name__/"candidates"; d.mkdir(exist_ok=True)
        (d/("c02.json" if f in (bedroll, waterskin) else "c01.json")).write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1))
        print(f.__name__)
