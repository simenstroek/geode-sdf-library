"""EX02 part 2 (Celtic): boar, salmon stone, currach, oak, clootie thorn, holy well, wicker man, pork platter, soda bread, warp-weighted loom.
Run through tools/designs/ex02.py."""
import math, random
import numpy as np
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from he01 import Field, view, drape, frame, spl, R, rot, euler, curve
from he02 import spiral
from he08 import tags


def M(m, **k): return {"material": m, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": R(a), "to": R(b), "radius": r, "color": c, "blend": 0, "round": k.pop("round", 0), **k}
def V(*a): return np.array(a, float)
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def aim(d, side=(0, 0, 1)):
    y = unit(d); z = np.array(side, float); z = z-y*(z@y)
    if np.linalg.norm(z) < 1e-6: z = np.array([1., 0, 0]); z = z-y*(z@y)
    z = unit(z); return euler(np.column_stack([np.cross(y, z), y, z]))
def floor(c, s=4.0): return box("floor", [0, -s/2, 0], [s*2, s, s*2], c, mode="sub")


# ================================================================ bronze boar
def boar():
    B, BL, BD, ST = "#96723a", "#c09a50", "#4a3416", "#6f6b62"
    mass = [spl("trunk", [(-.215, .325, 0, .092), (-.10, .325, 0, .098), (.03, .345, 0, .114), (.10, .355, 0, .112)], B, .03),
            ball("haunch", [-.165, .315, .052], [.19, .215, .10], B, blend=.014, mirror="z"),
            ball("shoulder", [.085, .335, .060], [.17, .23, .10], B, blend=.014, mirror="z"),
            spl("neck", [(.09, .365, 0, .105), (.18, .365, 0, .082)], B, .03),
            spl("head", [(.175, .385, 0, .078), (.255, .340, 0, .056), (.330, .280, 0, .038), (.375, .248, 0, .034)], B, .022),
            spl("jaw", [(.175, .315, 0, .052), (.260, .262, 0, .030), (.330, .222, 0, .019)], B, .016),
            spl("foreleg", [(.100, .30, .066, .044), (.118, .20, .072, .028), (.108, .135, .072, .020), (.128, .062, .072, .021), (.142, .050, .072, .025)], B, .016, mirror="z"),
            spl("hindleg", [(-.160, .29, .068, .052), (-.130, .205, .074, .032), (-.205, .135, .074, .021), (-.178, .062, .074, .021), (-.162, .050, .074, .025)], B, .016, mirror="z")]
    F = Field(mass); side = view([0, 0, 0], 0)
    d = V(.045, -.0325, 0); d = unit(d); tipc = V(.386, .241, 0)
    cuts = [spl("mouth", [(.392, .212, .0, .011), (.330, .244, .034, .010), (.275, .262, .048, .010), (.230, .284, .055, .010)], BD, mode="sub", mirror="z"),
            spl("mouth_mid", [(.40, .214, 0, .012), (.31, .246, 0, .012)], BD, mode="sub")]
    disc = [rod("snout_disc", tipc-d*.012, tipc+d*.020, .047, BL, round=.35), rod("dish", tipc+d*.008, tipc+d*.05, .034, B, mode="sub", round=.2),
            ball("nostril", R(tipc+d*.012+V(0, 0, .014)), [.018, .030, .013], BD, mirror="z", mode="sub")]
    orn = []
    def raised(n, pts, r=.0105, rise=.008, c=BL, taper=False):
        orn.append(drape(F, n, side, pts, r, c, rise=rise, taper=taper, mirror="z" if False else None))
    def both(n, pts, r=.0105, rise=.008, c=BL, taper=False):
        o = drape(F, n, side, pts, r, c, rise=rise, taper=taper, mirror=None); o["mirror"] = "z"; orn.append(o)
    # spirals on shoulder and haunch, a flowing S along the flank
    p = spiral(.088, .340, .070, .008, 2.0, 100, 1, 12)
    both("shoulder_spiral", [(.015, .400), (.048, .418), *p], .0105)
    q = spiral(-.166, .318, .062, .008, 1.8, 80, -1, 12)
    both("haunch_spiral", [(-.095, .375), (-.125, .385), *q], .0105)
    both("flank_wave", [(.020, .330), (-.015, .352), (-.045, .345), (-.060, .318), (-.048, .300), (-.030, .308), (-.032, .322)], .010)
    both("flank_wave2", [(.015, .285), (-.030, .270), (-.070, .288), (-.092, .262), (-.082, .248), (-.068, .256)], .010)
    both("jaw_line", [(.190, .300), (.175, .345), (.180, .395), (.200, .425)], .0105)
    both("cheek_curl", [(.215, .330), (.245, .318), (.262, .330), (.255, .345), (.240, .340)], .010)
    eye = []
    pnt, nn = F.hit(*side(.246, .370))
    eye += [grp("eye", [cyl("ring", [0, 0, 0], .027, .018, BL, axis="z", round=.6), cyl("in", [0, 0, .008], .017, .018, BD, axis="z", mode="sub"), ball("pupil", [0, 0, .002], [.022, .018, .016], BL)], at=R(pnt), rotate=frame(nn, [0, 1, 0]), mirror="z"),
            drape(F, "brow", side, [(.205, .392), (.232, .406), (.262, .400), (.285, .378)], .012, BL, rise=.010, mirror=None, taper=False)]
    eye[-1]["mirror"] = "z"
    ears = [grp("ear", [grp("leaf", [ball("shell", [0, 0, 0], [.056, .140, .044], B), ball("cup", [0, .004, .020], [.034, .100, .026], BD, mode="sub")])], at=[.172, .485, .056], rotate=[24, 48, 20], mirror="z")]
    tusks = [spl("tusk", [(.312, .237, .032, .014), (.350, .262, .046, .013), (.354, .298, .050, .010), (.340, .322, .048, .010)], "#d8b766", mirror="z")]
    tail = [spl("tail", [(-.285, .355, 0, .020), (-.332, .385, 0, .016), (-.340, .430, 0, .013), (-.312, .442, 0, .012), (-.298, .420, 0, .012), (-.312, .406, 0, .011)], B, .004)]
    hooves = [grp(f"hoof{i}", [box("h", [0, .030, 0], [.062, .040, .052], BL, round=.25, cone=.3), box("cleft", [.028, .03, 0], [.03, .06, .008], BD, mode="sub")], at=[x, .004, z]) for i, (x, z) in enumerate(((.146, .072), (.146, -.072), (-.156, .074), (-.156, -.074)))]
    # the crest: one tall fin from brow to rump, cut into bristles
    top = [(-.245, .415, .020), (-.17, .455, .032), (-.09, .482, .048), (-.01, .535, .068), (.06, .570, .080), (.12, .572, .076), (.175, .535, .062), (.215, .470, .034)]
    c = curve([(x, y, 0, r) for x, y, r in top], 24); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    at_ = lambda t: np.array([np.interp(t, s, c[:, k]) for k in range(3)])
    bristle = []
    for i in range(1, 24):
        t = s[-1]*i/24; v = unit(at_(min(t+.008, s[-1]))-at_(t-.008)); o = V(-v[1], v[0], 0)
        ang = math.degrees(math.atan2(o[1], o[0]))-90+20
        bristle.append(box(f"bristle{i}", R(at_(t)+o*.042), [.0085, .100, .10], BD, rotate=[0, 0, round(ang, 1)], mode="sub"))
    crest = grp("Crest", [spl("fin", [(x, y-r*.35, 0, r) for x, y, r in top], BL), box("faces", [0, .5, 0], [1, 1, .030], BL, mode="intersect", blend=.006), *bristle])
    spine = [spl("crest_rail", [(-.245, .392, 0, .014), (-.10, .422, 0, .018), (.03, .462, 0, .019), (.12, .462, 0, .018), (.19, .455, 0, .016), (.222, .430, 0, .012)], B, .004)]
    base = [box("plinth", [-.005, .016, 0], [.46, .040, .23], B, round=.12), box("lip", [-.005, .016, 0], [.50, .014, .27], BD, round=.3),
            grp("studs", [ball("s", [0, 0, 0], .018, BL)], at=[-.005, .019, .115], repeat=lin(11, 1, 1, .042, 0, 0)), grp("studs_b", [ball("s", [0, 0, 0], .018, BL)], at=[-.005, .019, -.115], repeat=lin(11, 1, 1, .042, 0, 0))]
    body = [*mass, *cuts, crest, *spine, *disc, *orn, *eye, *ears, *tusks, *tail, *hooves]
    return ("Cast bronze Celtic boar. Mass: trunk, haunch and shoulder plates, neck, short wedge head, four jointed legs. Cut: mouth, dished snout disc with nostrils, ear cups, the tall crest sliced into bristles. "
            "Added: raised spirals on shoulder and haunch, flank scrolls, ringed eyes, brows, tusks, curled tail, cloven hooves, a studded base. Mirror z.",
            tags("statue", ["boar", "bronze boar", "boar figurine", "wild pig", "votive figure", "celtic boar"], "surface", {"Bronze": M("bronze")}, depicts="boar", style=["ornate"], setting=["temple"]),
            [L("Bronze", [grp("boar", body), *base], .36, .85)])


# ================================================================ rough stone
def rock(n, w, h, d, c, seed, planes=10, cut=.12, y=0, keep_front=False):
    rng = random.Random(seed); k = [box("core", [0, h/2, 0], [w, h, d], c, round=.18)]
    for i in range(planes):
        a = 2*math.pi*i/planes+rng.uniform(-.2, .2); el = rng.uniform(-.25, .75)
        nrm = V(math.sin(a)*math.cos(el), math.sin(el), math.cos(a)*math.cos(el))
        if keep_front and nrm[2] > .5: continue
        ext = abs(nrm[0])*w/2+abs(nrm[1])*h/2+abs(nrm[2])*d/2
        dist = ext*(1-rng.uniform(cut*.5, cut*1.4)); S_ = 3*max(w, h, d)
        k.append(box(f"plane{i}", R(V(0, h/2, 0)+nrm*(dist+S_/2)), [S_, S_, S_], c, mode="sub", rotate=aim(nrm)))
    return grp(n, k, at=[0, y, 0])


def salmon():
    ST, STD, FISH, FD, FL, MOSS, NUT, G = "#7d7b72", "#57564f", "#a9a493", "#5a574d", "#b9b4a2", "#6d7f3c", "#a87a44", "#4a4940"
    zf = .165
    def chop(n, x, y, nx, ny, nz=0):
        nrm = unit((nx, ny, nz)); return box(n, R(V(x, y, 0 if not nz else nz*.19)+nrm*1.5), [3, 3, 3], ST, mode="sub", rotate=aim(nrm))
    slab = [box("core", [0, .52, -.005], [.90, 1.06, .37], ST, round=.22), chop("top_l", -.29, .93, -.55, 1), chop("top_r", .22, .95, .8, 1), chop("top", 0, 1.005, -.10, 1),
            chop("left_hi", -.405, .66, -1, .10), chop("left_lo", -.40, .25, -1, -.16), chop("right_hi", .39, .72, 1, .20), chop("right_lo", .425, .30, 1, -.07),
            chop("back_a", -.15, .7, -.5, .15, -1), chop("back_b", .2, .4, .45, -.1, -1), chop("back_c", 0, .86, .05, .7, -1), chop("back_d", 0, .2, -.15, -.2, -1),
            box("face", [0, .5, zf+.5], [2, 2, 1], ST, mode="sub"), floor(ST)]
    cx, cy, Rr = 0, .515, .215
    def P(a, dr=0): return (cx+(Rr+dr)*math.cos(math.radians(a)), cy+(Rr+dr)*math.sin(math.radians(a)))
    # body: a thick arc leaping head-up, curled so that head and tail nearly meet
    angs = [50, 78, 108, 140, 175, 210, 245, 280, 312, 338]; rads = [.048, .075, .090, .098, .097, .088, .072, .052, .034, .026]
    body = [spl("body", [(*P(a), zf, r) for a, r in zip(angs, rads)], FISH), spl("nose", [(*P(50), zf, .048), (*P(30, -.008), zf, .028), (*P(19, -.016), zf, .012)], FISH, .012),
            box("relief", [0, .5, zf], [2, 2, .098], FISH, mode="intersect", blend=.028)]
    zt = zf+.049
    def line(n, pts, c=FD, r=.0105, sink=.0075): return spl(n, [(x, y, zt+r-sink, r) for x, y in pts], c, mode="sub")
    def arc(n, a, dr0, dr1, bulge=6, **k): return line(n, [P(a-bulge*.2, dr0), P(a+bulge*.7, dr0*.55+dr1*.45-0), P(a+bulge, (dr0+dr1)/2), P(a+bulge*.7, dr1*.55+dr0*.45), P(a-bulge*.2, dr1)], **k)
    grooves = [line("gill", [P(80, .076), P(92, .045), P(97, .0), P(92, -.045), P(80, -.072)], r=.012, sink=.010),
               line("mouth", [P(17, -.012), P(33, -.018), P(50, -.014)], r=.0105, sink=.009),
               line("lateral", [P(a, 0) for a in (110, 140, 175, 210, 245, 280, 305)], r=.010, sink=.006)]
    for i, a in enumerate((120, 150, 180, 210, 240, 270)):
        w = float(np.interp(a, angs, rads))
        for j, f in enumerate((-.46, .46) if i % 2 == 0 else (0,)):
            dr = f*w; h_ = w*(.34 if i % 2 == 0 else .42)
            grooves.append(line(f"scale{i}_{j}", [P(a, dr+h_), P(a+11, dr+h_*.66), P(a+15, dr), P(a+11, dr-h_*.66), P(a, dr-h_)], r=.011, sink=.008))
    ex, ey = P(62, .008)
    eye = [cyl("eye_ring", [ex, ey, zt], .030, .020, FL, axis="z", round=.6), cyl("eye_in", [ex, ey, zt+.012], .019, .016, FD, axis="z", mode="sub"), ball("pupil", [ex, ey, zt+.004], [.022, .022, .018], FL)]
    def fin(n, base_a, base_dr, tips, w=.022):
        return grp(n, [spl(f"ray{i}", [(*P(base_a+i*3, base_dr), zf+.012, w), (*P(a, dr), zf+.008, .014)], FL) for i, (a, dr) in enumerate(tips)])
    fins = [fin("dorsal", 140, .085, ((150, .148), (162, .140), (172, .118))), fin("pectoral", 100, -.070, ((118, -.145), (132, -.128))), fin("belly", 190, -.075, ((204, -.135), (216, -.120))), fin("anal", 262, -.045, ((276, -.105),)),
            grp("tail", [spl("upper", [(*P(330, 0), zf+.022, .030), (*P(345, .050), zf+.018, .026), (*P(2, .085), zf+.012, .012)], FL), spl("mid", [(*P(333, 0), zf+.022, .026), (*P(352, .005), zf+.012, .018)], FL),
                         spl("lower", [(*P(330, 0), zf+.022, .030), (*P(347, -.045), zf+.018, .024), (*P(8, -.066), zf+.012, .012)], FL)])]
    # pattern: a groove ring round the fish, spirals in the corners, hazels in the middle
    deco = []
    def carve(n, pts, r=.013, sink=.011): deco.append(spl(n, [(x, y, zf+r-sink, r) for x, y in pts], STD, mode="sub"))
    for n, (x, y, hand, a0) in enumerate(((-.265, .795, 1, -30), (.272, .770, -1, 210), (-.262, .195, -1, 40), (.262, .200, 1, 140))):
        carve(f"spiral{n}", spiral(x, y, .078, .008, 2.1, a0, hand, 12))
    carve("top_wave", [(-.155, .835), (-.075, .875), (0, .840), (.075, .875), (.155, .830)])
    carve("base_line", [(-.155, .150), (-.07, .185), (0, .145), (.07, .185), (.155, .150)])
    nuts = []
    for i, (x, y) in enumerate(((0, .555), (-.045, .485), (.045, .490))):
        nuts += [ball(f"nut{i}", [x, y, zf+.004], [.062, .072, .046], FL), ball(f"husk{i}", [x, y+.028, zf+.006], [.068, .034, .050], FD), ball(f"nut_tip{i}", [x, y-.036, zf+.006], [.018, .022, .02], FD)]
    nuts.append(spl("twig", [(-.045, .515, zf, .012), (0, .590, zf+.004, .012), (.045, .520, zf, .012)], FD))
    moss = [ball(f"moss{i}", [x, y, z], s, MOSS) for i, (x, y, z, s) in enumerate(((-.34, .035, .12, [.20, .10, .16]), (-.22, .02, .17, [.14, .07, .10]), (.33, .03, .10, [.18, .09, .17]), (.36, .02, -.08, [.16, .08, .18]), (-.30, .03, -.14, [.20, .08, .14])))]
    moss.append(floor(MOSS))
    return ("Mass: a thick rough stone, all sides cut by tilted planes, with one flat dressed front. Added in low relief: a salmon leaping in a curl, eye, forked tail, fins, three hazelnuts on a twig inside the curl. Cut: gill, mouth, lateral line, scale arcs, four corner spirals and wave lines.",
            tags("statue", ["salmon of knowledge", "carved stone", "fish carving", "salmon", "standing stone", "relief"], "ground", {"Stone": M("granite", finish=["carved"]), "Stone_relief": M("granite", finish=["carved"]), "Moss": M("moss")}, depicts="salmon", setting=["forest", "temple"]),
            [L("Stone", slab+deco, .9), L("Stone_relief", [grp("fish", body+grooves), *eye, *fins, *nuts], .8), L("Moss", moss, .95)])


# ================================================================ currach
def currach():
    HIDE, HD, WOOD, WD, WL, ROPE = "#75604a", "#4a3b2c", "#b07f4a", "#7a5230", "#c99a62", "#c8ab74"
    B, Y0 = .66, .50
    def plan(x, d=0):
        half, b = (1.95, B) if x > 0 else (2.9, B); q = (half*half+b*b)/(2*b); return math.sqrt(max(0, (q+d)**2-x*x))-(q-b)
    def sheer(x): return Y0+(.42*(max(0, x-.1)/1.75)**2)+.08*(x/1.7)**2
    def one(n, x0, x1, half, d, c):
        q = (half*half+B*B)/(2*B)
        return grp(n, [cyl("sides", [0, .5, B-q], q+d, 1.8, c, mirror="z"), box("half", [(x0+x1)/2, .5, 0], [x1-x0, 3, 3], c, mode="intersect")])
    def hull(n, d, c, **k):
        return grp(n, [grp("plan", [one("fore", 0, 3, 1.95, d, c), one("aft", -1.55-d, .002, 2.9, d, c)]),
                       S("cylinder", "bilge", [0, .60, 0], [2*(.60+d), 7, 2*(.70+d)], c, axis="x", mode="intersect", blend=.06),
                       grp("rocker", [box("mid", [-.6, .8, 0], [2.4, 1.6+2*d, 3], c), S("cylinder", "stem", [.55, 1.30, 0], [3.0+2*d, 3, 2*(1.30+d)], c, axis="z"), box("aft", [-1.0, 1.0, 0], [2, 2.0+2*d, 3], c)], mode="intersect", blend=.05)], **k)
    xs = [-1.55, -1.2, -.8, -.4, 0, .4, .8, 1.15, 1.45, 1.68, 1.84]
    def above(c, lift=0):
        """Everything above the curved sheer, as a cut."""
        pts = [-2.3, -1.6, -1.0, -.4, .2, .7, 1.1, 1.45, 1.8, 2.2]
        out = []
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            p, q = V(a, sheer(a)+lift, 0), V(b, sheer(b)+lift, 0); d = q-p; ang = math.degrees(math.atan2(d[1], d[0])); n = unit((-d[1], d[0], 0))
            out.append(box(f"sheer{i}", R((p+q)/2+n*.5), [np.linalg.norm(d)+.02, 1.0, 3], c, rotate=[0, 0, ang], mode="sub"))
        return out
    skin = [hull("shell", 0, HIDE), hull("inside", -.05, HD, mode="sub"), *above(HIDE),
            box("seam_a", [-.55, .3, 0], [.05, 1.4, 3], HD, mode="seam", blend=.016), box("seam_b", [.65, .3, 0], [.05, 1.4, 3], HD, mode="seam", blend=.016), box("seam_c", [0, .22, 0], [6, .05, 3], HD, mode="seam", blend=.016)]
    ribs = [hull("rib_out", -.045, WOOD), hull("rib_in", -.100, WOOD, mode="sub"), box("rib", [.05, .5, 0], [.065, 2, 3], WOOD, repeat=lin(12, 1, 1, .275, 0, 0), mode="intersect"), *above(WOOD, -.02)]
    slats = [hull("s_out", -.085, WL), hull("s_in", -.125, WL, mode="sub"), box("slat", [0, .5, 0], [6, 2, .075], WL, repeat=lin(1, 1, 5, 0, 0, .23), mode="intersect"), *above(WL, -.14)]
    def rail(n, dz, dy, r, c, m="z"): return spl(n, [(x, sheer(x)+dy, max(0, plan(x)+dz), r) for x in xs], c, mirror=m)
    rails = [rail("gunwale", -.005, .005, .048, WOOD), rail("inwale", -.085, -.010, .032, WL),
             spl("stem", [(1.83, sheer(1.83)+.01, 0, .06), (1.87, sheer(1.83)+.09, 0, .045)], WD),
             box("transom", [-1.55, sheer(-1.55)-.03, 0], [.11, .11, 2*plan(-1.55)+.05], WD, round=.15)]
    bench = []
    for i, x in enumerate((-1.05, -.15, .75)):
        h = plan(x)-.03
        bench += [box(f"thwart{i}", [x, sheer(x)-.085, 0], [.20, .055, 2*h], WL, round=.2), box(f"knee{i}", [x, sheer(x)-.04, h-.07], [.09, .09, .10], WD, mirror="z", round=.2)]
    pins = []
    for x in (-.38, .50):
        pins += [box(f"block{x}", [x, sheer(x)+.045, plan(x)-.04], [.20, .07, .085], WD, mirror="z", round=.2), rod(f"thole{x}", (x+.045, sheer(x)+.06, plan(x)-.04), (x+.045, sheer(x)+.17, plan(x)-.04), .020, WL, mirror="z", round=.4)]
    lash = [grp(f"lash{i}", [rod("l", (x-.035, sheer(x)+.006, plan(x)-.012), (x+.035, sheer(x+.001)+.006, plan(x+.03)-.012), .056, ROPE, round=.5, mirror="z")]) for i, x in enumerate((-1.3, -.72, .12, 1.05, 1.5))]
    oars = []
    for s in (1, -1):
        pivot = V(.50 if s > 0 else -.38, sheer(.5 if s > 0 else -.38)+.095, s*(plan(.5 if s > 0 else -.38)-.02))
        inner = pivot+V(.10, .0, -s*.55); outer = pivot+V(-.55, -.14, s*1.0)
        d = unit(outer-inner); blade_end = outer+d*.75
        oars += [rod(f"loom{s}", inner, outer, .030, WL, round=.2), rod(f"grip{s}", inner-d*.04, inner+d*.16, .040, WD, round=.4),
                 grp(f"blade{s}", [box("b", [0, .375, 0], [.115, .80, .028], WL, round=.4), box("mid", [0, .375, 0], [.028, .76, .048], WD, round=.3)], at=R(outer-d*.02), rotate=aim(d, (0, 1, 0))),
                 box(f"pin_block{s}", R(pivot-V(0, .005, 0)), [.13, .085, .085], WD, round=.2, rotate=[0, -s*25, 0])]
    low = min(.0, (V(-.38, 0, 0))[1])
    return ("Mass: a tarred hide hull (blunt rising bow, square narrow stern) as one solid at several offsets. Cut: the hollow and the curved sheer, hide seams. Repeats: bent ribs, floor slats. "
            "Added: lashed double gunwales, three thwarts with knees, thole pins, two long narrow-bladed oars resting in them, stem head and transom.",
            tags("boat", ["currach", "curragh", "hide boat", "rowing boat", "canoe", "coracle"], "water", {"Rawhide": M("rawhide", finish=["painted"]), "Wood": M("lumber"), "Wood_oars": M("lumber"), "Rope": M("rope")},
                 parts={"oars": {"layers": ["Wood_oars"], "joint": "loose"}}, setting=["shore"] if False else ["forest"]),
            [L("Rawhide", skin, .55), L("Wood", [grp("ribs", ribs), grp("slats", slats), *rails, *bench, *pins], .7), L("Wood_oars", oars, .65), L("Rope", lash, .9)])


# ================================================================ trees
def limb(n, pts, c, blend=.05): return spl(n, pts, c, blend)
def along(pts, t):
    c = curve(pts, 16); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    return np.array([np.interp(t*s[-1], s, c[:, k]) for k in range(4)])
def clump(n, at, r, c, c2, rng, leaf=1.0):
    """A small spray of leaves: a flat heart with two rings of pointed leaves round and over it."""
    k = [ball("heart", [0, 0, 0], [r*1.15, r*.62, r*1.15], c)]
    for j, (m, rr, y, sz, col, tip) in enumerate(((9, .70, -.04, 1.0, c, 14), (7, .48, .25, .95, c2, -10), (4, .20, .42, .85, c2, -16))):
        k.append(grp(f"ring{j}", [ball("leaf", [0, 0, 0], [r*.34*sz*leaf, r*.20*sz*leaf, r*.66*sz*leaf], col, rotate=[tip, rng.uniform(-25, 25), rng.uniform(-30, 30)])], at=[0, r*y, 0], repeat=rad(m, r*rr)))
    return grp(n, k, at=R(at), rotate=[round(rng.uniform(-14, 14), 1), round(rng.uniform(0, 90), 1), round(rng.uniform(-14, 14), 1)])


def oak():
    BK, BKD, G1, G2, G3, MI, MI2, BR = "#6e5138", "#46321f", "#4d7a2e", "#679438", "#3c6526", "#c3d683", "#e8efc0", "#8c9f4a"
    rng = random.Random(11)
    trunk = [limb("bole", [(0, .0, 0, .62), (.05, .45, .02, .46), (.20, 1.10, .0, .40), (.12, 1.75, -.02, .39), (-.02, 2.20, 0, .36)], BK, .1)]
    for i, (a, ln) in enumerate(((10, 1.25), (78, 1.05), (150, 1.30), (215, 1.0), (290, 1.20))):
        a = math.radians(a); h = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a))
        trunk.append(limb(f"root{i}", [(*(h*.20+V(0, .55, 0)), .26), (*(h*.55+s*.06+V(0, .17, 0)), .17), (*(h*ln*.82-s*.05+V(0, .07, 0)), .10), (*(h*ln+s*.10+V(0, .02, 0)), .06)], BK, .12))
    main = [("w", [(-.02, 2.1, 0, .30), (-.75, 2.55, .10, .22), (-1.35, 2.70, .20, .16), (-1.95, 3.20, .25, .10)]),
            ("e", [(.05, 2.0, 0, .30), (.85, 2.45, -.05, .22), (1.55, 2.90, .0, .15), (2.20, 2.95, .15, .09)]),
            ("n", [(-.02, 2.2, 0, .28), (.15, 3.00, -.20, .21), (-.15, 3.55, -.45, .15), (-.10, 4.35, -.60, .08)]),
            ("f", [(0, 2.15, .05, .24), (.25, 2.75, .65, .17), (.70, 3.20, 1.05, .11), (.85, 3.90, 1.30, .065)]),
            ("b", [(0, 2.1, -.05, .22), (-.55, 2.70, -.75, .15), (-1.05, 3.45, -1.05, .09)])]
    subs = [("w", .45, (-1.05, 3.55, -.15)), ("w", .70, (-1.85, 2.70, .75)), ("e", .40, (1.00, 3.60, -.55)), ("e", .72, (1.90, 3.75, .05)), ("n", .45, (.80, 3.90, -.55)), ("n", .70, (-.80, 4.25, -.15)), ("f", .45, (-.55, 3.55, .95)), ("e", .25, (1.20, 2.90, .80))]
    tips = []
    for n, p in main: trunk.append(limb("limb_"+n, p, BK, .08)); tips.append(V(*p[-1][:3]))
    for i, (n, t, end) in enumerate(subs):
        p = dict(main)[n]; q = along(p, t); mid = (q[:3]+V(*end))/2+V(rng.uniform(-.12, .12), .16, rng.uniform(-.12, .12))
        trunk.append(limb(f"sub{i}", [(*q[:3], q[3]*.75), (*mid, q[3]*.48), (*end, .055)], BK, .04)); tips.append(V(*end))
    bark = [grp("wood", trunk), ball("hollow", [.14, 1.00, .42], [.22, .46, .25], BKD, mode="sub", blend=.02),
            *[spl(f"furrow{i}", [(.35*math.sin(a)+.02, .5, .45*math.cos(a), .03), (.34*math.sin(a+.25)+.18, 1.15, .36*math.cos(a+.25), .032), (.34*math.sin(a+.1)+.08, 1.8, .36*math.cos(a+.1), .028)], BKD, mode="sub") for i, a in enumerate((-1.0, .75, 1.55, 2.6, 3.7, 4.6))],
            grp("burr", [ball("b", [0, 0, 0], [.34, .30, .28], BK), ball("ring", [-.02, 0, .12], [.14, .14, .1], BKD, mode="sub")], at=[-.20, 1.55, .26], rotate=[0, -30, 0]), floor(BK, 6)]
    crown = []; spots = []
    for i, t in enumerate(tips):
        spots.append((t+V(0, .18, 0), .52))
        for j in range(2):
            a = rng.uniform(0, 6.28); spots.append((t+V(math.cos(a)*.52, rng.uniform(-.05, .42), math.sin(a)*.52), rng.uniform(.38, .46)))
    spots += [(V(0, 4.55, .15), .52), (V(.55, 4.30, .35), .46), (V(-.6, 3.90, .55), .46), (V(.15, 3.70, -1.0), .45)]
    for i, (p, r) in enumerate(spots):
        c, c2 = ((G1, G2), (G3, G1), (G1, G2))[i % 3]
        crown.append(clump(f"clump{i}", p, r*.95, c, c2, rng))
    leafless = []
    mist = []
    for i, (n, t, drop) in enumerate((("w", .62, .40), ("e", .55, .42), ("f", .55, .38), ("n", .30, .42), ("e", .92, .34), ("w", .28, .38))):
        q = along(dict(main)[n], t); side = V(.0, 0, 1 if i % 2 == 0 else .6)
        p = q[:3]+V(0, -drop*.55, q[3]*.8+.06) if n != "f" else q[:3]+V(0, -drop*.7, .1)
        r = .25
        mist += [spl(f"stem{i}", [(*q[:3], .035), (*((q[:3]+p)/2+V(0, 0, .03)), .032), (*p, .03)], BR), ball(f"core{i}", R(p), r*1.05, MI)]
        mist.append(grp(f"sprigs{i}", [grp("ring", [ball("sprig", [0, 0, 0], [r*.20, r*.26, r*.66], MI)], repeat=rad(10, r*.68)),
                                       grp("up", [ball("sprig", [0, 0, 0], [r*.20, r*.55, r*.22], MI, rotate=[30, 0, 0])], at=[0, r*.55, 0], repeat=rad(7, r*.42)),
                                       grp("down", [ball("sprig", [0, 0, 0], [r*.20, r*.55, r*.22], MI, rotate=[-30, 0, 0])], at=[0, -r*.55, 0], repeat=rad(7, r*.42)),
                                       grp("berries", [ball("berry", [0, 0, 0], r*.26, MI2)], at=[0, r*.15, 0], repeat=rad(5, r*.95))], at=R(p), rotate=[0, 37*i, 8]))
    return ("Old oak. Mass: a bent, thick bole on five spreading roots forking into five limbs and eight boughs, with a hollow, bark furrows and a burr. Crown: many separate leaf sprays at the bough ends with gaps between. Added: six pale mistletoe balls with berries hanging under the limbs.",
            tags("tree", ["oak", "old oak", "mistletoe tree", "oak tree", "sacred tree"], "ground", {"Bark": M("bark"), "Leaf": M("leaf"), "Leaf_mistletoe": M("leaf")}, setting=["forest"]),
            [L("Bark", bark, .95), L("Leaf", crown, .75), L("Leaf_mistletoe", mist, .65)])


