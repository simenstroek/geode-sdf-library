"""Grow sheet 21, rows 5 and 6: pets at play, pet things, farm things, insects and animal rugs, all life size.
Animals: the sitting and standing builders and heads of ev_03.py / beasts.py. python tools/designs/gr_21c.py [id ...]"""
import math, pathlib, random, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
from grow_kit import *
import ev_03 as a3
import ev_10 as car
from animal_kit import A, R, patch, patches, Hide, Head, inflate, unit, mark, look, front, side
from beasts import euler, curve
from sdfkit import S, lin
OUT.clear()

def ab(n, at, d, c, blend=0, **k): return ball(n, R(at), R(d if isinstance(d, (list, tuple)) else [d]*3), c, blend=blend, **k)
def V(v): return np.asarray(v, float)
import numpy as np
def ell(n, at, size, c, rnd=.4, blend=0, **k):
    """Flat elliptical slab."""
    return S("cylinder", n, P(*at), P(*size), c, round=rnd, blend=blend, **k)

def eul(M):
    if abs(M[2, 0]) > .9999: return P(math.degrees(math.atan2(-M[1, 2], M[1, 1])), -90*np.sign(M[2, 0]), 0)
    return euler(M)
def strap(n, pts, across, w, t, c, rnd=.5, **k):
    """Flat band along points; across: the direction of its width (one vector, or a function of the middle point)."""
    out = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); m = (a+b)/2; z = b-a; L_ = np.linalg.norm(z)
        if L_ < 1e-5: continue
        z = z/L_; x = V(across(m) if callable(across) else across); x = x-z*(x@z)
        if np.linalg.norm(x) < .2: x = np.cross((0, 1, 0), z)
        x = x/np.linalg.norm(x); y = np.cross(z, x)
        out.append(box(f"{n}{i}", R(m), P(w, t, L_+t*.9), c, round=rnd, rotate=eul(np.column_stack([x, y, z]))))
    return grp(n, out, **k)
def arc(centre, u, v, a0, a1, m):
    """Points centre + u cos a + v sin a, a from a0 to a1 degrees."""
    c, u, v = V(centre), V(u), V(v)
    return [tuple(c+u*math.cos(math.radians(a0+(a1-a0)*i/m))+v*math.sin(math.radians(a0+(a1-a0)*i/m))) for i in range(m+1)]

def moved(layers, at):
    return [{**l, "shapes": [grp(l["name"]+"_at", l["shapes"], at=P(*at))]} for l in layers]

# ====================================================================== the dog (a jack russell) and the cat
DW, DT, DP = "#f6f2e8", "#c98a45", "#d98a86"
def dog_head_():
    mr = (.155, .10)
    h = a3.pet_head(DW, DW, .96, mr, -.10, (.62, .54, .54), cheek=1.0,
                    spots=[(DT, [patch("eye_l", (.25, .13, .34), (.34, .44, .52)), patch("eye_r", (-.25, .13, .34), (.34, .44, .52)), patch("back_head", (0, .12, .02), (.60, .40, .30))])])
    a3.face(h, (.15, .075, .48), .070, .062, 20, "#4a2a12", .96, mr, -.10, ns=(.16, .11, .10))
    for sg in (1, -1):
        h.coat.append(spl(f"ear{sg}", [(sg*.20, .20, .20, .11), (sg*.34, .34, .24, .085), (sg*.43, .25, .36, .055), (sg*.44, .13, .43, .02)], DT, .02))
    h.coat.append(spl("tongue", [(0, -.235, .78, .04), (0, -.285, .84, .048), (0, -.335, .83, .032)], "#d4706e", .008))
    return h

def collar(at, rad_, tilt, c="#9c4632"):
    ring_ = grp("collar", [torus("band", [0, 0, 0], rad_, .011, c)], at=P(*at), rotate=[tilt, 0, 0])
    tag = cyl("tag", [at[0], at[1]-rad_*math.sin(math.radians(tilt))-.014, at[2]+rad_*math.cos(math.radians(tilt))+.008], .013, .006, "#d9b24a", axis="z", round=.3)
    return ring_, tag

def dog_layers(core, coat, hd, horn, collar_, thick=.012, prefix=""):
    ring_, tag = collar_
    Ls = [layer("Meat", "meat", inflate(core, -thick, "#a8443c"), rough=.6), layer("Fur", "fur", [grp("coat", [*coat, *hd["coat"]])], hollow=True, rough=.85),
          layer("Eyes", "obsidian", hd["eyes"]), layer("Leather_collar", "leather", [ring_]), layer("Brass_tag", "brass", [tag])]
    if horn or hd["horn"]: Ls.append(layer("Horn", "horn", [*horn, *hd["horn"]]))
    return Ls

def dog_standing():
    H, L = .30, .34
    b, nk = a3.quad(H, L, .47, .076, .025, DW, head=(1.27, .46), nr=.046, step=.14, chest=.86)
    hd = dog_head_().place((0, 1.33*H, .43*L), (6, 0, 0), .17, .02)
    under = [*b.coat, *nk]
    spots = patches("tan", under, [patch("flank", (.07, .27, -.04), (.09, .13, .13)), patch("rump", (-.05, .29, -.13), (.14, .12, .15)), patch("saddle", (-.075, .24, .01), (.07, .12, .11))], DT, .0035, blend=.01, only=("barrel", "topline", "belly", "hl_"))
    tl = [spl("tail", [(0, .265, -.145, .022), (0, .33, -.20, .019), (0, .40, -.205, .016), (0, .435, -.165, .010)], DW, .01), spl("tail_tan", [(0, .27, -.155, .024), (0, .32, -.195, .022)], DT, .006)]
    return b.core, [*under, *tl, spots], hd, b.horn, collar((0, .31, .122), .050, 26)

def dog_sitting(s):
    core, coat, horn = a3.sit(s, DW, DW, legr=1.0, g=.95)
    hd = dog_head_().place((0, 1.19*s, .02*s), (6, 0, 0), .54*s, .03*s)
    spots = patches("tan", core, [patch("back", (.14*s, .62*s, -.22*s), (.30*s, .42*s, .30*s))], DT, .004, blend=.01)
    ring_ = collar((0, .93*s, .075*s), .140*s, 14)
    return core, [*coat, spots], hd, horn, ring_

