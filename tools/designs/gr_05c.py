"""Grow sheet 5, rows 6 to 8: office and paper things, plus the recycling symbol (repair)."""
import math, pathlib, random, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
from he01 import euler as _euler
def euler(M):
    if abs(M[2, 0]) < .99999: return _euler(M)
    return [math.degrees(math.atan2(-M[1, 2], M[1, 1])), -90.0 if M[2, 0] > 0 else 90.0, 0.0]

DESK = {"mount": "surface", "setting": ["office"]}
def V(*p): return np.array(p, float)
def unit(v): v = V(*v); return v/np.linalg.norm(v)
def plate(n, pts, t, c, lift=0, soft=0, **k):
    """Flat convex plate through 3D points, t thick, its middle `lift` along the normal (which is turned upward / to +z)."""
    p = [V(*q) for q in pts]; m = sum(p)/len(p)
    nr = sum(np.cross(a-m, b-m) for a, b in zip(p, p[1:]+p[:1])); nr = unit(nr)
    if nr[1] < -1e-6 or (abs(nr[1]) <= 1e-6 and nr[2] < 0): nr = -nr; p = p[::-1]
    u = unit((p[1]-p[0])-nr*np.dot(p[1]-p[0], nr)); v = np.cross(nr, u)
    q = [(round(float(np.dot(a-m, u)), 5), round(float(np.dot(a-m, v)), 5)) for a in p]
    return poly(n, q, lift-t/2, lift+t/2, c, soft, at=P(*m), rotate=[float(a) for a in euler(np.column_stack([u, v, nr]))], **k)
def along(n, a, b, kids, **k):
    """Group whose local y runs from a to b (kids are built upright from 0)."""
    y = unit(V(*b)-V(*a)); h = V(0, 0, 1) if abs(y[2]) < .9 else V(1, 0, 0); x = unit(np.cross(y, h)); z = np.cross(x, y)
    return grp(n, kids, at=P(*a), rotate=[float(q) for q in euler(np.column_stack([x, y, z]))], **k)
def wire(n, pts, r, c, **k): return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(pts, pts[1:])) if math.dist(a, b) > 1e-5], **k)
def hexa(n, y0, y1, r, c, **k): return S("polygon", n, [0, (y0+y1)/2, 0], [2*r, y1-y0, 2*r], c, points=6, **k)

def pencil(n, a, b, r, c, tipc=None):
    L = math.dist(a, b); t = r*3.6
    return (along(n, a, b, [hexa("body", 0, L-t, r*1.04, c)]),
            along(n+"_cone", a, b, [lathe("wood", [0, 0, 0], [[r*.95, L-t-.001], [r*.34, L-t*.36]], "#e2bd8c"), lathe("lead", [0, 0, 0], [[r*.34, L-t*.36-.0004], [r*.04, L]], tipc or c),
                                   cyl("end", [0, .0004, 0], r*.6, .0018, "#d9b384", round=0)]))

@piece("pencil_case")
def pencil_case():
    # 21 cm long, 6.5 wide, 6.3 high: soft canvas pouch, sloped sides, zip open in a long lens along the top, two pencils out
    C, D, M = "#d8cfba", "#6b5b47", "#9c9a94"
    sect = [(-.033, .0), (.033, .0), (.035, .012), (.017, .060), (.007, .063), (-.007, .063), (-.017, .060), (-.035, .012)]
    body = [grp("bag", [poly("p", sect, -.103, .103, C, soft=.008)], rotate=[0, 90, 0]),
            box("ends", [0, .032, 0], [.206, .08, .080], C, round=.45, mode="intersect", blend=.006),
            box("room", [0, .028, 0], [.188, .046, .036], D, round=.6, mode="sub"),
            ball("mouth", [0, .060, 0], [.176, .044, .034], D, mode="sub"),
            grp("seams", [box("s", [.086, .03, 0], [.0016, .09, .09], C)], mode="seam", blend=.0012, mirror="x")]
    edge = [(.086*math.cos(t), .0622, .0165*math.sin(t)) for t in (2*math.pi*i/20 for i in range(21))]
    zipper = [wire("tape", edge, .0018, M), wire("tail", [(-.086, .0622, 0), (-.101, .056, 0)], .0018, M)]
    pull = [wire("tab", [(-.101, .056, 0), (-.108, .042, .006), (-.108, .030, .008)], .0024, M), torus("eye", [-.108, .026, .008], .0045, .0014, M, axis="z")]
    p1 = pencil("p1", (-.028, .0095, -.004), (.098, .122, -.008), .0042, "#e8b02c", "#555050"); p2 = pencil("p2", (-.006, .0095, .006), (.118, .104, .009), .0042, "#b84460", "#555050")
    return "Canvas pencil case, zip open, two pencils standing out", [layer("Canvas", "canvas", body), layer("Steel", "steel", zipper+pull), layer("Wood", "lumber", [p1[0], p1[1], p2[0], p2[1]], finish="painted")], DESK

