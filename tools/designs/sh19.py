"""SH19: First Nations architecture from reference sheets (roof hatch, fittings, fence, carved stone, house front, lean-to; houses, sheds, racks, docks).
Usage: python tools/designs/sh19.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, frame

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "first_nations/architecture/"+p; FUN[t] = fn; return fn
    return f
def M(m, **k): return {"material": m, **k}
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, "setting": ["town", "home"], **k}
def r4(v): return round(float(v), 4)
def sin(a): return math.sin(math.radians(a))
def cos(a): return math.cos(math.radians(a))
def walls(x): return {"left": {"joins": "wall", "at": [-x, 0, 0], "dir": [-1, 0, 0]}, "right": {"joins": "wall", "at": [x, 0, 0], "dir": [1, 0, 0]}}
CED = ["#a4653c", "#955a31", "#b0764c", "#9c6238"]
AGED = ["#8a6244", "#7a553a", "#96704f", "#836041"]
CD, CL_, GAP, ROPE = "#6b3d22", "#bd8456", "#3f2413", "#c0a06a"
END, ENDD = "#c99a6c", "#a5774c"
ST, ST_L, ST_D = "#8f8d84", "#a3a196", "#6f706a"
BLK, RED, TEAL, CRM = "#26231f", "#a33529", "#4a8f80", "#d9b97e"
CEDAR = M("cedar", finish=["carved"]); RM = M("rope"); SM = M("stone")

def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, R([(x0+x1)/2, (y0+y1)/2, (z0+z1)/2]), R([x1-x0, y1-y0, z1-z0]), c, round=rd, **k)
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}

def log(n, a, b, r, c, ends=True, rd=.08):
    """A log from a to b with light cut ends showing a ring."""
    out = [rod(n, a, b, r, c, rd)]
    if ends:
        d = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(x*x for x in d)); u = [x/l for x in d]
        for i, (p, s) in enumerate(((a, -1), (b, 1))):
            at = lambda t: [p[k]+s*u[k]*t for k in range(3)]
            out += [rod(f"{n}e{i}", at(-.03), at(.006), r*.84, END, 0), rod(f"{n}r{i}", at(-.03), at(.011), r*.52, ENDD, 0)]
    return out
def wrap(n, c, axis, r, w=.035, m=3, col=ROPE):
    """Cord lashing: m turns round a bar of radius r that runs along axis, centred on c."""
    i = "xyz".index(axis); out = []
    for k in range(m):
        p = list(c); p[i] += (k-(m-1)/2)*w*.95
        out.append(cyl(f"{n}{k}", R(p), r+w*.55, w, col if k % 2 == 0 else "#a98a58", axis=axis, round=.55))
    return out
def cross_tie(n, c, s, r=.022, col=ROPE, axis="z"):
    """Two crossed cords over a joint, facing +z (or x)."""
    x, y, z = c
    if axis == "z": return [rod(n+"a", (x-s, y-s, z), (x+s, y+s, z), r, col, 1), rod(n+"b", (x-s, y+s, z), (x+s, y-s, z), r, col, 1)]
    if axis == "x": return [rod(n+"a", (x, y-s, z-s), (x, y+s, z+s), r, col, 1), rod(n+"b", (x, y+s, z-s), (x, y-s, z+s), r, col, 1)]
    return [rod(n+"a", (x-s, y, z-s), (x+s, y, z+s), r, col, 1), rod(n+"b", (x-s, y, z+s), (x+s, y, z-s), r, col, 1)]

def stone(n, at, size, seed, col=None, cuts=9):
    rn = random.Random(seed); c = col or [ST, ST_D, ST_L][rn.randrange(3)]; w, h, d = size
    k = [ball("rock", [0, 0, 0], R([w*1.16, h*1.16, d*1.16]), c)]
    for j in range(cuts):
        v = [rn.uniform(-1, 1), rn.uniform(-.6, 1), rn.uniform(-1, 1)]; l = math.sqrt(sum(x*x for x in v)) or 1; v = [x/l for x in v]
        e = .5*math.sqrt(sum((v[i]*size[i])**2 for i in range(3)))*rn.uniform(.92, 1.02); big = max(size)*2
        k.append(box(f"cut{j}", R([v[i]*(e+big/2) for i in range(3)]), R([big]*3), c, rotate=frame(v, (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0)), mode="sub"))
    return grp(n, k, at=R(at))

def boards(n, x0, x1, y0, y1, z0, z1, seed, w=.3, pal=CED, jit=.0, adze=True, faces=(1,), gap=.012, axis="x"):
    """Upright split boards side by side from x0 to x1 (axis 'z': the wall runs along z, x0..x1 are z and z0..z1 are x)."""
    rn = random.Random(seed); m = max(1, round((x1-x0)/w)); ws = [rn.uniform(.8, 1.2) for _ in range(m)]; k = (x1-x0)/sum(ws); x = x0; out = []
    def b(nm, ax0, ax1, by0, by1, bz0, bz1, c, **kw):
        return bx(nm, ax0, ax1, by0, by1, bz0, bz1, c, **kw) if axis == "x" else bx(nm, bz0, bz1, by0, by1, ax0, ax1, c, **kw)
    for i, q in enumerate(ws):
        q *= k; c = pal[(i+rn.randrange(2)) % len(pal)]; t = (z1-z0)*(1 if i % 2 else .82); zc = (z0+z1)/2
        out.append(b(f"{n}{i}", x+(gap/2 if i else 0), x+q-(gap/2 if i < m-1 else 0), y0, y1+(rn.uniform(-jit, jit) if jit else 0), zc-t/2, zc+t/2, c, rd=.0))
        x += q
    out.append(b(n+"core", x0, x1, y0+.01, y1-max(jit, .01), (z0+z1)/2-(z1-z0)*.2, (z0+z1)/2+(z1-z0)*.2, GAP))
    if adze:
        x = x0; sc = []
        for i, q in enumerate(ws):
            q *= k
            for s in faces:
                zf = (z0+z1)/2+s*((z1-z0)*(1 if i % 2 else .82)/2+.012)
                ny = max(1, int((y1-y0-.3)/.55)); cx = x+q*rn.uniform(.35, .65)
                for j in range(ny):
                    yy = y0+.28+j*.55+rn.uniform(-.09, .09)
                    sc.append(b(f"a{i}{j}{s}", cx-min(.06, q*.28), cx+min(.06, q*.28), yy-.11, yy+.11, zf-.016, zf+.016, "#8c5432", rd=.9, mode="sub"))
            x += q
        out += sc
    return grp(n, out)

def slope(n, p0, p1, x0, x1, seed, rows=1, w=.3, t=.05, pal=AGED, lift=3.5, jit=.06, turn=False, bed=GAP):
    """A roof slope of boards: from p0 = (z, y) to p1 = (z, y) (under side), x0..x1 wide, in `rows` overlapping courses.
    turn: the slope runs along x instead (p = (x, y), x0..x1 are z)."""
    (za, ya), (zb, yb) = sorted([p0, p1]); ang = math.degrees(math.atan2(ya-yb, zb-za)); ln = math.hypot(zb-za, yb-ya)
    rn = random.Random(seed); down = 1 if ya < yb else -1          # which local z end is the eave
    low_z = -down*ln/2
    kids = []; rl = ln/rows
    for r_ in range(rows):
        s = (r_+.5)*rl                                              # from the eave
        zc = low_z+down*s
        m = max(1, round((x1-x0)/w)); st = (x1-x0)/m; off = (r_ % 2)*.5
        for i in range(m):
            e = rn.uniform(0, jit) if r_ == 0 else rn.uniform(-.02, .02)
            l = rl+(.10 if rows > 1 else 0)+e
            c = pal[(i*3+r_+rn.randrange(2)) % len(pal)]
            y = t/2+(.0 if i % 2 else t*.35)
            kids.append(box(f"b{r_}_{i}", R([x0+st*(i+.5), y, zc-down*e/2]), R([st-.012 if bed == GAP else st+.004, t, l]), c, rotate=[r4(down*lift if rows > 1 else 0), 0, 0], round=.04))
    if bed == GAP: kids.append(bx("bed", x0+.02, x1-.02, -.005, t*.55, -ln/2+.03, ln/2-.03, GAP))
    else: kids.append(box("seams", [0, 0, 0], [.012, .05, ln+.4], CD, mode="sub", repeat=lin(max(2, round((x1-x0)/w))-1, 1, 1, (x1-x0)/max(1, round((x1-x0)/w)), 0, 0)))
    g = grp(n, kids, at=R([0, (ya+yb)/2, (za+zb)/2]), rotate=R([ang, 0, 0]))
    if turn: return grp(n+"_t", [g], rotate=[0, 90, 0]) if False else turned_z(n+"_t", [g])
    return g
def turned_z(n, kids):
    """Turn content built along z-slopes so that it slopes along x: (x, z) -> (z, -x)."""
    return grp(n, [grp("turn", kids, rotate=[0, 90, 0])])
def at_slope(p0, p1, s, up=0.0):
    """(z, y) at distance s from p0 toward p1, `up` off the slope (toward +y)."""
    d = (p1[0]-p0[0], p1[1]-p0[1]); l = math.hypot(*d); u = (d[0]/l, d[1]/l); nn = (-u[1], u[0])
    if nn[1] < 0: nn = (-nn[0], -nn[1])
    return (p0[0]+u[0]*s+nn[0]*up, p0[1]+u[1]*s+nn[1]*up)


# ================================================================ PART 1
@design("roofs/hatch_roof")
def hatch_roof():
    W = .80; eave, ridge = (.55, .06), (-.50, 1.02); ln = math.hypot(1.05, .96); A = math.degrees(math.atan2(.96, 1.05))
    hs0, hs1, hx = .34, 1.02, .34
    roof = slope("shingles", eave, ridge, -W, W, 3, rows=4, w=.2, t=.045, pal=CED, lift=4, jit=.03)
    c, y = at_slope(eave, ridge, (hs0+hs1)/2, .03)
    hole = grp("hole", [box("h", [0, 0, 0], [2*hx, .7, hs1-hs0], GAP)], at=R([0, y, c]), rotate=R([A, 0, 0]), mode="sub")
    wood = [grp("roof", [roof, hole])]
    def on(n, s, up, size, col, x=0, **k):
        z, y = at_slope(eave, ridge, s, up); return box(n, R([x, y, z]), R(size), col, rotate=R([A, 0, 0]), **k)
    for x in (-1, 1):
        wood.append(on(f"curb{x}", (hs0+hs1)/2, .085, [.07, .09, hs1-hs0+.14], CL_, x=x*(hx+.035)))
        wood.append(on(f"rafter{x}", ln/2, -.04, [.09, .10, ln-.04], CD, x=x*(W-.075)))
        wood.append(bx(f"sill{x}", x*(W-.12)-.045, x*(W-.12)+.045, 0, .10, -.55, .50, CD))
        wood.append(bx(f"post{x}", x*(W-.12)-.05, x*(W-.12)+.05, 0, .93, -.53, -.43, CD))
        wood.append(rod(f"brace{x}", (x*(W-.12), .12, -.46), (x*(W-.12), .55, .02), .04, "#8a5130"))
    wood += [on("curb_low", hs0-.035, .085, [2*hx+.14, .09, .07], CL_), on("curb_top", hs1+.035, .085, [2*hx+.14, .09, .07], CL_),
             bx("ridge_cap", -W-.04, W+.04, .99, 1.09, -.58, -.45, "#96592f", .1), bx("back_rail", -W+.08, W-.08, .34, .43, -.52, -.45, CD), bx("back_sill", -W+.08, W-.08, 0, .10, -.54, -.44, CD)]
    # flap, hinged at the upper edge of the hole, standing open
    z, y = at_slope(eave, ridge, hs1+.02, .14); tilt = -110; fl = .74
    flap = [bx("core", -.38, .38, -.02, .02, .01, fl-.01, "#96592f")]
    flap += [bx(f"p{i}", -.38+i*.19+.006, -.38+(i+1)*.19-.006, -.035, .035, 0, fl, CED[i % 4]) for i in range(4)]
    flap += [bx("batten_lo", -.41, .41, -.065, -.02, .10, .18, CD), bx("batten_hi", -.41, .41, -.065, -.02, fl-.13, fl-.05, CD), bx("lip", -.43, .43, -.05, .055, fl-.05, fl+.03, CL_),
             bx("handle", -.05, .05, -.05, .08, fl-.02, fl+.06, "#d8b58a", .3)]
    lid = [grp("flap", flap, at=R([0, y, z]), rotate=[tilt, 0, 0])]
    fz, fy = at_slope(eave, ridge, hs0+.36, .12)
    tz, ty = z+.42*cos(tilt), y-.42*sin(tilt)
    lid.append(rod("prop", (-.29, fy, fz), (-.29, ty, tz+.05), .028, "#c89a68"))
    about = ("Mass: a small single roof slope of four courses of short split cedar shingles on two triangular side frames with sill, back post and brace, a ridge board on top. Cut: a square hatch through the shingles, framed by a curb. Moving: a plank flap with battens hinged at the upper edge of the hole, standing open on a prop stick.")
    return about, tags("hatch", ["roof hatch", "smoke hatch", "smoke hole", "trap door", "skylight"], "roof", {"Wood": CEDAR, "Wood_flap": CEDAR},
                       parts={"flap": {"layers": ["Wood_flap"], "joint": "hinge", "pivot": R([0, y, z]), "axis": [1, 0, 0]}},
                       sockets={"smoke": {"for": "smoke", "at": R([0, at_slope(eave, ridge, .68, .05)[1], at_slope(eave, ridge, .68, .05)[0]]), "size": .5}}), \
        [L("Wood", wood, .82), L("Wood_flap", lid, .82)]


@design("interior/partition_slatted")
def partition_slatted():
    W, H = 1.80, 1.90; px = W/2-.06
    wood = []
    for s in (-1, 1):
        wood += [bx(f"post{s}", s*px-.065, s*px+.065, .05, H, -.065, .065, "#96592f", .08), bx(f"cap{s}", s*px-.05, s*px+.05, H-.01, H+.035, -.05, .05, END, .1),
                 bx(f"foot{s}", s*px-.08, s*px+.08, 0, .11, -.30, .30, CD, .12), bx(f"foot_pad{s}", s*px-.085, s*px+.085, .10, .14, -.13, .13, "#8a5130", .2),
                 cyl(f"peg{s}", [s*px, 1.03, .068], .022, .025, END, axis="z")]
    wood += [bx("rail_top", -px, px, H-.20, H-.09, -.045, .045, "#a4653c", .08), bx("rail_mid", -px, px, .98, 1.08, -.055, .055, "#8a5130", .08),
             bx("rail_low", -px, px, .16, .27, -.05, .05, "#8a5130", .08), boards("panel", -px+.05, px-.05, .26, .99, -.028, .028, 7, w=.16, adze=False, gap=.012),
             grp("slats", [cyl("slat", [0, 1.39, 0], .022, .66, "#a96a3e")], repeat=lin(14, 1, 1, (2*px-.14)/14, 0, 0))]
    about = ("Mass: a free standing screen between two square posts on cross feet: a lower panel of narrow split cedar boards between a foot and a middle rail, above it a row of round slats up to the top rail. Pegged joints. Mirror-like.")
    return about, tags("partition", ["room divider", "screen", "slatted screen", "wooden partition", "panel"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .8)]


@design("floors/floor_logs")
def floor_logs():
    n, p, ln = 5, .34, 1.80; rn = random.Random(2); wood = []
    for i in range(n):
        x = -p*(n-1)/2+p*i; r = .162+rn.uniform(-.006, .004); c = ["#b07a4e", "#a36b41", "#bb875a", "#aa7247", "#b58052"][i]
        h = ln/2
        half = [cyl("log", [0, 0, 0], r, ln, c, axis="z", round=.03), cyl("e", [0, 0, 0], r*.86, ln+.012, END, axis="z"),
                cyl("r", [0, 0, 0], r*.55, ln+.020, ENDD, axis="z"), cyl("h", [0, 0, 0], r*.40, ln+.028, END, axis="z"),
                box("flat", [0, .5, 0], [1, 1, ln+.2], c, mode="sub"),
                box("check", [rn.uniform(-.06, .06), -.004, rn.uniform(-.4, .4)], [.012, .02, rn.uniform(.5, .9)], CD, mode="sub"),
                box("check2", [rn.uniform(-.08, .08), -.004, rn.uniform(-.7, .7)], [.01, .02, rn.uniform(.25, .5)], CD, mode="sub")]
        wood.append(grp(f"half{i}", half, at=R([x, .235, 0])))
    wood += [log(f"batten", (-p*n/2+.03, .06, z), (p*n/2-.03, .06, z), .062, CD, ends=False)[0] if False else rod(f"batten{z}", (-p*n/2+.04, .06, z), (p*n/2-.04, .06, z), .065, "#7c4728") for z in (-.62, .62)]
    about = ("Mass: five split half logs laid side by side, flat faces up, round backs down, on two round bearer poles. Cut ends show rings; a few drying checks. Ends flat and square: repeats sideways at 1.70 m and lengthwise at 1.80 m.")
    return about, tags("floor", ["log floor", "half log floor", "wooden floor", "puncheon floor", "plank floor"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .82)]


@design("interior/platform_bed")
def platform_bed():
    W, D, H = 2.0, .96, .58
    wood = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx*(W/2-.14), sz*(D/2-.09)
            wood.append(bx(f"leg{sx}{sz}", x-.07, x+.07, 0, H-.10, z-.07, z+.07, "#96592f", .08))
        x = sx*(W/2-.14)
        wood += [bx(f"end_low{sx}", x-.04, x+.04, .16, .26, -D/2+.09, D/2-.09, CD, .08),
                 bx(f"head{sx}", sx*(W/2-.05)-.06, sx*(W/2-.05)+.06, H, H+.11, -D/2-.03, D/2+.03, "#a4653c", .12)]
        for sz in (-1, 1):
            wood += [cyl(f"peg{sx}{sz}", [x, H-.075, sz*(D/2+.012)], .026, .03, GAP, axis="z"), cyl(f"peg2{sx}{sz}", [sx*(W/2-.05), H+.055, sz*(D/2+.035)], .024, .025, GAP, axis="z"),
                     cyl(f"peg3{sx}{sz}", [x, .21, sz*(D/2-.015)], .026, .03, END, axis="z")]
    for sz in (-1, 1): wood.append(bx(f"side{sz}", -W/2, W/2, H-.13, H-.01, sz*(D/2-.05)-.045, sz*(D/2-.05)+.045, "#8a5130", .06))
    bw = (D-.14)/6
    for i in range(6):
        z = -D/2+.07+bw*i
        wood.append(bx(f"plank{i}", -W/2+.07, W/2-.07, H-.07, H+(.012 if i % 2 else 0), z+.006, z+bw-.006, CED[(i+1) % 4], .05))
    wood.append(bx("under", -W/2+.1, W/2-.1, H-.08, H-.05, -D/2+.08, D/2-.08, GAP))
    about = ("Mass: a low plank sleeping platform: six split boards in a frame of two side beams on four square legs, a raised timber across each short end, low end stretchers, pegs through the joints.")
    return about, tags("bed", ["sleeping platform", "wooden bed", "bench", "bunk", "platform"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .8)]


@design("stairs/ladder_notched")
def ladder_notched():
    H, r, lean = 2.55, .19, 14.0; t = math.tan(math.radians(lean))
    zc = lambda y: .34-y*t
    a, b = (0, .045, zc(.045)), (0, H, zc(H))
    body = log("log", a, b, r, "#b07a4e")
    body[0]["round"] = .05
    front = lambda y: zc(y)+r/cos(lean)
    cuts = []
    ys = [.46, .80, 1.14, 1.48, 1.82, 2.16]
    for i, y in enumerate(ys):
        zin = front(y)-.19
        pts = [(front(y)+.25, y), (zin, y), (zin-.0, y+.02), (front(y+.30)+.012, y+.30), (front(y)+.25, y+.30)]
        from he12 import poly
        cuts.append(grp(f"n{i}", [grp("turn", [poly("p", pts[::-1], .7, CL_, soft=.008)], rotate=[0, -90, 0])], mode="sub"))
    checks = [rod(f"check{i}", (x, y0, zc(y0)-r*.93), (x, y1, zc(y1)-r*.93), .012, CD, mode="sub") for i, (x, y0, y1) in enumerate(((-.05, .3, 1.3), (.07, 1.1, 2.3)))]
    checks += [rod(f"side{i}", (s*r*.99, y0, zc(y0)+.02*s), (s*r*.99, y1, zc(y1)), .011, CD, mode="sub") for i, (s, y0, y1) in enumerate(((1, .2, 1.0), (-1, 1.2, 2.2), (1, 1.6, 2.4)))]
    about = ("Mass: one peeled cedar log leaning back, standing on its cut foot. Cut: six deep step notches in the front, each with a level tread and a sloping back, long drying checks. Cut ends show rings.")
    return about, tags("ladder", ["notched ladder", "log ladder", "step log", "stairs", "climbing log"], "ground", {"Wood": CEDAR}), [L("Wood", body+cuts+checks, .82)]


@design("fences/railing_lashed")
def railing_lashed():
    X = .90; px = X-.085; wood, rope = [], []
    for s in (-1, 1):
        wood += log(f"post{s}", (s*px, 0, 0), (s*px, 1.16, 0), .085, "#96592f")
        for i, y in enumerate((.19, .31, .95)):
            rope += wrap(f"w{s}{i}_", (s*px, y, 0), "y", .086, .036, 3)
        for y in (.33, .93):
            rope += wrap(f"c{s}{y}_", (s*(px-.11), y, 0), "x", .055, .03, 2)
            rope += cross_tie(f"x{s}{y}", (s*px, y, .098), .075, .017)
    wood += [rod("top", (-X, .93, 0), (X, .93, 0), .056, "#b07a4e", .04), rod("low", (-X, .33, 0), (X, .33, 0), .056, "#a4653c", .04),
             rod("sill", (-X, .14, 0), (X, .14, 0), .068, "#8a5130", .04),
             grp("bars", [cyl("bar", [0, .63, 0], .033, .62, "#a96a3e")], repeat=lin(7, 1, 1, .187, 0, 0))]
    rope += [x for k in range(7) for x in wrap(f"b{k}_", ((k-3)*.187, .875, 0), "y", .034, .022, 2)]
    about = ("Mass: a pole railing: two stout round posts standing just inside the ends, a top pole, a lower pole and a sill pole with flat ends flush with them, seven round balusters. Lashed with cedar cord: turns round the posts and poles and crossed ties. Repeats; sockets at the ends.")
    return about, tags("railing", ["pole fence", "lashed fence", "wooden railing", "balustrade", "fence"], "ground", {"Wood": CEDAR, "Rope": RM}, sockets=walls(X)), [L("Wood", wood, .82), L("Rope", rope, .95)]


@design("carvings/stone_carved_beast")
def stone_carved_beast():
    W, H, D = 1.24, .40, .46; c = "#8d8f88"; rn = random.Random(12)
    body = [box("block", [0, H/2, 0], [W, H, D], c, round=.34),
            ball("swell", [-.34, H*.62, 0], [.55, .36, D*.98], c, blend=.06), ball("swell2", [.38, H*.45, 0], [.5, .40, D*.96], c, blend=.06)]
    for i, (x, y, z, a) in enumerate(((-.66, .42, .20, (0, 30, 35)), (.66, .40, -.18, (20, 25, -38)), (-.62, .0, -.25, (30, -30, 25)), (.62, .02, .28, (-25, 35, -25)),
                                      (.05, .49, -.26, (38, 0, 3)), (-.20, .50, .28, (-36, 0, -3)), (.40, .485, .10, (0, 0, 7)), (-.45, .50, -.05, (0, 10, -9)), (.67, .2, .24, (0, 42, 0)), (-.68, .2, .2, (0, -40, 0)))):
        body.append(box(f"chip{i}", [x, y, z], [.26, .14, .26], "#85877f", rotate=list(a), mode="sub", round=.7, blend=.025))
    z = D/2
    def groove(n, pts, rr=.019, col="#4f524d"): return spl(n, [(x, y, z-.002, rr) for x, y in pts], col, mode="sub", mirror="z")
    def ell(n, cx, cy, a, b, rr=.018, m=14): return groove(n, [(cx+a*math.cos(2*math.pi*i/m), cy+b*math.sin(2*math.pi*i/m)) for i in range(m+1)], rr)
    carve = [ # head: a broad ovoid with a big eye and a toothed mouth, body with U forms, curled tail
        groove("head", [(.17, .25), (.20, .32), (.33, .345), (.47, .32), (.52, .25), (.50, .19), (.40, .185)]),
        ell("eye", .345, .265, .075, .043), ell("pupil", .345, .265, .024, .020, .016),
        groove("jaw", [(.50, .19), (.53, .10), (.45, .065), (.27, .065), (.17, .10), (.17, .25)]),
        groove("mouth", [(.20, .13), (.33, .145), (.49, .125)], .017),
        groove("teeth1", [(.29, .085), (.29, .135)], .012), groove("teeth2", [(.39, .085), (.39, .135)], .012),
        groove("back", [(.17, .25), (.06, .31), (-.14, .325), (-.30, .28)]),
        groove("belly", [(.17, .10), (.02, .08), (-.16, .075), (-.33, .095)]),
        groove("u1", [(-.13, .24), (-.02, .26), (.07, .23), (.08, .17), (.02, .13), (-.10, .14), (-.13, .19), (-.13, .24)], .017),
        groove("u1in", [(-.07, .20), (.01, .20)], .02),
        groove("tail", [(-.30, .28), (-.43, .325), (-.53, .28), (-.555, .18), (-.49, .095), (-.38, .09), (-.33, .15), (-.37, .22), (-.45, .22), (-.47, .17), (-.42, .15)])]
    about = ("Mass: a long rough granite block, its faces swelling and chipped at the corners. Cut: deep incised lines on both long faces of one of our own crest beasts lying down: a big head with ovoid eye and toothed mouth, a body with a U form and a curled tail. Foundation stone under a house post or wall.")
    return about, tags("stone", ["carved stone", "foundation stone", "petroglyph", "beast carving", "cornerstone"], "ground", {"Stone": M("granite", finish=["carved"])}, depicts="beast"), [L("Stone", body+carve, .92)]


@design("posts/post_foot_stone")
def post_foot_stone():
    c = "#8b8d84"
    rock = [ball("core", [0, .28, 0], [.92, .62, .86], c)]
    for i, (x, y, z, sx, sy, sz) in enumerate(((.24, .17, .22, .52, .42, .48), (-.27, .16, .18, .50, .40, .50), (.20, .17, -.24, .52, .44, .46), (-.22, .20, -.22, .50, .46, .48), (0, .44, 0, .58, .34, .56), (.34, .22, -.02, .38, .42, .46))):
        rock.append(ball(f"lobe{i}", [x*.92, y, z*.92], [sx, sy, sz], c, blend=.09))
    rock.append(box("ground", [0, -.3, 0], [2, .6, 2], ST_D, mode="sub"))
    for i, (d, e, col) in enumerate((((.3, .6, 1), .37, "#9a9c92"), ((-1, .35, .5), .41, "#7f8178"), ((1, .5, .2), .43, "#85877c"), ((-.3, .8, -.8), .41, "#96988e"), ((-.5, .2, 1), .41, c), ((.8, .1, -.7), .40, "#7f8178"), ((.9, .7, .8), .48, c), ((-.9, .9, .2), .47, "#9a9c92"))):
        l = math.sqrt(sum(q*q for q in d)); v = [q/l for q in d]
        rock.append(box(f"facet{i}", R([v[0]*(e+1), .28+v[1]*(e*.9+1), v[2]*(e+1)]), [2, 2, 2], col, rotate=frame(v, (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0)), mode="sub"))
    rock.append(box("socket", [0, .80, 0], [.36, .40, .36], ST_D, mode="sub"))
    rock += [ball(f"moss{i}", p, s, "#737a4c", blend=.02) for i, (p, s) in enumerate((([.30, .16, .30], [.20, .10, .16]), ([-.36, .26, .05], [.14, .09, .22])))]
    post = [box("post", [0, .99, 0], [.37, .80, .37], "#96663f", round=.07)]
    for i, (x, y, h) in enumerate(((-.09, 1.12, .55), (.04, .95, .65), (.12, 1.20, .40))):
        post += [box(f"split{i}", [x, y, .185], [.014, h, .035], GAP, mode="sub"), box(f"splitx{i}", [.185, y-.05, -x], [.035, h*.9, .014], GAP, mode="sub"), box(f"splitb{i}", [-x, y, -.185], [.014, h, .035], GAP, mode="sub")]
    post += [box("heart", [.02, 1.40, .0], [.016, .03, .30], CD, mode="sub"), box("cross", [-.03, 1.40, .05], [.22, .03, .012], CD, mode="sub")]
    about = ("Mass: a squat lumpy boulder with flat facets and a little moss, and a square adzed cedar post footed into a socket cut in its top. Cut: long splits down the grain, end checks on top.")
    return about, tags("post", ["foundation post", "post on a rock", "house post", "footing stone", "pillar"], "ground", {"Stone": M("granite"), "Wood": M("cedar")}), [L("Stone", rock, .93), L("Wood", post, .85)]


def crest(n, y, x, z, hh, kind, r):
    """One stacked crest face on the front of a post: brows, ovoid eyes, nose or beak, mouth. hh = height of the tier."""
    out = []
    def el(nm, dx, dy, w, h, c, d=.0, t=.07, **k): return ball(f"{n}{nm}", R([x+dx, y+dy*hh, z+d]), R([w, h*hh, t]), c, **k)
    for s in (-1, 1):
        out += [el(f"sock{s}", s*r*.48, .16, r*.92, .34, BLK, -.005), el(f"eye{s}", s*r*.48, .15, r*.66, .24, TEAL if kind != 1 else CRM, .022), el(f"pup{s}", s*r*.48, .15, r*.28, .15, BLK, .048),
                rod(f"{n}brow{s}", (x+s*r*.02, y+hh*.30, z+.035), (x+s*r*.92, y+hh*.40, z-.02), r*.13, BLK, 1)]
    if kind == 1:   # beak
        out += [rod(f"{n}beak0", (x, y+hh*.10, z-.02), (x, y-hh*.10, z+.16), r*.24, RED, .8), rod(f"{n}beak1", (x, y-hh*.10, z+.16), (x, y-hh*.33, z+.03), r*.20, RED, .8),
                el("jawl", 0, -.33, r*1.3, .10, BLK, .0)]
    else:
        out += [el("nose", 0, -.02, r*.46, .20, RED, .025, .14), el("lips", 0, -.27, r*1.6, .26, RED, .0, .10), el("open", 0, -.27, r*1.28, .13, BLK, .045, .05)]
        out += [box(f"{n}tooth{i}", R([x+(i-1.5)*r*.27, y-hh*.24, z+.066]), R([r*.2, hh*.07, .03]), CRM, round=.3) for i in range(4)]
    return out

@design("gates/gable_posts_front")
def gable_posts_front():
    W = 2.75; H = 2.55; dw, dh = .56, 1.75
    wall = [boards("left", -W, -dw-.02, .16, H, -.08, .08, 21, w=.31, jit=.0), boards("right", dw+.02, W, .16, H, -.08, .08, 33, w=.31),
            boards("over", -dw-.04, dw+.04, dh+.05, H, -.08, .08, 8, w=.3),
            bx("sill_l", -W-.02, -dw, 0, .22, -.14, .14, CD, .06), bx("sill_r", dw, W+.02, 0, .22, -.14, .14, CD, .06),
            bx("beam", -W-.25, W+.25, H-.06, H+.24, -.17, .12, "#8a5130", .08), cyl("check", [W+.25, H+.09, -.02], .05, .08, GAP, axis="x", mode="sub"),
            bx("jamb_l", -dw-.11, -dw+.07, 0, dh, -.15, .15, "#8a5130", .06), bx("jamb_r", dw-.07, dw+.11, 0, dh, -.15, .15, "#8a5130", .06),
            bx("lintel", -dw-.26, dw+.26, dh, dh+.20, -.17, .18, "#a4653c", .08), bx("threshold", -dw, dw, 0, .09, -.15, .16, CD, .08),
            boards("end_l", -W-.02, -W+.14, 0, H, -.14, .14, 4, w=.16, adze=False), boards("end_r", W-.14, W+.02, 0, H, -.14, .14, 6, w=.16, adze=False)]
    posts = []
    for s in (-1, 1):
        x, z, r = s*1.78, .34, .27
        p = [cyl("foot", [x, .17, z], r+.07, .34, "#a4653c", round=.12), cyl("trunk", [x, 1.72, z], r, 2.85, "#9c6238", round=.03),
             cyl("cap", [x, 3.26, z], r+.03, .26, "#b0764c", round=.12), cyl("ring", [x, 3.12, z], r+.015, .05, CD)]
        for i in range(3): p += [cyl(f"band{i}", [x, .40+i*.90, z], r+.012, .07, CD, round=.3)]
        for i, kind in enumerate((0, 1, 2) if s < 0 else (2, 0, 1)):
            y = .86+i*.90; hh = .84
            p += crest(f"f{i}_", y, x, z+r-.015, hh, kind, r)
            for q in (-1, 1):   # side arms / wings as raised U forms
                p += [ball(f"wing{i}{q}", R([x+q*r*.95, y-.18, z+.05]), [.12, .46, .24], RED if i % 2 == 0 else BLK), ball(f"wingin{i}{q}", R([x+q*r*1.14, y-.18, z+.07]), [.07, .27, .14], CRM if i % 2 else TEAL)]
        posts += [grp(f"post{s}", p)]
    about = ("Mass: a plank house front: wide adzed cedar boards on sill beams under a long top beam, a tall square doorway with jambs and heavy lintel, board pilasters at the ends. Added: two round carved posts standing in front, each with three stacked crest faces of our own design (brows, ovoid eyes, beak or toothed mouth, side fins), painted red, black and blue-green.")
    return about, tags("gate", ["house front", "longhouse entrance", "totem gateway", "entrance posts", "plank house front", "portal"], "ground", {"Wood": M("cedar", finish=["carved", "painted"])}),\
        [L("Wood", wall+posts, .8)]


@design("buildings/lean_to")
def lean_to():
    W = 1.45; top = (.35, 2.02); back = (-1.25, .06)
    ln = math.hypot(top[0]-back[0], top[1]-back[1])
    wood, rope = [], []
    wood.append(slope("back", back, top, -W, W, 5, rows=1, w=.24, t=.055, jit=.10, bed=CD))
    for i, s in enumerate((.45, 1.15, 1.85)):
        z, y = at_slope(back, top, s, -.045)
        wood.append(rod(f"purlin{i}", (-W-.04, y, z), (W+.04, y, z), .052, "#b08258"))
    wood += log("ridge", (-W-.24, top[1]+.02, top[0]+.02), (W+.24, top[1]+.02, top[0]+.02), .068, "#a4764e")
    for i, x in enumerate((-1.0, -.5, 0, .5, 1.0)):
        z, y = at_slope(back, top, ln+.14, .09)
        wood.append(rod(f"tip{i}", (x, y-.22, z-.19), (x, y+.02, z+.02), .045, "#8a6244"))
    for s in (-1, 1):
        x = s*(W+.02)
        wood += log(f"front{s}", (x, .05, 1.22), (x+s*.05, 2.28, .20), .060, "#c09468")
        wood += log(f"cross{s}", (x-s*.02, .05, -.06), (x+s*.02, 2.30, .55), .056, "#b08258")
        rope += wrap(f"tie{s}_", (x+s*.02, top[1]+.03, top[0]+.04), "y", .085, .045, 3)
        rope += cross_tie(f"x{s}", (x+s*.105, top[1]+.02, top[0]+.02), .10, .025, axis="x")
        # side wall of boards filling the triangle between the back slope and the front pole
        xc = s*(W-.05); m = 9; zs0, zs1 = back[0]+.12, 1.02
        for i in range(m):
            z = zs0+(zs1-zs0)*(i+.5)/m
            hb = back[1]+(z-back[0])*(top[1]-back[1])/(top[0]-back[0])
            hf = 2.28*(1.22-z)/1.02
            h = min(hb, hf)+.02
            if h > .12: wood.append(bx(f"side{s}_{i}", xc-.025-(.008 if i % 2 else 0), xc+.025, 0, h, z-(zs1-zs0)/m/2+.008, z+(zs1-zs0)/m/2-.008, AGED[(i+(s > 0)) % 4]))
        for j, y in enumerate((.42, 1.02)):
            za = back[0]+(y-back[1])*(top[0]-back[0])/(top[1]-back[1]); zb = 1.22-y*1.02/2.28
            wood.append(rod(f"batten{s}{j}", (s*(W+.0), y, za-.08), (s*(W+.0), y, zb+.08), .038, "#9a7048"))
            rope += wrap(f"bt{s}{j}_", (s*W, y, zb-.01), "z", .042, .03, 2)
    stones = [stone("s0", (-1.05, .09, .72), (.36, .22, .28), 1), stone("s1", (-.80, .07, .92), (.24, .17, .22), 2), stone("s2", (.90, .10, -.35), (.34, .26, .30), 3), stone("s3", (.55, .07, -.50), (.26, .18, .24), 4)]
    mat = [bx("mat", -W+.05, W-.05, 0, .035, -1.1, .98, "#8a7450", .3)]
    about = ("Mass: a lean-to: one long slope of split cedar boards from a ridge pole down to the ground behind, on three purlins, the front held by a pair of crossed poles at each end, lashed where they cross. Both ends closed with upright boards and two rails. Added: a woven floor mat and a few stones weighting it.")
    return about, tags("shelter", ["lean-to", "camp shelter", "plank shelter", "bivouac", "hut"], "ground", {"Wood": CEDAR, "Rope": RM, "Stone": SM, "Mat": M("thatch")}), \
        [L("Wood", wood, .82), L("Rope", rope, .95), L("Stone", stones, .92), L("Mat", mat, .95)]



# ================================================================ PART 2
GREY = ["#96735a", "#86654d", "#a27f62", "#8d6c50"]     # weathered cedar
BEAM, DARK = "#7c563b", "#4a3324"

def wallrun(n, u0, u1, y0, top, at, th, seed, axis="x", w=.33, pal=GREY):
    """Upright boards from u0 to u1 whose tops follow top(u); the wall's middle is at `at` across."""
    rn = random.Random(seed); m = max(1, round((u1-u0)/w)); st = (u1-u0)/m; out = []
    def b(nm, a0, a1, y1, t, c): 
        lo, hi = at-t/2, at+t/2
        return bx(nm, a0, a1, y0, y1, lo, hi, c) if axis == "x" else bx(nm, lo, hi, y0, y1, a0, a1, c)
    for i in range(m):
        a0 = u0+i*st; y1 = top(a0+st/2)
        out.append(b(f"b{i}", a0+(.007 if i else 0), a0+st-(.007 if i < m-1 else 0), y1, th*(1 if i % 2 else .76), pal[(i+rn.randrange(2)) % 4]))
        if i % 2 == 0: out.append(b(f"g{i}", a0, min(u1, a0+2*st), min(y1, top(min(u1, a0+1.5*st)))-.02, th*.45, DARK))
    return grp(n, out)

