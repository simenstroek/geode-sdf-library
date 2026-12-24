"""SH25: first Chinese props. Usage: python tools/designs/sh25.py [type ...]   (writes candidates/cNN.json, reusing the number it made)"""
import json, math, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, ring, almond, ashlar, L
from kr01 import spl, nspline, turned
from he16 import fine, up

FUN, TYPES = {}, {}
def design(p):
    def f(fn):
        t = p.split("/")[-1]; TYPES[t] = "chinese/props/"+p; FUN[t] = fn; return fn
    return f
def M(m, *fin, **k):
    d = {"material": m, **k}
    if fin: d["finish"] = list(fin)
    return d
def tags(is_, aka, mount, layers, **k): return {"schema": 1, "is": is_, "aka": aka, "mount": mount, "layers": layers, **k}
def sock(f, at, size, d=None): return {"for": f, "at": [round(v, 4) for v in at], "size": size, **({"dir": d} if d else {})}
def sn(a): return math.sin(math.radians(a))
def cs(a): return math.cos(math.radians(a))
def r4(v): return round(float(v), 4)
def P(*v): return [r4(q) for q in v]
def rod(n, a, b, r, c, rd=.2, **k): return {"name": n, "brush": "cylinder", "from": P(*a), "to": P(*b), "radius": r4(r), "color": c, "round": rd, "blend": 0, **k}
def shell(n, f, y0, y1, c, out, inn, k=21):
    return grp(n, [turned("out", f, y0, y1, c, off=out, k=k), turned("in", f, y0-.02, y1+.02, c, off=-inn, k=k, mode="sub")])

# ------------------------------------------------------------------ lantern
@design("lighting/lantern_red_silk")
def lantern_red_silk():
    RED, RED_D, GOLD, GOLD_D, FR = "#c42f24", "#8e1f18", "#d1a53e", "#9a7526", "#dbab36"
    cy, a, b = .405, .172, .142
    rr = lambda y: a*math.sqrt(max(0, 1-((y-cy)/b)**2))**.9
    ys = [cy-b*.92+2*b*.92*i/16 for i in range(17)]
    globe = [lathe("globe", [0, 0, 0], [P(rr(y), y) for y in ys], RED)]
    ribs = []
    for i in range(14):
        t = 360*i/14+6
        ribs.append(spl(f"rib{i}", [P((rr(y)-.004)*sn(t), y, (rr(y)-.004)*cs(t), .0085) for y in ys[::2]], GOLD))
    top, bot = ys[-1], ys[0]
    ribs += [cyl("cap_top", [0, top+.015, 0], .072, .038, GOLD, round=.12), ring("cap_top_lip", top+.028, top+.042, .079, .05, GOLD, round=.3), ring("cap_top_band", top-.002, top+.01, .079, .05, GOLD, round=.3),
             cyl("cap_bot", [0, bot-.015, 0], .066, .038, GOLD, round=.12), ring("cap_bot_lip", bot-.04, bot-.026, .073, .045, GOLD, round=.3), ring("cap_bot_band", bot-.006, bot+.006, .074, .045, GOLD, round=.3),
             ball("loop", [0, top+.043, 0], [.03, .03, .03], GOLD), ball("bead", [0, .122, 0], [.034, .034, .034], GOLD), cyl("bead_neck", [0, .105, 0], .013, .016, GOLD)]
    fr = [lathe("fringe", [0, 0, 0], [[.062, .145], [.064, .2], [.056, bot-.03]], FR),
          box("strands", [0, .17, 0], [.007, .10, .03], GOLD_D, mode="sub", repeat=rad(22, .066)),
          cyl("thread", [0, .135, 0], .009, .05, GOLD_D)]
    red = [lathe("tassel", [0, 0, 0], [[.02, 0], [.024, .02], [.02, .07], [.012, .095], [.009, .108]], "#b3251d"),
           box("tassel_cuts", [0, .03, 0], [.005, .09, .016], RED_D, mode="sub", repeat=rad(9, .024)),
           cyl("cord", [0, (top+.63)/2, 0], .0075, .63-top, RED_D), ball("knot", [0, .632, 0], [.026, .032, .026], RED_D)]
    about = "Mass: an oblate turned silk globe between two gilt collars. Added: fourteen gilt ribs over the silk, a gold fringe skirt cut into strands, a gold bead and a red tassel below, a cord with a knot above."
    return about, tags("lantern", ["chinese lantern", "red lantern", "paper lantern", "festival lantern", "lamp"], "ceiling", {"Silk": M("silk", hollow=True), "Brass": M("brass", "gilded", hollow=True), "Silk_fringe": M("silk")},
                       sockets={"flame": sock("fire", [0, .36, 0], .04)}, setting=["home", "town"]), [L("Silk", globe+red, .7), L("Brass", ribs, .35, 1), L("Silk_fringe", fr, .7)]

