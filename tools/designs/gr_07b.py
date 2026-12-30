"""Sheet 7 rows 3-5: hand tools. Flat ones are drawn in (x, v) and laid on the bench by flat()."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

ST, ST2, DK = "#b9bec4", "#8f959c", "#55595f"          # bright, worn and dark steel
WD, WD2, WD3 = "#c08d55", "#9a6c3e", "#d9b07a"         # handle wood, end grain, pale beech
RED, BLK, BR = "#c4463a", "#3c3d40", "#c9a352"


def flat(n, shapes, H):
    """Drawing plane (x, v, thickness) laid on the bench: v goes to -z, thickness up, its middle at height H."""
    return grp(n, shapes, at=[0, H, 0], rotate=[-90, 0, 0])
def turn(n, prof, c, x=0, v=0, t=0, **k):
    """Lathe along +x; profile [[radius, x], ...]."""
    return lathe(n, [x, v, t], prof, c, rotate=[0, 0, -90], **k)
def cylx(n, x0, x1, r, c, v=0, t=0, **k): return cyl(n, [(x0+x1)/2, v, t], r, x1-x0, c, axis="x", **k)
def cylv(n, v0, v1, r, c, x=0, t=0, **k): return cyl(n, [x, (v0+v1)/2, t], r, v1-v0, c, **k)
def disc(n, x, v, r, th, c, t=0, **k): return cyl(n, [x, v, t], r, th, c, axis="z", **k)
def bar(n, a, b, w, th, c, t=0, ext=None, **k):
    """Flat bar from a to b in the drawing plane, width w, thickness th."""
    du, dv = b[0]-a[0], b[1]-a[1]
    return box(n, P((a[0]+b[0])/2, (a[1]+b[1])/2, t), P(math.hypot(du, dv)+(w*.5 if ext is None else ext), w, th), c, rotate=[0, 0, round(math.degrees(math.atan2(dv, du)), 3)], **k)
def pl(n, pts, th, c, t=0, **k):
    """Convex plate from corner points in either order."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    return poly(n, pts if area > 0 else pts[::-1], t-th/2, t+th/2, c, **k)
def arc(n, x, v, R, w, th, a0, a1, c, **k):
    """Flat ring sector (span up to 180 degrees), middle radius R, width w."""
    half = lambda nm, a: grp(nm, [box("h", [0, 2*R, 0], [4*R, 4*R, th*3], c)], rotate=[0, 0, a], mode="intersect")
    return grp(n, [disc("o", 0, 0, R+w/2, th, c), disc("i", 0, 0, R-w/2, th*3, c, mode="sub"), half("a", a0), half("b", a1-180)], at=[x, v, 0], **k)
def teeth(n, x, v, ang, length, p, th, c):
    """V notches every p along an edge through (x, v) at angle ang: what is left between them are the teeth."""
    m = max(2, int(length/p))
    return grp(n, [grp("row", [box("nick", [0, 0, 0], [p*.72, p*.72, th*3], c, rotate=[0, 0, 45])], repeat=lin(m, 1, 1, p, 0, 0))], at=[x, v, 0], rotate=[0, 0, ang], mode="sub")


@piece("pipe_wrench")
def pipe_wrench():
    # 36 cm (14 inch) Stillson: forged I-beam handle with hang hole, heel jaw, sliding hook jaw on a threaded shank, knurled nut
    T = .024
    body = [pl("handle", [(-.055, -.022), (.150, -.015), (.150, .015), (-.055, .026)], .020, RED, soft=.003),
            pl("web", [(-.035, -.012), (.130, -.008), (.130, .008), (-.035, .014)], .010, RED, t=.0125, mode="sub"),
            pl("web2", [(-.035, -.012), (.130, -.008), (.130, .008), (-.035, .014)], .010, RED, t=-.0125, mode="sub"),
            disc("eye", .160, 0, .023, .020, RED, blend=.008), disc("hole", .162, 0, .011, .1, RED, mode="sub"),
            pl("frame", [(-.103, -.012), (-.050, -.024), (-.030, -.020), (-.040, .044), (-.103, .046)], T, RED, soft=.004, blend=.006),
            pl("window", [(-.089, .006), (-.058, .006), (-.058, .08), (-.089, .08)], .1, RED, mode="sub"),
            cylx("way", -.12, -.02, .0095, RED, v=.028, mode="sub"),
            pl("heelboss", [(-.108, -.044), (-.092, -.046), (-.072, -.012), (-.092, .006), (-.108, .006)], T, RED, soft=.005, blend=.004)]
    heel = [pl("heel", [(-.113, -.048), (-.103, -.048), (-.100, .008), (-.113, .008)], .022, ST2, soft=.002),
            teeth("bite", -.1135, -.020, 90, .048, .009, .022, ST2)]
    hook = [cylx("shank", -.150, -.040, .0092, ST2, v=.028),
            grp("thread", [ring("g", -.0012, .0012, .012, .0078, ST2)], at=[-.070, .028, 0], rotate=[0, 0, -90], mode="sub"),
            grp("threads", [box("g", [0, .0095, 0], [.0024, .005, .03], ST2)], at=[-.066, .028, 0], repeat=lin(8, 1, 1, .006, 0, 0), mode="sub"),
            pl("neck", [(-.162, .018), (-.138, .019), (-.134, .034), (-.150, .043), (-.168, .040)], .018, ST2, soft=.006, blend=.006),
            pl("back", [(-.178, .022), (-.160, .040), (-.152, .032), (-.156, -.018), (-.176, -.020)], .019, ST2, soft=.006, blend=.006),
            pl("nose", [(-.176, -.010), (-.146, -.012), (-.146, -.044), (-.158, -.050), (-.170, -.040)], .020, ST2, soft=.005, blend=.006),
            teeth("bite", -.1455, -.018, 90, .050, .009, .022, ST2)]
    nut = [cylx("nut", -.088, -.059, .021, DK, v=.028, round=.15),
           grp("knurl", [box("k", [0, 0, 0], [.04, .0036, .0036], DK, rotate=[45, 0, 0])], at=[-.0735, .028, 0], repeat=rad(14, .0215, "x"), mode="sub"),
           cylx("bore", -.12, -.02, .0088, DK, v=.028, mode="sub")]
    H = T/2
    return "Pipe wrench 36 cm: red I-beam handle, toothed heel jaw, sliding hook jaw, knurled nut", [
        layer("Iron", "cast_iron", [flat("b", body, H)], finish="painted"), layer("Steel", "steel", [flat("h", heel, H)]),
        layer("Steel_jaw", "steel", [flat("j", hook, H)]), layer("Steel_nut", "steel", [flat("n", nut, H)])], {
        "mount": "surface", "parts": {"jaw": part(["Steel_jaw"], "slide", [-.1, H, -.028], [-1, 0, 0]), "nut": part(["Steel_nut"], "spin", [-.0735, H, -.028], [1, 0, 0])}}