def gable(n, half, ye, yr, z0, z1, seed, rows=2, w=.34, poles=(.55,), cross=True, pal=GREY, t=.06, ridge_c="#6f4e36"):
    """Two board slopes, ridge along z at height yr, eaves at x = +-half, height ye. Holding poles and crossed stubs on the ridge."""
    out = []; ln = math.hypot(half, yr-ye); zc = (z0+z1)/2; A = math.degrees(math.atan2(yr-ye, half))
    for s in (-1, 1):
        out.append(turned_z(f"{n}{s}", [slope("sl", (s*half, ye), (0, yr), -z1, -z0, seed+s, rows=rows, w=w, t=t, pal=pal, lift=3, jit=.09)]))
        for i, f in enumerate(poles):
            x, y = s*half*(1-f), ye+(yr-ye)*f+(t+.07)/cos(A)
            out += log(f"{n}pole{s}{i}", (x, y, z0-.06), (x, y, z1+.06), .055, BEAM, ends=False)
    out.append(rod(n+"ridge", (0, yr+t+.05, z0-.08), (0, yr+t+.05, z1+.08), .085, ridge_c))
    if cross:
        m = max(2, int((z1-z0)/.75)); 
        for i in range(m):
            z = z0+.25+(z1-z0-.5)*i/(m-1)
            for s in (-1, 1): out.append(rod(f"{n}x{s}{i}", (s*.24, yr-.02, z+s*.04), (-s*.17, yr+.34, z+s*.04), .042, BEAM))
    return out