# ------------------------------------------------------------------ kettle
@design("kitchen/kettle_iron")
def kettle_iron():
    IR, IR_L, IR_D, CANE, CANE_D = "#564e48", "#6b6058", "#332d29", "#bd9158", "#8f6836"
    f = nspline([(0, .112), (.012, .128), (.04, .148), (.07, .152), (.10, .141), (.13, .118), (.15, .092), (.162, .074)])
    body = [turned("body", f, 0, .162, IR),
            ring("belt", .060, .074, f(.067)+.009, f(.067)-.02, IR_L, round=.4), ring("foot_line", .026, .034, .17, f(.03)-.004, IR_D, mode="sub"),
            ring("collar", .155, .17, .08, .06, IR_L, round=.3),
            lathe("cavity", [0, 0, 0], [[0, .018], [.10, .022], [.132, .06], [.125, .10], [.064, .15], [.064, .2]], IR_D, mode="sub")]
    for i, (y, n) in enumerate(((.089, 38), (.104, 34), (.119, 31), (.133, 27), (.146, 22))):
        body.append(ball("dot", [0, y, 0], [.0125, .0125, .0125], IR_L, repeat=rad(n, r4(f(y)))) if i % 2 == 0 else grp(f"turn{i}", [ball("dot", [0, y, 0], [.0125, .0125, .0125], IR_L, repeat=rad(n, r4(f(y))))], rotate=[0, 180/n, 0]))
    tip = (-.213, .148)
    body += [spl("spout", [P(-.125, .068, 0, .034), P(-.166, .085, 0, .024), P(-.185, .118, 0, .019), P(tip[0], tip[1], 0, .0165)], IR, blend=.008),
             ring("spout_lip", 0, .01, .019, .008, IR_L), cyl("spout_bore", [tip[0]-.006, tip[1]+.009, 0], .0085, .06, IR_D, mode="sub", rotate=[0, 0, 40])]
    body = [x for x in body if x["name"] != "spout_lip"]
    body.append(grp("ears", [grp("ear", [cyl("o", [0, 0, 0], .023, .024, IR_L, axis="z", round=.3), cyl("i", [0, .004, 0], .008, .1, IR_D, axis="z", mode="sub")], at=[.108, .150, 0])], mirror="x"))
    lid = [lathe("lid", [0, 0, 0], [[.079, .166], [.081, .172], [.07, .18], [.045, .192], [0, .197]], IR), ring("lid_step", .176, .183, .066, .05, IR_D, mode="sub"),
           cyl("stem", [0, .2, 0], .011, .02, IR), ball("knob", [0, .218, 0], [.038, .032, .038], IR_L)]
    R, cy = .128, .208
    pt = lambda a: (R*cs(a), cy+R*sn(a)*1.02)
    hd = [grp("sides", [rod("side", (.108, .148, 0), (pt(8)[0], pt(8)[1], 0), .0085, IR_D)], mirror="x")]
    angs = [8, 30, 52, 74, 90, 106, 128, 150, 172]
    hd.append(spl("arch", [P(*pt(a), 0, .01) for a in angs], IR_D))
    wrap = []
    for i in range(15):
        a = 55+70*i/14; x, y = pt(a); tx, ty = -sn(a), cs(a)
        wrap.append(rod(f"wrap{i}", (x-tx*.0048, y-ty*.0048, 0), (x+tx*.0048, y+ty*.0048, 0), .0172 if i % 2 == 0 else .0158, CANE if i % 2 == 0 else CANE_D, .35))
    about = "Mass: a squat turned cast-iron body with a belt at its widest. Added: rows of raised dots over the shoulder, a curved spout, two ears, a loose lid with a knob, a bail handle wound with cane. Cut: inside, spout bore."
    return about, tags("kettle", ["iron kettle", "teakettle", "tetsubin", "teapot", "water kettle"], "surface", {"Iron": M("cast_iron", hollow=True), "Iron_lid": M("cast_iron"), "Iron_handle": M("wrought_iron"), "Cane_handle": M("wicker")},
                       parts={"lid": {"layers": ["Iron_lid"], "joint": "loose"}, "handle": {"layers": ["Iron_handle", "Cane_handle"], "joint": "hinge", "pivot": [0, .150, 0], "axis": [1, 0, 0]}},
                       sockets={"steam": sock("steam", [tip[0]-.004, tip[1]+.006, 0], .017, [-.64, .77, 0])}, setting=["home", "kitchen"]), [L("Iron", body, .55, .8), L("Iron_lid", lid, .55, .8), L("Iron_handle", hd, .45, .8), L("Cane_handle", wrap, .7)]

# ------------------------------------------------------------------ teapot
@design("tableware/teapot_yixing")
def teapot_yixing():
    C, CL, CD = "#8a4534", "#9b5240", "#4e241b"
    f = nspline([(.012, .088), (.035, .118), (.07, .136), (.105, .137), (.14, .122), (.17, .098), (.188, .078)])
    ov = lambda n, w, h, d, **k: S("cylinder", n, [0, 0, 0], [w, d, h], C, rotate=[90, 0, 0], **k)
    handle = grp("handle", [ov("outer", .14, .134, .036, round=.6), ov("inner", .09, .088, .1, mode="sub"), box("outside", [.04, 0, 0], [.13, .2, .1], C, mode="intersect")], at=[.128, .105, 0], blend=.01)
    body = [turned("body", f, .012, .188, C), cyl("foot", [0, .009, 0], .092, .018, CD, round=.3), ring("neck", .182, .198, .083, .06, C, round=.3),
            spl("spout", [P(-.11, .07, 0, .04), P(-.155, .09, 0, .027), P(-.182, .135, 0, .018), P(-.22, .175, 0, .014)], C, blend=.014),
            box("spout_cut", [-.229, .199, 0], [.06, .036, .06], CD, mode="sub", rotate=[0, 0, 12]), handle,
            cyl("bore", [-.218, .178, 0], .0065, .045, CD, mode="sub", rotate=[0, 0, 52]),
            lathe("cavity", [0, 0, 0], [[0, .03], [.08, .034], [.12, .08], [.11, .135], [.064, .18], [.064, .24]], CD, mode="sub")]
    lid = [lathe("lid", [0, 0, 0], [[.08, .196], [.083, .204], [.066, .214], [.04, .226], [0, .231]], CL), ring("lid_line", .207, .212, .083, .068, CD, mode="sub"),
           cyl("neck", [0, .236, 0], .012, .018, CL), ball("knob", [0, .258, 0], [.048, .04, .048], CL)]
    about = "Mass: a round squat thrown pot of unglazed purple-brown clay on a low foot. Added: short curved spout cut off level, round loop handle, a loose flat-domed lid with a ball knob. Cut: inside, spout bore."
    return about, tags("teapot", ["yixing teapot", "clay teapot", "chinese teapot", "tea pot"], "surface", {"Stoneware": M("stoneware", hollow=True), "Stoneware_lid": M("stoneware")}, scale=2,
                       parts={"lid": {"layers": ["Stoneware_lid"], "joint": "loose"}}, sockets={"spout": sock("water", [-.221, .181, 0], .014, [-.79, .61, 0])}, setting=["home", "kitchen"]), [L("Stoneware", body, .6), L("Stoneware_lid", lid, .6)]