# ====================================================================== cat in a box
@piece("cat_in_a_box")
def cat_in_a_box():
    # moving box 38 x 32 cm, 23 cm high, flaps out; a grey-brown tabby sits in it, head and chest above the rim (43 cm to the ear tips)
    C, W, K, Pk = "#a58d6c", "#eee4d0", "#55412c", "#d98a86"
    s = .33; core, coat, horn = a3.sit(s, C, W, pc=W, legr=1.0, g=.98)
    h = a3.pet_head(C, W, .76, (.15, .095), -.11, (.76, .60, .56), cheek=1.15, chin=W)
    a3.face(h, (.17, .06, .48), .095, .085, 18, "#a8a43a", .76, (.15, .095), -.11, nose=Pk, ns=(.11, .075, .07), pupil=(.36, .72))
    a3.pointed(h, C, Pk, x=.25, y=.22, z=.20, l=.33, w=.33, out=26)
    top = look((0, .1, .3), 0, 40); ck = look((.2, -.05, .25), 65, 0)
    h.coat += [mark("brow_mid", h.F, top, [(0, -.06), (0, .04), (0, .15)], [0, .030, 0], K, .012), mark("brow_side", h.F, top, [(.09, -.04), (.12, .05), (.13, .15)], [0, .028, 0], K, .012, mirror="x"),
               *[mark(f"cheek{i}", h.F, ck, [(-.08, y), (.04, y-.02), (.17, y-.01)], [0, .028, 0], K, .012, mirror="x") for i, y in enumerate((.04, -.09))]]
    hd = h.place((0, 1.20*s, .0), (4, 0, 0), .63*s, .015)
    F = Hide(coat); tw = front
    st = [mark(f"chest{i}", F, tw, [((-.20)*s, (y-.03)*s), (0, (y-.07)*s), (.20*s, (y-.03)*s)], [0, .022*s, 0], K, .005*s) for i, y in enumerate((.90, .76))]
    st += [mark(f"arm{i}", F, front, [((.10)*s, y*s), (.155*s, (y-.02)*s), (.22*s, y*s)], [0, .022*s, 0], K, .005*s, mirror="x") for i, y in enumerate((.66, .50))]
    cat = [layer("Meat", "meat", inflate(core, -.012, "#a8443c"), rough=.6), layer("Fur", "fur", [grp("coat", [*coat, *hd["coat"], *st])], hollow=True, rough=.85), layer("Eyes", "obsidian", hd["eyes"]), layer("Horn", "horn", horn)]
    # cat shifted a little back inside the box
    cat = moved([l for l in cat if l["shapes"]], (0, .012, .02))
    BC, BI, BF = "#c69a64", "#a97f4e", "#d3aa74"
    W_, D_, Hb = .40, .34, .23
    case = [bx("case", -W_/2, W_/2, 0, Hb, -D_/2, D_/2, BC, round=.03), bx("inside", -W_/2+.008, W_/2-.008, .008, Hb+.1, -D_/2+.008, D_/2-.008, BI, mode="sub"),
            bx("seam", -.002, .002, -.01, .05, D_/2-.002, D_/2+.01, BI, mode="sub")]
    flaps = [grp("flap_f", [bx("p", -W_/2+.004, W_/2-.004, -.004, .004, 0, .125, BF)], at=[0, Hb-.003, D_/2-.004], rotate=[24, 0, 0]),
             grp("flap_b", [bx("p", -W_/2+.004, W_/2-.004, -.004, .004, -.125, 0, BF)], at=[0, Hb-.003, -D_/2+.004], rotate=[38, 0, 0]),
             grp("flap_r", [bx("p", 0, .12, -.004, .004, -D_/2+.004, D_/2-.004, BF)], at=[W_/2-.004, Hb-.003, 0], rotate=[0, 0, 28]),
             grp("flap_l", [bx("p", -.12, 0, -.004, .004, -D_/2+.004, D_/2-.004, BF)], at=[-W_/2+.004, Hb-.003, 0], rotate=[0, 0, -28])]
    return ("Grey-brown tabby cat sitting in an open cardboard box, head and chest above the rim, four flaps folded out",
            [*cat, layer("Cardboard", "cardboard", case), layer("Cardboard_flaps", "cardboard", flaps)],
            {"is": "cat", "aka": ["cat in a box", "boxed cat", "kitty in a box"], "sockets": {"head": {"takes": "head", "at": [0, .42, .03], "size": .14}}, "setting": ["home"], "parts": {"flaps": part(["Cardboard_flaps"], "hinge", [0, Hb, D_/2], [1, 0, 0])}})

# ====================================================================== dog in a ride-on car
@piece("dog_in_a_car")
def dog_in_a_car():
    # child's ride-on convertible 1.1 m long, 64 cm wide; a jack russell sits at the wheel
    C, C2, DK, SIL = "#e0d0ae", "#cdbb96", "#3b3d42", "#cdd3d8"
    body = [bx("tub", -.29, .29, .085, .37, -.54, .50, C, round=.5, blend=0), ball("hood", [0, .33, .30], [.55, .19, .44], C, blend=.06), bx("boot", -.27, .27, .30, .40, -.53, -.27, C, round=.55, blend=.05),
            bx("cockpit", -.235, .235, .15, .7, -.34, .14, C2, mode="sub", round=.12, blend=.012)]
    body += [grp("arches", [cyl("a", [.31, .11, .34], .135, .15, DK, axis="x"), cyl("a2", [.31, .11, -.34], .135, .15, DK, axis="x")], mode="sub", mirror="x")]
    body += [grp("doors", [bx("g1", .284, .31, .15, .35, .075, .081, C2), bx("g2", .284, .31, .15, .35, -.225, -.219, C2), bx("g3", .284, .31, .15, .156, -.225, .081, C2)], mode="seam", blend=.004, mirror="x"),
             bx("handle", .285, .302, .30, .315, -.185, -.135, SIL, round=.6, mirror="x"),
             bx("grille_hole", -.105, .105, .17, .265, .475, .53, DK, mode="sub", round=.3)]
    screen = [bent("frame", [(.235, .39, .14), (.21, .515, .085), (-.21, .515, .085), (-.235, .39, .14)], .014, C, f=.05)]
    mirrors = [rod("stalk", (.26, .37, .16), (.33, .40, .15), .011, C, mirror="x"), ball("mirror", [.335, .41, .15], [.045, .055, .07], C, mirror="x")]
    trim = [bx("bar", -.10, .10, .19 + i*.025, .20 + i*.025, .478, .497, SIL, round=.3) for i in range(3)] + [rod("axle_f", (-.28, .11, .34), (.28, .11, .34), .016, DK), rod("axle_r", (-.28, .11, -.34), (.28, .11, -.34), .016, DK)]
    trim += [bx("floor_under", -.2, .2, .07, .10, -.4, .4, DK, round=.3), bx("intake", -.2, .2, .115, .15, .475, .502, DK, round=.4)]
    lamps = [ball("headlamp", [.18, .275, .492], [.13, .07, .06], "#f4f6f2", mirror="x"), ball("tail_lamp", [.19, .285, -.535], [.09, .06, .045], "#c8352c", mirror="x")]
    seats = [bx("seat_l", -.215, -.015, .13, .19, -.30, -.06, DK, round=.5), bx("seat_r", .015, .215, .13, .19, -.30, -.06, DK, round=.5),
             grp("back_r", [bx("b", -.095, .095, -.02, .25, -.035, .025, DK, round=.55), bx("headrest", -.06, .06, .27, .345, -.035, .02, DK, round=.6, blend=0), rod("neck", (0, .23, -.008), (0, .28, -.008), .012, DK)], at=[.12, .19, -.31], rotate=[-12, 0, 0]),
             bx("back_l", -.215, -.025, .17, .34, -.345, -.29, DK, round=.55)]
    wheel_ = [grp("column", [rod("col", (-.11, .24, .14), (-.11, .345, .05), .014, DK)]), grp("rim", [torus("r", [0, 0, 0], .068, .012, DK), rod("sp", (-.065, 0, 0), (.065, 0, 0), .008, DK), rod("sp2", (0, 0, -.065), (0, 0, .0), .008, DK)], at=[-.11, .35, .045], rotate=[-48, 0, 0])]
    tyres, parts, Ls = {}, {}, []
    for i, (x, z) in enumerate(((.29, .34), (-.29, .34), (.29, -.34), (-.29, -.34)), 1):
        t, r = car.wheel(x, .11, z, .11, .085, SIL, 5)
        Ls += [layer(f"Rubber_wheel_{i}", "rubber", t, hollow=True), layer(f"Steel_wheel_{i}", "steel", r)]
        parts[f"wheel_{i}"] = part([f"Rubber_wheel_{i}", f"Steel_wheel_{i}"], "spin", [x, .11, z], [1, 0, 0])
    core, coat, hd, horn, col = dog_sitting(.37)
    dog = moved(dog_layers(core, coat, hd, horn, col), (-.11, .17, -.14))
    return ("Small dog sitting at the wheel of a beige ride-on convertible with round headlamps, two dark seats and four silver wheels",
            [*dog, layer("Plastic", "plastic", [*body, *screen, *mirrors], hollow=True), layer("Plastic_dark", "plastic", [*seats, *wheel_]), layer("Steel", "steel", trim), layer("Plastic_lamps", "plastic", lamps, rough=.15), *Ls],
            {"is": "dog", "aka": ["dog in a car", "driving dog", "puppy in a car"], "parts": parts, "sockets": {"head": {"takes": "head", "at": [-.11, .62, -.12], "size": .12}}, "setting": ["home", "street"]})

