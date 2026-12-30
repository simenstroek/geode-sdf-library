"""Sheet 24, rows 1-2 of _brief/GROW.md: bottles, cans and bathroom devices."""
import pathlib, sys, math
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *
OUT.clear()

HOME = {"mount": "surface", "setting": ["home"]}
def T(parts=None, **k): return {**HOME, **({"parts": parts} if parts else {}), **k}

def side(pts, w, c, soft=.008, **k):
    """A side outline: convex points (z, y) counter-clockwise, w wide in x."""
    return grp("side", [poly("p", pts, -w, w, c, soft=soft)], rotate=[0, -90, 0], **k)

def rad_at(prof, y):
    for a, b in zip(prof, prof[1:]):
        if a[1] <= y <= b[1]: return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
    return prof[-1][0]

# picture signs lie in the surface: zf(x, y) gives the front face there
def stroke(n, pts, r, c, zf):
    q = [(x, y, zf(x, y)) for x, y in pts]
    return grp(n, [rod(f"{n}{i}", a, b, r, c, round_=1) for i, (a, b) in enumerate(zip(q, q[1:]))])
def dot(n, x, y, w, h, c, zf, t=.0035, **k): return ball(n, P(x, y, zf(x, y)), [w, h, t], c, **k)
def drop(n, x, y, s, c, zf):
    """Filled drop of height s, point up."""
    return grp(n, [dot(n+"a", x, y, s*.66, s*.66, c, zf), dot(n+"b", x, y+s*.24, s*.38, s*.44, c, zf, blend=.002),
                   dot(n+"c", x, y+s*.45, s*.14, s*.3, c, zf, blend=.002)])

def pump(y, c, metal=False):
    """Screw collar, stem and head with a spout to -x; y is the top of the bottle neck."""
    s = [cyl("collar", [0, y+.008, 0], .019, .022, c, round=.15), cyl("ridge", [0, y+.022, 0], .013, .010, c, round=.2),
         cyl("stem", [0, y+.038, 0], .0065, .030, c), cyl("head", [0, y+.058, 0], .012, .015, c, round=.35),
         rod("spout", [0, y+.060, 0], [-.038, y+.060, .006], .0055, c, round_=.6), rod("tip", [-.035, y+.060, .0055], [-.046, y+.052, .0072], .0045, c, round_=1)]
    return s

@piece("shampoo")
def shampoo():
    # 7.6 x 4.6 cm oval, 22 cm high: bellied flat bottle with a flip top
    W, CAP, L, S_ = "#eef0ee", "#e2e6e6", "#8fc7c2", "#2f6f78"
    prof = [[.027, 0], [.030, .006], [.032, .035], [.037, .095], [.038, .120], [.035, .155], [.029, .185], [.027, .190]]
    def depth(e, c): return grp("depth", [S("cylinder", "oval", [0, .11, 0], [.100+2*e, .26, .052+2*e], c), side([(-.020-e, -.01), (.020+e, -.01), (.0245+e, .070), (.023+e, .130), (.0165+e, .225), (-.0165-e, .225), (-.023-e, .130), (-.0245-e, .070)], .06, c, mode="intersect")], mode="intersect")
    def oval(n, p, e, c): return grp(n, [lathe(n+"l", [0, 0, 0], [[r+e, h] for r, h in p], c), depth(e, c)])
    body = [oval("body", prof, 0, W)]
    cap = [oval("cap", [[.0268, .191], [.0265, .205], [.0235, .218], [.019, .221]], 0, CAP),
           bx("thumb", -.010, .010, .2135, .222, .012, .03, CAP, round=.5, mode="sub")]
    label = grp("label", [oval("band", [[rad_at(prof, y), y] for y in (.045, .07, .095, .120, .140)], .0007, L)])
    def zf(x, y):
        r = rad_at(prof, y); d = .023
        d = .0245 if y < .09 else .0238
        return min(d*math.sqrt(1-(x/.05)**2), math.sqrt(max(r*r-x*x, 0)))+.0006
    sign = [stroke(f"hair{k}", [(x+.006*math.sin(t*1.25), .063+t*.0105) for t in range(7)], .0017, S_, zf) for k, x in enumerate((-.012, 0, .012))]
    return "Shampoo bottle 22 cm: bellied oval bottle, flip-top cap, label with wavy hair strands", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_cap", "plastic", cap), layer("Paper_label", "paper", [label]+sign)], T({"cap": part(["Plastic_cap"], "hinge", [0, .191, -.019], [1, 0, 0])})

