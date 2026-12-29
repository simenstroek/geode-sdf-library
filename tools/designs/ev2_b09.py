"""Batch ev2 b09: nine vehicles. Usage: python tools/designs/ev2_b09.py type ...   (writes candidates/c01.json)"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from redo17 import P, r5, sn, cs, bx, cylx, cyly, cylz, rod, bent, torus
from redo19 import poly
from redo35 import wheels, spin

FUN = {}
V = "vehicles/props/vehicles/"
def design(f): FUN[f.__name__] = f; return f

ROUGH = {"clear_glass": (.08, .1), "glass": (.15, .2), "rubber": (.85, 0), "plastic": (.3, 0), "steel": (.4, .3), "aluminium": (.35, .5),
         "leather": (.55, 0), "cloth": (.85, 0), "lumber": (.7, 0), "brass": (.3, .8), "iron": (.55, .4), "canvas": (.85, 0), "cast_iron": (.5, .5)}
def make(about, is_, aka, mats, layers, mount="ground", parts=None, hollow=(), painted=()):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": {}}
    for n, m in mats.items():
        d = {"material": m}
        if n in hollow: d["hollow"] = True
        if n in painted: d["finish"] = ["painted"]
        t["layers"][n] = d
    if parts: t["parts"] = parts
    return {"about": about, "tags": t, "layers": [L(n, layers[n], *ROUGH.get(mats[n], (.6, 0))) for n in mats]}

def planxz(n, pts, y0, y1, c, **k):
    """Convex plan outline [(x, z)] extruded from y0 to y1."""
    q = [(x, z) for x, z in pts]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
    mode = {m: k.pop(m) for m in ("mode", "mirror", "repeat", "blend") if m in k}
    ext = 2.4*max(max(x for x, z in q)-min(x for x, z in q), max(z for x, z in q)-min(z for x, z in q))
    return grp(n, [poly("p", q, "xy", c, depth=(-y1, -y0), B=ext, **k)], rotate=[90, 0, 0], **mode)
def side(n, pts, x0, x1, c, **k):
    """Convex side outline [(z, y)] extruded across x."""
    q = list(pts)
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
    return poly(n, q, "zy", c, x=(x0, x1), **k)
def front(n, pts, z0, z1, c, **k):
    q = list(pts)
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
    return poly(n, q, "xy", c, depth=(z0, z1), **k)

def bowl(n, at, R, depth, t, c, **k):
    """A shallow open shell, its bottom at `at`, opening up: a lathed body less a lathed hollow."""
    out = [[R*.3, 0], [R*.66, depth*.3], [R*.9, depth*.65], [R, depth]]
    hollow = [[R*.2, t], [R*.6, depth*.3+t], [R*.83, depth*.66+t*.6], [R-t*.9, depth], [R-t*.8, depth+.1]]
    return grp(n, [lathe("outer", [0, 0, 0], out, c), lathe("hollow", [0, 0, 0], hollow, c, mode="sub")], at=list(at), **k)

# ====================================================================== SATELLITE
@design
def satellite():
    WH, WH_D, GY, DK, GO, SIL, BL, BL_L = "#e3e6ea", "#b9bec5", "#8a919b", "#3d424a", "#b88a3c", "#c9ced6", "#24357a", "#4b64b4"
    Y = 1.05
    def along(n, z0, z1, r, c, **k): return cylz(n, z0, z1, r, c, y=Y, **k)
    hull = [S("polygon", "bus", [0, Y, -.15], [1.44, 2.0, 1.44], WH, points=8, axis="z", round=.06),
            bx("top_box", -.34, .34, Y+.55, Y+.76, -.75, .2, WH_D, round=.2),
            along("collar_f", .83, .98, .76, GY, round=.25), along("collar_b", -1.3, -1.14, .77, GY, round=.25),
            along("neck1", .96, 1.14, .55, SIL, round=.3), along("neck2", 1.13, 1.22, .46, DK), along("neck3", 1.21, 1.36, .52, SIL, round=.3),
            along("neck4", 1.35, 1.52, .34, GY),
            along("tank", -1.82, -1.28, .68, WH_D, round=.3), along("tank_band", -1.62, -1.5, .7, GY, round=.3),
            along("cap", -1.96, -1.8, .46, GY, round=.4),
            lathe("nozzle", [0, Y, -2.08], [[.24, -.14], [.2, 0], [.13, .14]], DK, rotate=[90, 0, 0]),
            cylz("thruster", -1.96, -1.8, .09, DK, x=.5, y=Y+.38, round=.3), cylz("thruster2", -1.96, -1.8, .09, DK, x=-.5, y=Y-.38, round=.3),
            bx("hatch", .66, .73, Y-.28, Y+.2, -.75, -.1, GO, round=.2), bx("hatch_l", -.73, -.66, Y-.28, Y+.2, -.75, -.1, GO, round=.2),
            bx("vent", .67, .72, Y-.2, Y+.2, .15, .6, DK, round=.2, mirror="x"),
            grp("slats", [bx("s", -.22, .22, Y+.75, Y+.79, -.02, .02, DK)], at=[0, 0, -.32], repeat=lin(1, 1, 5, 0, 0, .14)),
            rod("ant1", (.25, Y+.55, .45), (.25, Y+1.25, .55), .025, SIL), ball("ant1_tip", [.25, Y+1.27, .555], .09, DK),
            rod("ant2", (-.3, Y+.55, -.85), (-.55, Y+1.1, -1.1), .025, SIL), ball("ant2_tip", [-.55, Y+1.1, -1.1], .08, GO),
            rod("ant3", (0, Y, -2.0), (0, Y+.1, -2.6), .025, SIL)]
    # dish: a shallow bowl facing +Z
    dish = bowl("dish", [0, Y, 1.62], 1.03, .4, .07, WH, rotate=[90, 0, 0])
    hull += [dish, along("feed_seat", 1.55, 1.68, .14, GY, round=.3), along("feed", 1.6, 2.42, .045, SIL),
             along("feed_head", 2.34, 2.5, .11, GY, round=.4), ball("feed_tip", [0, Y, 2.52], .09, DK),
             *[rod(f"strut{i}", (.85*cs(a), Y+.85*sn(a), 1.83), (0, Y, 2.36), .018, SIL) for i, a in enumerate((90, 210, 330))]]
    frame, cells = [], []
    for sx in (1, -1):
        frame += [rod(f"boom{sx}", (sx*.66, Y, -.15), (sx*1.3, Y, -.15), .06, SIL),
                  rod(f"yoke_a{sx}", (sx*.9, Y, -.15), (sx*1.32, Y, .3), .035, GY), rod(f"yoke_b{sx}", (sx*.9, Y, -.15), (sx*1.32, Y, -.6), .035, GY),
                  rod(f"yoke_bar{sx}", (sx*1.3, Y, -.62), (sx*1.3, Y, .32), .04, GY),
                  rod(f"spine{sx}", (sx*1.3, Y, -.15), (sx*4.6, Y, -.15), .04, GY),
                  cyl(f"joint{sx}", [sx*.72, Y, -.15], .12, .3, DK, axis="z", round=.3)]
    for i in range(4):
        x = 1.66+i*.88
        frame.append(bx(f"pf{i}", x-.42, x+.42, Y-.025, Y+.025, -.8, .5, SIL, mirror="x", round=.1))
        cells.append(grp(f"pc{i}", [bx("cell", x-.375, x+.375, Y-.04, Y+.04, -.755, .455, BL),
                                    bx("mid", x-.375, x+.375, Y-.046, Y+.046, -.165, -.135, BL_L),
                                    bx("v", x-.012, x+.012, Y-.046, Y+.046, -.755, .455, BL_L)], mirror="x"))
    return make("Satellite, 9 m across: an eight-sided bus with collars and tank, a dish with its feed on three struts, two wings of four solar panels on forked booms, antennae and thrusters.",
                "satellite", ["space probe", "spacecraft", "solar satellite"], {"Aluminium": "aluminium", "Steel": "steel", "Glass_panels": "glass"},
                {"Aluminium": hull, "Steel": frame, "Glass_panels": cells}, mount="ground", hollow=("Aluminium",))

# ====================================================================== SKI LIFT
@design
def ski_lift():
    ST, ST_D, DK, CU, CU_L = "#aeb6bf", "#6f7781", "#2b2e33", "#4a505a", "#565d68"
    st, pad, grips = [], [], []
    def tube(n, pts, r, c, f=.12): return bent(n, pts, r, c, f=f, seg=4)
    W = 1.02
    # side hoops: armrest -> back post -> top bar, one bent tube per side plus the top bar
    for sx in (1, -1):
        st += [tube(f"hoop{sx}", [(sx*W, .14, .34), (sx*W, .14, -.24), (sx*W, .66, -.33), (sx*(W-.06), 1.30, -.24), (sx*(W-.26), 1.50, -.19), (0, 1.50, -.19)], .045, ST, .16),
               tube(f"arm{sx}", [(sx*(W+.02), .42, -.30), (sx*(W+.02), .44, .30), (sx*(W+.02), .34, .42), (sx*(W+.02), .14, .36)], .032, DK, .08),
               tube(f"hanger_low{sx}", [(sx*.52, 1.50, -.19), (sx*.52, 1.34, -.14), (sx*.52, 1.12, -.12)], .022, ST_D, .05),
               ball(f"eye{sx}", [sx*.52, 1.09, -.12], [.08, .11, .08], DK),
               cyl(f"clamp{sx}", [sx*.52, 1.50, -.19], .065, .09, DK, axis="x", round=.3),
               bx(f"seat_end{sx}", sx*W-.035, sx*W+.035, .05, .19, -.28, .36, ST, round=.4)]
    st += [cylx("seat_rail_f", -W, W, .035, ST, y=.08, z=.3), cylx("seat_rail_b", -W, W, .035, ST, y=.08, z=-.2),
           cylx("back_rail", -W, W, .028, ST, y=.66, z=-.33), cylx("foot_bar_rail", -W, W, .02, ST_D, y=1.12, z=-.12),
           bx("pan", -W+.03, W-.03, .08, .12, -.22, .32, ST_D),
           bx("plate", -.11, .11, 1.42, 1.62, -.24, -.13, ST_D, round=.2)]
    for i, x in enumerate((-.735, -.245, .245, .735)):
        pad.append(bx(f"seat{i}", x-.232, x+.232, .11, .215, -.19, .34, CU if i % 2 else CU_L, round=.45))
    for i, x in enumerate((-.65, 0, .65)):
        pad.append(box(f"back{i}", [x, .43, -.255], [.63, .38, .09], CU if i % 2 else CU_L, rotate=[-11, 0, 0], round=.4))
    for x in (-.5, .5): st.append(rod(f"back_post{x}", (x, .09, -.21), (x, .62, -.33), .022, ST_D))
    # the hanger: an S bent tube up to the grip beside the cable
    st.append(tube("hanger", [(0, 1.52, -.19), (0, 1.80, -.19), (0, 2.10, .10), (0, 2.40, .10), (0, 2.57, -.02)], .062, ST, .28))
    CY = 2.61
    grips += [bx("grip_body", -.085, .085, 2.51, 2.64, -.26, .22, ST_D, round=.35),
              cylx("grip_pin", -.14, .14, .05, DK, y=2.56, z=.02, round=.3),
              cylz("jaw_f", .09, .19, .065, ST, y=CY, round=.3), cylz("jaw_b", -.23, -.13, .065, ST, y=CY, round=.3),
              cyl("roller", [0, 2.71, .02], .085, .08, DK, axis="x", round=.3), bx("roller_fork", -.06, .06, 2.61, 2.71, -.03, .07, ST_D),
              cylz("spring", -.42, -.24, .055, DK, y=2.57, round=.3)]
    cable = [cylz("cable", -1.3, 1.3, .028, "#4a4f57", y=CY)]
    st += grips
    return make("Four-seat ski lift chair: bent tube side hoops with armrests, padded seat and back, a drop bar, an S-shaped hanger arm and the grip on a short piece of cable.",
                "ski_lift", ["chairlift", "ski chair"], {"Steel": "steel", "Plastic_pads": "plastic", "Steel_cable": "steel"},
                {"Steel": st, "Plastic_pads": pad, "Steel_cable": cable}, mount="ceiling")

# ====================================================================== SPACE STATION
@design
def space_station():
    WH, CR, GY, GY_D, DK, GO, BL, BL_L, GL = "#e6e3da", "#d5d1c4", "#8e959e", "#5b626c", "#33373f", "#c59b45", "#27376f", "#5670bd", "#3f6b8c"
    Y = 6.0
    hull, truss, pan, win = [], [], [], []
    def arm(name, yaw, mods):
        kids = []
        for i, (kind, z0, z1, r) in enumerate(mods):
            if kind == "m":
                kids += [cylz(f"mod{i}", z0, z1, r, WH, round=.1),
                         cylz(f"ringa{i}", z0+.5, z0+1.0, r+.12, GY, round=.3), cylz(f"ringb{i}", z1-1.1, z1-.7, r+.1, CR, round=.3),
                         bx(f"rail{i}", -.12, .12, r-.1, r+.22, z0+1.4, z1-1.4, GY_D, round=.3)]
            elif kind == "j":
                kids += [cylz(f"joint{i}", z0, z1, r, GY, round=.25), cylz(f"jointring{i}", (z0+z1)/2-.2, (z0+z1)/2+.2, r+.22, GY_D, round=.3)]
            else:
                kids += [cylz(f"dock{i}", z0, z1, r, GY_D, round=.2), cylz(f"lip{i}", z1-.35, z1+.1, r+.3, GY, round=.35),
                         cylz(f"hole{i}", z1-.6, z1+.4, r-.35, DK, mode="sub")]
        return grp(name, kids, at=[0, Y, 0], rotate=[0, yaw, 0])
    main = [("j", 2.6, 4.6, 1.5), ("m", 4.4, 13.6, 2.3), ("j", 13.4, 15.6, 1.7), ("m", 15.4, 22.4, 2.05), ("j", 22.2, 24.0, 1.5), ("d", 23.8, 26.4, 1.2)]
    cross = [("j", 2.6, 4.6, 1.5), ("m", 4.4, 14.6, 2.3), ("j", 14.4, 16.6, 1.6), ("d", 16.4, 18.4, 1.2)]
    for yaw, m, nm in ((90, main, "arm_r"), (-90, main, "arm_l"), (0, cross, "arm_f"), (180, cross, "arm_b")):
        hull.append(arm(nm, yaw, m))
        for kind, z0, z1, r in m:
            if kind == "m":
                for zz in (z0+2.6, z0+4.4, z0+6.2):
                    if zz < z1-1.5:
                        for sx in (1, -1):
                            win.append(grp(f"{nm}_w{int(zz*10)}_{sx}", [cylx("w", sx*(r-.1) if sx > 0 else sx*(r+.04), sx*(r+.04) if sx > 0 else sx*(r-.1), .38, GL, z=zz, round=.3)], at=[0, Y, 0], rotate=[0, yaw, 0]))
    hull += [ball("node", [0, Y, 0], [6.0, 6.0, 6.0], GY), cyly("node_top", Y+2.4, Y+4.4, 1.3, WH, round=.2), cyly("node_cap", Y+4.3, Y+4.9, 1.6, GY, round=.3),
             cyly("node_low", Y-4.4, Y-2.4, 1.3, WH, round=.2), cyly("node_base", Y-5.0, Y-4.3, 1.6, GY, round=.3),
             bowl("antenna_dish", [0, Y+7.1, 0], 1.6, .7, .2, WH, rotate=[25, 0, 0]),
             cyly("antenna_mast", Y+4.6, Y+7.2, .2, GY),
             # a low service module and a robot arm under the front arm
             cylx("cross_tank", -4.6, 4.6, 1.0, CR, y=Y-3.0, z=10.0, round=.4), cyly("tank_neck", Y-3.0, Y-2.0, .6, GY, z=10.0),
             cylx("tank_cap", 4.5, 5.3, .75, GY_D, y=Y-3.0, z=10.0, round=.4), cylx("tank_cap2", -5.3, -4.5, .75, GY_D, y=Y-3.0, z=10.0, round=.4)]
    hull += [rod("arm_up", (0, Y+2.0, -10.0), (0, Y+5.0, -13.0), .28, WH), ball("arm_joint", [0, Y+5.0, -13.0], 1.0, GO), rod("arm_fore", (0, Y+5.0, -13.0), (0, Y+4.0, -18.0), .24, WH),
             bx("arm_hand", -.6, .6, Y+3.4, Y+4.4, -18.8, -17.8, GY_D, round=.3)]
    # big solar wings on the long arms: two blades to each side of the outer joint
    for sx in (1, -1):
        x = sx*23.1
        truss += [rod(f"mast{sx}", (x, Y, -15.6), (x, Y, 15.6), .3, GY),
                  cylz(f"drive{sx}_a", 1.2, 2.6, .8, GY_D, x=x, y=Y, round=.3), cylz(f"drive{sx}_b", -2.6, -1.2, .8, GY_D, x=x, y=Y, round=.3)]
        for sz in (1, -1):
            for dx in (-2.1, 2.1):
                xx = x+dx
                truss += [bx(f"frame{sx}{sz}{dx}", xx-1.75, xx+1.75, Y-.1, Y+.1, min(sz*3.4, sz*16.4), max(sz*3.4, sz*16.4), GY, round=.2)]
                pan.append(grp(f"cells{sx}{sz}{dx}", [bx("c", xx-1.58, xx+1.58, Y-.17, Y+.17, min(sz*3.6, sz*16.2), max(sz*3.6, sz*16.2), BL),
                                                     grp("lines", [bx("l", xx-1.7, xx+1.7, Y+.1, Y+.3, -.06, .06, BL_L, mode="seam", blend=.05)], at=[0, 0, sz*9.9], repeat=lin(1, 1, 5, 0, 0, 2.1)),
                                                     bx("v", xx-.05, xx+.05, Y+.1, Y+.3, -20, 20, BL_L, mode="seam", blend=.05)]))
                truss.append(rod(f"root{sx}{sz}{dx}", (x, Y, sz*4.0), (xx, Y, sz*4.0), .2, GY_D))
    # small wings at the ends of the cross arm
    for sz in (1, -1):
        z = sz*15.5
        truss.append(rod(f"smast{sz}", (-9.6, Y, z), (9.6, Y, z), .18, GY))
        for sx in (1, -1):
            truss.append(bx(f"sframe{sx}{sz}", min(sx*3.0, sx*10.0), max(sx*3.0, sx*10.0), Y-.08, Y+.08, z-1.2, z+1.2, GY, round=.2))
            pan.append(bx(f"scell{sx}{sz}", min(sx*3.2, sx*9.8), max(sx*3.2, sx*9.8), Y-.14, Y+.14, z-1.02, z+1.02, BL))
            pan.append(bx(f"sline{sx}{sz}", min(sx*3.2, sx*9.8), max(sx*3.2, sx*9.8), Y-.16, Y+.16, z-.04, z+.04, BL_L))
    # drop everything so the lowest point (the lower node) stands on the ground
    layers = {"Aluminium": hull, "Steel": truss, "Glass_panels": pan, "Clear_glass": win}
    layers = {n: [grp("drop", s, at=[0, -(Y-5.0), 0])] for n, s in layers.items()}
    return make("Space station, about 53 m: a ball node with four arms of white modules, collars and docking rings, eight long solar blades and four small ones, a dish, a tank module and a robot arm.",
                "space_station", ["orbital station", "space base"], {"Aluminium": "aluminium", "Steel": "steel", "Glass_panels": "glass", "Clear_glass": "clear_glass"},
                layers, mount="ground", hollow=("Aluminium",))

# ====================================================================== TOW TRUCK
@design
def tow_truck():
    WH, WH_D, GY, GY_L, DK, DK2, AMB, RED, LAMP, GL, OR = "#eceef0", "#c2c7cd", "#767e88", "#b9c0c8", "#3a3f47", "#22262b", "#f79a17", "#c8261f", "#fff5c8", "#55758f", "#d8731f"
    R, WZF, WZR, TXF = .52, 2.55, -1.85, 1.02
    body, boom, glass, lights, trim = [], [], [], [], []
    arch = lambda n, z, r, c=DK2: cylx(n, -1.6, 1.6, r, c, y=R, z=z, mode="sub")
    # cab: a tall box behind a sloping bonnet
    cab = grp("cab", [side("s", [(.28, .78), (1.95, .78), (1.95, 1.75), (1.62, 2.55), (1.35, 2.68), (.28, 2.68)], -1.15, 1.15, WH),
                      bx("round", -1.13, 1.13, .7, 2.66, .3, 1.96, WH, round=.14, mode="intersect"),
                      bx("inside", -1.05, 1.05, 1.2, 2.55, .42, 1.6, DK, mode="sub"),
                      grp("ws_cut", [bx("h", -.99, .99, -.36, .36, -.3, .3, DK)], at=[0, 2.15, 1.80], rotate=[-22.4, 0, 0], mode="sub"),
                      bx("win_side", -1.4, 1.4, 1.80, 2.42, .70, 1.45, DK, mode="sub", round=.08)])
    bonnet = grp("bonnet", [side("s", [(1.9, .80), (3.22, .80), (3.22, 1.45), (3.0, 1.62), (1.9, 1.82)], -.78, .78, WH),
                            bx("round", -.77, .77, .7, 2.0, 1.8, 3.26, WH, round=.3, mode="intersect"),
                            grp("top_seam", [bx("l", -.012, .012, 1.4, 2.0, 1.9, 3.2, WH_D)], mode="seam", blend=.015)])
    body += [cab, bonnet]
    # front fenders: half rings over the wheels
    for sx in (1, -1):
        body.append(grp(f"fender{sx}", [cylx("o", sx*.72 if sx > 0 else -1.18, 1.18 if sx > 0 else -.72, R+.24, WH, y=R, z=WZF, round=.1),
                                        cylx("i", -1.5, 1.5, R+.07, DK2, y=R, z=WZF, mode="sub"),
                                        bx("low", -1.5, 1.5, -1, .62, 0, 4, WH, mode="sub")]))
        body.append(bx(f"runboard{sx}", min(sx*.8, sx*1.18), max(sx*.8, sx*1.18), .56, .66, 1.0, 1.9, GY_L, round=.3))
        body.append(cylz(f"tank{sx}", .92, 1.9, .26, GY_L, x=sx*.93, y=.8, round=.2))
        body.append(cylz(f"tank_band{sx}", 1.1, 1.18, .272, DK, x=sx*.93, y=.8)); body.append(cylz(f"tank_band2{sx}", 1.62, 1.70, .272, DK, x=sx*.93, y=.8))
        body.append(rod(f"m_arm{sx}", (sx*1.1, 2.15, 1.72), (sx*1.36, 2.1, 1.82), .025, DK2))
        body.append(rod(f"m_arm2{sx}", (sx*1.1, 1.75, 1.72), (sx*1.36, 1.85, 1.82), .025, DK2))
        body.append(bx(f"mirror{sx}", min(sx*1.3, sx*1.45), max(sx*1.3, sx*1.45), 1.8, 2.28, 1.76, 1.88, DK, round=.3))
        body.append(bx(f"handle{sx}", min(sx*1.14, sx*1.19), max(sx*1.14, sx*1.19), 1.55, 1.62, .62, .82, GY, round=.4))
        body.append(grp(f"door_line{sx}", [bx("o", sx*1.13-.04, sx*1.13+.04, .92, 2.5, .5, 1.62, WH_D), bx("i", -2, 2, .94, 2.48, .52, 1.60, WH_D, mode="sub")]))
    # headboard behind the cab, deck bed with tool boxes
    body += [bx("headboard", -1.2, 1.2, 1.0, 2.55, .08, .26, WH, round=.15),
             bx("head_rail", -1.22, 1.22, 2.5, 2.66, .04, .30, WH_D, round=.3)]
    for sx in (1, -1):
        x0, x1 = sorted((sx*.62, sx*1.22))
        body.append(grp(f"boxes{sx}", [bx("b", x0, x1, .72, 1.52, -3.35, .12, WH, round=.06), arch("arch", WZR, R+.1),
                                       grp("doors", [bx("s", min(sx*1.19, sx*1.26), max(sx*1.19, sx*1.26), .84, 1.40, -.02, .02, DK)], at=[0, 0, -.55], repeat=lin(1, 1, 2, 0, 0, .56), mode="sub"),
                                       bx("seam_a", sx*1.2-.03, sx*1.2+.03, .84, 1.42, -1.12, -1.09, DK, mode="sub"), bx("seam_b", sx*1.2-.03, sx*1.2+.03, .84, 1.42, -2.68, -2.65, DK, mode="sub")]))
        for i, z in enumerate((-.3, -.9, -2.95)):
            body.append(bx(f"latch{sx}{i}", min(sx*1.2, sx*1.25), max(sx*1.2, sx*1.25), 1.10, 1.17, z-.1, z+.1, GY, round=.4))
        body.append(bx(f"stripe{sx}", min(sx*1.19, sx*1.235), max(sx*1.19, sx*1.235), 1.44, 1.50, -3.33, .1, OR))
        body.append(grp(f"lip{sx}", [bx("l", x0, x1, 1.50, 1.60, -3.38, .1, GY_L, round=.3)]))
    body += [bx("deck", -.64, .64, .9, 1.16, -3.3, .1, DK),
             bx("rib", -.55, .55, 1.14, 1.19, -.03, .03, GY, repeat=lin(1, 1, 1))]
    body.pop()
    body += [grp("deck_ribs", [bx("r", -.6, .6, 1.14, 1.19, -.04, .04, GY)], at=[0, 0, -1.6], repeat=lin(1, 1, 9, 0, 0, .34)),
             bx("tailboard", -1.22, 1.22, .72, 1.22, -3.45, -3.3, WH_D, round=.2)]
    # chassis, bumpers, step
    trim += [bx("rail", .3, .46, .55, .9, -3.4, 3.26, DK, mirror="x"), bx("belly", -.6, .6, .7, .92, -3.3, 2.0, DK2),
             cylx("axle_f", -1.0, 1.0, .08, DK2, y=R, z=WZF), cylx("axle_r", -.95, .95, .1, DK2, y=R, z=WZR), ball("diff", [0, R, WZR], .34, DK),
             bx("bumper", -1.2, 1.2, .55, .86, 3.18, 3.44, GY_L, round=.35), bx("bumper_low", -.7, .7, .58, .68, 3.40, 3.48, DK2, round=.3),
             bx("rear_bar", -1.15, 1.15, .5, .66, -3.52, -3.36, DK, round=.3), bx("flap", .76, 1.16, .3, .95, -2.62, -2.56, DK2, mirror="x"),
             bx("grille_back", -.56, .56, .9, 1.5, 3.19, 3.255, DK2, round=.1),
             grp("grille_bars", [bx("b", -.022, .022, .92, 1.48, 3.23, 3.28, GY_L, round=.3)], at=[0, 0, 0], repeat=lin(6, 1, 1, .16, 0, 0)),
             bx("grille_mid", -.56, .56, 1.19, 1.23, 3.23, 3.29, GY_L), grp("grille_frame", [bx("o", -.62, .62, .86, 1.55, 3.19, 3.29, GY_L, round=.12), bx("i", -.55, .55, .93, 1.48, 3.0, 3.5, GY_L, mode="sub")]),
             rod("wiper", (.1, 1.9, 1.905), (.6, 2.1, 1.825), .018, DK2), rod("wiper2", (-.55, 1.9, 1.905), (-.05, 2.1, 1.825), .018, DK2),
             cyl("exhaust", [-.98, 2.0, .18], .085, 2.0, GY_L), cyl("exhaust_tip", [-.98, 3.02, .18], .1, .12, DK)]
    # the boom: two posts, an A arm to the rear, braces, a sheave, cables and a hook
    TOP = (0, 2.98, -2.9)
    boom += [bx("pedestal", -.5, .5, 1.1, 1.5, -1.15, -.3, DK, round=.2), cylx("pivot", -.62, .62, .13, GY_L, y=1.48, z=-.72, round=.3)]
    for sx in (1, -1):
        boom += [rod(f"arm{sx}", (sx*.38, 1.45, -.72), (sx*.2, 2.98, -2.9), .11, GY, rd=.1),
                 rod(f"ram{sx}", (sx*.5, 1.2, -1.6), (sx*.31, 2.13, -1.7), .06, GY_L),
                 rod(f"ram_case{sx}", (sx*.5, 1.15, -1.6), (sx*.42, 1.6, -1.65), .09, DK),
                 rod(f"mast{sx}", (sx*.8, 1.0, -.05), (sx*.34, 2.95, -.15), .06, DK),
                 rod(f"stay{sx}", (sx*.34, 2.95, -.15), (sx*.2, 3.02, -2.9), .022, DK2),
                 cylx(f"cheek{sx}", sx*.14 if sx > 0 else -.26, .26 if sx > 0 else -.14, .18, GY_L, y=2.98, z=-2.9, round=.3)]
    boom += [rod("mast_top", (-.36, 2.95, -.15), (.36, 2.95, -.15), .07, DK), cylx("sheave", -.1, .1, .2, DK, y=2.98, z=-2.95, round=.4),
             cylx("axle_top", -.3, .3, .05, DK2, y=2.98, z=-2.9), cylx("brace", -.3, .3, .07, GY_L, y=2.2, z=-1.79),
             cylx("winch", -.36, .36, .22, DK2, y=1.55, z=-.35, round=.2), bx("winch_side", .34, .42, 1.15, 1.8, -.6, -.1, GY, mirror="x", round=.3),
             rod("cable_top", (0, 1.70, -.35), (0, 3.14, -2.9), .028, DK2),
             rod("cable_drop", (0, 2.95, -3.14), (0, 1.85, -3.55), .022, DK2), rod("cable_back", (0, 2.86, -2.95), (0, 3.05, -3.1), .022, DK2),
             bx("hook_block", -.11, .11, 1.62, 1.9, -3.66, -3.46, AMB, round=.3),
             cyl("hook_shank", [0, 1.55, -3.56], .035, .2, GY_L),
             grp("hook", [cyl("o", [0, 0, 0], .14, .07, GY_L, axis="x", round=.5), cyl("i", [0, 0, 0], .08, .2, GY_L, axis="x", mode="sub"), bx("gap", -.1, .1, 0, .2, .02, .2, GY_L, mode="sub")], at=[0, 1.34, -3.56])]
    # lights
    lights += [bx("bar_base", -.82, .82, 2.66, 2.74, .9, 1.24, DK, round=.3), bx("bar_l", .18, .8, 2.73, 2.90, .92, 1.22, AMB, round=.5), bx("bar_r", -.8, -.18, 2.73, 2.90, .92, 1.22, AMB, round=.5),
               bx("bar_mid", -.19, .19, 2.73, 2.86, .94, 1.20, "#e8ecef", round=.3),
               grp("markers", [ball("m", [0, 2.68, 1.28], [.11, .09, .11], AMB)], at=[0, 0, 0], repeat=lin(4, 1, 1, .467, 0, 0)),
               ball("head_l", [.86, 1.06, 3.02], [.26, .2, .2], LAMP, mirror="x"), ball("turn", [.98, 1.06, 2.96], [.2, .16, .2], AMB, mirror="x"),
               bx("tail", .82, 1.12, .86, 1.04, -3.49, -3.42, RED, round=.4, mirror="x"), bx("tail_amb", .56, .78, .86, 1.04, -3.49, -3.42, AMB, round=.4, mirror="x"),
               ball("side_mark", [1.22, 1.25, -3.2], [.06, .08, .14], AMB, mirror="x")]
    body.append(bx("head_pod", .7, 1.04, .9, 1.19, 2.7, 3.06, WH, round=.4, mirror="x"))
    glass += [grp("windscreen", [bx("p", -1.01, 1.01, -.38, .38, -.035, -.012, GL), bx("shine", -.62, -.5, -.26, .28, -.03, -.008, "#8fb0c8")], at=[0, 2.15, 1.80], rotate=[-22.4, 0, 0]),
              bx("side_pane", 1.085, 1.115, 1.78, 2.44, .68, 1.47, GL, mirror="x"),
              ]
    trim += [bx("ws_post", -.035, .035, 1.79, 2.5, 1.66, 1.93, WH) ] if False else [grp("ws_bar", [bx("b", -.025, .025, -.37, .37, -.05, .005, DK2)], at=[0, 2.15, 1.80], rotate=[-22.4, 0, 0]),
                                                                       bx("win_post", 1.07, 1.155, 1.8, 2.42, 1.15, 1.2, DK2, mirror="x")]
    layers = {"Steel": body, "Steel_boom": boom, "Steel_frame": trim, "Clear_glass": glass, "Plastic_lights": lights}
    mats = {"Steel": "steel", "Steel_boom": "steel", "Steel_frame": "steel", "Clear_glass": "clear_glass", "Plastic_lights": "plastic"}
    parts = {}
    wheels(layers, parts, [(TXF, R, WZF, R, .34), (-TXF, R, WZF, R, .34), (.98, R, WZR, R, .46), (-.98, R, WZR, R, .46)], hub="#c3c9d0", spokes=6)
    for n in layers:
        if n.startswith("Rubber"): mats[n] = "rubber"
        elif n.startswith("Steel_wheel"): mats[n] = "steel"
    return make("White tow truck: long bonnet with a chrome grille and round fenders, cab with light bar, tool box bed, twin-beam boom with rams, winch, cables and hook, fuel tanks and exhaust stack.",
                "tow_truck", ["breakdown truck", "wrecker", "recovery truck"], mats, layers, parts=parts, hollow=("Steel",), painted=("Steel",))

# ====================================================================== SEAPLANE
@design
def seaplane():
    WH, WH_D, BL, BL_D, GY, DK, GL = "#eef0f2", "#c9ced5", "#2b6ac0", "#1e4d91", "#8e97a2", "#2a2e35", "#587b96"
    al, gl, steel, prop, rudder = [], [], [], [], []
    FY = 2.05
    def fus(n, off, c, **k):
        prof = [[0, -4.3], [.1+off, -4.25], [.2+off, -3.6], [.38+off, -2.3], [.56+off, -1.0], [.68+off, 0], [.70+off, .9], [.66+off, 1.8], [.56+off, 2.55], [.46+off, 2.95], [0, 3.0]]
        return lathe(n, [0, FY, 0], [[r, y] for r, y in prof], c, rotate=[90, 0, 0], **k)
    cabin = grp("cabin", [side("s", [(-1.5, 2.45), (1.55, 2.45), (1.15, 3.02), (.6, 3.2), (-.7, 3.15), (-1.5, 2.75)], -.6, .6, WH),
                          bx("round", -.58, .58, 2.0, 3.24, -1.6, 1.6, WH, round=.2, mode="intersect")], blend=.06)
    body = [fus("fus", 0, WH), cabin,
            grp("wins", [side("front", [(.82, 2.68), (1.45, 2.64), (1.17, 2.96), (.82, 3.05)], -1, 1, DK),
                         bx("w2", -1, 1, 2.66, 3.02, .14, .68, DK, round=.12), bx("w3", -1, 1, 2.66, 3.0, -.54, .0, DK, round=.12),
                         side("w4", [(-1.15, 2.66), (-.68, 2.66), (-.68, 2.96), (-.95, 2.92)], -1, 1, DK),
                         grp("ws", [bx("h", -.48, .48, -.19, .19, -.4, .4, DK)], at=[0, 2.83, 1.36], rotate=[-44, 0, 0])], mode="sub"),
            grp("stripe", [fus("o", .012, BL), fus("i", -.05, BL, mode="sub"), bx("band", -2, 2, FY+.02, FY+.17, -3.5, 2.2, BL, mode="intersect")]),
            grp("stripe2", [fus("o", .012, BL_D), fus("i", -.05, BL_D, mode="sub"), bx("band", -2, 2, FY-.12, FY-.07, -3.5, 2.2, BL_D, mode="intersect")]),
            grp("cowl", [fus("o", .02, BL), bx("only", -2, 2, FY-.02, 4, 2.15, 2.96, BL, mode="intersect")]),
            grp("cowl_seam", [bx("r", -2, 2, 0, 4, 2.12, 2.15, WH_D)], mode="seam", blend=.02),
            cylz("nose_in", 2.9, 3.06, .3, DK, y=FY, round=.2),
            grp("intake", [ball("h", [.2, 0, 0], [.22, .22, .3], DK)], at=[0, FY-.14, 2.99], mirror="x", mode="sub")]
    al += body
    # high wing with blue tips, struts
    def wing(n, pts, y0, y1, c, **k): return planxz(n, pts, y0, y1, c, **k)
    WY = 3.2
    for sx in (1, -1):
        al.append(wing(f"wing{sx}", [(0, -.45), (0, .95), (sx*3.0, .95), (sx*4.98, .73), (sx*4.98, -.18), (sx*3.0, -.45)], WY, WY+.14, WH, d=0.))
        al.append(grp(f"tip{sx}", [S("cylinder", "r", [0, 0, 0], [.76, .15, .9], BL, round=.3), bx("half", min(0, sx*.5), max(0, sx*.5), -.2, .2, -.6, .6, BL, mode="intersect")], at=[sx*4.97, WY+.07, .275]))
        al.append(cylx(f"le{sx}", sx*.0 if sx > 0 else -3.0, 3.0 if sx > 0 else 0, .07, WH, y=WY+.07, z=.93))
        al.append(bx(f"aileron_line{sx}", min(sx*2.4, sx*4.9), max(sx*2.4, sx*4.9), WY+.12, WY+.18, -.17, -.145, GY, mode="seam", blend=.01))
        steel.append(rod(f"strut{sx}", (sx*.55, 1.85, .45), (sx*2.6, WY+.03, .4), .05, WH_D))
    al.append(bx("wing_root", -.62, .62, WY-.1, WY+.12, -.4, .9, WH, round=.3))
    # tail: fin with blue top, tailplanes
    al += [side("fin", [(-4.35, 2.1), (-2.7, 2.2), (-3.75, 4.05), (-4.45, 4.05)], -.07, .07, WH),
           side("fin_root", [(-3.0, 2.2), (-1.9, 2.3), (-3.1, 2.75)], -.05, .05, WH),
           side("fin_tip", [(-4.47, 4.02), (-3.73, 4.02), (-3.93, 4.36), (-4.38, 4.36)], -.085, .085, BL),
           bx("rudder_line", -.09, .09, 2.3, 4.0, -4.02, -3.99, GY, mode="seam", blend=.01)]
    for sx in (1, -1):
        al.append(wing(f"stab{sx}", [(0, -4.3), (0, -3.2), (sx*1.7, -3.55), (sx*1.7, -4.2)], FY+.18, FY+.27, WH))
        al.append(wing(f"stab_tip{sx}", [(sx*1.68, -4.2), (sx*1.68, -3.555), (sx*1.98, -3.75), (sx*1.95, -4.12)], FY+.175, FY+.275, BL))
        al.append(bx(f"elev_line{sx}", min(sx*.3, sx*1.6), max(sx*.3, sx*1.6), FY+.25, FY+.3, -4.0, -3.975, GY, mode="seam", blend=.01))
    # floats: a lathe body flattened on top, with bow tip and blue rubbing strake
    FX = 1.25
    def pon(n, off, c):
        prof = [[0, -3.0], [.1+off, -2.95], [.26+off, -2.0], [.38+off, -.6], [.42+off, .6], [.40+off, 1.7], [.30+off, 2.5], [.14+off, 2.95], [0, 3.05]]
        return lathe(n, [0, .46, 0], prof, c, rotate=[90, 0, 0])
    for sx in (1, -1):
        al.append(grp(f"float{sx}", [pon("body", 0, WH), bx("deck", -1, 1, .70, 2, -4, 4, WH, mode="sub")], at=[sx*FX, 0, 0]))
        al.append(grp(f"strake{sx}", [pon("o", .016, BL), bx("band", -1, 1, .46, .58, -2.8, 2.75, BL, mode="intersect")], at=[sx*FX, 0, 0]))
        al.append(grp(f"bow{sx}", [pon("o", .012, BL), bx("only", -1, 1, 0, 1, 2.68, 3.2, BL, mode="intersect"), bx("deck", -1, 1, .715, 2, -4, 4, BL, mode="sub")], at=[sx*FX, 0, 0]))
        al.append(bx(f"deck_walk{sx}", sx*FX-.13, sx*FX+.13, .69, .72, -1.6, 1.4, GY, round=.3))
        al.append(rod(f"water_rudder{sx}", (sx*FX, .46, -2.9), (sx*FX, .2, -3.05), .05, GY))
        for z, zt in ((1.15, .8), (-.75, -.55)):
            steel.append(rod(f"leg{sx}{z}", (sx*FX, .66, z), (sx*.42, 1.65, zt), .065, WH_D))
        steel.append(rod(f"diag{sx}", (sx*FX, .66, -.75), (sx*.42, 1.62, .8), .045, WH_D))
    steel += [cylx("spreader_f", -FX, FX, .045, WH_D, y=.72, z=1.15), cylx("spreader_b", -FX, FX, .045, WH_D, y=.72, z=-.75)]
    # glass
    gl += [grp("panes", [side("s", [(-1.2, 2.62), (1.47, 2.6), (1.15, 3.02), (-.9, 3.06)], -.545, .545, GL), side("in", [(-1.15, 2.6), (1.40, 2.56), (1.1, 2.97), (-.85, 3.0)], -.5, .5, GL, mode="sub")]),
           grp("windscreen", [bx("p", -.5, .5, -.2, .2, -.02, .005, GL)], at=[0, 2.83, 1.31], rotate=[-44, 0, 0])]
    al.append(grp("ws_bar", [bx("b", -.02, .02, -.2, .2, -.03, .03, WH)], at=[0, 2.83, 1.33], rotate=[-44, 0, 0]))
    # propeller
    prop += [lathe("spinner", [0, FY, 3.02], [[.21, 0], [.2, .1], [.13, .24], [0, .31]], GY, rotate=[90, 0, 0]),
             cylz("back", 2.96, 3.06, .22, DK, y=FY)]
    for i, a in enumerate((90, 210, 330)):
        prop.append(grp(f"blade{i}", [ball("b", [0, .6, 0], [.22, 1.0, .07], DK, rotate=[0, 24, 0]), ball("tip", [0, 1.04, 0], [.15, .2, .05], "#f2b51c", rotate=[0, 24, 0])], at=[0, FY, 3.08], rotate=[0, 0, a-90]))
    return make("Seaplane, 11 m span: white and blue high-wing plane with strutted wings and framed cabin windows, three-blade propeller, fin and tailplanes, two floats with decks and water rudders on braced legs.",
                "seaplane", ["floatplane", "water plane", "float plane"], {"Aluminium": "aluminium", "Steel": "steel", "Clear_glass": "clear_glass", "Steel_propeller": "steel"},
                {"Aluminium": al, "Steel": steel, "Clear_glass": gl, "Steel_propeller": prop}, mount="water",
                parts={"propeller": spin(["Steel_propeller"], (0, FY, 3.05), (0, 0, 1))}, hollow=("Aluminium",), painted=("Aluminium",))

# ====================================================================== STEAM LOCOMOTIVE
def spoked(x, z, R, n=10, W=.14, tyre="#4a4f58", spoke="#8b929c", hub="#b88a35"):
    s = 1 if x > 0 else -1
    return [grp("rim", [cylx("o", -W/2, W/2, R, tyre, round=.1), cylx("i", -W, W, R*.80, tyre, mode="sub")], at=P(x, R, z)),
            grp("flange", [cylx("o", -.025, .025, R+.001, spoke), cylx("i", -.1, .1, R*.76, spoke, mode="sub")], at=P(x-s*W*.42, R, z)),
            grp("spokes", [box("sp", [0, R*.45, 0], P(W*.45, R*.74, R*.085), spoke, round=.3)], at=P(x, R, z), repeat=rad(n, 0, "x")) if False else
            grp("spokes", [box("sp", [0, 0, 0], P(W*.45, R*1.66, R*.085), spoke, rotate=[180.0*i/(n//2), 0, 0]) for i in range(n//2)], at=P(x, R, z)),
            cylx("hub", x-W*.55, x+W*.55, R*.2, tyre, y=R, z=z, round=.2), cylx("boss", x+s*W*.3, x+s*W*.75, R*.09, hub, y=R, z=z, round=.4)]

@design
def steam_locomotive():
    BK, BK2, GY, DK, BR, GO, GO_D, WD, WD_D, RED, LAMP, GL = "#626873", "#4c515a", "#959da8", "#33363c", "#7d5030", "#daa838", "#aa7d25", "#8f5a35", "#6a4128", "#a8372a", "#ffe9a3", "#4c6470"
    BY = 2.25
    body, brass, cab, glass = [], [], [], []
    def along(n, z0, z1, r, c, y=BY, **k): return cylz(n, z0, z1, r, c, y=y, **k)
    # boiler, smokebox, frame
    body += [along("boiler", -1.6, 3.0, .78, BK, round=.05), along("smokebox", 3.0, 4.05, .83, BK2, round=.12),
             along("door", 4.02, 4.14, .64, BK, round=.4), along("door_ring", 4.0, 4.09, .72, GY, round=.3),
             bx("saddle", -.55, .55, 1.05, 1.75, 2.75, 3.75, BK2, round=.15),
             bx("frame_l", .50, .66, .98, 1.22, -4.0, 4.3, BK2, mirror="x"), bx("frame_in", -.55, .55, 1.0, 1.55, -1.6, 2.8, DK),
             bx("foot", .66, 1.12, 1.52, 1.62, -1.7, 4.25, BK, mirror="x", round=.3), bx("foot_edge", 1.08, 1.14, 1.46, 1.60, -1.7, 4.25, WD, mirror="x"),
             *[bx(f"bracket{i}", .58, 1.02, 1.18, 1.55, z-.05, z+.05, BK2, mirror="x") for i, z in enumerate((-1.3, .2, 1.7))],
             bx("buffer_beam", -1.18, 1.18, .95, 1.32, 4.15, 4.38, RED, round=.15),
             cylz("buffer", 4.36, 4.62, .1, GY, x=.78, y=1.14, round=.2), cylz("buffer_head", 4.56, 4.68, .19, GY, x=.78, y=1.14, round=.3),
             cylz("buffer_l", 4.36, 4.62, .1, GY, x=-.78, y=1.14, round=.2), cylz("buffer_head_l", 4.56, 4.68, .19, GY, x=-.78, y=1.14, round=.3),
             bx("deck_rear", -1.15, 1.15, 1.18, 1.38, -4.3, -1.6, BK2, round=.2), bx("rear_beam", -1.18, 1.18, .95, 1.3, -4.4, -4.22, RED, round=.15),
             cylx("pin", -.1, .1, .12, GY, y=1.05, z=-4.45)]
    # cylinders and valve chests
    for sx in (1, -1):
        x0, x1 = sorted((sx*.62, sx*1.1))
        body += [along("cyl%d" % sx, 2.75, 3.85, .36, BK, y=1.0, round=.1) | {"at": P(sx*.93, 1.0, 3.3)},
                 cylz(f"cyl_cap{sx}", 3.84, 3.93, .27, GO, x=sx*.93, y=1.0, round=.3),
                 cylz(f"cyl_band{sx}", 2.82, 2.92, .375, GO, x=sx*.93, y=1.0, round=.2), cylz(f"cyl_band2{sx}", 3.68, 3.78, .375, GO, x=sx*.93, y=1.0, round=.2),
                 bx(f"chest{sx}", x0, x1, 1.25, 1.55, 2.9, 3.7, BK2, round=.3),
                 rod(f"pipe{sx}", (sx*.8, 1.5, 3.45), (sx*.6, 2.0, 3.45), .12, BK2)]
        # side rods, connecting rod, piston rod
        body += [bx(f"siderod{sx}", sx*1.03-.035, sx*1.03+.035, .62, .76, -2.95+.0, .55, GY, round=.4),
                 rod(f"conrod{sx}", (sx*1.08, .69, -1.2), (sx*1.02, 1.0, 1.95), .055, GY),
                 rod(f"piston{sx}", (sx*1.0, 1.0, 1.8), (sx*.95, 1.0, 2.8), .05, "#a9b0b9"),
                 bx(f"crosshead{sx}", sx*1.0-.07, sx*1.0+.07, .9, 1.12, 1.85, 2.1, BK2, round=.3),
                 rod(f"guide{sx}", (sx*.98, 1.18, 1.55), (sx*.98, 1.18, 2.8), .035, GY), rod(f"guide_drop{sx}", (sx*.98, 1.18, 1.6), (sx*.6, 1.18, 1.6), .04, BK2)]
        for z in (-2.95, -1.2, .55):
            body.append(cylx(f"pin{sx}{int(z*10)}", sx*.82 if sx > 0 else -1.12, 1.12 if sx > 0 else -.82, .09, GY, y=.69, z=z, round=.3))
    # cowcatcher: a V of slats running down from the beam
    for i, x in enumerate((-1.0, -.75, -.5, -.25, 0, .25, .5, .75, 1.0)):
        body.append(rod(f"slat{i}", (x*.95, .98, 4.32), (x*1.05, .14, 5.15-abs(x)*.62), .045, BK))
    for sx in (1, -1):
        body.append(rod(f"cow_base{sx}", (0, .14, 5.16), (sx*1.07, .14, 4.52), .07, BK2))
        body.append(rod(f"cow_side{sx}", (sx*1.07, .14, 4.52), (sx*1.0, 1.0, 4.28), .06, BK2))
    # stack
    body += [lathe("stack", [0, 0, 3.5], [[.34, 2.95], [.27, 3.1], [.23, 3.7], [.3, 3.9], [.55, 4.35], [.60, 4.42], [.60, 4.55], [.50, 4.55]], BK2),
             cyl("stack_hole", [0, 4.55, 3.5], .42, .5, DK, mode="sub")]
    body = [s for s in body if s["name"] != "stack_hole"]
    body.append(grp("stack_top", [lathe("cup", [0, 0, 0], [[.2, -.2], [.55, .12], [.60, .18], [.60, .3]], BK2), cyl("h", [0, .3, 0], .44, .5, DK, mode="sub")], at=[0, 4.3, 3.5]))
    body[-2] = lathe("stack", [0, 0, 3.5], [[.34, 2.95], [.27, 3.1], [.23, 3.7], [.3, 3.9], [.42, 4.15]], BK2)
    # domes, lamp, bell
    def dome(n, z, r, h, c, cap):
        y = BY+.66
        return [lathe(f"{n}", [0, y, z], [[r*1.28, 0], [r*1.05, .14], [r, .2], [r, h*.62], [r*.82, h*.85], [r*.45, h*.99], [0, h*1.02]], c),
                cyl(f"{n}_band", [0, y+h*.6, z], r*1.08, .08, cap, round=.4), ball(f"{n}_knob", [0, y+h*1.06, z], [r*.5, r*.4, r*.5], cap), cyl(f"{n}_pin", [0, y+h*1.2, z], r*.1, h*.2, cap, round=.5)]
    body += dome("sand_dome", 2.15, .34, .66, BK, GY) + dome("bell_dome", 1.1, .34, .72, BK2, GO)
    brass += dome("steam_dome", -.55, .40, .92, GO, GO_D)
    for i, z in enumerate((-.0, .95, 1.95, 2.98)):
        brass.append(grp(f"band{i}", [along("o", -.05, .05, .805, GO), along("i", -.2, .2, .76, GO, mode="sub")], at=[0, 0, z-.3 if i < 3 else z]))
    brass += [cylz("handrail", -1.6, 4.0, .03, GO, x=.9, y=BY+.22), cylz("handrail_l", -1.6, 4.0, .03, GO, x=-.9, y=BY+.22),
              *[rod(f"rail_stub{i}{sx}", (sx*.74, BY+.2, z), (sx*.9, BY+.22, z), .025, GO) for i, z in enumerate((-1.2, .6, 2.6, 3.7)) for sx in (1, -1)],
              along("knob_ring", 4.12, 4.18, .17, GO, round=.4), along("knob", 4.15, 4.28, .07, GO, round=.5),
              cylx("whistle_bar", -.2, .2, .025, GO, y=BY+.9, z=-1.25), cyl("whistle", [0, BY+1.0, -1.25], .06, .42, GO, round=.3)]
    # headlamp on the smokebox
    body += [bx("lamp_shelf", -.28, .28, 3.0, 3.1, 3.82, 4.25, BK), bx("lamp_box", -.25, .25, 3.08, 3.56, 3.84, 4.2, BR, round=.15), bx("lamp_cap", -.3, .3, 3.52, 3.60, 3.8, 4.26, BK, round=.3),
             cyl("lamp_vent", [0, 3.66, 4.0], .1, .14, BK)]
    brass += [cylz("lamp_ring", 4.18, 4.27, .2, GO, y=3.32, round=.3)]
    glass += [cylz("lamp_lens", 4.2, 4.30, .15, LAMP, y=3.32, round=.5)]
    # cab
    cab += [grp("shell", [bx("o", -1.2, 1.2, 1.36, 3.8, -3.6, -1.55, WD, round=.03), bx("i", -1.1, 1.1, 1.45, 3.5, -3.5, -1.65, WD_D, mode="sub"),
                          bx("back", -.75, .75, 1.45, 3.3, -3.9, -3.3, WD_D, mode="sub"),
                          bx("side_win", -2, 2, 2.45, 3.28, -3.2, -2.55, WD_D, mode="sub", round=.06), bx("side_win2", -2, 2, 2.45, 3.28, -2.35, -1.78, WD_D, mode="sub", round=.06),
                          bx("front_win", .82, 1.05, 2.75, 3.28, -1.8, -1.3, WD_D, mode="sub", mirror="x", round=.3), cylz("arch_clip", -5, 0, 1.8, WD, y=2.0, mode="intersect")]),
            bx("belt", -1.24, 1.24, 2.22, 2.34, -3.64, -1.51, WD_D, round=.3),
            grp("panel_frame", [bx("o", 1.17, 1.235, 1.55, 2.08, -3.35, -1.8, GO_D), bx("i", 1.0, 1.4, 1.62, 2.01, -3.28, -1.87, GO_D, mode="sub")], mirror="x")]
    cab[1] = grp("belt", [bx("o", -1.24, 1.24, 2.22, 2.34, -3.64, -1.51, WD_D, round=.3), bx("i", -1.1, 1.1, 2.0, 2.6, -3.5, -1.65, WD_D, mode="sub"), bx("back", -.75, .75, 2.0, 2.6, -3.9, -3.3, WD_D, mode="sub")])
    body += [grp("roof", [cylz("o", -3.95, -1.3, 1.9, BK2, y=2.02), cylz("i", -5, 0, 1.78, BK2, y=2.0, mode="sub"), bx("cut", -1.38, 1.38, 3.45, 5, -4, -1, BK2, mode="intersect")]),
             bx("bunker", -1.15, 1.15, 1.36, 2.3, -4.2, -3.55, BK, round=.06), bx("coal_hole", -1.0, 1.0, 2.0, 2.6, -4.1, -3.65, DK, mode="sub"),
             bx("bunker_rim", -1.19, 1.19, 2.26, 2.34, -4.24, -3.55, BK2, round=.3)]
    body = [s for s in body if s["name"] not in ("coal_hole", "bunker_rim")]
    for i, (x, z, d) in enumerate(((-.6, -3.9, .5), (0, -3.85, .62), (.6, -3.92, .48), (-.25, -4.0, .4), (.35, -3.75, .4))):
        body.append(ball(f"coal{i}", [x, 2.25, z], [d, d*.6, d*.8], DK, rotate=[0, 37*i, 15]))
    glass += [bx("win", 1.13, 1.155, 2.43, 3.3, -3.22, -2.53, GL, mirror="x"), bx("win2", 1.13, 1.155, 2.43, 3.3, -2.37, -1.76, GL, mirror="x"),
              bx("fwin", .8, 1.07, 2.73, 3.3, -1.62, -1.595, GL, mirror="x")]
    cab += [bx("sash", 1.19, 1.22, 2.45, 3.28, -2.89, -2.85, WD_D, mirror="x")]
    for sx in (1, -1):
        body += [bx(f"step{sx}", min(sx*.95, sx*1.22), max(sx*.95, sx*1.22), .55, .63, -2.4, -2.0, BK2), bx(f"step_arm{sx}", sx*1.02-.03, sx*1.02+.03, .58, 1.3, -2.24, -2.16, BK2)]
    brass += [rod("grab", (1.25, 1.5, -1.6), (1.25, 3.1, -1.6), .028, GO, mirror="x")]
    layers = {"Iron": body, "Brass": brass, "Lumber_cab": cab, "Clear_glass": glass}
    mats = {"Iron": "iron", "Brass": "brass", "Lumber_cab": "lumber", "Clear_glass": "clear_glass"}
    parts = {}
    axles = [(-2.95, .75), (-1.2, .75), (.55, .75), (2.55, .40), (3.95, .40)]
    for i, (z, R) in enumerate(axles, 1):
        n = f"Iron_wheels_{i}"
        x = .84 if i < 4 else .72
        layers[n] = [cylx("axle", -x, x, .08, "#2b2e33", y=R, z=z), *spoked(x, z, R, n=12 if i < 4 else 8), grp("other", spoked(-x, z, R, n=12 if i < 4 else 8))]
        mats[n] = "iron"; parts[f"wheels_{i}"] = spin([n], (0, R, z))
    body.append(bx("pilot_truck", -.45, .45, .42, 1.05, 3.1, 3.4, BK2))
    return make("Old steam locomotive: boiler with brass bands and handrails, smokebox door, flared stack, headlamp, sand, bell and brass steam domes, wooden cab with arched roof and coal bunker, cylinders and rods, three spoked driver axles, pilot wheels and a cowcatcher.",
                "steam_locomotive", ["steam engine", "locomotive", "steam train"], mats, layers, parts=parts, hollow=("Iron",))

# ====================================================================== STEAMBOAT
@design
def steamboat():
    WH, WH_D, CR, RED, RED_D, BK, BK2, DECK, DECK_D, GL, GL_F, GO, IRN = "#f8f5ec", "#ded8c8", "#fffcf2", "#c8503a", "#9c3a2c", "#33363d", "#24262c", "#b48a5e", "#8f6b45", "#3b5263", "#4a3b32", "#d0892c", "#3a3d43"
    hull, house, deck, rail, stack, wheel, glass, flag, trim = [], [], [], [], [], [], [], [], []
    def plan(d): return [(-3.3+d, -11.0+d), (3.3-d, -11.0+d), (3.7-d, -7.0), (3.7-d, 5.0), (3.05-d, 8.6), (1.7-d*.7, 11.4-d*.6), (.0, 13.0-d*1.6), (-1.7+d*.7, 11.4-d*.6), (-3.05+d, 8.6), (-3.7+d, 5.0), (-3.7+d, -7.0)]
    hull += [planxz("top", plan(0), .75, 1.75, BK), planxz("mid", plan(.35), .35, .8, BK), planxz("low", plan(.85), 0, .4, BK2),
             planxz("strake", plan(-.09), 1.58, 1.82, RED), planxz("boot", plan(-.03), .95, 1.05, RED_D)]
    deck += [planxz("main", plan(.14), 1.72, 1.90, DECK)]
    def storey(n, x, z0, z1, y0, y1, winz, nz, door_every=None):
        house.append(bx(f"{n}_box", -x, x, y0, y1, z0, z1, WH))
        house.append(bx(f"{n}_trim", -x-.08, x+.08, y1-.16, y1, z0-.08, z1+.08, WH_D))
        dz = (z1-z0)/nz; h = y1-y0
        glass.append(grp(f"{n}_side", [bx("w", x-.02, x+.035, y0+h*.28, y0+h*.74, -dz*.28, dz*.28, GL, mirror="x")], at=[0, 0, (z0+z1)/2], repeat=lin(1, 1, nz, 0, 0, dz)))
        trim.append(grp(f"{n}_frames", [bx("lintel", x-.02, x+.08, y0+h*.74, y0+h*.80, -dz*.34, dz*.34, RED, mirror="x"), bx("sill", x-.02, x+.08, y0+h*.23, y0+h*.28, -dz*.34, dz*.34, RED, mirror="x"),
                                        bx("mull", x, x+.05, y0+h*.28, y0+h*.74, -.025, .025, CR, mirror="x")], at=[0, 0, (z0+z1)/2], repeat=lin(1, 1, nz, 0, 0, dz)))
        for i, (z, sg) in enumerate(((z1, 1), (z0, -1))):
            glass.append(grp(f"{n}_end{i}", [bx("w", -.33, .33, y0+h*.28, y0+h*.74, -.03, .03, GL)], at=[0, 0, z+sg*.01], repeat=lin(3, 1, 1, x*.62, 0, 0)))
            trim.append(grp(f"{n}_endf{i}", [bx("lintel", -.42, .42, y0+h*.74, y0+h*.80, -.06, .06, RED)], at=[0, 0, z+sg*.01], repeat=lin(3, 1, 1, x*.62, 0, 0)))
    def railing(n, x, z0, z1, y, posts, ends=True):
        h = .8; dz = (z1-z0)/(posts-1); nx = max(3, round(2*x/.75)); dx = 2*x/nx
        rail.append(grp(f"{n}_posts", [bx("p", x-.035, x+.035, 0, h, -.035, .035, CR, mirror="x")], at=[0, y, (z0+z1)/2], repeat=lin(1, 1, posts, 0, 0, dz)))
        rail.append(bx(f"{n}_top", x-.06, x+.06, y+h, y+h+.09, z0-.06, z1+.06, RED, mirror="x"))
        rail.append(bx(f"{n}_mid", x-.03, x+.03, y+h*.48, y+h*.54, z0, z1, CR, mirror="x"))
        if ends:
            for i, z in enumerate((z0, z1)):
                rail.append(grp(f"{n}_eposts{i}", [bx("p", -.035, .035, 0, h, -.035, .035, CR)], at=[0, y, z], repeat=lin(nx+1, 1, 1, dx, 0, 0)))
                rail.append(bx(f"{n}_etop{i}", -x, x, y+h, y+h+.09, z-.06, z+.06, RED)); rail.append(bx(f"{n}_emid{i}", -x, x, y+h*.48, y+h*.54, z-.03, z+.03, CR))
    def floor(n, x, z0, z1, y, nose=.9):
        deck.append(planxz(f"{n}", [(-x, z0), (x, z0), (x, z1-nose), (x*.55, z1), (-x*.55, z1), (-x, z1-nose)], y, y+.18, DECK))
        deck.append(planxz(f"{n}_edge", [(-x-.06, z0-.06), (x+.06, z0-.06), (x+.06, z1-nose), (x*.57, z1+.07), (-x*.57, z1+.07), (-x-.06, z1-nose)], y-.04, y+.08, RED))
    # main deck house with posts carrying the gallery
    storey("s1", 2.6, -9.2, 5.0, 1.9, 4.2, 0, 11)
    floor("d2", 3.5, -10.4, 7.6, 4.2)
    house.append(grp("posts1", [bx("p", 3.22, 3.36, 1.9, 4.2, -.07, .07, CR, mirror="x")], at=[0, 0, -2.0], repeat=lin(1, 1, 9, 0, 0, 2.0)))
    house.append(cyl("post_bow", [1.5, 3.05, 7.3], .08, 2.35, CR, mirror="x"))
    railing("r2", 3.42, -10.25, 6.6, 4.38, 16)
    storey("s2", 2.3, -8.4, 4.0, 4.38, 6.5, 0, 10)
    floor("d3", 3.0, -9.2, 5.6, 6.5)
    house.append(grp("posts2", [bx("p", 2.85, 2.97, 4.38, 6.5, -.06, .06, CR, mirror="x")], at=[0, 0, -2.15], repeat=lin(1, 1, 8, 0, 0, 1.9)))
    railing("r3", 2.92, -9.05, 4.6, 6.68, 13)
    storey("s3", 1.5, -6.6, .6, 6.68, 8.2, 0, 7)
    house.append(bx("s3_roof", -1.75, 1.75, 8.2, 8.34, -6.85, .85, WH_D, round=.2))
    # pilot house
    storey("pilot", 1.15, .9, 3.2, 6.68, 9.2, 0, 2)
    glass.append(bx("pilot_front", -.95, .95, 8.05, 8.85, 3.2, 3.25, GL)); trim.append(grp("pilot_bars", [bx("m", -.03, .03, 8.05, 8.85, 3.2, 3.29, CR)], at=[0, 0, 0], repeat=lin(3, 1, 1, .48, 0, 0)))
    house += [planxz("pilot_roof", [(-1.5, .6), (1.5, .6), (1.5, 2.9), (.8, 3.55), (-.8, 3.55), (-1.5, 2.9)], 9.2, 9.36, RED),
              bx("pilot_cap", -.9, .9, 9.34, 9.56, 1.1, 2.6, WH, round=.4), ball("pilot_knob", [0, 9.6, 1.85], [.3, .3, .3], GO)]
    # stacks with crowns and a brace
    for sx in (1, -1):
        x = sx*1.95; z = 4.3
        stack += [cyl(f"stack{sx}", [x, 9.2, z], .5, 5.6, BK), cyl(f"stack_base{sx}", [x, 6.85, z], .66, .4, BK2, round=.2),
                  cyl(f"stack_band{sx}", [x, 11.0, z], .53, .46, GO), cyl(f"stack_ring{sx}", [x, 11.95, z], .58, .2, BK2, round=.3),
                  bowl(f"crown{sx}", [x, 11.95, z], .8, .85, .16, BK2)]
    stack += [cylx("brace", -1.95, 1.95, .12, IRN, y=11.4, z=4.3)]
    # bow mast, boom and stays
    trim += [cyl("mast", [0, 5.5, 9.4], .13, 7.6, CR), ball("mast_ball", [0, 9.35, 9.4], .36, GO), rod("boom", (0, 3.6, 9.4), (0, 5.4, 12.4), .09, CR),
             rod("stay_a", (0, 9.2, 9.4), (0, 1.8, 12.7), .09, "#9aa0a8"), rod("stay_b", (0, 9.0, 9.4), (0, 5.4, 12.4), .09, "#9aa0a8"),
             rod("stay_l", (0, 8.4, 9.4), (2.6, 1.8, 8.6), .09, "#9aa0a8", mirror="x"),
             cyl("flag_pole", [0, 9.4, -6.2], .07, 2.6, CR), ball("flag_knob", [0, 10.75, -6.2], .2, GO),
             cyl("bitt", [.9, 2.1, 10.7], .13, .45, BK, mirror="x", round=.2), bx("stair", .2, 1.2, 1.9, 2.2, 5.0, 5.5, DECK_D),
             bx("stair2", .2, 1.2, 1.9, 2.5, 5.0, 5.25, DECK_D), bx("door", -.5, .5, 1.9, 3.7, 4.98, 5.06, RED_D), bx("door2", -.45, .45, 4.38, 6.0, 3.98, 4.06, RED_D),
             bx("crate", -2.0, -1.0, 1.88, 2.7, 6.4, 7.3, DECK_D, round=.08), bx("crate2", -2.3, -1.6, 1.88, 2.5, 7.45, 8.1, DECK, round=.08),
             cyl("barrel", [2.0, 2.3, 6.7], .42, .9, DECK_D, round=.25), cyl("barrel2", [1.35, 2.25, 7.5], .38, .8, DECK_D, round=.25)]
    flag += [bx("cloth", -.03, .03, 9.75, 10.6, -7.55, -6.22, CR), bx("s1", -.04, .04, 9.92, 10.08, -7.56, -6.22, RED), bx("s2", -.04, .04, 10.26, 10.42, -7.56, -6.22, RED)]
    # stern paddle wheel: axle across, rims, spokes and boards, carried by two beams
    WZ, WY, WR = -13.4, 2.6, 2.45
    for sx in (1, -1):
        trim += [bx(f"beam{sx}", sx*3.1-.18, sx*3.1+.18, 1.55, 1.95, WZ-.3, -10.6, RED_D), rod(f"hog{sx}", (sx*3.1, 4.3, -10.0), (sx*3.1, 1.9, WZ), .08, IRN),
                 cylx(f"bearing{sx}", sx*3.1-.22, sx*3.1+.22, .35, IRN, y=WY, z=WZ, round=.3), bx(f"bear_post{sx}", sx*3.1-.14, sx*3.1+.14, 1.8, WY, WZ-.18, WZ+.18, IRN)]
    wheel.append(cylx("axle", -3.3, 3.3, .2, IRN, y=WY, z=WZ))
    for i, x in enumerate((-2.6, 0, 2.6)):
        wheel.append(grp(f"rim{i}", [cylx("o", -.11, .11, WR*.86, RED), cylx("i", -.3, .3, WR*.74, RED, mode="sub")], at=[x, WY, WZ]))
        wheel.append(grp(f"rim_in{i}", [cylx("o", -.08, .08, WR*.45, RED_D), cylx("i", -.3, .3, WR*.36, RED_D, mode="sub")], at=[x, WY, WZ]))
        wheel.append(grp(f"spokes{i}", [box("sp", [0, 0, 0], [.14, WR*1.9, .14], RED, rotate=[30*k, 0, 0]) for k in range(6)], at=[x, WY, WZ]))
    for k in range(12):
        a = 30*k
        wheel.append(box(f"board{k}", [0, WY+WR*.93*cs(a), WZ+WR*.93*sn(a)], [5.9, .55, .10], RED if k % 2 else RED_D, rotate=[a, 0, 0]))
    layers = {"Lumber_hull": hull, "Lumber_deck": deck, "Lumber_house": house, "Lumber_rail": rail, "Lumber_trim": trim, "Steel_stack": stack,
              "Clear_glass": glass, "Canvas": flag, "Lumber_wheel": wheel}
    mats = {n: ("lumber" if n.startswith("Lumber") else "steel" if n.startswith("Steel") else "clear_glass" if n == "Clear_glass" else "canvas") for n in layers}
    return make("Paddle steamboat, 29 m: black hull with a red strake, three white deck storeys with galleries and railings, pilot house, two tall crowned stacks, bow mast with boom, flag, cargo and a red stern paddle wheel.",
                "steamboat", ["paddle steamer", "riverboat", "paddle boat", "steamship"], mats, layers, mount="water",
                parts={"paddle_wheel": spin(["Lumber_wheel"], (0, WY, WZ))}, hollow=("Lumber_hull", "Lumber_house"), painted=("Lumber_hull", "Lumber_house", "Lumber_rail", "Lumber_wheel", "Lumber_trim"))

# ====================================================================== TIME MACHINE
@design
def time_machine():
    BR, BR_L, BR_D, BR_DD, BLUE, BLUE_L, CRY, LE, LE_D, WD, WD_D = "#cd9d4a", "#efca78", "#9f7431", "#6e5024", "#6f9fae", "#9ec3cc", "#59d6ee", "#7c4a2e", "#5d341f", "#6e4a2c", "#4f331e"
    base, brass, chair, glass, gem, trim = [], [], [], [], [], []
    base += [planxz("plat", [(-1.35, -.55), (-.95, -1.0), (.95, -1.0), (1.35, -.55), (1.35, .65), (.95, 1.1), (-.95, 1.1), (-1.35, .65)], .09, .2, WD),
             planxz("plat_low", [(-1.27, -.5), (-.9, -.93), (.9, -.93), (1.27, -.5), (1.27, .6), (.9, 1.02), (-.9, 1.02), (-1.27, .6)], 0, .1, WD_D)]
    brass += [planxz("plat_band", [(-1.38, -.56), (-.96, -1.03), (.96, -1.03), (1.38, -.56), (1.38, .66), (.96, 1.13), (-.96, 1.13), (-1.38, .66)], .10, .15, BR_D),
              cylz("feet_pad", -.0, .001, .001, BR)]
    brass.pop()
    for i, (x, z) in enumerate(((-1.15, -.72), (1.15, -.72), (-1.15, .82), (1.15, .82), (0, 1.08))):
        brass.append(ball(f"foot{i}", [x, .07, z], [.2, .14, .2], BR))
    CX, CZ = -.25, -.35
    def C(n, y0, y1, r, c, **k): return cyly(n, y0, y1, r, c, x=CX, z=CZ, **k)
    brass += [C("plinth", .18, .34, .66, BR_D, round=.15), C("ring1", .32, .40, .62, BR_L, round=.4), C("drum_low", .38, .70, .55, BR, round=.05),
              C("ring2", .68, .77, .62, BR_L, round=.4), C("drum", .75, 1.56, .52, BR), C("ring3", 1.54, 1.62, .60, BR_L, round=.4),
              C("cornice", 1.60, 1.70, .64, BR_D, round=.2), C("ring4", 1.69, 1.76, .58, BR_L, round=.4),
              lathe("dome", [CX, 1.75, CZ], [[.54, 0], [.52, .14], [.43, .3], [.26, .41], [.10, .45], [0, .46]], BR),
              C("finial_base", 2.18, 2.27, .16, BR_L, round=.3), C("finial_neck", 2.25, 2.36, .08, BR_D), C("finial_cup", 2.34, 2.42, .13, BR_L, round=.4)]
    gem += [lathe("crystal", [CX, 2.40, CZ], [[.06, 0], [.11, .07], [.105, .12], [.06, .2], [0, .24]], CRY)]
    for i in range(8):
        a = 22.5+45*i
        brass.append(box(f"col{i}", [CX+.525*sn(a), 1.155, CZ+.525*cs(a)], [.085, .80, .06], BR_L, rotate=[0, a, 0], round=.4))
        brass.append(box(f"rib{i}", [CX+.36*sn(a), 1.98, CZ+.36*cs(a)], [.045, .06, .42], BR_L, rotate=[35, a, 0], round=.4))
        brass.append(ball(f"boss{i}", [CX+.555*sn(a), 1.53, CZ+.555*cs(a)], .075, BR_L))
        aa = 45*i
        glass.append(box(f"pane{i}", [CX+.512*sn(aa), 1.155, CZ+.512*cs(aa)], [.30, .66, .05], BLUE, rotate=[0, aa, 0], round=.35))
        glass.append(ball(f"pane_top{i}", [CX+.508*sn(aa), 1.47, CZ+.508*cs(aa)], [.30, .12, .06], BLUE, rotate=[0, aa, 0]))
        brass.append(ball(f"medal{i}", [CX+.54*sn(aa), 1.15, CZ+.54*cs(aa)], [.11, .2, .05], BR_L, rotate=[0, aa, 0]))
    # two curved pipes over to hanging capacitors
    for sx in (1, -1):
        pipe = [(CX+sx*.36, 1.98, CZ), (CX+sx*.52, 2.22, CZ), (CX+sx*.78, 2.20, CZ), (CX+sx*.86, 1.95, CZ), (CX+sx*.86, 1.72, CZ)]
        brass.append(bent(f"pipe{sx}", pipe, .038, BR_L, f=.2, seg=5))
        x = CX+sx*.86
        brass += [lathe(f"cap{sx}", [x, 1.40, CZ], [[0, -.34], [.04, -.30], [.06, -.2], [.14, -.1], [.16, .0], [.16, .18], [.12, .26], [.07, .32], [0, .34]], BR),
                  cyl(f"cap_ring{sx}", [x, 1.40, CZ], .18, .05, BR_L, round=.4), cyl(f"cap_ring2{sx}", [x, 1.56, CZ], .175, .045, BR_D, round=.4),
                  rod(f"tie{sx}", (CX+sx*.5, 1.45, CZ), (x, 1.45, CZ), .035, BR_D)]
    # armchair, facing +Z, front right of the cabinet
    X, Z = .42, .45
    def cb(n, x0, x1, y0, y1, z0, z1, c=LE, rnd=.4, **k): return bx(n, X+x0, X+x1, y0, y1, Z+z0, Z+z1, c, round=rnd, **k)
    chair += [cb("seat", -.3, .3, .46, .66, -.28, .34), cb("apron", -.35, .35, .34, .5, -.34, .32, LE_D, .3),
              box("back", [X, 1.02, Z-.33], [.64, .84, .18], LE, rotate=[-9, 0, 0], round=.55),
              ball("back_top", [X, 1.38, Z-.385], [.54, .26, .18], LE)]
    for sx in (1, -1):
        chair += [cb(f"arm_side{sx}", sx*.26 if sx > 0 else -.40, .40 if sx > 0 else -.26, .42, .80, -.32, .26, LE_D),
                  cylz(f"arm_roll{sx}", Z-.34, Z+.33, .095, LE, x=X+sx*.34, y=.80, round=.5),
                  box(f"wing{sx}", [X+sx*.31, 1.09, Z-.27], [.11, .46, .2], LE_D, rotate=[-9, 0, 0], round=.6)]
        trim += [sweep_leg(f"leg_f{sx}", X+sx*.31, Z+.27, sx, WD_D), sweep_leg(f"leg_b{sx}", X+sx*.31, Z-.29, sx, WD_D)]
    for i, (dx, dy) in enumerate(((-.14, 1.24), (.14, 1.24), (0, 1.09), (-.14, .94), (.14, .94), (0, .80))):
        chair.append(ball(f"button{i}", [X+dx, dy, Z-.33-(dy-1.02)*.158+.092], [.05, .05, .035], LE_D))
    # the lever post and its lamp beside the chair
    brass += [cyly("post", .18, .80, .04, BR, x=1.08, z=.55), cyly("post2", .18, .80, .03, BR_D, x=1.08, z=.28),
              cyly("table", .78, .84, .2, BR_L, x=1.08, z=.45, round=.3),
              lathe("bell", [1.08, .84, .45], [[.15, 0], [.16, .05], [.12, .13], [.05, .17], [0, .18]], BR), ball("bell_knob", [1.08, 1.03, .45], .08, BR_L),
              cyly("post_foot", .18, .26, .12, BR_D, x=1.08, z=.55, round=.4), cyly("post_foot2", .18, .26, .10, BR_D, x=1.08, z=.28, round=.4),
              rod("lever", (.86, .16, .9), (.98, .72, .98), .025, BR_D), ball("lever_knob", [.985, .75, .985], .09, "#a43b2c")]
    # parabolic dish on a scrolled stand at the back right
    brass += [cyly("dish_foot", .18, .28, .16, BR_D, x=.9, z=-.55, round=.4), cyly("dish_post", .2, 1.2, .045, BR, x=.9, z=-.55),
              bent("scroll", [(.9, .55, -.55), (1.14, .7, -.55), (1.12, .96, -.55), (.98, .92, -.55), (1.0, .8, -.55)], .028, BR_L, f=.14, seg=4),
              grp("dish", [bowl("bowl", [0, -.08, 0], .42, .21, .04, BR_L),
                           torus("rim", (0, .125, 0), .395, .028, BR, axis="y"), rod("feed", (0, -.03, 0), (0, .34, 0), .025, BR_D), ball("tip", [0, .36, 0], .09, BR)],
                  at=[.95, 1.45, -.45], rotate=[78, 0, -12]),
              rod("dish_arm", (.9, 1.18, -.55), (.95, 1.42, -.5), .05, BR_D), rod("dish_link", (.3, 1.0, -.45), (.9, 1.0, -.55), .03, BR_D),
              bent("front_scroll", [(-.55, .2, .55), (-.55, .48, .62), (-.55, .55, .45), (-.55, .42, .38)], .03, BR_L, f=.1, seg=4)]
    layers = {"Brass": brass, "Lumber_base": base + trim, "Leather": chair, "Glass": glass, "Glass_crystal": gem}
    mats = {"Brass": "brass", "Lumber_base": "lumber", "Leather": "leather", "Glass": "glass", "Glass_crystal": "clear_glass"}
    parts = {}
    for i, (x, z, R) in enumerate(((-1.12, -.12, .42), (.53, -.35, .34)), 1):
        sx = -1 if i == 1 else 1
        n = f"Brass_wheel_{i}"
        y = .2+R-.02
        kids = [torus("rim", (x, y, z), R-.04, .042, BR_L, axis="x"), torus("inner", (x, y, z), R*.42, .022, BR, axis="x"),
                grp("spokes", [box("sp", [0, 0, 0], [.035, 2*R-.1, .04], BR, rotate=[45*k, 0, 0]) for k in range(4)], at=[x, y, z]),
                cylx("hub", x-.07, x+.07, .075, BR_D, y=y, z=z, round=.3), cylx("cap", x+sx*.05, x+sx*.11, .04, BR_L, y=y, z=z, round=.5)]
        layers[n] = kids; mats[n] = "brass"; parts[f"wheel_{i}"] = spin([n], (x, y, z))
        brass.append(rod(f"axle{i}", (x, y, z), (CX+sx*.45, y, z if i == 2 else z), .04, BR_DD))
    return make("Brass time machine: a domed cabinet with blue panels and a crystal, two bent pipes with hanging capacitors, spoked wheels, a buttoned leather armchair, lever, bell lamp and a brass dish on an oval wooden platform.",
                "time_machine", ["time traveller", "time device", "brass contraption"], mats, layers, parts=parts, hollow=("Brass",))

def sweep_leg(n, x, z, sx, c):
    return grp(n, [rod("a", (x, .40, z), (x+sx*.045, .30, z), .05, c), rod("b", (x+sx*.045, .30, z), (x, .19, z), .038, c), ball("pad", [x, .215, z], [.11, .07, .11], c)])

# ====================================================================== WRECKING BALL
@design
def wrecking_ball():
    YE, YE_D, YE_L, DK, DK2, GY, GY_L, GL, IR, IR_D = "#f8ba26", "#d09618", "#ffd04a", "#50545c", "#383b42", "#8b9199", "#c2c8d0", "#5a84a4", "#787a82", "#5a5c63"
    steel, boom, tracks, glass, ballr = [], [], [], [], []
    # crawler tracks
    for sx in (1, -1):
        x = sx*1.55
        def link(n, x0, x1, r, c, **k): return grp(n, [cylx("f", x0, x1, r, c, y=.62, z=2.35), cylx("b", x0, x1, r, c, y=.62, z=-2.35), bx("m", x0, x1, .62-r, .62+r, -2.35, 2.35, c)], **k)
        tracks.append(grp(f"track{sx}", [link("o", x-.4, x+.4, .62, DK), link("i", -5, 5, .43, DK2, mode="sub")]))
        tracks.append(grp(f"pads{sx}", [bx("p", x-.43, x+.43, -.001, .07, -.07, .07, DK2), bx("t", x-.43, x+.43, 1.21, 1.28, -.07, .07, DK2)], at=[0, 0, 0], repeat=lin(1, 1, 16, 0, 0, .3)))
        for j, z in enumerate((-2.35, -1.45, 1.45, 2.35)):
            r = .42 if abs(z) > 2 else .28
            yy = .62 if abs(z) > 2 else .47
            steel.append(cylx(f"wh{sx}{j}", x-.22, x+.22, r, GY, y=yy, z=z, round=.15))
            steel.append(cylx(f"hb{sx}{j}", x-.3, x+.3, r*.45, DK, y=yy, z=z, round=.3))
        steel.append(bx(f"side{sx}", x-.2, x+.2, .45, .88, -2.3, 2.3, DK, round=.2))
    steel += [bx("carbody", -1.4, 1.4, .6, 1.05, -1.0, 1.0, DK, round=.1), cyly("ring", 1.0, 1.35, 1.35, DK2), cyly("ring_t", 1.3, 1.45, 1.45, GY)]
    # upper works: deck, machine house, cab, counterweight
    steel += [bx("deck", -1.75, 1.75, 1.42, 1.72, -3.3, 2.1, YE_D, round=.1),
              bx("house", -1.7, .55, 1.7, 3.35, -2.6, .4, YE, round=.12),
              grp("vents", [bx("v", -1.76, -1.66, 2.0, 2.9, -.04, .04, DK)], at=[0, 0, -1.5], repeat=lin(1, 1, 8, 0, 0, .2)),
              bx("vent_frame", -1.73, -1.68, 1.95, 2.95, -2.32, -.68, DK2), bx("hatch", -1.73, -1.69, 1.95, 3.1, -.45, .25, YE_D, round=.1),
              bx("roof_cap", -1.55, .4, 3.33, 3.45, -2.3, .1, YE_D, round=.3), cyl("exhaust", [-1.2, 3.75, -1.9], .13, .8, DK2), cyl("exhaust_cap", [-1.2, 4.15, -1.9], .17, .1, DK),
              bx("weight", -1.85, 1.85, 1.5, 3.0, -3.9, -2.55, YE, round=.3),
              bx("weight_band", -1.87, 1.87, 2.05, 2.25, -3.93, -2.55, DK2, round=.1),
              bx("lamp", 1.0, 1.3, 1.75, 1.9, 2.05, 2.15, "#fff3c0", mirror="x")]
    steel.append(grp("cab", [side("s", [(-.35, 1.72), (2.0, 1.72), (2.0, 2.55), (1.55, 3.6), (-.35, 3.6)], .72, 1.75, YE),
                             bx("round", .72, 1.75, 1.6, 3.62, -.36, 2.02, YE, round=.1, mode="intersect"),
                             bx("in", .82, 1.65, 1.82, 3.48, -.22, 1.4, DK, mode="sub"),
                             bx("side_win", 1.4, 2.2, 2.25, 3.35, .0, 1.35, DK, mode="sub", round=.1),
                             grp("front_hole", [bx("h", -.4, .4, -.5, .5, -.3, .3, DK)], at=[1.235, 3.05, 1.78], rotate=[-23.2, 0, 0], mode="sub")]))
    glass += [bx("side_pane", 1.69, 1.73, 2.22, 3.38, -.03, 1.38, GL), grp("ws", [bx("p", -.43, .43, -.53, .53, -.04, -.01, GL), bx("shine", -.28, -.16, -.4, .4, -.02, .0, "#8fb3cc")], at=[1.235, 3.05, 1.78], rotate=[-23.2, 0, 0])]
    steel += [bx("win_bar", 1.71, 1.75, 2.25, 3.35, .65, .72, DK), bx("handle", 1.74, 1.8, 2.2, 2.28, -.25, -.05, DK)]
    # lattice boom, hinged at the front of the deck
    B0, B1 = (0, 1.9, 1.7), (0, 12.6, 8.0)
    def lerp(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    dv = [B1[i]-B0[i] for i in range(3)]; ln = math.hypot(*dv); ux, uy, uz = [d/ln for d in dv]
    nrm = (0, uz, -uy)   # up and back of the boom axis
    def pt(t, sx, sn_):
        w = .62 if .12 < t < .88 else .62-(.12-t)*2.6 if t <= .12 else .62-(t-.88)*2.6
        d = .55 if .12 < t < .88 else .55-(.12-t)*2.6 if t <= .12 else .55-(t-.88)*2.4
        c = lerp(B0, B1, t)
        return (sx*w, c[1]+nrm[1]*d*sn_, c[2]+nrm[2]*d*sn_)
    ts = [0, .12, .24, .36, .50, .64, .76, .88, 1.0]
    for sx in (1, -1):
        for s2 in (1, -1):
            for i, (a, b) in enumerate(((0, .12), (.12, .88), (.88, 1.0))):
                boom.append(rod(f"chord{sx}{s2}{i}", pt(a, sx, s2), pt(b, sx, s2), .095, YE, rd=.3))
        for i, (a, b) in enumerate(zip(ts, ts[1:])):
            u, v = (1, -1) if i % 2 == 0 else (-1, 1)
            boom.append(rod(f"sdiag{sx}{i}", pt(a, sx, u), pt(b, sx, v), .055, YE_L))
            boom.append(rod(f"spost{sx}{i}", pt(b, sx, 1), pt(b, sx, -1), .05, YE))
    for s2 in (1, -1):
        for i, (a, b) in enumerate(zip(ts, ts[1:])):
            u, v = (1, -1) if i % 2 == 0 else (-1, 1)
            boom.append(rod(f"tdiag{s2}{i}", pt(a, u, s2), pt(b, v, s2), .05, YE_L))
            boom.append(rod(f"tpost{s2}{i}", pt(b, 1, s2), pt(b, -1, s2), .05, YE))
    boom += [cylx("foot_pin", -1.0, 1.0, .18, DK, y=B0[1], z=B0[2]), bx("foot_lug", .62, .9, 1.6, 2.15, 1.4, 1.95, YE_D, round=.2, mirror="x"),
             bx("head", -.4, .4, B1[1]-.4, B1[1]+.22, B1[2]-.35, B1[2]+.45, YE_D, round=.3),
             cylx("sheave", -.46, .46, .36, DK, y=B1[1], z=B1[2]+.4, round=.2), cylx("sheave_cap", -.52, .52, .12, GY_L, y=B1[1], z=B1[2]+.4, round=.3)]
    # A frame at the back, stays to the boom head
    for sx in (1, -1):
        steel += [rod(f"af_f{sx}", (sx*.85, 3.2, -.2), (sx*.5, 5.6, -1.6), .11, YE, rd=.2), rod(f"af_b{sx}", (sx*.95, 2.9, -2.9), (sx*.5, 5.6, -1.6), .11, YE, rd=.2),
                  rod(f"af_m{sx}", (sx*.75, 3.3, -1.55), (sx*.55, 5.0, -1.5), .08, YE_D)]
        ballr_top = None
        boom.append(rod(f"stay{sx}", (sx*.42, 5.65, -1.6), (sx*.34, B1[1]+.05, B1[2]-.1), .065, DK2))
    steel += [cylx("af_top", -.7, .7, .2, DK, y=5.6, z=-1.6, round=.3), cylx("af_mid", -.6, .6, .09, YE_D, y=4.4, z=-.9), cylx("drum", -.75, .75, .42, GY, y=3.45, z=.55, round=.2),
              cylx("drum_end", -.88, -.72, .55, DK, y=3.45, z=.55, round=.2), cylx("drum_end2", .72, .88, .55, DK, y=3.45, z=.55, round=.2),
              bx("drum_stand", .55, .72, 2.9, 3.5, .1, .7, YE_D, mirror="x")]
    steel = [s for s in steel if s["name"] != "drum_stand"] + [bx("drum_stand", .55, .72, 1.7, 3.5, .35, .75, YE_D, mirror="x")]
    boom.append(rod("hoist", (0, 3.86, .55), (0, B1[1]+.3, B1[2]+.2), .065, DK2))
    # the ball and what it hangs from
    ZB = B1[2]+.75; BY = 4.3
    ballr += [ball("ball", [0, BY, ZB], 2.0, IR),
              cyly("collar", BY+.92, BY+1.12, .28, IR_D, z=ZB, round=.3),
              torus("eye", (0, BY+1.34, ZB), .2, .075, IR_D, axis="z"),
              torus("shackle", (0, BY+1.66, ZB), .18, .065, IR_D, axis="x"),
              bx("block", -.22, .22, BY+1.8, BY+2.2, ZB-.14, ZB+.14, IR_D, round=.4),
              rod("drop_a", (.12, BY+2.1, ZB), (.12, B1[1], B1[2]+.75), .06, DK2), rod("drop_b", (-.12, BY+2.1, ZB), (-.12, B1[1], B1[2]+.75), .06, DK2),
              ball("seam_dot", [0, BY-1.0, ZB], [.5, .14, .5], IR_D)]
    layers = {"Steel": steel, "Steel_boom": boom, "Steel_track": tracks, "Clear_glass": glass, "Iron_ball": ballr}
    mats = {"Steel": "steel", "Steel_boom": "steel", "Steel_track": "steel", "Clear_glass": "clear_glass", "Iron_ball": "cast_iron"}
    parts = {"ball": {"layers": ["Iron_ball"], "joint": "ball", "pivot": P(0, B1[1], B1[2]+.75)}}
    return make("Crawler crane with a wrecking ball: two cleated tracks, turntable, yellow machine house with louvres and counterweight, glazed cab, A frame, lattice boom with stays, winch drum and a heavy iron ball on two cables.",
                "wrecking_ball", ["demolition crane", "wrecking crane"], mats, layers, parts=parts, hollow=("Steel",), painted=("Steel", "Steel_boom"))

if __name__ == "__main__":
    for n in sys.argv[1:]:
        d = ROOT / V / n / "candidates"; d.mkdir(parents=True, exist_ok=True)
        (d / "c01.json").write_text(json.dumps(FUN[n](), indent=1), encoding="utf-8")
        print("wrote", n)
