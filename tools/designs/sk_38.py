"""Batch SK38: scifi_kitbash/parts/hooks. Forged and cast parts: one group per casting, fillets at the feet, flat crisp
mounting faces, bolts apart. Run: python tools/designs/sk_38.py [type ...]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import S, box, cyl, lathe, grp, rad, L
from scifi_kit import *

PARTS = pathlib.Path(__file__).resolve().parents[2] / "scifi_kitbash/parts/hooks"


def spline(n, pts, c, **k): return {"name": n, "points": [list(p) for p in pts], "color": c, "blend": 0, **k}
def quad(n, centre, R, r, axis, lo, hi, c, **k):
    """Elbow: a torus at `centre` kept inside the box lo..hi (relative to the centre)."""
    ring = {"preset": "torus", "name": "ring", "at": [0, 0, 0], "major": R, "minor": r, "axis": axis, "color": c}
    return grp(n, [ring, box("keep", [(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)], c, mode="intersect")], at=centre, **k)
def metal(shapes): return L("Metal", shapes, .4, .9)
def up(shapes):    # built with +z up, stood on y = 0
    return [grp("standing", shapes, rotate=[-90, 0, 0])]


def hook(at, c=HULL_L):
    """Forged hook in the XY plane, hanging from its eye at `at`: thickest in the bend; with its spring catch."""
    pts = [(0, 0, .026), (0, -.05, .027), (.035, -.095, .031), (.072, -.14, .035), (.082, -.19, .040), (.058, -.245, .044),
           (.005, -.268, .045), (-.050, -.248, .040), (-.080, -.200, .032), (-.084, -.160, .023), (-.078, -.125, .012)]
    body = [spline("forging", [[x, y, 0, r] for x, y, r in pts], c),
            cyl("collar", [0, -.035, 0], .037, .036, c, round=.2, blend=.012)]
    catch = [{"name": "catch", "brush": "cylinder", "from": [.028, -.085, 0], "to": [-.074, -.128, 0], "radius": .009, "color": STEEL, "round": 1, "blend": 0},
             cyl("catch_pin", [.026, -.085, 0], .014, .068, STEEL, axis="z", round=.2)]
    return grp("hook", body, at=at), grp("safety_catch", catch, at=at)


def d_ring(n, z, x0, w, R, py, low, rt, rs, rb, c):
    """One spline from eye to eye: out of (-x0, py), round the D (bow centre at y = low) and back to (x0, py); radius rt, rs, rb."""
    half = [(x0, py, rt), ((x0+w-R)/2, py, rt), (w-R, py, rt)]
    half += [(w-R+R*math.sin(a), py-R+R*math.cos(a), rt) for a in map(math.radians, (30, 60, 90))]
    half += [(w, py-R+(low-py+R)*f, rs) for f in (.33, .67, 1)]
    half += [(w*math.cos(a), low-w*math.sin(a), rs+(rb-rs)*min(1, a/1.2)) for a in map(math.radians, (22.5, 45, 67.5))]
    pts = [(-x, y, r) for x, y, r in half] + [(0, low-w, rb)] + half[::-1]
    return spline(n, [[x, y, z, r] for x, y, r in pts], c)


def cleat_mooring():
    cast = [clip_plate("foot", .32, .16, .035, .035, HULL),
            box("leg", [.07, 0, .075], [.06, .055, .11], HULL, round=.8, blend=.028, mirror="x"),
            spline("horns", [[-.27, 0, .172, .016], [-.19, 0, .143, .024], [-.10, 0, .130, .032], [0, 0, .128, .033],
                             [.10, 0, .130, .032], [.19, 0, .143, .024], [.27, 0, .172, .016]], HULL, blend=.022),
            cyl("seat", [.07, 0, .170], .024, .024, HULL, axis="z", mode="sub", blend=.003, mirror="x")]
    bolts = [bolt("foot_bolts", [.122, .048, .035], r=.017, mirror="xy"), bolt("horn_screws", [.07, 0, .148], r=.016, mirror="x")]
    return ("Mooring cleat. One forging: two tapered horns on two legs that swell into a clipped foot plate, four foot bolts and two "
            "screws through the legs. Stands on its foot (y = 0).",
            [L("Hull", up(cast), .5, .7), metal(up(bolts))])


def handle_double():
    plate = [box("foot", [.23, 0, .014], [.075, .2, .028], HULL, round=.08),
             box("stem", [.23, 0, .07], [.04, .09, .11], HULL, round=.25, blend=.025),
             box("web", [.23, 0, .135], [.034, .2, .05], HULL, round=.15, blend=.02),
             cyl("lug", [.23, .1, .14], .047, .042, HULL, axis="x", round=.12, blend=.012),
             cyl("lug_b", [.23, -.1, .14], .047, .042, HULL, axis="x", round=.12, blend=.012),
             cyl("socket", [.255, .1, .14], .024, .02, HULL, axis="x", mode="sub", blend=.003),
             cyl("socket_b", [.255, -.1, .14], .024, .02, HULL, axis="x", mode="sub", blend=.003)]
    prof = [[.029, -.19], [.037, -.175], [.029, -.135], [.033, -.09], [.029, -.05], [.033, 0], [.029, .05], [.033, .09], [.029, .135], [.037, .175], [.029, .19]]
    grips = [lathe(f"grip{i}", [0, y, .14], prof, RUBBER, rotate=[0, 0, 90]) for i, y in enumerate((.1, -.1))]
    steel = [grp("pins", [cyl("pin", [.248, .1, .14], .017, .016, STEEL, axis="x", round=.25),
                          cyl("pin_b", [.248, -.1, .14], .017, .016, STEEL, axis="x", round=.25)], mirror="x"),
             grp("rods", [cyl("rod", [0, .1, .14], .018, .44, STEEL, axis="x"), cyl("rod_b", [0, -.1, .14], .018, .44, STEEL, axis="x"),
                          cyl("ferrule", [.195, .1, .14], .034, .022, STEEL, axis="x", round=.2, mirror="x"),
                          cyl("ferrule_b", [.195, -.1, .14], .034, .022, STEEL, axis="x", round=.2, mirror="x")]),
             bolt("foot_bolts", [.23, .074, .028], r=.015, mirror="xy")]
    return ("Double grip handle. Two ribbed rubber grips on steel rods between two forged side arms, each cast with its wall foot "
            "(back flat on z = 0, two bolts each).",
            [L("Hull", [grp("arms", [grp("arm", plate)], mirror="x")], .5, .7), L("Rubber", grips, .9), metal(steel)])


def bar_side(y=0, r=.028, x=.25, R=.07, h=.15):
    """Half a bent bar (x >= 0) from the wall at (x, y, 0) to the middle of the grip at z = h."""
    return [cyl("top", [(x-R)/2, y, h], r, x-R, HULL_L, axis="x"),
            quad("elbow", [x-R, y, h-R], R, r, "y", [0, -.1, 0], [.2, .1, .2], HULL_L),
            cyl("leg", [x, y, (h-R)/2+.005], r, h-R-.01, HULL_L, axis="z"),
            lathe("root", [x, y, .045], [[.050, -.028], [.040, -.012], [r+.002, .018], [r-.006, .028]], HULL_L, rotate=[90, 0, 0], blend=.01),
            cyl("collar", [x-R-.02, y, h], r+.011, .024, HULL_L, axis="x", round=.2)]


def handle_grab():
    body = [clip_plate("foot", .11, .11, .022, .022, HULL_L, at=(.25, 0, 0))] + bar_side()
    prof = [[.043, -.147], [.043, -.125], [.036, -.115], [.040, -.085], [.036, -.055], [.040, -.025], [.036, 0], [.040, .025], [.036, .055],
            [.040, .085], [.036, .115], [.043, .125], [.043, .147]]
    sleeve = [lathe("sleeve", [0, 0, .15], prof, RUBBER, rotate=[0, 0, 90])]
    bolts = [grp("b", [bolt("n", [.036, .036, .022], r=.011, mirror="xy")], at=[.25, 0, 0]),
             grp("b2", [bolt("n", [.036, .036, .022], r=.011, mirror="xy")], at=[-.25, 0, 0])]
    return ("Grab handle. One bent bar forged into two square foot plates (back flat on z = 0, four bolts each), real elbows, a "
            "collar each side of a ribbed rubber sleeve.",
            [L("Hull", [grp("bar", body, mirror="x")], .45, .75), L("Rubber", [grp("grip", sleeve)], .9), metal(bolts)])


def handle_ladder_double():
    x, ys = .34, .095
    cast = [clip_plate("plate", .12, .34, .028, .025, HULL, at=(x, 0, 0), bevel=.007)]
    for y in (ys, -ys):
        cast += [cyl("seat", [x, y, .032], .05, .016, HULL, axis="z", round=.2, blend=.004)]
        cast += bar_side(y, .026, x, .07, .17)
    grips = [g for y in (ys, -ys) for g in (cyl("sleeve", [0, y, .17], .035, .40, RUBBER, axis="x", round=.15),
                                              cyl("lip", [.19, y, .17], .039, .022, RUBBER, axis="x", round=.4, mirror="x"))]
    bolts = [g for i, dx in enumerate((.034, -.034)) for g in (bolt(f"corner{i}", [x+dx, .14, .028], r=.013, mirror="xy"),
                                                             bolt(f"mid{i}", [x+dx, 0, .028], r=.013, mirror="x"))]
    return ("Double grab bar. Two sleeved bars with real elbows, forged into two wall plates (back flat on z = 0) with raised seats and "
            "six bolts each.",
            [L("Hull", [grp("frame", cast, mirror="x")], .45, .75), L("Rubber", grips, .9), metal(bolts)])


def handle_lever():
    body = [clip_plate("back", .18, .38, .024, .032, HULL, bevel=.006),
            box("escutcheon", [0, 0, .030], [.115, .31, .018], HULL_L, round=.12, blend=.004),
            cyl("boss", [0, 0, .046], .052, .022, HULL_L, axis="z", round=.15, blend=.01),
            box("well", [0, .1, .040], [.072, .062, .014], HULL_L, mode="sub", round=.2),
            box("well_b", [0, -.1, .040], [.072, .062, .014], HULL_L, mode="sub", round=.2)]
    covers = [g for y, n in ((.1, "a"), (-.1, "b")) for g in (
        box(f"flap_{n}", [0, y-.003, .0355], [.062, .048, .011], HULL_D, round=.2),
        cyl(f"hinge_{n}", [0, y+.024, .0385], .007, .056, STEEL, axis="x", round=.3),
        box(f"tab_{n}", [0, y-.024, .041], [.026, .01, .008], STEEL, round=.3))]
    lever = [cyl("neck", [0, 0, .085], .027, .07, HULL_L, axis="z"),
             cyl("knuckle", [0, 0, .124], .032, .046, HULL_L, axis="z", round=.25, blend=.006),
             spline("arm", [[.01, 0, .120, .022], [.05, 0, .120, .019], [.12, 0, .120, .017], [.19, 0, .120, .017]], HULL_L, blend=.014),
             cyl("socket", [0, 0, .150], .018, .02, HULL_L, axis="z", mode="sub", blend=.003)]
    sleeve = lathe("sleeve", [.155, 0, .12], [[.025, -.055], [.025, -.04], [.023, -.03], [.023, .04], [.026, .055]], ACCENT, rotate=[0, 0, 90])
    bolts = [bolt("corners", [.062, .162, .024], r=.012, mirror="xy"), cyl("spindle", [0, 0, .139], .012, .012, STEEL, axis="z", round=.25),
             cyl("washer", [0, 0, .060], .038, .01, STEEL, axis="z", round=.2)]
    return ("Door lever. A bolted wall plate (back flat on z = 0) with a raised escutcheon and hub boss, two hinged key covers in "
            "wells, and a forged lever that swells into its neck.",
            [L("Hull", [grp("plate", body)], .5, .7), L("Frame", [grp("lever", lever)], .45, .75), L("Accent", [sleeve], .5, .4), metal(covers + bolts)])


def hook_block():
    cy = -.27
    def cheek(z):
        return [box("side", [0, -.33, z], [.27, .32, .032], HULL, round=.1),
                box("cut_top", [.135, -.17, z], [.11, .11, .1], HULL, mode="sub", rotate=[0, 0, 45], mirror="x"),
                box("cut_low", [.145, -.49, z], [.19, .19, .1], HULL, mode="sub", rotate=[0, 0, 45], mirror="x"),
                cyl("hub", [0, cy, z+(.014 if z > 0 else -.014)], .055, .03, HULL, axis="z", round=.15, blend=.01),
                cyl("boss", [0, -.43, z+(.012 if z > 0 else -.012)], .038, .028, HULL, axis="z", round=.15, blend=.01)]
    cast = cheek(.058) + [box("crosshead", [0, -.45, 0], [.13, .08, .12], HULL, round=.2, blend=.015),
                          cyl("swivel", [0, -.50, 0], .048, .05, HULL, round=.1, blend=.014)]
    back = cheek(-.058)
    wheel = [[.098, -.017], [.112, -.013], [.112, -.008], [.092, 0], [.112, .008], [.112, .013], [.098, .017]]
    sheaves = [lathe(f"sheave{i}", [0, cy, z], wheel, FRAME, rotate=[90, 0, 0]) for i, z in enumerate((-.021, .021))]
    cables = [cyl("rope", [.102, -.145, .021], .011, .25, FRAME, mirror="x"),
              cyl("ferrule", [.102, -.04, .021], .021, .06, STEEL, round=.2, mirror="x"),
              cyl("eye_end", [.102, -.012, .021], .014, .024, STEEL, round=.5, mirror="x")]
    h, catch = hook([0, -.545, 0])
    pins = [cyl("axle", [0, cy, 0], .03, .19, STEEL, axis="z", round=.12), cyl("tie", [0, -.43, 0], .019, .18, STEEL, axis="z", round=.2),
            cyl("thrust", [0, -.527, 0], .043, .014, STEEL, round=.2), cyl("stem", [0, -.535, 0], .022, .05, STEEL)]
    return ("Hook block. Two cast cheeks with clipped corners joined by a crosshead, two grooved sheaves on one axle, two cables with "
            "swaged ends, a swivel and a forged hook with safety catch. Hangs from the cable ends (top at y = 0).",
            [L("Hull", [grp("casting", cast), grp("back_cheek", back), h], .5, .7), L("Frame", sheaves + cables[:1], .6, .7),
             metal(cables[1:] + pins + [catch])])


def hook_plate():
    py, pz = .045, .125
    lug = [cyl("eye", [.047, py, pz], .046, .032, HULL, axis="x", round=.12),
           box("web", [.047, py, .07], [.032, .092, .11], HULL, round=.1, blend=.004)]
    cast = [clip_plate("plate", .23, .28, .034, .032, HULL, bevel=.008),
            grp("lugs", [grp("lug", lug)], mirror="x", blend=.018),
            cyl("bore", [0, py, pz], .022, .2, HULL, axis="x", mode="sub")]
    h, catch = hook([0, py-.012, pz])
    eye_ = cyl("eye_boss", [0, .012, 0], .036, .052, HULL_L, axis="x", round=.15)
    pins = [cyl("pin", [0, py, pz], .022, .15, STEEL, axis="x", round=.2), cyl("head", [.068, py, pz], .032, .016, STEEL, axis="x", round=.25, mirror="x"),
            bolt("corners", [.082, .106, .034], r=.018, mirror="xy")]
    h["children"] = [eye_] + h["children"]
    h["children"][1] = dict(h["children"][1], blend=.014)
    return ("Hook on a wall plate. Bolted plate (back flat on z = 0) cast with a two-cheek clevis, a pin, and a forged lifting hook with "
            "spring catch swinging on it.",
            [L("Hull", [grp("bracket", cast), h], .5, .7), metal(pins + [catch])])


def ring_shackle():
    py, pz, w, low = .05, .085, .088, -.085
    lug = [cyl("eye", [.038, py, pz], .040, .03, HULL, axis="x", round=.12),
           box("web", [.038, py, .052], [.03, .08, .07], HULL, round=.1, blend=.004)]
    cast = [clip_plate("plate", .22, .25, .034, .032, HULL, bevel=.008),
            grp("lugs", [grp("lug", lug)], mirror="x", blend=.016)]
    ring = [cyl("bar", [0, py, pz], .018, .08, HULL_L, axis="x"), d_ring("d", pz, .04, w, .028, py, low, .018, .019, .023, HULL_L)]
    bolts = [bolt("corners", [.077, .092, .034], r=.018, mirror="xy"), cyl("keeper", [.056, py, pz], .025, .012, STEEL, axis="x", round=.25, mirror="x")]
    return ("Shackle ring on a plate. Bolted plate (back flat on z = 0) cast with two lugs; a forged D ring hangs with its straight bar "
            "through them, thicker in the bow where the load sits.",
            [L("Hull", [grp("bracket", cast), grp("d_ring", ring)], .5, .7), metal(bolts)])


def pocket(floor, face, d, ch, c, slope=.02):
    """Cutter: square pocket, half width d at the floor, corners clipped `ch` at 45 degrees, all eight walls sloped outward."""
    t = math.atan(slope/(face-floor)); S_ = .4
    kids = [box("core", [0, 0, floor+.05], [.4, .4, .1], c)]
    for i in range(8):
        a = math.radians(45*i); e = d if i % 2 == 0 else (2*d-ch)/2**.5
        k = e+math.cos(t)*S_/2
        kids.append(box(f"wall{i}", [k*math.cos(a), k*math.sin(a), floor-math.sin(t)*S_/2], [S_, S_, S_], c, mode="sub", rotate=[0, math.degrees(t), 45*i]))
    return kids


def tiedown_flush():
    py = .07
    body = [clip_plate("plate", .36, .36, .046, .05, HULL, bevel=.014),
            grp("recess", pocket(.015, .046, .128, .05, HULL_D), mode="sub", blend=.003)]
    w, low, z, r = .088, -.02, .031, .016
    ring = [cyl("bar", [0, py, z], r, .066, STEEL, axis="x"), d_ring("d", z, .033, w, .024, py, low, r, r, r, STEEL)]
    clamp = [box("saddle", [0, py, .027], [.092, .066, .028], HULL_L, round=.1),
             cyl("barrel", [0, py, .031], .026, .092, HULL_L, axis="x", round=.1, blend=.008),
             box("floor_cut", [0, py, -.035], [.3, .2, .1], HULL_L, mode="sub")]
    bolts = [bolt("corners", [.135, .135, .046], r=.017, mirror="xy"), bolt("clamp_bolts", [.026, py+.022, .052], r=.009, mirror="x")]
    return ("Flush tie-down. Square plate with clipped, bevelled edges (back flat on z = 0), a clipped-square recess with sloped walls, a folded D ring lying "
            "in it under a bolted hinge saddle, four bolts.",
            [L("Hull", [grp("plate", body), grp("saddle", clamp)], .5, .7), metal([grp("d_ring", ring)] + bolts)])


def tow_bar():
    a, ang = (.38, .11), -28.0
    mid, ln = [(a[0]+.035)/2, 0, (a[1]+.79)/2], ((a[0]-.035)**2+(.79-a[1])**2)**.5
    arm = [box("beam", mid, [.075, .09, ln], HULL, round=.15, rotate=[0, ang, 0]),
           cyl("eye", [a[0], 0, a[1]], .052, .085, HULL, round=.1, blend=.025),
           box("slot", [mid[0]+.033, 0, mid[2]+.018], [.022, .042, .40], HULL_D, mode="sub", round=.3, blend=.004, rotate=[0, ang, 0]),
           box("slot_top", [mid[0], .045, mid[2]], [.03, .016, .44], HULL_D, mode="sub", round=.3, blend=.003, rotate=[0, ang, 0]),
           cyl("eye_bore", [a[0], 0, a[1]], .022, .2, HULL_D, mode="sub")]
    nose = [box("head", [0, 0, .815], [.17, .12, .17], HULL, round=.12, blend=.03),
            box("brace", [0, 0, .42], [.40, .05, .055], HULL, round=.2, blend=.022)]
    for y in (.043, -.043):
        nose += [box("tongue", [0, y, .94], [.13, .032, .14], HULL, round=.05, blend=.006),
                 cyl("tongue_end", [0, y, 1.01], .065, .032, HULL, round=.1)]
    nose += [cyl("pin_bore", [0, 0, 1.01], .028, .2, HULL_D, mode="sub", blend=.004)]
    mounts = [box("plate", [a[0], 0, .016], [.15, .22, .032], HULL_L, round=.06),
              box("ear", [a[0], .061, .075], [.085, .032, .10], HULL_L, round=.1, blend=.014),
              box("ear_b", [a[0], -.061, .075], [.085, .032, .10], HULL_L, round=.1, blend=.014),
              cyl("ear_end", [a[0], .061, a[1]], .045, .032, HULL_L, round=.12, blend=.004),
              cyl("ear_end_b", [a[0], -.061, a[1]], .045, .032, HULL_L, round=.12, blend=.004)]
    steel = [cyl("hinge_pin", [a[0], 0, a[1]], .022, .17, STEEL, round=.2),
             cyl("hinge_head", [a[0], .08, a[1]], .032, .016, STEEL, round=.3), cyl("hinge_nut", [a[0], -.08, a[1]], .032, .016, STEEL, round=.3),
             bolt("plate_hi", [a[0]+.053, .086, .032], r=.014, mirror="y"), bolt("plate_lo", [a[0]-.053, .086, .032], r=.014, mirror="y")]
    cover, cap_pin = [box("cover", [0, .062, .81], [.10, .014, .11], HULL_L, round=.15),
                       cyl("cap_pin", [0, .07, .81], .022, .016, STEEL, round=.3)]
    return ("Tow bar. A one-piece V drawbar (slotted arms, cross brace, nose block and two-tongue clevis, filleted where welded) swinging "
            "on pins in two bolted hinge lugs (backs flat on z = 0).",
            [L("Hull", [grp("drawbar", [grp("arms", arm, mirror="x")] + nose), grp("mounts", mounts, mirror="x"), cover], .5, .7),
             metal([grp("hinges", steel, mirror="x"), cap_pin])])


if __name__ == "__main__":
    ids = sys.argv[1:] or ["cleat_mooring", "handle_double", "handle_grab", "handle_ladder_double", "handle_lever", "hook_block",
                           "hook_plate", "ring_shackle", "tiedown_flush", "tow_bar"]
    for i in ids:
        d = PARTS / i / "candidates"
        old = [f for f in d.glob("c*.json")]
        mark = pathlib.Path(__file__).resolve().parents[2] / "_scratch/sk38" / f"{i}.cand"
        n = mark.read_text() if mark.exists() else f"c{next(k for k in range(1, 999) if not (d/f'c{k:02}.json').exists()):02}"
        mark.write_text(n)
        a, l = globals()[i]()
        (d / f"{n}.json").write_text(json.dumps({"about": a, "layers": l}, indent=1))
        print(i, n)