@piece("conditioner")
def conditioner():
    # tall slim cylinder 6.4 cm across, 23 cm with pump
    B, C, L, S_ = "#e6d9c6", "#c8b39a", "#c98d86", "#fbf3ea"
    prof = [[.028, 0], [.032, .005], [.032, .148], [.030, .160], [.022, .170], [.015, .173], [.014, .180]]
    body = [lathe("body", [0, 0, 0], prof, B)]
    label = [lathe("band", [0, 0, 0], [[.0327, .035], [.0327, .125]], L), ring("hem", .026, .031, .0328, .030, C), ring("hem2", .129, .134, .0328, .030, C)]
    zf = lambda x, y: math.sqrt(.0327**2-x*x)
    lock = [(.008-.012*math.sin(t/9*math.pi*1.2), .114-t*.0058) for t in range(10)]
    cx, cy = lock[-1][0]+.0075, lock[-1][1]
    lock += [(cx-(.0075-.0005*t)*math.cos(t*.62), cy-(.0075-.0005*t)*math.sin(t*.62)) for t in range(1, 10)]
    sign = [stroke("lock", lock, .0024, S_, zf), stroke("lock2", [(x+.0085, y) for x, y in lock[:8]], .0016, S_, zf)]
    return "Conditioner bottle: tall round bottle with a pump, rose label with a curling lock of hair", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_pump", "plastic", pump(.180, C)), layer("Paper_label", "paper", label+sign)], T({"pump": part(["Plastic_pump"], "slide", [0, .18, 0], [0, 1, 0])}, aka=["hair conditioner"])

@piece("body_lotion")
def body_lotion():
    # round bellied bottle, wide at the foot, 8.6 cm across, 19 cm with pump
    B, C, L, S_, Y = "#f3ead3", "#f4f4f0", "#a9c49a", "#fdf8ee", "#e8b446"
    prof = [[.036, 0], [.042, .008], [.044, .030], [.042, .052], [.035, .085], [.031, .100], [.027, .113], [.018, .124], [.0145, .127], [.014, .134]]
    body = [lathe("body", [0, 0, 0], prof, B)]
    label = [lathe("band", [0, 0, 0], [[rad_at(prof, y)+.0008, y] for y in (.022, .030, .040, .052, .065, .080)], L)]
    zf = lambda x, y: math.sqrt(max((rad_at(prof, y)+.001)**2-x*x, 0))
    sign = [dot(f"petal{i}", .0105*math.cos(a), .051+.0105*math.sin(a), .012, .012, S_, zf, t=.005) for i, a in enumerate(math.radians(90+72*k) for k in range(5))]
    sign.append(dot("heart", 0, .051, .010, .010, Y, zf, t=.008))
    return "Body lotion bottle: round-bellied bottle with a pump, green label with a white blossom", [layer("Plastic", "plastic", body, hollow=True),
        layer("Plastic_pump", "plastic", pump(.133, C)), layer("Paper_label", "paper", label+sign)], T({"pump": part(["Plastic_pump"], "slide", [0, .133, 0], [0, 1, 0])}, aka=["lotion"])

@piece("hand_sanitizer")
def hand_sanitizer():
    # squat clear bottle, rounded square, 7 x 4.6 cm, 17 cm with pump
    G, C, L, S_, D = "#cfe4ea", "#f4f5f3", "#f6f7f5", "#e3a98a", "#3b92c4"
    body = [bx("body", -.035, .035, 0, .100, -.023, .023, G, round=.45), bx("foot", -.022, .022, -.01, .004, -.012, .012, G, round=.6, mode="sub"),
            lathe("shoulder", [0, 0, 0], [[.022, .092], [.017, .103], [.0145, .106], [.014, .113]], G, blend=.006)]
    label = [bx("card", -.026, .026, .016, .083, .0222, .0238, L, round=.3)]
    zf = lambda x, y: .0240
    sign = [drop("drop", .002, .056, .020, D, zf), dot("palm", -.002, .031, .024, .013, S_, zf),
            stroke("thumb", [(-.012, .031), (-.019, .040)], .0028, S_, zf)]
    sign += [stroke(f"finger{i}", [(.005, y), (.019, y+.002)], .0022, S_, zf) for i, y in enumerate((.0265, .0315, .0365))]
    return "Hand sanitizer: squat clear bottle with a pump, label with a drop over a hand", [layer("Clear_plastic", "plastic", body, hollow=True, rough=.1),
        layer("Plastic_pump", "plastic", pump(.112, C)), layer("Paper_label", "paper", label+sign)], T({"pump": part(["Plastic_pump"], "slide", [0, .112, 0], [0, 1, 0])})