def clootie():
    BK, BKD, G1, G2, G3, ST = "#75604a", "#4c3c2c", "#63873a", "#7ea048", "#4e7030", "#8d8a80"
    CL = ["#d3352f", "#f2eee0", "#2a68c0", "#f3b81d", "#2f9a58", "#e2568f", "#7a3fa5", "#f07a20"]
    rng = random.Random(21)
    trunk = [limb("bole", [(-.10, .0, 0, .26), (-.14, .35, .02, .185), (.04, .75, .0, .165), (-.02, 1.10, -.02, .15), (.30, 1.45, 0, .13)], BK, .06),
             limb("twist", [(.0, .0, .09, .16), (.02, .45, .11, .09), (-.12, .85, .04, .10), (.10, 1.20, .04, .09)], BK, .05)]
    for i, a in enumerate((20, 130, 235, 320)):
        a = math.radians(a); h = V(math.sin(a), 0, math.cos(a))
        trunk.append(limb(f"root{i}", [(*(h*.08+V(-.1, .24, 0)), .11), (*(h*.34+V(-.1, .07, 0)), .065), (*(h*.55+V(-.08, .02, 0)), .032)], BK, .06))
    br = [("main", [(.28, 1.42, 0, .13), (.75, 1.72, .05, .09), (1.20, 1.80, .05, .062), (1.55, 2.05, .10, .032)]),
          ("up", [(.05, 1.20, 0, .12), (-.20, 1.72, -.08, .085), (.05, 2.18, -.10, .055), (.25, 2.55, -.12, .030)]),
          ("left", [(-.02, 1.08, .02, .10), (-.50, 1.45, .12, .070), (-.95, 1.62, .18, .045), (-1.15, 1.98, .22, .028)]),
          ("front", [(.20, 1.38, .02, .09), (.42, 1.68, .45, .060), (.85, 1.90, .72, .035)]),
          ("back", [(.15, 1.40, -.02, .09), (.45, 1.95, -.50, .055), (.95, 2.25, -.68, .030)])]
    for n, p in br: trunk.append(limb("br_"+n, p, BK, .035))
    ends = [V(*p[-1][:3]) for _, p in br]
    for i, (n, t, end) in enumerate((("main", .45, (1.05, 2.35, -.20)), ("up", .50, (-.55, 2.30, .15)), ("up", .72, (.80, 2.50, .15)), ("left", .55, (-.70, 1.98, -.35)), ("main", .72, (1.60, 1.75, -.30)))):
        q = along(dict(br)[n], t); mid = (q[:3]+V(*end))/2+V(0, .10, 0)
        trunk.append(limb(f"twig{i}", [(*q[:3], q[3]*.8), (*mid, q[3]*.5), (*end, .024)], BK, .02)); ends.append(V(*end))
    bark = [grp("wood", trunk), *[spl(f"furrow{i}", [(-.14+.17*math.sin(a), .25, .17*math.cos(a), .016), (.03+.16*math.sin(a+.8), .72, .16*math.cos(a+.8), .016), (-.02+.15*math.sin(a+1.5), 1.08, .15*math.cos(a+1.5), .014)], BKD, mode="sub") for i, a in enumerate((0, 2.1, 4.2))], floor(BK, 3)]
    crown = []
    spots = [(e+V(.06, .08, 0), .30) for e in ends]+[(e+V(rng.uniform(.12, .30), rng.uniform(-.02, .2), rng.uniform(-.25, .25)), .23) for e in ends[:2]+ends[3:8]]+[(V(.45, 2.52, -.30), .27), (V(1.30, 2.30, .20), .27), (V(-.25, 2.55, .05), .25)]
    for i, (p, r) in enumerate(spots):
        c, c2 = ((G1, G2), (G3, G1))[i % 2]; crown.append(clump(f"clump{i}", p, r, c, c2, rng, .9))
    rags = []; k = 0
    hang = [("main", t) for t in (.22, .40, .58, .72, .88)]+[("left", t) for t in (.30, .48, .66, .84)]+[("front", t) for t in (.35, .60, .85)]+[("back", t) for t in (.45, .75)]+[("up", t) for t in (.25, .45)]
    for n, t in hang:
        q = along(dict(br)[n], t); r = q[3]; z = r+.012; ln = rng.uniform(.28, .52); c = CL[k % len(CL)]; yaw = rng.uniform(-35, 35)
        rags.append(grp(f"knot{k}", [cyl("tie", [0, 0, 0], r+.022, .075, c, axis="x", round=.5)], at=R(q[:3])))
        for j, (dx, f) in enumerate(((-.026, 1.0), (.034, .68))):
            L_ = ln*f
            strip = [box("top", [0, -L_*.28, 0], [.062, L_*.58, .024], c, round=.3, rotate=[0, 0, -5+10*j]), box("low", [(-1)**j*.016, -L_*.74, .008], [.072, L_*.55, .024], c, round=.2, rotate=[0, 0, 9-18*j]),
                     box("tail_cut", [(-1)**j*.016+(-.018 if j else .018)*1, -L_*1.02, .008], [.04, .07, .1], c, mode="sub", rotate=[0, 0, 45])]
            rags.append(grp(f"rag{k}_{j}", strip, at=R(q[:3]+V(dx, -.01, z*(1 if j == 0 else -1))), rotate=[0, round(yaw, 1), 0]))
        k += 1
    stones = [grp(f"stone{i}", [ball("s", [0, 0, 0], [w, w*.66, w*.78], ST), box("flat", [0, w*.42, 0], [2*w, w*.4, 2*w], ST, mode="sub", rotate=[9, 0, -12], blend=.025), box("side", [w*.62, 0, 0], [w*.4, w, w], ST, mode="sub", rotate=[0, 25, 18], blend=.02)], at=[x, w*.18, z], rotate=[0, 60*i, 0])
              for i, (w, x, z) in enumerate(((.46, .38, .30), (.30, -.52, .28), (.36, -.45, -.34), (.24, .30, -.40)))]
    stones.append(floor(ST, 3))
    return ("Windswept hawthorn wishing tree. Mass: a twisted double trunk on four roots, leaning into five forking branches with twigs. Crown: small leaf sprays pushed to one side, with gaps. Added: sixteen knotted pairs of coloured cloth strips hanging from the branches, stones at the foot.",
            tags("tree", ["clootie tree", "wishing tree", "hawthorn", "rag tree", "fairy tree", "thorn tree"], "ground", {"Bark": M("bark"), "Leaf": M("leaf"), "Cloth": M("cloth"), "Stone": M("granite")}, setting=["forest", "temple"]),
            [L("Bark", bark, .95), L("Leaf", crown, .75), L("Cloth", rags, .9), L("Stone", stones, .9)])


