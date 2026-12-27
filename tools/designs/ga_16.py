"""New models, batch ga_16: rays that change things, and what fuel is kept in.
python tools/designs/ga_16.py [<type> ...]  writes type.json and candidates/c01.json; no name: all."""
import math, sys
import ga_15
from ga_15 import S, box, cyl, ball, grp, lin, rad, L, rod, ext, lathe, lz, make, tube, ell

ga_15.BATCH = "15 Rays and fuel"
E = "everyday/props/"
BR, BR2, CR, DK = "#c08d3c", "#8f6426", "#efe4c6", "#2a2622"
A = .190   # height of the barrel


def grip_parts(C, panel):
    """A raked pistol grip with a cream panel and a guard with its trigger."""
    lean = dict(rotate=[14, 0, 0])
    grip = grp("grip", [box("handle", [0, .075, 0], [.042, .150, .060], C, round=.45), box("heel", [0, .010, -.004], [.050, .022, .074], C, round=.5)], at=[0, .008, -.092], blend=.01, **lean)
    plate = grp("plate", [box("plate", [.0195, .078, 0], [.010, .096, .040], panel, round=.35, mirror="x")], at=[0, .008, -.092], **lean)
    screws = grp("screws", [ball(f"screw{i}", [.0245, y, 0], .009, BR, mirror="x") for i, y in enumerate((.042, .114))], at=[0, .008, -.092], **lean)
    guard = grp("guard", [box("o", [0, .124, -.018], [.013, .062, .078], BR, round=.6), box("i", [0, .127, -.018], [.05, .044, .060], BR, round=.6, mode="sub")])
    trigger = box("trigger", [0, .130, -.026], [.010, .038, .010], BR2, round=.5, rotate=[-18, 0, 0])
    return grip, plate, screws, guard, trigger