@piece("adjustable_wrench")
def adjustable_wrench():
    # 26 cm: forged handle with a raised rim and ring end, head set at 22 degrees, fixed jaw, sliding jaw on a worm screw
    T = .018; hx, a = -.085, -22
    handle = [pl("shaft", [(-.075, -.019), (.105, -.012), (.105, .012), (-.075, .019)], .014, ST),
              pl("dish", [(-.040, -.009), (.080, -.0055), (.080, .0055), (-.040, .009)], .006, ST, t=.0075, mode="sub", soft=.003),
              pl("dish2", [(-.040, -.009), (.080, -.0055), (.080, .0055), (-.040, .009)], .006, ST, t=-.0075, mode="sub", soft=.003),
              disc("eye", .122, 0, .025, .015, ST, blend=.012), disc("hole", .123, 0, .0125, .1, ST, mode="sub")]
    head = [grp("head", [disc("round", 0, 0, .037, T, ST, round=.15),
                         pl("tip", [(-.050, .010), (-.020, .010), (-.005, .036), (-.036, .034)], T, ST, soft=.004, blend=.005),
                         pl("mouth", [(-.09, -.0215), (.004, -.0215), (.004, .014), (-.09, .014)], .1, ST, mode="sub"),
                         box("window", [.017, -.0125, 0], [.019, .029, .1], ST, mode="sub")], at=[hx, 0, 0], rotate=[0, 0, a])]
    jaw = [grp("jaw", [pl("face", [(-.047, -.014), (-.030, -.0235), (.005, -.022), (.005, -.003), (-.038, -.003)], .016, ST2, soft=.002),
                       pl("rack", [(-.004, -.025), (.010, -.025), (.010, -.010), (-.004, -.010)], .010, ST2)], at=[hx, 0, 0], rotate=[0, 0, a])]
    worm = [grp("worm", [cylv("w", -.0265, .0015, .0100, DK, x=.017),
                         grp("thread", [ring("g", -.0011, .0011, .0125, .0078, DK)], at=[.017, -.0125, 0], repeat=lin(1, 5, 1, 0, .0052, 0), mode="sub")], at=[hx, 0, 0], rotate=[0, 0, a])]
    H = T/2; c, s = cs(a), sn(a)
    return "Adjustable wrench 26 cm: ring handle, angled head, sliding jaw and knurled worm screw", [
        layer("Steel", "steel", [flat("b", handle+head, H)], rough=.35), layer("Steel_jaw", "steel", [flat("j", jaw, H)]), layer("Steel_worm", "steel", [flat("w", worm, H)])], {
        "mount": "surface", "parts": {"jaw": part(["Steel_jaw"], "slide", [hx, H, 0], [-s, 0, -c]), "worm": part(["Steel_worm"], "spin", [hx+.017*c+.0125*s, H, -(.017*s-.0125*c)], [-s, 0, -c])}}


@piece("hacksaw")
def hacksaw():
    # 43 cm: flat steel bow, blade with teeth stretched between two pins by a wing nut, pistol grip
    frame = [bar("top", (-.165, .105), (.105, .105), .016, .012, ST), arc("bend", -.165, .075, .030, .016, .012, 90, 180, ST),
             bar("front", (-.195, .075), (-.195, .006), .016, .012, ST, ext=.006),
             bar("back", (.105, .105), (.125, .085), .018, .014, ST), bar("back2", (.125, .085), (.125, .006), .018, .014, ST),
             box("lug", [-.190, 0, 0], [.028, .020, .014], ST, round=.2), box("lug2", [.120, 0, 0], [.024, .020, .016], ST, round=.2),
             cylx("stud", -.222, -.19, .0055, ST), disc("pin", -.180, 0, .0038, .02, DK), disc("pin2", .110, 0, .0038, .02, DK)]
    nut = [cylx("boss", -.217, -.204, .0085, ST2, round=.2), pl("wing", [(-.218, .004), (-.206, .004), (-.210, .024), (-.224, .022)], .005, ST2, soft=.002),
           pl("wing2", [(-.218, -.004), (-.206, -.004), (-.210, -.024), (-.224, -.022)], .005, ST2, soft=.002)]
    blade = [box("blade", [-.035, -.001, 0], [.30, .015, .005], DK), teeth("t", -.035, -.0085, 0, .27, .0065, .005, DK)]
    grip = [pl("cap", [(.108, .094), (.168, .090), (.176, .118), (.116, .117)], .024, BLK, soft=.008),
            pl("hand", [(.146, .100), (.176, .118), (.208, -.004), (.176, -.016)], .026, BLK, soft=.008, blend=.006),
            pl("lip", [(.176, -.016), (.208, -.004), (.218, -.020), (.180, -.028)], .026, BLK, soft=.006, blend=.006),
            bar("foot", (.120, .006), (.188, .004), .014, .016, BLK, round=.3)]
    return "Hacksaw 43 cm: steel bow, toothed blade on pins, wing nut, pistol grip", [
        layer("Steel", "steel", [flat("f", frame+nut, .018)]), layer("Steel_blade", "steel", [flat("b", blade, .018)], rough=.5),
        layer("Plastic", "plastic", [flat("g", grip, .018)])], {"mount": "surface"}


@piece("hand_saw_japanese")
def hand_saw_japanese():
    # 62 cm ryoba: long straight oval grip wound with rattan, ferrule, narrow neck, flaring blade toothed on both edges
    handle = [grp("h", [turn("g", [[.0145, -.300], [.0160, -.292], [.0150, -.200], [.0145, -.040]], WD3),
                        grp("wrap", [ring("g", -.0017, .0017, .03, .0142, WD3)], at=[-.180, 0, 0], rotate=[0, 0, -90], mode="sub"),
                        grp("wraps", [box("g", [0, 0, 0], [.0032, .05, .05], WD3), turn("k", [[.0136, -.003], [.0136, .003]], WD3, mode="sub")], at=[-.180, 0, 0], repeat=lin(15, 1, 1, .012, 0, 0), mode="sub")])]
    metal = [turn("ferrule", [[.0165, -.048], [.0165, -.022]], ST2), pl("neck", [(-.03, -.008), (.035, -.009), (.035, .012), (-.03, .008)], .008, ST2),
             pl("shoulder", [(.015, -.009), (.048, -.026), (.048, .030), (.015, .012)], .006, ST)]
    blade = [pl("blade", [(.045, -.028), (.315, -.049), (.300, .055), (.045, .032)], .006, ST),
             teeth("top", .180, .0445, math.degrees(math.atan2(.023, .255)), .255, .0105, .006, ST),
             teeth("low", .180, -.0385, math.degrees(math.atan2(-.021, .27)), .27, .0075, .006, ST)]
    return "Japanese pull saw 62 cm: wrapped straight grip, flaring blade with fine and coarse teeth", [
        layer("Bamboo", "bamboo", [flat("h", handle, .0165)]), layer("Steel", "steel", [flat("m", metal+blade, .0165)], rough=.35)], {"mount": "surface"}