def door(x, z, w, h, y0=0.0, seed=4):
    """A plank door in the wall face at z (front), hinged at its left."""
    k = [bx("core", x-w/2+.01, x+w/2-.01, y0+.02, y0+h-.02, z-.035, z, "#7c563b")]
    k += [bx(f"p{i}", x-w/2+i*w/3+.006, x-w/2+(i+1)*w/3-.006, y0+.015, y0+h-.015, z-.02, z+.035, GREY[(i+1) % 4]) for i in range(3)]
    k += [bx(f"bat{i}", x-w/2+.06, x+w/2-.06, y0+f*h-.05, y0+f*h+.05, z+.02, z+.065, "#6f4e36", .08) for i, f in enumerate((.18, .80))]
    k.append(cyl("knob", [x+w*.32, y0+h*.5, z+.055], .035, .06, DARK, axis="z", round=.4))
    return k
def door_part(x, z, w): return {"door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": R([x-w/2, 0, z]), "axis": [0, 1, 0]}}
def frame_(x, z, w, h, y0=0.0, c="#a2805f"):
    return [bx("jl", x-w/2-.11, x-w/2, y0, y0+h, z-.10, z+.08, c, .06), bx("jr", x+w/2, x+w/2+.11, y0, y0+h, z-.10, z+.08, c, .06),
            bx("lintel", x-w/2-.20, x+w/2+.20, y0+h, y0+h+.14, z-.10, z+.11, BEAM, .08)]


