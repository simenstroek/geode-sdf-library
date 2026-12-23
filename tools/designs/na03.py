"""Native American small props: beater, rattle, dreamcatcher, pouches, bags, snowshoes, ladle, metate, awl, spoon, antler.  python tools/designs/na03.py [id ...]"""
import sys, json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/designs"))
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L
from na02 import R, spl, rod, wrap, feather, T

WOOD, WOOD_P, WOOD_D = "#9a5c32", "#b9804a", "#4a2f20"
HIDE, HIDE_P, HIDE_D = "#c9a05e", "#e0c894", "#8f6a38"
LEA, LEA_D, THONG, SINEW = "#8a4f2a", "#5e3620", "#b98d5a", "#d8c49a"
RED, TEAL, BLUE, CREAM = "#a63a2b", "#3fa7a0", "#2f5f8f", "#eee4cc"
BONE, BONE_D, BONE_C = "#dccfae", "#8f7a55", "#b89a6a"

def lat(n, prof, c, y=0, **k): return lathe(n, [0, y, 0], [[round(a, 4), round(b, 4)] for a, b in prof], c, **k)
def interp(P, y):
    for (r0, a), (r1, b) in zip(P, P[1:]):
        if a <= y <= b: return r0+(r1-r0)*(y-a)/(b-a)
    return P[-1][0] if y > P[-1][1] else P[0][0]
def band(n, P, y0, y1, d, c, **k):
    ys = [y0]+[y for _, y in P if y0 < y < y1]+[y1]
    return lat(n, [(interp(P, y)+d, y) for y in ys], c, **k)
def hoop(n, at, ro, ri, t, c, **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, t, c, axis="z", round=.6), cyl("i", [0, 0, 0], ri, t+.1, c, axis="z", mode="sub")], at=at, **k)
def yring(n, y, r, w, c, **k):
    """Torus round the y axis."""
    return lat(n, [(r-w*.6, y-w), (r+w*.5, y-w*.6), (r+w, y), (r+w*.5, y+w*.6), (r-w*.6, y+w)], c, **k)

# ---------------------------------------------------------------- drum beater
def drum_beater():
    stick = [lat("shaft", [(.012, 0), (.020, .006), (.021, .025), (.0175, .04), (.0165, .20), (.0185, .33)], WOOD_P),
             cyl("collar_ring", [0, .205, 0], .0225, .016, WOOD, round=.7)]
    for i, (y, h, c) in enumerate(((.045, .026, TEAL), (.074, .018, CREAM), (.101, .030, RED), (.132, .018, TEAL), (.158, .026, RED))):
        stick.append(cyl(f"paint{i}", [0, y, 0], .0195, h, c, round=.15))
    P = [(.022, .305), (.040, .322), (.054, .350), (.060, .378), (.058, .405), (.048, .428), (.028, .444), (0, .450)]
    head = [lat("pad", P, HIDE_P)]
    head += [lat("neck", [(.028, .275), (.022, .296), (.026, .315)], HIDE_P),
             grp("skirt", [lat("flare", [(.040, .250), (.032, .275), (.024, .296)], HIDE), box("slit", [0, .253, 0], [.10, .036, .007], HIDE, mode="sub", repeat=rad(5, 0))])]
    paint = grp("petals", [grp("petal", [ball("leaf", [0, 0, 0], [.030, .085, .022], RED)], at=[0, .338, .046], rotate=[-14, 0, 0])], repeat=rad(5, 0))
    head.append(grp("Paint", [paint, band("skin", P, .305, .40, .0022, RED, mode="intersect")]))
    tie = [wrap("tie", .286, .310, .0285, .009, LEA, tilt=4), ball("knot", [0, .298, .030], .022, LEA)]
    return ("Mass: turned stick with a knob grip, egg-shaped stuffed hide head (lathe). Trim: painted bands on the grip, red leaf petals clipped to the head. "
            "Added: slit hide skirt under the head, wound tie and knot. Symmetry: radial.",
            T("drumstick", ["drum beater", "drum stick", "mallet", "beater"], {"Wood": {"material": "lumber", "finish": ["painted"]}, "Hide": {"material": "rawhide"}, "Leather": {"material": "leather"}}),
            [L("Wood", stick, .45), L("Hide", head, .85), L("Leather", tie, .7)])