@piece("coping_saw")
def coping_saw():
    # 34 cm: deep bow of round steel, fine blade held between two pins, turned beech handle
    wood = [turn("handle", [[.009, -.175], [.0165, -.168], [.019, -.150], [.0135, -.110], [.0145, -.085], [.0135, -.068]], WD)]
    metal = [turn("ferrule", [[.0122, -.072], [.0122, -.050]], ST2), cylx("spindle", -.055, -.030, .0065, ST2),
             bent("bow", [(-.036, 0, 0), (-.036, .115, 0), (.150, .115, 0), (.150, 0, 0)], .0062, ST, f=.045, seg=6),
             cylx("tip", .142, .166, .0062, ST2), turn("knob", [[.008, .162], [.009, .172], [.005, .176]], ST2),
             disc("pin", -.032, 0, .0035, .024, DK), disc("pin2", .146, 0, .0035, .024, DK)]
    blade = [box("blade", [.057, 0, 0], [.182, .0085, .0045], DK), teeth("t", .057, -.0048, 0, .16, .006, .0045, DK)]
    return "Coping saw 35 cm: round steel bow, toothed blade between pins, turned handle", [
        layer("Wood", "lumber", [flat("w", wood, .019)]), layer("Steel", "steel", [flat("m", metal, .019)]), layer("Steel_blade", "steel", [flat("b", blade, .019)])], {"mount": "surface"}


@piece("mallet")
def mallet():
    # 34 cm joiner's mallet: tapered beech head, handle right through it and wedged at the top
    head = [pl("head", [(-.175, -.080), (-.085, -.062), (-.085, .062), (-.175, .080)], .088, WD3, soft=.008),
            box("socket", [-.180, 0, 0], [.012, .046, .030], WD3, mode="sub")]
    handle = [turn("h", [[.0145, -.174], [.0165, -.110], [.0145, -.040], [.0148, .020], [.0165, .080], [.0195, .140], [.0205, .158], [.012, .168]], WD),
              box("tenon", [-.173, 0, 0], [.012, .046, .030], WD),
              box("slot", [-.178, 0, 0], [.016, .006, .05], WD, mode="sub")]
    wedge = [pl("wedge", [(-.1795, -.0033), (-.150, -.0012), (-.150, .0012), (-.1795, .0033)], .030, "#6e4a28")]
    def back(n, shapes): return grp(n, [flat("f", shapes, .044)], rotate=[0, 180, 0])
    return "Joiner's mallet 34 cm: tapered head, through handle, wedge", [
        layer("Wood", "oak", [back("h", head)]), layer("Wood_handle", "lumber", [back("s", handle)]), layer("Wood_wedge", "oak", [back("w", wedge)])], {"mount": "surface"}


@piece("rubber_mallet")
def rubber_mallet():
    # 34 cm: black barrel head with crowned faces, pale shaft, ribbed black grip
    head = [cyl("head", [-.125, 0, 0], .046, .126, BLK, round=.22),
            grp("line", [ring("g", -.0022, .0022, .06, .0445, BLK)], at=[-.125, 0, 0], mode="sub"),
            turn("boss", [[.022, -.090], [.019, -.072]], BLK, blend=.006)]
    shaft = [turn("shaft", [[.0145, -.130], [.0145, .060]], "#d9d4c4")]
    grip = [turn("grip", [[.0165, .045], [.0205, .053], [.0180, .070], [.0195, .150], [.0215, .162], [.017, .170]], BLK),
            grp("ribs", [ring("g", -.0022, .0022, .03, .0176, BLK)], at=[.105, 0, 0], rotate=[0, 0, -90], mode="sub"),
            grp("ribs2", [box("g", [0, 0, 0], [.005, .06, .06], BLK), turn("k", [[.0168, -.004], [.0168, .004]], BLK, mode="sub")], at=[.108, 0, 0], repeat=lin(6, 1, 1, .013, 0, 0), mode="sub")]
    return "Rubber mallet 34 cm: black crowned head, pale shaft, ribbed grip", [
        layer("Rubber", "rubber", [flat("h", head+grip, .047)]), layer("Wood", "lumber", [flat("s", shaft, .047)])], {"mount": "surface"}


@piece("pickaxe")
def pickaxe():
    # stands on its head, handle up: 90 cm ash handle swelling into the eye, forged head 62 cm, one point, one chisel end
    D = "#77736e"
    head = [fine("tips", [spl("pick", [[-.015, .040, 0, .027], [-.14, .048, 0, .019], [-.24, .082, 0, .013], [-.325, .150, 0, .0042]], D),
            spl("adze", [[.015, .040, 0, .027], [.13, .047, 0, .018], [.22, .074, 0, .015]], D)], 10),
            pl("chisel", [(.195, .052), (.232, .070), (.295, .132), (.283, .142), (.200, .086)], .044, D, soft=.002),
            cyl("eye", [0, .052, 0], .034, .092, D, round=.2, blend=.012),
            box("socket", [0, .006, 0], [.026, .03, .02], D, mode="sub")]
    handle = [lathe("handle", [0, 0, 0], [[.022, .012], [.026, .075], [.022, .16], [.017, .40], [.016, .72], [.019, .84], [.022, .885], [.018, .90]], WD)]
    wedge = [box("wedge", [0, .012, 0], [.006, .01, .03], DK)]
    return "Pickaxe 90 cm: curved forged head with point and chisel end, wooden handle", [
        layer("Iron", "iron", head), layer("Wood", "lumber", handle), layer("Steel", "steel", wedge)], {}


@piece("hoe")
def hoe():
    # lies on its back, blade up: 1.45 m, ash shaft, socket ferrule, swan neck, broad blade with a ground edge
    wood = [turn("shaft", [[.0165, -.52], [.0175, .60], [.020, .70], [.017, .72]], WD3, v=.021)]
    metal = [lathe("socket", [-.53, .021, 0], [[.012, -.065], [.021, .035], [.021, .06]], DK, rotate=[0, 0, -90]),
             fine("neck", [spl("n", [[-.57, .021, 0, .013], [-.66, .026, 0, .0115], [-.695, .075, 0, .011], [-.6655, .124, 0, .0048]], DK)], 10),
             grp("blade", [pl("plate", [(-.105, -.040), (.105, -.040), (.085, .062), (-.085, .062)], .014, "#6f757c", soft=.006)], at=[-.668, .172, 0], rotate=[180, 90, 0])]
    edge = [grp("edge", [pl("e", [(-.105, -.040), (.105, -.040), (.099, -.066), (-.099, -.066)], .010, ST, soft=.002),
                         box("bevel", [0, -.066, .0085], [.3, .03, .012], ST, mode="sub", rotate=[-18, 0, 0])], at=[-.668, .172, 0], rotate=[180, 90, 0])]
    return "Hoe 1.45 m: long shaft, swan neck, broad blade", [layer("Wood", "lumber", wood), layer("Iron", "iron", metal), layer("Steel", "steel", edge)], {}