def enamel_ray(kind):
    grow = kind == "grow_ray"
    C, C2, GL = ("#3f8a45", "#2c6733", "#b8f5b4") if grow else ("#7a3f9c", "#5a2c78", "#e3b8f7")
    grip, plate, screws, guard, trigger = grip_parts(C, CR)
    body = lz("body", 0, A, [[0, -.150], [.018, -.148], [.036, -.128], [.050, -.090], [.055, -.045], [.052, .0], [.044, .030], [.034, .045], [.026, .050], [.026, .150], [0, .150]], C)
    fin = ext("fin", [(-.085, A+.045), (-.020, A+.045), (.012, A+.088), (-.022, A+.080), (-.070, A+.058)], -.008, .008, C, soft=.004)
    # the cream saddle on each side, a slice of a slightly bigger body
    saddle = grp("saddle", [lz("shell", 0, A, [[0, -.110], [.050, -.108], [.0555, -.070], [.0575, -.045], [.0555, .0], [.047, .031], [0, .032]], CR), box("top", [0, A+.10, -.04], [.2, .160, .3], CR, mode="sub"), box("low", [0, A-.10, -.04], [.2, .150, .3], CR, mode="sub")])
    rivets = [ball(f"rivet{i}", [x, A, z], .010, BR, mirror="x") for i, (x, z) in enumerate(((.0555, -.075), (.0575, -.045), (.0560, -.012)))]
    back = [lz("cap", 0, A, [[0, -.176], [.010, -.175], [.015, -.168], [.015, -.160], [.030, -.158], [.034, -.150], [.034, -.140], [0, -.139]], BR)]
    n = 4
    size = lambda i: .036+.007*i if grow else .053-.0075*i
    rings = [lz(f"ring{i}", 0, A, [[0, z-.0075], [size(i)-.004, z-.0075], [size(i), z-.003], [size(i), z+.003], [size(i)-.004, z+.0075], [0, z+.0075]], BR) for i, z in enumerate((.058+.028*j for j in range(n)))]
    core = [lz("coils", 0, A, [[0, .048], [size(0)-.012, .050], [size(n-1)-.012, .150], [0, .152]], C2)]
    if grow:
        muzzle = [grp("bell", [lz("horn", 0, A, [[0, .145], [.040, .145], [.036, .160], [.042, .185], [.060, .212], [.076, .226], [.080, .232], [.078, .238], [0, .238]], BR),
                               lz("mouth", 0, A, [[0, .175], [.022, .176], [.034, .192], [.052, .214], [.070, .232], [.072, .260], [0, .260]], BR, mode="sub")])]
        inside = [lz("throat", 0, A, [[0, .165], [.024, .168], [.026, .178], [0, .180]], DK), lz("spark", 0, A, [[0, .176], [.010, .178], [.012, .186], [.006, .196], [0, .198]], GL)]
    else:
        muzzle = [lz("point", 0, A, [[0, .145], [.022, .145], [.018, .165], [.010, .195], [.008, .212], [0, .212]], BR), ball("tip", [0, A, .222], .034, BR)]
        inside = []
    seat = [lathe("seat", [0, 0, -.052], [[0, A+.046], [.026, A+.046], [.026, A+.058], [.021, A+.062], [.021, A+.072], [.024, A+.075], [.024, A+.079], [0, A+.079]], BR)]
    bulb = [lathe("bulb", [0, 0, -.052], [[0, A+.076], [.017, A+.076], [.019, A+.086], [.030, A+.104], [.034, A+.120], [.030, A+.138], [.018, A+.150], [0, A+.154]], GL)]
    wire = tube("wire", [(-.007, A+.078, -.052), (-.010, A+.108, -.052), (0, A+.120, -.052), (.010, A+.108, -.052), (.007, A+.078, -.052)], .0022, BR)
    D = E+"toys/"+kind
    name = "Grow ray" if grow else "Shrink ray"
    end = "rings that widen to a flared bell" if grow else "rings that narrow to a point with a ball"
    make(D, f"{name} after a Gemini sheet, lying along +Z on its grip: teardrop body with a cream saddle, four brass {end}, a glowing bulb on a brass seat, raked grip with cream plates.",
         name, f"Old science-fiction ray gun, {'green' if grow else 'purple'} and cream enamel with brass {end} and a glass bulb on top. No marks.",
         ["growth ray", "grow gun", "enlarging ray", "enlarger", "growing ray", "big ray"] if grow else ["shrinking ray", "shrink gun", "shrinker", "small ray", "minimizer"],
         [L("Enamel", [grp("shell", [body, fin], blend=.006), grip, *core], .25, .1), L("Cream_enamel", [saddle, plate], .3), L("Brass", back+rings+muzzle+seat+rivets+[screws, guard], .28, .9), L("Trigger", [trigger], .35, .9), L("Glass", bulb+inside, .08)],
         {"Enamel": "steel", "Cream_enamel": "steel", "Brass": "brass", "Trigger": "brass", "Glass": "glass"}, .42, mount="ground", setting=["laboratory","spaceship"])
grow_ray = lambda: enamel_ray("grow_ray")
shrink_ray = lambda: enamel_ray("shrink_ray")


