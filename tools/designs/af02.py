"""African instruments, mancala, kitchen things, pots and coiled baskets.  python tools/designs/af02.py [id ...]"""
import sys, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L

WOOD, WOOD_D, WOOD_L = "#8a4f2b", "#4f2b18", "#b98a58"
HIDE, HIDE_D = "#e3cfa4", "#b89a6a"
ROPE, CORD, IRON, IRON_L = "#c4a26c", "#332c27", "#55585c", "#85898e"

def R(x): return [round(v, 4) for v in x]
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "round": k.pop("round", .3), "blend": k.pop("blend", 0), **k}
def spl(n, pts, c, **k): return {"name": n, "points": [R(p) for p in pts], "color": c, "blend": k.pop("blend", 0), "curvature": .8, **k}
def interp(P, y):
    """radius of profile P (points [r,y]) at height y, Catmull-Rom like the lathe"""
    for (r0, y0), (r1, y1) in zip(P, P[1:]):
        if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
    return P[0][0] if y < P[0][1] else P[-1][0]
def lat(n, P, c, **k): return lathe(n, [0, 0, 0], [R(p) for p in P], c, **k)
def off(P, d): return [[max(0, r+d), y] for r, y in P]
def polar(r, y, a): return [r*math.sin(a), y, r*math.cos(a)]
def rid(n, pts, c): return lat(n, pts, c)
def hoop(n, y, r, t, c, **k):
    """round hoop (torus) of tube radius t"""
    return grp(n, [lathe("o", [0, 0, 0], [R([r-t*.7, -t]), R([r+t*.45, -t*.85]), R([r+t, 0]), R([r+t*.45, t*.85]), R([r-t*.7, t])], c),
                   cyl("i", [0, 0, 0], r-t*.7, t*4, c, mode="sub")], at=[0, y, 0], **k)
def onsurf(n, shapes, P, d0, d1, c, **k):
    """`shapes` clipped to a shell d0..d1 round the turned profile P"""
    return grp(n, shapes+[grp("shell", [lat("out", off(P, d1), c), lat("in", off(P, d0), c, mode="sub")], mode="intersect")], **k)

def save(d, about, tags, layers):
    p = ROOT / "african/props" / d / "candidates"; p.mkdir(exist_ok=True)
    (p / "c01.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")

def T(is_, aka, mats, mount="ground", **k):
    return {"schema": 1, "is": is_, "aka": aka, "mount": mount, **k,
            "layers": {n: (m if isinstance(m, dict) else {"material": m}) for n, m in mats.items()}}

# ============================================================ PART 1
def drum_djembe():
    P = [[.135, 0], [.138, .025], [.112, .09], [.084, .17], [.07, .25], [.072, .29], [.10, .33], [.142, .39], [.165, .47], [.172, .55], [.175, .625]]
    body = lat("shell", P, WOOD)
    cav = lat("cavity", [[0, .33], [.075, .36], [.135, .44], [.152, .54], [.155, .70]], WOOD_D, mode="sub")
    under = lat("foot_bore", [[.105, -.02], [.075, .09], [.045, .22], [0, .26]], WOOD_D, mode="sub")
    car = []
    for y in (.045, .185):
        car.append(hoop(f"groove{int(y*1000)}", y, interp(P, y), .008, WOOD_L, mode="sub"))
    n = 9
    for i in range(n):
        a = 2*math.pi*i/n; h = math.pi/n
        for y0, y1 in ((.062, .128), (.132, .17)):
            p0, pm, p1 = polar(interp(P, y0), y0, a-h), polar(interp(P, y1), y1, a), polar(interp(P, y0), y0, a+h)
            car += [rod(f"za{i}_{int(y0*100)}", p0, pm, .007, WOOD_L, mode="sub"), rod(f"zb{i}_{int(y0*100)}", pm, p1, .007, WOOD_L, mode="sub")]
    head = [lat("skin", [[.176, .618], [.186, .628], [.186, .648], [.175, .658], [0, .662]], HIDE)]
    rope = [hoop("top_hoop", .612, .181, .012, CORD), hoop("low_hoop", .385, interp(P, .385)+.006, .012, CORD), hoop("low_hoop2", .36, interp(P, .36)+.003, .009, CORD)]
    m = 16; ys = [.385, .47, .545, .612]; cords = []
    for i in range(2):
        pass
    for i in range(m):
        a = 2*math.pi*i/m
        for s, b in enumerate((a-math.pi/m*.75, a+math.pi/m*.75)):
            pts = [polar(interp(P, y)+.008, y, a+(b-a)*(1-t)) for y, t in zip(ys, (0, .4, .72, 1))]
            cords += [rod(f"c{i}_{s}_{j}", pts[j], pts[j+1], .0058, CORD) for j in range(3)]
    save("instruments/drum_djembe", "Mass: one goblet lathe. Cut: head bowl, foot bore, zigzag and ring carving. Repeat: sixteen cord pairs in V's between two hoops. Head is its own hide skin.",
         T("drum", ["djembe", "hand drum", "goblet drum", "african drum"], {"Wood": {"material": "lumber", "hollow": True}, "Leather": "rawhide", "Rope": "rope"}),
         [L("Wood", [body, cav, under, *car], .55), L("Leather", head, .75), L("Rope", rope+cords, .8)])