@piece("colored_pencils")
def colored_pencils():
    # 10 pencils 17.5 cm long, 8 mm, in two layers, tied with twine
    cols = ["#7a3f8f", "#2f86c4", "#4fa04a", "#e8b52c", "#d24b2e", "#8e4f9e", "#3a55a8", "#2b9fc0", "#76b043", "#e8852c"]
    r = .0041; rnd = random.Random(3); body, cone = [], []
    spots = [(z*.0083, r*.92) for z in (-2, -1, 0, 1, 2)] + [(z*.0083, r*.92+.0071) for z in (-1.5, -.5, .5, 1.5)]
    for i, (z, y) in enumerate(spots):
        dx = rnd.uniform(-.006, .006); b, c = pencil(f"p{i}", (-.088+dx, y, z), (.087+dx, y, z), r, cols[i]); body.append(b); cone.append(c)
    T = "#b39a6c"; x = .018; top = r*1.9+.0071
    loop = [(x, .0004+.001, -.0195), (x, .0085, -.022), (x, top+.001, -.0125), (x, top+.001, .0125), (x, .0085, .022), (x, .0015, .0195), (x, .0015, -.0195)]
    twine = [wire("band", loop, .0014, T), wire("band2", [(q[0]+.0036, q[1], q[2]) for q in loop], .0014, T), ball("knot", [x+.0018, top+.002, 0], [.008, .006, .008], T),
             wire("bowA", [(x, top+.002, 0), (x-.012, top+.004, .012), (x-.022, top+.003, .012), (x-.018, top+.002, .003), (x, top+.002, 0)], .0012, T),
             wire("bowB", [(x, top+.002, 0), (x+.010, top+.004, -.013), (x+.022, top+.003, -.015), (x+.019, top+.002, -.004), (x, top+.002, 0)], .0012, T),
             wire("endA", [(x, top+.002, 0), (x-.006, top+.002, .016), (x-.016, top+.001, .024)], .0012, T), wire("endB", [(x, top+.002, 0), (x+.012, top+.002, .012), (x+.026, top+.0015, .018)], .0012, T)]
    return "Ten colored pencils bundled with twine", [layer("Wood", "lumber", body+cone, finish="painted"), layer("Rope", "rope", twine)], DESK

@piece("crayon_box")
def crayon_box():
    # box 9 x 11 x 3 cm, open top with the flap standing, 2 rows of 7 crayons
    K, Kd = "#bd9064", "#a67c52"
    carton = [box("carton", [0, .0475, 0], [.090, .095, .030], K, round=.03), box("room", [0, .06, 0], [.0866, .117, .0266], Kd, mode="sub"),
              cyl("dip", [0, .1215, .016], .046, .012, K, axis="z", mode="sub", round=0),
              grp("lid", [poly("flap", [(-.0433, .094), (.0433, .094), (.0433, .122), (.035, .130), (-.035, .130), (-.0433, .122)], -.0151, -.0134, K, soft=.003)]),
              box("crease", [0, .0946, -.0155], [.09, .0012, .0016], Kd, mode="sub")]
    cols = ["#c8372e", "#b92a55", "#e67a22", "#eab526", "#2e8f4e", "#2b6fa8", "#4a46a0"]; wax, wrap = [], []
    for row, (z, h) in enumerate(((.0061, .118), (-.0061, .122))):
        for i, c in enumerate(cols if row == 0 else cols[::-1]):
            x = (i-3)*.0122
            wax += [cyl(f"w{row}{i}", [x, h/2-.010, z], .0055, h-.02, c, round=0), lathe(f"t{row}{i}", [x, 0, z], [[.0055, h-.021], [.0046, h-.012], [.0015, h]], c)]
            wrap += [cyl(f"l{row}{i}", [x, (h-.026)/2+.002, z], .0059, h-.030, "#e9dcc0" if i % 2 else "#d8c9e0", round=0),
                     cyl(f"s{row}{i}", [x, h-.031, z], .00605, .0022, "#3a3430", round=0), cyl(f"r{row}{i}", [x, h-.037, z], .00605, .0022, "#3a3430", round=0)]
    return "Open crayon box with its flap up, two rows of seven crayons", [layer("Cardboard", "cardboard", carton), layer("Wax", "wax", wax), layer("Paper", "paper", wrap)], DESK

@piece("highlighter")
def highlighter():
    # 12 cm long, flat rounded barrel 2.8 x 1.8 cm, black collar, chisel tip, lying flat
    Y, K, T = "#e6e83c", "#2c2b2e", "#d6e020"
    body = [box("barrel", [.022, .009, 0], [.080, .018, .028], Y, round=.75), box("endgroove", [.052, .009, 0], [.0008, .022, .032], Y, mode="sub")]
    neck = [grp("neck", [lathe("cone", [0, 0, 0], [[.0058, 0], [.0064, .004], [.0075, .009], [.0115, .016], [.0122, .021]], K, at_=None) if False else lathe("cone", [0, 0, 0], [[.0054, 0], [.0064, .002], [.0060, .006], [.0075, .011], [.0118, .018], [.0122, .0215]], K),
                         box("flat", [0, .011, 0], [.04, .04, .018], K, round=.5, mode="intersect", blend=.002)], at=[-.038, .009, 0], rotate=[0, 0, -90]),
            cyl("lip", [-.040, .009, 0], .0058, .006, K, axis="x", round=.3)]
    tip = [poly("chisel", [(-.052, .0062), (-.038, .0058), (-.038, .0125), (-.046, .012)], -.0035, .0035, T)]
    return "Yellow highlighter with chisel tip, lying", [layer("Plastic", "plastic", body), layer("Plastic_black", "plastic", neck), layer("Felt", "felt", tip)], DESK