def freeze_ray():
    W, B, B2, G, I = "#eef3f6", "#7fb0cc", "#4c7f9e", "#cfeaf6", "#f4fcff"
    grip, plate, screws, guard, trigger = grip_parts(W, B)
    for p in (guard, trigger): 
        for k in p.get("children", [p]): k["color"] = B2
    for k in screws["children"]: k["color"] = B2
    body = grp("body", [box("shell", [0, A, -.045], [.088, .100, .200], W, round=.40), box("nose", [0, A, .085], [.078, .086, .090], W, round=.35)], blend=.012)
    back = [lz("cap", 0, A, [[0, -.168], [.020, -.166], [.026, -.158], [.034, -.154], [.036, -.140], [0, -.139]], B2)]
    dial = [cyl("dial", [.046, A+.004, -.088], .024, .010, B2, axis="x", round=.3, mirror="x"), cyl("face", [.052, A+.004, -.088], .015, .006, W, axis="x", round=.3, mirror="x")]
    fins = [box("fin", [.043, A+.030, .030+.0], [.018, .012, .095], B, round=.4, mirror="x"), box("fin_mid", [.045, A+.006, .030], [.018, .012, .105], B, round=.4, mirror="x"), box("fin_low", [.043, A-.018, .030], [.018, .012, .095], B, round=.4, mirror="x"),
            *[box(f"top_fin{i}", [0, A+.046, .040+.020*i], [.062, .020, .009], B, round=.3) for i in range(4)]]
    nozzle = [grp("nozzle", [lz("pipe", 0, A, [[0, .125], [.040, .125], [.043, .132], [.043, .142], [.036, .146], [.036, .160], [.046, .166], [.048, .176], [.048, .196], [.044, .202], [0, .202]], B2), cyl("bore", [0, A, .200], .032, .050, B2, axis="z", mode="sub")])]
    glow = [cyl("glow", [0, A, .178], .0325, .008, G, axis="z")]
    # ice that grew on the muzzle: spikes of different length around it, and frost below
    ice = [grp(f"spike{i}", [ball("long", [0, 0, .5*l], [.016, .016, l], I)], at=[.041*math.cos(math.radians(a)), A+.041*math.sin(math.radians(a)), .180], rotate=[-22*math.sin(math.radians(a)), 22*math.cos(math.radians(a)), 0]) for i, (a, l) in enumerate(((20, .040), (65, .054), (110, .036), (160, .050), (205, .042), (250, .058), (290, .040), (335, .052)))]
    drip = [ball(f"drip{i}", [x, A-.052, z], [.010, h, .010], I) for i, (x, z, h) in enumerate(((.012, .172, .050), (-.014, .184, .038), (.0, .150, .030), (.022, .190, .030)))]
    seat = [lathe("seat", [0, 0, -.052], [[0, A+.040], [.040, A+.040], [.042, A+.052], [.038, A+.060], [0, A+.060]], B2)]
    tank = [ball("tank", [0, A+.092, -.052], .094, G)]
    lid = [lathe("lid", [0, 0, -.052], [[0, A+.130], [.022, A+.130], [.024, A+.138], [.016, A+.144], [.010, A+.150], [0, A+.151]], B2)]
    hose = tube("hose", [(0, A+.110, -.094), (0, A+.118, -.128), (0, A+.095, -.150), (0, A+.060, -.150), (0, A+.030, -.135)], .0095, B2)
    make(E+"toys/freeze_ray", "Freeze ray after a Gemini sheet, lying along +Z on its grip: rounded white housing with blue cooling fins, a frosted round tank on top with a hose, a wide nozzle with ice spikes grown around it.",
         "Freeze ray", "Science-fiction freeze gun, white and icy blue with a round tank on top and ice around its nozzle. No marks.", ["freezing ray", "freeze gun", "ice gun", "ice ray", "frost ray", "freezer gun"],
         [L("Enamel", [body, grip], .3, .1), L("Blue_steel", back+dial[:1]+fins+nozzle+seat+lid+[plate, screws, guard], .35, .5), L("Dial", dial[1:], .3), L("Trigger", [trigger], .4, .5), L("Glass", tank+glow, .12), L("Ice", ice+drip, .15), L("Hose", hose, .6)],
         {"Enamel": "steel", "Blue_steel": "steel", "Dial": "steel", "Trigger": "steel", "Glass": "glass", "Ice": "ice", "Hose": "rubber"}, .42, mount="ground", setting=["laboratory","spaceship"])


