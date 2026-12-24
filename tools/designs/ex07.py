"""EX07: Native American and First Nations buildings, statues, plants, gear. Buildings follow _scratch/refs/*_large where a cell shows them.
Usage: python tools/designs/ex07.py [type ...]   (writes candidates/cNN.json; reuses the number it made before)"""
import json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/designs")]
from sdfkit import S, box, cyl, ball, lathe, grp, lin, rad, L, almond
from he01 import Field, view, drape, spl, R, frame, curve
from he04 import paint, inflate, ovoid, BLACK, RED, CREAM
from ex03 import M, tags, V, rod, aim, chunk, prism
from ex02b import clump, along
from he16 import fine

OUT = {}
def design(path):
    def f(fn): OUT[path] = fn; return fn
    return f
NA, NAA, FN, FNA = "native_american/props/", "native_american/architecture/buildings/", "first_nations/props/", "first_nations/architecture/buildings/"
def sp(n, pts, c, blend=0, **k): return spl(n, pts, c, blend, **k)
def polar(r, a, y=0): return V(r*math.sin(a), y, r*math.cos(a))
def stone(n, p, s, c, seed, **k): return chunk(n, R(p), s, c, random.Random(seed), cuts=8, round_=.3, rot=seed*37 % 180)


# ================================================================ Part 1
@design(NAA+"hogan_log")
def hogan():
    W, W2, END, MUD, MUD2, GR, GR2, DK = "#83603f", "#6f4e33", "#b08a5e", "#8d6a48", "#7d5c3f", "#7d8a45", "#98a056", "#3a2718"
    rng = random.Random(4); r = .108; Rw = 2.25
    V8 = [polar(Rw, math.pi/8+s*math.pi/4) for s in range(8)]
    logs = []
    for s in range(8):
        a, b = V8[s], V8[(s+1) % 8]
        for i in range(6):
            y = r*.9+i*r*1.80
            logs.append(rod(f"log{s}_{i}", a+V(0, y, 0), b+V(0, y+rng.uniform(-.012, .012), 0), r*rng.uniform(.93, 1.08), (W, W2)[(s+i) % 2], round=.1))
    door = lambda c: box("door_cut", [0, .66, 2.0], [1.0, 1.34, 1.4], c, mode="sub", round=.04)
    posts = []
    for s, p in enumerate(V8):
        h = 1.46+rng.uniform(-.03, .09); q = p*1.035
        posts += [rod(f"post{s}", q, q+V(0, h, 0), .125, W2, round=.15), rod(f"cap{s}", q+V(0, h-.01, 0), q+V(0, h+.015, 0), .085, END)]
    wood = [grp("walls", [*logs, door(DK)]), grp("posts", posts)]
    z0, z1 = 2.08, 2.55
    porch = [rod("jamb", (.57, 0, z1), (.57, 1.46, z1), .10, W, mirror="x"), rod("jamb_in", (.55, 0, z0+.05), (.55, 1.40, z0+.05), .10, W2, mirror="x"),
             rod("lintel", (-.82, 1.45, z1), (.82, 1.47, z1), .11, END), rod("lintel2", (-.78, 1.43, z0+.05), (.78, 1.43, z0+.05), .10, W),
             *[rod(f"porch_log{i}", (x, 1.575, z1+.14), (x, 1.66, z0-.35), .088, (W, W2)[i % 2]) for i, x in enumerate((-.62, -.37, -.12, .13, .38, .63))],
             *[rod(f"cheek{i}", (.57, .12+i*.195, z1), (.56, .12+i*.195, z0), .088, (W2, W)[i % 2], mirror="x") for i in range(7)],
             box("sill", [0, .045, 2.35], [1.3, .09, .55], W2, round=.3), rod("blanket_pole", (-.52, 1.30, z0+.20), (.52, 1.30, z0+.20), .035, END)]
    wood.append(grp("porch", porch))
    prof = [[2.20, 1.10], [2.24, 1.28], [2.10, 1.52], [1.82, 1.85], [1.42, 2.12], [.95, 2.32], [.55, 2.42], [.28, 2.45]]
    dome = lathe("cap", [0, 0, 0], prof, MUD)
    lumps = []
    for i in range(26):
        a = i*2.39996; t = (i+.5)/26; rr = 2.10-1.65*t; y = float(np.interp(rr, [p[0] for p in prof][::-1], [p[1] for p in prof][::-1]))
        lumps.append(ball(f"lump{i}", R(polar(rr-.16, a, y-.10)), [rng.uniform(.5, .8), rng.uniform(.24, .3), rng.uniform(.5, .8)], (MUD, MUD2)[i % 3 == 0], blend=.12))
    mud = [grp("mud", [dome, *lumps, cyl("hole", [0, 2.5, 0], .25, .9, DK, mode="sub", blend=.03), box("under", [0, .1, 0], [6, 2.2, 6], MUD, mode="sub"), door(DK)]),
           grp("lip", [cyl("o", [0, 2.47, 0], .37, .17, "#a9744c", round=.45), cyl("i", [0, 2.47, 0], .24, .4, DK, mode="sub")])]
    grass = []
    for i in range(46):
        a = i*2.39996+.7; t = (i+.5)/46; rr = 2.10-1.55*t**.8; y = float(np.interp(rr, [p[0] for p in prof][::-1], [p[1] for p in prof][::-1]))
        if abs(math.sin(a/2)) < .12 and rr > 1.7: continue
        p = polar(rr, a, y); d = (polar(rr+.1, a, float(np.interp(rr+.1, [p_[0] for p_ in prof][::-1], [p_[1] for p_ in prof][::-1])))-p); el = math.degrees(math.atan2(-d[1], .1))
        sz = rng.uniform(.28, .52)
        k = [ball("mat", [0, 0, 0], [sz, .09, sz*.8], (GR, GR2)[i % 4 == 0])]+[ball(f"tuft{j}", [rng.uniform(-.35, .35)*sz, .055, rng.uniform(-.3, .3)*sz], [.07, .13, .07], (GR2, GR)[j % 2], rotate=[rng.uniform(-30, 30), 0, rng.uniform(-30, 30)]) for j in range(3)]
        grass.append(grp(f"turf{i}", [grp("tilt", k, rotate=[round(el, 1), 0, 0])], at=R(p+V(0, .015, 0)), rotate=[0, round(math.degrees(a), 1), 0]))
    CRM, RD, BK = "#e2d6b8", "#a63a2b", "#2b2b2b"
    folds = []
    for i in range(6):
        x = -.40+i*.16; pull = .30*(i/5)
        folds.append(sp(f"fold{i}", [(x, 1.31, z0+.20, .085), (x*.92+pull*.40, .90, z0+.22+.02*(i % 2), .09), (x*.72+pull*.95, .58, z0+.23, .085), (x*.85+pull*.55, .12+.02*(i % 3), z0+.21+.04*(i % 2), .095)], CRM, .03))
    zb = z0+.22
    bl = [grp("cloth", [*folds, box("flat", [0, .8, zb], [3, 2, .13], CRM, mode="intersect", blend=.02)])]
    for n, y0, y1, c in (("red_top", 1.02, 1.18, RD), ("black_top", .92, .97, BK), ("black_mid", .62, .70, BK), ("red_low", .28, .46, RD), ("black_low", .18, .24, BK)):
        bl.append(grp(n, [grp("b", inflate(folds, .007, c)), box("slab", [0, .8, zb], [3, 2, .146], c, mode="intersect"), box("band", [0, (y0+y1)/2, zb], [3, y1-y0, 1], c, mode="intersect")]))
    return ("Log hogan (reference native_american_large 2.7). Mass: eight-sided wall of horizontal logs between upright corner posts under a broad earth roof with turf and a smoke hole ring. Cut: doorway facing front. Added: log porch frame with its own roof poles, striped blanket hung in the door and drawn aside.",
            tags("hut", ["hogan", "log hogan", "log house", "earth lodge", "navajo home", "dwelling"], {"Log": M("log", hollow=True), "Soil": M("soil", hollow=True), "Grass": M("turf"), "Cloth": M("wool")},
                 sockets={"smoke": {"for": "smoke", "at": [0, 2.56, 0], "size": .45}}, setting=["home"]),
            [L("Log", wood, .9), L("Soil", mud, .97), L("Grass", grass, .97), L("Cloth", bl, .95)])