@piece("feather_pen")
def feather_pen():
    # quill 30 cm lying flat: curved vane with split notches, downy root, shaft into a brass nib. Built in the plan view (x along, v across = -z)
    Lx = [-.055, -.030, -.005, .030, .065, .095, .120, .140, .150]
    mid = lambda x: .022*math.sin((x+.15)/.30*math.pi)
    up_ = [.003, .016, .024, .027, .027, .025, .020, .012, .002]; dn = [.003, .012, .022, .030, .033, .030, .024, .014, .002]
    cols = ["#d9d0c2", "#c6b49c", "#ab9379", "#937a62", "#80664f", "#6e5543", "#5e4738", "#4f3b30"]
    vane = [poly(f"v{i}", [(Lx[i], mid(Lx[i])-dn[i]), (Lx[i+1]+.0006, mid(Lx[i+1])-dn[i+1]), (Lx[i+1]+.0006, mid(Lx[i+1])+up_[i+1]), (Lx[i], mid(Lx[i])+up_[i])], 0, .0032, cols[i]) for i in range(8)]
    for i, (x, s, l) in enumerate(((.030, 1, .020), (.085, 1, .016), (-.012, -1, .018), (.055, -1, .022), (.108, -1, .015))):
        e = mid(x)+(.027 if s > 0 else -.031)
        vane.append(poly(f"cut{i}", [(x+.008, e+s*.010), (x-l-.004, e-s*.023), (x-.008, e+s*.010)] if s < 0 else [(x-l-.004, e-s*.023), (x+.008, e+s*.010), (x-.008, e+s*.010)], -.01, .02, "#937a62", mode="sub"))
    for i, (x, v, a) in enumerate(((-.060, .014, 150), (-.067, .008, 163), (-.056, -.012, 214), (-.068, -.004, 195), (-.048, .019, 138), (-.045, -.015, 225))):
        vane.append(ball(f"down{i}", P(x, mid(x)+v*.85, .0017), [.030, .0075, .0032], "#ece7dd", rotate=[0, 0, a]))
    sh = [(x, mid(x), .0028) for x in (-.085, -.055, -.02, .02, .06, .10, .135)]
    shaft = [wire(f"q{i}", [a, b], r, "#c9a45e") for i, (a, b, r) in enumerate(zip(sh, sh[1:], (.0027, .0025, .0022, .0019, .0016, .0016)))]
    y0 = mid(-.085); d = unit((1, (mid(-.055)-y0)/.03, 0))
    def at(s, z=.0042): return (-.085+d[0]*s, y0+d[1]*s, z)
    nib = [along("ferrule", at(-.032), at(.004), [lathe("f", [0, 0, 0], [[.0030, 0], [.0042, .003], [.0033, .006], [.0034, .028], [.0042, .031], [.0042, .034], [.0028, .036]], "#b9954a")]),
           along("nib", at(-.062), at(-.031), [grp("n", [lathe("c", [0, 0, 0], [[.0004, 0], [.0038, .016], [.0042, .022], [.0027, .031]], "#d2b36a"), box("flat", [0, .015, 0], [.02, .05, .0055], "#d2b36a", mode="intersect"),
                                                      box("slit", [0, .004, 0], [.0009, .019, .02], "#6b5630", mode="sub")])])]
    flat = lambda n, k: [grp(n, k, rotate=[-90, 0, 0])]
    return "Quill pen lying: brown vane with splits, downy root, brass nib", [layer("Feather", "feather", flat("vane", vane)), layer("Horn", "horn", flat("shaft", shaft)), layer("Brass", "brass", flat("metal", nib))], DESK

@piece("ink_bottle")
def ink_bottle():
    # 6 cm across, 7 cm high; empty deep-blue glass with a thick base, ribbed black screw cap
    B, K = "#25306e", "#232326"
    glass = [shell("bottle", [[.026, 0], [.0300, .004], [.0305, .040], [.0285, .047], [.0200, .052], [.0180, .0555], [.0180, .062]], .0026, B, floor=.007),
             torus("bead", [0, .0535, 0], .0188, .0014, B)]
    cap = [shell("cap", [[.0215, 0], [.0218, .016], [.0208, .0185]], .0028, K, at=(0, .053, 0), floor=0) if False else cyl("cap", [0, .063, 0], .0215, .019, K, round=.12),
           cyl("under", [0, .055, 0], .0185, .012, K, mode="sub", round=0),
           box("rib", [0, .0615, 0], [.0013, .0135, .0016], K, mode="sub", repeat=rad(36, .0217))]
    return "Ink bottle: dark blue glass, screw cap with ribs", [layer("Clear_glass", "clear_glass", glass), layer("Plastic_lid", "plastic", cap)], {**DESK, "parts": {"cap": part(["Plastic_lid"], "loose")}}

@piece("hole_punch")
def hole_punch():
    # two hole punch 13 x 10 cm, 7 high: tray and deck, two ears at the back, sloping bow lever with a window, punches under its bridge
    N, D, S_ = "#335a8a", "#45474c", "#b9bcc0"
    PV = (0, .033, -.030)
    base = [box("tray", [0, .004, .002], [.134, .008, .098], D, round=.5)]
    deck = [box("deck", [0, .010, .001], [.126, .008, .090], N, round=.5), cyl("hole", [.034, .012, -.008], .0036, .02, "#111418", mirror="x", mode="sub", round=0),
            grp("ear", [grp("turn", [poly("e", [(-.045, .012), (-.010, .012), (-.022, .040), (-.038, .040)], -.061, -.053, N, soft=.001)], rotate=[0, -90, 0])], mirror="x"),
            cyl("boss", [.057, .034, -.030], .0085, .008, N, axis="x", mirror="x", round=.2)]
    bow = grp("bow", [box("plate", [0, .008, .036], [.106, .014, .090], N, round=.35), box("window", [0, .008, .043], [.060, .08, .034], N, round=.3, mode="sub"),
                      box("skirt", [.047, -.001, .006], [.012, .022, .030], N, round=.35, mirror="x", blend=.003)], at=PV, rotate=[-17, 0, 0])
    pins = [cyl("pin", [.059, PV[1], PV[2]], .0038, .012, S_, axis="x", mirror="x", round=.3), cyl("punch", [.034, .027, -.008], .0034, .034, S_, mirror="x"),
            cyl("collar", [.034, .0165, -.008], .0056, .005, S_, mirror="x", round=.2)]
    return "Two hole punch: tray, deck with two holes, hinged bow lever over two punches", [layer("Plastic", "plastic", base), layer("Steel", "steel", deck, finish="painted"),
            layer("Steel_lever", "steel", [bow], finish="painted"), layer("Stainless_steel", "stainless_steel", pins)], {**DESK, "parts": {"lever": part(["Steel_lever"], "hinge", PV, [1, 0, 0])}}