# ------------------------------------------------------------------ blue and white
WHITE, BLUE, BLUE_D = "#e9ebe6", "#27479a", "#1b3170"
def stamp(n, a, y, kids, **k):
    """Flat pattern drawn in (x, y) facing +z, pushed radially out at angle a, height y (for clipping to a turned skin)."""
    return grp(n, kids, at=[0, y, 0], rotate=[0, r4(a), 0], **k)
def bloom(s, z=.12, petals=8):
    turn = lambda n, r, off, rr, d, **k: grp(n+"_t", [grp(n, [cyl("c", [0, 0, 0], rr, d, BLUE, axis="z")], at=[0, 0, z], repeat=rad(petals, r4(r), "z"))], rotate=[0, 0, off], **k)
    return [cyl("eye", [0, 0, z], .22*s, z*1.5, BLUE, axis="z"), turn("petals", .62*s, 22, .25*s, z*1.5), turn("holes", .56*s, 22, .085*s, z*1.7, mode="sub"), turn("stamens", .31*s, 0, .05*s, z*1.7, mode="sub")]
def leaf(n, x, y, l, w, turn, z=.12):
    return grp(n, [almond("l", [0, 0, 0], w/2, l/2, z*1.5, BLUE)], at=P(x, y, z), rotate=[0, 0, r4(turn)])

@design("tableware/bowls_tea")
def bowls_tea():
    def bowl(i, x, z, rim, h, nf):
        f = nspline([(.018, .43*rim), (.13*h+.008, .66*rim), (.34*h, .83*rim), (.58*h, .90*rim), (.82*h, .955*rim), (h, 1.06*rim)])
        y0 = .018
        w = [turned("wall", f, y0, h, WHITE), ring("foot", 0, y0+.006, .54*rim, .40*rim, WHITE, round=.25),
             lathe("cavity", [0, 0, 0], [P(0, .036), P(f(.3*h)-.022, .05), P(f(.6*h)-.012, .6*h), P(1.06*rim-.01, h-.001), P(1.06*rim-.004, h+.03)], WHITE, mode="sub")]
        pat = []
        for k in range(nf):
            a = 360*k/nf+(10 if i == 0 else -15)
            pat += [stamp(f"f{k}", a, .55*h, bloom(.031, rim*.8)), stamp(f"v{k}", a+180/nf, .36*h, [leaf("a", -.012, -.004, .05, .022, 55, rim*.8), leaf("b", .013, .012, .046, .02, -40, rim*.8), leaf("c", .002, -.028, .032, .015, -80, rim*.8)])]
        b = [shell("skin", f, y0, h, BLUE, .0022, .004), grp("flowers", pat, mode="intersect")]
        bands = [grp("bands", [ring("top", h-.026, h-.01, f(h-.01)+.0025, f(h-.02)-.006, BLUE), ring("lip_line", h-.004, h, 1.06*rim+.0012, 1.06*rim-.003, BLUE), ring("low", .15*h, .15*h+.01, f(.15*h+.005)+.0025, f(.15*h+.005)-.006, BLUE)]),
                 box("lattice", [0, h-.018, 0], [.006, .007, .04], WHITE, mode="sub", repeat=rad(34, r4(rim*.985)))]
        return (grp(f"bowl{i}", w, at=[x, 0, z]), [grp(f"sprigs{i}", b, at=[x, 0, z]), grp(f"rims{i}", bands, at=[x, 0, z])])
    a, b1 = bowl(0, -.095, -.03, .128, .18, 6)
    b, b2 = bowl(1, .116, .04, .108, .14, 5)
    about = "Two thin thrown porcelain tea bowls on foot rings, a larger and a smaller one touching. Added: raised cobalt blooms and leaf sprigs, a lattice rim border and foot line."
    return about, tags("tea_bowls", ["tea cups", "porcelain bowls", "teacups", "blue and white bowls", "cup"], "surface", {"Porcelain": M("porcelain", "glazed"), "Porcelain_blue": M("porcelain", "glazed")}, scale=3,
                       sockets={"tea": sock("water", [.118, .115, .04], .18)}, setting=["home", "kitchen"]), [L("Porcelain", [a, b], .2), L("Porcelain_blue", b1+b2, .2)]