# ================================================================ holy well
def well():
    S1, S2, S3, S4, DK, MOSS, WD, CL, G, W = "#96938a", "#858279", "#a5a196", "#77756d", "#3f3e39", "#6a803a", "#7a5230", "#a95f3c", "#c39a3c", "#ece6d6"
    rng = random.Random(8); cols = (S1, S2, S3, S1, S4)
    stones = []; R0 = .74; zc = -.18; y = 0.0
    courses = [(.22, .74), (.21, .735), (.21, .715), (.20, .67), (.19, .60), (.18, .50), (.17, .38), (.15, .25)]
    for ci, (h, r) in enumerate(courses):
        n = max(5, round(2*math.pi*r/.34)); off = (ci % 2)*.5
        for i in range(n):
            a = 2*math.pi*(i+off)/n+rng.uniform(-.04, .04); deg = (math.degrees(a)+180) % 360-180
            w = 2*math.pi*r/n
            door = y < .80 and abs(math.sin(a)*r) < .31+w*.30 and math.cos(a) > 0
            if door: continue
            rr = r-.13+rng.uniform(-.018, .022)
            stones.append(box(f"s{ci}_{i}", R((math.sin(a)*rr, y+h/2, zc+math.cos(a)*rr)), [w-.012, h-.008+rng.uniform(-.006, .014), .27+rng.uniform(-.02, .03)], cols[rng.randrange(5)], round=.22,
                              rotate=[round(rng.uniform(-2, 2), 1), round(math.degrees(a)+rng.uniform(-3, 3), 1), round(rng.uniform(-2.5, 2.5), 1)]))
        y += h
    core = [lathe("core", [0, 0, zc], [[.60, 0], [.585, .42], [.53, .84], [.45, 1.04], [.34, 1.21], [.22, 1.37], [.10, 1.45], [0, 1.46]], DK),
            box("niche", [0, .40, zc+.55], [.56, .80, .9], DK, mode="sub"), cyl("niche_top", [0, .78, zc+.55], .28, .9, DK, axis="z", mode="sub")]
    cap = [rock("capstone", .46, .17, .46, S4, 5, 8, .12, y=1.50)]; cap[0]["at"] = [0, 1.49, zc]
    zd = zc+.66
    door = []
    for s in (1, -1):
        for j, (hh, yy) in enumerate(((.30, .15), (.26, .43), (.23, .675))):
            door.append(box(f"jamb{s}{j}", [s*(.355+(.02 if j == 1 else 0)), yy, zd-.02], [.17+(.04 if j == 1 else 0), hh-.012, .34], cols[(j+s) % 5], round=.14))
    for i in range(7):
        a = math.radians(180*(i+.5)/7); key = i == 3
        door.append(box(f"vous{i}", R((math.cos(a)*(.365+(.02 if key else 0)), .785+math.sin(a)*(.365+(.02 if key else 0)), zd)), [.21+(.07 if key else 0), .165+(.02 if key else 0), .34+(.04 if key else 0)], S3 if key else cols[i % 5], round=.12, rotate=[0, 0, math.degrees(a)]))
    mark = [grp("spiral", [spl("sp", [(x, yy, zd+.20, .012) for x, yy in spiral(0, 1.165, .075, .008, 2.0, -90, 1, 10)], DK, mode="sub")])]
    door += [grp("key_carved", [box("kb", [0, 1.17, zd], [.25, .19, .38], S3, round=.12), mark[0]])]
    # basin and its kerb inside the arch
    basin = [lathe("basin", [0, 0, zc+.52], [[.24, 0], [.265, .10], [.285, .24], [.27, .265], [0, .266]], S3), lathe("bowl", [0, 0, zc+.52], [[0, .12], [.13, .14], [.205, .20], [.228, .27], [0, .30]], DK, mode="sub")]
    steps = [box("step1", [0, .045, .83], [1.16, .09, .46], S2, round=.18, rotate=[0, 2, 0]), box("step2", [.02, .035, 1.20], [.88, .07, .36], S1, round=.2, rotate=[0, -3, 0]),
             box("flag_l", [-.66, .03, .70], [.34, .06, .42], S4, round=.2, rotate=[0, 18, 0]), box("flag_r", [.68, .03, .66], [.36, .06, .38], S3, round=.2, rotate=[0, -22, 0])]
    side = []
    for s in (1, -1):
        for j, (z, h) in enumerate(((.50, .34), (.76, .24))):
            side.append(rock(f"kerb{s}{j}", .24, h, .29, cols[(j+2) % 5], 60+j+s, 8, .11)); side[-1]["at"] = [s*.64, -.01, z]
    seams = [box("join", [0, .045, .83], [.03, .2, .6], DK, mode="seam", blend=.012)]
    moss = [ball(f"moss{i}", R(p), s, MOSS) for i, (p, s) in enumerate((((-.55, .66, .20), [.26, .10, .16]), ((.30, 1.30, -.02), [.26, .09, .22]), ((-.28, 1.34, -.35), [.3, .1, .24]), ((.66, .34, -.30), [.14, .22, .24]), ((-.70, .08, -.45), [.26, .16, .26]), ((.52, .06, .42), [.24, .12, .18]), ((-.06, 1.63, zc), [.28, .07, .24])))]
    off = []
    for i, (x, yy, z) in enumerate(((-.30, .09, .90), (-.22, .09, .97), (-.36, .09, .99), (.12, .07, 1.20), (.66, .34, .50), (-.02, .09, .72))):
        off.append(cyl(f"coin{i}", [x, yy+.008, z], .045, .022, G, round=.3, rotate=None) if False else S("cylinder", f"coin{i}", [x, yy+.008, z], [.09, .022, .09], G, round=.3))
    cup = [lathe("cup", [.34, .088, .92], [[.055, 0], [.075, .03], [.082, .10], [.086, .12], [0, .121]], CL), lathe("cup_in", [.34, .088, .92], [[0, .03], [.055, .04], [.068, .13], [0, .14]], "#6e3a26", mode="sub")]
    wax = [cyl("candle1", [-.64, .42, .50], .038, .19, W, round=.2), cyl("candle2", [-.60, .285, .77], .034, .13, W, round=.2)]
    wax += [rod("wick1", (-.64, .50, .50), (-.64, .545, .50), .011, "#2b2b2b"), rod("wick2", (-.60, .34, .77), (-.60, .385, .77), .011, "#2b2b2b")]
    flowers = [grp("posy", [ball("petal", [0, 0, 0], [.05, .022, .075], "#f2e9d0")], at=[.66, .265, .76], repeat=rad(6, .045)), ball("posy_eye", [.66, .27, .76], [.045, .04, .045], "#f0b51e"),
               spl("posy_stem", [(.66, .255, .76, .012), (.55, .09, .90, .012)], "#5f8a35")]
    sockets = {"water": {"for": "water", "at": R((0, .225, zc+.52)), "size": .42}, "flame_1": {"for": "fire", "at": [-.64, .55, .50], "size": .03}, "flame_2": {"for": "fire", "at": [-.60, .39, .77], "size": .03}}
    return ("Corbelled beehive well house of separate rough stones in eight courses with a capstone, a round-arched mouth with jambs, voussoirs and a spiral keystone, an empty stone basin inside, flagged steps and kerb stones, moss; offerings of coins, a clay cup, posy and two unlit candles.",
            tags("well", ["holy well", "sacred well", "shrine", "stone well", "wishing well", "spring"], "ground", {"Stone": M("granite"), "Moss": M("moss"), "Gold": M("copper"), "Terracotta": M("terracotta"), "Wax": M("wax"), "Flower": M("flower")}, sockets=sockets, setting=["forest", "temple"]),
            [L("Stone", [*stones, grp("core", core), *cap, *door, grp("basin", basin), *steps, *side], .92), L("Moss", moss, .95), L("Gold", off, .35, 1), L("Terracotta", cup, .7), L("Wax", wax, .4), L("Flower", flowers, .7)])