@design(NAA+"sweat_lodge")
def sweat():
    TONES = ("#c9b08a", "#8f6c49", "#a8845c", "#7a5639", "#d8c4a0")
    WIL, WIL2, ST, ST2, SOIL, DK = "#6e5233", "#8a6b45", "#8f8d84", "#6f6d66", "#7a5a40", "#2c2016"
    rng = random.Random(7); A, B = 1.10, 1.22; ZC = -.15
    def shell(d, c):
        return [ball("dome", [0, 0, ZC], [2*(A+d), 2*(B+d), 2*(A+d)], c), ball("inside", [0, 0, ZC], [2*A-.18, 2*B-.18, 2*A-.18], DK, mode="sub"),
                box("below", [0, -2, 0], [6, 4, 6], c, mode="sub"),
                grp("door", [box("o", [0, .27, ZC+1.15], [.72, .56, 1.0], DK), cyl("top", [0, .54, ZC+1.15], .36, 1.0, DK, axis="z")], mode="sub"),
                cyl("hole", [0, B, ZC], .22, .6, DK, mode="sub")]
    hide = [grp("base", shell(0, "#8f6c49"))]
    k = 0
    for row, (el, m, w, h, d) in enumerate(((.22, 8, 1.02, .80, .022), (.70, 7, .92, .72, .040), (1.14, 4, .90, .66, .058))):
        for i in range(m):
            az = 2*math.pi*(i+row*.45)/m+rng.uniform(-.1, .1); e = el+rng.uniform(-.07, .07)
            n = V(math.sin(az)*math.cos(e), math.sin(e), math.cos(az)*math.cos(e)); p = V(0, 0, ZC)+n*V(A, B, A)
            c = TONES[(k*2+row) % 5]; k += 1
            piece = [box("piece", [0, 0, 0], [w*rng.uniform(.88, 1.1), h*rng.uniform(.9, 1.12), 1.0], c, round=.22)]
            for j, (x, y) in enumerate(((-w/2, .12), (w/2, -.16), (.12, -h/2), (-.2, -h/2-.01))):
                piece.append(box(f"tear{j}", [x+rng.uniform(-.05, .05), y+rng.uniform(-.08, .08), 0], [.15, .15, 2], c, mode="sub", rotate=[0, 0, 45+rng.uniform(-20, 20)]))
            hide.append(grp(f"patch{k}", [*shell(d+.004*(i % 2), c), grp("cut", piece, at=R(p), rotate=R(frame(n, (0, 1, 0), 0)), mode="intersect")]))
    on = lambda az, el, d=.07: V(math.sin(az)*math.cos(el)*(A+d), math.sin(el)*(B+d), math.cos(az)*math.cos(el)*(A+d)+ZC)
    wil = [sp(f"stake{i}", [(*on(a, -.01, .09), .036), (*on(a, .22, .065), .030), (*on(a, .46, .055), .024)], (WIL, WIL2)[i % 2]) for i, a in enumerate(np.linspace(.52, 2*math.pi-.52, 11))]
    wil.append(sp("lash", [(*on(a, .20+.03*math.sin(a*4), .085), .022) for a in np.linspace(.5, 2*math.pi-.5, 19)], "#c4a672"))
    wil.append(sp("door_hoop", [(-.42, 0, ZC+1.16, .05), (-.43, .54, ZC+1.14, .05), (-.26, .86, ZC+1.08, .05), (0, .96, ZC+1.05, .05), (.26, .86, ZC+1.08, .05), (.43, .54, ZC+1.14, .05), (.42, 0, ZC+1.16, .05)], WIL2))
    wil += [grp("hole_ring", [cyl("o", [0, B+.02, ZC], .30, .09, WIL, round=.4), cyl("i", [0, B+.02, ZC], .21, .3, DK, mode="sub")])]
    stones = []
    for i in range(16):
        a = .50+i*(2*math.pi-1.0)/15; s = rng.uniform(.16, .25)
        stones.append(stone(f"rock{i}", polar(A+.10, a, s*.28)+V(0, 0, ZC), [s*1.2, s*.75, s], (ST, ST2)[i % 2], i+3))
    pz = 1.48
    for i in range(10):
        a = i*math.pi/5; s = rng.uniform(.17, .23)
        stones.append(stone(f"pit{i}", V(0, s*.32, pz)+polar(.42, a), [s*1.2, s*.8, s], (ST2, ST)[i % 2], i+31))
    for i, (x, z, s) in enumerate(((0, 0, .22), (.17, .08, .18), (-.15, .10, .19), (.03, -.17, .17), (.02, .04, .15))):
        stones.append(stone(f"heated{i}", V(x, .10+(.12 if i == 4 else 0), pz+z), [s, s*.85, s], "#4f4a45", i+61))
    soil = [grp("pit", [lathe("mound", [0, 0, pz], [[.62, 0], [.56, .05], [.44, .10]], SOIL), cyl("dip", [0, .12, pz], .31, .10, SOIL, mode="sub", round=.3)]),
            sp("path", [(0, -.01, 1.10, .10), (0, -.01, .70, .14)], SOIL, .03), box("flat", [0, -1, 1.2], [3, 2, 3], SOIL, mode="sub")]
    return ("Sweat lodge (reference native_american_large 4.7). Mass: low hollow dome. Added: three overlapping rows of ragged hide patches in several tones, short willow stakes and a lashing round the foot, a door hoop, a smoke-hole ring, weight stones; in front an earth pit ringed with stones holding the heating rocks. Cut: low door, smoke hole.",
            tags("sweat_lodge", ["sweat lodge", "sweat hut", "steam lodge", "inipi", "purification lodge", "hide tent"], {"Hide": M("rawhide"), "Wood": M("willow"), "Stone": M("stone"), "Soil": M("soil")},
                 sockets={"fire": {"for": "fire", "at": [0, .3, pz], "size": .4}, "steam": {"for": "steam", "at": [0, .5, .95], "dir": [0, .4, 1], "size": .4}}, setting=["camp"]),
            [L("Hide", hide, .95), L("Wood", wil, .85), L("Stone", stones, .9), L("Soil", soil, 1)])