# ---------------------------------------------------------------- gourd rattle
def rattle_gourd():
    cy, r = .262, .090
    P = [(.026, .150), (.025, .168), (.034, .182)] + [(r*math.sin(a), cy-r*.96*math.cos(a)) for a in [math.radians(d) for d in (30, 45, 62, 80, 95, 112, 130, 148, 164)]] + [(.016, .3495), (0, .351)]
    gourd = [lat("gourd", P, "#bd7a2c"), lat("stem", [(.020, .340), (.012, .356), (.014, .372), (.018, .378), (0, .381)], "#7a5424")]
    gourd += [cyl(f"ring{i}", [0, y, 0], .12, .005, "#6e3f16", mode="seam", blend=.004) for i, y in enumerate((.212, .318))]
    dots = grp("dots", [ball("dot", [0, 0, 0], .018, "#5f3512")], at=[0, cy, 0], repeat=rad(12, r*1.005))
    gourd.append(grp("Dots", [dots], mode="sub"))
    handle = [lat("handle", [(.012, 0), (.022, .006), (.024, .022), (.0175, .040), (.018, .10), (.020, .145), (.021, .20)], WOOD)]
    tie = [wrap("neck_wrap", .146, .170, .028, .008, SINEW, tilt=3), wrap("stem_wrap", .354, .368, .0145, .007, SINEW)]
    return ("Mass: one turned gourd (bulb and short neck) on a turned wooden handle. Cut: two incised rings and a ring of drilled dots. Added: stem nub, sinew windings. Symmetry: radial.",
            T("rattle", ["gourd rattle", "shaker", "maraca", "instrument"], {"Gourd": {"material": "plant", "hollow": True}, "Wood": {"material": "lumber"}, "Sinew": {"material": "sinew"}}),
            [L("Gourd", gourd, .3), L("Wood", handle, .45), L("Sinew", tie, .8)])

# ---------------------------------------------------------------- dreamcatcher
def dreamcatcher():
    cy, r = .455, .185
    wood = [hoop("hoop", [0, cy, 0], r+.014, r-.014, .030, WOOD_P)]
    wraps = [grp("wraps", [box("wrap", [0, r, 0], [.030, .040, .038], LEA, round=.35)], at=[0, cy, 0], repeat=rad(8, 0, "z"))]
    n = 9; radii = (r-.012, .122, .078, .040)
    def p(k, j):
        a = math.radians(j*360/n+(k % 2)*180/n)
        return [radii[k]*math.sin(a), cy+radii[k]*math.cos(a), 0]
    web = []
    for k in range(3):
        for j in range(n):
            for s, jj in enumerate((j, j-1 if k % 2 == 0 else j+1)):
                web.append(rod(f"web{k}_{j}_{s}", p(k, j), p(k+1, jj), .0058, SINEW))
    web += [hoop("eye", [0, cy, 0], .044, .031, .013, SINEW)]
    beads = [ball("centre", [.022, cy-.030, .004], .030, TEAL)]
    loop = [rod("loop_l", [-.006, cy+r, 0], [-.014, cy+r+.085, 0], .008, LEA), rod("loop_r", [.006, cy+r, 0], [.016, cy+r+.090, 0], .008, LEA)]
    fe = []
    for i, (a, l, drop) in enumerate(((-66, .175, .030), (-33, .195, .040), (0, .235, .045), (33, .195, .040), (66, .175, .030))):
        x, y = (r+.004)*math.sin(math.radians(a)), cy-(r+.004)*math.cos(math.radians(a))
        y1 = y-drop
        loop.append(rod(f"hang{i}", [x, y, 0], [x, y1-.012, 0], .0065, LEA))
        beads += [ball(f"bead{i}", [x, y1+.014, 0], .024, TEAL), ball(f"bead_r{i}", [x, y1-.004, 0], .022, RED)]
        fe.append(feather(f"feather{i}", R([x, y1-.008, 0]), l, l*.33, .016, tip="#54382a", tilt=180, quill=THONG))
    return ("Mass: a wooden hoop (ring). Added: a netted web of three rounds of crossing cords to a small eye, wrap bindings (radial repeat), hanging loop, "
            "five beaded drops with feathers, the middle one longest. Symmetry: mirrored in x.",
            T("dreamcatcher", ["dream catcher", "charm", "talisman", "wall hanging"], {"Wood": {"material": "lumber"}, "Leather": {"material": "leather"}, "Sinew": {"material": "sinew"}, "Glass": {"material": "clear_glass"}, "Feather": {"material": "feather"}}, mount="wall"),
            [L("Wood", wood, .5), L("Leather", wraps+loop, .75), L("Sinew", web, .75), L("Glass", beads, .3), L("Feather", fe, .85)])

def rosette(n, at, r, c0=TEAL, c1=RED, c2=CREAM, n_=10):
    x, y, z = at
    return [cyl(f"{n}_back", [x, y, z], r, .014, c2, axis="z", round=.3), grp(f"{n}_petals", [ball("p", [0, 0, 0], [r*.55, r*.55, .016], c0)], at=[x, y, z+.006], repeat=rad(n_, r*.9, "z")),
            cyl(f"{n}_mid", [x, y, z+.006], r*.55, .014, c1, axis="z", round=.4), ball(f"{n}_eye", [x, y, z+.013], [r*.5, r*.5, .012], c2)]

