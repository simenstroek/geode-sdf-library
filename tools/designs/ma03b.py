"""Maori batch 3, part 2 (imported by ma03.py)."""
import math, random
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from he01 import spl
from he02 import spiral, smooth
from ma01 import lathe
from fn02 import wrap
from na05 import twist, tube
from ma03 import tags, M, seg, r4, RP, RP2, CARVED
from ma02 import checks

def turned(n, prof, c, **k): return lathe(n, [0, 0, 0], prof, c, **k)
def catmull(pts, m):
    """(y, r) control points -> a smooth lathe profile [r, y]."""
    q = smooth([(y, r) for y, r in pts], m); out = []
    for y, r in q:
        if not out or y > out[-1][1]+.002: out.append([r4(max(r, 0)), r4(y)])
    if len(out) > 22: out = [out[round(i*(len(out)-1)/21)] for i in range(22)]
    return out
def path3(n, pts, r, c): return grp(n, [seg(f"s{i}", p, q, r, c, 1) for i, (p, q) in enumerate(zip(pts, pts[1:]))])
def around(R, pts, off=0):
    """(angle deg, y) on a turned surface of radius R(y) -> 3D points."""
    out = []
    for a, y in pts:
        r = R(y)+off; out.append((r*math.sin(math.radians(a)), y, r*math.cos(math.radians(a))))
    return out
def interp(prof):
    def R(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[-1][0] if y > prof[-1][1] else prof[0][0]
    return R

def scraper():
    W, WD, FE, FE2 = "#9c603a", "#3c2012", "#c6cacf", "#9ea3a9"
    hp = [[0, .205], [.024, .208], [.028, .222], [.025, .234], [.022, .245], [.028, .285], [.034, .335], [.033, .365], [.024, .383], [0, .390]]
    handle = [turned("grip", hp, W), cyl("collar", [0, .215, 0], .030, .022, W, round=.4), cyl("eye", [0, .352, 0], .0095, .2, WD, axis="z", mode="sub"),
              cyl("groove", [0, .232, 0], .05, .005, WD, mode="seam", blend=.004)]
    out = [(0, .004), (.062, .006), (.066, .020), (.055, .07), (.040, .12), (.022, .148), (.014, .165)]
    # the scoop: a flared half-round dish, open to +z, narrowing into the tang
    def cone(n, rs, off, c, **k): return lathe(n, [0, 0, off], [[r, y] for r, y in rs], c, **k)
    dish = grp("Dish", [cone("outer", [[.066, 0], [.064, .025], [.052, .07], [.036, .12], [.022, .15], [.015, .175]], 0, FE),
                        cone("inner", [[.062, -.02], [.056, .025], [.044, .07], [.028, .12], [.010, .145]], .016, FE2, mode="sub"),
                        box("front", [0, .1, .20+.022], [.4, .4, .40], FE2, mode="sub"),
                        cyl("lip", [0, .080, 0], .080, .2, FE, axis="z", mode="intersect")])
    blade = [dish, cyl("tang", [0, .19, 0], .013, .06, FE, round=.3)]
    about = "Mass: a turned wooden handle above a flared, hollow scoop blade narrowing into a tang. Cut: the hollow of the blade, a curved cutting edge, the hanging hole, a ring groove. Added: a collar. Mirror x."
    tg = tags("scraper", ["handled scraper", "flax scraper", "scoop", "hide scraper", "hand tool"], {"Wood": M("lumber", finish=["polished"]), "Metal": M("iron")}, mount="held")
    return about, tg, [L("Wood", handle, .45), L("Metal", blade, .4, .6)]

def pounder_patu_muka():
    ST, PK = "#aeb0a6", "#8e9088"
    pts = [(0, 0), (.004, .070), (.016, .120), (.042, .140), (.085, .132), (.140, .098), (.210, .062), (.290, .048), (.360, .044), (.395, .050), (.420, .068), (.455, .074), (.488, .058), (.505, .028), (.510, 0)]
    prof = [[r, y] for y, r in pts]
    fine = []
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]): fine.append([r0, y0])
    fine.append(prof[-1]); R = interp(fine)
    body = [turned("body", fine, ST)]
    rng = random.Random(5); pits = []
    for i in range(110):
        y = rng.uniform(.012, .30) if i % 4 else rng.uniform(.3, .50); a = i*137.5
        d = rng.uniform(.045, .065); pits.append(ball(f"pit{i}", around(R, [(a, y)], d*.5-.0028)[0], d, PK))
    body.append(grp("peck", pits, mode="sub"))
    about = "Mass: one turned stone, a domed knob over a slim waist flaring to a heavy bell base with a rounded working face. Cut: shallow pecked dimples all over. Round about its axis."
    tg = tags("pounder", ["patu muka", "stone pounder", "flax beater", "pestle", "muller"], {"Stone": M("stone")}, mount="surface", scale=2)
    return about, tg, [L("Stone", body, .85)]

