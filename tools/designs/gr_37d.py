"""Grow sheet 37, rows 7 and 8."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
from grow_kit import *


def flat(n, pts, y0, y1, c, soft=0, **k):
    """Convex plate lying on the ground: corner points (x, z), from y0 to y1."""
    q = [(x, -z) for x, z in pts]
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1]))
    return grp(n, [poly(n+"_p", q if area > 0 else q[::-1], y0, y1, c, soft=soft)], rotate=[-90, 0, 0], **k)


@piece("rug_rolled")
def rug_rolled():
    # 1.2 m wide rug: roll 27 cm thick, 45 cm still unrolled
    TAN, RED, CREAM, DK = "#dcc4a0", "#ab6354", "#efe3c8", "#c6a983"
    t, pitch, r0, turns, per = .025, .0305, .042, 3, 18
    Rmax = r0+pitch*turns; X, Y, W = -.24, Rmax+t/2, 1.2
    pts = []
    for i in range(turns*per+1):
        a = math.radians(270)-math.tau*(turns-i/per); r = r0+pitch*i/per
        pts.append((X+r*math.cos(a), Y+r*math.sin(a)))
    roll, deco = [], []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        l = math.dist(a, b); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])); m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        roll.append(box(f"s{i}", P(m[0], m[1], 0), P(l+t*.35, t, W), TAN if (i//per) % 2 == turns % 2 else DK, rotate=[0, 0, round(ang, 3)], round=.004))
        if i >= (turns-1)*per:   # the woven bands, only where the outside shows
            for j, (z, w, c) in enumerate(((.50, .09, RED), (.375, .04, CREAM), (.14, .035, RED))):
                deco.append(box(f"b{i}_{j}", P(m[0], m[1], z), P(l+t*.4, t+.006, w), c, rotate=[0, 0, round(ang, 3)], mirror="z"))
    x1 = .46
    sheet = [bx("sheet", X-.01, x1, 0, t*.8, -W/2, W/2, TAN, round=.004),
             bx("border_side", X, x1-.02, t*.8-.004, t*.8+.004, .47, .57, RED, mirror="z"), bx("border_end", x1-.12, x1-.02, t*.8-.004, t*.8+.0045, -.57, .57, RED),
             bx("line_side", X, x1-.16, t*.8-.004, t*.8+.003, .39, .43, CREAM, mirror="z"), bx("line_end", x1-.18, x1-.14, t*.8-.004, t*.8+.0035, -.43, .43, CREAM),
             grp("diamonds", [box("d", [0, t*.8, 0], [.14, .008, .14], RED, rotate=[0, 45, 0]), box("d2", [0, t*.8+.002, 0], [.06, .008, .06], CREAM, rotate=[0, 45, 0])], at=[.14, 0, 0], repeat=lin(1, 1, 3, 0, 0, .25))]
    return "Rug half rolled up: a thick spiral roll with woven bands and the flat end with its red border", [layer("Wool", "wool", roll+deco+sheet)], {"setting": ["home"]}


@piece("park_table")
def park_table():
    # park picnic table 1.8 m long, 1.5 m wide, 75 cm high; long axis along z
    A, B, C, S_ = "#bda98e", "#ae9a80", "#98846c", "#55585c"
    top = [bx(f"top{i}", -.375+i*.152, -.375+i*.152+.142, .71, .755, -.9, .9, A if i % 2 else B, round=.008) for i in range(5)]
    seats = [bx(f"seat{i}", .50+i*.138, .50+i*.138+.128, .42, .465, -.9, .9, B if i % 2 else A, round=.008, mirror="x") for i in range(2)]
    frame = [rod("leg", [.27, .70, .66], [.62, .035, .66], .045, C, mirror="xz"),
             bx("foot", .55, .70, 0, .06, .615, .705, C, mirror="xz"),
             bx("under_seat", -.76, .76, .34, .42, .565, .625, C, mirror="z"),
             bx("under_top", -.39, .39, .635, .712, .565, .625, C, mirror="z"),
             rod("brace", [0, .38, .60], [0, .70, .12], .028, C, mirror="z"),
             bx("middle", -.39, .39, .665, .712, -.04, .04, C),
             cyl("bolt", [.40, .38, .63], .022, .016, S_, axis="z", round=.2, mirror="xz")]
    return "Park table: five weathered planks, a bench on each side joined by the splayed A frames", [layer("Wood", "lumber", top+seats+frame[:-1]), layer("Steel", "steel", frame[-1:])], {"is": "picnic_table", "setting": ["garden", "street"]}


@piece("cheese_slicer")
def cheese_slicer():
    # wire cheese slicer 24 cm long, lying flat; handle toward +z, wire at the far end
    S_, D, W = "#c3c7cb", "#9fa4a9", "#6d7278"
    y = .012
    handle = [lathe("grip", [0, y, .035], [[.0085, -.028], [.0115, -.022], [.0105, .005], [.0115, .052], [.0095, .062]], S_, axis="z"),
              cyl("collar", [0, y, .004], .0126, .008, D, axis="z", round=.2),
              torus("loop", [0, y, .108], .011, .0036, D)]
    neck = [flat("neck", [(-.006, -.032), (.006, -.032), (.009, .006), (-.009, .006)], y-.0045, y+.0045, S_, soft=.002),
            flat("flare", [(-.030, -.046), (.030, -.046), (.008, -.022), (-.008, -.022)], y-.004, y+.004, S_, soft=.002)]
    frame = [bx("yoke", -.059, .059, y-.0045, y+.0045, -.056, -.042, S_, round=.003),
             rod("arm", [.053, y, -.049], [.060, y, -.118], .0052, S_, round_=1, mirror="x"),
             ball("tip", [.060, y, -.118], .0125, D, mirror="x")]
    wire = [rod("wire", [-.060, y, -.115], [.060, y, -.115], .0016, W)]
    return "Cheese slicer: round steel handle with a hanging loop, a wide yoke and a taut wire between two arms", [layer("Steel", "stainless_steel", handle+neck+frame+wire)], {"mount": "surface", "setting": ["kitchen"]}


@piece("piggy_bank_broken")
def piggy_bank_broken():
    # pottery pig 18 cm long, built ten times larger; a jagged hole in the side toward +x, coins spilled
    Pk, PD, IN, EDGE, DK = "#f0d1c1", "#ddae9e", "#9a695a", "#f6e6d8", "#3a2826"
    G, CO, SI = "#c9a24e", "#b0764c", "#b9bcc0"
    body = [ball("body", [0, .78, -.05], [1.40, 1.30, 1.66], Pk), ball("brow", [0, .90, .38], [1.02, .95, .9], Pk, blend=.12),
            cyl("snout", [0, .73, .82], .28, .32, Pk, axis="z", round=.4, blend=.05)]
    for z, n in ((.39, "f"), (-.50, "h")):
        body.append(lathe("leg_"+n, [.38, .19, z], [[0, -.19], [.14, -.188], [.175, -.15], [.19, 0], [.19, .12], [.10, .26]], Pk, blend=.08, mirror="x"))
    ear = [ball("a", [-.12, 0, 0], [.62, .66, .24], Pk), ball("b", [.12, 0, 0], [.62, .66, .24], Pk, mode="intersect"), ball("in", [0, -.02, .13], [.22, .36, .10], PD, mode="sub")]
    body.append(grp("ears", [grp("ear", ear, at=[.39, 1.33, .38], rotate=[10, 6, -30])], mirror="x", blend=.035))
    body += [ball("nostril", [.10, .74, .99], [.09, .15, .13], PD, mode="sub", mirror="x"), ball("eye", [.27, 1.02, .77], [.11, .13, .09], DK, mirror="x"),
             spl("tail", [(0, .87, -.84, .06), (.10, .97, -.98, .048), (0, 1.07, -1.0, .042), (-.07, .97, -.99, .036), (.04, .92, -1.04, .03)], Pk),
             box("slot", [0, 1.42, -.12], [.10, .28, .46], DK, mode="sub", round=.04),
             ball("hollow", [0, .79, -.07], [1.20, 1.10, 1.44], IN, mode="sub")]
    # the break: a star of square corners driven through the +x wall
    hole = [bx("core", .25, 1.0, .62, 1.21, -.43, .23, EDGE)]
    for i, (y, z, s, a) in enumerate(((1.24, -.08, .27, 45), (1.10, .18, .25, 30), (.82, .14, .24, 50), (.60, -.04, .28, 40), (.68, -.34, .22, 25), (.96, -.40, .29, 55), (1.18, -.30, .20, 20))):
        hole.append(box(f"tooth{i}", [.62, y, z], [.75, s, s], EDGE, rotate=[a, 0, 0]))
    body.append(grp("break", hole, mode="sub"))
    coins = []
    def coin(n, x, y, z, c, tilt=(0, 0, 0)):
        coins.append(grp(n, [cyl("c", [0, 0, 0], .15, .045, c, round=.2), ring("rim", .012, .034, .148, .11, c)], at=[x, y, z], rotate=list(tilt)))
    # stacks standing on the inner floor, seen through the break
    for k_, (x, z, y0, num) in enumerate(((.30, -.10, .31, 8), (.27, .09, .30, 5), (.24, -.27, .32, 4))):
        for j in range(num):
            coin(f"in{k_}_{j}", x+(.02 if j % 2 else -.015), y0+j*.038, z+(j % 3-1)*.015, (G, CO, SI)[(j+k_) % 3])
    # on the ground, touching one another, the shard and the front foot
    for n, x, z, c, y in (("a", .68, .43, CO, .022), ("b", .93, .29, G, .022), ("c", .93, .57, SI, .022), ("d", 1.17, .44, CO, .022), ("e", .95, .31, G, .062)):
        coin("out_"+n, x, y, z, c)
    def shard(n, at, turn, pts):
        return grp(n, [ball("o", [0, -.14, 0], [.86, .48, .86], Pk), ball("i", [0, -.17, 0], [.78, .40, .78], IN, mode="sub"),
                       flat("cut", pts, 0, .2, EDGE, mode="intersect")], at=at, rotate=turn)
    shards = [shard("shard1", [.86, .02, -.02], [0, 15, 0], [(-.24, -.10), (.02, -.27), (.20, -.06), (.12, .25), (-.10, .18)]),
              shard("shard2", [.70, .02, -.38], [0, 70, 0], [(-.20, -.06), (.14, -.20), (.18, .10), (-.06, .22)])]
    bridge = [shard("chip", [.54, .02, .22], [0, -30, 0], [(-.14, -.16), (.15, -.10), (.06, .17)])]
    k = lambda s: [grp("scaled", s, size=.1)]
    return ("Smashed pottery piggy bank: a jagged hole in its side shows coins inside, shards and plain coins lie beside it",
            [layer("Ceramic", "ceramic", k(body+shards+bridge), rough=.2, hollow=True, finish="glazed", condition="broken"), layer("Brass", "brass", k(coins))],
            {"mount": "surface", "setting": ["home"], "sockets": {"head": {"takes": "head", "at": [0, .115, .035], "size": .10}}})


@piece("label_maker")
def label_maker():
    # hand held label printer 20 x 11 x 5.5 cm lying flat, screen at the far end, keys toward +z
    SIL, DK, KEY, SCR, GR, OR, TAPE = "#c9ccd0", "#4a4f57", "#7b828c", "#a9bd9a", "#4f9a6a", "#d9763c", "#d5dc6a"
    body = [flat("top_half", [(-.048, -.098), (.048, -.098), (.058, -.080), (.056, -.005), (-.056, -.005), (-.058, -.080)], 0, .046, SIL, soft=.014),
            flat("grip", [(-.056, -.030), (.056, -.030), (.045, .085), (.030, .100), (-.030, .100), (-.045, .085)], 0, .042, SIL, soft=.014, blend=.006),
            bx("base_seam", -.07, .07, .016, .018, -.11, .11, DK, mode="seam", blend=.001)]
    plate = [flat("panel", [(-.042, -.090), (.042, -.090), (.047, -.075), (.044, -.008), (-.044, -.008), (-.047, -.075)], .040, .0485, DK, soft=.002),
             bx("window", -.032, .032, .046, .06, -.080, -.047, DK, mode="sub")]
    screen = [bx("glass", -.033, .033, .042, .0472, -.081, -.046, SCR)]
    keys = [box("fn", [0, .0488, -.031], [.011, .006, .007], KEY, round=.002, repeat=lin(4, 1, 1, .016, 0, 0)),
            box("fn2", [0, .0488, -.018], [.011, .006, .007], KEY, round=.002, repeat=lin(3, 1, 1, .019, 0, 0)),
            box("key", [0, .0428, .034], [.0095, .007, .0095], DK, round=.0025, repeat=lin(6, 1, 5, .0128, 0, .0132)),
            box("space", [0, .0422, .077], [.046, .007, .009], DK, round=.0025)]
    keys[2]["repeat"] = lin(6, 1, 5, .0128, 0, .0132)
    keys[2]["at"] = [0, .0428, .038]; keys[3]["at"] = [0, .0422, .078]
    keys.append(box("arrows", [0, .043, .004], [.012, .007, .008], KEY, round=.0025, repeat=lin(4, 1, 1, .019, 0, 0)))
    coloured = [cyl("on", [-.033, .0488, -.040], .0062, .006, GR, round=.3), cyl("print", [.033, .0488, -.040], .0062, .006, OR, round=.3)]
    tape = [cyl("tape", [.054, .024, -.062], .022, .016, TAPE, round=.2), cyl("hub", [.054, .033, -.062], .008, .006, "#eef0c0", round=.2)]
    return "Label maker: tapered silver hand unit with a dark panel, blank screen, rows of blank keys and a tape roll at the side", [layer("Plastic", "plastic", body+plate+keys+coloured+tape), layer("Glass_screen", "clear_glass", screen, rough=.2)], {"mount": "surface", "setting": ["office"]}


@piece("staple_remover")
def staple_remover():
    # claw staple remover 5.5 cm long, 5 cm high, 3 cm wide, standing open in profile
    S_, SD, BK = "#dcd9d0", "#bab7ae", "#3d4046"
    H, base = .050, .002
    m = lambda pts: [(x, H-y) for x, y in pts][::-1]
    arm = [(-.0155, .0405), (.022, .0225), (.026, .0305), (-.0115, .0485)]
    web = [(-.010, .0455), (.020, .031), (.022, .0325), (-.009, .0475)]
    def claw(n, z, low, c):
        pts = [(-.0125, .045, .0036), (-.0235, .0435, .0028), (-.0245, .0360, .0019), (-.0215, .0285, .0006)]
        return fine(n, [spl("c", [(x, H-y if low else y, z, q) for x, y, q in pts], c)], 10)
    def lever(low, w, c):
        f = m if low else (lambda q: q)
        return [poly(f"arm{k}", f(arm), z-.0016, z+.0016, c, soft=.001) for k, z in enumerate((w, -w))] + [claw("claw0", w, low, c), claw("claw1", -w, low, c), poly("web", f(web), -w, w, c, soft=.0004),
                cyl("eye", [.022, .025, w], .0078, .0032, c, axis="z", round=.2), cyl("eye2", [.022, .025, -w], .0078, .0032, c, axis="z", round=.2)]
    up_, low = lever(False, .0110, S_), lever(True, .0077, SD)
    pin = [cyl("pin", [.022, .025, 0], .0022, .027, SD, axis="z"), cyl("head", [.022, .025, .0132], .0040, .0032, SD, axis="z", round=.3, mirror="z")]
    pad = [(-.008, .0450), (.017, .0330), (.019, .0385), (-.006, .0505)]
    pad_u = [poly("pad", pad, -.0135, .0135, BK, soft=.0018)] + [box(f"rib{k}", [-.0064+k*.0036, .0501-k*.0017, 0], [.0022, .0036, .027], BK, rotate=[0, 0, -26], round=.0007) for k in range(3)]
    pad_l = [poly("pad", m(pad), -.0135, .0135, BK, soft=.0018), poly("heel", [(-.010, -.002), (.010, -.002), (.008, .006), (-.008, .002)], -.0135, .0135, BK, soft=.0015),
             poly("tail", [(.010, .0085), (.022, -.002), (.028, -.002), (.017, .013)], -.010, .010, BK, soft=.0018)]
    g = lambda q: [grp("lift", q, at=[0, base, 0])]
    return ("Claw staple remover: two hinged steel jaws with curved pointed fangs and black thumb pads",
            [layer("Steel", "steel", g(low+pin)), layer("Steel_jaw", "steel", g(up_)), layer("Plastic", "plastic", g(pad_l)), layer("Plastic_jaw", "plastic", g(pad_u))],
            {"mount": "surface", "setting": ["office"], "parts": {"jaw": part(["Steel_jaw", "Plastic_jaw"], "hinge", [.022, .025+base, 0], [0, 0, 1])}})


@piece("paper_lantern_string")
def paper_lantern_string():
    # 1.4 m swag of seven small globe lanterns, unlit
    PA, RIB, CAP, CORD = "#fdefcb", "#ebd3a2", "#9c8a68", "#6f6654"
    half, top, sag = .72, .42, .17
    cy = lambda x: top-sag*(1-(x/half)**2)
    xs = [-half+.012*0+i*(2*half/20) for i in range(21)]
    cord = [bent("cord", [(x, cy(x), 0) for x in xs], .0075, CORD, f=.02, seg=2), torus("end", [half+.012, top, 0], .016, .0065, CORD, axis="z", mirror="x")]
    paper, ribs, caps = [], [], []
    for i, x in enumerate((-.60, -.40, -.20, 0, .20, .40, .60)):
        r = (.095, .080)[i % 2]; drop = (.035, .055)[i % 2]
        h = r*.92; yc = cy(x)-drop-h
        prof = [P(r*math.cos(a)*1.0, h*math.sin(a)) for a in (math.radians(q) for q in (-70, -48, -24, 0, 24, 48, 70))]
        paper.append(lathe(f"globe{i}", [x, yc, 0], prof, PA))
        for j, f in enumerate((-.66, -.33, 0, .33, .66)):
            ribs.append(torus(f"rib{i}_{j}", [x, yc+f*h, 0], r*math.sqrt(1-f*f)-.001, .0028, RIB))
        caps += [cyl(f"cap{i}", [x, yc+h*.94, 0], r*.40, .016, CAP, round=.15), cyl(f"foot{i}", [x, yc-h*.94, 0], r*.36, .014, CAP, round=.15),
                 rod(f"drop{i}", [x, yc+h, 0], [x, cy(x), 0], .006, CORD)]
    return "String of seven ribbed paper lanterns in two sizes on a sagging cord with a loop at each end, unlit", [layer("Paper", "paper", paper+ribs, hollow=True), layer("Plastic", "plastic", caps+cord)], {"mount": "ceiling", "setting": ["garden", "home"]}


@piece("bike_lock")
def bike_lock():
    # U lock 17 cm wide, 29 cm high, standing on its crossbar
    BK, SH, SI, DK = "#50545c", "#747d8a", "#c6cbd1", "#1d1f22"
    y = .024
    bar = [cyl("sleeve", [-.022, y, 0], .023, .136, BK, axis="x", round=.12), cyl("end_boss", [-.062, y, 0], .0245, .040, BK, axis="x", round=.15),
           cyl("boss_r", [.062, .030, 0], .019, .040, BK, round=.2)]
    steel = [cyl("barrel", [.074, y, 0], .0235, .062, SI, axis="x", round=.08),
             grp("key", [cyl("face", [.107, y, 0], .0175, .008, SI, axis="x", round=.15), bx("slot", .104, .12, y-.010, y+.010, -.0022, .0022, DK, mode="sub")]),
             cyl("band", [.045, y, 0], .0245, .006, DK, axis="x"), cyl("collar", [.062, .056, 0], .0125, .024, SI, round=.15)]
    shackle = [bent("u", [(-.062, .030, 0), (-.062, .280, 0), (.062, .280, 0), (.062, .030, 0)], .009, SH, f=.062, seg=8)]
    return "U lock: a tall coated steel shackle in a black crossbar with a silver lock barrel and keyway", [layer("Steel", "steel", steel+shackle), layer("Plastic", "plastic", bar)], {"mount": "surface", "setting": ["street"]}


@piece("door_stop")
def door_stop():
    # rubber wedge 14 cm long on a wooden sole, thick end away (-z)
    RB, RD, WD = "#45474b", "#2b2d30", "#a9774a"
    sole = [bx("sole", -.033, .033, 0, .008, -.070, .064, WD, round=.003)]
    wedge = [grp("w", [poly("wedge", [(-.062, .007), (.074, .007), (.074, .0115), (-.062, .040)], -.027, .027, RB, soft=.0025)], rotate=[0, -90, 0]),
             bx("lip", -.027, .027, .0015, .0115, .064, .078, RB, round=.002)]
    slope_ = math.degrees(math.atan2(.040-.0115, .136))
    mid = (.006, (.040+.0115)/2)
    wedge.append(grp("grooves", [box("g", [0, 0, 0], [.0035, .006, .084], RD, repeat=lin(4, 1, 1, .010, 0, 0))], at=[0, mid[1]+.0006, mid[0]-.002], rotate=[round(slope_, 3), 0, 0], mode="sub"))
    return "Door stop: dark rubber wedge with grooved top on a wooden sole", [layer("Wood", "lumber", sole), layer("Rubber", "rubber", wedge)], {"setting": ["home"]}


@piece("luggage_tag")
def luggage_tag():
    # leather tag 11 x 7 cm with a buckled strap, lying flat; strap toward -z
    L_, LD, ST, CARD, SI = "#a5603c", "#8a4c2e", "#e2c7a0", "#f0ead8", "#c2c5c9"
    tag = [flat("leather", [(-.036, .068), (.036, .068), (.036, -.022), (.018, -.042), (-.018, -.042), (-.036, -.022)], 0, .008, L_, soft=.003),
           bx("slot", -.012, .012, -.01, .02, -.034, -.028, LD, mode="sub"),
           grp("window", [bx("frame", -.027, .027, .006, .0095, -.012, .056, LD, round=.0012), bx("open", -.021, .021, .0065, .02, -.006, .050, CARD, mode="sub")])]
    card = [bx("card", -.022, .022, .006, .0082, -.007, .051, CARD)]
    stitch = [box("s_side", [.0318, .008, .022], [.0017, .0016, .0055], ST, mirror="x", repeat=lin(1, 1, 10, 0, 0, .0090)),
              box("s_end", [0, .008, .0637], [.0055, .0016, .0017], ST, repeat=lin(7, 1, 1, .0090, 0, 0))]
    strap = [bx("neck", -.0095, .0095, .0045, .0115, -.076, -.026, L_, round=.0025),
             grp("loop", [bx("o", -.012, .012, .0, .0065, -.128, -.066, L_, round=.003), bx("i", -.0042, .0042, -.01, .02, -.118, -.086, L_, mode="sub", round=.003)]),
             bx("tongue", -.0085, .0085, .006, .010, -.066, -.050, LD, round=.0015),
             cyl("fold", [0, .0075, -.028], .0045, .020, L_, axis="x", round=.2)]
    buckle = [grp("frame", [bx("o", -.0145, .0145, .004, .0135, -.085, -.065, SI, round=.002), bx("i", -.0098, .0098, -.01, .03, -.081, -.069, SI, mode="sub")]),
              rod("prong", [0, .0128, -.083], [0, .0128, -.062], .0016, SI, round_=1)]
    return "Luggage tag: stitched leather with a window holding a blank card, and a buckled strap", [layer("Leather", "leather", tag+stitch+strap), layer("Cardboard", "cardboard", card), layer("Steel", "stainless_steel", buckle)], {"mount": "surface"}


@piece("lightning_in_a_jar")
def lightning_in_a_jar():
    # preserving jar 9 cm wide, 17 cm high; a solid bolt stands inside
    GL, BOLT, LID, LD = "#bcd6e6", "#e0ccff", "#8f9398", "#6e7278"
    glass = [grp("open", [shell("jar", [[.040, 0], [.046, .007], [.047, .108], [.043, .122], [.035, .134], [.035, .152]], .0035, GL, floor=.006),
                          grp("turned", [bx("window", -.036, .036, .014, .116, 0, .1, GL, mode="sub", round=.012)], rotate=[0, 28, 0], mode="sub")]),
             torus("lip", [0, .138, 0], .0355, .0022, GL)]
    lid = [shell("cap", [[.0385, .146], [.040, .150], [.040, .167], [.037, .170]], .0028, LID, floor=-1),
           cyl("top", [0, .1675, 0], .0385, .005, LID, round=.2),
           grp("knurl", [box("k", [0, .157, 0], [.003, .017, .003], LD, rotate=[0, 45, 0])], repeat=rad(24, .0402)),
           torus("edge", [0, .166, 0], .032, .0016, LD)]
    main = [(0, .163, 0), (.004, .142, 0), (-.010, .112, .003), (.008, .096, .006), (-.004, .068, 0), (.012, .052, -.003), (-.002, .030, 0), (.002, .004, 0)]
    br = [[(-.010, .112, .003), (-.022, .100, .006), (-.020, .086, .004), (-.032, .072, .008)], [(-.022, .100, .006), (-.034, .100, 0)],
          [(.008, .096, .006), (.022, .088, .002), (.024, .072, .006), (.033, .063, 0)], [(.022, .088, .002), (.033, .093, -.004)],
          [(-.004, .068, 0), (-.018, .052, -.006), (-.016, .036, -.002), (-.028, .022, -.004)], [(.012, .052, -.003), (.024, .036, .002), (.022, .022, 0)]]
    bolt = [rod(f"m{i}", a, b, .0042 if i < 5 else .0034, BOLT, round_=1) for i, (a, b) in enumerate(zip(main, main[1:]))]
    for j, path in enumerate(br):
        bolt += [rod(f"b{j}_{i}", a, b, .0025, BOLT, round_=1) for i, (a, b) in enumerate(zip(path, path[1:]))]
    bolt.append(cyl("strike", [0, .0068, 0], .016, .003, "#d8c8ff", round=.4))
    return ("Lightning kept in a jar: a clear preserving jar with a screw lid and a branching violet bolt standing inside",
            [layer("Glass", "clear_glass", glass, hollow=True), layer("Crystal", "crystal", [grp("facing", bolt, rotate=[0, 28, 0])]), layer("Steel_lid", "steel", lid, hollow=True)],
            {"mount": "surface", "parts": {"lid": part(["Steel_lid"], "loose", [0, .158, 0])}})


@piece("skeleton_key")
def skeleton_key():
    # old bronze key 12 cm long lying flat: three ringed bow at -z, notched bit at +z pointing to +x
    B, BD = "#b59260", "#99784c"
    y = .0065
    k = [rod("shaft", [0, y, -.030], [0, y, .058], .0044, B),
         ball("tip", [0, y, .058], .0096, BD)]
    for n, z, r, l in (("c1", -.026, .0065, .006), ("c2", -.018, .0056, .003), ("c3", -.012, .0062, .003), ("c4", .030, .0058, .004), ("c5", .050, .0058, .004)):
        k.append(cyl(n, [0, y, z], r, l, BD, axis="z", round=.25))
    k += [torus("ring_end", [0, y, -.053], .0105, .0036, B), torus("ring_r", [.0135, y, -.039], .0105, .0036, B), torus("ring_l", [-.0135, y, -.039], .0105, .0036, B),
          ball("knot", [0, y, -.034], [.014, .010, .012], BD, blend=.002),
          grp("bit", [bx("plate", .002, .022, y-.003, y+.003, .034, .054, B, round=.0007),
                      bx("notch1", .016, .03, 0, .02, .041, .046, B, mode="sub"), bx("notch2", .008, .012, 0, .02, .048, .06, B, mode="sub")])]
    return "Skeleton key: bow of three rings, ringed round shank and a simple notched bit", [layer("Bronze", "bronze", k)], {"mount": "surface"}


@piece("ice_scraper")
def ice_scraper():
    # car ice scraper 26 cm long lying flat: brass edge toward +z, foam grip and hang loop behind
    CL, CD, FOAM, BR, GY = "#c3ccd3", "#8e98a1", "#33353a", "#d3b45c", "#777d84"
    head = [flat("blade_body", [(-.018, -.010), (.018, -.010), (.062, .068), (.062, .082), (-.062, .082), (-.062, .068)], .002, .014, CL, soft=.003),
            flat("neck", [(-.016, -.040), (.016, -.040), (.022, .012), (-.022, .012)], .004, .024, CL, soft=.005, blend=.004),
            box("ribs", [0, .014, .065], [.0045, .006, .026], CD, round=.0015, repeat=lin(11, 1, 1, .0102, 0, 0)),
            flat("boss", [(-.012, -.012), (.012, -.012), (.008, .020), (-.008, .020)], .020, .028, GY, soft=.0025),
            cyl("screw", [0, .028, -.002], .0045, .004, CD, round=.3)]
    edge = [bx("edge", -.063, .063, 0, .0065, .079, .097, BR, round=.0012)]
    grip = [lathe("foam", [0, .020, -.090], [[.015, -.056], [.020, -.046], [.0185, -.010], [.0195, .040], [.016, .056]], FOAM, axis="z"),
            grp("bands", [torus("b", [0, 0, 0], .0183, .0018, "#4a4d53", axis="z")], at=[0, .020, -.050])]
    end = [cyl("cap", [0, .020, -.147], .0145, .010, GY, axis="z", round=.2), torus("loop", [0, .020, -.163], .0115, .0042, GY)]
    return "Ice scraper: broad clear blade with ribs and a brass edge, padded black grip and hanging loop", [layer("Plastic", "plastic", head+end), layer("Brass", "brass", edge), layer("Foam", "foam", grip)], {"mount": "surface", "setting": ["road"]}


@piece("hot_plate")
def hot_plate():
    # single electric ring 27 cm square, 10 cm high
    SI, SD, BK, IR, RED = "#bfc3c7", "#9ba0a6", "#2f3135", "#46484d", "#c8443a"
    case = [bx("case", -.135, .135, .024, .072, -.135, .135, SI, round=.016),
            bx("groove", -.2, .2, .034, .037, -.2, .2, SD, mode="seam", blend=.0012),
            grp("dish", [ring("lip", .070, .078, .117, .103, SD, round=.3), cyl("floor", [0, .071, 0], .108, .004, SD)])]
    plate = [grp("plate", [cyl("disc", [0, .083, 0], .096, .022, IR, round=.25),
                           ring("groove1", .091, .11, .072, .066, BK, mode="sub"), ring("groove2", .091, .11, .046, .040, BK, mode="sub"), ring("groove3", .091, .11, .021, .016, BK, mode="sub")])]
    foot = [lathe("foot", [.105, 0, .105], [[.014, 0], [.017, .006], [.018, .028]], BK, mirror="xz"), bx("base", -.133, .133, .018, .034, -.133, .133, BK, round=.006)]
    knob = [cyl("seat", [.050, .050, .136], .026, .006, SD, axis="z", round=.2), cyl("knob", [.050, .050, .148], .020, .022, BK, axis="z", round=.2),
            bx("grip", .045, .055, .033, .067, .156, .166, BK, round=.004), bx("mark", .0482, .0518, .058, .067, .1645, .1672, SI)]
    lamp = [cyl("bezel", [-.048, .052, .136], .011, .005, SD, axis="z", round=.2), ball("eye", [-.048, .052, .1375], [.015, .015, .010], RED)]
    return "Hot plate: square steel case on black feet, one round cast iron plate with rings, a dial and a red pilot light", [layer("Steel", "stainless_steel", case+[lamp[0], knob[0]]), layer("Cast_iron", "cast_iron", plate), layer("Plastic", "plastic", foot+knob[1:]+lamp[1:])], {"mount": "surface", "setting": ["kitchen"]}


@piece("pull_cord_light")
def pull_cord_light():
    # porcelain ceiling lamp holder 13 cm across with a bulb, bead cord hanging to 42 cm below
    PO, PD, BR, BULB, ST = "#eeebe2", "#d5d1c6", "#b89b5e", "#f6efd6", "#a9adb2"
    T = .36
    base = [lathe("rose", [0, 0, 0], [[.066, T-.040], [.080, T-.034], [.083, T-.004], [.080, T]], PO),
            lathe("neck", [0, 0, 0], [[.026, T-.082], [.032, T-.076], [.036, T-.036]], PO, blend=.004),
            torus("groove", [0, T-.026, 0], .0822, .0028, PD),
            cyl("screw", [0, T-.037, .058], .0075, .006, ST, round=.3, mirror="z"),
            cyl("boss", [.056, T-.043, 0], .010, .014, BR, round=.3)]
    thread = [cyl("cap", [0, T-.096, 0], .018, .030, BR, round=.1)] + [torus(f"t{i}", [0, T-.090-i*.008, 0], .018, .0022, BR) for i in range(3)]
    bulb = [lathe("bulb", [0, 0, 0], [[.006, T-.210], [.026, T-.202], [.038, T-.182], [.037, T-.162], [.024, T-.134], [.017, T-.118], [.0165, T-.108]], BULB)]
    x, y0, y1 = .056, .062, T-.048
    n = round((y1-y0)/.0092)
    chain = [ball("bead", [x, (y0+y1)/2, 0], .0105, ST, repeat=lin(1, n+1, 1, 0, (y1-y0)/n, 0)),
             rod("core", [x, y0, 0], [x, y1, 0], .0022, ST)]
    pull = [lathe("pull", [x, 0, 0], [[.011, .0], [.0135, .006], [.006, .052], [.004, .066]], PO)]
    return "Pull cord light: round porcelain holder on the ceiling with a bare unlit bulb and a bead chain ending in a white pull", [layer("Porcelain", "porcelain", base+pull), layer("Brass", "brass", thread), layer("Glass_bulb", "clear_glass", bulb, rough=.15, hollow=True), layer("Steel", "steel", chain)], {"mount": "ceiling", "setting": ["home"]}


@piece("safety_cone_set")
def safety_cone_set():
    # three small training cones 46 cm high on square feet, feet edge to edge
    OR, OD = "#ff7b36", "#e05f22"
    def cone(n, x, z, yaw=0):
        return grp(n, [grp("foot", [bx("plate", -.132, .132, 0, .030, -.132, .132, OR, round=.012), bx("chamfer", -.104, .104, .024, .038, -.104, .104, OR, round=.006)]),
                       lathe("collar", [0, 0, 0], [[.098, .03], [.092, .048]], OD),
                       lathe("body", [0, 0, 0], [[.088, .034], [.027, .462]], OR),
                       lathe("hollow", [0, 0, 0], [[.078, -.01], [.013, .50]], OD, mode="sub")], at=[x, 0, z], rotate=[0, yaw, 0])
    cones = [cone("front", 0, .180, 45), cone("left", -.170, -.090), cone("right", .170, -.090)]
    return "Set of three plain orange training cones with open tops, their square feet touching at the corners", [layer("Plastic", "plastic", cones, hollow=True)], {"setting": ["street", "playground"]}


run(__file__)