@design("buildings/house_shed_side")
def house_shed_side():
    W, D, ye, yr = 2.1, 2.3, 2.25, 3.50; over = .38
    under = lambda x: yr-abs(x)*(yr-ye)/(W+.35)
    dx, dw, dh = .35, .90, 1.85
    wood = [wallrun("front_l", -W, dx-dw/2, .18, under, D, .14, 1), wallrun("front_r", dx+dw/2, W, .18, under, D, .14, 2),
            wallrun("over", dx-dw/2, dx+dw/2, dh+.18, under, D, .14, 3, w=.3), wallrun("back", -W, W, .18, under, -D, .14, 4),
            wallrun("left", -D, D, .18, lambda u: ye+.14, -W, .14, 5, axis="z"), wallrun("right", -D, D, .18, lambda u: ye+.14, W, .14, 6, axis="z")]
    for s in (-1, 1):
        wood += [bx(f"sill_z{s}", -W-.09, W+.09, 0, .22, s*D-.11, s*D+.11, DARK, .08), bx(f"sill_x{s}", s*W-.11, s*W+.11, 0, .22, -D-.09, D+.09, DARK, .08),
                 bx(f"plate{s}", s*W-.10, s*W+.10, ye+.02, ye+.18, -D-.30, D+.30, BEAM, .08)]
        for q in (-1, 1): wood.append(bx(f"corner{s}{q}", s*W-.11, s*W+.11, 0, ye+.12, q*D-.11, q*D+.11, BEAM, .06))
    wood += [bx("purlin_end", -.09, .09, yr-.20, yr-.04, -D-.34, D+.34, BEAM, .08)]
    wood += gable("roof", W+over, ye+.02, yr+.04, -D-.34, D+.34, 11)
    # the lean-to on the right side
    lx, z0, z1 = W+1.45, -D+.15, .75
    top = lambda u: 1.30+(lx-u)*.42
    wood += [wallrun("shed_front", W+.05, lx, .12, top, z1, .12, 7), wallrun("shed_back", W+.05, lx, .12, top, z0, .12, 8), wallrun("shed_side", z0, z1, .12, lambda u: 1.34, lx, .12, 9, axis="z"),
             bx("shed_sill", W, lx+.09, 0, .16, z1-.09, z1+.09, DARK, .08), bx("shed_sill_b", W, lx+.09, 0, .16, z0-.09, z0+.09, DARK, .08), bx("shed_sill_s", lx-.09, lx+.09, 0, .16, z0, z1, DARK, .08),
             bx("shed_post_f", lx-.09, lx+.09, 0, 1.36, z1-.09, z1+.09, BEAM, .06), bx("shed_post_b", lx-.09, lx+.09, 0, 1.36, z0-.09, z0+.09, BEAM, .06),
             turned_z("shed_roof", [slope("sl", (lx+.28, 1.24), (W-.02, 2.02), -(z1+.24), -(z0-.24), 17, rows=2, w=.33, t=.055, lift=3)]),
             rod("shed_pole", (W+.85, 1.73, z0-.3), (W+.85, 1.73, z1+.3), .05, BEAM)]
    wood += frame_(dx, D, dw, dh, .18) + [bx("step", dx-.62, dx+.62, 0, .12, D+.07, D+.55, "#a2805f", .1), bx("step_top", dx-.55, dx+.55, .10, .20, D-.05, D+.24, BEAM, .1)]
    cx, cz = .95, -.6; cy = under(cx)+.1
    metal = [cyl("pipe", [cx, cy+.35, cz], .13, .95, "#565a5f", round=.02), cyl("collar", [cx, cy+.10, cz], .19, .12, "#484b50", round=.3),
             cyl("cap", [cx, cy+.86, cz], .19, .10, "#484b50", round=.3), cyl("bore", [cx, cy+.90, cz], .09, .3, "#1d1d1d", mode="sub")]
    about = ("Mass: a small plank house with its gable and door to the front, boards on sill beams with corner posts, a board roof in two courses held by poles with crossed stubs on the ridge, and a low lean-to with its own roof along one side. Iron stove pipe through the roof. Moving: plank door.")
    return about, tags("house", ["plank house", "cabin", "cedar house", "house with lean-to", "shed", "home"], "ground", {"Wood": CEDAR, "Wood_door": CEDAR, "Metal": M("iron", hollow=True)},
                       parts=door_part(dx, D+.02, dw), sockets={"smoke": {"for": "smoke", "at": R([cx, cy+.95, cz]), "size": .2}}), \
        [L("Wood", wood, .85), L("Wood_door", door(dx, D+.02, dw, dh, .18), .8), L("Metal", metal, .5, .8)]