# ---------------------------------------------------------------- gathered pouch (2x)
def pouch_medicine():
    P = [(.085, 0), (.135, .012), (.172, .050), (.188, .110), (.182, .165), (.158, .225), (.118, .285), (.082, .330), (.068, .358), (.074, .385), (.098, .425), (.116, .470), (.112, .490)]
    pleats = grp("pleats", [cyl("pleat", [0, 0, 0], .020, .20, HIDE, rotate=[-26, 0, 0])], at=[0, .295, 0], repeat=rad(11, .123), mode="sub", blend=.022)
    flutes = grp("flutes", [cyl("flute", [0, 0, 0], .030, .12, HIDE, rotate=[18, 0, 0])], at=[0, .465, 0], repeat=rad(9, .128), mode="sub", blend=.012)
    body = [lat("bag", P, HIDE), pleats, flutes,
            lat("mouth", [(.0, .385), (.045, .41), (.072, .45), (.090, .50), (.095, .52)], "#7a5830", mode="sub", blend=.008),
            cyl("seam", [0, .028, 0], .3, .006, HIDE_D, mode="seam", blend=.005),
            ball("sag_l", [-.095, .075, .075], [.17, .13, .13], HIDE, blend=.04), ball("sag_r", [.09, .060, .085], [.15, .11, .12], HIDE, blend=.04)]
    cord = [yring("draw", .356, .072, .011, LEA), grp("knots", [ball("knot", [0, 0, 0], [.026, .040, .026], LEA)], at=[0, .356, 0], repeat=rad(12, .082))]
    for s in (-1, 1):
        for i, (dx, end, dz) in enumerate(((0, .075, .02), (.028, .115, -.015))):
            cord.append(spl(f"thong{s}{i}", [[s*.078, .356, dz, .0095], [s*(.150+dx*.4), .300, dz+.01, .0095], [s*(.196+dx), .200, dz+.015, .0095], [s*(.206+dx), end, dz+.02, .009]], LEA_D))
    beads = []
    for s in (-1, 1):
        beads += [cyl(f"tube{s}", [s*.197, .205, .035], .016, .030, TEAL, round=.5), cyl(f"tube_r{s}", [s*.201, .178, .037], .015, .022, RED, round=.5)]
    by = .165
    beads += [band("belt", P, by-.017, by+.017, .007, CREAM),
              grp("zig", [grp("tri", [box("d", [0, 0, 0], [.024, .024, .06], TEAL, rotate=[0, 0, 45])], at=[0, by, 0], repeat=rad(20, .19)), band("clip", P, by-.017, by+.017, .010, TEAL, mode="intersect")]),
              grp("zig_r", [grp("turn", [grp("tri", [box("d", [0, 0, 0], [.017, .017, .06], RED, rotate=[0, 0, 45])], at=[0, by, 0], repeat=rad(20, .19))], rotate=[0, 9, 0]), band("clip", P, by-.017, by+.017, .0105, RED, mode="intersect")])]
    z = interp(P, .225)+.002
    beads += rosette("medal", [0, .225, z], .042)
    tz = interp(P, by)+.014
    for i, (y, c) in enumerate(((.145, RED), (.120, TEAL), (.097, CREAM))):
        beads.append(cyl(f"drop{i}", [0, y, tz], .015, .025, c, round=.6))
    for i, dx in enumerate((-1, 0, 1)):
        cord.append(spl(f"tassel{i}", [[dx*.005, .095, tz, .009], [dx*.022, .055, tz+.004, .0085], [dx*.034, .012+.004*abs(dx), tz-.004, .0085]], LEA_D))
    return ("Mass: a turned soft bag, full belly, pinched neck, flared mouth. Cut: pleats round the neck, scalloped open mouth, base seam. Added: two sagging lumps, "
            "drawcord with gathers, hanging thongs with beads, a beaded belt, a rosette and a tassel. Symmetry: mirrored in x.",
            T("pouch", ["medicine pouch", "bag", "drawstring bag", "hide pouch"], {"Leather": {"material": "leather", "hollow": True}, "Leather_cord": {"material": "leather"}, "Glass": {"material": "clear_glass"}}, mount="surface", scale=2),
            [L("Leather", body, .85), L("Leather_cord", cord, .7), L("Glass", beads, .35)])

# ---------------------------------------------------------------- pillowed flat bags
class Pillow:
    """Soft flat bag: an ellipsoid cut to a rounded outline. outline(grow) gives intersect shapes (extruded in z)."""
    def __init__(s, ew, eh, d, yc, outline): s.ew, s.eh, s.d, s.yc, s.outline = ew, eh, d, yc, outline
    def body(s, n, c, grow=0, **k):
        return grp(n, [ball("lens", [0, s.yc, 0], [s.ew+2*grow, s.eh+2*grow, s.d+2*grow], c), grp("out", s.outline(c, grow), mode="intersect", blend=.02)], **k)
    def skin(s, n, art, grow, c, extra=()):
        return grp(n, art+[s.body("clip", c, grow, mode="intersect"), *extra])
    def z(s, x, y, grow=0):
        u = 1-(x/(s.ew/2+grow))**2-((y-s.yc)/(s.eh/2+grow))**2
        return (s.d/2+grow)*math.sqrt(max(0, u))
def front(n, x, y, w, h, c, r=0, **k): return box(n, [x, y, .1], [w, h, .2], c, **({"rotate": [0, 0, r]} if r else {}), **k)