@design("ceramics/vase_blue_white")
def vase_blue_white():
    f = nspline([(0, .104), (.04, .092), (.09, .094), (.17, .118), (.27, .147), (.35, .156), (.40, .138), (.44, .098), (.475, .058), (.52, .045), (.57, .052), (.62, .088)])
    body = [turned("body", f, 0, .62, WHITE, k=22), ring("foot", 0, .016, f(0)+.004, .08, WHITE, round=.3), ring("lip", .608, .625, f(.617)+.005, f(.617)-.014, WHITE, round=.6),
            lathe("cavity", [0, 0, 0], [P(0, .04)]+[P(f(y)-.022, y) for y in (.05, .09, .17, .26, .35, .40, .44, .475)]+[P(.03, .52), P(.037, .57), P(.074, .622), P(.084, .65)], WHITE, mode="sub")]
    z = .11
    pat = []
    for k in range(4):
        a = 90*k
        pat.append(stamp(f"lotus{k}", a, .265, bloom(.058, z, 9)))
        v = [leaf("a", -.03, .052, .056, .024, 70, z), leaf("b", .028, .06, .05, .022, -50, z), leaf("c", -.035, -.052, .058, .025, -60, z), leaf("d", .032, -.058, .052, .022, 42, z), leaf("e", 0, .0, .04, .018, 0, z),
             cyl("bud", [.008, .088, z], .016, z*1.5, BLUE, axis="z"), cyl("bud2", [-.012, -.09, z], .014, z*1.5, BLUE, axis="z")]
        pat.append(stamp(f"sprig{k}", a+45, .265, v))
        pat.append(stamp(f"small{k}", a+45, .345, bloom(.026, z, 6)))
    stems = []
    for i in range(64):
        a0, a1 = i*360/64, (i+1)*360/64
        y0, y1 = .262+.072*sn(a0*4+180), .262+.072*sn(a1*4+180)
        if i % 4 == 0:
            a2 = (i+4)*360/64
            pass
    wave = []
    for k in range(8):
        y0, y1 = (.19, .30) if k % 2 == 0 else (.33, .22)
        wave.append(stamp(f"stem{k}", 45*k+22.5, (y0+y1)/2, [box("s", [0, 0, z], [.085, .012, z*1.5], BLUE, rotate=[0, 0, 40 if k % 2 == 0 else -40])]))
    pat += wave
    low = []
    for k in range(14):
        a = 360*k/14
        low.append(stamp(f"lappet{k}", a, .058, [almond("o", [0, 0, .09], .019, .043, .12, BLUE), almond("i", [0, -.004, .09], .009, .027, .2, BLUE, mode="sub"), cyl("dot", [0, -.008, .09], .0045, .12, BLUE, axis="z")]))
    neck = []
    for k in range(6):
        neck.append(stamp(f"plantain{k}", 60*k, .535, [almond("l", [0, 0, .05], .015, .048, .09, BLUE), box("mid", [0, -.006, .05], [.004, .07, .2], BLUE, mode="sub"), leaf("s1", -.022, -.02, .034, .015, 45, .05), leaf("s2", .022, -.02, .034, .015, -45, .05)]))
    blue = [shell("skin", f, 0, .62, BLUE, .0028, .004, 22), grp("pattern", pat+low+neck, mode="intersect")]
    band = lambda n, y, h: ring(n, y-h/2, y+h/2, f(y)+.0035, f(y)-.006, BLUE)
    rules = [band("r1", .018, .009), band("r2", .108, .008), band("r3", .118+.004, .005), band("r4", .383, .008), band("r5", .398, .004), band("r6", .452, .007), band("r7", .476, .005), band("r8", .588, .005), band("r9", .609, .008),
             grp("collar", [shell("s", f, .40, .45, BLUE, .003, .004, 8), box("scallop_teeth", [0, .426, 0], [.026, .026, .5], BLUE, rotate=[0, 0, 45], mode="intersect", repeat={"radial": 2, "radius": 0, "axis": "y"})]) if False else
             grp("collar", [ball("cloud", [0, .424, r4(f(.424))], [.028, .03, .03], BLUE)], repeat=rad(20, 0))]
    rules[-1] = ball("cloud", [0, .421, 0], [.03, .026, .012], BLUE, repeat=rad(18, r4(f(.421)-.001)))
    rules.append(grp("necklace", [box("tick", [0, .598, 0], [.012, .012, .012], BLUE, repeat=rad(22, r4(f(.598)-.002)))]))
    about = "Mass: a baluster vase, full high shoulder, narrow neck and flared mouth, on a foot ring, hollow. Added in a blue layer: a lotus scroll with four large blooms, stems and leaves, a lappet band at the foot, cloud collar, plantain leaves on the neck and rim lines."
    return about, tags("vase", ["blue and white vase", "ming vase", "porcelain vase", "china vase"], "surface", {"Porcelain": M("porcelain", "glazed", hollow=True), "Porcelain_blue": M("porcelain", "glazed", hollow=True)},
                       setting=["home", "palace"]), [L("Porcelain", body, .2), L("Porcelain_blue", blue+rules, .2)]