def fire_sticks():
    W, W2, W3 = "#9a6a42", "#b98d5a", "#6e4528"
    def stick(n, p, q, r, c):
        return [seg(n, p, q, r, c, .35)]
    def lerp(p, q, t): return tuple(p[i]+(q[i]-p[i])*t for i in range(3))
    a0, a1 = (-.120, .012, .0), (.052, .410, .0); b0, b1 = (.120, .012, .030), (-.052, .390, .030)
    body = stick("hearth", a0, a1, .024, W)+stick("drill", b0, b1, .017, W2)
    body += [spl("knot", [(*lerp(a0, a1, .26), .016), (*lerp(a0, a1, .36), .025), (*lerp(a0, a1, .42), .014)], W3)]
    body += [cyl("end", [a1[0], a1[1], 0], .011, .03, W3, axis="z", mode="sub", rotate=None) if False else ball("notch", (lerp(a0, a1, .55)[0]-.020, lerp(a0, a1, .55)[1]+.009, .018), .030, W3, mode="sub")]
    cord, twigs = [], []
    for i, (p, q, t, r, side) in enumerate(((a0, a1, .74, .024, -1), (b0, b1, .76, .017, 1))):
        m = lerp(p, q, t); lo, hi = lerp(p, q, t-.075), lerp(p, q, t+.075)
        cord.append(wrap(f"lash{i}", (lo[0], lo[1]), (hi[0], hi[1]), r+.010, RP, .0125, z=m[2]))
        x, y, z = m
        twigs += [spl(f"twig{i}a", [(x+side*.008, y-.035, z, .0115), (x+side*.038, y+.000, z, .0110), (x+side*.050, y+.045, z, .0105), (x+side*.072, y+.066, z, .0101)], W3),
                  spl(f"twig{i}b", [(x+side*.038, y+.000, z, .0105), (x+side*.078, y-.004, z, .0101), (x+side*.092, y+.016, z, .0101)], W3)]
    about = "Mass: a thick hearth stick and a slimmer drill stick crossed. Cut: the burn notch. Added: a knot, two flax lashings each binding a forked twig. Not symmetric."
    tg = tags("fire_sticks", ["fire starter", "kaunoti", "friction sticks", "fire drill", "firelighting kit"], {"Wood": M("lumber"), "Rope": M("rope")}, mount="ground")
    return about, tg, [L("Wood", [grp("w", body), *twigs], .7), L("Rope", cord, .9)]

def mat_flax():
    A, B, DK = "#d9bf7c", "#bb9c5c", "#8f7440"
    hw, z0, z1, R = .42, -.36, .50, .115
    sheet = [box("base", [0, .009, (z0+z1)/2], [2*hw, .018, z1-z0], DK),
             grp("plait", [checks("face", 2*hw, z1-z0, .068, (A, B), t=.018)], at=[0, .022, (z0+z1)/2], rotate=[-90, 0, 0]),
             box("hem", [0, .020, z1-.015], [2*hw+.01, .030, .045], A, round=.4)]
    n = 24; rng = random.Random(2)
    fringe = [seg(f"fr{i}", (-hw+.018+i*(2*hw-.036)/(n-1), .014, z1-.02), (-hw+.018+i*(2*hw-.036)/(n-1)+rng.uniform(-.015, .015), .014, z1+rng.uniform(.10, .15)), .014, A if i % 2 else B, .6) for i in range(n)]
    cz = z0
    roll = [cyl("drum", [0, R, cz], R, 2*hw+.02, A, axis="x", round=.08),
            grp("lines", [box("s", [0, 0, 0], [.006, .9, .9], DK, repeat=lin(17, 1, 1, .066, 0, 0))], at=[0, R, cz], rotate=[0, 40, 0], mode="seam", blend=.008),
            grp("lines2", [box("s", [0, 0, 0], [.006, .9, .9], DK, repeat=lin(17, 1, 1, .066, 0, 0))], at=[0, R, cz], rotate=[0, -40, 0], mode="seam", blend=.008)]
    pts = []
    for i in range(61):
        t = i/60; a = -math.pi/2+t*2*math.pi*2.6; r = R*(.96-.82*t)
        pts.append((R+r*math.sin(a), cz+r*math.cos(a)))
    coil = []
    for side in (-1, 1):
        x = side*(hw+.012)
        coil.append(path3(f"coil{side}", [(x, y, z) for y, z in pts], .0085, DK))
    roll.append(grp("ends", coil, mode="sub"))
    about = "Mass: a flat plaited sheet with one end rolled up into a thick drum. Cut: diagonal weave lines on the roll, a spiral in each end. Added: raised plaited strips, a hem, a row of fringe ends."
    tg = tags("mat", ["flax mat", "whariki", "sleeping mat", "woven mat", "rolled mat", "rug"], {"Fibre": M("flax")})
    return about, tg, [L("Fibre", [*sheet, *fringe, grp("Roll", roll)], .92)]