# ---------------------------------------------------------------- belt with pouch
def belt_pouch():
    def outline(c, g):
        return [box("field", [0, .14+g/2, 0], [.290+2*g, .285+g, 1], c, round=.0),
                cyl("round_bottom", [0, .185, 0], .185+g, 1, c, axis="z", mode="intersect", blend=.02)]
    pw = Pillow(.42, .46, .130, .145, outline)
    edge_y, Rr = .128, .24
    disc = lambda c, dy=0, **k: cyl("curve", [0, edge_y+Rr+dy, 0], Rr, .6, c, axis="z", **k)
    flapc = "#d2a863"
    flap_cut = [disc(flapc, mode="intersect", blend=.012), box("sides", [0, .25, 0], [.286, .4, .6], flapc, mode="intersect", blend=.012)]
    body = [pw.body("bag", HIDE),
            pw.skin("flap", [box("s", [0, .22, .05], [.34, .26, .2], flapc)], .012, flapc, flap_cut),
            box("top_fold", [0, .262, -.008], [.262, .040, .064], flapc, round=.7),
            spl("welt", [[-.140, .215, .004, .010], [-.143, .12, .004, .010], [-.108, .040, .004, .010], [-.055, .010, .004, .010], [0, .004+.006, .004, .010], [.055, .010, .004, .010], [.108, .040, .004, .010], [.143, .12, .004, .010], [.140, .215, .004, .010]], HIDE_D)]
    lace = []
    pts = [(-.142, .19), (-.143, .15), (-.141, .11), (-.130, .075), (-.110, .044), (-.080, .022), (-.046, .011), (-.010, .008), (.026, .009), (.062, .015), (.094, .031), (.120, .057), (.136, .090), (.143, .130), (.142, .170)]
    for i, (x, y) in enumerate(pts):
        a = math.degrees(math.atan2(y-.15, x))+28
        lace.append(box(f"stitch{i}", [x*.985, y*.99+.002, .006], [.030, .011, .030], LEA, rotate=[0, 0, round(a, 1)], round=.5))
    bead = [pw.skin("trim", [box("s", [0, .2, .05], [.34, .3, .2], CREAM)], .018, CREAM, [disc(CREAM, mode="intersect"), disc(CREAM, .024, mode="sub"), box("sides", [0, .25, 0], [.280, .4, .6], CREAM, mode="intersect")]),
            pw.skin("trim_up", [front("l", -.128, .235, .022, .09, CREAM, 0), front("r", .128, .235, .022, .09, CREAM, 0)], .018, CREAM)]
    for i in range(13):
        a = math.radians(-33+i*5.5); x, y = (Rr-.012)*math.sin(a), edge_y+Rr-(Rr-.012)*math.cos(a)
        if abs(x) > .132: continue
        col = TEAL if i % 2 == 0 else RED
        bead.append(pw.skin(f"tooth{i}", [front("d", x, y, .016, .016, col, 45)], .021, col))
    for s in (-1, 1):
        for j, y in enumerate((.215, .245)):
            bead.append(pw.skin(f"side{s}{j}", [front("d", s*.128, y, .014, .014, RED if j else TEAL, 45)], .021, RED))
    ry = .185; rz = pw.z(0, ry, .012)+.002
    bead += rosette("medal", [0, ry, rz], .030, n_=9)
    ky = .128; kz = pw.z(0, ky, .012)+.006
    fr = [ball("knot", [0, ky, kz], [.030, .024, .022], LEA)]
    for i, (dx, end) in enumerate(((-.030, .034), (-.010, .016), (.012, .022), (.030, .045))):
        fr.append(spl(f"fringe{i}", [[dx*.2, ky, kz, .0075], [dx*.7, .085, pw.z(dx*.7, .085)+.010, .007], [dx, end, pw.z(dx, end)+.010, .0068]], LEA_D))
    by = .258
    belt = [grp("belt", [S("cylinder", "o", [0, 0, 0], [.480, .050, .215], LEA, round=.15), S("cylinder", "i", [0, 0, 0], [.448, .2, .183], LEA, mode="sub")], at=[0, by, -.125])]
    belt += [grp("holes", [cyl("hole", [0, 0, 0], .006, .06, "#2a170c", axis="z")], at=[-.045, by, -.230], repeat=lin(4, 1, 1, .030, 0, 0), mode="sub")]
    bz = -.236
    metal = [grp("buckle", [box("o", [0, 0, 0], [.072, .068, .018], "#9a9fa5", round=.25), box("i", [0, 0, 0], [.048, .044, .1], "#9a9fa5", mode="sub")], at=[.085, by, bz]),
             box("tongue", [.077, by, bz-.004], [.060, .010, .012], "#9a9fa5", round=.4)]
    return ("Mass: a pillowed hide pouch (ellipsoid cut to a rounded outline) hanging from an oval belt loop behind it. Trim: curved flap over the bulge, beaded edge and teeth clipped to it, welt. "
            "Added: whipstitch lacing, rosette, fringe tassel, buckle and belt holes. Symmetry: mirrored except the buckle.",
            T("belt", ["pouch", "belt pouch", "waist bag", "satchel"], {"Leather": {"material": "leather", "hollow": True}, "Leather_lace": {"material": "leather"}, "Glass": {"material": "clear_glass"}, "Steel": {"material": "iron"}}, mount="surface"),
            [L("Leather", body+belt, .85), L("Leather_lace", lace+fr, .65), L("Glass", bead, .35), L("Steel", metal, .35, .8)])