@design("ceramics/vase_celadon_pear")
def vase_celadon_pear():
    C, CD, CL = "#a3d0b2", "#77a78d", "#b8ddc4"
    f = nspline([(.022, .088), (.06, .118), (.105, .131), (.15, .122), (.20, .092), (.25, .056), (.30, .038), (.35, .034), (.40, .040), (.43, .053), (.45, .071)])
    s = [turned("body", f, .022, .45, C, k=22), ring("foot", 0, .03, .088, .066, C, round=.2), cyl("foot_in", [0, .025, 0], .07, .014, CD),
         ring("foot_groove", .026, .033, .11, f(.03)-.004, CD, mode="sub"), ring("lip", .441, .455, .0735, .056, CL, round=.8),
         lathe("cavity", [0, 0, 0], [[0, .045], [.08, .06], [.115, .11], [.08, .2], [.024, .29], [.024, .38], [.04, .43], [.06, .452], [.07, .48]], CD, mode="sub"),
         ring("neck_line", .288, .294, .06, f(.291)-.003, CD, mode="sub"), ring("neck_line2", .304, .308, .06, f(.306)-.0025, CD, mode="sub")]
    about = "Mass: one turned pear-shaped body with a slender neck and flaring lip on a foot ring, thick celadon glaze. Cut: open mouth, foot groove, two fine neck lines."
    return about, tags("vase", ["celadon vase", "pear vase", "green vase", "porcelain vase"], "surface", {"Porcelain": M("porcelain", "glazed", hollow=True)}, setting=["home", "palace"]), [L("Porcelain", s, .12)]

# ------------------------------------------------------------------ jade
JA, JL, JD = "#a4d1aa", "#c2e4c2", "#83b58d"
def scroll(n, cx, cy, r0, a0, hand, z, t, turns=1.15, tail=None, c=JL, **k):
    pts = []
    N = 9
    for i in range(N):
        u = i/(N-1); a = a0+hand*360*turns*u; r = r0*(1-.72*u)
        pts.append(P(cx+r*cs(a), cy+r*sn(a), z, t*(1-.15*u)))
    if tail: pts.insert(0, P(tail[0], tail[1], z, t))
    return spl(n, pts, c, **k)

@design("decor/bi_jade")
def bi_jade():
    W, WD = "#5a3322", "#3a1f14"
    cy, R, ri = .325, .248, .074
    disc = [cyl("disc", [0, cy, 0], R, .046, JA, axis="z", round=.2),
            grp("fields", [grp("f", [cyl("o", [0, 0, 0], R-.026, .03, JD, axis="z"), cyl("i", [0, 0, 0], ri+.024, .1, JD, axis="z", mode="sub")], at=[0, cy, .029])], mode="sub"),
            grp("fields_b", [grp("f", [cyl("o", [0, 0, 0], R-.026, .03, JD, axis="z"), cyl("i", [0, 0, 0], ri+.024, .1, JD, axis="z", mode="sub")], at=[0, cy, -.029])], mode="sub"),
            cyl("hole", [0, cy, 0], ri, .2, JA, axis="z", mode="sub")]
    curls = []
    for i in range(10):
        a = 36*i
        for h in (1, -1):
            b = a+h*9; x, y = .186*cs(b), cy+.186*sn(b)
            curls.append(scroll(f"c{i}{h}", x, y, .031, b+180, h, .016, .0118, .95, tail=(.215*cs(a+h*1), cy+.215*sn(a+h*1))))
        curls.append(ball(f"tip{i}", P(.214*cs(a+18), cy+.214*sn(a+18), .014), [.03, .03, .022], JL))
        curls.append(grp(f"leaf{i}", [almond("l", [0, 0, 0], .014, .034, .024, JL, round=.3)], at=P(.147*cs(a+18), cy+.147*sn(a+18), .014), rotate=[0, 0, r4(a+18-50)]))
    for i in range(8):
        a = 45*i+10; x, y = .118*cs(a), cy+.118*sn(a)
        curls.append(scroll(f"in{i}", x, y, .024, a+60, 1, .016, .0112, .9, tail=(.102*cs(a+30), cy+.102*sn(a+30))))
    disc.append(grp("relief", curls, mirror="z"))
    wood = [box("base", [0, .022, 0], [.34, .044, .15], W, round=.2), box("waist", [0, .05, 0], [.27, .02, .11], WD, round=.1),
            grp("cradle", [box("block", [0, .083, 0], [.30, .056, .105], W, round=.15), cyl("seat", [0, cy, 0], R-.004, .2, WD, axis="z", mode="sub"), box("arch", [0, .05, 0], [.1, .04, .2], WD, round=.6, mode="sub")]),
            grp("posts", [box("post", [.142, .108, 0], [.028, .06, .075], W, round=.35), ball("tip", [.142, .14, 0], [.036, .03, .05], WD)], mirror="x"),
            box("feet_cut", [0, 0, 0], [.21, .022, .3], WD, mode="sub", round=.5)]
    about = "Mass: a thick jade ring disc standing upright. Cut: sunk fields on both faces inside raised outer and inner rims, the central hole. Added: raised curled scrolls and buds in the field; a small carved wooden stand with a cradle cut to the disc."
    return about, tags("disc", ["bi disc", "jade disc", "jade ring", "jade ornament", "artifact"], "surface", {"Jade": M("jade", "carved", "polished"), "Wood": M("lumber", "carved", "lacquered")}, scale=2, setting=["home", "palace"]), [L("Jade", disc, .22), L("Wood", wood, .35)]