@design(NAA+"tower_grain_chickee")
def chickee():
    WD, WD2, PL, TH, TH2, TH3, TIE = "#8a6a4a", "#6f5238", "#a98a62", "#a89455", "#8c7a42", "#bfa862", "#d8c29a"
    rng = random.Random(5); wood = []
    xs, zs, F = (-1.55, 1.55), (-1.15, 1.15), 1.25
    He, Hr, D, W = 2.85, 4.40, 1.60, 3.95
    top = Hr-(Hr-He)*1.15/D-.10
    for i, x in enumerate((-1.55, 0, 1.55)):
        for j, z in enumerate(zs):
            h = top if x else F
            wood.append(sp(f"post{i}{j}", [(x+rng.uniform(-.03, .03), .0, z, .11), (x+rng.uniform(-.05, .05), h*.35, z+rng.uniform(-.04, .04), .09), (x+rng.uniform(-.04, .04), h*.7, z, .086), (x, h, z, .082)], (WD, WD2)[(i+j) % 2]))
            wood.append(rod(f"tie{i}{j}", (x, F-.20, z), (x, F-.08, z), .115, TIE))
    for z in zs:
        wood += [rod(f"plate{z}", (-1.92, top-.02, z), (1.92, top, z), .075, WD2), rod(f"sill{z}", (-1.9, F-.14, z), (1.9, F-.14, z), .085, WD2),
                 rod(f"brace_a{z}", (-1.55, .10, z), (-.1, F-.2, z), .045, WD), rod(f"brace_b{z}", (1.55, .10, z), (.1, F-.2, z), .045, WD)]
    for x in (-1.55, 1.55):
        wood += [rod(f"end_brace{x}", (x, .12, -1.15), (x, F-.2, 1.15), .045, WD), rod(f"cross{x}", (x, top, -1.2), (x, top, 1.2), .06, WD)]
    for x in (-1.55, 0, 1.55): wood.append(rod(f"joist{x}", (x, F-.07, -1.32), (x, F-.07, 1.32), .07, WD))
    for i in range(17):
        x = -1.76+i*.22
        wood.append(rod(f"floor{i}", (x, F+.03+rng.uniform(-.008, .008), -1.34-rng.uniform(0, .1)), (x, F+.03, 1.34+rng.uniform(0, .1)), .100, (PL, WD, PL)[i % 3], round=.1))
    z0, z1 = 2.20, 1.36
    for x in (.45, 1.15): wood.append(rod(f"ladder{x}", (x, .0, z0), (x, F+.55, z1-.20), .055, WD2))
    for i in range(5):
        t = (i+.6)/6.0; y = t*(F+.15); z = z0+(z1-.20-z0)*y/(F+.55)
        wood.append(rod(f"rung{i}", (.38, y, z), (1.22, y, z), .045, PL))
    al = math.degrees(math.atan2(Hr-He, D)); Ls = math.hypot(D, Hr-He)
    d_ = V(0, -(Hr-He), D)/Ls; nn = V(0, D, Hr-He)/Ls; th = []
    under = box("under", R(V(0, Hr, 0)+d_*Ls*.5), [W-.3, .09, Ls-.08], TH2, rotate=[al, 0, 0])
    n = 5
    for i in range(n):
        t = (i+.62)/n; p = V(0, Hr, 0)+d_*Ls*t+nn*.075; ln = Ls/n*1.55; wd = W-.05*(n-1-i)
        kids = [box("mat", [0, 0, 0], [wd, .11, ln], (TH, TH3)[i % 2], round=.25)]
        m = int(wd/.22); ph = rng.uniform(-.05, .05)
        kids.append(grp("tips", [box("notch", [0, 0, 0], [.12, .4, .12], TH2, rotate=[0, 45, 0])], at=[ph, 0, ln/2+.01], mode="sub", repeat=lin(m, 1, 1, .22, 0, 0)))
        kids.append(box("veins", [ph, .062, 0], [.028, .05, ln+.1], TH2, mode="sub", repeat=lin(int(wd/.11), 1, 1, .11, 0, 0)))
        th.append(grp(f"course{i}", kids, at=R(p), rotate=[al-5, 0, 0]))
    thatch = [grp("slope", [under, *th], mirror="z")]
    batt = []
    for i, x in enumerate((-1.7, -.85, 0, .85, 1.7)):
        batt += [rod(f"raft{i}", V(x, Hr, 0)-d_*.32+nn*.19, V(x, Hr, 0)+d_*(Ls-.05)+nn*.17, .045, (WD, WD2)[i % 2], mirror="z")]
    for i, t in enumerate((.24, .66)):
        p = V(0, Hr, 0)+d_*Ls*t+nn*.215
        batt.append(rod(f"batten{i}", p+V(-2.08, 0, 0), p+V(2.08, 0, 0), .042, PL, mirror="z"))
    wood += batt+[rod("ridge", (-2.12, Hr+.19, 0), (2.12, Hr+.19, 0), .085, WD2)]
    for x in (-1.55, 1.55):
        wood += [rod(f"gable_r{x}", (x, top, 1.15), (x, Hr-.05, 0), .06, WD, mirror="z"), rod(f"king{x}", (x, top, 0), (x, Hr-.08, 0), .055, WD)]
    return ("Chickee: open platform house (reference native_american_large 6.8, palm thatch as the brief says). Mass: cypress posts carrying a raised split-pole floor and a steep two-slope palmetto roof. Repeats: floor poles, thatch courses with cut tips, rafter poles and battens lashed over the thatch. Added: ladder, cross braces, lashing rings.",
            tags("stilt_house", ["chickee", "thatched hut", "palm hut", "platform house", "seminole house", "open house"], {"Wood": M("lumber"), "Thatch": M("thatch", hollow=True)}, setting=["home", "camp"]),
            [L("Wood", wood, .9), L("Thatch", thatch, .97)])


