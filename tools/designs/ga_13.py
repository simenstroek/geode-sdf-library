"""Batch ga_13: twelve new household, decor, tech and toy types.
python tools/designs/ga_13.py <type>[:v] [...]  writes candidates/c01.json and c02.json."""
import json, math, random, sys
from ga_05 import smooth
from ga_01 import ROOT, S, box, cyl, ball, lathe, grp, lin, rad, L, rod, spl, ext, lz, write

E = "everyday/props/"
C = math.cos; Sn = math.sin; D2R = math.radians


def finish(D, v, about, mats, layers, hollow=(), parts=None, sockets=None, mount="ground", aka=(), **k):
    t = json.load(open(ROOT/D/"type.json", encoding="utf8"))
    tags = {"schema": 1, "is": t["id"], "aka": (t["aka"]+[a for a in aka if a not in t["aka"]])[:6], "mount": mount,
            "layers": {n: {"material": m, **({"hollow": True} if n in hollow else {})} for n, m in mats.items()}, **k}
    if parts: tags["parts"] = parts
    if sockets: tags["sockets"] = sockets
    write(D, f"c0{v}", about, tags, layers)

def torus(n, at, R, r, c, axis="y", **k):
    return {"name": n, "preset": "torus", "at": [round(x, 4) for x in at], "major": R, "minor": r, "axis": axis, "color": c, **k}
def ring(n, at, ro, ri, h, c, axis="y", **k):
    return grp(n, [cyl("o", [0, 0, 0], ro, h, c, axis=axis, round=k.pop("round", 0)), cyl("i", [0, 0, 0], ri, h*3+.01, c, axis=axis, mode="sub")], at=at, **k)
def turned(n, kids, n_, at=(0, 0, 0), **k):
    """n_ copies of kids turned about y through `at`."""
    return grp(n, kids, at=at, repeat={"radial": n_, "radius": 0, "axis": "y"}, **k)


# ================================================================= dog bed
def dog_bed(v):
    D = E+"household/dog_bed"
    O, O2, I, I2, B = "#b3a18a", "#94826d", "#e9dcc2", "#d3c3a4", "#6f5a47"
    R = .285
    def rise(a):  # rim height round the circle, a from +z (the entry)
        a = abs((a+180) % 360-180)
        t = min(1, max(0, (a-28)/42)); return .125+.085*(t*t*(3-2*t))
    bed = [cyl("sole", [0, .016, 0], R+.035, .032, B, round=.5), cyl("floor", [0, .048, 0], R+.01, .06, O, round=.4)]
    if v == 1:
        n = 14
        for i in range(n):
            a = 360*(i+.5)/n; h = rise(a); s, c = Sn(D2R(a)), C(D2R(a))
            bed.append(box(f"puff{i}", [R*s, .032+(h-.032)/2, R*c], [.15, h-.032, .10], O, round=.95, rotate=[0, a, 0], blend=.01))
            bed.append(box(f"lining{i}", [(R-.04)*s, .045+(h-.05)/2+.006, (R-.04)*c], [.12, h-.05, .072], I, round=.95, rotate=[0, a, 0], blend=.016))
        for i in range(48):
            a, b = 360*i/48, 360*(i+1)/48
            bed.append(rod(f"cord{i}", [R*Sn(D2R(a)), rise(a)-.009, R*C(D2R(a))], [R*Sn(D2R(b)), rise(b)-.009, R*C(D2R(b))], .0075, I2))
    else:
        bed += [lathe("wall", [0, .12, 0], [[.27, -.095], [.315, -.07], [.33, -.02], [.322, .045], [.295, .082], [.262, .095]], O),
                lathe("well", [0, .17, 0], [[.17, -.115], [.215, -.09], [.222, .06]], I, mode="sub"),
                ball("entry", [0, .235, .30], [.34, .24, .26], I, mode="sub", blend=.03),
                grp("channels", [box("l", [0, .13, .30], [.006, .30, .14], O2)], mode="seam", blend=.012, repeat={"radial": 16, "radius": 0, "axis": "y"}),
                torus("cord", [0, .205, 0], .252, .012, I2)]
        bed.append(box("entry_trim", [0, .30, .30], [.36, .26, .30], I, mode="sub", round=.9, blend=.02))
    P = [cyl("core", [0, .100, 0], .228, .066, I, round=.9),
         ball("dome", [0, .108, 0], [.40, .10, .40], I, blend=.02)]
    pts = [(0, 0)]+[(.12*C(D2R(a)), .12*Sn(D2R(a))) for a in range(0, 360, 60)]
    P += [ball(f"tuft{i}", [x, .160-.4*(x*x+z*z), z], [.034, .026, .034], I, mode="sub", blend=.022) for i, (x, z) in enumerate(pts)]
    P += [ball(f"button{i}", [x, .146-.4*(x*x+z*z), z], [.022, .012, .022], I2) for i, (x, z) in enumerate(pts)]
    P += [torus("piping", [0, .100, 0], .223, .007, I2)]
    finish(D, v, "Dog bed: a round stuffed rim with stitched puffs, dipped at the front, pale lining, a tufted loose cushion and a brown sole.",
           {"Cloth": "cloth", "Cloth_pillow": "cloth"}, [L("Cloth", bed, .97), L("Cloth_pillow", P, .97)],
           hollow=("Cloth", "Cloth_pillow"), parts={"pillow": {"layers": ["Cloth_pillow"], "joint": "loose"}}, aka=["cat bed"])


# ================================================================= dog bowl
def dog_bowl(v):
    D = E+"household/dog_bowl"
    St, St2, K = "#c9cdd2", "#aeb3b9", "#26272a"
    if v == 1:
        steel = [lathe("skirt", [0, .041, 0], [[.121, -.033], [.119, -.027], [.098, .025], [.095, .029]], St),
                 torus("lip", [0, .070, 0], .0865, .0085, St),
                 lathe("well", [0, .055, 0], [[.045, -.033], [.068, -.025], [.075, -.008], [.080, .030]], St2, mode="sub"),
                 torus("step", [0, .019, 0], .117, .0016, St2, mode="sub")]
        foot = [ring("foot", [0, .008, 0], .128, .100, .016, K, round=.3), ring("bead", [0, .0165, 0], .1235, .112, .004, K, round=.3)]
        top = .058
    else:
        steel = [lathe("skirt", [0, .040, 0], [[.118, -.032], [.104, -.012], [.097, .012], [.096, .028], [.090, .034]], St),
                 lathe("well", [0, .050, 0], [[.050, -.030], [.074, -.018], [.080, .028]], St2, mode="sub"),
                 torus("lip", [0, .073, 0], .085, .006, St),
                 torus("band", [0, .046, 0], .0975, .0022, St2),
                 cyl("under", [0, .0, 0], .092, .03, St2, mode="sub")]
        foot = [lathe("foot", [0, .009, 0], [[.128, -.009], [.127, -.002], [.120, .009]], K), cyl("bore", [0, .01, 0], .102, .05, K, mode="sub")]
        top = .060
    finish(D, v, "Dog bowl: flared stainless steel bowl with a rolled lip, empty, on a wide rubber foot ring.",
           {"Steel": "stainless_steel", "Rubber": "rubber"}, [L("Steel", steel, .28, .9), L("Rubber", foot, .85)], hollow=("Steel",),
           sockets={"water": {"for": "water", "at": [0, top, 0], "size": .15}})