@piece("tape_dispenser")
def tape_dispenser():
    # desk dispenser 17 cm long, 8 high, 6 wide: low nose with cutter at -x, saddle for the roll, high back
    K, K2, T, S_ = "#35353a", "#222226", "#e6dfc0", "#b4b8bc"
    out = [(-.085, 0), (.080, 0), (.088, .020), (.078, .068), (.052, .072)]
    body = [poly("back", [(.005, 0), (.080, 0), (.088, .022), (.076, .068), (.050, .072), (.005, .040)], -.030, .030, K, soft=.003),
            poly("mid", [(-.050, 0), (.010, 0), (.010, .040), (-.050, .034)], -.030, .030, K, soft=.003),
            poly("nose", [(-.085, 0), (-.048, 0), (-.048, .035), (-.063, .052), (-.079, .052)], -.030, .030, K, soft=.003),
            cyl("well", [.016, .062, 0], .043, .030, K2, axis="z", mode="sub", round=0),
            cyl("saddle", [-.022, .075, 0], .040, .09, K, axis="z", mode="sub", round=0, blend=.004),
            box("plinth", [0, .016, 0], [.3, .0016, .2], K, mode="seam", blend=.0012)]
    roll = [grp("roll", [cyl("o", [0, 0, 0], .037, .022, T, axis="z", round=.15), cyl("i", [0, 0, 0], .019, .05, T, axis="z", mode="sub", round=0)], at=[.016, .062, 0]),
            ]
    core = [grp("core", [cyl("o", [0, 0, 0], .0195, .024, K2, axis="z"), cyl("i", [0, 0, 0], .012, .04, K2, axis="z", mode="sub", round=0)], at=[.016, .062, 0]),
            cyl("axle", [.016, .062, 0], .0126, .034, "#55565c", axis="z", round=.15)]
    a, b = (.006, .0978), (-.073, .0535)
    strip = [plate("strip", [(a[0], a[1], -.0095), (a[0], a[1], .0095), (b[0], b[1], .0095), (b[0], b[1], -.0095)], .0012, T)]
    cut = [box("blade", [-.0735, .0515, 0], [.008, .0035, .040], S_), box("tooth", [-.0785, .0518, -.0175], [.0045, .0045, .0018], S_, rotate=[0, 0, 45], repeat=lin(1, 1, 11, 0, 0, .0035))]
    return "Desk tape dispenser with roll, tape pulled to the toothed cutter", [layer("Plastic", "plastic", body+[core[1]]), layer("Plastic_roll", "plastic", roll+[core[0]]), layer("Plastic_tape", "plastic", strip), layer("Steel", "steel", cut)], {**DESK, "parts": {"roll": part(["Plastic_roll"], "spin", (.016, .062, 0), [0, 0, 1])}}

@piece("paper_clip_chain")
def paper_clip_chain():
    # six 33 mm gem clips linked in a ring 7 cm across, lying flat, alternate clips riding over
    S_ = "#b6babf"; r = .00075
    def arc(cx, v0, v1, d):
        c, R = (v0+v1)/2, (v1-v0)/2
        return [(cx+d*abs(R)*math.sin(math.pi*i/6), c-R*math.cos(math.pi*i/6)) for i in range(7)]
    path = [(-.0075, .0017)] + arc(.0125, .0017, -.0023, 1) + arc(-.0128, -.0023, .0038, -1) + arc(.0124, .0038, -.0040, 1) + [(-.0085, -.0040)]
    clips = []
    for k in range(6):
        a = math.radians(60*k+90); ap = .0282; y = r+(.0013 if k % 2 else 0)
        c, t = V(ap*math.cos(a), y, ap*math.sin(a)), V(-math.sin(a), 0, math.cos(a)); n = V(math.cos(a), 0, math.sin(a))
        clips.append(wire(f"clip{k}", [tuple(c+t*u+n*v) for u, v in path], r, S_))
    return "Six paper clips linked in a ring", [layer("Steel", "steel", clips, rough=.3)], DESK

@piece("binder_clip")
def binder_clip():
    # 32 mm clip: spine down, two sprung faces to rolled jaws at the top, one wire handle up, one folded back
    K, S_ = "#232326", "#c2c6ca"; w = .016; H, D = .020, .0105
    face = lambda s: plate(f"face{s}", [(-w, .0007, s*D), (w, .0007, s*D), (w, H, s*.0024), (-w, H, s*.0024)], .0011, K)
    body = [plate("spine", [(-w, .0007, -D), (w, .0007, -D), (w, .0007, D), (-w, .0007, D)], .0012, K), face(1), face(-1),
            grp("corner", [rod("c", (-w, .0009, D), (w, .0009, D), .0009, K)], mirror="z"),
            grp("rolls", [cyl("tube", [0, H+.0012, .0024], .0023, 2*w, K, axis="x", round=.1), cyl("bore", [0, H+.0012, .0024], .0011, .05, K, axis="x", mode="sub", round=0)], mirror="z")]
    shape = [(-.0125, 0), (-.0170, 0), (-.0166, .003), (-.0080, .021), (-.0094, .026), (-.0070, .0305), (-.003, .032), (.003, .032), (.0070, .0305), (.0094, .026), (.0080, .021), (.0166, .003), (.0170, 0), (.0125, 0)]
    def handle(n, z, ang): return wire(n, [(x, H+.0012+l*cs(ang), z+l*sn(ang)) for x, l in shape], .00085, S_)
    hand = [handle("up", .0024, 14), handle("back", -.0024, -118)]
    return "Binder clip: black sprung sheet with rolled jaws, two wire handles", [layer("Steel", "steel", body, finish="painted"), layer("Stainless_steel", "stainless_steel", hand)], DESK