# ---------------------------------------------------------------- quilled shoulder bag
def bag_shoulder_quilled():
    H, FL = "#a8682f", "#bd7c3e"
    def outline(c, g):
        return [box("field", [0, .15+g/2, 0], [.300+2*g, .30+g, 1], c, round=.0),
                cyl("round_bottom", [0, .22, 0], .242+g, 1, c, axis="z", mode="intersect", blend=.025)]
    pw = Pillow(.44, .56, .120, .155, outline)
    ang = 24
    def vcut(c, dy=0, **k):
        # below-V region removed: two tilted half planes meeting in the middle
        t = math.tan(math.radians(ang)); y0 = .108+dy; h = .3
        return grp("vee", [box("l", [-h/2*math.cos(math.radians(ang))-0.0, y0+h/2*math.sin(math.radians(ang))-h/2*math.cos(math.radians(ang)), 0], [h, h, .6], c, rotate=[0, 0, -ang]),
                           box("r", [h/2*math.cos(math.radians(ang)), y0+h/2*math.sin(math.radians(ang))-h/2*math.cos(math.radians(ang)), 0], [h, h, .6], c, rotate=[0, 0, ang])], **k)
    body = [pw.body("bag", H),
            pw.skin("flap", [box("s", [0, .25, .05], [.34, .30, .2], FL)], .012, FL, [vcut(FL, mode="sub")]),
            box("top_fold", [0, .288, -.004], [.262, .036, .062], FL, round=.7)]
    holes = []
    for s in (-1, 1):
        for i in range(6):
            holes.append(pw.skin(f"stitch{s}{i}", [front("d", s*.130, .08+i*.035, .009, .014, LEA_D)], .016, LEA_D))
        for i in range(5):
            x = s*(.022+i*.025)
            holes.append(pw.skin(f"stitch_v{s}{i}", [front("d", x, .108+abs(x)*math.tan(math.radians(ang))+.013, .014, .009, LEA_D, s*ang)], .016, LEA_D))
    q = []
    for i in range(-7, 8):
        x = i*.0172; y = .178+abs(x)*.42
        q.append(pw.skin(f"quill{i+7}", [front("c", x, y+.022, .0105, .048, CREAM)], .019, CREAM))
        q.append(pw.skin(f"tip{i+7}", [front("r", x, y-.018, .0105, .034, RED)], .019, RED))
    ky = .108; kz = pw.z(0, ky, .012)+.006
    cord = [ball("knot", [0, ky+.006, kz], [.032, .030, .024], LEA_D)]
    for i, (dx, end) in enumerate(((-.028, .030), (-.009, .012), (.011, .020), (.028, .040))):
        cord.append(spl(f"tassel{i}", [[dx*.2, ky, kz, .0075], [dx*.8, .070, pw.z(dx*.8, .07)+.010, .007], [dx, end, pw.z(dx, end)+.010, .0068]], LEA_D))
    for s in (-1, 1):
        cord += [cyl(f"lug{s}", [s*.146, .252, 0], .022, .050, LEA_D, round=.35),
                 spl(f"side_a{s}", [[s*.150, .240, .012, .008], [s*.170, .170, .016, .008], [s*.160, .080, .016, .008], [s*.178, .014, .016, .0075]], LEA_D),
                 spl(f"side_b{s}", [[s*.152, .240, -.012, .008], [s*.160, .160, -.014, .008], [s*.178, .100, -.012, .008], [s*.166, .048, -.012, .0075]], LEA_D)]
    strap = [spl("strap", [[-.146, .255, 0, .014], [-.128, .350, -.004, .014], [-.070, .428, -.006, .014], [.010, .455, -.006, .014], [.085, .420, -.006, .014], [.098, .360, -.004, .014], [.128, .300, 0, .014], [.146, .255, 0, .014]], LEA)]
    return ("Mass: a pillowed hide bag (ellipsoid cut to a rounded-bottom outline). Trim: V-pointed flap over the bulge, stitch holes, a chevron of cream quills with red tips clipped to the flap. "
            "Added: arched shoulder strap on two lugs, hanging side thongs, tassel at the flap point. Symmetry: mirrored except the strap's arch.",
            T("bag", ["shoulder bag", "satchel", "quillwork bag", "pouch"], {"Leather": {"material": "leather", "hollow": True}, "Leather_strap": {"material": "leather"}, "Quill": {"material": "horn", "finish": ["painted"]}}, mount="surface"),
            [L("Leather", body+holes, .85), L("Leather_strap", strap+cord, .7), L("Quill", q, .35)])