@piece("soap_dispenser")
def soap_dispenser():
    # stoneware jar 8 cm across, 12 cm, steel pump: 19 cm
    CE, M, S_ = "#e4dccb", "#b9bdc0", "#8fab9b"
    prof = [[.033, 0], [.039, .004], [.040, .012], [.040, .108], [.038, .116], [.031, .120], [.017, .122]]
    body = [lathe("body", [0, 0, 0], prof, CE), ring("groove", .0135, .0155, .042, .0393, CE, mode="sub")]
    zf = lambda x, y: math.sqrt(.040**2-x*x)
    sign = [dot("b1", -.006, .060, .022, .022, S_, zf, t=.006), dot("b2", .012, .076, .014, .014, S_, zf), dot("b3", .009, .046, .009, .009, S_, zf)]
    y = .121
    p = [cyl("collar", [0, y+.012, 0], .019, .026, M, round=.1), cyl("cap", [0, y+.028, 0], .014, .008, M, round=.3), cyl("stem", [0, y+.045, 0], .006, .032, M),
         cyl("head", [0, y+.064, 0], .0105, .028, M, round=.2), bent("spout", [(0, y+.071, 0), (-.044, y+.071, .005), (-.056, y+.062, .0065)], .0038, M, f=.012)]
    return "Soap dispenser: stoneware jar with raised bubbles and a steel pump with a long spout", [layer("Ceramic", "ceramic", body, hollow=True, finish="glazed"),
        layer("Ceramic_sign", "ceramic", sign), layer("Steel_pump", "stainless_steel", p)], T({"pump": part(["Steel_pump"], "slide", [0, .122, 0], [0, 1, 0])}, setting=["home"])

@piece("electric_toothbrush")
def electric_toothbrush():
    # 25 cm: brush standing in its charger, cord running back
    W, G, B, BR, K = "#eef0f0", "#c3c9ce", "#45a9c4", "#f2f6f6", "#55585e"
    base = [lathe("base", [0, 0, 0], [[.032, 0], [.035, .004], [.033, .014], [.023, .024], [.019, .026]], W), cyl("socket", [0, .030, 0], .0185, .016, W, mode="sub", round=.1)]
    cord = [bent("cord", [(.030, .0045, -.006), (.062, .0035, -.014), (.085, .0035, -.040), (.070, .0035, -.066)], .0032, K, f=.018)]
    handle = [lathe("grip", [0, 0, 0], [[.0145, .022], [.0175, .030], [.0165, .060], [.0150, .100], [.0165, .135], [.0160, .146], [.0105, .156], [.006, .160]], W)]
    trim = [ring("band", .146, .150, .0164, .012, G)] + [bx(f"rib{i}", -.007+abs(i-2)*.0012, .007-abs(i-2)*.0012, y, y+.0038, .012, .0174, B, round=.6) for i, y in enumerate((.096, .103, .110, .117, .124))]
    trim += [ball("button", [0, .074, .0155], [.014, .020, .006], G), ball("lamp1", [0, .050, .0163], [.005, .005, .004], B)]
    head = [lathe("neck", [0, 0, 0], [[.0075, .157], [.0062, .175], [.0048, .215], [.0052, .226]], W), ball("pad", [0, .236, 0], [.018, .030, .010], W, blend=.004)]
    bristle = [cyl(f"tuft{i}{j}", [x, y, .0085], .0024, .010, B if j in (1, 2) else BR, axis="z", round=.3) for i, x in enumerate((-.0047, 0, .0047)) for j, y in enumerate((.2265, .2328, .2391, .2454)) if not (i != 1 and j in (0, 3))]
    return "Electric toothbrush standing in its charger, cord behind, round-ended head with blue and white bristles", [layer("Plastic", "plastic", base+handle), layer("Plastic_trim", "plastic", trim),
        layer("Plastic_head", "plastic", head), layer("Plastic_bristles", "plastic", bristle, rough=.6), layer("Rubber", "rubber", cord)], T({"brush_head": part(["Plastic_head", "Plastic_bristles"], "loose")})