def rope_flax():
    C, C2 = "#cdb175", "#a4874f"
    rng = random.Random(4); r = .016
    pts = []
    turns_ = ((.200, 0, 0), (.165, 0, .004), (.195, 1, 0), (.160, 1, -.004), (.188, 2, .003), (.166, 3, 0))
    seq = [(.205, .021), (.202, .056), (.196, .092), (.172, .120), (.162, .082), (.166, .046), (.190, .030), (.214, .048), (.205, .086), (.186, .118)]
    seq = [(.215, .018), (.205, .046), (.212, .074), (.190, .092), (.170, .064), (.176, .034), (.150, .018), (.140, .048), (.150, .078), (.180, .108)]
    m = 16
    for i in range((len(seq)-1)*m+1):
        k, t = divmod(i, m); t /= m
        a0, a1 = seq[k], seq[min(k+1, len(seq)-1)]
        R = a0[0]+(a1[0]-a0[0])*t; y = a0[1]+(a1[1]-a0[1])*t; a = 2*math.pi*i/m
        pts.append((R*math.sin(a)*1.0, y, R*math.cos(a)))
    ex, ey, ez = pts[-1]
    tail = [pts[-1], (.080, .110, .195), (.160, .090, .185), (.225, .055, .165), (.265, .030, .200), (.285, .028, .235)]
    body = [twist("coil", pts, r*1.08, C, C2, pitch=.08), twist("tail", tail, r*1.08, C, C2, pitch=.08)]
    end = [cyl("tie", [.286, .028, .236], .030, .030, C2, axis="z", rotate=None, round=.4) if False else spl("tie", [(.276, .028, .222, .030), (.290, .028, .243, .030)], C2)]
    for i, (dx, dy) in enumerate(((-.03, -.005), (-.012, .012), (.006, -.008), (.022, .006), (.036, -.006))):
        end.append(spl(f"fray{i}", [(.290, .028, .243, .012), (.300+dx*.6, .026+dy, .275, .0105), (.308+dx, .016+max(dy, -.004), .300, .0101)], C))
    about = "Mass: a coil of thick two-strand flax rope in stacked turns. Added: the free end running down to the ground, whipped and frayed into a tassel."
    tg = tags("rope", ["flax rope", "coil of rope", "cord", "whiri", "hank of rope"], {"Rope": M("rope")})
    return about, tg, [L("Rope", body+end, .92)]