@design(NA+"statues/carving_eagle_wood")
def eagle():
    W, W2, CUT, DK, ST, STD = "#9c6433", "#8a552b", "#c08a52", "#3a2314", "#6b4527", "#4a2f1b"
    stump = [lathe("trunk", [0, 0, 0], [[.27, 0], [.215, .05], [.175, .14], [.168, .30], [.18, .40], [.172, .43]], ST)]
    for i in range(6):
        a = i*1.05+.3; stump.append(sp(f"root{i}", [(*polar(.12, a, .14), .06), (*polar(.24, a+.1, .045), .045), (*polar(.33, a, .02), .022)], ST, .04))
    stump += [rod(f"groove{i}", polar(.19 if i % 2 else .183, i*.55, .03), polar(.182, i*.55+.08, .46), .012, STD, mode="sub") for i in range(11)]
    stump += [cyl("ring1", [0, .43, 0], .125, .02, STD, mode="seam", blend=.008), cyl("ring2", [.01, .43, 0], .07, .02, STD, mode="seam", blend=.008), box("flat", [0, -1, 0], [2, 2, 2], ST, mode="sub")]
    def feather(n, root, th, ln, wd, z, c, t=.034):
        return grp(n, [ball("vane", [0, -ln/2, 0], [wd, ln, t], c), ball("base", [0, -ln*.25, 0], [wd*.9, ln*.5, t], c, blend=.01),
                       sp("quill", [(0, -ln*.1, t*.52, .0105), (0, -ln*.82, t*.34, .010)], CUT, mode="sub")], at=[float(root[0]), float(root[1]), z], rotate=[0, 0, round(th, 2)])
    arm = [V(.09, .84, -.02), V(.24, 1.03, -.03), V(.40, 1.08, -.02), V(.55, 1.17, -.02)]
    wing = [sp("arm", [(*arm[0], .075), (*arm[1], .055), (*arm[2], .043), (*arm[3], .025)], W, .02)]
    for i in range(6):      # primaries fan from the wrist
        root = arm[2]+(arm[3]-arm[2])*max(0, 1-i*.3)
        wing.append(feather(f"prim{i}", root, 150-i*21, .27+.02*min(i, 2)-.012*max(0, i-3), .062, -.035+.004*i, (W, W2)[i % 2]))
    for i in range(6):      # secondaries hang from the arm
        u = i/5; p = arm[0]*(1-u)+arm[2]*u
        wing.append(feather(f"sec{i}", p, 8+u*30, .24+.05*u, .078, -.022-.003*i, (W2, W)[i % 2]))
    for i in range(8):
        u = i/7
        p = arm[0]*(1-u/.34)+arm[1]*u/.34 if u < .34 else (arm[1]*(1-(u-.34)/.36)+arm[2]*(u-.34)/.36 if u < .70 else arm[2]*(1-(u-.70)/.30)+arm[3]*(u-.70)/.30)
        wing.append(feather(f"cov{i}", p+V(0, .012, 0), 15+u*85, .14, .064, .006, (CUT if i % 2 else W), .036))
    body = [ball("chest", [0, .74, .02], [.255, .36, .235], W), ball("belly", [0, .63, -.01], [.215, .28, .205], W, blend=.05), sp("neck", [(0, .82, .0, .10), (0, .94, .03, .070), (.01, 1.01, .05, .066)], W, .04),
            sp("thigh", [(.075, .66, .03, .072), (.085, .54, .05, .042), (.088, .46, .07, .03)], W2, .025, mirror="x")]
    for j, (y, m, sx) in enumerate(((.84, 3, .06), (.775, 4, .058), (.71, 3, .062), (.645, 4, .052), (.585, 3, .05))):
        for i in range(m):
            x = (i-(m-1)/2)*sx
            z = .02+.1175*math.sqrt(max(0, 1-(x/.128)**2-((y-.74)/.19)**2)) if y > .66 else -.01+.103*math.sqrt(max(0, 1-(x/.108)**2-((y-.63)/.14)**2))
            body.append(grp(f"gouge{j}_{i}", [ball("o", [0, 0, 0], [.050, .062, .028], CUT), ball("i", [0, .022, 0], [.062, .062, .05], CUT, mode="sub")], at=[x, y-.012, z], mode="sub"))
    tail = [feather(f"tail{i}", (i*.028, .60, 0), i*11, .27-.012*abs(i), .07, -.10-.008*(2-abs(i)), (W2, W)[i % 2], .036) for i in range(-3, 4)]
    head = [ball("skull", [0, 0, 0], [.135, .128, .155], W), ball("cheek", [0, -.022, .035], [.11, .09, .11], W, blend=.02),
            sp("brow", [(.028, .022, .075, .020), (.060, .030, .030, .018), (.058, .020, -.035, .010)], W, .006, mirror="x"),
            ball("socket", [.060, .000, .040], [.040, .034, .042], DK, mode="sub", blend=.004, mirror="x"), ball("eye", [.047, .000, .040], [.028, .028, .028], CUT, mirror="x"), ball("pupil", [.061, .000, .042], [.012, .014, .014], DK, mirror="x"),
            sp("beak", [(0, .004, .060, .044), (0, .002, .120, .033), (0, -.022, .150, .022), (0, -.058, .148, .010)], "#d0a04a", .004),
            sp("jaw", [(0, -.045, .055, .026), (0, -.045, .115, .012)], "#b8893c"),
            sp("gape", [(.040, -.022, .060, .010), (.019, -.030, .118, .010), (0, -.028, .14, .010)], DK, mode="sub", mirror="x"),
            *[grp(f"hfeather{i}", [ball("o", [0, 0, 0], [.038, .06, .03], CUT), ball("i", [0, .022, 0], [.048, .06, .05], CUT, mode="sub")], at=[x, y, z], mode="sub") for i, (x, y, z) in enumerate(((0, -.052, .070), (.045, -.050, .040), (-.045, -.050, .040)))]]
    talons = [sp(f"toe{i}", [(.085, .463, .065, .024), (.088+dx*.9, .452, .128, .018), (.088+dx, .438, .178, .014), (.088+dx, .405, .185, .010)], "#d0a04a", .006, mirror="x") for i, dx in enumerate((-.042, 0, .042))]
    talons.append(sp("back_toe", [(.085, .46, .06, .02), (.11, .45, -.01, .012)], "#d0a04a", mirror="x"))
    wood = [grp("stump", stump), grp("tail", tail), grp("wings", wing, mirror="x"), grp("body", body), grp("head", head, at=[.012, 1.035, .065], rotate=[4, 28, 0], size=1.06), grp("feet", talons)]
    return ("Carved wooden eagle. Mass: upright breast and head turned, spread wings, on a rooted stump. Cut: gouge scoops as breast feathers, quill grooves in every flight feather, bark furrows and growth rings. Repeats: fanned primaries, secondaries, coverts and tail, mirrored.",
            tags("statue", ["eagle carving", "wooden eagle", "eagle statue", "carved bird", "woodcarving"], {"Wood": M("lumber", finish=["carved", "polished"])}, depicts="eagle"),
            [L("Wood", wood, .55)])