@piece("rubber_band")
def rubber_band():
    # two bands 6.4 cm across, 4 mm wide, one lying partly on the other
    C, C2 = "#c29162", "#b58556"
    def band(n, c, **k): return grp(n, [cyl("o", [0, 0, 0], .032, .0045, c, round=.35), cyl("i", [0, 0, 0], .0299, .02, c, mode="sub", round=0)], **k)
    ang = math.degrees(math.asin(.0045/.058))
    return "Two tan rubber bands, one over the other", [layer("Rubber", "rubber", [band("a", C, at=[-.015, .00225, .006]), band("b", C2, at=[.017, .0048, -.008], rotate=[0, 0, -ang])])], DESK

@piece("push_pin")
def push_pin():
    # 23 mm: red knob (top flange, long waisted grip, domed skirt) 13.5 mm, steel point; lies on the rims of top flange and skirt
    R, S_ = "#d2342b", "#b9bdc2"
    knob = [lathe("knob", [0, 0, 0], [[.0044, -.0004], [.0052, .0004], [.0052, .0018], [.0042, .0026], [.0028, .0036], [.0031, .0062], [.0037, .0086], [.0047, .0095], [.0062, .0108], [.0067, .0120], [.0067, .0130], [.0058, .0136]], R)]
    pin = [lathe("needle", [0, 0, 0], [[.0006, .0132], [.0006, .0198], [.00008, .0234]], S_)]
    ang = math.atan((.0067-.0052)/.0116); d = (-math.cos(ang), -math.sin(ang), 0)
    base = V(.006, .0052*math.cos(ang)+.0005, 0)
    tilt = lambda n, k: [along(n, base, base+V(*d), k)]
    return "Red push pin lying on its side", [layer("Plastic", "plastic", tilt("k", knob)), layer("Steel", "steel", tilt("n", pin))], DESK

@piece("safety_pin")
def safety_pin():
    # 5 cm, lying flat: coil of two turns, two sprung arms, folded clasp that hides the point
    S_ = "#c4c8cc"; r = .00072; y = .0022
    coil = [torus("c1", [-.0205, r, 0], .0038, r, S_), torus("c2", [-.0205, r*2.6, 0], .0038, r, S_)]
    arms = [wire("fixed", [(-.0205, r*2.6, -.0038), (-.012, y, -.0046), (.019, y, -.0062)], r, S_), wire("pin", [(-.0205, r, .0038), (-.012, y, .0046), (.0168, y, .0054)], r, S_)]
    O = [(.0140, -.0078), (.0200, -.0082), (.0238, -.0056), (.0248, 0), (.0238, .0046), (.0205, .0066), (.0165, .0062)]
    hood = [wire("rim", [(x, .0022, z) for x, z in O], .0017, S_),
            grp("sheet", [poly("p", [(.0145, -.0040), (.0180, -.0050), (.0242, -.0020), (.0240, .0050), (.0205, .0080), (.0145, .0075)], -.0036, -.0008, S_, soft=.0008)], rotate=[90, 0, 0]),
            box("fold", [.0150, .0022, .0050], [.0050, .0042, .0052], S_, round=.7)]
    head = [grp("clasp", hood)]
    return "Safety pin: coil, two arms, folded clasp", [layer("Stainless_steel", "stainless_steel", coil+arms+head, rough=.25)], DESK

@piece("staples")
def staples():
    # strip of staples 45 x 12.5 x 6.5 mm: inverted U, ribbed with the joints between staples
    S_, D = "#aeb2b7", "#7d8187"
    strip = [box("top", [0, .0060, 0], [.045, .0011, .0125], S_, round=.0004), box("legs", [0, .0031, .0058], [.045, .0062, .0010], S_, mirror="z"),
             box("joint", [0, .0067, 0], [.00035, .0006, .0130], D, mode="sub", repeat=lin(30, 1, 1, .0014, 0, 0)),
             box("jointside", [0, .0028, .0064], [.00035, .0068, .0006], D, mode="sub", repeat=lin(30, 1, 1, .0014, 0, 0), mirror="z")]
    return "Strip of staples", [layer("Steel", "steel", strip, rough=.32)], DESK

@piece("letter_opener")
def letter_opener():
    # 22 cm lying: two edged blade with a centre ridge, neck collar, flat handle with a rounded end
    S_, S2 = "#c6cace", "#a9adb2"
    outline = [(-.112, 0), (-.078, -.0112), (.005, -.0095), (.005, .0095), (-.078, .0112)]
    blade = grp("blade", [grp("plan", [poly("p", outline, -.01, .001, S_)], rotate=[90, 0, 0]),
                          grp("section", [poly("s", [(-.0120, 0), (.0120, 0), (.0120, .0010), (0, .0052), (-.0120, .0010)], -.13, .02, S_)], rotate=[0, 90, 0], mode="intersect")])
    hand = grp("handle", [ball("neck", [.010, .0031, 0], [.022, .0064, .022], S2), box("waist", [.026, .0028, 0], [.024, .0052, .012], S_, round=.8),
                          grp("grip", [poly("g", [(.032, -.006), (.098, -.0095), (.098, .0095), (.032, .006)], -.0056, 0, S_, soft=.001)], rotate=[90, 0, 0]),
                          cyl("end", [.098, .0028, 0], .0095, .0056, S_, round=.4),
                          box("inlay", [.071, .0058, 0], [.052, .0016, .009], S2, round=.3, mode="sub")], blend=.0015)
    return "Steel letter opener with a ridged blade", [layer("Stainless_steel", "stainless_steel", [blade, hand], rough=.28)], DESK

