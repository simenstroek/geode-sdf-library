"""SH33: Indian arms, statues, hardware, vehicles. Usage: python tools/designs/sh33.py [type ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L
from kr01 import spl, nspline
from sh30 import M, tags, sock, P, r4, sn, cs

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "indian/props/"+p; FUN[t] = fn; return fn
    return f

BR, BR_L, BR_D = "#a8823c", "#c29f52", "#735628"
ST, ST_L, ST_D = "#a9afb5", "#d3d8dc", "#70767d"
WD, WDL, WDD = "#7a3f24", "#96552f", "#4a2516"
TC, TC_D = "#b25a34", "#7f3a22"
RED = "#a63a2b"

def rod(n, a, b, r, c, rd=.5, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def path(n, pts, c, **k): return spl(n, [P(*p) for p in pts], c, **k)
def tor(n, at, R, r, c, rot=(0, 0, 0), sq=1.0, a0=0, a1=360, m=16):
    """Ring of radius R (x) / R*sq (y) in the xy plane, tube radius r."""
    pts = [(R*cs(a0+(a1-a0)*i/m), R*sq*sn(a0+(a1-a0)*i/m), 0, r) for i in range(m+1)]
    return grp(n, [path(n+"_s", pts, c)], at=P(*at), rotate=list(rot))
def lz(n, at, prof, c, **k):
    """Lathe turned to face +z: profile (radius, z)."""
    return grp(n, [lathe(n+"_l", [0, 0, 0], [P(*p) for p in prof], c)], at=P(*at), rotate=[90, 0, 0], **k)
def turn(n, prof, c, **k): return lathe(n, [0, 0, 0], [P(*p) for p in prof], c, **k)
def blade(n, prof, t, c, edge=.0015, axis=(0, 0)):
    """Straight double-edged blade along y, faces +-z: outline half width prof [(halfwidth, y)], diamond section with a centre ridge of half thickness t."""
    W = max(w for w, y in prof); y0, y1 = prof[0][1], prof[-1][1]; th = math.atan((t-edge)/W); H = y1-y0+.1
    kids = [turn("outline", prof, c)]
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        nx, nz = sx*math.sin(th), sz*math.cos(th)
        kids.append(box(f"plane{i}", P(-nx*.5, (y0+y1)/2, sz*t-nz*.5), [1, H, 1], c, rotate=[0, r4(math.degrees(math.atan2(nx, nz))), 0], mode="intersect"))
    return grp(n, kids, at=[axis[0], 0, axis[1]])

# ================================================================= part 1
@design("furniture/table_low_inlay")
def table_low():
    R = .30; H = .40; rl = .268; wdt = 2*rl*math.tan(math.radians(22.5))
    legs, hinge = [], []
    for i in range(8):
        a = 45*i+22.5; w = wdt-.014
        g = [box("panel", [0, H/2, 0], [w, H, .026], WD, round=.1),
             grp("arch", [box("open", [0, .10, 0], [w*.60, .24, .2], WDD), cyl("head", [-.026, .215, 0], w*.30-.0, .2, WDD, axis="z"),
                          cyl("head2", [.026, .215, 0], w*.30, .2, WDD, axis="z"), box("tip", [0, .262, 0], [.062, .062, .2], WDD, rotate=[0, 0, 45])], mode="sub"),
             box("toe", [0, 0, 0], [w*.30, .08, .2], WDD, mode="sub", rotate=[0, 0, 0]),
             box("frieze", [0, H-.04, .013], [w*.72, .036, .012], WDD, mode="sub"),
             ball("boss", [0, H-.04, .009], [.03, .03, .016], WDL),
             ball("dot", [w*.33, .33, .012], [.022, .022, .014], WDL, mirror="x")]
        legs.append(grp(f"leg{i}", [grp("p", g, at=[0, 0, rl])], rotate=[0, a, 0]))
        va = 45*i; rv = rl/cs(22.5)-.004
        x, z = rv*sn(va), rv*cs(va)
        legs.append(cyl(f"post{i}", [r4(x), H/2+.005, r4(z)], .016, H-.03, WDL, round=.2))
        for j, y in enumerate((.09, .31)):
            hinge.append(cyl(f"knuckle{i}_{j}", [r4(x*1.01), y, r4(z*1.01)], .019, .05, BR, round=.25))
        legs.append(ball(f"foot{i}", [r4(x), .014, r4(z)], [.05, .028, .05], WDD))
    TY = H
    tray = [turn("tray", [(.09, TY-.002), (R-.03, TY), (R-.006, TY+.012), (R, TY+.035), (R-.004, TY+.042)], BR),
            turn("well", [(0, TY+.022), (R-.034, TY+.024), (R-.018, TY+.05), (R, TY+.09)], BR, mode="sub"),
            ring("lip", TY+.033, TY+.05, R+.006, R-.016, BR_L, round=.6),
            ring("eng1", TY+.014, TY+.03, .225, .214, BR_D, mode="sub"), ring("eng2", TY+.014, TY+.03, .115, .104, BR_D, mode="sub")]
    inlay = [ring("band", TY+.018, TY+.027, .196, .178, "#b0683e"), cyl("boss", [0, TY+.023, 0], .034, .012, "#b0683e", round=.3), ring("ctr", TY+.018, TY+.027, .075, .062, "#b0683e")]
    for i in range(8):
        a = 45*i
        inlay.append(box(f"petal{i}", [r4(.138*sn(a)), TY+.022, r4(.138*cs(a))], [.03, .01, .064], "#b0683e", round=.5, rotate=[0, a, 0]))
        inlay.append(cyl(f"dot{i}", [r4(.245*sn(a+22.5)), TY+.022, r4(.245*cs(a+22.5))], .016, .01, "#b0683e", round=.2))
    about = "Mass: a round chased brass tray resting loose on an eight-sided folding stand. Cut: a pointed cusped arch in each of the eight carved panels, frieze slots, engraved rings on the tray. Added: corner posts with brass hinge knuckles, copper inlay rosette."
    return about, tags("table", ["tray table", "coffee table", "side table", "brass table", "folding table"], "ground",
                       {"Wood": M("teak", "carved"), "Brass_hinge": M("brass"), "Brass": M("brass", "polished", hollow=True), "Copper": M("copper")},
                       parts={"tray": {"layers": ["Brass", "Copper"], "joint": "loose"}}, setting=["home", "palace"]), \
        [L("Wood", legs, .5), L("Brass_hinge", hinge, .35, 1), L("Brass", tray, .28, 1), L("Copper", inlay, .3, 1)]

@design("containers/box_betel")
def box_betel():
    a, b, c = .245, .172, .085
    def oct_(n, g, y0, y1, col, **k):
        A_, B_ = a+g, b+g; s = (A_+B_-(c+g*.6))/math.sqrt(2)
        return grp(n, [box("sq", [0, (y0+y1)/2, 0], [2*A_, y1-y0, 2*B_], col), box("cham", [0, (y0+y1)/2, 0], [2*s, y1-y0+.01, 2*s], col, rotate=[0, 45, 0], mode="intersect")], **k)
    faces = [(0, 0, b, 2*(a-c)), (180, 0, -b, 2*(a-c)), (90, a, 0, 2*(b-c)), (-90, -a, 0, 2*(b-c))]
    for sx, sz, ang in ((1, 1, 45), (1, -1, 135), (-1, -1, 225), (-1, 1, 315)):
        faces.append((ang, sx*(a-c/2), sz*(b-c/2), c*math.sqrt(2)))
    y0, y1 = .055, .245
    body = [oct_("foot_rim", .012, .045, y0+.024, BR_L), oct_("wall", 0, y0+.02, y1-.02, BR), oct_("top_rim", .012, y1-.028, y1, BR_L)]
    for i, (ang, x, z, w) in enumerate(faces):
        g = [box("frame", [0, .147, .004], [w-.024, .118, .014], BR_L, round=.15), box("field", [0, .147, .008], [w-.046, .094, .02], BR_D, mode="sub"),
             box("gem", [0, .147, .0], [.05, .05, .012], BR_L, rotate=[0, 0, 45])]
        if w > .2: g.append(ball("rose", [.062, .147, .0], [.038, .06, .016], BR_L, mirror="x"))
        body.append(grp(f"face{i}", g, at=[r4(x), 0, r4(z)], rotate=[0, ang, 0]))
    for i, (x, z) in enumerate(((a-.04, b-.03), (-a+.04, b-.03), (a-.04, -b+.03), (-a+.04, -b+.03))):
        body.append(grp(f"foot{i}", [ball("b", [0, .024, 0], [.058, .048, .058], BR), cyl("neck", [0, .046, 0], .018, .02, BR_L)], at=[x, 0, z]))
    body.append(box("cavity", [0, .2, 0], [2*a-.07, .2, 2*b-.07], BR_D, mode="sub"))
    lid = [oct_("lip", .016, y1, y1+.03, BR_L), oct_("step", .002, y1+.028, y1+.055, BR)]
    hip = grp("hip", [oct_("h", -.004, y1+.05, y1+.108, BR), box("fb", [0, y1+.108+.0, b+.004], [1, .1, .09], BR, rotate=[45, 0, 0], mode="sub", mirror="z"),
                      box("lr", [a+.004, y1+.108, 0], [.09, .1, 1], BR, rotate=[0, 0, -45], mode="sub", mirror="x")])
    lid += [hip, oct_("crown", -.066, y1+.105, y1+.122, BR_L)]
    lid += [ball("stud", [r4(.052*i), y1+.042, b+.002], [.026, .018, .014], BR_D) for i in (-2, -1, 0, 1, 2)]
    lid += [cyl("base", [.075, y1+.127, 0], .026, .016, BR_D, round=.3, mirror="x"),
            path("handle", [(.075, y1+.125, 0, .014), (.07, y1+.165, 0, .014), (.035, y1+.188, 0, .014), (-.035, y1+.188, 0, .014), (-.07, y1+.165, 0, .014), (-.075, y1+.125, 0, .014)], BR_L),
            ball("grip", [0, y1+.19, 0], [.05, .042, .042], BR),
            cyl("hinge_top", [0, y1+.012, b+.02], .012, .07, BR_D, axis="x", round=.3),
            box("hasp", [0, y1-.028, b+.028], [.052, .075, .016], BR_L, round=.15),
            box("tip", [0, y1-.066, b+.028], [.037, .037, .016], BR_L, rotate=[0, 0, 45]),
            ball("pin", [0, y1-.05, b+.038], [.024, .024, .018], BR_D)]
    about = "Mass: an elongated eight-sided brass box on four ball feet, hollow. Cut: a framed field on every face, the inside. Added: rim mouldings, chased lozenges, a loose stepped and hipped lid with a bail handle and a hasp."
    return about, tags("box", ["betel box", "paan box", "brass box", "spice box", "jewellery box"], "surface", {"Brass": M("brass", "polished", hollow=True), "Brass_lid": M("brass", "polished", hollow=True)}, scale=2,
                       parts={"lid": {"layers": ["Brass_lid"], "joint": "hinge", "pivot": [0, y1, -b], "axis": [1, 0, 0]}}, setting=["home", "palace"]), [L("Brass", body, .35, 1), L("Brass_lid", lid, .35, 1)]

@design("hardware/padlock_brass")
def padlock():
    z = .045
    def body_(n, g, z0, z1, col, **k):
        return grp(n, [cyl("belly", [0, .13, (z0+z1)/2], .128+g, z1-z0, col, axis="z"), box("top", [0, .185, (z0+z1)/2], [.23+2*g, .13+2*g, z1-z0], col),
                       cyl("ear", [.092, .248, (z0+z1)/2], .034+g, z1-z0, col, axis="z", mirror="x")], **k)
    body = [body_("core", 0, -z, z, BR), body_("plate_f", -.018, z-.004, z+.012, BR_L), body_("plate_b", -.018, -z-.012, -z+.004, BR_L),
            body_("waist", .006, -.014, .014, BR_D),
            cyl("kh", [0, .13, z], .025, .08, "#1c130a", axis="z", mode="sub"), box("kslot", [0, .10, z], [.02, .06, .08], "#1c130a", mode="sub"),
            tor("escutcheon", (0, .132, z+.012), .038, .008, BR_L),
            ball("rivet", [.078, .235, z+.012], [.03, .03, .018], BR_D, mirror="x"),
            cyl("seat", [.066, .26, 0], .03, .03, BR_D, round=.3, mirror="x")]
    for i, (pts) in enumerate(([(.035, .05), (.075, .055), (.098, .09), (.082, .12), (.06, .11), (.065, .092)],
                               [(.082, .12), (.072, .15), (.092, .185), (.07, .205), (.05, .192), (.056, .175)],
                               [(.098, .09), (.108, .125), (.095, .15), (.072, .15)])):
        body.append(path(f"scroll{i}", [(x, y, z+.015, .0095) for x, y in pts], BR_L, mirror="x"))
    sh = [path("shackle", [(-.066, .25, 0, .024), (-.066, .34, 0, .024), (-.048, .385, 0, .024), (0, .403, 0, .024), (.048, .385, 0, .024), (.066, .34, 0, .024), (.066, .25, 0, .024)], BR)]
    kx = .185
    key = [tor("keyring", (.105, .312, 0), .056, .0095, BR_L, rot=(0, -20, -35), sq=.8),
           tor("bow", (kx, .232, 0), .034, .012, BR), ball("knop", [kx, .192, 0], [.034, .022, .03], BR_D),
           rod("stem", (kx, .20, 0), (kx, .048, 0), .0125, BR, .3), ball("collar", [kx, .155, 0], [.032, .014, .032], BR_L), ball("end", [kx, .045, 0], [.026, .03, .026], BR_D),
           box("bit", [kx+.024, .08, 0], [.044, .055, .018], BR, round=.1), box("ward", [kx+.046, .08, 0], [.022, .018, .1], BR_D, mode="sub"),
           rod("link", (.152, .292, 0), (kx, .262, 0), .0095, BR_D)]
    about = "Mass: a shield-shaped cast brass lock body with raised front and back plates. Cut: a keyhole. Added: raised scrollwork, rivets, a thick U shackle, and a ring on the shackle carrying its key."
    return about, tags("padlock", ["lock", "brass lock", "key", "lock and key", "latch"], "surface", {"Brass": M("brass", hollow=True), "Brass_shackle": M("brass"), "Brass_key": M("brass")}, scale=2,
                       parts={"shackle": {"layers": ["Brass_shackle"], "joint": "slide", "pivot": [-.066, .25, 0], "axis": [0, 1, 0]}, "key": {"layers": ["Brass_key"], "joint": "loose"}},
                       setting=["home", "temple", "shop"]), [L("Brass", body, .38, 1), L("Brass_shackle", sh, .3, 1), L("Brass_key", key, .35, 1)]

@design("decor/fan_hand_indian")
def fan():
    R = .162; cx, cy = .158, .31
    def at_d(r, a, z=0): return [r4(cx+r*cs(a)), r4(cy+r*sn(a)), z]
    ST_C, ST_CD = "#d9bc7c", "#b28f52"
    disc = [cyl("disc", [cx, cy, 0], R, .018, ST_C, axis="z")]
    disc += [lz("rim", (cx, cy, 0), [(.116, -.012), (.12, -.014), (.12, .014), (.116, .012)], ST_CD)] if False else []
    trim = [tor("ring_o", (cx, cy, s*.009), .123, .0065, "#8d6c30") for s in (1, -1)] + [tor("ring_i", (cx, cy, s*.009), .058, .0065, "#8d6c30") for s in (1, -1)]
    trim += [cyl("hub", [cx, cy, 0], .03, .032, "#c29f52", axis="z", round=.4), ball("hubb", [cx, cy, .016], [.028, .028, .016], "#8d6c30", mirror="z")]
    for i in range(36):
        a = 10*i
        disc.append(box(f"pleat{i}", at_d(.145, a, .0), [.042, .0145, .024 if i % 2 else .019], "#ecd8a4" if i % 2 else "#cfae70", rotate=[0, 0, a], round=.2))
    red, green = [], []
    for i in range(14):
        a = 360/14*i+8
        red.append(ball(f"petal{i}", at_d(.09, a, .009), [.058, .027, .012], RED, rotate=[0, 0, r4(a)]))
        red.append(ball(f"petalb{i}", at_d(.09, a, -.009), [.058, .027, .012], RED, rotate=[0, 0, r4(a)]))
        green.append(ball(f"dot{i}", at_d(.043, a+12, .010), [.015, .015, .01], "#2f6b4f", mirror=None) if False else ball(f"dot{i}", at_d(.043, a+12, .009), [.015, .015, .011], "#2f6b4f"))
        green.append(ball(f"dotb{i}", at_d(.043, a+12, -.009), [.015, .015, .011], "#2f6b4f"))
    hx = -.008
    handle = [rod("shaft", (hx, .006, 0), (hx, .455, 0), .0115, "#8a5a30", .2), ball("butt", [hx, .012, 0], [.03, .024, .03], "#8a5a30")]
    lac = [cyl("sleeve", [hx, .34, 0], .0165, .22, RED, round=.15)]
    fit = [cyl(f"band{i}", [hx, y, 0], .0195, .012, "#c29f52", round=.4) for i, y in enumerate((.232, .25, .31, .37, .43, .452))]
    fit += [turn("tip", [(.014, .455), (.018, .47), (.008, .49), (0, .505)], "#c29f52")]
    fit[-1]["at"] = [hx, 0, 0]
    fit += [rod(f"clip{i}", (hx, y, 0), (cx-R*.82, y, 0), .008, "#c29f52") for i, y in enumerate((.27, .355))]
    about = "Mass: a round pleated palm-leaf disc hung to one side of a turned handle, upright. Cut: a scalloped edge. Added: radial pleats, two painted rings, red lance petals and green dots on both faces, a red lacquer grip with brass bands and finial."
    return about, tags("fan", ["hand fan", "pankha", "punkah", "palm fan", "paddle fan"], "held", {"Straw": M("straw", "painted"), "Paint_gold": M("lumber", "painted"), "Paint_red": M("lumber", "painted"), "Paint_green": M("lumber", "painted"), "Wood": M("lumber", "polished"), "Lacquer": M("lumber", "lacquered"), "Brass": M("brass")},
                       setting=["home", "palace"]), [L("Straw", disc, .7), L("Paint_gold", trim, .45), L("Paint_red", red, .4), L("Paint_green", green, .4), L("Wood", handle, .45), L("Lacquer", lac, .3), L("Brass", fit, .35, 1)]

@design("statues/horse_terracotta")
def horse_clay():
    C = TC
    leg = lambda n, x, z: turn(n, [(.040, 0), (.043, .012), (.031, .035), (.029, .13), (.034, .19), (.052, .27), (.04, .30)], C, blend=.012)
    body = [path("barrel", [(0, .315, -.13, .082), (0, .30, -.02, .08), (0, .315, .10, .088)], C),
            ball("rump", [0, .325, -.125], [.175, .175, .17], C, blend=.02), ball("chest", [0, .32, .10], [.17, .19, .16], C, blend=.02)]
    for n, x, z in (("fl", .058, .12), ("fr", -.058, .12), ("bl", .058, -.14), ("br", -.058, -.14)):
        g = leg(n, x, z); g["at"] = [x, 0, z]; body.append(g)
        body.append(ring(n+"_cuff", .045, .06, .037, .02, C, at=[x, 0, z]))
    body += [path("neck", [(0, .33, .10, .072), (0, .43, .145, .055), (0, .535, .158, .042), (0, .60, .165, .038)], C, blend=.02),
             ball("skull", [0, .605, .178], [.11, .11, .116], C, blend=.015),
             path("face", [(0, .60, .185, .044), (0, .553, .24, .04), (0, .51, .278, .037)], C, blend=.012),
             ball("muzzle", [0, .50, .288], [.082, .074, .078], C, blend=.012),
             ball("jaw", [.022, .578, .185], [.045, .07, .075], C, blend=.012, mirror="x"),
             ball("nostril", [.028, .503, .322], [.022, .022, .018], TC_D, mode="sub", mirror="x"),
             box("mouth", [0, .475, .30], [.12, .008, .07], TC_D, mode="sub", rotate=[40, 0, 0]),
             ball("eyelid", [.043, .595, .20], [.022, .03, .034], C, mirror="x"), ball("eye", [.05, .595, .203], [.016, .018, .022], TC_D, mirror="x")]
    body.append(grp("ear", [path("e", [(.028, .635, .165, .022), (.040, .685, .160, .019), (.046, .735, .158, .010)], C), path("in", [(.033, .655, .186, .008), (.043, .70, .178, .008)], TC_D, mode="sub")], mirror="x", blend=.008))
    mane = [(.655, .150), (.625, .128), (.588, .112), (.55, .108), (.512, .104), (.474, .096), (.436, .082), (.40, .062)]
    for i, (y, z) in enumerate(mane):
        body.append(box(f"mane{i}", [0, y, z], [.022, .032, .058], C, round=.4, rotate=[38, 0, 0]))
    body.append(path("forelock", [(0, .655, .175, .017), (0, .645, .208, .012)], C))
    body.append(path("tail", [(0, .36, -.19, .03), (0, .415, -.235, .033), (0, .40, -.285, .032), (0, .32, -.29, .028), (0, .235, -.275, .022), (0, .17, -.27, .012)], C, blend=.008))
    # trappings
    body += [tor("noseband", (0, .535, .252), .036, .0085, C, rot=(-50, 0, 0)), tor("brow", (0, .605, .185), .048, .0085, C, rot=(50, 0, 0)),
             path("cheek", [(.04, .63, .178, .0085), (.047, .582, .212, .0085), (.035, .54, .25, .0085)], C, mirror="x"),
             ball("star", [0, .63, .22], [.03, .03, .022], C),
             tor("collar", (0, .415, .137), .064, .012, C, rot=(68, 0, 0)), tor("collar2", (0, .445, .146), .056, .0085, C, rot=(68, 0, 0))]
    for i, a in enumerate(range(0, 181, 30)):
        x, z = .07*cs(a), .137+.07*sn(a)
        body.append(ball(f"pend{i}", [r4(x), r4(.375-.028*sn(a)), r4(z)], [.028, .042, .026], C))
    saddle = [grp("cloth", [cyl("s", [0, .30, -.02], .098, .15, C, axis="z"), cyl("si", [0, .30, -.02], .078, .3, C, axis="z", mode="sub"), box("clip", [0, .35, -.02], [.3, .14, .15], C, mode="intersect")]),
              box("seat", [0, .392, -.02], [.12, .022, .125], C, round=.5), tor("girth", (0, .31, .035), .089, .009, C),
              grp("border", [box("edge", [.094, .288, -.02], [.014, .016, .15], C, round=.3), ball("fringe", [.092, .266, -.02], [.022, .032, .022], C, repeat=lin(1, 1, 5, 0, 0, .031))], mirror="x")]
    about = "Mass: a Bankura votive horse of fired clay, one piece: barrel body on four straight flared legs, very long upright neck, small down-pointing head, tall leaf ears. Cut: nostrils, mouth, ear hollows. Added: ridged mane, looped tail, bridle, bead collar, saddle cloth."
    return about, tags("statue", ["bankura horse", "clay horse", "terracotta horse", "votive horse", "horse figurine"], "surface", {"Terracotta": M("terracotta", hollow=True)},
                       depicts="horse", setting=["temple", "home", "village"]), [L("Terracotta", [grp("turned", body+saddle, rotate=[0, -35, 0])], .85)]

@design("statues/horse_head_wood")
def horse_head():
    W, D, Lt = "#8a4e2a", "#4f2a16", "#a8663a"
    neck = [path("neck", [(0, .14, -.035, .115), (0, .235, -.072, .088), (0, .335, -.075, .064), (0, .42, -.035, .056), (0, .45, .025, .054)], W),
            box("flank", [0, .25, -.02], [.15, .5, .5], W, mode="intersect", round=.0)]
    head = [ball("skull", [0, .44, .045], [.125, .135, .13], W, blend=.02),
            path("face", [(0, .445, .06, .055), (0, .39, .128, .040), (0, .325, .175, .035)], W, blend=.015),
            ball("cheek", [.028, .41, .065], [.07, .115, .105], W, blend=.012, mirror="x"),
            ball("muzzle", [0, .31, .182], [.09, .082, .088], W, blend=.014),
            ball("nostril_rim", [.028, .313, .21], [.034, .042, .028], W, blend=.008, mirror="x"),
            ball("nostril", [.036, .313, .222], [.018, .028, .02], D, mode="sub", mirror="x"),
            box("mouth", [0, .285, .205], [.14, .008, .075], D, mode="sub", rotate=[30, 0, 0]),
            ball("socket", [.064, .435, .09], [.036, .042, .055], W, mode="sub", blend=.008, mirror="x"),
            ball("eye", [.047, .433, .09], [.028, .030, .038], D, mirror="x"),
            path("brow", [(.045, .468, .055, .011), (.056, .465, .09, .012), (.048, .448, .122, .008)], W, mirror="x", blend=.006)]
    ears = [grp("ear", [path("e", [(.035, .48, .02, .028), (.05, .545, .012, .026), (.058, .60, .012, .009)], W), path("in", [(.042, .50, .052, .011), (.053, .555, .038, .010)], D, mode="sub")], mirror="x", blend=.008)]
    mane = []
    for i, (y, z) in enumerate(((.505, -.025), (.475, -.065), (.438, -.095), (.395, -.125), (.35, -.14), (.30, -.145), (.248, -.15), (.198, -.152))):
        mane.append(path(f"lock{i}", [(0, y+.022, z+.03, .026), (0, y, z-.022, .028), (0, y-.045, z-.035, .011)], W, blend=.0))
    mane.append(path("forelock", [(0, .515, .035, .022), (0, .50, .085, .018), (0, .465, .112, .009)], Lt))
    block = [box("block", [0, .072, -.025], [.19, .15, .27], W, round=.04), box("foot", [0, .012, -.025], [.21, .024, .29], D, round=.1),
             box("panel", [.097, .08, -.025], [.02, .072, .18], D, mode="sub", mirror="x"), box("panel_f", [0, .072, .11], [.11, .072, .02], D, mode="sub")]
    br = [tor("noseband", (0, .337, .163), .052, .0095, D, rot=(-48, 0, 0), sq=1.0),
          path("cheekstrap", [(.052, .495, .03, .0095), (.066, .42, .055, .0095), (.052, .345, .158, .0095)], D, mirror="x"),
          path("browband", [(-.062, .475, .06, .0095), (-.03, .488, .11, .0095), (0, .487, .12, .0095), (.03, .488, .11, .0095), (.062, .475, .06, .0095)], D),
          cyl("disc", [.064, .463, .048], .024, .018, "#c29f52", axis="x", round=.3, mirror="x"), ball("jewel", [0, .488, .128], [.03, .034, .022], "#c29f52"),
          cyl("ringb", [.055, .338, .162], .016, .018, "#c29f52", axis="x", round=.3, mirror="x")]
    br += [path("collar", [(-.078, .252, -.03, .013), (-.066, .228, .035, .013), (0, .205, .082, .014), (.066, .228, .035, .013), (.078, .252, -.03, .013)], D),
           path("collar_top", [(-.076, .285, -.04, .0095), (-.06, .262, .025, .0095), (0, .242, .062, .0095), (.06, .262, .025, .0095), (.076, .285, -.04, .0095)], D)]
    for i, (x, y, z) in enumerate(((0, .172, .098), (.042, .183, .078), (-.042, .183, .078), (.072, .20, .044), (-.072, .20, .044))):
        br += [ball(f"bead{i}", [x, y+.012, z], [.026, .026, .022], "#c29f52"), turn(f"tassel{i}", [(.006, y-.05), (.017, y-.045), (.012, y-.015), (.007, y+.008)], "#a63a2b")]
        br[-1]["at"] = [x, 0, z+.004]
    wood = neck+head+ears+mane+block
    tass = [s for s in br if s["name"].startswith("tassel")]
    br = [s for s in br if not s["name"].startswith("tassel")]
    about = "Mass: a carved wooden horse head and arched neck rising from a panelled block, one piece. Cut: eyes, nostrils, mouth, ear hollows, block panels. Added: carved mane locks, forelock, bridle and collar straps, brass rosettes and red tassels."
    return about, tags("statue", ["horse head", "wooden horse", "horse bust", "carving", "chess knight"], "surface", {"Wood": M("lumber", "carved", "polished"), "Wood_bridle": M("lumber", "carved"), "Cloth": M("wool")},
                       depicts="horse", setting=["home", "palace"]), [L(n, [grp("turned", q, rotate=[0, -35, 0])], r) for n, q, r in (("Wood", wood, .45), ("Wood_bridle", br, .4), ("Cloth", tass, .85))]

@design("arms/katar")
def katar():
    bars = [grp("bar", [box("b", [.062, .10, 0], [.018, .20, .026], BR, round=.2), ball("foot", [.062, .009, 0], [.028, .018, .034], BR_L), box("flare", [.064, .022, 0], [.024, .03, .03], BR_L, round=.3)], mirror="x")]
    guard = [grp("plate", [box("p", [0, .20, 0], [.146, .075, .034], BR, round=.1), cyl("cl", [.093, .242, 0], .056, .1, BR, axis="z", mode="sub", mirror="x"),
                           box("point", [0, .225, 0], [.052, .052, .034], BR, rotate=[0, 0, 45])]),
             box("lip", [0, .167, 0], [.15, .016, .042], BR_L, round=.3),
             grp("orn", [ball("boss", [0, .198, .017], [.026, .026, .018], BR_L), ball("leaf", [.03, .186, .017], [.03, .016, .012], BR_L, rotate=[0, 0, 25], mirror="x"), ball("leaf2", [0, .23, .017], [.016, .034, .012], BR_L)], mirror="z")]
    grips = []
    for i, y in enumerate((.052, .105)):
        grips += [rod(f"grip{i}", (-.062, y, 0), (.062, y, 0), .0115, WD, .1), ball(f"swell{i}", [0, y, 0], [.07, .032, .032], WD, blend=.006),
                  cyl(f"ferr{i}a", [.046, y, 0], .0165, .012, WDD, axis="x", round=.3, mirror="x"), cyl(f"ferr{i}b", [0, y, 0], .018, .01, WDD, axis="x", round=.4)]
    steel = [blade("blade", [(.048, .22), (.058, .26), (.050, .32), (.040, .38), (.028, .425), (.013, .462), (0, .495)], .015, ST_L),
             box("fuller", [0, .30, .016], [.009, .11, .014], ST_D, mode="sub", mirror="z", round=.6)]
    about = "Mass: an H-shaped punch dagger standing blade up: two side bars, two swelled cross grips, a shaped guard plate and a broad tapering blade with a diamond section and short fullers. Added: chased boss and leaves on the guard."
    return about, tags("dagger", ["katar", "punch dagger", "push dagger", "knife", "jamadhar"], "held", {"Steel": M("steel", "polished"), "Brass": M("brass"), "Wood": M("teak", "polished")},
                       setting=["palace", "battlefield"]), [L("Steel", steel, .25, 1), L("Brass", bars+guard, .35, 1), L("Wood", grips, .45)]

@design("arms/shield_dhal")
def dhal():
    R = .30; D = .085
    def zf(r): return D*(1-(r/R)**2*.85)
    def dome(n, col, off=0): return lz(n, (0, R+.008, 0), [(R*(1-i/10*1.0) if i < 10 else 0, 0) for i in range(0)] or [(R, 0), (R*.99, .001)], col)
    prof = [(r, zf(r)-.02) for r in ()]
    rs = [R, R*.93, R*.82, R*.68, R*.52, R*.36, R*.18, 0]
    # profile (radius, z): z rises to the centre
    outer = [(r, zf(r)) for r in rs]
    inner = [(r, zf(r)-.018) for r in rs]
    cy = R+.008
    plate = [lz("dome", (0, cy, 0), [(R, -.004)]+outer, ST), lz("back", (0, cy, 0), [(R+.03, -.06)]+inner[:-1]+[(0, inner[-1][1])], ST_D, mode="sub")]
    def P3(r, a, dz=0): return [r4(r*cs(a)), r4(cy+r*sn(a)), r4(zf(r)+dz)]
    def band(n, r, t, col, lift=.0): return tor(n, (0, cy, zf(r)+lift), r, t, col, m=20)
    brass = [tor("rim", (0, cy, zf(R)), R-.002, .011, BR, m=21), band("line", R*.83, .006, BR)]
    for i in range(12):
        brass.append(ball(f"rivet{i}", P3(R*.915, 30*i+90, .002), .022, BR_L))
    brass += [cyl("boss_base", [0, cy, D-.001], .068, .014, BR, axis="z", round=.3), tor("boss_ring", (0, cy, D+.006), .062, .006, BR_L),
              ball("boss", [0, cy, D+.006], [.075, .075, .05], BR_L)]
    for i in range(6):
        a = 60*i+30
        brass.append(ball(f"stud{i}", [r4(.05*cs(a)), r4(cy+.05*sn(a)), D+.008], .021, BR_L))
    for i in range(4):
        a = 45+90*i; p = P3(R*.53, a, -.002)
        nx, ny = .09*cs(a)*2, .09*sn(a)*2
        brass.append(cyl(f"seat{i}", p, .046, .016, BR, axis="z", round=.3))
        brass.append(ball(f"knob{i}", [p[0], p[1], r4(p[2]+.008)], [.062, .062, .048], BR_L))
    back = [ball("pad", [0, cy, zf(0)-.026], [.20, .20, .03], RED)]
    for s, x in enumerate((.08, -.08)):
        back.append(path(f"grip{s}", [(x, cy+.09, zf(.12)-.014, .012), (x*.8, cy+.05, zf(0)-.072, .013), (x*.8, cy-.05, zf(0)-.072, .013), (x, cy-.09, zf(.12)-.014, .012)], "#5a3320"))
    about = "Mass: a thin domed round steel dish standing upright facing +z, hollow behind. Added: brass rolled rim, twelve rivets, an engraved line ring, a studded central boss and four domed bosses; behind, a padded cushion and two leather grip loops."
    return about, tags("shield", ["dhal", "round shield", "buckler", "steel shield", "targe"], "held", {"Steel": M("steel", hollow=True), "Brass": M("brass", "polished", hollow=True), "Cloth": M("velvet"), "Leather": M("leather")},
                       setting=["palace", "battlefield"]), [L("Steel", plate, .42, 1), L("Brass", brass, .3, 1), L("Cloth", back[:1], .9), L("Leather", back[1:], .6)]

def lug(n, x, y, r, c, t, hand=1):
    """Crescent hook beside a socket: points curve up."""
    return grp(n, [cyl("o", [0, 0, 0], r, t, c, axis="z"), cyl("i", [r*.18, r*.55, 0], r*.82, .2, c, axis="z", mode="sub")], at=[x, y, 0])

@design("arms/spear_indian")
def spear():
    wood = [rod("shaft", (0, .05, 0), (0, 1.66, 0), .029, "#6a321f", .1)]
    y = 1.62
    socket = [turn("socket", [(.028, y), (.037, y+.012), (.030, y+.03), (.030, y+.15), (.042, y+.165), (.042, y+.185), (.028, y+.20), (.034, y+.25), (.03, y+.29)], ST),
              turn("butt", [(0, 0), (.014, .02), (.03, .08), (.034, .10), (.028, .115), (.028, .15), (.033, .16), (.025, .17)], ST)]
    socket += [ring(f"groove{i}", y+v, y+v+.012, .05, .027, ST_D, mode="sub") for i, v in enumerate((.055, .085, .115))]
    head = [blade("blade", [(.03, 1.89), (.07, 1.93), (.108, 2.01), (.102, 2.10), (.078, 2.21), (.048, 2.32), (.018, 2.40), (0, 2.45)], .028, ST_L)]
    lugs = [grp("lugs", [grp("lug", [cyl("o", [.1, 1.975, 0], .095, .028, ST, axis="z"), cyl("i", [.122, 2.04, 0], .084, .2, ST, axis="z", mode="sub"), box("clip", [.15, 1.98, 0], [.25, .28, .1], ST, mode="intersect")]),
                         ball("barb", [.045, 1.885, 0], [.062, .06, .03], ST_D)], mirror="x")]
    brass = [cyl(f"band{i}", [0, v, 0], .032, .022, BR, round=.3) for i, v in enumerate((.18, 1.20, 1.25, 1.595))]
    grip = [cyl(f"wrap{i}", [0, 1.0+.04*i, 0], .029, .028, "#7a2a20", round=.7) for i in range(6)]
    brass += [rod("tang", (0, .12, 0), (0, .2, 0), .027, BR)]
    about = "Mass: a long hardwood shaft with a steel butt spike, a ringed socket and a long leaf blade with a raised midrib (diamond section), two upswept crescent side lugs. Added: brass bands and a cord grip."
    return about, tags("spear", ["lance", "barchha", "pike", "polearm", "javelin"], "held", {"Wood": M("lumber", "polished"), "Steel": M("steel", "polished"), "Brass": M("brass"), "Silk": M("cotton")},
                       setting=["palace", "battlefield"]), [L("Wood", wood, .4), L("Steel", socket+head+lugs, .28, 1), L("Brass", brass, .35, 1), L("Silk", grip, .7)]

@design("arms/axe_tabar")
def tabar():
    hy = .66
    def crescent(n, sg, R, cx, half, t, neck_w, cy=hy):
        """Crescent blade: a double-bevelled disc beyond the haft, its flanks hollowed."""
        kids = [lz("disc", (sg*cx, cy, 0), [(R-.02, -t), (R, -.0018)], ST_L)]
        kids = [grp("disc", [lathe("d", [0, 0, 0], [[r4(R), -.0018], [r4(R), .0018]], ST_L)], at=[sg*cx, cy, 0], rotate=[90, 0, 0])]
        kids = [grp("disc", [lathe("d", [0, 0, 0], [[r4(R-.028), r4(-t)], [r4(R), -.0018], [r4(R), .0018], [r4(R-.028), r4(t)]], ST)], at=[sg*cx, cy, 0], rotate=[90, 0, 0])]
        return kids
    def side(n, sg, x_edge, half_h, t):
        R = half_h*1.12; cx = x_edge-R
        g = crescent(n, sg, R, cx, half_h, t, 0)
        g += [box("keep", [sg*(x_edge/2+.012), hy, 0], [x_edge-.024, half_h*2, .1], ST, mode="intersect")]
        rr = half_h*.78
        for j, s in enumerate((1, -1)):
            g.append(cyl(f"flank{j}", [sg*(.028+rr*.22), hy+s*(.03+rr*.93), 0], rr*.82, .2, ST_D, axis="z", mode="sub"))
        return grp(n, g)
    steel = [side("big", 1, .235, .175, .013), side("small", -1, .14, .105, .012)]
    steel += [turn("socket", [(.028, hy-.085), (.034, hy-.075), (.028, hy-.06), (.028, hy+.06), (.034, hy+.075), (.026, hy+.09), (.015, hy+.11)], ST),
              blade("spike", [(.012, hy+.11), (.031, hy+.15), (.020, hy+.19), (0, hy+.235)], .014, ST_L),
              rod("neck", (0, hy+.09, 0), (0, hy+.13, 0), .014, ST)]
    gold = []
    for s in (1, -1):
        z = s*.0128
        gold += [path(f"edge{s}", [(.173, hy+.085, z, .0075), (.195, hy+.042, z, .0075), (.202, hy, z, .0075), (.195, hy-.042, z, .0075), (.173, hy-.085, z, .0075)], BR_L),
                 path(f"vine{s}", [(.045, hy, z, .006), (.075, hy+.028, z, .006), (.11, hy+.012, z, .006), (.102, hy-.022, z, .006), (.08, hy-.008, z, .006)], BR_L),
                 path(f"small{s}", [(-.04, hy, z, .006), (-.063, hy+.018, z, .006), (-.078, hy-.005, z, .006)], BR_L)]
    wood = [rod("haft", (0, .03, 0), (0, hy-.05, 0), .022, "#6a321f", .1)]
    brass = [cyl(f"band{i}", [0, v, 0], .03, h, BR, round=.3) for i, (v, h) in enumerate(((.085, .025), (.20, .014), (.46, .035), (hy-.092, .022), (hy+.082, .012)))]
    brass += [turn("pommel", [(0, 0), (.022, .008), (.032, .028), (.022, .048), (.028, .06), (.022, .075)], BR_L), ball("rivet", [0, hy, .03], [.026, .026, .018], BR_L, mirror="z")]
    for i in range(7):
        wood.append(tor(f"carve{i}", (0, .24+.028*i, 0), .022, .005, "#4a2012", rot=(75, 0, 0)))
    about = "Mass: a tabar standing upright: a hardwood haft, a steel socket with a large crescent blade one side and a small crescent the other, both with bevelled edges and hollowed flanks, and a spike on top. Added: raised gold inlay scrolls, brass bands, pommel."
    return about, tags("axe", ["tabar", "battle axe", "crescent axe", "war axe", "halberd"], "held", {"Steel": M("steel", "engraved") if False else M("steel"), "Gold": M("gold"), "Wood": M("lumber", "carved", "polished"), "Brass": M("brass")},
                       setting=["palace", "battlefield"]), [L("Steel", steel, .28, 1), L("Gold", gold, .3, 1), L("Wood", wood, .45), L("Brass", brass, .35, 1)]

exec((pathlib.Path(__file__).parent/"sh33b.py").read_text()) if (pathlib.Path(__file__).parent/"sh33b.py").exists() else None

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh33/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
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
