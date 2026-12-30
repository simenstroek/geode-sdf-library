"""Grow list, sheet 1 rows 1-2: tableware and the first furniture of a home."""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *

W = "#f1efe9"   # white glaze
GL = "#dfeaec"  # clear glass
SURF = {"mount": "surface", "setting": ["kitchen"]}
def tags(**k): return {**SURF, **k}


@piece("bowl")
def bowl():
    # 15 cm across, 7.5 cm high
    b = shell("bowl", [[.035, 0], [.036, .004], [.046, .008], [.061, .022], [.072, .046], [.076, .075]], .004, W, floor=.012)
    foot = cyl("under", [0, 0, 0], .030, .006, W, mode="sub")
    return "White bowl on a foot ring", [layer("Porcelain", "porcelain", [grp("b", [b, foot]), torus("lip", [0, .074, 0], .0737, .0024, W)])], tags(sockets={"drink": {"for": "stew", "at": [0, .06, 0], "size": .134}})


@piece("cup")
def cup():
    # 9 cm across, 7.8 cm high; built 10 times larger for the thin handle
    body = shell("bowl", [[.025, 0], [.026, .004], [.033, .008], [.040, .022], [.044, .044], [.045, .077]], .0035, W, floor=.009)
    ear = spl("ear", [[.040, .062, 0, .0042], [.063, .065, 0, .0040], [.066, .046, 0, .0036], [.055, .030, 0, .0034], [.037, .023, 0, .0040]], W, blend=.003)
    keep = lathe("keep", [0, 0, 0], [[.038, .008], [.041, .05], [.0425, .08]], W, mode="sub")
    under = cyl("under", [0, 0, 0], .021, .005, W, mode="sub")
    cup_ = fine("cup", [grp("b", [body, under]), grp("handle", [ear, keep], blend=.002), torus("lip", [0, .0765, 0], .0432, .0021, W)], 10)
    return "White teacup with foot ring and ear handle", [layer("Porcelain", "porcelain", [cup_])], tags(sockets={"drink": {"for": "water", "at": [0, .062, 0], "size": .078}})


@piece("knife")
def knife():
    # chef's knife 33 cm, lying flat: tip to -x, edge to +z
    B = "#35312f"; S_ = "#c9cdd1"
    pts = [(-.165, -.006), (-.12, -.0145), (-.06, -.018), (.04, -.018), (.04, .028), (.015, .028), (-.05, .022), (-.105, .012), (-.145, .001)]
    blade = poly("blade", pts, -.011, -.007, S_, rotate=[90, 0, 0])
    bolster = bx("bolster", .034, .056, .001, .017, -.019, .017, S_, round=.35)
    spine = [[.052, .009, -.002, .017], [.09, .009, .000, .0145], [.13, .009, -.001, .0165], [.158, .009, .002, .018]]
    grip = fine("grip", [spl("g", spine, B), bx("flat", .04, .19, 0, .018, -.03, .03, B, mode="intersect", blend=.004)], 10)
    seam = bx("tang", .05, .19, .0078, .0102, -.03, .03, "#8b8f93", mode="sub")
    rivets = [cyl(f"rivet{i}", [x, .009, z], .0045, .019, S_, round=.15) for i, (x, z) in enumerate([(.075, -.001), (.108, -.0005), (.141, -.0005)])]
    tang = bx("tang_core", .056, .16, .0075, .0105, -.008, .006, "#9a9ea2")
    return "Chef's knife: pointed blade, bolster, black riveted handle", [layer("Steel", "stainless_steel", [blade, bolster, tang]+rivets), layer("Plastic", "plastic", [grp("h", [grip, seam])])], {"mount": "surface", "setting": ["kitchen"]}


@piece("glass")
def glass():
    # tumbler 8 cm across, 10 cm high, heavy base
    g = shell("tumbler", [[.033, 0], [.035, .004], [.036, .02], [.041, .10]], .0028, GL, floor=.016)
    return "Clear drinking glass with a thick base", [layer("Clear_glass", "clear_glass", [g, torus("lip", [0, .099, 0], .0395, .0017, GL), torus("base_step", [0, .017, 0], .0345, .0016, GL)])], tags(sockets={"drink": {"for": "water", "at": [0, .08, 0], "size": .072}})


