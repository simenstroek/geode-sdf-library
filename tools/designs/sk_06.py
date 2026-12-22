"""scifi_kitbash landing legs and heavy coil-over shock, batch 06. Legs stand on y = 0, move in the y-z plane (pins along x),
mount by a flat bolted plate on top, toes +z. Run: python tools/designs/sk_06.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL, ACCENT

ROOT = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts"

# points in the leg plane are (y, z)
def ang(p, q): return math.degrees(math.atan2(-(q[0]-p[0]), q[1]-p[1]))
def dist(p, q): return math.hypot(q[0]-p[0], q[1]-p[1])
def lerp(p, q, t): return (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
def along(p, q, d): return lerp(p, q, d/dist(p, q))

def lug(n, p, q, w, h, c, x=0, rq=None, **k):
    """Link from pin p to pin q: flat bar w (x) by h with round ends."""
    m, rq = lerp(p, q, .5), rq or h/2
    return grp(n, [box("web", [x, m[0], m[1]], [w, min(h, 2*rq), dist(p, q)], c, rotate=[ang(p, q), 0, 0]),
                   cyl("end_p", [x, p[0], p[1]], h/2, w, c, axis="x", round=.08), cyl("end_q", [x, q[0], q[1]], rq, w, c, axis="x", round=.08)], **k)

def pin(n, p, r, half):
    """Pin through both cheeks (outer faces at x = +-half): shaft, washer and hex cap each side."""
    y, z = p
    return [cyl(n+"_shaft", [0, y, z], r, 2*half+.02, STEEL, axis="x"),
            cyl(n+"_washer", [half+.012, y, z], r*1.75, .036, HULL_D, axis="x", round=.2, mirror="x"),
            S("polygon", n+"_cap", [half+.038, y, z], [r*2.2, .034, r*2.2], STEEL, points=6, axis="x", mirror="x")]

def rod(n, p, q, r, c, x=0, **k):
    return {"name": n, "brush": "cylinder", "from": [x, p[0], p[1]], "to": [x, q[0], q[1]], "radius": r, "color": c, "round": k.pop("round", .06), "blend": 0, **k}

def piston(low, high, r, H, M, A, mid=.56, x=0, **k):
    """Hydraulic ram between two pins: eye, chromed rod, gland, barrel, end cap, eye. Adds to layers H, M, A."""
    at = lambda t: lerp(low, high, t)
    g = at(mid); top = along(high, low, r*1.3)
    H += [rod("barrel", g, top, r, HULL_L, x, **k), rod("cap", along(top, g, .09), top, r*1.14, HULL, x, round=.15, **k),
          rod("gland", along(g, low, .03), along(g, high, .08), r*1.17, FRAME, x, round=.1, **k)]
    M.append(rod("rod", along(low, g, r*.8), g, r*.55, STEEL, x, **k))
    for n, p in (("eye_low", low), ("eye_high", high)):
        H.extend([cyl(n, [x, p[0], p[1]], r*.92, r*1.5, HULL, axis="x", round=.1, **k), rod(n+"_neck", p, along(p, at(.5), r*1.5), r*.68, HULL, x, **k)])
    A.append(rod("mark", at(mid+.1), at(mid+.13), r*1.04, ACCENT, x, **k))

def mount(p, gap, t, plate_w, plate_d, top, H, F, M, r=.07):
    """Flat mounting plate (top face at `top`) with two cheeks down to the hip pin p."""
    y, z = p; end = top-.07-plate_d*.36
    H.append(grp("mount", [box("plate", [0, 0, 0], [plate_w, .09, plate_d], HULL, round=.06),
                           box("corner", [plate_w/2, 0, plate_d/2], [.14, .4, .14], HULL, mode="sub", rotate=[0, 45, 0], mirror="xz")], at=[0, top-.045, z]))
    H.extend([box("cheek", [gap+t/2, (y+end)/2, z], [t, end-y, plate_d*.6], HULL, mirror="x"),
              cyl("cheek_boss", [gap+t/2, y, z], plate_d*.3, t, HULL, axis="x", round=.08, mirror="x")])
    F.append(box("mount_step", [0, top-.11, z], [2*(gap+t)+.04, .05, plate_d*.8], FRAME, round=.1))
    M.append(cyl("mount_bolts", [plate_w/2-.07, top+.008, z], .028, .03, STEEL, round=.3, mirror="x", repeat=lin(nz=2, sz=plate_d-.16)))
    M.extend(pin("hip_pin", p, r, gap+t))

def pad(n, at, w, h, d, H, Ru, ch=.09, c=HULL, notch=0):
    """Broad foot: chamfered plate on a rubber sole, centred on z = at, sole bottom on y = 0. notch: grip grooves in the sole."""
    s = ch*2**.5
    corners = lambda col: box("clip", [w/2, .1, d/2], [s, .6, s], col, mode="sub", rotate=[0, 45, 0], mirror="xz")
    H.append(grp(n, [box("plate", [0, .045+h/2, 0], [w, h, d], c), corners(c),
        box("bev_side", [w/2, .045+h, 0], [.075, .075, d+.2], c, mode="sub", rotate=[0, 0, 45], mirror="x"),
        box("bev_end", [0, .045+h, d/2], [w+.2, .075, .075], c, mode="sub", rotate=[45, 0, 0], mirror="z"),
        box("panel", [0, .045+h, 0], [w-.17, .3, d-.17], DARK, mode="seam", blend=.006)], at=[0, 0, at]))
    sole = [box("sole", [0, .028, 0], [w-.02, .056, d-.02], RUBBER, round=.04), corners(RUBBER)]
    if notch: sole.append(box("notch", [0, 0, 0], [w+.2, .05, .045], RUBBER, mode="sub", repeat=lin(nz=notch, sz=(d-.2)/(notch-1))))
    Ru.append(grp(n+"_sole", sole, at=[0, 0, at]))

def clevis(n, p, base_y, gap, t, depth, H, M, r=.05, c=HULL):
    """Two cheeks rising from a foot at base_y to the pin p."""
    y, z = p; x = gap+t/2
    H.extend([cyl(n+"_boss", [x, y, z], r*2, t, c, axis="x", round=.08, mirror="x"),
              box(n+"_web", [x, (y+base_y)/2, z], [t, y-base_y, r*4], c, mirror="x"),
              box(n+"_foot", [x, base_y+.03, z], [t+.06, .08, depth], c, round=.15, mirror="x"),
              box(n+"_saddle", [0, base_y+.025, z], [2*gap+.04, .07, depth*.8], FRAME)])
    M.extend(pin(n+"_pin", p, r, gap+t))
    M.append(cyl(n+"_bolts", [gap+t+.008, base_y+.075, z+depth/2-.045], .022, .035, STEEL, round=.3, mirror="x"))

def hose(n, pts, Ru, M, r=.03):
    """Hydraulic line through [(x, y, z)], a hex union and collar at each end."""
    Ru.append({"name": n, "points": [[*p, r] for p in pts], "color": RUBBER, "blend": 0, "curvature": .6})
    for i, (a, b) in enumerate(((pts[0], pts[1]), (pts[-1], pts[-2]))):
        d = [b[j]-a[j] for j in range(3)]; l = math.sqrt(sum(v*v for v in d)); u = [v/l for v in d]
        at = lambda s: [round(a[j]+u[j]*s, 4) for j in range(3)]
        for nm, s0, s1, rr, c in (("union", -.03, .035, r*1.6, FRAME), ("collar", .03, .08, r*1.3, STEEL)):
            M.append({"name": f"{n}_{nm}{i}", "brush": "cylinder", "from": at(s0), "to": at(s1), "radius": rr, "color": c, "round": .15, "blend": 0})

def layers(**k):
    names = {"H": ("Hull", .55, .6), "F": ("Frame", .6, .7), "M": ("Metal", .3, 1), "Ru": ("Rubber", .9, 0), "A": ("Accent", .5, 0)}
    return [L(names[x][0], v, names[x][1], names[x][2]) for x, v in k.items() if v]


def strut(n, p, q, w, d0, d1, c, H):
    """Tapered beam p -> q (depth d0 at p, d1 at q) with a slot cut through its sides and a rib along each edge."""
    L_ = dist(p, q); m = lerp(p, q, .5)
    f = math.degrees(math.atan((d0-d1)/2/L_)); zm = (d0+d1)/4
    H.append(grp(n, [box("stock", [0, 0, 0], [w, L_, d0], c),
                     box("taper", [0, 0, zm+.2], [w+.2, L_*1.4, .4], c, mode="sub", rotate=[-f, 0, 0], mirror="z"),
                     box("slot", [0, -.03, 0], [w+.3, L_*.42, .07], c, mode="sub"),
                     box("rib", [w/2+.008, 0, zm-.03], [.04, L_*.64, .04], c, rotate=[-f, 0, 0], mirror="xz")],
                 at=[0, m[0], m[1]], rotate=[math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 0, 0]))
    H.append(cyl(n+"_eye", [0, p[0], p[1]], d0/2*.8, w, c, axis="x", round=.08))


def leg_landing_foot():
    H, F, M, Ru, A = [], [], [], [], []
    hip, ram_top = (1.52, -.16), (1.42, .1)
    a_f, a_b = (.3, .42), (.3, -.34)
    pad("sole", .05, .66, .09, 1.3, H, Ru, notch=8)
    H.append(box("grip_ribs", [0, .14, .04], [.44, .035, .05], HULL_L, round=.2, repeat=lin(nz=4, sz=.105)))
    clevis("front_ankle", a_f, .12, .105, .08, .32, H, M, r=.052)
    clevis("rear_ankle", a_b, .12, .15, .08, .3, H, M, r=.052)
    strut("main_leg", a_b, hip, .27, .32, .2, HULL, H)
    H.append(lug("head_web", hip, ram_top, .13, .25, HULL))
    F.append(cyl("hip_barrel", [0, *hip], .2, .34, FRAME, axis="x", round=.1))
    H.append(grp("hip_disc", [cyl("disc", [.205, *hip], .23, .1, HULL_L, axis="x", round=.18),
                              cyl("groove", [.26, *hip], .165, .04, DARK, axis="x", mode="sub"),
                              cyl("centre", [.235, *hip], .12, .06, HULL, axis="x", round=.2)], mirror="x"))
    mount(hip, .258, .075, .76, .42, 1.88, H, F, M, r=.062)
    H.append(grp("ram_fork", [lug("cheek", hip, ram_top, .06, .16, HULL, x=.13)], mirror="x"))
    M.extend(pin("ram_top_pin", ram_top, .045, .16))
    piston(a_f, ram_top, .105, H, M, A)
    g = lerp(a_f, ram_top, .62)
    hose("line", [(.1, g[0], g[1]+.02), (.2, g[0]+.05, g[1]+.12), (.22, 1.25, .2), (.17, 1.38, -.02), (.12, 1.34, -.16)], Ru, M, .026)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def leg_landing_skid():
    H, F, M, Ru, A = [], [], [], [], []
    w = .58
    # one runner profile: flat, a bend and a straight tip, the same thickness all along
    def end(n, z0, th, R, length, sz):
        t, y0 = .08, .06
        cy = y0+t+R; a = math.radians(th); rm = R+t/2
        ey, ez = cy-rm*math.cos(a), z0+sz*rm*math.sin(a)
        ty, tz = math.sin(a), sz*math.cos(a)
        bend = grp(n+"_bend", [cyl("outer", [0, cy, z0], R+t, w, HULL, axis="x"), cyl("inner", [0, cy, z0], R, w+.2, HULL, axis="x", mode="sub"),
                               box("from", [0, cy-.5, z0+sz*.5], [w+.2, 1, 1], HULL, mode="intersect"),
                               box("to", [0, cy-ty, z0-tz], [w+.2, 2, 1], HULL, mode="intersect", rotate=[-sz*th, 0, 0])])
        tip = box(n+"_tip", [0, ey+ty*length/2, ez+tz*length/2], [w, t, length], HULL, rotate=[-sz*th, 0, 0])
        cut = box(n+"_clip", [w/2, ey+ty*length, ez+tz*length], [.14, .5, .14], HULL, mode="sub", rotate=[0, 45, 0], mirror="x")
        return [bend, tip, cut]
    H.append(grp("runner", [box("deck", [0, .1, .005], [w, .08, 1.35], HULL), *end("toe", .68, 32, .22, .2, 1), *end("heel", -.67, 24, .2, .13, -1),
                            box("edge_line", [0, .14, 0], [w-.14, .2, 1.2], DARK, mode="seam", blend=.006),
                            box("tread", [0, .14, .6], [w-.2, .05, .05], DARK, mode="sub", repeat=lin(nz=2, sz=.1)),
                            box("tread_b", [0, .14, -.58], [w-.2, .05, .05], DARK, mode="sub", repeat=lin(nz=2, sz=.1))]))
    H.append(box("rail", [w/2-.02, .12, 0], [.06, .09, 1.3], HULL_D, round=.3, mirror="x"))
    Ru.append(box("strip", [0, .035, 0], [w-.16, .07, 1.32], RUBBER, round=.1))
    M.append(cyl("rail_bolts", [w/2+.012, .12, 0], .02, .03, STEEL, axis="x", round=.3, mirror="x", repeat=lin(nz=5, sz=.27)))
    a_f, a_b, hip, ram_top = (.34, .34), (.34, -.3), (1.32, -.2), (1.23, .07)
    clevis("front_ankle", a_f, .13, .1, .08, .34, H, M, r=.05)
    clevis("rear_ankle", a_b, .13, .14, .085, .36, H, M, r=.055)
    # truss brace: two chords per side, zigzag between them
    front, back = [(.38, -.22), (1.27, -.1)], [(.34, -.4), (1.29, -.3)]
    for n, (p, q) in (("chord_f", front), ("chord_b", back)):
        H.append(rod(n, p, q, .04, HULL_L, .09, mirror="x"))
    zig = [lerp(*(back if i % 2 else front), t) for i, t in enumerate((.16, .38, .62, .86))]
    for i, (p, q) in enumerate(zip(zig, zig[1:])):
        H.append(rod(f"diag{i}", p, q, .027, HULL, .09, mirror="x"))
    for i, t in enumerate((.38, .86)):
        F.append(cyl(f"tie{i}", [0, *lerp(*(back if i == 0 else front), t)], .03, .2, FRAME, axis="x"))
    H.append(cyl("foot_node", [0, *a_b], .1, .26, HULL, axis="x", round=.1))
    H.append(lug("head_web", hip, ram_top, .12, .22, HULL))
    F.append(cyl("hip_barrel", [0, *hip], .18, .32, FRAME, axis="x", round=.1))
    H.append(grp("hip_disc", [cyl("disc", [.19, *hip], .205, .09, HULL_L, axis="x", round=.18),
                              cyl("groove", [.24, *hip], .145, .04, DARK, axis="x", mode="sub"),
                              cyl("centre", [.215, *hip], .105, .06, HULL, axis="x", round=.2)], mirror="x"))
    mount(hip, .24, .07, .7, .4, 1.65, H, F, M, r=.058)
    H.append(grp("ram_fork", [lug("cheek", hip, ram_top, .058, .15, HULL, x=.12)], mirror="x"))
    M.extend(pin("ram_top_pin", ram_top, .042, .15))
    piston(a_f, ram_top, .098, H, M, A, mid=.55)
    g = lerp(a_f, ram_top, .62)
    hose("line", [(.09, g[0], g[1]+.02), (.18, g[0]+.04, g[1]+.12), (.2, 1.07, .16), (.16, 1.18, -.04), (.11, 1.14, -.19)], Ru, M, .025)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def leg_landing_armoured():
    H, F, M, Ru, A = [], [], [], [], []
    ankle, knee, hip = (.34, .12), (.76, -.3), (1.5, .24)
    # clawed foot: heel pad, centre block, two front toes, one heel spur
    pad("sole", 0, .62, .11, .56, H, Ru, ch=.11)
    toe = [box("toe_base", [.19, .1, .37], [.19, .13, .26], HULL, round=.08),
           box("claw", [.19, .11, .53], [.19, .12, .2], HULL_L, rotate=[18, 0, 0]),
           box("claw_top", [.19, .22, .57], [.3, .13, .34], HULL_L, mode="sub", rotate=[33, 0, 0]),
           box("claw_floor", [.19, -.2, .5], [.3, .4, .5], HULL_L, mode="sub")]
    H.append(grp("toes", toe, mirror="x"))
    H.append(grp("heel_spur", [box("spur", [0, .09, -.43], [.3, .14, .34], HULL, round=.08),
                               box("slope", [0, .2, -.67], [.4, .13, .3], HULL, mode="sub", rotate=[-33, 0, 0])]))
    clevis("ankle", ankle, .15, .14, .085, .34, H, M, r=.062)
    F.append(lug("shin", ankle, knee, .2, .2, FRAME, rq=.12))
    def frame_of(p, q, t):  # group placement: local y along p -> q, +z forward
        m = lerp(p, q, t)
        return {"at": [0, m[0], m[1]], "rotate": [math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 0, 0]}
    def step_seam(n, a, b):
        return grp(n, [box("a", a[0], a[1], DARK), box("b", b[0], b[1], DARK)], mode="seam", blend=.006)
    H.append(grp("shin_guard", [box("plate", [0, 0, .13], [.38, .4, .12], HULL_L),
                                box("side_bev", [.19, 0, .19], [.1, 1, .1], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x"),
                                box("end_bev", [0, .2, .19], [1, .11, .11], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y"),
                                box("ridge", [.0, 0, .29], [.8, 1, .2], HULL_L, mode="sub", rotate=[0, 13, 0], mirror="x"),
                                step_seam("steps", ([0, -.02, .2], [.2, .24, .12]), ([0, .1, .2], [.11, .1, .12]))], **frame_of(ankle, knee, .5)))
    F.append(cyl("knee_barrel", [0, *knee], .135, .5, FRAME, axis="x", round=.1))
    M.extend(pin("knee_pin", knee, .066, .265))
    # armoured thigh
    F.append(lug("knee_cheek", knee, lerp(knee, hip, .5), .085, .24, FRAME, x=.175, mirror="x"))
    ln = .6
    H.append(grp("thigh_shell", [box("shell", [0, 0, 0], [.53, ln, .36], HULL_L, round=.03),
                                 box("bev_front", [.265, 0, .18], [.15, 1, .15], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x"),
                                 box("bev_back", [.265, 0, -.18], [.08, 1, .08], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x"),
                                 box("bev_end", [0, ln/2, .18], [1, .17, .17], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y"),
                                 step_seam("front_steps", ([0, -.04, .19], [.24, .32, .1]), ([0, .12, .19], [.13, .16, .1])),
                                 step_seam("side_steps", ([.27, -.11, -.04], [.1, .24, .22]), ([.27, .08, .04], [.1, .18, .14])) | {"mirror": "x"}], **frame_of(knee, hip, .54)))
    M.append(grp("thigh_bolts", [cyl("head", [.15, .17, .185], .022, .03, STEEL, axis="z", round=.3, mirror="x")], **frame_of(knee, hip, .54)))
    F.append(cyl("hip_barrel", [0, *hip], .19, .42, FRAME, axis="x", round=.1))
    F.append(rod("hip_neck", lerp(knee, hip, .7), hip, .14, FRAME))
    H.append(grp("hip_disc", [cyl("disc", [.245, *hip], .22, .085, HULL, axis="x", round=.18),
                              cyl("groove", [.29, *hip], .155, .04, DARK, axis="x", mode="sub"),
                              cyl("centre", [.265, *hip], .11, .055, HULL_L, axis="x", round=.2)], mirror="x"))
    mount(hip, .295, .075, .86, .46, 1.86, H, F, M, r=.065)
    # ram behind the knee: heel bracket up to the armour's underside
    r_lo, r_hi = (.3, -.53), (1.14, -.53)
    clevis("ram_foot", r_lo, .15, .08, .06, .24, H, M, r=.038)
    F.append(lug("ram_fork", r_hi, lerp(knee, hip, .55), .055, .15, FRAME, x=.11, mirror="x"))
    M.extend(pin("ram_top_pin", r_hi, .038, .14))
    piston(r_lo, r_hi, .072, H, M, A, mid=.58)
    g = lerp(r_lo, r_hi, .72)
    hose("line", [(.06, g[0], g[1]-.03), (.13, g[0]+.08, g[1]-.1), (.21, 1.34, -.4), (.21, 1.34, -.14), (.13, 1.22, -.03)], Ru, M, .025)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def leg_landing_folding():
    H, F, M, Ru, A = [], [], [], [], []
    ankle, knee, hip = (.34, .2), (.82, -.34), (1.5, .24)
    pad("base", .03, .72, .11, .9, H, Ru, ch=.1)
    M.append(cyl("base_bolts", [.27, .165, .03], .03, .035, STEEL, round=.3, mirror="x", repeat=lin(nz=4, sz=.22)))
    clevis("ankle", ankle, .15, .17, .085, .42, H, M, r=.062)
    # lower link: twin side plates inside the ankle cheeks, a window cut through each
    def window(n, p, q, x, h, ln):
        return box(n, [x, *lerp(p, q, .5)], [.2, h, ln], HULL_D, mode="sub", rotate=[ang(p, q), 0, 0])
    H.append(grp("lower", [lug("plate", ankle, knee, .08, .25, HULL, x=.12), window("window", ankle, knee, .12, .11, .4)], mirror="x"))
    F.append(cyl("lower_tie", [0, *lerp(ankle, knee, .24)], .055, .2, FRAME, axis="x"))
    # upper link: wider, outside the lower one at the knee
    H.append(grp("upper", [lug("plate", knee, hip, .085, .27, HULL_L, x=.215), window("window", knee, hip, .215, .12, .46)], mirror="x"))
    F.append(cyl("upper_tie", [0, *lerp(knee, hip, .76)], .08, .36, FRAME, axis="x", round=.1))
    F.append(cyl("knee_barrel", [0, *knee], .1, .16, FRAME, axis="x"))
    H.append(grp("knee_roller", [cyl("drum", [.218, *knee], .17, .11, HULL, axis="x", round=.2), cyl("groove", [.28, *knee], .115, .04, DARK, axis="x", mode="sub"),
                                 cyl("centre", [.25, *knee], .082, .06, HULL_L, axis="x", round=.2)], mirror="x"))
    M.extend(pin("knee_pin", knee, .055, .275))
    F.append(cyl("hip_barrel", [0, *hip], .15, .36, FRAME, axis="x", round=.1))
    H.append(grp("hip_roller", [cyl("drum", [.22, *hip], .185, .1, HULL, axis="x", round=.2), cyl("groove", [.272, *hip], .125, .04, DARK, axis="x", mode="sub"),
                                cyl("centre", [.245, *hip], .09, .055, HULL_L, axis="x", round=.2)], mirror="x"))
    mount(hip, .272, .072, .8, .42, 1.82, H, F, M, r=.06)
    # a ram outside each link, on long pins through both
    r_lo, r_hi = lerp(ankle, knee, .46), lerp(knee, hip, .54)
    piston(r_lo, r_hi, .066, H, M, A, mid=.52, x=.345, mirror="x")
    M += [*pin("ram_low_pin", r_lo, .034, .39), *pin("ram_high_pin", r_hi, .034, .39)]
    g = lerp(r_lo, r_hi, .7)
    hose("line", [(.39, g[0], g[1]+.02), (.42, g[0]+.1, g[1]+.14), (.39, 1.42, .2), (.34, 1.56, .25)], Ru, M, .022)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


def shock_coil_heavy():
    H, F, M, Ru, A = [], [], [], [], []
    low, high, x = .085, .815, 0
    for n, y, d in (("low", low, 1), ("high", high, -1)):
        H.append(grp(f"fork_{n}", [grp("cheek", [cyl("boss", [.065, y, 0], .082, .05, HULL, axis="x", round=.1),
                                                   box("web", [.065, y+d*.055, 0], [.05, .11, .164], HULL)], mirror="x"),
                                   box("bridge", [0, y+d*.11, 0], [.19, .06, .17], HULL, round=.15)]))
        M.extend(pin(f"pin_{n}", (y, 0), .032, .09))
        F.append(cyl(f"bush_{n}", [0, y, 0], .047, .078, FRAME, axis="x", round=.15))
    for n, y, d in (("low", .23, 1), ("high", .64, -1)):
        H.append(grp(f"collar_{n}", [cyl("disc", [0, y, 0], .165, .055, HULL_L, round=.2), cyl("seat", [0, y+d*.035, 0], .135, .03, HULL),
                                     cyl("neck", [0, y-d*.04, 0], .085, .06, FRAME, round=.1)]))
    F.append(cyl("damper_body", [0, .355, 0], .068, .24, FRAME, round=.05))
    F.append(cyl("damper_gland", [0, .48, 0], .08, .045, DARK, round=.2))
    M.append(cyl("damper_rod", [0, .56, 0], .04, .22, STEEL))
    # the coil: tilted turns seated on both collars (a helix spline renders many times slower)
    turn = {"name": "turn", "preset": "torus", "at": [0, 0, 0], "major": .116, "minor": .023, "blend": .004, "color": STEEL, "rotate": [0, 0, 6]}
    M.append(grp("coil", [turn], at=[0, .45, 0], repeat=lin(ny=6, sy=.065)))
    # notched adjusting ring above the upper collar
    A.append(grp("adjuster", [cyl("ring", [0, 0, 0], .138, .036, ACCENT, round=.1),
                              box("notch", [0, 0, 0], [.03, .1, .03], ACCENT, mode="sub", repeat=rad(10, .138))], at=[0, .685, 0]))
    # gas reservoir on the side, clamped to both collars, hose into the upper fork
    H.append(lathe("reservoir", [.222, .43, 0], [[0, -.175], [.04, -.165], [.055, -.13], [.055, .1], [.04, .14], [.022, .155]], HULL_L))
    F.extend([box("clamp_low", [.17, .31, 0], [.09, .04, .07], FRAME, round=.2), box("clamp_high", [.17, .50, 0], [.11, .04, .07], FRAME, round=.2),
              cyl("clamp_boss", [.115, .50, 0], .02, .28, FRAME)])
    hose("gas_line", [(.222, .59, 0), (.228, .67, 0), (.17, .715, 0), (.095, .705, 0)], Ru, M, .018)
    return layers(H=H, F=F, M=M, Ru=Ru, A=A)


ABOUT = {
    "leg_landing_foot": "Hydraulic landing leg on a long foot. one shared ribbed sole, tapered slotted rear strut on a rear ankle clevis, ram from the front ankle to a fork on the hip head, hose from the barrel to the hip. Mounts by the bolted plate on top; moves in the y-z plane.",
    "leg_landing_skid": "Landing leg on a long skid bent up at both ends, side rails and rubbing strip. Truss brace and ram on two clevises. Mounts by the bolted plate on top.",
    "leg_landing_armoured": "Armoured leg: shin on an ankle clevis, knee pin, faceted shin guard and bevelled thigh shell, ram behind the knee, clawed foot with two toes and a heel spur. Mounts by the bolted plate on top.",
    "leg_landing_folding": "Folding scissor leg: twin-plate lower and upper links, rollers at knee and hip, a ram outside each side, broad flat base. Folds at knee and ankle; mounts by the bolted plate on top.",
    "shock_coil_heavy": "Heavy coil-over shock: forked eyes with pins at both ends, two spring collars, helix spring over a damper body, gland and chromed rod, notched adjusting ring, side gas reservoir with hose. Stands on its lower eye; both pins along x.",
}

if __name__ == "__main__":
    for i in sys.argv[1:] or ABOUT:
        d = ROOT / ("actuators" if i.startswith("shock") else "landing") / i / "candidates"
        nums = [int(p.stem[1:]) for p in d.glob("c*.json")]
        out = d / f"c{max(nums, default=0) + 1:02d}.json"
        json.dump({"about": ABOUT[i], "layers": globals()[i]()}, open(out, "w"), indent=1)
        print(i, out.name)