@design("buildings/house_log_low")
def house_log_low():
    W, D = 2.45, 2.15; r, n = .13, 8; ye = .14+n*2*r*.93; yr = ye+1.15; rn = random.Random(8)
    cols = ["#98765a", "#88674d", "#a58366", "#8f6d52"]
    dx, dw, dh = .35, .90, 1.70
    front, rest, caps = [], [], []
    st = r*1.86
    for i in range(n):
        y = .14+i*st
        ex = .26 if i % 2 == 0 else .32
        for q in (-1, 1):
            c = cols[(i+q) % 4]; z = q*D
            if q > 0 and y-r < dh+.05+.02:          # the door splits these
                front += [rod(f"fl{i}", (-W-ex, y, z), (dx-dw/2-.02, y, z), r, c, .08), rod(f"fr{i}", (dx+dw/2+.02, y, z), (W+ex, y, z), r, c, .08)]
            else: front.append(rod(f"fb{i}{q}", (-W-ex, y, z), (W+ex, y, z), r*rn.uniform(.95, 1.06), c, .08))
            rest.append(rod(f"side{i}{q}", (q*W, y+r*.93, -D-ex), (q*W, y+r*.93, D+ex), r*rn.uniform(.95, 1.06), cols[(i*3+q) % 4], .08))
    for par, ex in ((0, .26), (1, .32)):
        yc = .14+(par+3)*st
        for q in (-1, 1):
            for e in (-1, 1):
                for nm, rr, c, out in (("d", r*.84, END, .006), ("r", r*.50, ENDD, .011)):
                    caps.append(cyl(f"{nm}x{par}{q}{e}", [e*(W+ex+out-.02), yc, q*D], rr, .04, c, axis="x", repeat=lin(1, 4, 1, 0, 2*st, 0)) if False else
                                grp(f"{nm}x{par}{q}{e}", [cyl("c", [0, 0, 0], rr, .04, c, axis="x")], at=R([e*(W+ex+out-.02), yc, q*D]), repeat=lin(1, 4, 1, 0, 2*st, 0)))
                    caps.append(grp(f"{nm}z{par}{q}{e}", [cyl("c", [0, 0, 0], rr, .04, c, axis="z")], at=R([q*W, yc+r*.93, e*(D+ex+out-.02)]), repeat=lin(1, 4, 1, 0, 2*st, 0)))
    for i in range(1, 6):
        y = ye+(i-.55)*r*1.8; hw = (W+.1)*(yr-y)/(yr-ye)
        if hw < .2: break
        front += log(f"gf{i}", (-hw, y, D), (hw, y, D), r, cols[i % 4], ends=False)
        rest += log(f"gb{i}", (-hw, y, -D), (hw, y, -D), r, cols[(i+2) % 4], ends=False)
    wood = front+rest+caps+frame_(dx, D+.06, dw, dh+.05)+[bx("threshold", dx-dw/2-.1, dx+dw/2+.1, 0, .09, D-.14, D+.2, DARK, .08), bx("step", dx-.7, dx+.7, 0, .07, D+.16, D+.62, "#a2805f", .2)]
    for x in (-.85*W, 0, .85*W):
        y = ye+(yr-ye)*(1-abs(x)/(W+.1))-.08
        wood += log(f"purlin{x:.1f}", (x, y, -D-.42), (x, y, D+.42), .10, BEAM)
    wood += gable("roof", W+.55, ye-.10, yr+.04, -D-.42, D+.42, 23, rows=2, poles=(.14, .55))
    about = ("Mass: a low house of notched round logs, the ends crossing and sticking out at the corners with ringed cut faces, log gables with the door in the front one, three purlins and a board roof in two courses held by poles, crossed stubs along the ridge. Moving: plank door.")
    return about, tags("house", ["log cabin", "log house", "cabin", "hut", "timber house"], "ground", {"Wood": CEDAR, "Wood_door": CEDAR}, parts=door_part(dx, D+.02, dw)), \
        [L("Wood", wood, .86), L("Wood_door", door(dx, D+.02, dw, dh, .09), .8)]


