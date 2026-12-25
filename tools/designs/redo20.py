"""REDO20: mop, hay bale, snowman, roller skate, lunch box, playpen, medal, lipstick, ketchup, mustard, jam, milkshake.
Usage: python tools/designs/redo20.py type ...   (writes candidates/c02.json)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L

FUN, DIRS = {}, {}
def design(path):
    def f(fn):
        t = path.split("/")[-1]; DIRS[t] = path; FUN[t] = fn; return fn
    return f
def r5(v): return round(float(v), 5)
def P(*v): return [r5(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def bx(n, x0, x1, y0, y1, z0, z1, c, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, **k)
def cylx(n, x0, x1, r, c, y=0, z=0, **k): return cyl(n, P((x0+x1)/2, y, z), r, r5(x1-x0), c, axis="x", **k)
def cyly(n, y0, y1, r, c, x=0, z=0, **k): return cyl(n, P(x, (y0+y1)/2, z), r, r5(y1-y0), c, **k)
def cylz(n, z0, z1, r, c, x=0, y=0, **k): return cyl(n, P(x, y, (z0+z1)/2), r, r5(z1-z0), c, axis="z", **k)
def oval(n, a, sx, sy, sz, c, **k): return S("sphere", n, P(*a), P(sx, sy, sz), c, **k)
def rod(n, a, b, r, c, rd=1, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r5(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def path(n, pts, r, c, **k):
    """Tube along points."""
    return grp(n, [rod(f"{n}{i}", a, b, r, c) for i, (a, b) in enumerate(zip(pts, pts[1:])) if math.dist(a, b) > 1e-4], **k)
def smooth(pts, sub=5):
    """Catmull-Rom through tuples of any length."""
    q = [pts[0], *pts, pts[-1]]; out = []
    for a, b, c_, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(sub):
            t = i/sub
            out.append(tuple(.5*(2*b[j]+(c_[j]-a[j])*t+(2*a[j]-5*b[j]+4*c_[j]-d[j])*t*t+(3*b[j]-a[j]-3*c_[j]+d[j])*t**3) for j in range(len(b))))
    out.append(pts[-1])
    return out
def sweep(n, pts, c, sub=5, blend=0, **k):
    """Smooth tapering rod through (x, y, z, radius) points."""
    p = smooth(pts, sub)
    return grp(n, [rod(f"{n}{i}", a[:3], b[:3], (a[3]+b[3])/2, c, blend=blend) for i, (a, b) in enumerate(zip(p, p[1:]))], **k)
def lx(n, at, prof, c, **k): return lathe(n, P(*at), [P(*p) for p in prof], c, **k)
def ring(n, y0, y1, ro, ri, c, x=0, z=0, rd=0, **k):
    return grp(n, [cyly("o", y0, y1, ro, c, round=rd), cyly("i", y0-.004, y1+.004, ri, c, mode="sub")], at=P(x, 0, z), **k)
def torus(n, at, R, t, c, **k):
    prof = [P(R-t*.3, -t), P(R+t*.6, -t*.8), P(R+t, 0), P(R+t*.6, t*.8), P(R-t*.3, t)]
    return grp(n, [lathe("out", [0, 0, 0], prof, c), cyl("in", [0, 0, 0], r5(R-t), r5(4*t), c, mode="sub")], at=P(*at), **k)
def meta(d): return json.loads((ROOT/d/"meta.json").read_text(encoding="utf8"))["tags"]
def out(about, tg, layers): return {"about": about, "tags": tg, "layers": layers}

# ====================================================================== MOP
@design("everyday/props/household/mop")
def mop():
    BL, BLD, BLR = "#2a72cf", "#1b4f93", "#4a93e6"
    WD, WDD = "#c99a5b", "#a4763f"
    STL, STD, GRIP = "#b4bcc4", "#7d858e", "#2c3038"
    rnd = random.Random(4)
    H = .30  # bucket height
    def rr(y): return .128+.037*y/H
    bucket = [lx("pail", (0, H/2, 0), [(.118, -.15), (.130, -.142), (.134, -.10), (.163, .14), (.165, .15)], BL),
              lx("inside", (0, H/2+.012, 0), [(.11, -.148), (.121, -.13), (.153, .15), (.158, .17)], BLD, mode="sub"),
              ring("foot_line", .03, .042, .2, rr(.036)-.004, BLD, mode="sub"),
              ring("band", .245, .258, rr(.252)+.006, rr(.252)-.008, BL, rd=.3),
              ring("rim", .288, .308, .175, .156, BLR, rd=.35),
              grp("ears", [box("ear", [.168, .272, 0], [.022, .04, .035], BL, round=.35), cylx("pin", .165, .19, .008, BLD, y=.27)], mirror="x")]
    # wringer: a sieve cone sitting in the back of the rim
    wz = -.075
    wr = [grp("cone", [lx("w", (0, .285, wz), [(.045, -.06), (.085, .03), (.09, .042)], BLR), lx("wi", (0, .292, wz), [(.038, -.06), (.076, .03), (.083, .05)], BLD, mode="sub"),
                       grp("slots", [box("slot", [0, 0, 0], [.04, .048, .011], BLD, round=.4)], at=[0, .272, wz], repeat=rad(12, .068), mode="sub")]),
          bx("tab", -.028, .028, .308, .324, -.19, -.15, BL, round=.3)]
    bucket += wr
    # wire handle folded down to the front, resting on the rim
    arc = [(.180, .27, 0)] + [(.182*cs(a), .27+.052*sn(a), .178*sn(a)+.002) for a in range(10, 171, 16)] + [(-.180, .27, 0)]
    arc = [(x, min(y, .32), z) for x, y, z in arc]
    steel = [path("wire", arc, .0055, STL),
             cylx("grip", -.045, .045, .014, GRIP, y=arc[6][1], z=.176, round=.5),
             grp("grip_grooves", [ring("g", -.003, .003, .03, .0125, GRIP)], at=[0, arc[6][1], .176], rotate=[0, 0, 90], mode="sub")]
    # mop head: clamp above the wringer, strands draped over the rim
    cx, cy, cz = .012, .425, .0
    steel += [cyly("clamp", cy-.02, cy+.035, .036, STL, x=cx, z=cz, round=.25), cyly("collar", cy+.03, cy+.085, .022, STD, x=cx, z=cz, round=.3),
              cyly("band", cy-.012, cy+.0, .041, STD, x=cx, z=cz, round=.2), cylz("screw", .02, .05, .008, STD, x=cx, y=cy+.014, round=.3)]
    cot = [oval("knot", (cx, cy-.035, cz), .11, .075, .11, "#e6dfca")]
    cols = ["#f1ecdc", "#e7dfc8", "#ddd3b8", "#eee7d2"]
    n = 40
    for i in range(n):
        a = 360*i/n + rnd.uniform(-4, 4); lay = i % 3
        front = 38 < a % 360 < 142          # the front strands hang into the bucket, leaving rim and handle in sight
        over = not front and not (lay == 2 and i % 2)
        c, s = cs(a), sn(a)
        dist = math.hypot(cx, cz)
        rim_d = .172 + .006*lay + rnd.uniform(-.002, .004)   # distance from the bucket axis where it crosses the rim
        def at(d, y, da=0):
            return (cs(a+da)*d, y, sn(a+da)*d)
        tw = rnd.uniform(-7, 7)
        p0 = (cx+c*.025, cy-.015, cz+s*.025)
        if over:
            drop = rnd.uniform(.05, .17)
            pts = [p0, (cx+c*.075, cy-.012-.012*lay, cz+s*.075), at(rim_d*.86, .352+.008*lay, tw*.3), at(rim_d+.006, .316+.006*lay, tw*.6),
                   at(rim_d+.016+rnd.uniform(0, .012), .27, tw), at(rim_d+.012+rnd.uniform(-.008, .02), .31-drop, tw*1.3+rnd.uniform(-6, 6))]
        elif front:
            pts = [p0, (cx+c*.07, cy-.02-.01*lay, cz+s*.07), at(.118, .345+.012*lay, tw), at(.128, .29, tw*1.5), at(.115, .23+rnd.uniform(-.02, .03), tw*2)]
        else:
            pts = [p0, (cx+c*.06, cy-.03, cz+s*.06), at(.10, .325, tw), at(.11, .26, tw*1.5), at(.095, .2+rnd.uniform(-.02, .03), tw*2)]
        col = cols[rnd.randrange(4)]
        sm = smooth(pts, 2)
        cot.append(path(f"strand{i}", sm, .0085+rnd.uniform(-.001, .0012), col))
        e, f = sm[-1], sm[-2]
        cot.append(oval(f"end{i}", e, .022, .022, .022, col))
    # turned handle leaning back and aside
    a0 = (cx, cy+.06, cz); top = (cx+.11, 1.36, cz-.19)
    def on(t): return tuple(a0[j]+(top[j]-a0[j])*t for j in range(3))
    wood = [rod("pole", a0, top, .015, WD, rd=.4), rod("neck", on(0), on(.05), .0175, WDD, rd=.3),
            rod("swell", on(.86), on(1.0), .019, WD, rd=.8), rod("ring1", on(.855), on(.868), .0215, WDD, rd=.3), rod("ring2", on(.835), on(.843), .019, WDD, rd=.3),
            oval("knob", on(1.012), .048, .048, .048, WD)]
    steel.append(path("loop", [on(1.02), (top[0]+.02, 1.405, top[2]-.006), (top[0]+.04, 1.388, top[2]-.008), (top[0]+.022, 1.368, top[2]-.004)], .0045, STL))
    tg = meta(DIRS["mop"]); tg["layers"] = {"Plastic_bucket": {"material": "plastic", "hollow": True}, "Cotton": {"material": "cotton"}, "Wood": {"material": "wood"}, "Steel": {"material": "steel"}}
    return out("Cotton string mop resting in the wringer of a blue bucket: draped strands, clamp, turned wooden handle, rim and wire carrying handle.", tg,
               [L("Plastic_bucket", bucket, .35), L("Cotton", cot, .9), L("Wood", wood, .6), L("Steel", steel, .3, 1)])

# ====================================================================== HAY BALE
@design("everyday/props/nature/hay_bale")
def hay_bale():
    rnd = random.Random(7)
    C = ["#f0d176", "#e3bd5a", "#f8e097", "#cfa748", "#fdeaae"]
    BASE, DEEP = "#e6c263", "#cda648"
    W, H, D = 1.12, .50, .58
    body = []
    xs = [(-.57, -.27, .012, 1.2), (-.29, .27, -.004, -.8), (.25, .56, .006, 1.6)]
    for i, (a, b, dy, ry) in enumerate(xs):
        body.append(box(f"mass{i}", [(a+b)/2, H/2+dy/2+.004, rnd.uniform(-.008, .008)], P(b-a, H-.02+dy, D-.02+rnd.uniform(-.01, .02)), BASE, round=.22, blend=.025, rotate=[0, ry, ry*.5]))
    body += [oval("bulge_top", (-.02, H-.09, .02), .5, .17, .45, BASE, blend=.06), oval("bulge_front", (.03, .25, D/2-.08), .46, .36, .19, BASE, blend=.06),
             oval("bulge_back", (-.06, .24, -D/2+.08), .5, .34, .18, BASE, blend=.06),
             bx("floor", -1, 1, -.4, .0, -1, 1, DEEP, mode="sub")]
    # layers of flakes
    x = -.47
    i = 0
    while x < .5:
        if min(abs(x-.27), abs(x+.27)) > .05:
            body.append(box(f"flake{i}", [r5(x), H/2, 0], [.008, 1.2, 1.2], DEEP, mode="seam", blend=.007, rotate=[rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-4, 4)]))
        x += rnd.uniform(.11, .17); i += 1
    for sx in (-.27, .27):
        body.append(grp(f"pinch{sx}", [bx("o", sx-.022, sx+.022, -.2, H+.2, -.6, .6, DEEP), bx("i", sx-.3, sx+.3, .02, H-.028, -D/2+.03, D/2-.03, DEEP, mode="sub", round=.2)], mode="sub"))
    def tufts(n, fn, um, ur, vm, vr, size, rot):
        k = 0
        while k < n:
            u, v = um+rnd.uniform(-ur, ur), vm+rnd.uniform(-vr, vr)
            at = fn(u, v)
            if min(abs(at[0]-.27), abs(at[0]+.27)) < .055: continue
            body.append(oval(f"tuft{len(body)}", at, *size(rnd.uniform(.8, 1.25)), C[rnd.randrange(5)], rotate=rot(rnd.uniform(-28, 28)), blend=.004)); k += 1
    tufts(75, lambda u, v: (u, H-.02+rnd.uniform(-.004, .006), v), 0, .48, 0, .23, lambda m: (.026*m, .024, .15*m), lambda a: [0, a+(70 if rnd.random() < .2 else 0), 0])
    for s in (1, -1):
        tufts(55, lambda u, v, s=s: (u, v, s*(D/2-.022+rnd.uniform(-.004, .005))), 0, .48, H/2+.005, .18, lambda m: (.026*m, .14*m, .024), lambda a: [0, 0, a])
        tufts(32, lambda u, v, s=s: (s*(.546+rnd.uniform(-.004, .007)), v, u), 0, .21, H/2+.005, .18, lambda m: (.028, .085*m, .03*m), lambda a: [a*3, 0, 0])
    straws = []
    def straw(a, b, r, c): straws.append(rod(f"s{len(straws)}", a, b, r, c))
    def free(x): return min(abs(x-.27), abs(x+.27)) > .045
    def lay_face(n, fn, um, ur, vm, vr, ang, spread):
        k = 0
        while k < n:
            u, v = um+rnd.uniform(-ur, ur), vm+rnd.uniform(-vr, vr)
            t = math.radians(ang+rnd.uniform(-spread, spread)); l = rnd.uniform(.06, .14)
            du, dv = math.cos(t)*l/2, math.sin(t)*l/2
            a, b = fn(u-du, v-dv, rnd.uniform(.002, .008)), fn(u+du, v+dv, rnd.uniform(.01, .028))
            if not (free(a[0]) and free(b[0])): continue
            straw(a, b, rnd.uniform(.0048, .0068), C[rnd.randrange(5)]); k += 1
    lay_face(80, lambda u, v, h: (u, H-.014+h, v), 0, .48, 0, .23, 80, 40)          # top, across
    for s in (1, -1):
        lay_face(55, lambda u, v, h, s=s: (u, v, s*(D/2-.014+h)), 0, .48, H/2, .19, 85, 35)  # front and back, upright
        lay_face(40, lambda u, v, h, s=s: (s*(.553+h), v, u), 0, .22, H/2, .19, 45, 90)     # cut ends, every way
    # thick loose straws and tufts along the edges
    edges = []
    for sy in (.03, H-.03):
        for sz in (-D/2+.03, D/2-.03):
            for k in range(11):
                edges.append((rnd.uniform(-.5, .5), sy, sz, 0, 1 if sy > .2 else -.1, 1 if sz > 0 else -1))
        for sx in (-.53, .53):
            for k in range(6):
                edges.append((sx, sy, rnd.uniform(-.24, .24), 1 if sx > 0 else -1, 1 if sy > .2 else -.1, 0))
    for sx in (-.53, .53):
        for sz in (-.26, .26):
            for k in range(4):
                edges.append((sx, rnd.uniform(.05, .45), sz, 1 if sx > 0 else -1, 0, 1 if sz > 0 else -1))
    for x, y, z, ox, oy, oz in edges:
        if not free(x): continue
        d = [ox*rnd.uniform(.3, 1)+rnd.uniform(-.8, .8), oy*rnd.uniform(.2, 1)+rnd.uniform(-.4, .4), oz*rnd.uniform(.3, 1)+rnd.uniform(-.8, .8)]
        n = math.hypot(*d); l = rnd.uniform(.05, .11)
        a = (x-ox*.012, y-(.012 if y > .2 else -.012), z-oz*.012)
        b = (a[0]+d[0]/n*l, max(.008, a[1]+d[1]/n*l), a[2]+d[2]/n*l)
        straw(a, b, rnd.uniform(.0055, .0075), C[rnd.choice([0, 2, 4])])
    for x, z, t in [(-.3, .34, 20), (.18, .355, -35), (.42, .32, 60)]:
        straw((x, .007, z), (x+.14*cs(t), .007, z+.14*sn(t)), .0065, C[2])
        straw((x+.05, .007, z-.08), (x+.05, .012, z+.03), .0062, C[0])
    cords = []
    for sx in (-.27, .27):
        y0, y1, z1 = .012, H-.02, D/2-.012
        pts = [(sx, y0, -z1+.05), (sx, y0, z1-.05), (sx, y0+.05, z1), (sx, H*.5, z1+.014), (sx, y1-.05, z1), (sx, y1, z1-.05), (sx, y1+.012, 0), (sx, y1, -z1+.05), (sx, y1-.05, -z1), (sx, H*.5, -z1-.014), (sx, y0+.05, -z1), (sx, y0, -z1+.05)]
        cords.append(path(f"cord{sx}", pts, .0095, "#8a6236"))
        cords += [oval(f"knot{sx}", (sx, y1+.012, .08), .034, .026, .034, "#6c4c2b"), rod(f"tail{sx}", (sx, y1+.012, .08), (sx+.04, y1+.03, .12), .007, "#7c5a35"), rod(f"tail2{sx}", (sx, y1+.012, .08), (sx-.025, y1+.028, .13), .007, "#7c5a35")]
    return out("Rectangular hay bale: uneven flakes pinched by two knotted cords, straws lying over every face and loose ones along the edges.", meta(DIRS["hay_bale"]),
               [L("Straw", body+[grp("straws", straws)], .9), L("Rope", cords, .9)])

# ====================================================================== SNOWMAN
@design("everyday/props/nature/snowman")
def snowman():
    rnd = random.Random(11)
    SN, SN2, COAL, CAR, CARD, RED, RED2, WD, WD2 = "#eef3f8", "#dde8f2", "#23262b", "#ee7a1c", "#c35a10", "#c9242f", "#9c1a24", "#6b4527", "#57361d"
    def snowball(n, c, r, seed, lumps=9):
        rg = random.Random(seed)
        kids = [oval("core", c, 2*r, 1.86*r, 1.94*r, SN)]
        for i in range(lumps):
            th, ph = rg.uniform(0, 360), rg.uniform(-55, 65)
            d = (cs(ph)*cs(th), sn(ph), cs(ph)*sn(th))
            s = r*rg.uniform(.55, .85)
            kids.append(oval(f"lump{i}", [c[j]+d[j]*(r*1.0-s/2) for j in range(3)], s, s*.85, s, SN, blend=r*.16))
        for i in range(5):
            th, ph = rg.uniform(120, 420), rg.uniform(-20, 70)
            if 40 < th % 360 < 140: th += 130
            d = (cs(ph)*cs(th), sn(ph), cs(ph)*sn(th))
            s = r*rg.uniform(.45, .7)
            kids.append(oval(f"dent{i}", [c[j]+d[j]*(r*1.0+s*.36) for j in range(3)], s, s, s, SN, mode="sub", blend=r*.12))
        return grp(n, kids, blend=.025)
    b1, b2, b3 = (0, .32, 0), (0, .77, 0), (0, 1.14, .005)
    R1, R2, R3 = .345, .25, .185
    snow = [snowball("base", b1, R1, 3, 11), snowball("middle", b2, R2, 8, 9), snowball("head", b3, R3, 21, 7),
            bx("floor", -1, 1, -.4, .025, -1, 1, SN2, mode="sub")]
    def onball(c, r, x, y, sink=0.0):
        dx, dy = x-c[0], y-c[1]
        return (x, y, c[2]+math.sqrt(max(0, r*r-dx*dx-dy*dy))*.985-sink)
    def coal(n, at, s, seed):
        rg = random.Random(seed)
        return grp(n, [box("a", [0, 0, 0], [s, s*.9, s*.8], COAL, round=.08, rotate=[rg.uniform(-25, 25), rg.uniform(-25, 25), rg.uniform(0, 80)]),
                       box("b", [0, 0, 0], [s*.95, s*.95, s], COAL, mode="intersect", rotate=[45+rg.uniform(-10, 10), rg.uniform(20, 50), 20]),
                       ball("round", [0, 0, 0], s*1.08, COAL, mode="intersect"),
                       box("facet", [s*.45, s*.4, s*.4], [s*.5]*3, "#343941", mode="sub", rotate=[30, 40, 45])], at=P(*at))
    coals = [coal("eye_l", onball(b3, R3, -.062, 1.19, -.008), .05, 1), coal("eye_r", onball(b3, R3, .062, 1.19, -.008), .047, 2)]
    for i, (x, y) in enumerate([(-.08, 1.098), (-.043, 1.072), (0, 1.062), (.043, 1.072), (.08, 1.099)]):
        coals.append(coal(f"mouth{i}", onball(b3, R3, x, y, -.002), .027, 10+i))
    for i, y in enumerate([.83, .72]):
        coals.append(coal(f"button{i}", onball(b2, R2, 0, y, -.008), .052, 30+i))
    coals.append(coal("button2", onball(b1, R1, .004, .50, -.008), .056, 35))
    nz = b3[2]+R3-.03
    nose = [sweep("carrot", [(0, 1.135, nz, .036), (.004, 1.137, nz+.06, .029), (.008, 1.132, nz+.12, .019), (.018, 1.118, nz+.175, .007)], CAR, sub=5)]
    nose += [torus(f"crease{i}", (.002+.002*i, 1.136-.002*i, nz+.045+.036*i), .033-.0075*i, .0028, CARD, rotate=[90+4*i, 0, 8-9*i], mode="sub") for i in range(3)]
    # scarf: knitted band with ribs, knot, two hanging tails with fringe
    ny = .975
    scarf = [grp("band", [lx("wrap", (0, ny, .005), [(.12, -.058), (.168, -.045), (.182, -.01), (.166, .018), (.170, .028), (.148, .052), (.11, .06)], RED),
                          cyl("hole", [0, ny, .005], .105, .4, RED, mode="sub"),
                          grp("ribs", [box("rib", [0, 0, 0], [.03, .2, .011], RED2, round=.5, rotate=[0, 0, 14])], at=[0, ny, .005], repeat=rad(34, .184), mode="sub", blend=.004),
                          torus("fold", (0, ny+.016, .005), .176, .007, RED2, mode="sub")], rotate=[0, 0, 0])]
    knot = (.125, .955, .148)
    scarf += [oval("knot", knot, .095, .085, .07, RED), oval("knot_wrap", (knot[0]+.004, knot[1]+.004, knot[2]+.012), .05, .095, .062, RED, blend=.008),
              box("knot_crease", [knot[0]-.022, knot[1], knot[2]+.035], [.008, .1, .02], RED2, mode="sub", rotate=[0, 0, -20])]
    def tail(n, pts, w):
        kids = []
        sm = smooth(pts, 3)
        for i, (a, b) in enumerate(zip(sm, sm[1:])):
            dx, dy, dz = (b[j]-a[j] for j in range(3))
            l = math.sqrt(dx*dx+dy*dy+dz*dz)
            roll = math.degrees(math.atan2(dx, -dy)); tip = -math.degrees(math.atan2(dz, -dy))
            kids.append(box(f"seg{i}", P(*[(a[j]+b[j])/2 for j in range(3)]), P(w, l+.02, .024), RED, round=.4, rotate=P(tip, 0, roll), blend=.008))
        for k in (-.3, 0, .3):
            kids.append(path(f"rib{k}", [(p[0]+k*w, p[1], p[2]+.0125) for p in sm], .0038, RED2))
        e = sm[-1]
        for k in range(5):
            x = e[0]+(k-2)*w*.22
            kids.append(rod(f"fringe{k}", (x, e[1]+.01, e[2]), (x+(k-2)*.004, e[1]-.045-(k % 2)*.008, e[2]+.004), .0068, RED))
        return grp(n, kids)
    scarf += [tail("tail_a", [(.13, .945, .166), (.168, .87, .205), (.192, .79, .22), (.205, .70, .218)], .082),
              tail("tail_b", [(.12, .95, .158), (.115, .89, .208), (.105, .83, .235), (.098, .775, .25)], .07)]
    arms = []
    def arm(n, pts): return sweep(n, pts, WD, sub=4)
    arms += [arm("arm_l", [(-.19, .80, 0, .026), (-.31, .85, .01, .022), (-.42, .93, .015, .018), (-.50, 1.03, .02, .012)]),
             arm("twig_l1", [(-.38, .90, .012, .015), (-.47, .91, .03, .012), (-.54, .945, .045, .010)]),
             arm("twig_l2", [(-.45, .965, .017, .013), (-.455, 1.04, .0, .010), (-.44, 1.09, -.01, .008)]),
             arm("twig_l3", [(-.29, .84, .008, .013), (-.32, .90, .04, .010), (-.315, .945, .055, .008)]),
             arm("arm_r", [(.19, .80, 0, .026), (.32, .815, .0, .021), (.43, .875, .02, .017), (.54, .91, .045, .012)]),
             arm("twig_r1", [(.40, .86, .012, .014), (.45, .95, .0, .011), (.50, 1.0, -.012, .008)]),
             arm("twig_r2", [(.47, .888, .028, .012), (.54, .865, .04, .010), (.585, .86, .05, .008)])]
    tg = meta(DIRS["snowman"])
    tg["sockets"] = {"head": {"takes": "head", "at": [0, 1.245, .005], "size": .32}}
    return out("Three packed, dented snowballs sunk into one another, faceted coal, crooked carrot, ribbed scarf with knot and fringe, forked stick arms.", tg,
               [L("Snow", snow, .75), L("Coal", coals, .55), L("Vegetable_nose", nose, .7), L("Cloth_scarf", scarf, .9), L("Wood_arms", arms, .9)])

# ====================================================================== ROLLER SKATE
@design("everyday/props/toys/roller_skate")
def roller_skate():
    WH, WHD, PK, PKD, DARK = "#f3efe6", "#d5d0c4", "#d8475a", "#a82f42", "#2b2e35"
    STL, STD, LACE, TIRE, HUB = "#c3cad1", "#868e97", "#f7f4ec", "#e65468", "#cfd4da"
    def sole_shape(n, y0, y1, grow, c, **k):
        return grp(n, [cyly("toe", y0, y1, .048+grow, c, z=.094, round=.15), cyly("heel", y0, y1, .043+grow, c, z=-.092, round=.15),
                       bx("mid", -.040-grow, .040+grow, y0, y1, -.092, .094, c, round=.05)], **k)
    leather = [
        grp("upper", [oval("toe_box", (0, .114, .088), .092, .066, .11, WH),
                      oval("vamp", (0, .124, .040), .090, .09, .12, WH, blend=.025),
                      oval("instep", (0, .148, .000), .086, .11, .11, WH, blend=.025),
                      oval("heel_cup", (0, .132, -.084), .092, .11, .095, WH, blend=.025),
                      lx("shaft", (0, .19, -.052), [(.043, -.07), (.040, -.035), (.042, .02), (.046, .07), (.047, .082)], WH, blend=.028),
                      bx("foot_fill", -.042, .042, .095, .14, -.095, .075, WH, round=.6, blend=.02),
                      bx("under", -.2, .2, -.1, .096, -.3, .3, WHD, mode="sub")]),
        sole_shape("welt", .092, .102, .002, DARK),
        sole_shape("sole", .083, .0935, .0, "#c99a62"),
        grp("toe_cap_line", [ring("c", .09, .20, .06, .053, PKD, z=.098)], mode="seam", blend=.0028),
        box("counter_line", [0, .10, -.085], [.2, .09, .09], PKD, mode="seam", blend=.0028, round=.35),
        cyl("mouth", [0, .28, -.052], .035, .14, "#5a2630", mode="sub", round=.25),
        ring("collar", .262, .284, .0505, .035, PK, z=-.052, rd=.45),
        # tongue rising out of the lacing
        box("tongue", [0, .252, -.004], [.052, .085, .012], PK, round=.45, rotate=[14, 0, 0]),
        box("tongue_stitch", [0, .256, .002], [.034, .062, .012], PKD, mode="seam", blend=.0018, round=.4, rotate=[14, 0, 0]),
    ]
    # lacing flaps, eyelets and laces up the front
    fr = [(.158, .083), (.174, .057), (.191, .035), (.209, .019), (.229, .008), (.250, .001)]
    steel = []
    lace = []
    for i, (y, z) in enumerate(fr):
        for s in (-1, 1):
            leather.append(oval(f"flap{i}{s}", (s*.022, y-.006, z-.006), .024, .032, .022, WHD, blend=.006))
            steel.append(torus(f"eye{i}{s}", (s*.022, y-.003, z+.004), .0058, .0024, STL, rotate=[58, 0, 0]))
    for i, ((y, z), (y2, z2)) in enumerate(zip(fr, fr[1:])):
        for s in (-1, 1):
            lace.append(path(f"x{i}{s}", [(s*.022, y-.002, z+.006), (0, (y+y2)/2, (z+z2)/2+.011+(.0015 if s > 0 else -.001)), (-s*.022, y2-.002, z2+.006)], .0034, LACE))
    y, z = fr[0]; lace.append(rod("bottom", (-.022, y-.002, z+.006), (.022, y-.002, z+.006), .0034, LACE))
    ty, tz = fr[-1][0]+.002, fr[-1][1]+.01
    lace.append(oval("bow_knot", (0, ty, tz+.003), .016, .013, .012, LACE))
    for s in (-1, 1):
        lace.append(path(f"loop{s}", smooth([(0, ty, tz+.003), (s*.022, ty+.017, tz+.01), (s*.045, ty+.008, tz+.004), (s*.037, ty-.011, tz+.008), (0, ty-.001, tz+.004)], 4), .0036, LACE))
        lace.append(path(f"end{s}", smooth([(0, ty, tz+.005), (s*.014, ty-.025, tz+.02), (s*.028, ty-.052, tz+.028), (s*.046, ty-.066, tz+.02)], 4), .0036, LACE))
        lace.append(rod(f"aglet{s}", (s*.046, ty-.066, tz+.02), (s*.053, ty-.073, tz+.016), .0046, STD))
    # heel, plate, trucks
    rubber = [grp("heel_block", [sole_shape("h", .062, .086, -.003, DARK), bx("cut", -.2, .2, 0, .2, -.045, .3, DARK, mode="sub")]),
              sole_shape("toe_lift", .076, .086, -.008, DARK),
              rod("toe_stop", (0, .06, .128), (0, .030, .152), .019, PK, rd=.45), rod("stop_ring", (0, .044, .1408), (0, .039, .1448), .0205, PKD, rd=.2)]
    steel += [bx("plate", -.024, .024, .060, .072, -.118, .122, STL, round=.25),
              bx("spine", -.012, .012, .052, .064, -.085, .09, STD, round=.3),
              rod("stop_arm", (0, .065, .11), (0, .055, .132), .012, STL, rd=.3)]
    for z in (.078, -.082):
        steel += [box("hanger", [0, .048, z], [.036, .032, .026], STL, round=.3), cylx("axle", -.062, .062, .0065, STD, y=.031, z=z, round=.3),
                  rod("kingpin", (0, .062, z-.022 if z > 0 else z+.022), (0, .036, z), .008, STD), cylx("barrel", -.022, .022, .0115, STL, y=.033, z=z, round=.3),
                  cyly("cushion_nut", .040, .048, .012, STD, z=z+(-.017 if z > 0 else .017))]
        for s in (-1, 1):
            steel.append(cylx("nut", s*.056-.005, s*.056+.005, .009, STL, y=.031, z=z, round=.2))
    def wheels(name, z):
        w = [grp(name, [grp("wheel", [cylx("tyre", .026, .058, .031, TIRE, y=.031, z=z, round=.35),
                                      cylx("dish", .050, .08, .021, PKD, y=.031, z=z, mode="sub"),
                                      cylx("hub", .044, .0525, .014, HUB, y=.031, z=z, round=.2),
                                      cylx("bearing_groove", .0495, .07, .0095, STD, y=.031, z=z, mode="sub"),
                                      cylx("bore", .03, .09, .007, DARK, y=.031, z=z, mode="sub")])], mirror="x")]
        return w
    tg = meta(DIRS["roller_skate"])
    tg["layers"]["Cotton"] = {"material": "cotton"}
    tg["parts"]["front_wheels"]["pivot"] = [0, .031, .078]; tg["parts"]["back_wheels"]["pivot"] = [0, .031, -.082]
    return out("High white roller boot with tongue, eyelets, crossed laces and bow, heel, steel plate with trucks, four dished wheels with bearings, toe stop.", tg,
               [L("Leather", leather, .5), L("Cotton", lace, .9), L("Rubber", rubber, .7), L("Steel", steel, .25, 1), L("Plastic_front", wheels("front", .078), .3), L("Plastic_back", wheels("back", -.082), .3)])

# ====================================================================== LUNCH BOX
@design("everyday/props/containers/lunch_box")
def lunch_box():
    BL, BLD, BLL, STL, STD, BK = "#2479b8", "#165a8c", "#3a93d0", "#c6ccd2", "#8a9299", "#24272d"
    W, H, R = .28, .19, .032
    y0 = .006
    ym = y0+H/2
    def rr(n, w, h, r, z0, z1, c, **k):
        return grp(n, [bx("h", -w/2, w/2, ym-h/2+r, ym+h/2-r, z0, z1, c), bx("v", -w/2+r, w/2-r, ym-h/2, ym+h/2, z0, z1, c),
                       grp("corners", [grp("c", [cylz("c", z0, z1, r, c, x=w/2-r, y=h/2-r), cylz("c2", z0, z1, r, c, x=w/2-r, y=-h/2+r)])], mirror="x", at=[0, ym, 0])], **k)
    def shell(front):
        s = 1 if front else -1
        z = lambda a, b: (a, b) if front else (-b, -a)
        col = [rr("tray", W-.008, H-.008, R-.004, *z(.001, .056), BL),
               rr("cavity", W-.022, H-.022, R-.01, *z(-.02, .048), BLD, mode="sub"),
               rr("panel", W-.05, H-.05, .02, *z(.052, .060), BLL)]
        rim = [grp("rim", [rr("o", W, H, R, *z(.001, .014), STL), rr("i", W-.014, H-.014, R-.007, -.3, .3, STL, mode="sub")]),
               grp("edge_bead", [rr("o", W-.006, H-.006, R-.003, *z(.049, .0575), STL), rr("i", W-.022, H-.022, R-.011, -.3, .3, STL, mode="sub")])]
        return col, rim
    body, brim = shell(False)
    lid, lrim = shell(True)
    top = y0+H
    hinge_y = y0+.002
    for i, x in enumerate((-.085, .085)):
        brim += [cylx(f"knuckle{i}a", x-.030, x-.011, .0065, STL, y=hinge_y, z=0, round=.25), cylx(f"knuckle{i}b", x+.011, x+.030, .0065, STL, y=hinge_y, z=0, round=.25),
                 bx(f"leaf{i}", x-.03, x+.03, hinge_y, hinge_y+.022, -.0595, -.052, STD, round=.2)]
        lrim += [cylx(f"knuckle{i}", x-.0105, x+.0105, .0062, STD, y=hinge_y, z=0, round=.25), cylx(f"pin{i}", x-.034, x+.034, .0028, STD, y=hinge_y, z=0),
                 bx(f"leaf{i}", x-.011, x+.011, hinge_y, hinge_y+.022, .052, .0595, STD, round=.2)]
    # latch: hasp on the lid folded back over a stud on the body
    lrim += [bx("hasp_base", -.022, .022, top-.006, top+.004, .010, .030, STL, round=.3), bx("hasp", -.014, .014, top+.001, top+.007, -.016, .018, STL, round=.3),
             cylx("hasp_roll", -.018, .018, .004, STD, y=top+.002, z=.018), bx("slot", -.006, .006, top, top+.03, -.009, -.003, BK, mode="sub")]
    brim += [bx("catch_base", -.018, .018, top-.006, top+.003, -.028, -.012, STL, round=.3), bx("catch", -.005, .005, top, top+.012, -.0085, -.0035, STD, round=.3)]
    # handle on two loops, on the body half
    hz = -.030
    steelh, grip = [], []
    for s in (-1, 1):
        brim += [bx(f"lug{s}", s*.066-.013, s*.066+.013, top-.004, top+.004, hz-.012, hz+.012, STL, round=.3),
                 torus(f"staple{s}", (s*.066, top+.008, hz), .0075, .0028, STD, rotate=[0, 0, 90])]
        steelh.append(path(f"link{s}", [(s*.066, top+.008, hz), (s*.070, top+.030, hz), (s*.060, top+.040, hz), (s*.045, top+.040, hz)], .0038, STL))
        grip.append(cylx(f"end{s}", s*.052-.006, s*.052+.006, .0115, BK, y=top+.040, z=hz, round=.35))
    grip += [cylx("grip", -.052, .052, .0095, BK, y=top+.040, z=hz, round=.3), oval("swell", (0, top+.040, hz), .08, .024, .024, BK, blend=.008)]
    tg = meta(DIRS["lunch_box"])
    tg["layers"] = {"Enamel": {"material": "enamel", "hollow": True}, "Steel": {"material": "steel"}, "Enamel_lid": {"material": "enamel", "hollow": True}, "Steel_lid": {"material": "steel"},
                    "Steel_handle": {"material": "steel"}, "Plastic_handle": {"material": "plastic"}}
    tg["parts"] = {"lid": {"layers": ["Enamel_lid", "Steel_lid"], "joint": "hinge", "pivot": P(0, hinge_y, 0), "axis": [1, 0, 0]},
                   "handle": {"layers": ["Steel_handle", "Plastic_handle"], "joint": "hinge", "pivot": P(0, top+.008, hz), "axis": [1, 0, 0]}}
    return out("Blue tin lunch box of two pressed halves with silver rims and raised panels, hinges below, hasp latch on top and a swinging handle.", tg,
               [L("Enamel", body, .3), L("Steel", brim, .28, 1), L("Enamel_lid", lid, .3), L("Steel_lid", lrim, .28, 1), L("Steel_handle", steelh, .28, 1), L("Plastic_handle", grip, .45)])

# ====================================================================== PLAYPEN
@design("everyday/props/furniture/playpen")
def playpen():
    WD, WDD, PAD, PADD, MAT, MATD, BIND = "#dcb67c", "#b88f55", "#7fbcc4", "#5a98a2", "#f3e4bd", "#d9c28c", "#e58a72"
    A = .48   # post centres
    wood, cloth = [], []
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx*A, sz*A
            wood += [bx(f"post{sx}{sz}", x-.028, x+.028, .02, .73, z-.028, z+.028, WD, round=.3),
                     cyly(f"foot{sx}{sz}", 0, .035, .034, WDD, x=x, z=z, round=.35),
                     oval(f"knob{sx}{sz}", (x, .80, z), .072, .062, .072, WD), cyly(f"neck{sx}{sz}", .72, .775, .022, WDD, x=x, z=z)]
            for y in (.115, .67):
                for dx, dz in ((0, .03*sz), (.03*sx, 0)):
                    wood.append(oval(f"peg{sx}{sz}{y}{dx}", (x+dx, y, z+dz), .022, .022, .022, WDD))
    def side(n, rot):
        kids = [bx("bottom_rail", -A, A, .09, .14, A-.02, A+.02, WD, round=.25),
                bx("mid_top_rail", -A, A, .652, .69, A-.018, A+.018, WD, round=.25)]
        for i in range(8):
            x = -A+(i+1)*2*A/9
            kids.append(lx(f"bar{i}", (x, .40, A), [(.014, -.265), (.014, -.22), (.019, -.19), (.0135, -.15), (.0155, .0), (.0135, .15), (.019, .19), (.014, .22), (.014, .26)], WD))
        return grp(n, kids, rotate=[0, rot, 0])
    wood += [side(f"side{r}", r) for r in (0, 90, 180, 270)]
    def pad(n, rot):
        kids = [cylx("roll", -A+.05, A-.05, .037, PAD, y=.705, z=A, round=.6),
                cylx("seam_top", -A+.05, A-.05, .0045, BIND, y=.742, z=A), cylx("end_a", -A+.045, -A+.075, .042, PADD, y=.705, z=A, round=.4),
                cylx("end_b", A-.075, A-.045, .042, PADD, y=.705, z=A, round=.4),
                grp("gathers", [ring("g", -.004, .004, .06, .0335, PADD)], at=[0, .705, A], rotate=[0, 0, 90], repeat=lin(3, 1, 1, .2, 0, 0), mode="sub")]
        return grp(n, kids, rotate=[0, rot, 0])
    cloth += [pad(f"pad{r}", r) for r in (0, 90, 180, 270)]
    mat = [bx("mattress", -.455, .455, .112, .182, -.455, .455, MAT, round=.2)]
    for i in range(-3, 4):
        for a in (45, -45):
            mat.append(box(f"quilt{i}_{a}", P(i*.19*cs(a), .182, -i*.19*sn(a)), [.006, .034, 1.5], MATD, mode="sub", rotate=[0, a, 0], blend=.012))
    mat.append(grp("outside", [bx("o", -.8, .8, .14, .25, -.8, .8, MATD), bx("in", -.425, .425, 0, .4, -.425, .425, MATD, mode="sub")], mode="sub"))
    mat += [bx("mat_edge", -.452, .452, .165, .183, .418, .445, BIND, round=.5, mirror="z"), bx("mat_edge2", .418, .445, .165, .183, -.445, .445, BIND, round=.5, mirror="x")]
    return out("Wooden playpen: turned bars in four railings, jointed corner posts with pegs and knobs, padded top rail, quilted mat.", meta(DIRS["playpen"]),
               [L("Lumber", wood, .55), L("Cotton", cloth+mat, .9)])

# ====================================================================== MEDAL
@design("everyday/props/decor/medal")
def medal():
    G, GD, GL, RD, BL, WHT = "#e2ab2c", "#b98312", "#f6cf58", "#c8283a", "#2557ad", "#f0ead8"
    cy, R = .046, .045
    gold = [cylz("coin", -.0065, .0065, R, G, y=cy, round=.2),
            grp("field", [cylz("f", .0035, .02, .037, GD, y=cy)], mirror="z", mode="sub"),
            grp("rim_bead", [ball("bead", [0, 0, 0], .0042, GL)], at=[0, cy, .0062], repeat=rad(44, .041, "z"), mirror="z")]
    star = []
    for i in range(5):
        star.append(grp(f"pt{i}", [box("tri", [0, .012, 0], [.0125, .017, .0052], GL, cone=.97)], at=[0, cy+.001, .0045], rotate=[0, 0, 72*i]))
    star += [cylz("heart", .002, .0072, .0072, GL, y=cy+.001), oval("boss", (0, cy+.001, .007), .007, .007, .004, G)]
    gold += star
    for s in (-1, 1):
        stem = [(s*.029*sn(a), cy-.029*cs(a), .0042) for a in range(8, 141, 12)]
        gold.append(path(f"stem{s}", stem, .0013, GL))
        for k, a in enumerate(range(22, 141, 17)):
            for t, d in ((-1, .0245), (1, .0322)):
                gold.append(oval(f"leaf{s}{k}{t}", (s*d*sn(a+5), cy-d*cs(a+5), .0042), .0048, .0105, .0042, GL, rotate=[0, 0, s*(a+90-t*28)]))
    gold += [cylz("back_ring", -.0052, -.0025, .024, G, y=cy), cylz("back_in", -.008, -.0035, .02, GD, y=cy, mode="sub"), oval("back_boss", (0, cy, -.0035), .018, .018, .006, G)]
    # loop and ring joining coin and ribbon
    gold += [cylz("tab", -.005, .005, .008, G, y=cy+R, round=.3), torus("ring", (0, cy+R+.011, 0), .0092, .0026, GL, rotate=[90, 0, 0]),
             bx("bar", -.017, .017, cy+R+.017, cy+R+.027, -.0045, .0045, G, round=.45)]
    yb = cy+R+.024
    silk = [bx("fold_loop", -.0155, .0155, yb-.008, yb+.009, -.006, .006, BL, round=.5),
            bx("fold_red", -.016, -.008, yb-.006, yb+.009, -.0066, .0066, RD, round=.3, mirror="x")]
    W = .032
    for s in (-1, 1):
        a = (s*.006, yb+.002, .001*s); b = (s*.056, .262, -.006+.001*s)
        dx, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dy); roll = -math.degrees(math.atan2(dx, dy))
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2)
        tip = math.degrees(math.atan2(b[2]-a[2], ln))
        band = [box("core", [0, 0, 0], [W*.42, ln, .0042], BL, round=.2),
                box("edge", [W*.32, 0, 0], [W*.26, ln, .0048], RD, round=.2, mirror="x"),
                box("line", [W*.195, 0, 0], [W*.07, ln, .0052], WHT, round=.2, mirror="x"),
                box("crease", [W*.12, -ln*.3, .0052], [.003, ln*.45, .005], "#1c4387", mode="sub", rotate=[0, 0, 5], blend=.003)]
        silk.append(grp(f"band{s}", band, at=P(*mid), rotate=P(tip, 0, roll)))
    top = .262
    silk += [bx("top_back", -.070, .070, top-.015, top+.015, -.0085, -.0035, BL, round=.3),
             bx("top_edge", -.070, .070, top+.006, top+.0158, -.0088, -.0032, RD, round=.3), bx("top_edge2", -.070, .070, top-.0158, top-.006, -.0088, -.0032, RD, round=.3),
             bx("top_fold", -.069, -.050, top-.014, top+.014, -.0088, .0, BL, round=.6, mirror="x")]
    return out("Gold medal with beaded rim, raised star and laurel, ring and bar, on a striped red and blue ribbon folded into a V.", meta(DIRS["medal"]),
               [L("Gold", gold, .28, 1), L("Silk", silk, .6)])

# ====================================================================== LIPSTICK
@design("everyday/props/household/lipstick")
def lipstick():
    BK, BKL, G, GD, RED = "#1f2126", "#31343b", "#e0b45a", "#ad8430", "#c81f3d"
    x = -.0112
    base = [cyly("tube", 0, .040, .0112, BK, x=x, round=.12), ring("line", .0045, .0062, .03, .0107, BKL, x=x, mode="sub"),
            cyly("socket", .03, .06, .0093, "#101115", x=x, mode="sub")]
    metal = [ring("band", .0345, .0425, .01175, .0085, G, x=x, rd=.3), ring("band_line", .0378, .0390, .03, .0112, GD, x=x, mode="sub"),
             cyly("inner", .031, .064, .0092, G, x=x, round=.08), ring("collar", .058, .066, .0102, .006, G, x=x, rd=.3),
             ring("groove", .049, .0502, .03, .0086, GD, x=x, mode="sub"), cyly("bore", .055, .09, .0079, GD, x=x, mode="sub")]
    wax = [lx("bullet", (x, .075, 0), [(.0077, -.021), (.0077, .004), (.0074, .012), (.0064, .0175), (.0045, .0215), (.0, .024)], RED),
           box("slant", [x+.0035, .100, 0], [.05, .026, .04], "#e0304f", mode="sub", rotate=[0, 0, -34])]
    cx = .0115
    cap = [cyly("shell", 0, .050, .01165, BK, x=cx, round=.16), cyly("hollow", -.01, .045, .0099, "#101115", x=cx, mode="sub"),
           ring("shine_line", .040, .0414, .03, .0112, BKL, x=cx, mode="sub")]
    capm = [ring("edge", -.0, .008, .01215, .0102, G, x=cx, rd=.3), ring("edge_line", .0035, .0047, .03, .0116, GD, x=cx, mode="sub")]
    tg = meta(DIRS["lipstick"])
    tg["layers"] = {"Plastic": {"material": "plastic", "hollow": True}, "Brass": {"material": "brass"}, "Wax": {"material": "wax"}, "Plastic_cap": {"material": "plastic", "hollow": True}, "Brass_cap": {"material": "brass"}}
    tg["parts"] = {"cap": {"layers": ["Plastic_cap", "Brass_cap"], "joint": "loose"}}
    return out("Open lipstick: black base with gold band, gold inner tube with collar, slant-cut red bullet, cap standing beside it.", tg,
               [L("Plastic", base, .2), L("Brass", metal, .22, 1), L("Wax", wax, .35), L("Plastic_cap", cap, .2), L("Brass_cap", capm, .22, 1)])

# ====================================================================== KETCHUP
@design("food/props/food/ketchup_bottle")
def ketchup_bottle():
    RD, RDD, WH, WHD, LB, LBD, GR, TOM = "#c51f1c", "#8d1210", "#f4f1ea", "#cfcabd", "#f6ecd2", "#d9c9a0", "#3f8a35", "#e0342a"
    def oval_clip(n, a, b, c, grow=0): return S("cylinder", n, [0, .12, 0], [2*a+grow, .4, 2*b+grow], c, mode="intersect")
    prof = [(.027, -.093), (.033, -.090), (.0355, -.078), (.0345, -.048), (.0355, -.015), (.041, .022), (.047, .050), (.046, .065), (.037, .078), (.022, .087), (.017, .098)]
    body = [grp("squeeze", [lx("form", (0, .093, 0), prof, RD), oval_clip("flat", .048, .030, RD)]),
            cyly("neck", .180, .200, .0165, RD),
            cyly("dent", -.001, .006, .022, RDD, mode="sub", round=.4), ring("foot_groove", .009, .012, .08, .0355, RDD, mode="sub"),
            grp("shoulder_line", [ring("g", .1605, .163, .09, .0335, RDD)], mode="sub")]
    # label: a plain shield on the flat front, and one on the back
    def lab_shape(n, z0, z1, c, grow=0, **k):
        return grp(n, [bx("sq", -.026-grow, .026+grow, .098, .140+grow, z0, z1, c, round=.12), S("cylinder", "lower", [0, .100, (z0+z1)/2], [.052+2*grow, z1-z0, .034+2*grow], c, axis="z")], **k)
    def skin(n, grow, inner, c, y0, y1):
        return [lx("form", (0, .093, 0), [(r+grow, y) for r, y in prof], c), oval_clip("flat", .048+grow, .030+grow, c)]
    front = grp("front", skin("o", .0016, 0, LB, 0, 1) + [lab_shape("shape", 0, .2, LB, mode="intersect")])
    back = grp("back", skin("o", .0016, 0, LB, 0, 1) + [bx("shape", -.024, .024, .100, .142, -.2, 0, LB, mode="intersect", round=.2)])
    border = grp("border", skin("o", .0024, 0, LBD, 0, 1) + [lab_shape("shape", 0, .2, LBD, mode="intersect"), lab_shape("in", -.3, .3, LBD, grow=-.0028, mode="sub")])
    fz = .0322
    fruit = [oval("tomato", (0, .112, fz-.001), .033, .029, .009, TOM), oval("shine", (-.007, .117, fz+.0028), .006, .008, .003, "#f27a63")]
    fruit += [grp(f"sepal{i}", [oval("s", (0, .0065, 0), .0045, .014, .0035, GR)], at=[0, .1255, fz+.0025], rotate=[0, 0, a]) for i, a in enumerate((0, 68, -68, 135, -135))]
    fruit.append(rod("stalk", (0, .126, fz+.002), (.002, .136, fz+.002), .0022, "#2f6a28"))
    cap = [cyly("collar", .197, .218, .0215, WH, round=.15),
           grp("ribs", [box("rib", [0, 0, 0], [.0028, .017, .003], WHD, round=.3, rotate=[0, 90, 0])], at=[0, .2063, 0], repeat=rad(30, .0216), mode="sub"),
           lx("shoulder", (0, .224, 0), [(.0195, -.007), (.017, -.002), (.0115, .002), (.0095, .007)], WH),
           lx("nozzle", (0, .238, 0), [(.0100, -.009), (.0075, -.002), (.0058, .007), (.0052, .010)], WH),
           cyly("hole", .235, .249, .0026, "#8d1210", mode="sub")]
    tg = meta(DIRS["ketchup_bottle"])
    tg["layers"]["Plastic"]["hollow"] = True
    return out("Squeeze bottle of ketchup: flattened waisted body with foot dent, ribbed white collar and nozzle, shield label with a tomato in relief.", tg,
               [L("Plastic", body, .25), L("Paper_label", [front, back, border], .8), L("Fruit_tomato", fruit, .5), L("Plastic_cap", cap, .3)])

# ====================================================================== MUSTARD
@design("food/props/food/mustard_bottle")
def mustard_bottle():
    Y, YD, YC = "#efbc12", "#b98a05", "#f6cc2e"
    prof = [(.028, -.085), (.038, -.082), (.043, -.070), (.042, -.045), (.031, -.012), (.0315, .002), (.040, .028), (.0425, .046), (.038, .062), (.027, .076), (.018, .085)]
    body = [lx("form", (0, .085, 0), prof, Y), cyly("neck", .166, .184, .018, Y),
            cyly("dent", -.001, .007, .026, YD, mode="sub", round=.4), ring("foot_groove", .010, .0135, .08, .0385, YD, mode="sub"),
            ring("shoulder_line", .146, .1485, .09, .0335, YD, mode="sub"),
            # a plain raised oval where a label goes
            grp("badge", [lx("s", (0, .085, 0), [(r+.0025, y) for r, y in prof], YC), S("cylinder", "o", [0, .122, .1], [.044, .2, .038], YC, axis="z", mode="intersect")])]
    cap = [cyly("collar", .180, .204, .025, YC, round=.15),
           grp("ribs", [box("rib", [0, 0, 0], [.003, .019, .0032], YD, round=.3, rotate=[0, 90, 0])], at=[0, .1915, 0], repeat=rad(34, .0251), mode="sub"),
           cyly("step", .202, .210, .019, YC, round=.3),
           lx("cone", (0, .237, 0), [(.0165, -.029), (.0135, -.018), (.0085, .006), (.0062, .022), (.0060, .029)], YC),
           cyly("tip_ring", .2585, .2655, .0078, YC, round=.3),
           cyly("hole", .25, .267, .0032, "#8a6300", mode="sub")]
    tg = meta(DIRS["mustard_bottle"])
    tg["layers"]["Plastic"]["hollow"] = True
    return out("Round hourglass mustard squeeze bottle with foot dent, ribbed collar and tall pointed nozzle.", tg, [L("Plastic", body, .28), L("Plastic_cap", cap, .3)])

# ====================================================================== JAM
@design("food/props/food/jam")
def jam():
    GL, GLD, JM, JMD, FR, FR2, LB, LBD, GR, ST, CL, RD, RD2, CORD = "#dbe9ee", "#b4cbd3", "#8e0f28", "#6b0a1c", "#a8162f", "#c02a3e", "#f6edd5", "#d8c394", "#4a8f38", "#c4a24e", "#f4f0e6", "#cc3038", "#e27c7c", "#b8935a"
    rnd = random.Random(5)
    R = .045
    glass = [lx("foot", (0, .0085, 0), [(.037, -.0085), (.0435, -.0065), (.0462, .0), (.0462, .0085)], GL),
             lx("shoulder", (0, .0885, 0), [(.0462, -.0085), (.0455, -.002), (.040, .006), (.0355, .011), (.0355, .019)], GL),
             cyly("neck", .104, .118, .0352, GL), torus("thread", (0, .1085, 0), .0352, .0022, GL),
             cyly("punt", -.001, .004, .03, GLD, mode="sub", round=.5)]
    food = [lx("jam", (0, .048, 0), [(.0445, -.034), (.0452, -.028), (.0452, .030), (.0445, .034)], JM)]
    for i in range(46):
        a, y = rnd.uniform(0, 360), rnd.uniform(.022, .076)
        s = rnd.uniform(.007, .014)
        food.append(oval(f"piece{i}", ((.0464-s*.3)*cs(a), y, (.0464-s*.3)*sn(a)), s*.6, s*rnd.uniform(.6, .9), s, [FR, FR2, JMD][i % 3], blend=.0015, rotate=[0, -a, rnd.uniform(-40, 40)]))
    # label with a strawberry in relief
    paper = [grp("label", [cyly("o", .027, .072, .0474, LB), cyly("i", .0, .1, .044, LB, mode="sub"), S("cylinder", "cut", [0, .0495, .05], [.062, .1, .047], LB, axis="z", mode="intersect")]),
             grp("label_edge", [cyly("o", .02, .08, .0479, LBD), cyly("i", .0, .1, .046, LBD, mode="sub"), S("cylinder", "cut", [0, .0495, .05], [.062, .1, .047], LBD, axis="z", mode="intersect"),
                                S("cylinder", "in", [0, .0495, .05], [.056, .12, .041], LBD, axis="z", mode="sub")])]
    z = .0478
    berry = [grp("berry", [lx("b", (0, .046, z-.0012), [(.0, -.016), (.0052, -.012), (.0105, -.003), (.0118, .005), (.009, .010), (.0, .012)], "#d52437"),
                           bx("flat_back", -.03, .03, 0, .1, 0, z-.0012, "#d52437", mode="sub")])]
    for k, (sx, sy) in enumerate([(-.005, .048), (.004, .050), (0, .042), (-.003, .037), (.0065, .042), (.001, .0555)]):
        berry.append(oval(f"seed{k}", (sx, sy, z-.0012+.0108-abs(sx)*.4-(.003 if sy < .04 else 0)), .0021, .0028, .0016, "#f2c94c"))
    berry += [grp(f"leaf{i}", [oval("l", (0, .0062, 0), .0052, .0125, .003, GR)], at=[0, .0575, z+.0058], rotate=[0, 0, a]) for i, a in enumerate((12, 78, -62, -115, 130))]
    paper += berry
    steel = [cyly("lid", .115, .130, .0385, ST, round=.2), cyly("in", .10, .122, .036, ST, mode="sub")]
    # checked cloth: a disc over the lid and a fluted skirt, coloured square by square
    def lobes(n, c, grow=0):
        kids = [lx("cap", (0, .123, 0), [(.0455+grow, -.012), (.0408+grow, -.003), (.0412+grow, .004), (.0395+grow, .0092+grow), (.030, .0112+grow), (.0, .0125+grow)], c),
                lx("skirt", (0, .1035, 0), [(.0535+grow, -.0085), (.0502+grow, -.002), (.0432+grow, .007), (.0405+grow, .0105)], c, blend=.002)]
        for i in range(11):
            a = 360*i/11+9
            kids.append(rod(f"fold{i}", (.0398*cs(a), .1125, .0398*sn(a)), (.0525*cs(a+3), .0945+(i % 3)*.0015, .0525*sn(a+3)), .0052+grow, c, blend=.006))
        for i in range(11):
            a = 360*i/11+25.4
            kids.append(rod(f"valley{i}", (.0478*cs(a), .110, .0478*sn(a)), (.059*cs(a), .091, .059*sn(a)), .0052, c, mode="sub", blend=.006))
        kids.append(cyly("under", .08, .1165, .0362, c, mode="sub"))
        return kids
    cloth = [grp("white", lobes("w", CL))]
    p = .0145
    for name, col, gx, gz, grow in (("light_x", RD2, 1, 0, .00035), ("light_z", RD2, 0, 1, .0005), ("dark", RD, 1, 1, .0007)):
        cut = []
        for i in range(-4, 5):
            for j in range(-4, 5):
                if gx and gz: cut.append(bx(f"sq{i}_{j}", 2*i*p-p/2, 2*i*p+p/2, .0, .2, 2*j*p-p/2, 2*j*p+p/2, col))
        if not (gx and gz):
            for i in range(-4, 5):
                c_ = 2*i*p
                cut.append(bx(f"st{i}", c_-p/2, c_+p/2, .0, .2, -.1, .1, col) if gx else bx(f"st{i}", -.1, .1, .0, .2, c_-p/2, c_+p/2, col))
        cloth.append(grp(name, lobes(name, col, grow) + [grp("squares", cut, mode="intersect")]))
    cord = [torus("cord", (0, .1145, 0), .0425, .0017, CORD), torus("cord2", (0, .1180, 0), .0421, .0015, "#a8834c")]
    kz = .0445
    cord.append(oval("knot", (0, .1163, kz), .0085, .0065, .006, CORD))
    for s in (-1, 1):
        cord.append(path(f"bow{s}", smooth([(0, .1163, kz), (s*.008, .122, kz+.002), (s*.0165, .1185, kz+.001), (s*.010, .113, kz+.003), (0, .1158, kz+.001)], 3), .0014, CORD))
        cord.append(path(f"tail{s}", smooth([(0, .1155, kz+.001), (s*.005, .106, kz+.009), (s*.011, .094, kz+.0095), (s*.014, .084, kz+.006)], 3), .0014, CORD))
    tg = meta(DIRS["jam"])
    tg["layers"]["Clear_glass"]["hollow"] = True
    tg["layers"]["Steel"]["hollow"] = True
    tg["layers"]["Rope"] = {"material": "rope"}
    tg["parts"] = {"lid": {"layers": ["Steel", "Cloth", "Rope"], "joint": "loose"}}
    return out("Glass jam jar full of lumpy strawberry jam, strawberry label in relief, checked cloth in folds over the lid, tied with cord.", tg,
               [L("Clear_glass", glass, .06), L("Food", food, .2), L("Paper", paper, .7), L("Steel", steel, .3, 1), L("Cloth", cloth, .9), L("Rope", cord, .9)])

# ====================================================================== MILKSHAKE
@design("food/props/food/milkshake")
def milkshake():
    GL, GLD, PK, PKD, CR, CRD, CH, CHL, ST, STD, SPR = "#cfe6ee", "#a9c8d4", "#f590ad", "#dd6f90", "#fdf6e8", "#eee0c4", "#c4122e", "#ef5a68", "#2f8fdc", "#1b64a8", "#5a7a2a"
    glass = [lx("foot", (0, .011, 0), [(.040, -.011), (.043, -.008), (.040, -.004), (.020, .0), (.0135, .005), (.013, .011)], GL),
             cyly("stem", .018, .040, .0125, GL), oval("knop", (0, .029, 0), .034, .013, .034, GL),
             lx("cup_base", (0, .046, 0), [(.012, -.011), (.024, -.005), (.031, .004), (.033, .011)], GL),
             ring("lip", .192, .202, .0535, .0462, GL, rd=.45),
             cyly("under", -.001, .003, .031, GLD, mode="sub", round=.5)]
    shake = [grp("body", [lx("s", (0, .126, 0), [(.0325, -.071), (.035, -.05), (.0415, .0), (.0492, .066), (.050, .071)], PK),
                          grp("flutes", [rod("f", (.0405, .058, 0), (.0565, .178, 0), .0058, PKD)], repeat=rad(14, 0), mode="sub", blend=.002)])]
    flutes = []
    for i in range(14):
        a = 360*i/14
        flutes.append(rod(f"f{i}", (.0372*cs(a), .062, .0372*sn(a)), (.0522*cs(a), .180, .0522*sn(a)), .0065, PKD, mode="sub", blend=.002))
    shake[0]["children"][1:] = flutes
    shake += [cyly("neck", .185, .196, .0462, PK)]
    # cream: a dome with a swirled ridge wound up to a curled tip
    cream = [lx("bed", (0, .204, 0), [(.048, -.010), (.0505, -.002), (.045, .006), (.030, .009), (.0, .011)], CR),
             lx("core", (0, .232, 0), [(.036, -.028), (.031, -.012), (.022, .008), (.012, .025), (.0, .034)], CRD)]
    turns, n = 3.3, 86
    pts = []
    for i in range(n+1):
        t = i/n; a = 360*turns*t+60
        R = .038*(1-t)**.85+.001
        r = .0138*(1-t)**.55+.0032
        pts.append((R*cs(a), .205+.070*t**1.05, R*sn(a), r))
    pts += [(.002, .280, .001, .0024), (.006, .2835, .003, .0012)]
    cream.append(grp("swirl", [rod(f"c{i}", a[:3], b[:3], (a[3]+b[3])/2, CR, blend=.0016) for i, (a, b) in enumerate(zip(pts, pts[1:]))]))
    ch = (-.030, .256, .024)
    fruit = [oval("cherry", ch, .031, .029, .031, CH), oval("dimple", (ch[0]-.001, ch[1]+.017, ch[2]), .011, .009, .011, "#8d0a1f", mode="sub", blend=.004),
             oval("shine", (ch[0]+.004, ch[1]+.005, ch[2]+.0135), .007, .009, .005, CHL),
             path("stalk", smooth([(ch[0], ch[1]+.010, ch[2]), (ch[0]-.003, ch[1]+.030, ch[2]-.001), (ch[0]-.012, ch[1]+.046, ch[2]-.003), (ch[0]-.024, ch[1]+.056, ch[2]-.004)], 4), .0022, SPR),
             oval("stalk_end", (ch[0]-.024, ch[1]+.056, ch[2]-.004), .007, .006, .007, SPR)]
    a, b = (.012, .175, .0), (.050, .322, -.008)
    u = [(b[j]-a[j]) for j in range(3)]; l = math.sqrt(sum(v*v for v in u)); u = [v/l for v in u]
    def on(d): return tuple(a[j]+u[j]*d for j in range(3))
    straw = [rod("tube", a, b, .0078, ST, rd=.1), rod("bore", on(l-.04), on(l+.02), .0052, STD, rd=0, mode="sub")]
    tg = meta(DIRS["milkshake"])
    tg["layers"]["Glass"]["hollow"] = True
    tg["layers"]["Paper_straw"]["hollow"] = True
    tg["sockets"]["drink"]["at"] = [0, .185, 0]
    return out("Tall fluted milkshake glass on a stemmed foot, pink shake, spiral of whipped cream, cherry with stalk and a hollow blue straw.", tg,
               [L("Glass", glass, .06), L("Food_cream", shake+cream, .5), L("Fruit_cherry", fruit, .2), L("Paper_straw", straw, .5)])

# ======================================================================
if __name__ == "__main__":
    for arg in sys.argv[1:]:
        t, _, c = arg.partition(":")
        d = FUN[t]()
        p = ROOT/DIRS[t]/"candidates"/f"{c or 'c02'}.json"
        p.write_text(json.dumps(d, indent=1), encoding="utf8")
        def count(s): return sum(count(x["children"]) if "children" in x else 1 for x in s)
        print(t, p.name, sum(count(l["shapes"]) for l in d["layers"]), "shapes")
