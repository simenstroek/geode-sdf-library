"""Japanese set, batch AC (temple bell, jizo, komainu, offering box).  python tools/designs/jp_AC.py [id ...]  writes the next free candidate."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from sdfkit import *

ROOT = pathlib.Path(__file__).resolve().parents[2]
DKW, AGW, PALE, IRON = "#5b3b28", "#8a6242", "#b58a5c", "#3b3f45"
ST, ST3, DKST, ST_L = "#9a9c94", "#7d8079", "#5f635f", "#a9aba2"
BZ, BZ2, BZ_D, GOLD, VM, VD, DARK = "#6f7f5f", "#83936f", "#4b5741", "#c39a3c", "#b8432f", "#8a2f22", "#2a2621"


def spl(n, pts, c, blend=0, **k): return {"name": n, "points": [[round(v, 4) for v in p] for p in pts], "curvature": 1, "spline_behavior": "smooth", "color": c, "blend": blend, **k}
def rod(n, a, b, r, c, **k): return {"name": n, "brush": "cylinder", "from": list(a), "to": list(b), "radius": r, "color": c, "blend": 0, "round": 0, **k}


def twist(n, path, u, v, r, c, turns=4, N=21, phase=0):
    """One strand of a two-strand rope: a spline wound round path(t) in the plane of u, v (call twice, phase 0 and pi)."""
    pts = []
    for i in range(N):
        t = i/(N-1); a = 2*math.pi*turns*t+phase; q = path(t)
        pts.append([q[k]+r*.55*(math.cos(a)*u[k]+math.sin(a)*v[k]) for k in range(3)]+[r*.7])
    return spl(n, pts, c)
def strands(n, path, u, v, r, c, turns=4, N=21):
    return [twist(f"{n}{i}", path, u, v, r, c, turns, N, i*math.pi) for i in range(2)]


# ---------------- bonsho ----------------
def bell_bonsho():
    B = .72                                           # bell mouth
    R = lambda h: .50 - .07*min(1, max(0, h/1.1))     # body radius at height h above the mouth
    prof = [[.50, 0], [.535, .05], [.50, .12], [.475, .35], [.455, .70], [.43, 1.08], [.40, 1.20], [.30, 1.30], [.14, 1.36], [0, 1.37]]
    body = lathe("body", [0, B+.685, 0], [[r, h-.685] for r, h in prof], BZ)
    def field(n, y0, y1):
        return grp(n, [cyl("o", [0, (y0+y1)/2, 0], .62, y1-y0, BZ_D), cyl("i", [0, (y0+y1)/2, 0], R((y0+y1)/2-B)-.016, 1, BZ_D, mode="sub")], mode="sub")
    lip = [cyl("lip", [0, B+.045, 0], .548, .09, BZ2, round=.3), ball("scallop", [0, B-.012, 0], [.21, .10, .21], BZ2, mode="sub", repeat=rad(8, .575))]
    hollow = lathe("hollow", [0, B+.55, 0], [[.45, -.65], [.40, -.25], [.37, .35], [.25, .55], [0, .60]], BZ_D, mode="sub")
    bands = [cyl(f"band{i}", [0, B+h, 0], R(h)+.018, w, BZ2) for i, (h, w) in enumerate([(.17, .035), (.52, .034), (.60, .034), (1.07, .035), (1.15, .022)])]
    ribs = grp("Kesa_ribs", [box("rib", [0, B+.66, 0], [.10, 1.0, .062], BZ2, round=.15, repeat=rad(4, .462)), box("rib_line", [0, B+.66, 0], [.018, 1.02, .03], BZ_D, mode="sub", repeat=rad(4, .497))])
    bosses = [grp("Bosses", [ball("boss", [0, 0, 0], .07, BZ2, repeat=rad(20, .448))], at=[0, B+.74, 0], repeat=lin(1, 3, 1, 0, .105, 0))]
    def lotus(n):
        return grp(n, [cyl("seat", [0, 0, 0], .175, .07, BZ_D, axis="z", round=.2),
                       ball("petal", [0, 0, .032], [.095, .095, .06], BZ2, repeat=rad(8, .115, "z")),
                       cyl("heart_disc", [0, 0, .045], .075, .05, BZ2, axis="z", round=.3),
                       ball("seed", [0, 0, .07], .028, BZ_D, repeat=rad(6, .04, "z")), ball("heart", [0, 0, .072], .034, GOLD)])
    seats = [grp("Tsukiza", [grp("turn", [lotus("face")], at=[.475, B+.36, 0], rotate=[0, 90, 0])], mirror="x")]
    Y = B+1.37
    ryuzu = [cyl("crown_plate", [0, Y-.01, 0], .20, .06, BZ2, round=.25),
             grp("loop", [cyl("o", [0, Y+.11, 0], .185, .10, BZ_D, axis="z", round=.25), cyl("i", [0, Y+.11, 0], .085, .3, BZ_D, axis="z", mode="sub"),
                          box("lower", [0, Y-.17, 0], [.5, .34, .3], BZ_D, mode="sub")]),
             grp("dragon", [ball("head", [.165, Y+.085, 0], [.15, .13, .15], BZ2), box("snout", [.245, Y+.085, 0], [.11, .055, .11], BZ2, round=.4, rotate=[0, 0, -12]),
                            box("jaw", [.225, Y+.012, 0], [.12, .04, .10], BZ2, round=.3, rotate=[0, 0, -28]),
                            ball("eye", [.185, Y+.125, .062], .045, GOLD, mirror="z"),
                            spl("horn", [(.15, Y+.12, .03, .028), (.15, Y+.20, .05, .022), (.20, Y+.25, .055, .010)], GOLD, mirror="z"),
                            spl("mane", [(.11, Y+.16, 0, .040), (.04, Y+.27, 0, .026), (0, Y+.30, 0, .012)], BZ2)], mirror="x")]
    bell = [grp("Bell", [body, field("field_high", B+.66, B+1.03), field("field_low", B+.23, B+.47), *bands, *lip, hollow]), ribs, *bosses, *seats, grp("Ryuzu", ryuzu)]

    # hanger, striker ropes
    BY = 2.64                                         # main beam centre
    link = [grp("hanger", [cyl("o", [0, Y+.34, 0], .095, .055, IRON, axis="x"), cyl("i", [0, Y+.34, 0], .05, .3, IRON, axis="x", mode="sub")]),
            box("strap", [0, BY, 0], [.10, .25, .29], IRON, round=.05)]
    SY, SX = B+.36, .66                               # striker height, inner end
    link += [grp("striker_bands", [cyl("band", [0, 0, 0], .13, .06, IRON, axis="x", repeat=lin(3, 1, 1, .29, 0, 0))], at=[SX+.47, SY, 0])]
    straw = "#d9bf7a"
    wood = [cyl("striker", [SX+.50, SY, 0], .115, .96, PALE, axis="x", round=.12),
            cyl("worn_end", [SX+.03, SY, 0], .128, .08, "#d2b488", axis="x", round=.7),
            box("split", [SX, SY, 0], [.16, .010, .3], AGW, mode="seam", blend=.012)]
    for i, x in enumerate((SX+.18, SX+.76)):
        line = lambda t, x=x: (x, 2.86+(SY+.08-2.86)*t, .20+(.07-.20)*t)
        wood += [grp(f"ropes{i}", strands("s", line, (1, 0, 0), (0, 0, 1), .030, straw), mirror="z")]
    pull = lambda t: (SX+.94+.06*t, SY-.04-.46*t, 0)
    wood += [grp("pull", strands("s", pull, (1, 0, 0), (0, 0, 1), .028, straw, turns=2, N=11)),
             lathe("pull_knot", [SX+1.005, SY-.55, 0], [[0, -.10], [.06, -.07], [.03, .03], [.045, .05], [0, .08]], "#b09a5e"),
             box("striker_beams", [SX+.47, 2.91, 0], [.13, .15, 1.30], PALE, round=.1, repeat=lin(2, 1, 1, .58, 0, 0)),
             box("beam_keys", [SX+.47, 2.91, .66], [.15, .17, .04], "#e6dfcd", round=.1, repeat=lin(2, 1, 1, .58, 0, 0), mirror="z")]
    # frame: four battered posts, two cross beams, the bell beam
    PX, PZ, lean = .93, .70, 4.0
    post = grp("Posts", [grp("post", [box("shaft", [0, 1.32, 0], [.19, 2.42, .19], AGW, round=.1),
                                     box("foot_block", [0, .19, 0], [.27, .16, .27], PALE, round=.1),
                                     box("neck", [0, 2.44, 0], [.23, .10, .23], PALE, round=.1)],
                             at=[PX, 0, PZ], rotate=[-lean, 0, lean])], mirror="xz")
    zt = PZ - 2.6*math.tan(math.radians(lean)); xt = PX - 2.6*math.tan(math.radians(lean))
    zm = PZ - 1.95*math.tan(math.radians(lean)); xm = PX - 1.95*math.tan(math.radians(lean)); zl = PZ - .5*math.tan(math.radians(lean)); xl = PX - .5*math.tan(math.radians(lean))
    frame = [post,
             box("cross_beam", [xt, 2.56, 0], [.18, .18, 2*zt+.55], "#9b7450", round=.08, mirror="x"),
             box("bell_beam", [.10, BY+.10, 0], [2.75, .22, .24], "#a57c55", round=.1),
             box("beam_cap", [1.50, BY+.10, 0], [.07, .25, .27], "#e6dfcd", round=.1),
             box("beam_cap_b", [-1.30, BY+.10, 0], [.07, .25, .27], "#e6dfcd", round=.1),
             box("cross_caps", [xt, 2.56, zt+.29], [.20, .20, .05], "#e6dfcd", round=.1, mirror="xz"),
             box("tie_caps", [-1.30, 2.78, zt], [.05, .15, .16], "#e6dfcd", round=.1, mirror="z"),
             box("tie_caps_b", [1.59, 2.78, zt], [.05, .15, .16], "#e6dfcd", round=.1, mirror="z"),
             box("top_tie", [.145, 2.78, zt], [2.87, .13, .14], "#9b7450", round=.1, mirror="z"),
             box("nuki_side", [xm, 2.22, 0], [.09, .14, 2*zm+.40], PALE, round=.1, mirror="x"),
             box("sill_back", [0, .50, -zl], [2*xl+.40, .12, .09], PALE, round=.1),
             box("sill_side", [xl, .50, 0], [.09, .12, 2*zl+.40], PALE, round=.1, mirror="x"),
             box("wedge", [xl, .50, zl+.17], [.05, .19, .05], "#e6dfcd", round=.1, mirror="xz"),
             box("wedge_high", [xm, 2.22, zm+.17], [.05, .21, .05], "#e6dfcd", round=.1, mirror="xz"),
             grp("braces", [horn("brace", [xt-.40, 2.14, zt], .37, .10, .06, 0, 90, .08, AGW)], mirror="xz"),
             ]
    stone = [box("kidan", [0, .08, 0], [2.50, .16, 2.00], ST3, round=.04),
             box("top_slab", [0, .165, 0], [2.30, .05, 1.80], ST, round=.1),
             box("joint_x", [0, .09, 0], [.02, .3, 2.4], DKST, mode="seam", blend=.022, repeat=lin(4, 1, 1, .60, 0, 0)),
             box("joint_z", [0, .09, 0], [2.9, .3, .02], DKST, mode="seam", blend=.022),
             box("post_stones", [PX-.01, .21, PZ-.01], [.38, .08, .38], DKST, round=.3, mirror="xz")]
    about = ("Bonsho in an open four-post frame. Mass: a lathe bell, hollow from below; battered square posts, two cross beams carrying the bell beam, on a jointed stone base. "
             "Repeats: moulded bands, four kesa ribs, boss grid, lotus striking seats mirrored, dragon-head loop hanger with jewel; iron hanger strap; log striker slung on two ropes from the beam end.")
    return about, [L("Metal", bell+link, .45, 1), L("Wood", wood+frame, .8), L("Stone", stone, .9)]


# ---------------- jizo ----------------
def jizo_statue():
    T = .36                                           # lotus top
    prof = [(.215, T), (.20, T+.08), (.175, T+.30), (.185, T+.46), (.19, T+.56), (.165, T+.63), (.09, T+.68), (.065, T+.76)]
    def rr(y):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0+(r1-r0)*(y-y0)/(y1-y0)
        return prof[0][0]
    def on(x, y, out=0.0):
        r = rr(y)+out; return (x, y, math.sqrt(max(0, r*r-x*x)))
    def robe(n, c, g=0, **k):
        mid = T+.38
        return lathe(n, [0, mid, 0], [[r+g, y-mid] for r, y in prof], c, **k)
    hy = 1.19
    def fold(n, xy, rads, back=False, c=ST3, **k):
        pts = []
        for (x, y), w in zip(xy, rads):
            x_, y_, z = on(x, y, .006); pts.append((x_, y_, -z if back else z, w))
        return spl(n, pts, c, **k)
    body = [robe("robe", ST),
            ball("shoulders", [0, T+.55, -.005], [.42, .21, .30], ST, blend=.05),
            # front: two crossing lapels in a V, left over right, each with a sharp groove under it
            fold("lap_under", [(-.15, T+.46), (-.07, T+.33), (.03, T+.22)], (.010, .012, .006), c=ST_L),
            fold("lap_over", [(.16, T+.46), (.06, T+.31), (-.07, T+.17)], (.012, .014, .006), c=ST_L),
            fold("v_under", [(-.15, T+.42), (-.075, T+.29), (-.02, T+.23)], (.004, .016, .004), mode="sub"),
            fold("v_over", [(.16, T+.42), (.06, T+.27), (-.08, T+.13)], (.004, .019, .004), mode="sub"),
            fold("v_low", [(.14, T+.27), (.05, T+.14), (-.03, T+.045)], (.004, .015, .008), mode="sub"),
            fold("hang", [(.085, T+.18), (.095, T+.10), (.10, T+.02)], (.003, .011, .015), mode="sub", mirror="x"),
            fold("back_under", [(-.14, T+.55), (-.06, T+.45), (.02, T+.37)], (.008, .013, .006), back=True, c=ST_L),
            fold("back_over", [(.15, T+.55), (.05, T+.42), (-.05, T+.32)], (.010, .014, .006), back=True, c=ST_L),
            fold("back_v_under", [(-.14, T+.51), (-.065, T+.41), (-.01, T+.36)], (.003, .016, .003), back=True, mode="sub"),
            fold("back_v_over", [(.15, T+.51), (.05, T+.37), (-.07, T+.24)], (.003, .018, .003), back=True, mode="sub"),
            fold("back_long", [(.10, T+.28), (.12, T+.15), (.13, T+.02)], (.003, .014, .014), back=True, mode="sub", mirror="x"),
            fold("back_mid", [(-.02, T+.19), (-.035, T+.10), (-.045, T+.02)], (.003, .012, .014), back=True, mode="sub"),
            box("hem", [0, T+.045, 0], [.6, .014, .6], ST3, mode="seam", blend=.012),
            ball("toe", [.06, T+.005, .21], [.085, .055, .09], ST_L, mirror="x"),
            # arms, with square sleeve ends hanging from the forearms
            grp("Arms", [spl("arm", [(.155, T+.57, -.01, .060), (.205, T+.44, .045, .058), (.155, T+.435, .15, .046), (.11, T+.47, .19, .036)], ST),
                         grp("sleeve", [box("flap", [0, 0, 0], [.075, .23, .14], ST, round=.25), box("mouth", [0, -.115, 0], [.032, .09, .10], ST3, mode="sub"),
                                        box("crease", [.04, -.01, .025], [.02, .20, .016], ST3, mode="sub", rotate=[12, 0, 0])], at=[.19, T+.32, .065], rotate=[-8, 0, 7])], mirror="x", blend=.008),
            ]
    head = [ball("skull", [0, hy, .005], [.275, .29, .265], ST_L),
            ball("chin", [0, hy-.065, .035], [.19, .14, .19], ST_L, blend=.04),
            cyl("neck", [0, hy-.14, 0], .062, .11, ST_L, blend=.02),
            ring("neck_fold", hy-.150, hy-.140, .09, .055, ST3, mode="sub"),
            spl("brow", [(.012, hy+.028, .139, .003), (.05, hy+.047, .139, .004), (.098, hy+.030, .112, .002)], ST3, mode="sub", mirror="x"),
                         spl("lid", [(.018, hy-.002, .130, .004), (.05, hy-.018, .128, .012), (.09, hy, .108, .004)], DARK, mode="sub", mirror="x"),
            grp("Face_ears", [
                         ball("ear", [.138, hy-.025, -.005], [.035, .12, .065], ST_L),
                         ball("ear_hollow", [.158, hy-.005, 0], [.022, .06, .035], ST3, mode="sub")], mirror="x"),
            spl("nose", [(0, hy+.015, .128, .008), (0, hy-.032, .148, .020)], ST_L, blend=.018),
            spl("mouth", [(-.032, hy-.060, .126, .003), (-.011, hy-.070, .131, .007), (.011, hy-.070, .131, .007), (.032, hy-.060, .126, .003)], DARK, mode="sub"),
            ball("urna", [0, hy+.055, .128], .024, ST3)]
    hands = [grp("Hands", [ball("palm", [.088, T+.47, .20], [.085, .055, .085], ST_L), box("fingers", [.066, T+.47, .23], [.007, .08, .06], ST3, mode="sub", repeat=lin(2, 1, 1, .022))]),
             ball("palm_r", [-.165, T+.47, .195], [.085, .08, .08], ST_L),
             box("fingers_r", [-.19, T+.47, .23], [.08, .007, .05], ST3, mode="sub", repeat=lin(1, 2, 1, 0, .024)),
             lathe("jewel", [.082, T+.545, .205], [[0, -.055], [.045, -.035], [.052, 0], [.03, .035], [.008, .055], [0, .078]], ST_L),
             ring("jewel_band", T+.522, T+.534, .058, .035, ST3, at=(.082, 0, .205))]
    SX, SZ = -.185, .20
    staff = [cyl("rod", [SX, T+.41, SZ], .017, .86, DKST),
             cyl("collar", [SX, T+.81, SZ], .030, .035, ST3, round=.2),
             grp("loop", [cyl("o", [SX, T+.895, SZ], .075, .028, ST3, axis="z", round=.2), cyl("i", [SX, T+.895, SZ], .050, .2, ST3, axis="z", mode="sub")]),
             cyl("spindle", [SX, T+.885, SZ], .011, .10, ST3),
             ball("finial", [SX, T+.975, SZ], [.035, .045, .035], ST3),
             grp("rings", [grp("r", [cyl("o", [0, 0, 0], .027, .016, DKST, axis="z"), cyl("i", [0, 0, 0], .015, .1, DKST, axis="z", mode="sub")], at=[SX-.062, T+.85, SZ], repeat=lin(1, 2, 1, 0, .045))]),
             grp("rings2", [cyl("o", [0, 0, 0], .027, .016, DKST, axis="z"), cyl("i", [0, 0, 0], .015, .1, DKST, axis="z", mode="sub")], at=[SX+.064, T+.86, SZ])]
    def petal(n, b, c):
        return grp(n, [grp("leaf", [almond("blade", [0, 0, 0], .058, b, .045, c), box("ridge", [0, -.008, .024], [.011, 1.55*b, .016], ST_L)], rotate=[13, 0, 0])])
    low = petal("petals_low", .085, ST); low["repeat"] = rad(14, .268)
    high = petal("petals_high", .082, ST3); high["repeat"] = rad(14, .246)
    lotus = [lathe("cushion", [0, .29, 0], [[.20, -.07], [.235, -.03], [.245, .02], [.23, .07]], DKST),
             grp("row_low", [low], at=[0, .272, 0]),
             grp("row_high", [high], at=[0, .315, 0], rotate=[0, 180/14, 0]),
             ring("top_disc", .34, T, .235, 0.01, ST)]
    offerings = [ball("pebble", [.255, .248, .255], [.085, .055, .07], ST_L), ball("pebble_top", [.25, .292, .25], [.055, .04, .05], ST),
                 grp("cup", [lathe("body", [-.255, .262, .255], [[.022, -.037], [.034, -.02], [.043, .037]], ST_L), cyl("hollow", [-.255, .292, .255], .033, .05, DKST, mode="sub")])]
    base = [box("base", [0, .07, 0], [.76, .14, .76], ST3, round=.05),
            box("die", [0, .18, 0], [.64, .09, .64], ST, round=.1),
            box("joints", [.13, .07, 0], [.014, .2, 1.0], DKST, mode="seam", blend=.012),
            box("joints_z", [0, .07, -.11], [1.0, .2, .014], DKST, mode="seam", blend=.012),
            box("chip", [.40, .14, .40], [.11, .11, .11], ST3, mode="sub", rotate=[35, 45, 20])]
    def cloth_pt(x, y, out):
        r = rr(y)+out; return (x, y, math.sqrt(max(0, r*r-x*x)))
    hem = [(*cloth_pt(.146*math.sin(a), T+.55-.146*math.cos(a)+.006*math.sin(5*a), .022), .0095) for a in [math.radians(d) for d in (-80, -55, -30, -8, 14, 38, 60, 80)]]
    bib = [grp("Bib", [robe("cloth", VM, .02), ball("shoulder_cloth", [0, T+.55, -.005], [.45, .23, .33], VM, blend=.04),
                       grp("cutter", [cyl("round_bottom", [0, T+.55, .2], .15, .5, VM, axis="z"), box("top", [0, T+.66, .2], [.30, .2, .5], VM)], mode="intersect"),
                       fold("wrinkle", [(.085, T+.54), (.055, T+.49), (.045, T+.43)], (.003, .012, .003), c=VD, mode="sub"),
                       fold("wrinkle_b", [(-.09, T+.52), (-.045, T+.47), (-.005, T+.455)], (.003, .010, .003), c=VD, mode="sub")]),
           spl("hem", hem, VM),
           ring("tie", T+.625, T+.655, .105, .055, VD),
           ball("knot_front", [0, T+.632, .108], [.048, .036, .036], VD),
           spl("front_tail", [(.012, T+.63, .112, .012), (.038, T+.59, .150, .014), (.045, T+.54, .185, .008)], VD, mirror="x")]
    about = ("Jizo in the round. Mass: a turned robe with rounded shoulders, a large childlike head, on a petalled lotus and two-step jointed plinth. Cut: U folds, hem, sleeve folds, closed eyes, brow, mouth, ear hollows. "
             "Added: sleeves mirrored, hands holding the flaming jewel and the ringed staff, cloth bib with stitch line and ties.")
    return about, [L("Stone", base+offerings+lotus+body+head+hands+staff, .9), L("Accent", bib, .7)]


# ---------------- komainu ----------------
def komainu():
    T = .62
    hy, hz = T+.80, .17
    def curl(n, r, c=ST, c2=ST3):
        return grp(n, [cyl("disc", [0, 0, 0], r, .09, c, axis="z", round=.35),
                       grp("groove", [cyl("o", [r*.12, 0, .05], r*.68, .05, c2, axis="z"), cyl("i", [r*.22, -r*.05, .05], r*.42, .1, c2, axis="z", mode="sub")], mode="sub"),
                       ball("eye", [r*.2, -r*.04, .03], [r*.45, r*.45, .05], c)])
    def mane(n, y, z, R, k, r, c):
        g = curl("curl", r, c); g["repeat"] = rad(k, R, "z")
        return grp(n, [g], at=[0, y, z])
    body = [ball("rump", [0, T+.25, -.20], [.48, .46, .50], ST),
            spl("back", [(0, T+.28, -.21, .22), (0, T+.46, -.08, .21), (0, T+.62, .04, .18)], ST, blend=.06),
            box("chest", [0, T+.47, .07], [.46, .48, .36], ST, round=.55, blend=.07),
            grp("Haunches", [ball("thigh", [.215, T+.22, -.14], [.25, .43, .46], ST),
                             spl("shin", [(.25, T+.16, -.04, .09), (.265, T+.07, .08, .072)], ST, blend=.03),
                             box("hindpaw", [.265, T+.05, .13], [.16, .10, .24], ST_L, round=.55, blend=.02),
                             box("toes", [.265, T+.05, .26], [.013, .13, .08], ST3, mode="sub", repeat=lin(2, 1, 1, .052)),
                             spl("swirl", [(.30, T+.33, .02, .006), (.345, T+.34, -.13, .020), (.335, T+.20, -.25, .020), (.342, T+.13, -.13, .016), (.345, T+.21, -.09, .005)], ST3, mode="sub")], mirror="x", blend=.012),
            grp("Forelegs", [spl("leg", [(.165, T+.56, .13, .115), (.18, T+.32, .23, .085), (.182, T+.10, .25, .078)], ST),
                             spl("elbow_lock", [(.21, T+.40, .14, .050), (.27, T+.30, .07, .032), (.28, T+.19, .045, .004)], ST_L, blend=.012),
                             spl("elbow_lock2", [(.20, T+.33, .17, .040), (.245, T+.22, .12, .025), (.24, T+.13, .12, .003)], ST_L, blend=.012),
                             spl("leg_line", [(.182, T+.45, .268, .004), (.19, T+.30, .318, .011), (.185, T+.16, .33, .005)], ST3, mode="sub")], mirror="x", blend=.02)]
    def paw(n, x, y):
        return grp(n, [box("pad", [x, y, .29], [.205, .13, .24], ST_L, round=.55),
                       box("toes", [x, y+.01, .42], [.015, .14, .11], ST3, mode="sub", repeat=lin(3, 1, 1, .052))], blend=.025)
    body += [paw("paw_left", -.185, T+.065), paw("paw_ball", .185, T+.205),
             ball("stone_ball", [.185, T+.085, .31], .19, ST_L), ring("ball_band", T+.077, T+.093, .102, .088, ST3, at=[.185, 0, .31])]
    bib = [spl("chest_lock", [(0, T+.60, .24, .06), (0, T+.50, .285, .042), (.0, T+.37, .27, .006)], ST_L, blend=.012),
           spl("chest_lock_side", [(.085, T+.62, .22, .055), (.11, T+.50, .262, .038), (.085, T+.40, .25, .005)], ST_L, blend=.012, mirror="x")]
    mn = [mane("mane_front", hy-.03, hz-.04, .245, 13, .082, ST_L),
          mane("mane_back", hy-.05, hz-.14, .19, 10, .085, ST),
          ball("mane_core", [0, hy-.03, hz-.10], [.50, .48, .22], ST3),
          spl("nape_lock", [(.075, hy+.10, hz-.17, .07), (.09, hy-.14, hz-.27, .055), (.08, T+.52, -.20, .005)], ST_L, blend=.01, mirror="x"),
          spl("nape_mid", [(0, hy+.13, hz-.16, .065), (0, hy-.10, hz-.30, .052), (0, T+.55, -.23, .005)], ST, blend=.01)]
    mn += [spl("neck", [(0, T+.56, .03, .18), (0, hy-.10, hz-.04, .15)], ST, blend=.04),
           spl("shoulder_lock", [(.20, hy-.14, hz-.10, .075), (.25, T+.55, -.03, .055), (.22, T+.40, -.13, .006)], ST_L, blend=.012, mirror="x")]
    def turned(n, at, yaw, r, c, **k): return grp(n, [curl("curl", r, c)], at=list(at), rotate=[0, yaw, 0], **k)
    mn += [grp("back_curls", [turned("t", [.095, hy-.02, hz-.245], 180, .075, ST_L, repeat=lin(1, 2, 1, 0, .15, 0))], mirror="x"),
           grp("side_curls", [turned("a", [.235, hy-.10, hz-.12], 90, .085, ST_L), turned("b", [.225, T+.55, -.045], 90, .072, ST)], mirror="x"),
           spl("side_lock", [(.235, hy-.14, hz-.16, .045), (.265, T+.50, -.14, .032), (.25, T+.36, -.20, .004)], ST_L, mirror="x"),
           spl("side_lock_b", [(.24, hy+.03, hz-.16, .040), (.25, hy-.08, hz-.25, .030), (.21, T+.52, -.24, .004)], ST, mirror="x")]
    head = [box("skull", [0, hy+.01, hz+.02], [.40, .32, .32], ST_L, round=.6),
            ball("cheek", [.13, hy-.075, hz+.09], [.19, .17, .20], ST_L, blend=.025, mirror="x"),
            box("muzzle", [0, hy-.025, hz+.19], [.31, .12, .17], ST_L, round=.45, blend=.02),
            ball("lip_roll", [.085, hy-.06, hz+.245], [.17, .075, .09], ST_L, blend=.012, mirror="x"),
            box("jaw", [0, hy-.215, hz+.16], [.27, .08, .19], ST_L, round=.45),
            box("jaw_hinge", [.125, hy-.14, hz+.08], [.055, .14, .09], ST_L, round=.4, blend=.02, mirror="x"),
            box("gullet", [0, hy-.14, hz+.07], [.22, .13, .08], DARK),
            box("tongue", [0, hy-.172, hz+.185], [.12, .032, .15], ST3, round=.6),
            box("fang_up", [.10, hy-.11, hz+.24], [.048, .08, .048], "#d8d7cc", cone=.85, rotate=[180, 0, 0], mirror="x"),
            box("fang_low", [.093, hy-.155, hz+.235], [.042, .065, .042], "#d8d7cc", cone=.85, mirror="x"),
            box("teeth_up", [0, hy-.093, hz+.255], [.028, .032, .028], "#d8d7cc", round=.25, repeat=lin(4, 1, 1, .037, 0, 0)),
            box("teeth_low", [0, hy-.168, hz+.245], [.026, .026, .026], "#d8d7cc", round=.25, repeat=lin(4, 1, 1, .035, 0, 0)),
            ball("nose", [0, hy+.035, hz+.272], [.16, .09, .085], ST, blend=.012),
            ball("nostril", [.042, hy+.02, hz+.31], [.042, .035, .04], DARK, mode="sub", mirror="x"),
            box("philtrum", [0, hy-.05, hz+.30], [.011, .085, .05], ST3, mode="sub"),
            ball("socket", [.105, hy+.07, hz+.19], [.13, .095, .10], ST3, mode="sub", mirror="x"),
            grp("Eyes", [ball("eye", [.102, hy+.068, hz+.155], [.092, .085, .08], "#c4c6bc"),
                         ball("pupil", [.103, hy+.064, hz+.197], [.046, .050, .030], DARK),
                         spl("brow", [(.022, hy+.095, hz+.215, .022), (.09, hy+.145, hz+.20, .036), (.17, hy+.12, hz+.15, .028), (.215, hy+.15, hz+.08, .006)], ST, blend=0),
                         spl("ear", [(.16, hy+.10, hz-.01, .060), (.255, hy+.17, hz-.01, .050), (.34, hy+.13, hz-.03, .004)], ST, blend=.01),
                         spl("ear_hollow", [(.20, hy+.135, hz+.055, .008), (.255, hy+.165, hz+.045, .022), (.31, hy+.145, hz+.01, .004)], ST3, mode="sub"),
                         spl("whisker", [(.14, hy-.05, hz+.22, .024), (.205, hy-.09, hz+.16, .022), (.235, hy-.05, hz+.10, .006)], ST),], mirror="x"),
            ball("forehead_knob", [0, hy+.15, hz+.14], [.11, .09, .09], ST, blend=.015),
            spl("beard", [(0, hy-.23, hz+.20, .045), (0, hy-.31, hz+.19, .032), (0, hy-.35, hz+.23, .006)], ST_L),
            spl("beard_side", [(.08, hy-.22, hz+.18, .040), (.12, hy-.30, hz+.14, .028), (.17, hy-.31, hz+.14, .005)], ST_L, mirror="x")]
    Z = -.46
    def flame(n, pts, c, **k): return spl(n, pts, c, blend=.018, **k)
    tail = grp("Tail", [flame("root", [(0, T+.14, Z+.08, .10), (0, T+.30, Z-.05, .13), (0, T+.50, Z-.09, .14)], ST),
                        flame("mid", [(0, T+.40, Z-.08, .14), (0, T+.70, Z-.10, .12), (0, T+.88, Z-.02, .075), (0, T+1.04, Z-.07, .004)], ST_L),
                        flame("side", [(.05, T+.34, Z-.07, .11), (.17, T+.55, Z-.09, .085), (.19, T+.72, Z-.04, .050), (.17, T+.87, Z-.09, .003)], ST, mirror="x"),
                        flame("low", [(.07, T+.22, Z-.03, .09), (.22, T+.30, Z-.05, .065), (.27, T+.44, Z-.03, .030), (.25, T+.55, Z-.08, .003)], ST_L, mirror="x"),
                        spl("vein_back", [(0, T+.33, Z-.20, .006), (0, T+.55, Z-.235, .026), (0, T+.75, Z-.20, .018), (0, T+.88, Z-.08, .004)], ST3, mode="sub"),
                        spl("vein_side", [(.06, T+.34, Z-.17, .006), (.14, T+.52, Z-.165, .020), (.19, T+.70, Z-.085, .012)], ST3, mode="sub", mirror="x"),
                        spl("cut_side", [(.10, T+.40, Z-.08, .004), (.138, T+.62, Z-.10, .022), (.11, T+.80, Z-.05, .014), (.05, T+.92, Z-.04, .003)], ST3, mode="sub", mirror="x"),
                        spl("cut_flame", [(.20, T+.46, Z-.06, .004), (.26, T+.58, Z-.07, .020), (.235, T+.74, Z-.05, .004)], ST3, mode="sub", mirror="x"),
                        spl("cut_low", [(.17, T+.26, Z-.05, .004), (.285, T+.36, Z-.045, .020), (.27, T+.49, Z-.05, .004)], ST3, mode="sub", mirror="x"),
                        spl("vein_front", [(.03, T+.55, Z+.035, .006), (.035, T+.72, Z+.015, .020), (.01, T+.90, Z+.0, .004)], ST3, mode="sub", mirror="x")])
    base = [box("base", [0, .10, 0], [1.02, .20, 1.24], ST3, round=.04),
            box("base_joints", [0, .10, 0], [.50, .5, 2.0], DKST, mode="seam", blend=.016),
            box("base_step", [0, .225, 0], [.90, .05, 1.12], ST, round=.15),
            box("die", [0, .375, 0], [.76, .27, .98], ST),
            box("panel_front", [0, .375, .49], [.56, .17, .06], DKST, mode="sub", mirror="z"),
            spl("rear_cloud", [(-.22, .34, -.462, .012), (-.13, .42, -.462, .026), (-.05, .34, -.462, .016), (.05, .42, -.462, .028), (.15, .34, -.462, .016), (.22, .39, -.462, .008)], ST),
            box("panel_side", [.38, .375, 0], [.06, .17, .76], DKST, mode="sub", mirror="x"),
            grp("Flower", [cyl("heart", [0, .375, .475], .035, .045, ST_L, axis="z", round=.4),
                           ball("petal", [0, .375, .465], [.055, .055, .035], ST, repeat=rad(8, .052, "z"))]),
            spl("scroll", [(.075, .37, .462, .014), (.14, .42, .462, .022), (.215, .39, .462, .018), (.215, .34, .462, .012), (.175, .345, .462, .006)], ST, mirror="x"),
            spl("side_cloud", [(.352, .34, -.31, .012), (.352, .42, -.19, .026), (.352, .34, -.06, .016), (.352, .42, .08, .028), (.352, .34, .21, .016), (.352, .39, .31, .008)], ST, mirror="x"),
            box("cap_low", [0, .535, 0], [.88, .05, 1.10], ST, round=.1),
            box("cap", [0, .59, 0], [.96, .06, 1.18], ST_L, round=.1),
            box("cap_joint", [.0, .59, .0], [2, .2, .012], DKST, mode="seam", blend=.01),
            box("chip", [.51, .19, .62], [.12, .12, .12], ST3, mode="sub", rotate=[35, 45, 20])]
    about = ("A-gyo komainu. Mass: rump, spine, blocky chest and a big square head, haunches and straight forelegs mirrored, two-step carved pedestal. Cut: open mouth, sockets, nostrils, toes, haunch swirls, tail veins, sunk pedestal panels. "
             "Repeats: two rings of mane curls (one curl radially repeated), teeth; locks down nape, chest, elbows; upright flame tail of five tongues.")
    return about, [L("Stone", base+body+bib+[tail]+mn+head, .92)]


# ---------------- saisen box ----------------
def saisen_box():
    W, D = 1.14, .64
    y0, y1 = .15, .70
    wood = [box("carcass", [0, (y0+y1)/2, 0], [W, y1-y0, D], "#b58a5c"),
            box("well", [0, y1, 0], [W-.14, .30, D-.14], DARK, mode="sub"),
            box("board_joints", [0, .42, 0], [2, .012, 2], AGW, mode="seam", blend=.022, chamfer=True, repeat=lin(1, 2, 1, 0, .17, 0)),
            box("posts", [W/2-.01, .385, D/2-.01], [.12, .63, .12], AGW, round=.08, mirror="xz"),
            box("feet", [W/2-.01, .05, D/2-.01], [.16, .10, .16], DKW, round=.1, mirror="xz"),
            grp("aprons", [box("front", [0, .135, D/2-.02], [W-.10, .09, .05], AGW),
                           cyl("arch", [0, -.45, D/2], .545, .2, AGW, axis="z", mode="sub")], mirror="z"),
            grp("side_aprons", [box("side", [W/2-.02, .135, 0], [.05, .09, D-.10], AGW),
                                cyl("arch", [W/2, -.14, 0], .24, .2, AGW, axis="x", mode="sub")], mirror="x"),
            # top rim frame
            grp("rim", [box("outer", [0, y1+.035, 0], [W+.10, .11, D+.10], "#9c7048", round=.06),
                        box("mouth", [0, y1+.035, 0], [W-.12, .3, D-.12], "#6e4a30", mode="sub")]),
            ]
    # grate: level V slats (square bars on edge) evenly spaced in the rim, dark well under them
    wood += [box("slats", [0, y1+.04, 0], [W-.09, .042, .042], "#c9a070", rotate=[45, 0, 0], repeat=lin(1, 1, 6, 0, 0, .085)),
             box("bearer", [0, y1, 0], [.05, .045, D-.10], DKW)]
    straw = "#d9bf7a"
    sag = lambda t: (-.53+1.06*t, .665-.075*4*t*(1-t), D/2+.072)
    wood += [grp("rope", strands("s", sag, (0, 1, 0), (0, 0, 1), .024, straw, turns=7, N=29)),
             grp("tassels", [lathe("straw", [.235, .53, D/2+.075], [[.04, -.085], [.032, 0], [.014, .04], [.017, .065]], straw),
                             cyl("tie", [.235, .556, D/2+.075], .022, .016, VM),
                             box("cuts", [.235, .48, D/2+.075], [.006, .08, .12], "#8d7a48", mode="sub", repeat=lin(3, 1, 1, .022, 0, 0))], mirror="x")]
    metal = [grp("rim_corners", [box("cap", [W/2-.02, y1+.035, D/2-.02], [.15, .125, .15], IRON, round=.08),
                                 cyl("cloud_f", [W/2-.02-.078, y1+.035, D/2+.06], .026, .1, IRON, axis="z", mode="sub", repeat=lin(1, 2, 1, 0, .062, 0)),
                                 cyl("cloud_top", [W/2-.02-.078, y1+.10, D/2-.02], .026, .08, IRON, mode="sub", repeat=lin(1, 1, 2, 0, 0, .062)),
                                 ball("stud_top", [W/2-.02, y1+.10, D/2-.02], [.05, .035, .05], GOLD),
                                 ball("stud_front", [W/2-.02, y1+.035, D/2+.065], [.045, .045, .03], GOLD)], mirror="xz"),
             grp("post_straps", [box("band", [W/2-.01, .60, D/2-.01], [.135, .07, .135], IRON, round=.08, repeat=lin(1, 2, 1, 0, .38, 0)),
                                 ball("nail_f", [W/2-.01, .60, D/2+.06], .032, GOLD, repeat=lin(1, 2, 1, 0, .38, 0)),
                                 ball("nail_s", [W/2+.06, .60, D/2-.01], .032, GOLD, repeat=lin(1, 2, 1, 0, .38, 0)),
                                 box("shoe", [W/2-.01, .03, D/2-.01], [.175, .06, .175], IRON, round=.1)], mirror="xz"),
             grp("straps", [box("strap", [.36, .43, D/2], [.07, .38, .024], IRON),
                            cyl("ends", [.36, .43, D/2], .05, .024, IRON, axis="z", repeat=lin(1, 2, 1, 0, .37, 0)),
                            cyl("notch", [.36+.052, .43, D/2], .03, .1, DKW, axis="z", mode="sub", repeat=lin(1, 2, 1, 0, .25, 0)),
                            cyl("notch_b", [.36-.052, .43, D/2], .03, .1, DKW, axis="z", mode="sub", repeat=lin(1, 2, 1, 0, .25, 0)),
                            ball("nail", [.36, .43, D/2+.014], [.036, .036, .024], GOLD, repeat=lin(1, 3, 1, 0, .15, 0))], mirror="xz"),
             grp("coin_a", [cyl("disc", [-.22, y1+.077, .05], .05, .016, GOLD), box("hole", [-.22, y1+.08, .05], [.024, .05, .024], DARK, mode="sub")]),
             grp("coin_b", [cyl("disc", [.13, y1+.077, -.09], .045, .016, "#a8862f"), box("hole", [.13, y1+.08, -.09], [.022, .05, .022], DARK, mode="sub")]),
             grp("crest", [cyl("plate", [0, 0, 0], .145, .035, IRON, axis="z", round=.15),
                           grp("groove", [cyl("o", [0, 0, .02], .128, .02, DARK, axis="z"), cyl("i", [0, 0, .02], .114, .1, DARK, axis="z", mode="sub")], mode="sub"),
                           grp("domoe", [ball("head", [0, 0, 0], [.058, .058, .034], GOLD),
                                         spl("tail", [(.004, .018, 0, .018), (-.040, .022, 0, .012), (-.072, -.008, 0, .003)], GOLD)], at=[0, 0, .018], repeat=rad(3, .047, "z"))],
                 at=[0, .39, D/2+.012]),
             box("handle_plate", [W/2+.005, .46, 0], [.025, .10, .16], IRON, round=.1, mirror="x"),
             grp("handle", [cyl("o", [W/2+.035, .42, 0], .065, .024, IRON, axis="x"), cyl("i", [W/2+.035, .42, 0], .045, .1, IRON, axis="x", mode="sub")], mirror="x")]
    about = ("Saisen-bako. Mass: a deep plank box with its well cut from above, heavy corner posts ending in feet, shaped aprons, thick rim frame. Cut: board joints as seams, arched aprons. "
             "Repeat/mirror: diamond bars stepping down to a middle valley, iron rim corners and post bands with gilt nails, a blank round crest, ring handles on the ends.")
    return about, [L("Wood", wood, .8), L("Metal", metal, .4, 1)]


ALL = dict(bell_bonsho=bell_bonsho, jizo_statue=jizo_statue, komainu=komainu, saisen_box=saisen_box)
for i in sys.argv[1:] or ALL:
    d = ROOT/"japanese/props/religious"/i
    n = max([int(p.stem[1:]) for p in (d/"candidates").glob("c*.json")], default=0)+1
    about, layers = ALL[i]()
    (d/"candidates"/f"c{n:02d}.json").write_text(json.dumps({"about": about, "layers": layers}, indent=1))
    print(d/"candidates"/f"c{n:02d}.json")