@design("buildings/house_small_porch")
def house_small_porch():
    W, z0, z1, pz = 1.25, -1.55, .55, 1.75; fl = .42; ye, yr = 2.68, 3.55
    under = lambda x: yr-abs(x)*(yr-ye)/(W+.3)
    dx, dw, dh = .0, .84, 1.82
    wood = [wallrun("front_l", -W, dx-dw/2, fl, under, z1, .12, 1), wallrun("front_r", dx+dw/2, W, fl, under, z1, .12, 2), wallrun("over", dx-dw/2, dx+dw/2, fl+dh, under, z1, .12, 3),
            wallrun("back", -W, W, fl, under, z0, .12, 4), wallrun("left", z0, z1, fl, lambda u: ye+.1, -W, .12, 5, axis="z"), wallrun("right", z0, z1, fl, lambda u: ye+.1, W, .12, 6, axis="z")]
    for s in (-1, 1):
        for z in (z0, z1): wood.append(bx(f"corner{s}{z}", s*W-.09, s*W+.09, fl-.05, ye+.1, z-.09, z+.09, BEAM, .06))
        wood += [bx(f"beam{s}", s*W-.11, s*W+.11, fl-.20, fl+.02, z0-.1, pz+.1, DARK, .08), bx(f"plate{s}", s*W-.08, s*W+.08, ye-.04, ye+.11, z0-.2, z1+.2, BEAM, .08),
                 bx(f"post{s}", s*W-.085, s*W+.085, fl, 2.50, pz-.085, pz+.085, "#a2805f", .08), bx(f"pbeam{s}", s*W-.08, s*W+.08, 2.34, 2.48, z1, pz+.1, BEAM, .08),
                 rod(f"brace{s}", (s*(W-.02), 1.98, pz), (s*(W-.42), 2.40, pz), .05, BEAM),
                 wallrun(f"rail{s}", z1+.05, pz-.08, fl, lambda u: fl+.78, s*W, .08, 7+s, axis="z", w=.2), bx(f"cap{s}", s*W-.08, s*W+.08, fl+.76, fl+.86, z1, pz+.04, "#a2805f", .1)]
        for z in (z0+.02, -.45, pz-.02): wood.append(bx(f"foot{s}{z}", s*W-.15, s*W+.15, 0, fl-.18, z-.15, z+.15, "#8a7a62", .15))
    wood += [bx("end_b", -W, W, fl-.20, fl, z0-.1, z0+.1, DARK, .08), bx("end_f", -W-.1, W+.1, fl-.18, fl+.02, pz-.06, pz+.12, BEAM, .08)]
    wood += [bx(f"floor{i}", -W-.02, W+.02, fl-.07, fl+(.012 if i % 2 else 0), z1+.02+i*.238, z1+.25+i*.238, GREY[(i+2) % 4], .04) for i in range(5)]
    wood += [bx("tie", -W-.2, W+.2, 2.40, 2.55, pz-.07, pz+.07, BEAM, .08), bx("king", -.06, .06, 2.5, 3.0, pz-.05, pz+.05, BEAM, .08)]
    wood += frame_(dx, z1+.02, dw, dh, fl)
    wood += [bx("step1", -.72, .72, 0, .15, pz+.40, pz+.72, "#a2805f", .08), bx("step2", -.72, .72, 0, .29, pz+.10, pz+.42, GREY[0], .08)]
    wood += gable("roof", W+.42, ye-.06, yr+.05, z0-.28, z1+.12, 31, rows=3, poles=(), cross=False, w=.3)
    wood += gable("porch_roof", W+.34, 2.42, 3.20, z1+.02, pz+.34, 37, rows=2, poles=(), cross=False, w=.3)
    about = ("Mass: a tiny plank house raised on footing blocks, with a steep shingled gable roof and a lower gabled porch before the door: two posts, braces, a tie beam and king post, board half walls at the sides, a plank floor and two steps. Moving: plank door.")
    return about, tags("house", ["cottage", "cabin", "small house", "house with porch", "plank house", "hut"], "ground", {"Wood": CEDAR, "Wood_door": CEDAR}, parts=door_part(dx, z1+.04, dw)), \
        [L("Wood", wood, .85), L("Wood_door", door(dx, z1+.04, dw, dh, fl), .8)]


def post_log(n, x, z, h, r=.11, c="#8d6a4e"): return log(n, (x, 0, z), (x, h, z), r, c, ends=False)

def side_gable(n, half, ye, yr, x0, x1, seed, **k):
    """gable() turned so that the ridge runs along x (x0 = -x1)."""
    return grp(n, [grp("turn", gable(n+"g", half, ye, yr, x0, x1, seed, **k), rotate=[0, 90, 0])])

def open_frame(xs, D, y0, h, c="#8d6a4e", r=.095, braces=True):
    """Posts in two rows at z = +-D, wall plates along x, tie beams across, knee braces."""
    out = []
    for i, x in enumerate(xs):
        for s in (-1, 1):
            out += log(f"post{i}{s}", (x, y0, s*D), (x, y0+h, s*D), r, c, ends=False)
            if braces:
                for q in (-1, 1):
                    if xs[0] <= x+q*.5 <= xs[-1]: out.append(rod(f"kn{i}{s}{q}", (x, y0+h-.55, s*D), (x+q*.50, y0+h-.03, s*D), .052, BEAM))
        out += [bx(f"tie{i}", x-.07, x+.07, y0+h-.20, y0+h-.04, -D-.2, D+.2, BEAM, .1)]
    for s in (-1, 1): out.append(bx(f"plate{s}", xs[0]-.3, xs[-1]+.3, y0+h-.06, y0+h+.12, s*D-.085, s*D+.085, BEAM, .1))
    return out

def trusses(xs, D, y0, yr):
    out = []
    for i, x in enumerate(xs):
        out.append(bx(f"king{i}", x-.055, x+.055, y0, yr, -.055, .055, BEAM, .08))
        for s in (-1, 1): out.append(rod(f"raf{i}{s}", (x, y0, s*(D+.12)), (x, yr-.04, 0), .065, BEAM))
    return out


@design("buildings/shelter_canoe")
def shelter_canoe():
    xs, D, h, yr = [-2.45, 0, 2.45], 1.45, 2.25, 3.42
    wood = open_frame(xs, D, 0, h)+trusses(xs, D, h, yr)
    wood.append(rod("ridge_beam", (-2.85, yr-.02, 0), (2.85, yr-.02, 0), .085, BEAM))
    wood.append(side_gable("roof", D+.50, h-.12, yr+.08, -2.9, 2.9, 41, rows=2, poles=(.45,), cross=False, w=.28))
    for x in (-1.6, 1.6):
        wood += log(f"skid{x}", (x, .09, -D-.3), (x, .09, D+.3), .095, "#7c563b")
    for x in (-2.45, 2.45):
        for s in (-1, 1): wood.append(cyl(f"foot{x}{s}", [x, .09, s*D], .15, .18, "#6f5c48", round=.3))
    wood += log("skid_tie", (-2.6, .10, -D), (2.6, .10, -D), .07, "#8d6a4e", ends=False)
    about = ("Mass: an open canoe shed: six round posts with knee braces, wall plates and tie beams, three king post trusses, a ridge beam and a board gable roof in two courses with a holding pole on each slope. Two skid logs on the ground for the canoes (the canoe is not part of it).")
    return about, tags("shelter", ["canoe shed", "boat shed", "open shed", "boathouse", "pavilion"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .85)]