@piece("paper_stack")
def paper_stack():
    # A4 sheets 21 x 29.7 cm, 4.5 cm high, in wads that sit a little askew
    rnd = random.Random(5); s = []
    for i in range(11):
        s.append(box(f"w{i}", [rnd.uniform(-.004, .004), .0021+i*.0041, rnd.uniform(-.004, .004)], [.210, .0042, .297], "#f3f2ee" if i % 2 else "#dddcd8", rotate=[0, rnd.uniform(-2, 2) if i < 10 else 1.5, 0], round=.0006))
    s.append(box("top", [.003, .0457, .002], [.210, .0016, .297], "#f8f7f3", rotate=[0, -1.2, 0]))
    return "Stack of A4 paper, sheets a little askew", [layer("Paper", "paper", s)], DESK

@piece("paper_airplane")
def paper_airplane():
    # dart 28 cm, nose to +z: V keel on the table, two wings from its top edges, folded-in corner flaps
    W, W2, W3 = "#f4f4f1", "#e2e2e0", "#ebebe8"; t = .0028
    N, B = (0, .0016, .14), (0, .0016, -.125)
    s = []
    for m, sd in ((1, "r"), (-1, "l")):
        T = (m*.008, .036, -.135)
        o, e1, e2 = V(*N), V(*T)-V(*N), V(m*.070, .046, -.135)-V(*N)
        on = lambda a, b: tuple(o+e1*a+e2*b)
        tip = on(0, 1)
        s += [plate("keel"+sd, [N, B, T], t, W2),
              plate("wing"+sd, [N, T, tip, on(0, .80)], t, W),
              plate("flap"+sd, [N, on(.46, .03), on(.10, .52)], .0016, W3, lift=.0018),
              wire("fold"+sd, [N, T], t*.55, W3), wire("edge"+sd, [N, B], t*.55, W2)]
    return "Paper dart: folded keel, two wings, corner folds", [layer("Paper", "paper", s)], {"setting": ["home"], "mount": "surface"}

@piece("paper_boat")
def paper_boat():
    # 20 cm long, 8.5 high: open folded hull with pointed ends, the tall middle peak standing inside
    W, W2, W3 = "#f4f4f1", "#e4e4e1", "#d6d6d3"; t = .0022; s = []
    T0, T1, B0, B1 = (-.102, .056, 0), (.102, .056, 0), (-.047, .0014, 0), (.047, .0014, 0)
    for m, n in ((1, "f"), (-1, "b")):
        b0, b1, mid = (B0[0], B0[1], m*.004), (B1[0], B1[1], m*.004), (0, .040, m*.032)
        s += [plate("a"+n, [T0, b0, mid], t, W2), plate("b"+n, [b0, b1, mid], t, W), plate("c"+n, [b1, T1, mid], t, W3),
              wire("g"+n, [T0, mid, T1], t*.6, W), wire("k"+n, [T0, b0, b1, T1], t*.6, W2),
              plate("peak"+n, [(-.043, .008, m*.012), (.043, .008, m*.012), (0, .087, m*.0008)], t, W if m > 0 else W2),
              wire("p"+n, [(-.043, .008, m*.012), (0, .087, 0), (.043, .008, m*.012)], t*.6, W3)]
    s.append(box("floor", [0, .0016, 0], [.094, .003, .008], W2))
    return "Folded paper boat with its middle peak", [layer("Paper", "paper", s)], {"setting": ["home"], "mount": "surface"}

@piece("origami_frog")
def origami_frog():
    # jumping frog 10 x 10 cm, head to +z: ridged shield body, folded Z legs, split toes
    G, G2, G3 = "#4ea852", "#3d8f45", "#63b862"; t = .0017; s = []
    H, F, K = (0, .019, .047), (0, .030, .014), (0, .020, -.022)
    for m, n in ((1, "r"), (-1, "l")):
        Sh, Rr = (m*.029, .014, .015), (m*.024, .011, -.027)
        s += [plate("head"+n, [H, Sh, F], t, G3 if m > 0 else G), plate("side"+n, [F, Sh, Rr], t, G), plate("back"+n, [F, Rr, K], t, G2 if m > 0 else G3),
              wire("r"+n, [H, F, K], t*.6, G3), wire("o"+n, [H, Sh, Rr, K], t*.6, G)]
        def p(x, y, z): return (m*x, y, z)
        s += [plate("arm"+n, [p(.014, .014, .022), p(.022, .014, .002), p(.042, .003, .018)], t, G2),
              plate("hand"+n, [p(.042, .003, .018), p(.030, .002, .016), p(.040, .001, .046)], t, G),
              plate("finger"+n, [p(.040, .002, .030), p(.036, .002, .016), p(.055, .0012, .034)], t, G3),
              plate("thigh"+n, [p(.006, .012, -.012), p(.014, .012, -.034), p(.052, .007, -.012)], t, G),
              plate("shin"+n, [p(.052, .007, -.012), p(.042, .006, -.008), p(.020, .0022, -.050)], t, G2),
              plate("foot"+n, [p(.020, .002, -.050), p(.030, .002, -.040), p(.050, .001, -.058)], t, G3),
              plate("toe"+n, [p(.022, .002, -.050), p(.028, .002, -.044), p(.026, .001, -.070)], t, G),
              wire("j"+n, [p(.052, .007, -.012), p(.042, .006, -.008)], t*.7, G2)]
        eye = (np.array(H)+np.array(Sh)+np.array(F))/3; nr = unit(np.cross(np.array(Sh)-np.array(H), np.array(F)-np.array(H)));  nr = nr if nr[1] > 0 else -nr
        s += [along("eye"+n, eye, eye+nr, [cyl("o", [0, .0012, 0], .0036, .0014, "#e8ecd8", round=.2), cyl("i", [0, .0022, 0], .0019, .0014, "#22301f", round=.2)])]
    return "Green origami jumping frog", [layer("Paper", "paper", s)], {"setting": ["home"], "mount": "surface"}