@piece("bottle")
def bottle():
    # glass bottle 22 cm high, 8 cm across, cork
    b = shell("bottle", [[.036, 0], [.04, .006], [.04, .118], [.037, .134], [.029, .146], [.018, .154], [.0155, .162], [.0155, .197], [.0165, .205]], .0032, GL, floor=.009)
    lips = [ring("lip", .197, .208, .0215, .0125, GL, round=.3), ring("band", .187, .192, .019, .0125, GL, round=.3)]
    cork = [lathe("cork", [0, 0, 0], [[.0115, .188], [.0128, .207], [.0165, .210], [.0178, .232]], "#b98d5f", round=.2)]
    return "Clear bottle with a cork", [layer("Clear_glass", "clear_glass", [b]+lips), layer("Cork", "cork", cork)], tags(parts={"cork": part(["Cork"], "loose")})


@piece("jar")
def jar():
    # preserving jar 14 cm high, 9 cm across, screw lid
    M = "#c3b587"
    j = shell("jar", [[.036, 0], [.044, .007], [.046, .022], [.046, .097], [.043, .108], [.0385, .114], [.0385, .136]], .0033, GL, floor=.008)
    threads = [torus("thread", [0, .119, 0], .039, .0019, GL), torus("collar", [0, .1125, 0], .0392, .0026, GL)]
    cap = grp("cap", [cyl("top", [0, .1305, 0], .044, .025, M, round=.18), cyl("bore", [0, .12, 0], .0406, .036, M, mode="sub"),
                      grp("press", [ring("g", .1415, .15, .036, .032, M)], mode="sub"),
                      grp("bands", [torus(f"b{i}", [0, y, 0], .0445, .0011, M) for i, y in enumerate((.126, .1345))], mode="sub")])
    beads = [torus("bead_low", [0, .1205, 0], .0437, .0017, M), torus("bead_mid", [0, .130, 0], .0437, .0012, M)]
    return "Glass jar with a threaded neck and metal screw lid", [layer("Clear_glass", "clear_glass", [j]+threads), layer("Brass_lid", "brass", [cap]+beads, rough=.4)], tags(parts={"lid": part(["Brass_lid"], "loose")})


@piece("pot")
def pot():
    # cooking pot 20 cm across (31 cm over the handles), 18 cm with lid
    S_ = "#bfc0bd"; H = "#a9aaa8"
    body = shell("pot", [[.088, 0], [.097, .005], [.101, .018], [.101, .122]], .004, S_, floor=.008)
    rim = torus("rim", [0, .121, 0], .1015, .0034, S_)
    ears = [bent("ear", [(.098, .093, .036), (.108, .108, .040), (.145, .110, .036), (.145, .110, -.036), (.108, .108, -.040), (.098, .093, -.036)], .0055, H, f=.02, mirror="x")]
    lid = [lathe("dome", [0, 0, 0], [[.104, .124], [.104, .129], [.092, .132], [.082, .139], [.05, .146], [.012, .149]], S_),
           lathe("under", [0, 0, 0], [[.088, .115], [.076, .134], [.045, .141], [.01, .144]], S_, mode="sub")]
    knob = [bent("loop", [(-.038, .143, 0), (-.026, .174, 0), (.026, .174, 0), (.038, .143, 0)], .0055, H, f=.018),
            cyl("boss", [.037, .1445, 0], .01, .006, H, round=.3, mirror="x")]
    return "Steel cooking pot with two loop handles and a lid", [layer("Steel", "stainless_steel", [body, rim]+ears), layer("Steel_lid", "stainless_steel", [grp("lid", lid)]+knob)], tags(parts={"lid": part(["Steel_lid"], "loose")}, sockets={"drink": {"for": "stew", "at": [0, .09, 0], "size": .19}})