@design("jewellery/pendant_jade")
def pendant_jade():
    cy, R = .172, .15
    pl = [cyl("plate", [0, cy, 0], R, .044, JA, axis="z", round=.25),
          grp("lobes", [cyl("lobe", [0, 0, 0], .034, .044, JA, axis="z", round=.3)], at=[0, cy, 0], repeat=rad(16, R-.012, "z")),
          grp("moat", [cyl("o", [0, 0, 0], .091, .03, JD, axis="z"), cyl("i", [0, 0, 0], .08, .1, JD, axis="z", mode="sub")], at=[0, cy, .024], mode="sub"),
          grp("moat_b", [cyl("o", [0, 0, 0], .091, .03, JD, axis="z"), cyl("i", [0, 0, 0], .08, .1, JD, axis="z", mode="sub")], at=[0, cy, -.024], mode="sub")]
    holes = []
    for i in range(8):
        a = 45*i+90
        holes.append(grp(f"pierce{i}", [cyl("eye", [.0, .128, 0], .019, .3, JD, axis="z"), cyl("l", [.026, .112, 0], .011, .3, JD, axis="z"), cyl("r", [-.026, .112, 0], .011, .3, JD, axis="z"),
                                       cyl("keep", [0, .140, 0], .012, .4, JD, axis="z", mode="sub")], at=[0, cy, 0], rotate=[0, 0, r4(a-90+22.5)]))
        holes.append(cyl(f"small{i}", P(.142*cs(a), cy+.142*sn(a), 0), .0095, .3, JD, axis="z"))
        holes.append(cyl(f"mid{i}", P(.107*cs(a), cy+.107*sn(a), 0), .012, .3, JD, axis="z"))
    pl.append(grp("holes", holes, mode="sub"))
    curls = []
    for i in range(8):
        a = 45*i+90
        for h in (1, -1):
            x, y = .122*cs(a+h*11), cy+.122*sn(a+h*11)
            curls.append(scroll(f"c{i}{h}", x, y, .019, a+h*100, -h, .019, .0105, .9))
    pl.append(grp("relief", curls, mirror="z"))
    pl.append(grp("boss", [cyl("centre", [0, cy, 0], .075, .046, JA, axis="z", round=.35), grp("f", [ball("petal", [0, 0, 0], [.03, .046, .018], JL)], at=[0, cy, .022], repeat=rad(8, .038, "z")),
                           grp("fb", [ball("petal", [0, 0, 0], [.03, .046, .018], JL)], at=[0, cy, -.022], repeat=rad(8, .038, "z")), ball("heart", [0, cy, .022], [.034, .034, .022], JL), ball("heart_b", [0, cy, -.022], [.034, .034, .022], JL)]))
    top = cy+R+.022
    pl += [grp("lug", [cyl("o", [0, top, 0], .028, .03, JL, axis="z", round=.3), cyl("i", [0, top+.006, 0], .01, .1, JD, axis="z", mode="sub")])]
    G, GD = "#2f7a4c", "#1f5936"
    cord = [spl("loop", [P(0, top+.004, .0, .0085), P(.004, top+.03, 0, .0085), P(0, top+.055, 0, .0085)], G),
            grp("tails", [spl("tail", [P(.0, top+.08, 0, .0085), P(.012, top+.115, 0, .008), P(.03, top+.165, 0, .0075)], G)], mirror="x"),
            ball("knot_low", [0, top+.028, 0], [.028, .022, .028], GD)]
    bead = [ball("bead", [0, top+.067, 0], [.056, .054, .056], "#3f8a58")]
    about = "Mass: a flat carved jade medallion with a lobed edge, hung upright. Cut: a moat round the raised centre, pierced scrollwork through the border. Added: raised curls on the border, a flower on the centre boss, a suspension eye, green silk cord with a jade bead."
    return about, tags("pendant", ["jade pendant", "jade amulet", "necklace", "charm", "medallion"], "wall", {"Jade": M("jade", "carved", "polished"), "Silk": M("silk")}, scale=5, setting=["home", "palace"]), [L("Jade", pl+bead, .22), L("Silk", cord, .6)]