# ====================================================================== dog on a skateboard
@piece("dog_on_a_skateboard")
def dog_on_a_skateboard():
    # skateboard 80 x 21 cm, top at 10 cm; a jack russell stands on it, curled tail up
    WD, GR, ST, WH = "#c4925a", "#3a3838", "#b9c1c9", "#dcae68"
    def deck(n, y, t, w, c, dz=0):
        return grp(n, [bx("mid", -w, w, y, y+t, -.28, .28, c),
                       grp("nose", [bx("p", -w, w, -t/2, t/2, -.005, .065, c), cyl("tip", [0, 0, .062], w, t, c)], at=[0, y+t/2, .278], rotate=[-17, 0, 0]),
                       grp("tail", [bx("p", -w, w, -t/2, t/2, -.065, .005, c), cyl("tip", [0, 0, -.062], w, t, c)], at=[0, y+t/2, -.278], rotate=[17, 0, 0])])
    wood = [deck("deck", .085, .018, .11, WD)]
    grip = [deck("grip", .100, .007, .100, GR)]
    trucks, Ls, parts = [], [], {}
    for i, z in enumerate((.22, -.22)):
        trucks += [bx(f"base{i}", -.04, .04, .07, .087, z-.045, z+.045, ST), bx(f"neck{i}", -.025, .025, .035, .075, z-.018, z+.018, ST), rod(f"axle{i}", (-.11, .033, z), (.11, .033, z), .010, ST)]
        for j, sx in enumerate((1, -1)):
            n = 2*i+j+1
            Ls.append(layer(f"Plastic_wheel_{n}", "plastic", [cyl("w", [sx*.112, .033, z], .033, .045, WH, axis="x", round=.35), cyl("cap", [sx*.136, .033, z], .013, .008, ST, axis="x")]))
            parts[f"wheel_{n}"] = part([f"Plastic_wheel_{n}"], "spin", [sx*.112, .033, z], [1, 0, 0])
    core, coat, hd, horn, col = dog_standing()
    dog = moved(dog_layers(core, coat, hd, horn, col), (0, .104, 0))
    return ("Jack russell dog standing on a skateboard: white with tan patches, red collar, curled tail; wooden deck with black grip and four wheels",
            [*dog, layer("Wood", "lumber", wood), layer("Rubber_grip", "rubber", grip), layer("Steel", "steel", trucks), *Ls],
            {"is": "dog", "aka": ["dog on a skateboard", "skateboarding dog", "skater dog"], "parts": parts, "sockets": {"head": {"takes": "head", "at": [0, .53, .16], "size": .11}}, "setting": ["street", "home"]})

# ====================================================================== pet carrier
@piece("pet_carrier")
def pet_carrier():
    # plastic pet carrier 36 wide, 36 high, 54 cm long; wire door at the front, vent slots at the sides
    LO, UP_, DK, ST = "#63676e", "#ded5bf", "#44474d", "#c3c9ce"
    def shellbox(n, y0, y1, w, c, keep):
        return grp(n, [bx("o", -w, w, .012, .33, -.27, .27, c, round=.34), bx("i", -w+.014, w-.014, .028, .314, -.256, .256, DK, mode="sub", round=.3),
                       bx("keep", -1, 1, y0, y1, -1, 1, c, mode="intersect"), *keep])
    door_hole = lambda: bx("doorway", -.118, .118, .055, .268, .2, .35, DK, mode="sub", round=.2)
    slots = lambda y0, y1, z0, step, m: grp("slots", [bx("s", -.3, .3, y0, y1, z0, z0+.014, DK, mode="sub", round=.5, repeat=lin(1, 1, m, 0, 0, step))], mode="sub")
    lower = [shellbox("low", 0, .165, .172, LO, [door_hole(), bx("s", -.3, .3, .075, .135, -.196, -.182, DK, mode="sub", round=.5), bx("s2", -.3, .3, .075, .135, -.156, -.142, DK, mode="sub", round=.5), bx("s3", -.3, .3, .075, .135, -.116, -.102, DK, mode="sub", round=.5)]),
             bx("foot", .08, .14, 0, .02, .16, .22, LO, round=.3, mirror="x"), bx("foot2", .08, .14, 0, .02, -.22, -.16, LO, round=.3, mirror="x")]
    upper = [shellbox("up", .171, .4, .168, UP_, [door_hole()] + [bx(f"slot{i}", -.3, .3, .20, .285, -.20+i*.036, -.183+i*.036, DK, mode="sub", round=.5) for i in range(10)]
             + [bx("back_slot", -.085, .085, .20+i*.028, .214+i*.028, -.3, -.2, DK, mode="sub", round=.5) for i in range(3)])]
    rim = [grp("lip", [bx("o", -.182, .182, .154, .186, -.28, .28, UP_, round=.45), bx("i", -.156, .156, .1, .25, -.254, .254, DK, mode="sub", round=.3), door_hole()]),
           grp("door_frame", [bx("o", -.138, .138, .038, .288, .255, .276, UP_, round=.2), bx("i", -.116, .116, .058, .266, .2, .3, DK, mode="sub", round=.2)])]
    latches = [bx("latch", .174, .194, .135, .205, .08, .125, DK, round=.3, mirror="x"), bx("latch2", .174, .194, .135, .205, -.14, -.095, DK, round=.3, mirror="x")]
    handle = [bent("h", [(0, .322, .10), (0, .372, .065), (0, .372, -.065), (0, .322, -.10)], .016, DK, f=.035), bx("h_base", -.035, .035, .318, .338, .075, .125, DK, round=.4), bx("h_base2", -.035, .035, .318, .338, -.125, -.075, DK, round=.4)]
    z = .272
    door = [bx("fl", -.120, -.106, .052, .272, z-.006, z+.008, ST), bx("fr", .106, .120, .052, .272, z-.006, z+.008, ST), bx("fb", -.12, .12, .052, .066, z-.006, z+.008, ST), bx("ft", -.12, .12, .258, .272, z-.006, z+.008, ST)]
    door += [rod(f"v{i}", (x, .06, z), (x, .265, z), .0045, ST) for i, x in enumerate((-.070, -.035, 0, .035, .070))]
    door += [rod(f"hz{i}", (-.11, y, z+.004), (.11, y, z+.004), .0045, ST) for i, y in enumerate((.10, .14, .18, .22))]
    door += [bx("catch", .085, .128, .14, .185, z, z+.016, DK, round=.4)]
    return ("Pet carrier: beige top and grey base with rounded corners, barred front door, vent slots, carry handle on top",
            [layer("Plastic_base", "plastic", lower, hollow=True), layer("Plastic", "plastic", upper+rim, hollow=True), layer("Plastic_dark", "plastic", latches+handle), layer("Steel_door", "steel", door)],
            {"mount": "surface", "setting": ["home"], "parts": {"door": part(["Steel_door"], "hinge", [-.115, .16, z], [0, 1, 0])}})