def jerry_can():
    R, R2, BZ = "#b8231f", "#8d1814", "#a08a55"
    W, H, D = .345, .400, .165
    shell = grp("shell", [box("can", [0, H/2, 0], [W, H, D], R, round=.28), ext("seam", [(x*(W/2+.005-i), H/2+y*(H/2+.005-j)) for x, y, i, j in ((-1, -1, 0, .034), (-1, -1, .010, .010), (-1, -1, .034, 0), (1, -1, .034, 0), (1, -1, .010, .010), (1, -1, 0, .034), (1, 1, 0, .034), (1, 1, .010, .010), (1, 1, .034, 0), (-1, 1, .034, 0), (-1, 1, .010, .010), (-1, 1, 0, .034))], -.004, .004, R2, axis="z"),
                          # the shoulder towards the spout
                          box("shoulder", [-W/2, H, 0], [.110, .110, .4], R, mode="sub", rotate=[0, 0, 45])])
    # pressed sides: a cross with a square in the middle, standing out of a sunk field
    relief = [grp("relief", [*[box(f"rib{j}", [0, .185, D/2-.006], [.020, .290, .012], R, round=.5, rotate=[0, 0, a]) for j, a in enumerate((42, -42))], box("pad", [0, .185, D/2-.006], [.086, .086, .015], R, round=.35)], mirror="z")]
    body = grp("body", [*shell["children"], *[box(f"bed{s}", [0, .185, s*(D/2+.001)], [W-.080, .270, .016], R, round=.45, mode="sub") for s in (1, -1)]])
    handles = [rod(f"bar{i}", [-.055, H+.048, z], [.115, H+.048, z], .0095, R2) for i, z in enumerate((-.050, 0, .050))]
    posts = [box(f"post{i}", [x, H+.020, 0], [.022, .062, .124], R, round=.35) for i, x in enumerate((-.050, .110))]
    spout = grp("spout", [lathe("neck", [0, 0, 0], [[0, 0], [.036, 0], [.036, .022], [.041, .024], [.043, .032], [.043, .050], [.038, .056], [0, .056]], BZ), *[box(f"notch{i}", [.044*math.cos(a), .040, .044*math.sin(a)], [.007, .05, .007], BZ, mode="sub") for i, a in enumerate(math.pi*2*j/12 for j in range(12))]], at=[-.118, H-.036, 0], rotate=[0, 0, 45])
    latch = box("latch", [-.105, H+.030, 0], [.050, .010, .022], BZ, round=.4, rotate=[0, 0, 45])
    make(E+"tools/jerry_can", "Jerry can after a Gemini sheet: rounded can with a welded middle seam, a sunk field with a raised cross and pad on both sides, three carrying bars, a brass screw cap on the slanted shoulder.",
         "Jerry can", "Red metal fuel can with pressed sides, three handle bars and a screw cap. No marks.", ["gas can", "gasoline can", "petrol can", "fuel can", "jerrycan", "fuel canister", "gasoline"],
         [L("Painted_steel", [body, *relief, *handles, *posts], .35, .4), L("Brass", [spout, latch], .35, .85)], {"Painted_steel": "steel", "Brass": "brass"}, .47, hollow=("Painted_steel",), mount="ground", setting=["workshop"])


