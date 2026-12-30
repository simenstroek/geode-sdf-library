"""Grow sheet 23, rows 7-8: two-wheelers, small rides and big vehicles. Metres, y up, front +z."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

TYRE, BLACK, CHROME, DARK, GLASS = "#2b2b30", "#303034", "#c4c8cc", "#56595e", "#3d525e"
PAINTED = "painted"


# ---- prisms: side view (z, y) and plan view (x, z), corners in either order
def _ccw(p):
    a = sum(x0*y1-x1*y0 for (x0, y0), (x1, y1) in zip(p, p[1:]+p[:1]))
    return list(p) if a > 0 else list(p)[::-1]
def side(n, pts, hw, c, x=0, soft=0, **k):
    g = poly(n+"_p", _ccw(pts), -hw, hw, c, soft=soft)
    g["rotate"] = [0, -90, 0]
    return grp(n, [g], at=[x, 0, 0], **k)
def plan(n, pts, y0, y1, c, soft=0, **k):
    g = poly(n+"_p", _ccw(pts), -y1, -y0, c, soft=soft)
    g["rotate"] = [90, 0, 0]
    return grp(n, [g], **k)
def half(pts):
    """Plan outline from its +x half [(x, z) from back to front]."""
    return pts + [(-x, z) for x, z in reversed(pts) if x > 1e-6]
def ell(n, at, d, c, **k): return ball(n, P(*at), P(*d), c, **k)
def disc(n, at, r, w, c, round_=.2, **k): return cyl(n, P(*at), r, w, c, axis="x", round=round_, **k)
def arc(n, y, z, r0, r1, w, a0, a1, c, x=0, round_=.2, **k):
    """Band round an axle along x, from angle a0 to a1 (0 = front, 90 = up)."""
    far = r1*2.4
    pts = [(z, y)] + [(z+far*cs(a0+(a1-a0)*i/4), y+far*sn(a0+(a1-a0)*i/4)) for i in range(5)]
    return grp(n, [disc("out", [x, y, z], r1, w, c, round_), disc("in", [x, y, z], r0, w*1.6, c, 0, mode="sub"),
                   side("keep", pts, w, c, x=x, mode="intersect")], **k)


# ---- wheels
def spoked(name, x, y, z, R, t, rim_c, spokes=14, metal="aluminium", spoke_c=CHROME, sr=.009, hub=.035, hubw=.1, rim=.016, knobs=0, finish=None, tyre_c=TYRE):
    tyre = [torus("tyre", [x, y, z], R-t, t, tyre_c, axis="x")]
    for i in range(knobs):
        a = 360*i/knobs; r = R-.006
        tyre.append(box(f"knob{i}", P(x, y+r*sn(a), z+r*cs(a)), P(t*2.2, .018, .026), tyre_c, rotate=[-a+90, 0, 0], round=.2))
    ri = R-2*t-rim*.6
    m = [torus("rim", [x, y, z], ri, rim, rim_c, axis="x"), disc("hub", [x, y, z], hub, hubw, spoke_c, .3)]
    for i in range(spokes):
        a = 360*i/spokes+7; s = (1 if i % 2 else -1)*hubw*.35
        m.append(rod(f"spoke{i}", [x+s, y+hub*.7*sn(a), z+hub*.7*cs(a)], [x, y+ri*sn(a), z+ri*cs(a)], sr, spoke_c))
    M = {"aluminium": "Aluminium", "steel": "Steel", "stainless_steel": "Stainless"}[metal]
    rn, mn = f"Rubber_{name}", f"{M}_{name}"
    return [layer(rn, "rubber", tyre), layer(mn, metal, m, finish=finish)], {name: part([rn, mn], "spin", [x, y, z], [1, 0, 0])}


def disc_wheel(name, xs, y, z, R, w, rim_c, tyre_c=TYRE, lugs=True, metal="steel"):
    """One or two wheels of one axle (xs: the middle of each tyre)."""
    tyre, m = [], []
    for k, x in enumerate(xs):
        s = 1 if x >= 0 else -1
        tyre.append(grp(f"t{k}", [disc("tyre", [x, y, z], R, w, tyre_c, .4), disc("bore", [x, y, z], R*.62, w*2, tyre_c, 0, mode="sub")]))
        m.append(grp(f"m{k}", [disc("drum", [x-s*w*.05, y, z], R*.65, w*.7, rim_c, .1), disc("dish", [x+s*w*.34, y, z], R*.48, w*.3, rim_c, 0, mode="sub"),
                               disc("hub", [x+s*w*.24, y, z], R*.2, w*.4, rim_c, .4)]))
        if lugs:
            m.append(grp(f"nuts{k}", [ball(f"n{i}", P(x+s*w*.19, y+R*.34*sn(72*i+18), z+R*.34*cs(72*i+18)), R*.11, DARK) for i in range(5)]))
    rn, mn = f"Rubber_{name}", f"Steel_{name}"
    return [layer(rn, "rubber", tyre), layer(mn, metal, m)], {name: part([rn, mn], "spin", [xs[0] if len(xs) == 1 else 0, y, z], [1, 0, 0])}


def wheels_of(*ws):
    ls, ps = [], {}
    for a, b in ws: ls += a; ps.update(b)
    return ls, ps


def saddle(y, z, c=BLACK, s=1.0, n="saddle"):
    return grp(n, [ell("rear", [0, y, z-.06*s], [.15*s, .055*s, .13*s], c), ell("nose", [0, y+.002, z+.05*s], [.06*s, .045*s, .2*s], c, blend=.04*s)])


def drive(bb, rear, ring_r=.095, cog=.045, x=.05, crank=.17, pedal_c=BLACK, n="drive"):
    """Chainring, sprocket, flat chain loop, two cranks and pedals. bb, rear = (y, z)."""
    by, bz = bb; ry, rz = rear
    steel = [grp(n+"_ring", [torus("r", [x, by, bz], ring_r-.01, .011, DARK, axis="x"), disc("boss", [x, by, bz], .03, .03, DARK)] +
                 [rod(f"arm{i}", [x, by, bz], [x, by+(ring_r-.012)*sn(72*i), bz+(ring_r-.012)*cs(72*i)], .009, DARK) for i in range(5)]),
             disc(n+"_cog", [x, ry, rz], cog, .02, DARK),
             rod(n+"_top", [x, by+ring_r-.008, bz], [x, ry+cog-.005, rz], .009, DARK),
             rod(n+"_bot", [x, by-ring_r+.008, bz], [x, ry-cog+.005, rz], .009, DARK),
             disc(n+"_axle", [0, by, bz], .024, x*2+.04, DARK)]
    a = -35; dy, dz = crank*sn(a), crank*cs(a); px = x+.025
    steel += [rod(n+"_crank_l", [px, by, bz], [px, by+dy, bz+dz], .013, CHROME), rod(n+"_crank_r", [-px, by, bz], [-px, by-dy, bz-dz], .013, CHROME),
              disc(n+"_axle2", [0, by, bz], .016, px*2+.02, CHROME)]
    pedals = [bx(n+"_pl", px, px+.095, by+dy-.014, by+dy+.014, bz+dz-.04, bz+dz+.04, pedal_c, round=.3),
              bx(n+"_pr", -px-.095, -px, by-dy-.014, by-dy+.014, bz-dz-.04, bz-dz+.04, pedal_c, round=.3)]
    return steel, pedals


def kickstand(y, z, x=.2, c=DARK, r=.014, zf=None):
    zf = z if zf is None else zf
    return [rod("stand", [0, y, z], [x, .012, zf], r, c), bx("stand_foot", x-.035, x+.03, 0, .016, zf-.025, zf+.025, c, round=.2)]


# ------------------------------------------------------------------ row 7
@piece("electric_scooter")
def electric_scooter():
    # real size 1.15 m long, 1.2 m high, 10 inch wheels
    B, G, B2 = "#3a3b40", "#62c23c", "#54565b"
    R, FZ, RZ = .125, .46, -.46
    wl, wp = wheels_of(disc_wheel("wheel_front", [0], R, FZ, R, .06, B2, lugs=False), disc_wheel("wheel_rear", [0], R, RZ, R, .06, B2, lugs=False))
    body = [side("deck", [(-.34, .09), (.24, .09), (.26, .115), (.22, .15), (-.34, .15)], .09, B, soft=.012),
            rod("neck", [0, .13, .22], [0, .34, .40], .028, B),
            rod("steer", [0, .30, .425], [0, .52, .405], .032, B, round_=.2),
            rod("stem", [0, .5, .407], [0, 1.16, .34], .022, B),
            rod("fork", [.045, R, FZ], [.04, .30, .428], .014, B, mirror="x"),
            bx("crown", -.055, .055, .285, .33, .395, .455, B, round=.3),
            rod("tail", [.045, .125, -.33], [.045, R, RZ], .016, B, mirror="x"),
            arc("fender_r", R, RZ, R+.016, R+.04, .075, 20, 165, B),
            arc("fender_f", R, FZ, R+.012, R+.032, .07, 40, 140, B),
            bx("fender_stay", -.012, .012, .12, .28, -.34, -.33, B),
            rod("clamp", [0, 1.14, .342], [0, 1.2, .336], .032, B, round_=.3),
            disc("bar", [0, 1.175, .338], .015, .46, B)] + kickstand(.11, -.12, .14, B, .012, -.14)
    trim = [rod("sleeve", [0, .70, .3869], [0, .98, .3589], .027, G),
            bx("stripe", .086, .098, .10, .128, -.32, .2, G, mirror="x", round=.2),
            bx("display", -.03, .03, 1.19, 1.21, .31, .365, G, round=.3)]
    grips = [disc("grip", [.19, 1.175, .338], .022, .11, BLACK, .3, mirror="x"), bx("mat", -.075, .075, .148, .156, -.3, .18, "#242428", round=.1),
             grp("ribs", [bx(f"rib{i}", -.07, .07, .154, .16, -.27+i*.075, -.25+i*.075, "#242428") for i in range(6)])]
    return "Electric kick scooter: low deck, small fat wheels, tall stem with a green sleeve", \
        [layer("Aluminium", "aluminium", body, finish=PAINTED), layer("Plastic_green", "plastic", trim), layer("Rubber_grips", "rubber", grips), *wl], {"parts": wp}


@piece("moped")
def moped():
    # real size 1.75 m long, 1.1 m high (classic step-through scooter)
    M, M2, C = "#8fc4ad", "#7db19b", "#d9dcda"
    R, FZ, RZ = .21, .64, -.6
    wl, wp = wheels_of(disc_wheel("wheel_front", [0], R, FZ, R, .1, "#d8d6cc", lugs=False), disc_wheel("wheel_rear", [0], R, RZ, R, .11, "#d8d6cc", lugs=False))
    floor = side("floor", [(-.2, .19), (.36, .19), (.4, .28), (-.2, .28)], .17, M, soft=.025)
    shield = grp("shield", [side("s", [(.2, .2), (.5, .2), (.56, .62), (.47, .93), (.3, .93), (.2, .45)], .235, M, soft=.02),
                            plan("outer", half([(.235, -.1), (.235, .3), (.2, .43), (.13, .5), (.06, .54)]), 0, 1.2, M, soft=.04, mode="intersect"),
                            plan("inner", half([(.205, -.2), (.205, .22), (.17, .34), (.11, .41), (.05, .445)]), 0, 1.2, M2, soft=.03, mode="sub")])
    lining = [bent("piping", [(.232, .26, .3), (.215, .62, .4), (.19, .92, .39), (0, .945, .41), (-.19, .92, .39), (-.215, .62, .4), (-.232, .26, .3)], .012, CHROME, f=.08)]
    column = rod("column", [0, .62, .49], [0, .98, .39], .055, M)
    head = grp("head", [ell("h", [0, 1.0, .37], [.2, .13, .2], M), ell("h2", [0, 1.0, .34], [.3, .08, .1], M, blend=.05)])
    fender = grp("fender", [ell("f", [0, .34, .64], [.25, .28, .52], M), ell("nose", [0, .46, .56], [.16, .2, .26], M, blend=.06),
                            disc("well", [0, R, FZ], R+.025, .15, M, 0, mode="sub"), bx("low", -.3, .3, 0, .26, .2, 1.1, M, mode="sub")])
    rear = grp("rear", [side("core", [(-.82, .36), (-.64, .24), (-.22, .24), (-.14, .72), (-.74, .72), (-.86, .56)], .13, M, soft=.07),
                        ell("cowl", [.11, .48, -.55], [.24, .36, .62], M, mirror="x", blend=.04),
                        disc("well", [0, R, RZ], R+.035, .17, M, 0, mode="sub"), bx("low", -.3, .3, 0, .2, -1, -.1, M, mode="sub"),
                        grp("vents", [bx(f"v{i}", .18, .3, .45+i*.05, .465+i*.05, -.66, -.44, M2) for i in range(3)], mirror="x", mode="seam", blend=.008)])
    chrome = lining + [rod("fork", [.075, R, FZ], [.035, .5, .53], .018, CHROME), rod("fork2", [.035, .48, .53], [0, .66, .46], .024, CHROME),
              disc("axle_f", [.04, R, FZ], .022, .09, CHROME),
              rod("mirror_stem", [.12, 1.02, .35], [.24, 1.17, .34], .01, CHROME, mirror="x"),
              disc("mirror", [0, 0, 0], .01, .01, CHROME) if False else cyl("mirror", [.245, 1.19, .34], .048, .022, CHROME, axis="z", round=.3, mirror="x"),
              disc("bar", [0, .99, .35], .016, .5, CHROME), cyl("lamp_ring", [0, 1.005, .47], .068, .05, CHROME, axis="z", round=.3),
              bx("sill", .165, .19, .25, .29, -.18, .34, CHROME, mirror="x", round=.3),
              bent("rack", [(.08, .72, -.72), (.08, .8, -.8), (-.08, .8, -.8), (-.08, .72, -.72)], .011, CHROME)] + kickstand(.22, -.12, .17, DARK)
    seat = [side("seat", [(-.74, .71), (-.08, .71), (-.06, .78), (-.16, .84), (-.72, .82), (-.77, .76)], .135, BLACK, soft=.04),
            disc("grip", [.27, .99, .35], .022, .1, BLACK, .3, mirror="x"),
            bx("mat", -.11, .11, .275, .292, -.1, .3, BLACK, round=.3)]
    lamp = [ell("lens", [0, 1.005, .49], [.11, .11, .05], "#f4efdc")]
    tail = [ell("tail", [0, .56, -.865], [.08, .08, .05], "#b0302c")]
    return "Step-through moped scooter: leg shield, flat floor, round rear cowls, black saddle", \
        [layer("Steel_body", "steel", [floor, shield, column, head, fender, rear], finish=PAINTED, hollow=True), layer("Stainless", "stainless_steel", chrome),
         layer("Leather", "leather", seat), layer("Lamp", "lamp", lamp), layer("Plastic_tail", "plastic", tail), *wl], {"parts": wp}


def engine(z, y, s=1.0):
    """Air cooled V twin with finned barrels, round crankcase covers."""
    m = [side("case", [(z-.2*s, y-.12*s), (z+.14*s, y-.12*s), (z+.18*s, y), (z+.08*s, y+.1*s), (z-.16*s, y+.08*s)], .085*s, "#a8acb0", soft=.04*s),
         disc("cover", [.085*s, y-.02, z-.08*s], .095*s, .045, CHROME, .4), disc("cover2", [.105*s, y-.02, z-.08*s], .05*s, .03, CHROME, .5),
         disc("cover3", [-.085*s, y-.02, z], .085*s, .045, CHROME, .4)]
    for n, a in (("v1", 28), ("v2", -28)):
        kids = [cyl("barrel", [0, .15*s, 0], .058*s, .24*s, "#8d9196", round=.1)]
        kids += [cyl(f"fin{i}", [0, (.08+i*.045)*s, 0], .085*s, .02*s, "#b5b9bd", round=.4) for i in range(4)]
        kids.append(cyl("cap", [0, .28*s, 0], .07*s, .05*s, CHROME, round=.5))
        m.append(grp(n, kids, at=[0, y+.02, z], rotate=[a, 0, 0]))
    return m


@piece("chopper_motorcycle")
def chopper_motorcycle():
    # real size 2.45 m long, 1.45 m high: long raked fork, thin big front wheel, fat rear
    RED, RED2 = "#8a1f2d", "#6e1a26"
    FR, FY, FZ = .35, .35, 1.05
    RR, RZ = .33, -.66
    wl, wp = wheels_of(spoked("wheel_front", 0, FY, FZ, FR, .045, CHROME, 16, "stainless_steel", sr=.011, hub=.07, hubw=.11, rim=.02),
                       spoked("wheel_rear", 0, RR, RZ, RR, .085, CHROME, 14, "stainless_steel", sr=.012, hub=.08, hubw=.16, rim=.022))
    frame = [rod("headtube", [0, .87, .50], [0, 1.02, .37], .045, RED, round_=.2),
             bent("backbone", [(0, .98, .41), (0, .82, .06), (0, .62, -.16), (0, .58, -.42)], .03, RED, f=.15),
             bent("down", [(.035, .9, .47), (.07, .3, .32), (.1, .2, .2), (.1, .2, -.22), (.1, RR, RZ)], .025, RED, f=.1, mirror="x"),
             bent("upper", [(.04, .62, -.16), (.11, .56, -.42), (.12, RR, RZ)], .022, RED, f=.08, mirror="x"),
             rod("post", [0, .2, -.22], [0, .62, -.16], .024, RED),
             disc("cross", [0, .2, -.21], .022, .2, RED)]
    paint = [spl("tank", [(0, .84, -.04, .06), (0, .93, .13, .115), (0, .99, .27, .10), (0, 1.0, .38, .05)], RED, blend=.04),
             arc("fender_r", RR, RZ, RR+.03, RR+.065, .2, 30, 160, RED2, round_=.35),
             arc("fender_f", FY, FZ, FR+.025, FR+.05, .11, 55, 130, RED2, round_=.35),
             rod("fender_stay", [.06, FY+.0, FZ], [.05, FY+FR+.04, FZ-.02], .01, RED2, mirror="x")]
    chrome = [rod("fork", [.085, FY, FZ], [.085, 1.02, .39], .022, CHROME, mirror="x"),
              rod("slider", [.085, FY, FZ], [.085, .6, .815], .033, CHROME, round_=.3, mirror="x"),
              disc("axle_f", [0, FY, FZ], .02, .22, CHROME), disc("axle_r", [0, RR, RZ], .022, .3, CHROME),
              bx("clamp1", -.11, .11, .99, 1.04, .355, .42, CHROME, round=.3), bx("clamp2", -.11, .11, .83, .875, .50, .565, CHROME, round=.3),
              bent("bars", [(.07, 1.02, .38), (.09, 1.36, .28), (.22, 1.40, .24), (.38, 1.38, .17)], .018, CHROME, f=.08, mirror="x"),
              disc("bar_cross", [0, 1.04, .375], .02, .16, CHROME),
              rod("lamp_arm", [0, .93, .46], [0, .94, .56], .024, CHROME),
              ell("lamp_shell", [0, .95, .59], [.18, .18, .19], CHROME),
              rod("mirror_stem", [.3, 1.39, .2], [.37, 1.47, .2], .01, CHROME, mirror="x"),
              ell("mirror", [.39, 1.49, .2], [.1, .065, .035], CHROME, mirror="x"),
              bent("sissy", [(.13, RR, RZ), (.1, .72, -.86), (.07, 1.22, -.98), (-.07, 1.22, -.98), (-.1, .72, -.86), (-.13, RR, RZ)], .018, CHROME, f=.07),
              bent("pipe1", [(.09, .58, .19), (.15, .45, .33), (.16, .26, .2), (.16, .24, -.9)], .035, CHROME, f=.1),
              bent("pipe2", [(.09, .58, -.1), (.17, .45, -.1), (.19, .32, -.25), (.19, .33, -.9)], .035, CHROME, f=.08),
              rod("muffler1", [.16, .24, -.5], [.16, .24, -.95], .048, CHROME, round_=.3),
              rod("muffler2", [.19, .33, -.5], [.19, .33, -.95], .048, CHROME, round_=.3),
              disc("tank_cap", [0, 1.09, .2], .03, .04, CHROME)] + engine(.04, .36) + kickstand(.22, -.1, .28, CHROME, .016, -.02)
    black = [side("seat", [(-.46, .63), (-.06, .68), (-.06, .76), (-.42, .74)], .12, BLACK, soft=.035),
             side("seat_back", [(-.52, .66), (-.38, .68), (-.52, .84), (-.62, .81)], .09, BLACK, soft=.035),
             disc("grip", [.41, 1.38, .16], .028, .12, BLACK, .3, mirror="x")]
    lamp = [ell("lens", [0, .95, .68], [.14, .14, .045], "#f4efdc")]
    return "Chopper: long raked chrome fork, high bars, teardrop tank, low saddle, tall sissy bar, V twin", \
        [layer("Steel_frame", "steel", frame + paint, finish=PAINTED), layer("Stainless", "stainless_steel", chrome), layer("Leather", "leather", black), layer("Lamp", "lamp", lamp), *wl], {"parts": wp}


@piece("sidecar_motorcycle")
def sidecar_motorcycle():
    # real size 2.3 m long, 1.7 m wide, 1.15 m high
    G, G2 = "#24533a", "#1c432f"
    X = -.45; R = .34
    wl, wp = wheels_of(spoked("wheel_front", X, R, .74, R, .055, CHROME, 14, "stainless_steel", sr=.011, hub=.075, hubw=.12, rim=.022),
                       spoked("wheel_rear", X, R, -.68, R, .055, CHROME, 14, "stainless_steel", sr=.011, hub=.085, hubw=.13, rim=.022),
                       spoked("wheel_side", .68, R, -.55, R, .055, CHROME, 14, "stainless_steel", sr=.011, hub=.085, hubw=.12, rim=.022))
    def at_x(n, kids): return grp(n, kids, at=[X, 0, 0])
    paint = [at_x("bike_paint", [
        spl("tank", [(0, .80, -.06, .07), (0, .85, .12, .12), (0, .86, .28, .085)], G, blend=.04),
        arc("fender_f", R, .74, R+.025, R+.06, .17, 25, 165, G, round_=.3),
        arc("fender_r", R, -.68, R+.025, R+.065, .19, 10, 170, G, round_=.3),
        bx("toolbox", -.12, .12, .46, .62, -.38, -.18, G, round=.4),
        cyl("lamp_shell", [0, .88, .56], .1, .13, G, axis="z", round=.5)])]
    frame = [at_x("frame", [bent("back", [(0, .9, .38), (0, .72, .1), (0, .66, -.3), (0, .66, -.72)], .03, BLACK, f=.1),
                            bent("down", [(.04, .84, .42), (.09, .26, .28), (.09, .24, -.24), (.1, R, -.68)], .025, BLACK, f=.1, mirror="x"),
                            bent("rear_up", [(.06, .66, -.3), (.11, .66, -.55), (.1, R, -.68)], .022, BLACK, mirror="x"),
                            rod("head", [0, .78, .46], [0, .96, .39], .042, BLACK),
                            rod("fork", [.09, R, .74], [.085, .98, .40], .028, BLACK, mirror="x"),
                            bx("clamp", -.11, .11, .93, .98, .37, .44, BLACK, round=.3),
                            disc("axle_f", [0, R, .74], .022, .24, BLACK), disc("axle_r", [0, R, -.68], .022, .24, BLACK)])]
    chrome = [at_x("bike_chrome", engine(.02, .38, .92) + [
        bent("bars", [(0, 1.0, .41), (.16, 1.07, .37), (.34, 1.05, .26)], .017, CHROME, f=.08, mirror="x"),
        cyl("lamp_ring", [0, .88, .635], .105, .03, CHROME, axis="z", round=.3),
        rod("mirror_stem", [.25, 1.06, .31], [.3, 1.18, .3], .01, CHROME, mirror="x"),
        ell("mirror", [.31, 1.2, .3], [.1, .07, .035], CHROME, mirror="x"),
        bent("pipe", [(-.08, .5, .2), (-.16, .3, .28), (-.17, .24, 0), (-.18, .3, -.9)], .033, CHROME, f=.1),
        rod("muffler", [-.176, .275, -.4], [-.182, .30, -.94], .055, CHROME, round_=.3),
        rod("shock", [.14, R, -.68], [.12, .66, -.56], .024, CHROME, mirror="x")])]
    # the sidecar: a boat shaped tub
    out = half([(.22, -.82), (.32, -.55), (.33, .05), (.26, .45), (.13, .72), (.05, .78)])
    tub = grp("tub", [side("sv", [(-.82, .42), (-.68, .26), (.45, .26), (.72, .38), (.80, .56), (.62, .66), (.22, .74), (-.82, .76)], .36, G, soft=.07),
                      plan("pv", out, 0, 1.2, G, soft=.07, mode="intersect"),
                      plan("cockpit", half([(.17, -.62), (.245, -.45), (.245, -.02), (.16, .16)]), .38, 1.2, G2, soft=.04, mode="sub")], at=[.2, 0, 0])
    side_paint = [tub, arc("fender_s", R, -.55, R+.025, R+.065, .19, 15, 165, G, x=.68, round_=.3),
                  disc("fender_join", [.55, .64, -.55], .04, .12, G)]
    line = [bx("pin", -.14+X-X, -.14, .5, .52, 0, 0.01, CHROME)] if False else []
    trim = [rod("strut_f", [X+.09, .28, .25], [.1, .34, .25], .028, BLACK), rod("strut_r", [X+.09, .28, -.4], [.1, .34, -.4], .028, BLACK),
            rod("strut_u", [X+.05, .66, -.3], [.0, .6, -.3], .022, BLACK), rod("axle_s", [.2, R, -.55], [.7, R, -.55], .03, BLACK)]
    belt = [bent("rail", [(.2+x, y, z) for x, y, z in ((-.323, .60, -.5), (-.325, .60, .05), (-.25, .60, .45), (-.12, .60, .71), (.12, .60, .71), (.25, .60, .45), (.325, .60, .05), (.323, .60, -.5))], .012, "#d9d3bd", f=.06)]
    glass = [grp("screen", [bx("pane", .06, .34, .71, .93, .17, .19, "#9fb4bc", round=.1)], at=[0, 0, 0])]
    frame_s = [bent("screen_frame", [(.06, .72, .18), (.06, .93, .18), (.34, .93, .18), (.34, .72, .18)], .012, CHROME, f=.05)]
    black = [at_x("bike_black", [side("seat", [(-.42, .68), (-.1, .68), (-.06, .78), (-.16, .80), (-.42, .77)], .12, BLACK, soft=.035),
                                 side("pillion", [(-.74, .71), (-.46, .70), (-.46, .80), (-.72, .81)], .11, BLACK, soft=.035),
                                 disc("grip", [.38, 1.04, .24], .027, .12, BLACK, .3, mirror="x")]),
             bx("cushion", .02, .38, .37, .52, -.45, -.12, BLACK, round=.35),
             side("backrest", [(-.62, .4), (-.45, .4), (-.56, .93), (-.7, .9)], .17, BLACK, x=.2, soft=.05),
             bx("boot", .02, .38, .755, .84, -.83, -.66, BLACK, round=.6)]
    lamp = [ell("lens", [X, .88, .655], [.17, .17, .045], "#f4efdc")]
    stay = kickstand(.3, -.3, X-.2, BLACK) if False else []
    return "Motorcycle with a sidecar: green tank and fenders, open boat tub with seat and small screen on its own wheel", \
        [layer("Steel_body", "steel", paint + side_paint, finish=PAINTED, hollow=True), layer("Steel_frame", "steel", frame + trim + stay, finish=PAINTED),
         layer("Stainless", "stainless_steel", chrome + belt + frame_s), layer("Glass", "clear_glass", glass), layer("Leather", "leather", black), layer("Lamp", "lamp", lamp), *wl], {"parts": wp}


@piece("mountain_bike")
def mountain_bike():
    # real size 1.85 m long, 1.05 m high, 27.5 inch knobby tyres
    B = "#1f7fc4"; R = .35; FZ, RZ = .59, -.57; bb = (.33, -.13)
    wl, wp = wheels_of(spoked("wheel_front", 0, R+.003, FZ, R, .032, BLACK, 16, "aluminium", DARK, knobs=30, finish=PAINTED),
                       spoked("wheel_rear", 0, R+.003, RZ, R, .032, BLACK, 16, "aluminium", DARK, knobs=30, finish=PAINTED))
    frame = [rod("head", [0, .755, .415], [0, .915, .365], .033, B, round_=.2),
             rod("down", [0, .775, .405], [0, bb[0], bb[1]], .033, B),
             rod("top", [0, .885, .372], [0, .73, -.26], .023, B),
             rod("seat_tube", [0, bb[0], bb[1]], [0, .80, -.28], .025, B),
             rod("chain_stay", [.025, bb[0], bb[1]], [.068, R, RZ], .016, B, mirror="x"),
             rod("seat_stay", [.022, .72, -.255], [.068, R, RZ], .015, B, mirror="x"),
             disc("bb", [0, bb[0], bb[1]], .045, .09, B)]
    dark = [rod("lower", [.065, R, FZ], [.065, .60, .488], .027, BLACK, round_=.4, mirror="x"),
            bx("crown", -.085, .085, .715, .755, .405, .465, BLACK, round=.4),
            rod("brace", [-.065, .60, .488], [.065, .60, .488], .014, BLACK),
            rod("steerer", [0, .9, .37], [0, .97, .35], .018, BLACK),
            rod("stem", [0, .96, .35], [0, .985, .42], .022, BLACK),
            disc("bar", [0, .985, .42], .016, .5, BLACK), rod("bar_end", [.24, .985, .42], [.36, 1.0, .38], .016, BLACK, mirror="x"),
            rod("lever", [.24, .985, .43], [.3, .95, .48], .009, BLACK, mirror="x"),
            disc("rotor_f", [.05, R, FZ], .085, .012, CHROME), disc("rotor_r", [-.05, R, RZ], .08, .012, CHROME),
            disc("axle_f", [0, R, FZ], .016, .17, BLACK), disc("axle_r", [0, R, RZ], .016, .17, BLACK),
            bent("cable", [(.1, .98, .44), (.06, .86, .50), (.04, .75, .43), (.03, .55, .15)], .009, BLACK, f=.08)]
    silver = [rod("stanchion", [.065, .58, .494], [.065, .73, .442], .018, CHROME, mirror="x"),
              rod("post", [0, .79, -.277], [0, .97, -.33], .016, CHROME)]
    st, ped = drive(bb, (R, RZ), x=.055)
    seat = [saddle(.985, -.33), disc("grip", [.34, .996, .385], .022, .1, BLACK, .3, mirror="x")]
    return "Mountain bike: sloping blue frame, suspension fork, flat bar, knobby tyres", \
        [layer("Aluminium_frame", "aluminium", frame, finish=PAINTED), layer("Steel", "steel", dark + st, finish=PAINTED), layer("Stainless", "stainless_steel", silver),
         layer("Rubber_grips", "rubber", seat + ped), *wl], {"parts": wp}


@piece("bmx_bike")
def bmx_bike():
    # real size 1.5 m long, 0.95 m high, 20 inch wheels
    F, RED = "#38393f", "#c22a26"; R = .26; FZ, RZ = .47, -.45; bb = (.29, -.11)
    wl, wp = wheels_of(spoked("wheel_front", 0, R, FZ, R, .032, RED, 10, "aluminium", BLACK, sr=.011, hub=.035, hubw=.12, rim=.02, finish=PAINTED),
                       spoked("wheel_rear", 0, R, RZ, R, .032, RED, 10, "aluminium", BLACK, sr=.011, hub=.035, hubw=.12, rim=.02, finish=PAINTED))
    frame = [rod("head", [0, .53, .30], [0, .66, .255], .032, F, round_=.2),
             rod("down", [0, .545, .295], [0, bb[0], bb[1]], .028, F),
             rod("top", [0, .635, .262], [0, .52, -.24], .022, F),
             rod("seat_tube", [0, bb[0], bb[1]], [0, .56, -.255], .023, F),
             rod("chain_stay", [.025, bb[0], bb[1]], [.06, R, RZ], .015, F, mirror="x"),
             rod("seat_stay", [.022, .515, -.235], [.06, R, RZ], .014, F, mirror="x"),
             disc("bb", [0, bb[0], bb[1]], .038, .09, F),
             rod("fork", [.058, R, FZ], [.05, .52, .304], .018, F, mirror="x"),
             bx("crown", -.068, .068, .50, .535, .27, .34, F, round=.4),
             rod("steerer", [0, .65, .258], [0, .73, .23], .018, F),
             bent("bars", [(0, .74, .23), (.10, .75, .23), (.15, .94, .18), (.34, .945, .18)], .017, F, f=.05, mirror="x"),
             disc("crossbar", [0, .875, .197], .013, .27, F),
             disc("axle_f", [0, R, FZ], .014, .22, CHROME), disc("axle_r", [0, R, RZ], .014, .22, CHROME)]
    reds = [bx("stem", -.035, .035, .715, .77, .20, .27, RED, round=.3), rod("collar", [0, .545, -.249], [0, .575, -.26], .032, RED),
            disc("grip", [.31, .945, .18], .023, .12, RED, .3, mirror="x")]
    post = [rod("post", [0, .55, -.25], [0, .63, -.28], .015, CHROME)]
    st, ped = drive(bb, (R, RZ), ring_r=.085, cog=.03, x=.048, crank=.16, pedal_c=RED)
    return "BMX bike: small wheels with red rims, low black frame, tall cross braced bars", \
        [layer("Steel_frame", "steel", frame, finish=PAINTED), layer("Plastic_red", "plastic", reds + ped), layer("Steel", "steel", st + post),
         layer("Leather", "leather", [saddle(.645, -.29, s=.95)]), *wl], {"parts": wp}


@piece("tandem_bicycle")
def tandem_bicycle():
    # real size 2.45 m long, 1.1 m high, two saddles, two sets of pedals
    Y = "#e2a812"; R = .34; FZ, RZ = .88, -.86; b1 = (.31, .17); b2 = (.31, -.40)
    wl, wp = wheels_of(spoked("wheel_front", 0, R, FZ, R, .024, CHROME, 16, "stainless_steel", sr=.0125, rim=.018),
                       spoked("wheel_rear", 0, R, RZ, R, .024, CHROME, 16, "stainless_steel", sr=.0125, rim=.018))
    frame = [rod("head", [0, .73, .70], [0, .90, .64], .032, Y, round_=.2),
             rod("top", [0, .86, .655], [0, .80, .03], .022, Y),
             bent("top2", [(0, .80, .03), (0, .66, -.22), (0, .72, -.53)], .022, Y, f=.2),
             rod("down", [0, .75, .695], [0, b1[0], b1[1]], .030, Y),
             rod("boom", [0, b1[0], b1[1]], [0, b2[0], b2[1]], .028, Y),
             rod("seat1", [0, b1[0], b1[1]], [0, .87, .0], .025, Y),
             rod("seat2", [0, b2[0], b2[1]], [0, .87, -.57], .025, Y),
             rod("diag", [0, b1[0], b1[1]], [0, .70, -.53], .022, Y),
             disc("bb1", [0, b1[0], b1[1]], .042, .09, Y), disc("bb2", [0, b2[0], b2[1]], .042, .09, Y),
             rod("chain_stay", [.025, b2[0], b2[1]], [.065, R, RZ], .015, Y, mirror="x"),
             rod("seat_stay", [.022, .78, -.55], [.065, R, RZ], .015, Y, mirror="x"),
             bent("fork", [(.055, .74, .70), (.055, .52, .78), (.055, R, FZ)], .018, Y, f=.15, mirror="x"),
             bx("crown", -.07, .07, .71, .745, .67, .735, Y, round=.4)]
    silver = [rod("post1", [0, .84, .01], [0, .99, -.04], .015, CHROME), rod("post2", [0, .84, -.56], [0, 1.03, -.62], .015, CHROME),
              rod("steerer", [0, .89, .645], [0, 1.0, .61], .017, CHROME), rod("stem", [0, .99, .615], [0, 1.02, .66], .018, CHROME),
              bent("bars", [(0, 1.02, .66), (.14, 1.03, .66), (.26, 1.09, .58), (.29, 1.07, .46)], .016, CHROME, f=.08, mirror="x"),
              bent("stoker", [(0, .9, -.0), (.1, .9, .09), (.24, .91, .09), (.27, .89, -.04)], .015, CHROME, f=.06, mirror="x"),
              arc("guard_f", R, FZ, R+.014, R+.032, .07, 35, 180, CHROME), arc("guard_r", R, RZ, R+.014, R+.032, .07, 10, 185, CHROME),
              rod("rack", [.07, .745, -.70], [.07, .745, -1.13], .012, CHROME, mirror="x"),
              grp("slats", [disc(f"s{i}", [0, .745, -.72-i*.1], .011, .16, CHROME) for i in range(5)]),
              rod("rack_leg", [.075, .745, -.96], [.07, R, RZ], .012, CHROME, mirror="x"),
              disc("axle_f", [0, R, FZ], .015, .15, CHROME), disc("axle_r", [0, R, RZ], .015, .15, CHROME)]
    s1, p1 = drive(b1, (b2[0], b2[1]), ring_r=.08, cog=.07, x=-.055, n="timing")
    s2, p2 = drive(b2, (R, RZ), x=.055, n="drive")
    black = [saddle(1.01, -.045), saddle(1.05, -.625, n="saddle2"), disc("grip", [0, 0, 0], .001, .001, BLACK) if False else rod("grip", [.28, 1.082, .54], [.29, 1.07, .44], .022, BLACK, mirror="x"),
             rod("grip2", [.257, .905, .04], [.272, .888, -.06], .021, BLACK, mirror="x")]
    return "Tandem bicycle: long yellow frame, two saddles, two pairs of pedals, mudguards and rear rack", \
        [layer("Steel_frame", "steel", frame, finish=PAINTED), layer("Stainless", "stainless_steel", silver), layer("Steel", "steel", s1 + s2),
         layer("Leather", "leather", black), layer("Rubber_pedals", "rubber", p1 + p2), *wl], {"parts": wp}


@piece("penny_farthing")
def penny_farthing():
    # real size 1.95 m long, 1.5 m high: front wheel 1.32 m, rear 0.44 m
    F = "#3a3a40"; R, FZ = .66, .25; r, RZ = .22, -.67
    wl, wp = wheels_of(spoked("wheel_front", 0, R, FZ, R, .02, F, 24, "steel", CHROME, sr=.008, hub=.07, hubw=.16, rim=.016, finish=PAINTED),
                       spoked("wheel_rear", 0, r, RZ, r, .022, F, 12, "steel", CHROME, sr=.01, hub=.04, hubw=.09, rim=.016, finish=PAINTED))
    frame = [rod("fork", [.085, R, FZ], [.05, 1.36, .24], .022, F, mirror="x"),
             bx("crown", -.07, .07, 1.335, 1.375, .21, .27, F, round=.4),
             rod("head", [0, 1.35, .24], [0, 1.45, .235], .034, F, round_=.3),
             bent("backbone", [(0, 1.40, .23), (0, 1.39, -.02), (0, 1.22, -.34), (0, .9, -.51), (0, .5, -.6)], .03, F, f=.17, seg=5),
             rod("tail", [.045, .52, -.6], [.045, r, RZ], .018, F, mirror="x"),
             disc("tail_top", [0, .51, -.6], .022, .12, F),
             rod("step", [0, .72, -.555], [.09, .72, -.555], .016, F),
             disc("axle_f", [0, R, FZ], .022, .3, F), disc("axle_r", [0, r, RZ], .016, .13, F)]
    chrome = [rod("stem", [0, 1.44, .235], [0, 1.50, .245], .018, CHROME),
              bent("bars", [(0, 1.50, .245), (.11, 1.54, .25), (.2, 1.48, .22), (.3, 1.47, .12)], .017, CHROME, f=.08, mirror="x"),
              rod("crank_l", [.14, R, FZ], [.14, R-.13, FZ+.07], .018, CHROME), rod("crank_r", [-.14, R, FZ], [-.14, R+.13, FZ-.07], .018, CHROME),
              disc("boss", [0, R, FZ], .05, .2, CHROME)]
    black = [bx("pedal_l", .14, .24, R-.15, R-.115, FZ+.035, FZ+.105, BLACK, round=.3), bx("pedal_r", -.24, -.14, R+.115, R+.15, FZ-.105, FZ-.035, BLACK, round=.3),
             disc("grip", [.31, 1.47, .11], .025, .09, BLACK, .3, mirror="x")]
    seat = [saddle(1.47, .02, "#8a4f2a", 1.15), rod("spring", [0, 1.39, .02], [0, 1.46, .0], .016, "#8a4f2a")]
    return "Penny farthing: huge front wheel with pedals on the hub, small rear wheel, curved backbone, saddle up high", \
        [layer("Steel_frame", "steel", frame, finish=PAINTED), layer("Stainless", "stainless_steel", chrome), layer("Rubber_grips", "rubber", black), layer("Leather", "leather", seat), *wl], {"parts": wp}


@piece("self_balancing_scooter")
def self_balancing_scooter():
    # real size 0.66 m wide, 1.25 m high
    W, K = "#e8e8e4", "#3a3b40"; R = .235
    ws = []
    wl, wp = [], {}
    for name, x in (("wheel_left", .28), ("wheel_right", -.28)):
        s = 1 if x > 0 else -1; rn, mn = f"Rubber_{name}", f"Plastic_{name}"
        tyre = [grp("t", [disc("tyre", [x, R, 0], R, .095, TYRE, .4), disc("bore", [x, R, 0], R*.68, .3, TYRE, 0, mode="sub")])]
        m = [disc("disc", [x-s*.012, R, 0], R*.71, .045, "#2a2b30", .1), disc("hub", [x+s*.015, R, 0], .05, .06, DARK, .4)]
        m += [rod(f"sp{i}", [x+s*.022, R, 0], [x+s*.022, R+R*.67*sn(45*i), R*.67*cs(45*i)], .012, "#8b9096") for i in range(8)]
        wl += [layer(rn, "rubber", tyre), layer(mn, "plastic", m)]
        wp[name] = part([rn, mn], "spin", [x, R, 0], [1, 0, 0])
    body = [bx("base", -.24, .24, .13, .24, -.14, .14, W, round=.45),
            arc("guard", R, 0, R+.02, R+.05, .13, 20, 160, W, x=.27, round_=.4, mirror="x"),
            bx("guard_join", .18, .25, .2, .30, -.09, .09, W, round=.5, mirror="x"),
            rod("neck", [0, .18, .09], [0, .34, .13], .045, W, round_=.6),
            rod("stem", [0, .3, .125], [0, .82, .07], .032, W),
            disc("clamp", [0, 1.2, .03], .032, .13, W, .4)]
    dark = [rod("upper", [0, .8, .072], [0, 1.2, .03], .023, K), disc("bar", [0, 1.2, .03], .017, .5, K), disc("axle", [0, R, 0], .03, .52, K)]
    grips = [disc("grip", [.205, 1.2, .03], .025, .13, BLACK, .3, mirror="x"), bx("pad", .06, .19, .235, .252, -.11, .11, BLACK, round=.2, mirror="x")]
    red = [cyl("tail", [0, .19, .14], .03, .02, "#c02b28", axis="z", round=.3)]
    return "Self balancing scooter: two big side wheels under white guards, foot plates, tall handlebar", \
        [layer("Plastic_body", "plastic", body), layer("Aluminium", "aluminium", dark, finish=PAINTED), layer("Rubber_grips", "rubber", grips), layer("Plastic_red", "plastic", red), *wl], {"parts": wp}


@piece("hoverboard")
def hoverboard():
    # real size 0.64 m wide, 0.18 m high, 6.5 inch wheels
    B, K = "#2463c8", "#2a2b30"; R = .085
    wl, wp = [], {}
    for name, x in (("wheel_left", .28), ("wheel_right", -.28)):
        s = 1 if x > 0 else -1; rn, mn = f"Rubber_{name}", f"Aluminium_{name}"
        tyre = [grp("t", [disc("tyre", [x, R, 0], R, .07, TYRE, .4), disc("bore", [x, R, 0], R*.68, .2, TYRE, 0, mode="sub")])]
        m = [disc("disc", [x, R, 0], R*.71, .05, "#4a4d54", .1), disc("hub", [x+s*.022, R, 0], .018, .03, CHROME, .4),
             torus("lip", [x+s*.025, R, 0], R*.62, .006, CHROME, axis="x")]
        m += [rod(f"sp{i}", [x+s*.027, R, 0], [x+s*.027, R+R*.62*sn(72*i+90), R*.62*cs(72*i+90)], .009, CHROME) for i in range(5)]
        wl += [layer(rn, "rubber", tyre), layer(mn, "aluminium", m)]
        wp[name] = part([rn, mn], "spin", [x, R, 0], [1, 0, 0])
    deck = grp("deck", [bx("pod", .045, .245, .05, .125, -.095, .095, B, round=.55, mirror="x"),
                        bx("waist", -.06, .06, .06, .115, -.055, .055, B, round=.5, blend=.035),
                        bx("groove", -.006, .006, 0, .3, -.2, .2, B, mode="seam", blend=.006)])
    guard = [arc("guard", R, 0, R+.006, R+.028, .082, 0, 180, B, x=.265, round_=.3, mirror="x"),
             bx("guard_end", .225, .255, .075, .11, -.095, .095, B, round=.4, mirror="x")]
    pads = [bx("pad", .075, .21, .12, .134, -.075, .075, K, round=.15, mirror="x"),
            grp("ribs", [bx(f"r{i}", .085+i*.032, .10+i*.032, .13, .139, -.062, .062, K, round=.3) for i in range(4)], mirror="x"),
            arc("flap", R, 0, R+.025, R+.033, .045, 35, 145, K, x=.268, mirror="x")]
    lights = [bx("light", .10, .19, .075, .09, .088, .099, "#dff3ff", round=.6, mirror="x")]
    return "Hoverboard: blue waisted board with two ribbed foot pads, a wheel under a guard at each end", \
        [layer("Plastic_body", "plastic", [deck] + guard, hollow=True), layer("Rubber_pads", "rubber", pads), layer("Plastic_light", "plastic", lights), *wl], {"parts": wp}


@piece("soapbox_car")
def soapbox_car():
    # real size 1.75 m long, 1.05 m wide, 0.75 m high
    B, W, WOOD, BR = "#3d82c4", "#eeeae0", "#b98a55", "#9a5f33"; R = .18
    wl, wp = wheels_of(*[disc_wheel(f"wheel_{n}", [x], R, z, R, .055, "#e6e3da", lugs=False) for n, x, z in
                         (("front_left", .47, .48), ("front_right", -.47, .48), ("rear_left", .47, -.55), ("rear_right", -.47, -.55))])
    prof = [(-.86, .24), (-.66, .15), (.62, .15), (.90, .22), (.90, .30), (.52, .48), (.12, .55), (-.82, .57)]
    pl = half([(.19, -.88), (.28, -.45), (.28, .15), (.16, .65), (.08, .92)])
    def hull(n, *extra, grow=0.0, col=B, **k):
        return grp(n, [side("sv", [(z, y+(grow if y > .3 else -grow)) for z, y in prof], .4, col, soft=.035),
                       plan("pv", [(x+(grow if x > 0 else -grow), z) for x, z in pl], 0, 1, col, soft=.035, mode="intersect"), *extra], **k)
    cockpit = plan("cockpit", half([(.16, -.55), (.21, -.4), (.21, -.05), (.14, .06)]), .26, 1, "#2b5d8e", soft=.04, mode="sub")
    body = [hull("body", cockpit)]
    band = [hull("band", bx("slice", -.5, .5, .2, 1, .42, .52, W, mode="intersect"), grow=.012, col=W)]
    wood = [disc("axle_f", [0, R, .48], .022, .92, WOOD), disc("axle_r", [0, R, -.55], .022, .92, WOOD)]
    seat = [side("back", [(-.56, .3), (-.46, .3), (-.54, .73), (-.66, .71)], .17, BR, soft=.045),
            bx("cushion", -.17, .17, .25, .32, -.52, -.2, BR, round=.4),
            grp("rolls", [rod(f"r{i}", [x, .34, -.475], [x, .69, -.54], .032, BR) for i, x in enumerate((-.1, 0, .1))])]
    steer = grp("wheel", [torus("rim", [0, 0, 0], .12, .017, BR, axis="z"), rod("s1", [-.12, 0, 0], [.12, 0, 0], .01, DARK), rod("s2", [0, 0, 0], [0, -.12, 0], .01, DARK),
                          cyl("boss", [0, 0, 0], .028, .04, DARK, axis="z")], at=[0, .66, -.03])
    column = [rod("column", [0, .66, -.03], [0, .48, .14], .018, DARK)]
    return "Soapbox racer: pointed blue wooden body with a white band, brown seat, steering wheel, four thin wheels", \
        [layer("Wood_body", "plywood", body, finish=PAINTED, hollow=True), layer("Wood_band", "plywood", band, finish=PAINTED, hollow=True), layer("Wood", "lumber", wood),
         layer("Leather", "leather", seat + [steer]), layer("Steel", "steel", column), *wl], {"parts": wp}


# ------------------------------------------------------------------ row 8
@piece("combine_harvester")
def combine_harvester():
    # real size 8.6 m long, 6 m wide header, 4 m high
    G, G2, Y, K = "#35823a", "#2a6a30", "#e8c22c", "#2c2d30"
    wl, wp = wheels_of(*[disc_wheel(f"wheel_{n}", [x], R, z, R, w, Y) for n, x, z, R, w in
                         (("front_left", 1.6, .7, .98, .72), ("front_right", -1.6, .7, .98, .72), ("rear_left", 1.38, -2.45, .62, .45), ("rear_right", -1.38, -2.45, .62, .45))])
    body = grp("body", [side("sv", [(-3.45, 1.35), (-2.9, .95), (.95, .95), (1.35, 1.9), (1.2, 3.1), (-2.9, 3.0), (-3.55, 2.3)], 1.18, G, soft=.18),
                        disc("well", [0, .62, -2.45], .76, 4, G, 0, mode="sub"),
                        grp("panels", [bx("p1", 1.1, 1.3, 1.2, 3.3, -1.02, -.98, G2), bx("p2", 1.1, 1.3, 1.2, 3.3, -2.42, -2.38, G2),
                                       bx("p3", 1.1, 1.3, 1.95, 1.99, -3.4, 1.0, G2)], mirror="x", mode="seam", blend=.03)])
    tank = grp("tank", [plan("flare", half([(1.05, -1.9), (1.05, .7)]), 3.0, 3.45, G, soft=.1),
                        bx("rim", -1.25, 1.25, 3.4, 3.78, -2.05, .85, G, round=.15, blend=.12),
                        bx("open", -1.1, 1.1, 3.45, 4.2, -1.9, .7, "#1f4f24", mode="sub")])
    auger = [bent("auger", [(1.15, 2.6, -.2), (1.45, 3.35, -.35), (1.6, 3.75, -3.6)], .19, G, f=.45),
             rod("spout", [1.6, 3.75, -3.55], [1.6, 3.5, -3.95], .21, G, round_=.3)]
    feeder = [side("feeder", [(.9, .95), (2.8, .42), (2.8, 1.05), (1.0, 1.95)], .62, G, soft=.08)]
    stripe = [bx("stripe", 1.16, 1.215, 2.05, 2.24, -3.1, .9, Y, round=.2, mirror="x")]
    head = [side("trough", [(2.65, .28), (3.75, .2), (3.75, .34), (2.95, .44), (2.95, 1.15), (2.65, 1.15)][:4] + [(2.9, .5), (2.65, .5)], 2.9, G) if False else
            bx("floor", -2.95, 2.95, .22, .38, 2.65, 3.75, G, round=.15),
            bx("backwall", -2.95, 2.95, .25, 1.2, 2.62, 2.82, G, round=.2),
            side("end", [(2.6, .2), (4.0, .2), (4.35, .32), (3.5, .95), (2.6, 1.25)], .1, G, x=2.98, soft=.05, mirror="x")]
    teeth = [grp("teeth", [side("t", [(3.68, .22), (4.15, .27), (3.68, .42)], .07, G, x=-2.64+i*.48, soft=.02) for i in range(12)])]
    ry, rz, rr = 1.12, 3.45, .5
    reel = [disc("shaft", [0, ry, rz], .09, 5.8, K)]
    for i in range(5):
        a = 72*i+90; y, z = ry+rr*sn(a), rz+rr*cs(a)
        reel.append(disc(f"bat{i}", [0, y, z], .065, 5.7, K))
        reel += [rod(f"arm{i}_{k}", [x, ry, rz], [x, y, z], .055, K) for k, x in enumerate((-2.7, -.9, .9, 2.7))]
    reel_arm = [rod("lift", [2.75, .95, 2.7], [2.75, ry, rz], .08, G, mirror="x"), disc("reel_boss", [2.83, ry, rz], .13, .18, G, .2, mirror="x")]
    cab_y0 = 2.0
    cab_floor = [side("cab_floor", [(1.1, 1.75), (2.35, 1.75), (2.5, 2.15), (1.1, 2.15)], .95, G, soft=.08),
                 side("roof", [(1.0, 3.45), (2.62, 3.45), (2.5, 3.72), (1.05, 3.75)], 1.02, G, soft=.1),
                 rod("post_f", [.88, 2.1, 2.4], [.9, 3.5, 2.48], .06, G, mirror="x"),
                 rod("post_b", [.9, 2.1, 1.2], [.9, 3.5, 1.2], .07, G, mirror="x"),
                 rod("post_m", [.91, 2.1, 1.65], [.92, 3.5, 1.65], .045, G, mirror="x")]
    glass = [side("glass", [(1.18, 2.1), (2.36, 2.1), (2.46, 3.48), (1.18, 3.48)], .87, GLASS, soft=.04)]
    dark = [bx("chassis", -.8, .8, .7, 1.15, -2.9, 1.2, K, round=.2), disc("axle_f", [0, .98, .7], .16, 3.2, K), disc("axle_r", [0, .62, -2.45], .12, 2.7, K),
            bx("chopper", -.85, .85, 1.0, 1.6, -3.9, -3.2, K, round=.2),
            rod("mirror_arm", [.95, 3.3, 2.4], [1.55, 3.1, 2.55], .05, K, mirror="x"), bx("mirror", 1.48, 1.66, 2.65, 3.2, 2.5, 2.62, K, round=.3, mirror="x"),
            rod("ladder_a", [1.35, .55, 1.95], [1.2, 1.95, 1.95], .05, K), rod("ladder_b", [1.35, .55, 2.35], [1.2, 1.95, 2.35], .05, K),
            grp("rungs", [rod(f"rung{i}", [1.33-i*.035, .65+i*.34, 1.95], [1.33-i*.035, .65+i*.34, 2.35], .05, K) for i in range(4)]),
            bx("ladder_top", .9, 1.25, 1.88, 1.98, 1.85, 2.4, K)]
    beacon = [cyl("beacon", [.6, 3.8, 1.3], .09, .16, "#e07b18", round=.4)]
    wp["reel"] = part(["Steel_reel"], "spin", [0, ry, rz], [1, 0, 0])
    return "Combine harvester: wide cutting header with turning reel and teeth, glass cab, open grain tank, unloading auger, big front wheels", \
        [layer("Steel_body", "steel", [body, tank, *auger, *feeder, *head, *teeth, *reel_arm, *cab_floor], finish=PAINTED, hollow=True),
         layer("Steel_stripe", "steel", stripe, finish=PAINTED), layer("Steel_reel", "steel", reel, finish=PAINTED), layer("Steel_chassis", "steel", dark, finish=PAINTED),
         layer("Glass", "clear_glass", glass, hollow=True), layer("Plastic_beacon", "plastic", beacon), *wl], {"parts": wp}


@piece("cherry_picker")
def cherry_picker():
    # real size 7.2 m long, 2.4 m wide, 5.8 m high with the arm raised
    Y, W, K = "#e9ae17", "#ecebe4", "#34363a"; R = .52; FZ, RZ = 2.35, -1.9
    wl, wp = wheels_of(disc_wheel("wheel_front_left", [1.0], R, FZ, R, .34, "#d4d6d8"), disc_wheel("wheel_front_right", [-1.0], R, FZ, R, .34, "#d4d6d8"),
                       disc_wheel("wheel_rear_left", [.72, 1.07], R, RZ, R, .31, "#d4d6d8", lugs=False), disc_wheel("wheel_rear_right", [-.72, -1.07], R, RZ, R, .31, "#d4d6d8", lugs=False))
    hood = grp("hood", [side("h", [(2.05, .8), (3.42, .8), (3.42, 1.55), (3.2, 1.75), (2.05, 1.95)], .72, Y, soft=.16),
                        arc("flare", R, FZ, R+.09, R+.25, 2.38, 0, 180, Y),
                        disc("well", [0, R, FZ], R+.09, 4, Y, 0, mode="sub")])
    cab = grp("cab", [side("c", [(.95, .8), (2.25, .8), (2.25, 1.85), (1.95, 2.72), (.95, 2.76)], 1.12, Y, soft=.14),
                      disc("well", [0, R, FZ], R+.09, 4, Y, 0, mode="sub"),
                      grp("door", [bx("d1", 1.0, 1.3, .95, 2.55, 1.08, 1.11, K), bx("d2", 1.0, 1.3, .95, 2.55, 1.98, 2.01, K)], mirror="x", mode="seam", blend=.025)])
    bed = grp("bed", [bx("deck", -1.2, 1.2, .98, 1.14, -3.45, .85, Y, round=.2),
                      bx("locker", .55, 1.22, .75, 1.88, -3.45, .85, Y, round=.08, mirror="x"),
                      bx("front_box", -1.2, 1.2, 1.1, 1.88, .2, .85, Y, round=.08),
                      grp("doors", [bx(f"l{i}", 1.19, 1.3, .8, 1.8, z, z+.03, K) for i, z in enumerate((-3.3, -2.6, -1.3, -.5, .25, .75))] + [bx("top", 1.19, 1.3, 1.62, 1.65, -3.4, .8, K)], mirror="x", mode="seam", blend=.02),
                      disc("well", [0, R, RZ], R+.1, 4, Y, 0, mode="sub")])
    turret = [cyl("base", [0, 1.55, -.55], .55, .7, Y, round=.15), cyl("table", [0, 2.02, -.55], .42, .3, Y, round=.2),
              side("tower", [(-.95, 2.1), (-.15, 2.1), (-.4, 2.85), (-.85, 2.85)], .24, Y, soft=.08)]
    j0, j1, j2 = (2.65, -.62), (4.55, -2.75), (5.05, -.2)
    boom = [rod("lower", [0, j0[0], j0[1]], [0, j1[0], j1[1]], .17, Y, round_=.2),
            rod("link", [.0, 2.25, -.95], [0, 3.95, -2.7], .09, Y, round_=.3),
            side("knuckle", [(-3.0, 4.35), (-2.6, 3.8), (-2.5, 4.9), (-2.9, 5.0)], .24, Y, soft=.1),
            rod("upper", [0, 4.85, -2.75], [0, j2[0], j2[1]], .16, Y, round_=.2),
            disc("pin1", [0, j0[0], j0[1]], .14, .6, K), disc("pin2", [0, j1[0], j1[1]], .14, .6, K), disc("pin3", [0, 4.85, -2.75], .12, .55, K)]
    ram = [rod("ram", [0, 2.2, -.25], [0, 3.35, -1.4], .09, CHROME), rod("ram2", [0, 4.1, -2.62], [0, 4.92, -1.8], .08, CHROME)]
    tip = [rod("insulator", [0, j2[0], j2[1]], [0, 5.28, 1.7], .13, W, round_=.2), rod("bucket_arm", [0, 5.28, 1.65], [0, 5.28, 2.3], .1, W),
           bx("holder", -.05, .5, 5.15, 5.4, 2.15, 2.4, W, round=.2)]
    bucket = [grp("bucket", [side("out", [(2.34, 4.25), (3.22, 4.25), (3.32, 5.55), (2.28, 5.55)], .52, W, x=.4, soft=.08),
                             bx("hole", -.04, .84, 4.35, 6, 2.4, 3.16, W, mode="sub", round=.1)]),
              bx("lip", -.16, .96, 5.5, 5.62, 2.24, 3.36, W, round=.3), bx("lip_hole", -.04, .84, 5.3, 6, 2.4, 3.16, W, mode="sub")]
    bucket = [grp("bucket_all", bucket)]
    glass = [side("windscreen", [(2.12, 1.93), (2.26, 1.93), (1.99, 2.62), (1.85, 2.62)], .97, GLASS, soft=.03),
             bx("side_win", 1.08, 1.135, 1.83, 2.5, 1.15, 1.85, GLASS, round=.2, mirror="x"),
             bx("rear_win", -.8, .8, 2.0, 2.5, .925, .98, GLASS, round=.2)]
    dark = [bx("chassis", -.55, .55, .55, .98, -3.3, 3.2, K, round=.2), disc("axle_f", [0, R, FZ], .1, 1.9, K), disc("axle_r", [0, R, RZ], .1, 2.2, K),
            bx("bumper", -1.2, 1.2, .55, .9, 3.32, 3.6, "#8b9096", round=.4),
            bx("step", .9, 1.2, .55, .68, .95, 1.75, K, round=.2, mirror="x"),
            grp("grille", [bx(f"g{i}", -.45, .45, .95+i*.13, 1.02+i*.13, 3.4, 3.46, "#c9ccd0", round=.3) for i in range(5)]),
            bx("grille_back", -.52, .52, .9, 1.68, 3.36, 3.42, K, round=.1),
            rod("mirror_arm", [1.08, 1.9, 2.1], [1.4, 2.0, 2.2], .04, K, mirror="x"), bx("mirror", 1.34, 1.48, 1.75, 2.3, 2.16, 2.26, K, round=.3, mirror="x"),
            bx("tail", 1.0, 1.18, .9, 1.02, -3.5, -3.42, "#b0302c", mirror="x")]
    lamps = [ell("lamp", [.58, 1.25, 3.42], [.2, .2, .08], "#f4efdc", mirror="x"), cyl("beacon", [0, 2.82, 1.4], .1, .14, "#e07b18", round=.4)]
    return "Cherry picker: yellow utility truck with side lockers, folding arm raised and a white work bucket over the cab", \
        [layer("Steel_body", "steel", [hood, cab, bed, *turret], finish=PAINTED, hollow=True), layer("Steel_arm", "steel", boom, finish=PAINTED),
         layer("Stainless", "stainless_steel", ram), layer("Plastic_white", "plastic", tip + bucket, hollow=True), layer("Glass", "clear_glass", glass),
         layer("Steel_chassis", "steel", dark, finish=PAINTED), layer("Lamp", "lamp", lamps), *wl], {"parts": wp}


@piece("tank_toy_green")
def tank_toy_green():
    # toy size: 20 cm long with the gun, 8 cm wide, 7 cm high
    G, G2, D = "#66804a", "#566e3e", "#3e4a32"
    u = .001
    def B(n, x0, x1, y0, y1, z0, z1, c, **k): return bx(n, x0*u, x1*u, y0*u, y1*u, z0*u, z1*u, c, **k)
    def S_(n, pts, hw, c, x=0, soft=0, **k): return side(n, [(z*u, y*u) for z, y in pts], hw*u, c, x=x*u, soft=soft*u, **k)
    def D_(n, x, y, z, r, w, c, **k): return disc(n, [x*u, y*u, z*u], r*u, w*u, c, **k)
    def stadium(n, r, hw, c, **k):
        return grp(n, [D_("f", 30, 16, 62, r, hw*2, c), D_("b", 30, 16, -62, r, hw*2, c), S_("m", [(-62, 16-r), (62, 16-r), (62, 16+r), (-62, 16+r)], hw, c, x=30)], **k)
    links = grp("links", [B(f"l{i}", 18, 43, -2, 40, -74+i*9, -71.6+i*9, D) for i in range(17)], mode="seam", blend=.0016)
    track = grp("track", [stadium("out", 16, 10, D), stadium("in", 12, 14, D, mode="sub"), links], mirror="x")
    wheels = [grp("road", [grp(f"w{i}", [D_("d", 32, 13.5, z, 10, 12, G2), D_("h", 39, 13.5, z, 4, 4, G)]) for i, z in enumerate((-44, -22, 0, 22, 44))]
                  + [D_("sprocket", 32, 17, -62, 11.5, 13, G2), D_("idler", 32, 17, 62, 11.5, 13, G2), D_("sh", 39, 17, -62, 4, 5, G), D_("ih", 39, 17, 62, 4, 5, G)], mirror="x")]
    hull = grp("hull", [S_("low", [(-68, 9), (62, 9), (76, 27), (-74, 27)], 22, G, soft=2),
                        S_("deck", [(-76, 27), (78, 27), (56, 43), (-70, 43)], 39, G, soft=2.5),
                        grp("engine", [B(f"v{i}", -24, 24, 40, 50, -66+i*6, -63.5+i*6, D) for i in range(5)], mode="seam", blend=.0015)])
    stowage = [B("box", 30, 39.5, 41, 48, -46, -12, G, round=.3, mirror="x"), B("box2", 30, 39.5, 41, 47, -8, 18, G, round=.3, mirror="x"),
               B("headlamp", 24, 31, 37, 44, 56, 63, G2, round=.5, mirror="x")]
    turret = [grp("turret", [plan("p", [(x*u, z*u) for x, z in half([(18, -34), (28, -18), (28, 12), (18, 28), (9, 32)])], 42*u, 68*u, G, soft=6*u),
                             S_("s", [(-36, 40), (34, 40), (26, 68), (-34, 68)], 32, G, soft=5, mode="intersect")]),
              cyl("collar", P(0, 43*u, -2*u), 24*u, 4*u, G2),
              cyl("hatch", P(-10*u, 69*u, -10*u), 10*u, 5*u, G, round=.3), cyl("lid", P(-10*u, 72*u, -10*u), 7*u, 4*u, G2, round=.4),
              B("sight", 8, 16, 66, 71, 4, 12, G2, round=.3), B("mantlet", -13, 13, 47, 63, 27, 37, G, round=.4)]
    gun = [rod("barrel", [0, 55*u, 34*u], [0, 57*u, 126*u], 3.4*u, G), rod("sleeve", [0, 55*u, 34*u], [0, 55.6*u, 62*u], 5.2*u, G, round_=.3),
           rod("muzzle", [0, 56.8*u, 116*u], [0, 57.1*u, 128*u], 5*u, G, round_=.2), rod("bore", [0, 56.8*u, 112*u], [0, 57.6*u, 135*u], 2.2*u, D, mode="sub")]
    gun = [grp("gun", gun)]
    return "Green plastic toy tank: tracks with road wheels, sloped hull, rounded turret with a long gun", \
        [layer("Plastic_hull", "plastic", [hull, *stowage, *wheels]), layer("Plastic_track", "plastic", [track]), layer("Plastic_turret", "plastic", turret + gun)], \
        {"is": "toy_tank", "mount": "surface", "depicts": "tank", "parts": {"turret": part(["Plastic_turret"], "spin", [0, 42*u, -2*u], [0, 1, 0])}}


@piece("road_train")
def road_train():
    # real size 35 m long: long nosed tractor and two 12.5 m box trailers, 4.3 m high
    RED, W, K, SIL = "#b32620", "#e9e9e4", "#2f3034", "#b9bdc2"; R = .55
    axles = [("steer", 15.55, False), ("drive_1", 11.0, True), ("drive_2", 9.65, True), ("a1", -.6, True), ("a2", -1.95, True), ("a3", -3.3, True),
             ("dolly_1", -5.0, True), ("dolly_2", -6.35, True), ("b1", -13.8, True), ("b2", -15.15, True), ("b3", -16.5, True)]
    wl, wp = wheels_of(*[disc_wheel(f"axle_{n}", [.7, 1.07, -.7, -1.07] if dual else [1.05, -1.05], R, z, R, .34, "#d2d4d6", lugs=False) for n, z, dual in axles])
    hood = grp("hood", [side("h", [(14.6, .95), (16.55, .95), (16.55, 2.35), (14.6, 2.6)], .78, RED, soft=.2),
                        arc("flare", R, 15.55, R+.12, R+.34, 2.45, 0, 180, RED),
                        disc("well", [0, R, 15.55], R+.12, 4, RED, 0, mode="sub")])
    cab = grp("cab", [side("c", [(12.0, 1.2), (14.75, 1.2), (14.75, 2.55), (14.45, 3.6), (12.0, 3.6)], 1.22, RED, soft=.2),
                      side("sleeper", [(10.95, 1.2), (12.35, 1.2), (12.35, 4.15), (10.95, 4.15)], 1.22, RED, soft=.25),
                      grp("door", [bx("d1", 1.0, 1.5, 1.35, 3.4, 13.0, 13.08, K), bx("d2", 1.0, 1.5, 1.35, 3.4, 14.3, 14.38, K)], mirror="x", mode="seam", blend=.06)])
    visor = [bx("visor", -1.1, 1.1, 3.5, 3.72, 14.3, 14.85, RED, round=.35),
             side("fairing", [(12.2, 3.5), (14.0, 3.55), (13.2, 3.95), (12.2, 4.1)], .95, RED, soft=.15)]
    glass = [side("screen", [(14.6, 2.62), (14.84, 2.62), (14.55, 3.48), (14.35, 3.48)], 1.02, GLASS, soft=.05),
             bx("sidewin", 1.17, 1.245, 2.55, 3.3, 13.15, 14.2, GLASS, round=.2, mirror="x"),
             bx("bunkwin", 1.17, 1.245, 2.8, 3.4, 11.4, 11.95, GLASS, round=.3, mirror="x")]
    frame = [bx("rails", -.55, .55, .75, 1.2, 8.7, 16.6, K, round=.1), cyl("fifth", [0, 1.35, 10.3], .65, .3, K),
             bx("flap", .55, 1.25, .35, 1.15, 8.75, 8.9, K, mirror="x")]
    chrome = [disc("tank", [.98, .95, 13.0], .45, .65, SIL, .2, mirror="x") if False else
              rod("tank", [.95, .95, 12.2], [.95, .95, 14.2], .44, SIL, round_=.15, mirror="x"),
              rod("stack", [1.18, 1.2, 12.5], [1.18, 4.75, 12.5], .17, SIL, mirror="x"),
              bx("grille_shell", -.68, .68, .95, 2.33, 16.45, 16.68, SIL, round=.15),
              grp("bullbar", [rod(f"v{i}", [x, .5, 17.25], [x, 2.15, 17.25], .12, SIL, round_=1) for i, x in enumerate((-1.15, -.45, .45, 1.15))]
                  + [rod("h1", [-1.2, 2.15, 17.25], [1.2, 2.15, 17.25], .12, SIL, round_=1), rod("h2", [-1.2, 1.35, 17.25], [1.2, 1.35, 17.25], .1, SIL, round_=1),
                     bx("bumper", -1.25, 1.25, .45, .95, 16.6, 17.35, SIL, round=.3)]),
              rod("mirror_arm", [1.2, 2.7, 14.6], [1.55, 2.8, 14.75], .09, SIL, mirror="x"), bx("mirror", 1.47, 1.67, 2.4, 3.2, 14.68, 14.84, SIL, round=.3, mirror="x")]
    grille = [grp("bars", [bx(f"g{i}", -.55+i*.25, -.42+i*.25, 1.1, 2.18, 16.62, 16.74, K, round=.3) for i in range(5)])]
    lamps = [ell("lamp", [.98, 1.35, 16.3], [.36, .36, .3], "#f4efdc", mirror="x")]
    boxes, ribs, stripe, under = [], [], [], []
    for n, z0, z1 in (("t1", -4.4, 9.3), ("t2", -17.5, -5.0 + .3)):
        z1 = z1 if n == "t1" else -4.95
        boxes.append(bx(n, -1.26, 1.26, 1.55, 4.3, z0, z1, W, round=.04))
        m = int((z1-z0)/1.4)
        ribs.append(grp(n+"_ribs", [bx(f"r{i}", 1.24, 1.29, 1.6, 4.25, z0+.5+i*(z1-z0-1)/m-.06, z0+.5+i*(z1-z0-1)/m+.06, "#cfd0cd") for i in range(m+1)], mirror="x"))
        stripe.append(bx(n+"_stripe", -1.31, 1.31, 1.9, 2.18, z0-.02, z1+.02, RED))
        under += [bx(n+"_rail", -.55, .55, 1.15, 1.6, z0+.1, z1-.4, K, round=.1), bx(n+"_bumper", -1.2, 1.2, .55, .8, z0+.05, z0+.3, K, round=.2),
                  rod(n+"_hanger", [.45, .8, z0+.18], [.45, 1.3, z0+.18], .14, K, mirror="x"),
                  bx(n+"_flap", .55, 1.25, .35, 1.3, z0+.33, z0+.45, K, mirror="x"),
                  bx(n+"_lamp", .75, 1.1, .58, .77, z0-.02, z0+.1, "#b0302c", mirror="x")]
    under += [rod("drawbar", [0, 1.0, -4.3], [0, 1.0, -5.0], .18, K), bx("dolly", -.6, .6, .7, 1.2, -6.8, -4.8, K, round=.15),
              cyl("dolly_plate", [0, 1.32, -5.7], .65, .45, K),
              rod("leg", [.8, .5, 6.6], [.8, 1.3, 6.6], .13, K, mirror="x"), rod("leg2", [.8, .5, -7.8], [.8, 1.3, -7.8], .13, K, mirror="x"),
              bx("leg_cross", -.9, .9, 1.1, 1.35, 6.5, 6.7, K), bx("leg_cross2", -.9, .9, 1.1, 1.35, -7.9, -7.7, K),
              bx("side_guard", 1.0, 1.14, .85, 1.1, 1.0, 6.0, K, mirror="x"), bx("guard_post", .5, 1.1, .98, 1.2, 3.4, 3.6, K, mirror="x"),
              bx("side_guard2", 1.0, 1.14, .85, 1.1, -11.8, -8.2, K, mirror="x"), bx("guard_post2", .5, 1.1, .98, 1.2, -10.1, -9.9, K, mirror="x")]
    under += [rod(f"axle_bar{i}", [-1.0, R, z], [1.0, R, z], .14, K) for i, (_, z, _) in enumerate(axles)]
    return "Road train: red long nosed tractor with sleeper, bull bar and stacks, pulling two white box trailers with a red stripe", \
        [layer("Steel_body", "steel", [hood, cab, *visor], finish=PAINTED, hollow=True), layer("Aluminium_trailer", "aluminium", boxes + ribs, finish=PAINTED, hollow=True),
         layer("Steel_stripe", "steel", stripe, finish=PAINTED, hollow=True), layer("Steel_chassis", "steel", frame + under + grille, finish=PAINTED),
         layer("Stainless", "stainless_steel", chrome, hollow=True), layer("Glass", "clear_glass", glass), layer("Lamp", "lamp", lamps), *wl], {"parts": wp}


@piece("yacht")
def yacht():
    # real size 20 m long, 5.4 m beam, 8.5 m to the antenna tips; keel on y = 0
    NAVY, W, RED, TEAK, K = "#1f3766", "#ecece7", "#a3342c", "#b08250", "#27333c"
    out = [(2.35, -9.3), (2.65, -3.0), (2.5, 1.5), (1.95, 5.2), (1.05, 8.2), (.12, 10.2)]
    def hull(n, y0, y1, c, g=0.0):
        return grp(n, [side("sv", [(-9.3, .55), (-6.0, 0), (5.5, 0), (7.6, .5), (10.4, 3.0), (-9.3, 3.0)], 3.2, c, soft=.3),
                       plan("pv", half([(x+g, z+(g if z > 9 else -g if z < -9 else 0)) for x, z in out]), -.5, 4, c, soft=.35, mode="intersect"),
                       poly("sec", _ccw([(-1.2-g, -.1), (1.2+g, -.1), (2.5+g, 1.2), (2.8+g, 3.4), (-2.8-g, 3.4), (-2.5-g, 1.2)]), -12, 12, c, soft=.2, mode="intersect"),
                       bx("band", -4, 4, y0, y1, -12, 12, c, mode="intersect")])
    lower = [hull("lower", -.2, 2.0, NAVY)]
    keel = [hull("boot", .65, .9, RED, .03)]
    upper = [hull("upper", 2.0, 2.75, W, .02), hull("rubbing", 1.95, 2.08, W, .09),
             bx("platform", -2.1, 2.1, .9, 1.15, -10.2, -9.1, W, round=.2)]
    deck = [hull("deck", 2.72, 2.82, TEAK, -.22), bx("platform_teak", -1.9, 1.9, 1.13, 1.21, -10.05, -9.3, TEAK)]
    def block(n, prof, pl, c, soft=.25, **k):
        return grp(n, [side("sv", prof, 3, c, soft=soft), plan("pv", half(pl), 0, 9, c, soft=soft, mode="intersect")], **k)
    cabin_prof = [(-5.6, 2.75), (5.8, 2.75), (2.4, 4.45), (-4.9, 4.5)]
    cabin_pl = [(1.9, -5.8), (2.1, -2), (1.9, 1.5), (1.2, 4.6), (.45, 5.9)]
    cabin = [block("cabin", cabin_prof, cabin_pl, W),
             block("overhang", [(-7.3, 4.38), (2.0, 4.38), (1.5, 4.66), (-7.2, 4.66)], [(2.0, -7.4), (2.15, -2), (1.75, 1.0), (1.0, 2.2)], W, .1),
             rod("post", [1.75, 2.75, -6.9], [1.75, 4.45, -7.0], .11, W, mirror="x")]
    fly = [grp("fly", [block("wall", [(-5.0, 4.6), (1.3, 4.6), (.1, 5.45), (-5.0, 5.35)], [(1.65, -5.2), (1.8, -2), (1.35, .2), (.7, 1.3)], W, .15),
                       plan("well", half([(1.4, -5.4), (1.5, -2), (1.1, -.3), (.6, .2)]), 4.9, 9, W, soft=.15, mode="sub")])]
    arch = [side("leg", [(-4.9, 4.9), (-3.5, 4.9), (-4.5, 6.6), (-5.3, 6.6)], .13, W, x=1.62, soft=.08, mirror="x"),
            bx("top", -1.75, 1.75, 6.42, 6.68, -5.3, -4.35, W, round=.35),
            cyl("radar", [0, 6.9, -4.8], .5, .34, W, round=.6), cyl("dome", [.95, 6.85, -4.8], .26, .34, W, round=.8),
            cyl("dome_post", [-.95, 6.8, -4.8], .1, .35, W)]
    glass = [grp("band", [block("g", [(-4.6, 3.35), (4.58, 3.35), (3.0, 4.13), (-4.4, 4.18)], [(x+.05, z) for x, z in cabin_pl], K, .12)]),
             bx("aft_door", -1.2, 1.2, 2.85, 4.1, -5.68, -5.5, K, round=.1),
             grp("ports", [cyl(f"p{i}", [x, 1.58, z], .2, .3, K, axis="x", round=.3) for i, (x, z) in enumerate(((2.45, -4.6), (2.47, -3.2), (2.4, .2), (2.3, 1.6), (2.13, 3.0)))], mirror="x"),
             grp("fly_screen", [bent("screen", [(1.2, 5.45, -.6), (.7, 5.75, .25), (-.7, 5.75, .25), (-1.2, 5.45, -.6)], .1, K, f=.3)])]
    mull = [bx("mullion", 1.0, 2.6, 3.0, 4.4, z, z+.14, W, mirror="x") for z in (-2.3, .6)]
    mull = [grp("mullions", [block("m", [(-4.6, 3.3), (4.6, 3.3), (3.0, 4.18), (-4.4, 4.22)], [(x+.09, z) for x, z in cabin_pl], W, .05),
                             grp("cut", [bx("a", -3, 3, 2, 6, -2.3, -2.12, W), bx("b", -3, 3, 2, 6, .6, .78, W)], mode="intersect")])]
    rail_pts = [(2.3, -1.0), (2.28, 1.6), (1.8, 5.1), (.95, 8.1), (.0, 10.0)]
    rail = [bent("rail", [(x, 3.65 + max(0, z-5)*.04, z) for x, z in rail_pts], .07, SIL_, f=.4, mirror="x"),
            bent("mid", [(x, 3.2, z) for x, z in rail_pts], .05, SIL_, f=.4, mirror="x"),
            grp("posts", [rod(f"st{i}", [x, 2.7, z], [x, 3.68 + max(0, z-5)*.04, z], .07, SIL_) for i, (x, z) in enumerate(((2.3, -1), (2.28, 1.6), (2.05, 3.4), (1.8, 5.1), (1.38, 6.6), (.95, 8.1), (.48, 9.05), (.03, 9.95)))], mirror="x"),
            rod("ant", [.55, 6.6, -5.0], [.55, 8.6, -5.25], .07, SIL_, mirror="x"), rod("mast", [0, 7.0, -4.8], [0, 8.1, -4.9], .08, SIL_),
            ball("mast_lamp", [0, 8.15, -4.9], .28, SIL_)]
    return "Motor yacht: navy hull with a red waterline, white superstructure with dark window bands, flybridge, radar arch and bow rails", \
        [layer("Plastic_hull", "plastic", lower, hollow=True, finish="polished"), layer("Plastic_line", "plastic", keel, hollow=True),
         layer("Plastic_white", "plastic", upper + cabin + fly + arch + mull, hollow=True), layer("Wood_deck", "lumber", deck, hollow=True),
         layer("Glass", "clear_glass", glass), layer("Stainless", "stainless_steel", rail)], {"mount": "water"}


SIL_ = "#c6cacf"
run(__file__)
