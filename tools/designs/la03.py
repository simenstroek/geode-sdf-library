"""LA03 Latin American: guitar, chullo, bells, quena, bombo, molinillo, copper pot, comal, jug, tortilla press, molcajete, mate, baskets, lantern, sconce, mirror, lasso, spurs, sombrero.
Usage: python tools/designs/la03.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import spl, R, rot, euler
from la01 import curve, prof, band, painted, around, bar, strokes
from la02 import tags, mat, rod, cord, strip, tassel

RED, DRED, CREAM, MUSTARD, TEAL, INK = "#a63a2b", "#6f241e", "#e2d6b8", "#c29034", "#2f8380", "#2b2320"
COPPER, COPPER_D, IRON, ROPE = "#b86f42", "#8a4c2c", "#55524f", "#c4a26a"

def torus(n, at, Ro, r, c, plane="xy", a0=0, a1=360, m=16, sx=1, sy=1):
    """Round-sectioned ring (or arc) as a spline."""
    pts = []
    k = m if a1-a0 >= 360 else m
    for i in range(k+(2 if a1-a0 >= 360 else 1)):
        a = math.radians(a0+(a1-a0)*i/k); u, v = Ro*sx*math.cos(a), Ro*sy*math.sin(a)
        d = {"xy": (u, v, 0), "xz": (u, 0, v), "zy": (0, v, u)}[plane]
        pts.append((at[0]+d[0], at[1]+d[1], at[2]+d[2], r))
    return spl(n, pts, c, 0)
def floor(c, y=0): return box("floor", [0, y-.2, 0], [3, .4, 3], c, mode="sub")


# ---------------------------------------------------------------- guitar
def guitar():
    TOP, SIDE, NECK, DARK, TRIM, BONE, HOLE = "#e2b470", "#7a4524", "#8d5730", "#3a2216", "#4a2a18", "#e6dcc0", "#1c100a"
    y1, r1, y2, r2 = .220, .210, .495, .155
    def waist(e, k):
        def d(x, y):
            a = math.hypot(x, y-y1)-(r1-e); b = math.hypot(x, y-y2)-(r2-e); h = max(0, min(1, .5+.5*(a-b)/k)); return a*(1-h)+b*h-k*h*(1-h)
        def width(y):
            lo, hi = 0, .3
            for _ in range(30):
                m = (lo+hi)/2; lo, hi = (m, hi) if d(m, y) < 0 else (lo, m)
            return lo
        return min(width(.30+.002*i) for i in range(75))
    K = .085; W0 = waist(0, K)
    def blend_for(e):
        lo, hi = K, .4
        for _ in range(30):
            m = (lo+hi)/2; lo, hi = (m, hi) if waist(e, m) < W0-e else (lo, m)
        return lo
    def outline(n, c, e, z, d):
        return grp(n, [cyl("lower", [0, y1, 0], r1-e, d+.12, c, axis="z"), cyl("upper", [0, y2, 0], r2-e, d+.12, c, axis="z", blend=round(blend_for(e), 4)),
                       box("faces", [0, .35, 0], [.6, .8, d], c, mode="intersect")], at=[0, 0, z])
    hy = .390
    body = [outline("sides", SIDE, 0, 0, .112),
            outline("binding", CREAM, .001, .0565, .006),
            outline("purfling", TRIM, .012, .059, .006),
            outline("top", TOP, .021, .061, .007),
            grp("rosette", [cyl("o", [0, hy, .0645], .074, .006, TRIM, axis="z"), cyl("i", [0, hy, .0645], .062, .05, TRIM, axis="z", mode="sub")]),
            grp("rosette2", [cyl("o", [0, hy, .065], .058, .006, CREAM, axis="z"), cyl("i", [0, hy, .065], .052, .05, CREAM, axis="z", mode="sub")]),
            cyl("soundhole", [0, hy, .066], .049, .06, HOLE, axis="z", mode="sub"),
            box("bridge", [0, .155, .070], [.165, .030, .018], DARK, round=.3),
            box("bridge_wings", [0, .155, .067], [.215, .014, .012], DARK, round=.4)]
    top_body = y2+r2
    ny, hb = .880, 1.060
    neck = [box("heel", [0, top_body-.015, -.008], [.070, .085, .095], NECK, round=.3),
            box("neck", [0, (top_body+ny)/2-.01, .033], [.068, ny-top_body+.06, .042], NECK, round=.35),
            box("fretboard", [0, (.480+ny)/2, .060], [.070, ny-.480, .018], DARK),
            strip("headstock", (0, ny-.005, .044), (0, hb, .022), .112, .030, NECK, round=.12),
            box("crown", [0, hb-.005, .023], [.080, .042, .030], NECK, round=.7),
            strip("veneer", (0, ny+.012, .060), (0, hb-.018, .039), .086, .008, SIDE)]
    slots = [strip(f"slot{s}", (s*.024, ny+.030, .062), (s*.024, hb-.035, .046), .019, .05, HOLE, mode="sub") for s in (1, -1)]
    fy = [ny-.004]
    for i in range(10): fy.append(fy[-1]-.040*(.944**i))
    metal = [box(f"fret{i}", [0, y, .0705], [.068, .0055, .006], "#c9c4b4") for i, y in enumerate(fy[1:])]
    buttons = []
    for s in (1, -1):
        for i, y in enumerate((ny+.043, ny+.089, ny+.135)):
            z = .044-(y-ny)*.12
            metal.append(rod(f"post{s}{i}", (s*.042, y, z), (s*.080, y, z), .0068, "#9a9fa5"))
            buttons.append(ball(f"button{s}{i}", [s*.086, y, z], [.022, .034, .015], BONE))
    metal += [strip(f"string{i}", (x*1.5, .155, .082), (x*.85, ny+.002, .074), .0048, .0048, "#e8e4d6") for i, x in enumerate((-.020, -.0068, .0068, .020))]
    nut = [box("nut", [0, ny, .070], [.072, .012, .012], BONE), box("saddle", [0, .155, .080], [.120, .008, .008], BONE)]
    return ("Mass: a soft figure-eight body (two discs joined by a wide blend, faces cut flat by a slab), neck and slotted headstock, upright on the tail. Cut: sound hole, headstock slots. Added: binding and rosette, fingerboard with frets, bridge, nut, four strings, six pegs with bone buttons.",
            tags("guitar", ["acoustic guitar", "charango", "spanish guitar", "string instrument", "lute"],
                 {"Wood": mat("lumber", finish=["varnished"], hollow=True), "Bone": mat("bone"), "Metal": mat("steel")}, mount="held", setting=["tavern", "home"]),
            [L("Wood", body+neck+slots, .3), L("Bone", buttons+nut, .4), L("Metal", metal, .3, .8)])


# ---------------------------------------------------------------- chullo
def hat_chullo():
    y0 = .245                                  # brim
    outer = [[.112, -.160], [.114, -.085], [.114, -.02], [.117, .03], [.114, .075], [.103, .113], [.082, .146], [.054, .170], [.024, .183], [0, .187]]
    def shell(n, c, e): return lathe(n, [0, y0, 0], [[r+e, y] for r, y in outer], c)
    def keep(n, c, s=0, **k):
        """Where wool is: above the brim, plus a rounded tongue hanging on each side. s shrinks it."""
        return grp(n, [box("crown", [0, y0+.2+s-.028, 0], [.5, .4, .5], c),
                       cyl("flap", [0, y0-.030, 0], .5, .6, c, axis="x") if False else S("cylinder", "flap", [0, y0-.022, -.002], [.262-2*s, .6, .170-2*s], c, axis="x", blend=.020)], **k)
    def stripe(n, y, h, c, e=.0025):
        return grp(n, [shell("s", c, e), box("clip", [0, y0+y, 0], [.4, h, .4], c, mode="intersect")])
    body = [shell("dome", RED, 0),
            stripe("b1", -.010, .016, TEAL), stripe("b2", .030, .062, CREAM), stripe("b3", .070, .016, TEAL),
            stripe("b4", .104, .050, MUSTARD), stripe("b5", .138, .012, CREAM),
            around("motif", 12, y0+.030, [box("d", [0, 0, .116], [.036, .036, .014], RED, rotate=[0, 0, 45]), box("c", [0, 0, .122], [.014, .014, .008], CREAM, rotate=[0, 0, 45])]),
            around("zig", 14, y0+.104, [box("a", [-.012, 0, .108], [.011, .036, .022], DRED, rotate=[0, 0, 40]), box("b", [.012, 0, .108], [.011, .036, .022], DRED, rotate=[0, 0, -40])]),
            grp("flap_mark", [box("d", [.108, y0-.066, -.002], [.012, .040, .040], MUSTARD, rotate=[45, 0, 0]), box("c", [.113, y0-.066, -.002], [.012, .018, .018], TEAL, rotate=[45, 0, 0])], mirror="x"),
            grp("border", [shell("s", TEAL, .0035), keep("in", TEAL, mode="intersect"), keep("cut", TEAL, .013, mode="sub")])]
    hollow = lathe("inside", [0, y0, 0], [[.102, -.18], [.104, -.085], [.103, -.02], [.105, .03], [.101, .075], [.088, .112], [.064, .142], [.030, .162], [0, .168]], DRED, mode="sub")
    cap = grp("cap", body+[hollow, keep("wool", DRED, mode="intersect")])
    tip_pts = [(.000, y0+.150, 0, .044), (.048, y0+.196, 0, .034), (.100, y0+.190, 0, .027), (.134, y0+.148, 0, .021), (.146, y0+.096, 0, .017)]
    tip = [spl("tail", tip_pts, RED, .006)]
    for i, (pt, d, c, r) in enumerate((((.048, .196), (1, .5), CREAM, .0352), ((.100, .190), (1, -.45), MUSTARD, .0282), ((.134, .148), (.5, -1), TEAL, .0225))):
        a = math.degrees(math.atan2(d[1], d[0]))
        tip.append(cyl(f"ring{i}", [pt[0], y0+pt[1], 0], r, .016, c, rotate=[0, 0, round(a-90, 1)], round=.3))
    tip.append(tassel("tip_tassel", (.146, y0+.092, 0), .031, .082, RED, MUSTARD))
    cords = []
    for s in (1, -1):
        a = (s*.108, y0-.138, -.002); m = (s*.114, .074, 0); b = (s*.118, .060, .002)
        cords += [cord(f"cord{s}", [a, m, b], .0095, RED),
                  ball(f"bead{s}", R((s*.113, .082, 0)), .026, MUSTARD),
                  tassel(f"tassel{s}", (s*.118, .058, .002), .027, .076, RED, MUSTARD)]
    return ("Mass: a knitted dome as a hollow lathe running down into two rounded ear flaps (one intersect: brim slab blended with an ellipse across x). Added: colour stripes with diamond and zigzag rows, a knitted border following brim and flaps, the long crown curling over with its tassel, a plaited cord and tassel under each flap.",
            tags("hat", ["chullo", "knit cap", "beanie", "earflap hat", "andean hat"], {"Cloth": mat("wool")}, mount="surface", setting=["mountain", "home"]),
            [L("Cloth", [grp("turned", [cap, grp("crown_tail", tip, rotate=[0, 80, 0])]+cords, rotate=[0, -38, 0])], .93)])


# ---------------------------------------------------------------- copper bells on a ring (2x)
def bells_copper():
    IN = "#7a4226"
    f = curve([(.092, 0), (.080, .012), (.068, .035), (.060, .075), (.055, .115), (.046, .140), (.026, .154), (.006, .158)])
    def bell(n, at, tilt, yaw=0):
        out = lathe("body", [0, 0, 0], prof(f, 0, .158, 0, 20), COPPER)
        cav = lathe("cavity", [0, 0, 0], [[.082, -.02], [.070, .012], [.055, .045], [.047, .09], [.038, .12], [.015, .135], [0, .137]], IN, mode="sub")
        ribs = [band("rib0", f, .004, .012, COPPER_D, .004), band("rib1", f, .028, .035, COPPER_D, .003), band("rib2", f, .112, .119, COPPER_D, .003)]
        parts = [grp("shell", [out]+ribs+[cav]),
                 torus("loop", (0, .172, 0), .022, .011, COPPER_D, "xy"),
                 rod("tongue", (0, .136, 0), (0, -.004, 0), .008, COPPER_D), ball("clapper", [0, -.008, 0], .040, COPPER_D)]
        return grp(n, parts, at=list(at), rotate=[0, yaw, tilt])
    y = .030
    bells = [bell("front", (0, y, .050), 0), bell("left", (-.112, y+.052, -.030), -24), bell("right", (.112, y+.052, -.030), 24)]
    top = [torus("ring", (0, .352, 0), .048, .0125, COPPER, "xy", m=20)]
    links = []
    for n, a, b in (("front", (0, .316, .006), (0, y+.186, .050)), ("left", (-.030, .322, 0), (-.112+.176*math.sin(math.radians(24)), y+.052+.176*math.cos(math.radians(24)), -.030)), ("right", (.030, .322, 0), (.112-.176*math.sin(math.radians(24)), y+.052+.176*math.cos(math.radians(24)), -.030))):
        a, b = np.array(a), np.array(b); d = b-a; l = float(np.linalg.norm(d)); c = (a+b)/2
        ang = math.degrees(math.atan2(-d[0], -d[1])) 
        pts = []
        u = d/l; side = np.cross(u, [1, 0, 0] if abs(u[0]) < .9 else [0, 0, 1]); side /= np.linalg.norm(side)
        for i in range(18):
            t = 2*math.pi*i/16; p = c+u*math.cos(t)*(l/2+.006)+side*math.sin(t)*.022
            pts.append((*p, .0105))
        links.append(spl(f"link_{n}", pts, COPPER_D, 0))
    return ("Mass: three flared bells (lathe profiles, hollowed) hung on one big ring, the middle one in front and the outer two fanned out. Added: raised rim and shoulder rings, a loop on each crown, a link to the ring, a clapper in each. Twice life size.",
            tags("bell", ["bells", "copper bells", "jingle bells", "rattle", "chime"], {"Metal": mat("copper", hollow=True)}, mount="surface", scale=2, setting=["temple", "market", "home"]),
            [L("Metal", bells+top+links, .32, .85)])


# ---------------------------------------------------------------- quena
def flute_quena():
    W, WD, H, TH, TH2 = "#c08f4e", "#8f6431", "#24160c", "#4a2a1a", "#d8c08a"
    r, h = .0175, .445
    body = [lathe("tube", [0, 0, 0], [[.0205, 0], [.0215, .012], [.0198, .05], [r, .16], [r, .34], [.0185, .42], [.0188, h]], W),
            cyl("node", [0, .062, 0], .0222, .007, WD, round=.6),
            cyl("bore", [0, h, 0], .0118, .12, H, mode="sub"), cyl("bore_low", [0, 0, 0], .0118, .08, H, mode="sub"),
            cyl("notch", [0, h+.002, .016], .0095, .03, H, axis="z", mode="sub")]
    holes = [cyl(f"hole{i}", [0, .085+.036*i+(0 if i < 3 else .008), .017], .0078, .016, H, axis="z", mode="sub") for i in range(6)]
    thumb = cyl("thumb", [0, .300, -.017], .0078, .016, H, axis="z", mode="sub")
    wraps = []
    for j, (y, n) in enumerate(((.040, 2), (.340, 3), (.395, 3))):
        for i in range(n):
            wraps.append(cyl(f"w{j}{i}", [0, y+.0088*i, 0], .0208 if y > .3 else .0228, .0082, TH if i % 2 == 0 or n == 2 else TH2, round=.7))
    cut = cyl("thread_bore", [0, .22, 0], .0165, .6, TH, mode="sub")
    return ("Mass: a turned cane tube, slightly belled at the foot, upright. Cut: the bore at both ends, the U notch of the mouthpiece, six finger holes and a thumb hole. Added: a node ring and three bindings of thread.",
            tags("flute", ["quena", "pan flute", "recorder", "whistle", "andean flute", "bamboo flute"], {"Wood": mat("bamboo", finish=["varnished"], hollow=True), "Rope": mat("cotton")}, mount="held", setting=["mountain", "home"]),
            [L("Wood", body+holes+[thumb], .3), L("Rope", [grp("binding", wraps+[cut])], .85)])


# ---------------------------------------------------------------- bombo
def drum_bombo():
    SH, SHD, HOOP, HIDE, RP, LE, STK = "#8a4f2b", "#6b3b20", "#b07a45", "#e4d3ab", "#d2b47c", "#6e3b22", "#c29660"
    Rr, y0, y1 = .245, .012, .400
    shell = [cyl("shell", [0, (y0+y1)/2, 0], Rr, y1-y0, SH), box("staves", [0, (y0+y1)/2, 0], [.006, y1-y0, .006], SHD, mode="seam", blend=.005, repeat=rad(14, Rr)),
             cyl("hollow", [0, y1, 0], Rr-.02, .06, SHD, mode="sub")]
    def hoop(n, y): return grp(n, [cyl("o", [0, y, 0], Rr+.022, .048, HOOP, round=.25), cyl("i", [0, y, 0], Rr-.012, .2, HOOP, mode="sub")])
    hoops = [hoop("hoop_low", .024), hoop("hoop_top", y1)]
    heads = [cyl("head", [0, y1+.006, 0], Rr-.006, .028, HIDE, round=.2), cyl("head_low", [0, .022, 0], Rr-.006, .028, HIDE)]
    n = 7; rr = Rr+.016
    P = lambda a, y: (rr*math.sin(a), y, rr*math.cos(a))
    ropes, tabs = [], []
    for i in range(n):
        a = 2*math.pi*(i+.18)/n; b = a+math.pi/n; c = a+2*math.pi/n
        ropes += [rod(f"down{i}", P(a, y1-.014), P(b, .040), .0085, RP), rod(f"up{i}", P(b, .040), P(c, y1-.014), .0085, RP)]
        m = [(p+q)/2 for p, q in zip(P(a, y1-.014), P(b, .040))]
        t = .27; q = [p+(s-p)*t for p, s in zip(P(a, y1-.014), P(b, .040))]
        tabs.append(box(f"tab{i}", R(q), [.046, .062, .026], LE, rotate=[0, round(math.degrees(a+math.pi/n*t), 1), 0], round=.35))
    ropes += [torus("cord_low", (0, .052, 0), Rr+.012, .01, RP, "xz", m=24), torus("cord_top", (0, y1-.026, 0), Rr+.012, .01, RP, "xz", m=24)]
    ropes.append(spl("carry", [(Rr+.010, y1-.02, .030, .010), (Rr+.070, .29, .040, .010), (Rr+.078, .12, .040, .010), (Rr+.070, .012, .060, .010), (Rr+.012, .045, .045, .010)], RP, 0))
    def stick(n, p, q):
        p, q = np.array(p), np.array(q)
        return grp(n, [rod("shaft", p, q, .0125, STK), ball("tip", R(q), .034, STK), ball("butt", R(p), .026, STK)])
    top = y1+.032
    sticks = [stick("stick_a", (-.235, top, .045), (.170, top, -.130)), stick("stick_b", (-.205, top, .150), (.215, top, -.015))]
    return ("Mass: a wooden drum shell with staves (seams), two wide hoops, hide heads. Added: V lacing of cord between the hoops with leather tension slides, a carrying loop, two sticks lying across the head.",
            tags("drum", ["bombo", "bass drum", "war drum", "bombo leguero", "drum and sticks"],
                 {"Wood": mat("lumber", hollow=True), "Hide": mat("rawhide", hollow=True), "Rope": mat("rope"), "Leather": mat("leather"), "Wood_sticks": mat("wood")},
                 setting=["tavern", "home"], parts={"sticks": {"layers": ["Wood_sticks"], "joint": "loose"}}),
            [L("Wood", shell+hoops, .45), L("Hide", heads, .75), L("Rope", ropes, .9), L("Leather", tabs, .65), L("Wood_sticks", sticks, .45)])


# ---------------------------------------------------------------- molinillo
def molinillo():
    W, WL, WD, BL = "#b98550", "#d2a36a", "#7a4a26", "#3d2415"
    hy = .352
    f = curve([(.022, -.072), (.050, -.058), (.064, -.028), (.066, .012), (.058, .045), (.038, .064), (.012, .072)])
    head = [lathe("head", [0, hy, 0], prof(f, -.072, .072, 0, 20), W),
            grp("dark", [lathe("s", [0, hy, 0], prof(f, -.072, .072, .0025, 20), BL), box("clip", [0, hy-.004, 0], [.3, .056, .3], BL, mode="intersect")]),
            box("flutes", [0, hy-.004, 0], [.0105, .100, .040], WD, mode="sub", round=.4, repeat=rad(14, .066)),
            cyl("groove_hi", [0, hy+.040, 0], .09, .006, WD, mode="sub") if False else grp("grooves", [grp("g", [cyl("o", [0, 0, 0], .09, .006, WD), cyl("i", [0, 0, 0], .052, .1, WD, mode="sub")])], at=[0, hy+.038, 0], mode="sub"),
            cyl("crown", [0, hy+.072, 0], .026, .012, WD, round=.5), ball("button", [0, hy+.078, 0], .022, W)]
    stem = [lathe("handle", [0, 0, 0], [[0, 0], [.019, .004], [.022, .020], [.017, .034], [.0145, .050], [.0185, .130], [.0165, .160], [.0145, .185], [.017, .230], [.019, .290]], WL),
            cyl("knob_ring", [0, .040, 0], .021, .007, WD, round=.6), cyl("ring_a", [0, .160, 0], .0195, .007, WD, round=.6), cyl("ring_b", [0, .176, 0], .0195, .007, WD, round=.6),
            cyl("collar", [0, .212, 0], .030, .018, W, round=.45), cyl("stop", [0, .288, 0], .027, .014, W, round=.4)]
    def loose(n, y, ro): return grp(n, [cyl("o", [0, y, 0], ro, .018, WL, round=.45), cyl("i", [0, y, 0], .030, .1, WD, mode="sub"),
                                       box("spoke", [0, y, 0], [2*ro-.016, .012, .012], W), box("spoke2", [0, y, 0], [.012, .012, 2*ro-.016], W)])
    rings = [loose("ring_low", .236, .050), loose("ring_high", .266, .058)]
    return ("Mass: a turned handle, knob down, and a fat fluted beater head, up. Cut: fourteen deep flutes and a groove round the head. Added: a dark painted band on the head, turned rings and collars, two loose spoked rings on the neck.",
            tags("whisk", ["molinillo", "chocolate whisk", "frother", "stirrer", "kitchen tool"], {"Wood": mat("lumber", finish=["carved"]), "Wood_rings": mat("lumber")}, mount="held", setting=["kitchen", "home"],
                 parts={"rings": {"layers": ["Wood_rings"], "joint": "loose"}}),
            [L("Wood", stem+head, .4), L("Wood_rings", rings, .4)])


# ---------------------------------------------------------------- copper pot
def pot_copper():
    IN, RIV = "#a9613a", "#4c4a48"
    f = curve([(.135, 0), (.175, .016), (.195, .060), (.208, .120), (.222, .190), (.232, .212)])
    body = lathe("body", [0, 0, 0], prof(f, 0, .212, 0, 20), COPPER)
    cav = lathe("cavity", [0, 0, 0], [[0, .018], [.130, .022], [.170, .038], [.186, .075], [.199, .130], [.212, .190], [.224, .230]], IN, mode="sub")
    rim = torus("rim", (0, .212, 0), .228, .012, COPPER, "xz", m=28)
    dents = [ball("d1", [.215, .09, .09], .03, COPPER_D, mode="sub", blend=.012)]
    handles, rivets = [], []
    for s in (1, -1):
        handles.append(grp(f"handle{s}", [torus("ring", (0, .044, 0), .056, .0125, COPPER_D, "zy", m=20)], at=[s*.226, .212, 0], rotate=[0, 0, -s*16]))
        handles.append(box(f"lug{s}", [s*.218, .178, 0], [.022, .062, .092], COPPER_D, round=.3, rotate=[0, 0, -s*10]))
        rivets += [ball(f"rivet{s}{t}", [s*.230, .170, t*.028], .020, RIV) for t in (1, -1)]
    return ("Mass: a wide flaring copper pan, lathe profile, hollowed. Added: rolled rim, two upright ring handles on riveted lugs.",
            tags("pot", ["copper pot", "cazo", "cooking pot", "cauldron", "jam pan", "pan"], {"Copper": mat("copper", hollow=True), "Iron": mat("iron")}, setting=["kitchen", "home"]),
            [L("Copper", [body, cav, rim]+handles, .34, .85), L("Iron", rivets, .5, .7)])


# ---------------------------------------------------------------- comal on a tripod
def comal():
    C, CD, SOOT, SOOT2 = "#b0663f", "#8d4e30", "#5a3a2c", "#76483a"
    y = .150
    plate = lathe("plate", [0, y, 0], [[.215, 0], [.250, .012], [.268, .030], [.272, .046], [.266, .052]], C)
    well = lathe("well", [0, y, 0], [[0, .026], [.225, .028], [.246, .040], [.256, .07]], C, mode="sub")
    scorch = [cyl("soot", [0, y+.0255, 0], .125, .006, SOOT2)]+[cyl(f"blot{i}", [x, y+.0262, z], r, .006, SOOT) for i, (x, z, r) in enumerate(((.02, .01, .065), (-.06, -.04, .04), (.055, -.055, .035), (-.045, .065, .032), (.09, .04, .024)))]
    handles = [torus(f"handle{s}", (s*.262, y+.040, 0), .058, .015, C, "xz", -90 if s > 0 else 90, 90 if s > 0 else 270, 10) for s in (1, -1)]
    iron = [torus("ring", (0, y-.004, 0), .185, .013, IRON, "xz", m=24)]
    for i in range(3):
        a = math.radians(30+120*i+15); u = np.array([math.cos(a), 0, math.sin(a)])
        p = lambda rr, h, t: (*(u*rr+[0, h, 0]), t)
        iron.append(spl(f"leg{i}", [p(.180, y-.008, .014), p(.212, .100, .014), p(.214, .045, .012), p(.228, .014, .013), p(.258, .013, .013)], IRON, 0))
    return ("Mass: a wide shallow clay griddle (lathe) with a raised rim. Cut: the cooking well. Added: a scorched patch in the middle, two loop handles, an iron ring on three curved legs under it.",
            tags("griddle", ["comal", "tortilla pan", "flat pan", "skillet", "cooking plate"], {"Terracotta": mat("terracotta"), "Iron": mat("wrought_iron")}, setting=["kitchen", "camp", "home"]),
            [L("Terracotta", [plate, well]+scorch+handles, .8), L("Iron", iron, .55, .7)])


# ---------------------------------------------------------------- painted jug
def jug_painted():
    TC, TCD, CR, IN, GR = "#a85a34", "#8a4327", "#e0c99c", "#5e2c1c", "#3d6e62"
    f = curve([(.058, 0), (.072, .010), (.100, .050), (.110, .095), (.100, .140), (.072, .185), (.056, .215), (.054, .250), (.062, .285), (.074, .310)])
    H = .310
    body = lathe("body", [0, 0, 0], prof(f, 0, H, 0, 22), TC)
    lip = torus("lip", (0, H, 0), .073, .010, TC, "xz", m=24)
    spout = spl("spout", [(-.045, H-.040, 0, .026), (-.075, H-.012, 0, .020), (-.098, H+.001, 0, .013)], TC, .022)
    cav = lathe("cavity", [0, 0, 0], [[0, .018], [.085, .05], [.096, .095], [.086, .14], [.060, .185], [.045, .215], [.043, .25], [.052, .29], [.066, .33]], IN, mode="sub")
    gutter = spl("gutter", [(-.04, H+.004, 0, .016), (-.072, H+.008, 0, .012), (-.112, H+.012, 0, .010)], IN, .006, mode="sub")
    handle = spl("handle", [(.062, .292, 0, .015), (.108, .300, 0, .016), (.138, .262, 0, .016), (.133, .200, 0, .016), (.092, .145, 0, .017)], TC, .008)
    paint = [band("cream", f, .012, .186, CR, .0015),
             band("foot", f, 0, .014, TC, .0022), band("l1", f, .070, .079, TC, .003), band("l2", f, .084, .089, GR, .003),
             band("l3", f, .150, .159, TC, .003), band("l4", f, .165, .170, GR, .003), band("neck_line", f, .196, .206, CR, .002)]
    zig = painted("zig", f, .092, .147, TC, [around("z", 9, .119, [bar("a", (-.024, -.018), (0, .018), .012, .10, TC, .09), bar("b", (0, .018), (.024, -.018), .012, .10, TC, .09)])])
    leaf = painted("leaf", f, .092, .147, GR, [around("l", 9, .119, [box("leaf", [0, -.010, .10], [.012, .034, .09], GR, round=.9), box("side", [0, .020, .10], [.012, .012, .09], GR, rotate=[0, 0, 45])], start=20)], e=.004)
    return ("Mass: a round-bellied jug with tall flared neck (lathe), hollowed. Added: pinched spout, rolled lip, loop handle, cream slip with red and green lines, a red zigzag with green leaves round the belly.",
            tags("jug", ["pitcher", "water jug", "clay jug", "painted jug", "ewer", "vase"], {"Terracotta": mat("terracotta", finish=["painted", "glazed"] if "glazed" in FINISH else ["painted"], hollow=True)}, setting=["kitchen", "home", "market"]),
            [L("Terracotta", [body, lip, spout]+paint+[zig, leaf, handle, cav, gutter], .32)])


# ---------------------------------------------------------------- tortilla press
def press_tortilla():
    W, WL, WD, IR = "#a26a3a", "#bd854d", "#6e4424", "#4c4a48"
    base = [box("board", [0, .022, 0], [.340, .044, .220], W, round=.06),
            box("board_seam", [0, .022, 0], [.5, .006, .5], WD, mode="seam", blend=.004),
            cyl("platen", [.030, .056, 0], .100, .028, WL, round=.15),
            box("cheek", [-.142, .096, .040], [.044, .120, .026], W, round=.12, mirror="z"),
            box("cheek_base", [-.142, .052, 0], [.060, .022, .128], WD, round=.15),
            box("stop", [.150, .060, -.085], [.028, .040, .040], WD, round=.15)]
    pin = [cyl("pin", [-.142, .128, 0], .010, .126, IR, axis="z"), cyl("head", [-.142, .128, .064], .019, .012, IR, axis="z", round=.4, mirror="z")]
    top = [cyl("plate", [.030, .084, 0], .097, .028, W, round=.15),
           spl("lever", [(-.146, .128, 0, .023), (-.075, .122, 0, .022), (.010, .126, 0, .025), (.085, .166, 0, .020), (.160, .214, 0, .019), (.215, .226, 0, .024)], WL, 0),
           box("pad", [.010, .102, 0], [.060, .022, .048], WL, round=.3)]
    return ("Mass: a thick two-board base with a round lower platen. Added: two cheeks with an iron pin, the upper platen, and a curved lever arm hinged at the pin that bears down on it. Seam round the base boards.",
            tags("press", ["tortilla press", "tortilla maker", "kitchen press", "food press"], {"Wood": mat("lumber"), "Iron": mat("iron"), "Wood_lever": mat("lumber")}, setting=["kitchen", "home"],
                 parts={"lever": {"layers": ["Wood_lever"], "joint": "hinge", "pivot": [-.142, .128, 0], "axis": [0, 0, 1]}}),
            [L("Wood", base, .5), L("Iron", pin, .5, .7), L("Wood_lever", top, .45)])


def turned(a, t=0, r=0):
    """Euler angles for: roll r, then tilt t about x, then azimuth a about y."""
    return euler(rot([0, a, 0]) @ rot([t, 0, r]))
def knurl(n, at, R, w, c, count, tilt=35, depth=.1, axis="z"):
    return grp(n, [box("cut", [0, 0, 0], [w*3, w*.55, depth], c, rotate=[0, 0, tilt])], at=list(at), mode="sub", repeat=rad(count, R, axis))


# ---------------------------------------------------------------- molcajete (2x)
def molcajete():
    C, D, M = "#75736c", "#55544f", "#86837a"
    f = curve([(.130, .085), (.185, .108), (.217, .150), (.232, .200), (.236, .232)])
    bowl = [lathe("bowl", [0, 0, 0], prof(f, .085, .232, 0, 20), C),
            torus("lip", (0, .230, 0), .213, .023, C, "xz", m=28),
            lathe("well", [0, 0, 0], [[0, .128], [.085, .136], [.142, .160], [.178, .198], [.192, .232], [.194, .28]], D, mode="sub")]
    legs = []
    for i in range(3):
        a = math.radians(60+120*i-60)
        u = (math.sin(a), math.cos(a))
        legs.append(spl(f"leg{i}", [(u[0]*.105, .125, u[1]*.105, .052), (u[0]*.135, .060, u[1]*.135, .042), (u[0]*.152, .020, u[1]*.152, .033)], C, .018))
    flat = floor(D)
    pestle = [spl("tejolote", [(-.040, .178, .020, .052), (.045, .235, .0, .046), (.140, .310, -.030, .038), (.205, .358, -.052, .036)], M, 0)]
    return ("Mass: a thick round basalt bowl (lathe) on three stubby tapered legs blended into it, with a rolled lip. Cut: the grinding well, feet cut flat. Added: the thick pestle resting in the bowl and leaning over the rim. Twice life size.",
            tags("mortar", ["molcajete", "mortar and pestle", "grinding bowl", "salsa bowl", "stone bowl"], {"Stone": mat("basalt", finish=["carved"]), "Stone_pestle": mat("basalt")}, scale=2, setting=["kitchen", "home", "market"],
                 parts={"pestle": {"layers": ["Stone_pestle"], "joint": "loose"}}),
            [L("Stone", bowl+legs+[flat], .93), L("Stone_pestle", pestle, .9)])


# ---------------------------------------------------------------- mate gourd (2x)
def mate_gourd():
    G, GD, GIN, SV, SVD = "#b5702c", "#7d4a1d", "#4d3016", "#c3c7ca", "#8f9498"
    f = curve([(.058, 0), (.108, .020), (.140, .068), (.146, .115), (.130, .170), (.102, .215), (.086, .245), (.084, .262)])
    gourd = [lathe("gourd", [0, 0, 0], prof(f, 0, .262, 0, 22), G),
             lathe("well", [0, 0, 0], [[0, .045], [.085, .06], [.122, .11], [.112, .17], [.076, .235], [.068, .27], [.07, .31]], GIN, mode="sub")]
    collar = [grp("band", [lathe("o", [0, 0, 0], [[.092, .228], [.0915, .246], [.0905, .266], [.093, .282]], SV), cyl("i", [0, .28, 0], .073, .2, SVD, mode="sub")]),
              torus("rim", (0, .281, 0), .0838, .0105, SV, "xz", m=24), torus("low", (0, .231, 0), .092, .010, SV, "xz", m=24)]
    a, b = np.array((-.050, .085, 0)), np.array((.140, .430, 0)); d = (b-a)/np.linalg.norm(b-a)
    P = lambda t: a+(b-a)*t
    straw = [rod("tube", a, b, .0135, SV), rod("knot", P(.74), P(.80), .022, SV, round=.5), rod("ring", P(.69), P(.71), .0185, SVD), rod("ring2", P(.83), P(.85), .0185, SVD),
             spl("mouth", [(*b, .0135), (.175, .462, 0, .015), (.205, .466, 0, .017)], SV, .006)]
    return ("Mass: a round belly gourd (lathe), hollow. Added: a silver collar with two rolled rings on the mouth, and the bombilla straw leaning out with a knot, rings and a bent mouthpiece. Twice life size.",
            tags("gourd", ["mate", "mate cup", "yerba mate", "bombilla", "tea cup", "calabash"], {"Gourd": mat("gourd", finish=["polished"], hollow=True), "Silver": mat("silver", hollow=True)}, scale=2, setting=["home", "tavern"],
                 parts={"straw": {"layers": ["Silver"], "joint": "loose"}}),
            [L("Gourd", gourd, .3), L("Silver", collar+straw, .25, .85)])


# ---------------------------------------------------------------- market basket
def basket_market():
    S1, S2, SD, IN = "#d9b97a", "#c7a362", "#8c6c3c", "#a8854c"
    H, wt, dt, c = .245, .440, .235, .22
    def shape(n, col, e, y0=0, y1=H, **k):
        h = H*1.3; full = h
        return grp(n, [box("taper", [0, h/2, 0], [wt*(1-c*.0)*.80+2*e, full, dt*.74+2*e], col, round=0),], **k)
    def body(n, col, e, **k):
        wb, db = wt*.78, dt*.74; ytop = H
        # flat sides that lean out: a box clipped by two pairs of sloping planes, corners rounded
        return grp(n, [box("core", [0, H/2, 0], [wt+2*e, H, dt+2*e], col, bevel=.75),
                       box("lean_x", [wb/2+e+.3, H/2-.0, 0], [.6, 1, 1], col, mode="sub") if False else
                       grp("lean_x", [box("p", [.3, 0, 0], [.6, 1.0, 1], col)], at=[wb/2+e, 0, 0], rotate=[0, 0, -round(math.degrees(math.atan((wt-wb)/2/H)), 2)], mirror="x", mode="sub"),
                       grp("lean_z", [box("p", [0, 0, .3], [1, 1.0, .6], col)], at=[0, 0, db/2+e], rotate=[round(math.degrees(math.atan((dt-db)/2/H)), 2), 0, 0], mirror="z", mode="sub")], **k)
    rows, rh = [], H/8
    for i in range(8):
        y = rh*(i+.5); col = S1 if i % 2 else S2; off = .022 if i % 2 else 0
        rows.append(grp(f"row{i}", [box("fx", [off-.011, y, .25], [.028, rh-.004, .36], col, round=.45, mirror="z", repeat=lin(11, 1, 1, .044, 0, 0)),
                                     box("fz", [.3, y, off-.011], [.3, rh-.004, .028], col, round=.45, mirror="x", repeat=lin(1, 1, 6, 0, 0, .044)),
                                     body("skin", col, .007, mode="intersect")]))
    cav = grp("cavity", [body("c", IN, -.016)], at=[0, .022, 0], mode="sub")
    rim = []
    for z in (1, -1):
        rim.append(rod(f"rim_side{z}", (-wt/2+.045, H, z*(dt/2)), (wt/2-.045, H, z*(dt/2)), .017, S1))
    for s in (1, -1):
        rim.append(rod(f"rim_end{s}", (s*wt/2, H, -dt/2+.045), (s*wt/2, H, dt/2-.045), .017, S1))
        for z in (1, -1):
            rim.append(spl(f"corner{s}{z}", [(s*(wt/2-.050), H, z*dt/2, .017), (s*(wt/2-.014), H, z*(dt/2-.014), .017), (s*wt/2, H, z*(dt/2-.050), .017)], S1, 0))
    handles = []
    for z in (1, -1):
        pts = [(-.098, H-.075, z*(dt/2+.002)), (-.100, H+.020, z*(dt/2-.004)), (-.074, H+.110, z*(dt/2-.026)), (0, H+.150, z*(dt/2-.040)), (.074, H+.110, z*(dt/2-.026)), (.100, H+.020, z*(dt/2-.004)), (.098, H-.075, z*(dt/2+.002))]
        handles.append(spl(f"handle{z}", [(*p, .0145) for p in pts], S1, 0))
        for k in (0, 1):                      # the twist: a thinner darker strand wound round
            tw = []
            path = np.array(pts)
            for j in range(31):
                t = j/30*(len(path)-1); i = min(int(t), len(path)-2); q = path[i]+(path[i+1]-path[i])*(t-i)
                a = j*math.pi/3.0+k*math.pi
                tw.append((q[0]+.008*math.cos(a)*(1 if abs(q[0]) > .05 else 0), q[1]+.008*math.cos(a)*(0 if abs(q[0]) > .05 else 1), q[2]+.008*math.sin(a), .0105))
            handles.append(spl(f"twist{z}{k}", tw, S2 if k else SD, 0))
    lip = [box("lip_cut", [0, H, 0], [.10, .001, .001], SD, mode="sub")]
    return ("Mass: an oval-cornered basket body leaning outwards to the top, hollow. Added: eight rows of weavers as staggered raised blocks (checker weave), a thick rolled rim and two arched twisted handles, front and back.",
            tags("basket", ["market basket", "shopping basket", "wicker basket", "woven basket", "tote"], {"Wicker": mat("wicker", hollow=True)}, setting=["market", "home"]),
            [L("Wicker", [body("body", SD, 0)]+rows+[cav]+rim+handles, .85)])


# ---------------------------------------------------------------- laundry basket
def basket_laundry():
    S1, S2, SD, IN = "#b98644", "#a37235", "#6c4a22", "#85602e"
    H, rb, rt = .420, .190, .262
    r = lambda y: rb+(rt-rb)*y/H
    body = lathe("body", [0, 0, 0], [[rb, 0], [rt, H]], SD)
    rows, n, N = [], 11, 24
    rh = H/n
    for i in range(n):
        y = rh*(i+.5); col = S1 if i % 2 else S2
        ring_ = [box("b", [0, y, 0], [2*math.pi*r(y)/N*.80, rh-.005, .022], col, round=.6)]
        rows.append(grp(f"row{i}", [grp("turn", [grp("one", ring_, repeat=rad(N, r(y)-.003))], rotate=[0, (i % 2)*180/N, 0])]))
    staves = grp("staves", [box("s", [0, H/2, 0], [.014, H, .016], SD)], repeat=rad(N, 0)) if False else None
    cav = lathe("cavity", [0, 0, 0], [[rb-.030, .028], [rt-.026, H], [rt-.02, H+.05]], IN, mode="sub")
    rim = [torus("rim", (0, H, 0), rt-.006, .022, S1, "xz", m=32), torus("foot", (0, .016, 0), rb-.002, .016, S2, "xz", m=28),
           grp("twist", [box("t", [0, 0, 0], [.012, .075, .075], SD, rotate=[0, 0, 0])], at=[0, H, 0], mode="seam", blend=.008, repeat=rad(30, rt-.006))]
    handles = []
    for s in (1, -1):
        pts = [(s*(rt-.022), H-.045, -.085), (s*(rt-.006), H+.040, -.076), (s*(rt+.008), H+.098, -.040), (s*(rt+.012), H+.112, 0), (s*(rt+.008), H+.098, .040), (s*(rt-.006), H+.040, .076), (s*(rt-.022), H-.045, .085)]
        handles.append(spl(f"handle{s}", [(*p, .019) for p in pts], S1, 0))
        handles += [ball(f"wrap{s}{j}", R(pts[j]), .050, S2) for j in (1, 5)]
    return ("Mass: a tall round basket widening to the top, hollow. Added: eleven rows of weavers as staggered raised blocks round the wall, thick rolled rim and foot ring, two loop handles with wraps.",
            tags("basket", ["laundry basket", "wicker basket", "hamper", "two handled basket", "storage basket"], {"Wicker": mat("wicker", hollow=True)}, setting=["home", "market"]),
            [L("Wicker", [body]+rows+[cav]+rim+handles, .85)])


# ---------------------------------------------------------------- iron lantern
def lantern_iron():
    I, ID, GL, WX = "#4a4845", "#34322f", "#c9d6d2", "#e6dcc0"
    y0, y1, ro0, ro1 = .175, .420, .105, .160          # glazed cage, corner radii
    ang = [30+60*i for i in range(6)]
    P = lambda a, rr, y: (rr*math.sin(math.radians(a)), y, rr*math.cos(math.radians(a)))
    def hexa(n, y, rr, h, c=I, **k): return S("polygon", n, [0, y, 0], [2*rr, h, 2*rr], c, points=6, **k)
    def hexlathe(n, prf, rr, c=I):
        ys = [p[1] for p in prf]
        return grp(n, [lathe("l", [0, 0, 0], prf, c), hexa("h", (ys[0]+ys[-1])/2, rr, ys[-1]-ys[0]+.01, c, mode="intersect")])
    cage = [rod(f"post{i}", P(a, ro0, y0), P(a, ro1, y1), .012, I) for i, a in enumerate(ang)]
    for y, rr, nm in ((y0, ro0, "low"), (y1, ro1, "top")):
        cage += [rod(f"rail_{nm}{i}", P(a, rr, y), P(a+60, rr, y), .013, I) for i, a in enumerate(ang)]
    # pointed arch tracery at the head of each pane
    for i, a in enumerate(ang):
        cage += [rod(f"arch_a{i}", P(a, ro1-.012, y1-.062), P(a+30, (ro1-.004)*.866, y1-.012), .008, I), rod(f"arch_b{i}", P(a+30, (ro1-.004)*.866, y1-.012), P(a+60, ro1-.012, y1-.062), .008, I)]
    roof = [hexlathe("cornice", [[.180, y1], [.190, y1+.012], [.178, y1+.030]], .190),
            hexlathe("roof", [[.165, y1+.028], [.120, y1+.050], [.092, y1+.085], [.072, y1+.125], [.040, y1+.140]], .175),
            hexlathe("cap", [[.062, y1+.135], [.066, y1+.150], [.040, y1+.185], [.015, y1+.200]], .070),
            lathe("finial", [0, 0, 0], [[.016, y1+.195], [.028, y1+.212], [.012, y1+.230], [.012, y1+.245]], I),
            torus("ring", (0, y1+.280, 0), .037, .010, I, "xy"), torus("link", (0, y1+.340, 0), .030, .010, I, "zy")]
    crest = []
    for i, a in enumerate(ang):
        crest.append(grp(f"scroll{i}", [torus("s", (0, 0, 0), .026, .010, I, "zy", 40, 360, 14), torus("s2", (0, -.036, .030), .017, .010, I, "zy", -90, 230, 12)], at=R(P(a, .163, y1+.052)), rotate=[0, a, 0]))
        crest.append(grp(f"rib{i}", [spl("r", [(0, y1+.042, .160, .010), (0, y1+.090, .094, .010), (0, y1+.130, .070, .010), (0, y1+.185, .042, .010)], I, 0)], rotate=[0, a, 0]))
        crest.append(grp(f"low_scroll{i}", [torus("s", (0, 0, 0), .022, .010, I, "zy", 0, 300, 12)], at=R(P(a, .120, y0-.020)), rotate=[0, a, 0]))
    base = [hexlathe("tray", [[.098, y0-.030], [.122, y0-.012], [.118, y0+.008]], .122),
            hexlathe("bowl", [[.025, y0-.095], [.052, y0-.075], [.095, y0-.028]], .098),
            lathe("drop", [0, 0, 0], [[0, 0], [.022, .022], [.009, .045], [.020, .065], [.030, .082], [.026, .100]], I),
            cyl("cup", [0, y0+.018, 0], .035, .030, ID, round=.1)]
    ap = math.cos(math.radians(30))
    tilt = math.degrees(math.atan((ro1-ro0)*ap/(y1-y0)))
    panes = []
    for i in range(6):
        a = 60*i
        panes.append(grp(f"pane{i}", [box("g", [0, (y0+y1)/2, 0], [ro1+.01, y1-y0, .008], GL),
                                      box("edge_r", [ro0/2+.3, (y0+y1)/2, 0], [.6, 1, .1], GL, mode="sub", rotate=[0, 0, -round(math.degrees(math.atan((ro1-ro0)/2/(y1-y0))), 2)]) if False else
                                      grp("er", [box("p", [.3, 0, 0], [.6, 1, .1], GL)], at=[(ro0+ro1)/4*2/2+.004, (y0+y1)/2, 0], rotate=[0, 0, -round(math.degrees(math.atan((ro1-ro0)/2/(y1-y0))), 2)], mode="sub", mirror="x")],
                         at=R(P(a, (ro0+ro1)/2*ap-.004, 0)), rotate=[0, 0, 0]) if False else
                     grp(f"pane{i}", [grp("lean", [box("g", [0, 0, 0], [(ro0+ro1)/2, (y1-y0)/math.cos(math.radians(tilt)), .008], GL)], at=[0, (y0+y1)/2, (ro0+ro1)/2*ap-.004], rotate=[round(tilt, 2), 0, 0])], rotate=[0, a, 0]))
    wax = [cyl("candle", [0, y0+.072, 0], .024, .090, WX, round=.15), cyl("wick", [0, y0+.125, 0], .010, .022, "#3a2a1c")]
    return ("Mass: a hexagonal glazed cage widening upward: six corner bars, top and bottom rails, glass panes. Added: cornice, concave hexagon roof with ribs and scrolls, finial with hanging ring and link, drop bowl with a finial below, pointed tracery, a candle stub inside.",
            tags("lantern", ["iron lantern", "hanging lamp", "hanging lantern", "candle lantern", "lamp"], {"Iron": mat("wrought_iron", hollow=True), "Glass": mat("clear_glass"), "Wax": mat("wax")}, mount="ceiling", setting=["home", "street", "tavern"],
                 sockets={"flame": {"for": "fire", "at": [0, round(y0+.136, 3), 0], "size": .02}}),
            [L("Iron", cage+roof+crest+base, .55, .7), L("Glass", panes, .12), L("Wax", wax, .6)])


# ---------------------------------------------------------------- wall sconce
def sconce_iron():
    I, ID = "#625e58", "#45423e"
    def scroll(n, pts, t=.011): return spl(n, [(x, y, .012, t) for x, y in pts], I, 0, mirror="x")
    def spiral_(n, cx, cy, r0, a0, turns, hand, lead=()):
        pts = list(lead)
        m = int(12*turns)
        for i in range(m+1):
            t = i/m; a = math.radians(a0)+hand*2*math.pi*turns*t; rr = r0*(1-.62*t)
            pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
        return scroll(n, pts)
    flat = [box("stem", [0, .270, .010], [.028, .420, .018], I, round=.2),
            spiral_("s_top", .060, .385, .046, 180, 1.25, -1, lead=[(.006, .330)]),
            spiral_("s_mid", .074, .245, .064, 90, 1.35, -1, lead=[(.008, .345), (.035, .320)]),
            spiral_("s_low", .058, .135, .048, 90, 1.25, 1, lead=[(.008, .245)]) if False else spiral_("s_low", .056, .140, .046, 180, 1.25, 1, lead=[(.006, .210)]),
            scroll("tail", [(.004, .070), (.040, .085), (.056, .068), (.042, .052)])]
    fleur = [S("cube", "tip", [0, .510, .010], [.048, .048, .018], I, rotate=[0, 0, 45]), lathe("tip_neck", [0, 0, .010], [[.014, .465], [.010, .488], [.020, .512], [.004, .558]], I),
             scroll("petal", [(.006, .480), (.030, .505), (.055, .505), (.060, .482), (.043, .470)]),
             box("tie", [0, .470, .012], [.052, .022, .026], I, round=.3), box("tie_low", [0, .085, .012], [.050, .022, .026], I, round=.3),
             lathe("drop", [0, 0, .010], [[0, -.005], [.020, .032], [.008, .050], [.016, .068]], I),
             box("plate", [0, .285, .010], [.075, .075, .016], I, rotate=[0, 0, 45], round=.1), ball("boss", [0, .285, .020], [.040, .040, .026], ID),
             ball("screw", [0, .410, .020], [.022, .022, .016], ID), ball("screw2", [0, .160, .020], [.022, .022, .016], ID)]
    arm = [spl("arm", [(0, .240, .010, .014), (0, .150, .070, .014), (0, .150, .165, .014), (0, .195, .228, .014), (0, .255, .240, .013)], I, 0),
           spl("curl", [(0, .150, .105, .011), (0, .105, .130, .011), (0, .090, .165, .011), (0, .112, .188, .011), (0, .135, .172, .010)], I, 0),
           spl("brace", [(0, .290, .014, .010), (0, .235, .055, .010), (0, .165, .085, .010)], I, 0)]
    pan = [lathe("pan", [0, 0, .240], [[.018, .250], [.070, .262], [.078, .280]], I), lathe("pan_in", [0, 0, .240], [[0, .270], [.062, .272], [.072, .30]], ID, mode="sub"),
           grp("cup", [cyl("o", [0, .305, .240], .033, .080, I, round=.05), cyl("i", [0, .345, .240], .024, .07, ID, mode="sub")])]
    return ("Mass: flat wrought scrollwork on a centre bar, mirrored: three pairs of spirals, a fleur finial above and a drop below, boss plate with screws. Added: an S arm reaching forward with a curl and brace, carrying a drip pan and candle cup.",
            tags("sconce", ["candle holder", "wall candle holder", "iron sconce", "wall light", "candlestick"], {"Iron": mat("wrought_iron")}, mount="wall", setting=["home", "tavern", "church"],
                 sockets={"flame": {"for": "fire", "at": [0, .318, .240], "size": .045}}),
            [L("Iron", flat+fleur+arm+pan, .55, .7)])


# ---------------------------------------------------------------- punched tin mirror
def mirror_tin():
    T, TL, TD, GL = "#a5a49d", "#bdbcb4", "#77766f", "#e6eef2"
    W, H = .460, .560
    cy = H/2
    frame = [box("plate", [0, cy, 0], [W, H, .030], T, round=.05),
             box("field_line", [0, cy, .015], [W-.030, H-.030, .012], TD, mode="sub"), box("field", [0, cy, .015], [W-.050, H-.050, .012], T),
             box("window", [0, cy, .02], [.270, .370, .03], TD, mode="sub")]
    lip = [grp("lip", [box("o", [0, cy, .018], [.300, .400, .022], TL, round=.05), box("i", [0, cy, .018], [.262, .362, .1], TL, mode="sub")])]
    beads = [ball("bead_h", [0, 0, .030], [.020, .020, .016], TL, repeat=lin(14, 1, 1, .0222, 0, 0))]
    beads = [grp("beads_h", [ball("b", [0, 0, 0], [.021, .021, .018], TL, repeat=lin(14, 1, 1, .0218, 0, 0))], at=[0, cy+s*.191, .028]) for s in (1, -1)] + \
            [grp("beads_v", [ball("b", [0, 0, 0], [.021, .021, .018], TL, repeat=lin(1, 17, 1, 0, .0218, 0))], at=[s*.141, cy, .028]) for s in (1, -1)]
    def rosette(n, x, y): return grp(n, [cyl("d", [0, 0, .016], .030, .012, TL, axis="z", round=.4), ball("c", [0, 0, .024], [.024, .024, .020], T),
                                         ball("petal", [0, 0, .020], [.014, .014, .012], T, repeat=rad(8, .021, "z"))], at=[x, y, 0])
    bosses = [rosette(f"r{i}", x, y) for i, (x, y) in enumerate([(sx*.190, cy+sy*.240) for sx in (1, -1) for sy in (1, -1)]+[(0, cy+.242), (0, cy-.242), (.190, cy), (-.190, cy)])]
    def leaf(n, x, y, a): return box(n, [x, y, .019], [.020, .052, .014], TL, round=.95, rotate=[0, 0, a])
    vines = []
    for s in (1, -1):
        for j, y in enumerate((-.155, -.085, .085, .155)):
            vines += [leaf(f"v{s}{j}a", s*.178, cy+y-.016, 34), leaf(f"v{s}{j}b", s*.200, cy+y+.016, -34)]
        for j, x in enumerate((-.118, -.055, .055, .118)):
            vines += [leaf(f"h{s}{j}a", x-.014, cy+s*.232, 56), leaf(f"h{s}{j}b", x+.014, cy+s*.252, 124)]
    crest = [grp("fan", [cyl("d", [0, H, 0], .135, .024, T, axis="z"), box("half", [0, H+.2-.01, 0], [.5, .4, .1], T, mode="intersect")]),
             cyl("lobe", [.132, H+.012, 0], .046, .024, T, axis="z", mirror="x"), cyl("top", [0, H+.128, 0], .042, .024, T, axis="z"),
             cyl("shoulder", [.085, H+.090, 0], .042, .024, T, axis="z", mirror="x")]
    for a, l in ((0, .130), (30, .112), (-30, .112), (60, .096), (-60, .096)):
        u = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        crest.append(box(f"petal{a}", [u[0]*(.028+l/2), H+.008+u[1]*(.028+l/2), .014], [.028, l, .016], TL, round=.95, rotate=[0, 0, -a]))
    crest += [cyl("hub", [0, H+.008, .012], .038, .022, TL, axis="z", round=.4), ball("hub_c", [0, H+.010, .024], .030, TD),
              ball("lobe_b", [.132, H+.014, .014], [.034, .034, .020], TL, mirror="x")]
    glass = [box("mirror", [0, cy, -.002], [.274, .374, .014], GL)]
    return ("Mass: a rectangular tin frame with a recessed field round the window. Cut: window, field groove. Added: raised inner lip with rows of punched beads, eight rosettes, leaf vines, a scalloped fan crest, the glass.",
            tags("mirror", ["tin mirror", "wall mirror", "framed mirror", "looking glass", "picture frame"], {"Tin": mat("tin", finish=["carved"], hollow=True), "Glass": mat("mirror_glass")}, mount="wall", setting=["home", "bedroom"]),
            [L("Tin", frame+lip+beads+bosses+vines+crest, .42, .8), L("Glass", glass, .15, .35)])


# ---------------------------------------------------------------- coiled lasso
def lasso():
    C, CL, CD = "#b08a57", "#c29c66", "#73482a"
    cy = .210
    coil = []
    for i, (Ro, dx, dy, z, col) in enumerate(((.190, .000, .000, .000, C), (.178, .006, -.006, .018, CL), (.168, -.008, .004, -.006, CL), (.156, .002, .000, .014, C), (.182, -.004, .008, -.018, C))):
        coil.append(grp(f"loop{i}", [torus("t", (0, 0, 0), Ro, .0115, col, "xy", m=30), knurl("twist", (0, 0, 0), Ro, .008, CD, int(Ro*300), 40, .08)], at=[dx, cy+dy, z]))
    wrap = [grp("binding", [cyl("turn", [0, 0, 0], .034, .013, CD, axis="x", round=.7, repeat=lin(4, 1, 1, .0135, 0, 0)) if False else
                            grp("turns", [cyl("turn", [0, 0, 0], .034, .014, CD, axis="x", round=.7)], repeat=lin(4, 1, 1, .0135, 0, 0))], at=[0, cy+.180, .000])]
    tail = [spl("tail", [(.150, cy+.090, .022, .0115), (.188, cy-.010, .028, .0115), (.185, cy-.090, .030, .0115), (.165, cy-.135, .032, .0115)], C, 0),
            grp("knot", [ball("k", [0, 0, 0], [.040, .046, .040], C), torus("w", (0, .008, 0), .016, .010, CD, "xz", m=10), torus("w2", (0, -.010, 0), .015, .010, C, "xz", m=10)], at=[.165, cy-.140, .032]),
            spl("honda", [(.165, cy-.150, .032, .0115), (.150, cy-.175, .032, .0115), (.128, cy-.207, .032, .0115), (.135, cy-.228, .032, .0115), (.160, cy-.222, .032, .0115), (.174, cy-.190, .032, .0115), (.168, cy-.152, .032, .0115)], C, 0)]
    return ("Mass: five rope loops lying against each other, upright. Cut: slanted twist grooves. Added: a whipped binding at the top, the running end with its knot and the eye loop.",
            tags("lasso", ["lariat", "coiled rope", "rope", "reata", "cowboy rope"], {"Rope": mat("rope")}, mount="wall", setting=["farm", "camp"]),
            [L("Rope", coil+wrap+tail, .92)])


# ---------------------------------------------------------------- spurs (2x)
def spurs():
    I, ID, IL = "#57524c", "#3b3733", "#8a8378"
    ye, R0 = .072, .075
    def band_(n):
        return grp(n, [grp("u", [cyl("o", [0, ye, 0], R0+.008, .036, I, round=.15), cyl("i", [0, ye, 0], R0-.009, .2, I, mode="sub"),
                                 box("half", [-.2, ye, 0], [.4, .4, .4], I, mode="intersect")]),
                       box("arm", [.035, ye, R0-.0005], [.075, .036, .017], I, round=.15, mirror="z"),
                       torus("eye", (.078, ye, R0), .019, .010, I, "xy", m=14), ball("stud", [.078, ye, R0+.006], .020, IL),
                       torus("eye2", (.078, ye, -R0), .019, .010, I, "xy", m=14), ball("stud2", [.078, ye, -R0-.006], .020, IL),
                       box("chase", [-R0-.006, ye, 0], [.012, .012, .050], IL, round=.4),
                       rod("shank", (-R0, ye, 0), (-.132, .066, 0), .0145, I),
                       box("yoke", [-.138, .064, .010], [.040, .022, .008], I, round=.3, mirror="z"),
                       cyl("axle", [-.152, .062, 0], .0085, .034, IL, axis="z")])
    def rowel(n, at):
        sp = box("spike", [0, .037, 0], [.020, .050, .010], ID, cone=.8, round=.1)
        kids = [cyl("hub", [0, 0, 0], .020, .010, ID, axis="z")]+[grp(f"p{i}", [sp], rotate=[0, 0, 45*i+22.5]) for i in range(8)]
        return grp(n, kids, at=list(at))
    z = .074
    a = grp("spur_a", [band_("b")], at=[.015, 0, -z]); b = grp("spur_b", [band_("b")], at=[-.015, 0, z])
    wa, wb = rowel("rowel_a", (-.137, .062, -z)), rowel("rowel_b", (-.167, .062, z))
    return ("Mass: two spurs side by side: each a U heel band (ring cut in half) with straight arms, a strap eye and stud at each end, a drooping shank with a forked yoke and axle. Added: eight-point star rowels that spin. Twice life size.",
            tags("spurs", ["spur", "cowboy spurs", "riding spurs", "gaucho spurs", "boot spurs"], {"Iron": mat("iron"), "Iron_rowel_a": mat("iron"), "Iron_rowel_b": mat("iron")}, scale=2, setting=["farm", "camp"],
                 parts={"rowel_a": {"layers": ["Iron_rowel_a"], "joint": "spin", "pivot": [-.137, .062, -z], "axis": [0, 0, 1]},
                        "rowel_b": {"layers": ["Iron_rowel_b"], "joint": "spin", "pivot": [-.167, .062, z], "axis": [0, 0, 1]}}),
            [L("Iron", [a, b], .45, .75), L("Iron_rowel_a", [wa], .45, .75), L("Iron_rowel_b", [wb], .45, .75)])


# ---------------------------------------------------------------- sombrero
def sombrero():
    ST, STL, STD, LE, LED = "#d8bd7e", "#e4cd92", "#a8894e", "#7a4527", "#5a3019"
    brim = [lathe("brim", [0, 0, 0], [[.180, 0], [.235, .008], [.265, .024], [.278, .048]], ST),
            lathe("dish", [0, 0, 0], [[.100, .012], [.220, .017], [.252, .032], [.267, .07]], STL, mode="sub"),
            torus("edge", (0, .046, 0), .270, .0105, STL, "xz", m=36)]
    for i, rr in enumerate((.142, .168, .194)):
        brim.append(torus(f"braid{i}", (0, .0105, 0), rr, .010, STD if i % 2 else ST, "xz", m=30))
    f = curve([(.122, .010), (.113, .065), (.101, .130), (.090, .175), (.072, .207), (.036, .224), (.004, .226)])
    crown = [lathe("crown", [0, 0, 0], prof(f, .010, .226, 0, 22), ST)]
    def ringcut(n, y): 
        r_ = f(y); return grp(n, [cyl("o", [0, y, 0], r_+.05, .0055, STD), cyl("i", [0, y, 0], r_-.005, .1, STD, mode="sub")], mode="sub")
    crown += [ringcut(f"g{i}", y) for i, y in enumerate((.082, .104, .126, .148, .170, .192))]
    crown.append(ball("crease", [0, .250, 0], [.064, .066, .160], STD, mode="sub", blend=.02))
    band_l = [lathe("band", [0, 0, 0], prof(f, .030, .056, .005, 6), LE), torus("cord_a", (0, .036, 0), f(.036)+.004, .010, LED, "xz", m=30), torus("cord_b", (0, .052, 0), f(.052)+.004, .010, LE, "xz", m=30),
              ball("knot", [.050, .044, f(.044)*.90+.008], [.032, .030, .024], LED),
              spl("end_a", [(.052, .044, .108, .010), (.085, .036, .098, .010), (.118, .026, .100, .010)], LED, 0),
              spl("end_b", [(.050, .040, .110, .010), (.070, .022, .122, .010), (.096, .016, .136, .010)], LE, 0)]
    return ("Mass: a wide dished brim with a turned-up edge and a tall rounded crown (lathes). Cut: ring grooves of the straw braid, a shallow crease in the top. Added: braid rings on the brim, a leather band with two cords, knot and ends.",
            tags("hat", ["sombrero", "straw hat", "mexican hat", "sun hat", "wide brim hat"], {"Straw": mat("straw", hollow=True), "Leather": mat("leather")}, mount="surface", setting=["farm", "market", "home"]),
            [L("Straw", brim+crown, .85), L("Leather", band_l, .65)])


FINISH = json.load(open(ROOT / "vocab.json", encoding="utf-8"))["finish"]
TYPES = {"guitar": "instruments", "hat_chullo": "clothing", "bells_copper": "instruments", "flute_quena": "instruments", "drum_bombo": "instruments", "molinillo": "kitchen",
         "pot_copper": "kitchen", "comal": "kitchen", "jug_painted": "ceramics", "press_tortilla": "kitchen",
         "molcajete": "kitchen", "mate_gourd": "tableware", "basket_market": "containers", "basket_laundry": "containers", "lantern_iron": "lighting",
         "sconce_iron": "lighting", "mirror_tin": "decor", "lasso": "travel", "spurs": "travel", "sombrero": "clothing"}

if __name__ == "__main__":
    memo = ROOT / "_scratch/la03/numbers.json"; memo.parent.mkdir(parents=True, exist_ok=True)
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in sys.argv[1:] or TYPES:
        d = ROOT / "latin_american/props" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