# ====================================================================== dog toy
@piece("dog_toy")
def dog_toy():
    # rubber chew bone 18 cm and a knotted rope tug 30 cm, lying together
    TAN = "#c98f4f"
    bone = grp("bone", [rod("shaft", (-.055, .026, 0), (.055, .026, 0), .018, TAN, blend=0)] +
               [ball(f"e{i}", [sx*.068, .027, sz*.022], [.05, .052, .05], TAN, blend=.018) for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))] +
               [box(f"rib{i}", [x, .046, 0], [.008, .012, .05], TAN, round=.5, rotate=[0, 30, 0], mode="sub", blend=.004) for i, x in enumerate((-.028, 0, .028))],
               at=[-.045, 0, -.008], rotate=[0, 20, 0])
    cols = ("#e8e0cc", "#d08a48", "#7d8798")
    def strand(k, c):
        pts = []
        for i in range(13):
            x = -.095+.19*i/12; a = math.radians(i*62+k*120)
            pts.append((x, .019+.0085*math.sin(a), .0085*math.cos(a), .0095))
        return spl(f"strand{k}", pts, c, 0)
    rope = [strand(k, c) for k, c in enumerate(cols)]
    for sx in (-1, 1):
        x = sx*.095
        rope += [ball(f"knot{sx}", [x, .022, 0], [.040, .044, .046], cols[0])]
        for k, c in enumerate(cols):
            rope.append(grp(f"wrap{sx}{k}", [torus("t", [0, 0, 0], .019, .0065, c, axis="x")], at=[x+(k-1)*.010, .022, 0], rotate=[0, (k-1)*28, 0]))
        for k in range(7):
            dz = (k-3)*.012; c = cols[k % 3]; yy = .008 + .010*(k % 2)
            rope.append(spl(f"tas{sx}{k}", [(x+sx*.015, .022, dz*.2, .0075), (x+sx*.045, yy+.006, dz*.8, .0065), (x+sx*.072, yy, dz*1.35, .0058)], c, 0))
    return ("Dog toys: a tan rubber chew bone and a three-colour twisted rope with two knots and frayed ends",
            [layer("Rubber", "rubber", [bone], rough=.6), layer("Cotton", "cotton", [grp("rope", rope, at=[.02, 0, .032], rotate=[0, 30, 0])])], {"setting": ["home", "garden"]})

# ====================================================================== cat toy
@piece("cat_toy")
def cat_toy():
    # wand toy 48 cm: wooden rod, cord with a sisal ball, a feather teaser beside it
    WD, SI, CR, BR, BR2 = "#c99a62", "#c9ae7c", "#efe6d2", "#a8683c", "#6e4a32"
    a, b = V((-.12, .007, .19)), V((.14, .007, -.19))
    wand = [rod("wand", a, b, .0068, WD, .5), rod("tip", a+(b-a)*.965, b, .0095, "#a87a48", .5), rod("grip", a, a+(b-a)*.05, .009, "#a87a48", .5)]
    cord = [bent("string", [tuple(b), (.185, .006, -.14), (.165, .006, -.04), (.175, .03, .02), (.172, .09, .06)], .0042, SI, f=.04, seg=3),
            bent("end", [(.155, .008, .09), (.12, .006, .145), (.07, .006, .15), (.035, .006, .175)], .0045, SI, f=.03, seg=3), ball("end_knot", [.035, .008, .175], .016, SI)]
    sisal = [ball("core", [.17, .048, .07], .096, SI)]
    sisal += [grp(f"g{i}", [torus("t", [0, 0, 0], math.sqrt(max(.048**2-y*y, 0))+.0006, .0028, SI)], at=[.17, .048+y, .07], rotate=[0, 0, 0]) for i, y in enumerate((-.034, -.022, -.009, .004, .017, .029, .040))]
    stick = [rod("handle", (-.05, .0065, .09), (-.105, .0065, .005), .0062, BR2, .5), rod("binding", (-.101, .007, .011), (-.113, .007, -.008), .0095, "#3f3a36", .4)]
    def plume(n, base, tip, w, c, c2):
        base, tip = V(base), V(tip); d = tip-base; L_ = np.linalg.norm(d); yaw = math.degrees(math.atan2(d[0], d[2])); m = (base+tip)/2
        kids = [ball("vane", [0, 0, 0], [w, .010, L_], c), ball("root", [0, .0012, -L_*.20], [w*.86, .0115, L_*.55], c2), rod("shaft", (0, .004, -L_*.52), (0, .004, L_*.44), .0026, CR)]
        kids += [box(f"cut{i}", [sx*w*.5, 0, z*L_], [w*.55, .04, .005], c, rotate=[0, sx*48, 0], mode="sub") for i, (sx, z) in enumerate(((1, -.05), (-1, .12), (1, .24), (-1, -.20)))]
        return grp(n, kids, at=R(m), rotate=[0, yaw, 0])
    feathers = [plume("f1", (-.110, .006, -.005), (-.135, .006, -.19), .058, BR, CR), plume("f2", (-.110, .009, -.005), (-.045, .009, -.15), .036, BR2, BR)]
    return ("Cat toys: wooden wand with a cord and a wound sisal ball, and a feather teaser",
            [layer("Wood", "lumber", wand+stick), layer("Rope", "rope", cord+sisal), layer("Feather", "feather", feathers)], {"setting": ["home"]})

# ====================================================================== muzzle
@piece("muzzle")
def muzzle():
    # leather basket muzzle for a large dog: basket 12 cm, with neck strap 28 cm long
    C, C2, ST = "#655649", "#776453", "#d6c595"
    prof = [[.058, 0], [.057, .04], [.052, .09], [.043, .118], [.026, .132]]
    cut = [shell("basket", prof, .008, C, floor=.010)]
    for i in range(8):
        a = i*45+22.5
        cut += [grp(f"w{i}_{j}", [box("h", [.055, 0, 0], [.07, hh, .029 if j else .034], C, round=.25)], at=[0, y, 0], rotate=[0, a, 0], mode="sub") for j, (y, hh) in enumerate(((.033, .040), (.085, .042)))]
    cut += [box(f"end{i}{k}", [x, .13, z], [.018, .04, .018], C, round=.3, mode="sub") for i, x in enumerate((-.012, .012)) for k, z in enumerate((-.012, .012))]
    cy = .062
    basket = [grp("b", cut, at=[0, cy, .0], rotate=[90, 0, 0]), grp("rim", [torus("t", [0, 0, 0], .056, .007, C)], at=[0, cy, .003], rotate=[90, 0, 0])]
    zl, yl, rx, ry = -.135, .094, .078, .090
    loop = arc((0, yl, zl), (rx, 0, 0), (0, ry, 0), 0, 360, 24)
    straps = [strap("neck", loop, (0, 0, 1), .022, .008, C2)]
    for sg in (1, -1):
        straps.append(strap(f"cheek{sg}", [(sg*.055, cy, .006), (sg*.075, .075, -.055), (sg*rx, yl, zl)], (0, 1, 0), .018, .008, C2))
    straps.append(strap("crown", [(0, cy+.058, .045), (0, cy+.060, .003), (0, .165, -.05), (0, .183, -.10), (0, yl+ry, zl)], (1, 0, 0), .020, .008, C2))
    def buckle(n, at, rot):
        return grp(n, [box("o", [0, 0, 0], [.012, .032, .034], ST, round=.25), box("i", [0, 0, 0], [.05, .019, .020], ST, mode="sub"), rod("pin", (0, 0, -.014), (0, 0, .012), .0035, ST)], at=P(*at), rotate=rot)
    hard = [buckle("bk_side", (rx+.004, yl+.012, zl), [0, 0, 8]), buckle("bk_top", (0, yl+ry+.005, zl+.008), [0, 0, 90])]
    hard += [ball("rivet", [.056, cy, .012], .012, ST, mirror="x"), ball("rivet_top", [0, cy+.062, .045], .012, ST)]
    yaw = lambda s: [grp("turned", s, rotate=[0, 35, 0])]
    return ("Leather basket muzzle with open slots, cheek and crown straps, a neck strap and buckles",
            [layer("Leather", "leather", yaw(basket+straps)), layer("Brass", "brass", yaw(hard))], {"mount": "surface", "setting": ["home"]})