@piece("garden_fork")
def garden_fork():
    # 1.05 m digging fork lying on the ground: four square tines, strapped socket, ash shaft, D grip
    Y = .022
    tines = [fine(f"tine{i}", [spl("t", [[x0, Y, z*.985 if x0 < -.25 else z, r0], [-.34, Y, z, .0092], [-.45, Y, z, .0080], [-.530, Y+.022, z, .0040]], DK)], 10)
             for i, (z, x0, r0) in enumerate(((-.084, -.264, .0118), (-.028, -.208, .0105), (.028, -.208, .0105), (.084, -.264, .0118)))]
    iron = tines + [bent("yoke", [(-.265, Y, -.082), (-.215, Y, -.05), (-.20, Y, 0), (-.215, Y, .05), (-.265, Y, .082)], .012, DK, f=.03),
                    turn("socket", [[.012, -.21], [.015, -.14], [.0205, -.06], [.0205, -.035]], DK, v=Y)]
    wood = [turn("shaft", [[.017, -.05], [.018, .36], [.020, .40]], WD, v=Y)]
    strap = [spl("armL", [[.385, Y, 0, .017], [.43, Y, -.022, .0135], [.50, Y, -.060, .0125]], "#8d5f3b"),
             spl("armR", [[.385, Y, 0, .017], [.43, Y, .022, .0135], [.50, Y, .060, .0125]], "#8d5f3b")]
    grip = [cyl("grip", [.507, Y, 0], .0185, .145, WD, axis="z", round=.25)]
    return "Garden fork 1.05 m: four tines, wooden shaft, D-handle", [layer("Iron", "iron", iron+strap, finish="painted"), layer("Wood", "lumber", wood+grip)], {}


def shear_half(s, c_blade):
    """One half of the hedge shears: blade to -x on side s (+1 is up in the drawing), tang and handle to +x on the other side."""
    t = .0036*s
    blade = grp("blade", [pl("b", [(.022, -.004*s), (-.285, -.001*s), (-.270, .010*s), (-.035, .036*s), (.022, .020*s)], .0072, c_blade, t=t, soft=.002),
                          box("bevel", [-.16, 0, t+.0062*1], [.27, .022, .007], c_blade, mode="sub", rotate=[30*s, 0, 0])])
    return [grp("half", [blade, disc("hub", 0, .004*s, .021, .0072, c_blade, t=t),
                         bar("shank", (0, 0), (.095, -.030*s), .024, .0072, DK, t=t),
                         bar("tang", (.085, -.027*s), (.140, -.040*s), .015, .010, DK, t=t*.5)], rotate=[0, 0, -11*s])]


@piece("hedge_clippers")
def hedge_clippers():
    # 58 cm: two long ground blades crossed on a pivot bolt, bent shanks, ferrules, turned wooden grips; lies open
    def grip(s):
        a = (.130, -.038*s); b = (.285, -.071*s); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); L = math.dist(a, b)
        g = lambda n, prof, c: grp(n, [turn("t", prof, c)], at=[a[0], a[1], 0], rotate=[0, 0, ang])
        return [grp("g", [g("handle", [[.0135, .02], [.0150, .06], [.0195, .140], [.0190, L-.008], [.013, L]], WD)], rotate=[0, 0, -11*s])], \
               [grp("f", [g("ferrule", [[.0155, -.004], [.0155, .030]], ST)], rotate=[0, 0, -11*s])]
    A, B = shear_half(1, ST), shear_half(-1, ST2)
    wa, fa = grip(1); wb, fb = grip(-1); H = .0195
    pivot = [disc("head", 0, 0, .012, .006, DK, t=.009, round=.3), disc("shaft", 0, 0, .006, .02, DK), disc("nut", 0, 0, .009, .006, DK, t=-.009)]
    return "Hedge shears 58 cm: crossed blades on a bolt, two wooden grips", [
        layer("Steel", "steel", [flat("a", A+fa+pivot, H)]), layer("Wood", "lumber", [flat("w", wa, H)]),
        layer("Steel_half", "steel", [flat("b", B+fb, H)]), layer("Wood_half", "lumber", [flat("wb", wb, H)])], {
        "mount": "surface", "parts": {"half": part(["Steel_half", "Wood_half"], "hinge", [0, H, 0], [0, 1, 0])}}


@piece("pruning_shears")
def pruning_shears():
    # 21 cm bypass secateurs: curved cutting blade, hooked counter blade, pivot nut, coil spring, red grips, wire latch
    Z = .0085
    # half A: cutting blade up-left, its handle lower
    a = [pl("blade", [(.000, .014), (-.042, .037), (-.031, .007), (.000, -.012)], .006, ST, t=.0028, soft=.002),
         pl("tip", [(-.042, .037), (-.064, .056), (-.076, .059), (-.060, .037), (-.031, .007)], .006, ST, t=.0028, soft=.001, blend=.002),
         box("grind", [-.054, .0315, .0064], [.085, .010, .005], "#eef1f4", mode="sub", rotate=[30, 0, -49]),
         disc("hub", 0, 0, .0165, .006, ST, t=.0028), pl("tang", [(.000, -.014), (.045, -.036), (.052, -.022), (.012, .006)], .006, ST, t=.0028, soft=.002)]
    ga = [fine("gripA", [spl("g", [[.040, -.030, 0, .0085], [.075, -.050, 0, .0095], [.110, -.049, 0, .0088], [.142, -.040, 0, .0075]], RED)], 10)]
    b = [horn("hook", [-.042, .026, -.0028], .050, .004, .017, 228, 332, .006, ST2),
         pl("root", [(-.012, -.012), (.008, -.014), (.014, .008), (.000, .016)], .006, ST2, t=-.0028, soft=.003),
         disc("hub", 0, 0, .0165, .006, ST2, t=-.0028), pl("tang", [(.000, .014), (.045, .034), (.052, .018), (.010, -.008)], .006, ST2, t=-.0028, soft=.002)]
    gb = [fine("gripB", [spl("g", [[.040, .027, 0, .0085], [.078, .033, 0, .0095], [.112, .024, 0, .0088], [.145, .016, 0, .0075]], RED)], 10)]
    pivot = [disc("washer", 0, 0, .0095, .004, DK, t=.007, round=.2), disc("nut", 0, 0, .005, .005, ST, t=.010, round=.3), disc("pin", 0, 0, .004, .014, DK)]
    spring = [grp("coil", [ring("turn", -.0014, .0014, .0085, .0045, DK)], at=[.052, -.0055, 0], repeat=lin(1, 9, 1, 0, .0044, 0)),
              cylv("core", -.030, .020, .0032, DK, x=.052)]
    latch = [bent("latch", [(.140, -.040, 0), (.162, -.030, 0), (.164, .006, 0), (.143, .016, 0)], .0022, DK, f=.008)]
    k, H = .73, (Z+.001)*.73
    def small(n, shapes): return up([flat(n, shapes, Z+.001)], k)
    return "Pruning shears 21 cm: curved bypass blades, coil spring, red grips, latch loop", [
        layer("Steel", "steel", small("a", a+pivot+spring+latch)), layer("Plastic", "plastic", small("g", ga)),
        layer("Steel_half", "steel", small("b", b)), layer("Plastic_half", "plastic", small("gb", gb))], {
        "mount": "surface", "parts": {"half": part(["Steel_half", "Plastic_half"], "hinge", [0, H, 0], [0, 1, 0])}}


