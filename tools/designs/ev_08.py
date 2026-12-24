"""Food, meats and fish: raw and cooked twins from one function each. python tools/designs/ev_08.py [id ...] [cNN]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from animal_kit import *
import math

M = dict(mirror="x")
def hoop(n, y0, y1, ro, ri, c):
    return grp(n, [cyl("o", [0, (y0+y1)/2, 0], ro, y1-y0, c), cyl("i", [0, (y0+y1)/2, 0], ri, y1-y0+.2, c, mode="sub")])
def food(is_, aka, about, *layers):
    """layers: (name, material, shapes, roughness)"""
    lt = {n: {"material": m} for n, m, _, _ in layers}
    return about, tags(is_, list(aka), "ground", lt, setting=["kitchen"]), finish([L(n, s, r) for n, _, s, r in layers])
def slab(n, discs, h, c, y=0, grow=0, rnd=.3, blend=.012):
    """Flat piece with an uneven outline: melted discs (x, z, r)."""
    return grp(n, [cyl(f"{n}{i}", [x, y+h/2, z], r+grow, h, c, round=rnd, blend=blend if i else 0) for i, (x, z, r) in enumerate(discs)])
def veins(body, y, c, *lines, r=.0022):
    spots = [ball(f"v{i}_{j}", [(x+u)/2, y, (z+v)/2], [math.hypot(u-x, v-z)+.004, .012, 2*r], c, rotate=[0, -math.degrees(math.atan2(v-z, u-x)), 0])
             for i, p in enumerate(lines) for j, ((x, z), (u, v)) in enumerate(zip(p, p[1:]))]
    return [patches("marbling", body, spots, c, rise=.0004, blend=0)]
def grill(y, xs, c, w=.0075, d=.009, long=.3, turn=38):
    """Grill stripes cut into the top face at height y."""
    return [box(f"grill{i}", [x, y, 0], [w, d, long], c, mode="sub", rotate=[0, turn, 0], round=.3) for i, x in enumerate(xs)]

def beef(cooked):
    meat, fat, sear = ("#8a4526", "#d69a4e", "#3a1c0e") if cooked else ("#c22f3d", "#f6e6d2", "")
    h = .030
    eye = [(-.040, .002, .046), (.008, -.004, .050), (.048, .008, .034), (-.062, .016, .026), (.030, .018, .034)]
    s = [slab("fat", [(x-.002, z+.008, r) for x, z, r in eye], h-.003, fat, grow=.002), slab("meat", eye, h, meat)]
    if cooked: s += grill(h, (-.062, -.024, .016, .056), sear)
    else: s += veins([s[1]], h, "#f4cfc6", [(-.072, .018), (-.052, .006), (-.040, .020), (-.024, .022)], [(.020, .040), (.028, .022), (.048, .016), (.066, .020)], [(.022, -.030), (.040, -.014), (.038, .000)], [(-.048, -.022), (-.034, -.008), (-.040, .004)])
    bc = "#e9d6ae" if cooked else "#f4ead6"
    bone = [spl("bar", [(-.066, h-.005, -.036, .0075), (-.030, h-.003, -.047, .0065), (.012, h-.003, -.049, .0065), (.050, h-.004, -.038, .0085)], bc, blend=.003),
            spl("stem", [(-.006, h-.003, -.047, .0070), (-.008, h-.003, -.020, .0055), (-.004, h-.004, .016, .0045)], bc, blend=.006)]
    w = ("steak", ["beef steak", "grilled steak", "t-bone"], "Cooked T-bone steak: browned, with cut grill stripes, golden fat rim.") if cooked else ("steak", ["raw beef", "raw steak", "beef", "t-bone"], "Raw T-bone steak: red with white fat rim and marbling; twin of the cooked steak.")
    return food(*w, ("Beef", "beef", s, .55), ("Bone", "bone", bone, .45))

def pork(cooked):
    meat, fat, sear = ("#c17c3c", "#e6b566", "#5a2c10") if cooked else ("#ee9b9a", "#fbeadb", "")
    h = .028
    eye = [(-.028, .000, .040), (.012, -.006, .044), (.040, .012, .028), (-.040, .022, .022)]
    s = [slab("fat", [(x-.007, z+.008, r) for x, z, r in eye], h-.003, fat, grow=.002), slab("meat", eye, h, meat)]
    if cooked: s += grill(h, (-.042, -.006, .032), sear)
    else: s += veins([s[1]], h, "#fbe0d9", [(-.050, .006), (-.030, -.006), (-.012, .004), (.004, -.004)], [(.014, .024), (.028, .010), (.046, .012)])
    bc = "#ecd9b2" if cooked else "#f5ecda"
    bone = [spl("rib", [(.070, h*.55, .046, .0085), (.064, h*.6, .010, .0085), (.048, h*.62, -.030, .009), (.014, h*.62, -.052, .0095), (-.024, h*.6, -.054, .011)], bc)]
    w = ("pork_chop", ["pork chop", "roast pork", "pork cutlet", "pork"], "Browned pork chop with grill stripes, golden fat rim and curved rib bone.") if cooked else ("pork_chop", ["raw pork chop", "raw pork", "pork chop"], "Raw pork chop: pink with a pale fat rim and curved rib bone; twin of the cooked chop.")
    return food(*w, ("Pork", "pork", s, .55), ("Bone", "bone", bone, .45))

def lamb(cooked):
    meat, fat, sear = ("#8b4628", "#dba458", "#3c1b0c") if cooked else ("#c6434f", "#f7e9d6", "")
    h = .030
    eye = [(0, .036, .027), (.006, .024, .022), (-.006, .046, .018)]
    s = [slab("fat", [(x-.005, z+.002, r) for x, z, r in eye], h-.004, fat, grow=.004), slab("meat", eye, h, meat),
         slab("tail_fat", [(.004, .004, .010), (.002, -.012, .007)], h*.7, fat, y=.002)]
    if cooked: s += grill(h, (-.012, .020), sear, w=.006, long=.09, turn=55) + grill(h, (.044,), sear, w=.006, long=.09, turn=55)
    else: s += veins([s[1]], h, "#f6d0c8", [(-.014, .030), (-.002, .036), (.006, .050)], [(.008, .022), (.018, .034)], r=.0016)
    bc = "#ebd6ac" if cooked else "#f5ecda"
    bone = [spl("shaft", [(.004, .014, .018, .0085), (.004, .014, -.020, .0065), (-.002, .014, -.052, .0062), (-.008, .014, -.070, .0075)], bc),
            ball("knob", [-.009, .014, -.072], [.019, .016, .018], bc, blend=.004)]
    w = ("lamb_chop", ["lamb chop", "lamb cutlet", "lamb"], "Cooked lamb chop: small round browned eye with grill stripes on a long clean bone.") if cooked else ("lamb_chop", ["raw lamb chop", "raw lamb", "lamb chop"], "Raw lamb chop: small round red eye with pale fat on a long bone; twin of the cooked chop.")
    return food(*w, ("Lamb", "lamb", s, .55), ("Bone", "bone", bone, .45))

def venison(cooked):
    c, cut, streak = ("#6a3019", "#b45a46", "#8a4a22") if cooked else ("#a82a40", "#d0506a", "#f3ded6")
    ry, rz, half = (.046, .062, .100) if cooked else (.030, .060, .092)
    body = [ball("loaf", [0, ry-.003, 0], [.236 if cooked else .22, 2*ry, 2*rz], c), ball("end_l", [-.052, ry-.004, .004], [.13, 1.9*ry, 1.9*rz], c, blend=.02), ball("end_r", [.050, ry-.005, -.004], [.13, 1.82*ry, 1.82*rz], c, blend=.02)]
    ends = [box("slice_l", [-half-.05, ry, 0], [.1, .3, .3], cut, mode="sub"), box("slice_r", [half+.05, ry, 0], [.1, .3, .3], cut, mode="sub")]
    floor = box("floor", [0, -.05, 0], [.4, .1, .4], c, mode="sub")
    if cooked:
        ties = grp("ties", [grp("cord", [box("band", [x, ry, 0], [.0055, .3, .3], "#e2cc9a") for x in (-.062, -.021, .021, .062)]), grp("skin", inflate(body, .0028, "#e2cc9a"), mode="intersect")])
        s = [*body, ties, *ends, floor]
        # the sliced end: a brown crust ring round a rosy middle
        for sx in (-1, 1):
            s += [ball(f"rose{sx}", [sx*(half-.002), ry-.002, 0], [.007, ry*1.25, rz*1.3], "#c26a58")]
        w = ("roast_venison", ["venison roast", "roast", "roast meat"], "Dark tied venison roast with sliced rosy ends and pale string.")
    else:
        fatcap = patches("silverskin", body, [spl("a", [(-.09, 2*ry, -.022, .007), (-.02, 2*ry, -.006, .006), (.05, 2*ry, -.022, .004), (.095, 2*ry-.008, -.014, .006)], streak), spl("b", [(-.06, 2*ry-.004, .030, .004), (0, 2*ry, .022, .0045), (.07, 2*ry-.006, .034, .003)], streak)], streak, rise=.0012, blend=0)
        s = [*body, fatcap, *ends, floor]
        w = ("venison", ["raw venison", "venison steak", "deer meat", "raw deer meat"], "Raw venison loin: deep red, pale silverskin streaks, cleanly cut ends; twin of the roast.")
    return food(*w, ("Venison", "venison", s, .55))

def meat(cooked):
    c, cut, fat = ("#85441f", "#c9805a", "#d79c50") if cooked else ("#c73a46", "#ee7078", "#f8e8d6")
    body = [box("block", [0, .029, 0], [.142, .058, .098], c, round=.7), ball("hump", [-.022, .038, .004], [.10, .050, .092], c, blend=.016), ball("lobe", [.040, .026, .014], [.074, .050, .082], c, blend=.014)]
    cap = patches("fatcap", body, [spl("edge", [(-.056, .058, -.040, .014), (-.02, .064, -.042, .017), (.04, .056, -.040, .016), (.09, .046, -.036, .015)], fat)], fat, rise=.002, blend=0)
    s = [*body, cap, box("slice", [.110, .03, 0], [.09, .2, .2], cut, mode="sub", rotate=[0, 0, -9]), box("floor", [0, -.05, 0], [.4, .1, .4], c, mode="sub")]
    if cooked: s += [box(f"grill{i}", [x, .060, 0], [.008, .016, .2], "#391a0b", mode="sub", rotate=[0, 36, 0], round=.3) for i, x in enumerate((-.028, .006, .040))]
    else: s += veins(body, .060, "#f5d0c8", [(-.052, .022), (-.030, .006), (-.012, .016), (.006, .004)], [(.004, .034), (.018, .020), (.036, .022)], r=.0024)
    w = ("meat", ["cooked meat", "roast meat", "grilled meat"], "Plain browned chunk of meat with grill stripes, one end sliced.") if cooked else ("meat", ["raw meat", "uncooked meat"], "Raw chunk of red meat with a pale fat edge, one end sliced; twin of the cooked meat.")
    return food(*w, ("Meat", "meat", s, .55))

def chicken(cooked):
    c, brown, bc = ("#d98f30", "#a9561a", "#f0dfb8") if cooked else ("#f0bca9", "#e8a797", "#f7eedd")
    body = [ball("breast", [0, .072, -.026], [.142, .126, .196], c), ball("back", [0, .056, -.050], [.168, .108, .165], c, blend=.03), ball("vent", [0, .052, .056], [.11, .084, .09], c, blend=.03), ball("neck", [0, .056, -.126], [.075, .062, .06], c, blend=.02)]
    legs = [spl("thigh", [(.064, .050, -.012, .032), (.086, .070, .040, .040), (.076, .108, .074, .024), (.054, .146, .096, .012)], c, blend=.002, **M)]
    wings = [spl("wing", [(.084, .082, -.086, .022), (.100, .062, -.040, .022), (.092, .040, .004, .013)], c, blend=.004, **M), spl("wingtip", [(.092, .040, .004, .012), (.082, .034, -.040, .007)], c, **M)]
    tail = [ball("pope", [0, .050, .104], [.040, .030, .042], c, blend=.012)]
    s = [*body, *tail, *legs, grp("leg_skin", inflate(legs, .0006, "#b4661c" if cooked else "#e9a794")), *wings, box("floor", [0, -.05, 0], [.5, .1, .5], c, mode="sub"),
         spl("keel", [(0, .140, -.075, .004), (0, .146, -.015, .0048), (0, .130, .050, .004)], brown, mode="sub", blend=.006)]
    if cooked:
        s.append(patches("crisp", [*body], [ball("t", [0, .14, -.040], [.11, .05, .13], brown), ball("t2", [.020, .14, .006], [.07, .05, .07], brown), ball("t3", [-.02, .13, .03], [.05, .05, .05], brown)], brown, rise=.0007, blend=.02))
    bone = [spl("bone", [(.056, .140, .092, .010), (.044, .160, .108, .0085)], bc, **M), ball("knob", [.037, .166, .112], [.024, .020, .022], bc, **M), ball("knob2", [.052, .166, .110], [.021, .019, .021], bc, blend=.003, **M)]
    w = ("roast_chicken", ["roast bird", "cooked chicken", "chicken", "drumstick"], "Whole golden roast chicken lying on its back: plump breast, drumsticks up with white bone ends, folded wings, browned skin on top.") if cooked else ("chicken", ["raw chicken", "raw poultry", "plucked chicken"], "Whole plucked raw chicken, pale pink, drumsticks up, folded wings; twin of the roast.")
    return food(*w, ("Poultry", "poultry", s, .4 if cooked else .5), ("Bone_drumsticks", "bone", bone, .45))

def sashimi():
    c, w = "#ff8450", "#ffe0c8"
    s = []
    for i, x in enumerate((-.025, 0, .025)):
        body = [box(f"slice{i}", [x, .0125, 0], [.036, .011, .050], c, round=.45, rotate=[0, 0, -26])]
        s += [*body, patches(f"lines{i}", body, [box("l", [x, .02, z], [.07, .05, .0035], w, rotate=[0, 32, 0]) for z in (-.015, 0, .015)], w, rise=.0005, blend=0)]
    return food("sashimi", ["raw fish", "fish fillet", "salmon slice", "salmon"], "Sashimi: three leaning slices of raw salmon with pale fat stripes.", ("Fish", "fish", s, .35))

def grilled_fish():
    c, dark, flesh, belly = "#c8792a", "#6e3812", "#f5e2bd", "#e6b665"
    body = [ball("trunk", [0, .021, .020], [.078, .042, .180], c), ball("front", [0, .021, .072], [.068, .038, .110], c, blend=.015), spl("stalk", [(0, .018, -.040, .020), (0, .014, -.092, .011)], c, blend=.012)]
    fins = [ball("tail", [.017, .008, -.114], [.024, .013, .060], dark, rotate=[0, -32, 0], blend=.006, **M), ball("web", [0, .008, -.100], [.030, .012, .030], dark, blend=.006),
            ball("dorsal", [-.035, .012, .000], [.022, .010, .085], dark), ball("ventral", [.034, .010, .000], [.018, .009, .045], dark)]
    cuts = [box(f"score{i}", [0, .045, z], [.070, .018, .008], flesh, mode="sub", rotate=[0, 32, 0], round=.4) for i, z in enumerate((-.030, .000, .030))]
    head = [cyl("gill", [0, .03, .098], .032, .06, dark, mode="seam", blend=.0018),
            cyl("eyewhite", [.006, .0355, .092], .0115, .009, flesh, round=.3), cyl("pupil", [.006, .040, .092], .0068, .005, "#2a1a10", round=.3),
            box("mouth", [0, .022, .128], [.04, .0032, .012], dark, mode="sub")]
    s = [*body, *fins, patches("belly", body, [ball("b", [.045, .02, .02], [.05, .06, .17], belly)], belly, rise=.0006, blend=0), *cuts, *head, box("floor", [0, -.05, 0], [.3, .1, .4], c, mode="sub")]
    return food("fish", ["grilled fish", "cooked fish", "fried fish"], "Whole grilled fish lying on its side: golden skin, three score cuts showing pale flesh, forked tail, eye and gill.", ("Fish", "fish", s, .45))

def sushi():
    rice, nori, salmon, tuna, stripe = "#f8f4e8", "#1f3326", "#f4713c", "#c4283c", "#fbd2b6"
    r, f = [], []
    for i, (x, top) in enumerate(((-.038, salmon), (0, tuna))):
        r += [box(f"rice{i}", [x, .015, 0], [.035, .030, .068], rice, round=.8)]
        r += [ball(f"grain{i}{j}", [x+sx, y, z], [.008, .006, .011], rice) for j, (sx, y, z) in enumerate(((.0165, .010, .020), (.0165, .014, -.012), (-.0165, .011, .004), (-.008, .012, .032), (.008, .008, .033), (.0165, .007, .004), (-.0165, .014, -.022)))]
        body = [box(f"top{i}", [x, .033, 0], [.040, .014, .084], top, round=.75), ball(f"arch{i}", [x, .034, 0], [.038, .016, .064], top, blend=.008)]
        f += [*body, patches(f"lines{i}", body, [box("l", [x, .045, z], [.06, .03, .0042], stripe, rotate=[0, 30, 0]) for z in (-.024, -.004, .016, .036)], stripe if top == salmon else "#e4697a", rise=.0005, blend=0)]
    x = .043
    seaweed = [hoop("nori", 0, .033, .027, .023, nori)]
    seaweed[0]["at"] = [x, 0, 0]
    r += [cyl("maki_rice", [x, .0155, 0], .0242, .031, rice, round=.1)] + [ball(f"mg{j}", [x+a, .031, b], [.009, .006, .009], rice) for j, (a, b) in enumerate(((.014, .004), (.006, .015), (-.010, .012), (-.015, -.002), (-.006, -.015), (.010, -.012)))]
    f += [box("filling", [x-.004, .0185, 0], [.012, .032, .014], salmon, round=.25), box("filling2", [x+.0055, .018, .002], [.008, .031, .010], "#e9b82c", round=.25)]
    return food("sushi", ["nigiri", "maki", "sushi roll"], "Three pieces of sushi: salmon nigiri, tuna nigiri and one maki roll.", ("Rice", "rice", r, .7), ("Fish", "fish", f, .35), ("Seaweed", "seaweed", seaweed, .5))

def rice_bowl():
    b, blue, rice = "#f4f6f4", "#2f5fae", "#fbf8ee"
    bowl = [lathe("outer", [0, .033, 0], [[.028, -.033], [.030, -.024], [.050, -.012], [.062, .012], [.066, .033]], b),
            hoop("band", .047, .056, .0668, .058, blue), hoop("foot_line", .006, .010, .0318, .026, blue),
            lathe("inner", [0, .043, 0], [[.030, -.028], [.052, -.008], [.060, .016], [.062, .030]], b, mode="sub")]
    heap = [lathe("heap", [0, .064, 0], [[.040, -.036], [.058, -.006], [.0575, .002], [.048, .018], [.030, .030], [.0, .036]], rice)]
    import math
    grains = []
    for ringr, y, n, off in ((.052, .074, 13, 0), (.040, .087, 10, .3), (.026, .0955, 7, 0), (.010, .0995, 3, .6)):
        for j in range(n):
            a = 2*math.pi*j/n+off
            grains.append(ball(f"g{y}_{j}", [ringr*math.cos(a), y, ringr*math.sin(a)], [.0125, .0075, .0075], rice, rotate=[0, (j*67) % 180, 12]))
    return food("rice_bowl", ["rice", "bowl of rice", "cooked rice"], "White china bowl with a blue band, heaped with white rice.", ("Rice", "rice", [*heap, *grains], .75), ("Porcelain_bowl", "porcelain", bowl, .2))

TYPES = {"raw_steak": lambda: beef(False), "steak": lambda: beef(True), "raw_pork_chop": lambda: pork(False), "pork_chop": lambda: pork(True),
         "raw_lamb_chop": lambda: lamb(False), "lamb_chop": lambda: lamb(True), "raw_venison": lambda: venison(False), "roast_venison": lambda: venison(True),
         "raw_chicken": lambda: chicken(False), "roast_chicken": lambda: chicken(True), "sashimi": sashimi, "grilled_fish": grilled_fish,
         "raw_meat": lambda: meat(False), "cooked_meat": lambda: meat(True), "sushi": sushi, "rice_bowl": rice_bowl}
def said(t, f):
    """raw / cooked on the meat and fish layers."""
    about, tg, layers = f()
    for l in tg["layers"].values():
        if l["material"] in ("beef", "pork", "lamb", "venison", "poultry", "fish", "meat"):
            l["condition"] = ["cooked" if t in ("steak", "pork_chop", "lamb_chop", "roast_venison", "roast_chicken", "grilled_fish", "cooked_meat") else "raw"]
    return about, tg, layers
TYPES = {t: (lambda t=t, f=f: said(t, f)) for t, f in TYPES.items()}
if __name__ == "__main__": write(TYPES, sys.argv[1:], pack="food/props/food")
