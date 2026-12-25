"""REDO 01, the trial batch: car, labrador, man, toy blaster, house, two designs of each.
Usage: python tools/designs/redo01.py [car_a car_b dog_a dog_b man_a man_b toy_a toy_b house_a house_b]   (writes the candidate; no name: all)
Car: the bodywork is one solid cut out by a few very large curved surfaces (`low` below the waist, `cab` above it), each known at any offset g,
so that doors, lids, lamps and glass are the same surface a little in or out and always fit."""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, lathe, L, ring
from people import rod, basis, spl, unit, V, SDF, save, T, put, bigger, Person, Coat, Tube, hair_cap
from he01 import rot, euler, R


# ---------------------------------------------------------------- surfaces that cut
def hs(n, p, nr, c, g=0, blend=0, w=9, mode="intersect", **k):
    """Half space: keeps what lies behind the plane through p with outward normal nr, moved out by g (mode "sub": cuts what lies behind it)."""
    nr = unit(nr); M = basis(nr, (0, 0, 1) if abs(nr[2]) < .9 else (0, 1, 0)); return box(n, R(V(p)+nr*(g-w/2)), [w, w, w], c, rotate=euler(M), mode=mode, blend=blend, **k)
def big(n, top, nr, rr, c, g=0, blend=0, mode="intersect"):
    """Ellipsoid of radii rr whose surface passes through `top`; nr = axis letter with sign that points out there."""
    a = "xyz".index(nr[1]); s = 1 if nr[0] == "+" else -1; at = V(top).copy(); at[a] -= s*rr[a]; return ball(n, R(at), R([2*(r+g) for r in rr]), c, mode=mode, blend=blend)
def arc3(p, q, r):
    """Circle through three points of a plane: centre, radius."""
    A = np.array([[q[0]-p[0], q[1]-p[1]], [r[0]-p[0], r[1]-p[1]]])*2; b = [q[0]**2+q[1]**2-p[0]**2-p[1]**2, r[0]**2+r[1]**2-p[0]**2-p[1]**2]; o = np.linalg.solve(A, b); return o, math.hypot(*(o-np.array(p)))
def xdrum(n, zy, r, c, g=0, blend=0, mode="intersect", w=6): return cyl(n, R([0, zy[1], zy[0]]), r+g, w, c, axis="x", mode=mode, blend=blend)
def hard(k): return [{**x, "blend": 0} for x in k]
def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1


# ================================================================ cars
BLK, GREY, CHROME = "#1d1f22", "#3a3d41", "#c9ced2"
GLASS = "#6f8f9f"

class Car:
    """Half body for x > 0; every list goes into a group mirrored in x."""
    def __init__(s, **k): s.__dict__.update(k)
    def low(s, g=0, c=None, only=None):
        """only: names of the surfaces that matter for this part."""
        c = c or s.paint; t = s.top; e = .02+g; o = [box("block", [0, (s.floor+1.06)/2-g/2, (s.front+s.rear)/2], [2*(s.hw+e), 1.06-s.floor+g, s.front-s.rear+2*e], c), big("side", (s.hw, s.ys, s.zs), "+x", s.rside, c, g), hs("shoulder", (s.hw-.004, s.crease, 0), s.nsh, c, g, .010), hs("sill", (s.hw-.02, s.sill, 0), (1, -.75, 0), c, g, .03),]
        o += [big("nose", (0, s.ynose, s.front), "+z", s.rnose, c, g, s.corner), big("tail", (0, s.ytail, s.rear), "-z", s.rtail, c, g, s.corner), big("deck", (0, t[1], t[0]), "+y", t[2], c, g, s.edge)]
        return s.pick(o, only)
    @staticmethod
    def pick(o, only):
        if only: o = [x for x in o if x["name"] in only.split()]; o[0].pop("mode", None); o[0]["blend"] = 0
        return o
    def cab(s, g=0, c=None, only=None):
        c = c or s.paint; (x0, y0), (x1, y1) = s.flank; m = V((x0+x1)/2, (y0+y1)/2); n = unit((y1-y0, x0-x1)); q = math.hypot(x1-x0, y1-y0)/2; r = s.rfl; o = m-n*math.sqrt(r*r-q*q)
        scr = lambda n_, a, b, sg, rr, bl: s.screen(n_, a, b, sg, rr, c, g, bl)
        y2, za, zb = s.belt-.30, s.bl[0][0]-.05, s.ws[0][0]+.05; return s.pick([box("block", [0, (y2+s.roof+.02+g)/2, (za+zb)/2], [2*(x0+.08), s.roof+.02+g-y2, zb-za], c), ball("flank", R([o[0], o[1], s.zc]), R([2*(r+g), 2*(r+g), 2*(s.lfl+g)]), c, mode="intersect"), big("roof", (0, s.roof, s.zc), "+y", s.rroof, c, g, s.cant),
                scr("windscreen", *s.ws, 1, s.rws, s.header), scr("backlight", *s.bl, -1, s.rbl, s.header)], only)
    def screen(s, n, a, b, sg, r, c, g=0, blend=0, mode="intersect"):
        """Drum along the slope from a to b (z, y): a pane curved in plan."""
        a, b = V(0, a[1], a[0]), V(0, b[1], b[0]); d = unit(b-a); nr = V(0, -d[2], d[1]); nr = nr if nr[1] > 0 else -nr; o = a-nr*r
        return rod(n, o-d*3, o+d*3, r+g, c, mode=mode, blend=blend)
    def nrm(s, ab): d = unit(V(0, ab[1][1]-ab[0][1], ab[1][0]-ab[0][0])); n = V(0, -d[2], d[1]); return n if n[1] > 0 else -n
    def dlo(s, g=0, c=BLK, r=.035):
        """Side window opening, drawn on the side view and running along x."""
        o, q = arc3(*s.wtop); f, b = s.wfront, s.wback
        return [box("band", [.6, 1.2, 0], [1.4, 1.2, 5], c), hs("belt", (0, s.belt, 0), (0, -1, -s.wedge), c, g, r), xdrum("top", o, q, c, g, r), hs("front", (0, f[0][1], f[0][0]), s.nrm(f), c, g, r), hs("back", (0, b[0][1], b[0][0]), s.nrm(b), c, g, r*s.backr)]
    def door(s, g=0, c=None, x0=.735, d=.062):
        """Outline of the front door in the side view."""
        c = c or s.paint; z0, z1 = s.dz; y0 = s.dy
        return [grp("leaf", [box("leaf", [.6, (y0+s.belt+.05)/2, (z0+z1)/2], [1.4, s.belt+.05-y0+2*abs(g), z1-z0+2*g], c, round=.0), hs("leaf_front", (0, y0+.12, z1), (0, -.22, 1), c, g, .05), hs("leaf_foot", (0, y0, 0), (0, -1, 0), c, g, .05), box("depth", [x0+.4, .9, 0], [.8, 3, 6], c, mode="intersect")]),
                grp("frame", [*s.dlo(g+.042, c, .05), hs("rear_edge", (0, 0, z0), (0, 0, -1), c, g), {**s.cab(-d, c, "flank")[0], "mode": "sub", "blend": 0}])]
    def gap(s): return .007
    def cavity(s, c=GREY): return [grp("cabin", [grp("upper", [*s.cab(-.050, c), hs("above", (0, s.belt-.12, 0), (0, -1, 0), c)]), box("well", [0, (s.fl+s.belt)/2, (s.cz[0]+s.cz[1])/2], [1.40, s.belt-s.fl, s.cz[1]-s.cz[0]], c, round=.08)])]
    def arch(s, z, r, c, w=.30, n="arch"): return cyl(n, [s.hw-w/2+.06, s.wy, z], r, w+.12, c, axis="x")
    reb = BLK
    def holes(s, front=None):
        """Rebate round the side windows, then the openings between the pillars."""
        k = [box("pillar", [.6, 1.2, z], [2, 2, w], BLK, mode="sub", **({"rotate": [a, 0, 0]} if a else {})) for z, w, a in s.pillars]; clip = [hs("part", (0, 0, s.pillars[0][0]), (0, 0, -front), BLK)] if front else []
        reb = grp("rebate", [*s.dlo(.018, s.reb), {**s.cab(-.014, s.reb, "flank")[0], "mode": "sub", "blend": 0}], mode="sub")
        return [reb, grp("openings", [*s.dlo(0), *k, box("outer", [.75, 1.2, 0], [.75, 2, 6], BLK, mode="intersect")], mode="sub")]
    def panes(s, front):
        c = GLASS; z = s.pillars[0][0]
        return grp("side_glass", [grp("sheet", [*s.cab(-.020, c, "block flank"), {**s.cab(-.046, c, "flank")[0], "mode": "sub", "blend": 0}]), grp("cut", [*s.dlo(.010, c), hs("part", (0, 0, z), (0, 0, -1 if front else 1), c, -.012 if front else -.012)], mode="intersect"), box("outer", [.8, 1.2, 0], [.8, 2, 6], c, mode="intersect")])

TYRE = "#303236"
def car_wheel(Rw, w, style, rim):
    """Lying on its axle x, outer face to +x."""
    up = dict(rotate=[0, 0, -90]); h = w/2; r = Rw
    tyre = [grp("Tyre", [lathe("casing", [0, 0, 0], [[r*.80, -h*1.05], [r*.90, -h*1.0], [r*.975, -h*.86], [r*.998, -h*.55], [r, 0], [r*.998, h*.55], [r*.975, h*.86], [r*.90, h*1.0], [r*.80, h*1.05]], TYRE),
                        cyl("bore", [0, 0, 0], r*.69, 1, TYRE, mode="sub"), cyl("bead", [0, 0, 0], r*.765, 1, "#17181a", mode="seam", blend=.007),
                        grp("grooves", [grp("g", [cyl("o", [0, 0, 0], r*1.2, .011, "#17181a"), cyl("i", [0, 0, 0], r*.967, .1, "#17181a", mode="sub")], repeat=lin(1, 3, 1, 0, w*.25, 0))], mode="sub"),
                        grp("sipes", [box("sipe", [0, h*.86, 0], [.012, h*.46, r*.075], "#17181a", rotate=[-14, 0, 0], mirror="y")], repeat=rad(30, r*.985), mode="sub")], **up)]
    b = r*.70; f = h*.93
    m = [grp("Barrel", [lathe("barrel", [0, 0, 0], [[b*1.03, -h*.95], [b*1.03, -h*.80], [b*.97, -h*.6], [b*.97, h*.55], [b*1.03, h*.80], [b*1.03, f]], rim), lathe("well", [0, h*.3, 0], [[b*.80, -h*1.4], [b*.84, 0], [b*.95, h*.55], [b*.96, h*1.2]], GREY, mode="sub"), cyl("back", [0, -h*.45, 0], b*.98, .03, GREY)], **up),
         grp("Brake", [cyl("disc", [0, -h*.02, 0], b*.74, .03, "#8d9296", round=.1), cyl("bell", [0, h*.15, 0], b*.36, .10, "#5c6166", round=.2), box("caliper", [b*.60, h*.05, 0], [b*.30, .075, b*.62], "#6f757a", round=.3)], **up)]
    if style == "alloy":
        arm = [box("spoke", [b*.115, 0, b*.52], [b*.125, .05, b*1.0], rim, round=.35, rotate=[4, 9, 0], mirror="x")]
        m += [grp("Spokes", [grp("arms", [grp("y", arm, at=[0, h*.56, 0])], repeat=rad(5, 0)), cyl("boss", [0, h*.50, 0], b*.30, .07, rim, round=.35, blend=.02), cyl("cap", [0, h*.74, 0], b*.145, .03, GREY, round=.3),
                         cyl("nut", [0, h*.76, 0], b*.045, .05, GREY, mode="sub", repeat=rad(5, b*.215)), cyl("trim", [0, 0, 0], b*.99, 1, rim, mode="intersect")], **up)]
    else:                                                                 # pressed steel wheel with a domed chrome cap
        m += [grp("Dish", [lathe("dish", [0, h*.35, 0], [[b*.99, -.05], [b*.97, -.02], [b*.80, .012], [b*.62, .020], [b*.5, .026]], rim), grp("slots", [box("slot", [0, h*.35, 0], [b*.30, .3, b*.13], BLK, round=.7)], repeat=rad(10, b*.77), mode="sub")], **up),
              grp("Cap", [ball("cap", [0, h*.42, 0], [b*1.10, .11, b*1.10], CHROME), cyl("rim", [0, h*.42, 0], b*.575, .022, CHROME, round=.5), cyl("button", [0, h*.42+.05, 0], b*.17, .016, CHROME, round=.5)], **up),
              grp("Trim", [cyl("o", [0, f, 0], b*1.05, .02, CHROME, round=.5), cyl("i", [0, f, 0], b*.93, .2, CHROME, mode="sub")], **up)]
    return tyre, m

def seats(c, c2, y, zs, x=.36):
    """Front buckets (mirrored) and a rear bench."""
    f, r = zs; b = lambda n, at, size, cc=c, **k: box(n, at, size, cc, round=.45, **k)
    return [grp("Front", [b("cushion", [x, y+.16, f+.05], [.50, .18, .52]), b("back", [x, y+.46, f-.27], [.48, .62, .16], rotate=[-14, 0, 0]), b("head", [x, y+.80, f-.36], [.26, .16, .11], rotate=[-10, 0, 0]), box("stem", [x, y+.70, f-.33], [.10, .16, .03], GREY),
                          b("bolster", [x+.20, y+.24, f+.05], [.09, .13, .50], c2), box("rail", [x, y+.02, f+.03], [.34, .12, .40], GREY)], mirror="x"),
            grp("Rear", [b("cushion", [.29, y+.16, r+.10], [.60, .20, .50]), b("back", [.27, y+.42, r-.19], [.56, .54, .16], rotate=[-20, 0, 0])], mirror="x")]