# ------------------------------------------------------------------ lacquer box
@design("containers/box_lacquer")
def box_lacquer():
    RL, RLD, RLL, GO, GOD = "#8d2620", "#561510", "#a3322a", "#cfa446", "#8d6a22"
    W, D = .40, .27
    y0, ys, y1 = .042, .150, .222
    body = [box("carcass", [0, (y0+ys)/2, 0], [W, ys-y0, D], RL, round=.03), box("plinth", [0, y0+.006, 0], [W+.016, .018, D+.016], RLL, round=.2),
            box("panel_f", [0, .099, D/2], [W-.05, .076, .008], RLD, mode="sub", mirror="z"),
            box("panel_f2", [0, .099, D/2-.006], [W-.066, .062, .006], RL, mirror="z"),
            grp("feet", [grp("foot", [box("block", [0, .026, 0], [.064, .052, .056], RL, round=.12), cyl("curve", [-.04, .0, 0], .024, .2, RLD, axis="z", mode="sub")], at=[W/2-.026, 0, D/2-.022])], mirror="xz"),
            box("well", [0, ys, 0], [W-.04, .12, D-.04], RLD, mode="sub")]
    lid = [box("lid", [0, (ys+y1)/2+.0015, 0], [W, y1-ys-.003, D], RL, round=.04), box("lid_lip", [0, ys+.008, 0], [W+.008, .012, D+.008], RLL, round=.3),
           box("top_line", [0, y1, 0], [W-.05, .006, D-.05], RLD, mode="sub"), box("top_keep", [0, y1-.004, 0], [W-.066, .008, D-.066], RL)]
    def corner(y, sy, c=GO):
        # bent plate on a vertical edge, its inner corner nibbled into a cloud shape
        return grp(f"corner{int(y*1000)}", [box("plate", [W/2-.02, y, D/2-.02], [.046, abs(sy), .046], c, round=.05),
                                           cyl("nf", [W/2-.047, y+sy*.5, 0], .017, 1, GOD, axis="z", mode="sub"), cyl("nf2", [W/2-.043, y+sy*.04, 0], .008, 1, GOD, axis="z", mode="sub"),
                                           cyl("ns", [0, y+sy*.5, D/2-.047], .017, 1, GOD, axis="x", mode="sub"), cyl("ns2", [0, y+sy*.04, D/2-.043], .008, 1, GOD, axis="x", mode="sub")], mirror="xz")
    def sprig(n, x, y, z, face="z", s=1.0):
        k = [cyl("h", [0, 0, 0], .007*s, .011, GOD, axis="z")]
        for i in range(4):
            a = 90*i+45
            k.append(ball(f"p{i}", P(.012*s*cs(a), .012*s*sn(a), 0), [.014*s, .014*s, .008], GO))
        for h in (1, -1):
            k += [almond(f"l{h}", P(h*.034*s, 0, 0), .007*s, .018*s, .008, GO, rotate=[0, 0, 90+h*14]),
                  ball(f"b{h}", P(h*.057*s, .002*h, 0), [.01*s, .01*s, .008], GO)]
        return grp(n, k, at=P(x, y, z), rotate=[0, 90 if face == "x" else 0, 0])
    gold = [corner(.068, .046), corner(.128, -.044),
            sprig("sf1", -.115, .100, D/2-.002), sprig("sf2", .115, .100, D/2-.002), sprig("ss1", W/2-.002, .1, 0, "x"), sprig("ss2", -W/2+.002, .1, 0, "x"),
            grp("lock", [cyl("plate", [0, 0, 0], .05, .012, GO, axis="z", round=.2), grp("r", [cyl("o", [0, 0, .006], .04, .008, GOD, axis="z"), cyl("i", [0, 0, .006], .031, .1, GOD, axis="z", mode="sub")]),
                         cyl("boss", [0, -.006, .008], .019, .012, GO, axis="z", round=.3), box("key", [0, -.008, .02], [.006, .018, .02], GOD, mode="sub")], at=[0, .132, D/2+.004])]
    goldlid = [corner(.175, .042, GO), corner(.205, -.036),
               grp("hasp", [box("strap", [0, .178, D/2+.006], [.022, .05, .012], GO, round=.3), ball("pin", [0, .162, D/2+.012], [.016, .016, .012], GOD)]),
               grp("medal", [ring("o", -.004, .004, .078, .064, GO), ring("m", -.004, .004, .048, .039, GO), cyl("c", [0, 0, 0], .016, .008, GO),
                             grp("spokes", [ball("p", [0, 0, 0], [.022, .008, .022], GO)], repeat=rad(8, .028)), grp("outer", [ball("q", [0, 0, 0], [.016, .008, .016], GO)], repeat=rad(12, .056))], at=[0, y1-.001, 0])]
    goldlid = [goldlid[0], goldlid[1], goldlid[2], goldlid[3]]
    about = "Mass: a red lacquered chest on four curved bracket feet with a deep lid. Cut: sunk panels, the inside, a line round the lid top, cloud-shaped inner edges of the corner plates. Added: gilt corner plates, gilt flower scrolls, a round lock plate with a hasp, a round medallion on the lid."
    return about, tags("box", ["lacquer box", "jewellery box", "chest", "casket", "treasure box"], "surface", {"Wood": M("lumber", "lacquered", hollow=True), "Brass": M("brass", "gilded", hollow=True), "Wood_lid": M("lumber", "lacquered", hollow=True), "Brass_lid": M("brass", "gilded", hollow=True)},
                       parts={"lid": {"layers": ["Wood_lid", "Brass_lid"], "joint": "hinge", "pivot": [0, ys, -D/2], "axis": [1, 0, 0]}}, setting=["home", "palace"]), [L("Wood", body, .25), L("Brass", gold, .3, 1), L("Wood_lid", lid, .25), L("Brass_lid", goldlid, .3, 1)]