@piece("mug")
def mug():
    # 8.4 cm across, 9.8 cm high
    C = "#5a9db6"
    body = shell("mug", [[.038, 0], [.0415, .004], [.042, .012], [.042, .096]], .0045, C, floor=.009)
    ear = fine("ear", [spl("s", [[.038, .078, 0, .0062], [.066, .076, 0, .0062], [.075, .051, 0, .0062], [.064, .027, 0, .0062], [.038, .022, 0, .0062]], C)], 10)
    keep = cyl("keep", [0, .05, 0], .0395, .09, C, mode="sub")
    return "Blue mug with a D handle", [layer("Ceramic", "ceramic", [body, grp("handle", [ear, keep], blend=.002), torus("lip", [0, .096, 0], .0398, .0022, C), cyl("under", [0, 0, 0], .031, .004, C, mode="sub")], rough=.2, finish="glazed")], tags(sockets={"drink": {"for": "hot_chocolate", "at": [0, .08, 0], "size": .074}})


@piece("table")
def table():
    # 1.4 x .8 m, 75 cm high
    A, D = "#a9713f", "#966236"
    top = [bx("top", -.70, .70, .712, .75, -.40, .40, A, round=.02)]
    grooves = [bx(f"joint{i}", -.72, .72, .745, .77, z-.003, z+.003, D, mode="sub") for i, z in enumerate((-.24, -.08, .08, .24))]
    top = [grp("boards", [top[0]]+grooves)]
    leg = grp("leg", [poly("front", [(.572, 0), (.62, 0), (.632, .715), (.558, .715)], .25, .40, D),
                      poly("side", [(.272, 0), (.32, 0), (.332, .715), (.258, .715)], -.66, -.50, D, rotate=[0, -90, 0], mode="intersect")], mirror="xz")
    apron = [bx("long", -.57, .57, .62, .714, .294, .318, A, round=.05, mirror="z"), bx("short", .594, .618, .62, .714, -.27, .27, A, round=.05, mirror="x")]
    return "Wooden table: plank top, aprons, four tapered legs", [layer("Wood", "oak", top+[leg]+apron)], {"setting": ["home"]}


def puff(n, cx, y, cz, wx, h, wz, c, **k):
    """Pillow: a soft slab, its sides drawn in so the corners stand out."""
    R = 1.2
    kids = [bx("slab", -wx/2, wx/2, 0, h*.55, -wz/2, wz/2, c, round=.45), ball("belly", [0, h*.45, 0], [wx*.93, h*1.1, wz*.93], c, blend=h*.4),
            cyl("waist_x", [wx/2+R-.022*wx, 0, 0], R, 1, c, mode="sub", blend=.01, mirror="x"), cyl("waist_z", [0, 0, wz/2+R-.022*wz], R, 1, c, mode="sub", blend=.01, mirror="z"),
            bx("flat", -wx, wx, -.2, 0, -wz, wz, c, mode="sub")]
    return grp(n, kids, at=[cx, y, cz], **k)


@piece("chair_cushion")
def cushion():
    # 42 x 42 cm, 10 cm thick, four tufts
    C, D = "#d3c7b3", "#bdae95"
    pads = []
    for i, x in enumerate((-.128, 0, .128)):
        for j, z in enumerate((-.128, 0, .128)):
            h = .105 if x == 0 and z == 0 else .092 if x == 0 or z == 0 else .066
            w = .15 if x == 0 or z == 0 else .13
            pads.append(ball(f"pad{i}{j}", [x*(1.06 if x and z else 1), .042, z*(1.06 if x and z else 1)], [w+.02, h, w+.02], C, blend=.022))
    slab = grp("slab", [bx("s", -.205, .205, .027, .052, -.205, .205, C, round=.5),
                        cyl("waist_x", [1.392, .04, 0], 1.2, .2, C, mode="sub", blend=.008, mirror="x"), cyl("waist_z", [0, .04, 1.392], 1.2, .2, C, mode="sub", blend=.008, mirror="z")])
    t = .066
    dents = [ball("dent", [t, .101, t], [.05, .06, .05], C, mode="sub", blend=.022, mirror="xz"), bx("flat", -.3, .3, -.2, 0, -.3, .3, C, mode="sub")]
    dents += [rod("crease_x", [-t, .095, t], [t, .095, t], .007, C, mode="sub", blend=.016, mirror="z"), rod("crease_z", [t, .095, -t], [t, .095, t], .007, C, mode="sub", blend=.016, mirror="x")]
    body = grp("body", [slab]+pads+dents+[bx("stitch", -.3, .3, .0385, .0415, -.3, .3, C, mode="seam", blend=.003)])
    buttons = [ball("button", [t, .068, t], [.024, .016, .024], D, mirror="xz")]
    return "Square tufted seat cushion with a stitched edge seam", [layer("Linen", "linen", [body]+buttons)], {"mount": "surface", "setting": ["home"]}