# ================================================================ wicker figure
def wicker():
    W1, W2, CORE, T, TD, ROPE = "#c29a58", "#a67c40", "#5e4526", "#7a5433", "#4e341f", "#d6bd80"
    wk, frame_, ties = [], [], []
    def limb_(n, a, b, prof, cnt=6, turns=.8, r=.038, bands=4, core=True):
        """A woven tube from a to b: dark core, willow rods spiralling both ways, bound with rings. prof: [(t, radius)]."""
        a, b = V(*a), V(*b); d = b-a; y = unit(d); x = unit(np.cross(y, (0, 0, 1))) if abs(y[2]) < .95 else V(1, 0, 0); z = np.cross(x, y)
        rad_ = lambda t: float(np.interp(t, [p[0] for p in prof], [p[1] for p in prof]))
        if core: wk.append(spl(n+"_core", [(*(a+d*t), rad_(t)*.80) for t in np.linspace(0, 1, 7)], CORE))
        ln = np.linalg.norm(d); m = 13
        for h, col in ((1, W1), (-1, W2)):
            for k in range(cnt):
                pts = []
                for i in range(m):
                    t = i/(m-1); ang = 2*math.pi*(k/cnt+h*turns*t)+(.0 if h > 0 else .2); rr = rad_(t)*(1.0 if h > 0 else .95)
                    pts.append((*(a+d*t+x*math.cos(ang)*rr+z*math.sin(ang)*rr), r))
                wk.append(spl(f"{n}_{h}_{k}", pts, col))
        for j in range(bands):
            t = j/(bands-1) if bands > 1 else .5; t = .03+.94*t; rr = rad_(t)+.012; p = a+d*t
            ties.append(spl(f"{n}_band{j}", [(*(p+x*math.cos(q)*rr+z*math.sin(q)*rr), .040) for q in np.linspace(0, 2*math.pi, 13)], ROPE))
    for s in (1, -1):
        limb_(f"leg{s}", (s*.56, .12, 0), (s*.27, 1.82, 0), [(0, .13), (.12, .16), (.45, .23), (.55, .20), (1, .30)], 5, 1.0, .040, 4)
        limb_(f"arm{s}", (s*.46, 2.84, 0), (s*1.62, 2.20, .06), [(0, .24), (.4, .165), (.55, .18), (1, .105)], 5, .9, .036, 4)
        for j, (dx, dy, dz) in enumerate(((.40, -.02, .0), (.36, -.22, .06), (.25, -.37, .03), (.30, .16, -.02), (.08, -.40, -.02))):
            h0 = V(s*1.60, 2.21, .06)
            wk.append(spl(f"finger{s}{j}", [(*h0, .055), (*(h0+V(s*dx*.55, dy*.45, dz)), .038), (*(h0+V(s*dx, dy, dz*1.5)), .026)], (W1, W2)[j % 2]))
        ties.append(spl(f"wrist{s}", [(s*1.59+.0, 2.21+.11*math.sin(q), .06+.11*math.cos(q), .040) for q in np.linspace(0, 2*math.pi, 13)], ROPE))
        frame_ += [rod(f"pole{s}", (s*.60, 0, 0), (s*.25, 1.9, 0), .085, T), box(f"foot{s}", [s*.58, .075, 0], [.34, .15, 1.0], TD, round=.15),
                   rod(f"brace{s}a", (s*.58, .12, .44), (s*.53, .62, 0), .048, T), rod(f"brace{s}b", (s*.58, .12, -.44), (s*.53, .62, 0), .048, T), ball(f"pole_end{s}", [s*1.66, 2.19, .06], .10, TD)]
        frame_.append(rod(f"armpole{s}", (0, 2.86, 0), (s*1.66, 2.19, .06), .060, T))
    limb_("torso", (0, 1.74, 0), (0, 3.02, 0), [(0, .40), (.14, .37), (.34, .30), (.70, .50), (.88, .52), (1, .24)], 8, .55, .042, 0)
    for j, (y, rr) in enumerate(((1.80, .405), (2.18, .315), (2.70, .535), (2.90, .46))):
        ties.append(spl(f"tband{j}", [(rr*math.sin(q), y, rr*math.cos(q), .046) for q in np.linspace(0, 2*math.pi, 17)], ROPE))
    limb_("neck", (0, 2.98, 0), (0, 3.20, 0), [(0, .19), (1, .14)], 6, .3, .038, 0)
    limb_("head", (0, 3.14, 0), (0, 3.88, 0), [(0, .13), (.2, .27), (.5, .325), (.78, .27), (.94, .14), (1, .04)], 7, .5, .036, 0)
    ties.append(spl("brow_band", [(.318*math.sin(q), 3.58, .318*math.cos(q), .042) for q in np.linspace(0, 2*math.pi, 17)], ROPE))
    face = [ball("eye", [.11, 3.49, .31], [.15, .11, .16], "#241a10", mirror="x"), spl("mouth", [(-.09, 3.31, .28, .030), (0, 3.295, .31, .034), (.09, 3.31, .28, .030)], "#241a10")]
    for k in range(9):
        a = 2*math.pi*k/9; wk.append(spl(f"tuft{k}", [(0, 3.80, 0, .05), (.12*math.sin(a), 3.98+.04*(k % 3), .12*math.cos(a), .032), (.27*math.sin(a), 4.04+.05*(k % 2), .27*math.cos(a), .022)], (W1, W2)[k % 2]))
    frame_ += [rod("spine", (0, 1.7, 0), (0, 3.2, 0), .09, T), box("hipbeam", [0, 1.80, 0], [.80, .15, .15], TD, round=.15),
               box("sill", [0, .06, -.02], [1.3, .12, .14], TD, round=.15)]
    wk.append(grp("face", face))
    return ("Four-metre man of willow on a timber frame. Each limb, the waisted torso and the head are dark cores wrapped in rods spiralling both ways and bound with rope rings; splayed rod fingers, hollow eyes and mouth, a tuft of rod ends. Timber leg poles on braced sill feet and an arm pole showing at the hands.",
            tags("sculpture", ["wicker man", "wicker figure", "willow man", "effigy", "festival figure"], "ground", {"Wicker": M("wicker", hollow=True), "Wood": M("lumber"), "Rope": M("rope")}, depicts="man", setting=["forest", "temple"]),
            [L("Wicker", wk, .85), L("Wood", frame_, .8), L("Rope", ties, .9)])