# ------------------------------------------------------------------ censer
@design("religious/censer_bronze")
def censer_bronze():
    BZ, BL, BD = "#8d7038", "#a5864a", "#4a3a1d"
    f = nspline([(.085, .068), (.10, .125), (.135, .160), (.175, .165), (.21, .147), (.235, .128), (.255, .127), (.275, .138)])
    body = [turned("bowl", f, .085, .275, BZ), ring("rim", .268, .29, .150, .11, BL, round=.3), ring("neck_a", .232, .240, f(.236)+.006, .1, BL, round=.4), ring("neck_b", .246, .252, f(.249)+.005, .1, BL, round=.4),
            ring("belt", .205, .213, f(.209)+.007, .1, BL, round=.3)]
    for i in range(3):
        a = 120*i+60
        relief = []
        for h in (1, -1):
            pts = [(h*.012, .150), (h*.045, .172), (h*.072, .160), (h*.062, .135), (h*.038, .140), (h*.046, .154)]
            relief.append(spl(f"s{h}", [P(x, y, math.sqrt(max(0, f(y)**2-x*x))-.004, .0095) for x, y in pts], BL))
        relief.append(ball("mid", [0, .150, r4(f(.15))], [.024, .05, .014], BL))
        body.append(grp(f"frieze{i}", relief, rotate=[0, a, 0]))
    legs = []
    for i in range(3):
        leg = [spl("shank", [P(0, .125, .098, .042), P(0, .082, .132, .036), P(0, .045, .128, .022), P(0, .022, .134, .02)], BZ, blend=.008),
               ball("paw", [0, .018, .14], [.056, .036, .058], BZ), box("toe_cut", [.011, .014, .166], [.006, .03, .03], BD, mode="sub", mirror="x"),
               ball("head", [0, .092, .148], [.082, .07, .05], BL, blend=.006),
               ball("brow", [.021, .108, .168], [.036, .018, .022], BL, rotate=[0, 0, 22], mirror="x"), ball("eye", [.018, .096, .172], [.017, .017, .014], BD, mirror="x"),
               ball("nose", [0, .082, .175], [.028, .022, .022], BL), ball("cheek", [.02, .07, .166], [.026, .02, .02], BL, mirror="x"),
               box("mouth", [0, .064, .17], [.046, .008, .04], BD, mode="sub"), ball("ear", [.04, .12, .146], [.018, .03, .018], BL, rotate=[0, 0, -35], mirror="x")]
        legs.append(grp(f"leg{i}", leg, rotate=[0, 120*i, 0]))
    body += legs
    body.append(lathe("cavity", [0, 0, 0], [[0, .115], [.08, .118], [.14, .16], [.138, .2], [.11, .25], [.116, .3], [.116, .32]], BD, mode="sub"))
    body.append(grp("ears", [spl("lower", [P(.142, .185, 0, .022), P(.182, .205, 0, .019), P(.19, .255, 0, .017), P(.184, .31, 0, .016), P(.192, .34, 0, .016), P(.214, .362, 0, .018)], BZ),
                             spl("root", [P(.125, .26, 0, .012), P(.185, .262, 0, .012)], BZ)], mirror="x"))
    body = body[:-1]+[grp("ears", [grp("ear", [spl("s", [P(.14, .185, 0, .02), P(.183, .207, 0, .019), P(.19, .255, 0, .018), P(.186, .31, 0, .018), P(.196, .342, 0, .019), P(.22, .36, 0, .02)], BL),
                                                 spl("tie", [P(.135, .262, 0, .012), P(.19, .262, 0, .012)], BL),
                                                 box("flat", [.17, .28, 0], [.16, .24, .028], BL, mode="intersect", round=.2)])], mirror="x")]
    dome = nspline([(.29, .138), (.31, .128), (.335, .10), (.352, .062), (.362, .02)])
    lid = [lathe("flange", [0, 0, 0], [[.128, .283], [.141, .288], [.141, .297], [.132, .301]], BL), turned("dome", dome, .295, .362, BZ, k=10),
           ring("dome_line", .304, .309, .16, dome(.306)-.003, BD, mode="sub"),
           lathe("hollow", [0, 0, 0], [[.108, .27], [.108, .30], [.075, .33], [0, .345]], BD, mode="sub")]
    holes = []
    for i in range(10):
        a = 36*i
        holes.append(grp(f"h{i}", [cyl("c", [0, 0, 0], .016, .09, "#17120a", axis="z")], at=P(.107*sn(a), .327, .107*cs(a)), rotate=[-42, a, 0]))
        if i % 2 == 0:
            holes.append(grp(f"u{i}", [cyl("c", [0, 0, 0], .011, .09, "#17120a", axis="z")], at=P(.067*sn(a+18), .35, .067*cs(a+18)), rotate=[-60, a+18, 0]))
    lid.append(grp("piercing", holes, mode="sub"))
    lid += [cyl("knob_neck", [0, .368, 0], .024, .018, BL, round=.3), lathe("knob", [0, 0, 0], [[.014, .372], [.032, .388], [.03, .402], [.012, .422], [0, .436]], BL)]
    about = "Mass: a round-bellied bronze bowl on three legs. Added: banded neck and rim, scroll friezes, lion masks on the legs, two tall curved ears, a loose domed lid with a bud knob. Cut: inside, piercings through the lid."
    return about, tags("censer", ["incense burner", "incense holder", "ding", "bronze burner", "temple censer"], "surface", {"Bronze": M("bronze", hollow=True), "Bronze_lid": M("bronze", hollow=True)},
                       parts={"lid": {"layers": ["Bronze_lid"], "joint": "loose"}}, sockets={"smoke": sock("smoke", [0, .36, 0], .2), "embers": sock("fire", [0, .14, 0], .1)}, setting=["temple", "home"]), [L("Bronze", body, .35, 1), L("Bronze_lid", lid, .35, 1)]

exec((pathlib.Path(__file__).parent/"sh25b.py").read_text()) if (pathlib.Path(__file__).parent/"sh25b.py").exists() else None

SC = {"lantern_red_silk": .985, "kettle_iron": .98, "vase_celadon_pear": .95, "censer_bronze": .88, "bowl_incense": .92, "rack_brushes": .87, "fan_folding": .91}

if __name__ == "__main__":
    mine = ROOT/"_scratch/sh25/nums.json"; mine.parent.mkdir(parents=True, exist_ok=True)
    nums = json.loads(mine.read_text()) if mine.exists() else {}
    for t in sys.argv[1:] or list(FUN):
        d = ROOT/TYPES[t]; (d/"candidates").mkdir(exist_ok=True)
        if t not in nums:
            i = 1
            while (d/"candidates"/f"c{i:02d}.json").exists(): i += 1
            nums[t] = f"c{i:02d}"
        about, tg, layers = FUN[t]()
        if t in SC:   # brought inside the size limits of its type
            f = SC[t]; layers = [{**l, "shapes": up(l["shapes"], f)} for l in layers]
            for q in tg.get("sockets", {}).values(): q["at"] = P(*[v*f for v in q["at"]]); q["size"] = r4(q["size"]*f)
            for q in tg.get("parts", {}).values():
                if "pivot" in q: q["pivot"] = P(*[v*f for v in q["pivot"]])
        (d/"candidates"/f"{nums[t]}.json").write_text(json.dumps({"about": about, "tags": tg, "layers": layers}, indent=1))
        print(TYPES[t]+":"+nums[t], end=" ")
    mine.write_text(json.dumps(nums))