@piece("watering_can_metal")
def watering_can_metal():
    # galvanised 8 litre can: 23 cm drum 27 cm high, rolled rims, half-covered top, long spout with a holed rose, bail over the top and grip behind
    G, G2 = "#a9b1b5", "#8d969b"
    R = .115
    drum = [shell("drum", [[R, 0], [R, .270]], .006, G, floor=.010),
            torus("foot", [0, .009, 0], R, .006, G2), torus("band", [0, .175, 0], R, .0045, G2), torus("rim", [0, .270, 0], R-.002, .0065, G2),
            grp("lid", [cyl("cover", [0, .267, 0], R-.003, .007, G), box("keep", [-.075, .267, 0], [.12, .05, .3], G, mode="intersect")])]
    spout = [grp("pipe", [spl("spout", [[-.095, .045, 0, .030], [-.165, .105, 0, .0215], [-.245, .200, 0, .0150], [-.300, .262, 0, .0135]], G),
                          cyl("trim", [0, .14, 0], R-.003, .30, G, mode="sub")]),
             rod("stay", [-.108, .215, 0], [-.232, .186, 0], .0055, G2)]
    d = 45
    rose = [grp("rose", [lathe("cup", [0, 0, 0], [[.013, -.006], [.048, .032], [.048, .040]], G), cyl("face", [0, .043, 0], .044, .007, G2),
                         cyl("hole", [0, .046, 0], .0045, .012, BLK, mode="sub"),
                         grp("holes", [cyl("h", [0, .046, 0], .0042, .012, BLK)], repeat=rad(6, .017), mode="sub"),
                         grp("holes2", [cyl("h", [0, .046, 0], .0042, .012, BLK)], repeat=rad(12, .033), mode="sub")], at=[-.297, .258, 0], rotate=[0, 0, d])]
    bail = [bent("bail", [(-.030, .266, 0), (-.030, .385, 0), (.085, .392, 0), (.113, .268, 0)], .0085, G2, f=.065, seg=6),
            bent("grip", [(.108, .235, 0), (.185, .262, 0), (.190, .150, 0), (.110, .050, 0)], .0085, G2, f=.06, seg=6)]
    return "Galvanised watering can: drum with rims, spout with rose, top bail and back handle", [
        layer("Steel", "steel", drum+spout+rose+bail, rough=.5, finish="plated")], {"sockets": {"drink": {"for": "water", "at": [0, .20, 0], "size": .21}}}


@piece("chisel")
def chisel():
    # 29 cm bevel-edge chisel: flat blade with ground bevels, round neck and bolster, turned beech handle with steel hoop
    T = .019
    blade = [grp("b", [box("blade", [-.082, 0, 0], [.135, .033, .0085], ST),
                       box("side", [-.082, .0165, .0056], [.2, .009, .006], ST, mode="sub", rotate=[-35, 0, 0]),
                       box("side2", [-.082, -.0165, .0056], [.2, .009, .006], ST, mode="sub", rotate=[35, 0, 0]),
                       box("grind", [-.146, 0, .0062], [.032, .05, .008], ST, mode="sub", rotate=[0, -24, 0])]),
             turn("neck", [[.0095, -.020], [.0062, -.006], [.0062, .006], [.0125, .014], [.0140, .022]], ST2, blend=.004),
             pl("shoulder", [(-.026, -.009), (-.008, -.005), (-.008, .005), (-.026, .009)], .0085, ST2, blend=.004)]
    wood = [turn("handle", [[.0135, .024], [.0150, .032], [.0145, .050], [.0185, .100], [.0188, .125], [.0160, .137], [.0150, .150], [.0120, .156]], WD)]
    hoop = [turn("ferrule", [[.0150, .020], [.0150, .034]], ST), turn("hoop", [[.0175, .132], [.0175, .146]], ST)]
    return "Bench chisel 30 cm: bevelled blade, bolster, turned handle with hoop", [
        layer("Steel", "steel", [flat("s", blade+hoop, T)], rough=.3), layer("Wood", "lumber", [flat("w", wood, T)])], {"mount": "surface"}


@piece("wood_plane")
def wood_plane():
    # No. 4 bench plane 25 cm: cast sole with rounded cheeks and mouth, frog, iron at 45 degrees, lever cap, adjuster, knob and tote
    I, I2 = "#76797e", "#4d5055"
    W = .070
    body = [box("sole", [0, .003, 0], [.186, .006, W], I), cyl("toe", [-.090, .003, 0], W/2, .006, I), cyl("heel", [.090, .003, 0], W/2, .006, I),
            grp("cheek", [pl("c", [(-.085, .012), (.075, .012), (.030, .052), (-.050, .052)], .007, I, soft=.006)], at=[0, 0, W/2-.0035]),
            grp("cheek2", [pl("c", [(-.085, .012), (.075, .012), (.030, .052), (-.050, .052)], .007, I, soft=.006)], at=[0, 0, -W/2+.0035]),
            box("mouth", [-.018, .008, 0], [.012, .05, .056], I, mode="sub"),
            pl("frog", [(-.014, .014), (.045, .014), (.040, .040), (.012, .040)], .052, I2, soft=.002)]
    iron = [bar("iron", (-.017, .016), (.073, .112), .006, .052, ST, ext=0), disc("top", .062, .100, .001, .001, ST)][:1]
    cap = [bar("chipbreaker", (-.018, .020), (.053, .096), .005, .050, ST2, ext=0),
           bar("cap", (-.012, .033), (.044, .093), .008, .044, BR, ext=0), bar("lever", (.020, .072), (.046, .100), .007, .022, BR, ext=.006),
           disc("boss", .012, .060, .007, .030, BR)]
    adj = [cyl("wheel", [.062, .048, 0], .016, .010, BR, axis="x", round=.2), rod("stud", [.035, .030, 0], [.062, .048, 0], .005, I2)]
    tote = [fine("tote", [spl("t", [[.092, .028, 0, .015], [.113, .050, 0, .0135], [.112, .085, 0, .0125], [.095, .112, 0, .010]], "#8a4a32")], 10),
            box("foot", [.092, .019, 0], [.056, .012, .026], "#8a4a32", round=.4, blend=.012),
            box("horn", [.087, .112, 0], [.022, .014, .018], "#8a4a32", round=.8, blend=.01)]
    knob = [lathe("knob", [-.088, .015, 0], [[.014, 0], [.017, .006], [.011, .018], [.012, .030], [.021, .044], [.020, .056], [.010, .064]], "#8a4a32")]
    def low(n, shapes): return grp(n, shapes, at=[0, -.010, 0])
    return "Bench plane 25 cm: cast sole and cheeks, iron with cap, brass lever cap and adjuster, knob and tote", [
        layer("Iron", "cast_iron", body[:4]+[low("f", body[4:])]), layer("Steel", "steel", [low("i", iron+cap[:1])]), layer("Brass", "brass", [low("b", cap[1:]+adj)]), layer("Wood", "lumber", [low("w", knob+tote)], finish="varnished")], {"mount": "surface"}