# ---------------------------------------------------------------- snowshoes
def snowshoes_pair():
    W = [(.022, .16), (.030, .24), (.052, .32), (.085, .42), (.118, .53), (.140, .65), (.148, .76), (.142, .86), (.122, .945), (.090, 1.005), (.048, 1.045), (0, 1.060)]
    FR, LACE, BIND = "#b97b3a", "#dcc595", "#6d4428"
    def shoe():
        frame = [spl(f"side{i}", [[s*x, y, 0, .0165] for x, y in W[:-1]]+[[0, W[-1][1], 0, .0165]], FR) for i, s in enumerate((-1, 1))]
        frame += [rod("tail_l", [-.022, .17, 0], [-.013, .0165, 0], .017, FR), rod("tail_r", [.022, .17, 0], [.013, .0165, 0], .017, FR),
                  box("tail_tie", [0, .115, 0], [.064, .030, .044], BIND, round=.35)]
        frame += [box("bar_low", [0, .43, 0], [.182, .030, .022], FR, round=.3), box("bar_high", [0, .83, 0], [.292, .030, .022], FR, round=.3),
                  box("bar_toe", [0, .745, 0], [.296, .024, .022], FR, round=.3)]
        clip = lambda: lat("inside", W[:], LACE, mode="intersect")
        lace = grp("Web", [box("h", [0, .62, 0], [.4, .0115, .012], LACE, repeat=lin(1, 13, 1, 0, .066, 0)),
                           grp("d1", [box("d", [0, 0, 0], [.0115, 1.1, .012], LACE, repeat=lin(13, 1, 1, .058, 0, 0))], at=[0, .62, 0], rotate=[0, 0, 30]),
                           grp("d2", [box("d", [0, 0, 0], [.0115, 1.1, .012], LACE, repeat=lin(13, 1, 1, .058, 0, 0))], at=[0, .62, 0], rotate=[0, 0, -30]),
                           clip(), box("toe_hole", [0, .705, 0], [.105, .085, .2], LACE, mode="sub", round=.4)])
        strap = [grp("toe_strap", [cyl("o", [0, 0, 0], .078, .040, BIND, axis="z", round=.3), cyl("i", [0, 0, 0], .044, .2, BIND, axis="z", mode="sub"),
                                   box("lower", [0, -.06, 0], [.2, .12, .2], BIND, mode="intersect")], at=[0, .694, .006]),
                 box("strap_bar", [0, .655, .006], [.245, .022, .034], BIND, round=.4),
                 rod("tie_l", [-.070, .690, .012], [-.052, .752, .012], .010, BIND), rod("tie_r", [.070, .690, .012], [.052, .752, .012], .010, BIND)]
        return frame, lace, strap
    wood, lace, bind = [], [], []
    for n, x in (("l", -.155), ("r", .155)):
        f, w, s = shoe()
        wood.append(grp(f"shoe_{n}", f, at=[x, 0, 0])); lace.append(grp(f"web_{n}", [w], at=[x, 0, 0])); bind.append(grp(f"bind_{n}", s, at=[x, 0, 0]))
    bind.append(box("pair_tie", [0, .76, 0], [.050, .036, .046], BIND, round=.35))
    return ("Mass: two bent-wood frames (rounded toe, long tail) standing side by side. Repeats: the laced web is three repeated cord sets clipped to the frame outline by a turned profile. "
            "Added: two crossbars and a toe bar each, horseshoe toe binding, tail ties, a thong holding the pair. Symmetry: two equal shoes.",
            T("snowshoes", ["snow shoes", "snowshoe pair", "winter gear", "travel gear"], {"Wood": {"material": "lumber"}, "Rawhide": {"material": "rawhide"}, "Leather": {"material": "leather"}}, mount="ground"),
            [L("Wood", wood, .45), L("Rawhide", lace, .75), L("Leather", bind, .7)])

# ---------------------------------------------------------------- wooden ladle
def ladle_wood():
    C, CD = "#a35e30", "#7d4320"
    cy = .295
    bowl = grp("bowl", [ball("out", [0, cy, 0], [.152, .170, .134], C), box("front", [0, cy, .1], [.3, .3, .2], C, mode="sub"),
                        ball("in", [0, cy, .004], [.126, .144, .106], "#c07a42", mode="sub")])
    h = [spl("neck", [[0, .222, -.012, .022], [.000, .185, -.028, .018], [.006, .130, -.022, .0165], [.010, .075, -.004, .0185], [-.004, .040, .010, .022]], C),
         grp("end", [ball("tab", [0, 0, 0], [.066, .072, .030], C), cyl("eye", [0, -.006, 0], .0125, .1, CD, axis="z", mode="sub")], at=[-.010, .036, .012]),
         ball("root", [0, .220, -.016], [.050, .050, .032], C, blend=.02)]
    return ("Mass: a deep hemispherical bowl (hollow shell, open to the front) and one curved handle flowing out of its rim. Cut: hollow, hanging hole in the hooked end. Symmetry: nearly mirrored, handle sweeps.",
            T("ladle", ["wooden spoon", "dipper", "scoop", "serving spoon"], {"Wood": {"material": "lumber"}}),
            [L("Wood", [*h, bowl], .35)])