@piece("dental_floss")
def dental_floss():
    # flip case 6 cm wide, 7 cm high, 2.6 deep; the clear front is open to the spool
    G, G2, W, W2, M = "#c4dde6", "#b0cfdb", "#f6f6f2", "#8fa4ae", "#c3c7ca"
    case = [bx("body", -.030, .030, .002, .050, -.013, .013, G, round=.45), bx("waist", .0285, .04, .026, .040, -.02, .02, G, round=.8, mode="sub", blend=.003, mirror="x"),
            bx("well", -.026, .026, .006, .046, -.009, .03, G, round=.45, mode="sub"), bx("feet", .012, .019, 0, .006, -.006, .006, G, round=.4, mirror="x"),
            cyl("axle", [0, .026, -.004], .0045, .016, G, axis="z")]
    lid = [bx("lid", -.0285, .0285, .0501, .069, -.0125, .0125, G2, round=.55), bx("lip", -.011, .011, .047, .056, .010, .0145, G2, round=.6)]
    spool = [cyl("roll", [0, .026, -.001], .0185, .014, W, axis="z", round=.12), cyl("eye", [0, .026, .004], .0075, .02, W, axis="z", mode="sub", round=0),
             ring("core", -.008, .0085, .0078, .0046, W2, at=[0, .026, 0], rotate=[90, 0, 0])]
    thread = [rod("thread", [-.017, .033, .0062], [.002, .0485, .008], .0008, W), rod("tail", [.002, .0485, .008], [.008, .0505, .0125], .0008, W)]
    cutter = [bx("blade", .003, .014, .0465, .0505, .008, .0135, M, round=.2)]
    return "Dental floss: flip case with its lid closed, white spool showing, thread led to a small cutter", [layer("Clear_plastic", "plastic", case, rough=.1),
        layer("Clear_plastic_lid", "plastic", lid, rough=.1), layer("Nylon", "plastic", spool+thread), layer("Steel", "steel", cutter)], T({"lid": part(["Clear_plastic_lid"], "hinge", [0, .051, -.0125], [1, 0, 0])}, aka=["floss"])

@piece("mouthwash")
def mouthwash():
    # flat square-shouldered bottle 9 x 5.4 cm, 21 cm high
    T_, W, L, D = "#4cbcb4", "#f2f3f1", "#f4f7f6", "#2b8d93"
    body = [bx("low", -.041, .041, 0, .045, -.025, .025, T_, round=.35), bx("mid", -.037, .037, .038, .110, -.0225, .0225, T_, round=.25, blend=.004),
            bx("top", -.043, .043, .106, .146, -.027, .027, T_, round=.3, blend=.003), bx("shoulder", -.030, .030, .140, .162, -.020, .020, T_, round=.7, blend=.01),
            cyl("neck", [0, .168, 0], .0145, .022, T_), bx("groove", -.05, .05, .128, .132, .0252, .04, T_, mode="sub", round=.3)]
    ringn = [ring("collar", .174, .178, .019, .012, W)]
    cap = [cyl("cap", [0, .1945, 0], .0205, .033, W, round=.12), ring("lip", .1785, .183, .0215, .016, W)]
    label = [bx("card", -.029, .029, .054, .104, .0216, .0233, L, round=.25)]
    zf = lambda x, y: .0236
    tooth = [dot("crown", 0, .086, .030, .022, W, zf), dot("cl", -.0085, .091, .015, .015, W, zf), dot("cr", .0085, .091, .015, .015, W, zf),
             stroke("rl", [(-.0085, .084), (-.0075, .066)], .0045, W, zf), stroke("rr", [(.0085, .084), (.0075, .066)], .0045, W, zf)]
    edge = [stroke("outline", [(-.004, .0985), (-.012, .101), (-.018, .094), (-.0165, .082), (-.012, .072), (-.0095, .062), (-.005, .0625), (-.002, .0735), (.002, .0735), (.005, .0625), (.0095, .062), (.012, .072), (.0165, .082), (.018, .094), (.012, .101), (.004, .0985), (-.004, .0985)], .0016, D, lambda x, y: .0242)]
    return "Mouthwash: flat teal bottle with square shoulders and waist, white screw cap, a tooth on the label", [layer("Plastic", "plastic", body, hollow=True, rough=.12),
        layer("Plastic_cap", "plastic", cap+ringn), layer("Paper_label", "paper", label+tooth+edge)], T({"cap": part(["Plastic_cap"], "loose")})