@design(NA+"ceramics/figurine_storyteller")
def teller():
    SL, TC, BK, TC2 = "#e2cfa6", "#b4603a", "#2b231f", "#8c4428"
    body = [ball("hips", [0, .045, -.035], [.150, .095, .115], SL), sp("torso", [(0, .055, -.040, .060), (0, .115, -.045, .050), (0, .160, -.042, .040)], SL, .02),
            sp("leg", [(.035, .040, -.015, .040), (.052, .032, .055, .030), (.055, .024, .118, .022)], SL, .02, mirror="x"),
            ball("lap", [0, .036, .030], [.155, .060, .115], SL, blend=.018),
            sp("arm", [(.042, .158, -.038, .026), (.082, .112, -.018, .022), (.082, .082, .042, .017)], SL, .010, mirror="x"),
            sp("neck", [(0, .165, -.042, .022), (0, .19, -.036, .020)], SL, .008)]
    base = [box("ground", [0, -.5, 0], [2, 1, 2], SL, mode="sub")]
    hands = [ball("hand", [.080, .079, .050], [.028, .022, .034], SL, mirror="x")]
    feet = [ball("shoe", [.056, .028, .132], [.040, .050, .030], BK, mirror="x", rotate=[-10, 0, 0]), ball("sole", [.056, .028, .146], [.032, .040, .008], TC, mirror="x")]
    dress = [paint("manta", body, [box("m", [-.022, .128, 0], [.075, .125, .5], BK, rotate=[0, 0, 40])], BK, .0022),
             paint("hem", body, [box("h", [0, .014, 0], [.5, .022, .5], BK)], BK, .0022),
             paint("band", body, [box("b", [0, .037, 0], [.5, .011, .5], TC)], TC, .0022),
             paint("teeth", body, [box(f"t{i}", [i*.025, .050, .06], [.012, .012, .2], TC, rotate=[0, 0, 45]) for i in range(-3, 4)], TC, .0022),
             paint("belt", body, [box("b", [0, .083, -.02], [.5, .013, .5], TC2)], TC2, .0028)]
    hx = [ball("skull", [0, 0, 0], [.088, .092, .084], SL), ball("cheek", [.020, -.016, .022], [.036, .034, .034], SL, blend=.008, mirror="x"),
          ball("nose", [0, -.005, .044], [.013, .022, .015], SL, blend=.004),
          sp("lid", [(.009, .008, .0405, .0028), (.019, .012, .0395, .0030), (.029, .008, .0345, .0026)], BK, mirror="x"),
          sp("brow", [(.008, .021, .040, .0026), (.020, .025, .0385, .0026), (.032, .019, .032, .0025)], BK, mirror="x"),
          ball("mouth_lip", [0, -.026, .0385], [.024, .024, .012], TC), ball("mouth", [0, -.026, .046], [.014, .015, .016], BK, mode="sub", blend=.001),
          ball("blush", [.027, -.012, .0345], [.014, .011, .008], TC, mirror="x")]
    hair = [grp("cap", [ball("c", [0, .004, -.006], [.099, .102, .096], BK), box("face", [0, -.030, .055], [.078, .098, .072], BK, mode="sub", round=.7)]),
            ball("bun", [0, -.010, -.056], [.055, .060, .040], BK), ball("tie", [0, -.010, -.050], [.062, .016, .046], TC),
            sp("lock", [(.040, .012, .016, .010), (.046, -.030, .010, .011), (.043, -.052, .006, .007)], BK, mirror="x")]
    head = grp("head", hx+hair, at=[0, .226, -.030], rotate=[-9, 6, 4])
    neckl = sp("necklace", [(-.036, .165, -.012, .0055), (-.022, .146, .010, .0055), (0, .136, .012, .0055), (.022, .146, .010, .0055), (.036, .165, -.012, .0055)], "#3fa7a0")
    def kid(n, p, s, yaw, shirt, pant, tilt=0):
        k = [ball("seat", [0, .018, 0], [.038, .034, .036], pant), ball("chest", [0, .044, 0], [.032, .044, .030], shirt, blend=.006),
             sp("kleg", [(.010, .014, .004, .010), (.018, .012, .030, .008)], pant, mirror="x"), ball("kfoot", [.019, .013, .036], [.014, .018, .012], BK, mirror="x"),
             sp("karm", [(.012, .055, 0, .0085), (.025, .040, .008, .0065), (.020, .030, .020, .0055)], shirt, mirror="x"),
             ball("khead", [0, .083, .002], [.044, .043, .040], SL), ball("khair", [0, .092, -.006], [.050, .036, .046], BK), ball("kbang", [0, .099, .010], [.038, .014, .022], BK),
             ball("keye", [.0085, .085, .0205], [.0075, .0065, .006], BK, mirror="x"), ball("kmouth", [0, .072, .0195], [.008, .008, .007], TC2)]
        return grp(n, k, at=R(p), rotate=[tilt, yaw, 0], size=s)
    kids = [kid("k1", (-.040, .052, .050), 1.0, -18, TC, BK), kid("k2", (.036, .052, .062), .92, 24, BK, TC), kid("k3", (.086, .086, .020), .80, 40, TC2, BK),
            kid("k4", (-.089, .092, .012), .78, -48, BK, TC), kid("k5", (.066, .158, -.038), .70, 20, TC, BK, 8), kid("k6", (-.108, -.002, .030), .92, -30, TC, BK), kid("k7", (.004, .044, .092), .66, 0, TC2, BK)]
    clay = [fine("figure", [grp("mass", body+hands+base), *feet, *dress, neckl, head, *kids], 4)]
    return ("Storyteller figurine. Mass: broad seated woman with legs stretched out, head lifted, mouth open in the telling, eyes closed. Added: seven small listeners on lap, arms, shoulder and at her side; hair bun, turquoise necklace. Paint: black manta, moccasins and hem, terracotta bands and triangles on cream slip.",
            tags("figurine", ["storyteller", "storyteller doll", "clay figure", "pueblo pottery", "clay doll"], {"Clay": M("terracotta", finish=["painted"])}, depicts="storyteller"),
            [L("Clay", clay, .6)])