@piece("bed")
def bed():
    # double bed 1.66 x 2.14 m, headboard 1.05 m, foot toward +z
    A, D, SH, DU = "#a0683a", "#8a562f", "#e4e2dc", "#f3f1ec"
    head = grp("headboard", [bx("panel", -.79, .79, .30, .98, -1.06, -1.01, A), bx("recess", -.70, .70, .55, .88, -1.025, -.9, A, mode="sub"),
                             bx("cap", -.83, .83, .98, 1.04, -1.075, -.99, D, round=.2), bx("post", .76, .83, 0, 1.0, -1.075, -.995, D, round=.1, mirror="x")])
    frame = [bx("side", .755, .81, .20, .36, -1.02, 1.01, A, round=.08, mirror="x"), bx("foot_rail", -.79, .79, .20, .38, 1.01, 1.06, A, round=.08),
             bx("foot_post", .755, .825, 0, .41, .995, 1.075, D, round=.1, mirror="x"), bx("slats", -.77, .77, .24, .30, -1.02, 1.02, D)]
    mattress = [grp("m", [bx("mattress", -.75, .75, .29, .53, -1.01, .995, SH, round=.18), bx("tape", -.76, .76, .452, .462, -1.02, 0, SH, mode="sub")])]
    soft = lambda n, x, y, z, size, k=.07: ball(n, [x, y, z], size, DU, blend=k)
    quilt = grp("quilt", [bx("top", -.79, .79, .515, .59, -.40, 1.02, DU, round=.6),
                          soft("puff1", -.36, .565, .06, [.72, .17, .62], .05), soft("puff2", .36, .565, .25, [.74, .18, .66], .05), soft("puff3", -.30, .56, .70, [.78, .17, .60], .05), soft("puff4", .38, .555, .80, [.66, .15, .46], .05),
                          bx("drop_r", .765, .845, .30, .57, -.36, .95, DU, round=.6, blend=.07), bx("drop_l", -.845, -.765, .30, .57, -.36, .95, DU, round=.6, blend=.07),
                          bx("corner", .745, .84, .44, .59, .90, 1.095, DU, round=.6, blend=.05, mirror="x"),
                          bx("drop_foot", -.79, .79, .43, .57, 1.03, 1.10, DU, round=.6, blend=.07),
                          bx("fold", -.805, .805, .545, .635, -.50, -.24, DU, round=.8, blend=.03),
])
    pillows = [puff(f"pillow{i}", x, .525, -.73, .68, .22, .46, "#faf9f6") for i, x in enumerate((-.36, .36))]
    return "Double bed: wooden head and foot, mattress, turned-down duvet, two pillows", [layer("Wood", "oak", [head]+frame), layer("Linen", "linen", mattress), layer("Cotton_duvet", "cotton", [quilt]), layer("Cotton_pillows", "cotton", pillows)], {"setting": ["home"]}