@piece("crumpled_paper")
def crumpled_paper():
    # paper ball 8 cm: a jittered icosphere of flat facets, so ridges and hollows are sharp
    rnd = random.Random(11); f = (1+5**.5)/2
    v = [unit(q) for q in [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]]
    tri = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    mids = {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in mids: mids[k] = len(v); v.append(unit(v[a]+v[b]+V(rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(-.25, .25))))
        return mids[k]
    faces = []
    for a, b, c in tri:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a); faces += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    R = [.040*rnd.uniform(.80, 1.14) for _ in v]; p = [v[i]*R[i] for i in range(len(v))]
    tris = []
    for n_, q in enumerate(faces):   # every third face folds once more, round a point pushed in or out: sharp ridges and hollows
        if n_ % 3: tris.append(tuple(p[i] for i in q)); continue
        m = sum(p[i] for i in q)/3; m = m*rnd.choice([.74, .80, 1.18])
        tris += [(p[q[i]], p[q[(i+1) % 3]], m) for i in range(3)]
    low = min(q[1] for t_ in tris for q in t_); c = V(0, -low, 0)
    s = [ball("core", list(c), .044, "#d6d6d3")]
    for k, t_ in enumerate(tris):
        a, b, d = (q+c for q in t_); nr = unit(np.cross(b-a, d-a))
        up_n = -1 if (nr[1] < -1e-6 or (abs(nr[1]) <= 1e-6 and nr[2] < 0)) else 1
        out = 1 if np.dot(nr*up_n, (a+b+d)/3-c) > 0 else -1
        s.append(plate(f"f{k}", [a, b, d], .006, rnd.choice(["#f6f6f3", "#eeeeeb", "#e2e2df"]), lift=-out*.0028))
    return "Crumpled ball of paper", [layer("Paper", "paper", s)], {"setting": ["home"], "mount": "surface"}

@piece("envelope_letter")
def envelope_letter():
    # C6 envelope 16 x 11.4 cm lying, back up: glued flaps and the pointed top flap with a blunt tip
    W, W2, W3 = "#f2f1ec", "#e6e5df", "#faf9f5"; a, b = .081, .057
    def tri(n, pts, y0, y1, c): return grp(n, [poly("p", [(x, -z) for x, z in pts][::1], y0, y1, c, soft=.0006)], rotate=[-90, 0, 0])
    def ccw(pts):
        q = [(x, -z) for x, z in pts]
        if sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(q, q[1:]+q[:1])) < 0: q = q[::-1]
        return q
    def flat(n, pts, y0, y1, c): return grp(n, [poly("p", ccw(pts), y0, y1, c, soft=.0004)], rotate=[-90, 0, 0])
    s = [box("body", [0, .0022, 0], [2*a, .0044, 2*b], W2, round=.4),
         flat("left", [(-a, -b), (-a, b), (-.006, .004)], .003, .0049, W), flat("right", [(a, -b), (a, b), (.006, .004)], .003, .0049, W),
         flat("bottom", [(-a, b), (a, b), (.014, .000), (-.014, .000)], .003, .0056, W),
         flat("top", [(-a, -b), (a, -b), (.009, .012), (.003, .0155), (-.003, .0155), (-.009, .012)], .003, .0068, W3)]
    return "Sealed envelope, lying with its flap up", [layer("Paper", "paper", s)], DESK

@piece("package")
def package():
    # carton 32 x 24 x 24 cm: two top flaps meeting, packing tape along the seam and down the ends
    K, T = "#d2a474", "#e6cc9c"
    body = [box("carton", [0, .12, 0], [.32, .24, .24], K, round=.04),
            box("seam", [0, .24, 0], [.34, .006, .0022], "#8f6a45", mode="sub"),
            grp("flapline", [box("l", [0, .222, 0], [.34, .0022, .26], K)], mode="seam", blend=.0018)]
    tape = [box("top", [0, .2402, 0], [.3224, .0022, .05], T), box("end", [.1602, .207, 0], [.0024, .068, .05], T, mirror="x")]
    return "Cardboard parcel, taped along the top", [layer("Cardboard", "cardboard", body, hollow=True), layer("Plastic", "plastic", tape, rough=.2)], {"setting": ["office"]}