# ================================================================ food
def joint():
    BOARD, BD, SKIN, SD, MEAT, MD, FAT, BONE, AR, AG, AY, HERB, STEM = "#9a6a3c", "#6b4525", "#b5642a", "#7e3d18", "#dc9078", "#b96650", "#f1dcae", "#ede2c4", "#c02f2a", "#86a834", "#e3b233", "#4f7a34", "#5a3a20"
    board = [box("slab", [0, .019, 0], [.50, .038, .32], BOARD, round=.3), ball("oval_l", [-.245, .019, 0], [.15, .04, .32], BOARD), ball("oval_r", [.245, .019, 0], [.15, .04, .32], BOARD),
             cyl("flat", [0, .5, 0], 1, .924, BOARD, mode="intersect") if False else box("trim", [0, .019, 0], [1, .038, 1], BOARD, mode="intersect"),
             box("groove", [0, .040, 0], [.47, .016, .27], BD, mode="sub", round=.2), box("island", [0, .032, 0], [.435, .012, .235], BOARD, round=.2),
             box("plank_l", [0, .03, .052], [1, .04, .006], BD, mode="seam", blend=.004), box("plank_l2", [0, .03, -.056], [1, .04, .006], BD, mode="seam", blend=.004)]
    mass = [ball("ham", [-.055, .118, -.008], [.245, .175, .185], SKIN), spl("shank", [(.0, .118, -.008, .074), (.085, .113, -.008, .052), (.138, .118, -.008, .034)], SKIN, .025)]
    cut = [box("carved", [-.215, .12, -.008], [.14, .4, .4], MEAT, mode="sub", rotate=[0, -8, 0]), box("base", [0, -.062, 0], [1, .2, 1], SKIN, mode="sub")]
    score = []
    for i in range(-2, 4):
        for k_, sg in enumerate((1, -1)):
            score.append(box(f"score{i}_{k_}", [-.04+i*.056, .16, -.008], [.005, .5, .5], "#8a4418", rotate=[0, sg*40, sg*16], mode="seam", blend=.0045))
    F_ = Field(mass)
    for i, (x, z) in enumerate(((-.095, -.01), (-.06, .032), (-.06, -.052), (-.025, -.01), (.01, .03), (.01, -.048), (.045, -.01), (-.095, .058))):
        p_, n_ = F_.hit(V(x, .6, z), V(0, -1, 0)); score.append(ball(f"clove{i}", R(p_), [.012, .012, .012], "#3f2010"))
    score += cut[:0]
    pork = [grp("leg", mass+[x for x in score if x["name"].startswith("score")]+cut+[x for x in score if x["name"].startswith("clove")])]
    cx = -.146
    face = [grp("face", [ball("outer", [0, .117, 0], [.010, .148, .156], FAT), ball("lean", [-.003, .114, 0], [.010, .116, .124], MEAT), ball("core", [-.0055, .110, .008], [.009, .052, .062], MD),
                         ball("vein", [-.007, .140, -.022], [.008, .014, .05], FAT), ball("bone_end", [-.007, .098, .018], [.012, .028, .028], BONE)], at=[cx+.001, 0, -.008], rotate=[0, -8, 0])]
    bone = [rod("bone", (.125, .117, -.008), (.205, .127, -.008), .0175, BONE, round=.2), ball("knob_a", [.208, .136, -.006], [.038, .038, .038], BONE), ball("knob_b", [.208, .120, -.014], [.038, .038, .038], BONE), ball("cuff", [.140, .118, -.008], [.035, .055, .055], FAT)]
    def slice_(n, at, rot_): return grp(n, [cyl("fat", [0, 0, 0], .058, .012, SKIN, round=.3), cyl("rind", [.004, .0015, 0], .052, .012, FAT, round=.3), cyl("lean", [.007, .003, 0], .044, .012, MEAT, round=.3), ball("core", [.014, .0085, .006], [.038, .006, .03], MD)], at=at, rotate=rot_)
    slices = [slice_("slice1", [-.192, .045, .045], [0, 15, 4]), slice_("slice2", [-.175, .057, .092], [0, -25, 9])]
    def apple(n, x, z, c, c2, d=.076, tilt=0):
        return grp(n, [ball("body", [0, 0, 0], [d, d*.90, d], c), ball("blush", [d*.12, d*.05, d*.12], [d*.80, d*.82, d*.80], c2), ball("dimple", [0, d*.50, 0], [d*.34, d*.22, d*.34], c, mode="sub", blend=.006), ball("foot", [0, -d*.50, 0], [d*.3, d*.14, d*.3], c, mode="sub")], at=[x, .036+d*.42, z], rotate=[tilt, 0, tilt])
    apples = [apple("apple1", .075, .097, AR, "#cf4030"), apple("apple2", .162, .072, AG, "#a9bd3c", .070, 8), apple("apple3", .175, -.085, AR, "#d8632c", .072, -10), apple("apple4", -.150, -.092, AY, "#d1492c", .066, 6)]
    stalks = [rod(f"stalk{i}", (x, .036+d*.76, z), (x+.008, .036+d*.76+.028, z), .004, STEM) for i, (x, z, d) in enumerate(((.075, .097, .076), (.162, .072, .070), (.175, -.085, .072), (-.150, -.092, .066)))]
    herbs = []
    for k, path in enumerate((((-.09, .045, .110), (-.03, .048, .128), (.028, .046, .118)), ((.02, .046, -.115), (.08, .056, -.110), (.13, .052, -.125)), ((.135, .048, .015), (.19, .044, .02), (.23, .043, .055)), ((-.02, .198, -.01), (.03, .185, .01), (.065, .165, .035)))):
        pts = [V(*p) for p in path]; herbs.append(spl(f"sprig{k}", [(*p, .0055) for p in pts], STEM if False else "#3f5c24"))
        for i in range(6):
            t = i/5; p = pts[0]*(1-t)**2+pts[1]*2*t*(1-t)+pts[2]*t*t
            for s in (1, -1):
                yaw = 40*s+math.degrees(math.atan2(-(pts[2]-pts[0])[2], (pts[2]-pts[0])[0]))
                q = p+rot([0, yaw, 0]) @ V(.016, .002, 0)
                herbs.append(ball(f"leaf{k}_{i}_{s}", R(q), [.033, .008, .013], (HERB, "#679440")[(i+k) % 2], rotate=[0, round(yaw, 1), 12]))
    return ("A wooden platter with a juice groove. A scored roast leg of pork, its carved end showing fat, pink meat and bone, the knuckle bone standing out of the shank; two carved slices, four apples with stalks, sprigs of herbs.",
            tags("roast", ["roast pork", "joint of meat", "ham", "roast on a platter", "feast food", "meat"], "surface", {"Wood": M("lumber"), "Meat": M("meat"), "Bone": M("bone"), "Fruit": M("fruit"), "Herb": M("herb")}, setting=["tavern", "home"]),
            [L("Wood", board, .6), L("Meat", pork+face+slices, .45), L("Bone", bone, .5), L("Fruit", apples+stalks, .35), L("Herb", herbs, .7)])