@piece("curling_iron")
def curling_iron():
    # 37 cm long, barrel 3 cm, lies on its little wire stand
    K, K2, M, M2, G = "#35363b", "#55575e", "#c8ccd0", "#9aa0a6", "#c9a25a"
    y = .040
    def x(n, a, b, r, c, **k): return rod(n, (a, y, 0), (b, y, 0), r, c, **k)
    barrel = [x("barrel", -.150, -.030, .0145, M, round_=.1), x("collar", -.036, -.004, .0185, M2, round_=.15)]
    tip = [x("tip", -.186, -.149, .0160, K, round_=.35), ring("tipring", -.004, .004, .0168, .012, K2, at=[-.155, y, 0], rotate=[0, 0, 90])]
    handle = [x("root", -.006, .030, .0215, K, round_=.2), x("grip", .026, .145, .0172, K, round_=.25), x("end", .143, .168, .0125, K, round_=.3),
              ball("knob", [.172, y, 0], [.022, .022, .022], K2)]
    trim = [ring("band", -.003, .003, .0188, .013, G, at=[.040, y, 0], rotate=[0, 0, 90]), bx("switch", .012, .030, y+.018, y+.0255, -.006, .006, K2, round=.5)]
    clamp = [rod("shell", (-.140, y+.0185, 0), (-.012, y+.0185, 0), .0055, M, round_=1), bx("leaf", -.140, -.030, y+.0145, y+.019, -.009, .009, M, round=.4),
             bent("lever", [(-.014, y+.019, 0), (.010, y+.030, 0), (.026, y+.036, 0)], .0048, M2, f=.01)]
    thumb = [bx("thumb", .012, .045, y+.033, y+.042, -.011, .011, K, round=.6), bx("pin", -.022, -.012, y+.010, y+.025, -.008, .008, M2, round=.2)]
    stand = [bent(n, [(-.022, y-.014, z), (-.040, .0032, z*2), (-.012, .0032, z*2.2)], .0032, M2, f=.008) for n, z in (("sl", .012), ("sr", -.012))]
    stand.append(rod("foot", (-.013, .0032, -.026), (-.013, .0032, .026), .0032, M2, round_=1))
    cord = [bent("cord", [(.172, y, 0), (.196, y-.004, 0), (.205, .0045, .012), (.200, .0045, .055), (.168, .0045, .072), (.130, .0045, .060)], .0042, K, f=.022)]
    return "Curling iron: steel barrel with a spring clamp and thumb lever, black handle, wire stand, cord", [layer("Steel", "stainless_steel", barrel+stand), layer("Steel_clamp", "stainless_steel", clamp),
        layer("Plastic", "plastic", tip+handle+trim), layer("Plastic_clamp", "plastic", thumb), layer("Rubber", "rubber", cord)], T({"clamp": part(["Steel_clamp", "Plastic_clamp"], "hinge", [-.017, y+.019, 0], [0, 0, 1])})

@piece("hair_straightener")
def hair_straightener():
    # 29 cm long, 3.4 cm wide, arms open about 13 degrees, hinge at +x
    K, K2, PL, G = "#34353a", "#53555c", "#ddccb8", "#c9a25a"
    def arm(n, s):   # built along -x from the hinge; s = +1 upper, -1 lower (plate on the inner side)
        return grp(n, [bx("bar", -.265, .008, 0, .020, -.017, .017, K, round=.55), bx("belly", -.11, 0, -.004 if s < 0 else .008, .012 if s < 0 else .024, -.0165, .0165, K, round=.7, blend=.012),
                       bx("bed", -.240, -.125, -.001 if s > 0 else .016, .004 if s > 0 else .022, -.0125, .0125, K, mode="sub", round=.2)])
    def plate(y0, y1): return bx("plate", -.238, -.127, y0, y1, -.0115, .0115, PL, round=.25)
    ux = [.125, .047, 0]; lx = [.125, .004, 0]
    up_ = grp("upper", [arm("ua", 1)], at=ux, rotate=[0, 0, -13])
    lo = grp("lower", [arm("la", -1)], at=lx)
    pu = grp("pu", [plate(-.0015, .0045)], at=ux, rotate=[0, 0, -13])
    pl = grp("pl", [plate(.0155, .0215)], at=lx)
    trim = [grp("badge", [bx("b", -.120, -.095, .0225, .0255, -.006, .006, G, round=.3)], at=ux, rotate=[0, 0, -13])]
    hinge = [cyl("pin", [.128, .034, 0], .0165, .038, K2, axis="z", round=.25), bx("block", .112, .146, .006, .060, -.015, .015, K2, round=.6),
             cyl("cap", [.128, .034, .0195], .007, .005, G, axis="z")]
    boot = [rod("boot", (.142, .030, 0), (.170, .022, 0), .0085, K, round_=.5)] + [ring(f"r{i}", -.0022, .0022, .0105, .006, K, at=[.147+.008*i, .0286-.0023*i, 0], rotate=[0, 0, 74]) for i in range(3)]
    cord = [bent("cord", [(.168, .0225, 0), (.188, .0045, .004), (.200, .0045, .040), (.170, .0045, .065), (.135, .0045, .055)], .0042, K, f=.022)]
    return "Hair straightener: two black arms open at their hinge, ceramic plates facing, swivel cord", [layer("Plastic", "plastic", [lo]+hinge), layer("Plastic_arm", "plastic", [up_]),
        layer("Ceramic", "ceramic", [pl]), layer("Ceramic_arm", "ceramic", [pu]), layer("Brass", "brass", trim), layer("Rubber", "rubber", boot+cord)], T({"arm": part(["Plastic_arm", "Ceramic_arm", "Brass"], "hinge", [.128, .034, 0], [0, 0, 1])}, aka=["flat iron"])