@design(NA+"statues/fetish_bear_stone")
def fetish():
    TQ, TQD, JET, CORAL, FL, SIN, SHELL = "#2f9d97", "#1d5f5c", "#1f1c1a", "#b8432f", "#6c625c", "#d8c29a", "#e8e0cc"
    body = [ball("rump", [0, .118, -.075], [.140, .130, .150], TQ), ball("barrel", [0, .118, -.010], [.132, .122, .175], TQ, blend=.03), ball("hump", [0, .140, .038], [.128, .128, .130], TQ, blend=.025),
            sp("neck", [(0, .135, .065, .055), (0, .122, .112, .046)], TQ, .025), ball("head", [0, .122, .128], [.098, .090, .095], TQ, blend=.014),
            sp("snout", [(0, .110, .150, .032), (0, .100, .190, .022)], TQ, .012), ball("ear", [.034, .170, .116], [.032, .040, .022], TQ, blend=.006, mirror="x"),
            ball("ear_cup", [.035, .173, .128], [.016, .022, .012], TQD, mode="sub", mirror="x"),
            sp("fleg", [(.045, .11, .052, .036), (.052, .055, .062, .029), (.052, .022, .068, .028)], TQ, .012, mirror="x"),
            sp("hleg", [(.048, .11, -.085, .045), (.055, .055, -.083, .032), (.054, .022, -.085, .029)], TQ, .012, mirror="x"),
            ball("paw", [.052, .016, .083], [.054, .036, .068], TQ, blend=.006, mirror="x"), ball("paw_h", [.055, .016, -.070], [.056, .036, .072], TQ, blend=.006, mirror="x"),
            ball("tail", [0, .140, -.152], [.034, .040, .032], TQ, blend=.008)]
    F = Field(body)
    carve = [ball("belly_arch", [0, 0, -.004], [.3, .100, .085], TQ, mode="sub", blend=.008), box("leg_split", [0, 0, .0], [.022, .12, .6], TQD, mode="sub", round=.5),
             box("mouth", [0, .091, .19], [.07, .007, .07], TQD, mode="sub"), ball("nose", [0, .108, .209], [.024, .018, .016], JET),
             *[box(f"claw{i}", [.052+dx, .016, z], [.0055, .04, .022], TQD, mode="sub", mirror="x") for i, (dx, z) in enumerate(((-.010, .116), (.010, .116), (-.010, -.036), (.010, -.036)))],
             ball("eye_pit", [.037, .134, .164], [.022, .022, .022], TQD, mode="sub", mirror="x"), box("floor", [0, -.5, 0], [2, 1, 2], TQ, mode="sub")]
    eyes = [ball("eye", [.034, .134, .160], [.017, .017, .017], JET, mirror="x")]
    side = view([0, .11, 0], 90, 0)
    def line(n, pts, r, c): return drape(F, n, side, [(-z, y-.11) for z, y in pts], r, c, rise=.0045, taper=False)
    inlay = [line("heartline", [(.168, .107), (.130, .110), (.095, .112), (.055, .118), (.030, .116)], .0058, CORAL),
             line("barb_up", [(.012, .118), (.040, .136)], .0055, CORAL), line("barb_dn", [(.012, .118), (.040, .099)], .0055, CORAL), line("shaft_tip", [(.012, .118), (.033, .117)], .0058, CORAL)]
    zb = -.040
    band = [grp("wrap", [grp("skin", inflate(body, .006, SIN)), box("slice", [0, .2, zb-.016], [.3, .2, .011], SIN, mode="intersect")]),
            grp("wrap2", [grp("skin", inflate(body, .006, SIN)), box("slice", [0, .2, zb+.028], [.3, .2, .011], SIN, mode="intersect")]),
            grp("belly_wrap", [grp("skin", inflate(body, .0045, SIN)), box("slice", [0, .11, zb+.006], [.3, .2, .011], SIN, mode="intersect")]),
            sp("knot", [(0, .198, zb+.028, .007), (.022, .206, zb+.04, .006), (.034, .186, zb+.052, .0055)], SIN), sp("tie_top", [(0, .197, zb-.02, .0065), (0, .207, zb+.005, .0065), (0, .197, zb+.032, .0065)], SIN)]
    arrow = [grp("point", [prism("tri", [(-.026, -.046), (.026, -.046), (0, .050)], .020, FL), box("stem", [0, -.056, 0], [.018, .024, .018], FL),
                          box("notch", [.022, -.040, 0], [.016, .012, .05], FL, mode="sub", mirror="x")], at=[0, .193, zb+.008], rotate=[90, 0, 0])]
    beads = [ball("bead", [.020, .187, zb-.026], [.024, .024, .024], SHELL), ball("bead2", [-.022, .187, zb-.022], [.022, .022, .022], CORAL), ball("bead3", [-.012, .192, zb+.04], [.022, .022, .022], SHELL)]
    return ("Stone bear fetish, three times life size. Mass: one polished turquoise bear, humped, head low. Cut: belly and between-leg hollows, mouth, claws, eye and ear cups. Added: coral heart line with arrow head along each side, jet eyes and nose, a flint point and shell beads lashed on its back with sinew.",
            tags("fetish", ["bear fetish", "stone bear", "bear carving", "zuni fetish", "amulet", "charm"], {"Turquoise": M("turquoise", finish=["carved", "polished"]), "Stone_inlay": M("stone", finish=["polished"]), "Stone_point": M("flint"), "Sinew": M("sinew"), "Shell": M("shell")}, depicts="bear", scale=3),
            [L("Turquoise", [fine("bear", [grp("b", body+carve)], 3)], .22), L("Stone_inlay", [fine("in", inlay+eyes, 3)], .25), L("Stone_point", arrow, .4), L("Sinew", [fine("s", band, 3)], .8), L("Shell", beads, .35)])


@design(NA+"trade/trading_post_counter")
def counter():
    W, W2, W3, TOP, IN = "#7a4f2e", "#8a5e39", "#4a2f20", "#a5764a", "#6a4429"
    wood = [box("back_board", [0, .54, .22], [2.06, .90, .05], IN), box("floor_board", [0, .14, -.04], [2.08, .08, .56], IN), box("plinth", [0, .055, 0], [2.14, .11, .66], W3, round=.08),
            box("shelf_lo", [0, .42, -.05], [2.04, .05, .52], W2, round=.15), box("shelf_hi", [0, .72, -.05], [2.04, .05, .52], W2, round=.15),
            box("divider", [.34, .54, -.05], [.06, .90, .52], W, round=.1, mirror="x"), grp("end_panel", [box("p", [1.04, .54, -.01], [.08, .90, .60], W2, round=.1), box("field", [1.09, .54, -.01], [.04, .66, .36], W3, mode="sub", round=.1)], mirror="x")]
    for i in range(9):
        x = -.90+i*.225
        wood.append(box(f"plank{i}", [x, .545, .275], [.210, .87, .07], (W, W2, W)[i % 3], round=.14))
        wood.append(grp(f"nails{i}", [ball("nail", [0, 0, 0], .032, W3)], at=[x, .545, .312], repeat=lin(1, 2, 1, 0, .66, 0)))
    wood += [box("rail_low", [0, .165, .318], [2.12, .10, .05], TOP, round=.2), box("rail_hi", [0, .925, .318], [2.12, .10, .05], TOP, round=.2),
             box("corner", [1.045, .54, .28], [.11, .90, .11], TOP, round=.2, mirror="x"), box("back_post", [1.045, .54, -.30], [.11, .90, .08], TOP, round=.2, mirror="x"),
             box("back_rail", [0, .955, -.29], [2.10, .08, .06], W, round=.2),
             grp("top", [box("slab", [0, 1.035, .02], [2.30, .11, .80], TOP, round=.12), box("joint", [0, 1.09, -.11], [2.4, .016, .012], W3, mode="sub"), box("joint2", [0, 1.09, .16], [2.4, .016, .012], W3, mode="sub"),
                         box("end_joint", [1.01, 1.09, 0], [.014, .016, 1], W3, mode="sub", mirror="x")])]
    return ("Trading post counter, bare. Mass: plank-fronted counter on a plinth with a thick jointed top; two shelves and dividers open to the clerk's side. Repeats: nailed upright planks. No goods: they are assets of their own.",
            tags("counter", ["trading post counter", "shop counter", "store counter", "trade table", "general store"], {"Wood": M("lumber", hollow=True)}, setting=["shop", "market"]),
            [L("Wood", wood, .7)])


