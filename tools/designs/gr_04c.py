"""Grow list sheet 4 rows 5-6 (weapons, pole arms, armour, cannon) and the returned pin, sewing_kit_basket, hut."""
import ast, sys, pathlib, math, random
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import euler
from he16 import fine
import numpy as np
# the blade helpers of gr_04b (its functions only; importing it would run it)
_src = (pathlib.Path(__file__).parent / "gr_04b.py").read_text(encoding="utf-8")
exec(compile(ast.Module([f for f in ast.parse(_src).body if isinstance(f, ast.FunctionDef) and f.name in ("loft", "stack", "dia", "hx", "ngon")], []), "gr_04b", "exec"))

ST, ST2, DK = "#bcc1c7", "#959ba2", "#5c6066"
WD, WD2, LE, LE2 = "#8b5a35", "#6e4527", "#6b3b25", "#8a5030"

def aim(d):
    """rotate= that turns +y onto d."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u)
    return euler(np.column_stack([u, d, np.cross(u, d)]))
def cone(n, at, d, r0, L, c, r1=None):
    r1 = r0*.07 if r1 is None else r1
    return lathe(n, P(*at), [[r0, 0], [r1, L]], c, rotate=aim(d))
def wraps(n, y0, y1, r, t, c, count):
    return [torus(f"{n}{i}", [0, y0+(y1-y0)*(i+.5)/count, 0], r, t, c) for i in range(count)]
def band(n, y0, y1, r, c, ch=.002):
    return lathe(n, [0, 0, 0], [[r-ch, y0], [r, y0+ch], [r, y1-ch], [r-ch, y1]], c)
def rivet(n, at, d, c=ST2, **k): return ball(n, P(*at), d, c, **k)
def along_x(n, kids, **k):
    """Built along y, laid along x (local y -> world +x, local x -> world -y)."""
    return grp(n, kids, rotate=[0, 0, -90], **k)
def langets(n, y0, y1, zs, c=ST2, w=.016, count=3):
    """Two straps down the front and back of a shaft of half thickness zs, riveted."""
    out = [bx(f"{n}s", -w/2, w/2, y0, y1, zs-.003, zs+.005, c, mirror="z", round=.1)]
    out += [rivet(f"{n}r{i}", (0, y0+(y1-y0)*(i+.35)/count, zs+.005), w*.62, DK, mirror="z") for i in range(count)]
    return out
def arc(c, R, a0, a1, n=12): return [(c[0]+R*cs(a), c[1]+R*sn(a)) for a in np.linspace(a0, a1, n)]
def held(about, layers, **tags): return about, layers, {"mount": "held", **tags}

# ================================================================ knives, axes, hammers, maces
@piece("throwing_knife")
def throwing_knife():
    # 26 cm: ring pommel, cord-wrapped tang, leaf blade with a raised spine
    ring_ = torus("ring", [0, .022, 0], .0165, .0052, ST, axis="z")
    tang = [bx("tang", -.008, .008, .036, .115, -.0035, .0035, ST2), band("butt", .037, .046, .0115, ST), band("guard_collar", .097, .106, .0135, ST)]
    blade = [stack("blade", [(.103, hx(.026, .008, f=.5)), (.118, hx(.046, .0085, f=.3)), (.127, dia(.025, .0085)), (.165, dia(.048, .0085)), (.205, dia(.036, .0065)), (.262, dia(.002, .0016))], ST)]
    spine = [stack("spine", [(.110, dia(.008, .011)), (.20, dia(.006, .0085)), (.245, dia(.002, .0035))], ST2)]
    grip = [cyl("core", [0, .0715, 0], .0098, .055, LE, round=.15), *wraps("w", .044, .099, .0100, .0026, LE2, 8)]
    return held("Throwing knife 26 cm: ring pommel, leather-wrapped grip, double-edged leaf blade", [layer("Steel", "steel", [ring_, *tang, *blade, *spine]), layer("Leather", "leather", grip)])

def haft(n, pts, c=WD):
    """Oval wooden haft through [(y, x, half width, half depth)]."""
    return stack(n, [(y, [(x+w*cs(a), d*sn(a)) for a in range(0, 360, 45)]) for y, x, w, d in pts], c)

def axe_blade(n, centre, R, outline, hollows, t, c, r0=.04, side=1):
    """Bit of an axe: a lens-shaped disc (thick at the eye, fine at the edge), cut to its outline, the two flanks scooped, the ground edge lighter."""
    cx, cy = centre
    def cuts(k): return [poly(f"outline{k}", outline, -.05, .05, c, mode="intersect")]+[cyl(f"scoop{k}{i}", [x, y, 0], r, .1, c, axis="z", mode="sub", round=0) for i, (x, y, r) in enumerate(hollows)]
    body = grp("body", [lathe("lens", [cx, cy, 0], [[r0, -t/2], [R*.80, -t*.30], [R, -.0028], [R, .0028], [R*.80, t*.30], [r0, t/2]], c, axis="z"), *cuts("a")])
    edge = grp("edge", [lathe("ground", [cx, cy, 0], [[R*.83, -t*.30], [R+.001, -.0032], [R+.001, .0032], [R*.83, t*.30]], "#d8dce0", axis="z"),
                        cyl("in", [cx, cy, 0], R*.83, .1, c, axis="z", mode="sub", round=0), *cuts("b")])
    return grp(n, [body, edge])

@piece("battle_axe")
def battle_axe():
    # 78 cm: bearded main bit to +x, a smaller bit behind, iron eye and langets
    H = .66
    wood = [haft("haft", [(0, -.022, .026, .017), (.035, -.020, .024, .016), (.09, -.006, .018, .0135), (.18, .002, .0176, .0135), (.28, .006, .0175, .0135), (.36, .004, .0178, .0137), (.50, .000, .0185, .014), (.62, 0, .021, .0155), (.76, 0, .021, .0155)])]
    wood[0] = grp("haftg", [wood[0], cyl("hole", [-.020, .030, 0], .007, .08, DK, axis="z", mode="sub")])
    hx_at = lambda y: float(np.interp(y, [.09, .18, .28], [-.006, .002, .006]))
    grip = [haft("sleeve", [(y, hx_at(y), .0192, .0148) for y in (.09, .18, .268)], LE),
            *[torus(f"wr{i}", [hx_at(.096+.0128*i), .096+.0128*i, 0], .0162, .0046, LE2) for i in range(14)]]
    main = axe_blade("bit", (0, H-.03), .220, [(.020, H-.055), (.10, H-.25), (.25, H-.21), (.25, H+.13), (.10, H+.15), (.020, H+.052)],
                     [(.070, H+.150, .108), (.060, H-.195, .134)], .030, ST2)
    back = axe_blade("back", (0, H+.01), .118, [(-.15, H-.09), (-.020, H-.034), (-.020, H+.040), (-.15, H+.12)],
                     [(-.052, H-.096, .064), (-.050, H+.118, .072)], .024, ST2, r0=.03)
    eye = [bx("eye", -.032, .032, H-.058, H+.052, -.024, .024, ST, round=.18), bx("lip0", -.035, .035, H-.058, H-.042, -.027, .027, ST2, round=.2),
           bx("lip1", -.035, .035, H+.036, H+.052, -.027, .027, ST2, round=.2), rivet("boss", (0, H, .024), .022, ST2, mirror="z"),
           *langets("lang", H-.185, H-.050, .0150, count=2, w=.019),
           bx("wedge", -.012, .012, .758, .772, -.004, .004, ST2)]
    return held("Battle axe 78 cm: curved ash haft with grip and lanyard hole, bearded bit and back bit on an iron eye with langets",
                [layer("Wood", "lumber", wood), layer("Leather", "leather", grip), layer("Steel", "steel", [main, back, *eye])])

@piece("war_hammer")
def war_hammer():
    # 80 cm two-faced maul: chamfered head 27 cm, haft, langets, grip, iron butt
    H = .70
    def sq(h, d): k = .72; return [(h, d*k), (h*k, d), (-h*k, d), (-h, d*k), (-h, -d*k), (-h*k, -d), (h*k, -d), (h, -d*k)]
    st = [(-.140, sq(.052, .046)), (-.125, sq(.072, .064)), (-.085, sq(.072, .064)), (-.070, sq(.052, .046)), (-.055, sq(.058, .050)), (-.045, sq(.080, .062)),
          (.045, sq(.080, .062)), (.055, sq(.058, .050)), (.070, sq(.052, .046)), (.085, sq(.072, .064)), (.125, sq(.072, .064)), (.140, sq(.052, .046))]
    head = along_x("head", [stack("h", st, ST2)], at=[0, H, 0])
    trim = [band("collar", H-.108, H-.074, .027, ST), torus("col_r", [0, H-.104, 0], .026, .006, DK), band("cap", H+.076, H+.095, .022, DK),
            *langets("lang", H-.21, H-.10, .0175, count=2, w=.02),
            lathe("butt", [0, 0, 0], [[.022, 0], [.032, .006], [.032, .040], [.024, .048]], ST2), torus("butt_r", [0, .048, 0], .022, .006, ST)]
    wood = [lathe("haft", [0, 0, 0], [[.019, .03], [.020, .30], [.0185, H-.1], [.019, H+.08]], WD)]
    grip = [cyl("g", [0, .165, 0], .0225, .23, LE, round=.05), *wraps("w", .05, .28, .0225, .0038, LE2, 10), band("g0", .278, .298, .027, ST)]
    return held("War hammer 80 cm: heavy two-faced chamfered head, collar and langets, leather grip, iron butt",
                [layer("Wood", "lumber", wood), layer("Steel", "steel", [head, *trim]), layer("Leather", "leather", grip)])

def spiked_ball(n, c, R, L, col=ST2):
    out = [ball(n, P(*c), 2*R, col), torus(n+"eq", c, R-.001, .004, DK)]
    dirs = [(0, 1, 0), (0, -1, 0)]+[(cs(a), 0, sn(a)) for a in range(0, 360, 60)]+[(cs(a)*.71, s*.71, sn(a)*.71) for a in range(30, 390, 60) for s in (1, -1)]
    for i, d in enumerate(dirs):
        if d == (0, -1, 0): continue
        base = [c[j]+d[j]*(R-.004) for j in range(3)]
        out += [cone(f"{n}s{i}", base, d, L*.34, L, ST, r1=L*.075), cone(f"{n}w{i}", base, d, L*.45, L*.2, DK, r1=L*.36)]
    return out

@piece("mace")
def mace():
    # 66 cm flanged by spikes: ball 11 cm, iron shaft above a leather grip
    B = (0, .575, 0)
    steel = [lathe("pommel", [0, 0, 0], [[.004, 0], [.028, .032], [.028, .044], [.018, .052]], ST2), lathe("shaft", [0, 0, 0], [[.015, .24], [.017, .52]], ST),
             band("r0", .24, .262, .022, ST2), band("r1", .42, .432, .020, ST2), band("socket", .495, .527, .027, ST2), torus("sr", [0, .50, 0], .027, .005, DK),
             *spiked_ball("ball", B, .064, .044)]
    grip = [cyl("g", [0, .147, 0], .017, .20, LE, round=.05), *wraps("w", .052, .24, .0168, .0038, LE2, 11)]
    return held("Mace 66 cm: spiked iron ball on an iron shaft, leather grip, pointed pommel", [layer("Steel", "steel", steel), layer("Leather", "leather", grip)])

@piece("morning_star")
def morning_star():
    # flail: 56 cm handle, iron chain, spiked ball 11 cm hanging beside it
    BX, BY, R, L = .20, .096, .052, .044
    steel = [lathe("pommel", [0, 0, 0], [[.004, 0], [.026, .030], [.026, .042], [.017, .050]], ST2), band("r0", .20, .222, .022, ST2),
             lathe("cap", [0, 0, 0], [[.019, .49], [.026, .50], [.026, .545], [.018, .553]], ST2), torus("cr", [0, .512, 0], .026, .0045, DK),
             torus("eye", [0, .568, 0], .016, .0055, ST2, axis="z"), *spiked_ball("ball", (BX, BY, 0), R, L),
             torus("eye2", [BX, BY+R+.052, 0], .014, .0055, ST2, axis="z"), cyl("stud", [BX, BY+R+.02, 0], .011, .045, ST2, round=.2)]
    # chain: stadium links, every other one turned a quarter
    path = [(0, .578), (.035, .615), (.09, .625), (.145, .60), (.18, .55), (.196, .49), (.20, .40), (BX, BY+R+.062)]
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]; tot = sum(seg)
    def at(s):
        for a, b, l in zip(path, path[1:], seg):
            if s <= l: return np.array((a[0]+(b[0]-a[0])*s/l, a[1]+(b[1]-a[1])*s/l, 0))
            s -= l
        return np.array((*path[-1], 0))
    N = max(2, round(tot/.036))
    for i in range(N):
        a, b = at(i*tot/N), at((i+1)*tot/N); m = (a+b)/2; u = (b-a)/np.linalg.norm(b-a)
        v = np.array((-u[1], u[0], 0)) if i % 2 == 0 else np.array((0, 0, 1.))
        h, w = .0175, .0105
        pts = [m-u*h+v*w*.5, m-u*h*.6+v*w, m+u*h*.6+v*w, m+u*h+v*w*.5, m+u*h-v*w*.5, m+u*h*.6-v*w, m-u*h*.6-v*w, m-u*h-v*w*.5]
        steel += [rod(f"l{i}_{j}", p, q, .0043, ST, round_=1) for j, (p, q) in enumerate(zip(pts, pts[1:]+pts[:1]))]
    wood = [lathe("haft", [0, 0, 0], [[.016, .04], [.018, .50]], WD)]
    grip = [cyl("g", [0, .125, 0], .019, .155, LE, round=.05), *wraps("w", .05, .20, .0188, .0038, LE2, 9)]
    return held("Morning star flail: wooden handle with leather grip, iron chain, spiked ball", [layer("Wood", "lumber", wood), layer("Leather", "leather", grip), layer("Steel", "steel", steel)])

# ================================================================ pole arms
def pole(top, r=.017): return [lathe("shaft", [0, 0, 0], [[r*.92, .05], [r*1.05, top*.5], [r, top]], WD)]
def butt(r=.017): return [lathe("shoe", [0, 0, 0], [[.006, 0], [r*1.2, .05], [r*1.2, .09], [r*1.08, .095]], ST2), torus("shoe_r", [0, .09, 0], r*1.1, .005, DK)]
def socket(y0, y1, r, rt): return [lathe("socket", [0, 0, 0], [[r*1.18, y0], [r*1.05, y0+.012], [rt, y1]], ST2), torus("so0", [0, y0+.006, 0], r*1.12, .007, ST), torus("so1", [0, y1-.02, 0], rt*1.12, .007, ST)]

@piece("spear")
def spear():
    # 2.1 m: ash shaft, socketed leaf head 30 cm with side lugs, langets
    steel = [*butt(), *socket(1.67, 1.82, .019, .016), *langets("lang", 1.50, 1.69, .0165, count=3),
             stack("blade", [(1.81, dia(.030, .030)), (1.845, dia(.062, .026)), (1.90, dia(.092, .025)), (2.00, dia(.056, .021)), (2.11, dia(.003, .005))], ST),
             stack("rib", [(1.815, dia(.016, .033)), (2.04, dia(.008, .0215)), (2.085, dia(.002, .009))], ST2)]
    for s in (1, -1):
        steel.append(grp(f"lug{s}", [stack(f"lg{s}", [(0, dia(.030, .022)), (.040, dia(.020, .016)), (.080, dia(.003, .006))], ST)], at=[s*.012, 1.77, 0], rotate=[0, 0, -s*62]))
    return held("Spear 2.1 m: ash shaft, iron shoe, socket with langets, leaf-shaped head with two lugs", [layer("Wood", "lumber", pole(1.70)), layer("Steel", "steel", steel)])

def barbed(n, y0, L, w, t, c=ST):
    """Arrow-shaped tine head with two barbs that point back."""
    out = [stack(n+"m", [(y0, dia(w*.34, t)), (y0+L*.22, dia(w*.66, t)), (y0+L, dia(.003, .005))], c)]
    for s in (1, -1):
        out.append(poly(f"{n}b{s}", [(0, y0+L*.14), (s*w*.5, y0-L*.14), (s*w*.30, y0+L*.34), (0, y0+L*.5)][::s], -t*.3, t*.3, c))
    return out

@piece("trident")
def trident():
    # 2.0 m: three barbed tines forged out of one socket
    Y = 1.62
    steel = [*butt(), *socket(1.45, 1.61, .019, .021), torus("k0", [0, 1.60, 0], .022, .009, ST), torus("k1", [0, 1.625, 0], .021, .009, ST2),
             *langets("lang", 1.31, 1.47, .0165, count=2), lathe("mid", [0, 0, 0], [[.021, Y-.02], [.016, Y+.03], [.012, Y+.25]], ST), *barbed("c", Y+.255, .13, .085, .022)]
    for s in (1, -1):
        pts = [(0, Y), (.055*s, Y+.012), (.105*s, Y+.05), (.128*s, Y+.11), (.130*s, Y+.18), (.132*s, Y+.235)]
        rs = [.019, .017, .0155, .014, .013, .012]
        steel.append(fine(f"tine{s}", [spl("a", [(x, y, 0, r) for (x, y), r in zip(pts[:3], rs[:3])], ST), spl("b", [(x, y, 0, r) for (x, y), r in zip(pts[2:5], rs[2:5])], ST),
                                       spl("c", [(x, y, 0, r) for (x, y), r in zip(pts[3:], rs[3:])], ST)], 10))
        steel += barbed(f"h{s}", Y+.245, .10, .070, .019) if s > 0 else []
        if s < 0: steel.append(grp("hl", barbed("hl", 0, .10, .070, .019), at=[-.132, Y+.245, 0]))
    steel = [g if not g["name"].startswith("h1") else grp("hr", [g], at=[.132, 0, 0]) for g in steel]
    return held("Trident 2 m: long shaft, socket, three barbed tines", [layer("Wood", "lumber", pole(1.48)), layer("Steel", "steel", steel)])

@piece("halberd")
def halberd():
    # 2.1 m: top spike, axe blade to +x, back fluke to -x, long langets
    H = 1.73
    steel = [*butt(.019), *socket(1.58, 1.82, .021, .016), *langets("lang", 1.22, 1.60, .0182, count=5, w=.018),
             stack("spike", [(1.81, dia(.020, .024)), (1.86, dia(.056, .023)), (1.92, dia(.040, .021)), (2.11, dia(.003, .004))], ST),
             stack("rib", [(1.815, dia(.012, .027)), (2.05, dia(.006, .0155))], ST2),
             axe_blade("axe", (.0, H), .250, [(.012, H-.052), (.11, H-.23), (.28, H-.19), (.28, H+.17), (.11, H+.19), (.012, H+.040)],
                       [(.080, H+.160, .108), (.068, H-.190, .135)], .026, ST2, r0=.03)]
    fluke = [(-.010, 0), (-.075, .012), (-.128, .002), (-.170, -.040)]
    half = [(.026, .011), (.017, .010), (.011, .008), (.0022, .003)]
    steel.append(grp("fluke", [along_x("f", [stack("fk", [(x, [(-y+h, 0), (-y, t), (-y-h, 0), (-y, -t)]) for (x, y), (h, t) in zip(fluke[::-1], half[::-1])], ST)], at=[0, 0, 0])], at=[0, H+.012, 0]))
    steel += [bx("collar", -.028, .028, H-.052, H+.048, -.021, .021, ST2, round=.25), rivet("boss", (0, H, .021), .022, ST, mirror="z")]
    return held("Halberd 2.1 m: four-edged top spike, crescent axe blade, hooked back fluke, socket and long riveted langets", [layer("Wood", "lumber", pole(1.62, .019)), layer("Steel", "steel", steel)])

@piece("lance")
def lance():
    # jousting lance 3 m: butt, grip, steel vamplate, tapered painted pole, coronel tip
    BL, GO = "#4a68a8", "#d9aa45"
    y0, y1, r0, r1 = .66, 2.90, .050, .019
    R = lambda y: r0+(r1-r0)*(y-y0)/(y1-y0)
    stripes = [lathe("core", [0, 0, 0], [[r0-.002, y0-.04], [r1-.002, y1]], BL)]
    n = 17; h = (y1-y0)/n
    for i in range(n):
        ym = y0+h*(i+.5)
        stripes.append(grp(f"s{i}", [lathe("c", [0, 0, 0], [[R(ym-.14)+.0015, ym-.14], [R(ym+.14)+.0015, ym+.14]], GO if i % 2 else BL),
                                     box("cut", [0, ym, 0], [.14, h*1.02, .14], GO if i % 2 else BL, rotate=[0, 0, 32], mode="intersect")]))
    steel = [lathe("butt", [0, 0, 0], [[.020, 0], [.033, .012], [.031, .07], [.026, .09]], ST2), torus("b_r", [0, .085, 0], .027, .007, ST),
             lathe("vamp", [0, 0, 0], [[.165, .50], [.160, .525], [.105, .575], [.070, .66], [.060, .70]], ST),
             lathe("vhollow", [0, 0, 0], [[.150, .49], [.135, .525], [.082, .58], [.045, .655]], DK, mode="sub"),
             torus("rim", [0, .515, 0], .158, .012, ST2), *[rivet(f"rv{i}", (.103*cs(a), .59, .103*sn(a)), .018) for i, a in enumerate(range(0, 360, 45))],
             lathe("tip", [0, 0, 0], [[.024, 2.87], [.026, 2.89], [.020, 2.92], [.005, 3.0]], ST)]
    grip = [cyl("g", [0, .31, 0], .026, .34, LE, round=.03), *wraps("w", .14, .48, .0265, .005, LE2, 9), lathe("neck", [0, 0, 0], [[.024, .07], [.024, .15]], WD), lathe("thru", [0, 0, 0], [[.028, .47], [.046, .64]], WD)]
    collar = [band("gold", .685, .73, .056, GO, .006)]
    return held("Jousting lance 3 m: leather grip, steel vamplate guard, long tapered pole in blue and gold bands, steel tip",
                [layer("Wood", "lumber", stripes+collar, finish="painted"), layer("Steel", "steel", steel), layer("Leather", "leather", grip)])

@piece("blowgun")
def blowgun():
    # 90 cm bamboo tube with nodes and brass bands, two darts lying by it
    B, B2, BR = "#c08a4a", "#a06c34", "#c9a35a"
    R = .030
    tube_ = [lathe("t", [0, 0, 0], [[R, -.45], [R*.93, .45]], B), *[torus(f"n{i}", [0, y, 0], R*.965-.001, .0045, B2) for i, y in enumerate((-.19, .09, .33))],
             lathe("mouth", [0, 0, 0], [[R*1.32, -.465], [R*1.36, -.45], [R, -.40]], B2), cyl("bore", [0, 0, 0], .016, 1.2, "#5a3c22", mode="sub", round=0)]
    brass = [grp(f"b{i}", [band("o", y, y+.028, R+.004, BR), cyl("i", [0, y+.014, 0], R*.92, .06, BR, mode="sub", round=0)]) for i, y in enumerate((-.36, .22, .415))]
    darts, fl, tips = [], [], []
    for k, (x0, z) in enumerate(((-.10, .046), (-.08, .082))):
        y = .022
        darts.append(rod(f"d{k}", [x0, y, z], [x0+.19, y, z], .006, "#c9a066"))
        tips += [cone(f"p{k}", (x0, y, z), (-1, 0, 0), .0062, .055, ST, r1=.001), cyl(f"w{k}", [x0+.006, y, z], .0085, .016, ST2, axis="x")]
        f = [(x0+.19, .007), (x0+.215, .022), (x0+.27, .022), (x0+.245, .007)]
        fl += [poly(f"v{k}a", [(a, y+b*s) for a, b in f][::-s], z-.0028, z+.0028, "#b8443a") for s in (1, -1)]
        fl += [grp(f"v{k}h", [poly(f"v{k}c{s}", [(a, b*s) for a, b in f][::-s], -.0028, .0028, "#b8443a") for s in (1, -1)], at=[0, y, z], rotate=[90, 0, 0])]
        darts.append(rod(f"dd{k}", [x0+.18, y, z], [x0+.262, y, z], .0062, "#c9a066"))
    lay = lambda n, s: [along_x(n, s, at=[0, .0365, 0])]
    return ("Blowgun: bamboo tube 90 cm with nodes, flared mouthpiece and brass bands, two feathered darts",
            [layer("Bamboo", "bamboo", lay("tube", tube_)), layer("Brass", "brass", lay("bands", brass)), layer("Wood", "lumber", darts),
             layer("Steel", "steel", tips), layer("Feather", "feather", fl)], {"mount": "surface"})

@piece("whip")
def whip():
    # bullwhip lying coiled, 55 cm across: braided handle, wrist loop, thong that thins to a split cracker
    R0 = .014
    C = (.06, 0, 0)
    pts = []
    for i in range(97):
        f = i/96; a = math.radians(180+f*1010); R = .255-.175*f; r = .0145-.0095*f
        pts.append((C[0]+R*math.cos(a), r, C[2]+R*math.sin(a), r))
    # join the coil to the handle: handle lies at the left, along z, pointing back
    x = pts[0][0]; z0 = pts[0][2]
    thong = [rod(f"t{i}", a[:3], b[:3], (a[3]+b[3])/2, LE2 if (i//2) % 2 else "#7e472a", round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    e = pts[-1][:3]; d = np.array(pts[-1][:3])-np.array(pts[-3][:3]); d /= np.linalg.norm(d)
    for k, s in enumerate((-.45, 0, .45)):
        v = np.array((d[0]*cs(s*60)-d[2]*sn(s*60), 0, d[0]*sn(s*60)+d[2]*cs(s*60)))
        thong.append(rod(f"c{k}", e, (e[0]+v[0]*.075, .0036, e[2]+v[2]*.075), .0034, LE, round_=1))
    h = [rod("h", [x, .022, z0-.005], [x, .022, z0+.25], .019, LE), *[torus(f"k{i}", [x, .022, z0+f], .0205, .0058, LE2, axis="z") for i, f in enumerate((0, .022, .16, .182))],
         *[torus(f"w{i}", [x, .022, z0+.045+.017*i], .0185, .0032, LE2, axis="z") for i in range(6)], ball("knob", [x, .024, z0+.255], [.048, .046, .034], LE)]
    loop = [(x, z0+.262), (x-.028, z0+.30), (x-.034, z0+.345), (x-.012, z0+.372), (x+.016, z0+.358), (x+.022, z0+.315), (x+.004, z0+.262)]
    h += [bent("loop", [(a, .008, b) for a, b in loop], .0075, LE2, f=.02)]
    return held("Bullwhip coiled: leather-wrapped handle with knob and wrist loop, braided thong thinning to a split cracker", [layer("Leather", "leather", h+thong)])

# ================================================================ armour
def oval(w, f, b, n=12, x=0, z=0):
    """Section: half width w, depth f to the front, b to the back."""
    return [(x+w*cs(a), z+(f if sn(a) > 0 else b)*sn(a)) for a in (90+i*360/n for i in range(n))]
def plate(n, st, wall, c, cuts=()):
    """Hollow plate, open above and below: stations [(y, half width, front, back, x, z)]. Round ones are turned along their slant, flat ones are cut to an oval."""
    y0, w0, f0, b0, x0, z0 = st[0]; y1, w1, f1, b1, x1, z1 = st[-1]
    def turned_(t, ext):
        if all(abs(f-w) < .012 and abs(b-w) < .012 for y, w, f, b, x, z in st):
            a = np.array((x0, y0, z0)); d = np.array((x1, y1, z1))-a; H_ = float(np.linalg.norm(d))
            pr = [[(w+f+b)/3-t, H_*(y-y0)/(y1-y0)] for y, w, f, b, x, z in st]
            pr = [[pr[0][0], -ext], *pr, [pr[-1][0], H_+ext]] if ext else pr
            return [lathe("l", P(*a), pr, c, rotate=aim(d))]
        deep = max(s[2] for s in st) > max(s[1] for s in st)   # deeper than wide: turn the depth, cut the width
        pr = [[(f if deep else w)-t, y] for y, w, f, b, x, z in st]
        if ext: pr = [[pr[0][0], pr[0][1]-ext], *pr, [pr[-1][0], pr[-1][1]+ext]]
        W = max(s[1] for s in st)-t; F = max(s[2] for s in st)-t; B = max(s[3] for s in st)-t
        return [lathe("l", [x0, 0, z0], pr, c), cyl("oval", [x0, (y0+y1)/2, z0+(F-B)/2], 1, y1-y0+.1, c, mode="intersect")|{"size": [2*W, y1-y0+.1, F+B]}]
    return grp(n, [grp("o", turned_(0, 0)), grp("i", turned_(wall, .02), mode="sub"), *cuts])

def helmet_shapes():
    """Close helmet, 32 cm high, its foot at y = 0, face to +z. Returns (skull and gorget, visor)."""
    def sk(t, c):
        return [ball("dome", [0, .185, -.004], [.224-2*t, .262-2*t, .262-2*t], c),
                grp("cheek", [lathe("l", [0, 0, -.006], [[.092-t, .055], [.108-t, .12], [.112-t, .19]], c), cyl("oval", [0, .12, -.006], 1, .2, c, mode="intersect")|{"size": [.224-2*t, .2, .256-2*t]}])]
    body = grp("skull", [grp("o", sk(0, ST)), grp("i", sk(.009, DK), mode="sub"), bx("open", -.082, .082, .085, .195, .03, .2, DK, mode="sub")])
    comb = grp("comb", [ball("c", [0, .187, -.004], [.022, .282, .280], ST2), ball("in", [0, .185, -.004], [.3, .248, .248], ST2, mode="sub"), bx("keep", -.02, .02, .17, .4, -.2, .14, ST2, mode="intersect")])
    gorget = [plate("g0", [(.000, .142, .142, .142, 0, 0), (.030, .118, .118, .118, 0, 0), (.058, .109, .109, .109, 0, 0)], .008, ST),
              plate("g1", [(.040, .114, .114, .114, 0, 0), (.078, .107, .107, .107, 0, 0)], .008, ST2),
              *[rivet(f"gr{i}", (.130*cs(a), .016, .130*sn(a)), .012, DK) for i, a in enumerate((35, 90, 145))]]
    pivots = [cyl("rose", [.112, .170, .012], .022, .014, ST2, axis="x", mirror="x", round=.3), rivet("pin", (.120, .170, .012), .012, DK, mirror="x")]
    # visor: a pointed snout, its plan two arcs that meet in a ridge, its side a beak
    def snout(t, c):
        prof = [(-.01, .072+t), (.108-t*.5, .072+t), (.180-t*1.3, .148), (.130-t, .220-t), (-.01, .232-t)]
        return [poly("side", prof, -.14, .14, c, rotate=[0, -90, 0]),
                *[cyl(f"arc{k}", [k*.069, .15, 0], .188-t, .2, c, mode="intersect", round=0) for k in (-1, 1)], ball("round", [0, .150, 0], [.244-2*t, .240-2*t, .44], c, mode="intersect")]
    slots = [bx("sight", .008, .092, .168, .181, .03, .25, DK, mode="sub", mirror="x")]
    slots += [bx(f"breath{i}", .018+.020*i, .027+.020*i, .090, .143, .05, .25, DK, mode="sub", mirror="x") for i in range(4)]
    visor = grp("visor", [grp("o", snout(0, ST)), grp("i", snout(.008, DK), mode="sub"), bx("back", -.2, .2, 0, .3, -.1, .028, DK, mode="sub"), *slots])
    edge = grp("brow", [grp("o", snout(-.004, ST2)), grp("i", snout(.008, DK), mode="sub"), bx("band", -.2, .2, .196, .210, .028, .3, ST2, mode="intersect")])
    return [body, comb, *gorget, *pivots], [visor, edge]

@piece("knight_helmet")
def knight_helmet():
    a, v = helmet_shapes()
    return ("Close helmet 32 cm: round skull with comb, pointed visor with sights and breaths on side pivots, gorget lames",
            [layer("Steel", "steel", a, hollow=True), layer("Steel_visor", "steel", v, hollow=True)],
            {"mount": "surface", "parts": {"visor": part(["Steel_visor"], "hinge", [0, .170, .012], [1, 0, 0])},
             "sockets": {"worn": {"fits": "head", "at": [0, .02, 0], "size": .20}}})

@piece("gauntlet")
def gauntlet():
    # right gauntlet 36 cm, lying: fingers to -x, flared cuff to +x, thumb to the front
    G = "#5d3a28"
    def lame(n, x0, x1, ry0, rz0, ry1, rz1, y0, y1, c, open_below=True, t=.0045):
        """Curved plate from x0 to x1: half sections (ry, rz) round a centre height y0..y1."""
        a = np.array((x0, y0, 0)); d = np.array((x1-x0, y1-y0, 0)); L_ = float(np.linalg.norm(d)); rot = aim(d); mid = P(*(a+d/2))
        def turned_(t, e):
            pr = [[rz0-t, 0], [rz1-t, L_]]
            if e: pr = [[rz0-t, -e], *pr, [rz1-t, L_+e]]
            return [lathe("l", P(*a), pr, c, rotate=rot), S("cylinder", "oval", mid, [2*(max(ry0, ry1)-t), L_+2*e+.01, 2*(max(rz0, rz1)-t)], c, rotate=rot, mode="intersect")]
        return grp(n, [grp("o", turned_(0, 0)), grp("i", turned_(t, .006), mode="sub")])
    steel = [lame("cuff", .030, .165, .037, .053, .066, .084, .058, .072, ST), lame("cuff_rim", .152, .170, .068, .087, .072, .091, .071, .074, ST2),
             lame("w0", .008, .046, .035, .054, .040, .058, .055, .058, ST2), lame("w1", -.014, .022, .033, .056, .037, .058, .052, .055, ST),
             lame("back", -.072, .000, .028, .060, .035, .056, .046, .053, ST), lame("knuckle", -.092, -.062, .029, .064, .031, .062, .043, .047, ST2)]
    steel += [rivet(f"gad{i}", (-.078, .071-.001*i, z), [.018, .012, .016], ST) for i, z in enumerate((-.043, -.015, .015, .043))]
    steel += [rivet(f"rv{i}", (.161, .0725+r*cs(a), r*sn(a)), .011, DK) for i, a in enumerate((-70, -35, 0, 35, 70)) for r in [min(.089, 1/math.hypot(cs(a)/.072, sn(a)/.091))]]
    glove = [ball("palm", [-.030, .040, 0], [.11, .036, .10], G), rod("wrist", [-.03, .045, 0], [.005, .050, 0], .026, G, round_=1)]
    for i, (z, L) in enumerate(((-.043, .80), (-.015, 1.0), (.015, 1.05), (.043, .92))):
        P_ = [(-.082, .046), (-.082-.040*L, .044), (-.082-.072*L, .030), (-.082-.092*L, .013)]
        for j in range(3):
            (xa, ya), (xb, yb) = P_[j], P_[j+1]; d = np.array((xb-xa, yb-ya, 0)); l = np.linalg.norm(d); d /= l
            r = .0162-.0012*j
            steel += [rod(f"f{i}{j}", (xa, ya, z), (xb, yb, z), r-.0012, ST if j % 2 == 0 else ST2, round_=.35),
                      cyl(f"c{i}{j}", [xa-d[0]*.002, ya-d[1]*.002, z], r+.0006, .012, ST, round=.3, rotate=aim(d))]
        steel.append(ball(f"tip{i}", [P_[-1][0], P_[-1][1], z], .022, ST))
    T = [(-.020, .042, .050), (-.060, .032, .074), (-.094, .024, .082), (-.122, .013, .084)]
    for j, (a, b) in enumerate(zip(T, T[1:])):
        d = np.array(b)-np.array(a); d /= np.linalg.norm(d); r = .0170-.0018*j
        steel += [rod(f"th{j}", a, b, r-.001, ST if j % 2 == 0 else ST2, round_=.35), cyl(f"thc{j}", P(*(np.array(a)+d*.004)), r+.0008, .014, ST, round=.3, rotate=aim(d))]
    steel.append(ball("thtip", P(*T[-1]), .025, ST))
    return ("Plate gauntlet 36 cm: flared riveted cuff, wrist lames, hand plate with knuckle studs, jointed finger and thumb plates over a leather glove",
            [layer("Steel", "steel", steel, hollow=True), layer("Leather", "leather", glove, hollow=True)], {"mount": "surface"})

@piece("suit_of_armor")
def suit_of_armor():
    # standing harness for a 1.75 m man on a 5 cm board: ankle .13, knee .55, hip .97, waist 1.10, shoulder 1.50, helmet top 1.86
    T = .008
    wood = [bx("board", -.30, .30, 0, .035, -.20, .24, WD, round=.05), bx("top", -.27, .27, .03, .055, -.17, .21, WD2, round=.08)]
    st = []
    for s in (1, -1):
        X = .112*s
        # sabaton: overlapping lames to a blunt point
        for i, (z, w, h) in enumerate(((.015, .056, .075), (.058, .055, .062), (.098, .051, .050), (.134, .042, .038))):
            st.append(grp(f"sab{s}{i}", [ball("o", [X, .056, z], [2*w, 2*h, .085], ST if i % 2 == 0 else ST2), bx("cut", X-.1, X+.1, -.1, .054, -.1, .3, ST, mode="sub")]))
        st.append(cone(f"toe{s}", (X, .068, .150), (0, -.12, 1), .020, .055, ST))
        st.append(plate(f"heel{s}", [(.055, .057, .062, .066, X, -.005), (.15, .044, .046, .048, X, -.004)], T, ST2))
        st.append(plate(f"greave{s}", [(.135, .045, .048, .048, X, 0), (.24, .051, .052, .060, X*.99, 0), (.38, .070, .062, .082, X*.98, -.004), (.51, .056, .062, .056, X*.97, 0)], T, ST))
        st.append(plate(f"knee_lo{s}", [(.485, .060, .068, .060, X*.97, 0), (.535, .062, .074, .062, X*.96, 0)], T, ST2))
        st += [ball(f"cop{s}", [X*.96, .565, .040], [.108, .100, .088], ST), ball(f"wing{s}", [X*.96+.062*s, .565, .006], [.030, .088, .078], ST2), rivet(f"cr{s}", (X*.96, .565, .084), .018, ST2)]
        st.append(plate(f"knee_hi{s}", [(.595, .063, .074, .064, X*.96, 0), (.645, .068, .074, .068, X*.95, 0)], T, ST2))
        st.append(plate(f"cuisse{s}", [(.625, .064, .068, .064, X*.95, 0), (.76, .078, .084, .078, X*.92, 0), (.93, .090, .090, .090, X*.88, -.004)], T, ST))
    # hips and waist: three fauld lames, two tassets hanging over the thighs
    st.append(plate("brayette", [(.875, .158, .092, .105, 0, 0), (.96, .175, .112, .120, 0, 0)], T, DK))
    for i, (y, w) in enumerate(((.935, .190), (.985, .180), (1.035, .168))):
        st.append(plate(f"fauld{i}", [(y, w, .132-i*.005, .132-i*.005, 0, 0), (y+.068, w-.016, .118-i*.004, .118-i*.004, 0, 0)], T, ST if i % 2 == 0 else ST2))
    for s in (1, -1):
        for i, (y, w, f) in enumerate(((.875, .088, .132), (.815, .092, .136), (.755, .094, .138))):
            st.append(plate(f"tas{s}{i}", [(y, w+.006, f+.008, .060, .104*s, .006), (y+.082, w-.002, f-.008, .060, .100*s, .006)], T, ST if i % 2 == 0 else ST2,
                            cuts=[bx("front", -.4, .4, y-.1, y+.2, -.4, .045, DK, mode="sub")]))
            st.append(rivet(f"tr{s}{i}", (.104*s, y+.035, f+.004), .018, DK))
        st.append(rod(f"shin{s}", [.111*s, .17, .048], [.110*s, .39, .062], .006, ST2, round_=1))
        st.append(rod(f"thigh{s}", [.106*s, .66, .070], [.101*s, .90, .089], .006, ST2, round_=1))
    # breast and back
    def chest(t, c, ext):
        pr = [[.158-t, 1.085], [.156-t, 1.14], [.190-t, 1.27], [.205-t, 1.37], [.190-t, 1.45], [.092-t, 1.53]]
        if ext: pr = [[pr[0][0], 1.085-ext], *pr, [pr[-1][0], 1.53+ext]]
        side_ = [(x, y-1.3) for x, y in ((-.108+t, 1.06), (.112-t, 1.06), (.150-t, 1.28), (.146-t, 1.37), (.078-t, 1.55), (.030-t, 1.61), (-.050+t, 1.61), (-.092+t, 1.55), (-.124+t, 1.37))]
        return [lathe("l", [0, 0, 0], pr, c), poly("side", side_, -.25, .25, c, at=[0, 1.3, 0], rotate=[0, -90, 0], mode="intersect", soft=.03)]
    st.append(grp("cuirass", [grp("o", chest(0, ST, 0)), grp("i", chest(.010, DK, .02), mode="sub")]))
    st.append(plate("belt", [(1.092, .160, .122, .117, 0, 0), (1.122, .159, .125, .117, 0, 0)], T, ST2))
    for i, (a, b) in enumerate((((1.135, .119), (1.28, .148)), ((1.28, .148), (1.37, .144)), ((1.37, .144), (1.48, .103)))):
        st.append(rod(f"crease{i}", [0, a[0], a[1]], [0, b[0], b[1]], .007, ST2, round_=1))
    for s in (1, -1):
        sh = (.215*s, 1.425)
        for i, (dx, dy, w, h) in enumerate(((.004, .024, .190, .165), (.032, -.030, .160, .128), (.046, -.074, .132, .104))):
            c = [sh[0]+dx*s, sh[1]+dy, -.004]
            st.append(grp(f"pauld{s}{i}", [ball("o", c, [w, h, w*1.12+.02], ST if i % 2 == 0 else ST2), ball("i", c, [w-2*T, h-2*T, w*1.12+.02-2*T], DK, mode="sub"), bx("cut", c[0]-.2, c[0]+.2, c[1]-.3, c[1]-h*.12, -.3, .3, DK, mode="sub")]))
        E = .292*s; W = .318*s
        def limb(n, y0, x0, r0, y1, x1, r1, c, z0=0, z1=0): return plate(n, [(y0, r0, r0, r0, x0, z0), (y1, r1, r1, r1, x1, z1)], T, c)
        st += [limb(f"rere{s}", 1.165, E, .047, 1.405, .252*s, .058, ST),
               limb(f"elbo{s}", 1.135, E*1.004, .050, 1.195, E*.996, .052, ST2),
               ball(f"couter{s}", [E, 1.155, -.028], [.092, .092, .082], ST), ball(f"cwing{s}", [E+.048*s, 1.155, 0], [.026, .082, .070], ST2),
               limb(f"vamb{s}", .900, W, .037, 1.142, E, .050, ST, z0=.022),
               limb(f"cuff{s}", .835, W*1.004, .040, .945, W*.992, .058, ST2, z0=.028, z1=.018),
               limb(f"hand{s}", .775, W*1.008, .033, .855, W*1.004, .034, ST, z0=.033, z1=.028),
               ball(f"knu{s}", [W*1.008, .778, .034], [.064, .040, .066], ST2)]
        for k, z in enumerate((.010, .026, .042, .058)):
            st.append(rod(f"fg{s}{k}", [W*1.01, .778, z], [W-.006*s, .715+.006*(k in (0, 3)), z+.004], .0092, ST, round_=1))
        st.append(rod(f"thm{s}", [W-.012*s, .835, .055], [W-.026*s, .765, .070], .0115, ST2, round_=1))
    helm, visor = helmet_shapes()
    st.append(grp("helm", helm+visor, at=[0, 1.515, -.006]))
    post = [rod("post", [0, .05, -.04], [0, 1.15, -.04], .022, WD2), rod("cross", [-.12, .95, -.02], [.12, .95, -.02], .016, WD2), rod("arms", [-.25, 1.40, -.02], [.25, 1.40, -.02], .018, WD2),
            rod("neck", [0, 1.14, -.04], [0, 1.60, -.02], .02, WD2)]
    post += [rod("yoke", [-.11, 1.12, -.04], [.11, 1.12, -.04], .016, WD2)]
    return ("Standing suit of plate armour 1.86 m on a wooden board: close helmet, cuirass, pauldrons, arm harness with gauntlets, fauld, tassets, leg harness, sabatons",
            [layer("Steel", "steel", st, hollow=True), layer("Wood", "lumber", wood+post)])

# ================================================================ cannon
@piece("cannon")
def cannon():
    # truck-carriage gun: barrel 1.45 m, carriage 1.1 m, four wooden wheels
    IR, IR2 = "#63676d", "#7d8289"
    W1, W2 = "#8e6238", "#75502d"
    TY = .50   # trunnion height
    barrel = [lathe("tube", [0, 0, 0], [[.130, -.52], [.158, -.50], [.158, -.43], [.146, -.42], [.140, -.14], [.128, -.12], [.118, .30], [.108, .32], [.094, .74], [.116, .80], [.124, .85], [.120, .88]], IR),
              lathe("breech", [0, 0, 0], [[.035, -.60], [.090, -.575], [.130, -.52]], IR), ball("cascabel", [0, -.645, 0], .082, IR), cyl("cneck", [0, -.60, 0], .026, .05, IR),
              *[torus(f"ri{i}", [0, y, 0], r, .016, IR2) for i, (y, r) in enumerate(((-.50, .150), (-.42, .143), (-.13, .130), (.31, .110), (.855, .112)))],
              cyl("bore", [0, .72, 0], .058, .5, "#1c1d20", mode="sub", round=0)]
    gun = [grp("gun", [grp("b", barrel, rotate=[90, 0, 0])], at=[0, TY+.02, .10], rotate=[-3, 0, 0]),
           cyl("trunnion", [0, TY, .06], .050, .50, IR2, axis="x", round=.1),
           grp("touch", [cyl("vent", [0, .0, 0], .022, .03, IR2, round=.2)], at=[0, TY+.02+.158, -.34])]
    wood, iron = [], []
    for s in (1, -1):
        x0, x1 = sorted((s*.150, s*.235))
        # stepped cheeks
        wood += [bx(f"ch_a{s}", x0, x1, .20, .34, -.56, .46, W1, round=.06), bx(f"ch_b{s}", x0+.002, x1-.002, .34, .50, -.22, .44, W1, round=.06),
                 bx(f"ch_c{s}", x0, x1, .335, .42, -.40, -.20, W2, round=.06)]
        for n_, x in (("cap", s*.1925),):
            iron += [torus(f"cap{s}", [x, TY, .06], .060, .018, DK, axis="x"), bx(f"strap{s}", x-.046, x+.046, TY-.05, TY-.012, -.04, .16, DK, round=.1)]
        iron += [bx(f"pl{s}{i}", *sorted((s*.232, s*.245)), y-.035, y+.035, z-.025, z+.025, DK, round=.2) for i, (y, z) in enumerate(((.30, .34), (.28, -.10), (.28, -.44)))]
        iron += [rivet(f"bo{s}{i}", (s*.245, y, z), .026, IR2) for i, (y, z) in enumerate(((.30, .34), (.28, -.10), (.28, -.44), (.44, .36), (.44, -.14)))]
    wood += [bx("transom", -.16, .16, .24, .44, .30, .40, W2, round=.05), bx("bed", -.16, .16, .20, .27, -.54, .30, W2, round=.05),
             grp("quoin", [poly("q", [(-.52, .265), (-.22, .265), (-.22, TY-.13), (-.52, .30)][::1], -.07, .07, W1)], rotate=[0, -90, 0]),
             bx("qh", -.03, .03, .27, .31, -.60, -.50, W1, round=.2)]
    wheels, parts = [], {}
    for i, (z, r, s) in enumerate(((.27, .185, 1), (.27, .185, -1), (-.38, .150, 1), (-.38, .150, -1)), 1):
        x = .305*s
        w = [cyl("disc", [x, r, z], r, .085, W1, axis="x", round=.08), torus("tyre_in", [x+.043*s, r, z], r*.72, .006, W2, axis="x"),
             cyl("hub", [x+.045*s, r, z], r*.32, .05, W2, axis="x", round=.2),
             *[bx(f"j{k}", x+.0405*s-.003, x+.0405*s+.003, r+dy-.004, r+dy+.004, z-r*.9, z+r*.9, W2, mode="sub") for k, dy in enumerate((-r*.45, r*.45))]]
        h = [cyl("boss", [x+.072*s, r, z], r*.16, .03, IR2, axis="x", round=.3), rod("pin", [x+.085*s, r-r*.2, z], [x+.085*s, r+r*.2, z], .009, DK, round_=1),
             grp("tyre", [cyl("o", [x, r, z], r+.003, .072, DK, axis="x"), cyl("i", [x, r, z], r-.014, .2, DK, axis="x", mode="sub")]), torus("band", [x+.066*s, r, z], r*.33, .009, DK, axis="x")]
        wheels += [layer(f"Wood_wheel_{i}", "oak", w), layer(f"Iron_wheel_{i}", "iron", h)]
        parts[f"wheel_{i}"] = part([f"Wood_wheel_{i}", f"Iron_wheel_{i}"], "spin", [x, r, z], [1, 0, 0])
    iron += [cyl(f"axle{i}", [0, r, z], .030, .72, DK, axis="x") for i, (z, r) in enumerate(((.27, .185), (-.38, .150)))]
    wood += [bx(f"axbed{i}", -.245, .245, r-.050, .23, z-.065, z+.065, W2, round=.08) for i, (z, r) in enumerate(((.27, .185), (-.38, .150)))]
    return ("Cannon on a truck carriage: ringed iron barrel with open bore, stepped oak cheeks, trunnion caps, quoin, four wooden wheels with iron tyres",
            [layer("Cast_iron", "cast_iron", gun), layer("Oak", "oak", wood), layer("Iron", "iron", iron), *wheels], {"parts": parts})

@piece("cannonball")
def cannonball():
    R = .06   # a 12 cm iron shot: casting seam, the sprue ground flat on top
    b = grp("shot", [ball("b", [0, R, 0], 2*R, "#5a5d63"), torus("seam", [0, R, 0], R-.0012, .0022, "#666a71", axis="z", blend=.002)])
    return "Cannonball 12 cm: cast iron with its mould seam", [layer("Cast_iron", "cast_iron", [b])]

# ================================================================ the returned three
@piece("pin")
def pin():
    # five dressmaker's pins 5.5 cm, wire 1.3 mm (made a little thick), glass heads 7 mm, lying loosely crossed
    R = .0036
    steel, heads = [], []
    cols = ["#c23c48", "#3f8fb0", "#e2b43c", "#e8e6e0", "#3f9a6e"]
    # (head x, z), (point x, z), height of the point: each rests on its head and point or on a pin below
    lay = [((-.030, -.008), (.022, .004), .0009), ((-.020, .022), (.018, -.020), .0032), ((.008, .029), (-.008, -.024), .0042), ((.031, .006), (-.022, -.012), .0028), ((.020, .024), (-.026, .006), .0040)]
    for i, ((hx_, hz), (px, pz), py) in enumerate(lay):
        a = np.array((hx_, R, hz)); e = np.array((px, py, pz)); d = e-a; d /= np.linalg.norm(d); L = .055
        m = a+d*(L-.011); t = a+d*L
        steel += [rod(f"s{i}", a, m, .00072, "#c9ced4"), cone(f"p{i}", m, d, .00072, .011, "#c9ced4", r1=.00025)]
        heads.append(ball(f"h{i}", P(*a), 2*R, cols[i]))
    return ("Five dressmaker's pins with coloured glass heads, lying loosely crossed",
            [layer("Steel", "steel", steel), layer("Glass", "stained_glass", heads, rough=.12)], {"mount": "surface"})

def super_(a, b, t, n=3.6):
    c, s = math.cos(t), math.sin(t)
    return (a*math.copysign(abs(c)**(2/n), c), b*math.copysign(abs(s)**(2/n), s))
def around(a, b, m):
    """m points at even arc length round the rounded rectangle, with their outward normals."""
    q = [np.array(super_(a, b, t)) for t in np.linspace(0, 2*math.pi, 721)]
    L = np.concatenate([[0], np.cumsum([np.linalg.norm(y-x) for x, y in zip(q, q[1:])])])
    out = []
    for i in range(m):
        s = L[-1]*i/m; j = int(np.searchsorted(L, s, "right"))-1; j = min(j, 719)
        p = q[j]+(q[j+1]-q[j])*(s-L[j])/max(L[j+1]-L[j], 1e-9); t = q[j+1]-q[j]; t /= np.linalg.norm(t)
        out.append((p, np.array((t[1], -t[0]))))
    return out
def braid(n, a, b, y, r, amp, c, c2, m=72, turns=30):
    out = []
    ring_ = around(a, b, m*1)
    for k, col in enumerate((c, c2)):
        pts = []
        for i, (p, nv) in enumerate(ring_):
            ph = 2*math.pi*turns*i/m/ 2 + k*math.pi
            o = amp*math.cos(ph); pts.append((p[0]+nv[0]*o, y+amp*math.sin(ph), p[1]+nv[1]*o))
        out += [rod(f"{n}{k}_{i}", u, v, r, col, round_=1) for i, (u, v) in enumerate(zip(pts, pts[1:]+pts[:1]))]
    return out

def rprism(n, y0, y1, a, b, r, c, **k):
    """Upright slab with rounded corners."""
    h = y1-y0; m = (y0+y1)/2
    return grp(n, [bx("x", -a, a, y0, y1, -b+r, b-r, c), bx("z", -a+r, a-r, y0, y1, -b, b, c),
                   *[cyl(f"c{i}{j}", [i*(a-r), m, j*(b-r)], r, h, c, round=0) for i in (-1, 1) for j in (-1, 1)]], **k)

@piece("sewing_kit_basket")
def sewing_kit_basket():
    # 34 x 24 cm, body 13 cm, domed lid standing open; spools and a pincushion inside
    W, W2, D, RM = "#c49355", "#a97940", "#7d5229", "#d3a566"
    prof = [(.008, .146, .096), (.040, .161, .111), (.070, .166, .116), (.100, .161, .111), (.124, .153, .103)]
    ab = lambda y: (float(np.interp(y, [p[0] for p in prof], [p[1] for p in prof])), float(np.interp(y, [p[0] for p in prof], [p[2] for p in prof])))
    wall = grp("wall", [*[rprism(f"o{i}", y0, y1, ab((y0+y1)/2)[0]-.008, ab((y0+y1)/2)[1]-.008, .06, D) for i, (y0, y1) in enumerate(((.008, .034), (.033, .094), (.093, .124)))],
                        rprism("hole", .02, .2, .140, .090, .05, D, mode="sub")])
    body = [wall]
    M = 20   # uprights
    for i in range(M):
        pts = []
        for y in (.010, .040, .070, .100, .125):
            p, nv = around(*ab(y), M)[i]; pts.append((p[0]-nv[0]*.001, y, p[1]-nv[1]*.001))
        body += [rod(f"u{i}_{k}", u, v, .005, D, round_=1) for k, (u, v) in enumerate(zip(pts, pts[1:]))]
    for j, y in enumerate(np.linspace(.022, .112, 6)):
        pts = []
        for i, (p, nv) in enumerate(around(*ab(y), 2*M)):
            o = 0 if i % 2 else (.0072 if (i//2+j) % 2 == 0 else -.006)
            pts.append((p[0]+nv[0]*o, y, p[1]+nv[1]*o))
        body += [rod(f"w{j}_{i}", u, v, .0078, W if j % 2 else RM, round_=1) for i, (u, v) in enumerate(zip(pts, pts[1:]+pts[:1]))]
    body += braid("foot", .147, .097, .010, .0075, .0035, W2, D, m=48, turns=18)
    body += braid("rim", .154, .104, .128, .0082, .0050, RM, W2, m=64, turns=22)
    body += [ball("toggle", [0, .100, .121], [.018, .028, .012], D)]
    # lid: built closed (centre z = 0, rim at y = 0), domed, hinged at the back edge and swung open
    AX, AY, AZ = .200, .048, .150
    def dome(t, c): return [rprism("p", -.02, .06, .155-t, .105-t, .055, c), ball("d", [0, 0, 0], [2*(AX-t), 2*(AY-t), 2*(AZ-t)], c, mode="intersect"), bx("cut", -.3, .3, -.1, -t*.2, -.3, .3, c, mode="sub")]
    lid = [grp("shell", [grp("o", dome(0, W2)), grp("i", dome(.010, "#96683a"), mode="sub")])]
    top = lambda x, z: AY*math.sqrt(max(1-(x/AX)**2-(z/AZ)**2, 0))
    for k, z in enumerate((-.068, -.034, 0, .034, .068)):   # weave over the dome: strips that dip under each crossing upright
        pts = [(x, top(x, z)+(.0028 if (i+k) % 2 == 0 else -.001), z) for i, x in enumerate(np.linspace(-.142, .142, 13))]
        lid += [rod(f"ls{k}_{i}", u, v, .0058, W if k % 2 else RM, round_=1) for i, (u, v) in enumerate(zip(pts, pts[1:]))]
    for k, x in enumerate((-.119, -.071, -.024, .024, .071, .119)):
        pts = [(x, top(x, z)+.0005, z) for z in np.linspace(-.095, .095, 7)]
        lid += [rod(f"lu{k}_{i}", u, v, .0038, D, round_=1) for i, (u, v) in enumerate(zip(pts, pts[1:]))]
    lid += braid("lr", .153, .103, .003, .0075, .0045, RM, W2, m=64, turns=22)
    lid += [bent("handle", [(-.042, .046, 0), (-.030, .070, 0), (.030, .070, 0), (.042, .046, 0)], .0072, RM, f=.02)]
    hinge = [0, .136, -.108]
    lid = [grp("swing", [grp("l", lid, at=[0, .004, .106])], at=hinge, rotate=[-100, 0, 0])]
    strap = [torus(f"hg{i}", [x, .135, -.108], .010, .0038, D, axis="x") for i, x in enumerate((-.09, .09))]
    # inside
    floor = [bx("lining", -.138, .138, .012, .045, -.088, .088, "#c9b293", round=.3)]
    spool_w, thread = [], []
    for i, (x, z, c) in enumerate(((-.100, .040, "#8a5aa0"), (-.052, .048, "#3f93a8"), (-.098, -.022, "#d0584c"), (-.048, -.012, "#e0b04c"), (-.004, .046, "#5f9a55"), (-.012, -.040, "#d9708c"))):
        y0 = .044
        spool_w += [lathe(f"a{i}", [x, y0, z], [[.022, 0], [.022, .007], [.009, .011]], "#d3ac73"), lathe(f"b{i}", [x, y0, z], [[.009, .064], [.022, .068], [.022, .076]], "#d3ac73"),
                    cyl(f"m{i}", [x, y0+.038, z], .008, .068, "#d3ac73")]
        spool_w.append(cyl(f"hole{i}", [x, y0+.077, z], .006, .008, D))
        thread.append(lathe(f"t{i}", [x, y0, z], [[.016, .008], [.0205, .018], [.0205, .056], [.016, .067]], c))
    cush = grp("cushion", [ball("c", [.078, .082, 0], [.104, .082, .104], "#c2474a"), *[torus(f"s{i}", [.078, .082, 0], .047, .0028, "#8e2f36", axis=ax, mode="sub", blend=.006) for i, ax in enumerate("xz")],
                           ball("dim", [.078, .128, 0], [.03, .014, .03], "#c2474a", mode="sub", blend=.008)])
    button = [ball("top", [.078, .120, 0], [.024, .012, .024], "#6f9a5a")]
    base = [cyl("plinth", [.078, .050, 0], .030, .02, "#c9995c")]
    pins_ = []
    for i, (dx, dz) in enumerate(((-.022, .018), (.026, .012), (.008, -.028), (-.016, -.022))):
        d = np.array((dx, .045, dz)); d /= np.linalg.norm(d); a = np.array((.078, .085, 0))+d*.030; e = np.array((.078, .085, 0))+d*.062
        pins_ += [rod(f"ps{i}", a, e, .0017, "#c9ced4"), ball(f"ph{i}", P(*e), .010, ["#e8e6e0", "#3f8fb0", "#e2b43c", "#3f9a6e"][i])]
    return ("Sewing kit basket 34 cm: woven wicker with bulging walls and braided rim, domed lid standing open, spools of thread and a pincushion",
            [layer("Wicker", "wicker", body+strap+base), layer("Wicker_lid", "wicker", lid, hollow=True), layer("Cotton_lining", "cotton", floor),
             layer("Wood", "lumber", spool_w), layer("Cotton_thread", "cotton", thread), layer("Cloth_cushion", "velvet", [cush, *button]), layer("Steel", "steel", pins_)],
            {"mount": "surface", "parts": {"lid": part(["Wicker_lid"], "hinge", hinge, [1, 0, 0])}})

@piece("hut")
def hut():
    # round mud hut 6 m across, 5.4 m high: bulging wall 2.2 m, steep thatch in seven ragged layers, bound tuft
    MUD, MUD2, TH, TH2, TH3, WO, WO2 = "#bd9262", "#a67c50", "#cbaa62", "#b8964f", "#d6b872", "#77522f", "#5f4024"
    rnd = random.Random(11)
    wall = grp("wall", [lathe("o", [0, 0, 0], [[2.34, 0], [2.50, .35], [2.56, .9], [2.48, 1.55], [2.34, 2.1], [2.28, 2.45]], MUD),
                        lathe("i", [0, 0, 0], [[2.08, .12], [2.24, .4], [2.30, .9], [2.22, 1.55], [2.08, 2.1], [2.02, 2.5]], "#7b5a3a", mode="sub"),
                        bx("door", -.55, .55, .05, 1.90, 1.5, 3.2, MUD2, mode="sub", round=.12),
                        grp("win", [bx("hole", -.34, .34, .95, 1.60, 1.5, 3.2, MUD2, round=.12)], rotate=[0, 52, 0], mode="sub")])
    clay = [wall, lathe("plinth", [0, 0, 0], [[2.56, 0], [2.60, .08], [2.46, .2]], MUD2), lathe("phole", [0, 0, 0], [[2.2, -.1], [2.2, .3]], MUD2, mode="sub")]
    clay = [grp("base", [wall, grp("pl", [lathe("p", [0, 0, 0], [[2.56, 0], [2.60, .08], [2.46, .22]], MUD2), lathe("h", [0, 0, 0], [[2.2, -.1], [2.2, .3]], MUD2, mode="sub"), bx("dg", -.55, .55, .05, 1, 1.5, 3.2, MUD2, mode="sub")])])]
    # door set 25 cm back, between posts under a lintel
    door = [bx("leaf", -.50, .50, .12, 1.84, 2.17, 2.25, WO, round=.05), *[bx(f"gap{i}", x-.008, x+.008, .2, 1.8, 2.243, 2.26, WO2) for i, x in enumerate((-.25, 0, .25))],
            *[bx(f"bat{i}", -.46, .46, y, y+.10, 2.24, 2.28, WO2, round=.1) for i, y in enumerate((.38, 1.45))], ball("knob", [.34, 1.0, 2.27], .08, "#3c2a18")]
    frame = [bx("post", .50, .62, 0, 1.92, 2.22, 2.62, WO2, round=.15, mirror="x"), bx("lintel", -.72, .72, 1.84, 2.02, 2.20, 2.60, WO2, round=.15), bx("sill", -.58, .58, 0, .12, 2.15, 2.68, "#8d7152", round=.3)]
    win = grp("window", [bx("shutter", -.31, .31, .98, 1.57, 2.20, 2.28, "#4a3524", round=.05), bx("vb", -.035, .035, .95, 1.60, 2.30, 2.40, WO, round=.1), bx("hb", -.34, .34, 1.245, 1.305, 2.30, 2.40, WO, round=.1),
                         bx("side", .31, .39, .93, 1.62, 2.20, 2.55, WO2, round=.15, mirror="x"), bx("top", -.42, .42, 1.57, 1.68, 2.20, 2.56, WO2, round=.15), bx("bottom", -.45, .45, .86, .98, 2.20, 2.63, WO2, round=.15)], rotate=[0, 52, 0])
    # thatch: seven low layers, each a flaring skirt over the one below, its edge torn into notches
    L = [(1.95, 3.12), (2.42, 2.72), (2.89, 2.30), (3.36, 1.88), (3.83, 1.46), (4.28, 1.05), (4.70, .66)]
    straw = []
    for i, (y, r) in enumerate(L):
        rn = L[i+1][1] if i+1 < len(L) else .45
        yn = L[i+1][0] if i+1 < len(L) else 5.10
        prof = [[r-.05, y], [r, y+.04], [max(r-.52, .12), y+.47], [max(r-.78, .06), y+.72]]
        col = (TH, TH3)[i % 2]
        kids = [lathe("c", [0, 0, 0], prof, col)]
        if i == 0: kids.append(lathe("u", [0, 0, 0], [[2.85, 1.80], [2.3, 2.25], [1.5, 2.8]], "#8f7340", mode="sub"))
        n = int(round(2*math.pi*r/.27))
        for k in range(n):   # loose ends of the bundles hang over the edge, long and short
            a = math.radians(360*(k+rnd.uniform(-.3, .3))/n); ca, sa = math.cos(a), math.sin(a); h = rnd.choice((.06, .13, .19, .28))+rnd.uniform(-.03, .03)
            kids.append(rod(f"e{k}", [(r-.10)*ca, y+.11, (r-.10)*sa], [(r+.02+h*.35)*ca, y+.05-h, (r+.02+h*.35)*sa], rnd.uniform(.075, .12), col, round_=1))
        straw.append(grp(f"layer{i}", kids))
    tuft = [lathe("knot", [0, 0, 0], [[.26, 4.95], [.15, 5.22], [.17, 5.32]], TH2), torus("tie", [0, 5.22, 0], .165, .045, WO)]
    for k in range(11):
        a = k*360/11; lean = .30 if k % 2 else .17
        tuft.append(cone(f"tf{k}", (.07*cs(a), 5.25, .07*sn(a)), (lean*cs(a), .5, lean*sn(a)), .075, .42+.1*(k % 3), (TH, TH3)[k % 2], r1=.03))
    return ("Round mud hut 6 m: bulging clay wall, recessed plank door and window, steep thatch in ragged layers, bound tuft",
            [layer("Clay", "clay", clay, hollow=True), layer("Straw", "straw", straw+tuft, hollow=True), layer("Wood", "lumber", frame+[win]), layer("Wood_door", "lumber", door)],
            {"parts": {"door": part(["Wood_door"], "hinge", [-.50, .98, 2.21], [0, 1, 0])}})

run(__file__)
