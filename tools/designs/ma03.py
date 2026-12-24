"""Maori batch 3: redos (bailer, three containers), fishing gear, tools.  python tools/designs/ma03.py [name ...]"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, grp, lin, rad, L
from he01 import spl, euler
import numpy as np
from he02 import scaled, spiral, smooth
from ma01 import lathe
from fn02 import wrap
from na05 import twist, tube
import ma02

def tags(is_, aka, layers, mount="ground", scale=None, **k):
    t = {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
    if scale: t["scale"] = scale
    return t
def M(m, **k): return {"material": m, **k}
CARVED = M("lumber", finish=["carved"])
def r4(v): return round(float(v), 4)
def seg(n, a, b, r, c, rnd_=.3, **k):
    return {"name": n, "brush": "cylinder", "from": [r4(v) for v in a], "to": [r4(v) for v in b], "radius": r, "color": c, "round": rnd_, "blend": 0, **k}
RP, RP2 = "#c2a166", "#8f7342"

# ================================================================ part 1
def bailer_tata():
    _, about, tg, layers = ma02.bailer_tata()
    f = .88
    return about, tg, [{**l, "shapes": scaled(l["shapes"], f)} for l in layers]

def box_feathered():
    a, b, c, H = .150, .088, .022, .125; C1, C2, CD, CR = "#cca366", "#a57d45", "#6a4c24", "#d2ae72"
    core = [ma02.prism_rr("outer", 0, H, a-.006, b-.006, c, CD), ma02.prism_rr("inner", .022, H+.05, a-.026, b-.026, .010, CD, mode="sub")]
    body = ma02.plait("w", a-.003, b-.003, c, .010, H-.006, .027, (C1, C2))+ma02.braid("foot", a-.006, b-.006, c, .012, (C2, C1), .0105, .0055)
    ly0, ly1 = H, H+.07
    lid = [ma02.prism_rr("top", ly0, ly1-.006, a+.004, b+.004, c+.004, CD), ma02.prism_rr("hem", ly0, ly0+.012, a+.010, b+.010, c+.006, CR)]
    lid += ma02.plait("lw", a+.006, b+.006, c, ly0+.010, ly1-.008, .023, (C1, C2))+ma02.braid("edge", a+.002, b+.002, c+.004, ly1-.006, (CR, C2), .0105, .0065)
    lid.append(grp("lid_weave", [grp("flat", [ma02.checks("face", 2*a-.008, 2*b-.008, .027, (C1, C2))], rotate=[-90, 0, 0])], at=[0, ly1-.006, 0]))
    lid += [tube("toggle_loop", [(-.012, ly0+.038, b+.012), (-.012, ly0-.008, b+.020), (0, ly0-.022, b+.022), (.012, ly0-.008, b+.020), (.012, ly0+.038, b+.012)], .0100, CR),
            cyl("toggle", [0, ly0-.004, b+.028], .011, .048, "#5a3a20", axis="x", round=.6)]
    at, P = ma02.rrect(a, b, c); rng = random.Random(7)
    cols = ["#5a4332", "#96795c", "#e6dbc6", "#7a5c43"]; feathers = [[], [], [], []]
    n = 112
    for i in range(n):
        u = (i+rng.uniform(-.4, .4))/n*P
        x, z, nx, nz = at(u % P); tx, tz = -nz, nx; k = (0, 1, 0, 3, 2, 0, 1)[i % 7]
        ln = rng.uniform(.074, .098)*(.65 if k == 2 else 1); down = rng.uniform(.25, .85); skew = rng.uniform(-.45, .45)
        d = np.array([nx*(1-down*.5)+tx*skew, -down, nz*(1-down*.5)+tz*skew]); d /= np.linalg.norm(d)
        side = np.array([tx, 0, tz])-d*(d[0]*tx+d[2]*tz); side /= np.linalg.norm(side)
        root = np.array([x-nx*.013, H-rng.uniform(.001, .016)-(.004 if k == 2 else 0), z-nz*.013])
        c = root+d*ln*.36
        feathers[k].append({**ball(f"f{i}", [r4(v) for v in c], [.021, r4(ln), .0180], cols[k]), "rotate": euler(np.column_stack([side, d, np.cross(side, d)]))})
    about = "Mass: a woven oblong box with a loose woven lid. Cut: the inside. Added: flax strips plaited over and under on walls and lid in two shades, braided edges, an irregular ruff of feathers rooted in the wall under the lid, a loop and toggle at the front."
    tg = tags("box", ["woven box", "feather box", "flax box", "trinket basket", "feathered basket"], {"Fibre": M("flax"), "Feather": M("feather"), "Fibre_lid": M("flax")},
              mount="surface", parts={"lid": {"layers": ["Fibre_lid"], "joint": "loose"}})
    return about, tg, [L("Fibre", [grp("core", core), *body], .9), L("Feather", [grp(f"tone{k}", f) for k, f in enumerate(feathers)], .85), L("Fibre_lid", lid, .9)]

def bag_shape(n, t, c, **k):
    """Soft flax bag, inset by t: rounded outline front-on, lens-shaped plan, faces bulging below the middle."""
    a, b = .195, .085
    outline = box("outline", [0, .17, 0], [2*(a-t), .34-2*t, .4], c, round=.0)
    foot = grp("foot", [box("flat", [0, .17, 0], [2*a-.10-2*t, .34-2*t, .4], c), box("up", [0, .195, 0], [2*(a-t), .29, .4], c),
                        cyl("corner", [a-.05, .05, 0], max(.05-t, .01), .4, c, axis="z", mirror="x")], mode="intersect")
    R = 1.3
    plan = [cyl("plan_f", [0, .17, (b-t)-.30], .30, .5, c, mode="intersect"), cyl("plan_b", [0, .17, -(b-t)+.30], .30, .5, c, mode="intersect")]
    belly = [cyl("belly_f", [0, .14, (b+.004-t)-.60], .60, 1, c, axis="x", mode="intersect"), cyl("belly_b", [0, .14, -(b+.004-t)+.60], .60, 1, c, axis="x", mode="intersect")]
    return grp(n, [outline, foot, *plan, *belly], blend=.0, **k)

def kete_patterned():
    BODY, LINE, DK, DKL = "#dcc28a", "#a8895a", "#6c4428", "#52321e"
    def seams(n, c, depth=.0045, pitch=.024):
        return [grp(f"{n}{i}", [box("s", [0, 0, 0], [.0022, 1.2, .5], c, repeat=lin(22, 1, 1, pitch, 0, 0))], at=[0, .17, 0], rotate=[0, 0, ang], mode="seam", blend=depth) for i, ang in enumerate((45, -45))]
    body = bag_shape("shell", 0, BODY)
    inner = grp("inner", [box("cav", [0, .22, 0], [.34, .36, .4], LINE), cyl("pf", [0, .2, .065-.30], .30, .6, LINE, mode="intersect"), cyl("pb", [0, .2, -.065+.30], .30, .6, LINE, mode="intersect")], mode="sub")
    fibre = [grp("Bag", [body, *seams("weave", LINE), inner])]
    def band(n, y, h): return box(n, [0, y, 0], [1, h, 1], DK)
    lat = grp("lattice", [grp(f"d{i}", [box("s", [0, 0, 0], [.0085, .5, 1], DK, repeat=lin(13, 1, 1, .060, 0, 0))], at=[0, .160, 0], rotate=[0, 0, g]) for i, g in enumerate((45, -45))]
                             +[box("within", [0, .160, 0], [1, .134, 1.2], DK, mode="intersect")])
    gems = grp("gems", [grp("e", [box("e", [0, 0, 0], [.019, .019, 1], DK, rotate=[0, 0, 45])], repeat=lin(5, 1, 1, .0849, 0, 0))], at=[0, .160, 0])
    pat = grp("pattern", [band("b0", .060, .011), band("b1", .083, .009), band("b2", .237, .009), band("b3", .260, .011), lat, gems], mode="intersect")
    dark = [grp("Dark", [bag_shape("skin", -.0022, DK), pat, bag_shape("under", .006, DK, mode="sub"), *seams("dweave", DKL, .0035)])]
    def rim(n, sgn):
        pts = []
        for i in range(21):
            x = -.186+.372*i/20
            zc = math.sqrt(max(.30**2-x*x, 0))-(.30-.085)
            zc = min(zc, .056)
            pts.append((x, .338, sgn*max(zc-.004, 0)))
        return twist(n, pts, .0125, "#e2cb92", "#b8985c", pitch=.075)
    def handle(n, z):
        pts = [(-.080, .300, z), (-.078, .36, z*.92), (-.055, .43, z*.8), (0, .462, z*.75), (.055, .43, z*.8), (.078, .36, z*.92), (.080, .300, z)]
        return twist(n, pts, .0115, "#d9bf85", "#a2834e", pitch=.06)
    fibre += [rim("rim_f", 1), rim("rim_b", -1), handle("hf", .078), handle("hb", -.078)]
    about = "Mass: a soft open flax bag, pinched thin at the sides, faces bulging, foot corners rounded. Cut: the inside, a fine diagonal plait as grooves all over. Added: a flush dark woven pattern of bands and diamonds clipped to the surface, twisted rim, two slim twisted handles."
    tg = tags("bag", ["kete whakairo", "patterned kete", "flax bag", "woven bag", "basket", "handbag"], {"Fibre": M("flax"), "Fibre_pattern": M("flax")})
    return about, tg, [L("Fibre", scaled(fibre, .9), .92), L("Fibre_pattern", scaled(dark, .9), .92)]

def box_bark():
    a, b, H = .20, .115, .27; B, B2, B3, DK = "#ae764c", "#bf8a5e", "#8c5a38", "#4c2e1c"
    rng = random.Random(3)
    trunk = grp("trunk", [box("t", [0, H/2, 0], [2*a, H, 2*b], B, round=.10), box("lean", [a+.089, H/2, 0], [.17, .6, .6], B, rotate=[0, 0, -3.5], mode="sub", mirror="x")])
    def ridge(n, p, q, c, r=.0115):
        m = [(p[i]+q[i])/2+rng.uniform(-.006, .006) for i in range(3)]
        return spl(n, [(*p, r*.9), (*m, r), (*q, .0101)], c)
    ridges, grooves = [], []
    for i in range(6):
        x = -.135+.054*i+rng.uniform(-.012, .012)
        for s_ in (1, -1):
            y0 = rng.uniform(.02, .10)
            ridges.append(ridge(f"r{i}{s_}", (x, y0, s_*(b-.0085)), (x+rng.uniform(-.008, .008), min(y0+rng.uniform(.07, .14), .21), s_*(b-.0085)), rng.choice((B2, B, B)), .0115))
            y1 = rng.uniform(.02, .15)
            grooves.append(spl(f"g{i}{s_}", [(x+.026, y1, s_*(b+.0065), .0101), (x+.031, y1+.045, s_*(b+.0055), .0101), (x+.025, y1+.09, s_*(b+.0065), .0101)], B3))
    for i in range(3):
        z = -.06+.06*i
        for s_ in (1, -1):
            ridges.append(ridge(f"e{i}{s_}", (s_*(a-.012), rng.uniform(.02, .07), z), (s_*(a-.018), rng.uniform(.13, .21), z+rng.uniform(-.01, .01)), rng.choice((B2, B)), .012))
    cuts = grp("furrows", grooves, mode="sub")
    seams_ = [box("corner", [a-.040, H/2, 0], [.004, .6, .6], DK, mode="seam", blend=.008, mirror="x", rotate=None) if False else box("corner", [a-.042, H/2, 0], [.004, .6, .6], DK, mode="seam", blend=.009, mirror="x")]
    stitches = grp("stitch", [box("st", [a-.032, .14, b], [.046, .014, .018], "#d2b376", round=.5, repeat=lin(1, 4, 1, 0, .058, 0))], mirror="xz")
    lid = [box("top", [0, H+.022, 0], [2*a+.045, .040, 2*b+.040], B2, round=.3),
           box("flap", [-.004, H-.024, b+.024], [2*a+.03, .10, .026], B, round=.3, rotate=[-7, 0, -1.2]),
           box("back", [.002, H-.008, -b-.018], [2*a+.025, .075, .024], B, round=.3, rotate=[5, 0, .8]),
           box("sheet", [.01, H+.046, -.012], [2*a-.035, .022, 2*b-.02], B3, round=.4, rotate=[0, 2.5, -.8])]
    lid_cuts = [box("split", [-.08, H+.06, .05], [.13, .025, .008], DK, mode="sub", rotate=[0, 6, 0]), box("split2", [.11, H+.06, -.04], [.11, .025, .008], DK, mode="sub", rotate=[0, -8, 0]),
                box("tear", [-.075, H-.085, b+.03], [.010, .07, .06], DK, mode="sub", rotate=[0, 0, 14]), box("tear2", [.125, H-.085, b+.03], [.012, .06, .06], DK, mode="sub", rotate=[0, 0, -18]),
                box("bite", [a+.04, H-.07, b+.04], [.06, .07, .08], DK, mode="sub", rotate=[0, 0, 40]),
                grp("grain", [box("g", [0, 0, 0], [2*a-.06, .012, .006], B3, mode="sub", repeat=lin(1, 1, 3, 0, 0, .065))], at=[0, H+.046+.011, -.012])]
    def cord_(n, x):
        return tube(n, [(x, .012, 0), (x, .012, b), (x, .09, b+.012), (x, H-.09, b+.014), (x, H-.02, b+.042), (x, H+.047, b+.030), (x, H+.062, 0), (x, H+.050, -b-.018), (x, H-.03, -b-.034), (x, .14, -b-.012), (x, .012, -b+.002), (x, .012, 0)], .0100, RP, curvature=.45) if False else \
               spl(n, [(x, .012, 0, .0100), (x, .012, b-.01, .0100), (x, .022, b+.008, .0100), (x, .10, b+.011, .0100), (x, H-.085, b+.020, .0100), (x, H-.02, b+.042, .0100), (x, H+.040, b+.030, .0100), (x, H+.062, .03, .0100), (x, H+.060, -b+.02, .0100), (x, H+.035, -b-.026, .0100), (x, H-.05, -b-.034, .0100), (x, .10, -b-.010, .0100), (x, .016, -b-.004, .0100), (x, .012, 0, .0100)], RP)
    cord = [cord_("c1", .040), cord_("c2", .062), box("knot", [.051, H-.11, b+.022], [.052, .036, .030], RP2, round=.8),
            spl("tail", [(.048, H-.115, b+.026, .010), (.030, H-.17, b+.024, .010), (.028, H-.215, b+.016, .0101)], RP),
            spl("tail2", [(.058, H-.115, b+.026, .010), (.070, H-.16, b+.026, .010), (.082, H-.19, b+.016, .0101)], RP)]
    about = "Mass: a tapering box of thick bark sheets. Cut: the inside, deep furrows, corner overlap joints, splits and torn edges in the cover. Added: rough bark ridges, flax stitches at the corners, a bark cover folded over front and back, a double cord with a knot."
    tg = tags("box", ["patua", "bark container", "bark box", "storage box", "bird preserving container"], {"Bark": M("bark"), "Bark_lid": M("bark"), "Rope": M("rope")},
              mount="surface", parts={"lid": {"layers": ["Bark_lid"], "joint": "loose"}})
    body = [trunk, box("cavity", [0, H, 0], [2*a-.08, .44, 2*b-.06], DK, mode="sub", round=.1), cuts, *seams_]
    return about, tg, [L("Bark", [grp("Body", body), grp("Ridges", ridges), stitches], .95), L("Bark_lid", [grp("Lid", lid+lid_cuts)], .95), L("Rope", cord, .9)]

def trap_hinaki():
    W, W2, W3 = "#c29a5c", "#a67f46", "#8a6534"
    prof = [(-.55, .200), (-.45, .212), (-.30, .225), (-.10, .222), (.10, .198), (.28, .145), (.40, .085), (.49, .045)]
    def rr(x):
        for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
            if x0 <= x <= x1: return r0+(r1-r0)*(x-x0)/(x1-x0)
        return prof[-1][1] if x > 0 else prof[0][1]
    rods = []
    for i in range(18):
        a = 2*math.pi*(i+.5)/18
        rods.append(spl(f"rod{i}", [(x, r*math.cos(a), r*math.sin(a), .0105) for x, r in prof], W if i % 2 else W2))
    def ringx(n, x, r, th, c):
        return grp(n, [cyl("o", [x, 0, 0], r+th, 2*th, c, axis="x", round=.5), cyl("i", [x, 0, 0], r-th, .2, c, axis="x", mode="sub")])
    hoops = [ringx(f"hoop{i}", x, rr(x)+.004, .0115, W2) for i, x in enumerate((-.47, -.39, -.31, -.23, -.15, -.07, .01, .09, .17, .25, .33, .40))]
    def torus(n, x, r, t, c, c2, m=36):
        pts = [(x, r*math.cos(2*math.pi*i/m), r*math.sin(2*math.pi*i/m)) for i in range(m+1)]
        return twist(n, pts, t, c, c2, pitch=.075)
    mouth = [torus("lip", -.55, .203, .026, W, W3), ringx("lip2", -.515, .206, .012, W3)]
    funnel = [spl(f"fun{i}", [(-.54, .200*math.cos(a), .200*math.sin(a), .0101), (-.40, .130*math.cos(a), .130*math.sin(a), .0101), (-.30, .085*math.cos(a), .085*math.sin(a), .0101)], W3)
              for i, a in enumerate(2*math.pi*k/12 for k in range(12))] + [ringx("throat", -.30, .085, .012, W2)]
    tail = [ringx("neck", .49, .040, .020, W3), ringx("neck2", .522, .036, .018, W2), cyl("plug", [.50, 0, 0], .034, .07, W3, axis="x")]
    for i in range(9):
        a = 2*math.pi*i/9
        tail.append(seg(f"tip{i}", (.49, .022*math.cos(a), .022*math.sin(a)), (.615, .068*math.cos(a), .068*math.sin(a)), .0125, W if i % 2 else W2))
    body = grp("Trap", rods+hoops+mouth+funnel+tail)
    tilt = math.degrees(math.atan2(.228-.075, .99))
    th = math.radians(-tilt)
    def T(x, y):
        return x*math.cos(th)-y*math.sin(th), x*math.sin(th)+y*math.cos(th)
    lift = -min(T(x, -rr(x)-.015)[1] for x in (-.55, -.45, -.30, -.10, .49, .615))
    placed = grp("Placed", [body], at=[0, r4(lift), 0], rotate=[0, 0, r4(-tilt)])
    def P(x, ang, extra=.012):
        r = rr(x)+extra; u, v = T(x, r*math.cos(ang)); return (u, v+lift, r*math.sin(ang))
    A, B = P(-.28, 0), P(.42, 0, .0)
    cord = [spl("bridle", [(*A, .0105), (A[0]+.08, A[1]+.11, .0, .0105), ((A[0]+B[0])/2+.04, max(A[1], B[1])+.13, 0, .0105), (B[0]-.04, B[1]+.08, 0, .0105), (*B, .0105)], "#a8884f"),
            ]
    about = "Mass: a long tapering openwork basket lying on its side. Built from split rods running nose to tail, hoops round them, a thick twisted mouth rim, an inner funnel of rods to a small throat ring, the rod ends bunched and tied at the tail, a flax carrying cord."
    tg = tags("trap", ["eel trap", "hinaki", "fish trap", "basket trap", "weir basket"], {"Wicker": M("wicker"), "Rope": M("rope")})
    return about, tg, [L("Wicker", [placed], .85), L("Rope", cord, .9)]

def hook_bone():
    B, BD = "#f8e6b8", "#c2a46e"
    path = [(.064, .330, .022), (.074, .290, .025), (.092, .230, .027), (.100, .160, .030), (.086, .085, .035), (.042, .035, .038), (-.018, .028, .040), (-.068, .062, .037), (-.090, .120, .031), (-.092, .180, .024), (-.080, .232, .016), (-.066, .268, .0101)]
    hook = [spl("bend", [(x, y, 0, r) for x, y, r in path], B),
            spl("barb", [(-.084, .200, 0, .018), (-.054, .175, 0, .014), (-.034, .140, 0, .0101)], B),
            spl("outer_barb", [(-.066, .045, 0, .020), (-.078, .014, 0, .013), (-.082, -.004, 0, .0101)], B),
            ball("head", [.060, .355, 0], [.062, .074, .05], B, blend=.012), spl("knob", [(.072, .340, 0, .018), (.100, .332, 0, .014), (.106, .348, 0, .011)], B, blend=.006),
            box("flat", [0, .2, 0], [.6, .6, .046], B, mode="intersect", round=.5),
            cyl("eye", [.056, .362, 0], .0125, .2, BD, axis="z", mode="sub")]
    lift = .0145
    lash = [wrap("lash", (.090, .238), (.072, .302), .035, RP, .0135)]
    cord = [twist("up_a", [(.052, .360, .026), (.040, .41, .012), (.046, .49, .004), (.048, .545, 0)], .0105, RP, RP2, .05),
            twist("up_b", [(.060, .360, -.026), (.070, .41, -.012), (.064, .49, -.004), (.062, .545, 0)], .0105, RP, RP2, .05),
            spl("through", [(.052, .360, .030, .010), (.056, .366, 0, .010), (.060, .360, -.030, .010)], RP),
            tube("down", [(.052, .360, .028), (.066, .325, .036), (.074, .288, .032)], .0100, RP)]
    g = grp("h", hook); g["at"] = [0, lift, 0]
    about = "Mass: one flat bone J, thick at the bend, from a bitten knob head to a tapering point. Added: an inward barb, a barb under the bend, a flax lashing on the shank, a doubled line through the eye. Not symmetric."
    tg = tags("fishhook", ["matau", "bone hook", "fish hook", "fishing hook"], {"Bone": M("bone", finish=["polished"]), "Rope": M("rope")}, mount="held", scale=3)
    return about, tg, [L("Bone", scaled([g], .83), .4), L("Rope", scaled([grp("c", lash+cord, at=[0, lift, 0])], .83), .9)]

def hook_composite():
    W, W2, PT, PT2 = "#a4683c", "#7a4828", "#7a6e62", "#5a5048"
    shank = [spl("shank", [(.135, .420, 0, .024), (.095, .300, 0, .027), (.052, .180, 0, .030), (.010, .085, 0, .032), (-.020, .045, 0, .028)], W),
             spl("splint", [(.140, .310, 0, .0125), (.105, .200, 0, .0135), (.070, .085, 0, .014), (.052, .035, 0, .011)], W2)]
    point = [spl("point", [(.012, .070, 0, .028), (-.040, .030, 0, .028), (-.095, .040, 0, .025), (-.132, .085, 0, .022), (-.138, .145, 0, .018), (-.110, .205, 0, .013), (-.070, .248, 0, .0095)], PT),
             spl("barb", [(-.108, .202, 0, .015), (-.090, .165, 0, .011), (-.092, .130, 0, .0101)], PT)]
    def ang(p, q): return (p, q)
    lash = [wrap("top", (.103, .325), (.130, .405), .037, RP, .0135), wrap("mid", (.028, .115), (.060, .200), .052, RP, .0135),
            wrap("tip", (-.050, .034), (-.010, .040), .037, RP, .012),
            spl("toggle", [(.135, .41, 0, .010), (.150, .455, 0, .010), (.163, .470, 0, .010), (.176, .455, 0, .010), (.163, .425, 0, .010), (.140, .405, 0, .010)], RP2),
            twist("line", [(.163, .468, 0), (.182, .52, 0), (.190, .575, 0)], .012, RP, RP2, .05)]
    about = "Mass: a straight wooden shank with a splint beside it and a separate dark point scarfed to its foot, curving back up with an inward barb. Added: three flax lashings, a cord eye at the top and the line. Not symmetric."
    tg = tags("fishhook", ["composite hook", "wooden hook", "lure hook", "trolling hook", "fish hook"], {"Wood": M("lumber", finish=["polished"]), "Horn": M("horn", finish=["polished"]), "Rope": M("rope")}, mount="held", scale=2)
    return about, tg, [L("Wood", scaled(shank, .80), .45), L("Horn", scaled(point, .80), .3), L("Rope", scaled(lash, .80), .9)]

def bird_snare():
    W, WD, WL = "#955232", "#4a2414", "#b06a42"
    path = [(-.040, .050, .052), (.000, .110, .048), (.024, .180, .034), (.050, .260, .033), (.096, .350, .032), (.165, .430, .029), (.250, .488, .023), (.315, .515, .016)]
    arm = spl("arm", [(x, y, 0, r) for x, y, r in path], W)
    foot = grp("foot", [spl("block", [(-.085, .030, 0, .030), (-.052, .075, 0, .052), (-.012, .130, 0, .050), (.014, .170, 0, .030)], W)])
    body = [arm, foot, box("flat", [0, .3, 0], [1, 1, .050], W, mode="intersect", round=.5),
            grp("holes", [ball("h1", [-.052, .074, 0], [.036, .062, .3], WD, rotate=[0, 0, -34]), ball("h2", [-.006, .140, 0], [.030, .055, .3], WD, rotate=[0, 0, -30])], mode="sub")]
    mid = smooth([(x, y) for x, y, _ in path[2:]], 10)
    def nr(i):
        dx, dy = mid[i+1][0]-mid[i-1][0], mid[i+1][1]-mid[i-1][1]; l = math.hypot(dx, dy); return -dy/l, dx/l, math.degrees(math.atan2(dy, dx))
    lines = []
    for j, i in enumerate(range(5, len(mid)-10, 11)):
        x, y = mid[i]; s_ = 1 if j % 2 else -1
        lines.append(spiral(x, y, .0175, .003, 1.25, nr(i)[2]+90*s_, s_, 12))
    wave = []
    for i in range(2, len(mid)-8):
        u, v, _ = nr(i); o = .013*math.sin(i/11*math.pi+math.pi)
        wave.append((mid[i][0]+u*o, mid[i][1]+v*o))
    lines.append(wave)
    carving = grp("carving", [grp(f"c{j}", [seg(f"s{i}", (p[0], p[1], .027), (q[0], q[1], .027), .0052, WD, 1) for i, (p, q) in enumerate(zip(c, c[1:]))]) for j, c in enumerate(lines)], mode="sub", mirror="z")
    body.append(carving)
    cord = [wrap("band", (.268, .495), (.306, .511), .030, RP, .012),
            twist("noose", [(.292, .500, .022), (.325, .40, .012), (.325, .28, 0), (.270, .17, 0), (.165, .115, 0), (.070, .125, .006), (.010, .150, .032), (-.012, .140, .030)], .0105, RP, RP2, .06),
            spl("thread", [(-.010, .140, .034, .010), (-.006, .140, 0, .010), (-.012, .140, -.032, .010)], RP),
            ball("knot", [-.010, .142, .034], .032, RP2)]
    about = "Mass: a curved carved perch rising from a heavy foot. Cut: two long holes through the foot, a chain of curled grooves along both faces. Added: a flax binding near the tip and the noose cord looping down to the foot. Not symmetric."
    tg = tags("snare", ["bird snare", "mutu", "perch snare", "bird trap", "carved perch"], {"Wood": CARVED, "Rope": M("rope")}, mount="held")
    return about, tg, [L("Wood", [grp("Perch", body, at=[0, .002, 0])], .45), L("Rope", cord, .9)]

def net_fishing():
    W, C, C2 = "#9a7044", "#c4a46a", "#9d7f4a"
    hw, y0, y1 = .63, .08, 1.30
    def warp(x, y):
        v = (y-y0)/(y1-y0); w = 1-.075*(1-(2*v-1)**2); sag = -.045*(1-(x/hw)**2)
        return x*w, y+sag
    net = []
    H = y1-y0; step = .215
    def line(n, p, q, r, c):
        pts = [(p[0]+(q[0]-p[0])*i/6, p[1]+(q[1]-p[1])*i/6) for i in range(7)]
        return spl(n, [(*warp(*pt), 0, r) for pt in pts], c)
    knots = []
    for s in (1, -1):
        k = -10
        while k <= 12:
            c0 = -hw+k*step
            # x = c0 + s*(y - y0), clipped to the frame
            lo, hi = y0, y1
            a_, b_ = ((-hw-c0)/s, (hw-c0)/s); lo_t, hi_t = min(a_, b_), max(a_, b_)
            lo, hi = max(y0, y0+lo_t), min(y1, y0+hi_t)
            if hi-lo > .06: net.append(line(f"d{'p' if s > 0 else 'm'}{k+10}", (c0+s*(lo-y0), lo), (c0+s*(hi-y0), hi), .0135, C))
            k += 1
    seen = []
    for k in range(-10, 13):
        for m in range(-10, 13):
            c1, c2 = -hw+k*step, -hw+m*step
            x = (c1+c2)/2; t = (c1-c2)/-2
            t = (c2-c1)/2; y = y0+t
            if abs(x) < hw-.04 and y0+.04 < y < y1-.04: knots.append(ball(f"k{len(knots)}", [*(r4(v) for v in warp(x, y)), 0], .042, C2))
    for x in (-hw, hw): net.append(line(f"side{'l' if x < 0 else 'r'}", (x, y0), (x, y1), .017, C))
    poles, lash = [], []
    for n, y in (("low", y0), ("top", y1)):
        pts = [(*warp(x, y), 0) for x in (-hw, -.3, 0, .3, hw)]
        ends = [(-hw-.10, y+.012, 0)]+pts+[(hw+.10, y-.006 if n == "low" else y+.015, 0)]
        poles.append(spl(n, [(*p, .030 if i in (0, len(ends)-1) else .033) for i, p in enumerate(ends)], W))
        for j, x in enumerate([-hw+i*step for i in range(int(2*hw/step)+1)]+[hw]):
            u, v = warp(x, y); v2 = warp(x+.01, y)[1]
            lash.append(cyl(f"tie{n}{j}", [u, v, 0], .047, .050 if abs(abs(x)-hw) < .01 else .032, C2, axis="x", round=.6, rotate=None) if False else cyl(f"tie{n}{j}", [u, v, 0], .047, .075 if abs(abs(x)-hw) < .01 else .034, C2, axis="x", round=.6))
    lo = min(warp(x, y0)[1] for x in (-hw, 0, hw))
    dy = .047-lo+.001
    about = "Mass: a diamond mesh of knotted cord hung between two slightly bent poles, its sides drawn in. Added: a knot at every crossing, side ropes, lashings where the mesh ties to the poles. Symmetric."
    tg = tags("net", ["fishing net", "kupenga", "net on poles", "hand net"], {"Wood": M("lumber"), "Rope": M("rope")})
    return about, tg, [L("Wood", [grp("Poles", poles, at=[0, r4(dy), 0])], .7), L("Rope", [grp("Net", net+knots+lash, at=[0, r4(dy), 0])], .9)]

def sinker_stone():
    ST, ST2, HOLE = "#8f928a", "#7b7e77", "#3e403c"
    cy, ax, ay, az = .235, .175, .245, .115
    planes = []
    def plane(nx, ny, nz, d):
        l = math.hypot(nx, ny, nz); planes.append(((nx/l, ny/l, nz/l), d))
    # tapering sides towards the top
    plane(1, .42, 0, .150); plane(-1, .38, .05, .146); plane(0, -1, 0, .200); plane(.2, .25, 1, .104); plane(-.3, .15, 1, .106)
    plane(.25, .2, -1, .103); plane(-.2, -.3, -1, .108); plane(.8, -.3, .6, .152); plane(-.7, -.5, .55, .160); plane(.6, -.6, -.55, .168); plane(-.8, .1, -.6, .148); plane(.1, 1, .5, .225); plane(-.3, 1, -.4, .222); plane(.1, -.6, .8, .150)
    stone = [ball("mass", [0, cy, 0], [2*ax, 2*ay, 2*az+.02], ST)]
    def rot_to(n):
        x, y, z = n
        return [0, r4(math.degrees(math.asin(-z))), r4(math.degrees(math.atan2(y, x)))]
    for i, (n, d) in enumerate(planes):
        o = [n[k]*(d+.3) for k in range(3)]; o[1] += cy
        stone.append(box(f"cut{i}", o, [.6, .9, .9], ST2 if i % 3 == 0 else ST, mode="sub", rotate=rot_to(n), blend=.010))
    stone.append(cyl("hole", [0, .385, 0], .032, .4, HOLE, axis="z", mode="sub"))
    def radius(phi, y):
        d = (math.sin(phi), 0, math.cos(phi)); o = (0, y-cy, 0)
        q = 1-(o[1]/ay)**2; t = math.sqrt(max(q, 0)/((d[0]/ax)**2+(d[2]/(az+.01))**2))
        for n, p in planes:
            dn = sum(n[k]*d[k] for k in range(3))
            if dn > 1e-6: t = min(t, (p-n[1]*o[1])/dn)
        return t
    def surf(phi, y, off=.008):
        t = radius(phi, y)+off; return (math.sin(phi)*t, y, math.cos(phi)*t)
    ropes = []
    for j, k in enumerate((1, -1)):
        pts = [surf(2*math.pi*i/28, .180+k*.100*math.sin(2*math.pi*i/28)) for i in range(29)]
        ropes.append(twist(f"x{j}", pts, .019, RP, RP2, .07))
    zf = radius(0, .39); zb = radius(math.pi, .39)
    ropes += [twist("eye", [(0, .385, zf+.012), (0, .372, 0), (0, .385, -zb-.012)], .016, RP, RP2, .06),
              twist("front", [(0, .383, zf+.014), (0, .43, zf+.006), (0, .475, .03), (0, .50, 0)], .016, RP, RP2, .06),
              twist("rear", [(0, .383, -zb-.014), (0, .43, -zb-.006), (0, .475, -.03), (0, .50, 0)], .016, RP, RP2, .06),
              grp("knot", [ball("a", [0, .505, 0], [.066, .046, .060], RP), ball("b", [0, .536, 0], [.056, .040, .052], RP2)]),
              twist("line", [(0, .53, 0), (.004, .60, 0), (0, .67, 0)], .018, RP, RP2, .065)]
    lo = min(cy-.200, .180-.1-.02)
    about = "Mass: a thick teardrop of rough stone, broad below, faceted all round by tilted planes. Cut: the line hole near the top. Added: two twisted flax lashings crossing on both faces, the line through the hole with a knot."
    tg = tags("sinker", ["net sinker", "stone weight", "anchor stone", "mahe", "fishing weight"], {"Stone": M("stone"), "Rope": M("rope")}, mount="held", scale=2)
    return about, tg, [L("Stone", [grp("S", stone, at=[0, r4(-lo), 0])], .92), L("Rope", [grp("R", ropes, at=[0, r4(-lo), 0])], .9)]

# ================================================================ part 2
TYPES = {"bailer_tata": "travel", "box_feathered": "containers", "kete_patterned": "containers", "box_bark": "containers", "trap_hinaki": "fishing", "hook_bone": "fishing",
         "hook_composite": "fishing", "bird_snare": "tools", "net_fishing": "fishing", "sinker_stone": "fishing"}

def write(names):
    memo = ROOT / "_scratch/ma03/numbers.json"
    nums = json.load(open(memo)) if memo.exists() else {}
    for t in names:
        d = ROOT / "maori/props" / TYPES[t] / t / "candidates"; d.mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d / f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = globals()[t]()
        json.dump({"about": about, "tags": tg, "layers": layers}, open(d / f"{nums[t]}.json", "w"), indent=1, default=float)
        json.dump(nums, open(memo, "w"))
        print(f"{TYPES[t]}/{t}:{nums[t]}", end="  ")

if __name__ == "__main__":
    sys.modules["ma03"] = sys.modules[__name__]
    import ma03b; TYPES.update(ma03b.TYPES); globals().update(ma03b.FNS)
    write(sys.argv[1:] or list(TYPES))