def fuel_pump():
    R, C, DK, ST, WH, BK = "#b92a22", "#eee3c6", "#33302c", "#b4b8ba", "#fbf8ee", "#1f1f22"
    W, D, H = .54, .42, 1.42
    base = [box("base", [0, .045, 0], [W+.09, .090, D+.09], DK, round=.25)]
    case = [grp("case", [box("sides", [0, .08+H/2, 0], [W, H, D], R, round=.10), box("bay", [0, .73, D/2], [W-.10, 1.18, .030], R, round=.2, mode="sub"), box("bay_back", [0, .73, -D/2], [W-.10, 1.18, .030], R, round=.2, mode="sub")]),
            lathe("crown", [0, 0, 0], [[0, 1.48], [.215, 1.48], [.215, 1.510], [.170, 1.545], [.095, 1.560], [.080, 1.600], [0, 1.600]], R)]
    front = [box("front", [0, .73, .0], [W-.11, 1.17, D-.004], C, round=.05)]
    trims = [grp("trim", [box("o", [0, 1.12, D/2], [.330, .330, .036], ST, round=.2), box("i", [0, 1.12, D/2], [.280, .280, .2], ST, round=.2, mode="sub")], mirror="z"),
             box("slot_frame", [0, .855, D/2], [.250, .100, .034], ST, round=.3, mirror="z"), *[box(f"strip{i}", [x, .40, D/2-.002], [.010, .42, .012], ST, round=.4, mirror="z") for i, x in enumerate((-.12, 0, .12))]]
    face = [box("face", [0, 1.12, D/2-.004], [.290, .290, .020], WH, mirror="z"), box("slot", [0, .855, D/2+.004], [.215, .066, .032], WH, round=.2, mirror="z")]
    marks = [*[box(f"tick{i}", [.115*math.sin(a), 1.115+.115*math.cos(a), D/2+.006], [.007, .026, .006], BK, rotate=[0, 0, -math.degrees(a)], mirror="z") for i, a in enumerate(math.radians(x) for x in range(-90, 91, 30))],
             box("window", [0, 1.055, D/2+.006], [.120, .046, .008], BK, round=.2, mirror="z"), box("needle", [.018, 1.150, D/2+.008], [.008, .085, .006], R, rotate=[0, 0, -24], mirror="z"), ball("hub", [0, 1.112, D/2+.008], [.026, .026, .012], BK, mirror="z")]
    globe = [ball("globe", [0, 1.775, 0], [.400, .400, .170], WH)]
    rim = [cyl("rim", [0, 1.775, 0], .206, .060, ST, axis="z", round=.35), lathe("collar", [0, 0, 0], [[0, 1.590], [.075, 1.590], [.075, 1.615], [.062, 1.625], [0, 1.625]], ST)]
    x = -W/2
    hose = tube("hose", [(x-.02, 1.22, 0), (x-.085, 1.20, .02), (x-.115, .95, .05), (x-.110, .55, .06), (x-.075, .36, .05), (x-.040, .40, .03), (x-.040, .70, .02), (x-.055, .93, .01)], .021, BK, k=4)
    holder = [box("holder", [x-.028, 1.02, -.01], [.060, .130, .110], DK, round=.25), cyl("hose_seat", [x-.012, 1.22, 0], .036, .040, ST, axis="x", round=.2)]
    nozzle = [box("handle", [x-.062, 1.01, .010], [.036, .190, .046], ST, round=.45, rotate=[0, 0, 5]), *tube("snout", [(x-.070, 1.095, .010), (x-.068, 1.150, -.012), (x-.050, 1.185, -.045)], .0125, ST),
              grp("lever", [box("o", [x-.062, 1.01, .050], [.014, .120, .050], ST, round=.5), box("i", [x-.062, 1.01, .047], [.05, .096, .034], ST, round=.5, mode="sub")])]
    make(E+"street/fuel_pump", "Fuel pump after a Gemini sheet: red case on a dark foot, cream front and back with a framed dial, a slot and three strips, stepped crown with a blank round globe, hose and nozzle hanging at its side.",
         "Fuel pump", "Old roadside fuel pump, red and cream, with a round lit globe on top and a hose with its nozzle at the side. Blank, no marks.", ["gas pump", "petrol pump", "gasoline pump", "fuel dispenser", "gas dispenser"],
         [L("Painted_steel", case, .3, .3), L("Cream_steel", front, .35, .2), L("Iron", base+holder, .5, .6), L("Chrome", trims+rim+nozzle, .2, .95), L("Face", face, .4), L("Marks", marks, .5), L("Glass", globe, .15), L("Rubber", hose, .7)],
         {"Painted_steel": "steel", "Cream_steel": "steel", "Iron": "iron", "Chrome": "steel", "Face": "plastic", "Marks": "plastic", "Glass": "glass", "Rubber": "rubber"}, 1.98, hollow=("Painted_steel",), mount="ground", setting=["street"])