@design("buildings/shed_drying_open")
def shed_drying_open():
    X, D, fl, h, yr = 2.05, 1.30, .55, 2.05, 3.78
    wood = []
    for x in (-X, 0, X):
        for s in (-1, 1): wood += log(f"stub{x}{s}", (x, 0, s*D), (x, fl, s*D), .12, "#76583f", ends=False)
    for s in (-1, 1): wood.append(bx(f"joist{s}", -X-.2, X+.2, fl-.20, fl-.04, s*D-.1, s*D+.1, DARK, .1))
    m = 17; st = (2*X+.36)/m
    wood += [bx(f"deck{i}", -X-.18+i*st+.008, -X-.18+(i+1)*st-.008, fl-.06, fl+(.014 if i % 2 else 0), -D-.18, D+.18, GREY[(i*3) % 4], .04) for i in range(m)]
    wood += [bx("deck_tie", -X-.1, X+.1, fl-.09, fl-.045, -.2, .2, DARK)]
    wood += open_frame([-X, 0, X], D, fl-.02, h)+trusses([-X, X], D, fl+h-.02, yr)
    wood.append(rod("ridge_beam", (-X-.4, yr-.02, 0), (X+.4, yr-.02, 0), .08, BEAM))
    wood.append(side_gable("roof", D+.52, fl+h-.16, yr+.08, -X-.42, X+.42, 43, rows=1, poles=(), cross=False, w=.26))
    # bare drying rails: poles under the plates and a rail rack at one end
    for i, z in enumerate((-.55, .15)):
        wood.append(rod(f"dry{i}", (-X, fl+1.45, z), (X, fl+1.45, z), .045, "#a2805f"))
        for x in (-X, 0, X): wood.append(rod(f"dryhang{i}{x}", (x, fl+1.45, z), (x, fl+h-.1, z), .035, BEAM))
    for j, y in enumerate((.45, .85, 1.25)):
        wood.append(rod(f"rack{j}", (X, fl+y, -D), (X, fl+y, D), .048, "#a2805f"))
    wood.append(bx("rack_post", X-.05, X+.05, fl, fl+1.3, -.05, .05, BEAM, .1))
    # steps
    sx = .9
    for i, (y, z) in enumerate(((.17, D+.72), (.35, D+.45))): wood.append(bx(f"tread{i}", sx-.5, sx+.5, y-.04, y+.04, z-.15, z+.15, "#a2805f", .1))
    for s in (-1, 1): wood.append(rod(f"string{s}", (sx+s*.52, .04, D+.95), (sx+s*.52, fl-.05, D+.12), .06, BEAM))
    about = ("Mass: an open drying shed: a plank deck on short log stubs, six posts with knee braces and plates, a board gable roof on two king post trusses, hanging poles under the roof and a three rail rack at one end, two open steps in front. Bare: no fish.")
    return about, tags("shed", ["drying shed", "fish drying shed", "open shed", "smoking platform", "pavilion"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .85)]


@design("buildings/house_sod")
def house_sod():
    rn = random.Random(19)
    def mound(c, grow=0.0):
        return [ball("dome", [0, -.1, -.45], [4.7+grow, 3.9+grow, 3.9+grow], c), ball("l1", [-1.35, .25, .0], [2.0+grow, 1.7+grow, 2.3+grow], c, blend=.25),
                ball("l2", [1.40, .2, -.3], [2.0+grow, 1.8+grow, 2.2+grow], c, blend=.25), ball("l3", [.3, .9, -1.3], [2.2+grow, 1.8+grow, 2.0+grow], c, blend=.25)]
    hole = lambda c: grp("hole", [bx("pass", -.66, .66, -.2, 1.68, .15, 3.0, c)], mode="sub")
    floor = lambda c: bx("floor", -4, 4, -3, 0, -4, 4, c, mode="sub")
    E, EL, ED = "#77593d", "#8a6b49", "#4f3a28"
    earth = [grp("mound", mound(E)+[hole(ED), floor(E)])]
    for i in range(14):
        a = rn.uniform(0, 2*math.pi); y = rn.uniform(.25, 1.1); rr = 2.1*math.sqrt(max(0, 1-((y+.1)/2.1)**2))
        x, z = rr*math.cos(a)*1.05, -.45+rr*math.sin(a)*.9
        if not (z > .1 and abs(x) < 1.1): earth.append(ball(f"clod{i}", R([x, y, z]), R([rn.uniform(.3, .55)]*3), [EL, E, EL][i % 3], blend=.05))
    cap = [grp("skin", mound("#69793a", .10)), grp("in", mound("#69793a", -.14), mode="sub"),
           bx("top", -4, 4, -3, 1.12, -4, 4, "#69793a", mode="sub"), bx("front", -1.0, 1.0, 0, 2.02, .2, 3, "#69793a", mode="sub")]
    cap += [box(f"ragged{i}", R([2.15*math.cos(i*math.pi/4+.3), 1.18, -.45+1.9*math.sin(i*math.pi/4+.3)]), [.7, .5, .7], "#69793a", rotate=[0, 40+i*31, 0], mode="sub", round=.9) for i in range(8)]
    tufts = []
    for i in range(18):
        a = i*2.4; rr = .25+1.15*math.sqrt(i/18); x, z = rr*math.cos(a), -.6+rr*math.sin(a)
        y = -.1+1.95*math.sqrt(max(0, 1-(x/2.35)**2-((z+.45)/1.95)**2))
        if z > .35 and abs(x) < .9: continue
        tufts.append(box(f"tuft{i}", R([x, y, z]), [.16, .30, .13], ["#7d8c40", "#8d9a4b", "#6f7f36"][i % 3], cone=.8, rotate=R([rn.uniform(-25, 25), rn.uniform(0, 90), rn.uniform(-25, 25)])))
    wood = []
    zf = 1.82
    for s in (-1, 1):
        wood += log(f"jamb{s}", (s*.72, 0, zf), (s*.66, 1.98, zf-.05), .12, "#96735a")
        wood += log(f"brace{s}", (s*1.55, 0, zf+.08), (s*.82, 1.52, zf-.02), .095, "#8d6a4e")
        wood += log(f"prop{s}", (s*1.85, .1, zf-.45), (s*1.05, 1.30, zf-.75), .08, "#86654d")
        wood.append(wallrun(f"lining{s}", .25, zf, 0, lambda u: 1.68, s*.68, .09, 3+s, axis="z", w=.24))
        wood += log(f"plate{s}", (s*.68, 1.70, .1), (s*.68, 1.70, zf+.22), .095, BEAM)
    wood += log("lintel", (-1.02, 1.80, zf), (1.02, 1.80, zf), .13, "#96735a")
    wood += log("lintel2", (-.95, 2.04, zf-.12), (.95, 2.04, zf-.12), .09, BEAM)
    wood += [bx(f"roof{i}", -.86, .86, 1.73, 1.86+(.02 if i % 2 else 0), .2+i*.3, .48+i*.3, GREY[i % 4], .1) for i in range(5)]
    wood.append(wallrun("back", -.66, .66, 0, lambda u: 1.72, .24, .09, 9, w=.22, pal=["#3a281b", "#332317", "#402d1f", "#38271a"]))
    stones = []
    for i, (x, y, z, sz) in enumerate(((1.20, .17, 1.90, .48), (1.62, .13, 1.65, .36), (1.30, .50, 1.66, .38), (1.02, .75, 1.55, .28), (-1.22, .18, 1.88, .50), (-1.68, .14, 1.60, .38),
                                      (-1.30, .52, 1.64, .36), (-1.05, .80, 1.52, .28), (-.92, .09, 2.15, .24), (1.9, .10, 1.25, .28), (-2.0, .10, 1.15, .28))):
        stones.append(stone(f"st{i}", (x, y*1.1, z), (sz*1.22, sz*.9, sz*1.05), 40+i))
    about = ("Mass: a house under a great earth mound covered with turf and grass tufts. Cut: a passage into the front, lined with boards and roofed with planks behind a doorway of two heavy posts and lintels, braced by slanting logs. Added: clods of soil and boulders banked at the entrance.")
    return about, tags("house", ["sod house", "earth lodge", "turf house", "pit house", "mound house", "dugout"], "ground", {"Earth": M("soil"), "Grass": M("grass"), "Wood": CEDAR, "Stone": SM}), \
        [L("Earth", earth, .98), L("Grass", cap+tufts, .96), L("Wood", wood, .85), L("Stone", stones, .93)]