def bread():
    BOARD, BD, CRUST, CR2, CRUMB, FLOUR, BUT, CER, CB, ST = "#9a6a3c", "#6b4525", "#bd7a38", "#d29548", "#eed9a4", "#f6ead0", "#f8d44a", "#e9e2cf", "#2f5f9e", "#7a5230"
    board = [cyl("disc", [-.02, .009, 0], .150, .018, BOARD, round=.2), box("handle", [-.175, .009, 0], [.07, .018, .05], BOARD, round=.3), cyl("hole", [-.185, .009, 0], .011, .05, BD, mode="sub"),
             box("grain", [0, .012, .045], [1, .02, .004], BD, mode="seam", blend=.0025), box("grain2", [0, .012, -.05], [1, .02, .004], BD, mode="seam", blend=.0025)]
    P = [(0, .018), (.074, .019), (.094, .026), (.103, .044), (.099, .066), (.084, .087), (.058, .102), (.030, .109), (0, .111)]
    loaf = [lathe("dome", [-.055, 0, -.012], [[r, y] for r, y in P[1:]] and [[.072, .018], [.094, .026], [.103, .044], [.099, .066], [.084, .087], [.058, .102], [.030, .109], [0, .111]], CRUST)]
    # the cross: two wedges cut into the top
    def vee(n, yaw): return grp(n, [box("v", [0, 0, 0], [.34, .042, .042], CRUMB, rotate=[45, 0, 0])], at=[-.055, .112, -.012], rotate=[0, yaw, 0], mode="sub", blend=.006)
    loaf += [vee("cross_a", 25), vee("cross_b", 115)]
    crumbs = []
    rng = random.Random(2)
    for i in range(34):
        a = rng.uniform(0, 6.28); r = rng.uniform(.028, .078); 
        if min(abs(math.sin(a-math.radians(-25))), abs(math.sin(a-math.radians(-115))))*r < .030: continue
        y = float(np.interp(r, [p[0] for p in P[3:]][::-1], [p[1] for p in P[3:]][::-1]))
        crumbs.append(ball(f"flour{i}", [round(-.055+r*math.cos(a), 4), round(y-.001, 4), round(-.012+r*math.sin(a), 4)], [.016, .006, .012], (FLOUR, CR2)[i % 3 == 2], rotate=[0, rng.uniform(0, 180), 0]))
    patches = [grp(f"floured{q}", [ball("patch", [0, 0, 0], [.050, .010, .050], FLOUR)], at=R((-.055+.042*math.cos(math.radians(20+90*q)), .1015, -.012+.042*math.sin(math.radians(20+90*q))))) for q in range(4)]
    dish = [box("base", [.105, .030, .060], [.115, .024, .082], CER, round=.35), box("well", [.105, .044, .060], [.092, .012, .060], CER, mode="sub", round=.3),
            box("foot", [.105, .020, .060], [.095, .008, .062], CB, round=.3)]
    butter = [box("block", [.096, .056, .060], [.060, .038, .042], BUT, round=.2), box("slice_cut", [.135, .056, .060], [.010, .06, .06], BUT, mode="sub"),
              box("pat", [.140, .047, .060], [.010, .034, .040], BUT, round=.2, rotate=[0, 0, -28]), spl("curl", [(.078, .077, .048, .006), (.094, .078, .070, .006), (.112, .077, .056, .006)], "#fbe27c")]
    knife = [spl("handle", [(-.01, .026, .128, .0095), (.055, .026, .132, .0085)], ST), box("blade", [.103, .023, .134], [.105, .008, .022], "#b9bfc4", round=.4), cyl("collar", [.056, .026, .132], .011, .012, "#b08d3f", axis="x", round=.3)]
    return ("A round bread board with a handle; a domed soda loaf deeply cut with a cross showing pale crumb, floured patches; a glazed butter dish with a cut block of butter and a pat; a butter knife.",
            tags("bread", ["soda bread", "bread and butter", "loaf", "irish bread", "food"], "surface", {"Wood": M("lumber"), "Bread": M("bread"), "Ceramic": M("ceramic"), "Butter": M("butter"), "Metal": M("steel")}, setting=["home", "tavern"]),
            [L("Wood", board+[knife[0]], .6), L("Bread", [grp("loaf", loaf), *crumbs], .8), L("Ceramic", dish, .25), L("Butter", butter, .45), L("Metal", knife[1:], .35, 1)])