# ================================================================= ice floe
def ice_floe():
    """After a Gemini sheet: broad blocks around a middle, each a little bevelled, with snow in the middle and white cracks."""
    C1, C2, C3, SN, CK = "#7fc4df", "#6cb6d6", "#96d2e8", "#f4fbff", "#e2f5fc"
    H, n = .30, 11
    out = [2.20, 2.08, 2.26, 2.12, 2.24, 2.05, 2.18, 2.28, 2.10, 2.22, 2.12]    # how far each corner lies out
    turn = [0, .06, -.05, .04, -.06, .05, 0, -.04, .06, -.03, .02]
    at = lambda r, a: (r*math.cos(a), r*math.sin(a))
    corner = [(out[i], 2*math.pi*i/n+turn[i]) for i in range(n)]
    blocks, cracks = [], []
    for i in range(n):
        (r0, a0), (r1, a1) = corner[i], corner[(i+1) % n]
        a1 += 2*math.pi*(i == n-1)
        g = .012    # the gap beside a block
        mid = (a0+a1)/2
        pts = lambda d: [at(.35, a0), at(r0-d-.04, a0+g), at(r0-d+.03, a0+.06), at((r0+r1)/2+.07-d, mid), at(r1-d+.03, a1-.06), at(r1-d-.04, a1-g), at(.35, a1)]
        c = (C1, C2, C3)[i*2 % 3]
        blocks += [ext(f"block{i}", pts(0), .045, H-.05-.012*(i % 3), c, axis="y"), ext(f"bevel{i}", pts(.075), 0, H-.010*(i % 3), (C3, C1, C3, C1, C2)[i % 5], axis="y")]
        # a crack runs in from every second gap
        if i % 2 == 0:
            p = [at(r0-.06, a0), at(1.55, a0+.07), at(1.25, a0-.05), at(.95, a0+.04)]
            cracks += [rod(f"crack{i}{j}", (a[0], H-.006, a[1]), (b[0], H-.006, b[1]), .016, CK) for j, (a, b) in enumerate(zip(p, p[1:]))]
    middle = [cyl("middle", [0, H/2-.012, 0], 1.72, H-.024, CK, round=.05)]
    snow = [ball(f"snow{i}", [x, H-.01, z], [w, h, d], SN, blend=.025) for i, (x, z, w, h, d) in enumerate([(0, 0, 1.7, .13, 1.3), (.70, .34, .95, .10, .75), (-.68, -.30, 1.0, .11, .80), (.22, -.68, .85, .09, .70), (-.34, .66, .90, .09, .70), (-1.05, .22, .60, .08, .50), (1.02, -.30, .60, .08, .50), (.35, .85, .45, .07, .40), (-.40, -.90, .42, .07, .36)])]
    make(E+"nature/ice_floe", "Ice floe after a Gemini sheet: eleven bevelled blocks of pale blue ice around a flat middle, white cracks and a thin patch of snow.",
         "Ice floe", "Flat floating patch of sea ice, pale blue with a broken edge, white cracks and a little snow in the middle.", ["patch of ice", "ice patch", "ice sheet", "sheet of ice", "floe", "drift ice", "sea ice"],
         [L("Ice", middle+blocks+cracks, .35), L("Snow", snow, .85)], {"Ice": "ice", "Snow": "snow"}, 4.5, mount="water", setting=["mountain"])


DIRS = {"ice_floe": E+"nature/", "grow_ray": E+"toys/", "shrink_ray": E+"toys/", "freeze_ray": E+"toys/", "jerry_can": E+"tools/", "fuel_pump": E+"street/"}
if __name__ == "__main__":
    for a in sys.argv[1:] or DIRS:
        globals()[a]()
        print(DIRS[a]+a, end=" ")