@piece("file_tool")
def file_tool():
    # 34 cm flat file with handle: tapering toothed blade of lens section, tang, brass ferrule, pear handle with hang hole
    T = .018
    def cuts(n, ang, t): return grp(n, [grp("row", [box("c", [0, 0, 0], [.0022, .07, .0030], DK, rotate=[0, 0, ang])], repeat=lin(22, 1, 1, .0075, 0, 0))], at=[-.075, 0, t], mode="sub")
    blade = [pl("blade", [(.010, -.0145), (-.140, -.0125), (-.170, -.0095), (-.170, .0095), (-.140, .0125), (.010, .0145)], .0095, DK, soft=.002),
             cuts("up", 32, .0049), cuts("down", 32, -.0049),
             pl("tang", [(.008, -.010), (.036, -.0045), (.036, .0045), (.008, .010)], .007, ST2)]
    brass = [turn("ferrule", [[.0122, .030], [.0128, .054]], ST)]
    wood = [turn("handle", [[.0118, .052], [.0128, .062], [.0118, .076], [.0180, .122], [.0182, .145], [.012, .166]], WD), disc("hole", .148, 0, .0055, .06, WD, mode="sub")]
    return "Flat file 34 cm: cut blade, tang, ferrule, wooden handle with hole", [
        layer("Steel", "steel", [flat("s", blade+brass, T)], rough=.55), layer("Wood", "lumber", [flat("w", wood, T)])], {"mount": "surface"}


@piece("clamp")
def clamp():
    # 23 cm G-clamp lying flat: cast C frame of T section, anvil, threaded screw with swivel pad and sliding tommy bar
    B = "#4a5f80"
    def C(w, th): return [bar("top", (-.040, .060), (.030, .060), w, th, B, ext=0), arc("bend", .030, .025, .035, w, th, 0, 90, B),
                         bar("spine", (.065, .025), (.065, -.025), w, th, B, ext=0), arc("bend2", .030, -.025, .035, w, th, -90, 0, B),
                         bar("low", (.030, -.060), (-.040, -.060), w, th, B, ext=0)]
    frame = [grp("web", C(.022, .010)), grp("flange", C(.009, .026)),
             disc("anvilboss", -.040, .056, .0125, .026, B, round=.25), cylv("anvil", .036, .054, .010, B, x=-.040, round=.15),
             cylv("boss", -.076, -.046, .0145, B, x=-.040, round=.2), cylv("bore", -.1, -.02, .0072, B, x=-.040, mode="sub")]
    screw = [cylv("screw", -.135, .012, .0080, ST2, x=-.040),
             grp("thread", [ring("g", -.0013, .0013, .012, .0060, ST2)], at=[-.040, -.060, 0], repeat=lin(1, 20, 1, 0, .0062, 0), mode="sub"),
             ball("swivel", [-.040, .012, 0], .017, ST2), cylv("pad", .015, .024, .0125, ST2, x=-.040, round=.2),
             cylv("head", -.146, -.128, .0110, ST, x=-.040, round=.3),
             cylx("tommy", -.098, .012, .0048, ST, v=-.137), ball("knob", [-.098, -.137, 0], .015, ST), ball("knob2", [.012, -.137, 0], .015, ST)]
    H = .014
    return "G-clamp 21 cm: cast C frame, threaded screw, swivel pad, tommy bar", [
        layer("Iron", "cast_iron", [flat("f", frame, H)], finish="painted"), layer("Steel_screw", "steel", [flat("s", screw, H)])], {
        "mount": "surface", "parts": {"screw": part(["Steel_screw"], "slide", [-.040, H, .06], [0, 0, -1])}}


@piece("vise")
def vise():
    # engineer's bench vise on a swivel base, jaws 12 cm wide opened 5 cm: fixed jaw with anvil, sliding jaw, lead screw, tommy bar
    B, B2 = "#62728c", "#515e75"
    base = [cyl("disc", [.055, .011, 0], .075, .022, B2, round=.15), cyl("swivel", [.055, .030, 0], .060, .020, B, round=.1),
            grp("lug", [box("l", [.055, .008, .078], [.042, .016, .040], B2, round=.3), cyl("h", [.055, .01, .082], .008, .05, B2, mode="sub")], mirror="z"),
            rod("lock", [.055, .030, .05], [.075, .030, .092], .0055, ST2), ball("lockknob", [.075, .030, .092], .016, ST2)]
    fixed = [box("body", [.052, .072, 0], [.078, .072, .074], B, round=.12, blend=.008),
             pl("throat", [(.013, .09), (.062, .09), (.048, .150), (.013, .150)], .110, B, soft=.006, blend=.008),
             box("anvil", [.085, .106, 0], [.050, .016, .060], B, round=.15, blend=.006),
             box("way", [.02, .082, 0], [.20, .030, .032], B, mode="sub")]
    move = [pl("jawbody", [(-.078, .030), (-.040, .030), (-.040, .150), (-.066, .150)], .110, B, soft=.006),
            box("nose", [-.066, .052, 0], [.030, .048, .060], B, round=.2, blend=.008),
            box("slide", [.020, .082, 0], [.170, .028, .030], B2),
            cyl("boss", [-.084, .050, 0], .022, .022, B, axis="x", round=.2, blend=.004)]
    screw = [cyl("screw", [-.014, .050, 0], .0095, .070, ST2, axis="x"),
             grp("thread", [ring("g", -.0016, .0016, .015, .0070, ST2)], at=[-.038, .050, 0], rotate=[0, 0, -90], mode="sub"),
             grp("threads", [box("c", [0, 0, 0], [.0032, .03, .03], ST2), cyl("k", [0, 0, 0], .0070, .006, ST2, axis="x", mode="sub")], at=[-.013, .050, 0], repeat=lin(7, 1, 1, .007, 0, 0), mode="sub")]
    hy, ha = .050, 62
    handle = [cyl("hub", [-.100, hy, 0], .016, .018, ST, axis="x", round=.25), cyl("tommy", [-.103, hy, 0], .0062, .150, ST, rotate=[ha, 0, 0]),
              ball("k", [-.103, hy+.075*cs(ha), .075*sn(ha)], .019, ST), ball("k2", [-.103, hy-.075*cs(ha), -.075*sn(ha)], .019, ST)]
    def plate(n, x, face):
        return grp(n, [box("p", [x, .137, 0], [.014, .028, .118], DK), grp("serr", [box("c", [x+face*.007, 0, 0], [.004, .0024, .13], DK)], at=[0, .137, 0], repeat=lin(1, 4, 1, 0, .0062, 0), mode="sub")])
    def front(n, shapes): return [grp(n, shapes, rotate=[0, 90, 0])]
    return "Bench vise: swivel base, fixed jaw with anvil, sliding jaw, lead screw and tommy bar", [
        layer("Iron", "cast_iron", front("a", base+fixed), finish="painted"), layer("Steel", "steel", front("b", [plate("plate", .010, -1)])),
        layer("Iron_jaw", "cast_iron", front("c", move), finish="painted"), layer("Steel_jaw", "steel", front("d", [plate("plate", -.040, 1), grp("lead", screw), *handle]))], {
        "mount": "surface", "parts": {"jaw": part(["Iron_jaw", "Steel_jaw"], "slide", [0, .07, .04], [0, 0, 1])}}