# ====================================================================== bridle
@piece("horse_bridle")
def horse_bridle():
    # headstall 66 cm high as it would sit on a horse, snaffle bit with two rings, reins coiled on the ground
    C, C2, ST, BU = "#96603c", "#7e5236", "#c3c9ce", "#cdb273"
    w, t = .028, .011
    straps = []
    for sg in (1, -1):
        straps.append(strap(f"cheek{sg}", [(sg*.035, .66, -.03), (sg*.085, .625, -.025), (sg*.105, .53, -.005), (sg*.098, .40, .02), (sg*.085, .24, .045), (sg*.072, .075, .065)], (0, 0, 1), w, t, C))
        straps.append(strap(f"throat{sg}", [(sg*.100, .555, -.01), (sg*.108, .44, -.07), (sg*.085, .32, -.10), (sg*.045, .27, -.11), (0, .265, -.112)], (0, 0, 1), .02, t, C2))
    straps.append(strap("crown", [(-.038, .662, -.031), (0, .672, -.032), (.038, .662, -.031)], (0, 0, 1), .045, t, C))
    brow = [(-.104, .545, -.005), (-.085, .54, .045), (-.045, .535, .072), (0, .535, .08), (.045, .535, .072), (.085, .54, .045), (.104, .545, -.005)]
    straps.append(strap("brow", brow, (0, 1, 0), .03, t, C))
    nose = arc((0, .21, .03), (.09, 0, 0), (0, 0, .085), 0, 360, 20)
    straps.append(strap("noseband", nose, (0, 1, 0), .033, t, C))
    steel = []
    for sg in (1, -1):
        steel.append(torus(f"ring{sg}", [sg*.078, .044, .068], .037, .0072, ST, axis="x"))
    steel += [rod("mouth_l", (-.075, .046, .068), (-.004, .034, .075), .0085, ST, 1), rod("mouth_r", (.004, .034, .075), (.075, .046, .068), .0085, ST, 1), ball("joint", [0, .034, .075], .024, ST)]
    bk = [grp(f"bk{sg}", [box("o", [0, 0, 0], [.014, .038, .040], BU, round=.25), box("i", [0, 0, 0], [.05, .022, .024], BU, mode="sub"), rod("pin", (0, -.015, 0), (0, .012, 0), .0035, BU)], at=[sg*.106, .46, .008]) for sg in (1, -1)]
    # reins: from both rings down to the ground, then round in a flat coil
    reins = [strap("rein_r", [(.08, .035, .05), (.105, .012, .02), (.16, .006, .02), (.22, .006, .055)], (0, 0, 1), .024, .010, C2),
             strap("rein_l", [(-.08, .035, .05), (-.07, .012, -.01), (.02, .006, -.075), (.13, .006, -.08), (.22, .006, -.055)], (0, 0, 1), .024, .010, C2)]
    coil = arc((.24, .006, 0), (.085, 0, 0), (0, 0, .06), 90, 450, 18) + arc((.24, .014, 0), (.062, 0, 0), (0, 0, .042), 100, 420, 14)
    reins.append(strap("coil", coil, lambda m: V((m[0]-.24, 0, m[2])), .022, .010, C2))
    reins.append(strap("join", [(.22, .006, -.055), (.24, .006, -.06), (.24, .006, .055), (.22, .006, .055)], (1, 0, 0), .022, .010, C2))
    off = lambda s: [grp("off", [grp("yaw", s, rotate=[0, 22, 0])], at=[-.07, 0, .03])]
    return ("Leather horse bridle: headpiece, browband, noseband, throat lash, snaffle bit with steel rings and coiled reins",
            [layer("Leather", "leather", off(straps+reins)), layer("Steel", "steel", off(steel)), layer("Brass", "brass", off(bk))], {"mount": "surface", "setting": ["farm"]})

# ====================================================================== feed bucket
@piece("feed_bucket")
def feed_bucket():
    # galvanised bucket 31 cm across, 28 cm high, empty; wire bail hangs back
    C, C2, CI = "#cdd3d6", "#b2b9bd", "#a9b0b4"
    pail = [shell("pail", [[.112, 0], [.117, .012], [.150, .28]], .008, C, inside=CI, floor=.02)]
    pail += [torus("rim", [0, .28, 0], .151, .008, C), torus("band1", [0, .197, 0], .1395, .0055, C2), torus("band2", [0, .172, 0], .136, .0055, C2), torus("foot", [0, .011, 0], .114, .0085, C2)]
    ears = [bx("ear", .140, .163, .225, .282, -.024, .024, C2, round=.3, mirror="x"), cyl("pin", [.166, .252, 0], .010, .018, C2, axis="x", mirror="x")]
    a = math.radians(-26); r = .170
    bail = [bent("bail", [(.166, .252, 0)] + [(r*math.cos(math.radians(q)), .252+r*math.sin(math.radians(q))*math.sin(a), -r*math.sin(math.radians(q))*math.cos(a)) for q in range(15, 180, 15)] + [(-.166, .252, 0)], .0055, "#8a9095", f=.02, seg=2)]
    return ("Galvanised feed bucket: tapered pail, rolled rim, two pressed bands, ears and a wire bail",
            [layer("Steel", "steel", pail+ears, rough=.45), layer("Steel_bail", "steel", bail)], {"setting": ["farm", "garden"], "parts": {"bail": part(["Steel_bail"], "hinge", [0, .252, 0], [1, 0, 0])}})

# ====================================================================== beeswax
@piece("beeswax")
def beeswax():
    # a block of wax 14 x 10 x 9 cm and three bars 13 cm long
    C, C2, C3 = "#f0b53a", "#f9c953", "#e6a830"
    def cake(n, size, at, yaw, c, tilt=0):
        w, h, d = size
        return grp(n, [box("b", [0, 0, 0], [w, h, d], c, round=.14)], at=P(*at), rotate=[0, yaw, tilt])
    wax = [cake("block", (.138, .092, .088), (-.040, .046, -.030), 14, C),
           cake("bar1", (.040, .030, .130), (.025, .015, .052), 40, C2),
           cake("bar2", (.040, .030, .118), (.085, .015, .015), 56, C3),
           cake("bar3", (.040, .029, .124), (.060, .043, .030), 47, C2)]
    return ("Beeswax: a golden block and three moulded bars", [layer("Wax", "wax", wax, rough=.5)], {"mount": "surface", "setting": ["farm", "shop"]})