@piece("lamp")
def lamp():
    # floor lamp 1.57 m
    M, SH, B = "#9a958c", "#ece3d0", "#fff3cf"
    stand = [lathe("foot", [0, 0, 0], [[.155, 0], [.16, .008], [.155, .024], [.11, .030], [.03, .036], [.020, .060]], M), rod("pole", [0, .04, 0], [0, 1.27, 0], .012, M),
             cyl("collar", [0, .80, 0], .018, .045, M, round=.3), cyl("socket", [0, 1.285, 0], .024, .06, M, round=.2),
             rod("spider", [0, 1.265, 0], [.198, 1.248, 0], .009, M, mirror="x")]
    shade = [shell("shade", [[.212, 1.22], [.162, 1.57]], .016, SH, floor=-1)]
    trim = [ring("hem", 1.22, 1.238, .2145, .198, "#d8ccb2"), ring("top", 1.553, 1.571, .167, .150, "#d8ccb2")]
    cord = [spl("cord", [[0, .012, -.15, .009], [.03, .009, -.24, .009], [-.02, .009, -.33, .009], [.02, .009, -.42, .009]], "#4a4743")]
    return "Floor lamp: weighted foot, slim pole, tapered drum shade, bulb and cord", [layer("Steel", "steel", stand), layer("Cloth_shade", "linen", shade+trim), layer("Lamp", "lamp", [ball("bulb", [0, 1.37, 0], .065, B), cyl("neck", [0, 1.325, 0], .015, .05, B)]), layer("Plastic_cord", "plastic", cord)], {"setting": ["home"]}


@piece("mirror")
def mirror():
    # wall mirror 62 x 90 cm
    F, G = "#bdb5a5", "#dfe6e8"
    def band(n, ix, iy, ox, oy, z0, z1, c, **k):
        return grp(n, [bx("o", -ox, ox, .45-oy, .45+oy, z0, z1, c, round=k.pop("r", .03)), bx("i", -ix, ix, .45-iy, .45+iy, -.1, .2, c, mode="sub")], **k)
    frame = [band("flat", .245, .385, .31, .45, 0, .028, F), band("outer_bead", .278, .418, .31, .45, .02, .046, F), band("inner_bead", .243, .383, .262, .402, .02, .038, F)]
    glass = [bx("pane", -.25, .25, .06, .84, .010, .020, G)]
    frame.append(bx("back", -.27, .27, .04, .86, 0, .011, "#8f8676"))
    return "Wall mirror in a moulded frame", [layer("Wood", "lumber", frame, finish="painted"), layer("Mirror_glass", "mirror_glass", glass)], {"mount": "wall", "setting": ["home"]}


@piece("clock")
def clock():
    # wall clock 30 cm, no numbers
    R_, FACE, K = "#b9bab8", "#f4f2ec", "#3a3836"
    case = grp("case", [cyl("drum", [0, .15, .025], .15, .05, R_, axis="z", round=.25), cyl("well", [0, .15, .062], .128, .056, R_, axis="z", mode="sub")])
    face = [cyl("face", [0, .15, .030], .1295, .012, FACE, axis="z", round=0)]
    marks = []
    for h in range(12):
        a = h*30; long_ = .030 if h % 3 == 0 else .024
        r = .112-long_/2
        marks.append(box(f"m{h}", P(r*sn(a), .15+r*cs(a), .0368), P(.0045, long_, .004), K, rotate=[0, 0, -a]))
    def hand(n, a, l, r, z): return rod(n, [-.018*sn(a), .15-.018*cs(a), z], [l*sn(a), .15+l*cs(a), z], r, K)
    hands = [hand("hour", -55, .068, .0046, .040), hand("minute", 55, .102, .0034, .045), cyl("hub", [0, .15, .043], .0095, .02, K, axis="z", round=.3)]
    return "Round wall clock: silver rim, white dial with hour strokes, two hands", [layer("Aluminium", "aluminium", [case]), layer("Paper", "paper", face), layer("Plastic", "plastic", marks+hands)], {"mount": "wall", "setting": ["home"]}