def digging_stick_ko():
    W, WD, WL = "#8f4f30", "#3a1a0c", "#a86540"
    prof = [[0, 0], [.014, .04], [.035, .16], [.040, .35], [.038, .80], [.043, 1.10], [.053, 1.18], [.058, 1.55], [.063, 1.575], [.055, 1.60], [0, 1.61]]
    R = interp(prof)
    body = [turned("shaft", prof, W)]
    cuts = []
    for y in (1.12, 1.165, 1.555):
        cuts.append(cyl("g", [0, y, 0], .09, .014, WD, mode="seam", blend=.009))
    lines = []
    for j in range(4):
        lines.append(path3(f"wave{j}", around(R, [(j*90+t*150+26*math.sin(t*2*math.pi*2), 1.18+t*.37) for t in [i/22 for i in range(23)]], .001), .0095, WD))
    for j, (a, y) in enumerate(((0, 1.27), (0, 1.455), (180, 1.36), (90, 1.36), (-90, 1.45), (-90, 1.26))):
        sp = spiral(0, y, .040, .006, 1.5, 90*(j % 4), 1 if j % 2 else -1, 12)
        lines.append(path3(f"sp{j}", around(R, [(a+math.degrees(x/R(y)), v) for x, v in sp], .001), .0075, WD))
    body += cuts+[grp("carving", lines, mode="sub")]
    teka = [spl("step", [(.030, .395, 0, .026), (.075, .405, 0, .032), (.118, .425, 0, .025), (.135, .465, 0, .016)], WL),
            spl("heel", [(.040, .395, 0, .024), (.034, .320, 0, .016)], WL)]
    cord = [cyl("turn", [0, .365, 0], .048, .016, RP, round=.8, repeat=lin(1, 5, 1, 0, .0165, 0))]
    about = "Mass: a long turned hardwood pole drawn to a point, thicker at the head. Cut: ring grooves, winding grooves and spirals round the head. Added: a lashed foot step (teka) near the point."
    tg = tags("digging_stick", ["ko", "digging stick", "planting stick", "spade", "gardening tool"], {"Wood": CARVED, "Rope": M("rope")}, mount="held")
    return about, tg, [L("Wood", [grp("Stick", body), *teka], .45), L("Rope", cord, .9)]

def rake_wood():
    W, W2, WD = "#a87444", "#7c4c2a", "#40230f"
    handle = [spl("haft", [(-.170, .030, 0, .033), (-.150, .130, 0, .024), (-.075, .300, 0, .026), (-.040, .500, 0, .029), (.000, .700, 0, .030), (.060, .880, 0, .032), (.085, .955, 0, .034)], W),
              spl("butt", [(-.176, .034, 0, .036), (-.165, .070, 0, .030)], W)]
    head = [spl("block", [(.052, .875, 0, .046), (.098, .975, 0, .046)], W2)]
    tines = []
    for i, (z, dx, dy) in enumerate(((-.085, .00, -.01), (-.030, .05, .015), (.030, .01, -.02), (.085, -.045, .01))):
        tines.append(spl(f"tine{i}", [(.085, .935, z*.35, .022), (.170+dx*.4, .945+dy, z, .020), (.245+dx, .870+dy, z*1.25, .017), (.280+dx, .760+dy, z*1.4, .0125), (.285+dx, .690+dy, z*1.45, .0101)], W2 if i % 2 else W))
    head.append(cyl("peg", [.110, .925, 0], .026, .13, WD, axis="z", round=.3))
    ang = math.degrees(math.atan2(-.025, .075))
    cord = [wrap("lash", (.040, .835), (.073, .920), .052, RP, .016), wrap("lash2", (.084, .945), (.100, .985), .051, RP, .015),
            wrap("grip", (-.140, .150), (-.108, .230), .034, RP, .015)]
    about = "Mass: a curved haft into a short head block. Added: four curved wooden tines fanned forward and down, a cross peg, two flax lashings at the head and a grip binding. Mirror across z apart from the tine lengths."
    tg = tags("rake", ["garden rake", "wooden rake", "cultivator", "claw hoe", "gardening tool"], {"Wood": M("lumber"), "Rope": M("rope")}, mount="held")
    return about, tg, [L("Wood", [*handle, *head, *tines], .6), L("Rope", cord, .9)]

def beater_wood():
    W, WD = "#c68f5c", "#5a3218"
    prof = [[0, 0], [.009, .022], [.022, .10], [.028, .22], [.030, .38], [.034, .43], [.034, .535], [.026, .548], [.033, .562], [.037, .588], [.026, .608], [0, .615]]
    R = interp(prof)
    body = [turned("peg", prof, W)]
    body += [cyl("g", [0, y, 0], .07, .010, WD, mode="seam", blend=.0075) for y in (.415, .440, .515, .535, .562)]
    lines = []
    for j in range(8):
        lines.append(path3(f"slant{j}", around(R, [(j*45+t*70, .448+t*.060) for t in (0, .25, .5, .75, 1)], .001), .0055, WD))
    for j in range(10):
        lines.append(path3(f"chev{j}", around(R, [(j*36, .385), (j*36+18, .405), (j*36+36, .385)], .001), .0050, WD))
    body.append(grp("carving", lines, mode="sub"))
    about = "Mass: a turned wooden peg with a long point and a knobbed head. Cut: ring grooves, a band of slanting cuts and a zigzag under it. Round about its axis."
    tg = tags("peg", ["turuturu", "weaving peg", "stake", "pointed stick", "beater"], {"Wood": CARVED}, mount="held")
    return about, tg, [L("Wood", [grp("Peg", body)], .45)]

