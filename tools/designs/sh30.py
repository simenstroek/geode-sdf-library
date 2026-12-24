"""SH30: first Indian props. Usage: python tools/designs/sh30.py [type ...]  (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, almond, L
from kr01 import spl, nspline, turned

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "indian/props/"+p; FUN[t] = fn; return fn
    return f
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def sock(f, at, size, d=None): return {"for": f, "at": P(*at), "size": r4(size), **({"dir": d} if d else {})}
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def pr(pts): return [P(r, y) for r, y in pts]
def turn(n, pts, c, **k): return lathe(n, [0, 0, 0], pr(pts), c, **k)
def hoop(n, y, r, t, c, **k): return ring(n, y-t/2, y+t/2, r+t/2, r-t/2, c, round=k.pop("round", .8), **k)
def cavity(f, y0, y1, t, c, floor=None, k=16, up=.03):
    ys = [y0+(y1-y0)*i/(k-1) for i in range(k)]
    return turn("cavity", ([(0, floor)] if floor is not None else [])+[(f(y)-t, y) for y in ys]+[(f(y1)-t, y1+up)], c, mode="sub")
def at_(a, r, y): return P(r*sn(a), y, r*cs(a))

BR, BR_L, BR_D, BR_IN = "#a8823c", "#bd9a4c", "#7d5f2a", "#8d6c30"
CU, CU_L, CU_D = "#c27349", "#d28a5e", "#935033"
TIN, TIN_D = "#b9bbb8", "#94968f"
TC, TC_L, TC_D = "#a95a36", "#bc6b43", "#84432a"
ST, ST_L, ST_D = "#b4b8bc", "#cbced1", "#8c9196"
WICK = "#e8ddc0"

@design("containers/lota")
def lota():
    f = nspline([(.028, .112), (.06, .158), (.10, .186), (.14, .192), (.185, .174), (.22, .136), (.25, .098), (.275, .082), (.31, .082), (.345, .096), (.375, .118)])
    s = [turned("body", f, .028, .375, BR, k=22), turn("foot", [(.118, 0), (.124, .008), (.112, .02), (.108, .036)], BR, blend=.004),
         hoop("lip", .378, .12, .024, BR_L), hoop("lip_under", .358, .108, .011, BR_L), hoop("neck_bead", .258, f(.258)+.001, .011, BR_L),
         hoop("shoulder_line", .208, f(.208)+.001, .007, BR_D), hoop("shoulder_line2", .222, f(.222)+.001, .007, BR_D),
         ring("belly_groove", .12, .125, .25, f(.122)-.0035, BR_D, mode="sub"),
         cavity(f, .045, .375, .016, BR_IN, floor=.035, up=.05)]
    about = "Mass: one turned round-bellied brass pot with a waisted neck and flaring rolled lip on a foot ring, hollow and open. Added: lip rolls, neck bead, two shoulder lines. Cut: inside, a belly groove."
    return about, tags("water_pot", ["lota", "brass pot", "water vessel", "pot", "jug"], "surface", {"Brass": M("brass", "polished", hollow=True)}, scale=2,
                       sockets={"water": sock("water", [0, .30, 0], .13)}, setting=["home", "temple"]), [L("Brass", s, .3, 1)]

@design("kitchen/handi_copper")
def handi_copper():
    f = nspline([(0, .10), (.015, .132), (.042, .163), (.075, .175), (.105, .167), (.13, .148), (.148, .140), (.165, .143)])
    s = [turned("body", f, 0, .165, CU, k=20)]
    for i, (y, n) in enumerate(((.028, 24), (.052, 27), (.076, 28), (.100, 27))):
        R = f(y)+.0165
        s.append(grp(f"hammer{i}", [ball("dent", [0, y, 0], [.042, .032, .042], CU_L if i % 2 else CU, mode="add", repeat=rad(n, r4(R)))], rotate=[0, (i % 2)*180/n, 0], mode="sub"))
    s += [hoop("waist", .132, f(.132), .007, CU_D), cavity(f, .025, .165, .012, TIN_D, floor=.014, up=.06)]
    tin = [turn("flare", [(.142, .16), (.146, .174), (.158, .188), (.170, .197)], TIN), hoop("roll", .196, .166, .014, TIN),
           turn("mouth", [(.10, .14), (.130, .16), (.135, .176), (.155, .198), (.163, .23)], TIN_D, mode="sub")]
    about = "Mass: a wide low turned copper pot, round belly drawn in to a neck and flaring mouth, hollow. Cut: four rows of hammer dimples, the open inside. Added: a tinned flaring rim."
    return about, tags("cooking_pot", ["handi", "copper pot", "biryani pot", "curry pot", "cauldron"], "surface", {"Copper": M("copper", "polished", hollow=True), "Tin": M("tin")},
                       sockets={"stew": sock("stew", [0, .13, 0], .26)}, setting=["home", "kitchen"]), [L("Copper", s, .32, 1), L("Tin", tin, .35, 1)]

@design("containers/matka")
def matka():
    f = nspline([(.035, .07), (.06, .128), (.11, .178), (.17, .192), (.23, .170), (.275, .12), (.305, .078), (.33, .068), (.355, .078), (.37, .09)])
    pot = [turned("body", f, .035, .37, TC, k=22), hoop("lip", .37, .088, .022, TC_L), hoop("neck_band", .298, f(.298), .012, TC_L),
           ring("line1", .205, .211, .3, f(.208)-.004, TC_D, mode="sub"), ring("line2", .226, .232, .3, f(.229)-.004, TC_D, mode="sub"),
           cavity(f, .075, .37, .018, TC_D, floor=.06, up=.05)]
    paint = [ball("dot", [0, .188, 0], [.022, .022, .022], "#e6d6b4", repeat=rad(26, r4(f(.188)-.006))),
             grp("turned", [ball("dot", [0, .248, 0], [.014, .014, .014], "#e6d6b4", repeat=rad(26, r4(f(.248)-.0035)))], rotate=[0, 7, 0])]
    straw = [hoop("core", .033, .128, .05, "#b8964f", round=1),
             grp("twist", [ball("lobe", [0, 0, 0], [.05, .082, .06], "#cdb06a", rotate=[0, 0, 40])], at=[0, .034, 0], repeat=rad(22, .13)),
             box("floor", [0, -.05, 0], [.5, .1, .5], "#b8964f", mode="sub")]
    lid = [turn("cup", [(.088, .372), (.094, .385), (.075, .400), (.045, .418), (.028, .424)], TC_L), cyl("knob_neck", [0, .428, 0], .02, .016, TC), turn("knob", [(.02, .432), (.034, .44), (.032, .448), (0, .455)], TC),
           hoop("cup_rim", .381, .09, .016, TC)]
    about = "Mass: a round-bellied thrown terracotta water pot, short neck and rolled lip, hollow. Added: white slip dots and incised lines, a ring of coiled straw with bindings that it sits in, a loose inverted lid cup with a knob."
    return about, tags("water_pot", ["matka", "clay pot", "ghara", "earthen pot", "water jar"], "surface", {"Terracotta": M("terracotta", hollow=True), "Terracotta_paint": M("terracotta", "painted"), "Straw": M("straw"), "Terracotta_lid": M("terracotta")},
                       parts={"lid": {"layers": ["Terracotta_lid"], "joint": "loose"}}, sockets={"water": sock("water", [0, .29, 0], .12)}, setting=["home", "village"]), [L("Terracotta", pot, .85), L("Terracotta_paint", paint, .85), L("Straw", straw, .9), L("Terracotta_lid", lid, .85)]

# ------------------------------------------------------------------ clay lamps
def wedge(n, a, tip, beta, under, c, z0=0, **k):
    """Pointed spout toward angle a: two planes meeting at `tip` from the axis with half angle beta, clipped by the turned profile `under`."""
    d = tip*sn(beta); phi = 90-beta; B = 1.2
    side = lambda m, q: box(m, at_(q, d-B/2, 0), [B, B, B], c, rotate=[0, q, 0], mode="intersect", round=.0)
    return grp(n, [box("half", [0, 0, (tip+z0)/2], [1, 1, tip-z0], c), side("l", phi), side("r", -phi), turn("under", under, c, mode="intersect")], rotate=[0, a, 0], **k)
def lamp_clay(angles, R, H, spout, c, c2, cd):
    """Shallow thrown bowl of rim radius R and height H, a pinched spout at each angle."""
    foot = [(R*.52, 0), (R*.55, H*.12), (R*.50, H*.15), (R*.70, H*.32), (R*.86, H*.52), (R*.96, H*.75), (R, H)]
    beta = 34 if len(angles) == 1 else 29
    s = [turn("bowl", foot, c)]
    for i, a in enumerate(angles):
        s.append(wedge(f"spout{i}", a, spout, beta, [(R*.55, H*.22), (R*.88, H*.55), (spout*1.04, H)], c, z0=R*.55, blend=R*(.10 if len(angles) == 1 else .06)))
    s.append(turn("hollow", [(0, H*.34), (R*.45, H*.37), (R*.70, H*.56), (R*.81, H*.80), (R*.83, H*1.0), (R*.84, H*1.3)], cd, mode="sub"))
    t = R*.13
    for i, a in enumerate(angles):
        s.append(wedge(f"channel{i}", a, spout-t/sn(beta), beta, [(R*.45, H*.45), (R*.70, H*.60), (spout, H*.90), (spout*1.1, H*1.3)], cd, z0=R*.55, mode="sub", blend=R*.04))
    return s
def wick(angles, R, H, spout):
    out, socks = [], []
    for i, a in enumerate(angles):
        p0, p1 = ((R*.20 if len(angles) == 1 else R*.64), H*.40), (spout*.90, H*1.02)
        out.append({"name": f"wick{i}", "brush": "cylinder", "from": at_(a, *p0), "to": at_(a, *p1), "radius": r4(R*.05), "color": WICK, "round": .5, "blend": 0})
        out.append(ball(f"char{i}", at_(a, *p1), R*.105, "#3a3026"))
        socks.append(at_(a, p1[0], p1[1]+R*.03))
    return out, socks

@design("lighting/diya")
def diya():
    R, H, sp = .14, .115, .208
    s = lamp_clay([0], R, H, sp, TC, TC_L, TC_D)
    s += [hoop("rim_bead", H*.73, R*.955, .009, TC_L), ball("notch", [0, H*.60, 0], [.013, .013, .016], TC_D, mode="sub", repeat=rad(34, r4(R*.915)))]
    w, so = wick([0], R, H, sp)
    about = "Mass: a small thrown terracotta saucer lamp with a foot, one side pinched into a pointed spout. Cut: the oil well and wick channel, a row of stamped notches. Added: a bead line, a cotton wick lying up to the spout tip."
    return about, tags("oil_lamp", ["diya", "clay lamp", "diwali lamp", "deepam", "candle"], "surface", {"Terracotta": M("terracotta"), "Cotton": M("cotton")}, scale=3,
                       sockets={"flame": sock("fire", so[0], .03), "oil": sock("oil", [0, H*.66, 0], R*1.4)}, setting=["home", "temple", "festival"]), [L("Terracotta", s, .85), L("Cotton", w, .9)]

@design("lighting/diya_five")
def diya_five():
    R, H, sp = .15, .132, .212
    A = [0, 72, 144, 216, 288]
    s = lamp_clay(A, R, H, sp, TC, TC_L, TC_D)
    s += [hoop("rim_bead", H*.60, R*.89, .011, TC_L), ball("notch", [0, H*.42, 0], [.014, .014, .02], TC_D, mode="sub", repeat=rad(30, r4(R*.79))),
          cyl("boss", [0, H*.38, 0], .035, H*.16, TC_L, round=.5)]
    w, so = wick(A, R, H, sp)
    about = "Mass: a thrown terracotta saucer lamp with a foot, pinched into five pointed spouts. Cut: the oil well and five wick channels, stamped notches. Added: a bead line, a centre boss, five cotton wicks."
    socks = {f"flame_{i+1}": sock("fire", p, .03) for i, p in enumerate(so)}; socks["oil"] = sock("oil", [0, H*.66, 0], R*1.4)
    return about, tags("oil_lamp", ["five wick lamp", "panch diya", "clay lamp", "diwali lamp", "aarti lamp"], "surface", {"Terracotta": M("terracotta"), "Cotton": M("cotton")}, scale=2,
                       sockets=socks, setting=["home", "temple", "festival"]), [L("Terracotta", s, .85), L("Cotton", w, .9)]

# ------------------------------------------------------------------ brass lamps
def dish(y, R, sp, c, n=5, a0=0):
    """Brass oil dish with n pointed spouts, its rim at y + .045."""
    A = [a0+360*i/n for i in range(n)]
    s = [turn("dish", [(R*.24, y-.035), (R*.55, y-.022), (R*.82, y-.002), (R*.96, y+.022), (R, y+.045)], c)]
    beta = 30
    for i, a in enumerate(A):
        s.append(wedge(f"spout{i}", a, sp, beta, [(R*.45, y-.02), (R*.90, y+.022), (sp*1.05, y+.045)], c, blend=.012))
    s += [turn("well", [(0, y+.006), (R*.55, y+.01), (R*.78, y+.026), (R*.84, y+.05), (R*.85, y+.08)], BR_IN, mode="sub")]
    for i, a in enumerate(A):
        s.append(wedge(f"channel{i}", a, sp-.026, beta, [(R*.5, y+.018), (R*.85, y+.026), (sp, y+.038), (sp*1.1, y+.08)], BR_IN, mode="sub", blend=.006))
    s += [hoop("lip", y+.043, R*.55, .0, BR_L)] if False else []
    wk, so = [], []
    for i, a in enumerate(A):
        wk.append({"name": f"wick{i}", "brush": "cylinder", "from": at_(a, R*.66, y+.016), "to": at_(a, sp*.90, y+.048), "radius": .0075, "color": WICK, "round": .5, "blend": 0})
        so.append(at_(a, sp*.90, y+.054))
    return s, wk, so

@design("lighting/lamp_samai")
def lamp_samai():
    s = [turn("foot", [(.128, 0), (.134, .012), (.13, .024), (.105, .034), (.098, .048), (.07, .064), (.042, .085), (.028, .11), (.022, .13)], BR),
         hoop("foot_bead", .014, .132, .018, BR_L), hoop("foot_step", .046, .098, .013, BR_L), hoop("foot_step2", .082, .044, .013, BR_L),
         turn("stem", [(.024, .12), (.018, .16), (.017, .22), (.026, .255), (.034, .27), (.024, .29), (.018, .31), (.02, .34), (.03, .355), (.02, .37), (.018, .40), (.026, .43)], BR)]
    for i, (y, r) in enumerate(((.135, .034), (.155, .026), (.238, .028), (.30, .03), (.385, .027))):
        s.append(hoop(f"collar{i}", y, r*.75, r*.55, BR_L))
    d, wk, so = dish(.45, .128, .19, BR)
    s += d
    s += [turn("finial", [(.028, .45), (.02, .47), (.017, .49), (.03, .502), (.018, .515), (.014, .535), (.034, .558), (.038, .576), (.024, .602), (.008, .628), (.014, .642), (.011, .655), (0, .685)], BR),
          hoop("finial_bead", .522, .016, .012, BR_L)]
    about = "Mass: a turned brass pillar lamp: a wide stepped foot, a baluster stem with collars, a shallow dish with five pinched wick spouts and a tall pointed finial. Added: five cotton wicks. Cut: the oil well and spout grooves."
    socks = {f"flame_{i+1}": sock("fire", p, .02) for i, p in enumerate(so)}; socks["oil"] = sock("oil", [0, .482, 0], .2)
    return about, tags("oil_lamp", ["samai", "brass lamp", "deepa stambha", "nilavilakku", "temple lamp"], "ground", {"Brass": M("brass", "polished"), "Cotton": M("cotton")},
                       sockets=socks, setting=["temple", "home", "shrine"]), [L("Brass", s, .3, 1), L("Cotton", wk, .9)]

@design("lighting/lamp_peacock")
def lamp_peacock():
    s = [turn("foot", [(.082, 0), (.086, .008), (.082, .017), (.066, .022), (.06, .032), (.034, .046), (.022, .062), (.02, .072)], BR),
         hoop("foot_bead", .01, .084, .012, BR_L), hoop("foot_step", .03, .06, .009, BR_L), hoop("knop", .068, .02, .018, BR_L)]
    d, wk, so = dish(.105, .105, .162, BR)
    s += d
    s += [turn("column", [(.04, .10), (.022, .13), (.018, .148), (.028, .158), (.016, .17), (.02, .185)], BR), hoop("knop2", .157, .02, .017, BR_L)]
    y0 = .215
    body = grp("peacock", [ball("belly", [.012, y0, 0], [.11, .072, .062], BR, rotate=[0, 0, 22]),
        spl("neck", [P(.035, y0+.008, 0, .029), P(.064, y0+.04, 0, .018), P(.058, y0+.075, 0, .0125), P(.048, y0+.102, 0, .012), P(.062, y0+.122, 0, .014)], BR, blend=.012),
        ball("head", [.066, y0+.124, 0], [.04, .033, .03], BR, blend=.006),
        {"name": "beak", "brush": "cylinder", "from": P(.078, y0+.124, 0), "to": P(.112, y0+.108, 0), "radius": .0085, "color": BR_L, "round": .7, "blend": .003},
        ball("eye", [.070, y0+.129, .0145], [.011, .011, .009], BR_D, mirror="z"),
        cyl("leg", [.0, y0-.038, 0], .014, .044, BR)])
    crest = [{"name": f"crest{i}", "brush": "cylinder", "from": P(.063, y0+.135, 0), "to": P(.063+.037*sn(a), y0+.135+.037*cs(a), 0), "radius": .0045, "color": BR, "round": .5, "blend": 0} for i, a in enumerate((-35, 0, 35))]
    crest += [ball(f"bead{i}", [.063+.039*sn(a), y0+.135+.039*cs(a), 0], .0135, BR_L) for i, a in enumerate((-35, 0, 35))]
    wing = grp("wing", [almond("o", [0, 0, 0], .046, .026, .016, BR_L), box("f1", [-.016, -.001, .008], [.05, .005, .008], BR_D, mode="sub"), box("f2", [-.012, .012, .008], [.04, .005, .008], BR_D, mode="sub", rotate=[0, 0, -12]),
                        box("f3", [-.012, -.013, .008], [.04, .005, .008], BR_D, mode="sub", rotate=[0, 0, 12])], at=[.008, y0-.002, .029], rotate=[0, 0, 16])
    wing2 = {**wing, "name": "wing2", "at": [.008, r4(y0-.002), -.029]}
    cx, cy = -.022, y0+.012
    fan = [cyl("disc", [cx, cy+.0, 0], .098, .018, BR, axis="z")]
    for i, a in enumerate((-92, -72, -52, -32, -12, 8)):
        fan.append(cyl(f"scallop{i}", [cx+.096*sn(a), cy+.096*cs(a), 0], .019, .018, BR, axis="z", round=.2))
    fan.append(box("keep", [cx-.075, cy+.075, 0], [.19, .19, .1], BR, mode="intersect", rotate=[0, 0, 8]))
    for i, a in enumerate((-82, -62, -42, -22, -2)):
        fan.append({"name": f"rib{i}", "brush": "cylinder", "from": P(cx+.03*sn(a), cy+.03*cs(a), 0), "to": P(cx+.12*sn(a), cy+.12*cs(a), 0), "radius": .0045, "color": BR_D, "round": .3, "blend": 0, "mode": "sub"} if False else
                   box(f"rib{i}", [cx+.072*sn(a), cy+.072*cs(a), .009], [.0065, .09, .008], BR_D, mode="sub", rotate=[0, 0, -a], mirror="z"))
    eyes = []
    for i, a in enumerate((-92, -72, -52, -32, -12, 8)):
        eyes.append(cyl(f"ey{i}", [cx+.09*sn(a), cy+.09*cs(a), 0], .0125, .03, BR_L, axis="z", round=.5))
        eyes.append(cyl(f"eyc{i}", [cx+.09*sn(a), cy+.09*cs(a), .016], .0055, .01, BR_D, axis="z", round=.5, mirror="z") if False else ball(f"eyc{i}", [cx+.09*sn(a), cy+.09*cs(a), .0155], [.011, .011, .007], BR_D, mirror="z"))
    inner = [hoop_z for hoop_z in []]
    tail = grp("tail", fan+eyes)
    s += [body, *crest, wing, wing2, tail]
    about = "Mass: a turned brass foot and column carrying a five-spouted oil dish, with a cast peacock on a knop above it in profile: full body, S neck, head with beak and three-bead crest, ridged wings, and an upright scalloped tail fan with cut feather ribs and eye bosses."
    socks = {f"flame_{i+1}": sock("fire", p, .018) for i, p in enumerate(so)}; socks["oil"] = sock("oil", [0, .137, 0], .16)
    return about, tags("oil_lamp", ["peacock lamp", "brass lamp", "mayur diya", "temple lamp", "peacock diya"], "surface", {"Brass": M("brass", "polished"), "Cotton": M("cotton")},
                       sockets=socks, depicts="peacock", setting=["temple", "home", "shrine"]), [L("Brass", s, .3, 1), L("Cotton", wk, .9)]

# ------------------------------------------------------------------ tiffin
@design("tableware/tiffin")
def tiffin():
    R, h = .078, .074
    def tin(n, y):
        return [cyl(n, [0, y+h/2, 0], R, h-.002, ST, round=.08), hoop(n+"_rim", y+h-.006, R+.001, .0095, ST_L), ring(n+"_gap", y+h-.0015, y+h+.002, .12, R-.005, ST_D, mode="sub")]
    base = [turn("foot", [(.07, 0), (.076, .006), (.076, .012)], ST_D)]+tin("tin1", .006)+tin("tin2", .08)
    top = tin("tin3", .154)+[turn("lid", [(R+.001, .226), (R+.001, .234), (.07, .241), (.045, .245), (0, .246)], ST_L), hoop("lid_ring", .244, .052, .007, ST), hoop("lid_ring2", .246, .025, .006, ST)]
    x = R+.011
    handle = [grp("side", [box("strip", [x, .137, 0], [.009, .238, .022], ST_D, round=.25), box("hook", [x-.008, .022, 0], [.022, .012, .026], ST_D, round=.3),
                          box("lug1", [x-.008, .077, 0], [.018, .012, .032], ST, round=.3), box("lug2", [x-.008, .151, 0], [.018, .012, .032], ST, round=.3), box("lug3", [x-.008, .226, 0], [.018, .012, .032], ST, round=.3),
                          box("shoulder", [x-.014, .254, 0], [.037, .009, .022], ST_D, round=.25), box("post", [.058, .278, 0], [.009, .055, .022], ST_D, round=.25)], mirror="x"),
              box("bar", [0, .302, 0], [.125, .011, .024], ST_D, round=.4), cyl("grip", [0, .302, 0], .0125, .078, ST_L, axis="x", round=.3),
              cyl("latch", [0, .2515, 0], .009, .0, ST) if False else box("latch_bar", [0, .254, 0], [.125, .008, .014], ST_D, round=.3)]
    about = "Mass: three turned steel tins stacked, each with a rolled rim, a flat domed lid with rings. Added: the carrying clamp: two side strips through lugs on every tin, hooked under the bottom one, turning in to a grip over the lid. The top tin and the clamp are loose."
    return about, tags("lunch_box", ["tiffin", "tiffin carrier", "dabba", "food container", "lunch tin"], "surface", {"Steel": M("stainless_steel", "polished", hollow=True), "Steel_top": M("stainless_steel", "polished", hollow=True), "Steel_clamp": M("stainless_steel")},
                       parts={"top": {"layers": ["Steel_top"], "joint": "loose"}, "clamp": {"layers": ["Steel_clamp"], "joint": "loose"}}, setting=["home", "kitchen", "office"]), [L("Steel", base, .28, 1), L("Steel_top", top, .28, 1), L("Steel_clamp", handle, .35, 1)]

# ------------------------------------------------------------------ spice box
@design("kitchen/spice_box")
def spice_box():
    R = .22
    s = [turn("tray", [(R-.006, 0), (R, .012), (R, .126)], BR), turn("inside", [(R-.018, .016), (R-.013, .03), (R-.012, .15)], BR_IN, mode="sub"),
         hoop("rim", .126, R-.006, .018, BR_L), hoop("seat", .10, R, .008, BR_L), hoop("base_band", .012, R-.002, .012, BR_D)]
    pos = [(0, 0)]+[(.138, 60*i+30) for i in range(6)]
    r = .064
    cups = []
    for i, (d, a) in enumerate(pos):
        x, z = d*sn(a), d*cs(a)
        cups.append(grp(f"cup{i}", [cyl("wall", [0, .060, 0], r, .092, BR_L, round=.08), cyl("bore", [0, .10, 0], r-.008, .14, BR_IN, mode="sub"), hoop("lip", .106, r-.002, .009, BR_L)], at=P(x, 0, z)))
    cols = [("turmeric", "#dd9a12"), ("chili", "#a92d17"), ("coriander", "#b79e62"), ("cardamom", "#7d9145"), ("cumin", "#6e4a28"), ("mustard", "#35292a"), ("masala", "#9a5124")]
    layers, tg = [], {"Brass": M("brass", hollow=True)}
    rnd = random.Random(5)
    for i, ((d, a), (nm, c)) in enumerate(zip([pos[0]]+pos[1:], cols)):
        x, z = d*sn(a), d*cs(a)
        heap = [turn("heap", [(r-.006, .045), (r-.006, .090), (r*.68, .104), (r*.36, .114), (0, .119)], c)]
        big = nm in ("cardamom", "coriander", "chili", "mustard")
        if nm != "turmeric" and nm != "masala":
            n1 = 6 if big else 7
            for j, (rr, yy, n) in enumerate(((r*.66, .104, n1), (r*.30, .113, 3))):
                for k in range(n):
                    b = 360*k/n+rnd.uniform(-14, 14)+j*20
                    heap.append(ball(f"g{j}_{k}", [rr*sn(b)*rnd.uniform(.85, 1.1), yy+rnd.uniform(-.001, .003), rr*cs(b)*rnd.uniform(.85, 1.1)], [.017, .012, .017] if big else [.013, .01, .013], c))
        layers.append(L("Food_"+nm, [grp("heap", heap, at=P(x, 0, z))], .95)); tg["Food_"+nm] = M("food")
    about = "Mass: a round open brass tin with thick rolled rim. Added: seven little brass bowls, one in the middle and six round it, each heaped with its own spice in its own colour, the whole spices grainy."
    return about, tags("spice_box", ["masala dabba", "spice tin", "masala box", "spices", "spice container"], "surface", tg, scale=2, setting=["kitchen", "home", "market"]), [L("Brass", s+cups, .34, 1)]+layers

# ------------------------------------------------------------------ thali
@design("tableware/thali")
def thali():
    s = [turn("plate", [(.150, 0), (.158, .006), (.170, .028), (.175, .032)], BR), turn("well", [(0, .010), (.145, .0105), (.157, .016), (.168, .05)], BR_L, mode="sub"),
         hoop("rim", .031, .171, .010, BR_L), hoop("chase", .010, .136, .004, BR_D)]
    bowls = []
    def katori(i, a, d, r, h):
        f = nspline([(0, r*.66), (h*.25, r*.88), (h*.6, r*.97), (h, r)])
        return grp(f"bowl{i}", [turned("o", f, 0, h, BR, k=10), hoop("lip", h, r-.002, .007, BR_L), cavity(f, .009, h, .0065, BR_IN, floor=.007, k=8)], at=P(d*sn(a), .0095, d*cs(a)))
    for i, (a, d, r, h) in enumerate(((180, .098, .058, .072), (120, .104, .048, .052), (240, .104, .048, .052), (68, .11, .036, .036), (292, .11, .036, .036))):
        bowls.append(katori(i, a, d, r, h))
    about = "Mass: a wide turned brass platter with a raised rolled rim and a chased ring. Added: five empty bowls (katori) of three sizes round the back half, loose."
    return about, tags("thali", ["thali plate", "platter", "dinner plate", "brass tray", "katori set"], "surface", {"Brass": M("brass", "polished", hollow=True), "Brass_bowls": M("brass", "polished", hollow=True)},
                       parts={"bowls": {"layers": ["Brass_bowls"], "joint": "loose"}}, setting=["home", "kitchen", "temple"]), [L("Brass", s, .3, 1), L("Brass_bowls", bowls, .3, 1)]

exec((pathlib.Path(__file__).parent/"sh30b.py").read_text()) if (pathlib.Path(__file__).parent/"sh30b.py").exists() else None

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh30/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in sys.argv[1:] or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t], end=" ")
    mine.write_text(json.dumps(nums))