@piece("hairspray")
def hairspray():
    # tall slim aerosol 6.2 cm across, 27 cm
    AL, AL2, W, L, S_ = "#c3c7cb", "#a7adb3", "#f3f4f2", "#8a6fb0", "#f6efff"
    can = [lathe("can", [0, 0, 0], [[.027, 0], [.031, .006], [.031, .222], [.0322, .226], [.0322, .231], [.029, .236], [.024, .246], [.015, .251], [.014, .252]], AL),
           cyl("dish", [0, -.002, 0], .024, .016, AL, mode="sub", round=.4), ring("seam", .009, .0125, .0322, .029, AL2), ring("valve", .250, .256, .0155, .006, AL2)]
    nozzle = [cyl("stem", [0, .259, 0], .0055, .012, W), lathe("button", [0, 0, 0], [[.0095, .261], [.0105, .266], [.012, .279], [.0095, .282]], W),
              cyl("jet", [0, .272, .012], .0036, .006, "#4a4d55", axis="z")]
    label = [lathe("band", [0, 0, 0], [[.0317, .050], [.0317, .180]], L)]
    zf = lambda x, y: math.sqrt(.0317**2-x*x)
    sign = [stroke(f"hair{k}", [(-.014+k*.0065+.0045*math.sin(t*.9), .075+t*.0125) for t in range(7)], .0017, S_, zf) for k in range(3)]
    sign += [dot(f"mist{i}", x, y, d, d, S_, zf) for i, (x, y, d) in enumerate(((.012, .152, .006), (.018, .166, .0048), (.008, .166, .004), (.017, .140, .004)))]
    return "Hairspray: tall silver aerosol can with a press nozzle, violet band with hair and spray dots", [layer("Aluminium", "aluminium", can, hollow=True),
        layer("Plastic_nozzle", "plastic", nozzle), layer("Paper_label", "paper", label+sign)], T({"nozzle": part(["Plastic_nozzle"], "slide", [0, .256, 0], [0, 1, 0])}, aka=["hair spray"])

@piece("hair_gel")
def hair_gel():
    # wide tub 10.5 cm across, 9 cm, ribbed screw lid
    G, G2, L, D = "#bfe0e8", "#dbe9ec", "#3f7fae", "#f4f8fa"
    tub = [lathe("tub", [0, 0, 0], [[.044, 0], [.051, .006], [.052, .020], [.052, .062], [.049, .066], [.049, .070]], G)]
    lid = [cyl("lid", [0, .080, 0], .0535, .022, G2, round=.12), ring("top", .0905, .0935, .042, .038, G2), ring("rim", .069, .073, .0548, .050, G2),
           cyl("rib", [0, .081, 0], .0016, .016, G2, round=.5, repeat=rad(36, .0535))]
    label = [lathe("band", [0, 0, 0], [[.0527, .016], [.0527, .054]], L)]
    zf = lambda x, y: math.sqrt(.0527**2-x*x)
    sign = [stroke("spine", [(-.019, .044), (-.006, .044), (.006, .044), (.019, .044)], .0035, D, zf)]
    sign += [stroke(f"tooth{i}", [(x, .044), (x, .026)], .0017, D, zf) for i, x in enumerate((-.018, -.012, -.006, 0, .006, .012, .018))]
    return "Hair gel: wide clear tub with a ribbed screw lid, blue band with a comb", [layer("Clear_plastic", "plastic", tub, hollow=True, rough=.1),
        layer("Clear_plastic_lid", "plastic", lid, rough=.2), layer("Paper_label", "paper", label+sign)], T({"lid": part(["Clear_plastic_lid"], "loose")})