def drum_talking():
    H = .2
    P = [[.152, -H], [.136, -.16], [.098, -.09], [.074, -.03], [.07, 0], [.074, .03], [.098, .09], [.136, .16], [.152, H]]
    body = [lat("shell", P, WOOD), *[hoop(f"g{i}", y, interp(P, y), .006, WOOD_D, mode="sub") for i, y in enumerate((-.165, .165))]]
    head = [lathe(f"skin{s}", [0, s*(H+.01), 0], [[.158, -.016], [.166, -.006], [.163, .01], [.14, .018], [0, .02]] if s > 0 else [[0, -.02], [.14, -.018], [.163, -.01], [.166, .006], [.158, .016]], HIDE) for s in (1, -1)]
    cords = [hoop("hoop_a", H+.002, .168, .012, ROPE), hoop("hoop_b", -H-.002, .168, .012, ROPE), hoop("waist", 0, .112, .011, "#9c7c4c")]
    m = 14
    for i in range(m):
        a = 2*math.pi*i/m
        cords += [rod(f"u{i}", polar(.167, H+.004, a), polar(.116, 0, a), .0065, ROPE), rod(f"d{i}", polar(.116, 0, a), polar(.167, -H-.004, a), .0065, ROPE)]
    lie = lambda n, kids: grp(n, [grp("lie", kids, at=[0, 0, 0], rotate=[0, 0, 90])], at=[0, .18, -.04], rotate=[0, 35, 0])
    ax, nz = (.819, 0, -.574), (.574, 0, .819)
    def at(t, o, y=.022): return [ax[0]*t+nz[0]*o, y, -.04+ax[2]*t+nz[2]*o]
    beater = [spl("stick", [at(-.2, .096)+[.02], at(-.05, .096)+[.017], at(.09, .096)+[.016], at(.17, .108)+[.016], at(.19, .15)+[.015], at(.165, .185)+[.015]], WOOD_L),
              ball("knob", at(-.2, .096, .027), .054, WOOD_L)]
    save("instruments/drum_talking", "Mass: hourglass lathe lying on its side, two hide heads, straight cords from rim to a waist band. The hooked beater lies against it.",
         T("drum", ["talking drum", "hourglass drum", "tension drum", "beater"], {"Wood": {"material": "lumber", "hollow": True}, "Leather": "rawhide", "Rope": "rope", "Wood_stick": "lumber"}),
         [L("Wood", [lie("shell_lie", body)], .5), L("Leather", [lie("heads", head)], .75), L("Rope", [lie("cords", cords)], .8), L("Wood_stick", beater, .5)])