# ---------------------------------------------------------------- metate and mano
def metate_mano():
    G, GD, GL = "#8b867a", "#6f6b61", "#a29d90"
    def facets(n, at, rx, ry, rz, c, k, seed):
        import random
        r = random.Random(seed); out = []
        for i in range(k):
            a = 2*math.pi*(i+r.random()*.5)/k; e = r.uniform(-.55, .75)
            d = (math.cos(a)*math.cos(e), math.sin(e), math.sin(a)*math.cos(e))
            q = 1/math.sqrt((d[0]/rx)**2+(d[1]/ry)**2+(d[2]/rz)**2)
            yaw = math.degrees(math.atan2(-d[2], d[0])); pitch = math.degrees(math.asin(d[1]))
            p = [at[j]+d[j]*(q*1.02+.1) for j in range(3)]
            out.append(box(f"{n}{i}", R(p), [.2, .7, .7], c, mode="sub", rotate=[0, round(yaw, 1), round(pitch, 1)], blend=.012))
        return out
    slab = grp("slab", [box("rough", [0, .150, 0], [.500, .105, .315], G, round=.45),
                        cyl("ends", [0, .150, 0], .262, .3, G, mode="intersect", blend=.03),
                        ball("basin", [-.030, .232, .004], [.350, .100, .222], GL, mode="sub", blend=.014),
                        *facets("f", (0, .150, 0), .262, .10, .170, G, 9, 4)])
    legs = [grp(f"leg{i}", [lat("stub", [(.030, 0), (.040, .012), (.046, .06), (.058, .12)], GD)], at=[x, 0, z], rotate=[0, rot, 0]) for i, (x, z, rot) in enumerate(((-.170, .085, 0), (-.165, -.088, 30), (.165, .080, 10), (.170, -.085, 50)))]
    body = [*legs, slab]
    # union of legs and slab blended as one carved block
    body[-1]["blend"] = .02
    mano = [grp("mano", [box("roll", [0, 0, 0], [.092, .060, .275], "#a39a88", round=.95), box("flat", [0, -.075, 0], [.3, .1, .4], "#a39a88", mode="sub")], at=[.075, .218, -.002], rotate=[0, 24, 0])]
    hand = [grp("handstone", [box("loaf", [0, .030, 0], [.210, .062, .110], "#97907f", round=.9), box("floor", [0, -.05, 0], [.4, .1, .3], "#97907f", mode="sub")], at=[.215, 0, .180], rotate=[0, 28, 0])]
    return ("Mass: a thick rounded-oval granite slab hewn by tilted planes, on four short stub legs. Cut: a broad oval grinding basin leaving a raised rim. "
            "Added: the mano lying across one end of the basin, a second hand stone on the ground leaning against a leg. Symmetry: none.",
            T("metate", ["grinding stone", "quern", "mano", "corn grinder"], {"Granite": {"material": "granite"}, "Granite_mano": {"material": "granite"}, "Granite_handstone": {"material": "granite"}}, mount="ground"),
            [L("Granite", body, .95), L("Granite_mano", mano, .85), L("Granite_handstone", hand, .9)])

# ---------------------------------------------------------------- bone awl (2x)
def awl_bone():
    knuckle = [ball("condyle", [.033, .040, 0], [.076, .080, .062], BONE, mirror="x", blend=.012),
               lat("shank", [(.038, .045), (.028, .085), (.026, .130), (.031, .200), (.033, .225)], BONE, blend=.022),
               box("notch", [0, -.004, 0], [.018, .05, .1], BONE, mode="sub", blend=.014, round=.8)]
    holes = [cyl(f"pit{i}", [x, y, .03], .0062, .04, BONE_D, axis="z", mode="sub") for i, (x, y) in enumerate(((-.008, .105), (.009, .123), (-.009, .142), (.010, .161), (-.007, .180), (.008, .197)))]
    dashes = [box(f"dash{i}", [x, y, .03], [.006, .022, .02], BONE_D, mode="sub", rotate=[0, 0, a]) for i, (x, y, a) in enumerate(((.011, .100, -30), (-.012, .122, 30), (.012, .141, 30), (-.012, .163, -30), (.012, .182, -30), (-.012, .199, 30)))]
    collar = [lat("ferrule", [(.030, .212), (.040, .218), (.038, .235), (.037, .255), (.041, .268), (.030, .274)], BONE),
              *[cyl(f"groove{i}", [0, y, 0], .12, .006, BONE_D, mode="seam", blend=.005) for i, y in enumerate((.229, .257))]]
    point = [lat("point", [(.026, .265), (.0255, .29), (.022, .34), (.016, .40), (.009, .46), (.0035, .50), (0, .515)], "#e9dcb6")]
    sinew = [wrap("binding", .272, .298, .0275, .008, "#9a6a3a", tilt=5)]
    return ("Mass: a leg bone: knuckle end (two condyles blended into the shank), turned collar, long ground point. Cut: end notch, drilled pits and dashes, collar grooves. Added: sinew binding. Symmetry: mirrored in x.",
            T("awl", ["bone awl", "needle", "punch", "leather tool"], {"Bone": {"material": "bone"}, "Sinew": {"material": "sinew"}}, scale=2),
            [L("Bone", knuckle+holes+dashes+collar+point, .35), L("Sinew", sinew, .75)])