@piece("level")
def level():
    # 60 cm box-section spirit level standing on its sole: recessed web, centre vial under a top window, two end vials, end caps
    Y, L = "#e8b62c", "#a8d94a"
    body = [box("beam", [0, .031, 0], [.590, .058, .026], Y, round=.05),
            box("window", [0, .055, 0], [.074, .034, .05], Y, mode="sub", round=.2),
            cyl("port", [.175, .031, 0], .019, .05, Y, axis="z", mode="sub"), cyl("port2", [-.175, .031, 0], .019, .05, Y, axis="z", mode="sub"), cyl("hang", [-.255, .031, 0], .009, .05, Y, axis="z", mode="sub"),
            box("web", [.087, .030, .0145], [.070, .022, .011], Y, mode="sub", round=.4, mirror="x"), box("web_b", [.087, .030, -.0145], [.070, .022, .011], Y, mode="sub", round=.4, mirror="x")]
    black = [box("cap", [-.296, .031, 0], [.014, .062, .029], BLK, round=.15), box("cap2", [.296, .031, 0], [.014, .062, .029], BLK, round=.15),
             torus("rim", [.175, .031, .0125], .020, .003, BLK, axis="z"), torus("rim2", [.175, .031, -.0125], .020, .003, BLK, axis="z"),
             torus("rim3", [-.175, .031, .0125], .020, .003, BLK, axis="z"), torus("rim4", [-.175, .031, -.0125], .020, .003, BLK, axis="z"),
             box("seat", [0, .0395, 0], [.074, .005, .022], BLK)]
    sole = [box("sole", [0, .0025, 0], [.580, .005, .022], ST2)]
    vials = [cyl("vial", [0, .050, 0], .009, .076, L, axis="x"), cyl("vial2", [.175, .031, 0], .0085, .040, L), cyl("vial3", [-.175, .031, 0], .0085, .040, L, axis="x"), ball("bubble", [0, .057, 0], [.02, .006, .012], "#eef8d0"),
             torus("mark", [-.014, .050, 0], .0092, .0012, BLK, axis="x"), torus("mark2", [.014, .050, 0], .0092, .0012, BLK, axis="x")]
    holders = [box("hold", [.175, .050, 0], [.020, .006, .020], BLK), box("hold2", [.175, .012, 0], [.020, .006, .020], BLK),
               box("hold3", [-.175 - .019, .031, 0], [.006, .020, .020], BLK), box("hold4", [-.175 + .019, .031, 0], [.006, .020, .020], BLK)]
    return "Spirit level 60 cm: yellow box beam, three vials, black end caps", [
        layer("Aluminium", "aluminium", body, finish="painted"), layer("Plastic", "plastic", black+holders), layer("Steel", "steel", sole), layer("Plastic_vial", "plastic", vials, rough=.1)], {"mount": "surface"}


@piece("carpenter_square")
def carpenter_square():
    # try square 30 x 20 cm lying flat: thick stock with a brass-free steel face and three rivets, thin blade with scale ticks
    stock = [box("stock", [-.130, -.075, 0], [.040, .200, .020], ST2, round=.04),
             box("recess", [-.130, -.095, .011], [.018, .135, .006], ST2, mode="sub"), box("slot", [-.130, .012, 0], [.05, .030, .0052], ST2, mode="sub")]
    blade = [box("blade", [.010, .012, 0], [.300, .030, .005], ST),
             grp("ticks", [box("t", [0, .0245, .0026], [.0016, .008, .002], DK)], at=[.025, 0, 0], repeat=lin(25, 1, 1, .010, 0, 0), mode="sub"),
             grp("ticks5", [box("t", [0, .022, .0026], [.0022, .014, .002], DK)], at=[.030, 0, 0], repeat=lin(5, 1, 1, .050, 0, 0), mode="sub"),
             disc("hang", .146, .012, .0055, .05, ST, mode="sub")]
    rivets = [disc("r", -.142, .012, .0045, .022, DK), disc("r2", -.130, .012, .0045, .022, DK), disc("r3", -.118, .012, .0045, .022, DK)]
    return "Try square 30 cm: thick stock, thin ruled blade, rivets", [layer("Steel", "steel", [flat("a", stock, .010)], rough=.45), layer("Stainless", "stainless_steel", [flat("b", blade, .010)]), layer("Iron", "iron", [flat("r", rivets, .010)])], {"mount": "surface"}


@piece("plumb_bob")
def plumb_bob():
    # brass bob 13 cm on a short twisted cord, hardened steel point, knurled screw cap
    tip = [lathe("point", [0, 0, 0], [[.0012, 0], [.0105, .030]], DK)]
    bob = [lathe("body", [0, 0, 0], [[.0110, .029], [.0300, .068], [.0335, .083], [.0320, .095], [.0220, .108], [.0100, .115]], BR),
           lathe("neck", [0, 0, 0], [[.0085, .112], [.0085, .124]], BR), cyl("cap", [0, .130, 0], .0135, .014, BR, round=.2),
           grp("knurl", [box("k", [0, .130, 0], [.0022, .010, .0022], BR, rotate=[0, 45, 0])], repeat=rad(18, .0137), mode="sub"),
           lathe("eye", [0, 0, 0], [[.008, .136], [.0042, .148]], BR)]
    C = "#d9cba6"
    cord = [rod("cord", [0, .145, 0], [0, .215, 0], .0028, C), torus("knot", [0, .153, 0], .0032, .0026, C), ball("knot2", [0, .214, 0], .009, C)]
    return "Brass plumb bob 13 cm with steel point and cord", [layer("Brass", "brass", bob, rough=.28), layer("Steel", "steel", tip), layer("Rope", "rope", cord)], {"mount": "held"}