# ====================================================================== butterflies
def butterfly(n, at, W, col, rim="#2a2422", rot=None, t=None, dots=None):
    """A model butterfly, wings in its own xy plane facing +z, head to +y. W: wing span."""
    t = t or W*.055; kids = []
    for sg in (1, -1):
        for part_, (x, y, w, h, a, z) in (("fore", (.245, .13, .53, .30, 28, 0)), ("hind", (.170, -.13, .35, .31, -34, -t*.12))):
            rr = [0, 0, sg*a]
            kids += [ball(f"{part_}{sg}", [sg*x*W, y*W, z], [w*W, h*W, t], rim, rotate=rr), ball(f"{part_}_in{sg}", [sg*(x-.022)*W, (y-(.008 if part_ == "fore" else -.008))*W, z], [w*W*.76, h*W*.66, t*1.45], col, rotate=rr)]
        if dots: kids += [ball(f"dot{sg}", [sg*.33*W, .17*W, t*.62], [.09*W, .08*W, t*.6], dots)]
        kids.append(rod(f"ant{sg}", (sg*.02*W, .20*W, 0), (sg*.12*W, .36*W, 0), max(.0009, W*.014), rim, 1))
        kids.append(ball(f"knob{sg}", [sg*.12*W, .36*W, 0], max(.0028, W*.05), rim))
    kids += [ball("body", [0, -.04*W, 0], [.085*W, .46*W, t*2.0], rim), ball("head", [0, .20*W, 0], [.10*W, .10*W, t*2.2], rim)]
    return grp(n, kids, at=P(*at), **({"rotate": rot} if rot else {}))

@piece("butterfly_jar")
def butterfly_jar():
    # jar 13 cm across, 22 cm high; glass at the back and sides only, so the model butterflies show
    GL, LID, LID2 = "#c4dde2", "#c3c8cc", "#a3a9ae"
    prof = [[.055, 0], [.065, .014], [.065, .150], [.060, .165], [.046, .178], [.046, .196]]
    glass = [grp("jar", [shell("s", prof, .0045, GL, floor=.008), bx("window", -.1, .1, .022, .164, -.008, .1, GL, mode="sub", round=.12)]),
             torus("foot", [0, .012, 0], .0615, .0035, GL), torus("lip", [0, .190, 0], .047, .0032, GL), torus("shoulder", [0, .157, 0], .0615, .0032, GL)]
    lid = [cyl("cap", [0, .205, 0], .0525, .030, LID, round=.2), torus("t1", [0, .198, 0], .052, .0028, LID2), torus("t2", [0, .208, 0], .052, .0028, LID2), cyl("top", [0, .221, 0], .046, .006, LID2, round=.5)]
    moss = [ball("m", [0, .012, 0], [.108, .022, .108], "#6f8a3c")] + [ball(f"c{i}", [x, .019, z], [.038, .022, .036], c, blend=.008) for i, (x, z, c) in enumerate(((.025, .018, "#86a046"), (-.028, .002, "#607c34"), (.004, -.028, "#86a046")))]
    BK = "#8a623c"
    twig = [bent("stem", [(-.012, .012, -.01), (-.004, .075, -.005), (.004, .125, -.004), (.006, .160, -.006)], .0030, BK, f=.02),
            rod("b1", (-.004, .070, -.005), (-.031, .094, .013), .0024, BK, 1), rod("b2", (.002, .115, -.004), (.028, .131, .012), .0024, BK, 1),
            rod("b3", (-.007, .045, -.006), (.026, .062, .014), .0024, BK, 1), rod("b4", (.006, .145, -.006), (-.025, .152, .006), .0024, BK, 1)]
    O, Bl = "#f7962c", "#5cc2f0"
    flies = [butterfly("o1", (.028, .124, .017), .062, O, rot=[0, -10, -22], dots="#f6e6c4"), butterfly("o2", (-.031, .094, .018), .058, O, rot=[0, 12, 24], dots="#f6e6c4"),
             butterfly("b1", (.027, .064, .019), .054, Bl, rot=[0, -14, 26]), butterfly("b2", (-.024, .143, .010), .044, Bl, rot=[0, 14, -18])]
    return ("Glass jar with a screw lid, open at the front, with model butterflies on a twig over moss",
            [layer("Clear_glass", "clear_glass", glass), layer("Steel_lid", "steel", lid), layer("Moss", "moss", moss), layer("Wood", "lumber", twig), layer("Paper", "paper", flies)],
            {"mount": "surface", "setting": ["home"], "depicts": "butterfly", "parts": {"lid": part(["Steel_lid"], "loose")}})

# ====================================================================== ant farm
def ant(n, at, k, yaw, c="#38241c", pitch=0):
    """Model ant about 2 cm long, standing on y 0, head to +z."""
    kids = [ball("abdomen", [0, .0055, -.0068], [.0075, .0068, .0098], c), ball("thorax", [0, .0052, .0005], [.0048, .0048, .0068], c), ball("head", [0, .0058, .0064], [.0066, .0058, .0062], c)]
    for i, dz in enumerate((-.004, 0, .004)):
        kids.append(rod(f"leg{i}", (.001, .0045, dz*.4), (.007, .0012, dz*1.6), .0012, c, 1, mirror="x"))
    kids.append(rod("feeler", (.0015, .007, .008), (.0055, .0095, .0125), .0009, c, 1, mirror="x"))
    return grp(n, kids, at=P(*at), rotate=[pitch, yaw, 0], size=k)

@piece("ant_farm")
def ant_farm():
    # table ant farm 32 x 24 x 9 cm: wooden base, clear frame, pane at the back, sand with tunnels seen from the front
    PL, GL, SA, SD, WD = "#d6e8ee", "#c4dde2", "#cbab7c", "#8a6a45", "#c38a50"
    base = [bx("base", -.17, .17, 0, .030, -.050, .050, WD, round=.15), bx("slot", -.152, .152, .024, .05, -.034, .034, "#9c6c3a", mode="sub")]
    pane = [bx("pane", -.147, .147, .026, .236, -.034, -.028, GL)]
    frame = [bx("post", .143, .152, .026, .236, z-.0045, z+.0045, PL, mirror="x") for z in (-.030, .030)]
    frame += [bx("rail_top", -.152, .152, .229, .237, z-.0045, z+.0045, PL) for z in (-.030, .030)] + [bx("end_top", .143, .152, .229, .237, -.034, .034, PL, mirror="x")]
    lid = [bx("lid", -.150, .150, .236, .242, -.033, .033, PL, round=.3), bx("vent_cut", -.105, -.035, .2, .3, -.018, .018, PL, mode="sub", round=.2), bx("vent_cut2", .035, .105, .2, .3, -.018, .018, PL, mode="sub", round=.2),
           bx("tab", -.105, -.035, .2405, .2465, -.020, .020, "#b9d2da", round=.3), bx("tab2", .035, .105, .2405, .2465, -.020, .020, "#b9d2da", round=.3)]
    front_z = .028
    sand = [bx("sand", -.145, .145, .025, .162, -.029, front_z, SA, round=.02)]
    sand += [ball(f"heap{i}", [x, .160, z], [.075, .018, .044], SA, blend=.008) for i, (x, z) in enumerate(((-.122, .0), (.01, -.004), (.108, .004)))]
    def tunnel(n, pts, r=.0105): return spl(n, [(x, y, front_z, r) for x, y in pts], SD, 0, mode="sub")
    sand += [tunnel("t1", [(-.085, .172), (-.080, .135), (-.105, .112), (-.100, .085), (-.065, .078), (-.040, .095)]),
             tunnel("t2", [(-.040, .095), (-.010, .118), (.025, .112), (.040, .088), (.078, .085), (.095, .108), (.118, .105)]),
             tunnel("t3", [(.030, .105), (.010, .072), (-.020, .062), (-.035, .046), (-.070, .044)]),
             tunnel("t4", [(.078, .085), (.085, .058), (.060, .045), (.030, .048)]),
             tunnel("t5", [(.050, .170), (.058, .138), (.035, .118)])]
    sand += [ball(f"room{i}", [x, y, front_z], [w, h, .032], SD, mode="sub") for i, (x, y, w, h) in enumerate(((-.082, .046, .050, .028), (.118, .105, .036, .030), (.032, .046, .046, .028)))]
    z = .021
    ants = [ant("a1", (-.085, .0335, z), 1.15, 90, pitch=0), ant("a2", (-.004, .1065, z), 1.1, 70), ant("a3", (.118, .0915, z), 1.1, -90),
            ant("a4", (.032, .0355, z), 1.1, 90), ant("a5", (-.102, .0795, z), 1.0, 130), ant("a6", (-.02, .1605, .012), 1.25, 80), ant("a7", (.05, .1665, .002), 1.2, -60), ant("a8", (.012, .161, -.012), 1.1, 150)]
    ants += [ball(f"pebble{i}", [x, .165, .006], [.012, .009, .010], "#8a6a48") for i, x in enumerate((-.12, .09))]
    return ("Ant farm: clear frame on a wooden base, sand cut through with tunnels and chambers, model ants, a lid with two vents",
            [layer("Wood", "lumber", base), layer("Clear_glass", "clear_glass", pane), layer("Plastic", "plastic", frame, rough=.1), layer("Plastic_lid", "plastic", lid, rough=.1), layer("Sand", "sand", sand), layer("Enamel_ants", "enamel", ants)],
            {"mount": "surface", "setting": ["home"], "depicts": "ant", "parts": {"lid": part(["Plastic_lid"], "loose")}})