# ---------------------------------------------------------------- horn spoon
def spoon_horn():
    cy = .088
    bowl = grp("bowl", [ball("out", [0, cy, .004], [.128, .176, .100], "#cdb27a"), box("front", [0, cy, .112], [.3, .3, .2], "#cdb27a", mode="sub"),
                        ball("in", [0, cy-.002, .016], [.106, .152, .076], "#b08a4c", mode="sub")])
    spline = lambda n, pts, c: spl(n, pts, c)
    handle = [spline("throat", [[0, .140, -.030, .030], [.000, .180, -.034, .024], [.008, .215, -.030, .0215]], "#b89759"),
              spline("mid", [[.004, .198, -.033, .0222], [.020, .248, -.022, .0195], [.040, .290, -.014, .0175]], "#76593a"),
              spline("top", [[.031, .272, -.017, .0184], [.058, .320, -.012, .016], [.090, .350, -.010, .0135], [.122, .354, -.008, .012], [.142, .334, -.006, .0105]], "#2f261f")]
    ring = [grp("band", [cyl("b", [0, 0, 0], .0185, .016, "#b08d3f", round=.3)], at=[.086, .347, -.010], rotate=[0, 0, -48])]
    return ("Mass: a steamed and cut horn: a shallow oval bowl open to the front, one handle tapering up and curling over, pale at the bowl to black at the tip. Cut: the hollow. Added: a brass band near the tip. Symmetry: none.",
            T("spoon", ["horn spoon", "ladle", "scoop", "dipper"], {"Horn": {"material": "horn"}, "Brass": {"material": "brass"}}),
            [L("Horn", [*handle, bowl], .25), L("Brass", ring, .35, .8)])

# ---------------------------------------------------------------- antler tool
def tool_antler():
    A, AP, AD, AB = "#b9955f", "#eadcb4", "#7a5c36", "#a07a48"
    beam = [spl("beam", [[.002, .195, 0, .027], [.000, .160, 0, .0235], [-.004, .120, 0, .022], [-.002, .090, 0, .024]], A),
            spl("tine_a", [[-.004, .112, 0, .0225], [-.028, .072, 0, .018], [-.062, .045, 0, .014], [-.090, .012, 0, .0105]], A, blend=.012),
            spl("tine_b", [[-.002, .110, 0, .022], [.022, .068, 0, .0185], [.034, .040, 0, .0135], [.034, .012, 0, .0105]], A, blend=.012),
            grp("grooves", [box("g", [0, .148, 0], [.0045, .11, .008], AD, rotate=[0, 0, 3])], repeat=rad(9, .0235), mode="sub")]
    burr = [cyl("burr_core", [.002, .205, 0], .031, .034, AB, round=.6),
            grp("pearls", [ball("pearl", [0, 0, 0], .019, AB)], at=[.002, .193, 0], repeat=rad(11, .031)),
            grp("pearls_hi", [ball("pearl", [0, 0, 0], .016, AB)], at=[.002, .218, 0], rotate=[0, 17, 0], repeat=rad(10, .029))]
    tip = [spl("point", [[.002, .212, 0, .026], [.004, .260, 0, .0225], [.014, .305, 0, .018], [.030, .340, 0, .0135], [.048, .364, 0, .0105]], AP)]
    return ("Mass: a forked antler: the pearled burr ring between a two-tine grip and a single curved ground point. Cut: gutters down the grip. Symmetry: none.",
            T("flaker", ["antler tool", "punch", "knapping tool", "antler pick", "tool"], {"Antler": {"material": "horn"}}),
            [L("Antler", beam+burr+tip, .55)])

TYPES = {f.__name__: (c, f) for c, f in [("instruments", drum_beater), ("instruments", rattle_gourd), ("decor", dreamcatcher), ("clothing", pouch_medicine), ("clothing", belt_pouch),
                                         ("clothing", bag_shoulder_quilled), ("travel", snowshoes_pair), ("kitchen", ladle_wood), ("kitchen", metate_mano), ("tools", awl_bone),
                                         ("kitchen", spoon_horn), ("tools", tool_antler)]}

if __name__ == "__main__":
    for name in sys.argv[1:] or TYPES:
        cat, f = TYPES[name]
        d = ROOT / "native_american/props" / cat / name / "candidates"
        d.mkdir(parents=True, exist_ok=True)
        about, tags, layers = f()
        (d / "c01.json").write_text(json.dumps({"about": about, "tags": tags, "layers": layers}, indent=1), encoding="utf-8")
        print("wrote", name)
