"""SH35: Indian, African and Latin American props and buildings.
Usage: python tools/designs/sh35.py [type ...]   (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, L
from he16 import up

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = p; FUN[t] = fn; return fn
    return f
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def sock(f, at, size, d=None): return {"for": f, "at": P(*at), "size": r4(size), **({"dir": d} if d else {})}
def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [P(*p) for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def rod(n, a, b, r, c, rd=.3, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": k.pop("blend", 0), **k}
def turn(n, prof, c, at=(0, 0, 0), **k): return lathe(n, P(*at), [P(*p) for p in prof], c, **k)
def bx(n, x0, x1, y0, y1, z0, z1, c, rd=0, **k): return box(n, P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), P(x1-x0, y1-y0, z1-z0), c, round=rd, **k)
def tor(n, at, R, r, c, rot=(0, 0, 0), sq=1.0, m=18, a0=0, a1=360):
    """Ring of radius R (x) / R*sq (y) in the xy plane, tube radius r."""
    pts = [(R*cs(a0+(a1-a0)*i/m), R*sq*sn(a0+(a1-a0)*i/m), 0, r) for i in range(m+1)]
    return grp(n, [spl(n+"_s", pts, c)], at=P(*at), rotate=list(rot))

# ================================================================= horse
@design("indian/props/statues/horse_terracotta")
def horse():
    C, CL_, D = "#c9713f", "#d8834f", "#8e4022"
    b = [spl("barrel", [(0, .335, -.13, .094), (0, .318, -.02, .092), (0, .332, .10, .10)], C),
         ball("rump", [0, .345, -.128], [.20, .20, .185], C, blend=.025), ball("chest", [0, .332, .112], [.225, .225, .17], C, blend=.03),
         ball("haunch", [.052, .30, -.128], [.11, .17, .13], C, blend=.02, mirror="x"), ball("shoulder", [.055, .30, .118], [.11, .17, .11], C, blend=.02, mirror="x")]
    for n, x, z in (("fl", .066, .128), ("fr", -.066, .128), ("bl", .066, -.142), ("br", -.066, -.142)):
        b.append(turn(n, [(.047, 0), (.049, .012), (.040, .036), (.036, .12), (.043, .20), (.052, .27), (.03, .31)], C, at=(x, 0, z), blend=.014))
        b.append(tor(n+"_cuff", (x, .048, z), .040, .009, C, rot=(90, 0, 0), m=12))
    # neck: a deep arch, crest behind and throat in front blended
    b += [spl("crest", [(0, .37, .075, .068), (0, .47, .075, .052), (0, .555, .10, .043), (0, .60, .145, .037), (0, .60, .18, .034)], C, blend=.04),
          spl("throat", [(0, .34, .15, .07), (0, .43, .158, .048), (0, .505, .165, .038), (0, .555, .192, .033)], C, blend=.04),
          ball("skull", [0, .575, .195], [.115, .11, .11], C, blend=.02),
          ball("jaw", [.018, .545, .205], [.066, .10, .095], C, blend=.016, mirror="x"),
          spl("face", [(0, .578, .21, .046), (0, .537, .26, .038), (0, .498, .292, .037)], C, blend=.016),
          ball("muzzle", [0, .485, .298], [.088, .078, .08], C, blend=.012),
          ball("nostril", [.03, .488, .335], [.024, .024, .02], D, mode="sub", mirror="x"),
          box("mouth", [0, .462, .318], [.12, .009, .07], D, mode="sub", rotate=[38, 0, 0]),
          ball("eyesocket", [.052, .562, .232], [.026, .038, .05], D, mode="sub", blend=.006, mirror="x"),
          ball("eye", [.040, .561, .232], [.022, .024, .032], C, mirror="x"),
          spl("lid", [(.032, .582, .208, .007), (.048, .583, .232, .007), (.040, .572, .258, .006)], C, blend=.004, mirror="x"),
          grp("ear", [spl("e", [(.030, .605, .178, .024), (.042, .642, .174, .021), (.050, .682, .176, .008)], C),
                      spl("in", [(.036, .622, .199, .007), (.046, .655, .192, .006)], D, mode="sub")], mirror="x", blend=.008)]
    crest = [(.618, .172), (.628, .135), (.605, .100), (.568, .065), (.524, .040), (.475, .030), (.427, .022)]
    for i, (y, z) in enumerate(crest):
        b.append(cyl(f"mane{i}", [0, y, z], .024, .030, CL_, axis="x", round=.45))
    b.append(spl("forelock", [(0, .628, .19, .016), (0, .610, .232, .011)], CL_))
    b.append(spl("tail", [(0, .39, -.20, .030), (0, .452, -.245, .034), (0, .442, -.295, .034), (0, .36, -.315, .031), (0, .27, -.298, .025), (0, .20, -.30, .014)], C, blend=.008))
    b += [tor("noseband", (0, .508, .280), .042, .010, CL_, rot=(-42, 0, 0), m=14),
          spl("cheek", [(.040, .605, .19, .009), (.060, .56, .207, .009), (.047, .512, .272, .009)], CL_, mirror="x"),
          spl("brow", [(-.055, .590, .208, .008), (0, .617, .238, .008), (.055, .590, .208, .008)], CL_),
          ball("star", [0, .598, .248], [.026, .03, .02], CL_),
          tor("collar", (0, .415, .128), .077, .013, CL_, rot=(66, 0, 0)), tor("collar2", (0, .447, .127), .060, .008, CL_, rot=(66, 0, 0))]
    for i, a in enumerate(range(0, 181, 30)):
        x, z = .090*cs(a), .132+.090*sn(a)
        b.append(box(f"pend{i}", [r4(x), r4(.392-.036*sn(a)), r4(z)], [.030, .038, .022], CL_, round=.35, rotate=[0, r4(90-a), 0]))
    # moulded saddle cloth with a raised border
    yc = .325; zm = -.012
    def shell(n, ro, ri, z0, z1, y0, c):
        return grp(n, [cyl("o", [0, yc, (z0+z1)/2], ro, z1-z0, c, axis="z"), cyl("i", [0, yc, (z0+z1)/2], ri, .4, c, axis="z", mode="sub"),
                       box("cut", [0, y0+.2, (z0+z1)/2], [.4, .4, z1-z0+.02], c, mode="intersect")])
    b += [shell("cloth", .112, .085, -.098, .072, .272, CL_),
          shell("hem_f", .121, .10, .052, .072, .272, C), shell("hem_r", .121, .10, -.098, -.078, .272, C),
          box("hem_b", [.110, .278, zm-.001], [.022, .022, .17], C, round=.35, mirror="x"),
          box("medal", [.112, .348, zm-.001], [.022, .05, .05], C, round=.2, rotate=[45, 0, 0], mirror="x"), ball("medal_boss", [.122, .348, zm-.001], [.02, .03, .03], CL_, mirror="x"),
          box("tassel", [.111, .258, zm], [.016, .03, .022], CL_, round=.4, mirror="x", repeat=lin(1, 1, 5, 0, 0, .034)),
          box("seat", [0, .443, zm], [.085, .024, .11], C, round=.5),
          tor("girth", (0, .325, .082), .101, .008, C)]
    about = "Mass: a Bankura votive horse of fired clay, one piece: deep barrel with a broad chest, four thick flared legs, a strongly arched deep neck, head tipped nose down, short ears. Cut: eyes, nostrils, mouth, ear hollows. Added: scalloped mane, looped tail, halter, plaque collar, moulded saddle cloth with a raised hem."
    return about, tags("statue", ["bankura horse", "clay horse", "terracotta horse", "votive horse", "horse figurine"], "surface", {"Terracotta": M("terracotta", hollow=True)},
                       depicts="horse", setting=["temple", "home", "village"]), [L("Terracotta", [grp("turned", b, rotate=[0, -38, 0])], .85)]

# ================================================================= shield
@design("indian/props/arms/shield_dhal")
def shield():
    R = .30; h = .075; Rs = (R*R+h*h)/(2*h); zc = h-Rs; cy = R+.011
    ST, STD, BR, BRL = "#868d94", "#666d74", "#b08d3f", "#d0ab57"
    def zf(r): return zc+math.sqrt(Rs*Rs-r*r)
    def on(n, r, a, kids):
        """kids built round [0,0,0] with +z out of the dish, set on the surface at radius r, angle a."""
        th = math.degrees(math.asin(r/Rs))
        inner = grp(n+"_i", [grp(n+"_o", kids, at=[0, 0, r4(Rs)])], rotate=[0, r4(th), 0])
        return grp(n, [inner], at=P(0, cy, zc), rotate=[0, 0, r4(a)])
    plate = [grp("dish", [ball("out", [0, cy, zc], 2*Rs, ST), ball("in", [0, cy, zc], 2*(Rs-.018), STD, mode="sub"),
                          cyl("rimclip", [0, cy, h/2-.01], R, h+.1, ST, axis="z", mode="intersect")])]
    brass = [tor("rim", (0, cy, zf(R)), R-.003, .012, BR, m=22), tor("line", (0, cy, zf(.245)), .245, .0065, BR, m=22)]
    for i in range(10):
        brass.append(ball(f"rivet{i}", P(.272*cs(36*i+90), cy+.272*sn(36*i+90), zf(.272)+.002), .024, BRL))
    brass.append(on("centre", 0, 0, [cyl("base", [0, 0, .004], .078, .016, BR, axis="z", round=.3), tor("collar", (0, 0, .015), .066, .007, BRL, m=18),
                                     ball("boss", [0, 0, .016], [.086, .086, .072], BRL),
                                     *[ball(f"stud{i}", [r4(.058*cs(a)), r4(.058*sn(a)), .016], .024, BRL) for i, a in enumerate((45, 135, 225, 315))]]))
    for i, a in enumerate((40, 140, 220, 320)):
        brass.append(on(f"knob{i}", .172, a, [cyl("seat", [0, 0, .004], .047, .012, BR, axis="z", round=.3), ball("dome", [0, 0, .012], [.068, .068, .062], BRL)]))
    pad = [ball("pad", [0, cy, h-.024], [.20, .20, .03], "#a63a2b")]
    grips = []
    for s, x in enumerate((.085, -.085)):
        grips.append(spl(f"grip{s}", [(x, cy+.10, zf(.13)-.014, .012), (x*.85, cy+.055, h-.07, .014), (x*.85, cy-.055, h-.07, .014), (x, cy-.10, zf(.13)-.014, .012)], "#5a3320"))
    about = "Mass: a thin spherical steel dish standing upright facing +z, hollow behind. Added: a brass rolled rim, ten rivets, a line ring, a studded central boss and four full domed bosses set square to the curve so they stand proud; behind, a cushion and two leather grips."
    return about, tags("shield", ["dhal", "round shield", "buckler", "steel shield", "targe"], "held", {"Steel": M("steel", hollow=True), "Brass": M("brass", "polished", hollow=True), "Cloth": M("velvet"), "Leather": M("leather")},
                       setting=["palace", "battlefield"]), [L("Steel", plate, .42, 1), L("Brass", brass, .3, 1), L("Cloth", pad, .9), L("Leather", grips, .6)]

# ================================================================= charkha
@design("indian/props/tools/loom_spinning")
def charkha():
    W, WL, WD = "#8a4f2b", "#a9683a", "#5a301a"; ROPE, ST, BR = "#d8c28c", "#9a9fa5", "#b08d3f"
    cx, cy, R = -.22, .40, .29
    base = [bx("plank", -.50, .50, .055, .11, -.075, .075, W, .15),
            grp("foot", [bx("f", -.04, .04, 0, .062, -.21, .21, WD, .2), bx("cap", -.045, .045, .03, .068, .17, .22, WL, .3, mirror="z")], at=[-.43, 0, 0]),
            grp("foot2", [bx("f", -.04, .04, 0, .062, -.15, .15, WD, .2)], at=[.43, 0, 0])]
    for s in (1, -1):
        z = s*.115
        base += [bx(f"upr{s}", cx-.035, cx+.035, .03, cy+.055, z-.022, z+.022, W, .25), ball(f"knob{s}", [cx, cy+.075, z], [.056, .056, .05], WL),
                 bx(f"tie{s}", cx-.04, cx+.04, .06, .11, min(0, z), max(0, z), WD, .1),
                 spl(f"brace{s}", [(cx+.20, .09, s*.055, .017), (cx+.02, .24, z, .017)], WD)]
    sx = .36
    base += [bx("headblock", sx-.07, sx+.07, .10, .14, -.075, .075, WD, .25)]
    for s in (1, -1):
        base += [bx(f"post{s}", sx-.025, sx+.025, .12, .27, s*.05-.014, s*.05+.014, W, .3), ball(f"postk{s}", [sx, .275, s*.05], [.046, .036, .036], WL)]
    wheel = []
    for s in (1, -1):
        z = s*.058
        wheel += [ring_z("rim", cx, cy, z, R, R-.038, .024, WL), cyl("hub", [cx, cy, z], .052, .04, W, axis="z", round=.3)]
        for i in range(4):
            wheel.append(box(f"spoke{i}{s}", P(cx, cy, z), [2*(R-.02), .032, .02], W, round=.2, rotate=[0, 0, 45*i+(0 if s > 0 else 22.5)]))
    wheel += [cyl("barrel", [cx, cy, 0], .03, .16, WD, axis="z"),
              rod("axle", (cx, cy, -.15), (cx, cy, .175), .016, WD),
              rod("arm", (cx, cy, .165), (cx+.04, cy-.095, .165), .017, WD), rod("handle", (cx+.04, cy-.095, .155), (cx+.04, cy-.095, .245), .019, WL, .4)]
    n = 16; cords = []
    for i in range(n):
        a, a2 = 360*i/n, 360*(i+1)/n; s = 1 if i % 2 else -1; r = R-.008
        cords.append(rod(f"lace{i}", (cx+r*cs(a), cy+r*sn(a), s*.058), (cx+r*cs(a2), cy+r*sn(a2), -s*.058), .0105, ROPE, 0))
    spin = [rod("spindle", (sx, .235, -.09), (sx, .235, .21), .011, ST, .5), ball("tip", [sx, .235, .215], [.022, .022, .04], ST)]
    pul = [cyl("pulley", [sx, .235, 0], .04, .03, BR, axis="z", round=.3), ring_z("groove", sx, .235, 0, .048, .028, .012, BR)]
    # the drive cord: tangent from the big wheel to the little pulley
    dx, dy = sx-cx, .235-cy; d = math.hypot(dx, dy); base_a = math.degrees(math.atan2(dy, dx)); al = math.degrees(math.acos((R-.04)/d))
    drive = []
    for s in (1, -1):
        a = base_a+s*al
        drive.append(rod(f"cord{s}", (cx+(R-.004)*cs(a), cy+(R-.004)*sn(a), 0), (sx+.042*cs(a), .235+.042*sn(a), 0), .0105, ROPE, 0))
    about = "Mass: a charkha: a long plank on two cross feet, a big spoked double wheel between two braced uprights at one end, a spindle head at the other. The two wheel rims are laced across with a zigzag cord; a tangent drive cord runs to the spindle pulley; a crank handle on the front. No cotton or thread."
    tg = tags("spinning_wheel", ["charkha", "spinning wheel", "spindle wheel", "thread wheel", "gandhi wheel"], "ground",
              {"Wood": M("lumber", "carved"), "Wood_wheel": M("lumber"), "Rope_wheel": M("cotton"), "Rope": M("cotton"), "Metal": M("iron"), "Brass": M("brass")},
              parts={"wheel": {"layers": ["Wood_wheel", "Rope_wheel"], "joint": "spin", "pivot": P(cx, cy, 0), "axis": [0, 0, 1]},
                     "spindle": {"layers": ["Metal", "Brass"], "joint": "spin", "pivot": [sx, .235, 0], "axis": [0, 0, 1]}},
              setting=["home", "village", "workshop"])
    return about, tg, [L("Wood", base, .55), L("Wood_wheel", wheel, .55), L("Rope_wheel", cords, .9), L("Rope", drive, .9), L("Metal", spin, .35, 1), L("Brass", pul, .35, 1)]

def ring_z(n, x, y, z, ro, ri, t, c):
    return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=.15), cyl("i", [0, 0, 0], ri, t+.2, c, axis="z", mode="sub")], at=P(x, y, z))

# ================================================================= spice sacks
@design("indian/props/market/spice_sacks")
def sacks():
    J, JL, JD = "#b79562", "#cfae78", "#8a6c42"
    cloth, spices = [], {"Spice_red": [], "Spice_yellow": [], "Spice_brown": []}
    rng = random.Random(4)
    for k, (name, x, z, r, h, col, col2, peak) in enumerate((("Spice_red", -.385, -.05, .205, .40, "#b92d1d", "#92200f", .20), ("Spice_yellow", .02, .115, .215, .36, "#e3a214", "#c4820a", .22), ("Spice_brown", .40, -.075, .195, .44, "#87521f", "#63390f", .17))):
        g = [turn("body", [(r*.82, 0), (r*.98, .025), (r*1.08, h*.25), (r*1.05, h*.5), (r*.94, h*.75), (r*.92, h*.95), (r*.90, h)], J)]
        for i in range(5):
            a = rng.uniform(0, 360) if i > 1 else 40+i*100
            g.append(ball(f"slump{i}", P(r*.80*sn(a), rng.uniform(.07, h*.45), r*.80*cs(a)), [r*.75, h*rng.uniform(.4, .6), r*.75], J, blend=.045))
        for i in range(7):
            a = 51*i+rng.uniform(-12, 12)
            g.append(spl(f"fold{i}", [(r*1.11*sn(a), h*.66, r*1.11*cs(a), .006), (r*1.14*sn(a+7), h*.35, r*1.14*cs(a+7), .017), (r*1.04*sn(a+4), .03, r*1.04*cs(a+4), .006)], JD, mode="sub"))
        g.append(cyl("hollow", [0, h, 0], r*.83, .11, JD, mode="sub"))
        for j, (yy, rr, t, c) in enumerate(((h-.035, r*.96, .030, JL), (h+.006, r*.93, .028, J))):
            pts = [(rr*sn(a)*rng.uniform(.97, 1.04), yy+rng.uniform(-.009, .009), rr*cs(a)*rng.uniform(.97, 1.04), t) for a in range(0, 361, 30)]
            pts[-1] = pts[0]
            g.append(spl(f"roll{j}", pts, c, .006))
        g.append(spl("seam", [(0, h*.66, r*1.01, .007), (0, h*.3, r*1.13, .007), (0, .04, r*1.02, .007)], JD))
        cloth.append(grp(f"sack{k}", g, at=P(x, 0, z)))
        cone = [turn("heap", [(r*.88, h-.065), (r*.86, h-.01), (r*.70, h+peak*.30), (r*.48, h+peak*.62), (r*.29, h+peak*.85), (r*.15, h+peak*.96), (.001, h+peak)], col)]
        for i in range(5):
            a = 72*i+rng.uniform(-15, 15)
            cone.append(spl(f"slide{i}", [(r*.13*sn(a), h+peak*.91, r*.13*cs(a), .007), (r*.52*sn(a+6), h+peak*.47, r*.52*cs(a+6), .012), (r*.86*sn(a+12), h+.02, r*.86*cs(a+12), .007)], col2, mode="sub"))
        for i in range(11):
            a = rng.uniform(0, 360); t = rng.uniform(.08, .8); rr = r*.80*(1-t)
            cone.append(ball(f"crumb{i}", P(rr*sn(a), h+peak*t*.92-.01, rr*cs(a)), [.075, .055, .075], col if i % 3 else col2, blend=.025))
        spices[name] = [grp(f"cone{k}", cone, at=P(x, 0, z))]
    about = "Mass: three soft jute sacks standing touching, each bellied and slumped, with a two-turn rolled-down mouth. Cut: creases and the open mouth. Added: a side seam; in each a solid heap of spice (chili, turmeric, cumin) rising to a point, with small slide grooves."
    return about, tags("sack", ["spice sacks", "spices", "sacks of spice", "spice market", "bags of spices"], "ground",
                       {"Cloth": M("canvas", hollow=True), "Spice_red": M("food"), "Spice_yellow": M("food"), "Spice_brown": M("food")}, setting=["market", "shop"]), \
        [L("Cloth", cloth, .95)]+[L(n, s, .9) for n, s in spices.items()]

# ================================================================= market stall
@design("indian/props/market/market_stall_indian")
def stall():
    W, WL, WD = "#8a5b34", "#a9774a", "#5c3b22"; BM, BMD = "#b7a04e", "#8a762f"
    counter = [bx("top", -1.05, 1.05, .80, .87, -.12, .62, WL, .08),
               grp("legs", [bx("l", -.045, .045, 0, .82, -.045, .045, WD, .15)], at=[0, 0, .25], mirror="x", repeat=None) ]
    counter.pop()
    for x in (-.97, 0, .97):
        for z in (-.06, .54):
            counter.append(bx("leg", x-.045, x+.045, 0, .82, z-.045, z+.045, WD, .15))
    counter += [grp("front", [bx("plank", -1.0, 1.0, .16, .79, .555, .595, W),
                              box("joints", [0, .475, .60], [.018, .7, .03], WD, mode="sub", repeat=lin(9, 1, 1, .2, 0, 0))]),
                bx("rail_top", -1.02, 1.02, .73, .80, .58, .62, WD, .15), bx("rail_bot", -1.02, 1.02, .13, .21, .575, .615, WD, .15),
                bx("side", .955, .995, .16, .79, -.06, .56, W, mirror="x"), bx("shelf", -.97, .97, .30, .34, -.08, .55, WD)]
    for i, x in enumerate((-.69, 0, .69)):
        counter.append(grp(f"tray{i}", [bx("t", -.31, .31, -.01, .10, -.30, .30, WL, .06), bx("hollow", -.27, .27, .03, .2, -.26, .26, WD, mode="sub")], at=[x, .885, .28], rotate=[10, 0, 0]))
        counter.append(bx(f"wedge{i}", x-.28, x+.28, .86, .89, -.02, .06, WD))
    poles = []
    for x in (-1.12, 1.12):
        for z, top in ((-.62, 2.32), (.70, 2.02)):
            poles += [rod("pole", (x, 0, z), (x, top, z), .038, BM, .15)]
            poles += [cyl("node", [x, y, z], .047, .028, BMD, round=.4) for y in (.45, 1.05, 1.62)]
            poles.append(ball("cap", [x, top+.02, z], .09, BMD))
    for z, y in ((-.62, 2.24), (.70, 1.94)):
        poles.append(rod("beam", (-1.2, y, z), (1.2, y, z), .03, BM, .2))
    poles += [rod("side", (x, 2.24, -.62), (x, 1.94, .70), .03, BM, .2) for x in (-1.12, 1.12)]
    poles += [rod("counter_tie", (x, .55, -.62), (x, .55, .02), .026, BMD, .2) for x in (-1.0, 1.0)]
    poles += [rod("back_tie", (-1.12, .55, -.62), (1.12, .55, -.62), .026, BMD, .2)]
    # canopy: a sagging sheet built from strips along z
    CL1, CL2, CL3, CL4 = "#b23a2c", "#e0a026", "#2f6d68", "#e4d5b0"
    cloth, n = [], 8; z0, z1 = -.74, .84; y0, y1 = 2.30, 1.98
    ang = math.degrees(math.atan2(y0-y1, z1-z0)); ln = math.hypot(z1-z0, y0-y1)
    def yz(t, sag=.07): return y0+(y1-y0)*t-sag*math.sin(math.pi*t), z0+(z1-z0)*t
    for i in range(7):
        x = -1.23+i*.41; col = CL1 if i % 2 == 0 else CL4
        for k in range(n):
            (ya, za), (yb, zb) = yz(k/n), yz((k+1)/n)
            cloth.append(box(f"s{i}_{k}", P(x, (ya+yb)/2+.02, (za+zb)/2), P(.415, .034, math.hypot(zb-za, yb-ya)+.012), col, round=.2, rotate=[r4(math.degrees(math.atan2(ya-yb, zb-za))), 0, 0]))
        cloth.append(box(f"val{i}", P(x, y1-.06, z1+.012), [.405, .15, .03], col, round=.1))
        cloth.append(cyl(f"scal{i}", P(x, y1-.13, z1+.012), .165 if False else .15, .03, col, axis="z"))
    cloth = [c for c in cloth if not c["name"].startswith("scal")]
    for i in range(7):
        x = -1.23+i*.41; col = CL1 if i % 2 == 0 else CL4
        cloth.append(box(f"tip{i}", P(x, y1-.135, z1+.012), [.27, .27, .03], col, rotate=[0, 0, 45]))
    for i, (x, t, col, sz, rz) in enumerate(((-.78, .30, CL2, .34, 12), (.45, .62, CL3, .38, -9), (.86, .22, CL2, .26, 24), (-.25, .78, CL3, .24, 30))):
        y, z = yz(t)
        k = math.degrees(math.atan2(yz(t-.05)[0]-yz(t+.05)[0], .1*(z1-z0)))
        cloth.append(grp(f"patch{i}", [box("p", [0, 0, 0], [sz, .034, sz*.8], col, rotate=[0, rz, 0])], at=P(x, y+.035, z), rotate=[r4(k), 0, 0]))
    about = "Mass: a bare bazaar stall: a plank counter on six legs with a shelf and three tipped empty wooden trays, four bamboo poles with nodes, tied by rails, carrying a sagging striped canvas roof with a pointed valance and four sewn patches. No goods."
    return about, tags("market_stall", ["bazaar stall", "stall", "street stall", "market booth", "vendor stand"], "ground",
                       {"Wood": M("lumber", hollow=True), "Bamboo": M("bamboo", hollow=True), "Cloth": M("canvas", condition=["patched"])}, setting=["market", "street", "town"]), \
        [L("Wood", counter, .65), L("Bamboo", poles, .5), L("Cloth", cloth, .9)]

# ================================================================= Nubian pyramid
@design("african/architecture/buildings/pyramid_nubian")
def pyramid():
    S1, S2, S3, SD = "#c98d55", "#bd7f4a", "#d69c63", "#8a5831"
    H, hw0, hw1, zc = 5.6, 1.85, .30, -.75
    n = 17; ch = H/n; rng = random.Random(9); b = []
    b.append(bx("plinth", -2.1, 2.1, 0, .28, zc-2.1, zc+2.1, S2, .03))
    for i in range(n):
        y = .26+i*ch; w = hw0+(hw1-hw0)*i/(n-1)
        col = (S1, S2, S3)[i % 3]
        b.append(bx(f"course{i}", -w, w, y, y+ch+.012, zc-w, zc+w, col, .02))
        # worn edge stones
        for j in range(2 if i < n-3 else 0):
            s = rng.choice((-1, 1)); u = rng.uniform(-.8, .8)*w
            p = (u, y+ch, zc+s*w) if j else (s*w, y+ch, zc+u)
            b.append(ball(f"chip{i}_{j}", P(*p), [rng.uniform(.22, .45), rng.uniform(.14, .24), rng.uniform(.22, .45)], SD, mode="sub"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.append(rod(f"arris{sx}{sz}", (sx*(hw0-.01), .25, zc+sz*(hw0-.01)), (sx*(hw1-.01), H-.02, zc+sz*(hw1-.01)), .085, S3, .2))
    top = .26+H
    b.append(bx("capstone", -.24, .24, top-.02, top+.30, zc-.24, zc+.24, S1, .06))
    b.append(box("cap_break", [.22, top+.36, zc+.1], [.45, .25, .6], SD, mode="sub", rotate=[0, 20, 28]))
    # offering chapel with a pylon
    zf = zc+hw0  # front face of the pyramid foot
    b.append(bx("floor", -1.55, 1.55, 0, .16, zf-.1, zf+1.75, S2, .03))
    b.append(grp("chapel", [bx("room", -.66, .66, .1, 1.50, zf-.45, zf+1.0, S1, .02), bx("roof", -.73, .73, 1.48, 1.62, zf-.5, zf+1.05, S2, .15)]))
    zp = zf+1.20
    for s in (-1, 1):
        tw = []
        tw.append(bx("body", -.55, .55, .1, 2.10, -.22, .22, S3))
        tw.append(box("batter_o", [s*.72, 1.1, 0], [.34, 2.6, 1], SD, mode="sub", rotate=[0, 0, s*6]))
        tw.append(box("batter_f", [0, 1.1, .33], [2, 2.6, .22], S2, mode="sub", rotate=[-4, 0, 0]))
        tw.append(box("batter_b", [0, 1.1, -.33], [2, 2.6, .22], S2, mode="sub", rotate=[4, 0, 0]))
        tw.append(box("courses", [0, 1.1, 0], [2, .018, 1], SD, mode="seam", blend=.018, repeat=lin(1, 6, 1, 0, .29, 0)))
        tw.append(rod("torus", (-.53*1, 2.10, .12), (.50*1, 2.10, .12), .055, S2))
        tw.append(bx("cornice", -.56, .56, 2.13, 2.30, -.23, .23, S1, .1))
        tw.append(bx("panel", -.20, .20, .75, 1.65, .17, .30, SD, mode="sub"))
        tw.append(bx("figure", -.07, .07, .80, 1.42, .09, .185, S2, .2))
        tw.append(ball("head", [0, 1.50, .14], [.15, .16, .09], S2))
        b.append(grp(f"pylon{s}", tw, at=P(s*.88, 0, zp)))
    b.append(bx("jambs", -.40, .40, .1, 1.45, zp-.20, zp+.14, S2, .02))
    b.append(bx("lintel", -.46, .46, 1.44, 1.66, zp-.22, zp+.20, S3, .08))
    b.append(bx("door", -.25, .25, .15, 1.34, zf+.35, zp+.5, "#4a2c17", mode="sub"))
    b.append(cyl("sundisc", [0, 1.56, zp+.19], .085, .06, "#8a5831", axis="z"))
    b.append(bx("step", -.45, .45, 0, .09, zf+1.7, zf+2.0, S1, .08))
    about = "Mass: a tall steep Nubian pyramid of seventeen sandstone courses with smooth corner rolls, a broken capstone, on a plinth; in front an offering chapel with a two-tower battered pylon, cornices, sunk panels with a standing relief figure and a deep doorway."
    return about, tags("pyramid", ["nubian pyramid", "meroe pyramid", "tomb", "steep pyramid", "monument"], "ground", {"Stone": M("sandstone", condition=["weathered"], hollow=True)}, setting=["desert", "ruins", "graveyard"]), [L("Stone", b, .9)]

def thatch_roof(W, D, H, y0, z0):
    """Straight hipped thatch: a block shaved by four slopes, course lines, a ridge roll and a ragged eave."""
    T, TD, TL = "#c29a52", "#96722f", "#d3ad63"
    hw, hd = W/2, D/2; rz, rx = .14, W/2-1.0; e = .16
    g = [bx("block", -hw, hw, 0, H, -hd, hd, T)]
    a = math.atan((H-e)/(hd-rz)); mz, my = (hd+rz)/2, (H+e)/2
    g.append(box("slope_z", P(0, my+math.cos(a), mz+math.sin(a)), [W+2, 2, 4], TL, mode="sub", rotate=[r4(math.degrees(a)), 0, 0], mirror="z"))
    b = math.atan((H-e)/(hw-rx)); mx = (hw+rx)/2
    g.append(box("slope_x", P(mx+math.sin(b), my+math.cos(b), 0), [4, 2, D+2], T, mode="sub", rotate=[0, 0, r4(-math.degrees(b))], mirror="x"))
    g.append(box("courses", [0, .28, 0], [W+1, .115, D+1], TD, mode="seam", blend=.035, repeat=lin(1, 4, 1, 0, .23, 0)))
    out = [grp("roof", g, at=[0, y0, z0]), rod("ridge", (-rx-.1, y0+H, z0), (rx+.1, y0+H, z0), .13, TD, .5)]
    out += [cyl(f"tie", [0, y0+H, z0], .16, .08, TL, axis="x", repeat=None) for i in ()]
    out += [grp("tufts_z", [cyl("t", [0, y0+.04, hd-.04], .075, .2, TD, round=.3, rotate=[-20, 0, 0])], at=[0, 0, z0], repeat=None) for i in ()]
    n = int(W/.19)
    for i in range(n):
        x = -hw+.1+i*(W-.2)/(n-1)
        for s in (1, -1):
            out.append(cyl(f"tuft{i}{s}", P(x, y0+.035-.025*(i % 3), z0+s*(hd-.06)), .085, .17+.035*(i % 2), T if i % 2 else TD, round=.35))
    for i in range(1, int(D/.19)):
        z = z0-hd+i*.19
        for s in (1, -1):
            out.append(cyl(f"side{i}{s}", P(s*(hw-.06), y0+.035-.025*(i % 3), z), .085, .17+.035*(i % 2), T if i % 2 else TD, round=.35))
    return out

# ================================================================= Ndebele homestead
@design("african/architecture/buildings/house_painted_ndebele")
def ndebele():
    WH, WH2, BLK = "#e8e0cc", "#d8cdb4", "#26231f"; RED, BLU, YEL, GRN = "#b5392b", "#2f5f9e", "#dfa52a", "#3d7a4a"
    walls, paint, wood, thatch, floor = [], [], [], [], []
    def blk(n, x0, x1, y0, y1, z0, z1, c=WH, rd=.04): walls.append(bx(n, x0, x1, y0, y1, z0, z1, c, rd))
    def motif(n, x, y, z, w, h, col, face="z"):
        """A black-lined colour rectangle proud of a wall face at z (facing +z)."""
        paint.append(bx(n+"k", x-w/2, x+w/2, y-h/2, y+h/2, z-.03, z+.028, BLK, 0))
        paint.append(bx(n+"c", x-w/2+.055, x+w/2-.055, y-h/2+.055, y+h/2-.055, z-.02, z+.048, col, 0))
    def diamond(n, x, y, z, s, col):
        paint.append(box(n+"k", P(x, y, z), [s, s, .056], BLK, rotate=[0, 0, 45]))
        paint.append(box(n+"c", P(x, y, z+.012), [s-.11, s-.11, .072], col, rotate=[0, 0, 45]))
    # platform
    floor.append(bx("floor", -3.05, 3.05, 0, .16, -2.3, 2.35, "#a5693f", .06))
    # house
    hf = -.20
    blk("house", -2.2, 2.2, .14, 2.45, -2.1, hf)
    walls.append(bx("door_cut", -.45, .45, .16, 1.95, hf-.35, hf+.3, "#4a3322", mode="sub"))
    for x in (-1.45, 1.45):
        walls.append(bx("win_cut", x-.30, x+.30, 1.05, 1.65, hf-.25, hf+.3, "#4a3322", mode="sub"))
    # stepped gable parapet over the door
    for i, (hw, y0, y1) in enumerate(((1.0, 2.40, 2.80), (.68, 2.78, 3.12), (.34, 3.10, 3.42))):
        blk(f"gable{i}", -hw, hw, y0, y1, hf-.26, hf+.02)
        motif(f"gm{i}", 0, (y0+y1)/2+.01, hf+.02, hw*2-.12, y1-y0-.04, (RED, BLU, YEL)[i])
    wood.append(bx("door", -.47, .47, .15, 1.96, hf-.19, hf-.12, "#7a4a2c", .02))
    wood.append(box("boards", [0, 1.0, hf-.11], [.02, 1.9, .04], "#4a2f20", mode="sub", repeat=lin(4, 1, 1, .2, 0, 0)))
    wood.append(ball("knob", [.28, 1.0, hf-.09], .09, "#2b2b2b"))
    for x in (-1.45, 1.45):
        wood += [bx("wframe_v", x-.025, x+.025, 1.04, 1.66, hf-.18, hf-.12, "#4a2f20"), bx("wframe_h", x-.31, x+.31, 1.32, 1.38, hf-.18, hf-.12, "#4a2f20")]
        for n, (x0, x1, y0, y1) in enumerate(((x-.42, x+.42, 1.64, 1.80), (x-.42, x+.42, .90, 1.06), (x-.42, x-.29, 1.04, 1.66), (x+.29, x+.42, 1.04, 1.66))):
            paint.append(bx(f"sur{x}{n}", x0, x1, y0, y1, hf-.03, hf+.04, BLK))
        motif(f"under{x}", x, .53, hf, 1.0, .52, GRN if x < 0 else RED)
        diamond(f"dia{x}", x, 2.12, hf, .36, YEL)
    paint += [bx("door_l", -.62, -.47, .16, 2.1, hf-.03, hf+.035, BLU), bx("door_r", .47, .62, .16, 2.1, hf-.03, hf+.035, BLU), bx("door_t", -.62, .62, 1.96, 2.12, hf-.03, hf+.045, BLK)]
    for s in (-1, 1):
        motif(f"corner{s}", s*2.04, 1.25, hf, .26, 1.95, BLU if s < 0 else YEL)
        motif(f"mid{s}", s*.84, 1.0, hf, .34, 1.3, RED if s < 0 else GRN)
    paint.append(bx("band", -2.2, 2.2, 2.34, 2.45, hf-.03, hf+.035, BLK))
    paint.append(bx("base_band", .62, 2.2, .14, .25, hf-.03, hf+.035, BLK, mirror="x"))
    for i, (x, w, col) in enumerate(((-1.45, .8, BLU), (0, 1.0, RED), (1.45, .8, GRN))):
        paint.append(bx(f"backk{i}", x-w/2, x+w/2, .55, 1.65, -2.128, -2.07, BLK)); paint.append(bx(f"backc{i}", x-w/2+.055, x+w/2-.055, .605, 1.595, -2.148, -2.08, col))
    paint.append(grp("side_motif", [bx("k", 2.17, 2.228, .55, 1.65, -1.55, -.75, BLK), bx("c", 2.18, 2.248, .605, 1.595, -1.495, -.805, YEL)], mirror="x"))
    paint += [bx("back_top", -2.2, 2.2, 2.05, 2.16, -2.135, -2.07, BLK), bx("side_top", 2.17, 2.235, 2.05, 2.16, -2.1, -.2, BLK, mirror="x")]
    thatch += thatch_roof(4.9, 2.34, 1.0, 2.38, -1.17)
    # courtyard walls with a gate
    zf = 2.1
    for s in (-1, 1):
        x = lambda a, b: (min(s*a, s*b), max(s*a, s*b))
        blk(f"front{s}", *x(.70, 2.85), .14, 1.05, zf-.26, zf)
        blk(f"side{s}", *x(2.62, 2.85), .14, .90, hf-.3, zf-.1)
        blk(f"pier{s}", *x(.62, 1.02), .14, 1.55, zf-.32, zf+.04)
        blk(f"pcap{s}", *x(.70, .94), 1.52, 1.80, zf-.27, zf-.01)
        blk(f"end{s}", *x(2.52, 2.92), .14, 1.30, zf-.32, zf+.04)
        blk(f"ecap{s}", *x(2.60, 2.84), 1.27, 1.52, zf-.27, zf-.01)
        motif(f"fm{s}", s*1.45, .62, zf, .66, .66, RED if s < 0 else BLU)
        diamond(f"fd{s}", s*2.16, .62, zf, .48, YEL if s < 0 else GRN)
        motif(f"pm{s}", s*.82, .85, zf+.04, .30, 1.1, YEL)
        motif(f"em{s}", s*2.72, .75, zf+.04, .30, .9, GRN if s < 0 else RED)
        paint.append(bx(f"cop{s}", *x(1.0, 2.55), 1.0, 1.08, zf-.29, zf+.035, BLK))
    about = "Mass: a painted Ndebele-style homestead: a white plastered house with a stepped gable over a deep plank door and two windows under a thatched hip roof, and a low courtyard wall with stepped gate piers, all on a beaten earth floor. Added: bold black-lined geometric colour shapes on the walls and piers."
    return about, tags("house", ["ndebele house", "painted house", "homestead", "village house", "painted hut"], "ground",
                       {"Plaster": M("plaster", "whitewashed", hollow=True), "Plaster_paint": M("plaster", "painted", hollow=True), "Wood": M("lumber"), "Thatch": M("thatch", hollow=True), "Earth": M("clay", hollow=True)}, setting=["village", "home"]), \
        [L("Plaster", walls, .9), L("Plaster_paint", paint, .75), L("Wood", wood, .65), L("Thatch", thatch, .95), L("Earth", floor, .95)]

# ================================================================= dugout canoe
@design("african/props/vehicles/canoe_dugout_plain")
def canoe():
    W, WL, WD = "#8a5530", "#b07a48", "#5f3820"
    pts = [(-2.05, .44, .035), (-1.75, .37, .12), (-1.15, .30, .26), (0, .295, .30), (1.15, .30, .27), (1.75, .37, .12), (2.10, .46, .035)]
    hull = [spl("hull", [(x, y, 0, r) for x, y, r in pts], W),
            spl("hollow", [(-1.62, .46, 0, .06), (-1.15, .39, 0, .21), (0, .385, 0, .25), (1.15, .39, 0, .215), (1.62, .46, 0, .06)], WL, mode="sub"),
            box("sheer", [0, .92, 0], [5, .94, 1.4], WL, mode="sub"),
            box("keel_flat", [0, -.2, 0], [5, .43, 1.4], WD, mode="sub")]
    rng = random.Random(2)
    for i in range(22):
        x = -1.55+i*.148; s = 1 if i % 2 else -1; a = rng.uniform(.35, .75)
        r = .30 if abs(x) < 1.15 else .30-(abs(x)-1.15)*.28
        hull.append(ball(f"adze{i}", P(x, .30-r*math.sin(a)*.9, s*(r*math.cos(a)+.085)), [.30, .20, .20], W, mode="sub"))
    hull += [spl("gunwale", [(-1.90, .455, 0, .024), (-1.45, .452, .165, .028), (-.8, .45, .268, .028), (0, .45, .278, .028), (.8, .45, .268, .028), (1.45, .452, .17, .028), (1.92, .455, 0, .024)], WD, mirror="z"),
             bx("seat", -.12, .14, .355, .415, -.29, .29, WL, .15),
             bx("thwart_a", -1.08, -.96, .36, .41, -.27, .27, WD, .2), bx("thwart_b", 1.0, 1.12, .36, .41, -.27, .27, WD, .2),
             bx("bow_deck", 1.55, 1.92, .40, .455, -.10, .10, WL, .25), bx("stern_deck", -1.88, -1.55, .39, .445, -.095, .095, WL, .25)]
    about = "Mass: a long river dugout hollowed from one log, thick middle tapering to raised narrow ends, flat keel. Cut: the hollow, the sheer line, rows of adze scoops along both flanks. Added: rounded gunwales, a seat plank, two thwarts and small end decks. No paddle or basket."
    return about, tags("canoe", ["dugout", "pirogue", "river boat", "log boat", "boat"], "water", {"Wood": M("log", "carved", hollow=True)}, setting=["harbour", "village"]), [L("Wood", hull, .75)]

# ================================================================= iron furnace
@design("african/props/workshop/bellows_furnace")
def furnace():
    C, CL_, CD, DK = "#b0673a", "#c27b4a", "#86492a", "#2e1a10"
    fx = -.32
    clay = [turn("shaft", [(.50, 0), (.52, .08), (.49, .35), (.43, .70), (.35, 1.10), (.27, 1.45), (.24, 1.62), (.27, 1.74)], C, at=(fx, 0, 0))]
    for i, (y, r) in enumerate(((.55, .46), (1.05, .365), (1.48, .268))):
        clay.append(tor(f"band{i}", (fx, y, 0), r, .032, CD, rot=(90, 0, 0), m=20))
    clay.append(tor("lip", (fx, 1.73, 0), .25, .05, CL_, rot=(90, 0, 0), m=20))
    clay.append(turn("bore", [(.001, .14), (.30, .18), (.28, .6), (.18, 1.3), (.16, 1.62), (.215, 1.80)], DK, at=(fx, 0, 0), mode="sub"))
    clay.append(grp("arch_frame", [bx("j", -.20, .20, 0, .34, -.1, .06, CL_, .1), cyl("h", [0, .33, -.02], .20, .16, CL_, axis="z")], at=P(fx, 0, .50)))
    clay.append(grp("hearth", [bx("o", -.125, .125, .07, .31, -.55, .3, DK), cyl("oh", [0, .31, -.125], .125, .85, DK, axis="z")], at=P(fx, 0, .50), mode="sub"))
    rng = random.Random(8)
    for i in range(8):
        a = rng.uniform(0, 360); y = rng.uniform(.3, 1.3); r = .50-.19*y
        clay.append(ball(f"lump{i}", P(fx+(r-.035)*sn(a), y, (r-.035)*cs(a)), [.2, .15, .2], C, blend=.05))
    clay.append(spl("crack", [(fx+.30, .95, .27, .011), (fx+.33, .75, .29, .013), (fx+.31, .62, .33, .009)], CD, mode="sub"))
    pipes, pots, skins, sticks = [], [], [], []
    for k, (px, pz) in enumerate(((.68, .30), (.64, -.32))):
        pipes.append(spl(f"tuyere{k}", [(fx+.34, .17, pz*.35, .075), ((fx+px)/2+.12, .15, pz*.8, .062), (px-.15, .16, pz, .055)], CD))
        pots.append(grp(f"pot{k}", [turn("p", [(.17, 0), (.23, .05), (.255, .14), (.24, .23), (.21, .28), (.225, .31)], CL_),
                                    cyl("in", [0, .30, 0], .175, .26, DK, mode="sub"), tor("lip", (0, .31, 0), .20, .03, C, rot=(90, 0, 0), m=16),
                                    tor("cord", (0, .235, 0), .238, .018, CD, rot=(90, 0, 0), m=16)], at=P(px, 0, pz)))
        lift = .52 if k == 0 else .40
        skin = [turn("dome", [(.215, .295), (.218, .325), (.19, lift-.06), (.11, lift-.01), (.001, lift)], "#c9a876")]
        for i in range(6):
            a = 60*i+15
            skin.append(spl(f"pleat{i}", [(.215*sn(a), .33, .215*cs(a), .011), (.11*sn(a), lift-.012, .11*cs(a), .008)], "#8f6d42", mode="sub"))
        skin.append(cyl("tie", [0, lift, 0], .05, .045, "#7a4527", round=.3))
        skins.append(L(f"Leather_bellows{k+1}", [grp("s", skin, at=P(px, 0, pz))], .8))
        sticks.append(L(f"Wood_bellows{k+1}", [rod("stick", (px, lift, pz), (px+.04, 1.02 if k == 0 else .88, pz), .028, "#7a4a2c"),
                                                ball("knob", [px+.04, 1.02 if k == 0 else .88, pz], .085, "#5a3520")], .6))
    lay = [L("Clay", clay, .95), L("Clay_pipes", pipes, .95), L("Terracotta", pots, .85)]+skins+sticks
    about = "Mass: a tall bellied clay smelting shaft with reinforcing bands, hollow from hearth to mouth, beside two pot bellows with tied pleated leather skins and push sticks, joined to it by clay air pipes. Cut: the arched hearth opening, the bore, a crack. Unlit: fire socket in the hearth, smoke at the top."
    tl = {"Clay": M("clay", hollow=True), "Clay_pipes": M("clay", hollow=True), "Terracotta": M("terracotta", hollow=True)}
    parts = {}
    for k, pz in ((1, .30), (2, -.32)):
        tl[f"Leather_bellows{k}"] = M("leather", hollow=True); tl[f"Wood_bellows{k}"] = M("lumber")
        parts[f"bellows{k}"] = {"layers": [f"Leather_bellows{k}", f"Wood_bellows{k}"], "joint": "slide", "pivot": [.68 if k == 1 else .64, .3, pz], "axis": [0, 1, 0]}
    return about, tags("furnace", ["iron furnace", "smelting furnace", "bloomery", "clay furnace", "forge"], "ground", tl, parts=parts,
                       sockets={"fire": sock("fire", [fx, .16, .28], .2), "smoke": sock("smoke", [fx, 1.76, 0], .3)}, setting=["workshop", "village"]), lay

# ================================================================= dye pits
@design("african/props/workshop/dye_pits")
def dye_pits():
    C, CL_, CD, IND, INDD = "#b4784a", "#c98e5c", "#8b5a36", "#2b4677", "#182a52"
    clay, stain, wood, rope = [], [], [], []
    pits = ((-.80, .28), (.80, .28), (0, -.72))
    rng = random.Random(5); socks = {}
    for k, (x, z) in enumerate(pits):
        g = [turn("rim", [(.70, 0), (.69, .06), (.62, .17), (.585, .30), (.56, .37), (.49, .39)], C)]
        for i in range(9):
            a = 40*i+rng.uniform(-10, 10)
            g.append(ball(f"lump{i}", P(.53*sn(a), .335+rng.uniform(-.012, .012), .53*cs(a)), [.27, .12, .27], CL_ if i % 3 else C, blend=.05))
        g.append(turn("pit", [(.001, .07), (.36, .09), (.42, .2), (.44, .34), (.47, .6)], IND, mode="sub"))
        g.append(tor("splash", (0, .345, 0), .448, .018, IND, rot=(90, 0, 0), m=20))
        for i in range(3):
            a = rng.uniform(0, 360)
            g.append(spl(f"drip{i}", [(.50*sn(a), .40, .50*cs(a), .032), (.61*sn(a+4), .26, .61*cs(a+4), .022), (.67*sn(a+6), .09, .67*cs(a+6), .012)], INDD))
        clay.append(grp(f"pit{k}", g, at=P(x, 0, z)))
        socks[f"dye_{k+1}"] = sock("ink", [x, .24, z], .84)
    for x in (-1.50, 1.50):
        z = -.45
        wood += [rod("post", (x, 0, z), (x, 1.45, z), .07, "#7a4f2e", .15),
                 rod("fork_a", (x, 1.35, z), (x, 1.66, z+.13), .048, "#7a4f2e"), rod("fork_b", (x, 1.35, z), (x, 1.66, z-.13), .048, "#7a4f2e")]
        clay.append(ball(f"foot{x}", P(x, .03, z), [.34, .18, .34], CD))
        clay.append(rod("tie", (x, .05, z), (x*.72, .12, -.1 if False else z+.45), .10, CD, .5))
        rope.append(tor("lash", (x, 1.47, z), .075, .02, "#b0905c", rot=(90, 0, 0), m=12))
    wood.append(rod("pole", (-1.68, 1.485, -.45), (1.68, 1.485, -.45), .052, "#9a6a40", .15))
    wood += [rod("paddle", (.25, .10, -.72), (.72, 1.02, -.92), .035, "#9a6a40")] if False else []
    about = "Mass: three round raised clay dye-pit rims built touching in a cluster, lumpy and hand-smoothed, with a drying pole on two forked posts behind. Cut: the deep empty pits, stained indigo inside. Added: indigo drip runs, rope lashings. Dye sockets in the pits; no cloths."
    return about, tags("dye_pit", ["indigo dye pits", "dye vats", "dyeing pits", "indigo", "dye works"], "ground",
                       {"Clay": M("clay", hollow=True), "Wood": M("log"), "Rope": M("rope")}, sockets=socks, setting=["workshop", "village"]), \
        [L("Clay", clay, .95), L("Wood", wood, .75), L("Rope", rope, .9)]

if (pathlib.Path(__file__).parent/"sh35b.py").exists():
    exec((pathlib.Path(__file__).parent/"sh35b.py").read_text(encoding="utf-8"))

def main(args):
    mine = ROOT/"_scratch/sh35/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in args or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t])
    mine.write_text(json.dumps(nums))

if __name__ == "__main__":
    main(sys.argv[1:])