def bowl_kumete():
    W, WD, WI = "#a86038", "#60301a", "#985230"
    outer = [[0, 0], [.118, .002], [.122, .022], [.110, .034], [.145, .050], [.182, .075], [.205, .105], [.218, .140], [.222, .175], [.220, .200], [.214, .212], [0, .2125]]
    inner = [[0, .052], [.070, .056], [.125, .075], [.165, .110], [.182, .150], [.188, .190], [.190, .215], [.192, .240]]
    R = interp(outer[1:-1])
    body = [turned("outer", outer, W)]
    body += [cyl("g", [0, y, 0], .3, .008, WD, mode="seam", blend=.006) for y in (.185, .068)]+[turned("inner", inner, WI, mode="sub")]
    lines = []
    K = 6
    for k in range(K):
        a = k*360/K
        deg = lambda x, y: a+math.degrees(x/R(y))
        for s in (1, -1):
            sp = spiral(s*.050, .122, .036, .006, 1.5, 90, s, 12)
            lines.append(path3(f"sp{k}_{s}", around(R, [(deg(x, y), y) for x, y in sp]), .0060, WD))
            arm = smooth([(s*.050, .158), (s*.090, .170), (s*.112, .140), (s*.108, .100), (s*.090, .084)], 5)
            lines.append(path3(f"arm{k}_{s}", around(R, [(deg(x, y), y) for x, y in arm]), .0055, WD))
        v = smooth([(-.030, .172), (-.012, .135), (0, .086), (.012, .135), (.030, .172)], 4)
        lines.append(path3(f"v{k}", around(R, [(deg(x, y), y) for x, y in v]), .0060, WD))
    body.append(grp("carving", lines, mode="sub"))
    about = "Mass: a deep turned bowl on a low foot. Cut: the hollow, two ring grooves bounding a carved band of paired spirals, hooked strokes and V shapes repeated six times round."
    tg = tags("bowl", ["kumete", "carved bowl", "wooden bowl", "food bowl", "serving bowl"], {"Wood": CARVED}, mount="surface")
    return about, tg, [L("Wood", [grp("Kumete", body)], .4)]

def flute_koauau():
    W, WD, BORE = "#b4713a", "#6a3b1c", "#2a1508"
    prof = [[0, 0], [.028, 0], [.030, .008], [.0285, .06], [.027, .25], [.029, .39], [.031, .412], [.030, .420], [0, .420]]
    prof = [[0, 0], [.028, .002], [.030, .010], [.0285, .06], [.027, .25], [.029, .39], [.031, .410], [.029, .419], [0, .420]]
    body = [turned("tube", prof, W), cyl("bore", [0, .42, 0], .019, .14, BORE, mode="sub"), cyl("bore_low", [0, 0, 0], .016, .10, BORE, mode="sub")]
    body += [cyl(f"hole{i}", [0, y, .025], .0100, .04, BORE, axis="z", mode="sub") for i, y in enumerate((.135, .180, .225))]
    body += [box("mouth", [0, .420, .032], [.022, .030, .016], BORE, mode="sub", round=.5)]
    cord = []
    for i, y in enumerate((.050, .285, .365)):
        cord.append(cyl(f"turn{i}", [0, y, 0], .0345, .0085, RP, round=.8, repeat=lin(1, 3 if i != 1 else 2, 1, 0, .0088, 0)))
    about = "Mass: a short turned tube, slightly waisted and flared at the ends. Cut: the bore, three finger holes, a notch at the blowing edge. Added: three flax bindings."
    tg = tags("flute", ["koauau", "maori flute", "bone flute", "whistle", "wind instrument"], {"Wood": M("lumber", finish=["polished"]), "Rope": M("rope")}, mount="held")
    return about, tg, [L("Wood", body, .3), L("Rope", cord, .9)]

TYPES = {"scraper": "tools", "pounder_patu_muka": "tools", "fire_sticks": "tools", "mat_flax": "furniture", "rope_flax": "travel", "digging_stick_ko": "tools",
         "rake_wood": "tools", "beater_wood": "tools", "bowl_kumete": "kitchen", "flute_koauau": "instruments"}
FNS = {n: globals()[n] for n in TYPES}
