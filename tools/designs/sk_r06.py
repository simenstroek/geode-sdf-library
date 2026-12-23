"""Form-rule rework of batch 06 (copy of sk_06.py): cast and forged legs, forks and feet, no colour marks. scifi_kitbash, batch R06. Legs stand on y = 0, move in the y-z plane (pins along x),
mount by a flat bolted plate on top, toes +z. Run: python tools/designs/sk_r06.py [id ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from sdfkit import S, box, cyl, lathe, grp, lin, rad, L
from scifi_kit import HULL, HULL_L, HULL_D, FRAME, DARK, RUBBER, STEEL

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

def piston(low, high, r, H, M, mid=.56, x=0, **k):
    """Hydraulic ram between two pins: eye, chromed rod, gland, barrel, end cap, eye. Adds to layers H, M."""
    at = lambda t: lerp(low, high, t)
    g = at(mid); top = along(high, low, r*1.3)
    eye = lambda n, p, b: cyl(n, [x, p[0], p[1]], r*.92, r*1.5, HULL, axis="x", round=.1, blend=b, **k)
    H.append(grp("ram_body", [rod("barrel", g, top, r, HULL_L, x, **k), rod("cap", along(top, g, .09), top, r*1.14, HULL, x, round=.15, **k),
                              rod("neck_high", high, along(high, low, r*1.5), r*.68, HULL, x, blend=.008, **k), eye("eye_high", high, .012),
                              rod("gland", along(g, low, .03), along(g, high, .08), r*1.17, FRAME, x, round=.1, **k)]))
    H.append(grp("rod_eye", [eye("eye_low", low, 0), rod("neck_low", low, along(low, high, r*1.5), r*.68, HULL, x, blend=.012, **k)]))
    M.append(rod("rod", along(low, g, r*.8), g, r*.55, STEEL, x, **k))

def taper(n, x, w, z, y0, y1, d0, d1, c, **k):
    """Plate w (x) from y0 to y1, depth d0 at y0 to d1 at y1."""
    ln = y1-y0; f = math.degrees(math.atan((d0-d1)/2/ln))
    return grp(n, [box("stock", [0, 0, 0], [w, ln, max(d0, d1)], c),
                   box("side", [0, 0, (d0+d1)/4+.2], [w+.2, ln*1.6, .4], c, mode="sub", rotate=[-f, 0, 0], mirror="z")],
               at=[x, (y0+y1)/2, z], **k)

def ear(n, p, base_y, x, t, R, base_d, c=HULL, **k):
    """Clevis ear: a boss round pin p that flares down (or up) into its base at base_y."""
    y, z = p
    web = taper("web", x, t, z, base_y, y, base_d, R*1.84, c) if base_y < y else taper("web", x, t, z, y, base_y, R*1.84, base_d, c)
    return grp(n, [web, cyl("boss", [x, y, z], R, t, c, axis="x", round=.08, blend=.01)], **k)

def arm(n, p, q, w, rp, rq, waist, c=HULL, extra=(), **k):
    """Forged link p -> q in one piece: a waisted shank that swells into a boss at each joint."""
    ln = dist(p, q); h = ln/2
    return grp(n, [box("shank", [0, 0, 0], [w*.8, ln, waist], c, round=.25),
                   taper("root_p", 0, w*.86, 0, -h, -h+ln*.36, rp*1.84, waist, c, blend=.014),
                   taper("root_q", 0, w*.86, 0, h-ln*.36, h, waist, rq*1.84, c, blend=.014),
                   cyl("boss_p", [0, -h, 0], rp, w, c, axis="x", round=.08, blend=.012),
                   cyl("boss_q", [0, h, 0], rq, w, c, axis="x", round=.08, blend=.012), *extra],
               at=[0, *lerp(p, q, .5)], rotate=[math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 0, 0], **k)

def mount(p, gap, t, plate_w, plate_d, top, H, M, r=.07):
    """Cast hip mount: flat plate (machined top face at `top`) with two ears down to the hip pin p."""
    y, z = p
    H.append(grp("mount", [
        grp("flange", [box("plate", [0, 0, 0], [plate_w, .09, plate_d], HULL, round=.06),
                       box("corner", [plate_w/2, 0, plate_d/2], [.14, .4, .14], HULL, mode="sub", rotate=[0, 45, 0], mirror="xz")], at=[0, top-.045, z]),
        box("step", [0, top-.105, z], [2*(gap+t)+.06, .05, plate_d*.84], HULL, round=.2, blend=.008),
        ear("ears", p, top-.08, gap+t/2, t, plate_d*.3, plate_d*.8, mirror="x", blend=.018)]))
    M.append(cyl("mount_bolts", [plate_w/2-.07, top+.008, z], .028, .03, STEEL, round=.3, mirror="x", repeat=lin(nz=2, sz=plate_d-.16)))
    M.extend(pin("hip_pin", p, r, gap+t))

def pad(at, w, h, d, Ru, ch=.09, c=HULL, notch=0):
    """Broad foot plate (returned, to be cast with its ears) on a ribbed rubber sole, sole bottom on y = 0."""
    s = ch*2**.5
    corners = lambda col: box("clip", [w/2, .1, d/2], [s, .6, s], col, mode="sub", rotate=[0, 45, 0], mirror="xz")
    plate = grp("plate", [box("plate", [0, .045+h/2, 0], [w, h, d], c, round=.1), corners(c),
        box("bev_side", [w/2, .045+h, 0], [.075, .075, d+.2], c, mode="sub", rotate=[0, 0, 45], mirror="x"),
        box("bev_end", [0, .045+h, d/2], [w+.2, .075, .075], c, mode="sub", rotate=[45, 0, 0], mirror="z")], at=[0, 0, at])
    sole = [box("sole", [0, .032, 0], [w-.015, .064, d-.015], RUBBER, round=.04), corners(RUBBER)]
    if notch: sole.append(box("notch", [0, 0, 0], [w+.2, .07, .05], RUBBER, mode="sub", repeat=lin(nz=notch, sz=(d-.2)/(notch-1))))
    sole.append(box("groove", [0, 0, 0], [.05, .07, d+.2], RUBBER, mode="sub"))
    Ru.append(grp("sole", sole, at=[0, 0, at]))
    return plate

def clevis(n, p, base_y, gap, t, depth, M, r=.05, c=HULL):
    """Two ears cast on a pedestal at base_y, up to the pin p. Returns the shapes for the foot casting."""
    y, z = p
    M.extend(pin(n+"_pin", p, r, gap+t))
    return [box(n+"_pedestal", [0, base_y+.02, z], [2*(gap+t)+.03, .055, depth], c, round=.3, blend=.014),
            ear(n+"_ears", p, base_y+.03, gap+t/2, t, r*2, depth*.92, c, mirror="x", blend=.018)]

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


def hip_caps(x, r):
    """Machined bearing caps on both sides of a hip or knee knuckle."""
    def cap(n, p):
        return grp(n, [cyl("disc", [x, *p], r, .1, HULL_L, axis="x", round=.12),
                       cyl("groove", [x+.055, *p], r*.72, .04, DARK, axis="x", mode="sub"),
                       cyl("centre", [x+.03, *p], r*.52, .06, HULL, axis="x", round=.15)], mirror="x")
    return cap


def leg_landing_foot():
    H, F, M, Ru = [], [], [], []
    hip, ram_top = (1.52, -.16), (1.42, .1)
    a_f, a_b = (.3, .42), (.3, -.34)
    plate = pad(.05, .66, .09, 1.3, Ru, notch=8)
    H.append(grp("foot", [plate, box("grip_ribs", [0, .137, .04], [.44, .04, .05], HULL, round=.3, blend=.008, repeat=lin(nz=4, sz=.105)),
                          *clevis("front_ankle", a_f, .12, .105, .08, .32, M, r=.052),
                          *clevis("rear_ankle", a_b, .12, .15, .08, .3, M, r=.052)]))
    ln = dist(a_b, hip)
    H.append(grp("main_leg", [
        arm("strut", a_b, hip, .26, .12, .17, .15, extra=[box("pocket", [.115, -.02, 0], [.06, ln*.42, .065], HULL, mode="sub", round=.9, mirror="x")]),
        cyl("barrel", [0, *hip], .19, .34, HULL, axis="x", round=.08, blend=.02),
        arm("head", hip, lerp(hip, ram_top, .55), .13, .14, .07, .12, blend=.016),
        grp("ram_ears", [lug("cheek", hip, ram_top, .06, .17, HULL, x=.13)], mirror="x", blend=.018)]))
    H.append(hip_caps(.205, .225)("hip_cap", hip))
    mount(hip, .258, .075, .76, .42, 1.88, H, M, r=.062)
    M.extend(pin("ram_top_pin", ram_top, .045, .16))
    piston(a_f, ram_top, .105, H, M)
    g = lerp(a_f, ram_top, .62)
    hose("line", [(.1, g[0], g[1]+.02), (.2, g[0]+.05, g[1]+.12), (.22, 1.25, .2), (.17, 1.38, -.02), (.12, 1.34, -.16)], Ru, M, .026)
    return layers(H=H, F=F, M=M, Ru=Ru)


def leg_landing_skid():
    H, F, M, Ru = [], [], [], []
    w = .58
    # one runner profile: flat, a bend and a straight tip, the same thickness all along
    def end(n, z0, th, R, length, sz):
        t, y0 = .08, .06
        cy = y0+t+R; a = math.radians(th); rm = R+t/2
        ey, ez = cy-rm*math.cos(a), z0+sz*rm*math.sin(a)
        ty, tz = math.sin(a), sz*math.cos(a)
        bend = grp(n+"_bend", [cyl("outer", [0, cy, z0], R+t, w, HULL, axis="x"), cyl("inner", [0, cy, z0], R, w+.2, HULL, axis="x", mode="sub"),
                               box("from", [0, cy-.5, z0+sz*.5], [w+.2, 1, 1], HULL, mode="intersect"),
                               box("to", [0, cy-ty, z0-tz], [w+.2, 2, 2], HULL, mode="intersect", rotate=[-sz*th, 0, 0])])
        tip = box(n+"_tip", [0, ey+ty*length/2, ez+tz*length/2], [w, t, length], HULL, rotate=[-sz*th, 0, 0])
        cut = box(n+"_clip", [w/2, ey+ty*length, ez+tz*length], [.14, .5, .14], HULL, mode="sub", rotate=[0, 45, 0], mirror="x")
        return [bend, tip, cut]
    runner = grp("runner", [box("deck", [0, .1, .005], [w, .08, 1.35], HULL), *end("toe", .68, 32, .22, .2, 1), *end("heel", -.67, 24, .2, .13, -1),
                            box("tread", [0, .14, .6], [w-.2, .05, .05], DARK, mode="sub", round=.6, repeat=lin(nz=2, sz=.1)),
                            box("tread_b", [0, .14, -.58], [w-.2, .05, .05], DARK, mode="sub", round=.6, repeat=lin(nz=2, sz=.1))])
    a_f, a_b, hip, ram_top = (.34, .34), (.34, -.3), (1.32, -.2), (1.23, .07)
    H.append(grp("foot", [runner, *clevis("front_ankle", a_f, .13, .1, .08, .34, M, r=.05),
                          *clevis("rear_ankle", a_b, .13, .14, .085, .36, M, r=.055)]))
    H.append(box("rail", [w/2-.01, .11, 0], [.06, .08, 1.3], HULL_D, round=.3, mirror="x"))
    Ru.append(grp("strip", [box("rubber", [0, .035, 0], [w-.14, .07, 1.32], RUBBER, round=.1),
                            box("notch", [0, 0, 0], [w, .07, .05], RUBBER, mode="sub", repeat=lin(nz=9, sz=.14))]))
    M.append(cyl("rail_bolts", [w/2+.022, .11, 0], .02, .03, STEEL, axis="x", round=.3, mirror="x", repeat=lin(nz=5, sz=.27)))
    # welded truss brace: two chords per side, zigzag between them, one piece with the hip knuckle
    front, back = [(.38, -.22), (1.27, -.1)], [(.34, -.4), (1.29, -.3)]
    brace = [cyl("foot_node", [0, *a_b], .11, .27, HULL, axis="x", round=.1),
             cyl("barrel", [0, *hip], .17, .32, HULL, axis="x", round=.08)]
    for n, (p, q) in (("chord_f", front), ("chord_b", back)):
        brace.append(rod(n, p, q, .042, HULL, .09, mirror="x", blend=.014))
    zig = [lerp(*(back if i % 2 else front), t) for i, t in enumerate((.16, .38, .62, .86))]
    for i, (p, q) in enumerate(zip(zig, zig[1:])):
        brace.append(rod(f"diag{i}", p, q, .027, HULL, .09, mirror="x", blend=.012))
    for i, t in enumerate((.38, .86)):
        brace.append(cyl(f"tie{i}", [0, *lerp(*(back if i == 0 else front), t)], .032, .2, HULL, axis="x", blend=.012))
    brace += [arm("head", hip, lerp(hip, ram_top, .55), .12, .13, .065, .11, blend=.016),
              grp("ram_ears", [lug("cheek", hip, ram_top, .058, .16, HULL, x=.12)], mirror="x", blend=.018)]
    H.append(grp("brace", brace))
    H.append(hip_caps(.19, .2)("hip_cap", hip))
    mount(hip, .24, .07, .7, .4, 1.65, H, M, r=.058)
    M.extend(pin("ram_top_pin", ram_top, .042, .15))
    piston(a_f, ram_top, .098, H, M, mid=.55)
    g = lerp(a_f, ram_top, .62)
    hose("line", [(.09, g[0], g[1]+.02), (.18, g[0]+.04, g[1]+.12), (.2, 1.07, .16), (.16, 1.18, -.04), (.11, 1.14, -.19)], Ru, M, .025)
    return layers(H=H, F=F, M=M, Ru=Ru)


def leg_landing_armoured():
    H, F, M, Ru = [], [], [], []
    ankle, knee, hip = (.34, .12), (.76, -.3), (1.5, .24)
    r_lo, r_hi = (.3, -.53), (1.14, -.53)
    # one cast foot: centre block, two front toes, heel spur, ankle and ram ears
    plate = pad(0, .62, .11, .56, Ru, ch=.11, notch=5)
    toe = [box("toe_base", [.19, .1, .37], [.19, .13, .26], HULL, round=.15),
           box("claw", [.19, .11, .53], [.19, .12, .2], HULL, rotate=[18, 0, 0], round=.1, blend=.015),
           box("claw_top", [.19, .22, .57], [.3, .13, .34], HULL, mode="sub", rotate=[33, 0, 0], blend=.01),
           box("claw_floor", [.19, -.2, .5], [.3, .4, .5], HULL, mode="sub")]
    spur = grp("heel_spur", [box("spur", [0, .09, -.43], [.3, .14, .34], HULL, round=.15),
                             box("slope", [0, .2, -.67], [.4, .13, .3], HULL, mode="sub", rotate=[-33, 0, 0])], blend=.025)
    H.append(grp("foot", [plate, grp("toes", toe, mirror="x", blend=.025), spur,
                          *clevis("ankle", ankle, .15, .14, .085, .34, M, r=.062),
                          *clevis("ram_foot", r_lo, .14, .08, .06, .22, M, r=.038)]))
    H.append(arm("shin", ankle, knee, .2, .11, .135, .15))
    def frame_of(p, q, t):  # group placement: local y along p -> q, +z forward
        m = lerp(p, q, t)
        return {"at": [0, m[0], m[1]], "rotate": [math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 0, 0]}
    H.append(grp("shin_guard", [box("plate", [0, 0, .13], [.38, .4, .12], HULL_L, round=.1),
                                box("side_bev", [.19, 0, .19], [.1, 1, .1], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.015),
                                box("end_bev", [0, .2, .19], [1, .11, .11], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y", blend=.015),
                                box("ridge", [.0, 0, .29], [.8, 1, .2], HULL_L, mode="sub", rotate=[0, 13, 0], mirror="x", blend=.012)], **frame_of(ankle, knee, .5)))
    M.append(grp("guard_bolts", [cyl("head", [.11, .12, .178], .022, .03, STEEL, axis="z", round=.3, mirror="xy")], **frame_of(ankle, knee, .5)))
    M.extend(pin("knee_pin", knee, .066, .265))
    # one cast thigh: knee ears, spine, hip knuckle and ram ears; the armour shell bolts over it
    mid = lerp(knee, hip, .55)
    H.append(grp("thigh", [
        cyl("knee_eye", [0, *knee], .12, .44, HULL, axis="x", round=.08),
        grp("knee_ears", [lug("cheek", knee, mid, .085, .24, HULL, x=.175)], mirror="x", blend=.02),
        arm("spine", lerp(knee, hip, .35), hip, .3, .12, .17, .2, blend=.025),
        cyl("barrel", [0, *hip], .19, .42, HULL, axis="x", round=.08, blend=.025),
        grp("ram_ears", [lug("cheek", r_hi, mid, .06, .17, HULL, x=.11)], mirror="x", blend=.02)]))
    ln = .6
    H.append(grp("thigh_shell", [box("shell", [0, 0, 0], [.53, ln, .36], HULL_L, round=.08),
                                 box("bev_front", [.265, 0, .18], [.15, 1, .15], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.022),
                                 box("bev_back", [.265, 0, -.18], [.08, 1, .08], HULL_L, mode="sub", rotate=[0, 45, 0], mirror="x", blend=.022),
                                 box("bev_end", [0, ln/2, .18], [1, .17, .17], HULL_L, mode="sub", rotate=[45, 0, 0], mirror="y", blend=.022),
                                 grp("hatch_line", [box("a", [0, -.04, .19], [.28, .32, .1], DARK, round=.1), box("b", [0, .12, .19], [.15, .16, .1], DARK, round=.1)], mode="seam", blend=.01)],
                 **frame_of(knee, hip, .54)))
    M.append(grp("hatch_bolts", [cyl("head", [.1, -.16, .182], .02, .025, STEEL, axis="z", round=.3, mirror="x"),
                                 cyl("top", [0, .15, .182], .02, .025, STEEL, axis="z", round=.3)], **frame_of(knee, hip, .54)))
    H.append(hip_caps(.245, .215)("hip_cap", hip))
    mount(hip, .295, .075, .86, .46, 1.86, H, M, r=.065)
    # ram behind the knee: heel ears up to the thigh casting
    M.extend(pin("ram_top_pin", r_hi, .038, .14))
    piston(r_lo, r_hi, .072, H, M, mid=.58)
    g = lerp(r_lo, r_hi, .72)
    hose("line", [(.06, g[0], g[1]-.03), (.13, g[0]+.08, g[1]-.1), (.21, 1.34, -.4), (.21, 1.34, -.14), (.13, 1.22, -.03)], Ru, M, .025)
    return layers(H=H, F=F, M=M, Ru=Ru)


def leg_landing_folding():
    H, F, M, Ru = [], [], [], []
    ankle, knee, hip = (.34, .2), (.82, -.34), (1.5, .24)
    plate = pad(.03, .72, .11, .9, Ru, ch=.1, notch=6)
    H.append(grp("foot", [plate, *clevis("ankle", ankle, .15, .17, .085, .42, M, r=.062)]))
    def side(n, p, q, x, w, waist, h, ln):
        m = lerp(p, q, .5)
        return grp(n, [arm("plate", p, q, w, .135, .135, waist) | {"at": [x, *m]},
                       box("window", [x, *m], [.2, ln, h], HULL, mode="sub", rotate=[math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])), 0, 0], round=.9)],
                   mirror="x", blend=.016)
    H.append(grp("lower", [cyl("knee_eye", [0, *knee], .1, .2, HULL, axis="x"),
                           cyl("tie", [0, *lerp(ankle, knee, .24)], .055, .2, HULL, axis="x"),
                           side("sides", ankle, knee, .12, .08, .22, .1, .38)]))
    H.append(grp("upper", [cyl("tie", [0, *lerp(knee, hip, .76)], .08, .36, HULL, axis="x", round=.1),
                           cyl("barrel", [0, *hip], .15, .36, HULL, axis="x", round=.08),
                           side("sides", knee, hip, .215, .085, .24, .11, .42)]))
    H.append(hip_caps(.218, .17)("knee_cap", knee))
    M.extend(pin("knee_pin", knee, .055, .275))
    H.append(hip_caps(.22, .185)("hip_cap", hip))
    mount(hip, .272, .072, .8, .42, 1.82, H, M, r=.06)
    # a ram outside each link, on long pins through both
    r_lo, r_hi = lerp(ankle, knee, .46), lerp(knee, hip, .54)
    piston(r_lo, r_hi, .066, H, M, mid=.52, x=.345, mirror="x")
    M += [*pin("ram_low_pin", r_lo, .034, .39), *pin("ram_high_pin", r_hi, .034, .39)]
    g = lerp(r_lo, r_hi, .7)
    hose("line", [(.39, g[0], g[1]+.02), (.42, g[0]+.1, g[1]+.14), (.39, 1.42, .2), (.34, 1.56, .25)], Ru, M, .022)
    return layers(H=H, F=F, M=M, Ru=Ru)


def shock_coil_heavy():
    H, F, M, Ru = [], [], [], []
    low, high = .085, .815
    for n, y, d in (("low", low, 1), ("high", high, -1)):
        root = y+d*.11
        H.append(grp(f"fork_{n}", [cyl("bridge", [0, root, 0], .098, .065, HULL, round=.2),
                                   ear("cheeks", (y, 0), root, .065, .05, .08, .185, mirror="x", blend=.012)]))
        M.extend(pin(f"pin_{n}", (y, 0), .032, .09))
        F.append(cyl(f"bush_{n}", [0, y, 0], .047, .078, FRAME, axis="x", round=.15))
    for n, y, d in (("low", .23, 1), ("high", .64, -1)):
        H.append(grp(f"collar_{n}", [cyl("disc", [0, y, 0], .165, .055, HULL_L, round=.2), cyl("seat", [0, y+d*.035, 0], .135, .03, HULL),
                                     cyl("neck", [0, y-d*.04, 0], .085, .06, HULL, round=.1, blend=.01)]))
    F.append(cyl("damper_body", [0, .355, 0], .068, .24, FRAME, round=.05))
    F.append(cyl("damper_gland", [0, .48, 0], .08, .045, DARK, round=.2))
    M.append(cyl("damper_rod", [0, .56, 0], .04, .22, STEEL))
    # the coil: tilted turns seated on both collars (a helix spline renders many times slower)
    turn = {"name": "turn", "preset": "torus", "at": [0, 0, 0], "major": .116, "minor": .023, "blend": .004, "color": STEEL, "rotate": [0, 0, 6]}
    M.append(grp("coil", [turn], at=[0, .45, 0], repeat=lin(ny=6, sy=.065)))
    # notched adjusting ring above the upper collar
    M.append(grp("adjuster", [cyl("ring", [0, 0, 0], .138, .036, STEEL, round=.1),
                              box("notch", [0, 0, 0], [.03, .1, .03], STEEL, mode="sub", repeat=rad(10, .138))], at=[0, .685, 0]))
    # gas reservoir: one turned bottle, two split clamps cast as one bracket with their tie bar
    H.append(lathe("reservoir", [.222, .43, 0], [[0, -.175], [.04, -.165], [.055, -.13], [.055, .1], [.04, .14], [.022, .155]], HULL_L))
    H.append(grp("bracket", [cyl("tie", [.118, .42, 0], .022, .24, FRAME),
                             box("arm_low", [.125, .31, 0], [.14, .04, .07], FRAME, round=.2, blend=.012),
                             box("arm_high", [.12, .50, 0], [.13, .04, .07], FRAME, round=.2, blend=.012),
                             cyl("band_low", [.222, .31, 0], .068, .036, FRAME, round=.2, blend=.01),
                             cyl("band_high", [.222, .50, 0], .068, .036, FRAME, round=.2, blend=.01)]))
    hose("gas_line", [(.222, .59, 0), (.228, .67, 0), (.17, .715, 0), (.095, .705, 0)], Ru, M, .018)
    return layers(H=H, F=F, M=M, Ru=Ru)


ABOUT = {
    "leg_landing_foot": "Hydraulic landing leg on a long foot. one shared ribbed sole, forged, pocketed rear strut with hip knuckle and ram ears, cast foot with ankle ears, ram from the front ankle to a fork on the hip head, hose from the barrel to the hip. Mounts by the bolted plate on top; moves in the y-z plane.",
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