@piece("butterfly_collection")
def butterfly_collection():
    # shallow display box 42 x 34 x 6 cm with nine pinned butterflies
    WD, WD2, CR, BR = "#8a5434", "#70422a", "#efe9da", "#d8b25a"
    case = [bx("case", -.21, .21, 0, .060, -.17, .17, WD, round=.06), bx("inside", -.188, .188, .016, .1, -.148, .148, WD2, mode="sub"),
            grp("lip", [bx("o", -.199, .199, .056, .070, -.159, .159, WD2), bx("i", -.190, .190, .03, .09, -.150, .150, WD2, mode="sub")], mode="sub")]
    card = [bx("card", -.189, .189, .014, .030, -.149, .149, CR)]
    latch = [bx("plate", -.030, .030, .020, .044, .166, .174, BR, round=.3), cyl("button", [0, .032, .174], .008, .008, BR, axis="z")]
    cols = (("#7f97b4", None), ("#b7784a", "#f0e0c0"), ("#e0682c", None), ("#eb9a30", "#fbf1d4"), ("#3c8fd6", None), ("#6b4a34", "#e8b040"), ("#5d5a44", "#d8c070"), ("#ecca40", None), ("#4a9a9a", "#f0e8c8"))
    flies, pins = [], []
    for i, (c, d) in enumerate(cols):
        col, row = i % 3, i//3
        x, z = (col-1)*.122+(.004 if row == 1 else -.002), (row-1)*.096
        W = (.098, .092, .094, .092, .112, .088, .086, .094, .088)[i]
        yaw = (10, -8, -12, 6, 0, 12, 8, -6, -10)[i]
        flies.append(grp(f"m{i}", [butterfly("b", (0, 0, 0), W, c, rot=[-90, 0, 0], t=.0046, dots=None), *([ball(f"dot{sg}", [sg*.31*W, .004, -.16*W], [.11*W, .003, .10*W], d) for sg in (1, -1)] if d else [])], at=[x, .040, z], rotate=[0, yaw, 0]))
        pins += [rod(f"pin{i}", (x, .028, z), (x, .048, z), .0018, "#c9ced2"), ball(f"head{i}", [x, .049, z], .0065, "#c9ced2")]
    return ("Butterfly collection: open wooden display box with nine model butterflies pinned on a cream card, brass catch at the front",
            [layer("Wood", "lumber", case, finish="varnished"), layer("Cardboard", "cardboard", card), layer("Paper", "paper", flies), layer("Steel", "steel", pins), layer("Brass", "brass", latch)],
            {"mount": "surface", "setting": ["home", "school"], "depicts": "butterfly"})

# ====================================================================== shell necklace
@piece("shell_necklace")
def shell_necklace():
    # cowrie necklace lying flat, 19 cm across
    IV, IV2, SL, CO = "#efe2cc", "#e8d4b8", "#8a6a50", "#b99a6c"
    Rn = .082
    cord = [torus("cord", [0, .0055, 0], Rn, .0028, CO),
            bent("tie", [(0, .0055, -Rn), (.016, .005, -.096), (.038, .004, -.099), (.060, .004, -.092), (.075, .004, -.098)], .0024, CO, f=.012, seg=3),
            ball("knot", [0, .0065, -Rn], .012, CO), ball("end", [.075, .0045, -.098], .009, CO)]
    shells = []
    def cowrie(n, deg, L_, W, H, radial, c, out=0):
        a = math.radians(deg); r = Rn+out; x, z = r*math.sin(a), r*math.cos(a)
        yaw = deg if radial else deg+90
        return grp(n, [ball("s", [0, H*.44, 0], [W, H, L_], c), bx("flat", -.1, .1, -.1, 0, -.1, .1, c, mode="sub"),
                       box("slit", [0, H*.94, 0], [W*.13, H*.30, L_*.80], SL, round=.6, mode="sub", blend=.0012),
                       *([box(f"tooth{i}", [0, H*.90, (i-2)*L_*.13], [W*.34, H*.13, L_*.035], c, round=.4) for i in range(5)] if radial else [])], at=[round(x, 4), 0, round(z, 4)], rotate=[0, yaw, 0])
    for i, d in enumerate((19, 39, 59)):
        for sg in (1, -1):
            shells.append(cowrie(f"big{i}{sg}", sg*d, (.040, .036, .032)[i], (.027, .024, .021)[i], (.016, .015, .013)[i], True, IV, .012-.002*i))
    for i in range(9):
        for sg in (1, -1):
            shells.append(cowrie(f"small{i}{sg}", sg*(73+i*11.5), .018, .012, .010, False, IV2 if i % 2 else IV))
    fan = [ell("fan", (0, .0045, Rn+.020), (.034, .009, .034), IV2, .4), ell("dome", (0, .0065, Rn+.016), (.024, .008, .024), IV2, .8, .004),
           bx("hinge", -.008, .008, .001, .009, Rn-.001, Rn+.008, IV2, round=.3, blend=.003)]
    fan += [rod(f"rib{i}", (0, .0112, Rn+.001), (.019*math.sin(math.radians(a)), .0092, Rn+.020+.019*math.cos(math.radians(a))), .0018, SL, 1, mode="sub", blend=.001) for i, a in enumerate((-70, -42, -14, 14, 42, 70))]
    return ("Cowrie shell necklace on a cord, larger shells and a little scallop at the front",
            [layer("Shell", "shell", shells+[grp("scallop", fan)], rough=.3), layer("Rope", "rope", cord)], {"mount": "surface", "setting": ["harbour", "home"]})

# ====================================================================== animal rugs
def hide(n, parts, c, y, h, grow=0, blend=.09, top=None):
    """The flat hide: (x, z, width, length, yaw) ellipses melted together, from the floor up to h."""
    return grp(n, [ell(f"p{i}", (x, y, z), (w+grow, h, d+grow), c, .7, blend if i else 0, **({"rotate": [0, yaw, 0]} if yaw else {})) for i, (x, z, w, d, yaw) in enumerate(parts)] + ([bx("cap", -2, 2, -.1, top, -2, 2, c, mode="intersect")] if top else []))