def car_layers(s, steel, extra, parts_note, seat, about, wheels):
    """Puts the shared layers and the tags together. steel: shapes after the body in the mirrored group; extra: dict of further layers."""
    P = s.paint; M = dict(mirror="x"); G = .009
    lx = lambda n, k, sg: [grp(n, k)] if sg > 0 else [grp(n, k, mirror="x")]
    body = [grp("Lower", s.low()), grp("Cab", s.cab(), blend=.016), *s.sculpt()]
    arches = [{**s.arch(z, s.ra, GREY), "mode": "sub", "blend": 0} for z in s.axles]
    door_hole = [grp("door_hole", [*s.door(G, BLK, s.jamb)], mode="sub"), grp("door_way", [*s.door(-.05, GREY, .4, .4)], mode="sub")]
    st = [grp("Body", [*body, *arches, *s.lips(), *s.cavity(), *s.holes(), *door_hole, *steel], **M)]
    def leaf(sg):
        k = [grp("skin", [*[grp("Lower", s.low(0, None, "block side shoulder sill deck")), grp("Cab", s.cab(0, None, "block flank roof windscreen"), blend=.016), *s.sculpt()]]), grp("outline", s.door(0, P, s.jamb-.006, .068), mode="intersect"), *s.holes(), *s.leaf_trim()]
        one = [grp("Leaf", k, mirror="x"), box("half", [sg*1.5, 1, 0], [3, 4, 8], P, mode="intersect")]; return [grp("Door", one)]
    def half(k, sg): return [grp("Side", [*k, box("half", [sg*1.5, 1, 0], [3, 4, 8], GLASS, mode="intersect")])]
    layers = {"Steel": st+s.once(), "Steel_door_l": leaf(1), "Steel_door_r": leaf(-1), "Steel_trunk": s.trunk(), "Clear_glass": s.screens()+[grp("Quarter", [s.panes(False)], mirror="x")],
              "Clear_glass_door_l": half([grp("Pane", [s.panes(True)], mirror="x")], 1), "Clear_glass_door_r": half([grp("Pane", [s.panes(True)], mirror="x")], -1), **extra, "Cloth_seats": seat}
    mats = {"Steel": {"material": "steel", "hollow": True, "finish": ["painted"]}, "Steel_door_l": {"material": "steel", "hollow": True, "finish": ["painted"]}, "Steel_door_r": {"material": "steel", "hollow": True, "finish": ["painted"]}, "Steel_trunk": {"material": "steel", "finish": ["painted"]},
            "Clear_glass": "clear_glass", "Clear_glass_door_l": "clear_glass", "Clear_glass_door_r": "clear_glass", "Rubber_bumper": "rubber", "Plastic_lights": "plastic", "Plastic_trim": "plastic", "Steel_trim": "steel", "Cloth_seats": "cloth"}
    parts = {}; x = s.track; ya = s.wy
    for i, (sx, z) in enumerate(((1, s.axles[0]), (-1, s.axles[0]), (1, s.axles[1]), (-1, s.axles[1])), 1):
        ty, rm = car_wheel(s.wy, s.ww, *wheels); at = dict(at=[sx*x, ya, z], rotate=[0, 0 if sx > 0 else 180, 0]); layers[f"Rubber_wheel_{i}"] = [grp("Tyre", ty, **at)]; layers[f"Steel_wheel_{i}"] = [grp("Rim", rm, **at)]
        mats[f"Rubber_wheel_{i}"] = {"material": "rubber", "hollow": True}; mats[f"Steel_wheel_{i}"] = "steel"; parts[f"wheel_{i}"] = {"layers": [f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "joint": "spin", "pivot": R([sx*x, ya, z]), "axis": [1, 0, 0]}
    for q, sg in (("l", 1), ("r", -1)): parts["door_"+q] = {"layers": ["Steel_door_"+q, "Clear_glass_door_"+q], "joint": "hinge", "pivot": R([sg*(s.hw-.03), .7, s.dz[1]]), "axis": [0, sg, 0]}
    parts["trunk"] = {"layers": s.trunk_layers, "joint": "hinge", "pivot": R(s.tpivot), "axis": [1, 0, 0]}
    look = {"Steel": (.35, .25), "Clear": (.08, .1), "Rubber": (.85, 0), "Plastic": (.3, 0), "Cloth": (.9, 0)}
    Ls = [L(n, k, *look[n.split("_")[0]]) for n, k in layers.items() if k]; tg = T("car", ["automobile", "auto", "sedan", "saloon", "motor car"], {l["name"]: mats[l["name"]] for l in Ls}, setting=["street"], parts=parts)
    return about, tg, Ls


class Modern(Car):
    def sculpt(s): return [ball("flank_scoop", [s.hw+.055, .545, .02], [.16, .24, 2.1], s.paint, mode="sub", blend=.025, rotate=[1.5, 0, 0])]
    def lips(s): return [grp("Lips", [grp("lip", [s.arch(0, s.ra+.034, s.paint, n="o"), s.arch(0, s.ra, s.paint, .6, n="i") | {"mode": "sub", "blend": 0}], at=[0, 0, z]) for z in s.axles]+[grp("skin", [*s.low(.012, None, "block side shoulder"), hs("foot", (0, s.floor+.04, 0), (0, -1, 0), s.paint)], mode="intersect")], blend=.006)]
    def lamp_zone(s, g=0, c=BLK): return [box("lamp", [.70, .665, 1.86], [.46+2*g, .125+2*g, .62], c, rotate=[0, 0, 13], round=0), hs("inner", (.47, .665, 0), (-1, -.55, 0), c, g, .02), hs("outer", (0, .70, 1.66), (0, .35, -1), c, g, .02)]
    def tail_zone(s, g=0, c=BLK): return [box("lamp", [.72, .845, -1.95], [.46+2*g, .150+2*g, .50], c, rotate=[0, 0, 8], round=0), hs("inner", (.50, .84, 0), (-1, .35, 0), c, g, .02), hs("outer", (0, .84, -1.84), (0, .5, 1), c, g, .02)]
    def mouth(s, g=0, c=BLK): return [box("mouth", [0, .590, 2.1], [1.04+2*g, .150+2*g, .6], c, round=0), hs("end", (.435, .590, 0), (1, .75, 0), c, g, .03)]
    def intake(s, g=0, c=BLK): return [box("intake", [0, .325, 2.1], [1.24+2*g, .125+2*g, .6], c, round=0), hs("end", (.56, .32, 0), (1, -.5, 0), c, g, .03)]
    def lid(s, g=0, c=None): return [box("lid", [0, 1.0, -2.0], [1.20+2*g, .66+2*g, .86+2*g], c or s.paint, round=.10), hs("under", (0, .74, 0), (0, -1, 0), c or s.paint, g, .03)]
    def trunk(s):
        P = s.paint
        return [grp("Lid", [grp("Lower", s.low()), grp("zone", s.lid(), mode="intersect"), grp("inner", hard(s.low(-.056, GREY, "block shoulder deck tail")), mode="sub"), grp("behind_glass", s.cab(.006, P, "block backlight flank"), mode="sub"),
                            box("plate_niche", [0, .800, -2.2], [.60, .15, .19], P, round=.15, mode="sub", blend=.008), box("handle", [0, .888, -2.145], [.22, .026, .06], P, round=.4)], mirror="x")]
    def leaf_trim(s):
        P = s.paint; F = s.F; hx = float(F.hits([[3, .855, -.20]], [[-1, 0, 0]])[0][0, 0])
        return [ball("scoop", [hx+.004, .855, -.21], [.05, .065, .17], P, mode="sub", blend=.008), box("handle", [hx+.012, .862, -.215], [.028, .026, .20], P, round=.7),
                grp("waist", [box("line", [.9, .40, 0], [.6, .02, 3], P)], mode="seam", blend=.0) if 0 else box("rocker", [1.0, .385, .2], [.6, .012, 3], P, mode="seam", blend=.010),
                grp("Mirror", [box("arm", [.86, .985, .60], [.17, .035, .07], BLK, round=.4), grp("housing", [box("shell", [0, 0, 0], [.215, .140, .15], P, round=.8), hs("flat", (0, 0, -.022), (0, 0, -1), P, blend=.010), box("glass", [.004, 0, -.028], [.175, .105, .02], "#aab7bf", round=.5, mode="sub")], at=[.985, 1.025, .60], rotate=[0, 8, -4])])]
    def screens(s):
        c = GLASS; o = []
        for n, ab, r, sg, w0, w1 in (("Windscreen", s.ws, s.rws, 1, *s.wg), ("Rear_window", s.bl, s.rbl, -1, *s.wr)):
            o.append(grp(n, [*s.cab(-.012, c, "block "+("windscreen" if sg > 0 else "backlight")+" flank"), {**s.cab(-.040, c, "windscreen" if sg > 0 else "backlight")[0], "mode": "sub", "blend": 0}, grp("pane", s.pane(ab, .012, w0, w1, c, sg), mode="intersect")], mirror="x"))
        return o
    def pane(s, ab, g, w0, w1, c, sg):
        a, b = V(0, ab[0][1], ab[0][0]), V(0, ab[1][1], ab[1][0]); d = unit(b-a); l = np.linalg.norm(b-a); n = s.nrm(ab); m = (a+b)/2
        p0 = a+d*.085; p1 = b-d*.055
        return [put("frame", basis(d, n), m, [box("slab", [0, 0, 0], [3, l+.2, .30], c)]), hs("foot", p0, -d, c, g, .04), hs("head", p1, d, c, g, .04), hs("post", a+V(w0, 0, 0), V(l, (w0-w1)*d[1], (w0-w1)*d[2]), c, g, .04)]
    def once(s):
        P = s.paint; return [grp("Fin", [lathe("fin", [0, 0, 0], [[.038, -.04], [.030, .0], [.010, .045], [0, .062]], P, size=[.7, 1, 2.2]) if 0 else ball("fin", [0, 0, 0], [.055, .16, .24], P), hs("rake", (0, .03, .02), (0, .7, .8), P, blend=.01)], at=[0, s.roof-.035, -.93]),
                             box("fuel_flap", [-1.0, .87, -1.50], [.6, .15, .16], BLK, round=.2, mode="seam", blend=.008)]

def car_a():
    P = "#2f6db5"
    s = Modern(paint=P, hw=.90, ys=.60, zs=-.1, rside=(1.0, 1.55, 6.4), nsh=(1, .42, .018), crease=.80, sill=.33, top=(-.75, 1.02, (12, 11.5, 12.9)), edge=.05, front=2.17, rear=-2.15, ynose=.46, ytail=.66, rnose=(3.0, 1.55, 4.5), rtail=(3.3, 1.9, 4.5), corner=.09, floor=.20,
               flank=((.790, .95), (.600, 1.40)), rfl=2.2, lfl=4.6, zc=-.28, roof=1.465, rroof=(4.0, 4.3, 5.0), cant=.09, ws=((1.12, .90), (.24, 1.405)), bl=((-1.76, 1.0), (-.98, 1.385)), rws=1.7, rbl=1.7, header=.05,
               wtop=((.32, 1.325), (-.28, 1.378), (-1.08, 1.300)), belt=.985, wedge=.035, wfront=((.895, .90), (.015, 1.405)), wback=((-1.47, 1.0), (-.69, 1.385)), backr=1.0, dz=(-.36, .80), dy=.300, jamb=.735, fl=.34, cz=(-1.30, .86), wy=.325, ww=.215, ra=.375, axles=(1.33, -1.30), track=.775,
               pillars=((-.36, .085, 0), (-1.02, .035, 0)), wg=(.665, .50), wr=(.60, .475), tpivot=(0, .985, -1.62), trunk_layers=["Steel_trunk"])
    s.F = SDF(s.low())
    gl = .008
    steel = [grp("lamp_hole", [*s.lamp_zone(gl), grp("in", s.low(-.10, BLK, "block side nose"), mode="sub")], mode="sub"), grp("tail_hole", [*s.tail_zone(gl), grp("in", s.low(-.08, BLK, "block side tail"), mode="sub")], mode="sub"),
             grp("mouth", [*s.mouth(), {**s.low(-.09, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="sub", blend=.010), grp("intake", [*s.intake(), {**s.low(-.10, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="sub", blend=.010),
             box("fog", [.735, .345, 2.05], [.17, .085, .30], BLK, round=.3, rotate=[0, 25, 10], mode="sub", blend=.010),
             grp("lid_hole", [*s.lid(.007), grp("in", hard(s.low(-.052, GREY, "block shoulder deck tail")), mode="sub"), grp("glass_foot", hard(s.cab(.0, P, "block backlight flank")), mode="sub")], mode="sub"), box("boot", [0, .80, -1.83], [.96, .74, .34], GREY, mode="sub", round=.1),
             grp("ws_hole", [grp("p", s.pane(s.ws, .004, .665, .50, BLK, 1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"), grp("bl_hole", [grp("p", s.pane(s.bl, .004, .60, .475, BLK, -1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"),
             grp("bonnet", [box("b", [0, .9, 1.47], [1.36, .9, 1.10], BLK, round=.12)], mode="seam", blend=.009), grp("bumper_line", [box("b", [0, .30, 1.90], [1.9, .545, .62], BLK)], mode="seam", blend=.008),
             grp("rear_bumper", [box("b", [0, .30, -1.93], [1.9, .74, .52], BLK)], mode="seam", blend=.008),
             grp("rear_door", [grp("leaf", [box("l", [.7, .66, -.76], [1.2, .72, .79], BLK, round=.04), cyl("arch", [.7, s.wy, s.axles[1]], .43, 2, BLK, axis="x", mode="sub")]), grp("frame", [*s.dlo(.042, BLK, .05), hs("f", (0, 0, -.37), (0, 0, 1), BLK), ])], mode="seam", blend=.008),
             ball("scoop", [.905, .885, -.965], [.05, .065, .17], P, mode="sub", blend=.008), box("handle", [.905, .892, -.97], [.028, .026, .20], P, round=.7), box("rocker", [1.0, .385, 0], [.6, .012, 1.80], P, mode="seam", blend=.010),
             box("tunnel", [0, .19, -.2], [.30, .20, 3.4], GREY, round=.3, mode="sub"), box("pan", [.42, .19, 0], [.40, .035, 1.7], GREY, round=.3, mode="sub"),
             box("plate_seat", [0, .455, 2.17], [.27, .09, .02], P, round=.2)]
    lens = grp("Head", [*s.low(-.012, "#d3dde2", "block side shoulder deck nose"), grp("zone", s.lamp_zone(0, "#d3dde2"), mode="intersect"), cyl("bowl1", [.735, .672, 1.9], .046, .6, BLK, axis="z", mode="sub"), cyl("bowl2", [.605, .642, 1.98], .042, .6, BLK, axis="z", mode="sub"), grp("in", s.low(-.105, GREY, "block side nose"), mode="sub")], mirror="x")
    zf = lambda x, y, o=0: float(s.F.hits([[x, y, 4]], [[0, 0, -1]])[0][0, 2])+o
    lights = [lens, grp("Bulbs", [ball("lens1", [.735, .672, zf(.735, .672, -.050)], [.084, .084, .07], "#fbfdfd"), ball("lens2", [.605, .642, zf(.605, .642, -.045)], [.076, .076, .07], "#fbfdfd"), cyl("back1", [.735, .672, zf(.735, .672, -.11)], .042, .10, GREY, axis="z"), cyl("back2", [.605, .642, zf(.605, .642, -.11)], .038, .10, GREY, axis="z"),
                                        cyl("fog_lamp", [.722, .345, zf(.722, .345, -.055)], .032, .06, "#eef3f4", axis="z", round=.4)], mirror="x"),
              grp("Tail", [*s.low(-.006, "#b3161b", "block side shoulder deck tail"), grp("zone", s.tail_zone(0, "#b3161b"), mode="intersect"), grp("in", s.low(-.085, GREY, "block side tail"), mode="sub"), box("reverse", [.655, .838, -2.1], [.16, .042, .20], "#eee7e2", rotate=[0, 0, 8], round=.4, mode="sub"), box("line", [.7, .815, -2.0], [.6, .012, .7], "#7d0d12", rotate=[0, 0, 8], mode="seam", blend=.006)], mirror="x"),
              grp("Reflector", [box("r", [.62, .42, -2.105], [.17, .035, .05], "#b3161b", round=.4, rotate=[0, -12, 0])], mirror="x")]
    grille = [grp("Grille", [grp("bars", [box("bar", [0, .590, 0], [1.0, .014, 8], "#5a6065", repeat=lin(1, 4, 1, 0, .034, 0)), grp("zone", s.mouth(.004), mode="intersect"), grp("shell", [*s.low(-.022, BLK, "nose"), {**s.low(-.095, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect")]),
                          grp("rim", [grp("o", s.mouth(.004, CHROME)), grp("i", s.mouth(-.012, CHROME), mode="sub"), grp("shell", [*s.low(.008, CHROME, "nose"), {**s.low(-.06, CHROME, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect")]),
                          grp("lower", [box("bar", [0, .325, 0], [1.3, .016, 8], "#33373a", repeat=lin(1, 3, 1, 0, .034, 0)), box("post", [.0, .325, 0], [.016, .2, 8], "#33373a", repeat=lin(9, 1, 1, .13, 0, 0)), grp("zone", s.intake(.004), mode="intersect"), grp("shell", [*s.low(-.045, BLK, "nose"), {**s.low(-.105, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect")])], mirror="x"),
              grp("Plates", [box("front", [0, .455, 2.176], [.48, .100, .022], "#e8eaea", round=.2), box("rear", [0, .800, -2.108], [.50, .105, .03], "#e8eaea", round=.2)]),
              grp("Wipers", [rod("arm", V(.10, 0, 0)+s.pt(s.ws, .10, .012), V(-.32, 0, 0)+s.pt(s.ws, .16, -.002), .010, BLK, round=1), rod("arm2", V(.62, 0, 0)+s.pt(s.ws, .10, -.075), V(.18, 0, 0)+s.pt(s.ws, .16, .010), .010, BLK, round=1)])]
    inside = [grp("Dash", [box("dash", [0, .82, .66], [1.24, .22, .30], GREY, round=.4), box("binnacle", [.36, .965, .62], [.34, .07, .20], BLK, round=.6), box("console", [0, .52, .15], [.20, .30, 1.0], GREY, round=.3), box("screen", [0, .93, .535], [.24, .13, .03], BLK, round=.2, rotate=[-12, 0, 0])]),
              grp("Steering", [cyl("o", [0, 0, 0], .185, .032, BLK, round=.8), cyl("i", [0, 0, 0], .150, .2, BLK, mode="sub", blend=.01), box("spoke", [0, 0, 0], [.33, .022, .05], BLK, round=.4), box("spoke2", [0, 0, -.08], [.05, .022, .17], BLK, round=.4), cyl("hub", [0, 0, 0], .06, .05, BLK, round=.4)], at=[.36, .90, .44], rotate=[-62, 0, 0]),
              rod("column", (.36, .90, .44), (.36, .82, .62), .035, BLK)]
    under = [grp("Bumper", [grp("splitter", [*s.low(.012, BLK, "block nose"), box("slab", [0, .205, 1.95], [1.50, .03, .7], BLK, mode="intersect")]), box("diffuser", [0, .235, -2.02], [1.05, .07, .22], BLK, round=.3), box("fin", [0, .22, -2.05], [.02, .07, .20], BLK, round=.2, repeat=lin(5, 1, 1, .20))])]
    pipe = [rod("exhaust", (.12, .235, 1.0), (.12, .235, -1.55), .035, "#7d8286"), box("silencer", [.38, .245, -1.80], [.46, .11, .22], "#7d8286", round=.6), rod("link", (.12, .235, -1.55), (.38, .245, -1.80), .03, "#7d8286", round=1), rod("tip", (.52, .245, -1.80), (.52, .245, -2.14), .034, CHROME), rod("tip_bore", (.52, .245, -2.05), (.52, .245, -2.3), .025, BLK, mode="sub"),
            rod("axle", (-.72, .325, -1.30), (.72, .325, -1.30), .035, GREY), rod("axle_f", (-.72, .325, 1.33), (.72, .325, 1.33), .035, GREY), box("engine", [0, .32, 1.33], [.5, .24, .4], GREY, round=.3)]
    about = ("Modern family saloon, blue. Mass: one skin cut out by a few huge curved surfaces: flank, shoulder plane (its meeting with the flank is the crisp line), deck, nose, tail; the cab the same way. Cut: wheel arches, window openings with a black rebate, doorways, boot, lamp boxes, grille and intake. "
             "Seams: bonnet, bumpers, rear doors. Mirror: everything in x. Added: arch lips, mirrors, handles, wipers, five double-spoke wheels, brakes, seats, dash, exhaust.")
    return car_layers(s, steel, {"Rubber_bumper": under, "Plastic_lights": lights, "Plastic_trim": grille+inside, "Steel_trim": pipe}, "", seats("#5b6068", "#474b52", .34, (.02, -.92)), about, ("alloy", CHROME))

def _pt(s, ab, t, lift):
    a, b = V(0, ab[0][1], ab[0][0]), V(0, ab[1][1], ab[1][0]); return a+unit(b-a)*t+s.nrm(ab)*(lift+.004)
Car.pt = _pt



class Classic(Modern):
    reb = CHROME
    def sculpt(s): return [grp("rib", [*s.low(.012, CHROME, "block side"), box("slab", [.8, .585, 0], [.5, .026, 2*s.rib], CHROME, mode="intersect")], blend=.0)]
    def lid(s, g=0, c=None): return [box("lid", [0, 1.0, -1.82], [1.16+2*g, .84+2*g, .78+2*g], c or s.paint, round=.09), hs("under", (0, .575, 0), (0, -1, 0), c or s.paint, g, .03)]
    def trunk(s):
        P = s.paint
        return [grp("Lid", [grp("Lower", s.low()), grp("zone", s.lid(), mode="intersect"), grp("inner", hard(s.low(-.056, GREY, "block shoulder deck tail")), mode="sub"), grp("behind_glass", s.cab(.006, P, "block backlight flank"), mode="sub"),
                            box("handle", [0, .735, s.tz(0, .735)-.004], [.17, .035, .03], CHROME, round=.5), cyl("lock", [0, .680, s.tz(0, .680)], .020, .02, CHROME, axis="z", round=.3)], mirror="x")]
    def nz(s, x, y): return float(s.F.hits([[x, y, 4]], [[0, 0, -1]])[0][0, 2])
    def tz(s, x, y): return float(s.F.hits([[x, y, -4]], [[0, 0, 1]])[0][0, 2])
    def leaf_trim(s):
        hx = float(s.F.hits([[3, .755, -.26]], [[-1, 0, 0]])[0][0, 0]); P = s.paint
        return [ball("scoop", [hx+.004, .752, -.27], [.045, .060, .13], P, mode="sub", blend=.008), box("handle", [hx+.020, .758, -.28], [.022, .024, .17], CHROME, round=.6), box("handle_foot", [hx+.006, .758, -.345], [.04, .028, .03], CHROME, round=.4), box("handle_foot2", [hx+.006, .758, -.215], [.04, .028, .03], CHROME, round=.4),
                grp("Mirror", [rod("arm", (.70, .850, .60), (.870, 1.000, .585), .022, CHROME, round=1), grp("housing", [ball("shell", [0, 0, .01], [.17, .125, .12], CHROME), hs("flat", (0, 0, -.008), (0, 0, -1), CHROME), cyl("glass", [0, 0, -.010], .045, .012, "#aab7bf", axis="z", mode="sub")], at=[.865, 1.005, .58], rotate=[0, 6, 0])])]
    def once(s): return []

def car_b():
    P, OFF = "#cf4030", "#efe6d2"
    s = Classic(paint=P, hw=.815, ys=.56, zs=-.05, rside=(1.0, 1.25, 5.2), nsh=(1, .36, 0), crease=.745, sill=.29, top=(-.35, .925, (8.4, 14, 15.5)), edge=.06, front=1.98, rear=-1.99, ynose=.56, ytail=.60, rnose=(2.9, 1.7, 4.2), rtail=(2.9, 1.7, 4.2), corner=.10, floor=.20, rib=1.80,
                flank=((.725, .90), (.605, 1.33)), rfl=2.2, lfl=4.2, zc=-.28, roof=1.405, rroof=(3.0, 3.0, 3.9), cant=.10, ws=((.93, .885), (.43, 1.345)), bl=((-1.50, .885), (-.98, 1.345)), rws=1.8, rbl=1.8, header=.07,
                wtop=((.32, 1.262), (-.28, 1.292), (-.96, 1.250)), belt=.915, wedge=.0, wfront=((.765, .885), (.265, 1.345)), wback=((-1.27, .885), (-.75, 1.345)), backr=2.0, dz=(-.43, .70), dy=.275, jamb=.655, fl=.30, cz=(-1.10, .74), wy=.300, ww=.170, ra=.338, axles=(1.20, -1.19), track=.710,
                pillars=((-.43, .075, 0), (.40, .022, 0)), wg=(.625, .515), wr=(.60, .49), tpivot=(0, .91, -1.44), trunk_layers=["Steel_trunk"])
    s.F = SDF(s.low()); X, Y = .575, .640
    ringz = lambda n, x, y, z, ro, ri, t, c: grp(n, [cyl("o", [x, y, z], ro, t, c, axis="z", round=.35), cyl("i", [x, y, z], ri, t+.2, c, axis="z", mode="sub")])
    gr = lambda g, c: [box("grille", [0, .635, 1.9], [.80+2*g, .150+2*g, .6], c, round=.16)]
    steel = [cyl("lamp_box", [X, Y, 1.9], .108, .5, BLK, axis="z", mode="sub"), grp("tail_box", [box("t", [.625, .690, -1.95], [.165, .245, .30], BLK, round=.5)], mode="sub"), grp("mouth", [*gr(0, BLK), {**s.low(-.07, BLK, "nose")[0], "mode": "sub", "blend": 0}], mode="sub"),
             grp("lid_hole", [*s.lid(.008, BLK), grp("in", hard(s.low(-.052, GREY, "block shoulder deck tail")), mode="sub"), grp("glass_foot", hard(s.cab(.0, P, "block backlight flank")), mode="sub")], mode="sub"), box("boot", [0, .68, -1.66], [.92, .60, .34], GREY, mode="sub", round=.1),
             grp("ws_hole", [grp("p", s.pane(s.ws, .004, *s.wg, BLK, 1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"), grp("bl_hole", [grp("p", s.pane(s.bl, .004, *s.wr, BLK, -1)), hs("c", (0, s.belt-.09, 0), (0, -1, 0), BLK)], mode="sub"),
             grp("bonnet", [box("b", [0, 1.17, 1.38], [1.12, .9, 1.03], BLK, round=.10)], mode="seam", blend=.009), grp("bonnet_spine", [box("spine", [0, .5, 1.45], [.09, 1.5, 1.2], P)], mode="seam", blend=.006),
             grp("louvres", [box("vent", [0, .90, 1.01], [.075, .3, .016], BLK, round=.3)], at=[.21, 0, 0], repeat=lin(4, 1, 1, .105, 0, 0), mode="sub"),
             box("tunnel", [0, .19, -.2], [.28, .20, 3.2], GREY, round=.3, mode="sub"), box("pan", [.40, .19, 0], [.36, .035, 1.5], GREY, round=.3, mode="sub"),
             box("flash", [.60, .30, s.nz(.60, .30)], [.15, .055, .03], BLK, round=.3, mode="sub")]
    zl = s.nz(X, Y)
    lights = [grp("Lamps", [grp("lens", [ball("lens", [X, Y, zl-.022], [.188, .188, .075], "#e9f0f2"), box("flutes", [X, Y, zl], [.008, .3, .3], "#b9c6cc", repeat=lin(5, 1, 1, .034, 0, 0), mode="seam", blend=.004)]), cyl("bucket", [X, Y, zl-.075], .100, .10, GREY, axis="z"),
                            box("turn", [.60, .30, s.nz(.60, .30)-.002], [.135, .043, .035], "#ec8a1f", round=.4),
                            grp("tail", [*s.low(.012, "#b3161b", "block side shoulder deck tail"), box("t", [.625, .690, -1.95], [.150, .230, .30], "#b3161b", round=.5, mode="intersect"), {**s.low(-.12, GREY, "tail")[0], "mode": "sub", "blend": 0}, box("amber", [.625, .765, -2.1], [.3, .085, .5], "#ec8a1f", mode="sub") if 0 else box("split", [.625, .735, -2.0], [.3, .014, .5], "#5a0b0e", mode="seam", blend=.007), box("white", [.625, .612, -2.05], [.09, .035, .2], "#eee7e2", round=.5, mode="sub")])], mirror="x")]
    bar = lambda g0, g1, y, h, c, n: grp(n, [grp("outer", s.low(g1, c, "block side nose tail")), grp("inner", s.low(g0, c, "block side nose tail"), mode="sub"), box("slab", [.5, y, 0], [2, h, 5], c, round=.0, mode="intersect"), box("ends", [.95, y, .02], [.62, 1, 3.24], c, mode="sub", round=.12)])
    chrome = [grp("Bumpers", [bar(.020, .065, .420, .095, CHROME, "blade"), box("stay_f", [.36, .42, 1.93], [.06, .05, .16], CHROME), box("stay_r", [.36, .42, -1.93], [.06, .05, .16], CHROME)], mirror="x"),
              grp("Bezels", [grp("bezel", [cyl("o", [X, Y, zl-.004], .122, .060, CHROME, axis="z", round=.5), cyl("i", [X, Y, zl], .092, .3, CHROME, axis="z", mode="sub")]),
                             grp("grille_frame", [*gr(.016, CHROME), grp("in", gr(-.004, CHROME), mode="sub"), grp("shell", [*s.low(.014, CHROME, "nose"), {**s.low(-.05, CHROME, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect")]),
                             grp("grille_bars", [box("bar", [0, .635, 0], [.80, .013, 6], CHROME, repeat=lin(1, 5, 1, 0, .027, 0)), box("mid", [0, .635, 0], [.03, .15, 6], CHROME), grp("shell", [*s.low(-.008, CHROME, "nose"), {**s.low(-.072, CHROME, "nose")[0], "mode": "sub", "blend": 0}], mode="intersect"), grp("in", gr(.004, CHROME), mode="intersect")])], mirror="x"),
              rod("exhaust", (.12, .215, 1.0), (.12, .215, -1.45), .032, "#7d8286"), box("silencer", [.36, .225, -1.62], [.44, .10, .20], "#7d8286", round=.6), rod("link", (.12, .215, -1.45), (.34, .225, -1.62), .028, "#7d8286", round=1), rod("tip", (.46, .235, -1.62), (.46, .235, -2.02), .028, CHROME), rod("tip_bore", (.46, .235, -1.95), (.46, .235, -2.2), .019, BLK, mode="sub"),
              rod("axle", (-.66, .30, -1.19), (.66, .30, -1.19), .035, GREY), ball("diff", [0, .30, -1.19], [.24, .22, .26], GREY), rod("axle_f", (-.66, .30, 1.20), (.66, .30, 1.20), .035, GREY), box("engine", [0, .30, 1.20], [.45, .24, .4], GREY, round=.3)]
    rubber = [grp("Rubber", [bar(.060, .078, .420, .032, BLK, "strip"), box("overrider_f", [.36, .425, s.nz(.36, .425)+.055], [.055, .15, .075], BLK, round=.6), box("overrider_r", [.36, .425, s.tz(.36, .425)-.055], [.055, .15, .075], BLK, round=.6)], mirror="x")]
    trim = [grp("Plates", [box("front", [0, .300, s.nz(0, .30)+.006], [.44, .095, .03], "#e8eaea", round=.2), box("rear", [0, .600, s.tz(0, .60)-.0], [.44, .095, .03], "#e8eaea", round=.2)][:1]+[box("rear", [0, .515, s.tz(0, .515)-.004], [.44, .09, .03], "#e8eaea", round=.2)]),
            grp("Wipers", [rod("arm", V(-.08, 0, 0)+s.pt(s.ws, .10, .012), V(-.42, 0, 0)+s.pt(s.ws, .16, -.040), .010, BLK, round=1), rod("arm2", V(.44, 0, 0)+s.pt(s.ws, .10, -.035), V(.08, 0, 0)+s.pt(s.ws, .16, .012), .010, BLK, round=1)]),
            grp("Dash", [box("dash", [0, .80, .56], [1.14, .16, .24], GREY, round=.4), box("face", [0, .80, .44], [1.0, .07, .03], OFF, round=.3), cyl("dial", [.32, .86, .46], .07, .07, BLK, axis="z", round=.3), rod("lever", (0, .32, .20), (0, .62, .14), .012, BLK), ball("knob", [0, .63, .138], .05, BLK)]),
            grp("Steering", [cyl("o", [0, 0, 0], .185, .026, OFF, round=.8), cyl("i", [0, 0, 0], .158, .2, OFF, mode="sub", blend=.01), box("spoke", [0, 0, 0], [.33, .016, .03], OFF, round=.4), cyl("hub", [0, 0, 0], .045, .05, OFF, round=.4)], at=[.32, .85, .33], rotate=[-58, 0, 0]), rod("column", (.32, .85, .33), (.32, .78, .50), .03, BLK)]
    about = ("Small classic saloon, two doors, cherry red with bright trim. Mass: one skin cut out by huge curved surfaces, upright three-box outline, rounded edges. Cut: wheel arches, window openings with a bright rebate, doorways, boot, lamp boxes, grille, vents. Seams: bonnet and its spine. Mirror: everything in x. "
             "Added: chrome bumpers with a rubber strip, bezels, grille bars, waist rib, door mirrors, pressed wheels with domed caps, bench seats, thin steering wheel.")
    a, t, Ls = car_layers(s, steel, {"Rubber_bumper": rubber, "Plastic_lights": lights, "Plastic_trim": trim, "Steel_trim": chrome}, "", seats("#e6d9bd", "#d6c6a4", .30, (-.02, -.80), .32), about, ("steel", OFF))
    return a, t, Ls



# ================================================================ labrador
import beasts as B
from he04 import inflate
m_ = dict(mirror="x")

def lab_head(c, ear, pale, open_=False, tongue="#dd7a78"):
    """Head in head lengths: back of the skull z 0, nose z 1. -> Head, shapes for the skin layer."""
    N, K = "#231a18", "#3a2320"; h = B.Head(c); skin = []
    h.mass(ball("cranium", [0, .070, .27], [.60, .50, .60], c), ball("cheek", [.150, -.075, .27], [.30, .34, .40], c, blend=.07, **m_), ball("brow", [.105, .165, .425], [.20, .16, .20], c, blend=.06, **m_),
           spl("muzzle", [(0, -.045, .40, .165), (0, -.060, .64, .142), (0, -.058, .825, .124)], pale, .045), ball("flew", [.085, -.125, .725], [.165, .205, .40], pale, blend=.035, **m_))
    if open_:
        h.mass(spl("jaw", [(0, -.170, .26, .120), (0, -.275, .50, .080), (0, -.335, .70, .062)], pale, .035), ball("chin", [0, -.335, .72], [.150, .085, .13], pale, blend=.02))
        h.coat += [grp("mouth", [ball("gape", [0, -.245, .66], [.205, .120, .46], K)], mode="sub", blend=.008)]
        skin += [ball("mouth_lining", [0, -.240, .56], [.18, .10, .22], "#8d4a48"), spl("tongue", [(0, -.262, .54, .040), (0, -.268, .68, .044), (0, -.290, .79, .040), (0, -.335, .825, .030)], tongue, 0), spl("tongue2", [(.038, -.262, .54, .034), (.040, -.268, .68, .038), (.036, -.292, .79, .033), (.024, -.330, .822, .026)], tongue, .02, **m_)]
    else: h.mass(spl("jaw", [(0, -.165, .26, .120), (0, -.205, .50, .085), (0, -.200, .74, .064)], pale, .025))
    h.F = B.Hide(h.coat)
    if not open_: h.line("lip", [(.38, -.190), (.48, -.205), (.60, -.212), (.71, -.200)], [.010, .014, .015, .012], K, B.side(), deep=.018)
    E = V(.158, .085, .50); Pq, Nq = h.F.hits([B.look(E, 30, 6)(0, 0)]); Pq, Nq = Pq[0], Nq[0]; q = .062; O = Pq-Nq*q*.62; f = euler(basis((0, 1, 0), Nq*[1, .4, 1])); g = lambda n, k, **w: grp(n, k, at=R(O), rotate=f, **m_, **w)
    h.coat += [ball("socket", R(Pq+Nq*.020), [.165, .125, .080], c, mode="sub", blend=.035, rotate=f, **m_)]
    h.eyes.append(g("eye", [ball("ball", [0, 0, 0], [2*q]*3, "#4a2912"), ball("pupil", [0, 0, .016], [.092, .092, .100], "#0d0806"), ball("light", [.020, .026, .052], [.020]*3, "#f3efe8")]))
    lid = lambda y, a0, a1, rr, up: [(q*1.02*math.sin(math.radians(a)), y+up*q*(1.0 if up > 0 else .86)*math.cos(math.radians(a)), q*.60*(1-.45*abs(a/90)**2), rr) for a in np.linspace(a0, a1, 7)]
    tl = lambda k: [grp("tilt", k, rotate=[0, 0, -13])]              # outer corner lower: a soft look
    h.coat.append(g("lids", tl([spl("rim", lid(.000, -88, 88, .0125, 1), "#3a2a20"), spl("rim_low", lid(.002, -80, 80, .0100, -1), "#4a3628"), spl("lid", [(x, y+.013, z-.008, .016) for x, y, z, _ in lid(.000, -90, 90, .02, 1)], c, .014), spl("lid_low", [(x, y-.010, z-.012, .013) for x, y, z, _ in lid(.002, -84, 84, .02, -1)], c, .014)]), blend=.008))
    nose = grp("nose", [ball("pad", [0, 0, 0], [.170, .118, .125], N), ball("bridge", [0, .030, -.030], [.130, .075, .12], N, blend=.02), ball("nostril", [.040, .004, .052], [.040, .034, .05], "#080505", mode="sub", **m_), spl("slit", [(.050, .000, .050, .010), (.078, .010, .025, .010), (.090, .014, .000, .010)], "#080505", 0, mode="sub", **m_), box("cleft", [0, -.03, .065], [.010, .09, .04], "#080505", mode="sub")], at=[0, .005, .935])
    skin.append(nose); h.coat += [B.groove("philtrum", h.F, B.front, [(0, -.055), (0, -.10), (0, -.150)], [.010, .012, .010], K, .012)]
    h.coat += [ball(f"whisker{i}", R(h.F.hits([B.side()(z, y)])[0][0]), [.022]*3, B.shade(pale, .72), mode="sub", blend=.006, **m_) for i, (z, y) in enumerate(((.72, -.085), (.79, -.105), (.74, -.135)))]
    h.coat.append(grp("ear", [ball("root", [-.045, .165, -.01], [.16, .13, .25], ear), ball("flap", [0, .055, 0], [.105, .32, .30], ear, blend=.05, rotate=[0, 0, 6]), ball("tip", [.022, -.115, .030], [.080, .29, .205], ear, blend=.06, rotate=[-10, 0, 3]), ball("fold", [.075, .02, -.05], [.07, .30, .10], ear, mode="sub", blend=.03, rotate=[-8, 0, 6])], at=[.300, .010, .195], rotate=[-6, 14, 9], blend=.022, **m_))
    return h, skin

def dog_layers(about, coat, core, hd, skin, setting=("home", "garden")):
    """Flesh = the trunk, smaller, inside the coat."""
    flesh = inflate(core, -.016, "#a8443c"); Ls = B.finish([L("Meat", flesh, .6), L("Fur_golden", [grp("coat", coat)], .85), L("Skin_nose", skin, .35), L("Obsidian_eyes", hd["eyes"], .10)])
    return about, T("dog", ["puppy", "labrador", "retriever", "golden retriever", "doggy", "hound", "pup"], {"Meat": "meat", "Fur_golden": {"material": "fur", "hollow": True}, "Skin_nose": "skin", "Obsidian_eyes": "obsidian"}, setting=list(setting)), Ls

def stout(k, f=1.28):
    """Labradors stand on thick straight legs: the part below wrist and hock made stouter."""
    for x in k:
        if x["name"].endswith("_shank") and x["name"] != "hl_shank_": x["points"] = [[*p[:3], round(p[3]*f, 4)] for p in x["points"]]
        if x["name"].endswith("_forearm"): x["points"] = [[*p[:3], round(p[3]*(1+(f-1)*i/3), 4)] for i, p in enumerate(x["points"])]
    return k
def dog_paws(n, at, c, w=.082, turn=4, l=.105): return B.paw_(n, at, dict(w=w, l=l, h=.046, toes=4, claw=.005, turn=turn, horn="#3a2c26"), c)

def dog_b():
    """Standing, as in the picture."""
    C, PALE, EAR = "#e6c48c", "#ebcc98", "#d3a567"
    core = B.trunk([(.408, .205, .128), (.402, .07, .136), (.415, -.07, .122), (.430, -.19, .108), (.440, -.265, .088)], [(.505, .165, .052), (.488, .02, .050), (.486, -.13, .054), (.462, -.262, .058)], C, [(.352, .245, .088), (.332, .10, .088), (.352, -.04, .070), (.394, -.17, .052)], C, .045)
    legs, claws = [], []
    for n, sg, dz in (("fl", 1, .018), ("fr", -1, -.022)):
        a, b = B.foreleg(n, dict(top=(sg*.066, .515, .150), sho=(sg*.086, .385, .275), elb=(sg*.092, .290, .165), wri=(sg*.087, .150, .190+dz), foot=(sg*.088, 0, .208+dz)), .0375, C, paw=dict(w=.080, l=.100, h=.046, claw=.005, turn=4, horn="#3a2c26"), blend=.028); legs += stout(a) if n[0] == "f" or len(a) > 6 else a; claws += b
    for n, sg, dz in (("hl", 1, -.030), ("hr", -1, .026)):
        a, b = B.hindleg(n, dict(hip=(sg*.066, .470, -.190), but=(sg*.056, .425, -.310), sti=(sg*.098, .305, -.150+dz*.3), hock=(sg*.088, .160, -.330+dz), foot=(sg*.090, 0, -.292+dz)), .0400, C, paw=dict(w=.076, l=.096, h=.044, claw=.005, turn=4, horn="#3a2c26"), blend=.030); legs += stout(a) if n[0] == "f" or len(a) > 6 else a; claws += b
    neck = [spl("neck", [(0, .455, .185, .118), (0, .560, .275, .094), (.008, .665, .345, .080)], C, .05), spl("throat", [(0, .375, .285, .080), (0, .480, .345, .070), (.008, .590, .390, .056)], C, .045)]
    tail = [spl("tail", [(0, .455, -.300, .046), (0, .482, -.385, .042), (0, .545, -.462, .036), (0, .632, -.512, .026), (0, .690, -.522, .013)], C, .028)]
    h, sk = lab_head(C, EAR, PALE, True); hd = h.place((.006, .672, .335), (3, 13, 0), .262, .030); skin = [grp("Head", sk, at=[.006, .672, .335], rotate=[3, 13, 0], size=.262), *claws]
    coat = [*core, *legs, *neck, *hd["coat"], *tail]
    return dog_layers("Standing yellow labrador, the friendly family dog. Mass: deep chest and tucked belly, blended muscles over true joints: shoulder blade, elbow, wrist, thigh, stifle, hock; head with broad skull, clear stop, square muzzle, drop ears. Mirror: head. Cut: mouth, lips, nostrils, lids. Added: nose, tongue, claws, otter tail carried up. The legs stand a little apart, so left and right differ.", coat, core, hd, skin)

def dog_a():
    """Sitting."""
    C, PALE, EAR = "#d9a862", "#e0b26e", "#bd8a48"
    core = [spl("barrel", [(0, .165, -.175, .110), (0, .270, -.115, .120), (0, .370, -.040, .118), (0, .432, .030, .100)], C), spl("keel", [(0, .240, -.02, .100), (0, .345, .070, .098), (0, .425, .120, .078)], C, .05)]
    legs, claws = [], []
    for n, sg, dz in (("fl", 1, .008), ("fr", -1, -.006)):
        a, b = B.foreleg(n, dict(top=(sg*.062, .500, .015), sho=(sg*.084, .390, .125), elb=(sg*.092, .265, .050), wri=(sg*.080, .130, .092+dz), foot=(sg*.082, 0, .112+dz)), .0370, C, paw=dict(w=.080, l=.100, h=.046, claw=.005, turn=6, horn="#3a2c26"), blend=.028); legs += stout(a) if n[0] == "f" or len(a) > 6 else a; claws += b
    for sg in (1, -1):
        n = "hl" if sg > 0 else "hr"
        legs += [B.muscle(n+"_thigh", (sg*.070, .185, -.205), (sg*.142, .175, -.020), .112, .225, C, .035, long=1.34), B.muscle(n+"_knee", (sg*.130, .215, -.075), (sg*.146, .120, .005), .078, .110, C, .03, long=1.30),
                 spl(n+"_shank", [(sg*.146, .130, .000, .040), (sg*.142, .085, -.070, .032), (sg*.134, .052, -.135, .027)], C, .018), spl(n+"_foot", [(sg*.134, .048, -.150, .029), (sg*.146, .030, -.080, .027), (sg*.158, .030, -.010, .028)], C, .014)]
        a, b = dog_paws(n, (sg*.164, 0, .030), C, .080, 14, .100); legs += stout(a) if n[0] == "f" or len(a) > 6 else a; claws += b
    neck = [spl("neck", [(0, .440, .010, .098), (0, .540, .055, .076), (0, .635, .095, .072)], C, .05), spl("throat", [(0, .400, .120, .078), (0, .490, .125, .064), (0, .580, .145, .052)], C, .045)]
    tail = [spl("tail", [(0, .110, -.275, .046), (.040, .050, -.350, .042), (.130, .036, -.400, .036), (.225, .028, -.385, .027), (.280, .020, -.350, .014)], C, .028)]
    at, ro = (0, .645, .070), (3, -8, 5)
    h, sk = lab_head(C, EAR, PALE, False); hd = h.place(at, ro, .262, .030); skin = [grp("Head", sk, at=list(at), rotate=list(ro), size=.262), *claws]
    coat = [*core, *legs, *neck, *hd["coat"], *tail]
    return dog_layers("Golden labrador sitting and listening, its head a little tilted. Mass: trunk leaning back on folded haunches, deep chest over straight forelegs, blended muscles; head with broad skull, clear stop, square muzzle, drop ears. Mirror: head. Cut: lips, nostrils, lids. Added: nose, claws, thick tail lying round to one side.", coat, core, hd, skin)



# ================================================================ man: a painted figurine on a base
def dressed(P, q, c, r, g=0, name="leg", folds=(), cf=None, dx=0, **k):
    """A trouser leg or sleeve with folds [(u, azimuth from, to, thickness, slant)]; returns (tube, shapes)."""
    t = P.leg_tube(q, g, r) if name == "leg" else P.arm_tube(q, g, r, **k); out = [t.shape(name+q, c, .03)]
    for i, (u, a0, a1, w, sl) in enumerate(folds): out.append(t.ring(f"{name}_fold{q}{i}", u, w, cf or c, a0, a1, lift=-w*.62, slant=sl, m=5, fade=True, blend=w*1.1))
    return t, out
def torso_part(P, c, g, names): return [x for x in P.torso(c, g) if x["name"].startswith(tuple(names))]
def button(F, az, y, c, r=.0085, lift=.001):
    at, ro = F.frame(az, y, lift); return grp("button", [cyl("disc", [0, 0, 0], r, .008, c, axis="z", round=.4), cyl("dish", [0, 0, .005], r*.62, .004, c, axis="z", mode="sub")], at=at, rotate=ro)
def patch_on(n, F, az, y, w, h, c, d=.022, lift=-.006, rnd=.25, flap=None, line=None):
    """A sewn pocket lying on the cloth, with a flap and a stitched line."""
    at, ro = F.frame(az, y, lift); k = [box("pocket", [0, 0, 0], [w, h, d], c, round=rnd)]
    if line: k.append(box("stitch", [0, -.0, 0], [w-.014, h-.014, 1], line, mode="seam", blend=.0022, round=.1))
    if flap: k.append(box("flap", [0, h/2-flap/2+.006, .005], [w+.010, flap, d], c, round=rnd))
    return grp(n, k, at=at, rotate=ro)
def shoes(P, c, sole, lace, cap=None):
    up, so = [], []
    for q in "LR":
        a, b = P.shoe(q, c, sole, wide=1.04); m = 1 if q == "L" else -1
        a[0]["children"] += [grp("throat", [box("line", [m*.001, .1, .075], [.044, .3, .085], B.shade(c, .6), round=.3)], mode="seam", blend=.004), *([box("cap", [0, .05, .245], [.3, .3, .14], B.shade(c, .6), mode="seam", blend=.004)] if cap else []), ball("opening", [0, .118, -.012], [.070, .03, .085], B.shade(c, .45), mode="sub")]
        a[0]["children"] += [rod(f"lace{i}", (-.020, .101-.0135*i-.002*i*i, .040+.019*i), (.022, .101-.0135*i-.002*i*i, .043+.019*i), .0050, lace, round=1) for i in range(4)]
        up += a; so += b
    return up, so
def stand(n, r, h, c, c2, square=False):
    if square: return grp(n, [box("slab", [0, h/2, .02], [2*r, h, 2*r*.86], c, round=0, bevel=.35), box("step", [0, h*.55, .02], [2*r, .004, 2*r], c2, mode="seam", blend=.006), hs("top_edge", (r, h, 0), (1, 1, 0), c, -.010), hs("top_edge2", (-r, h, 0), (-1, 1, 0), c, -.010), hs("top_edge3", (0, h, .02+r*.86), (0, 1, 1), c, -.010), hs("top_edge4", (0, h, .02-r*.86), (0, 1, -1), c, -.010)])
    return grp(n, [lathe("disc", [0, h/2, .02], [[r*.985, -h/2], [r, -h*.32], [r, h*.12], [r*.965, h*.34], [r*.955, h*.5]], c), cyl("line", [0, h*.30, .02], r*2, h*.9, c2, mode="seam", blend=.006)])
def figure(about, base_h, skin, hair, layers, setting=("home",)):
    up = lambda k, n: [grp(n, k, at=[0, base_h, 0])]
    Ls = [L("Ceramic", [skin[0], *up(skin[1], "Skin")], .25), L("Ceramic_hair", up(hair, "Hair"), .25)]+[L(n, up(k, n.split("_")[1]), .25) for n, k in layers]
    t = T("figurine", ["man", "guy", "person", "dad", "man figure"], {l["name"]: {"material": "ceramic", "finish": ["painted"]} for l in Ls}, setting=list(setting), depicts="man"); return about, t, Ls
def collar(P, body, c, cd, w=.012, gap=.030, tip=.105, top=.418, rx=.112):
    """Fold-down collar: the cloth and the neck themselves, thicker, cut to the outline of two leaves with points."""
    o, M = P.on("chest", (0, 0, 0)), P.chest_[1]; k = P.k; cd = cd or c
    return grp("Collar", [*bigger([x for x in body if x["name"] == "Chest"], w, c), {**P.neck(c, .017)[0], "blend": .035},
        put("outline", M, o, [S("cylinder", "ring", [0, .36*k, -.022], [2*rx, .5, .215], c), box("point", [tip*.62, .30*k, tip*.62], [.074, .4, .100], c, rotate=[0, 24, 0], mirror="x")], mode="intersect"),
        put("cuts", M, o, [box("notch", [0, .28*k, .155], [.1, .5, .1], cd, rotate=[0, 45, 0]), box("slot", [0, .28*k, .12], [gap, .5, .16], cd), hs("top", (0, (top+.012)*k, -.03), (0, -1, -.10), cd, w=.5, mode="add")], mode="sub"),
        {**bigger(P.neck(cd, .008), 0, cd)[0], "mode": "sub"}])
def swept(c, F, x0, rows, z0=.30, z1=-.20, r=.050, a0=104, sink=.35, **k):
    """Hair combed over from a parting at x0 to the other side: fat strands half sunk in the cap."""
    out = []
    for i in range(rows):
        z = z0+(z1-z0)*i/(rows-1); pts = []
        for j, a in enumerate(np.radians(np.linspace(a0, 20 if i else 38, 6))):
            d = unit(V(math.cos(a), math.sin(a), .10-.05*j)); q, n = F.hits([V(0, .62, z*.8)+d*1.4], [-d]); pts.append((*(q[0]-n[0]*r*sink), r*(.55, .95, 1, 1, .85, .40)[j]))
        out.append(spl(f"strand{i}", pts, c if i % 2 else B.shade(c, 1.12), .008, **k))
    return out
def head_ring(P, n, at, r, h, c, tilt=16, w=.010, cone=0):
    """Neckband lying round the root of the neck."""
    o = P.on("chest", at); return put(n, P.chest_[1] @ rot((tilt, 0, 0)), o, [lathe("o", [0, 0, 0], [[r+cone, -h/2], [r+cone*.35, 0], [r, h/2]], c), lathe("i", [0, 0, 0], [[r-w+cone, -h/2-.01], [r-w+cone*.35, 0], [r-w, h/2+.01]], c, mode="sub")])

def man_a():
    """Open denim-blue jacket over a pale T-shirt, jeans, brown shoes; standing at ease."""
    SK, JK, JD, TEE, JE, JED, SH, HAIR, BASE = "#d9a27c", "#3d6ea5", "#2c5384", "#d9cfb6", "#3f5878", "#2d4160", "#8a4f2c", "#3b2a20", "#a88f72"
    P = Person(1.70, "m", 1.02, head_size=1.05, pelvis=dict(at=(-.012, 0), drop=.006, rot=(0, 3, -2)), chest=(-1, 2, 2), head=(1, 7, 1),
               feet=dict(L=dict(at=(.120, .030), yaw=17), R=dict(at=(-.105, -.012), yaw=-11)), knees=dict(L=(.25, 0, 1), R=(-.1, 0, 1)),
               hands=dict(L=dict(at=(.292, .800, .050), fwd=(.02, -1, .14), palm=(-1, 0, -.25), pose="rest"), R=dict(at=(-.300, .795, .035), fwd=(-.02, -1, .16), palm=(1, 0, -.25), pose="rest")), elbows=dict(L=(.5, -.1, -1), R=(-.5, -.1, -1)))
    P.report(); k = P.k
    skin = P.face(SK, eye="#4a3018", lip="#c98a6a", lips=.60, smile=1.5, eye_h=1.0, nose=.92, cheeks=1.05, jaw=1.02)+P.neck(SK)+P.hand("L", SK)+P.hand("R", SK)
    tee = torso_part(P, TEE, .010, ("Chest", "Waist", "Pelvis")); T_ = Coat(tee, (0, 0))
    tee += [T_.fold("fold1", [(-6, 1.02), (4, 1.00), (12, .985)], .012, TEE), T_.fold("fold2", [(10, 1.075), (0, 1.06), (-10, 1.055)], .011, TEE), hs("tail", (0, .905, 0), (0, -1, 0), TEE), head_ring(P, "neckband", (0, .372, .010), .071, .020, TEE, 20)]
    # jacket
    body = torso_part(P, JK, .030, ("Chest", "Waist", "Pelvis")); arms, bands = [], []
    f = [(.40, 95, 265, .013, .05), (.475, 105, 255, .015, -.04), (.545, 95, 260, .012, .05), (.20, 60, 230, .013, .10), (.80, 40, 200, .011, .03)]
    for q in "LR":
        t, a = dressed(P, q, JK, [x*k for x in (.067, .069, .060, .056, .050)], 0, "arm", f, JK); arms += a
        arms += [t.band("cuff"+q, .955, .050, .0045, JK, round=.25), t.ring("cuff_seam"+q, .905, .0100, JD, m=9, lift=.0075, mode="sub"), ]
        at, n = t.on(.955, 200 if q == "L" else 160, .004); arms.append(put("cuff_button", basis((0, 1, 0), n), at, [cyl("b", [0, 0, 0], .0075, .008, "#c9a45c", axis="z", round=.4)]))
    raw = body+[x for x in arms if x["name"].startswith("arm")]; J = Coat(body, (0, 0)); hem = .865
    front = [spl("open_edge", [(.030, .80, .16, .012), (.030, .80, .16, .012)], JD)][:0]
    cut = grp("opening", [box("gap", [0, 1.10, .20], [.085, .80, .40], JD), box("skirt", [.030, .90, .20], [.060, .26, .40], JD, rotate=[0, 0, 9], mirror="x"), ball("neck_hole", R(P.on("chest", (0, .42, .015))), [.150, .13, .150], JD)], mode="sub")
    seams = [box("yoke", R(P.on("chest", (0, .238, 0))), [.60, .002, .5], JD, mode="seam", blend=.0035), grp("dart", [box("side_line", [.100, 1.04, 0], [.002, .32, 1], JD, rotate=[0, 0, 3], mirror="x")], mode="seam", blend=.0030)]
    jacket = [*body, *[x for x in arms if x["name"].startswith("arm")], J.fold("waist_fold1", [(45, 1.02), (62, 1.00), (80, 1.005)], .013, JK), J.fold("waist_fold2", [(-48, 1.035), (-66, 1.01), (-84, 1.02)], .013, JK), J.fold("back_fold", [(150, 1.05), (180, 1.03), (208, 1.055)], .014, JK),
              hs("hem", (0, hem, 0), (0, -1, 0), JD), grp("waistband", [*bigger(body, .006, JK), box("slab", [0, hem+.028, 0], [1, .050, 1], JK, mode="intersect", round=.1)]), *seams, cut,
              *[patch_on("pocket_l" if a > 0 else "pocket_r", J, a, 1.205, .098, .108, JK, .020, -.005, .25, .040, JD) for a in (38, -38)], *[patch_on("welt", J, a, .985, .016, .120, JD, .016, -.004, .4) for a in (58, -58)], *[x for x in arms if not x["name"].startswith("arm")]]
    col = collar(P, body, JK, JD, .014, .085, .118, .405, .118)
    jacket += [col, *[button(J, 17+(1.24-y)*-6, y, "#c9a45c", .0088, .002) for y in (1.215, 1.125, 1.035)]]
    # jeans
    legs = torso_part(P, JE, .016, ("Pelvis", "Waist")); lk = []
    fl = [(.40, 100, 260, .012, .03), (.47, 110, 250, .013, -.03), (.53, -60, 70, .011, .03), (.86, -80, 90, .013, .02), (.915, 60, 250, .012, -.02), (.10, -70, 60, .013, .05)]
    for q in "LR":
        t, a = dressed(P, q, JE, [x*k for x in (.100, .092, .074, .070, .066)], .002, "leg", fl); lk += a; lk += [t.band("hem"+q, .965, .034, .0035, JE, round=.3), t.ring("hem_line"+q, .935, .0100, JED, m=9, lift=.0078, mode="sub")]
        side_ = 90 if q == "L" else 270
        lk.append(spl("side_seam"+q, [[*t.on(u, side_, .0078)[0], .0100] for u in np.linspace(.12, .93, 7)], JED, 0, mode="sub"))
    G = Coat(legs, (0, 0)); top = .955
    jeans = [*legs, *lk, hs("waist", (0, top+.028, 0), (0, 1, 0), JE), *[patch_on("seat_pocket", G, a, .885, .100, .105, JE, .018, -.005, .2, None, JED) for a in (146, -146)], G.lay("fly", [(2, .935), (3, .90), (1, .865)], .0100, JED, .0075, mode="sub")]
    belt = P.belt(torso_part(P, SH, .016, ("Pelvis", "Waist")), "#5c3823", -.010, .036, .006); bz = G.frame(0, .930, .014)
    buckle = grp("buckle", [box("o", [0, 0, 0], [.046, .040, .010], "#c8ccd0", round=.3), box("i", [0, 0, 0], [.028, .022, .05], "#5c3823", mode="sub")], at=bz[0], rotate=bz[1])
    up, so = shoes(P, SH, "#3a2a20", "#4f2c18", True)
    cap = hair_cap(HAIR, HAIR, grow=.026, line=.795, temple=.34, back=.13, part=None, strands=0)
    hair = [P.brows(HAIR, 1.0, -.5), P.headgrp("Hair", [*cap, *swept(HAIR, SDF(cap), -.13, 6, r=.058), box("sideburn", [.292, .50, .035], [.055, .20, .075], HAIR, round=.5, blend=.01, mirror="x")])]
    return figure("Painted figurine of a man standing at ease on a round base: open blue jacket over a pale T-shirt, jeans, brown shoes. Mass: posed body (people.py), every garment the same body a little larger. Cut: the jacket's opening, hems, stitched seams. Added: collar, pockets, cuffs, buttons, belt, folds at elbow, knee and ankle, laces, short swept hair. Not mirrored: the weight is on one leg.",
                  .050, (stand("Base", .27, .050, BASE, "#7d684f"), skin+up+so), hair, [("Ceramic_tee", tee), ("Ceramic_shirt", jacket), ("Ceramic_trousers", jeans+[belt, buckle])])

def man_b():
    """Waving; rolled shirt sleeves, chinos, short beard."""
    SK, SHT, SHD, CH, CHD, SN, HAIR, BASE, BELT = "#a9714a", "#4f9a86", "#377263", "#c4a273", "#957648", "#ece8df", "#241a16", "#6f7f8c", "#553524"
    P = Person(1.70, "m", 1.03, head_size=1.05, pelvis=dict(at=(.022, 0), drop=.010, rot=(0, -4, 4)), chest=(-1, -5, -4), head=(-1, -10, -4),
               feet=dict(R=dict(at=(-.135, .055), yaw=-24), L=dict(at=(.095, -.012), yaw=9)), knees=dict(R=(-.35, 0, 1), L=(.1, 0, 1)),
               hands=dict(R=dict(at=(-.440, 1.440, .120), fwd=(-.10, 1, .06), palm=(.10, -.05, 1), pose="open"), L=dict(at=(.315, .800, .060), fwd=(.02, -1, .16), palm=(-1, 0, -.25), pose="rest")), elbows=dict(R=(-.7, -1, -.1), L=(.5, -.1, -1)))
    P.report(); k = P.k
    skin = P.face(SK, eye="#2f1c10", lip="#99603f", lips=.62, smile=1.5, eye_h=1.0, nose=.95, nose_w=1.12, cheeks=1.08, jaw=1.03)+P.neck(SK)+torso_part(P, SK, .004, ("Chest",))
    skin += P.hand("R", SK)+P.arm("R", SK)+P.arm("L", SK)+P.hand("L", SK)
    body = torso_part(P, SHT, .022, ("Chest", "Waist", "Pelvis")); arms = []; hem = .835
    f = [(.17, 40, 220, .013, .10), (.34, 90, 260, .014, .05), (.43, 100, 255, .013, -.04)]
    for q in "LR":
        full = P.arm_tube(q, 0, [x*k for x in (.064, .067, .060, .056, .050)]); t = Tube([full.at(u) for u in (0, .16, .32, .46, .56)], full.ref); arms.append(t.shape("arm"+q, SHT, .03))
        for i, (u, a0, a1, w, sl) in enumerate(f): arms.append(t.ring(f"arm_fold{q}{i}", u/.56, w, SHT, a0, a1, lift=-w*.62, slant=sl, m=5, fade=True, blend=w*1.1))
        arms += [t.band("roll"+q, .95, .052, .0050, SHT, round=.45), t.band("roll2"+q, .985, .026, .0080, SHT, round=.6)]
    J = Coat(body, (0, 0)); bare = [x for x in arms if x["name"].startswith("arm")]; rest_ = [x for x in arms if not x["name"].startswith("arm")]
    shirt = [*body, *bare, J.fold("fold1", [(28, 1.00), (48, .985), (70, .995)], .013, SHT), J.fold("fold2", [(-30, 1.03), (-52, 1.005), (-75, 1.02)], .014, SHT), J.fold("fold3", [(-62, 1.10), (-40, 1.085), (-20, 1.10)], .011, SHT), J.fold("back_fold", [(150, 1.05), (180, 1.03), (208, 1.055)], .014, SHT),
             hs("hem", (0, hem, 0), (0, -1, 0), SHD), box("side_vent", [.21, hem-.01, 0], [.14, .085, .085], SHD, rotate=[45, 0, 0], mode="sub", mirror="x"), J.lay("placket_l", [(-6, y) for y in np.linspace(.86, 1.27, 6)], .0100, SHD, .0074, mode="sub"), J.lay("placket_r", [(7, y) for y in np.linspace(.86, 1.27, 6)], .0100, SHD, .0074, mode="sub"),
             box("yoke", R(P.on("chest", (0, .270, 0))), [.60, .002, .5], SHD, mode="seam", blend=.0035), grp("neck", [ball("neck_hole", R(P.on("chest", (0, .432, .020))), [.130, .13, .130], SHD), box("v", R(P.on("chest", (0, .362, .10))), [.066, .066, .16], SHD, rotate=[0, 0, 45])], mode="sub"), patch_on("chest_pocket", J, 37, 1.185, .090, .100, SHT, .020, -.006, .22, None, SHD), *rest_,
             *[button(J, 0, y, "#efe9dc", .0078, .001) for y in (1.225, 1.155, 1.085, 1.015, .945, .878)]]
    col = collar(P, body, SHT, SHD, .011, .020, .100, .415, .104)
    shirt.append(col)
    legs = torso_part(P, CH, .012, ("Pelvis", "Waist")); lk = []
    fl = [(.41, 100, 260, .012, .03), (.48, 110, 250, .012, -.03), (.885, -80, 90, .012, .02), (.11, -70, 60, .012, .05)]
    for q in "LR":
        t, a = dressed(P, q, CH, [x*k for x in (.098, .088, .069, .064, .058)], .002, "leg", fl); lk += a; lk += [t.band("turnup"+q, .945, .040, .0060, CH, round=.25)]
        lk += [spl("side_seam"+q, [[*t.on(u, 90 if q == "L" else 270, .0078)[0], .0100] for u in np.linspace(.12, .90, 7)], CHD, 0, mode="sub")]
    G = Coat(legs+[x for x in lk if x["name"] == "legL"], (0, 0))
    pocket = [spl("pocket_edge"+str(m), [G.at(a*m, y, .004)[0][0].tolist()+[.0100] for a, y in ((40, .825), (62, .800), (84, .775))], CHD, 0, mode="sub") for m in (1, -1)][:0]
    chinos = [*legs, *lk, *pocket, hs("waist", (0, .985, 0), (0, 1, 0), CH)]
    up, so = shoes(P, SN, "#c9583c", "#ffffff")
    zf = P.zf; bd = lambda x, y, d=.0: float(zf(x, y))+d
    cap = hair_cap(HAIR, HAIR, grow=.022, line=.800, temple=.36, back=.12, part=None, strands=0)
    hair = [P.brows(HAIR, 1.05, -.5), P.headgrp("Hair", [*cap, *swept("#2c211c", SDF(cap), 0, 6, .28, -.28, .040, 88, .45, mirror="x"), box("sideburn", [.294, .44, .040], [.050, .30, .080], HAIR, round=.5, blend=.01, mirror="x")]),
            P.headgrp("Beard", [spl("jaw", [(.285, .34, .045, .030), (.262, .20, .120, .040), (.190, .085, .225, .044), (.080, .035, .300, .046), (0, .030, .325, .046)], HAIR, 0, mirror="x"), spl("moustache", [(0, .284, bd(0, .284, .004), .020), (.050, .280, bd(.05, .28, .003), .025), (.105, .268, bd(.105, .268, .002), .022), (.150, .262, bd(.15, .262, .0), .012)], HAIR, .014, mirror="x"), ball("chin_beard", [0, .062, .305], [.230, .150, .120], HAIR, blend=.04)])]
    return figure("Painted figurine of a friendly man waving, on a square base: green shirt with rolled sleeves, sand chinos with turn-ups, white shoes, short beard. Mass: posed body (people.py), every garment the same body a little larger. Cut: neck, hems with side vents, placket, seams. Added: collar, buttons, pocket, sleeve rolls, folds, laces. Not mirrored: the pose is not.",
                  .050, (stand("Base", .27, .050, BASE, "#4d5a65", True), skin+up+so), hair, [("Ceramic_shirt", shirt), ("Ceramic_trousers", chinos)])



# ================================================================ toy blaster: drawn in centimetres, side view (z, y), nozzle to +z
def moulded(n, pts, w, c, r=.5, rim=.35, x=0, sub=(), **k):
    """A plastic half-shell body: convex outline [(z, y)] pulled out to width w, corners rounded by r and the rim by `rim`."""
    P = np.array(pts, float); o = P.mean(0); lo, hi = P.min(0), P.max(0); kids = [box("block", [0, (lo[1]+hi[1])/2, (lo[0]+hi[0])/2], [w+2, hi[1]-lo[1]+.2, hi[0]-lo[0]+.2], c)]
    for i, p in enumerate(P):
        q = P[(i+1) % len(P)]; d = q-p; m = V(0, d[0], -d[1]); m = -m if m@V(0, *(o-p)[::-1]) > 0 else m; kids.append(hs(f"edge{i}", (0, p[1], p[0]), m, c, 0, r if i else 0, w=70))
    kids.append(box("sides", [0, o[1], o[0]], [w, 80, 80], c, mode="intersect", blend=rim)); return grp(n, [*kids, *sub], at=[x, 0, 0], **k)
def cutter(g, blend=0): return {**g, "mode": "sub", "blend": blend}
def zcyl(n, y, z, r, l, c, **k): return cyl(n, [k.pop("x", 0), y, z], r, l, c, axis="z", **k)
def screw(z, y, x, c="#c4c8cc", r=.42): return grp("screw", [cyl("head", [x-.02, y, z], r, .22, c, axis="x", round=.4), box("slot", [x+.10, y, z], [.14, r*1.4, .13], "#5b6066", mode="sub"), box("slot2", [x+.10, y, z], [.14, .13, r*1.4], "#5b6066", mode="sub")])
def well(z, y, x, c, r=.62): return cyl("well", [x, y, z], r, .5, c, axis="x", mode="sub")
def zlathe(n, y, prof, c, **k):
    """Turned along z: prof [(radius, z)]."""
    m = (prof[0][1]+prof[-1][1])/2; return lathe(n, [0, y, m], [[a, b-m] for a, b in prof], c, rotate=[90, 0, 0], **k)
def toy(about, plastic, trigger, pump, pivot, shift, aka=()):
    g = lambda n, k: [grp(n, k, at=R([0, 0, shift*.01]), size=.01)]
    Ls = [L("Plastic", g("Body", plastic), .3), L("Plastic_trigger", g("Trigger", trigger), .3), L("Plastic_pump", g("Pump", pump), .3)]
    t = T("toy_blaster", ["water pistol", "gun", "pistol", "blaster", "squirt gun", "water gun", *aka], {l["name"]: "plastic" for l in Ls}, "held", setting=["garden"], parts={"trigger": {"layers": ["Plastic_trigger"], "joint": "hinge", "pivot": R([0, pivot[1]*.01, (pivot[0]+shift)*.01]), "axis": [1, 0, 0]}, "pump": {"layers": ["Plastic_pump"], "joint": "slide", "pivot": R([0, .108, .10]), "axis": [0, 0, 1]}})
    t["layers"]["Plastic"] = {"material": "plastic", "hollow": True}; return about, t, Ls

def toy_a():
    G, GD, BL, BD, O, OD, K = "#5cc53a", "#3f9a28", "#2668d8", "#1b4da8", "#f2662b", "#c44a18", "#20242a"
    Y = 16.0; m = dict(mirror="x")
    grip = [moulded("grip", [(-9.8, 10.4), (-3.5, 10.4), (-6.5, 1.0), (-12.6, 1.0)], 3.3, G, .5, .7), moulded("butt", [(-13.3, 1.7), (-6.0, 1.7), (-6.3, 0), (-12.9, 0)], 3.8, G, .4, .5),
            grp("finger_grooves", [cyl("groove", [0, 0, 0], .95, 6, GD, axis="x", round=.2)], at=[0, 5.0, -4.60], rotate=[17.7, 0, 0], repeat=lin(1, 4, 1, 0, 1.75, 0), mode="sub", blend=.35)]
    pad = [grp("pad", [moulded("pad", [(-11.05, 8.6), (-8.9, 8.6), (-11.35, 1.9), (-13.35, 1.9)], 2.5, BL, .5, .4), grp("ribs", [box("rib", [0, 0, 0], [5, .22, 5], BD)], at=[0, 5.2, -11], rotate=[17.7, 0, 0], repeat=lin(1, 8, 1, 0, .78, 0), mode="seam", blend=.13)])]
    guard = [moulded("guard", [(-5.6, 10), (5.6, 10), (2.7, 4.7), (-6.9, 4.7)], 1.9, G, .7, .35, sub=[cutter(moulded("hole", [(-4.1, 9.4), (3.9, 9.4), (1.95, 5.75), (-5.4, 5.75)], 9, G, .6, 0), .15)])]
    chassis = [moulded("chassis", [(-10.8, 10.3), (-10.0, 12.9), (11.4, 12.9), (12.4, 11.9), (12.4, 9.9), (11.4, 9.0), (-9.6, 9.0)], 3.9, G, .5, .45), moulded("strut", [(1.0, 9.6), (4.6, 9.6), (11.6, 16.0), (7.4, 16.0)], 4.6, G, .4, .4),
               moulded("recess", [(-8.3, 10.0), (-8.0, 11.9), (1.2, 11.9), (-.4, 10.0)], 9, GD, .3, 0, sub=[box("core", [0, 11, -3], [3.45, 9, 30], GD, mode="sub")], mode="sub"), box("ribs", [1.80, 10.95, -3.9], [.36, 1.25, .5], G, round=.3, repeat=lin(1, 1, 5, 0, 0, 1.45), mirror="x") if 0 else grp("ribs", [box("rib", [1.78, 10.95, 0], [.36, 1.9, .5], G, round=.3, mirror="x")], at=[0, 0, -4.2], repeat=lin(1, 1, 5, 0, 0, 1.5)),
               grp("plug", [zcyl("collar", 11.0, -11.2, 1.05, 1.5, G, round=.2), zcyl("end", 11.0, -12.2, .75, 1.0, K, round=.3)])]
    upper = [moulded("housing", [(1.2, 12.8), (.4, 14.0), (.4, 18.0), (1.4, 19.3), (11.9, 19.3), (13.0, 18.2), (13.0, 12.8)], 5.2, G, .5, .6), moulded("sight", [(8.7, 19), (9.6, 20.6), (12.0, 20.6), (12.6, 19)], 2.2, G, .3, .3), box("sight_notch", [0, 20.7, 10.8], [.7, 1.0, 5], GD, mode="sub"),
             moulded("vent_bed", [(1.6, 16.0), (2.9, 17.6), (10.4, 17.6), (11.7, 16.0), (10.4, 14.4), (2.9, 14.4)], 9, GD, .2, 0, sub=[box("core", [0, 16, 6], [4.5, 9, 30], GD, mode="sub")], mode="sub"),
             moulded("shoulder_step", [(.2, 13.6), (.2, 18.4), (1.9, 18.4), (1.9, 13.6)], 5.7, G, .3, .3)]
    vent = [grp("vent", [moulded("panel", [(2.0, 16.0), (3.1, 17.3), (10.2, 17.3), (11.3, 16.0), (10.2, 14.7), (3.1, 14.7)], 5.5, O, .2, .25), grp("slots", [box("slot", [0, 16.0, 0], [9, 1.7, .55], OD, round=0)], at=[0, 0, 6.65], repeat=lin(1, 1, 6, 0, 0, 1.12), mode="sub"), box("core", [0, 16, 6], [4.9, 9, 30], OD, mode="add") if 0 else box("backing", [0, 16.0, 6.6], [4.8, 2.3, 7.4], OD)])]
    handle = [moulded("handle", [(-6.8, 18.6), (-2.9, 23.6), (5.0, 23.6), (9.0, 18.6)], 2.2, G, .8, .45, sub=[cutter(moulded("hole", [(-4.4, 18.9), (-2.1, 22.2), (4.2, 22.2), (6.8, 18.9)], 9, G, .5, 0), .2)])]
    band = [grp("band", [zcyl("ring", Y, -6.6, 4.05, 2.4, G, round=.15), zcyl("seam_a", Y, -6.6, 5, .9, GD, mode="seam", blend=.14), box("foot", [0, 13.0, -6.6], [3.3, 2.6, 2.4], G, round=.2), box("lug", [0, 19.8, -6.6], [2.2, 1.5, 2.4], G, round=.25)])]
    tank = [zlathe("tank", Y, [(0, -17.3), (1.6, -16.8), (2.75, -15.6), (3.45, -13.6), (3.6, -11.5), (3.6, -3.5), (3.45, -2.0), (2.8, -.7), (2.1, .3), (2.0, 1.2)], BL), zcyl("weld", Y, -11.0, 6, 5.6, BD, mode="seam", blend=.13), zcyl("rib", Y, -1.05, 3.05, .5, BL, round=.4),
            cyl("filler", [0, 19.55, -12.2], 1.75, .9, BL, round=.15), cyl("cap", [0, 20.35, -12.2], 2.0, 1.2, O, round=.25), box("knurl", [0, 20.35, -12.2], [.28, 2, .35], OD, mode="sub", repeat=rad(16, 2.02)), cyl("cap_top", [0, 20.95, -12.2], 1.35, .3, O, round=.3)]
    nozzle = [zcyl("base", 16.2, 13.9, 2.45, 2.2, O, round=.12), box("flats", [0, 16.2, 14.0], [.5, .5, 1.3], OD, mode="sub", repeat=rad(12, 2.5, "z")), zcyl("barrel", 16.2, 15.9, 1.75, 2.8, O, round=.10), zcyl("groove", 16.2, 15.6, 5, .5, OD, mode="seam", blend=.14), zcyl("lip", 16.2, 17.1, 1.95, .7, O, round=.35), zcyl("bore", 16.2, 17.2, .95, 1.6, K, mode="sub", round=.2), zcyl("jet", 16.2, 16.8, .42, .9, "#f7d23c", round=.3), zcyl("hole", 16.2, 17.2, .17, 1, K, mode="sub")]
    pts = [(-8.9, 9.95), (3.2, 12.35), (10.9, 11.0)]; up = [(1.05, 18.2), (12.3, 18.4), (12.3, 13.5)]
    scr = [*[well(z, y, 1.95, GD) for z, y in pts], *[well(z, y, 2.6, GD) for z, y in up[1:]]]; heads = [*[screw(z, y, 1.74) for z, y in pts], *[screw(z, y, 2.39) for z, y in up[1:]]]
    green = grp("Green", [*chassis, *guard, grp("Grip", grip), *upper, *handle, *band, grp("wells", scr, mirror="x", mode="sub"), box("mould_line", [5, 12, 0], [10, 60, 60], GD, mode="seam", blend=.07)])
    plastic = [green, *pad, *vent, grp("Tank", tank), grp("Nozzle", nozzle), grp("Screws", heads, mirror="x"), zcyl("pump_rod", 10.9, 13.0, .95, 3.0, "#d6dade")]
    trig = [grp("trigger", [cyl("o", [0, 7.0, 1.55], 3.0, 1.25, O, axis="x", round=.25), cyl("i", [0, 6.9, 2.75], 2.95, 5, O, axis="x", mode="sub", blend=.15), box("clip", [0, 7.55, -1.1], [5, 3.5, 3.0], O, mode="intersect", blend=.2), box("ribs", [0, 7.3, 0], [.12, 9, 9], OD, mode="seam", blend=.09)]), box("root", [0, 9.2, -.55], [1.2, 1.3, 1.7], O, round=.2)]
    pump = [grp("pump", [zcyl("sleeve", 10.9, 15.2, 1.85, 4.8, BL, round=.15), grp("grooves", [grp("g", [zcyl("o", 10.9, 0, 3, .42, BD), zcyl("i", 10.9, 0, 1.5, 1, BD, mode="sub")], repeat=lin(1, 1, 5, 0, 0, .85), at=[0, 0, 15.2])], mode="sub"), zcyl("end", 10.9, 17.4, 1.55, .5, BL, round=.4), zcyl("dimple", 10.9, 17.7, .9, .5, BD, mode="sub", round=.3)])]
    return toy("Water blaster of bold plastic volumes. Mass: outlines pulled out to thickness with rounded rims (chassis, housing, grip, guard, carrying handle), a turned tank in a strap, turned nozzle and pump. Cut: handle and guard openings, vent bed, finger grooves, screw wells, bore. Seams: mould line, tank welds. Repeats: vent slots, ribs, pump rings, knurling. Mirror: screws.",
               plastic, trig, pump, (-.6, 9.3), -.1, ("soaker",))

def toy_b():
    """Rounded space-age squirter with a ball tank and a plunger at the back."""
    Y_, YD, R_, RD, T_, TD, W, K = "#f6c22d", "#cf9a12", "#ea4b3a", "#b8301f", "#2bb3b0", "#1b8583", "#f4f1e8", "#22262b"
    y = 12.2
    body = [zlathe("shell", y, [(1.9, -9.6), (2.9, -9.0), (3.55, -7.0), (3.75, -4.2), (3.5, -1.0), (2.95, 2.2), (2.3, 5.0), (1.75, 7.6), (1.55, 9.4)], Y_), zcyl("belt_a", y, -4.4, 9, 3.6, YD, mode="seam", blend=.14),
            grp("cheek", [ball("dish", [3.65, y, -4.4], [1.5, 2.5, 2.5], YD)], mode="sub", mirror="x")]
    fins = [grp("fins", [zcyl("fin1", y, 3.2, 3.55, .75, R_, round=.5), zcyl("fin2", y, 5.2, 3.05, .75, R_, round=.5), zcyl("fin3", y, 7.2, 2.55, .75, R_, round=.5)]), zcyl("collar", y, 9.5, 2.05, 1.2, R_, round=.3), zlathe("bell", y, [(1.35, 9.8), (1.45, 10.8), (1.85, 12.2), (2.35, 13.3), (2.45, 13.8)], R_),
            zlathe("bell_in", y, [(.9, 11.6), (1.35, 12.6), (1.95, 13.5), (2.1, 14.1)], RD, mode="sub"), ball("tip", [0, y, 12.3], [1.5, 1.5, 2.4], W), zcyl("hole", y, 13.4, .22, 1.2, K, mode="sub")]
    grip = [moulded("grip", [(-8.8, 10.5), (-3.6, 10.8), (-5.3, 5.6), (-6.9, .9), (-11.9, .9), (-10.6, 5.2)], 3.5, Y_, .9, 1.0), moulded("heel", [(-12.6, 1.5), (-6.2, 1.5), (-6.5, 0), (-12.3, 0)], 4.0, R_, .45, .5),
            grp("side_grip", [moulded("panel", [(-8.5, 8.3), (-5.6, 8.3), (-8.0, 2.6), (-10.9, 2.6)], 3.95, R_, .7, .3), grp("lines", [box("line", [0, 0, 0], [6, .2, 9], RD)], at=[0, 5.4, -8.2], rotate=[20, 0, 0], repeat=lin(1, 6, 1, 0, .9, 0), mode="seam", blend=.14), box("inside", [0, 5, -8], [3.0, 12, 12], RD, mode="sub")])]
    guard = [grp("guard", [cyl("o", [0, 8.35, -1.75], 3.35, 1.7, Y_, axis="x", round=.4), cyl("i", [0, 8.35, -1.75], 2.45, 5, Y_, axis="x", mode="sub", blend=.15)])]
    tank = [cyl("neck", [0, 16.0, -4.4], 1.9, 1.6, W, round=.15), grp("ball", [ball("ball", [0, 19.1, -4.4], [6.8, 6.4, 6.8], T_), cyl("equator", [0, 19.1, -4.4], 5, 1.1, TD, mode="seam", blend=.15), grp("ribs", [ball("rib", [0, 0, 0], [5.6, 6.65, .55], T_)], at=[0, 19.1, -4.4], repeat=rad(4, 0)) if 0 else cyl("pole", [0, 21.8, -4.4], 1.7, 1.2, T_, round=.2)]),
            grp("cap", [cyl("cap", [0, 22.6, -4.4], 1.75, 1.0, R_, round=.25), box("knurl", [0, 22.6, -4.4], [.3, 2, .32], RD, mode="sub", repeat=rad(14, 1.78)), ball("knob", [0, 23.2, -4.4], [1.7, .8, 1.7], R_)]), grp("clamp", [cyl("ring", [0, 16.55, -4.4], 2.45, .75, R_, round=.35)])]
    sight = [moulded("sight", [(1.0, 14.6), (2.0, 16.6), (2.9, 16.6), (3.3, 14.6)], .9, R_, .3, .25)]
    dial = [grp("Dials", [cyl("rim", [3.55, y, -4.4], 1.45, .5, R_, axis="x", round=.35), cyl("face", [3.62, y, -4.4], 1.02, .55, T_, axis="x", round=.2), cyl("hub", [3.75, y, -4.4], .42, .5, Y_, axis="x", round=.4), grp("ticks", [box("tick", [0, 0, .74], [.14, .16, .30], K)], at=[3.88, y, -4.4], repeat=rad(8, 0, "x"))], mirror="x")]
    pts = [(-7.7, 9.4), (-9.8, 1.75)]
    scr = grp("wells", [well(-7.0, 9.55, 1.75, YD)], mirror="x", mode="sub")
    plastic = [grp("Yellow", [*body, *grip[:1], *guard, scr, box("mould_line", [5, 12, 0], [10, 60, 60], YD, mode="seam", blend=.07)]), *[{**f, "blend": 0} for f in ()], grp("Red", fins), *grip[1:], grp("Tank", tank), *sight, *dial, grp("Screws", [screw(-7.0, 9.55, 1.55)], mirror="x"),
               zcyl("back_ring", y, -9.7, 2.35, 1.0, R_, round=.35), zcyl("plunger_rod", y, -10.6, .8, 2.2, W)]
    trig = [grp("trigger", [cyl("o", [0, 7.6, -.3], 2.6, 1.2, R_, axis="x", round=.25), cyl("i", [0, 7.5, .75], 2.55, 5, R_, axis="x", mode="sub", blend=.15), box("clip", [0, 8.3, -2.6], [5, 3.0, 2.6], R_, mode="intersect", blend=.2)]), box("root", [0, 9.8, -2.25], [1.15, 1.3, 1.6], R_, round=.2)]
    pump = [grp("plunger", [zcyl("rod", y, -12.0, .62, 1.8, W), zcyl("washer", y, -11.9, 1.2, .5, R_, round=.4), cyl("bar", [0, y, -13.3], .95, 5.2, R_, axis="x", round=.9), ball("hub", [0, y, -13.2], [2.4, 2.4, 2.2], R_, blend=.3), box("grips", [0, y, -13.3], [.25, 5, 5], RD, mode="seam", blend=.13, mirror=None)])]
    a = toy("Rounded space-age water squirter. Mass: a turned teardrop body with three cooling fins and a flared muzzle, a ball tank on a neck, a moulded grip. Cut: muzzle, guard ring, side dishes, screw wells. Seams: body belt, tank equator, mould line, grip lines. Repeat: knurling. Added: side dials, sight, T-handle plunger that pulls out at the back.",
            plastic, trig, pump, (-2.2, 9.9), 0, ("ray gun",))
    a[1]["parts"]["pump"]["pivot"] = R([0, y*.01, -.12]); return a



# ================================================================ houses
WHITE, GLZ = "#ece9e1", "#6f8b9a"
def slope(W, l, c, c2, gap, row=.27, tile=.38, style="shingle", t=.05):
    """Roof slope in its own frame: ridge at z 0, down along +z, y out of the roof, W wide. Overlapping courses, staggered joints."""
    m = max(2, round(l/row)); m += m % 2; q = l/m; k = [box("boards", [0, -.05, l/2], [W, .12, l], gap)]
    for i, cc in enumerate((c, c2)): k.append(grp(f"courses{i}", [box("course", [0, .030, 0], [W, t, q*1.25], cc, rotate=[-5, 0, 0])], at=[0, 0, l/2+(i-.5)*q], repeat=lin(1, 1, m//2, 0, 0, 2*q)))
    nx = round(W/tile)
    if style == "shingle":
        for i in (0, 1): k.append(box(f"joints{i}", [(i-.5)*tile*.5, .06, l/2+(i-.5)*q], [.022, .07, q*.96], gap, repeat=lin(nx+1, 1, m//2, W/nx, 0, 2*q), mode="sub"))
        k.append(box("ridge", [0, .075, .10], [W/round(W/.4)-.02, .045, .24], c2, repeat=lin(round(W/.4), 1, 1, W/round(W/.4), 0, 0)))
    else:
        k.append({"name": "rolls", "brush": "cylinder", "at": [0, .030, l/2], "size": [.16, l, .13], "rotate": [90, 0, 0], "color": c, "round": 0, "blend": 0, "repeat": lin(nx, 1, 1, W/nx, 0, 0)})
    return k
def both(n, kids, at, pitch, axis="x"):
    """A gable roof (or its trim) from one slope: ridge along x or z."""
    return grp(n, [grp("slope", kids, rotate=[pitch, 0 if axis == "x" else 90, 0], mirror="z" if axis == "x" else "x")], at=at)
def rakes(W, l, c, h=.20, d=.06): return [box("rake", [W/2-d/2+.012, -.115, l/2], [d, h, l+.03], c, mirror="x")]
def under(n, half, pitch, ridge, w, c, axis="x", at=(0, 0, 0), y0=0, drop=.10):
    """Solid house body below a gable roof: ridge height `ridge`, half span `half`, w long."""
    k = [box("walls", [0, (y0+ridge)/2, 0], [w, ridge-y0, 2*half] if axis == "x" else [2*half, ridge-y0, w], c)]; n_ = (0, math.cos(math.radians(pitch)), math.sin(math.radians(pitch))) if axis == "x" else (math.sin(math.radians(pitch)), math.cos(math.radians(pitch)), 0)
    for i, sg in enumerate((1, -1)): k.append(hs(f"roof{i}", (0, ridge, 0), (n_[0]*sg, n_[1], n_[2]*sg), c, -drop, w=30))
    return grp(n, k, at=at)
def bricks(core, x, y, z, c, h=.15, w=.42, j=.018, d=.02):
    """Mortar joints as deep as `core` (the walls, d smaller) allows, on every face; x, y, z: (from, to)."""
    sx, sy, sz = (b-a for a, b in (x, y, z)); ox, oy, oz = ((a+b)/2 for a, b in (x, y, z)); ox += .07; ny, nx, nz = int(sy/h), int(sx/w)+1, int(sz/w)+1; y1 = y[0]+h/2
    k = [box("beds", [ox, y[0]+h*(ny+1)/2, oz], [sx+1, j, sz+1], c, repeat=lin(1, ny, 1, 0, h, 0))]
    for i in (0, 1):
        n = (ny+1-i)//2; yy = y1+i*h+(n-1)*h
        k += [box(f"heads_z{i}", [ox+(i-.5)*w/2, yy, oz], [j, h, sz+1], c, repeat=lin(nx, n, 1, w, 2*h, 0)), box(f"heads_x{i}", [ox, yy, oz+(i-.5)*w/2], [sx+1, h, j], c, repeat=lin(1, n, nz, 0, 2*h, w))]
    return grp("mortar", [*k, grp("core", core, mode="sub")], mode="sub")
def siding(w, h, c, e=.20):
    """Clapboards on a wall facing +z, foot at y 0."""
    n = int(math.ceil(h/e)); return grp("clapboards", [grp("boards", [box("board", [0, 0, 0], [w, e*1.10, .05], c, rotate=[-7, 0, 0])], at=[0, e*n/2, .035], repeat=lin(1, n, 1, 0, e, 0)), box("laps", [0, e*n/2-e*.5, .072], [w+.1, .024, .06], B.shade(c, .62), repeat=lin(1, n, 1, 0, e, 0), mode="sub")])
def window(w, h, c=WHITE, bars=(1, 1), n=1, shut=None, box_=None, case=.10, head=True):
    """Window on a wall facing +z, middle at the origin: (frame, glass, hole). n sashes side by side; bars across and up in each sash half."""
    W = n*w; f = [box("casing", [0, 0, .02], [W+2*case, h+2*case, .14], c), box("light", [0, 0, .06], [W, h, .32], c, mode="sub"), box("sill", [0, -h/2-case*.7, .09], [W+2*case+.14, .07, .20], c, round=.2)]
    if head: f += [box("head", [0, h/2+case*1.25, .06], [W+2*case+.10, .09, .18], c, round=.15)]
    f += [grp("sashes", [box("frame", [0, 0, -.035], [w, h, .07], c), box("open", [0, 0, 0], [w-.13, h-.13, 1], c, mode="sub"), box("meeting", [0, 0, -.02], [w-.02, .07, .08], c), grp("bars", [box("bar", [0, 0, -.045], [.035, h-.04, .05], c, repeat=lin(bars[0], 1, 1, (w-.1)/(bars[0]+1), 0, 0)), *([box("rail", [0, h/4, -.045], [w-.04, .035, .05], c, mirror="y")] if bars[1] else [])])], repeat=lin(n, 1, 1, w, 0, 0))]
    if shut: f += [grp("shutter", [box("leaf", [0, 0, 0], [w*.42, h+.06, .06], shut, round=.1), box("panel", [0, h*.25, .035], [w*.42-.12, h*.5-.12, .03], B.shade(shut, .75), mode="sub", mirror="y"), box("slats", [0, 0, .014], [w*.42-.13, .045, .022], shut, repeat=lin(1, int(h/.09), 1, 0, .09, 0))], at=[W/2+case+w*.21+.02, 0, .075], mirror="x")]
    if box_: f += [box("flower_box", [0, -h/2-case-.16, .19], [W+.1, .20, .24], box_, round=.1), box("soil", [0, -h/2-case-.05, .19], [W, .04, .16], "#3e2c22", mode="sub")]
    return f, [box("pane", [0, 0, -.055], [W-.02, h-.02, .035], GLZ)], [box("hole", [0, 0, 0], [W+.02, h+.02, .22], "#23282c")]
class House:
    def __init__(s): s.wall, s.brick, s.frames, s.glass, s.holes, s.roof, s.metal, s.stone = [], [], [], [], [], [], [], []
    def win(s, at, yaw=0, rep=None, mirror=None, **k):
        """Puts a window (or a repeated row) in the wall whose face passes `at`."""
        f, g, h = window(**k); q = dict(at=[0, 0, 0]); out = []
        for n, kids in (("window", f), ("glass", g), ("hole", h)):
            inner = grp(n, kids, **({"repeat": rep} if rep else {})); out.append(grp(n, [inner], at=R(at), rotate=[0, yaw, 0], **({"mirror": mirror} if mirror else {}), **({"mode": "sub"} if n == "hole" else {})))
        s.frames.append(out[0]); s.glass.append(out[1]); s.holes.append(out[2])
    def gutter(s, W, at, yaw=0, mirror=None, c=WHITE): s.metal.append(grp("gutter", [cyl("trough", [0, 0, .06], .075, W, c, axis="x"), cyl("hollow", [0, .012, .06], .058, W-.05, "#8f8f8b", axis="x", mode="sub"), box("open", [0, .06, .06], [W-.05, .10, .13], "#8f8f8b", mode="sub")], at=R(at), rotate=[0, yaw, 0], **({"mirror": mirror} if mirror else {})))
    def pipe(s, x, z, y1, c=WHITE, out=.09, zb=None): s.metal += [cyl("downpipe", [x, y1/2+.05, z], .045, y1-.1, c, **({"mirror": "x"} if x > 0 and zb is None else {}))]
def door_leaf(w, h, c, dark, glass_top=True):
    """Panelled door standing on y 0, hinge on the left, facing +z: (wood, panes)."""
    k = [box("leaf", [0, h/2, 0], [w, h, .07], c, round=.02), grp("panels", [box("panel", [w*.225, h*.20, .035], [w*.33, h*.24, .035], dark, mirror="x"), box("panel2", [w*.225, h*.49, .035], [w*.33, h*.24, .035], dark, mirror="x")], mode="sub"), box("field", [w*.225, h*.20, .022], [w*.23, h*.18, .035], c, round=.3, mirror="x"), box("field2", [w*.225, h*.49, .022], [w*.23, h*.18, .035], c, round=.3, mirror="x"),
         cyl("rose", [w*.40, h*.47, .045], .035, .03, "#c9a24a", axis="z", round=.3), ball("knob", [w*.40, h*.47, .085], .065, "#c9a24a"), box("letter_slot", [0, h*.655, .036], [w*.30, .05, .02], "#c9a24a", round=.3)]
    if glass_top: k += [box("light", [0, h*.82, 0], [w*.76, h*.20, .2], dark, mode="sub"), box("bar", [0, h*.82, .0], [.035, h*.21, .05], c, repeat=lin(3, 1, 1, w*.19, 0, 0))]
    return k, [box("pane", [0, h*.82, -.008], [w*.77, h*.205, .028], GLZ)] if glass_top else []
def column(x, z, y0, y1, w=.20, c=WHITE): return grp("column", [box("shaft", [0, (y0+y1)/2, 0], [w, y1-y0, w], c, round=.04), box("base", [0, y0+.12, 0], [w+.09, .24, w+.09], c, round=.05), box("base_mould", [0, y0+.27, 0], [w+.05, .05, w+.05], c, round=.4), box("neck", [0, y1-.24, 0], [w+.05, .045, w+.05], c, round=.4), box("cap", [0, y1-.05, 0], [w+.11, .10, w+.11], c, round=.08)], at=[x, 0, z])
def rail(w, at, yaw=0, c=WHITE, h=.78, **k): return grp("railing", [box("top", [0, h, 0], [w, .07, .10], c, round=.2), box("foot", [0, .12, 0], [w, .06, .07], c), box("balusters", [0, (h+.12)/2, 0], [.045, h-.12, .045], c, repeat=lin(max(2, round(w/.16)-1), 1, 1, w/round(w/.16), 0, 0))], at=R(at), rotate=[0, yaw, 0], **k)
def house_layers(about, h, body, siding_, door, panes, chimney, smoke, door_pivot, stone="Concrete", extra=None):
    Ls = [L("Brick", [grp("Brick", [*body, *h.holes])], .8)]+([L("Wood_siding", [grp("Siding", [*siding_, *h.holes])], .6)] if siding_ else [])+[L("Roof_tile_roof", h.roof, .8), L("Brick_chimney", chimney, .8), L("Wood_door", door, .5), L("Wood_frames", h.frames, .5), L("Clear_glass_windows", h.glass, .08, .1), L("Clear_glass_door", panes, .08, .1), L("Steel_gutter", h.metal, .4, .2), L(stone, h.stone, .85)]
    Ls = [l for l in Ls if l["shapes"]]; m = {"Brick": {"material": "brick", "hollow": True}, "Wood_siding": {"material": "lumber", "finish": ["painted"]}, "Roof_tile_roof": "roof_tile", "Brick_chimney": {"material": "brick", "hollow": True}, "Wood_door": {"material": "wood", "finish": ["painted"]}, "Wood_frames": {"material": "wood", "finish": ["painted"]}, "Clear_glass_windows": "clear_glass", "Clear_glass_door": "clear_glass", "Steel_gutter": {"material": "steel", "finish": ["painted"]}, "Concrete": "concrete"}
    return about, T("house", ["home", "family house"], {l["name"]: m[l["name"]] for l in Ls}, setting=["home"], parts={"door": {"layers": ["Wood_door"]+(["Clear_glass_door"] if panes else []), "joint": "hinge", "pivot": R(door_pivot), "axis": [0, 1, 0]}}, sockets={"chimney": {"for": "smoke", "at": R(smoke), "size": .3}}), Ls

def house_a():
    """Two storeys, brick front with a projecting gable, a porch along the whole front, chimney stack on the right."""
    BR, MO, BD, SI, SH, SH2, GAP, CO, DK = "#a4583f", "#c0ad98", "#8c4632", "#c9c2b0", "#565a62", "#4b4f57", "#2c2f34", "#b4b0a6", "#4d555c"
    h = House(); X = 3.30; zc, hd = -1.10, 2.10; zf, zb = zc+hd, zc-hd; pit = 40; T_ = math.tan(math.radians(pit)); eave = 4.95; ridge = eave+hd*T_+.10
    wx, wh, wz = -1.70, 1.60, 1.75; wp = 45; wr = eave+wh*math.tan(math.radians(wp))+.10; FL = .45; oh = .34                     # wing: middle, half width, front face
    mass = lambda c, g=0: [under("main", hd-g, pit, ridge, 2*(X-g), c, at=[0, 0, zc], drop=.06+g), under("wing", wh-g, wp, wr, wz-zc-g, c, "z", at=[wx, 0, (wz+zc-g)/2], drop=.06+g)]
    body = [*mass(BR), bricks(mass(MO, .022), (-X, X), (0, 6.7), (zb, wz), MO), grp("soldier", [box("course", [0, 3.02, 0], [7, .22, 9], BD), grp("skin", mass(BD, -.012), mode="intersect"), box("front_only", [0, 3, zb+.2], [9, 3, 1.4], BD, mode="sub")]) if 0 else box("plinth", [0, .20, (zf+zb)/2], [2*X+.08, .40, zf-zb+.08], CO)]
    h.stone += []
    # roofs
    lm, lw = (hd+oh)/math.cos(math.radians(pit)), (wh+oh)/math.cos(math.radians(wp)); WL = wz+oh-zc
    h.roof += [both("Main_roof", slope(2*X+.60, lm, SH, SH2, GAP), [0, ridge, zc], pit), both("Wing_roof", slope(WL, lw, SH, SH2, GAP), [wx, wr, zc+WL/2], wp, "z")]
    h.frames += [both("Main_rakes", rakes(2*X+.60, lm, WHITE), [0, ridge, zc], pit), both("Wing_rakes", rakes(WL, lw, WHITE), [wx, wr, zc+WL/2], wp, "z"),
                 grp("fascia", [box("back", [0, eave-.30, zb-oh+.02], [2*X+.50, .20, .05], WHITE), box("front", [1.75, eave-.30, zf+oh-.02], [3.40, .20, .05], WHITE), box("soffit", [0, eave-.32, zc+hd+oh/2], [2*X+.50, .04, oh], WHITE), box("soffit_back", [0, eave-.32, zc-hd-oh/2], [2*X+.50, .04, oh], WHITE), box("wing_soffit", [wx, eave-.33, (zc+wz)/2], [2*(wh+oh)-.1, .04, wz-zc-.02], WHITE)])]
    h.gutter(3.45, (1.75, eave-.24, zf+oh)); h.gutter(2*X+.56, (0, eave-.24, zb-oh), 180); h.metal += [cyl("downpipe", [3.36, 2.42, zf+.07], .042, 4.14, WHITE), cyl("elbow", [3.36, 4.54, zf+.20], .042, .34, WHITE, rotate=[62, 0, 0]), cyl("downpipe_back", [X+.02, 2.42, zb-.07], .042, 4.14, WHITE, mirror="x"), cyl("elbow_back", [X+.02, 4.54, zb-.20], .042, .34, WHITE, rotate=[-62, 0, 0], mirror="x")]
    # siding on the sides and the back
    side = [grp("sides", [grp("wall", [siding(2*hd+.02, 6.9, SI)], at=[X, .40, zc], rotate=[0, 90, 0]), hs("roof_f", (0, ridge, zc), (0, math.cos(math.radians(pit)), math.sin(math.radians(pit))), SI, -.05, w=30), hs("roof_b", (0, ridge, zc), (0, math.cos(math.radians(pit)), -math.sin(math.radians(pit))), SI, -.05, w=30), box("foot", [X, 3.85, zc], [.4, 6.9, 2*hd+.03], SI, mode="intersect")], mirror="x"),
            grp("back", [grp("wall", [siding(2*X+.02, 4.6, SI)], at=[0, .40, zb], rotate=[0, 180, 0]), box("cut", [0, 2.65, zb], [2*X+.03, 4.5, .4], SI, mode="intersect")])]
    h.frames += [grp("corner_boards", [box("back", [X, 2.65, zb], [.16, 4.5, .16], WHITE), box("front", [X+.02, 2.65, zf-.05], [.11, 4.5, .14], WHITE)], mirror="x"), box("band", [0, .43, zc-.03], [2*X+.17, .10, 2*hd+.10], WHITE)]
    # windows
    h.win((wx, 1.72, wz), w=.72, h=1.45, n=3, bars=(1, 1)); h.win((2.30, 1.72, zf), w=.95, h=1.45, bars=(1, 1), shut=DK)
    h.win((wx, 4.08, wz), w=.78, h=1.25, n=2, bars=(1, 1), shut=DK); h.win((1.65, 4.12, zf), w=.98, h=1.15, bars=(1, 1), shut=DK)
    h.win((X+.03, 2.85, zc), 90, lin(2, 2, 1, 2.60, 2.40, 0), "x", w=.80, h=1.25, bars=(1, 1)); h.win((0, 4.02, zb-.03), 180, lin(3, 1, 1, 2.1, 0, 0), w=.85, h=1.20, bars=(1, 1)); h.win((1.75, 1.70, zb-.03), 180, w=.80, h=1.25, n=2, bars=(1, 1))
    lun = lambda g, d, c, **k: grp("lunette", [cyl("arch", [0, 0, 0], .34+g, d, c, axis="z"), box("foot", [0, .5-g, 0], [2, 1, 2], c, mode="intersect")], at=[wx, 5.42, wz], **k)
    h.frames += [grp("Gable_vent", [lun(.09, .14, WHITE), lun(0, .5, "#9a968c", mode="sub"), box("sill", [wx, 5.38, wz+.05], [.96, .07, .16], WHITE, round=.2), box("bar", [wx, 5.58, wz], [.04, .32, .05], WHITE), box("bar2", [wx+.13, 5.55, wz], [.035, .36, .05], WHITE, rotate=[0, 0, -42]), box("bar3", [wx-.13, 5.55, wz], [.035, .36, .05], WHITE, rotate=[0, 0, 42])])]
    h.glass += [cyl("lunette_glass", [wx, 5.42, wz-.035], .34, .04, GLZ, axis="z")]
    # door
    dw, dh, dx = .98, 2.08, .72; leaf, pane = door_leaf(dw, dh, "#7a3f28", "#54291a"); door = [grp("Door", leaf, at=[dx, FL, zf-.02])]; dp = [grp("Pane", pane, at=[dx, FL, zf-.02])]
    casing = lambda x, z, w, hh, yaw=0: grp("door_frame", [box("frame", [0, hh/2+.05, .02], [w+.26, hh+.10, .16], WHITE), box("way", [0, hh/2-.05, .1], [w+.01, hh+.11, .5], WHITE, mode="sub"), box("head", [0, hh+.15, .06], [w+.40, .11, .22], WHITE, round=.12), box("step", [0, .012, .05], [w+.10, .05, .26], "#8b8478")], at=[x, FL, z], rotate=[0, yaw, 0])
    h.frames.append(casing(dx, zf, dw, dh)); h.holes.append(grp("doorway", [box("way", [dx, FL+dh/2, zf], [dw+.02, dh, .24], "#23282c"), box("back_way", [-1.6, FL+1.02, zb], [.92, 2.04, .24], "#23282c")], mode="sub"))
    h.frames += [casing(-1.6, zb-.03, .90, 2.04, 180), grp("Back_door", [x for x in door_leaf(.90, 2.04, "#5b6b63", "#46544d", False)[0] if x["name"] != "letter_slot"], at=[-1.6, FL, zb+.03], rotate=[0, 180, 0])]
    lamp = grp("lamp", [box("plate", [0, 0, .02], [.10, .20, .05], DK, round=.2), box("arm", [0, .07, .09], [.04, .04, .14], DK), box("lantern", [0, -.03, .16], [.13, .20, .13], "#f1dfa8", round=.1), box("cap", [0, .09, .16], [.18, .05, .18], DK, round=.3), box("foot", [0, -.14, .16], [.15, .03, .15], DK)], at=[dx+.82, 2.20, zf]); h.metal.append(lamp)
    # porch
    pz, py = 3.05, FL; px = X+.05; h.stone += [box("deck", [0, FL-.06, (zf+pz)/2+.05], [2*px+.12, .12, pz-zf+.34], CO, round=.1), grp("flags", [box("line", [0, 0, 0], [.012, .2, 9], "#8f8b82")], at=[0, FL, zf], repeat=lin(9, 1, 1, .80, 0, 0), mode="seam", blend=.010), box("flag_row", [0, FL, 0], [9, .2, 2*2.15], "#8f8b82", mode="seam", blend=.010),
                                                    *[box(f"step{i}", [dx, (FL-.15*(i+1))/2, pz+.32+.28*i], [1.70+.10*i, FL-.15*(i+1), .34], CO, round=.04) for i in range(2)], box("back_step", [-1.6, .16, zb-.42], [1.3, .32, .74], CO, round=.04), box("back_step2", [-1.6, .08, zb-.92], [1.3, .16, .34], CO, round=.04)]
    base = grp("Porch_base", [box("wall", [0, FL/2-.05, (zf+pz)/2], [2*px, FL-.08, pz-zf+.16], BR), bricks([box("core", [0, 0, (zf+pz)/2], [2*px-.044, 2, pz-zf+.116], MO)], (-px, px), (0, FL), (zf, pz+.1), MO)])
    body.append(base)
    y1 = 2.78; cx = [-px+.14, -.12, 1.56, px-.14]; h.frames += [column(x, pz-.02, FL, y1) for x in cx]+[box("beam", [0, y1+.12, pz-.02], [2*px-.02, .24, .24], WHITE, round=.03), box("beam_side", [px-.13, y1+.12, (zf+pz)/2], [.24, .24, pz-zf-.2], WHITE, mirror="x"), box("ceiling", [0, y1+.17, (zf+pz)/2], [2*px-.2, .05, pz-zf-.1], WHITE)]
    h.frames += [rail(cx[1]-cx[0]-.20, ((cx[0]+cx[1])/2, FL, pz-.02)), rail(cx[3]-cx[2]-.20, ((cx[2]+cx[3])/2, FL, pz-.02)), rail(pz-zf-.18, (px-.14, FL, (zf+pz)/2-.05), 90, mirror="x")]
    a = 16; zt, yt = zf-.02, 3.62; ln = (pz+.30-zt)/math.cos(math.radians(a)); h.roof.append(grp("Porch_roof", slope(2*px+.40, ln, SH, SH2, GAP)[:-1], at=[0, yt, zt], rotate=[a, 0, 0])); h.frames.append(grp("Porch_trim", rakes(2*px+.40, ln, WHITE, .16), at=[0, yt, zt], rotate=[a, 0, 0]))
    h.frames.append(grp("cheeks", [box("cheek", [px-.10, 3.25, (zf+pz)/2-.05], [.08, .70, pz-zf], WHITE), hs("top", (0, yt, zt), (0, math.cos(math.radians(a)), math.sin(math.radians(a))), WHITE, -.07, w=30)], mirror="x")); ye = yt-math.sin(math.radians(a))*ln; h.gutter(2*px+.36, (0, ye-.07, pz+.30))
    # chimney on the right wall
    czx, cw = X+.32, 1.35; shape = lambda g, c: [box("breast", [czx-.12, 1.75-g/2, zc], [.66-2*g, 3.5+g, cw-2*g], c), grp("shoulder", [box("s", [czx-.12, 3.85, zc], [.66-2*g, .8, cw-2*g], c), hs("a", (0, 3.5, zc+cw/2), (0, .62, 1), c, -g), hs("b", (0, 3.5, zc-cw/2), (0, .62, -1), c, -g)]), box("stack", [czx-.12, 5.75, zc], [.66-2*g, 4.6+2*g, .80-2*g], c)]
    chimney = [grp("Chimney", [*shape(0, "#96493a"), bricks(shape(.022, MO), (czx-.45, czx+.21), (0, 8.0), (zc-cw/2, zc+cw/2), MO), box("corbel", [czx-.12, 7.86, zc], [.78, .14, .92], "#96493a"), box("corbel2", [czx-.12, 8.00, zc], [.88, .14, 1.02], "#96493a"), box("cap", [czx-.12, 8.10, zc], [.80, .08, .94], CO, round=.1)]),
               grp("pots", [lathe("pot", [0, 8.28, 0], [[.15, -.18], [.13, -.10], [.115, .10], [.145, .15], [.145, .19]], "#b5633f"), cyl("flue", [0, 8.45, 0], .085, .3, "#2a2320", mode="sub")], at=[czx-.12, 0, zc], repeat=lin(1, 1, 2, 0, 0, .42))]
    sh_ = -.30
    out = house_layers("Two-storey family house. Mass: a gabled block and a projecting gabled wing, each one solid cut by its roof planes. Cut: mortar joints on every brick face, window and door openings. Repeats: roof courses and their staggered joints, clapboards, balusters, side and back windows. Mirror: both slopes, side walls. Added: full-width porch with columns, railings and steps, shuttered sash windows, panelled front door, chimney stack with shoulders and pots, gutters, back door.",
                       h, body, side, door, dp, chimney, (czx-.12, 8.47, zc+.21+sh_), (dx-dw/2, FL, zf+.02+sh_))
    for l in out[2]: l["shapes"] = [grp(l["name"], l["shapes"], at=[0, 0, sh_])]
    return out



def house_b():
    """A storey and a half, pale painted brick under a steep pantiled roof: two dormers, a gabled porch in the middle, a bay on one side."""
    BR, MO, SI, TI, TI2, GAP, CO, DR, DD = "#e2d6bb", "#bfb293", "#7d9ea6", "#b9593b", "#a64c31", "#5e2a1c", "#b0aca2", "#2c6b84", "#1d4c5f"
    h = House(); X, hd, zc, pit = 3.55, 2.40, -.55, 48; zf, zb = zc+hd, zc-hd; tn = math.tan(math.radians(pit)); eave = 2.85; ridge = eave+hd*tn+.10; oh = .38; FL = .30; cp, sp_ = math.cos(math.radians(pit)), math.sin(math.radians(pit))
    mass = lambda c, g=0: [under("main", hd-g, pit, ridge, 2*(X-g), c, at=[0, 0, zc], drop=.06+g)]
    roofy = lambda z: ridge-abs(z-zc)*tn
    body = [*mass(BR), bricks(mass(MO, .022), (-X, X), (0, 3.05), (zb, zf), MO), box("plinth", [0, .15, zc], [2*X+.10, .30, 2*hd+.10], CO), grp("quoins", [grp("q", [box("long", [X-.16, 0, 0], [.36, .28, .40], "#efe6d0", mirror="x"), box("short", [X-.12, .30, 0], [.28, .28, .56], "#efe6d0", mirror="x")], at=[0, .45, zf-.14], repeat=lin(1, 5, 1, 0, .60, 0)) ][:0]) if 0 else box("sill_course", [0, .86, zc], [2*X+.05, .09, 2*hd+.05], "#d1c4a6")]
    lm = (hd+oh)/cp; h.roof.append(both("Main_roof", slope(2*X+.70, lm, TI, TI2, GAP, .34, .27, "pan")+[cyl("ridge_tile", [0, .05, 0], .13, 2*X+.72, TI2, axis="x"), box("ridge_joints", [0, .05, 0], [.35, .5, .5], GAP, repeat=lin(11, 1, 1, .70, 0, 0), mode="seam", blend=.014)], [0, ridge, zc], pit))
    ye = ridge-lm*sp_
    h.frames += [both("Main_rakes", rakes(2*X+.70, lm, WHITE, .22), [0, ridge, zc], pit), box("fascia_f", [0, ye-.10, zf+oh-.03], [2*X+.60, .20, .05], WHITE), box("fascia_b", [0, ye-.10, zb-oh+.03], [2*X+.60, .20, .05], WHITE), box("soffit_f", [0, ye-.17, zf+oh/2], [2*X+.60, .04, oh], WHITE), box("soffit_b", [0, ye-.17, zb-oh/2], [2*X+.60, .04, oh], WHITE)]
    # gable ends in clapboard, with a window each
    top = lambda n, sg: hs(n, (0, ridge, zc), (0, cp, sg*sp_), SI, -.05, w=30)
    sid = [grp("gables", [grp("wall", [siding(2*hd, 2.9, SI)], at=[X, 2.95, zc], rotate=[0, 90, 0]), top("rf", 1), top("rb", -1), box("foot", [X, 4.4, zc], [.4, 2.9, 2*hd], SI, mode="intersect")], mirror="x")]
    h.frames += [box("gable_band", [X+.02, 2.95, zc], [.12, .16, 2*hd-.24], WHITE, mirror="x")]
    h.win((X+.03, 4.10, zc), 90, None, "x", w=.55, h=1.15, n=2, bars=(1, 1))
    # dormers
    dx, dh_, dz, de = 2.05, .74, zf-.42, 4.62; dr = de+dh_*1.0+.08; dl = dz+.22-zc
    sid.append(grp("dormers", [under("dormer", dh_, 45, dr, dz-zc, SI, "z", at=[dx, 0, (dz+zc)/2], y0=roofy(dz)-.25, drop=.05), grp("laps", [box("lap", [dx, 4.15, zc], [2*dh_+.02, .020, 9], B.shade(SI, .62), repeat=lin(1, 8, 1, 0, .18, 0)), box("core", [dx, 4, zc], [2*dh_-.045, 5, 2*(dz-zc)-.045], SI, mode="sub")], mode="sub")], mirror="x"))
    ld = (dh_+.20)/math.cos(math.radians(45)); D_ = [grp("slope", slope(dl, ld, TI, TI2, GAP, .30, .27, "pan"), rotate=[45, 90, 0], mirror="x"), cyl("ridge", [0, .04, 0], .10, dl+.02, TI2, axis="z")]
    h.roof.append(grp("Dormer_roofs", [grp("roof", D_, at=[dx, dr, zc+dl/2])], mirror="x"))
    h.frames.append(grp("Dormer_trim", [grp("rakes", [grp("slope", rakes(dl, ld, WHITE, .16, .05), rotate=[45, 90, 0], mirror="x")], at=[dx, dr, zc+dl/2]), box("corner", [dx+dh_-.03, 4.05, dz], [.11, 1.05, .11], WHITE), box("corner2", [dx-dh_+.03, 4.05, dz], [.11, 1.05, .11], WHITE)], mirror="x"))
    h.win((dx, 4.16, dz), 0, None, "x", w=.46, h=.92, n=2, bars=(0, 1), case=.08, head=False)
    # ground floor windows
    h.win((dx+.10, 1.62, zf), 0, None, "x", w=.62, h=1.30, n=3, bars=(1, 0), box_="#8a5a38")
    h.win((-X, 1.62, zc), -90, lin(2, 1, 1, 2.3, 0, 0), w=.60, h=1.25, n=2, bars=(1, 1))
    h.win((2.15, 1.62, zb), 180, None, "x", w=.60, h=1.25, n=2, bars=(1, 1))
    plants = [grp("Greens", [ball("tuft", [dx+.10+d, .92, zf+.20], [.30, .24, .24], g) for d, g in ((-.75, "#4f8a43"), (-.38, "#5e9a4c"), (0, "#4f8a43"), (.38, "#5e9a4c"), (.75, "#4f8a43"))]+[ball("bloom", [dx+.10+d, 1.02, zf+.27], [.11]*3, c) for d, c in ((-.68, "#e0564b"), (-.28, "#f0c13c"), (.08, "#e0564b"), (.45, "#f0c13c"), (.80, "#e0564b"))], mirror="x")]
    # bay on the right side
    bz, bw, bd = zc, 1.25, .62; bay = [box("bay", [X+bd/2-.05, 1.36, bz], [bd+.1, 2.12+.6, 2*bw], BR)]
    body.append(grp("Bay", [*bay, bricks([box("core", [X+bd/2-.072, 1.4, bz], [bd+.1, 5, 2*bw-.044], MO)], (X-.3, X+bd), (0, .80), (bz-bw, bz+bw), MO), box("foot", [X+bd/2, .15, bz], [bd+.05, .30, 2*bw+.10], CO), box("bay_sill", [X+bd/2, .82, bz], [bd+.06, .09, 2*bw+.08], "#d1c4a6")]))
    h.win((X+bd, 1.66, bz), 90, w=.68, h=1.30, n=3, bars=(1, 1), case=.09); h.win((X+bd/2+.02, 1.66, bz+bw), 0, w=.36, h=1.30, bars=(0, 1), case=.06, head=False); h.win((X+bd/2+.02, 1.66, bz-bw), 180, w=.36, h=1.30, bars=(0, 1), case=.06, head=False)
    a = 30; lb = (bd+.26)/math.cos(math.radians(a)); h.roof.append(grp("Bay_roof", [*slope(2*bw+.36, lb, TI, TI2, GAP, .32, .27, "pan")], at=[X-.02, 3.16, bz], rotate=[a, 90, 0]))
    h.frames.append(grp("Bay_trim", [*rakes(2*bw+.36, lb, WHITE, .14, .05), box("fascia", [0, -.13, lb-.06], [2*bw+.30, .16, .05], WHITE)], at=[X-.02, 3.16, bz], rotate=[a, 90, 0]))
    # skylights in the back slope
    sk = lambda n, k: grp(n, [grp("slope", k, at=[0, 0, 0], rotate=[pit, 180, 0], mirror=None)], at=[0, ridge, zc])
    h.frames.append(sk("Skylights", [box("frame", [1.9, .09, 1.75], [.86, .16, 1.10], "#5b6066", mirror="x"), box("light", [1.9, .15, 1.75], [.66, .16, .90], "#23282c", mode="sub", mirror="x")])); h.glass.append(sk("Skylight_glass", [box("pane", [1.9, .085, 1.75], [.68, .05, .92], GLZ, mirror="x")]))
    # door, frame, porch
    dw, dh, zd = .96, 2.06, zf; leaf, pane = door_leaf(dw, dh, DR, DD); door = [grp("Door", leaf, at=[0, FL, zd-.02])]; dp = [grp("Pane", pane, at=[0, FL, zd-.02])]
    h.frames.append(grp("door_frame", [box("frame", [0, dh/2+.05, .02], [dw+.24, dh+.10, .16], WHITE), box("way", [0, dh/2-.05, .1], [dw+.01, dh+.11, .5], WHITE, mode="sub"), box("step", [0, .012, .05], [dw+.10, .05, .26], "#8b8478")], at=[0, FL, zd]))
    h.holes.append(grp("doorway", [box("way", [0, FL+dh/2, zf], [dw+.02, dh, .24], "#23282c"), box("back_way", [0, FL+1.03, zb], [1.50, 2.06, .24], "#23282c")], mode="sub"))
    f, g, _ = window(.75, 1.96, n=2, bars=(1, 1), case=.10); f = [x for x in f if x["name"] != "sill"]; h.frames.append(grp("French_doors", [*f, box("kick", [0, -.80, -.02], [1.40, .34, .07], WHITE), cyl("handles", [.075, -.02, .035], .02, .16, "#c9a24a", mirror="x")], at=[0, FL+1.0, zb], rotate=[0, 180, 0])); h.glass.append(grp("French_glass", g, at=[0, FL+1.0, zb], rotate=[0, 180, 0]))
    pw, pz, ph = 1.28, zf+1.35, 2.62; pr = ph+.10+pw*math.tan(math.radians(40)); pl = pz+.24-(zc+1.2); lp = (pw+.24)/math.cos(math.radians(40)); at = [0, pr, zc+1.2+pl/2]
    h.roof.append(grp("Porch_roof", [grp("slope", slope(pl, lp, TI, TI2, GAP, .32, .27, "pan"), rotate=[40, 90, 0], mirror="x"), cyl("ridge", [0, .04, 0], .11, pl+.02, TI2, axis="z")], at=at)); h.frames.append(both("Porch_rakes", rakes(pl, lp, WHITE, .18, .06), at, 40, "z"))
    h.frames += [column(x*(pw-.14), pz-.14, FL, ph, .18) for x in (1, -1)]+[grp("porch_beams", [box("beam", [pw-.14, ph+.09, (zf+pz)/2], [.18, .20, pz-zf], WHITE, mirror="x"), box("tie", [0, ph+.09, pz-.14], [2*pw-.1, .20, .18], WHITE), grp("king", [box("post", [0, ph+.55, pz-.14], [.12, .85, .10], WHITE), box("strut", [.42, ph+.42, pz-.14], [.09, .66, .09], WHITE, rotate=[0, 0, 42], mirror="x")])]), rail(1.0, (pw-.14, FL, (zf+pz)/2-.05), 90, mirror="x")]
    h.stone += [box("porch_deck", [0, FL/2, (zf+pz)/2+.03], [2*pw+.16, FL, pz-zf+.10], CO, round=.03), box("paving", [0, FL, zf], [.62, .4, .56], "#8b877e", repeat=lin(4, 1, 6, .64, 0, .58), mode="seam", blend=.008) if 0 else box("deck_line", [0, FL, (zf+pz)/2], [2*pw-.2, .2, pz-zf-.3], "#8b877e", mode="seam", blend=.012), box("step", [0, .075, pz+.24], [1.8, .15, .36], CO, round=.05), box("terrace", [0, .13, zb-.55], [2.6, .26, 1.0], CO, round=.03)]
    h.gutter(1.93, (2.62, ye-.02, zf+oh), 0, "x"); h.gutter(2*X+.66, (0, ye-.02, zb-oh), 180); h.metal += [cyl("downpipe", [X-.06, 1.17, zf+.07], .042, 2.14, WHITE, mirror="x"), cyl("elbow", [X-.06, 2.29, zf+.22], .042, .40, WHITE, rotate=[66, 0, 0], mirror="x"), cyl("downpipe_b", [X-.06, 1.17, zb-.07], .042, 2.14, WHITE, mirror="x"), cyl("elbow_b", [X-.06, 2.29, zb-.22], .042, .40, WHITE, rotate=[-66, 0, 0], mirror="x"),
                                                                                                                       grp("lamp", [box("plate", [0, 0, .02], [.10, .20, .05], GREY, round=.2), box("arm", [0, .07, .09], [.04, .04, .14], GREY), box("lantern", [0, -.03, .16], [.13, .20, .13], "#f1dfa8", round=.1), box("cap", [0, .09, .16], [.18, .05, .18], GREY, round=.3)], at=[.84, 2.0, zf])]
    # chimney astride the ridge
    kx, kz = -.95, zc-.10; st = lambda g, c: box("stack", [kx, 5.75, kz], [.80-2*g, 2.7+2*g, .56-2*g], c)
    chimney = [grp("Chimney", [st(0, "#a65a40"), bricks([st(.022, "#cdb9a2")], (kx-.4, kx+.4), (4.4, 7.1), (kz-.31, kz+.31), "#cdb9a2"), box("corbel", [kx, 6.92, kz], [.92, .13, .74], "#a65a40"), box("corbel2", [kx, 7.05, kz], [1.02, .13, .84], "#8f4a34"), box("cap", [kx, 7.15, kz], [.92, .08, .74], CO, round=.1)]),
               grp("pots", [lathe("pot", [0, 7.34, 0], [[.14, -.18], [.12, -.10], [.105, .10], [.135, .15], [.135, .19]], TI), cyl("flue", [0, 7.50, 0], .08, .3, "#2a2320", mode="sub")], at=[kx, 0, kz], repeat=lin(2, 1, 1, .40, 0, 0))]
    h.metal.append(grp("flashing", [box("lead", [kx, ridge-.10, kz], [.90, .34, .74], "#7b8086"), ]))
    sh_ = -.30; off = -.28
    out = house_layers("Storey-and-a-half family house. Mass: one gabled block under a steep pantiled roof, two dormers and a side bay. Cut: mortar joints on every brick face, clapboard laps, window and door openings. Repeats: tile courses and rolls, balusters, windows. Mirror: dormers, front windows, gables, both slopes. Added: gabled porch with king post, posts and railings, flower boxes, skylights, French doors, chimney with pots, gutters.",
                       h, body, sid, door, dp, chimney, (kx+.20+off, 7.53, kz+sh_), (-dw/2+off, FL, zf+.02+sh_))
    ab, tg, Ls = out; Ls.append(L("Leaf", plants, .8)); tg["layers"]["Leaf"] = {"material": "leaf"}
    for l in Ls: l["shapes"] = [grp(l["name"], l["shapes"], at=[off, 0, sh_])]
    return ab, tg, Ls


CARS = "vehicles/props/vehicles/car"
MAN = "everyday/props/people/man_figure"
TOY = "everyday/props/toys/toy_blaster"
HOUSE = "everyday/architecture/buildings/house"
DOG = "everyday/props/animals/dog_labrador"
ALL = {"car_a": (car_a, CARS, "c03"), "car_b": (car_b, CARS, "c04"), "dog_a": (dog_a, DOG, "c02"), "dog_b": (dog_b, DOG, "c03"), "man_a": (man_a, MAN, "c02"), "man_b": (man_b, MAN, "c03"), "toy_a": (toy_a, TOY, "c02"), "toy_b": (toy_b, TOY, "c03"), "house_a": (house_a, HOUSE, "c02"), "house_b": (house_b, HOUSE, "c03")}
def main(names):
    for n in names or ALL:
        f, d, c = ALL[n]; about, tg, layers = f(); save(d, c, about, tg, layers)
if __name__ == "__main__": main(sys.argv[1:])