@piece("window")
def window():
    # white sash window 1.04 x 1.42 m
    W_, T, G = "#eeece6", "#e2dfd7", "#cfe0e6"
    def band(n, x0, x1, y0, y1, z0, z1, rim, c, **k):
        return grp(n, [bx("o", x0, x1, y0, y1, z0, z1, c, round=.04), bx("i", x0+rim, x1-rim, y0+rim, y1-rim, z0-.1, z1+.1, c, mode="sub")], **k)
    casing = [band("jamb", -.45, .45, .09, 1.37, -.06, .06, .05, T), band("casing", -.49, .49, .06, 1.42, .045, .075, .085, W_), band("casing_back", -.49, .49, .06, 1.42, -.075, -.045, .085, W_),
              bx("head_cap", -.505, .505, 1.405, 1.43, .04, .09, W_, round=.2),
              bx("sill", -.54, .54, .085, .13, -.075, .125, W_, round=.15), bx("apron", -.49, .49, 0, .09, .045, .072, T, round=.1)]
    def sash(y0, y1, z):
        fr = [band("frame", -.402, .402, y0, y1, z-.017, z+.017, .05, W_), bx("mullion", -.016, .016, y0+.04, y1-.04, z-.013, z+.013, W_)]
        return fr, [bx("pane", -.36, .36, y0+.04, y1-.04, z-.007, z+.007, G)]
    uf, ug = sash(.705, 1.322, -.022); lf, lg = sash(.128, .745, .016)
    lf += [bx("lift", -.09, .09, .16, .175, .03, .046, W_, round=.3)]
    return "Sash window: two sliding sashes of two panes, casing and sill", [layer("Wood", "lumber", casing+uf, finish="painted"), layer("Glass", "clear_glass", ug), layer("Wood_sash", "lumber", lf, finish="painted"), layer("Glass_sash", "clear_glass", lg)], \
        {"mount": "opening", "setting": ["home"], "cut": {"shape": "rect", "at": [0, .10, 0], "size": [.88, 1.26]}, "parts": {"sash": part(["Wood_sash", "Glass_sash"], "slide", [0, .128, .016], [0, 1, 0])}}


@piece("door")
def door():
    # painted panel door .90 x 2.05 m in its frame 1.08 x 2.14 m
    C, F, M = "#d9cfbb", "#cbc0a8", "#b8954f"
    frame = [grp("jamb", [bx("o", -.50, .50, 0, 2.10, -.06, .06, F), bx("i", -.452, .452, -.1, 2.055, -.2, .2, F, mode="sub")]),
             grp("casing", [bx("o", -.54, .54, 0, 2.14, .045, .075, F, round=.02), bx("i", -.47, .47, -.1, 2.07, -.2, .2, F, mode="sub")], mirror="z")]
    def panel(y0, y1):
        return [bx("sink", -.31, .31, y0, y1, .009, .08, F, mode="sub", mirror="z"), bx("field", -.255, .255, y0+.055, y1-.055, .006, .0195, C, round=.15, mirror="z")]
    leaf = grp("leaf", [bx("slab", -.447, .447, .008, 2.048, -.0225, .0225, C), *panel(.24, .80), *panel(1.04, 1.86)])
    handle = [bx("plate", -.405, -.355, .90, 1.10, .020, .032, M, round=.4, mirror="z"), rod("neck", [-.38, 1.03, .025], [-.38, 1.03, .075], .012, M, mirror="z"),
              rod("lever", [-.38, 1.03, .072], [-.27, 1.03, .072], .012, M, round_=1, mirror="z")]
    hinges = [cyl("hinge", [.45, y, .03], .012, .10, M, round=.2) for y in (.25, 1.05, 1.82)]
    return "Panelled door with brass lever handle and hinges, in its frame", [layer("Wood_frame", "lumber", frame, finish="painted"), layer("Wood", "lumber", [leaf], finish="painted"), layer("Brass", "brass", handle), layer("Brass_hinges", "brass", hinges)], \
        {"mount": "opening", "setting": ["home"], "cut": {"shape": "rect", "at": [0, 0, 0], "size": [1.0, 2.10]}, "parts": {"door": part(["Wood", "Brass"], "hinge", [.45, 0, .03], [0, 1, 0])}}


run(__file__)