# ================================================================ warp-weighted loom
def loom():
    W, WD, WL, WARP, G, G2, RED, CRM, ST, STD = "#8a5a34", "#5e3b22", "#b98d5a", "#e6d6ae", "#3f6a48", "#6d9460", "#b23a2c", "#efe2bf", "#9a968a", "#77736a"
    lean = 13; H = 1.95; a = math.radians(lean)
    def P(x, s, out=0): return V(x, s*math.cos(a)+out*math.sin(a), .34-s*math.sin(a)+out*math.cos(a))
    wood = []
    for sx in (1, -1):
        wood += [rod(f"upright{sx}", P(sx*.74, .0), P(sx*.74, H), .055, W, round=.2),
                 rod(f"fork_a{sx}", P(sx*.74, H-.04), P(sx*.74, H+.14, .085), .036, W, round=.3), rod(f"fork_b{sx}", P(sx*.74, H-.04), P(sx*.74, H+.14, -.085), .036, W, round=.3),
                 rod(f"rear{sx}", P(sx*.76, H*.84), (sx*.80, .02, -.56), .044, WD, round=.2), rod(f"side_tie{sx}", (sx*.775, .45, P(sx*.74, .45)[2]), (sx*.785, .45, -.45), .030, WD),
                 rod(f"bracket{sx}", P(sx*.74, .84), P(sx*.74, .84, .25), .034, WL, round=.2), rod(f"bracket_lip{sx}", P(sx*.74, .84, .235), P(sx*.74, .93, .235), .022, WL)]
    wood += [rod("beam", P(-.90, H+.05), P(.90, H+.05), .060, WD, round=.3), rod("beam_pin", P(.86, H-.07), P(.86, H+.17), .022, WL, round=.3),
             rod("shed_rod", P(-.80, .50, .01), P(.80, .50, .01), .030, WL, round=.3), rod("heddle", P(-.82, .875, .22), P(.82, .875, .22), .032, WL, round=.3), rod("rear_tie", (-.80, .30, -.49), (.80, .30, -.49), .030, WD)]
    top, bot = H+.02, 1.02; w = 1.20
    def strip(n, x, s, wd, ln, c, out=.07, t=.022):
        return box(n, R(P(x, s, out)), [wd, ln, t], c, rotate=[-lean, 0, 0])
    cloth = [strip("cloth", 0, (top+bot)/2, w, top-bot, G, .062, .026), rod("roll", P(-.61, H+.05), P(.61, H+.05), .082, G)]
    checks = []
    for i, x in enumerate((-.45, -.15, .15, .45)):
        checks += [strip(f"band_v{i}", x, (top+bot)/2, .095, top-bot, G2, .066, .026), strip(f"line_v{i}", x+.135, (top+bot)/2, .030, top-bot, CRM, .068, .026), strip(f"red_v{i}", x, (top+bot)/2, .028, top-bot, RED, .072, .024)]
    for i, s in enumerate((1.17, 1.47, 1.77)):
        checks += [strip(f"band_h{i}", 0, s, w, .095, G2, .069, .025), strip(f"red_h{i}", 0, s, w+.006, .028, RED, .074, .024), strip(f"line_h{i}", 0, s+.135, w+.004, .028, CRM, .073, .022)]
    warp, weights = [], []
    n = 16
    for i in range(n):
        x = -w/2+.035+i*(w-.07)/(n-1); front = i % 2 == 0
        p0 = P(x, bot+.02, .062); p1 = P(x, .50, .058 if front else -.035); 
        end = V(x, .26, p1[2]+.005) if front else V(x, .27, p1[2])
        warp.append(spl(f"warp{i}", [(*p0, .0135), (*p1, .0135), (*end, .0135)], (WARP, "#d9c28f")[(i//2) % 2]))
    groups = 8
    for g in range(groups):
        x = -w/2+.035+(g*2+.5)*(w-.07)/(n-1); front = True
        z = (P(x, .50, .058)[2]+P(x, .50, -.035)[2])/2
        yy = .165+(.022 if g % 2 else 0)
        for i, zz in ((g*2, P(x, .50, .058)[2]+.005), (g*2+1, P(x, .50, -.035)[2])):
            xx = -w/2+.035+i*(w-.07)/(n-1)
            warp.append(spl(f"tie{i}", [(xx, .28, zz, .012), (x, yy+.075, z, .012)], WARP))
        weights.append(grp(f"weight{g}", [cyl("disc", [0, 0, 0], .072, .062, (ST, STD)[g % 2], axis="z", round=.55), cyl("bore", [0, 0, 0], .024, .3, "#3c3a34", axis="z", mode="sub")], at=R((x, yy, z)), rotate=[0, (-1)**g*9, 0]))
        warp.append(spl(f"loop{g}", [(x, yy+.08, z, .013), (x, yy+.02, z+.038, .013), (x, yy-.005, z, .013), (x, yy+.02, z-.038, .013), (x, yy+.08, z, .013)], WARP))
    heddles = [spl(f"leash{i}", [(*P(-w/2+.035+(2*i+1)*(w-.07)/(n-1), .70, -.0), .0105), (*P(-w/2+.035+(2*i+1)*(w-.07)/(n-1), .87, .22), .0105)], CRM) for i in range(8)]
    shuttle = [box("sword", R(P(.05, .985, .10)), [1.36, .060, .022], WL, round=.6, rotate=[-lean, 0, 0])]
    return ("Two forked uprights leaning back, propped by rear legs, carry the cloth beam; woven green, red and cream check hangs from it with its roll, the warp splits over a shed rod and a heddle rod on brackets, leashes and a weaving sword, and ends in bunches tied to eight ring-shaped stone weights.",
            tags("loom", ["warp-weighted loom", "weaving loom", "upright loom", "weaving frame"], "ground", {"Wood": M("lumber"), "Wool": M("wool"), "Rope": M("linen"), "Stone": M("stone")}, setting=["home"]),
            [L("Wood", wood+shuttle, .75), L("Wool", cloth+checks, .95), L("Rope", warp+heddles, .9), L("Stone", weights, .85)])


def register(d):
    for t, f in (("statues/boar_bronze", boar), ("statues/salmon_knowledge", salmon), ("vehicles/currach_boat", currach), ("plants/tree_oak_mistletoe", oak), ("plants/tree_clootie", clootie),
                 ("garden/well_holy", well), ("monuments/wicker_figure", wicker), ("food/feast_joint_platter", joint), ("food/bread_soda", bread), ("workshop/loom_warp_weighted", loom)):
        d("celtic/props/"+t, f)
