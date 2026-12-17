"""Classic futurism batch 84: util_fusion_tank, util_atomic_housing, util_conduit_pillar. python tools/designs/util_fusion_tank.py [tank housing pillar]"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
WHITE, CREAM, CHROME, DCHR = "#f8f8f4", "#ece9de", "#d8e0e6", "#8d9aa4"
TURQ, LTURQ, DTURQ, CORAL, LCORAL, SUN = "#27c4c0", "#7fe3dc", "#139a9a", "#ff6f5e", "#ff9a8c", "#ffd23a"


def S(n, brush, **k):
    k.setdefault("blend", 0)
    return {"name": n, "brush": brush, **k}


def cube(n, at, size, col, round=0.01, **k):
    return S(n, "cube", at=[r(v) for v in at], size=[r(v) for v in size], color=col, round=round, **k)


def r(v):
    return round(v, 4)


def cyl(n, a, b, rad, col, round=0.0, **k):
    return S(n, "cylinder", **{"from": [r(v) for v in a], "to": [r(v) for v in b]}, radius=r(rad), color=col, round=round, **k)


def rod(n, y0, y1, rad, col, x=0, z=0, **k):
    return cyl(n, [x, y0, z], [x, y1, z], rad, col, **k)


def zrod(n, x, y, z0, z1, rad, col, **k):
    return cyl(n, [x, y, z0], [x, y, z1], rad, col, **k)


def ball(n, at, d, col, **k):
    return S(n, "sphere", at=[r(v) for v in at], size=[d] * 3, color=col, round=0, **k)


def lathe(n, pts, col, x=0, z=0, **k):
    mid = (pts[0][1] + pts[-1][1]) / 2
    return S(n, "lathe", at=[x, r(mid), z], profile=[[r(a), r(h - mid)] for a, h in pts], color=col, round=0, **k)


def layer(n, shapes, rough, met, box):
    (x0, x1), (y0, y1), (z0, z1) = box
    shapes = shapes + [cube("clip", [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], "#888888", round=0, mode="intersect")]
    return {"name": n, "roughness": rough, "metallic": met, "shapes": shapes}


def pol(ang, rad):
    t = math.radians(ang)
    return rad * math.cos(t), -rad * math.sin(t)  # ang 90 = +z? see use below


def polar(ang, rad):
    t = math.radians(ang)
    return rad * math.cos(t), rad * math.sin(t)  # (x, z)


# ============================================================ fusion tank
def tank():
    M, G, A = [], [], []
    # body: lathe with shoulders
    M.append(lathe("body", [(0, .70), (.45, .72), (.72, .80), (.82, .95), (.85, 1.15), (.85, 2.15), (.82, 2.33), (.72, 2.48), (.45, 2.57), (0, 2.6)], WHITE))
    for i, y in enumerate((1.15, 2.1)):
        M.append(rod(f"ba{i}", y, y + .13, .885, CHROME, round=0.004))
        M.append(rod(f"bd{i}", y - .03, y, .865, DCHR))
        M.append(rod(f"bu{i}", y + .13, y + .16, .87, DCHR))
    A.append(rod("coral", .93, 1.07, .84, CORAL))  # banding low
    A.append(rod("turq", 2.27, 2.42, .8, TURQ))
    A.append(rod("sunb", 1.17 + .0, 1.2, .0001, SUN)) if False else None
    # 12 bolts around each chrome band
    for i, y in enumerate((1.215, 2.165)):
        for k in range(16):
            x, z = polar(22.5 * k, .885)
            M.append(cyl(f"bo{i}{k}", [x, y, z], [x * 1.04, y, z * 1.04], .028, DCHR))
    # hub and tripod
    M.append(rod("hub", .5, .73, .52, CHROME, round=0.006))
    A.append(rod("hubt", .5, .56, .55, TURQ))
    for k, ang in enumerate((90, 210, 330)):
        ux, uz = polar(ang, 1)
        M.append(cyl(f"leg{k}", [ux * .4, .66, uz * .4], [ux * .98, .2, uz * .98], .15, WHITE))
        M.append(cyl(f"legc{k}", [ux * .6, .53, uz * .6], [ux * .72, .46, uz * .72], .19, CHROME))  # collar on the leg
        M.append(rod(f"ft{k}", 0, .13, .27, CHROME, x=ux * 1.0, z=uz * 1.0, round=0.004))
        A.append(rod(f"fc{k}", .13, .17, .24, CORAL, x=ux * 1.0, z=uz * 1.0))
        M.append(rod(f"fb{k}", 0, .04, .3, DCHR, x=ux * 1.0, z=uz * 1.0))
        # gusset block where leg meets body
        gx, gz = polar(ang, .78)
        M.append(cube(f"gu{k}", [gx, .9, gz], [.3, .22, .3], WHITE, rotate=[0, -ang + 90, 0], round=0.15))
        for j in (-1, 1):
            bx, bz = polar(ang, .93)
            tx, tz = polar(ang + 90, .08 * j)
            M.append(rod(f"gb{k}{j}", .86, .91, .035, DCHR, x=bx + tx, z=bz + tz))
    # gauge porthole (front +z)
    yg = 1.65
    M.append(zrod("gh", 0, yg, .78, .94, .36, CHROME, round=0.004))
    M.append(zrod("gho", 0, yg, .88, .96, .29, DCHR, mode="sub"))
    G.append(zrod("gl", 0, yg, .83, .9, .27, "#bfeef0"))
    A.append(cube("nd", [0.05, yg + .06, .91], [.07, .2, .03], CORAL, rotate=[0, 0, -35], round=0))
    for k in range(7):
        a = math.radians(-30 + 40 * k)
        M.append(cube(f"tk{k}", [.32 * math.cos(a), yg + .32 * math.sin(a), .95], [.05, .05, .03], SUN if k == 6 else TURQ, rotate=[0, 0, math.degrees(a) - 90], round=0))
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        M.append(zrod(f"gb{k}", .35 * math.cos(a), yg + .35 * math.sin(a), .88, .93, .0, DCHR)) if False else None
    A.append(zrod("gn", 0, yg, .88, .93, .06, SUN))
    # raised sun stripe panels on the flanks, sides
    for s in (-1, 1):
        M.append(cube(f"sp{s}", [s * .86, 1.65, 0], [.1, .8, .5], CREAM, round=0.05))
        M.append(cube(f"spr{s}", [s * .9, 1.65, 0], [.03, .6, .3], DCHR, mode="sub", round=0))
        A.append(cube(f"spa{s}", [s * .895, 1.65, 0], [.035, .5, .24], SUN if s > 0 else LTURQ, round=0))
        for dz in (-.19, .19):
            for dy in (-.3, .3):
                M.append(cyl(f"sb{s}{dz}{dy}", [s * .9, 1.65 + dy, dz], [s * .94, 1.65 + dy, dz], .03, DCHR))
    # back: pipe, valve wheel
    M.append(zrod("bp", 0, 1.65, -.96, -.7, .12, CHROME, round=0.004))
    M.append(zrod("bf", 0, 1.65, -1.0, -.93, .2, DCHR))
    A.append(zrod("bw", 0, 1.65, -1.12, -1.0, .24, CORAL))
    M.append(zrod("bh", 0, 1.65, -1.16, -1.1, .08, CHROME))
    for k in range(4):
        a = 45 + 90 * k
        x, y = .2 * math.cos(math.radians(a)), .2 * math.sin(math.radians(a))
        A.append(zrod(f"bn{k}", x, 1.65 + y, -1.12, -1.0, .05, SUN, mode="sub")) if False else None
    for k in range(4):
        a = math.radians(45 + 90 * k)
        A.append(zrod(f"bk{k}", .17 * math.cos(a), 1.65 + .17 * math.sin(a), -1.13, -1.01, .06, CREAM, mode="sub"))
    M.append(cube("bp2", [0, 1.3, -.86], [.2, .7, .1], WHITE, round=0.1))
    M.append(cube("bp3", [0, 1.95, -.86], [.2, .5, .1], WHITE, round=0.1))
    A.append(cube("bpa", [-.0, 1.1, -.9], [.3, .12, .08], TURQ, round=0.02))
    # top
    M.append(rod("tc", 2.55, 2.72, .42, CHROME, round=0.004))
    A.append(rod("tt", 2.72, 2.8, .36, TURQ))
    M.append(rod("tf", 2.8, 2.88, .2, CHROME, round=0.004))
    A.append(ball("tk", [0, 2.88, 0], .22, SUN))
    for k in range(6):
        x, z = polar(60 * k + 30, .48)
        M.append(cyl(f"tb{k}", [x * .8, 2.5, z * .8], [x * .8, 2.6, z * .8], .045, DCHR))
    box = ((-1.4, 1.4), (0, 2.95), (-1.4, 1.4))
    return {"layers": [layer("Metal", M, .25, .6, box), layer("Glass", G, .1, 0, box), layer("Accent", A, .4, 0, box)]}


# ============================================================ atomic housing
def housing():
    P, M, G = [], [], []
    BY0, BY1 = .1, 1.62
    P.append(cube("body", [0, (BY0 + BY1) / 2, 0], [1.9, BY1 - BY0, 1.5], WHITE, round=.1))
    P.append(cube("sh", [0, 1.69, 0], [1.6, .16, 1.2], WHITE, round=.35))
    M.append(cube("plate", [0, .05, 0], [2.1, .1, 1.7], CHROME, round=.1))
    M.append(cube("plate2", [0, .13, 0], [2.0, .08, 1.6], DCHR, round=.2))
    for sx in (-1, 1):
        for sz in (-1, 1):
            for sd in ((.0, 0), ):
                M.append(cyl(f"pb{sx}{sz}", [sx * .98, .1, sz * .78], [sx * .98, .17, sz * .78], .055, CHROME))
        for z in (-.35, .35):
            M.append(cyl(f"pbm{sx}{z}", [sx * .98, .1, z], [sx * .98, .17, z], .045, CHROME))
    for sz in (-1, 1):
        for x in (-.4, .4):
            M.append(cyl(f"pbf{sz}{x}", [x, .1, sz * .78], [x, .17, sz * .78], .045, CHROME))
    P.append(cube("yb", [0, .27, 0], [1.94, .08, 1.54], SUN, round=.2))
    P.append(cube("cb", [0, 1.55, 0], [1.94, .09, 1.54], CORAL, round=.2))
    M.append(cube("cap", [0, 1.8, 0], [1.1, .08, .8], CHROME, round=.3))
    P.append(cube("capt", [0, 1.83, 0], [.96, .05, .66], TURQ, round=.3)) if False else None
    # top porthole
    M.append(rod("col", 1.76, 1.87, .6, CHROME, round=0.004))
    M.append(rod("col2", 1.87, 1.9, .54, DCHR))
    G.append(lathe("dome", [(.0, 1.87), (.44, 1.89), (.5, 1.92), (.48, 1.96), (.34, 2.02), (0, 2.06)], "#8fe8e6"))
    for k in range(3):
        M.append(cube(f"ring{k}", [0, 2.02, 0], [0.9, .1, .1], CHROME, round=0, rotate=[0, 0, 0], mode="add")) if False else None
    for k in range(3):
        a = 60 * k
        rr = S(f"or{k}", "cylinder", **{"from": [0, 2.02, -.06], "to": [0, 2.02, .06]}, radius=.4, color=CORAL, round=0, rotate=None) if False else None
    # atom symbol: three coral rings standing on the dome, nucleus sun-yellow
    for k in range(3):
        ring = S(f"orb{k}", "group", children=[
            cyl(f"orb{k}o", [0, 2.0, -.045], [0, 2.0, .045], .42, CORAL),
            cyl(f"orb{k}i", [0, 2.0, -.06], [0, 2.0, .06], .31, CORAL, mode="sub")],
            rotate=[0, 60 * k, 0]) if False else None
    ORB = []
    for k in range(3):
        a = 60 * k
        ORB.append({"name": f"orb{k}", "children": [
            cyl(f"orb{k}o", [0, 2.0, -.05], [0, 2.0, .05], .44, CORAL),
            cyl(f"orb{k}i", [0, 2.0, -.07], [0, 2.0, .07], .33, CORAL, mode="sub")], "blend": 0, "rotate": [0, a, 0]})
    G_atom = ORB + [ball("nuc", [0, 2.0, 0], .24, SUN)]
    # front: door, louvres, lamp
    zf = .75
    M.append(cube("df", [0, .85, zf + .02], [.86, 1.04, .05], CHROME, round=.1))
    P.append(cube("dp", [0, .85, zf + .05], [.7, .88, .04], TURQ, round=.08))
    M.append(cube("dh", [.25, .85, zf + .1], [.06, .3, .06], CORAL, round=.1)) if False else None
    P.append(cube("dh", [.25, .85, zf + .1], [.07, .34, .07], CORAL, round=.12))
    P.append(cube("dw", [0, 1.05, zf + .08], [.4, .22, .03], DCHR, mode="sub", round=0))
    G.append(cube("dwg", [0, 1.05, zf + .06], [.36, .18, .03], "#fff2c0", round=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.append(zrod(f"db{sx}{sy}", sx * .35, .85 + sy * .39, zf + .06, zf + .1, .03, DCHR))
    for s in (-1, 1):
        for i in range(6):
            P.append(cube(f"lv{s}{i}", [s * .67, .42 + .17 * i, zf], [.34, .07, .12], DTURQ, mode="sub", round=0))
        P.append(cube(f"lf{s}", [s * .67, 1.2, zf + .01], [.42, .2, .03], DCHR, mode="sub", round=0)) if False else None
        # chrome corner posts
        M.append(cube(f"cp{s}", [s * .93, .86, .73], [.1, 1.4, .1], CHROME, round=.3))
        M.append(cube(f"cq{s}", [s * .93, .86, -.73], [.1, 1.4, .1], CHROME, round=.3))
    # sides: ribs and louvres
    for s in (-1, 1):
        for i, z in enumerate((-.5, -.25, 0, .25, .5)):
            M.append(cube(f"rb{s}{i}", [s * .955, .86, z], [.07, 1.36, .09], CHROME, round=.3))
        for i in range(5):
            for z in (-.375, .375):
                P.append(cube(f"sl{s}{i}{z}", [s * .94, .6 + .2 * i, z], [.12, .08, .16], DTURQ, mode="sub", round=0))
        M.append(cube(f"sc{s}", [s * .96, 1.25, 0], [.04, .1, .0], CHROME, round=0)) if False else None
    # sun-yellow lamp on the left front shoulder side
    M.append(rod("lp", 1.77, 1.83, .12, CHROME, x=-.62, z=.38))
    G.append(ball("lg", [-.62, 1.85, .38], .22, SUN))
    M.append(rod("lp2", 1.77, 1.83, .12, CHROME, x=.62, z=.38))
    G.append(ball("lg2", [.62, 1.85, .38], .22, CORAL))
    # back: two hatches and louvres
    zb = -.75
    for s in (-1, 1):
        M.append(cube(f"bh{s}", [s * .45, .86, zb - .02], [.8, 1.0, .05], CHROME, round=.1))
        P.append(cube(f"bp{s}", [s * .45, .86, zb - .05], [.66, .86, .04], LTURQ if s < 0 else LCORAL, round=.08))
        for yy in (.55, .86, 1.17):
            P.append(cube(f"bs{s}{yy}", [s * .45, yy, zb - .08], [.4, .07, .03], DCHR, mode="sub", round=0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                M.append(cyl(f"bb{s}{sx}{sy}", [s * .45 + sx * .3, .86 + sy * .4, zb - .06], [s * .45 + sx * .3, .86 + sy * .4, zb - .1], .03, DCHR))
    M.append(cube("brib", [0, .86, zb - .03], [.08, 1.2, .06], CHROME, round=.3))
    box = ((-1.15, 1.15), (0, 2.45), (-.95, .95))
    return {"layers": [layer("Plastic", P, .35, 0, box), layer("Metal", M, .2, .9, box), layer("Glass", G + G_atom, .1, 0, box)]}


# ============================================================ conduit pillar
def pillar():
    P, M, A = [], [], []
    TUBE = ((-.32, LTURQ), (0, LCORAL), (.32, "#ffe27a"))
    zt = .27
    P.append(cube("plate", [0, 1.47, 0], [1.1, 2.76, .16], WHITE, round=.05))
    M.append(cube("frame", [0, 1.47, -.05], [1.18, 2.84, .1], CHROME, round=.05))
    # stepped plinth
    P.append(cube("pl1", [0, .08, .18], [1.36, .16, .74], WHITE, round=.08))
    A.append(cube("pl2", [0, .2, .18], [1.2, .08, .6], TURQ, round=.1))
    M.append(cube("pl3", [0, .27, .12], [1.1, .08, .4], CHROME, round=.1))
    for sx in (-1, 1):
        for z in (-.0, .45):
            M.append(cyl(f"pb{sx}{z}", [sx * .6, .16, z], [sx * .6, .2, z], .04, DCHR)) if False else None
    # wall plate rail at bottom: stepped
    P.append(cube("ft", [0, .6, 0], [1.28, .9, .18], WHITE, round=.08)) if False else None
    for sx in (-1, 1):
        # side gussets that flare the plate into the base
        M.append(cube(f"gs{sx}", [sx * .55, .52, .15], [.16, .6, .34], CHROME, round=.2, rotate=[0, 0, -sx * 12]))
    # tubes
    for i, (x, col) in enumerate(TUBE):
        P.append(rod(f"t{i}", .3, 2.7, .13, col, x=x, z=zt, round=0.003))
        M.append(lathe(f"fl{i}", [(.2, .3), (.19, .38), (.16, .55), (.14, .72), (.14, .76)], CHROME, x=x, z=zt))
        A.append(rod(f"fb{i}", .3, .34, .21, [TURQ, CORAL, SUN][i], x=x, z=zt))
        for y in (.95, 2.25, 2.5):
            M.append(rod(f"cl{i}{y}", y, y + .13, .165, CHROME, x=x, z=zt, round=0.004))
            A.append(rod(f"cr{i}{y}", y + .13, y + .16, .15, [TURQ, CORAL, SUN][i], x=x, z=zt))
            M.append(rod(f"cs{i}{y}", y - .03, y, .15, DCHR, x=x, z=zt))
        for y in (1.0, 2.3, 2.55):
            M.append(cyl(f"bt{i}{y}", [x, y + .065, zt + .16], [x, y + .065, zt + .2], .03, DCHR))
    # strap across front low
    M.append(cube("strap", [0, .9, zt + .16], [1.0, .06, .06], CHROME, round=.2))
    # top header
    P.append(cube("hd", [0, 2.76, .22], [1.12, .26, .5], WHITE, round=.15))
    A.append(cube("hd2", [0, 2.7, .22], [1.16, .06, .54], CORAL, round=.1))
    M.append(cube("hd3", [0, 2.88, .22], [1.0, .06, .44], CHROME, round=.2))
    for i, x in enumerate((-.32, 0, .32)):
        M.append(zrod(f"st{i}", x, 2.76, -.05, -.14, .09, CHROME)) if False else None
        M.append(zrod(f"hb{i}", x, 2.76, .48, .53, .045, DCHR))
    for s in (-1, 1):
        for k, y in enumerate((2.7, 2.82)):
            M.append(cyl(f"hs{s}{k}", [s * .56, y, .22], [s * .6, y, .22], .035, DCHR))
    # junction box
    P.append(cube("jb", [0, 1.55, .38], [.92, .64, .36], WHITE, round=.1))
    M.append(cube("jf", [0, 1.55, .58], [.84, .56, .06], CHROME, round=.1))
    A.append(cube("jd", [0, 1.55, .63], [.7, .44, .05], TURQ, round=.1))
    M.append(cube("jl", [0, 1.9, .38], [.98, .1, .42], CHROME, round=.2))
    M.append(cube("jk", [0, 1.2, .38], [.98, .1, .42], CHROME, round=.2))
    M.append(rod("dial", 1.0, 1.0, .0, CHROME)) if False else None
    M.append(zrod("dr", -.15, 1.56, .65, .7, .15, CHROME))
    A.append(zrod("df", -.15, 1.56, .68, .72, .12, "#fff2c0"))
    A.append(cube("dn", [-.13, 1.58, .74], [.04, .14, .03], CORAL, rotate=[0, 0, -30], round=0))
    P.append(cube("jh", [.22, 1.55, .7], [.07, .3, .07], CORAL, round=.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.append(zrod(f"jbo{sx}{sy}", sx * .34, 1.55 + sy * .19, .66, .71, .03, DCHR))
    # louvres on box sides cut in white
    for s in (-1, 1):
        for k in range(4):
            P.append(cube(f"jv{s}{k}", [s * .46, 1.4 + .09 * k + .1, .38], [.1, .05, .22], DTURQ, mode="sub", round=0))
    # side branch pipe right, blank flange left
    M.append(cyl("br", [.45, 1.7, zt + .05], [.76, 1.7, zt + .05], .1, CHROME, round=.004)) if False else None
    M.append(cyl("br", [.45, 1.7, .36], [.74, 1.7, .36], .1, CHROME))
    M.append(cyl("brf", [.7, 1.7, .36], [.76, 1.7, .36], .16, DCHR))
    A.append(cyl("brc", [.76, 1.7, .36], [.82, 1.7, .36], .14, CORAL))
    for k in range(6):
        a = math.radians(60 * k)
        M.append(cyl(f"brb{k}", [.76, 1.7 + .12 * math.sin(a), .36 + .12 * math.cos(a)], [.8, 1.7 + .12 * math.sin(a), .36 + .12 * math.cos(a)], .0, CHROME)) if False else None
    A.append(rod("vs", 1.78, 1.88, .035, SUN, x=.6, z=.36)) if False else None
    M.append(rod("vst", 1.78, 1.9, .045, CHROME, x=.6, z=.36))
    A.append(rod("vw", 1.9, 1.96, .13, SUN, x=.6, z=.36, round=0.003))
    A.append(rod("vwc", 1.9, 1.97, .03, CHROME, x=.6, z=.36, mode="sub")) if False else None
    for k in range(4):
        a = math.radians(45 + 90 * k)
        A.append(rod(f"vk{k}", 1.9, 1.97, .035, CREAM, x=.6 + .08 * math.cos(a), z=.36 + .08 * math.sin(a), mode="sub"))
    M.append(cyl("bl", [-.45, 1.7, .36], [-.7, 1.7, .36], .1, CHROME))
    M.append(cyl("blf", [-.66, 1.7, .36], [-.72, 1.7, .36], .16, DCHR))
    A.append(cyl("blc", [-.72, 1.7, .36], [-.78, 1.7, .36], .14, TURQ))
    # back of plate: bolts and ribs
    for sx in (-1, 1):
        for y in (.5, 1.2, 1.9, 2.5):
            M.append(cyl(f"wb{sx}{y}", [sx * .46, y, -.1], [sx * .46, y, -.14], .05, DCHR))
    for y in (.8, 1.5, 2.2):
        M.append(cube(f"wr{y}", [0, y, -.12], [.8, .1, .04], CHROME, round=.3))
    box = ((-.9, .9), (0, 2.95), (-.2, .85))
    return {"layers": [layer("Plastic", P, .35, 0, box), layer("Metal", M, .2, .9, box), layer("Accent", A, .4, 0, box)]}


T = {"tank": ("util_fusion_tank", tank), "housing": ("util_atomic_housing", housing), "pillar": ("util_conduit_pillar", pillar)}
if __name__ == "__main__":
    for k in (sys.argv[1:] or T):
        name, fn = T[k]
        d = ROOT / "classic_futurism/architecture/utilities" / name / "candidates"
        d.mkdir(exist_ok=True)
        json.dump(fn(), open(d / "c01.json", "w"))
        print(name, "c01.json")