@piece("shaving_cream")
def shaving_cream():
    # stout foam can 7 cm across, 19 cm, with a bent foam spout
    W, AL, C, L, S_, K = "#eef0ee", "#b9bec3", "#f6f6f3", "#2f5f8f", "#e9eef2", "#c7ccd1"
    can = [lathe("can", [0, 0, 0], [[.032, 0], [.036, .006], [.035, .010], [.035, .142], [.0362, .145], [.0355, .150]], W), cyl("dish", [0, -.002, 0], .028, .016, W, mode="sub", round=.4)]
    rims = [ring("foot", .002, .009, .0366, .032, AL), ring("shoulder", .146, .153, .0365, .026, AL)]
    nozzle = [lathe("dome", [0, 0, 0], [[.0325, .151], [.031, .160], [.022, .168], [.012, .172]], C), cyl("post", [0, .176, 0], .0095, .014, C),
              bx("button", -.012, .012, .178, .191, -.015, .013, C, round=.55), rod("spout", (0, .184, .006), (0, .190, .040), .0065, C, round_=.5),
              cyl("mouth", [0, .1904, .0425], .0038, .010, "#4a4d55", axis="z", mode="sub", round=0)]
    label = [lathe("band", [0, 0, 0], [[.0357, .030], [.0357, .122]], L), ring("line", .017, .024, .0358, .033, L)]
    zf = lambda x, y: math.sqrt(.0357**2-x*x)
    sign = [stroke("head", [(-.016, .096), (0, .096), (.016, .096)], .0055, S_, zf), stroke("edge", [(-.016, .107), (0, .107), (.016, .107)], .0018, S_, zf),
            stroke("neck", [(0, .092), (0, .080)], .003, S_, zf), stroke("handle", [(0, .080), (0, .048)], .0050, S_, zf)]
    return "Shaving cream: stout white foam can with a domed top and forward spout, blue band with a razor", [layer("Aluminium", "aluminium", can, hollow=True, finish="painted"),
        layer("Aluminium_rim", "aluminium", rims), layer("Plastic_nozzle", "plastic", nozzle), layer("Paper_label", "paper", label+sign)], T({"nozzle": part(["Plastic_nozzle"], "slide", [0, .176, 0], [0, 1, 0])}, aka=["shaving foam"])

@piece("electric_razor")
def electric_razor():
    # rotary shaver 16 cm high, three heads tilted to the front
    K, S_, S2, M = "#2e2f34", "#aeb3b8", "#7d838a", "#d6d9dc"
    prof = [[.022, 0], [.029, .006], [.031, .022], [.026, .056], [.0245, .072], [.028, .098], [.033, .116], [.031, .126]]
    def flat(e, c): return side([(-.014-e, -.004), (.013+e, -.004), (.022+e, .040), (.022+e, .108), (.015+e, .134), (-.008-e, .134), (-.020-e, .100), (-.023-e, .045)], .06, c, soft=.014, mode="intersect")
    body = [grp("shell", [lathe("l", [0, 0, 0], prof, S_), flat(0, S_)]), ]
    front = [grp("face", [lathe("l", [0, 0, 0], [[r*.64, h] for r, h in prof[1:]], K), grp("f", [flat(.0012, K), bx("fr", -.05, .05, 0, .2, .004, .05, K, mode="intersect")], mode="intersect")])]
    front += [ring("btn", -.003, .003, .0095, .0062, S2, at=[0, .079, .0222], rotate=[90, 0, 0]), ball("knob", [0, .079, .0212], [.012, .012, .006], K),
              ball("lamp1", [0, .042, .0215], [.006, .006, .004], S2), S("cylinder", "neck", [0, .130, .001], [.046, .026, .032], K, rotate=[22, 0, 0])]
    def disc(n, x, z):
        return grp(n, [cyl("cup", [0, .004, 0], .0185, .014, S2, round=.25), ring("rim", .008, .0135, .0175, .0125, M), cyl("foil", [0, .0115, 0], .0100, .006, M, round=.3),
                       ring("slot", .0125, .018, .0072, .0052, K, mode="sub"), cyl("hub", [0, .0152, 0], .0032, .003, K, round=.3)], at=[x, 0, z])
    heads = [grp("heads", [bx("plate", -.022, .022, -.010, .004, -.022, .010, K, round=.7), cyl("bl", [-.0185, -.003, -.012], .022, .014, K, round=.4, blend=.006),
                           cyl("br", [.0185, -.003, -.012], .022, .014, K, round=.4, blend=.006), cyl("fr", [0, -.003, .018], .022, .014, K, round=.4, blend=.006),
                           disc("d1", -.0188, -.013), disc("d2", .0188, -.013), disc("d3", 0, .019)], at=[0, .144, .004], rotate=[48, 0, 0])]
    return "Electric razor: waisted silver and black shaver with three rotary heads tipped forward, round button", [layer("Plastic", "plastic", body, rough=.25, metal=.4),
        layer("Plastic_grip", "plastic", front), layer("Steel_head", "stainless_steel", heads)], T({"head": part(["Steel_head"], "loose")}, aka=["electric shaver"])