# ================================================================= yarn ball
def yarn_ball(v):
    D = E+"household/yarn_ball"
    u = random.Random(7+v)
    R0, cy = .044, .048
    Rs = ["#e04440", "#ee544c", "#d23a39", "#e74b45"]
    wool = [ball("core", [0, cy, 0], 2*R0-.004, "#b22c2e")]
    tilt = [(8, 0, 12), (72, 20, -15), (-38, 75, 30), (90, 55, 0), (25, -40, 68), (-62, -20, -48), (48, 100, -70)]
    if v == 1:
        for i, rt in enumerate(tilt):
            Rb = R0-.001+i*.00055; w = [.056, .042, .040, .036, .032, .028, .024][i]; off = [0, .006, -.012, .010, -.016, .018, -.006][i]
            band = [ball("shell", [0, 0, 0], 2*Rb, Rs[i % 4]), box("slab", [0, off, 0], [.2, w, .2], Rs[i % 4], mode="intersect", round=.04),
                    box("strand", [0, off, 0], [.2, .0009, .2], "#6d1417", mode="seam", blend=.0016, repeat=lin(1, int(w/.0062), 1, 0, .0062, 0))]
            wool.append(grp(f"band{i}", band, at=[0, cy, 0], rotate=list(rt)))
    else:
        for i, rt in enumerate(tilt):
            Rb = R0-.0022+i*.00055; n = [7, 6, 5, 5, 5, 4, 3][i]; off = [0, .006, -.012, .012, -.016, .018, -.006][i]
            kids = []
            for j in range(n):
                h = off+(j-(n-1)/2)*.0058
                kids.append(torus(f"s{j}", [0, h, 0], round(math.sqrt(Rb*Rb-h*h), 4), .0032, Rs[(i+j) % 4]))
            wool.append(grp(f"band{i}", kids, at=[0, cy, 0], rotate=list(rt)))
    # loose end, designed ten times larger
    P = [(.10, .28, .40), (.30, .13, .47), (.44, .040, .50), (.60, .034, .42), (.62, .034, .26), (.74, .034, .14), (.90, .034, .20), (.93, .034, .34)]
    wool.append(grp("end", [spl("tail", [(x, y, z, .034) for x, y, z in P], Rs[1])], size=.1))
    finish(D, v, "Ball of thick red yarn wound in crossing bands of strands, one loose end trailing on the ground.",
           {"Wool": "wool"}, [L("Wool", wool, .97)], aka=["yarn", "knitting wool"])


# ================================================================= lava lamp
def lava_lamp(v):
    D = E+"decor/lava_lamp"
    M, M2, G, W1, W2 = "#b9bec6", "#888e97", "#ff7466", "#ff8408", "#ffab18"
    if v == 1:
        foot = [lathe("base", [0, .040, 0], [[.062, -.040], [.060, -.032], [.030, .040]], M), cyl("plinth", [0, .004, 0], .063, .008, M2, round=.2),
                cyl("waist", [0, .082, 0], .031, .008, M2, round=.5),
                lathe("cup", [0, .116, 0], [[.030, -.032], [.064, .030], [.064, .034]], M)]
        g0, g1, r0, r1 = .148, .365, .061, .029
        cap = [lathe("cap", [0, .392, 0], [[.0315, -.028], [.0235, .026], [.022, .028]], M), torus("cap_line", [0, .368, 0], .031, .0025, M2)]
    else:
        foot = [lathe("base", [0, .048, 0], [[.066, -.048], [.064, -.040], [.040, -.010], [.030, .020], [.044, .048]], M), torus("foot_line", [0, .010, 0], .0645, .0035, M2),
                lathe("cup", [0, .122, 0], [[.044, -.028], [.064, .012], [.065, .030]], M), torus("cup_line", [0, .097, 0], .0445, .004, M2)]
        g0, g1, r0, r1 = .150, .360, .062, .032
        cap = [lathe("cap", [0, .385, 0], [[.035, -.027], [.033, -.015], [.027, .022], [.012, .035], [0, .038]], M), torus("cap_line", [0, .362, 0], .033, .003, M2)]
    h = g1-g0; m = (g0+g1)/2
    glass = [lathe("glass", [0, m, 0], [[r0, -h/2], [r1, h/2]], G), lathe("inside", [0, m, 0], [[r0-.004, -h/2+.004], [r1-.004, h/2-.004]], G, mode="sub")]
    wax = [ball("pool", [0, g0+.006, 0], [2*r0-.012, .040, 2*r0-.012], W2), cyl("thread", [0, m-.012, 0], .0036, h-.06, W1)]
    blobs = [(.006, .040, .006, .040, .052), (-.012, .078, -.004, .030, .036), (.010, .112, .004, .034, .040), (-.006, .150, 0, .025, .030), (.002, .178, 0, .022, .022)]
    if v == 2: blobs = [(-.004, .046, .008, .046, .056), (.014, .094, 0, .028, .048), (-.012, .130, .002, .032, .032), (.005, .172, 0, .026, .036)]
    for i, (_, y, _, d, e) in enumerate(blobs):
        a = D2R((15, -55, 60, 180, -130)[i % 5]); o = r0+(r1-r0)*y/h-d/2+.0045
        at = [o*Sn(a), g0+y, o*C(a)]
        wax += [ball(f"blob{i}", at, [d, e, d], W1 if i % 2 else W2), rod(f"neck{i}", (0, g0+y, 0), at, .0045, W1)]
    g = L("Glass", glass, .08); g["transparency"] = .6
    w = L("Wax", wax, .4); w["emissive"] = .35
    finish(D, v, "Lava lamp: spun metal foot with a waist, tapered red-tinted glass with orange wax blobs, metal cap.",
           {"Metal": "aluminium", "Glass": "glass", "Wax": "wax"}, [L("Metal", foot+cap, .3, .9), g, w], hollow=("Metal", "Glass"),
           mount="surface", sockets={"water": {"for": "water", "at": [0, round(g1-.02, 3), 0], "size": round(2*r1, 3)}}, aka=["mood lamp", "retro lamp"])


