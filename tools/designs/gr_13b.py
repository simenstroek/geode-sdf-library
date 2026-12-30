"""Grow sheet 13, rows 3 and 4: lamps, lights and candles. All unlit."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

BRASS, BRASS_D = "#c2a061", "#a3834a"
BLACK = "#575b64"
WAX, WICK = "#f2e8cf", "#3a332c"
def flame(at, size): return {"for": "fire", "at": P(*at), "size": round(size, 4)}
def arc(n, x, y, z, R, t, c, **k):
    """Lower half of a ring standing in the xy plane."""
    return grp(n, [torus("ring", [x, y, z], R, t, c, axis="z"), bx("keep", x-R-2*t, x+R+2*t, y-R-2*t, y, z-2*t, z+2*t, c, mode="intersect")], **k)


@piece("bedside_lamp")
def bedside_lamp():
    # 45 cm high, shade 27 cm across at the hem
    foot = lathe("foot", [0, 0, 0], [[.066, 0], [.068, .012], [.052, .020], [.022, .032], [.011, .048], [.015, .062], [.029, .105], [.031, .135], [.022, .165], [.009, .190], [.015, .199], [.015, .207], [.008, .216]], BRASS)
    stand = [foot, rod("neck", [0, .21, 0], [0, .262, 0], .007, BRASS), cyl("holder", [0, .272, 0], .019, .036, BRASS, round=.004),
             rod("spider", [0, .40, 0], [.105, .40, 0], .003, BRASS, mirror="x"), rod("spider_z", [0, .40, 0], [0, .40, .105], .003, BRASS, mirror="z"), rod("harp", [0, .28, 0], [0, .405, 0], .003, BRASS),
             bent("chain", [(.012, .263, .008), (.036, .252, .014), (.040, .175, .016)], .0025, BRASS_D, f=.015), ball("pull", [.040, .172, .016], .012, BRASS_D)]
    shade = [shell("shade", [[.137, .262], [.099, .448]], .009, "#f6ecd6", floor=-1), ring("hem", .262, .270, .1385, .127, "#d9ccae"), ring("top", .441, .449, .1015, .091, "#d9ccae")]
    return "Bedside lamp 45 cm: turned brass foot, tapered linen shade, pull chain", [layer("Brass", "brass", stand), layer("Cloth_shade", "linen", shade, rough=.9), layer("Lamp", "lamp", [ball("bulb", [0, .325, 0], .06, "#fff3cf"), cyl("cap", [0, .292, 0], .013, .024, "#fff3cf")])], {"mount": "surface", "setting": ["home"]}


@piece("lantern")
def lantern():
    # hurricane lantern 31 cm, bail up to 41 cm
    I, I2 = "#938676", "#7f7365"
    tank = lathe("tank", [0, 0, 0], [[.074, 0], [.084, .007], [.084, .018], [.072, .026], [.078, .040], [.074, .058], [.050, .072], [.030, .078], [.030, .095], [.047, .098], [.047, .112], [.036, .116]], I)
    top = lathe("hat", [0, 0, 0], [[.040, .212], [.050, .216], [.050, .226], [.030, .232], [.030, .258], [.042, .262], [.042, .270], [.026, .274], [.026, .286], [.052, .290], [.048, .298], [.020, .310]], I2)
    frame = [tank, top, torus("eye", [0, .321, 0], .014, .0036, I, axis="z"),
             bent("tube", [(.066, .045, 0), (.092, .075, 0), (.092, .185, 0), (.074, .248, 0), (.026, .268, 0)], .0085, I, f=.03, mirror="x"),
             rod("bridge", [-.082, .221, 0], [.082, .221, 0], .004, I),
             torus("guard", [0, .165, 0], .060, .0028, I2),
             bent("cross_a", [(-.038, .114, .035), (0, .165, .061), (.038, .215, .035)], .0026, I2, f=.04), bent("cross_b", [(.038, .114, .035), (0, .165, .061), (-.038, .215, .035)], .0026, I2, f=.04),
             bent("cross_c", [(-.038, .114, -.035), (0, .165, -.061), (.038, .215, -.035)], .0026, I2, f=.04), bent("cross_d", [(.038, .114, -.035), (0, .165, -.061), (-.038, .215, -.035)], .0026, I2, f=.04),
             rod("key", [.028, .088, 0], [.060, .088, .018], .004, I), cyl("wheel", [.061, .088, .019], .012, .007, I, axis="x", round=.002),
             cyl("cap_fill", [-.045, .073, .030], .014, .018, I2, round=.003)]
    bail = [bent("bail", [(.078, .240, 0), (.090, .300, 0), (.052, .385, 0), (0, .405, 0), (-.052, .385, 0), (-.090, .300, 0), (-.078, .240, 0)], .0036, I2, f=.035)]
    globe = [shell("globe", [[.037, .110], [.052, .135], [.057, .165], [.050, .195], [.040, .214]], .0035, "#cfdcdd", floor=-1)]
    wick = [bx("wick", -.009, .009, .112, .134, -.003, .003, WICK)]
    return "Hurricane lantern 31 cm: tank, side tubes, glass globe in a wire guard, bail handle, wick unlit", [layer("Steel", "steel", frame, finish="painted"), layer("Steel_bail", "steel", bail, finish="painted"), layer("Clear_glass", "clear_glass", globe), layer("Cotton", "cotton", wick)], {"mount": "surface", "parts": {"bail": part(["Steel_bail"], "hinge", [0, .24, 0], [1, 0, 0])}, "sockets": {"flame": flame([0, .136, 0], .02)}}


@piece("oil_lamp_glass")
def oil_lamp_glass():
    # kerosene lamp 46 cm: pressed glass font, brass burner, tall chimney
    G = "#d3dedd"
    font = [shell("font", [[.062, 0], [.066, .010], [.042, .022], [.044, .032], [.076, .052], [.083, .075], [.072, .100], [.040, .116], [.030, .126]], .006, G),
            torus("belt", [0, .075, 0], .0815, .0045, G), ball("boss", [0, .066, .074], .026, G, mirror="z"), ball("boss_x", [.074, .066, 0], .026, G, mirror="x"),
            ball("boss_d", [.052, .066, .052], .026, G, mirror="xz")]
    burner = [lathe("collar", [0, 0, 0], [[.032, .120], [.034, .134], [.026, .140], [.028, .150], [.047, .156], [.047, .168], [.040, .172]], BRASS), torus("gallery", [0, .185, 0], .038, .0035, BRASS),
              rod("post", [.036, .165, 0], [.036, .186, 0], .004, BRASS, mirror="x"), rod("post_z", [0, .165, .036], [0, .186, .036], .004, BRASS, mirror="z"),
              rod("key", [.040, .150, 0], [.088, .150, 0], .004, BRASS), cyl("wheel", [.090, .150, 0], .015, .007, BRASS_D, axis="x", round=.002), cyl("wick_tube", [0, .178, 0], .012, .016, BRASS_D)]
    chimney = [shell("chimney", [[.037, .172], [.040, .195], [.058, .235], [.057, .262], [.035, .320], [.029, .355], [.030, .430], [.034, .460]], .0046, G, floor=-1)]
    wick = [bx("wick", -.009, .009, .182, .198, -.003, .003, WICK)]
    return "Oil lamp 46 cm: glass font, brass burner with wick key, glass chimney, unlit", [layer("Clear_glass", "clear_glass", font), layer("Brass", "brass", burner), layer("Clear_glass_chimney", "clear_glass", chimney), layer("Cotton", "cotton", wick)], {"mount": "surface", "parts": {"chimney": part(["Clear_glass_chimney"], "loose")}, "sockets": {"flame": flame([0, .20, 0], .022)}}


@piece("string_lights")
def string_lights():
    # coil of fairy lights 30 cm across, lying flat
    C = "#c9ad72"
    loops = [(0, 0, .012, .124, 1.5, 0), (.006, .004, .017, .119, -2.5, 2), (-.007, .002, .022, .128, 2, -2), (.003, -.006, .027, .116, -1, -3),
             (-.003, .005, .031, .131, 3, 1.5), (.008, -.002, .020, .110, 0, 3.5), (-.006, -.005, .015, .135, -2, -1), (0, .002, .035, .121, 1, 2.5)]
    wire, bulbs = [], []
    for i, (x, z, y, R, a, b) in enumerate(loops):
        g = torus(f"loop{i}", [x, y, z], R, .0021, C); g["rotate"] = [a, 0, b]; wire.append(g)
        for j in range(5):
            t = math.radians(j*72+i*47); px, pz = R*math.cos(t), R*math.sin(t)
            py = y - pz*math.sin(math.radians(a)) + px*math.sin(math.radians(b))
            ux, uz = math.cos(t), math.sin(t); out = .011 if (i+j) % 2 else .004
            end = (x+px+ux*out, py+(.006 if (i+j) % 3 else -.002), z+pz+uz*out)
            wire.append(rod(f"stem{i}_{j}", (x+px, py, z+pz), end, .0021, C))
            bulbs.append(ball(f"bulb{i}_{j}", P(*end), .0135, "#fff0c4"))
    return "Fairy lights: a flat coil of thin wire with forty small bulbs, unlit", [layer("Copper", "copper", wire, finish="plated"), layer("Lamp", "lamp", bulbs)], {"mount": "surface", "setting": ["home"]}


@piece("neon_sign")
def neon_sign():
    # star of glass tube on a round foot, 41 cm high
    cy, T = .235, "#ffe6de"
    def v(deg, R): return (R*cs(deg), cy+R*sn(deg), 0)
    pts = [(.019, .160, 0)] + [v(-54+36*k, .17 if k % 2 == 0 else .074) for k in range(9)] + [(-.019, .160, 0)]
    tube = [bent("tube", pts, .0085, T, f=.016, seg=5)]
    base = [lathe("foot", [0, 0, 0], [[.070, 0], [.074, .006], [.074, .042], [.069, .048]], "#3d3a3c"), torus("lip", [0, .040, 0], .073, .003, "#57514f")]
    posts = [rod("post", [.019, .046, 0], [.019, .156, 0], .0055, "#3d3a3c", mirror="x"), cyl("cap", [.019, .158, 0], .011, .022, "#3d3a3c", round=.003, mirror="x"),
             bx("tie", -.022, .022, .108, .118, -.005, .005, "#3d3a3c")]
    return "Neon star 41 cm: one bent tube on two posts, black round foot, unlit", [layer("Plastic", "plastic", base), layer("Steel", "steel", posts, finish="painted"), layer("Lamp", "lamp", tube)], {"mount": "surface"}


def can(at, tip, c=BLACK):
    """A par can of 19 cm across and 21 cm long, looking to +z, its front tipped down by tip degrees. Returns (body, reflector, bulb)."""
    def turn(n, kids): return grp(n, kids, at=P(*at), rotate=[90+tip, 0, 0])
    hull = grp("hull", [lathe("shellb", [0, 0, 0], [[.048, -.112], [.068, -.104], [.076, -.072], [.078, -.052], [.090, -.044], [.090, .072], [.097, .078], [.097, .096]], c),
                        cyl("mouth", [0, .045, 0], .083, .13, c, mode="sub", round=0)])
    body = [hull, torus("rib1", [0, -.092, 0], .071, .006, c), torus("rib2", [0, -.070, 0], .077, .006, c), torus("rib3", [0, -.020, 0], .090, .004, c), torus("rib4", [0, .050, 0], .090, .004, c),
            cyl("back", [0, -.116, 0], .030, .014, c, round=.003),
            bx("clip", .056, .078, .062, .112, .056, .078, c, round=.004, mirror="xz")]
    refl = [shell("cup", [[.034, -.022], [.060, .020], [.084, .072]], .005, "#d8dade", floor=.006)]
    bulb = [ball("bulb", [0, .004, 0], .046, "#f5f2e6"), cyl("neck", [0, -.016, 0], .012, .012, "#f5f2e6")]
    return [turn("can", body)], [turn("reflector", refl)], [turn("light", bulb)]


@piece("spotlight")
def spotlight():
    # floor par light, 27 cm high
    y = .175
    body, refl, bulb = can((0, y, 0), -12)
    yoke = [cyl("knob", [.103, y, 0], .023, .026, BLACK, axis="x", round=.004, mirror="x"),
            bent("leg", [(.108, .008, .075), (.108, y, .010), (.108, y, -.010), (.108, .008, -.075)], .0080, "#6c7079", f=.02, mirror="x"),
            bent("skid", [(.108, .008, .085), (.108, .008, -.085)], .0080, "#6c7079", mirror="x"),
            rod("cross_f", [-.108, .008, .080], [.108, .008, .080], .008, "#6c7079"), rod("cross_b", [-.108, .008, -.080], [.108, .008, -.080], .008, "#6c7079")]
    return "Stage spotlight on a floor bracket: ribbed black can, silver reflector, bulb", [layer("Steel", "steel", yoke, finish="painted"), layer("Aluminium_can", "aluminium", body, finish="painted"), layer("Aluminium", "aluminium", refl), layer("Lamp", "lamp", bulb)], {"mount": "ground", "parts": {"head": part(["Aluminium_can", "Aluminium", "Lamp"], "hinge", [0, y, 0], [1, 0, 0])}}


@piece("stage_light")
def stage_light():
    # par can under a piece of box truss, 36 cm long, 56 cm high in all
    y = .132; A, S_ = "#c3c7cc", "#6c7079"
    lo, hi = .43, .53
    truss = [rod("chord_lo", [-.178, lo, .055], [.178, lo, .055], .013, A, mirror="z"), rod("chord_hi", [-.178, hi, .055], [.178, hi, .055], .013, A, mirror="z")]
    for k in range(3):
        x0, x1 = -.168+.112*k, -.168+.112*(k+1)
        truss += [rod(f"d{k}", [x0, lo, .055], [x1, hi, .055], .0065, A, mirror="z"), rod(f"e{k}", [x0, hi, .055], [x1, lo, .055], .0065, A, mirror="z")]
    for k in range(4):
        x = -.168+.112*k
        truss += [rod(f"v{k}", [x, lo, .055], [x, hi, .055], .0065, A, mirror="z"), rod(f"t{k}", [x, hi, -.055], [x, hi, .055], .0065, A)]
    body, refl, bulb = can((0, y+.0, 0), 28)
    top = .335
    yoke = [bx("clamp", -.028, .028, lo-.030, lo+.012, -.072, .072, S_, round=.006), rod("bolt", [0, top, 0], [0, lo-.02, 0], .011, S_), cyl("washer", [0, top+.015, 0], .024, .014, S_),
            bx("bar", -.120, .120, top-.010, top+.010, -.022, .022, S_, round=.004),
            bx("arm", .103, .118, y-.022, top, -.020, .020, S_, round=.005, mirror="x"), cyl("knob", [.108, y, 0], .023, .034, BLACK, axis="x", round=.004, mirror="x")]
    cable = [bent("cable", [(0, y+.060, -.098), (-.04, y+.14, -.14), (-.13, .30, -.10), (-.11, lo, -.055)], .0062, "#33353a", f=.07, seg=6)]
    return "Stage light hung by its yoke under a length of aluminium truss, can tipped down, cable to the truss", [layer("Aluminium", "aluminium", truss), layer("Steel", "steel", yoke, finish="painted"), layer("Aluminium_can", "aluminium", body, finish="painted"), layer("Aluminium_reflector", "aluminium", refl), layer("Lamp", "lamp", bulb), layer("Rubber", "rubber", cable)], {"mount": "ceiling", "parts": {"head": part(["Aluminium_can", "Aluminium_reflector", "Lamp"], "hinge", [0, y, 0], [1, 0, 0])}}


@piece("ceiling_lamp")
def ceiling_lamp():
    # semi flush drum lamp 42 cm across, 30 cm high
    N, S_ = "#d2ccc0", "#fdf6e4"
    metal = [ring("rim_low", .022, .046, .212, .196, N), ring("rim_high", .150, .172, .212, .196, N),
             lathe("canopy", [0, 0, 0], [[.055, .266], [.068, .276], [.068, .296]], N), rod("stem", [0, .15, 0], [0, .275, 0], .012, N), cyl("knuckle", [0, .255, 0], .020, .024, N, round=.004),
             ball("screw", [.045, .268, 0], .014, N, mirror="x"),
             rod("spider", [0, .162, 0], [.200, .162, 0], .005, N, mirror="x"), rod("spider_z", [0, .162, 0], [0, .162, .200], .005, N, mirror="z"),
             rod("centre", [0, .012, 0], [0, .165, 0], .005, N), lathe("finial", [0, 0, 0], [[.006, 0], [.016, .008], [.018, .016], [.026, .022], [.026, .028]], N)]
    shade = [shell("drum", [[.205, .040], [.205, .158]], .006, S_, floor=-1)]
    glass = [cyl("diffuser", [0, .031, 0], .198, .010, "#f6efdc", round=.002)]
    bulbs = [ball("bulb", [.085, .100, 0], .065, "#fff3cf", mirror="x"), rod("arm", [-.085, .130, 0], [.085, .130, 0], .012, "#fff3cf")]
    return "Ceiling lamp 42 cm: canopy and short stem, linen drum between metal rims, glass diffuser below", [layer("Stainless_steel", "stainless_steel", metal), layer("Cloth_shade", "linen", shade, rough=.9), layer("Clear_glass", "clear_glass", glass, rough=.5), layer("Lamp", "lamp", bulbs)], {"mount": "ceiling", "setting": ["home"]}


@piece("torch")
def torch():
    # hand torch 75 cm: ash stick, split canes, rope binding, pitch rag head, unlit
    stick = [lathe("stick", [0, 0, 0], [[.014, 0], [.019, .008], [.018, .10], [.021, .40], [.022, .60]], "#8a5c38")]
    for k in range(9):
        t = math.radians(k*40)
        stick.append(rod(f"cane{k}", [.019*math.cos(t), .46, .019*math.sin(t)], [.032*math.cos(t), .645, .032*math.sin(t)], .0075, "#a87a4a", round_=.004))
    rope = [torus(f"turn{k}", [0, .575+.0165*k, 0], .030+.0007*k, .0092, "#c8a878" if k % 2 else "#bb9a6a") for k in range(6)] + [torus("low", [0, .480, 0], .024, .0065, "#bb9a6a")]
    head = [lathe("wad", [0, 0, 0], [[.028, .645], [.039, .668], [.040, .705], [.031, .735], [.014, .748]], "#4a3d33"),
            ball("lump1", [.022, .702, .014], .036, "#4a3d33", blend=.008), ball("lump2", [-.020, .722, -.008], .034, "#4a3d33", blend=.008), ball("lump3", [-.008, .690, .026], .034, "#4a3d33", blend=.008),
            ball("lump4", [.004, .736, .008], .030, "#4a3d33", blend=.008)]
    return "Unlit wooden torch 75 cm: stick, split canes, rope binding, tarred rag head", [layer("Wood", "lumber", stick), layer("Rope", "rope", rope), layer("Cloth_head", "cloth", head)], {"mount": "held", "sockets": {"flame": flame([0, .745, 0], .075)}}


@piece("tea_light")
def tea_light():
    # 38 mm across, 16 mm high
    cup = [shell("cup", [[.0180, 0], [.0190, .0012], [.0190, .0165]], .0008, "#e0e3e6"), torus("lip", [0, .0162, 0], .0188, .00065, "#e0e3e6")]
    wax = [grp("wax", [cyl("fill", [0, .0072, 0], .0184, .0130, WAX, round=.0006), ball("pool", [0, .0225, 0], [.018, .020, .018], WAX, mode="sub", blend=.0015)])]
    wick = [rod("wick", [0, .010, 0], [.0008, .0205, 0], .0008, WICK, round_=.0006)]
    return "Tea light 38 mm in an aluminium cup, unlit", [layer("Aluminium", "aluminium", cup), layer("Wax", "wax", wax), layer("Cotton", "cotton", wick)], {"mount": "surface", "sockets": {"flame": flame([0, .022, 0], .008)}}


@piece("scented_candle")
def scented_candle():
    # jar 8 cm across, 10 cm high; wooden lid leans on it
    jar = [shell("jar", [[.037, 0], [.040, .004], [.040, .100]], .0035, "#dfe4e2", floor=.012)]
    wax = [cyl("wax", [0, .0415, 0], .0372, .061, WAX, round=.0015)]
    wick = [rod("wick", [0, .068, 0], [.001, .083, 0], .0013, WICK, round_=.001)]
    lid = [grp("lid", [grp("disc", [cyl("plate", [0, 0, 0], .0425, .014, "#ddb683", round=.003), cyl("plug", [0, -.008, 0], .034, .006, "#a67b4a", round=.001)], at=[.0584, .0432, 0], rotate=[0, 0, -75])], rotate=[0, 198, 0])]
    return "Scented candle in a frosted glass jar, unlit, the wooden lid leaning beside it", [layer("Clear_glass", "clear_glass", jar, rough=.4), layer("Wax", "wax", wax), layer("Cotton", "cotton", wick), layer("Wood_lid", "lumber", lid)], {"mount": "surface", "parts": {"lid": part(["Wood_lid"], "loose")}, "sockets": {"flame": flame([0, .085, 0], .012)}}


@piece("candle_holder")
def candle_holder():
    # brass candlestick 22 cm
    prof = [[.056, 0], [.058, .008], [.049, .013], [.046, .018], [.026, .028], [.013, .040], [.010, .050], [.017, .058], [.010, .066], [.009, .080], [.015, .096], [.016, .108], [.010, .126], [.008, .146],
            [.016, .157], [.008, .166], [.010, .172], [.022, .178], [.016, .184], [.017, .214], [.023, .217], [.023, .222]]
    body = [grp("stick", [lathe("turned", [0, 0, 0], prof, BRASS), cyl("bore", [0, .212, 0], .012, .04, BRASS_D, mode="sub", round=0)])]
    return "Brass candlestick 22 cm: wide foot, turned stem with knops, empty socket", [layer("Brass", "brass", body)], {"mount": "surface", "sockets": {"flame": flame([0, .24, 0], .012)}}


@piece("menorah")
def menorah():
    # seven branched, 36 cm high, 32 cm wide
    C, y = "#d6d3ca", .305
    foot = lathe("foot", [0, 0, 0], [[.076, 0], [.078, .008], [.066, .014], [.060, .024], [.030, .040], [.012, .056], [.010, .070], [.017, .080], [.010, .090]], C)
    body = [foot, rod("stem", [0, .07, 0], [0, .335, 0], .0075, C), ball("knop1", [0, .122, 0], .030, C), ball("knop2", [0, y-.140, 0], .026, C), ball("knop3", [0, y-.095, 0], .023, C), ball("knop4", [0, y-.050, 0], .022, C)]
    def cup(n, x, top, **k):
        return grp(n, [lathe("cup", [0, 0, 0], [[.006, 0], [.012, .006], [.008, .012], [.012, .018], [.0135, .040], [.017, .043], [.017, .048]], C), cyl("bore", [0, .05, 0], .0095, .036, C, mode="sub", round=0)], at=[x, top, 0], **k)
    sockets = {"flame4": flame([0, .396, 0], .012)}
    for i, R in enumerate((.050, .098, .146)):
        body += [arc(f"arm{i}", 0, y, 0, R, .0062, C), cup(f"cup{i}", R, y-.004, mirror="x")]
        sockets[f"flame{3-i}"] = flame([-R, y+.05, 0], .012); sockets[f"flame{5+i}"] = flame([R, y+.05, 0], .012)
    body.append(cup("cup_mid", 0, .328))
    return "Menorah 36 cm: turned foot, stem with knops, three pairs of curved arms, seven empty cups", [layer("Silver", "silver", body, rough=.4)], {"mount": "surface", "sockets": sockets}


@piece("snow_lantern")
def snow_lantern():
    # hollow cone of snowballs, 48 cm across, 42 cm high, a window in front for the light
    W = ["#f4f6f8", "#e9eef3"]; balls = []
    def one(n, x, y, z, d): balls.append(ball(f"b{len(balls)}", P(x, y, z), d, W[len(balls) % 2], blend=.006))
    for n, (R, y, d, count, turn) in enumerate(((.182, .056, .116, 11, 90+180/11), (.158, .138, .112, 10, 90), (.115, .220, .108, 7, 90+180/7), (.066, .296, .106, 4, 90))):
        for k in range(count):
            if n == 1 and k == 0: continue   # the window
            a = math.radians(turn+360*k/count); one(n, R*math.cos(a), y, R*math.sin(a), d*(1+.04*((k*7+n) % 3-1)))
    one(4, 0, .360, 0, .112)
    return "Snow lantern: rings of snowballs stacked into a hollow cone, one left out as a window", [layer("Snow", "snow", balls, rough=.7)], {"setting": ["garden"], "sockets": {"flame": flame([0, .03, 0], .08)}}


@piece("paper_lantern")
def paper_lantern():
    # round paper shade 40 cm, wire loop and hook above
    R, cy, W = .200, .200, "#f1ede3"
    prof = [P(R*math.cos(math.radians(a)), cy+R*math.sin(math.radians(a))) for a in (-76, -60, -42, -22, 0, 22, 42, 60, 76)]
    skin = grp("skin", [lathe("outer", [0, 0, 0], prof, W), ball("void", [0, cy, 0], 2*(R-.006), W, mode="sub"), cyl("mouths", [0, cy, 0], .046, .5, W, mode="sub", round=0)])
    ribs = [torus(f"rib{k}", [0, P(cy+R*sn(a))[0], 0], R*cs(a)-.0012, .0032, "#ddd7ca") for k, a in enumerate((-64, -53, -42, -31.5, -21, -10.5, 0, 10.5, 21, 31.5, 42, 53, 64))]
    top = cy+R*sn(76)
    wire = [torus("mouth_top", [0, top, 0], .049, .0045, "#8d9095"), torus("mouth_low", [0, cy-R*sn(76), 0], .049, .0045, "#8d9095"),
            bent("loop", [(-.049, top, 0), (-.030, top+.040, 0), (0, top+.048, 0), (.030, top+.040, 0), (.049, top, 0)], .0032, "#8d9095", f=.02),
            rod("cord", [0, top+.047, 0], [0, top+.105, 0], .0032, "#8d9095"), arc("hook", .014, top+.105, 0, .014, .0032, "#8d9095"),
            rod("drop", [0, cy+.09, 0], [0, top+.048, 0], .0032, "#8d9095")]
    bulb = [ball("bulb", [0, cy+.05, 0], .065, "#fff3cf"), cyl("socket", [0, cy+.09, 0], .016, .030, "#fff3cf")]
    return "Round paper lantern 40 cm with hoops, wire loop and hook, bulb inside", [layer("Paper", "paper", [skin, *ribs]), layer("Steel", "steel", wire), layer("Lamp", "lamp", bulb)], {"mount": "ceiling"}


@piece("salt_lamp")
def salt_lamp():
    # rough pink salt rock 21 cm on a round wooden foot, 25 cm in all
    A, B = "#ffbb9c", "#ffd3bd"
    rock = [lathe("core", [0, 0, 0], [[.062, .030], [.080, .050], [.084, .095], [.076, .150], [.062, .195], [.042, .232], [.018, .250]], A)]
    for i, (x, y, z, d) in enumerate(((.040, .075, .040, .078), (-.048, .110, .022, .070), (.030, .150, -.036, .072), (-.022, .185, .026, .058), (.026, .200, .012, .052), (-.030, .065, -.045, .074), (.052, .112, -.008, .064), (-.004, .232, -.006, .040))):
        rock.append(ball(f"lump{i}", [x, y, z], d, B if i % 2 else A, blend=.003))
    for i, (az, y, dist, tilt) in enumerate(((15, .09, .074, 4), (75, .16, .060, 22), (128, .08, .071, -8), (170, .18, .052, 28), (222, .11, .070, 10), (268, .20, .044, 38), (318, .13, .065, 16), (45, .21, .042, 40), (200, .23, .032, 52), (100, .06, .078, -14), (100, .15, .066, 12), (345, .19, .052, 30), (290, .06, .076, -10))):
        u, v = cs(tilt), sn(tilt)
        rock.append(grp(f"facet{i}", [box("cut", P(dist+.06*u, y+.06*v, 0), [.12, .15, .22], A, rotate=[0, 0, tilt])], rotate=[0, az, 0], mode="sub", blend=.0012))
    rock += [bx("flat", -.12, .12, 0, .032, -.12, .12, A, mode="sub"), cyl("cavity", [0, .055, 0], .030, .07, A, mode="sub", round=.012)]
    foot = [lathe("foot", [0, 0, 0], [[.070, 0], [.082, .006], [.084, .018], [.074, .022], [.076, .033]], "#7a4a2e")]
    return "Salt lamp 25 cm: faceted pink salt rock on a turned wooden foot, bulb inside", [layer("Salt", "rock_salt", [grp("rock", rock)], rough=.35, metal=0), layer("Wood", "lumber", foot), layer("Lamp", "lamp", [ball("bulb", [0, .060, 0], .045, "#fff3cf"), cyl("neck", [0, .034, 0], .012, .024, "#fff3cf")])], {"mount": "surface", "setting": ["home"]}


run(__file__)