@piece("leopard_print_rug")
def leopard_print_rug():
    # leopard print rug 1.3 m wide, 1.9 m with its tail; a calm head at the front
    C, CR, K, TN = "#dba95c", "#f0e2c2", "#2e221a", "#b8772e"
    parts = [(0, -.02, .60, .98, 0), (0, .32, .62, .42, 0), (0, -.38, .60, .40, 0),
             (.34, .38, .52, .21, -34), (-.34, .38, .52, .21, 34), (.55, .52, .22, .24, -34), (-.55, .52, .22, .24, 34),
             (.34, -.46, .52, .22, 36), (-.34, -.46, .52, .22, -36), (.55, -.61, .24, .23, 36), (-.55, -.61, .24, .23, -36)]
    tail = [(0, .025, -.52, .075), (-.03, .025, -.74, .045), (.07, .025, -.92, .040), (.22, .025, -.95, .040), (.30, .025, -.86, .035)]
    edge = [hide("edge", parts, CR, .010, .020, .055, top=.020)]
    fur = [hide("skin", parts, C, .020, .036, top=.036), spl("tail", tail, C, .02)]
    rnd = random.Random(7); spots, cores = [], []
    def inside(x, z, m=.035):
        for px, pz, w, d, yaw in parts:
            a = math.radians(yaw); dx, dz = x-px, z-pz; u = dx*math.cos(a)-dz*math.sin(a); v = dx*math.sin(a)+dz*math.cos(a)
            if (u/(w/2-m))**2+(v/(d/2-m))**2 < 1: return True
        return False
    step = .118
    pts = []
    for j in range(-7, 7):
        for i in range(-7, 8):
            x = i*step+(j % 2)*step/2+rnd.uniform(-.018, .018); z = j*step*.9+rnd.uniform(-.018, .018)
            if inside(x, z, .03) and not (abs(x) < .15 and z > .40): pts.append((x, z))
    for k, (x, z) in enumerate(pts):
        r = rnd.uniform(.037, .050)
        if abs(x) > .42 or k % 5 == 4: spots.append(cyl(f"dot{k}", [x, .03, z], r*.55, .022, K, round=0)); continue
        a = rnd.uniform(0, 6.3)
        rose = [cyl("o", [0, .03, 0], r, .022, K, round=0), cyl("i", [0, .03, 0], r*.56, .05, K, round=0, mode="sub"),
                box("gap", [r*math.cos(a), .03, r*math.sin(a)], [r*.8, .06, r*.8], K, mode="sub")]
        spots.append(grp(f"rose{k}", rose, at=P(x, 0, z)))
        cores.append(cyl(f"core{k}", [x, .029, z], r*.56, .022, TN, round=0))
    clip = lambda: grp("clip", [hide("c", parts, C, .024, .040)], mode="intersect")
    marks = [grp("cores", [grp("all", cores), clip()]), grp("spots", [grp("all", spots), clip()])]
    bands = [grp(f"band{i}", [ball("b", [0, 0, 0], [.095, .095, .045], K)], at=P(x, .025, z), rotate=[0, yaw, 0]) for i, (x, z, yaw) in enumerate(((-.028, -.73, 10), (.04, -.885, 50), (.20, -.95, 90)))]
    tip = [ball("tip", [.30, .025, -.86], .082, K)]
    claws = []
    h = a3.cat_head(C, CR, spots=[(CR, [patch("lip", (0, -.14, .72), (.44, .20, .34))])])
    a3.round_(h, C, "#c99470", x=.29, y=.28, z=.18, s=.21)
    top = look((0, .15, .3), 0, 50); ck = look((.2, 0, .25), 55, 15)
    h.coat += [mark(f"m{i}", h.F, top, [(x, y), (x+.015, y+.012), (x+.03, y)], [.024, .030, .024], K, .012, mirror="x") for i, (x, y) in enumerate(((.03, .0), (.14, .03), (.05, .12), (.19, .13), (.10, .20)))]
    h.coat += [mark(f"c{i}", h.F, ck, [(x, y), (x+.02, y+.008), (x+.04, y)], [.022, .030, .022], K, .012, mirror="x") for i, (x, y) in enumerate(((-.10, .03), (.02, -.04), (.06, .09), (-.06, -.12)))]
    hd = h.place((0, .145, .50), (0, 0, 0), .42, .03)
    return ("Leopard print rug: flat golden hide with dark rosettes and a pale border, four paws spread, curving tail and a calm leopard head",
            [layer("Fur", "fur", [*edge, *fur, *marks, *bands, *tip], rough=.9), layer("Fur_head", "fur", hd["coat"], rough=.85), layer("Eyes", "obsidian", hd["eyes"])],
            {"setting": ["home"], "depicts": "leopard"})

@piece("bear_rug")
def bear_rug():
    # bear skin rug 1.5 m wide, 1.8 m long, calm head with closed mouth
    C, D, MZ, CL = "#a06e44", "#835532", "#d0a676", "#4a3a2c"
    parts = [(0, -.08, .74, 1.02, 0), (0, .25, .74, .46, 0), (0, -.46, .72, .42, 0),
             (.40, .36, .58, .27, -28), (-.40, .36, .58, .27, 28), (.63, .48, .30, .30, -28), (-.63, .48, .30, .30, 28),
             (.38, -.54, .52, .29, 38), (-.38, -.54, .52, .29, -38), (.57, -.69, .29, .28, 38), (-.57, -.69, .29, .28, -38)]
    fur = [hide("skin", parts, C, .032, .064), ball("tail", [0, .035, -.71], [.14, .07, .16], C, blend=.06),
           spl("spine", [(0, .030, .30, .060), (0, .034, -.10, .050), (0, .028, -.55, .040)], C, .10), spl("shoulders", [(0, .02, .42, .13), (0, .05, .52, .11)], C, .09)]
    ridge = patches("back", [hide("skin", parts, D, .032, .064)], [ell("r", (0, .05, -.10), (.32, .2, .92), D, .6), ell("r2", (0, .05, .27), (.50, .2, .30), D, .6, .12)], D, .004, blend=.1) if False else \
        grp("back", [grp("spots", [ell("r", (0, .05, -.10), (.36, .2, .86), D, .9), ell("r2", (0, .05, .24), (.50, .2, .34), D, .9, .20)]), grp("skin", [hide("s", parts, D, .034, .068)], mode="intersect")])
    toes, claws = [], []
    for x, z, yaw in ((.68, .55, 50), (-.68, .55, -50), (.62, -.75, 140), (-.62, -.75, -140)):
        a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a); sx, sz = math.cos(a), -math.sin(a)
        for i, o in enumerate((-.075, -.025, .025, .075)):
            bx_, bz_ = x+sx*o+fx*(.085-abs(o)*.35), z+sz*o+fz*(.085-abs(o)*.35)
            toes.append(ball(f"toe{x}{z}{i}".replace(".", "").replace("-", "n"), [round(bx_, 4), .030, round(bz_, 4)], [.058, .050, .058], C, blend=.018))
            claws.append(spl(f"claw{len(claws)}", [(bx_+fx*.020, .030, bz_+fz*.020, .012), (bx_+fx*.048, .022, bz_+fz*.048, .009), (bx_+fx*.068, .008, bz_+fz*.068, .005)], CL, 0))
    h = a3.bear_head(C, MZ, .96, "#c49668")
    hd = h.place((0, .175, .56), (2, 0, 0), .42, .05)
    return ("Bear rug: broad brown hide lying flat with paws and claws spread, darker back and a friendly bear head with small round ears",
            [layer("Fur", "fur", [*fur, ridge, *toes], rough=.9), layer("Fur_head", "fur", hd["coat"], rough=.85), layer("Eyes", "obsidian", hd["eyes"]), layer("Horn", "horn", claws)],
            {"setting": ["home"], "depicts": "bear"})

run(__file__)