# ================================================================= disco ball
def disco_ball(v):
    D = E+"decor/disco_ball"
    R = .15; cy = R
    G = ["#ffffff", "#e6edf4", "#c6d0da", "#f4f7fa", "#ffffff", "#a9b4c0"]
    u = random.Random(3)
    if v == 1:
        glass = [ball("core", [0, cy, 0], 2*R-.006, "#6b737e")]
        rows = 18; da = 180/rows
        for i in range(1, rows-1):
            lat = -90+da*(i+.5); r = R*C(D2R(lat))
            n = max(6, round(2*math.pi*r/.028/3))*3; w = 2*math.pi*r/n-.0022
            for k in range(3):
                t = box("tile", [0, (R-.004)*Sn(D2R(lat)), (R-.004)*C(D2R(lat))], [w, R*D2R(da)-.0022, .008], G[(2*i+k*(1+i % 2)+u.randrange(2)) % 6], rotate=[-lat, 0, 0])
                glass.append(grp(f"row{i}_{k}", [grp("turn", [t], rotate=[0, round(360*k/n+i*7, 2), 0])], at=[0, cy, 0], repeat={"radial": n//3, "radius": 0, "axis": "y"}))
        glass += [ball("pole_top", [0, cy+R-.012, 0], [.074, .022, .074], G[1]), ball("pole_low", [0, cy-R+.012, 0], [.074, .022, .074], G[0])]
    else:
        glass = [ball("ball", [0, cy, 0], 2*R, G[0]), ball("in", [0, cy, 0], 2*R-.02, G[0], mode="sub")]
        glass.append(grp("lats", [box("slab", [0, 0, 0], [.4, .0165, .4], "#4a515c")], at=[0, cy, 0], mode="seam", blend=.0026, repeat=lin(1, 9, 1, 0, .033, 0)))
        glass += [grp(f"mer{i}", [box("m", [0, 0, 0], [.0012, .4, .4], "#4a515c")], at=[0, cy, 0], rotate=[0, 180*i/22, 0], mode="seam", blend=.0026) for i in range(22)]
    top = 2*R
    metal = [cyl("cap", [0, top, 0], .028, .022, "#9aa0a8", round=.25), cyl("collar", [0, top+.015, 0], .019, .012, "#c6cbd1", round=.2),
             cyl("stem", [0, top+.030, 0], .006, .030, "#777d86"), torus("eye", [0, top+.060, 0], .019, .005, "#c6cbd1", axis="z")]
    finish(D, v, "Disco ball: hollow ball of small flat mirror tiles with a metal cap, stem and hanging ring.",
           {"Glass": "mirror_glass", "Metal": "steel"}, [L("Glass", glass, .06, .95), L("Metal", metal, .35, .9)], hollow=("Glass",), mount="ceiling")


# ================================================================= horseshoe
def horseshoe(v):
    D = E+"household/horseshoe"
    I, I2, I3, H = "#8a776b", "#5a4a40", "#a08d7f", .012
    shoe = []
    if v == 1:
        half = [(0, .068, 0, .040), (.027, .063, .018, .036), (.047, .047, .030, .026), (.059, .024, .037, .010), (.062, -.004, .038, -.010), (.058, -.034, .036, -.034), (.052, -.064, .030, -.064)]
        half = smooth(half, 3)
        def quads(n, a, b, y0, y1, c, **k):
            out = []
            for i, (p, q) in enumerate(zip(half, half[1:])):
                P = lambda s, f: (s[0]+(s[2]-s[0])*f, s[1]+(s[3]-s[1])*f)
                pts = [P(p, a), P(q, a), P(q, b), P(p, b)]
                out.append(ext(f"{n}{i}", pts, y0, y1, c, axis="y", mirror="x", **k))
            return out
        shoe += quads("bar", 0, 1, 0, H, I)
        shoe += quads("fuller", .30, .52, H-.0045, H+.01, I2, mode="sub")[6:15]
        holes = [(6, .7), (9, .7), (12, .4), (15, .1)]
        for i, (k, f) in enumerate(holes):
            p, q = half[k], half[k+1]
            x = ((p[0]+(p[2]-p[0])*.41)*(1-f)+(q[0]+(q[2]-q[0])*.41)*f); z = ((p[1]+(p[3]-p[1])*.41)*(1-f)+(q[1]+(q[3]-q[1])*.41)*f)
            shoe.append(box(f"nail{i}", [x, H/2, z], [.0048, .04, .0062], "#241e1b", mode="sub", mirror="x"))
        shoe += [box("calk", [.041, H*.75, -.059], [.020, H*1.5, .013], I3, round=.15, mirror="x", rotate=[0, -6, 0])]
    else:
        def disc(n, z, rx, rz, h, c, **k): return S("cylinder", n, [0, H/2, z], [2*rx, h, 2*rz], c, **k)
        U = lambda n, o, i, c, h=H, **k: grp(n, [disc("o", 0, *o, h, c), disc("i", -.013, *i, h*3, c, mode="sub"),
                                                  box("cut", [0, H/2, -.115], [.2, .1, .11], c, mode="sub")], **k)
        shoe += [U("bar", (.062, .069), (.039, .058), I),
                 grp("fuller", [disc("o", -.001, .0545, .0625, .008, I2), disc("i", -.006, .0485, .060, .02, I2, mode="sub"), box("cut", [0, H/2, -.09], [.2, .1, .11], I2, mode="sub")], at=[0, .0045, 0], mode="sub")]
        for i, a in enumerate((38, 58, 78, 98)):
            shoe.append(box(f"nail{i}", [.0505*Sn(D2R(a)), H/2, -.003+.0615*C(D2R(a))], [.0085, .04, .0068], "#1a1512", mode="sub", mirror="x", rotate=[0, a, 0]))
        shoe += [box("calk", [.046, H*.75, -.057], [.019, H*1.5, .014], I3, round=.15, mirror="x", rotate=[0, -8, 0])]
    finish(D, v, "Horseshoe: worn iron shoe lying flat, with a fullered groove, eight square nail holes right through and raised heel calks.",
           {"Iron": "iron"}, [L("Iron", shoe, .62, .7)], mount="surface", aka=["lucky horseshoe"])


# ================================================================= megaphone
def megaphone(v):
    D = E+"tech/megaphone"
    W, W2, RD, RD2, GY, K = "#e9e4d6", "#cfc9b8", "#c42e2a", "#97201f", "#6e7076", "#1f2023"
    y = .198
    if v == 1: horn = [(.050, -.055), (.053, -.020), (.060, .030), (.072, .085), (.092, .135), (.114, .172)]
    else: horn = [(.054, -.055), (.108, .160), (.112, .172)]
    bore = [(r-.006, z) for r, z in horn]; bore[-1] = (horn[-1][0]-.006, horn[-1][1]+.01); bore[0] = (bore[0][0]-.004, horn[0][1]+.008)
    body = [lz("horn", 0, y, horn, W), lz("bore", 0, y, bore, W2, mode="sub"),
            ring("rim", [0, y, .170], horn[-1][0]+.006, horn[-1][0]-.008, .012, GY, axis="z", round=.6),
            lz("drum", 0, y, [(.046, -.185), (.054, -.176), (.056, -.070), (.052, -.052)], RD),
            ring("band", [0, y, -.058], .060, .03, .012, RD2, axis="z", round=.4),
            ring("back_groove", [0, y, -.158], .07, .0525, .005, RD2, axis="z", mode="sub"),
            lz("back_cap", 0, y, [(.022, -.204), (.040, -.196), (.046, -.184)], RD2),
            grp("slots", [box("slot", [0, .0535, 0], [.007, .012, .060], K)], at=[0, y, -.112], mode="sub") if False else
            grp("slots", [box("slot", [0, .055, -.115], [.007, .012, .055], K, round=.4)], at=[0, y, 0], mode="sub", repeat={"radial": 12, "radius": 0, "axis": "z"}),
            cyl("driver_post", [0, y, .015], .016, .15, W2, axis="z"),
            lz("driver", 0, y, [(.020, .065), (.036, .085), (.036, .125), (.030, .133)], W),
            ring("driver_line", [0, y, .133], .022, .015, .006, W2, axis="z", mode="sub"),
            ]
    body += [box(f"spoke{i}", [0, y, -.01], [.008, .11 if v == 1 else .128, .02], W2, rotate=[0, 0, a]) for i, a in enumerate((0, 90))]
    # grip: a neck under the drum and a raked pistol handle
    body += [ext("neck", [(-.150, .150), (-.062, .150), (-.078, .118), (-.138, .118)], -.020, .020, W, soft=.006),
             grp("grip", [box("stem", [0, -.070, 0], [.034, .145, .040], W, round=.35), box("butt", [0, -.136, .002], [.040, .022, .050], W2, round=.3),
                          box("seam", [0, -.07, 0], [.008, .2, .1], W2, mode="seam", blend=.0015)], at=[0, .140, -.122], rotate=[17, 0, 0]),
             box("trigger", [0, .098, -.098], [.014, .036, .018], RD, round=.4, rotate=[17, 0, 0]),
             box("guard", [0, .082, -.092], [.012, .008, .036], W, round=.3, rotate=[12, 0, 0]),
             box("switch", [.020, .085, -.140], [.008, .018, .012], GY, round=.3),
             box("lug", [0, y+.056, -.10], [.016, .018, .044], RD2, round=.3),
             box("hinge", [0, y+.052, -.062], [.040, .016, .018], W2, round=.3)]
    if v == 2:
        body += [ring(f"ridge{i}", [0, y, z], r+.003, r-.004, .006, W2, axis="z", round=.6) for i, (z, r) in enumerate(((-.015, .0645), (.075, .0855)))]
    metal = [torus("strap_ring", [0, y+.076, -.10], .014, .0048, "#8d939b", axis="x")]
    finish(D, v, "Megaphone: cream horn with a grey rim and a driver in the mouth, red drum with vent slots, raked pistol grip with trigger, strap ring.",
           {"Plastic": "plastic", "Metal": "steel"}, [L("Plastic", body, .42), L("Metal", metal, .3, .9)], hollow=("Plastic",), mount="held")


# ================================================================= siren
def siren(v):
    D = E+"tech/siren"
    K, K2, RD, RD2, SV, AM = "#26272b", "#3a3c42", "#e0231c", "#b4180f", "#d7dbe0", "#ffb020"
    base = [lathe("base", [0, .030, 0], [[.084, -.030], [.084, -.014], [.078, -.008], [.074, .030]], K),
            torus("foot_line", [0, .016, 0], .083, .003, K2), cyl("deck", [0, .063, 0], .069, .008, K2, round=.2),
            cyl("stem", [0, .085, -.004], .010, .045, RD2)]
    if v == 1:
        base += [cyl("screw", [.066, .030, .040], .006, .014, SV, axis="x", round=.3, mirror="x", rotate=None) if False else ball("screw", [.066, .032, .040], .012, "#8d939b", mirror="x")]
        prof = [[.064, -.064], [.062, .022], [.056, .048], [.040, .061], [0, .067]]
        dome = [ring("collar", [0, .069, 0], .072, .058, .016, RD2, round=.2), lathe("dome", [0, .130, 0], prof, RD),
                lathe("cavity", [0, .128, 0], [[.0605, -.070], [.0585, .020], [.052, .044], [.036, .057], [0, .061]], RD, mode="sub"),
                grp("ribs", [box("r", [0, .12, .062], [.0035, .085, .006], RD2)], mode="seam", blend=.0022, repeat={"radial": 24, "radius": 0, "axis": "y"})]
    else:
        dome = [ring("collar", [0, .070, 0], .074, .056, .018, RD2, round=.2), cyl("can", [0, .126, 0], .063, .10, RD), ball("top", [0, .174, 0], [.126, .046, .126], RD),
                cyl("cavity", [0, .12, 0], .0585, .11, RD, mode="sub"), ball("cavity_top", [0, .174, 0], [.117, .036, .117], RD, mode="sub")]
        dome += [torus(f"hoop{i}", [0, h, 0], .0632, .0022, RD2) for i, h in enumerate((.088, .102, .160))]
    refl = [ball("dish", [0, .122, -.010], [.090, .090, .060], SV), ball("hollow", [0, .122, -.002], [.082, .082, .052], "#eef1f4", mode="sub"),
            box("front", [0, .122, .060], [.2, .2, .12], SV, mode="intersect", rotate=None) if False else box("front_cut", [0, .122, .058], [.2, .2, .12], SV, mode="sub"),
            cyl("boss", [0, .122, -.036], .012, .016, SV, axis="z", round=.3), cyl("table", [0, .072, -.008], .030, .012, "#9aa0a8", round=.2), cyl("post", [0, .088, -.030], .007, .040, "#9aa0a8")]
    lamp = [cyl("socket", [0, .110, -.004], .012, .016, RD2), ball("bulb", [0, .127, -.004], [.026, .034, .026], AM)]
    d = L("Plastic_dome", dome, .08); d["transparency"] = .6
    b = L("Lamp", lamp, .2); b["emissive"] = .6
    finish(D, v, "Siren: red ribbed see-through dome on a black round base, chrome dish reflector turning round an amber bulb.",
           {"Plastic": "plastic", "Plastic_dome": "plastic", "Metal_reflector": "aluminium", "Lamp": "glass"},
           [L("Plastic", base, .45), d, L("Metal_reflector", refl, .15, .95), b], hollow=("Plastic", "Plastic_dome", "Lamp"),
           parts={"reflector": {"layers": ["Metal_reflector"], "joint": "spin", "pivot": [0, .122, -.004], "axis": [0, 1, 0]}}, aka=["warning light", "emergency light"])


# ================================================================= toy chest
def toy_chest(v):
    D = E+"toys/toy_chest"
    YL, GR, RD, BL, BL2, WD, WD2 = "#f0c33c", "#4fa352", "#d84a3a", "#2f72c4", "#245896", "#a8743f", "#7d5029"
    W, Dp, T, y0, y1 = .76, .40, .016, .035, .385
    wood, metal, lid, lm = [], [], [], []
    bands = [(y0, .095, RD), (.095, .175, YL), (.175, .240, GR), (.240, .322, YL), (.322, y1, RD)]
    for i, (a, b, c) in enumerate(bands):
        g = .0015 if v == 1 else 0
        o = .004 if (v == 2 and i % 2 == 0) else 0
        wood += [box(f"front{i}", [0, (a+b)/2, Dp/2-T/2], [W+o*2, b-a-g, T+o*2], c, round=.08 if v == 1 else 0),
                 box(f"back{i}", [0, (a+b)/2, -Dp/2+T/2], [W+o*2, b-a-g, T+o*2], c, round=.08 if v == 1 else 0),
                 box(f"side{i}", [W/2-T/2, (a+b)/2, 0], [T+o*2, b-a-g, Dp-T], c, mirror="x", round=.08 if v == 1 else 0)]
    wood += [box("floor", [0, y0+.012, 0], [W-T, .02, Dp-T], WD),
             box("liner_f", [0, .22, Dp/2-T-.002], [W-2*T, .30, .006], WD), box("liner_b", [0, .22, -Dp/2+T+.002], [W-2*T, .30, .006], WD),
             box("liner_s", [W/2-T-.002, .22, 0], [.006, .30, Dp-2*T], WD, mirror="x"),
             box("boards", [0, .2, 0], [.004, .5, Dp-T], WD2, mode="seam", blend=.003, repeat=lin(5, 1, 1, .125, 0, 0))]
    for sx in (W/2-.020, -W/2+.020):
        n = "r" if sx > 0 else "l"; s = 1 if sx > 0 else -1
        for sz in (Dp/2, -Dp/2):
            m = n+("f" if sz > 0 else "b"); t = 1 if sz > 0 else -1
            wood += [box(f"post_f{m}", [sx, .203, sz+t*.004], [.048, .366, .010], BL, round=.2), box(f"post_s{m}", [sx+s*.024, .203, sz-t*.020], [.010, .366, .050], BL, round=.2),
                      box(f"foot{m}", [sx, .021, sz-t*.022], [.055, .042, .055], BL2, round=.2)]
            metal += [ball(f"rivet{m}{i}", [sx, h, sz+t*.010], .016, "#d8dce2") for i, h in enumerate((.065, .205, .355))]
        metal += [torus(f"handle{n}", [s*(W/2+.012), .26, 0], .052, .008, BL, axis="x"),
                  box(f"handle_plate{n}", [s*(W/2+.004), .29, 0], [.012, .040, .15], BL2, round=.3)]
    metal[-2:] and None
    metal += [box("hasp_plate", [0, .325, Dp/2+.008], [.072, .085, .012], BL, round=.4), torus("staple", [0, .310, Dp/2+.018], .012, .005, "#d8dce2", axis="x")]
    # ---- lid, modelled closed, then swung open about the back edge
    pz, py, H = -Dp/2, y1, .115
    def arch(n, ro, w, c, x=0, **k):
        return S("cylinder", n, [x, 0, Dp/2], [2*ro*H/(Dp/2), w, 2*ro], c, axis="x", **k)
    def half(n, x0, w, c, grow=0, th=.014):
        return grp(n, [arch("o", Dp/2+grow, w, c, x0), S("cylinder", "i", [x0, 0, Dp/2], [2*(H-th), w+.1, Dp-2*th], WD, axis="x", mode="sub"),
                       box("up", [x0, .2, Dp/2], [w+.02, .4, Dp+.1], c, mode="intersect")])
    lid += [half("shell", 0, W, YL), half("stripe", 0, .075, GR, .002), half("edge", W/2-.085, .060, RD, .003)]
    lid[-1]["mirror"] = "x"
    lid += [box("rim_f", [0, .012, Dp-.012], [W, .024, .026], RD), box("rim_b", [0, .012, .013], [W, .024, .026], RD),
            box("lining", [0, .02, Dp/2], [W-.05, .012, Dp-.04], WD) if v == 2 else box("batten", [.21, .045, Dp/2], [.035, .012, Dp-.07], WD2, mirror="x")]
    if v == 1:
        lid += [grp("slats", [box("g", [0, 0, 0], [W+.1, .005, .5], WD2)], at=[0, 0, Dp/2], rotate=[a, 0, 0], mode="seam", blend=.0028) for a in (-50, -22, 22, 50)]
    ends = [grp("end", [S("cylinder", "o", [W/2-.012, 0, Dp/2], [2*H, .024, Dp], WD, axis="x"), box("up", [W/2-.012, .2, Dp/2], [.1, .4, .6], WD, mode="intersect")], mirror="x")]
    lid += ends
    straps = [half("strap", W/2-.018, .040, BL, .007, .012), box("strap_lip", [W/2-.018, .012, Dp/2], [.044, .026, Dp+.018], BL, round=.2)]
    straps[0]["mirror"] = "x"; straps[1]["mirror"] = "x"
    lid += straps
    lm += [box("hasp", [0, .022, Dp+.008], [.050, .080, .012], BL, round=.45), ball("hasp_rivet", [0, .034, Dp+.016], .016, "#d8dce2"),
           grp("hinge", [cyl("barrel", [.22, 0, -.006], .011, .08, BL2, axis="x", round=.2), box("leaf", [.22, .016, -.001], [.06, .036, .008], BL2)], mirror="x")]
    swing = lambda kids: [grp("swung", kids, at=[0, py, pz], rotate=[-100, 0, 0])]
    finish(D, v, "Toy chest: open painted wooden chest of coloured boards with blue metal corners, handles and hasp, arched lid swung back. Toys are separate assets.",
           {"Wood": "lumber", "Metal": "steel", "Wood_lid": "lumber", "Metal_lid": "steel"},
           [L("Wood", wood, .6), L("Metal", metal, .4, .5), L("Wood_lid", swing(lid), .6), L("Metal_lid", swing(lm), .4, .5)],
           hollow=("Metal", "Metal_lid"),
           parts={"lid": {"layers": ["Wood_lid", "Metal_lid"], "joint": "hinge", "pivot": [0, py, pz], "axis": [1, 0, 0]}}, aka=["toy trunk"])


# ================================================================= eight ball
def eight_ball(v):
    D = E+"toys/eight_ball"
    R = .02858
    el = 24
    at = [0, R, 0]
    def cap(n, ro, rs, c, **k):
        return grp(n, [ball("s", [0, 0, 0], 2*ro, c), cyl("c", [0, 0, R], rs, 2*R*.9, c, axis="z", mode="intersect")], at=at, rotate=[-el, 0, 0], **k)
    b = [ball("ball", at, 2*R, "#141416")]
    if v == 1: b += [cap("spot", R+.00025, .0118, "#f4f1e8")]
    else: b += [cap("groove", R+.001, .0129, "#08080a", mode="sub"), cap("spot", R, .0122, "#f4f1e8")]
    finish(D, v, "Eight ball: glossy black pool ball with a plain white round spot and no digit.",
           {"Ball": "plastic"}, [L("Ball", b, .06)], mount="surface")


# ================================================================= music box
def music_box(v):
    D = E+"toys/music_box"
    WD, WD2, WD3, BR, BR2, PK, PK2, SK, HR = "#9c5a32", "#743f22", "#b06c3e", "#d2a84e", "#8f6c2c", "#f2b8c4", "#e292a6", "#f0c9ac", "#4a2a18"
    n = 6 if v == 1 else 8
    R = .100
    ap = R*C(math.pi/n)
    face = 0 if n == 8 else 30
    def poly(nm, y, h, r, c, **k): return S("polygon", nm, [0, y, 0], [2*r, h, 2*r], c, points=n, rotate=[0, 30 if n == 6 else 22.5, 0], **k)
    wood = [ball("foot", [(R-.012)*Sn(D2R(a)), .012, (R-.012)*C(D2R(a))], [.030, .026, .030], WD2) for a in ((30, 90, 150, 210, 270, 330) if n == 6 else (45, 135, 225, 315))]
    wood += [poly("plinth", .030, .016, R+.008, WD), poly("step", .042, .010, R+.001, WD2), poly("body", .083, .074, R-.008, WD3),
             poly("cornice", .124, .010, R+.001, WD2), poly("lid", .135, .016, R+.006, WD), poly("top", .147, .010, R-.012, WD3)]
    brass = []
    ai = (R-.008)*C(math.pi/n)
    start = 0 if n == 8 else 0
    # flat faces of the hexagon / octagon
    probe = [360*i/n+(0 if n == 6 else 0) for i in range(n)]
    pw = 2*ai*math.tan(math.pi/n)
    panel = [box("frame", [0, .083, ai], [pw*.80, .052, .005], WD2), box("field", [0, .083, ai+.0022], [pw*.68, .040, .004], WD),
             ]
    orn = [torus("rosette", [0, .083, ai+.004], .009, .0028, BR, axis="z"), ball("boss", [0, .083, ai+.004], [.008, .008, .007], BR),
           torus("curl_a", [pw*.21, .083, ai+.004], .007, .0024, BR, axis="z"), torus("curl_b", [-pw*.21, .083, ai+.004], .007, .0024, BR, axis="z")]
    orn += [ball(f"sprig{i}", [x*pw, .083+y, ai+.004], [.012, .0055, .006], BR, rotate=[0, 0, a]) for i, (x, y, a) in enumerate(((.12, .013, 30), (-.12, .013, -30), (.12, -.013, -30), (-.12, -.013, 30), (.30, 0, 0), (-.30, 0, 0)))]
    wood.append(turned("panels", panel, n))
    brass.append(turned("ornaments", orn, n))
    brass += [cyl("disc", [0, .155, 0], .064, .008, BR, round=.15), ring("disc_rim", [0, .161, 0], .066, .058, .006, BR2, round=.4),
              torus("disc_line", [0, .160, 0], .036, .0016, BR2)]
    # crank on the right
    cx = ai
    crank = [cyl("axle", [cx+.020, .100, 0], .0055, .046, BR2, axis="x"), box("arm", [cx+.042, .117, 0], [.009, .044, .012], BR, round=.3),
             rod("handle", (cx+.040, .136, 0), (cx+.064, .136, 0), .0048, BR, round=0), lathe("knob", [cx+.072, .136, 0], [[.005, -.012], [.0095, -.002], [.008, .008], [0, .012]], WD2, rotate=[0, 0, -90])]
    brass.append(cyl("bush", [cx+.002, .100, 0], .012, .008, BR2, axis="x", round=.3))
    # the dancer, on one toe
    y = .160
    d = [cyl("pin", [0, y+.004, 0], .010, .008, "#e7ddd0", round=.4),
         rod("leg", (0, y+.004, 0), (0, y+.062, 0), .0052, SK), ball("shoe", [0, y+.012, 0], [.012, .022, .012], PK2),
         rod("leg2_a", (.004, y+.058, 0), (.022, y+.038, .004), .0048, SK), rod("leg2_b", (.022, y+.038, .004), (.004, y+.022, .004), .0042, SK),
         lathe("tutu", [0, y+.064, 0], [[.040, -.008], [.034, -.002], [.012, .008]], PK),
         grp("frill", [box("f", [0, y+.060, .040], [.005, .03, .016], PK2)], mode="sub", repeat={"radial": 16, "radius": 0, "axis": "y"}),
         lathe("bodice", [0, y+.088, 0], [[.0085, -.018], [.0095, -.006], [.013, .010], [.008, .018]], PK),
         rod("neck", (0, y+.102, 0), (0, y+.114, 0), .0042, SK),
         ball("head", [0, y+.122, 0], [.023, .026, .024], SK), ball("hair", [0, y+.127, -.004], [.026, .022, .025], HR), ball("bun", [0, y+.137, -.009], .012, HR),
         ball("eye", [.0045, y+.122, .0112], .0028, "#2a1a14", mirror="x"), ball("face_cut", [0, y+.118, .0145], [.022, .022, .006], SK) if False else ball("lip", [0, y+.115, .0108], [.005, .0025, .002], "#c25e6a")]
    for s in (1, -1):
        d += [rod(f"arm_u{s}", (s*.011, y+.100, 0), (s*.028, y+.118, 0), .0038, SK), rod(f"arm_f{s}", (s*.028, y+.118, 0), (s*.019, y+.146, .002), .0034, SK),
              ball(f"hand{s}", [s*.014, y+.152, .002], [.012, .009, .007], SK, rotate=[0, 0, s*35])]
    finish(D, v, "Music box: many-sided wooden box on bun feet with brass ornaments, a brass turntable, a ballerina in a pink tutu and a side crank.",
           {"Wood": "pine", "Brass": "brass", "Brass_crank": "brass", "Porcelain_dancer": "porcelain"},
           [L("Wood", wood, .4), L("Brass", brass, .3, .85), L("Brass_crank", crank, .3, .85), L("Porcelain_dancer", [grp("dancer", d, at=[0, round(y*.2, 4), 0], size=.8)], .25)],
           hollow=("Wood", "Brass"), mount="surface",
           parts={"crank": {"layers": ["Brass_crank"], "joint": "spin", "pivot": [round(cx, 4), .100, 0], "axis": [1, 0, 0]},
                  "dancer": {"layers": ["Porcelain_dancer"], "joint": "spin", "pivot": [0, round(y, 4), 0], "axis": [0, 1, 0]}},
           sockets={"head": {"takes": "head", "at": [0, round(y*.2+.8*(y+.134), 3), 0], "size": .021}})


# ================================================================= cuckoo clock
def cuckoo_clock(v):
    D = E+"decor/cuckoo_clock"
    WD, WD2, WD3, WD4, CR, BR, IR = "#a5693a", "#7c4a28", "#bd824c", "#50301a", "#efe6cf", "#c9a14e", "#5d3a22"
    W, y0, y1, Dp = .28, .300, .545, .12
    rise = .150
    slope = math.degrees(math.atan2(rise, W/2))
    zf = Dp/2
    house = [box("body", [0, (y0+y1)/2, 0], [W, y1-y0, Dp], WD),
             ext("gable", [(-W/2, y1), (W/2, y1), (0, y1+rise)], -zf, zf, WD, axis="z"),
             box("cavity", [0, (y0+y1)/2, 0], [W-.02, y1-y0-.02, Dp-.02], WD4, mode="sub"),
             ext("loft", [(-W/2+.02, y1), (W/2-.02, y1), (0, y1+rise-.022)], -zf+.01, zf-.01, WD4, axis="z", mode="sub"),
             box("doorway", [0, .575, zf], [.052, .046, .07], WD4, mode="sub"),
             cyl("arch", [0, .598, zf], .026, .07, WD4, axis="z", mode="sub"),
             box("courses", [0, .4, zf], [W+.02, .004, .006], WD2, mode="seam", blend=.0025, repeat=lin(1, 7, 1, 0, .036, 0)) if v == 2 else
             box("boards", [0, .48, zf], [.004, .40, .006], WD2, mode="seam", blend=.0025, repeat=lin(8, 1, 1, .036, 0, 0))]
    # roof: two boards with shingle courses and toothed bargeboards
    ln = math.hypot(W/2, rise)+.075
    ux, uy = C(D2R(slope)), Sn(D2R(slope))
    apex = y1+rise
    for s, nm in ((1, "r"), (-1, "l")):
        def along(t, lift=0): return [s*(t*ux+lift*uy), apex-t*uy+lift*ux]
        x, y = along(ln/2-.008, .008)
        kids = [box("board", [0, 0, 0], [ln, .022, Dp+.075], WD2, round=.1),
                box("courses", [0, .012, 0], [.005, .012, Dp+.1], WD4, mode="sub", repeat=lin(8, 1, 1, ln/8, 0, 0))]
        if v == 2: kids.append(box("cross", [0, .012, 0], [ln+.1, .012, .004], WD4, mode="sub", repeat=lin(1, 1, 7, 0, 0, .026)))
        house.append(grp(f"roof_{nm}", kids, at=[x, y, .012], rotate=[0, 0, -s*slope]))
        for i in range(10):
            tx, ty = along(.022+i*(ln-.03)/10, -.008)
            house.append(cyl(f"tooth_{nm}{i}", [tx, ty, zf+.042], .014, .012, WD3, axis="z", round=.2))
        bx, by = along(ln/2-.008, .006)
        house.append(box(f"barge_{nm}", [bx, by, zf+.046], [ln, .024, .012], WD3, rotate=[0, 0, -s*slope], round=.15))
    house += [ball("finial", [0, apex+.030, zf+.03], [.034, .048, .034], WD3), cyl("finial_neck", [0, apex+.012, zf+.03], .008, .02, WD2),
              box("ridge", [0, apex+.006, .012], [.028, .020, Dp+.078], WD3, round=.3)]
    # shelf under the house, door ledge, carved apron, posts
    house += [box("shelf", [0, y0, .012], [W+.075, .022, Dp+.045], WD3, round=.15), box("shelf_low", [0, y0-.016, .008], [W+.03, .014, Dp+.02], WD2, round=.15),
              box("ledge", [0, .548, zf+.014], [.095, .012, .034], WD3, round=.2),
              box("post", [W/2-.014, (y0+y1)/2, zf+.004], [.024, y1-y0, .016], WD3, mirror="x", round=.2)]
    def leaf(n, x, y, z, l, w, a, c):
        return grp(n, [ball("blade", [0, l/2, 0], [w, l, .020], c), box("vein", [0, l/2, .010], [.003, l*.85, .010], WD4, mode="sub")], at=[x, y, z], rotate=[0, 0, a])
    for i, a in enumerate((0, -42, 42, -88, 88)):
        house.append(leaf(f"apron{i}", 0, y0-.012, zf+.010, -(.064-abs(a)*.0002), .030, a, WD3))
    for s in (1, -1):
        for i, a in enumerate((-10, -55, -105, -150) if v == 1 else (-30, -90, -140)):
            house.append(leaf(f"side{s}{i}", s*(W/2-.020), .355, zf+.014+i*.0015, .072, .036, s*a, WD3 if i % 2 else WD2))
        house.append(ball(f"rose{s}", [s*(W/2-.020), .355, zf+.022], [.030, .030, .022], WD3))
        house.append(leaf(f"eave{s}", s*.050, .625, zf+.004, .052, .026, s*-75, WD3))
    # dial
    cyd = .418
    house += [cyl("dial_frame", [0, cyd, zf+.008], .088, .018, WD2, axis="z", round=.25), ring("dial_bead", [0, cyd, zf+.017], .085, .070, .008, WD3, axis="z", round=.5),
              cyl("dial_face", [0, cyd, zf+.015], .068, .008, WD2, axis="z")]
    brass = [ring("chapter", [0, cyd, zf+.0195], .066, .048, .003, CR, axis="z"), cyl("centre", [0, cyd, zf+.029], .008, .014, BR, axis="z", round=.3)]
    brass += [box(f"mark{i}", [.057*Sn(D2R(30*i)), cyd+.057*C(D2R(30*i)), zf+.0215], [.0045, .013 if i % 3 == 0 else .009, .004], WD4, rotate=[0, 0, -30*i]) for i in range(12)]
    for n, a, l, w, z in (("hour", -60, .040, .010, .026), ("minute", 62, .057, .0065, .032)):
        brass.append(box(n, [l/2*Sn(D2R(a)), cyd+l/2*C(D2R(a)), zf+z], [w, l, .004], CR, rotate=[0, 0, -a], round=.4))
    # chains and weights
    for s in (1, -1):
        x = s*.075
        brass.append(grp(f"chain{s}", [torus("link_a", [0, 0, 0], .0065, .0028, BR, axis="z"), torus("link_b", [0, .0105, 0], .0065, .0028, BR, axis="x")],
                         at=[x, .202, .025], repeat=lin(1, 9, 1, 0, .021, 0)))
    weights = []
    for s, top in ((1, .108), (-1, .108)):
        x = s*.075
        weights += [lathe(f"cone{s}", [x, .054, .025], [[.008, -.054], [.020, -.036], [.026, -.006], [.022, .026], [.009, .046]], IR),
                    cyl(f"cap{s}", [x, .102, .025], .009, .012, WD4, round=.3)]
        for i, (h, r) in enumerate(((.018, .0145), (.032, .0195), (.047, .023), (.062, .0225), (.076, .0195), (.089, .014))):
            weights.append(grp(f"scales{s}{i}", [ball("sc", [0, 0, r], [.016, .012, .010], WD3 if i % 2 else IR, rotate=[30, 0, 0])], at=[x, h, .025], rotate=[0, i*25, 0],
                               repeat={"radial": 8, "radius": 0, "axis": "y"}))
    pend = [rod("rod", (0, .295, -.012), (0, .150, .004), .007, WD2, round=0),
            cyl("bob", [0, .140, .006], .038, .016, WD3, axis="z", round=.3), ring("bob_ring", [0, .140, .015], .030, .022, .004, WD2, axis="z"),
            leaf("bob_leaf", 0, .118, .012, .044, .024, 0, WD)]
    # the door stands open, the bird leans out on its perch
    door = [grp("leaf", [box("panel", [.026, .575, 0], [.050, .046, .008], WD3), cyl("top", [.026, .598, 0], .025, .008, WD3, axis="z"),
                         box("panel_groove", [.026, .582, .004], [.030, .046, .005], WD2, mode="seam", blend=.002)],
                at=[-.026, 0, zf+.004], rotate=[0, -112, 0])]
    BD, BD2 = "#d9a63c", "#b4542f"
    bird = [box("perch", [0, .562, zf-.005], [.016, .012, .075], WD2), ball("body", [0, .582, zf+.020], [.028, .030, .042], BD), ball("head", [0, .600, zf+.035], .024, BD),
            lathe("beak", [0, .599, zf+.052], [[.006, -.008], [0, .008]], BD2, rotate=[90, 0, 0]), ball("eye", [.0095, .605, zf+.042], .0045, "#1c1410", mirror="x"),
            ball("wing", [.013, .582, zf+.015], [.008, .020, .030], BD2, mirror="x"), box("tail", [0, .588, zf-.004], [.014, .007, .030], BD2, rotate=[25, 0, 0])]
    K_ = .96  # fit inside max_dim_m
    fit = lambda x: [grp("fit", x, size=K_)]
    finish(D, v, "Cuckoo clock: carved gabled wooden house with shingled roof, leaves, a plain dial with marks, a bird at its open door, pendulum and two pine cone weights on chains.",
           {"Wood": "pine", "Brass": "brass", "Iron": "cast_iron", "Wood_pendulum": "lumber", "Wood_door": "lumber", "Wood_bird": "lumber"},
           [L("Wood", fit(house), .65), L("Brass", fit(brass), .35, .8), L("Iron", fit(weights), .7, .3), L("Wood_pendulum", fit(pend), .6), L("Wood_door", fit(door), .6), L("Wood_bird", fit(bird), .55)],
           mount="wall",
           parts={"pendulum": {"layers": ["Wood_pendulum"], "joint": "hinge", "pivot": [0, round(.295*K_, 4), round(-.012*K_, 4)], "axis": [0, 0, 1]},
                  "door": {"layers": ["Wood_door"], "joint": "hinge", "pivot": [round(-.026*K_, 4), round(.575*K_, 4), round((zf+.004)*K_, 4)], "axis": [0, 1, 0]},
                  "bird": {"layers": ["Wood_bird"], "joint": "slide", "pivot": [0, round(.582*K_, 4), round(zf*K_, 4)], "axis": [0, 0, 1]}}, aka=["wall clock"])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        name, _, v = a.partition(":")
        for n in ([int(v)] if v else [1, 2]): globals()[name](n)