@piece("nail_file")
def nail_file():
    # 17 cm metal file lying flat: tapered steel blade, grey handle with a hole
    ST, ST2, H = "#c6cacd", "#a4a9ae", "#80868d"
    blade = [grp("blade", [poly("out", [(-.085, -.0005), (-.066, -.0068), (.012, -.0068), (.012, .0068), (-.066, .0068), (-.085, .0005)], -.0012, .0012, ST)], at=[0, .0042, 0], rotate=[90, 0, 0])]
    face = [bx("grit", -.060, .000, .0050, .0060, -.0048, .0048, ST2, round=.3)]
    handle = [bx("tang", .006, .022, .0016, .0068, -.0058, .0058, H, round=.35), grp("grip", [poly("g", [(.016, -.0058), (.078, -.0095), (.078, .0095), (.016, .0058)], -.0042, .0042, H, soft=.003)], at=[0, .0042, 0], rotate=[90, 0, 0], blend=.004), cyl("butt", [.076, .0042, 0], .0095, .0084, H, round=.4, blend=.003),
              cyl("eye", [.073, .004, 0], .0034, .03, H, mode="sub", round=0)]
    turn = lambda n, s: grp(n, s, rotate=[0, 38, 0])
    return "Nail file: tapered steel blade with a rasp face, grey handle with a hanging hole", [layer("Steel", "stainless_steel", [turn("b", blade+face)]), layer("Plastic", "plastic", [turn("h", handle)])], T(mount="held")

@piece("cotton_balls")
def cotton_balls():
    # zip bag 18 x 24 x 6 cm, clear front open to the balls
    G, G2, W = "#b9d2dc", "#8fb3c4", "#f6f5f0"
    bag = [bx("back", -.088, .088, .008, .238, -.028, -.022, G, round=.3), bx("gusset", -.082, .082, 0, .020, -.028, .032, G, round=.9, blend=.006),
           bx("lip", -.084, .084, .006, .034, .022, .033, G, round=.8, blend=.008),
           cyl("hole", [0, .226, -.025], .0055, .03, G, axis="z", mode="sub", round=0), bx("slot", -.014, .014, .2235, .2285, -.05, 0, G, mode="sub", round=.5),
           bent("seam", [(.078, .012, .026), (.090, .050, .024), (.092, .110, .022), (.084, .170, .004), (.083, .208, -.022)], .0045, G, f=.03),
           bent("seam2", [(-.078, .012, .026), (-.090, .050, .024), (-.092, .110, .022), (-.084, .170, .004), (-.083, .208, -.022)], .0045, G, f=.03),
           bent("fold", [(.090, .045, .020), (.088, .030, -.022)], .004, G), bent("fold2", [(-.090, .045, .020), (-.088, .030, -.022)], .004, G),
           bent("fold3", [(.091, .120, .018), (.086, .125, -.022)], .004, G), bent("fold4", [(-.091, .120, .018), (-.086, .125, -.022)], .004, G)]
    zipper = [bx("zip", -.084, .084, .200, .206, -.024, -.017, G2, round=.5), bx("zip2", -.084, .084, .190, .1945, -.024, -.018, G2, round=.5)]
    rows = [(.030, (-.060, -.020, .020, .060)), (.064, (-.048, -.006, .040)), (.097, (-.064, -.023, .019, .060)), (.130, (-.045, -.003, .042)), (.162, (-.022, .020))]
    balls = [ball(f"c{j}{i}", [x, y, .016 if (i+j) % 2 else .008], [.043, .041, .042], W) for j, (y, xs) in enumerate(rows) for i, x in enumerate(xs)]
    balls += [ball(f"b{j}{i}", [x, y, -.010], .042, W) for j, (y, xs) in enumerate(((.047, (-.042, 0, .042)), (.112, (-.040, .002, .042)), (.147, (-.022, .022)))) for i, x in enumerate(xs)]
    return "Bag of cotton balls: clear zip bag with a hang hole, filled with soft white balls", [layer("Clear_plastic", "plastic", bag, hollow=True, rough=.1),
        layer("Plastic_zip", "plastic", zipper), layer("Cotton", "cotton", balls)], T(aka=["cotton wool balls"])

run(__file__)