@piece("utility_knife")
def utility_knife():
    # 19 cm snap-off knife lying flat: red body with a blade channel, yellow end cap, black thumb slider, scored blade with angled tip
    H = .010
    body = [pl("body", [(-.055, -.018), (.060, -.021), (.072, -.017), (.072, .018), (-.055, .018)], .018, RED, soft=.005),
            box("channel", [-.005, .004, .007], [.13, .020, .010], RED, mode="sub"), box("way", [-.01, .003, 0], [.15, .020, .0042], RED, mode="sub")]
    rail = [box("rail", [-.005, .004, .0005], [.118, .0185, .004], ST2)]
    cap = [pl("cap", [(.068, -.0185), (.094, -.013), (.096, .008), (.085, .019), (.068, .019)], .0195, "#e8b62c", soft=.004), disc("hole", .083, .001, .006, .05, "#e8b62c", mode="sub")]
    slider = [box("thumb", [.026, .004, .0075], [.030, .016, .0075], BLK, round=.2),
              grp("ribs", [box("r", [0, .004, .0115], [.0025, .02, .003], BLK)], at=[.026, 0, 0], repeat=lin(4, 1, 1, .007, 0, 0), mode="sub")]
    blade = [pl("blade", [(-.096, -.0055), (-.080, .0135), (.000, .0135), (.000, -.0055)], .0042, "#d3d7dc"),
             box("edge", [-.050, -.0058, .0026], [.12, .006, .003], "#eef1f4", mode="sub", rotate=[36, 0, 0]),
             grp("snaps", [box("s", [0, .004, .0017], [.0012, .030, .0018], DK, rotate=[0, 0, -32])], at=[-.070, 0, 0], repeat=lin(3, 1, 1, .0135, 0, 0), mode="sub")]
    nose = [pl("nose", [(-.068, -.009), (-.052, -.019), (-.052, .019), (-.068, .016)], .0178, ST, soft=.002), box("slit", [-.057, .004, 0], [.02, .021, .0042], ST, mode="sub")]
    return "Snap-off knife 19 cm: red body, yellow cap, thumb slider, scored blade", [
        layer("Plastic", "plastic", [flat("b", body+[], H)]), layer("Plastic_cap", "plastic", [flat("c", cap, H)]), layer("Steel", "steel", [flat("n", nose+rail, H)]),
        layer("Steel_blade", "steel", [flat("bl", blade, H)], rough=.25), layer("Plastic_slider", "plastic", [flat("s", slider, H)])], {
        "mount": "surface", "parts": {"blade": part(["Steel_blade", "Plastic_slider"], "slide", [0, H, 0], [-1, 0, 0])}}


@piece("putty_knife")
def putty_knife():
    # 23 cm: thin flexible blade flaring to 10 cm, tang, flat wooden scales with two rivets and a hang hole
    H = .011
    steel = [pl("blade", [(-.120, -.050), (-.120, .050), (-.020, .017), (-.020, -.017)], .0050, "#cdd2d7", soft=.001),
             box("grind", [-.122, 0, .0040], [.040, .13, .004], "#cdd2d7", mode="sub", rotate=[0, -4, 0]),
             pl("neck", [(-.030, -.017), (-.030, .017), (.000, .012), (.000, -.012)], .0065, ST),
             pl("tang", [(-.005, -.007), (.085, -.009), (.085, .009), (-.005, .007)], .0075, ST)]
    wood = [pl("grip", [(-.004, -.015), (.070, -.019), (.095, -.015), (.095, .015), (.070, .019), (-.004, .015)], .020, WD, soft=.006),
            disc("round", .093, 0, .0165, .020, WD, blend=.008), disc("hole", .094, 0, .0065, .05, WD, mode="sub")]
    pins = [disc("r", .016, 0, .0055, .022, BR), disc("r2", .058, 0, .0055, .022, BR)]
    return "Putty knife 23 cm: flaring thin blade, wooden grip with rivets", [
        layer("Steel", "steel", [flat("s", steel, H)], rough=.28), layer("Wood", "lumber", [flat("w", wood, H)]), layer("Brass", "brass", [flat("p", pins, H)])], {"mount": "surface"}


@piece("caulking_gun")
def caulking_gun():
    # 38 cm skeleton gun lying on its side: front and rear cradle rings, three rods, ratchet push rod with hook, piston, pistol grip and trigger
    B, H = "#4c5872", .030
    def ringx(n, x, R, th, w, c): return grp(n, [cylx("o", x-w/2, x+w/2, R, c), cylx("i", x-w, x+w, R-th, c, mode="sub")])
    cradle = [grp("front", [cylx("plate", -.186, -.174, .030, B, round=.2), cylx("open", -.2, -.16, .012, B, mode="sub"),
                            box("slot", [-.18, .025, 0], [.05, .05, .024], B, mode="sub")]),
              ringx("lip", -.171, .030, .006, .012, B), ringx("rear", .040, .030, .006, .014, B),
              rod("rod0", [-.176, -.026, 0], [.045, -.026, 0], .0052, B), rod("rod1", [-.176, .006, .0265], [.045, .006, .0265], .0045, B), rod("rod2", [-.176, .006, -.0265], [.045, .006, -.0265], .0045, B),
              cylx("breech", .040, .058, .029, B, round=.25),
              pl("housing", [(.050, -.020), (.098, -.020), (.098, .016), (.050, .020)], .026, B, soft=.005),
              pl("grip", [(.074, -.015), (.098, -.015), (.140, -.108), (.116, -.114)], .020, B, soft=.007),
              cylx("way", .0, .2, .0068, B, mode="sub")]
    push = [cylx("rod", -.070, .148, .0063, ST),
            grp("notch", [box("n", [0, .0072, 0], [.004, .004, .02], ST, rotate=[0, 0, 45])], at=[.122, 0, 0], repeat=lin(5, 1, 1, .008, 0, 0), mode="sub"),
            bent("hook", [(.142, 0, 0), (.172, 0, 0), (.184, -.018, 0), (.176, -.040, 0), (.160, -.038, 0)], .0063, ST, f=.018, seg=5),
            cylx("piston", -.076, -.064, .022, DK, round=.2)]
    trig = [fine("trigger", [spl("t", [[.066, -.008, 0, .0095], [.058, -.040, 0, .0085], [.066, -.072, 0, .0078], [.084, -.100, 0, .0075]], DK)], 10),
            disc("pin", .068, -.010, .0065, .030, ST2)]
    return "Caulking gun 38 cm: skeleton cradle, push rod with hook, piston, pistol grip and trigger", [
        layer("Steel", "steel", [flat("c", cradle, H)], finish="painted"), layer("Steel_rod", "steel", [flat("p", push, H)]), layer("Steel_trigger", "steel", [flat("t", trig, H)])], {
        "mount": "surface", "parts": {"trigger": part(["Steel_trigger"], "hinge", [.068, H, .010], [0, 1, 0]), "rod": part(["Steel_rod"], "slide", [.1, H, 0], [-1, 0, 0])}}


run(__file__)
