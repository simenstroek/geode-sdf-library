"""ev2 repair batch r5: second round for six weak pieces. python tools/designs/ev2_r5.py [id ...]  (writes candidates/c02.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
import ev2_b36 as C
import ev2_b37 as N
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

r4 = lambda v: [round(float(q), 4) for q in v]
sin, cos, pi = math.sin, math.cos, math.pi


def spl(n, pts, c, **k):
    return {"name": n, "points": [r4(p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": k.pop("blend", 0), **k}


def rod(n, a, b, r, c, **k):
    return {"name": n, "brush": "cylinder", "from": r4(a), "to": r4(b), "radius": round(r, 4), "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}


def ell(n, at, size, c, **k): return ball(n, r4(at), r4(size), c, **k)


def cm(n, shapes, rough=.7, metal=0, k=1.0):
    return L(n, [grp(n + "_cm", shapes, size=round(.01 * k, 5))], rough, metal)


def write(folder, about, tg, layers):
    p = ROOT / folder / "candidates" / "c02.json"
    tg["layers"] = {l["name"]: tg["layers"][l["name"]] for l in layers}
    json.dump({"about": about, "tags": tg, "layers": layers}, open(p, "w"), indent=1, default=float)
    print(folder, "c02")


def old_tags(folder):
    return json.loads((ROOT / folder / "candidates/c01.json").read_text(encoding="utf-8"))["tags"]


# ------------------------------------------------------------------ sandpaper (cm)
def sandpaper():
    GR, TAN = "#96573f", "#dcb273"
    W, Z, R, T = 23.0, 14.0, 26.0, .17
    h = 49 / (2 * R); y0 = h + T
    low, high = y0 - h + R, y0 + h - R          # centres of the trough and crest arcs
    def shell(n, cy, zc, r0, r1, c, zlo, zhi):
        return grp(n, [cyl("o", [0, cy, zc], r1, W, c, axis="x"), cyl("i", [0, cy, zc], r0, W + 2, c, axis="x", mode="sub"),
                       box("keep", [0, y0, (zlo + zhi) / 2], [W, 2 * h + 2 * T + .1, zhi - zlo], c, mode="intersect")])
    corner = 9.5
    def cut(c):     # the corner beyond the fold line
        s = 20.0; d = (s / 2) / math.sqrt(2) * 1.0
        mx, mz = W / 2 - corner / 2, Z - corner / 2; u = 1 / math.sqrt(2)
        return grp("corner_off", [box("cut", [0, 0, 0], [s, 20, s], c)], at=r4([mx + u * s / 2, y0, mz + u * s / 2]), rotate=[0, -45, 0], mode="sub")
    paper = [grp("sheet", [shell("trough", low, -7, R, R + T, TAN, -Z, .02), shell("crest", high, 7, R - T, R, TAN, -.02, Z), cut(TAN)])]
    grit = [grp("sheet", [shell("trough", low, -7, R - T, R + .01, GR, -Z, .02), shell("crest", high, 7, R - .01, R + T, GR, -.02, Z), cut(GR)])]
    half = corner / math.sqrt(2)                  # half length of the fold, also the height of the corner triangle
    th = math.radians(158); Rc = half / th
    W_ = 2 * Rc * sin(th / 2)                     # chord of the curl
    def flap(n, r0, r1, c, inset=0.0):
        # local: x = outward to the corner, z = along the fold, y up; the curl's axis runs along z at height Rc
        shellkids = [cyl("o", [0, Rc, 0], r1, 2 * half + .2, c, axis="z"), cyl("i", [0, Rc, 0], r0, 2 * half + 2, c, axis="z", mode="sub")]
        # prism along the normal of the chord: a triangle in (along fold, along chord), tip at the far end
        L_ = math.hypot(W_, half)
        def edge(sg):
            ang = math.degrees(math.atan2(half, W_))
            nx, nz = half / L_, sg * W_ / L_
            mx, mz = W_ / 2, sg * half / 2
            return box(f"e{sg}", r4([mx + nx * 6, 0, mz + nz * 6]), [30, 30, 12], c, rotate=[0, round(math.degrees(math.atan2(nx, nz)), 2), 0], mode="sub")
        tri = [box("base", r4([W_ / 2 + .1, -14.6, 0]), r4([W_ + .2 - 0, 30, 2 * half - 2 * inset]), c), edge(1), edge(-1)]
        prism = grp("tri", tri, rotate=r4([0, 0, math.degrees(th / 2)]), mode="intersect")
        return grp(n, shellkids + [prism])
    def fold(n, kid):
        mx, mz = W / 2 - corner / 2, Z - corner / 2
        yy = y0 + h - .2
        return grp(n, [grp("tilt", [kid], rotate=[2.5, 0, -2.5])], at=r4([mx - .03, yy, mz - .03]), rotate=[0, -45, 0])
    paper.append(fold("curl", flap("back", Rc, Rc + T, TAN)))
    grit.append(fold("curl", flap("face", Rc - T, Rc + .01, GR, .12)))
    tg = old_tags("everyday/props/tools/sandpaper")
    tg["layers"] = {"Paper": {"material": "paper"}, "Sand": {"material": "abrasive"}}
    write("everyday/props/tools/sandpaper", "Sheet of sandpaper with a gentle wave along its length, red-brown grit up, one corner curled back to show the tan paper.",
          tg, [cm("Paper", paper, .85), cm("Sand", grit, 1)])


# ------------------------------------------------------------------ bicycle helmet (cm)
def bicycle_helmet():
    BL, BK, DK, RIM, VC = "#2a84dc", "#2b2e33", "#202227", "#30343b", "#454a52"
    Y = 11.0                                       # height of the rim above the ground (the buckle)
    def body(n, c, g, **k):
        return grp(n, [ell("dome", [0, Y + 1.0, 1.0], [21 + 2 * g, 27 + 2 * g, 24.5 + 2 * g], c),
                       ell("tail", [0, Y + 2.8, -5.2], [17 + 2 * g, 15 + 2 * g, 19.5 + 2 * g], c, blend=1.6)], **k)
    def under(c, up=0.0):
        """Everything below the rim: rises to the forehead in front and a little to the tail."""
        def plane(n, a, b):     # cut below the line a -> b given as (z, y)
            dz, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dz, dy); ang = math.degrees(math.atan2(dy, dz))
            nz, ny = -dy / l, dz / l; mz, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            return box(n, r4([0, Y + up + my - ny * 20, mz - nz * 20]), [60, 40, 60], c, rotate=[round(-ang, 2), 0, 0])
        return [grp("front_cut", [plane("f", (-4, 0), (13, 3.6)), box("only", [0, Y, 17], [60, 60, 42], c, mode="intersect")], mode="sub"),
                grp("rear_cut", [plane("r", (-15, 3.4), (-4, 0)), box("only", [0, Y, -25], [60, 60, 42.8], c, mode="intersect")], mode="sub")]
    def slot(n, a, w, z, ln):
        return grp(n, [ell("s", [0, 13, 0], [w, 22, ln], BL)], at=[0, Y - .5, z], rotate=[0, 0, a], mode="sub")
    def wedge(n, a, w, z, ln, c):
        return grp(n, [ell("s", [0, 13, 0], [w, 22, ln], c)], at=[0, Y - .5, z], rotate=[0, 0, a])
    slots = [(0, 2.4, -2.0, 19), (28, 2.4, -2.2, 19), (-28, 2.4, -2.2, 19), (57, 2.3, -2.6, 16), (-57, 2.3, -2.6, 16)]
    ribs = grp("ribs", [body("over", "#4a9ce8", .45),
                        grp("where", [wedge(f"w{i}", a, 2.1, -1.0, ln, "#4a9ce8") for i, (a, ln) in enumerate([(14, 29), (-14, 29), (42.5, 29), (-42.5, 29)])], mode="intersect"),
                        *under("#4a9ce8", .9)], blend=.5)
    shell = [body("outer", BL, 0), ribs, body("inner", DK, -1.3, mode="sub"), *under(BL, .9)]
    shell += [slot(f"vent{i}", a, w, z, ln) for i, (a, w, z, ln) in enumerate(slots)]
    foam = [body("outer", BK, -1.25), body("inner", "#33363b", -2.5, mode="sub"), *under(BK, .1)]
    rim = [grp("rim", [body("o", RIM, .12), body("i", RIM, -1.5, mode="sub"), *under(RIM),
                       grp("band", [*[x for x in [body("top", RIM, 2)]], *under(RIM, 1.7)], mode="sub")])]
    # visor: a thin curved peak that carries the dome on forward
    vis = [ell("o", [0, Y + .3, 4.0], [20.6, 11.0, 28.0], VC), ell("i", [0, Y - .35, 3.8], [20.0, 10.6, 27.6], VC, mode="sub"),
           box("front_only", [0, Y + 9, 19], [40, 14.0, 17], VC, mode="intersect", rotate=[8, 0, 0]),
           body("head", VC, -.6, mode="sub")]
    visor = [grp("visor", vis)]
    def strap(n, a, b): return rod(n, a, b, .55, RIM, round=.6)
    J = (5.6, Y - 4.6, 3.2)
    straps = [grp("straps", [strap("front", (9.0, Y + 2.4, 4.2), J), strap("rear", (8.6, Y + 2.4, -5.5), J), strap("low", J, (1.6, 1.1, 3.8))], mirror="x"),
              box("adjuster", list(J), [1.5, 2.2, 2.2], "#1d1e21", round=.5, mirror="x")]
    buckle = [box("buckle", [0, 1.1, 3.8], [4.2, 2.2, 2.0], "#1d1e21", round=.6), box("clip", [0, 1.1, 4.7], [1.7, 1.7, .9], "#d0452c", round=.4)]
    dial = [spl("harness", [(8.6, Y + 2.4, -6.0, .75), (5.0, Y + 1.2, -10.4, .75), (0, Y + 1.4, -11.6, .75)], BK, mirror="x"),
            cyl("wheel", [0, Y + 1.4, -12.2], 1.9, 1.3, "#1d1e21", axis="z", round=.4)]
    tg = old_tags("everyday/props/toys/bicycle_helmet")
    tg["sockets"] = {"worn": {"fits": "head", "at": [0, round((Y + 3.8) * .00955, 3), .004], "size": .162}}
    write("everyday/props/toys/bicycle_helmet", "Streamlined blue cycling helmet: deep shell with five long vents between raised ribs, blunt tail, short grey peak, dark liner, straps and chin buckle.",
          tg, [cm("Plastic", shell, .25, k=.955), cm("Foam", foam, .85, k=.955), cm("Plastic_trim", rim + visor + buckle + dial, .45, k=.955), cm("Cloth", straps, .9, k=.955)])


# ------------------------------------------------------------------ pinata (cm)
def pinata():
    PI, BL, YE, PU, OR, WH, BK, BR = "#ee5c9f", "#2fb3d8", "#f6c22d", "#9457b4", "#f48a28", "#f6f3ea", "#1c1a1c", "#8a5530"
    def skirt(n, x, z, y0, y1, a, b, col, flare=1.2, tooth=2.0, yaw=0, pitch=0):
        """One flared paper ring (half sizes a across, b along) with a deeply notched lower edge: two turned ends and a straight middle."""
        h = y1 - y0; r0, r1 = a - .25, a + flare; e = max(0.0, b - a)
        cone = lambda nm, zz: lathe(nm, [0, 0, zz], [[0, 0], [r1, .03], [r1 - .12, .4], [r0, h - .03], [0, h]], col)
        kids = [cone("end_f", e)]
        if e > .2:
            ang = math.degrees(math.atan2(r1 - r0, h - .4)); ca = cos(math.radians(ang))
            mid = [box("m", [0, h / 2, 0], r4([2 * r1 - .1, h, 2 * e]), col),
                   box("slant", r4([(r1 + r0) / 2 + 4 * ca, (h + .4) / 2, 0]), r4([8, 3 * h, 2 * e + 2]), col, rotate=[0, 0, round(ang, 2)], mode="sub"),
                   box("slant2", r4([-((r1 + r0) / 2 + 4 * ca), (h + .4) / 2, 0]), r4([8, 3 * h, 2 * e + 2]), col, rotate=[0, 0, round(-ang, 2)], mode="sub")]
            kids += [cone("end_b", -e), grp("middle", mid)]
        # points at equal steps round the edge
        arc = pi * r1; per = 2 * arc + 4 * e; m = max(7, round(per / tooth))
        for j in range(m):
            u = per * (j + .5) / m
            if u < arc: t = u / r1; px, pz = r1 * cos(t), e + r1 * sin(t)
            elif u < arc + 2 * e: px, pz = -r1, e - (u - arc)
            elif u < 2 * arc + 2 * e: t = pi + (u - arc - 2 * e) / r1; px, pz = r1 * cos(t), -e + r1 * sin(t)
            else: px, pz = r1, -e + (u - 2 * arc - 2 * e)
            kids.append(ell(f"n{j}", [px, -.1, pz], [per / m * .8, min(3.6, h * 1.25), per / m * .8], col, mode="sub"))
        return grp(n, kids, at=[x, y0, z], rotate=[pitch, yaw, 0])
    paper = []
    # body: plump barrel, lengthwise along z
    bz = -3.5
    for i, (y0, y1, a, b, col) in enumerate([(14.3, 17.4, 5.8, 11.3, YE), (16.8, 20.0, 7.0, 12.8, PI), (19.4, 22.6, 7.5, 13.4, PI), (22.0, 25.2, 7.4, 13.3, BL), (24.6, 27.6, 6.7, 12.5, PI), (27.0, 29.6, 5.3, 11.0, YE)]):
        paper.append(skirt(f"body{i}", 0, bz, y0, y1, a, b, col, flare=1.0, tooth=2.3))
    paper.append(ell("back", [0, 28.6, bz], [9.6, 4.0, 20.5], PI))
    paper.append(ell("belly", [0, 17.0, bz], [10.4, 5.6, 21], YE))
    # legs: straight and stout
    for i, (x, z) in enumerate([(4.3, 5.2), (-4.3, 5.2), (4.3, -12.0), (-4.3, -12.0)]):
        for j, col in enumerate([PU, BL, YE, YE]):
            y0 = j * 4.05
            paper.append(skirt(f"leg{i}_{j}", x, z, y0, y0 + 4.7, 2.75, 2.75, col, flare=1.0, tooth=2.0))
    # neck: rings leaning forward up to the head
    for i, (y, z, a, b, col) in enumerate([(26.5, 6.0, 5.2, 5.6, PI), (29.0, 7.2, 4.8, 5.1, BL), (31.5, 8.4, 4.5, 4.7, PU), (34.0, 9.6, 4.4, 4.6, PI)]):
        paper.append(skirt(f"neck{i}", 0, z, y, y + 3.5, a, b, col, flare=1.1, tooth=2.0))
    # head
    paper.append(ell("skull", [0, 41.0, 10.8], [10.6, 11.0, 11.0], YE))
    paper.append(skirt("jowl", 0, 10.8, 36.0, 39.4, 4.6, 4.9, YE, flare=.55, tooth=1.4))
    paper.append(skirt("brow", 0, 10.6, 44.1, 46.4, 4.0, 4.1, BL, flare=.75, tooth=1.3))
    paper.append(ell("crown", [0, 45.7, 10.5], [7.6, 3.0, 7.8], BL, blend=0))
    # long deep muzzle: yellow, blunt orange end
    paper.append(rod("muzzle", (0, 40.6, 13.0), (0, 38.9, 20.6), 3.9, "#f7c93a", round=.55))
    paper.append(rod("muzzle_end", (0, 39.2, 19.3), (0, 38.3, 23.4), 3.85, OR, round=.7))
    paper.append(ell("nostril", [1.45, 39.0, 23.25], [1.2, 1.9, .8], "#5f2c0e", mirror="x"))
    paper.append(rod("noseband", (0, 39.37, 18.55), (0, 39.0, 20.2), 4.12, BR, round=.3))
    paper.append(rod("strap", (3.75, 39.4, 19.0), (5.0, 43.5, 10.5), .55, BR, mirror="x"))
    # eyes on the sides
    paper.append(grp("eye", [ell("white", [5.05, 42.7, 13.0], [1.3, 3.9, 3.6], WH), ell("pupil", [5.62, 42.6, 13.35], [.7, 2.6, 2.3], BK), ball("glint", [5.95, 43.2, 13.75], .7, WH)], mirror="x"))
    # tall ears in three flared pieces
    for sx in (-1, 1):
        kids = [skirt("e0", 0, 0, -.5, 4.6, 2.0, 1.25, YE, flare=.65, tooth=1.15), skirt("e1", 0, 0, 3.8, 8.0, 1.9, 1.1, BL, flare=.65, tooth=1.1),
                skirt("e2", 0, 0, 7.0, 10.6, 1.7, 1.0, PI, flare=.6, tooth=1.05), ell("tip", [0, 11.0, 0], [3.4, 6.2, 2.0], PI)]
        paper.append(grp("ear_l" if sx < 0 else "ear_r", kids, at=[sx * 2.8, 44.6, 9.2], rotate=[-6, 0, -sx * 14]))
    # saddle cloth
    paper += [box("saddle", [0, 30.2, -5.0], [9.4, 1.6, 10.0], BL, round=.8),
              box("flap", [6.1, 28.0, -5.0], [1.5, 6.0, 8.6], BL, round=.7, rotate=[0, 0, 26], mirror="x"),
              ell("fringe", [7.6, 25.3, -5.0], [1.5, 2.6, 1.9], WH, mirror="x", repeat=lin(1, 1, 3, 0, 0, 2.7)),
              box("patch", [0, 31.0, -5.0], [6.0, .9, 6.0], PI, round=.6), box("stripe", [0, 31.35, -5.0], [6.3, .5, 1.3], YE, round=.6)]
    # tail strands
    for i, (col, dx) in enumerate(zip([OR, BL, PI, YE, PU, "#4fbf78"], [-2.8, -1.7, -.6, .6, 1.7, 2.8])):
        a = (dx * .3, 26.6, -15.5); m = (dx * .8, 25.0 - abs(dx) * .3, -20.0 - (i % 2) * .6); b = (dx * 1.5, 15.5 + (i % 3) * 1.5, -21.3 - (i % 2) * .8)
        paper += [rod(f"tail{i}a", a, m, .6, col, round=.8), rod(f"tail{i}b", m, b, .55, col, round=.8)]
    cord = [spl("loop", [(0, y, z, .42) for y, z in ((29.6, -.4), (38, -2.8), (48, -2.9), (52.5, -.6), (48, 1.6), (38, 1.2), (29.6, -.2))], "#c8a46e"),
            ball("knot", [0, 29.9, -.4], 1.5, "#c8a46e")]
    tg = old_tags("everyday/props/toys/pinata")
    tg["sockets"] = {"head": {"takes": "head", "at": [0, .452, .11], "size": .098}}
    write("everyday/props/toys/pinata", "Donkey pinata: plump barrel and stout legs in flared skirts of coloured crepe paper, long blunt muzzle with orange nose and brown noseband, tall ears, saddle cloth, rainbow tail and hanging cord.",
          tg, [cm("Paper", paper, .9), cm("Rope", cord, .9)])


# ------------------------------------------------------------------ cabbage (cm)
def cabbage():
    unit = lambda v: [q / math.sqrt(sum(x * x for x in v)) for q in v]
    add = lambda *vs: [sum(q) for q in zip(*vs)]
    mul = lambda v, f: [q * f for q in v]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    def slerp(a, b, t):
        w = math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, b)))))
        if w < 1e-4: return a
        return add(mul(a, sin((1 - t) * w) / sin(w)), mul(b, sin(t * w) / sin(w)))
    C_ = [0, 9.7, 0]
    on = lambda c, r, d, rr: [*add(c, mul(d, r)), rr]
    def veins(n, c, r, d, down, up, col, count=2, thick=.3, spread=36):
        """Midrib from near `down` to near `up` through d, with side veins, lying on the sphere (c, r)."""
        a, b = slerp(d, down, .75), slerp(d, up, .62)
        path = lambda u: slerp(a, d, u * 2) if u < .5 else slerp(d, b, u * 2 - 1)
        out = [spl("midrib", [on(c, r, path(0), thick * 1.5), on(c, r, path(.25), thick * 1.3), on(c, r, path(.5), thick * 1.1), on(c, r, path(.75), thick * .8), on(c, r, path(1), thick * .4)], col)]
        for j, u in enumerate((.3, .56)[:count]):
            p = path(u); q = path(u + .08); t = unit(add(q, mul(p, -1))); s = unit(cross(p, t))
            for sg in (1, -1):
                w = math.radians(spread - 6 * j)
                e = unit(add(mul(p, cos(w)), mul(unit(add(mul(s, sg), mul(t, .9))), sin(w))))
                out.append(spl(f"vein{j}{sg}", [on(c, r, p, thick * .7), on(c, r, slerp(p, e, .55), thick * .5), on(c, r, e, thick * .2)], col))
        return grp(n, out)
    Y_ = [0, 1, 0]; DOWN = [0, -1, 0]
    head = [ball("core", C_, 14.2, "#c8e28a")]
    leaves = [((-.4, .75, -.45), 82, "#a9cf66", 7.3), ((0, -.05, -1), 108, "#a2c962", 7.5), ((-1, .15, -.15), 74, "#b4d872", 7.75),
              ((-.6, -.5, .62), 86, "#bedd80", 8.05), ((.85, -.2, .36), 84, "#aed36a", 8.35)]
    for i, (d, th, col, r) in enumerate(leaves):
        d = unit(d); th = math.radians(th); m = 2 * r * sin(th / 2)
        mask = lambda c, g=0.0, mm=m: ball("mask", r4(add(C_, mul(d, r))), round(2 * (mm + g), 3), c, mode="intersect")
        head.append(grp(f"leaf{i}", [ball("s", C_, round(2 * r, 3), col), mask(col)]))
        head.append(grp(f"edge{i}", [ball("o", C_, round(2 * r + .4, 3), "#d9eda4"), ball("i", C_, round(2 * r - .6, 3), "#d9eda4", mode="sub"), mask("#d9eda4", .06),
                                     ball("in", r4(add(C_, mul(d, r))), round(2 * (m - .45), 3), "#d9eda4", mode="sub")], blend=.12))
    # midribs and side veins on the two leaves in front and the two at the sides
    for i, (mid_d, dn, up, r, mleaf) in enumerate([((-.45, -.15, .88), (-.1, -1, .35), (-.95, .45, .35), 8.05, 3), ((.75, .1, .66), (.3, -1, .4), (.3, .9, .35), 8.35, 4),
                                                   ((-1, .2, -.1), (-.2, -1, 0), (-.4, .9, -.1), 7.75, 2), ((.05, .1, -1), (0, -1, -.2), (.1, .9, -.4), 7.5, 1)]):
        d = unit(leaves[mleaf][0]); m = 2 * r * sin(math.radians(leaves[mleaf][1]) / 2)
        vg = veins("v", C_, r + .06, unit(mid_d), unit(dn), unit(up), "#eaf6c4", count=2 if i < 2 else 1, thick=.3, spread=44)
        head.append(grp(f"veins{i}", [vg, grp("on", [ball("m", r4(add(C_, mul(d, r))), round(2 * (m - .5), 3), "#eaf6c4")], mode="intersect")]))
    # outer leaves: each a shallow cup of its own, hinged at the foot and leaning open
    outer = []
    R, c = 9.4, [0, 9.8, 0]; pivot = [0, 1.2, 3.0]
    local = lambda p: r4(add(p, mul(pivot, -1)))
    for i, (az, th, tilt, col) in enumerate([(5, 50, 22, "#74b355"), (76, 62, 15, "#62a24b"), (148, 74, 10, "#589847"), (217, 72, 14, "#6cad50"), (291, 60, 18, "#5e9e49")]):
        d = unit([0, -.55, .84]); th_ = math.radians(th); m = 2 * R * sin(th_ / 2)
        leaf = [grp("cup", [ball("o", local(c), 2 * R, col), ball("i", local(add(c, [0, .2, -.15])), R * 2 - 1.3, col, mode="sub"),
                            ball("mask", local(add(c, mul(d, R))), round(2 * m, 3), col, mode="intersect")])]
        e1 = unit(add(Y_, mul(d, -d[1]))); e2 = unit(cross(d, e1)); pts = []
        for j in range(7):
            phi = math.radians(-90 + 30 * j)
            p = add(mul(d, cos(th_)), mul(add(mul(e1, cos(phi)), mul(e2, sin(phi))), sin(th_)))
            wav = 1.3 if j % 2 else -.2
            pts.append([*local(add(c, mul(p, R - .35 + wav), [0, wav * .5, 0])), .26 if j in (0, 6) else .4])
        leaf.append(spl("rim", pts, "#88c064", blend=.9))
        top = add(mul(d, cos(th_ - .12)), mul(e1, sin(th_ - .12)))
        vg = veins("v", local(c), R + .08, unit(slerp(unit([0, -1, .25]), unit(top), .62)), unit([0, -1, .1]), unit(top), "#c2e09a", count=2, thick=.3, spread=46)
        leaf.append(grp("veins", [vg, grp("on", [ball("m", local(add(c, mul(d, R))), round(2 * m - .8, 3), "#c2e09a")], mode="intersect")]))
        outer.append(grp(f"outer{i}", [grp("hinge", leaf, at=pivot, rotate=[tilt, 0, 0])], rotate=[0, az, 0]))
    stalk = cyl("stalk", [0, 1.4, 0], 3.1, 2.6, "#c2d896", round=.6)
    tg = old_tags("food/props/food/cabbage")
    write("food/props/food/cabbage", "Green cabbage: a pale heart of broad wrapped leaves with raised edges and veins, ringed by open dark leaves with wavy curled rims.",
          tg, [cm("Vegetable", [grp("head", head), grp("outer", outer), stalk], .6)])


# ------------------------------------------------------------------ collie (decimetres)
def dog_collie():
    B, T, M, A = C.B, C.T, C.M, C.A
    tan, dk, wh, md, lt = "#e7a04c", "#6a452c", "#fbf8f0", "#b9712f", "#f6c884"
    core = [B("body_chest", (0, 4.6, 1.5), (2.6, 3.3, 3.2), tan), T("body_barrel", [(0, 4.65, 1.4, 1.40), (0, 4.7, -.6, 1.22), (0, 4.65, -2.4, 1.24)], tan, .6), B("body_hip", (0, 4.65, -2.6), (2.5, 2.7, 2.6), tan, .4),
            T("body_neck", [(0, 5.3, 2.3, 1.15), (0, 6.8, 3.35, .74)], tan, .55)]
    hc = A([0, 7.3, 3.6])
    head = [B("head_skull", hc, (1.7, 1.55, 1.75), tan, .25), B("head_cheek", (.40, 7.05, 3.95), (.9, .92, 1.25), tan, .3, mirror="x"),
            T("head_muzzle", [(0, 7.12, 4.0, .56), (0, 6.94, 5.0, .35), (0, 6.86, 5.75, .25)], tan, .3), T("head_jaw", [(0, 6.62, 4.0, .32), (0, 6.27, 5.3, .16)], tan, .1)]
    cl, paws = C.legs(tan, .92, [(4.4, 2.0), (2.9, 1.65), (1.1, 2.0), (.4, 2.1)], [(4.7, -2.6), (3.0, -1.85), (1.5, -3.25), (.4, -2.9)], [.75, .50, .33, .34], [.95, .62, .33, .34], .95, step=(.7, .9), thigh=(1.15, 2.3), pc=wh)
    tailp = [(0, 4.9, -3.5, .45), (0, 3.5, -4.75, .95), (0, 2.15, -5.2, 1.0), (0, 1.3, -6.2, .28)]
    tail = [T("tail", tailp, tan, .4)]
    for i, (x, y, z, y1, z1) in enumerate(((0, 2.9, -4.9, 1.6, -4.7), (0, 2.2, -5.3, .9, -5.3), (.3, 2.6, -5.0, 1.45, -5.15))):
        tail.append(T(f"tail_lock{i}", [(x, y, z, .55), (x, (y + y1) / 2, (z + z1) / 2 - .1, .36), (x, y1, z1, .06)], tan, .3, mirror="x" if x else None))
    # ruff: one huge white collar that stands out all round neck and chest
    ruff = [B("ruff_main", (0, 5.2, 2.55), (3.9, 3.7, 2.7), wh, .5), M("ruff_up", (0, 5.0, 2.9), (0, 6.9, 3.15), 2.4, 1.6, wh, .4, long=1.15),
            B("ruff_bib", (0, 3.85, 2.75), (2.5, 2.5, 1.9), wh, .4), M("ruff_side", (1.05, 6.4, 2.7), (1.45, 4.1, 2.35), 1.0, 1.6, wh, .3, long=1.2, mirror="x")]
    mane = [B("body_mane", (0, 6.0, 1.9), (3.0, 2.4, 2.6), tan, .5), M("body_nape", (0, 6.9, 2.95), (0, 5.9, .6), 1.5, 1.2, tan, .4, long=1.15)]
    def lock(n, a, b, r, c, bend=(0, 0, 0), blend=.22, mirror="x"):
        m = [(p + q) / 2 + s for p, q, s in zip(a, b, bend)]
        return T(n, [(*a, r), (*m, r * .68), (*b, .13)], c, blend, mirror=mirror if a[0] else None)
    # locks that end the ruff in points
    for i, (a, b) in enumerate((((0, 3.7, 3.0), (0, 2.25, 3.05)), ((.55, 3.9, 2.9), (.72, 2.55, 2.85)), ((1.15, 4.3, 2.65), (1.45, 3.0, 2.4)), ((1.55, 5.0, 2.3), (1.95, 3.85, 1.65)))):
        ruff.append(lock(f"ruff_lock{i}", a, b, .55, wh, (.06 if a[0] else 0, 0, .08), .28))
    # skirt along flanks and belly, to half the leg
    skirt = [B("body_under", (0, 3.65, -.2), (2.3, 1.7, 4.6), tan, .5), M("body_side", (1.05, 4.3, 1.1), (1.05, 4.25, -2.3), .75, 1.7, tan, .4, long=1.2, mirror="x")]
    for i, (z, y1, x) in enumerate(((1.35, 2.5, 1.12), (.45, 2.15, 1.18), (-.5, 2.35, 1.16), (-1.4, 2.1, 1.14))):
        skirt.append(lock(f"body_fr{i}", (x * .8, 4.2, z + .1), (x * 1.22, y1, z - .75), .76, tan, (.22, 0, 0), .2))
    # feathered thighs and forelegs
    feather = [M("body_pants", (.78, 4.9, -3.05), (.9, 2.75, -3.35), 1.25, 1.75, tan, .4, long=1.15, mirror="x")]
    for i, (a, b) in enumerate((((.85, 4.6, -3.4), (.95, 2.9, -4.0)), ((.95, 3.8, -3.2), (1.05, 2.0, -3.6)), ((.9, 3.6, -2.6), (1.05, 2.15, -2.95)))):
        feather.append(lock(f"body_pant{i}", a, b, .55, tan, (0, 0, -.1), .3))
    # ears: small, upright, tips folded forward
    ears = [C.pointed_ear((.54, 7.85, 3.35), [8, 8, -22], .92, .82, md, "#5d3426")]
    tips = [M("head_tip", (.82, 8.56, 3.47), (1.0, 8.34, 3.95), .46, .22, dk, .08, mirror="x")]
    for i, (a, b) in enumerate((((.55, 7.0, 3.7), (1.15, 6.25, 3.0)), ((.6, 6.7, 3.6), (1.0, 5.8, 3.25)))):
        ears.append(lock(f"head_tuft{i}", a, b, .34, tan, (.08, 0, 0), .15))
    for i, (a, b) in enumerate((((.6, 6.9, 2.6), (1.35, 5.95, 1.0)), ((.4, 7.0, 2.4), (.85, 6.3, .5)))):
        mane.append(lock(f"body_mane_lock{i}", a, b, .62, tan, (0, .1, 0), .18))
    sable = C.patches("sable", mane + core, [B("s", (1.3, 5.7, 1.35), (1.7, 2.6, 1.7), md, mirror="x"), B("s2", (0, 6.6, 1.4), (2.4, 1.5, 2.2), md)], "#8a5426", .02, blend=.3, only=["body_m", "body_n", "body_c"])
    mask = C.patches("mask", head, [B("m", (.70, 7.55, 3.7), (.9, 1.2, 1.7), dk, mirror="x")], md, .012, blend=0)
    white = C.patches("white", core + cl + head, [B("collar", (0, 5.9, 2.9), (4, 2.3, 1.7), wh, rotate=[35, 0, 0]), box("socks", [0, .95, 0], [5, 2.1, 10], wh, round=.3),
                      B("blaze_m", (0, 6.85, 5.5), (.95, 1.0, 1.25), wh), T("blaze", [(0, 7.35, 5.05, .2), (0, 8.0, 4.35, .1), (0, 8.25, 3.7, .07)], wh), B("chin", (0, 6.35, 4.85), (.75, .55, 1.4), wh)],
                      wh, .028, blend=.06, only=["body_c", "body_n", "leg", "head_"])
    cream = C.patches("cream", core + skirt + feather, [B("thigh", (1.2, 2.6, -3.8), (2.0, 2.4, 2.2), lt, mirror="x"), B("flank", (1.3, 2.5, -.3), (1.6, 1.5, 4.4), lt, mirror="x"),
                      B("cheek", (1.4, 2.6, -.9), (1.6, 1.6, 1.6), lt, mirror="x"), B("tips", (1.4, 2.3, 1.0), (1.6, 1.8, 1.8), lt, mirror="x")], lt, .016, blend=.25, only=["body"])
    tip = C.patches("tip", tail, [B("t", (0, .85, -5.9), 2.7, wh)], wh, .014, blend=0)
    nose = [B("nose", (0, 6.91, 6.0), (.42, .34, .30), "#1d1715", .03)]
    inner = [B("maw", (0, 6.6, 4.65), (.5, .4, 1.2), "#5a2424")]
    tongue = [M("tongue", (0, 6.5, 4.7), (0, 6.24, 5.45), .40, .19, "#e07a82", long=1.2)]
    eyes = C.eye(head, hc, 29, 11, .15, "#6a3c14", sink=.55)
    mouth = [C.mouthline(head, [(5.75, 6.72), (5.1, 6.70), (4.5, 6.8)], r=.04)]
    coat = [*core, *skirt, *feather, *mane, *cl, *head, *ears, *tips, *ruff, *tail, mask, sable, cream, white, tip, *paws]
    layers = [("Meat", "meat", C.inflate([x for x in core + head if "size" not in x or min(x["size"]) > .7], -.25, "#a8443c"), .6), ("Fur", "fur", [grp("coat", coat)], .85),
              ("Skin", "skin", nose + mouth + inner + tongue, .45), ("Eyes", "obsidian", eyes, .12)]
    solid = lambda sh: [({**x, "children": solid(x["children"])} if "children" in x else x) for x in sh if x["name"] != "spots"]
    lo, hi = zip(*[C.bounds(solid(l[2])) for l in layers]); lo, hi = C.np.min(lo, 0), C.np.max(hi, 0)
    off = A([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])
    K = .0855
    tg = old_tags("everyday/props/animals/dog_collie")
    tg["sockets"] = {"head": {"takes": "head", "at": C.R((hc + [0, .70, 0] + off) * K), "size": round(1.7 * K, 4)}}
    out = [L(l[0], [grp(l[0], [grp("m", l[2], at=C.R(off))], size=K)], l[3]) for l in layers]
    write("everyday/props/animals/dog_collie", "Rough collie standing: long slim muzzle, ears with folded tips, deep white ruff round neck and chest, long skirt of coat along flanks, feathered thighs and a full tail with a white tip.",
          tg, C.clean(out))


# ------------------------------------------------------------------ banana plant
def banana_plant():
    got = {}
    keep = N.make
    N.make = lambda t, layers, *a, **k: got.update(layers=layers)
    try: N.banana_plant()
    finally: N.make = keep
    V, UP, T = N.V, N.UP, N.T
    stem = [x for x in got["layers"][0][2] if not x["name"].startswith("petiole")]
    fruit = got["layers"][2][2]
    st2, rib = "#a5a84a", "#aec264"
    places = []
    # (azimuth, height of the root, elevation of the stalk, length of the frond)
    for i, (az, y, e, ln) in enumerate(((8, 1.90, 66, 1.65), (172, 1.88, 68, 1.7), (-22, 1.82, 42, 1.7), (203, 1.80, 44, 1.75), (14, 1.72, 14, 1.45),
                                        (164, 1.70, 16, 1.6), (222, 1.68, 24, 1.5), (92, 1.82, 52, 1.65), (132, 1.74, 26, 1.55), (270, 1.86, 62, 1.6), (48, 1.68, 20, 1.4))):
        a, e_ = math.radians(az), math.radians(e)
        d = V(cos(a), 0, -sin(a)); u = d * cos(e_) + UP * sin(e_)
        base = V(0, y - .28, 0); end = V(0, y, 0) + u * .30
        mid = V(0, y - .02, 0) + d * cos(e_) * .14 + UP * sin(e_) * .16
        stem.append(T(f"petiole{i}", [(*base, .065), (*mid, .050), (*end, .035)], rib if i % 2 else st2, .03))
        out = d * cos(math.radians(e * .8)) + UP * sin(math.radians(e * .8))
        places.append((end - u * .03, out, ln))
    N.make("banana_plant", [("Stem", "plant", stem, .7), ("Fruit", "fruit", fruit, .45)], ["banana tree", "bananas", "banana palm"],
           "Banana plant: a layered green-brown false stem, short leaf stalks at the crown that carry the fronds, and a hanging bunch of yellow bananas with a red bud.",
           pack="_scratch/ev2_r5", leafy=[("leaves", "frond", "meadow", places)], setting=("garden", "farm"), centre=(0, 0))
    spec = json.loads((ROOT / "_scratch/ev2_r5/banana_plant/candidates/c01.json").read_text(encoding="utf-8"))
    f = 1.2
    spec["layers"] = [L(l["name"], [grp(l["name"] + "_tall", l["shapes"], size=f)], l["roughness"]) for l in spec["layers"]]
    so = spec["tags"]["sockets"]["leaves"]
    so["places"] = [[round(p[0] * f, 4), round(p[1] * f, 4), round(p[2] * f, 4), *p[3:6], round(p[6] * 1.1, 3)] for p in so["places"]]
    write("everyday/props/nature/banana_plant", spec["about"], spec["tags"], spec["layers"])


ALL = [sandpaper, bicycle_helmet, pinata, cabbage, dog_collie, banana_plant]

if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