@design(NA+"plants/cactus_saguaro")
def saguaro():
    G, G2, SPN, FW, YL, ST, SOIL = "#5d8a4a", "#4c7740", "#d9cfa2", "#f3efdc", "#dcae32", "#9b9486", "#a07a54"
    plant = []; fl = []
    def stem(n, pts, ribs, phase=0):
        c = curve(pts, 5); T = np.gradient(c[:, :3], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        k = [sp("core", [tuple(p) for p in pts], G2, 0)]
        idx = sorted(set(range(0, len(c), 3)) | {len(c)-1})
        for j in range(ribs):
            a = 2*math.pi*j/ribs+phase; line = []
            for i in idx:
                u = V(0, 0, 1)-T[i]*T[i][2]; u /= np.linalg.norm(u); v = np.cross(T[i], u); r = c[i, 3]
                line.append((*(c[i, :3]+(u*math.cos(a)+v*math.sin(a))*r*.90), r*.20))
            t = c[-1]; line.append((*(t[:3]+T[-1]*t[3]*.92), t[3]*.13))
            k.append(sp(f"rib{j}", line, G, .012))
            for m, i in enumerate(range(2+(j % 2)*2, len(c)-1, 5)):
                u = V(0, 0, 1)-T[i]*T[i][2]; u /= np.linalg.norm(u); v = np.cross(T[i], u); d = u*math.cos(a)+v*math.sin(a)
                k.append(ball(f"areole{j}_{m}", R(c[i, :3]+d*c[i, 3]*1.10), .045, SPN))
        return grp(n, k), c[-1], T[-1]
    stems = [("trunk", [(0, 0, 0, .29), (.02, .9, 0, .31), (-.02, 2.0, 0, .32), (.01, 3.1, 0, .31), (.0, 3.9, 0, .27), (0, 4.30, 0, .21)], 13),
             ("armr", [(.12, 1.75, 0, .17), (.55, 1.80, .03, .19), (.82, 2.15, .05, .20), (.86, 2.75, .05, .20), (.84, 3.40, .04, .16)], 9),
             ("arml", [(-.12, 2.25, 0, .16), (-.50, 2.30, -.04, .18), (-.74, 2.62, -.06, .19), (-.73, 3.20, -.06, .18), (-.75, 3.62, -.06, .14)], 9),
             ("armf", [(0, 1.30, .14, .13), (.02, 1.38, .50, .15), (.03, 1.70, .68, .16), (.04, 2.30, .68, .13)], 8)]
    for n, pts, m in stems:
        g, tip, d = stem(n, pts, m, len(n)*.3); plant.append(g)
        top = tip[:3]+d*tip[3]*.95; r = tip[3]
        for i in range(3 if n == "trunk" else 2):
            a = i*2.3+len(n); off = V(math.cos(a), 0, math.sin(a))*r*(.62 if i else .0)
            p = top+off+V(0, -.02 if i else .04, 0)
            fl.append(grp(f"{n}_fl{i}", [ball("cup", [0, -.04, 0], [.10, .16, .10], G), ball("petal", [0, .05, 0], [.075, .045, .16], FW, rotate=[-28, 0, 0], repeat=rad(8, .075)),
                                         ball("inner", [0, .075, 0], [.055, .04, .10], FW, rotate=[-48, 0, 0], repeat=rad(5, .038)), ball("eye", [0, .07, 0], [.09, .075, .09], YL)], at=R(p), rotate=[round(float(off[2])*90, 1), i*25, round(-float(off[0])*90, 1)]))
    base = [grp("mound", [ball("soil", [0, 0, 0], [1.15, .22, .95], SOIL), box("under", [0, -1, 0], [3, 2, 3], SOIL, mode="sub")])]
    rocks = [stone(f"rock{i}", V(x, s*.35, z), [s*1.3, s*.8, s], ST, i+2) for i, (x, z, s) in enumerate(((.45, .22, .22), (-.40, .26, .16), (-.30, -.27, .23), (.34, -.32, .13)))]
    return ("Saguaro. Mass: tall ribbed column with three elbowed arms. Repeats: rounded ribs running up every stem with pale spine cushions. Added: white flowers with yellow centres crowning the tips, a low earth mound with stones.",
            tags("cactus", ["saguaro", "cactus", "desert cactus", "tall cactus", "wild west cactus"], {"Cactus": M("plant"), "Flower": M("flower"), "Soil": M("soil"), "Stone": M("stone")}, setting=["desert"]),
            [L("Cactus", plant, .75), L("Flower", fl, .6), L("Soil", base, 1), L("Stone", rocks, .9)])


@design(NA+"plants/tree_cottonwood_burial")
def cottonwood():
    BK, BKD, BKL, G1, G2, G3 = "#8a7259", "#4e3d2c", "#9c856a", "#7f9a35", "#9bb044", "#62832f"
    rng = random.Random(21)
    def limb(n, pts, c=BK, b=.05): return sp(n, pts, c, b)
    wood = [limb("bole", [(0, 0, 0, .55), (-.08, .5, .02, .44), (-.20, 1.15, .0, .40), (-.05, 1.75, -.03, .39), (.05, 2.15, 0, .34)], BK, .1)]
    for i, (a, ln) in enumerate(((15, 1.05), (90, .9), (160, 1.1), (235, .85), (305, 1.0))):
        a = math.radians(a); h = V(math.sin(a), 0, math.cos(a))
        wood.append(limb(f"root{i}", [(*(h*.18+V(0, .50, 0)), .22), (*(h*.52+V(0, .15, 0)), .14), (*(h*ln+V(0, .03, 0)), .055)], BK, .12))
    main = {"w": [(-.05, 1.9, 0, .28), (-.55, 2.55, .10, .21), (-.95, 2.85, .20, .16), (-1.70, 3.25, .25, .085)],
            "e": [(.02, 1.8, 0, .28), (.65, 2.30, -.05, .21), (.95, 2.95, .0, .16), (1.65, 3.45, .15, .085)],
            "n": [(0, 2.0, 0, .30), (.20, 2.75, -.20, .23), (-.05, 3.40, -.30, .17), (.15, 4.45, -.45, .08)],
            "f": [(0, 1.95, .05, .22), (-.10, 2.55, .60, .15), (.15, 3.10, .95, .10), (.20, 3.80, 1.25, .06)],
            "b": [(0, 2.05, -.05, .20), (.55, 2.70, -.70, .14), (.85, 3.55, -1.0, .075)]}
    subs = [("w", .50, (-.75, 3.90, -.25)), ("w", .72, (-1.70, 2.75, .80)), ("e", .45, (.65, 3.95, .55)), ("e", .70, (1.80, 3.15, -.65)), ("n", .50, (.95, 4.25, -.15)), ("n", .68, (-.75, 4.45, -.20)), ("f", .45, (-.75, 3.50, .85)), ("n", .85, (.45, 4.75, .25))]
    tips = []
    for n, p in main.items(): wood.append(limb("limb_"+n, p, BK, .07)); tips.append(V(*p[-1][:3]))
    for i, (n, t, end) in enumerate(subs):
        q = along(main[n], t); mid = (q[:3]+V(*end))/2+V(rng.uniform(-.12, .12), .15, rng.uniform(-.12, .12))
        wood.append(limb(f"sub{i}", [(*q[:3], q[3]*.72), (*mid, q[3]*.45), (*end, .045)], BK, .03)); tips.append(V(*end))
    bark = [grp("wood", wood)]
    for i in range(11):
        a = i*2*math.pi/11+rng.uniform(-.1, .1); tw = rng.uniform(.15, .35)
        def at(y, k, r): x = float(np.interp(y, [0, .5, 1.15, 1.75, 2.15], [0, -.08, -.2, -.05, .05])); return (x+r*math.sin(a+k), y, r*math.cos(a+k), .040)
        bark.append(sp(f"furrow{i}", [at(.28, 0, .51), at(.75, tw*.6, .42), at(1.25, -tw*.3, .405), at(1.80, tw*.5, .395)], BKD, mode="sub"))
        bark.append(sp(f"ridge{i}", [at(.40, .29, .45), at(1.0, .29+tw*.4, .385), at(1.55, .2, .37)], BKL, .03))
    bark += [ball("knot", [-.12, 1.35, .40], [.24, .34, .16], BKD, mode="sub", blend=.03), box("floor", [0, -1, 0], [5, 2, 5], BK, mode="sub")]
    spots = []
    for t in tips:
        spots.append((t+V(0, .14, 0), .46))
        for j in range(2):
            a = rng.uniform(0, 6.28); spots.append((t+V(math.cos(a)*.48, rng.uniform(-.12, .34), math.sin(a)*.48), rng.uniform(.34, .42)))
    spots += [(V(0, 4.90, -.1), .46), (V(-.5, 4.55, .40), .40), (V(.95, 4.05, -.75), .40), (V(-1.1, 3.75, -.55), .40)]
    leaves = []
    for i, (p, r) in enumerate(spots):
        c, c2 = ((G1, G2), (G3, G1), (G1, G2))[i % 3]
        leaves.append(clump(f"clump{i}", p, r, c, c2, rng, leaf=1.05))
    return ("Old cottonwood. Mass: a thick bent bole on spreading roots forking into five limbs and eight boughs. Cut: deep bark furrows and a knot hole. Crown: many separate sprays of small leaves at the branch ends with sky between them.",
            tags("tree", ["cottonwood", "old tree", "poplar", "cottonwood tree", "big tree", "shade tree"], {"Bark": M("bark"), "Leaf": M("leaf")}, setting=["forest"]),
            [L("Bark", bark, .95), L("Leaf", leaves, .75)])


@design(NA+"plants/tumbleweed")
def tumble():
    C = ("#a98a5c", "#8d6e45", "#c2a674", "#7a5c39")
    rng = random.Random(6); k = [ball("heart", [0, .30, 0], .10, C[3])]
    O = V(0, .31, 0); RR = V(.335, .30, .335)
    def rnd(): v = V(rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)); return v/np.linalg.norm(v)
    N = 34
    for i in range(N):
        y = 1-2*(i+.5)/N; a = i*2.39996; d = V(math.sin(a)*math.sqrt(1-y*y), y, math.cos(a)*math.sqrt(1-y*y))
        s = rnd(); s -= d*(s@d); s /= np.linalg.norm(s); t = np.cross(d, s)
        p1 = O+(d*.45+s*.18)*RR; p2 = O+(d*.78-s*.05+t*.12)*RR; p3 = O+(d*.93+s*.24+t*.10)*RR
        k.append(sp(f"stem{i}", [(*O, .016), (*p1, .013), (*p2, .011), (*p3, .010)], C[i % 3]))
        for j, (base, sg) in enumerate(((p1, 1), (p2, -1), (p2, 1))):
            q = O+(d*(.82+.14*j/2)+s*sg*.45+t*(j-1)*.35)*RR*rng.uniform(.93, 1.05)
            m = (base+q)/2+(q-O)*.18+rnd()*.035
            k.append(sp(f"twig{i}_{j}", [(*base, .0105), (*m, .010), (*q, .010)], C[(i+j+1) % 4]))
    for i in range(22):
        d = rnd(); s = np.cross(d, rnd()); s /= np.linalg.norm(s)
        pts = [(*(O+((d*math.cos(a)+s*math.sin(a))*rng.uniform(.82, 1.0))*RR), .010) for a in np.linspace(-.9, .9, 5)]
        k.append(sp(f"arc{i}", pts, C[i % 3]))
    k.append(sp("foot_stem", [(*O, .015), (.03, .14, .01, .012), (.05, .012, .03, .011)], C[1]))
    k.append(box("floor", [0, -1.0, 0], [3, 2, 3], C[1], mode="sub"))
    return ("Tumbleweed. Mass: a squashed ball of dry branches all springing from one heart. Repeats: bent stems each forking three twigs, with loose arcs tangled round the outside. Gaps left open to see through.",
            tags("tumbleweed", ["tumble weed", "dry bush", "rolling bush", "brush", "desert weed", "wild west"], {"Twig": M("plant", condition=["weathered"])}, setting=["desert"]),
            [L("Twig", [grp("weed", k)], .9)])


def main(names):
    made = ROOT / "_scratch/ex07/made.json"; got = json.loads(made.read_text()) if made.exists() else {}
    items = []
    for path, fn in OUT.items():
        short = path.split("/")[-1]
        if names and short not in names: continue
        d = ROOT / path; (d / "candidates").mkdir(exist_ok=True)
        n = got.get(path)
        if not n:
            i = 1
            while (d / "candidates" / f"c{i:02d}.json").exists(): i += 1
            n = got[path] = f"c{i:02d}"
        about, t, layers = fn()
        t = json.loads(json.dumps(t))
        used = {l["name"] for l in layers}; t["layers"] = {k: v for k, v in t["layers"].items() if k in used}
        (d / "candidates" / f"{n}.json").write_text(json.dumps({"about": about, "tags": t, "layers": layers}, default=float), encoding="utf-8")
        items.append(f"{path}:{n}")
    made.write_text(json.dumps(got))
    print(" ".join(items))


if __name__ == "__main__":
    main(sys.argv[1:])