@piece("mail_bag")
def mail_bag():
    # canvas drawstring sack 36 cm wide, 52 high: slumped wide foot, tied neck, frilled open mouth
    C, C2, R_ = "#d9ccae", "#c3b596", "#a89068"
    sack = grp("sack", [box("foot", [0, .075, 0], [.37, .15, .20], C, round=.55), ball("belly", [0, .17, 0], [.34, .34, .23], C, blend=.08),
                        ball("chest", [0, .27, 0], [.25, .26, .17], C, blend=.07), cyl("neck", [0, .405, 0], .040, .09, C, blend=.075),
                        box("floor", [0, -.05, 0], [1, .1, 1], C, mode="sub"),
                        rod("f1", (-.028, .40, .052), (-.075, .24, .125), .009, C, round_=1, mode="sub", blend=.022),
                        rod("f2", (.024, .39, .056), (.040, .27, .108), .008, C, round_=1, mode="sub", blend=.02),
                        rod("f3", (.038, .40, -.04), (.090, .23, -.118), .009, C, round_=1, mode="sub", blend=.022),
                        rod("f4", (.15, .14, .09), (.10, .02, .115), .007, C, round_=1, mode="sub", blend=.02),
                        ball("gather", [0, .392, 0], [.012, .085, .012], C2, mode="sub", blend=.012, repeat=rad(12, .047))])
    mouth = grp("mouth", [shell("cup", [[.036, .43], [.042, .46], [.066, .495], [.092, .54]], .007, C, floor=.004),
                          ball("pleat", [0, .515, 0], [.024, .11, .024], C2, mode="sub", repeat=rad(10, .092), blend=.012),
                          ball("scallop", [0, .552, 0], [.038, .034, .038], C, mode="sub", repeat=rad(10, .088))])
    ribs = [rod("pl", (.040, .405, 0), (.047, .462, 0), .006, C, round_=1, repeat=rad(11, 0))] if False else []
    cord = [torus("tie", [0, .432, 0], .043, .007, R_), torus("tie2", [0, .444, 0], .042, .006, R_),
            wire("endL", [(-.035, .435, .028), (-.075, .405, .066), (-.11, .33, .092), (-.125, .25, .112)], .006, R_),
            wire("endR", [(.035, .435, .028), (.078, .40, .064), (.112, .33, .090), (.132, .27, .108)], .006, R_),
            ball("kl", [-.125, .242, .113], [.022, .028, .022], R_), ball("kr", [.132, .262, .109], [.022, .028, .022], R_)]
    return "Canvas drawstring mail sack", [layer("Canvas", "canvas", [sack, mouth], hollow=True), layer("Rope", "rope", cord)], {"setting": ["office"]}

@piece("blackboard_eraser")
def blackboard_eraser():
    # 15 x 5.5 cm, 5 high: wooden back with rounded top edges over a thick felt pad in two layers
    W, F, F2 = "#e0b47e", "#524c48", "#68605a"
    felt = [box("pad", [0, .011, 0], [.150, .022, .054], F, round=.3), box("layer", [0, .0110, 0], [.17, .0016, .07], F2, mode="seam", blend=.0016)]
    wood = [box("back", [0, .035, 0], [.152, .027, .056], W, round=.55), box("flat", [0, .026, 0], [.152, .009, .056], W, round=.2),
            box("grip", [0, .033, .029], [.14, .006, .004], W, round=.8, mode="sub", mirror="z")]
    return "Blackboard eraser: wooden back, felt pad", [layer("Wood", "lumber", wood, finish="varnished"), layer("Felt", "felt", felt)], DESK

@piece("recycling_symbol")
def recycling_symbol():
    # 57 cm wide: three flat bands, one rounded fold each, chasing clockwise (seen from +z), clear gaps, on a pale plate
    C, C2, BG = "#54a848", "#74c862", "#f7f4e8"; R, w, rc = .225, .058, .055; h = w/2
    Vt = [V(R*cs(90-120*k), R*sn(90-120*k)) for k in range(3)]     # top, lower right, lower left: clockwise
    def pl(n, pts, z0, z1, c):
        p = [(float(a[0]), float(a[1])) for a in pts]
        if sum(u[0]*v[1]-v[0]*u[1] for u, v in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
        return poly(n, p, z0, z1, c, .002)
    def perp(u): return V(-u[1], u[0])
    one = []
    P0, K, P1 = Vt[2], Vt[0], Vt[1]; u, v = unit(K-P0), unit(P1-K); L = float(np.linalg.norm(K-P0))
    d = rc*math.tan(math.radians(60)); A, B = K-u*d, K+v*d
    cen = A-perp(u)*rc                                              # turning right, so the centre lies to the right
    a0 = math.atan2(*(A-cen)[::-1])
    arc = [(a0-math.radians(120)*i/6) for i in range(7)]
    one.append(pl("tail", [P0+u*L*.53+perp(u)*h, P0+u*L*.53-perp(u)*h, A-perp(u)*h+u*.002, A+perp(u)*h+u*.002], -.008, .012, C))
    for i, (s, e) in enumerate(zip(arc, arc[1:])):
        s2, e2 = s+.012, e-.012
        q = lambda a, r: cen+V(math.cos(a), math.sin(a))*r
        one.append(pl(f"bend{i}", [q(s2, rc+h), q(s2, rc-h), q(e2, rc-h), q(e2, rc+h)], -.008, .012, C))
    base, tip = K+v*L*.30, K+v*L*.30+v*.072
    one.append(pl("fold", [B+perp(v)*h-v*.004, B-perp(v)*h-v*.004, base-perp(v)*h, base+perp(v)*h], -.008, .019, C2))
    one.append(pl("head", [base+perp(v)*w*1.05-v*.001, base-perp(v)*w*1.05-v*.001, tip], -.008, .019, C2))
    Rp = R+.075; low = Rp*.5+.012
    arrows = [grp(f"arrow{k}", one, rotate=[0, 0, -120*k]) for k in range(3)]
    plate_ = pl("plate", [V(Rp*cs(a), Rp*sn(a)) for a in (80, 100, 200, 220, 320, 340)], -.022, -.006, BG)
    return "Recycling sign: three folded green arrows chasing clockwise on a pale plate", [layer("Plastic", "plastic", [grp("sign", [plate_, *arrows], at=[0, low, 0])])], {"setting": ["home"]}

run(__file__)