def kalimba():
    W, H, Th = .32, .48, .085; z = Th/2
    board = [box("board", [0, H/2, 0], [W, H, Th], WOOD, round=.16),
             ball("hole", [0, .185, z], [.082, .082, .13], "#2a170c", mode="sub")]
    g = "#5e321a"
    def arc(n, cx, cy, r, a0, a1, w=.012):
        pts = [[cx+r*math.cos(math.radians(a0+(a1-a0)*i/6)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/6))] for i in range(7)]
        return [rod(f"{n}{i}", [p[0], p[1], z], [q[0], q[1], z], w*.36, g, mode="sub") for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    car = [rod("frame_b", [-.13, .03, z], [.13, .03, z], .007, g, mode="sub"), rod("frame_l", [-.13, .03, z], [-.13, .23, z], .007, g, mode="sub"), rod("frame_r", [.13, .03, z], [.13, .23, z], .007, g, mode="sub")]
    for s in (1, -1):
        car += arc(f"sw{s}", s*.13, .185, .115, 270 if s < 0 else 270, 180 if s > 0 else 360, .014)
        car += arc(f"sw2_{s}", s*.13, .185, .07, 270, 180 if s > 0 else 360, .012)
        car += arc(f"cur{s}", s*.045, .075, .028, 0, 300, .011) if s > 0 else arc(f"cur{s}", s*.045, .075, .028, 180, -120, .011)
    car += arc("ring", 0, .185, .062, 180, 360, .012)
    metal = [box("bar", [0, .405, z+.028], [.285, .03, .032], "#4a4a48", round=.3), box("saddle", [0, .442, z+.006], [.27, .016, .02], "#4a4a48", round=.3),
             *[ball(f"screw{s}", [s*.128, .405, z+.047], .022, IRON_L) for s in (1, -1)]]
    n = 11
    for i in range(n):
        x = (i-(n-1)/2)*.0245; k = abs(i-(n-1)/2)/((n-1)/2); low = .245+.085*k
        top = .462
        metal.append(box(f"tine{i}", [x, (low+top)/2, z+.015], [.0165, top-low, .012], "#b9bdc1" if i % 2 else "#a2a6ab", round=.5))
        metal.append(box(f"tip{i}", [x, low+.022, z+.024], [.0185, .046, .014], "#cfd2d4", round=.6))
        metal.append(box(f"foot{i}", [x, .428, z+.008], [.012, .03, .03], "#8d9095"))
    save("instruments/kalimba", "Mass: rounded wooden board standing upright. Cut: sound hole, carved frame and curls. Added: eleven iron tines of stepped length held by a bar over a saddle.",
         T("kalimba", ["thumb piano", "mbira", "sanza", "lamellophone"], {"Wood": "lumber", "Metal": "iron"}, scale=2),
         [L("Wood", board+car, .5), L("Metal", metal, .35, 1)])

def kora():
    cy = .27
    bowl = grp("gourd", [ball("round", [0, cy, -.02], [.52, .54, .40], "#b9772f"), box("back_half", [0, cy, -.32], [.7, .7, .6], "#b9772f", mode="intersect"),
                         ball("inner", [0, cy, -.02], [.46, .48, .34], "#7a4a1e", mode="sub")])
    skin = [cyl("face", [0, cy, -.018], .262, .022, HIDE, axis="z", round=.3)]
    skin[0]["size"] = [.525, .022, .545]
    tacks = [ball("tack", polar(0, 0, 0), .022, "#6a5030")]
    tacks = [ball(f"tack{i}", [.243*math.sin(i*math.pi/12), cy+.252*math.cos(i*math.pi/12), -.008], .024, "#8a6d3a") for i in range(24)]
    neck = [rod("neck", [0, .06, -.055], [0, 1.36, -.01], .033, WOOD), rod("finial", [0, 1.34, -.01], [0, 1.41, -.007], .043, WOOD_D, round=.5),
            *[rod(f"post{s}", [s*.14, .04, -.03], [s*.14, .66, .055], .022, WOOD_D) for s in (1, -1)],
            *[rod(f"post_cap{s}", [s*.14, .635, .052], [s*.14, .68, .058], .033, "#8a3f22") for s in (1, -1)],
            box("cross", [0, .09, -.02], [.34, .045, .045], WOOD_D),
            box("tail_foot", [0, .04, .0], [.08, .08, .075], WOOD_D, round=.2)]
    bridge = [box("bridge", [0, .30, .045], [.045, .17, .11], WOOD_D, round=.1), box("bridge_top", [0, .375, .085], [.115, .028, .05], WOOD_D),
              box("tail", [0, .13, .006], [.075, .2, .02], "#3b2012", cone=.0)]
    rings = [hoop(f"tune{i}", 0, .037, .011, "#d8c39a") for i in range(9)]
    for i, r_ in enumerate(rings):
        y = .70+i*.068; t = (y-.06)/1.30
        r_["at"] = R([0, y, -.055+.045*t])
    pegs = [rod(f"peg{i}{s}", [0, .73+i*.11+(.03 if s < 0 else 0), -.028], [s*.078, .73+i*.11+(.03 if s < 0 else 0), -.028], .012, WOOD_L) for i in range(5) for s in (1, -1)]
    strings = []
    for i, x in enumerate((-.044, -.022, 0, .022, .044)):
        yb = .375; ty = .84+abs(i-2)*.21 if i != 2 else 1.30
        ty = (.88, 1.08, 1.30, 1.18, .98)[i]; t = (ty-.06)/1.30
        strings += [rod(f"s{i}", [x, yb, .105], [x*.3, ty, -.022+.045*t], .0052, "#e8e2d2"), rod(f"t{i}", [x, yb, .105], [x*.4, .2, .016], .0052, "#e8e2d2")]
    save("instruments/kora", "Mass: half calabash with a hide face, long round neck through it. Added: two hand posts, tall notched bridge, tailpiece, tuning rings and pegs, five fat strings (stand for 21).",
         T("kora", ["harp lute", "african harp", "stringed instrument", "lute"], {"Gourd": {"material": "gourd", "hollow": True}, "Leather": "rawhide", "Metal": "brass", "Wood": "lumber", "Rope": "rope"}),
         [L(n, [grp(n+"_turn", k, rotate=[0, 32, 0])], q, m_) for n, k, q, m_ in (("Gourd", [bowl], .4, 0), ("Leather", skin, .7, 0), ("Metal", tacks, .35, 1), ("Wood", neck+bridge+pegs, .5, 0), ("Rope", rings+strings, .7, 0))])

def lute_ngoni():
    def drop(n, sx, sz, c, grow=0):
        P = [[0, 0], [.10, .012], [.15, .05], [.178, .11], [.18, .17], [.16, .24], [.12, .31], [.075, .37], [.04, .42], [0, .445]]
        return [lathe(n, [0, 0, 0], [R([r+grow if 0 < r else 0, y]) for r, y in P], c)]
    body = grp("bowl", drop("pear", 0, 0, "#7d4a26")+[box("flat", [0, .25, -.3], [.6, .6, .6], "#7d4a26", mode="intersect"),
               ball("hollow", [0, .17, 0], [.3, .28, .2], "#5a3018", mode="sub")])
    skin = [grp("skin", [lat("pear", [[0, .012], [.085, .022], [.137, .056], [.165, .112], [.167, .17], [.147, .237], [.107, .307], [.063, .365], [.03, .41], [0, .425]], HIDE),
                         box("slice", [0, .25, .004], [.6, .6, .024], HIDE, mode="intersect")])]
    neck = [box("neck", [0, .63, -.005], [.052, .50, .04], WOOD, round=.3), box("fingerboard", [0, .60, .02], [.042, .52, .016], WOOD_D),
            box("head", [0, .90, -.012], [.066, .13, .045], WOOD, round=.25),
            grp("scroll", [cyl("disc", [0, 0, 0], .052, .05, WOOD, axis="x", round=.25), cyl("eye", [0, 0, 0], .022, .1, WOOD_D, axis="x", mode="sub"),
                           ], at=[0, .985, -.02]),
            *[rod(f"peg{i}{s}", [0, .875+i*.045+(.02 if s < 0 else 0), -.012], [s*.085, .875+i*.045+(.02 if s < 0 else 0), -.012], .011, WOOD_D) for i in range(2) for s in (1, -1)],
            *[ball(f"knob{i}{s}", [s*.088, .875+i*.045+(.02 if s < 0 else 0), -.012], .032, WOOD_D) for i in range(2) for s in (1, -1)],
            box("bridge", [0, .15, .027], [.11, .022, .032], WOOD_D), box("tail", [0, .022, .0], [.045, .05, .055], WOOD_D, round=.2)]
    strings = [rod(f"s{i}", [x, .03, .032], [x*.6, .86, .034], .0045, "#efe8d4") for i, x in enumerate((-.022, 0, .022))]
    strap = [spl("strap", [[0, .90, -.035, .012], [.13, .82, -.03, .012], [.23, .60, -.03, .012], [.25, .36, -.04, .012], [.19, .14, -.04, .012], [.08, .07, -.04, .012]], "#5c3a22")]
    save("instruments/lute_ngoni", "Mass: a flat-faced pear bowl (lathe cut at the face) under hide, long thin neck, carved scroll head with four pegs, three strings, a hanging leather strap.",
         T("lute", ["ngoni", "string instrument", "banjo ancestor", "guitar"], {"Wood": {"material": "lumber", "hollow": True}, "Leather": "rawhide", "Rope": "rope", "Leather_strap": "leather"}, "ground"),
         [L(n, [grp(n+"_turn", k, rotate=[0, 32, 0])], q) for n, k, q in (("Wood", [body, *neck], .5), ("Leather", skin, .7), ("Rope", strings, .6), ("Leather_strap", strap, .7))])

def bell_double():
    C, D = "#736c65", "#534d47"
    def bell(n, h, r):
        P = [[r, 0], [r*.93, h*.12], [r*.74, h*.38], [r*.56, h*.62], [r*.43, h*.84], [r*.3, h*.96], [r*.18, h]]
        return [grp(n, [lat("cone", P, C), rod("lip", [0, .0, 0], [0, .012, 0], r*1.07, C),
                        box("flange", [0, h*.5, 0], [r*2.6, h, .014], "#77706a"),
                        grp("trim", [lat("t", off(P, .016), "#77706a"), rod("t2", [0, -.01, 0], [0, .014, 0], r*1.2, C)], mode="intersect"),
                        lat("mouth", [[r*.86, -.02], [r*.72, h*.2], [r*.48, h*.58], [r*.3, h*.8], [0, h*.86]], "#3a3531", mode="sub"),
                        rod("stem", [0, h*.96, 0], [0, h+.085, 0], .017, C), hoop("collar", h+.005, .024, .009, D), hoop("collar2", h+.07, .02, .007, D)])]
    lean = 9
    out = []
    for s, h, r, n in ((-1, .27, .078, "big"), (1, .25, .07, "small")):
        out.append(grp(n+"_at", bell(n, h, r), at=[s*.107, .012, 0], rotate=[0, 0, s*lean]))
    def tip(s, h):
        a = math.radians(lean); L_ = h+.075
        return [s*.107-s*L_*math.sin(a), .012+L_*math.cos(a), 0]
    a, b = tip(-1, .27), tip(1, .25)
    out.append(spl("bow", [a+[.015], [a[0]-.008, .41, 0, .015], [-.045, .462, 0, .015], [0, .475, 0, .015], [.045, .46, 0, .015], [b[0]+.008, .40, 0, .015], b+[.015]], C))
    save("instruments/bell_double", "Mass: two forged conical iron bells with side flanges and open mouths, their stems joined by one bent iron bow.",
         T("bell", ["double bell", "gong gong", "agogo", "iron bell"], {"Iron": "wrought_iron"}, "ground"),
         [L("Iron", out, .5, 1)])

def drum_barrel():
    H = .23
    P = [[.205, -H], [.222, -.17], [.238, -.09], [.243, 0], [.238, .09], [.222, .17], [.205, H]]
    body = [lat("shell", P, "#a5672f"), *[hoop(f"g{i}", y, interp(P, y), .006, WOOD_D, mode="sub") for i, y in enumerate((-.14, .14))]]
    head = [cyl(f"skin{s}", [0, s*(H+.008), 0], .212, .032, HIDE, round=.35) for s in (1, -1)]
    cords = [hoop("hoop_a", H-.004, .218, .016, ROPE), hoop("hoop_b", -H+.004, .218, .016, ROPE)]
    m = 9
    for i in range(m):
        a = 2*math.pi*i/m; h = math.pi/m
        t0, t1 = a, a+2*h
        for k, (p, q) in enumerate(((polar(.226, H-.004, t0), polar(.251, 0, a+h*.5)), (polar(.251, 0, a+h*.5), polar(.226, -H+.004, a+h)),
                                    (polar(.226, -H+.004, a+h), polar(.251, 0, a+h*1.5)), (polar(.251, 0, a+h*1.5), polar(.226, H-.004, t1)))):
            cords.append(rod(f"c{i}_{k}", p, q, .0075, ROPE))
        cords += [ball(f"knot{i}{j}", polar(.25, 0, a+h*f), .028, "#a2824f") for j, f in enumerate((.5, 1.5))]
    lie = lambda n, kids: grp(n, [grp("lie", kids, rotate=[0, 0, 90])], at=[0, .245, 0], rotate=[0, 38, 0])
    sling = [spl("sling", [[.02, .14, .18, .011], [.06, .05, .28, .011], [.15, .013, .27, .011], [.22, .013, .2, .011], [.2, .05, .11, .011], [.17, .12, .08, .011]], "#8e6f45")]
    save("instruments/drum_barrel", "Mass: barrel lathe on its side, two hide heads held by hoops, zigzag tuning rope with knots, a carry cord trailing on the ground.",
         T("drum", ["barrel drum", "dundun", "bass drum", "war drum"], {"Wood": {"material": "lumber", "hollow": True}, "Leather": "rawhide", "Rope": "rope"}),
         [L("Wood", [lie("shell_lie", body)], .5), L("Leather", [lie("heads", head)], .75), L("Rope", [lie("cords", cords), *sling], .8)])

def drum_slit():
    r, l = .15, .72; C, D = "#96592c", "#4a2813"
    log = [cyl("log", [0, r-.008, 0], r, l, C, axis="x", round=.08),
           box("flat", [0, -.1, 0], [1, .2, 1], C, mode="sub"),
           cyl("bore", [0, r-.008, 0], r*.62, l*.74, D, axis="x", mode="sub"),
           grp("slit_at", [box("slit", [0, r, 0], [l*.74, r*1.2, .11], D, round=.04)], at=[0, r-.008, 0], rotate=[24, 0, 0], mode="sub"),
           *[box(f"lip{s}", [s*l*.255, 2*r-.01, 0], [.035, .06, .085], C) for s in ()],
           cyl("end_hole", [-l/2, r-.008, 0], .024, .3, "#24130a", axis="x", mode="sub"),
           *[grp(f"ring{i}", [cyl("o", [0, r-.008, 0], r+.03, .014, D, axis="x"), cyl("i", [0, r-.008, 0], r-.009, .1, D, axis="x", mode="sub")], at=[x, 0, 0], mode="sub") for i, x in enumerate((-l/2+.075, l/2-.075))],
           cyl("end_ring_cut", [-l/2, r-.008, 0], r*.72, .022, D, axis="x", mode="sub"),
           cyl("end_boss", [-l/2+.011, r-.008, 0], r*.55, .022, C, axis="x"),
           cyl("end_hole2", [-l/2, r-.008, 0], .026, .3, "#24130a", axis="x", mode="sub")]
    turned = grp("turned", log, rotate=[0, 28, 0])
    stick = grp("beater", [rod("stick", [-.24, .021, .0], [.28, .021, 0], .021, WOOD_L), ball("grip", [.28, .022, 0], .05, WOOD_L)], at=[.03, 0, .15], rotate=[0, 28, 0])
    stick = grp("beater_turn", [grp("beater", [rod("stick", [-.24, .021, .15], [.26, .021, .15], .021, WOOD_L), ball("head", [.27, .026, .15], .052, WOOD_L)])], rotate=[0, 28, 0])
    save("instruments/drum_slit", "Mass: one log lying down, flattened under. Cut: long slit into a hollow core, end plug with sound hole, two ring grooves. The stick rests against it.",
         T("drum", ["slit drum", "log drum", "talking log", "slit gong"], {"Wood": {"material": "log", "hollow": False}, "Wood_stick": "lumber"}),
         [L("Wood", [turned], .55), L("Wood_stick", [stick], .5)])
    p = ROOT / "african/props/instruments/drum_slit/candidates/c01.json"; s = json.loads(p.read_text()); s["tags"]["layers"]["Wood"].pop("hollow"); p.write_text(json.dumps(s, indent=1))

def shekere():
    G, Gd, SH, SL = "#c07a2c", "#9a5a1c", "#f0e6cf", "#6a4a2a"
    cy, br = .29, .112
    gourd = [lat("gourd", [[0, .012], [.034, .022], [.047, .05], [.04, .085], [.028, .12], [.031, .16], [.055, .19], [.09, .215], [.108, .25], [br, cy], [.103, .34], [.075, .38], [.042, .398], [0, .405]], G)]
    shells, slits = [], []
    for j, (la, n) in enumerate(((-38, 11), (-17, 14), (4, 15), (25, 14), (46, 11), (67, 7))):
        a = math.radians(la); rr = br+.004; turn = (180/n) if j % 2 else 0
        def band(nm, ro, size, c):
            return grp(nm, [grp("one", [ball("s", [0, 0, 0], size, c, rotate=[-la, 0, 0])], repeat=rad(n, ro*math.cos(a)))], at=[0, cy+ro*math.sin(a), 0], rotate=[0, turn, 0])
        shells.append(band(f"ring{j}", rr, [.033, .046, .022], SH))
        slits.append(band(f"slit{j}", rr+.008, [.006, .03, .006], SL))
    top = [ball("crown", [0, cy+br+.002, 0], [.05, .022, .05], SH), ball("crown_slit", [0, cy+br+.012, 0], [.03, .007, .008], SL)]
    beads = [grp("beads", [grp("one", [ball("b", [0, 0, 0], .019, "#2f7fa8")], repeat=rad(22, .083))], at=[0, .205, 0]), hoop("net_top", .204, .081, .0045, "#c9b184")]
    loop = [spl("loop", [[0, .03, .02, .007], [.04, .014, .065, .007], [.10, .009, .09, .007], [.125, .009, .05, .007], [.085, .009, .025, .007], [.035, .014, .01, .007]], "#b89a66"), hoop("tie", .062, .046, .007, "#b89a66")]
    save("instruments/shekere", "Mass: a gourd with a round belly and a long knobbed neck, standing on the knob. Repeat: rings of cowrie shells (each with its slit) over the belly, a ring of blue beads, a cord loop.",
         T("rattle", ["shekere", "shaker", "gourd rattle", "cowrie rattle"], {"Gourd": {"material": "gourd", "hollow": True}, "Shell": "shell", "Glass": "glass", "Rope": "rope"}, "held"),
         [L("Gourd", gourd, .28), L("Shell", shells+slits+top, .35), L("Glass", [beads[0]], .25), L("Rope", [beads[1], *loop], .8)])

def mancala():
    C, D = "#8d5532", "#5f341c"
    W, Dp, H = .60, .215, .062
    board = [box("mid", [0, H/2, 0], [W-Dp, H, Dp], C, round=.0), cyl("end_r", [(W-Dp)/2, H/2, 0], Dp/2, H, C, round=.2), cyl("end_l", [-(W-Dp)/2, H/2, 0], Dp/2, H, C, round=.2),
             box("mid_edge", [0, H/2, 0], [W-Dp+.02, H, Dp], C, round=.2),
             grp("waist", [box("g", [0, H*.45, s*Dp/2], [W, .01, .012], D) for s in (1, -1)], mode="sub"),
             grp("pits", [ball("p", [0, H+.011, s*.049], [.074, .072, .074], D) for s in (1, -1)], mode="sub", repeat=lin(6, 1, 1, .083, 0, 0))]
    seeds = []
    px = lambda i: (i-2.5)*.083
    for i, s, k in ((0, 1, 3), (2, 1, 4), (3, -1, 3), (5, -1, 4), (4, 1, 2), (1, -1, 3)):
        for j in range(k):
            a = j*2*math.pi/k+i
            seeds.append(ball(f"seed{i}{s}{j}".replace("-", "m"), [px(i)+.015*math.cos(a), H-.015, s*.049+.015*math.sin(a)], [.027, .022, .027], "#d9d0b8" if (i+j) % 3 else "#b9b09a"))
    turn = lambda n, k: grp(n, k, rotate=[0, 22, 0])
    save("household/mancala", "Mass: one long board with rounded ends. Cut: two rows of six round pits (one repeat) and a groove round the side. Added: a few seeds in some pits.",
         T("mancala", ["mancala board", "oware", "board game", "count and capture"], {"Wood": "lumber", "Stone": "stone"}),
         [L("Wood", [turn("board", board)], .4), L("Stone", [turn("seeds", seeds)], .35)])

PART1 = [drum_djembe, drum_talking, kalimba, kora, lute_ngoni, bell_double, drum_barrel, drum_slit, shekere, mancala]
# ============================================================ PART 2
def surfline(n, P, p, q, r, c, k=3, d=0.0, **kw):
    """line from (angle, y) p to q laid on the turned surface P, as k straight cylinders"""
    pts = []
    for i in range(k+1):
        t = i/k; a, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
        pts.append(polar(interp(P, y)+d, y, a))
    return [rod(f"{n}_{i}", pts[i], pts[i+1], r, c, round=.6, **kw) for i in range(k)]

def mortar_tall():
    C, D, Lc = "#a06a36", "#5a361c", "#bd8a52"
    P = [[.165, 0], [.168, .035], [.13, .085], [.095, .125], [.11, .16], [.145, .20], [.172, .27], [.185, .36], [.188, .45], [.19, .53]]
    body = [lat("body", P, C), *[hoop(f"g{i}", y, interp(P, y)-.001, .007, D, mode="sub") for i, y in enumerate((.04, .13, .49))],
            lat("cavity", [[0, .20], [.08, .22], [.132, .29], [.152, .40], [.157, .55]], D, mode="sub")]
    for j, (y, n, off_) in enumerate(((.255, 11, 0), (.325, 12, .5), (.40, 13, 0))):
        rr = interp(P, y)
        body.append(grp(f"adze{j}", [grp("one", [ball("dimple", [0, 0, .0], [.07, .062, .02], "#8c5a2c")], repeat=rad(n, rr+.003))], at=[0, y, 0], rotate=[0, off_*360/n, 0], mode="sub"))
    a, b = [-.045, .21, .02], [.215, .86, -.015]
    u = [q-p for p, q in zip(a, b)]; l = math.sqrt(sum(v*v for v in u)); u = [v/l for v in u]
    at = lambda t: [p+v*t for p, v in zip(a, u)]
    pestle = [rod("shaft", at(.06), at(l-.05), .029, Lc), rod("head", at(0), at(.15), .048, Lc, round=.8), rod("swell", at(.11), at(.2), .037, Lc, round=1, blend=.02),
              rod("butt", at(l-.11), at(l), .042, Lc, round=.8, blend=.015)]
    save("kitchen/mortar_tall", "Mass: one goblet lathe on a flared foot, hollowed. Cut: three ring grooves and rows of adze facets. Added: a long pestle with swollen ends standing in it.",
         T("mortar", ["mortar and pestle", "pounding mortar", "grinder"], {"Wood": {"material": "lumber"}, "Wood_pestle": "lumber"},
           parts={"pestle": {"layers": ["Wood_pestle"], "joint": "loose"}}),
         [L("Wood", body, .55), L("Wood_pestle", pestle, .45)])

def grindstone():
    C, D, M = "#a8a294", "#948e80", "#cbc4b2"
    slab = [box("slab", [0, .128, 0], [.68, .14, .43], C, round=.22)]
    # tilted planes all round: each cutter's inner face stands d from the centre, turned phi about y
    for i, (phi, k, tilt, y) in enumerate(((3, .93, 16, .15), (38, .84, -24, .12), (78, .95, 20, .13), (125, .83, -14, .14), (168, .9, -22, .11),
                                           (212, .85, 26, .13), (262, .94, -18, .12), (318, .82, 18, .15), (20, .97, -35, .08), (195, .97, 34, .17))):
        a = math.radians(phi); d = (.34*abs(math.sin(a))+.215*abs(math.cos(a)))*k
        slab.append(box(f"plane{i}", [(d+.15)*math.sin(a), y, (d+.15)*math.cos(a)], [.9, .5, .3], D, mode="sub", rotate=[tilt, phi, 0]))
    feet = [lathe(f"foot{i}", [x, .05, z], [[.035, -.05], [.052, -.03], [.06, .02], [.072, .055]], D) for i, (x, z) in enumerate(((.2, .1), (-.21, .11), (.21, -.1), (-.2, -.09)))]
    dish = ball("dish", [-.04, .262, .01], [.52, .16, .30], M, mode="sub")
    rub = [ball("rubber", [-.07, .222, 0], [.15, .11, .30], "#77706a"), box("worn", [-.07, .14, 0], [.4, .06, .5], "#77706a", mode="sub")]
    rub = grp("hand", [grp("h", [ball("rubber", [0, 0, 0], [.36, .13, .165], "#8d8374"), box("flat", [0, -.07, 0], [.5, .06, .3], "#8d8374", mode="sub"),
                                  box("p1", [.19, .03, .05], [.08, .1, .12], "#8d8374", mode="sub", rotate=[0, 30, 20])], rotate=[0, 0, 4])], at=[-.06, .232, .0], rotate=[0, 24, 0])
    save("kitchen/grindstone", "Mass: rough slab on four stubby feet. Cut: tilted planes all round and a worn dish in the top. Added: the oval rubbing stone lying in the dish.",
         T("quern", ["grindstone", "saddle quern", "millstone", "grain grinder", "metate"], {"Stone": "stone", "Stone_hand": "stone"},
           parts={"rubbing_stone": {"layers": ["Stone_hand"], "joint": "loose"}}),
         [L("Stone", slab+feet+[dish], .95), L("Stone_hand", [rub], .8)])

def gourd_carved():
    C, D = "#c98b32", "#5a3413"
    P = [[.075, 0], [.12, .018], [.155, .065], [.17, .13], [.158, .19], [.125, .24], [.082, .275], [.056, .305], [.046, .34], [.04, .378], [.03, .392]]
    body = [lat("gourd", P, C), ball("mouth", [0, .398, 0], [.032, .05, .032], D, mode="sub")]
    cuts = [*[hoop(f"b{i}", y, interp(P, y), .0042, D) for i, y in enumerate((.045, .06, .175, .19, .228))]]
    n = 8
    for i in range(n):
        a = 2*math.pi*i/n; h = math.pi/n
        for j, (p, q) in enumerate((((a-h, .118), (a, .173)), ((a, .173), (a+h, .118)), ((a+h, .118), (a, .062)), ((a, .062), (a-h, .118)))):
            cuts += surfline(f"d{i}{j}", P, p, q, .0045, D)
        for j, (p, q) in enumerate((((a-h*.45, .118), (a, .146)), ((a, .146), (a+h*.45, .118)), ((a+h*.45, .118), (a, .09)), ((a, .09), (a-h*.45, .118)))):
            cuts += surfline(f"e{i}{j}", P, p, q, .0042, D, k=2)
    m = 16
    for i in range(m):
        a = 2*math.pi*i/m; h = math.pi/m
        cuts += surfline(f"z{i}", P, (a-h, .194), (a, .224), .004, D, k=2)+surfline(f"y{i}", P, (a, .224), (a+h, .194), .004, D, k=2)
    body.append(grp("engraving", cuts, mode="sub"))
    save("containers/gourd_carved", "Mass: one pear-shaped calabash lathe with a small mouth. Cut: engraved bands, eight double diamonds and a row of small triangles.",
         T("gourd", ["calabash", "engraved gourd", "bottle gourd", "vessel"], {"Gourd": {"material": "gourd", "hollow": True}}),
         [L("Gourd", body, .35)])

def jar_incised():
    C, D, B = "#c4714a", "#83422a", "#c57a50"
    P = [[.10, 0], [.125, .03], [.165, .10], [.185, .18], [.18, .25], [.152, .315], [.11, .355], [.092, .385], [.095, .41], [.122, .44], [.125, .455]]
    body = [lat("jar", P, C), lat("cavity", [[0, .04], [.10, .06], [.16, .15], [.162, .25], [.12, .32], [.072, .375], [.076, .41], [.104, .45], [.112, .48]], D, mode="sub"),
            hoop("lip", .45, .118, .012, C)]
    cuts = [hoop(f"b{i}", y, interp(P, y), .0048, D) for i, y in enumerate((.185, .298, .322))]
    m = 16
    for i in range(m):
        a = 2*math.pi*i/m; w = 2*math.pi/m
        for k in range(4):
            if i % 2: p, q = (a+w*(k*.25), .199), (a+w*(k*.25+.3), .286)
            else: p, q = (a+w*.06, .206+k*.024), (a+w*.94, .212+k*.024)
            cuts += surfline(f"h{i}_{k}", P, p, q, .0042, D, k=2)
    body.append(grp("incised", cuts, mode="sub"))
    save("ceramics/jar_incised", "Mass: one round water jar with a flared neck and rolled lip, hollow. Cut: a broad band of incised basket hatching between grooves.",
         T("jar", ["water jar", "clay pot", "pottery", "vase", "amphora"], {"Terracotta": "terracotta"}, sockets={"water": {"for": "water", "at": [0, .34, 0], "size": .18}}),
         [L("Terracotta", body, .7)])

def pot_three_legged():
    C, D = "#a9573a", "#6e3524"
    P = [[.06, .075], [.13, .09], [.175, .13], [.195, .19], [.192, .25], [.175, .30], [.162, .325], [.175, .345]]
    body = [lat("belly", P, C), *[hoop(f"rib{i}", y, interp(P, y)-.001, .006, C) for i, y in enumerate((.165, .215, .262))],
            hoop("lip", .34, .168, .012, C)]
    for i in range(3):
        a = 2*math.pi*i/3
        body.append(grp(f"leg{i}", [rod("leg", polar(.11, .12, a), polar(.162, .018, a), .026, C, blend=.01), ball("toe", polar(.165, .022, a), .046, C, blend=.01)]))
    handles = grp("handles", [grp("loop", [cyl("o", [0, 0, 0], .046, .028, C, axis="z", round=.6), cyl("i", [0, 0, 0], .024, .1, C, axis="z", mode="sub")], at=[.195, .282, 0])], mirror="x")
    body += [handles, lat("cavity", [[0, .11], [.11, .13], [.172, .20], [.165, .27], [.145, .32], [.155, .37]], D, mode="sub")]
    lid = [lat("lid", [[.178, .343], [.18, .356], [.15, .375], [.10, .398], [.04, .41], [0, .412]], C),
           *[hoop(f"ridge{i}", y, r_, .0045, D, mode="sub") for i, (y, r_) in enumerate(((.378, .147), (.396, .105)))],
           grp("knob", [cyl("o", [0, 0, 0], .042, .026, C, axis="z", round=.6), cyl("i", [0, 0, 0], .02, .1, C, axis="z", mode="sub")], at=[0, .428, 0])]
    save("kitchen/pot_three_legged", "Mass: round belly pot on three splayed legs, ribbed, two loop handles, hollow. Added: a loose domed lid with a loop knob.",
         T("pot", ["cooking pot", "cauldron", "potjie", "three legged pot"], {"Terracotta": "terracotta", "Terracotta_lid": "terracotta"},
           parts={"lid": {"layers": ["Terracotta_lid"], "joint": "loose"}}, sockets={"stew": {"for": "stew", "at": [0, .28, 0], "size": .3}}),
         [L("Terracotta", body, .6), L("Terracotta_lid", lid, .6)])

def ladle_carved():
    C, D = "#a25a2e", "#55290f"
    y = .335
    bowl = grp("cup", [ball("out", [0, y, 0], [.15, .165, .11], C), box("half", [0, y, -.2], [.4, .4, .41], C, mode="intersect"),
                       ball("in", [0, y, .012], [.124, .138, .085], "#7c3f1c", mode="sub")])
    handle = [spl("neck", [[0, .268, -.034, .022], [0, .235, -.022, .018], [0, .19, -.012, .017]], C, blend=.012),
              box("grip", [0, .112, -.012], [.046, .19, .03], C, round=.15),
              box("hook_back", [0, .018, .006], [.046, .036, .066], C, round=.15), box("hook_tip", [0, .038, .033], [.046, .046, .018], C, round=.2)]
    cuts = [*[box(f"bar{i}", [0, yy, .003], [.08, .007, .012], D, mode="sub") for i, yy in enumerate((.045, .058, .175, .188))],
            grp("zig", [box("z", [0, 0, 0], [.052, .008, .012], D, rotate=[0, 0, 38])], at=[0, .117, .003], repeat=lin(1, 4, 1, 0, .027, 0), mode="sub"),
            grp("notch", [box("n", [s*.026, 0, 0], [.016, .016, .06], D, rotate=[0, 0, 45]) for s in (1, -1)], at=[0, .117, -.012], repeat=lin(1, 3, 1, 0, .042, 0), mode="sub")]
    save("kitchen/ladle_carved", "Mass: half-round cup facing front on a long handle that ends in a hook. Cut: cup hollow, carved bars, zigzags and side notches on the grip.",
         T("ladle", ["spoon", "wooden spoon", "carved ladle", "scoop"], {"Wood": "lumber"}, "held"),
         [L("Wood", [bowl]+handle+cuts, .4)])

def bowl_carved():
    C, D, In = "#7e4424", "#3f200f", "#995a30"
    P = [[.085, 0], [.135, .022], [.172, .062], [.193, .11], [.20, .165], [.198, .19]]
    body = [lat("bowl", P, C), lat("cavity", [[0, .035], [.09, .046], [.15, .085], [.175, .14], [.18, .20]], In, mode="sub")]
    cuts = [hoop(f"b{i}", y, interp(P, y), .0048, D) for i, y in enumerate((.085, .10, .165))]
    m = 14
    for i in range(m):
        a = 2*math.pi*i/m; h = math.pi/m
        cuts += surfline(f"u{i}", P, (a-h, .11), (a, .154), .005, D, k=2)+surfline(f"v{i}", P, (a, .154), (a+h, .11), .005, D, k=2)
        cuts += surfline(f"s{i}", P, (a-h*.45, .11), (a, .133), .0042, D, k=1)+surfline(f"t{i}", P, (a, .133), (a+h*.45, .11), .0042, D, k=1)
    body.append(grp("carving", cuts, mode="sub"))
    save("kitchen/bowl_carved", "Mass: one deep round wooden bowl on a small flat foot, hollow. Cut: a band of nested chevrons between grooves.",
         T("bowl", ["wooden bowl", "carved bowl", "dish", "calabash bowl"], {"Wood": "lumber"}),
         [L("Wood", body, .4)])

# ---------------------------------------------------------------- coiled baskets
STRAW, STRAW_L, STRAW_D, IN = "#dcbb7a", "#ead096", "#a98a52", "#b5955c"
BROWN, RUST = "#5a2a22", "#a85a28"
def coil_prof(r, y0, h, d=0.0):
    return [R([r-.009+d, y0-.001]), R([r-.001+d, y0+h*.22]), R([r+.002+d, y0+h*.5]), R([r-.001+d, y0+h*.78]), R([r-.009+d, y0+h+.001])]

def coils(P, y0, count, h, col=None):
    out = []
    for i in range(count):
        y = y0+i*h; r = interp(P, y+h/2)
        out.append(lathe(f"coil{int(y*1000)}", [0, 0, 0], coil_prof(r, y, h), col(i) if col else (STRAW_L if i % 2 else STRAW)))
    return out

def zig(P, y0, rows, h, n, turns, width, c, lift=0, phase=0, inner=None):
    """stepped zigzag: per row two blocks each side of n centres, clipped to that coil. turns(i) 0..1 = distance from the centre in half periods."""
    out = []; half = math.pi/n
    for i, t in enumerate(turns):
        if t is None: continue
        y = y0+(i+lift)*h; r = interp(P, y+h/2); a = half*t
        kids = [grp(f"at{s}", [grp("one", [box("b", [0, y+h/2, 0], [r*width, h*1.1, .05], c)], repeat=rad(n, r-.012))], rotate=[0, math.degrees(phase+s*a), 0])
                for s in ((1, -1) if 0 < t < 1 else (1,))]
        if inner is None: skin = [lathe("skin", [0, 0, 0], coil_prof(r, y, h, .0022), c, mode="intersect")]
        else: skin = [grp("skin", [lat("o", off(inner, .001), c), lat("i", off(inner, -.0025), c, mode="sub")], mode="intersect")]
        out.append(grp(f"zig{int(phase*100)}_{int(y*1000)}_{c[1:]}", kids+skin))
    return out

def stitches(P, y0, y1, n, c=STRAW_D):
    return grp("stitches", [grp("cuts", [box("s", [0, (y0+y1)/2, 0], [.0042, y1-y0+.05, .2], c)], repeat=rad(n, .19)),
                            grp("shell", [lat("o", off(P, .02), c), lat("i", off(P, -.0022), c, mode="sub")], mode="intersect")], mode="sub")

WAVE = lambda rows, per: [1-abs((i/per) % 2-1) for i in range(rows)]

def basket_deep():
    h = .022; n = 13; H = n*h
    P = [[.125, 0], [.152, .03], [.172, .09], [.185, .17], [.195, H]]
    inner = off(P, -.022)
    body = [lat("core", off(P, -.006), STRAW), *coils(P, 0, n, h), hoop("rim", H, .186, .014, STRAW_L)]
    zz = [None, None]+[t for t in (0, .25, .5, .75, 1)]+[None]*6
    pat = zig(P, 0, n, h, 6, [None, None, 0, .25, .5, .75, 1], .25, BROWN)+zig(P, 0, n, h, 6, [None, None, None, 0, .25, .5, .75, 1], .12, RUST)
    cav = lat("cavity", [[0, .025]]+[[interp(inner, y), y] for y in (.04, .09, .17, H)]+[[.176, H+.05]], IN, mode="sub")
    ins = zig(P, 0, n, h, 6, [None]*6+[0, .25, .5, .75, 1], .24, BROWN, phase=math.pi/6, inner=inner)
    save("containers/basket_deep", "Mass: thirteen stacked coils round a core, hollow, thick rim roll. Pattern: a six-point stepped zigzag outside and inside; stitch grooves across the coils.",
         T("basket", ["deep basket", "coiled basket", "storage basket", "woven basket"], {"Straw": "straw"}),
         [L("Straw", body+pat+[cav]+ins+[stitches(P, .0, H, 44)], .9)])

def bowl_coiled():
    h = .02; n = 8; H = n*h
    P = [[.095, 0], [.135, .025], [.165, .06], [.188, .11], [.205, H]]
    inner = [[0, .02], [.085, .027], [.145, .06], [.168, .11], [.184, H]]
    body = [lat("core", off(P, -.007), STRAW), *coils(P, 0, n, h), hoop("rim", H+.002, .197, .015, "#4a2c22")]
    pat = zig(P, 0, n, h, 7, [None, 0, .2, .4, .6, .8, 1], .24, BROWN)+zig(P, 0, n, h, 7, [None, None, 0, .2, .4, .6, .8], .15, RUST)
    cav = lat("cavity", [[0, .022], [.085, .03], [.142, .062], [.166, .11], [.184, H], [.19, H+.06]], IN, mode="sub")
    ins = zig(P, 0, n, h, 7, [None, None, 0, .25, .5, .75, 1, None], .25, BROWN, phase=math.pi/7, inner=inner) + \
          zig(P, 0, n, h, 7, [None, None, None, 0, .25, .5, .75, None], .14, RUST, phase=math.pi/7, inner=inner)
    rings = grp("floor_coils", [hoop(f"r{i}", .025+i*.006, r_, .0035, STRAW_D) for i, r_ in enumerate((.035, .062, .09))], mode="sub")
    save("containers/bowl_coiled", "Mass: eight coils flaring to a dark rim roll, hollow and shallow. Pattern: seven-point two-colour zigzags outside and inside; stitch grooves.",
         T("bowl", ["coiled bowl", "basket bowl", "winnowing basket", "woven bowl"], {"Straw": "straw"}),
         [L("Straw", body+pat+[cav]+ins+[stitches(P, 0, H-.012, 48)], .9)])

def basket_lidded():
    h = .021; n = 12; H = n*h
    P = [[.105, 0], [.128, .025], [.14, .08], [.152, .17], [.162, H]]
    body = [lat("core", off(P, -.007), STRAW), *coils(P, 0, n, h)]
    pat = zig(P, 0, n, h, 5, [None, 0, .2, .4, .2, 0, None, 1, .8, .6, .8, 1], .23, BROWN)+zig(P, 0, n, h, 5, [None, None, 0, .2, 0, None, None, None, 1, .8, 1], .16, RUST)
    body += pat+[lat("cavity", [[0, .025], [.09, .032], [.125, .08], [.138, .17], [.146, H+.05]], IN, mode="sub"), stitches(P, 0, H, 40)]
    LP = [[.172, H-.004], [.16, H+.022], [.115, H+.06], [.07, H+.09], [.038, H+.125], [.028, H+.16], [.026, H+.185]]
    lid = [lat("core", off(LP, -.006), STRAW)]
    m = 9; lh = .021
    lid += [lathe(f"lc{i}", [0, 0, 0], coil_prof(interp(LP, H-.002+i*lh+lh/2), H-.002+i*lh, lh), STRAW_L if i % 2 else STRAW) for i in range(m)]
    lid += [hoop("brim", H+.006, .162, .012, STRAW_L), ball("tip", [0, H+.188, 0], [.056, .045, .056], STRAW_L)]
    lid += zig(LP, H-.002, m, lh, 5, [None, 0, .25, .5, .75, None], .30, BROWN, phase=math.pi/5)
    save("containers/basket_lidded", "Mass: coiled body and a tall pointed coiled lid ending in a knob. Pattern: stepped brown diamonds on five sides; stitch grooves.",
         T("basket", ["lidded basket", "coiled basket", "peace basket", "agaseke"], {"Straw": "straw", "Straw_lid": "straw"},
           parts={"lid": {"layers": ["Straw_lid"], "joint": "loose"}}),
         [L("Straw", body, .9), L("Straw_lid", lid, .9)])

PART2 = [mortar_tall, grindstone, gourd_carved, jar_incised, pot_three_legged, ladle_carved, bowl_carved, basket_lidded, basket_deep, bowl_coiled]



if __name__ == "__main__":
    for f in PART1+PART2:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
