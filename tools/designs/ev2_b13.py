"""ev2 batch b13: eighteen redone natural things, gadgets and tools. Usage: python tools/designs/ev2_b13.py [name ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import box, cyl, ball, grp, lin, rad, lathe, L
from redo10 import rod, spl, plane, poly, rrect, P, r4

def D(i): return ROOT / "everyday/props" / ("tools" if i in ("blow_torch", "cement_bag", "ratchet") else "tech" if i in ("cassette", "thermometer") else "nature") / i
def save(i, about, layers, cand="c02", **extra):
    m = json.load(open(D(i)/"meta.json", encoding="utf-8")); t = m.get("tags", m)
    t = {k: v for k, v in t.items() if k in ("schema", "is", "aka", "mount", "setting", "style", "layers", "parts", "sockets", "contents", "depicts")}
    t.setdefault("schema", 1); t.update(extra)
    json.dump({"about": about, "tags": t, "layers": layers}, open(D(i)/"candidates"/f"{cand}.json", "w"), indent=1); print(i, cand)
OUT = {}
def piece(f): OUT[f.__name__] = f; return f

# ---- turning helpers: R = Rz*Ry*Rx, as Geode takes `rotate` ----
def unit(v):
    n = math.sqrt(sum(x*x for x in v)) or 1; return [x/n for x in v]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def angles(x, y, z):
    """Rotation whose local axes are x, y, z (unit, right-handed)."""
    m20 = x[2]
    if abs(m20) > .9999: return P(math.degrees(math.atan2(-z[1], y[1])), 90 if m20 < 0 else -90, 0)
    return P(math.degrees(math.atan2(y[2], z[2])), -math.degrees(math.asin(m20)), math.degrees(math.atan2(x[1], x[0])))
def facing(nz, up=(0, 1, 0)):
    """Local +z to nz, local +y as near `up` as it goes."""
    z = unit(nz); d = sum(a*b for a, b in zip(up, z)); y = unit([up[i]-d*z[i] for i in range(3)])
    return angles(cross(y, z), y, z)
def along(dy, side=(0, 0, 1)):
    """Local +y to dy."""
    y = unit(dy); d = sum(a*b for a, b in zip(side, y)); z = unit([side[i]-d*y[i] for i in range(3)])
    return angles(cross(y, z), y, z)
def add(*v): return [sum(q) for q in zip(*v)]
def mul(v, s): return [q*s for q in v]

def facet(n, at, r, c, count, rnd, lo=.78, hi=.97, **k):
    """A rock: an ellipsoid of radii r cut by `count` flat faces spread all round it."""
    kids = [ball("core", [0, 0, 0], P(2*r[0], 2*r[1], 2*r[2]), c)]
    for i in range(count):
        y = 1-2*(i+.5)/count; a = i*2.39996+rnd.uniform(-.3, .3); q = math.sqrt(max(0, 1-y*y))
        nn = unit([q*math.cos(a)+rnd.uniform(-.15, .15), y+rnd.uniform(-.15, .15), q*math.sin(a)+rnd.uniform(-.15, .15)])
        s = math.sqrt(sum((r[j]*nn[j])**2 for j in range(3)))*rnd.uniform(lo, hi)
        kids.append(plane(f"face{i}", nn, mul(nn, s), c, 3*max(r)))
    return grp(n, kids, at=P(*at), **k)


@piece
def gravel_pile():
    rnd = random.Random(4)
    greys = ["#b4b2ab", "#c6c3bb", "#a19f98", "#d6d2c8", "#aea393", "#94928b"]
    prof = lambda x: max(0, .44*(1-(x/.66)**1.4))        # height of the mound at radius x
    kids = [lathe("mound", [0, .21, 0], [[.64, -.21], [.54, -.13], [.34, .04], [.15, .17], [0, .21]], "#9c9a93")]
    n = 0
    def stone(x, z, y, d):
        nonlocal n; c = rnd.choice(greys)
        kids.append(box(f"stone{n}", P(x, y, z), P(d*rnd.uniform(1, 1.35), d*rnd.uniform(.72, .9), d*rnd.uniform(.85, 1.1)), c, round=.85,
                        rotate=P(rnd.uniform(-25, 25), rnd.uniform(0, 180), rnd.uniform(-25, 25)))); n += 1
    stone(.0, .0, .45, .12)
    for ring_r, m, d in ((.10, 6, .115), (.20, 11, .12), (.31, 16, .115), (.42, 21, .115), (.53, 24, .11), (.62, 22, .10)):
        for j in range(m):
            a = 2*math.pi*(j+rnd.uniform(-.25, .25))/m+ring_r*9; x = ring_r+rnd.uniform(-.025, .025)
            stone(x*math.cos(a), x*math.sin(a), max(d*.33, prof(x)+.012), d*rnd.uniform(.82, 1.18))
    for x, z, d in ((.73, .12, .09), (-.70, -.22, .10), (.28, .70, .085), (-.45, .57, .075), (.52, -.55, .08), (-.73, .18, .065)):
        stone(x, z, d*.33, d)
    kids.append(blob("foot", [(0, 0, .66), (.50, .08, .20), (-.48, -.14, .20), (.2, .48, .20), (-.3, .4, .19), (.36, -.37, .18), (-.52, .12, .19)], 0, .018, "#9c9a93", .05))
    low = [box("floor", [0, -.5, 0], [3, 1, 3], "#9c9a93", mode="sub")]
    save("gravel_pile", "Low cone of gravel: a mound covered in rounded grey and tan stones, a few rolled off at the foot.",
         [L("Gravel", [grp("Heap", [grp("all", kids+low)], size=.97)], .92)])


@piece
def iceberg():
    rnd = random.Random(7)
    def peak(n, at, r, h, k, c, turn=0):
        x, y, z = at; kids = [box("block", P(0, h/2, 0), P(2.6*r, h, 2.6*r), c)]
        for i in range(k+3):
            a = 2*math.pi*i/(k+3)+turn+rnd.uniform(-.3, .3); rr = r*rnd.uniform(.72, 1.1); hh = h*rnd.uniform(.95, 1.18)
            nn = unit([hh*math.cos(a), rr, hh*math.sin(a)])
            kids.append(plane(f"face{i}", nn, [rr*math.cos(a), 0, rr*math.sin(a)], c, 3*h))
        for i in range(k):
            a = 2*math.pi*i/k+turn*2+rnd.uniform(-.3, .3)          # steeper cuts that break the faces into ledges
            nn = unit([math.cos(a), rnd.uniform(.05, .9), math.sin(a)]); t = rnd.uniform(.25, .7)
            q = [r*(1-t)*.82*math.cos(a), h*t, r*(1-t)*.82*math.sin(a)]
            kids.append(plane(f"chip{i}", nn, q, c, 3*h))
        return grp(n, kids, at=P(x, y, z))
    shelf = []
    def slab(n, pts, y0, y1, c, bev):
        cx = sum(p[0] for p in pts)/len(pts); cz = sum(p[1] for p in pts)/len(pts)
        kids = [box("block", P(cx, (y0+y1)/2, cz), P(7, y1-y0, 7), c)]
        for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
            nx, nz = b[1]-a[1], -(b[0]-a[0])
            if nx*(a[0]-cx)+nz*(a[1]-cz) < 0: nx, nz = -nx, -nz
            l = math.hypot(nx, nz); tilt = bev*rnd.uniform(.5, 1.4)
            kids.append(plane(f"side{i}", [nx/l, tilt, nz/l], [(a[0]+b[0])/2, (y0+y1)/2, (a[1]+b[1])/2], c, 9))
        return grp(n, kids)
    ICE, MID, DEEP, SNOW = "#e6f8ff", "#bde9fc", "#8fd0f2", "#fbfeff"
    shelf.append(slab("shelf", [(2.7, .5), (1.6, 1.85), (-.4, 2.1), (-2.2, 1.45), (-2.85, -.1), (-1.9, -1.65), (.3, -2.0), (2.2, -1.25)], 0, .42, DEEP, .35))
    shelf.append(slab("step", [(2.1, .3), (1.1, 1.45), (-.8, 1.6), (-2.1, .7), (-2.0, -.8), (-.4, -1.5), (1.5, -1.2)], .38, .72, MID, .45))
    body = [peak("shoulder", (-.6, .55, .3), 1.05, 2.05, 6, ICE, 1.1), peak("shoulder2", (.45, .55, -.1), 1.1, 2.4, 6, SNOW, 2.0), peak("main", (-.15, .55, -.15), 1.55, 3.05, 7, ICE), peak("top", (-.02, 1.85, -.2), .72, 1.85, 6, SNOW, .4),
            peak("right", (1.15, .55, .2), 1.0, 1.95, 6, MID, .2), peak("left", (-1.45, .5, .2), .85, 1.45, 6, ICE, .7),
            peak("front", (.3, .5, .85), .72, 1.1, 5, SNOW, .9), peak("back", (.55, .55, -.85), .8, 1.6, 5, ICE, .1)]
    lumps = [facet(f"chunk{i}", p, r, c, 12, rnd) for i, (p, r, c) in enumerate(
        [((-1.0, .72, 1.05), (.5, .42, .42), ICE), ((1.55, .7, -.6), (.55, .45, .5), SNOW), ((2.25, .38, .65), (.34, .3, .3), ICE), ((-2.2, .4, -.5), (.4, .34, .38), MID)])]
    save("iceberg", "Faceted iceberg: a tall white main peak among smaller ones on a two-step shelf of pale blue ice with slanting faces.",
         [L("Ice", shelf+body+lumps, .25, .05)])


@piece
def jade():
    def stone(g, c):
        return [ball("a", [-.004, .102, 0], P(.196+g, .104+g, .132+g), c), ball("b", [.040, .094, .006], P(.13+g, .090+g, .118+g), c, blend=.03),
                ball("t", [-.022, .126, -.004], P(.112+g, .096+g, .098+g), c, blend=.04)]
    kids = stone(0, "#3c9a58")
    rnd = random.Random(31)
    for j, (c, g, m, lo, hi) in enumerate((("#4cab68", .0008, 8, .05, .09), ("#368f52", .0012, 7, .04, .08))):
        where = []
        for i in range(m):
            yy = rnd.uniform(-.6, .9); a = i*2.4+j; q = math.sqrt(1-yy*yy)
            where.append(ball(f"w{i}", P(.09*q*math.cos(a), .112+.056*yy, .066*q*math.sin(a)), P(rnd.uniform(lo, hi), rnd.uniform(lo, hi)*.35, rnd.uniform(lo, hi)*.7), c,
                              rotate=P(rnd.uniform(-40, 40), rnd.uniform(0, 180), rnd.uniform(25, 60)), blend=.012 if i else 0))
        kids.append(grp(f"mottle{j}", stone(g, c)+[grp("where", where, mode="intersect")]))
    for i, (at, size, rot) in enumerate((((.01, .14, .05), (.11, .0032, .08), (0, 20, 34)), ((-.035, .12, .06), (.06, .0028, .07), (0, -10, -48)),
                                         ((.05, .10, .055), (.05, .0026, .07), (0, 30, 62)), ((-.01, .14, -.055), (.12, .003, .08), (0, 0, -28)), ((.0, .165, .0), (.10, .10, .0026), (0, 55, 0)))):
        kids.append(grp(f"vein{i}", stone(.0018, "#72bd86")+[box("slab", P(*at), P(*size), "#72bd86", rotate=P(*rot), mode="intersect")]))
    W, W2 = "#7a4526", "#935a32"
    wood = [lathe("foot", [0, .014, 0], [[.085, -.014], [.093, -.006], [.082, .004], [.074, .014]], W),
            cyl("waist", [0, .033, 0], .066, .014, W2, round=.3),
            lathe("cup", [0, .05, 0], [[.066, -.012], [.082, 0], [.086, .012]], W),
            ball("bed", [0, .117, 0], [.175, .12, .128], "#5c321c", mode="sub")]
    fold = lambda g: g
    save("jade", "Polished tumbled jade stone with pale veins, cradled on a low turned stand of dark wood.",
         [L("Jade", [grp("Stone", fold(kids))], .12), L("Wood", [grp("Stand", wood)], .45)])


@piece
def moss_rock():
    def rock(g, c):
        rnd = random.Random(12)
        return [facet("big", (-.05, .36, 0), (.74+g, .60+g, .58+g), c, 24, rnd, .72, .90),
                facet("side", (.36, .26, .12), (.46+g, .40+g, .44+g), c, 18, rnd, .68, .88),
                facet("low", (-.46, .20, .16), (.36+g, .30+g, .34+g), c, 16, rnd, .68, .88)]
    stone = rock(0, "#8d8c85")
    stone += [box("floor", [0, -.5, 0], [3, 1, 3], "#8d8c85", mode="sub")]
    MOSS = "#5f7f22"
    def area(n, blobs, c, g):
        return grp(n, [grp("coat", rock(g, c)), grp("where", [ball(f"w{i}", P(*p), P(*s), c, rotate=P(*q)) for i, (p, s, q) in enumerate(blobs)], mode="intersect")])
    moss = [area("cap", [((-.12, .86, -.04), (1.05, .52, .85), (0, 10, 8)), ((.22, .72, .22), (.56, .44, .6), (20, 0, -30)), ((-.52, .66, .1), (.4, .5, .42), (0, 0, 35)),
                         ((.1, .55, .46), (.2, .48, .34), (0, 0, 12)), ((.48, .53, .2), (.42, .3, .5), (0, 0, -20)), ((-.3, .7, -.35), (.46, .36, .34), (0, 30, 20)), ((.3, .66, -.3), (.5, .3, .36), (0, -30, -25))], MOSS, .036),
            area("foot", [((.62, .03, .36), (.55, .2, .5), (0, 30, 0)), ((-.2, .25, -.52), (.6, .55, .4), (0, 0, 25))], "#4d6c1c", .038),
            area("light", [((-.2, .93, .06), (.6, .24, .44), (0, -25, 6)), ((.28, .76, .3), (.3, .22, .3), (0, 0, -30)), ((-.5, .72, .2), (.22, .2, .22), (0, 0, 0))], "#83a32c", .048)]
    rnd = random.Random(3)
    for i, p in enumerate([(-.3, .86, .12), (.02, .9, -.1), (-.08, .86, .2), (.18, .82, .08), (-.46, .74, -.02), (-.3, .84, -.2), (.34, .66, .28), (.13, .6, .45), (.5, .56, .25), (.6, .08, .40), (-.4, .07, .40), (-.27, .06, .46), (-.52, .08, .34)]):
        moss.append(ball(f"tuft{i}", P(*p), P(rnd.uniform(.16, .24), rnd.uniform(.038, .055), rnd.uniform(.14, .2)), MOSS, blend=.05))
    moss.append(box("floor", [0, -.5, 0], [3, 1, 3], MOSS, mode="sub"))
    save("moss_rock", "Grey boulder of three faceted masses with a thick ragged cap of moss hugging its top and creeping up from the foot.",
         [L("Stone", [grp("Rock", [grp("all", stone)], size=.97)], .9), L("Moss", [grp("Cover", [grp("all", moss)], size=.97)], .95)])


def blob(n, lobes, y, h, c, blend=.06, bays=(), rd=0, grow=0, **k):
    kids = [cyl(f"lobe{i}", [x, y, z], r4(r+grow), 1.0, c, blend=blend if i else 0) for i, (x, z, r) in enumerate(lobes)]
    kids += [cyl(f"bay{i}", [x, y, z], r4(max(.01, r-grow)), 1.4, c, mode="sub", blend=blend*.8) for i, (x, z, r) in enumerate(bays)]
    kids.append(box("slice", [0, y+h/2, 0], [6, h, 6], c, mode="intersect"))
    return grp(n, kids, **k)


@piece
def mud_puddle():
    rnd = random.Random(21)
    OUTER, RIM, WET, SMOOTH = "#6e4c31", "#7d593a", "#543620", "#a47a4c"
    skirt = [(0, 0, .60), (.42, .10, .40), (-.46, -.06, .38), (-.18, .42, .28), (.24, -.44, .26), (.70, .24, .15), (-.74, .14, .17), (.56, -.26, .20),
             (-.50, -.42, .15), (.10, .56, .14), (-.40, .40, .12), (.84, -.04, .08), (-.02, -.64, .09)]
    basin = [(-.06, .02, .38), (.22, .06, .28), (-.30, -.04, .23), (.05, -.18, .22), (-.12, .22, .2)]
    kids = [blob("skirt", skirt, 0, .045, OUTER, .09, rd=.6)]
    for i in range(30):
        a = 2*math.pi*i/30+rnd.uniform(-.08, .08); x, z = math.cos(a)*(.57+rnd.uniform(-.05, .05))+.0, math.sin(a)*(.40+rnd.uniform(-.04, .04))
        d = rnd.uniform(.13, .24)
        kids.append(ball(f"bank{i}", P(x, .034, z), P(d*1.25, rnd.uniform(.07, .115), d*.8), rnd.choice([RIM, OUTER, "#8a6644"]), rotate=P(rnd.uniform(-8, 8), -math.degrees(a)-90, 0), blend=.035))
    kids.append(blob("hollow", basin, .026, .2, WET, .08, rd=.1, mode="sub"))
    kids.append(blob("slurry", basin, .006, .046, SMOOTH, .08, rd=.1, grow=.012))
    kids.append(ball("sheen", [-.13, .048, .07], [.30, .012, .13], "#c29a68", rotate=[0, 20, 0]))
    kids.append(ball("sheen2", [.17, .048, -.06], [.13, .012, .06], "#c29a68", rotate=[0, -15, 0]))
    for i, (x, z, d) in enumerate(((.16, .14, .13), (-.24, -.12, .08), (.30, -.06, .06))):
        kids.append(ball(f"clod_in{i}", P(x, .05, z), P(d, d*.45, d*.8), RIM))
    for i, (x, z, d) in enumerate(((.93, .26, .09), (-.90, -.24, .10), (-.66, .50, .07), (.52, -.60, .08), (.68, .48, .065), (-.28, -.66, .055), (.36, .66, .05), (-.96, .22, .055))):
        kids.append(ball(f"splash{i}", P(x*.92, d*.16, z*.92), P(d*1.3, d*.55, d), OUTER))
        kids.append(rod(f"tie{i}", (x*.92, .006, z*.92), (x*.45, .006, z*.45), .006, OUTER))
    kids.append(box("floor", [0, -.5, 0], [3, 1, 3], OUTER, mode="sub"))
    save("mud_puddle", "Splat of mud with a ragged lumpy bank round a shallow hollow of smooth pale slurry, clods and splashes about it.",
         [L("Mud", [grp("Puddle", kids)], .55)])


@piece
def puddle():
    BASE, EDGE, HI, DEEP = "#8cc4e4", "#b9def4", "#eefaff", "#76b2d8"
    lobes = [(0, 0, .46), (.40, .08, .30), (-.42, -.02, .32), (-.14, .32, .24), (.20, -.30, .28), (.62, .22, .14), (-.66, .12, .13),
             (.34, .36, .15), (-.34, -.36, .15), (.60, -.24, .11), (.50, -.06, .14)]
    bays = [(-.60, -.24, .12), (.02, -.66, .13), (.10, .62, .12), (-.52, .36, .13)]
    sheet = lambda n, c, g, y, h: blob(n, lobes, y, h, c, .09, bays, rd=.08, grow=g)
    kids = [sheet("water", BASE, 0, 0, .030),
            grp("rim", [sheet("outer", EDGE, 0, .004, .034), sheet("inner", EDGE, -.026, -.02, .2) | {"mode": "sub"}])]
    for i, (ro, w, c) in enumerate(((.34, .034, HI), (.23, .030, EDGE), (.12, .028, HI))):
        kids.append(grp(f"ripple{i}", [cyl("o", [0, .034, 0], ro, .014, c, round=.8), cyl("i", [0, .034, 0], ro-w, .06, c, mode="sub")], at=[.02, 0, .02]))
    kids.append(ball("drop_mid", [.02, .034, .02], [.06, .022, .06], HI))
    for i, (x, z, sx, sz, a) in enumerate(((-.46, -.08, .20, .045, 28), (.46, .20, .14, .04, -20))):
        kids.append(ball(f"glint{i}", P(x, .033, z), P(sx, .012, sz), HI, rotate=[0, a, 0]))
    def edge(a):
        ux, uz = math.cos(a), math.sin(a); t = 1.2
        while t > 0 and not (any(math.hypot(t*ux-x, t*uz-z) < r for x, z, r in lobes) and not any(math.hypot(t*ux-x, t*uz-z) < r for x, z, r in bays)): t -= .004
        return ux, uz, t
    for i, (deg, d) in enumerate(((188, .15), (222, .09), (-22, .16), (-55, .09), (14, .065), (128, .08))):
        ux, uz, t = edge(math.radians(deg)); q = t+d*.42; x, z = ux*q, uz*q
        kids.append(ball(f"drop{i}", P(x, .010, z), P(d*1.15, .052, d), BASE))
        kids.append(ball(f"drop_gl{i}", P(x-d*.16, .033, z-d*.1), P(d*.42, .012, d*.22), HI))
    kids.append(box("floor", [0, -.5, 0], [3, 1, 3], BASE, mode="sub"))
    save("puddle", "Flat blue puddle with a wavy outline of bays and lobes, a rounded rim, three ripple rings, glints and a few drops.",
         [L("Clear_glass", [grp("Water", [grp("all", kids)], size=.89)], .08, .1)])


@piece
def sand_pile():
    SAND, LIGHT, DARK = "#dcb775", "#e8c98c", "#d0a964"
    def cone(n, at, r, h, c, **k):
        pr = [(1.0, 0), (.82, .09), (.60, .29), (.40, .52), (.22, .76), (.09, .92), (0, 1)]
        return lathe(n, [at[0], at[1]+h/2, at[2]], [[r4(a*r), r4(b*h-h/2)] for a, b in pr], c, **k)
    kids = [cone("main", (-.08, 0, -.04), .66, .56, SAND), cone("shoulder", (.12, 0, .06), .50, .33, SAND, blend=.07),
            cone("spur", (-.34, 0, .14), .36, .24, SAND, blend=.06), cone("small", (.54, 0, .34), .30, .23, LIGHT, blend=.035)]
    kids.append(blob("skirt", [(-.08, -.04, .68), (.34, .2, .42), (-.55, .18, .25), (.62, .40, .24), (.30, -.42, .24), (-.45, -.42, .26), (.80, .18, .10), (-.78, -.1, .10), (-.12, .62, .15), (.2, -.68, .08)], 0, .022, "#d6b06c", .04, rd=.4))
    for i, (x, z, d) in enumerate(((-.80, .20, .07), (.80, .40, .06), (.50, -.46, .065), (-.51, .50, .055))):
        kids.append(ball(f"spill{i}", P(x, d*.15, z), P(d*1.5, d*.55, d*1.2), SAND))
        kids.append(rod(f"tie{i}", (x, .004, z), (x*.55, .004, z*.55), .0045, DARK))
    kids.append(box("floor", [0, -.5, 0], [3, 1, 3], SAND, mode="sub"))
    save("sand_pile", "Smooth pointed heap of sand with slumped shoulders, a smaller heap beside it and a thin ragged spread at the foot.",
         [L("Sand", [grp("Heap", [grp("all", kids)], size=.93)], .95)])


@piece
def seeds():
    rnd = random.Random(8)
    kids = [lathe("mound", [0, .0135, 0], [[.066, -.0135], [.055, -.007], [.032, .006], [0, .0135]], "#8a6a40")]
    prof = lambda x: max(0, .030*(1-(x/.072)**1.7))
    n = 0
    def seed(x, z, y, kind):
        nonlocal n
        L_, W_, H_, c, stripe = {"sun": (.019, .0095, .0055, "#5b5650", "#c9c0ac"), "pale": (.0165, .0095, .006, "#e6cf9c", None), "tan": (.0125, .0072, .0056, "#c9964f", None),
                                 "brown": (.012, .0082, .006, "#9a6b36", None), "flat": (.015, .011, .0042, "#dbb676", None)}[kind]
        a = rnd.uniform(0, 180); tilt = rnd.uniform(-16, 16); roll = rnd.uniform(-20, 20)
        body = [ball("body", [0, 0, 0], [L_, H_, W_], c)]
        if stripe: body.append(ball("stripe", [0, H_*.3, 0], P(L_*.82, H_*.55, W_*.3), stripe))
        kids.append(grp(f"seed{n}", body, at=P(x, y, z), rotate=P(roll, a, tilt))); n += 1
    kinds = ["tan"]*5+["pale"]*2+["brown"]*3+["sun"]*3+["flat"]*2
    seed(0, 0, .032, "pale")
    for r, m in ((.010, 6), (.020, 11), (.031, 16), (.043, 20), (.055, 22), (.066, 18)):
        for j in range(m):
            a = 2*math.pi*(j+rnd.uniform(-.3, .3))/m+r*60; x = r+rnd.uniform(-.003, .003)
            seed(x*math.cos(a), x*math.sin(a), max(.0028, prof(x)+.0015+rnd.uniform(-.0012, .0015)), rnd.choice(kinds))
    for x, z, k in ((.074, .016, "tan"), (-.071, -.022, "pale"), (.032, .069, "sun"), (-.046, .056, "brown"), (.052, -.052, "flat"), (-.076, .014, "tan")):
        seed(x, z, .0028, k)
    kids.append(box("floor", [0, -.05, 0], [.4, .1, .4], "#8a6a40", mode="sub"))
    save("seeds", "A real-size double handful of mixed seeds (tan grains, pale pumpkin, striped sunflower) in a low heap with a few strays.",
         [L("Plant", [grp("Heap", [grp("all", kids)], size=.31)], .7)])


@piece
def snow_pile():
    W, B = "#f4f8fc", "#e2ecf6"
    def m(n, at, r, h, c=W, **k):
        pr = [(1.0, 0), (.84, .17), (.58, .43), (.34, .68), (.15, .89), (0, 1)]
        return lathe(n, [at[0], h/2, at[2]], [[r4(a*r), r4(b*h-h/2)] for a, b in pr], c, **k)
    kids = [m("main", (-.04, 0, -.04), .66, .66), m("right", (.34, 0, .08), .46, .40, blend=.08), m("left", (-.40, 0, .12), .40, .33, blend=.07),
            m("front", (.02, 0, .36), .36, .26, blend=.07), m("back", (.10, 0, -.38), .40, .34, blend=.07)]
    for i, (p, s) in enumerate((((-.16, .42, .16), (.34, .22, .3)), ((.14, .36, .22), (.30, .2, .28)), ((.12, .46, -.12), (.26, .24, .26)), ((-.3, .24, .3), (.3, .18, .26)),
                                ((.46, .2, .24), (.28, .18, .24)), ((-.36, .3, -.18), (.3, .22, .28)), ((.3, .24, -.3), (.3, .2, .26)))):
        kids.append(ball(f"lump{i}", P(p[0]*.86, p[1]*.9, p[2]*.86), P(s[0]*1.08, s[1]*.72, s[2]*1.08), W, blend=.11))
    kids.append(blob("skirt", [(0, 0, .70), (.46, .2, .32), (-.52, .06, .30), (.1, .52, .24), (-.3, -.48, .24), (.42, -.40, .22), (.80, .06, .12), (-.82, -.12, .11), (-.42, .50, .14)], 0, .05, B, .05, rd=.7))
    for i, (x, z, d) in enumerate(((.84, .24, .12), (-.74, .38, .14), (.52, -.54, .11), (.36, .66, .10), (-.80, -.27, .08), (-.15, .75, .07))):
        kids.append(ball(f"clod{i}", P(x, d*.25, z), P(d*1.2, d*.75, d), W))
        kids.append(rod(f"tie{i}", (x, .006, z), (x*.55, .006, z*.55), .006, B))
    kids.append(box("floor", [0, -.5, 0], [3, 1, 3], B, mode="sub"))
    save("snow_pile", "Soft heap of snow with a rounded summit and slumped lumps on its sides, a thin ragged foot and a few clods.",
         [L("Snow", [grp("Heap", [grp("all", kids)], size=.93)], .7)])


@piece
def spider_web():
    BARK, BARK2, SILK = "#7a5538", "#6a4830", "#eef1f4"
    def stick(n, pts, c=BARK): return spl(n, pts, c)
    wood = [stick("left", [(-.27, 0, 0, .030), (-.34, .30, 0, .027), (-.45, .62, 0, .023), (-.50, .84, 0, .017)]),
            stick("right", [(.27, 0, 0, .031), (.37, .34, 0, .027), (.47, .68, 0, .022), (.38, 1.0, 0, .014)], BARK2)]
    for i, (a, b, r) in enumerate((((-.42, .53, 0), (-.27, .90, .01), .017), ((-.30, .16, 0), (-.41, .29, -.01), .013), ((-.48, .76, 0), (-.56, .86, .01), .012),
                                   ((.45, .62, 0), (.55, .83, .0), .017), ((.385, .385, 0), (.53, .47, .02), .014), ((.42, .84, 0), (.47, .93, -.01), .011), ((-.355, .355, 0), (-.29, .47, .02), .011))):
        wood.append(rod(f"twig{i}", a, b, r, BARK, cone=.45, rd=.4))
    cx, cy = .02, .50
    ends = [(-.305, .84), (-.04, .93), (.20, .975), (.42, .86), (.462, .66), (.425, .50), (.385, .385), (.315, .17), (.14, .10), (-.14, .09), (-.30, .17), (-.355, .36), (-.42, .53), (-.445, .66)]
    silk = []
    n = len(ends)
    for i, (x, y) in enumerate(ends): silk.append(rod(f"spoke{i}", (cx, cy, 0), (x, y, 0), .0062, SILK, rd=.5))
    for i, (a, b) in enumerate(zip(ends, ends[1:]+ends[:1])):
        silk.append(rod(f"frame{i}", (a[0], a[1], 0), (b[0], b[1], 0), .0062, SILK, rd=.8))
    for k, f in enumerate((.12, .23, .35, .47, .60, .73, .86)):
        for i, (a, b) in enumerate(zip(ends, ends[1:]+ends[:1])):
            pa = (cx+(a[0]-cx)*f, cy+(a[1]-cy)*f, 0); pb = (cx+(b[0]-cx)*f, cy+(b[1]-cy)*f, 0)
            mid = (cx+((pa[0]+pb[0])/2-cx)*.945, cy+((pa[1]+pb[1])/2-cy)*.945, 0)
            silk += [rod(f"ring{k}_{i}a", pa, mid, .0052, SILK, rd=.8), rod(f"ring{k}_{i}b", mid, pb, .0052, SILK, rd=.8)]
    silk.append(cyl("hub", [cx, cy, 0], .032, .014, SILK, axis="z", round=.6))
    save("spider_web", "Orb web of fourteen spokes and seven sagging rings stretched between two forked twigs standing on the ground.",
         [L("Wood", [grp("Sticks", [grp("all", wood)], size=.94)], .85), L("Silk", [grp("Web", [grp("all", silk)], size=.94)], .5)])


@piece
def thorn_branch():
    BARK, DARK, THORN, END = "#6f4a33", "#583824", "#d9b98c", "#c9a070"
    main = [(-.52, .045, .10), (-.30, .058, .03), (-.12, .075, -.06), (.07, .065, .02), (.24, .085, .04), (.38, .075, -.04), (.52, .095, -.05)]
    rr = [.045, .043, .040, .038, .034, .031, .028]
    wood = [spl("stem", [(*p, r) for p, r in zip(main, rr)], BARK)]
    wood.append(cyl("cut_end", [0, 0, 0], .044, .03, END, round=.15))
    d = unit([main[0][i]-main[1][i] for i in range(3)]); wood[-1] = grp("cut_end", [cyl("face", [0, 0, 0], .046, .04, END, round=.1), cyl("heart", [0, .02, 0], .018, .008, "#a87c50")], at=P(*main[0]), rotate=along(d))
    twigs = [[(-.14, .074, -.055), (-.06, .08, -.19), (-.08, .10, -.30)], [(.09, .068, .022), (.19, .06, .16), (.18, .05, .29)], [(.38, .078, -.04), (.45, .13, -.17), (.55, .15, -.20)]]
    for i, t in enumerate(twigs): wood.append(spl(f"twig{i}", [(*t[0], .026), (*t[1], .019), (*t[2], .012)], DARK if i == 1 else BARK))
    rnd = random.Random(5)
    def thorn(n, base, d, l, r=.019):
        d = unit(d); tip = add(base, mul(d, l))
        if tip[1] < .008: tip[1] = .008
        u = [tip[j]-base[j] for j in range(3)]; ln = math.sqrt(sum(x*x for x in u))
        wood.append(lathe(n, P(*add(base, mul(u, .5))), [[r4(r), r4(-ln/2)], [r4(r*.5), r4(-ln*.1)], [r4(r*.22), r4(ln*.22)], [.007, r4(ln/2)]], THORN, rotate=along(u)))
        wood.append(ball(n+"_root", P(*add(base, mul(d, .022))), [r*2.1]*3, "#a5744a"))
    path = main
    k = 0
    for i, (a, b) in enumerate(zip(path, path[1:])):
        t = unit([b[j]-a[j] for j in range(3)]); u = unit(cross(t, [0, 1, 0])); v = cross(u, t)
        for f, ang in ((.18, 30+i*105), (.70, 215+i*95)):
            p = [a[j]+(b[j]-a[j])*f for j in range(3)]
            q = [u[j]*math.cos(math.radians(ang))+v[j]*math.sin(math.radians(ang)) for j in range(3)]
            if q[1] < -.35: q = [q[0], -.1, q[2]]
            thorn(f"thorn{k}", p, add(q, mul(t, rnd.uniform(.2, .55))), rnd.uniform(.18, .23), .030); k += 1
    for i, tw in enumerate(twigs):
        thorn(f"tip{i}", tw[2], [tw[2][j]-tw[1][j] for j in range(3)], .12, .019)
        thorn(f"mid{i}", tw[1], [(-1)**i, .8, .4], .13, .022)
    wood.append(box("floor", [0, -.5, 0], [3, 1, 3], DARK, mode="sub"))
    save("thorn_branch", "Crooked brown branch with a sawn end, three side twigs and long pale thorns standing out all round.",
         [L("Wood", [grp("Branch", [grp("all", wood)], size=.97)], .85)])


def ivy_leaf(n, at, normal, down, s, c, vein):
    """Ivy leaf of height about s: three pointed lobes, hanging tip along `down`, its face to `normal`; local y is up to the stalk."""
    th = .030
    def lobe(nm, pts): return poly(nm, [(x*s, y*s) for x, y in pts], -th/2, th/2, c)
    kids = [lobe("tip", [(-.22, -.08), (-.05, -.60), (.05, -.60), (.22, -.08), (.10, .22), (-.10, .22)]),
            lobe("right", [(.0, -.14), (.56, -.16), (.57, -.06), (.26, .16), (.14, .36), (0, .24)]),
            lobe("left", [(.0, -.14), (-.56, -.16), (-.57, -.06), (-.26, .16), (-.14, .36), (0, .24)])]
    for i, (x, y) in enumerate(((0, -.52), (.48, -.11), (-.48, -.11))):
        kids.append(rod(f"vein{i}", (0, .16*s, th/2), (x*s*.84, y*s*.84, th/2), .0058, vein))
    return grp(n, kids, at=P(*at), rotate=facing(normal, mul(down, -1)))


@piece
def vine():
    rnd = random.Random(9)
    WOOD, CUT, SOIL = "#8a6038", "#b48a58", "#5a3d28"
    H = 1.85; PR = .06
    wood = [cyl("post", [0, H/2, 0], PR, H, WOOD, round=.06), cyl("cap", [0, H+.015, 0], PR*.9, .04, CUT, round=.4),
            grp("band", [cyl("o", [0, H-.09, 0], PR+.004, .016, "#5e3f26"), cyl("i", [0, H-.09, 0], PR-.012, .1, "#5e3f26", mode="sub")])]
    for i, a in enumerate((20, 140, 265)):
        x, z = math.cos(math.radians(a))*PR, math.sin(math.radians(a))*PR
        wood.append(box(f"crack{i}", P(x, .5+.45*i, z), [.012, .5, .012], "#5e3f26", mode="sub"))
    soil = [lathe("mound", [0, .045, 0], [[.34, -.045], [.29, -.012], [.16, .028], [0, .045]], SOIL)]
    for i, (x, z, d) in enumerate(((.20, .12, .09), (-.16, .18, .07), (-.22, -.08, .08), (.12, -.2, .07), (.25, -.06, .05))):
        soil.append(ball(f"clod{i}", P(x, .022, z), P(d, d*.55, d), "#6b4a30"))
    def helix(n, a0, turns, y0, y1, r0, r1, c, m=None, out=PR+.014):
        m = m or int(abs(turns)*5)+1; pts = []
        for i in range(m):
            f = i/(m-1); a = a0+turns*2*math.pi*f; rr = out+.004*math.sin(i*2.1)
            pts.append((rr*math.cos(a), y0+(y1-y0)*f, rr*math.sin(a), r0+(r1-r0)*f))
        return spl(n, pts, c), pts
    s1, p1 = helix("stem1", 1.2, 2.6, .02, 1.92, .024, .013, "#76803a")
    s2, p2 = helix("stem2", 4.3, -1.7, .02, 1.28, .019, .012, "#687332", out=PR+.02)
    stems = [s1, s2, spl("top_shoot", [(*p1[-1][:3], .013), (.10, 2.02, .08, .012), (.19, 2.04, .06, .01), (.20, 1.98, .02, .01)], "#8ca044")]
    leaf = []
    greens = ["#3f7a2a", "#4a8a2e", "#356b26", "#579634"]
    n = 0
    here, NUDGE = {}, {11, 27}
    def at_path(pts, f):
        i = min(len(pts)-2, int(f*(len(pts)-1))); g = f*(len(pts)-1)-i
        return [pts[i][j]+(pts[i+1][j]-pts[i][j])*g for j in range(3)]
    for pts, count, off in ((p1, 19, 0), (p2, 11, .5)):
        for k in range(count):
            f = (k+.6)/count; p = at_path(pts, f); a = math.atan2(p[2], p[0])+rnd.uniform(-.5, .5)
            o = [math.cos(a), 0, math.sin(a)]; side = [-o[2], 0, o[0]]; sg = 1 if k % 2 else -1
            y = p[1]+rnd.uniform(-.03, .05)
            young = y > 1.55
            s = rnd.uniform(.21, .28)*(1-.35*max(0, y-1.35))
            q = add([p[0], y, p[2]], mul(o, .09+rnd.uniform(0, .04)), mul(side, sg*.055))
            q[1] = max(q[1], .12)
            down = unit(add([0, -1, 0], mul(side, sg*.6), mul(o, .25)))
            normal = unit(add(o, [0, rnd.uniform(.25, .7), 0], mul(side, sg*.25)))
            c = rnd.choice(["#78b038", "#8cc044"]) if young else rnd.choice(greens)
            if n in NUDGE: s *= .93; q = add(q, mul(o, -.012))      # these left one-cell slivers for the validator
            here[n] = q
            d2 = sum(a_*b_ for a_, b_ in zip(down, normal)); down = unit([down[j]-d2*normal[j] for j in range(3)])
            stalk = add(q, mul(down, -.19*s))
            stems.append(rod(f"stalk{n}", p[:3], stalk, .010, "#76803a", rd=.8))
            leaf.append(ivy_leaf(f"leaf{n}", q, normal, down, s, c, "#b4d27a")); n += 1
    for i, p in enumerate(((.21, 1.975, .025), (.11, 2.04, .08))):
        leaf.append(ivy_leaf(f"bud{i}", add(list(p), [0, -.02, .02]), [.3*i, .5, 1], [.3, -1, 0], .085, "#8cc044", "#c4dc88"))
    for i, (f, sg) in enumerate(((.22, 1), (.52, -1), (.78, 1))):
        p = at_path(p1, f); a = math.atan2(p[2], p[0])+sg*.8; o = [math.cos(a), 0, math.sin(a)]
        q1 = add(p[:3], mul(o, .10), [0, .02, 0]); q2 = add(p[:3], mul(o, .16), [0, -.03, 0]); q3 = add(p[:3], mul(o, .13), [0, -.06, 0])
        stems.append(spl(f"tendril{i}", [(*p[:3], .011), (*q1, .01), (*q2, .01), (*q3, .01)], "#8ca044"))
    if "--where" in sys.argv: print(min(here, key=lambda i: math.dist(here[i], (-.2, .90, .10))))
    save("vine", "Ivy twining up a wooden post in two stems, with three-lobed veined leaves, curling tendrils and young light growth on top.",
         [L("Wood", wood, .85), L("Vine", stems, .75), L("Leaf", leaf, .6), L("Soil", soil, .95)])


@piece
def violet():
    S = 4.0        # built four times too big, shrunk by the group (stems would be too thick)
    rnd = random.Random(2)
    def V(*v): return mul(list(v), S)
    STEM = "#5f8a2c"
    soil = [lathe("mound", [0, .012*S, 0], [[.052*S, -.012*S], [.042*S, -.002*S], [.022*S, .008*S], [0, .012*S]], "#5a3d28")]
    for i, (x, z, d) in enumerate(((.03, .025, .016), (-.035, .012, .013), (.008, -.035, .014))):
        soil.append(ball(f"clod{i}", P(*V(x, .006, z)), P(*V(d, d*.6, d)), "#6b4a30"))
    leaves, flowers = [], []
    def heart(n, at, normal, tip, s, c):
        th = .0058*S
        kids = []
        for m in (1, -1):
            kids.append(ball(f"half{'r' if m > 0 else 'l'}", P(m*.19*s, .06*s, 0), P(.58*s, .76*s, th), c, rotate=P(0, 0, m*28)))
        kids.append(poly("point", [(-.43*s, -.04*s), (-.08*s, -.50*s), (.08*s, -.50*s), (.43*s, -.04*s), (.2*s, .14*s), (-.2*s, .14*s)], -th*.42, th*.42, c))
        kids.append(rod("rib", (0, .22*s, th*.36), (0, -.36*s, th*.36), .0013*S, "#93bc58"))
        for m in (1, -1):
            kids.append(rod(f"vein{m+1}", (0, .18*s, th*.36), (m*.29*s, .02*s, th*.36), .0011*S, "#93bc58"))
        return grp(n, kids, at=P(*at), rotate=facing(normal, mul(tip, -1)))
    specs = [(10, .066, .040, .046, "#3f7d30"), (62, .060, .052, .042, "#4f9038"), (118, .068, .036, .046, "#356e2a"), (170, .058, .060, .040, "#4f9038"),
             (225, .064, .045, .044, "#3f7d30"), (292, .062, .050, .042, "#356e2a"), (338, .052, .068, .038, "#57993c"), (92, .030, .050, .036, "#57993c"), (262, .032, .064, .034, "#4f9038")]
    for i, (a, r, y, s, c) in enumerate(specs):
        o = [math.cos(math.radians(a)), 0, math.sin(math.radians(a))]
        q = add(mul(o, r), [0, y, 0])
        down = unit(add(o, [0, -.35, 0])); normal = unit(add([0, 1, 0], mul(o, .45), [0, 0, .35]))
        d = sum(x*z for x, z in zip(down, normal)); down = unit([down[j]-d*normal[j] for j in range(3)])
        stalk = add(q, mul(down, -.22*s))
        leaves.append(spl(f"stalk{i}", [(*V(o[0]*.008, .004, o[2]*.008), .0105), (*V(o[0]*r*.35, y*.9, o[2]*r*.35), .01), (*V(*stalk), .01)], STEM))
        leaves.append(heart(f"leaf{i}", V(*q), normal, down, s*S*1.05, c))
    heads = [(-.052, .128, .014, -25, -12, "#7a4cc0"), (.004, .160, -.016, 4, -22, "#8b5ccc"), (.054, .140, .004, 28, -16, "#7040b4"),
             (-.014, .104, .048, -4, -6, "#8250c6"), (.062, .092, .030, 34, -2, "#8b5ccc"), (-.030, .150, -.022, -40, -18, "#7040b4")]
    for i, (x, y, z, yaw, pitch, c) in enumerate(heads):
        pet = []
        def petal(nm, ang, dist, w, h, col, zz=0):
            a = math.radians(ang)
            pet.append(ball(nm, P(*V(math.cos(a)*dist, math.sin(a)*dist, zz)), P(*V(h, w, .0062)), col, rotate=P(0, 0, ang)))
        light = "#9a70d8"
        petal("up_r", 62, .0135, .022, .027, c, -.0022); petal("up_l", 118, .0135, .022, .027, c, -.0022)
        petal("side_r", 4, .0135, .019, .026, c); petal("side_l", 176, .0135, .019, .026, c)
        petal("lip", 270, .0130, .026, .027, light, .0014)
        for j, ang in enumerate((248, 270, 292)):
            a = math.radians(ang); pet.append(rod(f"line{j}", V(0, -.002, .0040), V(math.cos(a)*.017, math.sin(a)*.017, .0046), .0009*S, "#3f1f78"))
        pet.append(ball("throat", P(*V(0, -.001, .0034)), P(*V(.0085, .0085, .006)), "#f4f0ff"))
        pet.append(ball("eye", P(*V(0, -.0012, .0062)), P(*V(.0055, .0062, .005)), "#f2b41c"))
        pet.append(cyl("calyx", P(*V(0, 0, -.006)), .0046*S, .008*S, STEM, axis="z", round=.5))
        flowers.append(grp(f"flower{i}", pet, at=P(*V(x, y, z)), rotate=P(pitch, yaw, 0)))
        back = V(x-math.sin(math.radians(yaw))*.008, y, z-math.cos(math.radians(yaw))*.008)
        flowers.append(spl(f"stem{i}", [(*V(x*.08, .006, z*.08), .0115), (*V(x*.45, y*.62, z*.45-.006), .01), (*V(x*.82, y+.012, z-.016), .01), (*back, .01)], STEM))
    small = lambda n, kids: [grp(n, [grp("big", kids)], size=1/S)]
    save("violet", "Clump of violets: six five-petal flowers with yellow eyes and dark throat lines nodding on thin stems above veined heart leaves.",
         [L("Soil", small("Soil", soil), .95), L("Leaf", small("Leaves", leaves), .7), L("Flower", small("Flowers", flowers), .6)])


@piece
def cassette():
    SH, SH2, DK, WH, OR, CREAM, TAPE, ST = "#33363c", "#44484f", "#1c1e22", "#eef0f2", "#ee7f26", "#f6efdc", "#6e4630", "#c4ccd4"
    W, H, T = .100, .064, .0110; cy = H/2
    shell = [rrect("case", W, H, .0045, -T/2, T/2, SH, at=(0, cy, 0))]
    shell += [rrect("face_step", W-.007, H-.008, .003, T/2-.0005, T/2+.0006, SH2, at=(0, cy, 0)), rrect("back_step", W-.007, H-.008, .003, -T/2-.0006, -T/2+.0005, SH2, at=(0, cy, 0))]
    shell.append(rrect("window", .058, .0165, .008, T/2-.0030, T/2+.01, DK, at=(0, .032, 0), mode="sub"))
    shell.append(poly("head_block", [(-.036, 0), (.036, 0), (.030, .0140), (-.030, .0140)], -T/2-.0016, T/2+.0016, SH2))
    for i, x in enumerate((-.021, -.0085, .0085, .021)):
        shell.append(cyl(f"head_hole{i}", [x, .0058, 0], .0026 if abs(x) > .01 else .0019, .04, DK, axis="z", mode="sub"))
    for i, x in enumerate((-.013, 0, .013)): shell.append(box(f"slot{i}", [x, 0, 0], [.0085, .007, .0055], DK, mode="sub"))
    for i, x in enumerate((-.019, .019)):
        shell.append(cyl(f"roll{i}", [x, .032, T/2-.0029], .0082 if x < 0 else .0074, .0008, TAPE, axis="z"))
        reel = [cyl("disc", [0, 0, 0], .0064, .0032, WH, axis="z", round=.15), cyl("bore", [0, 0, 0], .0040, .01, DK, axis="z", mode="sub"),
                box("tooth", [0, 0, .0001], [.0017, .0022, .0028], WH, repeat=rad(6, .0034, "z")), cyl("pit", [0, 0, -.0022], .0042, .0012, DK, axis="z")]
        shell.append(grp(f"reel{i}", reel, at=[x, .032, T/2-.0014]))
    shell.append(box("tape_edge", [0, .0235, T/2-.0028], [.030, .0016, .0010], TAPE))
    paper = [rrect("label", .086, .040, .0026, T/2+.0002, T/2+.0016, CREAM, at=(0, .0385, 0)),
             box("band", [0, .0325, T/2+.0012], [.086, .0285, .0010], OR),
             box("stripe", [0, .0225, T/2+.0016], [.086, .0030, .0006], "#f4bc2c"),
             rrect("opening", .058, .0165, .008, T/2-.01, T/2+.02, OR, at=(0, .032, 0), mode="sub"),
             box("line", [0, .0495, T/2+.0016], [.070, .0009, .0006], "#9a9282"), box("line2", [0, .0538, T/2+.0016], [.070, .0009, .0006], "#9a9282")]
    paper.append(grp("back_label", [rrect("plate", .072, .032, .003, -T/2-.0016, -T/2-.0002, CREAM, at=(0, .040, 0)), box("band", [0, .033, -T/2-.0015], [.072, .008, .0006], OR)]))
    steel = []
    for i, (x, y) in enumerate(((-.0447, .0590), (.0447, .0590), (-.0447, .0052), (.0447, .0052), (0, .0112))):
        for j, z in enumerate((T/2+.0010, -T/2-.0010)):
            if i == 4 and j == 1: continue
            zz = z if i < 4 else (T/2+.0018)
            steel.append(grp(f"screw{i}_{j}", [cyl("head", [0, 0, 0], .0024, .0016, ST, axis="z", round=.4), box("slot", [0, 0, .001 if j == 0 else -.001], [.0032, .0007, .0012], "#59616a", mode="sub"),
                                               box("slot2", [0, 0, .001 if j == 0 else -.001], [.0007, .0032, .0012], "#59616a", mode="sub")], at=P(x, y, zz)))
    save("cassette", "Audio cassette: dark shell with a lined cream and orange label, window with tape rolls and toothed white reels, raised head block with holes, five screws.",
         [L("Plastic", shell, .3), L("Paper", paper, .8), L("Steel", steel, .3, .8)])


@piece
def thermometer():
    CREAM, EDGE, GL, RED, INK = "#f1e6c8", "#d8c49a", "#dff1fa", "#d62f28", "#35302c"
    H = .30; F = .008
    wood = [rrect("board", .088, H, .036, -.008, F, CREAM, at=(0, H/2, 0)),
            rrect("field", .070, H-.020, .028, F-.0014, F+.02, EDGE, at=(0, H/2, 0), mode="sub"),
            rrect("inner", .064, H-.028, .026, F-.004, F, CREAM, at=(0, H/2, 0)),
            cyl("hang_hole", [0, H-.020, 0], .0062, .06, "#8a7450", axis="z", mode="sub")]
    glass = [rod("tube", (0, .066, F+.001), (0, .252, F+.001), .0095, GL, rd=1), ball("bulb_glass", [0, .050, F+.001], [.034, .040, .022], GL)]
    plastic = [ball("bulb", [0, .050, F+.008], [.025, .030, .016], RED), rod("column", (0, .056, F+.0095), (0, .170, F+.0095), .0040, RED, rd=1),
               rod("empty", (0, .172, F+.0096), (0, .246, F+.0096), .0017, "#c8b9a8", rd=1),
               ball("shine", [-.0046, .055, F+.0152], [.0045, .008, .003], "#ffb4ac")]
    for i, (y, col) in enumerate(((.078, "clip_low"), (.232, "clip_high"))):
        plastic.append(rrect(col, .030, .009, .003, F-.002, F+.0125, "#c9a24a", at=(0, y, 0)))
    for side, x in (("l", -.0205), ("r", .0205)):
        plastic.append(box(f"tick_{side}", [x, .159, F-.0002], [.0095, .0022, .0014], INK, repeat=lin(1, 15, 1, 0, .0096, 0)))
        plastic.append(box(f"long_{side}", [x*1.1, .159, F-.0001], [.0140, .0026, .0014], INK, repeat=lin(1, 4, 1, 0, .048, 0)))
    save("thermometer", "Wall thermometer: a cream board with a raised rim and hanging hole, glass tube and bulb with red column held by two brass-coloured clips, degree marks.",
         [L("Wood", wood, .6), L("Clear_glass", glass, .08, .1), L("Plastic", plastic, .35)])


@piece
def blow_torch():
    BLUE, BLUE2, BR, BR2, STL, BLK = "#1f6fc0", "#175a9e", "#c99a3e", "#a87c28", "#aab2ba", "#2a2c30"
    R_ = .056
    can = [lathe("body", [0, .1015, 0], [[.049, -.0915], [.055, -.087], [R_, -.08], [R_, .048], [.052, .066], [.040, .083], [.022, .0915]], BLUE),
           cyl("foot", [0, .006, 0], .0535, .012, BLUE2, round=.3), cyl("chime", [0, .016, 0], .058, .007, BLUE2, round=.6),
           cyl("collar", [0, .190, 0], .024, .012, BLUE2, round=.3)]
    label = [grp("weld", [cyl("o", [0, .082, 0], R_+.0016, .006, "#2a80d0", round=.5), cyl("i", [0, .082, 0], R_-.004, .05, "#2a80d0", mode="sub")]),
             grp("shoulder_line", [cyl("o", [0, .150, 0], R_+.0012, .004, "#2a80d0"), cyl("i", [0, .150, 0], R_-.004, .05, "#2a80d0", mode="sub")])]
    brass = [cyl("seat", [0, .200, 0], .020, .014, BR2, round=.2), S_hex("nut", (0, .213, 0), .022, .014, BR),
             cyl("valve", [0, .232, 0], .0155, .030, BR, round=.15), S_hex("top_nut", (0, .249, 0), .016, .010, BR2),
             cyl("spindle", [.020, .230, 0], .007, .026, BR2, axis="x"),
             cyl("wheel", [.037, .230, 0], .0215, .010, BR, axis="x", round=.25),
             grp("knurl", [box("tooth", [0, 0, 0], [.0104, .006, .006], BR, repeat=rad(12, .0215, "x"))], at=[.037, .230, 0]),
             cyl("hub", [.044, .230, 0], .007, .006, BR2, axis="x", round=.3),
             spl("pipe", [(0, .252, 0, .0105), (0, .282, 0, .0105), (-.010, .300, 0, .0105), (-.030, .318, 0, .0105)], BR),
             cyl("air_ring", [0, .259, 0], .0130, .007, BR2, round=.3)]
    d = unit([-.66, .62, 0]); a = [-.026, .314, 0]
    q = lambda t: add(a, mul(d, t))
    brass += [rod("neck", q(0), q(.020), .0135, BR2, rd=.2), rod("burner", q(.016), q(.094), .0190, BR, rd=.08), rod("lip", q(.086), q(.096), .0210, BR2, rd=.3),
              rod("bore", q(.060), q(.12), .0140, "#3a2c14", rd=0, mode="sub"),
              cyl("air_hole", P(*q(.030)), .0048, .06, "#3a2c14", axis="z", mode="sub"), cyl("air_hole2", P(*q(.046)), .0048, .06, "#3a2c14", axis="z", mode="sub")]
    steel = [rod("jet", q(.056), q(.074), .0075, STL), cyl("valve_ball", [-.0170, .230, 0], .006, .010, STL, axis="x", round=.4)]
    plastic = [cyl("cap", [.0485, .230, 0], .0105, .007, BLK, axis="x", round=.3), cyl("base_ring", [0, .0045, 0], .0548, .009, BLK, round=.4),
               cyl("seal", [0, .1975, 0], .0215, .005, BLK, round=.3)]
    save("blow_torch", "Gas blow torch: blue bottle with domed shoulder and foot rim, brass valve with toothed hand wheel, bent pipe and burner tube with air holes; unlit.",
         [L(nm, [grp("g", [grp("all", sh)], size=.96)], ro, me) for nm, sh, ro, me in (("Painted_steel", can, .3, .3), ("Label", label, .5, 0), ("Brass", brass, .3, .9), ("Steel", steel, .35, .9), ("Plastic", plastic, .5, 0))],
         sockets={"flame": {"for": "fire", "at": P(*mul(q(.094), .96)), "dir": P(*d), "size": .025}})


def S_hex(n, at, r, h, c):
    return {"name": n, "brush": "polygon", "at": P(*at), "size": P(2*r, h, 2*r), "color": c, "points": 6, "round": 0, "blend": 0}


@piece
def cement_bag():
    PAP, PAP2, PAP3, GREY, THREAD = "#c3a477", "#b09064", "#d0b589", "#85847f", "#efe9da"
    side = [(.052, 0), (.076, .022), (.090, .11), (.092, .30), (.080, .44), (.050, .535), (.012, .582)]
    front = [(-.178, 0), (.178, 0), (.196, .09), (.188, .34), (.197, .600), (-.197, .600), (-.188, .34), (-.196, .09)]
    def body(g, c):
        zy = [(z+g, y) for z, y in side]+[(-z-g, y) for z, y in side[::-1]]
        return [grp("profile", [grp("turned", [poly("side", zy, -.215, .215, c)], rotate=[0, 90, 0])]),
                grp("outline", [box("wide", [0, .30, 0], [.392+2*g, .6, .3], c),
                                cyl("waist_r", [.975+g*.5, .25, 0], .785, .4, c, axis="z", mode="sub"), cyl("waist_l", [-.975-g*.5, .25, 0], .785, .4, c, axis="z", mode="sub")], mode="intersect")]
    paper = [grp("sack", body(0, PAP)),
             rrect("top_hem", .398, .040, .004, -.014, .014, PAP3, at=(0, .578, 0)),
             rrect("foot_fold", .356, .016, .004, -.057, .057, PAP2, at=(0, .008, 0))]
    for i, x in enumerate((-.14, -.07, .0, .07, .14)):
        paper.append(box(f"crimp{i}", [x, .590, 0], [.006, .030, .05], PAP2, mode="seam", blend=.004))
    for i, (x, y, a, l) in enumerate(((-.135, .475, 38, .12), (.135, .468, -36, .11), (-.14, .085, -30, .09), (.145, .10, 34, .08))):
        paper.append(box(f"crease{i}", [x, y, .0], [l, .006, .3], PAP2, rotate=[0, 0, a], mode="seam", blend=.005))
    cement = [grp("fill", body(-.007, GREY)), box("fill_top", [0, .8, 0], [1, .5, 1], GREY, mode="sub")]
    pr = [grp(f"band_{n}", body(.0022, GREY)+[box("range", [0, y, 0], [.30, h, .4], GREY, mode="intersect")]) for n, y, h in (("top", .455, .075), ("low", .095, .062))]
    pr.append(grp("band_mid", body(.0022, "#a8906a")+[box("range", [0, .140, 0], [.30, .008, .4], "#a8906a", mode="intersect")]))
    tape = [rod("seam_thread", (-.196, .566, .0262), (.196, .566, .0262), .0030, THREAD), rod("seam_back", (-.196, .566, -.0262), (.196, .566, -.0262), .0030, THREAD)]
    for i in range(24):
        x = -.184+i*.016
        for m, z in ((1, .0274), (-1, -.0274)):
            tape.append(rod(f"stitch{i}_{m+1}", (x-.0055, .556, z+m*.0008), (x+.0055, .576, z-m*.0012), .0036, THREAD))
    for m in (1, -1):
        tape += [ball(f"knot{m+1}", [m*.198, .566, 0], [.022, .018, .034], THREAD),
                 rod(f"tail{m+1}a", (m*.200, .566, .004), (m*.214, .510, .012), .0036, THREAD, rd=.9), rod(f"tail{m+1}b", (m*.200, .566, -.002), (m*.207, .500, -.010), .0036, THREAD, rd=.9),
                 ball(f"fray{m+1}a", [m*.215, .506, .012], [.010, .020, .010], THREAD), ball(f"fray{m+1}b", [m*.208, .496, -.010], [.010, .020, .010], THREAD)]
    save("cement_bag", "Full paper sack of cement standing upright: bulging belly, crimped top sewn with white thread and knotted ends, two plain grey bands, creases at the corners.",
         [L("Cement", cement, .95), L("Paper", paper, .85), L("Print", pr, .8), L("Tape", tape, .7)])


@piece
def ratchet():
    CH, CH2, DK, RED, RED2 = "#c9d0d8", "#a9b2bc", "#4a525c", "#d0362c", "#a82820"
    hx = -.090; y = .0125
    steel = [cyl("head", [hx, y, 0], .033, .024, CH, round=.22),
             poly_y("neck", [(hx+.008, -.026), (hx+.066, -.0095), (hx+.066, .0095), (hx+.008, .026)], .005, .020, CH),
             rod("shaft", (hx+.060, y, 0), (.030, y, 0), .0095, CH, rd=.2),
             rod("collar", (.022, y, 0), (.032, y, 0), .0130, CH2, rd=.3), rod("collar2", (.035, y, 0), (.040, y, 0), .0125, CH, rd=.3),
             rod("end", (.122, y, 0), (.134, y, 0), .0130, CH2, rd=.3),
             cyl("eye", [.141, .0065, 0], .0135, .012, CH, round=.3), cyl("eye_hole", [.143, .0065, 0], .0060, .05, DK, mode="sub"),
             cyl("face", [hx, .0252, 0], .0255, .0030, CH2, round=.2),
             cyl("screw1", [hx+.0145, .0268, .013], .0040, .003, DK, round=.3), cyl("screw2", [hx+.0145, .0268, -.013], .0040, .003, DK, round=.3),
             box("drive", [hx-.004, .034, 0], [.0170, .018, .0170], CH, round=.12), ball("detent", [hx-.004, .034, .0085], [.0065]*3, DK),
             grp("lever", [cyl("pivot", [0, 0, 0], .0065, .006, DK, round=.3), box("tab", [.009, 0, 0], [.018, .005, .0070], DK, round=.4)], at=[hx+.022, .0272, 0]),
             cyl("release", [hx-.004, .000, 0], .010, .004, DK, round=.4)]
    plastic = [rod("grip", (.040, y, 0), (.122, y, 0), .0125, RED, rd=.25)]
    for i, x in enumerate((.050, .112)):
        plastic.append(grp(f"band{i}", [cyl("o", [x, y, 0], .0138, .008, RED2, axis="x", round=.4), cyl("i", [x, y, 0], .010, .05, RED2, axis="x", mode="sub")]))
    for i, a in enumerate((0, 90, 180, 270)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        plastic.append(rod(f"flute{i}", (.060, y+c*.0135, s*.0135), (.102, y+c*.0135, s*.0135), .0030, RED2, rd=1, mode="sub"))
    save("ratchet", "Chrome ratchet wrench lying flat: round head with face plate, screws, reversing lever and square drive with ball detent, tapered neck, ringed shaft, fluted red grip and hanging eye.",
         [L("Steel", steel, .22, .85), L("Plastic", plastic, .4)])


def poly_y(n, pts, y0, y1, c):
    """Convex outline [(x, z)] extruded from y0 to y1."""
    g = poly("flat", [(x, z) for x, z in pts], -y1, -y0, c)
    return grp(n, [g], rotate=[90, 0, 0])


for n in ([a for a in sys.argv[1:] if not a.startswith("--")] or OUT): OUT[n]()