@design("buildings/rack_shelves_thatch")
def rack_shelves_thatch():
    from he18 import thatch
    X, D = 1.55, .66; wood, rope, stones = [], [], []
    for sx in (-1, 0, 1):
        for sz in (-1, 1):
            x, z = sx*X, sz*D
            wood += log(f"post{sx}{sz}", (x, .08, z), (x, 2.55, z), .065, "#a2805f", ends=False)
    for sx in (-1, 1):
        for sz in (-1, 1): stones.append(bx(f"pad{sx}{sz}", sx*X-.16, sx*X+.16, 0, .12, sz*D-.16, sz*D+.16, ST_L, .2))
    stones += [bx(f"pad_m{sz}", -.14, .14, 0, .12, sz*D-.14, sz*D+.14, ST, .2) for sz in (-1, 1)]
    for j, y in enumerate((.52, 1.12, 1.72)):
        for sz in (-1, 1):
            wood.append(rod(f"rail{j}{sz}", (-X-.18, y, sz*D), (X+.18, y, sz*D), .052, BEAM))
            for sx in (-1, 0, 1): rope += wrap(f"l{j}{sz}{sx}", (sx*X, y+.02, sz*D), "y", .066, .04, 3)
        wood.append(grp(f"slats{j}", [box("slat", [0, y+.065, 0], [.15, .045, 2*D+.20], ["#96735a", "#8d5f45", "#a27f62"][j])], repeat=lin(15, 1, 1, .214, 0, 0)))
    for sz in (-1, 1): wood.append(rod(f"plate{sz}", (-X-.25, 2.44, sz*D), (X+.25, 2.44, sz*D), .06, BEAM))
    for sx in (-1, 0, 1):
        wood.append(rod(f"tie{sx}", (sx*X, 2.46, -D-.18), (sx*X, 2.46, D+.18), .055, BEAM))
        for s in (-1, 1): wood.append(rod(f"raf{sx}{s}", (sx*X, 2.45, s*D), (sx*X, 3.04, 0), .05, BEAM))
    A = 36; run = (D+.40)/cos(A); apex = 3.04
    th, top = thatch("th", apex, A, run, -X-.34, X+.34, .14, 7, ridge=.13)
    straw = tint(th, {"#cba968": "#a88b66", "#c4a05e": "#967a58", "#8f7240": "#6b543a"})
    wood.append(rod("ridge_pole", (-X-.3, 3.0, 0), (X+.3, 3.0, 0), .06, BEAM))
    th_g = [grp("thatch", [grp("turn", straw, rotate=[0, 90, 0])])]
    for s in (-1, 1):
        for f in (.30, .72):
            z = s*f*run*cos(A); y = apex-f*run*sin(A)+.165/cos(A)
            wood.append(rod(f"hold{s}{f}", (-X-.30, y, z), (X+.30, y, z), .04, "#a2805f"))
    for i in range(5):
        x = -X+.15+i*(2*X-.3)/4
        for s in (-1, 1): wood.append(rod(f"stick{i}{s}", (x+s*.03, top-.14, s*.20), (x+s*.03, top+.26, -s*.14), .034, "#8d6a4e"))
    about = ("Mass: a shelf rack of six poles on flat stones: three shelves of spaced slats on lashed rails, under a thatched gable roof held down by poles with crossed sticks on the ridge. Bare: nothing on the shelves.")
    return about, tags("rack", ["drying rack", "shelf rack", "thatched rack", "storage shelves", "food rack"], "ground", {"Wood": CEDAR, "Thatch": M("thatch"), "Rope": RM, "Stone": SM}), \
        [L("Wood", wood, .85), L("Thatch", th_g, .96), L("Rope", rope, .95), L("Stone", stones, .92)]


def tint(x, pal):
    if isinstance(x, list): return [tint(q, pal) for q in x]
    if "color" in x: x["color"] = pal.get(x["color"], x["color"])
    for q in x.get("children", []): tint(q, pal)
    return x


@design("buildings/table_shelter")
def table_shelter():
    X, D = 1.45, .72; yb, yf = 2.14, 2.34
    wood = []
    for sx in (-1, 1):
        x = sx*X
        wood += log(f"pf{sx}", (x, 0, D), (x, yf, D), .08, "#96735a", ends=False)+log(f"pb{sx}", (x, 0, -D), (x, yb, -D), .08, "#8d6a4e", ends=False)
        wood.append(rod(f"cross{sx}", (x, yb-.10, -D-.38), (x, yf-.04, D+.38), .065, BEAM))
        wood.append(rod(f"low{sx}", (x, .28, -D), (x, .28, D), .05, BEAM))
        for s, y in ((1, yf), (-1, yb)): wood.append(rod(f"kn{sx}{s}", (x, y-.55, s*D), (x-sx*.46, y-.04, s*D), .045, BEAM))
    for s, y in ((1, yf), (-1, yb)): wood.append(bx(f"beam{s}", -X-.30, X+.30, y-.07, y+.08, s*D-.075, s*D+.075, BEAM, .1))
    wood.append(slope("roof", (-D-.42, yb-.005), (D+.42, yf+.075), -X-.42, X+.42, 47, rows=1, w=.26, t=.055, pal=GREY, jit=.10, bed=BEAM))
    for f in (.14, .5, .86):
        z, y = at_slope((-D-.42, yb-.005), (D+.42, yf+.075), f*math.hypot(2*D+.84, .28), .11)
        wood.append(rod(f"batten{f}", (-X-.50, y, z), (X+.50, y, z), .045, "#a2805f"))
    # table between the posts
    for i in range(4):
        z = -D+.14+i*.29
        wood.append(bx(f"top{i}", -X-.14, X+.14, .84, .91+(.012 if i % 2 else 0), z, z+.275, GREY[(i+1) % 4], .05))
    for sx in (-1, 0, 1):
        wood.append(bx(f"bearer{sx}", sx*X-.06, sx*X+.06, .73, .85, -D-.02, D+.02, DARK, .1))
    wood += [bx(f"rail{s}", -X, X, .72, .82, s*(D-.04)-.04, s*(D-.04)+.04, BEAM, .1) for s in (-1, 1)]
    wood += log("leg_mf", (0, 0, D-.14), (0, .8, D-.14), .065, "#8d6a4e", ends=False)+log("leg_mb", (0, 0, -D+.14), (0, .8, -D+.14), .065, "#8d6a4e", ends=False)
    about = ("Mass: a work shelter: four posts with knee braces under a single pitched roof of boards and three battens, and between them a long plank work table on bearers with two middle legs. Bare: nothing on or under the table.")
    return about, tags("shelter", ["work shelter", "cutting table", "fish cleaning table", "market stall", "workbench"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .85)]


def pile(n, x, z, h, r=.11): 
    return log(n, (x, 0, z), (x, h, z), r, "#8a6c52")+[cyl(n+"wet", [x, .12, z], r+.006, .24, "#5c5a3a", round=.02), box(n+"split", [x+r, h*.6, z], [.04, h*.5, .016], DARK, mode="sub")]

def deck_planks(x0, x1, z0, z1, y, seed, pitch=.2):
    """Planks running along z, laid side by side along x, ends uneven."""
    rn = random.Random(seed); m = round((x1-x0)/pitch); st = (x1-x0)/m
    return [bx(f"pl{i}", x0+i*st+.008, x0+(i+1)*st-.008, y-.07, y+rn.uniform(-.006, .012), z0-rn.uniform(0, .07), z1+rn.uniform(0, .07), GREY[(i+rn.randrange(2)) % 4], .05) for i in range(m)]


@design("docks/dock_low")
def dock_low():
    X, D, y = 2.0, .78, .80; wood, rope = [], []
    for i, x in enumerate((-1.62, 0, 1.62)):
        for s in (-1, 1):
            wood += pile(f"p{i}{s}", x, s*(D+.09), 1.42+(.05 if (i+s) % 2 else -.02))
            rope += wrap(f"w{i}{s}", (x, y+.20, s*(D+.09)), "y", .112, .04, 2)
        wood.append(bx(f"bear{i}", x-.075, x+.075, y-.23, y-.06, -D-.30, D+.30, BEAM, .08))
    for s in (-1, 1): wood.append(bx(f"string{s}", -X+.04, X-.04, y-.16, y-.05, s*(D-.2)-.07, s*(D-.2)+.07, DARK, .08))
    wood += deck_planks(-X, X, -D, D, y, 5)
    about = ("Mass: a low landing stage: planks laid across two stringers and three bearers, carried by three pairs of round piles that stand well above the deck for mooring, turns of rope on each. Ends flat.")
    return about, tags("dock", ["jetty", "landing stage", "pier", "wooden dock", "boat landing"], "ground", {"Wood": CEDAR, "Rope": RM}), [L("Wood", wood, .86), L("Rope", rope, .95)]


@design("docks/dock_square")
def dock_square():
    X, y = 1.45, 1.35; P = 1.30; wood = []
    k = 0
    for i, x in enumerate((-P, 0, P)):
        for j, z in enumerate((-P, 0, P)):
            h = y-.1 if (i == 1 and j == 1) else y+.62+((i*2+j) % 3)*.06
            px, pz = x*(1.09 if i != 1 else 1), z*(1.09 if j != 1 else 1)
            wood += pile(f"p{i}{j}", px, pz, h, .12)
    for i, x in enumerate((-1.42, 0, 1.42)):
        wood.append(bx(f"bear{i}", x-.085, x+.085, y-.27, y-.08, -X-.22, X+.22, BEAM, .08))
    for s in (-1, 1):
        wood.append(bx(f"cap{s}", -X-.2, X+.2, y-.44, y-.26, s*1.42-.085, s*1.42+.085, DARK, .08))
    wood += deck_planks(-X, X, -X, X, y, 9, .207)
    for s in (-1, 1):
        wood += [rod(f"diag_z{s}", (s*.05, .22, P*1.09+.02), (s*P*1.09, y-.35, P*1.09+.02), .06, "#a2805f"),
                 rod(f"diag_x{s}", (P*1.09+.02, .22, s*.05), (P*1.09+.02, y-.35, s*P*1.09), .06, "#a2805f")]
    about = ("Mass: a square dock on nine round piles: eight rise above the deck as mooring posts, the middle one stops under it. Cap beams, three bearers, a plank deck, diagonal braces on two sides.")
    return about, tags("dock", ["pile dock", "wooden platform", "pier", "jetty", "landing"], "ground", {"Wood": CEDAR}), [L("Wood", wood, .86)]


def count(x): return sum(count(q) for q in x["children"]) if "children" in x else 1
def main(args):
    nf = ROOT / "_scratch/sh19/numbers.json"; nf.parent.mkdir(parents=True, exist_ok=True); nums = json.loads(nf.read_text()) if nf.exists() else {}
    for t in args or list(TYPES):
        about, tg, layers = FUN[t](); d = ROOT / TYPES[t] / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        (d / f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1, default=float))
        print(f"{TYPES[t]}:{nums[t]}", sum(count(x) for l in layers for x in l["shapes"]))
    nf.write_text(json.dumps(nums))
if __name__ == "__main__":
    main(sys.argv[1:])
